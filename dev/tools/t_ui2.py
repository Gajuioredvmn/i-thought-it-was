from play import *
from PIL import Image
W0,H0=390,760
def st(pg,pump):
    ims=[]; pg.set_default_timeout(5000)
    def shot(w=60):
        pg.evaluate('()=>{window.__skip=0}'); pump(2,12); pg.wait_for_timeout(w); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB').resize((312,608))); pg.evaluate('()=>{window.__skip=1}')
    def start(i,ph=1): pg.evaluate("async([i,ph])=>{ window.__skip=1; const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#pa'])document.querySelector(q).hidden=true; W.lens.U.white.value=0; W.setStage(d,31+i,ph); W.noClock=true; W.mode='play'; W.over=false; W.lens.fill(.9); g.UI.hud.set(d.id); }",[i,ph]); pump(20,33.3,20)
    def man(): pg.evaluate("()=>{const W=__W; for(const a of W.actors){a.eyesOpen=false;a.look='away';a.gen=null;} const T=W.pr.things.filter(t=>t.kind==='man'&&t.live!==false).pop(); const [x,y]=W.proj(T.q); W.touchHold(x,1-y);}")
    print('a',flush=True); start(1); print('b',flush=True); pg.evaluate("()=>{const W=__W;W.score=[{blind:1,quick:1},{blind:1},{quick:1}];W.ph=3;__game.go(__game.cleared3)}"); 
    for i in range(30): pump(6,33.3,6); pg.wait_for_timeout(40)
    print('c',flush=True); pg.wait_for_timeout(2600); shot(300); print('d',flush=True)
    for i,tot in((3,760),(1,420)):
        start(i); man(); 
        n=0
        while n<tot:
            k=6; pump(k,33.3,k); n+=k
            if pg.evaluate("()=>!document.querySelector('#news').hidden"): break
        print(i,n,pg.evaluate("()=>[document.querySelector('#news').hidden,__W.mode,__W.over,__W.hold&&__W.hold.type,__W.s,__W.tgt&&__W.tgt.type,__log.join(';')]"),flush=True); pg.wait_for_timeout(1300); shot(200)
    try: pg.click('#news .alt')
    except Exception as e: print('noclick')
    pg.wait_for_timeout(400); shot(300); pg.evaluate("()=>(document.querySelector('.book')||document.body).scrollTo(0,520)"); pg.wait_for_timeout(100); shot(200)
    w,h=312,608; c=len(ims); W=Image.new('RGB',(w*c,h)); [W.paste(x,(i*w,0)) for i,x in enumerate(ims)]; W.save('/home/claude/game/prev/ui2.jpg',quality=88)
run(st,w=W0,h=H0,dpr=1.0,port=8251)
