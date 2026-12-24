-- 33: إرسال الشهادة العامة (صورة + نص) مباشرة إلى تيليجرام من لوحة الإدارة
insert into storage.buckets(id,name,public) values('tgpics','tgpics',true) on conflict(id) do update set public=true;
drop policy if exists "tgpics insert" on storage.objects;
drop policy if exists "tgpics delete" on storage.objects;
create policy "tgpics insert" on storage.objects for insert to authenticated with check (bucket_id='tgpics');
create policy "tgpics delete" on storage.objects for delete to authenticated using (bucket_id='tgpics');

create or replace function tg_photo(p_url text, p_caption text) returns jsonb
language plpgsql security definer set search_path=public, extensions as $$
declare c record; cap text:=coalesce(p_caption,''); long boolean; begin
  if auth.uid() is null then return jsonb_build_object('ok',false,'message','سجّل الدخول أولًا'); end if;
  select * into c from tg_cfg where owner=auth.uid() and enabled;
  if not found then return jsonb_build_object('ok',false,'message','فعّل ربط التلجرام أولًا من الإعدادات'); end if;
  if coalesce(p_url,'') !~ '^https://[a-z0-9]+\.supabase\.co/storage/v1/object/public/tgpics/' then return jsonb_build_object('ok',false,'message','رابط الصورة غير صحيح'); end if;
  long:=length(cap)>1000;
  perform net.http_post(url:='https://api.telegram.org/bot'||c.token||'/sendPhoto',
    body:=jsonb_build_object('chat_id',c.chat_id,'photo',p_url,'caption',case when long then null else cap end),
    headers:='{"Content-Type":"application/json"}'::jsonb);
  if long then
    perform net.http_post(url:='https://api.telegram.org/bot'||c.token||'/sendMessage',
      body:=jsonb_build_object('chat_id',c.chat_id,'text',cap),
      headers:='{"Content-Type":"application/json"}'::jsonb);
  end if;
  return jsonb_build_object('ok',true);
exception when others then return jsonb_build_object('ok',false,'message','تعذّر الإرسال'); end $$;
revoke all on function tg_photo(text,text) from public, anon;
grant execute on function tg_photo(text,text) to authenticated;
notify pgrst, 'reload schema';
