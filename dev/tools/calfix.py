"""calfix.py : the two wall calendars say July (great heat) instead of December. repaint them inside the finished renders, keeping their light"""
import sys; sys.path.insert(0,'.')
import numpy as np, cv2, os, pickle
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
from PIL import Image, ImageDraw
import signs2 as S2
P='/tmp/s_'
def cal(path):
    im=S2.paper(360,480,(250,248,240),2); d=ImageDraw.Draw(im); d.rectangle((0,0,360,90),fill=(196,30,24)); d.text((180,46),'七月',font=S2.F(S2.SB,60),fill=(255,250,240),anchor='mm'); d.text((180,270),'23',font=S2.F(S2.SB,210),fill=(196,30,24),anchor='mm'); d.text((180,430),'大暑',font=S2.F(S2.SB,50),fill=(40,36,34),anchor='mm'); im.save(path)
cal(P+'cal2.png')
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
old=lin(np.asarray(Image.open(P+'cal.png').convert('RGB'),np.float32)/255); new=lin(np.asarray(Image.open(P+'cal2.png').convert('RGB'),np.float32)/255)
import bpy
def load(p): im=bpy.data.images.load(p); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1].copy()
def cam(name): d=pickle.load(open(f'/tmp/room_{name}.pkl','rb')); return d['fov'],d['asp'],np.array(d['cam'][0],float),np.array(d['cam'][1],float)
def project(p,fov,c,l,W,H):
    f=l-c; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); q=np.asarray(p,float)-c; z=q@f; k=(H/2)/np.tan(np.radians(fov)/2); return (W/2+q@r/z*k,H/2-q@u/z*k)
for name,(cx,cy,cz),(w,h) in(('office',(.43,1.045,-.672),(.165,.22)),('noodle',(.458,1.115,-.6265),(.135,.18))):
    a=load(f'/tmp/room_{name}.exr'); rgb=a[...,:3]; H,W=rgb.shape[:2]; fov,asp,c,l=cam(name); print(name,W,H,fov,asp,c,l)
    pts=[project((cx+sx*w/2,cy+sy*h/2,cz),fov,c,l,W,H) for sx,sy in((-1,1),(1,1),(1,-1),(-1,-1))]; print([tuple(round(q,1) for q in p) for p in pts])
    np.save(f'/tmp/calpts_{name}.npy',np.array(pts)); x0,y0=np.floor(np.min(pts,0)).astype(int)-14; x1,y1=np.ceil(np.max(pts,0)).astype(int)+14; crop=np.clip(rgb[y0:y1,x0:x1],0,1)**(1/2.2)*255; cv2.imwrite(f'/tmp/cal_{name}_a.png',cv2.resize(crop[...,::-1].astype(np.uint8),None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST))
    # light on the sheet : where the old paper was white
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[360,0],[360,480],[0,480]]),np.float32(pts)); SS=4; Ms=np.diag([SS,SS,1.])@np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@M
    warp=lambda t:cv2.resize(cv2.warpPerspective(t.astype(np.float32),Ms,((x1-x0)*SS,(y1-y0)*SS),flags=cv2.INTER_AREA),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    o,n_=warp(old),warp(new); m=warp(np.ones(old.shape[:2],np.float32)); R=rgb[y0:y1,x0:x1].copy(); white=((o.min(2)>.72)&(m>.99)).astype(np.float32); I=np.where(white[...,None]>0,R/np.maximum(o,.05),0); B=lambda s_:(cv2.GaussianBlur(I,(0,0),s_),cv2.GaussianBlur(white,(0,0),s_)[...,None]); (i1,w1),(i2,w2)=B(5),B(30); irr=(i1+i2*.004)/(w1+w2*.004)
    n_=cv2.GaussianBlur(n_/np.maximum(m,1e-3)[...,None],(0,0),.62,borderType=cv2.BORDER_REPLICATE)+.018; q=n_*irr; out=R*(1-m[...,None])+q*m[...,None]; edge=(m>.02)&(m<.98); out[edge]=R[edge]*(1-m[edge][:,None])+q[edge]*m[edge][:,None]; rgb[y0:y1,x0:x1]=out
    crop=np.clip(rgb[y0:y1,x0:x1],0,1)**(1/2.2)*255; cv2.imwrite(f'/tmp/cal_{name}_b.png',cv2.resize(crop[...,::-1].astype(np.uint8),None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST))
    np.save(f'/tmp/calpatch_{name}.npy',np.concatenate([np.array([x0,y0,x1,y1],np.float32),out.astype(np.float32).ravel()]))
    # same encoding as roomexport2.py, room picture only
    rng=np.random.RandomState(0); G=1.; e=np.sqrt(np.clip(rgb*G,0,4)/4)*255; e=e+rng.uniform(-.5,.5,e.shape); Image.fromarray(np.clip(np.round(e),0,255).astype(np.uint8)).save(f'../src/a/room_{name}.webp',quality=88,method=6); print('saved',name,os.path.getsize(f'../src/a/room_{name}.webp')//1024,'KB')
