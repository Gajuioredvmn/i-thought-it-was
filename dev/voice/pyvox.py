# VoxCPM2 on the processor, several lines at a time
import sys,types,os,json,time,torch,numpy as np
import torch.nn.functional as F
if not hasattr(torch.jit,'script'): torch.jit.script=lambda f,*a,**k:f
SRC='/home/claude/vo/pk/vox/voxcpm'; HF='/home/claude/vo/hf/VoxCPM2/'
from transformers import LlamaTokenizerFast
import importlib.machinery
lb=types.ModuleType('librosa'); lb.__spec__=importlib.machinery.ModuleSpec('librosa',None); sys.modules['librosa']=lb
for n,p in(('voxcpm',''),('voxcpm.model','/model')): m=types.ModuleType(n); m.__path__=[SRC+p]; sys.modules[n]=m
from voxcpm.model.voxcpm2 import VoxCPM2Model,VoxCPMConfig,AudioVAEV2
from voxcpm.modules.minicpm4.model import MiniCPMLongRoPE,apply_rotary_pos_emb,MiniCPMModel
from safetensors.torch import load_file
torch.set_num_threads(2); BF=torch.bfloat16
import ctypes,gc; _c=ctypes.CDLL('libc.so.6'); trim=lambda:(gc.collect(),_c.malloc_trim(0))
class Vox:
    def __init__(s):
        t0=time.time(); c=VoxCPMConfig.model_validate_json(open(HF+'config.json').read()); c.device='cpu'; c.max_length=8; tok=LlamaTokenizerFast.from_pretrained(HF)
        with torch.device('meta'): vae=AudioVAEV2(config=c.audio_vae_config) if c.audio_vae_config else AudioVAEV2()
        d=torch.load(HF+'audiovae.pth',map_location='cpu',weights_only=True,mmap=True); d=d.get('state_dict',d); r=vae.load_state_dict(d,strict=False,assign=True); vae=vae.eval(); print('vae',r.missing_keys[:6],r.unexpected_keys[:6],'left empty',[n for n,p in list(vae.named_parameters())+list(vae.named_buffers()) if p.is_meta][:6],{str(p.dtype) for p in vae.parameters()},file=sys.stderr); del d
        with torch.device('meta'): m=VoxCPM2Model(c,tok,vae,device='cpu')
        r=m.load_state_dict(load_file(HF+'model.safetensors'),strict=False,assign=True); miss=[k for k in r.missing_keys if not k.startswith('audio_vae')]; print('missing',miss[:5],'extra',r.unexpected_keys[:5],file=sys.stderr)
        for q in m.modules():
            if isinstance(q,MiniCPMModel) and q.rope_emb is not None: q.rope_emb=MiniCPMLongRoPE(q.config); q.rope_emb.cos_cached=q.rope_emb.cos_cached[:1500].clone(); q.rope_emb.sin_cached=q.rope_emb.sin_cached[:1500].clone()
        s.m=m.eval(); s.vae=vae; s.P=m.patch_size; s.D=vae.latent_dim; s.sr=m.sample_rate; s.refs={}; trim(); print('anon MB',[int(l.split()[1])//1024 for l in open('/proc/self/status') if l.startswith('RssAnon')],'loaded',round(time.time()-t0,1),s.sr,{str(p.dtype) for n,p in m.named_parameters() if not n.startswith('audio_vae')},file=sys.stderr)
    def slim(s):  # the sound decoder keeps a second copy of its weights around : drop it between uses
        for q in s.vae.modules():
            if hasattr(q,'weight_g') and 'weight' in q.__dict__: q.__dict__.pop('weight',None); q.weight=None
        trim()
    @torch.inference_mode()
    def ref(s,f):
        if f not in s.refs:
            import soundfile as sf; from scipy.signal import resample_poly; w,sr=sf.read(f,dtype='float32'); r=s.m._encode_sample_rate; from math import gcd; g=gcd(sr,r); w=resample_poly(w,r//g,sr//g).astype('float32'); a=torch.from_numpy(w)[None]; n=s.P*s.m.chunk_size; a=F.pad(a,(0,(-a.size(1))%n)); z=s.vae.encode(a,r); s.refs[f]=z.view(s.D,-1,s.P).permute(1,2,0)
        return s.refs[f]
    def lm(s,M,x,mask,cache):  # first pass over the whole prompt, filling the cache
        T=x.size(1); pos=M.rope_emb(torch.arange(T)) if M.rope_emb is not None else None; h=x
        for i,L in enumerate(M.layers):
            A=L.self_attn; r=h; q=L.input_layernorm(h); B=q.size(0); Q=A.q_proj(q).view(B,T,A.num_heads,A.head_dim).transpose(1,2); K=A.k_proj(q).view(B,T,A.num_key_value_heads,A.head_dim).transpose(1,2); V=A.v_proj(q).view(B,T,A.num_key_value_heads,A.head_dim).transpose(1,2)
            if pos is not None: Q,K=apply_rotary_pos_emb(Q,K,*pos)
            cache[i][0][:,:,:T]=K; cache[i][1][:,:,:T]=V; o=F.scaled_dot_product_attention(Q.contiguous(),K.contiguous(),V.contiguous(),attn_mask=mask,enable_gqa=True); h=r+A.o_proj(o.transpose(1,2).reshape(B,T,-1)); h=h+L.mlp(L.post_attention_layernorm(h))
        return M.norm(h)
    def step(s,M,x,p,mask,cache):
        pos=M.rope_emb(torch.tensor([p])) if M.rope_emb is not None else None; h=x[:,None]
        for i,L in enumerate(M.layers):
            A=L.self_attn; r=h; q=L.input_layernorm(h); B=q.size(0); Q=A.q_proj(q).view(B,1,A.num_heads,A.head_dim).transpose(1,2); K=A.k_proj(q).view(B,1,A.num_key_value_heads,A.head_dim).transpose(1,2); V=A.v_proj(q).view(B,1,A.num_key_value_heads,A.head_dim).transpose(1,2)
            if pos is not None: Q,K=apply_rotary_pos_emb(Q,K,*pos)
            cache[i][0][:,:,p:p+1]=K; cache[i][1][:,:,p:p+1]=V; o=F.scaled_dot_product_attention(Q.contiguous(),cache[i][0][:,:,:p+1],cache[i][1][:,:,:p+1],attn_mask=mask[:,:,:,:p+1],enable_gqa=True); h=r+A.o_proj(o.transpose(1,2).reshape(B,1,-1)); h=h+L.mlp(L.post_attention_layernorm(h))
        return M.norm(h)[:,0]
    @torch.inference_mode()
    def say(s,rows,steps=10,cfg=2.0):  # rows : dict(text,ref,seed,n)
        m=s.m; B=len(rows); R=[]
        for r in rows:
            tx=list(m.text_tokenizer(r['text']))+[m.audio_start_token]
            if not r.get('ref'): R.append((tx,torch.zeros(len(tx),s.P,s.D),[1]*len(tx),[0]*len(tx))); continue
            f=s.ref(r['ref']); n=f.size(0); tok=[m.ref_audio_start_token]+[0]*n+[m.ref_audio_end_token]+tx; z=torch.zeros(1,s.P,s.D); fe=torch.cat([z,f,z,torch.zeros(len(tx),s.P,s.D)]); R.append((tok,fe,[1]+[0]*n+[1]*(1+len(tx)),[0]+[1]*n+[0]*(1+len(tx))))
        T=max(len(r[0]) for r in R); N=max(r['n'] for r in rows); tk=torch.zeros(B,T,dtype=torch.long); fe=torch.zeros(B,T,s.P,s.D); tm=torch.zeros(B,T); am=torch.zeros(B,T); ok=torch.zeros(B,T+N+2,dtype=torch.bool)
        for i,(a,b,c,d) in enumerate(R): k=T-len(a); tk[i,k:]=torch.tensor(a); fe[i,k:]=b; tm[i,k:]=torch.tensor(c,dtype=torch.float); am[i,k:]=torch.tensor(d,dtype=torch.float); ok[i,k:]=True
        fe=fe.to(BF); tm=tm.to(BF)[...,None]; am=am.to(BF)[...,None]; mk=lambda M:[(torch.zeros(B,M.config.num_key_value_heads,T+N+2,M.layers[0].self_attn.head_dim,dtype=BF),torch.zeros(B,M.config.num_key_value_heads,T+N+2,M.layers[0].self_attn.head_dim,dtype=BF)) for _ in M.layers]; C1,C2=mk(m.base_lm),mk(m.residual_lm)
        cm=torch.ones(T,T,dtype=torch.bool).tril()[None,None]&ok[:,None,None,:T]; cm=cm|torch.eye(T,dtype=torch.bool)[None,None]; sm=ok[:,None,None,:]
        e=m.enc_to_lm_proj(m.feat_encoder(fe)); x=tm*m.base_lm.embed_tokens(tk)+am*e; h=s.lm(m.base_lm,x,cm,C1); h=m.fsq_layer(h)*am+h*tm; q=m.fusion_concat_proj(torch.cat((h,am*e),-1)); r=s.lm(m.residual_lm,q,cm,C2); lh,rh=h[:,-1],r[:,-1]; cond=torch.zeros(B,s.P,s.D,dtype=BF); G=[torch.Generator().manual_seed(int(r['seed'])) for r in rows]; out=[]; end=[None]*B
        ts=torch.linspace(1,0,steps+1,dtype=BF); ts=ts+(torch.cos(torch.pi/2*ts)-1+ts)
        act=list(range(B)); seq=[[] for _ in range(B)]  # who is still talking ; whoever has finished leaves the group
        for i in range(N):
            mu=torch.cat((m.lm_to_dit_proj(lh),m.res_to_dit_proj(rh)),-1); z=torch.stack([torch.randn(s.D,s.P,generator=G[k]) for k in act]).to(BF); y=m.feat_decoder.solve_euler(x=z,t_span=ts,mu=mu,cond=cond.transpose(1,2).contiguous(),cfg_value=cfg,use_cfg_zero_star=True).transpose(1,2)
            st=m.stop_head(m.stop_actn(m.stop_proj(lh))).argmax(-1).tolist(); keep=[]
            for j,k in enumerate(act):
                seq[k].append(y[j])
                if (i>2 and st[j]==1) or i+1>=rows[k]['n']: end[k]=i+1
                else: keep.append(j)
            if not keep: break
            if len(keep)<len(act): ix=torch.tensor(keep); act=[act[j] for j in keep]; y=y[ix]; sm=sm[ix]; C1=[(u[ix],w[ix]) for u,w in C1]; C2=[(u[ix],w[ix]) for u,w in C2]
            c=m.enc_to_lm_proj(m.feat_encoder(y[:,None]))[:,0]; cond=y; lh=m.fsq_layer(s.step(m.base_lm,c,T+i,sm,C1)); rh=s.step(m.residual_lm,m.fusion_concat_proj(torch.cat((lh,c),-1)),T+i,sm,C2)
        W=[]; del C1,C2,h,q,r,e,x,fe; trim()
        for k in range(B): z=torch.stack(seq[k]).reshape(1,-1,s.D).transpose(1,2).float(); W.append(s.vae.decode(z).reshape(-1).numpy().copy())
        s.slim(); return W,end
if __name__=='__main__':
    import soundfile as sf; v=Vox(); T=['(剛起床，還很睏，自言自語，咬字清楚)陪孙子打电动，打到天亮……','(安心，慢慢講，咬字清楚)终点站。','(心虛，咬字清楚)蜘蛛网，有蜘蛛网。','(很滿意，內行，咬字清楚)嗯，这颗甜。']
    for b in(1,4):
        t0=time.time(); W,e=v.say([dict(text=t,ref='/home/claude/vo/cast/gramps.wav',seed=21,n=40) for t in T[:b]]); dt=time.time()-t0; tot=sum(len(w) for w in W)/v.sr; print('batch',b,'sound',round(tot,1),'s in',round(dt,1),'s',e,flush=True)
        for k,w in enumerate(W): sf.write(f'/home/claude/vo/t1/py{b}_{k}.wav',w,v.sr)
