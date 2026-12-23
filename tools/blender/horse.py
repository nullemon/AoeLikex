"""The horse: flesh, tack, skeleton and gaits. Faces +X.

The flesh is one seamless skin. Rough muscle shapes are fused into a single surface, painted, and bent by the joints
like real skin, so shoulders, knees and hocks have no gaps or balls. All sizes below are for a horse one unit tall at
the withers; H is its real height on the map.
"""
from core import *

H = 1.24           # height at the withers; a man is about 1.49
WHITE = '#b5b0a4'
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


step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def paint(v, hollow, coat):
    """Coat colour for each point: dark points on a bay, grey ones on a white horse; hollows between muscles darker."""
    p = v / H; p[:, 0] -= .05 * np.clip(-p[:, 0] / .20, 0, 1); x, y, z = p.T; white = coat == WHITE; base = np.array(lin(coat)); C = np.repeat(base[None], len(p), 0)
    dark = np.array(lin('#5c5a5a' if white else '#1c130f')); lite = np.array(lin('#c4beb0' if white else '#c98548')); nose = np.array(lin('#4c4645' if white else '#2a1c17'))
    mix = lambda t, c: C + (c - C) * t[:, None]
    def line(w, *q):         # a soft furrow along a side-view path
        d = np.full(len(p), 9.); q = np.array(spline(q, 5))
        for a, b in zip(q, q[1:]): t = np.clip(((p[:, ::2] - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(p[:, ::2] - a - t[:, None] * (b - a), axis=1))
        return np.exp(-(d / w) ** 2) * step(abs(y), .02, .07)
    furrow = .9 * line(.014, (.215, .90), (.205, .78), (.185, .66), (.215, .56)) + .55 * line(.012, (.40, .90), (.385, .80), (.335, .70), (.30, .62)) + .8 * line(.016, (-.185, .86), (-.165, .75), (-.155, .63), (-.20, .56))
    furrow += .6 * line(.012, (-.375, .84), (-.385, .72), (-.375, .60), (-.385, .52)) + .5 * line(.012, (.47, .98), (.44, .86), (.455, .74)) + .35 * line(.02, (-.12, .66), (.02, .63), (.17, .62))
    grain = np.sin(x * 31 + 3 * np.sin(z * 23)) * np.sin(z * 37 + 2 * np.sin(y * 29 + x * 17))
    C = mix(step(z, .68, .54) * step(x, -.42, -.12) * step(x, .30, .16) * .32, lite)           # belly
    C = mix(step(z, .90, 1.0) * (x < .32) * (.25 if white else .35), dark if not white else np.array(lin('#a19d94')))    # darker back
    leg = np.where(x > 0, step(z + .02 * grain, .44, .30), step(z + .02 * grain, .50, .36)); C = mix(leg * (.80 if white else .96), dark)
    s = (p - np.array((POLL[0], 0, POLL[1]))) @ np.array(HU); hd = (z > .85) & (x > .55); C = mix(hd * step(s, .25, .36) * (.8 if white else .92), nose)
    if white:            # dapples over the quarters and shoulders
        d = np.sin(x * 62 + 2.2 * np.sin(z * 41)) * np.sin(z * 58 + 2.2 * np.sin(x * 37 + 1)); C *= (1 + .05 * grain * (1 - leg) + .10 * d * step(z, .5, .62) * (step(-x, .05, .25) + .5 * step(x, .15, .3)))[:, None]
    else: C *= (1 + .05 * grain)[:, None]
    C *= (np.clip(1 - hollow / H * 90, .40, 1.40) * (1 - .42 * np.minimum(furrow, 1)))[:, None]
    C[z < .052] = lin('#5a5048' if white else '#2f2620')      # hooves
    return np.clip(C, 0, 1)


class Beast:
    """Flesh, bones, joints. Angles are degrees, forward positive. legs: 'FL', 'FR', 'RL', 'RR'."""
    def __init__(self, kind, coat, root=None, scale=1.):
        before = set(bpy.data.objects); self.kind = kind; white = coat == WHITE; self.scale = scale
        self.zc = .74 * H; self.root = joint(root); self.body = joint(self.root, (0, 0, self.zc)); tr = self.tr = joint(self.body, (0, 0, -self.zc))
        self.trunk = [tuple(a * H for a in r) for r in TRUNK]; self.gear, self.keep, self.skins, self.legs = [], [], [], {}
        # joints: each entry is (parent, place in the parent, object). The skin follows the same table.
        self.J = {'trunk': (None, Vector(), tr)}; self.bind = {}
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

    def set_angles(self, legs, neck=0, head=0, tail=0, spread=None, side=0):
        """Every joint's turn as (sideways roll, forward pitch, sideways bend)."""
        a = self.ang = {k: (0, 0, 0) for k in self.J}; spread = spread or {}
        a.update(neck=(0, neck, side), head=(0, head, side * .3), tail=(0, -tail, 0), tail1=(0, -tail * .15, 0), tail2=(0, -tail * .15, 0))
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
        v, f, hollow = skin_shape(); o = mesh(v, f, mat('#ffffff', .55, vcol=True, noise=.08, scale=9), self.tr, cols=paint(v, hollow, coat)); self.flesh = o
        next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .22
        names = ['trunk', 'neck', 'head'] + [n + str(k) for n in PLACE for k in range(4)]; rad = lambda n: (.085, .055, .028, .030) if n[0] == 'F' else (.115, .062, .030, .030)
        self.attach(o, names, [.12 * H, .10 * H, .07 * H] + [r * H for n in PLACE for r in rad(n)])

    def hair(self, white):
        """Mane, forelock and tail, all made of separate locks."""
        rn = random.Random(3); tones = [mat(c, .77) for c in (('#8f887c', '#6f6a62', '#aaa396') if white else ('#17110e', '#2b1f18', '#0e0a09'))]
        for m in tones: next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .2
        crest = spline([(.265, 1.000), (.335, 1.062), (.420, 1.150), (.505, 1.225), (.575, 1.272), (.625, 1.285)], 6); n = len(crest); locks = {m.name: [] for m in tones}

        def lock(pts, r): locks[tones[rn.randrange(3)].name].append(([Vector(p) * H for p in pts], r))
        for k in range(46):          # falls mostly to the right, some to the left
            t = k / 45 * (n - 1); i = min(int(t), n - 2); x, z = crest[i] + (crest[i + 1] - crest[i]) * (t - i); s = -1 if k % 3 else 1; L = (.13 if s < 0 else .10) * (.75 + .5 * rn.random()) * (.6 + .4 * math.sin(math.pi * min(1, .15 + k / 50))); b = -.03 - .03 * rn.random()
            w = .022 + .045 * (1 - k / 45)
            lock([(x + .008, -s * .006, z - .020), (x, s * .010, z + .010), (x + b * .4, s * (w + .012), z - L * .35), (x + b * .6 + .012, s * (w + .024), z - L * .75), (x + b + .016, s * (w + .022), z - L)], [.012, .016, .015, .011, .003])
        for y in (-.014, 0, .013): a, b, c, d = (onhead(s, f, y * q) for s, f, q in ((-.03, .045, 1), (0, .082, 1), (.05, .088, 1.5), (.10 + abs(y), .083, 1.8))); lock([a, b, c, d], [.010, .013, .010, .003])
        self.mane = self.fuse(locks, tones, ['trunk', 'neck', 'head'], [.12 * H, .10 * H, .07 * H]); locks = {m.name: [] for m in tones}
        for k in range(26):
            a = 2 * math.pi * k / 26 * 2.4; q = .35 + .65 * (k / 26); c, s = math.cos(a) * q, math.sin(a) * q; L = .50 + .10 * rn.random(); X, Z = DOCK
            lock([(X + .035, s * .014, Z + .006 + c * .012), (X - .045, s * .026, Z - .022 + c * .020), (X - .092 + c * .024, s * .036, Z - .115), (X - .108 + c * .042, s * .046, Z - .27), (X - .118 + c * .046, s * .046, Z - .40), (X - .128 + c * .026, s * .024, Z - L)], [.014, .017, .019, .019, .014, .003])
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
        hd = self.head; dark = mat('#0d0908', .35); leather = mat('#6a3f20', .7); gold = mat('#e0a838', .3, .75)
        P0 = Vector((POLL[0], 0, POLL[1])); at = lambda s, f, y=0: (onhead(s, f, y) - P0) * H; G = lambda o: self.gear.append(o)
        C = self.flesh.data.color_attributes['col'].data; v = self.skins[0][1][:, :3] / H; k = int(np.argmin(((v - np.array(onhead(.02, .06, .02))) ** 2).sum(1))); c = C[k].color; m = bpy.data.materials.new('ear'); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = .7
        for y in (1, -1):
            a, e = at(-.012, .035, y * .030), at(-.085, .062, y * .042); u = (e - a).normalized(); s = u.cross(Vector((0, 1, 0))).normalized(); w = Vector((0, 1, 0)); vv = []
            for t, r in ((0, .017), (.25, .023), (.55, .021), (.82, .012), (1, .001)): vv += [a + (e - a) * t + (s * r * .75 * math.cos(g) + w * r * math.sin(g)) * H for g in (2 * math.pi * q / 8 for q in range(8))]
            mesh(vv, [(i * 8 + q, i * 8 + (q + 1) % 8, i * 8 + 8 + (q + 1) % 8, i * 8 + 8 + q) for i in range(4) for q in range(8)], m, hd)
            rod(a + (e - a) * .2 - s * .009 * H + HN * .008 * H, a + (e - a) * .75 + HN * .012 * H, .010 * H, dark, hd, .003, 6)
            ball(.0135 * H, dark, hd, at(.092, .036, y * .058), seg=10); ball(.0075 * H, dark, hd, at(.362, .020, y * .037), (1, .6, 1.3), seg=8)
        rnd_ = lambda s, f, b, w, n=20: [at(s, (f + b) / 2 + (f - b) / 2 * math.sin(a), w * math.cos(a)) for a in (2 * math.pi * q / n for q in range(n))]
        G(tube(rnd_(.262, .060, -.054, .046), .0085 * H, leather, hd, closed=True))                                # noseband
        G(tube([at(.028, .072, y) for y in (-.052, -.02, .02, .052)], .0085 * H, leather, hd))   # browband
        self.bit = {}
        for y in (1, -1):
            G(tube([at(-.015, .015, y * .046), at(.06, -.010, y * .070), at(.16, -.012, y * .066), at(.262, -.006, y * .048), at(.318, -.012, y * .041)], .0085 * H, leather, hd))
            G(ball(.014 * H, gold, hd, at(.030, .050, y * .062), seg=8)); G(ball(.015 * H, gold, hd, at(.318, -.012, y * .043), seg=8)); self.bit[y] = at(.318, -.012, y * .048)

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

    def strap(self, x, z, turn, r, m, grow=.004, n=30):
        """A strap round the body, lying on the coat, in a plane leaning `turn` degrees forward at the top."""
        from mathutils.bvhtree import BVHTree
        v, f, _ = skin_shape(); tree = BVHTree.FromPolygons([tuple(p) for p in v], f); c = Vector((x, 0, z)) * H; up = Vector((math.sin(R(turn)), 0, math.cos(R(turn)))); q = []
        for k in range(n):
            a = 2 * math.pi * k / n; d = Vector((0, math.cos(a), 0)) + up * math.sin(a); p = tree.ray_cast(c, d)[0] or c + d * .2; q.append(p + d * (grow + r * .4))
        o = tube(q, r, m, self.tr, seg=6, closed=True); self.gear.append(o); return q

    def cloth(self, x0, x1, reach, m, trim, grow, flare=0):
        """A cloth over the back between two stations, following the body down to `reach` degrees below level, with a trimmed edge."""
        from mathutils.bvhtree import BVHTree
        v, f, _ = skin_shape(); tree = BVHTree.FromPolygons([tuple(p) for p in v], f); A = np.array(self.trunk); rows = []; n = 26
        for x in np.linspace(x0, x1, 10):
            z, r, row = np.interp(x, A[:, 0], A[:, 1]), 2 * H, []
            for s in range(n + 1):
                a = R(-reach + (180 + 2 * reach) * s / n); d = Vector((0, math.cos(a), math.sin(a))); c = Vector((x, 0, z)); p = tree.ray_cast(c + d * r, -d)[0] or c + d * .15 * H; row.append(p + d * grow)
            for q in (range(n // 2, -1, -1), range(n // 2, n + 1)):          # below the widest point it hangs straight
                y = 0
                for s in q: y = max(y, abs(row[s].y)); row[s].y = math.copysign(y + flare * max(0, z - row[s].z), row[s].y if abs(row[s].y) > 1e-4 else n / 2 - s)
            rows.append(row)
        w = n + 1; vv = [p for r in rows for p in r]; o = mesh(vv, [(i * w + s, i * w + s + 1, i * w + w + s + 1, i * w + w + s) for i in range(len(rows) - 1) for s in range(n)], m, self.tr)
        edge = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[1:-1]][::-1]; self.gear += [o, tube(edge, .015, trim, self.tr, seg=6, closed=True)]; return rows

    def pose(self, legs, pitch=0, roll=0, neck=0, head=0, tail=0, y=0, z=0, spread=None, side=0):
        """spread: sideways lift of each leg; side: sideways bend of the neck."""
        self.body.rotation_euler = (R(roll), R(pitch), 0); self.body.location = (0, y, self.zc + z)
        self.set_angles(legs, neck, head, tail, spread, side); M = {k: m @ self.bind[k] for k, m in self.chain().items()}
        for o, v, names, W in self.skins:
            p = sum(w[:, None] * (v @ M[k][:3].T) for k, w in zip(names, W)); o.data.vertices.foreach_set('co', p.ravel()); o.data.update(); self.co[o.name] = np.c_[p, v[:, 3]]

    def show(self, rot):
        gear = {o.name for o in self.gear}; keep = {o.name for o in self.keep}
        for o in self.meshes: o.hide_render = False if o.name in keep else rot == 4 if o.name in gear else (o.name in self.bones) != (rot >= 3)

    def low(self): return min((self.co[o.name] @ np.array(o.matrix_world)[2]).min() for o in self.meshes if not o.hide_render)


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
