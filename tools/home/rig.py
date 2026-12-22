"""render settings, lights and camera shared by the film and the stills"""
from kit import *; from mathutils import Vector
def setup(sc, W, H, spp, bounces=5):
    sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.adaptive_min_samples = 16; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 12; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 45.; c.blur_glossy = 1.
    c.use_light_tree = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.render.threads_mode = "AUTO"; sc.render.use_persistent_data = True; sc.render.film_transparent = False
    if not sc.world: sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True; m = bpy.data.materials.get("linen")
    if m: next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Sheen Weight"].default_value = .05      # more than this greys the quilt
def camera(sc, P, T, fov, fstop=0, focus=0):
    c = sc.camera
    if not c: c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c); sc.camera = c
    c.location = P; c.rotation_euler = (Vector(T) - Vector(P)).to_track_quat("-Z", "Y").to_euler(); d = c.data; d.sensor_width = 36; d.sensor_fit = "HORIZONTAL"; d.lens = 18 / tan(radians(fov) / 2); d.clip_start = .02; d.clip_end = 9000
    d.dof.use_dof = fstop > 0; d.dof.aperture_fstop = max(fstop, .1); d.dof.focus_distance = max(focus, .05); d.dof.aperture_blades = 7; return c
FIRE = (-.75, 2.10, .30)
def room_lights():
    o = [light("POINT", "fire0", (FIRE[0], FIRE[1] - .02, .30), 170, (1., .50, .175), .11), light("POINT", "fire1", (FIRE[0] + .08, FIRE[1] - .14, .42), 130, (1., .55, .22), .09), light("POINT", "fire2", (FIRE[0] - .1, FIRE[1] - .06, .2), 50, (1., .40, .11), .08)]
    o += [light('POINT', 'back', (-1.35, -2.75, 1.95), 66, (1., .62, .33), .20), light('POINT', 'back2', (1.6, -2.9, 1.5), 17, (1., .6, .3), .15)]
    return o
def dawn(k=1.):
    """before the door opens: blue light in the windows, blue and gold round the door"""
    B = (.30, .50, 1.); o = [light("AREA", "winL", (-2.42, .175, 1.49), 10 * k, B, (.85, .74), look=(0, .175, .6)), light("AREA", "winR", (2.42, -.35, 1.54), 15 * k, B, (1., .6), look=(0, -.35, .4))]
    p = Pile()
    for x in (-2.50, 2.50): p.add((x, .175 if x < 0 else -.35, 1.5), (.01, 1.3, 1.1), "glow", np.array([.10, .22, .50]) * .9 * k, bevel=.001, var=0)
    x0, x1, h = .45, 1.35, 2.05; y = 2.408; C, G = np.array([.42, .62, 1.]) * 1.7 * k, np.array([1., .60, .24]) * 5.5 * k
    for i in range(14): z = (i + .5) * h / 14; f = np.exp(-(z / .75) ** 2); v_ = R.uniform(.35, 1.) * (.45 + .55 * f + .3 * np.sin(z * 2.3 + 1)); w_ = R.uniform(.003, .007); p.add((x0 + .007, y, z), (w_, .008, h / 14), "glow", (C * (1 - f) + G * f) * v_, bevel=.0005, var=0); p.add((x1 - .007, y, z), (w_, .008, h / 14), "glow", (C * (1 - f) + G * f) * v_, bevel=.0005, var=0)
    for i in range(7): x = x0 + (i + .5) * (x1 - x0) / 7; p.add((x, y, h - .003), ((x1 - x0) / 7, .008, .010), "glow", C, bevel=.0005, var=0); p.add((x, y, .004), ((x1 - x0) / 7, .008, .012), "glow", G * 1.4, bevel=.0005, var=0)
    p.build("dawnglow"); o.append(light("AREA", "sill", (.9, 2.395, .012), 5. * k, (1., .66, .34), (.86, .012), look=(.9, 1.4, -.16))); return o
import land as L
HD = {"dawn": ("kloppenheim_06_puresky_8k", None), "noon": ("kloofendal_48d_partly_cloudy_puresky_4k", None)}
def sky(sc, name, u_sun, az=None, strength=1., tint=(1, 1, 1)):
    """a photographed sky, turned so its sun sits at the scene's sun azimuth"""
    t = sc.world.node_tree; t.nodes.clear(); az = L.SUN_AZ if az is None else az
    tc = t.nodes.new("ShaderNodeTexCoord"); m = t.nodes.new("ShaderNodeMapping"); e = t.nodes.new("ShaderNodeTexEnvironment"); b = t.nodes.new("ShaderNodeBackground"); o = t.nodes.new("ShaderNodeOutputWorld"); x = t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1.
    e.image = bpy.data.images.load(f"{TEX}/{name}.exr", check_existing=True); d = 2 * pi * (.5 - u_sun)      # direction angle (ccw from +x) of the sun in the picture: u = .5 looks down -y... solved numerically below
    m.inputs["Rotation"].default_value = (0, 0, d_sun(u_sun) - (pi / 2 - az)); t.links.new(tc.outputs["Generated"], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*tint, 1); t.links.new(x.outputs[2], b.inputs[0]); b.inputs[1].default_value = strength; t.links.new(b.outputs[0], o.inputs[0])
def d_sun(u): return 2 * pi * (.5 - u)          # Cycles: u = .5 - atan2(y, x) / 2pi, so the angle of the sun in the unturned sky is 2pi(.5 - u)
def sun(az=None, el=None, power=9., color=(1., .70, .42), size=.012):
    az, el = L.SUN_AZ if az is None else az, L.SUN_EL if el is None else el; v = np.array([sin(az) * cos(el), cos(az) * cos(el), sin(el)]); return light("SUN", "sun", tuple(v * 100), power, color, size, look=(0, 0, 0))
OUT_K = 5.       # outdoors is this many times brighter than the exposure the room is lit for
_lit = {}
def stage(sc, s):
    """lights for one shot. mode: closed (door shut, before dawn), open (door open, sun up), out (camera outside)"""
    mode = s.get("mode", "out"); d = s.get("door", 0.)
    if not _lit:
        _lit["room"] = room_lights(); _lit["dawn"] = dawn(); _lit["sun"] = sun(power=11. * OUT_K); o = bpy.data.lights.new("portal", "AREA"); o.shape = "RECTANGLE"; o.size, o.size_y = .9, 2.05; o.cycles.is_portal = True; p = bpy.data.objects.new("portal", o); p.location = (.9, 2.6, 1.02); p.rotation_euler = (-pi / 2, 0, 0); sc.collection.objects.link(p); _lit["portal"] = p; _lit["cl"] = [x.data.energy for x in _lit["dawn"]]
        sky(sc, "kloppenheim_06_puresky_8k", .6128, strength=OUT_K * .85); _lit["bg"] = sc.world.node_tree.nodes["Background"]
    op = mode != "closed"; _lit["sun"].hide_render = not op; _lit["bg"].inputs[1].default_value = OUT_K * .85 if op else 0.; _lit["portal"].hide_render = mode != "open"
    k = max(0., 1 - d / 14.); _lit["dawn"][2].data.energy = _lit["cl"][2] * k; bpy.data.objects["dawnglow"].hide_render = d > 4 or mode == "out"
    for i in (0, 1): _lit["dawn"][i].data.energy = _lit["cl"][i] * (1 + .10 * d if mode == "open" else 1.)
    bpy.data.objects["door"].rotation_euler.z = radians(d); f = bpy.data.objects.get("flames")
    for n in ("terrain",): 
        pass
    camera(sc, s["P"], s["T"], s["fov"], s.get("fs", 0), s.get("fd", 0) or (Vector(s["T"]) - Vector(s["P"])).length)
def exr(sc, path):
    v = sc.view_layers[0]; v.use_pass_z = True; i = sc.render.image_settings; i.file_format = "OPEN_EXR_MULTILAYER"; i.color_depth = "16"; i.exr_codec = "DWAA"; sc.render.filepath = path + ".tmp.exr"; sc.render.use_file_extension = False; bpy.ops.render.render(write_still=True); os.replace(path + ".tmp.exr", path + ".exr")
