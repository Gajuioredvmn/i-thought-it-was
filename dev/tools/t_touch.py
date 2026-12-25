# grabs the wrong thing three times in every place, through real touches : what is said, what the paper prints, and that a tap hurries it along
from play import *
import sys
ids=[int(a) for a in sys.argv[1:]] or [0,1,2,3,4]
def st(pg,pump):
    W0,H0=240,440
    for i in ids:
        pg.evaluate("(i)=>{window.__skip=1; __game.save.taught=true; __game.stage(i,true);}",i)
        for n in range(3):
            for k in range(80):
                pump(6,33.3,6); pg.wait_for_timeout(25)
                if pg.evaluate("(i)=>document.querySelector('#noren').hidden&&__W.def.id===['mrt','noodle','fruit','office','boss'][i]&&__W.mode==='play'&&!__W.blk&&!__W.noClock",i): break
            words=[]; T=0; taps=0; hit=None
            for k in range(700):
                s=pg.evaluate("()=>{ const W=__W; W.rt=0; W.alertMul=0; const T=W.pr.things.filter(t=>t.kind==='man'&&t.live!==false).pop(); const q=T&&W.proj(T.q||T.p); const a=document.querySelector('.ans'),u=document.querySelector('#sub'); return {m:W.mode,h:!!W.hold,p:q,news:!document.querySelector('#news').hidden,t:(a?'人「'+a.textContent+'」':'')+(u.hidden?'':'公「'+u.textContent+'」')}; }")
                if s['t'] and (not words or words[-1]!=s['t']): words.append(s['t'])
                if s['news']: break
                if s['m']=='play' and not s['h'] and s['p']: pg.mouse.up(); pg.mouse.move(s['p'][0]*W0,s['p'][1]*H0); pg.mouse.down(); pg.wait_for_timeout(120)
                if s['m']=='cine':
                    if hit is None: hit=k; pg.mouse.up()
                    if n==2 and k==hit+12: pg.mouse.move(100,200); pg.mouse.down(); pg.wait_for_timeout(20); pg.mouse.up(); taps=1
                pump(3,16.7,3)
            pg.mouse.up(); r=pg.evaluate("()=>[document.querySelector('#news h1').textContent+' '+document.querySelector('#news h2').textContent,__log.length,!!__W.onPose,__W.armOv===null]")
            print(i,n,'秒',round((k-(hit or 0))*3*.0167,1),'tap' if taps else '',r,' / '.join(words),flush=True)
            pg.wait_for_timeout(200); pg.click('#news .go'); pump(6); pg.wait_for_timeout(700)
run(st,w=240,h=440,dpr=1.0,port=8301)
