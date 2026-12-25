# the sauna with two real fingers : one keeps the button down, the other wipes. and a pause in the middle of a move, everywhere
from play import *
def st(pg,pump):
    W0,H0=390,760; c=pg.context.new_cdp_session(pg); tp=lambda t,L: c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in L]})
    pg.evaluate("()=>{window.__skip=1; __game.save.taught=true; __game.stage(4,true);}")
    for k in range(80):
        pump(6,33.3,6); pg.wait_for_timeout(25)
        if pg.evaluate("()=>document.querySelector('#noren').hidden&&__W.mode==='play'&&!__W.blk&&!__W.noClock"): break
    for r in range(3):
        for k in range(200):
            if not pg.evaluate("()=>__W.blk||__W.actors.some(a=>a.watching)||__W.warnT>0"): break
            pump(2,16.7,2)
        q=pg.evaluate("()=>{const T=__W.targets[0];return __W.proj(T.q);}"); x,y=q[0]*W0,q[1]*H0
        def wipe(extra):
            tp('touchStart',extra+[(1,max(6,x-60),y-14)])
            for j in range(16): f=j%8/7 if j<8 else 1-(j%8)/7; tp('touchMove',extra+[(1,min(W0-6,max(6,x-60+120*f)),y-14+(j//8)*24)]); pump(1,8,1)
            tp('touchMove',extra) if extra else tp('touchEnd',[])
        wipe([]); tp('touchStart',[(0,x,y)]); pg.wait_for_timeout(130); n=0; w=0; ph=pg.evaluate("()=>__W.ph")
        while n<400:
            s=pg.evaluate("()=>({ph:__W.ph,mv:!!__W.mv,b:!!(__W.mv&&__W.mv.blind),m:__W.mode,h:!!__W.hold,k:__W.mv?+__W.mv.k.toFixed(2):0})")
            if s['ph']!=ph or s['m']!='play': break
            if s['b']: wipe([(0,x,y)]); w+=1
            pump(1,16.7,1); n+=1
        tp('touchEnd',[]); print('round',r,s,'wipes with the other finger',w,'frames',n,flush=True); pump(40,33.3,6)
    for i in []:
        pg.evaluate("async(i)=>{ const g=__game,W=g.W,d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); W.later=[]; W.blk=null; W.setStage(d,340,1); W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.veil.a.fill(.03); const T=W.targets.find(t=>t.live!==false); const [x,y]=W.proj(T.q||T.p); W.touchHold(x,1-y); }",i)
        for k in range(40):
            pump(1,16.7,1)
            if pg.evaluate("()=>!!__W.mv"): break
        pump(12,16.7,3); a=pg.evaluate("()=>[!!__W.mv,__W.mv&&+__W.mv.k.toFixed(2)]"); pg.click('#btnPause',force=True) if pg.evaluate("()=>!document.querySelector('#btnPause').hidden") else pg.evaluate("()=>document.querySelector('#btnPause').onclick()"); pump(4); pg.evaluate("()=>document.querySelector('[data-act=resume]').click()"); pump(30,16.7,6); print(['mrt','noodle','fruit','office','boss'][i],a,'after the pause',pg.evaluate("()=>[!!__W.mv,!!__W.hold,+__W.s.toFixed(2),__W.mode,__W.ph,document.querySelector('#charge').hidden,!!(__W.pr.sw&&!__W.pr.sw.off)]"),flush=True)
run(st,w=390,h=760,dpr=1.0,port=8331)
