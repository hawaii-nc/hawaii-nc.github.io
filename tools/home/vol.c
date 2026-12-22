/* Mist, low cloud, sun shafts and lamp glow, marched through the rendered depth.  gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC vol.c -o vol.so -lm */
#include <math.h>
#include <stdlib.h>
typedef struct { float cam[3], r[3], u[3], f[3]; float tx, ty; float sun[3]; float door; float night; float haze, mist, cloud, dust, falls; float t; float suncol[3], amb[3], lampk; int inside; float fallp[24]; int nf; float gx0, gy0, gc; int gw, gh; } P;
static inline float hsh(int x,int y,int z){unsigned n=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u;n=(n^(n>>13))*1274126177u;n^=n>>16;return (n&0xffffff)*(1.f/16777215.f);}
static inline float vn(float x,float y,float z){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=fx,j=fy,k=fz;float a=x-fx,b=y-fy,c=z-fz;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
#define L(p,q,t) ((p)+((q)-(p))*(t))
 return L(L(L(hsh(i,j,k),hsh(i+1,j,k),a),L(hsh(i,j+1,k),hsh(i+1,j+1,k),a),b),L(L(hsh(i,j,k+1),hsh(i+1,j,k+1),a),L(hsh(i,j+1,k+1),hsh(i+1,j+1,k+1),a),b),c);}
static float fbm(float x,float y,float z,int o){float s=0,a=.5f,t=0;for(int i=0;i<o;i++){s+=a*vn(x,y,z);t+=a;a*=.5f;x=x*2.03f+11.3f;y=y*2.03f+3.1f;z=z*2.03f+7.7f;}return s/t;}
static inline float ss(float a,float b,float v){v=(v-a)/(b-a);v=v<0?0:v>1?1:v;return v*v*(3-2*v);}
static inline float samp(const float*g,const P*p,float x,float y){float u=(x-p->gx0)/p->gc,v=(y-p->gy0)/p->gc;if(u<0)u=0;if(v<0)v=0;if(u>p->gw-1.01f)u=p->gw-1.01f;if(v>p->gh-1.01f)v=p->gh-1.01f;int i=u,j=v;float a=u-i,b=v-j;const float*q=g+j*p->gw+i;return L(L(q[0],q[1],a),L(q[p->gw],q[p->gw+1],a),b);}
/* density outside; gz = ground height, returned in two parts */
static float dens(const P*p,const float*G,float x,float y,float z,int o){
  float gz=samp(G,p,x,y),h=z-gz;if(h<-2)return 0;float d=p->haze*.00042f*expf(-(z+16)/75.f);
  if(p->mist>0){float n=fbm(x/38.f+p->t*.15f,y/52.f,z/11.f,o),lay=expf(-powf(fmaxf(h-1.5f,0)/6.5f,1.35f));float reg=ss(30,95,y)*(1-.55f*ss(420,560,y));d+=p->mist*.030f*lay*reg*ss(.40f,.78f,n);}
  if(p->cloud>0&&z>14){float n=fbm(x/64.f+p->t*.2f,y/64.f,z/30.f,o);float side=ss(26,-75,x)+.8f*ss(70,190,x);float far=ss(110,300,y);float band=ss(22,58,z)*(1-ss(92,150,z));float near=expf(-powf(fmaxf(h,0)/46.f,2));d+=p->cloud*.040f*band*(side*.55f+.6f*far)*near*ss(.50f,.74f,n);}
  for(int i=0;i<p->nf;i++){const float*q=p->fallp+4*i;float dx=x-q[0]-6,dy=y-q[1],r2=(dx*dx+dy*dy)/90.f;if(r2<9){float zz=z-q[2];d+=p->falls*.07f*expf(-r2)*expf(-powf(fmaxf(zz,0)/13.f,1.2f))*(.35f+1.3f*fbm(x/7.f,y/7.f,z/6.f,3));}}
  return d;}
static float cloudgobo(const P*p,float x,float y,float z){ /* breaks in the cloud far above: light arrives in shafts */
  float k=(140-z)/p->sun[2];float a=x+p->sun[0]*k,b=y+p->sun[1]*k;float n=fbm(a/34.f,b/150.f,1.7f,3);return .10f+1.1f*ss(.40f,.60f,n);}
void march(const P*p,const float*depth,int W,int H,const float*G,const float*S,float*out){
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  float sx=((i+.5f)/W*2-1)*p->tx,sy=(1-(j+.5f)/H*2)*p->ty,D[3];float z=depth[j*W+i];for(int k=0;k<3;k++)D[k]=p->f[k]+p->r[k]*sx+p->u[k]*sy;float ln=sqrtf(D[0]*D[0]+D[1]*D[1]+D[2]*D[2]);for(int k=0;k<3;k++)D[k]/=ln;float far=z>1e8?5200.f:z*ln;if(far>5200)far=5200;
  float T=1,C[3]={0,0,0};float ct=D[0]*p->sun[0]+D[1]*p->sun[1]+D[2]*p->sun[2];
  float hg(float g){return (1-g*g)/powf(1+g*g-2*g*ct,1.5f)*.0796f;}
  float ph=.62f*hg(.62f)+.30f*hg(.12f)+.08f*hg(.88f),phd=.55f*hg(.55f)+.45f*hg(0);float jit=hsh(i,j,91);
  /* the room: dust lit by the sun through the doorway, and a glow round each lamp */
  float t0=0;
  if(p->inside){int N=56;float e=far;if(D[1]>1e-4f){float q=(2.4f-p->cam[1])/D[1];if(q<e)e=q;}if(e<0)e=0;if(e>9)e=9;float dt=e/N;
   for(int n=0;n<N;n++){float t=(n+jit)*dt,x=p->cam[0]+D[0]*t,y=p->cam[1]+D[1]*t,zz=p->cam[2]+D[2]*t;float d=p->dust*(.55f+.9f*fbm(x*1.6f,y*1.6f,zz*1.6f+p->t*.4f,3));float lit=0;
     if(p->door>.01f){float k=(2.44f-y)/p->sun[1],a=x+p->sun[0]*k,c=zz+p->sun[2]*k;float hx=.45f+.90f*cosf(p->door)*(p->door<1.57f?1:0);float lo=p->door<1.57f?hx:.45f;/* the leaf shades everything on its hinge side */
       float soft=.012f+.012f*k;lit=ss(lo-soft,lo+soft,a)*ss(1.35f+soft,1.35f-soft,a)*ss(2.05f+soft,2.05f-soft,c)*ss(0,soft,c);}
     float w=d*dt;for(int k=0;k<3;k++)C[k]+=T*w*(p->suncol[k]*lit*phd*12.566f*.085f);
     static const float LP[4][7]={{-.75f,2.02f,.34f,1.f,.45f,.14f,1.f},{2.05f,.555f,1.03f,1.f,.55f,.22f,.20f},{-1.42f,1.80f,1.40f,1.f,.55f,.22f,.17f},{.90f,2.40f,.02f,1.f,.7f,.42f,.06f}};
     for(int q=0;q<4;q++){float dx=x-LP[q][0],dy=y-LP[q][1],dz=zz-LP[q][2],r2=dx*dx+dy*dy+dz*dz+.02f;float v=p->lampk*LP[q][6]/r2*w;if(q==3)v*=(1-p->door)>0?(1-p->door):0;for(int k=0;k<3;k++)C[k]+=T*v*LP[q][3+k];}
     T*=expf(-w*.35f);}
   t0=e;}
  if(far>t0+.5f&&(!p->inside||(D[1]>0&&p->door>.01f))){int N=84;float a0=t0+1.f,b0=far+1.f,lr=logf(b0/a0);float tp=t0;
   for(int n=0;n<N&&T>.004f;n++){float t=a0*expf(lr*(n+jit)/N)-1.f,t2=a0*expf(lr*(n+1)/N)-1.f,dt=t2-tp;tp=t2;if(dt<=0)continue;float x=p->cam[0]+D[0]*t,y=p->cam[1]+D[1]*t,zz=p->cam[2]+D[2]*t;if(zz>420||zz<-17)continue;
     float d=dens(p,G,x,y,zz,4);if(d<1e-7f)continue;float sh=samp(S,p,x,y),lit=ss(-1.2f,1.2f+.004f*t,zz-sh)*cloudgobo(p,x,y,zz);
     float od=0;if(d>.002f&&lit>.01f)for(int q=0;q<4;q++){float s=5+q*9.f;od+=dens(p,G,x+p->sun[0]*s,y+p->sun[1]*s,zz+p->sun[2]*s,3)*9.f;}
     float sl=lit*(expf(-od)*.8f+.2f*expf(-od*.25f)),tr=expf(-d*dt),w=T*(1-tr);float up=.55f+.45f*ss(-10,80,zz);
     for(int k=0;k<3;k++)C[k]+=w*(p->suncol[k]*sl*ph*12.566f*.25f+p->amb[k]*up);T*=tr;}
  }
  float*o=out+4*(j*W+i);o[0]=C[0];o[1]=C[1];o[2]=C[2];o[3]=T;}
}
