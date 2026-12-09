-- Läs befintliga, skyddade AFR-profiler. Resultatet innehåller enbart antal och källdatum.
-- Använd endast i den skyddade projektmiljön.
with scope as materialized (
  select s.je_id
  from public.company_account_scope_members s
  join public.afr_je_current j using (je_id)
  where j.jurform in ('41','42','49')
), profiles as materialized (
  select s.je_id, p.source_date, lower(trim(p.contact->>'epost')) as role_email
  from scope s
  join public.afr_profile_current p on p.entity='je' and p.entity_id=s.je_id::text
), accepted as materialized (
  select je_id, source_date, role_email, split_part(role_email,'@',2) as domain
  from profiles
  where role_email ~ '^(admin|bokning|ekonomi|faktura|info|kontakt|kundservice|office|order|reception|sales|service|support)@[a-z0-9][a-z0-9.-]*[.][a-z][a-z0-9-]+$'
    and split_part(role_email,'@',2) not in ('facebook.com','instagram.com','linkedin.com','wordpress.com','gmail.com','googlemail.com','hotmail.com','hotmail.se','icloud.com','live.com','live.se','outlook.com','proton.me','telia.com','yahoo.com','yahoo.se')
), email_groups as (
  select count(*) as n from accepted group by role_email having count(*)>1
), domain_groups as (
  select count(*) as n from accepted group by domain having count(*)>1
)
select (select count(*) from scope) as scope_ab,
       (select count(*) from profiles) as with_profile,
       (select count(*) from accepted) as with_role_mailbox_pattern,
       (select min(source_date) from profiles) as earliest_profile_source,
       (select max(source_date) from profiles) as latest_profile_source,
       (select count(*) from email_groups where n<=20) as shared_role_email_groups,
       (select coalesce(sum(n*(n-1)/2),0) from email_groups where n<=20) as candidate_company_pairs_email,
       (select count(*) from domain_groups where n<=20) as shared_email_domain_groups,
       (select coalesce(sum(n*(n-1)/2),0) from domain_groups where n<=20) as candidate_company_pairs_domain,
       (select count(*) from email_groups where n>20) as high_frequency_email_groups,
       (select count(*) from domain_groups where n>20) as high_frequency_domain_groups;
