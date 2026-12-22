"""several quick stills in one go: -- shots.json W H spp"""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from kit import *; import rig; from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; rig.setup(sc, int(a[1]), int(a[2]), int(a[3])); rig.room_lights(); rig.dawn(); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
for n, P, T, fov, fs in json.loads(a[0]):
    rig.camera(sc, P, T, fov, fs, (Vector(T) - Vector(P)).length); sc.render.filepath = os.environ["HOME_OUT"] + f"/{n}.jpg"; bpy.ops.render.render(write_still=True)
