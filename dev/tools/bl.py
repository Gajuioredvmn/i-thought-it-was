import bpy, numpy as np, math, sys
def reset(engine='CYCLES',res=(480,640),spp=48,threads=2,denoise=True,transparent=False,exposure=0.0,view='AgX',look=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene; sc.render.engine=engine
    sc.render.resolution_x,sc.render.resolution_y=res; sc.render.resolution_percentage=100
    c=sc.cycles; c.samples=spp; c.use_denoising=denoise; c.device='CPU'; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    try: c.denoiser='OPENIMAGEDENOISE'
    except Exception as e: print(e)
    c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False
    c.sample_clamp_indirect=6
    sc.render.film_transparent=transparent
    sc.view_settings.view_transform=view
    if look: sc.view_settings.look=look
    sc.view_settings.exposure=exposure
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    return sc
def world(col=(.05,.04,.03),strength=1.):
    bg=bpy.context.scene.world.node_tree.nodes.get('Background')
    if bg is None:
        nt=bpy.context.scene.world.node_tree; bg=nt.nodes.new('ShaderNodeBackground'); out=nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
    bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength
def b(v): # y-up (game) -> z-up (blender)
    return (v[0],-v[2],v[1])
def mesh(name,v,f,col=None,smooth=True,extra=None):
    """v in game coords (y up, z to viewer)"""
    me=bpy.data.meshes.new(name); vv=np.stack([v[:,0],-v[:,2],v[:,1]],1).astype(np.float32)
    me.vertices.add(len(vv)); me.vertices.foreach_set('co',vv.ravel())
    f=np.asarray(f,np.int32); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32)); 
    try: me.polygons.foreach_set('loop_total',np.full(len(f),3,np.int32))
    except Exception: pass
    me.update(calc_edges=True); me.validate()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if col is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c=np.ones((len(vv),4),np.float32); c[:,:3]=col; a.data.foreach_set('color',c.ravel())
    if extra:
        for k,x in extra.items():
            a=me.attributes.new(k,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(x,np.float32).ravel())
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def setin(n,names,val):
    for nm in ([names] if isinstance(names,str) else names):
        if nm in n.inputs: n.inputs[nm].default_value=val; return True
    return False
def mat(name,col=None,rough=.5,sss=0,sssr=(1,.35,.2),sssscale=.02,metal=0,coat=0,coatr=.1,attr=None,bump=None,emit=None,spec=.5,trans=0,ior=1.45,sheen=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    p=N.get('Principled BSDF')
    if p is None: p=N.new('ShaderNodeBsdfPrincipled'); o=N.new('ShaderNodeOutputMaterial'); L.new(p.outputs[0],o.inputs[0])
    if col is not None: p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    setin(p,['Specular IOR Level','Specular'],spec); setin(p,'IOR',ior)
    if sss: setin(p,['Subsurface Weight','Subsurface'],sss); setin(p,'Subsurface Radius',sssr); setin(p,'Subsurface Scale',sssscale)
    if coat: setin(p,['Coat Weight','Clearcoat'],coat); setin(p,['Coat Roughness','Clearcoat Roughness'],coatr)
    if trans: setin(p,['Transmission Weight','Transmission'],trans)
    if sheen: setin(p,['Sheen Weight','Sheen'],sheen)
    if emit: setin(p,['Emission Color','Emission'],(*emit[0],1)); setin(p,'Emission Strength',emit[1])
    if attr:
        a=N.new('ShaderNodeAttribute'); a.attribute_name=attr; L.new(a.outputs['Color'],p.inputs['Base Color'])
    if bump:
        prev=None
        for (scale,strength,dist,detail) in bump:
            tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=detail
            L.new(tc.outputs['Object'],nz.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist
            L.new(nz.outputs[0],bp.inputs['Height']); 
            if prev: L.new(prev.outputs[0],bp.inputs['Normal'])
            prev=bp
        L.new(prev.outputs[0],p.inputs['Normal'])
    return m
def assign(o,m): o.data.materials.clear(); o.data.materials.append(m)
def area(loc,target,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=b(loc); look(o,target); return o
def look(o,target):
    from mathutils import Vector
    d=Vector(b(target))-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def camera(loc,target,fov=None,ortho=None,sensor='VERTICAL'):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=b(loc); look(o,target)
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.sensor_fit=sensor; c.angle=math.radians(fov)
    c.clip_start=.01; bpy.context.scene.camera=o; return o
def render(path):
    bpy.context.scene.render.filepath=path; 
    ext=path.split('.')[-1]
    s=bpy.context.scene.render.image_settings
    s.file_format={'png':'PNG','jpg':'JPEG','exr':'OPEN_EXR'}[ext]
    if ext=='png': s.color_mode='RGBA' if bpy.context.scene.render.film_transparent else 'RGB'
    bpy.ops.render.render(write_still=True)
