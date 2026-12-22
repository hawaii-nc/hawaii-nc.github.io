"""The real island (USGS elevation), the sea, the lights on the ridges and the distant city."""
import bpy,numpy as np,math
from kit import *
from scipy_free import bilinear
D=dict(np.load(f"{W}/terrain.npz"))   # read once: indexing the archive again would unpack it every time
def height(x,y):return bilinear(D["nx"],D["ny"],D["nz"],x,y)
def terrain():
    for k,name in(("n","near"),("f","far")):
        xs,ys,z=D[k+"x"],D[k+"y"],D[k+"z"].copy();ny,nx=z.shape
        X,Y=np.meshgrid(xs,ys)
        if k=="f":z-=np.where((X>-5100)&(X<2500)&(Y>-1100)&(Y<6700),60,0)      # the fine patch covers the middle
        z=np.where(z<.6,-3,z);i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel();f=np.stack([i,i+1,i+nx+1,i+nx],-1)
        keep=(z.ravel()[f]>-2.9).any(1);b=MB("island "+name);b.add(np.c_[X.ravel(),Y.ravel(),z.ravel()],f[keep],"land",smooth=True);b.obj()
def sea():
    b=MB("sea");b.box((0,8000,-.5),(60000,60000,1),"sea",bottom=False);return b.obj()
def ridge_lights(n=26000):
    """House lights on the slopes. They follow the contours, the way the real streets do."""
    r=np.random.default_rng(3);x=r.uniform(-5100,1500,n*9);y=r.uniform(900,6700,n*9);z=height(x,y);e=8
    s=np.hypot(height(x+e,y)-height(x-e,y),height(x,y+e)-height(x,y-e))/(2*e)
    head=np.hypot(x-0,y-3000)<1000
    p=np.where((z>6)&(z<330)&(s<.5)&~head,1,0)*np.exp(-np.maximum(z-60,0)/120)*np.where((z%34)<5,1,.10);q=r.random(n*9)<p;x,y,z,s=x[q][:n],y[q][:n],z[q][:n],s[q][:n]
    b=MB("ridge lights");w=r.uniform(1.0,2.3,len(x));c=np.c_[x,y,z+3.5]
    v=np.stack([c+np.c_[-w,0*w,-w],c+np.c_[w,0*w,-w],c+np.c_[w,0*w,w],c+np.c_[-w,0*w,w]],1);t=r.random(len(x));f=np.arange(len(x)*4).reshape(-1,4)
    for lo,hi,m in((0,.55,glow(AMBER,3.0)),(.55,.9,glow(WARM,2.2)),(.9,1,glow(PALE,2.0))):
        k=(t>=lo)&(t<hi);b.add(v.reshape(-1,3),f[k],m)
    b.obj()
def tower(b,r,x,y,w,d,h,rot,z0=0,lit=None,rich=True):
    """One distant tower: a stack of footprints with setbacks, plus what sits on the roof."""
    sd=r.random();st=r.random();lit=r.uniform(.22,.62) if lit is None else lit;at=(sd,st,lit,1);k=r.random();c=(x,y);z=z0;u=r.uniform(0,40)
    def part(p,a,e,**q):b.prism(p,a,e,"facade","roof",b=at,uv0=u,**q)
    if k<.30:    # slab with a crown
        part(rect(w,d*.6,c,rot),z,h);part(rect(w*.6,d*.4,c,rot),h,h+r.uniform(5,14))
    elif k<.58:  # setbacks
        n=r.integers(2,5);zs=np.r_[z,z+(h-z)*np.sort(r.uniform(.35,.92,n-1)),h];s=1.0
        for i in range(n):part(rect(w*s,d*s,c,rot,ch=w*s*.12*(k<.45)),zs[i],zs[i+1]);s*=r.uniform(.68,.86)
    elif k<.72:  # round or many-sided
        n=int(r.choice([6,8,18]));part(ngon(n,w*.52,c,rot),z,h,taper=r.uniform(.72,1));part(ngon(n,w*.28,c,rot),h,h+r.uniform(4,18))
    elif k<.86:  # a pair joined by bridges
        off=spin([[w*.36,0,0]],rot)[0,:2];h2=h*r.uniform(.72,.95);part(rect(w*.46,d*.7,np.add(c,off),rot),z,h);part(rect(w*.46,d*.7,np.subtract(c,off),rot),z,h2)
        for f in r.uniform(.3,.9,3):b.box((x,y,h2*f),(w*.4,d*.3,5),"facade",rot,at)
    else:        # tapering, a little turned
        part(rect(w,d,c,rot,ch=w*.2),z,h,taper=r.uniform(.45,.75),twist=r.uniform(-.35,.35))
    if rich:
        for _ in range(r.integers(2,5)):
            q=spin([[r.uniform(-.25,.25)*w,r.uniform(-.2,.2)*d,0]],rot)[0];b.box((x+q[0],y+q[1],h+2),(r.uniform(3,9),r.uniform(3,9),r.uniform(3,7)),"roof",rot)
        if r.random()<.5:
            m=r.uniform(14,46);b.box((x,y,h+m/2),(.9,.9,m),"black");b.sphere((x,y,h+m),1.0,glow(CORAL,14),6)
        if r.random()<.30:  # a lit crown line
            s=r.uniform(.5,1);b.prism(rect(w*s*1.03,d*s*.7,c,rot),h-2.2,h-1.2,glow([AMBER,PALE,WARM][r.integers(3)],3.2))
        if r.random()<.16:  # a tall sign far away is just a coloured stroke
            q=spin([[w*.52,0,0]],rot)[0];b.box((x+q[0],y+q[1],h*r.uniform(.5,.8)),(1.5,6,r.uniform(18,46)),glow([CORAL,AMBER,WARM,PALE][r.choice(4,p=[.3,.35,.25,.1])],3.0),rot)
def skyline():
    r=np.random.default_rng(11);b=MB("city");N=0
    def clear(x,y,h):   # keep Diamond Head open from the platform and from the harbour
        a=np.degrees(np.arctan2(x,y+10));e=np.degrees(np.arctan2(x-11,y-590));return not(y>560 and h>42 and (a>-11.5 or e>-3.5))
    def plant(x,y,w,h,rot,**k):
        nonlocal N
        if not clear(x,y,h):h=r.uniform(16,40)
        N+=1;tower(b,r,x,y,w,w*r.uniform(.6,1.1),h,rot,**k)
    # the shore from the harbour to Kapiolani: spacing grows inland, height peaks along the water and falls away toward Diamond Head
    for x0 in np.arange(-3700,900,54):
        for y0 in np.arange(150,4300,54):
            x,y=x0+r.uniform(-18,18),y0+r.uniform(-18,18);z=float(height(x,y))
            if z<.5 or z>42 or np.hypot(x,y-3050)<1080:continue
            sh=min([d for d in range(0,1600,70) if height(x+d,y-d*.25)<.5] or [1600])   # distance to open water
            top=np.interp(y,[200,1000,1700,2250,2700,4300],[330,430,330,130,60,40])*np.interp(sh,[0,350,900,1600],[.85,1,.5,.24])
            if r.random()>np.interp(sh,[0,500,1200,1600],[.95,.9,.7,.5]):continue
            h=z+max(16,top*r.lognormal(-.40,.42));h=min(h,560);plant(x,y,r.uniform(26,46)*(1+h/900),h,.42+r.normal(0,.05),z0=z-3)
    # the great blocks: whole neighbourhoods under one roof, stepped back into terraces
    for x,y,h,w in((-930,980,430,150),(-1010,1420,520,170),(-900,1830,360,140),(-1500,1200,470,190),(-1420,1750,410,180),(-760,640,350,120),(-1950,1500,430,200),(-700,1560,300,96),(-1100,2150,250,130)):
        rot=.42+r.normal(0,.06);z=2;s=1.0;zs=np.r_[z,np.sort(r.uniform(.25,.9,5))*h,h];sd=r.random()
        for i in range(6):
            o=spin([[r.uniform(-.10,.10)*w,r.uniform(-.1,.1)*w,0]],rot)[0]
            b.prism(rect(w*s,w*s*.7,(x+o[0],y+o[1]),rot,ch=w*s*.1),zs[i],zs[i+1],"facade","roof",b=(sd,.25+.1*(i%2),.50,1),uv0=i*7)
            b.prism(rect(w*s*1.02,w*s*.72,(x+o[0],y+o[1]),rot,ch=w*s*.1),zs[i+1]-1.5,zs[i+1]-.6,glow(WARM if i%2 else AMBER,1.5));s*=r.uniform(.78,.93)
        for k in range(4):m=r.uniform(20,60);q=spin([[r.uniform(-.2,.2)*w*s,r.uniform(-.2,.2)*w*s,0]],rot)[0];b.box((x+q[0],y+q[1],h+m/2),(1.2,1.2,m),"black");b.sphere((x+q[0],y+q[1],h+m),1.3,glow(CORAL,12),6)
    # towers standing in the lagoon off Waikiki, on the reef
    for i in range(70):
        y=r.uniform(820,1980);x=np.interp(y,[800,1300,1900],[-640,-600,-480])+r.uniform(-10,240)*np.interp(y,[900,1900],[1,.35]);h=np.interp(y,[800,1300,2000],[300,250,120])*r.uniform(.4,1.2);plant(x,y,r.uniform(28,46)*(1+h/800),h,r.normal(.2,.2))
    # the reef district around the platform
    for i in range(170):
        x=r.uniform(-900,-115);y=r.uniform(-420,560)
        if x>-150 and y>40:continue
        h=r.uniform(110,300)*(1.25 if x<-300 else 1);plant(x,y,r.uniform(32,56),h,r.normal(0,.12))
    for i in range(30):
        x=r.uniform(125,420);y=r.uniform(-300,430);plant(x,y,r.uniform(32,50),r.uniform(50,150)*np.interp(x,[120,420],[1,.45]),r.normal(0,.12))
    for i in range(24):plant(r.uniform(-110,110),r.uniform(-420,-110),r.uniform(30,50),r.uniform(170,330),0)
    # beyond Diamond Head: only the glow and a few tops
    for i in range(420):
        x=r.uniform(-2600,1500);y=r.uniform(3900,6400);z=float(height(x,y))
        if .5<z<60:tower(b,r,x,y,r.uniform(26,50),30,z+r.uniform(12,60),r.uniform(0,1),z0=z-3,rich=False)
    print("towers",N);b.obj()
