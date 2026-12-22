"""render settings, lights and camera shared by the film and the stills"""
from kit import *; from mathutils import Vector
def setup(sc, W, H, spp, bounces=5):
    sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.adaptive_min_samples = 16; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 12; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.blur_glossy = 1.
    c.use_light_tree = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.render.threads_mode = "AUTO"; sc.render.use_persistent_data = True; sc.render.film_transparent = False
    if not sc.world: sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
def camera(sc, P, T, fov, fstop=0, focus=0):
    c = sc.camera
    if not c: c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c); sc.camera = c
    c.location = P; c.rotation_euler = (Vector(T) - Vector(P)).to_track_quat("-Z", "Y").to_euler(); d = c.data; d.sensor_width = 36; d.sensor_fit = "HORIZONTAL"; d.lens = 18 / tan(radians(fov) / 2); d.clip_start = .02; d.clip_end = 9000
    d.dof.use_dof = fstop > 0; d.dof.aperture_fstop = max(fstop, .1); d.dof.focus_distance = max(focus, .05); d.dof.aperture_blades = 7; return c
FIRE = (-.75, 2.10, .30)
def room_lights():
    o = [light("POINT", "fire0", (FIRE[0], FIRE[1] - .02, .30), 170, (1., .50, .175), .11), light("POINT", "fire1", (FIRE[0] + .08, FIRE[1] - .14, .42), 130, (1., .55, .22), .09), light("POINT", "fire2", (FIRE[0] - .1, FIRE[1] - .06, .2), 50, (1., .40, .11), .08)]
    o += [light('POINT', 'back', (-1.35, -2.75, 1.95), 26, (1., .62, .33), .10), light('POINT', 'back2', (1.6, -2.9, 1.5), 9, (1., .6, .3), .10)]
    return o
def dawn(k=1.):
    """before the door opens: blue light in the windows, blue and gold round the door"""
    B = (.30, .50, 1.); o = [light("AREA", "winL", (-2.42, .175, 1.49), 22 * k, B, (.85, .74), look=(0, .175, .6)), light("AREA", "winR", (2.42, -.35, 1.54), 22 * k, B, (1., .6), look=(0, -.35, .4))]
    p = Pile()
    for x in (-2.50, 2.50): p.add((x, .175 if x < 0 else -.35, 1.5), (.01, 1.3, 1.1), "glow", np.array([.10, .22, .50]) * .9 * k, bevel=.001, var=0)
    x0, x1, h = .45, 1.35, 2.05; y = 2.408; C, G = np.array([.42, .62, 1.]) * 6. * k, np.array([1., .62, .26]) * 12. * k
    for i in range(14): z = (i + .5) * h / 14; f = np.exp(-((z - .55) / .6) ** 2); p.add((x0 + .007, y, z), (.008, .008, h / 14), "glow", C * (1 - f) + G * f, bevel=.0005, var=0); p.add((x1 - .007, y, z), (.008, .008, h / 14), "glow", C * (1 - f) + G * f, bevel=.0005, var=0)
    for i in range(7): x = x0 + (i + .5) * (x1 - x0) / 7; p.add((x, y, h - .003), ((x1 - x0) / 7, .008, .010), "glow", C, bevel=.0005, var=0); p.add((x, y, .004), ((x1 - x0) / 7, .008, .012), "glow", G * 1.4, bevel=.0005, var=0)
    p.build("dawnglow"); o.append(light("AREA", "sill", (.9, 2.395, .012), 5. * k, (1., .66, .34), (.86, .012), look=(.9, 1.4, -.16))); return o
