import ctypes, numpy as np, os
from ctypes import c_int, c_float, POINTER, Structure
_d=os.path.dirname(os.path.abspath(__file__))
L=ctypes.CDLL(os.path.join(_d,'libsdf.so'))
class Prim(Structure):
    _fields_=[('type',c_int),('op',c_int),('k',c_float),('R',c_float*9),('t',c_float*3),('p',c_float*8)]
fp=POINTER(c_float)
def _f(a): return a.ctypes.data_as(fp)
def rot(rx=0,ry=0,rz=0):
    rx,ry,rz=np.radians([rx,ry,rz]); cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Z@Y@X
def align_y(v,roll=0):
    v=np.asarray(v,float); v=v/np.linalg.norm(v); a=np.array([0,0,1.]) if abs(v[2])<0.95 else np.array([1.,0,0])
    x=np.cross(v,a); x/=np.linalg.norm(x); z=np.cross(x,v)
    M=np.stack([x,v,z],1)
    if roll: M=M@rot(0,roll,0)
    return M
class Model:
    """ordered list of primitives, each with bone name + op"""
    def __init__(s): s.pr=[]; s.bone=[]; s.meta=[]
    def _add(s,type,R,t,p,op,k,bone,groove=0):
        q=Prim(); q.type=type; q.op={'u':0,'s':1,'i':2,'g':3}[op]; q.k=k
        Rt=np.asarray(R,float).T.reshape(-1)
        for i in range(9): q.R[i]=float(Rt[i])
        for i in range(3): q.t[i]=float(t[i])
        p=list(p)+[0]*(8-len(p)); 
        if op=='g': p[7]=groove
        for i in range(8): q.p[i]=float(p[i])
        s.pr.append(q); s.bone.append(bone); return s
    def ell(s,c,r,rot3=(0,0,0),op='u',k=.02,bone='root'): return s._add(0,rot(*rot3),c,r,op,k,bone)
    def sup(s,c,r,e=3,rot3=(0,0,0),op='u',k=.02,bone='root'): return s._add(5,rot(*rot3),c,list(r)+[e],op,k,bone)
    def cone(s,a,b,r1,r2,sx=1,sz=1,roll=0,op='u',k=.02,bone='root'):
        a=np.asarray(a,float);b=np.asarray(b,float); h=np.linalg.norm(b-a)
        return s._add(1,align_y(b-a,roll),a,[h,r1,r2,sx,sz],op,k,bone)
    def box(s,c,b,r=.01,rot3=(0,0,0),op='u',k=.02,bone='root'): return s._add(2,rot(*rot3),c,list(b)+[r],op,k,bone)
    def torus(s,c,R,r,sz=1,rot3=(0,0,0),op='u',k=.02,bone='root'): return s._add(3,rot(*rot3),c,[R,r,sz],op,k,bone)
    def cyl(s,c,R,h,r=.005,sx=1,sz=1,rot3=(0,0,0),op='u',k=.02,bone='root'): return s._add(4,rot(*rot3),c,[R,h,r,sx,sz],op,k,bone)
    def plane(s,c,rot3=(0,0,0),op='i',k=.0,bone='root'): return s._add(6,rot(*rot3),c,[],op,k,bone)
    def poly(s,pts,rs,k=.01,bone='root',op='u',k0=None,**kw):
        for i in range(len(pts)-1): s.cone(pts[i],pts[i+1],rs[i],rs[i+1],op=op,k=(k0 if (i==0 and k0 is not None) else k),bone=bone if isinstance(bone,str) else bone[i],**kw)
        return s
    def append(s,o,S=1.,pivot=(0,0,0),off=(0,0,0),bone=None,k0=None):
        pv=np.asarray(pivot,float); of=np.asarray(off,float)
        for i,(q,b) in enumerate(zip(o.pr,o.bone)):
            r=Prim(); ctypes.pointer(r)[0]=q; t=np.array(q.t[:]); t=pv+(t-pv)*S+of
            for j in range(3): r.t[j]=float(t[j])
            n={0:3,1:3,2:4,3:2,4:3,5:3,6:0}[q.type]
            for j in range(n): r.p[j]=float(q.p[j]*S)
            r.p[7]=float(q.p[7]*S); r.k=float(q.k*S)
            if i==0 and k0 is not None: r.k=k0
            s.pr.append(r); s.bone.append(bone or b)
        return s
    def arr(s): return (Prim*len(s.pr))(*s.pr)
    def eval(s,P):
        P=np.ascontiguousarray(P,np.float32); o=np.empty(len(P),np.float32); L.eval_points(s.arr(),len(s.pr),_f(P),len(P),_f(o)); return o
    def each(s,P):
        P=np.ascontiguousarray(P,np.float32); o=np.empty((len(P),len(s.pr)),np.float32); L.eval_each(s.arr(),len(s.pr),_f(P),len(P),_f(o)); return o
    def normals(s,P,e=.0008):
        P=np.ascontiguousarray(P,np.float32); o=np.empty((len(P),3),np.float32); L.grad(s.arr(),len(s.pr),_f(P),len(P),c_float(e),_f(o)); return o
    def mesh(s,lo,hi,h,target=None):
        from skimage.measure import marching_cubes
        lo=np.asarray(lo,np.float32);hi=np.asarray(hi,np.float32); n=np.ceil((hi-lo)/h).astype(int)+1
        g=np.empty(tuple(n),np.float32); L.eval_grid(s.arr(),len(s.pr),_f(np.ascontiguousarray(lo)),c_float(h),int(n[0]),int(n[1]),int(n[2]),_f(g))
        v,f,_,_=marching_cubes(g,0.0); v=v.astype(np.float32)*h+lo; f=f[:,::-1].astype(np.int32)
        if target and len(f)>target:
            import fast_simplification
            v,f=fast_simplification.simplify(v,f,target_count=int(target),agg=4)
            v=v.astype(np.float32); f=f.astype(np.int32)
        # project onto the surface
        for _ in range(3):
            d=s.eval(v); v=v-s.normals(v)*np.clip(d,-h,h)[:,None]
        nrm=s.normals(v)
        # fix orientation
        a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; fn=np.cross(b-a,c-a); 
        if (fn*nrm[f[:,0]]).sum()<0: f=f[:,::-1].copy()
        return v,f,nrm
