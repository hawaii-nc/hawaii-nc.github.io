"""quick stills: blender -b room.blend -P look.py -- out.png W H spp x y z tx ty tz fov [fstop focus] [door]"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from kit import *; from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out, W, Hh, spp = a[0], int(a[1]), int(a[2]), int(a[3]); P, T, fov = Vector(map(float, a[4:7])), Vector(map(float, a[7:10])), float(a[10]); fs, fd = (float(a[11]), float(a[12])) if len(a) > 12 else (0, 0); dr = float(a[13]) if len(a) > 13 else 0
sc = bpy.context.scene; import rig; rig.setup(sc, W, Hh, spp); rig.room_lights(); rig.dawn(); bpy.data.objects["door"].rotation_euler.z = radians(dr); rig.camera(sc, P, T, fov, fs, fd)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = float(os.environ.get("EV", 0)); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
