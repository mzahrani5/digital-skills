-- ============================================================
--  أداة الرصد والمطابقة لكشوف الدرجات : تجهيز قاعدة البيانات (Supabase)
--  1) أنشئ أولاً حساب المسؤول من: Authentication > Users > Add user
--  2) الصق هذا الملف كاملاً في SQL Editor ثم اضغط Run
--  تشغيله مرة أخرى آمن ولا يحذف البيانات.
-- ============================================================
create schema if not exists kashf;
revoke all on schema kashf from public;

create table if not exists kashf.settings(id int primary key default 1 check(id=1), admin_uid uuid, data jsonb not null default '{}');
alter table kashf.settings add column if not exists view jsonb not null default '{}'; -- رابط الاطلاع
insert into kashf.settings(id) values(1) on conflict do nothing;

create table if not exists kashf.teachers(
  id uuid primary key default gen_random_uuid(), name text not null, phone text not null default '',
  token text not null unique default replace(gen_random_uuid()::text||gen_random_uuid()::text,'-',''),
  seen_at timestamptz, notified_at timestamptz, created_at timestamptz not null default now());

create table if not exists kashf.assignments(
  subject text, grade text, section text, teacher_id uuid not null references kashf.teachers on delete cascade,
  primary key(subject,grade,section));

create table if not exists kashf.sheets(
  id uuid primary key default gen_random_uuid(), ord int not null default 0,
  year text not null, term text not null, grade text not null, section text not null, subject text not null,
  head jsonb not null, cols jsonb not null, rows jsonb not null,
  status text not null default 'pending' check(status in('pending','changes','returned','signed')),
  version int not null default 1, signature text, signer text, signed_at timestamptz,
  created_at timestamptz not null default now(), updated_at timestamptz not null default now());

-- نطاق المطابقة: p1 فترة أولى، p2 فترة ثانية، both الفترتان، final نهاية الفصل. لكل نطاق كشفه وتوقيعه
alter table kashf.sheets add column if not exists scope text not null default 'both' check(scope in('p1','p2','both','final'));
alter table kashf.sheets add column if not exists signer_id uuid references kashf.teachers on delete set null;
alter table kashf.sheets add column if not exists approved_at timestamptz; -- اعتماد الإدارة النهائي
alter table kashf.sheets add column if not exists approved_by text;
alter table kashf.sheets add column if not exists note text;   -- ملاحظة المعلم (طالب ناقص، اسم خاطئ...)
alter table kashf.sheets add column if not exists reply text;  -- رد المسؤول
alter table kashf.sheets add column if not exists paper boolean not null default false; -- وُقّع ورقياً
alter table kashf.sheets drop constraint if exists sheets_year_term_grade_section_subject_key;
create unique index if not exists sheets_key on kashf.sheets(year,term,scope,grade,section,subject);

create table if not exists kashf.changes(
  id bigint generated always as identity primary key, sheet_id uuid not null references kashf.sheets on delete cascade,
  r int not null, c int not null, student text not null, label text not null, old jsonb, new jsonb,
  state text not null default 'open' check(state in('open','done','rejected','cancelled')),
  reason text, created_at timestamptz not null default now(), closed_at timestamptz);
create index if not exists changes_sheet on kashf.changes(sheet_id);

create table if not exists kashf.log(
  id bigint generated always as identity primary key, sheet_id uuid references kashf.sheets on delete cascade,
  actor text not null, action text not null, detail text not null default '', at timestamptz not null default now());
create index if not exists log_sheet on kashf.log(sheet_id);

-- الرصد المبدئي: كشف فارغ يرصده المعلم، ثم يُدخله المسؤول في نور
create table if not exists kashf.records(
  id uuid primary key default gen_random_uuid(), ord int not null default 0,
  year text not null, term text not null, scope text not null check(scope in('p1','p2','both','final')),
  grade text not null, section text not null, subject text not null, head jsonb not null, cols jsonb not null, rows jsonb not null,
  status text not null default 'open' check(status in('open','sent','back','entered')), version int not null default 1,
  note text, reply text, sent_by uuid references kashf.teachers on delete set null, sent_name text,
  saved_at timestamptz, sent_at timestamptz, entered_at timestamptz, created_at timestamptz not null default now(),
  unique(year,term,scope,grade,section,subject));
alter table kashf.records enable row level security;
-- التحقق من المعلم بآخر 4 أرقام من جواله، ويُحفظ الجهاز بعدها
alter table kashf.teachers add column if not exists key text not null default replace(gen_random_uuid()::text,'-','');
alter table kashf.teachers add column if not exists fails int not null default 0;
alter table kashf.teachers add column if not exists fail_at timestamptz;

alter table kashf.settings enable row level security;  alter table kashf.teachers enable row level security;
alter table kashf.assignments enable row level security; alter table kashf.sheets enable row level security;
alter table kashf.changes enable row level security;   alter table kashf.log enable row level security;
revoke all on all tables in schema kashf from public, anon, authenticated;

-- تثبيت حساب المسؤول = أقدم مستخدم
do $$ declare u uuid; begin
  select id into u from auth.users order by created_at limit 1;
  if u is null then raise exception 'أنشئ حساب المسؤول أولاً من Authentication ثم Users ثم Add user، وبعدها شغّل هذا الملف'; end if;
  update kashf.settings s set admin_uid=u where s.admin_uid is null or not exists(select 1 from auth.users x where x.id=s.admin_uid);
end $$;

-- ---------- دوال داخلية ----------
create or replace function kashf.guard() returns void language plpgsql stable security definer set search_path='' as $$
begin
  if auth.uid() is null or auth.uid() is distinct from (select admin_uid from kashf.settings) then raise exception 'NOT_ADMIN'; end if;
end $$;

create or replace function kashf.who(p_token text) returns kashf.teachers language plpgsql stable security definer set search_path='' as $$
declare t kashf.teachers; begin
  select * into t from kashf.teachers where token=split_part(p_token,'.',1) and length(split_part(p_token,'.',1))>=32;
  if t.id is null then raise exception 'BAD_LINK'; end if;
  if length(regexp_replace(t.phone,'\D','','g'))>=4 and split_part(p_token,'.',2) is distinct from t.key then raise exception 'NEED_PIN'; end if;
  return t;
end $$;

-- إعادة حساب المجاميع مع التقريب كما في نور
create or replace function kashf.totals(p_cols jsonb, g jsonb) returns jsonb language plpgsql immutable set search_path='' as $$
declare i int; s numeric:=0; begin
  for i in 0..jsonb_array_length(p_cols)-1 loop
    if (p_cols->i->>'total')::boolean then g:=jsonb_set(g,array[i::text],to_jsonb(round(s))); s:=0;
    elsif jsonb_typeof(g->i)='number' then s:=s+(g->>i)::numeric; end if;
  end loop; return g;
end $$;

create or replace function kashf.applied(s kashf.sheets, p_states text[]) returns jsonb language plpgsql stable set search_path='' as $$
declare out jsonb:=s.rows; k record; begin
  for k in select * from kashf.changes where sheet_id=s.id and state=any(p_states) and closed_at is null order by id loop
    out:=jsonb_set(out,array[k.r::text,'g',k.c::text],k.new);
    out:=jsonb_set(out,array[k.r::text,'g'],kashf.totals(s.cols,out->k.r->'g'));
  end loop; return out;
end $$;

-- ---------- دوال المسؤول ----------
-- عدد الطلاب المكتمل رصدهم
create or replace function kashf.filled(p_cols jsonb, p_rows jsonb) returns int language sql immutable set search_path='' as $$
 select count(*)::int from jsonb_array_elements(p_rows) x where coalesce((x->>'mv')::boolean,false) or not exists(select 1 from jsonb_array_elements(p_cols) with ordinality k(v,n) where not coalesce((k.v->>'total')::boolean,false) and x->'g'->(k.n::int-1)='null'::jsonb) $$;

create or replace function public.a_state() returns jsonb language plpgsql stable security definer set search_path='' as $$
begin perform kashf.guard();
return jsonb_build_object('v',7,'view',(select view from kashf.settings),
 'settings',(select data from kashf.settings),
 'teachers',coalesce((select jsonb_agg(to_jsonb(t)-'key' order by t.name) from kashf.teachers t),'[]'),
 'assignments',coalesce((select jsonb_agg(to_jsonb(a)) from kashf.assignments a),'[]'),
 'sheets',coalesce((select jsonb_agg((to_jsonb(s)-'rows'-'head'-'cols'-'signature')||jsonb_build_object('count',jsonb_array_length(s.rows),'blank',(select count(*) from jsonb_array_elements(s.rows) x,jsonb_array_elements(x->'g') y where y='null'::jsonb),
    'teacher_id',coalesce(s.signer_id,(select teacher_id from kashf.assignments a where a.subject=s.subject and a.grade=s.grade and a.section=s.section))) order by s.ord,s.created_at) from kashf.sheets s),'[]'),
 'records',coalesce((select jsonb_agg((to_jsonb(r)-'rows'-'head'-'cols')||jsonb_build_object('count',jsonb_array_length(r.rows),'filled',kashf.filled(r.cols,r.rows),
    'moves',(select jsonb_agg(jsonb_build_object('name',x->'name','id',x->'id','mv',coalesce((x->>'mv')::boolean,false))) from jsonb_array_elements(r.rows) x where (x->>'mv')::boolean or (x->>'nw')::boolean),
    'teacher_id',coalesce(r.sent_by,(select teacher_id from kashf.assignments a where a.subject=r.subject and a.grade=r.grade and a.section=r.section))) order by r.ord,r.created_at) from kashf.records r),'[]'),
 'changes',coalesce((select jsonb_agg(to_jsonb(ch)||jsonb_build_object('sid',s.rows->ch.r->>'id') order by ch.id) from kashf.changes ch join kashf.sheets s on s.id=ch.sheet_id where ch.state<>'cancelled'),'[]'));
end $$;

create or replace function public.a_sheets(p_ids uuid[]) returns jsonb language plpgsql stable security definer set search_path='' as $$
begin perform kashf.guard();
return coalesce((select jsonb_agg(to_jsonb(s)) from kashf.sheets s where s.id=any(p_ids)),'[]'); end $$;

create or replace function public.a_log(p_id uuid) returns jsonb language plpgsql stable security definer set search_path='' as $$
begin perform kashf.guard();
return coalesce((select jsonb_agg(to_jsonb(l) order by l.id desc) from kashf.log l where l.sheet_id=p_id),'[]'); end $$;

create or replace function public.a_import(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare k jsonb; s kashf.sheets; nw int:=0; same int:=0; upd int:=0; cl int:=0; begin
 perform kashf.guard();
 for k in select * from jsonb_array_elements(p) loop
  select * into s from kashf.sheets where year=k->>'year' and term=k->>'term' and scope=k->>'scope' and grade=k->>'grade' and section=k->>'section' and subject=k->>'subject' for update;
  if s.id is null then
    insert into kashf.sheets(ord,scope,year,term,grade,section,subject,head,cols,rows) values((k->>'ord')::int,k->>'scope',k->>'year',k->>'term',k->>'grade',k->>'section',k->>'subject',k->'head',k->'cols',k->'rows') returning * into s;
    insert into kashf.log(sheet_id,actor,action) values(s.id,'المسؤول','رفع الكشف'); nw:=nw+1;
  elsif s.rows=k->'rows' and s.cols=k->'cols' then same:=same+1;
  elsif s.status='changes' and s.cols=k->'cols' and kashf.applied(s,array['open','done'])=k->'rows' then
    update kashf.changes set state='done',closed_at=now() where sheet_id=s.id and closed_at is null;
    update kashf.sheets set rows=k->'rows',status='returned',version=version+1,updated_at=now() where id=s.id;
    insert into kashf.log(sheet_id,actor,action,detail) values(s.id,'المسؤول','تأكد التعديل من ملف نور الجديد','وأعيد الكشف للمعلم'); cl:=cl+1;
  else
    update kashf.changes set state='cancelled',closed_at=now() where sheet_id=s.id and closed_at is null;
    update kashf.sheets set head=k->'head',cols=k->'cols',rows=k->'rows',status='pending',version=version+1,signature=null,signer=null,signer_id=null,paper=false,note=null,reply=null,approved_at=null,approved_by=null,signed_at=null,updated_at=now() where id=s.id;
    insert into kashf.log(sheet_id,actor,action,detail) values(s.id,'المسؤول','استبدال الكشف بملف أحدث','يلزم توقيع جديد'); upd:=upd+1;
  end if;
 end loop;
 return jsonb_build_object('new',nw,'same',same,'updated',upd,'closed',cl);
end $$;

create or replace function public.a_teacher_save(p jsonb) returns uuid language plpgsql security definer set search_path='' as $$
declare i uuid; begin perform kashf.guard();
 if length(trim(coalesce(p->>'name','')))<2 then raise exception 'اكتب اسم المعلم'; end if;
 if p->>'id' is null then insert into kashf.teachers(name,phone) values(trim(p->>'name'),coalesce(p->>'phone','')) returning id into i;
 else update kashf.teachers set name=trim(p->>'name'),key=case when phone is distinct from coalesce(p->>'phone','') then replace(gen_random_uuid()::text,'-','') else key end,fails=0,phone=coalesce(p->>'phone','') where id=(p->>'id')::uuid returning id into i; end if;
 return i; end $$;

create or replace function public.a_teacher_delete(p_id uuid) returns void language plpgsql security definer set search_path='' as $$
begin perform kashf.guard(); delete from kashf.teachers where id=p_id; end $$;

create or replace function public.a_teacher_newlink(p_id uuid) returns text language plpgsql security definer set search_path='' as $$
declare t text; begin perform kashf.guard();
 update kashf.teachers set token=default,key=default,fails=0,seen_at=null,notified_at=null where id=p_id returning token into t; return t; end $$;

create or replace function public.a_notified(p_id uuid) returns void language plpgsql security definer set search_path='' as $$
begin perform kashf.guard(); update kashf.teachers set notified_at=now() where id=p_id; end $$;

-- إسناد (أو إلغاء إسناد عند p_teacher = null) مجموعة من المواد/الفصول. الكشف الموقّع يبقى لصاحب التوقيع، وما كان قيد التعديل لا يُنقل.
create or replace function public.a_assign(p_teacher uuid, p_keys jsonb) returns int language plpgsql security definer set search_path='' as $$
declare k jsonb; n int:=0; begin perform kashf.guard();
 for k in select * from jsonb_array_elements(p_keys) loop
  if exists(select 1 from kashf.sheets s join kashf.assignments a using(subject,grade,section) where s.subject=k->>'subject' and s.grade=k->>'grade' and s.section=k->>'section' and s.status='changes' and a.teacher_id is distinct from p_teacher) then n:=n+1; continue; end if;
  if p_teacher is null then delete from kashf.assignments where subject=k->>'subject' and grade=k->>'grade' and section=k->>'section';
  else insert into kashf.assignments values(k->>'subject',k->>'grade',k->>'section',p_teacher) on conflict(subject,grade,section) do update set teacher_id=excluded.teacher_id; end if;
 end loop; return n; end $$;

create or replace function public.a_change(p_id bigint, p_state text, p_reason text) returns void language plpgsql security definer set search_path='' as $$
begin perform kashf.guard();
 if p_state not in('open','done','rejected') then raise exception 'حالة غير صحيحة'; end if;
 update kashf.changes set state=p_state,reason=nullif(trim(p_reason),'') where id=p_id and closed_at is null;
 if not found then raise exception 'STALE'; end if; end $$;

drop function if exists public.a_finish(uuid);
create or replace function public.a_finish(p_id uuid, p_reply text default null) returns void language plpgsql security definer set search_path='' as $$
declare s kashf.sheets; d int; x int; begin perform kashf.guard();
 select * into s from kashf.sheets where id=p_id for update;
 if s.status is distinct from 'changes' then raise exception 'STALE'; end if;
 if exists(select 1 from kashf.changes where sheet_id=p_id and closed_at is null and state='open') then raise exception 'بقيت درجات لم تحدد حالتها'; end if;
 select count(*) filter(where state='done'),count(*) filter(where state='rejected') into d,x from kashf.changes where sheet_id=p_id and closed_at is null;
 update kashf.sheets set rows=kashf.applied(s,array['done']),status='returned',reply=nullif(trim(p_reply),''),version=version+1,updated_at=now() where id=p_id;
 update kashf.changes set closed_at=now() where sheet_id=p_id and closed_at is null;
 insert into kashf.log(sheet_id,actor,action,detail) values(p_id,'المسؤول','تم التعديل في نور وأعيد الكشف للمعلم','عُدلت: '||d||'، لم تُعدل: '||x||coalesce('، الرد: '||nullif(trim(p_reply),''),''));
end $$;

create or replace function public.a_reopen(p_id uuid, p_reason text) returns void language plpgsql security definer set search_path='' as $$
begin perform kashf.guard();
 update kashf.sheets set status='pending',version=version+1,signature=null,signer=null,signer_id=null,paper=false,note=null,reply=null,approved_at=null,approved_by=null,signed_at=null,updated_at=now() where id=p_id and status='signed';
 if not found then raise exception 'STALE'; end if;
 insert into kashf.log(sheet_id,actor,action,detail) values(p_id,'المسؤول','إلغاء الاعتماد وإعادة الفتح',coalesce(p_reason,'')); end $$;

-- توقيع ورقي: لمن وقّع على النسخة المطبوعة
create or replace function public.a_paper(p_id uuid) returns void language plpgsql security definer set search_path='' as $$
declare t kashf.teachers; begin perform kashf.guard();
 select t1.* into t from kashf.teachers t1 join kashf.assignments a on a.teacher_id=t1.id join kashf.sheets s using(subject,grade,section) where s.id=p_id;
 if t.id is null then raise exception 'أسند الكشف لمعلم أولاً'; end if;
 update kashf.sheets set status='signed',paper=true,signature=null,signer=t.name,signer_id=t.id,signed_at=now(),version=version+1,updated_at=now() where id=p_id and status in('pending','returned');
 if not found then raise exception 'STALE'; end if;
 insert into kashf.log(sheet_id,actor,action,detail) values(p_id,'المسؤول','تسجيل توقيع ورقي','المعلم: '||t.name); end $$;

-- الاعتماد النهائي بعد توقيع المعلم
create or replace function public.a_approve(p_ids uuid[]) returns int language plpgsql security definer set search_path='' as $$
declare n int; w text; begin perform kashf.guard(); select coalesce(nullif(trim(data->>'admin'),''),'المسؤول') into w from kashf.settings;
 with u as(update kashf.sheets set approved_at=now(),approved_by=w,version=version+1,updated_at=now() where id=any(p_ids) and status='signed' and approved_at is null returning id)
 , l as(insert into kashf.log(sheet_id,actor,action) select id,w,'الاعتماد النهائي' from u returning 1) select count(*) into n from l;
 return n; end $$;

-- البحث عن طالب في كل الكشوف
create or replace function kashf.nz(t text) returns text language sql immutable set search_path='' as $$ select translate(lower(t),'أإآٱىةؤئ','اااايهوي') $$;
create or replace function public.a_find(p_q text) returns jsonb language plpgsql stable security definer set search_path='' as $$
begin perform kashf.guard(); if length(trim(p_q))<3 then return '[]'; end if;
 return coalesce((select jsonb_agg(q.j) from (select jsonb_build_object('sheet_id',s.id,'row',x,'cols',s.cols) j from kashf.sheets s,jsonb_array_elements(s.rows) x
   where position(kashf.nz(trim(p_q)) in kashf.nz(x->>'name'))>0 or position(trim(p_q) in x->>'id')>0 order by x->>'name',s.ord limit 150) q),'[]'); end $$;

create or replace function public.a_settings(p jsonb) returns void language plpgsql security definer set search_path='' as $$
begin perform kashf.guard(); update kashf.settings set data=data||p where id=1; end $$;

create or replace function public.a_delete(p_ids uuid[]) returns void language plpgsql security definer set search_path='' as $$
begin perform kashf.guard(); delete from kashf.sheets where id=any(p_ids); end $$;

-- ---------- الرصد المبدئي: المسؤول ----------
create or replace function public.a_rec_create(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare k jsonb; r kashf.records; nw int:=0; skip int:=0; upd int:=0; begin perform kashf.guard();
 for k in select * from jsonb_array_elements(p) loop
  select * into r from kashf.records where year=k->>'year' and term=k->>'term' and scope=k->>'scope' and grade=k->>'grade' and section=k->>'section' and subject=k->>'subject' for update;
  if r.id is null then insert into kashf.records(ord,year,term,scope,grade,section,subject,head,cols,rows) values((k->>'ord')::int,k->>'year',k->>'term',k->>'scope',k->>'grade',k->>'section',k->>'subject',k->'head',k->'cols',k->'rows'); nw:=nw+1;
  elsif r.status='open' and r.saved_at is null then update kashf.records set head=k->'head',cols=k->'cols',rows=k->'rows',version=version+1 where id=r.id; upd:=upd+1;
  else skip:=skip+1; end if;
 end loop; return jsonb_build_object('new',nw,'updated',upd,'skipped',skip); end $$;

create or replace function public.a_recs(p_ids uuid[]) returns jsonb language plpgsql stable security definer set search_path='' as $$
begin perform kashf.guard(); return coalesce((select jsonb_agg(to_jsonb(r)) from kashf.records r where r.id=any(p_ids)),'[]'); end $$;

-- p_status: back = إعادة للمعلم، entered = أُدخل في نور، sent = تراجع عن «أُدخل»
create or replace function public.a_rec_status(p_id uuid, p_status text, p_reply text default null) returns void language plpgsql security definer set search_path='' as $$
begin perform kashf.guard();
 update kashf.records set status=p_status,version=version+1,sent_by=case when p_status='back' and exists(select 1 from kashf.assignments a where a.subject=records.subject and a.grade=records.grade and a.section=records.section) then null else sent_by end,reply=case when p_status='back' then nullif(trim(p_reply),'') end,entered_at=case when p_status='entered' then now() end
  where id=p_id and ((p_status='back' and status in('sent','entered')) or (p_status='entered' and status='sent') or (p_status='sent' and status='entered'));
 if not found then raise exception 'STALE'; end if; end $$;

-- اعتماد نقل طالب على كل مواد فصله التي ما زالت عند المعلمين
create or replace function public.a_rec_move(p_id uuid, p_name text, p_sid text, p_mv boolean) returns jsonb language plpgsql security definer set search_path='' as $$
declare b kashf.records; r kashf.records; o jsonb; i int; hit int; ap int:=0; sk int:=0; begin perform kashf.guard();
 select * into b from kashf.records where id=p_id; if b.id is null then raise exception 'STALE'; end if;
 for r in select * from kashf.records q where q.year=b.year and q.term=b.term and q.scope=b.scope and q.grade=b.grade and q.section=b.section order by q.id for update loop
  o:=r.rows; hit:=null;
  for i in 0..jsonb_array_length(o)-1 loop if (coalesce(p_sid,'')<>'' and o->i->>'id'=p_sid) or o->i->>'name'=p_name then hit:=i; exit; end if; end loop;
  if (p_mv and (hit is null or coalesce((o->hit->>'mv')::boolean,false))) or (not p_mv and hit is not null) then continue; end if;
  if r.status not in('open','back') then sk:=sk+1; continue; end if;
  if p_mv then o:=jsonb_set(o,array[hit::text],(o->hit)||'{"mv":true}');
  else o:=o||jsonb_build_array(jsonb_build_object('n',jsonb_array_length(o)+1,'name',p_name,'id',coalesce(p_sid,''),'nw',true,'g',(select jsonb_agg(null::text) from jsonb_array_elements(r.cols)))); end if;
  update kashf.records set rows=o,version=version+1,saved_at=coalesce(saved_at,now()) where id=r.id; ap:=ap+1;
 end loop; return jsonb_build_object('applied',ap,'skipped',sk); end $$;

create or replace function public.a_rec_delete(p_ids uuid[]) returns void language plpgsql security definer set search_path='' as $$
begin perform kashf.guard(); delete from kashf.records where id=any(p_ids); end $$;

-- ---------- رابط الاطلاع: قراءة فقط، وبحسب ما يسمح به المسؤول ----------
create or replace function public.a_viewer(p jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare v jsonb; begin perform kashf.guard(); select view into v from kashf.settings where id=1 for update;
 if v->>'token' is null then v:=jsonb_build_object('on',false,'perms',jsonb_build_object('names',true,'minutes',true,'edits',false,'sheets',false)); end if;
 if v->>'token' is null or coalesce((p->>'renew')::boolean,false) then v:=(v-'seen')||jsonb_build_object('token',replace(gen_random_uuid()::text||gen_random_uuid()::text,'-','')); end if;
 if p ? 'on' then v:=v||jsonb_build_object('on',(p->>'on')::boolean); end if;
 if p ? 'perms' then v:=jsonb_set(v,'{perms}',(v->'perms')||(p->'perms')); end if;
 update kashf.settings set view=v where id=1; return v; end $$;

create or replace function kashf.viewer(p_token text) returns jsonb language plpgsql stable security definer set search_path='' as $$
declare v jsonb; begin
 select view into v from kashf.settings where id=1 and length(p_token)>=32 and view->>'token'=p_token and (view->>'on')::boolean;
 if v is null then raise exception 'BAD_LINK'; end if; return v->'perms'; end $$;

create or replace function public.v_state(p_token text) returns jsonb language plpgsql security definer set search_path='' as $$
declare pm jsonb; nam boolean; begin pm:=kashf.viewer(p_token);
 nam:=(pm->>'names')::boolean or (pm->>'minutes')::boolean or (pm->>'sheets')::boolean;
 update kashf.settings set view=jsonb_set(view,'{seen}',to_jsonb(now())) where id=1;
 return jsonb_build_object('v',7,'perms',pm,
  'records',coalesce((select jsonb_agg(jsonb_build_object('id',r.id,'ord',r.ord,'year',r.year,'term',r.term,'scope',r.scope,'grade',r.grade,'section',r.section,'subject',r.subject,'status',r.status,
     'sent_at',r.sent_at,'entered_at',r.entered_at,'saved_at',r.saved_at,'created_at',r.created_at,'count',jsonb_array_length(r.rows),'filled',kashf.filled(r.cols,r.rows),
     'teacher_id',case when nam then coalesce(r.sent_by,(select teacher_id from kashf.assignments a where a.subject=r.subject and a.grade=r.grade and a.section=r.section)) end) order by r.ord,r.created_at) from kashf.records r),'[]'),
  'settings',(select jsonb_build_object('school',data->'school','logo',data->'logo','deadlines',data->'deadlines') from kashf.settings where id=1),
  'teachers',case when nam then coalesce((select jsonb_agg(jsonb_build_object('id',t.id,'name',t.name) order by t.name) from kashf.teachers t),'[]') else '[]' end,
  'assignments','[]'::jsonb,
  'sheets',coalesce((select jsonb_agg(jsonb_build_object('id',s.id,'ord',s.ord,'year',s.year,'term',s.term,'scope',s.scope,'grade',s.grade,'section',s.section,'subject',s.subject,'status',s.status,
     'signed_at',s.signed_at,'approved_at',s.approved_at,'created_at',s.created_at,'paper',s.paper,'signer',case when nam then s.signer end,'count',jsonb_array_length(s.rows),
     'teacher_id',coalesce(s.signer_id,(select teacher_id from kashf.assignments a where a.subject=s.subject and a.grade=s.grade and a.section=s.section))) order by s.ord,s.created_at) from kashf.sheets s),'[]'),
  'changes',coalesce((select jsonb_agg(jsonb_build_object('id',ch.id,'sheet_id',ch.sheet_id,'state',ch.state,'created_at',ch.created_at,'closed_at',ch.closed_at)
     ||case when (pm->>'edits')::boolean then jsonb_build_object('r',ch.r,'c',ch.c,'student',ch.student,'label',ch.label,'old',ch.old,'new',ch.new) else '{}'::jsonb end order by ch.id) from kashf.changes ch where ch.state<>'cancelled'),'[]'));
end $$;

create or replace function public.v_sheets(p_token text, p_ids uuid[]) returns jsonb language plpgsql stable security definer set search_path='' as $$
declare pm jsonb; begin pm:=kashf.viewer(p_token);
 if (pm->>'sheets')::boolean then return coalesce((select jsonb_agg(to_jsonb(s)-'note'-'reply') from kashf.sheets s where s.id=any(p_ids)),'[]');
 elsif (pm->>'minutes')::boolean then return coalesce((select jsonb_agg(jsonb_build_object('id',s.id,'signer',s.signer,'signature',s.signature)) from kashf.sheets s where s.id=any(p_ids) and s.status='signed'),'[]');
 end if; raise exception 'BAD_LINK'; end $$;

-- ---------- دوال المعلم (بالرابط الخاص) ----------
create or replace function public.t_state(p_token text) returns jsonb language plpgsql security definer set search_path='' as $$
declare t kashf.teachers; begin t:=kashf.who(p_token);
 update kashf.teachers set seen_at=now() where id=t.id;
 return jsonb_build_object('v',6,'teacher',jsonb_build_object('name',t.name),
  'records',coalesce((select jsonb_agg(to_jsonb(r) order by r.ord,r.created_at) from kashf.records r left join kashf.assignments a using(subject,grade,section) where coalesce(r.sent_by,a.teacher_id)=t.id),'[]'),
  'settings',(select jsonb_build_object('phone',data->'phone','logo',data->'logo','school',data->'school','admin',data->'admin','deadlines',data->'deadlines') from kashf.settings),
  'sheets',coalesce((select jsonb_agg(to_jsonb(s) order by s.ord,s.created_at) from kashf.sheets s left join kashf.assignments a using(subject,grade,section) where coalesce(s.signer_id,a.teacher_id)=t.id),'[]'),
  'changes',coalesce((select jsonb_agg(to_jsonb(ch) order by ch.id) from kashf.changes ch join kashf.sheets s on s.id=ch.sheet_id left join kashf.assignments a using(subject,grade,section) where coalesce(s.signer_id,a.teacher_id)=t.id and ch.state<>'cancelled'),'[]'));
end $$;

-- دخول المعلم أول مرة من جهازه. خمس محاولات ثم انتظار ربع ساعة
create or replace function public.t_login(p_token text, p_pin text) returns jsonb language plpgsql security definer set search_path='' as $$
declare t kashf.teachers; begin
 select * into t from kashf.teachers where token=split_part(p_token,'.',1) and length(split_part(p_token,'.',1))>=32 for update;
 if t.id is null then raise exception 'BAD_LINK'; end if;
 if t.fails>=5 and t.fail_at>now()-interval '15 minutes' then return jsonb_build_object('ok',false,'wait',true); end if;
 if right(regexp_replace(t.phone,'\D','','g'),4)=p_pin then update kashf.teachers set fails=0 where id=t.id; return jsonb_build_object('ok',true,'key',t.key); end if;
 update kashf.teachers set fails=case when t.fails>=5 then 1 else t.fails+1 end,fail_at=now() where id=t.id;
 return jsonb_build_object('ok',false,'left',4-case when t.fails>=5 then 0 else t.fails end); end $$;

-- ---------- الرصد المبدئي: المعلم ----------
create or replace function kashf.myrec(p_token text, p_id uuid, p_version int) returns kashf.records language plpgsql security definer set search_path='' as $$
declare t kashf.teachers; r kashf.records; begin t:=kashf.who(p_token);
 select r1.* into r from kashf.records r1 where r1.id=p_id and coalesce(r1.sent_by,(select a.teacher_id from kashf.assignments a where a.subject=r1.subject and a.grade=r1.grade and a.section=r1.section))=t.id for update;
 if r.id is null then raise exception 'BAD_LINK'; end if;
 if r.version<>p_version then raise exception 'STALE'; end if; return r; end $$;

-- p_g: مصفوفة الدرجات بترتيب الطلاب والأعمدة، والمجاميع تُحسب هنا
create or replace function public.t_rec_save(p_token text, p_id uuid, p_version int, p_g jsonb) returns int language plpgsql security definer set search_path='' as $$
declare r kashf.records; o jsonb; i int; j int; x jsonb; v jsonb; g jsonb; any_v boolean; begin
 r:=kashf.myrec(p_token,p_id,p_version); if r.status not in('open','back') then raise exception 'STALE'; end if;
 if jsonb_typeof(p_g)<>'array' or jsonb_array_length(p_g)<>jsonb_array_length(r.rows) then raise exception 'STALE'; end if; o:='[]';
 for i in 0..jsonb_array_length(r.rows)-1 loop x:=p_g->i; g:='[]'; any_v:=false;
  for j in 0..jsonb_array_length(r.cols)-1 loop v:=coalesce(x->j,'null');
   if (r.cols->j->>'total')::boolean then v:='null';
   elsif not(v='null'::jsonb or v='"غائب"'::jsonb or (jsonb_typeof(v)='number' and (v#>>'{}')::numeric between 0 and (r.cols->j->>'max')::numeric)) then raise exception 'درجة غير صحيحة'; end if;
   g:=g||jsonb_build_array(v); end loop;
  o:=o||jsonb_build_array(jsonb_set(r.rows->i,'{g}',kashf.rectotals(r.cols,g))); end loop;
 update kashf.records set rows=o,saved_at=now(),version=version+1 where id=p_id returning version into i; return i; end $$;

-- المجموع يظهر فقط بعد اكتمال خانات الفترة
create or replace function kashf.rectotals(p_cols jsonb, g jsonb) returns jsonb language plpgsql immutable set search_path='' as $$
declare i int; s numeric:=0; full_ boolean:=true; begin
 for i in 0..jsonb_array_length(p_cols)-1 loop
  if (p_cols->i->>'total')::boolean then g:=jsonb_set(g,array[i::text],case when full_ then to_jsonb(round(s)) else 'null'::jsonb end); s:=0; full_:=true;
  elsif g->i='null'::jsonb then full_:=false;
  elsif jsonb_typeof(g->i)='number' then s:=s+(g->>i)::numeric; end if;
 end loop; return g; end $$;

-- نقل الطلاب: add إضافة طالب، del حذف طالب أضافه المعلم، mv نُقل من الفصل، unmv تراجع
create or replace function public.t_rec_student(p_token text, p_id uuid, p_version int, p_action text, p_row int default null, p_name text default null, p_sid text default null) returns jsonb language plpgsql security definer set search_path='' as $$
declare r kashf.records; o jsonb; nm text:=regexp_replace(trim(coalesce(p_name,'')),'\s+',' ','g'); sid text:=trim(coalesce(p_sid,'')); begin
 r:=kashf.myrec(p_token,p_id,p_version); if r.status not in('open','back') then raise exception 'STALE'; end if; o:=r.rows;
 if p_action='add' then
  if length(nm)<5 or length(nm)>120 then raise exception 'اكتب اسم الطالب كاملاً'; end if;
  if sid<>'' and sid!~'^[0-9]{10}$' then raise exception 'رقم الهوية 10 أرقام'; end if;
  if jsonb_array_length(o)>=80 then raise exception 'عدد الطلاب كبير'; end if;
  if exists(select 1 from jsonb_array_elements(o) x where x->>'name'=nm or (sid<>'' and x->>'id'=sid)) then raise exception 'الطالب موجود في الكشف'; end if;
  o:=o||jsonb_build_array(jsonb_build_object('n',jsonb_array_length(o)+1,'name',nm,'id',sid,'nw',true,'g',(select jsonb_agg(null::text) from jsonb_array_elements(r.cols))));
 elsif p_row is null or p_row<0 or p_row>=jsonb_array_length(o) then raise exception 'STALE';
 elsif p_action='del' and (o->p_row->>'nw')::boolean then o:=o-p_row;
  o:=(select jsonb_agg(case when (v->>'nw')::boolean then jsonb_set(v,'{n}',to_jsonb(k)) else v end order by k) from jsonb_array_elements(o) with ordinality z(v,k));
 elsif p_action='mv' then o:=jsonb_set(o,array[p_row::text],(o->p_row)||'{"mv":true}');
 elsif p_action='unmv' then o:=jsonb_set(o,array[p_row::text],(o->p_row)-'mv');
 else raise exception 'STALE'; end if;
 update kashf.records set rows=o,version=version+1,saved_at=now() where id=p_id returning * into r; return to_jsonb(r); end $$;

create or replace function public.t_rec_send(p_token text, p_id uuid, p_version int, p_note text default null) returns void language plpgsql security definer set search_path='' as $$
declare r kashf.records; t kashf.teachers; begin r:=kashf.myrec(p_token,p_id,p_version); t:=kashf.who(p_token);
 if r.status not in('open','back') then raise exception 'STALE'; end if;
 if kashf.filled(r.cols,r.rows)<jsonb_array_length(r.rows) then raise exception 'بقي طلاب لم تُرصد درجاتهم'; end if;
 update kashf.records set status='sent',sent_by=t.id,sent_name=t.name,sent_at=now(),note=nullif(left(trim(p_note),1000),''),reply=null,version=version+1 where id=p_id; end $$;

create or replace function public.t_rec_recall(p_token text, p_id uuid, p_version int) returns void language plpgsql security definer set search_path='' as $$
declare r kashf.records; begin r:=kashf.myrec(p_token,p_id,p_version);
 if r.status<>'sent' then raise exception 'STALE'; end if; update kashf.records set status='open',sent_by=null,version=version+1 where id=p_id; end $$;

create or replace function kashf.mine(p_token text, p_id uuid, p_version int) returns kashf.sheets language plpgsql security definer set search_path='' as $$
declare t kashf.teachers; s kashf.sheets; begin t:=kashf.who(p_token);
 select s1.* into s from kashf.sheets s1 where s1.id=p_id and exists(select 1 from kashf.assignments a where a.teacher_id=t.id and a.subject=s1.subject and a.grade=s1.grade and a.section=s1.section) for update;
 if s.id is null then raise exception 'BAD_LINK'; end if;
 if s.version<>p_version or s.status not in('pending','returned') then raise exception 'STALE'; end if;
 return s; end $$;

create or replace function public.t_sign(p_token text, p_id uuid, p_version int, p_signature text) returns void language plpgsql security definer set search_path='' as $$
declare s kashf.sheets; n text; begin s:=kashf.mine(p_token,p_id,p_version);
 if p_signature !~ '^data:image/png;base64,[A-Za-z0-9+/=]+$' or length(p_signature) not between 200 and 200000 then raise exception 'التوقيع غير صالح'; end if;
 n:=(kashf.who(p_token)).name;
 update kashf.sheets set status='signed',version=version+1,signature=p_signature,signer=n,signer_id=(kashf.who(p_token)).id,signed_at=now(),updated_at=now() where id=p_id;
 insert into kashf.log(sheet_id,actor,action) values(p_id,n,'وقّع بالمطابقة'); end $$;

drop function if exists public.t_submit(text,uuid,int,jsonb);
create or replace function public.t_submit(p_token text, p_id uuid, p_version int, p_changes jsonb, p_note text default null) returns void language plpgsql security definer set search_path='' as $$
declare s kashf.sheets; n text; k jsonb; col jsonb; cur jsonb; v jsonb; cnt int:=0; begin
 s:=kashf.mine(p_token,p_id,p_version); n:=(kashf.who(p_token)).name;
 p_note:=nullif(left(trim(p_note),1000),'');
 if jsonb_array_length(p_changes)=0 and p_note is null then raise exception 'لا توجد تعديلات'; end if;
 for k in select * from jsonb_array_elements(p_changes) loop
  col:=s.cols->(k->>'c')::int; cur:=s.rows->(k->>'r')::int->'g'->(k->>'c')::int; v:=k->'new';
  if col is null or cur is null or (col->>'total')::boolean then raise exception 'خانة غير صحيحة'; end if;
  if not(v='"غائب"'::jsonb or (jsonb_typeof(v)='number' and (v#>>'{}')::numeric between 0 and (col->>'max')::numeric)) then raise exception 'درجة غير صحيحة'; end if;
  if v=cur then raise exception 'الدرجة لم تتغير'; end if;
  if exists(select 1 from kashf.changes where sheet_id=p_id and closed_at is null and r=(k->>'r')::int and c=(k->>'c')::int) then raise exception 'خانة مكررة'; end if;
  insert into kashf.changes(sheet_id,r,c,student,label,old,new) values(p_id,(k->>'r')::int,(k->>'c')::int,s.rows->(k->>'r')::int->>'name',(col->>'p')||' - '||(col->>'t'),cur,v); cnt:=cnt+1;
 end loop;
 update kashf.sheets set status='changes',note=p_note,reply=null,version=version+1,updated_at=now() where id=p_id;
 insert into kashf.log(sheet_id,actor,action,detail) values(p_id,n,'أفاد بعدم المطابقة','عدد الدرجات: '||cnt||coalesce('، ملاحظة: '||p_note,'')); end $$;

-- سحب الطلب قبل أن يبدأ المسؤول بمعالجته
create or replace function public.t_withdraw(p_token text, p_id uuid, p_version int) returns void language plpgsql security definer set search_path='' as $$
declare t kashf.teachers; s kashf.sheets; begin t:=kashf.who(p_token);
 select s1.* into s from kashf.sheets s1 join kashf.assignments a using(subject,grade,section) where s1.id=p_id and a.teacher_id=t.id for update of s1;
 if s.id is null then raise exception 'BAD_LINK'; end if;
 if s.version<>p_version or s.status<>'changes' then raise exception 'STALE'; end if;
 if exists(select 1 from kashf.changes where sheet_id=p_id and closed_at is null and state<>'open') then raise exception 'بدأت معالجة الطلب، ولا يمكن سحبه الآن'; end if;
 update kashf.changes set state='cancelled',closed_at=now() where sheet_id=p_id and closed_at is null;
 update kashf.sheets set status='pending',note=null,version=version+1,updated_at=now() where id=p_id;
 insert into kashf.log(sheet_id,actor,action) values(p_id,t.name,'سحب طلب التعديل'); end $$;

-- ---------- الصلاحيات ----------
do $$ declare f text; begin
 for f in select p.oid::regprocedure::text from pg_catalog.pg_proc p where p.pronamespace='public'::regnamespace and p.proname in('a_state','a_sheets','a_log','a_import','a_teacher_save','a_teacher_delete','a_teacher_newlink','a_notified','a_assign','a_change','a_finish','a_reopen','a_settings','a_delete','a_paper','a_find','a_approve','a_viewer','a_rec_create','a_recs','a_rec_status','a_rec_move','a_rec_delete') loop
  execute 'revoke all on function '||f||' from public, anon'; execute 'grant execute on function '||f||' to authenticated'; end loop;
 for f in select p.oid::regprocedure::text from pg_catalog.pg_proc p where p.pronamespace='public'::regnamespace and p.proname in('t_state','t_sign','t_submit','t_withdraw','v_state','v_sheets','t_login','t_rec_student','t_rec_save','t_rec_send','t_rec_recall') loop
  execute 'revoke all on function '||f||' from public'; execute 'grant execute on function '||f||' to anon, authenticated'; end loop;
end $$;
revoke all on all functions in schema kashf from public, anon, authenticated;
notify pgrst, 'reload schema';
select 'تم التجهيز بنجاح' as "النتيجة", (select email from auth.users u join kashf.settings s on s.admin_uid=u.id) as "حساب المسؤول";
