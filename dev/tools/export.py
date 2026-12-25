"""export.py name... : /tmp/b_name.pkl -> src/a/name.bin (skinned, packed)"""
import sys; sys.path.insert(0,'.')
import numpy as np, pickle, pack
from chars import ALL, zray
from anatomy import skeleton
BONES=['root','hip','spine','belly','chest','pecL','pecR','neck','head','uarmL','farmL','handL','uarmR','farmR','handR']
MATID=dict(cloth=0,hair=50,hairw=70,skin=128,nail=150,plastic=170,redcap=185,metal=225,gold=250)
SIG=dict(root=.03,hip=.045,spine=.05,belly=.05,chest=.045,pecL=.022,pecR=.022,neck=.03,head=.03,uarmL=.030,uarmR=.030,farmL=.018,farmR=.018,handL=.014,handR=.014)
def weights(model,v):
    D=model.each(v); B=len(BONES); W=np.full((len(v),B),1e3,np.float32)
    for j,(q,b) in enumerate(zip(model.pr,model.bone)):
        if q.op!=0: continue
        i=BONES.index(b); W[:,i]=np.minimum(W[:,i],np.maximum(D[:,j],0))
    mn=W.min(1,keepdims=True); sig=np.array([SIG[b] for b in BONES])[None]
    w=np.exp(-((W-mn)/sig)**1.0*1.6); w[W>900]=0
    return w
def smoothw(w,f,n,it=2):
    import scipy.sparse as sp
    E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; deg=np.asarray(A.sum(1)).ravel()+1e-6
    for _ in range(it): w=.4*w+.6*(A@w)/deg[:,None]
    return w
def top4(w):
    w=w/w.sum(1,keepdims=True); idx=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,idx,1); ww/=ww.sum(1,keepdims=True); q=np.floor(ww*255).astype(int); q[:,0]+=255-q.sum(1); return idx.astype(np.uint8),q.astype(np.uint8)
def mouthplate(c,nx=33,ny=25):
    F=c.face; S=c.S; H=np.array(c.H); mx,my,hw,hh=F['mouth']; hw*=1.75; hh=max(hh*2.3,.05)
    X,Y=np.meshgrid(np.linspace(-hw,hw,nx),np.linspace(my+hh*.62,my-hh*1.0,ny)); P=zray(c.headmodel,np.stack([X.ravel(),Y.ravel()],1)); N=c.headmodel.normals(P,e=.004)
    P=P+N*.0012; return (P*S+H),N,dict(nx=nx,ny=ny,hw=hw*S,cy=float(my*S+H[1]),top=float((my+hh*.62)*S+H[1]),bot=float((my-hh)*S+H[1]))
def brow_mesh(c,q,nn):
    from sdf import Model
    F=c.face; S=c.S; H=np.array(c.H); m=Model(); rng=np.random.RandomState(1); pts=np.array([a*S+H for a in q]); N=np.array(nn); r0=np.array(F['browr'])*S
    # smooth curve through control points
    t=np.linspace(0,1,15); k=np.linspace(0,1,len(pts)); 
    def interp(A,t): 
        A=np.array(A); c_=np.polyfit(k,A,min(2,len(k)-1)); return np.stack([np.polyval(c_[:,i],t) for i in range(A.shape[1])],1) if A.ndim>1 else np.polyval(c_,t)
    C=interp(pts,t); NN=interp(N,t); NN/=np.linalg.norm(NN,axis=1,keepdims=True); R=np.clip(np.interp(t,k,r0),.001,None)
    m.poly([C[i]+NN[i]*R[i]*.35 for i in range(15)],[R[i]*.62 for i in range(15)],k=.003)
    long=F.get('browlong',0)
    for j in range(26 if not long else 22):
        i=rng.randint(0,13); a=C[i]+np.array([0,rng.uniform(-.8,.5)*R[i],0])+NN[i]*R[i]*.3; tg=C[min(i+2,14)]-C[i]; tg/=np.linalg.norm(tg)+1e-9
        if long: L=.030+.020*i/13+rng.uniform(0,.012); p1=a+NN[i]*.014+tg*.008+np.array([0,.003,0]); p2=p1+tg*.010+np.array([0,-L*.55,.003]); p3=p2+np.array([tg[0]*.008,-L*.6,-.006]); m.poly([a,p1,p2,p3],[.0046,.0052,.0042,.0012],k=.003)
        else: L=R[i]*rng.uniform(2.0,3.2); d=tg*.8+np.array([0,.35,0])+NN[i]*.45; d/=np.linalg.norm(d); m.poly([a,a+d*L*.5,a+d*L],[R[i]*.40,R[i]*.32,R[i]*.08],k=.002)
    cc=C.mean(0); lo=C.min(0)-.05; hi=C.max(0)+.05; 
    if long: lo[1]-=.06
    v,f,n=m.mesh(lo,hi,.0013,4600); return v-cc,f,n,cc
def export(name):
    import os
    if os.path.exists(f'/tmp/b_{name}.pkl') and os.path.getmtime(f'/tmp/b_{name}.pkl')>os.path.getmtime(f'/tmp/m_{name}.pkl'): d=pickle.load(open(f'/tmp/b_{name}.pkl','rb'))
    else:
        d=pickle.load(open(f'/tmp/m_{name}.pkl','rb')); print('  (unbaked)',name)
        for p in d['parts']: p['bake']=p['col']*(.75+.35*p['n'][:,1:2]*.5+.25*p['n'][:,2:3])
    c=ALL[name]() if name in ALL else None
    if c:
        for p,q in zip(d['parts'],c.parts):
            if q['name']=='towel': p['bake']=p['bake']/np.maximum(p['col'],1e-3)*np.array(q['col'],np.float32)
    for p in d['parts']:   # repair vertices the baker could not light
        bad=~np.isfinite(p['bake']).all(1)
        if bad.any():
            f=p['f']; E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); E=np.concatenate([E,E[:,::-1]]); b=np.where(bad[:,None],0,p['bake']); ok=~bad
            for _ in range(60):
                if ok.all(): break
                s=np.zeros_like(b); k=np.zeros(len(b)); m=ok[E[:,1]]; np.add.at(s,E[m,0],b[E[m,1]]); np.add.at(k,E[m,0],1); n_=(~ok)&(k>0); b[n_]=s[n_]/k[n_,None]; ok=ok|n_
            b[~ok]=np.median(p['bake'][~bad],axis=0); p['bake']=b.astype(np.float32); print('   repaired',p['name'],int(bad.sum()))
    if name in('sumo','heat'):
        for p in d['parts']:
            irr=p['bake']/np.maximum(p['col'],1e-3); lum=irr.mean(1,keepdims=True); irr=irr*.92+np.array([.30,.185,.150])*(.65+.35*p['n'][:,2:3])*np.clip(1.25-lum*.35,.35,1.25); p['bake']=irr*np.maximum(p['col'],1e-3)
    if name=='heat':
        sk0=d['parts'][0]; v_=sk0['v']; hid=(np.abs(v_[:,0])<.205)&(v_[:,1]<.590); sk0['f']=sk0['f'][~hid[sk0['f']].any(1)]
    V=[];F=[];N=[];C=[];SI=[];SW=[];o=0; mods={p['name']:p['model'] for p in c.parts} if c else {}
    for p in d['parts']:
        v,f,n=p['v'],p['f'],p['n']; col=np.concatenate([pack.enc_hdr(p['bake']),np.full((len(v),1),MATID[p['mat']],np.uint8)],1)
        V.append(v);F.append(f+o);N.append(n);C.append(col);o+=len(v)
        if c:
            if p['name'] in('hair','band'): w=np.zeros((len(v),len(BONES)),np.float32); w[:,BONES.index('head')]=1
            elif p['name'] in('towel','legs'): w=np.zeros((len(v),len(BONES)),np.float32); w[:,0]=1
            elif p['name']=='gold': w=weights(mods['skin'],v)
            else: w=smoothw(weights(mods[p['name']],v),f,len(v))
            if p['name']=='skin':   # hands were baked hanging next to the bench : lift them to the level of the forearm
                irr=p['bake']/np.maximum(p['col'],1e-3); wn=w/w.sum(1,keepdims=True)
                for sd in 'LR':
                    hw=wn[:,BONES.index('hand'+sd)]; fa=wn[:,BONES.index('farm'+sd)]>.7; tg=np.median(irr[fa],axis=0); lum=irr.mean(1,keepdims=True); tl=tg.mean(); nl=np.maximum(lum,tl*(.72+.38*np.clip(n[:,1:2]*.5+n[:,2:3]*.5,-.4,1))); k_=np.clip(hw*1.3,0,1)[:,None]; irr=irr*(1-k_)+(tg[None]*(nl/tl)*.55+irr*(nl/np.maximum(lum,1e-4))*.45)*k_
                col[:,:3]=pack.enc_hdr(irr*np.maximum(p['col'],1e-3)); C[-1]=col
            a,b=top4(w); SI.append(a);SW.append(b)
    V=np.concatenate(V);F=np.concatenate(F);N=np.concatenate(N);C=np.concatenate(C); meta=dict(name=name); blobs=[]
    if c:
        SI=np.concatenate(SI);SW=np.concatenate(SW); m,z=pack.pack_mesh(V,F,N,C,SI,SW); m['name']='body'; blobs.append((m,z))
        J=skeleton(c.p,*c.J,neck=c.H[1]-.20*1.0,head=c.H[1]-.125*c.S); J['head']=('neck',np.array([0,c.H[1]-.135*c.S,c.H[2]-.02]))
        meta['bones']=[[b,(BONES.index(J[b][0]) if J[b][0] else -1),[round(float(x),4) for x in J[b][1]]] for b in BONES]
        P,Nn,mm=mouthplate(c); meta['mouth']=dict(mm,p=[round(float(x),5) for x in P.ravel()],n=[round(float(x),3) for x in Nn.ravel()])
        face=dict(c.face); H=np.array(c.H)
        if face.get('brow'):
            q=zray(c.headmodel,[(x,y) for x,y in face['brow']]); nn=c.headmodel.normals(q,e=.004); face['brow3']=[[round(float(x),5) for x in (a*c.S+H)] for a in q]; face['brown']=[[round(float(x),3) for x in a] for a in nn]
        if face.get('brow'):
            bv,bf,bn,bc=brow_mesh(c,q,nn); m,z=pack.pack_mesh(bv.astype(np.float32),bf,bn,np.full((len(bv),4),128,np.uint8)); m['name']='brow'; blobs.append((m,z)); meta['browc']=[round(float(x),5) for x in bc]
        for k_,(mo,rs,tr) in getattr(c,'extra',{}).items():
            H_=np.array(c.H); ev,ef,en=mo.mesh(H_-np.array([.20,.12,.10]),H_+np.array([.20,.12,.24]),rs,tr); m,z=pack.pack_mesh(ev,ef,en,np.full((len(ev),4),128,np.uint8)); m['name']=k_; blobs.append((m,z))
        fe=c.face; sk0=d['parts'][0]; acc=[]
        for s_ in(-1,1):
            ec=np.array(c.H)+np.array(fe['eye'])*(s_,1,1)*c.S; r_=fe['er']*c.S; q_=np.linalg.norm(sk0['v']-ec,axis=1); k_=(q_>r_*1.12)&(q_<r_*1.75)&(sk0['v'][:,1]>ec[1]-r_*.5); acc.append(sk0['bake'][k_])
        acc=np.concatenate(acc); meta['lidc']=[round(float(x),4) for x in np.percentile(acc,62,axis=0)]
        meta['skinA']=[round(float(x),4) for x in c.parts[0]['col']]
        meta['face']=face; meta['H']=[float(x) for x in c.H]; meta['S']=c.S
        # collision prims (union only) in bind pose
        sk=mods['skin']; pr=[]
        for q,b in zip(sk.pr,sk.bone):
            if q.op!=0: continue
            pr.append([q.type,BONES.index(b),round(float(q.k),4)]+[round(float(x),5) for x in q.t[:]]+[round(float(x),4) for x in q.R[:]]+[round(float(x),5) for x in q.p[:5]])
        meta['sdf']=pr
        p=c.p; meta['dots']=[[s*p['pecx']*1.06,p['pecy']+dict(kacho=-.010,coach=-.030,twinA=-.012,twinB=-.012,boss=-.016,sumo=-.030,heat=0)[name]] for s in(-1,1)] if name!='heat' else []
    else:
        i=0
        for p in d['parts']:
            m,z=pack.pack_mesh(p['v'],p['f'],p['n'],C[i:i+len(p['v'])]); m['name']=p['name']; blobs.append((m,z)); i+=len(p['v'])
    pack.write(f'../src/a/{name}.bin',meta,blobs)
    import os; print(name,os.path.getsize(f'../src/a/{name}.bin')//1024,'KB',flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]: export(n)
