# close look at a raised arm : t_arm.py out stage pose up dx dy dz dist fov
from play import *
import sys
from PIL import Image
out,stg,pose,up=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4])
def st(pg,pump):
    pg.evaluate("""async([i,pose,up])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#hud','#btnPause'])document.querySelector(q).hidden=true; for(let n=0;n<300;n++){W.setStage(d,300+n*7,2); if(Math.abs(W.actors[0].home.x)<.05)break;} W.noClock=true; W.mode='cine'; W.over=true; W.lens.U.clean.value=1; W.lens.U.tdark.value=0; W.armVis=false; for(const a of W.actors){a.gen=null;a.up=up;a.eyesOpen=true;a.look='player';a.face('happy',30);a.pose(pose,undefined,20);a.strum=1;} }""",[stg,pose,up]); pump(50,33.3,10)
    ims=[]
    for (x,y,z,tx,ty,tz,f) in((0,.80,1.5,0,.70,0,34),(.55 if up else -.55,.75,.95,.18 if up else -.18,.66,0,30),(.0,.62,.95,.22 if up else -.22,.62,0,26)):
        pg.evaluate("(c)=>{window.__skip=0; const W=__W; W.cut={p:W.cam.position.clone().set(c[0],c[1],c[2]),l:W.cam.position.clone().set(c[3],c[4],c[5]),f:c[6],r:0};}",[x,y,z,tx,ty,tz,f]); pump(2,8); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
    w,h=ims[0].size; W=Image.new('RGB',(w*3,h)); [W.paste(x,(k*w,0)) for k,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=460,h=700,dpr=1.0,port=8295)
