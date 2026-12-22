// Far scene renderer for "First Light": the giant, its rings, the ocean moon and the two suns, in one physically based pass.
// Everything within a few kilometres of the camera (ships, ice) is Blender's job; this supplies what is behind it and the light that falls on it.
//   g++ -O3 -march=native -ffast-math -fopenmp far.cpp -o far      then      far job.txt
// Unit = one planet radius (60,000 km). z is the ring normal. Output is raw float32, see main().
// - planet: oblate, cloud map from flow.py/advect.cpp, single scattering haze with real shadowing, ringshine on the night side, ring shadows
// - rings: classic single-scattering layer, lit and unlit side, forward-scattering dust, planet shadow with penumbra, detail down to metres
// - moon: ocean with glints from both suns, clouds with relief and shadow, thin air
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <map>
#include <fstream>
#include <sstream>
#include <algorithm>
#include <cstdint>
using namespace std;
typedef double D;
struct V{D x,y,z;V(D a=0):x(a),y(a),z(a){}V(D a,D b,D c):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}static inline V operator*(V a,D s){return{a.x*s,a.y*s,a.z*s};}
static inline D dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline D len(V a){return sqrt(dot(a,a));}static inline V nrm(V a){return a*(1/len(a));}static inline V vexp(V a){return{exp(-a.x),exp(-a.y),exp(-a.z)};}
static inline D cl(D v,D a=0,D b=1){return v<a?a:v>b?b:v;}static inline D sm(D a,D b,D v){v=cl((v-a)/(b-a));return v*v*(3-2*v);}static inline D mix(D a,D b,D t){return a+(b-a)*t;}static inline V mix(V a,V b,D t){return a*(1-t)+b*t;}
struct Rng{uint64_t s;D qa=0,qb=0;/* low-discrepancy pair for the sun's disc, one per pixel sample */Rng(uint64_t k):s(k*0x9E3779B97F4A7C15ull+0x1234567){}D operator()(){s^=s<<13;s^=s>>7;s^=s<<17;return (s*0x2545F4914F6CDD1Dull>>11)*(1.0/9007199254740992.0);}};
const D PI=M_PI;

struct Tex{int w=0,h=0,c=0;vector<float>d;void load(string p,int W,int H,int C){w=W;h=H;c=C;d.resize((size_t)W*H*C);FILE*f=fopen(p.c_str(),"rb");if(!f){fprintf(stderr,"no %s\n",p.c_str());exit(1);}vector<uint16_t>b(d.size());if(fread(b.data(),2,b.size(),f)!=b.size())exit(2);fclose(f);for(size_t i=0;i<b.size();i++)d[i]=b[i]/65535.f;}
  V at(D u,D v)const{D X=u*w-.5,Y=v*h-.5;D fx=floor(X),fy=floor(Y);D p=X-fx,q=Y-fy;int x0=((long)fx%w+w)%w,x1=(x0+1)%w,y0=min(max((int)fy,0),h-1),y1=min(y0+1,h-1);V r;D*o=&r.x;for(int k=0;k<c&&k<3;k++){auto g=[&](int y,int x){return (D)d[((size_t)y*w+x)*c+k];};o[k]=(g(y0,x0)*(1-p)+g(y0,x1)*p)*(1-q)+(g(y1,x0)*(1-p)+g(y1,x1)*p)*q;}return r;}};

// ---- job ----
map<string,vector<D>>J;map<string,string>JS;D jd(string k,D v,int i=0){auto f=J.find(k);return f==J.end()||(int)f->second.size()<=i?v:f->second[i];}V jv(string k,V v){return{jd(k,v.x,0),jd(k,v.y,1),jd(k,v.z,2)};}
struct Sun{V d,col;D rad;V t,b;V sample(D u,D v)const{D r=rad*sqrt(u),a=2*PI*v;return nrm(d+t*(r*cos(a))+b*(r*sin(a)));}};
Sun S[2];int NS=2;
const D OBL=0.935;                 // polar flattening of the giant
V M;D RM;                          // moon
Tex planet,cloud;D LON0,MLON0;

// ---- air: exponential layers with Schueler's Chapman approximation for the path to the sun ----
struct Air{D R;D H[2];V beta[2];D top,g,det,detH;
  static D ch(D X,D c){D k=sqrt(1.5707963*X);if(c>=0)return k/((k-1)*c+1);D x0=sqrt(max(0.,1-c*c))*X,k0=sqrt(1.5707963*x0);return 2*k0*exp(min(600.,X-x0))-k/(1-(k-1)*c);}
  V sun(V p,V l)const{D r=len(p),mu=dot(p,l)/r;D tg=r*sqrt(max(0.,1-mu*mu));if(mu<0&&tg<R)return V(0);V od(0);for(int i=0;i<2;i++)od=od+beta[i]*(H[i]*exp(-(r-R)/H[i])*ch(r/H[i],mu));return vexp(od);}
  D dens(int i,D h)const{return exp(-h/H[i]);}
};
Air AP,AM;
static inline D hg(D c,D g){return (1-g*g)/(4*PI*pow(1+g*g-2*g*c,1.5));}
static inline D ray(D c){return 3/(16*PI)*(1+c*c);}
static bool sph(V o,V d,D R,D&a,D&b){D B=dot(o,d),C=dot(o,o)-R*R,q=B*B-C;if(q<0)return false;q=sqrt(q);a=-B-q;b=-B+q;return b>0;}

// ---- rings ----
D RI,RO;int RN;vector<vector<float>>RT;/* mips of tau,tint,dust */
void ringLoad(string p,int n){RN=n;FILE*f=fopen(p.c_str(),"rb");if(!f)exit(3);vector<float>a((size_t)n*3);if(fread(a.data(),4,a.size(),f)!=a.size())exit(4);fclose(f);RT.push_back(a);while(n>64){vector<float>b((size_t)n/2*3);for(int i=0;i<n/2;i++)for(int k=0;k<3;k++)b[i*3+k]=.5f*(RT.back()[(2*i)*3+k]+RT.back()[(2*i+1)*3+k]);RT.push_back(b);n/=2;}}
static inline uint32_t hsh(int64_t x,int64_t y,uint32_t s){uint64_t h=(uint64_t)x*0x9E3779B97F4A7C15ull^(uint64_t)y*0xC2B2AE3D27D4EB4Full^((uint64_t)s<<32|s);h^=h>>29;h*=0xBF58476D1CE4E5B9ull;h^=h>>32;return (uint32_t)h;}
static D n1(D x,uint32_t s){D f=floor(x),t=x-f;t=t*t*(3-2*t);int64_t i=(int64_t)f;return mix(hsh(i,0,s)/4294967295.,hsh(i+1,0,s)/4294967295.,t)*2-1;}
static D n2(D x,D y,uint32_t s){D fx=floor(x),fy=floor(y),p=x-fx,q=y-fy;p=p*p*(3-2*p);q=q*q*(3-2*q);int64_t i=(int64_t)fx,j=(int64_t)fy;auto h=[&](int64_t a,int64_t b){return hsh(a,b,s)/4294967295.;};return mix(mix(h(i,j),h(i+1,j),p),mix(h(i,j+1),h(i+1,j+1),p),q)*2-1;}
void ringAt(D r,D foot,D*o){ // tau, tint, dust; foot = radial pixel footprint
  if(r<=RI||r>=RO){o[0]=o[1]=o[2]=0;return;}
  D tx=(RO-RI)/RN,l=cl(log2(max(foot/tx,1.)),0,(D)RT.size()-1.001);int m=(int)l;D fr=l-m;D v[2][3];for(int k=0;k<2;k++){int n=RN>>(m+k);D X=(r-RI)/(RO-RI)*n-.5;int i=(int)floor(X);D t=X-i;int a=min(max(i,0),n-1),b=min(max(i+1,0),n-1);const float*q=RT[m+k].data();for(int c=0;c<3;c++)v[k][c]=q[a*3+c]*(1-t)+q[b*3+c]*t;}
  for(int c=0;c<3;c++)o[c]=mix(v[0][c],v[1][c],fr);
  D km=r*60000;D a=0;for(D w=40;w>.0004;w*=.41){D k=cl(1.4-foot*60000/w*1.6);if(k<=0)break;a+=n1(km/w,(uint32_t)(w*1e6))*k*.30;}o[0]*=exp(a);
}
static D ringTau(D r){D o[3];ringAt(r,2e-5,o);return o[0];}
V ringTrans(V p,V l){ // light reaching p from l through the ring plane
  if(p.z*l.z>=0)return V(1);D t=-p.z/l.z;V q=p+l*t;D r=sqrt(q.x*q.x+q.y*q.y);if(r<RI||r>RO)return V(1);D T=exp(-ringTau(r)/max(1e-4,fabs(l.z)));return V(T);}
static inline V sq(V p){return{p.x,p.y,p.z/OBL};}
V planetTrans(V p,V l){V a=sq(p),b=nrm(sq(l));D t0,t1;if(!sph(a,b,1+AP.top,t0,t1))return V(1);if(t0>0)a=a+b*t0;return AP.sun(a,b);} // light reaching p past the giant, reddened by its air

struct Hit{V c,T;};
D ROFF=0,RCAM=2.6;/* holds the camera over one stretch of ring while it is close, so ringlets rushing past underneath do not flicker */
static inline D rHold(D r){return ROFF==0?r:r+ROFF*exp(-(r-RCAM)*(r-RCAM)/.0036);}
V ringDim,planetShine; // small fills
V ringRad(V p,V d,D foot,D&T,Rng&g){
  D r=sqrt(p.x*p.x+p.y*p.y),o[3];if(r<=RI||r>=RO){T=1;return V(0);}ringAt(rHold(r),foot,o);if(o[0]<1e-6){T=1;return V(0);}
  D mu=max(1e-5,fabs(d.z)),tau=o[0];T=exp(-tau/mu);V c(0);
  V tint=mix(V(.80,.72,.62),V(.93,.90,.85),o[1]);
  for(int s=0;s<NS;s++){V l=S[s].sample(g.qa,g.qb);V tr=planetTrans(p,l);if(tr.x<1e-5)continue;D m0=max(1e-4,fabs(l.z)),cs=dot(d,l);/* cos of scattering angle */D al=acos(cl(-cs,-1,1));
    D body=8/(3*PI)*(sin(al)+(PI-al)*cos(al))/(4*PI)*1.0;D ph=body*.62+(.20*hg(cs,.45)+.10*hg(cs,.80))*(1-o[2])+o[2]*(.55*hg(cs,.87)+.45*hg(cs,.6));
    bool same=(l.z*d.z)<0;D F=same?m0/(mu+m0)*(1-exp(-tau*(1/mu+1/m0))):(fabs(mu-m0)<1e-4?tau/m0*exp(-tau/m0):m0/(mu-m0)*(exp(-tau/mu)-exp(-tau/m0)));
    D ms=same?.055*(1-exp(-tau*1.5)):.030*tau*exp(-tau*.9); // light that has bounced more than once inside a thick belt
    c=c+S[s].col*tr*tint*(ph*F*PI+ms*m0*3);}
  c=c+tint*ringDim*(1-T);
  return c;
}

// ringshine on the giant, tabulated over latitude and longitude from the sun
const int LA=48,LO=96;V RSH[LA][LO];
void ringshine(){
  V l=S[0].d;D ls=atan2(l.y,l.x);
  #pragma omp parallel for schedule(dynamic)
  for(int a=0;a<LA;a++)for(int b=0;b<LO;b++){Rng g(a*1000+b+7);g.qa=.3;g.qb=.6;D la=((a+.5)/LA-.5)*PI,lo=ls+(b+.5)/LO*2*PI;V n(cos(la)*cos(lo),cos(la)*sin(lo),sin(la)),p(n.x,n.y,n.z*OBL);V E(0);const int N=2600;
    for(int i=0;i<N;i++){D r=RI+(RO-RI)*((i+g())/N),f=2*PI*g();V q(r*cos(f),r*sin(f),0),d=q-p;D L=len(d);d=d*(1/L);D c=dot(n,d);if(c<=0)continue;D T;V R=ringRad(q,d,.01,T,g);E=E+R*(c*fabs(d.z)/(L*L)*r*2*PI*(RO-RI)/N);}
    RSH[a][b]=E;}
}
V ringshineAt(V n){D ls=atan2(S[0].d.y,S[0].d.x),la=asin(cl(n.z,-1,1)),lo=atan2(n.y,n.x)-ls;D u=(lo/(2*PI)-floor(lo/(2*PI)))*LO-.5,v=(la/PI+.5)*LA-.5;int i=(int)floor(u),j=(int)floor(v);D p=u-i,q=v-j;auto G=[&](int y,int x){return RSH[min(max(y,0),LA-1)][(x+LO)%LO];};return (G(j,i)*(1-p)+G(j,i+1)*p)*(1-q)+(G(j+1,i)*(1-p)+G(j+1,i+1)*p)*q;}

// march the air between a and b (in the body's own sphere space); f = where samples crowd (surface or closest point)
void air(const Air&A,V o,V d,V vd,D t0,D t1,bool hit,V&C,V&T,Rng&g,const V*sh,const Sun*SS,const V*ld){
  D tm=hit?t1:cl(-dot(o,d),t0,t1);const int N=hit?16:18;V od(0);
  D ph[2][2];for(int s=0;s<NS;s++){D c=dot(vd,SS[s].d);ph[s][0]=ray(c);ph[s][1]=.72*hg(c,A.g)+.28*hg(c,.35);}
  auto seg=[&](D a,D b,bool rise){for(int i=0;i<N;i++){D u0=(D)i/N,u1=(D)(i+1)/N,u=(i+g())/N;D ta,tb,t;if(rise){ta=a+(b-a)*u0*u0;tb=a+(b-a)*u1*u1;t=a+(b-a)*u*u;}else{ta=b-(b-a)*(1-u0)*(1-u0);tb=b-(b-a)*(1-u1)*(1-u1);t=b-(b-a)*(1-u)*(1-u);}
      D dt=tb-ta;if(dt<=0)continue;V p=o+d*t;D h=max(0.,len(p)-A.R);D r0=A.dens(0,h),r1=A.dens(1,h);D det=A.det*exp(-pow((h-A.detH)/(A.H[1]*.55),2));V b0=A.beta[0]*r0,b1=A.beta[1]*(r1+det);V ex=b0+b1;V mid=od+ex*(dt*.5);V Tv=vexp(mid);
      for(int s=0;s<NS;s++){V l=ld[s];V tr=A.sun(p,l);if(tr.x+tr.y<1e-7)continue;V in=(b0*ph[s][0]+b1*ph[s][1])*SS[s].col*tr*sh[s];
        V amb=ex*SS[s].col*tr*sh[s]*(.055/(4*PI)*3); C=C+T*Tv*(in+amb)*(PI*dt);}
      od=od+ex*dt;}};
  if(!hit&&tm>t0)seg(t0,tm,false);else if(hit){seg(t0,t1,false);T=T*vexp(od);return;}
  seg(tm,t1,true);T=T*vexp(od);
}

bool planetHit(V o,V d,D&te,V&C,V&T,Rng&g){ // te = distance used for ordering
  V a=sq(o),bd=sq(d);D k=len(bd);V b=bd*(1/k);D t0,t1,s0,s1;if(!sph(a,b,1+AP.top,t0,t1))return false;t0=max(t0,0.);bool hit=sph(a,b,1,s0,s1)&&s0>0;D tE=hit?s0:t1;te=(hit?s0:cl(-dot(a,b),t0,t1))/k;
  V ls[2],sh[2],ref=a+b*(hit?s0:cl(-dot(a,b),t0,t1));V rp(ref.x,ref.y,ref.z*OBL);V lt[2];for(int s=0;s<NS;s++){lt[s]=S[s].sample(g.qa,g.qb);ls[s]=nrm(sq(lt[s]));sh[s]=ringTrans(rp,lt[s]);}
  C=V(0);T=V(1);air(AP,a,b,d,t0,tE,hit,C,T,g,sh,S,ls);
  if(hit){V n=a+b*s0;V nn=nrm(V(n.x,n.y,n.z/OBL));D la=asin(cl(n.z,-1,1)),lo=atan2(n.y,n.x)+LON0;V alb=planet.at(lo/(2*PI)-floor(lo/(2*PI)),.5+la/PI);
    D mu=max(.02,-dot(nn,d));V c(0);for(int s=0;s<NS;s++){D m0=dot(nn,lt[s]);D m=m0>0?m0:0;/* light seeps a little past the terminator through the cloud tops */D soft=.5*(m0+sqrt(m0*m0+.0016));V tr=AP.sun(n*(1+1e-4),ls[s]);if(m0<0)tr=V(0);D mk=pow(max(m,1e-6),.82)*pow(mu,-.18);c=c+S[s].col*alb*tr*sh[s]*mk+S[s].col*alb*V(.9,.55,.3)*(soft-max(m0,0.))*.35*sh[s];}
    c=c+mix(alb,V(dot(alb,V(.3,.6,.1))),.45)*V(.80,1.,1.28)*ringshineAt(nn)*.52;
    C=C+T*c;T=V(0);}
  return true;
}
bool moonHit(V o,V d,D&te,V&C,V&T,Rng&g){
  V a=(o-M)*(1/RM);D t0,t1,s0,s1;if(!sph(a,d,1+AM.top,t0,t1))return false;t0=max(t0,0.);bool hit=sph(a,d,1,s0,s1)&&s0>0;D tE=hit?s0:t1;te=(hit?s0:cl(-dot(a,d),t0,t1))*RM;
  V l[2],sh[2];for(int s=0;s<NS;s++){l[s]=S[s].sample(g.qa,g.qb);sh[s]=V(1);}
  C=V(0);T=V(1);air(AM,a,d,d,t0,tE,hit,C,T,g,sh,S,l);
  if(hit){V n=a+d*s0;static const V ax=nrm(V(.18,-.12,1)),bx=nrm(cross(ax,V(0,1,0))),by=cross(ax,bx);auto uv=[&](V q,D&u,D&v){D z=dot(q,ax),lo=atan2(dot(q,by),dot(q,bx))+MLON0;u=lo/(2*PI)-floor(lo/(2*PI));v=.5+asin(cl(z,-1,1))/PI;};
    D u,v;uv(n,u,v);V tc=cloud.at(u,v);D h=tc.x,cv=tc.y;V c(0);D mu=max(.03,-dot(n,d));
    for(int s=0;s<NS;s++){D m0=dot(n,l[s]);if(m0<-.02)continue;V tr=AM.sun(n*(1+1e-4),l[s]);V E=S[s].col*tr;
      V lt=l[s]-n*m0;D ll=len(lt);D shd=1,rel=0;if(ll>1e-3){lt=lt*(1/ll);D e=.0035;D u2,v2;uv(nrm(n+lt*e),u2,v2);D h2=cloud.at(u2,v2).x;uv(nrm(n+lt*(e*3)),u2,v2);D h3=cloud.at(u2,v2).x;rel=(h-h2)*1.6+(h-h3)*.7;D k=.5/max(.12,m0);shd=exp(-max(0.,h2-h)*k*2.2-max(0.,h3-h)*k*1.4);}
      D m=max(0.,m0);V H=nrm(l[s]-d);D nh=dot(n,H),lh=max(1e-3,dot(l[s],H));D F=.02+.98*pow(1-lh,5);D sg=.011,t2=(1-nh*nh)/(nh*nh);D Dn=exp(-t2/sg)/(PI*sg*nh*nh*nh*nh);D sm2=2/(1+sqrt(1+sg*2*(1-mu*mu)/(mu*mu)));D sm0=2/(1+sqrt(1+sg*2*(1-m*m)/max(1e-4,m*m)));D gl=m>0?F*Dn*sm2*sm0/(4*mu)/1.0:0;
      V sea=E*(V(.004,.013,.020)*m+V(gl*PI*.32));V cl_=E*V(.86,.87,.88)*(pow(m,.8)*cl(.86+rel,.25,1.35));c=c+mix(sea*shd,cl_*(.4+.6*shd),cv);}
    V pd=nrm(V(0)-M);D pm=max(0.,dot(n,pd)*.8+.2);c=c+planetShine*pm*mix(V(.02,.035,.045),V(.75),cv)*.30;
    C=C+T*c;T=V(0);}
  return true;
}

D NEAR0,NEAR1;// metres: the sheet hands over to real boulders inside this distance
struct Px{V c,s;D t;};
Px trace(V o,V d,V dx,V dy,Rng&g){
  struct E{D t;int k;V c,T;}e[3];int n=0;D te;V C,T;if(planetHit(o,d,te,C,T,g))e[n++]={te,0,C,T};if(moonHit(o,d,te,C,T,g))e[n++]={te,1,C,T};
  if(fabs(d.z)>1e-12){D t=-o.z/d.z;if(t>0){V p=o+d*t;D r=sqrt(p.x*p.x+p.y*p.y);if(r>RI&&r<RO){auto rr=[&](V q){D t2=fabs(q.z)>1e-13?-o.z/q.z:-1;if(t2<=0||t2>t*6)t2=t*3;V p2=o+q*t2;return sqrt(p2.x*p2.x+p2.y*p2.y);};D foot=max(fabs(rr(dx)-r),fabs(rr(dy)-r))*.7+1e-12;D Tr;V c=ringRad(p,d,foot,Tr,g);D m=t*6e7;D k=NEAR1>0?sm(NEAR0,NEAR1,m):1;
      if(m<4e6){// grain: clumps and single boulders too far to model, fading as they shrink below a pixel
        D fx=t*(len(dx-d));D gr=0;D X=p.x*6e7,Y=p.y*6e7;for(D w=9000;w>5;w*=.5){D q=cl(1.3-fx*6e7/w*1.1)*cl(1.5-foot*6e7/w*.9);if(q<=0)break;gr+=n2(X/w,Y/w,(uint32_t)(w*17))*q*(w>1500?.035:w>500?.09:.30);}c=c*exp(gr*1.25-.1);Tr=pow(Tr,exp(gr*.9));}
      e[n++]={t,2,c*k,V(1-(1-Tr)*k)};}}}
  sort(e,e+n,[](const E&a,const E&b){return a.t<b.t;});V c(0),t(1);for(int i=0;i<n;i++){c=c+t*e[i].c;t=t*e[i].T;}
  Px r;r.c=c;r.t=(t.x+t.y+t.z)/3;r.s=V(0);for(int s=0;s<NS;s++){D cs=dot(d,S[s].d);D a=len(cross(d,S[s].d));if(cs>0&&a<S[s].rad){D m=sqrt(max(0.,1-a*a/(S[s].rad*S[s].rad)));V ld(1-.45*(1-m),1-.62*(1-m),1-.78*(1-m));if(s==1)ld=V(1-.4*(1-m));r.s=r.s+t*S[s].col*ld*(1/(S[s].rad*S[s].rad));}}
  return r;
}

int main(int c,char**v){
  ifstream f(v[1]);string ln;while(getline(f,ln)){stringstream q(ln);string k,s;q>>k;if(k.empty())continue;getline(q,s);size_t b=s.find_first_not_of(' ');s=b==string::npos?"":s.substr(b);JS[k]=s;stringstream n(s);D x;while(n>>x)J[k].push_back(x);}
  string tx=JS["tex"];if(!(int)jd("nomaps",0)){planet.load(tx+"/planet.u16",(int)jd("pw",8192),(int)jd("pw",8192)/2,3);cloud.load(tx+"/cloud.u16",(int)jd("mw",6144),(int)jd("mw",6144)/2,2);}
  RI=jd("ri",1.2);RO=jd("ro",2.7);ringLoad(tx+"/ring.f32",1<<17);LON0=jd("lon",0);MLON0=jd("mlon",0);
  for(int s=0;s<2;s++){string p=s?"sunb":"suna";S[s].d=nrm(jv(p,V(1,0,.15)));S[s].col=jv(p+"col",V(1));S[s].rad=jd(p+"rad",.014);S[s].t=nrm(cross(S[s].d,V(0,0,1)));S[s].b=cross(S[s].d,S[s].t);}
  NS=S[1].col.x+S[1].col.z>0?2:1;
  AP.R=1;AP.H[0]=.0030;AP.H[1]=.0019;AP.beta[0]=V(.16,.34,.72)*(jd("air",1)*.36/.0030);AP.beta[1]=V(.40,.52,.72)*(jd("haze",1)*.34/.0019);AP.top=.030;AP.g=.80;AP.det=.030;AP.detH=.0115;
  AM.R=1;AM.H[0]=.0072;AM.H[1]=.0024;AM.beta[0]=V(.14,.33,.80)*(jd("mair",1)*.30/.0072);AM.beta[1]=V(.045,.050,.056)*(jd("mhaze",1)/.0024);AM.top=.070;AM.g=.78;AM.det=0;AM.detH=.02;
  M=jv("moon",V(9,9,9));RM=jd("moonr",.06);planetShine=jv("pshine",V(.0085,.0105,.0150));ringDim=jv("rdim",V(.0016,.0015,.0014));NEAR0=jd("near",0,0);ROFF=jd("roff",0);RCAM=jd("rcam",2.6);NEAR1=jd("near",0,1);
  ringshine();
  int W=(int)jd("res",960,0),Hh=(int)jd("res",540,1),N=(int)jd("spp",8);V P=jv("pos",V(-3,1,.01));V F=nrm(jv("fwd",V(1,0,0))),U=jv("up",V(0,0,1)),R=nrm(cross(F,U));U=cross(R,F);D tw=jd("tanw",.36);bool env=jd("env",0)>0;
  // light arriving at the camera, for the lamps in Blender
  if(JS.count("light")){Rng g(5);FILE*o=fopen(JS["light"].c_str(),"w");for(int s=0;s<NS;s++){V a(0);for(int i=0;i<3000;i++){V l=S[s].sample(g(),g());a=a+planetTrans(P,l)*ringTrans(P,l);}a=a*(1./3000);fprintf(o,"%.6g %.6g %.6g\n",a.x,a.y,a.z);}fclose(o);}
  vector<float>O((size_t)W*Hh*7);uint64_t seed=(uint64_t)jd("seed",1);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){Rng g(((uint64_t)y*W+x)*7919+seed*104729+11);for(int i=0;i<4;i++)g();V cc(0),ss(0);D tt=0,oa=g(),ob=g();int n=(int)ceil(sqrt((D)N));int k=0;
    for(int j=0;j<N;j++){g.qa=oa+j*.7548776662466927;g.qa-=floor(g.qa);g.qb=ob+j*.5698402909980532;g.qb-=floor(g.qb);D a=((j%n)+g())/n,b=((j/n)+g())/ceil((D)N/n);auto tri=[](D u){return u<.5?sqrt(2*u)-1:1-sqrt(2-2*u);};D px=x+.5+tri(a)*.95,py=y+.5+tri(b)*.95;V d,dx,dy;
      if(env){auto dr=[&](D X,D Y){D lo=-(X/W-.5)*2*PI,la=(.5-Y/Hh)*PI;return V(cos(la)*cos(lo),cos(la)*sin(lo),sin(la));};d=dr(px,py);dx=dr(px+1,py);dy=dr(px,py+1);}
      else{auto dr=[&](D X,D Y){return nrm(F+R*((2*X/W-1)*tw)+U*((Hh-2*Y)/W*tw));};d=dr(px,py);dx=dr(px+1,py);dy=dr(px,py+1);}
      Px p=trace(P,d,dx,dy,g);cc=cc+p.c;ss=ss+p.s;tt+=p.t;k++;}
    float*q=&O[((size_t)y*W+x)*7];q[0]=cc.x/k;q[1]=cc.y/k;q[2]=cc.z/k;q[3]=ss.x/k;q[4]=ss.y/k;q[5]=ss.z/k;q[6]=tt/k;}
  FILE*o=fopen(JS["out"].c_str(),"wb");fwrite(O.data(),4,O.size(),o);fclose(o);
}
