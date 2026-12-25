# same moment seen through fog and wiped, for several stages : t_pair.py out ph stage...
from play import *
from PIL import Image
import sys
out=sys.argv[1]; ph=int(sys.argv[2]); EY_=sys.argv[3]; ids=[int(a) for a in sys.argv[4:]]
def st(pg,pump):
    ims=[]
    for i in ids:
        pg.evaluate("async([i,p])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren'])document.querySelector(q).hidden=true; W.setStage(d,31+i); W.ph=p; W.noClock=true; W.mode='play'; W.over=false; W.lens.U.dsharp.value=.36; W.lens.U.fogAmt.value=.16; W.lens.U.tdark.value=0; W.layout(); g.UI.hud.set(d.id); g.UI.hud.on(true); }",[i,ph]); pump(26,33.3,26)
        if EY_=='1': pg.evaluate('()=>{__W.fxEyes=1;}'); pump(8,33.3,8)
        for m in(0,1):
            pg.evaluate("(m)=>{ window.__skip=0; const W=__W; W.over=false; W.lens.U.clean.value=m; W.fxEyes=m?0:EYES; if(!m)W.lens.fill(.95); __game.UI.prompt(); __game.UI.shout(); }".replace("EYES",EY_),m); pump(1,8); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
        print(i,pg.evaluate("()=>__W.pr.things.filter(t=>t.live!==false).map(t=>{const [x,y]=__W.proj(t.q||t.p);return t.kind+':'+(t.name||'')+' '+x.toFixed(2)+','+y.toFixed(2)}).join(' | ')+' fair '+__W.fair()"))
    w,h=ims[0].size; W=Image.new('RGB',(w*len(ims),h)); [W.paste(x,(i*w,0)) for i,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=87)
run(st,w=330,h=640,dpr=1.0,port=8201)
