/* ماسح ضوئي داخل المتصفح: يكتشف حواف الورقة، ويعدّل الميلان، ويزيل الظلال، ويوضّح النص. لا تُرسل الصور إلى أي خدمة خارجية */
window.IdaraScan=(()=>{
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(h));return c};
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y),clamp=(v,a,b)=>v<a?a:v>b?b:v;

async function open(file){let b;try{b=await createImageBitmap(file,{imageOrientation:'from-image'})}catch{b=await new Promise((r,j)=>{const m=new Image;m.onload=()=>r(m);m.onerror=()=>j(new Error('تعذّر فتح الصورة. التقطها من جديد أو احفظها بصيغة JPG.'));m.src=URL.createObjectURL(file)})}
 const w=b.width,h=b.height,k=Math.min(1,3000/Math.max(w,h)),c=cv(w*k,h*k);c.getContext('2d',{willReadFrequently:true}).drawImage(b,0,0,c.width,c.height);b.close?.();return c}
function rotate(c){const o=cv(c.height,c.width),x=o.getContext('2d',{willReadFrequently:true});x.translate(o.width,0);x.rotate(Math.PI/2);x.drawImage(c,0,0);return o}
const full=()=>[{x:0,y:0},{x:1,y:0},{x:1,y:1},{x:0,y:1}];

/* حواف الورقة: نبحث عن أطول أربعة خطوط متقابلة، ولا نعتمد على السطوع حتى لا يخدعنا الظل. تعيد null إن لم تكن واثقة */
function detect(c){const k=320/Math.max(c.width,c.height),w=Math.round(c.width*k),h=Math.round(c.height*k),n=w*h;let t0=c;while(t0.width>w*2){const t=cv(t0.width/2,t0.height/2);t.getContext('2d').drawImage(t0,0,0,t.width,t.height);t0=t}
 const s=cv(w,h),x=s.getContext('2d',{willReadFrequently:true});x.drawImage(t0,0,0,w,h);const d=x.getImageData(0,0,w,h).data,ch=[0,1,2].map(q=>{let a=new Float32Array(n);for(let i=0;i<n;i++)a[i]=Math.log(d[i*4+q]+12)*60;const b=new Float32Array(n);for(let y=0;y<h;y++)for(let X=0;X<w;X++){let t=0,m=0;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++){const I=X+u,J=y+v;if(I<0||J<0||I>=w||J>=h)continue;const z=(u?1:2)*(v?1:2);t+=a[J*w+I]*z;m+=z}b[y*w+X]=t/m}return b});
 const mg=new Float32Array(n),an=new Float32Array(n);for(let y=1;y<h-1;y++)for(let X=1;X<w-1;X++){const i=y*w+X;for(const a of ch){const gx=(a[i+1]-a[i-1])*2+a[i+1-w]-a[i-1-w]+a[i+1+w]-a[i-1+w],gy=(a[i+w]-a[i-w])*2+a[i+w-1]-a[i-w-1]+a[i+w+1]-a[i-w+1],m=Math.hypot(gx,gy);if(m>mg[i]){mg[i]=m;an[i]=Math.atan2(gy,gx)}}}
 const sr=Float32Array.from(mg).sort(),th=clamp(sr[Math.floor(n*.86)],7,60),cap=th*3,D=Math.ceil(Math.hypot(w,h)),A=180,H=new Float32Array(A*(2*D+1)),co=[],si=[];for(let t=0;t<A;t++){co[t]=Math.cos(t*Math.PI/A);si[t]=Math.sin(t*Math.PI/A)}
 for(let y=1;y<h-1;y++)for(let X=1;X<w-1;X++){const i=y*w+X;if(mg[i]<th)continue;const t=Math.round(an[i]*A/Math.PI),v=Math.min(mg[i],cap)/cap;for(let u=t-5;u<=t+5;u++){const q=((u%A)+A)%A;H[q*(2*D+1)+Math.round(X*co[q]+y*si[q])+D]+=v}}
 /* قمم: خطوط قائمة (زاوية العمود قرب 0) وخطوط أفقية (قرب 90) */
 const peaks=ok=>{const L=[];for(let t=0;t<A;t++)if(ok(t))for(let r=1;r<2*D;r++){const o=t*(2*D+1)+r,v=H[o]+(H[o-1]+H[o+1])*.5;if(v>8)L.push([v,t,r-D])}L.sort((a,b)=>b[0]-a[0]);const o=[];for(const l of L){if(o.length>=16)break;if(!o.some(p=>{let dt=Math.abs(p[1]-l[1]),r=l[2];if(dt>90){dt=180-dt;r=-r}return dt<7&&Math.abs(p[2]-r)<7}))o.push(l)}return o.map(l=>({t:l[1],a:co[l[1]],b:si[l[1]],r:l[2]}))};
 const V=peaks(t=>t<=35||t>=145),Z=peaks(t=>t>=55&&t<=125);V.push({a:1,b:0,r:1,e:1},{a:1,b:0,r:w-2,e:1});Z.push({a:0,b:1,r:1,e:1},{a:0,b:1,r:h-2,e:1});
 const X2=(p,q)=>{const z=p.a*q.b-q.a*p.b;return Math.abs(z)<1e-6?null:{x:(p.r*q.b-q.r*p.b)/z,y:(p.a*q.r-q.a*p.r)/z}};
 const sup=(l,p,q)=>{if(l.e)return .42;const N=36;let g=0;for(let i=0;i<N;i++){const f=(i+.5)/N,X=p.x+(q.x-p.x)*f,y=p.y+(q.y-p.y)*f;for(const o of [0,-1,1,-2,2]){const I=Math.round(X+l.a*o),J=Math.round(y+l.b*o);if(I<1||J<1||I>w-2||J>h-2)continue;const e=J*w+I;if(mg[e]>=th&&Math.abs(Math.cos(an[e])*l.a+Math.sin(an[e])*l.b)>.94){g++;break}}}return g/N};
 const atX=(l,y)=>(l.r-l.b*y)/l.a,atY=(l,X)=>(l.r-l.a*X)/l.b;let best=null,bs=0;V.sort((a,b)=>atX(a,h/2)-atX(b,h/2));Z.sort((a,b)=>atY(a,w/2)-atY(b,w/2));
 for(let i=0;i<V.length;i++)for(let j=i+1;j<V.length;j++){if(atX(V[j],h/2)-atX(V[i],h/2)<w*.35)continue;for(let a=0;a<Z.length;a++)for(let b=a+1;b<Z.length;b++){if(atY(Z[b],w/2)-atY(Z[a],w/2)<h*.25)continue;const L=V[i],R=V[j],T=Z[a],B=Z[b];if((L.e?1:0)+(R.e?1:0)+(T.e?1:0)+(B.e?1:0)>2)continue;const q=[X2(L,T),X2(R,T),X2(R,B),X2(L,B)];if(q.some(p=>!p||p.x<-4||p.y<-4||p.x>w+3||p.y>h+3))continue;
   let ar=0;for(let z=0;z<4;z++)ar+=q[z].x*q[(z+1)%4].y-q[(z+1)%4].x*q[z].y;ar=ar/2/n;if(ar<.2)continue;const v=[sup(T,q[0],q[1]),sup(R,q[1],q[2]),sup(B,q[2],q[3]),sup(L,q[3],q[0])],mn=Math.min(...v);if(mn<.38)continue;const sc=(v[0]+v[1]+v[2]+v[3])/4+mn*.5+ar*.55;if(sc>bs){bs=sc;best=q}}}
 if(!best||bs<1.05)return null;const cx=best.reduce((a,b)=>a+b.x,0)/4,cy=best.reduce((a,b)=>a+b.y,0)/4;/* شعرة إلى الداخل حتى لا تظهر الطاولة */
 return best.map(z=>({x:clamp((z.x+.5+(cx-z.x)*.009)/w,0,1),y:clamp((z.y+.5+(cy-z.y)*.009)/h,0,1)}))}

/* تعديل المنظور: من رباعي الزوايا إلى صفحة مستقيمة */
function warp(c,q){const P=q.map(p=>({x:p.x*c.width,y:p.y*c.height})),wd=(dist(P[0],P[1])+dist(P[3],P[2]))/2,ht=(dist(P[0],P[3])+dist(P[1],P[2]))/2;let r=ht/wd;for(const a of [Math.SQRT2,1/Math.SQRT2])if(Math.abs(r/a-1)<.1)r=a;
 const long=clamp(Math.max(wd,ht)*1.1,1300,2339),W=Math.round(r>=1?long/r:long),H=Math.round(r>=1?long:long*r),[a,b,d,e]=P;/* a أعلى يسار، b أعلى يمين، d أسفل يمين، e أسفل يسار */
 const sx=a.x-b.x+d.x-e.x,sy=a.y-b.y+d.y-e.y,x1=b.x-d.x,x2=e.x-d.x,y1=b.y-d.y,y2=e.y-d.y,D=x1*y2-x2*y1,g=(sx*y2-x2*sy)/D,h=(x1*sy-sx*y1)/D,A=b.x-a.x+g*b.x,B=e.x-a.x+h*e.x,E=b.y-a.y+g*b.y,F=e.y-a.y+h*e.y;
 const src=c.getContext('2d',{willReadFrequently:true}).getImageData(0,0,c.width,c.height),S=src.data,sw=c.width,sh=c.height,o=cv(W,H),ox=o.getContext('2d',{willReadFrequently:true}),im=ox.createImageData(W,H),O=im.data;
 for(let y=0,i=0;y<H;y++){const v=(y+.5)/H;for(let x=0;x<W;x++,i+=4){const u=(x+.5)/W,w=g*u+h*v+1,X=clamp((A*u+B*v+a.x)/w-.5,0,sw-1.001),Y=clamp((E*u+F*v+a.y)/w-.5,0,sh-1.001),xi=X|0,yi=Y|0,fx=X-xi,fy=Y-yi,p=(yi*sw+xi)*4,p1=p+sw*4,k0=(1-fx)*(1-fy),k1=fx*(1-fy),k2=(1-fx)*fy,k3=fx*fy;O[i]=S[p]*k0+S[p+4]*k1+S[p1]*k2+S[p1+4]*k3;O[i+1]=S[p+1]*k0+S[p+5]*k1+S[p1+1]*k2+S[p1+5]*k3;O[i+2]=S[p+2]*k0+S[p+6]*k1+S[p1+2]*k2+S[p1+6]*k3;O[i+3]=255}}
 ox.putImageData(im,0,0);return o}

/* إزالة الظلال وتبييض الورق وتوضيح الحبر. mode: color أو gray أو orig */
function enhance(c,mode){if(mode==='orig')return c;const W=c.width,H=c.height,o=cv(W,H),x=o.getContext('2d',{willReadFrequently:true});x.drawImage(c,0,0);const im=x.getImageData(0,0,W,H),d=im.data,s=Math.max(24,Math.round(W/36)),gw=Math.ceil(W/s),gh=Math.ceil(H/s),bg=[0,1,2].map(()=>new Float32Array(gw*gh)),lum=new Float32Array(gw*gh);
 for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const h=[new Uint16Array(64),new Uint16Array(64),new Uint16Array(64)];let n=0;for(let y=j*s;y<Math.min(H,(j+1)*s);y+=2)for(let X=i*s;X<Math.min(W,(i+1)*s);X+=2){const p=(y*W+X)*4;h[0][d[p]>>2]++;h[1][d[p+1]>>2]++;h[2][d[p+2]>>2]++;n++}for(let k=0;k<3;k++){let a=0,v=63;for(;v>0;v--){a+=h[k][v];if(a>n*.18)break}bg[k][j*gw+i]=v*4+2}lum[j*gw+i]=bg[0][j*gw+i]*.3+bg[1][j*gw+i]*.59+bg[2][j*gw+i]*.11}
 /* الخلايا الداكنة (ترويسة ملوّنة أو صورة) تأخذ خلفية جاراتها الفاتحة، حتى لا تُبيَّض */
 const sr=[...lum].sort((a,b)=>a-b),med=sr[Math.floor(sr.length*.7)],bad=new Uint8Array(gw*gh);for(let t=0;t<bad.length;t++){const i=t%gw,j=t/gw|0;let near=0;for(let b=-3;b<=3;b++)for(let a=-3;a<=3;a++){const I=i+a,J=j+b;if(I>=0&&J>=0&&I<gw&&J<gh)near=Math.max(near,lum[J*gw+I])}const mx=Math.max(bg[0][t],bg[1][t],bg[2][t]),mn=Math.min(bg[0][t],bg[1][t],bg[2][t]);bad[t]=lum[t]<near*.72||lum[t]<med*.42||(mx-mn)>mx*.42?1:0}
 for(let it=0,left=1;it<gw+gh&&left;it++){left=0;const nb=bad.slice();for(let t=0;t<bad.length;t++)if(bad[t]){const i=t%gw,j=t/gw|0;let n=0,a=[0,0,0];for(const [u,v] of [[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[1,1],[1,-1],[-1,1]]){const I=i+u,J=j+v;if(I<0||J<0||I>=gw||J>=gh||bad[J*gw+I])continue;n++;for(let k=0;k<3;k++)a[k]+=bg[k][J*gw+I]}if(n){for(let k=0;k<3;k++)bg[k][t]=a[k]/n;nb[t]=0}else left=1}bad.set(nb)}
 for(let k=0;k<3;k++)for(let it=0;it<2;it++){const a=bg[k],q=new Float32Array(a.length);for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){let t=0,n=0;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++){const I=i+u,J=j+v;if(I<0||J<0||I>=gw||J>=gh)continue;t+=a[J*gw+I];n++}q[j*gw+i]=t/n}bg[k]=q}
 const gray=mode==='gray',lo=gray?70:38,hi=gray?218:226,LUT=new Uint8ClampedArray(512);for(let i=0;i<512;i++){const t=clamp((i-lo)/(hi-lo),0,1);LUT[i]=255*(gray?t*t*(3-2*t)*.55+t*.45:t)}
 for(let y=0,p=0;y<H;y++){const gy=clamp(y/s-.5,0,gh-1),j=Math.min(gh-2,gy|0),fy=gh>1?gy-j:0,J=Math.max(0,j)*gw,J1=Math.min(gh-1,j+1)*gw;for(let X=0;X<W;X++,p+=4){const gx=clamp(X/s-.5,0,gw-1),i=Math.max(0,Math.min(gw-2,gx|0)),fx=gx-i,r=[0,0,0];for(let k=0;k<3;k++){const a=bg[k],b=(a[J+i]*(1-fx)+a[J+i+1]*fx)*(1-fy)+(a[J1+i]*(1-fx)+a[J1+i+1]*fx)*fy;r[k]=Math.min(511,d[p+k]*Math.min(3.2,242/Math.max(30,b)))|0}
   if(gray){const v=LUT[(r[0]*.3+r[1]*.59+r[2]*.11)|0];d[p]=d[p+1]=d[p+2]=v}else{d[p]=LUT[r[0]];d[p+1]=LUT[r[1]];d[p+2]=LUT[r[2]]}}}
 /* شحذ خفيف للحروف */
 const Y=new Float32Array(W*H);for(let i=0,p=0;i<Y.length;i++,p+=4)Y[i]=d[p]*.3+d[p+1]*.59+d[p+2]*.11;for(let y=1;y<H-1;y++)for(let X=1;X<W-1;X++){const i=y*W+X,e=(Y[i]-(Y[i-1]+Y[i+1]+Y[i-W]+Y[i+W])/4)*.9;if(e>3||e<-3){const p=i*4;d[p]+=e;d[p+1]+=e;d[p+2]+=e}}
 x.putImageData(im,0,0);return o}

/* وضوح الصورة: قوة حواف الحروف. القيمة المنخفضة تعني اهتزازًا أو عدم تركيز */
function sharpness(c){const k=1000/c.width,w=1000,h=Math.round(c.height*k),s=cv(w,h),x=s.getContext('2d',{willReadFrequently:true});x.imageSmoothingQuality='high';x.drawImage(c,0,0,w,h);const d=x.getImageData(0,0,w,h).data,g=new Float32Array(w*h);for(let i=0;i<g.length;i++)g[i]=d[i*4]*.3+d[i*4+1]*.59+d[i*4+2]*.11;
 const v=[];let mx=0;for(let y=2;y<h-2;y+=1)for(let X=2;X<w-2;X+=1){const i=y*w+X,a=Math.abs(g[i+1]-g[i-1]),b=Math.abs(g[i+2]-g[i-2]);if(b>28)v.push(a/b);if(X>14&&X<w-14&&Math.abs(g[i+13]-g[i])>28)mx++}if(v.length<400)return mx>4000?.3:1;v.sort((a,b)=>a-b);return v[Math.floor(v.length*.85)]}

async function toPdf(pages,PDFLib,name){const o=await PDFLib.PDFDocument.create();for(const c of pages){const b=await new Promise(r=>c.toBlob(r,'image/jpeg',.82)),m=await o.embedJpg(await b.arrayBuffer()),land=c.width>c.height,r=c.height/c.width,a4=Math.abs(r-Math.SQRT2)<.03||Math.abs(r-1/Math.SQRT2)<.03,PW=land?842:595,PH=a4?(land?595:842):PW*r,p=o.addPage([PW,PH]);p.drawImage(m,{x:0,y:0,width:PW,height:PH})}return new File([await o.save()],name,{type:'application/pdf'})}

/* الواجهة: تعيد ملف PDF واحدًا بكل الصفحات، أو null عند الإلغاء */
function run(files,{icon,PDFLib,toast=()=>{},name='تعميم ممسوح ضوئيًا.pdf'}){return new Promise(done=>{const el=document.createElement('dialog');el.className='scn';document.body.append(el);const P=[];let k=0,edit=false,busy=0,res=null;
 const wait=()=>new Promise(r=>requestAnimationFrame(()=>setTimeout(r,20)));
 const make=async p=>{p.flat=warp(p.src,p.q);p.sh=sharpness(p.flat);p.out=enhance(p.flat,p.mode)};
 const add=async l=>{for(const f of l){busy=1;draw(`جارٍ مسح الصفحة ${P.length+1}…`);await wait();try{const src=await open(f),q=detect(src),p={src,q:q||full(),auto:!!q,mode:'color'};await make(p);P.push(p);k=P.length-1}catch(e){toast(e.message)}busy=0}draw()};
 const thumb=p=>{if(!p.th||p.thOf!==p.out){const c=cv(90,90*p.out.height/p.out.width);c.getContext('2d').drawImage(p.out,0,0,c.width,c.height);p.th=c.toDataURL('image/jpeg',.7);p.thOf=p.out}return p.th};
 const btn=(a,t,i='',c='')=>`<button type="button" class="b ${c}" data-s="${a}">${i?icon(i):''}${t}</button>`;
 function draw(msg){const p=P[k];el.innerHTML=`<div class="sct"><b>${edit?'اضبط حواف الورقة':`مسح التعميم${P.length?`: صفحة ${k+1} من ${P.length}`:''}`}</b>${edit?'':btn('x','إلغاء','','t')}</div><div class="scb">${msg?`<p class="scm">${msg}</p>`:!p?'<p class="scm">صوّر التعميم أو اختر صورته.</p>':'<div class="scp"></div>'}</div>
  ${msg||!p?`<div class="scf">${msg?'':btn('add','تصوير صفحة','cam','p')}</div>`:edit?`<div class="scf"><p>اسحب الدوائر الأربع إلى زوايا الورقة.</p><div class="row">${btn('ok','تم','ok','ok')}${btn('auto','تلقائي')}${btn('full','الصورة كاملة')}</div></div>`
  :`<div class="scf">${p.sh<.6?'<p class="scw"><b>النص غير واضح في هذه الصفحة.</b> ثبّت الجوال وصوّرها من جديد في إضاءة جيدة.</p>':!p.auto&&!p.fixed?'<p class="scw">لم أجد حواف الورقة. اضغط «ضبط الحواف» إن ظهر شيء خارجها.</p>':''}
   <div class="seg">${[['color','ملوّن'],['gray','أبيض وأسود'],['orig','الأصل']].map(([m,t])=>`<button type="button" data-m2="${m}" aria-pressed="${p.mode===m}">${t}</button>`).join('')}</div>
   <div class="scl">${P.map((z,n)=>`<button type="button" data-p="${n}" aria-label="صفحة ${n+1}" aria-pressed="${n===k}"><img alt="" src="${thumb(z)}"><i>${n+1}</i></button>`).join('')}<button type="button" class="ad" data-s="add">${icon('plus')}صفحة أخرى</button></div>
   <div class="row">${btn('edit','ضبط الحواف')}${btn('rot','تدوير')}${btn('re','إعادة')}${btn('del','حذف')}${P.length>1&&k?btn('up','تقديم'):''}</div>${btn('done',P.length>1?`اعتماد ${P.length} صفحات في ملف واحد`:'اعتماد المسح','ok','ok go')}</div>`}`;
  const box=el.querySelector('.scp');if(!box||!p)return;if(!edit){box.append(p.out);return}
  const w=document.createElement('div');w.className='sce';const c=cv(p.src.width,p.src.height),r=Math.min(1,1100/Math.max(c.width,c.height)),v=cv(c.width*r,c.height*r);v.getContext('2d').drawImage(p.src,0,0,v.width,v.height);w.append(v);w.insertAdjacentHTML('beforeend','<svg viewBox="0 0 100 100" preserveAspectRatio="none"><path/></svg>'+p.q.map((_,n)=>`<i data-h="${n}"></i>`).join(''));box.append(w);
  const av=box.getBoundingClientRect(),z=Math.min((av.width-44)/v.width,(av.height-44)/v.height);w.style.width=v.width*z+'px';w.style.height=v.height*z+'px';
  const pos=()=>{w.querySelectorAll('i').forEach((h,n)=>{h.style.left=p.q[n].x*100+'%';h.style.top=p.q[n].y*100+'%'});w.querySelector('path').setAttribute('d','M'+p.q.map(t=>`${t.x*100} ${t.y*100}`).join('L')+'Z')};pos();
  w.querySelectorAll('i').forEach(h=>{h.onpointerdown=e=>{e.preventDefault();h.setPointerCapture(e.pointerId);const n=+h.dataset.h,R=w.getBoundingClientRect(),ox=e.clientX-R.left-p.q[n].x*R.width,oy=e.clientY-R.top-p.q[n].y*R.height;h.onpointermove=m=>{p.q[n]={x:clamp((m.clientX-R.left-ox)/R.width,0,1),y:clamp((m.clientY-R.top-oy)/R.height,0,1)};pos()};h.onpointerup=h.onpointercancel=()=>{h.onpointermove=null}}})}
 const pick=cb=>{const f=document.createElement('input');f.type='file';f.accept='image/jpeg,image/png';f.multiple=cb==='add';f.onchange=async()=>{const l=[...f.files];if(!l.length)return;if(cb==='add')add(l);else{const at=k,n=P.length;await add(l);if(P.length>n){const x=P.pop();P[at]=x;k=at;draw()}}};f.click()};
 const redo=async(p,t)=>{busy=1;draw(t);await wait();try{await make(p)}catch(e){toast(e.message)}busy=0;draw()};
 el.onclick=async e=>{if(busy)return;const s=e.target.closest('[data-s]')?.dataset.s,m=e.target.closest('[data-m2]')?.dataset.m2,g=e.target.closest('[data-p]'),p=P[k];if(g){k=+g.dataset.p;return draw()}if(m&&m!==p.mode){p.mode=m;busy=1;await wait();p.out=enhance(p.flat,m);busy=0;return draw()}
  if(s==='x')return el.close();if(s==='add')return pick('add');if(s==='re')return pick('re');if(s==='edit'){p.old=p.q.map(z=>({...z}));edit=true;return draw()}if(s==='auto'){p.q=detect(p.src)||full();return draw()}if(s==='full'){p.q=full();return draw()}
  if(s==='ok'){const [a,b,c,d]=p.q,cr=(o,u,v)=>(u.x-o.x)*(v.y-o.y)-(u.y-o.y)*(v.x-o.x);if(!(cr(a,b,c)>.02&&cr(b,c,d)>.02&&cr(c,d,a)>.02&&cr(d,a,b)>.02))return toast('الزوايا متقاطعة. أعد كل دائرة إلى زاويتها.');edit=false;p.fixed=1;return redo(p,'جارٍ التعديل…')}
  if(s==='rot'){p.src=rotate(p.src);p.q=[p.q[3],p.q[0],p.q[1],p.q[2]].map(z=>({x:1-z.y,y:z.x}));return redo(p,'جارٍ التدوير…')}if(s==='del'){P.splice(k,1);k=Math.max(0,Math.min(k,P.length-1));return draw()}if(s==='up'){[P[k-1],P[k]]=[P[k],P[k-1]];k--;return draw()}
  if(s==='done'){busy=1;draw('جارٍ تجهيز الملف…');await wait();try{res=await toPdf(P.map(z=>z.out),PDFLib,name);res.pages=P.length;res.cover=P[0]&&thumb(P[0]);el.close()}catch(x){toast('تعذّر تجهيز الملف: '+x.message);busy=0;draw()}}};
 el.addEventListener('cancel',e=>{if(busy)e.preventDefault()});el.addEventListener('close',e=>{e.stopPropagation();P.length=0;el.remove();done(res)});el.showModal();draw();if(files?.length)add(files)})}
return {run,open,detect,warp,enhance,sharpness,toPdf}})();
