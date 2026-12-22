"""Shared pieces for the Neon Honolulu scene: a fast mesh builder, node shorthand, the height fog, and the material library."""
import bpy,numpy as np,math,os
W=os.environ.get("NEON_WORK",".");POL=os.environ.get("NEON_POL",".")
TAU=math.tau
rng=np.random.default_rng(7)

# ---------- palette (linear) ----------
AMBER=(1.0,.50,.16);WARM=(1.0,.66,.34);CORAL=(1.0,.17,.13);TEAL=(.10,.42,.47);PALE=(.80,.93,1.0);WHITE=(1,.86,.68)

# ---------- mesh builder ----------
class MB:
    """Collects quads and triangles, each with a material, metre UVs and four per-face numbers (seed, style, lit, extra)."""
    def __init__(s,name):s.name=name;s.v=[];s.f=[];s.n=0;s.mats=[]
    def m(s,name):
        if name not in s.mats:s.mats.append(name)
        return s.mats.index(name)
    def add(s,v,f,mat,uv=None,b=(0,0,0,0),smooth=False):
        v=np.asarray(v,"f4").reshape(-1,3);f=np.asarray(f,"i4");k=f.shape[1]
        if uv is None:
            p=v[f];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.abs(n).argmax(1);uv=np.zeros((len(f),k,2),"f4")
            for ax,(i,j) in enumerate(((1,2),(0,2),(0,1))):
                q=a==ax;uv[q]=p[q][:,:,(i,j)]
        b=np.broadcast_to(np.asarray(b,"f4"),(len(f),4))
        s.v.append(v);s.f.append((f+s.n,np.asarray(uv,"f4").reshape(len(f),k,2),np.full(len(f),s.m(mat),"i4"),b,np.full(len(f),smooth)));s.n+=len(v)
    def box(s,c,sz,mat,rot=0,b=(0,0,0,0),bottom=True):
        x,y,z=np.asarray(sz)/2;v=np.array([[i,j,k] for k in(-z,z) for j in(-y,y) for i in(-x,x)],"f4")
        f=[[0,1,5,4],[3,2,6,7],[1,3,7,5],[2,0,4,6],[4,5,7,6]]+([[2,3,1,0]] if bottom else [])
        s.add(spin(v,rot)+c,f,mat,b=b)
    def prism(s,poly,z0,z1,mat,cap=None,b=(0,0,0,0),taper=1.0,uv0=0.0,twist=0.0):
        """Walls get UVs that run around the footprint in metres, so windows line up across corners."""
        p=np.asarray(poly,"f4");n=len(p);c=p.mean(0);q=c+spin(np.c_[(p-c)*taper,np.zeros(n)],twist)[:,:2]
        v=np.r_[np.c_[p,np.full(n,z0)],np.c_[q,np.full(n,z1)]]
        L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,0)-p,axis=1))]+uv0
        f=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)];uv=[[(L[i],z0),(L[i+1],z0),(L[i+1],z1),(L[i],z1)] for i in range(n)]
        s.add(v,f,mat,uv,b)
        if cap:s.add(np.r_[v[n:],[[*q.mean(0),z1]]],[[i,(i+1)%n,n] for i in range(n)],cap,b=b)
    def tube(s,pts,r,mat,k=8,cap=False,b=(0,0,0,0)):
        P=np.asarray(pts,"f4");n=len(P);R=np.broadcast_to(np.asarray(r,"f4"),(n,));t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
        up=np.array([0,0,1.]) if abs(t[:,2]).mean()<.8 else np.array([1.,0,0]);a=np.cross(t,up);a/=np.linalg.norm(a,axis=1)[:,None]+1e-9;c=np.cross(a,t)
        an=np.arange(k)/k*TAU;v=(P[:,None]+R[:,None,None]*(np.cos(an)[None,:,None]*a[:,None]+np.sin(an)[None,:,None]*c[:,None])).reshape(-1,3)
        i=np.arange(n-1)[:,None]*k;j=np.arange(k);jj=(j+1)%k
        f=np.stack([i+j,i+jj,i+k+jj,i+k+j],-1).reshape(-1,4)
        s.add(v,f,mat,b=b,smooth=k>5)
        if cap:
            for e,o in((0,1),(n-1,-1)):
                ring=np.arange(k)+e*k;s.add(np.r_[v[ring],[P[e]]],[[x,(x+1)%k,k][::o] for x in range(k)],mat,b=b)
    def lathe(s,prof,mat,c=(0,0,0),k=40,smooth=True,closed=False,b=(0,0,0,0)):
        p=np.asarray(prof,"f4");n=len(p);an=np.arange(k)/k*TAU
        v=np.stack([p[:,None,0]*np.cos(an),p[:,None,0]*np.sin(an),np.repeat(p[:,None,1],k,1)],-1).reshape(-1,3)+c
        m=n if closed else n-1;i=np.arange(m)[:,None]*k;i2=((np.arange(m)+1)%n)[:,None]*k;j=np.arange(k);jj=(j+1)%k
        s.add(v,np.stack([i+j,i+jj,i2+jj,i2+j],-1).reshape(-1,4),mat,smooth=smooth,b=b)
    def sphere(s,c,r,mat,k=12,b=(0,0,0,0)):
        a=np.linspace(-math.pi/2,math.pi/2,k//2+1);s.lathe(np.c_[np.cos(a)*r,np.sin(a)*r],mat,c,k,b=b)
    def mesh(s):
        me=bpy.data.meshes.new(s.name);V=np.concatenate(s.v);nf=sum(len(f[0]) for f in s.f)
        li=np.concatenate([f[0].ravel() for f in s.f]);sz=np.concatenate([np.full(len(f[0]),f[0].shape[1],"i4") for f in s.f]);uv=np.concatenate([f[1].reshape(-1,2) for f in s.f])
        me.vertices.add(len(V));me.vertices.foreach_set("co",V.ravel());me.loops.add(len(li));me.loops.foreach_set("vertex_index",li)
        me.polygons.add(nf);me.polygons.foreach_set("loop_start",np.r_[0,np.cumsum(sz)[:-1]].astype("i4"));me.polygons.foreach_set("material_index",np.concatenate([f[2] for f in s.f]))
        me.uv_layers.new(name="uv").data.foreach_set("uv",uv.ravel())
        me.attributes.new("b","FLOAT_COLOR","FACE").data.foreach_set("color",np.concatenate([f[3] for f in s.f]).ravel())
        me.update(calc_edges=True);me.polygons.foreach_set("use_smooth",np.concatenate([f[4] for f in s.f]))
        for m in s.mats:me.materials.append(mat(m))
        return me
    def obj(s,col=None,loc=(0,0,0),rot=0):
        o=bpy.data.objects.new(s.name,s.mesh());(col or bpy.context.scene.collection).objects.link(o);o.location=loc;o.rotation_euler[2]=rot;return o
def spin(v,a):
    if not a:return np.asarray(v,"f4")
    c,s=math.cos(a),math.sin(a);v=np.asarray(v,"f4");return np.c_[v[:,0]*c-v[:,1]*s,v[:,0]*s+v[:,1]*c,v[:,2]]
def rect(w,d,c=(0,0),rot=0,ch=0):
    w/=2;d/=2;p=[(-w,-d),(w,-d),(w,d),(-w,d)] if not ch else [(-w+ch,-d),(w-ch,-d),(w,-d+ch),(w,d-ch),(w-ch,d),(-w+ch,d),(-w,d-ch),(-w,-d+ch)]
    return spin(np.c_[p,np.zeros(len(p))],rot)[:,:2]+c
def ngon(n,r,c=(0,0),rot=0):
    a=np.arange(n)/n*TAU+rot;return np.c_[np.cos(a)*r,np.sin(a)*r]+c
def sag(a,b,d,n=14):
    a,b=np.asarray(a,"f4"),np.asarray(b,"f4");t=np.linspace(0,1,n)[:,None];p=a+(b-a)*t;p[:,2]-=(4*d*t*(1-t))[:,0];return p

# ---------- node shorthand ----------
class G:
    def __init__(s,tree):s.t=tree
    def n(s,k,**p):
        n=s.t.nodes.new(k)
        for a,v in p.items():setattr(n,a,v)
        return n
    def put(s,sock,v):
        if v is None:return
        if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,sock)
        elif isinstance(v,(tuple,list)) and sock.type=="RGBA" and len(v)==3:sock.default_value=(*v,1)
        else:sock.default_value=v
    def op(s,o,a,b=None,c=None,clamp=False):
        n=s.n("ShaderNodeMath",operation=o,use_clamp=clamp)
        for i,v in enumerate((a,b,c)):s.put(n.inputs[i],v)
        return n.outputs[0]
    def add(s,a,b):return s.op("ADD",a,b)
    def sub(s,a,b):return s.op("SUBTRACT",a,b)
    def mul(s,*a):
        r=a[0]
        for x in a[1:]:r=s.op("MULTIPLY",r,x)
        return r
    def div(s,a,b):return s.op("DIVIDE",a,b)
    def pow(s,a,b):return s.op("POWER",a,b)
    def lt(s,a,b):return s.op("LESS_THAN",a,b)
    def gt(s,a,b):return s.op("GREATER_THAN",a,b)
    def floor(s,a):return s.op("FLOOR",a)
    def frac(s,a):return s.op("FRACT",a)
    def sm(s,a,b,x):n=s.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP");s.put(n.inputs[0],x);s.put(n.inputs[1],a);s.put(n.inputs[2],b);return n.outputs[0]
    def rng(s,x,a,b,c,d):n=s.n("ShaderNodeMapRange");[s.put(n.inputs[i],v) for i,v in enumerate((x,a,b,c,d))];return n.outputs[0]
    def v(s,o,a,b=None,scale=None):
        n=s.n("ShaderNodeVectorMath",operation=o);s.put(n.inputs[0],a);s.put(n.inputs[1],b)
        if scale is not None:s.put(n.inputs["Scale"],scale)
        return n.outputs["Value" if o in("DOT_PRODUCT","LENGTH","DISTANCE") else "Vector"]
    def xyz(s,v):n=s.n("ShaderNodeSeparateXYZ");s.put(n.inputs[0],v);return n.outputs
    def vec(s,x=0,y=0,z=0):n=s.n("ShaderNodeCombineXYZ");[s.put(n.inputs[i],a) for i,a in enumerate((x,y,z))];return n.outputs[0]
    def mix(s,f,a,b):n=s.n("ShaderNodeMix",data_type="RGBA");s.put(n.inputs[0],f);s.put(n.inputs[6],a);s.put(n.inputs[7],b);return n.outputs[2]
    def lerp(s,f,a,b):n=s.n("ShaderNodeMix",data_type="FLOAT");s.put(n.inputs[0],f);s.put(n.inputs[2],a);s.put(n.inputs[3],b);return n.outputs[0]
    def mulc(s,c,k):return s.v("SCALE",c,scale=k)
    def white(s,v):n=s.n("ShaderNodeTexWhiteNoise",noise_dimensions="3D");s.put(n.inputs["Vector"],v);return n.outputs
    def noise(s,v,scale=1,detail=3,rough=.5,dist=0):
        n=s.n("ShaderNodeTexNoise");s.put(n.inputs["Vector"],v);s.put(n.inputs["Scale"],scale);n.inputs["Detail"].default_value=detail;n.inputs["Roughness"].default_value=rough;n.inputs["Distortion"].default_value=dist;return n.outputs[0]
    def voro(s,v,scale,feature="F1"):n=s.n("ShaderNodeTexVoronoi",feature=feature);s.put(n.inputs["Vector"],v);s.put(n.inputs["Scale"],scale);return n.outputs
    def img(s,path,v=None,srgb=True,ext="REPEAT",interp="Linear"):
        n=s.n("ShaderNodeTexImage",extension=ext,interpolation=interp);n.image=bpy.data.images.load(path,check_existing=True)
        if not srgb:n.image.colorspace_settings.name="Non-Color"
        if v is not None:s.put(n.inputs[0],v)
        return n.outputs
    def attr(s,name,kind="GEOMETRY"):return s.n("ShaderNodeAttribute",attribute_name=name,attribute_type=kind).outputs
    def geo(s):return s.n("ShaderNodeNewGeometry").outputs
    def uv(s):return s.n("ShaderNodeUVMap",uv_map="uv").outputs[0]
    def obj(s):return s.n("ShaderNodeTexCoord").outputs["Object"]
    def rand(s):return s.n("ShaderNodeObjectInfo").outputs["Random"]
    def bump(s,h,k=.3,d=.02,n=None):b=s.n("ShaderNodeBump");s.put(b.inputs["Height"],h);b.inputs["Strength"].default_value=k;b.inputs["Distance"].default_value=d;s.put(b.inputs["Normal"],n);return b.outputs[0]
    def nor(s,path,v,k=1):n=s.n("ShaderNodeNormalMap",uv_map="uv");s.put(n.inputs["Color"],s.img(path,v,False)[0]);n.inputs["Strength"].default_value=k;return n.outputs[0]
    def pbr(s,base=(.2,.2,.2),rough=.5,metal=0,nor=None,emit=None,estr=0,spec=.5,coat=0,coatr=.05,trans=0):
        n=s.n("ShaderNodeBsdfPrincipled");i=n.inputs
        for k,v in(("Base Color",base),("Roughness",rough),("Metallic",metal),("Normal",nor),("Emission Color",emit),("Emission Strength",estr),("Specular IOR Level",spec),("Coat Weight",coat),("Coat Roughness",coatr),("Transmission Weight",trans)):s.put(i[k],v)
        return n.outputs[0]
    def emit(s,c,k=1):n=s.n("ShaderNodeEmission");s.put(n.inputs[0],c);s.put(n.inputs[1],k);return n.outputs[0]
    def clear(s,c=(1,1,1)):n=s.n("ShaderNodeBsdfTransparent");s.put(n.inputs[0],c);return n.outputs[0]
    def gloss(s,c=(1,1,1),r=.05,nor=None):n=s.n("ShaderNodeBsdfAnisotropic");s.put(n.inputs["Color"],c);s.put(n.inputs["Roughness"],r);s.put(n.inputs["Normal"],nor);return n.outputs[0]
    def mixs(s,f,a,b):n=s.n("ShaderNodeMixShader");s.put(n.inputs[0],f);s.put(n.inputs[1],a);s.put(n.inputs[2],b);return n.outputs[0]
    def adds(s,a,b):n=s.n("ShaderNodeAddShader");s.put(n.inputs[0],a);s.put(n.inputs[1],b);return n.outputs[0]
    def out(s,sh,disp=None):
        n=s.n("ShaderNodeOutputMaterial");s.put(n.inputs[0],sh);return n

# ---------- atmosphere ----------
# sigma: extinction per metre high up; low: how much thicker it is at the water; H: how fast it thins with height
AIR=dict(sigma=1/4000,low=2.2,H=170.0,gain=1.0,mood=os.environ.get("NEON_MOOD","night"))
def sky_group():
    """Colour of the haze and cloud in a direction. The fog and the world share it, so far things melt into the sky."""
    g=bpy.data.node_groups.get("Sky")
    if g:return g
    t=bpy.data.node_groups.new("Sky","ShaderNodeTree");t.interface.new_socket("Dir",in_out="INPUT",socket_type="NodeSocketVector");t.interface.new_socket("Clouds",in_out="INPUT",socket_type="NodeSocketFloat");t.interface.new_socket("Color",in_out="OUTPUT",socket_type="NodeSocketColor")
    G_=G(t);i=t.nodes.new("NodeGroupInput").outputs;o=t.nodes.new("NodeGroupOutput").inputs
    d=G_.v("NORMALIZE",i[0]);x,y,z=G_.xyz(d);up=G_.op("MAXIMUM",z,0)
    if AIR["mood"]=="night":
        city=G_.pow(G_.op("MAXIMUM",G_.v("DOT_PRODUCT",d,(-.62,.78,.0)),0),4.0)      # the light of the town, along the shore to the left
        far=G_.pow(G_.op("MAXIMUM",G_.v("DOT_PRODUCT",d,(.06,.998,.02)),0),30)       # and of the districts behind Diamond Head
        low=G_.op("EXPONENT",G_.mul(up,-7.5));mid=G_.op("EXPONENT",G_.mul(up,-2.6))
        c=G_.v("ADD",(.0035,.0115,.0155),G_.mulc((.012,.044,.054),mid));c=G_.v("ADD",c,G_.mulc((.010,.034,.038),low))
        c=G_.v("ADD",c,G_.mulc((.165,.100,.052),G_.mul(low,city)));c=G_.v("ADD",c,G_.mulc((.27,.165,.082),G_.mul(G_.op("EXPONENT",G_.mul(up,-10)),far)))
        # low cloud, lit from underneath
        h=G_.add(up,.055);p=G_.vec(G_.div(x,h),G_.div(y,h),0)
        n=G_.noise(p,.52,7,.58,.5);n2=G_.noise(G_.v("ADD",p,(9,3,0)),1.7,5,.6,.3)
        cl=G_.mul(G_.sm(.36,.74,G_.add(G_.mul(n,.8),G_.mul(n2,.2))),G_.sm(0,.10,up))
        lit=G_.v("ADD",(.034,.066,.072),G_.mulc((.135,.084,.045),G_.pow(city,.5)))
        c2=G_.v("ADD",G_.mulc(c,G_.lerp(G_.sm(0,.16,up),1.0,.80)),G_.mulc(lit,G_.mul(cl,.62)));c=G_.mix(i[1],c,c2)
        c=G_.mix(G_.sm(-.04,-.42,z),c,G_.v("MULTIPLY",c,(.20,.42,.50)))              # looking down into the streets the haze is darker and bluer
    else: # dawn: December's sun comes up just behind Diamond Head
        s=G_.v("NORMALIZE",(.055,.992,.045));a=G_.op("MAXIMUM",G_.v("DOT_PRODUCT",d,s),0)
        low=G_.op("EXPONENT",G_.mul(up,-6.0));mid=G_.op("EXPONENT",G_.mul(up,-2.0))
        c=G_.v("ADD",(.045,.085,.125),G_.mulc((.19,.20,.21),mid));c=G_.v("ADD",c,G_.mulc((.74,.34,.17),G_.mul(low,G_.add(.10,G_.pow(a,5)))))
        c=G_.v("ADD",c,G_.mulc((1.5,.66,.28),G_.mul(G_.pow(a,70),low)));c=G_.v("ADD",c,G_.mulc((3.2,1.7,.8),G_.pow(a,1400)))
        h=G_.add(up,.07);p=G_.vec(G_.div(x,h),G_.mul(G_.div(y,h),1.6),0)
        n=G_.noise(p,.34,8,.6,.7);cl=G_.mul(G_.sm(.46,.72,n),G_.sm(.01,.12,up))
        lit=G_.v("ADD",(.10,.12,.15),G_.mulc((1.05,.40,.22),G_.mul(G_.pow(a,3),mid)));c=G_.mix(G_.mul(cl,i[1],.75),c,lit)
    G_.put(o[0],G_.mulc(c,AIR["gain"]));return t
def fog_group():
    g=bpy.data.node_groups.get("Fog")
    if g:return g
    t=bpy.data.node_groups.new("Fog","ShaderNodeTree")
    for n,k,io in(("Shader","NodeSocketShader","INPUT"),("Add","NodeSocketFloat","INPUT"),("K","NodeSocketFloat","INPUT"),("Shader","NodeSocketShader","OUTPUT"),("T","NodeSocketFloat","OUTPUT")):t.interface.new_socket(n,in_out=io,socket_type=k)
    q=G(t);i=t.nodes.new("NodeGroupInput").outputs;o=t.nodes.new("NodeGroupOutput").inputs
    ge=q.geo();L=q.n("ShaderNodeLightPath").outputs;H=AIR["H"];I=ge["Incoming"];P=ge["Position"]
    z1=q.op("MAXIMUM",q.xyz(P)[2],0);z0=q.op("MAXIMUM",q.add(z1,q.mul(q.xyz(I)[2],L["Ray Length"])),0)
    e=lambda z:q.op("EXPONENT",q.mul(z,-1/H));dz=q.sub(z1,z0);near=q.lt(q.op("ABSOLUTE",dz),2)
    avg=q.lerp(near,q.mul(H,q.div(q.sub(e(z0),e(z1)),q.add(dz,1e-4))),e(z0))
    tau=q.mul(L["Ray Length"],AIR["sigma"],i[2],q.add(1,q.mul(avg,AIR["low"])));T=q.op("EXPONENT",q.mul(tau,-1))
    vis=q.op("MAXIMUM",q.op("MAXIMUM",L["Is Camera Ray"],L["Is Glossy Ray"]),L["Is Transmission Ray"])
    s=q.n("ShaderNodeGroup");s.node_tree=sky_group();q.put(s.inputs[0],q.v("SCALE",I,scale=-1));s.inputs[1].default_value=0
    f=q.mul(q.sub(1,T),vis)
    q.put(o[0],q.mixs(f,i[0],q.emit(s.outputs[0],q.sub(1,i[1]))));q.put(o[1],q.lerp(vis,1,T));return t
def world(clouds=1.0,strength=1.0):
    w=bpy.data.worlds.new("Sky");bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();g=G(t)
    s=g.n("ShaderNodeGroup");s.node_tree=sky_group();g.put(s.inputs[0],g.n("ShaderNodeTexCoord").outputs["Generated"]);s.inputs[1].default_value=clouds
    b=g.n("ShaderNodeBackground");g.put(b.inputs[0],s.outputs[0]);b.inputs[1].default_value=strength;o=g.n("ShaderNodeOutputWorld");g.put(o.inputs[0],b.outputs[0])
    w.cycles.sampling_method="NONE"   # dim and smooth, so sampling it as a light only costs time

# ---------- materials ----------
LIB={}
def material(name,sample=False):
    def d(fn):LIB[name]=(fn,sample);return fn
    return d
def fogged(m,add=0.0,k=1.0):
    t=m.node_tree;o=next(n for n in t.nodes if n.type=="OUTPUT_MATERIAL")
    if not o.inputs[0].is_linked or any(n.type=="GROUP" and n.node_tree and n.node_tree.name=="Fog" for n in t.nodes):return
    src=o.inputs[0].links[0].from_socket;f=t.nodes.new("ShaderNodeGroup");f.node_tree=fog_group();t.links.new(src,f.inputs[0]);f.inputs[1].default_value=add;f.inputs[2].default_value=k;t.links.new(f.outputs[0],o.inputs[0])
def mat(name):
    m=bpy.data.materials.get(name)
    if m:return m
    if name.startswith("glow:"):   # glow:r,g,b,strength
        r,gg,b,k=map(float,name[5:].split(","));fn=lambda g:g.emit((r,gg,b),k);sample=False
    elif name.startswith("sign:"): # sign:file:strength
        _,f,k=name.split(":");fn=lambda g:sign(g,f,float(k));sample=False
    elif name.startswith("steam:"):
        import life;c=[float(x) for x in name[6:].split(",")];fn=lambda g:life.steammat(g,*c);sample=False
    else:fn,sample=LIB[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.clear();g=G(m.node_tree);g.out(fn(g))
    m.cycles.emission_sampling="FRONT_BACK" if sample else "NONE";
    if not name.startswith(("holo","steam")):fogged(m,0.0,.50 if name=="land" else 1.0)   # those already fade with distance themselves
    return m
def glow(c,k):return "glow:%.4g,%.4g,%.4g,%.4g"%(*c,k)
def sign(g,f,k):
    im=g.img(f"{W}/signs/{f}.png",g.n("ShaderNodeUVMap",uv_map="uv").outputs[0],ext="EXTEND");P=g.geo()["Position"];u,v,_=g.xyz(g.uv());ed=g.mul(g.sm(0,.05,g.op("MINIMUM",u,g.sub(1,u))),g.sm(0,.03,g.op("MINIMUM",v,g.sub(1,v))));dirt=g.rng(g.noise(g.v("MULTIPLY",P,(1.2,1.2,.16)),1.1,5,.65),.32,.62,.42,1.05);e=g.emit(im[0],g.mul(k,dirt,g.lerp(ed,.55,1)))
    return g.adds(e,g.pbr((.02,.022,.025),.18))
def tex(g,name,scale,uv=None):
    v=g.v("SCALE",uv or g.uv(),scale=scale);p=f"{POL}/tex/{name}";return g.img(p+"_diff.jpg",v)[0],g.img(p+"_rough.jpg",v,False)[0],g.nor(p+"_nor.jpg",v)
def grime(g,scale=.6):
    """Water stains: noise stretched down the wall."""
    p=g.geo()["Position"];return g.mul(g.noise(g.v("MULTIPLY",p,(1,1,.09)),scale,5,.62),g.noise(p,scale*.35,3))

def facade(g,near=False):
    """Every distant tower. Metre UVs become a grid of windows; each one decides for itself whether anyone is home."""
    u,v,_=g.xyz(g.uv());B=g.attr("b");b=g.xyz(B["Color"]);seed,style,lit=b[0],b[1],b[2];wall=B["Alpha"]
    r1=g.white(g.vec(g.mul(seed,91.7),3.1,.5))[0];r2=g.white(g.vec(g.mul(seed,57.3),7.7,.2))[0]
    wx=g.lerp(style,2.2,6.4);wz=g.lerp(r1,3.1,3.9)
    a=g.div(u,wx);c=g.div(v,wz);cu,cv=g.floor(a),g.floor(c);fu,fv=g.frac(a),g.frac(c)
    ribbon=g.gt(r2,.62);mx=g.lerp(ribbon,g.lerp(r1,.10,.24),.03)
    inx=g.mul(g.gt(fu,mx),g.lt(fu,g.sub(1,mx)));iny=g.mul(g.gt(fv,g.lerp(r2,.16,.34)),g.lt(fv,.86));win=g.mul(inx,iny)
    sv=g.mul(seed,613.0);w=g.white(g.vec(cu,cv,sv));cell=g.xyz(w[1]);fl=g.white(g.vec(cv,sv,3.3))[0]
    cl=g.white(g.vec(g.floor(g.div(cu,5)),cv,g.add(sv,9)))[0]
    area=g.noise(g.vec(g.mul(u,.03),g.mul(v,.016),sv),1,2)
    p=g.mul(lit,g.rng(area,.3,.7,.25,1.7));office=g.lt(cl,g.mul(p,.75));home=g.lt(w[0],g.mul(p,.85))
    on=g.lerp(ribbon,home,g.op("MAXIMUM",g.mul(office,g.lt(cell[0],.9)),g.lt(w[0],g.mul(p,.3))));on=g.mul(on,g.gt(fl,.06))
    br=g.add(.24,g.mul(g.pow(cell[1],3.0),4.2));ceil=g.rng(fv,.2,.86,.45,1.25);mull=g.sub(1,g.mul(.7,g.lt(g.op("ABSOLUTE",g.sub(fu,.5)),g.mul(.035,g.lt(style,.6)))))
    col=g.mix(g.gt(cell[2],.72),(1.0,.55,.215),(1.0,.71,.42));col=g.mix(g.gt(cell[2],.92),col,(.62,.84,.95));col=g.mix(g.gt(cell[2],.985),col,(1.0,.24,.17))
    cool=g.gt(r1,.80);col=g.mix(g.mul(cool,.75),col,(.66,.90,.98))
    P=g.geo()["Position"];z=g.xyz(P)[2]
    street=g.mul(g.op("EXPONENT",g.mul(z,-1/26.0)),g.rng(g.noise(P,.03,2),.35,.65,.1,1.0),.30);sc=g.mix(g.gt(r2,.86),(1.0,.46,.15),(.9,.17,.13));sc=g.mix(g.gt(r1,.9),sc,(.15,.62,.62))
    e=g.v("ADD",g.mulc(col,g.mul(win,on,br,ceil,mull,1.4)),g.mulc(sc,street))
    slab=g.lt(fv,.07);d=g.mul(g.rng(grime(g),.1,.4,.55,1.1),g.lerp(slab,1,1.5));base=g.mulc(g.mix(r2,(.075,.082,.086),(.115,.098,.084)),d)
    base=g.mix(win,base,(.012,.017,.02));rough=g.lerp(win,.55,.10)
    return g.pbr(base,rough,0,None,e,1.0,.5)
material("facade")(facade)
@material("roof")
def _(g):
    P=g.geo()["Position"];n=g.noise(P,.12,4);wet=g.sm(.48,.56,n);return g.pbr(g.mulc((.055,.06,.064),g.rng(g.noise(P,1.3,4),.3,.7,.5,1.3)),g.lerp(wet,.55,.06))
@material("concrete")
def _(g):
    c,r,n=tex(g,"concrete_wall_008",.22);k=g.rng(grime(g,.9),.10,.42,.30,1.0);return g.pbr(g.mulc(g.mix(.5,c,(.20,.21,.215)),g.mul(k,.62)),g.mul(r,.62),0,n)
@material("darkconcrete")
def _(g):
    c,r,n=tex(g,"rough_concrete",.3);k=g.rng(grime(g,.8),.10,.42,.3,1.0);return g.pbr(g.mulc(c,g.mul(k,.30)),g.mul(r,.55),0,n)
@material("metal")
def _(g):
    P=g.obj();n=g.noise(P,3,4);return g.pbr(g.mix(g.sm(.5,.72,n),(.055,.062,.066),(.10,.058,.036)),g.rng(n,.3,.7,.22,.5),.75)
@material("steel")
def _(g):
    n=g.noise(g.obj(),5,4);return g.pbr((.20,.215,.22),g.rng(n,.3,.7,.18,.42),.9)
@material("rust")
def _(g):c,r,n=tex(g,"rusty_metal_02",.5);return g.pbr(g.mulc(c,.5),g.mul(r,.7),.3,n)
@material("corr")
def _(g):c,r,n=tex(g,"corrugated_iron_02",.45);return g.pbr(g.mulc(c,.35),g.mul(r,.6),.4,n)
@material("green")
def _(g):c,r,n=tex(g,"green_metal_rust",.5);return g.pbr(g.mulc(c,.5),g.mul(r,.6),.2,n)
@material("black")
def _(g):return g.pbr((.012,.013,.014),.42)
@material("rubber")
def _(g):return g.pbr((.016,.017,.018),.62)
@material("glass")   # panes in front of modelled rooms
def _(g):
    f=g.n("ShaderNodeFresnel");f.inputs[0].default_value=1.55;return g.mixs(g.op("MINIMUM",g.add(g.mul(f.outputs[0],1.3),.03),1),g.clear((.86,.9,.9)),g.gloss((.9,.95,1),.02))
@material("leaf")
def _(g):
    r=g.rand();n=g.noise(g.obj(),6,2);c=g.mix(n,(.020,.055,.022),(.055,.105,.035));s=g.n("ShaderNodeBsdfTranslucent");g.put(s.inputs[0],g.mulc(c,1.4));return g.mixs(.3,g.pbr(c,.32),s.outputs[0])
@material("trunk")
def _(g):return g.pbr((.05,.04,.03),.8)
@material("land")
def _(g):
    P=g.geo()["Position"];n=g.noise(P,.02,8,.65);m=g.noise(P,.004,4);c=g.mix(n,(.006,.011,.008),(.022,.034,.022));c=g.mix(g.sm(.5,.7,m),c,(.030,.028,.020))
    nz=g.xyz(g.geo()["Normal"])[2];return g.pbr(g.mulc(c,g.rng(nz,.6,1,.45,1)),.9,spec=.1,nor=g.bump(g.noise(P,.03,9,.7),1.0,9))
WAVE=dict(t=0.0,calm=.42)
@material("sea")
def _(g):
    P=g.geo()["Position"];L=g.n("ShaderNodeLightPath").outputs["Ray Length"];p=g.v("ADD",P,(0,0,0))
    a=g.noise(g.v("MULTIPLY",p,(.7,1.5,1)),.055,3,.55,.4);b=g.noise(g.v("MULTIPLY",p,(1,1.9,1)),.33,4,.6,.6);c=g.noise(p,2.1,3,.55,.3)
    fade=g.op("EXPONENT",g.mul(L,-1/260.0));X,Y,_=g.xyz(P);canal=g.mul(g.sm(47,40,g.op("ABSOLUTE",X)),g.sm(520,470,Y));h=g.mul(g.add(g.mul(a,1.25*WAVE["calm"]),g.add(g.mul(b,.21*WAVE["calm"]),g.mul(c,.012,fade))),g.lerp(canal,1,.62))
    r=g.lerp(g.op("EXPONENT",g.mul(L,-1/900.0)),.17,.045);nn=g.bump(h,1.0,1.0)
    f=g.n("ShaderNodeFresnel");f.inputs[0].default_value=1.33;g.put(f.inputs[1],nn)
    return g.mixs(g.op("MINIMUM",g.add(g.mul(f.outputs[0],1.15),g.mul(canal,.20)),1),g.pbr((.0035,.010,.012),.6,spec=0),g.gloss((1,1,1),r,nn))
