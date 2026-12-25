# the five moves, eight pictures each, done with the page's own ticks. t_moves.py out clean stage:ph[:bad] ...
from play import *
import sys
from PIL import Image
out=sys.argv[1]; clean=sys.argv[2]; jobs=[a.split(':') for a in sys.argv[3:]]; ID=['mrt','noodle','fruit','office','boss']
def st(pg,pump):
    rows=[]
    for j in jobs:
        i=ID.index(j[0]); ph=int(j[1]); bad=len(j)>2 and j[2]=='bad'; ims=[]
        pg.evaluate("""async([i,ph])=>{ window.__skip=1; const g=__game,W=g.W,d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); g.save.taught=true; for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#pa','#card'])document.querySelector(q).hidden=true; W.later=[]; W.blk=null; W.setStage(d,340+ph,ph); W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.U.fogAmt.value=.16; W.lens.fill(1); g.UI.hud.set(d.id); g.UI.hud.lamps(ph); g.UI.hud.on(true); }""",[i,ph]); pump(6,33.3,6)
        pg.evaluate("""([bad])=>{ const W=__W; const L=W.targets.filter(t=>t.live!==false); const T=W.def.id==='fruit'?L.find(t=>!!t.ripe!==bad)||L[0]:L[0]; window.__T=T; const [x,y]=W.proj(T.q||T.p); if(W.def.id==='boss')for(let k=0;k<4;k++)W.lens.stroke(x-.16,1-y-.05+k*.04,x+.16,1-y-.03+k*.04,.08),W.veil.a.fill(.03); W.touchHold(x,1-y); window.__a=0; }""",[bad])
        n=0; shots=[]; last=-9
        def snap(): pg.evaluate("(c)=>{ if(c)__W.lens.U.clean.value=+c; window.__skip=0; }",clean); pump(1,1); pg.wait_for_timeout(25); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB')); pg.evaluate("()=>{window.__skip=1}")
        plan={'mrt':[14,20,26,32,40,48,54,62],'noodle':[13,20,25,30,35,40,46,56],'fruit':[14,18,24,28,32,40,50,56],'office':[13,18,22,26,30,34,40,52],'boss':[14,24,34,40,48,56,64,72]}[j[0]]
        for f in range(1,max(plan)+1):
            pg.evaluate("""([id,bad,f])=>{ const W=__W,m=W.mv; if(!m)return; window.__a++; const go=(a,b,k)=>{ const [x0,y0]=W.proj(a),[x1,y1]=W.proj(b); W.touchMove((x1-x0)*k,-(y1-y0)*k); }; if(id==='mrt'){ if(bad?__a===20:m.mood==='now'&&__a>18&&!window.__rel){ W.touchEnd(); } } if(id==='noodle'&&__a>6)go(m.P[0],m.P[3],bad?.12:.036); if(id==='office'&&__a>4){ const L=W.pr.line(m.T); go(L[0],L[5],(bad?-1:1)*.10); } if(id==='boss'&&m.blind&&!bad){ const [x,y]=W.proj(m.T.q); if((window.__w=(window.__w||0)+1)%8===0){ for(let k=0;k<3;k++)W.lens.stroke(x-.12,1-y-.03+k*.03,x+.12,1-y-.02+k*.03,.07); for(let q=0;q<240;q++)W.veil.a[q]=Math.min(W.veil.a[q],Math.hypot((q%12+.5)/12-x,((Math.floor(q/12)+.5)/20-(1-y))/W.lens.asp)<.13?.03:1); } } }""",[j[0],bad,f])
            pump(1,33.3)
            if f in plan: snap()
        rows.append(ims); print(j,pg.evaluate("()=>[__W.ph,__W.heat.toFixed(2),document.querySelector('#sub').textContent,document.querySelector('#prompt').textContent.trim()]"),flush=True)
    a,b=rows[0][0].size; W=Image.new('RGB',(a*8,b*len(rows))); [W.paste(x,(k*a,r*b)) for r,R in enumerate(rows) for k,x in enumerate(R)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=87)
run(st,w=300,h=590,dpr=1.0,port=8321)
