"""run the real page in real time, without drawing, and record what comes out of the loudspeaker"""
import sys,json,time,base64,numpy as np; from shot import *
REC="""(()=>{ const oc=AudioNode.prototype.connect; window.__pcm=[]; AudioNode.prototype.connect=function(d,...a){ const c=this.context; if(d===c.destination&&!c.__rec){ c.__rec=1; window.__sr=c.sampleRate; const n=c.createScriptProcessor(4096,2,2); n.onaudioprocess=e=>{ const L=e.inputBuffer.getChannelData(0),R=e.inputBuffer.getChannelData(1),o=new Int16Array(L.length*2); for(let i=0;i<L.length;i++){o[2*i]=Math.max(-1,Math.min(1,L[i]))*32767;o[2*i+1]=Math.max(-1,Math.min(1,R[i]))*32767;} window.__pcm.push(o); }; oc.call(this,n); oc.call(n,d); window.__recn=n; } return oc.call(this,d,...a); }; window.__vox=[]; const p=window.__vox.push.bind(window.__vox); window.__vox.push=x=>{ x.push(window.__pcm.length*4096/(window.__sr||48000)); return p(x); }; })();"""
def live(steps,w=300,h=580,port=8401,save=None,root='/home/claude/game/src'):
    s=serve(root,port)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=[a for a in ARGS if a!='--mute-audio']+['--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--disable-renderer-backgrounding']); cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1,has_touch=True); pg=cx.new_page(); logs=[]; pg.on('console',lambda m:logs.append(m.type+': '+m.text) if 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e:logs.append('PE '+str(e)))
        pg.add_init_script(REC+"window.__skip=1;")
        if save is not None: pg.add_init_script("try{localStorage.setItem('i-thought-it-was-v1',%s)}catch(e){}"%json.dumps(json.dumps(save)))
        pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('window.__ready===true',timeout=120000); pg.evaluate("()=>{document.body.click()}"); r=steps(pg); print('\n'.join(l[:300] for l in logs if '404' not in l)[:1500]); print('game log',pg.evaluate('window.__log')); b.close(); s.shutdown(); return r
def tape(pg,name=None,reset=True):
    d=pg.evaluate("""async()=>{ const P=window.__pcm.slice(); let n=0; for(const q of P)n+=q.length; const o=new Int16Array(n); let k=0; for(const q of P){o.set(q,k);k+=q.length;} const b=new Uint8Array(o.buffer); let s=''; for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode.apply(null,b.subarray(i,i+32768)); return [btoa(s),window.__sr,window.__vox.slice()]; }"""); x=np.frombuffer(base64.b64decode(d[0]),'<i2').reshape(-1,2)/32768
    if name: import soundfile as sf; sf.write(name,x,int(d[1]),subtype='PCM_16')
    if reset: pg.evaluate("()=>{ __pcm.length=0; __vox.length=0; }")
    return x,int(d[1]),d[2]
