"""The people of the opening film at work: mahout, drummer and guard on the elephant, spearmen and flag bearers on foot. Every member gives
    .static()   [dict(name, F, mat, rest, col)]   parts that never change: faces, material, place at rest, colour per point
    .at(k)      [points of every part]            for the picture k (24 a second)
so that the same army can be shown as a quick grey sketch or rendered by opening_film.py.
"""
import math
import numpy as np
from opening_elephant import *
from opening_people import Man, lin3, closed, grid, A0

FPS = 24.


def tube(c, r, seg=8):
    c = np.asarray(c, float); n = len(c); r = np.broadcast_to(np.asarray(r, float), n); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; x = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (0, 1, 0)); X = []
    for t in T: x = x - t * (x @ t); x = x / (np.linalg.norm(x) + 1e-12); X.append(x)
    X = np.array(X); Y = np.cross(T, X); a = np.arange(seg) * 2 * math.pi / seg; P = c[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None]); i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); k = (j + 1) % seg; return P.reshape(-1, 3), np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j], -1).reshape(-1, 4)


def solid(f, lo, hi, cell): ax, P = grid(lo, hi, cell); return nets(closed(np.broadcast_to(f(P), [len(a) for a in ax])), np.array([a[0] for a in ax]), cell)
def turned(prof, seg=20): return tube([(0, 0, z) for z, _ in prof], [r for _, r in prof], seg)
def paint(V, col, seed=0, vary=.12, dust=.12): V = np.asarray(V); c = np.repeat(lin3(col)[None], len(V), 0) * (1 + vary * 2 * (speck(V + seed, 9.) - .5) + vary * 2 * (speck(V + seed, 45.) - .5))[:, None]; q = dust * (.4 + 1.2 * speck(V + seed, 4.))[:, None]; return c * (1 - q) + lin3('#9a7d58') * q
def put(M, V): return np.asarray(V) @ M[:3, :3].T + M[:3, 3]


class Things:
    """A bundle of rigid things, each fixed to a moving place."""
    def __init__(s): s.p = []
    def add(s, name, V, F, mat, col, where, seed=0, dust=.12): s.p.append((dict(name=name, F=F, mat=mat, rest=np.asarray(V, np.float32), col=paint(V, col, seed, dust=dust)), np.asarray(V, float), where))
    def static(s): return [p[0] for p in s.p]
    def at(s, places): return [put(places[w], V) for _, V, w in s.p]


def spear(T, where, long=2.45, g=None, low=1.05):
    """Ash shaft, held at the origin; leaf blade, socket, a tuft of horse hair."""
    b = g.uniform(-.012, .012) if g is not None else 0; z = np.linspace(-low, long - low, 16); T.add('shaft', *tube(np.stack([b * np.sin((z + low) / long * math.pi) * 3, 0 * z, z], 1), np.interp(z, [-low, long - low], [.0160, .0120]), 7), 'wood', '#6b4b2c', where); top = long - low
    P, F = tube([(0, 0, top + q) for q in (-.14, -.02, 0, .05, .13, .24, .30)], [.0155, .0155, .012, .026, .036, .017, .001], 10); P[:, 1] *= np.where(P[:, 2] > top + .01, .28, 1); T.add('blade', P, F, 'iron', '#8b8a86', where, dust=.05); T.add('tuft', *tube([(0, 0, top + q) for q in (-.26, -.21, -.15, -.12)], [.006, .034, .030, .014], 9), 'hair', '#5e1712', where)


def shield(T, where, r=.29, col='#2a1a12'):
    """Round shield of lacquered hide: domed, rolled rim, four bosses."""
    q = np.linspace(0, 1, 10); P, F = tube([(0, 0, .085 * r / .29 * (1 - t * t)) for t in q], np.maximum(q * r, .001), 28); T.add('shield', P, F, 'leather', col, where, dust=.22); a = np.linspace(0, 2 * math.pi, 33); T.add('rim', *tube(np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1), .010, 7), 'leather', '#4d2c18', where)
    for k in range(4): x, y = .42 * r * math.cos(k * math.pi / 2 + .78), .42 * r * math.sin(k * math.pi / 2 + .78); P, F = turned([(.0, .034), (.006, .033), (.016, .022), (.024, .006), (.025, .001)], 12); T.add('boss', P + [x, y, .066 * r / .29], F, 'brass', '#a07a35', where, dust=.05)


def sword(T, where):
    t = np.linspace(0, 1, 14); P, F = tube(np.stack([-.80 * t, 0 * t, -.02 - .10 * t - .10 * t * t], 1), .022 * (1 - .35 * t), 9); P[:, 1] *= .45; T.add('scabbard', P, F, 'leather', '#3b1a14', where); T.add('hilt', *tube([(.02, 0, -.02), (.12, 0, .01), (.15, 0, .018)], [.012, .011, .026], 9), 'brass', '#9a7534', where)


class Foot:
    """A man marching with spear, shield and sword, or with a flag on a long pole."""
    def __init__(s, seed, x=0., y=0., v=1., cell=.022, flag=None):
        g = np.random.RandomState(500 + seed); s.m = Man('spear' if flag is None else 'bearer', seed, cell); s.x, s.y, s.v = x, y, v; s.T_ = g.uniform(.98, 1.14); s.th = Things(); s.lean = (g.normal() * .05, g.normal() * .05); s.how = 'flag' if flag else g.choice(['shoulder', 'upright', 'slant'], p=[.35, .45, .2]); s.w = g.uniform(0, 6.28, 4); s.pole = flag
        if flag: z = np.linspace(-1.0, flag, 24); s.th.add('pole', *tube(np.stack([0 * z, 0 * z, z], 1), np.linspace(.022, .015, 24), 8), 'wood', '#5a2a1c', 'spear'); s.th.add('knob', *(lambda P: (P[0] + [0, 0, flag], P[1]))(turned([(0, .018), (.02, .035), (.05, .04), (.08, .02), (.12, .026), (.24, .001)], 12)), 'brass', '#a07a35', 'spear')
        else: spear(s.th, 'spear', g.uniform(2.3, 2.9), g)
        s.sh = flag is None and g.rand() < .75
        if s.sh: shield(s.th, 'shield', g.uniform(.25, .31), g.choice(['#2a1a12', '#3a1813', '#40301c', '#1f1a18']))
        if g.rand() < .6: sword(s.th, 'sword')
    def static(s): return [dict(name=n, F=F, mat=m, rest=V, col=c) for n, V, F, W, m, c in s.m.parts] + s.th.static()
    def places(s, k):
        t = k / FPS; m = s.m; z = m.size; bob = .02 * math.sin(4 * math.pi * t / s.T_ + s.w[0]); H = {'shoulder': ((.24, -.10, 1.22 + bob), (-.3, .9, -.5)), 'upright': ((.30, -.30, 1.08 + bob), (-.5, .8, -.6)), 'slant': ((.26, -.24, .98 + bob), (-.6, .7, -.4)), 'flag': ((.26, -.06, 1.18 + bob), (-.3, .9, -.5))}[s.how]; c = {-1: H}
        if s.sh: c[1] = ((.22, .26, 1.12 - bob), (-.4, .9, -.4))
        elif s.pole: c[1] = ((.27, .02, .98 + bob), (-.4, .9, -.4))
        B = m.march(t, s.x, s.y, s.v, s.T_, carry=c); C = B['chest']; sw = math.sin(2 * math.pi * t / s.T_ + s.w[1]); up = V3(*{'shoulder': (-.42, .10, 1), 'upright': (.03, 0, 1), 'slant': (.35, -.06, 1), 'flag': (0, 0, 1)}[s.how]); up = up + ([s.lean[0] + .03 * sw, s.lean[1] + .02 * sw, 0] if not s.pole else [.012 * sw, .008 * sw, 0]); pl = {'spear': m.grip(B, -1, up)}
        if s.sh: h = (B['lowL'] @ np.append(V3(.0, .46, 1.02) * z, 1))[:3]; Q = np.eye(4); Q[:3, :3] = C[:3, :3]; Q[:3, 3] = h + C[:3, :3] @ V3(.05, .06, 0); pl['shield'] = Q @ rot('x', -72) @ rot('y', 22)
        pl['sword'] = B['pelvis'] @ move(V3(.02, .175, 1.0) * z) @ rot('y', -18 + 8 * sw); return B, pl
    def at(s, k): B, pl = s.places(k); return s.m.mesh(B) + s.th.at(pl)
    def tip(s, k): """Where the flag is tied to the pole."""; return (s.places(k)[1]['spear'] @ np.array((0, 0, s.pole, 1)))[:3]


def fists(m, M, to):
    """Turns each closed hand about what it holds, so that the shaft stays inside the fist. to: {side: direction of the shaft}. Only for men dressed by opening_dress.py."""
    q = getattr(m, 'suit', None)
    if q is None: return
    for sd, b in to.items():
        k = 'L' if sd > 0 else 'R'; a = M['hand' + k][:3, :3] @ q.hold[sd]; b = b / np.linalg.norm(b); w = np.cross(a, b); n = np.linalg.norm(w)
        if n < 1e-6: continue
        w /= n; h = math.atan2(n, a @ b); X = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); R_ = np.eye(4); R_[:3, :3] = np.eye(3) + math.sin(h) * X + (1 - math.cos(h)) * X @ X; g = m.grip(M, sd)[:3, 3]; M['hand' + k] = move(g) @ R_ @ move(-g) @ M['hand' + k]
def on_thigh(m, M, sd, A, along=.36, high=.164):
    """The open hand rests on the thigh and moves with it. A: axes of the seat. Returns the way of the fingers and the way out of the back of the hand."""
    from opening_people import H0, K0, W0
    k = 'L' if sd > 0 else 'R'; z = m.size; f = lambda v: V3(v[0], v[1] * sd, v[2]) * z; h, kn = put(M['thigh' + k], f(H0)), put(M['thigh' + k], f(K0)); u = (kn - h) / np.linalg.norm(kn - h); n = A[:, 2] + .40 * sd * A[:, 1]; n = n - u * (n @ u); n /= np.linalg.norm(n)
    w = m.hand(M, sd, h + (kn - h) * along + n * high * z); d = u - .20 * n - .22 * sd * A[:, 1]; d /= np.linalg.norm(d); n = n - d * (n @ d); n /= np.linalg.norm(n); Q = np.eye(4); Q[:3, :3] = np.stack([d, n, np.cross(d, n)], 1); Q[:3, 3] = w; M['hand' + k] = Q @ move(-f(W0)); return d, n


class Howdah:
    """A small seat of wood, rope and cushions on the elephant's back: a drummer with two kettle drums, who beats the time of the march, and a guard with a spear; a mahout behind the ears. The seat comes late after every step of the animal and swings a little too far."""
    def __init__(s, rec, J_, seed=0, dress=None):      # dress: fineness of the clothes of opening_dress.py, for the elephant that is seen near
        g = np.random.RandomState(70 + seed); s.rec, s.k = rec, J_; T = s.T = Things(); X, Y, Z = .74, .50, .40; w = '#5a3a20'; j = lambda q: g.uniform(-q, q)
        def beam(a, b, r, col=w): a, b = np.array(a, float), np.array(b, float); T.add('beam', *tube([a, a * .98 + b * .02, a * .5 + b * .5 + [j(.004), j(.004), j(.004)], a * .02 + b * .98, b], [r * .8, r, r * 1.02, r, r * .8], 10), 'wood', col, 'seat', dust=.2)
        for sy in (1, -1): beam((-X - .09, sy * Y, .02), (X + .09, sy * Y, .02), .038); beam((-X - .04, sy * Y, Z), (X + .06, sy * Y, Z), .027); beam((-X, sy * Y, Z * .5), (X, sy * Y, Z * .5), .015)
        for sx in (1, -1): beam((sx * X, -Y - .08, .0), (sx * X, Y + .08, .0), .038); beam((sx * X, -Y - .05, Z - .01), (sx * X, Y + .05, Z - .01), .027)
        for x in np.linspace(-X, X, 6):
            for sy in (1, -1): c = abs(abs(x) - X) < .01; beam((x, sy * Y, -.02), (x, sy * Y, Z + (.10 if c else 0)), .022 if c else .013)
        for sx in (1, -1):
            for y in (-.17, .17): beam((sx * X, y, 0), (sx * X, y, Z), .013)
            for sy in (1, -1): P, F = turned([(0, .02), (.015, .034), (.045, .038), (.07, .022), (.085, .012), (.10, .001)], 14); T.add('knob', P + [sx * X, sy * Y, Z + .10], F, 'brass', '#a07a35', 'seat', dust=.06)
        V, F = solid(lambda P: ((abs(P[0]) / (X + .05)) ** 8 + (abs(P[1]) / (Y + .05)) ** 8 + (abs(P[2] - .07) / .075) ** 2.5) ** (1 / 3) * .1 - .1, (-X - .1, -Y - .1, -.05), (X + .1, Y + .1, .2), .025); T.add('mattress', V, F, 'quilt', '#7d6a45', 'seat', dust=.2); a = np.linspace(0, 2 * math.pi, 26)
        for sx in (1, -1):
            for sy in (1, -1):
                for q in range(4): T.add('lash', *tube(np.stack([sx * X + .052 * np.cos(a), sy * Y + .02 * np.sin(2 * a), .02 + .014 * q + .045 * np.sin(a) * (1 if q % 2 else -1)], 1), .0065, 6), 'rope', '#8f7446', 'seat')
        s.shp = {}
        for sy in (1, -1):
            for k, x in enumerate((-.42 + j(.04), .30 + j(.05))): n = 'sh%d%d' % (sy, k); shield(T, n, .23 + j(.02), g.choice(['#3a1813', '#2a1a12', '#40301c'])); s.shp[n] = move((x, sy * (Y + .035), .22)) @ rot('x', -sy * 84) @ rot('z', 40 * k)
        # kettle drums: copper bowls, hide laced down with cords
        s.drum = [V3(.50, .17, .27), V3(.50, -.20, .27)]
        for i, (c, r) in enumerate(zip(s.drum, (.165, .195))):
            h = .24; q = np.linspace(0, 1, 12); P, F = tube([(0, 0, -h * (1 - t)) for t in q], np.maximum(r * np.sqrt(1 - (1 - q) ** 2.2), .004), 26); T.add('bowl', P + c, F, 'brass', '#8a5526', 'seat', dust=.15); P, F = tube([(0, 0, z) for z in (-.022, .002, .008, .010)], [r * 1.02, r * 1.02, r * .98, .001], 26); T.add('skin', P + c, F, 'leather', '#c9b48c', 'seat', dust=.2)
            z_ = np.arange(37); an = z_ / 18 * math.pi; T.add('lace', *tube(np.stack([r * 1.03 * np.cos(an) * np.where(z_ % 2, 1, .82), r * 1.03 * np.sin(an) * np.where(z_ % 2, 1, .82), np.where(z_ % 2, -.02, -.13)], 1) + c, .004, 5), 'rope', '#8f7446', 'seat')
        s.men = [Man('bearer', 211 + seed, .016), Man('archer', 207 + seed, .014, coat='#b9ab8e')]; s.mah = Man('mahout', 262 + seed, .016)
        for m_, c_ in zip(s.men + [s.mah], (('#8a2319', '#b5651d', '#cbb88f'), ('#cbb88f', '#8a2319', '#b5651d'), ('#b5651d', '#cbb88f', '#7a3a1c'))[seed % 3]):      # no two of the crew in the same turban
            m_.parts = [(n_, V_, F_, W_, q_, col_ * lin3(c_) / col_.mean(0) if n_ in ('turban', 'tail') else col_) for n_, V_, F_, W_, q_, col_ in m_.parts]
        spear(T, 'spear', 2.05, g, 1.12)
        for n in ('st1', 'st-1'): T.add('stick', *tube([(0, 0, -.05), (0, 0, .10), (.012, 0, .20), (.035, 0, .25), (.055, 0, .25)], [.009, .008, .008, .011, .012], 7), 'wood', '#6b4b2c', n)
        T.add('ankus', *tube([(0, 0, -.16), (0, 0, .28), (0, 0, .33), (0, 0, .38)], [.012, .011, .013, .003], 8), 'iron', '#4d4842', 'ankus'); T.add('hook', *tube([(0, 0, .30), (.04, 0, .32), (.06, 0, .29), (.05, 0, .26)], [.008, .008, .006, .003], 7), 'iron', '#4d4842', 'ankus'); s.w = g.uniform(0, 6.28, 6); s.sway(); s.dressed = False
        if dress is not None: s.dressed = True; import opening_dress; opening_dress.crew(s, dress)

    def sway(s):
        L = [r[s.k.index('loin')] for r in s.rec]; an = lambda M: np.array((math.degrees(math.atan2(M[2, 1], M[2, 2])), math.degrees(-math.asin(M[2, 0])), 0.)); q = an(L[0]) * 1.; v = np.zeros(3); v[0] = (an(L[1])[0] - q[0]) * FPS; w = 2 * math.pi * .95; h = 1 / FPS / 8; s.M = []
        for k, M in enumerate(L):
            a = an(M); q2 = an(L[min(k + 1, len(L) - 1)])
            for i in range(8): g = a + (q2 - a) * i / 8; v += h * (w * w * (g - q) * [1, 1.6, 1] - 2 * .16 * w * v); q = q + v * h
            d = (q - a) * [1.9, 1.0, 0]; s.M.append(M @ move((-.17, 0, 2.93)) @ rot('x', d[0]) @ rot('y', d[1] + 1.5))
    def static(s): return [dict(name=n, F=F, mat=m, rest=V if not s.dressed else q.rest[i], col=c) for q in s.men + [s.mah] for i, (n, V, F, W, m, c) in enumerate(q.parts)] + s.T.static()
    def at(s, k):
        L, pl = s.pose(k); out = []
        for m, M in L: setattr(getattr(m, 'suit', m), 'k', k); out += m.mesh(M)
        return out + s.T.at(pl)
    def pose(s, k):
        """The three men and the place of everything they hold."""
        t = k / FPS; S = s.M[k]; P = lambda *v: put(S, V3(*v)); w = s.w; so = lambda f, i: math.sin(f * t + w[i]); a, b = s.men; tilt = lambda k_, i: math.degrees(math.asin(np.clip(s.M[max(min(k_, len(s.M) - 1), 0)][2, 1 if i == 0 else 0], -1, 1))) * (1 if i == 0 else -1); give = lambda k_, i: float(np.clip(-1.35 * tilt(k_ - 5, i), -6, 6));      # the men lean against the tilt of the seat, a moment late
        pl = {'seat': S}
        # the drummer kneels behind his drums; a stroke on every beat, the hands in turn, a light one in between
        z = a.size; ha = {}; beat = t / .5
        for sd in (1, -1):
            u = (beat - (0 if sd > 0 else 1)) % 2; up = .20 * math.sin(math.pi * min(u / 1.72, 1)) ** 1.5 if u < 1.72 else 0; up += .05 * math.sin(math.pi * u / 2) ** 2; ha[sd] = up
        A = S @ move((-.10 + .015 * so(3.1, 0), -.01, .16 - .58 * z)) @ about((0, 0, .95 * z), rot('z', 3 * so(.6, 1)), rot('x', -3 * so(3.14, 0))); C = s.drum; hd = {sd: P(C[0 if sd > 0 else 1][0] - .20, C[0 if sd > 0 else 1][1] + .03 * sd, C[0][2] + .15 + ha[sd]) for sd in (1, -1)}; Ma = a.sit(A, 58, 118, 9 + 3 * math.sin(math.pi * beat) + 2.5 * give(k, 1), 7 * math.sin(math.pi * beat), 10 + 6 * math.sin(math.pi * beat) ** 2, 26 + 9 * so(.7, 3), hd, side=1.5 * give(k, 0))
        for sd in (1, -1): pl['st%d' % sd] = a.grip(Ma, sd, S[:3, :3] @ V3(1, 0, .55 + 3.2 * ha[sd] - .75))
        z = b.size; G = S @ move((-.55 + .012 * so(3.1, 4), -.20, .13 - .36 * z)) @ about((0, 0, .95 * z), rot('z', -30 + 4 * so(.5, 2)), rot('x', -4 * so(3.14, 5))); Mb = b.sit(G, 24, 66, 5 + 2 * so(1.6, 1) + 2.5 * give(k - 3, 1), 6 * so(.9, 0), 4 + 3 * so(1.3, 2), 58 + 16 * so(.55, 4), {-1: put(G, V3(.34, -.30, 1.02) * z), 1: put(G, V3(.33, -.26, 1.27) * z)}, side=1.8 * give(k - 3, 0)); pl['spear'] = b.grip(Mb, 1, np.array(b.grip(Mb, 1)[:3, 3] - b.grip(Mb, -1)[:3, 3]))
        nk = s.rec[k][s.k.index('neck')]; h = s.rec[k][s.k.index('head')]; z = s.mah.size; N = nk @ move((1.10, 0, 2.69 - .905 * z)) @ about((0, 0, .95 * z), rot('y', 4)); Mm = s.mah.sit(N, 46, 66, 10 + 3 * math.sin(2 * math.pi * t + .6), 3 * so(3.14, 0), 6 + 2.5 * math.sin(2 * math.pi * t + 1.4), 12 + 9 * so(.7, 2), {1: put(N, V3(.34, .16, .98) * z), -1: put(N, (V3(.36, -.17, 1.00) if not s.dressed else V3(.31, -.215, 1.285)) * z)}); pl['ankus'] = s.mah.grip(Mm, -1, V3(-.22, -.30, 1) if not s.dressed else V3(.34, -.72, 1))      # the hook rests in his lap; seen near he holds it before his chest, so that arm and fist show above the ear
        pl.update({n: S @ M @ rot('x', 2.5 * so(3.14, 1)) for n, M in s.shp.items()})
        if s.dressed:
            Ma['horse'] = Mb['horse'] = S; Mm['horse'] = nk @ move((1.10, 0, 2.69)); fists(a, Ma, {sd: pl['st%d' % sd][:3, 2] for sd in (1, -1)}); fists(b, Mb, {sd: pl['spear'][:3, 2] for sd in (1, -1)}); fists(s.mah, Mm, {-1: pl['ankus'][:3, 2]}); s.lay = on_thigh(s.mah, Mm, 1, nk[:3, :3])
        return [(a, Ma), (b, Mb), (s.mah, Mm)], pl


# ------------------------------------------------------------------ riders
def m_z(s): return s.man.size
class Rider:
    """Horse and man at a canter; mane, forelock, tail and rein fly by themselves. The seat gives with the horse, the head stays calm."""
    COATS = [('#5a3018', '#1a100b'), ('#3a2113', '#120c09'), ('#7a4a26', '#2a170c'), ('#8d8478', '#4a4640'), ('#241812', '#0e0a08'), ('#6b4428', '#c9b89a')]
    def __init__(s, seed, x=0., y=0., period=.5, stride=2.30, t0=0., cache=None, lance=True, n=100, wind=None, flag=None, cell=.016, kept=None, ground=None, lead=None, horse={}, man={}, dress=None):      # dress: which clothes of opening_dress.py he wears (number, fineness); horse: see Canter; man: lean, twist (degrees), rise (share), late (part of a stride), fore, side (where the lance points)
        import opening_horse as HO, opening_cloth as OC
        from scipy.spatial import cKDTree
        s.HO = HO; g = np.random.RandomState(900 + seed); s.S = HO.shape(.010, cache); s.dressed = False; s.held = bool(flag or lance); k_ = g.choice(['L', 'R']); s.gait = HO.Canter(period, stride, t0, x, y, lead or k_, ground or (lambda x, y: 0.), seed=seed, own=horse); s.own = {**dict(lean=0., twist=0., rise=1., late=0., fore=0., side=0.), **man}; V, N, W = s.S['V'], s.S['N'], s.S['W']; s.skin = HO.Body(s.S); coat, dark = s.COATS[seed % len(s.COATS)]; X, Y, Z = V.T
        m = np.clip((.62 - Z) / .30, 0, 1) * (.6 + .6 * speck(V, 5)); m = np.clip(np.maximum(m, np.clip((X - 1.23) / .10, 0, 1) * .8), 0, 1)[:, None]; c = paint(V, coat, seed, .10, .04) * (1 - m) + lin3(dark) * m
        if g.rand() < .5: q = (np.exp(-(Y / .020) ** 2) * (X > 1.10) * (Z < 1.83) * (N[:, 0] > .2))[:, None]; c = c * (1 - q) + lin3('#cfc4b2') * q
        for k, sd in enumerate((1, -1, 1, -1)):
            if g.rand() < .35: q = (np.clip((.25 + .1 * g.rand() - Z) / .04, 0, 1) * ((Y > 0) == (sd > 0)) * ((X > 0) == (k < 2)))[:, None]; c = c * (1 - q) + lin3('#c9bda9') * q
        d = np.clip((.5 - Z) / .5, 0, 1)[:, None] * .45; c = c * (1 - d) + lin3('#97795a') * d; c = np.where((Z < .075)[:, None], lin3('#3a3028'), c); s.p = [dict(name='horse', F=s.S['faces'], mat='coat', rest=V, col=c)]; s.sk = [s.skin]; s.ix = []; tree = cKDTree(V)
        def worn(name, V_, F, mat, col, d=.10): i = tree.query(V_)[1]; s.p.append(dict(name=name, F=F, mat=mat, rest=V_.astype(np.float32), col=paint(V_, col, seed, dust=d))); s.sk.append(Skin(V_, W[i])); s.ix.append(i)
        # saddle cloth cut from the horse's own shape, saddle, straps
        ax, P = grid((-.44, .002, .92), (.40, .40, 1.62), .013); D = HO.fields(P, [a for a in ax]); b = smin(D['ribs'], D['arm'], .045); hem = 1.02 + .035 * np.sin(P[0] * 9); f = np.maximum(np.maximum(b - .020, -(b - .001)), np.maximum(np.maximum(-.28 - P[0], P[0] - .30), hem - P[2])); f = np.broadcast_to(f, [len(a) for a in ax]); f = np.concatenate([f[:, ::-1], f], 1); V_, F = nets(closed(f), np.array([ax[0][0], -ax[1][-1], ax[2][0]]), .013); worn('saddlecloth', V_, F, 'housing', '#808080'); x_, z_ = V_[:, 0], V_[:, 2]; e = np.clip((.055 - np.minimum(np.minimum(x_ + .28, .30 - x_), z_ - 1.02 - .035 * np.sin(x_ * 9))) / .012, 0, 1)[:, None]; s.p[-1]['col'] = s.p[-1]['col'] * (lin3(g.choice(['#7a1f18', '#2a3a5a', '#8a5a1e', '#4d2a18', '#5e6a4a'])) * (1 - e) + lin3(g.choice(['#b98a3a', '#c9b382'])) * e) / lin3('#808080')
        sd_ = lambda P: smin(smin(egg(P, (.02, 0, 1.475), (.24, .15, .050)), cone([P[0], abs(P[1]), P[2]], (.20, .0, 1.565), (.17, .085, 1.49), .030, .028), .04), cone([P[0], abs(P[1]), P[2]], (-.20, .0, 1.560), (-.18, .115, 1.49), .030, .030), .04); worn('saddle', *solid(sd_, (-.30, -.22, 1.38), (.30, .22, 1.66), .013), 'leather', '#4a2817')
        def girth(x0, a0, a1, off=.012):
            P = []; o = V3(x0, 0, 1.13); h = V[(np.abs(X - x0) < .05) & (Z > .75)] - o
            for q in np.linspace(R(a0), R(a1), 12): d = V3(0, math.cos(q), math.sin(q)); t = h @ d; w = np.linalg.norm(h - t[:, None] * d, axis=1); k = np.argmin(w - .02 * t); P.append(o + d * (t[k] + off))
            return spline(np.array(P), 4)
        for x0 in (.16, .10): worn('girth', *tube(girth(x0, 0, -180), .010, 6), 'leather', '#3a2014')
        c_ = np.array([(.10, .272, 1.16), (.36, .245, 1.13), (.58, .215, 1.10), (.735, .10, 1.055), (.765, 0, 1.045)]); c_ = np.r_[c_, c_[-2::-1] * [1, -1, 1]]; i = tree.query(c_)[1]; P = spline(V[i] + N[i] * .012, 8); worn('collar', *tube(P, .013, 7), 'leather', '#5a2016'); tc = g.choice(['#a5752a', '#7a1f18'])
        for k in range(6, len(P) - 6, 4): V_, F = tube(P[k] + np.array([(0, 0, -.01), (0, 0, -.03), (0, 0, -.045), (0, 0, -.10)]) + N[tree.query(P[k])[1]] * .012, [.004, .012, .007, .013], 7); worn('tassel', V_, F, 'hair', tc)
        for a, b, r1, r2 in (((1.225, 0, 1.585), (.80, 0, -.60), .070, .058), ((1.075, 0, 1.815), (.35, 0, -.93), .098, .095)): u = np.array(b, float); u /= np.linalg.norm(u); w = np.cross(u, (0, 1, 0)); q = np.linspace(0, 2 * math.pi, 25); c_ = np.array(a) + np.outer(np.cos(q), w) * r1 * 1.14 + np.outer(np.sin(q), (0, 1, 0)) * r2; j_ = tree.query(c_)[1]; c_ = V[j_] + N[j_] * .005; c_[1:-1] = (c_[:-2] + 2 * c_[1:-1] + c_[2:]) / 4; worn('strap', *tube(c_, .006, 6), 'leather', '#3a1f14')
        # the eye: dark and wide, set into darker lids, looking a little out of its socket
        for sd in (1, -1):
            j = np.flatnonzero((np.abs(X - 1.117) < .012) & (np.abs(Z - 1.803) < .012) & (Y * sd > .03)); y0 = np.median(Y[j] * sd); E = V3(1.117, y0 - .0095, 1.803); worn('eye', *solid(lambda P: egg([P[0] + .25 * (P[2] - E[2]), P[1] * sd, P[2]], E, (.0235, .0165, .0180)), (E[0] - .032, min(sd * (y0 - .032), sd * (y0 + .014)), E[2] - .026), (E[0] + .032, max(sd * (y0 - .032), sd * (y0 + .014)), E[2] + .026), .0035), 'eye', '#120804', 0.)
            r = np.hypot((X - E[0] + .25 * (Z - E[2])) / 1.35, Z - E[2]); q = (np.exp(-(r / .030) ** 4) * (Y * sd > .02))[:, None] * .85; c *= 1 - q; c += lin3('#1c0f08') * q
            q = np.linspace(R(20), R(168), 11); lid = np.stack([E[0] + .0262 * np.cos(q) - .25 * .019 * np.sin(q), 0 * q + sd * (y0 + .0035), E[2] + .0190 * np.sin(q)], 1); worn('lid', *tube(lid, .0040 * np.sin(np.linspace(.35, 2.8, 11)) ** .5, 6), 'skin', '#2a170c', .04)
        # bridle: cheek straps, brow band and throat strap laid on the skin, brass where they meet, a tassel under each ear
        def laid(P, r, off, col='#3a1f14', mat='leather', name='strap'): P = spline(np.array(P, float), 6); i = tree.query(P)[1]; P = V[i] + N[i] * off; P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; worn(name, *tube(P, r, 6), mat, col); return P
        for sd in (1, -1):
            laid([(1.045, .085 * sd, 1.875), (1.075, .10 * sd, 1.80), (1.125, .09 * sd, 1.71), (1.195, .07 * sd, 1.60)], .0068, .004); laid([(1.02, .08 * sd, 1.86), (1.00, .08 * sd, 1.76), (1.02, .05 * sd, 1.67), (1.04, 0, 1.64)], .0048, .004)
            for at, rr in (((1.205, .07 * sd, 1.585), .015), ((1.050, .09 * sd, 1.862), .014)): i = tree.query(at)[1]; worn('boss', *solid(lambda P: egg(P, V[i] + N[i] * .004, (rr, .010, rr)), V[i] - .026, V[i] + .030, .004), 'brass', '#b98a3a', .04)
            i = tree.query((1.055, .09 * sd, 1.852))[1]; b_ = V[i] + N[i] * .012; V_, F = tube(b_ + np.array([(0, 0, 0), (0, .002 * sd, -.014), (0, .003 * sd, -.024), (0, .004 * sd, -.062)]), [.004, .010, .0065, .011], 8); worn('tassel', V_, F, 'hair', tc)
        laid([(1.050, .09, 1.868), (1.095, .055, 1.885), (1.115, 0, 1.892), (1.095, -.055, 1.885), (1.050, -.09, 1.868)], .0085, .005, tc, 'cloth', 'brow')
        # hair: threads that swing, each the heart of a lock
        s.locks = []; hair = lin3(dark)
        for k in range(16): a = g.uniform(-.8, .8); s.locks.append((V3(-.752, .030 * a, 1.345 - .02 * abs(a)), V3(-.55, .22 * a, .20), g.uniform(.72, .95), 'pelvis', 15, 46, .030))
        for k in range(64): t = k / 63; q = V3(.42, 0, 1.52) * (1 - t) ** 2 + 2 * V3(.70, 0, 1.755) * t * (1 - t) + V3(.985, 0, 1.945) * t * t; s.locks.append((q, V3(-.45, .85 * (-1 if g.rand() < .72 else 1), .35), g.uniform(.24, .37), 'neck1' if t < .5 else 'neck2', 8, 42, .021))
        for k in range(5): s.locks.append((V3(1.03, .008 * (k - 2), 1.94), V3(.8, .15 * (k - 2), .1), .20, 'head', 7, 30, .012))
        s.cl, s.wisp, FF, CC, off = [], [], [], [], 0
        for r, d, l, b, m_, hs, w in s.locks:
            P = r + d / np.linalg.norm(d) * l * np.linspace(0, 1, m_)[:, None]; c1 = OC.Cloth(P, .004); c1.cord(range(m_), .6); c1.pin([0]); c1.drag = 1.; s.cl.append(c1); s.wisp.append((g.uniform(0, 6.28, hs), w * g.uniform(.1, 1, hs) ** .6, g.uniform(.72, 1.05, hs), g.uniform(-.4, .4, hs)))
            for h in range(hs): FF += [(off + 2 * j, off + 2 * j + 1, off + 2 * j + 3, off + 2 * j + 2) for j in range(m_ - 1)]; off += 2 * m_; CC += [hair * g.uniform(.7, 1.5)] * (2 * m_)
        s.p.append(dict(name='mane', F=np.array(FF), mat='hair', rest=np.zeros((off, 3), np.float32), col=np.array(CC))); s.wind = wind; s.man = Man('rider', 40 + seed, cell, warm=True, coat=('#b9ab8e', '#8f5a2a', '#8a2f20', '#a39a86', '#54603f', '#b0894a', '#6d2a20', '#c2b698')[(seed * 5) % 8])
        tc_ = ('#b5651d', '#8a2319', '#cbb88f', '#9a3a22', '#c79a4a')[seed % 5 if seed != 2 else 0]; s.man.parts = [(n_, V_, F_, W_, q_, col_ * lin3(tc_) / col_.mean(0) if n_ in ('turban', 'tail') else col_) for n_, V_, F_, W_, q_, col_ in s.man.parts]; s.th = Things(); s.pole = flag
        if flag: z = np.linspace(-.9, flag, 24); s.th.add('pole', *tube(np.stack([0 * z, 0 * z, z], 1), np.linspace(.020, .014, 24), 8), 'wood', '#5a2a1c', 'spear')
        elif lance: spear(s.th, 'spear', g.uniform(2.7, 3.2), g, .92)      # held outside the leg, the butt beside the flank
        shield(s.th, 'shield', .25, g.choice(['#2a1a12', '#3a1813', '#1f1a18'])); sword(s.th, 'sword'); f0 = tube(np.arange(14)[:, None] * [.01, 0, 0], .006, 6)[1]; s.rein = [dict(name='rein', F=f0, mat='leather', rest=np.zeros((84, 3), np.float32), col=np.repeat(lin3('#2e1a10')[None], 84, 0)) for _ in (0, 1)]; s.w = g.uniform(0, 6.28, 4)
        a = np.linspace(0, math.pi, 13); arch = np.stack([0 * a, .062 * np.cos(a), .035 + .085 * np.sin(a)], 1); s.iron = [(tube(np.r_[[(0, .062, -.004)], arch, [(0, -.062, -.004)]], .0055, 7), 'iron'), (solid(lambda P: ((abs(P[0]) / .030) ** 4 + (abs(P[1]) / .066) ** 4 + (abs(P[2] + .006) / .007) ** 4) ** .25 * .007 - .007, (-.045, -.08, -.02), (.045, .08, .012), .004), 'iron')]; s.stir = [dict(name='stirrup', F=q[1], mat=m_, rest=np.asarray(q[0], np.float32), col=np.repeat(lin3('#5a5148')[None], len(q[0]), 0)) for _ in (0, 1) for q, m_ in s.iron]; f1 = tube(np.arange(9)[:, None] * [.01, 0, 0], .008, 6)[1]; s.stir += [dict(name='leather', F=f1, mat='leather', rest=np.zeros((54, 3), np.float32), col=np.repeat(lin3('#3a2014')[None], 54, 0)) for _ in (0, 1)]
        if kept is None: s.run(n)
        else: s.hair = [np.split(h, np.cumsum([l[4] for l in s.locks])[:-1]) for h in kept]
        s.dressed = dress is not None
        if s.dressed:
            import opening_dress; opening_dress.clothe(s, *dress); f0 = tube(np.arange(s.REIN)[:, None] * [.01, 0, 0], .0085, 6)[1]; s.rein = [dict(name='rein', F=f0, mat='leather', rest=np.zeros((s.REIN * 6, 3), np.float32), col=np.repeat(lin3('#3a2012')[None], s.REIN * 6, 0)) for _ in (0, 1)]
            s.long = max(np.linalg.norm(q[3](sd) - q[2]['rein'][:3, 3]) for q in map(s.places, range(0, 26, 2)) for sd in (1, -1)) + .012      # as long as the longest reach: never tight, never pulled out of the hand

    def run(s, n):
        s.hair = []
        for k in range(-36, n + 2):
            B = s.gait.pose(k / FPS); out = []
            for (r, d, l, b, m_, _, _), c in zip(s.locks, s.cl):
                p = (B[b] @ np.append(r, 1))[:3]; dr = B[b][:3, :3] @ (d / np.linalg.norm(d))
                if k == -36: c.P = p + dr * l * np.linspace(0, 1, m_)[:, None]; c.goal = c.P.copy(); c.V[:] = [s.gait.v, 0, 0]
                w = (s.wind(c.P, k / FPS) if s.wind else 0) - c.V; c.V += (.17 if b == 'pelvis' else .155) * w * np.linspace(.5, 1, m_)[:, None] * (.8 + .35 * math.sin(9 * k / FPS + r[0] * 20)); G = c.goal.copy(); G[0] = p; c.step(1 / FPS, 10, None, G, 2)
                if b != 'pelvis': q = c.P - (B[b] @ np.append((r[0], 0, r[2]), 1))[:3]; side = B[b][:3, 1]; sg = 1 if d[1] > 0 else -1; low = np.maximum(0, .070 * np.clip(np.linspace(0, 1, m_) * 2.2, 0, 1) - q @ side * sg); c.P = c.P + low[:, None] * side * sg      # the hair lies on the neck, not in it
                out.append(c.P.copy())
            if k >= 0: s.hair.append(out)

    def static(s): w = getattr(s.man, 'rest', None); return s.p + [dict(name=n, F=F, mat=m, rest=V if w is None else w[i], col=c) for i, (n, V, F, W, m, c) in enumerate(s.man.parts)] + s.th.static() + s.rein + s.stir
    def places(s, k):
        t = k / FPS; B = s.gait.pose(t); m = s.man; z = m.size; o = s.own; p = lambda f, n=1: math.cos(2 * math.pi * n * ((t - s.gait.t0) / s.gait.T - f - o['late'])); rb = B['loin']; X = s.gait.x0 + s.gait.v * (t - s.gait.t0); calm = move((X, s.gait.y0, sum(s.gait.ground(X + e, s.gait.y0) for e in (-.9, -.45, 0, .45, .9)) / 5)); A = rb * .55 + calm * .45; u, _, v = np.linalg.svd(A[:3, :3]); A[:3, :3] = u @ v; seat = A @ move((0, 0, 1.535 - .905 * z + .012 * o['rise'] * p(.35))) @ about((0, 0, .95 * z), rot('y', 6 - 3 * p(.15))); C = lambda v_: put(seat, V3(*v_) * z); bit = lambda sd: put(B['head'], V3(1.285, .045 * sd, 1.475)); lh = put(rb, V3(.42, .06, 1.63) if not s.dressed else V3(.455, .012, 1.725)); lh = lh + .03 * (bit(1) - lh); w = s.w; rh = C((.40 + .03 * p(.3), -.30, 1.16 + .02 * p(.1)))
        # bent forward from the hip, leg back, heel down; lance outside the right leg, sword at the left hip, clear of leg and flank
        M = m.sit(seat @ about((0, 0, .95 * z), rot('y', 9 + 2 * p(.45))), 58, 66, 25 + o['lean'] + 4 * o['rise'] * p(.45), -4 + o['twist'], -7 + 3 * p(.55), 8 * math.sin(.9 * t + w[0]), {1: lh, -1: rh}, feet=-34, back=14); s.ride(M, rb); up = V3(.60 + o['fore'] + .035 * p(.25) + .03 * math.sin(1.3 * t + w[1]), .24 + o['side'], 1) if not s.pole else V3(-.05 + .4 * o['fore'] + .025 * p(.25), .12 + .4 * o['side'], 1); pl = {'spear': m.grip(M, -1, up), 'shield': M['chest'] @ move(V3(-.165, .03, 1.27) * z) @ rot('y', -86) @ rot('z', 20), 'sword': M['pelvis'] @ move(V3(.02, .31, 1.00) * z) @ rot('y', -52 + 6 * p(.2)) @ rot('x', 16)}; M['horse'] = rb
        if s.dressed: s.close(M, pl)
        return B, M, pl, bit, lh
    REIN = 44
    def close(s, M, pl):
        """What the hands do: the left fist stands upright over the mane, thumb on top, and the reins run through it; the right one holds the shaft, or lies open on the thigh."""
        m = s.man; pl['fist'] = {1: V3(.35, 0, 1)}; pl['lay'] = {}
        if s.held: pl['fist'][-1] = pl['spear'][:3, 2]
        else: pl['lay'][-1] = on_thigh(m, M, -1, M['horse'][:3, :3])
        fists(m, M, pl['fist']); G = m.grip(M, 1); q = getattr(m, 'suit', None)
        if q is not None: G[:3, 2] = M['handL'][:3, :3] @ q.hold[1]
        pl['rein'] = G
    def reins(s, k, B, M, pl, bit, Ms):
        """From the bit along the neck, a little slack, up over the mane into the left fist, through it, and the joined ends hang down before it."""
        rb = B['loin'][:3, :3]; out = []; z = s.man.size; ph = 2 * math.pi * ((k / FPS - s.gait.t0) / s.gait.T); n1 = 27; a = np.linspace(0, 1, n1); h = 4 * a * (1 - a); off = .016 + .056 * np.clip((a - .40) / .4, 0, 1)
        def way(B, pl, bit, sd): G, ax = pl['rein'][:3, 3], pl['rein'][:3, 2]; R = B['loin'][:3, :3]; b = bit(sd); e = G - ax * .058 * z + R @ V3(.012 + .004 * sd, 0, 0); c = np.outer(1 - a, b) + np.outer(a, e); c[:, 2] -= (.045 + .5 * (s.long - np.linalg.norm(G - b))) * h; return c + np.outer(sd * .10 * h, R[:, 1])
        # how far the neck pushes the rein aside, in the measure of the horse; the mean over five pictures, so that it glides and never jumps from one place of the skin to the next
        near = [(w, (B, pl, bit, Ms) if d == 0 else (lambda q: (q[0], q[2], q[3], [q[0][j] for j in s.HO.J]))(s.places(k + d))) for d, w in ((-2, .10), (-1, .23), (0, .34), (1, .23), (2, .10))]; G, ax = pl['rein'][:3, 3], pl['rein'][:3, 2]
        for sd in (1, -1):
            o = rb @ V3(.004 * sd, 0, 0); c = way(B, pl, bit, sd); push = 0
            for w, (B_, pl_, bit_, Ms_) in near: q = way(B_, pl_, bit_, sd); push = push + w * (s.clear(q, Ms_, off) - q) @ B_['loin'][:3, :3]
            push[0] = push[-1] = 0; c = c + push @ rb.T
            t = G + ax * .050 * z + o; w = np.linspace(0, 1, s.REIN - n1 - 2)[1:, None]; dn = .270 + .012 * sd; q = t + ax * .016 * np.sin(np.minimum(w * 9, math.pi)) + np.outer(-(.040 + .007 * sd) * np.sin(np.minimum(w[:, 0] * 5, math.pi / 2)) - .085 * w[:, 0], rb[:, 1]) + np.outer(.022 * np.sin(np.minimum(w[:, 0] * 7, math.pi / 2)) + .008 * sd * np.sin(math.pi * w[:, 0]) - (.075 + .030 * math.cos(ph - 1.)) * w[:, 0] ** 2, rb[:, 0]); q[:, 2] -= dn * w[:, 0] ** 1.5
            out.append(tube(np.r_[c, [G - ax * .02 * z + o, G + ax * .02 * z + o, t], [*map(np.asarray, q)]][:s.REIN], .0085, 6)[0])
        return out
    def ride(s, M, rb):
        """The legs hang from the seat to the stirrups, and the stirrups belong to the horse: knee and calf lie on its side, the knee takes up what the seat gives."""
        from opening_people import H0, K0, A0
        z = s.man.size; rm = rb[:3, :3].T; l1, l2 = np.linalg.norm(K0 - H0) * z, np.linalg.norm(A0 - K0) * z
        for k, sd in (('L', 1), ('R', -1)):
            m = lambda v: V3(v[0], v[1] * sd, v[2]) * z; h = put(M['pelvis'], m(H0)); a = put(rb, V3(.015, .292 * sd, .905)); d = a - h; D = np.linalg.norm(d); mx = .985 * (l1 + l2)
            if D > mx: a = h + d / D * mx; d = a - h; D = mx
            u = d / D; q = (l1 * l1 - l2 * l2 + D * D) / (2 * D); b = math.sqrt(max(l1 * l1 - q * q, 0)); e1 = rb[:3, 0] - u * (rb[:3, 0] @ u); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1); e2 = e2 if (rm @ e2)[1] * sd > 0 else -e2
            w = min(np.radians(np.arange(-20, 71, 3)), key=lambda w: abs((rm @ (h + u * q + b * (math.cos(w) * e1 + math.sin(w) * e2) - rb[:3, 3]))[1] * sd - .312)); kn = h + u * q + b * (math.cos(w) * e1 + math.sin(w) * e2); side = rb[:3, 1]
            M['thigh' + k] = frame(h, kn, side) @ np.linalg.inv(frame(m(H0), m(K0))); M['shin' + k] = frame(kn, a, side) @ np.linalg.inv(frame(m(K0), m(A0))); F = rb @ rot('z', 9 * sd) @ rot('y', -13); F[:3, 3] = 0; M['foot' + k] = move(a) @ F @ move(-m(A0))      # heel down, the toe a little out
    def clear(s, P, Ms, off):
        """A cord that touches the neck lies on it."""
        from scipy.spatial import cKDTree
        V = s.neck[0](Ms); N = (s.neck[1](Ms) - V) / .01; P = P.copy()
        T = cKDTree(V)
        for k in range(9):
            q, i = T.query(P); d = ((P - V[i]) * N[i]).sum(1); P += np.clip(off - d, 0, .2)[:, None] * N[i] * (q < .16)[:, None]
            if k < 8: P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        return P
    def on_neck(s, H, Ms):
        """No hair of the mane sinks into the neck: whatever is below the skin is laid upon it, in layers, so that the mane keeps its thickness."""
        from scipy.spatial import cKDTree
        if not hasattr(s, 'neck'):
            V, N, W = s.S['V'], s.S['N'], s.S['W']; i = np.flatnonzero((V[:, 0] > .25) & (V[:, 0] < 1.2) & (V[:, 2] > 1.0)); s.neck = Skin(V[i], W[i]), Skin(V[i] + .01 * N[i], W[i]); g = np.random.RandomState(77); L = [(2 * l[4], l[5], l[3] != 'pelvis') for l in s.locks]
            s.lay = np.concatenate([np.repeat(g.uniform(.003, .026, h), m) * np.tile(np.repeat(np.linspace(.15, 1, m // 2), 2), h) if up else np.full(h * m, -9.) for m, h, up in L]); s.up = np.flatnonzero(s.lay > -1)
        V = s.neck[0](Ms); N = (s.neck[1](Ms) - V) / .01; P = H[s.up]; q, i = cKDTree(V).query(P, k=4); w = 1 / (q + .004); w /= w.sum(1, keepdims=True); n = (N[i] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); d = ((P[:, None] - V[i]) * n[:, None]).sum(2); d = (d * w).sum(1); H = H.copy(); H[s.up] = P + np.clip(s.lay[s.up] - d, 0, .2)[:, None] * n * (q[:, 0] < .12)[:, None]; return H
    def tip(s, k): return put(s.places(k)[2]['spear'], V3(0, 0, s.pole))
    def at(s, k):
        B, M, pl, bit, lh = s.places(k); Ms = [B[j] for j in s.HO.J]; out = [s.skin(Ms)]; out += [q(Ms) + s.skin.d[i] for q, i in zip(s.sk[1:], s.ix)]; H = []
        for (a, rr, ln, tw), c, (r, d, l, b, m_, hs, w) in zip(s.wisp, s.hair[k], s.locks):
            T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; X = np.cross(T, (0, 1, .1)); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9; Y = np.cross(T, X); q = np.linspace(0, 1, m_)
            for h in range(hs): e = rr[h] * (.35 + 1.5 * np.sin(np.minimum(q * 2.0, 1.9)) * (1 + .5 * tw[h] * q)); c2 = np.stack([np.interp(q * ln[h], q, c[:, i]) for i in range(3)], 1) + (np.cos(a[h] + tw[h] * 3 * q) * e)[:, None] * X + (np.sin(a[h] + tw[h] * 3 * q) * e)[:, None] * Y; o = Y * (.0052 * (1 - .8 * q))[:, None]; H.append(np.stack([c2 - o, c2 + o], 1).reshape(-1, 3))
        out.append(s.on_neck(np.concatenate(H), Ms)); setattr(getattr(s.man, 'suit', s.man), 'k', k); out += s.man.mesh(M) + s.th.at(pl); a = np.linspace(0, 1, 14)[:, None]
        if s.dressed: out += s.reins(k, B, M, pl, bit, Ms)
        for sd in (1, -1) if not s.dressed else (): b = bit(sd); c = b * (1 - a) + (lh + [0, .012 * sd, 0]) * a; k_ = 4 * (a * (1 - a))[:, 0]; c[:, 2] -= .11 * k_; c[:, 1] += sd * .09 * k_ * (1 - a[:, 0]); out.append(tube(s.clear(c, Ms, .016), .006, 6)[0])
        tops = []
        for k_, sd in (('R', -1), ('L', 1)):
            Q = M['foot' + k_] @ move(V3(A0[0] + .085, A0[1] * sd, 0) * m_z(s)); [out.append(put(Q, q[0])) for q, _ in s.iron]; tops.append((sd, put(Q, V3(0, 0, .118))))
        for sd, e in tops: a = np.linspace(0, 1, 9)[:, None]; b = put(B['loin'], V3(.09, .205 * sd, 1.47)); out.append(tube(b * (1 - a) + e * a + [0, sd * .02, 0] * np.sin(math.pi * a), .008, 6)[0])
        return out
