from play import *
def st(pg,pump):
    pump(40); pg.screenshot(path='/home/claude/game/prev/g1.png')
    pump(60); pg.screenshot(path='/home/claude/game/prev/g2.png')
    pg.evaluate("""()=>{const W=__W; for(let k=0;k<7;k++) for(let i=0;i<8;i++) W.lens.stroke(.05+.11*i,.85-.11*k,.05+.11*(i+1),.85-.11*k,.088); }"""); pump(3); 
    pg.evaluate("""()=>{const W=__W; for(let k=0;k<7;k++) for(let i=0;i<8;i++) W.lens.stroke(.05+.11*i,.85-.11*k,.05+.11*(i+1),.85-.11*k,.088); W.wiped=.8;}"""); pump(12); pg.screenshot(path='/home/claude/game/prev/g3.png')
run(st)
from PIL import Image
a=[Image.open(f'/home/claude/game/prev/g{i}.png').convert('RGB') for i in(1,2,3)]; w,h=a[0].size; W=Image.new('RGB',(w*3,h)); [W.paste(x,(i*w,0)) for i,x in enumerate(a)]; W.save('/home/claude/game/prev/s.jpg',quality=88)
