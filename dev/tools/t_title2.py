from play import *
from PIL import Image
import sys
W0,H0=int(sys.argv[1]) if len(sys.argv)>1 else 390,int(sys.argv[2]) if len(sys.argv)>2 else 760
def st(pg,pump):
    ims=[]
    pg.evaluate('()=>{window.__skip=1}')
    def shot(): pg.evaluate('()=>{window.__skip=0}'); pump(1,8); pg.wait_for_timeout(80); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate('()=>{window.__skip=1}')
    pump(40,33.3,4); shot()
    pg.mouse.move(40,330); pg.mouse.down()
    for i in range(1,30): pg.mouse.move(40+ (i%10)*34 if (i//10)%2==0 else W0-40-(i%10)*34,330+i*7); pump(1)
    pg.mouse.up(); pump(8); shot(); pump(70,33.3,4); shot()
    b=pg.evaluate("()=>__W.proj(__W.targets[1].p)"); pg.mouse.move(b[0]*W0,b[1]*H0); pg.mouse.down(); pg.wait_for_timeout(160); pump(24); shot(); pump(20); pg.mouse.up(); pump(10); shot()
    for i in range(20): pump(3); pg.wait_for_timeout(60)
    pg.wait_for_timeout(700); pump(30); shot(); pump(60,33.3,6); shot()
    w,h=ims[0].size; W=Image.new('RGB',(w*len(ims),h)); [W.paste(x,(i*w,0)) for i,x in enumerate(ims)]; W.save('/home/claude/game/prev/title2.jpg',quality=86)
run(st,w=W0,h=H0,dpr=1.0,port=8197)
