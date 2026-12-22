# Cheeks layer with alpha: herolayer.py fmt outdir scale spp frames
import bpy,sys,os,time,math;sys.path.insert(0,'/root/w/lib');import numpy as np;from path import *;from mathutils import Matrix,Vector;from ckbl import *
a=sys.argv[sys.argv.index('--')+1:];fmt,out,scale,spp=a[0],a[1],float(a[2]),int(a[3]);fr=sum([list(range(*(lambda q,s:(int(q[0]),int(q[1])+1,s))(p.split(':')[0].split('-'),int((p.split(':')+[1])[1])))) if '-' in p else [int(p)] for p in a[4].split(',')],[]);os.makedirs(out,exist_ok=True)
fr=[f for f in fr if not os.path.exists(f'{out}/{f:03d}.exr')]
if not fr:sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection;M=mats();SV=np.load('/root/w/scene/sunvis.npy')
AZ,EL=math.radians(100),math.radians(42);D=Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL)));sun=bpy.data.lights.new('s','SUN');sun.angle=.0093;sun.color=(1,.93,.83);so=bpy.data.objects.new('s',sun);so.rotation_euler=D.to_track_quat('Z','Y').to_euler();col.objects.link(so)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();e1=nt.nodes.new('ShaderNodeTexEnvironment');e2=nt.nodes.new('ShaderNodeTexEnvironment');mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';bg=nt.nodes.new('ShaderNodeBackground');wo=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(e1.outputs[0],mx.inputs[6]);nt.links.new(e2.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],bg.inputs[0]);nt.links.new(bg.outputs[0],wo.inputs[0]);bg.inputs[1].default_value=.95
# ---- drone materials
t=NT('dshell');p=t.attr('pan');q=t.noise(12,4,t.n('TexCoord').outputs['Object']);c=t.mixc(t.math('LESS_THAN',p,0.),(.76,.71,.61),(.80,.13,.012));c=t.mixc(t.math('LESS_THAN',t.math('ABSOLUTE',p),.004),c,(.03,.03,.03));M['dshell']=t.done(t.bsdf(t.mixc(t.math('MULTIPLY',q,.12),c,(.2,.17,.14)),.30,0,.5,Coat_Weight=.4))
t=NT('carbon');w_=t.n('TexChecker');t.l(t.n('TexCoord').outputs['Object'],w_.inputs[0]);w_.inputs['Scale'].default_value=60;w_.inputs[1].default_value=(.02,.02,.022,1);w_.inputs[2].default_value=(.045,.045,.05,1);M['carbon']=t.done(t.bsdf(w_.outputs[0],.32,0,.5,Coat_Weight=.6))
t=NT('prop');al=t.attr('al');rr=t.attr('rr');d=t.bsdf((.05,.05,.055),.35);tp=t.n('BsdfTransparent');tip=t.math('GREATER_THAN',rr,.88);d2=t.bsdf((.80,.16,.02),.4);k=t.math('ADD',t.math('MULTIPLY',t.math('ADD',.27,t.math('MULTIPLY',t.math('POWER',al,3.),.38)),t.math('SUBTRACT',1.25,t.math('MULTIPLY',rr,.6))),t.math('MULTIPLY',tip,-.10));M['prop']=t.done(t.mixs(k,tp.outputs[0],t.mixs(tip,d.outputs[0],d2.outputs[0])))
dr,_,_=load('/root/w/scene/drone.npz',M,col,'drone')
def drone_at(f):
    end=np.array([-.335,.17,.115]) if fmt=='d' else np.array([-.235,.16,.235]);k=ss(86,107,f);st=np.array([-1.0,-2.2,-.5]);mid=np.array([-.75,-.35,-.05]);b=st*(1-k)**2+2*mid*k*(1-k)+end*k*k;return b+np.array([.006*np.sin(f*.35),.004*np.cos(f*.27),.009*np.sin(f*.42)]),(-22*(1-k),-9*(1-k)+2*np.sin(f*.3),-46*k-10+0*f)
# ---- the cornice: weathered limestone cap, moulding, dentils, and what is left of the sunflower seeds
ledge=[]
def stone(n,tint,sc_=1.6):
    t=NT(n);tc=t.n('TexCoord').outputs['Object'];mp=t.n('Mapping');t.l(tc,mp.inputs[0]);mp.inputs['Scale'].default_value=(sc_,)*3
    def bx(im,cs):x=t.n('TexImage');x.image=bpy.data.images.load(f'/root/w/tex/{im}.jpg',check_existing=True);x.image.colorspace_settings.name=cs;x.projection='BOX';x.projection_blend=.25;t.l(mp.outputs[0],x.inputs[0]);return x.outputs[0]
    d=bx('concrete_floor_worn_001_d','sRGB');r=bx('concrete_floor_worn_001_r','Non-Color');hs=t.n('HueSaturation');hs.inputs['Saturation'].default_value=.55;hs.inputs['Value'].default_value=1.;t.l(d,hs.inputs['Color']);n1=t.noise(3.2,6,tc,.65);n2=t.noise(38,4,tc,.7);n3=t.noise(210,3,tc,.7)
    c=t.mixc(1,hs.outputs[0],tint,'MULTIPLY');c=t.mixc(.75,c,t.ramp(n1,[(.32,(.62,.59,.54)),(.55,(1.0,.98,.95)),(.75,(1.15,1.13,1.08))]),'MULTIPLY');c=t.mixc(t.math('MULTIPLY',t.math('GREATER_THAN',n2,.655),.45),c,(.10,.09,.075));x=t.bsdf(c,t.math('ADD',.45,t.math('MULTIPLY',r,.45)),0,.35);t.l(t.bump(t.math('ADD',t.math('MULTIPLY',n2,.8),t.math('ADD',t.math('MULTIPLY',n3,.35),t.math('MULTIPLY',d,.8))),.75,.0022),x.inputs['Normal']);return t.done(x)
ST1=stone('stone',(3.1,2.8,2.3));mr=fl=None
def addme(n,v,f,m,smooth=True,ang=30):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(q) for q in v],[],[tuple(int(i) for i in q) for q in f]);me.materials.append(m);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(ang))
    o=bpy.data.objects.new(n,me);col.objects.link(o);ledge.append(o);return o
rng=np.random.default_rng(4);an=np.linspace(0,np.pi/2,9);prof=[(-1.35,-.10),(-1.35,0)]+[(.030+.016*np.sin(q),-.016+.016*np.cos(q)) for q in an]+[(.046,-.055)]+[(.034+.012*np.cos(q),-.055-.010*np.sin(q)) for q in an[1:]]+[(.020,-.070)]+[(.020-.055*np.sin(q),-.070-.055*(1-np.cos(q))) for q in an[1:]]+[(-.040,-.135),(-.040,-.30),(-1.35,-.30)]
XE,YE=-.135,0. # the building's corner: front edge faces uptown, west edge hangs over the avenue
def run(path,open_ends=True,seed=0): # path: (x,y,nx,ny); mitred corner has normal (-1,1)
    r_=np.random.default_rng(seed);v=[];n=len(prof)-1;pr=prof[1:]
    for i_,(x,y,nx,ny) in enumerate(path):
        k=.004 if i_ in(0,len(path)-1) else 0
        for o_,z in pr:v.append((x+nx*(o_-k*(o_>.0)),y+ny*(o_-k*(o_>.0)),z-(k if z>-.02 else 0)+r_.normal(0,.00025)*(z>-.06)))
    f=[(a_*n+j_,a_*n+j_+1,(a_+1)*n+j_+1,(a_+1)*n+j_) for a_ in range(len(path)-1) for j_ in range(n-1)]+[tuple(range(n))[::-1],tuple((len(path)-1)*n+j_ for j_ in range(n))];return v,f
prof=[(0,0)]+prof[2:-1]
def block(path,top,seed):
    v,f=run(path,seed=seed);addme('cap',v,f,ST1);z=0.;t_=[(x,y,z) for x,y in top];addme('captop',t_,[tuple(range(len(t_)))],ST1,False)
g=.003;L1,L2=.60,-.62
block([(L1-g,YE,0,1)]+[(x,YE,0,1) for x in np.linspace(L1-.05,.02,8)]+[(XE,YE,-1,1)]+[(XE,y,-1,0) for y in np.linspace(-.02,L2+.05,8)]+[(XE,L2+g,-1,0)],[(XE-.030,YE+.030),(XE-.030,L2+g),(L1-g,L2+g),(L1-g,YE+.030)],1)
xs=[L1,1.72,2.85,4.0]
for i_,(a_,b_) in enumerate(zip(xs[:-1],xs[1:])):block([(x,YE,0,1) for x in np.linspace(b_-g,a_+g,10)],[(a_+g,YE+.030),(a_+g,L2+g),(b_-g,L2+g),(b_-g,YE+.030)],10+i_)
ys=[L2,-1.7,-2.9,-4.1]
for i_,(a_,b_) in enumerate(zip(ys[:-1],ys[1:])):block([(XE,y,-1,0) for y in np.linspace(a_-g,b_+g,10)],[(XE-.030,a_-g),(XE-.030,b_+g),(L1-g,b_+g),(L1-g,a_-g)],20+i_)
mo=NT('mortar');mm=mo.done(mo.bsdf((.20,.175,.14),.95));addme('mortar',[(XE-.02,.02,-.007),(XE-.02,-4,-.007),(4,-4,-.007),(4,.02,-.007),(XE-.02,.02,-.29),(XE-.02,-4,-.29),(4,.02,-.29)],[(0,1,2,3),(0,4,5,1),(3,6,4,0)],mm,False)
def dent(cx,cy,sx,sy):v=[(cx+a_*sx,cy+b_*sy,z) for a_ in(-1,1) for b_ in(-1,1) for z in(-.185,-.137)];addme('dentil',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],ST1,False)
for x in np.arange(XE+.02,3.6,.105):dent(x,-.012,.030,.026)
for y in np.arange(-.12,-3.6,-.105):dent(XE+.012,y,.026,.030)
sd=NT('seed');tc=sd.n('TexCoord').outputs['Object'];wv=sd.n('TexWave',wave_type='BANDS',bands_direction='X');sd.l(tc,wv.inputs[0]);wv.inputs['Scale'].default_value=150;sm_=sd.done(sd.bsdf(sd.mixc(sd.math('GREATER_THAN',wv.outputs[1],.55),(.035,.03,.027),(.70,.66,.56)),.5))
u=np.linspace(0,np.pi,9);vv=np.linspace(0,2*np.pi,13)[:-1];sv=np.array([[(.0026*np.sin(p_)*np.cos(q_)*(1-.35*np.cos(p_)),.0052*np.cos(p_),.0012*np.sin(p_)*np.sin(q_)) for q_ in vv] for p_ in u]).reshape(-1,3);sf=[(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in range(8) for j in range(12)]
base=addme('seed',sv,sf,sm_);base.location=(9,9,9)
for i in range(30):
    r_=abs(rng.normal(0,.030));q_=rng.uniform(0,6.28);o=bpy.data.objects.new('seed',base.data);col.objects.link(o);ledge.append(o);x,y=.135+r_*np.cos(q_)*1.2,-.045+r_*np.sin(q_);o.location=(x,min(y,.026),.0013+(.002 if i%5==0 else 0));o.rotation_euler=(rng.normal(0,.25),rng.normal(0,.35),rng.uniform(0,6.28));o.scale=(rng.uniform(.8,1.1),)*3
# ---- camera and render
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);co.rotation_mode='QUATERNION';col.objects.link(co);sc.camera=co;cam.clip_start=.01;cam.clip_end=3000;W,H=(1920,1080) if fmt=='d' else (900,1600);sc.render.resolution_x,sc.render.resolution_y=W,H;sc.render.resolution_percentage=int(round(scale*100));cam.sensor_fit='HORIZONTAL';cam.sensor_width=36 if fmt=='d' else 20.25
sc.render.engine='CYCLES';c=sc.cycles;c.samples=spp;c.adaptive_threshold=.02;c.adaptive_min_samples=12;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='FAST';c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=3;c.transparent_max_bounces=12;c.sample_clamp_indirect=3;c.caustics_reflective=c.caustics_refractive=False;sc.render.film_transparent=True;sc.render.use_motion_blur=True;sc.render.motion_blur_position='CENTER';sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='16';sc.render.image_settings.color_mode='RGBA';bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR';S=2
for f in fr:
    t0=time.time()
    for o in list(col.objects):
        if o.name.startswith(('ck','cable')):me=o.data;o_=o.name;bpy.data.objects.remove(o)
    for b in(bpy.data.meshes,bpy.data.hair_curves,bpy.data.curves):
        for x in list(b):
            if x.users==0:b.remove(x)
    e,obs,d=load(f'/root/w/scene/ck/{f:03d}.npz',M,col);h0=hero(f)
    if 'cable_pts' in d.files:
        p=d['cable_pts'];p=p[:np.searchsorted(np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))],260)+1]
        import cheeks as ck;seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];n_=min(int(min(seg[-1],1.6)/.0011),1500);s1=np.linspace(0,min(seg[-1],1.6),max(n_,8));s2=np.linspace(1.6,seg[-1],60) if seg[-1]>1.7 else np.array([]);ss_=np.r_[s1,s2[1:]] if len(s2) else s1;q=np.stack([np.interp(ss_,seg,p[:,i]) for i in range(3)],1);tg=U3_=np.gradient(q,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-12;ax=np.cross(tg,[.2,.9,-.3]);ax/=np.linalg.norm(ax,axis=1)[:,None];bx_=np.cross(tg,ax)
        for k in range(3): # three-strand lay
            ph=ss_*2*np.pi/.011+k*2.094;v,fc=ck.tube(q+(ax*np.cos(ph)[:,None]+bx_*np.sin(ph)[:,None])*.00098,.00106,7);o=bpy.data.objects.new(f'cable{k}',tomesh(f'cable{k}',v,fc,{},M['steel']));col.objects.link(o);o.location=(0,0,0);obs.append(o);o.parent=None
    e.animation_data_clear();co.animation_data_clear();cam.animation_data_clear();dr.animation_data_clear();cabs=[o for o in obs if o.name.startswith('cable')]
    for dl in(-.5,0,.5):
        g=f+dl;F=g*S;q=pose(g,fmt);r_,u_,b_=basis(q);m=np.stack([r_,u_,b_],1);co.location=q['c']-h0;co.rotation_quaternion=Matrix(m.tolist()).to_quaternion();cam.lens=q['lens'];e.location=hero(g)-h0
        for o,p_ in((co,'location'),(co,'rotation_quaternion'),(cam,'lens'),(e,'location')):o.keyframe_insert(p_,frame=F)
        for o in cabs:o.location=hero(g)-h0;o.keyframe_insert('location',frame=F)
        dp,drr=drone_at(g);dr.location=hero(g)-h0+dp;dr.rotation_euler=[math.radians(x) for x in drr];dr.keyframe_insert('location',frame=F);dr.keyframe_insert('rotation_euler',frame=F)
    off=PERCH-h0;hid=f>33
    for o in ledge:
        o.hide_render=hid or o is base
        if 'x0' not in o:o['x0']=list(o.location)
        o.location=[a_+b__ for a_,b__ in zip(o['x0'],off)]
    for o in col.objects:
        if o.name.startswith('drone'):o.hide_render=f<86
    a_=min(f//4*4,120);b2=min(a_+4,120);e1.image=bpy.data.images.load(f'/root/w/scene/env/{a_:03d}.exr',check_existing=True);e2.image=bpy.data.images.load(f'/root/w/scene/env/{b2:03d}.exr',check_existing=True);mx.inputs[0].default_value=(f-a_)/4;sun.energy=max(8.6*float(SV[f]),.001);sc.render.motion_blur_shutter=pose(f,fmt)['sh']*S*.8;sc.frame_set(f*S);tmp=f'{out}/tmp{f:03d}';sc.render.filepath=tmp;bpy.ops.render.render(write_still=True);os.replace(tmp+'.exr',f'{out}/{f:03d}.exr');print('HERO',fmt,f,round(time.time()-t0,1),flush=True)
