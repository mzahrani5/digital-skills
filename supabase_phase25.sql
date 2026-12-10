-- المرحلة 25: مؤشرات استخدام المعلمين للمدير (أعداد وتواريخ فقط، دون أسماء طلاب أو بيانات)
create or replace function teacher_usage() returns jsonb language plpgsql security definer stable set search_path=public as $$
begin
  if not is_admin() then raise exception 'not allowed'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object(
      'id',p.id,
      'last_login',(select u.last_sign_in_at from auth.users u where u.id=p.id),
      'students',(select count(*) from students s where s.class_name like p.slug||'|%'),
      'subs',(select count(*) from submissions x where x.class_name like p.slug||'|%'),
      'subs7',(select count(*) from submissions x where x.class_name like p.slug||'|%' and x.completed_at>=now()-interval '7 days'),
      'last_sub',(select max(x.completed_at) from submissions x where x.class_name like p.slug||'|%')))
    from profiles p where p.role='teacher' and p.slug is not null),'[]'::jsonb);
end $$;
revoke all on function teacher_usage from public, anon;
grant execute on function teacher_usage to authenticated;
