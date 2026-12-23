"""Pixel sprites pre-rendered from Blender models: all seven Age 1 units and the house.

    python tools/blender/pixel_art.py <outdir> <unit>:<dir>     render one direction (0-7) of a unit named in SETS
    python tools/blender/pixel_art.py <outdir> sheet:<unit>     pack all rendered directions into the game's sprite atlas
    (buildings and scenery: see kit.py)
    tools/blender/render_all.sh <outdir>                        everything, four jobs at a time
Set FR=0,9,24 to render only some frames while testing. Needs bpy, pillow, numpy.
Models are built at full detail, rendered several times larger than needed, then reduced to true sprite pixels
with a small shared palette and hard edges. Team parts stay magenta; the game recolours them.
"""
import bpy, sys, os, math, random, json
import numpy as np
from mathutils import Vector, Matrix, Euler
from PIL import Image, ImageFilter

OUT, WHAT = os.path.abspath(sys.argv[1]), sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, '_px%d.png' % os.getpid())
R = math.radians
PPU = 45.2548      # sprite pixels per tile side: the game's 64x32 tile
SS = 4             # render this many times larger, then reduce
TEAM = '#ff00ff'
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
    s.cycles.samples = 12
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
    bg.inputs[0].default_value = (.92, .92, 1, 1); bg.inputs[1].default_value = .55
    for d, e, col, sh in (((-.35, -.75, 1.25), 4.4, (1, .93, .8), True), ((1, .1, .5), .7, (.7, .8, 1), False)):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy, l.color, l.angle, l.use_shadow = e, col, R(3), sh
        o = bpy.data.objects.new('sun', l); s.collection.objects.link(o)
        o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler()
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


# ------------------------------------------------------------------ the soldier (faces +X, stands 1.0 tall before scaling)
SCALE = 1.10       # figure scale; a man stands about 53 pixels tall


def soldier(kind='swordsman', crew=False):
    """crew: a rider or driver in plain cream cotton, without shield or pouch."""
    before = set(bpy.data.objects)
    armoured = kind == 'swordsman'
    skin = mat('#c98550', .6, noise=.06, scale=9)
    face = mat('#e29a62', .6)     # lighter, and faintly glowing, so the turban's shade does not swallow it
    fb = next(n for n in face.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    fb.inputs['Emission Color'].default_value = (*lin('#d98a52'), 1); fb.inputs['Emission Strength'].default_value = .16
    cloth, clothd = (mat('#dc9a22', .95), mat('#b87a16', .95)) if kind == 'villager' and not crew else (mat('#ead9b0', .95), mat('#c9b283', .95))
    team = mat(TEAM, .8); gold = mat('#e0a838', .3, .75); steel = mat('#e6ebf0', .35, .3)
    leather = mat('#5b371d', .8); hair = mat('#1d1410', .7)
    J = {}
    root = J['root'] = joint(); body = J['body'] = joint(root)
    pel = J['pel'] = joint(body, (0, 0, .50))
    # hips and dhoti
    loft([(-.10, .085, .125), (-.03, .098, .138), (.04, .088, .118), (.09, .078, .105)], cloth, pel)
    sp = J['spine'] = joint(pel, (0, 0, .06))
    loft([(-.03, .078, .104), (.05, .080, .108), (.14, .094, .138, .004), (.21, .092, .150, .002), (.26, .070, .120, -.004), (.295, .040, .058, -.004)],
         mat('#5a4426', .7), sp)
    # scale armour: overlapping bronze plates laid in rows round the trunk
    if armoured or kind == 'spearman':
     plate = '#cf9440' if armoured else '#d8b274'
     v, f, c = [], [], []
     prof = lambda z: np.interp(z, [-.03, .05, .14, .21, .26], [.081, .083, .098, .096, .074]), \
                     lambda z: np.interp(z, [-.03, .05, .14, .21, .26], [.107, .111, .142, .154, .124])
     for row in range(9):
         z = .245 - row * .034; nn = 20
         for k in range(nn):
             a = 2 * math.pi * (k + .5 * (row % 2)) / nn
             rx, ry = prof[0](z) + .004, prof[1](z) + .004
             p = Vector((rx * math.cos(a), ry * math.sin(a), z)); nrm = Vector((math.cos(a) / rx, math.sin(a) / ry, 0)).normalized()
             t = Vector((-nrm.y, nrm.x, 0)); i0 = len(v)
             shade = rnd.uniform(.75, 1.2) if armoured else (1.08 if (row + k) % 2 else .80); col = [x * shade for x in lin(plate)]
             for u, w, o in ((-.5, 0, 0), (.5, 0, 0), (.55, -.6, .008), (.28, -1, .013), (-.28, -1, .013), (-.55, -.6, .008)):
                 v.append(p + t * u * .040 + Vector((0, 0, w * .048)) + nrm * o); c.append(col)
             f.append(tuple(range(i0, i0 + 6)))
     mesh(v, f, mat('#ffffff', .4, .45, vcol=True) if armoured else mat('#ffffff', .95, vcol=True), sp, cols=c, smooth=False)
    if armoured:
        # skirt of leather straps below the belt
        for k in range(18):
            a = 2 * math.pi * k / 18
            box(.012, .034, .10, (.100 * math.cos(a), .132 * math.sin(a), -.075), leather if k % 2 else mat('#7a4d2a', .8), pel, (0, -8 * math.cos(a), math.degrees(a)))
    else:   # cloth tunic, flaring out below the belt
        tun = mat({'spearman': '#cfa666', 'archer': '#2f6b34', 'villager': '#efe3c4'}[kind if not crew or kind == 'spearman' else 'villager'], .95, noise=.10, scale=14)
        if kind != 'spearman':
            loft([(-.03, .084, .110), (.05, .086, .114), (.14, .101, .145, .004), (.21, .099, .160, .002), (.255, .078, .135, -.004), (.285, .050, .070, -.004)], tun, sp)
        loft([(.05, .092, .122), (-.03, .110, .146), (-.12, .122, .158)], tun, pel, fold=.05, nfold=8, seg=40)
    if kind in ('spearman', 'villager') and not crew:   # belt pouch
        box(.050, .060, .070, (.075, -.105, -.045), leather, pel, (0, 0, -40)); box(.056, .066, .024, (.078, -.108, -.018), mat('#7a4d2a', .8), pel, (0, 0, -40))
    if kind == 'archer':   # quiver on the back, strap across the chest
        a, b = Vector((-.115, .045, .02)), Vector((-.135, -.085, .30))
        rod(a, b, .038, leather, sp, .046); rod(b - (b - a) * .10, b, .050, gold, sp)
        for k in range(6):
            o = Vector((.020 * math.cos(k * 1.05), .020 * math.sin(k * 1.05), 0)); q = b + (b - a) * .30 + o * 1.8
            rod(b + o, q, .006, leather, sp); rod(b + (q - b) * .35, q, .014, mat('#fff4dc', .9), sp, .010, seg=6)
        tube([(.090, .085, .02), (.108, .045, .09), (.110, -.01, .15), (.088, -.075, .22), (.02, -.105, .275), (-.075, -.10, .25)], .013, leather, sp)
    # team sash with a hanging end
    for dz, rr in ((.028, .016), (.048, .017), (.066, .015)):
        tube(ringpts(.090, .118, dz, .006), rr, team, pel, closed=True)
    ball(.026, team, pel, (.088, .055, .045))
    loft([(.05, .012, .022, .098, .06), (-.05, .012, .032, .112, .066), (-.16, .010, .040, .110, .07)], team, pel, sq=3)
    if armoured: tube(ringpts(.052, .070, .276, .008, cx=-.002), .010, gold, sp, closed=True)
    # head
    nk = J['neck'] = joint(sp, (0, 0, .285))
    loft([(-.03, .042, .046), (.05, .038, .040)], skin, nk)
    hd = J['head'] = joint(nk, (.008, 0, .10))
    loft([(-.078, .022, .020, .030), (-.062, .050, .040, .016), (-.02, .066, .056, .006), (.03, .070, .060, 0), (.07, .058, .052, -.004)], face, hd, sub=4)
    loft([(-.012, .008, .012, .078), (-.002, .012, .011, .072), (.022, .005, .006, .066)], face, hd, sub=3, seg=10)       # nose
    if armoured:   # short beard along the jaw, leaving the cheeks clear
        loft([(-.105, .018, .018, .046), (-.080, .044, .040, .030), (-.052, .040, .056, .016), (-.030, .016, .060, -.006)], hair, hd, sub=4)
    for y in (1, -1):
        tube([(.075, 0, -.026), (.072, y * .022, -.028), (.058, y * .044, -.020), (.048, y * .056, -.006)], [.011, .012, .009, .003], hair, hd)
        ball(.012, mat('#fff6e6', .4), hd, (.062, y * .026, .006), (.6, 1, .9), seg=8)
        ball(.007, hair, hd, (.069, y * .024, .006), seg=8)
        box(.010, .030, .009, (.068, y * .027, .023), hair, hd, (y * -14, 0, y * 12))
        ball(.015, face, hd, (-.004, y * .062, -.004), (.8, .5, 1.2), seg=8)
        ball(.007, gold, hd, (0, y * .068, -.024), seg=6)
    ball(.060, hair, hd, (-.026, 0, -.010), (.95, 1.0, .95))
    # turban: a wrapped coil, every turn at its own tilt
    ball(.070, team, hd, (-.016, 0, .080), (1.05, 1.0, .85))
    for z, rx, ry, r, tl, sd in ((.048, .068, .064, .021, .012, .010), (.062, .072, .067, .022, -.014, -.012), (.085, .062, .058, .023, .012, .012), (.106, .040, .038, .021, -.008, -.006)):
        n = 28
        tube([(-.006 + rx * math.cos(a), ry * math.sin(a), z + .012 + (tl + .020) * math.cos(a) + sd * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))], r, team, hd, closed=True)
    ball(.014, gold, hd, (.080, 0, .096)); rod((.080, 0, .10), (.074, 0, .150), .005, gold, hd, .001)
    # arms
    for s, sd in ((1, 'L'), (-1, 'R')):
        sh = J['arm' + sd] = joint(sp, (-.002, s * .150, .225))
        ball(.052, skin, sh, (0, 0, -.004), (1, .95, 1.05))
        loft([(.02, .040, .036), (-.03, .050, .046), (-.09, .044, .040, .004), (-.155, .033, .032)], skin, sh)
        for k in range(3 if armoured else 0):   # shoulder guard plates
            loft([(.050 - k * .026, .030 + k * .012, .028 + k * .012, 0, s * .004), (.018 - k * .026, .054 + k * .001, .052 + k * .001, 0, s * .004)],
                 mat('#b98a3e', .4, .5), sh, sub=2)
        if armoured: tube(ringpts(.041, .038, -.105), .008, gold, sh, closed=True)
        el = J['el' + sd] = joint(sh, (0, 0, -.160))
        ball(.034, skin, el)
        loft([(.01, .032, .031), (-.04, .037, .034), (-.10, .029, .026), (-.145, .022, .020)], skin, el)
        if kind != 'villager': loft([(-.065, .037, .034), (-.10, .034, .031), (-.135, .029, .027)], leather, el, sub=3)
        ha = J['hand' + sd] = joint(el, (0, 0, -.165))
        ball(.030, skin, ha, (0, 0, -.004), (1.05, .85, 1.1))
        ball(.013, skin, ha, (.018, -s * .018, .006))
    # shield on the left forearm, facing outwards
    if kind in ('swordsman', 'spearman') and not crew:
        sh = joint(J['elL'], (.0, .046, -.095)); sh.scale = (1 if armoured else .84,) * 3
        v, f = [(0, .045, 0)], []
        ns, nr = 28, 5
        for r in range(1, nr + 1):
            for k in range(ns):
                a, q = 2 * math.pi * k / ns, r / nr
                v.append((.150 * q * math.cos(a), .045 * (1 - q * q), .150 * q * math.sin(a)))
        for k in range(ns):
            f.append((0, 1 + (k + 1) % ns, 1 + k))
            for r in range(nr - 1):
                a, b = 1 + r * ns + k, 1 + r * ns + (k + 1) % ns
                f.append((a, b, b + ns, a + ns))
        mesh(v, f, team, sh); mesh([(x, y - .012, z) for x, y, z in v], [q[::-1] for q in f], leather, sh)
        tube([(.150 * math.cos(a), 0, .150 * math.sin(a)) for a in (2 * math.pi * i / 32 for i in range(32))], .014, gold, sh, closed=True)
        ball(.032, gold, sh, (0, .042, 0), (1, .6, 1))
        for a in (45, 135, 225, 315):
            ball(.013, gold, sh, (.092 * math.cos(R(a)), .030, .092 * math.sin(R(a))), seg=8)
    # sword: straight broad blade, points forward from the fist
    def sword(par):
        g = joint(par, (0, 0, -.008))
        rod((-.055, 0, 0), (.045, 0, 0), .011, leather, g); ball(.018, gold, g, (-.062, 0, 0)); box(.018, .022, .100, (.046, 0, 0), gold, g)
        w, t = .027, .007; L_ = .40
        v = [(.05, 0, w), (.05, t, 0), (.05, 0, -w), (.05, -t, 0), (L_ - .07, 0, w * .95), (L_ - .07, t, 0), (L_ - .07, 0, -w * .95), (L_ - .07, -t, 0), (L_, 0, 0)]
        f = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)]
        mesh(v, f, steel, g, smooth=False)
        return g
    bamboo = mat('#d99a2e', .6)
    def pole(g, a, b, r):   # bamboo with darker joints
        rod((a, 0, 0), (b, 0, 0), r, bamboo, g)
        for k in range(1, 8):
            x = a + (b - a) * k / 8; rod((x - .006, 0, 0), (x + .006, 0, 0), r * 1.35, mat('#8f5c18', .7), g)
    def spear(par):
        g = joint(par, (0, 0, -.008)); pole(g, -.50, .56, .0125)
        rod((.54, 0, 0), (.60, 0, 0), .020, leather, g)
        v = [(.59, 0, .012), (.59, .010, 0), (.59, 0, -.012), (.59, -.010, 0), (.635, 0, .034), (.635, .012, 0), (.635, 0, -.034), (.635, -.012, 0), (.76, 0, 0)]
        mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False)
        return g
    def haft(par, n):
        g = joint(par, (0, 0, -.008)); rod((-.09, 0, 0), (.34, 0, 0), .013, mat('#8a5a30', .8), g); return g
    def axe(par):
        g = haft(par, 0); v = [(x, y, z) for y in (-.010, .010) for x, z in ((.275, .03), (.335, .03), (.335, -.03), (.365, -.105), (.245, -.105), (.275, -.03))]
        mesh(v, [tuple(range(6)), tuple(range(6, 12))[::-1]] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)], steel, g, smooth=False); return g
    def pick(par):
        g = haft(par, 0); tube([(.27, 0, -.15), (.31, 0, -.075), (.325, 0, 0), (.31, 0, .075), (.27, 0, .15)], [.006, .016, .021, .016, .006], steel, g); return g
    def hammer(par):
        g = haft(par, 0); box(.075, .07, .15, (.31, 0, 0), mat('#a8794a', .8), g); return g
    J['strings'] = []
    def bow(par, held=True):
        g = joint(par, (0, 0, -.008)); xs = [k / 10 for k in range(-10, 11)]
        tube([(x * .53, 0, .13 * abs(x) ** 1.8 - .004) for x in xs], [.017 - .008 * abs(x) for x in xs], bamboo, g)
        rod((-.05, 0, 0), (.05, 0, 0), .021, leather, g)
        for x in (-.8, -.5, .5, .8): ball(.017, mat('#8f5c18', .7), g, (x * .53, 0, .13 * abs(x) ** 1.8 - .004), (.5, 1, 1), seg=8)
        cord = mat('#f3ead2', .9)
        for q, z in enumerate((.126, .22, NOCK) if held else (.126,)):
            o = [rod((e * .53, 0, .126), (0, 0, z), .008, cord, g, seg=5) for e in (-1, 1)]
            if q:
                o += [rod((0, 0, z), (0, 0, z - .42), .007, leather, g, seg=6), rod((0, 0, z - .42), (0, 0, z - .47), .013, steel, g, .001, seg=6),
                      rod((0, 0, z - .01), (0, 0, z - .08), .013, mat('#fff4dc', .9), g, seg=5)]
            if held: J['strings'].append(o)
        return g
    make = {'swordsman': {'sword': sword}, 'spearman': {'spear': spear}, 'archer': {'bow': bow}, 'villager': {'axe': axe, 'pick': pick, 'hammer': hammer}}[kind]
    J['items'] = {n: fn(J['handL' if n == 'bow' else 'handR']) for n, fn in make.items()}
    J['loose'] = joint() if kind == 'villager' else bow(None, False) if kind == 'archer' else list(make.values())[0](None)
    # legs
    for s, sd in ((1, 'L'), (-1, 'R')):
        hp = J['hip' + sd] = joint(pel, (0, s * .066, -.03))
        loft([(.03, .070, .062), (-.05, .080, .070), (-.13, .076, .066, -.004), (-.195, .058, .052, -.004), (-.215, .046, .044, -.004)], cloth, hp, fold=.07, seg=36)
        loft([(.02, .012, .020, .068), (-.09, .012, .022, .080), (-.19, .010, .018, .056)], clothd, hp, sq=3, sub=3)
        kn = J['kn' + sd] = joint(hp, (0, 0, -.225))
        ball(.040, skin, kn, (.004, 0, .004))
        loft([(.03, .040, .038), (-.05, .044, .040, -.008), (-.12, .034, .031, -.006), (-.19, .025, .024, -.002), (-.215, .026, .025)], skin, kn)
        loft([(-.035, .046, .043, -.005), (-.09, .043, .040, -.006), (-.165, .032, .030, -.003)], mat('#b98a3e', .4, .5), kn, sub=3) if armoured else None   # greave
        an = J['an' + sd] = joint(kn, (0, 0, -.215))
        loft([(.012, .030, .026, 0), (-.012, .052, .030, .020), (-.030, .062, .032, .026)], skin, an, sub=3)
        loft([(-.028, .070, .036, .026), (-.040, .070, .036, .026)], leather, an, sub=1)
        for x in (.0, .035, .058):
            tube([(x, y * .034, -.030 + .036 * (1 - abs(y)) * (1.2 - x * 9)) for y in (-1, -.5, 0, .5, 1)], .007, leather, an, seg=6)
    bones(J)
    slim(J)
    root.scale = (SCALE,) * 3
    J['loose'].scale = (SCALE,) * 3
    J['head'].scale = (1.10,) * 3
    J['meshes'] = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    J['co'] = {}
    for o in J['meshes']:
        a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a)
        J['co'][o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
    def under(o, anc):
        while o:
            if o == anc: return True
            o = o.parent
    J['skipz'] = {o.name for o in J['meshes'] if under(o, J['loose']) or any(under(o, g) for g in J['items'].values())}
    rags = [cloth, clothd, team]
    J['rags'] = {o.name for o in J['meshes'] if o.data.materials[0] in rags and (under(o, pel) and not under(o, sp))}
    J['pool'] = pool(); J['kind'] = kind
    return J


NOCK = .30     # how far the bow string comes back at full draw


def slim(J):
    """Taller, leaner build: narrower trunk and limbs, longer arms and legs."""
    how = {'pel': (.86, .84, 1), 'spine': (.86, .84, 1), 'hand': (.92, .92, .95), 'an': (.92, .90, .95), 'arm': (.84, .84, 1.12), 'el': (.84, .84, 1.12),
           'hip': (.90, .90, 1.22), 'kn': (.96, .96, 1.21)}
    by = {J[k + sd]: v for k, v in how.items() for sd in ('', 'L', 'R') if k + sd in J}
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.parent in by:
            o.data.transform(Matrix.Diagonal((*by[o.parent], 1)) @ o.matrix_basis); o.matrix_basis = Matrix()
    J['pel'].location.z = .605
    for s, sd in ((1, 'L'), (-1, 'R')):
        J['arm' + sd].location.y = s * .127; J['el' + sd].location.z = -UARM; J['hand' + sd].location.z = -FARM
        J['hip' + sd].location.y = s * .057; J['kn' + sd].location.z = -.275; J['an' + sd].location.z = -.260


UARM, FARM = .180, .185


def bones(J):
    """The skeleton that a fallen body decays to, hung on the same joints as the flesh. Thick, so it reads at this size."""
    before = set(bpy.data.objects)
    bone = mat('#f1e6c8', .8); dark = mat('#2a1d12', 1)
    pel, sp, hd = J['pel'], J['spine'], J['head']
    for y in (1, -1):
        ball(.050, bone, pel, (-.01, y * .055, .0), (.55, 1, 1.0), (y * 25, 0, 0), seg=12)
    tube([(-.045, 0, -.05), (-.045, 0, .10), (-.05, 0, .22), (-.03, 0, .36)], .021, bone, sp)
    for k in range(5):   # ribs, open at the front
        z = .235 - k * .042; rx, ry = .072 + .006 * k - .003 * k * k, .098 + .010 * k - .0045 * k * k
        for y in (1, -1):
            tube([(-.045 + rx * (1 - math.cos(a)), y * ry * math.sin(a), z - .010 * a) for a in (R(q) for q in (0, 30, 60, 90, 120, 148))], .0115, bone, sp)
    loft([(.03, .052, .080), (.14, .062, .092), (.24, .045, .070)], dark, sp, sub=2)     # the hollow behind the ribs
    rod((.085, 0, .235), (.095, 0, .075), .014, bone, sp)
    for y in (1, -1): rod((.06, y * .02, .255), (-.005, y * .150, .245), .013, bone, sp)
    ball(.064, bone, hd, (-.004, 0, .026), (1.12, .95, 1.0)); box(.062, .062, .052, (.034, 0, -.040), bone, hd); box(.052, .056, .020, (.034, 0, -.080), bone, hd)
    box(.012, .050, .008, (.063, 0, -.066), dark, hd)
    for y in (1, -1): ball(.020, dark, hd, (.056, y * .027, .008), (.7, 1, 1), seg=10)
    ball(.009, dark, hd, (.068, 0, -.022), seg=8)
    def long(par, z, r):
        rod((0, 0, 0), (0, 0, z), r, bone, par); ball(r * 1.7, bone, par, (0, 0, 0), seg=10); ball(r * 1.6, bone, par, (0, 0, z), seg=10)
    for sd in 'LR':
        long(J['arm' + sd], -.155, .0145); long(J['el' + sd], -.150, .0125)
        for k in (-1, 0, 1): rod((0, 0, 0), (.012, k * .018, -.060), .007, bone, J['hand' + sd])
        long(J['hip' + sd], -.215, .0175); long(J['kn' + sd], -.205, .0150)
        for k in (-1, 0, 1): rod((0, k * .008, -.015), (.075, k * .020, -.028), .0085, bone, J['an' + sd])
    J['bones'] = {o.name for o in bpy.data.objects if o not in before}


def pool():
    n = 40; v = [(0, 0, 0)]
    for k in range(n):
        a = 2 * math.pi * k / n; r = 1 + .16 * math.sin(a * 3 + 1) + .10 * math.sin(a * 5 + 2) + .08 * math.sin(a * 8)
        v.append((r * math.cos(a), r * math.sin(a), 0))
    o = mesh(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat('#a50d0a', .35), smooth=False)
    for x, y, r in ((1.35, .3, .13), (-1.2, .75, .10), (.4, -1.35, .12), (1.15, -.8, .08), (-.9, -1.05, .07)):   # drops round the edge
        ball(r, mat('#a50d0a', .35), o, (x, y, 0), (1, 1, .01), seg=10)
    return o


# A pose: body lean/turn plus joint angles in degrees. Arms: (swing forward, away from body, turn across body).
BASE = dict(pitch=0, roll=0, yaw=0, x=0, sp=4, sy=0, sr=0, head=0, hy=0, aR=(14, 20, -30), eR=62, wR=-14, aL=(18, 14, -34), eL=74, wL=0, draw=0, ikR=0, ikL=0, ax=(0, 0, 0),
            hL=(4, 5), hR=(-4, 5), kL=4, kR=6, loose=0)


def P(**k):
    d = dict(BASE); d.update(k); return d


def walk(n):
    out = []
    for i in range(n):
        p = 2 * math.pi * i / n; s, c = math.sin(p), math.cos(p)
        leg = lambda q: (34 * math.sin(q) + 4, 58 * max(0, math.cos(q)) ** 1.4 + 6)   # hip angle, knee bend while swinging through
        l, r = leg(p), leg(p + math.pi)
        out.append(P(sp=9, sy=9 * s, sr=2 * c, hL=(l[0], 3), kL=l[1], hR=(r[0], 3), kR=r[1],
                     aR=(8 + 24 * s, 18, -26), eR=52 + 10 * s, aL=(18 - 9 * s, 14, -36), eL=74, head=-4))
    return out


ATTACK = [(0, P(sp=6, hL=(16, 5), hR=(-14, 6), kL=16, kR=12)),
          (.28, P(sp=-8, sy=-32, hL=(20, 5), hR=(-16, 6), kL=14, kR=22, aR=(150, 34, 0), eR=78, wR=-20, aL=(34, 18, -20), eL=66, head=4, hy=24)),
          (.42, P(sp=-10, sy=-36, hL=(24, 5), hR=(-16, 6), kL=12, kR=24, aR=(168, 30, 0), eR=70, wR=-24, aL=(38, 18, -18), eL=62, head=6, hy=28)),
          (.60, P(sp=20, sy=22, x=.07, hL=(36, 5), hR=(-28, 6), kL=36, kR=8, aR=(82, 8, 16), eR=14, wR=58, aL=(2, 30, -10), eL=60, head=-8, hy=-12)),
          (.74, P(sp=28, sy=34, x=.09, hL=(40, 5), hR=(-32, 6), kL=42, kR=8, aR=(44, 4, 34), eR=10, wR=62, aL=(-12, 34, 0), eL=58, head=-12, hy=-18)),
          (1, P(sp=10, sy=6, x=.03, hL=(20, 5), hR=(-16, 6), kL=18, kR=12, aR=(26, 12, 14), eR=44, wR=8))]

DIE = [(0, P(sp=6)),
       (.16, P(sp=-22, pitch=-6, sy=14, head=-22, aR=(50, 60, 0), eR=40, aL=(30, 58, 0), eL=40, hL=(16, 8), kL=20, hR=(-12, 8), kR=30)),
       (.36, P(sp=-14, pitch=-16, sy=18, roll=6, head=-26, aR=(70, 72, 0), eR=36, wR=30, aL=(44, 66, 0), eL=34, hL=(52, 12), kL=82, hR=(34, 14), kR=94)),
       (.58, P(sp=-4, pitch=-58, sy=10, roll=8, x=.22, head=-10, aR=(96, 74, 0), eR=28, aL=(70, 70, 0), eL=30, hL=(56, 16), kL=78, hR=(26, 18), kR=64, loose=1)),
       (.78, P(sp=4, pitch=-90, sy=0, roll=4, x=.42, head=-6, aR=(20, 84, 0), eR=16, aL=(14, 62, 0), eL=26, hL=(40, 18), kL=70, hR=(6, 20), kR=16, loose=1)),
       (1, P(sp=2, pitch=-90, sy=4, roll=0, x=.46, head=4, hy=34, aR=(-4, 100, 0), eR=3, aL=(-4, 54, 0), eL=20, hL=(26, 26), kL=58, hR=(0, 20), kR=8, loose=1))]


def at(keys, t):
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); mix = lambda p, q: p + (q - p) * u
            return {k: tuple(map(mix, a[k], b[k])) if isinstance(a[k], tuple) else mix(a[k], b[k]) for k in a}
    return keys[-1][1]


def aim(p, up, arm='R'):
    """Turn the wrist so that whatever the hand holds points `up` degrees above level."""
    p['w' + arm] = p['a' + arm][0] + p['e' + arm] - p['sp'] - up; return p


SPEAR_UP, BOW_UP = (.10, -.10, 1), (.10, .12, 1)     # which way a carried spear or bow points (ahead, left, up)


def spear_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.sin(2 * math.pi * i / NW); p.update(aR=(20 + 7 * s, 20, -20 - p['sy']), eR=66); p['ax'] = SPEAR_UP; out.append(p)
    return out


def bow_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.sin(2 * math.pi * i / NW); p.update(aL=(16 - 6 * s, 18, -24), eL=70); p['ax'] = BOW_UP; out.append(p)
    return out


def spear_pose(t, sp, sy, x, a, e, up, hL, hR, kL, kR, hy):
    return t, aim(P(sp=sp, sy=sy, x=x, aR=(a, 10, -sy), eR=e, hL=hL, hR=hR, kL=kL, kR=kR, hy=hy, aL=(24, 20, -20), eL=72), up)


SPEAR_ATTACK = [(0, aim(P(sp=6, aR=(20, 20, -24), eR=66, hL=(16, 5), hR=(-14, 6), kL=16, kR=12), 60)),
                spear_pose(.30, 2, -38, -.03, -34, 98, 2, (24, 5), (-18, 6), 14, 26, 30),
                spear_pose(.42, 0, -42, -.04, -42, 104, 0, (26, 5), (-18, 6), 14, 28, 34),
                spear_pose(.62, 20, 26, .10, 62, 10, -6, (40, 5), (-32, 6), 40, 8, -16),
                spear_pose(.76, 20, 26, .10, 58, 14, -6, (40, 5), (-32, 6), 40, 8, -16),
                (1, aim(P(sp=8, sy=0, aR=(22, 20, -20), eR=60, hL=(20, 5), hR=(-16, 6), kL=18, kR=12), 50))]

_B = dict(sy=-62, hy=56, hL=(18, 8), hR=(-16, 8), kL=12, kR=10)
ARCHER_ATTACK = [(0, aim(P(sp=3, aL=(30, 14, 0), eL=50, sy=-20, hy=18), 84, 'L')),
                 (.20, aim(P(**_B, sp=1, aL=(72, 0, 58), eL=16, aR=(60, 10, 40), eR=80, draw=.5, ikR=1), 86, 'L')),
                 (.52, aim(P(**_B, sp=-3, aL=(92, 0, 60), eL=2, aR=(80, 60, 0), eR=120, draw=1, ikR=1), 92, 'L')),
                 (.60, aim(P(**_B, sp=-3, aL=(92, 0, 60), eL=2, aR=(80, 60, 0), eR=120, draw=1, ikR=1), 92, 'L')),
                 (.64, aim(P(**_B, sp=-2, aL=(90, 0, 60), eL=2, aR=(60, 78, -20), eR=112), 90, 'L')),
                 (.80, aim(P(**_B, sp=0, aL=(80, 4, 56), eL=10, aR=(50, 60, -20), eR=90), 86, 'L')),
                 (1, aim(P(sp=3, aL=(34, 14, 0), eL=46, sy=-24, hy=20), 84, 'L'))]

_L = dict(hL=(28, 6), hR=(-16, 8), kL=26, kR=12, ikL=1)
CHOP = [(0, aim(P(sp=14, sy=6, aR=(50, 6, 10), eR=40, **_L), 10)),
        (.36, aim(P(sp=-8, sy=-26, aR=(140, 20, 10), eR=76, hy=20, **_L), 140)),
        (.50, aim(P(sp=-10, sy=-28, aR=(150, 18, 10), eR=72, hy=22, **_L), 146)),
        (.66, aim(P(sp=30, sy=16, x=.02, aR=(66, 0, 10), eR=14, head=-10, **_L), -24)),
        (.80, aim(P(sp=30, sy=16, x=.02, aR=(62, 0, 10), eR=16, head=-10, **_L), -22)),
        (1, aim(P(sp=16, sy=6, aR=(52, 6, 10), eR=38, **_L), 8))]
_F = dict(hL=(74, 12), kL=92, hR=(40, 12), kR=74)
FORAGE = [(0, P(sp=44, head=-8, aR=(66, 6, 10), eR=10, wR=0, aL=(44, 8, -10), eL=52, **_F)),
          (.5, P(sp=36, sy=8, head=-8, aR=(40, 8, 0), eR=70, wR=0, aL=(72, 6, -10), eL=8, **_F)),
          (1, P(sp=44, head=-8, aR=(66, 6, 10), eR=10, wR=0, aL=(44, 8, -10), eL=52, **_F))]
_H = dict(hL=(46, 8), kL=58, hR=(10, 10), kR=50, aL=(52, 6, -10), eL=30)
BUILD = [(0, aim(P(sp=20, aR=(50, 6, 6), eR=40, **_H), 10)), (.45, aim(P(sp=8, sy=-14, aR=(110, 14, 6), eR=80, **_H), 125)),
         (.62, aim(P(sp=26, sy=8, aR=(56, 2, 6), eR=22, **_H), -18)), (1, aim(P(sp=20, aR=(50, 6, 6), eR=40, **_H), 10))]

for _t, _p in SPEAR_ATTACK: _p['ax'] = (1, -.10, .9) if _t in (0, 1) else (1, 0, -.02 if _t < .5 else -.12)
for _t, _p in ARCHER_ATTACK: _p['ax'] = (.05, .10, 1) if _t in (0, 1) else (0, .06, 1)

NW, NA, ND, NR = 8, 8, 8, 5
# unit: animations in sheet order as (name, frames, item in hand, key poses)
SETS = {
    'swordsman': [('idle', 1, 'sword', None), ('walk', NW, 'sword', None), ('attack', NA, 'sword', ATTACK)],
    'spearman': [('idle', 1, 'spear', None), ('walk', NW, 'spear', None), ('attack', NA, 'spear', SPEAR_ATTACK)],
    'archer': [('idle', 1, 'bow', None), ('walk', NW, 'bow', None), ('attack', NA, 'bow', ARCHER_ATTACK)],
    'villager': [('idle', 1, '', None), ('walk', NW, '', None), ('attack', NA, 'axe', CHOP), ('mine', NA, 'pick', CHOP), ('forage', 6, '', FORAGE), ('build', 6, 'hammer', BUILD)],
}
for _k, _n in (('horseman', NW), ('chariot', NW), ('elephant', NW)): SETS[_k] = [('idle', 1, '', None), ('walk', _n, '', None), ('attack', NA, '', None)]
for _k in SETS: SETS[_k] += [('die', ND, None, DIE), ('rot', NR, None, None)]
for _k in SETS: SETS[_k] = [(n, c, it if it is not None else SETS[_k][0][2], q) for n, c, it, q in SETS[_k]]


def frames_of(kind): return [(n, i, c, it, q) for n, c, it, q in SETS[kind] for i in range(c)]


def frame_pose(kind, anim, i, n, keys):
    if anim == 'idle':
        p = P()
        if kind == 'spearman': p = P(aR=(20, 20, -24), eR=66, ax=SPEAR_UP)
        if kind == 'archer': p = P(aL=(16, 18, -24), eL=70, aR=(6, 12, -10), eR=18, ax=BOW_UP)
        if kind == 'villager': p = P(aR=(4, 12, -10), eR=20, aL=(4, 12, -10), eL=20)
        return p
    if anim == 'walk':
        if kind == 'spearman': return spear_walk()[i]
        if kind == 'archer': return bow_walk()[i]
        p = walk(NW)[i]
        if kind == 'villager':
            s = math.sin(2 * math.pi * i / NW); p.update(aR=(4 + 30 * s, 10, -10), eR=28 + 10 * s, aL=(4 - 30 * s, 10, -10), eL=28 - 10 * s)
        return p
    if anim == 'rot': return DIE[-1][1]
    if anim in ('forage', 'build'): return at(keys, i / n)      # loops, so the last frame leads back to the first
    p = dict(at(keys, i / (n - 1)))
    if anim == 'attack' and kind == 'archer':       # string and drawing hand snap between states
        p['ikR'] = 1. if p['ikR'] > .9 else 0.; p['draw'] = p['draw'] if p['ikR'] else 0
    return p


def reach(J, sd, target, pole):
    """Two-bone reach: put hand `sd` on a world point, elbow towards `pole`."""
    bpy.context.view_layer.update()
    up, el = J['arm' + sd], J['el' + sd]
    M = up.parent.matrix_world.inverted(); T = M @ target - up.location; pd = (M.to_3x3() @ pole).normalized()
    a, b = UARM, FARM + .005; d = min(max(T.length, .08), a + b - .004)
    e = math.pi - math.acos(max(-1, min(1, (a * a + b * b - d * d) / (2 * a * b))))
    h = Vector((b * math.sin(e), 0, -a - b * math.cos(e))).normalized(); x0 = Vector((0, 1, 0)); z0 = h.cross(x0)   # hand direction, bend axis; z0 points along the elbow side
    if Vector((0, 0, -a)).dot(z0) < 0: z0, x0 = -z0, -x0
    t = T.normalized(); z1 = (pd - t * pd.dot(t)).normalized(); x1 = z1.cross(t) if z0.cross(h).dot(x0) > 0 else -z1.cross(t)
    A = Matrix((h, x0, z0)).transposed(); B = Matrix((t, x1, z1)).transposed()
    up.rotation_euler = (B @ A.inverted()).to_euler(); el.rotation_euler = (0, -e, 0)
    bpy.context.view_layer.update()


POOL = {('die', 5): .16, ('die', 6): .26, ('die', 7): .34, ('rot', 0): .42, ('rot', 1): .46, ('rot', 2): .46, ('rot', 3): .44, ('rot', 4): .34}


def apply(J, p, d, anim='idle', i=0, item='', seat=None, at=None):
    """Pose a figure. seat: world matrix to ride on. at: (ahead, left, lift) when lying or falling away from the origin."""
    e = lambda o, x=0, y=0, z=0: setattr(o, 'rotation_euler', (R(x), R(y), R(z)))
    J['root'].rotation_euler = (0, 0, R(-45 * d)); J['root'].location = (0, 0, 0); J['root'].scale = (SCALE,) * 3
    if seat: J['root'].matrix_basis = seat @ Matrix.Diagonal((SCALE, SCALE, SCALE, 1))
    J['body'].location = (p['x'], 0, 0); e(J['body'], p['roll'], p['pitch'], p['yaw'])
    e(J['spine'], p['sr'], p['sp'], p['sy']); e(J['neck'], 0, p['head'] * .5, p['hy'] * .5); e(J['head'], 0, p['head'] * .5 - 12, p['hy'] * .5)
    for s, sd in ((1, 'L'), (-1, 'R')):
        a = p['a' + sd]; e(J['arm' + sd], s * a[1], -a[0], a[2]); e(J['el' + sd], 0, -p['e' + sd], 0)
        h = p['h' + sd]; e(J['hip' + sd], s * h[1], -h[0], 0); e(J['kn' + sd], 0, p['k' + sd], 0)
        e(J['an' + sd], 0, max(-35, min(35, h[0] - p['k' + sd])) * (1 if p['pitch'] > -40 else .2), 0)
    e(J['handR'], 0, p['wR'], 0); e(J['handL'], 0, p['wL'], 0)
    face = Matrix.Rotation(R(-45 * d), 3, 'Z')
    if p['ax'] != (0, 0, 0) and p['loose'] < .5:      # point the spear or bow exactly, whatever the arm does
        bpy.context.view_layer.update()
        ha = J['handL' if J['kind'] == 'archer' else 'handR']; x = Vector(p['ax']).normalized()
        z = Vector((-1, 0, 0) if J['kind'] == 'archer' else (-.3, 0, 1)); y = z.cross(x).normalized(); z = x.cross(y)
        ha.rotation_euler = (ha.parent.matrix_world.to_3x3().normalized().inverted() @ face @ Matrix((x, y, z)).transposed()).to_euler()
    if p['ikR'] > .5:
        bpy.context.view_layer.update()
        z = NOCK if p['draw'] > .75 else .22
        reach(J, 'R', J['items']['bow'].matrix_world @ Vector((0, 0, z)), face @ Vector((-1, -.6, .5)))
    if p['ikL'] > .5 and item:
        bpy.context.view_layer.update()
        reach(J, 'L', J['items'][item].matrix_world @ Vector((.10, 0, 0)), face @ Vector((-.3, 1, -.6)))
    # what shows: flesh or bones, item in the hand or on the ground
    rot = i if anim == 'rot' else -1; loose = p['loose'] > .5
    for o in J['meshes']: o.hide_render = (o.name in J['bones']) != (rot >= 3) and not (rot == 3 and o.name in J['rags'])
    for n, g in J['items'].items():
        for o in g.children: o.hide_render = loose or n != item or rot >= 3
    if J['strings'] and not loose:
        q = 0 if p['draw'] < .25 else 1 if p['draw'] < .75 else 2
        for k, st in enumerate(J['strings']):
            for o in st: o.hide_render = k != q
    for o in J['loose'].children: o.hide_render = not loose or rot == 4
    q = Matrix.Rotation(R(-45 * d), 4, 'Z')
    off = q @ Vector((*at[:2], 0)) if at else Vector()
    if at: J['root'].location = off
    J['loose'].location = off + q @ Vector((.20, -.58, .03)); J['loose'].rotation_euler = (R(88), 0, R(-45 * d + 28))
    bpy.context.view_layer.update()
    low = min((J['co'][o.name] @ np.array(o.matrix_world)[2]).min() for o in J['meshes'] if o.name not in J['skipz'] and not o.hide_render)
    if not seat: J['root'].location.z += -low + (at[2] if at else 0)
    r = 0 if seat or at else POOL.get((anim, i), 0); pl = J['pool']
    bpy.context.view_layer.update()
    c = J['spine'].matrix_world @ Vector((0, 0, .10))
    pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r, .01),) * 3
    for o in [pl, *pl.children]: o.hide_render = not r


# ------------------------------------------------------------------ horse, chariot, elephant (they face +X like the soldier)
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


class Beast:
    """A four-legged animal: flesh, bones, joints. Angles are degrees, forward positive."""
    def __init__(self, kind, coat, root=None, scale=1.):
        before = set(bpy.data.objects); self.kind = kind; horse = kind == 'horse'
        self.zc = .74 if horse else 1.15
        self.root = joint(root); self.body = joint(self.root, (0, 0, self.zc)); tr = self.tr = joint(self.body, (0, 0, -self.zc)); self.scale = scale
        self.gear, self.keep, bonesT = [], [], []
        dark = mat('#17120e', .8); bone = mat('#f1e6c8', .8); hollow = mat('#2a1d12', 1); leather = mat('#5b371d', .8); gold = mat('#e0a838', .3, .75)
        team = mat(TEAM, .85); ivory = mat('#fff3d6', .4)
        skin = mat(coat, .65, noise=.10, scale=5) if horse else mat(coat, .9, noise=.18, scale=9, bump=.5)
        G = lambda o: (self.gear.append(o), o)[1]
        self.legs = {}
        if horse:
            trunk = [(-.52, .80, .05, .07), (-.46, .78, .13, .15), (-.33, .77, .165, .185), (-.08, .735, .165, .185), (.18, .73, .160, .20), (.36, .77, .135, .19), (.46, .80, .08, .12)]
            mane, tail = (dark, dark) if coat != WHITE else (mat('#d8cdb4', .9), mat('#d8cdb4', .9))
        else:
            trunk = [(-.74, 1.16, .10, .16), (-.66, 1.16, .28, .38), (-.42, 1.19, .39, .48), (0, 1.17, .43, .52), (.36, 1.21, .39, .48), (.60, 1.28, .28, .38), (.74, 1.32, .18, .26)]
        self.trunk = trunk
        sweep(trunk, skin, tr, seg=28)
        # neck and head
        nk = self.neck = joint(tr, (.36, 0, .82) if horse else (.66, 0, 1.34))
        if horse:
            sweep([(-.10, -.06, .11, .17), (.06, .10, .085, .150), (.17, .26, .058, .105), (.24, .39, .048, .075)], skin, nk)
            hd = self.head = joint(nk, (.22, 0, .39))
            sweep([(-.07, .03, .045, .06), (.03, .01, .062, .085), (.14, -.055, .048, .062), (.25, -.125, .036, .043), (.31, -.165, .036, .040), (.335, -.18, .022, .026)], skin, hd, seg=16)
            for y in (1, -1):
                rod((-.03, y * .035, .07), (-.02, y * .045, .155), .022, skin, hd, .004); ball(.014, dark, hd, (.075, y * .056, .015), seg=8)
                ball(.010, dark, hd, (.315, y * .026, -.150), seg=8)
                G(rod((.03, y * .064, .06), (.215, y * .040, -.125), .009, leather, hd)); G(rod((.05, y * .066, .05), (.03, y * .055, -.08), .009, leather, hd)); G(ball(.015, gold, hd, (.05, y * .068, .045), seg=8))
            G(tube(ringpts(.050, .050, 0), .009, leather, joint(hd, (.215, 0, -.10)), closed=True))
            for k in range(9):    # mane
                t = k / 8; x, z = -.13 + .29 * t, .12 + .36 * t
                ball(.052, mane, nk, (x, .012 * (-1) ** k, z), (.8, .5, 1.1), seg=8)
            ball(.035, mane, hd, (.02, 0, .085), (1.5, .8, .7), seg=8)
        else:
            hd = self.head = joint(nk, (.14, 0, .06))
            ball(.27, skin, hd, (.02, 0, .0), (.92, .86, 1.12), seg=20)
            for y in (1, -1): ball(.135, skin, hd, (.03, y * .09, .22), seg=14); ball(.10, skin, hd, (.17, y * .11, -.12), (1.2, .8, 1.3), seg=12)
            self.ears = []
            for y in (1, -1):
                ej = joint(hd, (-.05, y * .21, .13)); self.ears.append((ej, y)); pts = [(0, .10), (-.13, .15), (-.27, .10), (-.31, -.05), (-.26, -.22), (-.15, -.34), (-.05, -.26), (0, -.10)]
                v = [(-.12, y * .035, -.05)] + [(x, y * .02 * math.sin(k), z) for k, (x, z) in enumerate(pts)]; n = len(pts)
                mesh(v + [(x - .004, yy - y * .022, z) for x, yy, z in v], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(n + 1, n + 2 + (k + 1) % n, n + 2 + k) for k in range(n)] +
                     [(1 + k, n + 2 + k, n + 2 + (k + 1) % n, 1 + (k + 1) % n) for k in range(n)], mat('#a8978d', .9), ej)
                ball(.024, mat('#fff3d6', .3), hd, (.195, y * .165, .03), seg=8); ball(.017, dark, hd, (.212, y * .172, .03), seg=8)
                self.keep.append(tube([(.17, y * .11, -.18), (.27, y * .145, -.30), (.40, y * .15, -.36), (.54, y * .13, -.33), (.63, y * .11, -.26)], [.042, .040, .034, .024, .006], ivory, hd))
                for a, r in ((.24, .047), (.40, .040)): G(tube([(a, y * .145 + r * math.cos(q), -.28 - (a - .24) * .5 + r * math.sin(q)) for q in (2 * math.pi * k / 12 for k in range(12))], .011, gold, hd, closed=True))
            # trunk: a chain so it can curl
            self.nose = []; par, at = hd, (.20, 0, -.06); L, rr = .165, [.112, .098, .084, .070, .058, .047, .038]
            for k in range(6):
                j = joint(par, at); self.nose.append(j); loft([(.03, rr[k] * .97, rr[k]), (-L * .5, (rr[k] + rr[k + 1]) / 2, (rr[k] + rr[k + 1]) / 2), (-L - .02, rr[k + 1], rr[k + 1])], skin, j, seg=14, sub=3)
                for q in (.3, .7): tube(ringpts((rr[k] * (1 - q) + rr[k + 1] * q) * 1.0, (rr[k] * (1 - q) + rr[k + 1] * q) * 1.0, -L * q, n=14), .006, mat('#5d5957', .9), j, closed=True)
                par, at = j, (0, 0, -L)
            # forehead cloth
            v = []; nn = 9
            for z, w in ((.33, .12), (.26, .15), (.16, .145), (.06, .11), (-.03, .055)):
                for k in range(nn):
                    y = w * (2 * k / (nn - 1) - 1); x = .03 + .262 * math.sqrt(max(.02, 1 - (y / .25) ** 2 - ((z - .04) / .34) ** 2)) if z < .30 else .10
                    v.append((x + .02, y, z))
            G(mesh(v, [(r * nn + k, r * nn + k + 1, r * nn + nn + k + 1, r * nn + nn + k) for r in range(4) for k in range(nn - 1)], team, hd))
            G(tube([v[k] for k in (0, 9, 18, 27, 36, 40, 44, 35, 26, 17, 8)], .014, gold, hd)); G(ball(.032, gold, hd, (.30, 0, .14), seg=10))
        # legs: (length, radius at top, at bottom), resting angles
        if horse:
            F = ((.27, .075, .044), (.24, .046, .035), (.075, .036, .040)); B_ = ((.23, .115, .070), (.25, .072, .042), (.23, .040, .035), (.07, .036, .040))
            place = (('FL', .30, .095, .635, F, (4, -4, 12)), ('FR', .30, -.095, .635, F, (4, -4, 12)), ('RL', -.33, .100, .775, B_, (20, -44, 26, 12)), ('RR', -.33, -.100, .775, B_, (20, -44, 26, 12)))
        else:
            F = ((.46, .170, .128), (.42, .125, .120)); B_ = ((.46, .200, .135), (.42, .130, .125))
            place = (('FL', .46, .22, .95, F, (2, -2)), ('FR', .46, -.22, .95, F, (2, -2)), ('RL', -.46, .22, .95, B_, (4, -8)), ('RR', -.46, -.22, .95, B_, (4, -8)))
        for name, x, y, z, segs, rest in place:
            par, at, js = tr, (x, y, z), []
            for k, (L, r0, r1) in enumerate(segs):
                j = joint(par, at); js.append(j)
                loft([(r0 * .8 if k == 0 else .01, r0 * .75, r0 * .55), (0, r0, r0 * .78), (-L * .45, (r0 * .55 + r1 * .55), (r0 * .45 + r1 * .5)), (-L, r1, r1 * .92)], skin, j, seg=16, sub=3)
                if k: ball(r0 * 1.12, skin, j, seg=10)
                bonesT.append(rod((0, 0, 0), (0, 0, -L), .020 if horse else .042, bone, j)); bonesT.append(ball(.034 if horse else .070, bone, j, seg=10))
                par, at = j, (0, 0, -L)
            if horse: loft([(.012, .036, .034, .004), (-.050, .052, .044, .014)], mat('#3a2c22', .6), joint(par, at), sub=1)
            else:
                f = joint(par, at); loft([(.03, .124, .122), (-.05, .145, .140, .012), (-.062, .140, .136, .012)], skin, f, sub=2)
                for a in (-50, -18, 18, 50): ball(.030, mat('#e8dcc4', .6), f, (.012 + .135 * math.cos(R(a)), .135 * math.sin(R(a)), -.040), (.7, 1, 1), seg=8)
            self.legs[name] = (js, rest)
        # tail
        tl = self.tail = joint(tr, (-.51, 0, .87) if horse else (-.72, 0, 1.34))
        if horse: sweep([(.02, 0, .03, .03), (-.08, -.04, .045, .045), (-.14, -.22, .058, .055), (-.14, -.42, .045, .040), (-.12, -.54, .010, .010)], tail, tl, seg=12)
        else:
            tube([(0, 0, 0), (-.09, 0, -.12), (-.11, 0, -.40), (-.10, 0, -.62)], [.040, .030, .020, .014], skin, tl); ball(.034, dark, tl, (-.10, 0, -.66), (.8, .8, 2), seg=8)
        # skeleton: backbone, ribs, hips, neck, skull
        A = np.array(trunk); at_x = lambda x: [np.interp(x, A[:, 0], A[:, c]) for c in (1, 2, 3)]
        rb = .017 if horse else .032; L0, L1 = A[0, 0], A[-1, 0]
        bonesT.append(tube([(x, 0, at_x(x)[0] + at_x(x)[2] * .80) for x in np.linspace(L0 + .06, L1 - .02, 9)], rb * 1.6, bone, tr))
        sweep_in = [(x, z, w * .72, h * .72) for x, z, w, h in trunk[2:6]]; bonesT.append(sweep(sweep_in, hollow, tr)[0])
        for x in np.linspace(L0 * .22, L1 * .72, 7):
            z, w, h = at_x(x)
            for y in (1, -1): bonesT.append(tube([(x - .05 * (1 - math.sin(R(a))), y * w * .86 * math.cos(R(a)), z + h * .86 * math.sin(R(a))) for a in (90, 60, 30, 0, -30, -58)], rb, bone, tr))
        z, w, h = at_x(L0 * .68)
        for y in (1, -1): bonesT.append(ball(w * .55, bone, tr, (L0 * .68, y * w * .42, z + h * .30), (1.3, .45, .8), (y * 30, 0, 0), seg=12))
        if horse:
            bonesT.append(tube([(-.06, 0, .06), (.07, 0, .16), (.17, 0, .29), (.22, 0, .39)], .034, bone, nk))
            bonesT.append(sweep([(-.06, .03, .036, .045), (.04, .02, .056, .058), (.15, -.04, .036, .036), (.31, -.14, .026, .024)], bone, hd, seg=12)[0]); bonesT.append(sweep([(-.01, -.05, .044, .034), (.14, -.12, .024, .018), (.29, -.19, .020, .014)], bone, hd, seg=10)[0])
            for y in (1, -1): bonesT.append(ball(.020, hollow, hd, (.075, y * .048, .025), seg=8))
        else:
            bonesT.append(tube([(-.08, 0, .06), (.12, 0, .06)], .070, bone, nk)); bonesT.append(ball(.23, bone, hd, (.02, 0, .04), (.90, .86, 1.15), seg=16)); bonesT.append(ball(.13, bone, hd, (.15, 0, -.16), (1.2, 1.0, .9), seg=12))
            for y in (1, -1): bonesT.append(ball(.055, hollow, hd, (.17, y * .13, .02), seg=10))
            bonesT.append(ball(.065, hollow, hd, (.225, 0, .10), (.6, 1.3, 1), seg=10))
        self.bones = {o.name for o in bonesT}
        self.new(before)

    def new(self, before):
        self.meshes = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']; self.co = {}
        for o in self.meshes:
            a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); self.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]

    def cloth(self, x0, x1, reach, m, trim, grow):
        """A cloth over the back between two stations, hanging down to `reach` degrees below level, with a trimmed edge."""
        A = np.array(self.trunk); xs = np.linspace(x0, x1, 7); rings = [(x, *[np.interp(x, A[:, 0], A[:, c]) for c in (1, 2, 3)]) for x in xs]
        o, rows = sweep(rings, m, self.tr, sub=2, seg=24, arc=(-reach, 180 + reach), grow=grow); t = .016 if self.kind == 'horse' else .024
        edge = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[1:-1]][::-1]
        self.gear += [o, tube(edge, t, trim, self.tr, seg=6, closed=True)]; return rows

    def pose(self, legs, pitch=0, roll=0, neck=0, head=0, tail=0, nose=None, ear=0, y=0, z=0):
        turn = lambda o, a: setattr(o, 'rotation_euler', (0, R(-a), 0))
        for n, (js, rest) in self.legs.items():
            for j, a, r in zip(js, legs.get(n, (0,) * len(js)), rest): turn(j, a + r)
        self.body.rotation_euler = (R(roll), R(pitch), 0); self.body.location = (0, y, self.zc + z)
        turn(self.neck, neck); turn(self.head, head); turn(self.tail, -tail)
        if self.kind != 'horse':
            for j, a in zip(self.nose, nose or REST_NOSE): turn(j, a)
            for j, y_ in self.ears: j.rotation_euler = (0, 0, R(-y_ * (40 + ear)))

    def show(self, rot):
        gear = {o.name for o in self.gear}; keep = {o.name for o in self.keep}
        for o in self.meshes: o.hide_render = False if o.name in keep else rot == 4 if o.name in gear else (o.name in self.bones) != (rot >= 3)

    def low(self): return min((self.co[o.name] @ np.array(o.matrix_world)[2]).min() for o in self.meshes if not o.hide_render)


WHITE = '#efe6d2'
REST_NOSE = (-14, 4, 6, 10, 26, 40)
mixed = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))


def stride(kind, q, amp):
    """Leg angles at phase q: swinging forward while lifted, pushing back while planted."""
    s, up = math.sin(q), max(0, math.cos(q)) ** 1.3
    if kind == 'horse': return (amp * s + 12 * up, -78 * up, -30 * up), (amp * .9 * s + 14 * up, -44 * up, 26 * up, -20 * up)
    return (amp * s + 8 * up, -34 * up), (amp * s + 12 * up, -36 * up)


def gait(kind, t, amp, offs):
    out = {}
    for n, o in zip(('FL', 'FR', 'RL', 'RR'), offs): out[n] = stride(kind, 2 * math.pi * (t + o), amp)[n[0] == 'R']
    return out


def collapse(kind, t):
    """Knees give way, then the animal rolls on to its side. t runs 0..1."""
    a, b = min(1, t / .42), max(0, min(1, (t - .30) / .55)); b = b * b * (3 - 2 * b); k = 1 - .55 * b
    if kind == 'horse':
        legs = {'FL': mixed((0,) * 3, (62 * k, -120 * k, -20), a), 'FR': mixed((0,) * 3, (40 * k, -96 * k, -20), a), 'RL': mixed((0,) * 4, (34 * k, -38 * k, 20, 0), a), 'RR': mixed((0,) * 4, (14 * k, -24 * k, 10, 0), a)}
        return dict(legs=legs, pitch=16 * a * (1 - b), roll=88 * b, neck=-38 * a, head=16 * a - 20 * b, y=.06 * b)
    legs = {'FL': mixed((0, 0), (58 * k, -96 * k), a), 'FR': mixed((0, 0), (40 * k, -74 * k), a), 'RL': mixed((0, 0), (40 * k, -60 * k), a), 'RR': mixed((0, 0), (20 * k, -40 * k), a)}
    return dict(legs=legs, pitch=10 * a * (1 - b), roll=80 * b, neck=-14 * a, head=8 * a - 10 * b, y=.10 * b, nose=mixed(REST_NOSE, (20, 14, 8, 4, 10, 14), a), ear=20 * a)


ASTRIDE = dict(hL=(56, 38), hR=(56, 38), kL=78, kR=78)
WIDE = dict(hL=(70, 58), hR=(70, 58), kL=84, kR=84)


class Mounted:
    """Animals, their riders and, for the chariot, the car. pose() sets everything for one frame."""
    def __init__(self, kind):
        self.kind = kind; gold = mat('#e0a838', .3, .75); team = mat(TEAM, .85); self.car = None; self.beasts = []; self.riders = []
        if kind == 'horseman':
            b = Beast('horse', '#a4561f'); self.beasts = [(b, (0, 0))];
            b.cloth(-.24, .16, 6, team, gold, .018)
            self.riders = [(soldier('spearman', True), 'spear', (-.04, 0, .30), (-.15, -.66))]
        elif kind == 'elephant':
            b = Beast('elephant', '#77736f'); self.beasts = [(b, (0, 0))]
            rows = b.cloth(-.52, .36, 4, team, gold, .022); b.cloth(-.44, .28, -12, mat('#dc9a22', .9), gold, .034)
            for r in rows[::2]:
                for v in (r[0], r[-1]): b.gear.append(loft([(-.075, .034, .034), (-.02, .024, .024), (0, .010, .010)], gold, b.tr, loc=v + Vector((0, 0, -.02)), sub=2, seg=10))
            q = [(.44 + .10 * math.sin(a), .40 * math.cos(a), 1.22 + .47 * math.sin(a)) for a in (2 * math.pi * k / 24 for k in range(24))]; b.gear.append(tube(q, .024, gold, b.tr, closed=True))
            self.riders = [(soldier('spearman', True), 'spear', (-.10, 0, 1.06), (-.45, -1.00)), (soldier('villager', True), '', (.60, 0, 1.00), (.75, -.92))]
        else:
            self.beasts = [(Beast('horse', WHITE), (.62, .25)), (Beast('horse', WHITE), (.62, -.25))]
            for b, _ in self.beasts: b.cloth(-.10, .02, 60, team, gold, .012)
            self.car = self.chariot(); self.riders = [(soldier('villager', True), '', (-.62, .15, .50), (-.10, -.86)), (soldier('archer', True), 'bow', (-.92, -.13, .50), (-1.05, -.85))]
        for b, _ in self.beasts:
            known = {o.name for o in b.meshes}
            for o in b.gear:
                if o.name not in known:
                    b.meshes.append(o); a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); b.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        self.pool = pool()

    def chariot(self):
        before = set(bpy.data.objects); wood = mat('#7a4a24', .8, noise=.25, scale=12); gold = mat('#c9953a', .35, .7); team = mat(TEAM, .85); rope = mat('#5b371d', .8)
        root = self.croot = joint(); c = self.cbody = joint(root, (-.80, 0, .44)); f = .06
        path = [(-.34, -.33), (-.10, -.345), (.12, -.33), (.26, -.24), (.32, -.10), (.33, 0), (.32, .10), (.26, .24), (.12, .33), (-.10, .345), (-.34, .33)]
        q = spline(path, 4); v, fc, col = [], [], []; nv = 6
        for i in range(len(q) - 1):      # wicker, woven in two tones, with a team-coloured band
            for k in range(nv):
                z0, z1 = f + .40 * k / nv, f + .40 * (k + 1) / nv; i0 = len(v); v += [(*q[i], z0), (*q[i + 1], z0), (*q[i + 1], z1), (*q[i], z1)]; fc.append((i0, i0 + 1, i0 + 2, i0 + 3))
                col += [lin('#d8aa5a' if (i + k) % 2 else '#a87832')] * 4
        mesh(v, fc, mat('#ffffff', .9, vcol=True), c, cols=col, smooth=False)
        o = 1.035; band = [(x * o, y * o) for x, y in q]
        mesh([(x, y, z) for x, y in band for z in (f + .13, f + .30)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(q) - 1)], team, c)
        for z, r in ((f + .41, .024), (f + .30, .010), (f + .13, .010), (f, .024)): tube([(x * 1.03, y * 1.03, z) for x, y in q], r, wood if r > .02 else gold, c)
        for i in (0, 12, 28, 40): rod((q[i][0] * 1.03, q[i][1] * 1.03, f - .02), (q[i][0] * 1.03, q[i][1] * 1.03, f + .44), .022, wood, c); ball(.030, gold, c, (q[i][0] * 1.03, q[i][1] * 1.03, f + .45), seg=8)
        box(.70, .66, .05, (-.02, 0, f - .01), wood, c); rod((-.08, -.46, 0), (-.08, .46, 0), .030, wood, c)
        self.shaft = [tube([(.25, 0, .05), (.70, 0, .06), (1.20, 0, .28), (1.62, 0, .40)], .026, wood, c), rod((1.58, -.36, .42), (1.58, .36, .42), .024, wood, c)]
        for y in (.25, -.25): self.shaft.append(tube([(1.58 + .02 * math.cos(a), y + .115 * math.cos(a), .32 + .115 * math.sin(a)) for a in (2 * math.pi * k / 16 for k in range(16))], .016, rope, c, closed=True))
        self.reins = [tube([(.64, .15 + s * .10, .83), (1.3, (y + .15 + s * .10) / 2, .72), (2.12, y + s2 * .06, .72)], .012, rope, c) for s, y in ((1, .25), (-1, -.25)) for s2 in (1, -1)]
        self.wheels = []
        for y in (1, -1):
            w = joint(c, (-.08, y * .45, 0)); self.wheels.append(w); r = .40
            ring = lambda rr, t, m, dy=0: tube([(rr * math.cos(a), dy, rr * math.sin(a)) for a in (2 * math.pi * k / 32 for k in range(32))], t, m, w, closed=True)
            ring(r, .034, wood); ring(r + .026, .016, gold)
            for k in range(8): rod((0, 0, 0), (r * math.cos(k * math.pi / 4), 0, r * math.sin(k * math.pi / 4)), .019, wood, w)
            rod((0, -.06, 0), (0, .06, 0), .062, gold, w)
        return [o for o in bpy.data.objects if o not in before and o.type == 'MESH']

    def pose(self, anim, i, n, d):
        kind = self.kind; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); t = i / n; rot = i if anim == 'rot' else -1
        fall = 1. if anim == 'rot' else i / (n - 1) if anim == 'die' else None; hit = i / (n - 1) if anim == 'attack' else 0
        surge = math.sin(math.pi * max(0, min(1, (hit - .30) / .60))) if anim == 'attack' else 0       # peaks at the blow
        wind = math.sin(math.pi * min(1, hit / .55)) if anim == 'attack' else 0
        for k, (b, (x, y)) in enumerate(self.beasts):
            b.root.matrix_basis = F @ Matrix.Translation((x, y, 0)) @ Matrix.Scale(b.scale, 4)
            if fall is not None:
                p = collapse(b.kind, min(1, fall * (1.0 if k == 0 else 1.15)))
                if kind == 'chariot': p['y'] = -.12 if k else .38 * min(1, fall * 1.3); p['roll'] *= 1 if k else .94
            elif kind == 'elephant':
                p = dict(legs=gait('elephant', t, 17, (.25, .75, 0, .5)) if anim == 'walk' else {}, tail=8 * math.sin(2 * math.pi * t), ear=12 * math.sin(4 * math.pi * t) if anim == 'walk' else 0, z=0)
                if anim == 'walk': p.update(nose=tuple(a + 5 * math.sin(2 * math.pi * t - q * .6) for q, a in enumerate(REST_NOSE)), neck=2 * math.sin(4 * math.pi * t))
                if anim == 'attack':
                    up = mixed(REST_NOSE, (54, 34, 26, 12, -20, -30), wind); p.update(nose=mixed(up, (22, 10, 4, -8, -18, -24), surge), head=16 * wind - 22 * surge, neck=8 * wind - 6 * surge, pitch=-6 * wind + 7 * surge, ear=30 * wind + 10 * surge,
                             legs={'FR': (34 * wind, -58 * wind)})
            else:
                trot = kind == 'chariot'
                if anim == 'walk':
                    p = dict(legs=gait('horse', t + .08 * k, 30 if trot else 38, (0, .5, .5, 0) if trot else (.55, .68, 0, .12)), pitch=0 if trot else 5 * math.sin(2 * math.pi * t + 1), neck=(3 if trot else 8) * math.sin(2 * math.pi * t) - (4 if trot else 14), head=6, tail=26, z=.02 * abs(math.sin(2 * math.pi * t)))
                else: p = dict(legs={}, neck=10, head=-22, tail=0)
                if anim == 'attack' and kind == 'horseman': p = dict(legs={'FL': (26 * wind, -60 * wind, -20 * wind), 'FR': (10 * wind, -24 * wind, 0)}, pitch=-5 * wind + 4 * surge, neck=8 * wind - 8 * surge, tail=14 * wind)
            b.show(rot); b.pose(**p); bpy.context.view_layer.update()
            if fall is not None or anim == 'walk' or kind != 'chariot':
                lift = p.get('z', 0); b.root.location.z -= b.low() - lift; bpy.context.view_layer.update()
        if self.car:
            q = 0 if fall is None else min(1, fall / .7); q = q * q * (3 - 2 * q)
            self.croot.matrix_basis = F; self.cbody.rotation_euler = (R(-34 * q), R(16 * q), 0); self.cbody.location = (-.80 - .05 * q, .05 * q, .44 - .10 * q)
            for w, y in zip(self.wheels, (1, -1)):
                w.rotation_euler = (R(76 * q) if y > 0 else 0, R(45 * t) if anim == 'walk' else 0, 0); w.location = (-.08 - .30 * q * (y > 0), y * .45 + .10 * q * (y > 0), -.16 * q if y > 0 else 0)
            for o in self.car: o.hide_render = False
            for o in self.reins: o.hide_render = fall is not None
            for o in self.shaft[2:]: o.hide_render = fall is not None
            bpy.context.view_layer.update()
            if fall is not None:
                low = min(min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in self.car if not o.hide_render); self.croot.location.z -= low * q; bpy.context.view_layer.update()
        for k, (J, item, at, land) in enumerate(self.riders):
            base = self.cbody if self.car else self.beasts[0][0].tr; off = Vector(at) - (Vector((-.80, 0, .44)) if self.car else Vector())
            seat = base.matrix_world.copy() @ Matrix.Translation(off)
            sit = {} if self.car else WIDE if kind == 'elephant' and k == 0 else ASTRIDE
            if fall is not None:
                u = max(0, min(1, (fall - .22) / .60)); e = at_die(u)
                if u <= 0: apply(J, dict(P(sp=-14, head=-14), **sit), d, 'die', 0, item, seat=seat)
                else:
                    v = min(1, u / .7); high = (at[2] + .1) * (1 - v * v)
                    apply(J, e, d, anim if rot >= 0 else 'die', i, item, at=(at[0] + (land[0] - at[0]) * v, at[1] + (land[1] - at[1]) * v, high))
                continue
            bob = 3 * math.sin(4 * math.pi * t) if anim == 'walk' else 0
            if item == 'spear':
                p = P(aR=(26, 24, -20), eR=66, ax=(.12, -.10, 1), aL=(34, 10, -30), eL=48, sp=4 + bob)
                if anim == 'attack':
                    p = dict(at_attack(SPEAR_ATTACK, hit)); p['x'] = 0; ax = p['ax']; p['ax'] = (ax[0], ax[1], ax[2] - (.45 if kind == 'elephant' else .22) * ax[0] * min(1, surge * 2)); p['sp'] += 8 * surge
            elif item == 'bow':
                p = frame_pose('archer', anim if anim == 'attack' else 'idle', i, n, ARCHER_ATTACK); p['x'] = 0
                p.update(hL=(8, 6), hR=(-8, 6), kL=4, kR=4)
            elif self.car: p = P(sp=8 + bob, aL=(58, 4, -14), eL=16, aR=(58, 4, -14), eR=16)
            else: p = P(sp=10 + bob, aL=(48, 8, -14), eL=20, aR=(48 + 50 * wind, 8, -14), eR=20)
            p.update(sit); apply(J, p, d, anim, i, item, seat=seat)
        # one pool under the animals
        big = {'horseman': 1.35, 'chariot': 1.7, 'elephant': 1.95}[kind]; r = POOL.get((anim, i), 0) * big; pl = self.pool
        c = F @ Vector((.05 if not self.car else .45, -.25 if kind != 'elephant' else -.38, 0)); pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r, .01),) * 3
        for o in [pl, *pl.children]: o.hide_render = not r


def at_die(u): return at(DIE, .16 + .84 * u)
def at_attack(keys, t): return at(keys, t)


# ------------------------------------------------------------------ the house
def house():
    mud = mat('#ecd09a', .95, noise=.16, scale=7, bump=.5); plinth = mat('#8d6b49', .95, noise=.25, scale=9, bump=.8)
    wood = mat('#6d4526', .85, noise=.35, scale=14, bump=.5, grain=(3, 3, .5)); dark = mat('#1d120b', 1)
    clay = mat('#b5562c', .7, noise=.1); X, Y, Z0, H = .60, .52, .12, .90
    # trodden earth with an uneven edge
    n = 44; v = [(0, 0, .012)]
    for k in range(n):
        a = 2 * math.pi * k / n; q = 1 / max(abs(math.cos(a)), abs(math.sin(a)))
        r = min(q, 1.16) * (.86 + .06 * math.sin(a * 5) + rnd.uniform(-.03, .03)); v.append((r * math.cos(a), r * math.sin(a), .006))
    mesh(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat('#a37a4c', 1, noise=.22, scale=9), smooth=False)
    # plinth, walls
    loft([(0, X + .10, Y + .10), (.09, X + .08, Y + .08), (Z0, X + .06, Y + .06)], plinth, sq=9, seg=48, sub=2)
    loft([(Z0 - .01, X, Y), (Z0 + H * .5, X - .012, Y - .012), (Z0 + H, X - .02, Y - .02)], mud, sq=14, seg=64, sub=3)
    loft([(Z0, X + .008, Y + .008), (Z0 + .13, X + .002, Y + .002)], mat('#b0603a', .95, noise=.12, scale=9), sq=14, seg=64, sub=1)   # red earth dado
    # posts and beams
    for x in (-1, -.33, .33, 1):
        for y in (-1, 1):
            rod((x * X * 1.03, y * Y * 1.05, Z0 - .03), (x * X * 1.0, y * Y * 1.02, Z0 + H + .03), .034, wood, r2=.028)
    for y in (0,):
        rod((X * 1.05, y, Z0 - .03), (X * 1.0, y, Z0 + H + .03), .034, wood, r2=.028)
    for y in (-1, 1): rod((-X - .10, y * Y * 1.03, Z0 + H), (X + .10, y * Y * 1.03, Z0 + H), .03, wood)
    for x in (-1, 1): rod((x * X * 1.02, -Y - .10, Z0 + H + .02), (x * X * 1.02, Y + .10, Z0 + H + .02), .03, wood)
    for k in range(9):   # rafter ends under the eaves
        x = -X - .05 + k * (2 * X + .1) / 8
        rod((x, -Y, Z0 + H + .05), (x, -Y - .20, Z0 + H - .03), .016, wood)
    for k in range(8):
        y = -Y - .05 + k * (2 * Y + .1) / 7
        rod((X, y, Z0 + H + .05), (X + .20, y, Z0 + H - .03), .016, wood)
    # door in the left-hand wall (-Y): dark opening, planks standing ajar, frame, step
    fy = -Y - .005
    box(.27, .03, .68, (0, fy, Z0 + .34), dark)
    for x in (-.155, .155): box(.045, .07, .72, (x, fy - .01, Z0 + .36), wood)
    box(.40, .08, .05, (0, fy - .01, Z0 + .72), wood)
    dj = joint(None, (-.13, fy - .02, Z0 + .01)); dj.rotation_euler = (0, 0, R(-38))
    for k in range(5): box(.046, .02, .66, (.026 + k * .049, 0, .33), mat(['#8a5a30', '#7a4d28', '#936236'][k % 3], .8, noise=.2, scale=18, grain=(3, 3, .4)), dj)
    for z in (.12, .54): box(.24, .03, .03, (.125, -.008, z), wood, dj)
    box(.42, .16, .06, (0, fy - .15, .05), mat('#a99a80', .9, noise=.2, scale=12)); box(.36, .10, .05, (0, fy - .08, .10), mat('#b8a98e', .9, noise=.2, scale=12))
    # window in the right-hand wall (+X) with lattice and a propped mat
    fx = X + .002
    box(.03, .22, .19, (fx - .008, -.25, Z0 + .48), dark)
    for y in (-.36, -.14): box(.05, .03, .24, (fx, y, Z0 + .48), wood)
    for z in (.37, .59): box(.05, .26, .03, (fx, -.25, Z0 + z), wood)
    for y in (-.30, -.25, -.20): rod((fx + .012, y, Z0 + .38), (fx + .012, y, Z0 + .58), .008, wood)
    # rows of white dots painted on the wall
    white = mat('#f6ecd6', .9)
    for k in range(9): ball(.012, white, None, (fx - .006, .06 + k * .048, Z0 + .20 + .02 * math.sin(k * 1.6)), (.4, 1, 1), seg=8)
    for k in range(4):
        for s in (-1, 1): ball(.012, white, None, (s * (.25 + k * .055), fy + .006, Z0 + .20 + .02 * math.sin(k * 1.6)), (1, .4, 1), seg=8)
    # thatch: straw bundles in overlapping courses over a hipped frame
    ez, rz, ex, ey, rl = Z0 + H - .03, Z0 + H + .64, X + .20, Y + .20, .30     # eaves, ridge, half sizes, half ridge length
    core = [(-ex + .05, -ey + .05, ez), (ex - .05, -ey + .05, ez), (ex - .05, ey - .05, ez), (-ex + .05, ey - .05, ez), (-rl, 0, rz - .05), (rl, 0, rz - .05)]
    mesh(core, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)], mat('#5b431f', 1), smooth=False)
    V, F, C = [], [], []
    tones = ['#d9b25a', '#c99c45', '#e6c673', '#b98a3a', '#cfa650', '#a87a34']
    def edge(q, side):   # two ends of a horizontal course at height fraction q on each roof face
        x, y = ex + (rl - ex) * q, ey * (1 - q); z = ez + (rz - ez) * (q + .16 * math.sin(math.pi * q) * -.55)
        return {'S': ((-x, -y, z), (x, -y, z)), 'E': ((x, -y, z), (x, y, z)), 'N': ((x, y, z), (-x, y, z)), 'W': ((-x, y, z), (-x, -y, z))}[side]
    courses = 11
    for side in 'NWSE':
        for ci in range(courses):
            q0, q1 = ci / courses, min(1, (ci + 1.9) / courses)
            a0, b0 = map(Vector, edge(q0, side)); a1, b1 = map(Vector, edge(q1, side))
            nb = max(3, int((b0 - a0).length / .020))
            layer = .035 + .012 * (ci % 2)
            nrm = (b0 - a0).cross(a1 - a0).normalized()
            for k in range(nb + 1):
                t = min(1, max(0, (k + rnd.uniform(-.4, .4)) / nb)); lo, hi = a0.lerp(b0, t), a1.lerp(b1, t)
                dn = (lo - hi).normalized(); lo = lo + dn * rnd.uniform(0, .045); w = rnd.uniform(.010, .019)
                sidev = (b0 - a0).normalized() * w; up = nrm * (layer + rnd.uniform(-.006, .012)); i0 = len(V)
                V += [lo - sidev + up * .75, lo + up * 1.35, lo + sidev + up * .75, hi - sidev * .8 + up * .1, hi + up * .5, hi + sidev * .8 + up * .1]
                F += [(i0, i0 + 1, i0 + 4, i0 + 3), (i0 + 1, i0 + 2, i0 + 5, i0 + 4), (i0, i0 + 2, i0 + 1)]
                g = rnd.uniform(.8, 1.12); base = [x * g for x in lin(rnd.choice(tones))]
                C += [[x * .62 for x in base]] * 3 + [base] * 3 if False else [base] * 6
    mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)
    # ridge roll bound with rope, crossed poles at each end
    tube([(-rl - .10 + k * (2 * rl + .2) / 14, 0, rz + .015 + .012 * abs(k - 7) / 7) for k in range(15)], .062, mat('#b88a3c', .95, noise=.35, scale=30, grain=(.4, 4, 4)))
    for k in range(6):
        x = -rl - .04 + k * (2 * rl + .08) / 5
        tube([(x, .068 * math.cos(a), rz + .018 + .068 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], .011, mat('#5e3b1d', .9), closed=True)
    for x in (-rl - .09, rl + .09):
        for s in (-1, 1): rod((x, -s * .11, rz - .10), (x, s * .12, rz + .17), .015, wood, r2=.010)
    # team pennant on a pole by the door
    team = mat(TEAM, .8)
    rod((-.42, -Y - .24, 0), (-.42, -Y - .24, .98), .014, wood); ball(.026, mat('#e0a838', .3, .75), None, (-.42, -Y - .24, 1.0))
    V = []; nn = 8
    for i in range(nn + 1):
        for z in (.94, .70): V.append((-.42 + .30 * i / nn, -Y - .24 + .03 * math.sin(i * 1.1), z - (z - .82) * (i / nn) * .8))
    mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(nn)], team)
    # water pots, firewood, basket of grain
    def pot(x, y, s, m=clay):
        loft([(0, .045 * s, .045 * s), (.05 * s, .085 * s, .085 * s), (.11 * s, .078 * s, .078 * s), (.145 * s, .040 * s, .040 * s), (.175 * s, .055 * s, .055 * s)], m, None, (x, y, .01), sub=4)
        ball(.040 * s, dark, None, (x, y, .01 + .172 * s), (1, 1, .2), seg=12)
        tube([(x + .083 * s * math.cos(a), y + .083 * s * math.sin(a), .01 + .085 * s) for a in (2 * math.pi * i / 18 for i in range(18))], .006 * s, white, closed=True)
    pot(.72, -.70, 1.15); pot(.88, -.58, .85, mat('#9a4524', .7)); pot(.56, -.80, .8)
    for r, cnt in ((0, 5), (1, 4), (2, 3)):
        for k in range(cnt):
            y = .12 + (k + r * .5) * .088; z = .055 + r * .075
            rod((.70, y, z), (.92 + rnd.uniform(-.03, .03), y, z), .042, mat(['#7a4d28', '#6a4122', '#8a5a32'][(k + r) % 3], .9, noise=.3, scale=14))
            ball(.036, mat('#d8b27a', .9), None, (.925, y, z), (.25, 1, 1), seg=10)


# ------------------------------------------------------------------ from render to sprite pixels
def shot(w, h):
    bpy.context.scene.render.filepath = TMP
    bpy.ops.render.render(write_still=True)
    return np.array(Image.open(TMP).convert('RGBA')).astype(np.float32)


def render_layers(ground, w, h):
    """The model alone, then the shadow alone, each already reduced to sprite pixels."""
    ground.hide_render = True
    a = shot(w, h)
    ground.hide_render = False
    c = bpy.context.scene.cycles; n = c.samples; c.samples = 4   # a hard-edged shadow needs very few
    r_ = bpy.context.scene.render; r_.resolution_percentage = 50
    b = shot(w, h); c.samples = n; r_.resolution_percentage = 100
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
    out = rgb + .75 * (rgb - blur / np.maximum(tot, 1)[..., None])
    rim = s & (~np.roll(s, -1, 0) | ~np.roll(s, -1, 1) | ~np.roll(s, 1, 1))
    out[rim] *= .68
    return np.clip(out, 0, 255), s


def team_of(rgb):
    """Pixels the game will recolour."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; m = np.maximum(r, b)
    return (m > 20) & (g < m * .62) & (abs(r - b) < m * .45)


def palette_of(samples, n):
    px = np.concatenate([x[s & ~team_of(x)] for x, s in samples]).astype(np.uint8)
    im = Image.fromarray(px.reshape(1, -1, 3)).quantize(n, method=Image.MEDIANCUT, kmeans=2)
    return np.array(im.getpalette()[:n * 3]).reshape(-1, 3).astype(np.float32)


def sprite(rgb, s, shadow, pal):
    d = ((rgb[:, :, None] - pal[None, None]) ** 2 * np.array([.9, 1.3, .8])).sum(-1)
    out = np.zeros((*s.shape, 4), np.uint8)
    out[(shadow > .25) & ~s] = (12, 16, 10, 105)
    col = pal[d.argmin(-1)]; t = team_of(rgb); m = np.maximum(rgb[..., 0], rgb[..., 2])
    lv = np.round(np.clip(m / 255, .2, 1) * 9) / 9 * 255        # team cloth: a few flat steps of magenta
    gr = np.where(rgb[..., 1] > m * .3, .28, 0) * lv
    col[t] = np.stack([lv, gr, lv], -1)[t]
    out[s, :3] = col[s]; out[s, 3] = 255
    return Image.fromarray(out)


MOUNTED = ('horseman', 'chariot', 'elephant')
SW, SH, SAX, SAY = (320, 280, 154, 184) if any(k in WHAT for k in MOUNTED) else (192, 168, 92, 108)
DIRS = list(range(8))
AGE = {1: ((1, 1, 1), .0), 2: ((.62, .60, .48), .45), 3: ((.92, .88, .80), .25), 4: ((.96, .95, .92), .1)}   # rot frame: tint, greying


def render_dir(kind, d):
    g = scene(SW, SH, SAX, SAY); bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = 1
    J = Mounted(kind) if kind in MOUNTED else soldier(kind); out = {}; fr = frames_of(kind)
    pick = [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else range(len(fr))
    for f in pick:
        anim, i, n, item, keys = fr[f]
        if kind in MOUNTED: J.pose(anim, i, n, d)
        else: apply(J, frame_pose(kind, anim, i, n, keys), d, anim, i, item)
        rgb, cov, sh = render_layers(g, SW, SH); rgb, s = crisp(rgb, cov)
        if anim == 'rot':
            t = team_of(rgb); blood = (rgb[..., 0] > 2.6 * rgb[..., 1]) & (rgb[..., 0] > 2.6 * rgb[..., 2])
            if i in AGE:
                tint, grey = AGE[i]; L = rgb.mean(-1, keepdims=True)
                k = ~blood; rgb[k] = (rgb * (1 - grey) + L * grey)[k] * np.array(tint) if not t.any() else np.where(t[k][:, None], rgb[k] * tint[0], (rgb * (1 - grey) + L * grey)[k] * np.array(tint))
            if i >= 2:   # blood dries brown and sinks into the ground
                dry = {2: ((.60, .09, .06), 1), 3: ((.42, .14, .08), 1), 4: ((.36, .20, .11), .5)}[i]
                L = np.minimum(1, rgb[..., :1] / 150) * 200; rgb[blood] = (L * np.array(dry[0]))[blood]
                yy, xx = np.indices(s.shape)
                if dry[1] < 1: s &= ~(blood & ((xx + yy) % 2 == 0))
        out[str(f)] = np.dstack([rgb, s, sh]).astype(np.float32)
    np.savez_compressed(os.path.join(OUT, '%s_%d.npz' % (kind, d)), **out)


def manifest(edit):
    p = os.path.join(SPR, 'manifest.json'); m = json.load(open(p)); edit(m)
    json.dump(m, open(p, 'w'), indent=1, sort_keys=True)


def assemble(kind):
    """Packs every frame, trimmed to its own size, into one atlas. All directions share one palette, so colours never flicker."""
    fr = frames_of(kind); raw = {}
    for d in DIRS:
        z = np.load(os.path.join(OUT, '%s_%d.npz' % (kind, d))); raw.update({(d, int(k)): z[k] for k in z.files})
    raw = {k: (v[..., :3], v[..., 3] > .5, v[..., 4]) for k, v in raw.items()}
    pal = palette_of([v[:2] for v in raw.values()], 56); cut = {}
    for k, v in raw.items():
        im = sprite(*v, pal); b = im.getchannel('A').getbbox(); cut[k] = (im.crop(b), SAX - b[0], SAY - b[1])
        if b[0] == 0 or b[1] == 0 or b[2] == SW or b[3] == SH: print('CLIPPED', kind, k, b)
    W = 2048 if kind in MOUNTED[1:] else 1024; x = y = row = 0; pos = {}
    top = max(cut[d, 0][2] for d in DIRS) + 4
    for k in sorted(cut, key=lambda k: -cut[k][0].height):
        w, h = cut[k][0].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (W, y + row))
    for k, p in pos.items(): sheet.paste(cut[k][0], p)
    sheet.save(os.path.join(SPR, kind + '.png'), optimize=True)
    anims, n0 = {}, 0
    for n, c, _, _ in SETS[kind]: anims[n] = [n0, c]; n0 += c
    cells = [[*pos[d, f], *cut[d, f][0].size, *cut[d, f][1:]] for d in DIRS for f in range(len(fr))]
    manifest(lambda m: m['units'].__setitem__(kind, {'file': kind + '.png', 'pixel': 1, 'dirs': DIRS, 'anims': anims, 'top': top, 'frames': cells}))
    print(kind, sheet.size)


if __name__ == '__main__':
    if WHAT.startswith('sheet:'): assemble(WHAT[6:])
    else: render_dir(WHAT.split(':')[0], int(WHAT.split(':')[1]))
    if os.path.exists(TMP): os.remove(TMP)
    print('done', WHAT)
