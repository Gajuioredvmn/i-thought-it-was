import * as THREE from './three.module.min.js';
export { THREE };
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,t)=>a+(b-a)*t, smooth=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x);}, V3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
export const damp=(a,b,k,dt)=>a+(b-a)*(1-Math.exp(-k*dt));
let _s=12345; export const srand=s=>{_s=(Math.imul(s,2654435761)^0x5bd1e995)>>>0||1;}; export const rnd=(a=1,b)=>{_s=(Math.imul(_s,1664525)+1013904223)>>>0; const u=_s/4294967296; return b===undefined?u*a:a+u*(b-a);}; export const pick=a=>a[Math.min(a.length-1,Math.floor(rnd()*a.length))];
export class Spring{ constructor(x=0,f=3,z=.5){this.x=x;this.v=0;this.t=x;this.f=f;this.z=z;} step(dt){ const w=this.f*6.2832; let n=Math.max(1,Math.ceil(dt/.008)),h=dt/n; while(n--){ this.v+=(w*w*(this.t-this.x)-2*this.z*w*this.v)*h; this.x+=this.v*h; } return this.x; } kick(v){this.v+=v;} set(x){this.x=this.t=x;this.v=0;} }
// ---------------- shared uniforms / lighting model -----------------
export const G={
  uTime:{value:0}, uDream:{value:0}, uKeyPos:{value:V3(.8,1.6,1.2)}, uKeyCol:{value:new THREE.Color(1,.8,.58)}, uKeyI:{value:1}, uShadow:{value:null}, uShadowMat:{value:new THREE.Matrix4()}, uShadowOn:{value:1},
  uDrops:{value:null}, uNoise:{value:null}, uSweat:{value:.25}, uDim:{value:new THREE.Color(1,1,1)}, uAlarmPos:{value:V3(.3,.5,-.3)}, uAlarmCol:{value:new THREE.Color(0,0,0)}, uFlash:{value:0},
  uEnvUp:{value:new THREE.Color(.9,.55,.30)}, uEnvDn:{value:new THREE.Color(.10,.05,.035)}, uEnvHor:{value:new THREE.Color(.30,.16,.09)}, uLampDir:{value:V3(.35,.8,.45).normalize()}, uLampCol:{value:new THREE.Color(5,3.6,2.2)}, uLamp2Dir:{value:V3(-.8,.25,.55).normalize()}, uLamp2Col:{value:new THREE.Color(.8,1.0,1.2)}, uRimCol:{value:new THREE.Color(.30,.13,.05)}, uShTint:{value:new THREE.Color(.36,.29,.31)},
};
export const GLSL_COMMON=`
precision highp float; precision highp sampler2D;
uniform float uTime,uDream,uKeyI,uSweat,uFlash,uShadowOn; uniform vec3 uKeyPos,uKeyCol,uDim,uAlarmPos,uAlarmCol,uEnvUp,uEnvDn,uEnvHor,uLampDir,uLampCol,uLamp2Dir,uLamp2Col,uRimCol,uShTint; uniform sampler2D uShadow,uDrops,uNoise; uniform mat4 uShadowMat;
vec3 dec(vec3 c){return c*c*4.;}
vec3 envL(vec3 r,float rough){ float u=r.y; vec3 c=mix(uEnvHor,u>0.?uEnvUp:uEnvDn,smoothstep(0.,1.,abs(u))); float e=mix(420.,14.,rough),n=mix(1.,.10,rough); float a=max(0.,dot(r,uLampDir)),b=max(0.,dot(r,uLamp2Dir)); c+=uLampCol*pow(a,e)*n+uLamp2Col*pow(b,e*.35)*n; return c; }
float shTap(vec3 s,vec2 o){ return step(s.z,texture2D(uShadow,s.xy+o).r); }
float shadowAt(vec3 wp,vec3 n){ if(uShadowOn<.5) return 1.; vec4 q=uShadowMat*vec4(wp+n*.006,1.); vec3 s=q.xyz/q.w*.5+.5; if(s.x<.0||s.x>1.||s.y<0.||s.y>1.||s.z>1.) return 1.; s.z-=.0012;
  float a=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)*6.2831; float c=cos(a),sn=sin(a); mat2 R=mat2(c,-sn,sn,c); float t=0.; 
  // blocker distance for soft contact shadow
  float bl=0.,nb=0.; for(int i=0;i<5;i++){ float f=float(i); vec2 o=R*vec2(cos(f*2.4),sin(f*2.4))*sqrt((f+.5)/5.)*.012; float d=texture2D(uShadow,s.xy+o).r; if(d<s.z){bl+=d;nb+=1.;} } if(nb<.5) return 1.; float pen=clamp((s.z-bl/nb)*.55,.0012,.014);
  for(int i=0;i<9;i++){ float f=float(i); vec2 o=R*vec2(cos(f*2.4),sin(f*2.4))*sqrt((f+.5)/9.)*pen; t+=shTap(s,o); } return t/9.; }
`;
// ---------------- shadow map --------------------------------------
export class ShadowMap{
  constructor(r,size=1024){ this.r=r; this.rt=new THREE.WebGLRenderTarget(size,size,{type:THREE.HalfFloatType,format:THREE.RGBAFormat,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter,depthBuffer:true}); this.cam=new THREE.PerspectiveCamera(48,1,.35,3.6); this.mat=new THREE.Matrix4(); G.uShadow.value=this.rt.texture; }
  render(scene,layer=1){ const c=this.cam,t=this.aim||[0,.42,0]; c.fov=this.fov||48; c.position.copy(G.uKeyPos.value); c.lookAt(t[0],t[1],t[2]); c.updateMatrixWorld(); c.updateProjectionMatrix(); this.mat.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse); G.uShadowMat.value.copy(this.mat);
    const r=this.r; c.layers.set(layer); const prev=r.getRenderTarget(); scene.traverseVisible(o=>{ if(o.isMesh&&o.userData.depthMat){ o.userData._m=o.material; o.material=o.userData.depthMat; } });
    r.setRenderTarget(this.rt); r.setClearColor(0xffffff,1); r.clear(); r.render(scene,c); r.setRenderTarget(prev); scene.traverseVisible(o=>{ if(o.isMesh&&o.userData.depthMat){ o.material=o.userData._m; } }); }
}
export const DEPTH_FRAG=`precision highp float; void main(){ gl_FragColor=vec4(gl_FragCoord.z,0.,0.,1.); }`;
