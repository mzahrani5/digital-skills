-- 32: مفتاح إيقاف/تشغيل استبيان أولياء الأمور
create table if not exists survey_cfg(id int primary key default 1 check(id=1), open boolean not null default true);
insert into survey_cfg(id,open) values(1,true) on conflict do nothing;
alter table survey_cfg enable row level security;
revoke all on survey_cfg from anon, authenticated;

create or replace function survey_open() returns boolean
language sql security definer stable set search_path=public as $$ select coalesce((select open from survey_cfg where id=1),true) $$;
grant execute on function survey_open() to anon, authenticated;

create or replace function survey_set_open(p_open boolean) returns void
language sql security definer set search_path=public as $$
  update survey_cfg set open=p_open where id=1 and exists(select 1 from profiles where id=auth.uid() and role='admin') $$;
grant execute on function survey_set_open(boolean) to authenticated;

create or replace function survey_submit(p_slug text, p_choice text, p_comment text, p_name text, p_cls text, p_src text)
returns jsonb language plpgsql security definer set search_path=public, extensions as $$
declare o uuid; c text; n text; k text; t text; rid bigint;
begin
  if not coalesce((select open from survey_cfg where id=1),true) then return jsonb_build_object('ok',false,'message','الاستبيان مغلق حاليًا، شكرًا لكم'); end if;
  if p_choice not in ('useful','notuseful') then return jsonb_build_object('ok',false,'message','اختر إجابة أولًا'); end if;
  c:=btrim(coalesce(p_comment,'')); if char_length(c)<3 then return jsonb_build_object('ok',false,'message','اكتب ملاحظتك أو تعليقك'); end if;
  c:=left(c,1200); n:=nullif(left(btrim(coalesce(p_name,'')),80),''); k:=nullif(left(btrim(coalesce(p_cls,'')),40),'');
  if (select count(*) from survey_resp where created_at>now()-interval '1 hour')>=120 then
    return jsonb_build_object('ok',false,'message','الاستبيان مشغول الآن، حاول بعد قليل'); end if;
  select id into o from profiles where slug=nullif(lower(coalesce(p_slug,'')),'') limit 1;
  if o is null then select id into o from profiles where role='admin' limit 1; end if;
  insert into survey_resp(owner,choice,comment,name,cls,src) values(o,p_choice,c,n,k,left(coalesce(p_src,''),20)) returning id into rid;
  t:='📝 استبيان جديد من ولي أمر'||E'\n'||
     case when p_choice='useful' then '✅ الموقع مفيد ونستمر عليه' else '❌ غير مفيد ونبقى على الشرح والأوراق' end||E'\n'||
     '💬 '||c||
     case when n is not null then E'\n'||'👤 '||n else '' end||
     case when k is not null then E'\n'||'🏫 '||k else '' end;
  begin perform tg_notify(o,t); exception when others then null; end;
  return jsonb_build_object('ok',true);
end $$;
grant execute on function survey_submit(text,text,text,text,text,text) to anon, authenticated;
notify pgrst, 'reload schema';
