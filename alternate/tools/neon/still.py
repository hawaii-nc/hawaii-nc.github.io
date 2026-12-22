"""blender -b scene.blend -P still.py -- <out.exr> <width> <height> <spp> <k> <x,y,z> <look x,y,z> <fov>   A single frame from anywhere, for checks and section images."""
import bpy,sys,os,math
HERE=os.path.dirname(os.path.abspath(__file__));A=sys.argv[sys.argv.index("--")+1:];FILE=os.path.abspath(A[0]);PLAIN=len(A)>8
out,w,h,spp,k=A[0],int(A[1]),int(A[2]),A[3],float(A[4]);p=[float(v) for v in A[5].split(",")];q=[float(v) for v in A[6].split(",")];fov=float(A[7])
sys.argv=["x","--",os.path.dirname(out) or ".","d","999",str(w),spp];exec(open(HERE+"/render.py").read().split("os.makedirs(out")[0])
import json
from mathutils import Vector
S.render.resolution_x=w;S.render.resolution_y=h;C.adaptive_threshold=.03;cam.data.sensor_fit="HORIZONTAL";cam.data.angle=math.radians(fov);cam.data.clip_start=.05;cam.data.clip_end=60000
cam.matrix_world=__import__("mathutils").Matrix.Translation(p)@(Vector(q)-Vector(p)).to_track_quat("-Z","Y").to_matrix().to_4x4()
if reef and bpy.data.objects.get("traffic"):reef.place(k)
bpy.context.view_layer.update();S.render.filepath=FILE;S.render.use_file_extension=False;bpy.ops.render.render(write_still=True);print("frame still")
json.dump(dict(k=k,lights=reef.extra(k) if reef and not PLAIN else [],m=[list(r) for r in cam.matrix_world],fov=cam.data.angle,h=h,w=w),open(FILE[:-4]+".json","w"))
