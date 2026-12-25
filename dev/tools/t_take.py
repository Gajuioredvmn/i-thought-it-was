# every way of taking it, one row each : a picture whenever somebody says something, then the paper. t_take.py out key:v[:side] ...
from play import *
import sys
from PIL import Image
out=sys.argv[1]; jobs=[a.split(':') for a in sys.argv[2:]]; ID=['mrt','noodle','fruit','office','boss']; big='--big' in sys.argv
AIM={'mrt-hair':('head',(0,.165,-.02)),'mrt-body':('uarmL',None),'noodle-body':('farmL',None),'fruit-arm':('farmL',None),'fruit-body':('chest',(0,.36,.14)),'office-body':('chest',(0,.36,.15)),'boss-body':('chest',(.10,.42,.14))}
DIRECT={'noodle-body':['chest',[.02,.36,.112],[.25,.45,.85]],'fruit-body':['chest',[.03,.40,.150],[.3,.25,.92]],'office-body':['chest',[.05,.38,.150],[.3,.25,.92]],'boss-body':['chest',[-.10,.42,.150],[-.2,.1,.97]]}
def st(pg,pump):
    rows=[]
    for j in jobs:
        key,v=j[0],int(j[1]); sg=int(j[2]) if len(j)>2 else 0; i=ID.index(key.split('-')[0])
        pg.evaluate("""async([i,sg,key,v])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; if(v)g.save.clips[key]={n:1,v:v-1}; else delete g.save.clips[key]; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news'])document.querySelector(q).hidden=true; for(let k=0;k<200;k++){ W.setStage(d,300+k*7,2); const h=i===1?W.actors[1].home.x+W.actors[0].home.x:W.actors[0].home.x; if(sg===0?Math.abs(h)<.05||i===1:h*sg>.08)break; } W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(.9); g.UI.hud.set(d.id); }""",[i,sg,key,v]); pump(14,33.3,14)
        pg.evaluate("""(aim)=>{ const W=__W; for(const a of W.actors){a.gen=null;a.eyesOpen=false;a.look='away';} let p; if(aim){ const c=W.actors[0].c; const [b,o]=aim; if(o){ p=b==='head'?c.headWorld().add({x:o[0],y:o[1],z:o[2]}):c.toWorld(W.cam.position.clone().set(...o),b); } else p=c.bones[c.B[b]].getWorldPosition(W.cam.position.clone()).add({x:0,y:-.06,z:.03}); } else p=W.pr.things.filter(t=>t.kind==='man'&&t.live!==false).pop().q; const [x,y]=W.proj(p); W.touchHold(x,1-y); window.__tg=W.tgt&&[W.tgt.type,W.tgt.bone,x,y]; }""",AIM.get(key)); n=0
        if key in DIRECT: pg.evaluate("([b,o,d])=>{ const W=__W,g=__game,a=W.actors[W.actors.length-1],V=(x)=>W.cam.position.clone().set(...x); const p=a.c.toWorld(V(o),b); W.touchEnd(); W.arm.tip.copy(p); W.arm.dir.copy(V(d).normalize()); W.s=1; W.over=true; g.go(()=>g.arrest({a,bone:b,at:0,d:-.001,tag:''})); }",DIRECT[key]); pump(1)
        while pg.evaluate("()=>__W.mode")=='play' and n<60: pump(1); n+=1
        ims=[]; last=''; T=0
        def shot(tag):
            pg.evaluate('()=>{window.__skip=0}'); pump(1,8); pg.wait_for_timeout(20); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate('()=>{window.__skip=1}')
        while T<14 and pg.evaluate("()=>document.querySelector('#news').hidden"):
            pump(3,33.3,3); T+=.1; t=pg.evaluate("()=>{const a=document.querySelector('.ans'),s=document.querySelector('#sub');return (a?'人:'+a.textContent:'')+(s.hidden?'':'公:'+s.textContent);}")
            if t!=last:
                last=t
                if t: pump(12,33.3,6); T+=.4; shot(t)
        pg.wait_for_timeout(1150); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); rows.append(ims); print(key,v,'hit',n,round(T,1),'s',len(ims),pg.evaluate("()=>[__tg,__W.cl&&__W.cl.bone,document.querySelector('#news h1')&&document.querySelector('#news h1').textContent,document.querySelector('#news h2')&&document.querySelector('#news h2').textContent]"),flush=True)
    w,h=rows[0][0].size; c=max(len(r) for r in rows); W=Image.new('RGB',(w*c,h*len(rows)))
    for r,ims in enumerate(rows):
        for k,x in enumerate(ims): W.paste(x,(k*w,r*h))
    W.save(f'/home/claude/game/prev/{out}.jpg',quality=88)
run(st,w=300,h=580,dpr=1.0,port=8291)
