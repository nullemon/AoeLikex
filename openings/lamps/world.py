"""The place: a round outwork where the watchman stands, the long wall over the ridge, the hill with the great fort, the host in the valley, and every lamp with the moment at which it is lit.
    python3 world.py   -> world.npz
The light of the far lamps is worked out here once for every point of stone (how much, and when); so hundreds of lamps cost nothing and make no grain."""
import numpy as np, math, sys, os
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline, PchipInterpolator
from opening_elephant import nets, speck, smin, cone, egg, V3, R, move, rot
from opening_people import lin3, closed
F32 = np.float32; OUT = {}
def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def noisy(x, y, s, seed=0, oct=4):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); p = np.stack([x.ravel() / s + 17.3 * seed, y.ravel() / s - 9.1 * seed, np.full(x.size, seed * 3.7)], 1); o = np.zeros(x.size); a = .5
    for _ in range(oct): o += a * (speck(p, 1.) * 2 - 1); p = p * 2.03 + 5.1; a *= .55
    return o.reshape(x.shape)
STONE = [lin3(c) for c in ('#8a7060', '#96785f', '#7c6658', '#a08468', '#84705f')]
FLOOR = -30.                                                   # the valley
HILL, TURN = V3(304., 30., FLOOR), R(-78.)
# ------------------------------------------------------------------ the way of the wall
WAY = np.array([(4.1, -1.2), (16, -7), (36, -20), (66, -35), (100, -45), (136, -43), (170, -31), (198, -13), (216, 3)], float); _q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(WAY, axis=0), axis=1))]; _c = CubicSpline(_q, WAY); _s = np.linspace(0, _q[-1], 1200); _p = _c(_s); ARC = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_p, axis=0), axis=1))]; LONG = ARC[-1]
way = lambda s: np.stack([np.interp(s, ARC, _p[:, k]) for k in (0, 1)], -1)
def across(s): d = way(np.asarray(s) + .5) - way(np.asarray(s) - .5); d = d / np.linalg.norm(d, axis=-1, keepdims=True); return np.stack([-d[..., 1], d[..., 0]], -1)
TOPZ = PchipInterpolator(np.array([0, 12, 45, 90, 135, 185, 230, 270, 330, 400]) * LONG / 330, [-.9, -1.6, -5.2, -8.5, -9.2, -6.0, 1.5, 11., 24., 26.])      # the walk on top of the wall
def native(x, y): c, s = math.cos(TURN), math.sin(TURN); X, Y = np.asarray(x) - HILL[0], np.asarray(y) - HILL[1]; return X * c + Y * s, -X * s + Y * c
def mount(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.hypot(x / 1.12, y / .95) / 175.; a = np.arctan2(y, x); c = .47 + .030 * np.sin(3 * a + 1.) + .022 * np.sin(7 * a + 2.) + .012 * np.sin(17 * a); return (39 + 5 * noisy(x, y, 48, 8)) * sm(1.25, .52, q) ** 1.15 + 25 * sm(c + .045, c, q) + 1.4 * noisy(x, y, 17, 23) * sm(1.1, .9, q) * sm(c, c + .08, q)
_t = cKDTree(_p[::4]); _ts = ARC[::4]
def land(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d, i = _t.query(np.stack([x.ravel(), y.ravel()], 1)); d, s = d.reshape(x.shape), _ts[i].reshape(x.shape); rz = TOPZ(s) - 5.5 - 1.2 * np.maximum(d - 2.5, 0) ** .92 * .62 + 1.6 * noisy(x, y, 9, 4) * sm(3, 12, d); v = FLOOR + 1.6 * noisy(x, y, 60, 2, 3) + .25 * noisy(x, y, 7, 3); o = np.hypot(x, y); b = -5.5 - .75 * np.maximum(o - 5.5, 0) + 1.6 * noisy(x, y, 9, 4) * sm(6, 14, o)
    h = FLOOR + mount(*native(x, y)) + gully(x, y, d); m = lambda a, b, k=3.: -smin(-a, -b, k); return m(m(m(v, rz), b), h, 4.) + 80 * sm(700, 2600, np.hypot(x, y)) * (.35 + .9 * np.abs(noisy(x, y, 600, 12, 5)))

COLUMN = CubicSpline(np.arange(8), np.array([(92, 74), (112, 58), (124, 34), (136, 12), (156, 20), (172, 44), (192, 52), (214, 38)], float))(np.linspace(0, 7, 400))      # the way up to the gate
_e = lambda *q: np.concatenate([np.linspace(a, b, 60) for a, b in zip(q[:-1], q[1:])]); PATHS = cKDTree(np.concatenate([COLUMN, _e((40, 2), (56, 24), (66, 22), (84, 45), (92, 74)), _e((66, 22), (84, 18), (110, 18), (136, 12)), _e((84, 45), (70, 70), (60, 100)), _e((92, 74), (120, 92), (165, 98), (230, 118))]))
def trod(x, y): x, y = np.asarray(x, float), np.asarray(y, float); q = np.stack([x.ravel(), y.ravel()], 1); q = q + np.stack([noisy(q[:, 0], q[:, 1], 11, 41), noisy(q[:, 0], q[:, 1], 11, 42)], 1) * 2.4; return PATHS.query(q)[0].reshape(x.shape)
def gully(x, y, d):
    X, Y = native(x, y); q = np.hypot(X / 1.12, Y / .95) / 175.; a = np.arctan2(Y, X); n = noisy(a * 60 + 2.2 * noisy(x, y, 30, 52), q * 14, 5.5, 51, 3); return -(3.4 * (1 - np.clip(np.abs(n) * 3.2, 0, 1)) ** 2 - .9 * noisy(x, y, 6, 53)) * sm(.52, .62, q) * sm(1.18, .95, q) * sm(7, 18, d)
L = []                                                          # lamps: x, y, z, size (m), strength, moment, kind (0 basket on the wall, 1 lamp of the fort, 2 torch of the host, 3 camp fire)
def lamp(p, size, power, t, kind): L.append((*p, size, power, t, kind))
def mesh(name, V, F, c, **k): n = len(V); OUT.update({name + '_V': np.asarray(V, F32), name + '_F': np.asarray(F, np.int32), name + '_c': np.clip(np.broadcast_to(np.asarray(c, F32), (n, 3)), 0, 1).astype(np.float16), **{name + '_' + q: v for q, v in k.items()}}); print(name, n, flush=True)
def quads(ny, nx, k=0): i = np.arange(ny * nx).reshape(ny, nx) + k; return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
def tone(n, seed): g = np.random.RandomState(seed); return np.array(STONE)[g.randint(5, size=n)] * g.uniform(.75, 1.2, (n, 1))

def _merlons():
    c = []
    for s0, s1 in ((0., 46.), (46., LONG)): n = int(round((s1 - s0) / 1.62)); per = (s1 - s0) / n; c.append(s0 + (np.arange(n) + .5) * per)
    return np.concatenate(c)
def _torches():
    M = _merlons(); g = np.random.RandomState(3); s = 9.; o = []
    while s < LONG - 3: o.append(M[np.abs(M - s).argmin()]); s += (7.2 if s < 60 else 5.6) * g.uniform(.93, 1.07)
    return np.array(o)
def wall():
    """One battlement as a distance field, laid along the way again and again, bent with it; below it the plain face."""
    PER, HALF = 1.62, 2.1
    def unit_(cell):
        ns = max(int(round(PER / cell)), 8); cs = PER / ns; ax = [np.arange(-3, ns + 4) * cs, np.arange(-HALF - .5, HALF + .5, cell), np.arange(-1.6, 2.4, cell)]; S, Yv, Z = np.meshgrid(*ax, indexing='ij', sparse=True); u = np.abs((S / PER) % 1 - .5) * PER; a = np.abs(Yv)
        body = np.maximum(a - HALF, Z); par = np.maximum(np.abs(a - HALF + .30) - .30, np.maximum(-Z - .3, Z - .72)); band = np.maximum(np.abs(a - HALF - .02) - .10, np.abs(Z + .15) - .09); w = .56 * (1 - np.clip((Z - 1.16) / .72, 0, 1) ** 1.7); mer = np.maximum(np.maximum(np.abs(a - HALF + .30) - .27, u - w), np.maximum(.6 - Z, Z - 1.88)); slot = np.maximum(u - .07, np.abs(Z - 1.05) - .28); mer = np.maximum(mer, -slot)
        f = np.minimum(np.minimum(body, par), np.minimum(band, mer)); f = np.broadcast_to(f, [len(q) for q in ax]).astype(F32).copy(); V, F = nets(closed(f), np.array([q[0] for q in ax]), 1.); lo = np.array([q[0] for q in ax]); V = lo + (V - lo) * [cs, cell, cell]; return V, F
    for name, s0, s1, cell in (('wallnear', 0., 46., .055), ('wallfar', 46., LONG, .16)):
        V, F = unit_(cell); n = int(round((s1 - s0) / PER)); per = (s1 - s0) / n; g = np.random.RandomState(4); VV, FF, AT = [], [], []; k = 0
        for j in range(n):
            if g.rand() < .05 and np.abs(_torches() - (s0 + (j + .5) * per)).min() > .1: q = V * 1; hi = (q[:, 2] > .9); q[hi, 2] = .9 + (q[hi, 2] - .9) * g.uniform(.1, .5)      # broken merlon
            else: q = V
            s = s0 + (j + q[:, 0] / PER) * per; p, a = way(s), across(s); v = q[:, 1:2]; w = np.c_[p + a * v, TOPZ(s) + q[:, 2]]; VV.append(w + .035 * (np.stack([speck(w + 9 * i, 1.7) for i in range(3)], 1) - .5) + .030 * (np.stack([speck(w + 9 * i + 5, 4.6) for i in range(3)], 1) - .5) * (q[:, 2:] > .3)); FF.append(F + k); AT.append(np.stack([s + .35 * np.floor(q[:, 2] / .27 + 50) , q[:, 2], q[:, 1]], 1)); k += len(V)
        VV = np.concatenate(VV); mesh(name, VV, np.concatenate(FF), np.array(STONE)[3] * (.62 + .62 * speck(VV, .9) * (.6 + .8 * speck(VV, .13)))[:, None], at=np.concatenate(AT).astype(F32))
    s = np.r_[np.arange(0, 60, .45), np.arange(60, LONG, 1.2)]; z = np.linspace(0, 1, 13)
    for nm, sd in (('faceL', 1), ('faceR', -1)): S, Z = np.meshgrid(s, z, indexing='ij'); p, a = way(S), across(S); w = np.concatenate([p + sd * a * (2.1 + .9 * Z ** 1.3)[..., None], (TOPZ(S) - 1.45 - 9.5 * Z)[..., None]], -1); V = w.reshape(-1, 3); F = quads(*S.shape); mesh(nm, V, F[:, ::-1] if sd > 0 else F, np.array(STONE)[3] * (.55 + .75 * speck(V, .8) * (.6 + .8 * speck(V, .1)))[:, None], at=np.stack([S, -1.45 - 9.5 * Z, 0 * S], -1).reshape(-1, 3).astype(F32))
    g = np.random.RandomState(3); s = 9.; i = 0; lamp((5.15 * math.cos(R(21.7)), 5.15 * math.sin(R(21.7)), 2.22), .62, 1., 1.24, 0)
    for i, s in enumerate(_torches()): sd = 1 if i % 2 == 0 else -1; a = across(s); p = way(s) + sd * a * 1.80; lamp((*p, float(TOPZ(s)) + 2.35), .62, 1., 1.06 + 2.80 * (s / LONG) ** .60, 0)

def wear(X, Y, Z, s, k):
    """Where weather and hands have taken stone away: 0 to 1."""
    P = np.stack(np.broadcast_arrays(X, Y, Z), -1); o = np.empty(P.shape[:3], F32)
    for i in range(len(P)): o[i] = np.clip((speck(P[i].reshape(-1, 3).astype(float) + 40, s).reshape(P.shape[1:3]) - k) / (1 - k), 0, 1)
    return o
def bastion():
    """The outwork: a round floor of worn slabs, a parapet with battlements, open towards the wall."""
    c = .042; ax = [np.arange(-6.2, 6.2, c, F32), np.arange(-6.2, 6.2, c, F32), np.arange(-1.9, 2.0, c, F32)]; X, Y, Z = np.meshgrid(*ax, indexing='ij', sparse=True); r = np.hypot(X, Y); a = np.arctan2(Y, X); m = lambda *q: np.maximum.reduce(np.broadcast_arrays(*q)); n = 23; u = np.abs((a / (2 * math.pi) * n) % 1 - .5) * 2 * math.pi * 5.1 / n; gate = np.abs((a - math.atan2(-1.3, 4.1) + math.pi) % (2 * math.pi) - math.pi) * 5.
    f = m(np.abs(r - 5.15) - .27, Z - .74, -Z - .2); f = np.minimum(f, m(np.abs(r - 5.15) - .325, np.abs(Z - .69) - .055)); w = .52 * (1 - np.clip((Z - 1.18) / .74, 0, 1) ** 1.7); mer = np.maximum(m(np.abs(r - 5.15) - .205, u - w, .6 - Z, Z - 1.92), -m(u - .07, np.abs(Z - 1.06) - .28)); a_ = (a + R(6)) % (2 * math.pi) - R(6); low = np.maximum(-(a_ - R(-6)) * 5., (a_ - R(214)) * 5.); f = np.maximum(np.minimum(f, mer), -np.maximum(low, .34 + .05 * np.sin(a * 9) - Z)); f = np.maximum(f, 1.5 - gate); q_ = R(21.7); al, ac = np.abs(X * math.cos(q_) + Y * math.sin(q_) - 5.15), np.abs(-X * math.sin(q_) + Y * math.cos(q_)); f = np.minimum.reduce(np.broadcast_arrays(f, m(al - .31, ac - .31, Z - 1.62, -Z - .2), m(al - .40, ac - .40, np.abs(Z - 1.68) - .075), m(al - .37, ac - .37, np.abs(Z - .36) - .10))); f = np.minimum(f, m(r - 5.5, -Z - 1.9, Z + .10)); f = np.minimum(f, m(np.abs(r - 5.5) - .12, np.abs(Z + .15) - .10)); f = f + (.050 * wear(X, Y, Z, 2.7, .56) + .022 * wear(X, Y, Z, 7.5, .60)).astype(F32); V, F = nets(closed(f), np.array([q[0] for q in ax]), c); V = V + .022 * (np.stack([speck(V + 9 * i, 2.1) for i in range(3)], 1) - .5) + .008 * (np.stack([speck(V + 9 * i, 9.) for i in range(3)], 1) - .5); mesh('bastion', V, F, np.array(STONE)[3] * (.70 + .5 * speck(V, 1.1))[:, None], at=np.stack([np.arctan2(V[:, 1], V[:, 0]) * 5.2, V[:, 2], np.hypot(V[:, 0], V[:, 1])], 1).astype(F32))
    a = np.linspace(0, 2 * math.pi, 145); z = np.linspace(0, 1, 9); A, Q = np.meshgrid(a, z, indexing='ij'); rr = 5.5 + 1.3 * Q; mesh('drum', np.stack([rr * np.cos(A), rr * np.sin(A), -1.7 - 8 * Q], -1).reshape(-1, 3), quads(*A.shape), np.array(STONE)[3] * .8, at=np.stack([A * 5.6, -1.7 - 8 * Q, 0 * A], -1).reshape(-1, 3).astype(F32))
    # the floor, slab by slab
    x = np.arange(-5.0, 5.0, .019); X, Y = np.meshgrid(x, x, indexing='ij'); g = np.random.RandomState(8); row = Y / .70 + .17 * noisy(X, Y, 1.5, 3) + .05 * np.sin(1.7 * X + 2); k = np.floor(row).astype(int); wd = g.uniform(.42, 1.25, 64)[k & 63]; col = (X + 30) / wd + g.rand(64)[k & 63] + .13 * noisy(X, Y, 1.1, 5); j = np.floor(col).astype(int); d = np.minimum(np.minimum(row - k, k + 1 - row) * .70, np.minimum(col - j, j + 1 - col) * wd) - .020 * np.clip(noisy(X, Y, .13, 61, 3) * 2.2, 0, 1); H = g.rand(64, 256, 3); q = H[k & 63, j & 255]; top = 1 - np.exp(-np.maximum(d - .008, 0) / .013); mid, big = noisy(X, Y, .30, 6, 4), noisy(X, Y, 1.8, 5, 3); z = -.045 + .040 * top + .024 * (q[..., 2] - .5) + .014 * mid + .016 * big + .034 * ((q[..., 0] - .5) * (row - k - .5) + (q[..., 1] - .5) * (col - j - .5)); cc = np.array(STONE)[(q[..., 0] * 4.999).astype(int)] * (.70 + .45 * q[..., 1:2]) * (.58 + .42 * top[..., None]) * (1 + .45 * mid[..., None]) * (.8 + .5 * sm(-.3, .5, big))[..., None]
    keep = X ** 2 + Y ** 2 < 5.05 ** 2; V = np.stack([X, Y, z], -1).reshape(-1, 3); F = quads(*X.shape); F = F[keep.ravel()[F].all(1)][:, ::-1]; u, F = np.unique(F, return_inverse=True); mesh('floor', V[u], F.reshape(-1, 4), cc.reshape(-1, 3)[u])

def ground():
    r = np.r_[np.geomspace(5., 45., 130)[:-1], np.geomspace(45., 330., 560)[:-1], np.geomspace(330., 5200., 150)]; a = np.linspace(R(-62), R(62), 760); A, R_ = np.meshgrid(a, r, indexing='ij'); X, Y = -14 + R_ * np.cos(A), R_ * np.sin(A); Z = land(X, Y); g = noisy(X, Y, 14, 21); g2 = noisy(X, Y, 3., 22); c = lin3('#6b5a42') * (1 - sm(-.1, .3, g))[..., None] + lin3('#4c4a2c') * sm(-.1, .3, g)[..., None]; X_, Y_ = native(X, Y); e = 1.; sl = np.hypot(np.gradient(Z, axis=1) / (np.gradient(R_, axis=1) + 1e-9), np.gradient(Z, axis=0) / (R_ * (a[1] - a[0]))); rock = (sm(.55, .95, sl + .5 * noisy(X, Y, 5, 55)) * .85)[..., None]; c = c * (1 - rock) + lin3('#7d6a5a') * rock; tr = (sm(1.9, .7, trod(X, Y)) * .8)[..., None]; c = c * (1 - tr) + lin3('#a58c68') * tr; mesh('land', np.stack([X, Y, Z], -1).reshape(-1, 3), quads(*X.shape), (c * (.8 + .7 * g2[..., None])).reshape(-1, 3))

def N0(V): N = np.cross(V[:, 1] - V[:, 0], V[:, 3] - V[:, 0]); return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
def fronts(V, C, N, mi):
    """What gives the palaces depth: balconies with little curved roofs, arched windows in stone frames, eaves over them; set into the blank panels of the fronts that we see."""
    g = np.random.RandomState(21); out = []; e = lambda i, j: np.linalg.norm(V[:, i] - V[:, j], axis=1); w, h = e(0, 1), e(1, 2); on = np.nonzero((mi == 0) & (np.abs(N[:, 2]) < .2) & (N[:, 0] < -.30) & (w > 1.7) & (w < 5) & (h > 2.6) & (h < 6))[0]; DARK = lin3('#150e0a')
    taken = V[(mi == 2) | (mi == 3) | (mi == 4) | (mi == 7)].mean(1); T = cKDTree(taken)
    for i in on:
        p = V[i].mean(0); n = N[i]; z = V3(0, 0, 1); u = np.cross(z, n); u /= np.linalg.norm(u); n = np.cross(u, z); W_, H_ = w[i], h[i]; col = C[i].mean(0) * g.uniform(.95, 1.12); trim = np.clip(col * 1.22, 0, 1); vs, fs, cs = [], [], []; k = 0; glow = []
        if T.query(p + n * .1)[0] < .75: continue
        def quad(P, c): nonlocal k; vs.append(np.array(P)); fs.append(np.arange(4)[None] + k); cs.append(np.repeat(np.asarray(c)[None], 4, 0)); k += 4
        def box(a0, a1, b0, b1, z0, z1, c, slope=0.):      # a: along the wall, b: out of it, z: up from the middle of the panel
            q = lambda a, b, zz: p + u * a + n * b + z * (zz - slope * (b - b0)); X = [q(a, b, zz) for zz in (z0, z1) for b in (b0, b1) for a in (a0, a1)]
            for f in ((2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4), (4, 6, 7, 5), (0, 1, 3, 2)): quad([X[j] for j in f], c)
        def arch(wd, lo, hi, b, c, ring=None):      # the opening with its cusped arch, and round it a raised frame
            a = np.linspace(0, math.pi, 13); x, y = wd * np.cos(a), hi - wd + wd * 1.15 * np.sin(a) ** .8 * (1 + .06 * np.abs(np.sin(3 * a)))
            for j in range(12): quad([p + u * x[j] + n * b + z * lo, p + u * x[j] + n * b + z * y[j], p + u * x[j + 1] + n * b + z * y[j + 1], p + u * x[j + 1] + n * b + z * lo], c)
            if ring is not None:
                x2, y2 = x * 1.22, hi - wd + (y - hi + wd) * 1.18
                for j in range(12): A, B, D_, E = (p + u * q[0] + z * q[1] for q in ((x[j], y[j]), (x[j + 1], y[j + 1]), (x2[j + 1], y2[j + 1]), (x2[j], y2[j]))); r = n * (b + .17); quad([A + r, E + r, D_ + r, B + r], ring); quad([A + n * b, A + r, B + r, B + n * b], ring * .7); quad([E + r, E + n * b, D_ + n * b, D_ + r], ring)
                for sd in (-1, 1): box(min(sd * wd, sd * wd * 1.22), max(sd * wd, sd * wd * 1.22), b, b + .17, lo, hi - wd, ring)
        lit_ = g.rand() < .55; pane = lin3('#ffb45a') * g.uniform(.35, .9) if lit_ else DARK
        def opening(*a): 
            nonlocal vs, fs, cs, k
            if not lit_: arch(*a[:4], DARK, a[4]); return
            keep_ = vs, fs, cs, k; vs, fs, cs, k = [], [], [], 0; arch(*a[:4], pane); glow.append((np.concatenate(vs), np.concatenate(fs), np.concatenate(cs))); vs, fs, cs, k = keep_; m = a[4]; arch(a[0], a[1], a[2], a[3] - .02, DARK, m)
        if g.rand() < .50 and W_ > 2.1:      # a balcony on brackets under a small curved roof
            a, d, lo, hi = min(.40 * W_, 1.15), .85, -.32 * H_, .20 * H_; opening(a * .55, lo + .75, hi - .12, .04, trim); box(-a, a, 0, d, lo - .16, lo, trim); box(-a, a, d - .10, d, lo, lo + .72, col)
            for sd in (-1, 1): box(sd * a - .05 - .05 * sd, sd * a + .05 - .05 * sd, 0, d, lo, lo + .72, col); box(sd * (a - .07) - .07, sd * (a - .07) + .07, d - .16, d - .02, lo + .7, hi, trim)
            for x in (-.62 * a, 0, .62 * a):
                for j, q in enumerate((.72, .48, .26)): box(x - .08, x + .08, 0, d * q, lo - .16 - .2 * (j + 1), lo - .16 - .2 * j, trim * .9)
            box(-a - .28, a + .28, 0, d + .38, hi, hi + .09, trim, .22); t = np.linspace(0, math.pi / 2, 7); aa = np.linspace(-math.pi / 2, math.pi / 2, 11); R0 = lambda i_, j_: p + u * (a * .96 * math.cos(t[i_]) * math.sin(aa[j_])) + n * (d * .92 * math.cos(t[i_]) * max(math.cos(aa[j_]), 0)) + z * (hi + .05 + a * .62 * math.sin(t[i_]))
            for x in range(6):
                for y in range(10): quad([R0(x, y), R0(x, y + 1), R0(x + 1, y + 1), R0(x + 1, y)], trim * .95)
        else:      # one or two arched windows under one eave
            q = 2 if W_ > 2.3 and g.rand() < .6 else 1; hw = min(.36, W_ * .15) if q == 2 else min(.52, W_ * .22); p0 = p
            for sd in ((-1, 1) if q == 2 else (0,)): p = p0 + u * sd * W_ * .22; opening(hw, -.24 * H_, .20 * H_, .03, trim)
            p = p0; box(-.42 * W_, .42 * W_, 0, .62, .27 * H_, .27 * H_ + .09, trim, .25); box(-.42 * W_, .42 * W_, 0, .20, -.24 * H_ - .14, -.24 * H_, trim)
        out.append((np.concatenate(vs), np.concatenate(fs), np.concatenate(cs), 0)); out += [(a, b, c, 4) for a, b, c in glow]
    # open kiosks with small domes on the corners of the flat roofs that look towards us
    KT = cKDTree(np.concatenate([V.reshape(-1, 3), V.mean(1)])); KP = []; area = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 3] - V[:, 0]), axis=1); nk = 0
    for i in np.nonzero((mi == 8) & (N[:, 2] > .9) & (area > 45))[0]:
        c0 = V[i].mean(0); r = g.uniform(1.15, 1.45)
        for q in V[i][np.argsort(V[i][:, 0])[:2]]:
            d = c0 - q; d[2] = 0; p = q + d / np.linalg.norm(d) * (r * 1.9)
            if KT.query(p + V3(0, 0, 2.6))[0] < 1.9 or any(np.linalg.norm(p - o) < 7. for o in KP): continue
            KP.append(p); col = C[mi == 0].mean((0, 1)) * g.uniform(1., 1.25); vs, fs, cs, k = [], [], [], 0
            def ring(prof, seg, c, sq=0.):
                nonlocal k; a = np.linspace(0, 2 * math.pi, seg + 1) + .3; P = np.array([[p + V3(rr * math.cos(x), rr * math.sin(x), zz) for x in a] for rr, zz in prof]).reshape(-1, 3); f = quads(len(prof), seg + 1)[:, ::-1]; vs.append(P); fs.append(f + k); cs.append(np.repeat(np.clip(c, 0, 1)[None], len(P), 0)); k += len(P)
            ring([(r * 1.15, 0.), (r * 1.15, .55), (.01, .55)], 8, col); p0 = p
            for x in np.arange(8) * math.pi / 4 + .3: p = p0 + V3(r * .92 * math.cos(x), r * .92 * math.sin(x), .5); ring([(.11, 0.), (.09, 1.75)], 5, col * 1.1)
            p = p0; ring([(r * .9, 2.2), (r * 1.42, 2.12), (r * 1.42, 2.22), (r, 2.42)], 16, col * 1.1); t = np.linspace(0, math.pi / 2, 9); ring([(r * .98 * math.cos(x) ** .8 if x < 1.57 else .02, 2.42 + r * .95 * math.sin(x)) for x in t] + [(.05, 2.5 + r * 1.2), (.01, 2.5 + r * 1.35)], 16, col * 1.05); out.append((np.concatenate(vs), np.concatenate(fs), np.concatenate(cs), 0)); nk += 1
    print('kiosks', nk); print('fronts', len(on), 'panels,', sum(len(q[0]) for q in out), 'points', flush=True); return out
def fort():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'greatfort.blend')) as (a, b): b.objects = a.objects
    c, s = math.cos(TURN), math.sin(TURN); Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    for o in b.objects:
        me = o.data; n = len(me.vertices); V = np.empty(3 * n, F32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float); q = np.empty(4 * n, F32); me.attributes['col'].data.foreach_get('color', q); col = q.reshape(-1, 4)[:, :3]; V = V @ Rz.T + HILL
        if o.name.startswith('surface'):
            k = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', k); st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', st); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); F = []
            for m in range(3, st.max() + 1): p = ls[st == m]; F += [np.stack([k[p], k[p + i], k[p + i + 1], k[p + i + 1]], 1) for i in range(1, m - 1)]
            mesh('cliff', V, np.concatenate(F)[:, :3], col); continue
        mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); V = V.reshape(-1, 4, 3); C = col.reshape(-1, 4, 3); e = lambda i, j: np.linalg.norm(V[:, i] - V[:, j], axis=1); nu = np.clip(np.ceil(np.maximum(e(0, 1), e(2, 3)) / 1.1), 1, 24).astype(int); nv = np.clip(np.ceil(np.maximum(e(1, 2), e(3, 0)) / 1.1), 1, 24).astype(int); VV, FF, CC, MM = [], [], [], []; k = 0
        for key in np.unique(nu * 100 + nv):
            i = np.nonzero(nu * 100 + nv == key)[0]; a_, b_ = divmod(int(key), 100); u, v = np.meshgrid(np.linspace(0, 1, a_ + 1), np.linspace(0, 1, b_ + 1), indexing='ij'); w = np.stack([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v], -1).reshape(-1, 4); P = np.einsum('pk,nkc->npc', w, V[i]); q = np.einsum('pk,nkc->npc', w, C[i]); f = quads(a_ + 1, b_ + 1)[:, ::-1]; VV.append(P.reshape(-1, 3)); CC.append(q.reshape(-1, 3)); FF.append((f[None] + (np.arange(len(i)) * len(w))[:, None, None]).reshape(-1, 4) + k); MM.append(np.repeat(mi[i], len(w))); k += P.shape[0] * P.shape[1]
        for v_, f_, c_, m_ in fronts(V, C, N0(V), mi): VV.append(v_); FF.append(f_ + k); CC.append(c_); MM.append(np.full(len(v_), m_)); k += len(v_)
        VV, FF, CC, MM = map(np.concatenate, (VV, FF, CC, MM)); wf = (MM == 4)[FF[:, 0]]
        for nm, on in (('fort', ~wf), ('windows', wf)): u, f = np.unique(FF[on], return_inverse=True); mesh(nm, VV[u], f.reshape(-1, 4), CC[u])
        # lamps of the fort: baskets along the crown of the walls and towers, small lamps on the terraces and stairs of the palace
        ctr = V.mean(1); N = np.cross(V[:, 1] - V[:, 0], V[:, 3] - V[:, 0]); area = np.linalg.norm(N, axis=1); N /= area[:, None] + 1e-9; g = np.random.RandomState(6); X_, Y_ = native(ctr[:, 0], ctr[:, 1]); cell = 1.; H = {}
        q = (mi == 1); kx, ky = np.floor(ctr[q, 0]).astype(int), np.floor(ctr[q, 1]).astype(int)
        top = V[q][:, :, 2].max(1); P = V[q].reshape(-1, 3); an = np.arctan2(*native(P[:, 0], P[:, 1])[::-1]); rad = np.hypot(*native(P[:, 0], P[:, 1])); jx, jy = native(*way(LONG)); ja = math.atan2(jy, jx)
        crown = []; stoneT = cKDTree(VV)
        for a0 in np.arange(-math.pi, math.pi, .048):
            on = np.abs((an - a0 + math.pi) % (2 * math.pi) - math.pi) < .020
            if on.sum() < 8: continue
            r0 = np.quantile(rad[on], .97); z1 = P[on & (rad > r0 - 3.5), 2].max(); a1 = a0 + HILL[2] * 0; x, y = r0 * math.cos(a0), r0 * math.sin(a0); w = np.array([x, y]) @ Rz[:2, :2].T + HILL[:2]; da = abs((a0 - ja + math.pi) % (2 * math.pi) - math.pi); crown.append(((w[0], w[1], z1 + .35), 3.90 + .95 * min(da / 1.9, 1.)))
        q = np.nonzero((np.abs(N[:, 2]) < .3) & (area > 1.2) & (N @ V3(-1, 0, 0) > .35) & (mi != 4) & (mi != 1))[0]; g.shuffle(q); P = []
        for i in q:
            p = ctr[i] + N[i] * .55
            if all(np.linalg.norm((p - r) * [1, 1, 1.3]) > 5.4 for r in P): P.append(p)
        z0 = min(p[2] for p in P); jp = np.r_[way(LONG), 30.]
        for p, T_ in crown:
            if stoneT.query(p)[0] < 1.0: lamp(p, .70, 1.9, T_, 1)          # none may hang in the air beside a tower
        P = np.array([p for p in P if stoneT.query(p)[0] < .9][:330]); o = .007 * np.hypot(*(P[:, :2] - jp[:2]).T) + .034 * (P[:, 2] - z0); o = (o - o.min()) / np.ptp(o)
        for p, q in zip(P, o): lamp(p, .40, .75, 4.15 + .62 * q + .10 * g.rand(), 1)
        print('fort lamps', sum(l[6] == 1 for l in L))

def fewer(V, F, C, c):
    """The same figure with fewer points: all points of one small cube become one."""
    k = np.floor(V / c).astype(int); _, i = np.unique(k, axis=0, return_inverse=True); i = i.ravel(); n = np.bincount(i)[:, None]; m = lambda A: np.stack([np.bincount(i, A[:, j]) for j in range(3)], 1) / n; F = i[F]; F = np.concatenate([F[:, :3], F[:, [0, 2, 3]]]); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return m(V), F, m(C)
def lump(V, c):
    """Which points become one; the same for every pose of a figure."""
    _, i = np.unique(np.floor(V / c).astype(int), axis=0, return_inverse=True); i = i.ravel(); n = np.bincount(i)[:, None]; return i, lambda A: np.stack([np.bincount(i, A[:, j]) for j in range(3)], 1) / n
def faces(F, i): F = i[F]; F = np.concatenate([F[:, :3], F[:, [0, 2, 3]]]); return F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
FIRES, FOLK = [], []
def host():
    """The host below: tents in loose lanes, men round fires, in talk, on their way; and the column that climbs to the gate (it walks: film3.py)."""
    import opening_army as OA, opening_women as OW
    g = np.random.RandomState(12); D = dict(stand=[], squat=[], walk=[]); VV, FF, CC, k = [], [], [], 0
    def gather(P): F, V, C, n = [], [], [], 0; [(F.append(np.asarray(f) + sum(len(q) for q in V)), V.append(np.asarray(v)), C.append(c)) for f, v, c in P]; return np.concatenate(V), np.concatenate(F), np.concatenate(C)
    def figure(f, B, pl=None):
        st = f.static(); n = len(f.m.parts); v = f.m.mesh(B) + (f.th.at(pl) if pl else []); return gather([(a['F'], q, a['col']) for a, q in zip(st[:len(v)], v)])
    def ground(V): V = V.copy(); V[:, :2] -= np.median(V[:, :2], 0); V[:, 2] -= V[:, 2].min(); return V
    for i in range(16):      # upright: leaning on the spear, speaking with a hand, arms down, looking up at the fort
        f = OA.Foot(140 + i, 0., 0., 0., cell=.036); m = f.m; how = i % 4; hands = {-1: ((.30, -.28, 1.10), (-.5, .8, -.6))} if how in (0, 3) else {-1: ((.36, -.16, 1.12 + .1 * g.rand()), (-.5, .7, -.5))} if how == 1 else {1: ((.24, .10, 1.02), (-.4, .9, -.4)), -1: ((.24, -.08, 1.05), (-.4, .9, -.4))}
        B = OW.stand(m, g.uniform(0, 9), g.uniform(0, 5), g.normal() * 16, -14 if how == 3 else 4, hands, i); pl = None
        if how in (0, 3): f.sh = False; pl = {'spear': m.grip(B, -1, V3(.05 * g.normal(), .05 * g.normal(), 1)), 'sword': B['pelvis'] @ move(V3(.02, .175, 1.0) * m.size) @ rot('y', -18), 'shield': B['chest'] @ move(V3(-.20, .05, 1.22) * m.size) @ rot('y', -90)}
        V, F, C = figure(f, B, pl); V = ground(V); q, av = lump(V, .045); D['stand'].append((av(V), faces(F, q), av(C)))
    for i in range(12):      # down on their heels at the fire, hands to the warmth or in talk
        f = OA.Foot(170 + i, 0., 0., 0., cell=.036); m = f.m; z = m.size; r = move((-.12 * z, 0, -.70 * z)) @ rot_at((0, 0, .95 * z), 'y', g.uniform(4, 16)); B = m.spine(r, g.uniform(12, 30), g.normal() * 10, g.uniform(-6, 12), g.normal() * 22); OW.legs(m, B, {sd: V3(.02, .15 * sd * z, 0) for sd in (1, -1)}, 22.)
        for sd in (1, -1): m.hand(B, sd, V3(g.uniform(.34, .55), .12 * sd, g.uniform(.42, .72)) * z, (-.3, .9, -.2))
        V, F, C = figure(f, B); V = ground(V); q, av = lump(V, .045); D['squat'].append((av(V), faces(F, q), av(C)))
    NP = 12
    for i in range(10):      # the walk, twelve moments of one double step
        f = OA.Foot(40 + i, 0., 0., 1.15, cell=.036); P = []
        for h in range(NP):
            t = h / NP * f.T_; B, pl = f.places(t * 24.); V, F, C = figure(f, B, pl); V = V - V3(1.15 * t, 0, 0); P.append(V)
        o = np.r_[np.median(P[0][:, :2], 0), min(q[:, 2].min() for q in P)]; q, av = lump(P[0], .045); P = np.stack([av(v - o) for v in P]); F, C = faces(F, q), av(C); D['walk'].append((P, F, C)); OUT.update({'walk%d_V' % i: P.astype(F32), 'walk%d_F' % i: F.astype(np.int32), 'walk%d_c' % i: np.clip(C, 0, 1).astype(np.float16), 'walk%d_l' % i: np.float64(1.15 * f.T_)})
    print('figures', {q: len(v) for q, v in D.items()}, flush=True)
    def put(V, F, C, x, y, yaw, s=1.): nonlocal k; c, q = math.cos(yaw), math.sin(yaw); W = V * s; z = float(land(np.array([x]), np.array([y]))[0]); W = np.stack([W[:, 0] * c - W[:, 1] * q + x, W[:, 0] * q + W[:, 1] * c + y, W[:, 2] + z], 1); VV.append(W); FF.append(F + k); CC.append(C); k += len(V); return z
    def one(kind, x, y, yaw):
        V, F, C = D[kind][g.randint(len(D[kind]))]
        if kind == 'walk': V = V[g.randint(NP)]
        FOLK.append((x, y)); return put(V * [g.uniform(.94, 1.06), g.uniform(.92, 1.08), 1], F, np.clip(C * g.uniform(.6, 1.35) * (1 + .16 * g.normal(size=3)), 0, 1), x, y, yaw, g.uniform(.94, 1.05))
    when = lambda x, y: 2.15 + .0165 * math.hypot(x - 40, (y - 5) * .8) + .10 * g.rand()
    def tent(w, d, h, col, seed, kind, stripes):
        """0 a bell on one pole, 1 a round pavilion with a wall of cloth, 2 a long one with a ridge."""
        r_ = np.random.RandomState(seed); sg = r_.uniform(1.25, 1.75); na = 65; a = np.linspace(0, 2 * math.pi, na); wall_, eave = ((.10, 1.), (.42, 1.10), (.36, 1.08))[kind]; wall_ = wall_ * r_.uniform(.8, 1.2); t = np.linspace(0, 1, 12); roof = [(max(q, .004) * eave, wall_ + (1 - wall_) * ((1 - q) ** sg * .86 + .14 * (1 - q))) for q in t]; prof = np.array([(.006, 1.12), (.010, 1.02)] + roof + [(eave * 1.005, wall_ - .055), (eave * .985, wall_ - .06), (.965, wall_ - .01)] + [(.965 + .05 * q, wall_ * (1 - q) - .02 * q) for q in (.33, .66, 1.)])
        A, i_ = np.meshgrid(a, np.arange(len(prof)), indexing='ij'); rr, zz = prof[i_, 0], prof[i_, 1]; e = (2., 2., 3.4)[kind]; k_ = (np.abs(np.cos(A)) ** e + np.abs(np.sin(A)) ** e) ** (-1 / e); n = stripes; sag = 1 - .035 * np.abs(np.sin(A * n / 2)) * np.clip(rr * 1.4 - .2, 0, 1); x, y = rr * k_ * np.cos(A) * sag, rr * k_ * np.sin(A) * sag; L_ = 1.
        if kind == 2: x = x + .42 * np.sign(np.cos(A)) * np.minimum(1, np.abs(np.cos(A)) * 5) * (i_ > 1); L_ = .82
        zz = zz + .012 * np.sin(A * n * 2) * ((i_ >= 14) & (i_ <= 15)); st = (np.floor(A / (2 * math.pi) * n * 1.) % 2 > 0); C = np.where(st[..., None], col[0], col[1]) * (.82 + .25 * np.clip(rr, 0, 1))[..., None]; band = (i_ >= 13) & (i_ <= 15); C = np.where(band[..., None], lin3(('#8a3a24', '#a97a34', '#45556a', '#5d6a3c', '#7a2a3a')[r_.randint(5)]), C); C = np.where((i_ >= 16)[..., None], col[1] * .86, C); C = np.where((i_ < 2)[..., None], lin3('#a97a34'), C); dr = (i_ >= 17) & (np.abs((A - r_.uniform(2.7, 4.2) + math.pi) % (2 * math.pi) - math.pi) < .20) & (kind > 0); C = np.where(dr[..., None], lin3('#140d09'), C)
        return np.stack([x * w / 2 * L_, y * d / 2, np.maximum(zz, 0) * h], -1).reshape(-1, 3), quads(na, len(prof)), C.reshape(-1, 3)
    cols = (('#b8a582', '#a08c68'), ('#c6b592', '#8a3a24'), ('#b09a74', '#a8926c'), ('#8a5a30', '#c0a878'), ('#bdb08e', '#45556a'), ('#c9bb98', '#5d6a3c'), ('#7d4a38', '#653a2c'), ('#cdbf9c', '#a97a34'), ('#7f8a8c', '#b9ae92')); KIND = []
    MUSTER = [(56, 15, .32), (72, 33, .24)]      # two companies that are just falling in
    for i in range(1500):
        x, y = g.uniform(48, 205), g.uniform(-30, 135)
        if len(TENTS) >= 125: break
        if land(np.array([x]), np.array([y]))[0] > FLOOR + 15. or trod(np.array([x]), np.array([y]))[0] < 5. or any(math.hypot(x - a, y - b) < 10.5 for a, b, _ in MUSTER) or any(math.hypot(x - a, y - b) < 8.4 for a, b in TENTS): continue
        by = [q for (a, b), q in zip(TENTS, KIND) if math.hypot(x - a, y - b) < 24.]
        for _ in range(60):
            q = (int(g.choice(3, p=(.36, .36, .28))), int(g.randint(9)), int(g.randint(9, 21)))
            if all((q[0] != o[0] or abs(q[2] - o[2]) > 4) and q[1] != o[1] for o in by): break
        TENTS.append((x, y)); KIND.append(q); w = g.uniform(4., 8.2); c = [np.clip(lin3(h) * (1 + .10 * g.normal(size=3)) * g.uniform(.8, 1.15), 0, 1) for h in cols[q[1]]]; V, F, C = tent(w, w * g.uniform(.72, 1.25), g.uniform(2.8, 4.9), c, i, q[0], q[2]); z = put(V, F, C, x, y, .2 + g.normal() * .45)
        if g.rand() < .80: lamp((x - w * .62, y - 1.2 + g.normal() * .8, z + g.uniform(1.6, 2.2)), .40, .6, when(x, y), 2)
    mesh('tents', np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)); print(len(TENTS), 'tents'); VV, FF, CC, k = [], [], [], 0; tt = np.array(TENTS)
    # men round fires
    for i in range(4000):
        x, y = g.uniform(46, 175), g.uniform(-25, 115)
        if len(FIRES) >= 46: break
        if np.hypot(*(tt - (x, y)).T).min() < 5.6 or trod(np.array([x]), np.array([y]))[0] < 3. or land(np.array([x]), np.array([y]))[0] > FLOOR + 12. or any(math.hypot(x - a, y - b) < 9.5 for a, b, _ in MUSTER) or any(math.hypot(x - a, y - b) < 9. for a, b in FIRES): continue
        FIRES.append((x, y)); lamp((x, y, float(land(np.array([x]), np.array([y]))[0]) + .22), g.uniform(.65, 1.05), g.uniform(1., 1.6), when(x, y), 3); n = g.randint(3, 8); a0 = g.uniform(0, 6.28)
        for a in a0 + np.cumsum(g.uniform(.5, 1.5, n)):
            if a > a0 + 6.0: break
            up = g.rand() < .38; r = g.uniform(1.9, 2.7) if up else g.uniform(1.15, 1.6); one('stand' if up else 'squat', x + r * math.cos(a), y + r * math.sin(a), a + math.pi + g.normal() * .3)
        if g.rand() < .5: a = g.uniform(0, 6.28); [one('stand', x + 4 * math.cos(a) + .55 * math.cos(b), y + 4 * math.sin(a) + .55 * math.sin(b), b + math.pi + g.normal() * .3) for b in g.uniform(0, 6.28) + np.arange(g.randint(2, 4)) * 2.1]
    for bx, by_, yaw in MUSTER:      # falling in: files that are not straight yet, gaps, late ones
        c, s_ = math.cos(yaw), math.sin(yaw)
        for a in range(5):
            for b in range(11):
                if g.rand() < .24: continue
                u, v = (a - 2) * 2.0 + g.normal() * .34, (b - 5) * 1.55 + g.normal() * .34; x, y = bx + u * c - v * s_, by_ + u * s_ + v * c; one('stand' if g.rand() < .8 else 'walk', x, y, yaw + g.normal() * .35)
        for q in range(7): b = g.uniform(-9, 9); lamp((*(p_ := (bx + 5.6 * (1 if q % 2 else -1) * c - b * s_, by_ + 5.6 * (1 if q % 2 else -1) * s_ + b * c)), float(land(np.array([p_[0]]), np.array([p_[1]]))[0]) + 2.3), .42, .6, when(*p_), 2)
    mesh('men', np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)); print(len(FOLK), 'men,', len(FIRES), 'fires')
    # the column: torches stand along the way, the men walk by
    P = COLUMN; q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d = 0.; W = []; g = np.random.RandomState(77)
    while d < q[-1]: W.append((d, g.normal() * .45, g.randint(10), g.uniform(.94, 1.05), g.rand(), g.uniform(.65, 1.3))); d += g.uniform(.85, 1.6) + (g.rand() < .07) * g.uniform(2, 5)
    for i, e in enumerate(np.arange(1.5, q[-1], 4.7)): e += g.normal() * .5; x, y = np.interp(e, q, P[:, 0]), np.interp(e, q, P[:, 1]); a, b = np.interp(e + 1, q, P[:, 0]) - x, np.interp(e + 1, q, P[:, 1]) - y; n = math.hypot(a, b); sd = 1.25 * (1 if i % 2 else -1); x, y = x - b / n * sd, y + a / n * sd; lamp((x, y, float(land(np.array([x]), np.array([y]))[0]) + 2.25), .55, .8, 3.0 + 1.75 * (e / q[-1]) ** .8, 2)
    OUT.update(way_d=q, way_p=P, way_z=land(P[:, 0], P[:, 1]), way_men=np.array(W)); print(len(W), 'men on the way')
def rot_at(c, ax, a): c = np.asarray(c, float); return move(c) @ rot(ax, a) @ move(-c)
TENTS = []

def wild():
    """Boulders, thorn bushes and trees on the slopes and round the camp."""
    g = np.random.RandomState(31); BL = FOLK + FIRES; tt = cKDTree(np.array(TENTS)); bt = cKDTree(np.array(BL, float))
    def spots(n, seed, clump, camp):
        q = np.random.RandomState(seed).uniform((38, -150), (330, 210), (n * 9, 2)); x, y = q.T; X, Y = native(x, y); r = np.hypot(X / 1.12, Y / .95) / 175.; ok = (_t.query(q)[0] > 5.5) & (tt.query(q)[0] > camp) & (bt.query(q)[0] > 2.2) & (trod(x, y) > 1.8) & (r > .56) & (noisy(x, y, 16, seed) + .7 * noisy(x, y, 5, seed + 1) > clump - .25 * (r < 1.02)); q = q[ok][:n]; return q, land(*q.T)
    ico = []; u, v = np.meshgrid(np.linspace(0, 2 * math.pi, 15), np.linspace(.02, math.pi - .02, 9), indexing='ij'); S = np.stack([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)], -1).reshape(-1, 3)
    for i in range(30):
        P = S * 1.; 
        for _ in range(9): m = unit3(g.normal(size=3)); d = P @ m - g.uniform(.52, .85); P = P - np.maximum(d, 0)[:, None] * m      # split faces
        ico.append(P * (1 + .16 * (speck(P * 2.3 + 9 * i, 1.) - .5))[:, None])
    VV, FF, CC, k = [], [], [], 0; F0 = quads(15, 9); q, z = spots(2600, 61, .05, 5.)
    for (x, y), h in zip(q, z):
        s = min(.28 + .34 * g.pareto(1.9), 3.2); a = g.uniform(0, 6.28); P = ico[g.randint(30)] * s * g.uniform(.7, 1.3, 3); c, d = math.cos(a), math.sin(a); VV.append(np.stack([P[:, 0] * c - P[:, 1] * d + x, P[:, 0] * d + P[:, 1] * c + y, P[:, 2] * .8 + h + .12 * s], 1)); FF.append(F0 + k); CC.append(np.repeat((np.array(STONE)[g.randint(5)] * g.uniform(.6, 1.05))[None], len(P), 0)); k += len(P)
    mesh('stones', np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)); VV, CC = [], []
    def leaves(c, rad, n, size, col):
        d = unit3(g.normal(size=(n, 3))); d[:, 2] = np.abs(d[:, 2]) * .95 - .12; p = c + d * rad * (g.uniform(.35, 1, (n, 1)) ** .45) * (1 + .35 * (speck(d * 2.1 + c, 1.) - .5))[:, None]; a = unit3(g.normal(size=(n, 3))); b = unit3(np.cross(a, d + .6 * g.normal(size=(n, 3)))); s = size * g.uniform(.6, 1.3, (n, 1)); VV.append(np.stack([p - a * s, p - b * s * .5, p + a * s, p + b * s * .5], 1).reshape(-1, 3)); CC.append(np.repeat(col * (g.uniform(.55, 1.25, (n, 1)) * (.55 + .45 * np.clip(d[:, 2:] + .4, 0, 1))), 4, 0))
    G = [lin3(c) for c in ('#4c5230', '#5d5a34', '#6e6340', '#3f4a2c')]; q, z = spots(3000, 71, .02, 4.6)
    for (x, y), h in zip(q, z): s = g.uniform(.45, 1.25); leaves(V3(x, y, h + .25 * s), s * V3(1, 1, .8), int(60 + 90 * s), .15 + .06 * s, G[g.randint(4)])
    q, z = spots(120, 81, .12, 7.); BV, BF, BC, j = [], [], [], 0
    from opening_army import tube
    for (x, y), h in zip(q, z):
        H_ = g.uniform(3.2, 6.5); top = V3(x + g.normal() * .5, y + g.normal() * .5, h + H_ * .62); col = G[g.randint(4)]
        for b in range(7): e = top + V3(*(g.normal(size=2) * H_ * .27), H_ * g.uniform(-.02, .20)); v, f = tube(np.array([(x, y, h - .3), (x + .1, y, h + H_ * .3), top * .75 + e * .25 - (0, 0, H_ * .12), e]), H_ * .016, 5); BV.append(v); BF.append(np.asarray(f) + j); j += len(v); leaves(e, H_ * V3(.24, .24, .12), 230, .16 + .02 * H_, col)
    V = np.concatenate(VV); mesh('leaves', V, np.arange(len(V)).reshape(-1, 4), np.concatenate(CC)); BV = np.concatenate(BV); mesh('trunks', BV, np.concatenate(BF), lin3('#4a3a2c'))
def unit3(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)

def guards():
    """Men on the wall walk; the nearest are seen well enough to need finer figures."""
    import opening_army as OA
    g = np.random.RandomState(2); VV, FF, CC, k = [], [], [], 0; D = []
    for i in range(5):
        f = OA.Foot(70 + i, 0., 0., 0.02, cell=.024); st, at = f.static(), f.at(5); V, F, C, j = [], [], [], 0
        for a, v in zip(st, at): F.append(np.asarray(a['F']) + j); V.append(v); C.append(a['col']); j += len(v)
        V = np.concatenate(V); V[:, :2] -= np.median(V[:, :2], 0); V[:, 2] -= V[:, 2].min(); D.append(fewer(V, np.concatenate(F), np.concatenate(C), .017))
    s = 12.6; i = 0
    while s < LONG - 10: V, F, C = D[i % 5]; p, a = way(s) + across(s) * (1.0 if i % 2 else -.95), across(s); yaw = math.atan2(a[1], a[0]) + (0 if i % 2 else math.pi) + g.normal() * .3; c, q = math.cos(yaw), math.sin(yaw); VV.append(np.stack([V[:, 0] * c - V[:, 1] * q + p[0], V[:, 0] * q + V[:, 1] * c + p[1], V[:, 2] + float(TOPZ(s))], 1)); FF.append(F + k); CC.append(C); k += len(V); s += g.uniform(9, 17) * (1 + s / 120); i += 1
    mesh('guards', np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)); print(i, 'guards')

NEAR_LAMPS = 6                                                  # these are true lights in the picture, not worked out here
def shine():
    """For every point: how much light the lamps give it, and the mean moment at which it comes."""
    A = np.array(L); on = np.ones(len(A), bool); w0 = np.nonzero(A[:, 6] == 0)[0][:NEAR_LAMPS]; on[w0] = False; B = A[on]; T = cKDTree(B[:, :3])
    for nm in ('wallnear', 'wallfar', 'faceL', 'faceR', 'land', 'cliff', 'fort', 'men', 'tents', 'guards', 'stones', 'leaves', 'trunks', 'windows'):
        V, F = OUT[nm + '_V'].astype(float), OUT[nm + '_F']; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, -1]] - V[F[:, 0]]) if F.shape[1] == 3 else np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); N = np.zeros_like(V)
        for j in range(F.shape[1]): np.add.at(N, F[:, j], n)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; E, W = np.zeros(len(V)), np.zeros(len(V))
        for a in range(0, len(V), 200000):
            v, m = V[a:a + 200000], N[a:a + 200000]; d, i = T.query(v, k=10, distance_upper_bound=26.); ok = np.isfinite(d); i = np.where(ok, i, 0); q = B[i]; dr = (q[..., :3] - v[:, None]) / np.maximum(d, .01)[..., None]; dr = np.where(ok[..., None], dr, 0); cs = (dr * m[:, None]).sum(-1); wrap = .38 if nm in ('men', 'guards', 'leaves') else .10; cs = np.clip((cs + wrap) / (1 + wrap), 0, 1); size = q[..., 3]; big = q[..., 6] == 1; e = np.where(ok, np.where(big, 4.2, 1.) * q[..., 4] * cs / (d * d + np.where(big, 7., .5) + size) * np.clip(1 - (d / 26) ** 2, 0, 1), 0); E[a:a + 200000] = e.sum(1); W[a:a + 200000] = (e * q[..., 5]).sum(1) / (e.sum(1) + 1e-9)
        if nm == 'tents': d, i = T.query(V); E = E * np.clip(1.10 - np.maximum(V[:, 2] - B[i, 2] + .3, 0) / 2.6, .12, 1)      # the light comes from below
        if nm == 'windows': d, i = T.query(V); W = B[i, 5] + .15; E = np.ones(len(V))
        OUT[nm + '_E'] = E.astype(np.float16); OUT[nm + '_T'] = W.astype(np.float16); print(nm, 'light', round(float(E.mean()), 4), flush=True)
    OUT['lamps'] = A

if __name__ == '__main__': bastion(); wall(); ground(); fort(); host(); wild(); guards(); shine(); np.savez(sys.argv[1] if len(sys.argv) > 1 else 'world.npz', **OUT); print(len(L), 'lamps')
