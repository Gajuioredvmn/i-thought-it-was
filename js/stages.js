import {THREE,G,V3,clamp,lerp,damp,smooth,Spring,rnd,pick} from './core.js';
import {Q} from './actor.js'; import {S as SFX,say,at} from './audio.js'; import {PropsMRT,PropsNoodle,PropsFruit,PropsOffice,PropsSauna,PropsLounge} from './props.js';
// Behaviour scripts are generators: `yield n` waits n seconds of that person's own time.
// Everybody stays in his own place. What shows through the fog is only how the thing on him moves, and, now and then, a pair of eyes.
const chance=p=>rnd()<p; const rel=(A,x,y,z)=>V3(A.home.x+x,A.home.y+y,A.home.z+z); const hear=A=>at(A.home.x*1.6);
/* ============ 1. 捷運・搖滾哥 : nods to the beat, so his two rings do too ============ */
const rockerPoses={
  knee:(A,i,s,T)=>({p:rel(A,s*.152,.112,.250),pole:V3(s,-.05,-.55),d:[-s*.12,-.30,1],n:[s*.10,1,.30]}),
  guitar:(A,i,s,T)=>{ const k=Math.sin(A.t*19)*(A.strum||0); return i===0?({p:T(-.050+.012*k,.175+.040*k,.205),pole:V3(-1,-.25,-.1),d:[.80,-.30+.5*k,.35],n:[-.25,.55,.85]}):({p:T(.385,.530+.022*Math.sin(A.t*3.1),.150),pole:V3(1,-.7,-.1),d:[-.25,.75,.62],n:[.55,-.25,.55]}); },
  cross:(A,i,s,T)=>({p:T(-s*.030,.318+.034*s,.186+.022*s),pole:V3(s,-.35,.1),d:[-s*1,.10*s,.05],n:[0,.18,1]}),
};
function* rocker(A,g){ const beat=[.50,.46,.42][g.ph]; const calm=()=>{A.a.lean.t=0;A.a.bend.t=.04;A.a.nod.t=0;A.a.tilt.t=0;A.a.turn.t=0;A.strum=0;}; let sd=chance(.5)?1:-1;
  while(true){ const n=1+(rnd()*2|0); A.eyesOpen=false; A.look='away'; A.gaze.set(0,-.2,0); A.face('effort',14); A.pose('knee',undefined,9); A.a.bend.f=2.4;
    for(let i=0;i<n*4;i++){ if(i%4===0){sd=-sd;A.a.lean.t=sd*.055;} A.a.bend.t=.30; A.a.nod.t=.46; hear(A); if(!g.headless)SFX.kick(i%2); yield beat*.48; A.a.bend.t=.05; A.a.nod.t=-.08; yield beat*.52; }
    A.a.bend.f=1.1; if(chance(.45)){ A.pose('guitar',undefined,9); A.strum=1; A.face('bliss',10); A.a.bend.t=-.12; A.a.nod.t=-.20; hear(A); if(!g.headless)SFX.solo(); yield 1.7; A.strum=0; }
    if(chance([.10,.25,.35][g.ph])){ g.pr.brake(); if(!g.headless)SFX.brake(); g.shake(.018); yield .7; }
    g.warn(A,.5); calm(); A.pose('cross',undefined,8); yield .45; A.eyesOpen=true; A.look='player'; A.face('neutral',16); hear(A); say.hm('rocker'); yield rnd(.95,1.3); } }
// the brakes throw him against the seat and shake him awake : the straps come back twice, perhaps three times, before he looks
function* braked(A,g,per){ A.eyesOpen=false; A.look='away'; A.strum=0; A.face('stir',18); A.pose('knee',undefined,14); A.a.bend.f=4; A.a.bend.z=.95; A.a.nod.f=4; A.a.bend.t=-.13; A.a.nod.t=.06; A.a.lean.t=0; A.a.tilt.t=0; A.a.turn.t=0; yield .14; A.a.lean.t=(g.pr.sw&&g.pr.sw.A>0?1:-1)*.045; yield .5; A.a.lean.t=0; yield per*2.05-.55+rnd(0,.35); g.warn(A,.45); yield .42; A.eyesOpen=true; A.look='player'; A.face('neutral',16); hear(A); say.hm('rocker'); yield rnd(1.0,1.3); A.a.bend.f=1.1; A.a.bend.z=.75; A.a.nod.f=2; yield* rocker(A,g); }
/* ============ 2. 麵攤・雙胞胎 : two bald heads bent over their noodles, level with the eggs ============ */
const twinPoses={
  table:(A,i,s,T)=>({p:V3(A.home.x+s*.118,.131,.292),pole:V3(s*.9,-.35,-.35),d:[-s*.80,-.09,.50],n:[s*.06,1,.12]}),
  eat:(A,i,s,T)=>{ const outer=i===(A.o.side>0?1:0); if(!outer)return twinPoses.table(A,i,s,T); return {p:V3((A.o.side>0?.345:-.345)+s*.135,.300,.405),pole:V3(s,-.35,-.45),d:[-s*.90,-.10,.30],n:[s*.30,.80,.40]}; },
  belly:(A,i,s,T)=>({p:T(s*.105,.205,.128),pole:V3(s,-.55,-.35),d:[-s*1,-.22,.30],n:[s*.18,.12,1]}),
};
function* twins(AA,g){ const each=f=>{f(AA[0],-1,0);f(AA[1],1,1);}; const bow=(A,i)=>{ A.pose('eat',undefined,9); A.eyesOpen=false; A.look='away'; A.gaze.set(0,-.3,0); A.face('slurp',14); A.a.bend.f=1.4; A.a.bend.t=.80; A.a.nod.t=.88; A.a.tilt.t=0; };
  each((A,s,i)=>{bow(A,i);}); yield .5;
  while(true){ each((A,s,i)=>{bow(A,i);}); yield .4; const n=2+(rnd()*2|0); for(let k=0;k<n;k++){ const i=(rnd()*2)|0,A=AA[i]; g.pr.slurp(i,true); hear(A); if(!g.headless)SFX.slurp(.8); A.a.bend.t=.74; A.a.nod.t=.80; yield .85; g.pr.slurp(i,false); A.a.bend.t=.81; A.a.nod.t=.90; yield rnd(.15,.4); }
    // one of them looks up, and an egg rises out of its cup
    const both=chance([.15,.35,.5][g.ph]),w=(rnd()*2)|0; each((A,s,i)=>{ if(both||i===w){ g.warn(A,.5); A.a.bend.t=.50; } }); yield .42; each((A,s,i)=>{ if(both||i===w){ A.pose('table',undefined,8); A.a.bend.t=.12; A.a.nod.t=.05; } }); yield .28; each((A,s,i)=>{ if(both||i===w){ A.eyesOpen=true; A.look='player'; A.face('awake',16); hear(A); say.eh(A.name); } }); yield rnd(.95,1.3); } }
/* ============ 3. 水果攤・老闆 : asleep on his feet, breathing ============ */
const vendorPoses={
  shelf:(A,i,s,T)=>({p:V3(A.home.x+s*.140+A.a.lean.x*.05,.372,A.home.z+.200),pole:V3(s*1,-.1,-.45),d:[-s*.62,-.10,.62],n:[s*.05,1,.10]}),
  scratch:(A,i,s,T)=>i===1?({p:T(.150,.300,.165),pole:V3(1,-.3,-.1),d:[-.8,-.35,.35],n:[.35,.25,1]}):vendorPoses.shelf(A,i,s,T),
  paper:(A,i,s,T)=>i===(A.up||0)?({p:T(s*.300,.630,.225),pole:V3(s*.85,-1,-.10),d:[-s*.02,1,.14],n:[0,.10,-1]}):vendorPoses.shelf(A,i,s,T),
  rap:(A,i,s,T)=>i===(A.up||0)?({p:T(s*(.243-.006*(A.rapK||0)),.974-.008*(A.rapK||0),.058,'head'),pole:V3(s,-.35,-.1),d:[-s*(.80+.10*(A.rapK||0)),.36-.50*(A.rapK||0),.12],n:[s*.34,.90,.28]}):vendorPoses.shelf(A,i,s,T),
  no:(A,i,s,T)=>({p:T(s*.150,.560,.255),pole:V3(s*.9,-1,-.15),d:[-s*.06,.98,.20],n:[s*.05,.22,-1]}),
};
function* vendor(A,g){ const zz=()=>{A.eyesOpen=false;A.look='away';A.gaze.set(0,-.3,0);A.face('sleep',8);A.a.nod.t=.20;A.a.bend.t=.06;A.a.turn.t=0;A.pose('shelf',undefined,6);}; zz(); let sd=chance(.5)?1:-1; yield .2;
  while(true){ zz(); const n=2+(rnd()*2|0); A.a.lean.f=.55; A.a.tilt.f=.7; for(let i=0;i<n;i++){ sd=-sd; A.a.lean.t=sd*.016; A.a.tilt.t=sd*.055; A.puffT=1; hear(A); say.snore('vendor'); yield 1.05; hear(A); say.snore('vendor',1); A.puffT=0; yield .85; }
    if(chance(.3)){ g.say(pick(['（夢話）一顆一百五……','（夢話）不要敲……']),1.5); }
    A.face('stir',16); A.a.nod.t=.05; g.warn(A,.5); hear(A); yield .45; A.a.lean.t=0; A.a.tilt.t=0; A.eyesOpen=true; A.look='player'; A.face('awake',18); A.a.nod.t=-.03; say.hm('vendor'); yield rnd(.95,1.35); } }
/* ============ 4. 里長辦公室 ============ */
const deskX=(A,s)=>{ const h=A.home.x,x=h+s*.158; return h>.05&&s<0?Math.max(.176,x):h<-.05&&s>0?Math.min(-.176,x):x; };
const chiefPoses={
  desk:(A,i,s,T)=>({p:V3(deskX(A,s)+A.a.lean.x*.04,.196,.318),pole:V3(s*1,-.1,-.45),d:[-s*.50,-.10,.80],n:[s*.05,1,.10]}),
  stamp:(A,i,s,T)=>i===1?({p:V3(deskX(A,1)-.058,.205+.145*(A.stK||0),.372),pole:V3(1,.1,-.45),d:[-.20,-.82,.52],n:[.30,.42,.86]}):chiefPoses.desk(A,i,s,T),
  vote:(A,i,s,T)=>i===(A.up||0)?({p:T(s*.270,.640,.190),pole:V3(s*.85,-1,-.10),d:[-s*.02,1,.12],n:[0,.10,-1]}):chiefPoses.desk(A,i,s,T),
  phone:(A,i,s,T)=>i===0?({p:T(-.158,.688,.060,'head'),pole:V3(-1,-.8,.15),d:[.10,1,-.12],n:[-1,.05,.15]}):chiefPoses.desk(A,i,s,T),
  wig:(A,i,s,T)=>({p:T(s*.178,.915,.055,'head'),pole:V3(s,.1,-.1),d:[-s*.50,.84,.02],n:[s*.86,.42,.20]}),
};
function* chief(A,g){ const P=g.pr; const base=()=>{A.a.lean.t=0;A.a.bend.t=.05;A.a.nod.t=0;A.a.turn.t=0;A.a.tilt.t=0;};
  while(true){ const left=g.pr.things.some(t=>t.kind!=='man'&&t.live&&t.x<A.home.x-.05); const m=pick(left?['stamp','nap','stamp']:['stamp','phone','nap','phone']); base(); A.eyesOpen=false; A.look='away'; hear(A);
    if(m==='stamp'){ A.gaze.set(0,-.55,0); A.face('neutral',12,{lid:.22}); A.a.nod.t=.34; A.a.bend.t=.12; A.pose('stamp',undefined,14); const n=4+(rnd()*2|0); for(let i=0;i<n;i++){ A.stK=1; A.a.lean.t=-.03; yield .38; A.stK=0; yield .12; if(!g.headless)SFX.wood(.9,.7); A.a.lean.t=.02; yield .20; } A.stK=.4; }
    else if(m==='phone'){ if(!g.headless)SFX.ring(); yield .5; P.call=true; A.pose('phone',undefined,8); A.gaze.set(-.6,.1,0); A.a.turn.t=-.30; A.a.tilt.t=-.05; A.face('laugh',12); hear(A); const d=g.headless?0:say.phone('chief'); for(let i=0;i<(d?Math.ceil(d/.64):4);i++){ hear(A); if(!d)say.mumble('chief',5); A.a.nod.v+=1.4; yield .64; } }
    else if(m==='nap'){ A.face('sleep',8); A.a.nod.t=.36; A.a.tilt.t=chance(.5)?.10:-.10; for(let i=0;i<2;i++){ hear(A); say.snore('chief'); yield .95; say.snore('chief',1); yield .55; } }
    else { A.gaze.set(0,.4,0); A.face('puzzled',14); A.pose('wig',undefined,9); for(let i=0;i<5;i++){ P.wigS&&P.wigS.kick(i%2?2.2:-2.2); yield .28; } }
    g.warn(A,.5); yield .42; base(); if(P.call&&!g.headless)say.hang(); P.call=false; A.pose('desk',undefined,8); A.eyesOpen=true; A.look='player'; A.face('happy',16); hear(A); say.hm('chief'); yield rnd(.95,1.35); } }
/* ============ 5. 三溫暖・鼻塞大哥 : a cold, eyes shut until he has got over the sneeze ============ */
const bossPoses={ nose:(A,i,s,T)=>i===0?({p:T(-.060,.655,.232,'head'),pole:V3(-1,-.7,.2),d:[.75,.62,-.05],n:[-.35,.15,.95]}):POSK(A,i,s) };
const POSK=(A,i,s)=>({p:V3(A.home.x+s*.190,A.home.y+.120,A.home.z+.260),pole:V3(s,-.05,-.55),d:[-s*.12,-.30,1],n:[s*.10,1,.30]});
function* boss(A,g){ const c=A.c; const ha=k=>{ A.eyesOpen=false; A.look='away'; A.face('sneeze0',14,{md:.006+.006*k,jaw:.004+.003*k}); A.a.lean.t=-.02*k; A.a.bend.t=-.04-.045*k; A.a.nod.t=-.14-.075*k; hear(A); say.ha('boss',k); };
  while(true){ A.pose('knee',undefined,8); A.eyesOpen=false; A.look='away'; A.face('sleep',14,{browA:-10,brow:.3,mc:-.30}); A.a.nod.t=.10; A.a.bend.t=.03; A.a.lean.t=0; hear(A); say.sniff('boss'); yield rnd(.5,1.0);
    const n=2+(rnd()*2|0); for(let i=0;i<n;i++){ ha(Math.min(3,i)); yield .66; } g.warn(A,.5); A.a.nod.t-=.05; yield .50;
    if(chance(.75)){ A.a.bend.f=2.6; A.a.nod.f=3.6; A.face('sneeze1',34); A.a.bend.t=.46; A.a.nod.t=.42; hear(A); say.choo('boss'); g.emit('choo',A); g.shake(.045); if(!g.headless){ g.puff(.80); g.steam.burst(c.toWorld(V3(0,c.H.y-.10,c.H.z+.24),'head'),9,{vz:1.7,vy:.15,vx:.25,s:.9,a:.8}); } yield .45; A.a.bend.f=1.1; A.a.nod.f=2.0; A.a.bend.t=.08; A.a.nod.t=.10; if(!g.pr.things.some(t=>t.kind!=='man'&&t.live&&t.x<A.home.x-.05))A.pose('nose',undefined,9); A.face('sleep',10); hear(A); say.sniff('boss'); yield 1.3; } else { say.sigh('boss'); A.a.nod.t=.05; A.a.bend.t=.04; yield .5; }
    g.warn(A,.45); A.pose('knee',undefined,8); yield .40; A.eyesOpen=true; A.look='player'; A.a.nod.t=-.03; A.a.bend.t=.03; A.face('awake',18); hear(A); say.hm('boss'); yield rnd(.9,1.25); } }
/* ============ 終點・休息室 ============ */
const sumoPoses={ rest:(A,i,s,T)=>({p:T(s*.255,.205,.285,'belly'),pole:V3(s,-.2,-.4),d:[-s*.85,-.28,.42],n:[s*.35,.55,.85]}) };
function* sumoSleep(A,g){ A.eyesOpen=false; A.look='away'; A.face('sleep',30); A.a.nod.t=.10; A.a.bend.t=-.10; A.br=.7; while(true){ say.snore('sumo'); yield 1.6; say.snore('sumo',1); yield 1.6; } }
// ---------------------------------------------------------------------------------
export const STAGES=[
 { id:'mrt', Props:PropsMRT, room:'mrt', hand:'point', gain:1, name:'搖滾哥', who:'捷運上・早上七點半', trait:'唱了一整晚，正要回家睡', tip:'跟著節奏跳的，不是拉環', want:'拉環', word:'早上捷運', cls:'r2', heat0:.10, fog:.9, sweat:.05,
   cam:{y:.86,z:1.16,ty:.640,fov:58}, sh:[.20,.42,1.24], wz:-.30, wy:.25, time:[10,8,6.8], tempo:124, hold:.32,
   actors:[{ch:'rocker',x:0,z:-.44,kneeX:.150,browMul:.9,poses:rockerPoses,start:'cross',decal:['rocker',[-.17,.20,.17,.56],2,.0202]}], script:rocker, jolt:braked },
 { id:'noodle', Props:PropsNoodle, room:'noodle', hand:'chop', gain:1, name:'雙胞胎阿伯', who:'麵攤・中午十二點', trait:'低頭吃麵，頭頂跟滷蛋一樣高', tip:'會自己動的，不是滷蛋', want:'滷蛋', word:'中午麵攤', cls:'', heat0:.10, fog:1.25, sweat:.10,
   cam:{y:.98,z:1.66,ty:.420,fov:57}, sh:[.36,.78,1.42], roll:.10, wz:.745, wy:.40, time:[9,7.4,6.2], tempo:100, hold:.34,
   actors:[{ch:'twinA',x:-.265,y:-.20,z:0,side:-1,poses:twinPoses,start:'table'},{ch:'twinB',x:.265,y:-.20,z:0,side:1,poses:twinPoses,start:'table'}], script:twins, multi:true },
 { id:'fruit', Props:PropsFruit, room:'fruit', hand:'knock', gain:1.15, name:'賣瓜大叔', who:'水果攤・下午三點', trait:'天氣熱，包著毛巾打瞌睡', tip:'會打呼的，不是西瓜', want:'西瓜', word:'下午水果', cls:'r3', heat0:.10, fog:1, sweat:.22,
   cam:{y:.84,z:1.50,ty:.600,fov:57}, sh:[.36,.42,1.60], shM:[.56,.90,1.18], wz:-.40, wy:.42, time:[8.6,7,5.9], tempo:92, hold:.55,
   actors:[{ch:'vendor',x:0,y:-.13,z:-.17,browMul:.30,poses:vendorPoses,start:'shelf'}], script:vendor },
 { id:'office', Props:PropsOffice, room:'office', hand:'pet', gain:1.10, name:'里長伯', who:'里長辦公室・傍晚五點', trait:'那頂假髮，全里都知道，沒有人說', tip:'不搖尾巴的，不是貓', want:'貓', word:'傍晚里長', cls:'r1', heat0:.10, fog:1, sweat:.06,
   cam:{y:.90,z:1.50,ty:.640,fov:56}, sh:[.20,.46,1.60], shM:[.66,.98,.98], roll:.06, wz:-.40, wy:.40, time:[8.4,6.9,5.8], tempo:88, hold:.75,
   actors:[{ch:'chief',x:0,z:0,poses:chiefPoses,start:'desk',decal:['chief',[.045,.345,.135,.435],2,.354]}], script:chief },
 { id:'boss', Props:PropsSauna, room:'tile', hand:'point', gain:1, name:'鼻塞大哥', who:'三溫暖・晚上七點', trait:'重感冒，來蒸一蒸通鼻子', tip:'會抖的那顆，不要按', want:'緊急按鈕', word:'晚上三溫', cls:'r2', heat0:.10, fog:1.1, sweat:.45,
   btn:[.328,.605], cam:{y:.82,z:1.55,ty:.575,fov:56}, sh:[.19,.38,1.66], time:[8,6.6,5.6], tempo:84, hold:.28,
   actors:[{ch:'boss',x:0,z:0,browMul:.40,kneeX:.190,kneeY:.120,kneeZ:.260,poses:bossPoses,decal:['boss',[-.47,.20,.47,.62]],band:[.70,.50,.18]}], script:boss },
];
export const FINALE={ id:'sumo', Props:PropsLounge, room:'lounge', hand:'pet', gain:1.0, name:'橫綱', who:'休息室・晚上九點', trait:'', tip:'', want:'床', word:'深夜休息', cls:'', heat0:.80, fog:.4, sweat:.10,
   cam:{y:1.02,z:1.72,ty:.560,fov:56}, sh:[.19,.40,2.0], time:[999], tempo:70,
   actors:[{ch:'sumo',x:0,z:-.10,poses:sumoPoses,start:'rest',band:[.75,.60,.25],breathA:1.6}], script:sumoSleep };
