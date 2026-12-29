/* إغلاق الموقع مؤقتًا: يقرأ الحالة من Supabase ويعرض شاشة «الموقع متوقف» عند الإغلاق. يفشل مفتوحًا إن تعذّر الاتصال. */
(function(){
  var U="https://vmexqibomkusfghgavmz.supabase.co",K="sb_publishable_d-SQVl-OckC7FyaEiTE9dg_naUN5aSs",KEY="mz:site";
  function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
  function show(s){
    var o=document.getElementById("mz-closed");
    if(!s||!s.closed){if(o){o.remove();document.documentElement.style.overflow=""}return}
    var msg=s.message||"نلقاكم مع بداية الفصل الدراسي الثاني بإذن الله.\nلأي استفسار تواصل مع المعلم.",
      raw=String(s.contact||""),wm=/(?:\+?966|0)?(5\d{8})/.exec(raw.replace(/[\s-]/g,"")),
      c=wm?'<a class="wa" href="https://wa.me/966'+wm[1]+'" target="_blank" rel="noopener">💬 تواصل مع المعلم عبر واتساب</a>':(raw?'<div class="ct"><small>للتواصل مع المعلم</small><b dir="auto">'+esc(raw)+"</b></div>":"");
    var h='<img class="lg" src="/assets/site-logo-5ef0fe4e9e.png" alt="" width="124" height="127"><div class="bx"><h1>الموقع متوقف مؤقتًا</h1><p>'+esc(msg).replace(/\n/g,"<br>")+"</p>"+c+'<div class="sg">المعلم: ماجد بن أحمد الزهراني<br>مدرسة سلمة بن الأكوع الابتدائية</div></div>';
    if(!o){o=document.createElement("div");o.id="mz-closed";
      var st=document.createElement("style");
      st.textContent="#mz-closed,#mz-closed *{box-sizing:border-box}#mz-closed{position:fixed;inset:0;z-index:2147483647;background:linear-gradient(160deg,#0a3a44,#0f6b66 60%,#14917a);display:flex;align-items:center;justify-content:center;padding:20px;font-family:HNArabic,Tahoma,Arial,sans-serif;direction:rtl;overflow:auto}#mz-closed .bx{background:#fff;border-radius:24px;max-width:460px;width:100%;padding:28px 22px;text-align:center;box-shadow:0 20px 60px rgba(0,0,0,.35);color:#12263f}#mz-closed .lg{display:block;margin:0 auto 14px;width:124px;height:auto}#mz-closed-in{width:100%;max-width:460px}#mz-closed .wa{display:block;background:#16a34a;color:#fff;text-decoration:none;border-radius:99px;padding:13px;font-size:18px;font-weight:700;margin:6px 0 14px}#mz-closed h1{margin:10px 0 8px;font-size:26px;color:#0a3a44}#mz-closed p{margin:0 0 14px;font-size:18px;line-height:1.9}#mz-closed .ct{background:#effaf5;border:1.5px solid #bfe8d6;border-radius:16px;padding:12px;margin:8px 0 14px}#mz-closed .ct small{display:block;color:#5d7a8a;font-size:14px}#mz-closed .ct b{font-size:22px;color:#0b8a63;word-break:break-all}#mz-closed .sg{color:#5d7a8a;font-size:14px;line-height:1.8}";
      o.appendChild(st);var d=document.createElement("div");d.id="mz-closed-in";o.appendChild(d);document.documentElement.appendChild(o)}
    o.querySelector("#mz-closed-in").innerHTML=h;document.documentElement.style.overflow="hidden";
  }
  try{var c=JSON.parse(localStorage.getItem(KEY)||"null");if(c)show(c)}catch(e){}
  try{fetch(U+"/rest/v1/rpc/site_status",{method:"POST",headers:{apikey:K,Authorization:"Bearer "+K,"Content-Type":"application/json"},body:"{}"}).then(function(r){return r.json()}).then(function(s){if(s&&typeof s==="object"&&"closed"in s){try{localStorage.setItem(KEY,JSON.stringify(s))}catch(e){}show(s)}}).catch(function(){})}catch(e){}
})();
