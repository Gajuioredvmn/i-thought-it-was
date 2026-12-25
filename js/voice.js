// Recorded voices. One pack of small mp3 clips per place ; the index says where each line sits in its pack.
// A line is looked up by who says it and by the very words on the screen, so a line without a clip simply falls back to the old mumbling.
import * as AU from './audio.js';
const DB={packs:[],clips:{}}, PK={}, BUF=new Map(); let seq=0; const LIVE=new Set();
const dec=()=>{ const r=AU.context(); return r&&r.state==='running'?r:null; };
export async function index(){ try{ const r=await fetch('a/voice.json'); if(!r.ok)return false; const d=await r.json(); DB.packs=d.packs; DB.clips=d.clips; return true; }catch(e){ return false; } }
export const has=(who,t)=>!!DB.clips[who+'|'+t];
export const secs=(who,t)=>{ const c=DB.clips[who+'|'+t]; return c?c[3]/1000:0; };
// packs are fetched once, whoever asks first
export function need(...names){ return Promise.all(names.map(n=>{ if(!DB.packs.includes(n))return null; return PK[n]||(PK[n]={p:fetch('a/v_'+n+'.mp3').then(r=>{ if(!r.ok)throw new Error(r.status); return r.arrayBuffer(); }).then(b=>{ PK[n].b=b; return true; }).catch(()=>{ delete PK[n]; return false; })}).p; })); }
// one clip : bytes -> sound, plus how loud it is thirty times a second (that moves the mouth)
async function clip(key){ if(BUF.has(key)){ const b=BUF.get(key); BUF.delete(key); BUF.set(key,b); return b; } const c=DB.clips[key]; if(!c)return null; const pk=DB.packs[c[0]]; if(!PK[pk]||!PK[pk].b){ await need(pk); if(!PK[pk]||!PK[pk].b)return null; } const ac=AU.context(); if(!ac)return null; const raw=PK[pk].b.slice(c[1],c[1]+c[2]); const b=await new Promise((ok,no)=>{ const p=ac.decodeAudioData(raw,ok,no); if(p&&p.catch)p.catch(no); }); const d=b.getChannelData(0),n=Math.round(b.sampleRate/30),env=new Float32Array(Math.ceil(d.length/n)); let mx=.0001; for(let i=0;i<env.length;i++){ let s=0,k=0; for(let j=i*n;j<Math.min(d.length,(i+1)*n);j+=4){s+=d[j]*d[j];k++;} env[i]=Math.sqrt(s/Math.max(1,k)); mx=Math.max(mx,env[i]); } for(let i=0;i<env.length;i++)env[i]=Math.min(1,Math.pow(env[i]/mx,.75)*1.12); const o={b,env}; BUF.set(key,o); let T=0; for(const q of BUF.values())T+=q.b.duration; for(const k of[...BUF.keys()]){ if(T<=70||k===key)break; T-=BUF.get(k).b.duration; BUF.delete(k); } /* a minute or so is kept ready */ return o; }
export const warm=(who,...ts)=>{ for(const t of ts)if(has(who,t))clip(who+'|'+t).catch(()=>{}); };
// say it. o : at (left/right -1..1), room (how much of the place is heard), delay, vol, actor (whose mouth moves), keep (do not cut the others), ch (channel), end (called when it is over, not when it is cut off), rate
// gives back how long it lasts, in seconds ; 0 = there is no such clip
export function speak(who,t,o={}){ const key=who+'|'+t,c=DB.clips[key]; if(window.__vox)window.__vox.push([key,c?1:0]); if(!c||!AU.isOn())return 0; const ac=dec(),pk=DB.packs[c[0]]; if(!ac)return 0; if(!PK[pk]||!PK[pk].b){ need(pk); return 0; } if(!o.keep)hush(o.ch||'v'); const dl=o.delay||0,T=c[3]/1000+dl; const L={id:++seq,ch:o.ch||'v',who,dead:false,actor:o.actor}; LIVE.add(L); const t0=ac.currentTime;
  clip(key).then(q=>{ if(L.dead||!q){ LIVE.delete(L); if(!L.dead&&o.end)o.end(); return; } const s=ac.createBufferSource(),g=ac.createGain(); s.buffer=q.b; if(o.rate)s.playbackRate.value=o.rate; g.gain.value=o.vol??1; s.connect(g); let out=g; if(o.at&&ac.createStereoPanner){ const p=ac.createStereoPanner(); p.pan.value=Math.max(-.8,Math.min(.8,o.at)); g.connect(p); out=p; } AU.voiceIn(out,o.room??.12); const st=Math.max(ac.currentTime+.005,t0+dl); s.start(st); L.s=s;L.g=g;L.t=st;L.env=q.env; if(!o.soft)AU.duck(L.id,true); s.onended=()=>{ end(L); if(!L.dead&&o.end)o.end(); }; }).catch(()=>LIVE.delete(L)); return T; }
function end(L){ LIVE.delete(L); AU.duck(L.id,false); if(L.actor)L.actor.talk=0; }
export function hush(ch){ const ac=AU.context(); for(const L of[...LIVE]){ if(ch&&L.ch!==ch)continue; L.dead=true; if(L.s){ const t=ac.currentTime; L.g.gain.cancelScheduledValues(t); L.g.gain.setTargetAtTime(0,t,.022); try{L.s.stop(t+.12);}catch(e){} } end(L); } }
export const talking=ch=>{ for(const L of LIVE)if(!ch||L.ch===ch)return true; return false; };
// called every frame : mouths follow the sound
export function step(){ const ac=AU.context(); if(!ac)return; for(const L of LIVE){ if(!L.actor||!L.env)continue; const i=(ac.currentTime-L.t)*30; L.actor.talk=i<0||i>=L.env.length?0:L.env[i|0]; } }
