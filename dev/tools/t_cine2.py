from play import *
import sys
from PIL import Image
# t_cine2.py out idx kind times... ; kind touch:<bone or tag> | caught | faint | clear | fin
out=sys.argv[1]; idx=int(sys.argv[2]); kind=sys.argv[3]; times=[(float(x.strip('n')),'n' in x) for x in sys.argv[4:]]
def st(pg,pump):
    ims=[]
    pg.evaluate("""async([i,kind])=>{ window.__skip=1; const g=__game; g.save.taught=true; const d=i<0?g.FINALE:g.STAGES[i]; await g.W.prepare(d); g.go(async()=>{}); for(const q of['#menu','#prompt','#sub','#ring','#noren'])document.querySelector(q).hidden=true; const W=g.W; W.setStage(d,5); W.mode='play'; W.over=false; W.heatMul=0; g._cur&&g._cur(i); W.lens.U.tdark.value=0; W.lens.fill(.9); g.UI.hud.set(d.id); }""",[idx,kind]); pump(20,33.3,20)
    pg.evaluate("""([i,kind])=>{ const g=__game,W=g.W; const [k,b]=kind.split(':'); if(k==='touch'&&b==='man'){ const T=W.pr.things.filter(t=>t.kind==='man'&&t.live!==false).pop(); const [x,y]=W.proj(T.q); W.noClock=true; W.touchHold(x,1-y); window.__tgt=W.tgt&&W.tgt.type; } else if(k==='touch'){ const a=W.actors[0],c=a.c; let bone=b||'head',tag=''; if(['ring','hair','hat','wig'].includes(bone)){tag=bone;bone='head';}
        // put the hand on that part from the front
        let P; if(bone==='head'){ const h=c.headWorld(); P=tag==='ring'?h.clone().add({x:.12*c.S,y:-.1*c.S,z:0}):h.clone().add({x:.02,y:W.def.id==='boss'?-.05*c.S:.09*c.S,z:0}); } else P=c.toWorld({x:.02,y:.30,z:0,clone(){return this}},'chest');
        const o=W.cam.position.clone(); const d=P.clone().sub(o).normalize(); let t=.3,p; for(let k=0;k<120;k++){ p=o.clone().addScaledVector(d,t); const q=a.dist(p); if(q.d<.002)break; t+=Math.max(.003,q.d*.7); } const q=a.dist(p); W.hold=null; W.tgt={type:'wall',p}; W.s=1; W.frozen=true; W.sync(.016); g.go(()=>g.arrest({a,bone:q.bone,tag:tag||q.tag,at:0,d:-.001})); }
      else if(k==='caught'){ const a=W.actors[0]; const [x,y]=W.proj(W.targets[0].p); W.touchHold(x,1-y); W.s=.8; g.go(()=>g.busted(a)); } else if(k==='faint') g.go(g.faint); else if(k==='fin'){ g.go(async()=>{}); g.finale(); } else if(k==='clear'){ W.ph=3; g.go(g.cleared3); } }""",[idx,kind])
    T=0
    for (t,ns) in times:
        n=int(round((t-T)*30)); T=t; pg.evaluate('(v)=>{window.__skip=v}',0 if ns else 1); 
        while n>0: k=min(6,n); pump(k,33.3,k); n-=k
        pg.evaluate('()=>{window.__skip=0}'); pump(2,16); pg.wait_for_timeout(1100 if ns else 30); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
    print(pg.evaluate("()=>JSON.stringify([__W.cl&&__W.cl.bone,__W.cl&&__W.cl.tag,__W.cl&&__W.cl.at,window.__tgt])"))
    w,h=ims[0].size; c=min(7,len(ims)); W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=86)
run(st,w=330,h=640,dpr=1.0,port=8181+max(0,idx))
