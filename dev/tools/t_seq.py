# one reaction frame by frame : t_seq.py out key v side start step count
from play import *
import sys
from PIL import Image
out,key=sys.argv[1],sys.argv[2]; v,sg=int(sys.argv[3]),int(sys.argv[4]); t0,dt,cnt=float(sys.argv[5]),float(sys.argv[6]),int(sys.argv[7]); ID=['mrt','noodle','fruit','office','boss']
exec(open('t_take.py').read().split('def st(')[0].split('big=')[1].split('\n',1)[1])
def st(pg,pump):
    i=ID.index(key.split('-')[0])
    pg.evaluate("""async([i,sg,key,v])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; if(v)g.save.clips[key]={n:1,v:v-1}; else delete g.save.clips[key]; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news'])document.querySelector(q).hidden=true; for(let k=0;k<200;k++){ W.setStage(d,300+k*7,2); const h=i===1?W.actors[1].home.x+W.actors[0].home.x:W.actors[0].home.x; if(sg===0?Math.abs(h)<.05||i===1:h*sg>.08)break; } W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(.9); g.UI.hud.set(d.id); }""",[i,sg,key,v]); pump(14,33.3,14)
    pg.evaluate("""(aim)=>{ const W=__W; for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';} let p; if(aim){ const c=W.actors[0].c; const [b,o]=aim; if(o){ p=b==='head'?c.headWorld().add({x:o[0],y:o[1],z:o[2]}):c.toWorld(W.cam.position.clone().set(...o),b); } else p=c.bones[c.B[b]].getWorldPosition(W.cam.position.clone()).add({x:0,y:-.06,z:.03}); } else p=W.pr.things.filter(t=>t.kind==='man'&&t.live!==false).pop().q; const [x,y]=W.proj(p); W.touchHold(x,1-y); }""",AIM.get(key)); n=0
    while pg.evaluate("()=>__W.mode")=='play' and n<60: pump(1); n+=1
    m=int(round(t0*30))
    while m>0: q=min(6,m); pump(q,33.3,q); m-=q
    ims=[]
    for k in range(cnt):
        pg.evaluate('()=>{window.__skip=0}'); pump(1,8); pg.wait_for_timeout(20); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate('()=>{window.__skip=1}'); m=int(round(dt*30))
        while m>0: q=min(6,m); pump(q,33.3,q); m-=q
    w,h=ims[0].size; c=min(6,cnt); W=Image.new('RGB',(w*c,h*((cnt+c-1)//c))); [W.paste(x,((k%c)*w,(k//c)*h)) for k,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=330,h=640,dpr=1.0,port=8295)
