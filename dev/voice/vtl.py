# rough length of the vocal tract from the higher resonances : men about 17 cm, women about 14.5
import sys; sys.path.insert(0,'/home/claude/game/voice'); import vt,numpy as np,soundfile as sf
from scipy.signal import resample_poly,lfilter
from scipy.linalg import solve_toeplitz
def vtl(w,sr):
    x=vt.to16(w,sr); x=resample_poly(x,5,8); fs=10000; f=vt.f0(w,sr); x=lfilter([1,-.97],1,x); n=int(.03*fs); out=[]; f0s=[]
    for i,v in enumerate(f):
        if v<=0: continue
        a=int(i*.01*fs)-n//2; s=x[max(0,a):a+n]
        if len(s)<n or np.sqrt((s**2).mean())<.004: continue
        s=s*np.hamming(n); r=np.correlate(s,s,'full')[n-1:n+10]; r[0]*=1.0001
        try: c=solve_toeplitz(r[:10],-r[1:11])
        except Exception: continue
        z=np.roots(np.r_[1,c]); z=z[np.imag(z)>.01]; fr=np.angle(z)*fs/2/np.pi; bw=-np.log(np.abs(z))*fs/np.pi; k=np.sort(fr[(bw<500)&(fr>200)&(fr<4800)])
        if len(k)>=4: out.append(k[:4]); f0s.append(v)
    F=np.median(np.array(out),0); L=[(2*i+1)*35000/(4*F[i]) for i in range(4)]; return F.round(),round(float(np.mean(L[2:])),1),round(float(np.median(f0s)))
if __name__=='__main__':
    for f in sys.argv[1:]: w,sr=sf.read(f,dtype='float32'); print(f.split('/')[-1],*vtl(w,sr))
