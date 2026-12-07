-- القبول التلقائي: أول طلب «فرصة أخرى» لكل طالب في كل درس يُقبل فورًا
create or replace function trg_chance_auto() returns trigger language plpgsql security definer set search_path=public as $$
begin
  if coalesce(new.status,'')<>'جديد' then return new; end if;
  if exists(select 1 from extra_chances e where e.class_name=new.class_name and e.student_name=new.student_name and e.lesson_code=new.lesson_code) then return new; end if;
  insert into extra_chances(class_name,student_name,lesson_code,lesson_title,previous_score,status,granted_at)
    values(new.class_name,new.student_name,new.lesson_code,new.lesson_title,new.score,'متاحة',now());
  new.status:='موافق';
  return new; end $$;
drop trigger if exists chance_auto on chance_requests;
create trigger chance_auto before insert on chance_requests for each row execute function trg_chance_auto();

-- الإشعار: يميّز المقبول تلقائيًا عن المنتظر للمراجعة
create or replace function trg_chance_notify() returns trigger language plpgsql security definer set search_path=public as $$
declare o uuid; cn text; hd text; begin
  if coalesce(new.status,'') not in ('جديد','موافق') then return new; end if;
  if position('|' in new.class_name)>0 then
    select id into o from profiles where slug=split_part(new.class_name,'|',1) limit 1; cn:=split_part(new.class_name,'|',2);
  else select id into o from profiles where role='admin' limit 1; cn:=new.class_name; end if;
  if o is null then return new; end if;
  hd:=case when new.status='موافق' then '✅ قُبل تلقائيًا طلب «فرصة أخرى» (أول طلب)' else '🔁 طلب فرصة أخرى' end;
  perform tg_notify(o,hd||E'\n👤 '||coalesce(new.student_name,'')||' — '||cn||E'\n📘 '||coalesce(new.lesson_title,new.lesson_code,'')||E'\n📊 الدرجة: '||coalesce(new.score::text,'—')||' من 10'||case when coalesce(new.reason,'')<>'' and new.status='جديد' then E'\n💬 '||new.reason else '' end);
  return new; end $$;
