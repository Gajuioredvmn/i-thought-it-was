# how old, and man or woman : age.py files
import sys,torch,torch.nn as nn,numpy as np; sys.path.insert(0,'/home/claude/game/voice'); import vt,soundfile as sf
from transformers import Wav2Vec2Model,Wav2Vec2PreTrainedModel,Wav2Vec2Config
from safetensors.torch import load_file
D='/home/claude/vo/m/age/'
class Head(nn.Module):
    def __init__(s,c,n): super().__init__(); s.dense=nn.Linear(c.hidden_size,c.hidden_size); s.out_proj=nn.Linear(c.hidden_size,n)
    def forward(s,x): return s.out_proj(torch.tanh(s.dense(x)))
class M(nn.Module):
    def __init__(s,c): super().__init__(); s.wav2vec2=Wav2Vec2Model(c); s.age=Head(c,1); s.gender=Head(c,3)
    def forward(s,x): h=s.wav2vec2(x)[0].mean(1); return s.age(h),torch.softmax(s.gender(h),1),h
_m=None
def model():
    global _m
    if _m is None: c=Wav2Vec2Config.from_pretrained(D); c._attn_implementation='sdpa'; m=M(c); r=m.load_state_dict(load_file(D+'model.safetensors'),strict=False); print('missing',[k for k in r.missing_keys][:4],'extra',r.unexpected_keys[:4],file=sys.stderr); _m=m.eval().to(torch.bfloat16)
    return _m
def age(w,sr):
    x=vt.to16(w,sr); x=(x-x.mean())/(x.std()+1e-7)
    with torch.inference_mode(): a,g,h=model()(torch.tensor(x)[None].to(torch.bfloat16))
    return float(a[0,0])*100,[round(float(v),2) for v in g[0]],h[0].float().numpy()
if __name__=='__main__':
    for f in sys.argv[1:]: w,sr=sf.read(f,dtype='float32'); a,g,_=age(w,sr); print(f"{f.split('/')[-1]:18s} age {a:5.1f}  female {g[0]:.2f} male {g[1]:.2f} child {g[2]:.2f}",flush=True)
