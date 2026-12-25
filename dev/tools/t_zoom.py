from play import *
import sys
idx=int(sys.argv[1]); mode=sys.argv[2]; adv=int(sys.argv[3]); out=sys.argv[4]; extra=sys.argv[5] if len(sys.argv)>5 else ''; W_=int(sys.argv[6]) if len(sys.argv)>6 else 390; H_=int(sys.argv[7]) if len(sys.argv)>7 else 760; dpr=float(sys.argv[8]) if len(sys.argv)>8 else 2.0
def st(pg,pump):
    pg.evaluate("async(i)=>{ window.__skip=1; const g=__game; g.save.taught=true; const d=i<0?g.FINALE:g.STAGES[i]; await g.W.prepare(d); g.go(async()=>{}); for(const q of['#menu','#prompt','#sub','#ring','#noren'])document.querySelector(q).hidden=true; g.W.setStage(d,5); g.W.mode='play'; g.UI.hud.set(d.id); }",idx); pump(2)
    pg.evaluate("([m,x])=>{const W=__W; __game.go(async()=>{}); W.mode='play'; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.24; W.heat=.30; W.noClock=true; W.lens.U.dsharp.value=.26; W.ph=2; W.layout(); __game.UI.prompt(); __game.UI.shout(); if(x)(0,eval)(x); }",[mode,extra]); pump(adv,33.3,adv)
    pg.evaluate("(m)=>{ window.__skip=0; __game.UI.prompt(); __game.UI.shout(); __W.over=false; __W.mode='play'; const L=__W.lens; L.U.clean.value=m==='real'?1:0; if(m!=='real')L.fill(.95); }",mode); pump(1)
    if mode=='half': pg.evaluate("()=>{ const L=__W.lens; for(let i=0;i<8;i++)L.stroke(.05,.92-i*.05,.62-.02*i,.90-i*.05,.11); __W.lens.fogRate=0; }"); pump(1); pg.evaluate("()=>{ const L=__W.lens; for(let i=0;i<8;i++)L.stroke(.05,.50-i*.05,.62-.02*i,.48-i*.05,.11);}"); pump(2)
    pg.screenshot(path=f'/home/claude/game/prev/{out}.png')
run(st,w=W_,h=H_,dpr=dpr,port=8160+max(0,idx))
