"""Scene, materials, geometry helpers and the step from a large render to sprite pixels. Shared by every model file."""
import bpy, sys, os, math, random, json
import numpy as np
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageFilter

OUT, WHAT = os.path.abspath(sys.argv[1]), sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, '_px%d.png' % os.getpid())
R = math.radians
DENS = float(os.environ.get('DENS', 2))    # sprite pixels per map pixel: higher is finer, lower is chunkier
PPU = 45.2548 * DENS     # sprite pixels per tile side: the game's tile is 64x32 map pixels
SS = 3             # render this many times larger, then reduce
TEAM = '#ff00ff'
INK = .62          # strength of the dark line where one part passes in front of another
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPR = os.path.join(ROOT, 'assets', 'sprites')
rnd = random.Random(4)


# ------------------------------------------------------------------ scene
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def scene(w, h, ax, ay, ppu=PPU):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = 8
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 2
    s.cycles.diffuse_bounces = 1
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = w * SS, h * SS
    s.render.image_settings.color_mode = 'RGBA'
    s.render.use_persistent_data = True
    s.view_settings.view_transform = 'Standard'
    wd = bpy.data.worlds.new('w'); s.world = wd
    wd.use_nodes = True
    bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (.92, .92, 1, 1); bg.inputs[1].default_value = .42
    for d, e, col, sh in (((-.35, -.75, 1.25), 5.2, (1, .92, .76), True), ((1, .1, .5), .55, (.6, .75, 1), False), ((-.9, .9, .75), 2.6, (.85, .92, 1), True)):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.color, l.angle, l.use_shadow = e, col, R(3), sh
        o = bpy.data.objects.new('sun', l); s.collection.objects.link(o)
        o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler()
        if e == 2.6: o.name = 'rim'      # light from behind, only for the figure: it draws a bright edge along the top
    right, up, view = Vector((.7071, .7071, 0)), Vector((-.35355, .35355, .86603)), Vector((-.61237, .61237, -.5))
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(w, h) / ppu; cam.clip_end = 200
    co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co
    co.location = up * ((ay - h / 2) / ppu) - right * ((ax - w / 2) / ppu) - view * 60
    co.rotation_euler = (R(60), 0, R(45))
    bpy.ops.mesh.primitive_plane_add(size=40)
    g = bpy.context.active_object; g.is_shadow_catcher = True
    return g


MATS = {}


def mat(col, rough=.8, metal=0., noise=0., scale=20., bump=0., grain=(1, 1, 1), vcol=False):
    key = (col, rough, metal, noise, scale, bump, grain, vcol)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    base = (*lin(col), 1)
    b.inputs['Base Color'].default_value = base
    src = None
    if vcol:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'col'; src = a.outputs['Color']
    if noise or bump:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = grain
        t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 4
        L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], t.inputs['Vector'])
        if noise:
            r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value = .3, .7
            r.inputs[3].default_value, r.inputs[4].default_value = 1 - noise, 1 + noise * .6
            L.new(t.outputs[0], r.inputs[0])
            v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = base[:3]
            if src: L.new(src, v.inputs[0])
            L.new(r.outputs[0], v.inputs['Scale']); src = v.outputs[0]
        if bump:
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
            L.new(t.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    if src: L.new(src, b.inputs['Base Color'])
    MATS[key] = m
    return m


# ------------------------------------------------------------------ geometry
def link(o, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
    if o.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_euler = [R(a) for a in rot]
    return o


def joint(parent=None, loc=(0, 0, 0)):
    return link(bpy.data.objects.new('j', None), parent, loc)


def mesh(v, f, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), cols=None, smooth=True):
    me = bpy.data.meshes.new('x'); me.from_pydata([tuple(p) for p in v], [], f)
    me.materials.append(m)
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if cols is not None:
        ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
        ca.data.foreach_set('color', np.array([(*c, 1) for c in cols], np.float32).ravel())
    me.update()
    return link(bpy.data.objects.new('x', me), parent, loc, rot)


def loft(rings, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=20, sub=5, sq=2.0, fold=0, nfold=9):
    """Smooth body part through elliptical rings (z, rx, ry, cx, cy). sq>2 squares the section; fold adds cloth pleats."""
    A = np.array([list(r) + [0] * (5 - len(r)) for r in rings], float)
    n = len(A); rows = []
    for i in range(n - 1):
        p0, p1, p2, p3 = A[max(i - 1, 0)], A[i], A[i + 1], A[min(i + 2, n - 1)]
        for k in range(sub):
            t = k / sub
            rows.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    rows.append(A[-1])
    v, f = [], []
    for ri, (z, rx, ry, cx, cy) in enumerate(rows):
        for s in range(seg):
            a = 2 * math.pi * s / seg; c, d = math.cos(a), math.sin(a)
            e = 2 / sq
            w = 1 + fold * math.sin(a * nfold + ri * .12) * (ri / len(rows))
            v.append((cx + rx * w * math.copysign(abs(c) ** e, c), cy + ry * w * math.copysign(abs(d) ** e, d), z))
    for r in range(len(rows) - 1):
        for s in range(seg):
            a, b = r * seg + s, r * seg + (s + 1) % seg
            f.append((a, b, b + seg, a + seg))
    v += [(rows[0][3], rows[0][4], rows[0][0]), (rows[-1][3], rows[-1][4], rows[-1][0])]
    e0, e1 = len(v) - 2, len(v) - 1; q = (len(rows) - 1) * seg
    for s in range(seg):
        f.append((e0, (s + 1) % seg, s)); f.append((e1, q + s, q + (s + 1) % seg))
    return mesh(v, f, m, parent, loc, rot)


def ball(r, m, parent=None, loc=(0, 0, 0), sc=(1, 1, 1), rot=(0, 0, 0), seg=16):
    v, f = [], []
    n = seg // 2
    for i in range(n + 1):
        for s in range(seg):
            t, a = math.pi * i / n, 2 * math.pi * s / seg
            v.append((r * sc[0] * math.sin(t) * math.cos(a), r * sc[1] * math.sin(t) * math.sin(a), r * sc[2] * math.cos(t)))
    for i in range(n):
        for s in range(seg):
            f.append((i * seg + s, (i + 1) * seg + s, (i + 1) * seg + (s + 1) % seg, i * seg + (s + 1) % seg))
    return mesh(v, f, m, parent, loc, rot)


def rod(a, b, r, m, parent=None, r2=None, seg=10):
    a, b = Vector(a), Vector(b); d = b - a
    q = d.to_track_quat('Z', 'Y').to_matrix()
    r2 = r if r2 is None else r2
    v = [a + q @ Vector((r * math.cos(2 * math.pi * s / seg), r * math.sin(2 * math.pi * s / seg), 0)) for s in range(seg)]
    v += [b + q @ Vector((r2 * math.cos(2 * math.pi * s / seg), r2 * math.sin(2 * math.pi * s / seg), 0)) for s in range(seg)]
    f = [(s, (s + 1) % seg, seg + (s + 1) % seg, seg + s) for s in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
    return mesh(v, f, m, parent, smooth=False)


def tube(pts, r, m, parent=None, seg=8, closed=False):
    n = len(pts); P = [Vector(p) for p in pts]; v, f = [], []
    for i, p in enumerate(P):
        d = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        q = d.to_track_quat('Z', 'Y').to_matrix(); rr = r[i] if isinstance(r, (list, tuple)) else r
        v += [p + q @ Vector((rr * math.cos(2 * math.pi * s / seg), rr * math.sin(2 * math.pi * s / seg), 0)) for s in range(seg)]
    for i in range(n if closed else n - 1):
        for s in range(seg):
            j = (i + 1) % n
            f.append((i * seg + s, i * seg + (s + 1) % seg, j * seg + (s + 1) % seg, j * seg + s))
    return mesh(v, f, m, parent)


def ringpts(rx, ry, z=0., tilt=0., n=28, cx=0., cy=0.):
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a), z + tilt * math.cos(a)) for a in (2 * math.pi * i / n for i in range(n))]


def box(sx, sy, sz, loc, m, parent=None, rot=(0, 0, 0), jitter=0.):
    v = [(x * sx / 2 + rnd.uniform(-jitter, jitter), y * sy / 2 + rnd.uniform(-jitter, jitter), z * sz / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mesh(v, f, m, parent, loc, rot, smooth=False)


def spline(A, sub):
    A = np.array(A, float); n = len(A); out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = A[max(i - 1, 0)], A[i], A[i + 1], A[min(i + 2, n - 1)]
        for k in range(sub):
            t = k / sub; out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return np.array(out + [A[-1]])


def sweep(rings, m, parent=None, sub=5, seg=22, arc=None, grow=0.):
    """Body part along a path in the XZ plane: rings of (x, z, half width, half depth). arc=(from, to) degrees leaves a cloth-like shell; 90 is the top."""
    q = spline(rings, sub); v, f = [], []; full = arc is None; n = seg if full else seg + 1
    for i, (x, z, w, h) in enumerate(q):
        a, b = q[max(i - 1, 0)], q[min(i + 1, len(q) - 1)]; t = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized(); up = t.cross(Vector((0, 1, 0)))
        for s in range(n):
            g = 2 * math.pi * s / seg if full else R(arc[0] + (arc[1] - arc[0]) * s / seg)
            v.append(Vector((x, 0, z)) + Vector((0, 1, 0)) * (w + grow) * math.cos(g) + up * (h + grow) * math.sin(g))
    for i in range(len(q) - 1):
        for s in range(seg):
            k = (s + 1) % n; f.append((i * n + s, i * n + k, i * n + n + k, i * n + n + s))
    if full: f += [tuple(range(n))[::-1], tuple(range(len(v) - n, len(v)))]
    return mesh(v, f, m, parent), [v[i * n:(i + 1) * n] for i in range(len(q))]


mixed = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))


# ------------------------------------------------------------------ from render to sprite pixels
def fit(*v):
    """Map pixels to sprite pixels, kept even so the half-size shadow pass fits."""
    return [int(math.ceil(x * DENS / 2)) * 2 for x in v]


def save_png(im, path):
    """Few colours, so an indexed file: a third of the size."""
    a = np.array(im.convert('RGBA')); a[a[..., 3] == 0] = 0; c, i = np.unique(a.reshape(-1, 4), axis=0, return_inverse=True)
    if len(c) > 256: return im.save(path, optimize=True)
    p = Image.fromarray(i.reshape(a.shape[:2]).astype(np.uint8), 'P'); p.putpalette(c[:, :3].astype(np.uint8).tobytes()); p.save(path, optimize=True, transparency=c[:, 3].astype(np.uint8).tobytes())


def shot(w, h):
    bpy.context.scene.render.filepath = TMP
    bpy.ops.render.render(write_still=True)
    return np.array(Image.open(TMP).convert('RGBA')).astype(np.float32)


def relief(w, h):
    """How the model is shaped, seen from the camera: hollows (ambient occlusion), depth, and how far each surface turns away."""
    s = bpy.context.scene; m = bpy.data.materials.get('relief')
    if not m:
        m = bpy.data.materials.new('relief'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
        o, e, c = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeEmission'), N.new('ShaderNodeCombineColor')
        ao, cam, geo, dot = N.new('ShaderNodeAmbientOcclusion'), N.new('ShaderNodeCameraData'), N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeVectorMath')
        ao.samples = 6; ao.inputs['Distance'].default_value = .22; dot.operation = 'DOT_PRODUCT'
        L.new(geo.outputs['Normal'], dot.inputs[0]); L.new(geo.outputs['Incoming'], dot.inputs[1])
        L.new(ao.outputs['AO'], c.inputs[0]); L.new(cam.outputs['View Z Depth'], c.inputs[1]); L.new(dot.outputs['Value'], c.inputs[2])
        L.new(c.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
    vl, c, f = s.view_layers[0], s.cycles, s.render.image_settings; n = c.samples; p = TMP[:-3] + 'exr'
    vl.material_override = m; c.samples = 5; f.file_format = 'OPEN_EXR'; f.color_depth = '32'; s.render.filepath = p
    bpy.ops.render.render(write_still=True)
    vl.material_override = None; c.samples = n; f.file_format = 'PNG'; f.color_depth = '8'
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    a = a.reshape(h * SS, w * SS, 4)[::-1]; k = np.maximum(a[..., 3:], 1e-3)
    return np.where(a[..., 3:] > .3, a[..., :3] / k, np.array([1, 999, 1])), a[..., 3]


def deepen(a, w, h):
    """Carve depth and colour into the flat render: dark hollows, an ink line behind every nearer part, rounded edges, rich colour."""
    rgb = a[..., :3]; (g, cov) = relief(w, h); ao, z, face = g[..., 0], g[..., 1], np.abs(g[..., 2]); t = team_of(rgb)
    line = np.zeros(z.shape, np.float32)
    for k in range(1, SS + 1):
        for dy, dx in ((0, k), (0, -k), (k, 0), (-k, 0)):
            n = np.roll(z, (dy, dx), (0, 1)); line = np.maximum(line, np.clip((z - n - .035) / .05, 0, 1) * (n < 900) * (z < 900))
    crease = np.zeros(z.shape, np.float32)
    for dy, dx in ((0, 1), (1, 0)): crease = np.maximum(crease, np.clip((abs(np.roll(face, (dy, dx), (0, 1)) - face) - .12) / .3, 0, 1) * (cov > .5))
    hollow = np.clip(ao, 0, 1) ** 1.35
    light = (.30 + .70 * hollow) * (.74 + .26 * np.clip(face * 1.5, 0, 1)) * (1 - INK * line) * (1 - INK * .5 * crease)
    L = rgb @ np.array([.3, .59, .11]); v = L / 255; c = v + .55 * v * (1 - v) * (2 * v - .72)       # more contrast around the middle
    grade = rgb * (np.clip(c, 0, 1) / np.maximum(v, 1e-3))[..., None]; M = grade @ np.array([.3, .59, .11])
    grade = M[..., None] + (grade - M[..., None]) * 1.32
    dark = np.clip(1 - v * light * 2.4, 0, 1)[..., None]; grade = grade * (1 - dark * np.array([.03, .05, -.05]))                # shadows lean cool, light leans warm
    out = np.where(t[..., None], rgb, grade) * light[..., None] * 1.16
    return np.concatenate([np.clip(out, 0, 255), a[..., 3:]], -1)


def render_layers(ground, w, h):
    """The model alone, then the shadow alone, each already reduced to sprite pixels."""
    ground.hide_render = True
    a = deepen(shot(w, h), w, h)
    ground.hide_render = False; rim = bpy.data.objects['rim']; rim.hide_render = True
    c = bpy.context.scene.cycles; n = c.samples; c.samples = 4   # a hard-edged shadow needs very few
    r_ = bpy.context.scene.render; r_.resolution_percentage = 50
    b = shot(w, h); c.samples = n; r_.resolution_percentage = 100; rim.hide_render = False
    b = b.repeat(2, 0).repeat(2, 1)     # half size is plenty for a flat shadow, and four times quicker
    solid = a[..., 3:] / 255
    sh = np.where(a[..., 3] < 8, b[..., 3] / 255, 0)
    red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3))
    cov = red(solid); rgb = red(a[..., :3] * solid) / np.maximum(cov, 1e-4)
    sc = red(np.where(a[..., 3] < 8, 1., 0.)[..., None])[..., 0]
    shadow = red(sh[..., None])[..., 0] / np.maximum(sc, .01)
    return rgb, cov[..., 0], shadow


def crisp(rgb, cov):
    """Sharpen inside the figure so features survive at this size, then darken the lower-right rim one pixel."""
    s = cov >= .5
    w = s.astype(np.float32); blur = np.zeros_like(rgb); tot = np.zeros(cov.shape, np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            blur += np.roll(rgb * w[..., None], (dy, dx), (0, 1)); tot += np.roll(w, (dy, dx), (0, 1))
    out = rgb + .6 * (rgb - blur / np.maximum(tot, 1)[..., None])
    rim = s & (~np.roll(s, -1, 0) | ~np.roll(s, -1, 1) | ~np.roll(s, 1, 1))
    out[rim] *= .76
    return np.clip(out, 0, 255), s


def team_of(rgb):
    """Pixels the game will recolour."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; m = np.maximum(r, b)
    return (m > 20) & (g < m * .62) & (abs(r - b) < m * .45)


def unpink(rgb):
    """Pixels only partly covered by team cloth are not recoloured in the game, so take the magenta tinge out of them."""
    x = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]; k = (x > 6) & ~team_of(rgb); out = rgb.copy()
    m = rgb[k].max(-1); out[k] = rgb[k] - x[k][:, None] * np.array([1, 0, 1]); out[k] *= (m * .85 / np.maximum(out[k].max(-1), 1))[:, None]
    return out


def palette_of(samples, n):
    px = np.concatenate([x[s & ~team_of(x)] for x, s in samples]).astype(np.uint8)
    im = Image.fromarray(px.reshape(1, -1, 3)).quantize(n, method=Image.MEDIANCUT, kmeans=2)
    return np.array(im.getpalette()[:n * 3]).reshape(-1, 3).astype(np.float32)


def sprite(rgb, s, shadow, pal):
    d = ((rgb[:, :, None] - pal[None, None]) ** 2 * np.array([.9, 1.3, .8])).sum(-1)
    out = np.zeros((*s.shape, 4), np.uint8)
    out[(shadow > .09) & ~s] = (12, 16, 10, 60)         # the soft edge, and the thin shadows of legs and shafts
    out[(shadow > .22) & ~s] = (12, 16, 10, 112)
    out[(shadow > 1.3) & ~s] = (10, 12, 8, 165)         # where the figure touches the ground (see touch in pixel_art.py)
    col = pal[d.argmin(-1)]; t = team_of(rgb); m = np.maximum(rgb[..., 0], rgb[..., 2])
    lv = np.round(np.clip(m / 255, .2, 1) * 12) / 12 * 255        # team cloth: a few flat steps of magenta
    gr = np.where(rgb[..., 1] > m * .3, .28, 0) * lv
    col[t] = np.stack([lv, gr, lv], -1)[t]
    out[s, :3] = col[s]; out[s, 3] = 255
    return Image.fromarray(out)


def plant_file(m, group, name):
    """The file name of a plant's picture. A plant called like a person (ashoka) gets tree_ before it. Stops when anything else in the manifest already uses the file."""
    f = ('tree_' if name.split('_')[0] == 'ashoka' else '') + name + '.png'
    for g, all_ in m.items():
        for k, e in (all_.items() if isinstance(all_, dict) else ()):
            if (g, k) == (group, name) or not isinstance(e, dict): continue
            if f in [e.get('file'), *(e.get('files') or [])]: raise SystemExit(f'{f} belongs to {g}/{k}: nothing installed')
    return f


def manifest(edit):
    import fcntl; k = os.open(SPR, os.O_RDONLY); fcntl.flock(k, fcntl.LOCK_EX)      # several units may be packed at the same time
    p = os.path.join(SPR, 'manifest.json'); m = json.load(open(p)); edit(m); t = '%s.%d' % (p, os.getpid())
    json.dump(m, open(t, 'w'), indent=1, sort_keys=True); os.replace(t, p); os.close(k)
