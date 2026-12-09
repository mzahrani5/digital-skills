-- المرحلة 22: رقم تواصل اختياري في المحادثة (يشغَّل بعد المرحلة 21)
alter table chat_threads add column if not exists contact text;

create or replace function chat_contact(p_slug text, p_vid text, p_contact text) returns jsonb
language plpgsql security definer set search_path=public, extensions as $$
declare o uuid; c text:=regexp_replace(coalesce(p_contact,''),'[^0-9+]','','g'); t chat_threads; begin
  if length(c) not between 8 and 16 then return jsonb_build_object('ok',false,'message','رقم غير صحيح'); end if;
  o:=chat_owner(p_slug);
  select * into t from chat_threads where owner=o and vid=p_vid;
  if not found then return jsonb_build_object('ok',false); end if;
  update chat_threads set contact=c where id=t.id;
  perform tg_notify(o,'📞 ترك '||coalesce(t.name,'زائر')||' رقم تواصل: '||c);
  return jsonb_build_object('ok',true); end $$;

create or replace function chat_inbox() returns jsonb language sql security definer stable set search_path=public as $$
  select coalesce(jsonb_agg(x order by (x->>'last_at') desc),'[]'::jsonb) from (
    select jsonb_build_object('id',t.id,'name',coalesce(t.name,'زائر'),'last_at',t.last_at,'unread',t.admin_unread,'contact',t.contact,
      'last',(select body from chat_msgs m where m.thread=t.id order by id desc limit 1)) x
    from chat_threads t where t.owner=auth.uid() order by t.last_at desc limit 100) q $$;

create or replace function chat_thread(p_tid uuid) returns jsonb language plpgsql security definer set search_path=public as $$
declare t chat_threads; begin
  select * into t from chat_threads where id=p_tid and owner=auth.uid();
  if not found then return jsonb_build_object('ok',false); end if;
  update chat_threads set admin_unread=0 where id=t.id;
  return jsonb_build_object('ok',true,'name',coalesce(t.name,'زائر'),'contact',t.contact,'msgs',coalesce((select jsonb_agg(jsonb_build_object('id',m.id,'me',m.from_admin,'body',m.body,'at',m.created_at) order by m.id) from chat_msgs m where m.thread=t.id),'[]'::jsonb)); end $$;

revoke all on function chat_contact from public;
grant execute on function chat_contact to anon, authenticated;
