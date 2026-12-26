// 2D animation toolkit for scene code (inlined into the page by pipeline/code_reel_run.py). Scenes use it as H.T
const T=H.T={
 used:[],
 seg:(p,a,b)=>H.clamp((p-a)/Math.max(.001,b-a)),
 ease:k=>{k=H.clamp(k);return k*k*(3-2*k)},
 back:k=>{k=H.clamp(k)-1;return 1+2.7*k*k*k+1.7*k*k},
 at(a,b,s,rot,fn){x.save();x.translate(a,b);x.rotate(rot||0);x.scale(s,s);fn();x.restore()},
 cam(z=1,fx=540,fy=815,shake=0){z=Math.min(z,1.12);x.translate(540+Math.sin(NOW*47)*shake,815+Math.cos(NOW*39)*shake);x.scale(z,z);x.translate(-fx,-fy)},
 draw(pts,k,c='#222',w=10){k=H.clamp(k);if(k<=0||pts.length<2)return pts[0];let len=[],all=0;for(let i=1;i<pts.length;i++){const d=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);len.push(d);all+=d}
  let left=all*k,end=pts[0];x.strokeStyle=c;x.lineWidth=w;x.lineCap=x.lineJoin='round';x.beginPath();x.moveTo(...pts[0]);
  for(let i=0;i<len.length&&left>0;i++){const f=Math.min(1,left/(len[i]||1));end=[H.lerp(pts[i][0],pts[i+1][0],f),H.lerp(pts[i][1],pts[i+1][1],f)];x.lineTo(...end);left-=len[i]}x.stroke();return end},
 arrow(a,b,c,d,k,col='#222',w=10){if(k<=0)return;const e=T.draw([[a,b],[c,d]],k,col,w),g=Math.atan2(d-b,c-a);[-2.5,2.5].forEach(o=>H.line(e[0],e[1],e[0]+Math.cos(g+o)*w*3,e[1]+Math.sin(g+o)*w*3,col,w))},
 burst(a,b,k,c='#ffd166',n=14,r=220){if(k<=0||k>=1)return;for(let i=0;i<n;i++){const g=i/n*2*PI,d=r*T.ease(k);H.line(a+Math.cos(g)*d*.55,b+Math.sin(g)*d*.55,a+Math.cos(g)*d,b+Math.sin(g)*d,c,12*(1-k)+2)}},
 particles(kind,n=40,c='#ffffff99'){for(let i=0;i<n;i++){const v=40+H.R(i+5)*110,up=kind==='bubbles'||kind==='sparks',y=240+((H.R(i+50)*1150+(up?-1:1)*v*NOW*(kind==='rain'?8:1))%1150+1150)%1150,a=H.R(i)*1080+Math.sin(NOW*2+i)*18;
  if(kind==='rain')H.line(a,y,a-8,y+34,c,4);else H.circle(a,y,3+H.R(i+9)*(kind==='bubbles'?12:5),c)}},
 waves(y,c,amp=24,speed=1,len=260){const pts=[[0,1920]];for(let a=0;a<=1080;a+=30)pts.push([a,y+Math.sin(a/len*2*PI+NOW*speed*2)*amp]);pts.push([1080,1920]);H.poly(pts,c)},
 hills(y,c,amp=90,shift=0){const pts=[[-60,1920]];for(let a=-60;a<=1140;a+=60)pts.push([a,y+Math.sin((a+shift)/170)*amp+Math.sin((a+shift)/67)*amp*.3]);pts.push([1140,1920]);H.poly(pts,c)},
 mesh(a,b,r1,r2,dir,angle,c1='#d4a53a',c2='#b9822f'){const n1=Math.round(r1/9),n2=Math.round(r2/9),d=(r1+r2)*.92;H.gear(a,b,r1,n1,angle,c1);H.gear(a+Math.cos(dir)*d,b+Math.sin(dir)*d,r2,n2,-angle*n1/n2+dir*(1+n1/n2)+PI/n2,c2)},
 // labels are placed in screen space: the camera cannot push them off screen, and they move down instead of covering each other
 label(s,a,b,k,c='#fff',bg='#1d2433'){if(k<=0)return;const q=x.getTransform().transformPoint(new DOMPoint(a,b));x.save();x.setTransform(1,0,0,1,0,0);x.font='800 46px '+FONT;
  const w=Math.min(900,x.measureText(s).width)+60,px=Math.max(70+w/2,Math.min(1010-w/2,q.x));let py=Math.max(320,Math.min(1320,q.y)),hit;
  while((hit=T.used.find(u=>Math.abs(u.x-px)<(u.w+w)/2&&Math.abs(u.y-py)<96)))py=hit.y+100;
  T.used.push({x:px,y:py,w});T.at(px,py,T.back(k),0,()=>{x.font='800 46px '+FONT;H.rect(-w/2,-44,w,88,bg,44);H.text(s,0,16,46,c)});x.restore()},
 wipe(p,c='#1d2433'){const k=1-T.ease(p/.14);if(k>0)H.circle(540,815,1100*k,c)},
 // jointed cartoon character; (a,b)=feet, s=1 is about 430px. pose blends into pose2 by k
 guy(a,b,s=1,o={}){const w=Math.sin(NOW*9),P={stand:[100,95,80,85,100,90,80,90],walk:[90+w*30,95+w*30,90-w*30,85-w*30,90-w*25,95-w*12,90+w*25,95+w*12],
   run:[40+w*60,-10+w*60,140-w*60,80-w*60,70-w*45,130-w*20,110+w*45,160+w*20],point:[100,95,-15,-10,100,90,80,90],think:[100,95,40,-100,100,90,80,90],
   cheer:[-130,-110,-50,-70,105,95,75,85],shock:[165,-140,15,-40,115,95,65,85],sit:[60,20,120,20,10,90,20,90],carry:[30,-20,150,200,100,90,80,90]};
  const A=P[o.pose]||P.stand,B=P[o.pose2]||A,k=T.ease(o.k||0),J=A.map((v,i)=>H.lerp(v,B[i],k)*PI/180),ink=o.ink||'#22243a',skin=o.skin||'#c68a5c',shirt=o.color||'#ef6f53';
  const limb=(px,py,g1,g2,l,c,end)=>{const mx=px+Math.cos(g1)*l,my=py+Math.sin(g1)*l,ex=mx+Math.cos(g2)*l,ey=my+Math.sin(g2)*l;H.line(px,py,mx,my,ink,46);H.line(mx,my,ex,ey,ink,46);H.line(px,py,mx,my,c,30);H.line(mx,my,ex,ey,c,30);H.circle(ex,ey,21,end)};
  T.at(a,b,s*(o.flip?-1:1),0,()=>{H.ellipse(0,4,90,18,'#0003');x.translate(0,Math.sin(NOW*3)*4-160);
   limb(-25,0,J[4],J[5],80,o.pants||'#31456a',ink);limb(25,0,J[6],J[7],80,o.pants||'#31456a',ink);limb(-52,-128,J[0],J[1],66,shirt,skin);
   H.rect(-66,-158,132,176,ink,48);H.rect(-58,-150,116,160,shirt,42);limb(52,-128,J[2],J[3],66,shirt,skin);
   H.circle(0,-228,82,ink);H.circle(0,-228,74,skin);H.ellipse(0,-280,68,32,o.hair||'#2a1a14');
   const f=o.face||'happy',blink=(NOW*1.3+a)%3<.12;[-28,28].forEach(e=>{if(blink)H.line(e-12,-232,e+12,-232,ink,6);else{H.ellipse(e,-232,13,f==='wow'?22:17,'#fff');H.circle(e+4,-230,8,ink)}
     H.line(e-15,-264+(f==='angry'?-e*.3:f==='sad'?e*.3:0),e+15,-264+(f==='angry'?e*.3:f==='sad'?-e*.3:0),ink,7)});
   if(f==='wow')H.ellipse(0,-186,17,22,ink);else{x.strokeStyle=ink;x.lineWidth=7;x.beginPath();if(f==='sad'||f==='angry')x.arc(0,-172,22,PI*1.2,PI*1.8);else x.arc(0,-200,26,PI*.2,PI*.8);x.stroke()}})}
};
// every frame starts with H.sky, so label positions are forgotten there
const sky=H.sky;H.sky=(...a)=>{T.used=[];return sky.apply(H,a)};
// three moments of one scene side by side, for the visual reviewer
window.__sheet=(kit,code)=>{const d=makeScene(code,makeKit(kit)),out=document.createElement('canvas');out.width=1140;out.height=640;const q=out.getContext('2d');q.fillStyle='#f0f';q.fillRect(0,0,1140,640);
 [.08,.5,.93].forEach((p,i)=>{x.clearRect(0,0,1080,1920);d(p*5,p);q.drawImage(document.getElementById(is3d?'g':'c'),i*384,0,372,640)});return out.toDataURL('image/jpeg',.82)};
