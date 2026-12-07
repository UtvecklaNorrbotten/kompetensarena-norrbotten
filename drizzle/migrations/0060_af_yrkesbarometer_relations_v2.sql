-- New-format mappings are staged alongside observations and become visible
-- in the existing activation transaction. No active batch is refreshed here.
create or replace function public.refresh_rel_af_yb_ssyk()
returns void language plpgsql security definer set search_path = public as $$
declare v_batch uuid;
begin
  select active_batch_id into v_batch from public.indicator_active_batches
  where indicator_id = 'af-yrkesbarometern';
  if v_batch is null then return; end if;

  -- Stop rather than fabricate incomplete mappings if source SSYK codes
  -- cannot be interpreted. Both scalar and array formats are supported.
  if exists (
    select 1 from public.observations o
    where o.indicator_id = 'af-yrkesbarometern' and o.batch_id = v_batch
      and not (o.dimensions ? 'yb_id')
      and (o.dimensions->>'row_json')::jsonb ? 'ssyk'
      and (o.dimensions->>'row_json')::jsonb ->> 'ssyk' is not null
      and not ((o.dimensions->>'row_json')::jsonb ->> 'ssyk' ~ '[0-9]{4}')
  ) then
    raise exception 'Yrkesbarometern has unparseable SSYK; relation update aborted';
  end if;

  -- Validate new-format support before replacing any bridge rows. An exception
  -- also rolls back the active-batch pointer updated by the caller.
  if exists (
    select 1 from public.observations o
    where o.indicator_id = 'af-yrkesbarometern' and o.batch_id = v_batch
      and o.dimensions ? 'yb_id'
      and (
        (o.dimensions->>'yb_id') is distinct from (o.dimensions->>'yb_concept_id')
        or coalesce(o.dimensions->>'yb_relation_taxonomy', '') !~ '^[0-9]+$'
        or case
          when jsonb_typeof((o.dimensions->>'yb_ssyk4')::jsonb)
               is distinct from 'array' then true
          else jsonb_array_length((o.dimensions->>'yb_ssyk4')::jsonb) = 0
               or exists (
                  select 1
                  from jsonb_array_elements_text((o.dimensions->>'yb_ssyk4')::jsonb) item(code)
                  where code is null or code !~ '^[0-9]{4}$'
               )
        end
      )
  ) then
    raise exception 'Yrkesbarometern saknar giltiga SSYK-relationer för ett yb_id';
  end if;

  delete from public.rel_af_yb_ssyk;
  insert into public.rel_af_yb_ssyk (
    period, taxonomi_version, yb_concept_id, ssyk4,
    del_av_ssyk, antal_ssyk, yb_beskrivning, source_batch_id)
  select distinct on (o.period, version.taxonomy,
                      o.dimensions->>'yb_concept_id', code.ssyk4)
    o.period, version.taxonomy, o.dimensions->>'yb_concept_id',
    code.ssyk4,
    case when not (o.dimensions ? 'yb_id') and r.raw->>'del_av_ssyk' ~ '^[0-9]+$' then
      (r.raw->>'del_av_ssyk')::integer else null end,
    case when not (o.dimensions ? 'yb_id') and r.raw->>'antal_ssyk' ~ '^[0-9]+$' then
      (r.raw->>'antal_ssyk')::integer else null end,
    r.raw->>'yb_beskrivning', v_batch
  from public.observations o
  cross join lateral (
    select (o.dimensions->>'row_json')::jsonb as raw
  ) r
  cross join lateral (
    select case when o.dimensions ? 'yb_id' then o.dimensions->>'yb_relation_taxonomy'
                else r.raw->>'taxonomi_version' end as taxonomy
  ) version
  cross join lateral (
    select item.code as ssyk4
    from jsonb_array_elements_text(
      case when o.dimensions ? 'yb_id' then (o.dimensions->>'yb_ssyk4')::jsonb
           else '[]'::jsonb end
    ) item(code)
    union all
    select parts[1]
    from regexp_matches(
      case when not (o.dimensions ? 'yb_id') then r.raw->>'ssyk' end,
      '[0-9]{4}', 'g'
    ) as legacy(parts)
  ) code
  where o.indicator_id = 'af-yrkesbarometern' and o.batch_id = v_batch
    and nullif(version.taxonomy, '') is not null
  order by o.period, version.taxonomy,
    o.dimensions->>'yb_concept_id', code.ssyk4,
    (o.geo_code = '00') desc;
end;
$$;
revoke all on function public.refresh_rel_af_yb_ssyk() from public, anon, authenticated;
grant execute on function public.refresh_rel_af_yb_ssyk() to service_role;
