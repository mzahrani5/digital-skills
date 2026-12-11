-- المرحلة 27: المشروع الذي موعده جمعة: التسليم حتى الخميس، والجمعة يُقبل "متأخر"، ثم يُغلق
create or replace function t_news(p_slug text) returns jsonb language sql security definer stable set search_path=public as $$
  select jsonb_build_object('ok',true,'news',coalesce((select jsonb_agg(x order by ts desc) from (
    select a.created_at ts, jsonb_build_object('text',a.text,
      'link','https://m-zahrani.com/?t='||a.slug||'&lesson='||a.lesson
             ||case when a.until is not null and extract(dow from a.until)=5
                    then '&due='||to_char(a.until-1,'YYYY-MM-DD')||'T23%3A59&late=mark' else '' end,
      'classes',to_jsonb(a.classes),'students',to_jsonb(coalesce(a.students,'{}'::text[])),'grade','الكل','until',a.until) x
      from assignments a where a.slug=p_slug and (a.until is null or a.until >= (now() at time zone 'Asia/Riyadh')::date)
    union all
    select n.created_at, jsonb_build_object('text',n.text,'link',coalesce(n.link,''),'classes',to_jsonb(n.classes),'students','[]'::jsonb,'grade','الكل','until',n.until)
      from announcements n join profiles p on p.id=n.owner where p.slug=p_slug and (n.until is null or n.until >= (now() at time zone 'Asia/Riyadh')::date)
  ) q),'[]'::jsonb)) $$;
grant execute on function t_news to anon, authenticated;
notify pgrst, 'reload schema';
