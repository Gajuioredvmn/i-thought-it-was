import sys; sys.path.insert(0,'.')
import numpy as np, bl, time, bpy, pickle
from sdf import *

def mats():
    M={}
    M['skin']=bl.mat('skin',rough=.42,sss=.30,sssr=(1,.32,.16),sssscale=.022,attr='Col',bump=[(160,.08,.002,6),(35,.10,.004,3)],coat=.18,coatr=.28)
    M['hair']=bl.mat('hair',rough=.42,attr='Col',bump=[(300,.25,.002,4)]); M['hairw']=bl.mat('hairw',rough=.7,attr='Col',sss=.2,sssscale=.01)
    M['cloth']=bl.mat('cloth',rough=.95,attr='Col',sheen=.4,bump=[(420,.5,.003,3),(40,.2,.004,3)],spec=.1); M['gold']=bl.mat('gold',rough=.22,metal=1,attr='Col')
    M['metal']=bl.mat('metal',rough=.25,metal=1,attr='Col'); M['plastic']=bl.mat('plastic',rough=.28,coat=.5,attr='Col',sss=.05,sssscale=.01); M['nail']=M['skin']; return M
def build(n,off=(0,0,0)):
    d=pickle.load(open(f'/tmp/m_{n}.pkl','rb')); M=mats(); off=np.array(off,float)
    for p in d['parts']:
        o=bl.mesh(p['name'],p['v']+off.astype(np.float32),p['f'],p['col']); bl.assign(o,M[p['mat']])
    F=d['face']; H=np.array(d['H'])+off; S=d['S']
    ew=bl.mat('ew',col=(.82,.80,.75),rough=.12); ep=bl.mat('ep',col=(.012,.01,.01),rough=.08); lid=bl.mat('lid',col=F['lidcol'],rough=.45,sss=.2,sssscale=.01)
    for s in(-1,1):
        c=H+np.array(F['eye'])*(s,1,1)*S; r=F['er']*S
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=24,radius=r,location=bl.b(c)); bpy.ops.object.shade_smooth(); bl.assign(bpy.context.object,ew)
        pc=c+np.array([-s*.05*r,0,r*(1-.30*F['pr'])]); bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=r*F['pr'],location=bl.b(pc)); o=bpy.context.object; o.scale=(1,.42,1); bpy.ops.object.shade_smooth(); bl.assign(o,ep)
        if F.get('shades'): continue
        m=Model(); m.ell(c,(r*1.13,)*3,k=0); a=np.radians(90-F['lid']*150); m.plane(c+np.array([0,r*.0,0]),rot3=(180,0,0),op='i',k=.0)
        m=Model(); m.ell((0,0,0),(r*1.13,)*3,k=0); m.plane((0,0,0),rot3=(180-(1-2*F['lid'])*52,0,0),op='i',k=.002); 
        v,f,_=m.mesh((-r*1.3,)*3,(r*1.3,)*3,r/14); R=rot(0,0,s*F['tilt']); v=v@R.T+c; o=bl.mesh('lid',v.astype(np.float32),f); bl.assign(o,lid)
        m=Model(); m.ell((0,0,0),(r*1.11,)*3,k=0); m.plane((0,0,0),rot3=(62,0,0),op='i',k=.002); v,f,_=m.mesh((-r*1.3,)*3,(r*1.3,)*3,r/14); v=v+c; o=bl.mesh('lid',v.astype(np.float32),f); bl.assign(o,lid)
        if F.get('brow'):
            from chars import ALL
    return d
if __name__=='__main__':
    names=sys.argv[1].split(','); spp=int(sys.argv[2]); w,h=int(sys.argv[3]),int(sys.argv[4]); view=sys.argv[5] if len(sys.argv)>5 else 'full'
    for n in names:
        sc=bl.reset(res=(w,h),spp=spp); bl.world((.35,.28,.22),.55); d=build(n)
        bl.area((.9,1.7,1.3),(0,.5,0),.5,42,(1,.80,.58)); bl.area((-1.2,.6,1.0),(0,.5,0),.8,11,(.75,.88,1.0)); bl.area((-.9,.2,-.5),(0,.5,0),.4,22,(1,.42,.15)); bl.area((.9,1.0,-.9),(0,.6,0),.5,18,(1,.75,.5))
        H=d['H']
        if view=='head': bl.camera((0.0,H[1]+.0,1.25),(0,H[1]-.03,0),fov=24)
        else: bl.camera((0,.62,1.9),(0,.50,0),fov=38)
        bl.render(f'/home/claude/game/prev/{view}_{n}.png')
    import subprocess
