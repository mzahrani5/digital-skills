/* رسم الشهادات: مشترك بين لوحة المعلم وصفحة الطالب */
let __cf=null;
async function certFonts(){if(__cf)return __cf;__cf=(async()=>{try{const a=new FontFace('HNc','url(/fonts/hn-reg.ttf)',{weight:'400'}),b=new FontFace('HNc','url(/fonts/hn-bold.ttf)',{weight:'700'});await Promise.all([a.load(),b.load()]);document.fonts.add(a);document.fonts.add(b)}catch(e){}})();return __cf}
function cWrap(x,t,w){const out=[];t.split('\n').forEach(p=>{let l='';p.split(/\s+/).forEach(wd=>{const n=l?l+' '+wd:wd;if(l&&x.measureText(n).width>w){out.push(l);l=wd}else l=n});out.push(l)});return out}
function cCorner(x,px,py,sx,sy){x.save();x.translate(px,py);x.scale(sx,sy);x.strokeStyle='#b8892b';x.lineWidth=3;x.beginPath();x.moveTo(2,2);x.lineTo(70,2);x.moveTo(2,2);x.lineTo(2,70);x.stroke();x.strokeStyle='#12304d';x.lineWidth=2.5;x.beginPath();x.moveTo(14,30);x.lineTo(14,14);x.lineTo(30,14);x.stroke();x.fillStyle='#b8892b';x.beginPath();x.arc(46,46,6,0,7);x.fill();x.restore()}
function drawParent(o){
  const S=2,W=1123,H=794,cv=document.createElement('canvas');cv.width=W*S;cv.height=H*S;const x=cv.getContext('2d');x.scale(S,S);
  x.direction='rtl';x.textAlign='center';x.textBaseline='alphabetic';
  x.fillStyle='#fffdf7';x.fillRect(0,0,W,H);
  x.strokeStyle='#12304d';x.lineWidth=3;x.strokeRect(22,22,W-44,H-44);x.strokeStyle='#b8892b';x.lineWidth=1.5;x.strokeRect(32,32,W-64,H-64);
  cCorner(x,W-30,30,-1,1);cCorner(x,30,30,1,1);cCorner(x,W-30,H-30,-1,-1);cCorner(x,30,H-30,1,-1);
  const cx=W/2;
  x.fillStyle='#5d6f80';x.font='400 19px HNc, sans-serif';x.fillText(o.school+' · المهارات الرقمية',cx,92);
  x.fillStyle='#12304d';x.font='700 60px HNc, sans-serif';x.fillText('شهادة شكر وتقدير',cx,172);
  x.strokeStyle='#b8892b';x.lineWidth=1.5;x.beginPath();x.moveTo(cx-130,200);x.lineTo(cx-25,200);x.moveTo(cx+25,200);x.lineTo(cx+130,200);x.stroke();
  x.fillStyle='#b8892b';x.beginPath();x.moveTo(cx,193);x.lineTo(cx+7,200);x.lineTo(cx,207);x.lineTo(cx-7,200);x.fill();
  x.fillStyle='#5d6f80';x.font='400 22px HNc, sans-serif';x.fillText('يسرّ معلم المهارات الرقمية أن يتقدّم بوافر الشكر والتقدير إلى',cx,252);
  x.fillStyle='#b8892b';x.font='700 40px HNc, sans-serif';x.fillText('ولي أمر الطالب / '+o.name,cx,316);
  x.fillStyle='#12304d';x.font='400 23px HNc, sans-serif';
  const L=cWrap(x,o.text.replace(/\{name\}/g,o.name).replace(/\{class\}/g,o.cls).replace(/\{term\}/g,o.term),800);
  const lh=L.length>6?40:47;L.forEach((l,i)=>x.fillText(l,cx,382+i*lh));
  x.fillStyle='#e0a526';x.font='400 26px HNc, sans-serif';x.fillText('★  ★  ★  ★  ★',cx,382+L.length*lh+14);
  const by=H-100;
  x.textAlign='right';x.fillStyle='#12304d';x.font='700 21px HNc, sans-serif';x.fillText('معلم المادة',W-170,by);x.fillStyle='#5d6f80';x.font='400 17px HNc, sans-serif';x.fillText(o.teacher,W-170,by+30);
  x.textAlign='left';x.fillStyle='#12304d';x.font='700 21px HNc, sans-serif';x.fillText('التاريخ',170,by);x.fillStyle='#5d6f80';x.font='400 17px HNc, sans-serif';x.fillText(o.date,170,by+30);
  x.textAlign='center';x.save();x.translate(cx,by-6);x.rotate(-.14);x.fillStyle='#fff9e8';x.beginPath();x.arc(0,0,54,0,7);x.fill();x.strokeStyle='#b8892b';x.lineWidth=3;x.beginPath();x.arc(0,0,54,0,7);x.stroke();x.lineWidth=1;x.beginPath();x.arc(0,0,48,0,7);x.stroke();
  x.fillStyle='#b8892b';x.font='400 14px HNc, sans-serif';const sl=cWrap(x,o.school.replace(/^مدرسة\s*/,'').replace(/\s*(الابتدائية|المتوسطة|الثانوية)\s*$/,''),84);x.fillText('مدرسة',0,-12);sl.slice(0,2).forEach((l,i)=>x.fillText(l,0,6+i*17));x.restore();
  return cv}
function drawGeneral(o){
  const S=1,W=1080,cv=document.createElement('canvas');cv.width=W;cv.height=W;const x=cv.getContext('2d');
  x.direction='rtl';x.textAlign='center';x.textBaseline='alphabetic';
  const g=x.createLinearGradient(0,0,W,W);g.addColorStop(0,'#12304d');g.addColorStop(.6,'#1a4a6e');g.addColorStop(1,'#17806f');x.fillStyle=g;x.fillRect(0,0,W,W);
  x.strokeStyle='#f6c445';x.lineWidth=3;x.beginPath();x.roundRect(36,36,W-72,W-72,40);x.stroke();
  const cl=['#f6c445','#e8692f','#3fc2ab','#ff7a9a','#8ab4ff'];let n=0;
  for(let i=0;i<500&&n<34;i++){const a=(i*137)%1040,b=(i*89)%1040;if(a>150&&a<890&&b>150&&b<930)continue;if(a<60||b<60||a>1000||b>1000)continue;x.save();x.translate(a,b);x.rotate(i*.65);x.globalAlpha=.8;x.fillStyle=cl[n%5];x.fillRect(-8,-8,16,16);x.restore();n++}
  const cx=W/2;x.font='96px HNc, "Noto Color Emoji", sans-serif';x.fillStyle='#fff';x.fillText('🎉',cx,250);
  x.fillStyle='#f6c445';x.font='400 40px HNc, sans-serif';x.fillText('بكل فخر نهنّئ',cx,380);
  x.fillStyle='#fff';x.font='700 76px HNc, sans-serif';x.fillText(o.l1,cx,500);x.fillText(o.l2,cx,596);
  x.fillStyle='#d6e6f3';x.font='400 38px HNc, sans-serif';x.fillText('أنجزتم مشاريعكم، وتعلّمتم مهارات جديدة،',cx,690);x.fillText('وكنتم عند حسن الظن. شكرًا لكل بطل ووليّ أمر داعم 💙',cx,748);
  [['⭐ اجتهاد',-260],['💻 إبداع',0],['🤝 تعاون',260]].forEach(([t,dx])=>{x.fillStyle='rgba(255,255,255,.12)';x.strokeStyle='rgba(255,255,255,.3)';x.lineWidth=2;x.beginPath();x.roundRect(cx+dx-110,790,220,64,32);x.fill();x.stroke();x.fillStyle='#fff';x.font='400 30px HNc, "Noto Color Emoji", sans-serif';x.fillText(t,cx+dx,834)});
  x.fillStyle='#b8d2e6';x.font='400 27px HNc, sans-serif';x.fillText('معلمكم: '+o.teacher+' · المهارات الرقمية',cx,960);
  return cv}
