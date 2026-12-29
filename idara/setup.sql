-- ============================================================
--  منصة الإدارة المدرسية : تجهيز قاعدة البيانات (Supabase)
--  الصق هذا الملف كاملاً في SQL Editor ثم اضغط Run.
--  تشغيله مرة أخرى آمن ولا يحذف البيانات.
--  المسؤول = أقدم حساب في Authentication (حساب أداة الكشوف نفسه).
-- ============================================================
create schema if not exists idara;
revoke all on schema idara from public;

create table if not exists idara.settings(id int primary key default 1 check(id=1), admin_uid uuid, data jsonb not null default '{}');
insert into idara.settings(id) values(1) on conflict do nothing;

create table if not exists idara.staff(
  id uuid primary key default gen_random_uuid(), name text not null, role text not null default '', phone text not null default '',
  token text not null unique default replace(gen_random_uuid()::text||gen_random_uuid()::text,'-',''),
  key text not null default replace(gen_random_uuid()::text,'-',''), fails int not null default 0, fail_at timestamptz,
  active boolean not null default true, seen_at timestamptz, reminded_at timestamptz, created_at timestamptz not null default now());

create table if not exists idara.sections(id text primary key, ord int not null default 0, data jsonb not null default '{}');
insert into idara.sections(id,ord,data) values
 ('plan',1,'{"t":"الخطة التشغيلية","k":"plan","c":0,"vis":true}'),
 ('tasks',2,'{"t":"التكليفات الإدارية","k":"task","c":1,"vis":true}'),
 ('follow',3,'{"t":"المتابعة الدورية للتكليفات","k":"follow","c":2,"vis":true}'),
 ('jobs',4,'{"t":"الوصف الوظيفي","k":"job","c":3,"vis":true}'),
 ('discipline',5,'{"t":"الانضباط المدرسي","k":"disc","c":4,"vis":false,"secret":true}'),
 ('meetings',6,'{"t":"المجالس واللجان","k":"meet","c":5,"vis":true}'),
 ('circulars',7,'{"t":"الاطلاع على التعاميم","k":"circ","c":6,"vis":true}')
on conflict do nothing;

create table if not exists idara.items(
  id uuid primary key default gen_random_uuid(), year text not null, section text not null references idara.sections,
  no int not null, title text not null, body text not null default '', f jsonb not null default '{}', files jsonb not null default '[]',
  mode text not null default 'none' check(mode in('none','sign','ack')), due date, period int not null default 0,
  status text not null default 'draft' check(status in('draft','out','approved')), version int not null default 1, digest text not null default '',
  share boolean not null default false, approver text, approve_sign text, approved_at timestamptz,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now());
-- أماكن التواقيع داخل الملفات: [{s:العضو أو approve, p:الملف, g:الصفحة, x,y,w,h نسب من الصفحة}]
alter table idara.items add column if not exists places jsonb not null default '[]';
create index if not exists items_year on idara.items(year,section);

create table if not exists idara.sigs(
  item_id uuid not null references idara.items on delete cascade, staff_id uuid not null references idara.staff on delete restrict, role text not null default '',
  state text not null default 'pending' check(state in('pending','signed','note')), signature text, note text, digest text,
  seen_at timestamptz, signed_at timestamptz, reminded_at timestamptz, reminds int not null default 0, ord int not null default 0,
  primary key(item_id,staff_id));
-- تسلسل التوقيع: لا تُفتح الخطوة حتى يكتمل ما قبلها. الجميع في الخطوة 1 يعني توقيعًا متزامنًا
alter table idara.sigs add column if not exists step int not null default 1;
create index if not exists sigs_staff on idara.sigs(staff_id);

create table if not exists idara.groups(id uuid primary key default gen_random_uuid(), year text not null, name text not null, members jsonb not null default '[]', created_at timestamptz not null default now());
create table if not exists idara.follow(id uuid primary key default gen_random_uuid(), item_id uuid not null references idara.items on delete cascade, on_date date not null, pct int not null default 0 check(pct between 0 and 100), note text not null default '', created_at timestamptz not null default now());
create table if not exists idara.links(id uuid primary key default gen_random_uuid(), year text not null, name text not null, token text not null unique default replace(gen_random_uuid()::text||gen_random_uuid()::text,'-',''),
  sections jsonb not null default '[]', until date, active boolean not null default true, views int not null default 0, seen_at timestamptz, created_at timestamptz not null default now());
create table if not exists idara.visits(id uuid primary key default gen_random_uuid(), link_id uuid references idara.links on delete set null, year text not null, name text not null, job text not null default '', note text not null default '', signature text, at timestamptz not null default now());
create table if not exists idara.log(id bigint generated always as identity primary key, at timestamptz not null default now(), actor text not null, action text not null, item_id uuid, detail text not null default '');
-- حسابات الإدارة الإضافية (مدير المدرسة أو الوكيل): full صلاحية كاملة، approve اطلاع واعتماد فقط
create table if not exists idara.managers(uid uuid primary key references auth.users on delete cascade, name text not null, email text not null default '', level text not null default 'none' check(level in('none','approve','full')), created_at timestamptz not null default now());
create table if not exists idara.grants(path text primary key, until timestamptz not null);

do $$ declare t text; begin
  foreach t in array array['settings','staff','sections','items','sigs','groups','follow','links','visits','log','managers','grants'] loop
    execute format('alter table idara.%I enable row level security',t); end loop; end $$;
revoke all on all tables in schema idara from public, anon, authenticated;

do $$ declare u uuid; begin
  select id into u from auth.users order by created_at limit 1;
  if u is null then raise exception 'أنشئ حساب المسؤول أولاً من Authentication ثم Users ثم Add user، وبعدها شغّل هذا الملف'; end if;
  update idara.settings s set admin_uid=u where s.admin_uid is null or not exists(select 1 from auth.users x where x.id=s.admin_uid);
end $$;

-- مستوى circ: إرسال التعاميم ومتابعتها فقط
alter table idara.managers drop constraint if exists managers_level_check;
alter table idara.managers add constraint managers_level_check check(level in('none','circ','approve','full'));

-- ---------- دوال داخلية ----------
create or replace function idara.level() returns text language sql stable security definer set search_path='' as $$
 select case when auth.uid() is null then 'none' when exists(select 1 from idara.settings where admin_uid=auth.uid()) then 'owner'
  else coalesce((select level from idara.managers where uid=auth.uid()),'none') end $$;
create or replace function idara.guard() returns void language plpgsql stable security definer set search_path='' as $$
begin if idara.level() not in('owner','full') then raise exception 'NOT_ADMIN'; end if; end $$;
create or replace function idara.guard_view() returns void language plpgsql stable security definer set search_path='' as $$
begin if idara.level() not in('owner','full','approve') then raise exception 'NOT_ADMIN'; end if; end $$;
-- مسؤول التعاميم (circ) يعمل على وثائق سجل التعاميم وحده
create or replace function idara.guard_item(i uuid) returns void language plpgsql stable security definer set search_path='' as $$
declare l text:=idara.level(); begin if l in('owner','full') then return; end if;
 if l='circ' and exists(select 1 from idara.items where id=i and section='circulars') then return; end if; raise exception 'NOT_ADMIN'; end $$;
create or replace function idara.open_year(y text) returns void language plpgsql stable security definer set search_path='' as $$
begin if exists(select 1 from idara.settings where coalesce(data->'locked','[]') ? y) then raise exception 'YEAR_LOCKED'; end if; end $$;
create or replace function idara.say(a text, act text, i uuid, d text) returns void language sql security definer set search_path='' as $$
 insert into idara.log(actor,action,item_id,detail) values(case when a='الإدارة' and idara.level() in('circ','full') then coalesce((select name from idara.managers where uid=auth.uid()),a) else a end,act,i,left(coalesce(d,''),300)) $$;
create or replace function idara.dig(i idara.items) returns text language sql immutable set search_path='' as $$
 select encode(sha256(convert_to(i.title||E'\n'||i.body||E'\n'||i.f::text||E'\n'||i.files::text,'UTF8')),'hex') $$;
create or replace function idara.turn(i uuid, s int) returns boolean language sql stable security definer set search_path='' as $$
 select not exists(select 1 from idara.sigs where item_id=i and step<s and state<>'signed') $$;
create or replace function idara.png(s text) returns text language plpgsql immutable set search_path='' as $$
begin if s is null then return null; end if;
 if length(s)>200000 or s !~ '^data:image/png;base64,[A-Za-z0-9+/=]+$' then raise exception 'BAD_SIGN'; end if; return s; end $$;
create or replace function idara.who(p text) returns idara.staff language plpgsql stable security definer set search_path='' as $$
declare t idara.staff; begin
  select * into t from idara.staff where token=split_part(p,'.',1) and active and length(split_part(p,'.',1))>=32;
  if t.id is null then raise exception 'BAD_LINK'; end if;
  if length(regexp_replace(t.phone,'\D','','g'))>=4 and split_part(p,'.',2) is distinct from t.key then raise exception 'NEED_PIN'; end if;
  return t; end $$;
create or replace function idara.visitor(p text) returns idara.links language plpgsql stable security definer set search_path='' as $$
declare l idara.links; begin
  select * into l from idara.links where token=p and active and (until is null or until>=(now() at time zone 'Asia/Riyadh')::date) and length(p)>=32;
  if l.id is null then raise exception 'BAD_LINK'; end if; return l; end $$;
create or replace function idara.allow(p_files jsonb) returns void language plpgsql security definer set search_path='' as $$
begin delete from idara.grants where until<now();
 insert into idara.grants(path,until) select x->>'p',now()+interval '10 minutes' from jsonb_array_elements(p_files) x where x->>'p' is not null
 on conflict(path) do update set until=excluded.until; end $$;
create or replace function idara.pub() returns jsonb language sql stable security definer set search_path='' as $$
 select jsonb_build_object('school',data->>'school','dept',data->>'dept','principal',data->>'principal','welcome',data->>'welcome','calendar',data->'calendar') from idara.settings $$;
-- تحويل سنة داخل نص (1448 تصبح 1449) بالأرقام العربية والهندية دون لمس الأرقام الأطول
create or replace function idara.reyear(s text, a int, b int) returns text language plpgsql immutable set search_path='' as $$
declare k int; d text; begin
 for k in reverse 1..0 loop
  s:=regexp_replace(s,'(?<![0-9])'||(a+k)||'(?![0-9])',(b+k)::text,'g');
  d:=translate((a+k)::text,'0123456789','٠١٢٣٤٥٦٧٨٩');
  s:=regexp_replace(s,'(?<![٠-٩])'||d||'(?![٠-٩])',translate((b+k)::text,'0123456789','٠١٢٣٤٥٦٧٨٩'),'g');
 end loop; return s; end $$;

-- ---------- دوال المسؤول ----------
-- المدير الذي يعتمد الوثائق من رابطه الشخصي: يحدده مسؤول المنصة في الإعدادات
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

create or replace function public.ida_signatures(p_item uuid) returns jsonb language plpgsql stable security definer set search_path='' as $$
begin if idara.level()='circ' then perform idara.guard_item(p_item); else perform idara.guard_view(); end if; return jsonb_build_object('approve',(select approve_sign from idara.items where id=p_item),
 'sigs',coalesce((select jsonb_object_agg(staff_id,signature) from idara.sigs where item_id=p_item and signature is not null),'{}')); end $$;

create or replace function public.ida_settings(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
begin perform idara.guard(); update idara.settings set data=data||p where id=1; return '{"ok":true}'; end $$;

create or replace function public.ida_section(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare i text:=coalesce(p->>'id','x'||substr(replace(gen_random_uuid()::text,'-',''),1,10)); begin perform idara.guard();
 insert into idara.sections(id,ord,data) values(i,coalesce((p->>'ord')::int,(select coalesce(max(ord),0)+1 from idara.sections)),p-'id'-'ord')
 on conflict(id) do update set ord=excluded.ord,data=excluded.data; return jsonb_build_object('id',i); end $$;

create or replace function public.ida_staff(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare r jsonb; n int:=0; begin perform idara.guard();
 for r in select * from jsonb_array_elements(p) loop
  if trim(coalesce(r->>'name',''))='' then continue; end if;
  if r->>'id' is null then
   insert into idara.staff(name,role,phone) values(trim(r->>'name'),coalesce(r->>'role',''),coalesce(r->>'phone',''));
  else
   update idara.staff set name=trim(r->>'name'),role=coalesce(r->>'role',''),phone=coalesce(r->>'phone',''),active=coalesce((r->>'active')::boolean,true),
    token=case when (r->>'relink')::boolean then replace(gen_random_uuid()::text||gen_random_uuid()::text,'-','') else token end,
    key=case when (r->>'relink')::boolean or phone is distinct from coalesce(r->>'phone','') then replace(gen_random_uuid()::text,'-','') else key end where id=(r->>'id')::uuid;
  end if; n:=n+1; end loop; return jsonb_build_object('n',n); end $$;

-- استيراد المعلمين من أداة الكشوف إن وجدت في القاعدة نفسها
create or replace function public.ida_import() returns jsonb language plpgsql security definer set search_path='' as $$
declare n int; begin perform idara.guard();
 if to_regclass('kashf.teachers') is null then return '{"n":-1}'; end if;
 execute 'insert into idara.staff(name,role,phone) select t.name,''معلم'',t.phone from kashf.teachers t where not exists(select 1 from idara.staff s where s.name=t.name)';
 get diagnostics n=row_count; return jsonb_build_object('n',n); end $$;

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

create or replace function public.ida_approve(p_item uuid, p_name text, p_sign text) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; begin perform idara.guard_view(); select * into i from idara.items where id=p_item for update; perform idara.open_year(i.year);
 if exists(select 1 from idara.sigs where item_id=p_item and state<>'signed') then raise exception 'NOT_COMPLETE'; end if;
 update idara.items set status='approved',approver=left(p_name,120),approve_sign=idara.png(p_sign),approved_at=now() where id=p_item;
 perform idara.say(p_name,'اعتمد',p_item,i.title); return '{"ok":true}'; end $$;

-- إلغاء اعتماد سُجّل خطأً: تبقى تواقيع الأعضاء، وتعود الوثيقة بانتظار اعتماد المدير
create or replace function public.ida_unapprove(p_item uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; begin perform idara.guard(); select * into i from idara.items where id=p_item for update; if i.id is null then raise exception 'GONE'; end if; perform idara.open_year(i.year);
 if i.status<>'approved' then return '{"ok":true}'; end if;
 update idara.items set status=case when exists(select 1 from idara.sigs where item_id=i.id) then 'out' else 'draft' end,approver=null,approve_sign=null,approved_at=null where id=i.id;
 perform idara.say('الإدارة','ألغت الاعتماد',i.id,i.title); return '{"ok":true}'; end $$;

create or replace function public.ida_resign(p_item uuid, p_staff uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; begin perform idara.guard_item(p_item); select * into i from idara.items where id=p_item; perform idara.open_year(i.year);
 update idara.sigs set state='pending',signature=null,signed_at=null,digest=null,note=null where item_id=p_item and staff_id=p_staff;
 update idara.items set status='out',approver=null,approve_sign=null,approved_at=null where id=p_item and status='approved';
 perform idara.say('الإدارة','أعادت طلب التوقيع من '||(select name from idara.staff where id=p_staff),p_item,i.title); return '{"ok":true}'; end $$;

create or replace function public.ida_remind(p_staff uuid) returns jsonb language plpgsql security definer set search_path='' as $$
begin if idara.level()<>'circ' then perform idara.guard(); end if;
 update idara.sigs g set reminded_at=now(),reminds=reminds+1 from idara.items i where i.id=g.item_id and i.status='out' and g.staff_id=p_staff and g.state='pending' and idara.turn(i.id,g.step) and (idara.level()<>'circ' or i.section='circulars');
 update idara.staff set reminded_at=now() where id=p_staff; return '{"ok":true}'; end $$;

create or replace function public.ida_group(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
begin perform idara.guard(); perform idara.open_year(p->>'year');
 insert into idara.groups(id,year,name,members) values(coalesce((p->>'id')::uuid,gen_random_uuid()),p->>'year',trim(p->>'name'),coalesce(p->'members','[]'))
 on conflict(id) do update set name=excluded.name,members=excluded.members; return '{"ok":true}'; end $$;

create or replace function public.ida_follow(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare y text; begin perform idara.guard(); select year into y from idara.items where id=(p->>'item')::uuid; perform idara.open_year(y);
 insert into idara.follow(item_id,on_date,pct,note) values((p->>'item')::uuid,(p->>'on')::date,(p->>'pct')::int,coalesce(p->>'note','')); return '{"ok":true}'; end $$;

create or replace function public.ida_link(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
begin perform idara.guard();
 insert into idara.links(id,year,name,sections,until,active) values(coalesce((p->>'id')::uuid,gen_random_uuid()),p->>'year',trim(p->>'name'),coalesce(p->'sections','[]'),nullif(p->>'until','')::date,coalesce((p->>'active')::boolean,true))
 on conflict(id) do update set name=excluded.name,sections=excluded.sections,until=excluded.until,active=excluded.active; return '{"ok":true}'; end $$;

-- من بين هذه الملفات: ما لم تعد أي وثيقة تستخدمه (الوثائق المنقولة لسنة جديدة تشترك في الملف)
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

-- تجهيز سنة جديدة: نسخ الوثائق المختارة مسوداتٍ مع تحديث السنة والتواريخ تلقائياً (364 يوماً ليبقى اليوم نفسه من الأسبوع)
create or replace function public.ida_rollover(p_from text, p_to text, p_items uuid[], p_files boolean, p_groups boolean, p_lock boolean) returns jsonb language plpgsql security definer set search_path='' as $$
declare i idara.items; k text; n int:=0; g jsonb; nid uuid; begin perform idara.guard();
 if p_from=p_to then raise exception 'SAME_YEAR'; end if; perform idara.open_year(p_to);
 if p_groups then insert into idara.groups(year,name,members) select p_to,name,members from idara.groups x where year=p_from and not exists(select 1 from idara.groups z where z.year=p_to and z.name=x.name); end if;
 for i in select * from idara.items where id=any(p_items) and year=p_from order by section,no loop
  g:=i.f;
  foreach k in array array['date','from','to'] loop
   if g->>k ~ '^\d{4}-\d\d-\d\d$' then g:=jsonb_set(g,array[k],to_jsonb(((g->>k)::date+364)::text)); end if; end loop;
  nid:=(public.ida_item(jsonb_build_object('year',p_to,'section',i.section,'title',idara.reyear(i.title,p_from::int,p_to::int),'body',idara.reyear(i.body,p_from::int,p_to::int),
    'f',g,'files',case when p_files then i.files else '[]'::jsonb end,'mode',i.mode,'due',coalesce((i.due+364)::text,''),'period',i.period,'share',i.share,'places',case when p_files then i.places else '[]'::jsonb end))->>'id')::uuid;
  insert into idara.sigs(item_id,staff_id,role,ord,step) select nid,s.staff_id,s.role,s.ord,s.step from idara.sigs s join idara.staff t on t.id=s.staff_id and t.active where s.item_id=i.id;
  n:=n+1; end loop;
 if p_lock then update idara.settings set data=jsonb_set(data,'{locked}',coalesce(data->'locked','[]')||to_jsonb(p_from)) where not coalesce(data->'locked','[]') ? p_from; end if;
 perform idara.say('الإدارة','جهّزت سنة '||p_to,null,n||' وثيقة'); return jsonb_build_object('n',n); end $$;

-- ---------- صلاحية المدير ----------
create or replace function public.idr_request(p_name text) returns jsonb language plpgsql security definer set search_path='' as $$
declare l text:=idara.level(); begin
 if auth.uid() is null then raise exception 'NOT_ADMIN'; end if;
 if l<>'none' then return jsonb_build_object('state',l); end if;
 if exists(select 1 from idara.managers where uid=auth.uid()) then return '{"state":"pending"}'; end if;
 if trim(coalesce(p_name,''))='' then return '{"state":"none"}'; end if;
 if (select count(*) from idara.managers where level='none')>=20 then raise exception 'TOO_MANY'; end if;
 insert into idara.managers(uid,name,email) values(auth.uid(),left(trim(p_name),120),coalesce((select email from auth.users where id=auth.uid()),''));
 perform idara.say(left(trim(p_name),120),'طلب صلاحية دخول',null,''); return '{"state":"pending"}'; end $$;
create or replace function public.ida_manager(p_uid uuid, p_level text) returns jsonb language plpgsql security definer set search_path='' as $$
begin if idara.level()<>'owner' then raise exception 'NOT_ADMIN'; end if;
 if p_level='remove' then delete from idara.managers where uid=p_uid; else update idara.managers set level=p_level where uid=p_uid; end if; return '{"ok":true}'; end $$;

-- ---------- دوال العضو (برابطه الشخصي) ----------
create or replace function public.idm_login(p_token text, p_pin text) returns jsonb language plpgsql security definer set search_path='' as $$
declare t idara.staff; begin
 select * into t from idara.staff where token=p_token and active and length(p_token)>=32 for update; if t.id is null then raise exception 'BAD_LINK'; end if;
 if t.fails>=5 and t.fail_at>now()-interval '15 minutes' then return '{"ok":false,"wait":true}'; end if;
 if right(regexp_replace(t.phone,'\D','','g'),4)=p_pin then update idara.staff set fails=0 where id=t.id; return jsonb_build_object('ok',true,'key',t.key); end if;
 update idara.staff set fails=case when fails>=5 then 1 else fails+1 end,fail_at=now() where id=t.id; return '{"ok":false}'; end $$;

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

create or replace function public.idm_sign(p_token text, p_item uuid, p_digest text, p_ok boolean, p_sign text, p_note text) returns jsonb language plpgsql security definer set search_path='' as $$
declare t idara.staff:=idara.who(p_token); i idara.items; g idara.sigs; begin
 select * into i from idara.items where id=p_item for update; select * into g from idara.sigs where item_id=p_item and staff_id=t.id for update;
 if g.item_id is null or i.status='draft' then raise exception 'GONE'; end if; perform idara.open_year(i.year);
 if g.state='signed' then return '{"ok":true}'; end if;
 if not idara.turn(p_item,g.step) then raise exception 'NOT_YET'; end if;
 if i.digest is distinct from p_digest then raise exception 'CHANGED'; end if;
 if p_ok then
  if i.mode='sign' and p_sign is null then raise exception 'BAD_SIGN'; end if;
  update idara.sigs set state='signed',signature=idara.png(p_sign),note=nullif(left(trim(coalesce(p_note,'')),600),''),signed_at=now(),digest=i.digest where item_id=p_item and staff_id=t.id;
  perform idara.say(t.name,case when i.mode='ack' then 'اطّلع على' else 'وقّع' end,p_item,i.title);
 else
  if trim(coalesce(p_note,''))='' then raise exception 'NEED_NOTE'; end if;
  update idara.sigs set state='note',note=left(trim(p_note),600) where item_id=p_item and staff_id=t.id;
  perform idara.say(t.name,'أبدى ملاحظة على',p_item,i.title);
 end if; return '{"ok":true}'; end $$;

-- ---------- دوال الزائر والمشرف (اطلاع فقط) ----------
create or replace function public.idv_state(p_token text) returns jsonb language plpgsql security definer set search_path='' as $$
declare l idara.links:=idara.visitor(p_token); begin update idara.links set views=views+1,seen_at=now() where id=l.id;
 return jsonb_build_object('pub',idara.pub(),'name',l.name,'year',l.year,
 'sections',coalesce((select jsonb_agg(data||jsonb_build_object('id',id) order by ord) from idara.sections where not coalesce((data->>'secret')::boolean,false) and l.sections ? id),'[]'),
 'items',coalesce((select jsonb_agg(jsonb_build_object('id',i.id,'section',i.section,'no',i.no,'title',i.title,'f',i.f,'mode',i.mode,'status',i.status,'approver',i.approver,'approved_at',i.approved_at,'created_at',i.created_at,'n',jsonb_array_length(i.files),
   'all',(select count(*) from idara.sigs g where g.item_id=i.id),'done',(select count(*) from idara.sigs g where g.item_id=i.id and g.state='signed'),
   'pct',(select pct from idara.follow w where w.item_id=i.id order by on_date desc,created_at desc limit 1),'fn',(select count(*) from idara.follow w where w.item_id=i.id)) order by i.no desc)
  from idara.items i join idara.sections s on s.id=i.section where i.year=l.year and i.share and l.sections ? i.section and not coalesce((s.data->>'secret')::boolean,false)),'[]')); end $$;

create or replace function public.idv_open(p_token text, p_item uuid) returns jsonb language plpgsql security definer set search_path='' as $$
declare l idara.links:=idara.visitor(p_token); i idara.items; begin
 select x.* into i from idara.items x join idara.sections s on s.id=x.section where x.id=p_item and x.year=l.year and x.share and l.sections ? x.section and not coalesce((s.data->>'secret')::boolean,false);
 if i.id is null then raise exception 'GONE'; end if; perform idara.allow(i.files);
 return (to_jsonb(i)-'approve_sign')||jsonb_build_object('signers',coalesce((select jsonb_agg(jsonb_build_object('name',t.name,'role',case when g.role='' then t.role else g.role end,'state',case when g.state='signed' then 'signed' else 'pending' end,'at',g.signed_at) order by g.step,g.ord) from idara.sigs g join idara.staff t on t.id=g.staff_id where g.item_id=i.id),'[]'),
  -- التواقيع الموضوعة داخل الملف تظهر للزائر كما تظهر في الورق
  'marks',coalesce((select jsonb_object_agg(q.k,q.v) from (select g.staff_id::text k,g.signature v from idara.sigs g where g.item_id=i.id and g.signature is not null and exists(select 1 from jsonb_array_elements(i.places) z where z->>'s'=g.staff_id::text) union all select 'approve',i.approve_sign where i.approve_sign is not null and exists(select 1 from jsonb_array_elements(i.places) z where z->>'s'='approve')) q),'{}'),
  'follow',coalesce((select jsonb_agg(jsonb_build_object('on_date',on_date,'pct',pct,'note',note) order by on_date desc) from idara.follow where item_id=i.id),'[]')); end $$;

create or replace function public.idv_visit(p_token text, p_name text, p_job text, p_note text, p_sign text) returns jsonb language plpgsql security definer set search_path='' as $$
declare l idara.links:=idara.visitor(p_token); begin
 if trim(coalesce(p_name,''))='' then raise exception 'NEED_NAME'; end if;
 if (select count(*) from idara.visits where link_id=l.id and at>now()-interval '1 day')>=20 then raise exception 'TOO_MANY'; end if;
 insert into idara.visits(link_id,year,name,job,note,signature) values(l.id,l.year,left(trim(p_name),120),left(coalesce(p_job,''),120),left(coalesce(p_note,''),2000),idara.png(p_sign));
 perform idara.say(left(p_name,120),'سجّل زيارة',null,left(p_note,120)); return '{"ok":true}'; end $$;

-- ---------- التخزين: حاوية خاصة، لا يُفتح ملف إلا للمسؤول أو بإذن مؤقت (10 دقائق) من رابط صحيح ----------
insert into storage.buckets(id,name,public,file_size_limit) values('idara','idara',false,52428800) on conflict(id) do update set public=false,file_size_limit=52428800;
create or replace function public.idara_admin() returns boolean language sql stable security definer set search_path='' as $$ select idara.level() in('owner','full') $$;
create or replace function public.idara_viewer() returns boolean language sql stable security definer set search_path='' as $$ select idara.level() in('owner','full','approve') $$;
create or replace function public.idara_circ() returns boolean language sql stable security definer set search_path='' as $$ select idara.level()='circ' $$;
create or replace function public.idara_open(p text) returns boolean language sql stable security definer set search_path='' as $$
 select coalesce(current_setting('storage.operation',true),'') not like '%list%' and exists(select 1 from idara.grants where path=p and until>now()) $$;
drop policy if exists idara_admin_all on storage.objects;
create policy idara_admin_all on storage.objects for all to authenticated using(bucket_id='idara' and public.idara_admin()) with check(bucket_id='idara' and public.idara_admin());
drop policy if exists idara_read on storage.objects;
create policy idara_read on storage.objects for select to anon, authenticated using(bucket_id='idara' and public.idara_open(name));
drop policy if exists idara_view on storage.objects;
create policy idara_view on storage.objects for select to authenticated using(bucket_id='idara' and public.idara_viewer());

drop policy if exists idara_circ_read on storage.objects;
create policy idara_circ_read on storage.objects for select to authenticated using(bucket_id='idara' and split_part(name,'/',2)='circulars' and public.idara_circ());
drop policy if exists idara_circ_add on storage.objects;
create policy idara_circ_add on storage.objects for insert to authenticated with check(bucket_id='idara' and split_part(name,'/',2)='circulars' and public.idara_circ());

-- ---------- الصلاحيات ----------
revoke all on all functions in schema idara from public, anon, authenticated;
do $$ declare f regprocedure; begin
 for f in select p.oid::regprocedure from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and (p.proname like 'ida\_%' or p.proname like 'idr\_%' or p.proname in('idara_admin','idara_viewer','idara_circ')) loop
  execute 'revoke all on function '||f||' from public, anon'; execute 'grant execute on function '||f||' to authenticated'; end loop;
 for f in select p.oid::regprocedure from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and (p.proname like 'idm\_%' or p.proname like 'idv\_%' or p.proname='idara_open') loop
  execute 'revoke all on function '||f||' from public'; execute 'grant execute on function '||f||' to anon, authenticated'; end loop; end $$;
notify pgrst, 'reload schema';
select 'تم تجهيز منصة الإدارة المدرسية بنجاح' as "النتيجة";
