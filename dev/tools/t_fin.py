from play import *
from PIL import Image
def st(pg,pump):
    ims=[]
    def shot(): 
        pg.evaluate('()=>{window.__skip=0}'); pump(2,16); pg.wait_for_timeout(60); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate('()=>{window.__skip=1}')
    pg.evaluate("async()=>{ await __game.W.prepare(__game.FINALE); __game.finale(); }"); 
    for i in range(12): pump(2); pg.wait_for_timeout(120)
    pg.wait_for_timeout(700); pump(30,33.3,6); shot(); pump(70,33.3,6); shot()
    pg.evaluate("()=>{ const W=__W; const [x,y]=W.proj(W.btnTip()); W.touchHold(x,1-y); }"); pump(22,33.3,6); shot(); 
    for n in (18,26,34,40,60,34,14,40,50,40,60): pump(n,33.3,6); shot()
    pg.evaluate('()=>{window.__skip=0}'); 
    for i in range(70): pump(1)
    pg.wait_for_timeout(1200); shot()
    w,h=ims[0].size; c=8; W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save('/home/claude/game/prev/fin.jpg',quality=86)
run(st,w=330,h=640,dpr=1.0,port=8191)
