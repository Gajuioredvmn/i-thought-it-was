import numpy as np, chars
from sdf import Model, rot
from anatomy import *
from chars import *
chars.dots=lambda *a,**k: []
TB=('hip','spine','belly','chest','pecL','pecR')
def shell(sk,off,bones=TB,arms=False):
    """cloth that follows the real body : the same primitives, blown up a little"""
    import ctypes
    from sdf import Prim
    o=Model()
    for q,b in zip(sk.pr,sk.bone):
        if q.op!=0 or not(b in bones or (arms and b.startswith('uarm') and q.type==0)): continue
        r=Prim(); ctypes.pointer(r)[0]=q
        if q.type in(0,2,5):
            for j in range(3): r.p[j]+=off
        elif q.type==1: r.p[1]+=off*.92; r.p[2]+=off*.92
        o.pr.append(r); o.bone.append(b)
    return o
def wrinkles(sh,L,seed=0):
    rng=np.random.RandomState(seed)
    for (x0,y0,x1,y1,x2,y2,r,op) in L:
        P=[]
        for (x,y) in((x0,y0),(x1,y1),(x2,y2)): P.append(zray(sh,[(x+rng.uniform(-.006,.006),y)])[0])
        sh.poly(P,[r*.6,r,r*.6],op=op,k=.018,bone='belly')
    return sh
WR=[(-.110,.255,-.085,.205,-.055,.180,.0034,'s'),(.110,.255,.080,.205,.050,.185,.0034,'s'),(-.150,.190,-.105,.150,-.060,.140,.0040,'u'),(.150,.190,.105,.150,.060,.140,.0040,'u'),(-.135,.300,-.110,.265,-.075,.250,.0036,'u'),(.135,.300,.110,.265,.075,.250,.0036,'u'),(-.120,.130,-.070,.105,-.020,.100,.0034,'s'),(.120,.130,.070,.105,.020,.100,.0034,'s')]
def sleeves(sh,p,off,sl):
    Sg=V(p.get('sh',.205)+.018,p.get('shy',.485)-.012,-.012); Eg=V(p.get('sh',.205)+p.get('elx',.105),p.get('shy',.485)-p.get('ely',.235),p.get('elz',-.005)); a_=p.get('arm',.05)
    for s,n in((-1,'L'),(1,'R')):
        a=Sg*V(s,1,1); b=lerp(Sg,Eg,sl)*V(s,1,1); sh.cone(a,b,a_*1.02+off+.002,a_*.95+off+.007,k=.04,bone='uarm'+n)
    for s,n in((-1,'L'),(1,'R')):
        d=(Eg-Sg)*V(s,1,1); d/=np.linalg.norm(d); P=lerp(Sg,Eg,sl+.08)*V(s,1,1)+d*.075; ang=np.degrees(np.arctan2(d[0],-d[1])); sh.box(P,(.12,.075,.12),r=.004,rot3=(0,0,ang),op='s',k=.006,bone='uarm'+n)
    return sh
def shirt_model(sk,p,off=.010,sl=.52,neck=(.080,.082,.088),ny=.628,seed=8,wr=WR):
    sh=shell(sk,off,arms=True); sleeves(sh,p,off,sl); wrinkles(sh,wr,seed); sh.ell((0,ny,.035),neck,op='s',k=.010,bone='chest'); return sh
def collar(m,H,r=.078,y=.600,open_=34,k=.004):
    """turned-down collar as two leaves around the neck"""
    pts=[]
    for i in range(25):
        a=np.radians(open_+(360-2*open_)*i/24); pts.append(V(np.sin(a)*r,y+.012-.030*max(0,np.cos(a))**1.5,.010+np.cos(a)*r*.95))
    for i in range(24): m.cone(pts[i],pts[i+1],.0085,.0085,k=k,bone='chest'); m.cone(pts[i]*V(1.16,1,1.16)+V(0,-.024,.002),pts[i+1]*V(1.16,1,1.16)+V(0,-.024,.002),.0065,.0065,k=.016,bone='chest')
    for s,P in((1,pts[0]),(-1,pts[-1])): m.poly([P+V(0,.002,.002),P*V(1.25,1,1)+V(s*.012,-.040,.014)],[.0100,.0050],k=.010,bone='chest')
    return m
class Union:
    def __init__(u,*m): u.m=m
    def eval(u,P): return np.min([m.eval(P) for m in u.m],axis=0)
    def normals(u,P): i=np.argmin([m.eval(P) for m in u.m],axis=0); N=np.stack([m.normals(P) for m in u.m]); return N[i,np.arange(len(P))]
class Sheet:
    """a ready mesh that behaves like a model where the pipeline wants one"""
    def __init__(q,v,f,n): q.v,q.f,q.n=v.astype(np.float32),f.astype(np.int32),n.astype(np.float32)
    def mesh(q,*a): return q.v,q.f,q.n
def leaf(skin,cloth,s,y,r,zc=.010,tip=.050,side=.034,af=13.,at=46.,nu=72,nv=14,lift=.0050,drop=.030):
    """one side of a shirt collar : folded over at the neck, lying on whatever cloth is below, ending in a point in front"""
    U=np.linspace(0,1,nu); a=np.radians(af+(180-af)*U); T=np.stack([s*np.sin(a)*r,y-drop*np.clip(np.cos(a),0,1)**1.3+.004*np.clip(-np.cos(a),0,1),zc+np.cos(a)*r*.95],1).astype(np.float32)
    for _ in range(10): d=skin.eval(T); n=skin.normals(T); n[:,1]*=.25; n/=np.linalg.norm(n,axis=1,keepdims=True); T=T-n*np.clip(d-.0055,-.01,.01)[:,None]   # stands just off the neck
    # keep the fold above the cloth
    for _ in range(12): d=cloth.eval(T); T[:,1]+=np.clip(.0095-d,0,.006)
    ker=np.array([1,2,3,2,1])/9.
    def sm(P,k=2):
        for _ in range(k): Q=np.pad(P,((2,2),(0,0)),mode='edge'); P=np.stack([np.convolve(Q[:,j],ker,'valid') for j in range(3)],1)
        return P.astype(np.float32)
    T=sm(T,3); L=np.interp(U,[0,.12,.38,1],[tip,tip*.86,side,side*.95]); b=np.radians(at+(180-at)*U**.85); O=np.stack([s*np.sin(b),np.zeros(nu),np.cos(b)],1)
    rows=[T+np.array([0,-.016,0])-O*.0010,T+np.array([0,.0015,0])]; P=T+O*.0042+np.array([0,.0012,0]); rows.append(P.copy()); h=L/(nv-1)
    for j in range(nv-1):
        n=cloth.normals(P.astype(np.float32)); D=O*.72+np.array([0,-1.,0]); D=D-n*(D*n).sum(1,keepdims=True); D/=np.linalg.norm(D,axis=1,keepdims=True); P=P+D*h[:,None]
        for _ in range(4): P=P-cloth.normals(P.astype(np.float32))*np.clip(cloth.eval(P.astype(np.float32))-lift*(1+.7*(1-j/(nv-2))),-.006,.004)[:,None]
        P=sm(P,1) if j<nv-2 else P; rows.append(P.copy())
    G=np.stack(rows); m=G.shape[0]
    du=np.gradient(G,axis=1); dv=np.gradient(G,axis=0); N=np.cross(du,dv)*s; N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
    if (N[4:]*cloth.normals(G[4:].reshape(-1,3).astype(np.float32)).reshape(m-4,nu,3)).sum()<0: N=-N
    v=[G.reshape(-1,3)]; nn=[N.reshape(-1,3)]; f=[]; I=lambda i,j:i*nu+j
    for i in range(m-1):
        for j in range(nu-1): f+=[[I(i,j),I(i+1,j),I(i,j+1)],[I(i,j+1),I(i+1,j),I(i+1,j+1)]]
    # the rim has thickness : front edge and lower edge go down to the cloth
    E=[(i,0) for i in range(1,m)]+[(m-1,j) for j in range(1,nu)]; o=m*nu; base=np.array([G[i,j] for i,j in E]); ne=np.array([N[i,j] for i,j in E]); out=np.array([(G[i,j]-G[i,min(j+3,nu-1)] if j==0 and i<m-1 else G[i,j]-G[i-2,j]) for i,j in E]); out/=np.linalg.norm(out,axis=1,keepdims=True); ro=(ne+out); ro/=np.linalg.norm(ro,axis=1,keepdims=True); v+=[base+out*.0012-ne*.0010,base+out*.0004-ne*.0068]; nn+=[ro,out]; k=len(E)
    idx=[I(i,j) for i,j in E]
    for q in range(k-1): f+=[[idx[q],idx[q+1],o+q],[o+q,idx[q+1],o+q+1],[o+q,o+q+1,o+k+q],[o+k+q,o+q+1,o+k+q+1]]
    v=np.concatenate(v); nn=np.concatenate(nn); f=np.array(f); A,B,C=v[f[:,0]],v[f[:,1]],v[f[:,2]]; fn=np.cross(B-A,C-A); flip=(fn*(nn[f[:,0]]+nn[f[:,1]]+nn[f[:,2]])).sum(1)<0; f[flip]=f[flip][:,::-1]; return Sheet(v,f,nn)
def collars(c,skin,cloth,col,**k):
    for s,n in((-1,'L'),(1,'R')): c.part('collar'+n,leaf(skin,cloth,s,**k),'cloth',0,0,col,(),(0,0,0),(0,0,0))
def cover(c,*names): c.cover=names; return c
def drop(c,*names): c.parts=[p for p in c.parts if p['name'] not in names]; return c
# ---------------- 捷運 : 搖滾哥 (mohawk, hoops)
def rocker():
    c=heat(); c.name='rocker'; S=c.S; H=np.array(c.H); h=c.headmodel; drop(c,'band','hair'); rng=np.random.RandomState(12)
    q=Model()
    n=17
    for i in range(n):
        u=i/(n-1); ph=np.radians(-62+178*u)   # front .. back over the crown
        d=np.array([0,np.cos(ph),-np.sin(ph)]); P=np.array([[0,.010+d[1]*.16,-.006+d[2]*.16]],np.float32); P=on_surface(h,P)[0]; L=(.105+.040*np.sin(np.pi*u)**.7)*(1 if u<.86 else .75)
        lean=np.array([0,.10,-.42]); dd=d+lean*.55; dd/=np.linalg.norm(dd)
        q.poly([P-d*.006,P+dd*L*.38,P+dd*L*.74,P+dd*L*1.06+np.array([0,.0,-.010])],[.0215,.0165,.0105,.0022],k=.012,k0=.016)
        for j in range(5):
            s=rng.uniform(-1,1); a=rng.uniform(.6,1.0); o=np.array([s*.013,0,rng.uniform(-.010,.010)]); e=dd+np.array([s*.10,0,rng.uniform(-.14,.10)]); e/=np.linalg.norm(e); q.poly([P+o,P+o*1.05+e*L*.55*a,P+o*.7+e*L*1.02*a],[.0074,.0058,.0012],k=.0045)
    # goatee, longer
    for i in range(16):
        a=(i-7.5)/7.5; Pz=zray(h,[(a*.019,-.139-.010*(1-a*a))])[0]; q.poly([Pz+(0,.002,-.003),Pz+(-a*.004,-.022,.008),Pz+(-a*.012,-.052+.014*a*a,.004)],[.0058,.0052,.0014],k=.003)
    hair=Model(); hair.append(q,S,(0,0,0),H,bone='head')
    def two(v,n,col):   # crest burns from root to tip
        r=np.linalg.norm((v-H)/S-np.array([0,.01,-.006]),axis=1); t=np.clip((r-.105)/.15,0,1)[:,None]; o=np.array([.80,.035,.10])*(1-t)+np.array([1.0,.30,.05])*t; g=(v[:,1]<H[1]-.07*S)[:,None]; return np.where(g,np.array([.022,.014,.012]),o)
    c.part('hair',hair,'hair',.0022,30000,(.8,.05,.1),[('fn',two)],(-.12,.55,-.30),(.12,1.22,.28))
    # shaved sides : stubble shade on the scalp
    sk=c.parts[0]; 
    def stub(v,n,col):
        l=(v-H)/S; d=np.clip((l[:,1]-.030)/.02,0,1)*np.clip((.075-l[:,2])/.03,0,1)*(np.linalg.norm(l,axis=1)>.08)*(l[:,1]>-.1); return col*(1-.62*d[:,None])+np.array([.10,.070,.065])*.62*d[:,None]
    sk['paint'].append(('fn',stub)); sk['tris']=66000
    # studded wrist bands
    b=Model()
    S_,E_,W_=c.J
    for s,nm in((-1,'L'),(1,'R')):
        f=V(s,1,1); d=(W_-E_); L=np.linalg.norm(d); d=d/L; P=(W_-d*.030)*f; dd=d*f; b.cone(P-dd*.020,P+dd*.018,.0345,.0315,k=0,bone='farm'+nm)
        u=np.cross(dd,V(0,1,0)); u/=np.linalg.norm(u); w=np.cross(dd,u)
        for i in range(9):
            a=2*np.pi*i/9; o=u*np.cos(a)+w*np.sin(a); b.ell(P+o*.0335-dd*.001,(.0058,.0058,.0058),k=.0,bone='farm'+nm)
    def studs(v,n,col):
        out=np.tile(np.array([.018,.014,.014],np.float32),(len(v),1)); return out
    c.part('cuff',b,'cloth',.0016,9000,(.018,.014,.014),[('fn',studs)],(-.50,-.02,-.12),(.50,.45,.32))
    c.part('stud',_studs(c),'metal',.0011,5000,(.60,.59,.57),(),(-.50,-.02,-.12),(.50,.45,.32))
    for p in c.parts:
        if p['name']=='towel': p['col']=(.035,.050,.085)
        if p['name']=='shirt':
            sm=shirt_model(sk['model'],c.p,off=.010,sl=.52,neck=(.078,.082,.086),ny=.630,seed=8); R=[]
            for i in range(41):
                a=2*np.pi*i/40; q0=np.array([[np.sin(a)*.079,.598-.050*max(0,np.cos(a))**1.6+.004*(np.cos(a)<0),.004+np.cos(a)*.080]],np.float32); q1=on_surface(sk['model'],q0)[0]; R.append(q1+sk['model'].normals(q1[None])[0]*.0062)
            for i in range(40): sm.cone(R[i],R[i+1],.0082,.0082,k=.003,bone='chest')
            p['col']=(.020,.019,.022); p['model']=sm
    c.hit=[('ell',(0,.150,-.055),(.030,.085,.125),'head','hair')]
    for s in(-1,1): c.hit.append(('ell',(s*.114,-.108,.002),(.012,.042,.042),'head','ring'))
    c.face.update(browcol=(.02,.013,.011),liner=1,brow=[(.016,.012),(.042,.025),(.066,.026)],browr=(.0052,.0070,.0040)); return cover(c,'shirt','towel')
def _studs(c):
    b=Model(); S_,E_,W_=c.J
    for s,nm in((-1,'L'),(1,'R')):
        f=V(s,1,1); d=(W_-E_); d=d/np.linalg.norm(d); P=(W_-d*.030)*f; dd=d*f; u=np.cross(dd,V(0,1,0)); u/=np.linalg.norm(u); w=np.cross(dd,u)
        for i in range(9): a=2*np.pi*i/9; o=u*np.cos(a)+w*np.sin(a); b.cone(P+o*.0320,P+o*.0445,.0062,.0016,k=0,bone='farm'+nm)
    return b
# ---------------- 麵攤 : 雙胞胎
def twin2(which):
    c=twin(which); S=c.S; H=np.array(c.H); h=c.headmodel; p=c.p; drop(c,'towel','legs'); hr=[q for q in c.parts if q['name']=='hair'][0]; drop(c,'hair')
    if which=='B':
        q=Model(); rng=np.random.RandomState(4)
        for s in(-1,1):
            for i in range(9):
                x=.003+i*.0046; P=zray(h,[(s*x,-.083-.0006*i)])[0]; q.poly([P+(0,0,-.002),P+(s*.012,-.006,.009),P+(s*.030,-.020-.0016*i,.005)],[.0056,.0062,.0016],k=.0035)
        for i in range(16):
            a=(i-7.5)/7.5; P=zray(h,[(a*.020,-.140-.008*(1-a*a))])[0]; q.poly([P+(0,.002,-.003),P+(-a*.003,-.014,.006),P+(-a*.010,-.030+.010*a*a,.003)],[.0062,.0056,.0014],k=.003)
        hair=Model(); hair.append(q,S,(0,0,0),H,bone='head'); c.part('hair',hair,'hairw',.0020,12000,(.80,.79,.76),(),(-.12,.52,.02),(.12,.80,.30))
    sh=shirt_model(c.parts[0]['model'],p,off=.013,sl=.60,neck=(.062,.080,.074),ny=.612,seed=3 if which=='A' else 5); collars(c,c.parts[0]['model'],sh,(.62,.64,.64) if which=='A' else (.60,.52,.38),y=.590,r=.064,tip=.046,side=.030)
    c.pat=dict(t=1,a=(.62,.66,.70) if which=='A' else (.60,.52,.38),b=(.07,.17,.36) if which=='A' else (.32,.075,.040),s=.036)
    c.part('shirt',sh,'cloth',.0034,26000,(.62,.64,.64) if which=='A' else (.60,.52,.38),(),(-.38,-.09,-.25),(.38,.76,.24)); c.face['brow' if False else 'lid']=.34
    return cover(c,'shirt')
# ---------------- 水果攤 : 老闆 (tank top, a green striped towel tied round his head against the heat)
def vendor():
    c=coach(); c.name='vendor'; S=c.S; H=np.array(c.H); p=c.p; drop(c,'hair','towel','legs')
    sk=c.parts[0]; base=(.560,.262,.146); sk['col']=base; sk['paint']=flush(H,S,cheek=(.060,-.055,.080),nose_=(0,-.046,.126),col=(.70,.20,.115),a=.50)+knuckles(c.J,(.66,.22,.14))
    sh=shell(c.parts[0]['model'],.0075); wrinkles(sh,WR,4)
    sh.ell((0,.655,.070),(.098,.165,.120),op='s',k=.010,bone='chest'); sh.ell((0,.655,-.100),(.092,.120,.100),op='s',k=.010,bone='chest')
    for s,n in((-1,'L'),(1,'R')): sh.ell((s*.302,.490,-.005),(.142,.178,.240),op='s',k=.010,bone='chest')
    c.pat=dict(t=2,a=(.76,.75,.71),b=(.52,.52,.50),s=.0066,y=.70)
    c.part('shirt',sh,'cloth',.0032,26000,(.76,.75,.71),(),(-.36,-.09,-.26),(.36,.78,.28))
    ht,SDE,KN=headtowel(); hat=Model(); hat.append(ht,S,(0,0,0),H,bone='head')
    def hc(v,n,col):
        l=(v-H)/S; return towelpaint(l,SDE,KN)
    c.part('hat',hat,'cloth',.0021,40000,(.17,.40,.10),[('fn',hc)],(-.20,.76,-.20),(.22,1.02,.20))
    c.hidet=-.0042; c.hit=[('ell',(0,.018,-.006),(.112,.114,.124),'head','hat')]; c.face.update(lid=.24,lidcol=(.50,.225,.125),lip=(.50,.165,.115),iris=(.10,.055,.025),browcol=(.028,.018,.012),brow=[(.015,.0225),(.043,.0228),(.069,.0108)],browr=(.0052,.0066,.0032)); return cover(c,'shirt','hat')
RIMY,RIMS=.0245,.360
def rimpt(D,a):
    a=np.atleast_1d(np.asarray(a,float)); lo=np.full(len(a),.04); hi=np.full(len(a),.21)
    for _ in range(26):
        r=(lo+hi)/2; z=np.cos(a)*r; P=np.stack([np.sin(a)*r,RIMY+RIMS*z,z],1).astype(np.float32); d=D.eval(P); lo=np.where(d<0,r,lo); hi=np.where(d<0,hi,r)
    r=(lo+hi)/2; z=np.cos(a)*r; return np.stack([np.sin(a)*r,RIMY+RIMS*z,z],1)
def headtowel():
    D=Model(); D.sup((0,.014,-.006),(.1070,.1100,.1175),2.7,k=0)
    m=Model(); m.append(D); tilt=np.degrees(np.arctan(RIMS)); m.plane((0,RIMY-.004,0),rot3=(180-tilt,0,0),op='i',k=.004)
    ka=np.radians(41.); K=rimpt(D,ka)[0]; K=K+K*np.array([.05,0,.05])
    # creases run from the knot over the crown
    rng=np.random.RandomState(6)
    for i,(az,el) in enumerate(((-150,20),(-118,34),(-92,50),(-66,58),(-38,50),(172,36),(-12,34),(142,30))):
        az_=np.radians(az+rng.uniform(-6,6)); e=np.radians(el); T=np.array([np.sin(az_)*np.cos(e),np.sin(e)+.18,np.cos(az_)*np.cos(e)])*.12
        L=[]
        for t in np.linspace(.12,1,6): q=K*(1-t)+T*t+np.array([0,.085*np.sin(np.pi*t),0]); L.append(on_surface(D,[q])[0])
        r=.0034*(1 if i%2 else .85); m.poly(L,[r*1.1,r,r*.9,r*.75,r*.5,r*.25],op='s' if i%2 else 'u',k=.0125)
    # twisted roll round the brow : two strands
    n=132; A=np.linspace(0,2*np.pi,n+1); R=rimpt(D,A); C0=R.mean(0); out=R-np.array([0,0,0]); 
    st=[]
    for s in(0,1):
        P=[]
        for i in range(n+1):
            t=R[(i+1)%n]-R[(i-1)%n]; t/=np.linalg.norm(t); o=np.array([np.sin(A[i]),0,np.cos(A[i])]); u=np.cross(t,o); u/=np.linalg.norm(u); o=np.cross(u,t); ph=A[i]*8+s*np.pi; P.append(R[i]+o*(.0030+.0056*np.cos(ph))+u*.0062*np.sin(ph))
        rs=[.0092*(1+.07*np.sin(A[i]*13+s*2)) for i in range(n+1)]; m.poly(P,rs,k=.0030); st.append(np.array(P))
    # knot and two stiff ends
    m.ell(K+np.array([.002,.001,.006]),(.0200,.0175,.0165),rot3=(0,40,14),k=.006); m.cone(K+np.array([-.014,.012,.012]),K+np.array([.016,-.012,.016]),.0078,.0078,k=.004)
    ends=[]
    for a,b,cut in(((.010,.010,.006),(.052,.052,-.004),(.75,.66,0)),((.012,-.004,.008),(.064,-.022,.000),(.95,-.30,0))):
        a=K+np.array(a); b=K+np.array(b); d=b-a; L=np.linalg.norm(d); d=d/L; q=Model(); q.cone(a,a+d*L*.45,.0085,.0135,sz=.46,k=0); q.cone(a+d*L*.45,b,.0135,.0205,sz=.34,k=.006); sd=np.array([-d[1],d[0],0]); 
        for k_ in(-.35,.35): q.poly([a+d*L*.30+sd*.0135*k_*.6+np.array([0,0,.0065]),b+sd*.0205*k_*1.1+np.array([0,0,.0070])],[.0022,.0032],op='s',k=.006)
        # square end
        from sdf import align_y
        q._add(6,align_y(d),b+d*.004,[],'i',.002,'head',0) if False else None
        ang=np.degrees(np.arctan2(-d[0],d[1])); q.plane(b+d*.002,rot3=(0,0,ang),op='i',k=.003); m.append(q,k0=.005); ends.append((a,b,d,sd,L))
    return m,(D,st,R),(K,ends)
def towelpaint(l,SDE,KN):
    D,st,R=SDE; K,ends=KN; g=np.array([.215,.430,.105]); dk=np.array([.012,.092,.034]); cr=np.array([.70,.74,.52]); n=len(l)
    def bands(u,w=.0290):   # u in head units : one dark band to every light one
        f=np.abs(np.mod(u/w,1.)-.5); d=np.clip((.215-f)/.055,0,1); return g[None]*(1-d[:,None])+dk[None]*d[:,None]
    y=l[:,1]-.014; u=l[:,0]*(1+.55*np.clip(-l[:,2],0,.12)/.12)+.0035*np.sin(l[:,2]*46+l[:,0]*20); o=bands(u+.0145)
    # roll : stripes turn round with the twist
    from scipy.spatial import cKDTree
    i0=[cKDTree(q).query(l) for q in st]; d0,d1=i0[0][0],i0[1][0]; near=np.minimum(d0,d1)<.0120; s=np.where(d0<d1,0,1); idx=np.where(d0<d1,i0[0][1],i0[1][1]); ang=idx/132*2*np.pi; P=np.stack(st)[s,idx]; off=l-P; w_=np.arctan2(off[:,1],off[:,0]*np.sin(ang)+off[:,2]*np.cos(ang)); u2=(w_/(2*np.pi)*3+ang*8/(2*np.pi)*1.5+s*.5); f=np.abs(np.mod(u2,1.)-.5); d=np.clip((.20-f)/.05,0,1); c_=np.clip((.055-np.abs(f-.30))/.03,0,1); r_=g[None]*(1-d[:,None])+dk[None]*d[:,None]; o[near]=r_[near]
    # ends and knot : stripes along the cloth
    for (a,b,dd,sd,L) in ends:
        t=((l-a)@dd)/L; q=(l-a)@sd; m=(t>.10)&(t<1.2)&(np.abs(q)<.026)&(np.abs(l[:,2]-(a[2]+(b[2]-a[2])*np.clip(t,0,1)))<.014)&(np.linalg.norm(l-K,axis=1)>.019); w=.0085+.0120*np.clip(t,0,1); o[m]=bands(q[m]/w[m]*.0290*.52+.0145)[...]
    k=np.linalg.norm((l-K-np.array([.002,.001,.006]))/np.array([1,1,1]),axis=1)<.0215; o[k]=bands((l[k]@np.array([.62,.78,.0]))*1.1)
    return o
# ---------------- 里長辦公室
def chief():
    c=kacho(); c.name='chief'; S=c.S; H=np.array(c.H); h=c.headmodel; p=c.p; drop(c,'towel','legs','hair')
    q=Model(); q.ell((0,.004,-.012),(.1115,.116,.120),k=.0); q.ell((0,.075,.02),(.120,.105,.170),op='s',k=.012); q.ell((0,-.125,.03),(.2,.085,.2),op='s',k=.012); q.ell((0,.0,.120),(.092,.12,.10),op='s',k=.010)
    for s in(-1,1): q.ell((s*.118,-.036,.004),(.030,.052,.036),op='s',k=.008)
    q.ell((0,-.02,-.10),(.085,.07,.045),k=.03); hair=Model(); hair.append(q,S,(0,0,0),H,bone='head'); c.part('hair',hair,'hair',.0024,9000,(.016,.013,.012),(),(-.18,.62,-.20),(.18,1.02,.20))
    sk=c.parts[0]['model']; sh=shirt_model(sk,p,off=.012,sl=.55,neck=(.074,.080,.082),ny=.632,seed=11,wr=[])
    ve=shell(sk,.022,arms=True); wrinkles(ve,[(-.150,.250,-.115,.205,-.080,.190,.0036,'s'),(.150,.250,.115,.205,.080,.190,.0036,'s'),(-.165,.180,-.120,.140,-.070,.130,.0042,'u'),(.165,.180,.120,.140,.070,.130,.0042,'u')],5)
    for s,n in((-1,'L'),(1,'R')): ve.ell((s*.272,.440,-.005),(.088,.150,.200),op='s',k=.008,bone='chest')
    ve.ell((0,.640,-.03),(.088,.095,.105),op='s',k=.008,bone='chest')
    vc=Model()
    for s in(-1,1): vc.plane((0,.225,0),rot3=(0,0,s*-(90-15.5)),op='i' if len(vc.pr) else 'u',k=0,bone='chest')
    ve.cone((0,.215,.14),(0,.40,.14),.004,.030,sz=5.5,op='s',k=.004,bone='chest'); ve.cone((0,.40,.14),(0,.62,.10),.030,.076,sz=2.4,op='s',k=.004,bone='chest')
    for y in(.205,.192): 
        for s in(-1,1): Pz=[zray(ve,[(s*x,y)])[0] for x in(.060,.095,.132)]; ve.poly(Pz,[.0022]*3,op='s',k=.003,bone='belly')
    Pz=[zray(ve,[(0,y)])[0] for y in(.215,.17,.12,.07)]; ve.poly(Pz,[.0024]*4,op='s',k=.004,bone='belly')
    collars(c,sk,Union(sh,ve),(.74,.75,.74),y=.604,r=.078,tip=.052,side=.036)
    # tie : a slice of a shell that sits on the shirt
    tie=shell(sk,.0185); tie.pr=[q for q in tie.pr]; w0,w1,y0,y1=.0125,.0275,.555,.285; an=np.degrees(np.arctan2(w1-w0,y0-y1))
    for s in(-1,1): tie.plane((s*w0,y0,0),rot3=(0,0,-s*90+s*an),op='i',k=.003,bone='chest')
    for s in(-1,1): tie.plane((0,.250,0),rot3=(0,0,180+s*42),op='i',k=.003,bone='belly')
    tie.plane((0,0,.05),rot3=(-90,0,0),op='i',k=.0,bone='chest'); tie.plane((0,.560,0),rot3=(0,0,0),op='i',k=.003,bone='chest')
    zk=float(zray(tie,[(0,.545)])[0][2]); tie.ell((0,.553,zk),(.0175,.0135,.0095),k=.004,bone='chest')
    c.part('shirt',sh,'cloth',.0032,24000,(.74,.75,.74),(),(-.40,-.09,-.26),(.40,.78,.28)); c.part('vest',ve,'cloth',.0032,24000,(.72,.175,.020),(),(-.34,-.09,-.24),(.34,.66,.27)); c.part('tie',tie,'cloth',.0018,6000,(.030,.050,.20),(),(-.05,.20,.04),(.05,.60,.30))
    # the hairpiece : ordinary, black, parted on one side, combed over, sits like a lid
    g=Model(); rng=np.random.RandomState(21); g.ell((0,.062,-.016),(.1135,.082,.1235),k=0); g.ell((.022,.112,.046),(.070,.034,.048),rot3=(-14,0,-10),k=.034); g.ell((0,-.010,-.006),(.1015,.116,.112),op='s',k=.006); g.plane((0,.032,0),rot3=(-172,0,0),op='i',k=.010)
    base=Model(); base.append(g); PX=-.046
    def part(z): return PX+.006*np.sin(z*20)
    for i in range(760):
        th=rng.uniform(0,2*np.pi); el=rng.uniform(.04,1.); r=np.sqrt(1-el*el); D=np.array([np.sin(th)*r,el*.9,np.cos(th)*r]); P=np.array([0,.036,-.012])+D*.158; P=on_surface(base,[P])[0]; sd=1 if P[0]>part(P[2]) else -1
        T=np.array([1.0*sd,-.10 if sd>0 else -.55,-.34 if P[2]<.06 else .10]); T/=np.linalg.norm(T); L=rng.uniform(.060,.090) if sd>0 else rng.uniform(.040,.058); Q=[P]
        for u in range(4): Q.append(on_surface(base,[Q[-1]+T*L*.26])[0]); T=T+np.array([0,-.16,-.04]); T/=np.linalg.norm(T)
        if Q[-1][1]<.030: continue
        n_=base.normals(np.array(Q,np.float32)); h_=[-.0012,.0012,.0021,.0016,-.0008]; g.poly([Q[a_]+n_[a_]*h_[a_] for a_ in range(5)],[.0016,.0031,.0034,.0028,.0009],k=.0019)
    pl=[on_surface(base,[(part(z),.16,z)])[0] for z in np.linspace(.088,-.052,9)]; g.poly(pl,[.0022,.0030,.0032,.0032,.0032,.0030,.0028,.0022,.0012],op='s',k=.0030)
    wg=Model(); wg.append(g,S,(0,0,0),(0,0,0),bone='head'); c.wig=wg; c.hit=[('ell',(0,.076,-.014),(.115,.074,.124),'head','wig')]
    c.face.update(lid=.42); return cover(c,'shirt','vest')
# ---------------- 三溫暖 / 休息室
def boss2():
    c=boss(); S=c.S; H=np.array(c.H); m=[q for q in c.parts if q['name']=='skin'][0]['model']; h=c.headmodel
    for mod,(k,o) in((h,(1.,V(0,0,0))),(m,(S,H))): mod.ell(tuple(V(0,-.048,.146)*k+o),tuple(V(.0315,.0300,.0285)*k),k=.010*k,bone='head')
    q=[x for x in c.parts if x['name']=='skin'][0]; q['paint'].append((hp(H,S,(0,-.048,.156)),(.0375*S,.034*S,.030*S),(.86,.045,.025),1.0)); c.face['bubble']=(0,-.066,.166); c.face['shades']=0; c.face['pick']=0; c.extra={}
    # bath towel, folded in three, on top of his head
    o=np.array([.004,.006,-.012]); tw=Model(); tw.ell(o,(.1555,.1505,.1580),k=0); R=(0,14,-3)
    for r3 in((0,0,0),): 
        Rm=rot(*R)
        for ax,d_ in((0,.078),(2,.060)):
            for s in(-1,1): 
                nn=np.zeros(3); nn[ax]=s; nn=Rm@nn; from sdf import align_y; tw._add(6,align_y(nn),o+nn*d_,[],'i',.0095,'head')
    tw.plane((0,.055,0),rot3=(180,0,0),op='i',k=.004); tw.ell(o,(.1255,.1205,.1275),op='s',k=.004)
    for e in(.0095,.0190): 
        for s in(-1,1):
            L=[]
            for t in np.linspace(-.080,.080,9): q=o+Rm@np.array([t,0,s*.0605]); d=np.array([q[0]-o[0],0,q[2]-o[2]]); a_=.1255+e; b_=.1205+e; c_=.1275+e; y=b_*np.sqrt(max(0,1-(d[0]/a_)**2-(d[2]/c_)**2)); L.append(q+np.array([0,y,0]))
            tw.poly(L,[.0024]*9,op='s',k=.003)
            L=[]
            for t in np.linspace(-.062,.062,7): q=o+Rm@np.array([s*.0785,0,t]); d=np.array([q[0]-o[0],0,q[2]-o[2]]); a_=.1255+e; b_=.1205+e; c_=.1275+e; y=b_*np.sqrt(max(0,1-(d[0]/a_)**2-(d[2]/c_)**2)); L.append(q+np.array([0,y,0]))
            tw.poly(L,[.0024]*7,op='s',k=.003)
    ht=Model(); ht.append(tw,S,(0,0,0),H,bone='head')
    def tp(v,n,col):
        l=((v-H)/S-o)@Rm; e=np.clip((.0040-np.abs(np.abs(l[:,0])-.056))/.0012,0,1); return col*(1-.9*e[:,None])+np.array([.035,.16,.42])*.9*e[:,None]
    c.part('hat',ht,'cloth',.0026,16000,(.80,.80,.78),[('fn',tp)],(-.24,.86,-.24),(.24,1.05,.24)); return c
def sumo2(): c=sumo(); return c
ALL2=dict(rocker=rocker,twinA=lambda:twin2('A'),twinB=lambda:twin2('B'),vendor=vendor,chief=chief,boss=boss2,sumo=sumo2)
