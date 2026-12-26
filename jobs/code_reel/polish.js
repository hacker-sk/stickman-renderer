// Added at the end of the reel page by pipeline/code_reel_studio.py: smooth cross-fades, a hook that leaves, scene audit.
T.wipe=()=>{};   // the old circle wipe covered the whole frame at the start of every scene
const plain=window.render,old=document.createElement('canvas');old.width=1080;old.height=1920;let oldOf=-1;
window.render=r=>{r=H.clamp(r,0,window.DURATION-.001);let i=0;while(i<TXT.length-1&&r>=START[i+1])i++;
 const a=(r-START[i])/.35,fade=i>0&&a>=0&&a<1;
 if(fade&&oldOf!==i){plain(START[i]-.002);const q=old.getContext('2d');q.clearRect(0,0,1080,1920);if(is3d)q.drawImage(document.getElementById('g'),0,0);q.drawImage(x.canvas,0,0);oldOf=i}
 plain(r);x.save();x.setTransform(1,0,0,1,0,0);
 if(fade){x.globalAlpha=1-T.ease(a);x.drawImage(old,0,230,1080,1170,0,230,1080,1170)}
 if(r>3){x.globalAlpha=H.clamp((r-3)/.5);x.fillStyle='#000';x.fillRect(0,0,1080,230)}
 x.restore()};
// problems a viewer would notice in a 2D scene that already runs without errors
window.__audit=(kit,code)=>{const d=makeScene(code,makeKit(kit)),bad=new Set(),real=x.fillText;
 const shot=p=>{x.clearRect(0,0,1080,1920);d(p*5,p);return snap()};
 x.fillText=function(s,a,b,w){const m=x.getTransform(),px=parseFloat((x.font.match(/([\d.]+)px/)||[0,99])[1])*Math.hypot(m.a,m.b),at=m.transformPoint(new DOMPoint(a,b));
  if(px>4&&px<34)bad.add('text "'+s+'" is only '+Math.round(px)+'px, use at least 40');
  if(px>4&&(at.x<60||at.x>1020||at.y<250||at.y>1390))bad.add('text "'+s+'" is outside the visible area');return real.call(x,s,a,b,w)};
 try{shot(.5);shot(.85)}finally{x.fillText=real}
 const a=shot(.02),b=shot(.3),c=shot(.6),e=shot(.95),seen=new Set();for(let i=0;i<a.length;i+=4)seen.add((a[i]>>4)+','+(a[i+1]>>4)+','+(a[i+2]>>4));
 if(seen.size<4)bad.add('the first frame is nearly blank: show the place from p=0');
 if(differ(b,c)<.04||differ(c,e)<.025)bad.add('too little movement: something large must keep changing until the end');
 return[...bad].slice(0,5)};
