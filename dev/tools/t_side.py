# wrong grab when the person sits at the far left / far right : t_side.py out stage:sign ...
from play import *
import sys
from PIL import Image
out=sys.argv[1]; jobs=[(int(a.split(':')[0]),int(a.split(':')[1])) for a in sys.argv[2:]]
def st(pg,pump):
    rows=[]
    for i,sg in jobs:
        ims=[]
        h=pg.evaluate("""async([i,sg])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news'])document.querySelector(q).hidden=true; for(let k=0;k<200;k++){ W.setStage(d,300+k*7,2); const h=i===1?W.actors[1].home.x+W.actors[0].home.x:W.actors[0].home.x; if(sg===0?Math.abs(h)<.05:h*sg>.08)break; } W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(.9); g.UI.hud.set(d.id); return W.actors.map(a=>a.home.x.toFixed(2)); }""",[i,sg]); pump(14,33.3,14)
        k=pg.evaluate("()=>{ const W=__W; for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';} const T=W.pr.things.filter(t=>t.kind==='man'&&t.live!==false).pop(); const [x,y]=W.proj(T.q); W.touchHold(x,1-y); return W.tgt&&W.tgt.type; }")
        n=0
        while pg.evaluate("()=>__W.mode")=='play' and n<60: pump(1); n+=1
        print(i,sg,h,k,'hit after',n,pg.evaluate("()=>[__W.cl&&__W.cl.bone,__W.cl&&__W.cl.tag]"),flush=True)
        T=0
        for t in(.55,1.05,2.0,3.0,3.9,4.9):
            m=int(round((t-T)*30)); T=t; pg.evaluate('()=>{window.__skip=1}')
            while m>0: q=min(6,m); pump(q,33.3,q); m-=q
            pg.evaluate('()=>{window.__skip=0}'); pump(2,16); pg.wait_for_timeout(20); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
        pg.evaluate('()=>{window.__skip=1}'); m=0
        while m<300 and pg.evaluate("()=>document.querySelector('#news').hidden"): pump(6,33.3,6); m+=6
        pg.wait_for_timeout(1200); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); rows.append(ims)
    w,h=rows[0][0].size; W=Image.new('RGB',(w*7,h*len(rows)))
    for r,ims in enumerate(rows):
        for c,x in enumerate(ims): W.paste(x,(c*w,r*h))
    W.save(f'/home/claude/game/prev/{out}.jpg',quality=86)
run(st,w=264,h=512,dpr=1.0,port=8277)
