(function(){
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
var AR=function(n){return String(n).replace(/\d/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[d]})};
var css=document.createElement('style');css.textContent=
'.jr{--g:#1d6fb8;background:var(--surface);border:1px solid var(--line);border-radius:22px;padding:16px 0 14px;box-shadow:0 10px 26px -18px #143c6459;overflow:hidden}'+
'.jr-h{display:flex;flex-direction:column;gap:2px;padding:0 16px 10px}.jr-h b{font:800 17px var(--f-display);color:var(--ink)}.jr-h small{color:var(--muted);font-size:12.5px}'+
'.jr-bar{margin:0 16px 4px;height:8px;border-radius:9px;background:var(--surface-2);overflow:hidden;border:1px solid var(--line)}.jr-bar i{display:block;height:100%;background:linear-gradient(270deg,var(--g),var(--teal));border-radius:9px}'+
'.jr-sc{overflow-x:auto;padding:30px 16px 6px;scrollbar-width:none;-webkit-overflow-scrolling:touch}.jr-sc::-webkit-scrollbar{display:none}'+
'.jr-rd{position:relative;display:flex;gap:0;width:max-content;align-items:flex-start}'+
'.jr-rd:before{content:"";position:absolute;inset-inline:22px;top:20px;border-top:4px dashed var(--line)}'+
'.jr-n{position:relative;width:62px;flex:0 0 auto;display:flex;flex-direction:column;align-items:center;gap:5px;background:none;border:0;padding:0;font:inherit;color:var(--muted);cursor:pointer}'+
'.jr-c{width:42px;height:42px;border-radius:50%;display:grid;place-items:center;font:800 15px var(--f-display);background:var(--surface);border:3px solid var(--line);position:relative;z-index:1}'+
'.jr-n small{font-size:11px;line-height:1.2;text-align:center}'+
'.jr-n.done .jr-c{background:var(--g);border-color:var(--g);color:#fff}.jr-n.done{color:var(--ink)}'+
'.jr-n.brk .jr-c{background:#fff7e0;border-color:#f1d27a;font-size:20px}'+
'.jr-n.cur .jr-c{width:50px;height:50px;margin-top:-4px;background:#e8692f;border-color:#fff;color:#fff;box-shadow:0 0 0 4px #e8692f,0 8px 18px -6px #e8692f;animation:jrp 2s ease-in-out infinite}'+
'.jr-n.cur{color:#e8692f;font-weight:800}.jr-n.sel .jr-c{outline:3px solid var(--sun);outline-offset:2px}'+
'.jr-here{position:absolute;top:-30px;background:#e8692f;color:#fff;font:800 11px var(--f-body);border-radius:99px;padding:2px 9px;white-space:nowrap;z-index:2}'+
'.jr-here:after{content:"";position:absolute;bottom:-4px;left:50%;margin-left:-4px;border:4px solid transparent;border-top-color:#e8692f;border-bottom:0}'+
'@keyframes jrp{50%{box-shadow:0 0 0 8px #e8692f44,0 8px 18px -6px #e8692f}}@media(prefers-reduced-motion:reduce){.jr-n.cur .jr-c{animation:none}}'+
'.jr-d{margin:6px 16px 0;padding:12px 14px;border-radius:16px;background:var(--surface-2);border:1px solid var(--line);display:flex;flex-direction:column;gap:6px}'+
'.jr-d .k{font-size:12px;color:var(--muted)}.jr-d a{display:block;font-weight:800;color:var(--g);text-decoration:none;line-height:1.5}.jr-d .t{font-size:12.5px;color:var(--muted)}';
document.head.appendChild(css);

function build(){
 if(typeof planWeeks!=='function'||typeof weekNow!=='function')return null;
 var wn=weekNow(),cur=wn.cur;if(!cur)return null;
 var today=new Date().toISOString().slice(0,10),g=0;try{g=myGrade()}catch(e){}
 var items=wn.W.filter(function(w){return w.t===cur.t});
 var pl=null;if(g){try{pl=planFor(g,cur.t)}catch(e){}}
 var total=items.filter(function(w){return !w.brk}).length,doneN=items.filter(function(w){return !w.brk&&w.to<today}).length;
 var curIdx=items.indexOf(cur),inBrk=cur.brk;
 var box=el('section','jr');if(g&&typeof GCOL!=='undefined')box.style.setProperty('--g',GCOL[g]);
 var h=el('div','jr-h'),hb=el('div');hb.appendChild(el('b',0,'🧭 رحلة الأسابيع · '+(cur.t===1?'الفصل الدراسي الأول':'الفصل الدراسي الثاني')));
 var weekNo=inBrk?null:cur.i+1;
 h.appendChild(hb);h.appendChild(el('small',0,inBrk?'إجازة · '+cur.brk:'أنت في الأسبوع '+AR(weekNo)+' من '+AR(total)));box.appendChild(h);
 var bar=el('div','jr-bar'),fill=el('i');fill.style.width=Math.round(doneN/total*100)+'%';bar.appendChild(fill);box.appendChild(bar);
 var sc=el('div','jr-sc'),rd=el('div','jr-rd'),det=el('div','jr-d');
 var fmt=function(d){try{return new Date(d+'T00:00').toLocaleDateString('ar-SA-u-ca-gregory',{day:'numeric',month:'long'})}catch(e){return d}};
 function show(w,btn){
  rd.querySelectorAll('.jr-n').forEach(function(b){b.classList.remove('sel')});btn.classList.add('sel');
  det.replaceChildren();
  var past=w.to<today,now=w===cur;
  if(w.brk){det.appendChild(el('span','k',(w.ic||'🌴')+' '+w.brk));det.appendChild(el('span','t','من '+fmt(w.from)+' إلى '+fmt(w.to)));return}
  det.appendChild(el('span','k','الأسبوع '+AR(w.i+1)+' · '+(now?'هذا الأسبوع':past?'مضى':'قادم')+' · '+fmt(w.from)+' – '+fmt(w.to)));
  if(!g){det.appendChild(el('span','t','اختر صفك من بطاقة «درس هذا الأسبوع» لتظهر دروس كل أسبوع.'));return}
  var ids=(pl&&pl.w[w.i])||[],any=false;
  ids.forEach(function(id){if(typeof PL!=='undefined'&&PL[id]){any=true;var a=el('a',0,(PL[id].L.project?'مشروع: ':'')+PL[id].L.title);a.href='#l/'+id;det.appendChild(a)}});
  var lab={r:'مراجعة',self:'اختبر نفسك',all:'مراجعة عامة',ex:'اختبارات شفهية وعملية ونهائية'};
  var tags=ids.filter(function(x){return lab[x]}).map(function(x){return lab[x]});
  if(tags.length)det.appendChild(el('span','t','📝 '+tags.join(' · ')));
  if(!any&&!tags.length)det.appendChild(el('span','t','لم يُحدَّد درس لهذا الأسبوع.'));
 }
 var curBtn=null;
 items.forEach(function(w,ix){
  var b=el('button','jr-n');b.type='button';var c=el('span','jr-c');
  var isCur=w===cur,past=w.to<today;
  if(w.brk){b.classList.add('brk');c.textContent=w.ic||'🌴';b.appendChild(c);b.appendChild(el('small',0,w.brk.length>12?'إجازة':w.brk))}
  else{if(past){b.classList.add('done');c.textContent='✓'}else c.textContent=AR(w.i+1);
   b.appendChild(c);b.appendChild(el('small',0,'أسبوع '+AR(w.i+1)))}
  if(isCur){b.classList.add('cur');var hr=el('span','jr-here',inBrk?'نحن هنا':'أنت هنا');b.appendChild(hr);curBtn=b}
  b.onclick=function(){show(w,b)};rd.appendChild(b);
 });
 var fin=el('div','jr-n');fin.style.cursor='default';var fc=el('span','jr-c','🏁');fc.style.border='3px solid var(--sun)';fin.appendChild(fc);fin.appendChild(el('small',0,'النهاية'));rd.appendChild(fin);
 sc.appendChild(rd);box.appendChild(sc);box.appendChild(det);
 setTimeout(function(){if(curBtn){show(cur,curBtn);try{sc.scrollLeft=0;var r=curBtn.getBoundingClientRect(),s=sc.getBoundingClientRect();sc.scrollLeft+=r.left-s.left-(s.width/2-r.width/2)}catch(e){}}},0);
 return box;
}
var busy=false;
function ensure(){
 if(busy)return;var row=document.querySelector('.sm-row');var old=document.querySelector('.jr');if(!row||(old&&row.nextElementSibling===old))return;if(old)old.remove();
 busy=true;try{var b=build();if(b)row.after(b)}catch(e){}busy=false;
}
var app=document.getElementById('app');if(!app)return;
new MutationObserver(ensure).observe(app,{childList:true,subtree:true});ensure();
})();
