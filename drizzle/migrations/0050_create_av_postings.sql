create table public.av_postings (
  observed date primary key,
  records jsonb not null check (jsonb_typeof(records)='object' and records <> '{}'::jsonb),
  collected_at timestamptz not null default now()
);
alter table public.av_postings enable row level security;
revoke all on public.av_postings from public, anon, authenticated;
grant select,insert,update,delete on public.av_postings to service_role;