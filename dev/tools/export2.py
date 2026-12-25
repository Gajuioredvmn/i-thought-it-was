"""export2.py name... : new cast + props -> src/a/*.bin"""
import sys; sys.path.insert(0,'.')
import numpy as np, pickle, pack, os
import export as E
from export import BONES,SIG,smoothw,top4,mouthplate,brow_mesh
from chars2 import ALL2, zray
from anatomy import skeleton
import props2
MATID=dict(E.MATID,fur=40)
def fake(d):
    for p in d['parts']: p['bake']=p['col']*(.75+.35*p['n'][:,1:2]*.5+.25*p['n'][:,2:3])
    return d
def load(n):
    b,m=f'/tmp/b_{n}.pkl',f'/tmp/m_{n}.pkl'
    if os.path.exists(b) and os.path.getmtime(b)>os.path.getmtime(m): return pickle.load(open(b,'rb')),True
    print('  (unbaked)',n); return fake(pickle.load(open(m,'rb'))),False
def repair(p):
    bad=~np.isfinite(p['bake']).all(1)
    if not bad.any(): return
    f=p['f']; e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); b=np.where(bad[:,None],0,p['bake']); ok=~bad
    for _ in range(60):
        if ok.all(): break
        s=np.zeros_like(b); k=np.zeros(len(b)); m=ok[e[:,1]]; np.add.at(s,e[m,0],b[e[m,1]]); np.add.at(k,e[m,0],1); n_=(~ok)&(k>0); b[n_]=s[n_]/k[n_,None]; ok=ok|n_
    b[~ok]=np.median(p['bake'][~bad],axis=0); p['bake']=b.astype(np.float32); print('   repaired',p['name'],int(bad.sum()))
AMB=dict(sumo=(.16,.10,.075),chief=(.05,.035,.03),vendor=(.05,.05,.05))
def char(name):
    d,bk=load(name); c=ALL2[name](); mods={p['name']:p['model'] for p in c.parts}; V=[];F=[];N=[];C=[];SI=[];SW=[];o=0
    for p in d['parts']:
        repair(p); irr=p['bake']/np.maximum(p['col'],1e-3)
        if name in AMB: irr=irr*.96+np.array(AMB[name])*(.65+.35*p['n'][:,2:3])
        v,f,n=p['v'],p['f'],p['n']; k=p['name']
        if k in('hair','hat'): w=np.zeros((len(v),len(BONES)),np.float32); w[:,BONES.index('head')]=1
        elif k in('towel','legs'): w=np.zeros((len(v),len(BONES)),np.float32); w[:,0]=1
        elif k in('cuff','stud'): w=E.weights(mods[k],v)
        else: w=E.weights(mods['skin'],v)
        if k in('skin','shirt','vest','tie') or k.startswith('collar'): w=smoothw(w,f,len(v),2 if k=='skin' else 8 if k.startswith('collar') else 4)
        if k=='skin':
            wn=w/w.sum(1,keepdims=True)
            for sd in 'LR':
                hw=wn[:,BONES.index('hand'+sd)]; fa=wn[:,BONES.index('farm'+sd)]>.7
                if not fa.any(): continue
                tg=np.percentile(irr[fa],72,axis=0); lum=irr.mean(1); core=hw>.6; tg=np.median(irr[(v[:,1]>.46)&(n[:,2]>.35)&(wn[:,BONES.index('uarm'+sd)]>.6)],axis=0)*.90 if name=='vendor' else tg; med=np.median(lum[core]) if core.any() else 1; rel=np.clip(lum/max(med,1e-4),.70,1.15)**.55; lv=(.94+.20*np.clip(n[:,1]*.5+n[:,2]*.5,-1,1))*rel; k_=np.clip(hw*1.3,0,1)[:,None]; irr=irr*(1-k_)+(tg[None]*lv[:,None]*.85+irr*.15)*k_; p['col']=p['col']*(1-k_*.8)+np.array(c.parts[0]['col'],np.float32)*(k_*.8)
        if k=='skin' and name!='sumo': # arms get lifted : what was baked in the shade underneath may not stay black
            for sd in 'LR':
                aw=np.clip(wn[:,BONES.index('uarm'+sd)]+wn[:,BONES.index('farm'+sd)],0,1)*(1-np.clip(wn[:,BONES.index('hand'+sd)]*1.3,0,1)); fa=wn[:,BONES.index('farm'+sd)]>.6
                if fa.sum()<50: continue
                tg=np.percentile(irr[fa],70,axis=0); lum=irr.mean(1); med=np.percentile(lum[fa],70); rel=np.clip(lum/max(med,1e-4),.34,1.35)**.42; tg=np.median(irr[(v[:,1]>.46)&(n[:,2]>.35)&(wn[:,BONES.index('uarm'+sd)]>.6)],axis=0)*.92 if name=='vendor' else tg; k2=(.82*np.clip((aw-.35)/.4,0,1))[:,None]; irr=irr*(1-k2)+tg[None]*rel[:,None]*k2
        if name=='chief' and k=='shirt':
            for sd in 'LR':
                wq=w/np.maximum(w.sum(1,keepdims=True),1e-6); aw=np.clip(wq[:,BONES.index('uarm'+sd)]+wq[:,BONES.index('farm'+sd)],0,1); fa=(aw>.7)&(np.abs(v[:,0])>.215); lum=np.nan_to_num(irr.mean(1)); tg=np.percentile(irr[fa],72,axis=0); med=np.percentile(lum[fa],72); rel=np.clip(lum/max(med,1e-4),.30,1.35)**.42; pit=(v[:,0]*(1 if sd=='R' else -1)>.140)&(v[:,1]<.418)&(v[:,1]>.26); k2=np.maximum(.85*np.clip((aw-.35)/.35,0,1)*(np.abs(v[:,0])>.206),.85*pit)[:,None]; irr=irr*(1-k2)+tg[None]*rel[:,None]*k2
        if name=='chief' and k=='shirt': # the shirt under the vest takes the vest's colour, so nothing shows when it shifts
            from scipy.spatial import cKDTree
            ve=[q for q in d['parts'] if q['name']=='vest'][0]; vi=ve['bake']/np.maximum(ve['col'],1e-3); vl=np.nan_to_num(vi.mean(1)); lit=vl>.12; T=cKDTree(ve['v'][lit]); dd,ii=T.query(v); da,_=cKDTree(ve['v']).query(v); hid=(np.nan_to_num(irr.mean(1))<.10)&(da<.020)&(np.abs(v[:,0])<.206)&~((v[:,1]<.418)&(v[:,1]>.26)&(np.abs(v[:,0])>.150)); irr=irr.copy(); p['col']=p['col'].copy(); irr[hid]=vi[lit][ii[hid]]; p['col'][hid]=ve['col'][lit][ii[hid]]; print('   shirt under vest',int(hid.sum()))
        col=np.concatenate([pack.enc_hdr(irr*np.maximum(p['col'],1e-3)),np.full((len(v),1),MATID[p['mat']],np.uint8)],1); a,b=top4(w); V.append(v);F.append(f+o);N.append(n);C.append(col);SI.append(a);SW.append(b);o+=len(v)
        if k=='skin': skb=irr*np.maximum(p['col'],1e-3)
    m,z=pack.pack_mesh(np.concatenate(V),np.concatenate(F),np.concatenate(N),np.concatenate(C),np.concatenate(SI),np.concatenate(SW)); m['name']='body'; blobs=[(m,z)]; meta=dict(name=name)
    J=skeleton(c.p,*c.J,neck=c.H[1]-.20,head=c.H[1]-.125*c.S); J['head']=('neck',np.array([0,c.H[1]-.135*c.S,c.H[2]-.02])); meta['bones']=[[b,(BONES.index(J[b][0]) if J[b][0] else -1),[round(float(x),4) for x in J[b][1]]] for b in BONES]
    P,Nn,mm=mouthplate(c); meta['mouth']=dict(mm,p=[round(float(x),5) for x in P.ravel()],n=[round(float(x),3) for x in Nn.ravel()]); face=dict(c.face); H=np.array(c.H)
    q=zray(c.headmodel,[(x,y) for x,y in face['brow']]); nn=c.headmodel.normals(q,e=.004); bv,bf,bn,bc=brow_mesh(c,q,nn); m,z=pack.pack_mesh(bv.astype(np.float32),bf,bn,np.full((len(bv),4),128,np.uint8)); m['name']='brow'; blobs.append((m,z)); meta['browc']=[round(float(x),5) for x in bc]
    for k_,(mo,rs,tr) in getattr(c,'extra',{}).items(): ev,ef,en=mo.mesh(H-np.array([.20,.12,.10]),H+np.array([.20,.12,.24]),rs,tr); m,z=pack.pack_mesh(ev,ef,en,np.full((len(ev),4),128,np.uint8)); m['name']=k_; blobs.append((m,z))
    fe=c.face; sv=d['parts'][0]['v']; acc=[]
    for s_ in(-1,1): ec=H+np.array(fe['eye'])*(s_,1,1)*c.S; r_=fe['er']*c.S; q_=np.linalg.norm(sv-ec,axis=1); k_=(q_>r_*1.12)&(q_<r_*1.75)&(sv[:,1]>ec[1]-r_*.5); acc.append(skb[k_])
    acc=np.concatenate(acc); meta['lidc']=[round(float(x),4) for x in np.percentile(acc,62,axis=0)]; meta['skinA']=[round(float(x),4) for x in c.parts[0]['col']]; meta['face']=face; meta['H']=[float(x) for x in c.H]; meta['S']=c.S
    pr=[]; sk=mods['skin']
    for q,b in zip(sk.pr,sk.bone):
        if q.op==0: pr.append([q.type,BONES.index(b),round(float(q.k),4)]+[round(float(x),5) for x in q.t[:]]+[round(float(x),4) for x in q.R[:]]+[round(float(x),5) for x in q.p[:5]])
    for (ty,cc,r,b,tag) in getattr(c,'hit',[]): t=H+np.array(cc)*c.S; pr.append([0,BONES.index(b),.004]+[round(float(x),5) for x in t]+[1,0,0,0,1,0,0,0,1]+[round(float(x*c.S),5) for x in r]+[0,0,tag])
    meta['sdf']=pr; 
    if hasattr(c,'pat'): meta['pat']=c.pat
    pack.write(f'../src/a/{name}.bin',meta,blobs); print(name,'baked' if bk else 'fake',os.path.getsize(f'../src/a/{name}.bin')//1024,'KB',flush=True)
def cat():
    d,bk=load('cat'); p=d['parts'][0]; m,H=props2.cat(); names=list(props2.CB); v=p['v']; repair(p); D=m.each(v); W=np.full((len(v),len(names)),1e3,np.float32)
    for j,(q,b) in enumerate(zip(m.pr,m.bone)):
        if q.op==0: i=names.index(b); W[:,i]=np.minimum(W[:,i],np.maximum(D[:,j],0))
    mn=W.min(1,keepdims=True); w=np.exp(-((W-mn)/.012)*1.6); w[W>900]=0; w=smoothw(w,p['f'],len(v),3); a,b=top4(w); irr=p['bake']/np.maximum(p['col'],1e-3); irr=irr*.92+np.array([.10,.075,.065])
    col=np.concatenate([pack.enc_hdr(irr*np.maximum(p['col'],1e-3)),np.full((len(v),1),40,np.uint8)],1); mm,z=pack.pack_mesh(v,p['f'],p['n'],col,a,b); mm['name']='body'; meta=dict(name='cat',H=[float(x) for x in H],bones=[[n,(names.index(props2.CB[n][0]) if props2.CB[n][0] else -1),[round(float(x),4) for x in props2.CB[n][1]]] for n in names]); pack.write('../src/a/cat.bin',meta,[(mm,z)]); print('cat',os.path.getsize('../src/a/cat.bin')//1024,'KB')
def plain(name):
    d,bk=load(name); B=[]
    for p in d['parts']:
        repair(p); irr=p['bake']/np.maximum(p['col'],1e-3)
        if name=='wig': irr=irr*.95+np.array([.06,.045,.04]); p['col']=p['col']*np.array([.60,.62,.68],np.float32)
        col=np.concatenate([pack.enc_hdr(irr*np.maximum(p['col'],1e-3)),np.full((len(p['v']),1),MATID[p['mat']],np.uint8)],1); m,z=pack.pack_mesh(p['v'],p['f'],p['n'],col); m['name']=p['name']; B.append((m,z))
    pack.write(f'../src/a/{name}.bin',dict(name=name),B); print(name,'baked' if bk else 'fake',os.path.getsize(f'../src/a/{name}.bin')//1024,'KB',flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:
        if n in ALL2: char(n)
        elif n=='cat': cat()
        else: plain(n)
