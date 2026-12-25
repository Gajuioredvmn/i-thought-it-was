# every place as the player sees it : foggy, then wiped clean. t_logic.py out w h ids...
from play import *
import sys
from PIL import Image
out=sys.argv[1]; w,h=int(sys.argv[2]),int(sys.argv[3]); ids=[int(a) for a in sys.argv[4:]]
def st(pg,pump):
    ims=[]
    for i in ids:
        pg.evaluate("""async(i)=>{ window.__skip=1; const g=__game,W=g.W,d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); g.save.taught=true; for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#pa'])document.querySelector(q).hidden=true; W.setStage(d,340,1); W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(.95); g.UI.hud.set(d.id); }""",i); pump(6,33.3,6)
        for cl in (0,1):
            pg.evaluate("(c)=>{ __W.lens.U.clean.value=c; window.__skip=0; }",cl); pump(2,16); pg.wait_for_timeout(40); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate("()=>{window.__skip=1}")
        pg.evaluate("()=>{ __W.lens.U.clean.value=0; }"); print(i,flush=True)
    a,b=ims[0].size; W=Image.new('RGB',(a*len(ims),b)); [W.paste(x,(k*a,0)) for k,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=90)
run(st,w=w,h=h,dpr=1.0,port=8311)
