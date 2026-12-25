# one sharp picture for each spoken line : t_faces.py outdir w h dpr
from play import *
import sys,os
from PIL import Image
D=sys.argv[1]; w,h=int(sys.argv[2]),int(sys.argv[3]); dpr=float(sys.argv[4]); os.makedirs(D,exist_ok=True); ID=['mrt','noodle','fruit','office','boss']
JOBS=[('mrt-ring',0,['您到哪一站','終點站']),('noodle-egg',0,['痛','他夾的是我']),('fruit-melon',1,['還沒熟']),('office-wig',0,['今天天氣']),('boss-nose',1,['沒有聲音','……嗶。','……嗶、嗶']),('boss-nose',0,['通了'])]
only=sys.argv[5:] 
def st(pg,pump):
    def snap(n): pg.evaluate('()=>{window.__skip=0}'); pump(1,8); pg.wait_for_timeout(30); pg.screenshot(path=f'{D}/{n}.png'); pg.evaluate('()=>{window.__skip=1}'); print(n,flush=True)
    for key,v,words in JOBS:
        if only and key not in only: continue
        i=ID.index(key.split('-')[0])
        pg.evaluate("""async([i,key,v])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; if(v)g.save.clips[key]={n:1,v:v-1}; else delete g.save.clips[key]; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news'])document.querySelector(q).hidden=true; for(let k=0;k<200;k++){ W.setStage(d,300+k*7,2); const h=i===1?W.actors[1].home.x+W.actors[0].home.x:W.actors[0].home.x; if(Math.abs(h)<.05||i===1)break; } W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(.9); g.UI.hud.set(d.id); }""",[i,key,v]); pump(14,33.3,14)
        pg.evaluate("()=>{ const W=__W; for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';} const p=W.pr.things.filter(t=>t.kind==='man'&&t.live!==false).pop().q; const [x,y]=W.proj(p); W.touchHold(x,1-y); }"); n=0
        while pg.evaluate("()=>__W.mode")=='play' and n<60: pump(1); n+=1
        seen=set(); T=0
        while T<16 and pg.evaluate("()=>document.querySelector('#news').hidden"):
            pump(2,33.3,2); T+=.066; t=pg.evaluate("()=>{const a=document.querySelector('.ans'),s=document.querySelector('#sub');return (a?a.textContent:'')+(s.hidden?'':s.textContent);}")
            for q in words:
                if q in t and q not in seen: seen.add(q); pump(8,33.3,4); pg.evaluate("(q)=>{ if(document.querySelector('.ans')) for(const a of __W.actors) if(a.name)a.talk=0; }",q); snap(f"{key}_{v}_{words.index(q)}")
        pg.wait_for_timeout(1300)
        if key=='mrt-ring': snap('paper')
        pg.evaluate("()=>{document.querySelector('#news').hidden=true}")
    if not only:
        for i,n in((0,'pa_mrt'),(1,'pa_noodle'),(4,'pa_boss')):
            pg.evaluate("""async(i)=>{ window.__skip=1; const g=__game,W=g.W,d=g.STAGES[i]; await W.prepare(d); g._cur(i); W.setStage(d,340,2); W.noClock=true; W.mode='play'; W.lens.U.fogAmt.value=.16; W.score=[{},{},{}]; W.ph=3; g.go(g.cleared3); }""",i); k=0
            while k<400 and pg.evaluate("()=>document.querySelector('#pa').hidden"): pump(2,33.3,2); k+=1
            pg.wait_for_timeout(2600); snap(n); pg.evaluate("()=>{document.querySelector('#pa').hidden=true}")
        pg.evaluate("()=>{ window.__p=__game.UI.noren('下午買瓜','r3',async()=>{},2); }"); pg.wait_for_timeout(1400); pg.screenshot(path=f'{D}/list.png')
run(st,w=w,h=h,dpr=dpr,port=8293)
