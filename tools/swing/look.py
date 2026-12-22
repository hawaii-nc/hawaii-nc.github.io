# quick stills: look.py <blend> <w> <h> <spp> name:x,y,z:tx,ty,tz:lens ...
import bpy,sys,time;from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=a[0]);sc=bpy.context.scene;sc.render.resolution_x,sc.render.resolution_y=int(a[1]),int(a[2]);c=sc.cycles;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';sc.render.film_transparent=('T' in a[3]);a[3]=a[3].strip('T');c.samples=int(a[3]);sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.image_settings.file_format='PNG'
for s in a[4:]:
    n,p,t,l=s.split(':');p,t=[Vector(tuple(map(float,q.split(',')))) for q in(p,t)];o=sc.camera;o.location=p;o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();o.data.lens=float(l);t0=time.time();sc.render.filepath=f'/root/w/out/{n}.png';bpy.ops.render.render(write_still=True);print('LOOK',n,round(time.time()-t0,1),flush=True)
