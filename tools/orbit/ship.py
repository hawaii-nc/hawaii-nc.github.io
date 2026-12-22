"""The survey ship Kolea and its winged scout Moli, modelled in code. Metres, bow toward +X, up +Z.
Named for two birds that cross the Pacific to Hawaii: the golden plover and the Laysan albatross.
  import ship; ship.materials(texdir); carrier=ship.carrier(); scout=ship.scout()"""
import bpy,numpy as np,math
from mathutils import Matrix,Vector
R=np.random.default_rng(12);MAT={}

# ---------- mesh collector: one mesh per material, so hundreds of parts stay cheap ----------
class Kit:
    def __init__(s,name):s.name=name;s.d={}
    def add(s,mat,v,f,smooth=False,uv=None):
        e=s.d.setdefault(mat,dict(v=[],f=[],s=[],uv=[],n=0));v=np.asarray(v,float);e["v"].append(v);n=e["n"]
        for i,q in enumerate(f):e["f"].append([a+n for a in q]);e["s"].append(smooth);e["uv"].append([uv[a] for a in q] if uv is not None else [(0,0)]*len(q))
        e["n"]+=len(v)
    def build(s):
        root=bpy.data.objects.new(s.name,None);bpy.context.scene.collection.objects.link(root)
        for m,e in s.d.items():
            me=bpy.data.meshes.new(s.name+"_"+m);me.from_pydata(np.concatenate(e["v"]).tolist(),[],e["f"]);me.polygons.foreach_set("use_smooth",e["s"])
            u=me.uv_layers.new(name="UV");u.data.foreach_set("uv",[c for q in e["uv"] for p in q for c in p]);me.set_sharp_from_angle(angle=math.radians(38));me.materials.append(MAT[m]);me.validate();me.update()
            o=bpy.data.objects.new(me.name,me);o.parent=root;bpy.context.scene.collection.objects.link(o)
        return root
    # ----- parts -----
    def tube(s,mat,a,b,r,n=8,r2=None,cap=True):
        a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;t=np.cross(d,[0,0,1] if abs(d[2])<.9 else [0,1,0]);t/=np.linalg.norm(t);w=np.cross(d,t);an=np.arange(n)*2*np.pi/n;c=np.cos(an)[:,None]*t+np.sin(an)[:,None]*w
        v=np.concatenate([a+c*r,b+c*(r if r2 is None else r2)]);f=[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
        if cap:f+=[list(range(n))[::-1],list(range(n,2*n))]
        s.add(mat,v,f,True)
    def path(s,mat,pts,r,n=6):
        for a,b in zip(pts[:-1],pts[1:]):s.tube(mat,a,b,r,n)
    def box(s,mat,c,size,bev=.02,rot=None):
        h=np.array(size,float)/2;b=min(bev,h.min()*.45);V=[];
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    g=np.array([sx,sy,sz]);
                    for k in range(3):p=h-b;p=p.copy();p[k]=h[k];V.append(g*p)
        V=np.array(V);I=lambda x,y,z,k:((x>0)*4+(y>0)*2+(z>0))*3+k;F=[]
        for k in range(3):
            for g in(-1,1):
                q=[]
                for a,b2 in[(-1,-1),(1,-1),(1,1),(-1,1)]:
                    t=[0,0,0];t[k]=g;t[(k+1)%3]=a;t[(k+2)%3]=b2;q.append(I(*t,k))
                F.append(q if g>0 else q[::-1])
        for k in range(3):
            for a in(-1,1):
                for b2 in(-1,1):
                    t0=[0,0,0];t0[(k+1)%3]=a;t0[(k+2)%3]=b2;p=list(t0);m=list(t0);p[k]=1;m[k]=-1;q=[I(*m,(k+1)%3),I(*p,(k+1)%3),I(*p,(k+2)%3),I(*m,(k+2)%3)];F.append(q if a*b2<0 else q[::-1])
        for x in(-1,1):
            for y in(-1,1):
                for z in(-1,1):q=[I(x,y,z,0),I(x,y,z,1),I(x,y,z,2)];F.append(q if x*y*z>0 else q[::-1])
        if rot is not None:V=V@np.array(rot).T
        s.add(mat,V+np.array(c,float),F)
    def surf(s,mat,fn,nu,nv,u=(0,1),v=(0,1),closed=False,off=0,flip=False,smooth=True,mats=None):
        """fn(u,v)->xyz arrays. Patches of the same function with a small offset make fitted windows, stripes and decals."""
        U,V=np.meshgrid(np.linspace(*u,nu+1),np.linspace(*v,nv+1),indexing="ij");P=np.stack(fn(U,V),-1)
        if off:
            e=1e-3;a=np.stack(fn(U+e,V),-1)-np.stack(fn(U-e,V),-1);b=np.stack(fn(U,V+e),-1)-np.stack(fn(U,V-e),-1);n=np.cross(a,b);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-12;P=P+n*off*(1 if (n[...,1:]*P[...,1:]).sum()>0 else -1) # always outward from the hull axis
        uv=np.stack([(U-u[0])/(u[1]-u[0]),(V-v[0])/(v[1]-v[0])],-1).reshape(-1,2);w=nv+1;F={}
        for i in range(nu):
            for j in range(nv):
                q=[i*w+j,(i+1)*w+j,(i+1)*w+j+1,i*w+j+1];m=mat if mats is None else mats(U[i,j]+(u[1]-u[0])/nu/2,V[i,j]+(v[1]-v[0])/nv/2);F.setdefault(m,[]).append(q[::-1] if flip else q)
        for m,f in F.items():s.add(m,P.reshape(-1,3),f,smooth,uv)
    def quad(s,mat,c,ax,ay,uvs=((0,0),(1,0),(1,1),(0,1))):
        c,ax,ay=map(lambda a:np.array(a,float),(c,ax,ay));s.add(mat,[c-ax-ay,c+ax-ay,c+ax+ay,c-ax+ay],[[0,1,2,3]],False,list(uvs))

def cyl(x0,x1,r0,r1=None,cy=0,cz=0):
    r1=r0 if r1 is None else r1
    return lambda u,v:(x0+(x1-x0)*u,cy-(r0+(r1-r0)*u)*np.sin(v*2*np.pi),cz+(r0+(r1-r0)*u)*np.cos(v*2*np.pi))
def noise1(u,v,k,seed):
    r=np.random.default_rng(seed);o=0
    for i in range(k):a,b,c,d=r.integers(1,5+3*i),r.integers(1,5+3*i),r.uniform(0,6.3),r.uniform(0,6.3);o=o+np.sin(2*np.pi*a*u+c)*np.sin(2*np.pi*b*v+d)/(1+.5*i)
    return o
def quilt(base,nu,nv,puff,wr,seed):
    """Insulation blanket over a surface of revolution given as (x,r,cy,cz) profile: pillows between seams, sag and creases."""
    X,Rr,cy,cz=base
    def f(u,v):
        r=np.interp(u,np.linspace(0,1,len(Rr)),Rr);x=np.interp(u,np.linspace(0,1,len(X)),X)
        a=(u*nu)%1;b=(v*nv+.5*(np.floor(u*nu)%2)*0)%1;p=(1-np.abs(2*a-1)**5)*(1-np.abs(2*b-1)**5);k=np.clip(r/max(Rr),0,1);d=(puff*p**.55+wr*noise1(u*2,v*2,7,seed)+wr*.8*np.abs(noise1(u*6,v*7,6,seed+1)))*k;r=r+d
        return x,cy-r*np.sin(v*2*np.pi),cz+r*np.cos(v*2*np.pi)
    return f

# ---------- materials ----------
def node(nt,t,loc=(0,0),**k):
    n=nt.nodes.new(t)
    for a,b in k.items():
        if a.startswith("_"):n.inputs[a[1:].replace("__"," ")].default_value=b
        else:setattr(n,a,b)
    return n
def mat(name,col,rough=.5,metal=0,bump=(),dirt=.25,edge=0,emit=None,alpha=None,img=None,lines=None,coat=0,colvar=.06,spec=.5,sss=0):
    m=bpy.data.materials.new(name);MAT[name]=m;m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();L=nt.links.new;out=node(nt,"ShaderNodeOutputMaterial");b=node(nt,"ShaderNodeBsdfPrincipled");L(b.outputs[0],out.inputs[0])
    b.inputs["Metallic"].default_value=metal;b.inputs["Specular IOR Level"].default_value=spec;b.inputs["Coat Weight"].default_value=coat;tc=node(nt,"ShaderNodeTexCoord");P=tc.outputs["Object"]
    if emit:b.inputs["Emission Color"].default_value=(*emit[0],1);b.inputs["Emission Strength"].default_value=emit[1]
    # base colour: broad stains, fine speckle, streaks along the hull
    n1=node(nt,"ShaderNodeTexNoise",_Scale=.55,_Detail=9.,_Roughness=.66);L(P,n1.inputs["Vector"]);mp=node(nt,"ShaderNodeMapping");mp.inputs["Scale"].default_value=(.35,3.2,3.2);L(P,mp.inputs[0]);n2=node(nt,"ShaderNodeTexNoise",_Scale=1.6,_Detail=8.,_Roughness=.7);L(mp.outputs[0],n2.inputs["Vector"])
    mx=node(nt,"ShaderNodeMath",operation="MULTIPLY");L(n1.outputs[0],mx.inputs[0]);L(n2.outputs[0],mx.inputs[1]);rp=node(nt,"ShaderNodeMapRange",_From__Min=.16,_From__Max=.36,_To__Min=1.,_To__Max=0.);rp.clamp=True;L(mx.outputs[0],rp.inputs[0])
    c0=node(nt,"ShaderNodeRGB");c0.outputs[0].default_value=(*col,1);src=c0.outputs[0]
    if img:
        t=node(nt,"ShaderNodeTexImage");t.image=bpy.data.images.load(img);t.extension="CLIP";L(tc.outputs["UV"],t.inputs[0]);src=t.outputs[0];al=t.outputs[1]
        # paint worn thin in places
        w=node(nt,"ShaderNodeTexNoise",_Scale=5.,_Detail=10.,_Roughness=.72);L(P,w.inputs["Vector"]);wr=node(nt,"ShaderNodeMapRange",_From__Min=.33,_From__Max=.41);wr.clamp=True;L(w.outputs[0],wr.inputs[0]);am=node(nt,"ShaderNodeMath",operation="MULTIPLY");L(al,am.inputs[0]);L(wr.outputs[0],am.inputs[1]);L(am.outputs[0],b.inputs["Alpha"])
    dm=node(nt,"ShaderNodeMix",data_type="RGBA");dm.inputs[0].default_value=0;L(src,dm.inputs[6]);dm.inputs[7].default_value=(col[0]*.30+.012,col[1]*.27+.010,col[2]*.23+.008,1);dk=node(nt,"ShaderNodeMath",operation="MULTIPLY");dk.inputs[1].default_value=dirt;L(rp.outputs[0],dk.inputs[0]);L(dk.outputs[0],dm.inputs[0]);cur=dm.outputs[2]
    if lines: # panel joints: (length, width, joint) in metres, on the object's own axes
        vm=node(nt,"ShaderNodeVectorMath",operation="ADD");vm.inputs[1].default_value=(.137,.211,.073);L(P,vm.inputs[0]);br=node(nt,"ShaderNodeTexBrick",_Scale=1.,_Mortar__Size=lines[2],_Brick__Width=lines[0],_Row__Height=lines[1],_Mortar__Smooth=.3);br.offset=0;br.squash=1;sw=node(nt,"ShaderNodeSeparateXYZ");L(vm.outputs[0],sw.inputs[0]);cb=node(nt,"ShaderNodeCombineXYZ");L(sw.outputs[0],cb.inputs[0])
        if lines[3:]==("y",):L(sw.outputs[1],cb.inputs[1])
        else:
            at=node(nt,"ShaderNodeMath",operation="ARCTAN2");L(sw.outputs[1],at.inputs[0]);L(sw.outputs[2],at.inputs[1]);ml=node(nt,"ShaderNodeMath",operation="MULTIPLY");ml.inputs[1].default_value=2.;L(at.outputs[0],ml.inputs[0]);L(ml.outputs[0],cb.inputs[1])
        br.inputs["Color1"].default_value=(1,1,1,1);br.inputs["Color2"].default_value=(.93,.93,.935,1);br.inputs["Mortar"].default_value=(.30,.29,.28,1);L(cb.outputs[0],br.inputs[0]);mm=node(nt,"ShaderNodeMix",data_type="RGBA",blend_type="MULTIPLY");mm.inputs[0].default_value=1;L(cur,mm.inputs[6]);L(br.outputs[0],mm.inputs[7]);cur=mm.outputs[2]
    if edge: # paint rubbed off corners
        ge=node(nt,"ShaderNodeNewGeometry");pr=node(nt,"ShaderNodeMapRange",_From__Min=.53,_From__Max=.60);pr.clamp=True;L(ge.outputs["Pointiness"],pr.inputs[0]);em=node(nt,"ShaderNodeMix",data_type="RGBA");em.inputs[7].default_value=(.34,.33,.32,1);ek=node(nt,"ShaderNodeMath",operation="MULTIPLY");ek.inputs[1].default_value=edge;L(pr.outputs[0],ek.inputs[0]);L(ek.outputs[0],em.inputs[0]);L(cur,em.inputs[6]);cur=em.outputs[2]
    L(cur,b.inputs["Base Color"]);rr=node(nt,"ShaderNodeMapRange",_From__Min=.3,_From__Max=.7,_To__Min=max(.04,rough-.09),_To__Max=rough+.10);L(n2.outputs[0],rr.inputs[0]);L(rr.outputs[0],b.inputs["Roughness"])
    nrm=None
    for kind,sc,dist in bump:
        if kind=="noise":t=node(nt,"ShaderNodeTexNoise",_Scale=sc,_Detail=7.,_Roughness=.6);o=t.outputs[0]
        elif kind=="ridge":t=node(nt,"ShaderNodeTexNoise",_Scale=sc,_Detail=5.,_Roughness=.55,noise_type="RIDGED_MULTIFRACTAL",_Lacunarity=2.1,_Gain=1.8,_Offset=.9);o=t.outputs[0]
        else:t=node(nt,"ShaderNodeTexVoronoi",_Scale=sc,feature="F1" if kind=="cell" else "SMOOTH_F1");o=t.outputs[0]
        if kind in("cell","fold"):
            d=node(nt,"ShaderNodeTexNoise",_Scale=sc*.8,_Detail=3.);L(P,d.inputs["Vector"]);ad=node(nt,"ShaderNodeVectorMath",operation="MULTIPLY_ADD");ad.inputs[1].default_value=(.55/sc,)*3;L(d.outputs[1],ad.inputs[0]);L(P,ad.inputs[2]);L(ad.outputs[0],t.inputs["Vector"])
        else:L(P,t.inputs["Vector"])
        bp=node(nt,"ShaderNodeBump",_Strength=1.,_Distance=dist);L(o,bp.inputs["Height"])
        if nrm:L(nrm,bp.inputs["Normal"])
        nrm=bp.outputs[0]
    if nrm:L(nrm,b.inputs["Normal"])
    if alpha is not None:b.inputs["Alpha"].default_value=alpha
    return m
def materials(tex):
    mat("white",(.74,.73,.70),.42,bump=[("noise",9,.004)],dirt=.55,edge=.5,lines=(1.55,.78,.012));mat("paint",(.76,.75,.72),.40,bump=[("noise",14,.002)],dirt=.5,edge=.6)
    mat("blanket",(.80,.79,.76),.55,bump=[("fold",2.6,.030),("ridge",6,.010)],dirt=.35);mat("gold",(.93,.60,.25),.24,1,bump=[("cell",3.1,.10),("fold",8.5,.030),("ridge",15,.007)],dirt=.12)
    mat("silver",(.82,.82,.83),.25,1,bump=[("cell",4.0,.07),("ridge",12,.010)],dirt=.15);mat("alu",(.56,.56,.57),.36,1,bump=[("noise",20,.001)],dirt=.4);mat("dark",(.055,.056,.060),.46,.2,bump=[("noise",16,.003)],dirt=.3,edge=.8)
    mat("steel",(.33,.32,.31),.33,1,bump=[("noise",7,.003)],dirt=.6);mat("bell",(.17,.145,.13),.40,1,bump=[("noise",5,.004)],dirt=.6);mat("rad",(.80,.80,.79),.30,bump=[],dirt=.20,lines=(2.45,.115,.010,"y"));mat("orange",(.80,.145,.022),.40,bump=[("noise",14,.002)],dirt=.35,edge=.7);mat("red",(.45,.030,.020),.42,dirt=.4)
    mat("rail",(.72,.46,.07),.42,dirt=.4,edge=.6);mat("copper",(.62,.30,.17),.34,1,bump=[("noise",30,.002)],dirt=.4);mat("tile",(.045,.046,.050),.62,bump=[("noise",20,.003)],dirt=.55,lines=(.32,.30,.012,"y"));mat("skin",(.77,.76,.73),.43,bump=[("noise",12,.002)],dirt=.45,edge=.4,lines=(.92,.30,.006))
    mat("wing",(.77,.76,.73),.43,bump=[("noise",12,.002)],dirt=.42,edge=.3,lines=(1.10,1.28,.006,"y"))
    mat("glass",(.006,.008,.010),.06,0,coat=1,dirt=0,colvar=0);mat("lit",(.02,.016,.01),.2,emit=((1,.62,.30),.55),dirt=0);mat("lamp",(1,1,1),.4,emit=((1,.86,.68),60),dirt=0);mat("lampr",(1,.1,.05),.4,emit=((1,.05,.03),40),dirt=0);mat("lampg",(.1,1,.4),.4,emit=((.06,1,.35),24),dirt=0)
    for k in("name","moli","warn","chev","stencil","stripe"):mat("d_"+k,(.5,.5,.5),.45,img=f"{tex}/{k}.png",dirt=.25)

# ---------- Kolea ----------
def carrier():
    k=Kit("kolea");B=3.0;h=1.45;n=13;x0=-13.0;X=[x0+B*i for i in range(n+1)];cor=[(h,h),(-h,h),(-h,-h),(h,-h)]
    # open truss spine
    for y,z in cor:k.tube("paint",(X[0],y,z),(X[-1],y,z),.085,10)
    for i,x in enumerate(X):
        for j in range(4):
            a,b=cor[j],cor[(j+1)%4];k.tube("paint",(x,*a),(x,*b),.052,8);k.box("alu",(x,*a),(.30,.27,.27),.05);k.tube("steel",(x,a[0]*1.0,a[1]*1.0),(x,a[0]*1.12,a[1]*1.12),.05,8)
            if i<n:
                c,d=(a,b) if (i+j)%2 else (b,a);k.tube("paint",(x,*c),(X[i+1],*d),.040,7)
                if i in(3,8,11):k.tube("orange",(x+.45,*a),(x+.95,*a),.098,10)
        if i<n and i%2==0:k.tube("alu",(x,h,h),(x,-h,-h),.030,6)
    # what runs through it: propellant lines, power, data, avionics
    for y,z,r,m in[(.55,.35,.17,"silver"),(.15,.62,.10,"silver"),(-.45,.45,.13,"blanket"),(-.62,-.1,.07,"copper"),(.70,-.35,.06,"dark"),(.58,-.5,.06,"dark"),(-.25,-.65,.09,"silver")]:
        p=[(x0,y,z)]+[(x0+3*i+R.uniform(-.2,.2),y+R.normal()*.02,z+R.normal()*.02) for i in range(1,n)]+[(X[-1],y,z)];k.path(m,p,r,10)
        for i in range(1,n*2):k.tube("alu",(x0+i*1.5,y,z),(x0+i*1.5+.07,y,z),r*1.25,10)
    k.box("alu",(x0+n*B/2,0,-1.05),(n*B-1,.62,.10),.02)
    for i in range(n):
        for _ in range(3):
            y,z=R.choice([-1,1])*R.uniform(.35,1.0),R.uniform(-.85,.2);s=(R.uniform(.45,1.5),R.uniform(.35,.75),R.uniform(.25,.6));k.box(R.choice(["paint","alu","blanket","dark","gold","paint"]),(X[i]+R.uniform(.7,2.3),y,z-.1),s,.03)
        if i%2:
            sd=1 if i%4==1 else -1;c=(X[i]+1.5,sd*(h+.36),R.uniform(-.5,.5));k.box("paint",c,(1.7,.62,1.25),.05);k.box("alu",(c[0],c[1]+sd*.33,c[2]),(1.5,.04,1.05),.01)
            for q in range(6):k.box("dark",(c[0]-.55+.22*q,c[1]+sd*.36,c[2]),(.09,.03,.85),.01)
            k.quad("d_stencil",(c[0]+.35,c[1],c[2]+.632),(.42,0,0),(0,.21,0))
    # hand rails along the top and side, on stanchions, and a crew rail cart
    for y,z in[(h+.02,h+.28),(-h-.02,h+.28),(h+.30,-h)]:
        for i in range(n):
            a=X[i]+.35;b=X[i+1]-.35;k.path("rail",[(a,y,z-.24),(a+.06,y,z),(b-.06,y,z),(b,y,z-.24)],.026,6);k.tube("rail",((a+b)/2,y,z),((a+b)/2,y,z-.24),.02,6)
    # crew module, quilted insulation with fitted windows
    a,b,r=26.0,33.4,2.15
    k.surf("dark",cyl(X[-1]-.1,X[-1]+.35,1.75),1,48);k.surf("alu",cyl(X[-1]+.3,a,1.2,r*.97),6,48)
    for j in range(8):t=j*math.pi/4+.3;k.tube("paint",(X[-1],1.45*math.cos(t),1.45*math.sin(t)),(a+.15,r*math.cos(t),r*math.sin(t)),.055,8)
    prof=(np.linspace(a,b,41),np.full(41,r),0,0);skin=quilt(prof,5,12,.055,.010,3);k.surf("blanket",skin,150,240,(.0,1),(0,1))
    for x in(a,a+1.48*1,b-1.48,b):k.surf("alu",cyl(x-.05,x+.05,r+.085),1,72);
    for x in(a,b):k.surf("alu",cyl(x-.05,x-.049,.3,r+.085),1,72,flip=True);k.surf("alu",cyl(x+.049,x+.05,r+.085,.3),1,72)
    k.surf("orange",cyl(b-1.36,b-.98,r+.075),1,96);k.surf("red",cyl(b-.92,b-.84,r+.075),1,96)
    band=cyl(a,b,r+.085);k.surf("paint",band,30,40,(.24,.76),(.110,.232));k.surf("d_name",band,20,30,(.27,.73),(.224,.118),off=.008);k.surf("paint",band,30,40,(.24,.76),(.768,.890));k.surf("d_name",lambda u,v:band(1-u,1-v),20,30,(.27,.73),(.224,.118),off=.008)
    for u,v in[(.36,.02),(.55,.02),(.36,.28),(.55,.28),(.20,.30),(.36,.72),(.55,.72),(.36,.52)]:
        c=np.array(band(np.float64(u),np.float64(v)));nn=np.array([0,c[1],c[2]]);nn/=np.linalg.norm(nn);k.tube("alu",c-nn*.05,c+nn*.10,.40,28);k.tube("dark",c+nn*.10,c+nn*.115,.33,28);k.tube("lit" if (u,v) in((.36,.02),(.55,.28),(.36,.72),(.55,.02)) else "glass",c+nn*.116,c+nn*.125,.27,28)
        for q in range(10):t=q*math.pi/5;e1=np.array([1,0,0]);e2=np.cross(nn,e1);k.tube("steel",c+nn*.10+(e1*math.cos(t)+e2*math.sin(t))*.365,c+nn*.125+(e1*math.cos(t)+e2*math.sin(t))*.365,.016,6)
    for v in(.065,.185+.06,.44,.56,.94):
        t=v*2*math.pi;q=lambda x,rr:(x,-rr*math.sin(t),rr*math.cos(t));k.path("rail",[q(a+.5,r+.08),q(a+.55,r+.30),q(b-1.9,r+.30),q(b-1.85,r+.08)],.026,6)
        for x in np.linspace(a+1.6,b-2.6,3):k.tube("rail",q(x,r+.08),q(x,r+.30),.02,6)
    # sensor boxes, antennas, floodlights on the module
    for x,v,s in[(27.0,.06,(.9,.5,.35)),(28.3,.95,(.6,.6,.5)),(31.0,.06,(.5,.4,.3)),(27.2,.45,(1.2,.8,.4)),(30.4,.55,(.8,.6,.5))]:
        t=v*2*math.pi;ro=[[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]];k.box("paint",(x,-(r+.2)*math.sin(t),(r+.2)*math.cos(t)),s,.04,ro)
    for x,y,z,l in[(27.4,.5,2.3,2.4),(27.4,-.5,2.3,1.7),(30.9,0,-2.3,-1.9)]:k.tube("alu",(x,y,z),(x-.25,y*1.4,z+l),.022,6,.010);k.tube("paint",(x,y,z-.05*np.sign(l)),(x,y,z+.18*np.sign(l)),.07,10)
    for y in(-1,1):
        c=np.array([b-.35,y*1.62,1.62]);k.box("dark",c,(.34,.34,.24),.03);k.tube("lamp",c+[.17,0,0],c+[.185,0,0],.09,16)
    # bow: struts, magnetic capture ring, guide petals
    c0=b+.05;k.surf("paint",cyl(b,b+1.15,r*.98,1.18),8,72);k.surf("alu",cyl(b+1.15,b+1.5,1.12),1,64);k.surf("dark",cyl(b+1.5,b+1.501,1.12,.02),1,64);k.surf("d_chev",cyl(b+.12,b+.50,r*.93,r*.80),1,72,off=.01)
    rx=b+3.1;rr=1.62
    for j in range(6):
        t0=(j*60+(-16 if j%2 else 16))*math.pi/180+math.pi/6;t1=(j//2*2*60+60)*math.pi/180+math.pi/6+(.16 if j%2 else -.16);p=np.array([b+1.2,1.16*math.cos(t0),1.16*math.sin(t0)]);q=np.array([rx-.15,rr*math.cos(t1),rr*math.sin(t1)]);m=p+(q-p)*.55;k.tube("paint",p,m,.085,12);k.tube("steel",m,q,.050,12);k.tube("orange",p+(q-p)*.44,p+(q-p)*.52,.093,12)
        for e in(p,q):k.box("alu",e,(.20,.20,.20),.05)
    tor=lambda R0,r0,cx:(lambda u,v:(cx+r0*np.sin(v*2*np.pi),(R0+r0*np.cos(v*2*np.pi))*np.cos(u*2*np.pi),(R0+r0*np.cos(v*2*np.pi))*np.sin(u*2*np.pi)))
    k.surf("paint",tor(rr,.17,rx),144,18,flip=True);k.surf("steel",cyl(rx+.14,rx+.19,rr+.10,rr+.10),1,96);k.surf("steel",cyl(rx+.19,rx+.1901,rr+.10,rr-.10),1,96);k.surf("steel",cyl(rx+.19,rx+.14,rr-.10,rr-.10),1,96)
    for j in range(24):
        t=j*2*math.pi/24;u=np.array([0,math.cos(t),math.sin(t)]);w=np.array([0,-math.sin(t),math.cos(t)]);ro=np.stack([[1,0,0],u,w],1);c=np.array([rx-.02,0,0])+u*(rr+.02);k.box("copper",c,(.34,.44,.17),.03,ro);k.box("orange" if j%4==0 else "paint",c+u*.02,(.40,.50,.055),.015,ro);k.box("dark",c-u*.26,(.10,.06,.12),.01,ro)
    for j in range(72):t=(j+.5)*2*math.pi/72;u=np.array([0,math.cos(t),math.sin(t)]);q=np.array([rx+.19,0,0])+u*rr;k.tube("dark",q,q+[.004,0,0],.021,14);k.tube("alu",q,q+[.013,0,0],.0135,6)
    for rad,m,r0 in[(rr-.235,"dark",.017),(rr-.275,"orange",.011),(rr-.300,"dark",.012)]:
        q=[np.array([rx-.03+.012*math.sin(j*1.7+rad*9),(rad+.008*math.sin(j*2.3))*math.cos(j*2*math.pi/96),(rad+.008*math.sin(j*2.3))*math.sin(j*2*math.pi/96)]) for j in range(97)];k.path(m,q,r0,8)
    for j in range(24):t=(j+.5)*2*math.pi/24;u=np.array([0,math.cos(t),math.sin(t)]);k.tube("alu",np.array([rx-.075,0,0])+u*(rr-.27),np.array([rx+.015,0,0])+u*(rr-.27),.055,10)
    for j in range(3):
        t=math.pi/2+j*2*math.pi/3;u=np.array([0,math.cos(t),math.sin(t)]);w=np.array([0,-math.sin(t),math.cos(t)]);p=[np.array([rx+dx,0,0])+u*rd for dx,rd in[(.02,rr+.20),(.42,rr+.26),(.85,rr+.46)]]
        for a1,b1,wd in[(0,1,.34),(1,2,.24)]:
            f=[p[a1]-w*wd,p[a1]+w*wd,p[b1]+w*wd*.72,p[b1]-w*wd*.72];g=[q+u*.05 for q in f];k.add("orange",f+g,[[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
        k.tube("lampg",p[2]+u*.02,p[2]+u*.06,.045,10)
    for j in range(3):t=-math.pi/2+j*2*math.pi/3;k.box("dark",(rx-.05,(rr+.33)*math.cos(t),(rr+.33)*math.sin(t)),(.26,.20,.20),.03);k.tube("glass",(rx+.09,(rr+.33)*math.cos(t),(rr+.33)*math.sin(t)),(rx+.13,(rr+.33)*math.cos(t),(rr+.33)*math.sin(t)),.07,12)
    # tanks in insulation, strapped to the spine on standoffs
    def tank(cx,L,rad,y,z,m,seed,nu=5,nv=9):
        t=np.linspace(0,1,81);H=L/2-rad;x=np.where(t<.25,-H-rad*np.cos(t/.25*np.pi/2),np.where(t>.75,H+rad*np.sin((t-.75)/.25*np.pi/2),-H+2*H*(t-.25)/.5));rd=np.where(t<.25,rad*np.sin(t/.25*np.pi/2),np.where(t>.75,rad*np.cos((t-.75)/.25*np.pi/2),rad));k.surf(m,quilt((cx+x,np.maximum(rd,.02),y,z),nu*2,nv,.045,.016,seed),170,190)
        for e in(-H*.9,H*.9) if H>.4 else(0,):
            k.surf("alu",cyl(cx+e-.06,cx+e+.06,rad+.075,cy=y,cz=z),1,72);yy,zz=np.sign(y)*h,np.sign(z)*h
            d=np.array([y-yy,z-zz]);d/=np.linalg.norm(d)+1e-9;w=np.array([-d[1],d[0]])
            for sg in(-1,1):k.tube("paint",(cx+e,yy,zz),(cx+e+.5*sg,y-d[0]*rad*.75+w[0]*sg*.5,z-d[1]*rad*.75+w[1]*sg*.5),.055,8)
        k.tube("alu",(cx+L/2-.05,y,z),(cx+L/2+.30,y,z),.16,16);k.path("silver",[(cx+L/2+.25,y,z),(cx+L/2+.6,y*.8,z*.8),(cx+L/2+.8,np.sign(y)*.8,np.sign(z)*.6)],.07,8)
    d=h+1.32
    for i,(sy,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):tank(-7.6,8.2,1.62,sy*d,sz*d,"gold" if i%2==0 else "blanket",10+i)
    for i,(sy,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):tank(-.4,2.5,1.25,sy*(h+1.0),sz*(h+1.0),"blanket" if i%2==0 else "gold",20+i,4,8)
    for i,(sy,sz) in enumerate([(1,1),(-1,-1)]):tank(2.6,1.5,.75,sy*(h+.6),sz*(h+.6),"silver",30+i,3,6)
    # radiators: thin white panels on folding arms, edge-on to the big sun
    for x,sg,w in[(8.2,1,2.45),(8.2,-1,2.45),(14.4,1,2.45),(14.4,-1,2.45)]:
        y0=h+.5;k.box("alu",(x,sg*(h+.25),0),(1.0,.55,.7),.06);k.tube("paint",(x-1.05,sg*y0,0),(x+1.05,sg*y0,0),.09,12);nseg=5;sl=2.75
        for q in range(nseg):
            ya=y0+.25+q*(sl+.14);yc=sg*(ya+sl/2);dz=.06*math.sin(q*2.1+x);k.box("rad",(x,yc,dz),(w,sl,.045),.012);k.tube("alu",(x-w/2-.03,sg*ya,dz),(x-w/2-.03,sg*(ya+sl),dz),.05,8);k.tube("alu",(x+w/2+.03,sg*ya,dz),(x+w/2+.03,sg*(ya+sl),dz),.05,8);k.tube("steel",(x-w/2,sg*(ya+sl+.07),0),(x+w/2,sg*(ya+sl+.07),0),.035,8)
            if q<nseg-1:
                for e in(-.8,0,.8):k.box("alu",(x+e,sg*(ya+sl+.07),0),(.22,.26,.10),.02)
        yt=sg*(y0+.25+nseg*(sl+.14));k.box("orange",(x,yt+sg*.02,0),(w+.1,.16,.07),.02);k.tube("lampr" if sg>0 else "lampg",(x,yt+sg*.12,0),(x,yt+sg*.18,0),.05,10)
        for e in(-1,1):k.tube("paint",(x+e*.95,sg*(y0+.1),0),(x+e*.2,sg*h,-h),.04,8)
    # dish on a boom
    p=np.array([19.6,.0,h]);q=p+[-.6,0,3.1];k.tube("paint",p,q,.09,12);k.box("alu",q,(.42,.42,.42),.06);ax=np.array([-.55,.35,.76]);ax/=np.linalg.norm(ax);t1=np.cross(ax,[0,1,0]);t1/=np.linalg.norm(t1);t2=np.cross(ax,t1)
    dish=lambda u,v,o=0:tuple((q+ax*(.35+.42*0))[i]+ax[i]*(.52*u*u+o)+(t1[i]*np.cos(v*2*np.pi)+t2[i]*np.sin(v*2*np.pi))*1.55*u for i in range(3));k.surf("paint",dish,16,64,(.03,1),flip=False);k.surf("alu",lambda u,v:dish(u,v,-.04),16,64,(.03,1),flip=True)
    for j in range(3):t=j*2.094;k.tube("alu",q+ax*.85+(t1*math.cos(t)+t2*math.sin(t))*1.5,q+ax*1.55,.022,6)
    k.tube("dark",q+ax*1.45,q+ax*1.72,.11,12)
    # reaction control quads and running lights
    for x in(24.6,-14.4):
        for y,z in cor:
            u=np.array([0,np.sign(y),np.sign(z)])/2**.5;c=np.array([x,y,z])+u*.42;k.box("paint",c,(.55,.46,.46),.05)
            for dv in([1,0,0],[-1,0,0],[0,-u[2],u[1]],[0,u[2],-u[1]]):dv=np.array(dv);k.tube("bell",c+dv*.24,c+dv*.50,.045,14,.12,False)
    # aft: thrust cone, shield, three engines
    a=X[0];k.surf("paint",cyl(a-.1,a-2.6,1.9,2.9),6,72,flip=True);k.surf("dark",cyl(a-.1,a-.101,1.9,.1),1,48);k.surf("silver",quilt((np.linspace(a-2.6,a-3.7,9),np.full(9,2.95),0,0),2,18,.05,.012,44),24,240,flip=True);k.surf("dark",cyl(a-3.7,a-3.71,2.98,.1),1,72,flip=True);k.surf("orange",cyl(a-1.9,a-2.25,2.64,2.78),1,72,off=.012,flip=True)
    k.surf("d_warn",cyl(a-.9,a-1.7,2.22,2.54),6,20,(0,1),(.12,.24),off=.015,flip=True)
    for j in range(8):t=j*math.pi/4;k.tube("paint",(a+.1,1.6*math.cos(t),1.6*math.sin(t)),(a-2.5,2.96*math.cos(t),2.96*math.sin(t)),.06,8)
    for j in range(3):
        t=math.pi/2+j*2*math.pi/3;y,z=1.45*math.cos(t),1.45*math.sin(t);s=np.linspace(0,1,24);bx=a-4.5-2.7*s;br=.24+.86*np.sqrt(np.clip(s,0,1))*(.75+.25*s);k.surf("bell",lambda u,v:(np.interp(u,s,bx),y-np.interp(u,s,br)*np.sin(v*2*np.pi),z+np.interp(u,s,br)*np.cos(v*2*np.pi)),40,64,flip=True);k.surf("dark",lambda u,v:(np.interp(u,s,bx),y-(np.interp(u,s,br)-.03)*np.sin(v*2*np.pi),z+(np.interp(u,s,br)-.03)*np.cos(v*2*np.pi)),40,64)
        for u in(.25,.5,.75,1.):k.surf("steel",cyl(np.interp(u,s,bx)+.03,np.interp(u,s,bx)-.03,np.interp(u,s,br)+.03,cy=y,cz=z),1,64,flip=True)
        k.tube("steel",(a-3.6,y,z),(a-4.6,y,z),.34,24,.22);k.path("copper",[(a-3.7,y*1.35,z*1.35),(a-4.1,y*1.45,z*1.45),(a-4.7,y*1.2,z*1.2)],.06,8)
    return k.build()

# ---------- Moli ----------
def scout():
    k=Kit("moli");xs=np.array([4.35,4.1,3.6,2.9,2.0,.8,-.8,-2.4,-3.8,-4.7,-5.0]);wd=np.array([.78,.90,1.02,1.13,1.22,1.27,1.25,1.12,.90,.72,.66]);tp=np.array([.62,.74,.94,1.16,1.30,1.30,1.18,1.02,.84,.70,.62]);bt=np.array([.62,.72,.80,.84,.86,.86,.84,.78,.64,.48,.40]);T=np.linspace(0,1,len(xs))
    from numpy.polynomial import polynomial as _p
    def sp(u,a):
        i=np.clip((u*(len(a)-1)).astype(int),0,len(a)-2);f=u*(len(a)-1)-i;g=lambda j:a[np.clip(j,0,len(a)-1)];p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2);return .5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3)
    def body(u,v):
        u=np.asarray(u,float);t=v*2*np.pi;c,s=np.cos(t),np.sin(t);w=sp(u,wd);z=np.where(c>0,sp(u,tp),sp(u,bt));e=2/np.where(c>0,2.25,3.1);return sp(u,xs),-w*np.sign(s)*np.abs(s)**e,z*np.sign(c)*np.abs(c)**e
    k.surf("skin",body,120,144,mats=lambda u,v:"tile" if .33<v<.67 else("orange" if u<.030 else "skin"))
    # nose: the face that meets the capture ring
    k.surf("paint",cyl(4.35,4.46,.80,.74),1,64);k.surf("steel",cyl(4.46,4.52,.74,.70),1,64);k.surf("steel",cyl(4.52,4.521,.70,.46),1,64);k.surf("dark",cyl(4.44,4.441,.46,.02),1,48)
    rx=4.62;k.surf("paint",cyl(4.40,rx,1.36,1.46),1,96);k.surf("steel",cyl(rx,rx+.05,1.50),1,96);k.surf("steel",cyl(rx+.05,rx+.051,1.50,1.34),1,96);k.surf("steel",cyl(rx+.05,4.40,1.34,1.30),1,96)
    for j in range(6):
        t=j*math.pi/3+math.pi/6;u=np.array([0,math.cos(t),math.sin(t)]);k.tube("paint",np.array([3.75,0,0])+u*np.array([1,.96,.86]),np.array([4.5,0,0])+u*1.40,.055,10);k.box("orange",np.array([4.5,0,0])+u*1.42,(.22,.20,.20),.03)
    for j in range(60):t=(j+.5)*2*math.pi/60;u=np.array([0,math.cos(t),math.sin(t)]);q=np.array([rx+.051,0,0])+u*1.42;k.tube("dark",q,q+[.004,0,0],.019,14);k.tube("alu",q,q+[.012,0,0],.012,6);q=np.array([rx-.05,0,0])+u*1.452;k.tube("alu",q,q+u*.016,.016,6)
    for sg in(-1,1):k.path("dark",[(3.7,sg*.62,.62),(3.95,sg*.82,.80),(4.25,sg*.93,.93),(4.5,sg*.97,.97)],.016,8);k.path("orange",[(3.7,sg*.58,.65),(3.95,sg*.77,.85),(4.25,sg*.90,.97),(4.5,sg*.94,1.0)],.010,8)
    # windscreen and side windows, fitted to the hull
    for v0,v1 in[(-.075,-.006),(.006,.075),(-.150,-.087),(.087,.150)]:k.surf("dark",body,8,12,(.215,.345),(v0-.004,v1+.004),off=.010);k.surf("glass",body,8,12,(.226,.334),(v0+.003,v1-.003),off=.022)
    for u in(.40,.455,.51):
        for sg in(-1,1):
            v=sorted((sg*.158,sg*.196));k.surf("dark",body,4,6,(u,u+.034),v,off=.010);k.surf("lit" if u<.5 else "glass",body,4,6,(u+.005,u+.029),(v[0]+.005,v[1]-.005),off=.020)
    for sg in(-1,1):
        v=sorted((sg*.19,sg*.262));k.surf("d_stripe",body,30,6,(.52,.93),v,off=.010)
    k.surf("orange",body,30,10,(.36,.94),(-.018,.018),off=.007);k.surf("d_moli",lambda u,v:body(1-u,v),24,8,(.10,.42),(.18,.115),off=.012);k.surf("d_moli",lambda u,v:body(u,1-v),24,8,(.58,.90),(.18,.115),off=.012)
    # wings: long and slim like the bird, orange leading edge and tips
    fo=lambda c:np.where(c<.5,1-2*c,2*c-1)
    def wing(st,sg,mt):
        st=np.array(st,float);tt=np.linspace(0,1,len(st))
        def f(u,v):
            y,xl,ch,z,th=[np.interp(u,tt,st[:,i]) for i in range(5)];c=np.abs(2*v-1);c=c**1.7;t=5*th*(.2969*np.sqrt(c+1e-9)-.126*c-.3516*c**2+.2843*c**3-.1036*c**4);cam=.02*4*c*(1-c);sd=np.where(v<.5,1,-1)*1.;return xl-c*ch,sg*y,z+(sd*t+cam)*ch
        k.surf("wing",f,46,60,flip=sg>0,mats=mt)
    for sg in(-1,1):
        ws=[(.85,1.95,4.55,-.34,.105),(1.5,1.15,3.55,-.30,.105),(2.4,.45,2.65,-.24,.10),(4.2,-.25,1.95,-.10,.095),(5.9,-.85,1.40,.06,.09),(6.35,-1.12,1.08,.14,.085),(6.62,-1.48,.78,.36,.08),(6.78,-1.86,.52,.74,.08),(6.84,-2.10,.38,1.02,.08)]
        wing(ws,sg,lambda u,v:"orange" if (abs(2*v-1)**1.7<.062 and u>.13) or u>.60 else("tile" if v>.5 else "wing"))
        wing([(.35,-3.15,1.75,.55,.10),(1.25,-3.95,1.25,1.50,.09),(1.95,-4.55,.82,2.25,.08)],sg,lambda u,v:"orange" if u>.68 or abs(2*v-1)**1.7<.06 else "wing")
        k.tube("bell",(-4.75,sg*.33,.12),(-5.75,sg*.36,.14),.20,28,.36,False);k.tube("dark",(-4.95,sg*.33,.12),(-5.60,sg*.36,.14),.16,24,.31,False);k.tube("alu",(-4.6,sg*.33,.12),(-4.98,sg*.33,.12),.25,24)
        for x,z in((3.3,.35),(-3.9,.42)):
            y=sg*(1.05 if x>0 else .86)
            for dx in(-.13,.13):k.tube("dark",(x+dx,y-.05*sg,z),(x+dx,y+.035*sg,z),.055,14)
        k.tube("lampr" if sg>0 else "lampg",(-1.42,sg*6.70,.40),(-1.30,sg*6.72,.40),.04,8)
    k.box("paint",(-.6,0,1.30),(1.1,.42,.16),.05);k.tube("alu",(-1.6,0,1.12),(-1.75,0,1.72),.018,6);k.box("dark",(1.35,0,1.36),(.30,.26,.16),.04);k.tube("lamp",(3.62,.42,-.72),(3.66,.42,-.72),.055,12);k.tube("lamp",(3.62,-.42,-.72),(3.66,-.42,-.72),.055,12)
    return k.build()
