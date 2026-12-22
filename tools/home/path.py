"""the camera move, one function of u = 0..1 for each format"""
import numpy as np
def pchip(x, y, q):
    """monotone cubic, numpy only (Blender has no scipy)"""
    x, y = np.asarray(x, float), np.asarray(y, float); y = y.reshape(len(x), -1); h = np.diff(x)[:, None]; d = np.diff(y, axis=0) / h; m = np.zeros_like(y); a, b = d[:-1], d[1:]; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    with np.errstate(all="ignore"): m[1:-1] = np.where(a * b > 0, (w1 + w2) / (w1 / a + w2 / b), 0)
    m[0], m[-1] = d[0], d[-1]; q = np.clip(np.atleast_1d(q), x[0], x[-1]); i = np.clip(np.searchsorted(x, q, "right") - 1, 0, len(x) - 2); H = h[i]; t = ((q - x[i]) / h[i, 0])[:, None]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * H * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * H * m[i + 1]
def eased(x, y, u, s=.022):
    """the same curve with its corners rounded, so the camera never changes speed abruptly"""
    k = np.linspace(-2.5, 2.5, 21); w = np.exp(-k * k / 2); q = u + k * s; v = pchip(x, y, q); e0, e1 = pchip(x, y, 0.)[0], pchip(x, y, 1.)[0]; sl0, sl1 = (pchip(x, y, .01)[0] - e0) / .01, (e1 - pchip(x, y, .99)[0]) / .01
    v = np.where(q[:, None] < 0, e0 + sl0 * q[:, None], v); v = np.where(q[:, None] > 1, e1 + .0 * sl1 * (q[:, None] - 1), v); return (v * w[:, None]).sum(0) / w.sum()
#      u     camera                 looks at              fov  door  fstop  ev     grade: haze mist cloud
WIDE = [(.00, (.12, -3.05, 1.42), (-.03, 2.40, 1.28), 72), (.12, (.20, -2.70, 1.40), (.10, 2.40, 1.22), 71), (.28, (.56, -1.62, 1.33), (1.16, 1.50, 1.02), 65), (.40, (.80, -1.02, 1.30), (1.42, 1.50, 1.02), 61), (.50, (.88, -.55, 1.32), (1.12, 2.40, 1.10), 62),
        (.58, (.90, -.12, 1.34), (.98, 2.60, 1.14), 64), (.66, (.92, .85, 1.38), (1.0, 4.5, 1.24), 66), (.75, (.95, 2.55, 1.47), (1.15, 10., 1.25), 69), (.83, (.92, 4.45, 1.86), (1.5, 18., 1.0), 72), (.915, (.35, 6.7, 5.0), (1.2, 34., -.2), 75), (1., (-.5, 8.2, 8.4), (-1.6, 60., -1.6), 76)]
TALL = [(.00, (.10, -3.05, 1.40), (.02, 2.40, 1.62), 44), (.12, (.18, -2.70, 1.39), (.14, 2.40, 1.52), 44), (.28, (.54, -1.62, 1.33), (1.36, 1.40, 1.12), 44), (.40, (.78, -1.02, 1.30), (1.66, 1.20, 1.00), 45), (.50, (.88, -.55, 1.32), (1.24, 2.40, 1.12), 46),
        (.58, (.90, -.12, 1.34), (1.0, 2.60, 1.24), 47), (.66, (.92, .85, 1.38), (1.0, 4.5, 1.40), 47), (.75, (.95, 2.55, 1.47), (1.15, 10., 1.55), 48), (.83, (.92, 4.45, 1.86), (1.5, 18., 1.9), 49), (.915, (.35, 6.7, 5.0), (2.5, 34., 1.6), 50), (1., (-.5, 8.2, 8.4), (3.6, 60., 3.0), 51)]
DOOR = [(0, 0), (.39, 0), (.42, 3.5), (.47, 26), (.53, 70), (.59, 100), (.64, 108), (1, 108)]
EV = [(0, 0), (.40, 0), (.46, -.12), (.52, -.65), (.59, -1.25), (.70, -1.75), (.82, -1.8), (1, -1.7)]
smooth = lambda K, u: float(pchip([k[0] for k in K], [k[1] for k in K], u)[0, 0])
def at(u, tall=False):
    K = TALL if tall else WIDE; U = [k[0] for k in K]; g = lambda i: eased(U, [k[i] for k in K], u)
    P, T, d = np.array(g(1)), np.array(g(2)), smooth(DOOR, u); s = dict(P=P.tolist(), T=T.tolist(), fov=float(g(3)[0]), door=d, u=u, mode="closed" if d < .3 else ("open" if P[1] < 2.6 else "out"))
    item = np.array([1.70, .30, 1.0]); fd = np.interp(u, [0, .10, .24, .36, .44, .54, .64, .74, .85, 1], [4.6, 4.3, 2.3, 1.62, 1.75, 2.9, 5., 12, 30, 60]); s["fd"] = float(fd); s["fs"] = float(np.interp(u, [0, .12, .28, .44, .56, .70, .85, 1], [3.2, 2.6, 2.0, 1.8, 2.8, 5.6, 5.6, 2.8])) * (.8 if tall else 1.); return s
def look(u):
    n = lambda *a: float(np.interp(u, *a)); inside = 1 if u < .755 else 0
    return dict(ev=smooth(EV, u), inside=inside, dust=n([0, .5, .6], [.018, .018, .034]), lampk=n([0, .5, .62], [.62, .62, .4]), haze=.34, mist=.24, cloud=.34, sunk=n([.5, .75, 1], [44, 40, 38]), ambk=n([.5, 1], [7, 7]), sat=n([0, .5, .7, 1], [1.02, 1.04, 1.2, 1.3]), skyk=.42, bloom=n([0, .5, .6, .7, 1], [.13, .13, .20, .15, .09]), glare=n([0, .5, .6, .7, 1], [.03, .03, .08, .05, .035]), t=u * .6, vig=n([0, .5, 1], [.42, .36, .26]), grain=.011)
