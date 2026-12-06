/* نسخ تسليمات الطلاب إلى قاعدة Supabase بالتوازي مع الجدول القديم. لا يؤثر فشله على الطالب. */
(function(){
var U='https://vmexqibomkusfghgavmz.supabase.co',K='sb_publishable_d-SQVl-OckC7FyaEiTE9dg_naUN5aSs';
window.sbMirror=function(y){
  try{
    if(/[?&]t=/.test(location.search))return;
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
