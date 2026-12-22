"""What fills the canal between the towers: terraces of shops at every height, holograms, steam, the floating market."""
import bpy,numpy as np,math
from kit import *
import modules as M,craft as C
TEALL=(.16,.78,.84)
def cellw(g,sx=.45,sy=.45,sz=.3,o=0.):   # one random triple per block of space, for things merged into a single mesh
    P=g.v("ADD",g.geo()["Position"],(.03,.03,.03));x,y,z=g.xyz(P);return g.xyz(g.white(g.vec(g.floor(g.mul(x,sx)),g.floor(g.mul(y,sy)),g.add(g.floor(g.mul(z,sz)),o)))[1])
@material("street")
def _(g):
    """Wet paving under shop lights: u runs from the shop fronts to the edge, v along the street, in metres."""
    u,v,_=g.xyz(g.uv());P=g.geo()["Position"];c,r,n=tex(g,"concrete_floor_worn_001",.24,P);k=g.xyz(g.white(g.vec(g.floor(g.div(v,5.2)),g.floor(g.mul(g.xyz(P)[2],.2)),3))[1])
    col=g.mix(g.gt(k[0],.70),(1.0,.52,.19),(1.0,.70,.42));col=g.mix(g.gt(k[0],.90),col,(1.0,.24,.16));col=g.mix(g.gt(k[1],.90),col,(.24,.78,.80))
    f=g.mul(g.op("EXPONENT",g.mul(u,-.30)),g.rng(g.op("SINE",g.mul(v,1.208)),-1,1,.55,1),g.rng(k[2],0,1,.45,1.25));wet=g.sm(.45,.56,g.noise(P,.5,4,.6))
    return g.pbr(g.mulc(c,.45),g.lerp(wet,.42,.05),0,n,col,g.mul(f,g.rng(g.noise(P,1.6,5,.6),.3,.7,.55,1.2),g.lerp(wet,.30,.17)),coat=.3)
@material("front")
def _(g):
    """Shop fronts: shelves, counters and doorways as blocks of lit colour."""
    P=g.geo()["Position"];x,y,z=g.xyz(P);s=g.xyz(g.white(g.vec(g.floor(g.div(y,5.2)),g.floor(g.mul(x,.05)),g.floor(g.mul(z,.2))))[1]);i=g.xyz(g.white(g.vec(g.floor(g.mul(y,3.1)),g.floor(g.mul(z,2.7)),2))[1]);j=g.white(g.vec(g.floor(g.mul(y,1.1)),g.floor(g.mul(z,1.35)),5))[0]
    col=g.mix(g.gt(s[0],.62),(1.0,.56,.22),(1.0,.74,.46));col=g.mix(g.gt(s[0],.90),col,(.62,.90,.95));col=g.mix(g.mul(i[1],.45),col,g.white(g.vec(g.floor(g.mul(y,3.1)),g.floor(g.mul(z,2.7)),8))[1]);post=g.gt(g.frac(g.div(y,2.6)),.04)
    return g.emit(col,g.mul(post,g.rng(i[0],0,1,.35,1.35),g.rng(j,0,1,.5,1.15),g.rng(s[1],0,1,.75,1.9)))
@material("band")
def _(g):
    P=g.geo()["Position"];x,y,z=g.xyz(P);s=g.xyz(g.white(g.vec(g.floor(g.div(y,5.2)),g.floor(g.mul(x,.05)),g.floor(g.mul(z,.2))))[1]);k=g.gt(g.white(g.vec(g.floor(g.mul(y,2.3)),g.floor(g.div(y,5.2)),1))[0],.36)
    col=g.mix(g.gt(s[2],.45),(1.0,.60,.26),(1.0,.22,.15));col=g.mix(g.gt(s[2],.74),col,(.22,.80,.80));col=g.mix(g.gt(s[2],.88),col,(.85,.93,1.0));return g.emit(col,g.lerp(k,2.6,.35))
@material("canopy")
def _(g):
    k=cellw(g,.02,.19,.2);x,y,z=g.xyz(g.geo()["Position"]);a=g.mix(g.gt(k[0],.34),(.30,.036,.026),(.024,.12,.125));a=g.mix(g.gt(k[0],.68),a,(.34,.17,.035));c=g.mix(g.mul(g.gt(g.frac(g.mul(y,.9)),.5),g.gt(k[1],.38)),a,(.21,.185,.145));c=g.mulc(c,g.mul(g.rng(g.noise(g.geo()["Position"],1.5,5,.65),.3,.7,.30,1.15),g.rng(g.noise(g.geo()["Position"],.3,2),.3,.7,.5,1.1)))
    t=g.n("ShaderNodeBsdfTranslucent");g.put(t.inputs[0],c);return g.adds(g.mixs(.5,g.pbr(c,.28,coat=.4),t.outputs[0]),g.emit(c,.17))
# side: -1 left bank, +1 right; y from, y to, height, width
STREETS=[(-1,68,118,132,6),(-1,96,190,84,8),(-1,66,164,48,11),(-1,142,192,124,6),(-1,202,284,97,7),(-1,205,256,70,8.5),(-1,222,330,30,11),(-1,216,262,130,6),(-1,300,354,66,6.5),(-1,345,430,44,7),
 (1,54,112,104,7.5),(1,126,214,74,9),(1,56,150,56,11.5),(1,158,246,46,10),(1,214,300,82,7),(1,252,346,31,10),(1,340,412,53,6.5),(1,122,174,113,6),(1,284,332,68,6.5),(1,60,96,150,6)]
def streets(reef):
    b=MB("streets");q=np.random.default_rng(61);lamp,air,person=reef.lamp,reef.air,reef.person
    for n,(s,y0,y1,z,w) in enumerate(STREETS):
        d=-s;x0=-39.6 if s<0 else 41.2;L=y1-y0;yc=(y0+y1)/2;ex=x0+d*w;X=lambda u:x0+d*u
        b.box((X(w/2-1.5),yc,z-.28),(w+3,L,.5),"darkconcrete");b.box((ex,yc,z-.2),(.32,L,.85),"metal")
        b.box((ex-d*.1,yc,z-.72),(.10,L-1,.10),glow((AMBER,WARM,PALE)[n%3],5.5))
        U=np.linspace(0,w,3);v=[[X(1.0),y0,z+.02],[X(w),y0,z+.02],[X(w),y1,z+.02],[X(1.0),y1,z+.02]];b.add(v,[[0,1,2,3][::d]],"street",[[(0,y0),(w-1,y0),(w-1,y1),(0,y1)][::d]])
        for y in np.arange(y0+3,y1,8.4):b.tube([(X(-.4),y,z-w*.72),(X(w*.86),y,z-.5)],.16,"metal",6);b.tube([(X(w*.45),y,z-.5),(X(w*.45),y,z-w*.40)],.07,"steel",6)
        for k in range(q.integers(3,6)):o=q.uniform(.5,w-1);b.tube([(X(o),y0+1,z-.75-k*.13),(X(o),y1-1,z-.75-k*.13)],q.choice([.07,.11,.17]),q.choice(["steel","rust","green"]),6)
        # the edge: rail, bulbs, planters
        for y in np.arange(y0,y1+.1,2.1):b.box((ex-d*.05,y,z+.62),(.06,.06,1.05),"steel")
        for h in(1.14,.8,.46):b.tube([(ex-d*.05,y0,z+h),(ex-d*.05,y1,z+h)],.03 if h>1 else .014,"steel",5)
        ys=np.arange(y0+1,y1-5,6.0)
        for y in ys:
            b.tube([(ex-d*.25,y,z),(ex-d*.25,y,z+3.1)],.045,"steel",6);p=sag((ex-d*.25,y,z+3.1),(ex-d*.25,y+6,z+3.1),.55,8)
            b.tube(p,.018,"rubber",4)
            for v in p[:-1]:b.sphere(v-[0,0,.12],.10,glow(AMBER if n%4 else WARM,48),12 if n==6 else 6)
            if q.random()<.30:e=sag((ex-d*.25,y,z+3.1),(X(1.2),y+q.uniform(-1,1),z+3.6),.4,6);b.tube(e,.018,"rubber",4);[b.sphere(v-[0,0,.12],.10,glow(AMBER,48),12 if n==6 else 6) for v in e[1:-1]]
            u=q.random()
            if u<.55:o=y+q.uniform(1,5);b.box((ex-d*.55,o,z+.34),(.7,2.2,.62),"darkconcrete");M.leaves(b,q,(ex-d*.45,o,z+.95),(1.1,2.4,.8),120,.34);M.leaves(b,q,(ex+d*.12,o,z+.05),(.35,2.2,1.5),90,.28,1.0)
            if u<.13:reef.palm(b,(ex-d*.6,o,z+.6),q.uniform(3.2,4.8),q)
        # shops against the wall, their awnings, goods and people
        y=y0+.6
        while y<y1-4:
            l=q.choice([5.2,5.2,7.8]);l=min(l,y1-y);m=y+l/2;H=3.0
            if q.random()<.86:
                b.box((X(-.9),m,z+H/2+.2),(3.6,l-.15,H+.9),"darkconcrete");fx=X(.94);f=[[fx,m-l/2+.3,z+.05],[fx,m+l/2-.3,z+.05],[fx,m+l/2-.3,z+2.65],[fx,m-l/2+.3,z+2.65]];b.add(f,[[0,1,2,3]],"front")
                b.box((X(1.0),m,z+3.15),(.16,l-.5,.62),"band");r_=q.uniform(1.7,2.7);h0=2.82;a=[[X(1.0),m-l/2+.2,z+h0],[X(1.0),m+l/2-.2,z+h0],[X(1+r_),m+l/2-.2,z+h0-.62],[X(1+r_),m-l/2+.2,z+h0-.62]];b.add(a,[[0,1,2,3]],"canopy");b.add([a[3],a[2],[a[2][0],a[2][1],a[2][2]-.28],[a[3][0],a[3][1],a[3][2]-.28]],[[0,1,2,3]],"canopy")
                for i in range(q.integers(2,6)):b.box((X(1.5+q.uniform(0,1.2)),m+q.uniform(-.42,.42)*l,z+.45),(.8,q.uniform(.5,1.1),q.uniform(.5,.95)),q.choice(["cloth2","cloth2","green","corr"]))
                if q.random()<.4:h=q.uniform(1.4,2.6);b.box((X(-.6),m,z+H+.9+h/2),(2.2,q.uniform(1.4,3),h),q.choice(["corr","green","metal"]))
                if q.random()<.35:M.leaves(b,q,(X(.2),m,z+H+1.0),(2.4,l*.8,.8),150,.4)
                if q.random()<.40:steam(b,(X(q.uniform(.8,2.4)),m,z+2.4),q.uniform(3,5.5),q.uniform(8,17),q,(AMBER,AMBER,WARM,CORAL)[q.integers(4)],.30)
            y+=l+q.choice([.2,.2,1.6])
        for i in range(int(L*w/40)):
            u,y,t,k=q.uniform(2.8,w-.9),q.uniform(y0+1,y1-1),q.uniform(0,6.3),q.random()<.42
            if n!=6 or y>268:person(b,(X(u),y,z+.02),t,q,k)      # the seventh street is dressed by hand for the market picture
        if w>7 and n!=6:
            for i in range(int(L/26)):  # small free-standing kiosks
                k=(X(w*.62),q.uniform(y0+4,y1-4),z);c=(TEALL,WARM,CORAL,PALE)[q.integers(4)];b.box((k[0],k[1],z+1.3),(1.7,2.1,2.5),"metal");b.box((k[0],k[1],z+1.55),(1.76,1.7,1.1),glow(c,3.2));b.box((k[0],k[1]+0,z+1.55),(1.3,2.16,1.1),glow(c,3.2));b.box((k[0],k[1],z+2.66),(2.4,2.8,.12),"metal")
        for y in np.arange(y0+6,y1-3,13):lamp("AREA",(X(w*.55),y,z+3.0),AMBER if n%3 else WARM,560,(w*.6,7),(0,0,-1));air((X(w*.6),y,z+2.6),AMBER,.075,4.5,1400)
    b.obj()
def steam(b,c,w,h,q,col,k=.3):
    """A soft sheet of vapour facing up the canal, coloured by the nearest light."""
    x,y,z=c;l=q.uniform(-.25,.25)*h;o=q.uniform(0,50);b.add([[x-w*.35,y,z],[x+w*.35,y,z],[x+w*.75+l,y+.2*h,z+h],[x-w*.75+l,y+.2*h,z+h]],[[0,1,2,3]],"steam:%.3g,%.3g,%.3g,%.3g"%(*col,k),[[(o,0),(o+1,0),(o+1,1),(o,1)]])
def steammat(g,r,gg,b,k):
    u,v,_=g.xyz(g.uv());i=g.floor(u);f=g.frac(u);P=g.geo()["Position"];d=g.op("ABSOLUTE",g.sub(f,.5));e=g.mul(g.sm(.5,.12,d),g.sm(0,.10,v),g.sm(1,.25,v))
    n=g.noise(g.v("MULTIPLY",P,(1,1,.5)),.42,6,.62,1.2);a=g.mul(e,g.sm(.36,.72,n));T=g.n("ShaderNodeGroup");T.node_tree=fog_group();return g.mixs(g.mul(a,.55),g.clear(),g.emit((r,gg,b),g.mul(k,T.outputs[1],g.lerp(v,1.5,.45))))
def vents(reef):
    """Bigger plumes from plant floors and roofs."""
    b=MB("vents");q=np.random.default_rng(13)
    for x,y,z,w,h,c in((-30,92,176,9,34,CORAL),(33,118,118,8,30,TEALL),(-33,176,100,9,30,CORAL),(35,196,92,9,34,AMBER),(-31,250,74,9,30,AMBER),(33,262,100,8,30,AMBER),(-33,312,68,8,28,WARM),(34,330,56,8,26,CORAL),(-36,398,46,8,26,TEALL),(35,400,54,8,26,AMBER),(-24,60,204,9,26,AMBER),(28,60,196,8,24,CORAL)):
        steam(b,(x,y,z),w,h,q,c,.20)
    b.obj()

# ---------- holograms ----------
def holo(g,c0,c1,nu,k,scan=11.0):
    u,v,_=g.xyz(g.uv());P=g.geo()["Position"];L=g.n("ShaderNodeLayerWeight");L.inputs[0].default_value=.35
    ln=g.sm(.09,0,g.op("ABSOLUTE",g.sub(g.frac(g.mul(u,nu)),.5)));sc=g.rng(g.op("SINE",g.mul(g.xyz(P)[2],scan)),-1,1,.40,1);fl=g.rng(g.noise(P,.2,3),.3,.7,.65,1.15);T=g.n("ShaderNodeGroup");T.node_tree=fog_group()
    return g.adds(g.clear((.94,.95,.95)),g.emit(g.mix(v,c0,c1),g.mul(k,g.add(.16,g.add(g.mul(ln,.8),g.mul(L.outputs["Facing"],.9))),sc,fl,T.outputs[1])))
@material("holo_fish")
def _(g):return holo(g,(.10,.62,.70),(.34,.95,.90),5,1.5,16)
@material("holo_bowl")
def _(g):return holo(g,(1.0,.34,.10),(1.0,.62,.26),20,1.25)
@material("holo_warm")
def _(g):T=g.n("ShaderNodeGroup");T.node_tree=fog_group();return g.adds(g.clear((.9,.9,.9)),g.emit((1.0,.60,.24),g.mul(1.25,g.rng(g.op("SINE",g.mul(g.xyz(g.geo()["Position"])[2],11)),-1,1,.45,1),T.outputs[1])))
def grid(b,P,m,closed=False):
    """P: rows x columns x 3, given 0..1 UVs."""
    n,k=P.shape[:2];i=np.arange(n-1)[:,None]*k;j=np.arange(k-1);f=np.stack([i+j,i+j+1,i+k+j+1,i+k+j],-1).reshape(-1,4);u=np.tile(np.linspace(0,1,k),n);v=np.repeat(np.linspace(0,1,n),k);b.add(P.reshape(-1,3),f,m,np.stack([u[f],v[f]],-1),smooth=True)
def fishes():
    """One flying fish in three poses, five metres long at scale 1."""
    c=bpy.data.collections.new("fishes");t=np.linspace(0,1,26);a=np.linspace(0,TAU,17)
    for n,bend in enumerate((-.5,0,.5)):
        b=MB(f"fish{n}");y=2.5-4.2*t;wd=.33*np.sin(np.pi*np.clip(t*.90+.06,0,1))**.8*(1-.30*t);cx=bend*(1.5*t**2-.5*np.sin(t*4))
        grid(b,np.stack([cx[:,None]+wd[:,None]*np.cos(a),np.repeat(y[:,None],17,1),wd[:,None]*2.0*np.sin(a)],-1),"holo_fish")
        e=np.array([cx[-1],y[-1],0])
        for s,l in((1,1.8),(-1,1.6)):  # forked tail
            u=np.linspace(0,1,6)[:,None];w=np.linspace(-1,1,5)[None];p=np.zeros((6,5,3));p[...,0]=e[0]+bend*.7*u;p[...,1]=e[1]+.25-u*l*.8+w*.28*(1-u);p[...,2]=s*u*l*.72;grid(b,p,"holo_fish")
        for s in(-1,1):  # side fins, swept back
            u=np.linspace(0,1,9)[:,None];w=np.linspace(0,1,7)[None];p=np.zeros((9,7,3));p[...,0]=s*(.24+.85*np.sin(u*1.4));p[...,1]=1.05-u*1.25-w*(.75-.35*u);p[...,2]=-.10-.35*u**1.3;grid(b,p,"holo_fish")
        u=np.linspace(0,1,14)[:,None];w=np.linspace(0,1,5)[None]  # the long fin along the back, and its partner below
        for s,h in((1,.62),(-1,.42)):yy=1.0-2.3*u;tt=(2.5-yy)/4.2;p=np.zeros((14,5,3));p[...,0]=np.interp(tt,t,cx);p[...,1]=yy-w*.45;p[...,2]=s*(np.interp(tt,t,wd)*1.9+w*h*np.sin(np.pi*np.clip(u*.8+.15,0,1)));grid(b,p,"holo_fish")
        b.obj(c)
    return c
SH=np.random.default_rng(29);NF=48;SF=dict(t=SH.random(NF),a=SH.uniform(0,TAU,NF),r=SH.uniform(.15,1,NF)**.6,s=SH.uniform(1.0,2.5,NF),i=SH.integers(0,3,NF))
SHOAL=np.array([(-27,124,136),(-20,146,122),(-6,172,103),(9,200,86),(20,228,75),(22,252,69),(20,280,71),(24,306,82)],"f4")
def shoal_at(k):
    """A stream of fish leaping down the canal and round the camera's shoulder."""
    u=np.linspace(0,1,300);P=np.stack([np.interp(u*(len(SHOAL)-1),np.arange(len(SHOAL)),SHOAL[:,i]) for i in range(3)],-1)
    for _ in range(60):P[1:-1]=(P[:-2]+P[1:-1]*2+P[2:])/4
    t=(SF["t"]+.55*k)%1;at=lambda q:np.stack([np.interp(np.clip(q,0,1),u,P[:,i]) for i in range(3)],-1);p=at(t);d=at(t+.012)-at(t-.012);d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    sd=np.cross(d,[0,0,1.]);sd/=np.linalg.norm(sd,axis=1)[:,None];up=np.cross(sd,d);R=10*SF["r"]*(.55+.45*np.sin(np.pi*t));an=SF["a"]+1.5*t;hop=np.sin(t*40+SF["a"]*3)
    p=p+sd*(R*np.cos(an))[:,None]+up*(R*np.sin(an)*.75)[:,None]+[0,0,1]*(hop*1.2)[:,None];pit=np.arcsin(np.clip(d[:,2],-1,1))+.22*np.cos(t*40+SF["a"]*3);yaw=np.arctan2(-d[:,0],d[:,1]);sc=SF["s"]*np.clip(np.minimum(t,1-t)*14,0,1)
    return p,np.c_[pit,.25*np.sin(an),yaw],sc
def shoal(reef):
    p,r,s=shoal_at(0);M.instancer("shoal",p,r,SF["i"],fishes(),s)
    for x,y,z in((-14,156,113),(9,200,86),(20,250,70)):reef.lamp("POINT",(x,y,z),TEALL,15000,5);reef.air((x,y,z),TEALL,1.15,8,900)
def bowl(reef,c=(-21,236,92),R=8.2):
    """A bowl of noodles above the noodle street."""
    b=MB("bowl");c=np.array(c,"f4");a=np.linspace(0,TAU,97);q=np.random.default_rng(6)
    pr=np.array([(.40,-.62),(.42,-.52),(.62,-.40),(.84,-.18),(.96,.08),(1.0,.22)])*R;tt=np.linspace(0,5,22);pr=np.stack([np.interp(tt,range(6),pr[:,i]) for i in(0,1)],-1);G_=lambda pr:np.stack([pr[:,None,0]*np.cos(a),pr[:,None,0]*np.sin(a),np.repeat(pr[:,None,1],97,1)],-1)+c
    grid(b,G_(pr),"holo_bowl");b.tube(np.c_[np.cos(a)*R,np.sin(a)*R,0*a+.22*R]+c,.10,"holo_warm",6);b.tube(np.c_[np.cos(a)*R*.41,np.sin(a)*R*.41,0*a-.62*R]+c,.08,"holo_warm",6)
    for i in range(34):  # noodles, combed across the bowl
        o=q.uniform(-.8,.8);l=math.sqrt(1-o*o)*.9;t=np.linspace(-l,l,34);w=o+.05*np.sin(t*7+i)+.10*t*math.sin(i);h=.10+.10*np.cos(t/l*1.5)+q.uniform(-.03,.05)+.02*np.sin(t*9+i*2);b.tube(np.c_[t,w,h]*R+c,.075,"holo_warm",5)
    for i in range(2):b.tube(np.array([[-.15+i*.16,-1.35,.42],[.42+i*.07,.75,.36]])*R+c,[.13,.08],"holo_warm",6)
    e=np.stack([.24*np.sin(np.linspace(.02,np.pi-.02,12))[:,None]*np.cos(a[::4]),.19*np.sin(np.linspace(.02,np.pi-.02,12))[:,None]*np.sin(a[::4]),.12*np.repeat(np.cos(np.linspace(.02,np.pi-.02,12))[:,None],25,1)],-1)*R+c+np.array([-.34,.25,.27])*R;grid(b,e,"holo_bowl")
    for i in range(3):t=np.linspace(0,1,40);b.tube(np.c_[(-.3+.32*i)+.10*np.sin(t*9+i*2),.05*np.cos(t*8+i)+.1*i,.38+t*(1.0+.15*i)]*R+c,.07*np.sin(np.pi*np.clip(t,.03,.97)),"holo_warm",5)
    b.obj();reef.lamp("POINT",tuple(c+[4,-6,2]),(1,.46,.15),11000,4);reef.lamp("POINT",tuple(c+[-3,0,-9]),(1,.46,.15),9000,3);reef.air(tuple(c),(1,.46,.15),1.1,7,900)
def market(reef):
    """Boats that trade on the water, and rafts of greens between them."""
    b=MB("floating market");q=np.random.default_rng(23);n=0;P=[]
    while n<78:
        y=q.uniform(66,470);s=q.choice([-1,1]);x=s*(29.5-abs(q.normal(0,8.5)))+1
        if abs(x-1)<(9 if y<330 else 13) and q.random()<.94:continue
        if any(abs(x-a)<3.6 and abs(y-c)<9.5 for a,c in P):continue
        P.append((x,y));n+=1;L=q.uniform(7,11);a=q.normal(0,.13)+(math.pi if q.random()<.5 else 0);cab=q.random()<.32
        if q.random()<.82:
            C.boat(b,(x,y,.05),a,L,cab)
            if not cab:b.box((x,y,2.2),(1.2,2.6,.07),glow(AMBER,9),a);[b.sphere((x+q.uniform(-1,1),y+q.uniform(-3,3),1.9),.13,glow(AMBER,90),6) for _ in range(3)];[b.box((x+q.uniform(-.6,.6),y+q.uniform(-2.6,2.6),1.0),(.7,.8,.5),"cloth2") for _ in range(5)]
        else:b.box((x,y,.35),(3,7,.6),"trunk",a);M.leaves(b,q,(x,y,1.0),(2.8,6.6,1.0),380,.42);b.sphere((x,y,2.4),.16,glow(WARM,80),6);b.tube([(x,y,.5),(x,y,2.4)],.04,"steel",5)
    for x,y in P[::7]:reef.air((x,y,2.2),AMBER,.10,3,900)
    b.obj()
def cables(reef):
    b=MB("lines");q=np.random.default_rng(31)
    for y,z,d in((84,150,8),(108,122,9),(112,64,7),(142,70,8),(176,60,7),(222,44,6),(232,52,7),(276,35,6),(306,27,5),(366,58,5),(384,62,6),(402,58,5)):
        p=sag((-39,y,z+q.uniform(-5,5)),(41,y+q.uniform(-9,9),z+q.uniform(-5,5)),d,40);b.tube(p,.045,"rubber",5)
        for i in range(3,37):   # washing and pennants, only near the walls
            if 11<i<29 or q.random()<.35:continue
            v=p[i];w,h=q.uniform(.6,1.5),q.uniform(.8,1.9);b.add([v+[-w/2,0,0],v+[w/2,0,0],v+[w/2+.1,.1,-h],v+[-w/2+.1,.1,-h]],[[0,1,2,3]],"cloth3")
    b.obj()
@material("cloth3")
def _(g):
    k=cellw(g,.45,.2,.2);c=g.white(g.vec(k[0],k[1],k[2]))[1];c=g.mix(.55,g.mulc(c,.6),(.32,.29,.24));t=g.n("ShaderNodeBsdfTranslucent");g.put(t.inputs[0],c);return g.adds(g.mixs(.5,g.pbr(c,.8),t.outputs[0]),g.emit(c,.05))
def build(reef):streets(reef);vents(reef);shoal(reef);bowl(reef);market(reef);cables(reef)
def place(k):
    o=bpy.data.objects.get("shoal")
    if not o:return
    p,r,s=shoal_at(k);me=o.data;me.vertices.foreach_set("co",p.astype("f4").ravel());me.attributes["rot"].data.foreach_set("vector",r.astype("f4").ravel());me.attributes["scl"].data.foreach_set("value",s.astype("f4"));me.update();o.update_tag()
