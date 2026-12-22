"""Facade modules: one bay of building (4.2 m wide, one 3.4 m floor), modelled with a room behind the glass.
   Local frame: outward is +Y, the facade plane is y=0, floor at z=0. Instanced by the thousand, each with its own random number."""
import bpy,numpy as np,math
from kit import *
BW,FH=4.2,3.4
@material("room")
def _(g):
    """The inside of a flat: lit or dark, warm or cool, with shelves and pictures implied by blocks of tone."""
    r=g.rand();q=g.xyz(g.white(g.vec(g.mul(r,811.3),2.2,5.1))[1]);loc=g.n("ShaderNodeObjectInfo").outputs["Location"]
    z1=g.white(g.vec(g.floor(g.div(g.xyz(loc)[2],3.4)),g.floor(g.div(g.xyz(loc)[0],31)),1.7))[0]
    on=g.lt(q[0],g.lerp(g.gt(z1,.8),.76,.93));p=g.obj();x,y,z=g.xyz(p)
    col=g.mix(g.gt(q[1],.62),(1.0,.52,.20),(1.0,.70,.40));col=g.mix(g.gt(q[1],.88),col,(.66,.90,1.0));col=g.mix(g.gt(q[1],.975),col,(1.0,.22,.15))
    lamp=g.div(1,g.add(.35,g.v("DISTANCE",p,g.vec(g.lerp(q[2],-1.2,1.2),-1.7,2.7))))
    sh=g.white(g.vec(g.floor(g.mul(x,2.6)),g.floor(g.mul(z,2.1)),g.add(g.mul(r,97),g.floor(g.mul(y,1.6)))))[0];sh=g.lerp(g.lt(z,2.0),1,g.rng(sh,0,1,.28,1.05))
    e=g.mul(on,lamp,sh,g.rng(q[2],0,1,.9,2.9));return g.pbr((.10,.09,.08),.8,emit=col,estr=e,spec=.1)
@material("spill")
def _(g):
    """Balcony floors and parapets: the light of the room behind falls across them."""
    r=g.rand();q=g.xyz(g.white(g.vec(g.mul(r,811.3),2.2,5.1))[1]);x,y,z=g.xyz(g.obj());on=g.lt(q[0],.76);n=g.noise(g.obj(),2.3,4)
    col=g.mix(g.gt(q[1],.62),(1.0,.52,.20),(1.0,.70,.40));col=g.mix(g.gt(q[1],.88),col,(.66,.90,1.0));col=g.mix(g.gt(q[1],.975),col,(1.0,.22,.15))
    e=g.mul(on,g.op("EXPONENT",g.mul(y,-1.1)),g.rng(n,.3,.7,.5,1.15),g.rng(q[2],0,1,.20,.62),g.gt(g.frac(g.add(g.div(x,1.33),.5)),.07));return g.pbr((.10,.10,.10),.22,emit=col,estr=e)
def spill(b,out,wall=None,x=2.02):
    b.add([[-x,.02,.262],[x,.02,.262],[x,out,.262],[-x,out,.262]],[[0,1,2,3]],"spill")
    if wall:b.add([[-x,wall,.27],[x,wall,.27],[x,wall,1.27],[-x,wall,1.27]],[[1,0,3,2]],"spill")
@material("office")
def _(g):
    r=g.rand();loc=g.n("ShaderNodeObjectInfo").outputs["Location"];z=g.xyz(loc)[2];f=g.white(g.vec(g.floor(g.div(z,3.4)),3.3,8.1));k=g.xyz(f[1])
    on=g.mul(g.lt(k[0],.7),g.lt(r,.9));p=g.obj();x,y,zz=g.xyz(p);strip=g.mul(g.gt(zz,3.0),g.lt(g.op("ABSOLUTE",g.sub(g.frac(g.mul(y,.8)),.5)),.12))
    desk=g.white(g.vec(g.floor(g.mul(x,1.4)),g.floor(g.mul(zz,1.7)),g.mul(r,61)))[0]
    col=g.mix(k[1],(.80,.93,1.0),(1.0,.80,.55));e=g.mul(on,g.add(g.mul(strip,4.0),g.mul(g.rng(zz,0,3.1,.25,.8),g.rng(desk,0,1,.35,1))));return g.pbr((.12,.13,.13),.7,emit=col,estr=e,spec=.1)
@material("curtain")
def _(g):
    """Curtains or a blind drawn across part of the window, glowing when the room is lit."""
    r=g.rand();q=g.xyz(g.white(g.vec(g.mul(r,811.3),2.2,5.1))[1]);w=g.xyz(g.white(g.vec(g.mul(r,433.7),1.2,9.1))[1]);x,y,z=g.xyz(g.obj())
    side=g.lerp(g.gt(w[1],.5),g.add(g.div(x,4.2),.5),g.sub(.5,g.div(x,4.2)));cover=g.lerp(g.gt(w[0],.72),g.mul(w[0],.95),1.1);cl=g.lt(side,cover)
    blind=g.mul(g.gt(w[2],.6),1);h=g.lerp(blind,1,g.gt(z,g.lerp(w[1],.7,2.2)));cl=g.mul(cl,h)
    fold=g.lerp(blind,g.rng(g.noise(g.vec(g.mul(x,9),g.mul(r,40),0),1,2),.3,.7,.35,1),g.rng(g.op("SINE",g.mul(z,70)),-1,1,.5,1))
    on=g.lt(q[0],.76);col=g.mix(w[2],(1.0,.50,.20),(1.0,.74,.46));return g.mixs(cl,g.clear(),g.pbr((.16,.14,.12),.9,emit=col,estr=g.mul(on,fold,.55,g.rng(z,.2,2.8,.6,1.1))))
@material("cloth")
def _(g):
    r=g.rand();c=g.white(g.vec(g.floor(g.mul(g.xyz(g.obj())[0],2.1)),g.mul(r,33),1))[1];s=g.n("ShaderNodeBsdfTranslucent");c=g.mix(.55,g.mulc(c,.5),(.22,.21,.19));g.put(s.inputs[0],c);return g.mixs(.4,g.pbr(c,.85),s.outputs[0])
@material("aclight")
def _(g):return g.emit((1,.72,.42),g.mul(g.lt(g.rand(),.62),9))
def leaves(b,r,c,sz,n,s=.24,droop=.5):
    c=np.asarray(c);p=c+(r.random((n,3))-.5)*sz;a=r.uniform(0,TAU,n);t=r.uniform(.1,1.1,n);d=np.c_[np.cos(a)*np.cos(t),np.sin(a)*np.cos(t),np.sin(t)-droop];q=np.c_[-np.sin(a),np.cos(a),0*a]
    L=s*r.uniform(.6,1.6,n)[:,None];w=L*.24;v=np.stack([p,p+d*L*.5+q*w,p+d*L+[0,0,-.12*s],p+d*L*.5-q*w],1).reshape(-1,3);b.add(v,np.arange(n*4).reshape(-1,4),"leaf")
def room(b,y0=0,w=4.0,d=3.0,m="room"):
    x=w/2;v=np.array([[-x,y0,.05],[x,y0,.05],[x,y0,3.2],[-x,y0,3.2],[-x,y0-d,.05],[x,y0-d,.05],[x,y0-d,3.2],[-x,y0-d,3.2]]);b.add(v,[[4,5,6,7],[0,4,7,3],[5,1,2,6],[0,1,5,4],[7,6,2,3]],m)
def pane(b,x0,x1,z0,z1,y,m="glass"):b.add([[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z1]],[[0,1,2,3]],m)
def frame(b,x0,x1,z0,z1,y,n=2,t=.07,rail=True):
    for x in np.linspace(x0,x1,n+1):b.box((x,y,(z0+z1)/2),(t,.12,z1-z0),"black")
    for z in(z0,z1)+((z0+(z1-z0)*.72,) if rail else()):b.box(((x0+x1)/2,y,z),(x1-x0,.12,t),"black")
def slab(b,out=.14,t=.32,m="concrete"):b.box((0,out/2-.2,t/2-.02),(BW,out+.4,t),m)
def acunit(b,x,y,z,s=1.0):
    b.box((x,y,z+.32*s),(.86*s,.34*s,.62*s),"steel");b.lathe([(.05*s,0),(.24*s,.012),(.26*s,0)],"black",(0,0,0),16);v=b.v[-1];b.v[-1]=np.c_[v[:,0]+x-.12*s,np.full(len(v),y+.175*s)+v[:,2],v[:,1]+z+.32*s].astype("f4")
def build():
    col=bpy.data.collections.new("mods");r=np.random.default_rng(21);O=[]
    def new(n):b=MB(f"m{len(O):02d}_{n}");O.append(b);return b
    b=new("flat");room(b);slab(b);b.box((0,-.02,.62),(BW,.26,.72),"concrete");b.box((0,-.02,3.14),(BW,.26,.34),"concrete")
    for x in(-1.86,1.86):b.box((x,-.02,1.95),(.48,.26,2.2),"concrete")
    pane(b,-1.65,1.65,.96,2.98,-.06);frame(b,-1.64,1.64,.98,2.97,-.03,3);pane(b,-1.65,1.65,.96,2.98,-.3,"curtain");b.box((0,.16,.93),(3.5,.22,.06),"steel")
    b=new("rail");room(b);slab(b,1.35,.26);spill(b,1.30);pane(b,-2,2,.3,2.9,-.05);frame(b,-2,2,.3,2.92,0,3);pane(b,-2,2,.3,2.95,-.3,"curtain");b.box((0,-.02,3.15),(BW,.2,.5),"concrete")
    for x in np.linspace(-2.05,2.05,19):b.box((x,1.28,.78),(.035,.035,1.02),"steel")
    b.box((0,1.28,1.30),(BW,.07,.06),"steel");b.box((-2.06,.6,1.7),(.09,1.4,3.4),"concrete");leaves(b,r,(1.3,.9,.9),(.8,.5,.8),46);b.box((1.3,.9,.4),(.5,.4,.34),"darkconcrete");b.box((-.6,.55,3.37),(.5,.12,.03),"aclight")
    b=new("solid");room(b);slab(b,1.15,.26);spill(b,1.03,1.03);b.box((0,1.1,.78),(BW,.12,1.0),"concrete");pane(b,-2,2,.3,2.9,-.05);frame(b,-2,2,.3,2.92,0,2);pane(b,-2,2,.3,2.95,-.3,"curtain");b.box((0,-.02,3.15),(BW,.2,.5),"concrete");acunit(b,-1.35,.75,1.3)
    b.box((0,.95,2.7),(3.6,.03,.03),"steel")
    for x in(-.6,.1,.75,1.3):b.box((x,.95,2.7-.42*r.uniform(.7,1.2)),(r.uniform(.35,.6),.02,.85*r.uniform(.7,1.2)),"cloth")
    b=new("garden");room(b);slab(b,1.7,.28);spill(b,1.36,1.36);b.box((0,1.62,.6),(BW,.5,.7),"darkconcrete");pane(b,-2,2,.3,2.9,-.05);frame(b,-2,2,.3,2.92,0,3);leaves(b,r,(0,1.55,1.05),(4.0,.8,.7),230,.34);leaves(b,r,(0,1.95,.35),(4.0,.25,1.5),150,.26,1.0);b.box((0,-.02,3.15),(BW,.2,.5),"concrete");b.box((.6,.7,3.37),(.6,.12,.03),"aclight")
    b=new("service");slab(b,.3);b.box((0,-.1,1.8),(BW,.24,3.3),"concrete")
    for z in np.arange(.55,1.6,.13):b.box((-.9,.05,z),(1.9,.16,.03),"metal")
    acunit(b,1.1,.22,.5,1.25);acunit(b,1.1,.22,1.75,1.25)
    for x in(-1.95,-1.78,-1.55):b.tube([(x,.22,0),(x,.22,1.7),(x,.22,3.4)],.07 if x<-1.6 else .1,"steel",8)
    b.box((-.9,.05,2.35),(1.7,.1,.8),"metal")
    b=new("blank");slab(b,.10);b.box((0,-.1,1.8),(BW,.22,3.3),"concrete");b.box((0,.02,1.8),(.05,.04,3.3),"black");b.tube([(1.6,.12,0),(1.6,.12,1.7),(1.6,.12,3.4)],.05,"steel",6);b.box((-1.2,.04,2.6),(.5,.12,.35),"metal");b.box((-1.2,.12,2.44),(.3,.05,.03),"aclight")
    b=new("office");room(b,0,4.1,3.0,"office");b.box((0,.06,.14),(BW,.3,.30),"metal");pane(b,-2.1,2.1,.3,3.36,-.02);frame(b,-2.1,2.1,.3,3.36,0,3,.05,False)
    for x in(-2.1,):b.box((x,.26,1.7),(.09,.6,3.4),"steel")
    b=new("shop");room(b,0,4.1,3.0,"shoplight");slab(b,.25);frame(b,-2,2,.3,2.7,0,2);b.add([[-2.1,0,2.95],[2.1,0,2.95],[2.1,1.5,2.45],[-2.1,1.5,2.45]],[[0,1,2,3]],"awning");b.box((0,.06,3.12),(4.0,.12,.42),"shopsign")
    for x in(-1.4,-.5,.5,1.4):b.box((x,-.6,.75),(.7,.6,.8),"cloth")
    b=new("bay");room(b,.8,3.4,3.6);b.box((0,.42,.18),(3.7,.95,.36),"darkconcrete");b.box((0,.42,3.2),(3.7,.95,.3),"darkconcrete")
    for x in(-1.78,1.78):b.box((x,.42,1.7),(.1,.95,2.8),"darkconcrete")
    pane(b,-1.7,1.7,.36,3.05,.84);frame(b,-1.7,1.7,.36,3.05,.86,2);pane(b,-1.7,1.7,.36,3.05,.6,"curtain")
    for x in(-1.96,1.96):b.box((x,-.05,1.7),(.3,.2,3.4),"concrete")
    b=new("vent");b.box((0,-.9,1.7),(BW,.1,3.4),"black");slab(b,.2,.3)
    for z in np.arange(.4,3.3,.2):b.box((0,-.05,z),(BW,.34,.05),"metal")
    b.box((2.05,0,1.7),(.16,.5,3.4),"metal")
    for b in O:b.obj(col)
    return col
@material("shoplight")
def _(g):
    r=g.rand();p=g.obj();x,y,z=g.xyz(p);c=g.white(g.vec(g.floor(g.mul(x,3.4)),g.floor(g.mul(z,3.0)),g.mul(r,71)));col=g.mix(.55,(1.0,.66,.36),c[1]);return g.emit(col,g.mul(g.rng(c[0],0,1,.35,1.5),1.7))
@material("awning")
def _(g):
    r=g.rand();x=g.xyz(g.obj())[0];s=g.gt(g.frac(g.mul(x,1.4)),.5);k=g.white(g.vec(g.mul(r,51),1,2))[0];a=g.mix(g.gt(k,.6),(.26,.030,.022),(.028,.12,.12));c=g.mix(s,a,(.34,.30,.24));t=g.n("ShaderNodeBsdfTranslucent");g.put(t.inputs[0],c);return g.mixs(.55,g.pbr(c,.4),t.outputs[0])
@material("shopsign")
def _(g):
    r=g.rand();x,y,z=g.xyz(g.obj());c=g.white(g.vec(g.mul(r,17),4,2));k=g.gt(g.white(g.vec(g.floor(g.mul(x,3)),g.mul(r,9),1))[0],.42);col=g.mix(g.gt(c[0],.62),(1.0,.62,.30),(1.0,.20,.14));col=g.mix(g.gt(c[0],.86),col,(.35,.85,.85));return g.emit(col,g.lerp(k,1.8,.35))
def instancer(name,pts,rot,idx,col,scale=None):
    """A point cloud whose points each become one child of a collection."""
    me=bpy.data.meshes.new(name);n=len(pts);me.vertices.add(n);me.vertices.foreach_set("co",np.asarray(pts,"f4").ravel())
    rot=np.asarray(rot,"f4");rot=np.c_[np.zeros((n,2)),rot] if rot.ndim==1 else rot
    me.attributes.new("rot","FLOAT_VECTOR","POINT").data.foreach_set("vector",rot.astype("f4").ravel());me.attributes.new("idx","INT","POINT").data.foreach_set("value",np.asarray(idx,"i4"))
    s=np.ones(n) if scale is None else scale;me.attributes.new("scl","FLOAT","POINT").data.foreach_set("value",np.broadcast_to(np.asarray(s,"f4"),(n,)).copy())
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    t=bpy.data.node_groups.new(name,"GeometryNodeTree");t.interface.new_socket("Geometry",in_out="INPUT",socket_type="NodeSocketGeometry");t.interface.new_socket("Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    N=t.nodes.new;L=t.links.new;i=N("NodeGroupInput");u=N("NodeGroupOutput");p=N("GeometryNodeInstanceOnPoints");c=N("GeometryNodeCollectionInfo");c.inputs[0].default_value=col;c.inputs["Separate Children"].default_value=True;c.inputs["Reset Children"].default_value=True;p.inputs["Pick Instance"].default_value=True
    def at(n,k):a=N("GeometryNodeInputNamedAttribute");a.data_type=k;a.inputs[0].default_value=n;return a.outputs[0]
    e=N("FunctionNodeEulerToRotation");L(at("rot","FLOAT_VECTOR"),e.inputs[0]);L(i.outputs[0],p.inputs["Points"]);L(c.outputs[0],p.inputs["Instance"]);L(at("idx","INT"),p.inputs["Instance Index"]);L(e.outputs[0],p.inputs["Rotation"]);L(at("scl","FLOAT"),p.inputs["Scale"]);L(p.outputs[0],u.inputs[0])
    m=o.modifiers.new("gn","NODES");m.node_group=t;return o
