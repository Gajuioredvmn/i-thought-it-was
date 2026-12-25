"""bake.py name rig spp  -> /tmp/b_name.pkl : adds 'bake' colours (linear) per vertex"""
import sys; sys.path.insert(0,'.')
import numpy as np, bl, bpy, pickle, time
from look import mats
from lookp_mats import extra
def bake(name,rig,spp,offset=(0,0,0),smooth=1):
    d=pickle.load(open(f'/tmp/m_{name}.pkl','rb')); sc=bl.reset(res=(32,32),spp=spp); sc.cycles.use_adaptive_sampling=False
    M=extra(mats()); rig(sc)
    # merge
    V=[];F=[];C=[];mi=[];o0=0; keys=[]
    for i,p in enumerate(d['parts']):
        V.append(p['v']);F.append(p['f']+o0);C.append(p['col']);mi.append(np.full(len(p['f']),i)); o0+=len(p['v']); keys.append(p['mat'])
    V=np.concatenate(V);F=np.concatenate(F);C=np.concatenate(C);mi=np.concatenate(mi)
    o=bl.mesh('m',V+np.array(offset,np.float32),F,C); o.data.materials.clear()
    for k in keys: 
        m=M[k]; 
        if k in('gold','metal'): # diffuse stand-in so that the bake carries the light level
            p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Metallic'].default_value=0; p.inputs['Roughness'].default_value=.8
        o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index',mi.astype(np.int32))
    a=o.data.color_attributes.new('Bake','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=a
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    sc.render.bake.target='VERTEX_COLORS'; t=time.time()
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT','COLOR'},target='VERTEX_COLORS')
    c=np.empty(len(V)*4,np.float32); o.data.color_attributes['Bake'].data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3]
    # denoise : laplacian on irradiance (bake/albedo)
    import scipy.sparse as sp
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(V),)*2).tocsr(); A.data[:]=1; deg=np.asarray(A.sum(1)).ravel()+1e-6
    irr=c/np.maximum(C,1e-3)
    for _ in range(smooth): irr=.4*irr+.6*(A@irr)/deg[:,None]
    c=irr*np.maximum(C,1e-3)
    i=0
    for p in d['parts']: n=len(p['v']); p['bake']=c[i:i+n].astype(np.float32); i+=n
    pickle.dump(d,open(f'/tmp/b_{name}.pkl','wb')); print(name,'baked',round(time.time()-t,1),'mean',c.mean(0).round(3),'max',c.max(0).round(2),flush=True)
def rig_test(sc):
    bl.world((.35,.28,.22),.45)
    bl.area((.8,1.6,1.2),(0,.5,0),.5,34,(1,.80,.58)); bl.area((-1.2,.6,1.0),(0,.5,0),.8,8,(.75,.88,1.0)); bl.area((-.9,.2,-.3),(0,.5,0),.4,16,(1,.42,.15)); bl.area((.7,1.3,-.3),(0,.6,0),.3,14,(1,.75,.5))
if __name__=='__main__':
    n=sys.argv[1]; spp=int(sys.argv[2]); bake(n,rig_test,spp)
