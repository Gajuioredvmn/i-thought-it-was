from play import *
from mover import *
from PIL import Image
import time
W0,H0=390,760
def st(pg,pump):
    ims=[]; T0=time.time()
    def shot(tag=''):
        pg.evaluate('()=>{window.__skip=0}'); pump(1,8); pg.wait_for_timeout(40); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB').resize((234,456))); pg.evaluate('()=>{window.__skip=1}')
    pg.evaluate('()=>{window.__skip=1; __game.save.taught=true; __game.save.far=4; __game.title();}'); pump(6); pg.wait_for_timeout(100); shot('title'); pg.evaluate('()=>__game.endless()')
    for i in range(14): pump(3); pg.wait_for_timeout(100)
    pg.wait_for_timeout(700); R={}; holding=False; last=-1; h=None; n=0; miss=16
    for it in range(700):
        pump(3,33.3,3); s=pg.evaluate("()=>{const W=__W,T=(W.targets||[]).find(t=>t.live!==false);let p=null;if(T&&T.p)p=W.proj(T.q||T.p);const m=W.pr.things&&W.pr.things.find(t=>t.kind==='man');const mp=m?W.proj(m.q):null;return{m:W.mode,id:W.def.id,ph:W.ph,blk:!!W.blk,p,mp,over:W.over,s:W.s,sc:document.querySelector('#lamps em').textContent,w:W.actors.some(a=>a.watching),news:!document.querySelector('#news').hidden,rt:+(W.rt/W.rT).toFixed(2),err:window.__log.length}}")
        key=(s['id'],s['sc'],s['m']); 
        if key!=last: print(round(time.time()-T0),key,s['rt'],flush=True); last=key; n+=1; 
        if n in(3,5,7,9) and h!=n and not s['blk']: shot(); h=n
        if s['news']: pg.wait_for_timeout(1000); shot('news'); break
        if s['m']=='play' and not s['blk'] and not s['over']:
            tgt=s['mp'] if n>miss else s['p']
            if n<=miss and not holding and not s['w'] and s['s']<.05:
                q=pg.evaluate("()=>{ const W=__W; const L=W.targets.filter(t=>t.live!==false); if(!L.length)return null; const T=L.find(t=>!t.heard)||L[0]; return W.proj(T.q||T.p); }")
                if not q: continue
                if s['id']=='boss': wipe(pg,q[0],q[1],W0,H0,pump)
                pg.mouse.move(q[0]*W0,q[1]*H0); pg.mouse.down(); pg.wait_for_timeout(130); z=0
                while z<40 and not pg.evaluate("()=>!!__W.mv") and pg.evaluate("()=>!!__W.hold"): pump(1,16.7,1); z+=1
                r=hand(pg,pump,W0,H0,q); R[s['id']+':'+r]=R.get(s['id']+':'+r,0)+1; continue
            if not holding and not s['w'] and s['s']<.05 and tgt: pg.mouse.move(tgt[0]*W0,tgt[1]*H0); pg.mouse.down(); pg.wait_for_timeout(125); holding=True; t0=it; k0=key
            elif holding and (s['w'] or key!=k0 or it-t0>24): pg.mouse.up(); holding=False
        elif holding: pg.mouse.up(); holding=False
    print('moves',R); w,h_=234,456; W=Image.new('RGB',(w*len(ims),h_)); [W.paste(x,(i*w,0)) for i,x in enumerate(ims)]; W.save('/home/claude/game/prev/end2.jpg',quality=88)
run(st,w=W0,h=H0,dpr=1.0,port=8221)
