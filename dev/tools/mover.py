# a finger that knows the five moves.  AUTO : one call a frame, through the game's own touch calls.  hand() : the same with the real mouse
AUTO="""window.__auto=()=>{ const W=__W,m=W.mv,id=W.def.id; if(!m){ window.__af=0; return; } window.__af=(window.__af||0)+1; const go=(a,b,k)=>{ const [x0,y0]=W.proj(a),[x1,y1]=W.proj(b); W.touchMove((x1-x0)*k,-(y1-y0)*k); };
 if(id==='mrt'){ if(m.mood==='now'&&m.st==='wait')W.touchEnd(); } if(id==='noodle'&&__af>6)go(m.P[0],m.P[3],.030); if(id==='fruit'&&m.said&&!m.T.ripe){ m.T.ripe=true; } if(id==='office'&&__af>4){ const L=W.pr.line(m.T); go(L[0],L[5],.12); } if(id==='boss')W.veil.a.fill(.03); };"""
ST="""()=>{ const W=__W,m=W.mv; if(!m)return {mv:false,ph:W.ph,mode:W.mode,over:W.over,hold:!!W.hold}; const p=v=>W.proj(v); const L=W.def.id==='office'?W.pr.line(m.T):null; return {mv:true,id:W.def.id,ph:W.ph,mode:W.mode,over:W.over,mood:m.mood,st:m.st,t:m.t,k:m.k,u:m.u,said:!!m.said,ripe:!!m.T.ripe,blind:!!m.blind,a:m.P?p(m.P[0]):L?p(L[0]):null,b:m.P?p(m.P[3]):L?p(L[5]):null,q:p(m.T.q||m.T.p),watch:W.actors.some(a=>a.watching)}; }"""
def hand(pg,pump,W0,H0,at,log=None):
    """the mouse is down at `at` (0..1) and the hand has arrived : finish the move. gives back 'ok','slip','up','lost'"""
    x,y=at[0]*W0,at[1]*H0; ph=None; n=0; quiet=0
    while n<240:
        s=pg.evaluate(ST); n+=1
        if ph is None: ph=s['ph']
        if s['ph']!=ph: pg.mouse.up(); return 'ok'
        if s['mode']!='play' or s['over']: pg.mouse.up(); return 'lost'
        if not s['mv']:
            quiet+=1
            if quiet>3: pg.mouse.up(); return 'slip'
            pump(1,16.7,1); continue
        quiet=0
        i=s['id']
        if i=='mrt':
            if s['mood']=='now' and s['st']=='wait': pg.mouse.up()
        elif i in('noodle','office') and s['t']>.2:
            k=.0165 if i=='noodle' else .05; x+=(s['b'][0]-s['a'][0])*W0*k; y+=(s['b'][1]-s['a'][1])*H0*k; pg.mouse.move(x,y)
        elif i=='fruit' and s['said'] and not s['ripe']: pg.mouse.up(); return 'dull'
        elif i=='boss' and s['blind']: pg.mouse.up(); return 'blind'
        pump(1,16.7,1)
    pg.mouse.up(); return 'long'
def wipe(pg,x,y,W0,H0,pump):
    cx,cy=x*W0,y*H0; pg.mouse.move(max(4,cx-.16*W0),cy-18); pg.mouse.down()
    for j in range(3):
        for k in range(7): f=k/6 if j%2==0 else 1-k/6; pg.mouse.move(min(W0-4,max(4,cx+(f-.5)*.34*W0)),cy-18+j*18)
        pump(1,16.7,1)
    pg.mouse.up()
