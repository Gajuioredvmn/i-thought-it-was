# judge the takes : two recognisers write down what they hear, pauses and pace are measured. same options as gen.py
import sys,os,json,re; sys.path.insert(0,'/home/claude/game/voice'); import vt,ears,numpy as np,soundfile as sf
from gen import *
from opencc import OpenCC
cc=OpenCC('s2t'); VERSION=5
CPS={'gramps':3.8,'rocker':4.6,'twinA':4.8,'twinB':4.8,'vendor':4.4,'chief':4.8,'boss':3.4,'lady':5.4,'station':4.4,'bath':4.2,'anchor':5.2,'grandma':4.4,'sumo':3.0}
def gaps(w,sr):
    n=int(sr*.02); m=len(w)//n; e=np.sqrt((w[:m*n].reshape(m,n)**2).mean(1)); q=e<max(e.max()*.03,1e-4); on=np.where(~q)[0]
    if len(on)==0: return 9,0,.1
    a,b=on[0],on[-1]; g=c=0
    for v in q[a:b+1]:
        c=c+1 if v else 0; g=max(g,c)
    return g*.02,a*.02,(b+1)*.02
_R={}
def like(x,w,sr):  # is it still the same person
    k=x['who']
    if k not in _R: _R[k]=vt.who(*sf.read(REF+k+'.wav',dtype='float32'))
    try: return float(vt.who(w,sr)@_R[k])
    except Exception: return .5
def judge(x,f):
    w,sr=sf.read(f,dtype='float32'); t=text(x); h1=vt.hear(w,sr); h2=ears.ask(f,'Transcribe the audio.',port=9950,n=max(24,len(t)*3)); h2=re.sub(r'<.*?>|language \w+','',h2)
    A=vt.py(t,False); n=max(1,len(A)); p1,p2=vt.per(t,h1[0]),vt.per(t,h2); p=min(p1,p2)*.7+max(p1,p2)*.3 if n>2 else min(p1,p2); tn=min(vt.dist(vt.soft(vt.py(t)),vt.soft(vt.py(h1[0]))),vt.dist(vt.soft(vt.py(t)),vt.soft(vt.py(h2))))/n
    g,a,b=gaps(w,sr); sp=max(.05,b-a); c=n/sp; tg=CPS.get(x['who'],4.8)*(1 if n>4 else .75); dots=len(re.findall('……|，|。|？|！',t[:-1])); cut=(len(w)/sr-b)<.03
    s=p*10+tn*1.5+max(0,abs(np.log(c/tg))-.25)*1.6+max(0,g-.45-.25*bool(dots))*2+(a<.02)*.4+cut*1.0; sim=like(x,w,sr) if not x.get('fx') and n>2 else .6; s+=max(0,.42-sim)*4
    return dict(v=VERSION,sim=round(sim,2),score=round(float(s),2),p1=round(p1,2),p2=round(p2,2),tone=round(tn,2),cps=round(float(c),1),gap=round(float(g),2),on=round(float(a),2),off=round(float(b),2),h1=h1[0],h2=h2.strip(),em=h1[1][2:-2])
if __name__=='__main__':
    a=args(); J=select(a); bad=[]; tot=[]
    for x in J:
        d=load(x); ch=False
        for q in d['takes']:
            if q.get('v')!=VERSION: q.update(judge(x,O+q['f'])); ch=True
        if ch: save(x,d)
        if not d['takes']: continue
        q=min(d['takes'],key=lambda q:q['score']); tot.append(q['score'])
        if q['score']>(a.bad if a.bad is not None else 1.5): bad.append((q['score'],lid(x),x['who'],text(x)[:22],q['h1'][:22],q['h2'][:22],q['cps'],q['gap'],q.get('sim'),len(d['takes'])))
    bad.sort(reverse=True); print(len(tot),'lines judged, median',round(float(np.median(tot)),2) if tot else '','; not good enough',len(bad))
    for b in bad[:70]: print(*b,sep=' | ')
    open('/tmp/bad.txt','w').write('\n'.join(b[1] for b in bad))
