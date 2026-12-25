# grandma's list on the curtain, step by step, then the end-of-stage panel : t_memo.py out w h
from play import *
import sys
from PIL import Image
out=sys.argv[1]; w,h=int(sys.argv[2]),int(sys.argv[3])
def st(pg,pump):
    ims=[]; pg.evaluate('()=>{window.__skip=1}')
    for i,(t,c) in enumerate((('早上搭車','r2'),('中午吃麵',''),('下午買瓜','r3'),('傍晚洽公','r1'),('晚上泡湯','r2'),('終於有床',''))):
        pg.evaluate("([t,c,i])=>{ document.querySelector('#menu').hidden=true; window.__p=__game.UI.noren(t,c,async()=>{},i); }",[t,c,i]); pg.wait_for_timeout(1350); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); 
        pg.wait_for_timeout(1600); pump(4); pg.wait_for_timeout(1000)
    W=Image.new('RGB',(ims[0].width*6,ims[0].height)); [W.paste(x,(k*x.width,0)) for k,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=w,h=h,dpr=1.0,port=8297)
