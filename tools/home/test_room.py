import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import time; T = time.time(); bpy = __import__("bpy"); bpy.ops.wm.read_factory_settings(use_empty=True)
from house import *; from mathutils import Vector
d = build_house(); flames(0); print("blocks built", time.time() - T, "verts", sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"))
bpy.ops.wm.save_as_mainfile(filepath=os.environ["HOME_OUT"] + "/room.blend", compress=False)
