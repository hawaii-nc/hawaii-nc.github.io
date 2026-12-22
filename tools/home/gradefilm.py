"""grade.py d|p exrdir outdir [ext] [q]"""
import sys, os, json, glob, comp, path, numpy as np; k, src, dst = sys.argv[1:4]; ext, q = (sys.argv[4:5] or ["jpg"])[0], int((sys.argv[5:6] or [90])[0]); os.makedirs(dst, exist_ok=True)
F = np.array(json.load(open(comp.O + "/falls.json"))).ravel(); only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
for f in sorted(glob.glob(src + "/*.exr")):
    if ".tmp" in os.path.basename(f): continue
    i = int(os.path.basename(f)[:3])
    if only and i not in only: continue
    o = f"{dst}/{i:03d}.{ext}"
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f) and not only: continue
    s = json.load(open(f[:-4] + ".json")); rgb, z = comp.read(f); g = path.look(s["u"]); comp.save(comp.grade(rgb, z, s, door=__import__("math").radians(s["door"]), fallp=F, seed=i, **g), o, q)
