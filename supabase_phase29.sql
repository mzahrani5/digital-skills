-- 29: شهادات شكر لأولياء الأمور تظهر في صفحة الطالب أسبوعًا واحدًا بعد اعتماد المعلم
create or replace function cert_norm(t text) returns text language sql immutable as $$
  select lower(regexp_replace(translate(regexp_replace(coalesce(t,''),'[ً-ٟـ]','','g'),'أإآىة٠١٢٣٤٥٦٧٨٩','ااايه0123456789'),'\s+','','g'))
$$;

create table if not exists certs(
  id bigserial primary key,
  class_name text not null,
  class_label text,
  student_name text not null,
  term text not null,
  year text not null default '',
  body text not null,
  school text,
  teacher_name text,
  issued_at timestamptz not null default now(),
  unique(class_name, student_name, term, year)
);
alter table certs enable row level security;

create or replace function publish_certs(p_items jsonb) returns int
language plpgsql security definer set search_path=public as $$
declare it jsonb; n int:=0;
begin
  for it in select * from jsonb_array_elements(p_items) loop
    if not _can_class(it->>'class_name') then continue; end if;
    insert into certs(class_name,class_label,student_name,term,year,body,school,teacher_name)
    values(it->>'class_name',it->>'class_label',it->>'student_name',it->>'term',coalesce(it->>'year',''),it->>'body',it->>'school',it->>'teacher_name')
    on conflict (class_name,student_name,term,year) do update
      set body=excluded.body, school=excluded.school, teacher_name=excluded.teacher_name, class_label=excluded.class_label, issued_at=now();
    n:=n+1;
  end loop;
  return n;
end $$;

create or replace function unpublish_certs(p_items jsonb) returns int
language plpgsql security definer set search_path=public as $$
declare it jsonb; n int:=0; k int;
begin
  for it in select * from jsonb_array_elements(p_items) loop
    if not _can_class(it->>'class_name') then continue; end if;
    delete from certs where class_name=it->>'class_name' and student_name=it->>'student_name'
      and term=it->>'term' and year=coalesce(it->>'year','');
    get diagnostics k = row_count; n:=n+k;
  end loop;
  return n;
end $$;

create or replace function cert_status(p_class text) returns jsonb
language sql security definer set search_path=public stable as $$
  select case when _can_class(p_class)
    then coalesce((select jsonb_agg(jsonb_build_object('name',student_name,'term',term,'year',year)) from certs where class_name=p_class),'[]'::jsonb)
    else '[]'::jsonb end
$$;

create or replace function student_certs(p_class text, p_name text) returns jsonb
language sql security definer set search_path=public stable as $$
  select coalesce(jsonb_agg(jsonb_build_object('name',student_name,'cls',class_label,'term',term,'year',year,'body',body,'school',school,'teacher',teacher_name,'date',issued_at) order by issued_at desc),'[]'::jsonb)
  from certs where cert_norm(class_name)=cert_norm(p_class) and cert_norm(student_name)=cert_norm(p_name)
    and issued_at > now() - interval '7 days'
$$;

grant execute on function publish_certs(jsonb), unpublish_certs(jsonb), cert_status(text) to authenticated;
grant execute on function student_certs(text,text) to anon, authenticated;
notify pgrst, 'reload schema';
