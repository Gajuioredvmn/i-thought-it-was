# the real mix, recorded while the game runs in real time : t_live.py outdir
from live import *
import os
D=sys.argv[1]; os.makedirs(D,exist_ok=True); ID=['mrt','noodle','fruit','office','boss']; want=sys.argv[2:]
SET="""async([i,key,v])=>{ const g=__game,W=g.W; g.save.taught=true; if(key){ if(v)g.save.clips[key]={n:1,v:v-1,r:[]}; else delete g.save.clips[key]; } const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#pa'])document.querySelector(q).hidden=true; W.setStage(d,300,2); W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; g.UI.hud.set(d.id); }"""
ARR="""(key)=>{ const W=__W,g=__game,a=W.actors[0]; for(const x of W.actors){x.gen=null;x.eyesOpen=false;x.look='away';} const hd=/ring|hair|egg|melon|wig|nose/.test(key); const p=hd?a.c.headWorld().add({x:0,y:0,z:.10}):a.c.toWorld(W.cam.position.clone().set(.02,.38,.14),'chest'); W.arm.tip.copy(p); W.arm.dir.set(.3,.1,.94).normalize(); W.s=1; W.over=true; g.go(()=>g.arrest({a,bone:hd?'head':'chest',at:0,d:-.001,tag:'x'})); }"""
def st(pg):
    pg.wait_for_timeout(3000); print('context',pg.evaluate("async()=>{const a=await import('./js/audio.js');return a.context()&&a.context().state;}"))
    def cap(name): x,sr,v=tape(pg,f'{D}/{name}.wav'); json.dump(v,open(f'{D}/{name}.json','w'),ensure_ascii=False); print(name,round(len(x)/sr,1),'s',len(v),'lines',flush=True)
    def scene(i,key,v,extra=9000,mx=22000):
        pg.evaluate(SET,[i,key,v]); pg.wait_for_timeout(200); tape(pg); pg.evaluate(ARR,key); t0=time.time()
        while pg.evaluate("()=>document.querySelector('#news').hidden") and time.time()-t0<mx/1000: pg.wait_for_timeout(100)
        t1=time.time()-t0; pg.wait_for_timeout(extra); print('   scene took',round(t1,1)); cap(f'{key}_{v}'); pg.evaluate("()=>{document.querySelector('#news .go').click();}"); pg.wait_for_timeout(300)
    J=want or ['mrt','noodle','fruit','office','boss','pa','play','stage']
    if 'mrt' in J: scene(0,'mrt-ring',0,24000)
    if 'noodle' in J: scene(1,'noodle-egg',0,1500)
    if 'fruit' in J: scene(2,'fruit-melon',2,1500)
    if 'office' in J: scene(3,'office-wig',0,1500)
    if 'boss' in J: scene(4,'boss-nose',0,1500); scene(4,'boss-nose',1,1500)
    if 'pa' in J:
        for i in range(5):
            pg.evaluate(SET,[i,None,0]); pg.wait_for_timeout(200); tape(pg); pg.evaluate("()=>{ __W.score=[{},{},{}]; __game.go(__game.cleared3); }"); pg.wait_for_timeout(16500); cap('pa_'+ID[i])
    if 'stage' in J:
        for i in (0,4): tape(pg); pg.evaluate("(i)=>{ document.querySelector('#pa').hidden=true; __game.stage(i); }",i); pg.wait_for_timeout(5200); pg.evaluate("()=>{__W.wiped=.6}"); pg.wait_for_timeout(9000); cap('stage_'+ID[i])
    if 'play' in J:
        import itertools
        for i in range(5):
            pg.evaluate(SET,[i,None,0]); pg.evaluate("async()=>{ const a=await import('./js/audio.js'); a.music('play'); a.musicVol(.34); a.setHeat(.5); }"); pg.wait_for_timeout(200); tape(pg)
            for t in pg.evaluate("async(id)=>{ const m=await import('./js/news.js'); return [m.MISS[id][0],m.NAP[1],m.MOVE[id][0],m.EXL[0][1],m.EXL[6][1]]; }",ID[i]): pg.evaluate("([t])=>{ __W.ev.push(['line',[t,1]]); }",[t]); pg.wait_for_timeout(2600)
            cap('play_'+ID[i])
live(st)
