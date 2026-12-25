# mouths while talking : every person, closed / half / open, on the faces they really speak with. t_talk.py out
from play import *
import sys
from PIL import Image
out=sys.argv[1]; JOBS=[(0,'rocker',['neutral','suspect','puzzled','grin','bliss']),(1,'twinA',['neutral','suspect','awake','happy','effort']),(1,'twinB',['neutral','puzzled','awake','happy','effort']),(2,'vendor',['stir','puzzled','awake','grin','sleep']),(3,'chief',['neutral','whisper','happy','puzzled','bliss']),(4,'boss',['neutral','suspect','bliss','awake','puzzled'])]
def st(pg,pump):
    rows=[]
    for i,n,F in JOBS:
        ims=[]; pg.evaluate("""async([i,n])=>{ window.__skip=1; const g=__game,W=g.W,d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#hud'])document.querySelector(q).hidden=true; W.setStage(d,300,2); W.noClock=true; W.mode='cine'; W.over=true; W.frozen=true; W.armVis=false; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=0; W.lens.U.clean.value=1; W.lens.U.frame.value=0; W.dreamF=false; for(const x of W.actors){x.gen=null;x.eyesOpen=true;x.look='player';for(const k in x.a)x.a[k].t=0;} }""",[i,n]); pump(6)
        for f in F:
            for t in (0,.5,1):
                pg.evaluate("""([n,f,t])=>{ const W=__W,a=W.actors.find(x=>x.c.name===n||x.name===n)||W.actors[0]; for(const x of W.actors)x.talk=0; a.face(f,40); a.eyesOpen=f!=='sleep'; window.__a=a; window.__t=t; const h=a.c.headWorld(),V=(x,y,z)=>W.cam.position.clone().set(x,y,z); W.cut={p:V(h.x+.05,h.y-.03,h.z+.62),l:V(h.x,h.y-.05,h.z+.05),f:27,r:0}; }""",[n,f,t])
                for _ in range(7): pg.evaluate('()=>{__a.talk=__t}'); pump(1)
                pg.evaluate('()=>{window.__skip=0;__a.talk=__t}'); pump(1,8); pg.wait_for_timeout(15); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate('()=>{window.__skip=1}')
        rows.append(ims); print(n,flush=True)
    w,h=rows[0][0].size; W=Image.new('RGB',(w*15,h*len(rows)))
    for r,ims in enumerate(rows):
        for c,x in enumerate(ims): W.paste(x,(c*w,r*h))
    W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=150,h=190,dpr=1.0,port=8294)
