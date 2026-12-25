"""drive the real page headlessly. usage: play.py out script.js [w h dpr]"""
import sys,json,time; from shot import *
def run(steps,w=412,h=840,dpr=1.25,port=8131,save=None):
    s=serve('/home/claude/game/src',port)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,has_touch=True); pg=cx.new_page(); logs=[]; pg.on('console',lambda m:logs.append(m.type+': '+m.text) if 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e:logs.append('PE '+str(e)))
        if save: pg.add_init_script("try{localStorage.setItem('emergency-button-v1',%s)}catch(e){}"%json.dumps(json.dumps(save)))
        # take over the clock : no realtime loop, we step it
        pg.add_init_script("window.__raf=window.requestAnimationFrame; window.__q=[]; window.requestAnimationFrame=f=>{window.__q.push(f);return 1;}; window.__now=0; window.__fixed=1; window.__pump=(n,dt=16.67)=>{ for(let i=0;i<n;i++){ window.__now+=dt; const q=window.__q; window.__q=[]; for(const f of q) f(window.__now); } };")
        pg.goto(f'http://127.0.0.1:{port}/index.html')
        def pump(n,dt=33.3,chunk=6):
            while n>0: k=min(chunk,n); pg.evaluate(f'window.__pump({k},{dt})'); pg.wait_for_timeout(1); n-=k
        t0=time.time()
        while not pg.evaluate('!!window.__ready') and time.time()-t0<90: pump(1); pg.wait_for_timeout(120)
        r=steps(pg,pump); print('\n'.join(l[:500] for l in logs[:14])); print('game log',pg.evaluate('window.__log')); b.close(); s.shutdown(); return r
if __name__=='__main__': pass
