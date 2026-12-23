-- 33: مفتاح إظهار/إخفاء قسم تدريب الاختبارات المركزية (الصف الرابع)
create table if not exists exams_cfg(id int primary key default 1 check(id=1), open boolean not null default true);
insert into exams_cfg(id,open) values(1,true) on conflict do nothing;
alter table exams_cfg enable row level security;
revoke all on exams_cfg from anon, authenticated;

create or replace function exams_open() returns boolean
language sql security definer stable set search_path=public as $$ select coalesce((select open from exams_cfg where id=1),true) $$;
grant execute on function exams_open() to anon, authenticated;

create or replace function exams_set_open(p_open boolean) returns void
language sql security definer set search_path=public as $$
  update exams_cfg set open=p_open where id=1 and exists(select 1 from profiles where id=auth.uid() and role='admin') $$;
grant execute on function exams_set_open(boolean) to authenticated;
notify pgrst, 'reload schema';
