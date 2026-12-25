import numpy as np
from PIL import Image
rng=np.random.RandomState(7)
def tile_noise(n,oct_=((4,1.),(8,.5),(16,.25),(32,.12)),seed=0):
    r=np.random.RandomState(seed); out=np.zeros((n,n),np.float32)
    y,x=np.mgrid[0:n,0:n]/n
    for f,a in oct_:
        g=r.rand(f,f).astype(np.float32); xi=x*f; yi=y*f; x0=np.floor(xi).astype(int); y0=np.floor(yi).astype(int); u=xi-x0; v=yi-y0; u=u*u*(3-2*u); v=v*v*(3-2*v)
        A=g[y0%f,x0%f];B=g[y0%f,(x0+1)%f];C=g[(y0+1)%f,x0%f];D=g[(y0+1)%f,(x0+1)%f]; out+=a*((A*(1-u)+B*u)*(1-v)+(C*(1-u)+D*u)*v)
    return (out-out.min())/(out.max()-out.min())
def drops(n,count,rmin,rmax,seed,stretch=1.15):
    """RG normal, B height/mask, A birth threshold"""
    r=np.random.RandomState(seed); H=np.zeros((n,n),np.float32); T=np.zeros((n,n),np.float32); y,x=np.mgrid[0:n,0:n].astype(np.float32)
    rad=np.sort(rmin+(rmax-rmin)*r.rand(count)**2.6)[::-1]; placed=[]
    for R in rad:
        for _ in range(12):
            cx,cy=r.rand(2)*n; ok=True
            for (a,b,c) in placed:
                dx=abs(cx-a);dx=min(dx,n-dx);dy=abs(cy-b);dy=min(dy,n-dy)
                if dx*dx+dy*dy<(R+c)**2*1.10: ok=False;break
            if ok: break
        if not ok: continue
        placed.append((cx,cy,R)); th=r.rand(); w=[r.rand()*6.28 for _ in range(3)]
        m=int(R*1.6)+2; ix=(np.arange(int(cx)-m,int(cx)+m+1)); iy=(np.arange(int(cy)-m,int(cy)+m+1)); X,Y=np.meshgrid(ix-cx,(iy-cy)/stretch)
        a=np.arctan2(Y,X); rr=R*(1+.10*np.sin(2*a+w[0])+.07*np.sin(3*a+w[1])); q=np.hypot(X,Y)/rr; h=np.sqrt(np.clip(1-q*q,0,1))*R
        gx,gy=np.meshgrid(ix%n,iy%n); sel=h>H[gy,gx]; H[gy[sel],gx[sel]]=h[sel]; T[gy[sel],gx[sel]]=th
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))*.5; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.5; nz=1/np.sqrt(gx*gx+gy*gy+1); nx=-gx*nz; ny=-gy*nz
    M=np.clip(H/ (rmax*.35),0,1)**.5
    return np.stack([nx*.5+.5,ny*.5+.5,M,T],-1)
a=drops(512,900,2.2,15,3); Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8),'RGBA').save('../src/a/drops.png')
h=tile_noise(256,((32,1.),(64,.7),(128,.35)),5); gx=(np.roll(h,-1,1)-np.roll(h,1,1))*3; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*3
b=np.stack([np.clip(gx+.5,0,1),np.clip(gy+.5,0,1),tile_noise(256,seed=11),tile_noise(256,((2,1.),(4,.6),(8,.4),(16,.2)),12)],-1); Image.fromarray((b*255).astype(np.uint8),'RGBA').save('../src/a/noise.png')
import os; print([ (f,os.path.getsize('../src/a/'+f)//1024) for f in ('drops.png','noise.png')])
