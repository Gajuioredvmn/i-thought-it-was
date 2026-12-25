from play import *
from PIL import Image
def st(pg,pump):
    P='/home/claude/game/prev/'; names=[]
    def shot(n): pg.screenshot(path=P+n+'.png'); names.append(n)
    def adv(sec,skip=True):
        n=max(1,int(sec*30)); 
        if skip: pg.evaluate('()=>{window.__skip=1}')
        pump(n-1 if n>1 else 1,33.3,2); pg.evaluate('()=>{window.__skip=0}'); pump(1)
    # 1 real press photo
    pg.evaluate("async()=>{ const g=__game; g.save.taught=true; g.stage(0,true);}"); pump(30); pg.wait_for_timeout(700); adv(2.2); pg.evaluate("()=>{const W=__W; W.lens.clear(1); W.lens.fogRate=0; __game.UI.prompt(); W.actors.forEach(a=>{a.gen=null;}); const a=W.actors[0],c=a.c,V=W.btn.position.constructor; const p=c.toWorld(new V(c.meta.dots[1][0],c.meta.dots[1][1],.13),'chest'); const [x,y]=W.proj(p); W.touchHold(x,1-y);}")
    k=0
    while pg.evaluate("()=>document.querySelector('#news').hidden") and k<110:
        k+=1; pg.evaluate("(s)=>{window.__skip=s}",1 if k<92 else 0); pump(2,33.3,1)
    pg.wait_for_timeout(1300); shot('e1')
    pg.evaluate("()=>document.querySelector('#news .alt').click()"); pg.wait_for_timeout(300); shot('e2')
    pg.evaluate("()=>document.querySelector('.bookbar .go').click()"); pg.wait_for_timeout(700); adv(1.0); pg.evaluate("()=>document.querySelector('#btnPause').click()"); pg.wait_for_timeout(200); shot('e3'); pg.evaluate("()=>document.querySelector('[data-act=resume]').click()")
    # ending
    pg.evaluate("async()=>{ const g=__game; await g.W.prepare(g.STAGES[5]); g.stage(5,true);}"); pump(30); pg.wait_for_timeout(700); adv(2.0); pg.evaluate("()=>{const W=__W; W.lens.clear(1); W.ph=3; W.tgt={type:'button'};W.hold=W.tgt;W.s=1;W.push=1; W.clock=31.4; W.minD=.012; W.ev.push(['press',3]);}"); adv(5.2); pg.wait_for_timeout(1500); pump(1); shot('e4'); pg.evaluate("()=>document.querySelector('#pa .go').click()"); adv(.6); adv(1.2); shot('e5'); k=0
    while pg.evaluate("()=>document.querySelector('#news').hidden") and k<100: k+=1; pg.evaluate("(s)=>{window.__skip=s}",1 if k<40 else 0); pump(2,33.3,1)
    pg.wait_for_timeout(1300); shot('e6'); pg.evaluate("()=>document.querySelector('#news .go').click()"); pg.wait_for_timeout(200); pump(40); shot('e7')
    ims=[Image.open(P+n+'.png').convert('RGB') for n in names]; w,h=ims[0].size; c=4; W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save(P+'end.jpg',quality=88)
run(st,w=412,h=840,dpr=1.0)
