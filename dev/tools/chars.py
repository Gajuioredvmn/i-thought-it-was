import numpy as np
from sdf import Model, rot
from anatomy import *
# ---------- helpers -------------------------------------------------------
def ear(m,x,y,z,r,s,k=.016,tilt=12,yaw=-28,lobe=0):
    m.ell((x,y,z),r,rot3=(0,s*yaw,s*-tilt),k=k)
    m.ell((x+s*r[0]*.55,y+.004,z+.010),(r[0]*.75,r[1]*.62,r[2]*.60),rot3=(0,s*yaw,s*-tilt),op='s',k=.008)
    m.ell((x+s*r[0]*.05,y-.006,z+.014),(r[0]*.55,r[1]*.30,r[2]*.25),k=.006)
    if lobe: m.ell((x-s*.002,y-r[1]*.92,z+.006),(lobe*.7,lobe*1.25,lobe*.8),k=.014)
def nose(m,y,z,bridge,w,tip,hole=.007,wing=.0165,k=.018,wy=-.006,top=None,bz=-.034):
    m.cone((0,y+bridge,z+bz),(0,y+.010,z+.002),w*.46,w*.74,k=k)
    m.ell((0,y,z+.004),tip,k=k)
    for s in(-1,1):
        m.ell((s*tip[0]*.86,y+wy,z-.012),(wing,wing*.88,wing*1.05),k=.007)
        m.ell((s*tip[0]*.50,y-tip[1]*.96,z+.002),(hole*1.05,hole*.9,hole*1.4),op='s',k=.004)
def groove(m,pts,r=.0025,k=.010,bone='head'):
    n=len(pts); rs=[r*(.55 if i in(0,n-1) else 1) for i in range(n)]; m.poly(pts,rs,op='s',k=k,bone=bone)
def on_surface(m,P,n_iter=6):
    P=np.array(P,np.float32)
    for _ in range(n_iter): d=m.eval(P); P=P-m.normals(P)*d[:,None]
    return P
def zray(m,xy,z0=.25,steps=60):
    """march from front along -z to the surface"""
    xy=np.asarray(xy,np.float32); P=np.concatenate([xy,np.full((len(xy),1),z0,np.float32)],1)
    for _ in range(steps):
        d=m.eval(P); P[:,2]-=np.clip(d,-.02,.05)*.8
    return P
def scalp_points(m,n,cond,seed=1,R=.25):
    i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; D=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1)
    P=(D*R).astype(np.float32)
    for _ in range(40):
        d=m.eval(P); P-=D*np.clip(d,-.03,.03)[:,None]*.9
    N=m.normals(P); ok=cond(P); return P[ok],N[ok]
def lap(W=1.,knee=.36,spread=.150,thigh=.082,kr=.062,cut=.335,top=.088,seed=0):
    t=Model(); lx=.078*W; kx=spread*(.6+.4*W)
    t.ell((0,.012,-.02),(.178*W,.108,.142),k=.05,bone='hip')
    for s in(-1,1): t.cone((s*lx,.0,.0),(s*kx,.012,knee),thigh*(.6+.4*W),kr*1.12,k=.13,bone='hip')
    t.box((0,-.045,.17),(kx*.82,.030,.165),r=.03,k=.08,bone='hip')
    # folds
    rng=np.random.RandomState(seed)
    for i in range(9):
        x=(i-4)*.034*W+rng.uniform(-.008,.008); z1=.12+rng.uniform(0,.08)
        t.poly([(x*.55,.10,.10),(x*.85,.060,z1+.06),(x*1.12,.030,.36)],[.0025,.0034,.004] if i%2 else [.003,.0045,.006],op='s' if i%2 else 'u',k=.026,bone='hip')
    t.plane((0,top,.0),rot3=(-9,0,0),op='i',k=.012,bone='hip')         # waist line
    t.plane((0,0,cut),rot3=(90,0,0),op='i',k=.010,bone='hip')
    t.plane((0,-.092,0),rot3=(180,0,0),op='i',k=.02,bone='hip')
    # rolled waist hem
    legs=Model()
    for s in(-1,1):
        legs.cone((s*lerp(lx,kx,.55),-.012,knee*.55),(s*kx,.002,knee),kr*.90,kr*.97,k=.02,bone='hip')
        legs.ell((s*kx,.012,knee+.012),(kr*.95,kr*.95,kr*.8),k=.03,bone='hip')
        legs.cone((s*kx,-.01,knee+.004),(s*(kx+.006),-.22,knee+.018),kr*.92,kr*.86,k=.04,bone='hip')
        legs.cone((s*(kx+.006),-.22,knee+.018),(s*(kx+.01),-.46,knee+.01),kr*.86,.036,k=.04,bone='hip')
    return t,legs
class Char:
    def __init__(c,name): c.name=name; c.parts=[]; c.face={}; c.p={}
    def part(c,name,model,mat,res,tris,col,paint=(),lo=None,hi=None): c.parts.append(dict(name=name,model=model,mat=mat,res=res,tris=tris,col=col,paint=list(paint),lo=lo,hi=hi)); return c
def body_with_head(p,head,H,S,neckr=(.066,.064),neck0=(0,.49,-.03),nk=.05,hand=True,extra=None,**hk):
    m=Model(); torso(m,p)
    if hand!=None:
        for s,n in((-1,'L'),(1,'R')): J=arm(m,p,s,n,hand=hand,**hk)
    if extra: extra(m)
    m.cone(neck0,(H[0],H[1]-.10*S,H[2]-.018),neckr[0],neckr[1],k=.05,bone='neck')
    m.append(head,S,(0,0,0),H,bone='head',k0=nk)
    return m,J
def hp(H,S,c): return tuple(np.asarray(H)+np.asarray(c)*S)
def flush(H,S,cheek=(.056,-.062,.085),nose_=(0,-.055,.150),ears=(.106,-.03,0),col=(.74,.20,.13),a=.55):
    L=[]
    for s in(-1,1):
        L+= [(hp(H,S,(s*cheek[0],cheek[1],cheek[2])),(.034*S,.028*S,.05*S),col,a),(hp(H,S,(s*ears[0],ears[1],ears[2])),(.030*S,.055*S,.045*S),col,a*.9)]
    L.append((hp(H,S,nose_),(.032*S,.028*S,.032*S),col,a*1.1)); return L
def dots(p,col=(.40,.115,.085),r=.0165,y=-.010,z=.12):
    return [((s*p['pecx']*1.06,p['pecy']+y,z),(r,r*.92,.09),col,1.6) for s in(-1,1)]
def knuckles(J,col=(.72,.22,.15),a=.35):
    S,E,W=J; L=[]
    for s in(-1,1):
        f=V(s,1,1); d=(W-E)/np.linalg.norm(W-E); L+= [(tuple((W+d*.075)*f),(.05,.05,.05),col,a),(tuple(E*f),(.045,.045,.045),col,a*.8)]
    return L
SKIN=dict(light=(.66,.335,.205),pale=(.72,.40,.275),tan=(.36,.130,.055),olive=(.50,.235,.120),old=(.60,.315,.200),mid=(.58,.27,.150))
# ---------- 1. 課長 (salaryman, comb-over) --------------------------------
def kacho():
    c=Char('kacho'); S=1.22; H=V(0,.800,.022)
    p=dict(w=1.03,sh=.192,shy=.478,belly=(.176,.150,.148),belly_z=.040,belly_y=.150,rib=(.158,.180,.110),pec=(.080,.050,.034),pecx=.082,pecz=.074,pecy=.392,arm=.045,fore=.036,hand=1.16,elx=.10,wrx=.105,hfat=1.05)
    h=Model()
    h.ell((0,.010,-.004),(.104,.120,.118),k=.05); h.ell((0,-.085,.020),(.084,.088,.086),k=.07)
    h.ell((0,-.150,.034),(.052,.028,.050),k=.045); h.ell((0,-.132,.080),(.030,.022,.026),k=.03)
    for s in(-1,1): h.ell((s*.052,-.078,.066),(.038,.048,.036),k=.05)
    h.ell((0,-.092,.086),(.048,.032,.030),k=.035)
    h.cone((-.06,.020,.094),(.06,.020,.094),.017,.017,k=.03)
    for s in(-1,1): h.ell((s*.044,-.014,.128),(.036,.029,.030),op='s',k=.022)
    nose(h,-.056,.146,.066,.030,(.029,.028,.031),wing=.0165)
    h.ell((0,-.066,.150),(.021,.020,.022),k=.02)
    for s in(-1,1):
        ear(h,s*.103,-.030,-.004,(.020,.046,.032),s)
        groove(h,[(s*.032,-.052,.128),(s*.050,-.084,.116),(s*.053,-.112,.100)],.0030,.012)
        for j,(dy,rr) in enumerate(((0,.0030),(-.011,.0022))): groove(h,[(s*.022,-.038+dy,.112),(s*.044,-.047+dy,.112),(s*.066,-.038+dy,.098)],rr,.009)
    for y in(.058,.074,.090): groove(h,[(-.052,y-.004,.100),(0,y+.002,.112),(.052,y-.004,.100)],.0018,.008)
    m,J=body_with_head(p,h,H,S,neckr=(.060,.056))
    m.ell((0,.128,.196),(.010,.007,.018),op='s',k=.012,bone='belly')
    groove(m,[(-.13,.262,.105),(-.05,.246,.150),(.05,.246,.150),(.13,.262,.105)],.0042,.03,'belly')
    for s in(-1,1): m.cone((s*.02,.532,.032),(s*.15,.520,.010),.012,.010,k=.028,bone='chest')
    # hair: temples + comb-over strands
    q=Model(); q.ell((0,.004,-.012),(.1115,.116,.120),k=.0); 
    q.ell((0,.075,.02),(.092,.115,.150),op='s',k=.012); q.ell((0,-.125,.03),(.2,.085,.2),op='s',k=.012); q.ell((0,.0,.120),(.092,.12,.10),op='s',k=.010)
    for s in(-1,1): q.ell((s*.118,-.036,.004),(.030,.052,.036),op='s',k=.008)
    q.ell((0,-.02,-.10),(.085,.07,.045),k=.03)
    dome=h
    for i,z in enumerate(np.linspace(.078,-.052,9)):
        pts=[]; 
        for a in np.linspace(-68,64,9):
            t=np.radians(a); P=np.array([[np.sin(t)*.13,.010+np.cos(t)*.145,z+.010*np.sin(t*2+i)]],np.float32); pts.append(on_surface(dome,P)[0]+np.array([0,.0022,0]))
        rs=[.0036*(1-.45*abs(k_-4)/4*(.5+.5*((i*7)%3)/2)) for k_ in range(9)]; q.poly(pts,rs,k=.003)
    hair=Model(); hair.append(q,S,(0,0,0),H,bone='head')
    t,l=lap(1.0,seed=1)
    base=SKIN['light']
    c.p=p; c.H=H; c.S=S; c.J=J; c.headmodel=h
    c.part('skin',m,'skin',.0030,74000,base,flush(H,S,a=.55)+dots(p,z=.115)+knuckles(J)+[(hp(H,S,(0,-.10,.09)),(.075*S,.052*S,.07*S),(.40,.27,.215),.42)],(-.46,-.13,-.24),(.46,1.00,.34))
    c.part('hair',hair,'hair',.0022,17000,(.016,.013,.012),(),(-.18,.62,-.20),(.18,1.02,.20))
    c.part('towel',t,'cloth',.0045,11000,(.72,.72,.70),[('band',.30,.012,(.10,.20,.48)),('band',.272,.004,(.10,.20,.48))],(-.34,-.12,-.18),(.34,.14,.36)); c.part('legs',l,'skin',.005,6000,base,[],(-.30,-.52,.02),(.30,.12,.50))
    c.face=dict(eye=(.044,-.014,.106),er=.0205,pr=.42,iris=(.05,.028,.018),lid=.42,tilt=-9,lidcol=(.60,.27,.17),brow=[(.018,.034),(.045,.036),(.072,.024)],browr=(.0034,.0040,.0022),browcol=(.02,.016,.014),mouth=(0,-.104,.036,.024),lip=(.55,.17,.13))
    return c
# ---------- 2. 健身教練 -----------------------------------------------------
def coach():
    c=Char('coach'); S=1.10; H=V(0,.822,.026)
    p=dict(w=.98,sh=.275,shy=.520,belly=(.148,.150,.118),belly_z=.012,belly_y=.160,rib=(.205,.200,.130),dep=1.25,pec=(.122,.086,.066),pecx=.106,pecz=.088,pecy=.428,pecr=10,peck=.022,trap=.075,arm=.070,fore=.056,bi=.022,hand=1.22,elx=.115,ely=.235,wrx=.150,wry=.420,hfat=1.12)
    h=Model()
    h.sup((0,.012,-.004),(.096,.098,.106),3,k=.05); h.sup((0,-.086,.016),(.100,.070,.086),3.2,k=.05)
    for s in(-1,1): h.ell((s*.017,-.146,.080),(.024,.022,.024),k=.014)
    h.ell((0,-.140,.060),(.055,.028,.04),k=.04)
    for s in(-1,1): h.ell((s*.066,-.044,.060),(.030,.024,.030),k=.03)
    h.ell((0,-.094,.080),(.052,.034,.028),k=.03)
    h.cone((-.062,.016,.092),(.062,.016,.092),.022,.022,k=.024)
    for s in(-1,1): h.ell((s*.042,-.014,.124),(.031,.024,.030),op='s',k=.018)
    nose(h,-.046,.124,.052,.024,(.021,.018,.021),wing=.013,hole=.006)
    for s in(-1,1): 
        ear(h,s*.102,-.030,-.002,(.016,.036,.026),s)
        groove(h,[(s*.030,-.050,.112),(s*.058,-.078,.100),(s*.066,-.108,.080)],.0026,.012)
    def ex(m):
        # abs
        for r,y in enumerate((.285,.225,.165)):
            for s in(-1,1): m.ell((s*.036,y,.112-.006*r),(.034,.028,.022),k=.014,bone='belly' if r else 'spine')
        for s in(-1,1):
            m.ell((s*.165,.36,-.03),(.055,.13,.075),rot3=(0,0,s*-14),k=.05,bone='chest')  # lats
            for r in range(3): m.ell((s*(.132-.008*r),.292-.040*r,.070),(.030,.014,.022),rot3=(0,0,s*28),k=.016,bone='chest')
        m.cone((0,.50,.120),(0,.33,.118),.006,.006,op='s',k=.022,bone='chest')
    m,J=body_with_head(p,h,H,S,neckr=(.098,.082),neck0=(0,.50,-.03),extra=ex)
    m.ell((0,.128,.130),(.009,.008,.016),op='s',k=.010,bone='belly')
    for s in(-1,1): m.cone((s*.02,.560,.050),(s*.20,.560,.012),.012,.012,k=.026,bone='chest')
    q=Model(); q.sup((0,.012,-.008),(.1015,.100,.110),3,k=0); q.ell((0,-.062,.055),(.092,.105,.12),op='s',k=.010); q.ell((0,-.13,0),(.2,.10,.2),op='s',k=.010)
    q.box((0,.112,-.004),(.086,.030,.088),r=.016,rot3=(-4,0,0),k=.018)
    rng=np.random.RandomState(3)
    for i in range(10):
        for j in range(10):
            x=(i-4.5)*.0178+rng.uniform(-.004,.004); z=(j-4.5)*.0180+rng.uniform(-.004,.004)
            q.cone((x*.98,.125,z*.98-.004),(x*1.05+rng.uniform(-.003,.003),.152+rng.uniform(-.004,.005)-z*.07,z*1.05-.004),.0100,.0055,k=.004)
    hair=Model(); hair.append(q,S,(0,0,0),H,bone='head')
    t,l=lap(1.0,seed=2,thigh=.094); base=SKIN['tan']
    c.p=p;c.H=H;c.S=S;c.J=J;c.headmodel=h
    c.part('skin',m,'skin',.0032,84000,base,flush(H,S,cheek=(.060,-.055,.080),nose_=(0,-.046,.126),col=(.42,.11,.05),a=.45)+dots(p,(.17,.045,.030),z=.165,y=-.030)+knuckles(J,(.42,.13,.07)),(-.60,-.13,-.24),(.60,1.00,.36))
    c.part('hair',hair,'hair',.0026,17000,(.60,.36,.085),(),(-.16,.62,-.18),(.16,1.06,.18))
    c.part('towel',t,'cloth',.0045,11000,(.055,.055,.065),[('band',.30,.010,(.75,.12,.08))],(-.36,-.12,-.18),(.36,.14,.36)); c.part('legs',l,'skin',.005,6000,base,[],(-.30,-.52,.02),(.30,.12,.50))
    c.face=dict(eye=(.042,-.013,.104),er=.0178,pr=.46,iris=(.10,.17,.22),lid=.20,tilt=3,lidcol=(.34,.12,.05),brow=[(.014,.028),(.044,.036),(.074,.026)],browr=(.0095,.0105,.0055),browcol=(.09,.045,.015),mouth=(0,-.096,.044,.026),lip=(.36,.11,.07))
    return c
# ---------- 3. 雙胞胎阿伯 ----------------------------------------------------
def twin_head():
    h=Model()
    h.ell((0,.028,-.008),(.098,.124,.112),k=.05); h.ell((0,-.082,.018),(.072,.080,.078),k=.06)
    for s in(-1,1): h.ell((s*.062,-.040,.060),(.028,.021,.030),k=.03)
    for s in(-1,1): h.ell((s*.086,-.092,.058),(.030,.042,.040),op='s',k=.045)
    h.ell((0,-.146,.076),(.030,.024,.030),k=.03); h.ell((0,-.094,.078),(.040,.026,.026),k=.03)
    h.cone((-.056,.022,.092),(.056,.022,.092),.016,.016,k=.028)
    for s in(-1,1): h.ell((s*.042,-.012,.124),(.036,.031,.032),op='s',k=.022)
    nose(h,-.064,.146,.070,.025,(.025,.024,.027),wing=.015); h.ell((0,-.022,.120),(.014,.016,.016),k=.014)
    for s in(-1,1):
        ear(h,s*.100,-.022,-.006,(.022,.052,.034),s,lobe=.018,tilt=16)
        groove(h,[(s*.030,-.062,.124),(s*.044,-.092,.108),(s*.044,-.122,.092)],.0034,.012)
        for a in(-14,4,20): groove(h,[(s*.072,-.012+a*.0004,.084),(s*.092,-.012+a*.0011,.058)],.0018,.006)
        for j in range(2): groove(h,[(s*.020,-.036-.010*j,.110),(s*.042,-.046-.010*j,.110),(s*.064,-.036-.010*j,.094)],.0026,.008)
    for i,y in enumerate((.054,.070,.087,.103)): groove(h,[(-.055,y-.006,.094),(-.02,y+.002,.108-.004*i),(.02,y-.002,.108-.004*i),(.055,y+.004,.094)],.0024,.008)
    return h
def twin(which):
    c=Char('twin'+which); S=1.18; H=V(0,.775,.024)
    p=dict(w=.84,sh=.165,shy=.468,belly=(.122,.130,.098),belly_z=.012,belly_y=.150,rib=(.140,.180,.100),pec=(.066,.040,.022),pecx=.070,pecz=.070,pecy=.372,pecr=16,arm=.034,fore=.029,hand=1.12,elx=.095,wrx=.10,hfat=.92,trap=.034)
    h=twin_head()
    def ex(m):
        for s in(-1,1):
            for r in range(5): m.poly([(s*.022,.352-.030*r,.088),(s*.075,.342-.032*r,.074),(s*.118,.350-.034*r,.030)],[.0066,.0074,.006],k=.016,bone='chest')
        m.ell((0,.40,.104),(.010,.09,.012),op='s',k=.03,bone='chest')
    m,J=body_with_head(p,h,H,S,neckr=(.046,.044),neck0=(0,.48,-.03),extra=ex)
    for s in(-1,1): 
        m.cone((s*.018,.512,.050),(s*.145,.505,.012),.0095,.0095,k=.014,bone='chest'); m.cone((s*.030,.60,.030),(s*.012,.51,.058),.010,.008,k=.014,bone='neck')
    m.ell((0,.118,.110),(.008,.006,.014),op='s',k=.010,bone='belly')
    q=Model(); rng=np.random.RandomState(5 if which=='A' else 9)
    # wispy side hair
    pts,nr=scalp_points(h,900,lambda P:(P[:,1]<.045)&(P[:,1]>-.045)&(P[:,2]<.015)&((np.abs(P[:,0])>.075)|(P[:,2]<-.06)))
    first=True
    for P,N in zip(pts,nr):
        d=N*.012+np.array([0,-.013,-.010])+rng.normal(0,.003,3); q.poly([P-N*.004,P+d*.6,P+d*1.25],[.0070,.0062,.0025],k=.003)
    if which=='A': pass
    else:
        for i in range(46):
            a=rng.uniform(-1,1); x=a*.056; y=-.120-.026*(1-a*a)+rng.uniform(-.008,.014); P=zray(h,[(x,y)])[0]; L=.10*(1-.55*a*a)+rng.uniform(-.01,.012)
            q.poly([P+(0,.002,-.004),P+(x*.10,-.020,.012),P+(-x*.10,-.55*L,.016),P+(-x*.45,-L,.004)],[.0078,.0085,.0070,.0020],k=.004)
        for s in(-1,1):
            for i in range(7):
                x=.004+i*.0052; P=zray(h,[(s*x,-.083-.0006*i)])[0]; q.poly([P+(0,0,-.002),P+(s*.012,-.006,.008),P+(s*.026,-.024-.002*i,.004)],[.0050,.0056,.0018],k=.0035)
    hair=Model(); hair.append(q,S,(0,0,0),H,bone='head')
    t,l=lap(.80,seed=4,thigh=.070,kr=.052,spread=.135); base=SKIN['old'] if which=='A' else (.56,.28,.17)
    spots=[]
    for i in range(16): spots.append((hp(H,S,(rng.uniform(-.08,.08),rng.uniform(.05,.14),rng.uniform(.0,.09))),(rng.uniform(.005,.011),)*3,(.30,.15,.085),.55))
    for i in range(12): spots.append(((rng.uniform(-.13,.13),rng.uniform(.25,.52),.08),(rng.uniform(.004,.009),)*2+(.08,),(.34,.17,.10),.45))
    c.p=p;c.H=H;c.S=S;c.J=J;c.headmodel=h
    c.part('skin',m,'skin',.0029,74000,base,flush(H,S,cheek=(.058,-.050,.080),nose_=(0,-.064,.150),a=.5)+dots(p,(.42,.16,.12),z=.105,r=.0135,y=-.012)+knuckles(J)+spots,(-.42,-.13,-.22),(.42,.99,.34))
    c.part('hair',hair,'hairw',.0021,30000 if which=='B' else 26000,(.80,.79,.76),(),(-.20,.50,-.22),(.20,1.02,.26))
    c.part('towel',t,'cloth',.0045,10000,(.72,.72,.70) if which=='A' else (.62,.70,.74),[('band',.30,.012,(.05,.30,.26) if which=='A' else (.55,.10,.10))],(-.30,-.12,-.18),(.30,.14,.36)); c.part('legs',l,'skin',.005,5000,base,[],(-.30,-.52,.02),(.30,.12,.50))
    c.face=dict(eye=(.042,-.012,.103),er=.0195,pr=.40,iris=(.12,.10,.09),lid=.30,tilt=-6,lidcol=(.54,.26,.16),brow=[(.016,.030),(.044,.036),(.072,.026)],browr=(.0062,.0070,.0045) if which=='A' else (.0050,.0056,.0030),browlong=1 if which=='A' else 0,browcol=(.62,.61,.58),mouth=(0,-.110,.032,.024),lip=(.50,.19,.15),oldmouth=1)
    return c
# ---------- 4. 墨鏡大哥 ------------------------------------------------------
def boss():
    c=Char('boss'); S=1.20; H=V(0,.830,.030)
    p=dict(w=1.22,sh=.245,shy=.505,belly=(.215,.180,.182),belly_z=.045,belly_y=.165,rib=(.205,.200,.140),dep=1.2,pec=(.108,.072,.050),pecx=.104,pecz=.098,pecy=.415,pecr=12,peck=.035,trap=.066,arm=.062,fore=.052,bi=.008,hand=1.28,elx=.120,wrx=.125,hfat=1.18)
    h=Model()
    h.ell((0,.004,-.006),(.116,.110,.118),k=.05); h.sup((0,-.084,.018),(.110,.076,.094),2.5,k=.05)
    for s in(-1,1): h.ell((s*.078,-.112,.040),(.042,.040,.044),k=.045)
    h.ell((0,-.150,.040),(.080,.030,.060),k=.045); h.ell((0,-.138,.090),(.036,.022,.024),k=.03)
    for s in(-1,1): h.ell((s*.062,-.066,.074),(.036,.032,.032),k=.04)
    h.ell((0,-.092,.090),(.052,.030,.030),k=.03)
    h.cone((-.066,.022,.096),(.066,.022,.096),.022,.022,k=.026)
    for s in(-1,1): h.ell((s*.046,-.012,.132),(.034,.024,.030),op='s',k=.020)
    nose(h,-.050,.134,.055,.032,(.032,.022,.024),wing=.021,hole=.0085)
    for s in(-1,1):
        ear(h,s*.118,-.034,-.004,(.024,.042,.032),s); groove(h,[(s*.040,-.052,.120),(s*.064,-.086,.110),(s*.068,-.120,.086)],.0036,.014)
    for s in(-1,1): groove(h,[(s*.010,.046,.112),(s*.012,.018,.120)],.0030,.008)
    for y in(.060,.078): groove(h,[(-.055,y,.100),(0,y-.004,.112),(.055,y,.100)],.0022,.008)
    # scar
    groove(h,[(.074,.012,.098),(.086,-.040,.084),(.082,-.085,.082)],.0030,.004)
    for y in(-.012,-.036,-.060): groove(h,[(.072,y+.004,.098),(.096,y-.006,.070)],.0018,.003)
    m,J=body_with_head(p,h,H,S,neckr=(.092,.082),neck0=(0,.50,-.03))
    m.ell((0,.605,.02),(.095,.035,.075),k=.05,bone='neck')
    m.ell((0,.140,.226),(.012,.008,.020),op='s',k=.014,bone='belly')
    groove(m,[(-.16,.292,.120),(-.06,.268,.182),(.06,.268,.182),(.16,.292,.120)],.0050,.035,'belly')
    q=Model(); q.ell((0,.008,-.012),(.119,.114,.121),k=0); q.ell((0,-.030,.108),(.104,.092,.105),op='s',k=.012); q.ell((0,-.150,0),(.2,.105,.2),op='s',k=.012)
    for s in(-1,1): q.ell((s*.128,-.036,.006),(.034,.050,.040),op='s',k=.008)
    P_,N_=scalp_points(h,1050,lambda P:((P[:,1]>.056-.55*np.clip(P[:,2]-.03,-.2,.0))|((P[:,2]<-.015)&(P[:,1]>-.055)))&~((np.abs(P[:,0])>.10)&(P[:,1]<.02)&(P[:,2]>-.03)))
    rng=np.random.RandomState(2)
    for P,N in zip(P_,N_): q.ell(P+N*.0085,(.0112,)*3,k=.0025) if True else 0
    for s in(-1,1): q.poly([zray(h,[(s*.006,-.080)])[0]+(0,0,.002),zray(h,[(s*.030,-.083)])[0]+(0,0,.004),zray(h,[(s*.050,-.100)])[0]+(0,0,.002)],[.0078,.0080,.0030],k=.006)
    hair=Model(); hair.append(q,S,(0,0,0),H,bone='head')
    # gold chain
    g=Model(); 
    for i in range(54):
        a=np.radians(-128+256*i/53); P=np.array([[np.sin(a)*.17,.60-.105*(np.cos(a)*.5+.5)**1.4,.02+np.cos(a)*.17]],np.float32); P=on_surface(m,P)[0]; N=m.normals(P[None])[0]; g.ell(P+N*.0065,(.0088,.0088,.0088),k=.0,bone='chest')
    gl=Model(); fr=Model()
    for s in(-1,1):
        gl.sup((s*.0455,-.0150,.1385),(.0375,.0265,.0050),2.8,rot3=(4,s*13,s*-6),k=0)
        n=28; P=[]
        for i in range(n+1):
            a=2*np.pi*i/n; e=2/2.8; x=np.sign(np.cos(a))*abs(np.cos(a))**e*.0380; y=np.sign(np.sin(a))*abs(np.sin(a))**e*.0270; P.append(rot(4,s*13,s*-6)@V(x,y,.0008)+V(s*.0455,-.0150,.1385))
        fr.poly(P,[.0021]*(n+1),k=.001)
        fr.poly([(s*.081,-.004,.1290),(s*.108,-.006,.070),(s*.121,-.010,.004),(s*.120,-.020,-.018)],[.0030,.0027,.0024,.0022],k=.002)
    fr.poly([(-.012,-.008,.1470),(0,-.0045,.1500),(.012,-.008,.1470)],[.0022]*3,k=.001); fr.poly([(-.013,.004,.1465),(0,.006,.1490),(.013,.004,.1465)],[.0018]*3,k=.001)
    GL=Model(); GL.append(gl,S,(0,0,0),H,bone='head'); FR=Model(); FR.append(fr,S,(0,0,0),H,bone='head'); c.extra=dict(lens=(GL,.0016,3600),frame=(FR,.0011,9000))
    t,l=lap(1.18,seed=6,thigh=.092,kr=.068,spread=.180); base=SKIN['olive']
    c.p=p;c.H=H;c.S=S;c.J=J;c.headmodel=h
    c.part('skin',m,'skin',.0032,84000,base,flush(H,S,cheek=(.064,-.060,.090),nose_=(0,-.050,.138),ears=(.12,-.03,0),col=(.58,.16,.09),a=.45)+dots(p,(.28,.085,.055),z=.150,y=-.016)+knuckles(J,(.58,.18,.10))+[(hp(H,S,(.082,-.04,.086)),(.012*S,.05*S,.03*S),(.66,.30,.22),.6)],(-.58,-.13,-.26),(.58,1.03,.38))
    c.part('hair',hair,'hair',.0024,40000,(.017,.013,.012),(),(-.19,.62,-.20),(.19,1.05,.22))
    c.part('gold',g,'gold',.0021,9000,(.83,.50,.13),(),(-.20,.36,-.22),(.20,.72,.26))
    c.part('towel',t,'cloth',.0045,11000,(.20,.035,.055),[('band',.30,.012,(.70,.50,.18))],(-.40,-.13,-.20),(.40,.16,.36)); c.part('legs',l,'skin',.005,6000,base,[],(-.34,-.52,.02),(.34,.12,.52))
    c.face=dict(eye=(.046,-.012,.110),er=.0185,pr=.36,iris=(.04,.02,.012),lid=.34,tilt=5,lidcol=(.46,.19,.10),brow=[(.020,.040),(.048,.050),(.078,.040)],browr=(.0065,.0085,.0040),browcol=(.02,.016,.014),mouth=(0,-.108,.040,.022),lip=(.42,.14,.10),shades=1,pick=1,bubble=(0,-.058,.150))
    return c
# ---------- 5. 橫綱 ----------------------------------------------------------
def sumo():
    c=Char('sumo'); S=1.16; H=V(0,.905,.040)
    p=dict(w=1.85,sh=.330,shy=.560,belly=(.345,.250,.285),belly_z=.060,belly_y=.200,rib=(.300,.230,.190),dep=1.7,pec=(.165,.100,.085),pecx=.160,pecz=.130,pecy=.420,pecr=16,peck=.030,trap=.105,arm=.095,fore=.068,hand=1.36,elx=.130,ely=.235,wrx=.120,wry=.415,hfat=1.32)
    h=Model()
    h.ell((0,.0,-.006),(.120,.110,.118),k=.05); h.ell((0,-.092,.012),(.118,.078,.098),k=.06)
    for s in(-1,1): h.ell((s*.076,-.078,.050),(.062,.058,.054),k=.045)
    h.ell((0,-.150,.030),(.105,.040,.080),k=.030); h.ell((0,-.135,.092),(.034,.020,.024),k=.03)
    h.ell((0,-.096,.092),(.040,.026,.026),k=.03)
    h.cone((-.05,.014,.100),(.05,.014,.100),.016,.016,k=.03)
    for s in(-1,1): h.ell((s*.043,-.016,.132),(.028,.018,.028),op='s',k=.020)
    nose(h,-.046,.126,.042,.022,(.021,.017,.019),wing=.014,hole=.006)
    for s in(-1,1): ear(h,s*.120,-.036,-.004,(.018,.034,.026),s); groove(h,[(s*.028,-.050,.116),(s*.046,-.078,.120),(s*.044,-.106,.116)],.0030,.014)
    def ex(m):
        for s in(-1,1): m.ell((s*.235,.235,.045),(.115,.115,.145),k=.05,bone='belly')
        m.ell((0,.115,.12),(.29,.10,.20),k=.05,bone='belly')
    m,J=body_with_head(p,h,H,S,neckr=(.128,.108),neck0=(0,.54,-.03),extra=ex)
    m.ell((0,.690,.030),(.135,.045,.105),k=.03,bone='neck')
    m.ell((0,.185,.352),(.017,.012,.026),op='s',k=.020,bone='belly')
    groove(m,[(-.26,.330,.130),(-.12,.315,.240),(0,.330,.262),(.12,.315,.240),(.26,.330,.130)],.0055,.035,'belly')
    q=Model(); q.ell((0,.004,-.010),(.1235,.1155,.122),k=0); q.ell((0,-.048,.105),(.110,.098,.105),op='s',k=.014); q.ell((0,-.150,0),(.2,.108,.2),op='s',k=.012)
    for s in(-1,1): q.ell((s*.130,-.040,.004),(.030,.044,.034),op='s',k=.008)
    for i,a in enumerate(np.linspace(-70,70,15)):  # swept-back ridges
        t=np.radians(a); P=[]
        for u in np.linspace(.085,-.075,5): P.append(on_surface(h,[[np.sin(t)*(.125-.25*max(0,-u)),.02+np.cos(t)*.13,u]])[0]+(0,.004,0))
        q.poly(P,[.0050,.0078,.0084,.0080,.0060],k=.004)
    # chonmage top-knot
    q.poly([(0,.108,-.062),(0,.140,-.070),(0,.150,-.030),(0,.140,.022),(0,.128,.052)],[.026,.024,.0225,.021,.016],k=.012,sz=1.0,k0=.016)
    q.ell((0,.128,.058),(.036,.012,.022),k=.014)
    q.torus((0,.140,-.060),.0215,.0045,rot3=(60,0,0),k=.0)
    hair=Model(); hair.append(q,S,(0,0,0),H,bone='head')
    t,l=lap(1.72,seed=7,thigh=.115,kr=.086,spread=.260,top=.100,knee=.37); base=SKIN['pale']
    c.p=p;c.H=H;c.S=S;c.J=J;c.headmodel=h
    c.part('skin',m,'skin',.0040,86000,base,flush(H,S,cheek=(.074,-.070,.095),nose_=(0,-.046,.130),ears=(.122,-.035,0),a=.62)+dots(p,(.50,.165,.130),r=.020,z=.21,y=-.030)+knuckles(J)+[((0,.20,.33),(.14,.12,.10),(.78,.32,.22),.30)],(-.74,-.15,-.34),(.74,1.12,.44))
    c.part('hair',hair,'hair',.0024,22000,(.013,.011,.012),(),(-.18,.72,-.20),(.18,1.14,.20))
    c.part('towel',t,'cloth',.0055,12000,(.045,.050,.16),[('band',.31,.012,(.75,.60,.25))],(-.62,-.14,-.24),(.62,.20,.38)); c.part('legs',l,'skin',.006,6000,base,[],(-.46,-.52,.02),(.46,.14,.56))
    c.face=dict(eye=(.043,-.016,.112),er=.0145,pr=.50,iris=(.05,.028,.018),lid=.42,tilt=7,lidcol=(.66,.31,.20),brow=[(.022,.022),(.044,.028),(.066,.022)],browr=(.0056,.0066,.0034),browcol=(.02,.016,.014),mouth=(0,-.102,.026,.022),lip=(.60,.18,.14))
    return c
# ---------- 6. 熱波師 --------------------------------------------------------
def heat():
    c=Char('heat'); S=1.16; H=V(0,.830,.026)
    p=dict(w=.96,sh=.215,shy=.510,belly=(.142,.150,.110),belly_z=.005,belly_y=.165,rib=(.172,.190,.115),dep=1.05,pec=(.090,.062,.038),pecx=.086,pecz=.078,pecy=.418,pecr=8,trap=.050,arm=.050,fore=.041,bi=.010,hand=1.18,elx=.105,wrx=.120,hfat=1.02)
    h=Model()
    h.ell((0,.008,-.006),(.099,.110,.114),k=.05); h.ell((0,-.082,.018),(.074,.078,.080),k=.05); h.ell((0,-.146,.074),(.023,.024,.025),k=.035)
    for s in(-1,1): h.cone((s*.074,-.070,.0),(s*.026,-.146,.066),.016,.013,k=.03); h.ell((s*.064,-.040,.062),(.026,.018,.028),k=.024); h.ell((s*.080,-.088,.062),(.024,.034,.034),op='s',k=.04)
    h.ell((0,-.092,.080),(.040,.028,.024),k=.03)
    h.cone((-.056,.016,.094),(.056,.016,.094),.017,.017,k=.022)
    for s in(-1,1): h.ell((s*.042,-.014,.124),(.032,.024,.030),op='s',k=.018)
    nose(h,-.050,.136,.060,.021,(.0175,.0160,.021),wing=.0115,hole=.0055,k=.013)
    for s in(-1,1): ear(h,s*.099,-.030,-.004,(.017,.040,.028),s); groove(h,[(s*.026,-.056,.114),(s*.044,-.082,.104),(s*.046,-.108,.090)],.0024,.010)
    m,J=body_with_head(p,h,H,S,neckr=(.066,.060))
    for s in(-1,1): m.cone((s*.03,.63,.02),(s*.012,.545,.050),.012,.009,k=.02,bone='neck')
    # shirt : torso offset
    sh=Model(); torso(sh,dict(p,w=1.02)); 
    for q_ in sh.pr:
        if q_.type==0:
            for j in range(3): q_.p[j]+=.010
        elif q_.type==1: q_.p[1]+=.009; q_.p[2]+=.009
    Sg=V(p['sh']+.018,p['shy']-.012,-.012); Eg=V(p['sh']+p['elx'],p['shy']-.235,-.005)
    for s,n in((-1,'L'),(1,'R')): a=Sg*V(s,1,1); b=lerp(Sg,Eg,.52)*V(s,1,1); sh.cone(a,b,p['arm']*1.02+.012,p['arm']*.95+.016,k=.04,bone='uarm'+n)
    sh.ell((0,.03,.0),(.168,.10,.125),k=.05,bone='hip')
    for s,n in((-1,'L'),(1,'R')):
        d=(Eg-Sg)*V(s,1,1); d/=np.linalg.norm(d); P=lerp(Sg,Eg,.60)*V(s,1,1)+d*.075; ang=np.degrees(np.arctan2(d[0],-d[1])); sh.box(P,(.10,.075,.10),r=.004,rot3=(0,0,ang),op='s',k=.006,bone='uarm'+n)
    sh.ell((0,.625,.035),(.082,.082,.090),op='s',k=.012,bone='chest'); 
    rng=np.random.RandomState(8)
    for i in range(7): x=(i-3)*.045; sh.poly([(x*1.2,.24,.10),(x*1.0+rng.uniform(-.01,.01),.16,.125),(x*1.15,.06,.125)],[.003,.006,.007],op='u' if i%2 else 's',k=.030,bone='belly')
    q=Model(); q.ell((0,.012,-.012),(.103,.112,.117),k=0); q.ell((0,-.040,.100),(.090,.098,.105),op='s',k=.010); q.ell((0,-.150,0),(.2,.108,.2),op='s',k=.010)
    for s in(-1,1): q.ell((s*.110,-.034,.004),(.026,.046,.034),op='s',k=.008)
    P_,N_=scalp_points(h,150,lambda P:(P[:,1]>.066-.25*np.clip(-P[:,2],0,1))&(P[:,1]>.03))
    for P,N in zip(P_,N_):
        L=.040+.022*rng.uniform(); d=N*.75+np.array([P[0]*2.4,.65,-.10]); d/=np.linalg.norm(d); q.poly([P-N*.006,P+d*L*.55,P+d*L*1.1+np.array([0,-.004,.004])],[.0165,.0112,.0022],k=.005)
    # goatee + soul patch
    for i in range(14):
        a=(i-6.5)/6.5; Pz=zray(h,[(a*.018,-.140-.010*(1-a*a))])[0]; q.poly([Pz+(0,.002,-.003),Pz+(-a*.006,-.020,.007),Pz+(-a*.013,-.042+.012*a*a,.004)],[.0056,.0052,.0014],k=.003)
    hair=Model(); hair.append(q,S,(0,0,0),H,bone='head')
    hb=Model(); 
    pts=[]
    for i in range(37):
        a=2*np.pi*i/36; P=on_surface(h,[[np.sin(a)*.13,.050-.016*np.cos(a),np.cos(a)*.13]])[0]; N=np.array([np.sin(a),0,np.cos(a)]); pts.append(P+N*.009)
    for i in range(36):
        hb.cone(pts[i],pts[i+1],.0112,.0112,k=.004)
        d=np.array(pts[i+1])-pts[i]; hb.cone(np.array(pts[i])+(0,.010,0),np.array(pts[i+1])+(0,-.010,0),.0030,.0030,op='s',k=.006)
    kn=np.array(pts[7])+(.004,.0,.006); hb.ell(kn,(.016,.017,.016),k=.004); hb.poly([kn,kn+(.026,.022,.004),kn+(.050,.026,-.004)],[.0085,.0095,.0125],k=.004); hb.poly([kn,kn+(.024,-.020,.006),kn+(.040,-.044,.002)],[.0085,.0095,.0125],k=.004)
    band=Model(); band.append(hb,S,(0,0,0),H,bone='head')
    t=Model(); t.ell((0,.012,-.02),(.172,.110,.140),k=.05,bone='hip')
    for s in(-1,1):
        t.cone((s*.080,.0,.0),(s*.150,.018,.37),.086,.074,k=.07,bone='hip'); t.cone((s*.150,.012,.372),(s*.158,-.44,.385),.074,.060,k=.045,bone='hip')
        for j in range(3): t.poly([(s*(.150-.062),.035-.02*j,.300+.022*j),(s*.150,.092-.012*j,.315+.024*j),(s*(.150+.062),.035-.02*j,.300+.022*j)],[.0035,.005,.0035],op='s' if j%2 else 'u',k=.022,bone='hip')
        t.poly([(s*.020,.085,.110),(s*.070,.070,.160),(s*.125,.050,.150)],[.003,.004,.003],op='s',k=.02,bone='hip')
    t.plane((0,.100,.0),rot3=(-6,0,0),op='i',k=.012,bone='hip'); base=SKIN['mid']
    c.p=p;c.H=H;c.S=S;c.J=J;c.headmodel=h
    c.part('skin',m,'skin',.0030,70000,base,flush(H,S,cheek=(.058,-.050,.080),nose_=(0,-.050,.140),col=(.66,.18,.10),a=.35)+knuckles(J)+[((0,.33,.0),(.30,.17,.30),(.05,.05,.05),.0)],(-.50,-.13,-.24),(.50,1.02,.36))
    c.part('shirt',sh,'cloth',.0036,26000,(.030,.028,.034),(),(-.38,-.09,-.24),(.38,.76,.24))
    c.part('hair',hair,'hair',.0022,22000,(.020,.013,.011),(),(-.20,.56,-.22),(.20,1.12,.24))
    c.part('band',band,'cloth',.0022,14000,(.78,.77,.74),[('twist',.0,.0,(.62,.045,.04))],(-.18,.74,-.20),(.26,.98,.24))
    c.part('towel',t,'cloth',.0045,13000,(.075,.085,.135),[],(-.34,-.52,-.18),(.34,.14,.50))
    c.face=dict(eye=(.042,-.013,.104),er=.0170,pr=.44,iris=(.16,.075,.02),lid=.26,tilt=11,lidcol=(.40,.16,.09),brow=[(.014,.006),(.044,.020),(.076,.026)],browr=(.0052,.0074,.0030),browcol=(.02,.013,.011),mouth=(0,-.104,.034,.022),lip=(.46,.15,.11),liner=1)
    return c
ALL=dict(kacho=kacho,coach=coach,twinA=lambda:twin('A'),twinB=lambda:twin('B'),boss=boss,sumo=sumo,heat=heat)
