"""The camel gun (zamburak) of the Mughal armies: a small swivel gun on a fork before the saddle of a camel, and its gunner.

    python3 tools/blender/camelgun.py <outdir> camelgun:<dir>      one direction (0-7), every picture
    python3 tools/blender/camelgun.py <outdir> camelgun:<dir>:test a few pictures only
    python3 tools/blender/camelgun.py <outdir> sheet:camelgun      all eight directions into the game's sheet

Known (https://en.wikipedia.org/wiki/Zamburak): one soldier on a camel; a small gun hinged on a fork of metal that rises from the saddle; to fire it, the camel was put on its knees.
Suryaji Kakde fell to the shot of such a gun at Salher (docs/campaigns.md). Ours: the shape of saddle and gun, the clothes, the cloth in the player's colour.
The camel is never hurt: when the gun is lost it goes down on its knees, folds its legs and rests, its head up; the gunner sinks forward. No blood.
The body is that of the resting camel in story_figures.py, with legs that walk (both legs of one side nearly together, as camels do) and fold.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); sys.argv[2] = 'savar:0'
import pixel_art as px, core, people as pe, mounted as mo, gunpowder as gu, horse
from core import *
from horse import DYE as D, Kit, CLOTH, METAL, TIMBER, solid, lump
from mathutils import noise as pn
CS, PI2 = .65, 2 * math.pi      # tiles for one metre of camel
DROP = .80                      # how far the trunk comes down when it kneels
TRUNK = [(-.98, 1.52, .06, .10), (-.92, 1.50, .17, .19), (-.74, 1.46, .25, .26), (-.48, 1.45, .29, .27), (-.16, 1.42, .33, .31), (.16, 1.38, .34, .35), (.44, 1.36, .30, .36), (.64, 1.38, .22, .28), (.76, 1.40, .13, .17), (.80, 1.40, .05, .07)]
HUMP = [(-.52, 1.66, .10, .06), (-.36, 1.78, .15, .15), (-.16, 1.86, .17, .22), (.06, 1.82, .17, .20), (.26, 1.72, .14, .12), (.38, 1.64, .08, .06)]
NECK = [(.42, 1.46, .16, .25), (.64, 1.36, .15, .22), (.86, 1.27, .12, .165), (1.06, 1.29, .10, .135), (1.22, 1.43, .088, .115), (1.31, 1.62, .078, .100), (1.35, 1.82, .070, .090), (1.37, 1.98, .068, .085), (1.38, 2.07, .060, .070)]
LOW = [(.42, 1.46), (.64, 1.36), (.88, 1.26), (1.10, 1.24), (1.30, 1.31), (1.45, 1.43), (1.56, 1.57), (1.64, 1.69), (1.68, 1.76)]      # the neck stretched forward, out of the way of the gun
HEAD = [(1.30, 2.09, .055, .055), (1.36, 2.12, .088, .098), (1.46, 2.11, .090, .102), (1.58, 2.06, .070, .082), (1.70, 2.00, .058, .066), (1.80, 1.955, .060, .066), (1.87, 1.92, .050, .052), (1.90, 1.90, .02, .025)]
# joints of the legs, standing and folded: (ahead, up, half width, half depth)
FORE = [(.46, 1.28, .10, .15), (.42, 1.10, .085, .11), (.435, .90, .066, .078), (.45, .70, .058, .062), (.455, .62, .066, .072), (.455, .54, .056, .062), (.455, .36, .040, .043), (.46, .18, .042, .047), (.47, .10, .052, .056), (.495, .045, .075, .055)]
FOLD = [(.46, .52, .10, .15), (.40, .36, .09, .11), (.52, .23, .074, .080), (.70, .14, .066, .066), (.80, .10, .070, .072), (.82, .07, .056, .056), (.68, .058, .044, .044), (.50, .055, .046, .046), (.42, .055, .054, .050), (.36, .052, .066, .048)]
HINDL = [(-.68, 1.30, .11, .20), (-.56, 1.10, .098, .155), (-.64, .92, .072, .098), (-.78, .75, .054, .066), (-.83, .66, .054, .070), (-.82, .56, .044, .052), (-.80, .36, .040, .043), (-.79, .18, .042, .046), (-.77, .10, .050, .054), (-.745, .045, .070, .055)]
HFOLD = [(-.66, .54, .12, .20), (-.40, .38, .11, .16), (-.20, .25, .090, .110), (-.12, .15, .072, .078), (-.30, .12, .060, .064), (-.50, .10, .054, .058), (-.76, .085, .054, .054), (-.64, .058, .046, .046), (-.52, .055, .052, .048), (-.42, .052, .062, .046)]

pe.GEAR['gunner'] = {**pe.GEAR['gunner'], **gu._coat('#2f4668'), 'cloth': '#efe6d0', 'trim': TEAM}      # dark blue, so that he stands out from the cloth of the saddle


def spring(o, walk): return 0 if walk is None else -.050 + .018 * math.cos(2 * PI2 * (walk - .10)) if not o.stride else -o.stride[4] + o.stride[5] * math.cos(2 * PI2 * (walk - o.stride[6]))


def eased(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)


def bent(L, foot, lift, ahead, go=0):
    """A leg whose foot is shifted by `foot` and lifted: upper joint fixed, the middle joint (knee or hock) found from the two lengths."""
    P_ = [np.array(q[:2], float) for q in L]; a, k, f = P_[1], P_[4], P_[8]; goal = f + np.array((foot, lift)); a0 = a; l1, l2 = np.linalg.norm(k - a), np.linalg.norm(f - k); a = a + go * np.array((.42 * foot, -.05)); v = goal - a; d = min(np.linalg.norm(v), l1 + l2 - .004); u = v / np.linalg.norm(v); goal = a + u * d
    c = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d); n = np.array((-u[1], u[0])); n = n if n[0] * ahead > 0 else -n; K = a + u * l1 * c + n * l1 * math.sqrt(max(0, 1 - c * c)); out = []
    for i, p in enumerate(P_):
        if i <= 1: q = p + i * (a - a0)
        elif i <= 4: s, t, S_, T_ = a0, k, a, K
        else: s, t, S_, T_ = k, f, K, goal
        if i > 1:
            e, E_ = t - s, T_ - S_; r = p - s; al = r @ e / (e @ e); of = (r[0] * -e[1] + r[1] * e[0]) / np.linalg.norm(e); m = np.array((-E_[1], E_[0])) / np.linalg.norm(E_); q = S_ + al * E_ + of * m
            if i == 9: q = goal + (p - f)
        out.append((*q, *L[i][2:]))
    return out


class CamelGun:
    stride = None      # other steps than the old walk, in metres: (share of the round a foot stands, way of a round, lift, how late the forefoot, how low the body, its spring, when it is highest); tools/blender/gaits_carts.py
    def __init__(self, kind='camelgun'):
        core.INK = .62; self.root = joint(); self.load = joint(self.root); self.skin = None; self.bits = []; self.J = pe.soldier('gunner', True); self.build(); self.old = None

    def body(self, a=0, b=0, walk=None, low=0, look=0, chew=0, tail=0):
        """a, b: how far fore and hind quarters are down (0 standing, 1 folded). walk: 0..1 of a stride. low: neck stretched forward."""
        sink = lambda x: DROP * (lambda w: a * w + b * (1 - w))(min(1.08, max(-.15, (x + .62) / 1.06)))
        self.sink = sink; bob = spring(self, walk); dn = lambda q, up=0: [(p[0], p[1] - sink(p[0]) + bob + up, *p[2:]) for p in q]
        nod = 0 if walk is None else .035 * math.sin(2 * PI2 * walk); neck = [(p[0] + (r[0] - p[0]) * low + nod * i / 8, p[1] + (r[1] - p[1]) * low, *p[2:]) for i, (p, r) in enumerate(zip(NECK, LOW))]; s0 = sink(.55)
        neck = [(x, z - (sink(x) if x < .55 else s0) + bob, w, h) for x, z, w, h in neck]; hx, hz = neck[-1][0] - 1.38, neck[-1][1] - 2.07; head = [(x + hx, z + hz, w, h) for x, z, w, h in HEAD]; self.at = lambda x, z: (x + hx, z + hz)
        P_ = [solid(dn(TRUNK), seg=30), solid(dn(HUMP), seg=24), solid(neck, seg=22), solid(head, seg=20)]; hd = lambda x, y, z, *r: lump(x + hx, y, z + hz, *r)
        P_ += [hd(1.42, y, 2.155, .055, .030, .028, -20) for y in (.062, -.062)] + [hd(1.76, y + chew * .012, 1.905 - chew * .012, .085, .028, .030, -26) for y in (.022, -.022)] + [lump(.40, 0, 1.05 - sink(.4) + bob, .16, .13, .07, 6)]
        for y in (.19, -.19):
            P_ += [lump(.50, y * .92, 1.44 - sink(.5) + bob, .27, .095, .17, 64), lump(.44, y * .92, 1.24 - sink(.44) + bob, .22, .085, .13, 80), lump(-.66, y * .95, 1.44 - sink(-.66) + bob, .27, .11, .22, 70), lump(-.56, y, 1.22 - sink(-.56) + bob, .24, .10, .16, 58)]
            for L, G, k, ahead, x0, late in ((FORE, FOLD, a, 1, .475, .12), (HINDL, HFOLD, b, -1, -.75, 0.)):
                if walk is not None:
                    q = (walk - late - (.5 if y < 0 else 0)) % 1; duty, st, up, late = (.62, 1.5, .17, late) if not self.stride else (*self.stride[:3], self.stride[3] if ahead > 0 else 0.); q = (walk - late - (.5 if y < 0 else 0)) % 1; foot, lift = (st * duty * (.5 - q / duty), 0) if q < duty else (st * duty * (-.5 + eased((q - duty) / (1 - duty))), up * math.sin(math.pi * (q - duty) / (1 - duty)) ** 1.3); leg = bent(L, foot, lift, ahead, 1)
                else: leg = bent(L, {(1, 1): .07, (1, -1): -.05, (-1, 1): -.09, (-1, -1): .04}[ahead, 1 if y > 0 else -1] * (1 - k), 0, ahead)
                leg = [tuple(p + (r - p) * k for p, r in zip(u, v)) for u, v in zip(leg, G)]; yy = y * (1 + (.30 if ahead > 0 else .02) * k); P_ += [solid(leg, yy, seg=16), lump(leg[-1][0] + .025 - .03 * k, yy, max(.030, leg[-1][1] - .015), .115, .082, .034, 0)]
        v, f = [], []
        for p, q in P_: f += [tuple(j + len(v) for j in t) for t in q]; v += p
        o = mesh(v, f, mat('#808080')); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .018; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.vertices); v = np.empty(n * 3); e.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = [tuple(p.vertices) for p in e.polygons]; ed = np.empty(len(e.edges) * 2, int); e.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); bpy.data.objects.remove(o); deg = np.bincount(ed.ravel(), minlength=n)[:, None]
        for _ in range(9): s = np.stack([np.bincount(ed[:, 0], v[ed[:, 1], c], n) + np.bincount(ed[:, 1], v[ed[:, 0], c], n) for c in range(3)], 1); v = v * .4 + .6 * s / np.maximum(deg, 1)
        S_ = np.array([sink(x) for x in v[:, 0]]) - bob; x, z = v[:, 0], v[:, 2] + S_; st = lambda q, lo, hi: np.clip((q - lo) / (hi - lo), 0, 1); wool = np.array([pn.noise(Vector((p[0], p[1], q)) * 9) for p, q in zip(v, z)])
        sand, pale, dark = (np.array(lin(c)) for c in ('#a98058', '#d2b68c', '#6f4a30')); mid = np.interp(x, [p[0] for p in neck], [p[1] for p in neck]); on_neck = (x > .55) & (v[:, 2] > .16 + mid - .45) & (x < neck[-2][0]); under = st(mid - v[:, 2], .02, .10) * on_neck      # the beard along the under side of the neck
        k = np.clip(st(z, 1.72, 1.96) * (x < .45) * (np.abs(v[:, 1]) < .24) + under, 0, 1) * (.75 + .5 * wool); k = np.clip(k, 0, 1)[:, None]; p = (st(1.15 - z, 0, .5) * .8 * (1 - max(a, b)))[:, None]; c = sand * (1 - k) + dark * k; c = c * (1 - p) + pale * p; c = c * (1 + .16 * wool)[:, None]
        for q in self.bits: bpy.data.objects.remove(q)
        self.bits = [mesh(v, f, mat('#ffffff', .75, vcol=True), self.root, cols=c)]; self.trim(a, b, bob, tail, look); return v

    def trim(self, a, b, bob, tail, look):
        """Eyes, ears, tail, halter and rein, laid anew in each picture."""
        K, B, W, T = Kit(), Kit(), Kit(), Kit(); h = lambda x, y, z: (*(lambda q: (q[0], y))(self.at(x, z)), self.at(x, z)[1]); black = np.array(lin('#140c08')); sand, dark = np.array(lin('#a98058')), np.array(lin('#6f4a30')); red = D['madder']
        for y in (1, -1):
            B.ball(h(1.475, y * .083, 2.125), .022, black); K.tube([h(1.38, y * .066, 2.17), h(1.345, y * .10, 2.215), h(1.335, y * .115, 2.265)], [.030, .032, .006], sand, 8); K.tube([h(1.885, y * .036, 1.945), h(1.855, y * .050, 1.955)], .010, black, 5); K.tube([h(1.905, y * .016, 1.895), h(1.84, y * .056, 1.90), h(1.74, y * .062, 1.935)], .006, black, 5)
            W.tube([h(1.62, y * .075, 2.045), h(1.50, y * .092, 2.08), h(1.39, y * .092, 2.14), h(1.345, y * .04, 2.20)], .014, red, 6); T.tassel(h(1.62, y * .085, 2.04), .12, .022, D['gold'], red)
        W.tube([h(1.62, y * p, 2.045 + q) for y, p, q in ((1, .02, .075), (-1, .02, .075), (-1, .072, .0), (-1, .055, -.075), (1, .055, -.075), (1, .072, 0), (1, .02, .075))], .014, red, 6)
        s = self.sink(-.98) - bob; t = [(-.985, 0, 1.55 - s), (-1.04, tail * .4, 1.38 - s), (-1.035, tail * .8, max(.20, 1.16 - s)), (-1.02, tail, max(.10, 1.00 - s))]; K.tube(t, [.034, .024, .020, .034], lambda u: sand if u < .72 else dark, 8)
        s = self.sink(.5) - bob; W.tube([h(1.86, -.045, 1.95), h(1.60, -.13, 1.66), (1.02, -.17, 1.58 - s), (.44, -.24, 1.92 - s)], .011, D['cream'], 6)      # the rein from the peg in the nose
        self.bits += [K.make(CLOTH, self.root), B.make(METAL, self.root), W.make(TIMBER, self.root), T.make(CLOTH, self.root)]

    def build(self):
        """Saddle cloth, wooden saddle, the fork and the gun. Places are those of the standing camel, in metres."""
        top = lambda x: max(np.interp(x, [q[0] for q in HUMP], [q[1] + q[3] for q in HUMP]), 1.75); K = Kit(); rows, cols = [], []; X = np.linspace(-.62, .34, 30)
        for i, x in enumerate(X):
            h = top(x) + .05; w = np.interp(x, [-.62, .34], [.340, .352]); r, c = [], []
            for u in np.linspace(-1, 1, 45):
                au = abs(u); y = math.copysign(w * (1 - (1 - min(1, au * 1.7)) ** 2.2) ** .5 if au < .59 else w + .012 * math.sin(i * .9), u); r.append(Vector((x, y, h - (h - 1.42) * min(1, au * 1.7) ** 2.1 if au < .59 else 1.42 - (au - .59) / .41 * .24))); e = min(i, 29 - i); g = 1 - au
                c.append(D['gold'] if e < 1 or g < .035 else D['cream'] if e < 2 or g < .08 else D['madder'] if e < 4 or g < .15 else D['gold'] if e < 5 or g < .18 else D['team'])
            rows.append(r); cols.append(c)
        self.drape = joint(self.load); K.rows(rows, cols, closed=False); K.make(CLOTH, self.drape); T, W, B = Kit(), Kit(), Kit(); wood = D['wood']
        for x in X[1::3]:
            for y in (1, -1): T.tassel((x, y * (np.interp(x, [-.62, .34], [.340, .352]) + .012), 1.185), .10, .020, D['gold'], D['cream'])
        for x in (-.52, .30):      # two crossed trees of wood, joined by bars
            for y in (1, -1): W.tube([(x - .03, y * .36, 1.58), (x, y * .20, 2.00), (x + .02, -y * .03, 2.20)], .034, wood, 8)
        for y in (1, -1): W.tube([(-.56, y * .27, 1.86), (.36, y * .27, 1.86)], .028, wood, 8)
        W.make(TIMBER, self.load); T.make(CLOTH, self.drape); loft([(2.04, .27, .19), (2.10, .29, .21), (2.16, .27, .19), (2.19, .16, .10)], mat('#96301a', .9), self.load, loc=(-.30, 0, 0), sq=2.6, seg=22, sub=3)      # the cushion he sits on
        iron = np.array(lin('#565e64')); B.tube([(.34, 0, 1.78), (.36, 0, 2.40)], .030, iron, 8); [B.tube([(.36, 0, 2.38), (.36, y * .085, 2.42), (.36, y * .095, 2.58)], .021, iron, 7) for y in (1, -1)]; B.make(METAL, self.load)
        self.gun = g = joint(self.load, (.36, 0, 2.56)); B = Kit(); b, o, d = D['bronze'] * 1.2, D['gold'], D['bronze'] * .65
        B.lathe((0, 0, 0), (1, 0, 0), [(q if q > 0 else q * .7, w_, c_) for q, w_, c_ in [(-.60, .001, o), (-.595, .026, o), (-.56, .034, o), (-.53, .022, o), (-.50, .060, b), (-.48, .082, o), (-.44, .082, o), (-.43, .070, b), (-.12, .066, b), (-.11, .078, o), (-.07, .078, o), (-.06, .062, b), (.26, .056, b), (.27, .068, o), (.31, .068, o), (.32, .052, b), (.74, .046, b), (.76, .062, o), (.86, .072, o), (.865, .038, d), (.80, .034, D['dark'] * .1), (.80, .0004, D['dark'] * .1)]], 18)
        B.tube([(0, -.10, 0), (0, .10, 0)], .024, iron, 8); B.make(METAL, g); W = Kit(); W.tube([(-.39, 0, 0), (-.50, .05, -.02), (-.64, .15, -.06)], [.026, .022, .026], wood, 8); W.make(TIMBER, g)      # the tiller by which he aims
        self.fire, self.jet = gu.flash(g, (.87, 0, 0), .85, .24, 5), gu.flash(g, (-.27, 0, .08), .24, .08, 2); self.jet.rotation_euler = (0, R(-90), 0)
        self.stick = joint(self.root); rod((-.07, 0, 0), (.42, 0, 0), .014, mat('#7c4420', .7), self.stick, seg=8); tube([(.40, 0, 0), (.45, 0, .02), (.48, 0, -.01)], .010, mat('#e6d8b4', .9), self.stick, seg=6); ball(.016, gu.glow('#ff8a1e', 2.0), self.stick, (.485, 0, -.012), seg=8)      # the match on its stick

    def pose(self, anim, i, n, d):
        a = b = low = tail = chew = 0; walk = None; el = 2; slump = 0; fire = 0; dip = 0
        if anim == 'idle': low, tail, chew = (0, .05, .10, .05)[i], (0, .08, 0, -.08)[i], (0, 1, 0, 1)[i]
        if anim in ('walk', 'march', 'run'): walk = i / (8 if anim == 'walk' else n); tail = .06 * math.sin(PI2 * walk)
        if anim in ('guard', 'attack'): a = b = 1; low = 1; tail = (0, .06, 0, -.06)[i % 4] * (anim == 'guard')
        if anim == 'attack': fire = {1: 1, 2: 2}.get(i, 0); el = (3, 5, 9, 11, 8, 5, 3, 2)[i]; dip = (1, 1, .6, .2, 0, 0, 0, 0)[i]
        if anim in ('die', 'rot'):
            t = 1 if anim == 'rot' else i / (n - 1); a, b, slump = eased(t / .55), eased((t - .35) / .55), eased(t / .8); low = .25 * math.sin(math.pi * t); el = 2 + 22 * slump
        self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z') @ Matrix.Scale(CS, 4); self.body(a, b, walk, low, 0, chew, tail)
        bob = spring(self, walk); f, h = self.sink(.30), self.sink(-.52); tip = math.atan2(f - h, .82); mid = -(f + h) / 2 + bob; piv = Vector((-.11, 0, 1.8))
        self.load.matrix_basis = Matrix.Translation(Vector((0, 0, mid)) + piv) @ Matrix.Rotation(tip + (0 if walk is None else R(1.2) * math.sin(2 * PI2 * walk)), 4, 'Y') @ Matrix.Translation(-piv)
        self.drape.scale = (1, 1 + .07 * max(a, b), 1)      # over the folded thighs the cloth lies wider
        kick = {2: -.07, 3: -.05, 4: -.02}.get(i, 0) if anim == 'attack' else 0; self.gun.location = (.36 + kick, 0, 2.56); self.gun.rotation_euler = (0, -R(el), 0); show = lambda g, on_: [setattr(o, 'hide_render', not on_) for o in g.children_recursive]
        show(self.fire, fire == 1); show(self.jet, fire in (1, 2)); self.jet.scale = (1,) * 3 if fire == 1 else (.55,) * 3; bpy.context.view_layer.update(); M = self.load.matrix_world; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); look = 0
        # the gunner astride behind the hump: his seat goes with the saddle
        p = M @ Vector((-.34, 0, 2.18)); tilt = Matrix.Rotation(tip * .6, 4, 'Y'); seat = Matrix.Translation(p) @ F @ tilt @ Matrix.Translation((0, 0, -(pe.HIPZ - .045) * pe.SCALE)); ram = anim == 'guard'
        if ram: look = (0, 14, 0, -14)[i]
        sp = 12 + (4 if walk is not None else 0) + 10 * dip + 46 * slump - (5 if fire == 2 else 0); P_ = pe.P(**{**mo.ASTRIDE, 'sp': sp, 'head': -6 - 6 * dip + 34 * slump, 'hy': look, 'aR': (30, 14, -20), 'eR': 60, 'aL': (30, 14, -20), 'eL': 60}); pe.apply(self.J, P_, d, anim, 0 if anim == 'rot' else i, '', seat=seat); w = .190 + .045 * max(a, b); mo.sit_astride(self.J, ((.150, w, -.195),) * 2, ((-.075, -.030 + .5 * (w - .190), -.28),) * 2); bpy.context.view_layer.update()
        face = F.to_3x3(); G = self.gun.matrix_world; vent = G @ Vector((-.28, 0, .09)); tiller = G @ Vector((-.62, .14, -.05)); rest = p + face @ Vector((.20, -.20, .20)); show(self.stick, slump < .5)
        if slump < .4:
            hand = rest.lerp(vent + face @ Vector((-.17, -.17, .06)), dip); pe.reach(self.J, 'L', tiller, face @ Vector((-.3, 1, -.5))); pe.reach(self.J, 'R', hand, face @ Vector((-.3, -1, -.5))); aim = (vent - hand).normalized().lerp(face @ Vector((.55, -.15, .85)), 1 - dip)
            q = self.J['handR'].matrix_world.translation if True else hand; self.stick.matrix_basis = self.root.matrix_world.inverted() @ Matrix.Translation(q) @ aim.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Scale(CS, 4)
        else:
            for sd, y in (('L', 1), ('R', -1)): pe.reach(self.J, sd, M @ Vector((.12, y * .30, 1.86)), face @ Vector((-.4, y, -.2)))      # his arms hang down on both sides of the saddle
        for o in (self.J['pool'], *self.J['pool'].children): o.hide_render = True
        bpy.context.view_layer.update()


px.SETS['camelgun'] = [('idle', 4, '', None), ('walk', 8, '', None), ('guard', 4, '', None), ('attack', 8, '', None), ('die', 6, '', None), ('rot', 1, '', None)]; px.TIMES['camelgun'] = {'attack': 1.2, 'guard': 2.4}; px.TWIN['camelgun'] = {30: 29}
px.MOUNTED = (*px.MOUNTED, 'camelgun'); px.Mounted = CamelGun; px.SIZE = .78; px.SW, px.SH, px.SAX, px.SAY = core.fit(360, 340, 176, 228)
if __name__ == '__main__':
    if JOB[0] == 'sheet': px.assemble('camelgun')
    else:
        if len(JOB) > 2: os.environ['FR'] = JOB[2] if JOB[2] != 'test' else '0,5,8,12,17,18,26,29'
        px.render_dir('camelgun', int(JOB[1]))
    print('done', ':'.join(JOB))
    if os.path.exists(px.TMP): os.remove(px.TMP)
