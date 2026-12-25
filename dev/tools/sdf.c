// SDF evaluator: gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC sdf.c -o libsdf.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int type, op; float k; float R[9]; float t[3]; float p[8]; } Prim;
static inline float len3(float x,float y,float z){return sqrtf(x*x+y*y+z*z);}
static inline float fmaxf2(float a,float b){return a>b?a:b;}
static inline float fminf2(float a,float b){return a<b?a:b;}
static inline float clamp(float x,float a,float b){return x<a?a:(x>b?b:x);}
static float prim(const Prim*q,float X,float Y,float Z){
  float dx=X-q->t[0],dy=Y-q->t[1],dz=Z-q->t[2];
  float x=q->R[0]*dx+q->R[1]*dy+q->R[2]*dz;
  float y=q->R[3]*dx+q->R[4]*dy+q->R[5]*dz;
  float z=q->R[6]*dx+q->R[7]*dy+q->R[8]*dz;
  const float*p=q->p;
  switch(q->type){
  case 0:{ // ellipsoid
    float a=x/p[0],b=y/p[1],c=z/p[2];
    float k0=len3(a,b,c); float k1=len3(a/p[0],b/p[1],c/p[2]);
    if(k1<1e-9f) return -fminf2(p[0],fminf2(p[1],p[2]));
    return k0*(k0-1.f)/k1; }
  case 1:{ // round cone along +y, length h=p[0], r1=p[1], r2=p[2], xz scale p[3],p[4]
    float sx=p[3],sz=p[4]; float qx=x/sx,qz=z/sz; float ms=fminf2(sx,sz); 
    float h=p[0],r1=p[1],r2=p[2];
    float b=(r1-r2)/h; b=clamp(b,-0.999f,0.999f); float a=sqrtf(1-b*b);
    float qr=sqrtf(qx*qx+qz*qz);
    float kk=-b*qr+a*y; float d;
    if(kk<0) d=sqrtf(qr*qr+y*y)-r1;
    else if(kk>a*h) d=sqrtf(qr*qr+(y-h)*(y-h))-r2;
    else d=qr*a+y*b-r1;
    return d*(d<0?1.f:1.f)*(ms<1.f?ms:1.f); }
  case 2:{ // round box
    float r=p[3]; float ax=fabsf(x)-p[0]+r,ay=fabsf(y)-p[1]+r,az=fabsf(z)-p[2]+r;
    float o=len3(fmaxf2(ax,0),fmaxf2(ay,0),fmaxf2(az,0));
    return o+fminf2(fmaxf2(ax,fmaxf2(ay,az)),0)-r; }
  case 3:{ // torus in xz plane, scale z p[2]
    float qz=z/p[2]; float rr=sqrtf(x*x+qz*qz)-p[0]; return (sqrtf(rr*rr+y*y)-p[1])*fminf2(1.f,p[2]); }
  case 4:{ // rounded cylinder along y: R=p0, half h=p1, round=p2, xz scale p3,p4
    float qx=x/p[3],qz=z/p[4]; float r=p[2];
    float a=sqrtf(qx*qx+qz*qz)-p[0]+r,b=fabsf(y)-p[1]+r;
    float o=sqrtf(fmaxf2(a,0)*fmaxf2(a,0)+fmaxf2(b,0)*fmaxf2(b,0));
    return (o+fminf2(fmaxf2(a,b),0)-r)*fminf2(1.f,fminf2(p[3],p[4])); }
  case 5:{ // superellipsoid power p[3]
    float e=p[3]; float a=fabsf(x/p[0]),b=fabsf(y/p[1]),c=fabsf(z/p[2]);
    float s=powf(powf(a,e)+powf(b,e)+powf(c,e),1.f/e); float m=fminf2(p[0],fminf2(p[1],p[2]));
    float l=len3(x,y,z); if(s<1e-6f) return -m; return (s-1.f)*l/s; }
  case 6:{ // half-space plane y<0 inside
    return y; }
  }
  return 1e9f;
}
static inline float smin(float a,float b,float k){ if(k<=0) return fminf2(a,b); float h=fmaxf2(k-fabsf(a-b),0)/k; return fminf2(a,b)-h*h*k*0.25f; }
static inline float smax(float a,float b,float k){ return -smin(-a,-b,k); }
static float evalp(const Prim*q,int n,float x,float y,float z){
  float d=1e9f; int i;
  for(i=0;i<n;i++){ float e=prim(q+i,x,y,z);
    switch(q[i].op){ case 0: d=(d>1e8f)?e:smin(d,e,q[i].k); break; case 1: d=smax(d,-e,q[i].k); break; case 2: d=smax(d,e,q[i].k); break;
      case 3: { // groove: carve where near surface of e
        float g=fabsf(e); d=smax(d,-(g-q[i].p[7]),q[i].k); } break; } }
  return d; }
void eval_points(const Prim*q,int n,const float*P,int np,float*out){
  #pragma omp parallel for schedule(static,2048)
  for(int i=0;i<np;i++) out[i]=evalp(q,n,P[3*i],P[3*i+1],P[3*i+2]); }
void eval_each(const Prim*q,int n,const float*P,int np,float*out){ // np*n
  #pragma omp parallel for schedule(static,1024)
  for(int i=0;i<np;i++) for(int j=0;j<n;j++) out[(size_t)i*n+j]=prim(q+j,P[3*i],P[3*i+1],P[3*i+2]); }
void eval_grid(const Prim*q,int n,const float*o,float h,int nx,int ny,int nz,float*out){
  const int B=8;
  #pragma omp parallel for collapse(2) schedule(dynamic,4)
  for(int bx=0;bx<nx;bx+=B) for(int by=0;by<ny;by+=B) for(int bz=0;bz<nz;bz+=B){
    float cx=o[0]+(bx+3.5f)*h,cy=o[1]+(by+3.5f)*h,cz=o[2]+(bz+3.5f)*h;
    float dc=evalp(q,n,cx,cy,cz); int far_=fabsf(dc)>h*B*1.6f;
    for(int i=bx;i<bx+B&&i<nx;i++) for(int j=by;j<by+B&&j<ny;j++) for(int k=bz;k<bz+B&&k<nz;k++)
      out[((size_t)i*ny+j)*nz+k]=far_?dc:evalp(q,n,o[0]+i*h,o[1]+j*h,o[2]+k*h);
  } }
void grad(const Prim*q,int n,const float*P,int np,float e,float*out){
  #pragma omp parallel for schedule(static,1024)
  for(int i=0;i<np;i++){ float x=P[3*i],y=P[3*i+1],z=P[3*i+2];
    float gx=evalp(q,n,x+e,y,z)-evalp(q,n,x-e,y,z),gy=evalp(q,n,x,y+e,z)-evalp(q,n,x,y-e,z),gz=evalp(q,n,x,y,z+e)-evalp(q,n,x,y,z-e);
    float l=len3(gx,gy,gz)+1e-12f; out[3*i]=gx/l;out[3*i+1]=gy/l;out[3*i+2]=gz/l; } }
