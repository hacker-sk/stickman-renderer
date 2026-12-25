const T=H.T,build=T.ease(T.seg(p,0,.35)),mesh=T.seg(p,.3,.7),reveal=T.seg(p,.68,1);
H.sky('#0b3954','#087e8b');
T.cam(1+.18*T.ease(T.seg(p,.3,.8)),540,800,p>.68&&p<.74?9:0);
T.particles('bubbles',30,'#ffffff44');
T.hills(1210,'#06283d',60,t*8);
for(let i=0;i<6;i++){const k=T.back(T.seg(p,i*.04,.3+i*.04)),a=i/6*6.283;H.circle(540+Math.cos(a+t*.3)*430*(2-k),700+Math.sin(a+t*.3)*430*(2-k),22*k,'#ffd166')}
T.at(540,700,.4+.6*build,(1-build)*-2,()=>{H.circle(0,0,350,'#3a2a14');H.circle(0,0,325,'#8a6a2f');T.mesh(-90,20,170,105,-.5,t*(.3+mesh*1.4));H.gear(30,190,90,14,t*2.2*mesh,'#e0b85a');
 const hand=-1.57+reveal*5;H.line(0,0,Math.cos(hand)*270,Math.sin(hand)*270,'#fff4d6',14);H.circle(0,0,24,'#fff4d6')});
T.guy(190,1300,.8,{pose:'stand',pose2:'shock',k:T.seg(p,.66,.8),face:p>.66?'wow':'happy',color:'#f4a259'});
T.arrow(860,1150,730,900,T.seg(p,.45,.65),'#ffd166',12);
T.burst(540,700,T.seg(p,.68,.95),'#fff1a8',18,460);
T.label('30+ gears',800,380,reveal);
T.wipe(p);
