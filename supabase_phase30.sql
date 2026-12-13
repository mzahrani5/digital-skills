-- 30: متابعة مشاهدة شهادات أولياء الأمور (ظهرت / فُتحت)
alter table certs
  add column if not exists banner_count int not null default 0,
  add column if not exists open_count int not null default 0,
  add column if not exists first_open timestamptz,
  add column if not exists last_open timestamptz,
  add column if not exists last_banner timestamptz;

create or replace function cert_seen(p_class text, p_name text, p_kind text) returns void
language plpgsql security definer set search_path=public as $$
begin
  if p_kind='open' then
    update certs set open_count=open_count+1, last_open=now(), first_open=coalesce(first_open,now())
     where cert_norm(class_name)=cert_norm(p_class) and cert_norm(student_name)=cert_norm(p_name)
       and issued_at > now() - interval '7 days';
  else
    update certs set banner_count=banner_count+1, last_banner=now()
     where cert_norm(class_name)=cert_norm(p_class) and cert_norm(student_name)=cert_norm(p_name)
       and issued_at > now() - interval '7 days';
  end if;
end $$;

create or replace function cert_status(p_class text) returns jsonb
language sql security definer set search_path=public stable as $$
  select case when _can_class(p_class)
    then coalesce((select jsonb_agg(jsonb_build_object('name',student_name,'term',term,'year',year,
           'opens',open_count,'banners',banner_count,'last_open',last_open,'last_banner',last_banner)) from certs where class_name=p_class),'[]'::jsonb)
    else '[]'::jsonb end
$$;

create or replace function cert_recent(p_since timestamptz) returns jsonb
language sql security definer set search_path=public stable as $$
  select coalesce(jsonb_agg(jsonb_build_object('name',student_name,'cls',class_label,'opens',open_count,'at',last_open) order by last_open desc),'[]'::jsonb)
  from certs where last_open > p_since and _can_class(class_name)
$$;

grant execute on function cert_status(text), cert_recent(timestamptz) to authenticated;
grant execute on function cert_seen(text,text,text) to anon, authenticated;
notify pgrst, 'reload schema';
