# hand on things right beside somebody, truth view, both sides
from play import *
from PIL import Image
import sys
def st(pg,pump):
    ims=[]
    for stg,want in((4,'+'),(4,'-')):
        ok=pg.evaluate("""async([i,w])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren'])document.querySelector(q).hidden=true; for(let k=0;k<60;k++){ W.setStage(d,100+k*7,2); const h=W.actors[0].home.x; const T=W.pr.things.find(t=>t.kind!=='man'&&t.live!==false&&(i===2?(t.kind==='real'&&Math.abs(t.x-h)<.30&&(w==='-'?t.x<h:t.x>h)):(w==='0'?Math.abs(h)<.02&&t.kind==='decoy':w==='-'?h<-.1&&Math.abs(t.x)<.02:h>.1&&Math.abs(t.x)<.02))); if(T){ window.__T=T; W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.dsharp.value=.36; W.lens.U.fogAmt.value=.16; W.lens.U.tdark.value=0; W.lens.U.clean.value=1; for(const a of W.actors)a.gen=null; g.UI.hud.on(false); return [h,T.x,T.name]; } } return null; }""",[stg,want]); print(stg,want,ok)
        if not ok: continue
        pump(8,33.3,8)
        pg.evaluate("()=>{const W=__W,T=window.__T,[x,y]=W.proj(T.q||T.p); W.touchHold(x,1-y);}")
        for k in range(3):
            pump([7,8,4][k],33.3,8); pg.evaluate("()=>{window.__skip=0;__W.lens.U.clean.value=1;__game.UI.prompt();}"); pump(1,8); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate("()=>{window.__skip=1}")
            print('  s',pg.evaluate("()=>[__W.s.toFixed(2),__W.cl.d.toFixed(3),__W.cl.bone,__W.mode,__W.over,__W.charge.toFixed(2)]"))
    w,h=ims[0].size; c=8; W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save('/home/claude/game/prev/near.jpg',quality=88)
run(st,w=248,h=480,dpr=1.0,port=8266)
