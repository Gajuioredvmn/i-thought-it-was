from play import *
def st(pg,pump):
    pump(20,33,20); pg.wait_for_timeout(300); pg.screenshot(path='/home/claude/game/prev/tt1.png')
    pg.evaluate("()=>{const W=__W; for(let k=0;k<7;k++)W.lens.stroke(.05,.36+k*.06,.95,.38+k*.06,.075); W.wiped=.5;}"); pump(30,33,10); pg.wait_for_timeout(100); pg.screenshot(path='/home/claude/game/prev/tt2.png')
run(st,w=390,h=760,dpr=1.0,port=8317)
