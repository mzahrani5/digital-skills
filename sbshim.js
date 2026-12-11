/* رابط المعلم (?t=اسم): إن كان المعلم مسجّلًا في Supabase فكل نداءات "الجدول" تذهب إلى قاعدة البيانات.
   وإن لم يكن مسجّلًا (معلم قديم بجدول) تمرّ النداءات كما هي دون أي تغيير. */
(function(){
var U='https://vmexqibomkusfghgavmz.supabase.co',K='sb_publishable_d-SQVl-OckC7FyaEiTE9dg_naUN5aSs';
var MAIN='https://script.google.com/macros/s/AKfycbwYD8X8v-Y0SwcVPAi4j_paxV9BNukDY_JsdzI0AoU_zqdz5Hn-idz-1wHiHayqb8jZJA/exec';
var of=window.fetch.bind(window);
function J(o){return new Response(JSON.stringify(o),{status:200,headers:{'Content-Type':'application/json'}})}
function nm(s){return String(s||'').replace(/\s+/g,' ').trim()}
function cl(s){return nm(String(s||'').replace(/[٠-٩]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'.indexOf(d)}))}
function rpc(fn,body,ms){var c=new AbortController(),t=setTimeout(function(){c.abort()},ms||15000);
  return of(U+'/rest/v1/rpc/'+fn,{method:'POST',signal:c.signal,headers:{'Content-Type':'application/json',apikey:K},body:JSON.stringify(body)})
   .then(function(r){clearTimeout(t);return r.ok?r.json():null}).catch(function(){clearTimeout(t);return null})}
function slugOf(u){var m=/^sb:\/\/([a-z][a-z0-9-]{1,24})/.exec(u);return m?m[1]:''}
function canon(s,b){return rpc('t_check_name',{p_slug:s,p_cls:nm(b.cls),p_name:nm(b.name)},8000).then(function(r){return r&&r.ok&&r.name?{n:r.name,c:r.cls||nm(b.cls)}:{n:nm(b.name),c:nm(b.cls)}})}
function pre(s,c){return s+'|'+nm(c)}
function post(u,o){
  var s=slugOf(u),b={};try{b=JSON.parse((o&&o.body)||'{}')}catch(e){}
  if(b.checkName)return rpc('t_check_name',{p_slug:s,p_cls:nm(b.cls),p_name:nm(b.name)}).then(function(r){return J(r||{ok:false,status:'busy'})});
  if(b.sentCheck)return rpc('sent_check',{p_name:nm(b.n),p_class:pre(s,b.c),p_lesson:b.l},8000).then(function(r){return J(r||{sent:false})});
  if(b.retryCheck)return rpc('retry_check',{p_name:nm(b.n),p_class:pre(s,b.c),p_lesson:b.l},8000).then(function(r){return J(r||{retry:false})});
  if(b.exam&&b.examId&&b.name)return canon(s,b).then(function(k){return rpc('exam_submit',{p_name:k.n,p_class:pre(s,k.c),p_exam:String(b.examId),p_lessons:b.lessons||'',p_score:Number(b.score)||0,p_total:Number(b.total)||0,p_pct:Number(b.pct)||0,p_tasks:b.tasks||'',p_report:b.report||'',p_late:!!b.late,p_steps:b.steps||[]},20000)}).then(function(r){return J(r&&r.status?r:{status:'error',message:'تعذّر الحفظ، حاول بعد قليل.'})});
  if(b.retryReq)return rpc('retry_request',{p_name:nm(b.n),p_class:pre(s,b.c),p_lesson:b.l,p_note:b.note||''},10000).then(function(r){return J(r||{ok:false,message:'تعذّر الإرسال، حاول بعد قليل.'})});
  if(b.lessonId&&b.name)return canon(s,b).then(function(k){return rpc('submit_result2',{p_name:k.n,p_class:pre(s,k.c),p_lesson_code:b.lessonId,p_lesson_title:b.lesson,p_score:b.score,p_task:b.task,p_questions:b.quiz,p_sim_rating:b.reflect||null,p_answers:b.answers,p_report:b.report,p_due:b.late?'متأخر':'في الموعد',p_steps:b.steps||null},25000)})
     .then(function(r){return J(r&&r.status?r:{status:'error',message:'تعذّر الحفظ، حاول بعد قليل.'})});
  return Promise.resolve(J({ok:false,status:'unsupported'}))}
function get(u){
  var s=slugOf(u),a=(/[?&]action=([a-zA-Z]+)/.exec(u)||[])[1];
  if(a==='classes')return rpc('t_classes',{p_slug:s},8000).then(function(r){return J(r&&r.ok?{ok:true,classes:r.classes,closed:r.closed||[],maint:null,videos:[]}:{ok:false})});
  if(a==='prof')return Promise.all([rpc('t_info',{p_slug:s},8000),rpc('t_region',{p_slug:s},6000)]).then(function(z){var r=z[0];return J(r&&r.ok?{ok:true,prof:{name:r.name,school:r.school||'',region:typeof z[1]==='string'?z[1]:''}}:{ok:true,prof:null})});
  if(a==='news')return Promise.all([rpc('t_news',{p_slug:s},8000),rpc('t_stars',{p_slug:s},6000)]).then(function(z){var r=z[0],st=z[1];return J(r&&r.ok?{ok:true,stars:(st&&st.top)?st:null,news:(r.news||[]).map(function(n){if(n&&n.link)n.link=String(n.link).replace(/([?&]lesson=)g4-/,'$1').replace('m-zahrani.com/?t=','m-zahrani.com/projects/?t=');return n})}:{ok:true,news:[]})});
  return Promise.resolve(J({ok:false,status:'unsupported'}))}
window.fetch=function(u,o){
  try{var url=typeof u==='string'?u:(u&&u.url)||'';
    if(url.indexOf('sb://')===0)return (o&&o.method==='POST'?post(url,o):get(url));
    if(url.indexOf(MAIN)===0&&o&&o.method==='POST'){var pb={};try{pb=JSON.parse(o.body||'{}')}catch(e){}
      if(pb.survey){rpc('submit_survey',{p:pb},8000)}
      if(pb.report&&pb.code!=null&&!pb.lessonId&&!pb.exam){
        return rpc('parent_report',{p_code:String(pb.code),p_consent:!!pb.consent},10000).then(function(r){
          if(r&&r.ok){r.missing=[];r.exams=[];r.badges=[];r.starHist=[];r.stars=false;r.starsOn=false;(r.lessons||[]).forEach(function(l){l.task=l.task||'';l.quiz=l.quiz||'';l.answers=l.answers||'';l.late=false;l.steps=[]})}
          if(r&&r.ok)return rpc('parent_exams',{p_code:String(pb.code)},8000).then(function(ex){if(ex&&ex.length)r.exams=ex;return J(r)});
          if(r&&r.status==='consent')return J(r);
          return of(u,o)})}}
    if(url.indexOf(MAIN+'?action=teacher&t=')===0){var s=decodeURIComponent(url.split('&t=')[1]||'').toLowerCase();
      return Promise.all([rpc('t_info',{p_slug:s},6000),rpc('t_region',{p_slug:s},6000)]).then(function(z){var r=z[0];
        if(r&&r.ok)return J({ok:true,teacher:{url:'sb://'+s,name:r.name,school:r.school||'',region:typeof z[1]==='string'?z[1]:''}});
        return of(u,o)})}
  }catch(e){}
  return of(u,o)};
})();
