(function(){
if(!/[?&]s=1\b/.test(location.search))return;
var st=document.createElement('style');
st.textContent='#t,[class^="rqw"],[class*=" rqw"],.teach-only,.tnote,.tpanel{display:none!important}body.teach .tnote{display:none!important}';
document.head.appendChild(st);
document.title=document.title.replace('عرض المعلم','شرح الدرس');
var top=document.querySelector('.top>span');
if(top)top.textContent=top.textContent.replace('عرض المعلم','شرح الدرس والتدريب');
var a=document.querySelector('.top a[href="/"]');
if(a){a.textContent='✕ عودة للمشروع';a.href='#';a.onclick=function(e){e.preventDefault();if(history.length>1&&document.referrer)history.back();else location.href='/projects/'}}
var n=document.createElement('div');
n.style.cssText='background:#fff4d6;color:#8a5a00;border-bottom:2px solid #f5b400;padding:8px 12px;font:700 14px Tajawal,system-ui,sans-serif;text-align:center';
n.textContent='⚠️ هذا الشرح للتعلّم فقط ولا يصل منه شيء للمعلم. أرسل مشروعك من صفحة المشروع.';
var bar=document.querySelector('.top');if(bar)bar.after(n);
})();
