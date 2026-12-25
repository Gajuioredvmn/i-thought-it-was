# the twenty excuses : t_skit.py out sign key...   frames: hand+words, later in the gesture, his answer, newspaper
from play import *
import sys
from PIL import Image
out=sys.argv[1]; sg=int(sys.argv[2]); keys=sys.argv[3:]; IDX={'mrt':0,'noodle':1,'fruit':2,'office':3,'boss':4}
def st(pg,pump):
    rows=[]
    for k in keys:
        i=IDX[k.split('-')[0]]; ims=[]
        pg.evaluate("""async([i,sg,k])=>{ window.__skip=1; window.__ex=k; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news'])document.querySelector(q).hidden=true; for(let n=0;n<300;n++){ W.setStage(d,300+n*7,2); const T=W.targets.find(t=>t.live!==false); if(sg===0||(W.sideFor(T.p.x)*sg>0))break; } W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(.9); g.UI.hud.set(d.id); }""",[i,sg,k]); pump(14,33.3,14)
        pg.evaluate("()=>{ const W=__W,g=__game; const T=W.targets.find(t=>t.live!==false); const [x,y]=W.proj(T.q||T.p); W.touchHold(x,1-y); W.s=.5; W.sync(.016); const a=W.actors[0]; a.eyesOpen=true; a.look='player'; g.go(()=>g.busted(a)); }")
        def to(cond,mx=200):
            n=0
            while n<mx and not pg.evaluate(cond): pump(1); n+=1
            return n
        def shot(): pg.evaluate('()=>{window.__skip=0}'); pump(1,16); pg.wait_for_timeout(20); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate('()=>{window.__skip=1}')
        to("()=>!document.querySelector('#sub').hidden"); pump(9,33.3,1); shot(); pump(18,33.3,1); shot(); to("()=>!!document.querySelector('.ans')"); pump(18,33.3,1); c=pg.evaluate("()=>[__W.cl.d.toFixed(3),__W.cl.bone]"); shot()
        to("()=>!document.querySelector('#news').hidden",400); pg.wait_for_timeout(1250); shot(); rows.append(ims); print(k,c,flush=True)
    w,h=rows[0][0].size; per=2; R=(len(rows)+per-1)//per; W=Image.new('RGB',(w*4*per,h*R))
    for r,ims in enumerate(rows):
        for c,x in enumerate(ims): W.paste(x,((r%per)*4*w+c*w,(r//per)*h))
    W.save(f'/home/claude/game/prev/{out}.jpg',quality=86)
run(st,w=420,h=800,dpr=1.0,port=8292)
