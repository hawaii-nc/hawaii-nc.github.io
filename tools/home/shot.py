"""HDR stills: blender -b film.blend -P shot.py -- '[{"n":..,"P":..,"T":..,"fov":..,"mode":"out|in|night","door":deg,"fs":..,"fd":..}]' W H spp   -> n.exr + n.json"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import rig, time; a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene
for s in json.loads(a[0]):
    t = time.time(); rig.setup(sc, int(a[1]), int(a[2]), int(a[3])); rig.stage(sc, s); rig.exr(sc, os.environ["HOME_OUT"] + "/" + s["n"]); json.dump(s, open(os.environ["HOME_OUT"] + f"/{s['n']}.json", "w")); print("built", s["n"], round(time.time() - t, 1), flush=True)
