import bpy,sys,numpy as np,time,json,math;sys.path.insert(0,'/root/w/lib')
from mats import *;from styles import ST
t0=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection
def mesh(name,v,loops,starts,mats,mi=None,uv=None,attrs={},smooth=False):
    me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype(np.float32).ravel());me.loops.add(len(loops));me.loops.foreach_set('vertex_index',loops.astype(np.int32));me.polygons.add(len(starts));me.polygons.foreach_set('loop_start',starts.astype(np.int32))
    if uv is not None:l=me.uv_layers.new(name='UVMap');l.uv.foreach_set('vector',uv.astype(np.float32).ravel())
    if mi is not None:me.polygons.foreach_set('material_index',mi.astype(np.int32))
    for k,(a,ty) in attrs.items():
        x=me.attributes.new(k,ty,'FACE')
        if ty=='FLOAT_COLOR':x.data.foreach_set('color',np.c_[a,np.ones(len(a))].astype(np.float32).ravel())
        else:x.data.foreach_set('value',a.astype(np.float32))
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.full(len(starts),smooth));me.update(calc_edges=True);o=bpy.data.objects.new(name,me);col.objects.link(o);return o
d=np.load('/root/w/scene/bld.npz');V,N,S,K,B,sty,tint,year,top=[d[k] for k in('V','N','S','K','B','sty','tint','year','top')];q=np.load('/root/w/scene/near.npz');drop=q['drop']
# ---- materials
def far(s):
    t=NT('far_'+s['n']);uv=t.uv();m=t.img(f"/root/w/tex/{s['n']}_m.png",uv);sp=t.n('SeparateColor');t.l(m.outputs[0],sp.inputs[0]);nm=t.img(f"/root/w/tex/{s['n']}_n.png",uv);nn=t.n('NormalMap');nn.uv_map='UVMap';t.l(nm.outputs[0],nn.inputs['Color']);g=t.math('MULTIPLY',sp.outputs[1],2.);geo=t.n('NewGeometry').outputs['Position']
    dirt=t.math('ADD',.78,t.math('MULTIPLY',t.noise(.045,4,geo),.44));c=t.n('VectorMath',operation='SCALE');t.l(t.attr('tint','Color'),c.inputs[0]);t.l(t.math('MULTIPLY',g,dirt),c.inputs[3])
    w=t.bsdf(c.outputs[0],.75 if s['wall']!='metal' else .45,0,.35);t.l(nn.outputs[0],w.inputs['Normal']);i=t.n('CombineColor');b=sp.outputs[2];[t.l(t.math('MULTIPLY',b,k),i.inputs[j]) for j,k in enumerate((1.,.97,.9))]
    gl=glass(t,i.outputs[0],s['r0'],(.80,.88,.92) if s['n']=='curtain' else (.72,.70,.66) if s['n']=='bronze' else (.85,.88,.9),nn.outputs[0]);return t.done(t.mixs(sp.outputs[0],w.outputs[0],gl))
def roofm():
    t=NT('roof');geo=t.n('NewGeometry').outputs['Position'];r=t.attr('rr');c=t.ramp(r,[(0,(.05,.05,.052)),(.25,(.16,.155,.15)),(.5,(.30,.285,.26)),(.72,(.42,.41,.39)),(.86,(.55,.55,.54)),(1,(.24,.14,.10))]);n=t.noise(.22,6,geo,.6);return t.done(t.bsdf(t.mixc(.55,c,t.ramp(n,[(.3,(.25,.25,.25)),(.7,(1.25,1.25,1.25))]),'MULTIPLY'),.85,0,.3))
FM=[far(s) for s in ST]+[roofm()]
# ---- far city
keep=(K<2)&~drop;idx=np.where(keep)[0];n=N[idx];ls=np.r_[0,np.cumsum(n)[:-1]];tot=n.sum();lv=np.repeat(S[idx]-ls,n)+np.arange(tot);v=V[lv];nx=np.r_[np.arange(1,tot),0];nx[ls+n-1]=ls;w=V[lv[nx]]
nr=np.stack([np.add.reduceat((v[:,1]-w[:,1])*(v[:,2]+w[:,2]),ls),np.add.reduceat((v[:,2]-w[:,2])*(v[:,0]+w[:,0]),ls)],1);nl=np.hypot(*nr.T);nn=nr/np.maximum(nl,1e-6)[:,None];dd=np.stack([-nn[:,1],nn[:,0]],1);pi=np.repeat(np.arange(len(n)),n)
u=(v[:,:2]*dd[pi]).sum(1);umin=np.minimum.reduceat(u,ls);W=np.maximum.reduceat(u,ls)-umin;b=B[idx];st=sty[b];bay=np.array([s['bay'] for s in ST])[st];fl=np.array([s['floor'] for s in ST])[st];nb=np.round(W/bay);blank=(nb<1)|(W<bay*.7);rng=np.random.default_rng(1);off=rng.integers(0,16,(len(n),2))
uu=((u-umin[pi])/np.maximum(W,1e-3)[pi]*nb[pi]+off[pi,0])/16;vv=(v[:,2]/fl[pi]+off[pi,1])/16;uu=np.where(blank[pi],.06/16,uu);uv=np.stack([uu,vv],1);roof=K[idx]==1;uv[roof[pi]]=v[roof[pi],:2]*.02
rr=rng.random(len(top));rr=np.where(year>1985,np.clip(rr*.5+.45,0,.9),rr);mesh('far',v,np.arange(tot),ls,FM,np.where(roof,len(ST),st),uv,{'tint':(tint[b],'FLOAT_COLOR'),'rr':(rr[b],'FLOAT')});print('far',len(n),round(time.time()-t0,1))
# ---- near facades
def nwall():
    t=NT('nwall');geo=t.n('NewGeometry').outputs['Position'];sc=t.n('VectorMath',operation='MULTIPLY');t.l(geo,sc.inputs[0]);sc.inputs[1].default_value=(1,1,.18);a=t.noise(.5,5,sc.outputs[0],.6);f=t.noise(9,3,geo,.6);uv=t.uv();br=t.n('TexBrick');t.l(uv,br.inputs['Vector']);br.inputs['Scale'].default_value=1;br.inputs['Brick Width'].default_value=1.2;br.inputs['Row Height'].default_value=.6;br.inputs['Mortar Size'].default_value=.012;br.inputs['Color1'].default_value=(1,1,1,1);br.inputs['Color2'].default_value=(.9,.9,.9,1);br.inputs['Mortar'].default_value=(.62,.62,.62,1)
    k=t.math('MULTIPLY',t.math('ADD',.66,t.math('MULTIPLY',a,.68)),t.math('ADD',.86,t.math('MULTIPLY',f,.28)));c=t.n('VectorMath',operation='SCALE');t.l(t.mixc(1,t.attr('tint','Color'),br.outputs[0],'MULTIPLY'),c.inputs[0]);t.l(k,c.inputs[3]);x=t.bsdf(c.outputs[0],.72,0,.35);t.l(t.bump(f,.25,.02),x.inputs['Normal']);return t.done(x)
def nglass(shop=False):
    t=NT('nshop' if shop else 'nglass');r=t.attr('rnd');uv=t.uv();sp=t.n('SeparateXYZ');t.l(uv,sp.inputs[0]);wn=t.n('TexWhiteNoise',noise_dimensions='1D');t.l(r,wn.inputs['W']);w=t.n('SeparateColor');t.l(wn.outputs['Color'],w.inputs[0])
    if shop:
        n=t.noise(3.5,4,t.n('NewGeometry').outputs['Position'],.7);c=t.ramp(n,[(.3,(.015,.013,.012)),(.5,(.09,.07,.05)),(.62,(.35,.26,.17)),(.72,(.12,.10,.10))]);gl=glass(t,c,.07,(.9,.92,.92));e=t.n('Emission');t.l(c,e.inputs[0]);e.inputs[1].default_value=.8;a=t.n('AddShader');t.l(gl,a.inputs[0]);t.l(e.outputs[0],a.inputs[1]);return t.done(a)
    dr=t.math('MULTIPLY',t.math('GREATER_THAN',w.outputs[0],.45),t.math('ADD',.2,t.math('MULTIPLY',w.outputs[1],.8)));bl=t.math('GREATER_THAN',sp.outputs[1],t.math('SUBTRACT',1.,dr));lv=t.math('ADD',.20,t.math('MULTIPLY',w.outputs[2],.30));room=t.math('ADD',.008,t.math('MULTIPLY',t.math('POWER',w.outputs[2],3.),.05));i=t.mixc(bl,t.mixc(room,(0,0,0),(1.,.9,.78)),t.mixc(lv,(0,0,0),(1.,.97,.9)))
    return t.done(glass(t,i,.17,(.82,.88,.92)))
def flat(n,c,r=.5,m=0.,s=.5):t=NT(n);return t.done(t.bsdf(c,r,m,s))
def nspan():t=NT('nspan');c=t.n('VectorMath',operation='SCALE');t.l(t.attr('tint','Color'),c.inputs[0]);c.inputs[3].default_value=.34;return t.done(t.bsdf(c.outputs[0],.35,.2,.5))
def tintm(n,r,s=.5,k=1.):t=NT(n);g=t.noise(1.3,5,t.n('NewGeometry').outputs['Position'],.6);c=t.n('VectorMath',operation='SCALE');t.l(t.attr('tint','Color'),c.inputs[0]);t.l(t.math('ADD',.7,t.math('MULTIPLY',g,.6)),c.inputs[3]);return t.done(t.bsdf(c.outputs[0],r,0,s))
Q=q['q'];nq=len(Q);mesh('near',Q.reshape(-1,3),np.arange(nq*4),np.arange(nq)*4,[nwall(),flat('nframe',(.09,.09,.092),.4,.3),nglass(),nspan(),nglass(True),tintm('nsign',.5),FM[-1],tintm('nmetal',.45)],q['m'],q['uv'].reshape(-1,2),{'tint':(q['ti'],'FLOAT_COLOR'),'rnd':(q['rn'],'FLOAT')});print('near',nq,round(time.time()-t0,1))
# ---- ground
def gmat(n,path,rough):
    t=NT(n);i=t.img(path,t.uv(),'sRGB','Linear','EXTEND');geo=t.n('NewGeometry').outputs['Position'];f=t.noise(18,3,geo,.7);x=t.bsdf(i.outputs[0],rough,0,.4);t.l(t.bump(f,.3,.012),x.inputs['Normal']);return t.done(x)
def plane(n,x0,x1,y0,y1,z,m):return mesh(n,np.array([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],float),np.arange(4),np.array([0]),[m],None,np.array([(0,0),(1,0),(1,1),(0,1)],float))
plane('gwide',-2300,2700,-700,6300,-.06,gmat('gwide','/root/w/tex/gw.png',.85));plane('gave',-20,190,340,1064,0.,gmat('gave','/root/w/tex/ga.png',.8));plane('gfar',-40000,40000,-40000,40000,-1.,flat('gfar',(.12,.13,.12),.9))
# ---- light: late September, about 11 am. Street frame: +Y is uptown, so the sun stands to the right and a little behind
sun=bpy.data.lights.new('sun','SUN');sun.energy=5.2;sun.angle=math.radians(.53);sun.color=(1,.945,.865);so=bpy.data.objects.new('sun',sun);col.objects.link(so);AZ,EL=math.radians(108),math.radians(41);from mathutils import Vector
D=Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL)));so.rotation_euler=D.to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('sky');sc.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();sk=nt.nodes.new('ShaderNodeTexSky');print([i.identifier for i in sk.bl_rna.properties['sky_type'].enum_items]);sk.sky_type='MULTIPLE_SCATTERING';sk.sun_disc=False;sk.sun_elevation=EL;sk.sun_rotation=AZ;sk.altitude=200;sk.air_density=1.;sk.ozone_density=2.4
try:sk.aerosol_density=.35
except AttributeError:sk.dust_density=.35
bg=nt.nodes.new('ShaderNodeBackground');bg.inputs[1].default_value=.16;o=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(sk.outputs[0],bg.inputs[0]);nt.links.new(bg.outputs[0],o.inputs[0])
cam=bpy.data.cameras.new('cam');cam.clip_end=60000;cam.clip_start=.05;co=bpy.data.objects.new('cam',cam);col.objects.link(co);sc.camera=co
sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.use_adaptive_sampling=True;c.max_bounces=4;c.diffuse_bounces=2;c.glossy_bounces=2;c.transmission_bounces=2;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;sc.render.use_persistent_data=True
bpy.ops.wm.save_as_mainfile(filepath='/root/w/scene/city.blend',compress=False);print('saved',round(time.time()-t0,1))
