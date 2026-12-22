import sys;sys.path.insert(1,'/root/w/blib')
import bpy,sys,numpy as np,time,json,math;sys.path.insert(0,'/root/w/lib')
from mats import *;from mathutils import Vector
t0=time.time();bpy.ops.wm.open_mainfile(filepath='/root/w/scene/city.blend');sc=bpy.context.scene;P=np.load('/root/w/scene/props.npz');rng=np.random.default_rng(11);A=json.load(open('/root/w/scene/ave.json'));LX,RX=A['L'],A['R'];ST=A['streets']
AZ,EL=math.radians(100),math.radians(42);D=Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL)));so=bpy.data.objects['sun'];so.rotation_euler=D.to_track_quat('Z','Y').to_euler();so.data.energy=6.4;so.data.color=(1,.93,.83)
sk=[n for n in sc.world.node_tree.nodes if n.type=='TEX_SKY'][0];sk.sun_elevation=EL;sk.sun_rotation=AZ;[n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'][0].inputs[1].default_value=.135
def coll(n):c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
src=coll('src');src.hide_render=True;life=coll('life');green=coll('green')
def paint():
    t=NT('paint');o=t.n('ObjectInfo');n=t.noise(2.5,4,t.n('TexCoord').outputs['Object']);c=t.mixc(t.math('MULTIPLY',n,.18),o.outputs['Color'],(.12,.11,.10));return t.done(t.bsdf(c,.34,0,.5,Coat_Weight=.8,Coat_Roughness=.06))
def em(n,c,e,b=.4):t=NT(n);x=t.bsdf(c,b);x.inputs['Emission Color'].default_value=(*c,1);x.inputs['Emission Strength'].default_value=e;return t.done(x)
def fl(n,c,r=.5,m=0.,s=.5):t=NT(n);return t.done(t.bsdf(c,r,m,s))
cg=NT('cglass');cgl=cg.done(glass(cg,(.012,.013,.014),.06,(.85,.9,.9)))
CAR=[paint(),cgl,fl('rubber',(.02,.02,.021),.7),fl('alloy',(.45,.45,.46),.3,1.),em('headl',(.9,.92,.95),.6,.1),em('taill',(.45,.02,.012),.9,.2),None]
def objc(n,r=.7,k=1.):
    t=NT(n);o=t.n('ObjectInfo');h=t.n('HueSaturation');t.l(o.outputs['Color'],h.inputs['Color']);h.inputs['Value'].default_value=k;return t.done(t.bsdf(h.outputs[0],r,0,.3))
def bark():t=NT('bark');n=t.noise(9,4,t.n('TexCoord').outputs['Object']);return t.done(t.bsdf(t.ramp(n,[(.3,(.05,.04,.03)),(.7,(.17,.145,.115))]),.9))
def leaf(n,stops,tr=.45):
    t=NT(n);o=t.n('ObjectInfo');nz=t.noise(.7,2,t.n('TexCoord').outputs['Object']);c=t.ramp(t.math('ADD',t.math('MULTIPLY',o.outputs['Random'],.86),t.math('MULTIPLY',nz,.16)),stops);d=t.n('BsdfDiffuse');t.l(c,d.inputs[0]);x=t.n('BsdfTranslucent');t.l(t.mixc(1,c,(1.35,1.45,.6),'MULTIPLY'),x.inputs[0]);return t.done(t.mixs(tr,d.outputs[0],x.outputs[0]))
G1=[(0,(.045,.085,.018)),(.35,(.07,.12,.022)),(.62,(.11,.15,.028)),(.80,(.22,.19,.035)),(.90,(.36,.20,.035)),(.97,(.40,.13,.03)),(1,(.30,.08,.025))]
LP=leaf('leafpark',G1);LS=leaf('leafstreet',[(0,(.07,.12,.025)),(.5,(.12,.17,.03)),(.8,(.24,.23,.04)),(1,(.40,.28,.04))]);BK=bark()
def me(n,mats,sm=True):
    v,f,m=[P[f'{n}_{a}'] for a in 'vfm'];x=bpy.data.meshes.new(n);x.vertices.add(len(v));x.vertices.foreach_set('co',v.ravel());x.loops.add(f.size);x.loops.foreach_set('vertex_index',f.ravel());x.polygons.add(len(f));x.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*3);x.polygons.foreach_set('material_index',m.astype(np.int32));x.update(calc_edges=True)
    for q in mats:x.materials.append(q)
    if sm:x.polygons.foreach_set('use_smooth',np.ones(len(f),bool));x.set_sharp_from_angle(angle=math.radians(38))
    return x
sg=em('cabsign',(.95,.9,.7),.8);M={}
for n in('sedan','suv','cab','cabsuv','van'):M[n]=me(n,CAR[:6]+[sg])
M['truck']=me('truck',CAR[:6]+[fl('cabw',(.65,.65,.63),.4)]);M['bus']=me('bus',CAR[:6]+[fl('busblue',(.03,.12,.34),.35)])
skin=fl('skin',(.42,.25,.17),.6);hair=fl('hair',(.03,.022,.018),.6);jean=[fl(f'jean{i}',c,.8) for i,c in enumerate(((.03,.035,.06),(.02,.02,.022),(.10,.09,.075),(.05,.07,.11)))]
for i in range(5):M[f'man{i}']=me(f'man{i}',[objc(f'coat{i}'),jean[i%4],skin,hair])
steel=fl('lampst',(.10,.105,.10),.5,.4);M['lamp']=me('lamp',[steel,fl('lampg',(.7,.7,.68),.3)]);M['signal']=me('signal',[steel,steel,fl('sigy',(.62,.36,.03),.5),fl('sigoff',(.02,.02,.02),.4),em('sigg',(.05,.8,.45),4.)])
wd=NT('wood');wv=wd.n('TexCoord').outputs['Object'];vm=wd.n('VectorMath',operation='MULTIPLY');wd.l(wv,vm.inputs[0]);vm.inputs[1].default_value=(6,6,.35);wood=wd.done(wd.bsdf(wd.ramp(wd.noise(1.3,5,vm.outputs[0],.7),[(.3,(.07,.05,.035)),(.7,(.26,.19,.13))]),.85));M['tank']=me('tank',[wood,fl('tarp',(.09,.085,.08),.8),wood,fl('tst',(.06,.055,.05),.6,.5)])
for i in range(3):M[f'tree{i}']=me(f'tree{i}',[BK,LS],False)
for i in range(5):M[f'park{i}']=me(f'park{i}',[BK,LP],False)
def ob(n,loc,rz=0,s=1.,c=(1,1,1),cl=life,nm=None):
    o=bpy.data.objects.new(nm or n,M[n]);o.location=loc;o.rotation_euler=(0,0,rz);o.scale=(s,)*3 if np.isscalar(s) else s;o.color=(*c,1);cl.objects.link(o);return o
def scatter(n,mesh,pts,rot,scl):
    x=bpy.data.meshes.new('pts_'+n);x.vertices.add(len(pts));x.vertices.foreach_set('co',np.asarray(pts,np.float32).ravel())
    for k,a in(('rz',rot),('sc',scl)):q=x.attributes.new(k,'FLOAT','POINT');q.data.foreach_set('value',np.asarray(a,np.float32))
    h=bpy.data.objects.new('pts_'+n,x);green.objects.link(h);so_=bpy.data.objects.new('src_'+n,M[mesh]);src.objects.link(so_);g=bpy.data.node_groups.new('sc_'+n,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=g.nodes.new;L=g.links.new
    i,o=N('NodeGroupInput'),N('NodeGroupOutput');ip=N('GeometryNodeInstanceOnPoints');oi=N('GeometryNodeObjectInfo');oi.inputs['Object'].default_value=so_;oi.inputs['As Instance'].default_value=True
    def at(nm):a=N('GeometryNodeInputNamedAttribute');a.data_type='FLOAT';a.inputs[0].default_value=nm;return a.outputs[0]
    cx=N('ShaderNodeCombineXYZ');L(at('rz'),cx.inputs[2]);er=N('FunctionNodeEulerToRotation');L(cx.outputs[0],er.inputs[0]);cs=N('ShaderNodeCombineXYZ');s=at('sc');[L(s,cs.inputs[k]) for k in range(3)];L(i.outputs[0],ip.inputs['Points']);L(oi.outputs['Geometry'],ip.inputs['Instance']);L(er.outputs[0],ip.inputs['Rotation']);L(cs.outputs[0],ip.inputs['Scale']);L(ip.outputs[0],o.inputs[0]);md=h.modifiers.new('gn','NODES');md.node_group=g
# --- Central Park, minus lawns, roads, water and buildings
mk=np.load('/root/w/scene/masks.npz');x0,x1,y0,y1,s=mk['ext'];pk=(mk['pk']>127)&(mk['rd']<60)&(mk['wt']<40);import geo
bd=np.load('/root/w/scene/bld.npz');lawn=[(-73.9753,40.7718,95,150),(-73.9665,40.7815,120,170),(-73.9787,40.7690,75,85),(-73.9560,40.7925,150,170),(-73.9700,40.7760,30,40),(-73.9735,40.7664,22,45),(-73.9730,40.7700,35,45)]
n=60000;pt=np.stack([rng.uniform(-900,700,n),rng.uniform(985,5200,n)],1);ij=((pt[:,0]-x0)*s).astype(int),((y1-pt[:,1])*s).astype(int);ok=pk[ij[1],ij[0]]&(pt[:,1]>1012)
for lo,la,a,b in lawn:c=geo.ll(lo,la);ok&=(((pt-c)/[a,b])**2).sum(1)>1
pt=pt[ok];from scipy.spatial import cKDTree
b=bd['cx'][(bd['top']>2)&(bd['cx'][:,1]>900)];pt=pt[cKDTree(b).query(pt)[0]>13];tr=cKDTree(pt);kill=set()
for i,j in tr.query_pairs(5.2):
    if i not in kill:kill.add(j)
pt=pt[[i for i in range(len(pt)) if i not in kill]];v=rng.integers(0,5,len(pt));print('park trees',len(pt))
for k in range(5):q=pt[v==k];scatter(f'park{k}',f'park{k}',np.c_[q,np.zeros(len(q))-.3],rng.uniform(0,6.28,len(q)),rng.uniform(.62,1.15,len(q)))
# --- street trees from the census
T=json.load(open('/root/w/geo/trees.json'));p=geo.ll([float(t['longitude']) for t in T],[float(t['latitude']) for t in T]);db=np.array([float(t['tree_dbh']) for t in T]);k=(p[:,1]>330)&(p[:,1]<3500);p,db=p[k],db[k];rdm=mk['rd'];ij=((p[:,0]-x0)*s).astype(int),((y1-p[:,1])*s).astype(int);v=rng.integers(0,3,len(p));print('street trees',len(p),'on 6th',((abs(p[:,0]-86.6)<18)&(p[:,1]<1000)).sum())
for k in range(3):m=v==k;q=p[m];scatter(f'st{k}',f'tree{k}',np.c_[q,np.zeros(len(q))],rng.uniform(0,6.28,len(q)),np.clip(.55+db[m]*.035,.55,1.25))
extra=[(x,y) for y in np.arange(520,985,11.) for x in(LX-1.5,RX+1.5) if not any(a-9<y<b+9 for a,b in ST) and np.min(np.hypot(*(p-[x,y]).T))>7 and rng.random()<.55];q=np.array(extra);scatter('ex','tree1',np.c_[q,np.zeros(len(q))],rng.uniform(0,6.28,len(q)),rng.uniform(.6,.95,len(q)))
# --- water tanks: near ones measured, far ones by age and height
tk=np.load('/root/w/scene/near.npz')['tank'];scatter('tk','tank',tk[:,:3],tk[:,4],tk[:,3]);V,N,S,K,B=[bd[a] for a in 'V N S K B'.split()];z=np.add.reduceat(V[:,2],S)/N;c=np.stack([np.add.reduceat(V[:,i],S)/N for i in(0,1)],1);lo=np.stack([np.minimum.reduceat(V[:,i],S) for i in(0,1)],1);hi=np.stack([np.maximum.reduceat(V[:,i],S) for i in(0,1)],1)
m=(K==1)&(c[:,1]>300)&(c[:,1]<3200)&(z>19)&(bd['year'][B]<1945)&(z>bd['top'][B]*.8)&((hi-lo).min(1)>9)&~((abs(c[:,0]-79)<420)&(c[:,1]<1010))&(rng.random(len(K))<.5);scatter('tkf','tank',np.c_[c[m],z[m]],rng.uniform(0,6,m.sum()),rng.uniform(.8,1.15,m.sum()));print('far tanks',m.sum())
# --- lamps and signals
for y in np.arange(505,985,32.):
    for x,r in((LX-.7,0),(RX+.7,math.pi)):
        if not any(a-3<y<b+3 for a,b in ST):ob('lamp',(x,y,0),r)
for a,b in ST:
    if a>480 and b<1000:ob('signal',(LX-.8,b+1.2,0),0);ob('signal',(RX+.8,b+1.2,0),math.pi,(1,-1,1))
# --- traffic: lane, y at t=0, speed (m/s). Drawn by the film script
YEL=(.80,.43,.025);COL=[(.55,.55,.54),(.02,.02,.022),(.30,.31,.32),(.10,.11,.13),(.62,.61,.58),(.05,.08,.16),(.22,.03,.025),(.02,.02,.022)];lw=(RX-LX)/5;cars=[]
for ln in range(5):
    y=470+rng.uniform(0,20);sp=[0.6,8.6,9.4,9.0,1.0][ln]
    while y<1180:
        k=rng.random();n='cabsuv' if k<.22 else 'cab' if k<.40 else 'suv' if k<.62 else 'sedan' if k<.82 else 'van' if k<.93 else 'truck' if k<.975 else 'bus'
        if ln in(0,4) and k<.4 and rng.random()<.5:n='van'
        c=YEL if n.startswith('cab') else (.60,.60,.58) if n in('van','truck','bus') else COL[rng.integers(8)];o=ob(n,(LX+(ln+.5)*lw+rng.normal(0,.12),y,0),rng.normal(0,.012),1,c,nm=f'car{len(cars)}');cars.append((o.name,o.location.x,y,0. if ln in(0,4) else sp*rng.uniform(.96,1.04)));y+={'bus':15,'truck':10.5}.get(n,7.4)+(rng.exponential(5) if ln in(1,2,3) else rng.exponential(2.2))
for a,b in ST: # cross streets
    if a<480 or b>1000:continue
    w=2 if b-a<14 else 4
    for ln in range(w):
        for sd in(-1,1):
            x=(LX-9 if sd<0 else RX+9)
            for _ in range(9):
                n=rng.choice(['cab','suv','sedan','van','cabsuv']);d=1 if (int(a)//80)%2 else -1;ob(n,(x+sd*0,a+(ln+.5)*(b-a)/w,0),-math.pi/2*d,1,YEL if n.startswith('cab') else COL[rng.integers(8)]);x+=sd*(5.6+rng.exponential(2.5))
# --- people on the pavements and crosswalks
np_=0
for _ in range(620):
    s_=rng.random()<.5;x=rng.uniform(LX-6.0,LX-2.3) if s_ else rng.uniform(RX+2.3,RX+6.0);y=rng.uniform(500,1000);c=[(.03,.03,.035),(.10,.11,.14),(.35,.32,.27),(.28,.05,.04),(.06,.10,.18),(.45,.44,.42),(.16,.14,.08),(.55,.25,.04)][rng.integers(8)];ob(f'man{rng.integers(5)}',(x,y,.0),0 if rng.random()<.5 else math.pi,rng.uniform(.93,1.05),c)
for a,b in ST:
    if 480<a<1000:
        for _ in range(16):ob(f'man{rng.integers(5)}',(rng.uniform(LX,RX),rng.choice([a-3.4,b+3.4])+rng.normal(0,.7),0),rng.choice([-1,1])*math.pi/2,1,(rng.uniform(.03,.4),)*3)
json.dump(cars,open('/root/w/scene/cars.json','w'));sc.render.film_transparent=True;bpy.ops.wm.save_as_mainfile(filepath='/root/w/scene/dressed.blend',compress=False);print('saved',len(cars),round(time.time()-t0,1))
