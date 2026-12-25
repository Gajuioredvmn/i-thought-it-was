from play import *
import sys
idx=int(sys.argv[1]); n=int(sys.argv[2]) if len(sys.argv)>2 else 12; step=int(sys.argv[3]) if len(sys.argv)>3 else 36; ph=int(sys.argv[4]) if len(sys.argv)>4 else 0
def st(pg,pump):
    from PIL import Image
    pg.evaluate("async(i)=>{ const g=__game; g.save.taught=true; await g.W.prepare(g.STAGES[i]); g.stage(i,true);}",idx); pump(40); pg.evaluate('()=>{window.__skip=1}'); pump(30); pg.evaluate("(p)=>{const W=__W; W.lens.U.clean.value=1; W.ph=p; W.heat=.35; W.heatMul=0; W.runScript(false); __game.UI.prompt(); __game.UI.hud.on(false); }",ph)
    ims=[]
    pg.evaluate('()=>{window.__skip=1}')
    for i in range(n): pg.evaluate('()=>{window.__skip=1}'); pump(step,33.3,step); pg.evaluate('()=>{window.__skip=0}'); pg.evaluate("()=>{__game.UI.prompt();__W.lens.U.clean.value=1;}"); pump(1); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
    w,h=ims[0].size; c=min(6,n); W=Image.new('RGB',(w*c,h*((n+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/st{idx}.jpg',quality=86)
run(st,w=330,h=672,dpr=1.0)
