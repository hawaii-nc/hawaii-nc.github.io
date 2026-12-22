"""Things that fly, float and stand: the cargo drone, the reef shuttle, small traffic, boats and people. All designed for this film."""
import bpy,numpy as np,math
from kit import *
def loft(b,secs,m,k=44,e=3.2,smooth=True,caps=True):
    """secs: (y, half width, half height, z centre, optional exponent). Superellipse sections make soft-edged, moulded shells."""
    V=[];a=np.arange(k)/k*TAU
    for s in secs:
        y,w,h,z=s[:4];p=s[4] if len(s)>4 else e;c,t=np.cos(a),np.sin(a);V.append(np.c_[np.sign(c)*np.abs(c)**(2/p)*w,np.full(k,y),z+np.sign(t)*np.abs(t)**(2/p)*h])
    n=len(secs);i=np.arange(n-1)[:,None]*k;j=np.arange(k);jj=(j+1)%k;b.add(np.concatenate(V),np.stack([i+j,i+k+j,i+k+jj,i+jj],-1).reshape(-1,4),m,smooth=smooth)
    if caps:
        for q,o in((V[0],1),(V[-1],-1)):b.add(np.r_[q,[q.mean(0)]],[[x,(x+1)%k,k][::o] for x in range(k)],m)
def hullmat(g,c0,c1,line,band,rough=.3):
    p=g.obj();x,y,z=g.xyz(p);P=g.noise(p,2.2,6,.65);seam=lambda v,s,o=0:g.lt(g.op("ABSOLUTE",g.sub(g.frac(g.add(g.div(v,s),o)),.5)),.006/s)
    s=g.op("MAXIMUM",g.op("MAXIMUM",seam(y,1.13),seam(x,.93,.5)),g.mul(seam(z,.61,.2),g.gt(g.op("ABSOLUTE",x),.4)))
    c=g.mix(g.mul(g.gt(z,band[0]),g.lt(z,band[1])),c0,c1);wear=g.sm(.60,.70,g.noise(p,9,6,.7));c=g.mix(g.mul(wear,.7),c,(.05,.052,.055));c=g.mulc(c,g.rng(P,.3,.7,.55,1.08));c=g.mix(s,c,line)
    drops=g.voro(p,42)[0];h=g.mul(g.sm(.42,.12,drops),g.gt(g.noise(p,7,2),.47));return g.pbr(c,g.lerp(P,rough*.6,rough*1.35),0,g.bump(g.sub(h,g.mul(s,1.2)),.35,.006),coat=.6,coatr=.03)
@material("hull")
def _(g):return hullmat(g,(.42,.43,.41),(.60,.20,.045),(.02,.02,.02),(1.62,1.80))
@material("hull2")
def _(g):return hullmat(g,(.035,.085,.092),(.50,.47,.40),(.008,.01,.01),(-3,-.42))
@material("hull3")
def _(g):
    r=g.rand();c=g.mix(g.gt(r,.5),(.05,.055,.06),(.16,.15,.13));c=g.mix(g.gt(r,.82),c,(.035,.09,.095));return g.pbr(c,.25,0,coat=.6)
@material("cabin")
def _(g):x,y,z=g.xyz(g.obj());return g.emit((1,.70,.38),g.mul(g.gt(g.frac(g.mul(y,.72)),.14),g.rng(g.noise(g.vec(g.mul(y,1.1),0,0),1,2),.3,.7,.5,1.6),1.6))
@material("darkglass")
def _(g):return g.pbr((.004,.006,.007),.04,spec=.8,coat=1)
def decal(b,name,c,w,h,ax="x"):
    """A stencil laid on a flat side; ax: which way it faces."""
    x,y,z=c;w/=2;h/=2;s=-1 if ax.startswith("-") else 1
    v=[[x,y+s*w*-1,z-h],[x,y+s*w,z-h],[x,y+s*w,z+h],[x,y-s*w,z+h]] if "x" in ax else [[x+w*s,y,z-h],[x-w*s,y,z-h],[x-w*s,y,z+h],[x+w*s,y,z+h]] if "y" in ax else [[x-w,y-h,z],[x+w,y-h,z],[x+w,y+h,z],[x-w,y+h,z]]
    b.add(v,[[0,1,2,3]],name,[[(0,0),(1,0),(1,1),(0,1)]])
def stencil(name,c):
    @material("st_"+name+("_l" if c[0]>.3 else ""))
    def _(g,name=name,c=c):a=g.img(f"{W}/signs/{name}.png",g.uv(),False,"CLIP")[0];return g.mixs(g.mul(a,g.rng(g.noise(g.obj(),14,5),.35,.45,.25,.95)),g.clear(),g.pbr(c,.4))
for n in("t_id","t_step","t_lift","t_mass"):stencil(n,(.02,.022,.024));stencil(n,(.55,.53,.47))
def duct(b,c,r,h=.5,tilt=0,spin_=0,blades=5,hull="hull",light=AMBER,k=56):
    """A ducted fan: aerofoil ring, hub, blades, stators and a thin light inside the lip."""
    S=len(b.v);t=r*.14;prof=[(r,0),(r-.01,h*.55),(r+t*.35,h*.96),(r+t*.8,h),(r+t*1.25,h*.86),(r+t*1.32,h*.5),(r+t*.9,0)];b.lathe(prof,hull,(0,0,0),k,closed=True)
    b.lathe([(r+t*1.36,h*.30),(r+t*1.36,h*.34)],glow(light,5),(0,0,0),k);b.lathe([(r-.012,h*.18),(r-.012,h*.21)],glow(light,3),(0,0,0),k)
    b.lathe([(0,h*.98),(r*.10,h*.92),(r*.17,h*.66),(r*.18,h*.2),(r*.10,-h*.12),(0,-h*.2)],"black",(0,0,0),20)
    for i in range(blades):
        a=i/blades*TAU+spin_;q=[]
        for u in np.linspace(.17,.965,7):
            w=r*(.17-.07*u);tw=math.radians(42-30*u);q+=[[u*r,-w,h*.62-math.sin(tw)*w],[u*r,w,h*.62+math.sin(tw)*w]]
        b.add(spin(np.array(q),a),[[j*2,j*2+2,j*2+3,j*2+1] for j in range(6)],"black",smooth=True)
    for i in range(6):a=i/6*TAU+.3;b.box(spin([[r*.57,0,h*.12]],a)[0],(r*.86,.035,h*.2),"metal",a)
    ct,st=math.cos(tilt),math.sin(tilt)
    for i in range(S,len(b.v)):v=b.v[i];b.v[i]=(np.c_[v[:,0],v[:,1]*ct-v[:,2]*st,v[:,1]*st+v[:,2]*ct]+np.asarray(c)).astype("f4")
def cargo():
    b=MB("drone")
    loft(b,[(-2.35,.30,.22,1.86),(-2.28,.50,.34,1.84),(-1.9,.66,.47,1.80),(-1.0,.74,.54,1.76),(.6,.76,.55,1.74),(1.5,.72,.50,1.70),(2.05,.60,.40,1.62),(2.42,.42,.27,1.54),(2.52,.26,.16,1.52)],"hull",52)
    loft(b,[(1.72,.55,.13,2.02,2.6),(2.06,.50,.16,1.90,2.6),(2.33,.36,.11,1.76,2.6)],"darkglass",30)                       # sensor window
    loft(b,[(-1.7,.34,.10,2.30),(-1.2,.40,.16,2.34),(.2,.40,.16,2.34),(.75,.30,.08,2.28)],"hull",28)                        # avionics spine
    for i in range(7):b.box((0,-1.05+i*.17,2.505),(.52,.05,.02),"black")
    for s in(-1,1):
        for y in(-1.62,1.42):
            b.tube([(s*.6,y*.86,1.86),(s*1.0,y*.95,2.02),(s*1.5,y,2.06),(s*2.2,y,2.02)],[.17,.15,.13,.13],"hull",14);b.tube([(s*.6,y*.86-.17,1.80),(s*1.1,y*.95-.18,1.93),(s*1.7,y-.17,1.96)],.028,"rubber",6);b.tube([(s*.6,y*.86+.17,1.80),(s*1.1,y*.95+.18,1.93),(s*1.7,y+.17,1.96)],.022,"black",6)
            duct(b,(s*2.45,y,1.78),1.06,.46,spin_=s+y,light=AMBER if y>0 else CORAL)
        b.tube([(s*.95,-1.75,.05),(s*.95,1.5,.05),(s*.95,1.85,.16)],.055,"steel",10,True)                                       # skids
        for y in(-1.15,.95):b.tube([(s*.55,y*.92,1.36),(s*.86,y,.62),(s*.95,y,.06)],[.06,.05,.045],"steel",10);b.box((s*.95,y,.04),(.2,.42,.05),"rubber")
        for x in(.24,):
            b.box((s*.34,2.45,1.30),(.26,.16,.24),"steel");b.box((s*.2,2.36,1.38),(.5,.08,.08),"steel")
            b.lathe([(0,0),(.085,0),(.10,.03),(.115,.02),(.115,-.05)],"steel",(0,0,0),20);v=b.v[-1];b.v[-1]=np.c_[v[:,0]+s*.34,2.545+v[:,2],v[:,1]+1.30].astype("f4")
            b.lathe([(0,0),(.082,0)],glow(PALE,260),(0,0,0),18);v=b.v[-1];b.v[-1]=np.c_[v[:,0]+s*.34,2.595+v[:,2],v[:,1]+1.30].astype("f4")
        decal(b,"st_t_id",(s*.765,-.35,1.98),1.25,.31,"x" if s>0 else "-x");decal(b,"st_t_step",(s*1.55,-1.62,2.205),.5,.11,"z")
    b.box((0,-.1,.93),(1.18,2.3,.78),"darkhull")                                                                              # cargo pod
    for y in np.linspace(-1.15,.95,8):b.box((0,y,.93),(1.23,.05,.80),"metal")
    for s in(-1,1):
        decal(b,"st_t_mass_l",(s*.622,.35,.98),.95,.2,"x" if s>0 else "-x");b.box((s*.63,-.6,.7),(.05,.22,.12),"steel");b.box((s*.63,.62,.7),(.05,.22,.12),"steel")
    b.sphere((0,2.16,1.18),.15,"black",18);b.sphere((0,2.26,1.16),.075,"darkglass",14);b.tube([(0,2.0,1.30),(0,2.14,1.26)],.06,"steel",10)
    b.tube([(.18,-1.55,2.35),(.18,-1.55,3.0)],.012,"black",6);b.tube([(-.2,-1.9,2.2),(-.2,-1.9,2.72)],.016,"black",6);b.sphere((0,-2.32,1.9),.05,glow(CORAL,60),10);b.lathe([(0,.10),(.07,.09),(.1,0)],"steel",(0,-.5,2.5),16)
    for x in(-.25,.25):b.box((x,-2.33,1.78),(.2,.05,.035),glow(CORAL,14))
    b.box((0,.0,1.27),(.6,1.6,.02),glow(WARM,2.0));return b
@material("darkhull")
def _(g):P=g.noise(g.obj(),6,6,.65);return g.pbr(g.mix(g.sm(.52,.66,P),(.030,.055,.058),(.07,.045,.03)),g.rng(P,.3,.7,.25,.55),.3)
def shuttle():
    b=MB("shuttle")
    loft(b,[(-7.0,.35,.30,.75),(-6.6,.8,.62,.62),(-5.2,1.35,1.05,.32),(-2.5,1.66,1.38,.08),(1.5,1.70,1.42,0),(4.2,1.55,1.28,-.08),(5.9,1.18,.95,-.25),(6.9,.72,.55,-.42),(7.25,.36,.25,-.48)],"hull2",60,2.7)
    loft(b,[(4.55,1.32,.34,.80,2.4),(5.6,1.12,.40,.50,2.4),(6.55,.72,.26,.16,2.4)],"darkglass",40,2.4)
    for s in(-1,1):
        for i in range(9):y=-4.0+i*.92;b.box((s*(1.70-.02*abs(y)),y,.42),(.10,.62,.46),"cabin")
        for y,r in((-4.1,1.55),(3.0,1.45)):
            b.box((s*2.2,y,.75),(1.6,.95,.22),"hull2");duct(b,(s*(2.95+r*.75),y,.42),r,.8,.18,s*y,6,"hull2",AMBER if y>0 else CORAL)
        b.box((s*.5,6.95,-.35),(.42,.12,.16),glow(PALE,90));b.box((s*1.5,-2.0,-1.02),(.10,8.6,.05),glow(AMBER,3.5));b.sphere((s*5.8,3.0,.9),.10,glow((.2,1,.5) if s>0 else CORAL,40),10)
        b.box((s*.7,-6.72,.75),(.7,.08,.10),glow(CORAL,14))
    b.box((0,-3.4,1.62),(.18,3.2,.7),"hull2");b.box((0,-4.8,2.05),(.12,.5,.10),glow(CORAL,24));b.box((0,1.0,-1.43),(1.5,2.2,.06),glow(WARM,5));return b
def flyers():
    """Small traffic, kept in one collection for the instancer: two bodies and a far-away pair of lamps."""
    c=bpy.data.collections.new("fly");b=MB("f0")
    loft(b,[(-2.5,.5,.25,.15),(-2.2,.85,.42,.12),(-.8,1.0,.62,.12),(.7,1.0,.60,.05),(1.9,.88,.38,-.06),(2.5,.55,.2,-.12)],"hull3",24,2.8);loft(b,[(-.9,.80,.14,.62),(.0,.84,.22,.62),(1.2,.70,.12,.40)],"darkglass",18,2.4)
    for s in(-1,1):
        b.box((s*1.18,-1.4,.0),(.55,1.3,.28),"hull3");b.box((s*1.18,1.1,.0),(.5,1.1,.24),"hull3");b.box((s*.58,2.42,-.05),(.40,.08,.14),glow(PALE,130));b.box((s*.6,-2.44,.18),(.62,.06,.09),glow(CORAL,80));b.box((s*1.18,-.1,-.16),(.4,3.4,.03),glow(TEAL,6))
    b.obj(c);b=MB("f1");loft(b,[(-3.4,1.15,1.15,.3),(-3.3,1.25,1.25,.3),(2.0,1.25,1.25,.3),(2.9,1.15,1.0,.1),(3.5,.9,.55,-.25)],"hull3",28,6);loft(b,[(2.3,1.05,.36,.72,3),(3.1,.92,.24,.42,3)],"darkglass",18,3)
    for s in(-1,1):
        b.box((s*.8,3.42,-.35),(.42,.10,.16),glow(WARM,130));b.box((s*.95,-3.44,.2),(.22,.06,.9),glow(CORAL,26));b.box((s*1.27,-.6,.95),(.03,3.6,.5),glow([AMBER,WARM][s>0],3.2));b.box((s*1.5,0,-.8),(.6,4.6,.35),"black")
    b.obj(c);b=MB("f2");b.box((0,1.4,0),(1.7,.5,.55),glow(WARM,26));b.box((0,-1.4,0),(1.7,.5,.45),glow(CORAL,16));b.box((0,0,0),(1.6,2.6,.9),"black");b.obj(c);return c
def boat(b,c,rot,L=9.0,cab=True,r=None):
    """A small working sampan: high bow, low stern, wheelhouse with a lamp."""
    q=MB("_");k=L/9;S=[]
    n=9;V=[]
    for i,y in enumerate(np.linspace(-4.5,4.5,n)):
        t=i/(n-1);w=1.35*math.sin(math.pi*min(1,.25+t*.62))**.7*(1-max(0,t-.72)*3.0);w=max(w,.05);sh=.75+.95*t**3;V+=[[-w,y,sh],[-w*.72,y,0],[0,y,-.25],[w*.72,y,0],[w,y,sh]]
    i=np.arange(n-1)[:,None]*5;j=np.arange(4);q.add(V,np.stack([i+j,i+j+1,i+5+j+1,i+5+j],-1).reshape(-1,4),"boathull",smooth=True)
    q.add([p for i in range(n) for p in(V[i*5],V[i*5+4])],[[i*2,i*2+1,i*2+3,i*2+2] for i in range(n-1)],"deckwood")
    if cab:
        q.box((0,-.6,1.75),(1.7,2.4,1.7),"boathull");q.box((0,-.5,2.68),(2.1,3.0,.10),"metal");q.box((0,.62,2.05),(1.45,.04,.7),glow(WARM,2.4))
        for s in(-1,1):q.box((s*.86,-.6,2.05),(.04,1.7,.6),glow(WARM,2.0))
        q.tube([(0,-1.2,2.7),(0,-1.2,5.0)],.04,"steel",6);q.sphere((0,-1.2,5.0),.10,glow(PALE,40),8);q.sphere((0,4.2,2.0),.08,glow(CORAL,24),8)
    else:
        q.tube([(-1.1,-2,.9),(-1.0,-2,2.4),(0,-2,2.9),(1.0,-2,2.4),(1.1,-2,.9)],.04,"steel",6);q.tube([(-1.1,1.5,.9),(-1.0,1.5,2.4),(0,1.5,2.9),(1.0,1.5,2.4),(1.1,1.5,.9)],.04,"steel",6)
        q.add([[-1.1,-2.1,2.3],[-1.1,1.6,2.3],[0,1.6,2.95],[0,-2.1,2.95],[1.1,-2.1,2.3],[1.1,1.6,2.3]],[[0,1,2,3],[3,2,5,4]],"awning");q.sphere((0,-.2,2.45),.10,glow(AMBER,60),8)
    for i in range(len(q.v)):q.v[i]=(spin(q.v[i]*k,rot)+np.asarray(c)).astype("f4")
    n0=b.n
    for v,(f,uv,m,bb,s) in zip(q.v,q.f):b.v.append(v);b.f.append((f+n0,uv,np.array([b.m(q.mats[x]) for x in m],"i4"),bb,s))
    b.n+=q.n
@material("boathull")
def _(g):
    P=g.geo()["Position"];c=g.white(g.vec(g.floor(g.mul(g.xyz(P)[1],.09)),g.floor(g.mul(g.xyz(P)[0],.2)),4))[0];a=g.mix(g.gt(c,.45),(.05,.12,.13),(.22,.21,.18));a=g.mix(g.gt(c,.8),a,(.22,.05,.03));n=g.noise(P,3,5);return g.pbr(g.mulc(a,g.rng(n,.3,.7,.45,1.1)),.38)
@material("deckwood")
def _(g):P=g.geo()["Position"];return g.pbr(g.mulc((.09,.06,.04),g.rng(g.noise(g.v("MULTIPLY",P,(9,.7,1)),1,4),.3,.7,.5,1.4)),.35)
@material("coat")
def _(g):
    P=g.obj();r=g.rand();c=g.mix(g.gt(r,.4),(.030,.038,.044),(.055,.075,.075));c=g.mix(g.gt(r,.75),c,(.16,.10,.03));return g.pbr(c,.30,nor=g.bump(g.noise(g.v("MULTIPLY",P,(1,1,.35)),9,4),.5,.03),coat=.35)
@material("skin")
def _(g):return g.pbr((.16,.085,.055),.5)
