import sys,bpy,numpy as np,pickle,pack,os,cv2
from PIL import Image
G=dict(mrt=1.,noodle=1.,fruit=1.,office=1.,lounge=1.25,tile=1.)
def load(p): im=bpy.data.images.load(p); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1]
rng=np.random.RandomState(0)
for n in sys.argv[1:]:
    a=load(f'/tmp/room_{n}.exr')[...,:3]*G[n]; e=np.sqrt(np.clip(a,0,4)/4)*255; e=e+rng.uniform(-.5,.5,e.shape); Image.fromarray(np.clip(np.round(e),0,255).astype(np.uint8)).save(f'../src/a/room_{n}.webp',quality=88,method=6)
    d=pickle.load(open(f'/tmp/room_{n}.pkl','rb')); B=[]; 
    def mesh(d,nm): N=d['N']; m,z=pack.pack_mesh(d['P'],d['F'],N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6),np.full((len(d['P']),4),128,np.uint8)); m['name']=nm; B.append((m,z))
    mesh(d,'room'); meta=dict(name=n,fov=d['fov'],asp=d['asp'],cam=[list(d['cam'][0]),list(d['cam'][1])])
    if os.path.exists(f'/tmp/room_{n}_f.exr'):
        f=load(f'/tmp/room_{n}_f.exr'); al=f[...,3]; c=f[...,:3]*G[n]; c=c/np.maximum(al,1e-3)[...,None] if False else c
        # exr from the renderer is premultiplied when read raw : bleed colour outwards so that filtering never picks up black
        un=np.where(al[...,None]>.02,c/np.maximum(al[...,None],.02),0); w=(al>.6).astype(np.float32); acc=un*w[...,None]; ww=w.copy(); fill=acc.copy()
        for k in(5,15,45,135): b=cv2.blur(acc,(k,k)); s=cv2.blur(ww,(k,k)); q=b/np.maximum(s,1e-5)[...,None]; m=(w<.5)&(s>1e-4)&(fill.sum(2)==0); fill[m]=q[m]
        un=np.where(al[...,None]>.6,un,fill); e=np.sqrt(np.clip(un,0,4)/4)*255; rgba=np.concatenate([np.clip(np.round(e+rng.uniform(-.5,.5,e.shape)),0,255),np.round(np.clip(al,0,1)*255)[...,None]],-1).astype(np.uint8); ys,xs=np.where(al>.01); y0=max(0,ys.min()-2); y0-=y0%2; rgba=rgba[y0:]; Image.fromarray(rgba,'RGBA').save(f'../src/a/front_{n}.webp',quality=90,alpha_quality=95,method=6,exact=True); meta['front']=y0/al.shape[0]
        mesh(pickle.load(open(f'/tmp/room_{n}_f.pkl','rb')),'front')
    pack.write(f'../src/a/room_{n}.bin',meta,B); print(n,os.path.getsize(f'../src/a/room_{n}.webp')//1024,'KB',os.path.getsize(f'../src/a/room_{n}.bin')//1024,'KB',(os.path.getsize(f'../src/a/front_{n}.webp')//1024 if 'front' in meta else 0),'KB front',meta.get('front'),'mean',a.mean().round(3))
