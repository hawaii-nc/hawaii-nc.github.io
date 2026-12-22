# city plate: plate.py fmt outdir scale spp frames(a-b:step or a,b) [png]
import bpy,sys,os,time,json,math;sys.path.insert(0,'/root/w/lib');import numpy as np;from path import *;from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];fmt,out,scale,spp=a[0],a[1],float(a[2]),int(a[3]);png=len(a)>5
fr=sum([list(range(*(lambda x,s:(int(x[0]),int(x[1])+1,s))(p.split(':')[0].split('-'),int((p.split(':')+[1])[1])))) if '-' in p else [int(p)] for p in a[4].split(',')],[])
fr=[f for f in fr if not os.path.exists(f'{out}/{f:03d}.exr') or png]
if not fr:sys.exit()
bpy.ops.wm.open_mainfile(filepath='/root/w/scene/dressed.blend');sc=bpy.context.scene;bpy.data.objects['sun'].data.energy=8.2;[n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'][0].inputs[1].default_value=.118;os.makedirs(out,exist_ok=True);cam=sc.camera;cam.rotation_mode='QUATERNION';W,H=(1920,1080) if fmt=='d' else (900,1600);sc.render.resolution_x,sc.render.resolution_y=W,H;sc.render.resolution_percentage=int(round(scale*100));cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36 if fmt=='d' else 20.25
cars=[(bpy.data.objects[n],x,y,s) for n,x,y,s in json.load(open('/root/w/scene/cars.json'))]
S=2 # sub-steps per frame so blur follows the curve; scene frame = film frame * S
def key(f):
    q=pose(f,fmt);r,u,b=basis(q);m=np.stack([r,u,b],1);cam.location=q['c'];cam.rotation_quaternion=Matrix(m.tolist()).to_quaternion();cam.data.lens=q['lens'];F=f*S
    for o,p in((cam,'location'),(cam,'rotation_quaternion'),(cam.data,'lens')):o.keyframe_insert(p,frame=F)
    t=tau(f)
    for o,x,y,s in cars:o.location.y=y+s*t;o.keyframe_insert('location',index=1,frame=F)
def lin(o):
    ad=o.animation_data
    if ad and ad.action:
        for l in ad.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
c=sc.cycles;c.samples=spp;c.adaptive_threshold=.03;c.adaptive_min_samples=8;c.use_denoising=not png;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='FAST';sc.render.use_motion_blur=True;sc.render.motion_blur_position='CENTER';vl=sc.view_layers[0];vl.use_pass_mist=True;sc.world.mist_settings.start=0;sc.world.mist_settings.depth=8000;sc.world.mist_settings.falloff='LINEAR'
if png:c.use_denoising=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.5;sc.render.film_transparent=False;sc.render.image_settings.file_format='JPEG'
else:
    sc.render.image_settings.media_type='MULTI_LAYER_IMAGE';sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER';sc.render.image_settings.color_depth='16';sc.render.image_settings.exr_codec='ZIP'
for f in fr:
    t0=time.time();q=pose(f,fmt)
    for d in(-.5,0,.5):key(f+d)
    cam.data.dof.use_dof=False;sc.render.motion_blur_shutter=q['sh']*S;sc.frame_set(f*S);tmp=f'{out}/tmp_{f:03d}';sc.render.filepath=tmp;bpy.ops.render.render(write_still=True)
    e='.jpg' if png else '.exr';os.replace(tmp+e,f'{out}/{f:03d}{e}');print('PLATE',fmt,f,round(time.time()-t0,1),flush=True)
