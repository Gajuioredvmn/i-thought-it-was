import numpy as np, pickle, time, sys
from sdf import Model, rot
from anatomy import V, lerp
from chars import groove, on_surface, zray
from props import out
D=.016
MC=[(-.0225,.004,.098+D),(-.0030,.007,.095+D),(.0155,.004,.100+D),(.0315,-.003,.110+D)]; W0=[(-.015,.004,.190),(-.004,.006,.190),(.009,.004,.191),(.019,.000,.193)]
RR=[.0117,.0116,.0110,.0096]
def hand(kind):
    """grandpa's right arm again, same hand, other gestures. contact point at the origin"""
    m=Model(); m.cone((.004,-.012,.80),(.004,-.004,.48),.046,.044,k=0); m.cone((.004,-.004,.48),(-.002,.002,.215),.043,.0235,k=.05); m.ell((.014,-.010,.42),(.036,.034,.11),k=.05); m.ell((-.018,-.004,.44),(.030,.030,.10),k=.05)
    m.sup((-.002,.002,.205),(.030,.0205,.040),2.4,k=.035); m.ell((.024,.010,.222),(.010,.011,.013),k=.016)
    for i in range(4): m.cone(W0[i],MC[i],.0152,.0138,k=.020)
    m.ell((.004,-.010,.145+D*.6),(.032,.016,.044),k=.02)
    for c in MC: m.ell((c[0],c[1]+.0040,c[2]),(.0115,.0108,.0120),k=.010)
    for i in range(4): m.poly([(MC[i][0],MC[i][1]+.0125,MC[i][2]+.010),(MC[i][0]*.8+.001,MC[i][1]+.0140,MC[i][2]+.036),(W0[i][0]*.9,W0[i][1]+.0145,W0[i][2]-.006)],[.0030,.0028,.0022],k=.010)
    nails=[]; F={}
    def fing(i,pts,r=None):
        r=r or RR[i]; m.poly(pts,[r*1.10,r*1.0,r*.95,r*.88],k=.0035,k0=.012); m.ell(pts[1],(r*1.08,)*3,k=.004); m.ell(pts[2],(r*1.02,)*3,k=.003); F[i]=pts
    def nail(p,q,r,up=(0,1,0)):
        # p=tip centre, q=previous joint
        p=V(*p);q=V(*q); d=p-q; d/=np.linalg.norm(d); u=V(*up); u-=d*np.dot(u,d); u/=np.linalg.norm(u); nails.append((p+d*.0020+u*r*.62,d,u,r))
    curl=[((-.0030,.007,.095),(-.0010,-.004,.0560),(0.0002,-.0300,.0640),(.0008,-.0330,.0880)),((.0155,.004,.100),(.0180,-.008,.0640),(.0175,-.0330,.0740),(.0162,-.0350,.0970)),((.0315,-.003,.110),(.0345,-.015,.0800),(.0325,-.0370,.0880),(.0298,-.0380,.1080))]; curl=[[(q[0],q[1],q[2]+D) for q in c] for c in curl]
    if kind=='knock':
        fing(0,[MC[0],(-.0218,-.0010,.0700),(-.0200,-.0280,.0760),(-.0185,-.0335,.0990)]); 
        fing(1,[MC[1],(-.0010,.0035,.0640),(.0002,-.0245,.0690),(.0008,-.0320,.0920)]); fing(2,curl[1]); fing(3,curl[2])
        th=[(-.0210,-.006,.180),(-.0410,-.0140,.1330+D),(-.0370,-.0290,.1010+D),(-.0150,-.0425,.0860+D)]; tip=(-.0010,.0045,.0640-.0125)
    elif kind=='pet':
        sp=[(-.0068,0),(-.0012,0),(.0040,0),(.0085,0)]; Ls=[(.042,.028,.021),(.046,.031,.022),(.042,.029,.021),(.034,.022,.019)]
        for i in range(4):
            p0=V(*MC[i]); a=[4,17,30]; p=p0; P=[p0]; dx=sp[i][0]
            for j in range(3): t=np.radians(a[j]); p=p+V(dx*(Ls[i][j]/.09),-np.sin(t)*Ls[i][j],-np.cos(t)*Ls[i][j]); P.append(p)
            fing(i,P); nail(P[3],P[2],RR[i]*.88)
        th=[(-.0210,-.006,.180),(-.0440,-.0110,.1420+D),(-.0600,-.0150,.1130+D),(-.0665,-.0210,.0930+D)]; nail(th[3],th[2],.0098,(-.75,.60,.1)); q=F[1][3]; tip=(q[0],q[1]-.0098,q[2]+.012)
    elif kind=='chop':
        fing(0,[MC[0],(-.0265,.0075,.0760),(-.0255,-.0080,.0520),(-.0200,-.0225,.0400)]); nail(F[0][3],F[0][2],RR[0]*.88,(-.2,.8,-.4))
        fing(1,[MC[1],(-.0075,.0060,.0690),(-.0060,-.0120,.0460),(-.0035,-.0265,.0350)]); nail(F[1][3],F[1][2],RR[1]*.88,(0,.8,-.4))
        fing(2,[MC[2],(.0130,-.0010,.0690),(.0120,-.0225,.0560),(.0080,-.0350,.0660)]); fing(3,curl[2])
        th=[(-.0210,-.006,.180),(-.0450,-.0150,.1330+D),(-.0410,-.0300,.0980+D),(-.0260,-.0345,.0700+D)]; nail(th[3],th[2],.0100,(-.8,-.2,-.3))
        # the sticks run from the web of the thumb out past the finger tips and converge
        tip=(-.0150,-.0520,-.0900)
    m.poly(th,[.0158,.0130,.0118,.0104],k=.006,k0=.022); m.ell(th[1],(.0137,)*3,k=.006); m.ell(th[2],(.0126,)*3,k=.004)
    for i,P in F.items():
        for j,wd in((1,.0080),(2,.0072)):
            c=V(*P[j]); a=V(*P[j-1])-c; b=c-V(*P[j+1]); t=a/np.linalg.norm(a)+b/np.linalg.norm(b); t/=np.linalg.norm(t); u=V(0,1,0); u=u-t*np.dot(u,t); u/=np.linalg.norm(u)+1e-9; s=np.cross(u,t); r=RR[i]*1.05
            for k in(-1,0,1): z=c+t*k*.0032; groove(m,[z-s*wd+u*r*.62,z-s*wd*.5+u*r*1.0,z+s*wd*.5+u*r*1.0,z+s*wd+u*r*.62],.0006,.0030,'root')
    for z in(.196,.2035): groove(m,[(-.026,.012,z),(-.008,.0225,z-.002),(.010,.0225,z+.001),(.026,.012,z)],.0011,.003,'root')
    for pts in ([(-.012,.0185,.190),(-.010,.0205,.160),(-.0145,.0200,.135),(-.0125,.0190,.112)],[(.006,.0205,.192),(.004,.0215,.165),(.0075,.0205,.140),(.0070,.0190,.118)],[(-.010,.0205,.160),(.004,.0215,.150)],[(.010,.030,.40),(.004,.0275,.33),(.008,.0245,.27),(.004,.0220,.225)],[(-.014,.031,.43),(-.012,.027,.35),(-.004,.0265,.30)]):
        P=on_surface(m,pts); m.poly([p+(0,-.0004,0) for p in P],[.0019]*len(P),k=.0060)
    N=Model()
    for (p,d,u,r) in nails:
        s=np.cross(u,d); R=np.stack([s,u,d],1); 
        from sdf import Prim
        N._add(5,R,p,[r*.72,.0030,r*1.0,3.0],'u',0,'root'); m._add(5,R,p+u*.0004,[r*.82,.0030,r*1.10,3.0],'s',.0022,'root')
    ST=[]
    if kind=='chop':
        T=V(*tip)
        for (a,off) in((V(-.0205,.0060,.1900),V(-.0022,.0010,0)),(V(-.0120,-.0220,.1750),V(.0022,-.0012,0))):
            q=Model(); q.cone(T+off,lerp(T+off,a,1.10),.0021,.0040,k=0); ST.append(q)
    tip=V(*tip); sh=Model(); sh.append(m,1.,(0,0,0),-tip); n2=Model(); n2.append(N,1.,(0,0,0),-tip); S2=[]
    for q in ST: r=Model(); r.append(q,1.,(0,0,0),-tip); S2.append(r)
    kn=[V(*P[1])-tip for P in F.values()]+[V(*P[2])-tip for P in F.values()]+[V(*c)-tip for c in MC]
    return sh,n2,S2,tip,kn,len(nails)
# ------------------------------------------------------------------ the cat : black, standing in bind pose, facing +x
CB={'root':(None,(0,0,0)),'hip':('root',(-.085,.150,0)),'spine':('hip',(-.010,.158,0)),'chest':('spine',(.050,.155,0)),'neck':('chest',(.100,.175,0)),'head':('neck',(.128,.212,0)),
 't0':('hip',(-.140,.168,0)),'t1':('t0',(-.180,.190,0)),'t2':('t1',(-.206,.226,0)),'t3':('t2',(-.214,.268,0)),
 'fl0':('chest',(.082,.125,-.030)),'fl1':('fl0',(.080,.068,-.030)),'fr0':('chest',(.082,.125,.030)),'fr1':('fr0',(.080,.068,.030)),
 'bl0':('hip',(-.098,.140,-.034)),'bl1':('bl0',(-.080,.080,-.036)),'bl2':('bl1',(-.112,.042,-.036)),'br0':('hip',(-.098,.140,.034)),'br1':('br0',(-.080,.080,.036)),'br2':('br1',(-.112,.042,.036))}
def cat():
    m=Model()
    m.ell((-.095,.150,0),(.062,.058,.052),k=.03,bone='hip'); m.ell((-.020,.146,0),(.075,.056,.051),k=.05,bone='spine'); m.ell((.055,.145,0),(.056,.057,.046),k=.04,bone='chest'); m.ell((-.010,.118,0),(.085,.034,.040),k=.04,bone='spine')
    m.cone((.070,.160,0),(.122,.205,0),.043,.034,k=.03,bone='neck')
    H=V(.142,.222,0)
    m.ell(H,(.0400,.0370,.0430),k=.018,bone='head'); m.ell(H+(.012,-.012,0),(.032,.022,.036),k=.014,bone='head')
    for s in(-1,1): m.ell(H+(.036,-.0125,s*.0095),(.0120,.0098,.0120),k=.006,bone='head')
    m.ell(H+(.034,-.0230,0),(.0095,.0070,.0105),k=.006,bone='head'); m.ell(H+(.0440,-.0035,0),(.0050,.0036,.0056),k=.0050,bone='head'); m.cone(H+(.030,.012,0),H+(.043,-.002,0),.0105,.0068,k=.010,bone='head')
    for s in(-1,1):
        m.cone(H+(-.004,.022,s*.0235),H+(-.0060,.0570,s*.0350),.0185,.0030,sx=1.,sz=.55,k=.007,bone='head'); m.cone(H+(.0060,.0270,s*.0255),H+(.0010,.0500,s*.0335),.0110,.0012,sz=.6,op='s',k=.003,bone='head')
        m.ell(H+(.0345,.0075,s*.0185),(.0095,.0085,.0088),op='s',k=.006,bone='head')
    for s,n in((-1,'l'),(1,'r')):
        m.poly([(.076,.140,s*.027),(.080,.070,s*.030)],[.028,.0165],k=.022,bone='f'+n+'0'); m.poly([(.080,.070,s*.030),(.080,.016,s*.030)],[.0160,.0122],k=.010,bone='f'+n+'1'); m.ell((.088,.0115,s*.030),(.0185,.0115,.0140),k=.008,bone='f'+n+'1')
        m.ell((-.092,.118,s*.030),(.042,.046,.024),rot3=(0,0,-22),k=.020,bone='b'+n+'0'); m.poly([(-.080,.082,s*.036),(-.112,.044,s*.036)],[.0205,.0125],k=.014,bone='b'+n+'1'); m.poly([(-.112,.044,s*.036),(-.102,.014,s*.036)],[.0122,.0112],k=.008,bone='b'+n+'2'); m.ell((-.092,.0110,s*.036),(.0200,.0110,.0135),k=.008,bone='b'+n+'2')
    T=[(-.138,.166,0),(-.180,.190,0),(-.206,.226,0),(-.214,.268,0),(-.206,.305,0)]
    for i in range(4): m.cone(T[i],T[i+1],[.0170,.0150,.0140,.0132][i],[.0150,.0140,.0132,.0115][i],k=.008 if i else .02,bone=f't{i}')
    return m,H
def catpaint(v,n,H):
    """a black cat : nearly black coat, a little brown where the sun has been at it, small white bib, pink inside the ears"""
    bk=np.array([.0200,.0165,.0170]); br=np.array([.040,.026,.019]); wh=np.array([.62,.58,.52]); x,y,z=v.T; h=v-H; hd=(np.linalg.norm(h,axis=1)<.064)
    t=.5+.5*np.sin(x*60+np.sin(y*40)*1.3+z*25); t=np.clip(t*.55*(y>.09)+.35*np.clip((n[:,1]),0,1),0,1)[:,None]; o=bk*(1-t)+br*t
    r=np.sqrt(((x-.098)/.030)**2+((y-.150)/.030)**2+(z/.021)**2); bb=np.clip((1-r)/.18,0,1)*np.clip((n[:,0]-.05)/.3,0,1)*(~hd); o=o*(1-bb[:,None])+wh*bb[:,None]
    ns=np.linalg.norm((h-np.array([.0465,-.0030,0]))/np.array([.007,.0042,.0064]),axis=1)<1; o[ns]=(.16,.070,.062); ea=(np.abs(h[:,2])>.018)&(h[:,1]>.026)&(n[:,0]>.45)&(np.abs(np.abs(h[:,2])-.0290)<.0095)&(h[:,1]<.050); o[ea]=o[ea]*.35+np.array([.42,.20,.17])*.65
    return o.astype(np.float32)
if __name__=='__main__':
    import json
    what=sys.argv[1:] or ['knock','pet','chop','cat','wig']; old=(.50,.225,.130); red=(.66,.190,.115)
    for k in what:
        t=time.time()
        if k in('knock','pet','chop'):
            m,N,S2,tip,kn,nn=hand(k); rng=np.random.RandomState(4); spots=[]
            for i in range(34): z=rng.uniform(.10,.62)-tip[2]; x=rng.uniform(-.026,.030)-tip[0]; r=rng.uniform(.0030,.0062); spots.append(((x,.022-tip[1],z),(r,.03,r*rng.uniform(.9,1.5)),(.235,.098,.052),.80))
            P=[('arm',m,'skin',.0019,46000,old,(-.095-tip[0],-.080-tip[1],-.030-tip[2] if k!='chop' else .020-tip[2]),(.085-tip[0],.065-tip[1],.80-tip[2]),[(tuple(c),(.012,.012,.012),red,.45) for c in kn]+spots)]
            if nn: P.append(('nail',N,'nail',.0007,2200*nn,(.74,.42,.33),(-.095-tip[0],-.070-tip[1],-.012-tip[2]),(.060-tip[0],.050-tip[1],.150-tip[2]),[]))
            for i,q in enumerate(S2): P.append((f'stick{i}',q,'plastic',.0011,2600,(.44,.018,.012),(-.05,-.03,-.012),(.05,.09,.33),[]))
            out('arm_'+k,P)
        elif k=='cat':
            m,H=cat(); v,f,n=m.mesh((-.25,-.005,-.085),(.21,.335,.085),.0024,30000); pickle.dump(dict(name='cat',parts=[dict(name='body',mat='cloth',v=v,f=f,n=n,col=catpaint(v,n,H))]),open('/tmp/m_cat.pkl','wb')); print('cat',len(v),len(f))
        elif k=='wig':
            from chars2 import chief
            c=chief(); m=c.wig; v,f,n=m.mesh((-.20,.0,-.24),(.20,.24,.20),.0022,34000); r=np.clip((v[:,1]*5-.1)*.35+.65*(.5+.5*np.sin(v[:,2]*170+np.sin(v[:,0]*40)*2)),0,1)[:,None]; o=np.array([.017,.0125,.0105])*(1-r)+np.array([.036,.024,.018])*r; out_=dict(name='wig',mat='hair',v=v,f=f,n=n,col=o.astype(np.float32)); pickle.dump(dict(name='wig',parts=[out_]),open('/tmp/m_wig.pkl','wb')); print('wig',len(v),len(f))
        print(k,round(time.time()-t,1),flush=True)
