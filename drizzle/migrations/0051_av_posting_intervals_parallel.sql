create table public.av_posting_intervals (
  id bigint generated always as identity primary key,
  post_id text not null check (post_id <> ''),
  valid_from date not null,
  valid_to date,
  payload jsonb not null,
  constraint av_posting_intervals_range check (valid_to is null or valid_to > valid_from),
  constraint av_posting_intervals_start unique (post_id, valid_from)
);
create unique index av_posting_intervals_open on public.av_posting_intervals (post_id) where valid_to is null;
create index av_posting_intervals_from on public.av_posting_intervals (valid_from);
create index av_posting_intervals_to on public.av_posting_intervals (valid_to);

create table public.av_posting_checks (
  observed date primary key,
  live boolean not null,
  verified boolean not null,
  record_count integer not null check (record_count >= 0),
  interval_count integer,
  opened integer,
  closed integer,
  original_sha256 text not null,
  collected_at timestamptz,
  first_verified_at timestamptz,
  checked_at timestamptz not null default now(),
  runs integer not null default 1,
  failures integer not null default 0,
  last_error text,
  purged_at timestamptz
);

alter table public.av_posting_intervals enable row level security;
alter table public.av_posting_checks enable row level security;
revoke all on public.av_posting_intervals, public.av_posting_checks from public, anon, authenticated, service_role;
grant select on public.av_posting_intervals, public.av_posting_checks to service_role;

create function public.av_postings_sha(p jsonb) returns text
language sql immutable set search_path = ''
as $f$ select encode(sha256(convert_to(p::text, 'UTF8')), 'hex') $f$;

create function public.av_postings_matches(p_observed date, p_records jsonb) returns boolean
language plpgsql volatile security definer set search_path = ''
as $f$
declare
  v_recon jsonb;
  v_cover bigint;
begin
  if p_observed is null or p_records is null then return false; end if;
  select coalesce(jsonb_object_agg(i.post_id, i.payload), '{}'::jsonb), count(*)
    into v_recon, v_cover
  from public.av_posting_intervals i
  where i.valid_from <= p_observed and (i.valid_to is null or i.valid_to > p_observed);
  if v_cover <> (select count(*) from jsonb_object_keys(p_records)) then return false; end if;
  if v_recon <> p_records or v_recon::text <> p_records::text then return false; end if;
  if exists (
    select 1 from (
      select i.valid_from,
        lag(i.valid_from) over w as prev_from,
        lag(i.valid_to) over w as prev_to
      from public.av_posting_intervals i
      window w as (partition by i.post_id order by i.valid_from)
    ) s
    where s.prev_from is not null and (s.prev_to is null or s.prev_to > s.valid_from)
  ) then return false; end if;
  return true;
end
$f$;

create function public.av_postings_record_failure(p_observed date, p_live boolean, p_error text) returns void
language plpgsql security definer set search_path = ''
as $f$
begin
  insert into public.av_posting_checks as c
    (observed, live, verified, record_count, original_sha256, collected_at, failures, last_error, checked_at)
  select p.observed, p_live, false,
    (select count(*) from jsonb_object_keys(p.records))::integer,
    public.av_postings_sha(p.records), p.collected_at, 1, left(p_error, 500), now()
  from public.av_postings p where p.observed = p_observed
  on conflict (observed) do update set
    verified = false,
    record_count = excluded.record_count,
    original_sha256 = excluded.original_sha256,
    collected_at = excluded.collected_at,
    failures = c.failures + 1,
    last_error = excluded.last_error,
    checked_at = excluded.checked_at,
    runs = c.runs + 1;
end
$f$;

create function public.av_postings_mirror_day(p_observed date, p_live boolean) returns void
language plpgsql security definer set search_path = ''
as $f$
declare
  v_rec jsonb;
  v_collected timestamptz;
  v_last date;
  v_prev date;
  v_n integer;
  v_cover integer;
  v_opened integer;
  v_closed integer;
  v_gap integer := 0;
begin
  select p.records, p.collected_at into v_rec, v_collected
  from public.av_postings p where p.observed = p_observed;
  if not found then raise exception 'Dagsuttag % saknas', p_observed; end if;
  select count(*)::integer into v_n from jsonb_object_keys(v_rec);
  select max(c.observed) into v_last from public.av_posting_checks c where c.verified;

  if v_last is not null and p_observed < v_last then
    -- Äldre dag: aldrig omskrivning, endast ny exakt jämförelse.
    if not public.av_postings_matches(p_observed, v_rec) then
      raise exception 'Rekonstruktionen av % avviker från originalet', p_observed;
    end if;
  else
    -- Ångra en tidigare spegling av samma (senaste) datum.
    delete from public.av_posting_intervals i where i.valid_from = p_observed;
    update public.av_posting_intervals i set valid_to = null where i.valid_to = p_observed;
    if exists (select 1 from public.av_posting_intervals i
               where i.valid_from > p_observed or i.valid_to > p_observed) then
      raise exception 'Intervall efter % finns redan; äldre dagar skrivs inte om', p_observed;
    end if;
    select max(c.observed) into v_prev from public.av_posting_checks c
    where c.verified and c.observed < p_observed;
    if v_prev is null then
      if exists (select 1 from public.av_posting_intervals i where i.valid_to is null) then
        raise exception 'Öppna intervall utan verifierad föregående dag';
      end if;
    elsif v_prev < p_observed - 1 then
      -- Datumlucka: bryt alla intervall dagen efter senaste verifierade dag.
      update public.av_posting_intervals i set valid_to = v_prev + 1 where i.valid_to is null;
      get diagnostics v_gap = row_count;
    end if;

    with cur as materialized (select e.key, e.value from jsonb_each(v_rec) e)
    update public.av_posting_intervals i set valid_to = p_observed
    where i.valid_to is null
      and not exists (select 1 from cur c where c.key = i.post_id and c.value::text = i.payload::text);
    get diagnostics v_closed = row_count;
    v_closed := v_closed + v_gap;

    with cur as materialized (select e.key, e.value from jsonb_each(v_rec) e)
    insert into public.av_posting_intervals (post_id, valid_from, payload)
    select c.key, p_observed, c.value from cur c
    where not exists (select 1 from public.av_posting_intervals i
                      where i.post_id = c.key and i.valid_to is null);
    get diagnostics v_opened = row_count;

    if not public.av_postings_matches(p_observed, v_rec) then
      raise exception 'Rekonstruktionen av % avviker från originalet', p_observed;
    end if;
  end if;

  select count(*)::integer into v_cover from public.av_posting_intervals i
  where i.valid_from <= p_observed and (i.valid_to is null or i.valid_to > p_observed);

  insert into public.av_posting_checks as c
    (observed, live, verified, record_count, interval_count, opened, closed,
     original_sha256, collected_at, first_verified_at, checked_at)
  values (p_observed, p_live, true, v_n, v_cover, v_opened, v_closed,
          public.av_postings_sha(v_rec), v_collected, now(), now())
  on conflict (observed) do update set
    verified = true,
    record_count = excluded.record_count,
    interval_count = excluded.interval_count,
    opened = coalesce(excluded.opened, c.opened),
    closed = coalesce(excluded.closed, c.closed),
    original_sha256 = excluded.original_sha256,
    collected_at = excluded.collected_at,
    first_verified_at = coalesce(c.first_verified_at, excluded.first_verified_at),
    checked_at = excluded.checked_at,
    runs = c.runs + 1;
end
$f$;

create function public.av_postings_sync(p_target date, p_live boolean) returns boolean
language plpgsql security definer set search_path = ''
as $f$
declare
  r record;
  v_blocked date;
begin
  for r in
    select p.observed, coalesce(c.live, p_live) as live
    from public.av_postings p
    left join public.av_posting_checks c on c.observed = p.observed
    where c.observed is null or not c.verified or p.observed = p_target
    order by p.observed
  loop
    if v_blocked is not null then
      perform public.av_postings_record_failure(r.observed, r.live,
        format('Väntar på reparation av %s', v_blocked));
      continue;
    end if;
    begin
      perform public.av_postings_mirror_day(r.observed, r.live);
    exception when others then
      perform public.av_postings_record_failure(r.observed, r.live, sqlerrm);
      if not exists (select 1 from public.av_posting_checks c
                     where c.verified and c.observed > r.observed) then
        v_blocked := r.observed;
      end if;
    end;
  end loop;
  if p_target is null then
    return not exists (select 1 from public.av_posting_checks c where not c.verified);
  end if;
  return exists (select 1 from public.av_posting_checks c where c.observed = p_target and c.verified);
end
$f$;

create function public.av_postings_purge(p_today date, p_now timestamptz) returns integer
language plpgsql security definer set search_path = ''
as $f$
declare
  v_cutoff date := p_today - 29;
  v_latest date;
  v_d date;
  v_len integer := 0;
  v_first timestamptz;
  v_fv timestamptz;
  r record;
  v_n integer := 0;
  v_rc integer;
begin
  if not exists (select 1 from public.av_postings p where p.observed < v_cutoff) then return 0; end if;
  if exists (select 1 from public.av_postings p
             left join public.av_posting_checks c on c.observed = p.observed
             where c.observed is null or not c.verified or c.purged_at is not null) then return 0; end if;
  if exists (select 1 from public.av_posting_checks c where not c.verified) then return 0; end if;
  select max(c.observed) into v_latest from public.av_posting_checks c;
  if v_latest is null or v_latest is distinct from (select max(p.observed) from public.av_postings p) then
    return 0;
  end if;
  v_d := v_latest;
  loop
    select c.first_verified_at into v_fv from public.av_posting_checks c
    where c.observed = v_d and c.live and c.verified and c.failures = 0
      and c.first_verified_at is not null;
    exit when not found;
    v_len := v_len + 1;
    v_first := v_fv;
    v_d := v_d - 1;
  end loop;
  if v_len < 14 or v_first is null or p_now < v_first + interval '14 days' then return 0; end if;

  for r in
    select p.observed, p.records, c.original_sha256
    from public.av_postings p join public.av_posting_checks c on c.observed = p.observed
    where p.observed < v_cutoff order by p.observed limit 5
  loop
    if r.original_sha256 is distinct from public.av_postings_sha(r.records)
       or not public.av_postings_matches(r.observed, r.records) then
      update public.av_posting_checks c set verified = false, failures = c.failures + 1,
        last_error = 'Gallringskontroll: rekonstruktionen avviker från originalet', checked_at = p_now
      where c.observed = r.observed;
      return -1;
    end if;
  end loop;

  perform set_config('av_postings.purge', 'on', true);
  for r in
    select p.observed from public.av_postings p
    where p.observed < v_cutoff order by p.observed limit 5
  loop
    delete from public.av_postings p where p.observed = r.observed;
    get diagnostics v_rc = row_count;
    if v_rc <> 1 then
      raise exception 'Gallring av % stoppades av slutkontrollen', r.observed;
    end if;
    update public.av_posting_checks c set purged_at = p_now where c.observed = r.observed;
    v_n := v_n + 1;
  end loop;
  perform set_config('av_postings.purge', 'off', true);
  return v_n;
end
$f$;

create function public.av_postings_guard_write() returns trigger
language plpgsql security definer set search_path = ''
as $f$
begin
  perform pg_advisory_xact_lock(4711, hashtext('public.av_postings'));
  if tg_op = 'UPDATE' and new.observed is distinct from old.observed then
    raise exception 'Datum för ett dagsuttag får inte ändras';
  end if;
  if (tg_op = 'INSERT' or new.records::text is distinct from old.records::text)
     and (exists (select 1 from public.av_postings p where p.observed > new.observed)
          or exists (select 1 from public.av_posting_checks c where c.observed > new.observed)
          or exists (select 1 from public.av_posting_checks c
                     where c.observed = new.observed and c.purged_at is not null)) then
    raise exception 'Äldre dagsuttag (%) får inte skrivas om', new.observed;
  end if;
  return new;
end
$f$;

create function public.av_postings_guard_delete() returns trigger
language plpgsql security definer set search_path = ''
as $f$
begin
  perform pg_advisory_xact_lock(4711, hashtext('public.av_postings'));
  if coalesce(current_setting('av_postings.purge', true), '') <> 'on' then return null; end if;
  if not exists (select 1 from public.av_posting_checks c
                 where c.observed = old.observed and c.verified and c.purged_at is null
                   and c.original_sha256 = public.av_postings_sha(old.records)) then return null; end if;
  if not public.av_postings_matches(old.observed, old.records) then return null; end if;
  return old;
end
$f$;

create function public.av_postings_after_write() returns trigger
language plpgsql security definer set search_path = ''
as $f$
declare
  v_ok boolean := false;
begin
  perform pg_advisory_xact_lock(4711, hashtext('public.av_postings'));
  begin
    v_ok := public.av_postings_sync(new.observed, true);
  exception when others then
    v_ok := false;
    begin
      perform public.av_postings_record_failure(new.observed, true, 'Spegling: ' || sqlerrm);
    exception when others then
      raise warning 'av_postings: speglingsfel kunde inte registreras';
    end;
  end;
  if v_ok then
    begin
      perform public.av_postings_purge((now() at time zone 'Europe/Stockholm')::date, now());
    exception when others then
      begin
        perform public.av_postings_record_failure(new.observed, true, 'Gallring: ' || sqlerrm);
      exception when others then
        raise warning 'av_postings: gallringsfel kunde inte registreras';
      end;
    end;
  end if;
  return null;
end
$f$;

revoke all on function public.av_postings_sha(jsonb),
  public.av_postings_matches(date, jsonb),
  public.av_postings_record_failure(date, boolean, text),
  public.av_postings_mirror_day(date, boolean),
  public.av_postings_sync(date, boolean),
  public.av_postings_purge(date, timestamptz),
  public.av_postings_guard_write(),
  public.av_postings_guard_delete(),
  public.av_postings_after_write()
from public, anon, authenticated, service_role;

-- Återläs befintliga dagar i ordning som ej live, innan triggrarna aktiveras.
do $b$
declare
  v_ok boolean;
  v_bad text;
begin
  v_ok := public.av_postings_sync(null, false);
  select string_agg(p.observed || ' ' || coalesce(c.last_error, 'avviker'), '; ' order by p.observed) into v_bad
  from public.av_postings p
  left join public.av_posting_checks c on c.observed = p.observed
  where c.observed is null or not c.verified or c.live
     or not public.av_postings_matches(p.observed, p.records);
  if not v_ok or v_bad is not null then
    raise exception 'Återläsningen av befintliga dagsuttag kunde inte verifieras: %', v_bad;
  end if;
end
$b$;

create trigger av_postings_guard_write before insert or update on public.av_postings
  for each row execute function public.av_postings_guard_write();
create trigger av_postings_guard_delete before delete on public.av_postings
  for each row execute function public.av_postings_guard_delete();
create trigger av_postings_mirror after insert or update on public.av_postings
  for each row execute function public.av_postings_after_write();

-- Självtest genom de riktiga triggrarna; allt rullas tillbaka. Fel stoppar hela migrationen.
do $t$
declare
  l date; base jsonb; vmod jsonb; k1 text; k2 text;
  newid text := 'ffffffff-ffff-4fff-8fff-ffffffffffff';
  n0 integer; c0 integer; fp0 text; fp1 text; v_n integer; v_ok boolean; i integer;
  v_t integer := 0; v_fail text := '';
begin
  select count(*) into n0 from public.av_postings;
  select count(*) into c0 from public.av_posting_checks;
  begin
    select max(observed) into l from public.av_postings;
    select records into base from public.av_postings where observed = l;
    select min(k), max(k) into k1, k2 from jsonb_object_keys(base) k;
    vmod := (base - k1) || jsonb_build_object(
      k2, jsonb_set(base -> k2, '{n}', to_jsonb(((base -> k2 ->> 'n')::integer) + 1)),
      newid, base -> k1);
    select md5(string_agg(post_id || '|' || valid_from || '|' || coalesce(valid_to::text, '') || '|' || payload::text, E'\n' order by post_id, valid_from))
      into fp0 from public.av_posting_intervals;

    -- 1 ny dag: borttagen, ändrad och ny post
    insert into public.av_postings (observed, records) values (l + 1, vmod);
    v_t := v_t + 1; if not coalesce((select verified and live and opened = 2 and closed = 2 and failures = 0 from public.av_posting_checks where observed = l + 1), false) then v_fail := v_fail || ' 1a'; end if;
    v_ok := public.av_postings_matches(l, base) and public.av_postings_matches(l + 1, vmod);
    v_t := v_t + 1; if not v_ok then v_fail := v_fail || ' 1b'; end if;

    -- 2 omkörning av senaste datum tillbaka till föregående innehåll
    insert into public.av_postings (observed, records) values (l + 1, base)
      on conflict (observed) do update set records = excluded.records, collected_at = now();
    select md5(string_agg(post_id || '|' || valid_from || '|' || coalesce(valid_to::text, '') || '|' || payload::text, E'\n' order by post_id, valid_from))
      into fp1 from public.av_posting_intervals;
    v_t := v_t + 1; if fp1 is distinct from fp0 then v_fail := v_fail || ' 2a'; end if;
    v_t := v_t + 1; if not coalesce((select verified and runs = 2 and opened = 0 and closed = 0 from public.av_posting_checks where observed = l + 1), false) then v_fail := v_fail || ' 2b'; end if;

    -- 3 frånvaro och återkomst
    update public.av_postings set records = vmod where observed = l + 1;
    insert into public.av_postings (observed, records) values (l + 2, base);
    v_t := v_t + 1; if not (exists (select 1 from public.av_posting_intervals where post_id = k1 and valid_to = l + 1)
        and exists (select 1 from public.av_posting_intervals where post_id = k1 and valid_from = l + 2 and valid_to is null)) then v_fail := v_fail || ' 3a'; end if;
    v_t := v_t + 1; if not exists (select 1 from public.av_posting_intervals where post_id = newid and valid_from = l + 1 and valid_to = l + 2) then v_fail := v_fail || ' 3b'; end if;
    v_ok := public.av_postings_matches(l, base) and public.av_postings_matches(l + 1, vmod) and public.av_postings_matches(l + 2, base);
    v_t := v_t + 1; if not v_ok then v_fail := v_fail || ' 3c'; end if;

    -- 4 datumlucka bryter alla intervall
    insert into public.av_postings (observed, records) values (l + 5, base);
    v_t := v_t + 1; if exists (select 1 from public.av_posting_intervals where valid_to is null and valid_from <> l + 5)
        or (select count(*) from public.av_posting_intervals where valid_to is null) <> (select count(*) from jsonb_object_keys(base)) then v_fail := v_fail || ' 4a'; end if;
    v_t := v_t + 1; if exists (select 1 from public.av_posting_intervals where valid_from < l + 5 and (valid_to is null or valid_to > l + 3)) then v_fail := v_fail || ' 4b'; end if;
    v_ok := public.av_postings_matches(l + 3, base);
    v_t := v_t + 1; if v_ok or exists (select 1 from public.av_posting_intervals where valid_from <= l + 4 and (valid_to is null or valid_to > l + 4)) then v_fail := v_fail || ' 4c'; end if;
    update public.av_postings set records = vmod where observed = l + 5;
    v_ok := public.av_postings_matches(l + 5, vmod) and public.av_postings_matches(l + 2, base) and public.av_postings_matches(l + 1, vmod);
    v_t := v_t + 1; if not v_ok
        or exists (select 1 from public.av_posting_intervals where valid_from < l + 5 and (valid_to is null or valid_to > l + 3)) then v_fail := v_fail || ' 4d'; end if;

    -- 5 äldre omskrivning spärras
    v_ok := false; begin update public.av_postings set records = base where observed = l + 1; exception when others then v_ok := true; end;
    v_t := v_t + 1; if not v_ok then v_fail := v_fail || ' 5a'; end if;
    v_ok := false; begin insert into public.av_postings (observed, records) values (l + 4, base); exception when others then v_ok := true; end;
    v_t := v_t + 1; if not v_ok then v_fail := v_fail || ' 5b'; end if;
    v_ok := false; begin update public.av_postings set observed = l + 9 where observed = l + 5; exception when others then v_ok := true; end;
    v_t := v_t + 1; if not v_ok then v_fail := v_fail || ' 5c'; end if;

    -- 6 befintlig DELETE spärras utan fel
    delete from public.av_postings where observed <= l + 5;
    get diagnostics v_n = row_count;
    v_t := v_t + 1; if v_n <> 0 or (select count(*) from public.av_postings) <> n0 + 3 then v_fail := v_fail || ' 6a'; end if;

    -- 7 speglingsfel bevarar originalet och repareras före nästa dag
    insert into public.av_posting_intervals (post_id, valid_from, payload) values ('selftest-bogus', l + 7, '{}');
    insert into public.av_postings (observed, records) values (l + 6, base);
    v_ok := public.av_postings_matches(l + 5, vmod);
    v_t := v_t + 1; if not (v_ok and exists (select 1 from public.av_postings where observed = l + 6)
        and coalesce((select not verified and live and failures = 1 from public.av_posting_checks where observed = l + 6), false)
        and not exists (select 1 from public.av_posting_intervals where valid_from = l + 6)) then v_fail := v_fail || ' 7a'; end if;
    delete from public.av_posting_intervals where post_id = 'selftest-bogus';
    insert into public.av_postings (observed, records) values (l + 7, vmod);
    v_ok := public.av_postings_matches(l + 6, base) and public.av_postings_matches(l + 7, vmod);
    v_t := v_t + 1; if not (v_ok and coalesce((select verified and failures = 1 from public.av_posting_checks where observed = l + 6), false)
        and coalesce((select verified and failures = 0 from public.av_posting_checks where observed = l + 7), false)) then v_fail := v_fail || ' 7b'; end if;

    -- 8 gallring
    for i in 8..19 loop
      insert into public.av_postings (observed, records) values (l + i, case when i % 2 = 0 then base else vmod end);
    end loop;
    v_t := v_t + 1; if (select count(*) from public.av_postings) <> n0 + 17 or exists (select 1 from public.av_posting_checks where not verified) then v_fail := v_fail || ' 8a'; end if;
    v_n := public.av_postings_purge(l + 80, now() + interval '100 days');
    v_t := v_t + 1; if v_n <> 0 then v_fail := v_fail || ' 8b'; end if;
    insert into public.av_postings (observed, records) values (l + 20, base);
    v_n := public.av_postings_purge(l + 80, now());
    v_t := v_t + 1; if v_n <> 0 then v_fail := v_fail || ' 8c'; end if;
    select md5(string_agg(post_id || '|' || valid_from || '|' || coalesce(valid_to::text, '') || '|' || payload::text, E'\n' order by post_id, valid_from))
      into fp0 from public.av_posting_intervals;
    v_n := public.av_postings_purge(l + 80, now() + interval '15 days');
    select md5(string_agg(post_id || '|' || valid_from || '|' || coalesce(valid_to::text, '') || '|' || payload::text, E'\n' order by post_id, valid_from))
      into fp1 from public.av_posting_intervals;
    v_t := v_t + 1; if v_n <> 5 or (select count(*) from public.av_postings) <> n0 + 13
        or (select count(*) from public.av_posting_checks where purged_at is not null) <> 5 then v_fail := v_fail || ' 8d'; end if;
    v_ok := public.av_postings_matches(l, base);
    v_t := v_t + 1; if fp1 is distinct from fp0 or not v_ok
        or (select count(*) from public.av_posting_checks) <> c0 + 18 then v_fail := v_fail || ' 8e'; end if;
    update public.av_posting_intervals set payload = payload || '{"n":999999}'::jsonb where post_id = newid and valid_from = l + 1;
    select count(*) into i from public.av_postings;
    v_n := public.av_postings_purge(l + 80, now() + interval '15 days');
    v_t := v_t + 1; if v_n <> -1 or (select count(*) from public.av_postings) <> i
        or not exists (select 1 from public.av_postings where observed = l + 1)
        or coalesce((select verified from public.av_posting_checks where observed = l + 1), true) then v_fail := v_fail || ' 8f'; end if;
    v_n := public.av_postings_purge(l + 80, now() + interval '15 days');
    v_t := v_t + 1; if v_n <> 0 or (select count(*) from public.av_postings) <> i then v_fail := v_fail || ' 8g'; end if;

    raise exception using errcode = 'ZT000', message = 'självtest rullas tillbaka';
  exception when sqlstate 'ZT000' then null;
  end;
  if v_fail <> '' then raise exception 'Självtest misslyckades:%', v_fail; end if;
  if (select count(*) from public.av_postings) <> n0
     or (select count(*) from public.av_posting_checks) <> c0
     or exists (select 1 from public.av_posting_checks where live or not verified or purged_at is not null)
     or exists (select 1 from public.av_posting_intervals where post_id in (newid, 'selftest-bogus')) then
    raise exception 'Självtestet lämnade spår';
  end if;
  execute format('comment on table public.av_posting_checks is %L',
    format('Kontrollhistorik per dagsuttag (spegling av av_postings till av_posting_intervals). Självtest vid installation: %s av %s kontroller godkända, rullade tillbaka.', v_t, v_t));
end
$t$;

comment on table public.av_posting_intervals is 'Intervallspegling av av_postings: valid_from inklusive, valid_to exklusive (null = öppet). Skrivs endast av triggern på av_postings.';