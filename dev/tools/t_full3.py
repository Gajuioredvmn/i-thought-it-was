# plays the real page through real touches, from the title to the bed. t_full2.py [startStage]
from play import *
from PIL import Image
import sys
import time
from mover import *
start=int(sys.argv[1]) if len(sys.argv)>1 else -1
W0,H0=390,760
def st(pg,pump):
    ims=[]; T0=time.time()
    def shot(tag):
        pg.evaluate('()=>{window.__skip=0}'); pump(1,8); pg.wait_for_timeout(50); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB').resize((234,456))); pg.evaluate('()=>{window.__skip=1}'); print(round(time.time()-T0),tag,flush=True)
    pg.evaluate('()=>{window.__skip=1}')
    if start>=0: pg.evaluate("(i)=>{__game.save.taught=i>0;__game.stage(i);}",start)
    R={}; holding=False; lastw=None; last=''; stuck=0; wiped=0; shots=set()
    for it in range(1500):
        pump(4,33.3,4)
        s=pg.evaluate("""()=>{ const W=__W,q=s=>{const e=document.querySelector(s);return e&&!e.hidden;}; const T=W.targets&&W.targets.find(t=>t.live!==false); let p=null; if(T&&T.p){const [x,y]=W.proj(T.q||T.p);p=[x,y];} return {m:W.mode,id:W.def&&W.def.id,ph:W.ph,blk:!!W.blk,p,over:W.over,s:W.s,w:W.wiped,news:q('#news'),pa:q('#pa'),noren:q('#noren'),go:!!document.querySelector('#pa .go')&&!document.querySelector('#pa .go').hidden,watch:W.actors.some(a=>a.watching),fin:!!W.fin,heat:+W.heat.toFixed(2),h1:q('#news')?document.querySelector('#news h1').textContent:'',menu:q('#menu'),prompt:q('#prompt')?document.querySelector('#prompt span').textContent:'',score:W.score&&W.score.length}; }""")
        key=f"{s['m']}|{s['id']}|{s['ph']}|{s['news']}|{s['pa']}|{s['fin']}"
        if key!=last: print(round(time.time()-T0),key,s['heat'],s['prompt'],s['h1'],flush=True); last=key; stuck=0
        else: stuck+=1
        if stuck>(420 if s['fin'] or s['id']=='sumo' else 420): print('STUCK',s); shot('stuck'); break
        if s['noren']: pg.wait_for_timeout(40)
        if s['news']:
            pg.wait_for_timeout(900); shot('news '+s['h1'])
            if s['id']=='sumo':
                pg.click('#news .go'); pump(30); pg.wait_for_timeout(200); shot('title again'); break
            pg.click('#news .go'); pg.wait_for_timeout(50); continue
        if s['pa']:
            if s['go']:
                shot('pa'); pg.click('#pa .go'); pg.wait_for_timeout(50)
            else: pg.wait_for_timeout(120)
            continue
        if s['m'] in('intro','title') and s['w']<.42 and not holding and not s['noren']:
            wiped+=1; y0=[300,180,430][wiped%3]; pg.mouse.move(40,y0); pg.mouse.down()
            for k in range(1,26): pg.mouse.move(40+(k%8)*44 if (k//8)%2==0 else 350-(k%8)*44,y0+k*8)
            pg.mouse.up(); continue
        if s['m'] in('play','title') and s['p'] and not s['blk'] and not s['over'] and (s['m']=='play' or s['w']>.30):
            if s['m']=='play' and not s['fin'] and not holding and lastw!=(s['id'],s['ph']):
                lastw=(s['id'],s['ph']); yy=s['p'][1]*H0; pg.mouse.move(24,yy); pg.mouse.down()
                for k in range(1,34): pg.mouse.move(24+k*10,yy+3*((k%5)-2)); pump(1,16)
                pg.mouse.up(); pump(2,16); shot(f"{s['id']}{s['ph']}"); continue
            if not holding and not s['watch'] and s['s']<.05:
                if s['m']=='play' and not s['fin']:
                    q=pg.evaluate("()=>{ const W=__W; const L=W.targets.filter(t=>t.live!==false); const T=L.find(t=>!t.heard)||L[0]; return W.proj(T.q||T.p); }")
                    if s['id']=='boss': wipe(pg,q[0],q[1],W0,H0,pump)
                    pg.mouse.move(q[0]*W0,q[1]*H0); pg.mouse.down(); pg.wait_for_timeout(130); n=0
                    while n<40 and not pg.evaluate("()=>!!__W.mv") and pg.evaluate("()=>!!__W.hold"): pump(1,16.7,1); n+=1
                    r=hand(pg,pump,W0,H0,q); R[s['id']+':'+r]=R.get(s['id']+':'+r,0)+1; continue
                pg.mouse.move(s['p'][0]*W0,s['p'][1]*H0); pg.mouse.down(); pg.wait_for_timeout(130); holding=True; hold0=(s['ph'],s['id'],it)
            elif holding and (s['watch'] or (s['ph'],s['id'])!=hold0[:2] or it-hold0[2]>22): pg.mouse.up(); holding=False
        elif holding: pg.mouse.up(); holding=False
    print('moves',R); w,h=234,456; c=8
    if ims:
        W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save('/home/claude/game/prev/full3.jpg',quality=86)
run(st,w=W0,h=H0,dpr=1.0,port=8211)
