import sys; sys.path.insert(0,'.')
import numpy as np, bl, bpy, math, time
from bl import b
rng=np.random.RandomState(1)
def _obj(m): o=bpy.context.object; bl.assign(o,m); return o
def box(c,h,m,bev=.004,rot=(0,0,0),seg=2):
    """c,h in game coords (x,y,z)"""
    bpy.ops.mesh.primitive_cube_add(size=2,location=b(c)); o=bpy.context.object; o.scale=(h[0],h[2],h[1]); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler=(math.radians(rot[0]),math.radians(-rot[2]),math.radians(rot[1])) if rot!=(0,0,0) else (0,0,0)
    if bev: md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=seg; md.limit_method='NONE'
    bl.assign(o,m)
    for p in o.data.polygons: p.use_smooth=False
    return o
def cyl(c,r,h,m,axis='y',bev=.002,verts=48,r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=b(c))
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r2,radius2=r,depth=h,location=b(c))
    o=bpy.context.object
    if axis=='z': o.rotation_euler=(math.pi/2,0,0)
    if axis=='x': o.rotation_euler=(0,math.pi/2,0)
    if bev: md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=2; md.angle_limit=.7; md.limit_method='ANGLE'
    bpy.ops.object.shade_smooth(); 
    try: bpy.ops.object.shade_smooth_by_angle(angle=.7)
    except Exception: pass
    bl.assign(o,m); return o
def torus(c,R,r,m,axis='y'):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=64,minor_segments=16,location=b(c)); o=bpy.context.object
    if axis=='z': o.rotation_euler=(math.pi/2,0,0)
    if axis=='x': o.rotation_euler=(0,math.pi/2,0)
    bpy.ops.object.shade_smooth(); bl.assign(o,m); return o
def sph(c,r,m,scale=(1,1,1),sub=3,rough=0,seed=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=b(c)); o=bpy.context.object; o.scale=(scale[0],scale[2],scale[1])
    if rough:
        rr=np.random.RandomState(seed); f=rr.normal(0,1,(5,3)); ph=rr.uniform(0,6,5)
        for v in o.data.vertices: p=np.array(v.co)/r; k=1+rough*sum(math.sin(float(f[i]@p)*2.2+ph[i]) for i in range(5))/2.2; v.co*=k
    bpy.ops.object.shade_smooth(); bl.assign(o,m); return o
def imgplane(c,w,h,path,rough=.4,emit=0,spec=.4,normal='z',depth=0,coat=0):
    v=np.array([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]],np.float32)+np.array(c,np.float32); o=bl.mesh('img',v,np.array([[0,1,2],[0,2,3]]),smooth=False)
    uv=o.data.uv_layers.new(name='uv'); idx=[0,1,2,0,2,3]; U=[(0,0),(1,0),(1,1),(0,1)]
    for i,l in enumerate(o.data.loops): uv.data[i].uv=U[l.vertex_index]
    m=bpy.data.materials.new('img'); m.use_nodes=True; nt=m.node_tree; p=nt.nodes.get('Principled BSDF'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); nt.links.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough; bl.setin(p,['Specular IOR Level'],spec); bl.setin(p,['Coat Weight'],coat)
    if emit: nt.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit
    bl.assign(o,m); return o
def wood(name,dark,light,axis='x',scale=1.,rough=.45,bump=.25,knots=True,var=.25,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; p=N.get('Principled BSDF')
    tc=N.new('ShaderNodeTexCoord'); oi=N.new('ShaderNodeObjectInfo'); mp=N.new('ShaderNodeMapping'); 
    sc={'x':(1.1,15,15),'y':(15,15,1.1),'z':(15,1.1,15)}[axis]; mp.inputs['Scale'].default_value=tuple(s*scale for s in sc)
    cb=N.new('ShaderNodeVectorMath'); cb.operation='MULTIPLY_ADD'; L.new(oi.outputs['Random'],cb.inputs[0]); cb.inputs[1].default_value=(37.,91.,53.); L.new(tc.outputs['Object'],cb.inputs[2]); L.new(cb.outputs[0],mp.inputs['Vector'])
    n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.15; n1.inputs['Detail'].default_value=9; n1.inputs['Roughness'].default_value=.62; n1.inputs['Distortion'].default_value=1.1; L.new(mp.outputs[0],n1.inputs['Vector'])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=6.; n2.inputs['Detail'].default_value=4; L.new(mp.outputs[0],n2.inputs['Vector'])
    wv=N.new('ShaderNodeTexWave'); wv.wave_type='BANDS'; wv.bands_direction={'x':'Z','y':'X','z':'X'}[axis]; wv.inputs['Scale'].default_value=.55; wv.inputs['Distortion'].default_value=9.; wv.inputs['Detail'].default_value=3; wv.inputs['Detail Scale'].default_value=.7; L.new(mp.outputs[0],wv.inputs['Vector'])
    mx=N.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; L.new(wv.outputs[1],mx.inputs[0]); mx.inputs[1].default_value=.42; m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY'; L.new(n1.outputs[0],m2.inputs[0]); m2.inputs[1].default_value=.78; L.new(m2.outputs[0],mx.inputs[2])
    m3=N.new('ShaderNodeMath'); m3.operation='MULTIPLY_ADD'; L.new(n2.outputs[0],m3.inputs[0]); m3.inputs[1].default_value=.22; L.new(mx.outputs[0],m3.inputs[2])
    cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.36; e[0].color=(*dark,1); e[1].position=.86; e[1].color=(*light,1); L.new(m3.outputs[0],cr.inputs[0]); last=cr.outputs[0]
    if knots:
        vo=N.new('ShaderNodeTexVoronoi'); mk=N.new('ShaderNodeMapping'); s2={'x':(1.5,6,6),'y':(6,6,1.5),'z':(6,1.5,6)}[axis]; mk.inputs['Scale'].default_value=s2; L.new(cb.outputs[0],mk.inputs['Vector']); L.new(mk.outputs[0],vo.inputs['Vector']); vo.inputs['Scale'].default_value=1.; kr=N.new('ShaderNodeValToRGB'); ke=kr.color_ramp.elements; ke[0].position=.03; ke[0].color=(.12,.05,.03,1); ke[1].position=.13; ke[1].color=(1,1,1,1); L.new(vo.outputs['Distance'],kr.inputs[0]); mm=N.new('ShaderNodeMixRGB'); mm.blend_type='MULTIPLY'; mm.inputs[0].default_value=.8; L.new(last,mm.inputs[1]); L.new(kr.outputs[0],mm.inputs[2]); last=mm.outputs[0]
    hs=N.new('ShaderNodeHueSaturation'); mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=1-var; mr.inputs['To Max'].default_value=1+var*.7; L.new(oi.outputs['Random'],mr.inputs[0]); L.new(mr.outputs[0],hs.inputs['Value']); L.new(last,hs.inputs['Color']); L.new(hs.outputs[0],p.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.004; L.new(m3.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],p.inputs['Normal']); p.inputs['Roughness'].default_value=rough; bl.setin(p,['Coat Weight'],coat); bl.setin(p,['Coat Roughness'],.25); return m
def tilemat(name,col,grout,size=.10,gap=.045,rough=.16,var=.10,bump=.6,coord='XZ',offset=0.,col2=None,ratio=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; p=N.get('Principled BSDF'); g=N.new('ShaderNodeNewGeometry'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],sx.inputs[0]); cx=N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[coord[0]],cx.inputs[0]); L.new(sx.outputs[coord[1]],cx.inputs[1])
    br=N.new('ShaderNodeTexBrick'); br.offset=offset; br.inputs['Scale'].default_value=1/size; br.inputs['Brick Width'].default_value=1.; br.inputs['Row Height'].default_value=1./ratio; br.inputs['Mortar Size'].default_value=gap*.5; br.inputs['Mortar Smooth'].default_value=.35; br.inputs['Color1'].default_value=(*col,1); c2=col2 or tuple(x*(1-var) for x in col); br.inputs['Color2'].default_value=(*c2,1); br.inputs['Mortar'].default_value=(*grout,1); L.new(cx.outputs[0],br.inputs['Vector']); 
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=6; L.new(g.outputs['Position'],nz.inputs['Vector']); mx=N.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.38; L.new(br.outputs[0],mx.inputs[1]); L.new(nz.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],p.inputs['Base Color'])
    rr=N.new('ShaderNodeMapRange'); L.new(br.outputs['Fac'],rr.inputs[0]); rr.inputs['To Min'].default_value=rough; rr.inputs['To Max'].default_value=.75; L.new(rr.outputs[0],p.inputs['Roughness'])
    iv=N.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1.; L.new(br.outputs['Fac'],iv.inputs[1]); ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; n3=N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=9; L.new(g.outputs['Position'],n3.inputs['Vector']); L.new(n3.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.35; L.new(iv.outputs[0],ad.inputs[2]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.004; L.new(ad.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],p.inputs['Normal']); return m
def rockmat(name,dark,light,crack=None,scale=3.,rough=.7,strength=8.):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; p=N.get('Principled BSDF'); g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale*2.4; n.inputs['Detail'].default_value=10; n.inputs['Roughness'].default_value=.68; L.new(g.outputs['Position'],n.inputs['Vector']); cr=N.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.32; e[0].color=(*dark,1); e[1].position=.72; e[1].color=(*light,1); L.new(n.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough
    v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=scale; wn=N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=scale*1.4; wn.inputs['Detail'].default_value=6; L.new(g.outputs['Position'],wn.inputs['Vector']); va=N.new('ShaderNodeVectorMath'); va.operation='MULTIPLY_ADD'; L.new(wn.outputs[1],va.inputs[0]); va.inputs[1].default_value=(.35/scale*3,)*3; L.new(g.outputs['Position'],va.inputs[2]); L.new(va.outputs[0],v.inputs['Vector'])
    ma=N.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; mr=N.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.10; L.new(v.outputs['Distance'],mr.inputs[0]); L.new(mr.outputs[0],ma.inputs[0]); ma.inputs[1].default_value=.9; L.new(n.outputs[0],ma.inputs[2]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1.; bp.inputs['Distance'].default_value=.05; L.new(ma.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],p.inputs['Normal'])
    if crack:
        c2=N.new('ShaderNodeValToRGB'); e=c2.color_ramp.elements; e[0].position=0.; e[0].color=(*crack,1); e[1].position=.055; e[1].color=(0,0,0,1); el=c2.color_ramp.elements.new(.018); el.color=(crack[0]*.55,crack[1]*.25,crack[2]*.1,1); L.new(v.outputs['Distance'],c2.inputs[0]); md=N.new('ShaderNodeMath'); md.operation='MULTIPLY'; g2=N.new('ShaderNodeTexNoise'); g2.inputs['Scale'].default_value=1.1; L.new(g.outputs['Position'],g2.inputs['Vector']); r2=N.new('ShaderNodeMapRange'); r2.inputs['From Min'].default_value=.44; r2.inputs['From Max'].default_value=.62; L.new(g2.outputs[0],r2.inputs[0]); md.inputs[1].default_value=strength; L.new(r2.outputs[0],md.inputs[0]); L.new(c2.outputs[0],p.inputs['Emission Color']); L.new(md.outputs[0],p.inputs['Emission Strength'])
    return m
def pt(loc,power,col,r=.03):
    l=bpy.data.lights.new('p','POINT'); l.energy=power; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('p',l); bpy.context.collection.objects.link(o); o.location=b(loc); return o
# ----------------------------------------------------------------------
def bucket(c,r,h,wd,hoop,steps=16,water=None):
    for i in range(steps):
        a=2*math.pi*i/steps; w=math.tan(math.pi/steps)*r*1.0; o=box((c[0]+math.sin(a)*r,c[1]+h/2,c[2]+math.cos(a)*r),(w*.985,h/2,.0065),wd,bev=.002); o.rotation_euler=(0,0,a)
    for y in(.24,.76): torus((c[0],c[1]+h*y,c[2]),r+.0085,.0042,hoop)
    cyl((c[0],c[1]+h*.12,c[2]),r*.97,.008,wd); 
    if water: cyl((c[0],c[1]+h*.78,c[2]),r*.95,.002,water)
def room_wood(props=True,chars=False):
    bl.world((.30,.20,.13),.16)
    W=wood('wall',(.145,.048,.020),(.56,.265,.110),'x',var=.32); Bn=wood('bench',(.27,.105,.040),(.74,.43,.205),'x',rough=.5,var=.18); Dk=wood('dark',(.045,.016,.008),(.15,.058,.024),'y',rough=.5,knots=False); Sl=wood('slat',(.24,.09,.035),(.66,.36,.16),'x',knots=False,var=.15); Wy=wood('wally',(.15,.045,.016),(.50,.215,.080),'y')
    iron=bl.mat('iron',col=(.05,.05,.052),rough=.42,metal=.8); brass=bl.mat('brass',col=(.78,.50,.18),rough=.25,metal=1); 
    y=-.62; i=0
    while y<1.70: # back wall
        x=-1.5+rng.uniform(-.6,0)
        while x<1.5: L=rng.uniform(1.1,2.0); box((x+L/2,y+.0565,-.455),(L/2-.0012,.0555,.014),W,bev=.0045); x+=L
        y+=.115; i+=1
    box((0,.5,-.49),(1.7,1.4,.012),Dk,bev=0)
    for s in(-1,1):
        z=-.44
        while z<2.2: box((s*1.42,.5,z+.0565),(.014,1.3,.0555),Wy,bev=.0045); z+=.115
    # ceiling
    z=-.44
    while z<2.2: box((0,1.665,z+.0565),(1.5,.014,.0555),W,bev=.0045); z+=.115
    box((0,.60,-.436),(1.5,.0,.0),Dk,bev=0) if False else None
    # bench
    z=-.425
    for k in range(6): box((0,-.107,z+.0535),(1.45,.016,.0525),Bn,bev=.006); z+=.118
    box((0,-.150,.268),(1.45,.027,.016),Bn,bev=.005)
    for x in(-1.1,-.55,0,.55,1.1): box((x,-.35,.22),(.028,.23,.028),Dk,bev=.004)
    box((0,-.62,.8),(1.5,.02,1.4),Dk,bev=0)
    # back rest
    for yy in(.135,.205): box((0,yy,-.408),(1.45,.026,.013),Sl,bev=.005)
    for x in(-1.0,-.52,.52,1.0): box((x,.10,-.428),(.018,.16,.010),Dk,bev=.002)
    if not props: return lights_wood()
    # 12-minute clock
    cyl((-.265,1.215,-.420),.128,.034,brass,axis='z',bev=.006,verts=96); imgclock((-.265,1.215,-.4015),.118,'/tmp/clock.png')
    for (a,L,w,c) in((62,.070,.0050,(.02,.02,.02)),(-64,.098,.0036,(.02,.02,.02)),(152,.106,.0020,(.75,.03,.02))):
        t=math.radians(a); o=box((-.265+math.sin(t)*L*.42,1.215+math.cos(t)*L*.42,-.397+w*.2),(w,L*.58,.0010),bl.mat('hand',col=c,rough=.35),bev=0); o.rotation_euler=(0,t,0)
    cyl((-.265,1.215,-.396),.0075,.006,bl.mat('hub',col=(.75,.03,.02),rough=.3),axis='z')
    # louvred lamp
    lx,ly=.285,1.30; glow=bl.mat('glow',col=(1,.7,.4),emit=((1,.56,.24),7.5)); box((lx,ly,-.425),(.092,.122,.010),glow,bev=0)
    for k in range(9): box((lx,ly-.120+k*.030,-.385+.0*k),(.112,.0125,.0045),Sl,bev=.002,rot=(-38,0,0))
    for s in(-1,1): box((lx+s*.110,ly,-.400),(.009,.142,.034),Sl,bev=.003)
    for s in(-1,1): box((lx,ly+s*.142,-.400),(.119,.009,.036),Sl,bev=.003)
    # rule board on cords
    imgplane((-.352,.845,-.418),.128,.217,'/tmp/rules.png',rough=.5); box((-.352,.845,-.4285),(.066,.1105,.0095),Sl,bev=.003); 
    for s in(-1,1): cyl((-.352+s*.045,.978,-.428),.0018,.055,bl.mat('rope',col=(.55,.42,.25),rough=.9),bev=0)
    cyl((-.352,1.008,-.432),.006,.018,brass,axis='z')
    # bucket + ladle
    cu=wood('cup',(.40,.21,.09),(.82,.58,.31),'y',scale=1.5,knots=False,var=.16); wt=bl.mat('water',col=(.05,.08,.09),rough=.03,spec=.9); bucket((-.392,-.091,-.265),.078,.150,cu,brass,water=wt)
    o=cyl((-.335,.075,-.245),.0062,.30,cu); o.rotation_euler=(0,math.radians(52),math.radians(-14)); cyl((-.425,.012,-.262),.034,.052,cu)
    # rolled towels
    tw=bl.mat('tw',col=(.80,.78,.72),rough=.95,sheen=.5,bump=[(380,.6,.004,3)]); tb=bl.mat('tb',col=(.20,.36,.52),rough=.95,sheen=.5,bump=[(380,.6,.004,3)])
    for (x,yy,zz,m) in((.395,-.052,-.30,tw),(.395,-.052,-.225,tb),(.395,.012,-.262,tw)): roll((x,yy,zz),.037,.17,m)
    # stove (seen on wide screens, and as a glow)
    stove((-1.02,-.60,-.10),iron)
    lights_wood()
def roll(c,r,L,m):
    n=140; pts=[]; 
    V=[];F=[]
    for i in range(n+1):
        t=i/n; a=t*2*math.pi*3.6; rr=r*(.16+.84*t); 
        for z in(-L/2,L/2): V.append((c[0]+math.cos(a)*rr,c[1]+math.sin(a)*rr,c[2]+z) if False else (c[0]+z,c[1]+math.sin(a)*rr,c[2]+math.cos(a)*rr))
    for i in range(n): F+= [[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]]
    o=bl.mesh('roll',np.array(V,np.float32),np.array(F)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.0062; md.offset=0; bl.assign(o,m)
    o.rotation_euler=(0,0,0); return o
def imgclock(c,r,path):
    n=96; V=[c]+[(c[0]+math.sin(2*math.pi*i/n)*r,c[1]+math.cos(2*math.pi*i/n)*r,c[2]) for i in range(n)]; F=[[0,(i+1)%n+1,i+1] for i in range(n)]; o=bl.mesh('clk',np.array(V,np.float32),np.array(F),smooth=False); uv=o.data.uv_layers.new(name='uv')
    for i,l in enumerate(o.data.loops): v=V[l.vertex_index]; uv.data[i].uv=((v[0]-c[0])/r*.5+.5,(v[1]-c[1])/r*.5+.5)
    m=bpy.data.materials.new('clk'); m.use_nodes=True; nt=m.node_tree; p=nt.nodes.get('Principled BSDF'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); nt.links.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.25; bl.setin(p,['Coat Weight'],.6); bl.assign(o,m)
def stove(c,iron):
    x,y,z=c; box((x,y+.30,z),(.20,.24,.18),iron,bev=.01); hot=bl.mat('hot',col=(1,.2,.05),emit=((1,.16,.03),9)); rk=rockmat('rk',(.035,.032,.032),(.20,.18,.17),scale=16.)
    for k in range(5): box((x+.201,y+.18+k*.055,z),(.004,.012,.14),hot,bev=.002)
    r=np.random.RandomState(4)
    for i in range(70): sph((x+r.uniform(-.17,.17),y+.57+r.uniform(0,.10),z+r.uniform(-.15,.15)),r.uniform(.032,.052),rk,scale=(r.uniform(.8,1.2),r.uniform(.6,.9),r.uniform(.8,1.2)),sub=2,rough=.10,seed=i)
def lights_wood():
    bl.area((.62,1.60,1.10),(0,.42,0),.42,27,(1,.76,.50)); bl.area((-1.25,.95,1.25),(0,.5,0),.75,6.5,(.62,.82,1.0)); bl.area((-1.05,.02,.10),(0,.45,0),.38,15,(1,.33,.09)); bl.area((.285,1.30,-.36),(.05,.55,.10),.20,7.5,(1,.62,.30)); bl.area((.1,1.55,1.9),(0,.8,-.4),.8,7,(1,.80,.60))
# ----------------------------------------------------------------------
def room_tile(props=True):
    bl.world((.62,.78,.86),.30)
    t=tilemat('t',(.80,.83,.80),(.34,.37,.36),size=.074,var=.07); t2=tilemat('t2',(.06,.34,.36),(.34,.37,.36),size=.074,var=.25); tf=tilemat('tf',(.22,.40,.42),(.36,.38,.37),size=.040,var=.35,coord='XY',rough=.22); tt=tilemat('tt',(.80,.83,.80),(.34,.37,.36),size=.074,coord='XY'); ts=tilemat('ts',(.80,.83,.80),(.34,.37,.36),size=.074,coord='YZ')
    chrome=bl.mat('chrome',col=(.85,.86,.88),rough=.08,metal=1); wd=wood('beam',(.10,.040,.018),(.34,.165,.075),'x',rough=.4,knots=False); wdy=wood('beamy',(.10,.040,.018),(.34,.165,.075),'y',rough=.4,knots=False)
    box((0,.10,-.47),(1.6,.66,.03),t,bev=0); box((0,.707,-.468),(1.6,.037,.034),t2,bev=0); box((0,-.10,-.15),(1.6,.008,.31),tt,bev=.004); box((0,-.36,.15),(1.6,.26,.008),t2,bev=.004); box((0,-.62,.9),(1.7,.02,1.3),tf,bev=0)
    for s in(-1,1): box((s*1.5,.5,.6),(.02,1.3,1.2),ts,bev=0)
    box((0,.768,-.452),(1.6,.017,.022),wd,bev=.004); imgplane((.0,1.225,-.455),2.10,.887,'/tmp/fuji.png',rough=.45,coat=.15); box((0,1.70,-.45),(1.6,.035,.03),wd,bev=.004)
    box((0,1.75,.8),(1.7,.02,1.4),bl.mat('ceil',col=(.70,.72,.70),rough=.6),bev=0)
    if props:
        red=bl.mat('red',col=(.62,.012,.012),rough=.25,coat=.5); blu=bl.mat('blu',col=(.012,.07,.50),rough=.25,coat=.5); mir=bl.mat('mir',col=(.92,.94,.95),rough=.02,metal=1); yl=bl.mat('yl',col=(.92,.55,.03),rough=.35,coat=.3)
        for x in(-.40,):
            cyl((x,.53,-.434),.082,.010,chrome,axis='z',verts=72); cyl((x,.53,-.428),.076,.004,mir,axis='z',verts=72)
            cyl((x,.245,-.420),.013,.045,chrome,axis='z'); cyl((x,.245,-.392),.0100,.15,chrome,axis='x'); cyl((x,.232,-.370),.0085,.06,chrome,axis='z'); cyl((x,.212,-.342),.0085,.04,chrome)
            for s,m in((-1,red),(1,blu)): cyl((x+s*.066,.262,-.392),.007,.03,chrome); cyl((x+s*.066,.284,-.392),.0215,.017,m,bev=.005); 
        for x in(-.88,.88):
            cyl((x,.53,-.434),.082,.010,chrome,axis='z',verts=72); cyl((x,.53,-.428),.076,.004,mir,axis='z',verts=72); cyl((x,.245,-.392),.0100,.15,chrome,axis='x'); cyl((x,.212,-.342),.0085,.04,chrome); cyl((x,.232,-.370),.0085,.06,chrome,axis='z')
            for s,m in((-1,red),(1,blu)): cyl((x+s*.066,.262,-.392),.007,.03,chrome); cyl((x+s*.066,.284,-.392),.0215,.017,m,bev=.005)
        cyl((-.40,-.052,-.30),.070,.075,yl,bev=.006,r2=.058) if False else None
        o=cyl((-.405,-.048,-.285),.072,.082,yl,bev=.006,r2=.060); 
        sp=bl.mat('soap',col=(.86,.62,.70),rough=.3,sss=.4); box((.405,-.080,-.33),(.030,.010,.020),sp,bev=.008)
        cyl((.43,-.035,-.24),.022,.11,bl.mat('bt',col=(.10,.42,.34),rough=.2,coat=.5),bev=.005); cyl((.43,.027,-.24),.008,.02,bl.mat('bt2',col=(.9,.9,.88),rough=.3))
    lights_tile()
def lights_tile():
    bl.area((.45,1.70,1.10),(0,.42,0),.75,25,(1.0,.97,.90)); bl.area((-1.25,1.25,1.0),(0,.5,0),.85,13,(.66,.90,1.0)); bl.area((1.30,.30,-.05),(0,.45,0),.40,7,(1,.70,.42)); bl.area((-.2,1.62,-.20),(0,.4,.0),.55,8,(.80,.96,1.0)); bl.area((0,1.6,1.9),(0,1.0,-.45),.8,9,(1,.97,.9))
# ----------------------------------------------------------------------
def room_hell(props=True):
    bl.world((.22,.07,.05),.20)
    rk=rockmat('wallrock',(.018,.013,.013),(.105,.066,.052),crack=(1.,.115,.010),scale=3.4,strength=3.4); bn=rockmat('benchrock',(.030,.024,.023),(.15,.105,.085),scale=7.,rough=.42); wd=wood('bw',(.022,.010,.007),(.11,.044,.022),'x',rough=.45,knots=False); wdy=wood('bwy',(.022,.010,.007),(.11,.044,.022),'y',rough=.45,knots=False); iron=bl.mat('iron',col=(.035,.033,.034),rough=.40,metal=.85); gold=bl.mat('au',col=(.85,.52,.14),rough=.28,metal=1)
    # rough wall
    n=110; X,Y=np.meshgrid(np.linspace(-1.6,1.6,n),np.linspace(-.7,1.75,n)); r=np.random.RandomState(9); Z=np.zeros_like(X)
    for k in range(26): f=r.uniform(1.5,9,2); Z+=np.sin(X*f[0]+r.uniform(0,6)+Y*f[1]*r.choice([-1,1]))*.030/(1+f.sum()*.16)
    Z=-.50+np.abs(Z)*.55-.02; V=np.stack([X.ravel(),Y.ravel(),np.minimum(Z.ravel(),-.445)],1); idx=np.arange(n*n).reshape(n,n); a,b_,c,d=idx[:-1,:-1].ravel(),idx[:-1,1:].ravel(),idx[1:,1:].ravel(),idx[1:,:-1].ravel(); F=np.concatenate([np.stack([a,b_,c],1),np.stack([a,c,d],1)]); o=bl.mesh('rw',V.astype(np.float32),F); bl.assign(o,rk)
    box((0,-.145,-.14),(1.6,.053,.32),bn,bev=.012); box((0,-.40,.10),(1.6,.21,.06),rk,bev=.01); box((0,-.62,.9),(1.7,.02,1.3),bn,bev=0)
    for s in(-1,1): box((s*1.5,.5,.6),(.04,1.3,1.2),rk,bev=0)
    box((0,1.78,.8),(1.7,.02,1.4),wd,bev=0); box((0,1.52,-.41),(1.6,.052,.045),wd,bev=.008)
    for x in(-.62,.62): box((x,.60,-.41),(.045,1.0,.042),wdy,bev=.008)
    if props:
        # shimenawa rope with paper streamers
        rp=bl.mat('rope',col=(.60,.42,.19),rough=.92,bump=[(120,.5,.004,3)]); pts=[]; 
        for i in range(90):
            t=i/89; x=-.62+1.24*t; y=1.425-.075*math.sin(math.pi*t); th=.013+.017*math.sin(math.pi*t)
            for k in range(3): a=t*46+k*2.094; sph((x,y+math.cos(a)*th*.62,-.350+math.sin(a)*th*.62),th*.78,rp,sub=2)
        pw=bl.mat('paper',col=(.88,.86,.80),rough=.8)
        for x in(-.34,.0,.34):
            y0=1.425-.075*math.sin(math.pi*(x+.62)/1.24)-.03; xx=x
            for k in range(3): box((xx,y0-.030-k*.046,-.338+.004*k),(.017,.027,.0008),pw,bev=0,rot=(0,0,0)); xx+=.016
        # lanterns
        lm=bl.mat('lan',col=(.80,.05,.025),emit=((1,.075,.016),1.15),rough=.6); blk=bl.mat('blk',col=(.015,.012,.012),rough=.35)
        for x in(-.405,.80,-.95):
            o=sph((x,1.13,-.33),.088,lm,scale=(1,1.18,1),sub=4)
            for k in range(-4,5): yy=1.13+k*.0215; rr=.0885*math.sqrt(max(.02,1-(k*.0215/.104)**2)); torus((x,yy,-.33),rr,.0016,blk)
            cyl((x,1.238,-.33),.040,.016,blk); cyl((x,1.022,-.33),.040,.016,blk); cyl((x,1.33,-.33),.0025,.17,blk,bev=0)
        imgplane((.395,1.10,-.352),.135,.229,'/tmp/hell.png',rough=.45); box((.395,1.10,-.3640),(.072,.119,.0105),wdy,bev=.004); 
        for s in(-1,1): cyl((.395+s*.05,1.255,-.362),.0018,.08,rp,bev=0)
        # brazier of glowing stones
        rs=np.random.RandomState(5); hot=[rockmat(f'h{i}',(.03,.02,.02),(.12,.06,.045),crack=(1.,.16,.02),scale=15.,strength=s) for i,s in enumerate((10.,5.,2.))]
        for (bx,bz) in((-.405,-.225),(1.02,-.1)):
            cyl((bx,-.058,bz),.092,.070,iron,bev=.004,r2=.072); torus((bx,-.022,bz),.093,.0065,iron)
            for i in range(34): a=rs.uniform(0,6.28); q=.078*math.sqrt(rs.uniform()); hh=rs.uniform(0,.055)*(1-q/.10); sph((bx+math.cos(a)*q,-.012+hh,bz+math.sin(a)*q),rs.uniform(.019,.030),hot[rs.randint(0,3)],scale=(rs.uniform(.8,1.2),rs.uniform(.65,.95),rs.uniform(.8,1.2)),sub=3,rough=.10,seed=i)
            pt((bx,.10,bz+.02),2.6,(1,.26,.06),r=.05)
    lights_hell()
def lights_hell():
    bl.area((.60,1.62,1.15),(0,.45,0),.40,19,(1,.66,.40)); bl.area((-1.10,-.05,.70),(0,.45,0),.50,17,(1,.22,.05)); bl.area((1.20,1.15,-.20),(0,.6,0),.40,15,(.30,.55,1.0)); bl.area((-.9,1.45,-.25),(0,.6,0),.35,8,(1,.30,.10)); bl.area((0,1.6,1.9),(0,.9,-.45),.8,4,(1,.5,.3))
ROOMS=dict(wood=room_wood,tile=room_tile,hell=room_hell)
CAM=((0,.80,1.45),(0,.56,0),66.)
if __name__=='__main__':
    n=sys.argv[1]; w,h,spp=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); out=sys.argv[5]; sc=bl.reset(res=(w,h),spp=spp,view='AgX' if out.endswith('png') else 'Raw'); t=time.time(); ROOMS[n]()
    cam=bl.camera(CAM[0],CAM[1],fov=CAM[2]); 
    if len(sys.argv)>6: cam.data.dof.use_dof=True; cam.data.dof.focus_distance=1.38; cam.data.dof.aperture_fstop=float(sys.argv[6])
    print('scene',round(time.time()-t,1),len(bpy.data.objects)); t=time.time()
    if out.endswith('exr'):
        # depth proxy mesh by ray casting
        import pickle
        from mathutils import Vector
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); gx,gy=121,171; asp=w/h; th=math.tan(math.radians(CAM[2]/2)); M=cam.matrix_world; P=[];Nn=[]
        for j in range(gy):
            for i in range(gx):
                u=(i/(gx-1)*2-1)*1.0; v=1-2*j/(gy-1); d=(M.to_3x3()@Vector((u*th*asp,v*th,-1))).normalized(); hit,loc,nr,_,_,_=sc.ray_cast(dg,M.translation,d)
                if not hit: loc=M.translation+d*4; nr=-d
                P.append((loc.x,loc.z,-loc.y)); Nn.append((nr.x,nr.z,-nr.y))
        I=np.arange(gx*gy).reshape(gy,gx); a,b2,c,d=I[:-1,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(),I[1:,:-1].ravel(); F=np.concatenate([np.stack([a,c,b2],1),np.stack([a,d,c],1)])
        pickle.dump(dict(P=np.array(P,np.float32),N=np.array(Nn,np.float32),F=F,asp=asp,fov=CAM[2],cam=CAM),open(out.replace('.exr','.pkl'),'wb')); print('depth mesh',round(time.time()-t,1)); t=time.time()
        sc.render.image_settings.color_depth='16'
    bl.render(out); print('render',round(time.time()-t,1),flush=True)
