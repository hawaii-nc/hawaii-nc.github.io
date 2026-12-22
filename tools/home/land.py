"""The valley: one height function shared by the scene, the mist pass and the hand-drawn map. Metres, +y out of the door to the sea."""
import numpy as np
SEA = -16.
SUN_AZ, SUN_EL = np.radians(23.), np.radians(9.5)
SUN = np.array([np.sin(SUN_AZ) * np.cos(SUN_EL), np.cos(SUN_AZ) * np.cos(SUN_EL), np.sin(SUN_EL)])   # towards the sun
def sm(a, b, v): v = np.clip((np.asarray(v, float) - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)
def h2(i, j, s=0):
    n = (np.asarray(i, np.int64) * 374761393 + np.asarray(j, np.int64) * 668265263 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = (n ^ (n >> 16)) & 0xffffffff; return n / 4294967295.
def vn(x, y, s=0):
    x, y = np.asarray(x, float), np.asarray(y, float); i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); i, j = i.astype(np.int64), j.astype(np.int64)
    return (h2(i, j, s) * (1 - u) + h2(i + 1, j, s) * u) * (1 - v) + (h2(i, j + 1, s) * (1 - u) + h2(i + 1, j + 1, s) * u) * v
def fbm(x, y, o=4, s=0): 
    a, t, f = .5, 0., 1.
    for k in range(o): t = t + a * vn(x * f, y * f, s + k); a *= .5; f *= 2.03
    return t / (1 - .5 ** o)
def rib(u): return 1 - np.abs(np.sin(np.pi * u))      # sharp crests, round gullies

def stream_x(y): y = np.asarray(y, float); return 13 + 15 * np.sin((y - 30) / 47) * sm(30, 70, y) + 9 * np.sin(y / 23.) * sm(60, 120, y) + .02 * np.maximum(y - 60, 0)
# upstream it comes round the left of the house and crosses in front of it
UP = np.array([(-30, -30), (-24, -8), (-19, 10), (-12, 24), (-2, 31), (8, 33), (13, 38), (14, 44)], float)
def poly(pts, n=14):
    p = np.vstack([2 * pts[0] - pts[1], pts, 2 * pts[-1] - pts[-2]]); o = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = p[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [pts[-1:]])
_y = np.arange(46, 431, 3.); STREAM = np.vstack([poly(UP), np.c_[stream_x(_y), _y]])
PATH = poly(np.array([(.9, 5.2), (1.1, 8), (2.6, 12), (4.9, 17), (6.2, 22), (6.4, 28), (6.6, 36), (9, 46), (20, 60), (38, 84), (46, 112), (52, 150), (66, 182), (62, 230), (60, 300), (52, 370), (47, 430), (44, 462)], float))
def dist(P, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.full(x.shape, 1e9); a, b = P[:-1], P[1:]
    for (ax, ay), (bx, by) in zip(a, b):
        vx, vy = bx - ax, by - ay; t = np.clip(((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy + 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - ax - t * vx, y - ay - t * vy))
    return d
def floor_z(y): y = np.asarray(y, float); return -.32 - 2.4 * sm(6, 30, y) - 3.2 * sm(34, 95, y) - 7.6 * sm(90, 400, y) - 3.6 * sm(400, 452, y)
def left_x(y): y = np.asarray(y, float); return -66 - 22 * sm(40, 200, y) - 16 * np.sin(y / 74.) - 26 * sm(250, 400, y) - 300 * sm(395, 560, y)
def right_x(y): y = np.asarray(y, float); return 80 + 52 * sm(60, 220, y) + 13 * np.sin(y / 61. + 1) + 420 * sm(300, 520, y)
# waterfalls: (azimuth from the porch, y of the wall, half width of the gully). Each has a gully cut along the line of sight, so its wall faces the house
HOME = np.array([-.5, 8.2])
_f = lambda az, y, w: (HOME[0] + np.tan(np.radians(az)) * (y - HOME[1]), y, w)
FALLS = [_f(-29.6, 201., 8.), _f(-24.4, 278., 8.), _f(-20.2, 334., 10.)]
def gully(f, x, y):
    """metres in front of the wall (towards the house) and to the side of it"""
    v = HOME - np.array(f[:2]); v = v / np.hypot(*v); dx, dy = x - f[0], y - f[1]; return dx * v[0] + dy * v[1], dx * v[1] - dy * v[0]
CAMP, CAMP_Z, RIDGE = False, 4., 120.      # RIDGE is lowered for the night picture, to open the sky behind the house
def brook(g): return -4.4 + 1.6 * np.sin(g / 7.) - .06 * (g - 15)
def cliff(d, s, A, seed, flute=1.):
    """d metres into the cliff, s along it"""
    u = s / 27. + .75 * fbm(s / 60., d / 160., 3, seed); v = s / 9.3 + .9 * fbm(s / 25., d / 60., 3, seed + 9); k = sm(-6, 26, d) * (1 - .55 * sm(60, 130, d))
    e = d + flute * k * (19 * (rib(u) - .45) + 6.0 * (rib(v) - .45)) + 9 * (fbm(s / 34., d / 34., 4, seed + 3) - .5)
    crest = A * (.82 + .34 * fbm(s / 70., .3, 3, seed + 5)) + 13 * (rib(u) - .4) + 5 * rib(v)
    crest = crest * (1 - .62 * sm(105, 290, d)); talus = 17 * sm(-34, 12, e); face = (crest - 17) * (sm(2, 74, e) * .62 + .38 * sm(4, 36, e)); return talus + face
def H(x, y, detail=True):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); z = floor_z(y).copy()
    if detail: z += (3.4 * (fbm(x / 46., y / 46., 4, 1) - .5) + .7 * (fbm(x / 7., y / 7., 3, 2) - .5)) * sm(9, 60, np.hypot(x, y - 2)) * sm(4, 24, dist(STREAM, x, y))
    L = cliff(left_x(y) - x, y, 66 + 66 * sm(70, 290, y) - 30 * sm(340, 430, y), 11); Rr = cliff(x - right_x(y), y * .93 + 40, 30 + 46 * sm(190, 40, y) - 6 * sm(300, 430, y), 41, .85); z = z + L + Rr
    for f in FALLS:
        g, s = gully(f, x, y); w = f[2] + .10 * np.maximum(g, 0) + 2.5 * (fbm(g / 14., s * 0 + f[1], 2, 91) - .5) * sm(0, 10, g); m = sm(-.7, .7, g) * sm(w + 7, w, np.abs(s)) * (x < -34) * sm(170, 120, g)
        z = np.where(m > 0, z * (1 - m) + np.minimum(z, floor_z(y) + 3 + 15 * np.exp(-np.maximum(g, 0) / 24) + 5 * sm(0, w, np.abs(s))) * m, z)
    if CAMP:       # only for the camp picture: a pool under the first fall, a clearing beside it, and the brook that leaves it
        g, s = gully(FALLS[0], x, y); rr = np.hypot(g - 10, s * .92); t = CAMP_Z + .55 + .25 * fbm(x / 3., y / 3., 3, 95) + 1.9 * sm(11, 24, np.abs(s)) + .9 * sm(30, 60, g) - .12 * sm(0, 1, g) * 0
        t = t - 3.2 * sm(10.6, 7.6, rr + 2.4 * (fbm(x / 4., y / 4., 2, 96) - .5)) - 1.1 * sm(2.7, 1.3, np.abs(s - brook(g))) * sm(13, 17, g); m = sm(.3, 1.2, g) * sm(74, 56, g) * sm(26, 15, np.abs(s)); z = z * (1 - m) + np.where(z < t, t, z * .12 + t * .88) * m
    # behind the house the valley closes
    z = z + RIDGE * sm(-28, -95, y + .12 * x)
    # ruin knoll, headland, islet, far headlands down the coast
    z = z + 12.5 * np.exp(-(((x - 70) / 26) ** 2 + ((y - 190) / 24) ** 2))
    hd = 15.5 * sm(1.15, .25, np.hypot((x - 40) / 58, (y - 468) / 44) + .34 * (fbm(x / 19., y / 19., 3, 71) - .5)); z = np.maximum(z, SEA - 5 + hd + 5 * sm(.9, .1, np.hypot((x - 40) / 40, (y - 472) / 30)))
    z = np.maximum(z, SEA - 4 + 7.5 * sm(17, 6, dist(np.array([(52., 415.), (43., 465.)]), x, y) + 5 * (fbm(x / 9., y / 9., 2, 77) - .5)))   # the spit out to the headland
    isl = np.hypot((x + 96) / 62, (y - 880) / 44); z = np.maximum(z, SEA - 4 + 66 * np.maximum(1 - isl, 0) ** 1.35 + 9 * sm(1.7, .7, isl))
    for k, (cx, cy, lx, ly, a) in enumerate([(-360, 660, 250, 120, 168), (-520, 980, 330, 130, 205), (-600, 1420, 420, 150, 220), (-560, 2000, 480, 170, 235)]):
        d = np.minimum((cx + lx - x) * .8, ly - np.abs(y - cy)); z = np.maximum(z, SEA - 4 + cliff(d, x * .8 + y * .4 + k * 77, a * sm(0, 300, cx + lx - x + 90), 80 + k * 7) * (d > -40))
    ds = dist(STREAM, x, y) if detail else 99.; z = z - (1.25 * sm(5.2, 1.7, ds) + .6 * sm(11, 4, ds)) * (z < 6)
    k = sm(11, 6.2, np.hypot(x * .9, y - 1.)); return z * (1 - k) + -.32 * k
def loi(x, y):
    """taro terraces: returns (inside, cell id, water level, distance to the nearest bank 0..1)"""
    x, y = np.asarray(x, float), np.asarray(y, float); w = y + .22 * x + 3.2 * np.sin(x / 10.) + 1.5 * np.sin(x / 4.3 + 1); l = np.floor(w / 7.4); fy = w / 7.4 - l
    v = x / 11.5 + .47 * l + .10 * np.sin(y / 3.1); m = np.floor(v); fx = v - m; e = np.minimum(np.minimum(fy, 1 - fy) * 7.4, np.minimum(fx, 1 - fx) * 11.5)
    ins = (l >= 5) & (l <= 11) & (x > -47 + .1 * y) & (x < 2 - .02 * (y - 40)) & (dist(PATH, x, y) > 2.2) & (dist(STREAM, x, y) > 5.5)
    return ins, l * 100 + m, floor_z(l * 7.4 + 3.) - .25 - .03 * m, e

def shade_map(x0, x1, y0, y1, c, extra=None):
    """height a point must reach at (x, y) to see the sun, by sweeping the ground along the sun's direction"""
    X, Y = np.meshgrid(np.arange(x0, x1, c), np.arange(y0, y1, c)); G = H(X, Y).astype("f4"); T = G.copy() if extra is None else np.maximum(G, extra(X, Y, G)); t = np.tan(SUN_EL); S = T.copy(); sx, sy = np.sin(SUN_AZ), np.cos(SUN_AZ); import cv2
    for k in np.r_[np.arange(1, 60), np.arange(60, 260, 3)]:
        d = k * c * 1.0; M_ = np.float32([[1, 0, d * sx / c], [0, 1, d * sy / c]]); S = np.maximum(S, cv2.warpAffine(T, M_, (T.shape[1], T.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=-99) - d * t)
    return G, S
