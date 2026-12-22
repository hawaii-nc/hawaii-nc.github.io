import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import time; T = time.time(); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from house import *; import world
build_house(); world.KEEP += [(0, 16, 7), (3, 24, 8), (-1, 22, 9), (11, 20, 8), (16, 27, 8), (62, 168, 15), (55, 148, 12), (47, 130, 9)] + [(-.5 + .092 * (y - 8.2), y, 4.5 + .018 * y) for y in range(26, 420, 6)]; world.build_world(); bpy.ops.wm.save_as_mainfile(filepath=os.environ["HOME_OUT"] + "/film.blend", compress=False); print("built all", round(time.time() - T, 1), "verts", sum(len(m.vertices) for m in bpy.data.meshes) // 1000, "k")
