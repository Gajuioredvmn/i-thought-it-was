# the list and the end-of-stage panel on small and large screens
from play import *
from PIL import Image
ims=[]
for k,(w,h) in enumerate(((320,568),(360,640),(412,915),(768,1024),(1280,800))):
    def st(pg,pump):
        pg.evaluate("()=>{window.__skip=1; document.querySelector('#menu').hidden=true; window.__p=__game.UI.noren('傍晚洽公','r1',async()=>{},3);}"); pg.wait_for_timeout(1350); pg.screenshot(path='/home/claude/game/prev/_a.png')
        pg.evaluate("""async()=>{ const m=await import('./js/news.js'); document.querySelector('#noren').hidden=true; const [a,b,c]=m.PA.boss; __game.UI.pa(a,b,[['視力','1.8'],['盲抓','2 次'],['瞌睡','0 次']],c,()=>{}); }"""); pg.wait_for_timeout(2600); pg.screenshot(path='/home/claude/game/prev/_b.png')
    run(st,w=w,h=h,dpr=1.0,port=8310+k)
    for f in 'ab': im=Image.open(f'/home/claude/game/prev/_{f}.png').convert('RGB'); s=560/im.height; ims.append(im.resize((int(im.width*s),560)))
W=Image.new('RGB',(sum(i.width for i in ims),560)); x=0
for i in ims: W.paste(i,(x,0)); x+=i.width
W.save('/home/claude/game/prev/sizes.jpg',quality=88); print(W.size)
