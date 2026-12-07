-- طلبات انضمام المعلمين: المعلم يسجّل ويطلب، والمدير يقبل أو يرفض
create table if not exists join_requests(
  user_id uuid primary key, email text, full_name text, school text,
  status text not null default 'جديد', created_at timestamptz not null default now());
alter table join_requests enable row level security;
drop policy if exists jr_admin on join_requests;
create policy jr_admin on join_requests for select to authenticated using (is_admin());
grant select on join_requests to authenticated;

-- يُستدعى بعد دخول من ليس له حساب: ينشئ الطلب (مرة واحدة) ويعيد حالته
create or replace function request_join() returns jsonb language plpgsql security definer set search_path=public as $$
declare em text; nm text; sc text; r join_requests; adm uuid; begin
  if auth.uid() is null then return jsonb_build_object('status','none'); end if;
  if exists(select 1 from profiles where id=auth.uid()) then return jsonb_build_object('status','member'); end if;
  select * into r from join_requests where user_id=auth.uid();
  if found then return jsonb_build_object('status',r.status); end if;
  select lower(email), left(coalesce(raw_user_meta_data->>'full_name',''),80), left(coalesce(raw_user_meta_data->>'school',''),80) into em,nm,sc from auth.users where id=auth.uid();
  if coalesce(nm,'')='' then return jsonb_build_object('status','noname'); end if;
  insert into join_requests(user_id,email,full_name,school) values(auth.uid(),em,nm,sc);
  select id into adm from profiles where role='admin' limit 1;
  if adm is not null then perform tg_notify(adm,'👤 معلم جديد يطلب الانضمام'||E'\nالاسم: '||nm||case when sc<>'' then E'\nالمدرسة: '||sc else '' end||E'\nالبريد: '||em||E'\n\nافتح لوحة المعلم ← طلبات الانضمام للموافقة.'); end if;
  return jsonb_build_object('status','جديد'); end $$;
revoke all on function request_join from public, anon;
grant execute on function request_join to authenticated;

create or replace function approve_join(p_user uuid, p_grades int[]) returns jsonb language plpgsql security definer set search_path=public as $$
declare r join_requests; b text; sg text; gr int[]:=coalesce(p_grades,'{4,5,6}'::int[]); begin
  if not is_admin() then raise exception 'not allowed'; end if;
  select * into r from join_requests where user_id=p_user;
  if not found then return jsonb_build_object('ok',false,'message','الطلب غير موجود.'); end if;
  if exists(select 1 from profiles where id=p_user) then delete from join_requests where user_id=p_user; return jsonb_build_object('ok',true); end if;
  b:=regexp_replace(lower(split_part(r.email,'@',1)),'[^a-z0-9-]','','g');
  if b !~ '^[a-z]' then b:='t'||b; end if; b:=left(b,16);
  if length(b)<3 then b:='t'||substr(md5(random()::text),1,4); end if;
  sg:=b; while exists(select 1 from profiles where slug=sg) loop sg:=b||floor(random()*900+100)::int; end loop;
  insert into profiles(id,full_name,role,active,grade,grades,slug,school) values(p_user,r.full_name,'teacher',true,gr[1],gr,sg,nullif(r.school,''));
  delete from join_requests where user_id=p_user;
  return jsonb_build_object('ok',true); end $$;
create or replace function reject_join(p_user uuid) returns jsonb language plpgsql security definer set search_path=public as $$
begin if not is_admin() then raise exception 'not allowed'; end if;
  update join_requests set status='مرفوض' where user_id=p_user; return jsonb_build_object('ok',true); end $$;
revoke all on function approve_join, reject_join from public, anon;
grant execute on function approve_join, reject_join to authenticated;
