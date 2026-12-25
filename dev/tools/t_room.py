# the painted room alone, from any camera : t_room.py out stage px py pz lx ly lz fov
from play import *
import sys
from PIL import Image
out=sys.argv[1]; i=int(sys.argv[2]); q=[float(a) for a in sys.argv[3:10]]
def st(pg,pump):
    pg.evaluate("""async([i,q])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=i<5?g.STAGES[i]:g.FINALE; await W.prepare(d); g.go(async()=>{}); g._cur(Math.min(4,i)); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#hud','#btnPause'])document.querySelector(q).hidden=true; W.setStage(d,31); W.noClock=true; W.mode='cine'; W.over=true; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.clean.value=1; W.lens.U.frame.value=0; W.armVis=false; for(const a of W.actors)a.c.root.visible=false; W.pr.g.visible=false; const V=W.cam.position.clone(); W.cut={p:V.clone().set(q[0],q[1],q[2]),l:V.clone().set(q[3],q[4],q[5]),f:q[6],r:0}; }""",[i,q]); pump(4,33.3,4)
    pg.evaluate('()=>{window.__skip=0}'); pump(2,8); pg.wait_for_timeout(50); pg.screenshot(path=f'/home/claude/game/prev/{out}.png')
run(st,w=412,h=800,dpr=1.5,port=8293)
