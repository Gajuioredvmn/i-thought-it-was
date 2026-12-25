import numpy as np
from sdf import Model, rot
def V(*a): return np.array(a,float)
def lerp(a,b,t): return a+(b-a)*t
def make_hand(m,wrist,d,n,side,scale=1.,curl=(20,28,22),spread=5,thumb=(35,18),bone='hand',k=.010,fat=1.0,point=False):
    """wrist pos, d=direction fingers point, n=back-of-hand normal, side=+1/-1 thumb toward side*cross(d,n)"""
    d=np.asarray(d,float); d/=np.linalg.norm(d); n=np.asarray(n,float); n-=d*np.dot(n,d); n/=np.linalg.norm(n)
    s=np.cross(d,n)*side   # toward thumb
    S=scale
    def P(a,b,c): return wrist+(d*a+s*b+n*c)*S      # along, toward thumb, up(back)
    # palm : several metacarpal cones blended
    base=P(0,0,0)
    m.cone(P(-.012,0,0),P(.03,0,0),.024*S*fat,.028*S*fat,k=.03,bone=bone)
    w=[.030,.0105,-.0095,-.0285]; L=[.040,.044,.041,.034]; R=[.0118,.0122,.0116,.0104]; M=[.082,.086,.082,.074]
    for i in range(4):
        m.cone(P(.022,w[i]*.55,0),P(M[i],w[i],.001),.0165*S*fat,.0145*S*fat,k=.022,bone=bone)
    m.ell(P(.05,0,-.006),(.034*S*fat,.034*S*fat,.02*S*fat),k=.02,bone=bone) if False else None
    m.cone(P(.03,.018,-.008),P(.062,.036,-.006),.018*S*fat,.013*S*fat,k=.02,bone=bone)
    def bend(a,ax): # rotate within d-n plane
        return a
    tips=[]
    for i in range(4):
        ang=0; sp=np.radians(spread*(1.5-i)); p=P(M[i],w[i],.001); dirr=d*np.cos(sp)+s*np.sin(sp)
        c=curl if not callable(curl) else curl(i)
        if point and i==0: c=(4,6,4)
        l=[L[i]*1.0,L[i]*.68,L[i]*.55]; r=R[i]*fat; pts=[p]; rs=[r*1.06*S]
        for j in range(3):
            ang+=c[j]; a=np.radians(ang); q=dirr*np.cos(a)-n*np.sin(a); p=p+q*l[j]*S; pts.append(p); rs.append(r*[1.0,.94,.86][j]*S)
        m.poly(pts,rs,k=.0035*S,bone=bone,k0=.012*S)
        for j in (1,2): m.ell(pts[j]+n*.001*S,(rs[j]*1.07,)*3,k=.004*S,bone=bone)
        tips.append((pts,rs))
    ta,tb=np.radians(thumb[0]),np.radians(thumb[1])
    p0=P(.022,.022,-.006); q0=d*np.cos(ta)+s*np.sin(ta)-n*.25; q0/=np.linalg.norm(q0); p1=p0+q0*.044*S
    q1=d*np.cos(tb)+s*np.sin(tb)-n*.35; q1/=np.linalg.norm(q1); p2=p1+q1*.032*S; p3=p2+q1*.022*S
    m.poly([p0,p1,p2,p3],[.0175*S*fat,.0142*S*fat,.0135*S*fat,.0118*S*fat],k=.006*S,bone=bone,k0=.022*S)
    tips.append(([p0,p1,p2,p3],None))
    return tips
def torso(m,p):
    """p : dict of shape numbers (metres)."""
    g=p.get
    W=g('w',1.); F=g('fat',1.); 
    m.ell((0,.015,-.01),(.165*W,.115,.125),k=.05,bone='hip')
    b=g('belly',(.165,.150,.135)); by=g('belly_y',.165); bz=g('belly_z',.025)
    m.ell((0,by,bz),b,k=.08,bone='belly')
    r=g('rib',(.165,.185,.115)); m.ell((0,.365,-.012),r,k=.09,bone='chest')
    sh=g('sh',.205); sy=g('shy',.485)
    m.ell((0,.455,-.02),(sh*.93,.085,.085*g('dep',1.)),k=.07,bone='chest')
    pec=g('pec',(.085,.058,.042)); px=g('pecx',.082); py=g('pecy',.402); pz=g('pecz',.078)
    for s,n in((-1,'L'),(1,'R')):
        m.ell((s*px,py,pz),pec,rot3=(0,s*18,s*-g('pecr',8)),k=g('peck',.045),bone='pec'+n)
        t=g('trap',.045)
        m.cone((s*.03,.60,-.03),(s*sh*.86,sy+.012,-.022),t*1.05,t*.9,k=.06,bone='chest')
        a=g('arm',.050); 
        m.ell((s*(sh+.012),sy-.012,-.012),(a*1.22,a*1.42,a*1.25),k=.055,bone='uarm'+n)
def arm(m,p,s,n,hand=True,**hk):
    g=p.get; sh=g('sh',.205); sy=g('shy',.485); a=g('arm',.050)
    S=V(s*(sh+.018),sy-.012,-.012)
    E=V(s*(sh+g('elx',.105)),sy-g('ely',.235),g('elz',-.005)); W=V(s*(sh+g('wrx',.125)),sy-g('wry',.415),g('wrz',.13))
    m.cone(S,E,a*1.02,a*.80,k=.04,bone='uarm'+n)
    bi=g('bi',0.0)
    if bi>0:
        mid=lerp(S,E,.45)+V(s*.004,0,.012); m.ell(mid,(a*.80+bi*.4,.075,a*.82+bi),rot3=(0,0,s*20),k=.03,bone='uarm'+n)
        m.ell(lerp(S,E,.5)+V(0,0,-.016),(a*.8+bi*.3,.08,a*.8+bi*.7),rot3=(0,0,s*20),k=.03,bone='uarm'+n)
    f=g('fore',.040)
    m.cone(E,W,a*.80,f*.72,k=.03,bone='farm'+n)
    m.ell(lerp(E,W,.28)+V(s*.004,.004,0),(f*1.12,f*1.9,f*1.12),rot3=(-38,0,s*4),k=.03,bone='farm'+n)
    d=W-E; d/=np.linalg.norm(d)
    if hand:
        # back of hand faces front/outside
        nrm=V(s*.55,.35,.75)
        make_hand(m,W+d*.008,d,nrm,g('thumbside',-1)*s*-1 if False else (1 if s<0 else -1)*-1,scale=g('hand',1.12),bone='hand'+n,fat=g('hfat',1.08),**hk)
    return S,E,W
def skeleton(p,S,E,W,neck=.60,head=.655):
    J={'root':(None,V(0,0,0)),'hip':('root',V(0,.0,0)),'spine':('hip',V(0,.12,-.02)),'belly':('spine',V(0,p.get('belly_y',.165),0)),'chest':('spine',V(0,.33,-.02)),
       'pecL':('chest',V(-p.get('pecx',.082),p.get('pecy',.402)+.03,.03)),'pecR':('chest',V(p.get('pecx',.082),p.get('pecy',.402)+.03,.03)),
       'neck':('chest',V(0,neck-.04,-.02)),'head':('neck',V(0,head,-.0))}
    for i,n in enumerate('LR'):
        s=-1 if i==0 else 1
        J['uarm'+n]=('chest',S*V(s,1,1)); J['farm'+n]=('uarm'+n,E*V(s,1,1)); J['hand'+n]=('farm'+n,W*V(s,1,1))
    return J
