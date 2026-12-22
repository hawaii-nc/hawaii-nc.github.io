"""The map on the wall: ink on paper, traced from the same height function as the valley. Also writes the line art used on the page."""
import numpy as np, sys, json
from PIL import Image, ImageDraw, ImageFilter
import land as L
out = sys.argv[1]; W, Ht, S = 1800, 1240, 2; rng = np.random.default_rng(3)
x0, x1, y0, y1 = -290, 290, -34, 540
def px(x, y): return 90 + (y - y0) / (y1 - y0) * (W - 180), 80 + (x - x0) / (x1 - x0) * (Ht - 160)   # the house on the left, the sea on the right, as you would hold it walking out
yy, xx = np.mgrid[y0:y1:2., x0:x1:2.]; Z = L.H(xx, yy); import cv2
n = np.array([[L.fbm(i / 90., j / 90., 5, 5) for i in (0,)] for j in (0,)])
g = np.mgrid[0:Ht * S:1, 0:W * S:1].astype("f4"); small = L.fbm(g[1][::4, ::4] / 260, g[0][::4, ::4] / 260, 5, 3); fib = L.fbm(g[1][::4, ::4] / 14, g[0][::4, ::4] / 5, 3, 8)
p = np.clip(.80 + .16 * (small - .5) + .07 * (fib - .5), 0, 1); e = np.minimum.reduce([g[1][::4, ::4], g[0][::4, ::4], W * S - g[1][::4, ::4], Ht * S - g[0][::4, ::4]]) / 160; p = p * (1 - .28 * np.exp(-e))
im = Image.fromarray((np.stack([p * 1.02, p * .89, p * .68], -1).clip(0, 1) * 255).astype("u1")).resize((W * S, Ht * S), 3); d = ImageDraw.Draw(im, "RGBA")
INK = (52, 34, 22)
def wob(P, a=1.6, f=.02):
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = rng.random() * 99; return P + a * np.c_[L.vn(s * f, k) - .5, L.vn(s * f, k + 50) - .5] * 2
def ink(P, w=2.4, a=235, c=INK, wb=1.6):
    P = wob(P, wb) * S
    for i in range(len(P) - 1):
        ww = 1.55 * w * S * (.72 + .55 * L.vn(i * .13, w)); d.line([tuple(P[i]), tuple(P[i + 1])], fill=(*c, a), width=max(1, int(round(ww))))
        r = ww / 2; d.ellipse([P[i][0] - r, P[i][1] - r, P[i][0] + r, P[i][1] + r], fill=(*c, a))
paths = {}
def contour(level, minlen=26):
    m = (Z > level).astype("u1"); cs, _ = cv2.findContours(cv2.resize(m * 255, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC) // 128, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE); r = []
    for c in cs:
        c = c[:, 0].astype(float) / 2
        if len(c) < minlen * 2: continue
        k = np.ones(9) / 9; q = np.c_[np.convolve(np.r_[c[-4:, 0], c[:, 0], c[:4, 0]], k, "valid"), np.convolve(np.r_[c[-4:, 1], c[:, 1], c[:4, 1]], k, "valid")][::4]
        X, Y = x0 + q[:, 0] * 2, y0 + q[:, 1] * 2; ok = (X > x0 + 5) & (X < x1 - 5) & (Y > y0 + 5) & (Y < y1 - 5); r += [seg for seg in np.split(np.c_[X, Y], np.where(~ok)[0]) if len(seg[1:]) > 8]
    return [s[1:] for s in r]
coast = contour(L.SEA + .4); paths["coast"] = coast
sea = Image.new("L", im.size, 0); sd = ImageDraw.Draw(sea)
for k in range(1, 5):                                        # shore lines, fading out to sea
    m = cv2.dilate((Z > L.SEA + .4).astype("u1"), np.ones((3, 3), "u1"), iterations=4 * k + k * k); cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    for c in cs:
        c = c[:, 0].astype(float)[::3]; X, Y = x0 + c[:, 0] * 2, y0 + c[:, 1] * 2; ok = (X > x0 + 8) & (X < x1 - 8) & (Y < y1 - 8)
        for sg in np.split(np.c_[X, Y], np.where(~ok)[0]):
            if len(sg) > 12: ink([px(*q) for q in sg[1:]], 1.2, 120 - 22 * k, (70, 74, 78), 2)
for c in coast: ink([px(*q) for q in c], 3.6)
for lv, w, a in [(6, 1.3, 120), (30, 1.3, 130), (62, 1.5, 150), (98, 1.7, 170), (132, 2.2, 215)]:
    cs = contour(lv); paths[f"c{lv}"] = cs
    for c in cs: ink([px(*q) for q in c], w, a, (74, 50, 32), 1.2)
gx, gy = np.gradient(Z, axis=1) / 2, np.gradient(Z, axis=0) / 2                    # hachures down the steep faces
for _ in range(5200):
    i, j = rng.integers(4, Z.shape[0] - 4), rng.integers(4, Z.shape[1] - 4); s = np.hypot(gx[i, j], gy[i, j])
    if s < .9 or Z[i, j] < 8 or rng.random() > (s - .6) * .7: continue
    a = np.array([xx[i, j], yy[i, j]]); v = -np.array([gx[i, j], gy[i, j]]) / s * rng.uniform(4, 9); ink([px(*(a + v * t)) for t in (0, .5, 1)], 1.1, 150, (60, 40, 26), .6)
st = L.STREAM[::2]
for o in (-1.7, 1.7): ink([px(x + o, y) for x, y in st], 1.7, 200, (44, 66, 82), 1)
pa = L.PATH[::3]
for i in range(0, len(pa) - 1, 1):
    if i % 3 < 2: ink([px(*pa[i]), px(*pa[i + 1])], 3., 230, (150, 52, 24), .5)
paths["stream"] = [st]; paths["path"] = [pa]
for x in np.arange(-44, 2, 2.6):                              # terraces
    for y in np.arange(34, 96, 2.6):
        ins, c, w, e = L.loi(x, y)
        if ins and e < 1.4: a = px(x, y); r = 1.5 * S; d.ellipse([a[0] * S - r, a[1] * S - r, a[0] * S + r, a[1] * S + r], fill=(62, 74, 34, 170))
def glyph(x, y, segs, k=1., w=2.6):
    a = np.array(px(x, y))
    for s in segs: ink(a + np.array(s, float) * k, w, 245, INK, .7)
glyph(0, 0, [[(-17, 0), (-17, -16), (0, -31), (17, -16), (17, 0), (-17, 0)], [(-4, 0), (-4, -11), (5, -11), (5, 0)], [(8, -25), (8, -34), (13, -34), (13, -20)]], 1.25)
glyph(44, 470, [[(-7, 0), (-4, -36), (4, -36), (7, 0), (-7, 0)], [(-6, -36), (6, -36), (5, -46), (-5, -46), (-6, -36)], [(-20, -44), (-10, -42)], [(10, -42), (20, -44)], [(-18, -54), (-9, -48)], [(9, -48), (18, -54)]], 1.2)
glyph(70, 190, [[(-22, 0), (-22, -22), (-14, -22), (-14, 0)], [(-14, -14), (-8, -21), (0, -21), (6, -14)], [(6, 0), (6, -24), (13, -20), (13, 0)], [(20, 0), (20, -8), (27, -8), (27, 0)]], 1.2)
for (y, k) in L.FALLS: xl = float(L.left_x(y)); glyph(xl - 14, y, [[(o, -16), (o + 1, 14)] for o in (-4, 0, 4)] + [[(-12, 20), (-6, 17), (0, 20), (6, 17), (12, 20)]], 1., 1.8)
for _ in range(330):                                         # little trees
    x, y = rng.uniform(-90, 120), rng.uniform(40, 400)
    if L.H(x, y) > 14 or L.dist(L.STREAM, x, y) < 7 or L.dist(L.PATH, x, y) < 7 or L.loi(x, y)[0] or L.fbm(x / 40, y / 40, 3, 6) < .5: continue
    glyph(x, y, [[(-4, 0), (-5, -5), (0, -10), (5, -5), (4, 0)], [(0, 0), (0, 4)]], .9, 1.4)
c = np.array([W - 200, 1040.]); ink([c + 62 * np.array([np.cos(t), np.sin(t)]) for t in np.linspace(0, 6.4, 60)], 2.2)   # compass
for a, r in [(0, 88), (np.pi / 2, 58), (np.pi, 58), (-np.pi / 2, 58)]: v = np.array([np.cos(a), np.sin(a)]); u = np.array([-v[1], v[0]]); ink([c, c + u * 9 + v * 12, c + v * r, c - u * 9 + v * 12, c], 2.2)
for a in range(4): q = [(40, 40), (W - 40, 40), (W - 40, Ht - 40), (40, Ht - 40), (40, 40)][a:a + 2]; ink(np.linspace(q[0], q[1], 60), 3.2, 230); q = np.array(q, float); q = q + np.sign(np.array([W / 2, Ht / 2]) - q) * 11; ink(np.linspace(q[0], q[1], 60), 1.4, 200)
im = im.filter(ImageFilter.GaussianBlur(.9)); a = np.asarray(im).astype("f4") / 255
f = np.ones((Ht * S, W * S), "f4")                            # fold creases
for v in (.33, .66): q = np.abs(g[1] / (W * S) - v) * W * S; f *= 1 - .14 * np.exp(-(q / 5) ** 2); f *= 1 + .05 * np.exp(-((q - 10) / 8) ** 2)
q = np.abs(g[0] / (Ht * S) - .5) * Ht * S; f *= 1 - .14 * np.exp(-(q / 5) ** 2)
Image.fromarray(((a * f[..., None]).clip(0, 1) * 255).astype("u1")).resize((W, Ht), 1).save(out + "/map.png")
def svg(f):
    """the same drawing as light line art for the page (viewBox in map pixels / 1.5)"""
    k = 1 / 1.5; o = []; simp = lambda P, e: cv2.approxPolyDP(np.asarray(P, "f4")[:, None] * 10, e * 10, False)[:, 0] / 10; pt = lambda P: "M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in P)
    def grp(cs, w, op, e=.7, col="#4a2f1c"): d = "".join(pt(simp(wob(np.array([px(*q) for q in c]), 1.2) * k, e)) for c in cs if len(c) > 5); o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" stroke-linejoin="round" stroke-linecap="round"/>')
    grp(coast, 2.6, .9); [grp(paths[f"c{l}"], w, a) for l, w, a in ((6, .9, .45), (30, .9, .5), (62, 1, .55), (98, 1.1, .6), (132, 1.4, .8)) if f"c{l}" in paths]; grp([L.STREAM[::3] + (s, 0) for s in (-2., 2.)], 1.2, .8, .5, "#3f5f70"); h = []
    r2 = np.random.default_rng(5)
    for _ in range(2600):
        i, j = r2.integers(4, Z.shape[0] - 4), r2.integers(4, Z.shape[1] - 4); s = np.hypot(gx[i, j], gy[i, j])
        if s < .9 or Z[i, j] < 8 or r2.random() > (s - .6) * .5: continue
        a = np.array([xx[i, j], yy[i, j]]); v = -np.array([gx[i, j], gy[i, j]]) / s * r2.uniform(4, 9); h.append(pt([np.array(px(*a)) * k, np.array(px(*(a + v))) * k]))
    o.append(f'<path d="{"".join(h)}" fill="none" stroke="#4a2f1c" stroke-width=".8" stroke-opacity=".5" stroke-linecap="round"/>'); t = []
    for _ in range(420):
        x, y = r2.uniform(-90, 120), r2.uniform(40, 400)
        if L.H(x, y) > 14 or L.dist(L.STREAM, x, y) < 8 or L.dist(L.PATH, x, y) < 12 or L.loi(x, y)[0] or L.fbm(x / 40, y / 40, 3, 6) < .5: continue
        a, b = np.array(px(x, y)) * k; t.append(f"M{a-3:.0f} {b:.0f}q-2-4 3-7q5 3 3 7m-3 0v3")
    o.append(f'<path d="{"".join(t)}" fill="none" stroke="#4a5226" stroke-width="1.1" stroke-opacity=".8"/>'); q = []
    for x in np.arange(-44, 2, 3.2):
        for y in np.arange(34, 96, 3.2):
            ins, c_, w_, e_ = L.loi(x, y)
            if ins and e_ < 1.7: a, b = np.array(px(x, y)) * k; q.append(f"M{a:.0f} {b:.0f}h.1")
    o.append(f'<path d="{"".join(q)}" fill="none" stroke="#4a5226" stroke-width="2.2" stroke-linecap="round" stroke-opacity=".75"/>'); w = []
    for (y, _) in L.FALLS: a, b = np.array(px(float(L.left_x(y)) - 10, y)) * k; w.append("".join(f"M{a+s:.0f} {b-13:.0f}v24" for s in (-4, 0, 4)) + f"M{a-10:.0f} {b+15:.0f}q5-3 10 0t10 0")
    o.append(f'<path d="{"".join(w)}" fill="none" stroke="#3f5f70" stroke-width="1.6" stroke-linecap="round"/>')
    y_ = [int(v) for v in np.array([px(-205, 0)[1], px(175, 0)[1]]) * k]; open(f, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {y_[0]} {W*k:.0f} {y_[1]-y_[0]}">' + "".join(o) + "</svg>")
    P = [np.array(px(*q)) * k for q in L.PATH[::4]]; print("viewBox", 0, y_[0], round(W * k), y_[1] - y_[0]); print("trail", pt(simp(P, .8)).replace(" ", ",")); print("stops", {n: [round(float(v)) for v in np.array(px(*c)) * k] for n, c in dict(house=(0, 0), bridge=(6.6, 33), ruins=(70, 190), light=(44, 470)).items()}, "paths at", [round(float(v)) for v in np.array(px(20, 60)) * k])
if len(sys.argv) > 2: svg(sys.argv[2])
json.dump({k: [np.round(np.asarray(s), 1).tolist() for s in v] for k, v in paths.items()}, open(out + "/map.json", "w"))
