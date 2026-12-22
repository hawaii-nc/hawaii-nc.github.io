"""The reef district: the canal between the towers, the landing platform and everything on it."""
import bpy,numpy as np,math,json,os,struct,sys
from kit import *
import modules as M,craft as C,life
BW,FH=M.BW,M.FH;DECK=216.0
r=np.random.default_rng(42)
LIGHTS=[]     # what the finishing pass uses to light the wet air: position, colour, strength, core radius
def air(p,c,e,rad=2.0,far=2600):LIGHTS.append(dict(p=[float(x) for x in p],c=list(c),e=float(e),r=float(rad),far=far))
def lamp(kind,p,c,w,size=.2,rot=None,spot=None,vis=False,shadow=True):
    l=bpy.data.lights.new(kind,kind);l.color=c;l.energy=w;o=bpy.data.objects.new(kind,l);bpy.context.scene.collection.objects.link(o);o.location=p
    if kind=="AREA":l.size=size if not isinstance(size,tuple) else size[0];l.shape="SQUARE" if not isinstance(size,tuple) else "RECTANGLE"
    else:l.shadow_soft_size=size
    if isinstance(size,tuple):l.size_y=size[1]
    if spot:l.spot_size=math.radians(spot);l.spot_blend=.6
    if rot is not None:
        from mathutils import Vector;o.rotation_euler=Vector(rot).to_track_quat("-Z","Y").to_euler()
    o.visible_camera=vis;o.visible_glossy=vis;l.cycles.max_bounces=2;return o

# ---------- towers ----------
P=[];R=[];I=[]
def side(cx,cy,A,B,z0,floors,pick):
    """Cover the four walls of a block with modules."""
    for face,(n,ox,oy,a) in enumerate((((A,0,B/2*BW,0)),((A,0,-B/2*BW,math.pi)),((B,A/2*BW,0,-math.pi/2)),((B,-A/2*BW,0,math.pi/2)))):
        t=(np.arange(n)+.5)*BW-n*BW/2;ca,sa=math.cos(a),math.sin(a)
        for j,u in enumerate(t):
            x,y=cx+ox+u*ca,cy+oy+u*sa
            for f in range(floors):P.append((x,y,z0+f*FH));R.append(a);I.append(pick(face,j,n,f))
def picker(sd,main,alt,mech):
    q=np.random.default_rng(sd);cols={}
    def pick(face,j,n,f):
        if f and f%mech==0:return 9
        if f and f%mech==1:return 3
        k=(face,j)
        if k not in cols:
            u=q.random();cols[k]=4 if u<.05 else 5 if u<.09 else main if u<.60 else alt if u<.86 else int(q.choice([0,1,2,3,8]))
            if j in(0,n-1) and q.random()<.3:cols[k]=5
        c=cols[k];e=q.random();return int(q.choice([0,1,2,3])) if e<.10 and c!=4 else c
    return pick
def tower(b,cx,cy,parts,sd,main,alt,mech=15,z0=5.0,roof=True):
    """parts: (bays x, bays y, floors, offset x, offset y) from the bottom up."""
    z=z0;pk=picker(sd,main,alt,mech);q=np.random.default_rng(sd+99)
    b.prism(rect(parts[0][0]*BW+3,parts[0][1]*BW+3,(cx,cy)),-6,z0,"darkconcrete","roof")
    for i,(A,B,F,ox,oy) in enumerate(parts):
        x,y=cx+ox,cy+oy;w,d,h=A*BW,B*BW,F*FH;side(x,y,A,B,z,F,pk);b.prism(rect(w-6.4,d-6.4,(x,y)),z,z+h,"black",None)
        b.prism(rect(w+.5,d+.5,(x,y)),z+h-.05,z+h+.35,"concrete","roof");b.prism(rect(w-.1,d-.1,(x,y)),z-.3,z,"darkconcrete")
        for sx in(-1,1):
            for sy in(-1,1):
                b.box((x+sx*(w/2+.1),y+sy*(d/2+.1),z+h/2),(1.1,1.1,h),"concrete")
        for e in((w+.5,.25,0,d/2+.12),(w+.5,.25,0,-d/2-.12),(.25,d+.5,w/2+.12,0),(.25,d+.5,-w/2-.12,0)):b.box((x+e[2],y+e[3],z+h+.85),(e[0],e[1],1.0),"concrete")
        z+=h;nx=parts[i+1] if i+1<len(parts) else None;clutter(b,x,y,w,d,z+.35,q,nx and(cx+nx[3],cy+nx[4],nx[0]*BW,nx[1]*BW),roof)
    return z
PROPS=[]
def clutter(b,x,y,w,d,z,q,inner,roof=True):
    """Roof life: plant rooms, tanks, ducts, vents with steam, gardens, dish aerials, lamps."""
    def free(px,py,m=2.0):return not inner or abs(px-inner[0])>inner[2]/2+m or abs(py-inner[1])>inner[3]/2+m
    n=int(w*d/34)
    for _ in range(n):
        px,py=x+q.uniform(-.44,.44)*w,y+q.uniform(-.44,.44)*d
        if not free(px,py):continue
        k=q.random();a=q.choice([0,math.pi/2])
        if k<.18:s=(q.uniform(2,5),q.uniform(2,4),q.uniform(1.6,3.2));b.box((px,py,z+s[2]/2),s,"corr",a);b.box((px,py,z+s[2]+.06),(s[0]+.3,s[1]+.3,.12),"metal",a);b.box((px+s[0]*.3*math.cos(a),py+s[0]*.3*math.sin(a),z+1.7),(.5,s[1]+.12 if a==0 else .5,.10),glow(AMBER,9)) if q.random()<.5 else 0
        elif k<.42:
            for i in range(q.integers(1,5)):b.box((px+i*1.5*math.cos(a),py+i*1.5*math.sin(a),z+.62),(1.2,1.2,1.1),"steel",a);b.lathe([(.12,1.2),(.46,1.23),(.5,1.18)],"black",(px+i*1.5*math.cos(a),py+i*1.5*math.sin(a),z),14)
        elif k<.52:R_=q.uniform(.9,1.6);h=q.uniform(2,3.4);b.lathe([(R_,.8),(R_,.8+h),(R_*.6,1.1+h),(0,1.2+h)],"green",(px,py,z),20);[b.box((px+i*R_*.7,py+j*R_*.7,z+.4),(.12,.12,.8),"metal") for i in(-1,1) for j in(-1,1)]
        elif k<.68:
            L=q.uniform(4,11);e=(px+L*math.cos(a),py+L*math.sin(a));b.tube([(px,py,z+.05),(px,py,z+.7),(px+.5*math.cos(a),py+.5*math.sin(a),z+.9),(*e,z+.9),(*e,z+.05)],q.uniform(.12,.3),"steel",10)
        elif k<.86:
            s=q.uniform(1.6,3.4);b.box((px,py,z+.3),(s*1.6,s,.6),"darkconcrete",a);M.leaves(b,q,(px,py,z+1.0),(s*1.5,s*.9,1.1),110,.42)
            if q.random()<.45:palm(b,(px,py,z+.5),q.uniform(3,5.5),q)
        else:h=q.uniform(3,7);b.tube([(px,py,z),(px,py,z+h)],.05,"steel",6);b.sphere((px,py,z+h),.13,glow(AMBER if q.random()<.6 else WARM,60),8)
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):b.sphere((x+sx*w*.49,y+sy*d*.49,z+1.2),.12,glow(CORAL,40),8)
    if roof and not inner:h=q.uniform(12,30);px,py=x+q.uniform(-.2,.2)*w,y+q.uniform(-.2,.2)*d;b.tube([(px,py,z),(px,py,z+h)],[.3,.08],"metal",6);b.sphere((px,py,z+h),.35,glow(CORAL,30),8)
def palm(b,c,h,q,n=15):
    c=np.asarray(c,"f4");lean=q.uniform(-.12,.12,2)*h;t=np.linspace(0,1,7);tr=c+np.c_[lean[0]*t**2,lean[1]*t**2,h*t];b.tube(tr,.13-.05*t,"trunk",8);top=tr[-1]
    for i in range(n):
        a=i/n*TAU+q.uniform(-.2,.2);L=h*.12+q.uniform(1.6,2.3);u=np.linspace(0,1,9);rise=q.uniform(.15,1.0);sp=top+np.c_[np.cos(a)*L*u*(1-.15*u),np.sin(a)*L*u*(1-.15*u),L*(rise*u-1.25*u*u*(.6+.4*rise))]
        s=np.array([-math.sin(a),math.cos(a),0]);V=[];F=[]
        for j in range(26):
            v=(j+2)/28;p=np.array([np.interp(v,u,sp[:,k]) for k in range(3)]);d=np.array([math.cos(a),math.sin(a),-.7]);l=.62*math.sin(math.pi*min(1,.16+v*.88))**.6
            for sg in(-1,1):e=p+(s*sg*.86+d*.45)*l+[0,0,-.24*l];o=d*.028;V+=[p-o,p+o,e+o*.2,e-o*.2];F.append(range(len(V)-4,len(V)))
        b.add(V,[list(f) for f in F],"leaf")
def towers():
    b=MB("towers");T=[(-61,96,[(11,14,62,0,0),(9,11,26,-3,0),(6,8,15,-4,2)],1,1,2,17),(-59,170,[(9,11,40,0,0),(7,8,12,-3,0)],2,6,0,14),(-67,241,[(12,12,46,0,0),(10,9,19,-3,0)],3,2,1,16),
     (-57,312,[(9,10,38,0,0),(6,8,14,-4,0)],3,8,3,13),(-70,386,[(12,13,44,0,0),(9,9,19,-3,1)],1,2,6,15),(-60,452,[(9,8,28,0,0),(6,6,12,-3,0)],6,0,2,12),
     (62,72,[(10,10,38,0,0),(6,6,8,4,0)],7,2,8,13),(63,146,[(9,12,46,0,0),(7,8,12,3,0)],8,1,3,15),(68,226,[(12,11,34,0,0)],9,3,1,12),(60,300,[(9,11,40,0,0),(6,8,12,3,0)],10,0,1,14),(66,372,[(11,10,34,0,0),(7,7,11,4,0)],11,8,2,13),(58,440,[(9,8,21,0,0),(6,5,9,3,0)],12,3,0,11)]
    top={}
    for i,(x,y,parts,sd,m,a,me) in enumerate(T):top[i]=tower(b,x,y,parts,sd,m,a,me)
    # service risers: bundles of pipe and lift shafts with a line of light, climbing the canal faces
    q=np.random.default_rng(8)
    for (x,y,parts,*_),i in zip(T,range(99)):
        A,B,F,_,_=parts[0];s=1 if x<0 else -1;fx=x+s*(A*BW/2);h=F*FH+5
        for k in range(2):
            py=y+q.uniform(-.38,.38)*B*BW
            for j in range(q.integers(3,7)):b.tube([(fx+s*.45,py+j*.42,-2),(fx+s*.45,py+j*.42,h*.5),(fx+s*.45,py+j*.42,h+q.uniform(0,2))],q.choice([.08,.12,.17]),q.choice(["steel","rust","green","steel"]),8)
        py=y+q.choice([-1,1])*B*BW*.30;b.box((fx+s*.9,py,h/2),(1.9,2.4,h),"metal");b.box((fx+s*1.88,py,h/2),(.06,.10,h-4),glow([PALE,WARM,AMBER][i%3],3.0));cz=q.uniform(.2,.8)*h;b.box((fx+s*1.7,py,cz),(.6,2.0,2.6),glow(WARM,3.5))
    b.obj();M.instancer("facades",P,R,I,M.build());return T,top

# ---------- signs ----------
def pngsize(f):
    with open(f"{W}/signs/{f}.png","rb") as h:return struct.unpack(">II",h.read(24)[16:])
def blade(b,f,x,y,z,h,s,k=3.4,gap=1.6,rot=0,c=WARM,e=None):
    """A sign standing out from a wall, readable from both ends of the canal. s: +1 on the left bank."""
    iw,ih=pngsize(f);w=h*iw/ih;cx=x+s*(gap+w/2)
    b.box((cx,y,z),(w+.3,.5,h+.3),"metal")
    for o in(-1,1):b.add([[cx+o*w/2*1,y+o*.27,z-h/2],[cx-o*w/2,y+o*.27,z-h/2],[cx-o*w/2,y+o*.27,z+h/2],[cx+o*w/2,y+o*.27,z+h/2]],[[0,1,2,3]],f"sign:{f}:{k}",[[(0,0),(1,0),(1,1),(0,1)]])
    for zz in(z-h*.35,z+h*.35):b.box((x+s*gap/2,y,zz),(gap+.4,.16,.16),"metal")
    for o in(-1,1):lamp("AREA",(cx,y+o*.6,z),c,(h*w)*k*3.1*.55,(w,h),(0,o,0))
    air((cx,y,z),c,(e or h*w*k*.010)*(.5 if c[1]<.3 else 1),max(w,h)*.42)
def wall(b,f,p,w,n,k=3.0,c=WARM,e=None,light=True):
    """A sign lying flat on a face; n is the way it looks."""
    iw,ih=pngsize(f);h=w*ih/iw;p=np.asarray(p,"f4");n=np.asarray(n,"f4");t=np.array([-n[1],n[0],0]);u=np.array([0,0,1.])
    q=p+n*.32;b.add([q-t*w/2-u*h/2,q+t*w/2-u*h/2,q+t*w/2+u*h/2,q-t*w/2+u*h/2],[[0,1,2,3]],f"sign:{f}:{k}",[[(0,0),(1,0),(1,1),(0,1)]]);b.box(p,(w+.4,.55,h+.4),"metal",math.atan2(t[1],t[0]))
    if light:lamp("AREA",p+n*.8,c,w*h*k*3.1*.55,(w,h),n)
    air(p+n,c,e or w*h*k*.009,max(w,h)*.4)
TC=(.25,.80,.80);RC=(1.0,.24,.17)
def signs():
    b=MB("signs");L=-38;Rr=40
    blade(b,"v_shokudo",-38,68.5,186,25,1,2.6,c=(1,.36,.22));blade(b,"v_hotel",-38,124,150,22,1,4.2,c=RC);blade(b,"v_kohi",-38,120,112,12,1,2.6)
    blade(b,"v_hana",-40,150,96,14,1,3.6,c=RC);blade(b,"v_yakkyoku",-40,192,74,12,1,3.0,c=TC);blade(b,"v_ichiba",-41.5,217,48,14,1,2.8,c=AMBER);blade(b,"v_udon",-41.5,262,60,13,1,2.6)
    blade(b,"v_sengu",-38,292,41.5,13,1,3.2,c=AMBER);blade(b,"v_hon",-38,332,54,10,1,2.6);blade(b,"v_open",-44.5,360,30,13,1,2.6);blade(b,"v_ferry",-44.5,411,28,15,1,3.0,c=TC)
    blade(b,"v_sento",40.5,52,120,14,-1,2.8,c=TC);blade(b,"v_seibi",43.5,122,132,17,-1,2.6,c=PALE);blade(b,"v_kasa",43.5,170,92,13,-1,2.6,c=PALE);blade(b,"v_kohi",42.5,204,58,11,-1,2.6)
    blade(b,"v_hotel",40.5,278,104,20,-1,4.0,c=AMBER);blade(b,"v_shokudo",40.5,322,44,14,-1,2.6,c=(1,.36,.22));blade(b,"v_hana",42.5,352,34,10,-1,3.4,c=RC);blade(b,"v_ichiba",39,424,24,10,-1,2.8,c=AMBER)
    E=(1,0,0);Wd=(-1,0,0);S=(0,-1,0)
    blade(b,"v_kohi",-37.5,69,229,12,1,1.5)
    wall(b,"w_slow",(-63,222.5,236),34,S,3.6,c=PALE)
    for x in np.arange(-78,-49,4.0):b.box((x,224,234),(.25,.25,12),"metal");b.tube([(x,224,239),(x,229,229.5)],.10,"metal",6)
    wall(b,"s_tide",(-37.2,100,166),15,E,1.7,c=(1,.6,.34));wall(b,"s_pua",(41.0,152,150),14,Wd,2.0,c=RC);wall(b,"s_sea",(-40.9,240,150),26,E,1.6,c=TC);wall(b,"w_noodle",(-37.2,88,70),13,E,2.8);wall(b,"n_rain",(-39.4,170,60),12,E,4.5,c=AMBER)
    wall(b,"n_low",(42.0,230,40),13,Wd,4.0,c=TC);wall(b,"w_plate",(-37.2,300,24),11,E,2.8,c=AMBER);wall(b,"w_ice",(40.6,300,26),11,Wd,2.6,c=PALE);wall(b,"n_ramen",(-44.0,372,17),12,E,4.5,c=AMBER);wall(b,"w_reef",(42.4,372,22),15,Wd,3.4);wall(b,"n_open",(-40.8,452,17),12,E,4.5,c=RC);wall(b,"w_surf",(38.6,440,14),9,Wd,2.6)
    wall(b,"s_pua",(-68,66.0,232),13,S,1.8,c=RC);wall(b,"w_kuai",(62,50.6,118),18,S,2.6,c=TC);wall(b,"n_sushi",(-41,452,34),8,E,4.0,c=RC);wall(b,"w_dry",(38.6,452,24),9,Wd,3.0,c=AMBER);wall(b,"n_late",(-37.2,120,42),11,E,4.0,c=AMBER);wall(b,"w_ia",(41.2,146,34),12,Wd,2.8,c=TC)
    b.obj()

# ---------- between the towers ----------
def bridges():
    b=MB("bridges")
    def walk(y,z,x0=-40,x1=42,w=6,h=4.4,mk=False):
        L=x1-x0;c=(x0+x1)/2;b.box((c,y,z),(L,w,.6),"darkconcrete");b.box((c,y,z+h),(L,w+.6,.35),"metal")
        for x in np.arange(x0,x1+.1,4.1):
            for s in(-1,1):b.box((x,y+s*w/2,z+h/2),(.22,.22,h),"metal")
        for i,x in enumerate(np.arange(x0,x1-4,4.1)):
            for s in(-1,1):b.tube([(x,y+s*(w/2+.1),z+(0 if i%2 else h)),(x+4.1,y+s*(w/2+.1),z+(h if i%2 else 0))],.10,"metal",6)
        for s in(-1,1):b.box((c,y+s*w/2,z+1.1),(L,.06,.07),"steel");b.box((c,y+s*(w/2-.4),z+h-.3),(L-1,.12,.08),glow(WARM if not mk else AMBER,7))
        b.box((c,y,z-.36),(L,.2,.1),glow([PALE,AMBER][mk],3))
        for i in range(3):lamp("AREA",(x0+(i+.5)/3*L,y,z+h-.5),WARM,900,(L/3,1.5),(0,0,-1));air((x0+(i+.5)/3*L,y,z+2),WARM,.5,5)
        for s in(-1,1):b.tube(sag((x0,y+s*w/2,z-.5),(x1,y+s*w/2,z-.5),1.2),.12,"rubber",6)
        q=np.random.default_rng(int(y))
        for i in range(10):x=q.uniform(x0+3,x1-3);person(b,(x,y+q.uniform(-1.6,1.6),z+.3),q.uniform(0,6),q,q.random()<.3)
        for i in range(8):b.box((q.uniform(x0+3,x1-3),y+q.choice([-1,1])*(w/2-.3),z+1.0),(1.4,.5,.6),"darkconcrete");M.leaves(b,q,(q.uniform(x0+3,x1-3),y+q.choice([-1,1])*(w/2+.1),z+1.0),(1.8,.5,.8),60,.3,.9)
    walk(206,58,-40,43);walk(292,124,-39,43);walk(414,44,-46,42,7,4.6,True);walk(130,96,-40,44);walk(163,47.6,-40,44,5,4.2,True);walk(318,67,-40,43,5)
    for y,z,d in((60,190,5),(61.5,188.5,6),(150,116,6),(151,115,7),(185,100,5),(248,96,6),(249,95.4,7),(335,74,5),(336,73,6),(392,54,4),(446,26,3),(447,25.4,3.4)):
        b.tube(sag((-40,y,z+r.uniform(-3,3)),(42,y+r.uniform(-8,8),z+r.uniform(-3,3)),d,24),.06,"rubber",6)
    for y,z in((170,72),(268,46),(352,39),(430,25)):   # festoons of bulbs
        p=sag((-40,y,z),(42,y+4,z+2),5,42);b.tube(p,.03,"rubber",5)
        for v in p[1:-1:1]:b.sphere(v-[0,0,.35],.16,glow(AMBER,26),8)
        air(p[21],AMBER,.35,14)
    b.obj()
def person(b,c,a,q,brolly=False,s=1.0,m="coat"):
    """A figure in a hooded rain cape. Mostly a silhouette, so the shape does the work."""
    global LEGS
    try:LEGS
    except NameError:
        with bpy.data.libraries.load(os.environ["NEON_HUM"],link=False) as(f,t):t.objects=["GEO-body_male_realistic"]
        me=t.objects[0].data;v=np.zeros(len(me.vertices)*3,"f4");me.vertices.foreach_get("co",v);v=v.reshape(-1,3);v[:,2]-=v[:,2].min();h=v[:,2].max();v*=1.74/h
        f4=[list(p.vertices) for p in me.polygons if len(p.vertices)==4 and max(v[i][2] for i in p.vertices)<1.0 and max(abs(v[i][0]) for i in p.vertices)<(.30 if min(v[i][2] for i in p.vertices)<.5 else .19)];f3=[list(p.vertices) for p in me.polygons if len(p.vertices)==3 and max(v[i][2] for i in p.vertices)<1.0 and max(abs(v[i][0]) for i in p.vertices)<(.30 if min(v[i][2] for i in p.vertices)<.5 else .19)]
        LEGS=(v,f4,f3)
    v,f4,f3=LEGS;c=np.asarray(c,"f4");st=q.uniform(-.10,.10);w=v.copy();w[:,1]+=np.where(w[:,0]>0,1,-1)*st*(1-np.clip(w[:,2]/.95,0,1));w[:,:2]*=1.12;b.add(spin(w*s,a)+c,f4,"rubber",smooth=True)
    S=MB("_");k=30;an=np.arange(k)/k*TAU;prof=[(.56,.33,.25,0),(.70,.315,.235,0),(.95,.29,.215,0),(1.18,.275,.20,0),(1.33,.262,.175,0),(1.42,.215,.14,.0),(1.475,.135,.115,.01),(1.52,.125,.128,.02),(1.60,.128,.142,.02),(1.70,.122,.140,.012),(1.77,.09,.11,-.01),(1.80,.03,.04,-.02)]
    V=[np.c_[np.cos(an)*(x+.014*np.sin(an*9+z*3)*(z<1.3)),np.sin(an)*(y+.012*np.sin(an*7+z*4)*(z<1.3))+o+.02*(z>1.5),np.full(k,z)] for z,x,y,o in prof];i=np.arange(len(prof)-1)[:,None]*k;j=np.arange(k);jj=(j+1)%k
    b.add(spin(np.concatenate(V).astype("f4")*s,a)+c,np.stack([i+j,i+jj,i+k+jj,i+k+j],-1).reshape(-1,4),m,smooth=True)
    f=spin([[0,.088,1.60]],a)[0]*s+c;b.sphere(f,.078*s,"black",10)
    if brolly:
        n=16;an=np.arange(n)/n*TAU;h=1.98*s;o=spin([[.16,.10,0]],a)[0]
        rings=[(0,.30),(.22,.27),(.40,.20),(.54,.09),(.60,.02)];V=np.concatenate([np.c_[np.cos(an)*x*(1+.03*np.cos(an*8)),np.sin(an)*x*(1+.03*np.cos(an*8)),np.full(n,h+z)] for x,z in rings]).astype("f4")+c+o;i=np.arange(4)[:,None]*n;j=np.arange(n);jj=(j+1)%n
        b.add(V,np.stack([i+j,i+jj,i+n+jj,i+n+j],-1).reshape(-1,4),"brolly",smooth=True);b.tube([c+o+[0,0,1.15*s],c+o+[0,0,h+.3]],.012,"steel",6)
@material("brolly")
def _(g):
    P=g.geo()["Position"];c=g.white(g.vec(g.floor(g.mul(g.xyz(P)[0],.6)),g.floor(g.mul(g.xyz(P)[1],.6)),7));a=g.mix(g.gt(c[0],.35),(.035,.045,.05),(.50,.52,.50));a=g.mix(g.gt(c[0],.72),a,(.42,.05,.035));t=g.n("ShaderNodeBsdfTranslucent");g.put(t.inputs[0],a);return g.mixs(.45,g.pbr(a,.25,coat=.4),t.outputs[0])
def docks():
    """Quays along both banks: stalls, lamps, steps, piles and moored boats."""
    b=MB("docks");q=np.random.default_rng(17)
    for s,x0 in((-1,-39.5),(1,41)):
        w=9.5;cx=x0-s*w/2*1.0;b.box((cx,255,.9),(w,470,1.4),"darkconcrete");b.box((x0-s*w,255,1.66),(.35,470,.16),"concrete");ex=x0-s*w
        for y in np.arange(24,490,5.2):b.tube([(ex-s*.1,y,-3),(ex-s*.1,y,2.5)],.17,"trunk",8);b.box((ex-s*.15,y+2.6,.8),(.3,.5,1.0),"rubber")
        y=60
        while y<484:
            L=q.uniform(4,7)
            if q.random()<.74:
                z=1.6;sx=x0-s*2.0;b.box((sx,y,z+.55),(2.6,L*.9,1.1),"corr");f=ex+s*3.0
                b.add([[sx+s*1.3,y-L/2,z+3.4],[sx+s*1.3,y+L/2,z+3.4],[f,y+L/2,z+2.55],[f,y-L/2,z+2.55]],[[0,1,2,3]],"awn%d"%q.integers(4))
                for o in(-.45,.45):b.box((f,y+o*L,z+1.25),(.07,.07,2.5),"steel")
                n=int(L/1.1)
                for i in range(n):p=(f+s*.35,y-L/2+(i+.5)*L/n,z+2.2);b.sphere(p,.16,glow(AMBER if q.random()<.75 else WARM,110),8)
                for i in range(5):b.box((sx-s*q.uniform(.3,1.0),y+q.uniform(-.4,.4)*L,z+1.25),(.6,q.uniform(.4,.9),.35),q.choice(["cloth2","cloth2","green"]))
                if q.random()<.62:lamp("POINT",(f+s*.4,y,z+2.0),AMBER,650,.2)
                air((f,y,z+2),AMBER,.09,3.5,900)
                for i in range(q.integers(0,4)):person(b,(ex+s*q.uniform(1.0,2.6),y+q.uniform(-.6,.6)*L,z),q.uniform(0,6.3),q,q.random()<.5)
            else:
                b.tube([(ex+s*.7,y,1.6),(ex+s*.7,y,6.4),(ex+s*.3,y,6.9),(ex-s*.7,y,6.9)],.06,"steel",8);b.box((ex-s*.6,y,6.82),(.7,.2,.09),glow(AMBER,90));lamp("SPOT",(ex-s*.6,y,6.7),AMBER,2600,.15,(0,0,-1),120);air((ex-s*.6,y,6.6),AMBER,.30,1.6,1200)
                if q.random()<.6:palm(b,(x0-s*4.5,y+2,1.6),q.uniform(5,8),q)
            y+=L+q.uniform(.5,2.5)
        y=40
        while y<478:
            if q.random()<.8:C.boat(b,(ex-s*q.uniform(2.2,3.2),y,.05),q.normal(0,.06)+(math.pi if q.random()<.5 else 0),q.uniform(7,11),q.random()<.55)
            y+=q.uniform(11,22)
    # the harbour mouth: a pier head on each side, a light tower, boats riding at anchor
    for s,x in((-1,-30),(1,34)):
        b.box((x,497,.8),(12,16,1.6),"darkconcrete");b.lathe([(1.5,1.6),(1.1,8),(1.0,9.5),(1.5,9.6),(1.5,10),(.9,10),(.9,11.8),(1.2,11.9),(0,13)],"concrete",(x+s*1,501,0),20);b.lathe([(.8,10.2),(.8,11.6)],glow(CORAL if s<0 else (.25,1,.62),16),(x+s*1,501,0),16);air((x+s,501,11),CORAL if s<0 else (.25,1,.62),.5,2)
        for i in range(4):b.tube([(x-4+i*2.6,505,-3),(x-4+i*2.6,505,3)],.2,"trunk",8)
    for x,y,a,L,cab in((-50,712,.5,10,True),(-58,742,-.3,12,True),(-22,800,1.2,9,False),(6,752,-.6,11,True),(30,860,.2,12,True),(-95,700,.8,10,False),(-80,900,-.2,14,True),(74,980,.7,13,True),(-150,830,.4,12,True)):C.boat(b,(x,y,.05),a,L,cab)
    for x,y,L,a in((620,1500,90,.3),(1250,2300,150,1.3),(980,3300,120,.1),(2100,3900,190,1.2),(1700,1500,70,-.5),(2600,2600,160,.8),(420,2650,60,1.4)):
        t=np.array([math.cos(a),math.sin(a),0]);b.box((x,y,4),(L,L*.15,9),"black",a);e=t*L*.34;b.box((x+e[0],y+e[1],15),(L*.13,L*.13,16),"black",a)
        for i in range(int(L/7)):p=t*(i/(L/7)-.5)*L*.94;b.box((x+p[0],y+p[1],10.5),(1.1,1.1,1.1),glow(AMBER if i%4 else WARM,16),a)
        for h in(13,17,21):b.box((x+e[0],y+e[1],h),(L*.135,L*.135,1.1),glow(WARM,3.0),a)
        b.box((x+e[0],y+e[1],30),(1.6,1.6,1.6),glow(PALE,26));b.box((x-e[0]*1.3,y-e[1]*1.3,18),(1.4,1.4,1.4),glow(CORAL,26))
    b.obj()
@material("cloth2")
def _(g):P=g.geo()["Position"];c=g.white(g.vec(g.floor(g.mul(g.xyz(P)[0],2)),g.floor(g.mul(g.xyz(P)[1],2)),1))[1];return g.pbr(g.mix(.45,g.mulc(c,.5),(.25,.16,.07)),.6)
for i,(a,c) in enumerate((((.30,.035,.025),(.36,.31,.24)),((.025,.13,.13),(.34,.31,.25)),((.42,.20,.04),(.30,.05,.03)),((.36,.33,.27),(.36,.33,.27)))):
    @material(f"awn{i}")
    def _(g,a=a,c=c):
        u=g.xyz(g.geo()["Position"])[1];k=g.mix(g.gt(g.frac(g.mul(u,1.1)),.5),a,c);k=g.mulc(k,g.rng(g.noise(g.geo()["Position"],1.6,4),.3,.7,.6,1.1));t=g.n("ShaderNodeBsdfTranslucent");g.put(t.inputs[0],k);return g.mixs(.6,g.pbr(k,.3,coat=.3),t.outputs[0])

# ---------- the hologram: a hibiscus above the florist's roof ----------
FLOWER=(51,150,220)
@material("holo_petal")
def _(g):
    u,v,_=g.xyz(g.uv());P=g.geo()["Position"];L=g.n("ShaderNodeLayerWeight");L.inputs[0].default_value=.32
    vein=g.sm(.10,.0,g.op("ABSOLUTE",g.sub(g.frac(g.add(g.mul(u,g.lerp(v,5,8)),g.mul(v,.5))),.5)));edge=g.op("MAXIMUM",g.sm(.035,0,g.op("ABSOLUTE",g.sub(g.op("ABSOLUTE",g.sub(u,.5)),.492))),g.sm(.965,.995,v))
    scan=g.rng(g.op("SINE",g.mul(g.xyz(P)[2],14.0)),-1,1,.35,1);base=g.rng(v,0,1,1.5,.35);e=g.add(g.mul(vein,.55),g.add(g.mul(edge,2.0),g.add(g.mul(base,.20),g.mul(L.outputs["Facing"],.55))));flick=g.rng(g.noise(P,.25,3),.3,.7,.6,1.15)
    f=g.n("ShaderNodeGroup");f.node_tree=fog_group();c=g.mix(g.sm(.0,.35,v),(1.0,.52,.20),(1.0,.135,.115));return g.adds(g.clear((.93,.95,.95)),g.emit(c,g.mul(e,scan,flick,f.outputs[1],1.15)))
@material("holo_core")
def _(g):
    f=g.n("ShaderNodeGroup");f.node_tree=fog_group();return g.adds(g.clear(),g.emit((1.0,.58,.22),g.mul(2.2,f.outputs[1])))
def flower(at=FLOWER,size=1.0,name="flower"):
    b=MB(name);cx,cy,cz=(0,0,0);n=5;U=np.linspace(-1,1,33);V=np.linspace(0,1,41);tilt=math.radians(62)
    for i in range(n):
        a=i/n*TAU+.3;pts=[]
        for v in V:
            w=(.10+1.02*v**.75*(1-.42*max(0,v-.62)/.38*max(0,v-.62)/.38*1.6))*8.4*math.sin(math.pi*min(1,.12+v*.80))**.55
            for u in U:
                R_=v*15.4*(1-.10*u*u*v)+.35*math.sin(u*9)*v**4;z=.73*(9.5*v**1.5-5.2*v**3.2+2.0*u*u*v-.8*math.sin(u*7+i)*v**3+1.6*u*v);pts.append((R_,u*w*.98,z))
        p=np.array(pts,"f4");p=spin(p,a);p=np.c_[p[:,0],p[:,1]*math.cos(tilt)-p[:,2]*math.sin(tilt),p[:,1]*math.sin(tilt)+p[:,2]*math.cos(tilt)]+[cx,cy,cz]
        k=len(U);I_=np.arange(len(V)-1)[:,None]*k;J=np.arange(k-1);f=np.stack([I_+J,I_+J+1,I_+k+J+1,I_+k+J],-1).reshape(-1,4);uu=np.tile((U+1)/2,len(V));vv=np.repeat(V,k);b.add(p,f,"holo_petal",np.stack([uu[f],vv[f]],-1),smooth=True)
    d=np.array([0,-math.sin(tilt),math.cos(tilt)]);e=np.array([.35,0,.35]);t=np.linspace(0,1,16)[:,None];S=np.array([cx,cy,cz])+d*t*15.4+e*t*t*5;b.tube(S,.32,"holo_core",10);q=np.random.default_rng(1)
    for i in range(70):s=S[min(15,int(9+q.random()*7))];o=q.normal(0,1,3);o/=np.linalg.norm(o);b.tube([s,s+o*1.2],.05,"holo_core",4);b.sphere(s+o*1.25,.18,"holo_core",6)
    for i in range(len(b.v)):b.v[i]=(b.v[i]*size+np.asarray(at)).astype("f4")
    b.obj()
    if size>1:air(at,(1,.22,.16),3.2,14*size,5000);lamp("POINT",at,(1,.20,.15),260000,20);return
    cx,cy,cz=at
    lamp("POINT",(cx,cy-9,cz),(1,.20,.15),17000,6);lamp("POINT",(cx-6,cy-2,cz-14),(1,.22,.16),24000,6);air((cx,cy-4,cz),(1,.20,.15),4.2,12)
    p=MB("projector");p.lathe([(3.4,0),(3.2,1.4),(2.2,1.9),(2.0,1.5)],"metal",(cx+8,cy,202.3),28);p.lathe([(0,1.7),(2.0,1.7)],glow((1,.4,.3),9),(cx+8,cy,202.3),28);p.obj()

# ---------- the platform ----------
@material("deck")
def _(g):
    uv=g.v("SCALE",g.obj(),scale=1/40.0);uv=g.v("ADD",uv,(.5,.5,0));P=g.obj();x,y,_=g.xyz(P)
    c,rr,n=tex(g,"asphalt_02",.33,P);c2,r2,_n=tex(g,"concrete_floor_worn_001",.21,P);c=g.mulc(g.mix(.35,c,c2),.36);big=g.noise(P,.16,5,.6,.4);mid=g.noise(P,.9,5,.65);oil=g.sm(.60,.74,g.noise(g.v("ADD",P,(31,7,0)),.5,5,.6));c=g.mix(g.mul(oil,.7),c,(.010,.011,.012))
    joint=g.op("MAXIMUM",g.lt(g.op("ABSOLUTE",g.sub(g.frac(g.div(x,5.72)),.5)),.0028),g.lt(g.op("ABSOLUTE",g.sub(g.frac(g.div(y,6.5)),.5)),.0025))
    worn=g.mul(g.sub(g.noise(P,2.6,8,.72),.5),1.15)
    def paint(f,thr):s=g.img(f"{W}/signs/{f}.png",uv,False,"CLIP","Cubic")[0];return g.sm(.47,.53,g.sub(s,g.op("MAXIMUM",g.sub(worn,thr),0)))
    a=g.mul(paint("deck_white",.10),g.rng(mid,.3,.6,.62,1));b=g.mul(paint("deck_amber",.12),g.rng(mid,.3,.6,.62,1));c=g.mix(a,c,g.mulc((.44,.44,.42),g.rng(big,.3,.7,.7,1.05)));c=g.mix(b,c,(.52,.215,.030));c=g.mix(joint,c,(.006,.007,.007));glowp=g.v("ADD",g.mulc((.62,.80,.80),g.mul(a,.085)),g.mulc((1.0,.42,.08),g.mul(b,.07)))   # the paint holds a little light of its own
    # rain finds the low places: standing water with ring ripples, a dark wet film nearly everywhere else
    low=g.add(g.mul(big,.80),g.mul(mid,.20));pud=g.sm(.500,.516,low);film=g.sm(.40,.50,low)
    def rings(s,o):
        v=g.voro(g.v("ADD",g.v("MULTIPLY",P,(1,1,0)),o),s);d=g.div(v[0],s);q=g.xyz(v[1]);R0=g.mul(q[0],.20);return g.mul(g.op("SINE",g.mul(g.sub(d,R0),190)),g.op("EXPONENT",g.mul(g.pow(g.div(g.sub(d,R0),.022),2),-1)),g.sub(1,q[0]))
    rip=g.add(rings(2.4,(0,0,0)),g.add(rings(3.3,(5,9,0)),rings(4.6,(2,3,0))));flat=g.bump(rip,.34,.0022)
    nn=g.n("ShaderNodeMix",data_type="VECTOR");g.put(nn.inputs[0],pud);g.put(nn.inputs[4],n);g.put(nn.inputs[5],flat)
    dark=g.lerp(pud,g.lerp(film,.90,.55),.30);ro=g.lerp(pud,g.lerp(film,g.mul(rr,.62),g.mul(rr,.30)),.012);return g.pbr(g.mulc(c,dark),ro,0,nn.outputs[1],glowp,1.0,spec=.55,coat=g.mul(film,.35),coatr=.09)
def platform():
    z=DECK;b=MB("platform");b.add([[-17.2,-19.5,z],[17.2,-19.5,z],[17.2,19.5,z],[-17.2,19.5,z]],[[0,1,2,3]],"deck");o=b.obj();o.name="platform"
    b=MB("platform kit");b.box((0,0,z-.9),(34.6,39.2,1.78),"darkconcrete")
    for y in np.arange(-19,19.6,3.2):b.box((0,y,z-2.4),(33.6,.5,1.4),"metal")
    for x in(-14,-7,0,7,14):b.box((x,0,z-2.5),(.5,38,1.6),"metal")
    b.prism(rect(30,28,(0,-8)),-5,z-3,"facade","roof",b=(.37,.3,.5,1))
    # front lip and safety net
    b.box((0,19.62,z+.07),(34.8,.30,.24),"steel")
    for x in np.arange(-16.4,16.5,2.05):b.tube([(x,19.7,z-.1),(x,21.3,z+.12)],.045,"steel",6)
    for k in range(9):b.tube([(-16.6,19.85+k*.17,z-.08+k*.022),(16.6,19.85+k*.17,z-.08+k*.022)],.010,"steel",4)
    for x in np.arange(-16.4,16.5,.21):b.tube([(x,19.8,z-.08),(x,21.25,z+.11)],.008,"steel",4)
    b.tube([(-16.6,21.32,z+.12),(16.6,21.32,z+.12)],.035,"steel",8)
    # low rail on the two long sides and behind
    for s in(-1,1):
        X=s*17.05;b.box((X,0,z+.10),(.30,39,.24),"concrete")
        for y in np.arange(-19,18.4,2.08):b.box((X,y,z+.62),(.07,.07,1.0),"steel");b.box((X,y,z+.235),(.2,.2,.03),"steel")
        for h,rad in((1.12,.034),(.80,.012),(.50,.012)):b.tube([(X,-19,z+h),(X,17.9,z+h)],rad,"steel",8)
    # guide lights
    def dome(x,y,c,k):
        b.lathe([(.15,0),(.145,.045),(.10,.075)],"steel",(x,y,z+.0),18);b.lathe([(.098,.07),(.085,.115),(.045,.14),(0,.146)],glow(c,k),(x,y,z),18);lamp("POINT",(x,y,z+.30),c,16,.05);air((x,y,z+.14),c,.0045,.10,60)
    for i in range(16):t=(i+.5)/16*TAU;dome(9.35*math.cos(t),4.6+9.35*math.sin(t),AMBER,60)
    for x in np.arange(-15,15.1,3.0):dome(x,18.1,PALE,60)
    for s in(-1,1):
        for y in np.arange(-16,17,4.0):dome(s*15.5,y,AMBER,50)
    # floodlight masts
    for x,y,tx,c,w in((-15.9,15.2,.55,AMBER,5200),(15.9,-3.0,-.6,(1,.60,.26),3600),(-15.9,-9,.6,AMBER,2600)):
        b.tube([(x,y,z),(x,y,z+6.4)],[.10,.07],"steel",10);b.box((x,y,z+.3),(.5,.4,.6),"metal");s=1 if x<0 else -1
        for k in(-1,1):b.box((x+s*.22,y+k*.42,z+6.3),(.34,.62,.46),"metal");b.add([[x+s*.41,y+k*.42-.26,z+6.08],[x+s*.41,y+k*.42+.26,z+6.08],[x+s*.36,y+k*.42+.26,z+6.48],[x+s*.36,y+k*.42-.26,z+6.48]],[[0,1,2,3]],glow(c,150))
        b.tube([(x,y-.02,z+6.0),(x,y+.05,z+3),(x,y-.02,z+.6)],.02,"rubber",6);lamp("SPOT",(x+s*.6,y,z+6.2),c,w,.35,(s*.85,-.12 if y>0 else .1,-.62),95);air((x+s*.5,y,z+6.25),c,.055,.42,140)
    # wind sock, lit from its ring
    b.tube([(-15.2,18.6,z),(-15.2,18.6,z+5.2)],.045,"steel",8);t=np.linspace(0,1,10);w=np.c_[-15.2+.15+2.3*t,18.6+.1*np.sin(t*5),z+5.05-.55*t**1.7];b.tube(w,.27-.12*t,"sock",16);b.sphere((-15.2,18.6,z+5.35),.09,glow(CORAL,60),10)
    # service corner: cabinet with a small screen, hoses out to the drone, cones
    b.box((14.6,8.6,z+.95),(1.5,.75,1.9),"green");b.box((14.6,8.6,z+1.94),(1.7,.95,.08),"metal");b.box((13.84,8.6,z+1.35),(.03,.42,.3),glow(TEAL,7));b.box((13.84,8.75,z+.95),(.03,.05,.05),glow(AMBER,40));lamp("AREA",(13.7,8.6,z+1.35),(.2,.8,.85),6,(.4,.3),(-1,0,-.2))
    for k,(rad,m) in enumerate(((.045,"rubber"),(.034,"rubber"),(.026,"hose"))):
        u=np.linspace(0,1,40);x=13.8-6.9*u;y=8.3+k*.16+.2*u+1.1*np.sin(u*7+k*.8)*(1-u)*u*3;b.tube(np.c_[x,y,np.full(40,z+rad)+np.where(u>.94,(u-.94)*13,0)+np.where(u<.03,(.03-u)*18,0)],rad,m,10)
    for x,y in((3.0,6.2),(10.8,4.9),(3.2,13.4),(11.6,13.6)):
        b.box((x,y,z+.02),(.36,.36,.035),"rubber");b.lathe([(.135,.035),(.088,.30),(.076,.30),(.076,.38),(.055,.50),(.035,.62),(0,.625)],"cone",(x,y,z),20)
    b.obj()
    d=C.cargo();o=d.obj(loc=(6.9,9.2,z),rot=math.radians(158));o.name="drone"
    from mathutils import Matrix
    M4=o.matrix_basis
    for s in(-1,1):
        f=M4@__import__("mathutils").Vector((s*.34,2.72,1.30));t=M4.to_3x3()@__import__("mathutils").Vector((s*.10,1,-.13));l=lamp("SPOT",f,PALE,900,.06,t,46);air(f,PALE,.030,.16,120)
    lamp("AREA",(6.9,9.2,z+.5),WARM,46,(1,1.6),(0,0,-1));air((6.9,9.2,z+1),WARM,.02,1.2,120)
    q=np.random.default_rng(4);b=MB("crew");person(b,(4.9,17.0,z),1.9,q);person(b,(-7.6,17.5,z),.12,q,True);b.obj()
@material("hose")
def _(g):return g.pbr((.40,.14,.02),.45)
@material("cone")
def _(g):z=g.xyz(g.geo()["Position"])[2];k=g.mul(g.gt(z,DECK+.30),g.lt(z,DECK+.38));return g.pbr(g.mix(k,(.62,.12,.02),(.7,.7,.66)),.45)
@material("sock")
def _(g):x=g.xyz(g.geo()["Position"])[0];k=g.gt(g.frac(g.div(g.add(x,15.05),.92)),.5);c=g.mix(k,(.75,.16,.05),(.72,.70,.64));return g.pbr(c,.8,emit=c,estr=.55)
def ph(name,loc,rot=0,s=1.0,pick=None):
    """Drop in a Poly Haven model (CC0)."""
    key="ph_"+name+(pick or "");col=bpy.data.collections.get(key)
    if not col:
        with bpy.data.libraries.load(f"{POL}/models/{name}/{name}.blend",link=False) as(a,b):b.objects=list(a.objects)
        col=bpy.data.collections.new(key);obs=[o for o in b.objects if o and o.type=="MESH" and (not pick or pick in o.name)]
        for o in obs:
            col.objects.link(o);o.hide_render=False
            for sl in o.material_slots:
                if sl.material:
                    fogged(sl.material)
                    for n in sl.material.node_tree.nodes:
                        if n.type=="BSDF_PRINCIPLED" and not n.inputs["Roughness"].is_linked:n.inputs["Roughness"].default_value=.35
    o=bpy.data.objects.new(name,None);o.instance_type="COLLECTION";o.instance_collection=col;bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler[2]=rot;o.scale=(s,s,s);return o
def dressing():
    z=DECK
    for n,x,y,a,s in(("tool_cart",12.4,6.6,.6,1),("metal_tool_chest",13.0,10.6,1.8,1),("barrel_03",15.4,11.4,0,1),("barrel_03",15.7,12.4,2,1),("propane_tank",15.6,6.6,1,1),("utility_box_01",-16.2,-2,1.57,1),("power_box_01",-16.3,6.2,1.57,1),("plastic_crate_01",12.2,8.2,.3,1),("plastic_crate_02",12.9,8.0,1.3,1),("hand_truck",10.9,8.9,.7,1),("old_military_compressor",14.9,1.0,1.7,1),("metal_jerrycan",12.1,9.6,.4,1),("lifebuoy",-16.7,10.5,1.57,1.4),("portable_generator",-15.3,-6.0,1.5,1),("metal_jerrycan",12.5,9.9,2.4,1)):
        if n:ph(n,(x,y,z),a,s)
# ---------- traffic ----------
def lanes():
    """Paths in the air: (points, vehicles, speed in loops over the film, kind weights)."""
    L=[]
    def ln(p,n,v,far=False,jit=1.0):L.append(dict(p=p,n=n,v=v,far=far,j=jit))
    ln([(-17,-80,168),(-17,60,160),(-16,250,150),(-17,430,132),(-60,620,120),(-420,900,120),(-900,1500,130)],64,.11);ln([(19,560,104),(19,420,112),(20,250,122),(20,80,130),(20,-90,134)],24,.16)
    ln([(-21,-60,92),(-21,200,86),(-21,430,80),(-120,640,80),(-420,1200,90)],34,.10);ln([(22,520,64),(22,300,70),(22,60,74),(22,-60,74)],20,.15)
    ln([(15,-60,184),(15,60,178),(14,180,150),(17,330,96),(20,520,60)],34,.12);ln([(-16,520,58),(-17,330,80),(-19,180,118),(-18,40,150)],30,-.13);ln([(-24,40,60),(-23,250,40),(-22,470,26)],22,.09);ln([(24,470,34),(24,250,38),(25,40,52)],22,.10)
    ln([(-300,208,172),(-60,205,170),(60,203,168),(330,200,160)],22,.13);ln([(330,266,92),(60,267,94),(-60,268,96),(-300,270,100)],22,.13);ln([(-300,345,112),(0,344,110),(320,343,104)],20,.12)
    for y0,z0,v in((900,150,.03),(930,190,-.03),(1100,110,.03),(1350,230,-.025),(1700,140,.02)):ln([(-2100,y0+500,z0+30),(-900,y0+120,z0),(-420,y0+60,z0),(-300,y0-260,z0-10),(-330,-300,z0)],70,v,True,3)
    ln([(-620,700,170),(-560,1300,165),(-420,1900,140),(60,2350,110),(700,2500,120),(1500,2600,160)],90,.03,True,3);ln([(1500,2350,190),(500,2200,140),(-260,1850,170),(-470,1200,200),(-520,600,200)],80,.03,True,3)
    ln([(2400,1400,260),(900,1500,230),(-300,1350,300),(-1300,1500,330)],46,.025,True,4)
    return L
def traffic():
    n=sum(l["n"] for l in LN);o=M.instancer("traffic",np.zeros((n,3)),np.zeros((n,3)),[2 if l["far"] else int(r.random()<.35) for l in LN for _ in range(l["n"])],C.flyers());return o
LN=lanes()
def place(k):
    """Move everything that flies. k is the position in the film, 0..1."""
    q=np.random.default_rng(77);P_=[];R_=[]
    for l in LN:
        p=np.array(l["p"],"f4");u=np.linspace(0,len(p)-1,240);pp=np.stack([np.interp(u,np.arange(len(p)),p[:,i]) for i in range(3)],-1)
        for _ in range(2):pp[1:-1]=(pp[:-2]+pp[1:-1]*2+pp[2:])/4
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pp,axis=0),axis=1))];n=l["n"];s=((np.arange(n)+q.uniform(-.33,.33,n))/n+l["v"]*k)%1;s=s*d[-1];x=np.stack([np.interp(s,d,pp[:,i]) for i in range(3)],-1);y=np.stack([np.interp(np.clip(s+3,0,d[-1]),d,pp[:,i]) for i in range(3)],-1)-np.stack([np.interp(np.clip(s-3,0,d[-1]),d,pp[:,i]) for i in range(3)],-1)
        x+=q.uniform(-1,1,(n,3))*np.array([1.1,1.1,1.6])*l["j"];a=np.arctan2(-y[:,0],y[:,1])+(math.pi if l["v"]<0 else 0);P_.append(x);R_.append(np.c_[np.zeros(n),np.zeros(n),a])
    life.place(k)
    o=bpy.data.objects.get("traffic")
    if o:
        me=o.data;me.vertices.foreach_set("co",np.concatenate(P_).astype("f4").ravel());me.attributes["rot"].data.foreach_set("vector",np.concatenate(R_).astype("f4").ravel());me.update();o.update_tag()
    s=bpy.data.objects.get("shuttle")
    if s:
        t=np.clip((k-.03)/.36,0,1);f=lambda a:float(np.interp(t,np.linspace(0,1,7),a))
        s.location=(f([13,13,12.5,12,13,18,30]),f([47,46,45,44,46,56,78]),DECK+f([-34,-19,-6.5,2.5,10.5,19,30]));s.rotation_euler=(math.radians(f([6,6,5,4,0,-6,-9])),math.radians(f([3,3,2,0,-6,-12,-14])),math.radians(f([128,126,121,112,92,62,38])))
    f=bpy.data.objects.get("flower")
    if f:
        from mathutils import Matrix,Vector;c=Vector(FLOWER);f.matrix_world=Matrix.Translation(c)@Matrix.Rotation(math.radians(-14+26*k),4,"Z")@Matrix.Translation(-c)
def extra(k):
    """Lights that travel, for the finishing pass."""
    from mathutils import Vector
    s=bpy.data.objects.get("shuttle");out=[]
    if s and k<.45:
        m=s.matrix_world
        for x in(-.5,.5):p=m@Vector((x,7.2,-.35));out.append(dict(p=list(p),c=PALE,e=.20,r=.4,far=900))
        p=m@Vector((0,1,-2));out.append(dict(p=list(p),c=WARM,e=.10,r=1.5,far=900))
    return out
def ship():
    o=C.shuttle().obj();o.name="shuttle";o.rotation_mode="XYZ"
    for x in(-.5,.5):
        l=lamp("SPOT",(x,7.2,-.4),PALE,26000,.12,(0,1,-.42),44);l.parent=o
    l=lamp("AREA",(0,1,-1.7),WARM,700,(1.6,6),(0,0,-1));l.parent=o
def build():
    towers();signs();bridges();docks();flower();platform();dressing();ship();traffic();life.build(sys.modules[__name__]);flower((-330,1000,205),2.7,"city flower")
    from mathutils import Vector;l=bpy.data.lights.new("cloudlight","SUN");l.color=(.42,.74,.86);l.energy=.10;l.angle=math.radians(40);o=bpy.data.objects.new("cloudlight",l);bpy.context.scene.collection.objects.link(o);o.rotation_euler=Vector((-.5,.42,-.76)).to_track_quat("-Z","Y").to_euler();place(0)
    json.dump(LIGHTS,open(f"{W}/lights.json","w"));print("lights",len(LIGHTS))
