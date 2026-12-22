"""The section images.  blender -b city.blend -P stills.py -- <market|bay|dawn> <out.exr> <width> <height> <samples> [tall]
   market: a terrace street in the rain. bay: a maintenance bay open to the harbour. dawn: needs a scene built with NEON_MOOD=dawn."""
import bpy,sys,os,math,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index("--")+1:];KIND,FILE=A[0],os.path.abspath(A[1]);WD,HT,SPP=int(A[2]),int(A[3]),A[4];TALL=len(A)>5
sys.argv=["x","--",os.path.dirname(FILE) or ".","d","999",str(WD),SPP];exec(open(HERE+"/render.py").read().split("os.makedirs(out")[0])
from mathutils import Vector
from kit import *
import modules as M,craft as CR
reef.LIGHTS.clear();lamp,air,ph,person=reef.lamp,reef.air,reef.ph,reef.person;q=np.random.default_rng(12)
def cam_at(p,look,fov,focus=None,stop=2.8):
    cam.data.sensor_fit="HORIZONTAL" ;cam.data.angle=math.radians(fov);cam.data.clip_start=.05;cam.data.clip_end=60000
    cam.matrix_world=Matrix.Translation(p)@(Vector(look)-Vector(p)).to_track_quat("-Z","Y").to_matrix().to_4x4()
    if focus:cam.data.dof.use_dof=True;cam.data.dof.focus_distance=focus;cam.data.dof.aperture_fstop=stop;cam.data.dof.aperture_blades=8
def heap(names,c,w,d,n,h=.10,s=1.0):
    """Fruit piled in a tray."""
    for i in range(n):
        x,y=q.uniform(-.5,.5)*w,q.uniform(-.5,.5)*d;z=h*(1-(2*x/w)**2*.6)*(1-(2*y/d)**2*.6)*q.uniform(.5,1);o=ph(names[i%len(names)],(c[0]+x,c[1]+y,c[2]+z),q.uniform(0,6),s*q.uniform(.85,1.15));o.rotation_euler=(q.uniform(-1,1),q.uniform(-1,1),q.uniform(0,6))
@material("noren")
def _(g):
    """Cloth strips hung over a counter."""
    P=g.geo()["Position"];x,y,z=g.xyz(P);k=g.white(g.vec(g.floor(g.mul(y,.42)),2,3))[0];c=g.mix(g.gt(k,.5),(.030,.10,.12),(.30,.045,.030));c=g.mulc(c,g.rng(g.noise(P,2.2,5),.3,.7,.5,1.15));t=g.n("ShaderNodeBsdfTranslucent");g.put(t.inputs[0],g.mulc(c,1.6));return g.mixs(.6,g.pbr(c,.7),t.outputs[0])
@material("bench")
def _(g):P=g.geo()["Position"];return g.pbr(g.mulc((.16,.095,.05),g.rng(g.noise(g.v("MULTIPLY",P,(9,1,9)),2,5),.3,.7,.45,1.3)),.42,coat=.3)
@material("wetstone")
def _(g):
    """Paving close to the camera: worn slabs, standing water, the ripples of rain."""
    P=g.geo()["Position"];c,r,n=tex(g,"concrete_floor_worn_001",.42,P);x,y,_=g.xyz(P);j=g.op("MAXIMUM",g.lt(g.frac(g.div(x,.9)),.014),g.lt(g.frac(g.add(g.div(y,1.35),g.mul(.5,g.floor(g.div(x,.9))))),.010));low=g.add(g.mul(g.noise(P,.55,5,.6),.8),g.mul(g.noise(P,2.4,4),.2));pud=g.sm(.485,.515,low)
    def rings(s,o):
        v=g.voro(g.v("ADD",g.v("MULTIPLY",P,(1,1,0)),o),s);d=g.div(v[0],s);k=g.xyz(v[1]);R0=g.mul(k[0],.13);return g.mul(g.op("SINE",g.mul(g.sub(d,R0),240)),g.op("EXPONENT",g.mul(g.pow(g.div(g.sub(d,R0),.016),2),-1)),g.sub(1,k[0]))
    f=g.bump(g.add(rings(3.6,(0,0,0)),rings(5.1,(4,7,0))),.30,.0016);m=g.n("ShaderNodeMix",data_type="VECTOR");g.put(m.inputs[0],pud);g.put(m.inputs[4],g.bump(g.mul(j,-1),.6,.01,n));g.put(m.inputs[5],f)
    b=g.mulc(g.mix(.4,c,(.13,.14,.14)),g.lerp(pud,.55,.16));return g.pbr(g.mix(j,b,(.01,.011,.011)),g.lerp(pud,g.mul(r,.34),.012),0,m.outputs[1],coat=.5,coatr=.07)
@material("raincoat")
def _(g):P=g.obj();k=g.rand();c=g.mix(g.gt(k,.5),(.012,.016,.019),(.020,.030,.034));c=g.mix(g.gt(k,.80),c,(.085,.018,.014));return g.pbr(c,.22,nor=g.bump(g.noise(g.v("MULTIPLY",P,(1,1,.3)),11,4),.6,.03),coat=.6,coatr=.12)
def market():
    """The food street on the thirty-metre terrace, seen from under an awning."""
    x0,z=-39.6,30.0;X=lambda u:x0+u;b=MB("market kit")
    b.add([[X(.9),222,z+.034],[X(11),222,z+.034],[X(11),330,z+.034],[X(.9),330,z+.034]],[[0,1,2,3]],"wetstone")
    for i,(y0,y1) in enumerate(((228.6,233.6),(234.4,239.8),(240.6,246.2),(247,252.4))):  # four modelled stalls along the wall side
        m=(y0+y1)/2;l=y1-y0;f=X(4.6);bk=X(1.4)
        b.box((bk,m,z+1.6),(.12,l,3.2),"bench");b.box((bk+.09,m,z+2.72),(.05,l*.9,.05),glow(WARM,16));b.box((f-.42,m,z+.46),(.78,l-.3,.86),"bench");b.box((f-.40,m,z+.93),(.98,l-.1,.07),"bench")
        for yy in(y0+.06,y1-.06):b.box((f+.05,yy,z+1.45),(.08,.08,2.9),"steel");b.box(((f+bk)/2-.3,yy,z+.55),(f-bk-.6,.05,1.1),"corr")
        a=[[bk,y0-.1,z+3.35],[bk,y1+.1,z+3.35],[f+1.5,y1+.1,z+2.62],[f+1.5,y0-.1,z+2.62]];b.add(a,[[0,1,2,3]],"canopy");b.add([a[3],a[2],[a[2][0],a[2][1],a[2][2]-.24],[a[3][0],a[3][1],a[3][2]-.24]],[[0,1,2,3]],"canopy");b.tube([a[3],a[2]],.028,"steel",8)
        for yy in(y0,y1):b.tube([(f+.05,yy,z+2.2),(f+1.45,yy,z+2.6)],.02,"steel",6)
        n=int(l/.62)
        for k in range(n):yy=y0+.35+(k+.5)*(l-.7)/n;h=q.uniform(.42,.56);w=.27;b.add([[f+.10,yy-w,z+2.62],[f+.10,yy+w,z+2.62],[f+.14+q.uniform(-.03,.05),yy+w,z+2.62-h],[f+.14+q.uniform(-.03,.05),yy-w,z+2.62-h]],[[0,1,2,3]],"noren")
        for k in range(3):  # bulbs over the counter
            yy=y0+(k+.5)*l/3;p=(f+.62,yy,z+2.26);b.tube([(p[0],yy,z+2.8),(p[0],yy,z+2.36)],.008,"rubber",4);b.lathe([(.03,.12),(.05,.09),(.05,.05),(.12,.0),(.13,-.02)],"steel",p,16);b.sphere((p[0],yy,p[2]-.03),.062,glow(AMBER,170),14);lamp("POINT",(p[0],yy,p[2]-.10),(1,.56,.22),95,.07);air(p,AMBER,.0035,.12,60)
        lamp("AREA",(bk+.7,m,z+2.6),WARM,210,(.3,l*.8),(.3,0,-1))
        ph(["wooden_display_shelves_01","steel_frame_shelves_01"][i%2],(bk+.36,y0+1.0,z+.03),1.571);ph(["steel_frame_shelves_01","wooden_display_shelves_01"][i%2],(bk+.36,y1-1.1,z+.03),1.571)
        for k in range(9):ph(["pot_enamel_01","brass_pot_01","cardboard_box_01","wicker_basket_02","wooden_bowl_01"][q.integers(5)],(bk+.36+q.uniform(-.08,.08),q.choice([y0+1.0,y1-1.1])+q.uniform(-.38,.38),z+.03+q.choice([.42,.83,1.24,1.62])),q.uniform(0,6),.8)
        for k,yy in enumerate(np.arange(y0+.45,y1-.3,.52)):  # trays along the counter
            t=(i*3+k)%6;c=(f-.34,yy,z+.97)
            if t in(0,3):ph("wicker_basket_01",c,1.571,1.15);heap(["food_lime_01"] if t else ["food_pomegranate_01"],(c[0],c[1],c[2]+.03),.27,.30,26 if t else 13,.12)
            elif t==1:ph("bananas",(c[0],c[1],c[2]+.05),1.2,1.0);ph("bananas",(c[0]+.1,c[1]+.1,c[2]+.12),2.6,.9)
            elif t==2:ph("wicker_basket_01",c,1.571,1.15);heap(["lemon"],(c[0],c[1],c[2]+.07),.26,.30,22,.11)
            elif t==4:ph("wicker_basket_01",c,1.571,1.15);heap(["food_lime_01"],(c[0],c[1],c[2]+.03),.26,.30,24,.11)
            else:ph("brass_pot_01",c,0,1.15)
        for k in range(3):ph(["wooden_crate_01","plastic_crate_01","wooden_crate_02","plastic_crate_02"][q.integers(4)],(f+.35,y0+.7+k*1.5+q.uniform(-.2,.2),z+.04),1.571+q.normal(0,.08))
        for k in range(2):ph(["metal_stool_02","wooden_stool_01"][i%2],(f+.85+q.uniform(0,.25),m+(-.9,.9)[k],z+.04),q.uniform(0,6))
        life.steam(b,(f-.2,m+q.uniform(-1,1),z+1.1),1.0,2.4,q,WARM,.22);v=MB("vendor");person(v,(bk+1.3,m+q.uniform(-.8,.8),z+.03),-1.5,q,False,1.0,"raincoat");v.obj()
    b.obj()
    for i,(u,y,a,br) in enumerate(((6.5,240.5,.2,True),(8.0,243.0,.15,True),(6.1,247.8,1.2,True),(8.6,250.5,3.2,True),(7.0,255.5,3.0,True),(7.9,259,.4,True),(9.0,264,3.3,True),(6.3,267,.2,True))):v=MB("walker");person(v,(X(u),y,z+.034),a,q,br,1.0,"raincoat");v.obj()
    ph("potted_plant_04",(X(10.2),233.2,z+.04),.4,1.3);ph("small_lpg_tank",(X(5.2),233.9,z+.04));ph("plastic_crate_02",(X(5.1),240.2,z+.04),.2)
    cam_at((X(8.4),226.6,z+1.62),(X(6.75),241,z+1.92),40 if TALL else 60,9.6,2.0);reef.place(.62);return .62
def bay():
    """A maintenance bay high on the harbour front. Everything is laid out facing +Y, then turned to look at the skyline."""
    old=set(bpy.data.objects);b=MB("bay kit");W_,D_,H_=30,26,9.6
    b.add([[-15,-14,0],[15,-14,0],[15,12,0],[-15,12,0]],[[0,1,2,3]],"bayfloor");b.box((0,-1,-.7),(31,26,1.3),"darkconcrete");b.box((0,12.0,.05),(30,.35,.18),"steel")
    for s in(-1,1):
        b.box((s*15.2,-1,H_/2),(.4,26,H_),"corr");b.box((s*14.9,-1,1.1),(.25,26,2.2),"darkconcrete")
        for y in np.arange(-13,12.1,5):b.box((s*14.7,y,H_/2),(.5,.4,H_),"metal");b.box((s*14.45,y,H_/2),(.06,.62,H_),"metal")
        b.box((s*14.0,11.7,H_/2),(2.4,.7,H_),"metal");b.box((s*12.9,11.35,H_/2),(.10,.10,H_-1.4),glow(AMBER,4))
    b.box((0,-1,H_+.25),(31,26,.4),"corr")
    for y in np.arange(-13,12.1,5):   # roof trusses
        for zz in(H_-.1,H_-1.3):b.box((0,y,zz),(30,.22,.2),"metal")
        for i,x in enumerate(np.arange(-14.5,14.6,1.45)):b.tube([(x,y,H_-1.3 if i%2 else H_-.1),(x+1.45,y,H_-.1 if i%2 else H_-1.3)],.05,"metal",6)
    b.box((0,11.7,H_-.55),(26,.8,1.5),"metal");b.lathe([(.62,-12.2),(.62,12.2)],"corr",(0,0,0),24);v=b.v[-1];b.v[-1]=np.c_[v[:,2],v[:,0]+10.9,v[:,1]+H_-1.1].astype("f4")
    for x in(-8.5,0,8.5):   # strip lights
        for y in(-9,-2.5,4):b.box((x,y,H_-1.75),(.32,3.6,.12),"metal");b.box((x,y,H_-1.83),(.16,3.4,.05),glow((1,.80,.56),16 if (x or y>-5) else 0.2));lamp("AREA",(x,y,H_-1.95),(1,.76,.50),620 if (x or y>-5) else 12,(.2,3.4),(0,0,-1));air((x,y,H_-2),WARM,.012,.8,60)
    for s in(-1,1):   # wall washers over the benches and shelves
        for y in(-10.5,-5.5,-.5,4.5,9.5):b.box((s*14.3,y,3.9),(.5,1.5,.14),"metal");b.box((s*14.25,y,3.82),(.3,1.3,.04),glow((1,.72,.42),14));lamp("AREA",(s*14.1,y,3.7),(1,.68,.38),190,(.3,1.4),(s*.25,0,-1))
    for x,y in((-5.3,-2),(5.3,-2),(-5.3,6.6),(5.3,6.6)):b.box((x,y,.02),(.5,.5,.03),"rubber")
    b.box((0,2,.62),(1.5,3.0,.10),"metal");[b.tube([(sx*.7,2+sy*1.4,.05),(-sx*.7,2+sy*1.4,.60)],.045,"steel",8) for sx in(-1,1) for sy in(-1,1)]    # lift table
    u=np.linspace(0,1,60);[b.tube(np.c_[-13.2+11.6*u,-3.2+4.6*u+1.3*np.sin(u*8+k)*(1-u)*u*2+k*.12,np.full(60,.05)+np.where(u>.93,(u-.93)*14,0)],r_,m,10) for k,(r_,m) in enumerate(((.05,"rubber"),(.035,"hose"),(.028,"rubber")))]
    for x,y in((-3.9,-1.2),(4.4,-1.6),(-4.4,6.4)):b.box((x,y,.02),(.36,.36,.035),"rubber");b.lathe([(.135,.035),(.088,.30),(.076,.38),(.055,.50),(.035,.62),(0,.625)],"baycone",(x,y,0),20)
    # a second machine in pieces along the wall: duct, blades and a pod on trestles
    CR.duct(b,(-10.4,3.2,1.0),1.06,.46,1.2,.4,light=AMBER);CR.duct(b,(-10.6,7.4,.05),1.06,.46,0,1.1,light=CORAL)
    for y in(2.6,3.9):b.box((-10.4,y,.5),(1.6,.12,1.0),"metal")
    b.box((9.9,6.2,.95),(1.2,2.4,.8),"darkhull");[b.box((9.9,6.2+k,.28),(1.4,.16,.56),"bench") for k in(-.8,.8)]
    reef.sign_flat=None;b.obj();d=CR.cargo();o=d.obj(loc=(0,2,.66),rot=math.radians(152));o.name="bay drone"
    from mathutils import Matrix as MX;M4=MX.Translation((0,2,.66))@MX.Rotation(math.radians(152),4,"Z")
    for s in(-1,1):l=lamp("SPOT",M4@Vector((s*.34,2.75,1.30)),PALE,420,.06,M4.to_3x3()@Vector((s*.1,1,-.22)),50);air(M4@Vector((s*.34,2.72,1.3)),PALE,.012,.16,80)
    for n,x,y,a,s in(("metal_tool_chest",-13.6,-5.2,1.57,1.1),("tool_cart",-3.4,.6,.5,1),("metal_tool_chest",3.3,4.4,-1.9,1),("steel_frame_shelves_01",-13.9,-8,1.57,1.15),("steel_frame_shelves_01",-13.9,-9.4,1.57,1.15),("steel_frame_shelves_01",13.9,1.2,-1.57,1.15),("steel_frame_shelves_01",13.9,-.2,-1.57,1.15),("worn_metal_rack",13.8,2.7,-1.57,1.1),("metal_office_desk",12.6,-4.4,-1.57,1),("drill_press_01",12.6,-3.9,-1.4,1),("metal_toolbox",12.7,-5.0,.3,1),("portable_welding_cart",-12.6,.6,1.2,1),("industrial_storage_cart",-7.2,-3.9,.5,1),("ladder_sectioned_01",6.6,7.4,.3,1.3),("barrel_03",13.6,8.6,0,1),("barrel_03",13.9,9.6,1,1),("propane_tank",13.5,7.4,2,1),("old_military_compressor",-13.0,9.0,1.5,1),("hand_truck",7.4,-3.0,2.2,1),("plastic_container",6.6,-4.4,.3,1),("plastic_container",6.7,-4.4,.35,1),("cardboard_box_01",12.9,-6.6,.2,1),("portable_generator",10.4,-2.0,.6,1),("metal_stool_02",2.6,1.5,.4,1),("wooden_crate_02",8.6,1.6,.5,1.3),("wooden_crate_02",8.8,2.6,.2,1.2),("flood_lights",-6.6,8.6,2.6,1)):
        if n!="flood_lights":ph(n,(x,y,0 if not n in("drill_press_01","metal_toolbox") else .79),a,s)
    for sx,sy in((-13.9,-8),(-13.9,-9.4),(13.9,1.2),(13.9,-.2)):
        for k in range(8):ph(["metal_jerrycan","cardboard_box_01","plastic_crate_01","metal_toolbox","plastic_crate_03"][q.integers(5)],(sx+q.uniform(-.06,.06),sy+q.uniform(-.42,.42),q.choice([.10,.72,1.36,1.98])),q.uniform(0,6),.8)
    ph("overhead_crane",(0,7.6,H_-1.7),0,1.35)
    v=MB("tech");person(v,(-2.7,1.9,0),-1.9,q);v.obj();v=MB("tech");person(v,(2.3,3.7,0),2.0,q);v.obj();v=MB("tech");person(v,(-7.8,10.6,0),.3,q,True);v.obj()
    root=bpy.data.objects.new("bay",None);S.collection.objects.link(root)
    T=Matrix.Translation((48,640,17))@Matrix.Rotation(math.radians(37),4,"Z")
    for o in set(bpy.data.objects)-old:
        if o is not root and not o.parent and any(o.name in c.objects for c in [S.collection]):o.parent=root
    root.matrix_world=T;bpy.context.view_layer.update()
    for l in reef.LIGHTS:l["p"]=list(T@Vector(l["p"]))
    c=T@Vector((-6.4,-10.8,1.75) if not TALL else (-3.2,-12.6,1.8));cam_at(c,T@Vector((.9,4,2.75) if not TALL else (.2,4,3.0)),64 if not TALL else 46,13.5,4.0);reef.place(1.0);return 1.0
@material("bayfloor")
def _(g):
    P=g.obj();x,y,_=g.xyz(P);c,r,n=tex(g,"hangar_concrete_floor",.16,P);big=g.noise(P,.28,5,.6);wet=g.mul(g.sm(1,10,y),1);pud=g.sm(.50,.53,g.add(big,g.mul(wet,.10)));oil=g.sm(.62,.74,g.noise(g.v("ADD",P,(11,3,0)),.7,5));c=g.mulc(c,.42);c=g.mix(g.mul(oil,.7),c,(.012,.012,.012))
    ln=lambda v,a,w:g.lt(g.op("ABSOLUTE",g.sub(v,a)),w);inn=g.mul(g.lt(g.op("ABSOLUTE",x),5.6),g.mul(g.gt(y,-2.4),g.lt(y,7.0)));box=g.mul(inn,g.sub(1,g.mul(g.lt(g.op("ABSOLUTE",x),5.42),g.mul(g.gt(y,-2.22),g.lt(y,6.82)))));edge=g.mul(ln(y,10.9,.22),g.gt(g.frac(g.add(g.mul(x,.8),g.mul(y,.8))),.5));worn=g.gt(g.noise(P,3,8,.72),.42);k=g.mul(g.op("MAXIMUM",box,edge),worn)
    c=g.mix(k,c,(.50,.21,.035));return g.pbr(g.mulc(c,g.lerp(pud,.85,.4)),g.lerp(pud,g.mul(r,.5),.02),0,g.lerp(0,0,0) and None or n,coat=g.lerp(pud,.25,.9),coatr=.04)
@material("baycone")
def _(g):z=g.xyz(g.obj())[2];k=g.mul(g.gt(z,.30),g.lt(z,.38));return g.pbr(g.mix(k,(.62,.12,.02),(.7,.7,.66)),.45)
def dawn():
    cam_at((52,640,9.0),(52-math.sin(math.radians(17 if not TALL else 9)),641,9.0+math.tan(math.radians(9.5 if not TALL else 7))),66 if not TALL else 48);reef.place(.93);return .93
import life
k=dict(market=market,bay=bay,dawn=dawn)[KIND]()
S.render.resolution_x=WD;S.render.resolution_y=HT;C.adaptive_threshold=.02;C.max_bounces=5;C.diffuse_bounces=2 if KIND=="bay" else 1;bpy.context.view_layer.update()
for m in bpy.data.materials:   # anything newly brought in still needs the haze
    if m.use_nodes and m.name.split(":")[0] not in("glow",) and False:fogged(m)
S.render.filepath=FILE;S.render.use_file_extension=False;bpy.ops.render.render(write_still=True)
json.dump(dict(k=k,lights=reef.LIGHTS,m=[list(r) for r in cam.matrix_world],fov=cam.data.angle,h=HT,w=WD),open(FILE[:-4]+".json","w"));print("frame",KIND)
