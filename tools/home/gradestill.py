"""grade.py for the section pictures: gradestill.py <exr name> <out file> bench|camp|night [json overrides]"""
import sys, json, os, numpy as np, cv2, land as L, comp
n, out, kind = sys.argv[1:4]; kw = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}; rgb, z = comp.read(f"{comp.O}/{n}.exr"); cam = json.load(open(f"{comp.O}/{n}.json")); H, W = z.shape
def sun_at(az, el): L.SUN_AZ, L.SUN_EL = np.radians(az), np.radians(el); L.SUN = np.array([np.sin(L.SUN_AZ) * np.cos(L.SUN_EL), np.cos(L.SUN_AZ) * np.cos(L.SUN_EL), np.sin(L.SUN_EL)])
def local(box):
    comp.GX = box; G, Sh = L.shade_map(*box); comp._m = (np.ascontiguousarray(G.astype("f4")), np.ascontiguousarray(Sh.astype("f4")))
def night_eye():
    """moonlit leaves lose their colour the way they do to the eye, lamplit ones keep it; the far slope sinks into haze"""
    global rgb
    l = rgb @ np.array([.2126, .7152, .0722]); q = rgb[..., 0] / (rgb[..., 1] + 1e-6); k = 1 - np.clip((q - .55) / .5, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; rgb = rgb * (1 - k) + k * (l[..., None] * np.array([.42, .74, 1.25]) * .62)
    a = (1 - np.exp(-np.maximum(np.minimum(z, 900) - 15, 0) / 20))[..., None]; rgb = rgb * (1 - a) * (1 - .55 * a) + a * np.array([.0042, .0088, .0225])
def proj(p): q = np.asarray(p, float) - np.array(cam["P"], float); zc = q @ f; return (q @ r / zc / tx + 1) / 2 * W, (1 - q @ u / zc / tx * W / H) / 2 * H, zc
def smoke():
    """a thin plume from the chimney, leaning with the night air"""
    global rgb
    rn = np.random.default_rng(3); D = np.zeros((H, W), "f4"); Wm = np.zeros((H, W), "f4"); yy, xx = np.mgrid[0:H, 0:W].astype("f4"); n = 260
    for i in range(n):
        h = (i / n) ** .8 * 5.2; o = np.array([.75, .1, 0]) * (.16 * h + .075 * h * h) + np.array([np.sin(h * 1.7 + .6), 0, 0]) * .11 * h ** .8 + rn.normal(0, .035 + .075 * h, 3); x, y, zc = proj(np.array([-.75, 2.45, 4.88 + h]) + o); rad = (.07 + .062 * h) * rn.uniform(.6, 1.3) / zc / tx * W / 2; x0, x1, y0, y1 = [int(v) for v in (max(x - 3 * rad, 0), min(x + 3 * rad + 1, W), max(y - 3 * rad, 0), min(y + 3 * rad + 1, H))]
        if x1 <= x0 or y1 <= y0: continue
        s = slice(y0, y1), slice(x0, x1); b = np.exp(-((xx[s] - x) ** 2 + (yy[s] - y) ** 2) / rad ** 2) * (z[s] > zc - .3) * .20 * np.exp(-h / 2.3) * min(1, h / .12 + .3); D[s] += b; Wm[s] += b * np.exp(-h / .55)
    D = 1 - np.exp(-D); Wm = np.minimum(Wm, 1); rgb = rgb * (1 - .6 * D[..., None]) + D[..., None] * np.array([.024, .036, .064]) + (Wm * D)[..., None] * np.array([.075, .034, .012])
def flies():
    global rgb
    rn = np.random.default_rng(12); G = np.zeros((H, W), "f4"); s = np.hypot(W, H) / 2200
    for i in range(90):
        p = np.array([rn.uniform(-6, 11), rn.uniform(-6, 9.5), 0]); p[2] = rn.uniform(.35, 1.5) - .3; x, y, zc = proj(p)
        if zc < 2.5 or not (4 < x < W - 5 and 4 < y < H - 5) or z[int(y), int(x)] < zc or np.hypot(p[0] * .8, p[1] - 1) < 4.4: continue
        G[int(y), int(x)] += rn.uniform(.35, 1.) * 5 / zc
    e = lambda q: comp.blur(G, q * s) * (q * s) ** 2; rgb = rgb + (e(1.3) * 9)[..., None] * np.array([1., .95, .42]) + (e(7.) * .55)[..., None] * np.array([.80, .85, .20])
if kind == "bench": g = dict(ev=.15, inside=1, dust=.016, lampk=.55, haze=0, mist=0, cloud=0, sat=1.03, bloom=.12, glare=.03, vig=.34, grain=.008)
if kind == "camp":
    L.CAMP = True; sun_at(98., 44.); local((-230, 40, 60, 330, 1.5)); g = dict(ev=.5, haze=.4, mist=0., cloud=.12, falls=.55, suncol=(1., .91, .77), sunk=11., amb=(.62, .76, .95), ambk=.9, skyk=.75, skysat=1.25, disc=0, bloom=.09, glare=.03, look='AgX - High Contrast', sat=1.18, vig=.28, grain=.007, split=.7, fallp=np.array(json.load(open(comp.O + "/falls_camp.json")))[:1])
if kind == "night":
    L.RIDGE = 24.; sun_at(232., 38.); local((-120, 120, -140, 60, 1.)); g = dict(ev=1.3, haze=2., mist=.0, cloud=.0, suncol=(.42, .62, 1.), sunk=.02, amb=(.30, .45, 1.), ambk=.02, skyk=1., skysat=1., disc=0, bloom=.16, glare=.05, sat=1.05, vig=.36, grain=.008)
    r, u, f = comp.basis(np.array(cam["P"], float), cam["T"]); tx = np.tan(np.radians(cam["fov"]) / 2); yy, xx = np.mgrid[0:H, 0:W].astype("f4"); d = f + r * ((xx + .5) / W * 2 - 1)[..., None] * tx + u * (1 - (yy + .5) / H * 2)[..., None] * tx * H / W; d /= np.linalg.norm(d, axis=-1, keepdims=True); el = np.degrees(np.arcsin(d[..., 2])); s = np.hypot(W, H) / 2200
    rng = np.random.default_rng(8); st = np.zeros((H, W), "f4"); k = 2600; X, Y, B = rng.random(k) * (W - 3) + 1, rng.random(k) * (H - 3) + 1, rng.pareto(1.5, k).clip(0, 26) * .035 + .02; ax = d @ (np.array([.55, -.35, .76]) / 1.0); band = np.exp(-(ax / .16) ** 2)
    for x, y, b in zip(X.astype(int), Y.astype(int), B): st[y, x] += b * 9 * s * s * (.6 + 1.6 * band[y, x])
    st = comp.blur(st, .75 * s) + .10 * comp.blur(st, 3.2 * s); nz = cv2.resize(rng.random((9, 16)).astype("f4"), (W, H), interpolation=cv2.INTER_CUBIC) * .6 + cv2.resize(rng.random((36, 64)).astype("f4"), (W, H), interpolation=cv2.INTER_CUBIC) * .4
    sky = np.array([.010, .021, .056]) * (.55 + 1.5 * np.exp(-np.maximum(el, 0) / 16))[..., None] + st[..., None] * np.array([.95, .97, 1.]) + (band * np.clip(nz - .25, 0, 1) * .030)[..., None] * np.array([.75, .85, 1.1]); night_eye(); w = comp.blur((z > 1e8).astype("f4"), .7)[..., None]; rgb = rgb * (z < 1e8)[..., None] + sky * w; smoke(); flies()
g.update({k: v for k, v in kw.items() if k != "n"}); comp.save(comp.grade(rgb, z, cam, **g), out, 92 if out.endswith("jpg") else 84)
