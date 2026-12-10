-- المرحلة 23: نجوم الأسبوع للمعلمين المضافين
create table if not exists star_pub(
  owner uuid not null references profiles(id) on delete cascade,
  from_d date not null, to_d date not null,
  data jsonb not null, at timestamptz not null default now(),
  primary key(owner, from_d));
alter table star_pub enable row level security;
revoke all on star_pub from anon, authenticated;

create or replace function star_week() returns table(f date, t date) language sql stable as $$
  select d - ((extract(dow from d)::int + 1) % 7), d - ((extract(dow from d)::int + 1) % 7) + 5
  from (select (now() at time zone 'Asia/Riyadh')::date d) x $$;

create or replace function star_cands() returns jsonb language plpgsql security definer set search_path=public as $$
declare v_slug text; v_role text; wf date; wt date; r jsonb;
begin
  select slug, role into v_slug, v_role from profiles where id=auth.uid();
  if v_role is null then return jsonb_build_object('ok',false,'message','غير مسجّل'); end if;
  select f,t into wf,wt from star_week();
  with s as (
    select class_name cn, student_name nm, score sc, (completed_at at time zone 'Asia/Riyadh')::date d
    from submissions
    where score is not null and lesson_code !~ '-x$'
      and ((v_role='admin' and class_name not like '%|%') or (v_role<>'admin' and class_name like v_slug||'|%'))
  ), nw as (
    select cn, nm, count(*) n, round(avg(sc)::numeric,1) av, bool_and(sc>=10) perfect
    from s where d>=wf and d<=wt group by cn, nm
  ), bf as (
    select cn, nm, round(avg(sc)::numeric,1) av from s where d<wf group by cn, nm
  ), tp as (
    select nw.*, row_number() over (partition by cn order by perfect desc, n desc, av desc) rn from nw where av>=9
  ), up as (
    select nw.*, bf.av prev, round((nw.av-bf.av)::numeric,1) gain from nw join bf using(cn,nm)
    where nw.av>=7 and nw.av<9 and nw.av-bf.av>=2
  )
  select jsonb_build_object('ok',true,'week',jsonb_build_object('from',wf,'to',wt),
    'top',coalesce((select jsonb_agg(jsonb_build_object('k',cn||'|'||nm,'name',nm,'cls',split_part(cn,'|',2),'n',n,'avg',av,'perfect',perfect) order by cn, rn) from tp where rn<=5),'[]'::jsonb),
    'up',coalesce((select jsonb_agg(jsonb_build_object('k',cn||'|'||nm,'name',nm,'cls',split_part(cn,'|',2),'n',n,'avg',av,'prev',prev,'gain',gain) order by gain desc) from up),'[]'::jsonb))
  into r;
  return r;
end $$;
grant execute on function star_cands to authenticated;

create or replace function star_publish(p_pick jsonb, p_extra jsonb) returns jsonb language plpgsql security definer set search_path=public as $$
declare c jsonb; wf date; wt date; o jsonb:='{"top":[],"up":[],"extra":[]}'; x jsonb; k text;
begin
  c := star_cands(); if not (c->>'ok')::boolean then return c; end if;
  wf := (c->'week'->>'from')::date; wt := (c->'week'->>'to')::date;
  for x in select * from jsonb_array_elements(c->'top') loop
    if p_pick ? (x->>'k') then o := jsonb_set(o,'{top}',(o->'top')||jsonb_build_array(jsonb_build_object('n',x->>'name','c',x->>'cls','note',case when (x->>'n')::int>1 then (x->>'n')||' مشاريع' else '' end))); end if; end loop;
  for x in select * from jsonb_array_elements(c->'up') loop
    if p_pick ? (x->>'k') then o := jsonb_set(o,'{up}',(o->'up')||jsonb_build_array(jsonb_build_object('n',x->>'name','c',x->>'cls','note','+'||(x->>'gain')))); end if; end loop;
  for x in select * from jsonb_array_elements(coalesce(p_extra,'[]'::jsonb)) loop
    if length(coalesce(x->>'name',''))>1 then o := jsonb_set(o,'{extra}',(o->'extra')||jsonb_build_array(jsonb_build_object('n',left(x->>'name',60),'c',left(coalesce(x->>'cls',''),30),'note',left(coalesce(x->>'note',''),40)))); end if; end loop;
  o := o || jsonb_build_object('from',wf,'to',wt,'at',now(),'fx',false);
  insert into star_pub(owner,from_d,to_d,data) values(auth.uid(),wf,wt,o)
    on conflict (owner,from_d) do update set data=excluded.data, at=now();
  return jsonb_build_object('ok',true,'count',jsonb_array_length(o->'top')+jsonb_array_length(o->'up')+jsonb_array_length(o->'extra'));
end $$;
grant execute on function star_publish to authenticated;

create or replace function star_unpublish() returns jsonb language plpgsql security definer set search_path=public as $$
begin delete from star_pub where owner=auth.uid() and from_d=(select f from star_week()); return jsonb_build_object('ok',true); end $$;
grant execute on function star_unpublish to authenticated;

create or replace function t_stars(p_slug text) returns jsonb language sql security definer stable set search_path=public as $$
  select coalesce((select sp.data from star_pub sp join profiles p on p.id=sp.owner
    where p.slug=p_slug and sp.from_d >= (select f from star_week())-7 order by sp.from_d desc limit 1),'null'::jsonb) $$;
grant execute on function t_stars to anon, authenticated;
