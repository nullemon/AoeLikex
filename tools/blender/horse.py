"""The horse: flesh, tack, skeleton and gaits. Faces +X. How ridden horses move is in moves_horse.py.

The flesh is one seamless skin. Rough muscle shapes are fused into a single surface, painted, and bent by the joints
like real skin, so shoulders, knees and hocks have no gaps or balls. All sizes below are for a horse one unit tall at
the withers; H is its real height on the map.
"""
from core import *

H = 1.24           # height at the withers; a man is about 1.49
WHITE, GREY = '#8c8984', '#716e6c'      # the chariot pair: two dapple greys, one a little darker
VOX = .0125        # fineness of the skin
SHAPE = {}         # finished skin shapes, so a second horse costs nothing

# joints of a standing horse, seen from the side (x, z)
FORE = ((.345, .80), (.235, .545), (.265, .295), (.262, .120), (.302, .040))      # shoulder, elbow, knee, fetlock, hoof
HIND = ((-.350, .80), (-.215, .580), (-.462, .400), (-.462, .135), (-.420, .040))  # hip, stifle, hock, fetlock, hoof
NECK, POLL, DOCK = (.36, .84), (.640, 1.205), (-.500, .900)
shift = lambda x: x + .05 * np.clip(-np.asarray(x) / .25, 0, 1)      # brings the hindquarters in: seen from above a horse looks longer than it is
HIND, DOCK = tuple((float(shift(x)), z) for x, z in HIND), (float(shift(DOCK[0])), DOCK[1])
lean = lambda a, b: math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))      # how far a leg bone points forward of straight down
PLACE = {'FL': (FORE, .088), 'FR': (FORE, -.088), 'RL': (HIND, .098), 'RR': (HIND, -.098)}
REST = {'F': [lean(a, b) for a, b in zip(FORE, FORE[1:])], 'R': [lean(a, b) for a, b in zip(HIND, HIND[1:])]}

# trunk: x, z, half width, half depth
TRUNK = [(-.520, .81, .040, .060), (-.490, .805, .095, .110), (-.42, .805, .138, .155), (-.31, .808, .152, .177), (-.17, .795, .142, .160), (0, .762, .154, .178),
         (.14, .744, .150, .203), (.26, .754, .120, .238), (.36, .762, .106, .206), (.430, .750, .085, .155), (.475, .735, .045, .085)]
TRUNK = [(float(shift(r[0])), *r[1:]) for r in TRUNK]; TRUNK0 = [(r[0] - .05 * min(1, max(0, -r[0]) / .20), *r[1:]) for r in TRUNK]
# head: distance from the poll towards the nose, forehead side, jaw side, half width
SKULL = [(-.045, .035, -.030, .028), (.02, .066, -.062, .050), (.09, .076, -.104, .060), (.155, .070, -.108, .053), (.225, .057, -.060, .040), (.295, .047, -.034, .034),
         (.345, .045, -.038, .037), (.385, .034, -.038, .033), (.402, .014, -.022, .020)]
HU, HN = Vector((.62, 0, -.785)), Vector((.785, 0, .62))      # along the face; out of the forehead
onhead = lambda s, f, y=0: Vector((POLL[0], 0, POLL[1])) + HU * s + HN * f + Vector((0, y, 0))


def solid(rings, y=0, seg=16, sub=4, tilt=0):
    """Closed flesh along a side-view path of (x, z, half width, half depth). tilt moves the lower end sideways."""
    q = spline(rings, sub); v, f = [], []; n = len(q)
    for i, (x, z, w, h) in enumerate(q):
        a, b = q[max(i - 1, 0)], q[min(i + 1, n - 1)]; t = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized(); up = t.cross(Vector((0, 1, 0)))
        v += [Vector((x, y + tilt * i / n + w * math.cos(g), z)) + up * h * math.sin(g) for g in (2 * math.pi * s / seg for s in range(seg))]
    f = [(i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s) for i in range(n - 1) for s in range(seg)]
    return v, f + [tuple(range(seg))[::-1], tuple(range(len(v) - seg, len(v)))]


def lump(x, y, z, a, b, c, turn=0, seg=14):
    """A muscle: an egg with half sizes a (long), b (across), c, its long side `turn` degrees above level."""
    v, f, n = [], [], seg // 2; ca, sa = math.cos(R(turn)), math.sin(R(turn))
    for i in range(n + 1):
        for s in range(seg):
            t, g = math.pi * i / n, 2 * math.pi * s / seg; p, q, r = a * math.cos(t), b * math.sin(t) * math.cos(g), c * math.sin(t) * math.sin(g)
            v.append(Vector((x + p * ca - r * sa, y + q, z + p * sa + r * ca)))
    return v, [(i * seg + s, (i + 1) * seg + s, (i + 1) * seg + (s + 1) % seg, i * seg + (s + 1) % seg) for i in range(n) for s in range(seg)]


def flesh():
    """Every muscle, one-unit horse."""
    P = [solid(TRUNK0, seg=28), solid([(.25, .77, .085, .215), (.355, .85, .088, .195), (.455, .955, .068, .150), (.545, 1.065, .053, .115), (.610, 1.150, .046, .094), (.655, 1.215, .042, .076)], seg=22)]
    hd = []
    for s, a, b, w in SKULL:
        c = onhead(s, (a + b) / 2); hd.append((c.x, c.z, w, (a - b) / 2))
    P.append(solid(hd, seg=20))
    P += [lump(.30, 0, .955, .13, .045, .045, -14)]                                                          # withers
    for y in (1, -1):
        for s, f, yy, r in ((.13, -.050, .034, .047), (.085, .034, .046, .020), (.352, .020, .026, .017)):          # jowl, brow, nostril
            c = onhead(s, f, y * yy); P.append(lump(*c, r, r * .75, r))
        P += [lump(.335, y * .080, .810, .160, .050, .062, 62), lump(.400, y * .072, .690, .075, .052, .058, -35),   # shoulder blade, point of shoulder
              lump(.262, y * .092, .655, .120, .050, .062, 48), lump(.385, y * .042, .675, .085, .044, .050, 66),    # triceps, breast
              lump(-.330, y * .080, .865, .150, .075, .095, -12), lump(-.410, y * .083, .700, .200, .052, .074, 78), # croup, buttock
              lump(-.265, y * .100, .690, .150, .058, .085, 62), lump(-.03, y * .072, .735, .22, .088, .125, 6)]     # thigh, ribs
        P.append(solid([(.350, .80, .040, .080), (.300, .68, .050, .090), (.252, .575, .052, .080), (.252, .500, .048, .066), (.258, .430, .040, .052), (.264, .360, .030, .038), (.268, .318, .031, .036),
                        (.268, .285, .032, .036), (.264, .245, .024, .028), (.262, .200, .021, .026), (.261, .155, .022, .028), (.262, .122, .028, .034), (.276, .092, .022, .025), (.290, .062, .027, .030)], y * .088, tilt=-y * .008))
        P.append(solid([(.288, .066, .028, .030), (.295, .045, .032, .036), (.308, .0, .038, .046)], y * .081))
        P.append(solid([(-.335, .84, .050, .110), (-.310, .75, .066, .145), (-.285, .660, .066, .130), (-.295, .585, .060, .105), (-.340, .518, .050, .082), (-.398, .457, .037, .056), (-.445, .410, .030, .043),
                        (-.464, .365, .029, .040), (-.464, .310, .024, .031), (-.462, .240, .022, .028), (-.460, .175, .022, .029), (-.460, .138, .028, .035), (-.444, .102, .022, .026), (-.430, .066, .027, .030)], y * .098, tilt=-y * .012))
        P.append(solid([(-.432, .068, .028, .030), (-.425, .045, .032, .035), (-.412, .0, .037, .045)], y * .087))
        P += [lump(-.484, y * .092, .425, .040, .018, .020, 62), lump(-.215, y * .098, .588, .050, .040, .055, 60)]    # point of hock, stifle
    return P


def skin_shape():
    """Fuse the muscles into one smooth surface. Gives points, faces, outward normals and how hollow each spot is."""
    if SHAPE: return SHAPE['v'], SHAPE['f'], SHAPE['hollow']
    v, f = [], []
    for a, b in flesh(): f += [tuple(i + len(v) for i in q) for q in b]; v += [Vector((shift(p[0]), p[1], p[2])) * H for p in a]
    o = mesh(v, f, mat('#808080')); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = VOX
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.vertices); v = np.empty(n * 3); e.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    f = [tuple(p.vertices) for p in e.polygons]; ed = np.empty(len(e.edges) * 2, int); e.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); bpy.data.objects.remove(o)
    deg = np.bincount(ed.ravel(), minlength=n)[:, None]

    def soft(x, k):
        for _ in range(k):
            s = np.zeros_like(x)
            for c in range(x.shape[1]): s[:, c] = np.bincount(ed[:, 0], x[ed[:, 1], c], n) + np.bincount(ed[:, 1], x[ed[:, 0], c], n)
            x = x * .4 + .6 * s / np.maximum(deg, 1)
        return x
    v = soft(v, 3); big = soft(v, 28); q = np.array([(a[0], a[1], a[2]) for a in f]); fn = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]); nn = np.zeros_like(v)
    for k in range(3): np.add.at(nn, q[:, k], fn)
    nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; hollow = soft(((big - v) * nn).sum(1)[:, None], 3)[:, 0]
    SHAPE.update(v=v, f=f, hollow=hollow); return v, f, hollow


C_ = lambda h, k=1: np.array(lin(h)) * k
DYE = {k: C_(v) for k, v in dict(indigo='#20407c', deep='#142650', madder='#96301a', turmeric='#eba41c', saffron='#e8761a', leaf='#3f7a2c', teal='#12696a', cream='#f6e9c6', white='#fffaf0', gold='#e8ac34', bronze='#c98a30',
       dark='#2a170d', leather='#6e3a1a', tan='#a8703a', wood='#7c4420', pale='#c08748', black='#191210', team=TEAM).items()}
PLAIN = None      # or the colour of a European saddle cloth: then the horse has plain leather tack, no plume, tassels, discs, ribbons or straps over the quarters
CLOTH, METAL, TIMBER = (('#ffffff', .9), ('#ffffff', .30, .55), ('#ffffff', .6))      # painted cloth, bronze, painted wood


class Kit:
    """Many small coloured parts gathered into one mesh, so rich detail stays cheap."""
    def __init__(self): self.v, self.f, self.c = [], [], []

    def rows(self, rows, cols, closed=True):
        i0, n = len(self.v), len(rows[0])
        for r, c in zip(rows, cols): self.v += list(r); self.c += list(c) if np.ndim(c[0]) else [c] * n
        self.f += [(i0 + i * n + s, i0 + i * n + (s + 1) % n, i0 + (i + 1) * n + (s + 1) % n, i0 + (i + 1) * n + s) for i in range(len(rows) - 1) for s in range(n if closed else n - 1)]

    def lathe(self, p, axis, prof, seg=10):
        """Turned shape: (distance along the axis, radius, colour) from one end to the other."""
        p = Vector(p); q = Vector(axis).to_track_quat('Z', 'Y').to_matrix()
        self.rows([[p + q @ Vector((r * math.cos(g), r * math.sin(g), t)) for g in (2 * math.pi * s / seg for s in range(seg))] for t, r, _ in prof], [c for *_, c in prof])

    def ball(self, p, r, c, seg=8): self.lathe(p, (0, 0, 1), [(-r * math.cos(a), r * math.sin(a) + 1e-4, c) for a in (math.pi * k / 5 for k in range(6))], seg)

    def disc(self, p, out, r, rim=DYE['gold'], face=DYE['madder'], seg=12):
        """Bronze disc with a raised rim, an enamelled ring and a boss."""
        self.lathe(p, out, [(-.004, r, rim), (.010, r, rim), (.012, r * .78, rim), (.006, r * .74, face), (.006, r * .44, face), (.010, r * .42, rim), (.018, r * .22, rim), (.020, .0004, rim)], seg)

    def bell(self, p, r): self.lathe(p, (0, 0, -1), [(-r * .6, r * .25, DYE['gold']), (0, r * .7, DYE['gold']), (r * 1.2, r * .95, DYE['gold']), (r * 1.5, r * 1.2, DYE['bronze']), (r * 1.5, r * .3, DYE['dark']), (r * 2.1, r * .25, DYE['dark'])], 8)

    def tassel(self, p, L, r, c, tip=None, down=(0, 0, -1)):
        if PLAIN is not None: return
        self.lathe(p, down, [(-.004, r * .3, DYE['gold']), (r * .6, r * .85, DYE['gold']), (r * 1.3, r * .7, DYE['gold']), (r * 1.3, r * .6, c * .6), (L * .55, r * 1.05, c), (L * .8, r * 1.1, c if tip is None else tip), (L, r * .8, (c if tip is None else tip) * .7), (L, .0005, c * .4)], 7)

    def tube(self, pts, r, col, seg=6, closed=False):
        """col: a colour, or a function of how far along (0..1)."""
        P = [Vector(p) for p in pts]; n = len(P); rows, cols = [], []
        for i in range(n + (1 if closed else 0)):
            p = P[i % n]; d = P[(i + 1) % n] - P[(i - 1) % n] if closed else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; q = d.to_track_quat('Z', 'Y').to_matrix(); rr = r[i % n] if isinstance(r, (list, tuple)) else r
            rows.append([p + q @ Vector((rr * math.cos(g), rr * math.sin(g), 0)) for g in (2 * math.pi * s / seg for s in range(seg))]); cols.append(col(i / n) if callable(col) else col)
        self.rows(rows, cols)

    def make(self, look, parent):
        o = mesh(self.v, self.f, mat(*look, vcol=True), parent, cols=self.c); return o


def fine(pts, sub): return [Vector(p) for p in spline([tuple(p) for p in pts], sub)]


def weave(e, t, seq, field):
    """Cloth colours. e: distance to the edge, t: distance along it; seq: borders from the edge inwards as (width, pattern(t, depth))."""
    out = np.array(field, float); a = 0
    for w, pat in seq:
        k = (e >= a) & (e < a + w); c = pat(t, (e - a) / w) if callable(pat) else np.repeat(pat[None], len(e), 0); out[k] = c[k]; a += w
    return out


pick = lambda k, a, b: np.where(np.asarray(k)[..., None], a, b)
dots = lambda a, b, p: lambda t, d: pick(((t / p) % 1 - .5) ** 2 * p * p + (d - .5) ** 2 * .034 ** 2 < .0125 ** 2, a, b)
zig = lambda a, b, p: lambda t, d: pick(d < 1 - 2 * abs((t / p) % 1 - .5), a, b)
bars = lambda a, b, p: lambda t, d: pick((t / p) % 1 < .5, a, b)


def lattice(x, h, p, ground, line, heart, r=.013, w=.09):
    """Lozenge net with a dot in every mesh."""
    a, b = (x + h * .8) / p, (x - h * .8) / p; fa, fb = abs(a % 1 - .5), abs(b % 1 - .5)
    c = pick((fa > .5 - w) | (fb > .5 - w), line, ground); return pick(fa * fa + fb * fb < (r / p * 1.25) ** 2, heart, c)


step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def paint(v, hollow, coat):
    """Coat colour for each point: dark points on a bay, grey ones on a white horse; hollows between muscles darker."""
    from mathutils.kdtree import KDTree
    p = v / H; p[:, 0] -= .05 * np.clip(-p[:, 0] / .20, 0, 1); x, y, z = p.T; white = coat in (WHITE, GREY); base = np.array(lin(coat)); C = np.repeat(base[None], len(p), 0)
    dark = np.array(lin('#2b2a2e' if white else '#1c130f')); lite = np.array(lin('#d8d3c8' if white else '#d08a42')); nose = np.array(lin('#2c2728' if white else '#2a1c17'))
    mix = lambda t, c: C + (c - C) * t[:, None]
    def line(w, *q):         # a soft furrow along a side-view path
        d = np.full(len(p), 9.); q = np.array(spline(q, 5))
        for a, b in zip(q, q[1:]): t = np.clip(((p[:, ::2] - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(p[:, ::2] - a - t[:, None] * (b - a), axis=1))
        return np.exp(-(d / w) ** 2) * step(abs(y), .02, .07)
    furrow = .9 * line(.014, (.215, .90), (.205, .78), (.185, .66), (.215, .56)) + .55 * line(.012, (.40, .90), (.385, .80), (.335, .70), (.30, .62)) + .8 * line(.016, (-.185, .86), (-.165, .75), (-.155, .63), (-.20, .56))
    furrow += .6 * line(.012, (-.375, .84), (-.385, .72), (-.375, .60), (-.385, .52)) + .5 * line(.012, (.47, .98), (.44, .86), (.455, .74)) + .35 * line(.02, (-.12, .66), (.02, .63), (.17, .62))
    grain = np.sin(x * 31 + 3 * np.sin(z * 23)) * np.sin(z * 37 + 2 * np.sin(y * 29 + x * 17))
    C = mix(step(z, .68, .54) * step(x, -.42, -.12) * step(x, .30, .16) * .32, lite)           # belly
    C = mix(step(z, .86, 1.0) * step(x, .40, .28) * (.30 if white else .55), dark)                          # darker back
    if not white: C = mix(step(z, .90, .80) * step(z, .60, .74) * step(abs(y), .06, .12) * step(x, .30, .20) * .30, lite)     # golden flank
    # dapples: pale rounds in a darker net
    rn = random.Random(5 if coat == GREY else 2); some = np.array(rn.sample(range(len(p)), 6000)); far = []; near = KDTree(6000)
    for i, k in enumerate(some): near.insert(p[k], i)
    near.balance(); used = np.zeros(6000, bool)
    for i, k in enumerate(some):
        if used[i]: continue
        far.append((p[k], rn.uniform(.55, 1.15)))
        for _, j, _ in near.find_range(p[k], .036): used[j] = True
    seeds = KDTree(len(far))
    for i, (c, _) in enumerate(far): seeds.insert(c, i)
    seeds.balance(); dd = np.empty(len(p))
    for i, c in enumerate(p): _, j, q = seeds.find(c); dd[i] = q / far[j][1]
    spot = step(dd, .021, .009); net = step(dd, .017, .027); on = step(z, .50, .68) * (1 - .8 * step(x, .30, .52)) * (.35 + .65 * step(-x, -.22, .10))      # strongest over the quarters
    if white: C *= (1 - .34 * net * on)[:, None]; C = mix(spot * on * .50, np.array(lin('#dcd7cc' if coat == WHITE else '#bdb8b0')))
    else: C *= (1 + .34 * spot * on * step(-x, -.1, .2) - .22 * net * on * step(-x, -.1, .2))[:, None]
    leg = np.where(x > 0, step(z + .02 * grain, .44, .30), step(z + .02 * grain, .50, .36)); C = mix(leg * (.93 if white else .96), dark)
    s = (p - np.array((POLL[0], 0, POLL[1]))) @ np.array(HU); hd = (z > .85) & (x > .55); C = mix(hd * step(s, .25, .36) * (.94 if white else .92), nose)
    if not white:      # a blaze down the face, ending in a snip
        f = (p - np.array((POLL[0], 0, POLL[1]))) @ np.array(HN); w = .010 + .016 * np.exp(-((s - .09) / .035) ** 2) + .006 * np.sin(s * 40); C = mix(hd * step(f, .035, .045) * step(abs(y), w + .006, w) * step(s, .035, .05) * step(s, .37, .33), DYE['white'])
        sock = (x < 0) * (y < 0) * step(z + .012 * np.sin(x * 160), .17, .15); C = mix(sock * .92, DYE['cream'])
    # veins on the shoulder, belly, forearm and gaskin
    vein = sum(line(.0055, *q) for q in (((.30, .60), (.24, .655), (.12, .635), (-.02, .665), (-.10, .64)), ((.36, .74), (.37, .66), (.31, .58), (.29, .46), (.275, .36)), ((.31, .53), (.262, .47), (.255, .38)), ((-.24, .70), (-.27, .60), (-.36, .50), (-.43, .43)), ((-.10, .70), (-.06, .655), (.02, .70))))
    C *= (1 + .24 * np.minimum(vein, 1))[:, None]
    C *= (1 + .05 * grain * (1 - leg))[:, None]
    C *= (np.clip(1 - hollow / H * 90, .40, 1.40) * (1 - .42 * np.minimum(furrow, 1)))[:, None]
    C[z < .055] = lin('#4a4038' if white else '#3a2c22'); k = (x < 0) & (y < 0) & (z < .055) & (not white); C[k] = lin('#a88a5c'); C[(z < .055) & (z > .040)] *= 1.5      # hooves
    return np.clip(C, 0, 1)


class Beast:
    """Flesh, bones, joints. Angles are degrees, forward positive. legs: 'FL', 'FR', 'RL', 'RR'."""
    def __init__(self, kind, coat, root=None, scale=1.):
        before = set(bpy.data.objects); self.kind = kind; white = coat in (WHITE, GREY); self.scale = scale
        self.zc = .74 * H; self.root = joint(root); self.body = joint(self.root, (0, 0, self.zc)); tr = self.tr = joint(self.body, (0, 0, -self.zc))
        self.trunk = [tuple(a * H for a in r) for r in TRUNK]; self.gear, self.keep, self.skins, self.legs = [], [], [], {}
        # joints: each entry is (parent, place in the parent, object). The skin follows the same table.
        self.white = white; self.J = {'trunk': (None, Vector(), tr)}; self.bind = {}
        self.add('neck', 'trunk', Vector((NECK[0], 0, NECK[1])) * H); self.add('head', 'neck', Vector((POLL[0] - NECK[0], 0, POLL[1] - NECK[1])) * H)
        self.add('tail', 'trunk', Vector((DOCK[0], 0, DOCK[1])) * H); self.add('tail1', 'tail', Vector((-.10, 0, -.10)) * H); self.add('tail2', 'tail1', Vector((-.03, 0, -.23)) * H)
        self.neck, self.head, self.tail = (self.J[k][2] for k in ('neck', 'head', 'tail'))
        for n, (pts, y) in PLACE.items():
            par, at, js = 'trunk', Vector((pts[0][0], y, pts[0][1])) * H, []; ab = REST[n[0]]
            for k in range(4):
                self.add(n + str(k), par, at); js.append(self.J[n + str(k)][2]); par, at = n + str(k), Vector((0, 0, -math.dist(pts[k], pts[k + 1]) * H))
            self.legs[n] = (js, tuple(a - b for a, b in zip(ab, [0] + ab)))
        self.ang = {}; self.set_angles({}); self.bind = {k: np.linalg.inv(m) for k, m in self.chain().items()}
        self.surface(coat, white); self.hair(white); self.tack(); self.skeleton()
        self.new(before)

    # -------------------------------------------------------------- joints and skin
    def add(self, name, parent, at): self.J[name] = (parent, at, joint(self.J[parent][2], at))

    def set_angles(self, legs, neck=0, head=0, tail=0, spread=None, side=0, swish=0):
        """Every joint's turn as (sideways roll, forward pitch, sideways bend)."""
        a = self.ang = {k: (0, 0, 0) for k in self.J}; spread = spread or {}
        a.update(neck=(0, neck, side), head=(0, head, side * .3), tail=(swish * .5, -tail, 0), tail1=(swish * .7, -tail * .15, 0), tail2=(swish, -tail * .15, 0))
        for n, (js, rest) in self.legs.items():
            for k, (g, r) in enumerate(zip(tuple(legs.get(n, ())) + (0,) * 4, rest)): a[n + str(k)] = (spread.get(n, 0) if k == 0 else 0, g + r, 0)
        for k, (x, y, z) in a.items():
            if k != 'trunk': self.J[k][2].rotation_euler = (R(x), R(-y), R(z))

    def chain(self):
        """Place of every joint inside the trunk, for the current angles."""
        M = {'trunk': np.eye(4)}
        for k, (par, at, _) in self.J.items():
            if par: x, y, z = self.ang[k]; M[k] = M[par] @ np.array(Matrix.Translation(at) @ Euler((R(x), R(-y), R(z))).to_matrix().to_4x4())
        return M

    def attach(self, o, names, radii, sharp=7):
        """Tie a surface to the nearest bones."""
        v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); B = {k: np.linalg.inv(m)[:3, 3] for k, m in self.bind.items()}; W = []
        ends = {'neck': B['head'], 'head': B['head'] + np.array(HU) * .40 * H, 'tail': B['tail1'], 'tail1': B['tail2'], 'tail2': B['tail2'] + np.array((0, 0, -.35)) * H}
        for k, r in zip(names, radii):
            if k == 'trunk': A = np.array(self.trunk); c = np.interp(v[:, 0], A[:, 0], A[:, 1]); xx = np.clip(v[:, 0], A[1, 0], A[-2, 0]); d = np.sqrt(((v[:, 0] - xx) / (r * .6)) ** 2 + (v[:, 1] / np.interp(xx, A[:, 0], A[:, 2])) ** 2 + ((v[:, 2] - c) / np.interp(xx, A[:, 0], A[:, 3])) ** 2)
            else:
                a, b = B[k], ends.get(k); mask = 1
                if b is None: b = B[k[:2] + str(int(k[2]) + 1)] if k[2] < '3' else a + (np.array((PLACE[k[:2]][0][4][0], PLACE[k[:2]][1], PLACE[k[:2]][0][4][1])) * H - a) * 1.3; mask = step(v[:, 1] * (1 if k[1] == 'L' else -1), 0, .05)
                t = np.clip(((v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.linalg.norm(v - a - t[:, None] * (b - a), axis=1) / r
                if k[2:] == '0': d = d + .5 * step(v[:, 2], a[2] - .06, a[2] + .08)
                if k == 'neck': d = d + 1.0 * step(-(v - a) @ ((b - a) / np.linalg.norm(b - a)), -.10, .06)
                W.append(np.exp(-sharp * d) * mask); continue
            W.append(np.exp(-sharp * d))
        W = np.array(W) + 1e-12; W /= W.sum(0); self.skins.append((o, np.c_[v, np.ones(len(v))], names, W)); return o

    def surface(self, coat, white):
        v, f, hollow = skin_shape(); o = mesh(v, f, mat('#ffffff', .42, vcol=True, noise=.08, scale=9), self.tr, cols=paint(v, hollow, coat)); self.flesh = o
        next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .34
        names = ['trunk', 'neck', 'head'] + [n + str(k) for n in PLACE for k in range(4)]; rad = lambda n: (.085, .055, .028, .030) if n[0] == 'F' else (.115, .062, .030, .030)
        self.attach(o, names, [.12 * H, .10 * H, .07 * H] + [r * H for n in PLACE for r in rad(n)])

    def hair(self, white):
        """Mane, forelock and tail, all made of separate locks."""
        rn = random.Random(3); tones = [mat(c, .77) for c in (('#2e2c30', '#48454a', '#6a666a') if white else ('#17110e', '#2b1f18', '#0e0a09'))]
        for m in tones: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .2
        crest = spline([(.265, 1.000), (.335, 1.062), (.420, 1.150), (.505, 1.225), (.575, 1.272), (.625, 1.285)], 6); n = len(crest); locks = {m.name: [] for m in tones}

        ties, ribbon = Kit(), (DYE['turmeric'], DYE['madder'])

        def lock(pts, r): locks[tones[rn.randrange(3)].name].append(([Vector(p) * H for p in pts], r))
        for k in range(46):          # falls mostly to the right, some to the left
            t = k / 45 * (n - 1); i = min(int(t), n - 2); x, z = crest[i] + (crest[i + 1] - crest[i]) * (t - i); s = -1 if k % 3 else 1; L = (.13 if s < 0 else .10) * (.75 + .5 * rn.random()) * (.6 + .4 * math.sin(math.pi * min(1, .15 + k / 50))); b = -.03 - .03 * rn.random()
            w = .022 + .045 * (1 - k / 45)
            if s < 0:      # gathered into tied tails
                g = k // 6; m = (g * 6 + 2.5) / 45 * (n - 1); j = min(int(m), n - 2); X, Z = crest[j] + (crest[j + 1] - crest[j]) * (m - j); L = .150 - .012 * g + .006 * (k % 3); wt = .024 + .045 * (1 - (g * 6 + 2) / 45); o = (k % 6 - 2.5) * .004
                lock([(x + .008, .006, z - .020), (x, -.012, z + .012), (x + (X - x) * .3 - .012, -(wt + .012), z - .035), (X - .022 + o * .5, -(wt + .030), Z - L * .55), (X - .030 + o * 2.4, -(wt + .034), Z - L * .8), (X - .034 + o * 1.5, -(wt + .030), Z - L)], [.012, .017, .015, .009, .012, .003])
                if k % 6 == 4:
                    a = Vector((X - .022, -(wt + .031), Z - L * .55)) * H
                    for q in range(3): PLAIN is None and ties.ball(a + Vector((-.002, 0, .010 - .011 * q)), .0185, (DYE['gold'] if q == 1 else ribbon[g % 2]))
            else: lock([(x + .008, -s * .006, z - .020), (x, s * .010, z + .010), (x + b * .4, s * (w + .012), z - L * .35), (x + b * .6 + .012, s * (w + .024), z - L * .75), (x + b + .016, s * (w + .022), z - L)], [.012, .016, .015, .011, .003])
        for y in (-.014, 0, .013): a, b, c, d = (onhead(s, f, y * q) for s, f, q in ((-.03, .045, 1), (0, .082, 1), (.05, .088, 1.5), (.10 + abs(y), .083, 1.8))); lock([a, b, c, d], [.010, .013, .010, .003])
        self.mane = self.fuse(locks, tones, ['trunk', 'neck', 'head'], [.12 * H, .10 * H, .07 * H]); locks = {m.name: [] for m in tones}
        for k in range(26):
            a = 2 * math.pi * k / 26 * 2.4; q = .35 + .65 * (k / 26); c, s = math.cos(a) * q, math.sin(a) * q; L = .50 + .10 * rn.random(); X, Z = DOCK
            lock([(X + .035, s * .014, Z + .006 + c * .012), (X - .045, s * .026, Z - .022 + c * .020), (X - .092 + c * .024, s * .036, Z - .115), (X - .108 + c * .042, s * .046, Z - .27), (X - .118 + c * .046, s * .046, Z - .40), (X - .128 + c * .026, s * .024, Z - L)], [.014, .017, .019, .019, .014, .003])
        self.gear.append(self.attach(ties.make(CLOTH, self.tr), ['trunk', 'neck', 'head'], [.12 * H, .10 * H, .07 * H], 6)); knot = Kit()
        for q in range(4 if PLAIN is None else 0): knot.lathe(Vector((X - .094 - .004 * q, 0, Z - .125 - .014 * q)) * H, (-.25, 0, -1), [(-.009, .050, DYE['gold']), (0, .056, (DYE['team'], DYE['gold'])[q % 2]), (.009, .052, (DYE['team'], DYE['gold'])[q % 2])], 12)
        for s in (1, -1) if PLAIN is None else (): knot.tube([Vector(q) * H for q in ((X - .11, s * .04, Z - .15), (X - .125, s * .058, Z - .20), (X - .118, s * .062, Z - .28), (X - .13, s * .058, Z - .33))], [.012, .014, .016, .004], lambda t: DYE['team'] if t < .7 else DYE['gold'], 6)
        self.gear.append(self.attach(knot.make(CLOTH, self.tr), ['trunk', 'tail', 'tail1', 'tail2'], [.05 * H] * 4, 6))
        self.brush = self.fuse(locks, tones, ['trunk', 'tail', 'tail1', 'tail2'], [.05 * H, .05 * H, .05 * H, .05 * H])

    def fuse(self, locks, tones, names, radii):
        out = []
        for m in tones:
            v, f = [], []
            for pts, r in locks[m.name]:
                q = spline([(*p, a * H) for p, a in zip(pts, r)], 3); i0 = len(v)
                for i, p in enumerate(q):
                    d = Vector(q[min(i + 1, len(q) - 1)][:3]) - Vector(q[max(i - 1, 0)][:3]); a = d.to_track_quat('Z', 'Y').to_matrix(); v += [Vector(p[:3]) + a @ Vector((p[3] * math.cos(g), p[3] * math.sin(g), 0)) for g in (2 * math.pi * s / 5 for s in range(5))]
                f += [(i0 + i * 5 + s, i0 + i * 5 + (s + 1) % 5, i0 + i * 5 + 5 + (s + 1) % 5, i0 + i * 5 + 5 + s) for i in range(len(q) - 1) for s in range(5)]
            if v: out.append(self.attach(mesh(v, f, m, self.tr), names, radii, 6))
        return out

    # -------------------------------------------------------------- parts fixed to the head, and the bones
    def tack(self):
        hd = self.head; self.ears = {}; dark = mat('#0d0908', .35)
        P0 = Vector((POLL[0], 0, POLL[1])); at = lambda s, f, y=0: (onhead(s, f, y) - P0) * H
        C = self.flesh.data.color_attributes['col'].data; v = self.skins[0][1][:, :3] / H; k = int(np.argmin(((v - np.array(onhead(.02, .06, .02))) ** 2).sum(1))); c = C[k].color; m = bpy.data.materials.new('ear'); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = .7
        for y in (1, -1):
            a, e = at(-.012, .035, y * .030), at(-.085, .062, y * .042); u = (e - a).normalized(); s = u.cross(Vector((0, 1, 0))).normalized(); w = Vector((0, 1, 0)); vv = []
            for t, r in ((0, .017), (.25, .023), (.55, .021), (.82, .012), (1, .001)): vv += [a + (e - a) * t + (s * r * .75 * math.cos(g) + w * r * math.sin(g)) * H for g in (2 * math.pi * q / 8 for q in range(8))]
            j = joint(hd, a); self.ears[y] = j; o = Vector(a)
            mesh([q - o for q in vv], [(i * 8 + q, i * 8 + (q + 1) % 8, i * 8 + 8 + (q + 1) % 8, i * 8 + 8 + q) for i in range(4) for q in range(8)], m, j)
            rod((e - a) * .2 - s * .009 * H + HN * .008 * H, (e - a) * .75 + HN * .012 * H, .010 * H, dark, j, .003, 6)
            ball(.0135 * H, dark, hd, at(.092, .036, y * .058), seg=10); ball(.0075 * H, dark, hd, at(.362, .020, y * .037), (1, .6, 1.3), seg=8)
        rnd_ = lambda s, f, b, w, n=24: [at(s, (f + b) / 2 + (f - b) / 2 * math.sin(a), w * math.cos(a)) for a in (2 * math.pi * q / n for q in range(n))]
        T, B = Kit(), Kit(); D = DYE; band = lambda a, b, k: lambda t: a if int(t * k) % 2 else b; hue = D['saffron'] if self.white else D['madder']; alt = D['teal'] if self.white else D['turmeric']
        if PLAIN is not None: D = {**D, **{k: D['leather'] * .55 for k in ('madder', 'saffron', 'cream', 'team', 'gold', 'turmeric', 'teal', 'leather')}}; hue = alt = D['leather']
        T.tube(rnd_(.262, .064, -.058, .049), .0125 * H, band(hue, D['cream'], 12), closed=True); T.tube(rnd_(.240, .066, -.062, .049), .006 * H, D['gold'], closed=True)      # noseband
        brow = fine([at(.030, .074, y) for y in (-.062, -.03, 0, .03, .062)], 4); T.tube(brow, .013 * H, band(D['team'], D['gold'], 8))
        self.bit = {}
        for y in (1, -1):
            T.tube(fine([at(-.015, .015, y * .048), at(.06, -.010, y * .072), at(.16, -.012, y * .068), at(.262, -.006, y * .050), at(.318, -.012, y * .043)], 5), .0105 * H, band(D['leather'], hue, 14))
            T.tube(fine([at(.0, .02, y * .050), at(.05, -.05, y * .064), at(.08, -.10, y * .040), at(.085, -.116, 0)], 3), .009 * H, D['leather'])
            B.disc(at(.030, .046, y * .066), (0, y, 0), .029 * H, face=D['team'] if self.white else D['teal']); B.disc(at(.262, -.006, y * .054), (0, y, 0), .019 * H, face=alt); B.disc(at(.318, -.012, y * .047), (0, y, 0), .017 * H, face=D['dark']); self.bit[y] = at(.318, -.012, y * .050)
            T.tassel(at(.040, .020, y * .076), .085 * H, .013 * H, D['team'], D['cream'])
        B.disc(at(.085, .084), HN, .024 * H, face=hue); PLAIN is None and B.lathe(at(.12, .080), HU, [(0, .004, D['gold']), (.012, .013, D['gold']), (.045, .008, D['gold']), (.06, .001, D['gold'])], 8)     # frontlet
        T.tassel(at(.085, -.116), .15 * H, .022 * H, D['white'] if not self.white else D['madder'], hue if not self.white else D['turmeric'])          # yak-hair tuft under the throat
        root = at(-.028, .050); PLAIN is None and B.lathe(root - HN * .012, HN * .8 - HU * .6, [(0, .022, D['gold']), (.02, .026, D['gold']), (.035, .016, D['bronze']), (.055, .022, D['gold']), (.06, .010, D['gold'])], 10); root += (HN * .8 - HU * .6).normalized() * .055
        for k, (a, L) in enumerate(() if PLAIN is not None else ((0, .20), (-.5, .185), (.5, .185), (-1, .15), (1, .15), (0, .13))):         # plume
            up = (HN * .8 - HU * .6).normalized(); e = Vector((0, 1, 0)); q = [root, root + (up * .4 + e * .10 * a) * L, root + (up * .82 + e * .26 * a - Vector((.14, 0, 0))) * L, root + (up + e * .40 * a - Vector((.45, 0, 0))) * L]
            T.tube(fine(q, 3), [.008, .012, .015, .017, .019, .020, .019, .016, .012, .002], lambda t, k=k: (D['team'] if t < .62 else D['cream'] if t < .8 else alt) if k < 5 else D['gold'], 6)
        self.gear += [T.make(CLOTH, hd), B.make(METAL, hd)]

    def skeleton(self):
        tr = self.tr; bone = mat('#eadfc2', .8); hollow = mat('#2a1d12', 1); T = []; add = lambda o: T.append(o[0] if isinstance(o, tuple) else o); S = lambda q: [Vector(p) * H for p in q]
        A = np.array(TRUNK); at_x = lambda x: [np.interp(x, A[:, 0], A[:, c]) for c in (1, 2, 3)]; top = lambda x: at_x(x)[0] + at_x(x)[2]
        xs = np.linspace(-.50, .40, 24); add(tube(S([(x, 0, top(x) - .055) for x in xs]), .017 * H, bone, tr))
        for x in xs[2:]: add(rod(*S([(x, 0, top(x) - .05), (x - .012, 0, top(x) - (.012 if x < .1 else -.004))]), .008 * H, bone, tr, seg=6))          # spines of the back
        add(sweep([(x * H, z * H, w * H * .60, h * H * .60) for x, z, w, h in ((-.10, .77, .10, .12), (.05, .735, .15, .19), (.2, .735, .14, .22), (.33, .75, .09, .19))], hollow, tr))
        for x in np.linspace(-.12, .33, 11):
            z, w, h = at_x(x); k = (x + .12) / .45
            for y in (1, -1): add(tube(S([(x - .10 * (1 - k * .6) * (1 - math.sin(R(a))) / 1.6, y * w * .90 * math.cos(R(a)), z + (h - .03) * .92 * math.sin(R(a))) for a in (84, 60, 32, 0, -30, -52 - 26 * k)]), .0095 * H, bone, tr, seg=6))
        add(tube(S([(.02, 0, .565), (.20, 0, .515), (.36, 0, .56), (.44, 0, .68)]), .016 * H, bone, tr))                                                 # breastbone
        for y in (1, -1): add(tube(S([(-.24, y * .115, .915), (-.30, y * .075, .90), (-.36, y * .085, .81), (-.47, y * .05, .76)]), [.030 * H, .034 * H, .032 * H, .018 * H], bone, tr))   # hips
        add(tube(S([(-.50, 0, .885), (-.56, 0, .86), (-.60, 0, .76), (-.61, 0, .62)]), [.013 * H, .012 * H, .009 * H, .004 * H], bone, tr))
        for n, (js, _) in self.legs.items():
            pts = PLACE[n][0]; f = n[0] == 'F'
            for k, j in enumerate(js):
                L = math.dist(pts[k], pts[k + 1]) * H; r = ((.018, .017, .013, .013) if f else (.022, .017, .014, .013))[k] * H
                add(rod((0, 0, 0), (0, 0, -L), r, bone, j, r * .85, 8)); add(ball(r * 1.55, bone, j, seg=8)); add(ball(r * 1.35, bone, j, (0, 0, -L + r * .6), seg=8))
                if k == 3: add(loft([(-L * .7, .020 * H, .022 * H), (-L - .038 * H, .040 * H, .034 * H)], mat('#6b5a45', .8), j, sub=1, seg=10))
            if f: y = PLACE[n][1]; add(mesh(S([(.345, y, .80), (.30, y * .75, .955), (.20, y * .75, .93), (.315, y, .79)]) + S([(.345, y * 1.12, .80), (.30, y * .87, .955), (.20, y * .87, .93), (.315, y * 1.12, .79)]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], bone, tr))
        nk = [Vector((x, 0, z)) * H for x, z in ((.38, .82), (.42, .90), (.48, 1.00), (.54, 1.09), (.59, 1.16), (.63, 1.215))]; N0 = Vector((NECK[0], 0, NECK[1])) * H; add(tube([p - N0 for p in nk], .024 * H, bone, self.neck))
        for a, b in zip(nk, nk[1:]): add(ball(.034 * H, bone, self.neck, (a + b) / 2 - N0, (.9, 1, .9), seg=8))
        P0 = Vector((POLL[0], 0, POLL[1])); hd = self.head
        def along(rows, m): add(sweep([((onhead(s, (a + b) / 2) - P0).x * H, (onhead(s, (a + b) / 2) - P0).z * H, w * H, (a - b) / 2 * H) for s, a, b, w in rows], m, hd, seg=12))
        along([(-.03, .03, -.02, .024), (.03, .058, -.035, .044), (.10, .064, -.030, .050), (.17, .052, -.022, .034), (.28, .036, -.014, .024), (.37, .022, -.020, .020)], bone)
        along([(.05, -.045, -.070, .040), (.12, -.052, -.098, .036), (.20, -.042, -.066, .024), (.36, -.026, -.042, .016)], bone)
        for y in (1, -1): add(ball(.021 * H, hollow, hd, (onhead(.095, .030, y * .042) - P0) * H, seg=8))
        self.bones = {o.name for o in T}

    def new(self, before):
        self.meshes = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']; self.co = {}
        for o in self.meshes:
            a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); self.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]

    def touch(self, c, d):
        """Where a line from inside the body in direction d leaves the coat."""
        from mathutils.bvhtree import BVHTree
        if 'tree' not in SHAPE: v, f, _ = skin_shape(); SHAPE['tree'] = BVHTree.FromPolygons([tuple(p) for p in v], f)
        c, d = Vector(c), Vector(d).normalized(); return SHAPE['tree'].ray_cast(c + d * 2 * H, -d)[0] or c + d * .15 * H

    def strap(self, x, z, turn, wide, pattern, grow=.006, n=110):
        """A flat strap round the body, in a plane leaning `turn` degrees forward at the top. pattern(distance along, across 0..1) gives colours. Returns the middle line and outward directions."""
        t = R(turn); up, ax = Vector((math.sin(t), 0, math.cos(t))), Vector((math.cos(t), 0, -math.sin(t))); c = Vector((x, 0, z)) * H; K = Kit(); rows, mid, out = [], [], []
        for k in range(n):
            a = 2 * math.pi * k / n; d = Vector((0, math.cos(a), 0)) + up * math.sin(a); p = self.touch(c, d); m = p + d * (grow + .010); mid.append(m); out.append(d); rows.append([p + d * (grow + g) + ax * wide * s for s, g in ((-.5, -.012), (-.5, .008), (-.3, .011), (-.1, .011), (.1, .011), (.3, .011), (.5, .008), (.5, -.012))])
        L = np.r_[0, np.cumsum([(mid[(k + 1) % n] - mid[k]).length for k in range(n)])]; w = np.array((.02, .02, .22, .42, .58, .78, .98, .98))
        K.rows(rows + rows[:1], [pattern(np.full(8, s), w) for s in L]); self.gear.append(K.make(CLOTH, self.tr)); return mid, out

    def cloth(self, x0, x1, reach, design, grow, flare=0, fold=.007, fringe=None, step_=.0125):
        """A cloth over the back between two stations, following the body down to `reach` degrees below level.
        design(x, h, e, t) gives its colours: along the back, up from the hem, to the nearest edge, along that edge."""
        if PLAIN is not None:
            if design is quilt: return
            x0, x1, reach, fringe, design = -.25, .22, 14, None, lambda x, h, e, t: weave(e, t, ((.030, DYE['team']), (.012, DYE['cream'])), np.repeat(C_(PLAIN)[None], len(x), 0))
        A = np.array(self.trunk); rows = []; n = 100; cols = int((x1 - x0) / step_) + 1
        for x in np.linspace(x0, x1, cols):
            z, row = np.interp(x, A[:, 0], A[:, 1]), []
            for s in range(n + 1):
                a = R(-reach + (180 + 2 * reach) * s / n); d = Vector((0, math.cos(a), math.sin(a))); row.append(self.touch((x, 0, z), d) + d * grow)
            for q in (range(n // 2, -1, -1), range(n // 2, n + 1)):          # below the widest point it hangs straight, in soft folds
                y = 0
                for s in q: y = max(y, abs(row[s].y)); dn = max(0, z - row[s].z); row[s].y = math.copysign(y + flare * dn + fold * (1 + math.sin(x * 62 + (0 if s < n / 2 else 2))) * min(1, dn / .10), row[s].y if abs(row[s].y) > 1e-4 else n / 2 - s)
            rows.append(row)
        P = np.array([[tuple(p) for p in r] for r in rows]); seg = np.linalg.norm(np.diff(P, axis=1), axis=2); L = np.c_[np.zeros(cols), np.cumsum(seg, 1)]; h = np.minimum(L, L[:, -1:] - L); X = P[..., 0]; ex = np.minimum(X - x0, x1 - X); e = np.minimum(ex, h)
        c = design(X.ravel(), h.ravel(), e.ravel(), np.where(ex < h, h, X - x0).ravel()).reshape(cols, n + 1, 3); K = Kit(); K.rows([list(r) for r in rows], [list(q) for q in c], closed=False)
        edge = [Vector(p) for p in list(P[0]) + list(P[1:-1, -1]) + list(P[-1][::-1]) + list(P[1:-1, 0][::-1])]; K.tube(edge, .009, DYE['gold'] if PLAIN is None else DYE['cream'], 5, closed=True)
        if fringe:
            for k in range(0, cols, 2):
                for p in (P[k, 0], P[k, -1]): K.tassel(p, .062, .0125, fringe[(k // 2) % len(fringe)])
            for x in (0, cols - 1):
                for p in (P[x, 0], P[x, -1]): K.tassel(p, .12, .024, DYE['team'], DYE['cream'])
        self.gear.append(K.make(CLOTH, self.tr)); return rows

    def crupper(self, x0, hue, alt):
        """Straps from the cloth over the quarters to the tail, with hanging discs and tassels. They move with the skin."""
        if PLAIN is not None: return
        K, B = Kit(), Kit(); N = ['trunk'] + [n + '0' for n in ('RL', 'RR')] + ['tail']; rad = [.12 * H, .115 * H, .115 * H, .05 * H]; band = lambda t: hue if int(t * 26) % 3 else DYE['gold']
        for s in (1, -1):
            low = [self.touch((x * H, 0, z * H), (g, s, 0)) + Vector((0, s * .010, 0)) for x, z, g in ((x0, .77, 0), (x0 - .07, .755, 0), (x0 - .14, .745, 0), (-.40, .74, -.25), (-.43, .745, -.9))]; K.tube(fine(low, 6), .016, band)
            top = [self.touch((x * H, 0, .78 * H), (0, s * y, 1)) + Vector((0, 0, .008)) for x, y in ((x0, .55), (x0 - .08, .45), (x0 - .16, .32), (-.44, .10))]; K.tube(fine(top, 6), .012, band)
            drop = [self.touch((x * H, 0, .78 * H), (0, s, g)) + Vector((0, s * .010, 0)) for x, g in ((x0 - .10, .9), (x0 - .105, .5), (x0 - .11, .15), (x0 - .11, -.16))]; K.tube(fine(drop, 5), .013, band)
            for p in (low[1], low[2], low[3]): B.disc(p + Vector((0, s * .012, 0)), (0, s, .1), .030, face=alt); K.tassel(p + Vector((0, s * .014, -.030)), .10, .017, DYE['team'], DYE['cream'])
            B.disc(drop[1] + Vector((0, s * .012, .006)), (0, s, .5), .032, face=DYE['team'])
        self.gear += [self.attach(K.make(CLOTH, self.tr), N, rad, 6), self.attach(B.make(METAL, self.tr), N, rad, 6)]

    def collar(self, x, z, turn, wide, pattern, hue, alt, every=9):
        """Breast strap hung with discs, bells and tassels."""
        if PLAIN is not None: self.strap(x, z, turn, wide * .55, lambda s, w: np.repeat((DYE['leather'] * .6)[None], len(w), 0)); return
        mid, out = self.strap(x, z, turn, wide, pattern); K, B = Kit(), Kit(); n = len(mid)
        for k in range(n // 2 + 4, n - 3, every // 2):
            p, d = mid[k], out[k]; q = (k - n // 2 - 4) // (every // 2)
            if q % 2 == 0: B.disc(p + d * .006, d, wide * .62, face=(alt, DYE['team'])[(q // 2) % 2]); K.tassel(p + d * .012 + Vector((0, 0, -wide * .6)), .085, .016, hue if q % 4 else DYE['team'], DYE['cream'])
            else: B.bell(p + d * .014 + Vector((0, 0, -wide * .75)), .018)
        self.gear += [K.make(CLOTH, self.tr), B.make(METAL, self.tr)]

    def saddle(self, hue, x0=-.20, x1=.23):
        """Raised bows of a wooden saddle, before and behind the rider."""
        K = Kit()
        for x, up, lean_ in ((x0, .075, -.03), (x1, .060, .02)):
            pts = [self.touch((x, 0, .78 * H), (0, math.cos(a), math.sin(a))) + Vector((lean_ * math.sin(a), 0, .030 + up * max(0, math.sin(a)) ** 6)) for a in (R(q) for q in range(28, 153, 8))]
            K.tube(pts, .024, lambda t: DYE['leather'] * .5 if PLAIN is not None else DYE['gold'] if abs(t - .5) < .06 or t < .07 or t > .92 else hue, 7)
        self.gear.append(K.make(CLOTH, self.tr))

    def chamfron(self):
        """Iron plate over the face, open round the eyes."""
        P0 = Vector((POLL[0], 0, POLL[1])); f = lambda s, a, b, w: ((onhead(s, (a + b) / 2) - P0).x * H, (onhead(s, (a + b) / 2) - P0).z * H, w * H, (a - b) / 2 * H); m = mat('#a8b3b8', .4, .4); gold = mat('#e0a838', .3, .75)
        o, r = sweep([f(*q) for q in SKULL[1:7]], m, self.head, seg=14, arc=(38, 142), grow=.012); self.gear.append(o)
        for k in (0, 14): self.gear.append(tube([q[k] for q in r], .008, gold, self.head, seg=5))
        for q in (.13, .19, .25): self.gear.append(ball(.016, gold, self.head, (onhead(q, .072) - P0) * H, seg=8))

    def pose(self, legs, pitch=0, roll=0, neck=0, head=0, tail=0, y=0, z=0, spread=None, side=0, x=0, yaw=0, swish=0, ears=(0, 0)):
        """spread: sideways lift of each leg; side: sideways bend of the neck; x, y, z: the body moved ahead, left, up; swish: tail to one side; ears: how far left and right lie back."""
        self.body.rotation_euler = (R(roll), R(pitch), R(yaw)); self.body.location = (x, y, self.zc + z)
        for s, e in zip((1, -1), ears): self.ears[s].rotation_euler = (0, R(-e), R(s * e * .35))
        self.set_angles(legs, neck, head, tail, spread, side, swish); M = {k: m @ self.bind[k] for k, m in self.chain().items()}
        for o, v, names, W in self.skins:
            p = sum(w[:, None] * (v @ M[k][:3].T) for k, w in zip(names, W)); o.data.vertices.foreach_set('co', p.ravel()); o.data.update(); self.co[o.name] = np.c_[p, v[:, 3]]

    def show(self, rot):
        gear = {o.name for o in self.gear}; keep = {o.name for o in self.keep}
        for o in self.meshes: o.hide_render = False if o.name in keep else rot == 4 if o.name in gear else (o.name in self.bones) != (rot >= 3)

    def low(self): return min((self.co[o.name] @ np.array(o.matrix_world)[2]).min() for o in self.meshes if not o.hide_render and len(self.co[o.name]))


# ------------------------------------------------------------------ gaits
# How far each leg bone points forward of straight down through one gallop stride, from the moment the hoof lands.
STEPS = (0, .12, .25, .37, .50, .65, .80, .92)
GALLOP = {'F': ((4, 33, 31, 48), (-14, 6, 4, 58), (-34, -26, -32, 8), (-36, -20, -88, -135), (-24, 18, -88, -130), (-8, 54, -50, -85), (4, 60, 12, -5), (7, 46, 40, 42)),
          'R': ((58, -16, 26, 50), (44, -38, 6, 58), (12, -64, -30, 2), (12, -84, -58, -85), (32, -82, -44, -95), (58, -62, -18, -70), (72, -36, 4, -20), (70, -20, 25, 30))}


def stride(leg, q, amp):
    """Turn of each joint of a fore ('F') or hind ('R') leg, a part q (0..1) into its stride. amp 1 is a full gallop."""
    q %= 1; K = GALLOP[leg]; n = len(K); i = max(k for k in range(n) if STEPS[k] <= q); t0, t1 = STEPS[i], STEPS[i + 1] if i + 1 < n else 1.; t = (q - t0) / (t1 - t0)
    p = [np.array(K[(i + k) % n], float) for k in (-1, 0, 1, 2)]; a = .5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3)
    d = (a - REST[leg]) * amp; return tuple(d - np.r_[0, d[:-1]])


def gait(kind, t, amp, offs):
    """offs: when each hoof (FL, FR, RL, RR) lands, as a part of the stride."""
    return {n: stride(n[0], t - o, amp) for n, o in zip(('FL', 'FR', 'RL', 'RR'), offs)}


def collapse(kind, t, left=True):
    """The forelegs fold, the quarters sink, then the horse rolls on to its side, legs to the left or right. t runs 0..1."""
    a, b = min(1, t / .42), max(0, min(1, (t - .30) / .55)); b = b * b * (3 - 2 * b); w = lambda down, flat: mixed(mixed((0,) * 4, down, a), flat, b ** 2.5); up = 38 * math.sin(math.pi * b)     # half way over, the legs swing clear and the body sinks
    legs = {'FL': w((30, 48, -128, -30), (4, 14, -34, -16)), 'FR': w((22, 30, -104, -30), (12, 24, -58, -30)), 'RL': w((46, -56, 40, 0), (2, -4, 8, -14)), 'RR': w((38, -52, 38, 0), (16, -14, 6, -10))}
    p = dict(legs=legs, pitch=15 * a * (1 - b), roll=87 * b, neck=-30 * a + 4 * b, head=14 * a + 8 * b, y=.06 * b, tail=10 * b, spread={'FL': -17 * b + up, 'RL': -14 * b + up, 'FR': -2 * b + up, 'RR': -2 * b + up}, side=-9 * b)
    if not left:
        flip = lambda q, s: {n[0] + ('R' if n[1] == 'L' else 'L'): s(v) for n, v in q.items()}
        p.update(legs=flip(legs, tuple), spread=flip(p['spread'], lambda v: -v), roll=-p['roll'], side=-p['side'], y=-p['y'])
    return p


# ------------------------------------------------------------------ cloth designs
def riding_cloth(x, h, e, t):
    D = DYE; net = lattice(x, h, .135, D['team'], D['team'] * .30, D['gold'], .019, .085)
    return weave(e, t, ((.014, D['gold']), (.040, dots(D['cream'], D['indigo'], .046)), (.011, D['gold']), (.034, zig(D['turmeric'], D['madder'], .036)), (.011, D['cream'])), net)      # indigo with dots, then red and yellow points, round a team-coloured field


def leopard(x, h, e, t):      # the skin that Alexander's horsemen sat on
    D = DYE; r = ((x / .052 + .5 * (np.floor(h / .046) % 2)) % 1 - .5) ** 2 + ((h / .046) % 1 - .5) ** 2; return weave(e, t, ((.016, D['team']), (.010, D['gold'])), pick((r < .13) & (r > .02), D['tan'] * .16, pick(r <= .02, D['tan'] * .7, D['turmeric'] * .9)))


def quilt(x, h, e, t):
    D = DYE; k = (abs((x + h) / .034 % 1 - .5) > .36) | (abs((x - h) / .034 % 1 - .5) > .36); return weave(e, t, ((.012, D['madder']),), pick(k, D['tan'] * .6, D['cream']))


def yoke_cloth(x, h, e, t):      # plain in the owner's colour, small gold lozenges far apart: the stepped figures it had looked like hooks at the size of the game
    D = DYE; u, v = ((x - .03) / .13) % 1 - .5, (h / .15) % 1 - .5; field = pick(abs(u) + abs(v) < .16, D['gold'], D['team'])
    return weave(e, t, ((.014, D['gold']), (.040, zig(D['saffron'], D['teal'], .040)), (.011, D['gold']), (.026, bars(D['cream'], D['madder'], .030)), (.008, D['gold'])), field)


def rajput_cloth(x, h, e, t):      # gold flowers on the owner's colour, inside saffron points
    D = DYE; u, v = (x / .10 + .5 * (np.floor(h / .085) % 2)) % 1 - .5, (h / .085) % 1 - .5; r = np.hypot(u, v); k = r < .30 * (.72 + .28 * np.cos(np.arctan2(v, u) * 5))
    return weave(e, t, ((.014, D['gold']), (.042, zig(D['saffron'], D['white'], .040)), (.012, D['gold']), (.016, D['deep'])), pick(k, pick(r < .09, D['madder'], D['gold']), D['team']))


def felt_cloth(x, h, e, t):      # appliqued felt: plain cream lozenges on red, a broad edge in the owner's colour. No petals or horns: at the size of the game they fell apart into hooks
    D = DYE; u, v = (x / .16) % 1 - .5, (h / .15) % 1 - .5; k = abs(u) + abs(v) < .24
    return weave(e, t, ((.012, D['cream']), (.052, D['team']), (.012, D['cream'])), pick(k, D['cream'], D['madder']))


def barding(x, h, e, t):      # thick quilted horse coat, stitched in lozenges with a stud at every crossing
    D = DYE; a, b = (x + h * .8) / .085, (x - h * .8) / .085; fa, fb = abs(a % 1 - .5), abs(b % 1 - .5); c = pick((np.floor(a) + np.floor(b)) % 2 == 0, D['team'], D['team'] * .50)
    c = pick((fa > .44) | (fb > .44), D['deep'] * .6, c); return weave(e, t, ((.014, D['gold']), (.030, bars(D['cream'], D['madder'], .045)), (.010, D['gold'])), pick((fa > .36) & (fb > .36), D['gold'], c))


def king_cloth(x, h, e, t):
    D = DYE; return weave(e, t, ((.014, D['gold']), (.036, dots(D['gold'], D['madder'], .040)), (.010, D['gold']), (.030, zig(D['white'], D['deep'], .040)), (.012, D['gold'])), lattice(x, h, .115, D['team'], D['gold'], D['white'], .022, .06))


def strap_saffron(t, d): return pick(abs(d - .5) > .36, DYE['gold'], pick((t / .040) % 1 < .5, DYE['saffron'], DYE['white']))
def strap_red(t, d): return pick(abs(d - .5) > .36, DYE['gold'], dots(DYE['gold'], DYE['madder'], .032)(t, d))
def strap_teal(t, d): return pick(abs(d - .5) > .36, DYE['gold'], pick((t / .036) % 1 < abs(d - .5) * 2, DYE['saffron'], DYE['teal']))
