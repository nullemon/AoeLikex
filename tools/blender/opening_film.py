"""The opening film: true pictures, one by one, 24 a second. Movement comes from opening_elephant.py and opening_cloth.py; this file gives it light, skin, cloth and land.

    python3 tools/blender/opening_film.py move <out> elephant            works out the movement once (tools/film/elephant.npz)
    python3 tools/blender/opening_film.py draw <out> elephant 0-47       renders these pictures (<out>/elephant/0000.png ...); pictures that exist are left out
        W=640 SAMPLES=48 STEP=1 BLUR=1
Sound and picture are put together by opening_cut.py.
"""
import sys, os, math, random
import numpy as np
if __name__ == '__main__' and len(sys.argv) < 4: sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from opening_elephant import *
import opening_elephant as EL, opening_cloth as OC

FPS = 24
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else '.'
CAST = os.environ.get('CAST', os.path.join(OUT, 'cast'))
W = int(os.environ.get('W', 640)); H = W * 9 // 16; SAMPLES = int(os.environ.get('SAMPLES', 48)); BLUR = os.environ.get('BLUR', '1') == '1'


# ------------------------------------------------------------------ small helpers
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return np.array([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c])


class Mat:
    """A material written as formulas: n = Mat('hide'); n.noise(...) gives a socket, plain numbers and sockets mix freely."""
    def __init__(s, name):
        import bpy
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.N, s.L = s.t.nodes, s.t.links; s.b = next(k for k in s.N if k.type == 'BSDF_PRINCIPLED'); s.o = next(k for k in s.N if k.type == 'OUTPUT_MATERIAL')
    def put(s, v, sock):
        if hasattr(v, 'is_output'): s.L.new(v, sock)
        elif isinstance(v, str): sock.default_value = (*lin(v), 1) if len(sock.default_value) == 4 else tuple(lin(v))
        elif np.ndim(v) and len(v) == 3 and len(sock.default_value) == 4: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def node(s, kind, *a, out=0, **k):
        n = s.N.new('ShaderNode' + kind)
        for q in [q for q in k if q[0] != '_' and hasattr(n, q)]: setattr(n, q, k.pop(q))
        for i, v in enumerate(a):
            if v is not None: s.put(v, n.inputs[i])
        for q, v in k.items(): s.put(v, n.inputs[q.strip('_').replace('_', ' ')])
        return n.outputs[out]
    def f(s, op, a, b=0., c=0.): return s.node('Math', a, b, c, operation=op)
    def v(s, op, a, b=(0, 0, 0)): n = s.N.new('ShaderNodeVectorMath'); n.operation = op; s.put(a, n.inputs[0]); s.put(b, n.inputs['Scale' if op == 'SCALE' else 1]); return n.outputs[0]
    def map(s, x, a, b, c=0., d=1., kind='LINEAR'): return s.node('MapRange', x, a, b, c, d, interpolation_type=kind)
    def attr(s, name, vec=True): return s.node('Attribute', attribute_name=name, out=1 if vec else 2)
    def col(s, name): return s.node('Attribute', attribute_name=name, out=0)
    def noise(s, p, scale, detail=3, rough=.55, warp=0., out=0): return s.node('TexNoise', out=out, Vector=p, Scale=scale, Detail=detail, Roughness=rough, Distortion=warp)
    def cracks(s, p, scale): return s.node('TexVoronoi', Vector=p, Scale=scale, feature='DISTANCE_TO_EDGE')
    def mix(s, t, a, b, kind='MIX'): n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = kind; s.put(t, n.inputs[0]); s.put(a, n.inputs[6]); s.put(b, n.inputs[7]); return n.outputs[2]
    def bump(s, h, dist, strength=1., normal=None): return s.node('Bump', Height=h, Distance=dist, Strength=strength, **({'Normal': normal} if normal else {}))
    def set(s, **k):
        for q, v in k.items(): s.put(v, s.b.inputs[q.replace('_', ' ')])
        return s.m


def flat_mesh(name, V, F, mat, attrs={}, cols={}, smooth=True):
    """attrs: vectors or numbers per point; cols: colours per point."""
    import bpy
    V, F = np.asarray(V, np.float32).reshape(-1, 3), np.asarray(F, np.int32); k = F.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * k); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(F), smooth))
    for n, a in attrs.items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1: me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', a)
        else: me.attributes.new(n, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', a.ravel())
    for n, a in cols.items(): me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[a, np.ones(len(a))].astype(np.float32).ravel())
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


class Mover:
    """A mesh whose points are given anew for every picture, together with those of the next one, so that the shutter can blur it."""
    def __init__(s, o):
        s.o = o; o.shape_key_add(name='now'); k = s.k = o.shape_key_add(name='next'); k.slider_min = -1; k.value = 0; k.keyframe_insert('value', frame=1); k.value = 1; k.keyframe_insert('value', frame=2)
        ad = o.data.shape_keys.animation_data; cv = curves(ad)
        for c in cv:
            c.extrapolation = 'LINEAR'
            for p in c.keyframe_points: p.interpolation = 'LINEAR'
    def to(s, a, b):
        kb = s.o.data.shape_keys.key_blocks; a = np.asarray(a, np.float32).ravel(); kb[0].data.foreach_set('co', a); kb[1].data.foreach_set('co', np.asarray(b, np.float32).ravel()); s.o.data.vertices.foreach_set('co', a); s.o.data.update(); s.o.data.shape_keys.update_tag()


def curves(ad):
    a = ad.action
    if hasattr(a, 'fcurves') and len(getattr(a, 'fcurves', [])): return list(a.fcurves)
    return [c for l in a.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves]


def rail(o, keys):
    """An object, light or camera that stands at keys[0] in this picture and keys[1] in the next: 4x4 matrices."""
    from mathutils import Matrix
    o.rotation_mode = 'QUATERNION'; q0 = None
    for f, M in enumerate(keys):
        l, q, s = Matrix(M.tolist() if hasattr(M, 'tolist') else M).decompose()
        if q0 is not None: q.make_compatible(q0)
        q0 = q; o.location, o.rotation_quaternion = l, q; o.keyframe_insert('location', frame=f + 1); o.keyframe_insert('rotation_quaternion', frame=f + 1)
    for c in curves(o.animation_data):
        c.extrapolation = 'LINEAR'
        for p in c.keyframe_points: p.interpolation = 'LINEAR'


def shoot(p):
    """One picture; DRY=1 builds everything and leaves only the picture out."""
    import bpy
    if os.environ.get('DRY'): bpy.context.view_layer.update(); open(p + '.part.png', 'wb').close(); os.remove(p + '.part.png'); return
    bpy.ops.render.render(write_still=True); os.replace(p + '.part.png', p)


def look(at, to, roll=0.):
    at, to = np.array(at, float), np.array(to, float); z = at - to; z /= np.linalg.norm(z); x = np.cross((0, 0, 1), z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, at; return M @ rot('z', roll)


# ------------------------------------------------------------------ the scene and its light
def thin_clouds(t, sky, bg, much, seed):
    """High ice clouds, combed by the wind: they take the light of the low sun, so they are warmer and brighter than the sky behind them."""
    m = Mat.__new__(Mat); m.N, m.L = t.nodes, t.links; d = m.node('TexCoord', out=0); x = m.node('SeparateXYZ', d).node.outputs; h = m.f('ADD', m.f('MAXIMUM', x[2], 0.), .10); p = m.node('CombineXYZ', m.f('DIVIDE', x[0], h), m.f('DIVIDE', x[1], h), seed); w = m.v('ADD', p, m.v('SCALE', m.node('TexNoise', out=1, Vector=p, Scale=.55, Detail=3), 1.1))
    comb = m.noise(m.v('MULTIPLY', w, (.55, 2.6, 1.)), 1.5, 9, .66, .3); big = m.noise(p, .42, 3, .5); puff = m.noise(w, 2.3, 8, .62); c = m.f('MULTIPLY', m.map(m.f('ADD', m.f('MULTIPLY', comb, .7), m.f('MULTIPLY', puff, .3)), .44, .72, kind='SMOOTHSTEP'), m.map(big, .36, .62, kind='SMOOTHSTEP')); c = m.f('MULTIPLY', m.f('MULTIPLY', c, m.map(x[2], .0, .12, .25, 1.)), much)
    lum = m.node('RGBToBW', sky.outputs[0]); lit = m.v('SCALE', (1.62, 1.30, 1.06), lum); m.L.new(m.mix(c, sky.outputs[0], lit), bg.inputs[0])


def sky_like(k, sun, haze=1.):
    k.sky_type = 'MULTIPLE_SCATTERING'; k.sun_disc = False; k.sun_elevation = R(sun[1]); k.sun_rotation = R(90 - sun[0]); k.altitude = 200
    for a, v in (('air_density', 1.), ('aerosol_density', haze), ('dust_density', haze), ('ozone_density', 1.)):
        if hasattr(k, a): setattr(k, a, v)


def scene(sun=(-130., 9.), exposure=0., air=0., haze=1., clouds=0., cloudseed=3., power=11.5):
    """An empty land under a real evening sky (sun: bearing and height in degrees; bearing 0 is +X, 90 is +Y)."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; c = s.cycles; s.render.engine = 'CYCLES'; c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 12; c.volume_bounces = 1; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = W, H; s.render.use_persistent_data = True; s.render.threads_mode = 'AUTO'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = exposure; s.view_settings.use_white_balance = True; s.view_settings.white_balance_temperature = float(os.environ.get('WARM', 7600)); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.film_transparent = False; s.render.filter_size = 1.3
    if BLUR: s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5
    w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; t = w.node_tree; k = t.nodes.new('ShaderNodeTexSky'); sky_like(k, sun, haze)
    bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); t.links.new(k.outputs[0], bg.inputs[0]); (thin_clouds(t, k, bg, clouds, cloudseed) if clouds else None); bg.inputs[1].default_value = .32
    l = bpy.data.lights.new('sun', 'SUN'); l.angle = R(.9); e = sun[1]; q = math.exp(-.22 / (math.sin(R(e)) + .05)); l.energy = power * q; l.color = (1, .50 + .42 * q, .20 + .62 * q); o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); d = V3(math.cos(R(sun[0])) * math.cos(R(e)), math.sin(R(sun[0])) * math.cos(R(e)), math.sin(R(e))); rail(o, [look(d, (0, 0, 0))]); o.animation_data_clear()
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); s.collection.objects.link(co); s.camera = co; cam.clip_end = 6000; cam.sensor_width = 36; return s, co


# ------------------------------------------------------------------ materials
PAINT = (1.30, 2.75, .75, 3.20)      # the part of the head, seen from the side, that the painter covers: x from, to, z from, to
def hide_mat(paint=None):
    """Elephant hide: plates of thick skin between creases of three sizes, dust in the sunlit hollows, bristles of light at the edge."""
    import bpy
    n = Mat('hide'); r = n.attr('rest'); fold, dust, pale, mud = (n.attr(k, False) for k in ('fold', 'dust', 'pale', 'mud')); w = n.v('ADD', r, n.v('SCALE', n.noise(r, 3.2, 3, out=1), .10)); st = n.v('ADD', n.v('MULTIPLY', w, (1.5, 1.5, .85)), n.v('SCALE', n.noise(r, 6.5, 3, out=1), .16)); w2 = n.v('ADD', r, n.v('SCALE', n.noise(r, 11., 2, out=1), .030))
    a, b, c = n.cracks(st, 15.), n.cracks(w2, 39.), n.cracks(w2, 105.); A, B, C = n.map(a, 0, .085, kind='SMOOTHSTEP'), n.map(b, 0, .13, kind='SMOOTHSTEP'), n.map(c, 0, .26); g = n.noise(r, 60., 4); patch = n.noise(r, 1.7, 4, .6); fine = n.noise(r, 9., 5, .65)
    amt = n.map(n.noise(r, 2.3, 2), .38, .66, 0., 1.); h = n.f('ADD', n.f('MULTIPLY', n.f('MULTIPLY', A, amt), .0036), n.f('ADD', n.f('MULTIPLY', B, .0034), n.f('ADD', n.f('MULTIPLY', C, .0011), n.f('MULTIPLY', g, .0016)))); bump = n.bump(h, 1., .85)
    base = n.mix(n.map(patch, .32, .68), '#51463e', '#6f6256'); base = n.mix(n.map(fine, .40, .72, 0, .35), base, '#85766a'); fr = n.f('ADD', n.map(n.noise(r, 19., 4, .65), .47, .62, 0, .62), n.f('MULTIPLY', n.map(n.noise(r, 95., 2, .5), .50, .60), .38)); base = n.mix(n.f('MULTIPLY', n.f('MINIMUM', n.f('MULTIPLY', pale, 1.25), 1.), n.f('MULTIPLY', fr, .92)), base, '#b98f80'); low = n.f('MULTIPLY', n.f('MULTIPLY', n.map(n.f('SUBTRACT', 1., n.f('MULTIPLY', n.f('SUBTRACT', 1., A), amt)), 0, 1, .66, 1), n.map(B, 0, 1, .72, 1)), n.map(fold, 0, 1, 1, .52)); base = n.v('SCALE', base, low)
    d = n.f('MULTIPLY', dust, n.map(n.noise(r, 4.5, 5, .68), .30, .66)); base = n.mix(d, base, '#a48661'); base = n.mix(n.f('MULTIPLY', mud, n.map(fine, .35, .6, .3, .9)), base, '#8c7050'); wet = n.f('MULTIPLY', n.attr('wet', False), n.map(n.noise(n.v('MULTIPLY', r, (30., 30., 5.)), 1., 4), .30, .55)); base = n.mix(n.f('MULTIPLY', wet, .82), base, '#1f1814')
    if paint:      # chalk and earth colours, put on by hand, worn on the creases
        x = n.node('SeparateXYZ', r).node.outputs; q = n.N.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(paint, check_existing=True); q.image.alpha_mode = 'CHANNEL_PACKED'; q.extension = 'CLIP'; q.interpolation = 'Cubic'; n.L.new(n.node('CombineXYZ', n.map(x[0], PAINT[0], PAINT[1]), n.map(x[2], PAINT[2], PAINT[3])), q.inputs[0]); worn = n.f('MULTIPLY', n.f('MULTIPLY', q.outputs[1], n.attr('head', False)), n.f('MULTIPLY', n.map(B, 0, .8, .35, 1.), n.map(n.noise(r, 26., 5, .7), .38, .58, .05, .88))); base = n.mix(worn, base, q.outputs[0])
    return n.set(Base_Color=base, Roughness=n.f('SUBTRACT', n.map(d, 0, 1, .62, .95), n.f('MULTIPLY', wet, .40)), Coat_Weight=n.f('MULTIPLY', wet, .75), Coat_Roughness=.14, Normal=bump, Sheen_Weight=.10, Sheen_Roughness=.5, Specular_IOR_Level=.35)


def brow_art(path, d=1100, seed=9):
    """Flowers, a running vine and dots, as elephants are painted for a march. Seen from the side; the same on both sides."""
    from PIL import Image, ImageDraw, ImageFilter
    x0, x1, z0, z1 = PAINT; w, h = int((x1 - x0) * d), int((z1 - z0) * d); g = random.Random(seed); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); D = ImageDraw.Draw(im); q = lambda p: ((p[0] - x0) * d, (z1 - p[1]) * d); H = lambda x, z: (HEAD[0] + (x - HEAD[0]) * 1.1, HEAD[2] + (z - HEAD[2]) * 1.1)
    def dot(p, r, c): x, y = q(p); r = r * d * g.uniform(.85, 1.15); D.ellipse([x - r, y - r * g.uniform(.9, 1.1), x + r, y + r], fill=c)
    def flower(p, r, c, m='#d8a23a', n=5):
        a0 = g.uniform(0, 6)
        for k in range(n): a = a0 + k * 2 * math.pi / n; D.polygon([q((p[0] + math.cos(a) * r * .62 + r * .40 * math.cos(b) * math.cos(a) - r * .27 * math.sin(b) * math.sin(a), p[1] + math.sin(a) * r * .62 + r * .40 * math.cos(b) * math.sin(a) + r * .27 * math.sin(b) * math.cos(a))) for b in np.linspace(0, 6.28, 16)], fill=c)
        dot(p, r * .24, m)
    def line(P, c, wd): P = spline([(*p, 0) for p in P], 10)[:, :2]; [dot(p + np.array((g.gauss(0, .0008), g.gauss(0, .0008))), wd * (.8 + .3 * math.sin(k * .7)), c) for k, p in enumerate(spline(np.c_[P, 0 * P[:, 0]], 6)[:, :2])]; return P
    white, red, pink, ochre, green = '#cfc6b2', '#93301f', '#a85a5c', '#b98230', '#4f6e52'
    V_ = line([H(1.60, 2.72), H(1.72, 2.66), H(1.84, 2.60), H(1.955, 2.555), H(2.05, 2.46), H(2.13, 2.30), H(2.20, 2.12), H(2.235, 1.92), H(2.25, 1.72), H(2.26, 1.50), H(2.27, 1.28)], white, .0055)
    for k in range(4, len(V_) - 1, 7):
        t_ = V_[k + 1] - V_[k]; n_ = np.array((-t_[1], t_[0])) / (np.linalg.norm(t_) + 1e-9); sd = 1 if (k // 7) % 2 else -1; sz = np.interp(k, [0, len(V_)], [.047, .026]); c = V_[k] + n_ * sd * sz * 1.35; flower(c, sz, (pink, white, ochre)[(k // 7) % 3], red if (k // 7) % 3 == 1 else '#d8a23a', 5 + (k // 7) % 2)
        for e in (-1, 1): a = V_[k] - n_ * sd * .010; b = a - n_ * sd * sz * .95 + t_ / np.linalg.norm(t_) * e * sz * .75; m = (a + b) / 2 + t_ / np.linalg.norm(t_) * e * sz * .22; D.polygon([q(a), q(m + n_ * .008), q(b), q(m - n_ * .008)], fill=green)
    E_ = H(EYE[0], EYE[2])
    for k, a in enumerate(np.linspace(math.radians(25), math.radians(205), 13)): a += g.gauss(0, .035); u = 1 + g.gauss(0, .035); dot((E_[0] + .128 * u * math.cos(a), E_[1] + .108 * u * math.sin(a)), .0062 * g.uniform(.6, 1.35), white if k % 3 else red)
    for c, s_, col in ((H(1.70, 2.80), .070, pink), (H(1.555, 2.60), .050, white), (H(1.80, 2.74), .040, ochre), (H(1.66, 2.55), .038, pink)): [dot((c[0] + s_ * 1.35 * math.cos(a), c[1] + s_ * 1.35 * math.sin(a)), .0055, white) for a in np.linspace(0, 6.28, 17)[:-1]]; flower(c, s_, col, '#e0c070' if col != ochre else red, 8 if s_ > .06 else 6)
    im = im.filter(ImageFilter.GaussianBlur(1.1)); a = np.asarray(im).astype(np.float32); al = a[..., 3:]; f = np.asarray(im.filter(ImageFilter.GaussianBlur(4))).astype(np.float32); rgb = np.where(al > 2, a[..., :3], f[..., :3] / np.maximum(f[..., 3:] / 255, .05)); Image.fromarray(np.dstack([np.clip(rgb, 0, 255), al]).astype(np.uint8), 'RGBA').save(path); return path


def ear_mat():
    """Thin skin: the sun shines through its edge, veins and torn places show."""
    n = Mat('ear'); r = n.attr('rest'); e = n.attr('edge', False); fine = n.noise(r, 14., 5, .62); b = n.cracks(n.v('ADD', r, n.v('SCALE', n.noise(r, 9., 2, out=1), .05)), 34.); base = n.mix(n.map(fine, .35, .7), '#675a50', '#8b7c6f'); base = n.mix(n.f('MULTIPLY', n.map(e, .45, 1.), n.map(n.noise(r, 11., 5, .7), .44, .62, 0, .8)), base, '#a98577'); base = n.v('SCALE', base, n.map(b, 0, .10, .65, 1)); vn = n.v('MULTIPLY', n.v('ADD', n.attr('sheet'), n.v('SCALE', n.noise(r, 7., 3, out=1), .16)), (9., 2.2, 1.)); ve = n.map(n.f('ABSOLUTE', n.f('SUBTRACT', n.noise(vn, 1.5, 2, .5), .5)), 0, .055, 1, 0, 'SMOOTHSTEP'); ve = n.f('MULTIPLY', ve, n.map(e, .05, .9, 1., .25)); fre = n.f('MULTIPLY', n.map(e, .30, .85), n.map(n.noise(r, 38., 4, .62), .50, .62)); base = n.mix(n.f('MULTIPLY', fre, .50), base, '#c0958a'); bump = n.bump(n.f('ADD', n.f('MULTIPLY', ve, .006), n.f('ADD', n.f('MULTIPLY', n.map(b, 0, .12), .003), n.f('MULTIPLY', fine, .010))), 1., .8)
    p = n.set(Base_Color=base, Roughness=.7, Normal=bump, Specular_IOR_Level=.3); t = n.node('BsdfTranslucent', n.mix(ve, '#c0603c', '#6a2416'), bump); m = n.N.new('ShaderNodeMixShader'); n.put(n.map(e, 0, 1, .26, .62), m.inputs[0]); n.L.new(n.b.outputs[0], m.inputs[1]); n.L.new(t, m.inputs[2]); n.L.new(m.outputs[0], n.o.inputs[0]); return p


def ivory_mat():
    n = Mat('ivory'); r = n.attr('rest'); g = n.noise(n.v('MULTIPLY', r, (3., 26., 26.)), 3., 4); t = n.attr('along', False); c = n.mix(n.map(g, .35, .7), '#d9c39a', '#c2a573'); c = n.mix(n.map(t, 0, .35, .75, 0), c, '#7d5f3b'); c = n.mix(n.f('MULTIPLY', n.map(t, .72, 1.), .5), c, '#8f7a58'); return n.set(Base_Color=c, Roughness=n.map(g, .3, .7, .30, .48), Subsurface_Weight=.12, Subsurface_Radius=(.03, .02, .01), Normal=n.bump(g, .0015, .6))


def plain(name, col, rough=.8, bump=.0, scale=40., **k):
    n = Mat(name); r = n.node('TexCoord', out=3); g = n.noise(r, scale, 4); return n.set(Base_Color=n.mix(n.map(g, .3, .7, 0, .5), col, tuple(lin(col) * .45)), Roughness=rough, **({'Normal': n.bump(g, bump, 1.)} if bump else {}), **k)


# ------------------------------------------------------------------ the great cloth
def rug_art(path, w=1.60, h=3.75, d=900, seed=5):
    """Printed cotton, quilted, long in use: madder field strewn with small sprigs, indigo border with a running stem; faded, mended, dusty at the hem. h runs over the back from hem to hem."""
    from PIL import Image, ImageDraw, ImageFilter
    g = random.Random(seed); W_, H_ = int(w * d), int(h * d); im = Image.new('RGB', (W_, H_), '#6d1a16'); D = ImageDraw.Draw(im); q = lambda x, y: (x * d, y * d); jit = lambda k: g.gauss(0, k)
    def blob(x, y, r, c, a=0., e=1.): D.polygon([q(x + r * math.cos(t) * math.cos(a) - r * e * math.sin(t) * math.sin(a), y + r * math.cos(t) * math.sin(a) + r * e * math.sin(t) * math.cos(a)) for t in np.linspace(0, 6.28, 18)], fill=c)
    def sprig(x, y, up):
        s = g.uniform(.92, 1.08); D.line([q(x, y + up * .030 * s), q(x + jit(.002), y - up * .012)], fill='#b8862f', width=int(.0045 * d))
        for k in (-1, 1): blob(x + k * .012, y + up * .014, .010 * s, '#3d5a3a', k * .7 * up, .42)
        for k in range(5): a = -math.pi / 2 * up + (k - 2) * .62; blob(x + .015 * math.cos(a), y - up * .012 + .015 * math.sin(a), .0095 * s, '#c99a4a' if k % 2 else '#d9b878', a, .52)
        blob(x, y - up * .012, .006, '#5a1410')
    B = .24; i = 0; y = B + .06
    while y < h - B - .03:
        for k in range(12):
            x = B + .06 + (k + .5 * (i % 2)) * .105 + jit(.003)
            if x < w - B - .03 and not .43 * h < y < .57 * h: sprig(x, y + jit(.003), 1 if y < h / 2 else -1)
        y += .092; i += 1
    def ring(a, b, c): D.rectangle([*q(a, a), *q(w - a, a + b)], fill=c); D.rectangle([*q(a, h - a - b), *q(w - a, h - a)], fill=c); D.rectangle([*q(a, a), *q(a + b, h - a)], fill=c); D.rectangle([*q(w - a - b, a), *q(w - a, h - a)], fill=c)
    ring(0, .024, '#a87425'); ring(.024, .006, '#2a130d'); ring(.030, .034, '#7e2016'); ring(.064, .007, '#c79a4c'); ring(.071, .125, '#1d2a4a'); ring(.196, .007, '#c79a4c'); ring(.203, .020, '#7e2016'); ring(.223, .008, '#a87425')
    def run(L, at):
        n = round(L / .115)
        for k in range(n):
            m = (k + .5) * L / n + jit(.003); s = 1 if k % 2 else -1; pts = [at(m + (t - .5) * L / n, .133 + s * .022 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)]; D.line([q(*p) for p in pts], fill='#8d8a4a', width=int(.005 * d)); c = at(m, .133 - s * .012); r = .022 * g.uniform(.9, 1.08)
            for j in range(6): a = j * math.pi / 3 + .4 * k; blob(c[0] + r * .62 * math.cos(a), c[1] + r * .62 * math.sin(a), r * .46, '#c8823a' if k % 3 else '#b8482c', a, .7)
            blob(*c, r * .30, '#e0c68c')
            for e in (-1, 1): p = at(m + e * .034, .133 + s * .024); blob(*p, .012, '#5e7a4e', g.uniform(0, 3), .45)
            p = at(m + L / n / 2, .047); blob(*p, .0085, '#d4a857', .78, 1)
            p = at(m, .047); blob(*p, .0085, '#d4a857', .78, 1)
    run(w, lambda s, a: (s, a)); run(w, lambda s, a: (s, h - a)); run(h, lambda s, a: (a, s)); run(h, lambda s, a: (w - a, s))
    for x, y, a, b in ():      # patches: none, the owner of so fine an animal has it kept whole
        t = g.uniform(-.15, .15); P = [(x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t)) for u, v in ((-a, -b), (a, -b * .9), (a * .95, b), (-a * .97, b * .95))]; D.polygon([q(*p) for p in P], fill=g.choice(('#7f2c1e', '#5b1d1a', '#6b4a2c')))
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            m = int(math.hypot(x1 - x0, y1 - y0) / .018)
            for k in range(m): u = (k + .5) / m; X, Y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u; D.line([q(X - .005 + jit(.001), Y - .005), q(X + .005, Y + .005 + jit(.001))], fill='#c9b48a', width=max(1, int(.0025 * d)))
    im = im.filter(ImageFilter.GaussianBlur(.0011 * d)); a = np.asarray(im).astype(np.float32) / 255; Y, X = np.mgrid[0:H_, 0:W_].astype(np.float32) / d; p = np.stack([X, Y, 0 * X], -1); s1, s2, s3 = speck(p, 2.3), speck(p, 7.), speck(p, 60.); fade = np.clip((s1 - .35) * 1.2, 0, 1)[..., None]; gy = a.mean(-1, keepdims=True); a = a * (1 - .35 * fade) + (gy * .5 + a * .5 + .09) * .35 * fade; a *= (.80 + .28 * s2 + .16 * s3)[..., None]; hem = np.minimum(Y, h - Y); dirt = np.clip(np.exp(-hem / .28) * (.35 + .9 * s2) + .28 * np.clip(s2 * s1 * 3.2 - .75, 0, 1), 0, .8)[..., None]; a = a * (1 - dirt) + np.array((.47, .37, .26)) * (.75 + .5 * s3[..., None]) * dirt
    Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).save(path); return path


def cloth_mat(path, thread=520., through='#7a2a18', shine=.12, quilt=0.):
    import bpy
    n = Mat('cloth'); u = n.attr('at'); im = bpy.data.images.load(path, check_existing=True); t = n.N.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; n.L.new(u, t.inputs[0]); c = t.outputs[0]; r = n.attr('metre'); sx = n.node('SeparateXYZ', r, out=0); sy = sx.node.outputs[1]; weave = n.f('MULTIPLY', n.f('SINE', n.f('MULTIPLY', sx, thread * 6.283 / 1.)), n.f('SINE', n.f('MULTIPLY', sy, thread * 6.283)))
    h = n.f('ADD', n.f('MULTIPLY', weave, .00025), n.f('MULTIPLY', n.noise(r, 26., 4), .0035))
    if quilt: line = n.f('ABSOLUTE', n.f('SINE', n.f('MULTIPLY', sy, math.pi / quilt))); h = n.f('ADD', h, n.f('MULTIPLY', n.f('POWER', line, .45), .0055))
    b = n.bump(h, 1., .9); m = n.set(Base_Color=c, Roughness=.88, Normal=b, Sheen_Weight=shine, Sheen_Roughness=.4, Specular_IOR_Level=.2)
    if through: tr = n.node('BsdfTranslucent', n.mix(1., c, '#ffb070', 'MULTIPLY'), b); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .10 if quilt else .42; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(tr, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0])
    return m


def slab(P, nu, nv, k, thick):
    """A sheet with thickness from its points: faces, and a function that gives the points for any picture. Edges are closed and rounded."""
    a, b = (nu - 1) * k + 1, (nv - 1) * k + 1; I = np.arange(a * b).reshape(a, b); q = OC.grid_faces(a, b); n = a * b; rim = np.concatenate([I[:, 0], I[-1, 1:], I[-2::-1, -1], I[0, -2:0:-1]]); nx = np.roll(rim, -1); F = np.concatenate([q[:, ::-1], q + n, np.stack([rim, nx, nx + n, rim + n], 1)])
    def at(P):
        A = OC.finer(P, nu, nv, k); du, dv = np.gradient(A, axis=0), np.gradient(A, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; return np.concatenate([(A - N * thick / 2).reshape(-1, 3), (A + N * thick / 2).reshape(-1, 3)])
    return F, at


# ------------------------------------------------------------------ the elephant, dressed
class Tusker:
    """Puts a Bull (opening_elephant.py) into Blender: hide, ears, tusks, eyes, nails, tail, cloth, pad and ropes."""
    def __init__(s, bull, rug=None, paint=None):
        S = bull.S; art = hide_mat(paint); s.bull = bull; V, N, W_ = S['V'], S['N'], S['W']; J = bull.J; x, y, z = V.T; w = lambda *k: sum(W_[:, J.index(q)] for q in k); up = np.clip(N[:, 2], 0, 1); tr = S['trunk']; hd = w('head'); s.M = []
        dust = np.clip(up * 1.25 - .05, 0, 1) * np.clip((z - .9) * 1.4, 0, 1) * .85 + .14 + .15 * speck(V, 1.3); mud = np.clip((.62 - z) / .62, 0, 1) ** 1.2 * (1 - tr); s_ = np.clip((TB[2] - z) / 1.7, 0, 1); pale = np.clip(tr * (1.0 - .55 * s_) * np.clip(.4 + N[:, 0], 0, 1) + hd * np.exp(-((x - 2.05) / .16) ** 2) * (z < 2.5) * .9, 0, 1)
        o = flat_mesh('hide', V, S['faces'], art, dict(rest=V, fold=S['fold'], dust=np.clip(dust, 0, 1), pale=pale, mud=mud, head=np.clip(S['head'] + tr, 0, 1), wet=s.streak(V))); s.sub(o, 1, 1); s.hide = Mover(o); em, iv, nail, black = ear_mat(), ivory_mat(), plain('nail', '#b7a486', .5, .001, 60), plain('hair', '#1a1512', .6)
        s.ears = []
        for c, rest, sd in bull.ears:
            F, at = slab(rest, EU, EV, 3, .013); P = at(rest); j = np.tile(np.linspace(0, 1, (EV - 1) * 3 + 1), (EU - 1) * 3 + 1); s.ears.append((Mover(flat_mesh('ear', P, F if sd > 0 else F[:, ::-1], em, dict(rest=rest0(rest, 3), edge=np.r_[j, j], sheet=np.c_[np.tile(np.repeat(np.linspace(0, 1, (EU - 1) * 3 + 1), (EV - 1) * 3 + 1), 2), np.r_[j, j], 0 * np.r_[j, j]]))), at))
        s.stiff = []
        for sd in (1, -1):
            c, r = tusk(sd); P, F, t = pipe(c, r, 24); s.rigid(flat_mesh('tusk', P, F, iv, dict(rest=P, along=t)), 'head')
            s.look_out(sd, art)
            for u0, wd in ((.40, .016), (.56, .012)):
                q = int(u0 * (len(c) - 1)); ax_ = c[q + 1] - c[q]; ax_ /= np.linalg.norm(ax_); P, F, _ = pipe(c[q] + ax_ * np.array((-1.2, -1, -.4, 0, .4, 1, 1.2))[:, None] * wd, r[q] + np.array((-.004, .005, .004, .010, .004, .005, -.004)), 26); s.rigid(flat_mesh('band', P, F, s.brass(), dict(rest=P)), 'head')
            for leg, c, r, zs, an in (('hand', FORE[3], .150, .078, (-68, -34, 0, 34, 68)), ('pes', HIND[3], .153, .072, (-52, -17, 17, 52))):
                for a in an:
                    k = V3(c[0] + r * math.cos(R(a)), sd * c[1] + r * math.sin(R(a)), zs); P, F = ball((0, 0, 0), 1., 14); P = P * [.024, .036, .044]; P[:, 0] -= P[:, 2] * .16; P = P @ rot('z', a)[:3, :3].T + k; s.rigid(flat_mesh('nail', P, F, nail), leg + 'LR'[sd < 0])
        c = spline(bull.tail.P, 7); q = np.linspace(0, 1, len(c)); s.tr = np.interp(q, [0, .08, .22, .5, .8, 1], [.125, .092, .066, .046, .034, .022]) * (1 + .055 * np.cos(q * 2 * math.pi * 30 + 2 * np.sin(9 * q))); P, F, _ = pipe(c, s.tr, 20); v_ = np.repeat(q, 20); s.tail = Mover(flat_mesh('tail', P, F, art, dict(rest=P, fold=.5 - .5 * np.cos(v_ * 2 * math.pi * 30 + 2 * np.sin(9 * v_)), dust=0 * v_ + .35, pale=0 * v_, mud=.3 * v_, head=0 * v_, wet=0 * v_))); g = np.random.RandomState(4); s.tuft = [(g.uniform(.66, 1.), (0 if g.rand() < .5 else math.pi) + g.normal() * .45, g.uniform(.16, .40), g.uniform(.4, 1.)) for _ in range(460)]; P, F = s.brush(bull.tail.P); s.br = Mover(flat_mesh('brush', P, F, black)); s.rug = None
        if rug:
            d = bull.dress; F, at = slab(d.state(), d.nu, d.nv, 3, .016); uv = OC.finer(np.c_[d.uv, 0 * d.uv[:, :1]], d.nu, d.nv, 3).reshape(-1, 3); uv = np.r_[uv, uv]; o = flat_mesh('rug', at(d.state()), F, cloth_mat(rug, 300., quilt=.047, through='#7a2a18'), dict(at=uv, metre=uv * [d.x1 - d.x0, d.wide, 0])); s.rug = (Mover(o), at); s.dressing(d)
        s.jewels()

    def brass(s):
        if not hasattr(s, 'br_'): m = Mat('brass'); r = m.attr('rest'); g = m.noise(r, 34., 5, .65); s.br_ = m.set(Base_Color=m.mix(m.map(g, .42, .66), '#c79a45', '#6b4a1e'), Metallic=.95, Roughness=m.map(g, .35, .7, .24, .55), Normal=m.bump(g, .002, .5))
        return s.br_

    def streak(s, V):
        """The dark run from the gland at the temple."""
        x, y, z = V.T; a = hp(1.700, 0, 2.505); u = (a[2] - z) / .52; k = np.clip(u * 12, 0, 1) * np.clip((1 - u) * 1.6, 0, 1); mid = a[0] + .10 * u + .02 * np.sin(9 * u); return np.exp(-((x - mid) / (.022 + .030 * np.clip(u, 0, 1))) ** 2) * k * (abs(y) > .17)

    def look_out(s, sd, art):
        """Eye, lids, the wrinkled skin round it, lashes."""
        from scipy.interpolate import LinearNDInterpolator
        S = s.bull.S; V = S['V']; e = hp(EYE[0], EYE[1] * sd, EYE[2]); i = (np.hypot(V[:, 0] - e[0], V[:, 2] - e[2]) < .24) & (V[:, 1] * sd > .10) & (S['N'][:, 1] * sd > .05); f = LinearNDInterpolator(V[i][:, [0, 2]], V[i][:, 1] * sd); y0 = float(f(e[0], e[2])); R0 = .043; c = V3(e[0], sd * (y0 - .029), e[2]); P, F = ball((0, 0, 0), R0, 40); s.rigid(flat_mesh('eye', P + c, F, eye_mat(), dict(ir=np.arccos(np.clip((P @ V3(.16, sd * .97, -.10)) / R0 / 1.0, -1, 1)), rest=P)), 'head'); n, m = 26, 72; P = np.zeros((n, m, 3)); fo = np.zeros((n, m))
        for j in range(m):
            a = 2 * math.pi * j / m; ca, sa = math.cos(a), math.sin(a); ri = np.array((.0385 * ca, (.0225 if sa > 0 else .0135) * np.sign(sa) * abs(sa) ** 1.25 - .004 * ca)); ro = np.array((.150 * ca, .125 * sa))
            for k in range(n):
                u = k / (n - 1); p = ri + (ro - ri) * u ** 1.25; d = np.hypot(*p); ys = f(e[0] + p[0], e[2] + p[1]); ys = y0 if np.isnan(ys) else float(ys); on = (y0 - .029) + math.sqrt(max((R0 + .0035) ** 2 - min(d, R0) ** 2, 0)); rim = .0055 * math.sin(math.pi * min(u / .13, 1)); w = float(smooth((u - .10) / .42)); wr = math.cos(2 * math.pi * (u * 6.5 + .35 * math.sin(3 * a) + .5 * speck(np.array([[ca * 1.2, sa * 1.2, u]]), 3.)[0])); am = .0042 * math.sin(math.pi * min(max(u - .10, 0) / .9, 1)); P[k, j] = (e[0] + p[0], sd * (max(on, ys + .002) * (1 - w) + (ys + .0035 - .011 * float(smooth((u - .82) / .18))) * w + rim + am * wr + .005 * math.exp(-((u - .32) / .14) ** 2) * (1 if sa > .2 else .4)), e[2] + p[1]); fo[k, j] = max(0, -wr) * am / .0042
        q = np.arange(n * m).reshape(n, m); F = np.stack([q[:-1], q[1:], np.roll(q, -1, 1)[1:], np.roll(q, -1, 1)[:-1]], -1).reshape(-1, 4); F = F if sd < 0 else F[:, ::-1]; P = P.reshape(-1, 3); u = np.repeat(np.linspace(0, 1, n), m); z = 0 * u; o = flat_mesh('lids', P, F, art, dict(rest=P, fold=fo.ravel() * .8 + .8 * np.exp(-u / .03), dust=.10 + .1 * u, pale=.25 * (1 - u), mud=z, head=z + 1, wet=.55 * np.exp(-(u / .05)))); s.sub(o, 1, 1); s.rigid(o, 'head'); g = np.random.RandomState(5 + (sd > 0)); L = []
        for _ in range(60): a = g.uniform(.25, 2.75); b = V3(c[0] + .036 * math.cos(a), c[1] + sd * .040, c[2] + .017 * math.sin(a)); d = V3(.35 * math.cos(a), sd * .9, -.25); l = g.uniform(.03, .065); h = np.linspace(0, 1, 5)[:, None]; v, k, _ = pipe(b + d * l * h + V3(0, 0, -l * .55) * h ** 2, .0009 * (1 - .75 * h[:, 0]), 4); L.append((v, k))
        s.rigid(flat_mesh('lashes', np.concatenate([v for v, _ in L]), np.concatenate([k + 20 * i for i, (_, k) in enumerate(L)]), plain('lash', '#17110d', .5)), 'head')

    def jewels(s):
        """Strings of brass beads with leaves over the brow, wool tassels at the temples, bells at the throat and the shoulders."""
        from scipy.spatial import cKDTree
        S = s.bull.S; V = S['V']; c = hp(1.70, 0, 2.42); hd = (S['head'] > .5) & (V[:, 2] > 2.0); D_ = V[hd] - c; r = np.linalg.norm(D_, axis=1); tr = cKDTree(D_ / r[:, None]); g = np.random.RandomState(6)
        def lay(P, off):
            P = np.asarray(P) - c; P = P / np.linalg.norm(P, axis=1, keepdims=True); d, i = tr.query(P, k=5); return c + P * (r[i].mean(1) + off)[:, None]
        B, F, off = [], [], 0
        def add(v, f): nonlocal off; B.append(v); F.append(f + off); off += len(v)
        for K, sag in (([(1.55, .335, 2.70), (1.70, .33, 2.70), (1.84, .27, 2.655), (1.95, .15, 2.63), (1.985, 0, 2.615)], 0), ([(1.55, .335, 2.66), (1.70, .33, 2.655), (1.85, .27, 2.60), (1.965, .15, 2.565), (2.005, 0, 2.545)], 1)):
            K = [hp(*k) for k in K]; K = K + [k * [1, -1, 1] for k in K[-2::-1]]; Q = lay(spline(K, 40), .012); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = int(d[-1] / .0235); Q = np.stack([np.interp(np.linspace(0, d[-1], n), d, Q[:, k]) for k in range(3)], 1); [add(*ball(q, .0125 * g.uniform(.92, 1.06), 12)) for q in Q]
            if sag:
                for i in range(4, n - 3, 4):
                    p = Q[i]; o = (p - c) / np.linalg.norm(p - c); dn = V3(0, 0, -1) + o * o[2]; dn /= np.linalg.norm(dn); sd = np.cross(o, dn); u = np.linspace(0, 1, 9); wd = .021 * np.sin(math.pi * u ** .8) + .002; e = lay(p + dn * (.012 + .062 * u)[:, None], .010); add(np.concatenate([e + sd * wd[:, None], e + o * .005, e - sd * wd[:, None]]), np.concatenate([np.stack([np.arange(8) + 9 * k, np.arange(8) + 1 + 9 * k, np.arange(8) + 10 + 9 * k, np.arange(8) + 9 + 9 * k], 1) for k in (0, 1)])); add(*ball(e[-1] + dn * .008 + o * .003, .0075, 8))
        P = np.concatenate(B); s.rigid(flat_mesh('beads', P, np.concatenate(F), s.brass(), dict(rest=P)), 'head'); s.bells = []; wool = plain('wool', '#8a241a', .95, .006, 80)
        N_ = [(0., .020), (.02, .028), (.035, .044), (.055, .055), (.085, .060), (.115, .066), (.135, .080), (.142, .083), (.140, .074), (.11, .058), (.05, .046)]; pr = [(0, 0, -z) for z, _ in N_]; bs = V[cKDTree(V).query([(1.12, 0, 1.40), (.70, .72, 1.98), (.70, -.72, 1.98)])[1]]
        for k, (b, sz) in enumerate(zip(bs, (1.5, 1., 1.))):
            i = cKDTree(V).query(b)[1]; o = b + S['N'][i] * .04; P, F, _ = pipe(np.array(pr) * sz * .98 + [0, 0, -.03], np.array([q for _, q in N_]) * sz, 28); a, f = ball((0, 0, -.125 * sz - .03), .020 * sz, 12); w, h, _ = pipe([(0, 0, .03), (0, 0, 0), (0, 0, -.035)], [.011] * 3, 8); m = flat_mesh('bell', np.concatenate([P, a, w]), np.concatenate([F, f + len(P), h + len(P) + len(a)]), s.brass(), dict(rest=np.concatenate([P, a, w]))); s.bells.append((m, Skin(o[None], S['W'][i][None]), k))
    def ring(s, rec, sk, k):
        """A bell hangs plumb and swings with the steps."""
        t = rec['t']; w = 2 * math.pi / s.bull.walk.T; return move(sk(rec['B'])[0]) @ rot('y', 8 * math.sin(2 * w * t + 1.1 * k) + 3 * math.sin(5.3 * t + k)) @ rot('x', 7 * math.sin(w * t + .6 + (k == 2) * .3))

    def dressing(s, d):
        """Saddle pad, tassels along the hem, the ropes round neck and belly."""
        nu, nv = d.nu, d.nv; k = 2; a = (nu - 1) * k + 1; b = (nv - 1) * k + 1; I = np.arange(a * b).reshape(a, b); u = np.linspace(0, 1, a); v = np.linspace(-.5, .5, b) * d.wide; i = (u > .15) & (u < .90); j = abs(v) < .52; s.pi, s.pj = np.flatnonzero(i), np.flatnonzero(j); m, n = len(s.pi), len(s.pj); U, V_ = np.meshgrid(np.linspace(-1, 1, m), np.linspace(-1, 1, n), indexing='ij'); s.puff = .075 * (1 - U ** 8) ** .5 * (1 - V_ ** 8) ** .5 * (.78 + .22 * np.abs(np.cos(V_ * 1.5 * math.pi))) * (.88 + .24 * speck(np.stack([U * 2, V_ * 2, 0 * U], -1), 2.)); q = OC.grid_faces(m, n); s.pad = Mover(flat_mesh('pad', s.pad_at(s.bull.rec[0]['dress']), q, pad_mat(), dict(rest=np.stack([U * .6, V_ * .52, 0 * U], -1).reshape(-1, 3))))
        g = np.random.RandomState(8); e = np.linspace(0, 1, 150) + g.uniform(-.002, .002, 150); s.tas = [(np.clip(t, 0, 1), side, g.uniform(.85, 1.15), g.uniform(-.15, .15)) for side in (0, 1) for t in e]; P, F, C = s.tassels(s.bull.rec[0]['dress']); n = Mat('tassel'); s.ts = Mover(flat_mesh('tassels', P, F, n.set(Base_Color=n.col('c'), Roughness=.85, Sheen_Weight=.2), cols=dict(c=C)))
        S = s.bull.S; F_, lo, cell = S['torso'], S['tlo'], float(S['tcell']); s.ropes = []; rope = rope_mat()
        def round_(c, ax1, ax2, a0, a1, m, r, off, sink=0):      # sink: under the cloth the girths press into the hide, so that they never look through
            c = np.array(c, float); P = []
            for a in np.linspace(R(a0), R(a1), m):
                dr = math.cos(a) * np.array(ax1, float) + math.sin(a) * np.array(ax2, float); q = np.linspace(.15, 1.3, 220); f = trilinear(F_, lo, cell, c + q[:, None] * dr); k = np.flatnonzero(f > 0); dip = .045 * max(0, 1 - min(a - R(a0), R(a1) - a) / R(sink)) if sink else 0; P.append(c + dr * (q[k[0]] + off - dip if len(k) else 1.))
            return np.array(P), r
        for P, r in (round_((.18, 0, 2.0), (0, 1, 0), (0, 0, 1), -152, -28, 60, .020, .016, 14), round_((.27, 0, 2.0), (0, 1, 0), (0, 0, 1), -152, -28, 60, .018, .014, 14), round_((-.55, 0, 2.05), (0, 1, 0), (0, 0, 1), -152, -28, 60, .020, .016, 14), round_((1.22, 0, 2.12), (0, 1, 0), (-.28, 0, .96), 0, 360, 72, .024, .012), round_((.72, 0, 2.05), (0, 1, 0), (0, 0, 1), -20, 200, 60, .017, .014)):
            from scipy.spatial import cKDTree
            i = cKDTree(S['V']).query(P)[1]; X, F, t = pipe(P, np.full(len(P), r), 10); L = np.linalg.norm(P[1] - P[0]) * len(P); ring = np.tile(np.arange(10) / 10, len(P)); s.ropes.append((Mover(flat_mesh('rope', X, F, rope, dict(rest=np.stack([t[:len(P) * 10] * L, ring, 0 * ring], 1) if len(X) == len(P) * 10 else np.zeros((len(X), 3))))), Skin(P, S['W'][i]), r))

    def pad_at(s, P): d = s.bull.dress; A = OC.finer(P, d.nu, d.nv, 2); N = np.cross(np.gradient(A, axis=0), np.gradient(A, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True); i = np.ix_(s.pi, s.pj); return (A[i] + N[i] * (.006 + s.puff[..., None])).reshape(-1, 3)

    def tassels(s, P):
        """Knotted ends along the two lower hems."""
        d = s.bull.dress; A = P.reshape(d.nu, d.nv, 3); V, F, C = [], [], []; col = [lin(c) for c in ('#8a5c1e', '#6d1a16', '#1d2a4a')]
        for m, (t, side, l, a) in enumerate(s.tas):
            e, e2 = (A[:, 0], A[:, 2]) if side == 0 else (A[:, -1], A[:, -3]); q = t * (d.nu - 1); i = min(int(q), d.nu - 2); f = q - i; p, p2 = e[i] * (1 - f) + e[i + 1] * f, e2[i] * (1 - f) + e2[i + 1] * f; dn = p - p2; dn /= np.linalg.norm(dn); dn = dn * .5 + V3(a * .5, 0, -.6); dn /= np.linalg.norm(dn); x = np.cross(dn, (1, .2, 0)); x /= np.linalg.norm(x); y = np.cross(dn, x); k = len(V)
            for h, r in ((0, .003), (.016, .0075), (.024, .0045), (.040, .0085), (.085, .0105)):
                for b in range(5): V.append(p + dn * h * l + (x * math.cos(b * 1.2566) + y * math.sin(b * 1.2566)) * r); C.append(col[(m // 3) % 3])
            for h in range(4):
                for b in range(5): F.append((k + h * 5 + b, k + h * 5 + (b + 1) % 5, k + h * 5 + 5 + (b + 1) % 5, k + h * 5 + 5 + b))
        return np.array(V), np.array(F), np.array(C)

    def brush(s, T):
        c = spline(T, 7); V, F = [], []; n = len(c)
        for a, b, l, r in s.tuft:
            q = a * (n - 1); i = min(int(q), n - 2); p = c[i] + (c[i + 1] - c[i]) * (q - i); dn = (c[-1] - c[-12]) * .5 + V3(0, 0, -.08); dn /= np.linalg.norm(dn); o = V3(math.cos(b), math.sin(b), 0) * r; k = len(V); t = V3(-math.sin(b), math.cos(b), 0) * .0022
            for h in (0, .4, .75, 1): m = p + dn * l * h + o * (.018 + .050 * math.sin(2.0 * h)); V += [m - t * (1 - .8 * h), m + t * (1 - .8 * h)]
            F += [(k + 2 * h, k + 2 * h + 1, k + 2 * h + 3, k + 2 * h + 2) for h in range(3)]
        return np.array(V), np.array(F)

    def sub(s, o, view, render): m = o.modifiers.new('s', 'SUBSURF'); m.levels, m.render_levels = 0, render; m.subdivision_type = 'CATMULL_CLARK'
    def rigid(s, o, bone): s.stiff.append((o, s.bull.J.index(bone)))

    def to(s, a, b):
        """Shows the picture a; b is the one after it."""
        [rail(o, (s.ring(a, sk, k), s.ring(b, sk, k))) for o, sk, k in s.bells]; B = s.bull; s.hide.to(B.body(a), B.body(b)); [m.to(at(a['ears'][k]), at(b['ears'][k])) for k, (m, at) in enumerate(s.ears)]; [rail(o, (a['B'][j], b['B'][j])) for o, j in s.stiff]; s.tail.to(*(pipe(spline(r['tail'], 7), s.tr, 20)[0] for r in (a, b))); s.br.to(*(s.brush(r['tail'])[0] for r in (a, b)))
        if s.rug: s.rug[0].to(*(s.rug[1](r['dress']) for r in (a, b))); s.pad.to(*(s.pad_at(r['dress']) for r in (a, b))); s.ts.to(*(s.tassels(r['dress'])[0] for r in (a, b))); [m.to(*(pipe(sk(r['B']), np.full(len(sk.V), q), 10)[0] for r in (a, b))) for m, sk, q in s.ropes]


def rest0(P, k): A = OC.finer(P, EU, EV, k).reshape(-1, 3); return np.r_[A, A]
def pipe(c, r, seg):
    """A tube through points c with radii r: points, faces, place along it (0 to 1)."""
    c = np.asarray(c, float); r = np.asarray(r, float); n = len(c); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; x = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (0, 1, 0)); X = []
    for t in T: x = x - t * (x @ t); x = x / np.linalg.norm(x); X.append(x)
    X = np.array(X); Y = np.cross(T, X); a = np.arange(seg) * 2 * math.pi / seg; P = c[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None]); i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); k = (j + 1) % seg; F = np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j], -1).reshape(-1, 4); return P.reshape(-1, 3), F, np.repeat(np.linspace(0, 1, n), seg)
def ball(c, r, seg):
    m = seg // 2; t, a = np.meshgrid(np.linspace(.02, math.pi - .02, m + 1), np.arange(seg) * 2 * math.pi / seg, indexing='ij'); P = np.stack([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)], -1) * r + np.asarray(c); i, j = np.meshgrid(np.arange(m), np.arange(seg), indexing='ij'); k = (j + 1) % seg; return P.reshape(-1, 3), np.stack([i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k, i * seg + k], -1).reshape(-1, 4)
def eye_mat():
    n = Mat('eye'); a = n.attr('ir', False); r = n.attr('rest'); g = n.noise(n.v('MULTIPLY', r, (260., 60., 260.)), 1., 3); iris = n.mix(n.map(g, .35, .65), '#8a4a14', '#c07a28'); iris = n.mix(n.map(a, .50, .66), iris, '#2a1408'); c = n.mix(n.map(a, .25, .29), '#030202', iris); c = n.mix(n.map(a, .66, .74), c, '#4a382c'); return n.set(Base_Color=c, Roughness=.06, Coat_Weight=1., Coat_Roughness=.01)
def rope_mat():
    n = Mat('rope'); r = n.attr('rest'); x = n.node('SeparateXYZ', r); y = x.node.outputs[1]; t = n.f('ABSOLUTE', n.f('SINE', n.f('ADD', n.f('MULTIPLY', x, 62.), n.f('MULTIPLY', y, 2 * math.pi)))); g = n.noise(r, 40., 3); return n.set(Base_Color=n.mix(n.map(t, 0, .7), '#3a2a18', n.mix(g, '#94774a', '#6f5534')), Roughness=.95, Normal=n.bump(t, .006, 1.))
def pad_mat():
    n = Mat('pad'); r = n.attr('rest'); g = n.noise(r, 5., 5, .65); f = n.noise(r, 90., 3); c = n.mix(n.map(g, .3, .7), '#7d6844', '#5c4a30'); return n.set(Base_Color=n.mix(n.map(f, .3, .7, 0, .4), c, '#a08a5e'), Roughness=.95, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', g, .02), n.f('MULTIPLY', f, .002)), 1., .9))


# ------------------------------------------------------------------ the land
def height(x, y):
    p = np.stack([x, y, 0 * x], -1); road = np.clip((np.abs(y) - .9) / 1.6, 0, 1); road = road * road * (3 - 2 * road); return (.30 * (speck(p, .11) - .5) + .05 * (speck(p, .6) - .5) + .10) * road + .016 * (speck(p, 2.4) - .5) + .009 * (speck(p, 8.) - .5) - .030 * np.exp(-((np.abs(y - .1 - .25 * (speck(p * [1, 0, 0], .2) - .5)) - .78) / .13) ** 2)


def earth_mat():
    n = Mat('earth'); p = n.node('NewGeometry'); a, b, c = n.noise(p, .35, 5, .6), n.noise(p, 3., 6, .65), n.noise(p, 38., 4, .6); k = n.node('TexVoronoi', Vector=p, Scale=26.); base = n.mix(n.map(a, .34, .66), '#8d6d4b', '#6f5338'); base = n.mix(n.map(b, .42, .68, 0, .8), base, '#a88a64'); base = n.mix(n.map(c, .52, .72, 0, .5), base, '#4b3826'); yy = n.node('SeparateXYZ', p).node.outputs[1]; base = n.mix(n.f('MULTIPLY', n.map(n.f('ABSOLUTE', yy), 1.0, 2.6, 1, 0, 'SMOOTHSTEP'), n.map(b, .3, .6, .25, .75)), base, '#b0926c'); base = n.mix(n.f('MULTIPLY', n.map(yy, 6., 9.), n.map(n.noise(n.v('MULTIPLY', p, (.02, .16, 0.)), 1., 2), .45, .55, 0, .55)), base, '#8f8250'); h = n.f('ADD', n.f('MULTIPLY', b, .05), n.f('ADD', n.f('MULTIPLY', c, .012), n.f('MULTIPLY', n.map(k, 0, .5, 1, 0), .010))); return n.set(Base_Color=base, Roughness=.95, Normal=n.bump(h, 1., .9), Specular_IOR_Level=.15)


def ground(x0, x1, y0, y1, step=.05, far=True):
    import bpy
    x, y = np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step); X, Y = np.meshgrid(x, y, indexing='ij'); m = earth_mat(); flat_mesh('ground', np.stack([X, Y, height(X, Y)], -1), OC.grid_faces(len(x), len(y)), m)
    if far:      # the wider plain, a little lower, so that the near ground lies on it
        q = np.sign(np.linspace(-1, 1, 161)) * np.abs(np.linspace(-1, 1, 161)) ** 3 * 5200; X, Y = np.meshgrid(q + (x0 + x1) / 2, q + (y0 + y1) / 2, indexing='ij'); near = (X > x0 - 1) & (X < x1 + 1) & (Y > y0 - 1) & (Y < y1 + 1); p = np.stack([X, Y, 0 * X], -1); d = np.hypot(X - (x0 + x1) / 2, Y - (y0 + y1) / 2); flat_mesh('plain', np.stack([X, Y, -.10 * near - .02 + 14 * np.clip((d - 300) / 1200, 0, 1) * (speck(p, .004) - .6)], -1), OC.grid_faces(161, 161), m)


class Grass:
    """Dry tufts, each a few dozen bent blades; the wind goes over them."""
    def __init__(s, spots, wind, seed=3, kinds=6, blades=46, tall=.34):
        import bpy
        g = np.random.RandomState(seed); n = Mat('grass'); c = n.col('c'); t = n.node('BsdfTranslucent', n.mix(1., c, '#e8d9a0', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.7, Specular_IOR_Level=.25); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .40; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); s.k, s.o = [], []; pal = [lin(c) for c in ('#a8894e', '#8f7440', '#b99c62', '#6f6a35', '#7d5f36')]
        for k in range(kinds):
            V, F, C = [], [], []; sz = g.uniform(.7, 1.25)
            for _ in range(int(blades * g.uniform(.6, 1.3))):
                a, r, l, bend = g.uniform(0, 6.28), .07 * g.rand() ** .6 * sz, tall * sz * g.uniform(.35, 1.15), g.uniform(.10, 1.1); d = V3(math.cos(a), math.sin(a), 0); p = d * r; e = V3(-d[1], d[0], 0) * g.uniform(.0018, .0034); q = len(V); c = pal[g.randint(5)] * g.uniform(.7, 1.15); an = g.uniform(.05, .35)
                for h in range(5): u = h / 4; V += [p - e * (1 - u * .85), p + e * (1 - u * .85)]; C += [c * (.55 + .5 * u)] * 2; an += bend / 4; p = p + (d * math.sin(an) + V3(0, 0, math.cos(an))) * l / 4
                F += [(q + 2 * h, q + 2 * h + 1, q + 2 * h + 3, q + 2 * h + 2) for h in range(4)]
            o = flat_mesh('tuft%d' % k, V, F, n.m, cols=dict(c=np.array(C))); s.k.append(o.data); bpy.data.objects.remove(o)
        s.wind = wind; s.at = []
        for x_, y_, sc in spots: o = bpy.data.objects.new('t', s.k[g.randint(kinds)]); bpy.context.scene.collection.objects.link(o); s.o.append(o); s.at.append((x_, y_, float(height(np.array(x_), np.array(y_))) - .01, g.uniform(0, 6.28), sc * g.uniform(.7, 1.25)))
        s.at = np.array(s.at)
    def to(s, t):
        """Leans every tuft with the wind of the moment (the blur of so small a movement does not show)."""
        from mathutils import Matrix, Quaternion, Vector
        P = s.at[:, :3]; w = s.wind(P + [0, 0, .3], t); w2 = s.wind(P + [0, 0, .3], t - .25); w = .5 * w + .5 * w2
        for o, (x, y, z, a, k), v in zip(s.o, s.at, w): l = math.hypot(v[0], v[1]); q = Quaternion((-v[1] / (l + 1e-6), v[0] / (l + 1e-6), 0), min(.012 * l ** 1.5, .7)); o.matrix_world = Matrix.LocRotScale(Vector((x, y, z)), q @ Quaternion((0, 0, 1), a), Vector((k, k, k)))


# ------------------------------------------------------------------ flags
class Flag:
    """A flag of real cloth on its pole. long, high: metres; end: height of the loose end against the pole side; cut: depth of the notch; kg: weight of a square metre."""
    def __init__(s, foot=(0, 0, 0), top=5.2, long=2.7, high=1.7, end=.42, cut=.30, kg=.21, wind=None, seed=1, nu=91, nv=57, stiff=1., lean=(0, 0), ties=5, slack=.055, live=1.):
        s.live, s.slack = live, slack; s.foot, s.top, s.wind, s.seed, s.nu, s.nv = np.array(foot, float), top, wind, seed, nu, nv; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); s.uv = np.stack([u.ravel(), v.ravel()], 1); half = high / 2 * (1 - (1 - end) * u); notch = cut * long * (1 - np.abs(2 * v - 1)) * u ** 3; s.rest = np.stack([u * long - notch, 0 * u, -high / 2 + (1 - 2 * v) * half], -1).reshape(-1, 3); s.long, s.high = long, high; s.lean = lean
        c = s.c = OC.Cloth(s.rest, .01); a = np.zeros(c.n); I = c.sheet(nu, nv, 0., 2.2e-3, .55 / stiff); q = c.quads; A = np.linalg.norm(np.cross(s.rest[q[:, 2]] - s.rest[q[:, 0]], s.rest[q[:, 3]] - s.rest[q[:, 1]]), axis=1) / 2
        for k in range(4): a += np.bincount(q[:, k], A / 4, c.n)
        hem = np.isin(np.arange(c.n), np.r_[I[:, 0], I[:, -1], I[-1]]); c.kg = a * kg * np.where(hem, 2.1, 1.); c.im = 1 / c.kg; s.pins = I[0][np.linspace(0, nv - 1, ties).round().astype(int)]; c.pin(s.pins); D = np.linalg.norm(s.rest[:, None] - s.rest[s.pins][None], axis=2); c.leash(np.arange(c.n), s.pins[D.argmin(1)], 1.004); c.drag = .25; c.cd = 1.5; g = np.random.RandomState(seed); s.p = g.uniform(0, 6.28, 6); s.rec = []

    def pole(s, t):
        """How far the top of the pole is bent aside by the wind, and the points at which the cloth is tied."""
        w = s.wind(s.foot[None] + [0, 0, s.top], t)[0]; d = V3(w[0], w[1], 0) * (.0050 + .0016 * math.sin(5.1 * t + s.p[0]) + .0010 * math.sin(8.3 * t + s.p[1])); return d + V3(s.lean[0], s.lean[1], 0)
    def tie(s, t): d = s.pole(t); z = s.rest[s.pins][:, 2]; z = z[0] + (z - z[0]) * (1 - s.slack) + s.top - .12; q = (z / s.top)[:, None] ** 1.8; return s.foot + np.stack([0 * z, 0 * z, z], 1) + d * q

    def air(s, P, t):
        """The stream behind a pole: it swings from side to side and rolls along the cloth, stronger towards the loose end."""
        w = s.wind(P, t); m = s.wind.mean * s.wind.swell(t); U = np.linalg.norm(m[:2]); e = m[:2] / U; r = np.clip((P[:, :2] - s.foot[:2]) @ e, 0, 9); z = P[:, 2]; a = 0
        for L, A, f, k in ((1.55, .34, .62, 2), (.92, .20, .70, 3), (2.6, .22, .55, 4)): a = a + A * np.sin(2 * math.pi * (r - f * U * t) / L + s.p[k] + .9 * np.sin(.8 * z + .37 * t * k))
        a = a * U * s.live * np.clip(.62 + .55 * r / s.long, 0, 1.2); w = w.copy(); w[:, 0] -= e[1] * a; w[:, 1] += e[0] * a; return w

    def run(s, n, warm=4., t0=0., sub=26):
        c = s.c; k0 = -int(warm * FPS); m = s.wind.mean[:2] / np.linalg.norm(s.wind.mean[:2]); T = s.tie(t0 + k0 / FPS); g = np.random.RandomState(s.seed); P = s.rest.copy(); P = np.stack([P[:, 0] * m[0], P[:, 0] * m[1], P[:, 2]], 1) * [.97, .97, 1]; P[:, 1] += .04 * np.sin(P[:, 0] * 4 + 2 * P[:, 2]); c.P = P + s.foot + [0, 0, s.top - .12]; c.P[s.pins] = T; c.goal = c.P.copy(); c.t = t0 + k0 / FPS
        for k in range(k0, n + 2):
            t = t0 + k / FPS; G = c.goal.copy(); G[s.pins] = s.tie(t); c.step(1 / FPS, sub, s.air, G)
            if k >= 0: s.rec.append(c.P.astype(np.float32).copy())
        return s.rec


def fog2(h, w, size, seed):
    """Smooth random patches 0..1 over a picture of h by w points; size: points (down, across)."""
    from scipy.ndimage import map_coordinates
    a, b = (size, size) if np.isscalar(size) else size; L = np.random.RandomState(seed).rand(int(h / a) + 5, int(w / b) + 5).astype(np.float32); y, x = np.arange(h) / a + 1.5, np.arange(w) / b + 1.5; from scipy.ndimage import map_coordinates as mc; K = np.stack([mc(q, [y, np.zeros(h) + 0], order=3, mode='nearest') for q in L.T[:, :, None]], 1); return np.clip(np.stack([mc(q[:, None], [x, np.zeros(w)], order=3, mode='nearest') for q in K], 0) if w > 1 else K[:, 1:2], 0, 1).astype(np.float32)


def sun_flag(path, uvshape, d=1500, seed=2):
    """Crimson cotton with a sun of ochre cloth sewn on, border and seams by hand, faded and frayed. Colours in <path>, in its fourth channel how many layers lie on each other."""
    from PIL import Image, ImageDraw, ImageFilter
    L_, H_ = uvshape; g = random.Random(seed); w, h = int(L_ * d), int(H_ * d); im = Image.new('RGB', (w, h), '#8e2a20'); th = Image.new('L', (w, h), 0); D, T = ImageDraw.Draw(im), ImageDraw.Draw(th); q = lambda p: [(x * d, y * d) for x, y in p]; j = lambda k: g.gauss(0, k)
    def sew(P, c, layer=90, st='#d9b36a', step=.017):
        """A piece of cloth sewn on: shadow of its edge, the piece, running stitches just inside."""
        P = [(x + j(.0016), y + j(.0016)) for x, y in P]; D.polygon(q(P), fill=c); T.polygon(q(P), fill=layer); D.line(q(P + P[:1]), fill='#4a0f0b', width=max(1, int(.0028 * d))); cx, cy = np.mean(P, 0); run = 0
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            m = math.hypot(x1 - x0, y1 - y0); k = max(1, int(m / step)); nx, ny = (y1 - y0) / (m + 1e-9), -(x1 - x0) / (m + 1e-9); sg = -1 if nx * ((x0 + x1) / 2 - cx) + ny * ((y0 + y1) / 2 - cy) > 0 else 1
            for a in range(k): u, v = (a + .15) / k, (a + .68) / k; o = sg * .007; D.line(q([(x0 + (x1 - x0) * u + nx * o, y0 + (y1 - y0) * u + ny * o), (x0 + (x1 - x0) * v + nx * o, y0 + (y1 - y0) * v + ny * o + j(.0006))]), fill=st, width=max(1, int(.0024 * d)))
    b = .085
    for y0, y1 in ((0, b), (H_ - b, H_)): D.rectangle([0, y0 * d, w, y1 * d], fill='#b98328'); T.rectangle([0, y0 * d, w, y1 * d], fill=130)
    D.rectangle([(L_ - b) * d, 0, w, h], fill='#b98328'); T.rectangle([(L_ - b) * d, 0, w, h], fill=130); D.rectangle([0, 0, .085 * d, h], fill='#6b4a22'); T.rectangle([0, 0, .085 * d, h], fill=230)
    for y in (b + .004, H_ - b - .004, b - .008, H_ - b + .008):
        for k in range(int(L_ / .02)): x = k * .02 + j(.0015); D.line(q([(x, y + j(.0008)), (x + .011, y + j(.0008))]), fill='#e2c27e' if b < y < H_ - b else '#5e160f', width=max(1, int(.0026 * d)))
    x = .085
    while x < L_ - .2:      # breadths of cloth joined by seams: hand looms are narrow
        x += .62 + j(.01); D.line(q([(x, b), (x + j(.004), H_ - b)]), fill='#5c0f0d', width=int(.004 * d)); T.line(q([(x, b), (x, H_ - b)]), fill=150, width=int(.014 * d))
    cx, cy, r = L_ * .365, H_ / 2, H_ * .150
    for k in range(16):
        a = 2 * math.pi * k / 16 + j(.02); lg = r * ((2.18 if k % 2 == 0 else 1.78) + j(.05)); wd = r * .235; n = (-math.sin(a), math.cos(a)); e = (math.cos(a), math.sin(a)); wav = 0 if k % 2 == 0 else .11 * r
        s1, s2 = [], []
        for u in np.linspace(0, 1, 9): R_ = r * 1.10 + (lg - r * 1.10) * u; o = wav * math.sin(2 * math.pi * u); f = wd * (1 - u) ** .8; s1.append((cx + e[0] * R_ + n[0] * (o + f), cy + e[1] * R_ + n[1] * (o + f))); s2.append((cx + e[0] * R_ + n[0] * (o - f), cy + e[1] * R_ + n[1] * (o - f)))
        sew(s1 + s2[::-1], g.choice(('#cf9330', '#c78828', '#d59d3c')))
    sew([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]], '#d39a36'); sew([(cx + r * .70 * math.cos(a), cy + r * .70 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 34)[:-1]], '#c4541e', 150)
    for k in range(8): a = k * math.pi / 4; sew([(cx + r * (.36 + .22 * math.cos(t)) * math.cos(a) - r * .10 * math.sin(t) * math.sin(a), cy + r * (.36 + .22 * math.cos(t)) * math.sin(a) + r * .10 * math.sin(t) * math.cos(a)) for t in np.linspace(0, 6.28, 14)[:-1]], '#e0b65c', 200)
    for px, py, a, bb in ((L_ * .70, H_ * .28, .085, .06), (L_ * .56, H_ * .80, .06, .075), (L_ * .84, H_ * .60, .05, .05)): sew([(px - a, py - bb), (px + a, py - bb * .9), (px + a * .95, py + bb), (px - a, py + bb * .92)], g.choice(('#7a1a14', '#a03420')), 150, '#3a0c08', .013)
    im = im.filter(ImageFilter.GaussianBlur(.0009 * d)); a = np.asarray(im).astype(np.float32) / 255; Y, X = np.mgrid[0:h, 0:w].astype(np.float32) / d; s1, s2, s3, s4 = fog2(h, w, d / 1.3, 1), fog2(h, w, d / 6., 2), (.5 * fog2(h, w, (d / 260., d / 9.), 3) + .5 * fog2(h, w, (d / 9., d / 260.), 7)), fog2(h, w, (d / 7.5, d / 2.2), 4); x = X / L_
    # sun and years: pale towards the loose end and along the hems, dusty in the folds; by the pole the dirt of ropes and hands, with rain marks running down from the top
    f = np.clip(.10 + .62 * x ** 1.5 + .42 * (s4 - .5) + .25 * (s1 - .5), 0, .78)[..., None]; grey = a.mean(2, keepdims=True); a = a * (1 - f) + (a * .62 + grey * .20 + np.array((.215, .150, .115))) * f; du = np.clip(.16 + .30 * x + .5 * (s1 - .5) + .35 * (s2 - .5), 0, .42)[..., None]; a = a * (1 - du) + np.array((.60, .47, .34)) * du
    di = np.clip(np.exp(-X / .20) * (.55 + .7 * s2) + .30 * np.exp(-X / .55) * s4 + .28 * np.exp(-(H_ - Y) / .10) * s2, 0, .72)[..., None]; run_ = np.clip(fog2(h, w, (d / .8, d / 9.), 5) - .56, 0, 1)[..., None] * np.exp(-Y / .7)[..., None] * 1.3; di = np.clip(di + run_, 0, .75); a = a * (1 - di) + a * np.array((.42, .36, .30)) * di; a *= (.80 + .12 * s2 + .28 * s3)[..., None]
    # frayed end and a few small holes
    t_ = np.asarray(th).astype(np.float32) / 255; al = np.ones((h, w), np.float32); al[(X > L_ - .012 - .030 * fog2(h, 1, d / 30., 6) ** 2 * 2)] = 0
    for px, py, rr in ((L_ * .90, H_ * .30, .012), (L_ * .78, H_ * .72, .008), (L_ * .93, H_ * .66, .018), (L_ * .62, H_ * .45, .006)): al[np.hypot(X - px, (Y - py) * (1 + .6 * s2)) < rr * (.7 + .6 * s3)] = 0
    Image.fromarray(np.dstack([np.clip(a * 255, 0, 255), t_ * 255]).astype(np.uint8), 'RGBA').save(path); Image.fromarray((al * 255).astype(np.uint8)).save(path[:-4] + '_a.png'); return path


def flag_mat(path):
    """Thin cotton: weave, seams that stand up, the light that comes through, darker where cloth lies on cloth."""
    import bpy
    n = Mat('flag'); u = n.attr('at'); r = n.attr('metre')
    def tex(f, data): t = n.N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.alpha_mode = 'CHANNEL_PACKED'; t.extension = 'EXTEND'; t.interpolation = 'Cubic'; n.L.new(u, t.inputs[0]); (setattr(t.image.colorspace_settings, 'name', 'Non-Color') if data else 0); return t.outputs
    c, th = tex(path, False)[:2]; al = tex(path[:-4] + '_a.png', True)[0]; sx = n.node('SeparateXYZ', r); sy = sx.node.outputs[1]; wv = n.f('ADD', n.f('ABSOLUTE', n.f('SINE', n.f('MULTIPLY', sx, 1900.))), n.f('ABSOLUTE', n.f('SINE', n.f('MULTIPLY', sy, 1900.)))); slub = n.noise(n.v('MULTIPLY', r, (7., 210., 1.)), 1., 3); slub2 = n.noise(n.v('MULTIPLY', r, (210., 7., 1.)), 1., 3); sl = n.f('ADD', slub, slub2)
    b = n.bump(n.f('ADD', n.f('MULTIPLY', wv, .00012), n.f('ADD', n.f('MULTIPLY', th, .0024), n.f('ADD', n.f('MULTIPLY', sl, .0013), n.f('MULTIPLY', n.noise(r, 14., 4), .004)))), 1., .8); c = n.v('SCALE', c, n.map(sl, .7, 1.3, .66, 1.24)); n.set(Base_Color=c, Roughness=.86, Normal=b, Sheen_Weight=.08, Specular_IOR_Level=.2)
    tr = n.node('BsdfTranslucent', n.v('SCALE', c, n.map(th, 0, 1, 1.35, .28)), b); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .5; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(tr, x.inputs[2]); y = n.N.new('ShaderNodeMixShader'); n.put(al, y.inputs[0]); n.L.new(n.node('BsdfTransparent'), y.inputs[1]); n.L.new(x.outputs[0], y.inputs[2]); n.L.new(y.outputs[0], n.o.inputs[0]); return n.m


class Banner:
    """A Flag shown in Blender, with pole, knob and cords."""
    def __init__(s, fl, art, finial='spear'):
        s.f = fl; s.k = 3; a, b = (fl.nu - 1) * s.k + 1, (fl.nv - 1) * s.k + 1; uv = OC.finer(np.c_[fl.uv, 0 * fl.uv[:, :1]], fl.nu, fl.nv, s.k).reshape(-1, 3); met = OC.finer(fl.rest, fl.nu, fl.nv, s.k).reshape(-1, 3)[:, [0, 2, 1]]; s.o = Mover(flat_mesh('flag', s.cloth(fl.rec[0]), OC.grid_faces(a, b), flag_mat(art), dict(at=np.c_[uv[:, 0], 1 - uv[:, 1], 0 * uv[:, 0]], metre=met)))
        n = Mat('lacquer'); r = n.attr('rest'); g = n.noise(n.v('MULTIPLY', r, (30., 30., 1.2)), 1., 5, .6); wear = n.map(n.noise(r, 7., 6, .7), .50, .62); n.set(Base_Color=n.mix(wear, n.mix(g, '#3b1410', '#54201a'), '#7c5a38'), Roughness=n.map(wear, 0, 1, .38, .8), Normal=n.bump(n.f('ADD', n.f('MULTIPLY', g, .002), n.f('MULTIPLY', wear, -.0015)), 1., .8)); P, F = s.stick(0); s.p = Mover(flat_mesh('pole', P, F, n.m, dict(rest=P)))
        m = Mat('brass'); r = m.attr('rest'); g = m.noise(r, 34., 5, .65); m.set(Base_Color=m.mix(m.map(g, .42, .66), '#c79a45', '#6b4a1e'), Metallic=.95, Roughness=m.map(g, .35, .7, .24, .55), Normal=m.bump(g, .002, .5)); P, F = s.knob(0); s.q = Mover(flat_mesh('knob', P, F, m.m, dict(rest=P)))
        s.cords = []
        for k in (0, 1): c = OC.Cloth(np.stack([.02 * np.arange(26) * .9, 0 * np.arange(26.), -.045 * np.arange(26)], 1), .0035); c.cord(range(26), .02); c.pin([0]); c.drag = 1.2; s.cords.append(c)
        s.crec = []; g = np.random.RandomState(9)
        for k in range(-60, len(fl.rec)):
            t = k / FPS; tp = fl.tie(t)[0] + [0, 0, .05]
            for i, c in enumerate(s.cords):
                if k == -60: c.P += tp; c.goal = c.P.copy()
                w = fl.wind(c.P, t); rel = w - c.V; c.V += 1 / FPS * .55 * rel * np.linalg.norm(rel, axis=1, keepdims=True) * .35; G = c.goal.copy(); G[0] = tp + [0, .02 * (2 * i - 1), -.03 * i]; c.step(1 / FPS, 16, None, G, 2)
            if k >= 0: s.crec.append([c.P.copy() for c in s.cords])
        s.cm = []; mt = plain('cord', '#8f6a2c', .8, .002, 120)
        for i in (0, 1): P, F = s.cordmesh(s.crec[0][i]); s.cm.append(Mover(flat_mesh('cord', P, F, mt)))
    def cloth(s, P): return OC.finer(P, s.f.nu, s.f.nv, s.k).reshape(-1, 3)
    def spine(s, t): z = np.linspace(0, s.f.top + .02, 40); return s.f.foot + np.stack([0 * z, 0 * z, z], 1) + s.f.pole(t) * ((z / s.f.top) ** 1.8)[:, None]
    def stick(s, t): c = s.spine(t); P, F, _ = pipe(c, np.linspace(.034, .024, 40), 18); return P, F
    def knob(s, t):
        c = s.spine(t); d = c[-1] - c[-2]; d /= np.linalg.norm(d); h = np.array((0, .02, .035, .05, .075, .10, .125, .14, .155, .19, .25, .32, .40, .45)); r = np.array((.030, .034, .027, .030, .052, .058, .048, .026, .020, .040, .052, .036, .014, .002)); P, F, _ = pipe(c[-1] + h[:, None] * d, r, 28); return P, F
    def cordmesh(s, C): c = spline(C, 3); r = np.full(len(c), .0065); r[-14:-9] = .014; r[-9:] = [.010, .015, .017, .018, .019, .020, .021, .016, .001]; P, F, _ = pipe(c, r, 8); return P, F
    def to(s, k): t = k / FPS; r = s.f.rec; s.o.to(s.cloth(r[k]), s.cloth(r[k + 1])); s.p.to(s.stick(t)[0], s.stick(t + 1 / FPS)[0]); s.q.to(s.knob(t)[0], s.knob(t + 1 / FPS)[0]); [m.to(s.cordmesh(s.crec[k][i])[0], s.cordmesh(s.crec[k + 1][i])[0]) for i, m in enumerate(s.cm)]


# ------------------------------------------------------------------ dust
class Dust:
    """Dust that is really in the air: every foot that comes down or drags throws up grains of earth, which the wind carries off, curls and thins out.
    puffs: (moment, x, y, strength, forward) in seconds and metres. For each picture the cloud is written as a VDB grid and lit by the sun like smoke."""
    def __init__(s, puffs, wind, box, cell=.05, seed=5, grains=700, dens=1., tint='#c9a57a', grow=1.):
        import bpy
        s.puffs, s.wind, s.cell, s.dens, s.grow = sorted(puffs), wind, cell, dens, grow; s.lo, s.hi = np.array(box[0], float), np.array(box[1], float); s.seed, s.grains = seed, grains; s.P = np.zeros((0, 3)); s.V = np.zeros((0, 3)); s.b = np.zeros(0); s.m = np.zeros(0); s.k = 0; s.t = None; g = np.random.RandomState(seed); s.K = g.normal(size=(24, 3)); s.K *= (2 * math.pi / np.repeat((1.3, .7, .38, .22), 6) / np.linalg.norm(s.K, axis=1))[:, None]; s.A = np.cross(s.K, g.normal(size=(24, 3))); s.A *= (np.repeat((.20, .20, .15, .10), 6) / np.linalg.norm(s.A, axis=1))[:, None]; s.ph = g.uniform(0, 6.28, 24)
        n = Mat('dust'); v = n.node('VolumePrincipled'); q = v.node; q.inputs['Color'].default_value = (*lin(tint), 1); q.inputs['Density'].default_value = 1.; q.inputs['Density Attribute'].default_value = 'density'; q.inputs['Anisotropy'].default_value = .45; n.L.new(v, n.o.inputs['Volume']); [n.L.remove(l) for l in list(n.o.inputs[0].links)]; s.mat = n.m; s.ob = None
    def go(s, t):
        """Forward to the moment t, always in the same small steps, so that every machine gets the same cloud."""
        h = 1 / FPS / 2
        if s.t is None: s.t = round((s.puffs[0][0] if s.puffs else t) / h) * h
        while s.t < t - 1e-6:
            while s.k < len(s.puffs) and s.puffs[s.k][0] <= s.t:
                _, x, y, f, fw = s.puffs[s.k]; g = np.random.RandomState(s.seed + 97 * s.k); n = int(s.grains * f); a = g.uniform(0, 6.28, n); r = .17 + .07 * g.rand(n); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); z = float(height(np.array(x), np.array(y))); sp = g.gamma(2., .33, n) * f ** .5; s.P = np.r_[s.P, d * r[:, None] + [x, y, z + .02]]; s.V = np.r_[s.V, d * sp[:, None] + np.stack([fw * g.rand(n), 0 * a, g.gamma(1.6, .28, n) * f ** .5], 1)]; s.b = np.r_[s.b, np.full(n, s.t)]; s.m = np.r_[s.m, g.uniform(.4, 1.6, n) / s.grains * 700]; s.k += 1
            if len(s.P):
                w = s.wind(s.P, s.t) * np.clip(.18 + s.P[:, 2:] * .9, 0, 1) * [1, 1, .3]; c = np.sin(s.P @ s.K.T + s.ph + .9 * s.t) @ s.A; age = s.t - s.b; w = w + c * np.clip(age * 2, 0, 1)[:, None] + [0, 0, .05]; s.V += (w - s.V) * (1 - math.exp(-4.2 * h)); s.P += s.V * h; gz = height(s.P[:, 0], s.P[:, 1]) + .01; s.P[:, 2] = np.maximum(s.P[:, 2], gz); live = age < 6.; s.P, s.V, s.b, s.m = s.P[live], s.V[live], s.b[live], s.m[live]
            s.t += h
    def to(s, t, path):
        import bpy
        from scipy.ndimage import gaussian_filter
        bpy.utils.expose_bundled_modules(); import openvdb as vdb
        s.go(t); n = np.ceil((s.hi - s.lo) / s.cell).astype(int); G = np.zeros(n, np.float32); age = s.t - s.b if len(s.P) else np.zeros(0); rad = (.035 + .16 * np.clip(age, 0, 6) ** .6) * s.grow; mass = s.m * np.exp(-age / 2.2) * np.minimum(age / .06, 1); q = (s.P - s.lo) / s.cell
        for a, b in ((q * s.grow, q2 * s.grow) for q, q2 in ((0, .08), (.08, .13), (.13, .20), (.20, .30), (.30, 9))):
            k = (rad >= a) & (rad < b)
            if not k.any(): continue
            H_ = np.zeros(n, np.float32); i = np.floor(q[k] - .5).astype(int); f = q[k] - .5 - i
            for c in range(8): d = np.array((c & 1, c >> 1 & 1, c >> 2 & 1)); j = i + d; ok = ((j >= 0) & (j < n)).all(1); np.add.at(H_, tuple(j[ok].T), (mass[k] * np.prod(np.where(d, f, 1 - f), 1))[ok])
            G += gaussian_filter(H_, min(rad[k].mean(), .36 * s.grow) / s.cell, truncate=2.6)
        G *= s.dens * .0032 / s.cell ** 3; e = np.arange(n[2]) * s.cell; G[G < .004] = 0
        for ax in range(3):      # nothing ends at a wall
            m = np.minimum(np.arange(n[ax]), n[ax] - 1 - np.arange(n[ax])) / 5.; G *= np.clip(m if ax < 2 else np.minimum(1, m[::1] + (np.arange(n[ax]) < n[ax] / 2)), 0, 1).reshape([-1 if k == ax else 1 for k in range(3)])
        g = vdb.FloatGrid(); g.copyFromArray(G); g.name = 'density'; g.gridClass = vdb.GridClass.FOG_VOLUME; g.transform = vdb.createLinearTransform(s.cell); g.transform.postTranslate(tuple(float(x) for x in s.lo + s.cell / 2)); vdb.write(path, grids=[g])
        if s.ob: v = s.ob.data; bpy.data.objects.remove(s.ob); bpy.data.volumes.remove(v)
        v = bpy.data.volumes.new('dust'); v.filepath = path; v.materials.append(s.mat); s.ob = bpy.data.objects.new('dust', v); bpy.context.scene.collection.objects.link(s.ob)


def footfalls(walk, t0, t1, power=1.):
    """The puffs of an elephant's feet: one when it comes down, a small one when the toe leaves."""
    P = []
    for leg in LAND:
        duty = .745 if leg[0] == 'F' else .715; m = math.floor((t0 - walk.t0) / walk.T) - 1
        while True:
            t = walk.t0 + (m + LAND[leg]) * walk.T
            if t > t1: break
            if t >= t0: a = walk.foot(leg, t + .15)[0]; j = walk.jit[m % 64][2]; P += [(t + .02, a[0], a[1], power * (1 + .35 * j), .15), (t + duty * walk.T, a[0] - .05, a[1], power * .42 * (1 + .3 * j), -.45)]
            m += 1
    return P


class Woods:
    """Trees of the dry plain, grown twig by twig: a few kinds, each copied to many places, no two turned or sized alike."""
    def __init__(s, kinds=5, seed=21, leaves=5200):
        import bpy
        bark, n = plain('bark', '#4f4033', .95, .02, 9), Mat('leaf'); c = n.col('c'); tr = n.node('BsdfTranslucent', n.mix(1., c, '#e6e890', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.6, Specular_IOR_Level=.3); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .35; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(tr, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); s.k = []
        for k in range(kinds):
            g = np.random.RandomState(seed + k); tall = g.uniform(6., 11.); flat = g.uniform(.45, .95); P, F, tips = [], [], []; off = 0
            def limb(a, d, l, r, deep):
                nonlocal off
                n_ = 6; pts = [a]; q = d
                for _ in range(n_): q = q + g.normal(size=3) * .13 + [0, 0, .05 if deep else .0]; q /= np.linalg.norm(q); pts.append(pts[-1] + q * l / n_)
                v, f, _ = pipe(pts, np.linspace(r, r * .62, n_ + 1), 6 if deep else 10); P.append(v); F.append(f + off); off += len(v); e = pts[-1]
                if deep >= 4: tips.append((e, l)); return
                if deep >= 2: tips.append((pts[4], l * .8))
                for _ in range(g.randint(2, 4) if deep else g.randint(3, 6)):
                    az = g.uniform(0, 6.28); up = q + V3(math.cos(az), math.sin(az), flat * g.uniform(-.2, .7)) * g.uniform(.6, 1.1); limb(e if g.rand() < .6 else pts[g.randint(3, n_)], up / np.linalg.norm(up), l * g.uniform(.58, .80), r * .60, deep + 1)
            limb(V3(0, 0, -.2), V3(g.normal() * .1, g.normal() * .1, 1) , tall * .30, tall * .028, 0); w = flat_mesh('wood%d' % k, np.concatenate(P), np.concatenate(F), bark); C = np.array([e for e, _ in tips]); L = np.array([l for _, l in tips]); i = g.randint(len(C), size=leaves); o = g.normal(size=(leaves, 3)) * (L[i] * .42)[:, None] * [1, 1, .55]; c0 = C[i] + o; u = g.normal(size=(leaves, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(u, g.normal(size=(leaves, 3))); v /= np.linalg.norm(v, axis=1, keepdims=True); sz = g.uniform(.07, .19, leaves)[:, None]; V = np.stack([c0 - u * sz, c0 - v * sz * .5, c0 + u * sz, c0 + v * sz * .5], 1).reshape(-1, 3); col = np.array([lin(q) for q in ('#4d5a2a', '#5f6a34', '#6e6b38', '#3f4a24')])[g.randint(4, size=leaves)] * g.uniform(.6, 1.2, (leaves, 1)); lf = flat_mesh('leaves%d' % k, V, np.arange(leaves * 4).reshape(-1, 4), n.m, cols=dict(c=np.repeat(col, 4, 0)), smooth=False); s.k.append((w.data, lf.data)); [bpy.data.objects.remove(o) for o in (w, lf)]
    def put(s, k, x, y, size, turn):
        import bpy
        for d in s.k[k % len(s.k)]: o = bpy.data.objects.new('tree', d); bpy.context.scene.collection.objects.link(o); o.location = (x, y, float(height(np.array(x), np.array(y))) - .1); o.rotation_euler = (0, 0, turn); o.scale = (size,) * 3


def stones(n, x0, x1, y0, y1, seed=4):
    import bpy
    g = np.random.RandomState(seed); m = plain('stone', '#8a7458', .9, .006, 12); K = []
    for k in range(5): P, F = ball((0, 0, 0), 1., 18); P = P * (1 + .55 * (speck(P + 3 * k, 1.4) - .5) + .2 * (speck(P + 3 * k, 4.) - .5))[:, None] * [1, g.uniform(.6, .9), g.uniform(.4, .65)]; o = flat_mesh('stone', P, F, m); K.append(o.data); bpy.data.objects.remove(o)
    for _ in range(n): o = bpy.data.objects.new('s', K[g.randint(5)]); bpy.context.scene.collection.objects.link(o); x, y = g.uniform(x0, x1), g.uniform(y0, y1); q = min(.012 * (1 / g.uniform(.02, 1)) ** .75, .16); o.location = (x, y, float(height(np.array(x), np.array(y))) + q * .1); o.scale = (q,) * 3; o.rotation_euler = (0, 0, g.uniform(0, 6.28))


# ------------------------------------------------------------------ the movement, kept small in the repository, so that every computer draws the same one
MOVES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'film')
def pack(what, data):
    """Points to a fifth of a millimetre."""
    os.makedirs(MOVES, exist_ok=True); Z = {}
    for k, v in data.items():
        v = np.asarray(v)
        if v.ndim >= 3 and v.shape[-1] == 3: c = v.reshape(len(v), -1, 3).mean(1).astype(np.float64); q = np.round((v - c.reshape((len(v),) + (1,) * (v.ndim - 2) + (3,))) / 2e-4).astype(np.int32); assert abs(q).max() < 32767, k; Z[k + '__c'] = c; Z[k + '__q'] = np.concatenate([q[:1], np.diff(q, axis=0)]).astype(np.int16)
        else: Z[k] = v
    f = os.path.join(MOVES, what + '.npz'); np.savez_compressed(f + '.tmp.npz', **Z); os.replace(f + '.tmp.npz', f); print('kept', f, os.path.getsize(f) // 1000, 'kB')


def unpack(what):
    Z = np.load(os.path.join(MOVES, what + '.npz')); D = {}
    for k in Z.files:
        if k.endswith('__q'): n = k[:-3]; c = Z[n + '__c']; q = np.cumsum(Z[k].astype(np.int32), 0); D[n] = (q * 2e-4 + c.reshape((len(q),) + (1,) * (q.ndim - 2) + (3,))).astype(np.float32)
        elif not k.endswith('__c'): D[k] = Z[k]
    return D


def pack_bull(what, rec): pack(what, dict(t=[r['t'] for r in rec], B=np.array([r['B'] for r in rec], np.float32), load=np.array([[r['load'][k] for k in LAND] for r in rec], np.float32), ears=np.array([r['ears'] for r in rec]), tail=np.array([r['tail'] for r in rec]), dress=np.array([r['dress'] for r in rec])))
def ears_clear(b, rec):
    """The ears lie on the neck and shoulder, never in them: whatever has sunk in is lifted out, together with what is round it and with the pictures before and after."""
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter as gf, maximum_filter as mf
    H = b.J.index('head'); D = np.zeros((2, len(rec), EU, EV), np.float32); X, Y, Z = b.S['V'].T; near = np.flatnonzero((X > .3) & (X < 1.9) & (Z > 1.2)); N0 = b.S['N'][near]; X = X[near]; edge = np.linspace(0, 1, EV)
    for k, r in enumerate(rec):
        V = b.body(r)[near]; tr = cKDTree(V)
        for e in (0, 1):
            P = r['ears'][e].reshape(-1, 3); side = r['B'][H][:3, 1] * b.ears[e][2]; i = tr.query(P)[1]; n = N0[i]; rope = np.exp(-((X[i] - 1.15) / .28) ** 2); d = ((P - V[i]) * n).sum(1); D[e, k] = (np.clip(.022 + .050 * rope - d, 0, .30) / np.maximum(n @ side, .45)).reshape(EU, EV) * np.clip((edge - .06) / .2, 0, 1)
    for e in (0, 1):
        q = gf(mf(D[e], (3, 3, 3)), (1.6, 1.4, 1.2)) * np.clip(edge / .25, 0, 1)
        for k, r in enumerate(rec): r['ears'][e] = (r['ears'][e].reshape(EU, EV, 3) + q[k][..., None] * r['B'][H][:3, 1] * b.ears[e][2]).reshape(r['ears'][e].shape)
    print('ears lifted, cm: most %.1f, usual %.1f' % (D.max() * 100, D[D > 0].mean() * 100 if (D > 0).any() else 0)); return rec
def unpack_bull(what): D = unpack(what); return [dict(t=float(D['t'][k]), B=D['B'][k].astype(float), load=dict(zip(LAND, D['load'][k])), ears=list(D['ears'][k].astype(float)), tail=D['tail'][k].astype(float), dress=D['dress'][k].astype(float)) for k in range(len(D['t']))]


# ------------------------------------------------------------------ the pieces
WIND = OC.Wind((-2.6, .9, 0), .42, 2)
def bull_for(what):
    if what == 'elephant': return Bull(Walk(period=2., stride=1.64, t0=0., heavy=1.), .02, CAST, Dress(), OC.Wind((-1.3, .25, 0), .35, 2))


def flag_for(): return Flag(wind=OC.Wind((5.2, 1.0, 0), .36, 3), seed=4)


def move_(what):
    if what == 'flag': f = flag_for(); f.run(96, 3., sub=34); far = far_flags(); [q.run(96, 3., sub=20) for q in far]; return pack('flag', dict(cloth=f.rec, **{'far%d' % i: q.rec for i, q in enumerate(far)}))
    
    if what == 'army':
        import opening_land as LA
        F = LA.army_flags(); [f.run(96, 3., sub=18) for f in F]; return pack('army', {'flag%d' % i: f.rec for i, f in enumerate(F)})
    if what == 'horses': Z = {'hair%d' % i: np.array([np.concatenate(h) for h in r.hair], np.float32) for i, r in enumerate(riders(dressed=False))}; F = rider_flags(); [f.run(96, 3., sub=20) for f in F.values()]; Z.update({'flag%d' % i: f.rec for i, f in F.items()}); return pack('horses', Z)
    n = {'elephant': 96}[what]; b = bull_for(what); pack_bull(what, ears_clear(b, b.run(0, n + 1, FPS, warm=4.)))


def wall_far(y0=62., seed=3):
    """Battlements of a hill fort far behind, out of focus in the evening haze: round towers, a wall with pointed merlons, weathered, no two alike."""
    g = np.random.RandomState(seed); V, F = [], []; off = 0
    def add(v, f): nonlocal off; V.append(v); F.append(f + off); off += len(v)
    def merlon(x, y, z, w, h, turn):
        a = np.array([(-.5, 0), (.5, 0), (.5, .52), (.40, .74), (.22, .90), (0, 1), (-.22, .90), (-.40, .74), (-.5, .52)]) * [w, h]; a = a + g.normal(size=a.shape) * .02; n = len(a); q = np.concatenate([np.c_[a[:, 0], np.full(n, e), a[:, 1]] for e in (-.28, .28)] + [[(0, -.28, h * .4), (0, .28, h * .4)]]); c, s_ = math.cos(turn), math.sin(turn); q = np.c_[q[:, 0] * c - q[:, 1] * s_ + x, q[:, 0] * s_ + q[:, 1] * c + y, q[:, 2] + z]; k = np.arange(n); m = (k + 1) % n; add(q, np.concatenate([np.stack([k, m, m + n, k + n], 1), np.stack([m, k, 0 * k + 2 * n, 0 * k + 2 * n], 1), np.stack([k + n, m + n, 0 * k + 2 * n + 1, 0 * k + 2 * n + 1], 1)]))
    def tower(x, y, r, top):
        z = np.array((-2, top - 3.4, top - 2.6, top - 2.4, top - 2.0, top - 1.9, top)); v, f, _ = pipe(np.c_[0 * z + x, 0 * z + y, z], np.array((1.16, 1.02, 1.0, 1.07, 1.07, 1.01, 1.0)) * r, 40); add(v, f); n = int(2 * math.pi * r / 1.35)
        for i in range(n): a = 2 * math.pi * i / n; merlon(x + r * .96 * math.cos(a), y + r * .96 * math.sin(a), top - .05, .98, 1.25 * g.uniform(.9, 1.05) * (.45 if g.rand() < .08 else 1), a + math.pi / 2)
    def wall(x0, x1, y0_, y1_, t0, t1):
        n = int(abs(x1 - x0) / 1.4); a = math.atan2(y1_ - y0_, x1 - x0); v = np.array([(x, y + e, z) for x, y, tp in ((x0, y0_, t0), (x1, y1_, t1)) for e in (-.9, .9) for z in (-2, tp)], float); add(v, np.array([(0, 1, 5, 4), (2, 6, 7, 3), (1, 3, 7, 5)]))
        for i in range(n):
            q = (i + .5) / n
            if g.rand() > .05: merlon(x0 + (x1 - x0) * q, y0_ + (y1_ - y0_) * q - .6, t0 + (t1 - t0) * q - .05, 1.02, 1.25 * g.uniform(.88, 1.05), a)
    tower(-14.5, y0, 4.2, 13.6); wall(-10.5, 13., y0 + 2, y0 + 5, 10.6, 10.0); tower(17., y0 + 6, 3.6, 12.2); wall(20.5, 52., y0 + 7, y0 + 16, 9.6, 9.8); wall(-60., -18.5, y0 + 10, y0 + 2, 10.9, 11.4)
    n = Mat('far'); P = n.node('TexCoord', out=3); a = n.noise(P, .35, 6, .65); b = n.noise(n.v('MULTIPLY', P, (1.6, 1.6, .12)), 1., 4); n.set(Base_Color=n.mix(n.map(b, .42, .66), n.mix(n.map(a, .35, .65), '#8d6b4a', '#a98a63'), '#4f4335'), Roughness=.95); return flat_mesh('fort', np.concatenate(V), np.concatenate(F), n.m, smooth=False)


FAR = (((-14.5, 60., 13.4), 3.6, 11), ((6.2, 63.4, 10.2), 2.8, 12), ((17., 67.5, 12.0), 3.4, 13))      # poles on the fort: foot, height, seed
def far_flags(): return [Flag(foot=a, top=h, long=2.4, high=1.35, end=.5, wind=OC.Wind((5.6, .8, 0), .34, sd), seed=sd, nu=37, nv=23) for a, h, sd in FAR]


def draw_flag(frames):
    import bpy, time
    K = unpack('flag'); rec = K['cloth'].astype(float); art = os.path.join(CAST, 'sunflag.png'); f = flag_for(); f.rec = rec
    if not os.path.exists(art): sun_flag(art, (2.7, 1.7))
    s, cam = scene(sun=(74., 10.), exposure=-1.05, clouds=1.15); cam.data.lens = 58; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 6.55; cam.data.dof.aperture_fstop = 2.8; wall_far(); far = far_flags(); FB = []
    for i, q in enumerate(far):
        q.rec = K['far%d' % i].astype(float); m = plain('far cloth', ('#8a5a22', '#6e1f18', '#8a5a22')[i], .9); FB.append(Mover(flat_mesh('farflag', q.rec[0], OC.grid_faces(q.nu, q.nv), m))); z = np.linspace(0, q.top, 12); P, F, _ = pipe(q.foot + np.stack([0 * z, 0 * z, z], 1), np.full(12, .05), 8); flat_mesh('farpole', P, F, plain('farpole', '#3a2a20'))
    B = Banner(f, art); import opening_land as LA; LA.haze((74., 10.), far=380., low=1e5, eye=2.3); d = os.path.join(OUT, 'flag'); os.makedirs(d, exist_ok=True)
    for k in frames:
        p = os.path.join(d, '%04d.png' % k)
        if os.path.exists(p): continue
        t0 = time.time(); B.to(k); [m.to(q.rec[k], q.rec[k + 1]) for m, q in zip(FB, far)]; at = lambda t: look((2.0 - .10 * t, -6.3 + .12 * t, 2.3), (1.28, 0, 4.22)); rail(cam, (at(k / FPS), at((k + 1) / FPS))); s.frame_set(1); s.cycles.seed = k; s.render.filepath = p + '.part.png'; shoot(p); print('picture', k, round(time.time() - t0, 1), 's', flush=True)


def by_hand(t, k, size):
    """A camera held by a person: slow, small and never the same."""
    g = np.random.RandomState(k); return size * sum(V3(*g.normal(size=3)) * math.sin(2 * math.pi * f * t + p) / (1 + f) for f, p in zip((.21, .37, .62, .95, 1.6), g.uniform(0, 6.28, 5)))


def country(LA, sun, C0, clear=15., seed=31, palms=14, wide=0.):      # wide: metres to both sides that are planted as well, for an eye that travels far
    """Trees, bushes, three ranges of hills with the fort, and the air: the same place in every shot of the march."""
    G_ = LA.Grove(); g = np.random.RandomState(seed); seen = []
    def spread(kind, n, y0, y1, a, b_, pw=1.3):
        for _ in range(round(n * (1 + wide / 16))):
            y = y0 + (y1 - y0) * g.rand() ** pw; x = C0[0] - .32 * (y - C0[1]) + g.uniform(-.44, .44) * (y - C0[1]) + (g.uniform(-wide, wide) if wide else 0)
            if any(math.hypot(x - q, y - k) < 3.2 for q, k in seen) or 19.5 < y < 27.5 or 28 < y < 31 or 34.5 < y < 47: continue
            if kind != 'bush': seen.append((x, y))
            G_.put(kind, x, y, g.uniform(a, b_), g.uniform(0, 6.28), g.randint(9), None if y < 300 else -1)
    spread('khejri', 24, 56, 420, .75, 1.1, 1.); spread('neem', 12, 100, 420, .8, 1.15, 1.); spread('date', palms, 60, 260, .85, 1.15); palms < 9 and spread('khejri', 26, 48, 170, .8, 1.2); spread('bush', 7, 15, 19, .35, .6); spread('bush', 170, 56, 330, .8, 1.8)
    X, Y, Z = LA.ridge(820., 270., 165., -1100, 700, 3); LA.fort(X, Y, Z, -330., -30.); LA.ridge(2000., 620., 430., -2600, 1700, 8, n=(420, 80)); LA.ridge(3700., 900., 720., -4600, 2900, 5, n=(380, 70)); LA.haze(sun, clear=clear)
HORSES = [(2, 0., 0., 0., None), (0, -2.7, 2.1, .13, None), (4, 2.5, 3.9, .31, None), (1, -5.6, 4.6, .22, 1), (3, 5.4, 6.2, .05, 0), (5, -1.0, 7.6, .40, None), (6, -8.4, 3.0, .27, None), (7, 3.4, 9.4, .17, 3)]      # coat, x, y, time of the first hoof, flag
# no two gallop alike. Per rider: time of one stride (s), speed (m/s; the camera keeps the first one's), where in the stride he is at the start, the leading foreleg, the horse's own way, the man's own way.
# The starts were searched so that horses which are seen beside each other hardly ever put the same foot down together.
GAITS = [(.500, 8.00, .00, 'R', dict(), dict(fore=-.14, side=.13)),
         (.466, 7.96, .05, 'L', dict(nod=1.35, high=-4, late=.05, rock=1.15, side=1.5, rise=1.1), dict(lean=7, twist=-9, rise=1.4, late=.06, fore=.36, side=.20)),
         (.474, 8.14, .30, 'L', dict(nod=.70, high=6, late=-.04, rock=.85, side=.8, rise=.85), dict(lean=-7, twist=6, rise=.8, late=-.04, fore=-.18, side=.10)),
         (.481, 8.06, .54, 'R', dict(nod=1.15, high=2, late=.03, side=1.3), dict(lean=3, twist=10, rise=1.1, fore=.35, side=.12)),
         (.531, 7.90, .92, 'R', dict(nod=1.30, high=-6, rock=1.12, rise=1.12), dict(lean=10, twist=-5, rise=1.5, late=.08, fore=-.25, side=.04)),
         (.522, 7.90, .63, 'L', dict(nod=.80, high=4, late=.06, rise=1.1), dict(lean=-4, twist=-12, late=.03, fore=.12, side=.22)),
         (.489, 8.13, .76, 'R', dict(nod=1.05, high=8, rock=.9, rise=.8), dict(lean=5, twist=4, rise=.7, late=-.06, fore=.30, side=.21)),
         (.512, 8.04, .31, 'L', dict(nod=1.2, high=-2, late=-.05, side=1.4), dict(lean=-2, twist=8, rise=1.2, late=.05, fore=-.20, side=.15))]
def gait_of(i):
    """The pace of one horse without its body, for the dust, the sound and the tests."""
    import opening_horse as HO
    sd, x, y, _, _ = HORSES[i]; T, v, ph, lead, way, _ = GAITS[i]; return HO.Canter(T, v * T, -ph * T, x + v * -ph * T, y, lead, land_at, seed=sd, own=way)
def land_at(x, y): return float(height(np.array(float(x)), np.array(float(y))))
def riders(kept=None, n=96, dressed=True):
    import opening_army as OA, opening_land as LA; L = []
    for i, (sd, x, y, _, f) in enumerate(HORSES):
        g = gait_of(i); L.append(OA.Rider(sd, g.x0, y, g.T, g.L, t0=g.t0, cache=CAST, n=n, wind=OC.Wind((-1., .5, 0), .35, 40 + i), flag=None if f is None else LA.FLAGS[f][0] - .5, lance=i % 3 != 2, kept=None if kept is None else kept['hair%d' % i].astype(float), ground=land_at, lead=GAITS[i][3], horse=GAITS[i][4], man=GAITS[i][5], dress=(i, float(os.environ.get('CLOTH', .0065 if i < 2 else .009))) if dressed else None))
    return L
def rider_flags():
    import opening_land as LA
    return {i: Flag(foot=(0, 0, 0), top=LA.FLAGS[f][0] - .38, long=LA.FLAGS[f][1], high=LA.FLAGS[f][2], end=.45, cut=.2, wind=OC.Wind((-9.4, .9, 0), .30, 50 + i), seed=50 + i, nu=33, nv=21, live=1.2) for i, (_, _, _, _, f) in enumerate(HORSES) if f is not None}


def rider_uv(): return next(iter(rider_flags().values())).uv


def draw_horses(frames):
    """Riders at a full gallop, the camera rides beside them."""
    import bpy, time, tempfile, opening_army as OA, opening_land as LA, opening_dress as OD
    tmp = tempfile.mkdtemp(); sun = (64., 10.); K = unpack('horses'); s, cam = scene(sun=sun, exposure=float(os.environ.get('EXPOSURE', -.62)), clouds=.7, cloudseed=8., power=27.); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces, c_.volume_biased, c_.volume_step_rate = 4, 2, 10, True, 1.6; s.render.motion_blur_shutter = .32; cam.data.lens = 58; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.; M = OD.stuffs(LA.stuffs()); R_ = riders(K); T = [LA.Troupe(r, M, 'rider') for r in R_]; v = R_[0].gait.v; fl = []
    for i, (_, _, _, _, f) in enumerate(HORSES):
        if f is not None: q = K['flag%d' % i].astype(float); fl.append((R_[i], Mover(flat_mesh('riderflag', q[0], OC.grid_faces(33, 21), LA.flag_plain('riderflag%d' % i, LA.FLAGS[f][3], '#b98a3a'), dict(at=np.c_[rider_uv(), 0 * rider_uv()[:, :1]]))), q))
    ground(-14, 48, -10, 14, .06); g = np.random.RandomState(6); spots = []
    while len(spots) < 4700:
        x, y = g.uniform(-12, 48), g.uniform(-7.5, 15)
        if speck(np.array([[x, y, 3.]]), .55)[0] > .42 + .3 * math.exp(-(y / 1.6) ** 2) and g.rand() < .8: spots.append((x, y, .8 if y < 0 or y > 10 else .55))
    gr = Grass(spots, WIND, tall=.30); stones(1430, -12, 46, -7, 11); P = []
    for r in R_:
        for leg, u in r.gait.land.items():
            for m in range(-8, 10):
                t = r.gait.t0 + (m + u) * r.gait.T
                if -3 < t < 5: a = r.gait.foot(leg, t + .03)[0]; P.append((t, a[0], a[1], .42, .8)); P.append((t + .15, a[0] - .1, a[1], .30, -1.4))
    du = Dust(P, WIND, ((-38, -2.5, -.2), (44, 14, 4.)), cell=.16, seed=8, grains=330, dens=.70, grow=1.5, tint='#cfbda2'); country(LA, sun, np.array((13., -9.5)), clear=12., palms=3, wide=9.); d = os.path.join(OUT, 'horses'); os.makedirs(d, exist_ok=True)
    def eye(t): x = v * t; return look(V3(3.9 + x - .322 * t, -8.6 + .10 * t, .92) + by_hand(t * 1.6, 13, .05), V3(.10 + x - .069 * t, 0, 1.50) + by_hand(t * 1.6, 14, .09))
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t0 = time.time(); t = f / FPS; [o.to(f) for o in T]; [m.to(q[f] + r.tip(f) - [0, 0, r.pole], q[f + 1] + r.tip(f + 1) - [0, 0, r.pole]) for r, m, q in fl]; gr.to(t); q = os.path.join(tmp, 'h%d.vdb' % f); du.to(t, q); a, b = eye(t), eye(t + 1 / FPS); rail(cam, (a, b)); cam.data.dof.focus_distance = 9.2; s.frame_set(1); s.cycles.seed = f; s.render.filepath = p + '.part.png'; shoot(p); os.remove(q); print('picture', f, round(time.time() - t0, 1), 's', flush=True)


# The title. Wall and camera are so calm that light can be taken apart exactly: light adds up. The wall is drawn twice in best quality, once in the light of the sky, once in full sun (titlewall 0-1);
# dust and flying grains are drawn for every picture (title 0-119); title_join lays the shadow of the cloud over the sun's part, worked out for every point of the relief from the place of sun and cloud.
SUN_T, PEN, CLOUD_D = (217., 32.), R(1.6), 30.
WALL_LENS = 48.5          # wider than the film's 52.5, so that the moving camera never looks past the edge of the drawn wall
def ease(t, a, b): q = min(1, max(0, (t - a) / (b - a))); return q * q * q * (q * (6 * q - 15) + 10)
def title_eye(t): q = ease(t, -2.6, 3.5); return look(V3(-.09 * (1 - q), -11.35 + .42 * q, 2.14 + .10 * q) + by_hand(t, 21, .012) * (1 - ease(t, 1.5, 3.5)), V3(-.03 * (1 - q), 0, 2.25))
def title_sun(): az, el = R(SUN_T[0]), R(SUN_T[1]); d = V3(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)); x = np.cross((0, 0, 1), d); x /= np.linalg.norm(x); return d, (x if x[0] > 0 else -x)
def title_edge0(t): return -4.9 + 11.8 * ease(t, -.9, 3.3)          # the edge as the dust pictures were drawn with
def title_edge(t): return -4.0 + 2.12 * min(t, 3.) + (2.54 * (1 - math.exp(-(t - 3.) / 1.2)) if t > 3 else 0)          # where the shadow's edge crosses the wall, metres from its middle: over the name in three seconds, at the last letter with the last stroke of the music (43.0 s)
def title_cloud(v): return sum(a * np.sin(f * v + p) for a, f, p in ((.35, .7, 1), (.20, 1.9, 2), (.10, 4.3, 5), (.05, 9.7, 3)))
def title_scene():
    import bpy
    s, cam = scene(sun=SUN_T, exposure=float(os.environ.get('EXPOSURE', -.05)), power=9.); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces = 4, 2; sun = bpy.data.objects['sun']; sun.data.angle = PEN; sun.data.color = (1, .79, .52); cam.data.lens = 52.5; return s, cam, sun


def draw_titlewall(frames):
    """0: the light of the sky, 1: the sun without any cloud. Linear light, seen from where the camera comes to rest, with the distance of every point."""
    import bpy, time, opening_wall as WA
    s, cam, sun = title_scene(); h, c = WA.heights(); ny, nx = h.shape; u = WA.W / 100 / nx; yy, xx = np.mgrid[0:ny, 0:nx]; V = np.stack([(xx + .5) * u - WA.W / 200, -h * 1.15, (ny - yy - .5) * u], -1).reshape(-1, 3); i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
    m = Mat('stone'); r = m.attr('rest'); g_ = m.noise(r, 90., 4, .6); flat_mesh('wall', V, F, m.set(Base_Color=m.attr('col'), Roughness=.86, Specular_IOR_Level=.22, Normal=m.bump(g_, .35, .004)), {'rest': V}, {'col': c.reshape(-1, 3)}); del V, F, xx, yy, h, c
    k = title_eye(9.); rail(cam, (k, k)); cam.data.lens = WALL_LENS; s.render.use_motion_blur = False; vl = s.view_layers[0]; vl.use_pass_z = True; im = s.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; d = os.path.join(OUT, 'titlewall'); os.makedirs(d, exist_ok=True); bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); sky = bg.inputs[1].default_value; e = sun.data.energy
    for f in frames:
        p = os.path.join(d, '%d.exr' % f)
        if os.path.exists(p): continue
        t0 = time.time(); bg.inputs[1].default_value = 0 if f else sky; sun.data.energy = e if f else 0; s.frame_set(1); s.cycles.seed = f; s.render.filepath = p; bpy.ops.render.render(write_still=True); print('picture', f, round(time.time() - t0, 1), 's', flush=True)


def draw_title(frames):
    """Dust and single grains before the wall, by themselves, for every picture: colour and how much they hide."""
    import bpy, time, tempfile
    tmp = tempfile.mkdtemp(); s, cam, sun = title_scene(); c_ = s.cycles; c_.volume_biased, c_.volume_step_rate = True, 1.6; s.render.film_transparent = True; im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.color_mode = 'RGBA'; D_, side = title_sun(); up = np.cross(D_, side); up *= np.sign(up[2])
    g = np.random.RandomState(4); v = np.linspace(-9, 9, 240); e = title_cloud(v); curtain = flat_mesh('shade', np.r_[np.stack([e, v, 0 * v], 1), np.stack([0 * v + 40, v, 0 * v], 1)], [(k, k + 240, k + 241, k + 1) for k in range(239)], Mat('shade').m); curtain.visible_camera = False
    def shade(t): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = side, up, D_, V3(title_edge0(t), 0, 2.25) + CLOUD_D * D_; return M
    wind = OC.Wind((1.9, .05, .42), .5, 9); P = [(g.uniform(-3.5, 1.6), g.uniform(-6.5, 1.5), g.uniform(-2.2, -.5), g.uniform(.5, 1.2), 1.4) for _ in range(46)]; du = Dust(P, wind, ((-5.5, -3.4, -.3), (5.5, .1, 4.6)), cell=.07, seed=12, grains=420, dens=.28, grow=1.7, tint='#dcb083')
    n = 420; Q = np.stack([g.uniform(-5.5, 4.5, n), -g.uniform(.25, 6.5, n), g.uniform(-.4, 4.4, n)], 1); sp = g.uniform(.10, .55, n); ph = g.uniform(0, 6.28, (n, 3)); rad = .0022 * g.gamma(4., .25, n)[:, None, None]; O = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); OF = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    def motes(t): x = Q + sp[:, None] * t * [1, .04, .16] * (.35 + .65 * math.exp(-max(t, 0) / 3.)) + .10 * np.sin(ph + t * V3(.9, .7, 1.1)); return (x[:, None] + O * rad).reshape(-1, 3)
    mm = Mat('mote'); mv = Mover(flat_mesh('motes', motes(0), np.concatenate([np.array(OF) + 6 * k for k in range(n)]), mm.set(Base_Color=(.9, .74, .52, 1), Roughness=.6))); d = os.path.join(OUT, 'titledust'); os.makedirs(d, exist_ok=True); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6; cam.data.dof.focus_distance = 10.9
    for f in frames:
        p = os.path.join(d, '%04d.exr' % f)
        if os.path.exists(p): continue
        t0 = time.time(); t = f / FPS; rail(curtain, (shade(t), shade(t + 1 / FPS))); mv.to(motes(t), motes(t + 1 / FPS)); q = os.path.join(tmp, 't%d.vdb' % f); du.to(t, q); rail(cam, (title_eye(t), title_eye(t + 1 / FPS))); s.frame_set(1); c_.seed = f; s.render.filepath = p + '.part.exr'; bpy.ops.render.render(write_still=True); os.replace(p + '.part.exr', p); os.remove(q); print('picture', f, round(time.time() - t0, 1), 's', flush=True)


def title_join(src, frames):
    """src: folder with titlewall/0.exr, 1.exr and titledust/*.exr. Every point of the wall is found in space, seen from the moving camera, and gets as much of the sun as looks past the cloud's edge there."""
    import bpy, OpenEXR
    from scipy.ndimage import map_coordinates as mc, zoom
    def read(p):
        with OpenEXR.File(p, separate_channels=True) as f: return {k: np.asarray(v.pixels, np.float32) for q in f.parts for k, v in q.channels.items()}
    s, cam, sun = title_scene(); L = [read(os.path.join(src, 'titlewall', '%d.exr' % k)) for k in (0, 1)]; get = lambda d, *n: next(np.stack([d[k] for k in q], -1) for q in ([next((c for c in d if c.endswith(e)), None) for e in n],)); sky, day = (get(d, 'Combined.R', 'Combined.G', 'Combined.B') for d in L); Z = next(L[0][c] for c in L[0] if c.endswith(('Depth.Z', 'Depth.V', 'Depth.X'))); hh, ww = Z.shape
    fl, fw = 52.5 / 36, WALL_LENS / 36; M1 = title_eye(9.); D_, side = title_sun(); up = np.cross(D_, side); up *= np.sign(up[2]); y, x = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (x + .5 - W / 2) / W / fl, -(y + .5 - H / 2) / W / fl; d = os.path.join(OUT, 'title'); os.makedirs(d, exist_ok=True)
    # how far the wall stands out, on a grid of its own, seen from the place of rest
    ys, xs = np.mgrid[0:hh, 0:ww].astype(np.float32); a, b = (xs + .5 - ww / 2) / ww / fw, -(ys + .5 - hh / 2) / ww / fw; pts = np.stack([a * Z, b * Z, -Z], -1) @ M1[:3, :3].T.astype(np.float32) + M1[:3, 3].astype(np.float32); depth = pts[..., 1]
    for f in frames:
        t = f / FPS; M = title_eye(t + .25 / FPS); ray = np.stack([X, Y, -np.ones_like(X)], -1) @ M[:3, :3].T.astype(np.float32); o = M[:3, 3]; yw = np.full(X.shape, -.05, np.float32)
        for _ in range(4):      # where the ray of this picture meets the relief
            k = ((yw - o[1]) / ray[..., 1])[..., None]; p = o.astype(np.float32) + ray * k; q = (p - M1[:3, 3].astype(np.float32)) @ M1[:3, :3].astype(np.float32); u, v = q[..., 0] / -q[..., 2] * fw * ww + ww / 2 - .5, -q[..., 1] / -q[..., 2] * fw * ww + hh / 2 - .5; yw = mc(depth, (v, u), order=1, mode='nearest')
        def sunlit(edge):      # the shutter is open for half a picture; the part of the sun's disc beside a straight edge
            n = 0
            for e in (.1, .25, .4): r = p - np.array((edge(t + e / FPS), 0, 2.25), np.float32); w = title_cloud(r_lit(e, edge)) - r @ side.astype(np.float32); w = np.clip(w / (CLOUD_D * math.tan(PEN / 2)), -1, 1); n = n + (.5 + (w * np.sqrt(1 - w * w) + np.arcsin(w)) / math.pi) / 3
            return n
        def r_lit(e, edge): return (p - np.array((edge(t + e / FPS), 0, 2.25), np.float32)) @ up.astype(np.float32)
        A, B = (np.stack([mc(l[..., i], (v, u), order=3, mode='nearest') for i in range(3)], -1) for l in (sky, day))
        see = sunlit(title_edge); sm = lambda a, lo, hi: (lambda q: q * q * (3 - 2 * q))(np.clip((a - lo) / (hi - lo), 0, 1))
        low = sm(p[..., 2], 2.3, .9) * ease(t, 2.6, 5.4); B = B * (1 + low[..., None] * np.array((.42, .27, .10), np.float32))      # once the name stands in the sun the light on the frieze grows slowly and warmer
        C = np.maximum(A, 0) + np.maximum(B, 0) * see[..., None]; du = read(os.path.join(src, 'titledust', '%04d.exr' % f)); G = np.stack([du[k] for k in 'RGBA'], -1); z = H / G.shape[0]; G = zoom(G, (z, z, 1), order=1) if z != 1 else G; G = G * (1 - .8 * sm(p[..., 0], 1.6, -1.8))[..., None]; G[..., :3] *= ((.3 + .7 * see) / (.3 + .7 * sunlit(title_edge0)))[..., None]; C = C * (1 - G[..., 3:]) + G[..., :3] * np.array((1.08, 1., .84), np.float32)
        im = bpy.data.images.new('c', W, H, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.concatenate([C[::-1], np.ones((H, W, 1), np.float32)], -1).astype(np.float32).ravel()); im.update(); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '8'; im.save_render(os.path.join(d, '%04d.png' % f), scene=s); bpy.data.images.remove(im); print('joined', f, flush=True)


def draw(what, frames):
    import bpy, time, tempfile
    if what == 'flag': return draw_flag(frames)
    if what == 'horses': return draw_horses(frames)
    if what == 'title': return draw_title(frames)
    if what == 'titlewall': return draw_titlewall(frames)
    if what == 'titlejoin': return title_join(os.environ['SRC'], frames)
    import opening_army as OA, opening_land as LA
    tmp = tempfile.mkdtemp(); rec = unpack_bull(what); rug, art = os.path.join(CAST, 'rug.png'), os.path.join(CAST, 'brow.png'); sun = (64., 10.); rich = not os.environ.get('LEAN')
    if not os.path.exists(rug): rug_art(rug)
    if not os.path.exists(art): brow_art(art)
    s, cam = scene(sun=sun, exposure=float(os.environ.get('EXPOSURE', -.62)), clouds=.7, cloudseed=8., power=27.); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces = 4, 2, 10
    if hasattr(c_, 'volume_biased'): c_.volume_biased = True; c_.volume_step_rate = 1.6; cam.data.lens = 52; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 13.; cam.data.dof.aperture_fstop = 4.; b = bull_for(what); b.rec = rec; b.dress.c = None; v = b.walk.v
    b.dress.state = lambda: rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); T = Tusker(b, rug, art); M = LA.stuffs(); import opening_dress as OD; crew = LA.Troupe(OA.Howdah([r['B'] for r in rec], b.J, dress=.0075), OD.stuffs(dict(M)), 'crew')
    ground(-10, 14, -14, 14, .05); g = np.random.RandomState(6); spots = []
    while len(spots) < 1900:
        x, y = g.uniform(-9, 14), g.uniform(-9.5, 16)
        if speck(np.array([[x, y, 3.]]), .55)[0] > .45 + .5 * math.exp(-(y / 1.6) ** 2) and g.rand() < .8: spots.append((x, y, .8))
    for y in np.arange(9.5, 17, .62): spots += [(x + g.normal() * .05, y + g.normal() * .05, .42) for x in np.arange(-16, 20, .30) if g.rand() < .85]      # stubble in rows
    gr = Grass(spots, WIND, tall=.30); stones(700, -8, 13, -8, 9); du = Dust(footfalls(b.walk, -3., 5., 1.), WIND, ((-5, -2.4, -.2), (9, 3.6, 2.2)), dens=.42, tint='#cfbda2'); each = [(T, 'rec'), (crew, 'k')]; clouds = [(du, 'near')]
    if rich:
        A = unpack('army'); pl = []; g = np.random.RandomState(12)
        for y0, x0, x1, gap, files in ((21., -30, 26, 1.45, 4), (36., -46, 34, 1.6, 4), (52., -60, 50, 1.9, 3)):
            for f in range(files):
                x = x0 + g.uniform(0, 1.4)
                while x < x1: q = g.randint(9) if g.rand() > .10 else 9 + g.randint(4); pl.append((q, x, y0 + f * 1.35 + g.normal() * .18)); x += gap * g.uniform(.75, 1.35)
        far = [LA.FarBull(b.walk, .37, -9.5, 29.5, M, 1), LA.FarBull(b.walk, .71, 12., 45., M, 2)]; pl = [p for p in pl if not any(abs(p[2] - f.y) < 1.8 and abs(p[1] - f.x) < 4.5 for f in far)]; two = np.random.RandomState(77); pl = [(q + 4 * two.randint(2) if q > 8 else q, x, y) for q, x, y in pl]; col = LA.Column(pl, [A['flag%d' % i].astype(float) for i in range(8)], M); each += [(col, 'k')] + [(f, 'k') for f in far]
        P = [(t, g.uniform(-34, 34) + t, g.choice([22.5, 23.5, 29.5, 37.5, 39., 45.]) + g.normal(), g.uniform(.6, 1.6), .5) for t in np.arange(-6, 5, .022)]; clouds.append((Dust(P, WIND, ((-34, 17, -.3), (38, 54, 8.)), cell=.34, seed=9, grains=36, dens=.6, grow=3.4, tint='#cdbb9f'), 'army'))
        country(LA, sun, np.array((4.6, -12.6)))
    d = os.path.join(OUT, what); os.makedirs(d, exist_ok=True)
    def eye(t): x = v * t; return look(V3(4.6 + .84 * x, -12.6 + .10 * t, .78) + by_hand(t, 3, .030), V3(.50 + .97 * x, 0, 2.28) + by_hand(t, 4, .060))
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t0 = time.time(); a, c = rec[f], rec[f + 1]; [o.to(a, c) if k == 'rec' else o.to(f) for o, k in each]; gr.to(a['t']); files = [os.path.join(tmp, '%s%d.vdb' % (k, f)) for _, k in clouds]; [o.to(a['t'], q) for (o, _), q in zip(clouds, files)]; rail(cam, (eye(a['t']), eye(c['t']))); s.frame_set(1); s.cycles.seed = f; s.render.filepath = p + '.part.png'; shoot(p); [os.remove(q) for q in files]; print('picture', f, round(time.time() - t0, 1), 's', flush=True)


if __name__ == '__main__':
    os.makedirs(CAST, exist_ok=True); what = sys.argv[3]
    if sys.argv[1] == 'move': move_(what)
    else:      # pictures: 12, 0-5 or 26,27,90-96
        L = []
        for q in sys.argv[4].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1, int(os.environ.get('STEP', 1)))
        draw(what, L)
