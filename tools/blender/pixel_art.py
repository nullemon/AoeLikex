"""Pixel sprites pre-rendered from Blender models: one soldier and one house.

    python tools/blender/pixel_art.py <outdir> dir1_0 ... dir5_1 | sheet | house
Models are built at full detail, rendered several times larger than needed, then reduced to true sprite pixels
with a small shared palette and hard edges. Needs bpy, pillow, numpy.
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
rnd = random.Random(4)


# ------------------------------------------------------------------ scene
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def scene(w, h, ax, ay):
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
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(w, h) / PPU; cam.clip_end = 200
    co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co
    co.location = up * ((ay - h / 2) / PPU) - right * ((ax - w / 2) / PPU) - view * 60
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
def soldier():
    skin = mat('#bd7a48', .6, noise=.06, scale=9)
    cloth = mat('#ead9b0', .95); clothd = mat('#c9b283', .95)
    team = mat(TEAM, .8); gold = mat('#e0a838', .3, .75); steel = mat('#e6ebf0', .35, .3)
    leather = mat('#5b371d', .8); hair = mat('#17100c', .7)
    J = {}
    root = J['root'] = joint(); body = J['body'] = joint(root)
    pel = J['pel'] = joint(body, (0, 0, .50))
    # hips and dhoti
    loft([(-.10, .085, .125), (-.03, .098, .138), (.04, .088, .118), (.09, .078, .105)], cloth, pel)
    sp = J['spine'] = joint(pel, (0, 0, .06))
    loft([(-.03, .078, .104), (.05, .080, .108), (.14, .094, .138, .004), (.21, .092, .150, .002), (.26, .070, .120, -.004), (.295, .040, .058, -.004)],
         mat('#5a4426', .7), sp)
    # scale armour: overlapping bronze plates laid in rows round the trunk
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
            shade = rnd.uniform(.75, 1.2); col = [x * shade for x in lin('#cf9440')]
            for u, w, o in ((-.5, 0, 0), (.5, 0, 0), (.55, -.6, .008), (.28, -1, .013), (-.28, -1, .013), (-.55, -.6, .008)):
                v.append(p + t * u * .040 + Vector((0, 0, w * .048)) + nrm * o); c.append(col)
            f.append(tuple(range(i0, i0 + 6)))
    mesh(v, f, mat('#ffffff', .4, .45, vcol=True), sp, cols=c, smooth=False)
    # skirt of leather straps below the belt
    for k in range(18):
        a = 2 * math.pi * k / 18
        box(.012, .034, .10, (.100 * math.cos(a), .132 * math.sin(a), -.075), leather if k % 2 else mat('#7a4d2a', .8), pel, (0, -8 * math.cos(a), math.degrees(a)))
    # team sash with a hanging end
    for dz, rr in ((.028, .016), (.048, .017), (.066, .015)):
        tube(ringpts(.090, .118, dz, .006), rr, team, pel, closed=True)
    ball(.026, team, pel, (.088, .055, .045))
    loft([(.05, .012, .022, .098, .06), (-.05, .012, .032, .112, .066), (-.16, .010, .040, .110, .07)], team, pel, sq=3)
    tube(ringpts(.052, .070, .276, .008, cx=-.002), .010, gold, sp, closed=True)
    # head
    nk = J['neck'] = joint(sp, (0, 0, .285))
    loft([(-.03, .042, .046), (.05, .038, .040)], skin, nk)
    hd = J['head'] = joint(nk, (.008, 0, .10))
    loft([(-.078, .022, .020, .030), (-.062, .050, .040, .016), (-.02, .066, .056, .006), (.03, .070, .060, 0), (.07, .058, .052, -.004)], skin, hd, sub=4)
    loft([(-.012, .008, .012, .078), (-.002, .012, .011, .072), (.022, .005, .006, .066)], skin, hd, sub=3, seg=10)       # nose
    loft([(-.105, .018, .018, .046), (-.075, .046, .044, .030), (-.03, .040, .060, .022), (-.012, .020, .061, .004)], hair, hd, sub=4)  # beard
    for y in (1, -1):
        tube([(.075, 0, -.026), (.072, y * .022, -.028), (.058, y * .044, -.020), (.048, y * .056, -.006)], [.011, .012, .009, .003], hair, hd)
        ball(.010, mat('#fff6e6', .4), hd, (.062, y * .024, .010), (.6, 1, .8), seg=8)
        ball(.006, hair, hd, (.068, y * .023, .010), seg=8)
        box(.010, .030, .009, (.068, y * .025, .025), hair, hd, (y * -14, 0, y * 12))
        ball(.015, skin, hd, (-.004, y * .062, -.004), (.8, .5, 1.2), seg=8)
        ball(.007, gold, hd, (0, y * .068, -.024), seg=6)
    ball(.060, hair, hd, (-.022, 0, -.010), (.95, 1.0, .95))
    # turban: a wrapped coil, every turn at its own tilt
    ball(.070, team, hd, (-.008, 0, .062), (1.05, 1.0, .85))
    for z, rx, ry, r, tl, sd in ((.040, .068, .064, .021, .012, .010), (.062, .072, .067, .022, -.014, -.012), (.085, .062, .058, .023, .012, .012), (.106, .040, .038, .021, -.008, -.006)):
        n = 28
        tube([(-.006 + rx * math.cos(a), ry * math.sin(a), z + tl * math.cos(a) + sd * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))], r, team, hd, closed=True)
    ball(.014, gold, hd, (.082, 0, .066)); rod((.082, 0, .07), (.076, 0, .125), .005, gold, hd, .001)
    # arms
    for s, sd in ((1, 'L'), (-1, 'R')):
        sh = J['arm' + sd] = joint(sp, (-.002, s * .150, .225))
        ball(.052, skin, sh, (0, 0, -.004), (1, .95, 1.05))
        loft([(.02, .040, .036), (-.03, .050, .046), (-.09, .044, .040, .004), (-.155, .033, .032)], skin, sh)
        for k in range(3):   # shoulder guard plates
            loft([(.050 - k * .026, .030 + k * .012, .028 + k * .012, 0, s * .004), (.018 - k * .026, .054 + k * .001, .052 + k * .001, 0, s * .004)],
                 mat('#b98a3e', .4, .5), sh, sub=2)
        tube(ringpts(.041, .038, -.105), .008, gold, sh, closed=True)
        el = J['el' + sd] = joint(sh, (0, 0, -.160))
        ball(.034, skin, el)
        loft([(.01, .032, .031), (-.04, .037, .034), (-.10, .029, .026), (-.145, .022, .020)], skin, el)
        loft([(-.065, .037, .034), (-.10, .034, .031), (-.135, .029, .027)], leather, el, sub=3)
        ha = J['hand' + sd] = joint(el, (0, 0, -.165))
        ball(.030, skin, ha, (0, 0, -.004), (1.05, .85, 1.1))
        ball(.013, skin, ha, (.018, -s * .018, .006))
    # shield on the left forearm, facing outwards
    sh = joint(J['elL'], (.0, .046, -.095))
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
    J['sword'] = sword(J['handR']); J['loose'] = sword(None)
    # legs
    for s, sd in ((1, 'L'), (-1, 'R')):
        hp = J['hip' + sd] = joint(pel, (0, s * .066, -.03))
        loft([(.03, .070, .062), (-.05, .080, .070), (-.13, .076, .066, -.004), (-.195, .058, .052, -.004), (-.215, .046, .044, -.004)], cloth, hp, fold=.07, seg=36)
        loft([(.02, .012, .020, .068), (-.09, .012, .022, .080), (-.19, .010, .018, .056)], clothd, hp, sq=3, sub=3)
        kn = J['kn' + sd] = joint(hp, (0, 0, -.225))
        ball(.040, skin, kn, (.004, 0, .004))
        loft([(.03, .040, .038), (-.05, .044, .040, -.008), (-.12, .034, .031, -.006), (-.19, .025, .024, -.002), (-.215, .026, .025)], skin, kn)
        loft([(-.035, .046, .043, -.005), (-.09, .043, .040, -.006), (-.165, .032, .030, -.003)], mat('#b98a3e', .4, .5), kn, sub=3)   # greave
        an = J['an' + sd] = joint(kn, (0, 0, -.215))
        loft([(.012, .030, .026, 0), (-.012, .052, .030, .020), (-.030, .062, .032, .026)], skin, an, sub=3)
        loft([(-.028, .070, .036, .026), (-.040, .070, .036, .026)], leather, an, sub=1)
        for x in (.0, .035, .058):
            tube([(x, y * .034, -.030 + .036 * (1 - abs(y)) * (1.2 - x * 9)) for y in (-1, -.5, 0, .5, 1)], .007, leather, an, seg=6)
    root.scale = (1.28,) * 3
    J['loose'].scale = (1.28,) * 3
    J['head'].scale = (1.22,) * 3
    J['meshes'] = [o for o in bpy.data.objects if o.type == 'MESH' and not o.is_shadow_catcher]
    J['co'] = {}
    for o in J['meshes']:
        a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a)
        J['co'][o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
    def under(o, anc):
        while o:
            if o == anc: return True
            o = o.parent
    J['skipz'] = {o.name for o in J['meshes'] if under(o, J['sword']) or under(o, J['loose'])}
    return J


# A pose: body lean/turn plus joint angles in degrees. Arms: (swing forward, away from body, turn across body).
BASE = dict(pitch=0, roll=0, yaw=0, x=0, sp=4, sy=0, sr=0, head=0, hy=0, aR=(14, 20, -30), eR=62, wR=-14, aL=(18, 14, -34), eL=74,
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


NW, NA, ND = 8, 8, 8
FRAMES = [('idle', 0)] + [('walk', i) for i in range(NW)] + [('attack', i) for i in range(NA)] + [('die', i) for i in range(ND)]


def frame_pose(anim, i):
    if anim == 'idle': return P()
    if anim == 'walk': return walk(NW)[i]
    return at(ATTACK if anim == 'attack' else DIE, i / (NA - 1 if anim == 'attack' else ND - 1))


def apply(J, p, d):
    e = lambda o, x=0, y=0, z=0: setattr(o, 'rotation_euler', (R(x), R(y), R(z)))
    J['root'].rotation_euler = (0, 0, R(-45 * d)); J['root'].location = (0, 0, 0)
    J['body'].location = (p['x'], 0, 0); e(J['body'], p['roll'], p['pitch'], p['yaw'])
    e(J['spine'], p['sr'], p['sp'], p['sy']); e(J['neck'], 0, p['head'] * .5, p['hy'] * .5); e(J['head'], 0, p['head'] * .5, p['hy'] * .5)
    for s, sd in ((1, 'L'), (-1, 'R')):
        a = p['a' + sd]; e(J['arm' + sd], s * a[1], -a[0], a[2]); e(J['el' + sd], 0, -p['e' + sd], 0)
        h = p['h' + sd]; e(J['hip' + sd], s * h[1], -h[0], 0); e(J['kn' + sd], 0, p['k' + sd], 0)
        e(J['an' + sd], 0, max(-35, min(35, h[0] - p['k' + sd])) * (1 if p['pitch'] > -40 else .2), 0)
    e(J['handR'], 0, p['wR'], 0)
    loose = p['loose'] > .5
    for o in J['sword'].children: o.hide_render = loose
    for o in J['loose'].children: o.hide_render = not loose
    q = Matrix.Rotation(R(-45 * d), 4, 'Z')
    J['loose'].location = q @ Vector((.25, -.58, .03)); J['loose'].rotation_euler = (R(88), 0, R(-45 * d + 28))
    bpy.context.view_layer.update()
    low = min((J['co'][o.name] @ np.array(o.matrix_world)[2]).min() for o in J['meshes'] if o.name not in J['skipz'])
    J['root'].location.z = -low


# ------------------------------------------------------------------ the house
def house():
    mud = mat('#ecd09a', .95, noise=.16, scale=7, bump=.5); plinth = mat('#8d6b49', .95, noise=.25, scale=9, bump=.8)
    wood = mat('#6d4526', .85, noise=.35, scale=14, bump=.5, grain=(3, 3, .5)); dark = mat('#1d120b', 1)
    clay = mat('#b5562c', .7, noise=.1); X, Y, Z0, H = .60, .52, .12, .70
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
    box(.27, .03, .46, (0, fy, Z0 + .23), dark)
    for x in (-.155, .155): box(.045, .07, .50, (x, fy - .01, Z0 + .25), wood)
    box(.40, .08, .05, (0, fy - .01, Z0 + .50), wood)
    dj = joint(None, (-.13, fy - .02, Z0 + .01)); dj.rotation_euler = (0, 0, R(-38))
    for k in range(5): box(.046, .02, .44, (.026 + k * .049, 0, .22), mat(['#8a5a30', '#7a4d28', '#936236'][k % 3], .8, noise=.2, scale=18, grain=(3, 3, .4)), dj)
    for z in (.09, .34): box(.24, .03, .03, (.125, -.008, z), wood, dj)
    box(.42, .16, .06, (0, fy - .15, .05), mat('#a99a80', .9, noise=.2, scale=12)); box(.36, .10, .05, (0, fy - .08, .10), mat('#b8a98e', .9, noise=.2, scale=12))
    # window in the right-hand wall (+X) with lattice and a propped mat
    fx = X + .002
    box(.03, .22, .19, (fx - .008, -.25, Z0 + .33), dark)
    for y in (-.36, -.14): box(.05, .03, .24, (fx, y, Z0 + .33), wood)
    for z in (.22, .44): box(.05, .26, .03, (fx, -.25, Z0 + z), wood)
    for y in (-.30, -.25, -.20): rod((fx + .012, y, Z0 + .23), (fx + .012, y, Z0 + .43), .008, wood)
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
    b = shot(w, h); c.samples = n
    solid = a[..., 3:] / 255
    sh = np.where(a[..., 3] < 8, b[..., 3] / 255, 0)
    red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3))
    cov = red(solid); rgb = red(a[..., :3] * solid) / np.maximum(cov, 1e-4)
    sc = red(np.where(a[..., 3] < 8, 1., 0.)[..., None])[..., 0]
    shadow = red(sh[..., None])[..., 0] / np.maximum(sc, .01)
    return rgb, cov[..., 0], shadow


def recolour(rgb, colour):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; m = np.maximum(r, b)
    k = (m > 20) & (g < m * .62) & (abs(r - b) < m * .45)
    t = np.array([int(colour[i:i + 2], 16) for i in (1, 3, 5)], np.float32); L = np.minimum(1.05, (m / 255) ** 1.15 * 1.02)[..., None]; q = (g / np.maximum(m, 1))[..., None] * .35
    return np.where(k[..., None], np.clip((t * (1 - q) + 255 * q) * L, 0, 255), rgb)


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


def palette_of(samples, n):
    px = np.concatenate([x[s] for x, s in samples]).astype(np.uint8)
    im = Image.fromarray(px.reshape(1, -1, 3)).quantize(n, method=Image.MEDIANCUT, kmeans=2)
    return np.array(im.getpalette()[:n * 3]).reshape(-1, 3).astype(np.float32)


def sprite(rgb, s, shadow, pal):
    d = ((rgb[:, :, None] - pal[None, None]) ** 2 * np.array([.9, 1.3, .8])).sum(-1)
    out = np.zeros((*s.shape, 4), np.uint8)
    out[(shadow > .25) & ~s] = (12, 16, 10, 105)
    out[s, :3] = pal[d.argmin(-1)][s]; out[s, 3] = 255
    return Image.fromarray(out)


SW, SH, SAX, SAY = 128, 112, 64, 76
DIRS = [1, 2, 3, 4, 5]


def render_dir(d, frames):
    g = scene(SW, SH, SAX, SAY); bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = 1
    J = soldier(); out = {}
    for f in frames:
        apply(J, frame_pose(*FRAMES[f]), d)
        rgb, cov, sh = render_layers(g, SW, SH); rgb, s = crisp(rgb, cov)
        out[str(f)] = np.dstack([rgb, s, sh]).astype(np.float32)
    np.savez_compressed(os.path.join(OUT, '%s.npz' % WHAT), **out)


def assemble():
    """All directions share one palette, so colours never flicker between frames."""
    raw = {}
    for d in DIRS:
        for n in sorted(os.listdir(OUT)):
            if n.startswith('dir%d_' % d):
                z = np.load(os.path.join(OUT, n)); raw.update({(d, int(k)): z[k] for k in z.files})
    raw = {k: (recolour(v[..., :3], '#c8372d'), v[..., 3] > .5, v[..., 4]) for k, v in raw.items()}
    pal = palette_of([v[:2] for v in raw.values()], 48)
    sheet = Image.new('RGBA', (SW * len(FRAMES), SH * len(DIRS)))
    for (d, f), v in raw.items(): sheet.paste(sprite(*v, pal), (f * SW, DIRS.index(d) * SH))
    sheet.save(os.path.join(OUT, 'soldier.png'))


def do_house():
    W, H, AX, AY = 184, 176, 92, 122
    g = scene(W, H, AX, AY); bpy.context.scene.cycles.samples = 40; house()
    rgb, cov, sh = render_layers(g, W, H); rgb, s = crisp(rgb, cov); rgb = recolour(rgb, '#c8372d')
    sprite(rgb, s, sh, palette_of([(rgb, s)], 56)).save(os.path.join(OUT, 'house.png'))


if WHAT.startswith('dir'):   # dir<direction>_<part 0 or 1>, so ten short jobs can run side by side
    part = WHAT[5:]   # or 'end': only the last frames of the fall
    render_dir(int(WHAT[3]), [21, 22, 23, 24] if part == 'end' else list(range(len(FRAMES)))[int(part)::2])
if WHAT == 'sheet': assemble()
if WHAT == 'house': do_house()
if os.path.exists(TMP): os.remove(TMP)
print('done', WHAT)
