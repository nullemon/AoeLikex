"""A noble, true-looking head and upper body for the great still pictures: face, eyes, hair strand by strand, folded turban, jewels, coat, mail and breastplate.

    python3 tools/blender/portrait.py clay  <out.png> [who]        the bare form from several sides, grey, without Blender
    python3 tools/blender/portrait.py test  <out> <who> <light>    head and shoulders, 1000 x 1250; light: dawn, side, front   (W, SAMPLES)

Inside this file the head is measured in centimetres: x forward, y to its left, z up, the middle lies between the ears at the height of the eyes.
Nobody living and no painting is copied: every face is built from measures (width, bones, age) in PEOPLE."""
import math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
k_ = sys.argv; sys.argv = ['x', 'none', '.']
from opening_film import lin, Mat, flat_mesh, V3
from opening_people import nets
sys.argv = k_
R = math.radians


# ------------------------------------------------------------------ clay
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def side(p, sd): return np.asarray(p, float) * V3(1, sd, 1)
class Clay:
    """A block of space with the distance to the form in every cell; masses are put on, pressed in and cut away one after the other, each only where it is."""
    def __init__(s, lo, hi, cell): s.lo, s.cell = V3(*lo), cell; s.ax = [np.arange(a, b, cell, np.float32) for a, b in zip(lo, hi)]; s.F = np.full([len(a) for a in s.ax], 9., np.float32)
    def put(s, f, lo, hi, k=.5, how=1):
        i = tuple(slice(max(int((a - k - .2 - l) / s.cell), 0), max(int((b + k + .2 - l) / s.cell) + 2, 1)) for a, b, l in zip(lo, hi, s.lo))
        if 0 in s.F[i].shape: return
        P = np.meshgrid(*[a[q] for a, q in zip(s.ax, i)], indexing='ij', sparse=True); d = np.asarray(f(P), np.float32); s.F[i] = smin(s.F[i], d, k) if how > 0 else -smin(-s.F[i], d, k)
    def egg(s, c, r, k=.5, how=1, turn=None):
        """An egg; turn: 3x3 matrix whose columns are its own axes."""
        c, r = np.array(c, float), np.array(r, float); M = np.eye(3) if turn is None else turn; b = np.sqrt(((M * r) ** 2).sum(1))
        def f(P): q = [P[0] - c[0], P[1] - c[1], P[2] - c[2]]; u = q if turn is None else [q[0] * M[0, j] + q[1] * M[1, j] + q[2] * M[2, j] for j in range(3)]; a = np.sqrt(sum((x / l) ** 2 for x, l in zip(u, r))); g = np.sqrt(sum((x / l ** 2) ** 2 for x, l in zip(u, r))) + 1e-6; return a * (a - 1) / g
        s.put(f, c - b, c + b, k, how)
    def line(s, pts, r, k=.2, how=1, n=8):
        """A soft tube along points; r: one or several radii."""
        C = curve(pts, n); q = np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, np.size(r)), np.ravel(r)); lo, hi = C.min(0) - q.max(), C.max(0) + q.max()
        def f(P):
            D = None
            for a, b, ra, rb in zip(C, C[1:], q, q[1:]): ab = b - a; w = [P[j] - a[j] for j in range(3)]; t = np.clip((w[0] * ab[0] + w[1] * ab[1] + w[2] * ab[2]) / (ab @ ab + 1e-9), 0, 1); d = np.sqrt(sum((w[j] - t * ab[j]) ** 2 for j in range(3))) - (ra + (rb - ra) * t); D = d if D is None else np.minimum(D, d)
            return D
        s.put(f, lo, hi, k, how)
    def bone(s, a, b, ra, rb, k=.5, how=1): s.line([a, b], [ra, rb], k, how, 2)
    def soft(s, cm):
        """Skin and fat over the bones: everything so far grows softer."""
        from scipy.ndimage import gaussian_filter; s.F = gaussian_filter(np.clip(s.F, -2.5, 2.5), cm / s.cell, mode='nearest')
    def mesh(s):
        F = s.F.copy()
        for ax in range(3):
            for e in (0, -1): q = [slice(None)] * 3; q[ax] = e; F[tuple(q)] = np.maximum(F[tuple(q)], .05)
        V, F_ = nets(F, s.lo, s.cell); return np.asarray(V, float), np.asarray(F_)
def curve(p, n=12):
    """A smooth line through points (Catmull-Rom)."""
    p = np.array(p, float)
    if len(p) == 2: return p[0] + np.linspace(0, 1, n)[:, None] * (p[1] - p[0])
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; return np.vstack([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (-a + 3 * b - 3 * c + d) * t ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])] + [p[-1:]])
def tilt(z=0, y=0, x=0):
    """Turn about x, then y, then z, degrees."""
    a, b, c = R(z), R(y), R(x); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ np.array([[1, 0, 0], [0, math.cos(c), -math.sin(c)], [0, math.sin(c), math.cos(c)]])
def normals(V, F):
    k = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, -1]] - V[F[:, 1]]); n = np.zeros_like(V); [np.add.at(n, F[:, j], k) for j in range(F.shape[1])]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
def sketch(parts, az, el=0, size=560, wide=27., mid=(0, 0, -2.5), light=(50, 35)):
    """Grey picture without Blender: every face is strewn with points, the nearest wins. parts: (V, F, colour)."""
    a, e = R(az), R(el); d = V3(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); r = V3(-math.sin(a), math.cos(a), 0); u = np.cross(d, r); w = int(size * .8); D = np.full(size * w, -1e9); C = np.full((size * w, 3), .30); L = [(R(az + light[0]), R(light[1]), 1.0), (R(az - 70), R(10), .28)]
    for V, F, col in parts:
        N = normals(V, F); g = np.linspace(0, 1, max(2, int(np.ceil(np.percentile(np.linalg.norm(V[F[:, 0]] - V[F[:, 2]], axis=1), 90) / wide * size * 1.6)))); X, M = [], []
        for s in g:
            for t in g: q = lambda A: (A[F[:, 0]] * (1 - s) + A[F[:, 1]] * s) * (1 - t) + (A[F[:, -1]] * (1 - s) + A[F[:, 2]] * s) * t; X.append(q(V)); M.append(q(N))
        X, M = np.concatenate(X) - mid, np.concatenate(M); ix = np.round((X @ r) / wide * size + w / 2).astype(int); iy = np.round(size / 2 - (X @ u) / wide * size).astype(int); z = X @ d; ok = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < size); k = iy[ok] * w + ix[ok]; z = z[ok]; M = M[ok]; o = np.argsort(z, kind='stable'); k, z, M = k[o], z[o], M[o]; new = z > D[k]; k, z, M = k[new], z[new], M[new]; D[k] = z; M = M / (np.linalg.norm(M, axis=1, keepdims=True) + 1e-9); sh = .10 + .12 * M[:, 2:3] * .5
        for la, le, p in L: l = V3(math.cos(la) * math.cos(le), math.sin(la) * math.cos(le), math.sin(le)); sh = sh + p * np.clip(M @ l, 0, 1)[:, None] * .85; h = l + d; h /= np.linalg.norm(h); sh = sh + p * .12 * np.clip(M @ h, 0, 1)[:, None] ** 24
        C[k] = sh * col
    return (np.clip(C, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(size, w, 3)


# ------------------------------------------------------------------ people: measures, no likenesses
BASE = dict(age=36, wide=1., jaw=1., chin=1., cheek=1., brow=1., nose=1., hook=.35, nosew=1., lip=1., woman=0., lean=.4)
PEOPLE = dict(pratap=dict(BASE, age=38, wide=.97, jaw=.95, chin=1.08, cheek=1.0, brow=1.25, nose=1.0, hook=.55, lean=.8, nosew=.96, lip=.9, full=0., strap=True, hat='helm', over='coat', red='#d2561b')); PEOPLE['pratap_b'] = dict(PEOPLE['pratap'], wide=.94, jaw=.9, hook=.75, lean=1.1, nosew=.90, brow=1.35); PEOPLE['pratap_c'] = dict(PEOPLE['pratap'], age=44, wide=1.0, jaw=1.04, hook=.4, lean=.55, brow=1.2)
EYE = V3(6.95, 3.18, 0.); BALL = 1.20
def lid_line(y):
    """Edge of the upper and the lower lid at y (from the inner corner -1.5 to the outer +1.5, seen from the eye's middle)."""
    u = np.clip(y / 1.5, -1, 1); e = 1 - np.abs(u) ** 2.2; return .35 * e * (1 - .15 * u) + .10 * u, -.46 * e * (1 + .10 * u) + .10 * u
def head(p, cell=.11, neck=True):
    """The head as clay: skull, planes, muscles, then the fine things."""
    c = Clay((-11.5, -9.6, -19. if neck else -13.), (13.2, 9.6, 12.2), cell); w = p['wide']; old = float(np.clip((p['age'] - 25) / 45, 0, 1)); lean = p['lean']; f = p['woman']; n, h, W = p['nose'], p['hook'], p['nosew']; l = p['lip']; b = p['brow'] * (1 - .6 * f); q = p['cheek']; tip = 10.50 + 2.4 * (n - 1)
    # skull, middle of the face, upper jaw, chin
    c.egg((-1.6, 0, 3.0), (9.3, 7.35 * w, 8.5), 1.); c.egg((2.6, 0, 3.4), (6.5, 6.25 * w, 6.6), 1.5); c.egg((-1.5, 0, -1.5), (6.8, 6.2 * w, 6.), 1.5); c.egg((2.9, 0, -3.2), (5.3, 5.2 * w, 5.6), 1.5); c.egg((5.2, 0, -5.9), (3.95, 3.3 * w, 3.1), 1.3); c.egg((6.9, 0, -9.7), (1.95, 1.9, 1.45), 1.3); c.egg((3.4, 0, -8.5), (4.4, 3.7, 2.0), 1.6); c.egg((7.55, 0, 1.7), (1.1, 1.5, 1.1), 1.2)
    for sd in (1, -1):
        S = lambda *v: side(v, sd); T = lambda z=0, y=0, x=0: tilt(z * sd, y, x * sd)
        # jaw, chewing muscle, chin, brow, temple, cheekbone, hollow below it
        c.bone(S(.1, 4.95 * w, -5.0), S(1.1, 4.25 * w * p['jaw'], -7.7), 1.3, 1.15, 1.8); c.bone(S(1.1, 4.25 * w * p['jaw'], -7.7), S(6.6, 1.35, -10.0), 1.15, 1.25, 2.0); c.egg(S(1.5, 4.75 * w, -4.8), (2.5, 1.05, 3.2), 1.6); c.egg(S(7.55, .65, -9.9 - .15 * p['chin']), (.95, .95, .95 * p['chin']), .7)
        c.line([S(8.25, .7, 1.05), S(8.50, 2.2, 1.22), S(7.95, 4.0, 1.12), S(6.2, 5.4, .3)], [.52 * b, .66 * b, .58 * b, .38], 1.2); c.egg(S(4.2, 8.0 * w, 2.7), (2.6, 1.0, 2.3), 1.4, -1); c.egg(S(5.35, 5.0 * w, -2.35), (1.5 * q, 1.15 * q, .8), 1.8, turn=T(-42, 0, 14)); c.egg(S(1.8, 3.6 * w, -3.4), (4.6, 2.75, 4.6), 1.6); c.bone(S(4.6, 5.35 * w, -2.35), S(.4, 6.15 * w, -1.6), .75 * q, .7, 2.2)
        if lean > .3: c.egg(S(5.4, 6.0 * w, -5.9), (2.3, .75 + .5 * lean, 1.9), 2.4, -1, turn=T(-24)); c.egg(S(4.6, 3.0, -4.2), (2.5, 1.7, 2.6), 1.8)
    c.line([(7.6, 0, .9), (8.0, 0, -1.2), (8.6, 0, -3.4)], [.60, .72, 1.02 * W], .9); c.line([(8.1, 0, .6), (9.1, 0, -.9), (9.9, 0, -2.2), (10.2, 0, -3.5)], [.35, .42, .55 * W, .62 * W], .7); c.soft(.40)
    for sd in (1, -1):
        S = lambda *v: side(v, sd); T = lambda z=0, y=0, x=0: tilt(z * sd, y, x * sd)
        # socket, lids over the ball, fold above the lid
        c.egg(S(8.95, 3.15, -.12), (1.75, 1.85, 1.22), .9, -1); c.egg(S(8.6, 1.55, -.15), (.9, .62, .9), .7, -1); c.egg(side(EYE, sd) + V3(.02, 0, 0), (BALL + .20,) * 3, .42); c.line([S(7.9, 1.9, .60), S(8.25, 3.0, .92), S(7.8, 4.4, .62), S(6.9, 5.1, -.05)], [.18, .26, .32, .22], .7)
    # nose
    c.line([(8.35, 0, 1.0), (8.85, 0, .1), (9.75 + .35 * h, 0, -1.15), (10.45 + .35 * h, 0, -2.3), (tip + .1, 0, -3.45)], [.46, .36, .36 * W, .40 * W, .46 * W], .5); c.egg((tip + .05, 0, -3.72 - .3 * h), (.78, .62 * W, .60), .5)
    for sd in (1, -1): S = lambda *v: side(v, sd); T = lambda z=0, y=0, x=0: tilt(z * sd, y, x * sd); c.egg(S(tip - .1, .30 * W, -3.80 - .3 * h), (.60, .42, .50), .35); c.line([S(8.55, .62, -.3), S(9.1, .78 * W, -1.8), S(9.45, 1.02 * W, -3.4)], [.34, .42, .42], .75); c.egg(S(9.35, 1.38 * W, -4.0), (.98, .44, .62), .42, turn=T(14, -14))
    c.line([(tip - .2, 0, -4.15 - .3 * h), (9.5, 0, -4.62), (8.95, 0, -4.95)], [.32, .27, .28], .32)
    for sd in (1, -1): S = lambda *v: side(v, sd); T = lambda z=0, y=0, x=0: tilt(z * sd, y, x * sd); c.egg(S(9.7, .72 * W, -4.66), (.72, .30, .42), .16, -1, T(16, -20)); c.line([S(9.1, 1.80 * W, -3.5), S(8.75, 1.95 * W, -4.1), S(8.95, 1.72 * W, -4.6)], .09, .3, -1)       # nostril, furrow behind the wing
    # mouth: hollow under the nose, two lips, the line between them, corners, hollow under the lip
    m = lambda P: [side(v, 1) for v in P] + [side(v, -1) for v in P[-2::-1]]; c.line([(9.05, 0, -5.0), (9.10, 0, -5.9)], .16, .35, -1); c.line(m([(7.45, 2.45, -6.85), (8.55, 1.35, -6.22), (9.12, .42, -5.98), (9.16, 0, -6.10)]), [.18, .36 * l, .42 * l, .42 * l, .42 * l, .36 * l, .18], .32); c.line(m([(7.5, 2.3, -6.95), (8.45, 1.3, -7.02), (8.92, .5, -7.18), (8.95, 0, -7.18)]), [.18, .42 * l, .54 * l, .54 * l, .54 * l, .42 * l, .18], .32); c.line(m([(7.65, 2.6, -6.92), (8.75, 1.3, -6.66), (9.42, .45, -6.52), (9.5, 0, -6.60)]), .055, .12, -1); c.line([(8.3, 1.5, -8.05), (8.75, 0, -8.15), (8.3, -1.5, -8.05)], .38, .7, -1)
    # lines of age: from nose to mouth, under the eye, between the brows, on the forehead
    for sd in (1, -1):
        S = lambda *v: side(v, sd); c.egg(S(7.5, 2.8, -7.05), (.55, .42, .5), .5, -1); c.line([S(8.55, 2.0, -3.7), S(7.95, 2.9, -5.0), S(7.35, 3.25, -6.6)], .16 + .12 * old, .6 + .2 * old, -1); c.line([S(8.25, 1.95, -1.25), S(7.95, 3.0, -1.72), S(7.3, 4.2, -1.45)], .02 + .06 * old, .6, -1); c.line([S(8.72, .42, .75), S(8.80, .55, 2.1)], .10 + .06 * old, .4, -1)
    for z, d in ((4.3, .3), (5.6, 0.), (6.8, -.4)): c.line([(6.2 + d, 4.4, z - .3), (8.2 + d, 2.2, z + .1), (8.72 + d, 0, z - .15), (8.2 + d, -2.2, z + .1), (6.2 + d, -4.4, z - .3)], -.02 + .06 * old, .5, -1)
    c.soft(.13)
    # lids opened, crease of the upper lid, inner corner, small lines outside
    for sd in (1, -1):
        E = side(EYE, sd); r = BALL + .22
        def gap(P, E=E, sd=sd): y = (P[1] - E[1]) * sd; up, lo = lid_line(y); return np.maximum(np.maximum(P[2] - E[2] - up, E[2] + lo - P[2]) * .85, np.maximum(np.abs(y) - 1.5, E[0] + .1 - P[0]))
        c.put(gap, E + [0, -1.6, -.8], E + [3., 1.6, .8], .07, -1)
        for a, off, t, k in ((np.linspace(-1.32, 1.42, 9), 1, .055, .16), (np.linspace(-1.2, 1.3, 7), -1, .035, .22)): z = lid_line(a)[0 if off > 0 else 1] + off * .30 + (.10 * (1 - (a / 1.5) ** 2) if off > 0 else 0); c.line(np.stack([E[0] + np.sqrt(np.maximum(r * r - a * a * .92 - z * z, .02)), E[1] + a * sd, E[2] + z], 1), t, k, -1, 4)
        c.egg(E + V3(.62, -1.52 * sd, -.05), (.30, .26, .20), .12)
        for j in range(3 if old > .15 else 0): c.line([E + V3(.15, 2.05 * sd, .1 - .32 * j), E + V3(-.55, 2.9 * sd, .42 - .55 * j)], .03 + .03 * old, .2, -1)
    # ears
    for sd in (1, -1):
        o = lambda u, v, d=0.: side((-1.3 - u - .22 * v, 6.75 * w + .42 * max(u, 0) + d - .05 * v, -1.7 + .9 * v), sd); c.egg(o(.2, -.2, -.5), (1.5, .75, 2.1), .6); c.egg(o(.7, -.1, .05), (1.6, .62, 2.4), .5, turn=tilt(24 * sd, 10)); c.line([o(.1, 1.8, .1), o(1.1, 2.0, .45), o(1.65, .5, .5), o(1.2, -1.1, .3), o(.4, -1.9, .1)], .42, .3); c.egg(o(.45, -.3, .75), (.80, .30, 1.25), .3, -1); c.line([o(-.55, .3, .25), o(-.3, 1.9, .45), o(.7, 2.8, .7), o(1.9, 2.0, .95), o(2.15, .3, .95), o(1.5, -1.4, .7), o(.6, -2.5, .45)], [.18, .25, .30, .30, .27, .24, .30], .16); c.line([o(1.0, 1.4, .72), o(1.45, .3, .85), o(1.1, -.9, .7), o(.35, -1.45, .5)], [.12, .22, .24, .2], .18); c.egg(o(.45, -2.65, .30), (.62, .34, .72), .35); c.egg(o(-.45, -.35, .42), (.30, .26, .48), .2)
    if neck:
        c.bone((-2.4, 0, -6.5), (-3.2, 0, -19.5), 4.5 - .4 * f, 5.0 - 1.1 * f, 2.0); c.bone((2.2, 0, -9.2), (1.9, 0, -19.5), 1.7, 1.6, 2.0); c.egg((3.4, 0, -12.6), (1.15, .85, 1.3), 1.3) if f < .5 else None
        for sd in (1, -1): c.bone(side((-1.9, 5.3, -4.8), sd), side((4.9, 1.3, -19.5), sd), 1.25, .9, 1.1); c.bone(side((-3., 5.0, -9.), sd), side((-2., 5.6, -19.5), sd), 1.1, 1.5, 2.2)
    return c
def quads(n, m, ring=False): i, j = np.meshgrid(np.arange(n - 1), np.arange(m if ring else m - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j + 1) % m; return np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + k, i * m + k], 1)
def ball(c, r, n=40): a, b = np.meshgrid(np.linspace(0, np.pi, n), np.arange(2 * n) * np.pi / n, indexing='ij'); return np.stack([np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)], -1).reshape(-1, 3) * r + c, quads(n, 2 * n, True)
def join(L): o = np.cumsum([0] + [len(v) for v, _ in L]); return np.concatenate([v for v, _ in L]), np.concatenate([f + k for (_, f), k in zip(L, o)])
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ------------------------------------------------------------------ cloth and metal as swept forms
def frames(P, ref, ring=False):
    """Along a line: direction T, N nearest to ref, B; and the length so far."""
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if ring else np.gradient(P, axis=0); T = unit(T); ref = np.broadcast_to(np.asarray(ref, float), P.shape); N = unit(ref - (ref * T).sum(1, keepdims=True) * T); return T, N, np.cross(T, N), np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
def sweep(P, ref, rad, m=48, ring=False, span=(0, 2 * np.pi)):
    """A skin round a line. rad(s, a): (outwards along N, along B) for every place s (cm) and angle a. Gives V, F, at (cm round, cm along, angle)."""
    T, N, B, s = frames(P, ref, ring); full = span[1] - span[0] > 6.28; a = np.linspace(*span, m, endpoint=not full); S, A = np.meshgrid(s, a, indexing='ij'); u, v = rad(S, A); V = P[:, None] + N[:, None] * u[..., None] + B[:, None] * v[..., None]; F = quads(len(P), m, full)
    if ring: q = np.arange(m if full else m - 1); k = (q + 1) % m; o = (len(P) - 1) * m; F = np.vstack([F, np.stack([o + q, q, k, o + k], 1)])
    return V.reshape(-1, 3), F, np.stack([A.ravel() * 4., S.ravel(), A.ravel()], 1)
class Ripple:
    """Soft noise from a few waves, the same for the same seed."""
    def __init__(s, seed, n=9): q = np.random.default_rng(seed); s.k = q.normal(size=(n, 2)); s.p = q.uniform(0, 6.28, n)
    def __call__(s, x, y): return sum(np.sin(k[0] * x + k[1] * y + p) for k, p in zip(s.k, s.p)) / len(s.p) ** .5
def crease(x, sharp=1.7): return 1 - np.abs(np.sin(x)) ** (1 / sharp) * 1.   # sharp crests, round valleys


# ------------------------------------------------------------------ mail: rows of rings at equal distance from the neck
def far(V, T, start):
    """Way along the surface from the points in start (heat method)."""
    import scipy.sparse as sp; from scipy.sparse.linalg import splu
    n = len(V); L = sp.csr_matrix((n, n)); ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) / 2 + 1e-9; C = []
    for i in range(3): a, b, c = T[:, i], T[:, (i + 1) % 3], T[:, (i + 2) % 3]; w = np.clip(((V[a] - V[c]) * (V[b] - V[c])).sum(1) / (4 * ar), -2, 8); C.append(((V[a] - V[c]) * (V[b] - V[c])).sum(1) / (4 * ar)); L = L + sp.csr_matrix((np.r_[w, w, -w, -w], (np.r_[a, b, a, b], np.r_[a, b, b, a])), (n, n))
    M = sp.diags(np.bincount(T.ravel(), np.repeat(ar / 3, 3), n)); e = np.linalg.norm(V[T[:, 0]] - V[T[:, 1]], axis=1).mean(); u = splu((M + 6 * e * e * L).tocsc()).solve(start.astype(float)); u = np.log(np.maximum(u, 1e-280)); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) / (2 * ar[:, None]); g = sum(u[T[:, i], None] * np.cross(N, V[T[:, (i + 2) % 3]] - V[T[:, (i + 1) % 3]]) for i in range(3)); X = -unit(g); d = np.zeros(n)
    for i in range(3): a, b, c = T[:, i], T[:, (i + 1) % 3], T[:, (i + 2) % 3]; h = V[c] - V[b]; q = (X * np.cross(N, h)).sum(1) / 2; np.add.at(d, a, q)
    p = splu((L + 1e-8 * M).tocsc()).solve(d); return p - p[start > 0].mean()
def contour(V, T, g, level):
    """Lines on the surface where g has this value."""
    s = g[T] > level; k = s.sum(1); A = T[(k > 0) & (k < 3)]; S = {}; n = len(V)
    for t in A:
        e = [(min(p, q), max(p, q)) for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if (g[p] > level) != (g[q] > level)]
        for x, y in ((0, 1), (1, 0)): S.setdefault(e[x], []).append(e[y])
    out, seen = [], set(); pt = lambda e: V[e[0]] + (V[e[1]] - V[e[0]]) * (level - g[e[0]]) / (g[e[1]] - g[e[0]])
    for st in sorted(S, key=lambda e: len(S[e])):
        if st in seen: continue
        c, e = [], st
        while e is not None: seen.add(e); c.append(pt(e)); e = next((q for q in S[e] if q not in seen), None)
        if len(c) > 5: out.append((np.array(c), len(S[st]) == 2))
    return out
def even(P, step, ring):
    """Points at equal steps on a line."""
    P = np.vstack([P, P[:1]]) if ring else P; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(round(s[-1] / step)), 3); t = np.linspace(0, s[-1], n, endpoint=not ring); return np.stack([np.interp(t, s, P[:, j]) for j in range(3)], 1)


# ------------------------------------------------------------------ hair
def grow(root, way, long, bend, k=7, stiff=1.):
    """Strands: from root along way, bending towards bend. All arrays n x 3, long n. Gives n x k x 3."""
    P = [root]; d = unit(way)
    for i in range(k - 1): P.append(P[-1] + d * long[:, None] / (k - 1)); d = unit(d + bend * (stiff / (k - 1)))
    return np.stack(P, 1)
class Skin:
    """The finished head with its distance field: tells where the surface is."""
    def __init__(s, c, V, F, N): s.c, s.V, s.F, s.N = c, V, F, N
    def dist(s, P): from scipy.ndimage import map_coordinates as mc; q = (P.reshape(-1, 3) - s.c.lo) / s.c.cell; return mc(s.c.F, q.T, order=1, mode='nearest').reshape(P.shape[:-1])
    def out(s, P, lift):
        """Points that lie under the skin come out again."""
        e = s.c.cell * 2
        for _ in range(3): d = s.dist(P); g = np.stack([s.dist(P + V3(*(e * (i == j) for j in range(3)))) - d for i in range(3)], -1); P = P + unit(g) * np.maximum(lift - d, 0)[..., None]
        return P
    def roots(s, mask, n, rng):
        """n places strewn over the skin where mask (0..1 per point) allows it."""
        A = s.F[:, [0, 1, 2]]; w = mask[A].mean(1); k = w > .02; A, w = A[k], w[k]; ar = np.linalg.norm(np.cross(s.V[A[:, 1]] - s.V[A[:, 0]], s.V[A[:, 2]] - s.V[A[:, 0]]), axis=1) * w; i = rng.choice(len(A), n, p=ar / ar.sum()); b = rng.dirichlet((1, 1, 1), n)[..., None]; return (s.V[A[i]] * b).sum(1), unit((s.N[A[i]] * b).sum(1))
def near(V, P):
    """Distance of every point to a line and how far along it (0..1), and the direction there."""
    C = curve(P, 10); D = np.full(len(V), 1e9); t = np.zeros(len(V)); W = np.zeros((len(V), 3)); n = len(C) - 1
    for i, (a, b) in enumerate(zip(C, C[1:])): ab = b - a; u = np.clip((V - a) @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(V - a - u[:, None] * ab, axis=1); k = d < D; D[k] = d[k]; t[k] = (i + u[k]) / n; W[k] = unit(ab)
    return D, t, W
def hair(skin, p, rng, much=1.):
    """All hair of the face: name -> (strands, thickness in cm at the root)."""
    V = skin.V; H = {}; G = {}; old = np.clip((p['age'] - 25) / 45, 0, 1); bd = p['beard']; tip = 10.75 + 2.4 * (p['nose'] - 1)
    def add(k, S, w): H.setdefault(k, []).append(S); G.setdefault(k, []).append(np.broadcast_to(np.asarray(w, float), len(S)))
    for sd in (1, -1):
        S_ = lambda L: np.array([side(q, sd) for q in L]); on = (V[:, 1] * sd > -.05)
        # brows
        line = S_([(8.85, .55, .75), (8.8, 1.7, 1.08), (8.2, 3.2, 1.45), (7.4, 4.4, 1.46), (6.8, 5.1, 1.18)]); sq = V3(.25, 1, 1); d, t, w = near(V * sq, line * sq); m = sm(.74 - .28 * t, .25, d) * on * (skin.N[:, 0] > .1); n = int(1700 * much * (1 - .5 * p['woman'])); q, N = skin.roots(m, n, rng); d, t, w = near(q * sq, line * sq); up = V3(0, 0, 1); way = w * (.5 + t[:, None]) + up * np.clip(1.0 - 1.9 * t, -.5, 1)[:, None] * (1 if True else 0) + N * .42 + rng.normal(0, .12, q.shape); S = grow(q, way, rng.uniform(.55, .95, n), w * 1.0 - N * .5 - up * .15 * t[:, None], 6); add('brow', skin.out(S, .02), .0052)
        # lashes
        E = side(EYE, sd)
        for up_, n, L in ((1, int(130 * much), .72), (-1, int(75 * much), .38)): y = rng.uniform(-1.25, 1.45, n); z = lid_line(y)[0 if up_ > 0 else 1] + .03 * up_; x = np.sqrt(np.maximum((BALL + .17) ** 2 - .92 * y * y - z * z, .01)); q = np.stack([E[0] + x, E[1] + y * sd, E[2] + z], 1); way = np.stack([1.0 - .15 * np.abs(y), y * sd * .42, np.full(n, -.12 if up_ > 0 else -.35)], 1) + rng.normal(0, .07, q.shape); add('lash', grow(q, way, L * rng.uniform(.75, 1.1, n), np.tile(V3(0, 0, 1.25 * up_), (n, 1)), 6), .0050)
        if bd <= 0: continue
        # moustache: every strand joins the bundle and tapers into the turned-up tip
        n = int(2100 * much * p['tache']); C = curve(S_([(9.6, .2, -5.35), (9.7, .9, -5.85), (9.35, 1.9, -6.45), (8.75, 3.0, -6.80), *[tuple(np.array(lo_) + (np.array(up_t) - lo_) * p.get('curl', 1.)) for lo_, up_t in (((8.15, 3.7, -7.3), (8.15, 4.1, -6.65)), ((7.8, 4.25, -8.0), (7.8, 5.1, -6.0)), ((7.6, 4.6, -8.8), (7.7, 5.8, -5.0)), ((7.4, 4.8, -9.6), (7.9, 6.15, -4.2)))]]), 12); m = sm(-6.25, -5.85, V[:, 2]) * sm(-4.75, -5.15, V[:, 2]) * (V[:, 1] * sd > .12) * sm(3.0, 2.4, V[:, 1] * sd) * (V[:, 0] > 6.8) * (skin.N[:, 0] > .15); q, N = skin.roots(m, n, rng); u = np.linspace(0, 1, len(C)); at = lambda t: np.stack([np.interp(t, u, C[:, j]) for j in range(3)], -1); y0 = np.abs(q[:, 1]); t0 = np.interp(y0, np.abs(C[:, 1])[:50], u[:50]); lon = rng.uniform(.28, .62, n) * (1 - .25 * t0); lon = np.where(rng.random(n) < .16, rng.uniform(.8, 1.05, n) - t0, lon); off = q - at(t0); k = 10; tt = t0[:, None] + lon[:, None] * np.linspace(0, 1, k); tt = np.minimum(tt, 1.0); keep = np.linspace(0, 1, k)[None]; th = .52 * sm(1.15, .2, tt) + .07; bu = rng.normal(0, .5, (n, 3)) * V3(.8, .5, 1.); bu = bu / np.maximum(np.linalg.norm(bu, axis=1, keepdims=True), 1); S = at(tt) + off[:, None] * (1 - sm(0, .75, keep))[..., None] + bu[:, None] * th[..., None] * sm(0, .5, keep)[..., None]; S = skin.out(S, .05 + .25 * rng.random((n, 1)) * sm(0, .5, keep)); S[:, 0] = q; S = S + (rng.normal(0, .16, (n, 1, 3)) * keep[..., None] ** 2 + rng.normal(0, .012, S.shape)) * keep[..., None]; add('beard', S, rng.uniform(.0055, .0085, n))
        # side whiskers and trimmed beard along the jaw
        n = int(13500 * much * bd); jaw = S_([(1.4, 6.6, 2.4), (1.3, 6.6, -1.5), (1.0, 6.0, -5.2), (1.9, 5.2, -8.2), (4.6, 3.7, -10.0), (7.6, 1.7, -10.9), (8.6, .0, -10.9)]); d, t, w = near(V, jaw); wide = np.interp(t, (0, .2, .45, .7, 1), (1.5, 1.6, 1.7, 1.75, 1.7)); m = sm(1.25, .45, d / wide); d2, t2, w2 = near(V, S_([(8.6, 2.7, -6.9), (8.5, 2.6, -8.4), (8.4, 1.9, -9.8)])); m = np.maximum(m, .8 * sm(.95, .35, d2)); m = np.maximum(m, .8 * sm(.55, .25, np.hypot(V[:, 1], (V[:, 2] + 8.0) * .8)) * (V[:, 0] > 7)); m = m if p['full'] else sm(1.5, .5, d) * sm(.50, .30, t); m = m * on * (np.abs(V[:, 1]) < 7.3) * (V[:, 0] > .1) * (skin.N[:, 2] > -.93); q, N = skin.roots(m, n, rng); d, t, w = near(q, jaw); way = N * .75 + w * .75 + V3(.0, 0, -.35) + rng.normal(0, .22, q.shape); L = p['long'] * rng.uniform(.55, 1.1, n) * np.interp(t, (0, .3, .6, 1), (.55, .7, 1., 1.25 + p.get('point', 0.))); S = grow(q, way, L, w * .5 - N * .55 + V3(0, 0, -.5) + rng.normal(0, .5, q.shape), 7); add('beard', skin.out(S, .02), rng.uniform(.0055, .0085, n))
        # stubble that fades towards the cheek
        n = int((5200 if p['full'] else 1500) * much); d, t, w = near(V, jaw); m = np.maximum(sm(3.4, .8, d) * .8, sm(1.2, .3, d2)) * on * (np.abs(V[:, 1]) < 6.9) * (V[:, 2] < -1) * (skin.N[:, 2] > -.97); q, N = skin.roots(m, n, rng); add('beard', grow(q, N + V3(0, 0, -.8) + rng.normal(0, .3, q.shape), rng.uniform(.05, .16, n), N * 0, 3), .0055)
        # hair of the head under the turban: temple and nape
        n = int(5200 * much); m = sm(2.6, 1.2, near(V, S_([(-3.8, 6.6, 3.), (-5.5, 6.0, -2.), (-6.6, 4.0, -5.), (-7.2, 0, -5.8)]))[0]) * on; q, N = skin.roots(m, n, rng); S = grow(q, N * .35 + V3(-.35, 0, -1.) + rng.normal(0, .12, q.shape), rng.uniform(1.2, 2.6, n), V3(-.3, 0, -.5) - N * .5 + rng.normal(0, .25, q.shape), 8); add('head', skin.out(S, .04), .0062)
    return {k: (list(H[k]), np.concatenate(G[k])) for k in H}


# ------------------------------------------------------------------ the turban
def turban(p, m=64, n=420):
    """Low, wound of narrow twisted cloth: bands that lie on and over each other, a crown of pleats, all in one piece."""
    out = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False); C, Rr = V3(-1.0, 0, 3.0), V3(9.45, 7.4, 10.4)
    #        height front, back, turn of the slant, layer, half width
    B = [(5.0, .1, 0, 0., 1.15), (6.5, 1.6, 8, .10, 1.15), (5.7, .8, -5, .95, 1.05), (8.0, 3.2, -14, .05, 1.2), (7.2, 2.3, 22, 1.0, 1.1), (9.3, 4.9, 12, .0, 1.25), (8.7, 3.9, -30, .95, 1.15), (6.4, 1.4, 14, 1.75, .95), (10.3, 6.6, -18, -.1, 1.3), (9.9, 5.6, 40, .75, 1.1), (7.9, 2.9, -12, 1.8, .95), (10.9, 8.3, 25, -.2, 1.3)]
    helm = p['hat'] == 'helm'; B = [q for q in B if q[0] < 8.5] if helm or p.get('low') else B
    for i, (zf, zb, tn, lay, hw) in enumerate(B):
        zf, zb = [q - .85 + .34 * max(q - 5., 0) for q in (zf, zb)]; lay *= .8; rp = Ripple(40 + i); z = (zf + zb) / 2 + (zf - zb) / 2 * np.cos(a - R(tn)) + .16 * np.sin(3 * a + i) + .10 * np.sin(7 * a + 2 * i); q = np.sqrt(np.maximum(1 - ((z - C[2]) / (Rr[2] + 1.)) ** 2, .05)); P = np.stack([C[0] + (Rr[0] * q + .55 + lay) * np.cos(a), (Rr[1] * q + .55 + lay) * np.sin(a), z], 1); nrm = unit((P - C) / Rr ** 2); tw = 2 * np.pi / (7.5 + 1.5 * math.sin(i)) * (1 if i % 3 else -1); S = np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1).sum(); tw = round(tw * S / (2 * np.pi)) * 2 * np.pi / S
        def rad(s, b, hw=hw, tw=tw, rp=rp, S=S):
            c = 5 * (b + tw * s) + .55 * np.sin(2 * np.pi * s / S * 9 + b); fold = crease(c / 2, 1.5); fine = crease(1.5 * c + 1.2 * np.sin(b), 1.3); w = 2 * np.pi * s / S; k = 1 - .13 * fold - .035 * fine + .022 * (np.sin(5 * w + 3 * b) + np.sin(9 * w - 2 * b)); return np.cos(b) * hw * .72 * k, np.sin(b) * hw * k
        V, F, at = sweep(P, nrm, rad, m, True); u = (at[:, 2] + tw * at[:, 1]) / (2 * np.pi); u = u - np.floor(u); gold = (np.abs(u - .5) < (.07 if helm else .035)).astype(float); at = np.stack([at[:, 0] * .3, at[:, 1], u], 1); out.append((V, F, at, gold))
    if helm:       # the loose end stands up behind
        P = curve([(-9.6, 1.0, 1.5), (-11.6, 1.6, 3.6), (-12.6, 2.0, 6.4), (-13.0, 2.6, 9.0)], 14); V, F, at = sweep(P, (0, 1, 0), lambda s, b: ((.9 + .22 * s) * np.cos(b) * (1 - .25 * crease(3.5 * b, 1.5)), (.7 + .10 * s) * np.sin(b) * (1 - .25 * crease(3.5 * b, 1.5))), m); out.append((V, F, at, (np.abs(np.sin(at[:, 1] * 1.3)) > .93).astype(float)))
        o = np.cumsum([0] + [len(x[0]) for x in out]); return np.concatenate([x[0] for x in out]), np.concatenate([x[1] + k for x, k in zip(out, o)]), np.concatenate([x[2] for x in out]), np.concatenate([x[3] for x in out])
    r_, b = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 2 * np.pi, 300, endpoint=False), indexing='ij'); ph = 26 * b + 5 * r_ + .8 * np.sin(3 * b); q = r_ * .985; k = 1.03 - .035 * crease(ph / 2, 1.4) * np.minimum(r_ * 4, 1); V = np.stack([C[0] - .6 + 9.0 * q * np.cos(b) * k, 7.1 * q * np.sin(b) * k, 3.2 + (8.6 if p.get('low') else 11.0) * np.sqrt(1 - q * q) * k], -1).reshape(-1, 3); out.append((V, quads(40, 300, True), np.stack([b.ravel() * 5, r_.ravel() * 8, 0 * b.ravel()], 1), 0 * b.ravel()))
    o = np.cumsum([0] + [len(x[0]) for x in out]); return np.concatenate([x[0] for x in out]), np.concatenate([x[1] + k for x, k in zip(out, o)]), np.concatenate([x[2] for x in out]), np.concatenate([x[3] for x in out])
def helmet():
    """Steel dome with ribs and a gilt spike, and the mail that hangs from it round the neck: steel, gold, places of the rings, cloth under them."""
    h, b = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 2 * np.pi, 180, endpoint=False), indexing='ij'); q = np.sin(h * np.pi / 2); up = np.cos(h * np.pi / 2); k = 1 + .012 * np.cos(16 * b) * q; dome = (np.stack([-1. + 9.2 * q ** .92 * np.cos(b) * k, 7.7 * q ** .92 * np.sin(b) * k, 3.4 + 9.6 * up ** .95], -1).reshape(-1, 3), quads(60, 180, True)); G = [sweep(np.array([(-1., 0, z) for z in np.linspace(12.5, 18.1, 40)]), (1, 0, 0), lambda s, a: (np.interp(s, (0, .5, .8, 1.5, 2.0, 2.4, 5.6), (1.7, 1.2, .5, .85, .5, .38, .05)) * np.cos(a), np.interp(s, (0, .5, .8, 1.5, 2.0, 2.4, 5.6), (1.7, 1.2, .5, .85, .5, .38, .05)) * np.sin(a)), 24)[:2]]
    def at(u, w): z = 2.6 - 17.4 * w; a0 = np.interp(w, (0, .35, .7, 1), (R(103), R(100), R(92), R(84))); a = a0 + (2 * np.pi - 2 * a0) * u; q = np.interp(w, (0, .3, .55, .8, 1), (.0, .25, 1.0, 3.4, 5.4)); fold = .35 * w * np.sin(17 * a + 2 * w); return np.stack([-1.2 + (9.2 - 1.5 * sm(.2, .6, w) + q + fold) * np.cos(a), (7.9 - .6 * sm(.2, .6, w) + q * 1.25 + fold) * np.sin(a), z + 0 * a], -1)
    Q, N, T = [], [], []; e = 1e-3
    for j, w in enumerate(np.arange(0, 17.8, .47) / 17.8):
        P = at(np.linspace(0, 1, 500), w); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.interp(np.arange(.2 + .42 * (j % 2), s[-1], .84), s, np.linspace(0, 1, 500)); p = at(u, w); t = unit(at(u + e, w) - at(u - e, w)); d = unit(at(u, w + e) - at(u, w - e)); n = unit(np.cross(d, t)); n = n * np.sign((n * (p - V3(-1.2, 0, 0)) * (1, 1, 0)).sum(1, keepdims=True)); b_ = np.cross(n, t); L = R(33) * (1 if j % 2 else -1); Q.append(p); N.append(unit(n * np.cos(L) + b_ * np.sin(L))); T.append(t)
    U, X = np.meshgrid(np.linspace(0, 1, 120), np.linspace(0, 1, 50), indexing='ij'); un = np.stack([at(U[:, i], X[0, i]) for i in range(50)], 1); un = un * (1 - .25 / 9) + V3(-1.2, 0, 0) * (.25 / 9) * (1, 1, 0) ; un[..., 2] = np.stack([at(U[:, i], X[0, i])[:, 2] for i in range(50)], 1); return dome, join(G), (np.concatenate(Q), np.concatenate(N), np.concatenate(T)), (un.reshape(-1, 3), quads(120, 50))
def jewel(rng, V):
    """One plain gold leaf on the turban, a pearl under it, and a short plume of heron feathers. Gold, pearls, strands."""
    q = V[(np.abs(V[:, 1]) < 1.1) & (np.abs(V[:, 2] - 7.4) < 1.3) & (V[:, 0] > 0)]; o, d, u = V3(q[:, 0].max() - .75, 0, 7.4), unit(V3(1, 0, .32)), unit(V3(-.32, 0, 1)); l = V3(0, 1, 0); G, S, W = [], [], []; r, a = np.meshgrid(np.linspace(0, 1, 14), np.linspace(0, 2 * np.pi, 72, endpoint=False), indexing='ij'); out = 1 + .55 * np.maximum(np.cos(a), 0) ** 6 + .05 * np.cos(9 * a); h = .30 * np.sqrt(np.maximum(1 - r ** 2, 0)) + .10 * np.exp(-((r - .82) / .07) ** 2) + .05 * np.cos(9 * a) * np.sin(np.pi * r) ** 2; G.append(((o + d * (h + .25)[..., None] + u * (r * out * np.cos(a) * 1.15)[..., None] + l * (r * out * np.sin(a) * .85)[..., None]).reshape(-1, 3), quads(14, 72, True)))
    for t in np.linspace(0, 2 * np.pi, 22, endpoint=False): e = 1 + .55 * max(math.cos(t), 0) ** 6; G.append(ball(o + d * .27 + u * e * math.cos(t) * 1.12 + l * e * math.sin(t) * .83, .085, 7))
    st = curve([o + d * .3 + u * 1.5, o + d * .35 + u * 2.4, o + d * .2 + u * 3.2]); G.append(sweep(st, l, lambda s, a: (np.cos(a) * (.16 - .03 * s), np.sin(a) * (.16 - .03 * s)), 12)[:2]); pearl = [ball(o + d * .38 - u * 1.55, .26, 14)]
    for i in range(9):
        z = (i - 4) / 4; q = curve([st[-1], st[-1] + u * 2.6 + l * z * .7 - d * .2, st[-1] + u * 5.0 + l * z * 1.7 - d * (1.1 + .3 * abs(z)), st[-1] + u * (6.2 - .9 * abs(z)) + l * z * 2.4 - d * 2.7], 12); S.append(even(q, np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / 23, False)[:24][None]); W.append([.05]); T, N, B, s = frames(q, l); k = rng.uniform(.08, 1, 230); j = np.minimum((k * (len(q) - 1)).astype(int), len(q) - 1); sg = rng.choice((-1, 1), 230)[:, None]; w = (1.05 * np.sin(np.pi * np.clip(k, .1, .97)) ** .6 + .15) * rng.uniform(.8, 1.1, 230); b = grow(q[j], N[j] * sg + T[j] * .9 + rng.normal(0, .07, (230, 3)), w, T[j] * .7 + V3(-.1, 0, -.15), 8); S.append(b); W.append(np.full(230, .017))
    return join(G), join(pearl), S, np.concatenate(W)


# ------------------------------------------------------------------ body, arms, hands
def torso():
    c = Clay((-19, -34, 74), (21, 34, 160), .55)
    c.egg((-.5, 0, 128), (11.2, 16.8, 17), 3); c.egg((.5, 0, 108), (10.2, 14.0, 15), 4); c.egg((-1, 0, 90), (11, 16, 13), 5)
    for sd in (1, -1): S = lambda *v: side(v, sd); c.bone(S(-.5, 6, 144.5), S(-1.2, 17.3, 143), 5.6, 6.2, 5); c.bone(S(-2.4, 3, 148.2), S(-2.2, 13.5, 145.8), 3.8, 3.8, 4); c.egg(S(5.8, 7.3, 132.5), (5.2, 7.8, 6.5), 5); c.egg(S(-6.0, 9, 135), (5, 7, 10), 5); c.line([S(5.0, 1.5, 145.2), S(4.4, 8, 146.8), S(1.4, 16, 147.6)], .9, 1.8)
    c.bone((-.4, 0, 142), (-.2, 0, 156), 5.8, 5.2, 4); return c
def elbow(S, W, sd, a=29.5, b=26.):
    d = W - S; L = min(np.linalg.norm(d), a + b - .3); d = unit(d); x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(a * a - x * x, 0)); p = V3(-.35, .8 * sd, -1.); p = unit(p - (p @ d) * d); return S + d * x + p * h
def fist(r=1.5, cell=.13):
    """A closed left hand round a rod: rod along z through the middle, thumb side up, x from the wrist to the knuckles; the palm at +y (mirrored for the right)."""
    c = Clay((-11.5, -7, -8), (7.5, 7, 8), cell); q = r + .9
    for i, (z, k) in enumerate(((3.15, 1.), (1.05, 1.06), (-1.05, 1.), (-2.95, .86))):
        g = np.array([(1.7, q + .75), (3.6 * k, 1.9), (q + .85, -.9), (1.2, -q), (-.9, -q + .25), (-1.6, -1.3)]) * (1, 1); P = [(x, y, z * (1 + .06 * (j == 0)) - .10 * i * (j > 1)) for j, (x, y) in enumerate(g)]; c.line(P, np.array([1.05, .98, .92, .86, .80, .70]) * (.94 + .06 * k), .22, n=6)
        for j in (0, 1, 2, 3): x, y = g[j]; c.egg((x * 1.02, y * 1.02, P[j][2]), (.98 * k, .98 * k, .86 * k), .3)
        c.line([(-5.5, q + 1.35, z * .72), (1.2, q + 1.45, z)], [.22, .30], .5)
    c.egg((-2.3, q + .15, .0), (4.6, 1.15, 4.2), .9); c.bone((-1.0, q + .1, 2.8), (-1.0, q + .1, -2.8), 1.25, 1.1, .8); c.egg((-3.6, q - .7, 2.6), (3.0, 1.35, 1.6), .9); c.egg((-3.6, q - .6, -2.2), (2.8, 1.2, 1.7), .9); c.bone((-6.2, q + .1, .3), (-8.6, q + .1, .2), 2.15, 2.2, 1.6); c.egg((-7.0, q + .1, .2), (2.2, 1.65, 2.7), 1.)
    c.line([(-3.8, q - .8, 3.5), (-1.7, .5, 4.35), (.6, -q - .1, 3.9), (2.2, -q - .75, 2.9)], [1.25, 1.05, .98, .78], .35); c.egg((.6, -q - .2, 3.9), (1.05, .95, .95), .3); c.soft(.10); V, F = c.mesh(); V[:, 1] *= 1; return V, F


# ------------------------------------------------------------------ people: measures, no likenesses
for k in PEOPLE.values(): k.setdefault('beard', 1.); k.setdefault('full', 1.); k.setdefault('strap', False); k.setdefault('hat', 'turban'); k.setdefault('over', 'mail'); k.setdefault('tache', 1.); k.setdefault('long', .75)
PLACE = V3(3., 0, 161.6)          # middle of the head in the standing body, cm
SHOULDER = V3(-1.2, 18.3, 142.6)
class Figure:
    """Everything as plain arrays in cm, standing, x forward, z up. solid: name -> (V, F, material, attributes); strands: name -> (list of n x k x 3, thickness, material); rings: places for the mail."""
    def __init__(s, who='pratap', turn=0., nod=0., tilt=0., gaze=(1, 0, -.03), hands=None, detail=2, seed=3, dress=True):
        p = s.p = PEOPLE[who]; rng = np.random.default_rng(seed); s.solid, s.strands = {}, {}; s.angles = (turn, nod, tilt); t0 = time.time(); say = lambda k: print('  ', k, round(time.time() - t0, 1), 's', flush=True)
        c = head(p, .085 if detail > 1 else .13); V, F = c.mesh(); N = normals(V, F)
        if (N * V).sum() < 0: F, N = F[:, ::-1], -N
        k = Skin(c, V, F, N); s.solid['skin_head'] = (s.carry(V), F, 'skin', dict(at=V, zone=s.zones(V, N)))
        s.marks = {}; look = unit(np.linalg.inv(s.R(1.)) @ np.array(gaze, float))
        for sd in (1, -1):
            E = side(EYE, sd); g = unit(look * 130. - (0, E[1], 0)); b, f = ball(V3(0, 0, 0), BALL, 64); cut = b[:, 0] > 1.045; b[cut, 0] = 1.045 - .16 * (b[cut, 0] - 1.045) / .155; co, f2 = ball(V3(.45, 0, 0), .80, 48); f2 = f2[(co[f2, 0] > .98).all(1)]; q = unit(np.cross((0, 0, 1), g)); M = np.stack([g, q, np.cross(g, q)], 1); s.marks[sd] = s.carry(np.array([E + g * BALL, E + V3(.75, -1.3 * sd, 0), E + V3(.70, 1.35 * sd, 0)])) * .01; s.solid['eye_ball%d' % sd] = (s.carry(b @ M.T + E), f, 'eye', dict(at=b)); s.solid['eye_clear%d' % sd] = (s.carry(co @ M.T + E), f2, 'clear', {}); y = np.linspace(-1.42, 1.44, 40); z = lid_line(y)[1] + .025; x = np.sqrt(np.maximum((BALL + .035) ** 2 - y * y - z * z, .01)); P = np.stack([E[0] + x, E[1] + y * sd, E[2] + z], 1); w, f, _ = sweep(P, (1, 0, 0), lambda a, b: (.045 * np.cos(b), .045 * np.sin(b)), 10); s.solid['eye_wet%d' % sd] = (s.carry(w), f, 'clear', {}); w, f = ball(E + V3(.50, -1.40 * sd, -.02), .17, 12); s.solid['eye_corner%d' % sd] = (s.carry(w), f, 'corner', {})
        say('head'); H = hair(k, p, rng, 1. if detail > 1 else .45)
        for n, (S, w) in H.items(): s.strands['hair_' + n] = ([s.carry(q) for q in S], w * (1 if detail > 1 else 1.5), 'hair')
        say('hair'); V, F, at, gold = turban(p); s.solid['cloth_turban'] = (s.carry(V), F, 'turban', dict(at=at, gold=gold)); s.hang = None
        if p['hat'] == 'helm': d, G, s.hang, u = helmet(); s.solid['steel_helm'] = (s.carry(d[0]), d[1], 'steel', dict(at=d[0])); s.solid['gold_spike'] = (s.carry(G[0]), G[1], 'gold', {}); s.solid['cloth_hang'] = (s.carry(u[0]), u[1], 'under', dict(at=u[0]))
        G, P, S, w = jewel(rng, V); s.solid['gold_leaf'] = (s.carry(G[0]), G[1], 'gold', {}); s.solid['pearl_leaf'] = (s.carry(P[0]), P[1], 'pearl', {}); s.strands['plume'] = ([s.carry(q) for q in S], w, 'plume')
        if p['hat'] == 'helm': [s.solid.pop(k) for k in ('gold_leaf', 'pearl_leaf')]; s.strands.pop('plume')
        G, P = [], []
        for sd in (1, -1): e = side((-1.35, 6.95 * p['wide'], -4.35), sd); a = np.linspace(0, 2 * np.pi, 40, endpoint=False); G.append(sweep(e + np.stack([.62 * np.sin(a), 0 * a, .62 * np.cos(a) - .45], 1), (0, 1, 0), lambda s_, b: (.05 * np.cos(b), .05 * np.sin(b)), 10, True)[:2]); P.append(ball(e + V3(0, 0, -1.33), .28, 14))
        G, P = join(G), join(P); s.solid['gold_ear'] = (s.carry(G[0]), G[1], 'gold', {}); s.solid['pearl_ear'] = (s.carry(P[0]), P[1], 'pearl', {}); say('turban')
        if dress: s.dress(hands or {-1: ((36, -30, 112), (0, 0, 1)), 1: ((36, 5, 100), (.2, .55, .8))}, rng, detail); say('dress')
    def R(s, t): return tilt(s.angles[0] * t, 0, 0) @ tilt(0, -s.angles[1] * t, 0) @ tilt(0, 0, s.angles[2] * t)
    def carry(s, V):
        """From the head's measure into the body: the head turns, the neck follows."""
        sh = V.shape; V = V.reshape(-1, 3); V = V + sum((V - side(EYE, sd)) * (.15 * np.exp(-(((V - side(EYE, sd)) / (2.6, 2.3, 1.9)) ** 2).sum(1)))[:, None] for sd in (1, -1)); V = V * 1.045; V = V + np.stack([0 * V[:, 0], .10 * np.sin(.33 * V[:, 2] + .6), .09 * np.sin(.42 * V[:, 1] + .5)], 1); piv = V3(-2.5, 0, -12.); t = np.round(sm(-19., -7., V[:, 2]) * 60).astype(int); O = np.empty_like(V)
        for k in np.unique(t): i = t == k; O[i] = (V[i] - piv) @ s.R(k / 60).T
        return (O + piv + PLACE).reshape(sh)
    def zones(s, V, N):
        """Where the skin is redder (x), darker (y), and lips (z)."""
        g = lambda c, r: np.exp(-(((V * (1, np.sign(c[1]) if c[1] else 1, 1) if False else np.stack([V[:, 0], np.abs(V[:, 1]), V[:, 2]], 1)) - c) ** 2 / np.array(r, float) ** 2).sum(1)); red = .9 * g((11, 0, -3.5), (1.8, 1.6, 1.5)) + .55 * g((7.2, 4.4, -3.2), (2.2, 2., 1.8)) + .6 * g((-2, 7.6, -1.5), (2.5, 1.2, 3.2)) + .3 * g((8.2, 1.5, -.3), (1., .9, 1.)); dark = .75 * g((8, 3.0, -1.25), (1.4, 1.7, .55)) + .5 * g((8.2, 3., .9), (1.2, 1.8, .6)) + .35 * g((8.6, 0, -8), (1.5, 2.2, 1.5)) + .30 * g((6, 5, -8), (4, 2.5, 3)); mid = -6.60 + .02 * V[:, 1]; w = np.abs(V[:, 1]); up = -6.02 - .14 * np.maximum(w - .5, 0) - .03 * w ** 2 - .10 * np.exp(-(w / .22) ** 2); lo = -7.52 + .10 * w ** 2; lip = sm(0., .12, up - V[:, 2]) * sm(0., .12, V[:, 2] - lo) * sm(2.45, 2.1, w) * (V[:, 0] > 7.4); return np.stack([red, dark, lip], 1)
    def dress(s, hands, rng, detail):
        c = torso(); trunk = c.F.copy(); arms = {}; s.fist = {}
        for sd in (1, -1):
            place, rod = np.array(hands[sd][0], float), unit(np.array(hands[sd][1], float)); S = side(SHOULDER, sd); f = unit(place - S - V3(0, 0, -14)); x = unit(f - (f @ rod) * rod); y = np.cross(rod, x); y = y if sd < 0 else -y; W = place - x * 7.0 - y * 2.4; E = elbow(S, W, sd); arms[sd] = (S, E, W); M = np.eye(4); M[:3, :3] = np.stack([x, np.cross(rod, x), rod], 1); M[:3, 3] = place; s.fist[sd] = M; V, F = fist(1.5, .12 if detail > 1 else .17); V[:, 1] *= -1; at = V.copy(); V = place + V[:, :1] * x + V[:, 1:2] * y + V[:, 2:] * rod; N = normals(V, F); F = F if (N * (V - V.mean(0))).sum() > 0 else F[:, ::-1]; z = np.zeros_like(V); z[:, 0] = .35; s.solid['skin_hand%d' % sd] = (V, F, 'skin', dict(at=at, zone=z)); c.bone(S, S + (E - S) * .75, 5.6, 4.9, 4)
        c.soft(.8); V, F = c.mesh(); N = normals(V, F); q = (V[:, 2] > 139) & (np.hypot(V[:, 0], V[:, 1]) < 13); K = F[q[F].all(1)]; s.solid['skin_chest'] = (V - N * .15 * np.sign((N * (V - V3(0, 0, 120))).sum()), K, 'skin', dict(at=V, zone=V * 0))
        # mail shirt
        rp = Ripple(5); X, Y, Z = np.meshgrid(*c.ax, indexing='ij', sparse=True); base = c.F.copy(); c.F = base - 1.25 - .22 * rp(X * .25 + Y * .1, Z * .28 + Y * .2); V, F = c.mesh(); N = normals(V, F)
        if (N * (V - V3(0, 0, 118))).sum() < 0: F, N = F[:, ::-1], -N
        s.shell = (V, F, N); T = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); neck = np.where(V[:, 2] > 132, (np.abs((V[:, 0] - .1) / (8.6 if s.p['over'] == 'coat' else 9.0)) ** 2.6 + np.abs(V[:, 1] / (7.4 if s.p['over'] == 'coat' else 8.3)) ** 2.6 + np.clip(((150.6 if s.p['over'] == 'coat' else 149.) - V[:, 2]) / 6.0, 0, 9) ** 2.6) ** (1 / 2.6), 9.); arm = np.full(len(V), -9.)
        for sd in (1, -1): S, E, W = arms[sd]; d = (E - S) / np.linalg.norm(E - S); t = (V - S) @ d; r = np.linalg.norm(V - S - t[:, None] * d, axis=1); arm = np.maximum(arm, np.where((r < 8.4) & (V[:, 1] * sd > 12) & (inside(trunk, c, V) > 1.9), t, -9))
        cut = np.minimum(np.minimum((neck - 1) * 9, 17.5 - arm), V[:, 2] - 96.); keep = cut > 0; g = far(V, T[(neck[T] > .55).all(1)] if False else T, ((neck < 1.02) & (neck > .9)).astype(float)); s.solid['cloth_under'] = (V - N * .22, F[(cut[F] > -.3).all(1)], 'under', {})
        from scipy.spatial import cKDTree
        tr = cKDTree(V); Q, TT, step, row = [], [], .84, .47
        for j, lv in enumerate(np.arange(.3, g[keep].max(), row)):
            for P, ring in contour(V, T, g, lv): P = even(P, step, ring); P = P if j % 2 else (P + np.roll(P, -1, 0)) / 2 if ring else (P[1:] + P[:-1]) / 2; Q.append(P); TT.append(np.stack([frames(P, (0, 0, 1), ring)[0], np.full((len(P), 3), 1 if j % 2 else -1)], 1))
        Q, TT = np.concatenate(Q), np.concatenate(TT); d, i = tr.query(Q); ok = keep[i] & (np.linalg.norm(np.gradient(Q, axis=0), axis=1) < 3); Q, TT, i = Q[ok], TT[ok], i[ok]; n = N[i]; t = unit(TT[:, 0] - (TT[:, 0] * n).sum(1, keepdims=True) * n); b = np.cross(n, t); lean = R(33) * TT[:, 1, :1] + rng.normal(0, .07, (len(Q), 1)); s.rings = (Q, unit(n * np.cos(lean) + b * np.sin(lean)), t); coat = s.p['over'] == 'coat'; col = 'grey' if coat else 'coat'
        if coat: s.solid['cloth_body'] = (V, F[(cut[F] > -.1).all(1)], 'grey', dict(at=V[:, [1, 2, 0]])); del s.solid['cloth_under']; s.rings = tuple(q[:0] for q in s.rings)
        L, C = [], []
        arm_ = 17.5 - arm
        for fld in ((neck - 1) * 9, arm_, V[:, 2] - 96.):
            for P, ring in contour(V, T, fld, 0.):
                if not ring or len(P) < 30: continue
                P = even(P, .4, True); P = sum(np.roll(P, k, 0) for k in range(-3, 4)) / 7; n = unit(N[tr.query(P)[1]]); v, f, at = sweep(P + n * .25, n, lambda s_, a: (np.cos(a) * .32 + .05 * np.cos(2 * a), np.sin(a) * .85), 20, True); free = inside(trunk, c, P) > 2.4; f = f[free[f[:, 0] // 20]] if fld is arm_ else f; L.append((v, f)); C.append(at)
        v, f = join(L); s.solid['leather_edge'] = (v, f, 'leather', dict(at=np.concatenate(C)))
        if coat: s.solid['gold_edge'] = (*s.solid.pop('leather_edge')[:2], 'gold', {})
        # sleeves of the white coat, with small folds at the wrist
        for sd in (1, -1):
            S, E, W = arms[sd]; P = even(curve([S + (E - S) * .30, S + (E - S) * .72, E + unit(S + W - 2 * E) * 1.6, E + (W - E) * .30, W], 60), .16, False); T_, _, _, l = frames(P, (0, 0, 1)); D = l[-1]; El = l[np.argmin(np.linalg.norm(P - E, axis=1))]; r1, r2 = Ripple(20 + sd), Ripple(30 + sd); inner = unit(S + W - 2 * E)
            def rad(s_, a, D=D, El=El, r1=r1, r2=r2): e = s_ - El; b = np.interp(s_, (0, El - 9, El, El + 6, D - 5, D), (5.5, 5.2, 4.75, 4.85, 3.5, 3.25)); w = sm(13, 3, D - s_); ph = 2 * np.pi * (s_ + .55 * r1(np.cos(a) * 1.2, np.sin(a) * 1.2 + s_ * .12) + .35 * np.sin(a)) / 1.5; ga = w * (.34 * (crease(ph / 2, 1.6) - .4)); el = np.exp(-(e / 6.5) ** 2) * (.35 + .65 * np.clip(np.cos(a), 0, 1)); fo = (1 - w) * (.42 * el + .13) * 2 * (crease(.62 * s_ + 1.1 * np.abs(np.sin(a / 1.)) * np.sign(e) * 1.3 + .7 * r2(np.cos(a), np.sin(a) + .09 * s_), 1.9) - .45); lo = .22 * r1(1.4 * np.cos(a) + .15 * s_, 1.4 * np.sin(a)); b = b + .35 + ga + fo + lo * (1 - .7 * w); return b * np.cos(a), b * np.sin(a)
            V, F, at = sweep(P, inner, rad, 150); s.solid['cloth_sleeve%d' % sd] = (V, F, col, dict(at=at)); a = np.linspace(0, 2 * np.pi, 60, endpoint=False)
            if sd < 0 and not coat:      # steel guard on the outer side of the right forearm
                P = E + (W - E) * np.linspace(-.02, .90, 60)[:, None]; hw = lambda s_: np.interp(s_, (0, 4, 12, 23), (6.4, 6.1, 5.4, 4.15)); V, F, at = sweep(P, -inner + V3(0, -.5, .3), lambda s_, a: (np.cos(a) * hw(s_) * (1 + .03 * np.exp(-(a / .12) ** 2)), np.sin(a) * hw(s_)), 90, span=(-R(102), R(102))); s.solid['steel_arm'] = (V, F, 'steel', dict(at=at)); m = 90; Gd = V.reshape(60, m, 3); rim = even(np.concatenate([Gd[0], Gd[1:, -1], Gd[-1, -2::-1], Gd[-2:0:-1, 0]]), .3, True); mid = P[np.argmin(np.linalg.norm(rim[:, None] - P[None], axis=2), axis=1)]; v, f, at = sweep(rim, unit(rim - mid), lambda s_, a: (np.cos(a) * .17, np.sin(a) * .42), 14, True); s.solid['gold_arm'] = (v, f, 'gold', {}); L = []
                for u in np.linspace(.08, .92, 13):
                    for e_ in (-1, 1): L.append(ball(V[int(u * 59) * m + (3 if e_ < 0 else m - 4)] * 1., .16, 8))
                v, f = join(L); s.solid['gold_studs'] = (v, f, 'gold', {})
        # crossed collar of the coat, sash, coat below the mail
        for sd in (1, -1):
            a = np.linspace(R(-165), R(28), 120) * sd * -1 if True else 0; u = np.linspace(0, 1, 26); A, U = np.meshgrid(a, u, indexing='ij'); fr = sm(R(95), 0, np.abs(A)) ; z1 = 152.2 - 6.2 * fr ** 1.3 - 2.2 * fr * (A * sd > 0) * np.abs(A) / R(28); z0 = z1 - 4.0; Z = z0 + (z1 - z0) * U; r_ = ray(base, c, Z.ravel(), A.ravel(), 13.).reshape(Z.shape); r0 = r_; r_ = np.maximum(np.minimum(r_, 11.), 6.2 + 1.5 * np.maximum(np.cos(A), 0)); r_ = r_ + (np.minimum(r_, r0 - .35) - r_) * sm(146.5, 145., Z); r_ = sum(np.roll(r_, k, 1)[:, 6:-6] if False else np.pad(r_, ((0, 0), (3, 3)), 'edge')[:, 3 + k:3 + k + 26] for k in range(-3, 4)) / 7; r_ = sum(np.pad(r_, ((4, 4), (0, 0)), 'edge')[4 + k:4 + k + 120] for k in range(-4, 5)) / 9 + .55 + .18 * (sd > 0) + .28 * np.exp(-((U - .97) / .05) ** 2) + .10 * np.sin(9 * A + 3 * U) * (1 - U); V = np.stack([r_ * np.cos(A) * 1.02 + .1, r_ * np.sin(A), Z + .12 * np.sin(5 * A)], -1).reshape(-1, 3); s.solid['cloth_collar%d' % sd] = (V, quads(120, 26), col, dict(at=np.stack([U.ravel() * 5.5, A.ravel() * 8, 0 * A.ravel()], 1)))
        a = np.linspace(0, 2 * np.pi, 420, endpoint=False); L, At, Go = [], [], []; body = lambda z, a: ray(base, c, z, a)
        for i, (z, tl, hw, lay) in enumerate(((98.5, .5, 1.9, 1.6), (101., -1.2, 1.9, 1.7), (103.4, .8, 1.8, 1.6), (99.8, 2.2, 1.5, 2.7), (102.2, -2.0, 1.5, 2.8))): zz = z + tl * np.cos(a - i) + .15 * np.sin(5 * a + i); rr = body(zz, a) + lay; P = np.stack([rr * np.cos(a), rr * np.sin(a), zz], 1); n = np.stack([np.cos(a), np.sin(a), 0 * a], 1); v, f, at = sweep(P, n, lambda s_, b, i=i: ((np.cos(b) * .85) * (1 - .16 * crease(4 * b + .6 * np.sin(s_ * .3 + i), 1.5) + .04 * np.sin(s_ * 1.1 + 3 * b)), np.sin(b) * hw * (1 - .05 * crease(3 * b + .1 * s_))), 60, True); L.append((v, f)); At.append(at); Go.append((np.abs(at[:, 2] - 1.35) < .09).astype(float))
        v, f = join(L); s.solid['cloth_sash'] = (v, f, 'sash', dict(at=np.concatenate(At), gold=np.concatenate(Go))); zz = np.linspace(84, 99, 60); A, Z = np.meshgrid(a, zz, indexing='ij'); rr = np.stack([body(np.full(420, z), a) for z in zz], 1) + .7 + (99 - Z) * .05 + (99 - Z) * .035 * np.sin(22 * A + .6 * np.sin(3 * A)); V = np.stack([rr * np.cos(A), rr * np.sin(A), Z], -1).reshape(-1, 3); F = quads(420, 60); F = np.vstack([F, np.stack([419 * 60 + np.arange(59), np.arange(59), np.arange(1, 60), 419 * 60 + np.arange(1, 60)], 1)]); s.solid['cloth_coat'] = (V, F, 'coat', dict(at=np.stack([A.ravel() * 14, Z.ravel(), 0 * Z.ravel()], 1)))
        if s.p['strap']:      # crimson strap from the right shoulder to the left hip
            a = np.linspace(R(-62), R(66), 160); z = np.interp(a, (R(-62), R(-30), R(5), R(66)), (150.5, 147., 134., 104.)); z = sum(np.pad(z, 8, 'edge')[8 + k:168 + k] for k in range(-8, 9)) / 17; rr = np.minimum(ray(base, c, z, a), 24.); rr = sum(np.pad(rr, 10, 'edge')[10 + k:170 + k] for k in range(-10, 11)) / 21 + 1.75; P = np.stack([rr * np.cos(a), rr * np.sin(a), z], 1); v, f, at = sweep(P, np.stack([np.cos(a), np.sin(a), 0 * a + .2], 1), lambda s_, b: (np.cos(b) * .28, np.sin(b) * 2.1), 40); s.solid['cloth_strap'] = (v, f, 'strap', dict(at=at, gold=(np.abs(np.sin(at[:, 2])) > .86).astype(float)))
        if coat:      # gold cords across the breast, a high collar of pearls
            L = []
            for z in np.arange(138., 108., -3.1): a = np.linspace(R(-30), R(30), 50); rr = ray(base, c, np.full(50, z), a) + 1.45; L.append(sweep(np.stack([rr * np.cos(a), rr * np.sin(a), np.full(50, z)], 1), (0, 0, 1), lambda s_, b: (np.cos(b) * .42, np.sin(b) * .22), 10)[:2]); L.append(ball(V3(rr[25] + .3, 0, z), .55, 10))
            v, f = join(L); s.solid['gold_cords'] = (v, f, 'gold', {}); L = []; a = np.linspace(R(-150), R(150), 200)
            for i, z in enumerate((151.9, 150.9, 149.9)): rr = 6.9 + 1.55 * np.maximum(np.cos(a), 0) + .25 * i; L += [ball(q, .46, 8) for q in even(np.stack([rr * np.cos(a), rr * np.sin(a), z - 3.2 * np.maximum(np.cos(a), 0) ** 2], 1), .95, False)]
            v, f = join(L); s.solid['pearl_collar'] = (v, f, 'pearl', {})
        # one short string of pearls over the mail
        if coat: return
        u = np.linspace(R(-180), R(180), 400); X_, Y_ = .3 + np.where(np.cos(u) > 0, 10.9, 8.8) * np.cos(u), 10.4 * np.sin(u); t = np.arange(160., 120, -.2); d = inside(base, c, np.stack([np.repeat(X_, len(t)), np.repeat(Y_, len(t)), np.tile(t, 400)], 1)).reshape(400, -1); h = t[np.argmax(d < 1.75, axis=1)]; h = sum(np.pad(h, 8, 'edge')[8 + k:408 + k] for k in range(-8, 9)) / 17; P = even(np.stack([X_, Y_, h], 1), .62, False); v, f = join([ball(q, .295 + .025 * math.sin(7.1 * i), 10) for i, q in enumerate(P)]); s.solid['pearl_string'] = (v, f, 'pearl', {})
def inside(F, c, P): from scipy.ndimage import map_coordinates as mc; return mc(F, ((P - c.lo) / c.cell).T, order=1, mode='nearest')
def ray(F, c, z, a, out=30.):
    """Distance from the body's middle line to its surface, for heights z and directions a: the innermost place where one leaves it."""
    from scipy.ndimage import map_coordinates as mc
    t = np.arange(1., out, .25); z = np.broadcast_to(z, a.shape); P = np.stack([np.cos(a)[:, None] * t, np.sin(a)[:, None] * t, np.broadcast_to(z[:, None], (len(a), len(t)))]); d = mc(F, [(P[j] - c.lo[j]) / c.cell for j in range(3)], order=1, mode='nearest'); d[:, -1] = 1; i = np.maximum(np.argmax(d > 0, axis=1), 1); k = np.arange(len(a)); p, q = d[k, i - 1], d[k, i]; return t[i - 1] + .25 * np.clip(-p / (q - p + 1e-9), 0, 1)


# ------------------------------------------------------------------ materials (lengths in cm in the attribute at)
def paints(p):
    m = {}; cm = lambda n: n.attr('at'); xyz = lambda n, v: n.node('SeparateXYZ', v).node.outputs
    n = Mat('skin'); at = cm(n); z = xyz(n, n.attr('zone')); c = n.mix(n.map(n.noise(at, .55, 5), .3, .7), p['skin'], tuple(lin(p['skin']) * V3(.80, .76, .72))); c = n.mix(n.f('MULTIPLY', z[0], .55), c, tuple(lin(p['skin']) * V3(1.02, .80, .74))); c = n.mix(n.f('MULTIPLY', z[1], .50), c, tuple(lin(p['skin']) * V3(.52, .47, .50))); c = n.mix(n.f('MULTIPLY', z[2], p.get('lipred', .55)), c, p.get('lips', '#7d4a3a')); c = n.mix(n.f('MULTIPLY', n.map(n.noise(at, 9., 2), .62, .72), .22), c, tuple(lin(p['skin']) * V3(.55, .45, .40)))
    por = n.node('TexVoronoi', Vector=n.v('ADD', at, n.v('SCALE', n.noise(at, 6., 2, out=1), .06)), Scale=17., feature='SMOOTH_F1', Smoothness=.35); por = n.map(por, .05, .42); fine = n.noise(n.v('MULTIPLY', at, (1., 1., 2.4)), 24., 3, .6); big = n.noise(at, 2.2, 3); h = n.f('ADD', n.f('ADD', n.f('MULTIPLY', por, .55), n.f('MULTIPLY', fine, .40)), n.f('MULTIPLY', big, .9)); ln = n.node('TexVoronoi', Vector=n.v('MULTIPLY', at, (1., 3.2, 1.)), Scale=3.4, feature='DISTANCE_TO_EDGE'); h = n.f('ADD', h, n.f('MULTIPLY', n.f('MULTIPLY', n.map(ln, 0., .12), z[2]), .8))
    n.set(Base_Color=c, Roughness=n.f('SUBTRACT', n.map(n.noise(at, 3., 3), .3, .7, .50, .64), n.f('MULTIPLY', z[0], .05)), Specular_IOR_Level=.36, Subsurface_Weight=.13, Subsurface_Radius=(1., .40, .22), Subsurface_Scale=.0032, Normal=n.bump(h, .00030, 1.)); m['skin'] = n.m
    n = Mat('eye'); at = cm(n); q = xyz(n, at); r = n.f('SQRT', n.f('ADD', n.f('POWER', q[1], 2.), n.f('POWER', q[2], 2.))); ang = n.f('ARCTAN2', q[1], q[2]); ray_ = n.noise(n.node('CombineXYZ', n.f('MULTIPLY', ang, 5.), n.f('MULTIPLY', r, 1.6), 0.), 3., 4); iris = n.mix(n.map(ray_, .32, .7), '#0c0502', '#3a1d0c'); iris = n.mix(n.map(r, .20, .33), '#4a2812', iris) ; iris = n.mix(n.map(r, .47, .57), iris, '#0c0604'); iris = n.mix(n.map(r, .185, .21, 1., 0.), iris, (.001, .001, .001)); wh = n.mix(n.map(n.noise(at, 2.4, 5, .6, 1.2), .55, .75), p['white'], tuple(lin(p['white']) * V3(.75, .5, .42))); wh = n.mix(n.map(r, .75, 1.2), wh, '#b98a72'); wh = n.mix(n.f('GREATER_THAN', q[0], 0.), '#d0c0b0', wh); n.set(Base_Color=n.mix(n.map(r, .55, .64), iris, wh), Roughness=.22, Specular_IOR_Level=.5, Subsurface_Weight=.25, Subsurface_Radius=(1., .5, .4), Subsurface_Scale=.002); m['eye'] = n.m
    n = Mat('eye_clear'); g = n.node('BsdfGlossy', Color=(1., 1., 1.), Roughness=.03); t = n.node('BsdfTransparent'); mx = n.node('MixShader', n.f('ADD', n.f('MULTIPLY', n.f('POWER', n.node('LayerWeight', Blend=.5, out=1), 4.), .5), .03)); n.L.new(t, mx.node.inputs[1]); n.L.new(g, mx.node.inputs[2]); n.L.new(mx, n.o.inputs[0]); m['clear'] = n.m
    n = Mat('eye_corner'); n.set(Base_Color='#a5604f', Roughness=.18, Subsurface_Weight=.5, Subsurface_Radius=(1., .3, .2), Subsurface_Scale=.003); m['corner'] = n.m
    for k, mel, red, ro in (('hair', p['dark'], p.get('redness', .35), .32), ('plume', .10, .2, .45)):
        n = Mat(k); h = n.node('BsdfHairPrincipled', parametrization='MELANIN', Melanin=mel, _Roughness=ro); q = h.node
        for a, v in (('Melanin Redness', red), ('Radial Roughness', .35), ('Random Color', .45), ('Random Roughness', .15), ('Coat', .0)):
            if a in q.inputs: q.inputs[a].default_value = v
        n.L.new(h, n.o.inputs[0]); m[k] = n.m
    def cloth(name, col, col2, thick, gold=False, sprig=None, rough=.8, through=0.):
        n = Mat(name); at = cm(n); q = xyz(n, at); u, v = q[0], q[1]; wav = lambda x, f: n.f('SINE', n.f('MULTIPLY', x, 2 * math.pi * f)); wv = n.f('MULTIPLY', wav(u, thick), wav(v, thick)); slub = n.noise(n.v('MULTIPLY', at, (22., 1.3, 0.)), 1., 2); sl2 = n.noise(n.v('MULTIPLY', at, (1.3, 22., 0.)), 1., 2); c = n.mix(n.map(n.noise(at, .35, 4), .3, .7), col, col2); h = n.f('ADD', n.f('MULTIPLY', wv, .35), n.f('ADD', slub, sl2))
        if sprig: fr = lambda x, o: n.f('SUBTRACT', n.f('FRACT', n.f('ADD', n.f('DIVIDE', x, 1.5), o)), .5); f_ = lambda o: n.f('SUBTRACT', n.f('SQRT', n.f('ADD', n.f('POWER', fr(u, o), 2.), n.f('POWER', fr(v, o), 2.))), n.f('MULTIPLY', n.f('ABSOLUTE', n.f('SINE', n.f('MULTIPLY', n.f('ARCTAN2', fr(u, o), fr(v, o)), 2.5))), .10)); d = n.map(n.f('MINIMUM', f_(0.), f_(.5)), .055, .085, 1., 0.); c = n.mix(n.f('MULTIPLY', d, .55), c, sprig); h = n.f('ADD', h, n.f('MULTIPLY', d, .8))
        c = n.v('SCALE', c, n.map(slub, .3, .7, .92, 1.06)); mt, ro = 0., rough
        if gold: g = n.f('MULTIPLY', n.attr('gold', False), n.map(wav(v, 3.), -.9, -.3)); c = n.mix(g, c, '#c8963c'); mt = n.f('MULTIPLY', g, .9); ro = n.map(g, 0., 1., rough, .34)
        n.set(Base_Color=c, Metallic=mt, Roughness=ro, Sheen_Weight=.25, Sheen_Roughness=.4, Subsurface_Weight=through, Subsurface_Radius=(1., .8, .6), Subsurface_Scale=.003, Normal=n.bump(h, .00012, .9)); return n.m
    m['turban'] = cloth('cloth_turban', p['red'], tuple(lin(p['red']) * .72), 9., True, rough=.72); m['coat'] = cloth('cloth_coat', p.get('sleeve', '#e9e1d0'), tuple(lin(p.get('sleeve', '#e9e1d0')) * .85), 11., sprig=None if 'sleeve' in p else '#cdbb98', through=.35); m['sash'] = cloth('cloth_sash', p['sash'], tuple(lin(p['sash']) * .7), 9., True, rough=.6); m['strap'] = cloth('cloth_strap', '#a3141c', '#7d0f18', 9., True, rough=.6); m['grey'] = cloth('cloth_grey', p.get('cloth', '#6b6d70'), tuple(lin(p.get('cloth', '#6b6d70')) * .7), 9.); m['under'] = cloth('cloth_under', '#2b1c14', '#1d130e', 5.)
    n = Mat('leather'); at = cm(n); g = n.node('TexVoronoi', Vector=at, Scale=6., feature='SMOOTH_F1'); st = n.f('MULTIPLY', n.f('LESS_THAN', n.f('ABSOLUTE', n.f('SUBTRACT', n.f('ABSOLUTE', n.f('SUBTRACT', xyz(n, at)[0], 12.6)), 10.6)), .28), n.f('LESS_THAN', n.f('FRACT', n.f('MULTIPLY', xyz(n, at)[1], 2.6)), .62)); n.set(Base_Color=n.mix(st, n.mix(n.map(n.noise(at, 1.2, 4), .3, .7), '#7a4a20', '#53300f'), '#c99b55'), Roughness=.48, Normal=n.bump(n.f('ADD', g, n.f('MULTIPLY', st, 1.5)), .0003, .8)); m['leather'] = n.m
    n = Mat('gold'); g = n.node('TexCoord', out=3); n.set(Base_Color=n.mix(n.map(n.noise(g, 260., 4), .35, .7), '#e2ab4b', '#b57a28'), Metallic=1., Roughness=n.map(n.noise(g, 500., 3), .3, .7, .20, .38), Normal=n.bump(n.noise(g, 700., 3), .00012, .5)); m['gold'] = n.m
    n = Mat('pearl'); g = n.node('TexCoord', out=3); n.set(Base_Color=n.mix(n.map(n.noise(g, 110., 2), .3, .7), '#efe6d8', '#e4d2c4'), Roughness=.17, Specular_IOR_Level=.6, Subsurface_Weight=.4, Subsurface_Radius=(1., .9, .8), Subsurface_Scale=.002, Coat_Weight=.6, Coat_Roughness=.08, Sheen_Weight=.1); m['pearl'] = n.m
    n = Mat('steel'); at = cm(n); q = xyz(n, at); vein = n.map(n.noise(n.v('MULTIPLY', at, (.9, .35, 1.)), 2.2, 6, .65, 2.5), .42, .58); n.set(Base_Color=n.mix(vein, '#6f7175', '#b4b3ae'), Metallic=1., Roughness=n.map(n.noise(at, 5., 4), .3, .7, .24, .42), Normal=n.bump(n.noise(at, 9., 4), .0002, .5)); m['steel'] = n.m
    n = Mat('iron'); g = n.node('TexCoord', out=3); w = n.node('ObjectInfo', out=5) if False else n.noise(n.node('NewGeometry'), 90., 4); n.set(Base_Color=n.mix(n.map(w, .42, .66), '#b9b8b5', '#6a5442'), Metallic=n.map(w, .5, .7, 1., .75), Roughness=n.map(w, .35, .7, .26, .55)); m['iron'] = n.m
    return m
for k in PEOPLE.values(): k.setdefault('skin', '#8d6247'); k.setdefault('dark', .88); k.setdefault('white', '#b9ab9a'); k.setdefault('sash', '#d2561b' if k['over'] == 'coat' else '#8e1526'); k.setdefault('red', '#a3161a')


class Bust:
    """The figure in the present scene, in metres. M: 4x4, from the standing measure into the world. objects: all objects; fist[-1], fist[1]: 4x4 in the world, z along the rod."""
    def __init__(s, who='pratap', M=None, turn=0., nod=0., tilt=0., gaze=(1, 0, -.03), hands=None, detail=2, seed=3):
        import bpy; from mathutils import Matrix
        h = {k: (np.array(p, float) * 100, r) for k, (p, r) in hands.items()} if hands else None; f = s.figure = Figure(who, turn, nod, tilt, gaze, h, detail, seed); m = paints(f.p); f.p.get('extra', lambda *q: 0)(f, m); M = np.eye(4) if M is None else np.array(M, float); s.objects, s.fist = [], {}
        for k, q in f.fist.items(): q = q.copy(); q[:3, 3] *= .01; s.fist[k] = M @ q
        for n, (V, F, mt, at) in f.solid.items():
            o = flat_mesh(n, V * .01, F, m[mt], at); s.objects.append(o)
            if n == 'skin_head' and os.environ.get('SUBD'): d = o.modifiers.new('fine', 'SUBSURF'); d.levels = 0; d.render_levels = 1
        for n, (S, w, mt) in f.strands.items():
            cu = bpy.data.hair_curves.new(n); cnt = np.concatenate([np.full(len(q), q.shape[1]) for q in S]); cu.add_curves(cnt.tolist()); P = np.concatenate([q.reshape(-1, 3) for q in S]) * .01; cu.points.foreach_set('position', P.astype(np.float32).ravel()); u = np.concatenate([np.tile(np.linspace(0, 1, q.shape[1]), len(q)) for q in S]); ra = np.repeat(w, cnt) * .01 * .5 * (1 - .75 * u ** 2.2) * 1.25; cu.points.foreach_set('radius', ra.astype(np.float32)); cu.materials.append(m[mt]); o = bpy.data.objects.new(n, cu); bpy.context.scene.collection.objects.link(o); s.objects.append(o)
        Q, N, T = f.rings
        if f.hang: q, n, t = f.hang; p0 = f.carry(q); p1, p2 = f.carry(q + t * .01), f.carry(q + n * .01); t = unit(p1 - p0); n = p2 - p0; n = unit(n - (n * t).sum(1, keepdims=True) * t); Q, N, T = np.vstack([Q, p0]), np.vstack([N, n]), np.vstack([T, t])
        B = np.cross(N, T); e = .5; V = (Q[:, None] + (T[:, None] * V3(-1, 1, 1, -1)[None, :, None] + B[:, None] * V3(-1, -1, 1, 1)[None, :, None]) * e).reshape(-1, 3) * .01 if False else (np.stack([Q - T * e - B * e, Q + T * e - B * e, Q + T * e + B * e, Q - T * e + B * e], 1)).reshape(-1, 3) * .01; bed = flat_mesh('mail_places', V, np.arange(len(V)).reshape(-1, 4), m['iron']); bed.instance_type = 'FACES'; bed.use_instance_faces_scale = True; bed.instance_faces_scale = 100.; bed.show_instancer_for_render = False
        a = np.linspace(0, 2 * np.pi, 20 if detail > 1 else 12, endpoint=False); v, g, _ = sweep(np.stack([.0047 * np.cos(a), .0047 * np.sin(a), 0 * a], 1), (0, 0, 1), lambda s_, b: (.00062 * np.cos(b), .00095 * np.sin(b)), 8 if detail > 1 else 6, True); r = flat_mesh('mail_ring', v, g, m['iron']); r.parent = bed; s.objects.append(bed); s.ring = r
        for o in s.objects: o.matrix_world = Matrix(M.tolist())


# ------------------------------------------------------------------ pictures
def studio(light, W, H, samples, az, at=(.03, 0, 1.60), dist=1.32, lens=85, el=-3):
    import bpy; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = not os.environ.get('RAW'); s.cycles.use_auto_tile = True; s.cycles.tile_size = 256; s.cycles.max_bounces = 10; s.cycles.transparent_max_bounces = 24; s.render.resolution_x, s.render.resolution_y = W, H; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; bg = next(k for k in t.nodes if k.type == 'BACKGROUND'); co = t.nodes.new('ShaderNodeTexCoord'); se = t.nodes.new('ShaderNodeSeparateXYZ'); ra = t.nodes.new('ShaderNodeValToRGB'); t.links.new(co.outputs[0], se.inputs[0]); t.links.new(se.outputs[2], ra.inputs[0]); t.links.new(ra.outputs[0], bg.inputs[0]); e = ra.color_ramp.elements; e[0].position, e[0].color = 0., (*lin(light['low']), 1); e[1].position, e[1].color = .7, (*lin(light['high']), 1); bg.inputs[1].default_value = light['fill']
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; a, e = R(az), R(el); t = Vector(at); c.location = t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.sensor_fit = 'VERTICAL'; c.data.sensor_height = 36; c.data.clip_start = .01; c.data.dof.use_dof = True; c.data.dof.focus_distance = dist - .09; c.data.dof.aperture_fstop = 5.6
    for a, e, p, col, *soft in light['suns']: l = bpy.data.lights.new('sun', 'SUN'); l.energy = p; l.angle = R(soft[0] if soft else 1.4); l.color = tuple(lin(col)); o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); a, e = R(a), R(e); o.rotation_euler = Vector((-math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), -math.sin(e))).to_track_quat('-Z', 'Y').to_euler()
    return s
LIGHTS = dict(cover=dict(az=-46, suns=[(25, 15, 5.0, '#ffc68e'), (-88, 38, 1.5, '#ffeedd', 28)], low='#a08c78', high='#7a90b4', fill=.42), dawn=dict(az=-46, suns=[(25, 14, 5.2, '#ffc98a')], low='#b9a08a', high='#7f98bd', fill=.62), side=dict(az=-20, suns=[(62, 28, 4.6, '#ffd9ac')], low='#8d7a69', high='#8ea3c0', fill=.45), front=dict(az=-28, suns=[(-62, 34, 4.0, '#ffe3c0')], low='#a8937c', high='#93a8c6', fill=.6))
def test(out, who, light):
    import bpy
    t = time.time(); W = int(os.environ.get('W', 1000)); L = LIGHTS[light]; s = studio(L, W, W * 5 // 4, int(os.environ.get('SAMPLES', 300)), float(os.environ.get('AZ', L['az'])), dist=float(os.environ.get('DIST', 1.32)), at=(.05, 0, float(os.environ.get('Z', 1.60)))); b = Bust(who, turn=-12, gaze=(1, -.05, -.04), detail=int(os.environ.get('DETAIL', 2))); print('built', round(time.time() - t), 's', flush=True); os.makedirs(out, exist_ok=True); s.render.filepath = os.path.join(os.path.abspath(out), '%s_%s%s.png' % (who, light, os.environ.get('TAG', ''))); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(tuple(q for q in os.environ.get('LESS', '').split(',') if q))]; os.environ.get('DRY') and sys.exit(print('END dry')); bpy.ops.render.render(write_still=True); print('END', round(time.time() - t), 's')
COLOR = dict(skin=(.75, .5, .36), eye=(.8, .8, .78), corner=(.7, .3, .25), turban=(.62, .12, .12), gold=(.8, .55, .2), pearl=(.9, .87, .8), coat=(.85, .82, .75), under=(.35, .35, .38), leather=(.45, .27, .12), steel=(.6, .62, .65), sash=(.5, .08, .14), strap=(.5, .08, .1), grey=(.42, .43, .45))
def clay(out, who, full=False):
    from PIL import Image
    t = time.time()
    if full:
        f = Figure(who, turn=-12, detail=1); P = [(V, F, V3(*COLOR[m])) for V, F, m, _ in f.solid.values() if m != 'clear']; I = [sketch(P, a, e, 700, w, m_) for a, e, w, m_ in ((-56, -3, 92, (4, 0, 134)), (0, 0, 92, (4, 0, 134)), (-46, 0, 34, (4, 0, 165)))]; b = I[2]; r = V3(-math.sin(R(-46)), math.cos(R(-46)), 0)
        for S, w, m in f.strands.values():
            for q in S:
                for k in np.linspace(0, 1, 12): i = k * (q.shape[1] - 1); j = min(int(i), q.shape[1] - 2); p = q[:, j] + (q[:, j + 1] - q[:, j]) * (i - j) - V3(4, 0, 165); fr = (p @ V3(math.cos(R(-46)), math.sin(R(-46)), 0)) > -1.; x = (p @ r / 34 * 700 + 280).astype(int); y = (350 - p[:, 2] / 34 * 700).astype(int); ok = fr & (x >= 0) & (x < 560) & (y >= 0) & (y < 700); b[y[ok], x[ok]] = b[y[ok], x[ok]] * .55 + 12
        print('rings', len(f.rings[0]), 'strands', {k: sum(len(q) for q in S) for k, (S, _, _) in f.strands.items()})
    else:
        V, F = head(PEOPLE[who], float(os.environ.get('CELL', .13))).mesh(); N = normals(V, F); F = F if (N * V).sum() > 0 else F[:, ::-1]; P = [(V, F, V3(.75, .55, .43))]
        for sd in (1, -1): P.append((*ball(side(EYE, sd), BALL), V3(.8, .8, .78))); P.append((*ball(side(EYE, sd) + V3(BALL - .32, 0, 0), .52, 16), V3(.12, .06, .03)))
        I = [sketch(P, a, e) for a, e in ((0, 0), (-35, -6), (-90, 0))]
    Image.fromarray(np.concatenate(I, 1)).save(out); print('drawn', round(time.time() - t, 1), 's')


if __name__ == '__main__':
    A = sys.argv[1:]; who = A[2] if len(A) > 2 else 'pratap'
    if A[0] == 'clay': clay(A[1], who)
    if A[0] == 'body': clay(A[1], who, True)
    if A[0] == 'test': test(A[1], who, A[3])
