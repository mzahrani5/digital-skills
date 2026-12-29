-- 35: إغلاق الموقع مؤقتًا (للطلاب وأولياء الأمور) مع رسالة تواصل، بمفتاح من لوحة الإدارة
create table if not exists site_cfg(id int primary key default 1 check(id=1), closed boolean not null default false, message text not null default '', contact text not null default 'واتساب 0555233552');
insert into site_cfg(id) values(1) on conflict do nothing;
update site_cfg set contact='واتساب 0555233552' where id=1 and contact='';
alter table site_cfg enable row level security;
revoke all on site_cfg from anon, authenticated;

create or replace function site_status() returns jsonb
language sql security definer stable set search_path=public as $$
  select jsonb_build_object('closed',closed,'message',message,'contact',contact) from site_cfg where id=1 $$;
revoke all on function site_status() from public;
grant execute on function site_status() to anon, authenticated;

create or replace function site_set(p_closed boolean, p_message text, p_contact text) returns jsonb
language plpgsql security definer set search_path=public as $$
begin
  if not exists(select 1 from profiles where id=auth.uid() and role='admin') then return jsonb_build_object('ok',false,'message','للمدير فقط'); end if;
  update site_cfg set closed=coalesce(p_closed,false), message=left(coalesce(p_message,''),600), contact=left(coalesce(p_contact,''),200) where id=1;
  return jsonb_build_object('ok',true); end $$;
revoke all on function site_set(boolean,text,text) from public, anon;
grant execute on function site_set(boolean,text,text) to authenticated;
notify pgrst, 'reload schema';
