from play import *
def st(pg,pump):
    for i in range(5):
        r=pg.evaluate("""async(i)=>{ const g=__game,W=g.W; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); W.setStage(d,5,2); W.mode='play'; W.noClock=true; window.__skip=0; W.r.info.autoReset=false; W.r.info.reset(); W.lens.fill(.9); W.step(.016); W.render(.016); const a={calls:W.r.info.render.calls,tris:W.r.info.render.triangles,geo:W.r.info.memory.geometries,tex:W.r.info.memory.textures}; const t0=performance.now(); for(let k=0;k<200;k++)W.step(.016); a.cpu=((performance.now()-t0)/200).toFixed(2); W.touchHold(.5,.5); const t1=performance.now(); for(let k=0;k<100;k++){W.over=false;W.s=.9;W.step(.016);W.ev.length=0;} a.cpuReach=((performance.now()-t1)/100).toFixed(2); return a; }""",i); print(i,r)
run(st,w=390,h=760,dpr=1.0,port=8231)
