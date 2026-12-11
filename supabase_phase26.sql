-- المرحلة 26: التحكم في زر "لديك سؤال؟" لكل معلم
alter table profiles add column if not exists chat_on boolean not null default true;
alter table profiles add column if not exists chat_label text;

create or replace function t_chat_cfg(p_slug text) returns jsonb
language sql security definer stable set search_path=public as $$
  select coalesce((select jsonb_build_object('on',chat_on,'label',nullif(chat_label,'')) from profiles where slug=p_slug and active limit 1),'{"on":true}'::jsonb) $$;
grant execute on function t_chat_cfg to anon, authenticated;

create or replace function set_chat_cfg(p_on boolean, p_label text) returns jsonb
language plpgsql security definer set search_path=public as $$
begin
  update profiles set chat_on=coalesce(p_on,true), chat_label=left(nullif(trim(coalesce(p_label,'')),''),30) where id=auth.uid();
  return jsonb_build_object('ok',true); end $$;
grant execute on function set_chat_cfg to authenticated;

create or replace function my_chat_cfg() returns jsonb
language sql security definer stable set search_path=public as $$
  select jsonb_build_object('on',chat_on,'label',coalesce(chat_label,'')) from profiles where id=auth.uid() $$;
grant execute on function my_chat_cfg to authenticated;
notify pgrst, 'reload schema';

-- الإدارة التعليمية لكل معلم (تظهر في التقارير والشهادات)
alter table profiles add column if not exists region text;
create or replace function t_region(p_slug text) returns text
language sql security definer stable set search_path=public as $$
  select coalesce((select region from profiles where slug=p_slug and active limit 1),'') $$;
grant execute on function t_region to anon, authenticated;
create or replace function set_region(p_region text) returns jsonb
language plpgsql security definer set search_path=public as $$
begin update profiles set region=left(nullif(trim(coalesce(p_region,'')),''),120) where id=auth.uid(); return jsonb_build_object('ok',true); end $$;
grant execute on function set_region to authenticated;
create or replace function my_region() returns text
language sql security definer stable set search_path=public as $$ select coalesce((select region from profiles where id=auth.uid()),'') $$;
grant execute on function my_region to authenticated;
notify pgrst, 'reload schema';
