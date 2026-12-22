# city panoramas along the flight, used to light Cheeks
import bpy,sys,math,os,time;sys.path.insert(0,'/root/w/lib');from path import *
bpy.ops.wm.open_mainfile(filepath='/root/w/scene/dressed.blend');sc=bpy.context.scene;bpy.data.objects['sun'].data.energy=8.2;[n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'][0].inputs[1].default_value=.118;cam=sc.camera;cam.data.type='PANO';cam.data.panorama_type='EQUIRECTANGULAR';cam.rotation_mode='XYZ';cam.rotation_euler=(math.pi/2,0,-math.pi/2);sc.render.resolution_x,sc.render.resolution_y=640,320;sc.render.film_transparent=False;c=sc.cycles;c.samples=24;c.use_denoising=True;sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='16';os.makedirs('/root/w/scene/env',exist_ok=True)
for f in range(0,121,4):
    p=f'/root/w/scene/env/{f:03d}.exr'
    if os.path.exists(p):continue
    t=time.time();h=hero(f);cam.location=(h[0],h[1]+(.4 if f<20 else 0),h[2]+.12);sc.render.filepath=p[:-4];bpy.ops.render.render(write_still=True);print('ENV',f,round(time.time()-t,1),flush=True)
