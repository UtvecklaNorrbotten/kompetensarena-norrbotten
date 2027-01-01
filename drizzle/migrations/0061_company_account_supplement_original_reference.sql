-- Apply manually after approval, before merging the Python repair that triggers imports.
-- Only extend the existing ETL-only, read-only JSON queue; keep AB scope,
-- pagination, checksums, parser version, and reservation storage unchanged.
begin;
create or replace function public.company_account_supplement_queue(p_mode text,p_after uuid default null)
returns jsonb language sql security definer set search_path=public set statement_timeout='30s' as $$
 select coalesce(jsonb_agg(to_jsonb(q) order by q.je_id),'[]') from (
 select s.je_id,i.org_nr,c.period_end,c.package_sha256,c.archive_etag,
        c.archive_key,c.archive_size,c.member_name
 from company_account_scope_members s join afr_je_ident i using(je_id)
 join afr_je_current j using(je_id)
 left join company_account_candidates c using(je_id)
 left join company_account_api_checks a using(je_id)
 where j.jurform in ('41','42','49') and (p_after is null or s.je_id>p_after)
 and ((p_mode='bulk' and c.status='quarantined' and c.package_sha256 is not null
 and not exists(select 1 from company_account_supplements v where v.je_id=s.je_id and v.package_sha256=c.package_sha256 and v.parser_version='bv-supplement-1'))
 or (p_mode='api' and c.je_id is null and (a.je_id is null or a.retry_after<=now())))
 order by s.je_id limit 100) q;
$$;
revoke all on function public.company_account_supplement_queue(text,uuid) from public,anon,authenticated;
grant execute on function public.company_account_supplement_queue(text,uuid) to service_role;
commit;
