-- إغلاق المشاريع لكل معلم على حدة
create table if not exists closed_lessons(owner uuid not null references profiles(id) on delete cascade, code text not null, primary key(owner,code));
alter table closed_lessons enable row level security;
drop policy if exists cl_own on closed_lessons;
create policy cl_own on closed_lessons for select to authenticated using (owner=auth.uid());
grant select on closed_lessons to authenticated;
create or replace function set_lesson_closed(p_code text, p_closed boolean) returns jsonb language plpgsql security definer set search_path=public as $$
begin
  if auth.uid() is null or coalesce(trim(p_code),'')='' then return jsonb_build_object('ok',false); end if;
  if p_closed then insert into closed_lessons(owner,code) values(auth.uid(),trim(p_code)) on conflict do nothing;
  else delete from closed_lessons where owner=auth.uid() and code=trim(p_code); end if;
  return jsonb_build_object('ok',true); end $$;
revoke all on function set_lesson_closed from public, anon;
grant execute on function set_lesson_closed to authenticated;
create or replace function t_classes(p_slug text) returns jsonb language sql security definer stable set search_path=public as $$
  select jsonb_build_object('ok',true,
   'classes',coalesce((select jsonb_agg(substr(name,length(p_slug)+2) order by name) from classes where name like p_slug||'|%'),'[]'::jsonb),
   'closed',coalesce((select jsonb_agg(c.code) from closed_lessons c join profiles p on p.id=c.owner where p.slug=p_slug),'[]'::jsonb)) $$;
grant execute on function t_classes to anon, authenticated;
