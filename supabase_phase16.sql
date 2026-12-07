-- إشعارات تيليجرام عند ورود طلب فرصة أخرى (لكل معلم بوته الخاص)
create extension if not exists pg_net with schema extensions;
create table if not exists tg_cfg(owner uuid primary key references profiles(id) on delete cascade, token text not null, chat_id text not null, enabled boolean not null default true);
alter table tg_cfg enable row level security;
revoke all on tg_cfg from anon, authenticated;

create or replace function set_telegram(p_token text, p_chat text, p_on boolean default true) returns jsonb
language plpgsql security definer set search_path=public as $$
begin
  if auth.uid() is null then return jsonb_build_object('ok',false); end if;
  if coalesce(p_token,'')!~'^\d{6,}:[A-Za-z0-9_-]{30,}$' then return jsonb_build_object('ok',false,'message','رمز البوت غير صحيح.'); end if;
  if coalesce(p_chat,'')!~'^-?\d{4,}$' then return jsonb_build_object('ok',false,'message','معرّف المحادثة غير صحيح.'); end if;
  insert into tg_cfg(owner,token,chat_id,enabled) values(auth.uid(),p_token,p_chat,coalesce(p_on,true))
   on conflict(owner) do update set token=excluded.token, chat_id=excluded.chat_id, enabled=excluded.enabled;
  return jsonb_build_object('ok',true); end $$;
create or replace function get_telegram() returns jsonb language sql security definer stable set search_path=public as $$
  select coalesce((select jsonb_build_object('on',enabled,'chat',chat_id,'has',true) from tg_cfg where owner=auth.uid()),'{"has":false}'::jsonb) $$;
create or replace function clear_telegram() returns void language sql security definer set search_path=public as $$
  delete from tg_cfg where owner=auth.uid() $$;
revoke all on function set_telegram, get_telegram, clear_telegram from public, anon;
grant execute on function set_telegram, get_telegram, clear_telegram to authenticated;

create or replace function tg_notify(p_owner uuid, p_text text) returns void
language plpgsql security definer set search_path=public, extensions as $$
declare c record; begin
  select * into c from tg_cfg where owner=p_owner and enabled;
  if not found then return; end if;
  perform net.http_post(url:='https://api.telegram.org/bot'||c.token||'/sendMessage',
    body:=jsonb_build_object('chat_id',c.chat_id,'text',p_text),
    headers:='{"Content-Type":"application/json"}'::jsonb);
exception when others then null; end $$;
revoke all on function tg_notify from public, anon, authenticated;

create or replace function trg_chance_notify() returns trigger language plpgsql security definer set search_path=public as $$
declare o uuid; cn text; begin
  if coalesce(new.status,'')<>'جديد' then return new; end if;
  if position('|' in new.class_name)>0 then
    select id into o from profiles where slug=split_part(new.class_name,'|',1) limit 1; cn:=split_part(new.class_name,'|',2);
  else select id into o from profiles where role='admin' limit 1; cn:=new.class_name; end if;
  if o is null then return new; end if;
  perform tg_notify(o,'🔁 طلب فرصة أخرى'||E'\n👤 '||coalesce(new.student_name,'')||' — '||cn||E'\n📘 '||coalesce(new.lesson_title,new.lesson_code,'')||E'\n📊 الدرجة: '||coalesce(new.score::text,'—')||' من 10'||case when coalesce(new.reason,'')<>'' then E'\n💬 '||new.reason else '' end);
  return new; end $$;
drop trigger if exists chance_notify on chance_requests;
create trigger chance_notify after insert on chance_requests for each row execute function trg_chance_notify();

-- ردود استبيان الموقع (رسائل الزوار) + إشعار للمدير
create table if not exists survey_replies(
  id bigserial primary key, created_at timestamptz not null default now(), dev text, role text, ease int,
  useful text, problem text, suggest text, contact text);
alter table survey_replies enable row level security;
drop policy if exists survey_admin on survey_replies;
create policy survey_admin on survey_replies for select to authenticated using (is_admin());
grant select on survey_replies to authenticated;

create or replace function submit_survey(p jsonb) returns jsonb language plpgsql security definer set search_path=public as $$
declare r text:=p->>'role'; e int:=round(coalesce((p->>'ease')::numeric,0)); u text; d text:=left(regexp_replace(coalesce(p->>'dev',''),'[^A-Za-z0-9]','','g'),40);
  pr text:=left(trim(coalesce(p->>'problem','')),300); sg text:=left(trim(coalesce(p->>'suggest','')),400); ct text:='';
  upd boolean:=false; adm uuid; n int; begin
  if coalesce(p->>'website','')<>'' then return jsonb_build_object('ok',true); end if;
  if r is null or r not in ('طالب','ولي أمر','زائر') or e<1 or e>5 then return jsonb_build_object('ok',false); end if;
  select string_agg(x,'، ') into u from jsonb_array_elements_text(coalesce(p->'useful','[]'::jsonb)) x;
  if coalesce(p->>'inquiry','')='yes' then ct:=left(regexp_replace(coalesce(p->>'contact',''),'[\s-]','','g'),20); if ct!~'^\+?\d{9,15}$' then return jsonb_build_object('ok',false); end if; end if;
  if d<>'' and exists(select 1 from survey_replies where dev=d) then
    update survey_replies set created_at=now(),role=r,ease=e,useful=u,problem=pr,suggest=sg,contact=ct where dev=d; upd:=true;
  else insert into survey_replies(dev,role,ease,useful,problem,suggest,contact) values(d,r,e,u,pr,sg,ct); end if;
  select count(*) into n from survey_replies;
  select id into adm from profiles where role='admin' limit 1;
  if adm is not null then perform tg_notify(adm,(case when upd then '✏️ عدّل مشارك رده على الاستبيان' else '📋 رد جديد على استبيان الموقع' end)||E'\n👤 '||r||E'\n⭐ سهولة الاستخدام: '||e||' من 5'
    ||case when coalesce(u,'')<>'' then E'\n👍 الأكثر فائدة: '||u else '' end||case when pr<>'' then E'\n⚠️ مشكلة: '||pr else '' end
    ||case when sg<>'' then E'\n💡 اقتراح: '||sg else '' end||case when ct<>'' then E'\n📨 للرد على الاستفسار: '||ct else '' end||E'\n📊 عدد الردود الآن: '||n); end if;
  return jsonb_build_object('ok',true); end $$;
grant execute on function submit_survey to anon, authenticated;

create or replace function test_telegram() returns jsonb language plpgsql security definer set search_path=public as $$
begin
  if auth.uid() is null then return jsonb_build_object('ok',false); end if;
  perform tg_notify(auth.uid(),'🔔 تجربة: هكذا تصلك الإشعارات من لوحة المعلم.');
  return jsonb_build_object('ok',true); end $$;
revoke all on function test_telegram from public, anon;
grant execute on function test_telegram to authenticated;
