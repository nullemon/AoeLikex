"""The people of the opening film at work: mahout, drummer and guard on the elephant, spearmen and flag bearers on foot. Every member gives
    .static()   [dict(name, F, mat, rest, col)]   parts that never change: faces, material, place at rest, colour per point
    .at(k)      [points of every part]            for the picture k (24 a second)
so that the same army can be shown as a quick grey sketch or rendered by opening_film.py.
"""
import math
import numpy as np
from opening_elephant import *
from opening_people import Man, lin3, closed, grid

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


class Howdah:
    """A small seat of wood, rope and cushions on the elephant's back: a drummer with two kettle drums, who beats the time of the march, and a guard with a spear; a mahout behind the ears. The seat comes late after every step of the animal and swings a little too far."""
    def __init__(s, rec, J_, seed=0):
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
        s.men = [Man('bearer', 211 + seed, .016), Man('archer', 207 + seed, .016)]; s.mah = Man('mahout', 262 + seed, .016); spear(T, 'spear', 2.5, g, 1.1)
        for n in ('st1', 'st-1'): T.add('stick', *tube([(0, 0, -.05), (0, 0, .10), (.012, 0, .20), (.035, 0, .25), (.055, 0, .25)], [.009, .008, .008, .011, .012], 7), 'wood', '#6b4b2c', n)
        T.add('ankus', *tube([(0, 0, -.16), (0, 0, .28), (0, 0, .33), (0, 0, .38)], [.012, .011, .013, .003], 8), 'iron', '#4d4842', 'ankus'); T.add('hook', *tube([(0, 0, .30), (.04, 0, .32), (.06, 0, .29), (.05, 0, .26)], [.008, .008, .006, .003], 7), 'iron', '#4d4842', 'ankus'); s.w = g.uniform(0, 6.28, 6); s.sway()

    def sway(s):
        L = [r[s.k.index('loin')] for r in s.rec]; an = lambda M: np.array((math.degrees(math.atan2(M[2, 1], M[2, 2])), math.degrees(-math.asin(M[2, 0])), 0.)); q = an(L[0]) * 1.; v = np.zeros(3); v[0] = (an(L[1])[0] - q[0]) * FPS; w = 2 * math.pi * .95; h = 1 / FPS / 8; s.M = []
        for k, M in enumerate(L):
            a = an(M); q2 = an(L[min(k + 1, len(L) - 1)])
            for i in range(8): g = a + (q2 - a) * i / 8; v += h * (w * w * (g - q) * [1, 1.6, 1] - 2 * .16 * w * v); q = q + v * h
            d = (q - a) * [1.9, 1.0, 0]; s.M.append(M @ move((-.17, 0, 2.965)) @ rot('x', d[0]) @ rot('y', d[1] + 1.5))
    def static(s): return [dict(name=n, F=F, mat=m, rest=V, col=c) for q in s.men + [s.mah] for n, V, F, W, m, c in q.parts] + s.T.static()
    def at(s, k):
        t = k / FPS; S = s.M[k]; P = lambda *v: put(S, V3(*v)); w = s.w; so = lambda f, i: math.sin(f * t + w[i]); a, b = s.men; out = []; pl = {'seat': S}
        # the drummer kneels behind his drums; a stroke on every beat, the hands in turn, a light one in between
        z = a.size; ha = {}; beat = t / .5
        for sd in (1, -1):
            u = (beat - (0 if sd > 0 else 1)) % 2; up = .20 * math.sin(math.pi * min(u / 1.72, 1)) ** 1.5 if u < 1.72 else 0; up += .05 * math.sin(math.pi * u / 2) ** 2; ha[sd] = up
        A = S @ move((-.10 + .015 * so(3.1, 0), -.01, .16 - .58 * z)) @ about((0, 0, .95 * z), rot('z', 3 * so(.6, 1)), rot('x', -3 * so(3.14, 0))); C = s.drum; hd = {sd: P(C[0 if sd > 0 else 1][0] - .20, C[0 if sd > 0 else 1][1] + .03 * sd, C[0][2] + .15 + ha[sd]) for sd in (1, -1)}; Ma = a.sit(A, 58, 118, 7 + 2.5 * math.sin(2 * math.pi * beat / 2), 4 * math.sin(math.pi * beat), 8 + 5 * math.sin(math.pi * beat) ** 2, 8 * so(.7, 3), hd); out += a.mesh(Ma)
        for sd in (1, -1): pl['st%d' % sd] = a.grip(Ma, sd, S[:3, :3] @ V3(1, 0, .55 + 3.2 * ha[sd] - .75))
        z = b.size; G = S @ move((-.55 + .012 * so(3.1, 4), .02, .13 - .36 * z)) @ about((0, 0, .95 * z), rot('z', -30 + 4 * so(.5, 2)), rot('x', -4 * so(3.14, 5))); Mb = b.sit(G, 24, 66, 3 + 2 * so(1.6, 1), 5, 2, -14 + 18 * so(.55, 4), {1: P(-.30, .48, .43), -1: put(G, V3(.22, -.34, 1.20) * z)}); out += b.mesh(Mb); pl['spear'] = b.grip(Mb, -1, V3(-.08 + .02 * so(3.1, 3), -.04, 1))
        nk = s.rec[k][s.k.index('neck')]; h = s.rec[k][s.k.index('head')]; z = s.mah.size; N = nk @ move((1.10, 0, 2.69 - .905 * z)) @ about((0, 0, .95 * z), rot('y', 4)); Mm = s.mah.sit(N, 46, 66, 9 + 2 * so(3.14, 1), 0, 6, 10 * so(.7, 2), {1: put(N, V3(.34, .16, .98) * z), -1: put(N, V3(.36, -.17, 1.00) * z)}); out += s.mah.mesh(Mm); pl['ankus'] = s.mah.grip(Mm, -1, V3(.42, .35, 1))      # the hook rests in his lap
        pl.update({n: S @ M @ rot('x', 2.5 * so(3.14, 1)) for n, M in s.shp.items()}); return out + s.T.at(pl)
