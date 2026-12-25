# the last stroke : the cat lets go of the ticket ; and the egg on its way into the bowl. t_ticket.py out
from play import *
import sys
from PIL import Image
out=sys.argv[1]
def st(pg,pump):
    rows=[]
    for i,frames,ph in ((3,[1,8,18,30,45,60,66],2),(3,[1,2,3,4,5,6,7],0),):
        ims=[]; pg.evaluate("""async([i,ph])=>{ window.__skip=1; const g=__game,W=g.W,d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); g.save.taught=true; for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#pa','#card'])document.querySelector(q).hidden=true; W.later=[]; W.blk=null; W.setStage(d,340,ph); W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; g.UI.hud.set(d.id); g.UI.hud.lamps(ph); }""",[i,ph]); pump(4,33.3,4)
        pg.evaluate("()=>{ const W=__W; for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';} W.lens.U.clean.value=1; const T=W.targets.find(t=>t.live!==false); const [x,y]=W.proj(T.q||T.p); W.touchHold(x,1-y); }"); n=0
        while pg.evaluate("()=>__W.ph")==ph and n<120: pump(1,33.3); pg.evaluate("()=>{__W.lens.U.clean.value=1}"); n+=1
        k=0
        for f in frames:
            while k<f: pump(1,33.3); k+=1
            pg.evaluate("()=>{__W.lens.U.clean.value=1; window.__skip=0}"); pump(1,1); pg.wait_for_timeout(30); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate("()=>{window.__skip=1}")
        rows.append(ims); print(i,'ok',n,flush=True)
    a,b=rows[0][0].size; W=Image.new('RGB',(a*7,b*len(rows))); [W.paste(x,(k*a,r*b)) for r,R in enumerate(rows) for k,x in enumerate(R)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=330,h=650,dpr=1.0,port=8313)
