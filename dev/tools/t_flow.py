from play import *
import sys
name=sys.argv[1]
def grid(names,out,cols=4):
    from PIL import Image
    a=[Image.open(f'/home/claude/game/prev/{n}.png').convert('RGB') for n in names]; w,h=a[0].size; r=(len(a)+cols-1)//cols; W=Image.new('RGB',(w*cols,h*r))
    for i,x in enumerate(a): W.paste(x,((i%cols)*w,(i//cols)*h))
    W.save(f'/home/claude/game/prev/{out}.jpg',quality=86)
def st(pg,pump):
    sh=[]
    def shot(n): pg.screenshot(path=f'/home/claude/game/prev/{n}.png'); sh.append(n)
    if name=='title':
        pump(50); shot('a1'); pg.evaluate("()=>{const W=__W; for(let k=0;k<4;k++) for(let i=0;i<8;i++) W.lens.stroke(.05+.11*i,.55-.11*k,.05+.11*(i+1),.55-.11*k,.088); W.wiped=.3;}"); pump(8); shot('a2')
        pg.evaluate("()=>{const W=__W; for(let k=0;k<7;k++) for(let i=0;i<8;i++) W.lens.stroke(.05+.11*i,.90-.11*k,.05+.11*(i+1),.90-.11*k,.088); W.wiped=.8;}"); pump(20); shot('a3'); pg.evaluate("()=>{const [x,y]=__W.proj(__W.btnTip()); __W.touchHold(x,1-y);}"); pump(9); shot('a4')
    if name=='arrest':
        pg.evaluate("()=>{const g=__game; g.save.taught=true; g.stage(0,true);}"); pump(60); pg.evaluate("()=>{const W=__W; const a=W.actors[0]; const c=a.c; const p=c.toWorld(new (W.btn.position.constructor)(.087,.392,.11),'pecR'); const [x,y]=W.proj(p); W.touchHold(x,1-y);}")
        pump(14)
        for i in range(8): pump(22 if i<6 else 34); shot(f'b{i}')
    grid(sh,'flow_'+name)
run(st,dpr=1.0)
