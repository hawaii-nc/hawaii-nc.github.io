# the quiet moments: stills.py sit|hang|phone-d|phone-p|env scale spp outdir   (alpha EXR; env = city light at the phone ledge)
import bpy,sys,os,math,time;sys.path.insert(0,'/root/w/lib');a=sys.argv[sys.argv.index('--')+1:];what,scale,spp,out=a[0],float(a[1]),int(a[2]),a[3];os.makedirs(out,exist_ok=True)
import numpy as np;from stillcam import *;from mathutils import Matrix,Vector
if what in('env','city-d','city-p'):
    bpy.ops.wm.open_mainfile(filepath='/root/w/scene/dressed.blend');sc=bpy.context.scene;bpy.data.objects['sun'].data.energy=8.2;[n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'][0].inputs[1].default_value=.118;cam=sc.camera;cam.animation_data_clear();c=sc.cycles;c.samples=spp;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    if what=='env':
        cam.data.type='PANO';cam.data.panorama_type='EQUIRECTANGULAR';cam.rotation_mode='XYZ';cam.rotation_euler=(math.pi/2,0,-math.pi/2);cam.location=SPOT+[0,0,.12];sc.render.resolution_x,sc.render.resolution_y=640,320;sc.render.resolution_percentage=100;sc.render.film_transparent=False;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='16';sc.render.filepath='/root/w/scene/env/phone'
    else:
        fmt=what[-1];q=still(fmt);r,u,b=basis(q);cam.location=SPOT+q['c'];cam.rotation_mode='QUATERNION';cam.rotation_quaternion=Matrix(np.stack([r,u,b],1).tolist()).to_quaternion();cam.data.lens=q['lens'];cam.data.dof.use_dof=False;cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36 if fmt=='d' else 20.25;W,H=(1920,1080) if fmt=='d' else (900,1600);sc.render.resolution_x,sc.render.resolution_y=W,H;sc.render.resolution_percentage=int(scale*100)
        vl=sc.view_layers[0];vl.use_pass_mist=True;sc.world.mist_settings.start=0;sc.world.mist_settings.depth=8000;sc.world.mist_settings.falloff='LINEAR';c.denoising_input_passes='RGB_ALBEDO_NORMAL';sc.render.use_motion_blur=False;sc.render.image_settings.media_type='MULTI_LAYER_IMAGE';sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER';sc.render.image_settings.color_depth='16';sc.render.filepath=f'{out}/{what}'
    t=time.time();bpy.ops.render.render(write_still=True);print('STILL',what,round(time.time()-t,1));sys.exit()
# materials, sun, sky, drone and the stone come from the film's own layer script, so the light matches
S_=open('/root/w/lib/herolayer.py').read();i=S_.index('bpy.ops.wm.read_factory');j=S_.index("dr,_,_=load(");k0=S_.index('ledge=[]');k1=S_.index("ST1=stone(");k2=S_.index("def addme(");k3=S_.index("rng=np.random.default_rng(4)")
from path import *;from ckbl import *
exec(S_[i:j]);exec(S_[k0:k3]);import cheeks as ck
name='sit' if what=='face' else what.split('-')[0];fmt=what[-1] if '-' in what else 'd';e,obs,d=load(f'/root/w/scene/ck/still_{name}.npz',M,col);q=still(what if name!='phone' else fmt)
e1.image=e2.image=bpy.data.images.load('/root/w/scene/env/'+('phone' if name=='phone' else '000')+'.exr');sun.energy=8.6
turn=Matrix.Rotation(math.pi,4,'Z') if name=='phone' else Matrix.Identity(4);e.matrix_world=turn@Matrix.Scale(.1,4)
if name!='hang':
    dr,_,_=load('/root/w/scene/drone.npz',M,col,'drone');dr.location=q['drone'][0];dr.rotation_euler=[math.radians(x) for x in q['drone'][1]]
if name=='sit': # the page itself is the ledge: only the shadow he casts on it is kept
    o=addme('front',[(-2,.034,0),(2,.034,0),(2,.034,-1),(-2,.034,-1)],[(0,1,2,3)],ST1,False);o.is_shadow_catcher=True
if name=='hang':
    p=d['cable_pts'];seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];ss_=np.linspace(0,seg[-1],1300);Q=np.stack([np.interp(ss_,seg,p[:,i_]) for i_ in range(3)],1);tg=np.gradient(Q,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];ax=np.cross(tg,[.2,.9,-.3]);ax/=np.linalg.norm(ax,axis=1)[:,None];bx=np.cross(tg,ax)
    for k in range(3):ph=ss_*2*np.pi/.011+k*2.094;v,fc=ck.tube(Q+(ax*np.cos(ph)[:,None]+bx*np.sin(ph)[:,None])*.00075,.00082,8);o=bpy.data.objects.new(f'cable{k}',tomesh(f'cable{k}',v,fc,{},M['steel']));col.objects.link(o)
if name=='phone':
    # his phone: orange case, one lens, and the light of a conversation that is over
    wl,wr,hc=d['wL'],d['wR'],d['hc'];fw=np.array([0,1.,.25]);c=(wl+wr)/2+np.array([0,.085,.135]);eye=hc+d['Rh']@np.array([0,.30,.02]);n=eye-c;n/=np.linalg.norm(n);n=n*.6+np.array([0,-.62,.05]);n/=np.linalg.norm(n);up=np.array([0,0,1.])-n[2]*n;up/=np.linalg.norm(up);x=np.cross(up,n);R=np.stack([x,up,n],1)
    from sdf import *
    def slab(hx,hy,hz,r,z0,mat,h=.0055,cut=None):
        lo=np.array([-hx-.02,-hy-.02,-hz-.02]);p,_=grid(lo,-lo,h);w_=np.maximum(np.abs(p[...,:2])-[hx-r,hy-r],0);f=np.linalg.norm(w_,axis=-1)+np.minimum(np.maximum(np.abs(p[...,0])-(hx-r),np.abs(p[...,1])-(hy-r)),0)-r;b=.008;dz=np.abs(p[...,2])-hz;f=np.minimum(np.maximum(f+b,dz+b),0)+np.sqrt(np.maximum(f+b,0)**2+np.maximum(dz+b,0)**2)-b;v,fa=mc(f.astype(np.float32),lo,h);v=(np.asarray(v)+[0,0,z0])@R.T+c;o=bpy.data.objects.new('ck_ph',tomesh('ph',v.astype(np.float32),fa,{},mat));o.parent=e;col.objects.link(o)
    def m_(n_,cc,ro,me=0,**k):t=NT(n_);return t.done(t.bsdf(cc,ro,me,.5,**k))
    slab(.165,.335,.026,.045,0,m_('case',(.80,.70,.56),.42));slab(.152,.322,.006,.036,.024,m_('glass',(.01,.012,.016),.05));slab(.052,.052,.012,.026,-.028,m_('isl',(.05,.05,.055),.3)) if 0 else None
    for px,py in((-.085,.235),(-.085,.135)):
        o_=c+R@np.array([px,py,-.030]);v,f=ck.cylm(np.stack([x,up,n],1),o_,.036,.012,30);o=bpy.data.objects.new('ck_lens',tomesh('lens',np.asarray(v,np.float32),f,{},M['anod']));o.parent=e;col.objects.link(o)
        v,f=ck.cylm(np.stack([x,up,n],1),o_-n*.008,.024,.010,24);o=bpy.data.objects.new('ck_lens',tomesh('lens2',np.asarray(v,np.float32),f,{},M['eye']));o.parent=e;col.objects.link(o)
    # a strip of orange tape around the case, his handwriting on nothing
    slab(.168,.040,.0275,.012,0,m_('tape',(.80,.13,.012),.55)) if 0 else None
    L_=bpy.data.lights.new('scr','AREA');L_.shape='RECTANGLE';L_.size=.028;L_.size_y=.060;L_.energy=.010;L_.color=(.72,.86,1.);lo_=bpy.data.objects.new('scr',L_);T_=turn.to_3x3();lo_.location=T_@Vector((c+n*.036)*.1);lo_.rotation_euler=(T_@Vector(-(-n))).to_track_quat('Z','Y').to_euler();lo_.rotation_euler=(T_@Vector(-n)).to_track_quat('Z','Y').to_euler();col.objects.link(lo_);lo_.visible_camera=False
    # the parapet: limestone coping in long pieces, a drip groove under the nose, brick below
    an=np.linspace(0,np.pi/2,9);nose=[(-.40,0)]+[(.026+.010*np.sin(q_),-.010+.010*np.cos(q_)) for q_ in an]+[(.036,-.050)]+[(.029+.007*np.cos(q_),-.050-.007*np.sin(q_)) for q_ in an[1:]]+[(.004,-.057),(-.40,-.057)]
    rg=np.random.default_rng(3);xs=[-7.,-5.6,-4.2,-2.8,-1.42,-.30,1.12,2.5,3.9,5.3,6.7]
    for i_,(xa,xb) in enumerate(zip(xs[:-1],xs[1:])):
        X=np.linspace(xa+.003,xb-.003,14);v=[];dz=rg.normal(0,.0012);dy=rg.normal(0,.0012)
        for x_ in X:
            k_=.003 if x_ in(X[0],X[-1]) else 0
            for o_,z_ in nose:v.append((x_,-(o_-k_*(o_>0))+dy,z_-(k_ if z_>-.012 else 0)+dz))
        m=len(nose);f=[(i2*m+j2,(i2+1)*m+j2,(i2+1)*m+j2+1,i2*m+j2+1) for i2 in range(13) for j2 in range(m-1)]+[tuple(range(m)),tuple(13*m+j2 for j2 in range(m))[::-1]];addme('coping',v,f,ST1)
    mo=NT('mortar');mm=mo.done(mo.bsdf((.20,.175,.14),.95));addme('mort',[(-8,-.020,-.008),(8,-.020,-.008),(8,.38,-.008),(-8,.38,-.008),(-8,-.020,-.056),(8,-.020,-.056)],[(0,1,2,3),(4,5,1,0)],mm,False)
    bk=NT('brick');tc=bk.n('TexCoord').outputs['Object'];mp=bk.n('Mapping');bk.l(tc,mp.inputs[0]);mp.inputs['Rotation'].default_value=(math.pi/2,0,0);b_=bk.n('TexBrick');bk.l(mp.outputs[0],b_.inputs[0]);b_.inputs['Color1'].default_value=(.33,.27,.20,1);b_.inputs['Color2'].default_value=(.25,.19,.14,1);b_.inputs['Mortar'].default_value=(.34,.31,.27,1);b_.inputs['Scale'].default_value=1;b_.inputs['Brick Width'].default_value=.21;b_.inputs['Row Height'].default_value=.067;b_.inputs['Mortar Size'].default_value=.005
    nn=bk.noise(60,4,tc,.7);x_=bk.bsdf(bk.mixc(.5,b_.outputs[0],bk.ramp(nn,[(.3,(.6,.6,.6)),(.7,(1.2,1.2,1.2))]),'MULTIPLY'),.9);bk.l(bk.bump(bk.math('SUBTRACT',nn,b_.outputs[1]),.6,.004),x_.inputs['Normal']);addme('wall',[(-8,.004,-.056),(8,.004,-.056),(8,.004,-2),(-8,.004,-2)],[(3,2,1,0)],bk.done(x_),False)
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);co.rotation_mode='QUATERNION';col.objects.link(co);sc.camera=co;cam.clip_start=.01;cam.clip_end=100;r_,u_,b_=basis(q);co.location=q['c'];co.rotation_quaternion=Matrix(np.stack([r_,u_,b_],1).tolist()).to_quaternion();cam.lens=q['lens'];W,H=q['size'];sc.render.resolution_x,sc.render.resolution_y=W,H;sc.render.resolution_percentage=int(round(scale*100));cam.sensor_fit='HORIZONTAL';cam.sensor_width=36 if fmt=='d' else 20.25
sc.render.engine='CYCLES';c_=sc.cycles;c_.samples=spp;c_.adaptive_threshold=.015;c_.use_denoising=True;c_.denoiser='OPENIMAGEDENOISE';c_.denoising_input_passes='RGB_ALBEDO_NORMAL';c_.max_bounces=6;c_.diffuse_bounces=3;c_.glossy_bounces=3;c_.transparent_max_bounces=12;c_.sample_clamp_indirect=3;c_.caustics_reflective=c_.caustics_refractive=False;sc.render.film_transparent=True;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='16';sc.render.image_settings.color_mode='RGBA'
t0=time.time();sc.render.filepath=f'{out}/{what}';bpy.ops.render.render(write_still=True);print('STILL',what,round(time.time()-t0,1),flush=True)
