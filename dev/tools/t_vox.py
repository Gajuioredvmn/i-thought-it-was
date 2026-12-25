# the awkward cases : reading button, album, pause in the middle of a line, sound off, no voice files at all
from live import *
import live
SET="""async([i,key,v])=>{ const g=__game,W=g.W; g.save.taught=true; if(key){ if(v)g.save.clips[key]={n:1,v:v-1,r:[]}; else delete g.save.clips[key]; } const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#pa'])document.querySelector(q).hidden=true; W.setStage(d,300,2); W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; g.UI.hud.set(d.id); }"""
ARR="""()=>{ const W=__W,g=__game,a=W.actors[0]; for(const x of W.actors){x.gen=null;x.eyesOpen=false;x.look='away';} const p=a.c.headWorld().add({x:0,y:0,z:.10}); W.arm.tip.copy(p); W.arm.dir.set(.3,.1,.94).normalize(); W.s=1; W.over=true; g.go(()=>g.arrest({a,bone:'head',at:0,d:-.001,tag:'x'})); }"""
lv=lambda x,sr,a,b:20*np.log10(np.sqrt((x[int(a*sr):int(b*sr)]**2).mean())+1e-6)
def news(pg,mx=20):
    t0=time.time()
    while pg.evaluate("()=>document.querySelector('#news').hidden") and time.time()-t0<mx: pg.wait_for_timeout(60)
    return round(time.time()-t0,1)
def A(pg):
    pg.wait_for_timeout(2500); pg.evaluate(SET,[0,'mrt-ring',0]); pg.evaluate(ARR); print('paper after',news(pg)); pg.wait_for_timeout(3500); B="()=>[document.querySelector('.aloud span').textContent,document.querySelector('.aloud').className]"; print('reading',pg.evaluate(B)); tape(pg); pg.click('.aloud'); pg.wait_for_timeout(1500); x,sr,v=tape(pg); print('stopped',pg.evaluate(B),'level after .5s',round(float(lv(x,sr,.5,1.4)),1),v)
    pg.click('.aloud'); pg.wait_for_timeout(2500); x,sr,v=tape(pg); print('again',pg.evaluate(B),round(float(lv(x,sr,.6,2.3)),1),[q[0] for q in v])
    pg.click('#news .alt'); pg.wait_for_timeout(300); x,sr,_=tape(pg); pg.wait_for_timeout(1200); x,sr,v=tape(pg); print('album open, silent',round(float(lv(x,sr,.2,1.1)),1),v); pg.click('.clip:not(.no)'); pg.wait_for_timeout(2600); x,sr,v=tape(pg); print('clipping reads',[q[0] for q in v],round(float(lv(x,sr,.6,2.4)),1)); pg.click('#news .go'); pg.wait_for_timeout(700); pg.click('.bookbar .go'); pg.wait_for_timeout(500); x,sr,v=tape(pg); print('closed',v)
    # a second time the same story : only grandpa's own line
    pg.evaluate(SET,[0,None,0]); pg.evaluate("()=>{ __game.save.clips['mrt-ring']={n:5,v:2,r:[0,1,2]}; }"); pg.evaluate(ARR); print('third time, paper after',news(pg)); tape(pg); pg.wait_for_timeout(3500); x,sr,v=tape(pg); print('short reading',[q[0] for q in v]); pg.click('#news .go'); pg.wait_for_timeout(300)
    # pause while he talks
    pg.evaluate(SET,[2,None,0]); tape(pg); pg.evaluate("()=>{ __W.ev.push(['line',['手指濕了，越擦越花',1]]); }"); pg.wait_for_timeout(700); pg.evaluate("()=>document.querySelector('#btnPause').click()"); pg.wait_for_timeout(1500); s0=pg.evaluate("async()=>{const a=await import('./js/audio.js');return [a.context().state,a.context().currentTime];}"); pg.wait_for_timeout(400); s1=pg.evaluate("async()=>{const a=await import('./js/audio.js');return [a.context().state,a.context().currentTime];}"); pg.evaluate("()=>document.querySelector('[data-act=resume]').click()"); pg.wait_for_timeout(1800); x,sr,v=tape(pg); print('pause',s0,s1,'recorded',round(len(x)/sr,1),'s')

def B(pg):
    pg.evaluate("async()=>{const a=await import('./js/audio.js');a.setOn(false);}"); pg.wait_for_timeout(2500); pg.evaluate(SET,[0,'mrt-ring',0]); pg.evaluate(ARR); print('sound off, paper after',news(pg)); x,sr,v=tape(pg); print('level',round(float(lv(x,sr,1,5)),1),'asked',len(v)); pg.wait_for_timeout(1500); print(pg.evaluate("()=>document.querySelector('.aloud').className"))
def C(pg):
    pg.wait_for_timeout(2500); pg.evaluate(SET,[0,'mrt-ring',0]); pg.evaluate(ARR); print('no files, paper after',news(pg)); x,sr,v=tape(pg); print('level',round(float(lv(x,sr,1,5)),1),[q[:2] for q in v][:5]); pg.wait_for_timeout(1500); print(pg.evaluate("()=>document.querySelector('.aloud').className")); pg.evaluate("()=>{ document.querySelector('#news .go').click(); }"); pg.wait_for_timeout(6000); print('mode',pg.evaluate("()=>__W.mode"))
w=sys.argv[1]
if w=='A': live.live(A)
if w=='B': live.live(B)
if w=='C':
    import shutil; shutil.rmtree('/tmp/nov',ignore_errors=True); shutil.copytree('/home/claude/game/src','/tmp/nov',ignore=shutil.ignore_patterns('v_*.mp3','voice.json')); live.live(C,root='/tmp/nov')
