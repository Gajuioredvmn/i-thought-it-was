from play import *
from PIL import Image
def st(pg,pump):
    ims=[]
    def shot(): pg.evaluate('()=>{window.__skip=0}'); pump(1,16); pg.wait_for_timeout(30); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB').resize((390,700),Image.LANCZOS)); pg.evaluate('()=>{window.__skip=1}')
    pg.evaluate("()=>{window.__skip=1; __game.save.taught=true; __game.finale();}")
    for i in range(80):
        pump(6,33.3,6); pg.wait_for_timeout(30)
        if pg.evaluate("()=>__W.mode==='play'&&__W.fin"): break
    pump(20); shot(); pg.evaluate("()=>{const W=__W,[x,y]=W.proj(W.btnTip()); W.touchHold(x,1-y);}"); 
    marks=[18.5,20.5]; T=0
    n=0
    while pg.evaluate("()=>document.querySelector('#news').hidden") and n<1500:
        pump(6,33.3,6); n+=6
        if marks and n/30>=marks[0]: marks.pop(0); shot()
    pg.wait_for_timeout(1300); shot(); print('news after',n/30,'s')
    w,h=ims[0].size; W=Image.new('RGB',(w*len(ims),h)); [W.paste(x,(k*w,0)) for k,x in enumerate(ims)]; W.resize((W.width*5//8,W.height*5//8),Image.LANCZOS).save('/home/claude/game/prev/endpaper.jpg',quality=88)
run(st,w=390,h=700,dpr=2.0,port=8287)
