// Follows every pixel of a large map backward through the simulated winds (flow.py), so colour can be looked up where the air came from.
// That gives filaments and curls as sharp as the output, with no smearing.   g++ -O3 -march=native -fopenmp advect.cpp -o advect
//   advect <uv.npy> <dt> <W> <H> <T1,T2,..> <out.f32> [north-south scale]    out: for each T, W*H*2 floats (dx, y0) with dx in sheet widths, y0 0..1
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <cmath>
#include <string>
using namespace std;
int main(int c,char**v){
  FILE*f=fopen(v[1],"rb");char h[10];fread(h,1,10,f);unsigned short hl=*(unsigned short*)(h+8);vector<char>hd(hl+1,0);fread(hd.data(),1,hl,f);
  int n,two,ny,nx;sscanf(strstr(hd.data(),"shape': (")+9,"%d, %d, %d, %d",&n,&two,&ny,&nx);
  vector<float>S((size_t)n*2*ny*nx);fread(S.data(),4,S.size(),f);fclose(f);
  double dt=atof(v[2]),VS=c>7?atof(v[7]):1;int W=atoi(v[3]),H=atoi(v[4]);vector<double>T;for(char*p=strtok(v[5],",");p;p=strtok(0,","))T.push_back(atof(p));
  // interleave u,v
  vector<float>Q(S.size());size_t P=(size_t)ny*nx;for(int k=0;k<n;k++)for(size_t i=0;i<P;i++){Q[(k*P+i)*2]=S[(size_t)k*2*P+i];Q[(k*P+i)*2+1]=S[((size_t)k*2+1)*P+i];}S.clear();S.shrink_to_fit();
  auto vel=[&](double x,double y,double t,double&u,double&w){ // x 0..2, y 0..1, t in snapshots
    if(t<0)t=0;if(t>n-1.001)t=n-1.001;int k=(int)t;float a=t-k;double X=x*.5*nx-.5,Y=y*ny-.5;double fx=floor(X),fy=floor(Y);float p=X-fx,q=Y-fy;int x0=((int)fx%nx+nx)%nx,x1=(x0+1)%nx,y0=min(max((int)fy,0),ny-1),y1=min(y0+1,ny-1);
    float r[2];for(int j=0;j<2;j++){float s[2];for(int m=0;m<2;m++){const float*b=&Q[(size_t)(k+m)*P*2];auto g=[&](int yy,int xx){return b[((size_t)yy*nx+xx)*2+j];};s[m]=(g(y0,x0)*(1-p)+g(y0,x1)*p)*(1-q)+(g(y1,x0)*(1-p)+g(y1,x1)*p)*q;}r[j]=s[0]*(1-a)+s[1]*a;}u=r[0];w=r[1];};
  FILE*o=fopen(v[6],"wb");size_t N=(size_t)W*H;vector<vector<float>>O(T.size(),vector<float>(N*2));
  #pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    double x=(i+.5)/W*2,y=(j+.5)/H,X0=x,t=n-1;double el=0;size_t k=0;const double s=.75;
    while(k<T.size()){double u,w,u2,w2;vel(x,y,t,u,w);double hx=x-u*dt*s*.5,hy=y-w*VS*dt*s*.5;vel(hx,hy,t-s*.5,u2,w2);x-=u2*dt*s;y-=w2*VS*dt*s;t-=s;el+=s*dt;
      while(k<T.size()&&el>=T[k]-1e-9){O[k][((size_t)j*W+i)*2]=(x-X0)*.5;O[k][((size_t)j*W+i)*2+1]=y;k++;}}
  }
  for(auto&a:O)fwrite(a.data(),4,a.size(),o);fclose(o);
}
