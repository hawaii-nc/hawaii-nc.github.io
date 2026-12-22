"""Everything outside the door: the valley in blocks of mixed size, its plants, water, and the places in it."""
from kit import *; import land as L, json
RW = np.random.default_rng(21)
VIEW = dict(c=(0., 14.), az=0., half=52., near=46.)       # what has to be built: a wedge from c, plus everything within `near`

def in_view(x, y, pad=0.):
    v = VIEW; dx, dy = x - v["c"][0], y - v["c"][1]; r = np.hypot(dx, dy); a = np.degrees(np.arctan2(dx, dy)) - v["az"]; a = (a + 180) % 360 - 180; return (r < v["near"] + pad) | (np.abs(a) < v["half"] + pad / np.maximum(r, 1) * 57)
def H(x, y):
    """ground with the terraces, ruin floor and garden cut in"""
    z = L.H(x, y); ins, _, lv, e = L.loi(x, y); z = np.where(ins, np.where(e < .55, lv + .26 + .05 * np.sin(x * 3), lv - .22), z); z = np.where(L.dist(L.PATH, x, y) < 1.0, z - .04, z); return z

def cells():
    """a quadtree that gets finer towards the viewer, and splits at random so no two neighbours match"""
    c = 16.; g = np.arange(-1600, 1600, c) + c / 2; X, Y = np.meshgrid(g, np.arange(-128, 2400, c) + c / 2); P = np.c_[X.ravel(), Y.ravel()]; out = []; cx, cy = VIEW["c"]
    lim = {16.: 1150, 8.: 470, 4.: 175, 2.: 74, 1.: 40, .5: 16., .25: 7.5}
    while c >= .125:
        P = P[in_view(P[:, 0], P[:, 1], c)]; z = L.H(P[:, 0], P[:, 1], False); P = P[(z > L.SEA - 3)] if c >= 8 else P[z > L.SEA - 1.6]
        if c == .125: out.append(np.c_[P, np.full(len(P), c)]); break
        r = np.hypot(P[:, 0] - cx, P[:, 1] - cy) * RW.uniform(.86, 1.16, len(P)); s = (r < lim[c]) | (RW.random(len(P)) < (.16 if c > .5 else .10)); ins = L.loi(P[:, 0], P[:, 1])[0]; ds = L.dist(L.STREAM, P[:, 0], P[:, 1])
        s |= (c > .5) & ins & (r < 110); s |= (c > .5) & (ds < 5 + c) & (r < 70); s |= (c > 1.) & (ds < 6 + c) & (r < 220)
        for f in L.FALLS: g, t = L.gully(f, P[:, 0], P[:, 1]); s |= (c > 2.) & (np.abs(g) < 12 + c) & (np.abs(t) < 20 + c)
        if c in (8., 4.): e = c * .6; x, y = P.T; sl = np.maximum(np.abs(L.H(x + e, y, False) - L.H(x - e, y, False)), np.abs(L.H(x, y + e, False) - L.H(x, y - e, False))) / (2 * e); s |= (sl > .95) & (np.hypot(x - cx, y - cy) < 400) & (np.abs(x) > 34)
        out.append(np.c_[P[~s], np.full((~s).sum(), c)]); Q = P[s]; c /= 2; P = np.concatenate([Q + np.array(o) * c / 2 for o in ((-1, -1), (1, -1), (-1, 1), (1, 1))])
    return np.vstack(out)

GREEN = dict(moss=np.array([.105, .125, .032]), grass=np.array([.165, .165, .048]), deep=np.array([.040, .070, .026]), gold=np.array([.24, .195, .062]), soil=np.array([.11, .072, .045]), rock=np.array([.105, .090, .078]), sand=np.array([.52, .42, .29]))
def cover(x, y, z, slope):
    G = GREEN; a, b = L.fbm(x / 23., y / 23., 4, 31)[:, None], L.fbm(x / 6., y / 6., 3, 32)[:, None]; m = lambda f, p, q: p * (1 - f) + q * f
    c = m(L.sm(.35, .65, a), G["moss"], G["grass"]); c = m(L.sm(.55, .8, b) * .5, c, G["gold"]); st = L.sm(.7, 1.8, slope)[:, None]; k = m(L.sm(.30, .62, a), G["deep"], G["moss"] * .85); c = m(st, c, k); c = m(L.sm(1.7, 3.6, slope)[:, None] * L.sm(.50, .70, b), c, G["rock"])
    c = m(L.sm(L.SEA + 3.2, L.SEA + 1.4, z)[:, None], c, G["sand"]); d = L.dist(L.PATH, x, y); c = m(L.sm(1.35, .75, d)[:, None], c, G["soil"] * 1.7); c = m(L.sm(5.5, 3.2, L.dist(L.STREAM, x, y))[:, None] * (z < 6)[:, None], c, G["rock"] * .8); return c

def terrain(coll=None):
    Q = cells(); x, y, c = Q.T; z = H(x, y); o = c * .9; nb = np.stack([H(x + o, y), H(x - o, y), H(x, y + o), H(x, y - o)]); slope = (nb.max(0) - nb.min(0)) / (2 * o); bot = np.minimum(nb.min(0), z) - c * .4; tint = cover(x, y, z, slope)
    p = Pile(1); top = z + RW.normal(0, .05, len(z)) * c; h = np.minimum(top - bot, 60)
    steep = (slope > .9) & (c < 4.1) & (z > 0); seg = np.maximum(1, np.round(h / (c * np.where(steep, RW.uniform(.6, 1.7, len(c)), RW.uniform(1.6, 3.6, len(c)))))).astype(int); gn = np.c_[nb[1] - nb[0], nb[3] - nb[2]]; gn /= np.linalg.norm(gn, axis=1, keepdims=True) + 1e-6; SIDE = []; print("terrain cells", len(x), "blocks", seg.sum())
    for k in range(seg.max()):
        i = np.where(seg > k)[0]; n = seg[i]; sh = h[i] / n; f = RW.uniform(-.18, .18, len(i)) * (k > 0) * sh; zc = top[i] - sh * (k + .5) + f; j = (.07 * c[i] * (slope[i] > .9))[:, None] * RW.normal(0, 1, (len(i), 2)); sz = c[i] * RW.uniform(.93, 1.03, len(i)) * (1 + .22 * (k > 0) * RW.random(len(i)))
        fl = (slope[i] < .8) & (z[i] > L.SEA + .3); big = np.where(fl, RW.uniform(1.05, 1.62, len(i)), 1.); yaw = np.where(fl, RW.uniform(-.8, .8, len(i)), RW.normal(0, .06, len(i))); tl = np.where(fl, .055, .03); zc = zc + np.where(fl, RW.normal(0, .055, len(i)) * c[i], 0)
        t_ = tint[i].copy(); q = steep[i]
        if q.any():      # the cliff face: moss and ferns hang in vertical streaks, bare rock shows between them
            ii, zq = i[q], zc[q]; al = x[ii] * .55 + y[ii]; st = L.fbm(al / 4.6, zq / 52. + x[ii] / 40, 3, 93); mo = L.fbm(al / 13., zq / 11., 3, 94)[:, None]; w = L.sm(.50, .66, st)[:, None] * .8; g_ = (np.array([.050, .085, .024]) * (1 - mo) + np.array([.125, .150, .040]) * mo) * 1.15; t_[q] = g_ * (1 - w) + np.array([.082, .070, .056]) * w; out_ = RW.uniform(-.05, .34, q.sum()) * c[ii]; j[q] += gn[ii] * out_[:, None]; sz[q] *= RW.uniform(1., 1.3, q.sum())
            r_ = RW.random(q.sum()) < .72 * (1 - w[:, 0]); SIDE.append(np.c_[x[ii] + gn[ii, 0] * (.5 * c[ii] + out_), y[ii] + gn[ii, 1] * (.5 * c[ii] + out_), zq + RW.uniform(-.4, .5, len(ii)) * sh[q], c[ii]][r_])
        p.add(np.c_[x[i] + j[:, 0] + fl * RW.normal(0, .16, len(i)) * c[i], y[i] + j[:, 1] + fl * RW.normal(0, .16, len(i)) * c[i], zc], np.c_[sz * big, c[i] * RW.uniform(.9, 1.05, len(i)) * np.where(fl, RW.uniform(.8, 1.35, len(i)), 1), sh * 1.02], "land", t_, rz(yaw) @ euler(RW.normal(0, 1, len(i)) * tl, RW.normal(0, 1, len(i)) * tl, 0), np.where(fl, np.minimum(.16 * c[i], .3), np.minimum(.11 * c[i], .22)), 2, var=.17)
    global CLIFFTOP, CLIFFSIDE; CLIFFSIDE = np.vstack(SIDE); k = (slope > .9) & (z > 2) & (c <= 4.1); CLIFFTOP = np.c_[x[k], y[k], top[k], c[k], slope[k]]; return p.build("terrain", coll), Q

# ---------------------------------------------------------------- plants
def proto(coll, name, p): o = p.build(name, coll); return o
def leafball(p, c, r, n, s, tint=(1, 1, 1), flat=.75, inner=.55, mat="ileaf", var=.22, up=.25):
    """a cloud of leaf blocks, denser at the skin, turned every way"""
    d = R.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d[:, 2] = np.where(d[:, 2] < -.35, -d[:, 2], d[:, 2]); q = (R.uniform(inner ** 3, 1, n)) ** (1 / 3); w = 1 + .22 * np.sin(d[:, 0] * 5 + c[0]) * np.sin(d[:, 1] * 6 + c[1] * 2) + .15 * np.sin(d[:, 2] * 9)
    P = np.asarray(c) + d * (q * w)[:, None] * np.array([r, r, r * flat]); t = np.asarray(tint) * (.55 + .55 * q[:, None]) * (1 + up * d[:, 2:]); sz = s * R.uniform(.6, 1.4, (n, 1)) * np.array([1.25, .95, .34]); p.add(P, sz, mat, t, basis(d) @ euler(R.normal(0, .6, n), pi / 2 + R.normal(0, .5, n), R.random(n) * 6), s * .09, None, var=var)
def bough(p, a, b, w, n=5, bend=.2):
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n + 1)[:, None]; m = a + (b - a) * t + np.sin(t * pi) * R.normal(0, bend, 3) * np.linalg.norm(b - a) * .5
    for i in range(n): rod(p, m[i], m[i + 1] + (m[i + 1] - m[i]) * .06, w * (1 - .55 * i / n), "bark", (.6, .5, .42), .1, .5, var=.14, jrot=.03, bevel=w * .16)
    return m
def plants():
    """prototype plants, each a pile of small blocks. Sizes in metres at scale 1"""
    C = {}
    def group(name, make, n):
        c = bpy.data.collections.new(name); 
        for i in range(n): p = Pile(2 if name == "rock" else 1); make(p, i); p.build(f"{name}{i}", c)
        C[name] = c
    def broad(p, i):                                            # spreading rain tree / kukui
        hT = R.uniform(2.6, 3.6); m = bough(p, (0, 0, -.3), (R.normal(0, .3), R.normal(0, .3), hT), .34, 6); K = 6 + i % 3
        for k in range(K): a = k * 6.283 / K + R.random(); r = R.uniform(1.3, 2.3); e = m[-1] + (r * cos(a), r * sin(a), R.uniform(.5, 1.4)); bough(p, m[-2 - k % 2], e, .16, 4); leafball(p, e + (0, 0, .25), R.uniform(1.15, 1.6), 330, .20, (1, 1, 1) if k % 2 else (.86, .92, .9), .62)
        leafball(p, m[-1] + (0, 0, 1.7), 1.5, 380, .20, (1.08, 1.05, 1), .6)
    def tall(p, i):                                             # slim forest tree
        hT = R.uniform(4.5, 6.5); m = bough(p, (0, 0, -.3), (R.normal(0, .3), R.normal(0, .3), hT), .26, 8, .08)
        for k in range(5): z = hT * (.55 + .11 * k); a = k * 2.4 + i; leafball(p, (m[5][0] + .65 * cos(a), m[5][1] + .65 * sin(a), z + .3), 1.15 - .10 * k, 230, .18, (.9 + .05 * k,) * 3, .7)
    def far(p, i): leafball(p, (0, 0, 1.4), 1.9, 210, .52, (1, 1, 1), .82, .7); leafball(p, (R.normal(0, .8), R.normal(0, .8), 2.6), 1.25, 120, .48, (1.1, 1.08, 1), .8, .7)
    def shrub(p, i): leafball(p, (0, 0, .30), .72, 190, .15, (1, 1, 1), .72, .5); leafball(p, (R.normal(0, .4), R.normal(0, .4), .45), .45, 90, .13, (1.12, 1.1, 1), .8, .5)
    def palm(p, i):
        hT = R.uniform(6, 8.5); lean = R.uniform(.8, 2.); ang = R.random() * 6.28; q = lambda t: np.array([cos(ang) * lean * t ** 1.8, sin(ang) * lean * t ** 1.8, hT * t]); N = 26
        for k in range(N): a, b = q(k / N), q((k + 1) / N); rod(p, a, b, .22 - .09 * k / N + .02 * (k % 2), "bark", (.95, .85, .75), 1, 2, var=.10, jrot=.03, bevel=.03)
        top = q(1.)
        for k in range(17):
            a = k * 2.4 + R.normal(0, .1); el = np.interp(k, [0, 16], [1.3, -.25]); LL = R.uniform(2.7, 3.4); prev = top.copy(); d = np.array([cos(a) * cos(el), sin(a) * cos(el), sin(el)]); side = np.array([-sin(a), cos(a), 0]); M_ = 14
            for j in range(M_):
                d = d + np.array([0, 0, -.060 - .011 * j]); d /= np.linalg.norm(d); nx = prev + d * LL / M_; rod(p, prev, nx, .035 * (1 - .6 * j / M_), "ileaf", (1.3, 1.15, .6), 1, 2, var=.05)
                l = .74 * np.sin(pi * (j + 1.6) / (M_ + 2)) ** .7
                for s in (-1, 1):
                    for e in (0, .33, .67): v = side * s * .86 + d * .42 + np.array([0, 0, -.22]); v /= np.linalg.norm(v); p.add(prev + (nx - prev) * e + v * l / 2, (l, .062, .014), "ileaf", (1, 1, 1), basis(v[None], (0, 0, 1))[0], .004, 0, var=.16, jrot=.05)
                prev = nx
        for k in range(6): a = k * 1.05; p.add(top + (.16 * cos(a), .16 * sin(a), -.18), (.17, .17, .2), "bark", (.8, .9, .35), rz(a), .06)
    def fern(p, i):                                             # hapuu, a tree fern
        hT = R.uniform(.5, 1.3); bough(p, (0, 0, -.1), (0, 0, hT), .17, 4, .05)
        for k in range(15):
            a = k * 2.4; el = np.interp(k, [0, 14], [1.1, .1]); d = np.array([cos(a) * cos(el), sin(a) * cos(el), sin(el)]); side = np.array([-sin(a), cos(a), 0]); prev = np.array([0, 0, hT]); LL = R.uniform(1., 1.4); M_ = 10
            for j in range(M_):
                d = d + np.array([0, 0, -.15]); d /= np.linalg.norm(d); nx = prev + d * LL / M_; l = .30 * np.sin(pi * (j + 1.2) / (M_ + 1.5))
                p.add((prev + nx) / 2, (LL / M_, .02, .014), "ileaf", (1.1, .9, .5), basis(d[None])[0], .003, 0)
                for s in (-1, 1): v = side * s + d * .35 + np.array([0, 0, -.12]); v /= np.linalg.norm(v); p.add(prev + v * l / 2, (l, .075, .010), "ileaf", (1, 1, 1), basis(v[None])[0], .003, 0, var=.18, jrot=.05)
                prev = nx
    def tuft(p, i):
        n = 34; a = R.random(n) * 6.3; r = R.random(n) ** .6 * .17; h = R.uniform(.10, .30, n); t = R.uniform(.1, .5, n); d = np.c_[np.cos(a) * t, np.sin(a) * t, np.ones(n)]; d /= np.linalg.norm(d, axis=1, keepdims=True); p.add(np.c_[r * np.cos(a), r * np.sin(a), 0 * r] + d * h[:, None] / 2, np.c_[h, np.full(n, .016), np.full(n, .006)], "ileaf", (1, 1, 1), basis(d, (1, 0, 0)), .002, 0, var=.25)
        if i % 7 == 0:
            for k in range(3): q = np.r_[R.normal(0, .10, 2), R.uniform(.2, .3)]; p.add(q, (.030, .030, .016), "ileaf", (4.6, 4.2, 5.4), euler(*R.normal(0, .3, 3)), .006, var=.1)
    def taro(p, i):                                             # heart leaves on tall stems, each from flat blocks
        for k in range(7 + i % 3):
            a = k * 2.4 + R.normal(0, .3); h = R.uniform(.45, .95); r = R.uniform(.18, .42); e = np.array([r * cos(a), r * sin(a), h]); rod(p, (0, 0, -.1), e, .026, "ileaf", (1.1, 1., .75), .2, .4, var=.1); s = R.uniform(.8, 1.25); B = rz(a) @ euler(0, R.uniform(.5, .95), 0)
            for (x, y, w, l) in ((-.10, .085, .13, .12), (-.10, -.085, .13, .12), (.0, .055, .12, .11), (.0, -.055, .12, .11), (.105, .035, .10, .075), (.105, -.035, .10, .075), (.19, 0, .085, .07)): p.add(e + B @ (np.array([x + .04, y, -.35 * abs(y) * .5]) * s), np.array([w, l, .012]) * s, "ileaf", (1, 1, 1), B @ euler(np.sign(y) * -.22, 0, 0), .004, 0, var=.10)
    def ti(p, i):
        for k in range(3): 
            b = np.r_[R.normal(0, .12, 2), 0]; h = R.uniform(.5, 1.1); rod(p, b - (0, 0, .1), b + (0, 0, h), .03, "bark", (.7, .6, .5), .1, .2)
            for j in range(13): a = j * 2.4; d = np.array([cos(a), sin(a), 1.25 - j * .09]); d /= np.linalg.norm(d); l = R.uniform(.34, .5); e = b + (0, 0, h - j * .012); p.add(e + d * l * .30, (l * .6, .07, .01), "ileaf", (1, 1, 1), basis(d[None])[0], .003, 0, var=.12); d2 = d + (0, 0, -.55); d2 /= np.linalg.norm(d2); p.add(e + d * l * .6 + d2 * l * .22, (l * .48, .058, .01), "ileaf", (1.05, 1, .9), basis(d2[None])[0], .003, 0, var=.12)
    def rock(p, i):                                            # one or two worn boulders with smaller ones leaning on them
        p.add((0, 0, .02), (R.uniform(.66, .9), R.uniform(.5, .7), R.uniform(.40, .55)), "basaltmoss", (.62, .60, .58), euler(*R.normal(0, .16, 2), R.random() * 3), .115, 0, var=.2)
        for k in range(4 + i % 3): a = k * 1.7 + R.random(); s = R.uniform(.22, .46); r = R.uniform(.34, .56); p.add((r * cos(a), r * sin(a), -.10 + s * .2), (s * 1.2, s, s * .8), ("basalt", "basaltmoss")[k % 2], (.46, .43, .41), euler(*R.normal(0, .25, 2), R.random() * 3), s * .24, 0, var=.25)
    def mid(p, i): leafball(p, (0, 0, 1.4), 1.9, 620, .27, (1, 1, 1), .82, .72); leafball(p, (R.normal(0, .9), R.normal(0, .9), 2.5), 1.3, 330, .25, (1.1, 1.08, 1), .8, .72)
    group("mid", mid, 5); group("broad", broad, 5); group("tall", tall, 4); group("far", far, 6); group("shrub", shrub, 5); group("palm", palm, 4); group("fern", fern, 4); group("tuft", tuft, 7); group("taro", taro, 6); group("ti", ti, 3); group("rock", rock, 5); return C
_NG = {}
def scatter(name, coll, P, S, tint, coll_out=None, tilt=.06):
    n = len(P)
    if not n: return
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(P, "f").ravel()); S = np.broadcast_to(np.asarray(S, float).reshape(-1, 1) if np.ndim(S) == 1 else np.asarray(S, float), (n, 3))
    for k, ty, key, v in (("isc", "FLOAT_VECTOR", "vector", S), ("irot", "FLOAT_VECTOR", "vector", np.c_[RW.normal(0, tilt, (n, 2)), RW.random(n) * 6.283]), ("itint", "FLOAT_COLOR", "color", np.c_[np.broadcast_to(tint, (n, 3)), np.ones(n)])): me.attributes.new(k, ty, "POINT").data.foreach_set(key, np.ascontiguousarray(v, "f").ravel())
    me.attributes.new("iid", "INT", "POINT").data.foreach_set("value", RW.integers(0, 1000, n).astype("i")); g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N, K = g.nodes, g.links
    i, o, ci, ip = N.new("NodeGroupInput"), N.new("NodeGroupOutput"), N.new("GeometryNodeCollectionInfo"), N.new("GeometryNodeInstanceOnPoints"); ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; ip.inputs["Pick Instance"].default_value = True; mp = N.new("GeometryNodeMeshToPoints"); K.new(i.outputs[0], mp.inputs[0]); K.new(mp.outputs[0], ip.inputs["Points"]); K.new(ci.outputs[0], ip.inputs["Instance"])
    def at(nm, ty): a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = ty; a.inputs["Name"].default_value = nm; return a.outputs[0]
    K.new(at("iid", "INT"), ip.inputs["Instance Index"]); K.new(at("isc", "FLOAT_VECTOR"), ip.inputs["Scale"]); r = N.new("FunctionNodeEulerToRotation"); K.new(at("irot", "FLOAT_VECTOR"), r.inputs[0]); K.new(r.outputs[0], ip.inputs["Rotation"]); K.new(ip.outputs[0], o.inputs[0])
    ob = bpy.data.objects.new(name, me); (coll_out or bpy.context.scene.collection).objects.link(ob); m = ob.modifiers.new("s", "NODES"); m.node_group = g; return ob
def shade(n, base, v=.22, h=.10): return np.asarray(base) * np.exp(RW.normal(0, v, (n, 1))) * np.exp(RW.normal(0, h, (n, 3)))
def spots(n, box): x0, x1, y0, y1 = np.array(box) + ((0, 0, 0, 0) if box[0] < -100 else (OFF[0], OFF[0], OFF[1], OFF[1])); P = np.c_[RW.uniform(x0, x1, n), RW.uniform(y0, y1, n)]; return P[in_view(P[:, 0], P[:, 1], 4)]
def clear(P, path=2., stream=4.5, house=7.): x, y = P.T; return (L.dist(L.PATH, x, y) > path) & (L.dist(L.STREAM, x, y) > stream) & (np.hypot(x * .8, y - 1) > house) & ((L.gully(L.FALLS[0], x, y)[0] < 14) | (np.abs(L.gully(L.FALLS[0], x, y)[1] - L.brook(L.gully(L.FALLS[0], x, y)[0])) > 1.9) if L.CAMP else True) & (np.hypot(L.gully(L.FALLS[0], x, y)[0] - 10, L.gully(L.FALLS[0], x, y)[1]) > 10.4 if L.CAMP else True) & ~L.loi(x, y)[0]
dcam = lambda P: np.hypot(P[:, 0] - VIEW['c'][0], P[:, 1] - VIEW['c'][1])
OFF = [0, 0]      # moves the close planting to another spot (the camp)
KEEP = []          # (x, y, radius) kept open for the camera and for views
BARE = []          # (x, y, radius) trodden ground without grass
def foliage(C):
    LEAF, OLIVE, DEEP, LIME = np.array([.125, .170, .034]), np.array([.185, .180, .042]), np.array([.070, .115, .032]), np.array([.20, .225, .045])
    keep = lambda P: np.all([np.hypot(P[:, 0] - a, P[:, 1] - b) > r for a, b, r in KEEP], 0) if KEEP else np.ones(len(P), bool)
    def put(kind, P, s, t, sink=.05): z = H(P[:, 0], P[:, 1]); scatter("s_" + kind + str(len(P)), C[kind], np.c_[P, z - sink], s, t); print("  ", kind, len(P))
    den = lambda P, k=36., s=61: L.fbm(P[:, 0] / k, P[:, 1] / k, 3, s)
    P = spots(5200, (-150, 210, 30, 460)); z = L.H(*P.T, False); r = dcam(P); ok = clear(P, 4.5, 6.5, 16) & keep(P) & (z > L.SEA + 1.2) & (z < 26) & (den(P) > .47) & (np.hypot(P[:, 0] - 70, P[:, 1] - 190) > 17) & (np.hypot(P[:, 0] - 43, P[:, 1] - 470) > 24); P, r = P[ok], r[ok]
    a = r < 95; k = RW.random(len(P)); q = P[a & (k < .5)]; put("broad", q, RW.uniform(.75, 1.35, len(q)), shade(len(q), LEAF)); q = P[a & (k >= .5) & (k < .85)]; put("tall", q, RW.uniform(.8, 1.4, len(q)), shade(len(q), OLIVE)); q = P[~a]; put("far", q, np.c_[RW.uniform(1.3, 2.7, len(q)), RW.uniform(1.3, 2.7, len(q)), RW.uniform(1.3, 2.9, len(q))], shade(len(q), LEAF, .3))
    P = spots(52000, (-420, 520, 20, 900)); z = L.H(*P.T, False); e = 3.; sl = np.abs(L.H(P[:, 0] + e, P[:, 1], False) - L.H(P[:, 0] - e, P[:, 1], False)) / (2 * e); r = dcam(P); ok = (z > 6) & (sl < 3.2) & (den(P, 22., 66) > .40) & (RW.random(len(P)) < np.clip(1.35 - sl * .28, 0, 1)); P, r, sl = P[ok], r[ok], sl[ok]; s = np.clip(r / 85, .8, 3.4) * RW.uniform(.45, 1.15, len(P)); t = shade(len(P), DEEP, .28); hi = L.fbm(P[:, 0] / 40, P[:, 1] / 40, 3, 67) > .56; t[hi] *= (1.7, 1.5, 1.2); n_ = r < 170; [put(k_, P[m_], np.c_[s, s, s * .72][m_], t[m_], .5) for k_, m_ in (("mid", n_), ("far", ~n_))]
    q = CLIFFTOP; dn = L.fbm(q[:, 0] / 15, q[:, 1] / 15, 3, 68); q = q[RW.random(len(q)) < np.clip(.95 * dn + .10, 0, .85) * np.clip(1.4 - q[:, 4] * .10, .35, 1)]; s = q[:, 3] * RW.uniform(.30, .62, len(q)); t = shade(len(q), DEEP * 1.1, .28); scatter('s_ledge', C['far'], np.c_[q[:, :2] + RW.normal(0, .25, (len(q), 2)) * q[:, 3:4], q[:, 2] - .35 * s], np.c_[s, s, s * .8], t, tilt=.35); print('   ledge', len(q)); q = CLIFFSIDE; s = q[:, 3] * RW.uniform(.16, .40, len(q)); t = shade(len(q), DEEP * 1.25, .30); scatter('s_side', C['far'], np.c_[q[:, :2], q[:, 2] - .6 * s], np.c_[s, s, s * RW.uniform(.8, 1.5, len(q))], t, tilt=.5); print('built side', len(q))
    P = spots(1500, (-60, 90, 8, 420)); z = L.H(*P.T, False); ok = clear(P, 2.6, 3.5, 9) & keep(P) & (z < 5) & (den(P, 28., 91) > .55); q = P[ok]; put("palm", q[:190], RW.uniform(.75, 1.25, min(190, len(q))), shade(len(q[:190]), (.120, .165, .036), .15))
    P = spots(3800, (-60, 70, -20, 100)); ok = clear(P, 1.7, 2.6, 6.2) & (L.H(*P.T, False) < 14) & (den(P, 9., 71) > .52) & (keep(P) if L.CAMP else True); P = P[ok]; k = RW.random(len(P)); q = P[k < .55]; put("shrub", q, RW.uniform(.5, 1.25, len(q)), shade(len(q), LEAF)); q = P[(k > .55) & (k < .8)]; put("fern", q, RW.uniform(.7, 1.3, len(q)), shade(len(q), LIME * .42, .15)); q = P[k > .8]; put("ti", q, RW.uniform(.7, 1.3, len(q)), shade(len(q), [(.13, .15, .03), (.20, .035, .045)][1] if False else LEAF, .2))
    P = spots(84000, (-34, 36, -14, 62)); r = dcam(P); ok = clear(P, .72, 2.2, 3.0) & ~((np.abs(P[:, 0]) < 2.8) & (np.abs(P[:, 1] - .8) < 4.75)) & (den(P, 5., 81) > .20) & (RW.random(len(P)) < np.clip(1.5 - r / 38, .12, 1)); P = P[ok]; P = P[RW.random(len(P)) < .72] if L.CAMP else P; P = P[np.all([np.hypot(P[:, 0] - a, P[:, 1] - b) > r_ * (.8 + .4 * L.vn(P[:, 0] * 2, P[:, 1] * 2, 5)) for a, b, r_ in BARE], 0)] if BARE else P; put("tuft", P, (.62 if L.CAMP else 1.) * RW.uniform(.7, 1.5, len(P)) * (1 + dcam(P) / 60), shade(len(P), (.158, .190, .043), .25), .02)
    g = np.stack(np.meshgrid(np.arange(-46, 4, .82), np.arange(32, 96, .82)), -1).reshape(-1, 2) + RW.normal(0, .08, (4758 if False else len(np.arange(-46, 4, .82)) * len(np.arange(32, 96, .82)), 2)); ins, cid, lv, e = L.loi(*g.T); f = L.h2(cid, 0, 5); ok = ins & (e > .95) & (f > .30) & (RW.random(len(g)) < .93); q = g[ok]; scatter("s_taro", C["taro"], np.c_[q, lv[ok] - .05], RW.uniform(.7, 1.05, len(q)) * (.6 + .6 * f[ok]), shade(len(q), LIME * .72, .14, .06)); print("   taro", len(q))
    P = spots(90000, (-130, 160, 44, 380)); r = dcam(P); z = L.H(*P.T, False); ok = clear(P, 1.6, 5.2, 9) & (z < 9) & (z > L.SEA + 2) & (den(P, 9., 84) > .26) & (RW.random(len(P)) < np.clip(1.25 - r / 330, .25, 1)); P, r = P[ok], r[ok]; put("tuft", P, RW.uniform(.8, 1.4, len(P)) * np.clip(r / 26, 1.8, 7.5), shade(len(P), (.150, .180, .042), .28), .05)
    P = spots(9000, (-130, 160, 50, 380)); r = dcam(P); z = L.H(*P.T, False); ok = clear(P, 2.4, 6.5, 9) & (z < 9) & (z > L.SEA + 2) & (den(P, 17., 85) > .50) & keep(P); P, r = P[ok], r[ok]; put("shrub", P, RW.uniform(.7, 1.5, len(P)) * np.clip(r / 55, 1., 3.4), shade(len(P), LEAF, .3))
    n = 640; i = RW.integers(0, len(L.STREAM), n); P = L.STREAM[i] + RW.normal(0, 1.9, (n, 2)); P = P[in_view(*P.T) & (np.abs(P[:, 1] - 33.4) + np.abs(P[:, 0] - 6.6) > 3.2)]; z = L.floor_z(P[:, 1]) - .95; scatter("s_rock", C["rock"], np.c_[P, z], RW.uniform(.4, 1.25, len(P)), (1, 1, 1), tilt=.14)

# ---------------------------------------------------------------- water
def grid_mesh(name, V, F, mat, rough=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.materials.append(M(mat)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.attributes.new("rough", "FLOAT", "POINT").data.foreach_set("value", np.asarray(np.zeros(len(V)) if rough is None else rough, "f")); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def water():
    s = L.STREAM; d = np.gradient(s, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.c_[-d[:, 1], d[:, 0]]; z = L.floor_z(s[:, 1]) - .72; V, F, r = [], [], []; W = 7; dz = np.abs(np.gradient(z)) / np.maximum(np.hypot(*np.diff(s, axis=0, append=s[-1:] + 1).T), .2)
    for i in range(len(s)):
        for j in range(W): u = (j / (W - 1) - .5) * 2; V.append((*(s[i] + nn[i] * u * 5.4), z[i])); r.append(min(1, dz[i] * 6 + .12))
    F = [(i * W + j, i * W + j + 1, (i + 1) * W + j + 1, (i + 1) * W + j) for i in range(len(s) - 1) for j in range(W - 1)]; grid_mesh("stream", V, F, "water", r)
    c = .5; g = np.stack(np.meshgrid(np.arange(-47, 4, c), np.arange(32, 97, c)), -1).reshape(-1, 2); ins, _, lv, e = L.loi(*(g + c / 2).T); V, F = [], []
    for (x, y), l in zip(g[ins & (e > .25)], lv[ins & (e > .25)]): k = len(V); V += [(x, y, l), (x + c, y, l), (x + c, y + c, l), (x, y + c, l)]; F.append((k, k + 1, k + 2, k + 3))
    grid_mesh("loi", V, F, "water", np.full(len(V), .02))
    grid_mesh("sea", [(-7000, 380, L.SEA), (7000, 380, L.SEA), (7000, 12000, L.SEA), (-7000, 12000, L.SEA)], [(0, 1, 2, 3)], "sea")
    p = Pile(1); q = np.stack(np.meshgrid(np.arange(-330, 260, 1.6), np.arange(395, 560, 1.6)), -1).reshape(-1, 2) + RW.normal(0, .4, (len(np.arange(-330, 260, 1.6)) * len(np.arange(395, 560, 1.6)), 2)); q = q[in_view(*q.T)]; h = L.H(*q.T); w = L.fbm(q[:, 0] / 14, q[:, 1] / 14, 3, 9); ok = (h < L.SEA + .1) & ((h > L.SEA - 1.1 - 1.2 * w) | ((np.sin((h - L.SEA) * 2.6 + w * 6) > .93) & (h > L.SEA - 3.9))); q = q[ok]; p.add(np.c_[q, np.full(len(q), L.SEA + .06)], np.c_[RW.uniform(.7, 2.2, len(q)), RW.uniform(.5, 1.2, len(q)), np.full(len(q), .16)], "matte", (.86, .88, .86), rz(RW.normal(0, .3, len(q))), .05, var=.05); p.build("foam"); print("foam", len(q))
FALL_INFO = []
def falls():
    """each fall leaves the lip in a few strands, bends out a little, breaks once on a ledge and ends in spray"""
    p = Pile(1)
    for i, f in enumerate(L.FALLS):
        v = L.HOME - np.array(f[:2]); v /= np.hypot(*v); s = np.array([v[1], -v[0]]); F = np.array(f[:2]); q = F - v * np.linspace(2, 10, 9)[:, None]; top = float(np.median(L.H(q[:, 0], q[:, 1], False))) + 1; q = F + v * 5; base = float(L.H(q[0], q[1], False)) - 1; hh = top - base; k = .8 + hh / 160; ledge = .42 + .1 * i
        fine = 1. if not (L.CAMP and i == 0) else .30      # seen close up in the camp picture, so in smaller pieces
        for off, wd, n, lo in ((0, .85, 420, 0.), (2.5 - 5. * (i % 2), .32, 130, .0), (-1.7 + 3.4 * (i % 2), .22, 70, ledge)):
            t = RW.random(int(n * k / fine ** 2.3)); t = lo + (1 - lo) * t; z = base + hh * (1 - t); br = t > ledge; g = 1.1 + 2.4 * np.where(br, .9 + (t - ledge) * 1.8, t * 1.5); lat = off + RW.normal(0, 1, len(t)) * wd * (.45 + .75 * t + .35 * br); wv = RW.uniform(.12, .46, len(t)) * k * fine * (.7 if fine < 1 else 1); ln = RW.uniform(2., 8., len(t)) * k * fine; P = F + v * (g + RW.normal(0, .35, len(t)))[:, None] + s * lat[:, None]
            p.add(np.c_[P, z], np.c_[wv, wv, ln], "fall", (.90, .94, .97), rz(RW.random(len(t))), .05, 2, var=.04)
        if fine < 1:      # a body of water behind the fine strands
            m = 2600; t = RW.random(m); z = base + hh * (1 - t); g = .7 + 2.2 * np.where(t > ledge, .9 + (t - ledge) * 1.8, t * 1.5); P = F + v * (g + RW.normal(0, .25, m))[:, None] + s * (RW.normal(0, 1, m) * 1.05 * (.6 + .6 * t))[:, None]; w_ = RW.uniform(.14, .42, m); p.add(np.c_[P, z], np.c_[w_, w_ * .4, RW.uniform(1.6, 5., m)], "fall", (.86, .92, .96), rz(np.full(m, np.arctan2(v[1], v[0]) + pi / 2) + RW.normal(0, .3, m)), .03, 2, var=.05)
        n = int(120 * k / fine ** 1.3); P = F + v * (5 + np.abs(RW.normal(0, 3, n)))[:, None] + s * RW.normal(0, 3.4, n)[:, None]; p.add(np.c_[P, base + 1 + np.abs(RW.normal(0, 1.8, n))], RW.uniform(.2, .9, (n, 3)) * fine * (.6 if fine < 1 else 1), "fall", (.90, .94, .97), rz(RW.random(n)), .05, 2, var=.04)
        q = F + v * 4; FALL_INFO.append([round(float(c), 1) for c in (q[0], q[1], base, top)])
    p.build("falls"); json.dump(FALL_INFO, open(os.environ["HOME_OUT"] + ("/falls_camp.json" if L.CAMP else "/falls.json"), "w")); print("built falls", FALL_INFO)
def bed():
    """a dark sheet a little under the ground, so no gap between two clods shows the sky"""
    for nm, box, c, dz in (("bed0", (-60, 60, -40, 110), 1., .22), ("bed1", (-260, 240, -100, 480), 5., 1.2), ("bed2", (-1500, 700, -100, 2300), 20., 6.)):
        gx, gy = np.arange(box[0], box[1] + c, c), np.arange(box[2], box[3] + c, c); X, Y = np.meshgrid(gx, gy); Z = H(X.ravel(), Y.ravel()).reshape(X.shape); q = np.pad(Z, 1, mode="edge"); Z = np.min([q[1 + a:q.shape[0] - 1 + a, 1 + b:q.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0) - dz; ny, nx = Z.shape; i = np.arange(nx * ny).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new(nm); me.from_pydata(np.c_[X.ravel(), Y.ravel(), Z.ravel()].tolist(), [], F.tolist()); m = bpy.data.materials.get("bed") or bpy.data.materials.new("bed"); m.use_nodes = True; s = m.node_tree.nodes["Principled BSDF"].inputs; s["Base Color"].default_value = (.030, .032, .014, 1); s["Roughness"].default_value = 1.; s["Specular IOR Level"].default_value = 0.; me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new(nm, me))

# ---------------------------------------------------------------- places
KOA = [(1, 1, 1), (1.12, .98, .82), (.8, .74, .7), (1.25, 1.12, .92), (.92, .84, .74), (.66, .60, .56)]
def porch():
    p, k = Pile(), Pile(1); y0, y1, X = 2.56, 4.42, 2.55; x = -X
    while x < X - .02:
        w = min(R.uniform(.12, .18), X - x)
        for y, l in run(y1 - y0, .4, 1.3): p.add((x + w / 2, y0 + y, -.045 + R.normal(0, .002)), (w, l, .05), "deck", KOA[R.integers(5)], None, .006, 1, var=.14, gap=.007, jrot=.003)
        x += w
    k.add((0, (y0 + y1) / 2, -.09), (2 * X, y1 - y0, .02), "core", bevel=.001, var=0); rod(p, (-X, y1 - .03, -.14), (X, y1 - .03, -.14), .10, "deck", (.9, .85, .8), .4, 1., h=.12)
    for xx, l in run(2 * X, .2, .5): p.add((-X + xx, y1 - .06, -.32), (l, .2, .24), "basaltmoss", (.9, .85, .8), None, .02, 0, jrot=.02, var=.2)
    for sx in (-1, 1):
        rod(p, (sx * 2.36, 4.26, -.02), (sx * 2.36, 4.26, 2.34), .15, "walnut", (1.4, 1.3, 1.2), .3, .7); rod(p, (sx * 2.36, 4.26, 2.05), (sx * 1.95, 4.26, 2.36), .08, "walnut", (1.4, 1.3, 1.2), .2, .4)
        for z, w in ((.86, .06), (.18, .05)): rod(p, (sx * 2.36, 2.6, z), (sx * 2.36, 4.2, z), w, "deck", (1.1, 1, .9), .3, .7)
        for y in np.arange(2.72, 4.2, .135): rod(p, (sx * 2.36, y, .19), (sx * 2.36, y, .84), .035, "deck", (1.15, 1.05, .95), .2, .4)
    rod(p, (-2.7, 4.26, 2.36), (2.7, 4.26, 2.36), .15, "walnut", (1.4, 1.3, 1.2), .3, .8, h=.18)
    for a, b in ((-2.36, -.25), (1.85, 2.36)):
        for z, w in ((.86, .06), (.18, .05)): rod(p, (a, 4.26, z), (b, 4.26, z), w, "deck", (1.1, 1, .9), .3, .7)
        for x in np.arange(a + .12, b, .135): rod(p, (x, 4.26, .19), (x, 4.26, .84), .035, "deck", (1.15, 1.05, .95), .2, .4)
        rod(p, ((b if a < 0 else a), 4.26, -.02), ((b if a < 0 else a), 4.26, .96), .09, "walnut", (1.4, 1.3, 1.2), .2, .4)
    for i in range(3):
        for xx, l in run(1.9, .3, .7): p.add((-.12 + xx, 4.60 + i * .30, -.10 - i * .085), (l, .33, .12), "basalt", (1.15, 1.08, 1.), None, .02, 0, var=.16, jrot=.008)
    for y, z in ((2.95, .42), (2.78, .42)): rod(p, (-2.1, y, z), (-.7, y, z), .15, "teak", (.8, .7, .6), .3, .8, h=.035)                      # bench
    for x in (-1.95, -.85): rod(p, (x, 2.75, -.02), (x, 2.75, .8), .06, "teak", (.8, .7, .6), .2, .4); rod(p, (x, 3.0, -.02), (x, 3.0, .4), .06, "teak", (.8, .7, .6), .2, .4)
    for z in (.62, .76): rod(p, (-2.1, 2.72, z), (-.7, 2.72, z), .03, "teak", (.8, .7, .6), .3, .8, h=.10)
    vox(p, lambda x, y, z: (np.abs(x / .2) ** 3 + np.abs(y / .09) ** 2.4 + np.abs(z / .17) ** 3) - 1, (-.22, -.1, -.18), (.22, .1, .18), .026, "linen", (.10, .17, .26), M=euler(-.25, 0, .1), t=(-1.72, 2.83, .60), merge=.5, bevel=.34, gap=.02)
    for (x, y, r, h) in ((2.05, 4.0, .15, .24), (-2.08, 4.02, .17, .28), (2.1, 3.55, .11, .18)): vox(p, minus(lambda a, b, c: np.maximum(np.hypot(a, b) - r * (.75 + .25 * c / h), np.maximum(-c, c - h)), cyl(0, 0, r * .72, h * .8, 9)), (-r * 1.1, -r * 1.1, 0), (r * 1.1, r * 1.1, h), .026, "matte", (.34, .15, .075), t=(x, y, -.02), var=.12)
    g = Pile(); lz = 1.78; rod(p, (1.95, 4.24, 2.28), (1.95, 4.24, lz + .24), .008, "iron", (.05, .045, .04), hi=9)                                    # porch lantern
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): rod(p, (1.95 + a * .055, 4.24 + b * .055, lz), (1.95 + a * .055, 4.24 + b * .055, lz + .18), .012, "brass", (.62, .40, .15), hi=9)
    for z, w in ((lz, .135), (lz + .19, .15), (lz + .215, .10)): p.add((1.95, 4.24, z), (w, w, .02), "brass", (.62, .40, .15), bevel=.004)
    for z in (.05, .075, .095): g.add((1.95, 4.24, lz + z), (.018, .018, .022), "glow", np.array([1., .5, .14]) * 26, bevel=.005, var=0)
    g.build("porchglass"); light("POINT", "porchlamp", (1.95, 4.24, lz + .08), 9, (1., .6, .28), .025); p.build("porch"); k.build("porchcore")
def places():
    p = Pile(1); Z = lambda x, y: float(H(np.array([x]), np.array([y]))[0])
    # stepping stones and the path edge
    pa = L.PATH; s = np.r_[0, np.cumsum(np.hypot(*np.diff(pa, axis=0).T))]; t = np.arange(.3, 62, .52); q = np.c_[np.interp(t, s, pa[:, 0]), np.interp(t, s, pa[:, 1])] + RW.normal(0, .10, (len(t), 2)); q = q[np.hypot(q[:, 0] - 6.6, q[:, 1] - 33.3) > 4.3]; z = H(*q.T)
    for i in range(len(q)):
        for (dx, dy) in ((-.17, 0), (.17, .04)) if i % 3 else ((0, 0),): p.add((q[i, 0] + dx * 1.15, q[i, 1] + dy, z[i] + .035 + RW.normal(0, .01)), (.30 if i % 3 else .50, RW.uniform(.30, .40), .13), "basaltmoss", (1.5, 1.42, 1.3), rz(RW.normal(0, .25)) @ euler(RW.normal(0, .02), RW.normal(0, .02), 0), .03, 0, var=.16)
    # signpost
    x, y = 4.0, 17.4; z = Z(x, y); rod(p, (x, y, z - .3), (x + .04, y, z + 2.25), .13, "deck", (1.1, 1., .9), .3, .7, bevel=.02); p.add((x + .04, y, z + 2.30), (.2, .2, .07), "deck", (1.2, 1.1, 1), bevel=.02)
    for h, a, l, c in ((1.95, .28, .95, WHITE), (1.62, pi - .38, .85, ORANGE), (1.30, .85, .75, (.10, .22, .30))):
        u = np.array([cos(a), sin(a), 0.]); w = np.array([-sin(a), cos(a), 0]); B = np.stack([u, w, [0, 0, 1.]], -1); o = np.array([x, y - .09, z + h])
        for r, e in ((.075, l), (0, l + .10), (-.075, l)): rod(p, o - u * .22 + (0, 0, r), o + u * (e - .22) + (0, 0, r), .045, "deck", (1.5, 1.3, 1.05), .18, .45, h=.072, bevel=.010)
        for j in range(4): p.add(o + u * (.02 + j * .12) - w * .027 * np.sign(w[1] if abs(w[1]) > .01 else 1), (.075, .012, .05 + .02 * (j % 2)), "paint", c, B, .004, var=.05)
    # footbridge, a gentle arch
    bx, by = 6.55, 33.3; zb = max(Z(6.5, 28.6), Z(6.7, 38.2)) + .15
    for i in range(26):
        t = (i + .5) / 26; yy = by - 4.6 + 9.2 * t; zz = zb + .75 * np.sin(pi * t); sl = .75 * pi / 9.2 * np.cos(pi * t); p.add((bx + .02 * (yy - by), yy, zz), (1.5 + RW.normal(0, .02), .32, .07), "deck", KOA[RW.integers(5)], euler(np.arctan(sl), 0, 0), .012, 0, var=.16, jrot=.01)
        if i % 7 == 0:
            for sx in (-1, 1): rod(p, (bx + sx * .7, yy, zz - .1), (bx + sx * .7, yy, zz + .85), .08, "deck", (1.1, 1, .9), .3, .6)
    for sx in (-1, 1):
        for h, w in ((.82, .07), (-.12, .14)):
            for i in range(9): f = lambda t: np.array([bx + sx * .7, by - 4.6 + 9.2 * t, zb + .75 * sin(pi * t) + h]); rod(p, f(i / 9), f((i + 1) / 9), w, "deck", (1.1, 1, .9), .3, 1.1)
    # low garden walls and beds
    for (x0, y0_, x1, y1_) in ((-6.2, 5.6, -.6, 5.2), (-6.2, 5.6, -7.2, 10.5), (2.9, 5.2, 6.6, 6.0), (6.6, 6.0, 7.6, 10.8)):
        d = np.array([x1 - x0, y1_ - y0_]); LL = np.hypot(*d); d /= LL; a = np.arctan2(d[1], d[0])
        for c in range(3):
            for xx, l in run(LL, .22, .55): q = np.array([x0, y0_]) + d * xx; p.add((*q, Z(*q) + .08 + c * .17), (l, .30 - .03 * c, .165), "basaltmoss", (1.1, 1.05, 1.), rz(a), .03, 0, var=.24, jrot=.025, jit=.008, gap=.01)
    # ruins: two standing arches, a broken tower, fallen blocks
    x, y = 70., 190.; z = Z(x, y) - .3; ST = (1.9, 1.7, 1.45)
    def arch(ox, oy, a, wd, hh, br=1.):
        q = Pile(1); T = 1.3
        for s_ in (-1, 1):
            zz = 0
            while zz < hh * (1 if s_ < 0 else br):
                h = RW.uniform(.55, .95); q.add((s_ * (wd / 2 + .8), 0, zz + h / 2), (1.5, T, h), "basaltmoss", ST, None, .08, 0, var=.2, jrot=.02, jit=.03, gap=.03); zz += h
        for i, t in enumerate(np.linspace(0, pi, 13)):
            if br < 1 and t < .9: continue
            q.add((np.cos(t) * (wd / 2 + .5), 0, hh + np.sin(t) * (wd / 2 + .5)), (1.15, T, (wd / 2 + .5) * pi / 12 * .97), "basaltmoss", ST, euler(0, -t, 0), .08, 0, var=.2, jrot=.02)
        if br == 1:
            for i in range(3):
                for xx, l in run(wd + 3, .7, 1.6): q.add((-(wd + 3) / 2 + xx, 0, hh + wd / 2 + 1.25 + i * .62), (l, T, .6), "basaltmoss", ST, None, .08, 0, var=.2, jrot=.02, gap=.03) if RW.random() > .12 * i * i else None
        p.join(q.xform(rz(a), (x + ox, y + oy, z)))
    arch(-9, 0, .10, 3.6, 5.2); arch(-1.8, .8, .10, 3.6, 5.2); arch(6.4, 2.2, .22, 3.6, 5.0, .55)
    for lv in range(22):
        n = 16; rr = 3.4 - lv * .028; hh = .62
        for j in range(n):
            a = j * 2 * pi / n + lv * .19; lim = 21 - 9 * (.5 + .5 * np.sin(a * 1. + .6)) ** 2 - 3 * L.vn(a * 2, 3.)
            if lv > lim or (lv in (12, 13, 14) and abs(((a + pi / 2 + pi) % (2 * pi)) - pi) < .3): continue
            p.add((x + 17 + rr * cos(a), y + 9 + rr * sin(a), z + lv * hh + .3), (.9, 2 * pi * rr / n * .97, hh * .97), "basaltmoss", ST, rz(a), .07, 1, var=.2, jrot=.02, jit=.02)
    n = 60; q = np.c_[RW.normal(x + 2, 11, n), RW.normal(y - 4, 6, n)]; p.add(np.c_[q, H(*q.T) + .2], RW.uniform(.5, 1.5, (n, 3)), "basaltmoss", ST, euler(*RW.uniform(-.5, .5, (3, n))), .09, var=.2)
    # lighthouse on the headland
    x, y = 43., 470.; z = Z(x, y) - 1.; hh, N, HT = 1.05, 18, 22
    for lv in range(HT):
        rr = 3.9 - 1.75 * (lv / HT) ** .85; col = (.92, .10, .02) if lv in (8, 9, 10, 15, 16, 17) else (.86, .84, .78)
        for j in range(N):
            a = (j + .5 * (lv % 2)) * 2 * pi / N; win = lv in (5, 12, 18) and j == int(.72 * N); p.add((x + rr * cos(a), y + rr * sin(a), z + lv * hh), (.8, 2 * pi * rr / N * .98, hh * .97), "glow" if win else "paint", (6., 3.4, 1.2) if win else col, rz(a), .07, 1, var=.05, jrot=.01)
    zt = z + HT * hh; n = 22
    for a in np.arange(n) * 2 * pi / n: p.add((x + 3.0 * cos(a), y + 3.0 * sin(a), zt - .1), (1.6, .86, .3), "iron", (.10, .09, .085), rz(a), .05, 1); p.add((x + 3.6 * cos(a), y + 3.6 * sin(a), zt + .7), (.10, .10, 1.2), "iron", (.10, .09, .085), rz(a), .02); p.add((x + 3.6 * cos(a), y + 3.6 * sin(a), zt + 1.3), (.12, 1.05, .10), "iron", (.10, .09, .085), rz(a), .02)
    for a in np.arange(12) * pi / 6: p.add((x + 1.75 * cos(a), y + 1.75 * sin(a), zt + 1.5), (.14, .14, 2.8), "iron", (.12, .11, .10), rz(a), .03)
    p.add((x, y, zt + 1.5), (1.5, 1.5, 1.7), "glow", np.array([1., .72, .36]) * 60, bevel=.4, var=0)
    for i in range(5): rr = 2.3 - i * .46; p.add((x, y, zt + 3.1 + i * .42), (2 * rr, 2 * rr, .42), "paint", (.80, .09, .02), rz(i * .2), .1, var=.06)
    p.add((x, y, zt + 5.4), (.16, .16, 1.4), "iron", (.1, .1, .1), bevel=.03)
    for (dx, dy, w, d, h) in ((-9, -3, 6.5, 4.6, 3.),):                                                                                                       # keeper's hut
        for lv in range(5):
            for xx, l in run(w, .8, 1.8): p.add((x + dx - w / 2 + xx, y + dy - d / 2, z + lv * .62), (l, .5, .6), "paint", (.84, .80, .72), None, .06, 0, var=.05)
        p.add((x + dx, y + dy + .3, z + 1.3), (w - .3, d - .4, 3.2), "matte", (.3, .27, .24), bevel=.1); 
        for i in range(6): p.add((x + dx, y + dy, z + 3.2 + i * .36), (w + .8, (d + .9) * (1 - i / 6.5), .36), "matte", (.40, .13, .07), None, .06, var=.12)
        p.add((x + dx + 1.2, y + dy - d / 2 - .22, z + 1.6), (.9, .14, 1.), "glow", (7., 3.6, 1.2), bevel=.04)
    p.build("places")
ORANGE, WHITE = (.86, .16, .018), (.80, .76, .68)
def build_world(near_only=False):
    import time; T = time.time(); terrain(); bed(); print("t terrain", round(time.time() - T, 1)); C = plants(); foliage(C); print("t plants", round(time.time() - T, 1)); water(); falls(); porch(); places(); print("built world", round(time.time() - T, 1))
