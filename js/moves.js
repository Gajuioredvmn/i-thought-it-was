import {THREE,V3,clamp,lerp,damp,smooth,rnd} from './core.js'; import {S as SFX} from './audio.js';
// What the hand does once it has the right thing. Every place has its own way, all with the one finger that is already down :
//   mrt     the train brakes, the straps fly off and come back : let go when it is there, and he hooks it
//   noodle  the egg is slippery : drag it down into his own bowl, slowly
//   fruit   two raps : the one that quivers is ripe, any other has to be let go
//   office  stroke her from the neck to the tail, never the other way
//   boss    the steam keeps rising : hold, and wipe with another finger (or let go, wipe, and go on where he was)
// step() gives nothing, 'ok', or {slip:why}.  k is what the ring on the screen shows, mood its colour.
const sfx=(W,n,...a)=>{ if(!W.headless&&SFX[n])SFX[n](...a); };
class Move{ constructor(W,T){ this.W=W; this.T=T; this.t=0; this.k=0; this.exp=1; this.busy=false; this.mood=''; this.ph=Math.min(2,W.ph); this.c=W.arm.tip.clone(); }
  move(){} up(){ return false; } tip(v){ return v; } at(){ return this.T.p; }
  // how far a finger's path runs along a line in space
  along(dx,dy,A,B){ const W=this.W,a=W.lens.asp,[x0,y0]=W.proj(A),[x1,y1]=W.proj(B); const X=(x1-x0)*a,Y=y1-y0,l=X*X+Y*Y||1e-6; return (dx*a*X+dy*Y)/l; } }
// ---------------- 捷運 ----------------
class Hook extends Move{ constructor(W,T){ super(W,T); const h=this.ph; this.per=[1.34,1.14,.98][h]; this.win=[.044,.033,.026][h]; this.b=W.pr.rest(T); this.b.z+=.072; this.st='wait'; this.last=-9; this.pt=0; W.pr.jolt((T.x>0?-1:1)*[.36,.40,.44][h],this.per); sfx(W,'brake'); W.shake(.045); if(W.def.jolt)W.actors[0].run(W.def.jolt(W.actors[0],W,this.per)); }
  // any ring that happens to be at his finger will do
  near(){ let b=null,m=this.win; for(const r of this.W.pr.rings)if(r.live){ const d=Math.abs(r.q.x-this.b.x); if(d<m){m=d;b=r;} } return b; }
  step(dt){ const W=this.W; this.t+=dt; if(this.st==='wait'){ const n=this.t>.46&&this.near(); if(n){this.last=this.t;this.hit=n;} const d=Math.abs(this.T.q.x-this.b.x); this.mood=n?'now':''; this.k=n?1:clamp(1-d/.17)*.86; return; }
    this.pt+=dt; if(this.st==='poke'){ if(!this.ok&&this.pt<.045){ const n=this.t>.46&&this.near(); if(n){this.ok=true;this.hit=n;} } if(this.ok&&this.pt>.07&&!W.pr.hook){ W.pr.hook={T:this.hit}; this.T=W.tgtRef=this.hit; this.k=1; this.mood='now'; sfx(W,'grab','mrt'); } if(this.ok&&this.pt>.40)return 'ok'; if(!this.ok&&this.pt>.17)return {slip:'miss'}; } }
  up(){ if(this.st!=='wait')return true; this.st='poke'; this.busy=true; this.pt=0; this.ok=this.t-this.last<.075; return true; }
  at(){ return this.b; }
  tip(){ const c=this.c,b=this.b,dt=1/60; if(this.st==='wait'){ c.lerp(b,.22); return c.clone(); } const q=smooth(0,.10,this.pt); if(this.ok){ const r=this.hit,R=this.W.pr.rest(r); if(this.pt<.10){ c.x=lerp(c.x,r.q.x,.45); c.y=lerp(c.y,r.q.y,.45); } else { c.x=lerp(c.x,R.x,.10); c.y=lerp(c.y,R.y-.004,.10); } c.z=lerp(b.z,R.z-.040,q); } else { c.lerp(b,.3); c.z=b.z-.044*Math.sin(Math.PI*clamp(this.pt/.17)); } return c.clone(); } }
// ---------------- 麵攤 ----------------
class Carry extends Move{ constructor(W,T){ super(W,T); this.u=0; this.want=0; this.v=0; this.strain=0; this.lat=0; const p=T.p,e=W.pr.over(); this.P=[p.clone(),/* over the rail, past the front of the sign, then down */ V3(lerp(p.x,e.x,.10),p.y+.030,p.z+.140),V3(lerp(p.x,e.x,.66),p.y-.040,p.z+.140),V3(e.x,e.y,e.z)]; this.lim=[1.22,1.03,.88][this.ph]; }
  pos(u){ const [a,b,c,d]=this.P,v=1-u; return V3().addScaledVector(a,v*v*v).addScaledVector(b,3*v*v*u).addScaledVector(c,3*v*u*u).addScaledVector(d,u*u*u); }
  move(dx,dy){ if(this.t<.16)return; this.want=clamp(this.want+this.along(dx,dy,this.P[0],this.P[3])*1.04,0,1.04); }
  step(dt){ this.t+=dt; const T=this.T; const o=this.u; this.u=damp(this.u,this.want,20,dt); this.v=damp(this.v,Math.abs(this.u-o)/Math.max(dt,.004),16,dt); const x=this.v-this.lim; this.strain=clamp(this.strain+(x>0?x*[4.4,5.4,6.4][this.ph]:-.95)*dt,0,1.01); T.strain=this.strain; this.k=clamp(this.u); this.mood=this.strain>.42?'bad':''; this.exp=1-smooth(.18,.50,this.u); T.held=true;
    if(this.strain>.30&&(this.sq=(this.sq||0)-dt)<0){ this.sq=.16; sfx(this.W,'squeal'); }
    if(this.u>=.965)return 'ok'; if(this.strain>=1)return this.u>.80?'ok':{slip:'slid'}; }
  up(){ if(this.u>.80){ this.want=1.04; this.busy=true; return true; } this.lost=this.t>.12?{slip:'slid'}:null; return false; }
  at(){ return this.u<.02?this.T.p:this.W.arm.tip; }
  tip(){ const p=this.pos(clamp(this.u)); const s=this.strain; p.x+=Math.sin(this.t*47)*.0050*s; p.y+=Math.sin(this.t*61)*.0036*s; return p; } }
// ---------------- 水果攤 ----------------
class Rap extends Move{ constructor(W,T){ super(W,T); this.n=0; this.dec=[1.00,.86,.74][this.ph]; }
  step(dt){ const W=this.W,T=this.T; this.t+=dt; const R=.205,u=this.t/R,i=Math.floor(u),f=u%1; W.knock=i<2&&f<.62?Math.sin(f/.62*Math.PI):0; if(i<2&&f>.55&&this.n===i){ this.n++; W.pr.rap(T,i); } const t0=2*R+.03; if(this.t<t0){ this.k=this.t/t0*.34; return; }
    if(!this.said){ this.said=true; T.heard=true; W.pr.tell(T); this.mood=T.ripe?'now':'bad'; W.emit('ear',T); } this.k=.34+.66*(this.t-t0)/this.dec; if(this.k>=1)return T.ripe?'ok':{slip:'raw'}; } }
// ---------------- 里長辦公室 ----------------
class Stroke extends Move{ constructor(W,T){ super(W,T); this.u=0; this.want=0; this.ruff=0; this.back=0; T.ruff=0; }
  move(dx,dy){ if(this.t<.10)return; const L=this.W.pr.line(this.T),d=this.along(dx,dy,L[0],L[L.length-1])*[.88,.80,.74][this.ph]; if(d>=0){ this.back=Math.max(0,this.back-d*2); this.want=clamp(this.want+d,0,1.03); } else { this.back-=d; if(this.back>.07)this.ruff-=d*1.55; this.want=clamp(this.want+d*.8,0,1.03); } }
  step(dt){ this.t+=dt; const T=this.T; this.u=damp(this.u,this.want,18,dt); this.ruff=Math.max(0,this.ruff-dt*.22); T.ruff=this.ruff; this.k=clamp(this.u); this.mood=this.ruff>.30?'bad':''; if(this.u>=.95)return 'ok'; if(this.ruff>=1)return {slip:'ran'}; }
  at(){ return this.W.arm.tip; }
  tip(){ const L=this.W.pr.line(this.T),x=clamp(this.u)*(L.length-1),i=Math.min(L.length-2,Math.floor(x)); const p=L[i].clone().lerp(L[i+1],x-i); p.y+=.0035; this.c.lerp(p,.30); return this.c.clone(); } }
// ---------------- 三溫暖 ----------------
class Mist extends Move{ constructor(W,T){ super(W,T); this.k=T.kk||0; this.dur=[1.10,1.22,1.34][this.ph]; this.bt=0; this.blind=false; T.tries=(T.tries||0)+1; this.once=T.tries<2; }
  step(dt){ const W=this.W,T=this.T; this.t+=dt; const [x,y]=W.proj(T.q),c=W.veil.at(x,1-y); const was=this.blind; this.blind=c<(was?.56:.42); this.mood=this.blind?'bad':''; if(this.blind&&!was)W.emit('blind',T); if(!this.blind)this.k=clamp(this.k+dt/this.dur); T.kk=this.k; this.bt-=dt; if(this.bt<0){ this.bt=.16; if(!W.headless)W.steam.burst(V3(T.q.x+rnd(-.16,.16),T.q.y-.24,-.05),1,{vx:.03,vy:.62,vz:.10,s:.85,a:.55}); } if(this.k>=1){ T.kk=0; return 'ok'; } }
  tip(v){ if(this.blind){ v.x+=Math.sin(this.t*5.1)*.010; v.y+=Math.sin(this.t*3.7)*.008; v.z+=.012; } return v; } }
export const MOVES={ mrt:Hook, noodle:Carry, fruit:Rap, office:Stroke, boss:Mist };
// what the glasses look like, kept on this side too : 0 clear .. 1 white, in the same cells the finger wipes
export class Veil{ constructor(){ this.w=12; this.h=20; this.a=new Float32Array(240); this.g=new Float32Array(240); }
  shape(asp){ if(this.asp===asp)return; this.asp=asp; for(let j=0;j<20;j++)for(let i=0;i<12;i++){ const x=(i+.5)/12-.5,y=((j+.5)/20-.5)/asp*.62,q=clamp((Math.hypot(x,y)-.12)/.50); this.g[j*12+i]=1.0*(.55+1.3*q*q*(3-2*q)); } }
  fill(v){ this.a.fill(v); } mul(k){ for(let i=0;i<240;i++)this.a[i]*=k; } puff(p){ for(let i=0;i<240;i++)this.a[i]=lerp(this.a[i],1,clamp(p)); }
  step(dt,rate){ const a=this.a,g=this.g; for(let i=0;i<240;i++)a[i]+=(1-a[i])*clamp(dt*rate*g[i]*1.12); }
  // how well one can see round a point (x,y from the bottom left)
  at(x,y,r=.085){ let n=0,s=0; for(let j=0;j<20;j++)for(let i=0;i<12;i++){ if(Math.hypot((i+.5)/12-x,((j+.5)/20-y)/this.asp)<r){ n++; s+=1-smooth(.06,.62,this.a[j*12+i]); } } return n?s/n:0; } }
