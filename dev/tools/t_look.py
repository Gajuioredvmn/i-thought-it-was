from play import *
import sys
# t_look.py idx mode(real|dream) n step ph out
idx=int(sys.argv[1]); mode=sys.argv[2]; n=int(sys.argv[3]); step=int(sys.argv[4]); ph=int(sys.argv[5]); out=sys.argv[6]; extra=sys.argv[7] if len(sys.argv)>7 else ''
def st(pg,pump):
    from PIL import Image
    pg.evaluate("async(i)=>{ window.__skip=1; const g=__game; g.save.taught=true; const d=i<0?g.FINALE:g.STAGES[i]; await g.W.prepare(d); g.go(async()=>{}); for(const q of['#menu','#prompt','#sub','#ring','#noren'])document.querySelector(q).hidden=true; g.W.setStage(d,5); g.W.mode='play'; g.UI.hud.set(d.id); }",idx); pump(2)
    pg.evaluate("([p,m,x])=>{const W=__W; __game.go(async()=>{}); W.mode='play'; W.lens.U.clean.value=m==='real'?1:0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.24; W.noClock=true; W.lens.U.dsharp.value=.26; W.ph=p; W.layout(); W.heat=.35; W.heatMul=0; W.fogRate=0; W.runScript(false); __game.UI.prompt(); __game.UI.hud.on(false); __game.UI.shout(); if(x)(0,eval)(x); }",[ph,mode,extra])
    ims=[]
    for i in range(n):
        pg.evaluate('()=>{window.__skip=1}'); pump(step,33.3,step); pg.evaluate("(m)=>{ window.__skip=0; __game.UI.prompt(); __game.UI.shout(); __W.over=false; __W.mode='play'; const L=__W.lens; L.U.clean.value=m==='real'?1:0; if(m!=='real')L.fill(m==='half'?.0:.95); if(m==='half'){for(let i=0;i<3;i++);} }",mode); pump(1); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
    w,h=ims[0].size; c=min(6,n); W=Image.new('RGB',(w*c,h*((n+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=86)
run(st,w=330,h=640,dpr=1.0,port=8131+max(0,idx)+(20 if mode=='dream' else 0))
