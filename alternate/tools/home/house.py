"""The one-room house and everything in it. build_house() returns the door object (origin on its hinge)."""
from kit import *
KOA = [(1, 1, 1), (1.12, .98, .82), (.8, .74, .7), (1.25, 1.12, .92), (.92, .84, .74), (.66, .60, .56)]
IN = dict(x=2.2, y0=-3.3, y1=2.4, h=2.25, ridge=3.95)
DOOR = (.45, 1.35, 2.05)

def roof_z(x): return IN["ridge"] - (IN["ridge"] - IN["h"]) * abs(x) / IN["x"]

def shell():
    p, s, X, Y0, Y1, H = Pile(), Pile(), IN["x"], IN["y0"], IN["y1"], IN["h"]; th = .15
    kw = dict(course=(.10, .21), lo=.46, hi=1.55, mat="koa", tints=KOA, var=.15, proud=.009, bevel=.015, gap=.008, jrot=.004); rod_ = globals()["rod"]; rod = lambda *a, **k: rod_(*a, **{**(dict(bevel=.02, gap=.010, jrot=.012, var=.16) if a[3] > .06 else {}), **k})
    wall(p, (-X - th / 2, Y0 - .1, 0), (0, 1, 0), (0, 0, 1), Y1 - Y0 + .2, H, th, holes=[(Y0 * -1 + .1 - .25, -Y0 + .1 + .6, 1.12, 1.86)], **kw)
    wall(p, (X + th / 2, Y0 - .1, 0), (0, 1, 0), (0, 0, 1), Y1 - Y0 + .2, H, th, holes=[(-Y0 + .1 - .85, -Y0 + .1 + .15, 1.24, 1.84)], **kw)
    top = lambda x: roof_z(x - X - .15) - .02 if abs(x - X - .15) < X + .15 else 0
    wall(p, (-X - .15, Y1 + th / 2, 0), (1, 0, 0), (0, 0, 1), 2 * X + .3, IN["ridge"], th, holes=[(DOOR[0] + X + .15 - .1, DOOR[1] + X + .15 + .1, -1, DOOR[2] + .1)], top=top, **kw)
    wall(p, (-X - .15, Y0 - th / 2, 0), (1, 0, 0), (0, 0, 1), 2 * X + .3, IN["ridge"], th, top=top, **kw)
    # light-tight cores in the middle of the walls
    k = Pile(1); c = lambda a, b: k.add((np.array(a) + b) / 2, np.abs(np.array(b, float) - a), "core", bevel=.001, var=0)
    e = .02
    for sx, (w0, w1, z0, z1) in ((-1, (-.25, .6, 1.12, 1.86)), (1, (-.85, .15, 1.24, 1.84))):
        x = sx * (X + th / 2); c((x - e, Y0 - .1, 0), (x + e, w0, H + .03)); c((x - e, w1, 0), (x + e, Y1 + .1, H + .03)); c((x - e, w0, 0), (x + e, w1, z0)); c((x - e, w0, z1), (x + e, w1, H + .03))
    for y in (Y0 - th / 2, Y1 + th / 2):
        n = 44; xs = np.linspace(-X - .1, X + .1, n + 1)
        for a, b in zip(xs[:-1], xs[1:]):
            lo = DOOR[2] + .1 if (y > 0 and b > DOOR[0] - .08 and a < DOOR[1] + .08) else 0; c((a, y - e, lo), (b, y + e, roof_z((a + b) / 2) - .03))
    c((-X - .1, Y0 - .1, -.12), (X + .1, Y1 + .12, -.05))
    # floor: boards of short blocks running to the door
    x = -X
    while x < X - .02:
        w = min(R.uniform(.11, .19), X - x)
        for y, l in run(Y1 - Y0 + .1, .26, .85): p.add((x + w / 2, Y0 + y, -.03 + R.normal(0, .0018)), (w, l, .06), "koa", KOA[R.integers(5)], None, .009, 1, var=.15, gap=.0075, jrot=.0022)
        x += w
    # posts, plates, rafters, ridge, ties
    for sx in (-1, 1):
        for y in (Y0 + .08, -1.62, 1.62, Y1 - .08):
            if sx < 0 or y != 1.62: rod(p, (sx * (X - .05), y, 0), (sx * (X - .05), y, H), .15, "walnut", (1, 1, 1), .3, .7)
        rod(p, (sx * (X - .04), Y0, H - .02), (sx * (X - .04), Y1, H - .02), .15, "walnut", (1, 1, 1), .3, .8)
    rod(p, (0, Y0 - .55, IN["ridge"] - .16), (0, Y1 + 2.15, IN["ridge"] - .16), .17, "walnut", (.9, .9, .9), .4, 1.)
    for y in np.arange(Y0 + .3, Y1 + 2.1, .74):
        for sx in (-1, 1): rod(p, (sx * .02, y, IN["ridge"] - .10), (sx * (X + .45), y, roof_z(X + .45) - .10), .085, "walnut", (1, 1, 1), .25, .7, h=.13)
    for y in (-.44, 1.04): rod(p, (-X, y, H + .08), (X, y, H + .08), .13, "walnut", (1, 1, 1), .3, .8, h=.16); rod(p, (0, y, H + .15), (0, y, IN["ridge"] - .2), .1, "walnut", (1, 1, 1), .3, .5)
    # roof boards inside, mossy shingles outside
    sl = np.arctan2(IN["ridge"] - H, X)
    for sx in (-1, 1):
        u = np.array([sx * cos(sl), 0, -sin(sl)]); nn = np.array([sx * sin(sl), 0, cos(sl)]); L = (X + .52) / cos(sl); B = np.stack([u, np.cross(nn, u), nn], -1); d = 0
        while d < L:
            w = R.uniform(.12, .2)
            for y, l in run(Y1 - Y0 + 2.75, .4, 1.2): p.add(np.array([0, Y0 - .6 + y, IN["ridge"]]) + u * (d + w / 2) - nn * .005, (w, l, .035), "koa", KOA[R.integers(3, 6)], B, .010, 1, var=.15, gap=.010, jrot=.005)
            d += w
        k.add(np.array([0, (Y0 + Y1) / 2 + .78, IN["ridge"]]) + u * L / 2 + nn * .02, (L, Y1 - Y0 + 2.7, .02), "core", rot=B, bevel=.001, var=0); d = 0
        while d < L + .04:
            for y, l in run(Y1 - Y0 + 2.75, .10, .26): s.add(np.array([0, Y0 - .6 + y, IN["ridge"]]) + u * (d + .1) + nn * (.062 + R.uniform(-.006, .012)), (.24, l, .035), "lichen", (.62, .55, .5), B @ euler(0, .11 * 1, 0), .006, 0, var=.22, gap=.006, jrot=.012)
            d += .15
    for y, l in run(Y1 - Y0 + 2.75, .2, .4): s.add((0, Y0 - .6 + y, IN["ridge"] + .1), (.22, l, .07), "lichen", (.6, .55, .5), None, .012, 1, var=.2, jrot=.02)
    # window frames and panes
    g = Pile()
    for sx, (a, b, z0, z1) in ((-1, (-.25, .6, 1.12, 1.86)), (1, (-.85, .15, 1.24, 1.84))):
        x = sx * (X + .03)
        for q0, q1 in (((x, a, z0), (x, b, z0)), ((x, a, z1), (x, b, z1)), ((x, a, z0), (x, a, z1)), ((x, b, z0), (x, b, z1))): rod(p, q0, q1, .07, "walnut", (1, 1, 1), .2, .5, h=.16 if q0[2] == q1[2] else .07, up=(sx, 0, 0) if q0[2] != q1[2] else (0, 0, 1))
        m, zc = (a + b) / 2, (z0 + z1) / 2; rod(p, (x, m, z0), (x, m, z1), .028, "walnut", hi=9); rod(p, (x, a, zc), (x, b, zc), .028, "walnut", hi=9)
        for i in range(4):
            for j in range(2): g.add((x + R.normal(0, .001), a + (i + .5) * (b - a) / 4, z0 + (j + .5) * (z1 - z0) / 2), (.008, (b - a) / 4 - .004, (z1 - z0) / 2 - .004), "pane", bevel=.002, var=0, jrot=.006)
    p.build("shell"); s.build("shingles"); k.build("cores"); return g

def door():
    p, (x0, x1, h) = Pile(), DOOR
    rod(p, (x0 - .05, 2.45, 0), (x0 - .05, 2.45, h + .08), .11, "walnut", (1, 1, 1), .3, .6, h=.24, up=(0, 1, 0)); rod(p, (x1 + .05, 2.45, 0), (x1 + .05, 2.45, h + .08), .11, "walnut", (1, 1, 1), .3, .6, h=.24, up=(0, 1, 0))
    rod(p, (x0 - .16, 2.45, h + .055), (x1 + .16, 2.45, h + .055), .24, "walnut", (1, 1, 1), .3, .6, h=.12); p.add(((x0 + x1) / 2, 2.47, -.02), (x1 - x0, .26, .05), "walnut", bevel=.008); k_ = Pile(1); [k_.add(c_, s_, "core", bevel=.001, var=0) for c_, s_ in (((x0 - .055, 2.475, h / 2), (.07, .16, h + .1)), ((x1 + .055, 2.475, h / 2), (.07, .16, h + .1)), (((x0 + x1) / 2, 2.475, h + .085), (x1 - x0 + .3, .13, .13)), ((x0 - .14, 2.505, h / 2), (.10, .02, h + .2)), ((x1 + .14, 2.505, h / 2), (.10, .02, h + .2)))]; k_.build("doorcore"); p.build("doorframe")
    d, W = Pile(), x1 - x0 - .030; x = 0
    for w in (.165, .15, .18, .14, .16, 1):
        w = min(w, W - x)
        for z, l in run(h - .022, .3, .75): d.add((x + w / 2 + .015, .03, z + .008), (w, .05, l), "koared", KOA[R.integers(4)], None, .006, 2, var=.1, gap=.004)
        x += w
    for z in (.28, 1.02, 1.76): rod(d, (.03, -.012, z), (W - .01, -.012, z), .035, "walnut", (1.3, 1.25, 1.2), .2, .5, h=.12)
    rod(d, (.08, -.012, .34), (W - .08, -.012, .96), .033, "walnut", (1.3, 1.25, 1.2), .3, .6, h=.10); rod(d, (.08, -.012, 1.08), (W - .08, -.012, 1.70), .033, "walnut", (1.3, 1.25, 1.2), .3, .6, h=.10)
    for z in (.28, 1.76): rod(d, (.0, -.034, z), (.52, -.034, z), .008, "iron", (.05, .045, .042), .09, .16, h=.045)
    for z in (.28, 1.76):
        for x in (.06, .18, .3, .44): d.add((x, -.04, z), (.016, .012, .016), "iron", (.09, .08, .075), bevel=.004)
    d.add((W - .07, -.022, 1.06), (.05, .014, .19), "brass", (.72, .46, .17), bevel=.004); rod(d, (W - .07, -.03, 1.0), (W - .07, -.075, 1.0), .016, "brass", (.72, .46, .17), hi=9); rod(d, (W - .07, -.03, 1.12), (W - .07, -.075, 1.12), .016, "brass", (.72, .46, .17), hi=9); rod(d, (W - .07, -.078, .98), (W - .07, -.078, 1.14), .02, "brass", (.8, .52, .2), .04, .06)
    d.add((W / 2 + .015, .036, h / 2), (W - .006, .012, h - .03), "core", bevel=.001, var=0); o = d.build("door"); o.location = (x0, 2.41, .004); return o

def hearth():
    p, k = Pile(), Pile(1); x0, x1, fx0, fx1, f, zt = -1.62, .12, -1.2, -.3, 1.86, .84
    kw = dict(course=(.075, .19), lo=.10, hi=.36, mat="basalt", tints=[(1, 1, 1), (1.35, 1.27, 1.2), (.6, .58, .56), (1.05, .90, .78), (1.7, 1.58, 1.45), (.8, .78, .78)], var=.14, proud=.022, jrot=.020, gap=.010, bevel=.022)
    wall(p, (x0, f + .06, 0), (1, 0, 0), (0, 0, 1), x1 - x0, 1.14, .15, holes=[(fx0 - x0, fx1 - x0, .0, zt)], **kw)
    for x, s in ((x0 + .07, 1), (x1 - .07, 1)): wall(p, (x, f + .1, 0), (0, 1, 0), (0, 0, 1), 2.4 - f - .1, 1.14, .15, **kw)
    for x in (fx0 - .055, fx1 + .055): wall(p, (x, f + .1, 0), (0, 1, 0), (0, 0, 1), .46, zt, .12, **kw)
    wall(p, (fx0 - .1, 2.36, 0), (1, 0, 0), (0, 0, 1), fx1 - fx0 + .2, 1., .1, **{**kw, "tints": [(.35, .32, .3), (.5, .45, .42), (.28, .26, .25)]})
    for x in np.arange(fx0 + .05, fx1, .1): p.add((x, f + .05, zt + .085), (.094, .2, .2 + .05 * (1 - ((x + .75) / .5) ** 2)), "basalt", (1.35, 1.25, 1.15), euler(0, (x + .75) * -.42, 0), .016, 2, var=.12, jrot=.01)   # arch stones
    cb = lambda a, b: k.add((np.array(a) + b) / 2, np.abs(np.array(b, float) - a), "core", bevel=.001, var=0)
    cb((x0 + .05, f + .05, 0), (fx0 - .06, 2.4, 1.1)); cb((fx1 + .06, f + .05, 0), (x1 - .05, 2.4, 1.1)); cb((x0 + .05, f + .05, zt + .05), (x1 - .05, 2.4, 1.1)); cb((fx0 - .1, 2.37, 0), (fx1 + .1, 2.4, 1))
    c0, c1, cf = -1.34, -.16, 1.98; t = lambda x: roof_z(x + c0) - .03                          # chimney breast
    wall(p, (c0, cf + .06, 1.2), (1, 0, 0), (0, 0, 1), c1 - c0, 2.7, .15, top=lambda x: roof_z(x + c0) - 1.23, **kw)
    for x in (c0 + .06, c1 - .06): wall(p, (x, cf + .1, 1.2), (0, 1, 0), (0, 0, 1), .33, roof_z(x) - 1.22, .14, **kw)
    cb((c0 + .05, cf + .05, 1.1), (c1 - .05, 2.4, 3.05))
    wall(p, (c0 + .1, 2.02, 3.0), (1, 0, 0), (0, 0, 1), .94, 1.75, .14, **kw); wall(p, (c0 + .1, 2.5, 3.0), (1, 0, 0), (0, 0, 1), .94, 1.75, .14, **kw)      # stack above the roof
    for x in (c0 + .16, c1 - .16): wall(p, (x, 2.02, 3.0), (0, 1, 0), (0, 0, 1), .5, 1.75, .14, **kw)
    for x, l in run(1.12, .2, .4): p.add((c0 + .01 + x, 2.26, 4.8), (l, .72, .09), "basalt", (1.1, 1, .95), None, .016, var=.1)
    rod(p, (x0 - .08, f - .02, 1.185), (x1 + .08, f - .02, 1.185), .30, "walnut", (1.5, 1.35, 1.2), .35, .8, h=.10, bevel=.012)                               # mantel
    for x in (x0 + .16, x1 - .16): p.add((x, f - .05, 1.07), (.1, .16, .13), "walnut", (1.3, 1.2, 1.1), bevel=.014)
    for i, y in enumerate((1.34, 1.52, 1.70)):                                                                                                                 # hearth stone
        for x, l in run(1.86, .22, .5): p.add((x0 - .06 + x, y + .09, .028 + R.normal(0, .002)), (l, .185, .075), "basalt", (1.25, 1.15, 1.08), None, .012, 0, var=.14, gap=.006, jrot=.004)
    for x in np.arange(fx0 + .06, fx1, .13):
        for y in (1.96, 2.09, 2.22): p.add((x, y, .03), (.125, .125, .08), "basalt", (.4, .36, .33), None, .01, var=.15)
    p.build("hearth"); k.build("hearthcore")
    # logs, embers, grate
    q = Pile(); fc = np.array([-.75, 2.10, 0])
    for a, b in (((-.30, -.06, .15), (.28, .04, .17)), ((-.26, .10, .15), (.30, -.02, .16)), ((-.2, -.02, .25), (.22, .08, .29)), ((-.08, .12, .22), (.12, -.10, .34))):
        a, b = np.array(a) + fc, np.array(b) + fc; rod(q, a, b, .075, "ember", (1, 1, 1), .06, .13, var=.2, jrot=.03, bevel=.012)
    n = 230; r = np.sqrt(R.random(n)); th = R.random(n) * 6.28; q.add(np.c_[fc[0] + .33 * r * np.cos(th), fc[1] + .13 * r * np.sin(th), .085 + R.random(n) * .04 * (1.4 - r)], R.uniform(.016, .042, (n, 1)) * [1, 1, .8], "ember", rot=euler(*R.uniform(-.5, .5, (3, n))), bevel=.005)
    for x in (-.24, -.08, .08, .24): rod(q, fc + (x, -.15, .10), fc + (x, .14, .10), .016, "iron", (.05, .045, .04), .1, .2)
    for x in (-.30, .30): rod(q, fc + (x, -.16, .0), fc + (x, -.16, .30), .022, "iron", (.05, .045, .04), .06, .12); q.add(fc + (x, -.16, .315), (.04, .04, .04), "brass", (.7, .45, .17), bevel=.012)
    q.build("fire"); return fc

def flames(seed, base=(-.75, 2.10, .17)):
    """the fire itself, a new one for every frame: tongues of small glowing blocks, hottest low and in the middle"""
    r = np.random.default_rng(1000 + seed); p = Pile(); C, S, T = [], [], []
    for k in range(13):
        x, y = r.normal(0, .125), r.normal(0, .045); H = max(.12, .50 * np.exp(-(x / .17) ** 2) * r.uniform(.55, 1.25)); z = 0; w = r.uniform(.034, .056); dx = -x * .35 + r.normal(0, .05); ph = r.random() * 6
        while z < H:
            f = z / H; q = w * (1.05 - .82 * f ** 1.4) * r.uniform(.75, 1.2); 
            if r.random() > f * .38: C.append((x + dx * f + .022 * np.sin(z * 24 + ph), y + .012 * np.cos(z * 19 + ph), z)); S.append((q, q, q * r.uniform(1., 1.7))); h = (1 - f) ** .8 * np.exp(-(x / .2) ** 2); T.append(np.array([1., .20 + .30 * h, .018 + .075 * h * h]) * (1.0 + 2.7 * h))
            z += q * .72
    C, S, T = np.array(C), np.array(S), np.array(T); n = len(C); p.add(C + base, S, "flame", T, euler(r.normal(0, .25, n), r.normal(0, .25, n), r.random(n) * 1.5), S.min(1) * .3, var=.0)
    m = 26; z = r.random(m) ** .7; p.add(np.c_[r.normal(0, .12, m) * (1 + z), r.normal(0, .05, m), .28 + z * .62] + base, r.uniform(.003, .007, (m, 1)) * [1, 1, 1], "glow", np.array([1., .34, .05]) * (14 * (1 - z)[:, None] + 3), euler(*r.random((3, m))), .001, var=.0)
    return p.build("flames")

def lamp(p, g, loc, s=1., W=7., on=True):
    x, y, z = loc; q, k = Pile(), Pile(); B = (.74, .47, .17); c = .0115
    vox(q, union(cyl(0, 0, .052, 0, .012), cyl(0, 0, .024, .012, .03), ell(0, 0, .058, .05, .05, .03), cyl(0, 0, .022, .085, .105)), (-.06, -.06, 0), (.06, .06, .11), c, "brass", B, merge=.5, var=.06)
    for a in np.arange(12) * pi / 6: q.add((.031 * cos(a), .031 * sin(a), .112), (.012, .017, .010), "brass", B, rz(a), .003)
    for i, (z0, h, r0) in enumerate(((.118, .05, .030), (.168, .045, .034), (.213, .06, .024))):
        n = 10
        for a in (np.arange(n) + .5 * (i % 2)) * 2 * pi / n: k.add((r0 * cos(a), r0 * sin(a), z0 + h / 2), (.004, 2 * r0 * tan(pi / n) - .0006, h - .0015), "glass", rot=rz(a), bevel=.001, var=0)
    q.add((.060, 0, .06), (.03, .008, .008), "brass", B); q.add((.074, 0, .075), (.008, .008, .036), "brass", B)
    if on:
        f = [(0, 0, .128, .013, 1.), (.001, 0, .143, .012, 1.), (0, .001, .157, .009, .8), (0, 0, .168, .006, .6)]
        for a, b, zz, w, h in f: k.add((a, b, zz), (w, w, w * 1.25), "glow", np.array([1., .48, .12]) * 34 * h, rz(R.random()), w * .3, var=0)
    q.xform(rz(R.random() * 6), loc, s); k.xform(np.eye(3), loc, s); p.join(q); g.join(k)
    if on: light("POINT", "lamp", (x, y, z + .15 * s), W, (1., .60, .28), .022)

def book(p, c, size, col, M=np.eye(3)):
    w, d, h = size; q = Pile()
    q.add((0, .004, 0), (w - .008, d - .008, h - .01), "linen", (.8, .7, .5), bevel=.001, var=.03)
    for s in (-1, 1): q.add((s * (w / 2 - .0025), 0, 0), (.005, d, h), "leather", col, bevel=.0015, var=.05)
    q.add((0, -d / 2 + .002, 0), (w, .006, h), "leather", col, bevel=.002, var=.05); q.add((0, -d / 2 - .001, h * .3), (w * .94, .003, .008), "brass", (.7, .48, .2), bevel=.001); q.add((0, -d / 2 - .001, -h * .32), (w * .94, .003, .006), "brass", (.7, .48, .2), bevel=.001)
    p.join(q.xform(M, c))
def jar(p, g, c, r, h, fill, col):
    x, y, z = c
    for a in np.arange(10) * pi / 5: g.add((x + r * cos(a), y + r * sin(a), z + h / 2), (.004, 2 * r * tan(pi / 10) - .001, h), "glass", rot=rz(a), bevel=.001, var=0)
    m = 40; a, q = R.random(m) * 6.3, np.sqrt(R.random(m)) * r * .78; p.add(np.c_[x + q * np.cos(a), y + q * np.sin(a), z + R.random(m) * h * fill], (.014, .014, .012), "matte", col, euler(*R.random((3, m))), .003, var=.25)
    vox(p, cyl(0, 0, r * 1.05, 0, .016), (-r * 1.2, -r * 1.2, 0), (r * 1.2, r * 1.2, .02), .01, "koa", (1.1, 1, .9), t=(x, y, z + h))

ORANGE, WHITE = (.86, .16, .018), (.80, .76, .68)
def plane(M=np.eye(3), t=(0, 0, 0), k=1.):
    """a high-wing bush plane, nose along -x, wing along y, 0.62 across. The left wing is skinned, the right one still shows its ribs"""
    p = Pile(); c = .0125
    def fus(x, y, z):
        f = np.clip((x + .20) / .46, 0, 1); w = np.interp(f, [0, .12, .35, 1], [.030, .036, .036, .008]); hh = np.interp(f, [0, .12, .3, .42, 1], [.032, .040, .058, .040, .014]); zc = np.interp(f, [0, .3, 1], [.0, .012, .022]); return np.maximum(np.maximum(np.abs(y) - w, np.abs(z - zc) - hh), np.abs(x - .03) - .23)
    def col(P):
        o = np.tile(WHITE, (len(P), 1)).astype(float); x, y, z = P.T; o[(z < -.012 + (x + .2) * .10) & (x < .16)] = ORANGE; o[x < -.17] = ORANGE; o[(x > -.10) & (x < .0) & (z > .034)] = (.05, .07, .09); return o
    vox(p, fus, (-.2, -.05, -.06), (.27, .05, .09), c, "paint", merge=.75, col=col, var=.05, gap=.05, bevel=.2)
    vox(p, cyl(0, 0, .030, 0, .022), (-.036, -.036, 0), (.036, .036, .026), .0105, "steel", (.30, .29, .28), M=basis([[-1, 0, 0]])[0] @ np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]]), t=(-.2, 0, .0))
    p.add((-.232, 0, 0), (.022, .02, .02), "paint", ORANGE, bevel=.006)
    for s in (-1, 1): p.add((-.230, s * .055, 0), (.007, .105, .018), "koa", (1.3, 1.1, .8), euler(s * .35, 0, 0), .003, 1); p.add((-.230, s * .101, 0), (.0072, .016, .018), "paint", (.75, .55, .06), euler(s * .35, 0, 0), .003, 1)
    zw = .080                                                       # wing
    for i in range(23):
        y = -.305 + i * .0131 * 1.02
        if y > .0: break
        for x, l in ((-.108, .034), (-.072, .036), (-.034, .038), (.004, .036)): p.add((x, y, zw + .004 * (1 - ((x + .05) / .06) ** 2) + .0002), (l - .001, .0126, .017 if x < 0 else .011), "paint", ORANGE if (y < -.225 or (x < -.09)) else WHITE, None, .0028, var=.05, gap=.0005)
    for y in np.linspace(.012, .305, 11):                             # bare ribs and spars
        for x, l, h in ((-.108, .03, .013), (-.072, .042, .017), (-.030, .042, .016), (.006, .034, .009)): p.add((x, y, zw), (l, .0045, h), "teak", (1.55, 1.35, 1.05), None, .001, 0, var=.08)
    for x, w in ((-.121, .007), (-.052, .008), (.022, .006)): rod(p, (x, -.0, zw), (x, .305, zw), w, "teak", (1.5, 1.3, 1.), .07, .12, h=.010)
    for s in (-1, 1): rod(p, (-.06, s * .035, -.025), (-.06, s * .175, zw - .008), .008, "steel", (.62, .6, .57), .05, .08); rod(p, (-.09, s * .03, -.03), (-.105, s * .085, -.088), .009, "steel", (.62, .6, .57), .05, .08); vox(p, cyl(0, 0, .026, -.008, .008), (-.03, -.03, -.01), (.03, .03, .012), .008, "rubber", (.028, .027, .026), M=np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float), t=(-.105, s * .095, -.088)); p.add((-.105, s * .106, -.088), (.012, .006, .012), "steel", (.7, .68, .64), bevel=.002)
    for i, y in enumerate(np.linspace(-.095, .095, 13)): p.add((.247 + .004 * abs(y) * 10, y, .024), (.052 - .12 * abs(y), .0142, .007), "paint", ORANGE if abs(y) > .06 else WHITE, None, .002, var=.05)
    for i in range(6): z = .036 + i * .0125; p.add((.252 + .003 * i, 0, z), (.056 - .006 * i, .008, .0118), "paint", ORANGE if i > 3 else WHITE, None, .002, var=.05)
    p.add((.24, 0, -.002), (.012, .008, .03), "steel", (.5, .48, .46), bevel=.002); p.add((.246, 0, -.02), (.018, .008, .018), "rubber", (.03, .03, .03), bevel=.004)
    return p.xform(M, t, k)
def rover(M=np.eye(3), t=(0, 0, 0), k=1.):
    """four wheels on rocker arms, a sheet-metal body, a jointed arm and two antennas in a V. Forward is -x"""
    p = Pile(); AL = (.50, .50, .49)
    vox(p, lambda x, y, z: np.maximum(np.maximum(np.abs(x) - .088 + .5 * np.maximum(-x - .05, 0), np.abs(y) - .058), np.abs(z - .118) - .030), (-.09, -.06, .086), (.09, .06, .152), .0115, "steel", (.40, .39, .37), merge=.8, var=.06, gap=.035, bevel=.14)
    for y in (-.034, 0, .034): p.add((-.092, y, .118), (.006, .018, .018), "glow", np.array([.05, .3, 1.]) * 1.6, bevel=.004)
    p.add((.03, 0, .156), (.07, .05, .012), "rubber", (.04, .04, .045), bevel=.003); p.add((.062, .03, .168), (.016, .016, .02), "paint", (.7, .05, .03), bevel=.004)
    for s in (-1, 1):
        rod(p, (-.128, s * .078, .137), (.128, s * .078, .137), .014, "steel", AL, .04, .07, h=.02); p.add((0, s * .072, .137), (.03, .02, .03), "rubber", (.05, .05, .055), bevel=.006)
        for x in (-.128, .128):
            rod(p, (x, s * .078, .145), (x * 1.08, s * .086, .052), .013, "steel", AL, .03, .05, h=.018)
            f = minus(cyl(0, 0, .050, -.020, .020), union(cyl(0, 0, .024, .006, .03), cyl(0, 0, .024, -.03, -.006))); vox(p, f, (-.055, -.055, -.022), (.055, .055, .022), .0088, "rubber", (.024, .023, .023), M=np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float), t=(x * 1.08, s * .112, .050), merge=.35, var=.2, jrot=.05)
            for a in np.arange(14) * 2 * pi / 14: p.add((x * 1.08 + .052 * cos(a), s * .112, .050 + .052 * sin(a)), (.007, .038, .007), "rubber", (.02, .02, .02), euler(0, -a, s * .25), .002, 1)
            p.add((x * 1.08, s * .128, .050), (.02, .01, .02), "steel", (.6, .58, .55), euler(0, .5, 0), .004)
    J = np.array([(-.02, 0, .155), (-.03, 0, .185), (-.075, 0, .262), (-.165, 0, .238), (-.205, 0, .205)])
    for a, b, w in zip(J[:-1], J[1:], (.03, .02, .016, .013)): rod(p, a, b, w, "steel", AL, .03, .05)
    for q in J[1:4]: vox(p, cyl(0, 0, .017, -.017, .017), (-.02, -.02, -.02), (.02, .02, .02), .0095, "rubber", (.05, .05, .055), M=np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float), t=q)
    for s in (-1, 1): p.add((-.222, s * .012, .192), (.034, .006, .012), "paint", (.72, .22, .25), euler(0, -.6, s * .2), .002, 0)
    rod(p, (.055, 0, .15), (.055, 0, .275), .014, "rubber", (.05, .05, .055), .03, .05); p.add((.05, 0, .288), (.028, .04, .024), "rubber", (.04, .04, .045), bevel=.005); p.add((.034, 0, .288), (.006, .02, .014), "glass", bevel=.002)
    for s in (-1, 1): rod(p, (.06, s * .012, .27), (.075, s * .105, .43), .008, "paint", (.82, .80, .76), .05, .09)
    return p.xform(M, t, k)
def drone(M=np.eye(3), t=(0, 0, 0), k=1.):
    p = Pile(); D = (.045, .045, .05)
    vox(p, ell(0, 0, .045, .062, .042, .024), (-.065, -.045, .02), (.065, .045, .07), .0105, "paint", merge=.6, col=lambda P: np.where((P[:, 2:] > .048), WHITE, ORANGE), var=.05)
    for a in (.78, 2.36, 3.93, 5.50):
        e = np.array([cos(a) * .15, sin(a) * .15, .050]); rod(p, (cos(a) * .035, sin(a) * .035, .046), e, .012, "rubber", D, .03, .05); vox(p, cyl(0, 0, .015, 0, .024), (-.018, -.018, 0), (.018, .018, .026), .0085, "steel", (.5, .48, .45), t=e + (0, 0, .002))
        for s in (0, pi): b = a * 1.7 + s; p.add(e + np.array([cos(b) * .034, sin(b) * .034, .03]), (.062, .013, .003), "paint", ORANGE if a < 3 else WHITE, rz(b) @ euler(.2, 0, 0), .001, 0)
        n = 16; q = np.arange(n) * 2 * pi / n; p.add(np.c_[e[0] + .074 * np.cos(q), e[1] + .074 * np.sin(q), np.full(n, e[2] + .026)], (.006, .030, .009), "rubber", D, rz(q), .002, 1)
        rod(p, e - (cos(a) * .05, sin(a) * .05, .006), np.array([cos(a) * .12, sin(a) * .12, .002]), .008, "rubber", D, .02, .04)
    p.add((-.06, 0, .028), (.024, .024, .02), "rubber", D, bevel=.005); p.add((-.073, 0, .028), (.004, .014, .014), "glass", bevel=.002)
    return p.xform(M, t, k)

def cat(t, a=0.):
    """a ginger cat curled up asleep, chin on its paws, facing -y"""
    p = Pile(); G, D, W = np.array([.62, .235, .055]), np.array([.24, .065, .014]), np.array([.80, .66, .50]); hc = np.array([.105, -.150, .082])
    head = union(ell(*hc, .066, .058, .054), ell(hc[0] - .026, hc[1] - .040, .064, .030, .030, .022), ell(hc[0] + .026, hc[1] - .040, .064, .030, .030, .022))
    ear = lambda s: (lambda x, y, z: np.maximum(np.maximum(np.abs((x - hc[0] - s * .040) - s * (z - .12) * .25) - np.clip(.176 - z, 0, 1) * .50, np.abs(y - hc[1] - .004 - (z - .12) * .2) - .010), np.maximum(.110 - z, z - .176)))
    tail = [(-.185, .07, .032), (-.215, -.04, .030), (-.17, -.135, .028), (-.075, -.185, .026), (.02, -.205, .024)]
    f = union(ell(-.02, .035, .088, .165, .125, .092), ell(-.105, .0, .082, .105, .115, .090), ell(.085, -.005, .078, .090, .095, .078), cap((.09, -.05, .09), hc, .060, .050), head, ear(-1), ear(1), *[cap(a_, b_, .030, .028) for a_, b_ in zip(tail[:-1], tail[1:])],
              cap((.12, -.09, .024), (.150, -.225, .022), .028, .025), cap((.06, -.09, .024), (.075, -.235, .022), .028, .025), ell(-.06, -.09, .04, .12, .09, .05))
    def col(P):
        x, y, z = P.T; th = np.arctan2(y - .03, x + .02); r = np.hypot(x + .02, y - .03); st = np.sin(th * 11 + 2.2 * np.sin(r * 30) + z * 14) > .35; o = np.where((st & (z > .05))[:, None], D, G); dx, dy = x - hc[0], y - hc[1]; hd = (np.hypot(dx, dy) < .074) & (z > .045)
        o = np.where(hd[:, None], G, o); o = np.where((hd & (np.abs(np.abs(dx) - .018) < .006) & (z > .108) & (dy < .02))[:, None], D, o); o = np.where((hd & (np.abs(dx) < .005) & (z > .118))[:, None], D, o); o = np.where((hd & (np.abs(dx) > .050) & (np.abs(z - .085) < .006))[:, None], D, o)
        o = np.where((hd & (dy < -.036) & (z < .078))[:, None], W, o); d = np.min([np.hypot(x - q[0], y - q[1]) for q in tail], 0); tl = (z < .062) & ((y < -.125) & (x < .045) | (x < -.18)); o = np.where((tl & (np.sin(th * 26) > .35))[:, None], D, o); o = np.where(((z < .055) & (y < -.195) & (x > .045))[:, None], W, o); return o
    vox(p, f, (-.26, -.27, 0), (.19, .18, .19), .0086, "fur", merge=.30, col=col, var=.09, gap=.03, jrot=.05, bevel=.28)
    for s in (-1, 1):
        for k in range(3): p.add(hc + (s * (.020 + k * .0062), -.0575 + k * .003, .010 - (k == 1) * .0035), (.0065, .006, .0042), "fur", (.045, .015, .008), euler(0, 0, s * .3), .0012, var=0)
    p.add(hc + (0, -.069, -.010), (.013, .007, .008), "fur", (.55, .16, .13), bevel=.002, var=0)
    return p.xform(rz(a), t, 1.12)

def things(g):
    p = Pile()
    # ---- bed
    bx0, bx1, by0, by1 = -2.17, -1.12, -1.0, 1.16
    for x in (bx0 + .05, bx1 - .05):
        rod(p, (x, by1 - .05, 0), (x, by1 - .05, 1.02), .09, "walnut", (1.5, 1.4, 1.3), .25, .5); rod(p, (x, by0 + .05, 0), (x, by0 + .05, .62), .09, "walnut", (1.5, 1.4, 1.3), .25, .4); rod(p, (x, by0, .30), (x, by1, .30), .06, "walnut", (1.4, 1.3, 1.2), .3, .7, h=.16)
    for z in (.62, .78, .93): rod(p, (bx0 + .06, by1 - .05, z), (bx1 - .06, by1 - .05, z), .05, "walnut", (1.5, 1.4, 1.3), .2, .5, h=.12)
    for z in (.36, .52): rod(p, (bx0 + .06, by0 + .05, z), (bx1 - .06, by0 + .05, z), .05, "walnut", (1.5, 1.4, 1.3), .2, .5, h=.12)
    p.add(((bx0 + bx1) / 2, (by0 + by1) / 2, .43), (bx1 - bx0 - .12, by1 - by0 - .2, .16), "linen", (.75, .68, .56), bevel=.05)
    pal = [(.46, .060, .030), (.05, .115, .20), (.78, .64, .42), (.68, .34, .045), (.17, .23, .10), (.70, .56, .38), (.40, .075, .04), (.09, .19, .26)]; c = .079
    def hq(x, y): return .535 + .040 * np.exp(-((x + 1.65) / .42) ** 2) + .020 * np.sin(x * 9 + y * 4) + .014 * np.sin(y * 13 + x * 5)
    xs = np.arange(bx0 + .05, bx1 + .36, c); ys = np.arange(by0 + .02, .66, c)
    for i, _ in enumerate(xs):
        for j, y in enumerate(ys):
            s = bx0 + .06 + i * c; edge = bx1 - .03; r = .06; t = s - edge
            if t < 0: q, a = np.array([s, y + .04, hq(s, y)]), 0.
            elif t < r * pi / 2: a = t / r; q = np.array([edge + r * sin(a), y + .05, hq(edge, y) - r * (1 - cos(a))])
            else: a = pi / 2; q = np.array([edge + r + .012 * np.sin(y * 15), y + .05, hq(edge, y) - r - (t - r * pi / 2)])
            u, v = i // 3, j // 3; k = pal[int(np.abs(np.sin(u * 12.9 + v * 78.2) * 43758.5) % 1 * 8) % 8 if (u + v) % 2 or (u + 2 * v) % 3 else (2, 5)[(u // 2 + v // 2) % 2]]
            p.add(q, (c - .001 - .004 * (i % 2), c - .001 - .004 * (j % 2), .040), "linen", k, euler(0, a, 0) @ euler(R.normal(0, .03), R.normal(0, .03), 0), .017, var=.08, jit=.0015)
    for i in range(len(xs)): 
        s = bx0 + .06 + i * c
        for k in range(2):
            if s < bx1 + .02: p.add((s, .70 + k * .05, hq(min(s, bx1), .68) + .03 - k * .008), (c - .003, .085, .045), "linen", (.82, .76, .64), euler(R.normal(0, .04), 0, 0), .018, var=.04)      # turned-back sheet
    for cx, a in ((-1.92, .06), (-1.42, -.08)): vox(p, lambda x, y, z: (np.abs(x / .23) ** 3.2 + np.abs(y / .15) ** 3.2 + np.abs(z / (.075 + .02 * np.cos(x * 9))) ** 2.2) - 1, (-.24, -.16, -.10), (.24, .16, .10), .024, "linen", (.86, .80, .68), M=rz(a) @ euler(.35, 0, 0), t=(cx, .96, .60), merge=.5, var=.04, jrot=.05, bevel=.36, gap=.02)
    # ---- rug: rings of small wool blocks, and the cat asleep on it
    rc = np.array([-.42, .72]); rp = [(.30, .05, .035), (.66, .54, .38), (.055, .09, .16), (.66, .54, .38), (.42, .20, .05)]
    for i, r in enumerate(np.arange(.03, .80, .036)):
        n = max(3, int(2 * pi * r / .058)); a = np.arange(n) * 2 * pi / n + R.random(); k = rp[0 if i % 7 < 3 else 1 if i % 7 == 3 else 2 if i % 7 < 6 else 4]; o = np.array([1.18, .92])
        p.add(np.c_[rc[0] + r * o[0] * np.cos(a), rc[1] + r * o[1] * np.sin(a), np.full(n, .008)], (.034, 2 * pi * r / n * 1.02 * 1.05 - .002, .018), "hess", k, rz(np.arctan2(np.sin(a) * o[0], np.cos(a) * o[1])), .007, 1, var=.13, jit=.001, jrot=.02)
    p.join(cat((.06, .86, .018), -.22))
    # ---- workbench on the right wall
    x0, x1, y0, y1, zt = 1.56, 2.2, -1.5, 1.08, .86; x = x0
    while x < x1 - .02:
        w = min(R.uniform(.09, .14), x1 - x)
        for y, l in run(y1 - y0, .3, .9): p.add((x + w / 2, y0 + y, zt - .035 + R.normal(0, .001)), (w, l, .07), "teak", KOA[R.integers(4)], None, .006, 1, var=.10, gap=.003)
        x += w
    for y in (y0 + .1, -.2, y1 - .1): rod(p, (x0 + .08, y, 0), (x0 + .08, y, zt - .07), .09, "walnut", (1.3, 1.2, 1.1), .2, .5); rod(p, (x0 + .05, y, .22), (x1, y, .22), .06, "walnut", (1.3, 1.2, 1.1), .2, .5)
    rod(p, (x0 + .05, y0, zt - .13), (x0 + .05, y1, zt - .13), .04, "walnut", (1.5, 1.4, 1.2), .3, .8, h=.11)
    for x in np.arange(x0 + .09, x1, .14): rod(p, (x, y0, .265), (x, y1, .265), .13, "teak", (.7, .62, .55), .4, .9, h=.03)
    for cx, cy, w, d, h, a in ((1.86, .62, .36, .44, .28, .05), (1.88, -.02, .34, .36, .22, -.06), (1.85, -.75, .38, .5, .30, .03)):                                                        # crates below
        for k in range(3):
            zz = .285 + h * (k + .5) / 3
            for s in (-1, 1): q = Pile(); rod(q, (-w / 2, s * d / 2, 0), (w / 2, s * d / 2, 0), .016, "teak", (.95, .85, .7), .12, .3, h=h / 3 - .012); rod(q, (s * w / 2, -d / 2, 0), (s * w / 2, d / 2, 0), .016, "teak", (.95, .85, .7), .12, .3, h=h / 3 - .012); p.join(q.xform(rz(a), (cx, cy, zz)))
        n = 9; p.add(np.c_[cx + R.uniform(-.12, .12, n), cy + R.uniform(-.16, .16, n), .30 + h + R.uniform(-.05, .02, n)], R.uniform(.05, .13, (n, 3)), "koa", rot=euler(*R.uniform(-.5, .5, (3, n))), bevel=.006, var=.3)
    # ---- Nathan's things
    st = np.array([1.80, .30, zt]); rod(p, st + (-.085, -.05, .055), st + (-.085, .05, .055), .016, "teak", (1.2, 1.1, .9)); rod(p, st + (.11, -.04, .075), st + (.11, .04, .075), .016, "teak", (1.2, 1.1, .9))
    for x, h in ((-.085, .05), (.11, .07)):
        for y in (-.04, .04): rod(p, st + (x, y, 0), st + (x, y, h), .014, "teak", (1.2, 1.1, .9))
    PL = rz(.42); p.join(plane(PL, st + (0, 0, .145), 1.18))
    p.join(rover(rz(.62), (1.82, -.42, zt), 1.02)); p.join(drone(rz(.5), (1.93, .86, zt + .0), .98))
    for i, (dx, dy, a) in enumerate(((-.17, .12, .2), (-.15, .17, -.1), (-.19, .21, .35))): p.add(st + (dx, dy, .006), (.06, .005, .014), "teak", (1.5, 1.35, 1.05), rz(a), .001)                      # spare ribs
    q = Pile(); q.add((0, 0, .0012), (.40, .55, .0016), "linen", (.84, .80, .68), bevel=.0004, var=0)                                                                                          # plan sheet
    for a, b in (((-.12, -.2), (-.12, .2)), ((-.06, -.2), (-.06, .2)), ((.02, -.2), (.02, .2)), ((-.12, -.2), (.02, -.2)), ((-.12, .2), (.02, .2)), ((-.12, -.1), (.02, -.1)), ((-.12, 0), (.02, 0)), ((-.12, .1), (.02, .1)), ((.06, -.02), (.17, -.02)), ((.06, .02), (.17, .02)), ((.06, -.02), (.06, .02)), ((.17, -.02), (.17, .02))):
        m = (np.array(a) + b) / 2; d = np.array(b) - a; q.add((*m, .0024), (abs(d[0]) + .0016, abs(d[1]) + .0016, .0006), "matte", (.06, .12, .24), bevel=.0001, var=0)
    p.join(q.xform(rz(.12), (1.76, .24, zt)))
    def tool(kind, M, t):
        q = Pile()
        if kind == "driver": rod(q, (0, 0, 0), (.075, 0, 0), .022, "paint", ORANGE, .02, .03, bevel=.006); rod(q, (.075, 0, 0), (.17, 0, 0), .007, "steel", (.6, .58, .55), .05, .08)
        if kind == "hammer": rod(q, (0, 0, 0), (.24, 0, 0), .024, "koa", (1.3, 1.1, .85), .05, .1, bevel=.006); q.add((.25, 0, 0), (.032, .10, .032), "steel", (.32, .31, .30), bevel=.006); q.add((.25, .062, 0), (.03, .03, .036), "steel", (.45, .43, .41), bevel=.006)
        if kind == "saw":
            for i in range(9): q.add((.05 + i * .032, 0, .0), (.031, .085 - .005 * i, .003), "steel", (.52, .5, .47), bevel=.0008)
            for a, b in (((0, -.04), (0, .05)), ((-.05, -.05), (-.05, .04)), ((-.05, .04), (.0, .05)), ((-.05, -.05), (.0, -.04))): rod(q, (*a, 0), (*b, 0), .022, "koared", (1.2, 1, .9), .02, .04, bevel=.005)
        if kind == "wrench": rod(q, (0, 0, 0), (.15, 0, 0), .017, "steel", (.5, .48, .45), .04, .07, h=.007); q.add((.165, .012, 0), (.03, .012, .008), "steel", (.5, .48, .45), rz(.4), .002); q.add((.165, -.012, 0), (.03, .012, .008), "steel", (.5, .48, .45), rz(-.4), .002); q.add((-.01, 0, 0), (.03, .03, .007), "steel", (.5, .48, .45), rz(.78), .002)
        if kind == "plier":
            for s in (-1, 1): rod(q, (0, s * .022, 0), (.09, s * .004, 0), .013, "paint", (.5, .04, .03), .03, .05); rod(q, (.09, s * .006, 0), (.15, s * .003, 0), .010, "steel", (.5, .48, .45), .03, .05)
        p.join(q.xform(M, t))
    tool("driver", rz(2.2), (1.70, .06, zt + .012)); tool("plier", rz(1.1), (1.66, -.12, zt + .008)); tool("wrench", rz(-.6), (1.68, -.70, zt + .005)); tool("hammer", rz(1.75), (1.72, -1.15, zt + .014))
    wa = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float).T; V = lambda a: np.array([[0, 0, -1.], [1, 0, 0], [0, -1, 0]]) @ rz(a)                                                      # tool wall: local x,y on the wall plane
    for i, z in enumerate(np.arange(1.24, 1.86, .10)): rod(p, (2.185, .26, z), (2.185, 1.12, z), .02, "teak", (.8, .7, .6), .2, .5, h=.09)
    tool("saw", V(0.0), (2.155, .44, 1.70)); tool("hammer", V(pi / 2 * 1.0), (2.155, .92, 1.40)); tool("wrench", V(pi / 2), (2.155, .74, 1.36)); tool("plier", V(pi / 2), (2.155, .60, 1.34)); tool("driver", V(-pi / 2), (2.155, .46, 1.52)); tool("driver", V(-pi / 2), (2.155, .52, 1.52))
    vox(p, minus(cyl(0, 0, .034, 0, .10), cyl(0, 0, .024, .01, .2)), (-.04, -.04, 0), (.04, .04, .10), .0115, "brass", (.55, .35, .14), t=(2.08, -.02, zt))                                      # pencils
    for i in range(6): a = i * 1.05; rod(p, (2.08 + .010 * cos(a), -.02 + .010 * sin(a), zt + .02), (2.08 + .034 * cos(a), -.02 + .034 * sin(a), zt + .16 + .012 * i), .007, "paint", [ORANGE, (.06, .12, .25), (.7, .5, .08)][i % 3], .05, .09)
    vox(p, union(minus(cyl(0, 0, .042, 0, .092), cyl(0, 0, .032, .012, .2)), cap((.04, 0, .07), (.066, 0, .062), .008), cap((.066, 0, .062), (.064, 0, .03), .008), cap((.064, 0, .03), (.04, 0, .022), .008)), (-.05, -.05, 0), (.08, .05, .095), .0092, "paint", (.12, .20, .24), M=rz(2.4), t=(1.66, .66, zt), var=.1)     # mug
    p.add((1.66, .66, zt + .075), (.052, .052, .004), "matte", (.05, .02, .01), bevel=.001)
    vox(p, union(cyl(0, 0, .034, 0, .008), cyl(0, 0, .034, .052, .060), cyl(0, 0, .024, 0, .06)), (-.036, -.036, 0), (.036, .036, .062), .0082, "brass", (.72, .28, .12), M=euler(pi / 2, 0, .4), t=(1.67, -.30, zt + .034))    # copper wire
    n = 26; p.add(np.c_[R.uniform(1.62, 1.75, n), R.uniform(-1.0, .9, n), np.full(n, zt + .003)], (.010, .006, .005), "steel", (.55, .5, .42), rz(R.random(n) * 6), .0015); n = 60; p.add(np.c_[R.uniform(1.6, 1.95, n), R.uniform(-.1, .75, n), np.full(n, zt + .002)], (.016, .007, .003), "teak", (1.6, 1.4, 1.1), rz(R.random(n) * 6), .001, var=.2)
    lamp(p, g, (2.05, .555, zt), 1.12, 30)
    # ---- mantel, map, shelves
    lamp(p, g, (-1.42, 1.80, 1.235), 1.1, 24)
    mw, mh, mx, mz = .80, .551, -.75, 1.745; me = bpy.data.meshes.new("map"); me.from_pydata([(mx - mw / 2, 1.925, mz - mh / 2), (mx + mw / 2, 1.925, mz - mh / 2), (mx + mw / 2, 1.925, mz + mh / 2), (mx - mw / 2, 1.925, mz + mh / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name="UVMap")
    for i, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = v
    me.materials.append(M("map")); bpy.context.scene.collection.objects.link(bpy.data.objects.new("map", me))
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): rod(p, (mx + a[0] * (mw / 2 + .012), 1.918, mz + a[1] * (mh / 2 + .012)), (mx + b[0] * (mw / 2 + .012), 1.918, mz + b[1] * (mh / 2 + .012)), .030, "koared", (1.25, 1.05, .85), .1, .25, up=(0, 1, 0), h=.034)
    for i, (w, h, c) in enumerate(((.035, .17, (.30, .07, .04)), (.028, .19, (.08, .12, .16)), (.04, .16, (.35, .22, .07)), (.03, .18, (.10, .13, .07)))): book(p, (-.16 + sum((.036, .036, .044, .04)[:i]), 1.80, 1.235 + h / 2), (w, .12, h), c)
    vox(p, minus(ell(0, 0, .045, .05, .05, .05), cyl(0, 0, .034, .05, .2)), (-.055, -.055, 0), (.055, .055, .09), .011, "matte", (.38, .18, .09), t=(-1.14, 1.80, 1.235)); n = 46; a = R.random(n) * 6.3; r = R.random(n); p.add(np.c_[-1.14 + .06 * r * np.cos(a), 1.80 + .06 * r * np.sin(a), 1.32 + .09 * R.random(n)], (.030, .012, .003), "leaf", (.07, .12, .03), euler(R.normal(0, .5, n), R.normal(-.5, .4, n), a), .001, var=.3)
    for i, z in enumerate((.92, 1.34, 1.74)):
        rod(p, (-2.2, 2.24, z), (-1.66, 2.24, z), .26, "walnut", (1.5, 1.35, 1.2), .25, .5, h=.032)
        for x in (-2.08, -1.74): p.add((x, 2.30, z - .05), (.03, .16, .07), "walnut", (1.4, 1.3, 1.2), bevel=.006)
    x = -2.17
    for w, h, c in ((.04, .23, (.28, .06, .035)), (.03, .21, (.07, .11, .15)), (.045, .25, (.33, .20, .06)), (.032, .22, (.09, .12, .07)), (.038, .24, (.20, .05, .05)), (.03, .2, (.45, .33, .18))): book(p, (x + w / 2, 2.22, .938 + h / 2), (w, .16, h), c); x += w + .002
    jar(p, g, (-1.84, 2.24, .937), .045, .12, .7, (.55, .33, .10)); jar(p, g, (-1.73, 2.22, .937), .036, .09, .8, (.30, .07, .03)); jar(p, g, (-2.10, 2.24, 1.357), .05, .14, .6, (.62, .52, .34)); jar(p, g, (-1.97, 2.24, 1.357), .042, .11, .8, (.10, .14, .05)); jar(p, g, (-1.76, 2.22, 1.357), .048, .13, .5, (.40, .20, .07))
    x = -1.98
    for w, h, c in ((.05, .20, (.12, .16, .2)), (.035, .22, (.4, .12, .05)), (.04, .19, (.2, .16, .1))): book(p, (x + w / 2, 2.22, 1.757 + h / 2), (w, .15, h), c); x += w + .002
    vox(p, ell(0, 0, .07, .075, .075, .07), (-.08, -.08, 0), (.08, .08, .14), .014, "hess", (.7, .5, .3), t=(-2.09, 2.23, 1.757), merge=.4)
    # firewood under the shelves
    for r in range(5):
        for i in range(5 - r % 2):
            q = np.array([-2.10 + i * .105 + (r % 2) * .05, 0, .06 + r * .098]); rod(p, q + (0, 1.92 + R.normal(0, .02), 0), q + (0, 2.34, 0), .09, "bark", (.75, .6, .48), .5, 1, bevel=.022, jrot=.05); p.add(q + (0, 1.915 + R.normal(0, .01), 0), (.074, .02, .074), "teak", (1.3, 1.1, .8), rz(0), .018, 0, var=.15)
    # ---- kettle on the hearth stone, boots, coat, stool
    CU = (.62, .25, .10); q = Pile(); vox(q, union(ell(0, 0, .072, .095, .095, .072), cyl(0, 0, .072, 0, .03), cyl(0, 0, .048, .135, .152), cyl(0, 0, .012, .152, .172), cap((.07, 0, .07), (.155, 0, .135), .020, .012)), (-.1, -.1, 0), (.18, .1, .18), .0118, "brass", CU, merge=.4, var=.09, gap=.035)
    A = np.linspace(-1.15, 1.15, 9); H_ = np.c_[.085 * np.sin(A), 0 * A, .135 + .115 * np.cos(A) ** .7]
    for a, b in zip(H_[:-1], H_[1:]): rod(q, a, b, .013, "iron", (.05, .045, .04), hi=9)
    p.join(q.xform(rz(2.5), (-.13, 1.58, .068), 1.12))
    for i, (x, y, a) in enumerate(((1.60, 2.12, -1.9), (1.79, 2.16, -1.62))): vox(p, minus(union(cyl(-.045, 0, .052, .0, .26), lambda x, y, z: np.maximum((np.abs((x - .045) / .125) ** 2.6 + np.abs(y / .049) ** 2.6 + np.abs((z - .03) / .062) ** 2.6) - 1, -z)), cyl(-.045, 0, .040, .16, .3)), (-.1, -.06, 0), (.18, .06, .265), .0135, "leather", merge=.55, col=lambda P: np.where(P[:, 2:] < .022, (.035, .025, .02), (.42, .22, .11)), M=rz(a), t=(x, y, .0), var=.08, gap=.03, jrot=.02)
    rod(p, (1.46, 2.37, 1.72), (2.14, 2.37, 1.72), .03, "walnut", (1.5, 1.4, 1.2), .2, .4, h=.09)
    for x in (1.56, 1.76, 1.96): rod(p, (x, 2.36, 1.72), (x, 2.29, 1.74), .016, "brass", (.7, .45, .17), hi=9)
    vox(p, lambda x, y, z: np.maximum(np.hypot(x / (.11 + .10 * (1 - (z + .7) / .7)), y / (.055 + .02 * np.sin(x * 30))) - 1, np.maximum(-z - .70, z)), (-.24, -.09, -.72), (.24, .09, .0), .026, "hess", (.17, .20, .15), t=(1.77, 2.26, 1.70), merge=.6, var=.1, jrot=.05, bevel=.3, gap=.02)
    vox(p, union(lambda x, y, z: np.maximum(np.hypot(x, y) - .15, np.abs(z) - .010), lambda x, y, z: np.maximum(np.hypot(x, y) - .078, np.maximum(-z, z - .08))), (-.16, -.16, -.02), (.16, .16, .09), .0125, "hess", (.72, .52, .28), M=euler(1.25, 0, .1), t=(1.97, 2.24, 1.78), merge=.5, var=.1)                       # straw hat
    for a in (0.4, 2.5, 4.6): rod(p, (-1.02 + .11 * cos(a), 1.10 + .11 * sin(a), 0), (-1.02 + .07 * cos(a), 1.10 + .07 * sin(a), .36), .032, "walnut", (1.5, 1.4, 1.2), .12, .2)
    vox(p, cyl(0, 0, .15, 0, .04), (-.16, -.16, 0), (.16, .16, .042), .036, "koared", (1.1, 1, .9), t=(-1.02, 1.10, .36), merge=.7, bevel=.2); vox(p, minus(cyl(0, 0, .038, 0, .08), cyl(0, 0, .029, .01, .2)), (-.045, -.045, 0), (.045, .045, .085), .009, "paint", (.70, .62, .48), t=(-1.05, 1.08, .402), var=.08)
    # a coil of rope and a satchel by the bench, books by the bed
    for k in range(4):
        n = 26; a = np.arange(n) * 2 * pi / n + k; p.add(np.c_[2.02 + .10 * np.cos(a), 1.72 + .10 * np.sin(a), np.full(n, .02 + k * .026)], (.024, .028, .024), "hess", (.62, .46, .28), rz(a), .008, 1, var=.1)
    book(p, (-.98, .86, .03), (.05, .16, .22), (.33, .10, .05), euler(0, pi / 2, .3)); book(p, (-.97, .85, .078), (.04, .15, .20), (.07, .12, .17), euler(0, pi / 2, .55))
    p.build("things")

def build_house():
    g = shell(); d = door(); hearth(); things(g); g.build("glass"); return d
