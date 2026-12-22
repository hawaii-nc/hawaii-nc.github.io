"""Inside the scout Moli, at the side window. Built in decimetres so ship.py's surface textures sit at the right size.
Local axes: x right, y out through the window, z up; the eye is at the origin.   blender -b -P cabin.py -- <view.json> <samples>"""
import sys,os,json,math,time,bpy,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix,Vector
import ship
from ship import Kit,mat,node,MAT
a=sys.argv[sys.argv.index("--")+1:];f=json.load(open(a[0]));SPP=int(a[1]);D=os.environ["ORBIT_WORK"]+"/decals";t0=time.time();R=np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
mat("pad",(.66,.64,.59),.78,bump=[("noise",28,.012),("fold",1.5,.05)],dirt=.25);mat("frame",(.50,.49,.46),.42,bump=[("noise",24,.003)],dirt=.45,edge=.8);mat("reveal",(.60,.585,.55),.5,bump=[("noise",18,.004)],dirt=.4);mat("rubber",(.018,.018,.019),.6,bump=[("noise",30,.006)],dirt=.2)
mat("deck",(.115,.118,.122),.5,bump=[("noise",40,.004)],dirt=.5,edge=.9);mat("panel",(.20,.205,.205),.44,bump=[("noise",30,.003)],dirt=.4,edge=.9);mat("alu",(.60,.60,.60),.30,1,bump=[("noise",40,.001)],dirt=.4);mat("knob",(.72,.71,.69),.22,1,dirt=.35);mat("black",(.03,.03,.032),.45,bump=[("noise",30,.003)],dirt=.3,edge=.6)
mat("orange",(.80,.145,.022),.42,bump=[("noise",30,.002)],dirt=.25,edge=.7);mat("white",(.80,.79,.75),.42,bump=[("noise",30,.002)],dirt=.25,edge=.3);mat("red",(.50,.030,.020),.42,dirt=.2);mat("rail",(.78,.30,.030),.40,bump=[("noise",20,.003)],dirt=.5,edge=.9);mat("cloth",(.14,.15,.17),.9,bump=[("noise",50,.01)],dirt=.2);mat("tape",(.74,.70,.60),.7,bump=[("noise",30,.006)],dirt=.4)
mat("wood",(.72,.50,.30),.6,dirt=.1);mat("lead",(.05,.05,.055),.35,dirt=0);mat("paper",(.86,.83,.75),.8,bump=[("noise",60,.002)],dirt=.12);mat("page",(.86,.83,.75),.8,img=D+"/page.png",dirt=.10);mat("cover",(.10,.055,.035),.6,bump=[("noise",36,.008)],dirt=.3,edge=.8);mat("labels",(.5,.5,.5),.5,img=D+"/panel.png",dirt=.2);mat("tyre",(.03,.03,.03),.7,dirt=.2);mat("glow",(1,.7,.4),.4,emit=((1,.55,.20),3.),dirt=0);mat("dim",(.10,.05,.02),.3,dirt=0);mat("glassp",(.02,.025,.03),.08,dirt=0)
# printed page sits on paper colour, so its alpha is not worn away
nt=MAT["page"].node_tree;b=nt.nodes["Principled BSDF"];[nt.links.remove(l) for l in list(b.inputs["Alpha"].links)];b.inputs["Alpha"].default_value=1
# window pane: clear, faint reflection, and the smears that only show when a sun rakes across them
g=bpy.data.materials.new("pane");MAT["pane"]=g;g.use_nodes=True;nt=g.node_tree;nt.nodes.clear();L=nt.links.new;o=node(nt,"ShaderNodeOutputMaterial");tr=node(nt,"ShaderNodeBsdfTransparent");gl=node(nt,"ShaderNodeBsdfGlossy",_Roughness=.015);m1=node(nt,"ShaderNodeMixShader");fr=node(nt,"ShaderNodeFresnel",_IOR=1.45);L(fr.outputs[0],m1.inputs[0]);L(tr.outputs[0],m1.inputs[1]);L(gl.outputs[0],m1.inputs[2])
tc=node(nt,"ShaderNodeTexCoord");wv=node(nt,"ShaderNodeTexNoise",_Scale=1.1,_Detail=9.,_Roughness=.7,_Distortion=1.4);L(tc.outputs["Object"],wv.inputs["Vector"]);rg=node(nt,"ShaderNodeMapRange",_From__Min=.52,_From__Max=.86,_To__Min=0.,_To__Max=.022);rg.clamp=True;L(wv.outputs[0],rg.inputs[0]);df=node(nt,"ShaderNodeBsdfDiffuse");df.inputs[0].default_value=(.9,.9,.9,1);m2=node(nt,"ShaderNodeMixShader");L(rg.outputs[0],m2.inputs[0]);L(m1.outputs[0],m2.inputs[1]);L(df.outputs[0],m2.inputs[2]);L(m2.outputs[0],o.inputs[0])

CX,CZ=1.0,.55
def loop(w,h,r,n=160,p=None):
    """n points round a rounded rectangle, evenly by angle, so loops of any size can be bridged."""
    q=[];w,h=w/2,h/2
    for t in np.arange(n)/n*2*np.pi+1e-4:
        c,s=math.cos(t),math.sin(t);lo,hi=0,60
        for _ in range(34):
            m=(lo+hi)/2;x,y=abs(m*c),abs(m*s);dx,dy=max(x-(w-r),0),max(y-(h-r),0);ins=(x<=w and y<=h and math.hypot(dx,dy)<=r) if dx>0 and dy>0 else(x<=w and y<=h);lo,hi=(m,hi) if ins else(lo,m)
        q.append((lo*c,lo*s))
    return np.array(q)
def bridge(k,m,loops,smooth=True):
    n=len(loops[0][0]);v=[];F=[]
    for l,y in loops:v+=[(CX+x,y,CZ+z) for x,z in l]
    for i in range(len(loops)-1):
        for j in range(n):F.append([i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n])
    k.add(m,v,F,smooth)
C=Kit("cabin");Y=9.5;w,h,r=7.2,5.0,1.25
bridge(C,"frame",[(loop(w+1.5,h+1.5,r+.7),Y+.30),(loop(w+1.5,h+1.5,r+.7),Y-.10),(loop(w+1.36,h+1.36,r+.65),Y-.19),(loop(w+.22,h+.22,r+.1),Y-.19),(loop(w+.06,h+.06,r+.03),Y-.12),(loop(w,h,r),Y)])
bridge(C,"reveal",[(loop(w,h,r),Y),(loop(w-.10,h-.10,r-.03),Y+.62),(loop(w-.10,h-.10,r-.03),Y+.64)]);bridge(C,"rubber",[(loop(w-.10,h-.10,r-.03),Y+.62),(loop(w-.20,h-.20,r-.06),Y+.56),(loop(w-.38,h-.38,r-.12),Y+.60),(loop(w-.40,h-.40,r-.13),Y+.72)]);bridge(C,"reveal",[(loop(w-.10,h-.10,r-.03),Y+.72),(loop(w-.05,h-.05,r-.02),Y+1.5)]);bridge(C,"rubber",[(loop(w-.05,h-.05,r-.02),Y+1.44),(loop(w-.34,h-.34,r-.1),Y+1.42),(loop(w-.36,h-.36,r-.11),Y+1.6)])
for y in(Y+.70,Y+1.52):C.quad("pane",(CX,y,CZ),(w/2,0,0),(0,0,h/2))
bl=loop(w+.78,h+.78,r+.37,360);per=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(np.vstack([bl,bl[:1]]),axis=0),axis=1))]);nb=34
for i in range(nb):
    s=per[-1]*(i+.5)/nb;j=int(np.searchsorted(per,s))-1;x,z=bl[j%360];c=np.array([CX+x,Y-.19,CZ+z]);C.tube("alu",c,c+[0,-.035,0],.155,20);C.tube("knob",c+[0,-.035,0],c+[0,-.13,0],.095,20,.088);C.tube("black",c+[0,-.13,0],c+[0,-.131,0],.048,6)
# quilted wall round the frame, with seams
n=720;l0=loop(w+1.42,h+1.42,r+.68,n);l1=loop(34,30,.5,n);vs=np.linspace(0,1,150)**1.25;V=[];F=[]
for t in vs:
    p=l0*(1-t)+l1*t;x,z=CX+p[:,0],CZ+p[:,1];pu=(1-np.abs(2*((x/2.35+.16)%1)-1)**6)*(1-np.abs(2*((z/2.35+.30)%1)-1)**6);y=Y+.12-.30*pu**.5*min(1,t*26)+.030*np.sin(x*3.1+z*1.7)*np.sin(z*4.3-x*.9);V+=list(zip(x,y,z))
for i in range(len(vs)-1):
    for j in range(n):F.append([i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n])
C.add("pad",V,F,True)
for gx in range(-8,9):
    for gz in range(-7,8):
        x=(gx-.16)*2.35;z=(gz-.30)*2.35
        if not(abs(x-CX)<(w+1.9)/2 and abs(z-CZ)<(h+1.9)/2):C.tube("alu",(x,Y+.12,z),(x,Y+.05,z),.12,18);C.tube("knob",(x,Y+.05,z),(x,Y+.02,z),.07,14)
# the rest of the room, so light only comes in through the window
for c,s in[((0,-9,0),(40,.3,40)),((-13,0,0),(.3,24,40)),((14,0,0),(.3,24,40)),((0,0,12),(40,24,.3)),((0,0,-13),(40,24,.3))]:C.box("pad",c,s,.05)
# deck under the window
Z=-2.62;C.box("deck",(0,6.2,Z-.15),(30,6.7,.30),.08);C.box("alu",(0,2.83,Z-.14),(30,.10,.36),.04)
for i in range(-9,10):C.tube("alu",(i*1.55+.4,9.1,Z),(i*1.55+.4,9.1,Z+.03),.11,18);C.tube("black",(i*1.55+.4,9.1,Z+.03),(i*1.55+.4,9.1,Z+.031),.055,6)
for x,y,wd,dp in[(-4.2,7.2,1.5,.8),(-1.7,8.5,1.1,.5),(5.6,4.4,1.5,.8)]:C.box("cloth",(x,y,Z+.02),(wd,dp,.05),.02)
# grab rail left of the window
q=[(-4.15,Y-.05,-1.7),(-4.15,Y-.75,-1.45),(-4.15,Y-.85,-1.2),(-4.15,Y-.85,2.3),(-4.15,Y-.75,2.55),(-4.15,Y-.05,2.8)];C.path("rail",q,.17,18)
for z in(-1.7,2.8):C.tube("alu",(-4.15,Y+.1,z),(-4.15,Y-.16,z),.42,28);[C.tube("knob",(-4.15+.29*math.cos(t),Y-.16,z+.29*math.sin(t)),(-4.15+.29*math.cos(t),Y-.22,z+.29*math.sin(t)),.06,6) for t in(.8,2.37,3.94,5.5)]
# cable run and tape on the wall
for j,(m,rr) in enumerate([("black",.10),("tape",.075),("orange",.06),("black",.07)]):
    C.path(m,[(-5.6-.17*j+.06*math.sin(i*.9+j),Y-.32-.05*(j%2)+.05*math.sin(i*1.3+j*2),-9+i*.45) for i in range(48)],rr,10)
for z in(-1.6,.9,3.6):C.box("cloth",(-5.86,Y-.36,z),(.86,.36,.34),.05)
# switch console, right
ang=math.radians(-24);ro=np.array([[math.cos(ang),-math.sin(ang),0],[math.sin(ang),math.cos(ang),0],[0,0,1]])@np.array([[1,0,0],[0,math.cos(.62),-math.sin(.62)],[0,math.sin(.62),math.cos(.62)]]);pc=np.array([5.15,7.55,Z+.62]);P=lambda x,y,z=0:pc+ro@np.array([x,y,z]);C.box("panel",P(0,0,-.55),(3.7,2.5,1.3),.10,ro);C.quad("labels",P(0,0,.104),ro@np.array([1.75,0,0]),ro@np.array([0,1.15,0]))
for x in(-1.68,1.68):
    for y in(-1.08,1.08):C.tube("alu",P(x,y,.10),P(x,y,.13),.085,16);C.tube("black",P(x,y,.13),P(x,y,.131),.04,6)
up=[1,0,1,1,0,1,1,0]
for i in range(8):
    x,y=-1.23+(i%4)*.82,.42-(i//4)*1.05;d=.42 if up[i] else-.42;C.tube("alu",P(x,y,.10),P(x,y,.17),.17,6);C.tube("knob",P(x,y,.17),P(x,y,.27),.105,20);C.tube("knob",P(x,y,.24),P(x,y+d*.52,.66),.040,14,.066);C.tube("orange" if i==6 else "white",P(x,y+d*.40,.57),P(x,y+d*.56,.70),.082,14,.078);C.tube("glow" if i in(0,3) else "dim",P(x+.29,y+.30,.10),P(x+.29,y+.30,.14),.045,14)
for y in(.95,-.10,-1.13):
    C.path("alu",[P(-1.62,y,.1),P(-1.62,y,.62),P(-1.55,y,.70),P(1.55,y,.70),P(1.62,y,.62),P(1.62,y,.1)],.035,8)

# notebook: two leaves that arch out of the spine, held by an elastic band
nb=np.array([1.0,6.95,Z+.10]);t=math.radians(-13);rb=np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]]);B=lambda x,y,z:nb+np.stack([x,y,z],-1)@rb.T
C.box("cover",nb+[0,0,-.055],(2.36,1.62,.05),.02,rb)
def leaf(sg,off=0,sh=0):return lambda u,v:tuple(np.moveaxis(B(sg*(u*1.10+sh),(v-.5)*1.52,.05+off+.115*np.sin(np.clip(u*1.15,0,1)*np.pi)**.8*(1-u*.35)+.02*np.sin(v*5+sg)*u),-1,0))
for sg in(-1,1):
    for q in range(5):C.surf("paper",leaf(sg,-.012*q,.012*q),26,8,flip=sg<0)
    u=lambda a,b,s=sg:leaf(s,.004)(a,b);C.surf("page",(lambda a,b:u(1-a,b)) if sg<0 else u,30,12,flip=False)
me_uv=C.d["page"]["uv"];n0=len(me_uv)//2
for i in range(len(me_uv)):C.d["page"]["uv"][i]=[((p[0]*.5+(0 if i<n0 else .5)),p[1]) for p in me_uv[i]]
bd=[tuple(B(np.float64(.78),np.float64(y),np.float64(.05+.10*(1-abs(y/.80)**6)+.02))) for y in np.linspace(-.86,.86,15)]
for p0,p1 in zip(bd[:-1],bd[1:]):C.box("black",(np.array(p0)+p1)/2,(.13,.14,.012),.004,rb)
# pencil adrift on its cord
def rod(a0,a1,fr,m,r0,n=6,r1=None):a0,a1=np.array(a0),np.array(a1);C.tube(m,a0+(a1-a0)*fr[0],a0+(a1-a0)*fr[1],r0,n,r1)
A0,A1=(1.05,5.75,-1.55),(2.55,6.35,-1.02);rod(A0,A1,(.12,.90),"orange",.078);rod(A0,A1,(.025,.12),"wood",.022,18,.078);rod(A0,A1,(0,.03),"lead",.004,12,.024);rod(A0,A1,(.90,.955),"alu",.086,20);rod(A0,A1,(.955,1.),"red",.076,18,.070)
p0=np.array(A0)+(np.array(A1)-A0)*.93;p3=np.array([3.35,7.75,Z+.06]);s=np.linspace(0,1,40)[:,None];p1,p2=p0+[1.0,-.3,.5],p3+[-.9,-.6,1.5];C.path("tape",[tuple(x) for x in (1-s)**3*p0+3*s*(1-s)**2*p1+3*s*s*(1-s)*p2+s**3*p3],.016,8);C.box("alu",p3,(.34,.2,.10),.03)
# hex keys on a ring, left on the cloth patch
for i,(ln,rr) in enumerate([(1.5,.055),(1.25,.045),(1.0,.034)]):
    c=np.array([-3.75,6.95,Z+.10+.05*i]);an=2.5+.33*i;d=np.array([math.cos(an),math.sin(an),0]);e=np.array([-d[1],d[0],0]);C.path("alu",[tuple(c+d*-.05),tuple(c+d*ln),tuple(c+d*(ln+.05)+e*.05),tuple(c+d*(ln+.06)+e*.38)],rr,6)

# the little plane: high wing, struts, fat tyres, orange leading edge
M=Kit("plane")
def fus(u,v):
    x=1.05-2.35*u;w=np.interp(u,[0,.05,.16,.34,.55,1],[.09,.15,.185,.19,.15,.030]);t=np.interp(u,[0,.05,.16,.30,.42,.55,1],[.09,.14,.17,.30,.29,.17,.055]);b=np.interp(u,[0,.05,.16,.34,.55,1],[.09,.15,.19,.20,.17,.02]);c,s=np.cos(v*2*np.pi),np.sin(v*2*np.pi);return x,-w*np.sign(s)*np.abs(s)**.72,np.where(c>0,t,b)*np.sign(c)*np.abs(c)**.72
M.surf("white",fus,70,48,mats=lambda u,v:"orange" if u<.17 or(abs(v-.5)>.30 and u<.62) else("red" if .235<v%1<.262 and u>.3 or .738<v%1<.765 and u>.3 else "white"))
for v0,v1 in[(-.12,.12),(.135,.215),(-.215,-.135)]:M.surf("glassp",fus,10,8,(.215,.275) if v0==-.12 else(.30,.42),(v0,v1),off=.006)
def wng(xl,ch,y0,y1,z,th,sg,tip=.25):
    def f(u,v):
        c=np.abs(2*v-1)**1.6;y=y0+(y1-y0)*u;k=np.sqrt(np.clip(1-np.clip((u-(1-tip))/tip,0,1)**2.4,.02,1));t=5*th*(.2969*np.sqrt(c+1e-9)-.126*c-.3516*c**2+.2843*c**3-.1036*c**4);return xl-ch*.30-(c-.30)*ch*k,sg*y,z+(np.where(v<.5,1,-1)*t+.05*c*(1-c))*ch*k+.03*u
    return f
for sg in(-1,1):
    M.surf("white",wng(.62,.62,0,1.95,.31,.11,sg,.14),40,48,flip=sg>0,mats=lambda u,v:"orange" if abs(2*v-1)**1.6<.20 or u>.93 else "white");M.surf("white",wng(-.88,.42,.0,.66,.05,.05,sg,.8),18,24,flip=sg>0,mats=lambda u,v:"orange" if abs(2*v-1)**1.6>.7 else "white")
    for dx in(0,-.30):M.tube("alu",(.34+dx,sg*.17,-.12),(.42+dx,sg*1.05,.30),.014,8)
    M.path("alu",[(.42,sg*.12,-.15),(.44,sg*.40,-.44)],.018,8);c=np.array([.44,sg*.42,-.45]);M.surf("tyre",lambda u,v:(c[0]+(.125+.068*np.cos(v*2*np.pi))*np.cos(u*2*np.pi),c[1]+.075*np.sin(v*2*np.pi),c[2]+(.125+.068*np.cos(v*2*np.pi))*np.sin(u*2*np.pi)),36,16);M.tube("white",c-[0,.05,0],c+[0,.05,0],.07,20)
fin=lambda u,v:(-.92-.02*u-(np.abs(2*v-1))*.40*np.sqrt(np.clip(1-u**3,.03,1)),np.where(v<.5,1,-1)*.018*(1-np.abs(2*v-1)),.04+.52*u);M.surf("white",fin,16,16,mats=lambda u,v:"orange" if abs(2*v-1)>.62 or u>.85 else "white")
M.tube("alu",(1.04,0,0),(1.12,0,0),.025,12);M.tube("orange",(1.09,0,0),(1.22,0,0),.075,24,.012)
for sg in(-1,1):M.box("black",(1.10,sg*.26*math.cos(.5),sg*.26*math.sin(.5)),(.02,.52,.055),.008,np.array([[1,0,0],[0,math.cos(.5),-math.sin(.5)],[0,math.sin(.5),math.cos(.5)]]))
M.tube("tyre",(-1.18,-.03,-.10),(-1.18,.03,-.10),.05,16);M.tube("alu",(-1.15,0,-.02),(-1.18,0,-.10),.010,6)
O=C.build();PL=M.build();PL.parent=O;PL.location=f["plane"][:3];PL.rotation_euler=[math.radians(v) for v in f["plane"][3:6]];PL.scale=(.72,)*3
F,U,Q=map(Vector,(f["fwd"],f["up"],f["right"]));cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam"));S.collection.objects.link(cam);S.camera=cam;cam.data.sensor_fit="HORIZONTAL";cam.data.clip_start=.2;cam.data.angle=2*math.atan(f["tanw"]);cam.matrix_world=Matrix((Q,U,-F)).transposed().to_4x4()
rm=Matrix((Q,F,U)).transposed()@Matrix.Rotation(math.radians(f["tilt"]),3,"X")@Matrix.Rotation(math.radians(f["pan"]),3,"Z");O.matrix_world=rm.to_4x4();O.matrix_world.translation=rm@Vector([-v for v in f["eye"]])
dof=cam.data.dof;dof.use_dof=True;dof.focus_distance=f["focus"];dof.aperture_fstop=f["fstop"]/10
T=[list(map(float,l.split())) for l in open(f["light"])]
for d,c,tr,an in((f["suna"],f["cola"],T[0],.027),(f["sunb"],f["colb"],T[1],.0032)):
    l=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN"));S.collection.objects.link(l);e=[c[i]*tr[i] for i in range(3)];mx=max(max(e),1e-9);l.data.angle=an;l.data.color=[v/mx for v in e];l.data.energy=math.pi*mx;l.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler()
l=bpy.data.objects.new("cabin",bpy.data.lights.new("cabin","AREA"));S.collection.objects.link(l);l.parent=O;l.location=(-5,1.5,8);l.rotation_euler=(Vector((0,7,-2))-Vector((-5,1.5,8))).to_track_quat("-Z","Y").to_euler();l.data.size=4;l.data.color=(1,.80,.58);l.data.energy=f["cabin"]
W=bpy.data.worlds.new("w");S.world=W;W.use_nodes=True;nt=W.node_tree;bg=nt.nodes["Background"];env=nt.nodes.new("ShaderNodeTexEnvironment");env.image=bpy.data.images.load(f["env"]);nt.links.new(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=f["fill"]
S.render.engine="CYCLES";cy=S.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser="OPENIMAGEDENOISE";cy.denoising_input_passes="RGB_ALBEDO_NORMAL";cy.max_bounces=7;cy.diffuse_bounces=5;cy.glossy_bounces=4;cy.transparent_max_bounces=10;cy.sample_clamp_indirect=6;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.015;cy.pixel_filter_type="BLACKMAN_HARRIS"
S.render.resolution_x,S.render.resolution_y=int(f["W"]*f["scale"]),int(f["H"]*f["scale"]);S.render.film_transparent=True;S.view_settings.view_transform="Raw";S.view_layers[0].use_pass_z=True;im=S.render.image_settings
try:im.media_type="MULTI_LAYER_IMAGE"
except Exception:pass
im.file_format="OPEN_EXR_MULTILAYER";im.color_depth="16";im.exr_codec="ZIP";S.render.filepath=f["out"]+".tmp.exr";S.render.use_file_extension=False;bpy.ops.render.render(write_still=True);os.replace(f["out"]+".tmp.exr",f["out"]);print("cabin",round(time.time()-t0,1))
