# how every place opens : list on the curtain, his two thoughts, what he sees, the name, the task. then the end of the stage. t_intro.py out stages...
from play import *
import sys
from mover import AUTO
from PIL import Image
out=sys.argv[1]; ids=[int(a) for a in sys.argv[2:]]
def st(pg,pump):
    rows=[]; pg.evaluate("()=>{"+AUTO+"}"); pg.evaluate("()=>{window.__skip=1; __game.save.taught=true;}")
    for i in ids:
        ims=[]
        def shot(): pg.evaluate('()=>{window.__skip=0}'); pump(1,8); pg.wait_for_timeout(20); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate('()=>{window.__skip=1}')
        pg.evaluate("(i)=>{document.querySelector('#pa').hidden=true;__game.stage(i);}",i); pg.wait_for_timeout(100); pump(2); pg.wait_for_timeout(1500); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
        for _ in range(40):
            if pg.evaluate("()=>document.querySelector('#noren').classList.contains('open')"): break
            pg.wait_for_timeout(100); pump(1)
        pg.wait_for_timeout(700); last=''; T=0; wiped=False
        while T<22:
            pump(3,33.3,3); T+=.1; t=pg.evaluate("()=>{const q=s=>{const e=document.querySelector(s);return e&&!e.hidden?e.textContent:'';};return q('#sub')+'|'+q('#card')+'|'+q('#prompt');}")
            if t!=last and t!='||':
                last=t; pump(9,33.3,3); T+=.3; shot(); print(i,round(T,1),t,flush=True)
            if '擦掉' in t and not wiped: wiped=True; pg.evaluate("()=>{const W=__W; for(let k=0;k<6;k++)W.lens.stroke(.05,.30+k*.09,.95,.34+k*.09,.075); W.wiped=.5;}")
            if pg.evaluate("()=>__W.mode")=='play' and len(ims)>=6: break
        # three in a row
        for k in range(3):
            pg.evaluate("()=>{ const W=__W; for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';} }"); n=0
            pg.evaluate("()=>{ const W=__W; W.noClock=true; W.blk=null; const T=W.targets.find(t=>t.live!==false); const [x,y]=W.proj(T.q||T.p); W.touchHold(x,1-y); }")
            p0=pg.evaluate("()=>__W.ph")
            while pg.evaluate("()=>{__auto();return __W.ph}")==p0 and n<160: pump(1); n+=1
            if k<2: pump(34,33.3,6)
        n=0
        while n<260 and pg.evaluate("()=>!document.querySelector('.ans')"): pump(2); n+=2
        pump(8); shot(); n=0
        while n<260 and pg.evaluate("()=>document.querySelector('#pa').hidden"): pump(2); n+=2
        pg.wait_for_timeout(2400); shot(); rows.append(ims)
    w,h=rows[0][0].size; c=max(len(r) for r in rows); W=Image.new('RGB',(w*c,h*len(rows)))
    for r,ims in enumerate(rows):
        for k,x in enumerate(ims): W.paste(x,(k*w,r*h))
    W.save(f'/home/claude/game/prev/{out}.jpg',quality=86)
run(st,w=330,h=640,dpr=1.0,port=8299)
