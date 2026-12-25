import numpy as np, struct, zlib, json
def oct_enc(n):
    n=n/np.abs(n).sum(1,keepdims=True); xy=n[:,:2].copy(); neg=n[:,2]<0
    sgn=np.where(xy>=0,1.,-1.); xy[neg]=(1-np.abs(n[neg][:,[1,0]]))*sgn[neg]
    return np.clip(np.round(xy*127),-127,127).astype(np.int8)
def reorder(v,f):
    """cheap locality ordering: sort triangles by morton of centroid then first-use vertex order"""
    c=v[f].mean(1); lo=v.min(0); s=(v.max(0)-lo).max()+1e-9; q=((c-lo)/s*1023).astype(np.int64)
    def sp(x):
        x=(x|(x<<16))&0x030000FF; x=(x|(x<<8))&0x0300F00F; x=(x|(x<<4))&0x030C30C3; x=(x|(x<<2))&0x09249249; return x
    m=sp(q[:,0])|(sp(q[:,1])<<1)|(sp(q[:,2])<<2); f=f[np.argsort(m,kind='stable')]
    fl=f.ravel(); u,first=np.unique(fl,return_index=True); order=u[np.argsort(first)]
    remap=np.full(len(v),-1,np.int64); remap[order]=np.arange(len(order)); return order,remap[f]
def planes(a): # delta along verts, byte planes
    a=np.asarray(a); d=np.diff(a.astype(np.int64),axis=0,prepend=np.zeros((1,a.shape[1]),np.int64))
    if a.dtype.itemsize==2: d=d.astype(np.int16).view(np.uint16); zz=((d<<1)^(np.where(d>>15,0xFFFF,0))).astype(np.uint16); return zz.T.astype('<u2').tobytes() if False else np.concatenate([(zz&255).astype(np.uint8).T.ravel(),(zz>>8).astype(np.uint8).T.ravel()]).tobytes()
    d=d.astype(np.int8).view(np.uint8); zz=((d<<1)^(np.where(d>>7,0xFF,0))).astype(np.uint8); return zz.T.ravel().tobytes()
def pack_mesh(v,f,n,col8,si=None,sw=None):
    order,f=reorder(v,f); v=v[order]; n=n[order]; col8=col8[order]
    lo=v.min(0); hi=v.max(0); P=np.round((v-lo)/(hi-lo)*32767).astype(np.int16)
    out=[planes(P),planes(oct_enc(n)),planes(col8.astype(np.uint8))]
    if si is not None: out+= [np.asarray(si[order],np.uint8).T.ravel().tobytes(),planes(np.asarray(sw[order],np.uint8))]
    # index: delta vs running max (high-water mark), as uint16/varint
    fl=f.ravel(); hw=np.maximum.accumulate(np.concatenate([[-1],fl[:-1]]))+1; dl=(hw-fl).astype(np.int64)
    b=np.stack([(dl&255),(dl>>8)&255,(dl>>16)],1).astype(np.uint8).T.ravel().tobytes()
    raw=b''.join(out)+b; co=zlib.compressobj(9,zlib.DEFLATED,-15); z=co.compress(raw)+co.flush()
    return dict(nv=len(v),nf=len(f),lo=[round(float(x),5) for x in lo],hi=[round(float(x),5) for x in hi],skin=si is not None,ncol=col8.shape[1]),z
def write(path,meta,blobs):
    """one file: u32 jsonlen, json, blobs"""
    off=0; metas=[]
    for m,z in blobs: m=dict(m); m['off']=off; m['len']=len(z); off+=len(z); metas.append(m)
    meta=dict(meta); meta['meshes']=metas; j=json.dumps(meta,separators=(',',':'),ensure_ascii=False).encode()
    while len(j)%4: j+=b' '
    open(path,'wb').write(struct.pack('<I',len(j))+j+b''.join(z for _,z in blobs))
def enc_hdr(c,scale=4.): return np.clip(np.round(np.sqrt(np.clip(c,0,scale)/scale)*255),0,255).astype(np.uint8)
