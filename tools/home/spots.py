"""projects the fire and the lamps into every 4th frame, for the live flicker drawn over the film; writes them into assets/js/w-home.js"""
import numpy as np, path, json, re, os
PT = dict(fire=(-.75, 2.08, .42, .95), bench=(2.05, .555, 1.05, .9), mantel=(-1.42, 1.80, 1.42, .8)); out = {}
for k, tall, (W, H) in (("d", False, (1920, 1080)), ("p", True, (900, 1600))):
    out[k] = {}
    for n, (x, y, z, r) in PT.items():
        L_ = []
        for i in range(0, 45, 4):
            s = path.at(i / 80, tall); P = np.array(s["P"]); f = np.array(s["T"]) - P; f /= np.linalg.norm(f); rt = np.cross(f, (0, 0, 1)); rt /= np.linalg.norm(rt); u = np.cross(rt, f); d = np.array([x, y, z]) - P; q = d @ f; t = np.tan(np.radians(s["fov"]) / 2)
            if q < .3: break
            L_.append([round(float(.5 + d @ rt / q / t / 2), 3), round(float(.5 - d @ u / q / (t * H / W) / 2), 3), round(float(r / q / (t * H / W) / 2), 3)])
        out[k][n] = L_
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/js/w-home.js"); s = open(f).read(); s = re.sub(r"const SPOT=.*?;\n(/\*SPOTS\*/\n)?", "const SPOT=" + json.dumps(out, separators=(",", ":")) + ";\n", s, count=1, flags=re.S); open(f, "w").write(s); print(out["d"]["fire"][:2], out["p"]["fire"][:2])
