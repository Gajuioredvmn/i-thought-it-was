# real newspapers after a wrong grab, sharp : t_news.py out stage:sign ...
from play import *
import sys
from PIL import Image
out=sys.argv[1]; KIND=sys.argv[2]; jobs=[(int(a.split(':')[0]),int(a.split(':')[1])) for a in sys.argv[3:]]
def st(pg,pump):
    ims=[]
    for i,sg in jobs:
        pg.evaluate("""async([i,sg])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news'])document.querySelector(q).hidden=true; for(let k=0;k<200;k++){ W.setStage(d,300+k*7,2); const h=i===1?W.actors[1].home.x+W.actors[0].home.x:W.actors[0].home.x; if(sg===0?Math.abs(h)<.05:h*sg>.08)break; } W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(.9); g.UI.hud.set(d.id); }""",[i,sg]); pump(14,33.3,14)
        pg.evaluate("(k)=>{ const W=__W,g=__game; if(k==='caught'){ const T=W.targets.find(t=>t.live!==false); const [x,y]=W.proj(T.q||T.p); W.touchHold(x,1-y); W.s=.35; W.sync(.016); const a=W.actors[0]; a.eyesOpen=true; a.look='player'; g.go(()=>g.busted(a)); } else g.go(g.faint); }",KIND)
        m=0
        while m<700 and pg.evaluate("()=>document.querySelector('#news').hidden"): pump(2,33.3,2); m+=2
        pg.wait_for_timeout(1300); pg.screenshot(path='/home/claude/game/prev/_t.png'); im=Image.open('/home/claude/game/prev/_t.png').convert('RGB'); ims.append(im.resize((im.width*5//8,im.height*5//8),Image.LANCZOS)); print(i,sg,m)
    w,h=ims[0].size; c=4; W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((k%c)*w,(k//c)*h)) for k,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=390,h=700,dpr=2.0,port=8283)
