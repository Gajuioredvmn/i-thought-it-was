# really gets caught : keeps the hand out until somebody opens his eyes, through real touches
from play import *
def st(pg,pump):
    W0,H0=240,440
    for i in [int(a) for a in __import__('sys').argv[1:]] or range(5):
        pg.evaluate("(i)=>{window.__skip=1; __game.save.taught=true; __game.stage(i,true);}",i)
        for k in range(60):
            pump(6,33.3,6); pg.wait_for_timeout(25)
            if pg.evaluate("()=>__W.mode==='play'&&!__W.blk&&!__W.noClock"): break
        res=None
        for k in range(500):
            s=pg.evaluate("()=>{ const W=__W; W.def.hold=99; W.rt=0; if(W.def.id==='fruit')for(const m of W.pr.m)m.ripe=false; if(W.mv&&W.mv.said)W.mv.t=.5; const T=W.targets.find(t=>t.live!==false); const q=T&&W.proj(T.q||T.p); return {al:+W.alert.toFixed(2),s:+W.s.toFixed(2),mv:!!W.mv,ph:W.ph,blk:!!W.blk,m:W.mode,h:!!W.hold,p:q,news:!document.querySelector('#news').hidden,w:W.actors.some(a=>a.watching)}; }")
            if i==4 and k%25==0: print('   ',s)
            if s['news']: res=pg.evaluate("()=>document.querySelector('#news h1').textContent+' | '+document.querySelector('#news h2').textContent"); break
            if s['m']=='play' and not s['h'] and s['p'] and not s['w']: pg.mouse.up(); pg.mouse.move(s['p'][0]*W0,s['p'][1]*H0); pg.mouse.down(); pg.wait_for_timeout(120)
            pump(3,33.3,3)
        pg.mouse.up(); print(i,k,res,pg.evaluate("()=>[__W.armOv===null,__W.frozen,__log.length]"),flush=True)
        if res: pg.wait_for_timeout(200); pg.click('#news .go'); pump(6); pg.wait_for_timeout(700)
        print('   retry ->',pg.evaluate("()=>[__W.mode,document.querySelector('#news').hidden,document.querySelectorAll('.ans').length]"))
run(st,w=240,h=440,dpr=1.0,port=8299)
