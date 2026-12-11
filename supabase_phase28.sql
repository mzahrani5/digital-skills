-- المرحلة 28: تنبيه بالبريد للمعلم المضاف عند وصول سؤال جديد من طالب
create extension if not exists pg_net with schema extensions;

create table if not exists app_secrets(name text primary key, value text not null);
alter table app_secrets enable row level security;
revoke all on app_secrets from anon, authenticated;

alter table profiles add column if not exists mail_notify boolean not null default true;
alter table chat_threads add column if not exists mail_at timestamptz;

create or replace function set_mail_notify(p_on boolean) returns jsonb
language plpgsql security definer set search_path=public as $$
begin update profiles set mail_notify=coalesce(p_on,true) where id=auth.uid(); return jsonb_build_object('ok',true); end $$;
grant execute on function set_mail_notify to authenticated;
create or replace function my_mail_notify() returns boolean
language sql security definer stable set search_path=public as $$ select coalesce((select mail_notify from profiles where id=auth.uid()),true) $$;
grant execute on function my_mail_notify to authenticated;

create or replace function trg_chat_mail() returns trigger
language plpgsql security definer set search_path=public, extensions as $$
declare t chat_threads; p profiles; k text; em text; nm text; begin
  if new.from_admin then return new; end if;
  select * into t from chat_threads where id=new.thread;
  if t.mail_at is not null and t.mail_at > now()-interval '30 minutes' then return new; end if;
  select * into p from profiles where id=t.owner;
  if p.role is distinct from 'teacher' or p.mail_notify is not true then return new; end if;
  select value into k from app_secrets where name='resend'; if k is null then return new; end if;
  select email into em from auth.users where id=t.owner; if em is null then return new; end if;
  nm:=coalesce(nullif(t.name,''),'طالب');
  perform net.http_post(
    url:='https://api.resend.com/emails',
    headers:=jsonb_build_object('Authorization','Bearer '||k,'Content-Type','application/json'),
    body:=jsonb_build_object('from','منصة المهارات الرقمية <noreply@m-zahrani.com>','to',jsonb_build_array(em),
      'subject','سؤال جديد من '||nm,
      'html','<div dir="rtl" style="font-family:Tahoma,Arial;font-size:16px;line-height:1.8"><p>وصلك سؤال جديد من الطالب <b>'||replace(replace(nm,'<','&lt;'),'>','&gt;')||'</b>:</p><blockquote style="border-right:4px solid #1f6fb2;margin:0;padding:6px 12px;background:#f2f6fb">'||replace(replace(left(new.body,300),'<','&lt;'),'>','&gt;')||'</blockquote><p><a href="https://m-zahrani.com/admin/">افتح لوحتك ← المحادثات للرد</a></p></div>'));
  update chat_threads set mail_at=now() where id=t.id;
  return new;
exception when others then return new; end $$;

drop trigger if exists chat_mail on chat_msgs;
create trigger chat_mail after insert on chat_msgs for each row execute function trg_chat_mail();
notify pgrst, 'reload schema';
