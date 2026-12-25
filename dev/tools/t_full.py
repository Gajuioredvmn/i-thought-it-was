from play import *
import time as T
from PIL import Image
def st(pg,pump):
    import sys
    pg.evaluate('(n)=>{window.__from=n}',int(sys.argv[1]) if len(sys.argv)>1 else 0)
    pg.evaluate("()=>{ __game.save.taught=true; window.__auto=()=>{ const W=__W,g=__game; if(W.mode==='play'&&!W.over){ if(W.lens._puff>.3){ W.blind=30; W.lens._puff=0; } W.blind=Math.max(0,(W.blind||0)-1); const see0=W.win&&!W.actors.some(a=>a.watching)&&!W.blind&&W.latch!==true; W.seeN=see0?(W.seeN||0)+1:0; const see=W.seeN>9||(see0&&W.hold); if(see&&!W.hold&&!(W.cool>0)){ const [x,y]=W.proj(W.btnTip()); W.touchHold(x,1-y);} else if(!see&&W.hold){W.touchEnd();W.cool=8;} W.cool=Math.max(0,(W.cool||0)-1); } }; const r0=window.requestAnimationFrame; }")
    pg.evaluate("()=>{__game.stage(+(window.__from||0));window.__skip=1;}"); names=[]; seen=set(); t0=T.time(); shots=0; lastmode=''; ev=[]
    while T.time()-t0<520:
        pg.evaluate("()=>{for(let i=0;i<2;i++){__auto();__pump(1,33.3);}}")
        s=pg.evaluate("()=>{const W=__W;const pa=document.querySelector('#pa'),nw=document.querySelector('#news');return {id:W.def.id,mode:W.mode,ph:W.ph,pa:!pa.hidden,go:!!document.querySelector('#pa .go:not([hidden])'),news:!nw.hidden,wiped:W.wiped,clk:W.clock,heat:W.heat,h1:nw.hidden?'':(document.querySelector('.hd h2')||{}).textContent};}")
        if s['mode']=='intro' and s['wiped']<.4: pg.evaluate("()=>{__W.wiped=.6;__W.lens.clear(.8);}")
        key=(s['id'],s['ph'],s['mode'])
        if key not in seen: seen.add(key); ev.append(f"{s['id']} ph{s['ph']} {s['mode']} t={s['clk']:.1f} heat={s['heat']:.2f}")
        if s['pa'] and s['go'] :
            if ('pa',s['id']) not in seen:
                seen.add(('pa',s['id'])); pg.evaluate("()=>{window.__skip=0;__pump(1,16)}"); pg.wait_for_timeout(500); p=f"/home/claude/game/prev/f_{s['id']}.png"; pg.screenshot(path=p); names.append(p); pg.evaluate("()=>{window.__skip=1;document.querySelector('#pa .go').click();}"); pg.wait_for_timeout(700)
        if s['news']:
            pg.evaluate("()=>{window.__skip=0}"); pg.wait_for_timeout(1300); p=f"/home/claude/game/prev/f_news_{len(names)}.png"; pg.screenshot(path=p); names.append(p); ev.append('NEWS '+s['id']+' '+s['h1']); 
            if s['mode']=='idle' and '推' in s['h1']: break
            pg.evaluate("()=>{window.__skip=1;document.querySelector('#news .go').click();}"); pg.wait_for_timeout(700)
        if len(names)>14: break
    print('\n'.join(ev)); ims=[Image.open(n).convert('RGB') for n in names]
    if ims:
        w,h=ims[0].size; c=min(6,len(ims)); W=Image.new('RGB',(w*c,h*((len(ims)+c-1)//c))); [W.paste(x,((i%c)*w,(i//c)*h)) for i,x in enumerate(ims)]; W.save('/home/claude/game/prev/full.jpg',quality=86)
run(st,w=330,h=672,dpr=1.0)
