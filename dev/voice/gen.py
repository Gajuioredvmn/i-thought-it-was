# record the lines : gen.py [--who a,b] [--pack p,q] [--news|--talk] [--match re] [--seeds 1,2] [--steps 10] [--bad x] [--ids file]   (judging is a separate step : score.py)
import sys,os,time,json,hashlib,re,argparse; sys.path.insert(0,'/home/claude/game/voice'); import numpy as np,soundfile as sf
from lines import L
from opencc import OpenCC
T2S=OpenCC('t2s').convert; FIX=[('著','着'),('滷','魯'),('檯','台'),('牠','它'),('祂','他')]
def spoken(t):  # what the model is given : simplified characters, it knows those best
    for a,b in FIX: t=t.replace(a,b)
    return T2S(t)
O='/home/claude/vo/out/'; REF='/home/claude/vo/cast/'; os.makedirs(O,exist_ok=True)
def lid(x): return x['who']+'_'+hashlib.md5((x['who']+'|'+x['shown']).encode()).hexdigest()[:10]
def text(x):
    t=x['say'] or x['shown']; return t.replace('\n','')
def load(x):
    f=O+lid(x)+'.json'; d=json.load(open(f)) if os.path.exists(f) else None
    if not d or d['say']!=text(x): d={'who':x['who'],'shown':x['shown'],'say':text(x),'takes':[]}
    return d
def save(x,d): json.dump(d,open(O+lid(x)+'.json','w'),ensure_ascii=False)
def style(x): return '('+(x['style']+'，' if x['style'] else '')+'咬字清楚)'
def select(a):
    J=[x for x in L if not x.get('src')]
    if a.who: J=[x for x in J if x['who'] in a.who.split(',')]
    if a.pack: J=[x for x in J if (x['pack'] or 'gramps') in a.pack.split(',')]
    if a.news: J=[x for x in J if x.get('news')]
    if a.talk: J=[x for x in J if not x.get('news')]
    if a.match: J=[x for x in J if re.search(a.match,x['shown']+' '+(x['say'] or ''))]
    if a.ids: S=set(open(a.ids).read().split()); J=[x for x in J if lid(x) in S]
    return J
def args(extra=()):
    p=argparse.ArgumentParser()
    for k in('who','pack','match','ids'): p.add_argument('--'+k)
    p.add_argument('--news',action='store_true'); p.add_argument('--talk',action='store_true'); p.add_argument('--seeds',default='1'); p.add_argument('--steps',type=int,default=10); p.add_argument('--bad',type=float); p.add_argument('--batch',type=int,default=16)
    return p.parse_args()
if __name__=='__main__':
    import pyvox; a=args(); J=select(a); v=pyvox.Vox(); T0=time.time(); tot=0; Q=[]
    for sd in [int(q) for q in a.seeds.split(',')]:
        for x in J:
            d=load(x)
            if any(q['seed']==sd and q.get('by')=='py' for q in d['takes']): continue
            if a.bad is not None and any(q.get('score',99)<=a.bad for q in d['takes']): continue
            t=text(x); n=len(re.sub(r'[^\u4e00-\u9fff]','',t)); Q.append((sd,n,x))
    Q.sort(key=lambda q:(q[0],q[1])); print(len(J),'lines',len(Q),'takes to make',flush=True); k=0
    while k<len(Q):
        b=[]; room=0
        while k<len(Q) and len(b)<a.batch and (room+Q[k][1]*2.4+11<=900 or not b) and (not b or Q[k][1]<=b[0][1]*1.6+4): b.append(Q[k]); room+=Q[k][1]*2.4+11; k+=1
        t0=time.time(); W,e=v.say([dict(text=spoken(style(x)+text(x)),ref=REF+x['who']+'.wav',seed=sd,n=int(max(15,n*2.4+11))) for sd,n,x in b],steps=a.steps)
        for (sd,n,x),w in zip(b,W):
            d=load(x); d['takes']=[q for q in d['takes'] if not(q['seed']==sd and q.get('by')=='py')]; q=dict(seed=sd,by='py',f=f'{lid(x)}_p{sd}.wav',style=style(x),steps=a.steps,dur=round(len(w)/v.sr,2)); sf.write(O+q['f'],w,v.sr,subtype='PCM_16'); d['takes'].append(q); save(x,d); tot+=q['dur']
        print(f"{k}/{len(Q)} batch {len(b)} up to {b[-1][1]} characters, {time.time()-t0:.0f}s ; {tot:.0f}s of sound in {time.time()-T0:.0f}s",flush=True)
