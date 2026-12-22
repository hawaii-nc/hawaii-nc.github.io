"""Near scene in Cycles: both ships, and the ice while the camera is inside the ring.
  blender -b -P near.py -- <frames.json> <samples> [threads]     frames.json: list of path.state() dicts plus out, env, light, scale"""
import sys,os,json,math,time,bpy,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix,Vector
import ship
a=sys.argv[sys.argv.index("--")+1:];FR=json.load(open(a[0]));SPP=int(a[1]);FR=[f for f in FR if not os.path.exists(f["out"])]
if not FR:sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;ship.materials(os.environ["ORBIT_WORK"]+"/decals");C=ship.carrier();M=ship.scout();M.parent=C
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam"));S.collection.objects.link(cam);S.camera=cam;cam.data.sensor_fit="HORIZONTAL";cam.data.clip_start=.2;cam.data.clip_end=2e5
def lamp(n,ang):l=bpy.data.objects.new(n,bpy.data.lights.new(n,"SUN"));l.data.angle=ang;S.collection.objects.link(l);return l
LA,LB=lamp("a",.027),lamp("b",.0032);W=bpy.data.worlds.new("w");S.world=W;W.use_nodes=True;nt=W.node_tree;bg=nt.nodes["Background"];env=nt.nodes.new("ShaderNodeTexEnvironment");nt.links.new(env.outputs[0],bg.inputs[0])
# the carrier's own floodlights, on its own hull: over the bow and capture ring, and down the spine
FL=[]
for p,t,e,w,ang in[((32.6,0,3.3),(38.5,0,.2),1.0,(1,.93,.84),62),((32.6,-2.3,-2.4),(39.5,.4,0),.55,(1,.93,.84),58),((25.3,2.0,2.5),(16,.6,.8),.55,(1,.84,.62),50),((25.3,-2.0,2.5),(16,-.6,.8),.55,(1,.84,.62),50),((24.2,4.6,1.4),(30,2.0,.6),.22,(1,.88,.70),62),((24.2,-4.6,1.4),(30,-2.0,.6),.22,(1,.88,.70),62),((4.6,3.4,1.0),(-7,3.0,.4),.8,(1,.84,.62),62),((4.6,-3.4,1.0),(-7,-3.0,.4),.8,(1,.84,.62),62)]:
    l=bpy.data.objects.new("flood",bpy.data.lights.new("flood","SPOT"));S.collection.objects.link(l);l.parent=C;l.location=p;l.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler();l.data.spot_size=math.radians(ang);l.data.spot_blend=.8;l.data.color=w;l.data.shadow_soft_size=.06;FL.append((l,e))
S.render.engine="CYCLES";cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser="OPENIMAGEDENOISE";cy.denoising_input_passes="RGB_ALBEDO_NORMAL";cy.max_bounces=5;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transparent_max_bounces=8;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.02;cy.sample_clamp_indirect=4;cy.pixel_filter_type="BLACKMAN_HARRIS"
if len(a)>2:S.render.threads_mode="FIXED";S.render.threads=int(a[2])
S.render.film_transparent=True;S.view_settings.view_transform="Raw";S.render.use_persistent_data=True;V=S.view_layers[0];V.use_pass_z=True;im=S.render.image_settings
try:im.media_type="MULTI_LAYER_IMAGE"
except Exception:pass
im.file_format="OPEN_EXR_MULTILAYER";im.color_depth="16";im.exr_codec="DWAA" if False else "ZIP"

# ---------- ice ----------
def rocks():
    r=np.random.default_rng(3);col=bpy.data.collections.new("rocks");import bmesh
    m=bpy.data.materials.new("ice");m.use_nodes=True;n=m.node_tree;b=n.nodes["Principled BSDF"];N=lambda t:n.nodes.new(t);L=n.links.new;tc=N("ShaderNodeTexCoord");oi=N("ShaderNodeObjectInfo");no=N("ShaderNodeTexNoise");no.inputs["Scale"].default_value=2.2;no.inputs["Detail"].default_value=9;no.inputs["Roughness"].default_value=.68;L(tc.outputs["Object"],no.inputs["Vector"])
    cr=N("ShaderNodeValToRGB");e=cr.color_ramp.elements;e[0].position=.40;e[0].color=(.50,.485,.46,1);e[1].position=.53;e[1].color=(.93,.945,.95,1);L(no.outputs[0],cr.inputs[0]);L(cr.outputs[0],b.inputs["Base Color"]);b.inputs["Roughness"].default_value=.46;b.inputs["Subsurface Weight"].default_value=.60;b.inputs["Subsurface Radius"].default_value=(.80,1.,1.22);b.inputs["Subsurface Scale"].default_value=.24;b.inputs["IOR"].default_value=1.31
    n2=N("ShaderNodeTexNoise");n2.inputs["Scale"].default_value=5;n2.inputs["Detail"].default_value=10;n2.inputs["Roughness"].default_value=.66;L(tc.outputs["Object"],n2.inputs["Vector"]);bp=N("ShaderNodeBump");bp.inputs["Distance"].default_value=.11;bp.inputs["Strength"].default_value=.8;L(n2.outputs[0],bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"])
    for i in range(12):
        me=bpy.data.meshes.new(f"rock{i}");bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1);bm.to_mesh(me);bm.free();v=np.empty(len(me.vertices)*3);me.vertices.foreach_get("co",v);v=v.reshape(-1,3);v/=np.linalg.norm(v,axis=1)[:,None]
        k=r.integers(11,20);nn=r.standard_normal((k,3));nn/=np.linalg.norm(nn,axis=1)[:,None];d=r.uniform(.62,1.02,k);q=np.maximum(v@nn.T,1e-3)/d;rad=(np.sum(np.maximum(q,.45)**26,1)+.95**26)**(-1/26) # planes cut from a ball: fractured ice
        w=0
        for o in range(7):
            f=1.6*1.9**o;u=r.standard_normal((5,3))*f;ph=r.uniform(0,6.3,5);w=w+np.abs(np.sin(v@u.T+ph).sum(1)/5)*.15/1.60**o
        rad=rad*(1.05-w);v=v*rad[:,None]*r.uniform(.72,1.15,3);me.vertices.foreach_set("co",v.ravel());me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.materials.append(m);me.update();o=bpy.data.objects.new(me.name,me);col.objects.link(o)
    return col
def field(col,fr):
    """Boulders around the camera's path, power-law sizes; they thin out where the far renderer's sheet takes over."""
    r=np.random.default_rng(17);P=[];Z=[];drift=[f["drift"] for f in fr]
    for lo,hi,reach,dens in[(.16,.45,170,.055),(.45,1.2,700,.0125),(1.2,3.2,3400,.0015),(3.2,12.5,3600,.00021)]:
        n=int(dens*(2*reach)**2);p=np.stack([r.uniform(-reach,reach,n),r.uniform(-reach,reach,n),r.standard_normal(n)*(7.5 if hi<3 else 5)],1);u=r.random(n);s=1/np.sqrt((1-u)/lo**2+u/hi**2);d=np.hypot(p[:,0],p[:,1]);cl=sum(np.sin(p[:,0]*a1+p[:,1]*b1+c1) for a1,b1,c1 in((.021,.050,1.),(-.013,.034,4.),(.052,.021,2.),(.0061,.0140,.5),(.09,-.06,3.)));k=r.random(n)<(1-np.clip((d-1500)/1900,0,1)**1.5*(d>1500))*np.clip(.62+.42*cl,.06,1.5) # the ring clumps under its own gravity
        an=np.arctan2(p[:,1],p[:,0]);k&=(d<220)|(np.abs((an-math.radians(-4)+np.pi)%(2*np.pi)-np.pi)<.80);P.append(p[k]);Z.append(s[k])
    p=np.concatenate(P);s=np.concatenate(Z)
    # leave clear water around the ships and the lens as they pass
    for f in KEEP:
        cp=np.array([*f["drift"],f["h"]]);
        for t in np.linspace(-24,52,20):
            q=cp+np.array(f["ship"])+np.array(f["bow"])*(t-8);k=np.linalg.norm(p-q,axis=1)>13+s*1.3;p,s=p[k],s[k]
        k=np.linalg.norm(p-cp,axis=1)>5.5+s*2.6;p,s=p[k],s[k]
    me=bpy.data.meshes.new("field");me.from_pydata(p.tolist(),[],[]);n=len(p)
    for nm,ty,val in[("sz","FLOAT",s),("ix","INT",r.integers(0,12,n))]:at=me.attributes.new(nm,ty,"POINT");at.data.foreach_set("value",val)
    at=me.attributes.new("ro","FLOAT_VECTOR","POINT");at.data.foreach_set("vector",r.uniform(0,6.283,(n,3)).ravel());o=bpy.data.objects.new("field",me);S.collection.objects.link(o)
    g=bpy.data.node_groups.new("scatter","GeometryNodeTree");g.interface.new_socket("G",in_out="INPUT",socket_type="NodeSocketGeometry");g.interface.new_socket("G",in_out="OUTPUT",socket_type="NodeSocketGeometry");N=g.nodes.new;L=g.links.new;i=N("NodeGroupInput");u=N("NodeGroupOutput");ip=N("GeometryNodeInstanceOnPoints");ci=N("GeometryNodeCollectionInfo");ci.inputs[0].default_value=col;ci.inputs[1].default_value=True;ci.inputs[2].default_value=True;ip.inputs["Pick Instance"].default_value=True
    def attr(n,t):x=N("GeometryNodeInputNamedAttribute");x.data_type=t;x.inputs[0].default_value=n;return x.outputs[0]
    e=N("FunctionNodeEulerToRotation");L(attr("ro","FLOAT_VECTOR"),e.inputs[0]);L(e.outputs[0],ip.inputs["Rotation"]);L(attr("sz","FLOAT"),ip.inputs["Scale"]);L(attr("ix","INT"),ip.inputs["Instance Index"]);L(i.outputs[0],ip.inputs["Points"]);L(ci.outputs[0],ip.inputs["Instance"]);L(ip.outputs[0],u.inputs[0]);md=o.modifiers.new("s","NODES");md.node_group=g;print("ice",n,flush=True);return o

def pose(f):
    F,U,Q=map(Vector,(f["fwd"],f["up"],f["right"]));y,p,ro=[math.radians(v) for v in f["ypr"]];b=(F*math.cos(y)-Q*math.sin(y))*math.cos(p)+U*math.sin(p);b.normalize();z=(U-b*U.dot(b)).normalized();s=z.cross(b);z2=z*math.cos(ro)+s*math.sin(ro);s2=z2.cross(b);m=Matrix((b,s2,z2)).transposed().to_4x4();m.translation=Vector(f["ship"])-b*8;return m,b
KEEP=json.load(open(a[0]+".keep")) if os.path.exists(a[0]+".keep") else []
for f in KEEP:f["bow"]=list(pose(f)[1])
ICE=None
for f in FR:
    t0=time.time();sc=f["scale"];S.render.resolution_x,S.render.resolution_y=int(f["W"]*sc),int(f["H"]*sc);cam.data.angle=2*math.atan(f["tanw"]);F,U,Q=map(Vector,(f["fwd"],f["up"],f["right"]));cam.matrix_world=Matrix((Q,U,-F)).transposed().to_4x4()
    dof=cam.data.dof;dof.use_dof=bool(f.get('focus'));dof.focus_distance=f.get('focus') or 10;dof.aperture_fstop=f.get('fstop',2.8)
    m,b=pose(f);C.matrix_world=m;g,dy,dz,dr=f["dock"];M.matrix_parent_inverse=Matrix();M.location=(36.69+4.67+g,dy,dz);M.rotation_euler=(math.radians(dr),math.radians(min(9,abs(dz)*.8)),math.pi+math.radians(max(-14,min(14,dy*.9))))
    T=[list(map(float,l.split())) for l in open(f["light"])]
    for l,d,c,tr in((LA,f["suna"],f["cola"],T[0]),(LB,f["sunb"],f["colb"],T[1])):e=[c[i]*tr[i] for i in range(3)];mx=max(max(e),1e-9);l.data.color=[v/mx for v in e];l.data.energy=math.pi*mx;l.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler();l.hide_render=mx<1e-6
    for n,g in(f.get('emit') or {}).items():ship.MAT[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=g
    if env.image:bpy.data.images.remove(env.image)
    env.image=bpy.data.images.load(f["env"]);bg.inputs[1].default_value=f.get('fill',1)
    for l,e in FL:l.data.energy=e*f.get('flood',900)
    if abs(f["h"])<3000 and f.get("ice",1):
        if ICE is None:ICE=field(rocks(),FR)
        ICE.hide_render=False;ICE.location=(-f["drift"][0],-f["drift"][1],-f["h"])
    elif ICE:ICE.hide_render=True
    S.render.filepath=f["out"]+".tmp.exr";S.render.use_file_extension=False;bpy.ops.render.render(write_still=True);os.replace(f["out"]+".tmp.exr",f["out"]);print("frame",f["s"],round(time.time()-t0,1),flush=True)
