"""grade: HDR frame + depth -> mist, shafts, lamp glow, bloom, exposure, film curve, grain. comp(name, out, **look)"""
import numpy as np, cv2, ctypes, os, sys, json, math, OpenEXR, PyOpenColorIO as ocio
import land as L
S, O = os.environ["S"], os.environ["HOME_OUT"]
class P(ctypes.Structure): _fields_ = [("cam", ctypes.c_float * 3), ("r", ctypes.c_float * 3), ("u", ctypes.c_float * 3), ("f", ctypes.c_float * 3), ("tx", ctypes.c_float), ("ty", ctypes.c_float), ("sun", ctypes.c_float * 3), ("door", ctypes.c_float), ("night", ctypes.c_float), ("haze", ctypes.c_float), ("mist", ctypes.c_float), ("cloud", ctypes.c_float), ("dust", ctypes.c_float), ("falls", ctypes.c_float), ("t", ctypes.c_float), ("suncol", ctypes.c_float * 3), ("amb", ctypes.c_float * 3), ("lampk", ctypes.c_float), ("inside", ctypes.c_int), ("fallp", ctypes.c_float * 24), ("nf", ctypes.c_int), ("gx0", ctypes.c_float), ("gy0", ctypes.c_float), ("gc", ctypes.c_float), ("gw", ctypes.c_int), ("gh", ctypes.c_int)]
lib = ctypes.CDLL(S + "/vol.so"); fp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
GX = (-420, 560, -90, 2300, 2.5)
def maps():
    f = O + "/shade.npz"
    if not os.path.exists(f):
        canopy = lambda x, y, g: g + 6.5 * (L.fbm(x / 36., y / 36., 3, 61) > .5) * (g < 24) * (g > L.SEA + 1.2) * (L.dist(L.STREAM, x, y) > 7) * (L.dist(L.PATH, x, y) > 5) * ~L.loi(x, y)[0] * (y > 40)
        G, Sh = L.shade_map(*GX, extra=canopy); np.savez(f, G=G, S=Sh.astype("f4"))
    d = np.load(f); return np.ascontiguousarray(d["G"]), np.ascontiguousarray(d["S"])
_m = None
def basis(cam, tgt):
    f = np.array(tgt, float) - cam; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); return r, np.cross(r, f), f
def read(f):
    with OpenEXR.File(f, separate_channels=True) as F:
        c = F.parts[0].channels if len(F.parts) == 1 else {k: v for p in F.parts for k, v in p.channels.items()}; g = lambda s: next(np.asarray(v.pixels, "f4") for k, v in c.items() if k.endswith(s)); return np.stack([g("Combined." + x) for x in "RGB"], -1), g("Depth.Z")
_cfg = ocio.Config.CreateFromFile(next(os.path.join(r, "config.ocio") for r, _, fs in os.walk(S + "/bl") if "config.ocio" in fs and "colormanagement" in r))
def agx(a, look="AgX - Medium High Contrast"):
    t = ocio.DisplayViewTransform(src="Linear Rec.709", display="sRGB", view="AgX", looksBypass=False); g = ocio.GroupTransform([ocio.LookTransform("Linear Rec.709", "Linear Rec.709", look)] if look else []); v = ocio.LegacyViewingPipeline(); v.setDisplayViewTransform(t); v.setLooksOverrideEnabled(True); v.setLooksOverride(look or "")
    p = v.getProcessor(_cfg).getDefaultCPUProcessor(); a = np.ascontiguousarray(a.astype("f4")).copy(); p.applyRGB(a); return a
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REPLICATE)
def wide(a, s):          # a very wide blur, done small
    k = max(1, int(s / 6)); h, w = a.shape[:2]; b = blur(cv2.resize(a, (max(8, w // k), max(8, h // k)), interpolation=cv2.INTER_AREA), s / k); return cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC)
def grade(rgb, z, cam, ev=0., door=0., inside=0, haze=1., mist=1., cloud=1., dust=0., falls=1., t=0., suncol=(1., .66, .38), sunk=42., amb=(.36, .47, .62), ambk=9., lampk=0., bloom=.10, glare=.05, sat=1., warm=(1., 1., 1.), lift=0., vig=.28, grain=.012, look="AgX - Medium High Contrast", fallp=(), seed=0, skyk=.55, skysat=1.35, disc=1., sharpen=.25, split=1.):
    global _m
    if _m is None: _m = maps()
    H, W = z.shape; h, w = H // 2, W // 2; r, u, f = basis(np.array(cam["P"], float), cam["T"]); tx = math.tan(math.radians(cam["fov"]) / 2); ty = tx * H / W; p = P(); K = lambda a: (ctypes.c_float * len(a))(*[float(v) for v in a])
    p.cam, p.r, p.u, p.f, p.tx, p.ty, p.sun = K(cam["P"]), K(r), K(u), K(f), tx, ty, K(L.SUN); p.door, p.haze, p.mist, p.cloud, p.dust, p.falls, p.t, p.lampk, p.inside = door, haze, mist, cloud, dust, falls, t, lampk, inside; p.suncol, p.amb = K(np.array(suncol) * sunk), K(np.array(amb) * ambk)
    q = np.zeros(24); fl = np.array(fallp, float).reshape(-1, 4)[:6]; q[:fl.size] = fl.ravel(); p.fallp, p.nf = K(q), len(fl); p.gx0, p.gy0, p.gc, p.gw, p.gh = GX[0], GX[2], GX[4], _m[0].shape[1], _m[0].shape[0]
    zz = np.where(z > 1e8, 1e9, z).astype("f4"); d = np.ascontiguousarray(cv2.resize(zz, (w, h), interpolation=cv2.INTER_NEAREST)); out = np.zeros((h, w, 4), "f4"); lib.march(ctypes.byref(p), fp(d), w, h, fp(_m[0]), fp(_m[1]), fp(out))
    # depth-aware upsample: four neighbours weighted by how close their depth is
    ld, lz = np.log(np.minimum(d, 6e3) + .3), np.log(np.minimum(zz, 6e3) + .3); yy, xx = np.mgrid[0:H, 0:W].astype("f4"); gx, gy = (xx + .5) / 2 - .5, (yy + .5) / 2 - .5; acc, ws = 0, 0
    for dy in (-1, 0, 1, 2):
        for dx in (-1, 0, 1, 2):
            i, j = np.clip(np.floor(gx).astype(int) + dx, 0, w - 1), np.clip(np.floor(gy).astype(int) + dy, 0, h - 1); ww = np.exp(-((i - gx) ** 2 + (j - gy) ** 2) * .55) * np.exp(-((ld[j, i] - lz) / .06) ** 2) + 1e-6; acc = acc + out[j, i] * ww[..., None]; ws = ws + ww
    rgb = np.nan_to_num(rgb).copy(); bg = z > 1e8
    if bg.any():      # the sky through a graduated filter, and the sun itself
        dd = f + r * ((xx + .5) / W * 2 - 1)[..., None] * tx + u * (1 - (yy + .5) / H * 2)[..., None] * ty; dd = dd / np.linalg.norm(dd, axis=-1, keepdims=True); an = np.degrees(np.arccos(np.clip(dd @ L.SUN, -1, 1))); k = rgb * skyk; ly = k.mean(-1, keepdims=True); k = np.maximum(ly + (k - ly) * skysat, 0)
        k = k + disc * (np.exp(-(an / .40) ** 4)[..., None] * 3600 * np.array([1., .78, .46]) + np.exp(-an / .9)[..., None] * 130 * np.array([1., .70, .36]) + np.exp(-an / 2.6)[..., None] * 16 * np.array([1., .62, .30]) + np.exp(-an / 9.)[..., None] * 4.5 * np.array([1., .58, .28])); rgb = np.where(bg[..., None], k, rgb)
    v = blur(acc / ws[..., None], .75); a = rgb * v[..., 3:] + v[..., :3]
    a = np.minimum(a, 4000.); e = 2. ** ev; a = a * e; s = W / 1920. if W > H else H / 1080. * .75
    b = np.minimum(a, 60.); g1, g2, g3, g4 = blur(b, 3 * s), wide(b, 16 * s), wide(b, 60 * s), wide(b, 220 * s); a = a * (1 - bloom - glare) + bloom * (.34 * g1 + .36 * g2 + .30 * g3) + glare * g4
    if sharpen: a = np.maximum(a + sharpen * (a - blur(a, 1.1 * s)) * np.clip(1.5 - a.max(-1, keepdims=True), 0, 1), 0)
    a = a * np.array(warm); y = (a @ np.array([.2126, .7152, .0722]))[..., None]; a = np.maximum(y + (a - y) * sat, 0)
    c = agx(a, look); l = (c @ np.array([.2126, .7152, .0722], "f4"))[..., None]
    c = c + split * ((1 - l) ** 3 * np.array([-.012, .000, .020]) + l ** 2 * (1 - l) * 4 * np.array([.018, .004, -.022])) * .8 + lift          # cool shadows, warm lights
    nx, ny = (xx / W * 2 - 1), (yy / H * 2 - 1); c = c * (1 - vig * np.clip((nx ** 2 * .9 + ny ** 2 * .75) - .25, 0, 2) ** 1.4 * .6)[..., None]
    n = np.random.default_rng(seed).normal(0, 1, (H, W)).astype("f4"); n = blur(n, .7) * 1.6; c = c + (n * grain * (.35 + 1.2 * np.sqrt(np.clip(l[..., 0], 0, 1)) * (1 - l[..., 0] * .75)))[..., None]; return (np.clip(c, 0, 1) * 255 + .5).astype("u1")
def save(a, f, q=92): cv2.imwrite(f, a[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, q] if f.endswith("jpg") else [cv2.IMWRITE_WEBP_QUALITY, q])
