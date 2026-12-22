"""Section pictures that need their own set. blender -b -P still.py -- camp|night W H spp out [json camera overrides]"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import time; T0 = time.time(); import bpy; a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
import land as L; what = a[0]; L.CAMP = what == "camp"; L.RIDGE = 24. if what == "night" else 120.
from house import *; import world, rig; from kit import *
OUT = os.environ["HOME_OUT"] + "/"; sc = bpy.context.scene

def camp():
    """midday by the first fall: a tent, a fire gone low, the rover back from a walk and the drone up looking at the water"""
    F, Z = L.FALLS[0], L.CAMP_Z; v = L.HOME - np.array(F[:2]); v /= np.hypot(*v); s_ = np.array([v[1], -v[0]]); W = lambda g, s: np.array([F[0], F[1]]) + v * g + s_ * s; G = lambda g, s: np.r_[W(g, s), float(world.H(*[np.array([q]) for q in W(g, s)])[0])]; yaw = np.arctan2(v[1], v[0])     # local +x looks back towards the valley
    world.VIEW.update(c=tuple(W(44, 5)), az=float(np.degrees(np.arctan2(-v[0], -v[1]))), half=50., near=44.); world.OFF[:] = [W(30, 0)[0] - 0, W(30, 0)[1] - 24]
    for g in range(16, 48, 4): world.KEEP.append((*W(g, 2.5 + (g - 16) * .08), 6.5))
    for g in range(22, 62, 6): world.KEEP += [(*W(g, -6), 6.), (*W(g, 1), 7.5)] if g > 40 else [(*W(g, -5), 5.)]
    world.BARE += [(*W(28.6, 1.5), 1.7), (*W(27.2, 2.6), 1.3), (*W(25.4, 2.9), 1.2), (*W(23.3, 2.4), 1.5), (*W(30.4, .9), 1.2), (*W(31.9, .7), 1.15), (*W(33.2, .6), .9), (*W(26.6, 1.5), 1.2), (*W(27.6, .4), 1.1)]
    world.terrain(); world.bed(); C = world.plants(); world.foliage(C); world.falls()
    # white water: a churned mound where the fall lands, breaking up into drifting foam
    q = Pile(1); rf = np.random.default_rng(21); n = 1500; rr = np.abs(rf.normal(0, 1.9, n)); t = rf.uniform(0, 2 * pi, n); g, s = 5.6 + rr * np.cos(t) * .9, rr * np.sin(t) * 1.35; hb = .55 * np.exp(-(rr / 1.25) ** 2) * rf.uniform(.2, 1., n); sz = rf.uniform(.09, .30, n) * (.6 + .6 * np.exp(-rr / 1.8)); P = np.array([W(a, b) for a, b in zip(g, s)]); q.add(np.c_[P, Z + .01 + hb], np.c_[sz, sz * rf.uniform(.6, 1., n), sz * .30 + hb * .35], "matte", (.80, .86, .88), rz(rf.random(n) * 3), .02, 2, var=.05)
    n = 900; rr = 3. + np.abs(rf.normal(0, 2.6, n)); t = rf.uniform(0, 2 * pi, n); g, s = 5.6 + rr * np.cos(t), rr * np.sin(t); ok = (np.hypot(g - 10, s) < 8.6) & (L.fbm(g * .8, s * .8, 3, 31) > .52); P = np.array([W(a, b) for a, b in zip(g[ok], s[ok])]); sz = rf.uniform(.05, .17, ok.sum()); q.add(np.c_[P, np.full(ok.sum(), Z + .006)], np.c_[sz, sz * .8, sz * .18], "matte", (.74, .81, .83), rz(rf.random(ok.sum()) * 3), .01, 2, var=.06); q.build("foam")
    # pool and brook
    n = 72; V = [(*W(10, 0), Z)]; [V.append((*W(10 + r * np.cos(t), r * np.sin(t)), Z)) for r in (4, 8, 12.5) for t in np.arange(n) * 2 * pi / n]; Fc = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)] + [(1 + k * n + i, 1 + k * n + (i + 1) % n, 1 + (k + 1) * n + (i + 1) % n, 1 + (k + 1) * n + i) for k in range(2) for i in range(n)]; P_ = np.array(V); gg = L.gully(F, P_[:, 0], P_[:, 1])[0]; world.grid_mesh("pool", V, Fc, "water", np.clip(1.15 - gg / 9., .12, 1))
    gs = np.arange(14, 74, .8); V = [(*W(g, L.brook(g) + k * 1.05), Z - .02 - .012 * (g - 14)) for g in gs for k in (-2, -1, 0, 1, 2)]; world.grid_mesh("brook", V, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(len(gs) - 1) for j in range(4)], "water", np.full(len(V), .55))
    p = Pile(1); r_ = np.random.default_rng(5); P = []
    for t in np.linspace(-2.6, 2.6, 46): rr = 10.4 + r_.normal(0, .8); P.append(W(10 + rr * np.cos(t), rr * np.sin(t) / .92))
    for g in np.arange(16, 60, .55): P.append(W(g, L.brook(g) + r_.choice([-1, 1]) * r_.uniform(1.4, 2.4)))
    P += [W(g, s) for g, s in zip(r_.uniform(4, 15, 14), r_.normal(0, 5, 14))]; P = np.array(P); z = world.H(*P.T); world.scatter("camp_rock", C["rock"], np.c_[P, np.maximum(z, Z - .75) - .05], r_.uniform(.5, 1.7, len(P)), (1, 1, 1), tilt=.14)
    # trodden earth between the tent, the fire and the rover
    q = Pile(1); n = 520; c_ = np.array(world.BARE); i = rf.integers(0, len(c_), n); t = rf.uniform(0, 2 * pi, n); rr = c_[i, 2] * np.sqrt(rf.random(n)) * .95; P = c_[i, :2] + np.c_[rr * np.cos(t), rr * np.sin(t)]; sz = rf.uniform(.07, .26, n); q.add(np.c_[P, world.H(*P.T) - .005], np.c_[sz, sz * rf.uniform(.6, 1., n), np.full(n, .05)], "matte", (.33, .24, .145), rz(rf.random(n) * 3), .014, 2, var=.16); q.build("earth")
    # tent: a ridge pole, two slopes of small linen blocks, one flap tied back
    o = G(27.5, 6.2); o[2] -= .03; M = rz(yaw + .62); q = Pile(1); L_, w_, h_ = 2.7, 1.05, 1.55; c = .062; al = np.arctan2(h_, w_); ln = np.hypot(h_, w_)
    for sd in (-1, 1):
        u = np.array([0, sd * cos(al), -sin(al)]); nn = np.array([0, sd * sin(al), cos(al)]); B = np.stack([[1., 0, 0], np.cross(nn, [1., 0, 0]), nn], -1)
        for i in range(int(L_ / c)):
            for j in range(int(ln / c) + 2):
                sag = .055 * sin(pi * j * c / ln) * (1 + .6 * sin(i * .55)); k = (.45, .10, .03) if j in (18, 19, 20) else (.64, .40, .17); q.add(np.array([-L_ / 2 + (i + .5) * c, 0, h_ + .03]) + u * (j + .5) * c - nn * sag, (c * 1.01, c * 1.01, .026), "matte", k, B @ euler(R.normal(0, .02), R.normal(0, .02), 0), .007, var=.06)
    for sd in (-1, 1):
        for j in range(int(h_ / c)):
            wid = w_ * (1 - j * c / h_)
            for k in range(int(wid / c) + 1):
                if sd > 0 and k * c < .42 * (1 - .4 * j * c / h_) + .02: continue
                for m_ in (-1, 1): q.add((sd * (L_ / 2 - .03), m_ * (k + .5) * c * min(1, wid / (int(wid / c) + 1) / c), (j + .5) * c), (.026, c * 1.01, c * 1.01), "matte", (.58, .35, .14), euler(0, 0, R.normal(0, .02)), .007, var=.06)
    rod(q, (-L_ / 2 - .25, 0, h_ + .01), (L_ / 2 + .25, 0, h_ + .01), .05, "bark", (.8, .7, .55), .2, .4)
    for sx in (-1, 1): rod(q, (sx * (L_ / 2 + .12), 0, -.1), (sx * (L_ / 2 + .12), 0, h_ + .1), .055, "bark", (.8, .7, .55), .2, .4)
    for sx in (-1, 1):
        for sy in (-1, 1): rod(q, (sx * L_ / 2, sy * w_, .05), (sx * (L_ / 2 + .35), sy * (w_ + .55), -.02), .014, "hess", (.6, .5, .3), .06, .1)
    n = 14; [q.add((L_ / 2 - .5 - .10 * i, y_, .06), (.095, .095, .07), "linen", ((.46, .06, .03), (.05, .115, .2), (.68, .34, .045))[(i // 2 + int(y_ * 10) // 2) % 3], None, .018) for i in range(16) for y_ in np.arange(-.3, .31, .1)]      # a quilt inside
    p.join(q.xform(M, o))
    # fire ring, logs, kettle on a tripod, seats
    f = G(23.2, 2.4); 
    for i in range(11): t = i * 2 * pi / 11; p.add(f + (.42 * cos(t), .42 * sin(t), .07), (.20, .16, .19), "basalt", (.8, .76, .72), rz(t) @ euler(R.normal(0, .15), R.normal(0, .15), 0), .035, var=.2)
    for i in range(5): t = i * 1.257; rod(p, f + (.30 * cos(t), .30 * sin(t), .05), f + (.02 * cos(t), .02 * sin(t), .28), .075, "bark", (.45, .36, .3), .1, .2)
    flames(4, tuple(f + (0, 0, .08))); light("POINT", "campfire", tuple(f + (0, 0, .35)), 260, (1., .5, .18), .12)
    tp = f + (0, 0, 1.35)
    for t in (.4, 2.5, 4.6): rod(p, f + (.62 * cos(t), .62 * sin(t), -.02), tp - (.05 * cos(t), .05 * sin(t), -.12), .038, "bark", (.8, .7, .55), .15, .3)
    rod(p, tp, f + (0, 0, .82), .010, "iron", (.05, .045, .04), .03, .05); vox(p, union(ell(0, 0, .072, .095, .095, .072), cyl(0, 0, .048, .135, .152), cyl(0, 0, .012, .152, .20), cap((.07, 0, .07), (.155, 0, .135), .020, .012)), (-.1, -.1, 0), (.18, .1, .21), .0118, "brass", (.62, .25, .10), merge=.4, var=.09, gap=.035, M=rz(1.), t=f + (0, 0, .62), k=1.15)
    for (g, s, l, t) in ((21.6, 1.2, 1.5, .5), (24.8, .9, 1.2, -.9)): e = G(g, s); d = rz(yaw + t) @ np.array([1., 0, 0]); rod(p, e - d * l / 2 + (0, 0, .16), e + d * l / 2 + (0, 0, .16), .34, "bark", (.85, .72, .58), .3, .6, bevel=.07, jrot=.04)
    # crate, lantern, rover and drone
    e = G(25.6, 4.4); [rod(p, e + rz(yaw) @ np.array([-.3, y_, z_]), e + rz(yaw) @ np.array([.3, y_, z_]), .03, "teak", (1.1, 1., .85), .15, .4, h=.11) for y_ in (-.2, .2) for z_ in (.07, .20, .33)]; p.add(e + (0, 0, .40), (.64, .44, .03), "teak", (1.2, 1.1, .9), rz(yaw), .008); g_ = Pile(); lamp(p, g_, tuple(e + (0, 0, .42)), 1.3, 8); g_.build("campglass")
    e = G(28.6, 1.3); p.join(rover(rz(yaw + 2.6), e + (0, 0, .03), 3.7)); o_ = light("AREA", "rim", (*W(25.6, -1.4), e[2] + 3.6), 850, (1., .84, .58), (1.1, .7), look=tuple(e + (0, 0, .5))); o_.visible_camera = False; o_ = light("AREA", "rim2", (*W(30.8, 5.2), e[2] + 1.9), 190, (1., .88, .70), (1.4, 1.), look=tuple(e + (0, 0, .5))); o_.visible_camera = False; d = W(20.5, -2.2); p.join(drone(rz(yaw + .7) @ euler(.10, .06, 0), np.r_[d, Z + 3.1], 2.9))
    p.build("camp"); rig.sky(sc, "kloofendal_48d_partly_cloudy_puresky_4k", .5952, az=radians(CA["az"]), strength=.55); rig.sun(radians(CA["az"]), radians(44), 6.6, (1., .90, .74), .009)
    P = (*W(30, -9), Z + 15.); d = bpy.data.lights.new("fallkey", "SPOT"); d.energy = 110000; d.color = (1., .95, .86); d.spot_size = radians(52); d.spot_blend = .8; d.shadow_soft_size = .6; o_ = bpy.data.objects.new("fallkey", d); sc.collection.objects.link(o_); o_.location = P; o_.rotation_euler = (rig.Vector((*W(3, 0), Z + 17.)) - rig.Vector(P)).to_track_quat("-Z", "Y").to_euler(); o_.visible_glossy = False      # sun through the notch, on the fall only
    c = CA; P, T = G(c["g"], c["s"]) + (0, 0, c["h"]), np.r_[W(c["tg"], c["ts"]), Z + c["tz"]]; return dict(P=P.tolist(), T=T.tolist(), fov=c["fov"], fs=c["fs"], fd=c["fd"])

def night():
    """the house from the garden, late: lit windows, the door ajar, the lantern on"""
    build_house(); flames(11); world.VIEW.update(c=(2., 13.), az=180., half=62., near=30.); world.KEEP += [(2 + .33 * k, 5 + k, 3.4) for k in range(0, 13, 2)] + [(-3., 8., 3.5)]
    world.terrain(); world.bed(); C = world.plants(); world.foliage(C); world.porch(); world.places(); rig.room_lights()
    bpy.data.objects["door"].rotation_euler.z = radians(112.); [setattr(bpy.data.objects[n].data, "energy", bpy.data.objects[n].data.energy * k) for n, k in (("porchlamp", 14.), ("back", 4.), ("back2", 6.))]
    light("POINT", "room", (.6, .2, 2.0), 460, (1., .68, .36), .3); light("POINT", "sill", (1.95, -.35, 1.72), 42, (1., .72, .40), .08); q, g_ = Pile(), Pile(); lamp(q, g_, (2.20, -.12, 1.21), 1.25, 9)
    for i in range(26):      # half-drawn linen curtains with the lamp behind them
        for j in range(20): y_ = -.35 + (-1 if i < 13 else 1) * (.50 - .021 * (i % 13)); f_ = .62 + .38 * sin((i % 13) * 1.35); q.add((2.33 + .012 * sin((i % 13) * 1.35), y_, 1.17 + j * .040), (.012, .0205, .039), "glow", np.array([1., .50, .17]) * (.55 + .5 * np.exp(-((j - 7) / 9.) ** 2)) * f_ * 1.5, None, .003, var=.05)
    q.build("sillset"); g_.build("sillglass"); o_ = light("AREA", "spill", (.92, 2.47, 1.35), 95, (1., .60, .27), (.7, 1.7), look=(1.5, 6.2, -.6)); o_.visible_camera = False
    o_ = light("SUN", "moon", tuple(np.array([sin(radians(CA["az"])) * cos(radians(38)), cos(radians(CA["az"])) * cos(radians(38)), sin(radians(38))]) * 100), 5.0, (.42, .60, 1.), .02, look=(0, 0, 0)); o_.visible_glossy = False      # its mirror image on every bevel reads as scratches
    light("SUN", "skyfill", (60, -10, 45), .55, (.40, .60, 1.), .7, look=(0, 0, 0)).visible_glossy = False
    sc.world.use_nodes = True; b = sc.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (.10, .20, .48, 1); nt = sc.world.node_tree; lp = nt.nodes.new("ShaderNodeLightPath"); mt = nt.nodes.new("ShaderNodeMath"); mt.operation = "MULTIPLY_ADD"; mt.inputs[1].default_value = -.42; mt.inputs[2].default_value = .42; nt.links.new(lp.outputs["Is Camera Ray"], mt.inputs[0]); nt.links.new(mt.outputs[0], b.inputs[1]); c = CA;      # black to the camera, so the drawn sky leaves no rim
    return dict(P=c["P"], T=c["T"], fov=c["fov"], fs=c["fs"], fd=c["fd"])

CA = dict(camp=dict(az=98., g=38., s=2.6, h=3.0, tg=12., ts=.4, tz=4.0, fov=66., fs=4., fd=15.), night=dict(az=232., P=[7.4, 11.4, .85], T=[2.1, 2.2, 2.75], fov=60., fs=2.8, fd=9.5))[what]
if len(a) > 5: CA.update(json.loads(a[5]))
rig.setup(sc, int(a[1]), int(a[2]), int(a[3])); s = dict(camp=camp, night=night)[what](); print("built", what, round(time.time() - T0, 1), flush=True)
if a[4].endswith(".blend"): bpy.ops.wm.save_as_mainfile(filepath=OUT + a[4]); sys.exit()
rig.camera(sc, s["P"], s["T"], s["fov"], s["fs"], s["fd"]); rig.exr(sc, OUT + a[4]); json.dump(s, open(OUT + a[4] + ".json", "w")); print("built all", round(time.time() - T0, 1), flush=True)
