# the press photos, large : t_photo.py out stage:sign ...
from play import *
import sys
from PIL import Image
out=sys.argv[1]; jobs=[(int(a.split(':')[0]),int(a.split(':')[1])) for a in sys.argv[2:]]
def st(pg,pump):
    ims=[]
    pg.evaluate("()=>{ window.__shots=[]; const o=HTMLCanvasElement.prototype.getContext; }")
    for i,sg in jobs:
        pg.evaluate("""async([i,sg])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news'])document.querySelector(q).hidden=true; for(let k=0;k<200;k++){ W.setStage(d,300+k*7,2); const h=i===1?W.actors[1].home.x+W.actors[0].home.x:W.actors[0].home.x; if(sg===0?Math.abs(h)<.05:h*sg>.08)break; } W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(.9); g.UI.hud.set(d.id); }""",[i,sg]); pump(14,33.3,14)
        pg.evaluate("()=>{ const W=__W; for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';} const T=W.pr.things.filter(t=>t.kind==='man'&&t.live!==false).pop(); const [x,y]=W.proj(T.q); W.touchHold(x,1-y); }")
        m=0
        while m<700 and pg.evaluate("()=>document.querySelector('#news').hidden"): pump(2,33.3,2); m+=2
        pg.wait_for_timeout(200)
        print(i,sg,m,pg.evaluate("()=>{const W=__W,p=W.arm.tip,a=W.proj(p),b=W.proj(p.clone().addScaledVector(W.arm.dir,.25)); return JSON.stringify({vis:W.arm.g.visible,av:W.armVis,ov:!!W.armOv,tip:a.map(v=>+v.toFixed(2)),el:b.map(v=>+v.toFixed(2)),tipw:p.toArray().map(v=>+v.toFixed(2)),dir:W.arm.dir.toArray().map(v=>+v.toFixed(2)),cam:W.cam.position.toArray().map(v=>+v.toFixed(2)),head:W.actors[0].c.headWorld().toArray().map(v=>+v.toFixed(2)),side:W.side})}"))
        pg.evaluate('()=>{window.__skip=0}'); pg.evaluate("()=>{ __W.lens.U.white.value=0; __W.lens.U.clean.value=1; __W.render(.016); }"); im=pg.evaluate("()=>document.querySelector('#gl').toDataURL('image/png')"); import base64,io
        ims.append(Image.open(io.BytesIO(base64.b64decode(im.split(',')[1]))).convert('RGB').resize((330,640)))
    w,h=ims[0].size; W=Image.new('RGB',(w*len(ims),h)); [W.paste(x,(k*w,0)) for k,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=330,h=640,dpr=1.0,port=8279)
