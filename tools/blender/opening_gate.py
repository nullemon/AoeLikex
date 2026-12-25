"""Shot 3 of the opening film: the gate of a market town in the morning. The square is empty, and out of the dark passage an elephant steps into the sun, on the beat of the drum.

    CAST=<dir> python3 tools/blender/opening_gate.py move                    works out elephant and pennants once (tools/film/gate25.npz)
    python3 tools/blender/opening_gate.py freeze                            builds the town behind the wall with city.py and keeps it (tools/film/gatetown.blend)
    CAST=<dir> W=1280 SAMPLES=14 python3 tools/blender/opening_gate.py draw <out> 0-5      pictures <out>/gate/0000.png ... (144 in all)

Built after the town gates of Gujarat, Malwa and Bundelkhand: brick under old limewash, a stone foot, a hanging gallery of carved timber, shops against the wall. The town and the fort above it are those of city.py.
The street runs along X, the gate stands at x = 0 and looks towards +X; the sun stands at +Y.
"""
import sys, os, math
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARG = sys.argv[1:]; sys.argv = ['opening_film', 'draw', ARG[1] if len(ARG) > 1 else '.', 'gate', ARG[2] if len(ARG) > 2 else '0']
from opening_film import *
import opening_palace as PA, opening_fort as FO, opening_army as OA
from opening_fort import blocks, noisy, sm, sheet
SECONDS, N = 6., 144
SUN3 = (58., 11.5)                                             # bearing and height of the morning sun
STEP = 2.0                                                    # the moment at which the front foot comes down in the light (12.0 of the film)
TOWER = (1.434, 8.2, 3.4)                                      # the round tower that throws the shadow: middle and radius
ARCH, SPRING = 2.25, 2.95                                     # half the width of the passage, height at which the arch begins
BEAM = (14.1, 7.0)                                           # the gap beside the tower that lets one beam through: its far end, and the floor of the house built over it
LEFT, RIGHT, TOP, DEEP_ = -5.2, 5.2, 10.4, 8.                 # the gatehouse
NX, NY = -5.70, 1.70                                            # how far the near stall stands from the place it had when people filled the street
GALLERY = 6.75                                                # floor of the hanging gallery
BUFF, LIME, BRICK, SANDST = lin('#a88d69'), lin('#c9b48f'), lin('#8d5236'), lin('#a48a68')
WALK3 = Walk(period=2., stride=1.64, t0=-.5, x0=-2.592)
def mend(fn, *swap):
    """The same function with some of its numbers exchanged: opening_elephant.py itself stays as the other scenes need it."""
    import inspect, textwrap, opening_elephant as OE
    q = textwrap.dedent(inspect.getsource(fn))
    for a, b in swap: assert q.count(a) == 1, a; q = q.replace(a, b)
    d = dict(vars(OE)); exec(q, d); return d[fn.__name__]


class Turned(Walk):
    """The heavy walk of opening_elephant.py, the head turned a little to where we stand, so that an eye is seen."""
    def weigh(s): Turned.pose = mend(Walk.pose, ("rot('z', 1.8 * c(1, .33)", "rot('z', -4.5 + 1.8 * c(1, .33)"), ("rot('z', 1.6 * c(1, .40)", "rot('z', -4.5 + 1.6 * c(1, .40)"))
class Calm(Bull):
    """Ears that stand off and open when they like, each by itself: neither keeps step with the legs."""
    def loosen(s): Calm.bones = mend(Bull.bones, ("beat = math.sin(math.pi * min(u / .62, 1)) ** 2; calm = .55 + .45 * math.sin(2 * math.pi * (.09 * t + s.ph[5]))", "beat = s.flap(t, sd); calm = 1."), ("(4 + 32 * beat * calm)", "(30 + 36 * beat * calm)"))
    def flap(s, t, sd):
        if not hasattr(s, 'when'): g = np.random.RandomState(4); a = np.cumsum(g.uniform(1.35, 2.7, 12)) - 7.; s.when = {1: [(q, g.uniform(.5, 1.), g.uniform(1.1, 1.5)) for q in a], -1: [(q + g.uniform(.65, 1.05), g.uniform(.5, 1.), g.uniform(1.1, 1.5)) for q in a]}      # one opens while the other closes
        return sum(h * math.sin(math.pi * (t - q) / l) ** 2 for q, h, l in s.when[sd] if 0 < t - q < l)
WALK4 = Turned(WALK3.T, WALK3.L, t0=WALK3.t0, x0=WALK3.x0, heavy=1.)
def bull3(): return Calm(WALK4, .02, CAST, Dress(), OC.Wind((-.9, -.5, 0), .35, 2))


# ------------------------------------------------------------------ cloth and paint


FACE = (-.50, .50, .55, 3.25)      # the front of head and trunk that the painter covers: y from, to, z from, to
def face_art(path, d=1300):
    """The painted front of the animal: a great flower on the brow, rows of dots, a vine down the trunk. Flowers and leaves only."""
    from PIL import Image, ImageDraw, ImageFilter
    y0, y1, z0, z1 = FACE; S_ = 2; w, h = int((y1 - y0) * d) * S_, int((z1 - z0) * d) * S_; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); D = ImageDraw.Draw(im); g = np.random.RandomState(2); q = lambda y, z: ((y - y0) * d * S_, (z1 - z) * d * S_); poly = lambda P, c: D.polygon([q(*p) for p in P], fill=c); white, red, pink, ochre, blue, green = '#e6ddc6', '#a82c18', '#c05a62', '#d99a26', '#2f6a78', '#3f6e44'
    def dot(y, z, r_, c): r_ *= g.uniform(.88, 1.12); D.ellipse([*q(y - r_, z + r_), *q(y + r_, z - r_)], fill=c)
    def leaf(y, z, a, l, wd, c): u = np.linspace(0, 1, 14); e = wd * np.sin(math.pi * u ** .8); X = np.r_[u * l, (u * l)[::-1]]; Y = np.r_[e, -e[::-1]]; poly([(y + p * math.cos(a) - k * math.sin(a), z + p * math.sin(a) + k * math.cos(a)) for p, k in zip(X, Y)], c)
    def flower(y, z, r_, n, c, c2, ring=True):
        for k in range(n): leaf(y, z, 2 * math.pi * (k + .5) / n, r_ * 1.18, r_ * .20, c2)
        for k in range(n): leaf(y, z, 2 * math.pi * k / n, r_, r_ * .24, c); leaf(y, z, 2 * math.pi * k / n, r_ * .72, r_ * .10, white)
        dot(y, z, r_ * .26, ochre); dot(y, z, r_ * .14, red)
        if ring: [dot(y + r_ * 1.36 * math.cos(b), z + r_ * 1.36 * math.sin(b), r_ * .055, white) for b in np.linspace(0, 6.283, int(n * 3) + 1)[:-1]]
    flower(0, 2.63, .092, 12, red, ochre); [dot(.170 * math.cos(b), 2.63 + .170 * math.sin(b), .0042, (white, ochre)[i % 2]) for i, b in enumerate(np.linspace(0, 6.283, 61)[:-1])]; [leaf(.142 * math.cos(b), 2.63 + .142 * math.sin(b), b, .024, .0065, (blue, green)[i % 2]) for i, b in enumerate(np.linspace(0, 6.283, 25)[:-1])]
    for sd in (1, -1):
        flower(sd * .225, 2.76, .042, 8, pink, green); flower(sd * .262, 2.50, .036, 8, blue, ochre)
        for i, c, r_ in ((0, white, .0050), (1, red, .0040), (2, ochre, .0050)):
            for u in np.linspace(0, 1, 30): dot(sd * (.030 + .020 * i + .27 * u ** 1.0 + .02 * i), 2.33 - .028 * i + .13 * math.sin(u * 2.2) - .06 * u, r_, c)
        for z in np.arange(2.20, .8, -.017): e = .098 - .040 * (2.2 - z) / 1.4; dot(sd * e, z, .0042, white); int((2.2 - z) / .017) % 2 or dot(sd * (e + .015), z, .0036, red)
    for i, z in enumerate(np.arange(2.24, .85, -.068)): k = 1 - .35 * (2.24 - z) / 1.4; [leaf(0, z, R(90 + sd * 52), .060 * k, .013 * k, (green, blue)[i % 2]) for sd in (1, -1)]; i % 2 == 0 and flower(0, z - .034, .025 * k, 6, (pink, red, ochre)[(i // 2) % 3], white, False)
    im = im.resize((w // S_, h // S_), 3).filter(ImageFilter.GaussianBlur(.5)); im.save(path); return path
def tusk(sd):
    """Longer and thinner than those of the war elephant, in one slow curve."""
    c = spline([hp(2.02, .165 * sd, 1.98), hp(2.15, .232 * sd, 1.73), hp(2.33, .298 * sd, 1.47), hp(2.60, .325 * sd, 1.31), hp(2.90, .290 * sd, 1.305), hp(3.16, .205 * sd, 1.44)], 7); n = len(c); return c, .047 * (1 - (np.arange(n) / (n - 1)) ** 2.2 * .88)
def crown(b):
    """The head of an old Asian bull seen from the front: two high domes with a dip between them, full temples and cheeks, loose skin in folds."""
    from scipy.sparse import coo_matrix, diags
    S = b.S = {k: b.S[k] for k in (b.S.files if hasattr(b.S, 'files') else b.S)}; V = np.array(S['V'], float); F = np.asarray(S['faces']); h = np.clip(S['W'][:, b.J.index('head')] * 1.6, 0, 1) * (1 - np.clip(np.asarray(S['trunk'], float), 0, 1)); i = np.r_[F[:, 0], F[:, 1], F[:, 2], F[:, 3]]; j = np.r_[F[:, 1], F[:, 2], F[:, 3], F[:, 0]]; A = coo_matrix((np.ones(2 * len(i)), (np.r_[i, j], np.r_[j, i])), (len(V),) * 2).tocsr(); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; U = V.copy(); m = h * np.clip((V[:, 2] - 2.62) / .20, 0, 1)
    for _ in range(16): U += .5 * m[:, None] * (A @ U - U)
    x, y, z = U.T; e = lambda q, c, w: np.exp(-((q - c) / w) ** 2); top = z[m > .5].max(); up = np.clip((z - 2.60) / max(top - 2.60, .05), 0, 1); up = up * up * (3 - 2 * up)
    dome = e(np.abs(y), .165, .115); dip = e(y, 0, .058); U[:, 2] = z + h * up * (-.012 * dome + .010 * dip); U[:, 0] = x + h * (.016 * dome - .003 * dip) * e(z, top - .16, .16) * (x > 1.75)
    wide = .17 * e(z, 2.68, .26) * e(x, 1.82, .30) + .19 * e(z, 2.16, .22) * e(x, 1.90, .28) - .05 * e(z, 2.36, .06) * e(x, 2.02, .14); U[:, 1] = y * (1 + h * wide)
    q = np.sin(U[:, 0] * 75 + 12 * speck(U, 3.) + 9 * np.abs(U[:, 1])); U[:, 2] -= .0045 * m * np.clip(q - .3, 0, 1); print('crown: highest %.3f, was %.3f; widest cheek %.3f, was %.3f' % (U[m > .5, 2].max(), V[m > .5, 2].max(), np.abs(U[h > .5, 1]).max(), np.abs(V[h > .5, 1]).max())); S['V'] = U.astype(np.asarray(b.S['V']).dtype); e = np.cross(U[F[:, 2]] - U[F[:, 0]], U[F[:, 3]] - U[F[:, 1]]); Q = np.zeros_like(U); [np.add.at(Q, F[:, k], e) for k in range(4)]; Q /= np.linalg.norm(Q, axis=1, keepdims=True) + 1e-12; o = h > 0; Q *= np.sign((Q[~o] * S['N'][~o]).sum()); S['N'] = np.where(o[:, None], Q, S['N']).astype(np.float32); b.skin = type(b.skin)(S['V'], S['W'])
def hairs(b, tk, n=420):
    """Sparse stiff hair on the crown and brow, as old elephants have."""
    V, Q = b.S['V'], b.S['N']; g = np.random.RandomState(8); i = np.flatnonzero((V[:, 2] > 2.70) & (b.S['W'][:, b.J.index('head')] > .8) & (np.abs(V[:, 1]) < .34)); i = g.choice(i, n); P = V[i] + g.normal(size=(n, 3)) * .006; d = Q[i] + g.normal(size=(n, 3)) * .35 + [.25, 0, .1]; d /= np.linalg.norm(d, axis=1, keepdims=True); l = g.uniform(.025, .075, n)[:, None]; w = np.cross(d, g.normal(size=(n, 3))); w *= .0009 / np.linalg.norm(w, axis=1, keepdims=True); bend = np.array((.3, 0, -.25)); A = np.stack([P - w, P + w, P + d * l * .55 + w * .8, P + d * l * .55 - w * .8, P + d * l + bend * l * .35 + w * .3, P + d * l + bend * l * .35 - w * .3], 1); k = np.arange(n)[:, None] * 6; tk.rigid(flat_mesh('crownhair', A.reshape(-1, 3), np.concatenate([k + [0, 1, 2, 3], k + [3, 2, 4, 5]]), plain('crownhair', '#2a211b', .5), smooth=False), 'head')
def paint_face(b, art):
    """Lays the painted front on the hide and draws the creases of the skin deeper."""
    import bpy
    o = next(q for q in bpy.data.objects if q.name.startswith('hide')); a = o.data.attributes.new('front', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(b.S['N'][:, 0] * 1.9 - .35, 0, 1).astype(np.float32)); n = Mat.__new__(Mat); n.m = bpy.data.materials['hide']; n.t = n.m.node_tree; n.N, n.L = n.t.nodes, n.t.links; n.b = next(k for k in n.N if k.type == 'BSDF_PRINCIPLED'); x = n.node('SeparateXYZ', n.attr('rest')).node.outputs; q = n.N.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(art, check_existing=True); q.image.alpha_mode = 'CHANNEL_PACKED'; q.extension = 'CLIP'; q.interpolation = 'Cubic'; n.L.new(n.node('CombineXYZ', n.map(x[1], FACE[0], FACE[1]), n.map(x[2], FACE[2], FACE[3])), q.inputs[0]); r = n.attr('rest'); worn = n.f('MULTIPLY', n.f('MULTIPLY', q.outputs[1], n.f('MULTIPLY', n.attr('front', False), n.attr('head', False))), n.map(n.noise(r, 24., 5, .7), .32, .48, .35, .96)); base = n.b.inputs['Base Color'].links[0].from_socket
    crease = n.map(n.cracks(n.v('MULTIPLY', n.v('ADD', r, n.v('SCALE', n.noise(r, 7., 3, out=1), .10)), (1., 1., 2.1)), 11.), 0, .10, .34, 1., 'SMOOTHSTEP'); ring = n.map(n.cracks(n.v('MULTIPLY', n.v('ADD', r, n.v('SCALE', n.noise(r, 5., 3, out=1), .09)), (1., 1., 3.6)), 7.5), 0, .085, 0., 1., 'SMOOTHSTEP'); low = n.map(n.node('SeparateXYZ', r).node.outputs[2], 1.7, 2.3, .74, .16); ring = n.f('SUBTRACT', 1., n.f('MULTIPLY', n.f('SUBTRACT', 1., ring), low)); base = n.v('SCALE', n.mix(.45, base, '#4a4746'), n.f('MULTIPLY', n.f('MULTIPLY', crease, ring), n.map(n.noise(r, 3.1, 5, .65), .35, .65, .42, .66))); n.L.new(n.mix(worn, base, q.outputs[0]), n.b.inputs['Base Color'])
    for k in n.N:
        if k.type == 'BUMP': k.inputs['Distance'].default_value *= 2.6; k.inputs['Strength'].default_value = 1.
    # less dust than in the field; bare pink skin only at the tip of the trunk and the rims of the ears
    tr = np.asarray(b.S['trunk'], float); z = np.asarray(b.S['V'])[:, 2]; get = lambda o, k: (lambda v: (o.data.attributes[k].data.foreach_get('value', v), v)[1])(np.zeros(len(o.data.vertices), np.float32)); put = lambda o, k, v: o.data.attributes[k].data.foreach_set('value', np.asarray(v, np.float32)); put(o, 'dust', .30 * get(o, 'dust')); put(o, 'pale', np.clip(tr * sm(1.05, .62, z), 0, 1) * .8)
    e = bpy.data.materials['ear']; n = Mat.__new__(Mat); n.m = e; n.t = e.node_tree; n.N, n.L = n.t.nodes, n.t.links; n.b = next(k for k in n.N if k.type == 'BSDF_PRINCIPLED'); c = n.b.inputs['Base Color'].links[0].from_socket; n.L.new(n.v('SCALE', c, n.map(n.attr('edge', False), .62, .97, .42, .95, 'SMOOTHSTEP')), n.b.inputs['Base Color'])
    for q in n.N:
        if q.type == 'BSDF_TRANSLUCENT': n.L.new(n.v('SCALE', q.inputs['Color'].links[0].from_socket, .62), q.inputs['Color'])
    # eyes a little larger and turned forwards in their lids, so that they are seen from the front
    own = lambda k: [q for q in bpy.data.objects if q.name.split('.')[0] == k]; pts = lambda q: np.array([v.co[:] for v in q.data.vertices])
    for q in own('eye'):
        c = pts(q).mean(0); sd = np.sign(c[1]); a = -sd * R(30); T = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1))); out = T @ (0, sd, 0)
        for k in ('eye', 'lids', 'lashes'):
            for o_ in own(k):
                P = pts(o_)
                if np.sign(P[:, 1].mean()) != sd: continue
                w = np.ones(len(P)) if k != 'lids' else (1 - np.repeat(np.linspace(0, 1, 26), 72)) ** 1.3; P = P + w[:, None] * ((P - c) * 1.28 @ T.T + c + out * .016 - P); o_.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); o_.data.update()
    # they look ahead and hold a wet point of light, which falls on nothing else
    c = bpy.data.collections.new('eyes'); l = bpy.data.lights.new('wet', 'POINT'); l.energy, l.shadow_soft_size, l.color = 260., .16, (1., .93, .82); h = bpy.data.objects.new('wet', l); bpy.context.scene.collection.objects.link(h); h.location = (9.5, -3.4, 3.7); h.light_linking.receiver_collection = c; h.visible_volume_scatter = False
    for q in [q for q in bpy.data.objects if q.name.split('.')[0] == 'eye']:
        c.objects.link(q); P = np.zeros(3 * len(q.data.vertices), np.float32); q.data.attributes['rest'].data.foreach_get('vector', P); P = P.reshape(-1, 3); sd = np.sign(P[:, 1].mean()) if abs(P[:, 1].mean()) > .05 else np.sign(np.array([v.co[1] for v in q.data.vertices]).mean()); P = P - P.mean(0); d = np.array((.52, sd * .85, -.08)); put(q, 'ir', np.arccos(np.clip(P @ (d / np.linalg.norm(d)) / .043, -1, 1)))


# ------------------------------------------------------------------ where the elephant is; pots and baskets


def head_of(t): return np.array((WALK3.x0 + WALK3.v * (t - WALK3.t0) + 1.9, 0., 2.5))


def lathe(prof, seg=30):
    r, z = np.array([(b, a) for a, b in prof], float).T; a = np.arange(seg) * 2 * math.pi / seg; P = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), z[:, None] + 0 * a], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(r) - 1), np.arange(seg), indexing='ij'); q = (j + 1) % seg; return P, np.stack([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j], -1).reshape(-1, 4)
def basket(T, where, r=.24, h=.17, fill='#c98a1e', heap=.10, seed=0, fruit=0., x=0, y=0, z=0):
    g = np.random.RandomState(seed); a = np.linspace(0, 2 * math.pi, 41)
    for k in range(int(h / .022)): q = k / (h / .022); rr = r * (.72 + .28 * q ** .7); T.add('coil', *OA.tube(np.stack([rr * np.cos(a) + x, rr * np.sin(a) + y, .012 + .022 * k + .004 * np.sin(a * 20 + math.pi * k) + z], 1), .0135, 6), 'rope', '#a58a56', where, dust=.05)
    V, F = lathe([(.02, .001), (.02, r * .72)]); T.add('floor', V + [x, y, z], F, 'rope', '#8a7040', where)
    if fruit:
        n = int(2.2 * (r / fruit) ** 2)
        for i in range(n): b = g.uniform(0, 6.28); d = math.sqrt(g.rand()) * (r - fruit * .8); u, f = ball((0, 0, 0), fruit * g.uniform(.88, 1.08), 12); T.add('fruit', u + [d * math.cos(b) + x, d * math.sin(b) + y, h * .75 + heap * (1 - (d / r) ** 2) * g.uniform(.6, 1.1) + z], f, 'leather', fill if isinstance(fill, str) else fill[g.randint(len(fill))], where, dust=.03)
    else: q = np.linspace(0, 1, 12); V, F = lathe([(h * .82 + heap * (1 - e) ** 1.0 * (1 - .15 * e), max(e * r * .97, .001)) for e in q[::-1]], 30); T.add('heap', V + [x, y, z], F, 'cloth', fill, where, dust=.02)


def fine(P, n=70):
    """A drawn outline made round: many points along the same curve."""
    from scipy.interpolate import PchipInterpolator as Pc
    P = np.array(P, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return [tuple(q) for q in Pc(l, P)(np.linspace(0, l[-1], n))]


# ------------------------------------------------------------------ on the elephant's back


class Closed(OA.Howdah):
    """The seat with nobody to be seen: slender posts, a domed cloth roof with a fringe, curtains drawn on all sides. Roof and curtains hang on the seat and follow it late."""
    TOPZ, OUT_ = 1.08, .040
    def __init__(s, rec, J_):
        super().__init__(rec, J_, 0); T = s.T; gone = {'shield', 'rim', 'boss', 'bowl', 'skin', 'lace', 'shaft', 'blade', 'tuft', 'stick', 'ankus', 'hook'}; T.p = [q for q in T.p if q[0]['name'] not in gone]; s.shp, s.men, s.mah = {}, [], None; X, Y, H = .74, .50, s.TOPZ; gold, red = lin('#c4953c'), lin('#7e1f18')
        for sx in (1, -1):
            for sy in (1, -1): P, F = OA.turned([(.40, .017), (.44, .024), (.47, .017), (.80, .015), (.84, .021), (.88, .015), (H, .014)], 14); T.add('post', P + [sx * X, sy * Y, 0], F, 'brass', '#a07a35', 'seat', dust=.08)
        for a, b in (((-X, -Y), (X, -Y)), ((-X, Y), (X, Y)), ((-X, -Y), (-X, Y)), ((X, -Y), (X, Y))): T.add('toprail', *OA.tube([(*a, H), (*b, H)], [.013, .013], 8), 'brass', '#a07a35', 'seat')
        for k, (n, L) in enumerate((((0, 1), 2 * X), ((0, -1), 2 * X), ((1, 0), 2 * Y), ((-1, 0), 2 * Y))):      # a lining behind the curtains: nothing shines through
            u, v = np.meshgrid(np.linspace(-L / 2, L / 2, 12), np.linspace(0, 1, 12), indexing='ij'); V = np.stack([n[0] * (X + .008) - n[1] * u, n[1] * (Y + .008) + n[0] * u, H - (H - .02) * v], -1); T.add('lining', V.reshape(-1, 3), OC.grid_faces(12, 12), 'cloth', '#4a1612', 'seat')
        # curtains: one strip per side, pleats that open towards the hem, a woven border and small flowers
        s.cur = []; c = .010; g = np.random.RandomState(6)
        for k, (n, L) in enumerate((((0, 1), 2 * X + .10), ((0, -1), 2 * X + .10), ((1, 0), 2 * Y + .10), ((-1, 0), 2 * Y + .10))):
            nu, nv = int(L * 1.0 / c), int(1.42 / .014); u, v = np.meshgrid(np.linspace(-L / 2, L / 2, nu), np.linspace(0, 1, nv), indexing='ij'); m = 13 if L > 1.3 else 9; wob = .25 * np.sin(u * 5 + k) + .12 * np.sin(u * 11 + 2 * k); ph = 2 * math.pi * m * (u / L) + 1.4 * wob + .5 * np.sin(3 * v + 3 * u); deep = (.007 + .011 * v ** .7) * (1 + .4 * np.sin(u * 7 + k)); f = deep * np.sin(ph) + .3 * deep * np.sin(2 * ph + 1); f = f + .012 * v; hem = .010 * np.sin(ph + .6) * v
            z = H - .005 - (H + .10) * v + hem; o = s.OUT_ + f; n_, e_ = V3(*n, 0), V3(-n[1], n[0], 0); base = V3(n[0] * X, n[1] * Y, 0); V = base + n_ * o[..., None] + e_ * u[..., None] + V3(0, 0, 1) * z[..., None]
            q = np.arange(nu) / nu * L * 1.35; low = (H + .10) * (1 - v); C = np.repeat(lin('#8c2a1f')[None], nu * nv, 0).reshape(nu, nv, 3) * (1 + .10 * np.sin(ph))[..., None]; a, b_ = np.meshgrid(q, np.linspace(0, H + .10, nv), indexing='ij'); ro = np.floor(b_ / .115); dx = (a + .055 * (ro % 2)) % .11 - .055; dz = b_ % .115 - .0575; fl = np.hypot(dx, dz) < .021 * (1 + .25 * np.cos(5 * np.arctan2(dz, dx))); C[fl] = lin('#c79a45') * .9
            for lo, hi, co in ((0, .016, gold), (.016, .075, lin('#22424a')), (.075, .092, gold)): C[(low >= lo) & (low < hi)] = co
            C[(low > .030) & (low < .060) & (np.sin(q * 90)[:, None] > .1)] = gold; mid = np.abs(u) < .028; C[mid & (np.abs(u) > .006)] = gold * .9; T.add('curtain', V.reshape(-1, 3), OC.grid_faces(nu, nv), 'drawn', '#8c2a1f', 'seat', dust=.05); T.p[-1][0]['col'][:] = C.reshape(-1, 3); s.cur.append((len(T.p) - 1, n_, v.ravel(), u.ravel(), k))
        # the roof
        n, m = 193, 26; a = np.linspace(0, 2 * math.pi, n); q = np.linspace(0, 1, m); A, Q = np.meshgrid(a, q); R0 = lambda A: ((np.abs(np.cos(A)) / .90) ** 3.4 + (np.abs(np.sin(A)) / .66) ** 3.4) ** (-1 / 3.4); rib = np.abs(np.sin(A * 4)) ** .8; h = lambda Q: .70 * (1 - Q ** 2.1) * (1 - .34 * np.sin(np.pi * np.clip(Q * 1.7, 0, 1)) * (1 - Q)); rr = R0(A) * Q * (1 - .030 * rib * Q); P = np.stack([rr * np.cos(A), rr * np.sin(A), H + .035 + h(Q) - .030 * rib * np.sin(np.pi * np.clip(Q, 0, 1))], -1); i = np.arange(n * m).reshape(m, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        T.add('canopy', P.reshape(-1, 3), F, 'shade', '#d8c39a', 'roof', dust=.05); co = T.p[-1][0]['col'].reshape(m, n, 3); co[(np.abs(np.sin(A * 4)) < .10) & (Q > .1)] = red; co[(Q > .80) & (Q < .84)] = gold * .9; co[(Q >= .84) & (Q < .93)] = red; co[Q >= .93] = gold * .9
        e = P[-1]; d = np.linspace(0, 1, 9); sc = np.abs(np.sin(a * 16)); V = e[None] * np.array([1, 1, 1.]) + (np.stack([0 * d, 0 * d, -d], 1)[:, None] * (.105 + .045 * sc)[None, :, None]); V[..., :2] *= (1 + .012 * np.sin(a * 48)[None] * d[:, None])[..., None]; i = np.arange(n * 9).reshape(9, n); T.add('valance', V.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), 'shade', '#7e1f18', 'roof', dust=.04); T.p[-1][0]['col'].reshape(9, n, 3)[7:] = gold
        for j in range(32):
            w = (j + .5) * math.pi / 16; p = V3(R0(w) * math.cos(w) * .985, R0(w) * math.sin(w) * .985, H + .035 - .150); T.add('tassel', *OA.tube([p + [0, 0, .012], p, p - [0, 0, .012], p - [0, 0, .020], p - [0, 0, .062]], [.003, .010, .010, .006, .013], 9), 'hair', '#c4953c', 'roof')
        T.add('finial', *(lambda P: (P[0] + [0, 0, H + .70], P[1]))(OA.turned([(0, .055), (.018, .060), (.03, .030), (.05, .022), (.085, .046), (.12, .030), (.14, .012), (.165, .018), (.185, .010), (.235, .001)], 20)), 'brass', '#b08a3c', 'roof', dust=.04); s.hang()
    def static(s): return s.T.static()
    def hang(s):
        """How far curtains and roof lag behind the seat: a pendulum under the moving roof, worked out for the whole scene."""
        top = np.array([OA.put(M, V3(0, 0, s.TOPZ)) for M in s.M]); acc = np.gradient(np.gradient(top, 1 / FPS, axis=0), 1 / FPS, axis=0); acc[:3] = acc[3]; acc[-3:] = acc[-4]; s.p, s.r = np.zeros((len(top), 2)), np.zeros((len(top), 2)); w = 3.6; p, v = np.zeros(2), np.zeros(2)
        for _ in range(2):      # the first round only brings it into swing
            for k in range(len(top)):
                for i in range(8): h = 1 / FPS / 8; v += h * (-w * w * p - 2 * .22 * w * v - .55 * acc[k, :2] / .9); p = p + v * h
                s.p[k] = np.clip(p, -.20, .20)
        tilt = np.array([(M[0, 2], M[1, 2]) for M in s.M]); j = lambda q: np.maximum(np.arange(len(tilt)) - q, 0); s.tilt = tilt; s.r = (tilt[j(3)] - tilt) * 1.1
    def at(s, k):
        S = s.M[k]; t = k / FPS; rx, ry = s.r[k]; roof = np.eye(4); roof[0, 2], roof[1, 2] = rx, ry; roof[0, 3], roof[1, 3] = -rx * s.TOPZ, -ry * s.TOPZ; out = s.T.at(dict(seat=S, roof=S @ roof)); d = s.p[k] - s.tilt[k]
        for i, n, v, u, q in s.cur:      # a curtain cannot swing inwards through the rail
            V = s.T.p[i][1]; go = float(n[:2] @ d) * 1.35; side = d - n[:2] * (n[:2] @ d); f = np.where(go > 0, go * v, go * .10 * np.sin(np.pi * v)); wv = .012 * v ** .8 * (np.sin(5.3 * u - 3.9 * t + 2 * q + 2 * v) + .6 * np.sin(9.1 * u + 5.7 * t + q)); W = V + n * (f + np.where(V[:, 2] < .46, np.abs(wv), wv))[:, None]; W[:, :2] += side[None] * (.9 * v)[:, None]; out[i] = OA.put(S, W)
        return out


# ------------------------------------------------------------------ stuffs
def shade(M):
    """Thin cloth that lets the light through."""
    m = Mat('shade'); c = m.col('c'); m.set(Base_Color=c, Roughness=.85); tr = m.node('BsdfTranslucent', m.mix(1., c, '#ffe6bb', 'MULTIPLY')); q = m.N.new('ShaderNodeMixShader'); q.inputs[0].default_value = .5; m.L.new(m.b.outputs[0], q.inputs[1]); m.L.new(tr, q.inputs[2]); m.L.new(q.outputs[0], m.o.inputs[0]); M['shade'] = m.m
    m = Mat('drawn'); c, rs = m.col('c'), m.attr('rest'); wv = m.noise(m.v('MULTIPLY', rs, (260., 260., 420.)), 1., 3, .6); m.set(Base_Color=m.v('SCALE', c, m.map(wv, .35, .65, .50, .68)), Roughness=.88, Specular_IOR_Level=.2, Normal=m.bump(wv, .0008, .8)); M['drawn'] = m.m      # heavier cloth, no light through it
def woven(M):
    """Country cloth: thick threads, fine stripes of a lighter yarn, a little irregular."""
    m = Mat('woven'); c, rs = m.col('c'), m.attr('rest'); x = m.node('SeparateXYZ', m.v('ADD', rs, m.v('SCALE', m.noise(rs, 7., 3, out=1), .012))).node.outputs; an = m.f('MULTIPLY', m.f('ARCTAN2', x[1], x[0]), 15.); u = m.f('ABSOLUTE', m.f('SUBTRACT', m.f('FRACT', an), .5)); st = m.f('ADD', m.map(u, .035, .06, 1., 0.), m.f('MULTIPLY', m.map(m.f('ABSOLUTE', m.f('SUBTRACT', u, .15)), .012, .025, 1., 0.), .6)); wa, wb = m.noise(m.v('MULTIPLY', rs, (330., 330., 10.)), 1., 3, .6), m.noise(m.v('MULTIPLY', rs, (22., 22., 390.)), 1., 3, .6); wv = m.f('ADD', m.f('MULTIPLY', wa, .5), m.f('MULTIPLY', wb, .5)); dye = m.noise(rs, 5., 5, .65); base = m.v('SCALE', c, m.f('MULTIPLY', m.map(wv, .38, .62, .80, 1.15), m.map(dye, .3, .7, .82, 1.12))); base = m.mix(m.f('MULTIPLY', st, m.map(m.noise(rs, 9., 4, .7), .38, .62, .05, .34)), base, '#b8a07c'); m.set(Base_Color=base, Roughness=.92, Sheen_Weight=.22, Sheen_Roughness=.4, Normal=m.bump(wv, .0011, 1.)); M['woven'] = m.m
def linen(M):
    """Everyday cotton: finer than the soldiers' cloth, it is seen from near."""
    m = Mat('linen'); c, rs = m.col('c'), m.attr('rest'); h1, h2, h3 = m.noise(m.v('MULTIPLY', rs, (1., 1., .45)), 9., 4, .5, .6), m.noise(rs, 420., 2, .5), m.noise(rs, 5., 5, .65); wa, wb = m.noise(m.v('MULTIPLY', rs, (620., 620., 16.)), 1., 3, .6), m.noise(m.v('MULTIPLY', rs, (40., 40., 760.)), 1., 3, .6); m.set(Base_Color=m.v('SCALE', c, m.f('MULTIPLY', m.map(h1, .3, .7, .84, 1.10), m.map(m.f('ADD', m.f('MULTIPLY', wa, .5), m.f('MULTIPLY', wb, .5)), .36, .64, .89, 1.08))), Roughness=.9, Sheen_Weight=.16, Sheen_Roughness=.4, Normal=m.bump(m.f('ADD', m.f('MULTIPLY', h1, .012), m.f('ADD', m.f('MULTIPLY', h2, .0006), m.f('MULTIPLY', m.f('ADD', wa, wb), .0009))), 1., .9)); M['cloth'] = m.m; woven(M); [(setattr(q.inputs['Roughness'], 'default_value', .40), setattr(q.inputs['Specular IOR Level'], 'default_value', .5)) for q in M['skin'].node_tree.nodes if q.type == 'BSDF_PRINCIPLED']
def wallstuff(name='limewall'):
    """Brick under old limewash. c: colour of the wash or stone; b: 1 where the brick lies bare; at: metres along and up."""
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); bare = n.attr('b', False); f = n.noise(p, 2.4, 8, .66); g = n.noise(p, 26., 6, .64); run = n.noise(n.v('MULTIPLY', p, (4.5, 4.5, .30)), 1., 5, .64)
    b = n.node('TexBrick', n.v('ADD', n.attr('at'), n.v('SCALE', n.noise(p, 1.4, 3, out=1), .022))); q = b.node; [n.put(v, q.inputs[k]) for k, v in dict(Color1=(.0, .0, .0), Color2=(1., 1., 1.), Mortar=(.5, .5, .5), Scale=1.).items()]; q.inputs['Brick Width'].default_value = .235; q.inputs['Row Height'].default_value = .068; q.inputs['Mortar Size'].default_value = .0075; q.inputs['Mortar Smooth'].default_value = .4; one = n.node('RGBToBW', b); br = n.mix(one, '#74493a', '#9b6c50'); br = n.v('SCALE', br, n.map(g, .3, .7, .70, 1.2)); br = n.mix(q.outputs[1], br, '#a08e72')
    mask = n.map(n.f('ADD', bare, n.f('MULTIPLY', n.f('SUBTRACT', g, .5), .55)), .42, .56, kind='SMOOTHSTEP'); wash = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .28, .72, .74, 1.14), n.map(g, .3, .7, .90, 1.07))); wash = n.mix(n.map(run, .52, .72, 0, .42), wash, '#5d4c3a'); base = n.mix(mask, wash, br)
    h = n.f('ADD', n.f('ADD', n.f('MULTIPLY', f, .012), n.f('MULTIPLY', g, .004)), n.f('MULTIPLY', mask, n.f('SUBTRACT', n.f('MULTIPLY', n.f('SUBTRACT', 1., q.outputs[1]), .009), .022))); return n.set(Base_Color=base, Roughness=.93, Specular_IOR_Level=.25, Normal=n.bump(h, 1., 1.))
def stone(name='worn', rough=.80, fine=1., damp=False):
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); f = n.noise(p, 3., 8, .66); g = n.noise(p, 34., 5, .62); sp = n.noise(p, 170., 2, .5); w = n.attr('water', False); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .28, .72, .72, 1.18), n.map(g, .3, .7, .84, 1.12))); base = n.mix(n.f('MULTIPLY', w, n.map(g, .36, .60, .75, 1.)), base, n.mix(n.map(sp, .4, .6), '#a68a64', '#b99e78')); ro = n.map(f, .3, .7, rough - .16, rough + .10)
    if damp: base = n.v('SCALE', base, n.f('MULTIPLY', n.map(n.noise(p, 78., 4, .7), .34, .66, .52, 1.42), n.map(n.noise(p, 260., 2, .6), .35, .65, .84, 1.12))); wt = n.map(n.f('ADD', n.attr('b', False), n.f('MULTIPLY', n.f('SUBTRACT', g, .5), .5)), .35, .75, kind='SMOOTHSTEP'); base = n.mix(wt, base, n.v('SCALE', base, .42)); ro = n.f('ADD', n.f('MULTIPLY', ro, n.f('SUBTRACT', 1., n.f('MULTIPLY', wt, .75))), .04)      # splashed water, half dried
    return n.set(Base_Color=base, Roughness=ro, Specular_IOR_Level=.4, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', f, .012 * fine), n.f('ADD', n.f('MULTIPLY', g, .0045 * fine), n.f('MULTIPLY', sp, .0012))), 1., .9))
def timber(name, along):
    n = Mat(name); p = n.node('NewGeometry', out=0); k = [26.] * 3; k['xyz'.index(along)] = 1.6; w = n.v('ADD', p, n.v('SCALE', n.noise(p, 1.6, 3, out=1), .05)); g = n.noise(n.v('MULTIPLY', w, tuple(k)), 1., 6, .66); f = n.noise(p, 2.2, 5, .6); c = n.v('SCALE', n.col('c'), n.f('MULTIPLY', n.map(g, .28, .72, .50, 1.30), n.map(f, .3, .7, .78, 1.15))); return n.set(Base_Color=n.mix(n.map(f, .52, .75, 0, .35), c, '#8d7a62'), Roughness=n.map(g, .3, .7, .55, .85), Normal=n.bump(g, .006, 1.))
def cotton(name, a, b, stripes=0., border=None):
    """Awning and hangings: woven, bleached by the sun, light comes through. at: metres across and along."""
    n = Mat(name); r = n.attr('at'); x = n.node('SeparateXYZ', r).node.outputs; w = n.noise(n.v('MULTIPLY', r, (240., 30., 1.)), 1., 2, .5); f = n.noise(r, 2.6, 6, .68); c = a
    if stripes: s_ = n.f('FRACT', n.f('MULTIPLY', x[0], 1 / stripes)); m = n.f('MULTIPLY', n.map(s_, .02, .05), n.map(s_, .47, .50, 1., 0.)); th = n.f('MULTIPLY', n.map(s_, .60, .615), n.map(s_, .645, .66, 1., 0.)); c = n.mix(n.f('MAXIMUM', m, th), a, b)
    c = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .3, .7, .74, 1.12), n.map(w, .3, .7, .9, 1.08))) if not isinstance(c, str) else n.mix(n.map(f, .3, .7), tuple(lin(a) * .72), tuple(lin(a) * 1.12)); c = n.mix(n.map(f, .56, .78, 0, .40), c, '#8f7c60'); tr = n.node('BsdfTranslucent', n.mix(1., c, '#ffe2b0', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.9, Sheen_Weight=.12); q = n.N.new('ShaderNodeMixShader'); q.inputs[0].default_value = .42; n.L.new(n.b.outputs[0], q.inputs[1]); n.L.new(tr, q.inputs[2]); n.L.new(q.outputs[0], n.o.inputs[0]); return n.m


# ------------------------------------------------------------------ the gate
def arch_d(U, V, w=ARCH, k=.62): return np.where(V < SPRING, np.abs(U) - w, np.hypot(np.abs(U) + w * k, V - SPRING) - w * (1 + k))
def bands(d, *q): return sum(PA.band(d, a, w, .008) for a, w in q)


def front(m, ms):
    """The face of the gatehouse: stone foot, limewashed brick, a carved stone frame round the pointed arch, niches, a cornice with battlements."""
    cell = .022; u = np.arange(LEFT, RIGHT + 1e-6, cell); v = np.arange(0, TOP + 1.3, cell); U, V = np.meshgrid(u, v); d = arch_d(U, V); pt = PA.petals(U + .3, 1.18); mer = TOP + 1.15 * (1 - .75 * np.clip(pt * 1.25 - .22, 0, 1) ** 2.2) * np.clip((.90 - pt) / .10, 0, 1); d = np.minimum(d, (mer - V) * .8)
    fr = np.maximum(np.abs(U) - 3.30, V - 6.60); inside = (fr < 0); fram = bands(-fr, (.03, .07), (.34, .05)); a = arch_d(U, V); ring = bands(a, (.05, .06), (.42, .05)); vou = (a > .11) & (a < .42); s_ = np.where(V > SPRING, np.arctan2(V - SPRING, np.abs(U) + ARCH * .62) * ARCH * 1.62, V - SPRING); joint = np.minimum((s_ / .33) % 1, 1 - (s_ / .33) % 1) * .33; own = np.sin(np.floor(s_ / .33) * 12.9 + np.sign(U)) * .5 + .5
    lat = (-fr > .10) & (-fr < .34); t_ = np.where(np.abs(U) > 3.30 - .34, V, U); lz = np.abs(((t_ / .24) % 1) - .5) * 2; w_ = np.where(np.abs(U) > 3.30 - .34, np.abs(np.abs(U) - 3.30 + .22), np.abs(V - 6.60 + .22)) / .12; flower = sm(.16, .05, np.abs(np.hypot((lz - .0) * .12 / .12, w_) - .72)) + sm(.42, .30, np.hypot(lz, w_)); flower = flower * lat; q8 = np.abs(((t_ / .24 + .5) % 1) - .5) * 2; flower += sm(.30, .2, np.hypot(q8, w_)) * lat
    out = .10 * inside + .05 * np.clip(fram + ring, 0, 1) + .035 * np.clip(flower, 0, 1) - .02 * lat + vou * (.055 * (1 - np.exp(-joint / .014)) + .02 * own - .02)
    sq_ = np.maximum(np.abs(np.abs(U) - 2.45), np.abs(V - 5.72)); ro = bands(sq_ - .30, (.0, .05)) + sm(.13, .11, np.abs(np.abs(U) - 2.45) + np.abs(V - 5.72)); out += .04 * np.clip(ro, 0, 1) * inside      # plain sunk panels in the corners over the arch
    foot = V < 1.62 + .0 * U; dj, A = blocks(U + 40, V, .72, .40, 11, .016, .3); sq = 1 - np.exp(-np.maximum(dj, 0) / .018); stone_ = (foot & ~vou) | inside; big = noisy(U, V, 1.6, 3, 4); mid = noisy(U, V, .35, 5, 3); out += foot * (.12 + .035 * sq + .03 * (A[..., 2] - .5)) * (~inside) + .010 * mid + .014 * (inside & ~vou & ~lat) * sq
    nic = np.full(U.shape, 9.)
    for y, z, w, h in ((-4.25, 2.35, .42, 1.30),): nic = np.minimum(nic, PA.cusped(U - y, V - z, w, h, h * .55, 7))
    out += -.22 * sm(.02, -.02, nic) + .05 * bands(nic, (.06, .06)); line = PA.band(V, 1.62, .10) * ~inside + PA.band(V, 9.35, .09) + PA.band(V, 9.62, .06) + PA.band(V, TOP - .1, .10); dent = PA.band(V, 9.44, .18) * (np.abs((U / .22) % 1 - .5) < .27); out += .09 * np.clip(line, 0, 1) + .07 * dent
    lime = LIME * (.92 + .22 * noisy(U, V, 2.6, 12, 4))[..., None] * np.array((1.0, .985, .95)); c = np.where(stone_[..., None], (SANDST * (.80 + .42 * A[..., :1]) * (1 + (A[..., 1:2] - .5) * [.06, .10, .16])) * (.45 + .55 * sq[..., None]), lime); st = SANDST * 1.12 * (1 + .2 * noisy(U, V, .4, 9, 3))[..., None]; carve = np.clip(fram + ring + flower + ro * inside + line + dent, 0, 1)[..., None]; c = c * (1 - carve) + st * carve; c = np.where(vou[..., None], SANDST * (.86 + .34 * own[..., None]) * (.40 + .60 * (1 - np.exp(-joint / .016)))[..., None], c); c = c * (1 - .45 * (lat * (1 - np.clip(flower, 0, 1))))[..., None]
    c = c * (1 - .38 * np.exp(-((V - 9.2) / .5) ** 2) - .25 * np.exp(-((V - 6.5) / .45) ** 2) * ~inside)[..., None] * (1 - .30 * sm(1.0, 0, V))[..., None]; bare = np.where(stone_ | (carve[..., 0] > .3), 0., np.clip(.40 + 1.15 * big + .45 * mid + .42 * sm(3.4, 1.6, V) + .30 * sm(9.0, 9.4, V) + .25 * np.exp(-((U - LEFT) / .5) ** 2) - .06, 0, 1))
    pl = lambda U, V, t: np.stack([t, U, V], -1); o = PA.pierced('gatefront', U, V, d, out, np.clip(c, 0, 1), pl, .9, m); extra(o, lambda P: (np.stack([P[:, 1] + 30, P[:, 2], 0 * P[:, 0]], 1), pick2(P, U, V, bare)))
def pick2(P, U, V, A): i = np.clip(np.round((P[:, 2] - V[0, 0]) / (V[1, 0] - V[0, 0])).astype(int), 0, A.shape[0] - 1); j = np.clip(np.round((P[:, 1] - U[0, 0]) / (U[0, 1] - U[0, 0])).astype(int), 0, A.shape[1] - 1); return A[i, j]
def extra(o, f):
    me = o.data; P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); at, b = f(P.reshape(-1, 3)); me.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', at.astype(np.float32).ravel()); me.attributes.new('b', 'FLOAT', 'POINT').data.foreach_set('value', b.astype(np.float32).ravel())
def plate(name, P, U, V, C, bare, m, flip=False):
    """A curved or flat wall as a net of points."""
    ny, nx = U.shape; i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); return flat_mesh(name, P, F[:, ::-1] if flip else F, m, dict(at=np.stack([U, V, 0 * U], -1).reshape(-1, 3), b=bare.ravel()), dict(c=np.clip(C, 0, 1).reshape(-1, 3)))


def body(m, ms):
    """What is behind the face: the passage with its vault, the sides, and the round tower."""
    an = np.linspace(0, math.acos(.62 / 1.62), 60); py = np.r_[np.full(50, ARCH), ARCH * (1.62 * np.cos(an) - .62)[1:]]; pz = np.r_[np.linspace(0, SPRING, 50), SPRING + ARCH * 1.62 * np.sin(an)[1:]]; py, pz = np.r_[py, -py[-2::-1]], np.r_[pz, pz[-2::-1]]; l = np.r_[0, np.cumsum(np.hypot(np.diff(py), np.diff(pz)))]; q = np.arange(0, l[-1] + .01, .028); py, pz = np.interp(q, l, py), np.interp(q, l, pz); ny, nz = -np.gradient(pz, q), np.gradient(py, q); e = np.hypot(ny, nz); ny, nz = ny / e, nz / e; x = np.arange(-DEEP_, -.84, .03); X, Q = np.meshgrid(x, q); dj, A = blocks(X + 20, Q + 9, .62, .30, 21, .012, .25); sq = 1 - np.exp(-np.maximum(dj, 0) / .016); k = .022 * sq + .016 * (A[..., 2] - .5) + .008 * noisy(X, Q, .4, 3, 3); c = SANDST * .8 * (.7 + .5 * A[..., :1]) * (.35 + .65 * sq[..., None]); plate('vault', np.stack([X, py[:, None] + ny[:, None] * k, pz[:, None] + nz[:, None] * k], -1), X, Q, c, 0 * X, m, True); top = SPRING + ARCH * math.sqrt(1.62 ** 2 - .62 ** 2)
    B = lambda x0, x1, y0, y1, z0, z1, c: (x0, x1, y0, y1, z0, z1, c); PA.boxes('mass', [B(-DEEP_, -.05, LEFT, -ARCH - .02, 0, TOP - .4, LIME * .8), B(-DEEP_, -.05, ARCH + .02, RIGHT, 0, TOP - .4, LIME * .8), B(-DEEP_, -.05, LEFT, RIGHT, top + .05, TOP - .4, LIME * .8), B(-16., -2.4, 5.3, 12.5, 0, 11.5, LIME * .7), B(-DEEP_ - .5, -DEEP_, -3., 3., 0, 8., SANDST * .5), B(BEAM[0], 34., 8.3, 12., 0, 13., LIME * .7), B(2., BEAM[0] + .1, 8.3, 12., BEAM[1], 13., LIME * .7)], ms)
    u, v = np.arange(-DEEP_, .13, .03), np.arange(0, TOP, .03); U, V = np.meshgrid(u, v); big = noisy(U, V, 1.5, 33, 4); foot = V < 1.62; dj, A = blocks(U + 9, V, .72, .40, 12, .016, .3); sq = 1 - np.exp(-np.maximum(dj, 0) / .018); c = np.where(foot[..., None], SANDST * (.8 + .4 * A[..., :1]) * (.45 + .55 * sq[..., None]), LIME * (.92 + .2 * noisy(U, V, 2.2, 8, 3))[..., None]); plate('leftside', np.stack([U, LEFT - .02 - foot * (.10 + .03 * sq), V], -1), U, V, c, np.where(foot, 0, np.clip(.45 + 1.1 * big + .3 * sm(3.2, 1.6, V), 0, 1)), m)
    # the leaves of the door stand open against the walls of the passage
    W_ = lin('#4a3220'); L = []; I = []
    for sy in (1, -1):
        L += [B(-3.05, -.95, *sorted((sy * (ARCH - .02), sy * (ARCH - .12))), .08, 4.0, W_)] + [B(-3.0 + .30 * k, -2.93 + .30 * k + .05, *sorted((sy * (ARCH - .10), sy * (ARCH - .155))), .08, 4.0, W_ * .8) for k in range(7)]; I += [B(-3.05, -.95, *sorted((sy * (ARCH - .14), sy * (ARCH - .175))), z, z + .11, lin('#2c2520')) for z in (.5, 1.5, 2.5, 3.5)]
    PA.boxes('leaves', L, timber('leafwood', 'z')); PA.boxes('irons', I, plain('gateiron', '#2a2420', .5))
    # the tower
    cx, cy, r0 = TOWER; H_ = 14.5; a = np.arange(R(-215), R(95), .032 / r0); v = np.arange(0, H_, .036); A_, V = np.meshgrid(a, v); U = A_ * r0; foot = V < 1.9; dj, A = blocks(U + 60, V, .74, .42, 15, .016, .3); sq = 1 - np.exp(-np.maximum(dj, 0) / .018); big, mid = noisy(U, V, 1.7, 41, 4), noisy(U, V, .35, 42, 3); line = np.clip(PA.band(V, 1.9, .11) + PA.band(V, 6.1, .10) + PA.band(V, 6.42, .06), 0, 1); dent = PA.band(V, 6.2, .22) * (np.abs((U / .26) % 1 - .5) < .27); r = r0 * (1 - .006 * V) + foot * (.12 + .035 * sq + .03 * (A[..., 2] - .5)) + .09 * line + .06 * dent + .012 * mid
    c = np.where(foot[..., None], SANDST * (.8 + .42 * A[..., :1]) * (.45 + .55 * sq[..., None]), LIME * (.90 + .22 * noisy(U, V, 2.4, 43, 4))[..., None]); k = np.clip(line + dent, 0, 1)[..., None]; c = c * (1 - k) + SANDST * 1.1 * k; c *= (1 - .30 * sm(1., 0, V) - .32 * np.exp(-((V - 5.9) / .4) ** 2))[..., None]; bare = np.where(foot | (k[..., 0] > .3), 0, np.clip(.36 + 1.15 * big + .45 * mid + .42 * sm(3.6, 1.9, V), 0, 1)); plate('tower', np.stack([cx + r * np.cos(A_), cy + r * np.sin(A_), V], -1), U, V, c, bare, m)


def gallery():
    """A hanging gallery of carved timber over the arch and a closed balcony beside it."""
    P_, Q_, D_ = timber('post', 'z'), timber('beam', 'y'), timber('joist', 'x'); c = lin('#6b4629'); g = np.random.RandomState(3); z = GALLERY; y0, y1, o = -3.75, 3.35, 1.45; po, be, jo = [], [], []
    for y in np.linspace(y0 + .1, y1 - .1, 9): jo.append((-.05, o + .22, y - .07, y + .07, z - .20, z - .02, c * g.uniform(.8, 1.15))); [jo.append((-.05, a, y - .06, y + .06, z - .20 - b, z - .20 - b + .15, c * g.uniform(.75, 1.))) for a, b in ((.95, .15), (.62, .30), (.36, .45))]
    be += [(o + .02, o + .14, y0 - .05, y1 + .05, z - .30, z - .20, c), (.0, o + .10, y0, y1, z - .02, z + .05, c * 1.1), (o - .02, o + .10, y0, y1, z + .93, z + 1.02, c * 1.1), (o, o + .08, y0, y1, z + .10, z + .18, c), (o - .06, o + .10, y0 - .05, y1 + .05, z + 2.35, z + 2.52, c)]; Y = np.linspace(y0, y1, 8)
    for y in Y: po.append((o - .02, o + .11, y - .065, y + .065, z, z + 2.4, c * g.uniform(.9, 1.1))); po.append((o - .05, o + .14, y - .095, y + .095, z + 1.02, z + 1.14, c)); po.append((o - .05, o + .14, y - .095, y + .095, z + 2.05, z + 2.14, c)); [be.append((o + .0, o + .08, y - e, y + e, z + 2.14 + k * .075, z + 2.22 + k * .075, c * .95)) for k, e in enumerate((.17, .27, .37))]
    n = 58; [po.append((o + .02, o + .06, y - .017, y + .017, z + .18, z + .93, c * g.uniform(.8, 1.2))) for y in np.linspace(y0 + .06, y1 - .06, n)]; [be.append((o + .025, o + .055, y0, y1, zz, zz + .03, c)) for zz in (z + .42, z + .68)]
    PA.boxes('posts', po, P_); PA.boxes('beams', be, Q_); PA.boxes('joists', jo, D_)
    # roof of small tiles
    a = np.arange(y0 - .35, y1 + .35, .028); b = np.linspace(0, 1, 60); A, B = np.meshgrid(a, b); tl = (B * 9) % 1; row = np.floor(B * 9); prof = np.abs(np.sin((A / .17 + .5 * (row % 2) * 0) * math.pi)); X = -.05 + B * 2.15; Z = z + 3.25 - .80 * B - .10 * np.sin(B * math.pi) + .045 * prof + .035 * tl; own = np.sin(np.floor(A / .17) * 12.9 + row * 78.2) * 43758.5; own = own - np.floor(own); i = np.arange(A.size).reshape(A.shape); C = lin('#94583c') * (.62 + .62 * own[..., None]) * (.55 + .45 * prof[..., None] ** .5); flat_mesh('tiles', np.stack([X, A, Z], -1), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)[:, ::-1], stone('tile', .85), dict(water=0 * A.ravel()), dict(c=np.clip(C, 0, 1).reshape(-1, 3))); PA.boxes('dark', [(-.01, .03, y0 + .2, y1 - .2, z + .05, z + 2.5, lin('#2a1d14'))], P_)
    # closed balcony on the left
    y, z, w, o = -4.35, 4.35, 1.45, .85; L = [(-.02, o + .08, y - w / 2 - .06, y + w / 2 + .06, z - .10, z, c), (0, o, y - w / 2, y + w / 2, z, z + .85, c * .85), (0, o + .02, y - w / 2, y + w / 2, z + 2.0, z + 2.12, c), (0, o - .12, y - w / 2 + .05, y + w / 2 - .05, z + .8, z + 2.0, lin('#17100b'))]; [L.append((0, e, y + s * .48 - .08, y + s * .48 + .08, z - .10 - .16 * k - .14, z - .10 - .16 * k, c * .9)) for k, e in enumerate((.75, .52, .30)) for s in (1, -1)]; PA.boxes('balcony', L, Q_); po = [(o - .07, o + .04, y + e - .05, y + e + .05, z, z + 2.05, c) for e in np.linspace(-w / 2 + .05, w / 2 - .05, 4)]
    for k in range(3): m_ = y + (k - 1) * .485; po += [(o + .0, o + .03, m_ - .19, m_ + .19, z + .12, z + .70, c * 1.15)] + [(o - .04, o + .0, m_ + e - .012, m_ + e + .012, z + .86, z + 1.95, c) for e in np.linspace(-.18, .18, 5)]
    PA.boxes('balconyposts', po, P_); q = lin('#94583c'); PA.eave('balconyeave', -.02, y - w / 2 - .25, y + w / 2 + .25, z + 2.18, o + .45, .38, stone('eavestone', .85), face=1.)


def street(ms):
    """Stone slabs, worn round, with the dust of the road lying between and over them."""
    x = [13.2]
    while x[-1] > -14: x.append(x[-1] - (.012 + .0030 * abs(12.4 - x[-1])))
    x = np.array(x[::-1]); y = np.arange(-12., 6.6, .026); X, Y = np.meshgrid(x, y); d, A = blocks(Y + 50, X + 40 + .05 * np.sin(Y * .9), .66, .44, 5, .010); top = 1 - np.exp(-np.maximum(d - .004, 0) / .013); big, mid = noisy(X, Y, 2.6, 5, 4), noisy(X, Y, .30, 6, 3); tilt = (A[..., 0] - .5) * .035 * np.sin((Y + X) * 4.) ; z = -.046 + .034 * top + .024 * (A[..., 2] - .5) + .010 * mid + .026 * big + tilt * .5; sand = -.024 + .030 * noisy(X, Y, 1.7, 9, 4) + .030 * sm(-5.4, -6.4, Y) + .02 * sm(3.0, 4.6, Y) - .012 * np.exp(-(Y / 1.4) ** 2); w = sm(-.006, .008, sand - z); zz = np.maximum(z, sand + .004 * noisy(X, Y, .12, 13, 2)); c = np.array([lin(q) for q in ('#8f7a60', '#9c8668', '#82705a', '#a48e70')])[(A[..., 0] * 3.999).astype(int)] * (.82 + .34 * A[..., 1:2]) * (1 + .4 * mid[..., None]); c = c * top[..., None] + lin('#5a4630') * .8 * (1 - top[..., None]); damp = sm(.06, .24, noisy(X, Y, 1.9, 21, 4) + .10 * mid - .04 * top) * sm(-6.5, -4.5, Y); sheet('street', np.stack([X, Y, zz], -1), np.clip(c, 0, 1), stone('paving', .74, 1., True), water=w); extra(__import__('bpy').data.objects['street'], lambda P: (P * 0, damp.ravel()))
    n = Mat('soil'); p = n.node('NewGeometry', out=0); f = n.noise(p, .8, 7, .65); n.set(Base_Color=n.mix(f, '#8f7755', '#a98f6a'), Roughness=1.); flat_mesh('soil', [(-900, -900, -.10), (900, -900, -.10), (900, 900, -.10), (-900, 900, -.10)], [(0, 1, 2, 3)], n.m)
    g = np.random.RandomState(6); V, F, C, k = [], [], [], 0      # straw, chaff and small stones, more of it where nobody treads
    for _ in range(3200): a, b = g.uniform(0, 9.5), g.uniform(-7, 4.5) ; l, h = g.uniform(.03, .13), g.uniform(0, 3.14); d_ = V3(math.cos(h), math.sin(h), g.uniform(-.05, .08)) * l / 2; e = V3(-math.sin(h), math.cos(h), 0) * .0022; p = V3(a, b, .012 + .006 * g.rand()); V += [p - d_ - e, p - d_ + e, p + d_ + e, p + d_ - e]; F.append((k, k + 1, k + 2, k + 3)); C += [lin('#c2a468') * g.uniform(.6, 1.1)] * 4; k += 4
    n = Mat('straw'); n.set(Base_Color=n.col('c'), Roughness=.8); flat_mesh('straw', V, F, n.m, cols=dict(c=np.array(C)), smooth=False)


def townwall(m, ms):
    """The wall of the town, running off to the left behind the shops."""
    x0 = -2.2; u = np.r_[np.arange(LEFT - 26., LEFT - 8, .06), np.arange(LEFT - 8., LEFT + .3, .03)]; v = np.arange(0, 5.3, .03); U, V = np.meshgrid(u, v); foot = V < 1.3; dj, A = blocks(U + 90, V, .76, .42, 17, .016, .3); sq = 1 - np.exp(-np.maximum(dj, 0) / .02); big, mid = noisy(U, V, 1.8, 51, 4), noisy(U, V, .35, 52, 3); pt = PA.petals(U, 1.15); ht = 4.0 + .95 * (1 - .75 * np.clip(pt * 1.25 - .2, 0, 1) ** 2.2) * np.clip((.90 - pt) / .10, 0, 1); line = np.clip(PA.band(V, 3.75, .10) + PA.band(V, 1.3, .09), 0, 1); c = np.where(foot[..., None], SANDST * (.8 + .42 * A[..., :1]) * (.45 + .55 * sq[..., None]), LIME * .96 * (.90 + .24 * noisy(U, V, 2.6, 53, 4))[..., None]) * (1 - .35 * np.exp(-((V - 3.6) / .35) ** 2) - .3 * sm(.9, 0, V))[..., None]; c = c * (1 - line[..., None]) + SANDST * line[..., None]; bare = np.where(foot | (line > .3), 0, np.clip(.42 + 1.15 * big + .4 * mid + .4 * sm(2.8, 1.3, V), 0, 1)); d = (ht - V) * .8; out = foot * (.10 + .035 * sq) + .08 * line + .012 * mid; o = PA.pierced('townwall', U, V, d, out, np.clip(c, 0, 1), lambda U, V, t: np.stack([x0 + t, U, V], -1), .8, m, True); extra(o, lambda P: (np.stack([P[:, 1] + 90, P[:, 2], 0 * P[:, 0]], 1), pick3(P, u, V, bare)))
def pick3(P, u, V, A): i = np.clip(np.round(P[:, 2] / .03).astype(int), 0, A.shape[0] - 1); j = np.clip(np.searchsorted(u, P[:, 1]), 0, len(u) - 1); return A[i, j]


# ------------------------------------------------------------------ shops, cloth in the wind
class Sail:
    """A cloth held at some of its edges that breathes in the wind. f(u, v) gives its place at rest, k how freely each point moves."""
    def __init__(s, name, f, free, m, size, nu=60, nv=30, seed=0, amp=.05, way=(0, 0, 1), speed=5.):
        U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); s.P = f(U, V).reshape(-1, 3); s.k = np.broadcast_to(free(U, V), U.shape).ravel(); s.u, s.v = U.ravel() * size[0], V.ravel() * size[1]; g = np.random.RandomState(seed); s.w = [(g.uniform(1.5, 5.5), g.uniform(-2.5, 2.5), g.uniform(.7, 1.6) * speed, g.uniform(0, 6.28), 1 / (1 + i * .5)) for i in range(6)]; s.amp, s.way = amp, np.array(way, float); s.o = Mover(flat_mesh(name, s.P, OC.grid_faces(nu, nv), m, dict(at=np.stack([s.u, s.v, 0 * s.u], 1))))
    def at(s, t): e = sum(a * np.sin(kx * s.u + ky * s.v - w * t + p) for kx, ky, w, p, a in s.w); g = .7 + .3 * math.sin(1.3 * t + s.w[0][3]); return s.P + (e * s.k * s.amp * g)[:, None] * s.way
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


def lay(T, M, name):
    """Things that lie still, one mesh for each stuff."""
    for p in T.p: p[0]['rest'] = p[0]['rest'].astype(np.float32)
    for mat in sorted({p[0]['mat'] for p in T.p}):
        off, V, F, C = 0, [], [], []
        for q, v, _ in T.p:
            if q['mat'] == mat: V.append(v); F.append(np.asarray(q['F']) + off); C.append(q['col']); off += len(v)
        V = np.concatenate(V); flat_mesh(name, V, np.concatenate(F), M[mat], dict(rest=V), dict(c=np.concatenate(C)))
def edges(M):
    """What stands at the rim of the picture instead of people: brass pots and flower baskets, sacks, a loaded cart by the wall."""
    T = OA.Things(); w = 'x'; g = np.random.RandomState(8); mari = ('#a94400', '#b26200', '#943000')
    pot = fine([(0, .06), (0, .10), (.04, .145), (.12, .172), (.19, .158), (.245, .10), (.275, .070), (.315, .074), (.335, .098), (.340, .094), (.318, .066), (.29, .055)])
    def brass(x, y, k, z=0, col='#a5702e'): P, F = lathe([(h * k, r * k) for h, r in pot], 60); T.add('pot', P + [x, y, z], F, 'brass', col, w, dust=.12)
    def sack(x, y, z, a, k=1., col='#a8916a'): V, F = OA.solid(lambda P: ((abs(P[0]) / (.40 + .35 * P[1] ** 2)) ** 4 + (abs(P[1]) / (.21 + .30 * P[0] ** 2)) ** 3 + (abs(P[2]) / (.17 - .55 * P[0] ** 2)) ** 2.2) ** (1 / 3) * .15 - .15 + .007 * np.sin(24 * P[0] + 9 * P[2] + a) * np.sin(17 * P[1] + 5 * P[0]) + .004 * np.sin(41 * P[0] + 30 * P[1]), (-.50, -.34, -.24), (.50, .34, .24), .016); T.add('sack', V * k @ rot('z', a)[:3, :3].T + [x, y, z + .165 * k], F, 'cloth', col, w, dust=.25)
    for x, y, k in ((2.15, 2.95, 1.5), (2.62, 2.72, 1.05), (2.55, 3.22, 1.25)): brass(x, y, k)
    brass(2.15, 2.95, .85, .50, '#9a5f34')
    for i, (x, y, r_, h) in enumerate(((3.15, 3.0, .30, .22), (3.05, 3.62, .33, .24), (3.72, -2.38, .30, .22), (3.12, -2.86, .33, .24), (4.42, -2.42, .27, .20), (.95, -3.55, .36, .28), (1.05, -4.35, .33, .26))): basket(T, w, r_, h, mari, .15, 40 + i, .042, x, y, 0)
    brass(2.62, -3.30, 1.5); brass(2.95, -3.62, 1.05); brass(.72, -2.92, 1.7)
    # the cart: two high wheels of twelve spokes, planks, stakes, sacks; its pole rests on the ground
    cx, cy, R_ = 1.45, 4.05, .62; wd = '#6b4a2c'; at = lambda P: np.asarray(P, float) + [cx, cy, 0]; an = np.linspace(0, 2 * math.pi, 49)
    for sx in (1, -1):
        x = sx * .62; T.add('rim', *OA.tube(at(np.stack([0 * an + x, R_ * np.cos(an), R_ + R_ * .94 * np.sin(an)], 1)), [.045] * 49, 8), 'wood', wd, w, dust=.3); T.add('tyre', *OA.tube(at(np.stack([0 * an + x, (R_ + .035) * np.cos(an), R_ + (R_ + .035) * .94 * np.sin(an)], 1)), [.020] * 49, 6), 'iron', '#4d4842', w, dust=.3); T.add('hub', *OA.tube(at([(x + q, 0, R_) for q in (-.13, -.11, 0, .11, .13)]), [.05, .085, .10, .085, .05], 16), 'wood', '#5a3d24', w, dust=.2)
        for k in range(12): b = 2 * math.pi * (k + .35) / 12; T.add('spoke', *OA.tube(at([(x, .07 * math.cos(b), R_ + .07 * math.sin(b)), (x, R_ * .97 * math.cos(b), R_ + R_ * .91 * math.sin(b))]), [.026, .019], 8), 'wood', wd, w, dust=.25)
    T.add('axle', *OA.tube(at([(-.72, 0, R_), (.72, 0, R_)]), [.035, .035], 8), 'wood', wd, w); tl = lambda x, y, z: at((x, y, R_ + .12 + z + .13 * y))
    for k in range(6): x = -.45 + .18 * k; V, F = OA.solid(lambda P: ((abs(P[0]) / .085) ** 8 + (abs(P[1]) / 1.0) ** 8 + (abs(P[2]) / .022) ** 8) ** (1 / 8) * .022 - .022, (-.10, -1.04, -.04), (.10, 1.04, .04), .012); T.add('plank', np.array([tl(x + p[0], p[1], p[2]) for p in V]), F, 'wood', ('#7a5836', '#6b4a2c', '#83603c')[k % 3], w, k, dust=.3)
    for sx in (1, -1):
        for y in (-.9, -.3, .3, .9): T.add('stake', *OA.tube([tl(sx * .52, y, 0), tl(sx * .58, y, .42)], [.020, .017], 8), 'wood', wd, w)
        T.add('side', *OA.tube([tl(sx * .57, -1., .36), tl(sx * .57, 1., .36)], [.017, .017], 8), 'wood', wd, w); T.add('pole', *OA.tube([tl(sx * .35, -.8, -.05), at((sx * .05, -2.0 + 3.9, .06))], [.035, .03], 8), 'wood', wd, w)
    for x, y, z, a in ((-.2, -.5, .03, 5), (.25, -.45, .03, 175), (-.2, .2, .03, 8), (.25, .25, .03, 178), (.02, -.12, .30, 92)): p = tl(x, y, z); sack(p[0], p[1], p[2], a, .95, ('#6e5638', '#5f4a30', '#7a6142')[int(a) % 3])
    lay(T, M, 'edge')
def shops(M, ms):
    """Against the wall on the left: poles, striped awnings, boards with grain, spice, pots and bolts of cloth. In front of the eye the corner of another one."""
    import bpy
    P_, Q_ = timber('shoppole', 'z'), timber('shopboard', 'y'); c = lin('#7a5a3c'); S_ = []; g = np.random.RandomState(4)
    for i, (y0, y1, x1, z0, z1, (a, b), st) in enumerate(((-9.3, -6.75, 3.0, 3.05, 2.45, ('#c8b78f', '#8c2f22'), .42), (-13.2, -9.7, 3.3, 3.2, 2.35, ('#b99a5c', '#39536a'), .5))):
        x0 = -2.05; f = lambda U, V, x0=x0, x1=x1, y0=y0, y1=y1, z0=z0, z1=z1: np.stack([x0 + (x1 - x0) * V, y0 + (y1 - y0) * U, z0 + (z1 - z0) * V - .30 * np.sin(math.pi * V) * (1 + .25 * np.sin(5 * U)) - .10 * np.sin(math.pi * U) * V], -1); S_.append(Sail('awning', f, lambda U, V: np.sin(math.pi * V) * (.3 + .7 * np.sin(math.pi * U)) + .5 * V * np.sin(math.pi * U), cotton('awning%d' % i, a, b, st), (y1 - y0, x1 - x0), 70, 60, i, .035)); fr = lambda U, V, x1=x1, y0=y0, y1=y1, z1=z1: np.stack([x1 + 0 * U, y0 + (y1 - y0) * U, z1 - .10 * np.sin(math.pi * U) - V * (.24 + .05 * np.abs(np.sin(U * 9 * math.pi)))], -1); S_.append(Sail('valance', fr, lambda U, V: V * 1.6, cotton('valance%d' % i, b, a), (y1 - y0, .3), 90, 8, i + 9, .035, (1, 0, .1)))
        PA.boxes('poles', [(x - .035, x + .035, y - .035, y + .035, 0, z, c * g.uniform(.8, 1.1)) for x, z in ((x1, z1 + .02),) for y in (y0, y1)] + [(1.2 - .035, 1.2 + .035, y - .03, y + .03, 0, .55, c) for y in np.linspace(y0 + .2, y1 - .2, 4)] + [(2.75, 2.82, y - .03, y + .03, 0, .5, c) for y in np.linspace(y0 + .2, y1 - .2, 4)], P_); PA.boxes('board', [(1.1 + .30 * k, 1.38 + .30 * k, y0 + .1, y1 - .1, .36, .41, c * g.uniform(.85, 1.15)) for k in range(6)], Q_)
    PA.boxes('nearboard', [(9.75 + NX, 10.95 + NX, -5.52 + NY + .23 * k, -5.31 + NY + .23 * k, .46, .515, c * g.uniform(.85, 1.15)) for k in range(5)], timber('nearwood', 'x')); PA.boxes('nearlegs', [(x + NX - .04, x + NX + .04, y + NY - .04, y + NY + .04, 0, .46, c) for x in (9.85, 10.85) for y in (-5.4, -4.5)] + [(9.78 + NX, 9.85 + NX, -5.52 + NY, -5.45 + NY, 0, 2.9, c)], P_)
    T = OA.Things(); w = 'x'; col = ('#c98a1e', '#8f2a16', '#b7a06a', '#6a7a34', '#d2c39c', '#5a3420')
    for i, (x, y, r) in enumerate(((2.55, -7.15, .25), (2.55, -7.72, .24), (2.52, -8.3, .26), (2.5, -8.9, .23), (2.0, -7.4, .22), (2.0, -8.0, .24), (1.95, -8.6, .22), (2.6, -10.1, .26), (2.6, -10.7, .25), (2.6, -11.4, .27))): basket(T, w, r, .15, col[i % 6], .16, i, x=x, y=y, z=.41)
    prof = np.array([(0, .06), (0, .10), (.05, .15), (.13, .18), (.21, .16), (.27, .10), (.30, .075), (.34, .080), (.36, .105), (.365, .10), (.34, .07)])
    for i, (x, y, z, k) in enumerate(((3.35, -6.6, 0, 1.5), (3.75, -7.1, 0, 1.25), (3.4, -7.45, 0, 1.0), (3.3, -6.6, .54, .9), (3.55, -9.4, 0, 1.6), (4.0, -9.75, 0, 1.2), (4.1, -9.2, 0, .9))): V, F = lathe([tuple(q) for q in prof * k], 30); T.add('jar', V + [x, y, z], F, 'leather', ('#94502f', '#a4603a', '#7c4128')[i % 3], w, i, dust=.18)
    for i in range(16): V, F = OA.solid(lambda P: ((abs(P[1]) / .36) ** 6 + ((P[0] ** 2 + P[2] ** 2) / .062 ** 2) ** 3) ** (1 / 6) * .062 - .062, (-.09, -.42, -.09), (.09, .42, .09), .016); T.add('bolt', V + [-1.4 + .14 * (i % 8), -10.3 - .75 * (i // 8), .47], F, 'cloth', ('#8a2a1c', '#2f4a5c', '#b9852f', '#6a7a4a', '#c9b78e', '#7a2a4a', '#3a3a52', '#a8542a')[i % 8], w, i, dust=.05)
    # the near corner: baskets close to the eye, out of focus
    for i, (x, y, z, r, cl, fr) in enumerate(((10.55, -4.62, .52, .27, ('#c8741c', '#d08a26', '#b9651a'), .045), (10.7, -5.2, .52, .25, '#8f2a16', 0), (10.1, -5.15, .52, .26, '#c98a1e', 0), (10.02, -4.60, .52, .20, ('#7d8c3a', '#8f9a44'), .035))): basket(T, w, r, .20, cl, .14, 20 + i, fr, x + NX, y + NY, z)
    lay(T, M, 'goods')
    # cloth over the rail of the gallery, a line of small pennants across the street
    for i, (y, w_, l, a, b, st) in enumerate(((-2.9, .85, 1.35, '#8e2a1e', '#c9a24a', .85), (-.35, .95, 1.5, '#c9b78e', '#39536a', .19), (2.15, .8, 1.25, '#b9852f', '#7a2230', .27))): f = lambda U, V, y=y, w_=w_, l=l: np.stack([1.45 + .13 + .02 * np.sin(V * 3) + .025 * np.sin(U * 14) * V, y + w_ * (U - .5) * (1 - .06 * V), GALLERY + 1.03 - l * V], -1); S_.append(Sail('hanging', f, lambda U, V: V ** 1.3, cotton('hanging%d' % i, a, b, st), (w_, l), 40, 40, 30 + i, .045, (1, .15, 0), 4.))
    f = lambda U, V: np.stack([3.65 + 1.9 * U, -4.45 + 1.75 * V, 2.62 - .34 * V - .16 * np.sin(math.pi * U) * V - .10 * np.sin(math.pi * V)], -1); S_.append(Sail('nearawning', f, lambda U, V: np.sin(math.pi * V) * .5 + .5 * V * np.sin(math.pi * U), cotton('nearawning', '#c8b78f', '#39536a', .45), (1.9, 1.75), 50, 50, 50, .03)); PA.boxes('nearpole', [(3.67, 3.73, -2.75, -2.69, 0, 2.32, c)], P_)
    S_.append(Garland()); return S_


class Petals:
    """Marigold petals that sail down from the gallery and lie on the stones where they land."""
    def __init__(s, n=330, lying=700):
        g = np.random.RandomState(21); s.g = g; N_ = n + lying; s.n = n; s.x, s.y = np.r_[g.normal(2.9, 1.5, n), g.normal(3., 2.1, lying)], np.r_[g.uniform(-3.4, 3.2, n), g.normal(0, 1.9, lying)]; s.v = g.uniform(.55, .90, n); s.z = g.uniform(6.2, 6.7, n); s.t = g.uniform(-9.5, 6., n); s.t[:120] = g.normal(STEP + .4, 1.0, 120) - 3.0; s.a, s.f, s.p = g.uniform(.06, .24, n), g.uniform(1.6, 3.2, n), g.uniform(0, 6.28, (n, 3)); s.w = g.uniform(3., 8., n) * g.choice((-1, 1), n); s.ax = g.normal(size=(n, 3)) * [1, 1, .35]; s.ax /= np.linalg.norm(s.ax, axis=1, keepdims=True); s.turn = g.uniform(0, 6.28, N_); s.tip = g.normal(size=(N_, 2)) * .22; k = g.uniform(.75, 1.25, N_)[:, None, None]
        u, v = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 3), indexing='ij'); q = np.stack([u * .025, v * .0145 * np.sqrt(np.clip(1.08 - u ** 2, .02, 1)) * (1 + .25 * u), .005 * u ** 2 + .003 * v ** 2], -1).reshape(-1, 3); s.q = q[None] * k; F = np.asarray(OC.grid_faces(5, 3)); C = np.repeat(np.array([lin(c) for c in ('#c9730e', '#c9901a', '#b5480f', '#a02c44')])[g.choice(4, N_, p=[.42, .33, .19, .06])] * g.uniform(.8, 1.1, N_)[:, None], 15, 0); m = Mat('petals'); c = m.col('c'); m.set(Base_Color=c, Roughness=.7); s.o = Mover(flat_mesh('petals', s.at(0.), (F[None] + 15 * np.arange(N_)[:, None, None]).reshape(-1, 4), m.m, cols=dict(c=np.clip(C, 0, 1))))
    def at(s, t):
        n = s.n; a = np.maximum(t - s.t, 0); full = s.z / s.v; b = np.minimum(a, full); z = np.maximum(s.z - s.v * b - .05 * np.sin(2 * s.f * b + s.p[:, 1]) * np.minimum(1, full - b), 0); x = s.x[:n] + .16 * b + s.a * np.sin(s.f * b + s.p[:, 0]); y = s.y[:n] - .13 * b + s.a * np.cos(s.f * .83 * b + s.p[:, 1]); air = np.clip((full - b) / .25, 0, 1); an = s.w * (b - full) * air; c, d = np.cos(an)[:, None, None], np.sin(an)[:, None, None]; e = s.ax[:, None]
        ca, sa = np.cos(s.turn)[:, None], np.sin(s.turn)[:, None]; Q = s.q; Q = np.stack([Q[..., 0] * ca - Q[..., 1] * sa, Q[..., 0] * sa + Q[..., 1] * ca, Q[..., 2] + Q[..., 0] * s.tip[:, :1] + Q[..., 1] * s.tip[:, 1:]], -1); f = Q[:n]; f = f * c + np.cross(np.broadcast_to(e, f.shape), f) * d + e * (f * e).sum(-1, keepdims=True) * (1 - c); Q = np.concatenate([f, Q[n:]]); P = np.stack([np.r_[x, s.x[n:]], np.r_[y, s.y[n:]], np.r_[z, 0 * s.x[n:]] + .012], -1)[:, None]; Q = Q + P; Q[:n][t < s.t] += [0, 0, 4.]; return Q.reshape(-1, 3)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


class Garland:
    """Marigolds and mango leaves on strings under the gallery and round the mouth of the gate."""
    def __init__(s):
        import bpy
        g = np.random.RandomState(3); V, F, C, D, k = [], [], [], [], 0; y = np.linspace(-3.55, 3.25, 8); n = Mat('flowers'); c = n.col('c'); n.set(Base_Color=c, Roughness=.85, Sheen_Weight=.2); L = []
        for a, b in zip(y, y[1:]): L += [(V3(1.60, a, 6.52), V3(1.60, b, 6.52), .62)]
        for a in y: L += [(V3(1.61, a, 6.50), V3(1.61, a + .02, 5.72 + .12 * g.rand()), 0.)]
        u0, f0 = ball((0, 0, 0), 1., 12); bump_ = 1 + .16 * np.sin(u0[:, 0] * 9) * np.sin(u0[:, 1] * 9 + 1) * np.sin(u0[:, 2] * 9 + 2)
        for a, b, sag in L:
            q = np.linspace(0, 1, 60); P = a + (b - a) * q[:, None] - V3(0, 0, 4 * sag) * (q * (1 - q))[:, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = int(l[-1] / .058)
            for i in range(m + 1):
                p = np.array([np.interp(i / m * l[-1], l, P[:, j]) for j in range(3)]); deep = (a[2] - p[2])
                if sag and i % 4 == 2:      # a leaf hangs between the flowers
                    w = V3(g.normal() * .3, 1, 0); w /= np.linalg.norm(w); h = g.uniform(.13, .18); v = np.array([p, p - [0, 0, h * .45] + w * .022, p - [.012, 0, h], p - [0, 0, h * .45] - w * .022]); V.append(v); F.append([(k, k + 1, k + 2, k + 3)]); C.append(np.repeat((lin('#4d6a2a') * g.uniform(.7, 1.2))[None], 4, 0)); D.append(np.full(4, deep + .1) + [0, .08, .16, .08]); k += 4; continue
                r_ = g.uniform(.030, .038); v = u0 * bump_[:, None] * r_ * [1, 1, .85] + p; V.append(v); fq = np.asarray(f0); F.append(fq + k if fq.shape[1] == 4 else np.c_[fq, fq[:, 2]] + k); C.append(np.repeat((lin(('#e08a14', '#d8a01e', '#cf5f14')[g.choice(3, p=[.5, .35, .15])]) * g.uniform(.85, 1.1))[None], len(v), 0) * (.7 + .5 * (bump_[:, None] - .84) / .32)); D.append(np.full(len(v), deep)); k += len(v)
        s.V, s.D = np.concatenate(V), np.concatenate(D); s.o = Mover(flat_mesh('garland', s.V, np.concatenate(F), n.m, cols=dict(c=np.clip(np.concatenate(C), 0, 1))))
    def at(s, t): e = .5 + .5 * math.sin(.9 * t); return s.V + np.stack([s.D * (.05 * np.sin(2.3 * t + s.V[:, 1] * 1.3) + .03 * e), s.D * .06 * np.sin(1.9 * t + s.V[:, 1] * .9 + 1), 0 * s.D], 1)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


class Doves:
    """Pigeons that peck in the dust and on the cornice, and all go up when the great foot comes down."""
    def __init__(s, n=10):
        g = np.random.RandomState(12); s.b = []; 
        for k in range(n):
            up = k > 5; p = V3(g.uniform(1.4, 2.6), g.uniform(-4.9, -3.9), .10) if k < 4 else V3(g.uniform(1.6, 2.6), g.uniform(3.7, 4.2), .10) if not up else V3(1.55, g.uniform(-3.4, 3.2), GALLERY + 1.09); s.b.append((p, V3(g.uniform(-.2, 1.2), g.uniform(-2.2, -.9) * (1 if k < 4 else -.4) if not up else g.uniform(-3, 1), g.uniform(2.6, 3.8) if not up else .8), STEP + g.uniform(-.55, .10) * (1 if not up else .3) + (.25 if up else 0), g.uniform(0, 6.28), g.uniform(7.5, 9.), g.uniform(0, 6.28)))
        s.b[1][0][1] -= .8; s.b[1][1][1] = -2.2      # not up behind the red turban
        s.F = None; m = plain('dove', '#6e7278', .6); P = s.at(0.); s.o = Mover(flat_mesh('doves', P, s.F, m))
    def at(s, t):
        V, F, k = [], [], 0
        for p, v, t0, ph, f, hd in s.b:
            a = max(t - t0, 0.); fly = float(sm(0, .12, a)); go = v * (a - .30 * (1 - math.exp(-a / .30))); q = p + go * [1, 1, 1] - V3(0, 0, .28 * a * a * (v[2] > 1)); b = V3(math.cos(hd), math.sin(hd), 0); 
            if not fly: peck = max(0, math.sin(2.1 * t + ph)) ** 6; d = b * (1 - .5 * peck) + V3(0, 0, -.6 * peck)
            else: d = v * [1, 1, .55]; d = d / np.linalg.norm(d) * fly + b * (1 - fly)
            d = d / np.linalg.norm(d); e = np.cross(d, (0, 0, 1)); e /= np.linalg.norm(e); u = np.cross(e, d); B, f_, _ = pipe([q + d * x + u * h for x, h in ((.165, .045), (.145, .05), (.12, .045), (.075, .012), (.02, 0), (-.05, 0), (-.10, .005), (-.18, .01))], [.004, .020, .022, .036, .050, .040, .022, .024], 8); V.append(B); F.append(np.asarray(f_) + k); k += len(B); w = math.sin(2 * math.pi * f * t + ph); w2 = math.sin(2 * math.pi * f * t + ph - .8)
            tl = np.linspace(-1, 1, 7); fan = .10 + .22 * fly; a_ = q - d * .12; T_ = np.stack([a_ + e * x * .018 for x in tl] + [a_ - d * (.115 - .012 * abs(x)) * (1 - .06 * (i % 2)) + e * x * (.04 + .16 * fan) - u * .01 for i, x in enumerate(tl)]); V.append(T_); F.append(np.array([(i, i + 1, i + 8, i + 7) for i in range(6)]) + k); k += 14
            for sd in (1, -1):      # the wing: an arm that bends at the wrist, long feathers at the end that part
                a1, a2 = (.35 + .95 * w) * fly, (.20 + 1.15 * w2) * fly; fold = 1 - fly; sp = np.linspace(0, 1, 13); arm = np.minimum(sp, .42); hand = np.maximum(sp - .42, 0); r1 = e * sd * math.cos(a1) + u * math.sin(a1); r2 = e * sd * math.cos(a2) + u * math.sin(a2); r1 = r1 * (1 - .80 * fold) - d * .45 * fold; r2 = r2 * (1 - .93 * fold) - d * .80 * fold; c0 = q + u * .022 + e * sd * .028 + r1 * (arm * .33)[:, None] + r2 * (hand * .33)[:, None]; lead = .055 + .03 * np.sin(np.minimum(sp / .42, 1) * math.pi * .5) - .11 * np.clip(sp - .42, 0, 1) ** 1.5 * 1.6; ch = .125 * (1 - .15 * sp) * np.where(sp > .9, .55, 1) * (1 + .13 * np.where(np.arange(13) % 2, 1, -1) * (sp > .45)); W_ = np.stack([c0 + d * lead[:, None], c0 + d * (lead - ch * .45)[:, None] + u * .010, c0 + d * (lead - ch)[:, None] - e * sd * (.02 * sp)[:, None]], 1).reshape(-1, 3); V.append(W_); F.append(np.array([(3 * i + b_, 3 * i + b_ + 1, 3 * i + b_ + 4, 3 * i + b_ + 3) for i in range(12) for b_ in (0, 1)]) + k); k += 39
        s.F = np.concatenate(F); return np.concatenate(V)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


# ------------------------------------------------------------------ the town behind
FILM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'film'); TOWNFILE = os.path.join(FILM, 'gatetown.blend')
def freeze():
    """Houses over the wall and along the street behind the gate, as city.py builds them; kept so that later changes there never touch the film."""
    import bpy, city as TOWN
    bpy.ops.wm.read_factory_settings(use_empty=True); p = TOWN.Pile(); g = np.random.RandomState(8)
    for i, (x, y, w, d, fl, tu, st) in enumerate(((-9, -12.5, 6.5, 6., 3, 90, None), (-10, -19.5, 6., 6., 3, 90, 'haveli'), (-9, -26., 6., 6, 3, 90, None), (-10, -33, 6.5, 6, 3, 90, None), (-10, -41, 7., 6, 2, 90, None), (-19, -9, 5.5, 6., 4, 90, None), (-20, -15.5, 6., 6, 4, 90, 'haveli'), (-20, -23, 6.5, 6, 4, 90, None), (-21, -31, 6.5, 6, 4, 90, None), (-32, -14, 7, 7, 5, 90, 'haveli'), (-33, -23, 7, 7, 5, 90, None), (-34, -33, 7, 7, 4, 90, 'haveli'), (-34, -43, 7, 7, 4, 90, None), (-21, -41, 7, 7, 3, 90, None), (-13.5, -5.2, 9.6, 6., 4, 90, 'haveli'))): TOWN.dwelling(w, d, 40 + i * 13, fl, 0., st).set(p, (x, y, 0.), R(tu))
    p.done('gatetown', TOWN.materials(False)); L = set(bpy.data.objects); bpy.data.libraries.write(TOWNFILE, L, compress=True); print(os.path.getsize(TOWNFILE) // 1000, 'kB')
def bring(path, M):
    import bpy
    with bpy.data.libraries.load(path) as (a, b): b.objects = a.objects
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in b.objects: o.matrix_world = M @ o.matrix_world
    return b.objects


# ------------------------------------------------------------------ the picture
def eye_at(t): q = ease(t, .4, 7.2); return look(V3(7.05 + 1.48 * q, -1.95 - .20 * q, .56 + .10 * q) + by_hand(t, 51, .014), V3(0., -.40 + .20 * q, 2.30 + 1.25 * q) + by_hand(t, 52, .045))


def record():
    os.makedirs(CAST, exist_ok=True); b = bull3(); crown(b); WALK4.weigh(); b.loosen(); pack_bull('gate25', ears_clear(b, b.run(0, N + 1, FPS, warm=4.)))


def draw_gate(frames):
    import bpy, time, tempfile, opening_land as LA
    from mathutils import Matrix
    tmp = tempfile.mkdtemp(); lean = os.environ.get('LEAN', ''); rug, art = os.path.join(CAST, 'rug.png'), os.path.join(CAST, 'brow.png'); os.makedirs(CAST, exist_ok=True)
    s, cam = scene(sun=SUN3, exposure=float(os.environ.get('EXPOSURE', -.72)), clouds=1.1, cloudseed=17., power=135.); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.glossy_bounces, c_.transparent_max_bounces = 5, 3, 2, 8; c_.sample_clamp_indirect = 4; cam.data.lens = 30; next(q for q in s.world.node_tree.nodes if q.type == 'BACKGROUND').inputs[1].default_value = .37; s.view_settings.white_balance_temperature = float(os.environ.get('WARM', 5750)); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2
    c_.debug_use_compact_bvh = True
    if hasattr(c_, 'volume_biased'): c_.volume_biased = True; c_.volume_step_rate = 2.
    M = LA.stuffs(); shade(M)
    linen(M)
    mw, ms = wallstuff(), stone(); mb = stone('masonry', .88); front(mw, ms); body(mw, mb); gallery(); street(ms); townwall(mw, ms); sails = shops(M, ms); edges(M); print('gate built', flush=True)
    if 'far' not in lean:
        bring(TOWNFILE, Matrix.Identity(4)); hill = V3(-225., -118., -6.); an = math.atan2(-3 - hill[1], 12 - hill[0]); bring(FO.FROZEN, Matrix.Translation(hill) @ Matrix.Rotation(an - math.radians(270.), 4, 'Z')); G = LA.Grove(9)
        for k, x, y, z, i in (('neem', -45., -9., 1.6, 2), ('date', -15.5, -13.5, 1.7, 0), ('date', -16., -30., 1.7, 1)): G.put(k, x, y, z, 1.3 * i + x, i, 0.)
    l = bpy.data.lights.new('wallglow', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = 5., 3.; l.energy = float(os.environ.get('GLOW', 300)); l.color = (1., .80, .62); o = bpy.data.objects.new('wallglow', l); s.collection.objects.link(o); o.matrix_world = Matrix(look((2.2, -7.6, 3.2), (7.4, -2.6, 1.2)).tolist()); o.visible_camera = o.visible_volume_scatter = False
    birds = Doves(); each = [(o, 't') for o in sails + [birds, Petals()]]
    if 'bull' not in lean:
        rec = unpack_bull('gate25')
        if not os.path.exists(rug): rug_art(rug)
        if not os.path.exists(art): brow_art(art)
        b = bull3(); crown(b); b.rec = rec; b.dress.c = None; b.dress.state = lambda: rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); face = os.path.join(CAST, 'face.png'); face_art(face); import opening_film; opening_film.tusk = tusk; tk = Tusker(b, rug, art); hairs(b, tk); each += [(tk, 'rec'), (LA.Troupe(Closed([r['B'] for r in rec], b.J), M, 'crew'), 'k')]
    if 'bull' not in lean: paint_face(b, face)
    print('all there', flush=True); LA.haze(SUN3, far=400., low=150., deep=5., strength=.34, clear=24.)
    P = footfalls(WALK4, -3., 6.5, .9)
    g = np.random.RandomState(12); P += [(t, g.uniform(-4, 8), g.uniform(-7, 4), g.uniform(.10, .35), .0) for t in np.arange(-6, 6.4, .05)]; dust = Dust(P, OC.Wind((.30, -.55, .10), .3, 4), ((-7., -9.5, -.1), (11., 6., 5.2)), cell=.12, seed=9, grains=150, dens=float(os.environ.get('DUST', .15)), grow=1.7, tint='#d6bf9c'); n = Mat('beamair'); n.L.new(n.node('VolumeScatter', (1., .93, .82), float(os.environ.get('AIR', .0043)), .35), n.o.inputs['Volume']); [n.L.remove(q) for q in list(n.o.inputs[0].links)]; a, b_ = V3(-.6, -11, -.05), V3(9.4, 8.2, 8.); air = flat_mesh('air', [(x, y, z) for x in (a[0], b_[0]) for y in (a[1], b_[1]) for z in (a[2], b_[2])], ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), n.m, smooth=False); air.visible_shadow = False; d = os.path.join(OUT, 'gate'); os.makedirs(d, exist_ok=True); print('all built', flush=True)
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t0 = time.time(); t = f / FPS
        for o, k in each: o.to(rec[f], rec[f + 1]) if k == 'rec' else o.to(f if k == 'k' else t)
        q = os.path.join(tmp, 'd%d.vdb' % f); 'dust' in lean or dust.to(t, q); a, b_ = eye_at(t), eye_at(t + 1 / FPS); rail(cam, (a, b_)); cam.data.dof.focus_distance = float(np.linalg.norm(a[:3, 3] - (head_of(t) - [.5, 0, 0]))); s.frame_set(1); c_.seed = f; s.render.filepath = p + '.part.png'; shoot(p); os.path.exists(q) and os.remove(q); print('picture', f, round(time.time() - t0, 1), 's', 'peak GB', round(__import__('resource').getrusage(0).ru_maxrss / 1e6, 2), flush=True)


if __name__ == '__main__':
    if ARG[0] == 'move': record()
    elif ARG[0] == 'freeze': freeze()
    else:
        L = []
        for q in ARG[2].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
        draw_gate(L)
