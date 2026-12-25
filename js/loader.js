import * as THREE from './three.module.min.js';
// ---- compact mesh container (delta + deflate) ----
async function inflate(u8){ const ds=new DecompressionStream('deflate-raw'); const r=new Response(new Blob([u8]).stream().pipeThrough(ds)); return new Uint8Array(await r.arrayBuffer()); }
const unz8=z=>((z>>>1)^-(z&1));
export async function parsePack(buf){
  const dv=new DataView(buf), jl=dv.getUint32(0,true), meta=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,jl))), base=4+jl; meta.geo={};
  for(const m of meta.meshes){
    const raw=await inflate(new Uint8Array(buf,base+m.off,m.len)); const nv=m.nv,nf=m.nf; let o=0;
    const pos=new Float32Array(nv*3);
    for(let c=0;c<3;c++){ let acc=0; const lo=raw.subarray(o+c*nv,o+(c+1)*nv), hi=raw.subarray(o+(3+c)*nv,o+(4+c)*nv); const a=m.lo[c],s=(m.hi[c]-m.lo[c])/32767;
      for(let i=0;i<nv;i++){ const z=lo[i]|(hi[i]<<8); acc=(acc+unz8(z))<<16>>16; pos[i*3+c]=a+acc*s; } } o+=nv*6;
    const nor=new Float32Array(nv*3), oc=[0,1].map(c=>{const r=new Int8Array(nv);let acc=0;for(let i=0;i<nv;i++){acc=(acc+unz8(raw[o+c*nv+i]))<<24>>24;r[i]=acc;}return r;}); o+=nv*2;
    for(let i=0;i<nv;i++){ let x=oc[0][i]/127,y=oc[1][i]/127,z=1-Math.abs(x)-Math.abs(y); if(z<0){const X=(1-Math.abs(y))*(x>=0?1:-1),Y=(1-Math.abs(x))*(y>=0?1:-1);x=X;y=Y;} const l=Math.hypot(x,y,z)||1; nor[i*3]=x/l;nor[i*3+1]=y/l;nor[i*3+2]=z/l; }
    const nc=m.ncol, col=new Uint8Array(nv*nc); for(let c=0;c<nc;c++){let acc=0;for(let i=0;i<nv;i++){acc=(acc+unz8(raw[o+c*nv+i]))&255;col[i*nc+c]=acc;}} o+=nv*nc;
    const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.BufferAttribute(pos,3)); g.setAttribute('normal',new THREE.BufferAttribute(nor,3)); g.setAttribute('acol',new THREE.BufferAttribute(col,nc,true));
    if(m.skin){ const si=new Uint8Array(nv*4),sw=new Uint8Array(nv*4); for(let c=0;c<4;c++)for(let i=0;i<nv;i++)si[i*4+c]=raw[o+c*nv+i]; o+=nv*4;
      for(let c=0;c<4;c++){let acc=0;for(let i=0;i<nv;i++){acc=(acc+unz8(raw[o+c*nv+i]))&255;sw[i*4+c]=acc;}} o+=nv*4;
      g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4)); g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4,true)); }
    const ni=nf*3, idx=nv>65535?new Uint32Array(ni):new Uint16Array(ni); let hw=0; for(let i=0;i<ni;i++){ const d=raw[o+i]|(raw[o+ni+i]<<8)|(raw[o+2*ni+i]<<16); const x=hw-d; idx[i]=x; if(x>=hw)hw=x+1; }
    g.setIndex(new THREE.BufferAttribute(idx,1)); g.computeBoundingSphere(); g.boundingSphere.radius*=2; meta.geo[m.name]=g; m.geo=g;
  } return meta; }
