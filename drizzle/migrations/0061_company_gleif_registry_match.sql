-- Apply before merging the Python importer that uses the expanded authority allowlist.
create or replace function public.company_gleif_store(p_stage text,p_records jsonb)
returns jsonb language plpgsql security definer set search_path=public as $$
declare r jsonb; dat jsonb; j uuid; sh text; org text; current_identity text; n int:=0;
begin
 if p_stage not in ('identity','relations') or jsonb_typeof(p_records)<>'array' or jsonb_array_length(p_records)>100 then raise exception 'Invalid GLEIF chunk'; end if;
 for r in select value from jsonb_array_elements(p_records) loop
  j:=(r->>'je_id')::uuid; sh:=r->>'payload_sha256'; dat:=(r->>'canonical_payload')::jsonb;
  select i.org_nr into org from company_account_scope_members s join afr_je_current c using(je_id) join afr_je_ident i using(je_id)
    where s.je_id=j and c.jurform is not null and c.jurform<>'10';
  if org is null then raise exception 'Outside legal-entity scope'; end if;
  if r->'source'->>'afr_sync_id' is distinct from (select sync_id::text from company_account_scope_state) then
    raise exception 'AFR scope changed'; end if;
  if sh is null or sh !~ '^[a-f0-9]{64}$' or encode(extensions.digest(convert_to(r->>'canonical_payload','UTF8'),'sha256'),'hex')<>sh
    or jsonb_typeof(dat->'entities') is distinct from 'array' then raise exception 'Invalid GLEIF payload'; end if;
  if p_stage='identity' then
   if dat->>'status' is null or dat->>'status' not in ('matched','not_found','ambiguous') then raise exception 'Invalid identity outcome'; end if;
   if exists(select 1 from jsonb_array_elements(dat->'entities') e
      where coalesce(e->>'registry','') not in ('RA000544','RA000545','RA000546','RA000547','RA000735')
      or e->>'jurisdiction' is distinct from 'SE'
      or coalesce(e->>'registered_as','') !~ '^[0-9]{6}-?[0-9]{4}$'
      or replace(e->>'registered_as','-','') is distinct from org
      or (e->>'registry' <> 'RA000544' and (substring(org,3,1) < '2' or (
        select sum((scaled / 10) + (scaled % 10))
        from (select substring(org, pos, 1)::int * (case when pos % 2 = 1 then 2 else 1 end) as scaled
              from generate_series(1,10) as digits(pos)) checksum
      ) % 10 <> 0))) then raise exception 'GLEIF identity mismatch'; end if;
   if (dat->>'status'='matched') is distinct from (jsonb_array_length(dat->'entities')=1)
     or (dat->>'status'='not_found') is distinct from (jsonb_array_length(dat->'entities')=0) then raise exception 'Invalid match count'; end if;
  else
   select payload_sha256 into current_identity from company_gleif_current where je_id=j and stage='identity' for update;
   if current_identity is null or current_identity is distinct from r->'source'->>'identity_sha256' then raise exception 'Identity changed'; end if;
   if dat->>'status' is null or dat->>'status' not in ('resolved','no_exact_lei','ambiguous_lei') then raise exception 'Invalid relation outcome'; end if;
  end if;
  insert into company_gleif_versions(je_id,stage,payload_sha256,payload,first_source)
   values(j,p_stage,sh,dat,r->'source') on conflict do nothing;
  insert into company_gleif_current(je_id,stage,payload_sha256,next_check_at,source)
   values(j,p_stage,sh,now()+interval '7 days',r->'source')
   on conflict(je_id,stage) do update set payload_sha256=excluded.payload_sha256,checked_at=now(),
     next_check_at=excluded.next_check_at,source=excluded.source;
  n:=n+1;
 end loop;
 return jsonb_build_object('stored',n);
end $$;
