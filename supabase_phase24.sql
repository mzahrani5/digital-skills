-- المرحلة 24: الاختبار النهائي للمعلمين المضافين
create table if not exists exam_results(
  id bigserial primary key,
  class_name text not null, student_name text not null, exam_id text not null,
  lessons text, score numeric, total numeric, pct numeric,
  tasks text, report text, late boolean default false, steps jsonb,
  at timestamptz not null default now(),
  unique(class_name, student_name, exam_id));
alter table exam_results enable row level security;
revoke all on exam_results from anon;
drop policy if exists exam_results_sel on exam_results;
create policy exam_results_sel on exam_results for select to authenticated using (_can_class(class_name));
drop policy if exists exam_results_del on exam_results;
create policy exam_results_del on exam_results for delete to authenticated using (_can_class(class_name));
grant select, delete on exam_results to authenticated;

create or replace function exam_submit(p_name text, p_class text, p_exam text, p_lessons text, p_score numeric, p_total numeric, p_pct numeric, p_tasks text, p_report text, p_late boolean, p_steps jsonb)
returns jsonb language plpgsql security definer set search_path=public as $$
declare n text:=regexp_replace(trim(coalesce(p_name,'')),'\s+',' ','g'); old numeric; begin
  if n='' or coalesce(p_class,'')='' or coalesce(p_exam,'')='' then return jsonb_build_object('ok',false,'status','error','message','بيانات ناقصة'); end if;
  if not exists(select 1 from students where class_name=p_class and full_name=n) then
    return jsonb_build_object('ok',false,'status','error','message','الاسم غير موجود في الفصل'); end if;
  select score into old from exam_results where class_name=p_class and student_name=n and exam_id=p_exam;
  if found then return jsonb_build_object('ok',false,'status','duplicate','score',old); end if;
  insert into exam_results(class_name,student_name,exam_id,lessons,score,total,pct,tasks,report,late,steps)
    values(p_class,n,p_exam,left(p_lessons,300),p_score,p_total,p_pct,left(p_tasks,4000),left(p_report,20000),coalesce(p_late,false),p_steps);
  return jsonb_build_object('ok',true,'status','saved'); end $$;
grant execute on function exam_submit to anon, authenticated;

create or replace function parent_exams(p_code text) returns jsonb
language sql security definer stable set search_path=public as $$
  select coalesce((select jsonb_agg(jsonb_build_object('at',e.at,'title',coalesce(nullif(e.lessons,''),'الاختبار النهائي'),'lessons',e.lessons,'score',e.score,'total',e.total,'pct',e.pct) order by e.at)
    from students s join exam_results e on e.class_name=s.class_name and e.student_name=s.full_name
    where replace(s.parent_code,'-','')=upper(regexp_replace(coalesce(p_code,''),'[^A-Za-z0-9]','','g'))),'[]'::jsonb) $$;
grant execute on function parent_exams to anon, authenticated;
grant execute on function _can_class(text) to authenticated;
notify pgrst, 'reload schema';
