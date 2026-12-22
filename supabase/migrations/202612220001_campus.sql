-- One shared fictional campus. Only trusted administrators assign app_metadata.
begin;
create table public.campusflow (
  id smallint primary key check (id=1),
  revision bigint not null default 0 check (revision>=0),
  records jsonb check (records is null or
      (jsonb_typeof(records)='object' and octet_length(records::text)<=2000000))
);
insert into public.campusflow (id) values (1);
alter table public.campusflow enable row level security;
revoke all on public.campusflow from public, anon, authenticated;
grant select on public.campusflow to authenticated;
grant update (records,revision) on public.campusflow to authenticated;
create policy campus_read on public.campusflow for select to authenticated
using ((select auth.jwt()->'app_metadata'->>'campus_role') in ('admin','viewer'));
create policy campus_write on public.campusflow for update to authenticated
using ((select auth.jwt()->'app_metadata'->>'campus_role')='admin')
with check ((select auth.jwt()->'app_metadata'->>'campus_role')='admin');
commit;
