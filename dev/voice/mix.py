# from raw takes to finished clips : choose the take, clean the ends, give each voice its place, even out the loudness, pack as mp3
import sys,os,json,re,subprocess,hashlib; sys.path.insert(0,'/home/claude/game/voice'); import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,lfilter,resample_poly
from lines import L
from gen import lid,text,O
SR=48000; OUT='/home/claude/vo/fin/'; os.makedirs(OUT,exist_ok=True)
hp=lambda x,f,o=2:sosfilt(butter(o,f,'hp',fs=SR,output='sos'),x); lp=lambda x,f,o=2:sosfilt(butter(o,f,'lp',fs=SR,output='sos'),x)
def peq(x,f,g,q):
    A=10**(g/40); w=2*np.pi*f/SR; a=np.sin(w)/2/q; b=[1+a*A,-2*np.cos(w),1-a*A]; c=[1+a/A,-2*np.cos(w),1-a/A]; return lfilter(np.array(b)/c[0],np.array(c)/c[0],x)
def shelf(x,f,g):
    y=lp(x,f,1); return y+(x-y)*10**(g/20)
def rms(x,n=960): m=len(x)//n; return np.sqrt((x[:m*n].reshape(m,n)**2).mean(1)+1e-12) if m else np.array([1e-6])
def trim(x,pre=.035,post=.12,db=-38,tight=True):
    n=480; e=rms(x,n); mx=e.max(); on=np.where(e>max(mx*(.05 if tight else 10**(db/20)),2e-4))[0]
    if len(on)==0: return x
    a,z=on[0],on[-1]
    if tight:  # a soft hiss (s, sh, h, f) in front of the first vowel belongs to the word, a breath or a rustle long before it does not
        h=rms(hp(x,2200,4),n); fl=max(np.percentile(h[:max(4,a)],20) if a>3 else 0,1e-5); k=a
        while k>0 and a-k<18 and h[k-1]>max(5*fl,mx*.006): k-=1
        a=k; te=np.where(e>mx*.025)[0]; z=min(te[-1],z+14)
    a=max(0,a*n-int(pre*SR)); b=min(len(x),(z+1)*n+int(post*SR)); y=x[a:b].copy(); f=min(len(y)//3,int(.012*SR)); y[:f]*=np.linspace(0,1,f); g=min(len(y)//3,int(.07*SR)); y[-g:]*=np.linspace(1,0,g)**1.5; return y
def squeeze(x,most):  # no pause longer than this
    n=480; e=rms(x,n); th=max(e.max()*.02,1.5e-4); q=e<th; keep=np.ones(len(x),bool); i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if i>0 and j<len(q) and (j-i)*.01>most: c=int(((i+j)//2)*n); h=int(((j-i)*.01-most)*SR/2); keep[c-h:c+h]=False
            i=j
        else: i+=1
    return x[keep]
def comp(x,th=-24,r=2.2):
    n=240; e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same')+1e-9); a=np.exp(-1/(.06*SR)); env=lfilter([1-a],[1,-a],e); d=20*np.log10(np.maximum(env,1e-6)); g=np.where(d>th,(th-d)*(1-1/r),0); return x*10**(g/20)
def level(x,t=-19.5,peak=-1.6):
    e=rms(x); v=e[e>e.max()*.18]; x=x*10**(t/20)/np.sqrt((v**2).mean()); p=10**(peak/20); k=.72*p; a=np.abs(x); return np.where(a<k,x,np.sign(x)*(k+(p-k)*np.tanh((a-k)/(p-k))))
rng=np.random.default_rng(5)
def room(x,sec,mix,damp=4200,pre=.012,taps=()):
    n=int(sec*SR); ir=rng.normal(size=n)*np.exp(-6.9*np.arange(n)/n); ir=lp(hp(ir,250),damp); ir/=np.sqrt((ir**2).sum()); d=int(pre*SR); y=np.concatenate([x,np.zeros(n)]); w=fftconvolve(x,ir)[:len(y)]; o=y.copy(); o[d:d+len(w)]+=w[:len(o)-d]*mix
    for t,g in taps: q=int(t*SR); o[q:q+len(x)]+=lp(x,3200)*g
    return o
def tempo(x,k):
    if abs(k-1)<.015: return x
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'rubberband=tempo={k}:formant=preserved' if RB else f'atempo={k}','-f','f32le','-'],input=x.astype('f4').tobytes(),capture_output=True); return np.frombuffer(p.stdout,'f4').astype('f8')
RB='rubberband' in subprocess.run(['ffmpeg','-hide_banner','-filters'],capture_output=True,text=True).stdout
CLEAR=('……通了。','……再按一次。','#q:boss-nose:0','#q:boss-nose:2','#choo')
def voice(x,w):
    k=x['who']; s=x['shown']; w=hp(w,60 if k in('sumo','boss') else 85)
    if k=='boss' and s not in CLEAR: w=peq(peq(shelf(w,3300,-6),900,-8,1.1),290,5,1.0)
    if k=='gramps': w=peq(w,3000,2,1.0)
    if k=='anchor': w=peq(peq(hp(w,110),220,-2,.9),3200,3,.9)
    if k=='sumo': w=peq(w,110,4,.8)
    if x['shown'].startswith('（夢話）'): w=shelf(w,2600,-7)
    w=trim(w); w=squeeze(w,x.get('most',.62 if k in('gramps','boss','sumo') else .45)); w=comp(w)
    return w
TARGET={'gramps':-19.5,'anchor':-20.5,'sumo':-17.5,'boss':-18.5}
def finish(x,w,sr):
    if sr!=SR: w=resample_poly(w,SR,sr)
    k=x['who']; w=w.astype('f8'); w=w[int(x.get('cut',0)*SR):]; w=shift(w,SHIFT[k]) if k in SHIFT else w; w=voice(x,w); w=tempo(w,x.get('tempo',TEMPO.get(k,1)))
    if k=='station': w=level(w,-18); w=np.tanh(peq(lp(hp(w,380,3),3600,3),1600,4,.8)*1.9)*.62; w=room(w,.7,.26,2800,.03,((.090,.16),))
    if k=='bath': w=level(w,-19); w=np.tanh(peq(lp(hp(w,300,3),4300,3),1900,2,.8)*1.4)*.7; w=room(w,1.0,.30,2600,.03,((.060,.12),))
    t=TARGET.get(k,-19)+x.get('db',0)+(-2.5 if '小聲' in x['style'] or '越講越小聲' in x['style'] else 0)+(1.5 if '大叫' in x['style'] or '大聲' in x['style'] or '喊' in x['style'] else 0)+(-7 if s_dream(x) else 0)
    w=level(w,t); f=min(len(w)//3,int(.05*SR)); w[-f:]*=np.linspace(1,0,f); return w
SHIFT={'twinA':1.035,'twinB':.93,'sumo':.86,'guest':.95}
def shift(x,k):  # throat and pitch together : a bigger or a smaller body
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af',f'rubberband=pitch={k}:formant=shifted','-f','f32le','-'],input=x.astype('f4').tobytes(),capture_output=True); return np.frombuffer(p.stdout,'f4').astype('f8')
s_dream=lambda x:x['shown'].startswith('（夢話）')
TEMPO={}; VER=2
def best(x):
    if x.get('src'): x=dict(x,who=x['src'])
    f=O+lid(x)+'.json'
    if not os.path.exists(f): return None
    d=json.load(open(f))
    if d['say']!=text(x) or not d['takes']: return None
    p=PICK.get(lid(x)); T=[q for q in d['takes']]; return next((q for q in T if q['f']==p),None) or min(T,key=lambda q:q.get('score',9))
PICK=json.load(open('/home/claude/game/voice/pick.json')) if os.path.exists('/home/claude/game/voice/pick.json') else {}
def mp3(w,f,kb=48):
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar','32000','-c:a','libmp3lame','-b:a',f'{kb}k','-map_metadata','-1','-id3v2_version','0','-write_id3v1','0',f],input=w.astype('f4').tobytes(),check=True)
if __name__=='__main__':
    dst=sys.argv[1] if len(sys.argv)>1 else '/home/claude/game/src/a/'; packs={}; miss=[]; ix={}; tot=0
    order=['gramps','mrt','noodle','fruit','office','boss','end','endless','n_mrt','n_noodle','n_fruit','n_office','n_boss']; rows={p:[] for p in order}
    for x in L: rows[x['pack'] or 'gramps'].append(x)
    for p in order:
        blob=b''
        for x in rows[p]:
            q=best(x)
            if not q: miss.append(x['who']+' '+x['shown'][:16]); continue
            key=hashlib.md5(json.dumps([q['f'],x['style'],x.get('tempo'),x.get('db'),x.get('cut'),SHIFT.get(x['who']),TEMPO.get(x['who']),VER]).encode()).hexdigest()[:12]; f=OUT+lid(x)+'_'+key+'.mp3'; g=f[:-4]+'.wav'
            if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(O+q['f']): w,sr=sf.read(O+q['f'],dtype='float32'); y=finish(x,w,sr); mp3(y,f,40 if x.get('news') else 48); sf.write(g,y,SR,subtype='PCM_16')
            b=open(f,'rb').read(); n=sf.info(g).frames/SR; ix[x['who']+'|'+x['shown']]=[order.index(p),len(blob),len(b),round(n*1000)]; blob+=b; tot+=n
        open(dst+f'v_{p}.mp3','wb').write(blob); print(p,len(rows[p]),round(len(blob)/1e3),'KB')
    json.dump({'packs':order,'clips':ix},open(dst+'voice.json','w'),ensure_ascii=False,separators=(',',':')); print(len(ix),'clips',round(tot),'s ; missing',len(miss),miss[:12])
