"""Ship look test:  blender -b -P look.py -- out.png carrier|scout|both  camx camy camz  tx ty tz  lens  sunx suny sunz  W H spp [env.exr]"""
import sys,os,bpy,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
a=sys.argv[sys.argv.index("--")+1:];import ship,time;from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;t0=time.time();ship.materials(os.environ["ORBIT_WORK"]+"/decals")
if a[1]!="scout":ship.carrier()
if a[1]!="carrier":
    o=ship.scout()
    if a[1]=="both":o.rotation_euler=(0,0,math.pi);o.location=(36.5+4.65+float(os.environ.get("GAP","4")),0,0)
f=[float(x) for x in a[2:12]];c=bpy.data.objects.new("c",bpy.data.cameras.new("c"));S.collection.objects.link(c);c.location=f[:3];c.rotation_euler=(Vector(f[3:6])-Vector(f[:3])).to_track_quat("-Z","Y").to_euler();c.data.lens=f[6];S.camera=c;c.data.clip_end=1e5
l=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN"));l.data.energy=4;l.data.angle=.027;l.data.color=(1,.82,.60);l.rotation_euler=Vector(f[7:10]).to_track_quat("Z","Y").to_euler();S.collection.objects.link(l)
W=bpy.data.worlds.new("w");S.world=W;W.use_nodes=True;W.node_tree.nodes["Background"].inputs[0].default_value=(.030,.032,.036,1)
S.render.engine="CYCLES";S.cycles.samples=int(a[14]);S.cycles.use_denoising=True;S.cycles.denoiser="OPENIMAGEDENOISE";S.cycles.max_bounces=5;S.render.resolution_x,S.render.resolution_y=int(a[12]),int(a[13]);S.view_settings.view_transform="AgX";S.view_settings.look="AgX - Medium High Contrast";S.render.filepath=a[0];S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.03
print("built",time.time()-t0,sum(len(o.data.polygons) for o in S.objects if o.type=="MESH"));bpy.ops.render.render(write_still=True);print("done",time.time()-t0)
