"""Homestead block kit: every solid thing in this world is a pile of small rounded blocks.
Blocks are collected as numpy arrays and written as one mesh per group, so each block keeps its own size, bevel,
grain direction, texture offset ("rnd") and tint. Runs inside Blender."""
import bpy, numpy as np, os
from math import *

TEX = os.environ.get("HOME_TEX", "")          # folder with the Poly Haven (CC0) textures
R = np.random.default_rng(7)

# ---------------------------------------------------------------- block templates
def _template(seg):
    """seg 2: 56 verts with a round edge; seg 1: 24 verts, a chamfer shaded as a round edge."""
    n = 4
    idx, V, N = {}, [], []
    def vid(i, j, k):
        key = (i, j, k)
        if key not in idx:
            s = np.array([-1, -1, 1, 1])[[i, j, k]].astype(float)
            ext = np.array([i in (0, 3), j in (0, 3), k in (0, 3)], float)
            nn = s * ext; nn /= np.linalg.norm(nn)
            idx[key] = len(V); V.append(s); N.append(nn)
        return idx[key]
    F, A = [], []
    for ax in range(3):
        for side in (0, 3):
            for a in range(3):
                for b in range(3):
                    q = []
                    for (da, db) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        c = [0, 0, 0]; c[ax] = side; c[(ax + 1) % 3] = a + da; c[(ax + 2) % 3] = b + db
                        q.append(vid(*c))
                    if side == 0: q = q[::-1]
                    F.append(q); A.append(ax)
    return np.array(V), np.array(N), np.array(F), np.array(A)
def _chamfer():
    V, N, F, A, idx = [], [], [], [], {}
    for ax in range(3):
        for s in (-1, 1):
            for a in (-1, 1):
                for b in (-1, 1):
                    n = np.zeros(3); n[ax] = s
                    c = np.zeros(3); c[ax] = s; c[(ax + 1) % 3] = a; c[(ax + 2) % 3] = b
                    idx[(ax, tuple(c.astype(int)))] = len(V); V.append(c); N.append(n)
    P = lambda ax, c: idx[(ax, tuple(int(v) for v in c))]
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        for s in (-1, 1):
            q = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = [0, 0, 0]; c[ax] = s; c[u] = a; c[w] = b; q.append(P(ax, c))
            F.append(q if s > 0 else q[::-1]); A.append(ax)
        for a in (-1, 1):                       # edges that run along ax
            for b in (-1, 1):
                c0 = [0, 0, 0]; c0[u] = a; c0[w] = b; c0[ax] = -1; c1 = list(c0); c1[ax] = 1
                q = [P(u, c0), P(w, c0), P(w, c1), P(u, c1)]
                F.append(q[::-1] if a * b > 0 else q); A.append(u)
    T = []
    for a in (-1, 1):
        for b in (-1, 1):
            for c in (-1, 1):
                t = [P(0, (a, b, c)), P(1, (a, b, c)), P(2, (a, b, c))]
                T.append(t if a * b * c > 0 else t[::-1])
    return np.array(V, float), np.array(N), np.array(F), np.array(A), np.array(T)
T2, T1 = _template(2), _chamfer()

def rz(a):
    a = np.asarray(a, float); o, z = np.ones_like(a), np.zeros_like(a)
    return np.stack([np.stack([np.cos(a), -np.sin(a), z], -1), np.stack([np.sin(a), np.cos(a), z], -1), np.stack([z, z, o], -1)], -2)
def euler(x, y, z):
    x, y, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float)); o, n = np.ones_like(x), np.zeros_like(x)
    X = np.stack([np.stack([o, n, n], -1), np.stack([n, np.cos(x), -np.sin(x)], -1), np.stack([n, np.sin(x), np.cos(x)], -1)], -2)
    Y = np.stack([np.stack([np.cos(y), n, np.sin(y)], -1), np.stack([n, o, n], -1), np.stack([-np.sin(y), n, np.cos(y)], -1)], -2)
    return rz(z) @ Y @ X
def basis(d, up=(0, 0, 1)):
    """rotation whose local x runs along d"""
    d = np.asarray(d, float); d = d / np.linalg.norm(d, axis=-1, keepdims=True); up = np.broadcast_to(np.asarray(up, float), d.shape).copy()
    bad = np.abs((d * up).sum(-1)) > .97; up[bad] = (0, 1, 0)
    y = np.cross(up, d); y /= np.linalg.norm(y, axis=-1, keepdims=True); z = np.cross(d, y)
    return np.stack([d, y, z], -1)

class Pile:
    """collects blocks; add() takes arrays or single values"""
    def __init__(s, seg=2): s.seg, s.c, s.h, s.r, s.b, s.t, s.m, s.g, s.q = seg, [], [], [], [], [], [], [], []
    def add(s, c, size, mat, tint=(1, 1, 1), rot=None, bevel=None, grain=None, jit=0., jrot=0., var=.12, gap=0.):
        c = np.atleast_2d(np.asarray(c, float)); n = len(c)
        size = np.broadcast_to(np.asarray(size, float), (n, 3)).copy()
        g = np.argmax(size + np.array([1e-6, 0, 0]), 1) if grain is None else np.full(n, grain)
        size = np.maximum(size - gap, size * .25)
        rot = np.broadcast_to(np.eye(3) if rot is None else np.asarray(rot, float), (n, 3, 3))
        if jrot: rot = rot @ euler(*(R.normal(0, jrot, (3, n))))
        if jit: c = c + R.normal(0, jit, (n, 3))
        mn = size.min(1); b = np.minimum(.18 * mn, .012) if bevel is None else np.minimum(np.broadcast_to(bevel, n), .49 * mn)
        t = np.broadcast_to(np.asarray(tint, float), (n, 3)) * np.exp(R.normal(0, var, (n, 1))) * np.exp(R.normal(0, var * .25, (n, 3)))
        s.c.append(c); s.h.append(size / 2); s.r.append(np.array(rot)); s.b.append(b); s.t.append(t); s.m += [mat] * n; s.g.append(g); s.q.append(R.random(n))
        return s
    def n(s): return sum(len(x) for x in s.c)
    def xform(s, M=np.eye(3), t=(0, 0, 0), k=1.):
        s.c = [(np.asarray(M) @ (x * k).T).T + np.asarray(t) for x in s.c]; s.h = [x * k for x in s.h]; s.b = [x * k for x in s.b]; s.r = [np.asarray(M) @ x for x in s.r]; return s
    def join(s, o):
        for k in "chrbtgq": getattr(s, k).extend(getattr(o, k))
        s.m += o.m; return s
    def build(s, name, coll=None):
        c, h, r, b, t, g, q = (np.concatenate(getattr(s, k)) for k in "chrbtgq"); n = len(c); mats = sorted(set(s.m)); mi = np.array([mats.index(x) for x in s.m])
        if s.seg == 2: V, N, F, A = T2; T = np.zeros((0, 3), int)
        else: V, N, F, A, T = T1
        nv = len(V); bb = b[:, None, None]
        loc = V[None] * (h[:, None] - bb) + (N[None] * bb if s.seg == 2 else np.abs(N)[None] * V[None] * bb)
        P = np.einsum("nij,nvj->nvi", r, loc) + c[:, None]; NN = np.einsum("nij,vj->nvi", r, N)
        off = (np.arange(n) * nv)[:, None, None]
        fq = (F[None] + off).reshape(-1, 4); ft = (T[None] + off).reshape(-1, 3)
        nq, nt = len(F), len(T)
        me = bpy.data.meshes.new(name); me.vertices.add(n * nv); me.vertices.foreach_set("co", P.astype("f").ravel())
        li = np.concatenate([fq.ravel(), ft.ravel()]).astype("i"); me.loops.add(len(li)); me.loops.foreach_set("vertex_index", li)
        ls = np.concatenate([np.arange(len(fq)) * 4, len(fq) * 4 + np.arange(len(ft)) * 3]).astype("i"); me.polygons.add(len(ls)); me.polygons.foreach_set("loop_start", ls)
        me.polygons.foreach_set("material_index", np.concatenate([np.repeat(mi, nq), np.repeat(mi, nt)]).astype("i")); me.polygons.foreach_set("use_smooth", np.ones(len(ls), bool))
        # box-projected UVs in metres, u along the grain
        def uvs(faces, ax):
            m = faces.shape[1]; Lp = loc[:, faces.reshape(-1)].reshape(n, len(faces), m, 3); o = np.zeros((n, len(faces), m, 2))
            for gx in range(3):
                sel = np.where(g == gx)[0]
                if not len(sel): continue
                for f, a in enumerate(ax):
                    if a == gx: u, w = (gx + 1) % 3, (gx + 2) % 3
                    else: u, w = gx, 3 - gx - a
                    o[sel, f, :, 0] = Lp[sel, f, :, u]; o[sel, f, :, 1] = Lp[sel, f, :, w] + a * .37
            o += np.stack([q * 17.3, (q * 911.7) % 13.1], -1)[:, None, None]; return o.reshape(-1, 2)
        uv = [uvs(F, A)] + ([uvs(T, np.zeros(nt, int))] if nt else [])
        me.uv_layers.new(name="UVMap", do_init=False).data.foreach_set("uv", np.concatenate(uv).astype("f").ravel())
        a = me.attributes.new("tint", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.repeat(np.c_[t, np.ones(n)], nv, 0).astype("f").ravel())
        a = me.attributes.new("rnd", "FLOAT", "POINT"); a.data.foreach_set("value", np.repeat(q, nv).astype("f"))
        for m in mats: me.materials.append(M(m))
        me.update(calc_edges=True); me.normals_split_custom_set_from_vertices(NN.reshape(-1, 3).astype("f"))
        ob = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(ob); return ob

# ---------------------------------------------------------------- shapes made of blocks
def run(length, lo, hi):
    """random lengths that fill `length`"""
    o, s = [], 0.
    while s < length - lo * .6:
        l = R.uniform(lo, hi)
        if length - s - l < lo * .7: l = length - s
        o.append((s + l / 2, l)); s += l
    return np.array(o)
def wall(p, o, ux, uz, W, H, th, course, lo, hi, mat, tint=(1, 1, 1), holes=(), proud=.01, top=None, var=.16, jrot=.004, gap=.005, bevel=None, tints=None):
    """courses of blocks on a plane: origin o, along ux, up uz. holes=(x0,x1,z0,z1); top(x)->max height"""
    ux, uz = np.asarray(ux, float), np.asarray(uz, float); nn = np.cross(uz, ux); rot = np.stack([ux, nn, uz], -1); z = 0.
    while z < H - .02:
        h = R.uniform(*course) if np.ndim(course) else course; h = min(h, H - z)
        for x, l in run(W, lo, hi):
            segs = [(x - l / 2, x + l / 2)]
            for a, b, c, d in holes:
                if z + h * .5 > c and z + h * .5 < d:
                    ns = []
                    for s, e in segs:
                        if e <= a or s >= b: ns.append((s, e)); continue
                        if s < a: ns.append((s, a))
                        if e > b: ns.append((b, e))
                    segs = ns
            for s, e in segs:
                if e - s < .02: continue
                if top is not None and z + h * .5 > min(top(s), top(e)): 
                    xs = np.linspace(s, e, 9); ok = [v for v in xs if top(v) > z + h * .5]
                    if len(ok) < 2: continue
                    s, e = min(ok), max(ok)
                    if e - s < .03: continue
                d = R.uniform(-proud, proud); T = tint if tints is None else tints[R.integers(len(tints))]
                p.add(np.asarray(o) + ux * (s + e) / 2 + uz * (z + h / 2) + nn * d, (e - s, th, h), mat, T, rot, bevel, 0, jrot=jrot, var=var, gap=gap)
        z += h
def vox(p, f, lo, hi, cell, mat, tint=(1, 1, 1), M=None, t=(0, 0, 0), k=1., merge=.5, col=None, var=.08, gap=.06, jrot=.02, bevel=.22, shell=True, inside=0.):
    """sculpt: blocks fill f(x,y,z)<0. col(P)->tint array, merge joins neighbours into longer blocks"""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi - lo) / cell).astype(int); g = np.stack(np.meshgrid(*[lo[i] + (np.arange(n[i]) + .5) * cell for i in range(3)], indexing="ij"), -1)
    S = f(g[..., 0], g[..., 1], g[..., 2]) < inside; q = np.pad(S, 1); core = S.copy()
    for ax in range(3): core &= np.roll(q, 1, ax)[1:-1, 1:-1, 1:-1] & np.roll(q, -1, ax)[1:-1, 1:-1, 1:-1]
    K = S & ~core if shell else S; used = np.zeros_like(K); C, Z = [], []; order = np.argwhere(K); R.shuffle(order); C0 = col(g[K]) if col is not None else None
    ci = -np.ones(K.shape, int); ci[K] = np.arange(K.sum()); T = []
    for i in order:
        i = tuple(i)
        if used[i]: continue
        e = np.array(i); s = np.ones(3, int)
        if R.random() < merge:
            for ax in R.permutation(3)[:2]:
                sl = [slice(e[a], e[a] + s[a]) for a in range(3)]; sl[ax] = slice(e[ax] + s[ax], e[ax] + s[ax] + 1)
                if e[ax] + s[ax] < K.shape[ax] and K[tuple(sl)].all() and not used[tuple(sl)].any():
                    if C0 is not None and np.abs(C0[ci[tuple(sl)].ravel()] - C0[ci[i]]).max() > .06: continue
                    s[ax] += 1
        used[tuple(slice(e[a], e[a] + s[a]) for a in range(3))] = True
        C.append(lo + (e + s / 2) * cell); Z.append(s * cell); T.append(C0[ci[i]] if C0 is not None else tint)
    C, Z = np.array(C) * k, np.array(Z) * k; M = np.eye(3) if M is None else np.asarray(M, float)
    p.add((M @ C.T).T + np.asarray(t, float), Z, mat, np.array(T), M, bevel * cell * k, None, jrot=jrot, var=var, gap=gap * cell * k); return p
def rod(p, a, b, w, mat, tint=(1, 1, 1), lo=.08, hi=.2, h=None, var=.1, jrot=.01, gap=.003, bevel=None, up=(0, 0, 1)):
    """a beam made of blocks laid end to end from a to b"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); B = basis(d[None], up)[0]
    if hi >= L: p.add((a + b) / 2, (L, w, h or w), mat, tint, B, bevel, 0, jrot=jrot, var=var, gap=gap); return
    for x, l in run(L, lo, min(hi, L) if hi < L else L + 1): p.add(a + d / L * min(x, L), (min(l, L), w, h or w), mat, tint, B, bevel, 0, jrot=jrot, var=var, gap=gap)
def ell(cx, cy, cz, rx, ry, rz): return lambda x, y, z: np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2) - 1
def cyl(cx, cy, r, z0, z1): return lambda x, y, z: np.maximum(np.hypot(x - cx, y - cy) - r, np.maximum(z0 - z, z - z1))
def cap(a, b, r0, r1=None):
    a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1
    def f(x, y, z):
        q = np.stack([x, y, z], -1) - a; d = b - a; h = np.clip((q @ d) / (d @ d), 0, 1); return np.linalg.norm(q - h[..., None] * d, axis=-1) - (r0 + (r1 - r0) * h)
    return f
def union(*fs): return lambda x, y, z: np.minimum.reduce([f(x, y, z) for f in fs])
def minus(a, b): return lambda x, y, z: np.maximum(a(x, y, z), -b(x, y, z))

# ---------------------------------------------------------------- materials
MATS = {}
def M(n):
    if n not in MATS: MATS[n] = make(n)
    return MATS[n]
class NT:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.n("ShaderNodeOutputMaterial")
    def n(s, ty, inp=None, **kw):
        x = s.t.nodes.new(ty)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (inp or {}).items(): s.put(x.inputs[k], v)
        return x
    def put(s, i, v):
        if hasattr(v, "node") and hasattr(v, "is_output"): s.t.links.new(v, i)
        else: i.default_value = v if not (isinstance(v, tuple) and len(v) == 3 and i.type == "RGBA") else (*v, 1)
    def math(s, op, a, b=0., c=None, clamp=False):
        x = s.n("ShaderNodeMath", operation=op, use_clamp=clamp); s.put(x.inputs[0], a); s.put(x.inputs[1], b)
        if c is not None: s.put(x.inputs[2], c)
        return x.outputs[0]
    def mix(s, f, a, b, mode="MIX"):
        x = s.n("ShaderNodeMix", data_type="RGBA", blend_type=mode); s.put(x.inputs[0], f); s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def attr(s, n, out="Fac", typ="GEOMETRY"): return s.n("ShaderNodeAttribute", attribute_name=n, attribute_type=typ).outputs[out]
    def ramp(s, f, *st):
        x = s.n("ShaderNodeValToRGB", {"Fac": f}); e = x.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for k, (p, c) in zip(e, st): k.position = p; k.color = (*c, 1) if np.ndim(c) else (c, c, c, 1)
        return x.outputs[0]
    def noise(s, scale, detail=3., vec=None, rough=.55, dist=0.): return s.n("ShaderNodeTexNoise", {"Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist, **({"Vector": vec} if vec is not None else {})}).outputs["Fac"]
    def pos(s): return s.n("ShaderNodeNewGeometry").outputs["Position"]
    def img(s, k, uv, srgb=True):
        i = bpy.data.images.load(k if "/" in k else f"{TEX}/{k}.jpg", check_existing=True)
        if not srgb: i.colorspace_settings.name = "Non-Color"
        return s.n("ShaderNodeTexImage", {"Vector": uv}, image=i, interpolation="Linear").outputs[0]
    def uv(s, k): return s.n("ShaderNodeMapping", {"Vector": s.n("ShaderNodeUVMap", uv_map="UVMap").outputs[0], "Scale": (k, k, k)}).outputs[0]
    def bump(s, h, st, dist=.002, nrm=None): return s.n("ShaderNodeBump", {"Height": h, "Strength": st, "Distance": dist, **({"Normal": nrm} if nrm is not None else {})}).outputs[0]
    def done(s, sh): s.t.links.new(sh, s.out.inputs[0]); return s.m
    def pbr(s, **k): return s.n("ShaderNodeBsdfPrincipled", {a.replace("_", " "): v for a, v in k.items()}).outputs[0]

def textured(name, tex, scale, gain=(1, 1, 1), rough=(.35, .75), bump=.4, dist=.002, coat=0., sheen=0., contrast=1., moss=False, spec=.5, dust=0.):
    t = NT(name); uv = t.uv(scale); c = t.img(tex + "_d", uv); lum = t.n("ShaderNodeRGBToBW", {"Color": c}).outputs[0]
    if contrast != 1: c = t.n("ShaderNodeGamma", {"Color": c, "Gamma": contrast}).outputs[0]
    c = t.mix(1., c, t.mix(1., t.attr("tint", "Color"), gain, "MULTIPLY"), "MULTIPLY"); r = t.img(tex + "_r", uv, False); r = t.n("ShaderNodeMapRange", {"Value": r, "To Min": rough[0], "To Max": rough[1]}).outputs[0]
    P = t.pos(); wear = t.noise(5., 4., P); r = t.math("ADD", r, t.math("MULTIPLY", t.math("SUBTRACT", wear, .5), .35), clamp=True); h = lum
    if moss:
        up = t.n("ShaderNodeSeparateXYZ", {"Vector": t.n("ShaderNodeNewGeometry").outputs["Normal"]}).outputs[2]; f = t.math("ADD", t.math("MULTIPLY", up, .55), t.noise(3.1, 5., P)); f = t.ramp(f, (.72, 0.), (.86, 1.))
        g = t.mix(t.noise(38., 3., P), (.030, .042, .012), (.115, .125, .035)); c = t.mix(f, c, g); r = t.mix(f, r, (.95, .95, .95)); h = t.math("ADD", h, t.math("MULTIPLY", f, t.noise(120., 3., P)))
    k = dict(Base_Color=c, Roughness=r, Normal=t.bump(h, bump, dist), Specular_IOR_Level=spec)
    if coat: k.update(Coat_Weight=coat, Coat_Roughness=.18)
    if sheen: k.update(Sheen_Weight=sheen, Sheen_Roughness=.45)
    return t.done(t.pbr(**k))
def plain(name, rough=.45, metal=0., bump=.15, coat=0., sheen=0., spec=.5):
    t = NT(name); P = t.pos(); n = t.noise(26., 5., P); c = t.mix(t.math("MULTIPLY", n, .35), t.attr("tint", "Color"), (.05, .04, .03)); r = t.math("ADD", rough - .15, t.math("MULTIPLY", n, .3))
    k = dict(Base_Color=c, Roughness=r, Metallic=metal, Normal=t.bump(t.noise(140., 3., P), bump, .001), Specular_IOR_Level=spec)
    if coat: k.update(Coat_Weight=coat, Coat_Roughness=.12)
    if sheen: k.update(Sheen_Weight=sheen, Sheen_Roughness=.4)
    return t.done(t.pbr(**k))
def make(n):
    if n == "koa": return textured(n, "rosewood_veneer_02", .9, (.98, .98, .74), (.24, .55), .45, .0012, coat=.15, contrast=1.75)
    if n == "koared": return textured(n, "rosewood_veneer1", .8, (1.15, 1.0, .85), (.22, .5), .35, .0012, coat=.2, contrast=1.15)
    if n == "walnut": return textured(n, "black_walnut_veneer_02", .8, (.92, .67, .48), (.32, .62), .5, .002, contrast=1.6)
    if n == "teak": return textured(n, "teak_veneer", .9, (.82, .66, .48), (.3, .6), .35, .0012, coat=.08, contrast=1.4)
    if n == "deck": return textured(n, "teak_veneer", .8, (.42, .36, .30), (.55, .9), .8, .003, contrast=1.7)
    if n == "basalt": return textured(n, "seaside_rock", 1.3, (2.3, 2.1, 1.95), (.5, .95), .9, .006, contrast=1.05)
    if n == "basaltmoss": return textured(n, "seaside_rock", 1.1, (2.0, 1.9, 1.75), (.5, .95), .9, .008, moss=True)
    if n == "lichen": return textured(n, "lichen_rock", .8, (1, 1, 1), (.6, .95), .9, .006, moss=True)
    if n == "linen": return textured(n, "rough_linen", 2.4, (1, 1, 1), (.8, 1.), .6, .0015, sheen=.05, spec=.2)
    if n == "hess": return textured(n, "hessian_230", 2.2, (1, 1, 1), (.8, 1.), .7, .0015, sheen=.2, spec=.2)
    if n == "leather": return textured(n, "brown_leather", 2.2, (1, 1, 1), (.35, .7), .5, .001)
    if n == "bark": return textured(n, "palm_tree_bark", .7, (.8, .72, .62), (.7, 1.), .9, .006, contrast=1.3)
    if n == "paint": return plain(n, .42, coat=.12)
    if n == "matte": return plain(n, .8, sheen=.15, spec=.3)
    if n == "fur": return plain(n, .85, sheen=.8, spec=.15, bump=.6)
    if n == "brass": return plain(n, .3, 1., .08)
    if n == "iron": return plain(n, .52, .85, .4)
    if n == "steel": return plain(n, .3, 1., .06)
    if n == "rubber": return plain(n, .75, 0., .3)
    if n == "core": t = NT(n); return t.done(t.pbr(Base_Color=(.012, .009, .007), Roughness=1.))
    if n == "ember":
        t = NT(n); f = t.math("ADD", t.noise(14., 4., t.pos()), t.math("MULTIPLY", t.math("SUBTRACT", t.attr("rnd"), .5), .5)); e = t.ramp(f, (.45, (0, 0, 0)), (.58, (1., .10, .008)), (.75, (1., .36, .06)))
        return t.done(t.pbr(Base_Color=(.02, .015, .012), Roughness=.95, Emission_Color=e, Emission_Strength=2.6))
    if n == "flame":   # tint = colour already scaled by heat
        t = NT(n); lw = t.n("ShaderNodeLayerWeight", {"Blend": .35}).outputs["Facing"]; e = t.n("ShaderNodeEmission", {"Color": t.attr("tint", "Color"), "Strength": 1.}).outputs[0]
        m = t.n("ShaderNodeMixShader", {0: t.math("ADD", .30, t.math("MULTIPLY", lw, .6)), 1: e, 2: t.n("ShaderNodeBsdfTransparent").outputs[0]}).outputs[0]; r = t.done(m); r.cycles.emission_sampling = "NONE"; return r
    if n == "glow":
        t = NT(n); r = t.done(t.n("ShaderNodeEmission", {"Color": t.attr("tint", "Color"), "Strength": 1.}).outputs[0]); r.cycles.emission_sampling = "NONE"; return r
    if n in ("glass", "pane"):
        t = NT(n); P = t.pos(); b = t.bump(t.noise(9. if n == "pane" else 30., 2., P), .5 if n == "pane" else .15, .01 if n == "pane" else .002); g = t.n("ShaderNodeBsdfGlass", {"Color": (.93, .97, .95), "Roughness": .02, "IOR": 1.45 if n == "glass" else 1.25, "Normal": b}).outputs[0]
        lp = t.n("ShaderNodeLightPath"); m = t.n("ShaderNodeMixShader", {0: t.math("MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"]), 1: g, 2: t.n("ShaderNodeBsdfTransparent", {"Color": (.92, .96, .95)}).outputs[0]}).outputs[0]; return t.done(m)
    if n == "map":
        t = NT(n); c = t.img(os.environ["HOME_OUT"] + "/map.png", t.n("ShaderNodeUVMap", uv_map="UVMap").outputs[0]); return t.done(t.pbr(Base_Color=c, Roughness=.9, Specular_IOR_Level=.2, Normal=t.bump(t.noise(60., 4., t.pos()), .25, .002)))
    if n == "leaf":
        t = NT(n); c = t.attr("tint", "Color"); P = t.pos(); c = t.mix(t.math("MULTIPLY", t.noise(20., 2., P), .4), c, (.02, .03, .008)); d = t.pbr(Base_Color=c, Roughness=.55, Specular_IOR_Level=.35); tr = t.n("ShaderNodeBsdfTranslucent", {"Color": t.mix(1., c, (1.7, 1.65, .7), "MULTIPLY")}).outputs[0]
        return t.done(t.n("ShaderNodeMixShader", {0: .38, 1: d, 2: tr}).outputs[0])
    if n == "land":     # tint is the top colour; the sides go to earth and stone
        t = NT(n); P = t.pos(); c = t.attr("tint", "Color"); up = t.n("ShaderNodeSeparateXYZ", {"Vector": t.n("ShaderNodeNewGeometry").outputs["Normal"]}).outputs[2]; uv = t.uv(.32); rock = t.img("lichen_rock_d", uv); fine = t.noise(1.7, 6., P, .65)
        f = t.ramp(t.math("ADD", up, t.math("MULTIPLY", t.math("SUBTRACT", fine, .5), 1.1)), (.18, 0.), (.52, 1.)); side = t.mix(.30, t.mix(1., c, t.mix(1., rock, (3.4, 3.4, 3.4), "MULTIPLY"), "MULTIPLY"), c); top = t.mix(1., c, t.ramp(fine, (.3, (.62, .60, .55)), (.7, (1.35, 1.32, 1.2))), "MULTIPLY"); c = t.mix(f, side, top)
        return t.done(t.pbr(Base_Color=c, Roughness=.92, Specular_IOR_Level=.25, Normal=t.bump(t.math("ADD", fine, t.n("ShaderNodeRGBToBW", {"Color": rock}).outputs[0]), .7, .05)))
    if n == "ileaf":    # leaf blocks on scattered plants: colour from the plant times the block
        t = NT(n); c = t.mix(1., t.attr("tint", "Color"), t.attr("itint", "Color", "INSTANCER"), "MULTIPLY"); d = t.pbr(Base_Color=c, Roughness=.72, Specular_IOR_Level=.12); tr = t.n("ShaderNodeBsdfTranslucent", {"Color": t.mix(1., c, (1.9, 1.8, .7), "MULTIPLY")}).outputs[0]
        return t.done(t.n("ShaderNodeMixShader", {0: .42, 1: d, 2: tr}).outputs[0])
    if n == "water":
        t = NT(n); P = t.pos(); far = t.math("MULTIPLY", t.n("ShaderNodeCameraData").outputs["View Distance"], 1 / 70., clamp=True); near = t.math("SUBTRACT", 1., far); a = t.noise(.9, 2., P, .5, .4); b = t.noise(4.5, 1.5, P); w = t.attr("rough"); h = t.math("ADD", a, t.math("MULTIPLY", b, t.math("MULTIPLY", t.math("MULTIPLY", w, .7), t.math("MULTIPLY", near, near))))   # small ripples fade with distance, where they would only sparkle
        c = t.mix(t.math("MULTIPLY", w, t.math("MULTIPLY", t.math("MULTIPLY", near, .7), t.ramp(t.noise(1.6, 3., P, .6, 1.), (.56, 0.), (.74, 1.)))), (.016, .030, .022), (.72, .78, .76)); return t.done(t.pbr(Base_Color=c, Roughness=t.math("ADD", t.math("ADD", .05, t.math("MULTIPLY", far, .13)), t.math("MULTIPLY", w, .10)), IOR=1.33, Specular_IOR_Level=.6, Normal=t.bump(h, t.math("ADD", .06, t.math("MULTIPLY", w, .7)), .25)))
    if n == "sea":
        t = NT(n); P = t.pos(); S = t.n("ShaderNodeMapping", {"Vector": P, "Scale": (.6, 1., 1.)}).outputs[0]; h = t.math("ADD", t.math("ADD", t.noise(.035, 3., S), t.math("MULTIPLY", t.noise(.16, 4., S), .35)), t.math("MULTIPLY", t.noise(1.0, 3., S), .09))
        return t.done(t.pbr(Base_Color=(.012, .045, .055), Roughness=.13, IOR=1.33, Normal=t.bump(h, .55, 4.)))
    if n == "fall":
        t = NT(n); c = t.attr("tint", "Color"); d = t.pbr(Base_Color=c, Roughness=.6); tr = t.n("ShaderNodeBsdfTranslucent", {"Color": c}).outputs[0]; m = t.n("ShaderNodeMixShader", {0: .5, 1: d, 2: tr}).outputs[0]; S = t.n("ShaderNodeMapping", {"Vector": t.pos(), "Scale": (2.2, 2.2, .12)}).outputs[0]
        return t.done(t.n("ShaderNodeMixShader", {0: t.ramp(t.noise(1.6, 4., S, .7), (.30, 0.), (.52, .97)), 1: t.n("ShaderNodeBsdfTransparent").outputs[0], 2: m}).outputs[0])
    raise KeyError(n)

def light(kind, name, loc, power, color, size=.1, look=None, **kw):
    d = bpy.data.lights.new(name, kind); d.energy = power; d.color = color
    if kind == "SUN": d.angle = size
    elif kind == "AREA": d.shape = "RECTANGLE"; d.size, d.size_y = size
    else: d.shadow_soft_size = size
    for k, v in kw.items(): setattr(d, k, v)
    o = bpy.data.objects.new(name, d); o.location = loc
    if look is not None:
        from mathutils import Vector; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = o.visible_transmission = False; bpy.context.scene.collection.objects.link(o); return o
