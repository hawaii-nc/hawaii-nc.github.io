"""blender -b scene.blend -P render.py -- <out dir> <format d|p> <frames e.g. 0-80 or 0,40,80> <width> <samples> [total frames]"""
import bpy,sys,os,math,time,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import shot
try:import reef
except Exception as e:print("no reef",e);reef=None
from mathutils import Matrix,Euler
A=sys.argv[sys.argv.index("--")+1:];out,fmt,fr,w,spp=A[0],A[1],A[2],int(A[3]),int(A[4]);N=int(A[5]) if len(A)>5 else 81
frames=[i for p in fr.split(",") for i in(range(int(p.split("-")[0]),int(p.split("-")[1])+1) if "-" in p else [int(p)])]
S=bpy.context.scene;C=S.cycles;S.render.engine="CYCLES";C.device="CPU";S.render.threads_mode="FIXED";S.render.threads=4
S.render.resolution_x=w;S.render.resolution_y=round(w*9/16) if fmt=="d" else round(w*16/9);S.render.resolution_percentage=100
C.samples=spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.045;C.adaptive_min_samples=max(6,spp//2);C.use_denoising=True;C.denoiser="OPENIMAGEDENOISE";C.denoising_input_passes="RGB_ALBEDO_NORMAL";C.denoising_prefilter="ACCURATE"
C.max_bounces=4;C.diffuse_bounces=1;C.glossy_bounces=3;C.transmission_bounces=2;C.transparent_max_bounces=24;C.volume_bounces=0
C.sample_clamp_indirect=2.0;C.sample_clamp_direct=40;C.caustics_reflective=False;C.caustics_refractive=False;C.blur_glossy=.4;C.use_light_tree=True;C.filter_width=1.3
S.render.use_persistent_data=True;S.view_settings.view_transform="Raw";S.render.use_motion_blur=False
vl=S.view_layers[0];vl.use_pass_z=True;vl.use_pass_mist=True;vl.cycles.denoising_store_passes=True;S.world.mist_settings.start=0;S.world.mist_settings.depth=8000;S.world.mist_settings.falloff="LINEAR"
S.render.image_settings.file_format="OPEN_EXR_MULTILAYER";S.render.image_settings.color_depth="16";S.render.image_settings.exr_codec="ZIP";S.render.use_compositing=False;S.use_nodes=False
cam=S.camera
def place(k):
    x,y,z,yaw,pit,roll,fov=shot.at(k)
    if fmt=="p":
        q=shot.tall(k,(x,y,z,yaw,pit,roll,fov)) if hasattr(shot,"tall") else (x,y,z,yaw,pit,roll,fov);x,y,z,yaw,pit,roll,fov=q
    cam.data.sensor_fit="HORIZONTAL";cam.data.angle=math.radians(fov);cam.data.clip_end=60000;cam.data.clip_start=.05
    cam.matrix_world=Matrix.Translation((x,y,z))@Euler((math.radians(90+pit),math.radians(roll),math.radians(-yaw)),"XYZ").to_matrix().to_4x4()
os.makedirs(out,exist_ok=True)
for i in frames:
    p=f"{out}/{i:03d}.exr"
    if os.path.exists(p):continue
    k=i/(N-1);place(k);S["k"]=k
    if reef and bpy.data.objects.get("traffic"):reef.place(k);bpy.context.view_layer.update()
    t=time.time();S.render.filepath=p+".part";S.render.use_file_extension=False;bpy.ops.render.render(write_still=True);os.replace(p+".part",p);print(f"frame {i} {time.time()-t:.1f}s",flush=True)
    json.dump(dict(k=k,lights=reef.extra(k) if reef else [],m=[list(r) for r in cam.matrix_world],fov=cam.data.angle,h=S.render.resolution_y,w=S.render.resolution_x),open(p[:-4]+".json","w"))
