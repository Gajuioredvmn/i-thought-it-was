# the same mishap over and over : does anything come round again too soon?
from play import *
def st(pg,pump):
    pg.evaluate("()=>{window.__skip=1; localStorage.clear(); __game.save.clips={}; __game.save.taught=true;}")
    pg.evaluate("()=>{ window.__sub=[]; const o=new MutationObserver(()=>{const t=document.querySelector('#sub'); if(!t.hidden&&t.textContent!==window.__sub[window.__sub.length-1])window.__sub.push(t.textContent); for(const a of document.querySelectorAll('.ans'))if(window.__sub[window.__sub.length-1]!=='〔'+a.textContent+'〕')window.__sub.push('〔'+a.textContent+'〕');}); o.observe(document.querySelector('#ui'),{childList:true,subtree:true,attributes:true,characterData:true}); }")
    for i,kind,N in((0,'caught',6),(1,'caught',5),(3,'touch',4),(4,'touch',4),(2,'faint',1),(3,'faint',1)):
        for n in range(N):
            pg.evaluate("""async([i,n,kind])=>{ const g=__game,W=g.W,d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); document.querySelector('#news').hidden=true; window.__sub=[]; W.setStage(d,300+n*17,2); W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; const T=(kind==='touch'?W.pr.things.filter(t=>t.kind==='man'):W.targets).find(t=>t.live!==false); const [x,y]=W.proj(T.q||T.p); if(kind==='touch'){ for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';} } if(kind!=='faint')W.touchHold(x,1-y); if(kind==='caught'){ W.s=.5; W.sync(.016); const a=W.actors[0]; a.eyesOpen=true; a.look='player'; g.go(()=>g.busted(a)); } if(kind==='faint')g.go(g.faint); }""",[i,n,kind])
            m=0
            while m<700 and pg.evaluate("()=>document.querySelector('#news').hidden"): pump(4,33.3,4); m+=4
            print(i,kind,n,pg.evaluate("()=>[document.querySelector('#news h1').textContent,document.querySelector('#news h2').textContent,document.querySelector('#news h3').textContent].join(' | ')+'   ## '+window.__sub.join(' / ')"),flush=True)
    print('album',pg.evaluate("()=>Object.entries(__game.save.clips).map(([k,c])=>k+':n'+c.n+'v'+c.v).join(' ')"))
run(st,w=240,h=440,dpr=1.0,port=8297)
