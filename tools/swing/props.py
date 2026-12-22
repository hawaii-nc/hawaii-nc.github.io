import sys;sys.path.insert(0,'/root/w/lib')
from sdf import *;import time
OUT={};t0=time.time()
# materials: 0 paint 1 glass 2 rubber/black 3 metal 4 headlight 5 taillight 6 accent
def tube(a,b,r0,r1=None,n=8,cap_=True):
    a,b=np.array(a,float),np.array(b,float);r1=r0 if r1 is None else r1;d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]);u/=np.linalg.norm(u);w=np.cross(d,u);t=np.arange(n)/n*2*np.pi;c=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w;v=np.r_[a+c*r0,b+c*r1];i=np.arange(n);j=(i+1)%n;f=np.r_[np.c_[i,j,j+n],np.c_[i,j+n,i+n]]
    if cap_:f=np.r_[f,np.c_[np.zeros(n-2,int)+n,np.arange(1,n-1)+n,np.arange(2,n)+n],np.c_[np.zeros(n-2,int),np.arange(2,n),np.arange(1,n-1)]]
    return v,f
def bx(c,s):
    c,s=np.array(c,float),np.array(s,float)/2;v=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*s+c;f=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)];return v,np.array(f)
def join(parts):
    V=[];Fc=[];M=[];o=0
    for v,f,m in parts:V.append(v);Fc.append(f+o);M.append(np.broadcast_to(m,(len(f),)));o+=len(v)
    return np.concatenate(V).astype(np.float32),np.concatenate(Fc).astype(np.int32),np.concatenate(M).astype(np.int8)
def lerp(y,ys,vs):return np.interp(y,ys,vs)
def car(L_=4.75,W_=1.84,H_=1.46,belt=.93,hood=.92,roof=((-1.55,.93),(-.75,1.44),(.55,1.46),(1.45,.95)),kind='sedan',wb=2.78,wr=.34,h=.022):
    # +y is forward
    lo=(-W_/2-.1,-L_/2-.1,.1);p,ax=grid(lo,(W_/2+.1,L_/2+.1,H_+.12),h);x,y,z=p[...,0],p[...,1],p[...,2]
    yn=y/(L_/2);wid=W_/2*(1-.13*np.abs(yn)**5)-.05*np.clip(z-.75,0,1)-.03*np.clip(.55-z,0,1)
    top=lerp(y,(-L_/2,-L_/2+.15,-L_/2+.8,.3,L_/2-1.0,L_/2-.25,L_/2),(belt-.18,belt-.02,belt+.04,belt+.02,hood,hood-.13,hood-.32));bot=np.where(np.abs(yn)>.86,.30,.23)
    ends=np.abs(y)-(L_/2-.10*np.clip(np.abs(x)/(W_/2),0,1)**3-.10*np.abs(z-.55))
    body=smax(smax(smax(np.abs(x)-wid,z-top,.09),bot-z,.06),ends,.12)
    ry,rz=zip(*roof);rt=lerp(y,(-9,)+ry+(9,),(0,)+rz+(0,));gw=W_/2-.10-.36*np.clip(z-belt,0,1);gh=smax(smax(np.abs(x)-gw,z-rt,.07),.5-z,.02);gh=smax(gh,-(y-ry[0]+.05)*.7,.05)
    f=smin(body,gh,.035)
    for s in(-1,1):
        wy=s*wb/2;f=smax(f,-(np.hypot(y-wy,z-wr)-wr-.055+np.where(np.abs(x)>W_/2-.34,0,9)),.02)
    v,fa=mc(f,lo,h);c=v[fa].mean(1);e1=v[fa[:,1]]-v[fa[:,0]];e2=v[fa[:,2]]-v[fa[:,0]];n=np.cross(e1,e2);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;X,Y,Z=c.T;m=np.zeros(len(c),np.int8)
    rtc=np.interp(Y,ry,rz);side=np.abs(n[:,0])>.55;gz=(Z>belt+.055)&(Z<rtc-.06);pil=np.zeros(len(c),bool)
    for q in((.05,)if kind=='sedan' else(.12,-1.0)):pil|=abs(Y-q)<.05
    m[side&gz&~pil&(Y>ry[0]+.22)&(Y<ry[-1]-.12)]=1;fr=(n[:,1]>.35)&(Z>belt+.04)&(Z<rz[2]-.035)&(abs(X)<W_/2-.27-.3*(Z-belt));bk=(n[:,1]<-.35)&(Z>belt+.06)&(Z<rz[1]-.05)&(abs(X)<W_/2-.27-.3*(Z-belt));m[fr|bk]=1
    m[(Y>L_/2-.42)&(Z>.60)&(Z<.76)&(abs(X)>W_/2-.52)&(n[:,1]>-.2)]=4;m[(Y<-L_/2+.24)&(Z>.68)&(Z<.88)&(abs(X)>W_/2-.46)]=5
    m[(Y>L_/2-.3)&(Z>.36)&(Z<.56)&(abs(X)<.62)]=2;m[(Z<.30)]=2;m[(Y<-L_/2+.25)&(Z<.42)]=2
    P=[(v,fa,m)]
    for sx in(-1,1):
        for sy in(-1,1):
            X0=sx*(W_/2-.13);yy=sy*wb/2;P.append((*tube((X0-.105,yy,wr),(X0+.105,yy,wr),wr,n=22),2));P.append((*tube((X0+sx*.10,yy,wr),(X0+sx*.115,yy,wr),wr*.64,n=18),3));P.append((*tube((X0+sx*.11,yy,wr),(X0+sx*.12,yy,wr),wr*.2,n=10),2))
        P.append((*bx((sx*(W_/2+.05),.95,belt+.10),(.18,.10,.13)),0))
    P.append((*bx((0,-L_/2-.0,.60),(.34,.02,.13)),3))
    return P
S=car();OUT['sedan']=join(S)
OUT['cab']=join(S+[(*bx((0,-.1,1.53),(.62,.20,.15)),6)])
sv=car(4.75,1.92,1.74,1.06,1.05,((-2.25,1.10),(-1.85,1.66),(.35,1.73),(1.35,1.10)),'suv',2.85,.37);OUT['suv']=join(sv);OUT['cabsuv']=join(sv+[(*bx((0,-.1,1.81),(.62,.20,.15)),6)])
def van():
    h=.03;lo=(-1.12,-3.05,.15);p,_=grid(lo,(1.12,3.05,2.75),h);x,y,z=p[...,0],p[...,1],p[...,2];rt=np.interp(y,(-3,-2.9,1.4,2.15,2.75,2.95),(2.5,2.58,2.58,1.5,1.28,1.0));f=smax(smax(np.abs(x)-(1.0-.05*np.clip(z-1.2,0,2)),z-rt,.10),np.maximum(.32-z,np.abs(y)-2.92),.10)
    for s in(-1.75,1.75):f=smax(f,-(np.hypot(y-s,z-.36)-.42+np.where(np.abs(x)>.66,0,9)),.02)
    v,fa=mc(f,lo,h);c=v[fa].mean(1);n=np.cross(v[fa[:,1]]-v[fa[:,0]],v[fa[:,2]]-v[fa[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;X,Y,Z=c.T;m=np.zeros(len(c),np.int8);m[(n[:,1]>.35)&(Z>1.5)&(Z<2.4)&(abs(X)<.86)]=1;m[(abs(n[:,0])>.6)&(Z>1.42)&(Z<2.05)&(Y>.75)&(Y<1.75-(Z-1.42)*.45)]=1;m[(Y>2.6)&(Z>.8)&(Z<1.05)&(abs(X)>.6)]=4;m[(Y<-2.85)&(Z>.9)&(Z<1.5)&(abs(X)>.85)]=5;m[Z<.45]=2;P=[(v,fa,m)]
    for sx in(-1,1):
        for sy in(-1.75,1.75):P.append((*tube((sx*.85-.11,sy,.36),(sx*.85+.11,sy,.36),.36,n=20),2));P.append((*tube((sx*.95,sy,.36),(sx*.97,sy,.36),.2,n=14),3))
    return P
OUT['van']=join(van())
def bigbox(L_,W_,H_,z0,r,h=.05):
    lo=(-W_/2-.1,-L_/2-.1,z0-.1);p,_=grid(lo,(W_/2+.1,L_/2+.1,H_+.1),h);v,f=mc(rbox(p,(0,0,(z0+H_)/2),(W_/2,L_/2,(H_-z0)/2),r),lo,h);return v,f
v,f=bigbox(5.0,2.4,3.5,.95,.05);v[:,1]-=1.1;P=[(v,f,0)];v,f=bigbox(2.0,2.1,2.45,.5,.16);v[:,1]+=2.55;c=v[f].mean(1);m=np.zeros(len(c),np.int8)+6;m[(c[:,1]>3.4)&(c[:,2]>1.5)&(c[:,2]<2.25)]=1;m[(abs(c[:,0])>.95)&(c[:,2]>1.45)&(c[:,2]<2.15)&(c[:,1]>2.3)&(c[:,1]<3.3)]=1;m[(c[:,1]>3.45)&(c[:,2]>.8)&(c[:,2]<1.05)&(abs(c[:,0])>.6)]=4;P.append((v,f,m));P.append((*bx((0,-.3,.75),(1.0,6.4,.25)),2));P.append((*bx((0,-3.63,.75),(2.3,.06,.18)),5))
for sx in(-1,1):
    for sy in(-2.2,2.4):P.append((*tube((sx*.95-.16,sy,.46),(sx*.95+.16,sy,.46),.46,n=20),2));P.append((*tube((sx*1.1,sy,.46),(sx*1.12,sy,.46),.22,n=14),3))
OUT['truck']=join(P)
v,f=bigbox(12.2,2.55,3.05,.32,.16,.055);c=v[f].mean(1);X,Y,Z=c.T;n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;m=np.zeros(len(c),np.int8);m[(abs(n[:,0])>.7)&(Z>1.35)&(Z<2.45)&((Y+6)%1.55>.09)&(abs(Y)<5.8)]=1;m[(n[:,1]>.6)&(Z>1.05)&(Z<2.55)&(abs(X)<1.12)]=1;m[(n[:,1]>.6)&(Z>2.62)&(Z<2.9)&(abs(X)<.85)]=4;m[(Z>.62)&(Z<1.05)]=6;m[(n[:,1]<-.6)&(Z>.9)&(Z<1.3)&(abs(X)>.95)]=5;m[Z<.5]=2;P=[(v,f,m)]
P+=[(*bx((0,y,3.18),(1.7,2.2,.26)),6) for y in(-3.6,2.2)]
for sx in(-1,1):
    for sy in(-3.1,3.4):P.append((*tube((sx*1.1-.17,sy,.5),(sx*1.1+.17,sy,.5),.5,n=22),2));P.append((*tube((sx*1.26,sy,.5),(sx*1.285,sy,.5),.26,n=14),3))
OUT['bus']=join(P)
# people: 0 coat 1 legs 2 skin 3 hair/shoes
for k in range(5):
    r=np.random.default_rng(k);h=.016;lo=(-.42,-.5,-.02);p,_=grid(lo,(.42,.5,1.86),h);st=r.uniform(.18,.34)*(1 if k%2 else -1);H=r.uniform(1.62,1.82);hip=.92*H/1.75;sh=1.42*H/1.75
    legs=np.minimum(smin(cap(p,(-.09,0,hip),(-.10,st*.45,hip*.52),.085,.065),cap(p,(-.10,st*.45,hip*.52),(-.10,st,.09),.062,.045),.03),smin(cap(p,(.09,0,hip),(.10,-st*.35,hip*.52),.085,.065),cap(p,(.10,-st*.35,hip*.52),(.10,-st*1.1,.10),.062,.045),.03));shoes=np.minimum(rbox(p,(-.10,st+.05,.045),(.05,.14,.045),.035),rbox(p,(.10,-st*1.1+.05,.05),(.05,.14,.045),.035))
    coat=smin(rbox(p,(0,0,(hip+sh)/2-.03),(.175,.115,(sh-hip)/2+.10),.09),cap(p,(-.17,0,sh-.03),(.17,0,sh-.03),.075),.06);
    if k in(1,3):coat=smin(coat,rbox(p,(0,0,hip-.18),(.18,.13,.24),.08),.05)
    for s in(-1,1):coat=smin(coat,smin(cap(p,(s*.20,0,sh-.03),(s*.245,-s*st*.25,sh-.31),.055,.045),cap(p,(s*.245,-s*st*.25,sh-.31),(s*.235,-s*st*.7+.05,sh-.54),.045,.034),.02),.03)
    hd=smin(ell(p,(0,.015,H-.115),(.078,.095,.115)),cap(p,(0,0,sh),(0,0,H-.16),.05),.02);hair=np.maximum(ell(p,(0,-.012,H-.095),(.09,.105,.115)),np.maximum(p[...,1]-.045,(H-.20-(.12 if k in(0,3) else 0))-p[...,2]));hands=np.minimum(sph(p,(.235,-st*.7+.06,sh-.59),.042),sph(p,(-.235,st*.7+.06,sh-.59),.042))
    P=[]
    for m,f in enumerate((coat,legs,np.minimum(hd,hands),np.minimum(hair,shoes))):v,fa=mc(f,lo,h);P.append((v,fa,m))
    OUT[f'man{k}']=join(P)
# water tank (2 wood 3 metal), lamp, signal
P=[(*tube((0,0,3.0),(0,0,6.9),1.85,1.78,28),0),(*tube((0,0,6.9),(0,0,8.0),2.02,.08,28),1)]+[(*tube((0,0,z),(0,0,z+.05),1.875,n=28),3) for z in(3.3,3.8,4.4,5.1,5.9,6.6)]
for a in np.arange(4)*np.pi/2+.78:P.append((*tube((1.45*np.cos(a),1.45*np.sin(a),0),(1.4*np.cos(a),1.4*np.sin(a),2.9),.10,n=6),3));b=a+np.pi/2;P.append((*tube((1.45*np.cos(a),1.45*np.sin(a),.3),(1.4*np.cos(b),1.4*np.sin(b),2.7),.035,n=5),3))
P+=[(*bx((0,y,2.92),(3.5,.16,.22)),3) for y in(-1.2,-.4,.4,1.2)];OUT['tank']=join(P)
P=[(*tube((0,0,0),(0,0,.8),.17,.12,10),0),(*tube((0,0,.8),(0,0,8.9),.09,.06,8),0),(*tube((0,0,8.7),(1.1,0,9.35),.045,n=6),0),(*tube((1.1,0,9.35),(2.6,0,9.4),.04,n=6),0),(*bx((2.85,0,9.38),(.75,.28,.13)),0),(*bx((2.9,0,9.30),(.5,.2,.04)),1)];OUT['lamp']=join(P)
P=[(*tube((0,0,0),(0,0,5.6),.11,.09,10),0),(*tube((0,0,5.5),(6.2,0,6.3),.07,.045,8),0),(*tube((0,0,7.2),(3.2,0,5.95),.02,n=5),0),(*tube((0,0,5.6),(0,0,7.2),.05,n=6),0)]
for x in(3.4,6.1):P+=[(*bx((x,0,5.65),(.32,.28,1.0)),2),(*tube((x,-.17,5.98),(x,-.15,5.98),.10,n=12),3),(*tube((x,-.17,5.65),(x,-.15,5.65),.10,n=12),3),(*tube((x,-.17,5.32),(x,-.15,5.32),.10,n=12),4)]
OUT['signal']=join(P)
# trees: trunk plus leaf quads in clumps, with crown normals for soft shading
def tree(seed,H=11.,R=4.2,nl=7000,ls=.21,trunk=.17):
    r=np.random.default_rng(seed);P=[];tips=[]
    def br(a,d,l,rad,dep):
        b=a+d*l;P.append((*tube(a,b,rad,rad*.68,6 if dep else 9,False),0))
        if dep>=3:tips.append(b);return
        for _ in range(3 if dep else 5):
            e=d+r.normal(0,.62 if dep else .5,3);e[2]=abs(e[2])*.7+.22;e/=np.linalg.norm(e);br(b-d*l*r.uniform(0,.3),e,l*r.uniform(.55,.8),rad*.6,dep+1)
    br(np.zeros(3),np.array([.02,.03,1.]),H*.34,trunk,0);tips=np.array(tips);c=tips.mean(0);tips[:,:2]=c[:2]*0+(tips[:,:2]-c[:2])*R/np.percentile(np.hypot(*(tips-c)[:,:2].T),92);tips[:,2]=np.clip(tips[:,2],H*.36,H)
    k=r.integers(0,len(tips),nl);q=r.normal(0,1,(nl,3));q/=np.linalg.norm(q,axis=1)[:,None];o=tips[k]+q*(r.uniform(.25,1,(nl,1))**.5)*R*.30*np.array([1,1,.75]);n=q+r.normal(0,.45,(nl,3))+np.array([0,0,.5]);n/=np.linalg.norm(n,axis=1)[:,None];t=np.cross(n,r.normal(0,1,(nl,3)));t/=np.linalg.norm(t,axis=1)[:,None];w=np.cross(n,t);s=ls*r.uniform(.6,1.3,(nl,1));v=np.stack([o-t*s,o-w*s*.55,o+t*s,o+w*s*.55],1).reshape(-1,3);i=np.arange(nl)*4;f=np.r_[np.c_[i,i+1,i+2],np.c_[i,i+2,i+3]];P.append((v,f,1));return join(P)
for s in range(3):OUT[f'tree{s}']=tree(s,9.5+s,3.4+.4*s,9000,.17)
for s in range(5):OUT[f'park{s}']=tree(20+s,13+1.5*s,5.6+.5*s,3600,.50,.26)
np.savez('/root/w/scene/props.npz',**{f'{k}_{a}':x for k,z in OUT.items() for a,x in zip('vfm',z)});print({k:len(z[1]) for k,z in OUT.items()},round(time.time()-t0,1))
