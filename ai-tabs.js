(function(){
var MAP={basics:["ai-basics"],lab:["ai-lab"],gen:["ai-gen"],safe:["ai-safe"],myth:["ai-myth"],ksa:["ai-ksa","ai-lessons","ai-terms"],quiz:["ai-quiz"],parents:["ai-parents"]};
var ORDER=["basics","lab","gen","safe","myth","ksa","quiz","parents"];
var K="mz:ai:"+(new URLSearchParams(location.search).get("t")||"");
var AR=function(n){return String(n).replace(/\d/g,function(d){return"٠١٢٣٤٥٦٧٨٩"[d]})};
function seen(){try{return JSON.parse(localStorage.getItem(K)||"[]")}catch(e){return[]}}
function save(a){try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}}
var st=document.createElement("style");
st.textContent=".ai-off{display:none!important}.ai-nav button[aria-selected=true]{background:#3b3f9e;border-color:#3b3f9e;color:#fff}.ai-nav button.seen:not([aria-selected=true])::before{content:'✓ ';color:#17844e}.ai-prog{display:flex;align-items:center;gap:10px;margin-top:-10px;scroll-margin-top:190px}.ai-pbar{flex:1;height:8px;border-radius:99px;background:var(--surface-2);border:1px solid var(--line);overflow:hidden}.ai-pbar i{display:block;height:100%;background:linear-gradient(90deg,#3b3f9e,#17806f);border-radius:99px;transition:width .4s}.ai-prog small{font-weight:700;color:var(--muted);white-space:nowrap}.ai-next{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-top:6px}.ai-next .btn{flex:1 1 200px}.ai-done{text-align:center;padding:14px;border-radius:16px;background:var(--ok-bg);color:var(--ok);font-weight:800}";
document.head.appendChild(st);
function enhance(nav){
 if(nav.dataset.tabs)return;
 var root=nav.parentNode,fresh=nav.cloneNode(true);fresh.dataset.tabs="1";nav.replaceWith(fresh);nav=fresh;
 var btns=[].slice.call(nav.children),labels=btns.map(function(b){return b.textContent});
 var pr=document.createElement("div");pr.className="ai-prog";pr.innerHTML='<div class="ai-pbar"><i></i></div><small></small>';nav.after(pr);
 var nx=document.createElement("div");nx.className="ai-next";root.appendChild(nx);
 var cur=-1;
 function mark(i){var s=seen();if(s.indexOf(ORDER[i])<0){s.push(ORDER[i]);save(s)}}
 function paint(){
  var s=seen();
  btns.forEach(function(b,i){b.classList.toggle("seen",s.indexOf(ORDER[i])>=0);b.setAttribute("aria-selected",i===cur?"true":"false")});
  pr.querySelector("i").style.width=Math.round(s.length/ORDER.length*100)+"%";
  pr.querySelector("small").textContent="زرت "+AR(s.length)+" من "+AR(ORDER.length)+" أقسام";
 }
 function show(i,scroll){
  cur=i;
  ORDER.forEach(function(k,j){MAP[k].forEach(function(id){var e=document.getElementById(id);if(e)e.classList.toggle("ai-off",j!==i)})});
  mark(i);paint();nx.replaceChildren();
  if(i<ORDER.length-1){
   var b=document.createElement("button");b.type="button";b.className="btn";b.textContent="التالي: "+labels[i+1]+" ←";
   b.onclick=function(){show(i+1,true)};nx.appendChild(b);
  }else{
   var d=document.createElement("div");d.className="ai-done";d.style.flex="1";
   d.textContent=seen().length>=ORDER.length?"🎉 أنهيت أقسام الركن كلها. أحسنت!":"أكمل بقية الأقسام من الشريط أعلاه";nx.appendChild(d);
  }
  if(i>0){var p=document.createElement("button");p.type="button";p.className="btn ghost";p.textContent="→ السابق";p.onclick=function(){show(i-1,true)};nx.appendChild(p)}
  if(scroll)pr.scrollIntoView({behavior:"smooth",block:"start"});
 }
 btns.forEach(function(b,i){b.onclick=function(){show(i,true)}});
 var s0=seen(),start=0;for(var j=0;j<ORDER.length;j++){if(s0.indexOf(ORDER[j])<0){start=j;break}}
 show(start,false);
}
function scan(){var n=document.querySelector(".ai-nav");if(n)enhance(n)}
new MutationObserver(scan).observe(document.documentElement,{childList:true,subtree:true});
scan();
})();
