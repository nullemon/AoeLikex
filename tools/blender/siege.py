"""The siege weapons, drawn anew with their men (docs/answers-new.md, 29 December 2026): stonethrower, mahashila, rathamusala, siegegun, ram.

    python3 tools/blender/siege.py <outdir> <unit>:<dir>[:frames]     one direction (0-7), all or chosen pictures
    python3 tools/blender/siege.py <outdir> sheet:<unit>              packs the eight directions into <outdir>

All forms are ours. No animal skins, no gods, no sacred signs. The parts common to all are here; each machine has a file of its own (siege_<unit>.py).
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
if __name__ == '__main__': sys.modules['siege'] = sys.modules['__main__']
JOB = sys.argv[2].split(':'); SHEET = JOB[0] == 'sheet'; WHO_ = JOB[1] if SHEET else JOB[0]; sys.argv[2] = 'supplycart:0'
if len(JOB) > 2: os.environ['FR'] = JOB[2]
from kit import *
from core import OUT
import core, json, people as pe, pixel_art as px, gunpowder as gu, moves_foot as mf
from people import edged, P, STAND, MAD
from horse import DYE as D, Kit, TIMBER, METAL, CLOTH, fine
R = math.radians; PI2 = 2 * math.pi; V = Vector; hue = lambda h: np.array(core.lin(h)[:3])
TEAK, OAK, PALE, DARK, IRON, ROPE, BRASS, STONE = [hue(h) for h in ('#6b4327', '#80542f', '#a87a4a', '#3d2718', '#50514f', '#c9aa6c', '#e0a640', '#9c9486')]
STEEL = ('#ffffff', .45, .30)


class Parts:
    """Three heaps of small parts, one for each stuff; done() makes them one mesh each on a joint."""
    def __init__(self, par): self.par, self.W, self.M, self.B, self.S = par, Kit(), Kit(), Kit(), Kit()
    def done(self):
        for K, look in ((self.W, TIMBER), (self.M, METAL), (self.B, CLOTH), (self.S, STEEL)):
            if K.v: K.make(look, self.par)

    def bar(self, a, b, w, h, col=TEAK, up=(0, 0, 1), ch=.20, K=None, end=None):
        """A squared beam with its edges taken off: w and h are half its width and height. Light above, dark below."""
        a, b = V(a), V(b); x = (b - a).normalized(); u = V(up); u = (u - x * u.dot(x)).normalized(); s = u.cross(x); c = min(w, h) * ch * 1.3
        sec = [(w - c, h), (w, h - c), (w, -h + c), (w - c, -h), (-w + c, -h), (-w, -h + c), (-w, h - c), (-w + c, h)]; tone = (1.28, 1.30, .74, .62, .62, .74, 1.30, 1.28) if u.z > .3 else (1.12, 1.12, .92, .92, .92, .92, 1.12, 1.12)
        ring = lambda p, k=1.: [p + s * (i * k) + u * (j * k) for i, j in sec]; K = K or self.W; e = np.asarray(col) * 1.45 if end is None else end; A_, B_ = ring(a), ring(b)
        face = (1.75, 1.02, .50, .58, .50, 1.02, 1.75, 1.22) if u.z > .3 else (1.45, 1.0, .62, .80, .62, 1.0, 1.45, 1.12)      # each face by itself, so that it stays flat: the taken-off edges catch the light above and are dark below
        for i in range(8): j = (i + 1) % 8; K.rows([[A_[i], A_[j]], [B_[i], B_[j]]], [[np.asarray(col) * face[i]] * 2] * 2, closed=False)
        for p, q in ((a, A_), (b, B_)): K.rows([[p] * 8, q], [[e * .8] * 8, [e] * 8])
        return x, s, u

    def band(self, a, b, t, w, h, wide=.045, col=IRON, rivets=True, up=(0, 0, 1)):
        """An iron band round the beam a-b at t (0..1), with rivets on its cheeks."""
        a, b = V(a), V(b); x = (b - a).normalized(); p = a.lerp(b, t); _, s, u = self.bar(p - x * wide, p + x * wide, w + .016, h + .016, col, up, .22, self.S, col)
        if rivets:
            for e in (1, -1):
                for k in (-.5, .5): self.S.ball(p + s * e * (w + .018) + u * k * h, .020, col * 2.1, 6); self.S.ball(p + u * e * (h + .018) + s * k * w, .020, col * 2.1, 6)

    def cap(self, p, axis, r, L=.10):
        """A brass cap on the end of a beam."""
        self.M.lathe(p, axis, [(-L, r * 1.02, BRASS * .7), (-L * .9, r * 1.12, BRASS), (-L * .2, r * 1.12, BRASS), (0, r * .95, BRASS), (L * .22, r * .5, BRASS), (L * .5, r * .42, BRASS), (L * .75, .001, BRASS)], 12)

    def rope(self, pts, r=.026, sub=4, K=None):
        """A thick twisted rope: the strands go round it."""
        P_ = fine(pts, sub) if len(pts) > 2 else [V(pts[0]).lerp(V(pts[1]), k / 10) for k in range(11)]; L = sum((b - a).length for a, b in zip(P_[:-1], P_[1:])); n = max(3, int(L / .035)); Q, acc = [], [0]
        for a, b in zip(P_[:-1], P_[1:]): acc.append(acc[-1] + (b - a).length)
        for k in range(n + 1):
            t = L * k / n; j = min(len(P_) - 2, max(0, int(np.searchsorted(acc, t)) - 1)); Q.append(P_[j].lerp(P_[j + 1], (t - acc[j]) / max(1e-6, acc[j + 1] - acc[j])))
        rows, cols = [], []
        for i, p in enumerate(Q):
            d = Q[min(i + 1, n)] - Q[max(i - 1, 0)]; q = d.to_track_quat('Z', 'Y').to_matrix(); rows.append([p + q @ V((r * math.cos(g), r * math.sin(g), 0)) * (1 if (s - i) % 3 else .84) for s, g in ((s, PI2 * s / 6) for s in range(6))]); cols.append([ROPE * (1.08 if (s - i) % 3 else .50) for s in range(6)])
        (K or self.B).rows(rows, cols)

    def coil(self, a, b, r, n=4, t=.024):
        """Rope wound n times round something from a to b."""
        a, b = V(a), V(b)
        for k in range(n): p = a.lerp(b, (k + .5) / n); d = (b - a).normalized() * (t * .95); self.B.lathe(p, tuple(d), [(-t, r, ROPE * .5), (-t * .5, r + t * .9, ROPE), (t * .5, r + t * .9, ROPE * 1.08), (t, r, ROPE * .5)], 12)

    def cloth(self, line, drop, wave=.02, border=2, out=(0, 0, 0), fringe=True, down=(0, 0, -1), nz=12, ny=None):
        """A cloth in the owner's colour with a gold border, hanging from a line of points."""
        L = fine(line, 6) if len(line) > 2 else [V(line[0]).lerp(V(line[1]), k / 16) for k in range(17)]; n = len(L) - 1; o, dn = V(out), V(down); nrm = (L[-1] - L[0]).cross(dn).normalized(); rows, cols = [], []
        for j in range(nz + 1):
            v = j / nz; r_, c_ = [], []
            for i, p in enumerate(L):
                f = math.sin(i / n * PI2 * 2.5) * wave * v; r_.append(p + dn * (drop * v) + nrm * f + o * math.sin(v * math.pi / 2)); e = min(i, n - i, nz - j); c_.append(D['gold'] if e in (0, 1) else D['team'] * .62 if e == 2 else D['team'] * (1.0 + .12 * math.cos(i / n * PI2 * 2.5)))
            rows.append(r_); cols.append(c_)
        self.B.rows(rows, cols, closed=False)

    def tusker(self, p, way, s=1.):
        """The carved end of a beam: an elephant's head with raised trunk, brass on its brow and tusks. Only a carver's animal."""
        q = V(way).normalized(); q.z = 0; q.normalize(); y = V((-q.y, q.x, 0)); z = V((0, 0, 1)); at = lambda a, b, c: V(p) + (q * a + y * b + z * c) * s; w = OAK * 1.1
        self.W.lathe(at(-.06, 0, 0), tuple(q + z * .15), [(-.10 * s, .10 * s, TEAK), (0, .155 * s, w), (.08 * s, .165 * s, w), (.16 * s, .135 * s, w * 1.1), (.23 * s, .085 * s, w), (.26 * s, .001, w)], 12)
        self.W.tube(fine([at(.12, 0, -.03), at(.24, 0, -.13), at(.34, 0, -.14), at(.41, 0, -.03), at(.40, 0, .08), at(.33, 0, .11)], 4), [(.085 - .055 * k / 20) * s for k in range(21)], lambda t: w * (1.1 if int(t * 14) % 2 else .72), 8)
        for e in (1, -1):
            self.W.lathe(at(-.02, e * .13, .02), tuple(y * e - q * .45), [(-.02 * s, .001, TEAK), (-.01 * s, .13 * s, TEAK * .8), (.012 * s, .15 * s, w * 1.2), (.03 * s, .10 * s, w), (.032 * s, .001, w * .8)], 12)
            self.M.tube(fine([at(.14, e * .075, -.07), at(.25, e * .105, -.10), at(.34, e * .10, -.02)], 4), [(.032 - .022 * k / 8) * s for k in range(9)], hue('#f0e2c0'), 6); self.W.ball(at(.12, e * .115, .05), .022 * s, DARK * .4, 6)
        self.M.lathe(at(.09, 0, .12), tuple(z + q * .7), [(0, .075 * s, BRASS * .7), (.02 * s, .075 * s, BRASS), (.035 * s, .045 * s, BRASS), (.06 * s, .001, BRASS)], 10)


def wheel(par, p, y, r=.36, spokes=8, t=.055, team=True, solid=False, spikes=0):
    """A big wheel: thick felloes, broad spokes, iron tyre with studs, brass nave. A quarter of a turn looks the same again."""
    w = joint(par, p); G = Parts(w); N = 48; ang = [PI2 * k / N for k in range(N + 1)]; f = .085 if r > .3 else .07
    for K, sec, cs in ((G.W, ((-f, -t), (-f, t), (-.018, t), (-.018, -t)), [OAK * .7, OAK * 1.25, OAK * 1.1, OAK * .8]), (G.S, ((-.026, -t - .006), (-.026, t + .006), (.004, t + .006), (.004, -t - .006)), [IRON, IRON * 1.7, IRON * 1.5, IRON])): K.rows([[((r + a) * math.cos(q), b, (r + a) * math.sin(q)) for a, b in sec] for q in ang], [cs] * (N + 1))
    if solid:
        G.W.lathe((0, -y * t * .8, 0), (0, y, 0), [(0, .001, OAK), (0, r - f, OAK), (t * 1.6, r - f, OAK * 1.1), (t * 1.6, .001, OAK * 1.1)], 24)
        for k in (-1, 0, 1): G.S.rows([[V((a * (r - .03), y * (t * .8 + b), k * r * .52 + c)) for b, c in ((0, -.028), (.02, -.028), (.02, .028), (0, .028))] for a in (-math.sqrt(1 - (k * .52) ** 2), math.sqrt(1 - (k * .52) ** 2))], [[IRON * 1.3] * 4] * 2)
    else:
        for k in range(spokes): q = PI2 * k / spokes; o = V((math.cos(q), 0, math.sin(q))); G.bar(o * .05, o * (r - f + .015), .036, .036, D['team'] if team and k % (spokes // 4) == 0 else OAK * 1.1, (0, y, 0))
    for k in range(12): q = PI2 * k / 12; G.S.ball((r * .955 * math.cos(q), y * (t + .012), r * .955 * math.sin(q)), .020, IRON * 2.2, 6)
    for k in range(spikes): q = PI2 * k / spikes; o = V((math.cos(q), 0, math.sin(q))); G.S.lathe(o * r, tuple(o), [(-.01, .040, IRON), (.02, .036, IRON * 1.8), (.13, .002, IRON * 2.4)], 6)
    G.M.lathe((0, -y * (t + .03), 0), (0, y, 0), [(0, .001, BRASS), (0, .090, BRASS * .7), (.02, .100, BRASS), (.09, .105, BRASS), (.12, .090, BRASS * .8), (.16, .080, BRASS), (.20, .050, BRASS), (.23, .001, BRASS)], 14); G.done(); return w


# ------------------------------------------------------------------ the men
SKINS = ('#8f5630', '#7a4527', '#a06238', '#80492a', '#99603a', '#6f3f24')
def crew(kinds):
    """kinds: name -> 'bare', 'tunic' or 'officer'. Dhoti, headcloth and sash; the officer has a coat in the owner's colour."""
    dh = lambda c, b: edged(c, (.012, b), (.008, c), (.006, b)); DH = (('#efe3c6', '#8a2f1c'), ('#d9b777', '#5a2a18'), ('#f3ead2', '#2b3f6b')); out = {}
    for n, (k, what) in enumerate(kinds.items()):
        g = dict(skin=SKINS[n % 6], dhoti=dh(*DH[n % 3]), hat='pagri', plain=True, cloth=(TEAM, '#efe6d0', TEAM, '#e0a540')[n % 4], trim=('#f0dfae', TEAM)[n % 2], beard=(None, 'short', None)[n % 3], tache=('up', 'droop', 'thin')[n % 3], torso='bare')
        if what == 'tunic': g.update(torso='tunic', coat=edged('#e9dcbc', (.012, MAD)), skirt=edged('#e9dcbc', (.010, MAD)), sleeve=edged('#e9dcbc', (.012, MAD)))
        if what == 'officer': g.update(torso='tunic', coat=edged(TEAM, (.014, '#e8b84a')), skirt=edged(TEAM, (.012, '#e8b84a')), sleeve=edged(TEAM, (.014, '#e8b84a')), cloth='#f3ead2', trim=TEAM, beard='short', tache='up')
        pe.GEAR[k] = dict(nopleat=True, hem=.165, shins=None, barefoot=what != 'officer', **g); pe.KIN[k] = 'swordsman'; pe.SETS[k] = pe.SETS['swordsman']; gu.ARMS[k] = {'none': gu.none_, 'linstock': gu.linstock}
    pe.OWN = (*pe.OWN, *kinds)
    for k in kinds:
        J = out[k] = pe.soldier(k, True)
        for o in J['pool'].children: o.parent = J['pool']
    return out


class Machine:
    MEN = {}; G = 1.      # G: how much larger the machine is than it is written down; the men are never scaled
    def __init__(self, kind=None): self.root = joint(); self.car = joint(self.root); self.car.scale = (self.G,) * 3; self.sets = {}; self.men = crew(self.MEN) if self.MEN else {}; self.build()
    def rock(self, pitch, dx=0., dz=0.):
        """The frame pitches on its axles (degrees, nose down) and rolls a little ahead; the wheels stay on the ground."""
        if not hasattr(self, 'hubs'): self.hubs = [w.location.copy() for w in self.wheels]
        self.car.location = (dx, 0, dz); self.car.rotation_euler = (0, R(pitch), 0)
        for w, h in zip(self.wheels, self.hubs): w.location = h + V((0, 0, (h.x * math.sin(R(pitch)) - dz / self.G))); w.rotation_euler.y += dx / self.G / max(.2, h.z)
    def show(self, g, on): [setattr(o, 'hide_render', not on) for o in g.children_recursive]
    def fresh(self, name='live'):
        """Ropes and other things that are different in every picture: thrown away and made anew."""
        if name in self.sets: [bpy.data.objects.remove(o) for o in [*self.sets[name].children_recursive, self.sets[name]]]
        self.sets[name] = joint(self.car); return Parts(self.sets[name])
    def put(self, k, x, y, turn, d, anim, i, pose, R_=None, L_=None, item='none'):
        """Man k at (x, y), looking to turn (0: ahead, 90: left); R_ and L_: what his hands hold, in the machine's own measure."""
        q = Matrix.Rotation(R(-turn), 3, 'Z'); s = pe.SCALE; own = lambda t: tuple(((q @ (V(t) - V((x, y, 0)))) / s) - V((pose.get('x', 0), pose.get('y', 0), 0)))
        p = dict(pose)
        if R_ is not None: p.update(armR=1, oR=own(R_))
        if L_ is not None: p.update(armL=1, oL=own(L_))
        J = self.men[k]; pe.apply(J, pe.P(**p), d - turn / 45, 'walk' if anim == 'walk' else 'idle', i, item); g = Matrix.Rotation(R(-45 * d), 4, 'Z') @ V((x, y, 0))
        for o in (J['root'], J['loose'], J['pool']): o.location.x += g.x; o.location.y += g.y


ELB = dict(vR=(-.4, -1, -.6), vL=(-.4, 1, -.6))
WORK = dict(foot=1, gL=(.17, .09, 0), gR=(-.20, -.09, 0), tL=6, tR=24, fR=14, dz=.06, sp=16, head=-6, **ELB)      # a braced man
EASE = {**STAND, **ELB}
def push(i, late=0, sp=24): return {**pe.walk(8)[int(i + late) % 8], 'sp': sp, 'head': -14, 'dz': .04, **ELB}
def look(x, y, how='brow', lean=0):      # he looks after the stone: a hand over his eyes, or his arm stretched out after it
    p = {**EASE, 'sp': 2 + lean, 'head': -20, 'dz': .02, 'gL': (.10, .10, 0), 'gR': (-.12, -.09, 0)}; return (p, V((x + .20, y - .05, 1.47)), None) if how == 'brow' else (p, V((x + .56, y - .10, 1.45)), None) if how == 'point' else (p, V((x + .12, y - .26, 1.72)), V((x + .12, y + .26, 1.72)))
def boulder(par, p, r, seed=0): return ball(r, mat(('#9c9486', '#b3aa9a', '#857d70')[seed % 3], .95, noise=.22, scale=9), par, p, (1, 1, .9), seg=14)


import importlib
SETUP = dict(ram=(.76, (600, 460, 290, 300)), stonethrower=(.76, (700, 720, 340, 520)), mahashila=(.76, (700, 620, 340, 430)), rathamusala=(.76, (640, 520, 320, 340)), siegegun=(.76, (700, 520, 340, 330)))
size_, room = SETUP[WHO_]; own = importlib.import_module('siege_' + WHO_)
px.SETS[WHO_] = [(n, c, '', None) for n, c in own.SETS]; px.TIMES[WHO_] = own.TIMES; px.TWIN[WHO_] = getattr(own, 'TWIN', {}); px.MOUNTED = (*px.MOUNTED, WHO_); px.Mounted = own.Unit; px.SIZE = size_; px.SW, px.SH, px.SAX, px.SAY = core.fit(*room)

if __name__ == '__main__':
    if SHEET:
        entry = {}; px.SPR = OUT; px.manifest = lambda edit: edit({'units': entry}); import sheets; sheets.SPR = OUT
        px.assemble(WHO_); json.dump({'group': 'units', 'entry': entry[WHO_]}, open(os.path.join(OUT, WHO_ + '.json'), 'w'))
    else: px.render_dir(WHO_, int(JOB[1]))
    if os.path.exists(px.TMP): os.remove(px.TMP)
    print('done', ':'.join(JOB))
