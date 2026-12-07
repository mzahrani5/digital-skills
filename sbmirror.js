/* نسخ تسليمات الطلاب إلى قاعدة Supabase بالتوازي مع الجدول القديم. لا يؤثر فشله على الطالب. */
(function(){
var U='https://vmexqibomkusfghgavmz.supabase.co',K='sb_publishable_d-SQVl-OckC7FyaEiTE9dg_naUN5aSs';
window.sbMirror=function(y){
  try{
    
    var cls=String(y.cls||'').replace(/[٠-٩]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'.indexOf(d)}).replace(/\s+/g,' ').trim();
    fetch(U+'/rest/v1/rpc/submit_result',{method:'POST',keepalive:true,
      headers:{'Content-Type':'application/json',apikey:K},
      body:JSON.stringify({p_name:String(y.name||'').replace(/\s+/g,' ').trim(),p_class:cls,p_lesson_code:y.lessonId,p_lesson_title:y.lesson,
        p_score:y.score,p_task:y.task,p_questions:y.quiz,p_sim_rating:y.reflect||null,p_answers:y.answers,p_report:y.report,
        p_due:y.late?'متأخر':'في الموعد',p_steps:y.steps||null})
    }).catch(function(){});
  }catch(e){}
};
})();

/* المرحلة ٣: التسليم والمحاولات من Supabase أولًا، وأي خلل يعيد الطالب للجدول القديم تلقائيًا (تُرجع null). */
(function(){
var U='https://vmexqibomkusfghgavmz.supabase.co',K='sb_publishable_d-SQVl-OckC7FyaEiTE9dg_naUN5aSs';
function nm(s){return String(s||'').replace(/\s+/g,' ').trim()}
function cl(s){return nm(String(s||'').replace(/[٠-٩]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'.indexOf(d)}))}
function rpc(fn,body,ms){
  var c=new AbortController(),t=setTimeout(function(){c.abort()},ms||15000);
  return fetch(U+'/rest/v1/rpc/'+fn,{method:'POST',signal:c.signal,headers:{'Content-Type':'application/json',apikey:K},body:JSON.stringify(body)})
   .then(function(r){clearTimeout(t);if(r.ok)return r.json();return r.text().then(function(x){try{console.warn('[sb] '+fn+' '+r.status+': '+x.slice(0,300))}catch(e){}return null})}).catch(function(e){clearTimeout(t);try{console.warn('[sb] '+fn+' failed: '+e)}catch(x){}return null});
}
window.sbSubmit=function(y){
  return rpc('submit_result2',{p_name:nm(y.name),p_class:cl(y.cls),p_lesson_code:y.lessonId,p_lesson_title:y.lesson,p_score:y.score,p_task:y.task,p_questions:y.quiz,p_sim_rating:y.reflect||null,p_answers:y.answers,p_report:y.report,p_due:y.late?'متأخر':'في الموعد',p_steps:y.steps||null},20000)
   .then(function(r){if(r&&r.status&&r.status!=='saved'&&r.status!=='duplicate'){try{console.warn('[sb] submit_result2 status: '+r.status+' '+(r.message||''))}catch(e){}}return r&&typeof r==='object'&&r.status?r:null});
};
window.sbSent=function(n,c,l){return rpc('sent_check',{p_name:nm(n),p_class:cl(c),p_lesson:l},8000).then(function(r){return r&&typeof r==='object'?r:null})};
window.sbRetry=function(q){
  if(q.retryCheck)return rpc('retry_check',{p_name:nm(q.n),p_class:cl(q.c),p_lesson:q.l},8000).then(function(r){return r&&typeof r==='object'&&'retry' in r?r:null});
  if(q.retryReq)return rpc('retry_request',{p_name:nm(q.n),p_class:cl(q.c),p_lesson:q.l,p_note:q.note||''},10000).then(function(r){return r&&typeof r==='object'&&'ok' in r?r:null});
  return Promise.resolve(null);
};
})();
