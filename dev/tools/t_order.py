# really plays each place once, with one failure of its own kind first, and writes down every word on the screen in order
from play import *
from mover import *
def st(pg,pump):
    pg.evaluate("()=>{"+AUTO+" window.__skip=1; __game.save.taught=false; __game.save.how={}; window.__said=[]; window.__l={}; const see=(k,t)=>{ t=(t||'').trim(); if(__l[k]!==t){ __l[k]=t; if(t)__said.push(k+t); } }; window.__see=()=>{ for(const [k,s] of[['字幕 ','#sub'],['提示 ','#prompt span'],['泡泡 ','.ans'],['喊 ','#near'],['進度 ','#lamps em']]){ const e=document.querySelector(s); see(k,e&&!e.closest('[hidden]')?e.textContent:''); } const p=document.querySelector('#pa'); if(!p.hidden&&p.querySelector('.go')&&!p.querySelector('.go').hidden)see('廣播 ',p.querySelector('.msg').textContent); }; }")
    for i in range(5):
        pg.evaluate("(i)=>{ window.__said=[]; window.__l={}; window.__bad=1; document.querySelector('#pa').hidden=true; __game.stage(i); }",i); n=0
        while n<2600:
            pump(1,33.3); n+=1; pg.evaluate("()=>{ if(__W.def&&__W.def.id==='noodle'&&__W.pr.dropped)__bad=0; __see(); }")
            if n%12==0: pg.wait_for_timeout(18)
            s=pg.evaluate("()=>{ const W=__W; return {m:W.mode,w:W.wiped,h:!!W.hold,mv:!!W.mv,blk:!!W.blk,s:W.s,pa:!document.querySelector('#pa').hidden&&!!document.querySelector('#pa .go')&&!document.querySelector('#pa .go').hidden,wt:W.actors.some(a=>a.watching),ov:W.over,later:(W.later||[]).length}; }")
            if s['pa']: pg.evaluate("()=>__see()"); pg.wait_for_timeout(9000); pg.evaluate("()=>{ __l['廣播 ']=''; __see(); }"); break
            if s['m']=='intro' and s['w']<.3: pg.evaluate("()=>{const W=__W;for(let k=0;k<6;k++)W.lens.stroke(.05,.30+k*.09,.95,.34+k*.09,.075);W.wiped=.5;}")
            if s['m']=='play' and not s['ov'] and not s['h'] and not s['mv'] and not s['blk'] and s['s']<.03 and not s['wt'] and not s['later'] and n%9==0: pg.evaluate("()=>{ const W=__W; W.noClock=true; W.alertMul=0; const L=W.targets.filter(t=>t.live!==false); const T=(W.def.id==='fruit'&&__bad&&L.find(t=>!t.ripe))||L.find(t=>t.ripe)||L[0]; if(!T)return; const [x,y]=W.proj(T.q||T.p); W.touchHold(x,1-y); }")
            if s['mv']: pg.evaluate("()=>{ const W=__W,m=W.mv,id=W.def.id; if(!m)return; if(!window.__bad){ __auto(); return; } const go=(a,b,k)=>{ const [x0,y0]=W.proj(a),[x1,y1]=W.proj(b); W.touchMove((x1-x0)*k,-(y1-y0)*k); }; if(id==='mrt'&&m.t>.7){ W.touchEnd(); __bad=0; } if(id==='noodle'){ go(m.P[0],m.P[3],.2); if(W.pr.dropped>=1||m.strain>.6)__bad=0; } if(id==='fruit'&&m.k>.9)__bad=0; if(id==='office'){ const L=W.pr.line(m.T); go(L[5],L[0],.2); if(m.ruff>.7)__bad=0; } if(id==='boss'&&m.blind&&m.t>1.4)__bad=0; }")
        print('\n==',['捷運','麵攤','水果攤','里長','三溫暖'][i],n); print(' ｜ '.join(pg.evaluate("()=>__said")),flush=True)
run(st,w=300,h=590,dpr=1.0,port=8337)
