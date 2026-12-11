/* رسم الشهادات: مشترك بين لوحة المعلم وصفحة الطالب */
let __cf=null;
async function certFonts(){if(__cf)return __cf;__cf=(async()=>{try{const a=new FontFace('HNc','url(/fonts/hn-reg.ttf)',{weight:'400'}),b=new FontFace('HNc','url(/fonts/hn-bold.ttf)',{weight:'700'});await Promise.all([a.load(),b.load()]);document.fonts.add(a);document.fonts.add(b)}catch(e){}})();return __cf}
function cWrap(x,t,w){const out=[];t.split('\n').forEach(p=>{let l='';p.split(/\s+/).forEach(wd=>{const n=l?l+' '+wd:wd;if(l&&x.measureText(n).width>w){out.push(l);l=wd}else l=n});out.push(l)});return out}
function cCorner(x,px,py,sx,sy){x.save();x.translate(px,py);x.scale(sx,sy);x.strokeStyle='#b8892b';x.lineWidth=3;x.beginPath();x.moveTo(2,2);x.lineTo(70,2);x.moveTo(2,2);x.lineTo(2,70);x.stroke();x.strokeStyle='#12304d';x.lineWidth=2.5;x.beginPath();x.moveTo(14,30);x.lineTo(14,14);x.lineTo(30,14);x.stroke();x.fillStyle='#b8892b';x.beginPath();x.arc(46,46,6,0,7);x.fill();x.restore()}
function cStar(x,cx,cy,r,fill,stroke,lw){x.save();x.translate(cx,cy);for(let k=0;k<2;k++){x.rotate(k?Math.PI/4:0);x.beginPath();x.rect(-r/1.414,-r/1.414,r*1.414,r*1.414);if(fill){x.fillStyle=fill;x.fill()}if(stroke){x.strokeStyle=stroke;x.lineWidth=lw||1;x.stroke()}}x.restore()}
function cRosette(x,cx,cy,r){cStar(x,cx,cy,r,'#c9a24a');cStar(x,cx,cy,r*.72,'#0e4a43');cStar(x,cx,cy,r*.5,'#c9a24a');x.fillStyle='#0e4a43';x.beginPath();x.arc(cx,cy,r*.16,0,7);x.fill()}
function drawParent(o){
  const S=2,W=1123,H=794,cv=document.createElement('canvas');cv.width=W*S;cv.height=H*S;const x=cv.getContext('2d');x.scale(S,S);
  x.direction='rtl';x.textAlign='center';x.textBaseline='alphabetic';
  const G='#c9a24a',GD='#a07a22',GR='#0e4a43',IV='#fffcf3';
  x.fillStyle=GR;x.fillRect(0,0,W,H);
  x.globalAlpha=.10;for(let i=0;i<W;i+=56)for(let j=0;j<H;j+=56){cStar(x,i+28,j+28,15,null,'#fff',1)}x.globalAlpha=1;
  x.strokeStyle=G;x.lineWidth=2;x.strokeRect(18,18,W-36,H-36);
  x.fillStyle=IV;x.fillRect(44,44,W-88,H-88);
  x.strokeStyle=G;x.lineWidth=3;x.strokeRect(58,58,W-116,H-116);x.lineWidth=1;x.strokeRect(66,66,W-132,H-132);
  [[58,58],[W-58,58],[58,H-58],[W-58,H-58]].forEach(([a,b])=>cRosette(x,a,b,30));
  [[W/2,18],[W/2,H-18]].forEach(([a,b])=>cRosette(x,a,b,20));
  const cx=W/2;
  x.fillStyle='#6b7d78';x.font='400 19px HNc, sans-serif';x.fillText(o.school,cx,112);
  x.fillStyle=GR;x.font='700 62px HNc, sans-serif';x.fillText('شهادة شكر وتقدير',cx,188);
  x.strokeStyle=G;x.lineWidth=1.5;x.beginPath();x.moveTo(cx-190,214);x.lineTo(cx-30,214);x.moveTo(cx+30,214);x.lineTo(cx+190,214);x.stroke();cStar(x,cx,214,9,G);
  x.fillStyle='#6b7d78';x.font='400 22px HNc, sans-serif';x.fillText('يتقدّم معلم المهارات الرقمية بخالص الشكر وعظيم التقدير إلى',cx,262);
  x.fillStyle=GD;x.font='700 44px HNc, sans-serif';x.fillText('ولي أمر الطالب / '+o.name,cx,330);
  x.strokeStyle=G;x.lineWidth=1;x.beginPath();x.moveTo(cx-300,350);x.lineTo(cx+300,350);x.stroke();
  x.fillStyle='#17332f';x.font='400 23px HNc, sans-serif';
  const L=cWrap(x,o.text.replace(/\{name\}/g,o.name).replace(/\{class\}/g,o.cls).replace(/\{term\}/g,o.term),780);
  const lh=L.length>6?38:45;L.forEach((l,i)=>x.fillText(l,cx,404+i*lh));
  const by=H-118;
  x.strokeStyle='#9fb0aa';x.lineWidth=1;x.beginPath();x.moveTo(W-330,by-26);x.lineTo(W-150,by-26);x.moveTo(150,by-26);x.lineTo(330,by-26);x.stroke();
  x.fillStyle=GR;x.font='700 21px HNc, sans-serif';x.fillText('معلم المادة',W-240,by);x.fillStyle='#6b7d78';x.font='400 18px HNc, sans-serif';x.fillText(o.teacher,W-240,by+28);
  x.fillStyle=GR;x.font='700 21px HNc, sans-serif';x.fillText('التاريخ',240,by);x.fillStyle='#6b7d78';x.font='400 18px HNc, sans-serif';x.fillText(o.date,240,by+28);
  x.save();x.translate(cx,by-4);cStar(x,0,0,58,G);cStar(x,0,0,50,GR);x.fillStyle=IV;x.beginPath();x.arc(0,0,38,0,7);x.fill();x.strokeStyle=G;x.lineWidth=2;x.beginPath();x.arc(0,0,38,0,7);x.stroke();
  x.fillStyle=GR;x.font='700 13px HNc, sans-serif';const sl=cWrap(x,o.school.replace(/^مدرسة\s*/,'').replace(/\s*(الابتدائية|المتوسطة|الثانوية)\s*$/,''),64);x.fillText('مدرسة',0,-8);sl.slice(0,2).forEach((l,i)=>x.fillText(l,0,9+i*15));x.restore();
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
