-- المرحلة 21: محادثة مباشرة داخل الموقع (الزائر/الطالب ↔ المعلم صاحب الرابط، وبدون رابط ↔ المدير)
create table if not exists chat_threads(
  id uuid primary key default gen_random_uuid(),
  owner uuid not null references profiles(id) on delete cascade,
  vid text not null,
  name text,
  created_at timestamptz not null default now(),
  last_at timestamptz not null default now(),
  admin_unread int not null default 0,
  unique(owner,vid));
create table if not exists chat_msgs(
  id bigserial primary key,
  thread uuid not null references chat_threads(id) on delete cascade,
  from_admin boolean not null default false,
  body text not null,
  created_at timestamptz not null default now());
create index if not exists chat_msgs_thread on chat_msgs(thread,id);
alter table chat_threads enable row level security;
alter table chat_msgs enable row level security;
revoke all on chat_threads, chat_msgs from anon, authenticated;

create or replace function chat_owner(p_slug text) returns uuid language plpgsql security definer stable set search_path=public as $$
declare o uuid; begin
  if coalesce(p_slug,'')<>'' then select id into o from profiles where slug=p_slug and role='teacher' limit 1; end if;
  if o is null then select id into o from profiles where role='admin' limit 1; end if;
  return o; end $$;
revoke all on function chat_owner from public, anon, authenticated;

create or replace function chat_send(p_slug text, p_vid text, p_name text, p_body text) returns jsonb
language plpgsql security definer set search_path=public, extensions as $$
declare o uuid; t chat_threads; b text:=btrim(coalesce(p_body,'')); n text:=left(btrim(coalesce(p_name,'')),40); prev int; begin
  if length(coalesce(p_vid,'')) not between 8 and 64 then return jsonb_build_object('ok',false,'message','معرّف غير صالح'); end if;
  if length(b) not between 1 and 500 then return jsonb_build_object('ok',false,'message','اكتب رسالة لا تتجاوز ٥٠٠ حرف'); end if;
  o:=chat_owner(p_slug); if o is null then return jsonb_build_object('ok',false,'message','المحادثة غير متاحة'); end if;
  select * into t from chat_threads where owner=o and vid=p_vid;
  if not found then
    if (select count(*) from chat_threads where owner=o and created_at>now()-interval '1 hour')>=60 then return jsonb_build_object('ok',false,'message','المحادثة مشغولة الآن، حاول لاحقًا'); end if;
    insert into chat_threads(owner,vid,name) values(o,p_vid,nullif(n,'')) returning * into t; end if;
  if (select count(*) from chat_msgs where thread=t.id and not from_admin and created_at>now()-interval '10 minutes')>=12 then
    return jsonb_build_object('ok',false,'message','أرسلت رسائل كثيرة، انتظر قليلًا'); end if;
  prev:=t.admin_unread;
  insert into chat_msgs(thread,from_admin,body) values(t.id,false,b);
  update chat_threads set last_at=now(), admin_unread=admin_unread+1, name=coalesce(nullif(n,''),name) where id=t.id;
  if prev=0 then perform tg_notify(o,'💬 رسالة جديدة في المحادثة'||coalesce(' من '||nullif(n,''),'')||E'\n\n'||b); end if;
  return jsonb_build_object('ok',true); end $$;

create or replace function chat_poll(p_slug text, p_vid text, p_after bigint default 0) returns jsonb
language sql security definer stable set search_path=public as $$
  select jsonb_build_object('ok',true,'msgs',coalesce((select jsonb_agg(jsonb_build_object('id',m.id,'me',not m.from_admin,'body',m.body,'at',m.created_at) order by m.id)
    from chat_msgs m join chat_threads t on t.id=m.thread
    where t.owner=chat_owner(p_slug) and t.vid=p_vid and m.id>coalesce(p_after,0)),'[]'::jsonb)) $$;

create or replace function chat_inbox() returns jsonb language sql security definer stable set search_path=public as $$
  select coalesce(jsonb_agg(x order by (x->>'last_at') desc),'[]'::jsonb) from (
    select jsonb_build_object('id',t.id,'name',coalesce(t.name,'زائر'),'last_at',t.last_at,'unread',t.admin_unread,
      'last',(select body from chat_msgs m where m.thread=t.id order by id desc limit 1)) x
    from chat_threads t where t.owner=auth.uid() order by t.last_at desc limit 100) q $$;

create or replace function chat_thread(p_tid uuid) returns jsonb language plpgsql security definer set search_path=public as $$
declare t chat_threads; begin
  select * into t from chat_threads where id=p_tid and owner=auth.uid();
  if not found then return jsonb_build_object('ok',false); end if;
  update chat_threads set admin_unread=0 where id=t.id;
  return jsonb_build_object('ok',true,'name',coalesce(t.name,'زائر'),'msgs',coalesce((select jsonb_agg(jsonb_build_object('id',m.id,'me',m.from_admin,'body',m.body,'at',m.created_at) order by m.id) from chat_msgs m where m.thread=t.id),'[]'::jsonb)); end $$;

create or replace function chat_reply(p_tid uuid, p_body text) returns jsonb language plpgsql security definer set search_path=public as $$
declare t chat_threads; b text:=btrim(coalesce(p_body,'')); begin
  if length(b) not between 1 and 1000 then return jsonb_build_object('ok',false); end if;
  select * into t from chat_threads where id=p_tid and owner=auth.uid();
  if not found then return jsonb_build_object('ok',false); end if;
  insert into chat_msgs(thread,from_admin,body) values(t.id,true,b);
  update chat_threads set last_at=now(), admin_unread=0 where id=t.id;
  return jsonb_build_object('ok',true); end $$;

create or replace function chat_delete(p_tid uuid) returns void language sql security definer set search_path=public as $$
  delete from chat_threads where id=p_tid and owner=auth.uid() $$;

revoke all on function chat_send, chat_poll, chat_inbox, chat_thread, chat_reply, chat_delete from public;
grant execute on function chat_send, chat_poll to anon, authenticated;
grant execute on function chat_inbox, chat_thread, chat_reply, chat_delete to authenticated;
