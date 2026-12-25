# how hoarse : harmonics-to-noise, and how unsteady the pitch is
import sys; sys.path.insert(0,'/home/claude/game/voice'); import vt,numpy as np,soundfile as sf
def rough(w,sr):
    x=vt.to16(w,sr).astype('f8'); f=vt.f0(w,sr); H=[];J=[]
    for i,v in enumerate(f):
        if v<=0: continue
        T=16000/v; n=int(3*T); a=int(i*160)-n//2
        if a<0 or a+n+int(T)+2>len(x): continue
        s=x[a:a+n+int(T)+2]
        if np.sqrt((s**2).mean())<.006: continue
        b=0
        for L in range(int(T*.92),int(T*1.08)+2):
            p,q=s[:n],s[L:L+n] if L+n<=len(s) else s[-n:]; r=(p*q).sum()/np.sqrt((p**2).sum()*(q**2).sum()+1e-12); b=max(b,r)
        b=min(.9999,max(.001,b)); H.append(10*np.log10(b/(1-b)))
    d=np.abs(np.diff(np.log(np.where(f>0,f,np.nan)))); d=d[~np.isnan(d)]; return round(float(np.median(H)),1),round(float(np.median(d))*100,2)
if __name__=='__main__':
    for f in sys.argv[1:]: w,sr=sf.read(f,dtype='float32'); print(f.split('/')[-1],'HNR %s dB  pitch jumps %s%%'%rough(w,sr))
