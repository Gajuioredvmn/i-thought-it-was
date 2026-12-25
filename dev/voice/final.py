# the shipped packs themselves : cut every clip out by the index, decode it, listen again
import sys,json,subprocess,re,io; sys.path.insert(0,'/home/claude/game/voice'); import numpy as np,soundfile as sf,vt,ears
from gen import *
A=sys.argv[1] if len(sys.argv)>1 else '/home/claude/game/src/a/'; two='--two' in sys.argv
d=json.load(open(A+'voice.json')); B={p:open(A+f'v_{p}.mp3','rb').read() for p in d['packs']}; by={x['who']+'|'+x['shown']:x for x in L}; bad=[]; Lv={}; n=0
for k,(p,o,l,ms) in d['clips'].items():
    x=by[k]; r=subprocess.run(['ffmpeg','-v','error','-f','mp3','-i','-','-f','f32le','-ar','32000','-ac','1','-'],input=B[d['packs'][p]][o:o+l],capture_output=True); w=np.frombuffer(r.stdout,'f4'); n+=1
    if len(w)<800 or r.stderr: print('BROKEN',k,len(w),r.stderr[:80]); continue
    if abs(len(w)/32000-ms/1000)>.09: print('LENGTH',k,len(w)/32000,ms/1000)
    e=np.sqrt(np.convolve(w**2,np.ones(640)/640,'same')); v=e[e>e.max()*.18]; db=20*np.log10(np.sqrt((v**2).mean())); Lv.setdefault(x['who'],[]).append(db); a=np.where(e>e.max()*.05)[0]; first=a[0]/32000; tail=len(w)/32000-a[-1]/32000
    if x.get('fx') or k.split('|')[1].startswith('#phone2'): continue
    t=text(x); h=vt.hear(w,32000)[0]; q=vt.per(t,h)
    if two and q>.25: f='/tmp/_f.wav'; sf.write(f,w,32000,subtype='PCM_16'); h2=re.sub(r'<.*?>','',ears.ask(f,'Transcribe the audio.',port=9950,n=max(24,len(t)*3))); q=min(q,vt.per(t,h2)); h+=' / '+h2.strip()
    if q>.26 or first>.17: bad.append((round(q,2),k.split('|')[0],t[:26],h[:60],round(first,2),round(tail,2)))
bad.sort(reverse=True); print(n,'clips ; doubtful',len(bad)); [print(*b,sep=' | ') for b in bad]; print({k:(round(float(np.mean(v)),1),round(float(np.min(v)),1),round(float(np.max(v)),1)) for k,v in Lv.items()})
