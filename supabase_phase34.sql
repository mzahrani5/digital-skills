-- 34: وجهة مستقلة للشهادة العامة (قروب أو قناة «بوابة المهارات الرقمية») في التلجرام
alter table tg_cfg add column if not exists pub_chat text;

create or replace function get_telegram() returns jsonb language sql security definer stable set search_path=public as $$
  select coalesce((select jsonb_build_object('on',enabled,'chat',chat_id,'has',true,'pub',coalesce(pub_chat,'')) from tg_cfg where owner=auth.uid()),'{"has":false}'::jsonb) $$;
revoke all on function get_telegram from public, anon; grant execute on function get_telegram to authenticated;

create or replace function set_tg_pub(p_chat text) returns jsonb
language plpgsql security definer set search_path=public as $$
begin
  if auth.uid() is null then return jsonb_build_object('ok',false); end if;
  if coalesce(p_chat,'')<>'' and p_chat !~ '^(-?\d{4,}|@[A-Za-z][A-Za-z0-9_]{4,})$' then return jsonb_build_object('ok',false,'message','المعرّف غير صحيح. اكتب @اسم_القناة أو رقم القروب (يبدأ غالبًا بـ -100).'); end if;
  update tg_cfg set pub_chat=nullif(p_chat,'') where owner=auth.uid();
  return jsonb_build_object('ok',true); end $$;
revoke all on function set_tg_pub(text) from public, anon; grant execute on function set_tg_pub(text) to authenticated;

create or replace function tg_photo(p_url text, p_caption text) returns jsonb
language plpgsql security definer set search_path=public, extensions as $$
declare c record; cap text:=coalesce(p_caption,''); long boolean; dest text; begin
  if auth.uid() is null then return jsonb_build_object('ok',false,'message','سجّل الدخول أولًا'); end if;
  select * into c from tg_cfg where owner=auth.uid() and enabled;
  if not found then return jsonb_build_object('ok',false,'message','فعّل ربط التلجرام أولًا من الإعدادات'); end if;
  if coalesce(p_url,'') !~ '^https://[a-z0-9]+\.supabase\.co/storage/v1/object/public/tgpics/' then return jsonb_build_object('ok',false,'message','رابط الصورة غير صحيح'); end if;
  dest:=coalesce(nullif(c.pub_chat,''),c.chat_id); long:=length(cap)>1000;
  perform net.http_post(url:='https://api.telegram.org/bot'||c.token||'/sendPhoto',
    body:=jsonb_build_object('chat_id',dest,'photo',p_url,'caption',case when long then null else cap end),
    headers:='{"Content-Type":"application/json"}'::jsonb);
  if long then
    perform net.http_post(url:='https://api.telegram.org/bot'||c.token||'/sendMessage',
      body:=jsonb_build_object('chat_id',dest,'text',cap),
      headers:='{"Content-Type":"application/json"}'::jsonb);
  end if;
  return jsonb_build_object('ok',true);
exception when others then return jsonb_build_object('ok',false,'message','تعذّر الإرسال'); end $$;
revoke all on function tg_photo(text,text) from public, anon; grant execute on function tg_photo(text,text) to authenticated;
notify pgrst, 'reload schema';
