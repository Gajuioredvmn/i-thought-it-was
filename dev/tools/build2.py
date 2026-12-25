import sys,time,numpy as np,pickle
sys.path.insert(0,'.')
from chars2 import *
def paint(P,H,v,n):
    col=np.tile(np.array(P['col'],np.float32),(len(v),1))
    for L in P['paint']:
        if L[0]=='fn': col=np.asarray(L[1](v,n,col),np.float32)
        elif L[0]=='band':
            _,z,w,cc=L; q=np.clip((w-np.abs(v[:,2]-z))/.0015+.5,0,1)[:,None]*(v[:,1]>-.10)[:,None]; col=col*(1-q)+np.array(cc)*q
        else:
            cc,r,colr,st=L; q=np.exp(-(((v-np.array(cc))/np.array(r))**2).sum(1)); q=np.clip(q*st,0,1) if st<=1 else np.clip((q-.30)/.22,0,1); col=col*(1-q[:,None])+np.array(colr,np.float32)*q[:,None]
    return col.astype(np.float32)
if __name__=='__main__':
    for n in sys.argv[1:]:
        t=time.time(); c=ALL2[n](); out=[]
        for P in c.parts:
            v,f,nn=P['model'].mesh(P['lo'],P['hi'],P['res'],P['tris']); out.append(dict(name=P['name'],mat=P['mat'],v=v,f=f,n=nn,col=paint(P,c.H,v,nn)))
        cv=getattr(c,'cover',())
        if cv:
            sm=[P['model'] for P in c.parts if P['name'] in cv]; sk=out[0]; dd=np.min([m.eval(sk['v']) for m in sm],axis=0); hid=dd<getattr(c,'hidet',-.006); keep=~hid[sk['f']].all(1); f2=sk['f'][keep]; u=np.unique(f2); rm=np.full(len(sk['v']),-1); rm[u]=np.arange(len(u)); sk['f']=rm[f2].astype(np.int32)
            for k in('v','n','col'): sk[k]=sk[k][u]
            d3=np.min([m.eval(sk['v']) for m in sm],axis=0); near=(d3<.003)&(d3>-.02); sk['v'][near]-=sk['n'][near]*.004
        pickle.dump(dict(name=n,parts=out,face=c.face,H=c.H,S=c.S),open(f'/tmp/m_{n}.pkl','wb')); print(n,[(o['name'],len(o['v']),len(o['f'])) for o in out],round(time.time()-t,1),flush=True)
