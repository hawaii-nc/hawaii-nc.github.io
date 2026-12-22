"""graded film frames -> WebP in assets/img/home/film, at a quality that keeps each set inside its budget. publish.py d|p <exrdir>
Also writes switch.webp and tile.webp from the opening frame. Skips frames that are up to date."""
import sys, os, json, glob, cv2, numpy as np, comp, path
k, src = sys.argv[1:3]; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/img/home/"); F = np.array(json.load(open(comp.O + "/falls.json"))).ravel(); Q = dict(d=88, p=85)[k]; os.makedirs(f"{D}film/{k}", exist_ok=True)
def one(f):
    i = fs.index(f); o = f"{D}film/{k}/{i:03d}.webp"
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f) and "all" not in sys.argv: return
    s = json.load(open(f[:-4] + ".json")); rgb, z = comp.read(f); a = comp.grade(rgb, z, s, door=np.radians(s["door"]), fallp=F, seed=i, **path.look(s["u"])); q = Q
    while True:
        b = cv2.imencode(".webp", a[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, q])[1]
        if len(b) < dict(d=250e3, p=172e3)[k] or q < 50: break
        q -= 3
    open(o, "wb").write(b.tobytes())
    if k == "d" and i == 0:
        cv2.imwrite(D + "switch.webp", cv2.resize(a, (1600, 900), interpolation=cv2.INTER_AREA)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 80]); t = cv2.resize(a, (640, 360), interpolation=cv2.INTER_AREA)[150:300, 180:480]; cv2.imwrite(D + "tile.webp", t[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 74])
fs = sorted((f for f in glob.glob(src + "/*.exr") if ".tmp" not in f), key=lambda f: float(os.path.basename(f)[:-4]))      # 054.500.exr goes between 054 and 055, and the files are numbered in that order
for f in fs: one(f)
g = glob.glob(f"{D}film/{k}/*.webp"); print(k, len(g), "frames", round(sum(map(os.path.getsize, g)) / 1e6, 1), "MB")
