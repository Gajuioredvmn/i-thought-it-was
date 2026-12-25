from play import *
from PIL import Image
import time
W0,H0=390,664
def st(pg,pump):
    ims=[]
    def shot(w=60):
        pg.evaluate('()=>{window.__skip=0}'); pump(2,12); pg.wait_for_timeout(w); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB').resize((312,608))); pg.evaluate('()=>{window.__skip=1}')
    def wipe(y0,n=3):
        pg.mouse.move(40,y0); pg.mouse.down()
        for k in range(1,n*9): pg.mouse.move(40+(k%9)*39 if (k//9)%2==0 else 352-(k%9)*39,y0+k*7)
        pg.mouse.up()
    pg.evaluate('()=>{window.__skip=1; __game.save.taught=false; __game.stage(0);}')
    for i in range(10): pump(3); pg.wait_for_timeout(90)
    pg.wait_for_timeout(700); pump(92,33.3,6)
    pg.evaluate('()=>{window.__skip=0}'); wipe(200,3); pump(3); wipe(330,3); pump(8); shot()
    pump(60,33.3,6); shot(500); pump(110,33.3,6); shot(); pump(40,33.3,6); shot()
    def grab():
        p=pg.evaluate("()=>{const T=__W.targets.find(t=>t.live!==false);return __W.proj(T.q)}"); pg.mouse.move(p[0]*W0,p[1]*H0); pg.mouse.down(); pg.wait_for_timeout(130)
    for k in range(40):
        if not pg.evaluate("()=>__W.actors.some(a=>a.watching)||!!__W.blk"): break
        pump(4,33.3,4)
    grab(); 
    for k in range(40):
        pump(1); 
        if pg.evaluate("()=>__W.touching&&__W.charge>.5"): break
    shot()
    for k in range(40):
        pump(1)
        if pg.evaluate("()=>__W.ph>=1"): break
    pump(4); shot(); pg.mouse.up(); pump(40); shot(); 
    pg.evaluate("()=>{__W.rt=__W.rT*.80}"); pump(2); shot()
    pg.evaluate("()=>{__W.ph=3;__W.score=[{blind:1,quick:1},{blind:1},{quick:1}];__game.go(__game.cleared3)}"); 
    for i in range(24): pump(6,33.3,6); pg.wait_for_timeout(70)
    pg.wait_for_timeout(2500); shot(400)
    w,h=312,608; c=5; W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save('/home/claude/game/prev/ui.jpg',quality=87)
run(st,w=W0,h=H0,dpr=1.0,port=8241)
