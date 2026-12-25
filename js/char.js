import {THREE,G,GLSL_COMMON,DEPTH_FRAG,V3,clamp,lerp,damp,smooth,Spring} from './core.js';
import {parsePack} from './loader.js';
const DEFORM=`
uniform vec3 uPokeP,uPokeD; uniform vec2 uPokeA; uniform vec4 uRip; uniform vec2 uRipT; uniform vec4 uJaw; uniform vec2 uPuff;
vec3 warp(vec3 p){ float w=smoothstep(uJaw.x+.010,uJaw.x-.050,p.y)*smoothstep(uJaw.z-.035,uJaw.z+.030,p.y)*smoothstep(-.06,.05,p.z-uJaw.w); p.y-=w*uJaw.y; p.z+=w*uJaw.y*.12; return p; }
void poke(inout vec3 w,inout vec3 n){
  if(uPokeA.x>.0001){ vec3 q=w-uPokeP; float r2=uPokeA.y*uPokeA.y; float h=uPokeA.x*exp(-dot(q,q)/r2); vec3 g=-2.*q/r2*h; float f=dot(uPokeD,n); w+=uPokeD*h; vec3 gt=g-n*dot(g,n); n=normalize(n-gt*f); 
    float ring=uPokeA.x*.30*exp(-pow(length(q)/uPokeA.y-1.55,2.)*6.); w+=n*ring; }
  if(uRip.w>.00005){ vec3 q=w-uRip.xyz; float d=length(q); float a=uRip.w*exp(-d*4.2)*sin(d*46.-uRipT.x*30.); float da=uRip.w*exp(-d*4.2)*46.*cos(d*46.-uRipT.x*30.); w+=n*a; vec3 g=q/max(d,.001)*da; n=normalize(n-(g-n*dot(g,n))); }
}`;
export const BODY_VERT=`
#include <common>
#include <skinning_pars_vertex>
attribute vec4 acol; centroid varying vec3 vC,vN,vW,vB,vBN; centroid varying float vM; ${DEFORM}
void main(){ vB=position; vBN=normal; vC=acol.rgb*acol.rgb*4.; vM=acol.a*255.;
  vec3 transformed=warp(position); vec3 objectNormal=normal;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.); vec3 n=normalize(mat3(modelMatrix)*objectNormal); vec3 ww=w.xyz; poke(ww,n); vW=ww; vN=n; gl_Position=projectionMatrix*viewMatrix*vec4(ww,1.); }`;
const DEPTH_VERT=`
#include <common>
#include <skinning_pars_vertex>
${DEFORM}
void main(){ vec3 transformed=warp(position); vec3 objectNormal=normal;
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
  vec4 w=modelMatrix*vec4(transformed,1.); vec3 n=normalize(mat3(modelMatrix)*objectNormal); vec3 ww=w.xyz; poke(ww,n); gl_Position=projectionMatrix*viewMatrix*vec4(ww,1.); }`;
export const LIT=`
vec3 litSkin(vec3 base,vec3 N,vec3 V,vec3 W,vec3 B,vec3 BN,float sweatMul,float gloss){
  vec3 T=normalize(cross(vec3(0.,1.,0.),N)+vec3(1e-4,0.,0.)),Bt=cross(N,T); vec3 aw=pow(abs(BN),vec3(4.)); aw/=(aw.x+aw.y+aw.z);
  vec3 nz=texture2D(uNoise,B.xy*9.).rgb*aw.z+texture2D(uNoise,B.zy*9.).rgb*aw.x+texture2D(uNoise,B.xz*9.).rgb*aw.y; vec2 dn=(nz.xy-.5)*.30;
  float lvl=uSweat*sweatMul; vec3 d1=texture2D(uDrops,B.xy*4.6).rgb,d2=texture2D(uDrops,B.zy*4.6).rgb,d3=texture2D(uDrops,B.xz*4.6).rgb;
  float th=1.-lvl*.82; vec3 mk=smoothstep(vec3(th),vec3(th+.07),vec3(d1.b,d2.b,d3.b))*aw; float wet=mk.x+mk.y+mk.z; vec2 dr=(d1.xy-.5)*mk.z*2.+(d2.xy-.5)*mk.x*2.+(d3.xy-.5)*mk.y*2.;
  wet=smoothstep(th,th+.07,d1.b)*aw.z+smoothstep(th,th+.07,d2.b)*aw.x+smoothstep(th,th+.07,d3.b)*aw.y; dr=(d1.xy-.5)*2.*smoothstep(th,th+.07,d1.b)*aw.z+(d2.xy-.5)*2.*smoothstep(th,th+.07,d2.b)*aw.x+(d3.xy-.5)*2.*smoothstep(th,th+.07,d3.b)*aw.y;
  vec3 Ns=normalize(N+T*dn.x+Bt*dn.y); vec3 Nw=normalize(N+T*dr.x*1.1-Bt*dr.y*1.1);
  vec3 L=normalize(uKeyPos-W); float sh=shadowAt(W,N); float shm=smoothstep(-.10,.35,dot(N,L)); float s2=mix(1.,sh,shm);
  vec3 col=base*mix(uShTint,vec3(1.),s2);
  float nv=max(dot(Ns,V),0.); float F=.035+.55*pow(1.-nv,5.);
  vec3 H=normalize(L+V); float nh=max(dot(Ns,H),0.); vec3 sp=uKeyCol*uKeyI*s2*(pow(nh,38.)*.16+pow(nh,240.)*.55)*gloss;
  sp+=envL(reflect(-V,Ns),.62)*F*.55*gloss*(.35+.65*s2);
  // sweat beads
  float nhw=max(dot(Nw,H),0.); vec3 rw=reflect(-V,Nw); vec3 bead=uKeyCol*uKeyI*pow(nhw,420.)*9.*s2+envL(rw,.10)*(.05+.6*pow(1.-max(dot(Nw,V),0.),3.));
  col=mix(col,col*(1.04-.42*dr.y*sign(1.))+bead,wet*.92); col+=sp*(1.-wet);
  // light wrap
  float rim=pow(1.-max(dot(N,V),0.),3.2); col+=uRimCol*rim*(.4+.6*max(0.,-N.x*.6+.4))*1.0;
  return col; }
vec3 addDyn(vec3 col,vec3 base,vec3 N,vec3 V,vec3 W){ vec3 al=uAlarmPos-W; float ad=length(al); col=col*uDim+base*uAlarmCol*(.35+.65*max(0.,dot(N,al/ad)))/(.25+ad*ad*2.2); col+=base*uFlash*(.35+max(0.,dot(N,V)))*2.2; return col; }`;
const BODY_FRAG=`${GLSL_COMMON}
centroid varying vec3 vC,vN,vW,vB,vBN; centroid varying float vM; uniform sampler2D uDecal; uniform vec4 uDecalR; uniform float uDecalOn,uRed; uniform vec3 uSkinA; uniform vec4 uBand; uniform vec3 uBandC; uniform float uGloss,uClothL; uniform vec4 uPat; uniform vec3 uPatA,uPatB;
${LIT}
void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vW); vec3 base=vC; vec3 col;
  if(vM>110.&&vM<142.){
    if(uDecalOn>.5&&uDecalOn<1.5&&vBN.z>-.1){ vec2 u=(vB.xy-uDecalR.xy)/(uDecalR.zw-uDecalR.xy); if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){ vec4 d=texture2D(uDecal,u); d.rgb*=d.rgb; vec3 irr=vC/uSkinA; base=mix(base,irr*d.rgb,d.a*smoothstep(.02,.30,vBN.z)); } }
    base=mix(base,base*vec3(1.28,.70,.62),uRed*smoothstep(.45,.75,vB.y));
    col=litSkin(base,N,V,vW,vB,vBN,1.,uGloss);
  } else if(vM<30.){ // cloth
    float w=0.; if(uBand.x>.5){ float z=vB.z; w=smoothstep(uBand.z+.0015,uBand.z,abs(z-uBand.y))+smoothstep(uBand.w+.0012,uBand.w,abs(z-uBand.y+uBand.z*2.6)); w*=step(-.085,vB.y); }
    base=mix(base,uBandC*dot(base,vec3(.5,.35,.15))*1.25,clamp(w,0.,1.));
    if(uDecalOn>1.5&&vBN.z>-.1){ vec2 u=(vB.xy-uDecalR.xy)/(uDecalR.zw-uDecalR.xy); if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){ vec4 d=texture2D(uDecal,u); d.rgb*=d.rgb; float irr=dot(vC,vec3(.4,.35,.25))/uClothL; base=mix(base,irr*d.rgb*vec3(1.,.92,.84),d.a*smoothstep(.0,.25,vBN.z)); } }
    if(uPat.x>.5){ float irr=dot(vC,vec3(.33))/dot(uPatA,vec3(.33)); float ax=abs(vBN.x)>.72?vB.z:vB.x; vec3 pc=uPatA; if(uPat.x<1.5){ vec2 g=abs(fract(vec2(ax,vB.y)/uPat.y)-.5); vec2 w=smoothstep(vec2(.16),vec2(.12),g),w2=smoothstep(vec2(.040),vec2(.022),abs(g-.34)); pc=mix(pc,uPatB,clamp(w.x*.5+w.y*.5,0.,1.)); pc=mix(pc,uPatB*1.5+vec3(.10,.02,.0),max(w2.x,w2.y)*.45); } else { float g=.5+.5*cos(ax/uPat.y*6.2832); pc=mix(uPatB,uPatA,smoothstep(.0,.7,g)); } base=mix(base,pc*irr,step(.36,dot(normalize(base+1e-5),normalize(uPatA)))*uPat.z*step(vB.y,uPat.w)); }
    vec2 q=vBN.z>.6?vB.xy:(abs(vBN.x)>.6?vB.zy:vB.xz); float tw=texture2D(uNoise,q*26.).b*.5+texture2D(uNoise,q*61.).b*.5; base*=.80+.40*tw;
    float sh=shadowAt(vW,N); col=base*mix(uShTint,vec3(1.),mix(1.,sh,smoothstep(-.1,.35,dot(N,normalize(uKeyPos-vW))))); col+=base*pow(1.-max(dot(N,V),0.),2.)*.55;
  } else if(vM<45.){ // short fur
    vec3 L=normalize(uKeyPos-vW); vec2 q=abs(vBN.z)>.55?vB.xy:vB.xz; float s=texture2D(uNoise,vec2(q.x*7.,q.y*26.)).b*.55+texture2D(uNoise,vec2(q.x*17.,q.y*61.)).b*.45; vec3 Nf=normalize(N+vec3((s-.5)*.55,(s-.5)*.3,0.)); float sh=shadowAt(vW,N); base*=.66+.68*s; col=base*mix(uShTint,vec3(1.),mix(1.,sh,smoothstep(-.1,.35,dot(N,L)))); float nv=max(dot(Nf,V),0.); col+=(base*.9+.015)*pow(1.-nv,2.4)*(uKeyCol*.9*max(0.,dot(N,L)*.6+.4)+uRimCol*1.4); col+=uKeyCol*pow(max(dot(Nf,normalize(L+V)),0.),18.)*.035*sh; col=col*(1.-.35*uDream)+vec3(1.,.86,.68)*pow(1.-nv,1.7)*.34*uDream;
  } else if(vM<100.){ // hair
    float s=texture2D(uNoise,vec2(vB.x*30.,vB.z*7.)).b+texture2D(uNoise,vec2(vB.x*70.,vB.y*12.)).b; vec3 Nh=normalize(N+vec3((s-1.)*.5,0.,(s-1.)*.2)); vec3 H=normalize(normalize(uKeyPos-vW)+V); float sh=shadowAt(vW,N); float lum=dot(vC,vec3(.33)); col=vC*(.72+.35*s)*mix(uShTint,vec3(1.),sh);
    col+=(uKeyCol*pow(max(dot(Nh,H),0.),30.)*.12*sh+envL(reflect(-V,Nh),.7)*.018)*(lum>.12?.35:1.);
  } else if(vM>205.){ // metal
    vec3 r=reflect(-V,N); vec3 t=vM>240.?vec3(1.,.50,.10):vec3(.78,.76,.72); float ao=clamp(dot(vC,vec3(.5)),.15,1.2); col=envL(r,.16)*t*ao*1.05+vC*vec3(.42,.30,.12); vec3 H=normalize(normalize(uKeyPos-vW)+V); col+=uKeyCol*t*pow(max(dot(N,H),0.),160.)*3.*shadowAt(vW,N);
  } else { vec3 L=normalize(uKeyPos-vW),H=normalize(L+V); float sh=shadowAt(vW,N); float s2=mix(1.,sh,smoothstep(-.1,.35,dot(N,L))); col=base*mix(uShTint,vec3(1.),s2); float F=.04+.75*pow(1.-max(dot(N,V),0.),5.); col+=uKeyCol*pow(max(dot(N,H),0.),190.)*1.7*s2+envL(reflect(-V,N),.30)*F*.9; }
  gl_FragColor=vec4(addDyn(col,base,N,V,vW),1.); }`;
// --------------- face shaders -------------------------------------
const FVERT=`centroid varying vec3 vL,vN,vW; ${DEFORM} void main(){ vL=position/max(length(position),1e-5); vec4 w=modelMatrix*vec4(position,1.); vN=normalize(mat3(modelMatrix)*normal); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const EYE_FRAG=`${GLSL_COMMON} centroid varying vec3 vL,vN,vW; uniform vec3 uGaze,uIris,uIrr; uniform float uPupil,uIrisR,uLidU,uBlood;
void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vW),n=normalize(vL); vec3 g=normalize(uGaze); float a=acos(clamp(dot(n,g),-1.,1.)); vec3 sc=vec3(.90,.86,.79); float edge=smoothstep(.25,1.2,length(n.xy)); sc=mix(sc,vec3(.80,.42,.34),edge*(.35+uBlood*.6)); float vein=smoothstep(.62,.80,texture2D(uNoise,n.xy*vec2(.9,.35)+.3).b)*uBlood; sc=mix(sc,vec3(.75,.16,.12),vein*.6);
  float ir=uIrisR; float aa=.03; float I=smoothstep(ir+aa,ir-aa,a),P=smoothstep(uPupil+aa,uPupil-aa,a); vec3 ic=uIris*(1.2+1.8*smoothstep(uPupil,ir,a))*(1.-.65*smoothstep(ir*.80,ir,a)); vec3 c=mix(sc,ic,I); c=mix(c,vec3(.004),P);
  float sh=smoothstep(uLidU+.02,uLidU-.55,asin(clamp(n.y,-1.,1.))); vec3 L=normalize(uKeyPos-vW); float dl=.62+.38*max(0.,dot(N,L)); vec3 col=c*uIrr*dl*mix(.42,1.,sh); vec3 H=normalize(L+V); col+=uKeyCol*pow(max(dot(N,H),0.),700.)*7.; vec3 r=reflect(-V,N); col+=envL(r,.05)*(.03+.5*pow(1.-max(dot(N,V),0.),4.))*.8;
  gl_FragColor=vec4(addD(col,c,N,V),1.); }`.replace('void main',`vec3 addD(vec3 col,vec3 b,vec3 N,vec3 V){ vec3 al=uAlarmPos-vW; float ad=length(al); return col*uDim+b*uAlarmCol*.6/(.25+ad*ad*2.2)+b*uFlash*(.35+max(0.,dot(N,V)))*2.; } void main`);
const LID_FRAG=`${GLSL_COMMON} centroid varying vec3 vL,vN,vW; uniform vec3 uCol,uIrr; uniform float uU,uD,uTilt,uArc,uSide,uLiner,uRed;
${LIT}
void main(){ vec3 n=normalize(vL); if(n.z<-.15) discard; float az=atan(n.x,n.z)*uSide, el=asin(clamp(n.y,-1.,1.)); float c=cos(az*1.05); el-=uTilt*az; float up=mix(-.12,1.25,uU)*max(c,0.)-.10-uArc*(1.-c)*1.6+uArc*.35, dn=-mix(.12,1.05,uD)*max(c,0.)-.10-uArc*(1.-c)*1.6+uArc*.35; dn=min(dn,up);
  if(el<up&&el>dn) discard; float e=min(abs(el-up),abs(el-dn)); vec3 N=normalize(vN),V=normalize(cameraPosition-vW); float lash=smoothstep(.13,.02,abs(el-up))*step(up-.001,el); float lashd=smoothstep(.07,.0,abs(el-dn))*step(el,dn+.001);
  vec3 base=uCol*uIrr*(.80+.30*dot(N,normalize(vec3(.35,.8,.5)))); base*=mix(.62,1.,smoothstep(-.05,.45,n.z)); base*=1.-.38*smoothstep(.10,.0,abs(el-up-.42-uU*.10))*step(up,el); base=mix(base,base*vec3(1.2,.62,.55),uRed*.8);
  base=mix(base,vec3(.020,.010,.008),max(lash*mix(.75,1.,uLiner),lashd*mix(.35,.85,uLiner))); vec3 col=litSkin(base,N,V,vW,vL*.03,n,.4,.7); gl_FragColor=vec4(addDyn(col,base,N,V,vW),1.); }`;
const MVERT=`attribute vec2 muv; varying vec2 vU; varying vec3 vN,vW; ${DEFORM} void main(){ vU=muv; vec3 p=warp(position)+normal*.0006; vec4 w=modelMatrix*vec4(p,1.); vN=normalize(mat3(modelMatrix)*normal); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;
const MOUTH_FRAG=`${GLSL_COMMON} varying vec2 vU; varying vec3 vN,vW; uniform vec4 uA,uB; uniform vec3 uLip,uIrr; uniform float uRaw,uOld;
// uA: half width, open up, open down, curve ; uB: asym, teeth top, teeth bottom, tongue
void main(){ float w=uA.x; float x=vU.x/w; float ax=abs(x); vec3 N=normalize(vN),V=normalize(cameraPosition-vW); float g=pow(max(0.,1.-x*x),.55); float mid=uA.w*w*(x*x-.35)+uB.x*w*x; float th=.0011*smoothstep(1.08,.8,ax); float yT=mid+uA.y*g+th,yB=mid-uA.z*g-th; float y=vU.y;
  float fw=max(fwidth(vU.y),.0002); float dIn=min(yT-y,y-yB); float inside=smoothstep(-fw,fw,dIn)*step(ax,1.06); float open=uA.y+uA.z; float lipT=.0036+.0016*g; float dl=max(y-yT,yB-y); float lip=(1.-smoothstep(lipT*.5,lipT*1.25,dl))*smoothstep(1.16,.92,ax); float up=step(mid,y);
  vec3 lc=uLip*uIrr*(up>.5?.78:1.12); float b=clamp(dl/lipT,0.,1.); float nY=(up>.5?-1.:1.)*(.5-b)*1.5; vec3 Nl=normalize(N+vec3(0.,nY*.8,0.)); vec3 L=normalize(uKeyPos-vW),H=normalize(L+V); lc*=.72+.45*max(0.,dot(Nl,L)); lc+=uKeyCol*pow(max(dot(Nl,H),0.),46.)*.30;
  float ty=(y-yB)/max(yT-yB,1e-4); vec3 cav=mix(vec3(.040,.006,.006),vec3(.16,.02,.018),smoothstep(.55,0.,ty)*.8)*uIrr; 
  float tw=w*.86; float tc=smoothstep(1.,.7,ax); float ttop=yT-uB.y*(.75+.25*g); float t1=smoothstep(-fw,fw,y-ttop)*step(.0001,uB.y)*tc; float cell=x*4.5+.5; float gap=smoothstep(.0,.10,abs(fract(cell)-.0))*smoothstep(1.,.90,fract(cell)); float miss=uOld>.5?step(.5,fract(floor(cell)*.5+.25)):1.; vec3 tcol=vec3(.86,.82,.70)*(uOld>.5?vec3(.92,.82,.58):vec3(1.))*uIrr*(.55+.45*smoothstep(yT-.0002,ttop,y))*(1.-.35*ax); cav=mix(cav,tcol*mix(.55,1.,gap),t1*miss);
  float tbot=yB+uB.z*(.75+.25*g); float t2=smoothstep(-fw,fw,tbot-y)*step(.0001,uB.z)*tc; cav=mix(cav,tcol*mix(.55,1.,gap)*.85,t2*miss);
  float tg=length(vec2(x*1.15,(y-yB+uA.z*.10)/max(open*.50,.0005)))-uB.w; vec3 tcl=vec3(.62,.16,.14)*uIrr*(.7+.5*smoothstep(.0,-.4,tg)); tcl*=1.-.3*smoothstep(.12,.0,abs(x)); cav=mix(cav,tcl,smoothstep(.05,-.05,tg)*step(.001,uB.w)*(1.-t2)*smoothstep(.0008,.004,open));
  cav*=.55+.45*smoothstep(0.,.004,dIn); 
  float a=max(inside,lip*.80); vec3 col=mix(lc,cav,inside); float ao=(1.-smoothstep(lipT,lipT*3.2,dl))*smoothstep(1.35,.8,ax)*.30; if(a<.01&&ao<.01) discard; vec3 al=uAlarmPos-vW; float ad=length(al); col=col*uDim+col*uAlarmCol*.6/(.25+ad*ad*2.2)+col*uFlash; 
  float A=a+(1.-a)*ao; vec3 pre=col*a; gl_FragColor=vec4(pre/max(A,1e-4)*1.,A); }`;
const HAIR_FRAG=`${GLSL_COMMON} centroid varying vec3 vL,vN,vW; uniform vec3 uCol,uIrr; ${LIT} void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vW); float s=texture2D(uNoise,vec2(vL.x*3.,vL.y*9.)).b; vec3 L=normalize(uKeyPos-vW),H=normalize(L+V); vec3 base=uCol*uIrr*(.55+.5*max(0.,dot(N,L))+.2*N.y)*(.8+.4*s); vec3 col=base+uKeyCol*pow(max(dot(N,H),0.),26.)*.10; gl_FragColor=vec4(addDyn(col,base,N,V,vW),1.); }`;
const GLASS_FRAG=`${GLSL_COMMON} centroid varying vec3 vL,vN,vW; uniform float uGlint,uMetal; uniform vec3 uTint; void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vW); vec3 r=reflect(-V,N); float F=.06+.9*pow(1.-max(dot(N,V),0.),4.); vec3 c=uTint*(.6+.4*N.y)+envL(r,.12)*F*.95+envL(r,.45)*.018; vec3 H=normalize(normalize(uKeyPos-vW)+V); c+=uKeyCol*pow(max(dot(N,H),0.),300.)*4.; if(uMetal>.5) c=(envL(r,.22)*.9+.10)*uTint*2.2+uKeyCol*pow(max(dot(N,H),0.),120.)*2.*uTint; float g=uGlint; c+=vec3(1.,.95,.85)*g; c=c*uDim+uAlarmCol*.15*F; gl_FragColor=vec4(c,1.); }`;
const shared=()=>{const u={};for(const k in G)u[k]=G[k];return u;};
export const bodyU=()=>({uDecal:{value:blank},uDecalR:{value:new THREE.Vector4(0,0,1,1)},uDecalOn:{value:0},uSkinA:{value:new THREE.Color(.6,.3,.19)},uBand:{value:new THREE.Vector4(0,.3,.01,.003)},uBandC:{value:new THREE.Color(.1,.2,.5)},uRed:{value:0},uGloss:{value:1},uClothL:{value:.031},uPat:{value:new THREE.Vector4(0,1,0,0)},uPatA:{value:new THREE.Color(1,1,1)},uPatB:{value:new THREE.Color(0,0,0)}});
export function bodyMaterial(extra={}){ return new THREE.ShaderMaterial({uniforms:{...shared(),...extra},vertexShader:BODY_VERT,fragmentShader:BODY_FRAG}); }
export { FVERT,HAIR_FRAG,GLASS_FRAG,DEFORM,DEPTH_VERT,shared };
const blank=(()=>{const t=new THREE.DataTexture(new Uint8Array([0,0,0,0]),1,1);t.needsUpdate=true;return t;})();
export const deformU=()=>({uPokeP:{value:V3()},uPokeD:{value:V3(0,0,-1)},uPokeA:{value:new THREE.Vector2(0,.05)},uRip:{value:new THREE.Vector4(0,0,0,0)},uRipT:{value:new THREE.Vector2()},uJaw:{value:new THREE.Vector4(-9,0,-9,0)},uPuff:{value:new THREE.Vector2()}});
// --------------- SDF (same primitives the body was sculpted from) ---
const L3=Math.hypot;
function primD(q,x,y,z){ const t=q[0]; const dx=x-q[3],dy=y-q[4],dz=z-q[5]; const X=q[6]*dx+q[7]*dy+q[8]*dz,Y=q[9]*dx+q[10]*dy+q[11]*dz,Z=q[12]*dx+q[13]*dy+q[14]*dz,a=q[15],b=q[16],c=q[17],d=q[18],e=q[19];
  if(t===0){ const k0=L3(X/a,Y/b,Z/c),k1=L3(X/(a*a),Y/(b*b),Z/(c*c)); return k1<1e-9?-Math.min(a,b,c):k0*(k0-1)/k1; }
  if(t===1){ const qx=X/d,qz=Z/e,ms=Math.min(d,e,1),h=a; const B=clamp((b-c)/h,-.999,.999),A=Math.sqrt(1-B*B),qr=L3(qx,qz),kk=-B*qr+A*Y; return (kk<0?L3(qr,Y)-b:kk>A*h?L3(qr,Y-h)-c:qr*A+Y*B-b)*ms; }
  if(t===2){ const ax=Math.abs(X)-a+d,ay=Math.abs(Y)-b+d,az=Math.abs(Z)-c+d; return L3(Math.max(ax,0),Math.max(ay,0),Math.max(az,0))+Math.min(Math.max(ax,ay,az),0)-d; }
  if(t===5){ const E=d,s=Math.pow(Math.pow(Math.abs(X/a),E)+Math.pow(Math.abs(Y/b),E)+Math.pow(Math.abs(Z/c),E),1/E),l=L3(X,Y,Z); return s<1e-6?-Math.min(a,b,c):(s-1)*l/s; }
  return 1e3; }
export class Character{
  static async load(url,fetcher){ const c=new Character(); c.init(await parsePack(await fetcher(url))); return c; }
  init(meta){ this.meta=meta; this.name=meta.name; const F=this.F=meta.face; this.root=new THREE.Group(); this.S=meta.S; const H=this.H=V3(...meta.H);
    // skeleton
    this.bones=meta.bones.map(b=>{const o=new THREE.Bone();o.name=b[0];return o;}); this.bind=meta.bones.map(b=>V3(...b[2])); this.par=meta.bones.map(b=>b[1]); this.B={}; meta.bones.forEach((b,i)=>{this.B[b[0]]=i; if(b[1]>=0){this.bones[b[1]].add(this.bones[i]); this.bones[i].position.copy(this.bind[i]).sub(this.bind[b[1]]);} else {this.root.add(this.bones[i]);this.bones[i].position.copy(this.bind[i]);}}); this.restPos=this.bones.map(b=>b.position.clone());
    this.du=deformU(); this.du.uJaw.value.set(meta.mouth.cy,0,H.y-.215*this.S,H.z);
    this.u={...this.du,uDecal:{value:blank},uDecalR:{value:new THREE.Vector4(0,0,1,1)},uDecalOn:{value:0},uSkinA:{value:new THREE.Color(.6,.3,.19)},uBand:{value:new THREE.Vector4(0,.3,.01,.003)},uBandC:{value:new THREE.Color(.1,.2,.5)},uRed:{value:0},uGloss:{value:1},uClothL:{value:.031},uPat:{value:new THREE.Vector4(0,1,0,0)},uPatA:{value:new THREE.Color(1,1,1)},uPatB:{value:new THREE.Color(0,0,0)}}; if(meta.pat){const q=meta.pat;this.u.uPat.value.set(q.t,q.s,1,q.y||9);this.u.uPatA.value.setRGB(...q.a,THREE.LinearSRGBColorSpace);this.u.uPatB.value.setRGB(...q.b,THREE.LinearSRGBColorSpace);}
    const g=meta.geo.body; this.mat=bodyMaterial(this.u); this.mesh=new THREE.SkinnedMesh(g,this.mat); this.mesh.frustumCulled=false; this.root.add(this.mesh); this.root.updateMatrixWorld(true); this.skel=new THREE.Skeleton(this.bones); this.mesh.bind(this.skel,new THREE.Matrix4()); this.mesh.userData.depthMat=new THREE.ShaderMaterial({uniforms:this.du,vertexShader:DEPTH_VERT,fragmentShader:DEPTH_FRAG,side:THREE.DoubleSide}); this.mesh.layers.enable(1);
    // face group lives in bind space, driven by the head bone
    this.face=new THREE.Group(); this.face.matrixAutoUpdate=false; this.root.add(this.face); this.irr={value:new THREE.Color(1.15,.95,.82)};
    this.eyes=[]; const er=F.er*this.S;
    for(const s of[-1,1]){ const e=new THREE.Group(); e.position.set(H.x+s*F.eye[0]*this.S,H.y+F.eye[1]*this.S,H.z+(F.eye[2]-.0035)*this.S); this.face.add(e);
      const eu={...shared(),...this.du,uGaze:{value:V3(0,0,1)},uIris:{value:new THREE.Color(...F.iris)},uIrr:this.irr,uPupil:{value:.24},uIrisR:{value:Math.asin(F.pr*1.02)},uLidU:{value:.6},uBlood:{value:.1}};
      const ball=new THREE.Mesh(new THREE.SphereGeometry(er,28,20),new THREE.ShaderMaterial({uniforms:eu,vertexShader:FVERT,fragmentShader:EYE_FRAG})); e.add(ball);
      const lu={...shared(),...this.du,uCol:{value:meta.lidc?new THREE.Color().setRGB(...meta.lidc,THREE.LinearSRGBColorSpace):new THREE.Color(...F.lidcol)},uIrr:meta.lidc?{value:new THREE.Color(1,1,1)}:this.irr,uU:{value:.6},uD:{value:.6},uTilt:{value:0},uArc:{value:0},uSide:{value:s},uLiner:{value:F.liner?1:0},uRed:this.u.uRed};
      const lid=new THREE.Mesh(new THREE.SphereGeometry(er*1.085,40,30),new THREE.ShaderMaterial({uniforms:lu,vertexShader:FVERT,fragmentShader:LID_FRAG,side:THREE.DoubleSide})); e.add(lid); this.eyes.push({g:e,eu,lu,s}); }
    if(F.shades) this.eyes.forEach(e=>e.g.visible=false);
    // brows
    this.brows=[]; for(const s of[-1,1]){ const geo=meta.geo['brow']; if(!geo) break; const bg=new THREE.Group(); const bc=meta.browc; bg.position.set(s*bc[0],bc[1],bc[2]); const m=new THREE.Mesh(geo,new THREE.ShaderMaterial({uniforms:{...shared(),...this.du,uCol:{value:new THREE.Color(...F.browcol)},uIrr:this.irr},vertexShader:FVERT.replace('normalize(position)','position*60.'),fragmentShader:HAIR_FRAG,side:THREE.DoubleSide})); m.scale.x=s; bg.add(m); this.face.add(bg); this.brows.push({g:bg,s,p:bg.position.clone()}); }
    // mouth plate
    { const m=meta.mouth,nx=m.nx,ny=m.ny,P=new Float32Array(m.p),N=new Float32Array(m.n),U=new Float32Array(nx*ny*2); for(let i=0;i<nx*ny;i++){U[2*i]=P[3*i]-H.x;U[2*i+1]=P[3*i+1]-m.cy;} const ix=[]; for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const a=j*nx+i;ix.push(a,a+nx,a+1,a+1,a+nx,a+nx+1);} const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.BufferAttribute(P,3));geo.setAttribute('normal',new THREE.BufferAttribute(N,3));geo.setAttribute('muv',new THREE.BufferAttribute(U,2));geo.setIndex(ix);
      this.mu={...shared(),...this.du,uA:{value:new THREE.Vector4(.03,0,0,0)},uB:{value:new THREE.Vector4(0,0,0,0)},uLip:{value:new THREE.Color(...F.lip)},uIrr:this.irr,uRaw:{value:0},uOld:{value:F.oldmouth?1:0}}; this.mouth=new THREE.Mesh(geo,new THREE.ShaderMaterial({uniforms:this.mu,vertexShader:MVERT,fragmentShader:MOUTH_FRAG,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,side:THREE.DoubleSide})); this.mouth.renderOrder=2; this.face.add(this.mouth); }
    // accessories
    if(meta.geo.lens){ const g=this.shades=new THREE.Group(); const piv=V3(0,H.y+.01,H.z+.02); g.position.copy(piv); const add=(geo,mat)=>{const m=new THREE.Mesh(geo,mat);m.position.copy(piv).negate();g.add(m);return m;}; this.glint={value:0};
      add(meta.geo.lens,new THREE.ShaderMaterial({uniforms:{...shared(),...this.du,uGlint:this.glint,uMetal:{value:0},uTint:{value:new THREE.Color(.012,.010,.012)}},vertexShader:FVERT,fragmentShader:GLASS_FRAG})); add(meta.geo.frame,new THREE.ShaderMaterial({uniforms:{...shared(),...this.du,uGlint:{value:0},uMetal:{value:1},uTint:{value:new THREE.Color().setRGB(.62,.33,.06,THREE.LinearSRGBColorSpace)}},vertexShader:FVERT,fragmentShader:GLASS_FRAG})); g.userData.p=piv.clone(); this.face.add(g); this.slip=new Spring(0,2.4,.45); }
    if(F.pick){ const g=this.pick=new THREE.Group(); const m=new THREE.Mesh(new THREE.CylinderGeometry(.0016,.0011,.085,8).rotateX(Math.PI/2).translate(0,0,.034),new THREE.ShaderMaterial({uniforms:{...shared(),...this.du,uCol:{value:new THREE.Color(.62,.40,.18)},uIrr:this.irr},vertexShader:FVERT,fragmentShader:HAIR_FRAG})); g.add(m); const mm=meta.mouth; g.position.set(H.x-.026*this.S,mm.cy+.001,H.z+.112*this.S); this.face.add(g); this.pickA=new Spring(.1,3.4,.35); }
    if(F.bubble){ const m=this.bub=new THREE.Mesh(new THREE.SphereGeometry(1,28,20),new THREE.ShaderMaterial({uniforms:{...shared(),...this.du},vertexShader:FVERT,fragmentShader:`${GLSL_COMMON} centroid varying vec3 vL,vN,vW; void main(){ vec3 N=normalize(vN),V=normalize(cameraPosition-vW); float f=1.-max(dot(N,V),0.); vec3 H=normalize(normalize(uKeyPos-vW)+V); vec3 c=mix(vec3(.55,.80,.85),vec3(.95,.98,1.),f)*uDim; float s=pow(max(dot(N,H),0.),180.)*3.+pow(max(dot(N,normalize(vec3(-.5,.3,.8))),0.),60.)*.5; gl_FragColor=vec4(c+s,clamp(.10+.62*pow(f,2.)+s,0.,1.)); }`,transparent:true,depthWrite:false})); m.renderOrder=5; m.visible=false; this.face.add(m); this.bubR=0; this.bubP=V3(H.x+.016*this.S,H.y+F.bubble[1]*this.S,H.z+F.bubble[2]*this.S); }
    this.root.traverse(m=>{ if(m.isMesh){ const sh=m===this.mesh; m.layers.set(2); if(sh)m.layers.enable(1); } }); // people do not show in the fog
    // state
    this.ex={lid:F.lid,lidD:.5,tilt:F.tilt,arc:0,brow:0,browA:0,browX:0,mw:.8,mu:0,md:0,mc:0,ma:0,tt:0,tb:0,tg:0,jaw:0,pupil:.24,red:0,blood:.1,gx:0,gy:0}; this.exT={...this.ex}; this.exK=14;
    this.P={pos:V3(),hip:V3(),spine:V3(),chest:V3(),neck:V3(),head:V3(),headS:V3(1,1,1),bellyS:0,pecL:V3(),pecR:V3(),hands:[{p:V3(),pole:V3(-1,-.2,-.4),rot:V3(),tw:0,space:'root'},{p:V3(),pole:V3(1,-.2,-.4),rot:V3(),tw:0,space:'root'}]};
    this.arms=['L','R'].map((n,i)=>{const a=this.B['uarm'+n],b=this.B['farm'+n],h=this.B['hand'+n];const d1=this.bind[b].clone().sub(this.bind[a]),d2=this.bind[h].clone().sub(this.bind[b]);return{a,b,h,l1:d1.length(),l2:d2.length(),d1:d1.normalize(),d2:d2.normalize()};});
    this.jig={belly:new Spring(0,3.2,.16),bx:new Spring(0,3.0,.16),pecL:new Spring(0,4.2,.18),pecR:new Spring(0,4.2,.18)}; this.prev=V3(); this.pv=V3(); this.inv=this.bones.map(()=>new THREE.Matrix4()); this.skinM=this.bones.map(()=>new THREE.Matrix4()); this.t=0; this.blinkT=2; this.blink=0; return this; }
  setDecal(tex,rect,mode=1){ this.u.uDecal.value=tex; this.u.uDecalR.value.set(...rect); this.u.uDecalOn.value=mode; this.u.uSkinA.value.setRGB(...this.meta.skinA,THREE.LinearSRGBColorSpace); }
  setExpr(e,k){ Object.assign(this.exT,e); if(k)this.exK=k; }
  headWorld(out=V3()){ return out.copy(this.H).applyMatrix4(this.skinM[this.B.head]); }
  toWorld(p,bone='chest',out=V3()){ return out.copy(p).applyMatrix4(this.skinM[this.B[bone]]); }
  update(dt){ this.t+=dt; const P=this.P,B=this.B,bn=this.bones,rp=this.restPos,F=this.F; const set=(n,e)=>bn[B[n]].rotation.set(e.x,e.y,e.z,'YXZ');
    this.root.position.copy(P.pos); set('hip',P.hip);set('spine',P.spine);set('chest',P.chest);set('neck',P.neck);set('head',P.head); bn[B.head].scale.copy(P.headS);
    // secondary motion
    const v=V3().subVectors(P.pos,this.prev); this.prev.copy(P.pos); const chX=P.pos.x+ -Math.sin(P.hip.z+P.spine.z)*.3, chV=(chX-(this._cx??chX))/Math.max(dt,.001); this._cx=chX; const ax=clamp((chV-(this._cv??chV))/Math.max(dt,.001),-30,30); this._cv=chV; this._cy=this._cy??0; const J=this.jig; J.bx.v-=ax*dt*.35; J.belly.step(dt);J.bx.step(dt);J.pecL.step(dt);J.pecR.step(dt);
    bn[B.belly].position.copy(rp[B.belly]).add(V3(clamp(J.bx.x,-.03,.03),clamp(J.belly.x,-.04,.04),0)); const bs=1+P.bellyS+clamp(J.belly.x,-.04,.04)*1.2; bn[B.belly].scale.set(bs,1,1+P.bellyS*1.6);
    bn[B.pecL].position.copy(rp[B.pecL]).add(P.pecL).add(V3(clamp(J.bx.x*.7,-.02,.02),clamp(J.pecL.x,-.03,.03),0)); bn[B.pecR].position.copy(rp[B.pecR]).add(P.pecR).add(V3(clamp(J.bx.x*.7,-.02,.02),clamp(J.pecR.x,-.03,.03),0));
    this.root.updateMatrixWorld(true);
    // two-bone IK, hands
    const rootQ=new THREE.Quaternion(); for(let i=0;i<2;i++){ const A=this.arms[i],h=P.hands[i]; const S=V3().setFromMatrixPosition(bn[A.a].matrixWorld); const T=h.p.clone(); if(h.space==='root')T.add(this.root.position); else if(h.space!=='world')T.applyMatrix4(V3b(this.bones[B[h.space]],this.bind[B[h.space]])); const D=T.clone().sub(S); let L=D.length(); const mx=(A.l1+A.l2)*.9995; if(L>mx){D.multiplyScalar(mx/L);L=mx;} const mn=Math.abs(A.l1-A.l2)+.02; if(L<mn)L=mn; const dir=D.normalize(); const ca=clamp((A.l1*A.l1+L*L-A.l2*A.l2)/(2*A.l1*L),-1,1),sa=Math.sqrt(1-ca*ca); const pole=h.pole.clone(); pole.addScaledVector(dir,-pole.dot(dir)).normalize(); const d1=dir.clone().multiplyScalar(ca).addScaledVector(pole,sa); const E=S.clone().addScaledVector(d1,A.l1); const d2=S.clone().addScaledVector(dir,L).sub(E).normalize();
      const q1=new THREE.Quaternion().setFromUnitVectors(A.d1,d1), q2=new THREE.Quaternion().setFromUnitVectors(A.d2,d2); if(h.tw){const t=new THREE.Quaternion().setFromAxisAngle(d2,h.tw);q2.premultiply(t);} const pq=bn[B.chest].getWorldQuaternion(new THREE.Quaternion()).invert(); bn[A.a].quaternion.copy(pq.multiply(q1)); bn[A.b].quaternion.copy(q1.clone().invert().multiply(q2)); A.q2=q2; bn[A.h].rotation.set(h.rot.x,h.rot.y,h.rot.z,'XYZ'); if(h.wq){ bn[A.h].quaternion.copy(q2.clone().invert().multiply(h.wq)); } }
    this.root.updateMatrixWorld(true); for(let i=0;i<bn.length;i++){ this.skinM[i].multiplyMatrices(bn[i].matrixWorld,this.skel.boneInverses[i]); }
    this.face.matrix.multiplyMatrices(this.root.matrixWorld.clone().invert(),this.skinM[B.head]); this.face.matrixWorldNeedsUpdate=true; this.face.updateMatrixWorld(true);
    // expression
    const e=this.ex,x=this.exT,k=this.exK; for(const n in e) e[n]=damp(e[n],x[n],n==='lid'||n==='lidD'?k*1.6:k,dt); this.blinkT-=dt; if(this.blinkT<0){this.blinkT=1.6+Math.random()*3;this.blink=1;} this.blink=Math.max(0,this.blink-dt*7); const bl=1-Math.sin(clamp(this.blink)*Math.PI)*(e.lid>.15?1:0);
    for(const E of this.eyes){ E.lu.uU.value=e.lid*bl; E.lu.uD.value=e.lidD*lerp(.35,1,bl); E.lu.uTilt.value=e.tilt*.0175; E.lu.uArc.value=e.arc; E.eu.uLidU.value=lerp(-.12,1.25,e.lid*bl)-.1; E.eu.uGaze.value.set(e.gx+E.s*-.06,e.gy,1).normalize(); E.eu.uPupil.value=Math.asin(clamp(F.pr*e.pupil/.42*.8,0,.95)); E.eu.uBlood.value=e.blood; }
    for(const b of this.brows){ b.g.position.set(b.p.x+b.s*e.browX*.01,b.p.y+e.brow*.016,b.p.z+Math.max(0,e.brow)*-.002+Math.max(0,-e.brow)*.003); b.g.rotation.z=b.s*e.browA*-.0175; }
    if(this.shades){ const y=this.slip.step(dt); this.shades.position.copy(this.shades.userData.p).add(V3(0,-y*.052,y*.020)); this.shades.rotation.x=y*.22; for(const E of this.eyes) E.g.visible=y>.30; }
    if(this.pick){ const a=this.pickA.step(dt); this.pick.rotation.set(-a,-.55,0); this.pick.position.y=this.meta.mouth.cy+.001-(this.du.uJaw.value.y)*.35; }
    if(this.bub){ const r=this.bubR; this.bub.visible=r>.002; this.bub.scale.setScalar(Math.max(r,.001)); this.bub.position.copy(this.bubP).add(V3(r*.55,-r*.62,r*.72)); }
    const S=this.S,tk=this.tkx=damp(this.tkx||0,this.talk||0,34,dt),mw=F.mouth[2]*S*e.mw*(1-.10*tk),md=e.md+.0125*tk*(1-Math.min(.8,e.md/.03)); this.mu.uA.value.set(mw,(e.mu+.0030*tk)*S,md*S,e.mc); this.mu.uB.value.set(e.ma,Math.max(e.tt,.0045*tk)*S,e.tb*S,Math.max(e.tg,.34*Math.min(1,tk*1.6))); this.du.uJaw.value.y=(e.jaw+.0050*tk)*S+md*S*.55; this.u.uRed.value=e.red; }
  dist(p){ // signed distance from world point to the living body
    const pr=this.meta.sdf; for(let i=0;i<this.bones.length;i++) this.inv[i].copy(this.skinM[i]).invert(); const loc=this.inv.map(m=>p.clone().applyMatrix4(m)); let d=1e3,best=1e3,bb=0,tg=''; for(const q of pr){ const l=loc[q[1]]; const e=primD(q,l.x,l.y,l.z); if(e<best){best=e;bb=q[1];tg=q[20]||'';} const k=q[2]; if(d>900)d=e; else { const h=Math.max(k-Math.abs(d-e),0)/k; d=Math.min(d,e)-h*h*k*.25; } } return {d,bone:this.meta.bones[bb][0],tag:tg}; }
}
function V3b(bone,bind){ return new THREE.Matrix4().multiplyMatrices(bone.matrixWorld,new THREE.Matrix4().makeTranslation(-bind.x,-bind.y,-bind.z)); }
