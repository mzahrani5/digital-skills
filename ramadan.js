/* حلّة رمضان 1448: تعمل بين التاريخين فقط ثم يعود الموقع كما كان تلقائيًا. للمعاينة: ?ramadan=1 ، وللإيقاف: ?ramadan=0 */
(function(){
  var START=Date.parse("2027-02-07T17:00:00+03:00"),END=Date.parse("2027-03-10T00:00:00+03:00"),q=/[?&]ramadan=(\d)/.exec(location.search),on;
  try{if(q){sessionStorage.setItem("mz:rmd",q[1])}var f=sessionStorage.getItem("mz:rmd");on=f==="1"?true:f==="0"?false:(Date.now()>=START&&Date.now()<END)}catch(e){on=Date.now()>=START&&Date.now()<END}
  if(!on)return;
  var de=document.documentElement;de.classList.add("mz-rmd");
  var L='<svg viewBox="0 0 60 150" width="54" height="135" aria-hidden="true"><defs><linearGradient id="lg1" x1="0" x2="1"><stop offset="0" stop-color="#f6d77a"/><stop offset=".5" stop-color="#e0a93a"/><stop offset="1" stop-color="#b9801f"/></linearGradient><radialGradient id="lg2" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#fff6c9"/><stop offset=".6" stop-color="#ffd966" stop-opacity=".85"/><stop offset="1" stop-color="#ffb02e" stop-opacity="0"/></radialGradient></defs><line x1="30" y1="0" x2="30" y2="30" stroke="#d9a334" stroke-width="2"/><circle cx="30" cy="32" r="4" fill="url(#lg1)"/><path d="M18 40h24l4 8H14z" fill="url(#lg1)"/><path d="M14 48h32c3 18 2 42-8 58H22C12 90 11 66 14 48z" fill="#241a5a" fill-opacity=".92" stroke="url(#lg1)" stroke-width="2.5"/><ellipse cx="30" cy="78" rx="11" ry="20" fill="url(#lg2)"/><path d="M30 60v36M20 70v18M40 70v18" stroke="#e0a93a" stroke-width="1.4" opacity=".7"/><path d="M20 106h20l3 7H17z" fill="url(#lg1)"/><path d="M26 113h8v8h-8z" fill="url(#lg1)"/><circle cx="30" cy="126" r="3.5" fill="#e0a93a"/></svg>';
  var css='html.mz-rmd:not([data-theme=dark]){--band:#1b1650;--accent:#d9a334;--accent-ink:#1a1240;--teal:#0f8a8a;--sun:#f3cf6b;--bg:#eef0fa;--grid:rgba(40,30,110,.05)}'
  +'html.mz-rmd[data-theme=dark]{--band:#0c0a2e;--accent:#f0c35a}'
  +'html.mz-rmd .hx{background:radial-gradient(70% 90% at 90% 0%,rgba(243,207,107,.28) 0%,transparent 60%),radial-gradient(80% 120% at 0% 100%,#3a2f9a 0%,transparent 60%),linear-gradient(135deg,#120d45,#231a6b 55%,#14577a)!important;position:relative;overflow:hidden}'
  +'html.mz-rmd .hx:before{content:"";position:absolute;inset:0;pointer-events:none;background-image:radial-gradient(circle,rgba(255,236,170,.9) 0 1.2px,transparent 1.6px),radial-gradient(circle,rgba(255,255,255,.55) 0 1px,transparent 1.4px);background-size:90px 80px,57px 63px;background-position:10px 14px,38px 40px;opacity:.55}'
  +'html.mz-rmd .hx:after{content:"";position:absolute;left:4%;top:8%;width:120px;height:120px;border-radius:50%;box-shadow:-26px 6px 0 0 #f6d77a;transform:rotate(-18deg);filter:drop-shadow(0 0 14px rgba(246,215,122,.7));pointer-events:none;opacity:.95}'
  +'html.mz-rmd .hx>*{position:relative;z-index:1}'
  +'html.mz-rmd .sitehead{border-bottom:3px solid #d9a334!important;box-shadow:0 4px 18px rgba(27,22,80,.12)}'
  +'#mz-rbar{background:linear-gradient(90deg,#14103f,#2b2080 50%,#14103f);color:#f6d77a;text-align:center;font-weight:700;font-size:15px;padding:8px 56px;min-height:40px;position:relative;overflow:hidden;border-bottom:1px solid #d9a334;letter-spacing:.2px}'
  +'#mz-rbar b{color:#fff}#mz-rbar span.s{opacity:.8;margin:0 8px}'
  +'#mz-rbar .sl{position:absolute;top:-3px;height:50px;width:21px;pointer-events:none;transform-origin:50% 0;animation:mzsw 4.6s ease-in-out infinite}#mz-rbar .sl svg{height:50px;width:21px;display:block}#mz-rbar .sl.a{right:14px}#mz-rbar .sl.b{left:14px;animation-delay:-2.3s}'
  +'@keyframes mzsw{0%,100%{rotate:-4deg}50%{rotate:4deg}}'
  +'@media (prefers-reduced-motion:reduce){#mz-rbar .sl,#mz-rsp .ln{animation:none}}'
  +'@media (max-width:640px){#mz-rbar{font-size:13px;padding:7px 40px}html.mz-rmd .hx:after{width:76px;height:76px;box-shadow:-17px 4px 0 0 #f6d77a;left:3%;top:5%;opacity:.8}}'
  +'#mz-rsp{position:fixed;inset:0;z-index:2147483000;background:radial-gradient(60% 50% at 50% 30%,#3a2f9a 0%,#120d45 70%);display:flex;align-items:center;justify-content:center;flex-direction:column;color:#fff;text-align:center;padding:24px;font-family:inherit;animation:mzfi .5s ease}'
  +'#mz-rsp .st{position:absolute;inset:0;background-image:radial-gradient(circle,rgba(255,236,170,.95) 0 1.4px,transparent 1.8px),radial-gradient(circle,rgba(255,255,255,.6) 0 1px,transparent 1.5px);background-size:100px 90px,63px 71px;background-position:12px 20px,40px 46px;opacity:.6}'
  +'#mz-rsp .cr{width:150px;height:150px;border-radius:50%;box-shadow:-34px 8px 0 0 #f6d77a;transform:rotate(-18deg);filter:drop-shadow(0 0 22px rgba(246,215,122,.8));margin:0 0 36px 34px;position:relative}'
  +'#mz-rsp h1{font-size:44px;margin:0 0 6px;color:#f6d77a;position:relative;line-height:1.3}#mz-rsp p{font-size:20px;margin:0 0 22px;color:#e7e4ff;position:relative}'
  +'#mz-rsp button{position:relative;background:linear-gradient(135deg,#f6d77a,#d9a334);color:#1a1240;border:0;border-radius:99px;padding:13px 34px;font:700 19px inherit;cursor:pointer;box-shadow:0 8px 24px rgba(217,163,52,.45)}'
  +'#mz-rsp .ln{position:absolute;top:-6px;pointer-events:none;animation:mzsw 4s ease-in-out infinite;transform-origin:50% 0}#mz-rsp .ln.a{right:8%}#mz-rsp .ln.b{left:8%;animation-delay:-2s}'
  +'.mz-st{position:absolute;width:var(--s);height:var(--s);background:#ffe9a8;clip-path:polygon(50% 0,61% 39%,100% 50%,61% 61%,50% 100%,39% 61%,0 50%,39% 39%);animation:mztw var(--t) ease-in-out infinite;animation-delay:var(--d);pointer-events:none;opacity:.2}'
  +'@keyframes mztw{0%,100%{opacity:.15;transform:scale(.6)}50%{opacity:1;transform:scale(1.15)}}'
  +'.mz-bp{position:fixed;width:var(--s);height:var(--s);margin:-6px 0 0 -6px;background:#ffd966;clip-path:polygon(50% 0,61% 39%,100% 50%,61% 61%,50% 100%,39% 61%,0 50%,39% 39%);pointer-events:none;z-index:2147483600;animation:mzbp .9s ease-out forwards;filter:drop-shadow(0 0 4px #ffd966)}'
  +'@keyframes mzbp{to{transform:translate(var(--x),var(--y)) scale(.2) rotate(180deg);opacity:0}}'
  +'@media (prefers-reduced-motion:reduce){.mz-st{animation:none;opacity:.7}.mz-bp{display:none}}'
  +'@keyframes mzfi{from{opacity:0}to{opacity:1}}';
  var st=document.createElement("style");st.id="mz-rmd-css";st.textContent=css;(document.head||de).appendChild(st);
  function mount(){
    if(document.getElementById("mz-rbar"))return;
    var bar=document.createElement("div");bar.id="mz-rbar";bar.innerHTML='<i class="sl a">'+L+'</i><i class="sl b">'+L+'</i>🌙 <b>رمضان كريم</b><span class="s">✦</span>تقبّل الله طاعاتكم وكل عام وأنتم بخير';
    var h=document.querySelector("header.sitehead"),root=document.getElementById("app")||document.body;
    if(h&&h.parentNode)h.parentNode.insertBefore(bar,h);else root.insertBefore(bar,root.firstChild);
  }
  function splash(){
    var K="mz:rmd1448";try{if(localStorage.getItem(K)&&!/[?&]ramadan=1/.test(location.search))return;localStorage.setItem(K,"1")}catch(e){}
    var s=document.createElement("div");s.id="mz-rsp";s.innerHTML='<div class="st"></div><div class="ln a">'+L+'</div><div class="ln b">'+L+'</div><div class="cr"></div><h1>رمضان كريم</h1><p>أسعد الله أيامكم بالخير والبركات<br>وكل عام وأنتم بخير</p><button type="button">ابدأ التعلّم 🌙</button>';
    document.body.appendChild(s);function c(){s.style.transition="opacity .5s";s.style.opacity="0";setTimeout(function(){s.remove()},500)}
    s.querySelector("button").onclick=c;setTimeout(c,9000)}

  function stars(host,n){if(!host||host.querySelector(".mz-stl"))return;var w=document.createElement("div");w.className="mz-stl";w.style.cssText="position:absolute;inset:0;pointer-events:none;overflow:hidden;z-index:0";
    for(var i=0;i<n;i++){var s=document.createElement("i");s.className="mz-st";s.style.cssText="left:"+(Math.random()*100)+"%;top:"+(Math.random()*100)+"%;--s:"+(5+Math.random()*9).toFixed(1)+"px;--t:"+(2+Math.random()*3).toFixed(1)+"s;--d:-"+(Math.random()*4).toFixed(1)+"s";w.appendChild(s)}host.insertBefore(w,host.firstChild)}
  function burst(x,y){for(var i=0;i<9;i++){var b=document.createElement("i");b.className="mz-bp";var a=Math.random()*6.283,d=40+Math.random()*60;b.style.cssText="left:"+x+"px;top:"+y+"px;--s:"+(8+Math.random()*8).toFixed(0)+"px;--x:"+(Math.cos(a)*d).toFixed(0)+"px;--y:"+(Math.sin(a)*d).toFixed(0)+"px";document.body.appendChild(b);setTimeout(function(e){return function(){e.remove()}}(b),950)}}
  function fx(){stars(document.querySelector(".hx"),26);stars(document.getElementById("mz-rsp"),34)}
  addEventListener("pointerdown",function(e){if(e.target.closest&&e.target.closest("a,button,input,select,textarea"))return;if(e.target.closest&&(e.target.closest(".hx")||e.target.closest("#mz-rsp")))burst(e.clientX,e.clientY)},{passive:true});
  function go(){mount();splash();fx();new MutationObserver(function(){if(!document.getElementById("mz-rbar"))mount();fx()}).observe(document.body,{childList:true,subtree:true})}
  if(document.body)go();else document.addEventListener("DOMContentLoaded",go);
})();
