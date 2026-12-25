from play import *
import sys
from PIL import Image
idx=int(sys.argv[1]); kind=sys.argv[2]; times=[float(x) for x in sys.argv[3].split(',')]; out=sys.argv[4]
def st(pg,pump):
    def adv(sec): 
        n=max(1,int(sec*30)); pg.evaluate('()=>{window.__skip=1}'); 
        if n>1: pump(n-1,33.3,2)
        pg.evaluate('()=>{window.__skip=0}'); pump(2)
    pg.evaluate("async(i)=>{ const g=__game; g.save.taught=true; await g.W.prepare(g.STAGES[i]); g.stage(i,true);}",idx); pump(30); pg.wait_for_timeout(700); adv(2.6); pg.evaluate("()=>{const W=__W; W.lens.clear(1); W.lens.fogRate=0; __game.UI.prompt(); W.actors.forEach(a=>{a.gen=null;}); }"); pump(2)
    if kind.startswith('touch'):
        b=kind.split(':')[1] if ':' in kind else 'chest'
        pg.evaluate("""(b)=>{const W=__W; const a=W.actors[W.actors.length-1]; const c=a.c; const V=W.btn.position.constructor; const m=c.meta; const p= b==='face'?c.toWorld(new V(m.H[0],m.H[1]-.05*m.S,m.H[2]+.17*m.S),'head'): b==='belly'?c.toWorld(new V(.02,.17,.2),'belly'): c.toWorld(new V((m.dots[1]||[.0,.395])[0],(m.dots[1]||[0,.395])[1],.13),'chest'); const [x,y]=W.proj(p); W.touchHold(x,1-y);}""",b)
        pg.evaluate('()=>{window.__skip=1}'); k=0
        while pg.evaluate("()=>__W.mode")=='play' and k<60: pump(1); k+=1
    elif kind=='caught': pg.evaluate("()=>{const W=__W; W.tgt={type:'button'};W.hold=W.tgt;W.s=.75;W.actors.forEach(a=>{a.eyesOpen=true;a.look='player';}); W.alert=1.0; W.watch=1;}"); pg.evaluate("()=>{__W.ev.push(['caught',__W.actors[0]]);}"); pump(1)
    elif kind=='faint': pg.evaluate("()=>{__W.ev.push(['faint']);}"); pump(1)
    elif kind=='clear': pg.evaluate("()=>{const W=__W; W.ph=3; W.tgt={type:'button'};W.hold=W.tgt;W.s=1;W.push=1; W.clock=31.4; W.minD=.012; W.ev.push(['press',3]);}"); pump(1)
    ims=[]; t=0
    for T in times:
        adv(max(.034,T-t)); t=T; 
        if pg.evaluate("()=>!document.querySelector('#news').hidden"): pg.wait_for_timeout(1100)
        pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
    w,h=ims[0].size; c=min(6,len(ims)); W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save(f'/home/claude/game/prev/{out}.jpg',quality=86)
run(st,w=330,h=672,dpr=1.0)
