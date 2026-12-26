// Added at the end of the reel page by pipeline/code_reel_studio.py: full-screen frames (no caption bars), a hook for the
// opening seconds only, smooth cross-fades, scene audit.
T.wipe=()=>{};   // the old circle wipe covered the whole frame at the start of every scene
const HOOK_END=5.5,old=document.createElement('canvas');old.width=1080;old.height=1920;let oldOf=-1,hookOn=null;
const hookLayout=()=>{x.font='800 64px '+FONT;const out=[];let l='';String(DATA.hook||'').split(' ').forEach(w=>{const n=l?l+' '+w:w;if(l&&x.measureText(n).width>860){out.push(l);l=w}else l=n});out.push(l);
 return{out,w:Math.min(860,Math.max(...out.map(v=>x.measureText(v).width)))+80,h:out.length*88+44}};
// while the hook is up, labels are pushed below it
const labelSky=H.sky;H.sky=(...a)=>{labelSky.apply(H,a);if(hookOn)for(let y=230;y<230+hookOn.h+40;y+=90)T.used.push({x:540,y,w:hookOn.w})};
function frame(r){let i=0;while(i<TXT.length-1&&r>=START[i+1])i++;
 const t=Math.max(0,r-START[i]);x.clearRect(0,0,1080,1920);hookOn=r<HOOK_END&&DATA.hook?hookLayout():null;
 try{(cache[i]||(cache[i]=makeScene(DATA.scenes[i],K)))(t,H.clamp(t/TIM[i]))}catch(e){console.error(e.message)}
 if(hookOn){x.save();x.setTransform(1,0,0,1,0,0);x.globalAlpha=H.clamp((HOOK_END-r)/.4);H.rect(540-hookOn.w/2,230,hookOn.w,hookOn.h,'#000b',36);
  hookOn.out.forEach((v,k)=>H.text(v,540,316+k*88,64,k?'#fff':'#ffd166'));x.restore()}
 hookOn=null}
window.render=r=>{r=H.clamp(r,0,window.DURATION-.001);let i=0;while(i<TXT.length-1&&r>=START[i+1])i++;
 const a=(r-START[i])/.35,fade=i>0&&a>=0&&a<1;
 if(fade&&oldOf!==i){frame(START[i]-.002);const q=old.getContext('2d');q.clearRect(0,0,1080,1920);if(is3d)q.drawImage(document.getElementById('g'),0,0);q.drawImage(x.canvas,0,0);oldOf=i}
 frame(r);
 if(fade){x.save();x.setTransform(1,0,0,1,0,0);x.globalAlpha=1-T.ease(a);x.drawImage(old,0,0);x.restore()}};
// problems a viewer would notice in a 2D scene that already runs without errors
window.__audit=(kit,code)=>{const d=makeScene(code,makeKit(kit)),bad=new Set(),real=x.fillText;
 const shot=p=>{x.clearRect(0,0,1080,1920);d(p*5,p);return snap()};
 x.fillText=function(s,a,b,w){const m=x.getTransform(),px=parseFloat((x.font.match(/([\d.]+)px/)||[0,99])[1])*Math.hypot(m.a,m.b),at=m.transformPoint(new DOMPoint(a,b));
  if(px>4&&px<34)bad.add('text "'+s+'" is only '+Math.round(px)+'px, use at least 40');
  if(px>4&&(at.x<60||at.x>1020||at.y<250||at.y>1500))bad.add('text "'+s+'" is outside the visible area');return real.call(x,s,a,b,w)};
 try{shot(.5);shot(.85)}finally{x.fillText=real}
 const a=shot(.02),b=shot(.3),c=shot(.6),e=shot(.95),seen=new Set();for(let i=0;i<a.length;i+=4)seen.add((a[i]>>4)+','+(a[i+1]>>4)+','+(a[i+2]>>4));
 if(seen.size<4)bad.add('the first frame is nearly blank: show the place from p=0');
 if(differ(b,c)<.04||differ(c,e)<.025)bad.add('too little movement: something large must keep changing until the end');
 return[...bad].slice(0,5)};
