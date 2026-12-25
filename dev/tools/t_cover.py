# goes through every scene fast and lists each line that was asked for but has no recording : t_cover.py [part]
from play import *
import play,sys,collections
play.ARGS=[a for a in ARGS]+['--autoplay-policy=no-user-gesture-required']
part=sys.argv[1] if len(sys.argv)>1 else 'all'; ID=['mrt','noodle','fruit','office','boss']
AIM={'mrt-hair':('head',(0,.165,-.02)),'mrt-body':('uarmL',None),'noodle-body':('farmL',None),'fruit-arm':('farmL',None),'fruit-body':('chest',(0,.36,.14)),'office-body':('chest',(0,.36,.15)),'boss-body':('chest',(.10,.42,.14))}
def st(pg,pump):
    pg.evaluate("()=>{window.__skip=1;window.__vox=[];document.body.click();}"); pg.wait_for_timeout(1500); print('context',pg.evaluate("async()=>{ for(let i=0;i<100&&!window.__all;i++)await new Promise(r=>setTimeout(r,200)); return [window.__all]; }")); pg.wait_for_timeout(2500)
    got=collections.OrderedDict()
    def grab(tag):
        n=0
        for k,ok in pg.evaluate("()=>{const v=__vox.slice();__vox.length=0;return v;}"):
            n+=1
            if not ok and k not in got: print('   MISSING',k,'in',tag,flush=True)
            got[k]=ok
        return n
    def setup(i,sd=300,ph=2): pg.evaluate("""async([i,sd,ph])=>{ const g=__game,W=g.W; g.save.taught=true; const d=g.STAGES[i]; await W.prepare(d); g.go(async()=>{}); g._cur(i); for(const q of['#menu','#prompt','#sub','#ring','#noren','#news','#pa'])document.querySelector(q).hidden=true; W.setStage(d,sd,ph); W.noClock=true; W.mode='play'; W.over=false; W.alertMul=0; W.lens.U.white.value=0; W.lens.U.tdark.value=0; W.lens.fill(.9); g.UI.hud.set(d.id); }""",[i,sd,ph]); pump(4,33.3,4)
    def to(c,mx=700):
        n=0
        while n<mx and not pg.evaluate(c): pump(3,50,3); n+=3
        return n
    NEWS="()=>!document.querySelector('#news').hidden"
    if part in('all','take'):
        T=pg.evaluate("()=>1"); V={'mrt-ring':3,'mrt-hair':1,'mrt-body':1,'noodle-egg':3,'noodle-body':1,'fruit-melon':3,'fruit-arm':1,'fruit-body':1,'office-wig':3,'office-body':1,'boss-nose':3,'boss-body':1}
        for key,nv in V.items():
            i=ID.index(key.split('-')[0])
            for v in range(nv):
                for who in ((0,1) if i==1 else (0,)):
                    setup(i); pg.evaluate("([k,v])=>{ const s=__game.save; if(v)s.clips[k]={n:1,v:v-1,r:[]}; else delete s.clips[k]; }",[key,v])
                    pg.evaluate("""([key,who])=>{ const W=__W,g=__game,a=W.actors[Math.min(who,W.actors.length-1)]; for(const x of W.actors){x.gen=null;x.eyesOpen=false;x.look='away';} const hd=/ring|hair|egg|melon|wig|nose/.test(key); const b=hd?'head':/arm/.test(key)?'farmL':'chest'; const p=hd?a.c.headWorld().add({x:0,y:0,z:.10}):a.c.toWorld(W.cam.position.clone().set(.02,.38,.14),'chest'); W.arm.tip.copy(p); W.arm.dir.set(.3,.1,.94).normalize(); W.s=1; W.over=true; g.go(()=>g.arrest({a,bone:b,at:0,d:-.001,tag:/hair/.test(key)?'hair':'x'})); }""",[key,who])
                    n=to(NEWS); pg.wait_for_timeout(750); pump(4); pg.wait_for_timeout(60); grab(f'{key} {v} {who}')
    if part in('all','ex'):
        for i in range(5):
            for e in pg.evaluate("async(i)=>{const m=await import('./js/news.js');return m.EXC[i].map(e=>e.k);}",ID[i]):
                for who in ((0,1) if i==1 else (0,)):
                    setup(i); pg.evaluate("([k,who])=>{ window.__ex=k; const W=__W,g=__game,a=W.actors[who]; const T=W.targets.find(t=>t.live!==false); const [x,y]=W.proj(T.q||T.p); W.touchHold(x,1-y); W.s=.5; W.sync(.016); a.eyesOpen=true; a.look='player'; W.over=true; g.go(()=>g.busted(a)); }",[e,who]); to(NEWS); pg.wait_for_timeout(700); grab(e)
    if part in('all','rest'):
        for i in range(5):
            setup(i); pg.evaluate("()=>{ __game.go(__game.faint); }"); to(NEWS); pg.wait_for_timeout(700); grab('faint '+ID[i])
            setup(i); pg.evaluate("()=>{ const W=__W; W.score=[{},{},{}]; __game.go(__game.cleared3); }"); to("()=>!document.querySelector('#pa').hidden"); pg.wait_for_timeout(200); grab('clear '+ID[i])
            pg.evaluate("(i)=>{ document.querySelector('#pa').hidden=true; __game.stage(i); }",i); pg.wait_for_timeout(4200); 
            for _ in range(60): pump(2,50,2); pg.evaluate("()=>{ if(__W.mode==='intro'){ __W.wiped=.5; } }"); pg.wait_for_timeout(5)
            to("()=>__W.mode==='play'"); grab('intro '+ID[i])
            for name in pg.evaluate("async(id)=>{ const m=await import('./js/news.js'); return [...m.MISS[id],...m.NAP,...m.MOVE[id],...Object.values(m.DECOY).flat(),...m.EXL.map(x=>x[1]),'手指濕了，越擦越花']; }",ID[i]): pg.evaluate("([t])=>{ __W.ev.push(['line',[t,1]]); }",[name]); pump(1)
            grab('small talk '+ID[i])
        for t in('（夢話）一顆一百五……','（夢話）不要敲……'): setup(2); pg.evaluate("(t)=>{ __W.ev.push(['line',[t,1]]); }",t); pump(1)
        grab('dream'); setup(3); pg.evaluate("async()=>{ const a=await import('./js/audio.js'); for(let i=0;i<8;i++)a.say.phone('chief'); }"); grab('phone')
        pg.evaluate("async()=>{ const a=await import('./js/audio.js'); for(const n of['rocker','twinA','twinB','vendor','chief','boss']){a.say.hm(n);a.say.eh(n);} a.say.eh('gramps'); a.say.choo('boss'); }"); grab('sounds')
        pg.evaluate("()=>{ __game.finale(); }"); pg.wait_for_timeout(4500); to("()=>__W.fin",300); pg.evaluate("()=>{ const W=__W; W.hold=null; const cl={a:W.actors[0],bone:'belly',at:0,d:-.01}; W.ev.push(['touch',cl]); }"); to(NEWS,1500); pg.wait_for_timeout(800); grab('finale')
        pg.evaluate("()=>{ __game.title(); }"); pg.wait_for_timeout(300); pump(6); pg.evaluate("()=>{ __W.wiped=.4; }"); pump(60,33,6); grab('title')
    json.dump(got,open('/tmp/cover_%s.json'%part,'w'),ensure_ascii=False); print(len(got),'different lines asked for,',sum(1 for v in got.values() if not v),'missing')
run(st,w=240,h=460,dpr=1.0,port=8295)
