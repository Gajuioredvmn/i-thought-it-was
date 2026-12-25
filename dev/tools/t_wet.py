# the finger gets wet : swipe with real pointer moves and look at the ring
from play import *
from PIL import Image
import sys
W0,H0=390,760; stg=int(sys.argv[1]) if len(sys.argv)>1 else 1; ph=int(sys.argv[2]) if len(sys.argv)>2 else 1
def st(pg,pump):
    ims=[]; pg.set_default_timeout(8000)
    def shot(): pump(1,8); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
    pg.evaluate("async([i,ph])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren'])document.querySelector(q).hidden=true; W.setStage(d,44+i,ph); W.noClock=true; W.mode='play'; W.over=false; W.lens.U.dsharp.value=.36; W.lens.U.fogAmt.value=.16; W.lens.U.tdark.value=0; W.lens.fill(1); g.UI.hud.set(d.id); g.UI.hud.on(true); }",[stg,ph]); pump(10,33.3,10); pg.evaluate('()=>{window.__skip=0}'); pump(2)
    y=pg.evaluate("()=>{const W=__W;return W.proj(W.targets[0].q)[1]}")*H0; print('y',y)
    pg.mouse.move(30,y); pg.mouse.down(); x=30; n=0
    while x<360:
        x+=9; n+=1; pg.mouse.move(x,y+4*((n%7)-3)); pump(1,16)
        if n in(8,18,24): shot()
    pump(3,16); shot(); pg.mouse.up(); pump(40,33.3); shot(); pump(60,33.3); shot()
    print(pg.evaluate("()=>document.querySelector('#sub').textContent"))
    w,h=ims[0].size; W=Image.new('RGB',(w*len(ims),h)); [W.paste(x,(i*w,0)) for i,x in enumerate(ims)]; W.resize((W.width*3//4,W.height*3//4)).save('/home/claude/game/prev/wet.jpg',quality=88)
run(st,w=W0,h=H0,dpr=1.0,port=8263)
