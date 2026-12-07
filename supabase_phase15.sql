-- رموز أولياء الأمور
alter table students add column if not exists parent_code text;
alter table students add column if not exists parent_consent timestamptz;
create unique index if not exists students_parent_code_u on students(parent_code) where parent_code is not null;

create or replace function teacher_make_codes() returns integer language plpgsql security definer set search_path=public as $$
declare r record; c text; n int:=0; abc text:='ABCDEFGHJKMNPQRSTUVWXYZ23456789'; i int; begin
  for r in select id,class_name from students where parent_code is null loop
    if not _can_class(r.class_name) then continue; end if;
    loop c:=''; for i in 1..8 loop c:=c||substr(abc,1+floor(random()*length(abc))::int,1); end loop;
      c:=substr(c,1,4)||'-'||substr(c,5,4);
      begin update students set parent_code=c where id=r.id; n:=n+1; exit; exception when unique_violation then null; end;
    end loop;
  end loop; return n; end $$;
create or replace function teacher_codes(p_class text) returns jsonb language plpgsql security definer stable set search_path=public as $$
begin
  if not _can_class(p_class) then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('name',full_name,'code',parent_code) order by full_name) from students where class_name=p_class and parent_code is not null),'[]'::jsonb); end $$;
revoke all on function teacher_make_codes, teacher_codes from public, anon;
grant execute on function teacher_make_codes, teacher_codes to authenticated;

create or replace function parent_report(p_code text, p_consent boolean default false) returns jsonb
language plpgsql security definer set search_path=public as $$
declare s record; c text:=upper(regexp_replace(coalesce(p_code,''),'[^A-Za-z0-9]','','g')); begin
  if length(c)<>8 then return jsonb_build_object('ok',false,'status','invalid'); end if;
  select * into s from students where replace(parent_code,'-','')=c;
  if not found then perform pg_sleep(0.7); return jsonb_build_object('ok',false,'status','invalid'); end if;
  if s.parent_consent is null then
    if not coalesce(p_consent,false) then return jsonb_build_object('ok',false,'status','consent'); end if;
    update students set parent_consent=now() where id=s.id; end if;
  return jsonb_build_object('ok',true,
    'student',jsonb_build_object('name',s.full_name,'cls',case when position('|' in s.class_name)>0 then split_part(s.class_name,'|',2) else s.class_name end),
    'lessons',coalesce((select jsonb_agg(jsonb_build_object('id',lesson_code,'title',lesson_title,'at',completed_at,'score',score) order by completed_at)
        from submissions where student_id=s.id),'[]'::jsonb)); end $$;
grant execute on function parent_report to anon, authenticated;

-- الإعلانات
create table if not exists announcements(
  id bigserial primary key, owner uuid not null default auth.uid() references profiles(id) on delete cascade,
  text text not null, link text, classes text[] not null default '{}', until date, created_at timestamptz not null default now());
alter table announcements enable row level security;
drop policy if exists ann_own on announcements;
create policy ann_own on announcements for all to authenticated using (owner=auth.uid()) with check (owner=auth.uid());
grant select, insert, update, delete on announcements to authenticated;
grant usage on sequence announcements_id_seq to authenticated;

create or replace function t_news(p_slug text) returns jsonb language sql security definer stable set search_path=public as $$
  select jsonb_build_object('ok',true,'news',coalesce((select jsonb_agg(x order by ts desc) from (
    select a.created_at ts, jsonb_build_object('text',a.text,'link','https://m-zahrani.com/?t='||a.slug||'&lesson='||a.lesson,'classes',to_jsonb(a.classes),'grade','الكل','until',a.until) x
      from assignments a where a.slug=p_slug and (a.until is null or a.until >= (now() at time zone 'Asia/Riyadh')::date)
    union all
    select n.created_at, jsonb_build_object('text',n.text,'link',coalesce(n.link,''),'classes',to_jsonb(n.classes),'grade','الكل','until',n.until)
      from announcements n join profiles p on p.id=n.owner where p.slug=p_slug and (n.until is null or n.until >= (now() at time zone 'Asia/Riyadh')::date)
  ) q),'[]'::jsonb)) $$;
grant execute on function t_news to anon, authenticated;

-- كشف الدرجات
create table if not exists kashf(owner uuid primary key default auth.uid() references profiles(id) on delete cascade,
  data text, saved_at bigint not null default 0, logo text, logo_at bigint not null default 0);
alter table kashf enable row level security;
revoke all on kashf from anon, authenticated;
create or replace function kashf_get(p_since bigint, p_logo_since bigint) returns jsonb language plpgsql security definer stable set search_path=public as $$
declare k kashf; o jsonb; begin
  if auth.uid() is null then return jsonb_build_object('ok',false,'status','pin'); end if;
  select * into k from kashf where owner=auth.uid();
  o:=jsonb_build_object('ok',true,'savedAt',coalesce(k.saved_at,0),'logoAt',coalesce(k.logo_at,0));
  if coalesce(k.saved_at,0)>coalesce(p_since,0) then o:=o||jsonb_build_object('data',k.data); end if;
  if coalesce(k.logo_at,0)>coalesce(p_logo_since,0) then o:=o||jsonb_build_object('logo',coalesce(k.logo,'')); end if;
  return o; end $$;
create or replace function kashf_set(p_data text, p_saved_at bigint, p_logo text, p_logo_at bigint) returns jsonb language plpgsql security definer set search_path=public as $$
declare k kashf; begin
  if auth.uid() is null then return jsonb_build_object('ok',false,'status','pin'); end if;
  insert into kashf(owner) values(auth.uid()) on conflict do nothing;
  select * into k from kashf where owner=auth.uid();
  if p_data is not null then
    if length(p_data)>3000000 or coalesce(p_saved_at,0)=0 then return jsonb_build_object('ok',false,'message','بيانات الكشف غير صالحة.'); end if;
    if p_saved_at<k.saved_at then return jsonb_build_object('ok',true,'stale',true,'savedAt',k.saved_at,'logoAt',k.logo_at); end if;
    update kashf set data=p_data, saved_at=p_saved_at where owner=auth.uid(); end if;
  if p_logo is not null and coalesce(p_logo_at,0)>=k.logo_at then update kashf set logo=left(p_logo,600000), logo_at=p_logo_at where owner=auth.uid(); end if;
  select * into k from kashf where owner=auth.uid();
  return jsonb_build_object('ok',true,'savedAt',k.saved_at,'logoAt',k.logo_at); end $$;
revoke all on function kashf_get, kashf_set from public, anon;
grant execute on function kashf_get, kashf_set to authenticated;
