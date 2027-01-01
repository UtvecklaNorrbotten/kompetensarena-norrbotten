-- Disposable PostgreSQL fixture ONLY; never execute against the production DB.
\set ON_ERROR_STOP on
DO $$ BEGIN
 IF current_database() <> 'company_accounts_fixture' THEN
   RAISE EXCEPTION 'This fixture requires the disposable company_accounts_fixture database';
 END IF;
END $$;
CREATE ROLE anon;
CREATE ROLE authenticated;
CREATE ROLE service_role;
CREATE TABLE public.afr_je_ident(je_id uuid PRIMARY KEY, org_nr text NOT NULL);
CREATE TABLE public.afr_je_current(je_id uuid PRIMARY KEY, jurform text NOT NULL);
CREATE TABLE public.company_account_scope_members(je_id uuid PRIMARY KEY);
CREATE TABLE public.company_account_candidates(je_id uuid PRIMARY KEY, period_end date, package_sha256 text,
 archive_etag text, archive_key text, archive_size bigint, member_name text, status text);
CREATE TABLE public.company_account_api_checks(je_id uuid PRIMARY KEY, retry_after timestamptz);
CREATE TABLE public.company_account_supplements(je_id uuid, package_sha256 text, parser_version text);

-- Eight synthetic records: pending bulk, already supplemented, two API due,
-- non-AB, outside scope, recently checked, and strict imported candidate.
INSERT INTO public.afr_je_ident SELECT ('00000000-0000-0000-0000-'||lpad(i::text,12,'0'))::uuid,
 lpad(i::text,10,'0') FROM generate_series(1,8) i;
INSERT INTO public.afr_je_current SELECT je_id, CASE WHEN org_nr='0000000005' THEN '10' ELSE '41' END FROM public.afr_je_ident;
INSERT INTO public.company_account_scope_members SELECT je_id FROM public.afr_je_ident WHERE org_nr<>'0000000006';
INSERT INTO public.company_account_candidates SELECT je_id,DATE '2025-12-31',repeat(org_nr,7), '"pinned"',
 'synthetic/archive.zip',1234,'synthetic-package.zip',CASE WHEN org_nr='0000000008' THEN 'imported' ELSE 'quarantined' END
 FROM public.afr_je_ident WHERE org_nr IN ('0000000001','0000000002','0000000008');
INSERT INTO public.company_account_supplements SELECT je_id,package_sha256,'bv-supplement-1'
 FROM public.company_account_candidates WHERE je_id='00000000-0000-0000-0000-000000000002';
INSERT INTO public.company_account_api_checks VALUES
 ('00000000-0000-0000-0000-000000000004',now()-interval '1 day'),
 ('00000000-0000-0000-0000-000000000007',now()+interval '1 day');

-- Reproduce the old deployed response contract before replacement, including ACL.
CREATE FUNCTION public.company_account_supplement_queue(p_mode text,p_after uuid default null)
RETURNS jsonb LANGUAGE sql SECURITY DEFINER SET search_path=public SET statement_timeout='30s' AS $$
 select coalesce(jsonb_agg(to_jsonb(q) order by q.je_id),'[]') from (
 select s.je_id,i.org_nr,c.period_end,c.package_sha256,c.archive_etag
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
REVOKE ALL ON FUNCTION public.company_account_supplement_queue(text,uuid) FROM public,anon,authenticated;
GRANT EXECUTE ON FUNCTION public.company_account_supplement_queue(text,uuid) TO service_role;
CREATE TEMP TABLE saved AS SELECT mode, public.company_account_supplement_queue(mode,null) AS rows
 FROM (VALUES ('bulk'::text),('api')) modes(mode);
\ir ../drizzle/migrations/0061_company_account_supplement_original_reference.sql

DO $$ DECLARE b jsonb; a jsonb; old_row record; old_fields jsonb; BEGIN
 b:=public.company_account_supplement_queue('bulk',null);
 a:=public.company_account_supplement_queue('api',null);
 IF jsonb_array_length(b)<>1 OR b->0->>'archive_key' IS DISTINCT FROM 'synthetic/archive.zip'
    OR b->0->>'archive_etag' IS DISTINCT FROM '"pinned"' OR b->0->>'archive_size' IS DISTINCT FROM '1234'
    OR b->0->>'member_name' IS DISTINCT FROM 'synthetic-package.zip' THEN
   RAISE EXCEPTION 'Bulk row does not carry its pinned original reference';
 END IF;
 IF jsonb_array_length(a)<>2 OR a->0->>'org_nr' IS DISTINCT FROM '0000000003'
   OR a->1->>'org_nr' IS DISTINCT FROM '0000000004' OR a->0->>'archive_key' IS NOT NULL THEN
   RAISE EXCEPTION 'API membership or original-field nullability changed';
 END IF;
 FOR old_row IN SELECT * FROM saved LOOP
   SELECT coalesce(jsonb_agg(r-'archive_key'-'archive_size'-'member_name' ORDER BY ord),'[]')
   INTO old_fields FROM jsonb_array_elements(public.company_account_supplement_queue(old_row.mode,null)) WITH ORDINALITY t(r,ord);
   IF old_fields IS DISTINCT FROM old_row.rows THEN RAISE EXCEPTION 'Previous fields or ordering changed'; END IF;
 END LOOP;
 IF jsonb_array_length(public.company_account_supplement_queue('api','00000000-0000-0000-0000-000000000003'))<>1
 OR public.company_account_supplement_queue('bulk','00000000-0000-0000-0000-000000000001')<>'[]'::jsonb THEN
   RAISE EXCEPTION 'Pagination altered';
 END IF;
 IF has_function_privilege('anon','public.company_account_supplement_queue(text,uuid)','EXECUTE')
 OR has_function_privilege('authenticated','public.company_account_supplement_queue(text,uuid)','EXECUTE')
 OR NOT has_function_privilege('service_role','public.company_account_supplement_queue(text,uuid)','EXECUTE') THEN
   RAISE EXCEPTION 'Queue grants altered';
 END IF;
 IF (SELECT count(*) FROM public.company_account_candidates)<>3
 OR (SELECT count(*) FROM public.company_account_api_checks)<>2
 OR (SELECT count(*) FROM public.company_account_supplements)<>1 THEN
   RAISE EXCEPTION 'Fixture rows changed';
 END IF;
END $$;
