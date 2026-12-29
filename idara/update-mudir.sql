-- ============================================================
--  منصة الإدارة المدرسية: اعتماد المدير من رابطه، وصلاحية «التعاميم فقط»
--  الصقه كاملًا في Supabase ثم SQL Editor ثم Run.
--  لا يحذف بيانات، ولا يغيّر الصلاحيات الحالية، وتشغيله مرة أخرى آمن.
-- ============================================================
begin;
alter table idara.managers drop constraint if exists managers_level_check;
alter table idara.managers add constraint managers_level_check check(level in('none','circ','approve','full'));

create or replace function idara.guard_view() returns void language plpgsql stable security definer set search_path='' as $$
begin if idara.level() not in('owner','full','approve') then raise exception 'NOT_ADMIN'; end if; end $$;

create or replace function idara.guard_item(i uuid) returns void language plpgsql stable security definer set search_path='' as $$
declare l text:=idara.level(); begin if l in('owner','full') then return; end if;
 if l='circ' and exists(select 1 from idara.items where id=i and section='circulars') then return; end if; raise exception 'NOT_ADMIN'; end $$;

create or replace function idara.say(a text, act text, i uuid, d text) returns void language sql security definer set search_path='' as $$
 insert into idara.log(actor,action,item_id,detail) values(case when a='الإدارة' and idara.level() in('circ','full') then coalesce((select name from idara.managers where uid=auth.uid()),a) else a end,act,i,left(coalesce(d,''),300)) $$;





create or replace function public.ida_signatures(p_item uuid) returns jsonb language plpgsql stable security definer set search_path='' as $$
begin if idara.level()='circ' then perform idara.guard_item(p_item); else perform idara.guard_view(); end if; return jsonb_build_object('approve',(select approve_sign from idara.items where id=p_item),
 'sigs',coalesce((select jsonb_object_agg(staff_id,signature) from idara.sigs where item_id=p_item and signature is not null),'{}')); end $$;

create or replace function public.ida_item(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; o idara.items; reset boolean:=false; begin
 if idara.level()='circ' then
  if p->>'id' is null then if p->>'section' is distinct from 'circulars' then raise exception 'NOT_ADMIN'; end if; else perform idara.guard_item((p->>'id')::uuid); end if;
  p:=p-'share'; -- إظهار الوثائق للزوار قرار الإدارة
  -- لا يشير إلا إلى ملفات سجل التعاميم
  if exists(select 1 from jsonb_array_elements(coalesce(p->'files','[]')) x where split_part(coalesce(x->>'p',''),'/',2)<>'circulars') then raise exception 'NOT_ADMIN'; end if;
 else perform idara.guard(); end if;
 if p->>'id' is null then
  perform idara.open_year(p->>'year'); perform pg_advisory_xact_lock(7741);
  insert into idara.items(year,section,no,title,body,f,files,mode,due,period,places,share)
   values(p->>'year',p->>'section',(select coalesce(max(no),0)+1 from idara.items where year=p->>'year' and section=p->>'section'),trim(p->>'title'),
   coalesce(p->>'body',''),coalesce(p->'f','{}'),coalesce(p->'files','[]'),coalesce(p->>'mode','none'),nullif(p->>'due','')::date,coalesce((p->>'period')::int,0),coalesce(p->'places','[]'),coalesce((p->>'share')::boolean,false)) returning * into i;
  update idara.items set digest=idara.dig(i) where id=i.id;
  perform idara.say('الإدارة','أضافت',i.id,i.title);
 else
  select * into o from idara.items where id=(p->>'id')::uuid for update; if o.id is null then raise exception 'GONE'; end if;
  perform idara.open_year(o.year); i:=o;
  if p?'title' then i.title:=trim(p->>'title'); end if; if p?'body' then i.body:=p->>'body'; end if;
  if p?'f' then i.f:=p->'f'; end if; if p?'files' then i.files:=p->'files'; end if;
  if p?'mode' then i.mode:=p->>'mode'; end if; if p?'due' then i.due:=nullif(p->>'due','')::date; end if;
  if p?'period' then i.period:=(p->>'period')::int; end if; if p?'share' then i.share:=(p->>'share')::boolean; end if; if p?'places' then i.places:=p->'places'; end if;
  i.digest:=idara.dig(i);
  -- أي تغيير في المحتوى بعد التوقيع يلغي التواقيع ويعيد طلبها
  if i.digest<>o.digest and (o.status='approved' or exists(select 1 from idara.sigs where item_id=o.id and state='signed')) then
   reset:=true; i.version:=o.version+1; i.approver:=null; i.approve_sign:=null; i.approved_at:=null;
   if o.status='approved' then i.status:=case when exists(select 1 from idara.sigs where item_id=o.id) then 'out' else 'draft' end; end if;
   update idara.sigs set state='pending',signature=null,signed_at=null,seen_at=null,digest=null,note=null where item_id=o.id;
   perform idara.say('الإدارة','عدّلت بعد التوقيع، فأُعيد طلب التواقيع',i.id,i.title);
  end if;
  update idara.items set title=i.title,body=i.body,f=i.f,files=i.files,mode=i.mode,due=i.due,period=i.period,share=i.share,places=i.places,digest=i.digest,version=i.version,status=i.status,
   approver=i.approver,approve_sign=i.approve_sign,approved_at=i.approved_at,updated_at=now() where id=i.id;
 end if; return jsonb_build_object('id',i.id,'reset',reset); end $$;

create or replace function public.ida_signers(p_item uuid, p_members jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare y text; begin perform idara.guard_item(p_item); select year into y from idara.items where id=p_item; perform idara.open_year(y);
 delete from idara.sigs where item_id=p_item and state<>'signed' and staff_id::text not in(select x->>'id' from jsonb_array_elements(p_members) x);
 insert into idara.sigs(item_id,staff_id,role,step,ord) select p_item,(x->>'id')::uuid,coalesce(x->>'role',''),greatest(1,coalesce((x->>'step')::int,1)),n from jsonb_array_elements(p_members) with ordinality q(x,n)
 on conflict(item_id,staff_id) do update set role=excluded.role,ord=excluded.ord,step=excluded.step;
 update idara.items set status='out' where id=p_item and status='approved' and exists(select 1 from idara.sigs where item_id=p_item and state<>'signed');
 return '{"ok":true}'; end $$;

create or replace function public.ida_send(p_item uuid, p_on boolean) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; begin perform idara.guard_item(p_item); select * into i from idara.items where id=p_item; perform idara.open_year(i.year);
 if i.status='approved' then raise exception 'APPROVED'; end if;
 update idara.items set status=case when p_on then 'out' else 'draft' end where id=p_item;
 perform idara.say('الإدارة',case when p_on then 'أرسلت للتوقيع' else 'سحبت من التوقيع' end,p_item,i.title); return '{"ok":true}'; end $$;

create or replace function public.ida_resign(p_item uuid, p_staff uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; begin perform idara.guard_item(p_item); select * into i from idara.items where id=p_item; perform idara.open_year(i.year);
 update idara.sigs set state='pending',signature=null,signed_at=null,digest=null,note=null where item_id=p_item and staff_id=p_staff;
 update idara.items set status='out',approver=null,approve_sign=null,approved_at=null where id=p_item and status='approved';
 perform idara.say('الإدارة','أعادت طلب التوقيع من '||(select name from idara.staff where id=p_staff),p_item,i.title); return '{"ok":true}'; end $$;

create or replace function public.ida_remind(p_staff uuid) returns jsonb language plpgsql security definer set search_path='' as $$
begin if idara.level()<>'circ' then perform idara.guard(); end if;
 update idara.sigs g set reminded_at=now(),reminds=reminds+1 from idara.items i where i.id=g.item_id and i.status='out' and g.staff_id=p_staff and g.state='pending' and idara.turn(i.id,g.step) and (idara.level()<>'circ' or i.section='circulars');
 update idara.staff set reminded_at=now() where id=p_staff; return '{"ok":true}'; end $$;

create or replace function public.ida_unused(p_files jsonb) returns jsonb language plpgsql stable security definer set search_path='' as $$
begin if idara.level()<>'circ' then perform idara.guard(); end if; return coalesce((select jsonb_agg(x) from jsonb_array_elements(p_files) x where not exists(select 1 from idara.items i, jsonb_array_elements(i.files) y where y->>'p'=x->>'p')),'[]'); end $$;

create or replace function public.ida_delete(p_kind text, p_id text) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; begin
 -- مسؤول التعاميم يحذف تعميمًا لم يوقّعه أحد ولم يُعتمد
 if idara.level()='circ' then
  if p_kind<>'item' then raise exception 'NOT_ADMIN'; end if; perform idara.guard_item(p_id::uuid);
  if exists(select 1 from idara.items where id=p_id::uuid and status='approved') or exists(select 1 from idara.sigs where item_id=p_id::uuid and state='signed') then raise exception 'HAS_SIGNS'; end if;
 else perform idara.guard(); end if;
 if p_kind='item' then select * into i from idara.items where id=p_id::uuid; perform idara.open_year(i.year); delete from idara.items where id=i.id; perform idara.say('الإدارة','حذفت',null,i.title); return jsonb_build_object('files',public.ida_unused(i.files));
 elsif p_kind='group' then delete from idara.groups where id=p_id::uuid;
 elsif p_kind='follow' then delete from idara.follow where id=p_id::uuid;
 elsif p_kind='link' then delete from idara.links where id=p_id::uuid;
 elsif p_kind='visit' then delete from idara.visits where id=p_id::uuid;
 elsif p_kind='section' then if exists(select 1 from idara.items where section=p_id) then raise exception 'NOT_EMPTY'; end if; delete from idara.sections where id=p_id;
 elsif p_kind='staff' then if exists(select 1 from idara.sigs where staff_id=p_id::uuid) then update idara.staff set active=false where id=p_id::uuid; else delete from idara.staff where id=p_id::uuid; end if;
 end if; return '{"ok":true}'; end $$;

create or replace function public.idara_viewer() returns boolean language sql stable security definer set search_path='' as $$ select idara.level() in('owner','full','approve') $$;

create or replace function public.idara_circ() returns boolean language sql stable security definer set search_path='' as $$ select idara.level()='circ' $$;

drop policy if exists idara_circ_read on storage.objects;
create policy idara_circ_read on storage.objects for select to authenticated using(bucket_id='idara' and split_part(name,'/',2)='circulars' and public.idara_circ());
drop policy if exists idara_circ_add on storage.objects;
create policy idara_circ_add on storage.objects for insert to authenticated with check(bucket_id='idara' and split_part(name,'/',2)='circulars' and public.idara_circ());

create or replace function idara.is_head(p uuid) returns boolean language sql stable security definer set search_path='' as $$
 select exists(select 1 from idara.settings where data->>'head'=p::text) $$;

create or replace function idara.ready(i idara.items) returns boolean language sql stable security definer set search_path='' as $$
 select i.status='out' and i.mode<>'none' and exists(select 1 from idara.sigs where item_id=i.id) and not exists(select 1 from idara.sigs where item_id=i.id and state<>'signed')
  and not exists(select 1 from idara.sections where id=i.section and data->>'k'='circ') and not exists(select 1 from idara.settings where coalesce(data->'locked','[]') ? i.year) $$;

create or replace function idara.circ_state(p_year text) returns jsonb language sql stable security definer set search_path='' as $$
 select jsonb_build_object('v',3,'level','circ','managers','[]'::jsonb,'usage',0,'visits','[]'::jsonb,'links','[]'::jsonb,'follow','[]'::jsonb,
 'settings',(select jsonb_strip_nulls(jsonb_build_object('school',data->'school','dept',data->'dept','principal',data->'principal','locked',data->'locked','calendar',data->'calendar')) from idara.settings),
 'years',coalesce((select jsonb_agg(y order by y desc) from (select distinct year y from idara.items where section='circulars') q),'[]'),
 'sections',coalesce((select jsonb_agg(data||jsonb_build_object('id',id,'ord',ord)) from idara.sections where id='circulars'),'[]'),
 'staff',coalesce((select jsonb_agg(jsonb_build_object('id',s.id,'name',s.name,'role',s.role,'phone',s.phone,'token',case when idara.is_head(s.id) then null else s.token end,'active',s.active,'reminded_at',s.reminded_at) order by s.name) from idara.staff s),'[]'),
 'items',coalesce((select jsonb_agg(to_jsonb(i)-'approve_sign' order by i.created_at desc) from idara.items i where i.year=p_year and i.section='circulars'),'[]'),
 'sigs',coalesce((select jsonb_agg(to_jsonb(g)-'signature' order by g.step,g.ord) from idara.sigs g join idara.items i on i.id=g.item_id where i.year=p_year and i.section='circulars'),'[]'),
 'groups',coalesce((select jsonb_agg(to_jsonb(g) order by g.name) from idara.groups g where g.year=p_year),'[]'),
 'log',coalesce((select jsonb_agg(to_jsonb(l) order by l.id desc) from (select x.* from idara.log x join idara.items i on i.id=x.item_id where i.section='circulars' order by x.id desc limit 80) l),'[]')) $$;

create or replace function public.ida_state(p_year text) returns jsonb language plpgsql stable security definer set search_path='' as $$
declare u bigint:=0; begin
 if idara.level()='circ' then return idara.circ_state(p_year); end if;
 perform idara.guard_view();
 begin execute 'select coalesce(sum((metadata->>''size'')::bigint),0) from storage.objects where bucket_id=''idara''' into u; exception when others then u:=0; end;
 return jsonb_build_object('v',3,'level',idara.level(),'managers',case when idara.level()='owner' then coalesce((select jsonb_agg(to_jsonb(m) order by m.created_at) from idara.managers m),'[]') else '[]'::jsonb end,'usage',u,'settings',(select data from idara.settings),
 'years',coalesce((select jsonb_agg(y order by y desc) from (select distinct year y from idara.items union select distinct year from idara.groups) q),'[]'),
 'sections',coalesce((select jsonb_agg(data||jsonb_build_object('id',id,'ord',ord) order by ord,id) from idara.sections),'[]'),
 'staff',coalesce((select jsonb_agg(to_jsonb(s)-'key'-'fails'-'fail_at' order by s.name) from idara.staff s),'[]'),
 'items',coalesce((select jsonb_agg(to_jsonb(i)-'approve_sign' order by i.created_at desc) from idara.items i where i.year=p_year),'[]'),
 'sigs',coalesce((select jsonb_agg(to_jsonb(g)-'signature' order by g.step,g.ord) from idara.sigs g join idara.items i on i.id=g.item_id where i.year=p_year),'[]'),
 'groups',coalesce((select jsonb_agg(to_jsonb(g) order by g.name) from idara.groups g where g.year=p_year),'[]'),
 'follow',coalesce((select jsonb_agg(to_jsonb(w) order by w.on_date desc,w.created_at desc) from idara.follow w join idara.items i on i.id=w.item_id where i.year=p_year),'[]'),
 'links',coalesce((select jsonb_agg(to_jsonb(l) order by l.created_at desc) from idara.links l where l.year=p_year),'[]'),
 'visits',coalesce((select jsonb_agg(to_jsonb(v) order by v.at desc) from idara.visits v where v.year=p_year),'[]'),
 'log',coalesce((select jsonb_agg(to_jsonb(l) order by l.id desc) from (select * from idara.log order by id desc limit 80) l),'[]')); end $$;

create or replace function public.idm_state(p_token text) returns jsonb language plpgsql security definer set search_path='' as $$
declare t idara.staff:=idara.who(p_token); begin update idara.staff set seen_at=now() where id=t.id;
 return jsonb_build_object('pub',idara.pub(),'me',jsonb_build_object('name',t.name,'role',t.role),
 'approve',case when idara.is_head(t.id) then coalesce((select jsonb_agg(jsonb_build_object('id',i.id,'year',i.year,'title',i.title,'sec',s.data->>'t','k',s.data->>'k','c',s.data->'c','version',i.version,'n',(select count(*) from idara.sigs where item_id=i.id)) order by i.created_at) from idara.items i join idara.sections s on s.id=i.section where idara.ready(i)),'[]') end,
 'items',coalesce((select jsonb_agg(jsonb_build_object('id',i.id,'year',i.year,'title',i.title,'sec',s.data->>'t','k',s.data->>'k','c',s.data->'c','mode',i.mode,'due',i.due,'f',i.f,'status',i.status,'n',jsonb_array_length(i.files),
   'state',g.state,'signed_at',g.signed_at,'note',g.note,'version',i.version) order by i.created_at desc) from idara.sigs g join idara.items i on i.id=g.item_id join idara.sections s on s.id=i.section where g.staff_id=t.id and i.status<>'draft' and (g.state='signed' or idara.turn(i.id,g.step))),'[]')); end $$;

create or replace function public.idm_open(p_token text, p_item uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare t idara.staff:=idara.who(p_token); i idara.items; g idara.sigs; begin
 select * into g from idara.sigs where item_id=p_item and staff_id=t.id; select * into i from idara.items where id=p_item and status<>'draft';
 if i.id is not null and (g.item_id is null or g.state='signed') and idara.is_head(t.id) and idara.ready(i) then
  perform idara.allow(i.files);
  return (to_jsonb(i)-'approve_sign')||jsonb_build_object('ap',true,'my',coalesce(to_jsonb(g),jsonb_build_object('staff_id',t.id,'state','none')),'k',(select data->>'k' from idara.sections where id=i.section),'sec',(select data->>'t' from idara.sections where id=i.section),
   'signs',(select jsonb_agg(jsonb_build_object('staff_id',z.staff_id,'name',q.name,'role',coalesce(nullif(z.role,''),q.role),'signature',z.signature,'signed_at',z.signed_at) order by z.step,z.ord) from idara.sigs z join idara.staff q on q.id=z.staff_id where z.item_id=i.id));
 end if;
 if g.item_id is null or i.id is null then raise exception 'GONE'; end if;
 if g.state<>'signed' and not idara.turn(p_item,g.step) then raise exception 'NOT_YET'; end if;
 if g.seen_at is null then update idara.sigs set seen_at=now() where item_id=p_item and staff_id=t.id; end if;
 perform idara.allow(i.files);
 -- بعد الاعتماد يرى الموقّع توقيع المدير على وثيقته
 return (to_jsonb(i)-'approve_sign')||jsonb_build_object('approve_sign',case when i.status='approved' and g.state='signed' then i.approve_sign end,'my',to_jsonb(g),'k',(select data->>'k' from idara.sections where id=i.section),'sec',(select data->>'t' from idara.sections where id=i.section),
  'all',(select count(*) from idara.sigs where item_id=i.id),'done',(select count(*) from idara.sigs where item_id=i.id and state='signed')); end $$;

create or replace function public.idm_approve(p_token text, p_item uuid, p_digest text, p_sign text) returns jsonb language plpgsql security definer set search_path='' as $$
declare t idara.staff:=idara.who(p_token); i idara.items; n text; begin
 if not idara.is_head(t.id) then raise exception 'NOT_ADMIN'; end if;
 select * into i from idara.items where id=p_item for update; if i.id is null or i.status='draft' then raise exception 'GONE'; end if;
 if i.status='approved' then return '{"ok":true}'; end if; perform idara.open_year(i.year);
 if not idara.ready(i) then raise exception 'NOT_COMPLETE'; end if;
 if i.digest is distinct from p_digest then raise exception 'CHANGED'; end if;
 if p_sign is null then raise exception 'BAD_SIGN'; end if;
 select coalesce(nullif(trim(data->>'principal'),''),t.name) into n from idara.settings;
 update idara.items set status='approved',approver=left(n,120),approve_sign=idara.png(p_sign),approved_at=now() where id=i.id;
 perform idara.say(n,'اعتمد',i.id,i.title); return '{"ok":true}'; end $$;

create or replace function public.ida_unapprove(p_item uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; begin perform idara.guard(); select * into i from idara.items where id=p_item for update; if i.id is null then raise exception 'GONE'; end if; perform idara.open_year(i.year);
 if i.status<>'approved' then return '{"ok":true}'; end if;
 update idara.items set status=case when exists(select 1 from idara.sigs where item_id=i.id) then 'out' else 'draft' end,approver=null,approve_sign=null,approved_at=null where id=i.id;
 perform idara.say('الإدارة','ألغت الاعتماد',i.id,i.title); return '{"ok":true}'; end $$;

create or replace function public.ida_settings(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
begin perform idara.guard(); update idara.settings set data=data||p where id=1; return '{"ok":true}'; end $$;

revoke all on all functions in schema idara from public, anon, authenticated;
do $$ declare f regprocedure; begin
 for f in select p.oid::regprocedure from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and (p.proname like 'ida\_%' or p.proname like 'idr\_%' or p.proname in('idara_admin','idara_viewer','idara_circ')) loop
  execute 'revoke all on function '||f||' from public, anon'; execute 'grant execute on function '||f||' to authenticated'; end loop;
 for f in select p.oid::regprocedure from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and (p.proname like 'idm\_%' or p.proname like 'idv\_%' or p.proname='idara_open') loop
  execute 'revoke all on function '||f||' from public'; execute 'grant execute on function '||f||' to anon, authenticated'; end loop; end $$;
notify pgrst, 'reload schema';
commit;
select 'تم تحديث المنصة بنجاح' as "النتيجة";
