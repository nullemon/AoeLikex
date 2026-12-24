"""Living animals, built like our horse: a true skeleton, muscles fused into one seamless skin that the joints bend, hooves that stay where they are planted.

    python3 tools/blender/beasts.py <outdir> <name>          renders every frame in eight directions: <outdir>/<name>.png and .json (the format js/life.js reads)
    python3 tools/blender/beasts.py <outdir> <name> look     quick pictures of the gaits without rendering, and the measurements (see beasts_look.py)
    python3 tools/blender/beasts.py <outdir> install         copies the finished sheets to assets/sprites/life_<name>.png and life.json
DIRS=0,1 and ANIM=walk,run render only some directions and movements while testing.

One table per kind (CHITAL below) says everything about its body; moves_beasts.py says how it moves. Everything else is shared.
Sizes: the withers are one unit high. The animal looks along +X, Z is up, +Y its left. Angles are degrees seen from its right side: positive lifts the
nose and swings a hanging leg forward. Bones of a leg are given as true directions: degrees forward of straight down.
Direction d means: turned d x 45 degrees, anticlockwise seen from above, from map +x (towards the lower right of the screen).
"""
from core import *
from core import OUT, WHAT, SPR, TMP
from horse import solid, lump, step
from mathutils.kdtree import KDTree
from mathutils import noise as pn
from PIL import ImageFilter

LEGS = ('FL', 'FR', 'RL', 'RR')
SIZE = .75            # rendered larger than it appears, then brought down, exactly as the horsemen are
lean = lambda a, b: math.degrees(math.atan2(b[0] - a[0], a[1] - b[1]))
C_ = lambda h: np.array(lin(h))


# ------------------------------------------------------------------ the chital stag
# After photographs and Muybridge's deer: chest a little over two fifths of the height, legs below the elbow a little under three fifths, the hock well above
# the knee, thigh short and full, shank long, rump rounded and as high as the withers, belly rising to the flank, the stag's neck thick and set low.
CHITAL = dict(
    tall=.63, vox=.0072,
    # joints of the standing animal (ahead, up) and how far to the side
    fore=((.180, .900), (.318, .668), (.200, .560), (.216, .322), (.220, .112), (.258, .016)), fy=.074,      # top of the blade, shoulder, elbow, knee, fetlock, hoof
    hind=((-.318, .805), (-.190, .612), (-.418, .388), (-.412, .128), (-.374, .016)), hy=.078,               # hip, stifle, hock, fetlock, hoof
    fr=(.105, .085, .050, .030, .030), hr=(.150, .062, .034, .032),                                             # how thick the flesh is round each bone
    spine=((.0, .84), (.03, .87), (-.20, .88)), waist=(.02, .15, -.10, -.27),                                  # turning points of trunk, chest, hips; where the chest and hips begin to follow
    neck=((.250, .840), (.350, .980), (.446, 1.120)), poll=(.524, 1.245), dock=(-.478, .905), taill=.20,
    # trunk: x, z, half width, half depth
    trunk=[(-.500, .840, .030, .050), (-.476, .835, .078, .100), (-.415, .830, .118, .142), (-.310, .842, .134, .154), (-.185, .828, .128, .166), (-.045, .796, .138, .194),
           (.100, .778, .138, .212), (.215, .778, .112, .216), (.300, .772, .086, .178), (.355, .762, .060, .122), (.386, .752, .030, .062)],
    throat=[(.150, .810, .080, .180), (.268, .880, .080, .182), (.366, .995, .070, .148), (.442, 1.108, .060, .116), (.498, 1.205, .052, .092), (.526, 1.262, .044, .068)],
    # head: along the face from the poll, forehead side, jaw side, half width; the way the face points
    face=(.72, -.694), skull=[(-.044, .028, -.034, .030), (.010, .054, -.062, .050), (.066, .060, -.086, .060), (.120, .054, -.090, .057), (.180, .041, -.066, .042), (.240, .034, -.047, .0345),
                              (.298, .032, -.043, .0355), (.334, .023, -.038, .031), (.354, .004, -.026, .018)],
    eye=(.098, .022, .0565, .0180), nostril=(.334, .009, .022), ear=dict(at=(-.010, .024, .042), to=(-.38, .42, .82), long=.215, wide=.050), headlen=.354,
    foreleg=[(.318, .770, .028, .066), (.284, .678, .040, .080), (.232, .592, .045, .074), (.206, .535, .039, .058), (.207, .460, .032, .046), (.212, .395, .0255, .034), (.216, .345, .0260, .031), (.219, .318, .0275, .0325),
             (.219, .280, .0225, .0265), (.220, .220, .0200, .0240), (.220, .155, .0205, .0255), (.222, .115, .0265, .0310), (.235, .083, .0215, .0235), (.247, .056, .0250, .0270)],
    hindleg=[(-.330, .905, .042, .085), (-.318, .805, .060, .138), (-.280, .705, .062, .138), (-.272, .628, .055, .124), (-.300, .560, .045, .088), (-.340, .490, .034, .054), (-.386, .430, .0265, .039), (-.410, .390, .0265, .038),
             (-.415, .345, .0230, .0315), (-.414, .270, .0205, .0270), (-.413, .190, .0205, .0270), (-.412, .133, .0265, .0320), (-.398, .100, .0215, .0245), (-.385, .062, .0250, .0275)],
    hoof=(.0170, .036, .064), dew=.0115,
    # muscles on both sides: x, y, z, half sizes long, across, deep, tilt
    muscles=[(.262, .070, .800, .150, .040, .062, 60), (.318, .056, .705, .062, .038, .046, -35), (.245, .078, .655, .112, .044, .062, 42), (.312, .032, .676, .080, .040, .050, 66),      # blade, point of the shoulder, upper arm, breast
             (-.320, .070, .885, .135, .062, .082, -10), (-.388, .068, .775, .140, .046, .080, 80), (-.245, .078, .715, .135, .048, .080, 62), (-.02, .066, .745, .200, .076, .120, 4),   # croup, buttock, thigh, ribs
             (-.432, .078, .405, .032, .0165, .0190, 66), (-.200, .078, .618, .040, .032, .044, 60)],                                                                               # point of the hock, stifle
    ridge=[(.170, .935, .120, .040, .046, -8)],                                                                                                                                        # withers
    antler=dict(size=.93, at=(.004, .050, .032), beam=[(0, 0, 0), (-.045, .028, .060), (-.135, .085, .150), (-.200, .150, .275), (-.200, .190, .410), (-.150, .195, .530), (-.090, .165, .620)], thick=(.0370, .0310, .0285, .0265, .0235, .0185, .0070),
                tines=[([(-.004, .012, .022), (.050, .035, .055), (.095, .050, .115), (.108, .048, .185)], (.0240, .0200, .0150, .0055)), ([(-.203, .180, .370), (-.250, .160, .435), (-.268, .135, .515)], (.0205, .0155, .0055))]),
    coat='chital')

KINDS = {'chital': CHITAL}


# ------------------------------------------------------------------ body
class Body:
    """The skin of one kind in its standing shape, with colours and the pull of every bone on every point; posed() bends it."""
    def __init__(self, S):
        self.S = S; F, H = S['fore'], S['hind']; self.P, self.up = {}, {}
        def bone(n, at, y=0, parent=None): self.P[n] = np.array((at[0], y, at[1]), float); self.up[n] = parent
        a, b, c = S['spine']; bone('mid', a); bone('chest', b, 0, 'mid'); bone('hips', c, 0, 'mid')
        for i, p in enumerate(S['neck']): bone('neck%d' % i, p, 0, 'chest' if i == 0 else 'neck%d' % (i - 1))
        bone('head', S['poll'], 0, 'neck2'); d = S['dock']; L = S['taill']; bone('tail0', d, 0, 'hips'); bone('tail1', (d[0] - L * .22, d[1] - L * .28), 0, 'tail0')
        for n in LEGS:
            q, y = (F, S['fy']) if n[0] == 'F' else (H, S['hy']); y *= 1 if n[1] == 'L' else -1
            for k in range(len(q) - 1): bone(n + str(k), q[k], y, ('chest' if n[0] == 'F' else 'hips') if k == 0 else n + str(k - 1))
        fx, fz = S['face']; self.HU, self.HN = Vector((fx, 0, fz)), Vector((-fz, 0, fx)); E = S['ear']
        for s, n in ((1, 'earL'), (-1, 'earR')): p = self.onhead(E['at'][0], E['at'][1], s * E['at'][2]); bone(n, (p.x, p.z), p.y, 'head')
        self.names = list(self.P); self.rest = {'F': np.array([lean(a, b) for a, b in zip(F, F[1:])]), 'R': np.array([lean(a, b) for a, b in zip(H, H[1:])])}
        self.long = {'F': np.array([math.dist(a, b) for a, b in zip(F, F[1:])]), 'R': np.array([math.dist(a, b) for a, b in zip(H, H[1:])])}
        self.v, self.f, self.c, self.W = np.zeros((0, 3)), [], np.zeros((0, 3)), np.zeros((0, len(self.names))); self.part = []
        self.skin(); self.extras()

    def onhead(self, s, f, y=0): p = self.S['poll']; return Vector((p[0], y, p[1])) + self.HU * s + self.HN * f

    def flesh(self):
        S = self.S; P = [solid(S['trunk'], seg=28), solid(S['throat'], seg=22)]; hd = []
        for s, a, b, w in S['skull']: c = self.onhead(s, (a + b) / 2); hd.append((c.x, c.z, w, (a - b) / 2))
        P.append(solid(hd, seg=20)); P += [lump(x, 0, z, a, b, c, t) for x, z, a, b, c, t in S['ridge']]; w, d, h = S['hoof']; r = S['dew']
        ey = S['eye']; ns = S['nostril']; toe = lambda q, x: q[-1][0] + x
        for y in (1, -1):
            for s, f, yy, r_ in ((.100, -.038, .028, .042), (ey[0] - .012, ey[1] + .018, .040, .020), (ns[0] - .012, ns[1] + .006, ns[2] * .8, .016)): P.append(lump(*self.onhead(s, f, y * yy), r_, r_ * .75, r_))      # jowl, brow, nostril
            P += [lump(x, y * yy, z, a, b, c, t) for x, yy, z, a, b, c, t in S['muscles']]
            for leg, q, yy in ((S['foreleg'], S['fore'], S['fy']), (S['hindleg'], S['hind'], S['hy'])):
                P.append(solid(leg, y * yy, seg=14)); x, z = q[-1]
                for e in (1, -1): P.append(solid([(x - .026, .070, w * .80, d * .62), (x - .016, .045, w * .95, d * .80), (x - .004, .0, w * 1.15, d * 1.02)], y * yy + e * w * .92, seg=10, tilt=e * .004))      # cloven hoof
                fx, fz = q[-2]; P += [lump(fx - .030, y * yy + e * .014, fz - .012, r * 1.3, r * .8, r, -60, 8) for e in (1, -1)]
        return P

    def add(self, v, f, c, W): n = len(self.v); self.v = np.vstack([self.v, v]); self.f += [tuple(i + n for i in q) for q in f]; self.c = np.vstack([self.c, c]); self.W = np.vstack([self.W, W])

    def skin(self):
        """Fuse the muscles into one smooth surface, then tie it to the bones."""
        S = self.S; v, f = [], []
        for a, b in self.flesh(): f += [tuple(i + len(v) for i in q) for q in b]; v += a
        o = mesh(v, f, mat('#808080')); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = S['vox']
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.vertices); v = np.empty(n * 3); e.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        f = [tuple(p.vertices) for p in e.polygons]; ed = np.empty(len(e.edges) * 2, int); e.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); bpy.data.objects.remove(o); deg = np.bincount(ed.ravel(), minlength=n)[:, None]
        def soft(x, k):
            for _ in range(k):
                s = np.zeros_like(x)
                for c in range(x.shape[1]): s[:, c] = np.bincount(ed[:, 0], x[ed[:, 1], c], n) + np.bincount(ed[:, 1], x[ed[:, 0], c], n)
                x = x * .4 + .6 * s / np.maximum(deg, 1)
            return x
        self.v0 = v; v = soft(v, 3); big = soft(v, 34); nn = normals(v, f); hollow = soft(((big - v) * nn).sum(1)[:, None], 3)[:, 0]
        # every point first belongs to the nearest bone; then the borders are let flow into each other: narrow at the legs, wide on the trunk
        x, y, z = v.T; A = np.array(S['trunk']); D = np.full((n, len(self.names)), 9.); col = {k: i for i, k in enumerate(self.names)}
        def seg(a, b, r): a, b = np.array(a), np.array(b); t = np.clip(((v - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(v - a - t[:, None] * (b - a), axis=1) / r
        xx = np.clip(x, A[1, 0], A[-2, 0]); tr = np.sqrt(((x - xx) / .07) ** 2 + (y / np.interp(xx, A[:, 0], A[:, 2])) ** 2 + ((z - np.interp(xx, A[:, 0], A[:, 1])) / np.interp(xx, A[:, 0], A[:, 3])) ** 2)
        for q, Y, R_, k0, par in ((S['fore'], S['fy'], S['fr'], 'F', 'chest'), (S['hind'], S['hy'], S['hr'], 'R', 'hips')):
            for s, side in ((1, 'L'), (-1, 'R')):
                for k in range(len(q) - 1): D[:, col[k0 + side + str(k)]] = seg((q[k][0], s * Y * 1.25, q[k][1]), (q[k + 1][0], s * Y, q[k + 1][1]), R_[k]) + 3 * (y * s < .006) + (0 if k > 1 else 1.2 * step(z, S['spine'][1][1] + .00, S['spine'][1][1] + .08))
        nk = [*S['neck'], S['poll']]; ax = np.array((nk[1][0] - nk[0][0], 0, nk[1][1] - nk[0][1])); ax /= np.linalg.norm(ax); on = (v - np.array((nk[0][0], 0, nk[0][1]))) @ ax
        for i in range(3): D[:, col['neck%d' % i]] = seg((nk[i][0], 0, nk[i][1]), (nk[i + 1][0], 0, nk[i + 1][1]), .105 - .012 * i) + 2 * (on < -.01)
        p0, p1 = self.onhead(0, 0), self.onhead(S['headlen'], 0); D[:, col['head']] = seg(p0, p1, .070) + 2 * ((v - np.array(p0)) @ np.array(self.HU) < -.018)
        trunk = [col['mid'], col['chest'], col['hips']]; D[:, trunk[0]] = tr; best = D.argmin(1); W = np.zeros_like(D); W[np.arange(n), best] = 1; c0, c1, h0, h1 = S['waist']; ch, hi = step(x, c0, c1), step(x, h0, h1); t = W[:, trunk[0]].copy(); W[:, trunk[0]], W[:, trunk[1]], W[:, trunk[2]] = t * (1 - ch - hi), t * ch, t * hi
        near, wide = soft(W, 7), soft(W, 70); knee = max(S['fore'][2][1], S['hind'][1][1]); k = step(z, knee - .10, knee + .02)[:, None]; W = near * (1 - k) + wide * k; W[W < .004] = 0; W /= W.sum(1)[:, None]
        self.nskin = n; self.fskin = f; self.add(v, f, PAINT[S['coat']](self, v, nn, hollow), W); self.furf = len(self.f)

    def rigid(self, v, f, c, bone, b2=None, t=None):
        """A part that hangs on one bone, or goes over from one to the next."""
        W = np.zeros((len(v), len(self.names))); W[:, self.names.index(bone)] = 1 if t is None else 1 - t
        if t is not None: W[:, self.names.index(b2)] = t
        self.add(np.array([tuple(p) for p in v]), f, np.array(c), W)

    def extras(self):
        S = self.S; E = S['ear']; look = COLOURS[S['coat']]
        for s, bone in ((1, 'earL'), (-1, 'earR')):        # leaf ears: hollow in front, pale hair inside
            p = self.onhead(E['at'][0], E['at'][1], s * E['at'][2]); t = E['to']; d = Vector((t[0], s * t[2], t[1])).normalized(); fwd = Vector((.80, s * .30, -.25)); fwd = (fwd - d * fwd.dot(d)).normalized(); w = d.cross(fwd); v, c = [], []; N, M = 9, 6
            for face in (0, 1):
                for i in range(N):
                    u = i / (N - 1); r = E['wide'] * (.42 + 2.1 * u - 2.05 * u * u - .44 * u ** 5) if u < 1 else .003
                    for j in range(M + 1):
                        g = (j / M * 2 - 1); a = g * (1.25 - .55 * u); q = p + d * (u * E['long'] - .012) + w * r * math.sin(a) / math.sin(1.25 - .55 * u) - fwd * r * .95 * (math.cos(a)) - Vector((0, 0, .16)) * E['long'] * u * u * .6
                        q -= fwd * (.0075 * (1 - u * .6)) * face; v.append(q); edge = max(abs(g) ** 3, u ** 4)
                        c.append(look['earin'] * (1 - .45 * edge) if face == 0 else look['ear'] * (1 - .35 * u ** 3))
            f = []; n = N * (M + 1)
            for i in range(N - 1):
                for j in range(M): a = i * (M + 1) + j; f += [(a, a + 1, a + M + 2, a + M + 1), (n + a, n + a + M + 1, n + a + M + 2, n + a + 1)]
                for j in (0, M): a = i * (M + 1) + j; f.append((a, a + M + 1, n + a + M + 1, n + a))
            f += [((N - 1) * (M + 1) + j, (N - 1) * (M + 1) + j + 1, n + (N - 1) * (M + 1) + j + 1, n + (N - 1) * (M + 1) + j) for j in range(M)]; self.rigid(v, f, c, bone)
        x, z = S['dock']; L = S['taill']; q = spline([(x + .030, z + .004, .024, .020), (x - .016, z - .012, .026, .020), (x - L * .20, z - L * .26, .030, .020), (x - L * .27, z - L * .60, .029, .018), (x - L * .27, z - L * .88, .020, .012), (x - L * .26, z - L, .004, .003)], 4); v, f = solid([tuple(r) for r in q], sub=1, seg=12)      # tail: brown above, white below
        i = np.repeat(np.arange(len(q)), 12)[:len(v)]; u = i / (len(q) - 1); g = np.tile(np.sin(2 * np.pi * np.arange(12) / 12), len(q)); c = np.where((g > -.35)[:, None], look['tail'], look['white']); mid_ = np.array([(p.x, p.z) for p in v]).reshape(-1, 12, 2).mean(1).repeat(12, 0); back = np.array([p.x for p in v]) - mid_[:, 0]
        c = np.where((back < .006)[:, None], look['tail'] * (1 - .35 * u[:, None]), look['white']); self.rigid(v, f, c, 'tail0', 'tail1', step(u, .18, .50))
        self.hard = len(self.f); A = S.get('antler')
        if A:
            for s in (1, -1):
                o = self.onhead(A['at'][0], A['at'][1] - .010, s * A['at'][2]); at = lambda p: o + Vector((p[0], s * p[1], p[2])) * A['size']
                for pts, th in [(A['beam'], A['thick'])] + A['tines']:
                    q = spline([(*at(p), r) for p, r in zip(pts, th)], 6); v, c = [], []; n = len(q); rn = random.Random(3)
                    for i, p in enumerate(q):
                        dr = Vector(q[min(i + 1, n - 1)][:3]) - Vector(q[max(i - 1, 0)][:3]); m = dr.to_track_quat('Z', 'Y').to_matrix(); u = i / (n - 1)
                        for k in range(8): g = 2 * math.pi * k / 8; rr = p[3] * (1 + (.10 * math.sin(k * 2.4 + i * .5)) * (1 - u)); v.append(Vector(p[:3]) + m @ Vector((rr * math.cos(g), rr * math.sin(g), 0))); c.append(look['horn'] * (1 - .30 * (k % 2)) * (1 - u ** 2.5) * (.80 + .3 * u) + look['tip'] * u ** 2.5)
                    self.rigid(v, [(i * 8 + k, i * 8 + (k + 1) % 8, i * 8 + 8 + (k + 1) % 8, i * 8 + 8 + k) for i in range(n - 1) for k in range(8)] + [tuple(range(n * 8 - 8, n * 8))], c, 'head')
                v, f = lump(*(at((.0, 0, .004))), .034, .034, .017, 0, 10); self.rigid(v, f, [look['horn'] * .8] * len(v), 'head')      # the burr
        self.gloss = len(self.f); e = S['eye']
        for s in (1, -1):
            v, f = lump(*self.onhead(e[0], e[1], s * (e[2] - e[3] * .55)), e[3] * 1.12, e[3], e[3] * .92, -35, 12); self.rigid(v, f, [C_('#140b07')] * len(v), 'head')

    # -------------------------------------------------------------- bending
    def matrices(self, turn, root):
        """turn: bone -> (about x, about y, about z, shift). Returns the movement of every bone from the standing shape."""
        M = {}
        for n in self.names:
            x, y, z, sh = turn.get(n, (0, 0, 0, None)); r = np.array(Euler((R(x), R(-y), R(z))).to_matrix()); p = self.P[n]; m = np.eye(4); m[:3, :3] = r; m[:3, 3] = p - r @ p + (0 if sh is None else np.array(sh)); M[n] = (root if self.up[n] is None else M[self.up[n]]) @ m
        return M

    def posed(self, turn, root):
        """Points of the bent skin. The bones' turns are blended as turns (dual quaternions), so joints keep their thickness."""
        M = self.matrices(turn, root); Q = []; ref = None
        for n in self.names:
            m = M[n]; q = np.array(Matrix(m[:3, :3].tolist()).to_quaternion()); par = self.up[n]
            if par is not None and q @ Q[self.names.index(par)][0] < 0: q = -q
            t = m[:3, 3]; w, x, y, z = q; d = .5 * np.array((-t[0] * x - t[1] * y - t[2] * z, t[0] * w + t[1] * z - t[2] * y, -t[0] * z + t[1] * w + t[2] * x, t[0] * y - t[1] * x + t[2] * w)); Q.append((q, d))
        A = self.W @ np.array([q for q, _ in Q]); B = self.W @ np.array([d for _, d in Q]); l = np.linalg.norm(A, axis=1)[:, None]; A /= l; B /= l; w, u = A[:, :1], A[:, 1:]; e, h = B[:, :1], B[:, 1:]; v = self.v
        return v + 2 * np.cross(u, np.cross(u, v) + w * v) + 2 * (w * h - e * u + np.cross(u, h)), M


def normals(v, f):
    q = np.array([(a[0], a[1], a[2]) for a in f]); fn = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]]); nn = np.zeros_like(v)
    for k in range(3): np.add.at(nn, q[:, k], fn)
    return nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]


# ------------------------------------------------------------------ coats, painted on the standing skin so that the pattern moves with it
COLOURS = {'chital': dict(coat=C_('#6d3d22'), lite=C_('#8c5d36'), dark=C_('#2b1910'), neck=C_('#4a3224'), face=C_('#654b34'), white=C_('#d6cab4'), sock=C_('#826243'), black=C_('#21140d'), earin=C_('#d9c3a4'), ear=C_('#7d5230'), tail=C_('#7a4420'), horn=C_('#745a3e'), tip=C_('#d2c19c'))}


def paint_chital(B, v, nn, hollow):
    """Rufous, darker along the back; white spots in loose rows; white throat, belly, inner legs and rump; a dark band over the muzzle."""
    S, K = B.S, COLOURS['chital']; x, y, z = v.T; n = len(v); C = np.repeat(K['coat'][None], n, 0); mix = lambda t, c: C + (np.asarray(c) - C) * np.clip(t, 0, 1)[:, None]; A = np.array(S['trunk']); xx = np.clip(x, A[0, 0], A[-1, 0])
    zc, hw, hd = (np.interp(xx, A[:, 0], A[:, k]) for k in (1, 2, 3)); up = (z - zc) / hd; legs = step(z, .66, .58)
    s = (v - np.array(B.onhead(0, 0))) @ np.array(B.HU); f = (v - np.array(B.onhead(0, 0))) @ np.array(B.HN); a, b = np.array(S['neck'][0]), np.array(S['poll']); ax = (b - a) / np.linalg.norm(b - a); along = (v[:, ::2] - a) @ ax; across = (v[:, ::2] - a) @ np.array((-ax[1], ax[0]))      # up the neck; behind it
    head = step(s, -.03, .01) * step(z, .98, 1.02); neck = step(along, -.02, .14) * (1 - head) * step(z, .80, .90) * step(x, .20, .28); trunk = (1 - head) * (1 - neck) * (1 - legs)
    hair = np.array([pn.noise(Vector((p[0] * 26, p[1] * 60, p[2] * 60 + p[0] * 30))) + .6 * pn.noise(Vector((p[0] * 60, p[1] * 120, p[2] * 120))) for p in v]); cloud = np.array([pn.noise(Vector(p) * 7) for p in v])
    C = mix(trunk * step(up, .20, .95) * .74, K['dark']); C = mix(trunk * step(up, .25, -.55) * .55, K['lite']); C = mix(.18 * cloud + .10, K['lite'])
    C = mix(neck * (.72 + .15 * cloud), K['neck']); C = mix(neck * step(across, .02, .09) * .55, K['dark']); C = mix(head * .85, K['face'])
    spine_ = trunk * step(abs(y), .030, .010) * step(up, .6, .85); C = mix(spine_ * .85, K['dark'] * .62)
    # legs: paler towards the hooves, a brown line down the front
    C = mix(legs * step(z, .56, .34) * .72, K['sock']); front = step(nn[:, 0], .35, .85); C = mix(step(z, .46, .36) * front * .45, K['dark'])
    # white: belly, inside of the legs, buttocks round the tail, throat, chin, lips
    jag = .10 * hair; C = mix(trunk * step(up + jag, -.66, -.84) * step(x, .30, .20) * step(-nn[:, 2], .05, .45), K['white']); inner = np.where(y > 0, -nn[:, 1], nn[:, 1]); C = mix(legs * step(z, .24, .40) * step(inner + .3 * jag, .10, .60) * .92, K['white'])
    rump = step(np.hypot((z - .815) / 1.25, y * 1.0) + .05 * hair, .105, .082) * step(x, -.400, -.440) * step(z, .60, .68); C = mix(rump, K['white']); C = mix(step(np.hypot((z - .815) / 1.25, y) , .078, .100) * step(np.hypot((z - .815) / 1.25, y), .130, .108) * step(x, -.400, -.440) * step(z, .72, .80) * .5, K['dark'])
    C = mix(neck * step(along, .20, .27) * step(across + .02 * hair, -.028, -.052), K['white']); C = mix(head * step(f + .010 * hair, -.028, -.046) * step(s, .02, .06), K['white'])      # throat patch, lower jaw
    m0 = S['headlen']; C = mix(head * step(s, m0 - .125, m0 - .105) * step(s, m0 - .052, m0 - .072) * step(f, -.022, .0) * .85, K['black'] * 1.6); C = mix(head * step(s, m0 - .058, m0 - .045) * step(s, m0 - .022, m0 - .034) * .55, K['white']); C = mix(head * step(f, .028, .046) * step(s, .11, .02) * .55, K['dark'])      # band, pale muzzle, dark brow
    C = mix(head * step(s, m0 - .040, m0 - .028) * step(f, -.020, -.006), K['black'])                      # wet nose
    e = np.array(B.onhead(*S['eye'][:2], 0)); q = np.linalg.norm(np.c_[x - e[0], z - e[2]], axis=1); C = mix(head * step(q, .038, .026) * step(abs(y), .025, .035) * .42, K['white'])      # pale ring round the eye
    # spots: rows that run with the back, uneven in place and size, the lowest one closing to a broken line
    rn = random.Random(11); kd = KDTree(n)
    for i, p in enumerate(v): kd.insert(p, i)
    kd.balance(); from mathutils.bvhtree import BVHTree; tree = BVHTree.FromPolygons([tuple(p) for p in v], B.fskin); spots = []
    for side in (1, -1):
        for r, g in enumerate((74, 55, 35, 14, -8, -29, -50)):
            t = -.455 + rn.random() * .05
            while t < .335:
                j = (g + rn.uniform(-5.5, 5.5)) * (1 - .10 * (t > .15)); ang = R(j); c = np.interp(t, A[:, 0], A[:, 1]); h = tree.ray_cast(Vector((t, side * .5 * math.cos(ang), c + .5 * math.sin(ang) * 1.3)), Vector((0, -side * math.cos(ang), -math.sin(ang) * 1.3)).normalized())[0]
                big = (.0160 if 0 < r < 6 else .0140) * rn.uniform(.72, 1.22)
                if h and not (t > .30 and r < 2): spots.append((h, big, rn.uniform(-.25, .25), 1.5 if r == 6 else 1.15))
                t += (.056 if r == 6 else .088) * rn.uniform(.80, 1.28)
    w = np.zeros(n)
    for h, big, tilt, long_ in spots:
        for p, i, d in kd.find_range(h, big * 2): dx = p.x - h.x; dl = math.sqrt(max(0, d * d - dx * dx)); dz = dl * (1 if p.z > h.z else -1) + dx * tilt; w[i] = max(w[i], float(step(math.hypot(dx / long_, dz) + .003 * hair[i], big * 1.12, big * .74)))
    C = mix(w * (1 - head) * step(up, -.92, -.80) * (1 - rump) * np.where(up > .9, .7, .90), K['white'])
    C *= (1 + .13 * hair * (1 - .5 * w))[:, None]; C *= np.clip(1 - hollow * 130, .38, 1.40)[:, None]          # hair; shade between the muscles
    hoof = step(z, .062, .054); C = mix(hoof, K['black']); return np.clip(C, 0, 1)


PAINT = {'chital': paint_chital}



# ------------------------------------------------------------------ in Blender
class Beast:
    """The body as Blender meshes: hide, horn, eyes."""
    def __init__(self, name):
        self.S = KINDS[name]; self.B = B = Body(self.S); self.root = joint(); self.parts = []; gl = lambda o, v: setattr(next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'], 'default_value', v)
        for a, b, look, shine in ((0, B.furf, ('#ffffff', .62, 0., .10, 14), .14), (B.furf, B.hard, ('#ffffff', .85), .1), (B.hard, B.gloss, ('#ffffff', .55), .35), (B.gloss, len(B.f), ('#ffffff', .16), .8)):
            if b <= a: continue
            f = B.f[a:b]; lo, hi = min(min(q) for q in f), max(max(q) for q in f) + 1; o = mesh(B.v[lo:hi], [tuple(i - lo for i in q) for q in f], mat(*look, vcol=True), self.root, cols=B.c[lo:hi]); gl(o, shine); self.parts.append((o, lo, hi))

    def pose(self, p, d, scale):
        T, M, _ = moves_beasts.solve(self.B, p); v, _ = self.B.posed(T, M); low = v[:, 2].min(); v = v - (0, 0, low if p.get('limp') or low < 0 else 0)
        for o, a, b in self.parts: o.data.vertices.foreach_set('co', v[a:b].ravel()); o.data.update()
        self.root.rotation_euler = (0, 0, R(45 * d)); self.root.scale = (scale,) * 3; bpy.context.view_layer.update()


BACK = (4, 5, 6)      # in these directions it falls to the other side, so that it always lies with its back to us
def pose_of(B, item, d):
    if isinstance(item, tuple): return item[0].frame(B, item[1])[0]
    if isinstance(item, str): return moves_beasts.fall(-1 if d in BACK else 1)[int(item[4:])]
    return item


def picture(ground):
    """One frame, as pixel_art.py makes those of the soldiers: colour, outline, shadow."""
    import pixel_art as pa; pa.trim(ground); rgb, cov, sh = render_layers(ground, pa.SW, pa.SH); rgb, s = crisp(rgb, cov); near, legs = pa.touch(ground); sh = np.maximum(sh, legs); return rgb, s, np.where(near > .15, np.maximum(sh, near * 2), sh)


def render(name):
    import pixel_art as pa; pa.SIZE = SIZE; S = KINDS[name]; M, play = moves_beasts.moves(name); pa.SW, pa.SH, pa.SAX, pa.SAY = fit(*S.get('px', (280, 270, 132, 172))); g = scene(pa.SW, pa.SH, pa.SAX, pa.SAY); sc = bpy.context.scene; sc.cycles.samples = int(os.environ.get('SAMPLES', 8)); sc.render.threads_mode = 'FIXED'; sc.render.threads = 1
    b = Beast(name); dirs = [int(d) for d in os.environ.get('DIRS', '0,1,2,3,4,5,6,7').split(',')]; only = os.environ.get('ANIM'); raw, anims, n = {}, {}, 0; W, H = round(pa.SW * SIZE), round(pa.SH * SIZE); ax, ay = round(pa.SAX * SIZE), round(pa.SAY * SIZE)
    for an, items in M.items():
        if only and an not in only.split(','): continue
        few = os.environ.get('FR'); items = [items[int(i)] for i in few.split(',') if int(i) < len(items)] if few else items; anims[an] = [n, len(items)]
        for it in items:
            for d in dirs: b.pose(pose_of(b.B, it, d), d, S['tall'] / SIZE); rgb, s, sh = picture(g); raw[d, n] = pa.settle(rgb, s, sh, an == 'die')
            n += 1
        print(name, an, n, flush=True)
    pal = palette_of([v[:2] for v in raw.values()], S.get('colours', 56)); cut = {}
    for k, v in raw.items():
        im = sprite(*v, pal); q = im.getchannel('A').getbbox(); cut[k] = (im.crop(q), ax - q[0], ay - q[1])
        if q[0] == 0 or q[1] == 0 or q[2] == W or q[3] == H: print('CLIPPED', name, k, q)
    pack(name, cut, dirs, n, dict(pixel=DENS, dirs=len(dirs), anims=anims, play={k: v for k, v in play.items() if k in anims}, **{k: round(M[k][0][0].stride * S['tall'], 3) for k in ('run', 'bound') if k in M}, stride=round(M['walk'][0][0].stride * S['tall'], 3)))


def pack(name, cut, dirs, n, info):
    W = 2048; x = y = row = 0; pos = {}
    for k in sorted(cut, key=lambda k: -cut[k][0].height):
        w, h = cut[k][0].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (W, y + row))
    for k, p in pos.items(): sheet.paste(cut[k][0], p)
    save_png(sheet, os.path.join(OUT, name + '.png')); info['frames'] = [[*pos[d, f], *cut[d, f][0].size, *cut[d, f][1:]] for d in dirs for f in range(n)]; json.dump(info, open(os.path.join(OUT, name + '.json'), 'w'), separators=(',', ':')); print('done', name, sheet.size)
    if os.path.exists(TMP): os.remove(TMP)


def install():
    import glob, shutil, fcntl; m = {}
    for j in sorted(glob.glob(os.path.join(OUT, '*.json'))): n = os.path.basename(j)[:-5]; e = json.load(open(j)); assert e['dirs'] == 8, n; shutil.copy(os.path.join(OUT, n + '.png'), os.path.join(SPR, 'life_%s.png' % n)); m[n] = e
    k = os.open(SPR, os.O_RDONLY); fcntl.flock(k, fcntl.LOCK_EX); p = os.path.join(SPR, 'life.json'); old = json.load(open(p)) if os.path.exists(p) else {}; old.update(m); json.dump(old, open(p + '.new', 'w'), separators=(',', ':'), sort_keys=True); os.replace(p + '.new', p); os.close(k); print('installed', *m)


import moves_beasts
if __name__ == '__main__':
    sys.modules['beasts'] = sys.modules['__main__']
    if WHAT == 'install': install()
    elif len(sys.argv) > 3 and sys.argv[3] == 'look': import beasts_look; beasts_look.look(WHAT, OUT, os.environ.get('ANIM'))
    else: render(WHAT)
