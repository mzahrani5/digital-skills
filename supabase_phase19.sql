-- مدة صلاحية المعلم
alter table profiles add column if not exists expires_at date;

drop function if exists approve_join(uuid,int[]);
create or replace function approve_join(p_user uuid, p_grades int[], p_expires date default null) returns jsonb language plpgsql security definer set search_path=public as $$
declare r join_requests; b text; sg text; gr int[]:=coalesce(p_grades,'{4,5,6}'::int[]); begin
  if not is_admin() then raise exception 'not allowed'; end if;
  select * into r from join_requests where user_id=p_user;
  if not found then return jsonb_build_object('ok',false,'message','الطلب غير موجود.'); end if;
  if exists(select 1 from profiles where id=p_user) then delete from join_requests where user_id=p_user; return jsonb_build_object('ok',true); end if;
  b:=regexp_replace(lower(split_part(r.email,'@',1)),'[^a-z0-9-]','','g');
  if b !~ '^[a-z]' then b:='t'||b; end if; b:=left(b,16);
  if length(b)<3 then b:='t'||substr(md5(random()::text),1,4); end if;
  sg:=b; while exists(select 1 from profiles where slug=sg) loop sg:=b||floor(random()*900+100)::int; end loop;
  insert into profiles(id,full_name,role,active,grade,grades,slug,school,expires_at) values(p_user,r.full_name,'teacher',true,gr[1],gr,sg,nullif(r.school,''),p_expires);
  delete from join_requests where user_id=p_user;
  return jsonb_build_object('ok',true); end $$;
revoke all on function approve_join(uuid,int[],date) from public, anon;
grant execute on function approve_join(uuid,int[],date) to authenticated;

create or replace function admin_set_expiry(p_id uuid, p_date date) returns void language plpgsql security definer set search_path=public as $$
begin if not is_admin() then raise exception 'not allowed'; end if;
  update profiles set expires_at=p_date where id=p_id and role='teacher'; end $$;
revoke all on function admin_set_expiry from public, anon;
grant execute on function admin_set_expiry to authenticated;
