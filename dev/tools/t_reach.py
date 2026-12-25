from play import *
import sys
from PIL import Image
out=sys.argv[1]; ids=[tuple(map(int,a.split(':'))) for a in sys.argv[2:]]  # stage:target
def st(pg,pump):
    ims=[]
    for (i,t) in ids:
        pg.evaluate("async([i,t])=>{ window.__skip=1; const g=__game; const d=g.STAGES[i]; await g.W.prepare(d); g.go(async()=>{}); for(const q of['#menu','#prompt','#sub','#ring','#noren'])document.querySelector(q).hidden=true; const W=g.W; W.setStage(d,5); W.mode='play'; W.over=false; W.heatMul=0; for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';a.a.lean.t=(W.targets[t].p.x>0?-1:1)*.2;a.a.bend.t=0;a.a.nod.t=0;} }",[i,t]); pump(30,33.3,30)
        for fr in(9,22):
            pg.evaluate("([t,first])=>{ const W=__W; window.__skip=1; if(first){const [x,y]=W.proj(W.targets[t].p); W.touchHold(x,1-y);} }",[t,fr==9]); pump(fr,33.3,fr); info=pg.evaluate("()=>{window.__skip=0; const W=__W; W.lens.U.clean.value=1; W.lens.U.tdark.value=0; W.over=false; return [W.s,W.near,W.cl&&W.cl.bone,W.tgt&&W.tgt.type,W.ph,W.charge]}"); pump(1); print(i,t,info); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
    w,h=ims[0].size; W=Image.new('RGB',(w*len(ims),h)); [W.paste(x,(i*w,0)) for i,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=330,h=640,dpr=1.0,port=8171)
