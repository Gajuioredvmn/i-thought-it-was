import sys; sys.path.insert(0,'.')
import numpy as np, bl, bpy, math, time, pickle
from bl import b
from rooms import box,cyl,torus,sph,imgplane,wood,tilemat,rockmat,pt,_obj,CAM,roll
S='/tmp/s_'
FRONT=[]
class front:
    def __enter__(s): s.n=set(bpy.data.objects)
    def __exit__(s,*a): FRONT.extend([o for o in bpy.data.objects if o not in s.n and o.type=='MESH'])
def tube(c,r,h,m,th=.004,verts=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=b(c),end_fill_type='NOTHING'); o=bpy.context.object; md=o.modifiers.new('s','SOLIDIFY'); md.thickness=th; bpy.ops.object.shade_smooth(); bl.assign(o,m); return o
def lathe(c,prof,m,n=56):
    V=[];F=[]; k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n
        for (r,y) in prof: V.append((c[0]+math.sin(a)*r,c[1]+y,c[2]+math.cos(a)*r))
    for i in range(n):
        for j in range(k-1): A=i*k+j;B=((i+1)%n)*k+j; F+= [[A,B,B+1],[A,B+1,A+1]]
    o=bl.mesh('lathe',np.array(V,np.float32),np.array(F)); bl.assign(o,m); return o
def curve(pts,r,m):
    cu=bpy.data.curves.new('c','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for q,p in zip(sp.bezier_points,pts): q.co=b(p); q.handle_left_type=q.handle_right_type='AUTO'
    o=bpy.data.objects.new('c',cu); bpy.context.collection.objects.link(o); o.data.materials.append(m); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o2=bpy.data.objects.new('cm',me); bpy.context.collection.objects.link(o2); me.materials.clear(); me.materials.append(m); bpy.data.objects.remove(o); 
    for p in me.polygons: p.use_smooth=True
    return o2
rng=np.random.RandomState(7)
BOWL=(.018,.792,1.30)
CAMS=dict(noodle=((0,.96,1.63),(0,.42,0),66.))
# ---------------------------------------------------------------- 捷運
def lights_mrt():
    bl.world((.75,.86,.95),.28); bl.area((.15,1.62,.75),(0,.40,0),1.3,30,(1,.98,.95),sy=.28); bl.area((-.2,1.60,-.05),(0,.3,.1),1.3,11,(.92,.97,1.0),sy=.16); bl.area((-1.3,.8,1.0),(0,.5,0),.8,7,(.70,.86,1.0)); bl.area((1.25,.5,.35),(0,.5,0),.5,6,(1,.82,.60)); bl.area((0,1.5,1.9),(0,1.0,-.5),.9,7,(1,1,1))
def mrt():
    lights_mrt(); pn=bl.mat('pn',col=(.74,.76,.76),rough=.32,coat=.3); bu=bl.mat('bu',col=(.012,.105,.36),rough=.38,coat=.3); bd=bl.mat('bd',col=(.55,.58,.60),rough=.4); st=bl.mat('st',col=(.80,.81,.83),rough=.16,metal=1); gl=bl.mat('gl',col=(.006,.010,.016),rough=.04,coat=1.); rb=bl.mat('rb',col=(.012,.012,.013),rough=.55); fl=bl.mat('fl',col=(.22,.24,.26),rough=.35)
    box((0,.18,-.70),(1.7,.40,.03),pn,bev=.012); box((0,1.32,-.70),(1.7,.075,.03),pn,bev=.012)
    for x in(-1.42,1.42): box((x,.92,-.70),(.30,.36,.03),pn,bev=.012)
    box((0,.915,-.712),(1.13,.335,.004),gl,bev=0)
    for (c,h) in(((0,.585,-.678),(1.13,.012,.010)),((0,1.246,-.678),(1.13,.012,.010)),((-1.125,.915,-.678),(.012,.335,.010)),((1.125,.915,-.678),(.012,.335,.010))): box(c,h,rb,bev=.005)
    box((0,.70,-.674),(1.12,.005,.004),st,bev=.001)
    box((0,1.505,-.655),(1.7,.135,.02),bd,bev=.01,rot=(-14,0,0))
    for i,(x,n) in enumerate(((-.355,'ad1'),(.355,'ad2'),(1.06,'ad3'),(-1.06,'ad3'))): 
        o=imgplane((0,0,0),.64,.246,S+n+'.png',rough=.25,coat=.4); o.location=b((x,1.505,-.628)); o.rotation_euler=(math.radians(-14),0,0)
    imgplane((0,1.333,-.6680),1.55,.105,S+'route.png',rough=.3)
    box((0,1.72,.6),(1.7,.02,1.4),pn,bev=0); em=bl.mat('em',col=(1,1,1),emit=((1,.98,.95),5.5)); box((0,1.698,.02),(1.6,.005,.065),em,bev=0); box((0,1.700,-.36),(1.6,.012,.10),bd,bev=.005)
    o=cyl((0,1.325,-.20),.0145,3.4,st,axis='x')
    for x in(-1.25,-.575,.575,1.25): cyl((x,1.515,-.20),.010,.37,st); torus((x,1.325,-.20),.017,.006,st,axis='x')
    cyl((-.575,.35,-.20),.0150,1.95,st)
    for i in range(7): x=-1.29+i*.43; box((x,.235,-.612),(.2075,.245,.018),bu,bev=.016,rot=(9,0,0)); box((x,-.045,-.43),(.2075,.020,.19),bu,bev=.016,rot=(-3,0,0))
    box((0,-.30,-.42),(1.6,.21,.16),bd,bev=.01); box((0,-.62,.9),(1.7,.02,1.5),fl,bev=0)
    for s in(-1,1): box((s*1.62,.5,.6),(.02,1.3,1.3),pn,bev=0)
# ---------------------------------------------------------------- 麵攤
def lights_noodle():
    bl.world((.85,.80,.70),.30); bl.area((.55,1.60,1.10),(0,.40,0),.55,25,(1,.86,.66)); bl.area((-1.30,1.05,.75),(0,.5,0),.85,17,(.82,.93,1.0)); bl.area((.95,1.10,-.30),(0,.55,0),.35,9,(1,.72,.40)); bl.area((0,1.55,1.9),(0,1.0,-.5),.9,8,(1,.92,.80))
def noodle():
    lights_noodle(); tg=tilemat('tg',(.30,.56,.47),(.36,.40,.37),size=.098,var=.16,rough=.2); wl=bl.mat('wl',col=(.72,.66,.52),rough=.75,bump=[(18,.15,.01,5)]); st=bl.mat('st',col=(.66,.67,.68),rough=.30,metal=1,bump=[(60,.04,.002,3)]); al=bl.mat('al',col=(.72,.72,.70),rough=.34,metal=1); dk=wood('dk',(.10,.040,.018),(.34,.165,.075),'x',rough=.45,knots=False); rd=bl.mat('rd',col=(.62,.02,.015),rough=.32,coat=.4); wh=bl.mat('wh',col=(.82,.81,.76),rough=.3,coat=.4); gn=bl.mat('gn',col=(.015,.24,.12),rough=.3,coat=.4)
    box((0,.22,-.66),(1.7,.47,.03),tg,bev=0); box((0,1.25,-.665),(1.7,.57,.03),wl,bev=0); box((0,.70,-.640),(1.7,.013,.014),dk,bev=.003)
    for i in range(6): imgplane((-.475+i*.158,1.135,-.6300+.002*(i%2)),.112,.464,S+f'menu{i}.png',rough=.8)
    for i in range(3): imgplane((.60+i*.158,1.135,-.630),.112,.464,S+f'menu{(i*2+1)%6}.png',rough=.8); imgplane((-.65-i*.158,1.135,-.630),.112,.464,S+f'menu{(i*2)%6}.png',rough=.8)
    box((0,1.42,-.60),(1.7,.012,.10),dk,bev=.004)
    for i in range(16): x=-1.1+i*.147+rng.uniform(-.02,.02); h=rng.uniform(.07,.13); cyl((x,1.432+h/2,-.60),rng.uniform(.022,.034),h,[rd,gn,wh,bl.mat('bt',col=(.20,.07,.02),rough=.15,coat=.6)][i%4],bev=.006)
    # steel counter, glass cabinet of braised things
    box((0,.17,-.50),(1.7,.20,.12),st,bev=.008); gl=bl.mat('gls',col=(.95,.98,.98),rough=.02,trans=1.,ior=1.1); 
    for cx in(.395,-.95): 
        for (c,h) in(((cx,.545,-.50),(.205,.006,.10)),((cx,.385,-.50),(.205,.006,.10)),((cx,.70,-.50),(.21,.010,.105))): box(c,h,st,bev=.002)
        for sx in(-1,1): box((cx+sx*.205,.545,-.50),(.005,.16,.10),st,bev=.002)
        br=bl.mat('br',col=(.20,.062,.020),rough=.25,coat=.6,sss=.1,sssscale=.01); tf=bl.mat('tf',col=(.34,.145,.055),rough=.4); kp=bl.mat('kp',col=(.018,.045,.020),rough=.3,coat=.4)
        for i in range(9): sph((cx-.165+i*.041,.412+.012*(i%2),-.47+.03*(i%3)),.024,br,scale=(1,.86,.9),sub=3)
        for i in range(7): box((cx-.16+i*.053,.576,-.475+.02*(i%2)),(.022,.016,.030),tf,bev=.004,rot=(0,rng.uniform(-20,20),0))
        for i in range(6): torus((cx-.14+i*.056,.571,-.53),.017,.009,kp,axis='z')
    # the pot the eggs come from
    px,pz,py=-.245,-.492,.372; cyl((px,py+.010,pz),.092,.020,bl.mat('stv',col=(.03,.03,.032),rough=.4),bev=.004); tube((px,py+.088,pz),.118,.136,al,th=.004); torus((px,py+.156,pz),.119,.0050,al)
    for q in(-1,1): torus((px+q*.128,py+.120,pz),.019,.0042,al,axis='x')
    soup=bl.mat('soup',col=(.060,.016,.005),rough=.06,coat=1.,bump=[(9,.35,.02,2)]); cyl((px,py+.080,pz),.113,.112,soup,bev=0); eg=bl.mat('eg',col=(.30,.105,.032),rough=.16,coat=.7,sss=.1,sssscale=.01)
    for (ex,ez) in((-.062,.030),(.006,.052),(.066,.022),(-.030,-.040),(.044,-.046),(-.082,-.028)): sph((px+ex,py+.141,pz+ez),.025,eg,scale=(1.12,.92,1),sub=4)
    lad=cyl((px+.092,py+.235,pz-.02),.0042,.26,al,bev=0); lad.rotation_euler=(0,.42,0)
    # shaded bulb
    sh=bl.mat('sh',col=(.10,.26,.20),rough=.3,coat=.4); lathe((-.33,1.52,-.26),[(.012,.05),(.03,.045),(.10,-.03),(.102,-.034),(.028,.038),(.010,.045)],sh); sph((-.33,1.495,-.26),.030,bl.mat('bulb',col=(1,.8,.5),emit=((1,.70,.36),24)),sub=3); cyl((-.33,1.65,-.26),.0025,.18,bl.mat('bk',col=(.01,.01,.01)),bev=0); pt((-.33,1.44,-.26),2.4,(1,.72,.42),r=.05)
    imgplane((.458,1.115,-.6265),.135,.18,S+'cal.png',rough=.7); box((0,1.86,.6),(1.7,.02,1.4),wl,bev=0); box((0,-.62,.9),(1.7,.02,1.5),bl.mat('fl',col=(.20,.17,.15),rough=.5),bev=0)
    for s in(-1,1): box((s*1.62,.5,.6),(.02,1.3,1.3),wl,bev=0)
    with front():
        tb=wood('tb',(.20,.075,.030),(.52,.27,.12),'x',rough=.28,knots=False,coat=.5); box((0,.080,.68),(1.15,.016,.42),tb,bev=.006); box((0,.080,.262),(1.16,.018,.010),st,bev=.004)
        on=bl.mat('on',col=(.10,.34,.05),rough=.4)
        # two noodle bowls
        nd=bl.mat('nd',col=(.80,.60,.27),rough=.35,coat=.3,sss=.15,sssscale=.01); br2=bl.mat('br2',col=(.17,.055,.014),rough=.08,coat=1.)
        for (bx,bz,k,mine) in((-.345,.425,1.,0),(.345,.425,1.,0),(BOWL[0],BOWL[1],BOWL[2],1)):
            y0=.097; q=lambda v: y0+(v-.097)*k
            lathe((bx,y0,bz),[(r*k,y*k) for (r,y) in[(.030,0),(.034,.004),(.060,.022),(.080,.052),(.086,.070),(.083,.071),(.076,.052),(.056,.026),(.0,.018)]],wh,n=96); torus((bx,q(.166),bz),.0845*k,.0022,gn); torus((bx,q(.150),bz),.0800*k,.0014,rd); cyl((bx,q(.148),bz),.0775*k,.010,br2,bev=0)
            for i in range(46 if mine else 24):
                a=rng.uniform(0,6.28); r=rng.uniform(.018,.060 if mine else .052)*k; pts=[(bx+math.cos(a+t)*r*(1+.15*math.sin(3*t+i)),q(.155)+(.006 if mine else .012)*math.sin(t*2+i)+.006*rng.uniform(),bz+math.sin(a+t)*r) for t in np.linspace(0,rng.uniform(2.2,4.8),7)]; curve(pts,.0021*(1.15 if mine else 1),nd)
            for i in range(26 if mine else 14): a=rng.uniform(0,6.28); r=rng.uniform(0,.068 if mine else .06)*k; cyl((bx+math.cos(a)*r,q(.168)+(.0 if mine else .002),bz+math.sin(a)*r),.0036,.004,on,bev=0,verts=10)
        # his order : one bowl of noodles, three eggs, fetch them yourself
        o=imgplane((0,0,0),.118,.1534,S+'slip.png',rough=.85); o.location=b((-.205,.0985,.765)); o.rotation_euler=(-math.pi/2,0,0); o.rotation_mode='XYZ'; o.rotation_euler=(-math.pi/2,0,math.radians(10))
        # what the table shares
        soy=bl.mat('soy',col=(.030,.010,.004),rough=.08,coat=1.); lathe((.054,.097,.360),[(0,0),(.024,0),(.027,.006),(.027,.052),(.022,.066),(.012,.076),(.010,.090),(0,.090)],soy); cyl((.054,.193,.360),.0125,.018,rd,bev=.003); box((.054,.128,.3868),(.017,.015,.001),wh,bev=0)
        cyl((-.050,.125,.362),.029,.052,bl.mat('chi2',col=(.42,.03,.010),rough=.15,coat=1.),bev=.004); cyl((-.050,.157,.362),.031,.012,st,bev=.004)
        # canister, chilli, napkins
        tube((.47,.150,.76),.036,.11,st); 
        for i in range(12): a=rng.uniform(0,6.28); r=.022*math.sqrt(rng.uniform()); o=cyl((.47+math.cos(a)*r,.205,.76+math.sin(a)*r),.0028,.20,rd if i%3 else dk,bev=0,verts=10); o.rotation_euler=(rng.uniform(-.1,.1),rng.uniform(-.1,.1),0)
        cyl((-.47,.130,.78),.036,.070,bl.mat('chi',col=(.42,.03,.010),rough=.15,coat=1.),bev=.004); cyl((-.47,.172,.78),.037,.014,rd,bev=.004)
# ---------------------------------------------------------------- 水果攤
def lights_fruit():
    bl.world((.62,.80,1.0),.55); bl.area((.80,1.70,1.20),(0,.40,0),.38,34,(1,.90,.70)); bl.area((-1.30,1.0,1.0),(0,.5,0),.9,13,(.66,.86,1.0)); bl.area((-.75,1.35,-.35),(0,.55,0),.4,10,(1,.55,.30)); bl.area((0,1.5,1.9),(0,.9,-.5),.9,8,(1,.96,.86))
def fruit():
    lights_fruit(); wd=wood('wd',(.26,.125,.055),(.66,.42,.21),'x',rough=.7,var=.3); wy=wood('wy',(.26,.125,.055),(.62,.38,.19),'y',rough=.7,var=.3); red=bl.mat('red',col=(.66,.028,.02),rough=.75); wht=bl.mat('wht',col=(.78,.77,.72),rough=.75); blu=bl.mat('blu',col=(.03,.12,.42),rough=.75)
    box((0,.55,-.80),(1.8,1.3,.02),bl.mat('bkw',col=(.16,.19,.17),rough=.8),bev=0)
    org=bl.mat('org',col=(.86,.28,.014),rough=.35,sss=.15,sssscale=.01,bump=[(220,.35,.002,2)]); app=bl.mat('app',col=(.50,.018,.016),rough=.20,coat=.5); gua=bl.mat('gua',col=(.30,.50,.07),rough=.4,bump=[(60,.4,.004,3)]); pin=bl.mat('pin',col=(.62,.27,.025),rough=.5,bump=[(95,1.,.010,1)]); lf=bl.mat('lf',col=(.03,.17,.05),rough=.5); mg=bl.mat('mg',col=(.80,.36,.03),rough=.3,sss=.15,sssscale=.01)
    for ti,(y,z) in enumerate(((.34,-.50),(.66,-.60),(.98,-.68))):
        box((0,y-.055,z),(1.7,.010,.12),wd,bev=.003); box((0,y-.025,z+.118),(1.7,.040,.009),wd,bev=.004)
        for x in np.arange(-1.62,1.63,.54): box((x,y-.02,z),(.009,.050,.118),wy,bev=.003)
        for k in range(6):
            x0=-1.62+k*.54; kind=[(org,.041),(app,.040),(gua,.043),(mg,.043),(org,.041),(app,.040)][(k+ti*2)%6]
            for i in range(6):
                for j in range(3): 
                    if rng.uniform()<.05: continue
                    sph((x0+.055+i*.086+rng.uniform(-.006,.006),y-.010+.026*(2-j)+rng.uniform(-.004,.004),z-.075+j*.075),kind[1]*rng.uniform(.93,1.05),kind[0],scale=(1,.94,1),sub=3)
    for (x,y,z,n,w,h) in((.27,1.07,-.548,'pine',.20,.153),(-.29,.745,-.462,'price',.17,.147)): imgplane((x,y,z),w,h,S+n+'.png',rough=.9); cyl((x,y-h*.6,z-.004),.004,.10,wy,bev=0)
    for (x,z) in((-.02,-.62),(.09,-.60),(-.13,-.61)):
        sph((x,1.075,z),.052,pin,scale=(1,1.38,1),sub=3)
        for i in range(15): a=i*2.4; t=i/15; o=box((x+math.cos(a)*.016*(1-t*.5),1.155+.028*t+.02,z+math.sin(a)*.016*(1-t*.5)),(.006,.040,.0016),lf,bev=.001); o.rotation_euler=(.55*math.sin(a)*(1-t),.55*math.cos(a)*(1-t),0)
    # striped canvas awning + red lamp shades
    n=34; 
    for i in range(n): x=-1.7+3.4*(i+.5)/n; box((x,1.60,-.12),(1.7/n,.004,.68),[red,wht,blu,wht][i%4],bev=0,rot=(9,0,0)); box((x,1.455-.0,.555),(1.7/n,.055,.003),[red,wht,blu,wht][i%4],bev=0)
    rs=bl.mat('rs',col=(.80,.030,.018),rough=.25,trans=.35,sss=.3,sssscale=.03,coat=.5,emit=((1,.05,.02),.55)); 
    for (x,y,z) in((-.345,1.30,-.22),(.375,1.335,-.24),(1.05,1.31,-.2),(-1.05,1.33,-.2)):
        lathe((x,y,z),[(.010,.062),(.020,.060),(.040,.030),(.078,-.050),(.0795,-.052),(.038,.024),(.016,.052)],rs); sph((x,y-.018,z),.027,bl.mat('bulb',col=(1,.8,.5),emit=((1,.74,.40),30)),sub=3); cyl((x,y+.17,z),.0024,.22,bl.mat('bk',col=(.01,.01,.01)),bev=0); pt((x,y-.075,z),1.6,(1,.74,.45),r=.04)
    box((0,-.62,.9),(1.8,.02,1.5),bl.mat('fl',col=(.24,.23,.22),rough=.8),bev=0)
    with front():
        # stepped stand : oranges in front, a board with cloth for the melons
        box((0,.318,.135),(1.15,.012,.150),wd,bev=.004); gr=bl.mat('gr',col=(.05,.27,.10),rough=.9,sheen=.4); box((0,.332,.135),(1.14,.004,.148),gr,bev=.002)
        box((0,.285,.290),(1.15,.034,.010),wd,bev=.004)
        for x in(-.52,-.175,.175,.52): 
            for i in range(5):
                for j in range(4): 
                    k=[org,mg,app,org][int(round((x+.52)/.345))%4]; sph((x-.128+i*.064+rng.uniform(-.004,.004),.205-.036*j+rng.uniform(-.003,.003),.345+.058*j),.0335*rng.uniform(.94,1.04),k,scale=(1,.95,1),sub=3)
        for x in np.arange(-1.04,1.05,.3467): box((x,.13,.44),(.008,.075,.155),wy,bev=.003,rot=(-30,0,0))
        box((0,.055,.585),(1.15,.040,.009),wd,bev=.004); box((0,.10,.42),(1.15,.006,.20),wd,bev=.002,rot=(-32,0,0))
        for (x,y,z,n,w,h,r) in((-.345,.302,.312,'sweet',.205,.137,-5),(.335,.292,.314,'noknock',.255,.094,4)):
            o=imgplane((0,0,0),w,h,S+n+'.png',rough=.9); o.location=b((x,y,z)); o.rotation_euler=(math.radians(-8),0,math.radians(0)); o.rotation_euler[1]=math.radians(r)
# ---------------------------------------------------------------- 里長辦公室
def lights_office():
    bl.world((.55,.45,.42),.24); bl.area((.60,1.62,1.10),(0,.42,0),.50,24,(1,.88,.70)); bl.area((-1.30,1.05,.10),(0,.5,0),.60,24,(1,.42,.16)); bl.area((1.25,.8,.8),(0,.5,0),.7,6,(.55,.70,1.0)); bl.area((0,1.55,1.9),(0,1.05,-.6),.9,8,(1,.88,.72))
def office():
    lights_office(); pv=wood('pv',(.17,.070,.028),(.46,.235,.105),'y',rough=.38,knots=False,var=.10,coat=.25); dk=wood('dk',(.075,.026,.012),(.26,.105,.045),'x',rough=.32,knots=False,var=.08,coat=.5); dky=wood('dky',(.075,.026,.012),(.26,.105,.045),'y',rough=.32,knots=False,var=.08,coat=.5); gold=bl.mat('gold',col=(.86,.55,.16),rough=.22,metal=1); wh=bl.mat('wh',col=(.82,.80,.74),rough=.4)
    x=-1.7
    while x<1.7: box((x+.10,.75,-.70),(.0985,1.2,.012),pv,bev=.003); x+=.20
    # long cabinet the cat walks on
    box((0,.690,-.455),(1.6,.014,.225),dk,bev=.005); box((0,.29,-.47),(1.58,.385,.20),dky,bev=.004)
    for i in range(8): x=-1.40+i*.40; box((x,.33,-.262),(.190,.325,.008),dky,bev=.004); torus((x+.15,.40,-.247),.012,.0025,gold,axis='z')
    for (x,n,w) in((-.335,'pl1',.52),(.335,'pl2',.52)): imgplane((x,1.345,-.660),w,w*.4167,S+n+'.png',rough=.35,coat=.4); box((x,1.345,-.672),(w*.5+.018,w*.208+.018,.010),dk,bev=.004)
    for i,(x,y) in enumerate(((-.60,1.075),(.10,1.09),(-.16,1.09))):
        if i==0: continue
        imgplane((x,y,-.664),.135,.171,S+f'ph{i}.png',rough=.3,coat=.5); box((x,y,-.674),(.077,.095,.008),dk,bev=.003)
    imgplane((.43,1.045,-.672),.165,.22,S+'cal.png',rough=.7)
    cyl((-.45,1.075,-.665),.098,.026,dk,axis='z',bev=.005,verts=72); cyl((-.45,1.075,-.650),.086,.004,wh,axis='z',verts=72)
    for (a,L,w) in((150,.050,.0045),(0,.070,.0030)): t=math.radians(a); o=box((-.45+math.sin(t)*L*.45,1.075+math.cos(t)*L*.45,-.6455),(w,L*.55,.001),bl.mat('hd',col=(.02,.02,.02)),bev=0); o.rotation_euler=(0,t,0)
    # trophies, vase, at the far ends of the cabinet
    for (x,s) in((-.72,1.),(.70,1.1),(.86,.85),(-.90,.9)): lathe((x,.704,-.52),[(.045*s,0),(.045*s,.022*s),(.014*s,.030*s),(.011*s,.075*s),(.030*s,.095*s),(.050*s,.150*s),(.054*s,.195*s),(.050*s,.195*s),(.0,.11*s)],gold); [torus((x+q*.060*s,.850*1+(.0),-.52),.022*s,.0045*s,gold,axis='z') for q in(-1,1)]
    # dusk window with blinds
    sk=bl.mat('sk',col=(1,.4,.15),emit=((1,.36,.10),3.2)); box((-1.15,1.10,-.690),(.36,.36,.006),sk,bev=0); 
    for i in range(15): box((-1.15,.76+i*.0485,-.655),(.37,.003,.018),wh,bev=0,rot=(-30,0,0))
    box((0,1.86,.6),(1.7,.02,1.4),bl.mat('cl',col=(.60,.56,.48),rough=.8),bev=0); box((0,-.62,.9),(1.7,.02,1.5),bl.mat('fl',col=(.16,.11,.08),rough=.4),bev=0)
    for s in(-1,1): box((s*1.62,.5,.6),(.02,1.3,1.3),pv,bev=0)
    with front():
        ft=bl.mat('felt',col=(.018,.13,.075),rough=.08,coat=1.); box((0,.140,.66),(1.05,.020,.42),dk,bev=.008); box((0,.1615,.66),(.98,.0022,.37),ft,bev=.001); box((0,-.10,.27),(1.03,.22,.012),dky,bev=.004)
        o=imgplane((0,0,0),.255,.083,S+'name.png',rough=.3,coat=.4); o.location=b((-.02,.210,.420)); o.rotation_euler=(math.radians(-16),0,0); o=box((-.02,.207,.407),(.133,.046,.007),dk,bev=.003,rot=(-16,0,0)); box((-.02,.169,.402),(.135,.008,.030),dk,bev=.003)
        # lidded tea cup
        lathe((-.335,.164,.50),[(.024,0),(.033,.006),(.036,.040),(.037,.072),(.034,.072),(.0,.066)],wh); lathe((-.335,.236,.50),[(.039,0),(.030,.010),(.010,.016),(.010,.024),(.0,.030)],wh); torus((-.378,.200,.50),.017,.0045,wh,axis='z'); torus((-.335,.205,.50),.0368,.0014,bl.mat('bl',col=(.02,.08,.40),rough=.3))
        for i in range(16): box((.335+rng.uniform(-.006,.006),.166+i*.0032,.47+rng.uniform(-.006,.006)),(.082,.0014,.112),wh if i%5 else bl.mat('pf',col=(.70,.62,.36),rough=.7),bev=0,rot=(0,rng.uniform(-3,3),0))
        rd=bl.mat('rdx',col=(.55,.02,.015),rough=.3,coat=.5); box((.335,.232,.455),(.016,.018,.016),rd,bev=.003); box((.12,.172,.565),(.045,.008,.030),rd,bev=.004)
# ---------------------------------------------------------------- 休息室
def lights_lounge():
    bl.world((.30,.34,.55),.16); bl.area((.62,1.45,.95),(0,.45,0),.34,15,(1,.70,.42)); bl.area((-1.25,1.0,.95),(0,.5,0),.8,7,(.42,.60,1.0)); bl.area((0,1.6,1.9),(0,1.0,-.6),.9,5,(1,.74,.50)); bl.area((-.75,1.25,-.45),(0,.8,0),.3,5,(1,.55,.28))
def lounge():
    lights_lounge(); wl=bl.mat('wl',col=(.050,.085,.080),rough=.7,bump=[(26,.10,.006,4)]); sl=wood('sl',(.09,.036,.016),(.27,.125,.055),'y',rough=.4,knots=False,var=.1,coat=.3); lt=bl.mat('lt',col=(.115,.036,.018),rough=.36,coat=.35,bump=[(140,.25,.002,3),(14,.12,.008,3)]); tw=bl.mat('tw',col=(.76,.74,.69),rough=.95,sheen=.5,bump=[(320,.7,.003,2)]); br=bl.mat('br',col=(.75,.50,.20),rough=.25,metal=1); cr=bl.mat('cr',col=(.05,.042,.042),rough=.9,bump=[(120,.5,.006,3)])
    box((0,.6,-1.02),(2.2,1.6,.02),wl,bev=0); box((0,.12,-.985),(2.2,.42,.02),sl,bev=0)
    for i in range(44): box((-2.1+i*.098,.12,-.960),(.030,.42,.012),sl,bev=.004)
    box((0,.555,-.955),(2.2,.016,.030),sl,bev=.004)
    # recliners : one in the middle, neighbours to the sides
    def chair(x,z=0,ry=0):
        import mathutils; n=set(bpy.data.objects)
        box((0,.40,-.375),(.375,.52,.075),lt,bev=.060,rot=(-13,0,0)); box((0,.86,-.440),(.270,.150,.075),lt,bev=.055,rot=(-13,0,0)); box((0,-.13,.02),(.375,.095,.40),lt,bev=.050,rot=(-4,0,0))
        for s in(-1,1): box((s*.475,.020,-.02),(.085,.235,.42),lt,bev=.055); box((s*.475,.266,.02),(.078,.018,.34),sl,bev=.012)
        box((0,-.34,.46),(.37,.20,.055),lt,bev=.045,rot=(10,0,0)); box((0,.905,-.352),(.235,.175,.010),tw,bev=.008,rot=(-13,0,0)); box((0,1.055,-.42),(.235,.010,.085),tw,bev=.006,rot=(-13,0,0))
        for o in set(bpy.data.objects)-n: o.location.x+=x; o.location.y-=z
    for (x,z) in((0,-.06),(-1.18,-.16),(1.18,-.16)): chair(x,z)
    # little table with a lamp, a glass of barley tea
    for s,x in((1,.62),): 
        cyl((x+.03,.02,-.62),.13,.022,sl,bev=.006,verts=64); cyl((x+.03,-.30,-.62),.018,.62,br); cyl((x+.05,.05,-.64),.050,.035,br,bev=.006); cyl((x+.05,.20,-.64),.008,.30,br)
        lathe((x+.05,.33,-.64),[(.060,.20),(.128,.0),(.130,.0),(.062,.202)],bl.mat('ls',col=(.90,.72,.48),rough=.8,trans=.0,emit=((1,.62,.28),1.7))); pt((x+.05,.40,-.64),5.5,(1,.62,.30),r=.05)
        cyl((x-.05,.075,-.55),.026,.085,bl.mat('tea',col=(.36,.15,.03),rough=.05,coat=1.),bev=.004)
    imgplane((-.60,1.27,-.985),.42,.17,S+'quiet.png',rough=.4); box((-.60,1.27,-.998),(.224,.098,.010),sl,bev=.005)
    cyl((.30,1.42,-.985),.105,.024,sl,axis='z',bev=.005,verts=72); cyl((.30,1.42,-.970),.092,.004,bl.mat('cw',col=(.78,.74,.64),rough=.4),axis='z',verts=72)
    for (a,L,w) in((345,.052,.0045),(204,.076,.0030)): t=math.radians(a); o=box((.30+math.sin(t)*L*.45,1.42+math.cos(t)*L*.45,-.9655),(w,L*.55,.001),bl.mat('hd',col=(.02,.02,.02)),bev=0); o.rotation_euler=(0,t,0)
    box((0,1.86,.6),(2.2,.02,1.7),bl.mat('cl',col=(.20,.17,.15),rough=.8),bev=0); box((0,-.62,.9),(2.2,.02,2.),cr,bev=0)
    for s in(-1,1): box((s*2.1,.5,.6),(.02,1.3,1.7),wl,bev=0)
    for o in bpy.data.objects:
        for md in o.modifiers:
            if md.type=='BEVEL' and md.width>=.040:
                md.segments=9
                for p in o.data.polygons: p.use_smooth=True
SC=dict(lounge=lounge,mrt=mrt,noodle=noodle,fruit=fruit,office=office)
def proxy(cam,sc,w,h,only=None,gx=121,gy=171,out=None):
    from mathutils import Vector
    if only is not None:
        for o in bpy.data.objects: 
            if o.type=='MESH' and o not in only: o.hide_viewport=True
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); asp=w/h; th=math.tan(math.radians(CAM[2]/2)); M=cam.matrix_world; P=np.zeros((gy,gx,3),np.float32); H=np.zeros((gy,gx),bool); Nn=np.zeros((gy,gx,3),np.float32); T=np.full((gy,gx),4.,np.float32); D=np.zeros((gy,gx,3))
    for j in range(gy):
        for i in range(gx):
            d=(M.to_3x3()@Vector(((i/(gx-1)*2-1)*th*asp,(1-2*j/(gy-1))*th,-1))).normalized(); D[j,i]=d; hit,loc,nr,_,_,_=sc.ray_cast(dg,M.translation,d); H[j,i]=hit
            if hit: T[j,i]=(loc-M.translation).length; Nn[j,i]=(nr.x,nr.z,-nr.y)
            else: Nn[j,i]=(0,0,1)
    keep=H.copy()
    if only is None:
        pad=np.pad(T,1,mode='edge'); T=np.min([pad[1+dy:1+dy+gy,1+dx:1+dx+gx] for dy in(-1,0,1) for dx in(-1,0,1)],0)
    if only is not None:
        for _ in range(3):
            pad=np.pad(T,1,mode='edge'); pk=np.pad(keep,1); best=np.full_like(T,1e9)
            for dy in(-1,0,1):
                for dx in(-1,0,1): t=np.where(pk[1+dy:1+dy+gy,1+dx:1+dx+gx],pad[1+dy:1+dy+gy,1+dx:1+dx+gx],1e9); best=np.minimum(best,t)
            new=(~keep)&(best<1e8); T[new]=best[new]; keep|=new
        for o in bpy.data.objects: o.hide_viewport=False
    org=np.array(M.translation); Q=org+D*T[...,None]; P=np.stack([Q[...,0],Q[...,2],-Q[...,1]],-1).astype(np.float32)
    I=np.arange(gx*gy).reshape(gy,gx); a,b2,c,d=I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]; ok=keep[:-1,:-1]&keep[:-1,1:]&keep[1:,1:]&keep[1:,:-1] if only is not None else np.ones((gy-1,gx-1),bool); a,b2,c,d=a[ok],b2[ok],c[ok],d[ok]; F=np.concatenate([np.stack([a,c,b2],1),np.stack([a,d,c],1)]); pickle.dump(dict(P=P.reshape(-1,3),N=Nn.reshape(-1,3),F=F,asp=asp,fov=CAM[2],cam=CAM),open(out,'wb'))
if __name__=='__main__':
    n=sys.argv[1]; CAM=CAMS.get(n,CAM); w,h,spp=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); mode=sys.argv[5]; t=time.time(); raw=mode!='prev'; sc=bl.reset(res=(w,h),spp=spp,view='Raw' if raw else 'AgX'); SC[n](); cam=bl.camera(CAM[0],CAM[1],fov=CAM[2]); print('scene',n,round(time.time()-t,1),len(bpy.data.objects),'front',len(FRONT),flush=True)
    if mode=='prev': bl.render(f'/home/claude/game/prev/r_{n}.png')
    else:
        sc.render.image_settings.color_depth='16'
        if FRONT:
            for o in FRONT: o.visible_camera=False
        cam.data.dof.use_dof=True; cam.data.dof.focus_distance=1.38; cam.data.dof.aperture_fstop=2.4
        hid=[]
        for o in FRONT: o.hide_viewport=True
        proxy(cam,sc,w,h,out=f'/tmp/room_{n}.pkl'); 
        for o in FRONT: o.hide_viewport=False
        if mode=='proxy': proxy(cam,sc,w,h,only=set(FRONT),out=f'/tmp/room_{n}_f.pkl'); sys.exit()
        if mode!='front': bl.render(f'/tmp/room_{n}.exr')
        print('back',round(time.time()-t,1),flush=True)
        if FRONT:
            t=time.time(); proxy(cam,sc,w,h,only=set(FRONT),out=f'/tmp/room_{n}_f.pkl')
            for o in bpy.data.objects:
                if o.type=='MESH': o.visible_camera=(o in FRONT)
            sc.render.film_transparent=True; cam.data.dof.use_dof=False; sc.render.image_settings.color_mode='RGBA'; bl.render(f'/tmp/room_{n}_f.exr'); print('front',round(time.time()-t,1),flush=True)
