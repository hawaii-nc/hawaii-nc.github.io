"""key frames: blender -b film.blend -P film.py -- d|p W H spp outdir frames,comma or a:b:c   (skips finished ones; 54.5 is a frame between 54 and 55)"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import rig, path, house, time; a = sys.argv[sys.argv.index("--") + 1:]; N = 81; sc = bpy.context.scene; W, H, spp = map(int, a[1:4]); out = a[4]; os.makedirs(out, exist_ok=True); F = [float(v) if "." in v else int(v) for v in a[5].split(",")]; rig.setup(sc, W, H, spp)
for i in F:
    f = f"{out}/{i:03d}" if isinstance(i, int) else f"{out}/{i:07.3f}"
    if os.path.exists(f + ".exr"): continue
    t = time.time(); s = path.at(i / (N - 1), a[0] == "p"); o = bpy.data.objects.get("flames")
    if s["P"][1] < 1.9 or not o:
        if o: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
        house.flames(int(i * 10) if isinstance(i, float) else i); g = np.random.default_rng(int(i)); [setattr(bpy.data.objects[n].data, "energy", e * g.uniform(.93, 1.07)) for n, e in (("fire0", 170), ("fire1", 130), ("fire2", 50)) if n in bpy.data.objects]
    rig.stage(sc, s); rig.exr(sc, f); json.dump(s, open(f + ".json", "w")); print("key frame", a[0], i, s["mode"], round(time.time() - t, 1), flush=True)
