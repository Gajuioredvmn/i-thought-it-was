import {THREE,G,V3,clamp,lerp,damp,smooth,Spring,rnd,pick} from './core.js';
// expression presets, shared vocabulary; each person overrides what suits the face
export const EX={
  neutral:{lid:.56,lidD:.45,arc:0,brow:0,browA:0,browX:0,mw:.80,mu:0,md:0,mc:-.05,ma:0,tt:0,tb:0,tg:0,jaw:0,pupil:.42,red:0,blood:.10},
  sleep:{lid:.0,lidD:.0,arc:-.10,brow:.10,browA:-7,browX:0,mw:.62,mu:.003,md:.006,mc:-.20,ma:.05,tt:0,tb:0,tg:.35,jaw:.004,pupil:.42,red:0,blood:.10},
  stir:{lid:.06,lidD:.05,arc:0,brow:-.55,browA:9,browX:-.2,mw:.72,mu:.001,md:.001,mc:-.35,ma:.10,tt:0,tb:0,tg:0,jaw:0,pupil:.42,red:0,blood:.10},
  awake:{lid:.62,lidD:.50,arc:0,brow:.30,browA:-2,browX:0,mw:.78,mu:0,md:.001,mc:-.10,ma:.04,tt:0,tb:0,tg:0,jaw:0,pupil:.42,red:0,blood:.15},
  suspect:{lid:.36,lidD:.34,arc:0,brow:-.35,browA:16,browX:-.4,mw:.66,mu:0,md:.002,mc:-.35,ma:.22,tt:0,tb:0,tg:0,jaw:0,pupil:.36,red:.12,blood:.25},
  puzzled:{lid:.80,lidD:.62,arc:0,brow:.75,browA:-8,browX:0,mw:.55,mu:.004,md:.006,mc:-.05,ma:0,tt:0,tb:0,tg:.3,jaw:.002,pupil:.34,red:0,blood:.20},
  shock:{lid:1.0,lidD:1.0,arc:0,brow:1.35,browA:-12,browX:0,mw:.74,mu:.012,md:.030,mc:-.10,ma:0,tt:.004,tb:0,tg:.55,jaw:.018,pupil:.20,red:.10,blood:.55},
  scream:{lid:.98,lidD:.98,arc:0,brow:1.0,browA:20,browX:-.4,mw:1.18,mu:.016,md:.040,mc:-.28,ma:0,tt:.010,tb:.007,tg:.60,jaw:.026,pupil:.16,red:.85,blood:.9},
  angry:{lid:.62,lidD:.56,arc:0,brow:-.55,browA:26,browX:-.6,mw:.98,mu:.005,md:.012,mc:-.55,ma:0,tt:.006,tb:.006,tg:0,jaw:.004,pupil:.30,red:.80,blood:.7},
  grin:{lid:.60,lidD:.34,arc:.10,brow:.45,browA:-3,browX:0,mw:1.28,mu:.003,md:.013,mc:.55,ma:0,tt:.015,tb:0,tg:0,jaw:.002,pupil:.42,red:.05,blood:.10},
  laugh:{lid:.0,lidD:.0,arc:.62,brow:.70,browA:-9,browX:0,mw:1.20,mu:.004,md:.026,mc:.48,ma:0,tt:.008,tb:0,tg:.6,jaw:.010,pupil:.42,red:.25,blood:.10},
  bliss:{lid:.0,lidD:.0,arc:.42,brow:.55,browA:-10,browX:0,mw:.80,mu:.003,md:.010,mc:.30,ma:0,tt:0,tb:0,tg:.4,jaw:.004,pupil:.42,red:.22,blood:.10},
  whisper:{lid:.40,lidD:.40,arc:0,brow:.20,browA:4,browX:0,mw:.46,mu:.003,md:.004,mc:.10,ma:.35,tt:0,tb:0,tg:0,jaw:0,pupil:.42,red:0,blood:.10},
  effort:{lid:.18,lidD:.22,arc:-.05,brow:-.5,browA:18,browX:-.5,mw:1.05,mu:.004,md:.007,mc:-.12,ma:0,tt:.007,tb:.006,tg:0,jaw:0,pupil:.42,red:.45,blood:.3},
  slurp:{lid:.0,lidD:.0,arc:.20,brow:.35,browA:-4,browX:0,mw:.34,mu:.007,md:.009,mc:.0,ma:0,tt:0,tb:0,tg:0,jaw:.004,pupil:.42,red:.12,blood:.10},
  chew:{lid:.0,lidD:.0,arc:.46,brow:.60,browA:-9,browX:0,mw:.74,mu:.001,md:.002,mc:.42,ma:.18,tt:0,tb:0,tg:0,jaw:.004,pupil:.42,red:.20,blood:.10},
  sneeze0:{lid:.12,lidD:.10,arc:0,brow:.95,browA:-16,browX:-.3,mw:.70,mu:.006,md:.010,mc:-.10,ma:0,tt:.004,tb:0,tg:.3,jaw:.006,pupil:.42,red:.35,blood:.4},
  sneeze1:{lid:.0,lidD:.0,arc:-.20,brow:-.70,browA:20,browX:-.6,mw:1.02,mu:.010,md:.022,mc:-.20,ma:0,tt:.008,tb:.005,tg:.3,jaw:.012,pupil:.42,red:.55,blood:.4},
  happy:{lid:.70,lidD:.42,arc:.06,brow:.60,browA:-6,browX:0,mw:1.08,mu:.002,md:.012,mc:.50,ma:0,tt:.007,tb:0,tg:.4,jaw:.004,pupil:.46,red:.05,blood:.10},
};
const Q=(x,y,z)=>new THREE.Quaternion().setFromEuler(new THREE.Euler(x,y,z,'YXZ'));
export class Actor{
  constructor(ch,o={}){ this.c=ch; this.o=o; this.home=V3(o.x||0,o.y||0,o.z||0); this.name=ch.name; const sp=(f,z)=>new Spring(0,f,z); this.a={lean:sp(.95,.72),bend:sp(1.1,.75),twist:sp(1.1,.75),nod:sp(2.0,.62),turn:sp(2.4,.70),tilt:sp(1.8,.60),x:sp(1.2,.8),y:sp(1.6,.6),z:sp(1.2,.8)}; this.hands=[{w:V3(),pole:V3(-1,0,0),q:new THREE.Quaternion(),k:9,pose:null},{w:V3(),pole:V3(1,0,0),q:new THREE.Quaternion(),k:9,pose:null}]; this.t=rnd(10); this.br=1; this.eyesOpen=true; this.look='player'; this.gaze=V3(); this.W=o.w||1; this.pose('knee'); this.first=true; this.face('neutral',30); this.gen=null; this.wait=0; this.script=null; this.freeze=false; this.speed=1; this.watching=false; this.trem=0; this.wa=0; this.fanK=0; this.pump=0; this.breathA=o.breathA??1; }
  face(n,k=12,over){ this.ex=n; const e={...EX[n],...((this.o.ex||{})[n]||{}),...(over||{})}; const F=this.c.F; if(n!=='laugh'&&n!=='bliss'&&n!=='sleep'){ e.lid=clamp(e.lid*(this.o.lidMul||1)); } e.brow*=this.o.browMul??1; e.tilt=(e.tilt??0)+F.tilt+(e.browA>10?e.browA*.35:0); this.c.setExpr(e,k); this.c.jawT=0; }
  pose(n,i,k){ const L=i===undefined?[0,1]:[i]; for(const j of L){ this.hands[j].pose=n; if(k)this.hands[j].k=k; } }
  run(gen){ this.gen=gen; this.wait=0; }
  hand(i,dt){ // returns target in world space for the current named pose
    const c=this.c,s=i?1:-1,o=this.o,H=this.hands[i],R=this.home; const T=(x,y,z,b='chest')=>c.toWorld(V3(x,y,z),b); const n=H.pose, P=o.poses&&o.poses[n]?o.poses[n](this,i,s,T):POSES[n](this,i,s,T); return P; }
  step(dt){ if(this.freeze)dt*=0; this.t+=dt; const c=this.c,a=this.a,P=c.P,t=this.t;
    if(this.gen&&dt>0){ this.wait-=dt*this.speed; let g=0; while(this.wait<=0&&this.gen&&g++<20){ const r=this.gen.next(); if(r.done){this.gen=null;break;} const v=r.value; if(typeof v==='function'){ if(!v()){ this.wait=0.0001; this._cond=v; break; } } else this.wait+=v; } }
    for(const k in a) a[k].step(dt); const b=Math.sin(t*1.9*(this.br))*.5+.5, bA=this.breathA; const L=a.lean.x,B=a.bend.x,Tw=a.twist.x; const idle=Math.sin(t*.7)*.010+Math.sin(t*1.13+2)*.007;
    P.pos.set(this.home.x+a.x.x,this.home.y+a.y.x,this.home.z+a.z.x); P.hip.set(B*.45,Tw*.35,-(L+idle)*.45); P.spine.set(B*.32+b*.012*bA,Tw*.35,-(L+idle)*.35); P.chest.set(B*.20-b*.022*bA,Tw*.30,-(L+idle)*.20); P.bellyS=b*.045*bA; P.neck.set(-B*.45+a.nod.x*.35-b*.01,a.turn.x*.35,(L*.35)+a.tilt.x*-.35); P.head.set(-B*.45+a.nod.x*.65,a.turn.x*.65,(L*.35)+a.tilt.x*-.65);
    if(this.onPose)this.onPose(P,dt); if(this.first){ c.update(1/60); }
    for(let i=0;i<2;i++){ const H=this.hands[i],T=this.hand(i,dt); const k=this.first?1:1-Math.exp(-H.k*Math.max(dt,0)); H.w.lerp(T.p,k); H.pole.lerp(T.pole,k); const tq=T.q||(T.d?this.handQ(i,T.d,T.n):null)||(c.arms[i].q2?c.arms[i].q2.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(...(T.r||[0,0,0]),'XYZ'))):H.q); H.q.slerp(tq,k); const h=P.hands[i]; h.space='world'; h.p.copy(H.w); h.pole.copy(H.pole); h.wq=H.q; h.tw=T.tw||0; }
    // gaze
    const e=c.exT; if(this.look==='player'||this.look==='hand'){ const tgt=this.look==='hand'&&this.handPos?this.handPos:this.eyeTarget||V3(0,.8,1.45); const hd=tgt.clone().applyMatrix4(new THREE.Matrix4().copy(c.skinM[c.B.head]).invert()).sub(c.H); const l=hd.length()||1; e.gx=clamp(hd.x/l*1.05,-.75,.75); e.gy=clamp((hd.y/l)*1.05+.02,-.62,.55); } else { e.gx=this.gaze.x; e.gy=this.gaze.y; }
    c.talk=this.talk||0; c.update(Math.max(dt,1e-5)); this.first=false; this.watching=this.eyesOpen&&this.look!=='away'; }
  // orient a hand by where the fingers point (d) and where the back of the hand faces (n)
  handQ(i,d,n){ const s=i?1:-1; const B=this.hb||(this.hb=[]); const basis=(d,n)=>{ const D=V3(...d).normalize(),N=V3(...n); N.addScaledVector(D,-N.dot(D)).normalize(); return new THREE.Matrix4().makeBasis(D,N,V3().crossVectors(D,N)); }; if(!B[i]) B[i]=basis(this.c.arms[i].d2.toArray(),[s*.55,.35,.75]).invert(); return new THREE.Quaternion().setFromRotationMatrix(basis(d,n).multiply(B[i])); }
  dist(p){ return this.c.dist(p); }
}
// ---------- generic hand poses ----------
export const POSES={
  knee:(A,i,s,T)=>{ const w=A.o.kneeX||.150; return {p:V3(A.home.x+s*w+A.a.x.x,A.home.y+(A.o.kneeY||.108),A.home.z+(A.o.kneeZ||.262)),pole:V3(s*1,-.05,-.55),d:[-s*.12,-.30,1],n:[s*.10,1,.30]}; },
  chest:(A,i,s,T)=>({p:T(s*.10,.30,.20),pole:V3(s,-.5,-.2),q:Q(-.2,s*-1.2,s*1.2)}),
};
export {Q};
