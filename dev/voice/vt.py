# small helpers : speech service client, recogniser, measurements
import io,json,os,re,subprocess,time,urllib.request,uuid,numpy as np,soundfile as sf
V='/home/claude/vo'
def post(url,fields,files=None,timeout=900):
    b='----'+uuid.uuid4().hex; body=b''
    for k,v in fields.items(): body+=f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k,(n,d) in (files or {}).items(): body+=f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{n}"\r\nContent-Type: audio/wav\r\n\r\n'.encode()+d+b'\r\n'
    body+=f'--{b}--\r\n'.encode(); r=urllib.request.Request(url,body,{'Content-Type':'multipart/form-data; boundary='+b})
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with op.open(r,timeout=timeout) as f: return f.read()
def say(text,ref=None,seed=1,port=9931,n=None,**kw):
    f=dict(input=text,seed=seed,**kw)
    if n: f['n_predict']=n
    fs={'speaker_ref':('ref.wav',open(ref,'rb').read())} if ref else None
    for k in range(6):
        try: w,sr=sf.read(io.BytesIO(post(f'http://127.0.0.1:{port}/tts',f,fs)),dtype='float32'); return (w if w.ndim==1 else w.mean(1)),sr
        except Exception as e: print('again',type(e).__name__,flush=True); time.sleep(9)
    raise RuntimeError('no voice')
_asr=None
def asr():
    global _asr
    if _asr is None:
        import sherpa_onnx as S; d=V+'/m/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17/'
        _asr=S.OfflineRecognizer.from_sense_voice(model=d+'model.int8.onnx',tokens=d+'tokens.txt',num_threads=2,use_itn=False,language='zh')
    return _asr
def to16(w,sr):
    from scipy.signal import resample_poly; from math import gcd; g=gcd(int(sr),16000); return resample_poly(w,16000//g,int(sr)//g).astype('float32')
def hear(w,sr):
    r=asr(); s=r.create_stream(); x=to16(w,sr); x=np.concatenate([np.zeros(4800,'float32'),x,np.zeros(4800,'float32')]); s.accept_waveform(16000,x); r.decode_stream(s); q=s.result; return q.text,getattr(q,'emotion',''),getattr(q,'event','')
from pypinyin import lazy_pinyin,Style
def py(t,tone=True): return lazy_pinyin(re.sub(r'[^\u4e00-\u9fff]','',t.replace('著','着')),style=Style.TONE3 if tone else Style.NORMAL,neutral_tone_with_five=True)
# the accent of the island : zh/z, ch/c, sh/s, ing/in, eng/en are one and the same to the judge
def soft(L): 
    o=[]
    for q in L:
        q=re.sub('^zh','z',q); q=re.sub('^ch','c',q); q=re.sub('^sh','s',q); q=re.sub('^r','l',q); q=re.sub(r'(i|e)ng(\d?)$',r'\1n\2',q); o.append(q)
    return o
def dist(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        p,d[0]=d[0],i
        for j,y in enumerate(b,1): p,d[j]=d[j],min(d[j]+1,d[j-1]+1,p+(x!=y))
    return d[-1]
def per(t,h): a,b=soft(py(t,False)),soft(py(h,False)); return dist(a,b)/max(1,len(a))
def f0(w,sr):
    import pyworld as pw; x=to16(w,sr).astype('float64'); f,t=pw.harvest(x,16000,f0_floor=50,f0_ceil=520,frame_period=10); return f
def meas(w,sr):
    f=f0(w,sr); v=f[f>0]; e=np.sqrt(np.convolve(w**2,np.ones(int(sr*.02))/int(sr*.02),'same')); on=np.where(e>max(1e-4,e.max()*.05))[0]; a,b=(on[0]/sr,on[-1]/sr) if len(on) else (0,0)
    S=np.abs(np.fft.rfft(w*np.hanning(len(w))))**2; fr=np.fft.rfftfreq(len(w),1/sr); c=(S*fr).sum()/S.sum()
    return dict(dur=len(w)/sr,on=round(a,2),off=round(b,2),f0=round(float(np.median(v)),0) if len(v) else 0,lo=round(float(np.percentile(v,10))) if len(v) else 0,hi=round(float(np.percentile(v,90))) if len(v) else 0,cen=round(float(c)),peak=round(float(np.abs(w).max()),2))
def breeze(text,voice='zh_male',seed=1,port=8081,**kw):
    d=dict(model='tts',input=text,voice=voice if isinstance(voice,str) and not voice.startswith('voice_') else {'id':voice},response_format='wav',seed=seed,**kw)
    r=urllib.request.Request(f'http://127.0.0.1:{port}/v1/audio/speech',json.dumps(d).encode(),{'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r,timeout=900) as f: b=f.read()
    # streamed wav : the header has no length
    i=b.find(b'data')+8; import struct; sr=struct.unpack('<I',b[24:28])[0]; w=np.frombuffer(b[i:i+((len(b)-i)//2)*2],dtype='<i2').astype('float32')/32768; return w,sr
def breeze_voice(name,wav,text=None,port=8081):
    f={'name':name,'consent':'x'}
    if text: f['ref_text']=text
    return json.loads(post(f'http://127.0.0.1:{port}/v1/audio/voices',f,{'audio_sample':('r.wav',open(wav,'rb').read())}))
_spk=None
def who(w,sr):  # a fingerprint of the speaker
    global _spk
    if _spk is None:
        import sherpa_onnx as S; _spk=S.SpeakerEmbeddingExtractor(S.SpeakerEmbeddingExtractorConfig(model=V+'/m/campp.onnx',num_threads=1))
    s=_spk.create_stream(); s.accept_waveform(16000,to16(w,sr)); s.input_finished(); e=np.array(_spk.compute(s)); return e/np.linalg.norm(e)
