"""The sign of Age of India: three designs as fields of heights.   N=600 python3 sign.py A out.npz [quick.png]
Measures: u = 1/100 of the ring's diameter; x right, z up, h to the looker. Limbs are hand drawn outlines blown up (Poisson)."""
import os, sys, math
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
N = int(os.environ.get('N', 600)); PX = 50. / N; EXT = 60.; NX = int(round(EXT / PX))
FIELD, SKIN, CLOTH, FRAME, RED, IVORY, NONE = range(7)
ax = (np.arange(2 * NX + 1) - NX) * PX
H = np.zeros((2 * NX + 1,) * 2, np.float32); M = np.zeros(H.shape, np.uint8); B = np.zeros(H.shape, bool); BEAST = [False]
R_IN = 38.6

class Win:
    """A window of the field. T = (px, pz, wx, wz, turn, scale): own coordinates, turned and scaled about a pivot."""
    def __init__(s, x0, z0, x1, z1, T=None):
        s.k = 1.
        if T: px, pz, wx, wz, an, sc = T; c, q = math.cos(an) * sc, math.sin(an) * sc; P = [(wx + (a - px) * c - (b - pz) * q, wz + (a - px) * q + (b - pz) * c) for a in (x0, x1) for b in (z0, z1)]; x0, x1, z0, z1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); s.k = sc
        i = lambda v: int(np.clip(round(v / PX) + NX, 0, 2 * NX)); s.s = (slice(i(z0), i(z1) + 1), slice(i(x0), i(x1) + 1)); s.X, s.Z = np.meshgrid(ax[s.s[1]], ax[s.s[0]]); s.x, s.z = s.X, s.Z
        if T: c, q = math.cos(an) / sc, math.sin(an) / sc; s.x, s.z = px + (s.X - wx) * c + (s.Z - wz) * q, pz - (s.X - wx) * q + (s.Z - wz) * c
        s.shape = s.x.shape; s.dx = PX / s.k
    def at(s, x, z): j = np.argmin((s.x - x) ** 2 + (s.z - z) ** 2); return np.unravel_index(j, s.shape)

def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bell(v, w): return np.exp(-(v / w) ** 2)
def smax(a, b, k): h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b + (a - b) * h + k * h * (1 - h)
def dome(v): return np.sqrt(np.clip(1 - v * v, 0, 1))

def spline(P, closed=False, step=.08):
    P = np.asarray(P, float); Q = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for k in range(len(Q) - 3):
        p0, p1, p2, p3 = Q[k:k + 4]; t = [0.]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)): t.append(t[-1] + max(np.linalg.norm((b - a)[:2]) ** .5, 1e-3))
        n = max(2, int(np.linalg.norm((p2 - p1)[:2]) / step)); u = np.linspace(t[1], t[2], n, endpoint=False)[:, None]; L = lambda a, b, i, j: (t[j] - u) / (t[j] - t[i]) * a + (u - t[i]) / (t[j] - t[i]) * b
        a1, a2, a3 = L(p0, p1, 0, 1), L(p1, p2, 1, 2), L(p2, p3, 2, 3); out.append(L(L(a1, a2, 0, 2), L(a2, a3, 1, 3), 1, 2))
    if not closed: out.append(P[-1:])
    return np.vstack(out)

def inside(w, P):
    C = spline(P, True); area = (C[:, 0] * np.roll(C[:, 1], -1) - np.roll(C[:, 0], -1) * C[:, 1]).sum(); q = np.c_[w.x.ravel(), w.z.ravel()]; d, i = cKDTree(C).query(q, workers=3)
    T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; q = q - C[i]; side = (T[i, 0] * q[:, 1] - T[i, 1] * q[:, 0]) * np.sign(area)
    return np.where(np.abs(side) > d * .5, side, d * np.sign(side)).reshape(w.shape) if False else (np.where(d < .3, side, d * np.sign(side))).reshape(w.shape)

def blow(w, d, step=3):
    e = d[::step, ::step]; dx = w.dx * step; m = e > .02; idx = -np.ones(m.shape, int); n = m.sum(); idx[m] = np.arange(n); I, J, V = [], [], []; diag = np.zeros(n); r, c = np.where(m)
    for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        rr, cc = np.clip(r + a, 0, m.shape[0] - 1), np.clip(c + b, 0, m.shape[1] - 1); ok = m[rr, cc]; de, dn = e[r, c], np.minimum(e[rr, cc], 0); diag += np.where(ok, 1., 1. / np.clip(de / (de - dn + 1e-9), .15, 1)); I.append(np.arange(n)[ok]); J.append(idx[rr, cc][ok]); V.append(-np.ones(ok.sum()))
    A = coo_matrix((np.r_[np.concatenate(V), diag], (np.r_[np.concatenate(I), np.arange(n)], np.r_[np.concatenate(J), np.arange(n)])), (n, n)).tocsc(); u = np.zeros(m.shape); u[m] = splu(A).solve(np.full(n, dx * dx)); g = np.where(m, 2 * u / np.maximum(e, .02), 0)
    g = nd.gaussian_filter(g[tuple(nd.distance_transform_edt(~m, return_distances=False, return_indices=True))], .8); z = nd.map_coordinates(g, np.mgrid[0:d.shape[0], 0:d.shape[1]].reshape(2, -1) / step, order=1, mode='nearest').reshape(d.shape); return np.sqrt(np.clip(z, 0, None) * np.clip(d, 0, None))

def along(w, P, step=.06):
    """across (signed), length along, radius, whole length, lengths at the drawn points"""
    C = spline(P, step=step); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]; q = np.c_[w.x.ravel(), w.z.ravel()]; d, i = cKDTree(C[:, :2]).query(q, workers=3); T = np.gradient(C[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    q = q - C[i, :2]; sg = np.sign(T[i, 0] * q[:, 1] - T[i, 1] * q[:, 0]); t = s[i] + (T[i] * q).sum(1); return (d * sg).reshape(w.shape), t.reshape(w.shape), C[i, 2].reshape(w.shape), s[-1], [s[np.argmin(np.hypot(C[:, 0] - p[0], C[:, 1] - p[1]))] for p in P]
def on_line(P, f=None, s0=None):
    """point, direction at a share or a length of a line"""
    C = spline(P); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]; v = f * s[-1] if s0 is None else s0; T = np.gradient(C[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; g = lambda a: float(np.interp(v, s, a)); return g(C[:, 0]), g(C[:, 1]), g(T[:, 0]), g(T[:, 1]), s[-1]

def noise(x, z, size, seed, oct=1):
    r = np.random.default_rng(seed); out = 0; a = 1.
    for k in range(oct): g = r.normal(size=(96, 96)); out = out + a * nd.map_coordinates(g, [(z / size + 48.3) % 96, (x / size + 48.7) % 96], order=3, mode='wrap'); size = size / 2.03; a *= .5
    return out
def cells(x, z, size, seed, jit=.42):
    r = np.random.default_rng(seed); a, b = x / size, z / size; I, J = np.meshgrid(np.arange(int(a.min()) - 3, int(a.max()) + 3), np.arange(int(b.min() / .92) - 3, int(b.max() / .92) + 3)); P = np.c_[(I + (J % 2) * .5).ravel(), J.ravel() * .92] + r.uniform(-jit, jit, (I.size, 2)); d, _ = cKDTree(P).query(np.c_[a.ravel(), b.ravel()], k=2, workers=3); return smooth(0, .34, (d[:, 1] - d[:, 0])).reshape(x.shape)

def over(w, h, d, mat, groove=0., gw=.35, only=None):
    a = smooth(-.75 * w.dx, .75 * w.dx, d)
    if only is not None: a = a * only
    if groove: H[w.s] -= groove * np.exp(-np.clip(-d, 0, None) / gw) * (d < .5 * w.dx) * (B[w.s] if BEAST[0] else 1)
    H[w.s] = H[w.s] * (1 - a) + h * a; M[w.s] = np.where(a > .5, mat, M[w.s])
    if BEAST[0]: B[w.s] |= a > .5
def soft(w, r): return nd.gaussian_filter(H[w.s], r / w.dx)
def bead(x, z, r, base, mat, h=1.05, T=None):
    w = Win(x - r * 1.3, z - r * 1.3, x + r * 1.3, z + r * 1.3, T); q = np.hypot(w.x - x, w.z - z); over(w, base + w.k * h * r * dome(q / r), r - q, mat, .12, .2)
def cord(w, P, h, mat, twist=0., base=None, groove=.15):
    d, t, rr, L, _ = along(w, P); b = H[w.s] if base is None else base; u = np.clip(d / rr, -1, 1); hh = h * dome(u * .96)
    if twist: hh = hh * (.6 + .4 * dome(((t / twist + u * .55) % 1 - .5) * 1.96))
    over(w, b + hh, np.where((t < 0) | (t > L), -9, rr - np.abs(d)), mat, groove, .2)

def rosette(dx, dz, R, n=10, turn=0., heart=.3):
    r = np.hypot(dx, dz) / R; a = np.arctan2(dz, dx) + turn
    def row(r1, off):
        p = ((a * n / (2 * np.pi) + off) % 1 - .5) * 2; wd = np.sqrt(np.clip(1 - np.clip((r - r1 * .6) / (r1 * .4), -1, 1) ** 2, 0, 1)) * .96; return wd - np.abs(p), dome(np.clip(p / np.maximum(wd, .05), -1, 1)) * (.55 + .45 * smooth(heart * .7, r1 * .8, r)) - .22 * bell(p, .13) * smooth(r1, r1 * .55, r)
    e1, h1 = row(1., 0.); e2, h2 = row(.74, .5); h = np.where((e1 > 0) & (r < 1), .12 + .45 * h1, 0); h = np.where((e2 > 0) & (r < .74), .42 + .42 * h2, h); q = r / heart; h = np.where(q < 1, .6 + .4 * dome(q) - .12 * bell(q - .6, .15), h); return h, np.where(r < 1, np.where(q < 1, 1., e1), -9.)
def blade(w, cx, cz, ang, L, W, kind='bud'):
    """A closed lotus bud or a pointed leaf from (cx, cz) along ang: distance and height 0..1"""
    c, s = math.cos(ang), math.sin(ang); a = ((w.x - cx) * c + (w.z - cz) * s) / L; b = (-(w.x - cx) * s + (w.z - cz) * c) / W; t = np.clip(a, 0, 1); ok = (a > 0) & (a < 1); wd = np.where(ok, np.sin(np.pi * t ** .62) ** .75, 0); e = np.where(ok, (wd - np.abs(b)) * W * .7, -9.); q = np.clip(b / np.maximum(wd, .03), -1, 1)
    if kind == 'bud': m = .42 * np.sin(np.pi * t ** .8); return e, .3 + .7 * dome(q * .96) - .32 * bell(np.abs(b) - m, .1) + .1 * bell(b, .1)
    return e, .35 + .65 * dome(q * .95) - .42 * bell(b, .1) - .15 * (.5 + .5 * np.cos(2 * np.pi * (a * 5 - np.abs(b) * 1.1))) * (np.abs(q) > .16)

# ------------------------------------------------------------------ ring and ground
def matting(x, z, seed=5):
    I, J = np.meshgrid(np.arange(-70, 71), np.arange(-80, 81)); P = np.c_[((I + (J % 2) * .5) * .78).ravel(), (J * .68).ravel()] + np.random.default_rng(seed).normal(0, .08, (I.size, 2)); d, _ = cKDTree(P).query(np.c_[x.ravel(), z.ravel()], workers=3); d = d.reshape(x.shape); return .10 * bell(d - .25, .1) - .05 * bell(d, .12)
def ring(kind):
    x, z = np.meshgrid(ax, ax); r = np.hypot(x, z); a = np.arctan2(z, x); h = 1.0 + .5 * (np.clip(r, 0, R_IN) / R_IN) ** 4 + .05 * noise(x, z, 6, 11, 2); m = np.full(r.shape, FIELD, np.uint8)
    if kind != 'A': h += matting(x, z)
    else: m[r < R_IN] = RED; h += .05 * noise(x, z, 2.6, 17, 2)
    def torus(rc, b, hb, hh, mat=FRAME, tw=0, turns=0):
        nonlocal h, m
        u = (r - rc) / b; k = np.abs(u) < 1; s = dome(u * .98)
        if tw: s = s * (.55 + .45 * dome((((a * tw / (2 * np.pi)) + u * .5) % 1 - .5) * 1.95)) + .0
        h = np.where(k, hb + hh * s, h); m = np.where(k, mat, m)
    def beads(rc, b, n, hb, hh):
        nonlocal h, m
        t = ((a * n / (2 * np.pi)) % 1 - .5) * 2 * np.pi * rc / n; d = np.hypot(r - rc, t) / b; k = d < 1; h = np.where(k, hb + hh * dome(d), h); m = np.where(k, FRAME, m)
    band = r > R_IN; h = np.where(band, 2.0, h)
    def petal_row(s0, s1, n, off, wdt, up, inward=True, base=2.4, slope=1.4, mat=FRAME):
        nonlocal h, m
        q = np.clip((r - s0) / (s1 - s0), 0, 1); q = q if inward else 1 - q; p = ((a * n / (2 * np.pi) + off) % 1 - .5) * 2; wd = wdt * np.clip(1 - (1 - q) ** 2.4, 0, 1) ** .6; k = np.clip(p / np.maximum(wd, .03), -1, 1); on = (np.abs(p) < wd) & (r > s0) & (r < s1)
        b = base + slope * q + up + 1.0 * dome(k * .97) * smooth(0, .25, q) - .38 * bell(np.abs(k) - .68, .10) - .26 * bell(p, .06) * smooth(1., .3, q) + .15 * bell(q, .14); h = np.where(on, b, h); m = np.where(on, mat, m)
    if kind == 'A':
        h = np.where(band & (r < 45.4), 2.1, h); m = np.where(band, RED, m); petal_row(39.6, 45.4, 40, .5, .72, -.3); petal_row(39.0, 45.4, 40, 0., .93, .1); torus(38.75, .5, 2.0, .9); torus(46.0, .95, 3.8, 1.2, tw=120); torus(48.45, 1.55, 2.4, 2.4)
    if kind == 'B':
        m = np.where(band, FRAME, m); torus(39.2, .55, 2.0, 1.); torus(41.3, 1.35, 2.0, 2.4, tw=96); k = (r > 42.8) & (r < 46.6); h = np.where(k, 2.2, h); m = np.where(k, RED, m); beads(44.7, 1.15, 104, 2.2, 1.35); torus(42.95, .3, 2.9, .5); torus(46.45, .3, 2.9, .5); torus(48.4, 1.6, 2.2, 2.6)
    if kind == 'C':   # a garland of lotus petals, lying one over the other from below to the top on both sides
        m = np.where(band, FRAME, m); u = (r - 44.2) / 4.5; body = 2.3 + 3.3 * dome(u * .97); n = 21; aa = np.abs((a + np.pi / 2 + np.pi) % (2 * np.pi) - np.pi) / np.pi * n; best = np.zeros(r.shape)
        for j, (off, c0) in enumerate(((0., 0.), (.5, .5), (.5, -.5))):
            f = (aa + off); i = np.floor(f); t = f - i; un = u - c0 * 1.0; wd = .62 * np.clip(1 - t ** 2.6, 0, 1) ** .6; k = np.clip(un / np.maximum(wd, .02), -1, 1); on = np.abs(un) < wd; lift = .1 + 1.15 * t + (.32 if j == 0 else 0); hh = lift + .38 * dome(k * .96) - .30 * bell(k, .09) - .20 * bell(np.abs(k) - .66, .09); best = np.where(on, np.maximum(best, hh), best)
        k = np.abs(u) < 1; h = np.where(k, body + 1.15 * best - .3, h); torus(39.3, .6, 2.2, 1.3); torus(49.2, .8, 2.2, 1.6, tw=170)
    off = r > 50; h = np.where(off, -1., h); m = np.where(off, NONE, m); H[:] = h; M[:] = m

def ledge(z0, water=True):
    w = Win(-R_IN, z0 - 14, R_IN, z0 + 1.); r = np.hypot(w.x, w.z); inn = R_IN + .1 - r; m = (inn > 0) & (w.z < z0 - .5); H[w.s] = np.where(m, 1.25, H[w.s]); M[w.s] = np.where(m, RED, M[w.s]); q = (z0 - w.z) / 2.4; e = np.minimum(np.minimum(z0 - w.z, w.z - z0 + 2.4), inn); over(w, 3.1 + .7 * dome((q - .3) / .32) + .3 * dome((q - .82) / .16), e, FRAME)
def open_lotus(z0, k=1.):
    for s in (-1, 1):
        for cx, dz, L, W, an, kd in ((7.5, 0, 6.2, 1.9, .42, 'bud'), (13.2, .9, 6.0, 1.5, .18, 'leaf')): w = Win(s * cx - 8, z0 - 8, s * cx + 8, z0 + 8); e, h = blade(w, s * cx * k, z0 + dz, math.pi / 2 - s * (math.pi / 2 - an), L * k, W * k, kd); over(w, 1.7 + 1.2 * h, np.minimum(e, R_IN - .4 - np.hypot(w.x, w.z)), FRAME, .15)
    for a_, L, W, up in ((1.25, 6.2, 1.5, .8), (.85, 6.6, 1.65, 1.1), (.44, 6.9, 1.75, 1.4), (0, 7.1, 1.9, 1.9)):
        for s in ((-1, 1) if a_ else (1,)): w = Win(-9, z0 - 3, 9, z0 + 9); e, h = blade(w, 0, z0 - 1.2, math.pi / 2 - s * a_, L * k, W * k); over(w, 1.7 + up * h, np.minimum(e, R_IN - .4 - np.hypot(w.x, w.z)), FRAME, .2)
def sun(cx, cz, R, n, floor):
    """A red sun behind the whole beast; its rays are long lotus petals that reach the ring."""
    w = Win(-R_IN, floor, R_IN, R_IN); dx, dz = w.x - cx, w.z - cz; r = np.hypot(dx, dz); a = np.arctan2(dz, dx); cu = cx * np.cos(a) + cz * np.sin(a); far = -cu + np.sqrt(np.maximum(cu ** 2 - cx * cx - cz * cz + (R_IN - .5) ** 2, 0)); inn = R_IN - np.hypot(w.x, w.z)
    p = ((a * n / (2 * np.pi)) % 1 - .5) * 2 * np.pi * r / n; r0 = R + 1.6; v = np.clip((r - r0) / np.maximum(far - r0, 1), 0, 1); hw = np.pi * r0 / n * (.92 + 1.0 * v) * np.clip(1 - v ** 3.2, 0, 1) ** .7 * smooth(-.25, .1, v); e = np.where((r > r0) & (v < 1), hw - np.abs(p), -1)
    over(w, 1.55 + .25 * dome(np.clip(p / np.maximum(hw, .05), -1, 1)), np.minimum(e, inn), RED); lip = dome(np.clip((e - .36) / .36, -1, 1)); vein = dome(p / .22) * (e > .9); k = (e > 0) & (inn > 0) & ((lip > 0) | (vein > 0)); H[w.s] = np.where(k, 1.8 + .75 * np.maximum(lip, .8 * vein), H[w.s]); M[w.s] = np.where(k, FRAME, M[w.s])
    over(w, 1.7 + .5 * dome(r / R * .98), np.minimum(R - r, inn), RED); over(w, 2.1 + .9 * dome((r - R) / .6), np.minimum(.6 - np.abs(r - R), inn), FRAME)

# ------------------------------------------------------------------ the beast
def folds(t, u, x, z, pitch, seed, sag=.5, wob=.35): ph = (t + sag * (1 - u * u) + wob * noise(x, z, 2.2, seed)) / pitch; k = np.abs((ph % 1) - .5) * 2; row = np.floor(ph); return smooth(.62, 1., k) * smooth(-.9, .3, noise(x * .5 + row * 7.3, row * 3.1, 1.6, seed + 1))
def leg(w, L, top, K, near, seed):
    """L: P outline, line (hip, thigh, knee, shank, ankle, sole), sole (heel, toe). K = size of the beast."""
    d = inside(w, L['P']); q = blow(w, d); h = top * np.tanh(1.02 * q / top); a, t, r, Ln, s = along(w, L['line']); u = np.clip(a / r, -1, 1); x, z = w.x, w.z; f = 1. if near else .7; D = np.clip(d, 0, None)
    front = 1 if L.get('front', 1) > 0 else -1; u_f = u * front
    h += f * K * .75 * bell(t - s[2], 2.1 * K) * bell(u - .25, .75); h -= f * K * .4 * bell(t - s[3] + .5, 1.6 * K) * bell(u + .3, .5); h += f * K * .4 * bell(t - s[5] + 2 * K, 1.5 * K) * smooth(0, 1.2 * K, d)
    band = smooth(s[1] + 1, s[2] - .5, t) * smooth(s[5] - 1.6 * K, s[5] - 3 * K, t); strong = .3 + .7 * (bell(t - s[2] - 2.4 * K, 1.7 * K) + bell(t - s[2] + 2.6 * K, 1.6 * K)).clip(0, 1); h -= f * K * (.30 * folds(t / K, u, x / K, z / K, 1.25, seed, .6) * strong + .08 * folds(t / K, u, x / K, z / K, .55, seed + 7, .5, .5)) * band * smooth(0, .9, D)
    (x0, z0), (x1, z1) = L['sole']; LL = math.hypot(x1 - x0, z1 - z0); cx, cz = (x1 - x0) / LL, (z1 - z0) / LL; A = ((x - x0) * cx + (z - z0) * cz) / K; Bb = (-(x - x0) * cz + (z - z0) * cx) / K; LK = LL / K
    for i, c0 in enumerate(np.linspace(LK * .32, LK * .93, 4)): rw = .92 - .06 * i; e = 1 - np.hypot((A - c0) / rw, np.maximum(Bb - .2, 0) / 1.15); on = smooth(0, .1, e) * smooth(0, .22, d); h = h - f * K * .16 * bell(e, .13) * smooth(0, .4, d) * (Bb > -.4); h = h + on * f * K * (.22 + .22 * dome(np.clip((A - c0) / rw, -1, 1)))
    return d, h, a, t, r, s, u
def anklet(w, L, g, K, low):
    d, h, a, t, r, s, u = g; t0 = s[4] - 1.6 * K; b = soft(w, .5 * K); f = .75 if low else 1.
    for dt, tw in ((0, 1), (1.15 * K, 0)):
        v = (t - t0 - dt - .7 * K * (1 - u * u)) / (.56 * K); e = np.minimum((1 - np.abs(v)) * .56 * K, np.minimum(d + .28 * K, r * 1.6 - np.abs(a))); hh = .8 * K * f * dome(v * .97) * smooth(-.35 * K, .5 * K, d)
        if tw: hh = hh * (.62 + .38 * dome(((u * 3.5 + v * .4) % 1 - .5) * 1.95))
        over(w, b + .1 + hh, e, CLOTH, .2, .25)
    for uu in np.linspace(-.8, .8, 5):
        sl = t0 + 2.45 * K + .75 * K * (1 - uu * uu); px, pz, tx, tz, _ = on_line(L['line'], s0=sl); rr = float(np.interp(sl, s, [p[2] for p in L['line']])); X, Z = px - tz * uu * rr, pz + tx * uu * rr; j = w.at(X, Z); R = .72 * K; b0 = float(b[j]); bead(X, Z, R, b0 + .05, CLOTH, .95 * f); ww = Win(X - R, Z - R, X + R, Z + R); H[ww.s] -= .22 * K * bell(ww.z - Z + .1 * K, .09 * K) * (np.hypot(ww.x - X, ww.z - Z) < R * .9)

HEAD = [(10.5, 16.8), (12.6, 20.8), (15.4, 23.9), (18.2, 25.1), (20.7, 24.4), (22.3, 23.3), (24.5, 23.2), (26.5, 21.4), (27.5, 18.6), (28.2, 15.8), (29.8, 12.6), (31.1, 8.6), (31.4, 4), (28.4, 1.4), (26.2, .8), (25.2, -.9), (22.8, -2), (19.6, -.8), (16.4, 1.2), (12.8, 3), (10.2, 9)]
HEAD_OPEN = HEAD[:12] + [(31, 5), (28.6, 3.2), (26.4, 2.2), (26.9, -.4), (28.8, -3.2), (29.2, -5.2), (27.2, -5.9), (23.4, -4.0), (19.4, -1.4), (15.6, 1.), (12.6, 3), (10.2, 9)]

def paint_skin(w, S, D, seed, k=1.):
    x, z = w.x, w.z; c1 = cells(x + .3 * noise(x, z, 2.5, seed), z + .3 * noise(x, z, 2.5, seed + 1), .95, seed + 2); c2 = cells(x, z * 1.25, .46, seed + 3); return S - k * (.018 * (1 - c1) + .012 * (1 - c2)) * smooth(.1, .8, D)

def beast(d):
    K = d['K']; BEAST[0] = True; w = Win(*d.get('box', (-56, -46, 58, 58))); x, z = w.x, w.z; base = 1.5; G = lambda A, cx, cz, rx, rz, an=0.: A * np.exp(-(((x - cx) * math.cos(an) + (z - cz) * math.sin(an)) / rx) ** 2 - ((-(x - cx) * math.sin(an) + (z - cz) * math.cos(an)) / rz) ** 2)
    for i, n in enumerate(('fhind', 'ffore')):
        if n in d: g = leg(w, d[n], 3.0 * K, K, False, 40 + 9 * i); over(w, base + paint_skin(w, g[1], g[0], 300 + i), g[0], SKIN, .2); anklet(w, d[n], g, K, True)
    if 'tail' in d:
        P = d['tail']; a, t, r, L, _ = along(w, P); u = np.clip(a / r, -1, 1); over(w, base + .9 + 1.15 * r * dome(u) - .16 * smooth(.6, 1, np.abs((t / .75 + .12 * u * u) % 1 - .5) * 2), np.where((t <= 0) | (t > L), -9, r - np.abs(a)), SKIN, .15)
        a, t, r, L, _ = along(w, d['tuft']); u = np.clip(a / np.maximum(r, .05), -1, 1); over(w, base + .8 + 1.2 * r * dome(u) + .28 * np.sin(u * 7 + t * .5 + noise(x, z, 2, 31)) * dome(u), np.where((t <= 0) | (t > L), -9, r - np.abs(a)), SKIN, .15); a0 = d['tuft'][0]; bead(a0[0], a0[1], 1.0 * K, base + 1, CLOTH)
    zero = -9.; dt = inside(w, d['torso']); q = blow(w, dt); tp = 6.3 * K ** .6; S = np.where(dt > 0, tp * np.tanh(.98 * q / tp), zero)
    for m in d['muscle']: S = S + (S > zero) * G(*m)
    D = dt; legs = {}
    for i, (n, tt, kk) in enumerate((('hind', 5.6, 1.1), ('fore', 6.1, .9))):
        g = leg(w, d[n], tt * K ** .6, K, True, 60 + 9 * i); hh = g[1]
        for m in d.get(n + '_m', ()): hh = hh + G(*m)
        S = smax(S, np.where(g[0] > 0, hh, zero), kk * K); D = np.maximum(D, g[0]); legs[n] = g
    for P, dep in d['crease']: a, t, r, L, _ = along(w, P); S -= .6 * dep * bell(a, .9 * K) * smooth(-.6, 3, t) * smooth(L + .8, L - 1, t)
    S = paint_skin(w, S, D, 91) + .10 * noise(x, z, 4.6 * K, 95, 1); nx, nz = d['neck']; S -= .16 * folds((x - nx) * .93 + (z - nz) * .25, 0 * x, x, z, 2.2, 97, 0, .35) * G(1, nx, nz, 5 * K, 7 * K); over(w, base + .5 + S, D, SKIN, .3)
    for n in ('hind', 'fore'): anklet(w, d[n], legs[n], K, False)
    if 'crupper' in d: studs(w, d['crupper'], K)
    cloth(w, d['cloth']); necklace(w, d); head(d); BEAST[0] = False

def studs(w, P, K):
    a, t, r, L, _ = along(w, P); q = np.abs(a) / r; n = 1.5 * K; over(w, soft(w, .5) + .4 + .3 * dome((q - .82) / .2) + .5 * dome(np.hypot(a, (t % n) - n / 2) / (.52 * K)), np.where((t <= 0) | (t >= L), -9, r - np.abs(a)), CLOTH, .15)

def cloth(w, c):
    """c: top [(x, z)], hem [(x, z)], left and right edge as x at v = 0, .33, .67, 1; k size of the pattern"""
    x, z = w.x, w.z; k = c['k']; V = [0, .33, .67, 1.]; f = lambda P: np.interp(x, *zip(*[(p[0], p[1]) for p in spline(P)])); zt, zb = f(c['top']), f(c['hem']); v = (zt - z) / (zt - zb); from scipy.interpolate import PchipInterpolator as PI; vv = np.clip(v, 0, 1); xl, xr = PI(V, c['left'])(vv), PI(V, c['right'])(vv)
    el, er, eb, et = x - xl, xr - x, (z - zb), zt - z; e = np.minimum(np.minimum(el, er), np.minimum(eb, et)); b = np.maximum(soft(w, 1.3) + .6, 4.4 - 2.4 * smooth(1.4, 0, et)); wv = np.sin((x - xr) / (5.6 * k) * 2 * np.pi + 1.2 * v); b = b + c.get('wave', .3) * smooth(.3, 1, v) * wv
    X = (x - xr + 12 * k) / k; Z = (z - zb * .5) / k; ed = np.minimum(np.minimum(el, er), eb) / k; vert = np.minimum(el, er) < eb; hh = np.abs(zt - zb).mean() / k; s = np.where(vert, v * 26, X); p = np.zeros(x.shape); g = np.zeros(x.shape, bool)
    def add(q, on): nonlocal p, g; p = np.where(on, np.maximum(p, q), p); g |= on
    add(.55 * dome((ed - .42) / .42), ed < .84); n = 1.45; dd = np.hypot(ed - 1.62, ((s / n) % 1 - .5) * n) / .62; add(.6 * dome(dd), dd < 1); add(.4 * dome((ed - 2.55) / .22), np.abs(ed - 2.55) < .22)
    pw = 2.2; q = (s / pw) % 1 - .5; t = (ed - 2.95) / 2.5; wd = np.sin(np.pi * np.clip(t, 0, 1) ** .7) * .44; on = (t > 0) & (t < 1) & (np.abs(q) < wd); kk = np.clip(q / np.maximum(wd, .02), -1, 1); add(.2 + .5 * dome(kk * .96) - .28 * bell(np.abs(kk) - .6, .14), on); add(.42 * dome((ed - 5.75) / .24), np.abs(ed - 5.75) < .24)
    inn = ed > 6.1; P = 6.8; A, Bb = X / P, Z / P; f1, f2 = A + Bb - .5, A - Bb - .5; d1, d2 = (f1 - np.round(f1)) * P / 2 ** .5, (f2 - np.round(f2)) * P / 2 ** .5
    for a, o in ((d1, f2), (d2, f1)): tt = (o * 8 % 1 - .5) * P / 2 ** .5 / 8; dd = np.hypot(a, tt) / .27; add(.36 * dome(dd), inn & (dd < 1))
    kn = np.hypot(d1, d2) / .62; add(.2 + .4 * dome(kn), inn & (kn < 1)); cx, cz = (np.floor(f1) + np.floor(f2) + 2) * P / 2, (np.floor(f1) - np.floor(f2)) * P / 2; rh, ins = rosette(X - cx, Z - cz, 1.85, 10, .31); add(.15 + .75 * rh, inn & (ins > 0))
    over(w, b + p * k ** .5, e, CLOTH, .4, .4); red = (e > 0) & ~g; M[w.s] = np.where(red, RED, M[w.s])
    x0, x1 = c['left'][-1], c['right'][-1]; n = int((x1 - x0) / (2.9 * k)); fh = lambda q: float(np.interp(q, *zip(*[(p_[0], p_[1]) for p_ in spline(c['hem'])])))
    for i in range(n + 1): q = x0 + (x1 - x0) * (i + .3) / (n + .6); tassel(q, fh(q), 5.2 * k * (1 + .05 * math.sin(i * 2.1)), 1.22 * k, c.get('sway', 0) + .15 * math.sin(i * 1.7))
def tassel(x0, z0, L, W, sway):
    w = Win(x0 - 1.4 - abs(sway) - W, z0 - L - .6, x0 + 1.4 + abs(sway) + W, z0 + .5); v = (z0 - w.z) / L; c = (w.x - x0 - sway * np.clip(v, 0, 2) ** 1.5) / W; wd = np.interp(v, [0, .08, .16, .30, .36, .44, .8, 1.], [.30, .5, .80, .84, .48, .66, 1., .9]); e = np.where((v < 0) | (v > 1 + .04 * np.sin(c * 9)), -1, (wd - np.abs(c)) * W)
    over(w, 6.2 + 1.2 * dome(c / np.maximum(wd, .1)) - .4 * v + np.where(v > .42, .14 * np.sin(c * 2 * np.pi * 1.6), 0) + .3 * dome((v - .38) / .05), e, CLOTH, .35, .3)

def necklace(w, d):
    K = d['K']; P = d['neckl']; g = soft(w, .8); on = B[w.s].astype(np.float32); q = [(p[0], p[1], 1.45 * K) for p in P]; a, t, r, L, _ = along(w, q); over(w, g + .35, np.where((t < 0) | (t > L), -9, r - np.abs(a)), RED, .2, only=on); n = int(L / (1.95 * K))
    for sg in (-1, 1): a2 = (a - sg * 1.25 * K) / (.38 * K); over(w, g + .4 + .5 * K * dome(a2) * (.65 + .35 * dome(((t / K / 1.0 + a2 * .4) % 1 - .5) * 1.95)), np.where((t < 0) | (t > L), -9, (1 - np.abs(a2)) * .38 * K), CLOTH, .15, only=on)
    for i in range(n): X, Z, _, _, _ = on_line(q, i / n); bead(X, Z, .86 * K, float(g[w.at(X, Z)]) + .3, CLOTH, 1.1)
    x0, z0 = d['bell']; L, W = 6.4 * K, 2.7 * K; ww = Win(x0 - 6 * K, z0 - L - 2 * K, x0 + 6 * K, z0 + 1); b = float(np.percentile(H[ww.s], 75)); a = np.hypot(ww.x - x0, ww.z - z0 + L) / (.9 * K); over(ww, b + .2 + .8 * K * dome(a), (1 - a) * .9 * K, CLOTH, .2)
    v = (z0 - ww.z) / L; wd = np.interp(v, [0, .06, .10, .16, .22, .5, .78, .90, 1.], [.16, .24, .22, .30, .52, .64, .76, .98, 1.02]); c = (ww.x - x0) / W; kk = np.clip(c / wd, -1, 1); vv = v - .035 * (1 - kk * kk); over(ww, b + .2 + 2.2 * K * np.sqrt(wd) * dome(kk * .985) + .25 * dome((vv - .30) / .03) + .25 * dome((vv - .72) / .03) - .2 * bell(vv - .86, .02), np.where((v < 0) | (v > 1 + .035 * (1 - kk * kk)), -1, (wd - np.abs(c)) * W), CLOTH, .4)

def tusk(T, P, K, up, far=False):
    w = Win(20, -14, 54, 26, T); a, t, r, L, _ = along(w, P); u = np.clip(a / r, -1, 1); tn = np.clip(t / L, 0, 1); b = up - 1.0 * tn; e = r - np.abs(a) if far else np.minimum(r - np.abs(a), t - 1.4); over(w, b + K * 1.3 * r * dome(u) - .05 * bell((t * .8 + noise(w.x, w.z, 4, 77)) % 1 - .5, .08), e, IVORY, .5, .5)
    for f in (.20, .30, .62) if not far else (.62,):
        tb = (t - f * L - .3 * r * (1 - u * u)); hw = .50 if f < .5 else .34; over(w, b + K * (1.3 * r + .4) * dome(np.clip(a / (r + .3), -1, 1)) - .2 * (tb / hw) ** 2, np.minimum(hw - np.abs(tb), r + .3 - np.abs(a)), CLOTH, .25, .2)

def head(d):
    T = d['headT']; K = T[5]; base = 2.6 + d.get('hup', 0); wT = Win(-2, -10, 54, 30, T); px, pz, wx, wz, an, sc = T; inv = lambda X, Z: (px + ((X - wx) * math.cos(an) + (Z - wz) * math.sin(an)) / sc, pz + (-(X - wx) * math.sin(an) + (Z - wz) * math.cos(an)) / sc)
    if 'tusk2' in d: tusk(T, d['tusk2'], K, 3.2, True)
    TR = [(*inv(X, Z), r / sc) for X, Z, r in d['trunk']]; bx = [p[0] for p in TR]; bz = [p[1] for p in TR]; w = Win(min(-2, min(bx) - 6), min(-10, min(bz) - 6), max(34, max(bx) + 6), max(28, max(bz) + 6), T); x, z = w.x, w.z; g = lambda cx, cz, rx, rz, an=0.: np.exp(-(((x - cx) * math.cos(an) + (z - cz) * math.sin(an)) / rx) ** 2 - ((-(x - cx) * math.sin(an) + (z - cz) * math.cos(an)) / rz) ** 2)
    zero = -9.; dH = inside(w, HEAD_OPEN if d.get('open') else HEAD); q = blow(w, dH); h = 6.4 * np.tanh(q / 6.4)
    h += .8 * g(17.8, 21.8, 2.6, 2.3) + .8 * g(24.3, 20.6, 1.8, 2.0) - .7 * g(21.5, 21.8, .8, 3.0, -.15) - 1.0 * g(21.2, 15.4, 2.3, 1.8, .2) + 1.0 * g(21.6, 8.6, 3.6, 1.5, -.35) + .6 * g(20., 4., 3.2, 2.6) + .75 * g(26.0, 14.8, 1.8, 1.2, -.5) - .6 * g(24.7, 3., 2., .6, .25)
    a, t, r, L, _ = along(w, TR); u = np.clip(a / r, -1, 1); e = r - np.abs(a); tn = np.clip(t / L, 0, 1); side = d.get('outer', 1); u_o = u * side; tr = np.where(e > 0, 1.12 * r * dome(u) + .9 - .5 * tn, zero)
    tt = np.linspace(-6, L + 2, 4000); acc = np.cumsum(np.r_[0, np.diff(tt)] / np.interp(tt / L, [0, .3, 1], [1.45, 1.25, .75])); ph = np.interp(t + .55 * (1 - u * u) * r / 4 + .16 * noise(x, z, 1.6, 71), tt, acc); k = np.abs(ph % 1 - .5) * 2; k2 = np.abs((ph * 2.6 + .25 * noise(x, z, 1.1, 72)) % 1 - .5) * 2
    fade = smooth(.04, .16, tn); tr -= fade * np.clip(r, 1.2, 4) / 4 * (.62 * smooth(.5, 1, k) + .12 * smooth(.6, 1, k2)) * (.4 + .6 * smooth(-.9, .3, u_o)) * smooth(0, .5, e); tr += .16 * r * bell(u_o + .72, .16) * fade * smooth(0, .4, e)
    F = smax(np.where(dH > 0, h, zero), tr, 1.0); D = np.maximum(dH, e); rr = np.hypot(x - 24.2, (z - 11.9) * 1.15); an2 = np.arctan2(z - 11.9, x - 24.2); F -= .2 * smooth(1.6, 2.1, rr) * smooth(4.8, 2.4, rr) * smooth(.5, 1, np.abs((rr / .8 + .3 * noise(x, z, 1.5, 81)) % 1 - .5) * 2) * (.35 + .65 * bell(np.abs(an2) - 2.2, .9) + .4 * bell(an2 + 1.4, .7)).clip(0, 1); F = paint_skin(w, F, D, 191, .8); over(w, base + K * F, D, SKIN, .5, .6)
    ml = [(29.5, 3.6, 1), (27.2, 2.4, 1), (25., 2.6, 1), (22.8, 3.6, 1)] if d.get('open') else [(27.0, 2.0, 1), (25.2, 1.5, 1), (23.4, 2.0, 1), (22.0, 3.1, 1)]; a, t, r, L, _ = along(w, ml); m = smooth(-.5, .4, t) * smooth(L + .3, L - 1, t) * (D > 0); H[w.s] += K * m * (.25 * bell(a - .7, .45) - .8 * bell(a, .28))
    eye(T); ear(d, T); headband(T); tusk(T, d['tusk'], K, 6.6 + d.get('hup', 0) + 1.2 * (K - 1)); w = Win(20, -4, 32, 12, T); C = d['tusk'][0]
    a, t, r, L, _ = along(w, [(C[0] - 1.6, C[1] + 1.6, 1.5), (C[0] - .2, C[1] + .7, 1.95), (C[0] + .9, C[1] - .3, 2.25)]); b0 = 6.9 + d.get('hup', 0) + 1.2 * (K - 1); u = a / r; q = np.where(np.abs(u) < 1, b0 + K * (2.7 * dome(u) ), -9.); H[w.s] = np.where(M[w.s] == IVORY, np.maximum(H[w.s], q), smax(H[w.s], q, 1.6 * K)); M[w.s] = np.where((M[w.s] == IVORY) & (q >= H[w.s] - 1e-4), SKIN, M[w.s])

def eye(T):
    w = Win(18, 6, 31, 18, T); K = w.k; a0 = -.36; X, Z = (w.x - 24.3) / 1.75, (w.z - 12.0) / 1.75; a = X * math.cos(a0) + Z * math.sin(a0); b = -X * math.sin(a0) + Z * math.cos(a0); h = H[w.s].copy(); h -= K * .9 * np.exp(-(a / 1.7) ** 2 - (b / 1.0) ** 2); c = np.clip(1 - np.abs(a / 1.25) ** 1.7, 0, None); lid, low = .40 * c, -.40 * c; rr = np.hypot(a * .95 - .08, b - .04)
    k = smooth(-.03, .05, np.minimum(lid - b, b - low)) * (np.abs(a) < 1.25); ba = h + K * (.55 * dome(np.clip(rr / 1.3, 0, 1)) + .12 * dome(rr / .36) - .35 * bell(rr - .40, .05) - .55 * bell(rr, .13)); h = h * (1 - k) + ba * k
    h += K * (.85 * bell(b - lid - .17, .15) * smooth(1.6, .9, np.abs(a)) + .5 * bell(b - low + .13, .11) * smooth(1.5, .8, np.abs(a)) - .35 * bell(b - lid - .42, .08) * smooth(1.5, .8, np.abs(a)) + .55 * bell(b - .95 * np.clip(1 - (a / 1.9) ** 2, 0, None) - .05, .2) * smooth(2.1, 1.2, np.abs(a))); H[w.s] = h

def ear(d, T):
    P = d['ear']; w = Win(min(p[0] for p in P) - 2, min(p[1] for p in P) - 2, 22, max(p[1] for p in P) + 2, T); K = w.k; x, z = w.x, w.z; e = inside(w, P); under = soft(w, 1.2); x0 = min(p[0] for p in P); mx, mz = np.mean([p[0] for p in P]), np.mean([p[1] for p in P])
    lift = smooth(19, x0, x); h = np.minimum(under, 8.5) * .35 + 5.6 + d.get('hup', 0) * .6 + K * (1.1 * lift - .9 * np.exp(-((x - mx) / 4.2) ** 2 - ((z - mz) / 6) ** 2)); front = smooth(15.6, 18.6, x) * smooth(3, 8, z); roll = smooth(mz - 6, mz + 1, z) * (1 - front) * (1 - smooth(15.5, 18, x)); wd = 1.35 + .6 * bell(z - mz - 8, 4); inn = e - wd
    h += K * (roll * (1.25 * dome(np.clip((e - wd * .52) / (wd * .55), -1, 1)) - .55 * bell(inn, .28)) + (1 - roll) * .45 * bell(e - .45, .4) * (1 - front)); P0 = (18.6, 13.5); an = np.arctan2(z - P0[1], x - P0[0]) % (2 * np.pi); rr = np.hypot(x - P0[0], z - P0[1]); m = smooth(wd * 1.1, wd * 1.1 + 1.4, e)
    h += K * m * smooth(2, 7, rr) * (.42 * np.sin(an * 8 + .5 * noise(x, z, 4, 33)) + .25 * bell((an * 2.1 + .12 * noise(x, z, 3, 34)) % 1 - .5, .07)); h -= .06 * (1 - cells(x + .2 * noise(x, z, 2, 35), z, .62, 36)) * smooth(.1, .8, e); h -= K * .6 * smooth(1.4, 0, e) * front; over(w, h, e, SKIN, .6, .7)

def headband(T):
    w = Win(12, 8, 32, 27, T); K = w.k; P = [(16.2, 21.6, 1.45), (18.6, 18.9, 1.5), (21.6, 17.5, 1.5), (24.8, 17.1, 1.45), (27.9, 17.8, 1.2)]; a, t, r, L, _ = along(w, P); g = soft(w, .8); dh = inside(w, HEAD); lim = np.minimum(np.where((t <= 0) | (t >= L), -9, 9.), dh + .5); q = np.abs(a) / r
    over(w, g + .35, np.minimum(lim, r - np.abs(a)), RED, .25); b = (q - .86) / .2; over(w, g + .4 + .45 * K * dome(b), np.minimum(lim, (1 - np.abs(b)) * .2 * 1.4), CLOTH, .1); n = 1.75; dd = np.hypot(a, (t % n) - n / 2) / .74; over(w, g + .4 + .7 * K * dome(dd), np.minimum(lim, (1 - dd) * .74), CLOTH, .1)
    for i, f in enumerate(np.linspace(.14, .92, 6)): X, Z, _, _, _ = on_line(P, f); LL = 2.6 if i % 2 else 2.0; ee, hh = blade(w, X, Z - 1.5 - LL, math.pi / 2, LL, .72); over(w, soft(w, .4) + .15 + .7 * K * hh, ee, CLOTH, .15)
    hh, ins = rosette(w.x - 21.4, w.z - 17.6, 2.5, 10); over(w, g + .5 + 1.4 * K * hh, np.minimum(ins, 1) * .5, CLOTH, .3)

def part(gap=1.15, keep=None):
    """Clear a dark gap in the ring where the beast breaks through, so that its outline holds."""
    x, z = np.meshgrid(ax, ax); r = np.hypot(x, z); near = nd.distance_transform_edt(~B) * PX; k = (~B) & (near < gap) & (r > R_IN - .9) & (r <= 50); H[k] = 1.3; M[k] = FIELD
    k = (~B) & (r > 50); H[k] = -1; M[k] = NONE

def tf(P, dx=0, dz=0): return [(p[0] + dx, p[1] + dz, *p[2:]) for p in P]
def shift(L, dx, dz): return {k: tf(v, dx, dz) for k, v in L.items()}
def leaf_tuft(x, z, an, L, W): c, s = math.cos(an), math.sin(an); return [(x + c * L * t, z + s * L * t + b, W * r) for t, r, b in ((0, .35, 0), (.25, .8, 0), (.5, 1., -.1), (.78, .7, .1), (1., .06, .5))]
EAR_WIDE = [(18.3, 16.4), (16.4, 20.2), (12.4, 22.6), (7.4, 22.6), (2.6, 19.6), (-.4, 14.6), (-.4, 9.6), (2.0, 5.0), (5.2, 1.2), (8.0, -2.2), (9.8, -2.6), (11.4, .2), (13.6, 4), (16.6, 7), (18.4, 10.6), (18.9, 13.6)]
EAR_WIDE = [(18.5 - (18.5 - p[0]) * .86, p[1]) for p in EAR_WIDE]
EAR_C = [(18.3, 16.4), (16.8, 19.8), (13.8, 21.4), (10.2, 20.6), (7.4, 17.6), (6.0, 13.6), (6.2, 9.2), (7.4, 5), (9.0, 1.8), (10.6, -.8), (12.0, -1.0), (13.2, 1.8), (15.0, 5.1), (17.0, 7.6), (18.4, 10.6), (18.9, 13.6)]
EAR_MID = [(18.3, 16.4), (16.6, 19.6), (13.2, 21.4), (9.0, 21), (5.4, 18), (3.6, 13.6), (3.8, 9.2), (5.6, 5), (7.8, 1.6), (9.8, -1.2), (11.3, -1.4), (12.6, 1.6), (14.8, 5.1), (17.0, 7.6), (18.4, 10.6), (18.9, 13.6)]
# ------------------------------------------------------------------ A: the stride
A = dict(K=1.12, headT=(14, 8, 17.2, 15.2, .20, 1.08), ear=EAR_WIDE, neck=(20, 2), outer=1,
    torso=[(-31, 3), (-30, 9.5), (-26.5, 14.6), (-19.5, 18), (-10, 19.4), (-1, 19.8), (7, 21), (13, 22), (18.5, 18), (21.5, 9), (21, 0), (16, -6), (8, -8), (0, -9.2), (-9, -9.4), (-17, -7.6), (-24, -5), (-30, -2.5)],
    hind=dict(P=[(-14.5, 0), (-14.8, -6), (-16.5, -11.4), (-19.8, -16), (-23, -20.2), (-25, -24), (-25.2, -27), (-24.2, -29.6), (-24.8, -31.2), (-30, -31.6), (-34.2, -30.8), (-35, -28.8), (-33.2, -25), (-31.6, -20.8), (-30.2, -15.4), (-30.8, -9), (-31.6, -2), (-31.2, 5), (-27, 11), (-20, 11), (-15.5, 7)], line=[(-22.5, 6, 8), (-22.7, -6, 7.8), (-23.6, -13, 6), (-26.8, -20, 4.3), (-29.1, -25.5, 4.1), (-29.6, -31, 4.8)], sole=((-34.6, -30.9), (-24.6, -31.4))),
    fhind=dict(P=[(-22, -4), (-19, -11), (-15.5, -16), (-14, -21), (-14.6, -26), (-15.2, -29.4), (-14.3, -31), (-10, -31.2), (-5.5, -31), (-4.7, -29.5), (-5.8, -26), (-6.6, -21.5), (-5.4, -16.5), (-4, -11), (-4, -5)], line=[(-13, -4, 8), (-11.8, -11, 7.3), (-10.4, -16.3, 5.1), (-10.2, -21.5, 3.8), (-10.2, -26, 4.3), (-9.9, -31, 4.7)], sole=((-14.8, -31), (-5, -31))),
    fore=dict(P=[(20.5, 4), (24, -2), (28, -6.6), (31, -10.4), (31.8, -14), (30.6, -18), (30.4, -21), (32.2, -23.8), (31.8, -25.6), (27.6, -26.8), (23.6, -26.4), (22.4, -24.6), (23, -21), (22.8, -17.6), (20, -14.6), (14.5, -12), (9, -8.4), (6.5, -2), (6.5, 5), (10, 11), (17, 11)], line=[(12, 6, 7), (15.5, -2.5, 7.8), (22.4, -9, 6.4), (26.9, -15, 4.4), (26.7, -20.6, 3.8), (27.6, -26.6, 4.3)], sole=((23, -26.2), (32, -25.9))),
    ffore=dict(P=[(17, -5), (15, -11), (12.5, -16), (11, -21), (10.8, -26), (11.8, -29.5), (11, -31), (6.6, -31.2), (2.2, -31), (1.3, -29.5), (2.4, -26), (3.1, -21), (3.4, -16), (4, -10), (5, -5)], line=[(11, -4, 6), (9.6, -10, 5.7), (8, -16, 4.6), (7, -21, 3.9), (6.6, -26, 4.1), (6.6, -31, 4.6)], sole=((1.8, -31), (11.5, -31))),
    trunk=[(29.5, 19.5, 5.2), (33.0, 14.5, 5.2), (36.2, 7.6, 4.7), (37.4, .4, 4.2), (37.2, -6.6, 3.75), (38.4, -13, 3.3), (43, -17, 2.9), (48.2, -15.6, 2.5), (50.4, -11, 2.1), (48.2, -7.2, 1.75), (45.0, -8.6, 1.4)],
    tusk=[(25.0, 4.6, 1.95), (28.6, .8, 1.9), (33.2, -1.6, 1.75), (38.2, -1.2, 1.45), (42.4, 1.8, 1.05), (45.0, 6.6, .3)],
    muscle=[(1., -24, 6, 5, 7, .2), (-.8, -14.5, 5, 2.8, 7, -.15), (.6, -21.5, 14.5, 3.8, 1.8, .35)], hind_m=[(.8, -23, 0, 5, 6)], fore_m=[(1., 12, 4, 4.5, 6), (.6, 21, -6, 3, 4, .8)], crease=[([(-14.4, 4, .5), (-14.4, -1, .5), (-15, -6, .5)], .6), ([(6.4, 1, .5), (7, -4, .5), (9.6, -8.6, .5)], .6)],
    tail=[(-29, 10.6, 1.7), (-32.6, 11.2, 1.45), (-35.6, 8.6, 1.2), (-37.0, 3.8, 1.), (-38.6, -.6, .9)], tuft=leaf_tuft(-38.4, -.2, -2.0, 9.6, 2.5), crupper=[(-19.5, 12.4, 1.15), (-25, 13.0, 1.1), (-29.6, 11, 1.0)],
    cloth=dict(k=.86, top=[(-24, 17.4), (-17, 20.1), (-9, 21.2), (0, 21.6), (8, 22.4)], hem=[(-32, -.2), (-25, -3.2), (-15, -5.4), (-6, -5.6), (6, -3.6)], left=[-17.5, -18.8, -21.4, -25.4], right=[4.6, 5.0, 3.6, .2], sway=-2.4, wave=.6), neckl=[(9.4, 8), (12, 3.2), (15.4, -.2), (19.4, -1.6), (22.6, -.4)], bell=(18.4, -3.0))
# ------------------------------------------------------------------ B: the call
BB = dict(K=1.1, headT=(14, 8, 17.0, 14.6, .42, 1.04), ear=EAR_WIDE, neck=(19, 4), open=True, outer=-1,
    torso=[(-31.6, -3), (-30.8, 3), (-27.5, 9), (-21, 13.6), (-12, 16.6), (-3, 18.8), (5, 21), (11, 22.6), (17.6, 20), (22, 12), (23, 3), (19.5, -4.4), (11, -8), (2, -10.4), (-8, -11.8), (-17, -11), (-25, -9), (-30, -7)],
    hind=dict(P=[(-15, -3), (-15, -9), (-16.2, -14), (-19.2, -18), (-21.3, -22), (-21.6, -26.5), (-20.6, -30.2), (-21.3, -32), (-25.8, -32.2), (-30.4, -32), (-31.1, -30.2), (-30, -26.5), (-28.9, -22.5), (-29, -17), (-30.8, -10), (-31.6, -3), (-28, 6), (-20, 8), (-15.5, 4)], line=[(-23, 2, 8), (-23, -8, 7.6), (-23.2, -15.5, 5.6), (-25, -21.5, 3.8), (-25.8, -26.5, 4.2), (-25.8, -32, 4.8)], sole=((-30.9, -32), (-20.9, -32))),
    fhind=dict(P=[(-20, -8), (-16.5, -14), (-13.7, -19), (-12.9, -24), (-13.6, -28.5), (-14, -30.5), (-13.2, -32), (-9, -32.2), (-4.4, -32), (-3.7, -30.5), (-4.8, -27), (-5.5, -22.5), (-4.5, -17), (-3.5, -10)], line=[(-12, -6, 8), (-10.6, -13, 6.8), (-9.4, -18, 4.8), (-9.2, -23, 3.7), (-9.2, -27.5, 4.4), (-8.9, -32, 4.8)], sole=((-13.7, -32), (-3.9, -32))),
    fore=dict(P=[(22.6, 3), (21.6, -4), (20, -11), (19.6, -15.5), (18, -20), (17.7, -25.5), (18.8, -29.5), (19.4, -30.8), (18.6, -32), (14, -32.2), (9.2, -32), (8.4, -30.5), (9.3, -27), (9.6, -21.5), (8.7, -16.5), (7, -10), (6, -3), (6.5, 6), (11, 12), (18.5, 11)], line=[(14, 4, 8), (13.8, -7, 7), (14, -14, 5.6), (13.8, -21, 4.1), (13.6, -26.5, 4.3), (13.9, -32, 5)], sole=((8.8, -32), (19.1, -32))),
    ffore=dict(P=[(17, 3), (24, .4), (30, -3), (34, -6.4), (35.4, -10), (34.2, -14), (34, -17.4), (35.8, -20), (35.2, -22), (31, -22.8), (27.2, -22), (26.4, -20), (27, -16), (26, -13), (21, -11), (15, -9), (13, -3)], line=[(15, -3, 6), (22, -5, 5.6), (29.2, -7.4, 4.8), (31, -12, 4.), (30.4, -17.4, 3.7), (31.2, -22.6, 4.3)], sole=((26.8, -21.8), (35.5, -22.2))),
    trunk=[(27.0, 21.5, 5.0), (33, 21.2, 5.1), (39.0, 24.0, 4.6), (42.4, 30.2, 4.05), (41.4, 37.2, 3.55), (36.4, 41.6, 3.1), (30.8, 43.2, 2.7), (27.0, 46.6, 2.35), (27.6, 51.4, 2.0), (31.6, 53.0, 1.7), (34.0, 50.6, 1.35)],
    tusk=[(25.6, 3.6, 1.95), (29.4, -1.8, 1.9), (34.6, -5.4, 1.7), (40, -6.2, 1.4), (44.8, -4.2, 1.0), (48.0, -.4, .3)], tusk2=[(27.4, 4.6, 1.7), (31.6, .2, 1.6), (36.8, -2.6, 1.4), (41.6, -2.8, 1.15), (45.8, -.6, .8), (48.4, 3, .25)],
    muscle=[(1., -24.5, 0, 5, 7, .3), (-.8, -14.5, 0, 2.8, 7, -.1), (.6, -23, 9, 3.8, 1.8, .55), (.8, 20, 4, 3.4, 5)], hind_m=[(.8, -23.5, -5, 5, 6)], fore_m=[(1.1, 13.6, 2, 4.6, 7), (.5, 10, -9, 2.6, 3)], crease=[([(-14.8, 1, .5), (-14.8, -4, .5), (-15.4, -9, .5)], .6), ([(6., 1, .5), (6., -4, .5), (7, -9, .5)], .6)],
    tail=[(-29.6, 4.4, 1.7), (-33.0, 4, 1.4), (-35.6, .4, 1.15), (-36.4, -4.4, 1.), (-35.8, -9, .9)], tuft=leaf_tuft(-35.8, -8.8, -1.55, 8.6, 2.0), crupper=[(-19.5, 8.2, 1.15), (-25, 8.0, 1.1), (-30, 5, 1.0)],
    cloth=dict(k=.86, top=[(-26, 11.4), (-19, 15.8), (-10, 18.8), (-2, 20.8), (8, 23.6)], hem=[(-28, -6.5), (-21, -8), (-12, -8.8), (-3, -7.8), (7, -5.4)], left=[-19, -20, -20.8, -21.8], right=[4.4, 4.8, 4.6, 3.8], sway=-.7, wave=.3), neckl=[(8.6, 7), (11.4, 2.4), (15.2, -.8), (19.6, -1.8), (23.2, 0)], bell=(17.4, -3.0))
# ------------------------------------------------------------------ C: out through the ring
CC = dict(K=1.45, headT=(14, 8, 14, 10.5, .06, 1.42), ear=EAR_C, neck=(20, -5), hup=.5, outer=1,
    torso=[(-52, -16), (-52, 4), (-41, 11), (-30, 18.5), (-17, 23.5), (-3, 24.5), (9, 21.6), (21, 17), (27.5, 6), (27, -5), (21, -11.4), (8, -13), (-8, -14), (-24, -16), (-42, -18)],
    hind=shift(dict(P=[(-18, 0), (-16.6, -8), (-16, -15), (-18, -21), (-19.6, -26), (-19.2, -31), (-17.6, -34.6), (-18.6, -37), (-25, -37.4), (-31.6, -37), (-32.4, -34.6), (-31, -29), (-31, -22), (-35, -13), (-39, -4), (-42, 6), (-34, 12), (-22, 9)], line=[(-29, 4, 11), (-27, -8, 10), (-25.2, -17, 7.6), (-25.2, -24, 5.5), (-25.4, -30, 6), (-25, -37, 6.8)], sole=((-32, -37), (-18, -37))), -4, -2),
    ffore=dict(P=[(16, -8), (13, -16), (10.6, -23), (9.4, -29), (9.6, -34), (11.2, -37.4), (10.4, -39.4), (4.4, -39.6), (-1.6, -39.4), (-2.8, -37.4), (-1.2, -33), (-.4, -27), (-1, -20), (-1.5, -12), (0, -6)], line=[(7.4, -6, 9), (6, -14, 7.4), (4.7, -21.5, 5.7), (4.4, -28, 5), (4.4, -33, 5.6), (4.4, -39.4, 6.4)], sole=((-2.2, -39.3), (10.8, -39.3))),
    fore=dict(P=[(26, 2), (27.5, -5), (30.5, -12), (33.6, -18), (34.6, -22.5), (34.4, -27), (36, -31.5), (39, -35), (38.6, -37.4), (33, -39.4), (27, -39.4), (24.8, -37.2), (25.2, -32.5), (24, -27), (20.5, -22.5), (14, -18), (8, -12), (5.6, -3), (6.5, 8), (12, 14), (22, 12)], line=[(15.5, 5, 10), (18.5, -6, 9.6), (25.6, -17, 7.2), (29.2, -24.5, 5.3), (30.2, -31.5, 5.4), (32, -39.4, 6.6)], sole=((26, -39.4), (38.8, -37.6))),
    trunk=[(30.2, 17.4, 6.6), (35.4, 11.2, 6.7), (40.6, 3.0, 6.0), (43.6, -5.6, 5.2), (43.0, -13.6, 4.5), (38.2, -18.2, 3.9), (32.9, -16.0, 3.3), (32.4, -10.4, 2.7), (36.2, -8.6, 2.1), (37.6, -11.2, 1.6)],
    tusk=[(25.0, 4.4, 1.9), (28.2, .6, 1.9), (32.4, -1.8, 1.75), (37.2, -1.6, 1.5), (41.6, 1.2, 1.1), (44.3, 6.4, .3)],
    muscle=[(-1., -17, 4, 3.4, 9, -.1)], hind_m=[(1., -28, 0, 7, 8)], fore_m=[(1.3, 16, 3, 6, 8), (.6, 11, -12, 3.4, 4)], crease=[([(-17, 6, .5), (-16.6, -4, .5), (-15.8, -13, .5)], .8), ([(5.6, 2, .5), (5.6, -5, .5), (7.4, -12.6, .5)], .8)],
    cloth=dict(k=1.12, top=[(-52, 5.4), (-41, 12.3), (-30, 19.9), (-17, 25), (-3, 26), (12, 22)], hem=[(-52, -14), (-36, -12), (-20, -10.6), (-6, -9.2), (6, -6.6)], left=[-52, -52, -52, -52], right=[4.6, 5.0, 3.6, .6], sway=-1.2, wave=.4), neckl=[(6.6, 4), (10, -2.4), (15, -7), (21, -9), (27, -7)], bell=(17.4, -10.6))

def grown(d, f, cx, cz, dx=0, dz=0):
    """The whole beast made larger about (cx, cz) and moved."""
    P = lambda p: (cx + (p[0] - cx) * f + dx, cz + (p[1] - cz) * f + dz, *[v * f for v in p[2:]]); o = dict(d); o['K'] = d['K'] * f; T = d['headT']; o['headT'] = (T[0], T[1], *P(T[2:4])[:2], T[4], T[5] * f)
    for k in ('torso', 'trunk', 'tail', 'tuft', 'crupper', 'neckl'):
        if k in d: o[k] = [P(p) for p in d[k]]
    for k in ('neck', 'bell'): o[k] = P(d[k])
    for k in ('hind', 'fore', 'fhind', 'ffore'):
        if k in d: o[k] = {a: [P(p) for p in b] for a, b in d[k].items()}
    for k in ('muscle', 'hind_m', 'fore_m'): o[k] = [(m[0], *P(m[1:3])[:2], m[3] * f, m[4] * f, *m[5:]) for m in d.get(k, ())]
    o['crease'] = [([P(p) for p in a], b) for a, b in d['crease']]; c = dict(d['cloth']); c['k'] *= f; c['top'] = [P(p) for p in c['top']]; c['hem'] = [P(p) for p in c['hem']]
    for k in ('left', 'right'): c[k] = [P((v, 0))[0] for v in c[k]]
    o['cloth'] = c; return o

def cavity():
    s = 1; h = H; occ = np.zeros(h.shape, np.float32); nb = 16
    for k in range(nb):
        a = 2 * math.pi * k / nb; best = np.zeros(h.shape, np.float32)
        for d in (.16, .32, .5, .8, 1.3, 2, 3, 4.5, 7): i, j = int(round(d / PX * math.sin(a))), int(round(d / PX * math.cos(a))); L = max(math.hypot(i, j) * PX, PX); best = np.maximum(best, (nd.shift(h, (i, j), order=0, mode='nearest') - h) / L)
        occ += best / np.sqrt(1 + best * best)
    occ /= nb; fine = (nd.gaussian_filter(H, .2 / PX) - H) / .12; mid = (nd.gaussian_filter(H, .6 / PX) - H) / .4; return np.clip(1.15 * occ + .3 * np.clip(fine, 0, 1) + .25 * np.clip(mid, 0, 1), 0, 1).astype(np.float32), (np.clip(-.55 * fine - .5 * mid, 0, 1) * np.clip(1 - 1.6 * occ, 0, 1)).astype(np.float32)

def build(kind):
    ring(kind)
    if kind == 'A': ledge(-30.6); open_lotus(-37.6, .62); beast(grown(A, 1.08, 0, -31, -1.2, 0))
    if kind == 'B': sun(0, -9, 23, 26, -32); ledge(-31.6); beast(grown(BB, 1.05, 0, -32, -1.6, 0))
    if kind == 'C':
        h0, m0 = H.copy(), M.copy(); beast(CC); x, z = np.meshgrid(ax, ax); r = np.hypot(x, z); k = (r > R_IN + .05) & (x < -8); H[k] = h0[k]; M[k] = m0[k]; B[k] = False     # on the left the ring lies before the beast
    part()

def look(path, C):
    from PIL import Image
    gz, gx = np.gradient(H, PX); n = np.dstack([-gx, -gz, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2)[..., None]; l = np.array([-.75, .62, .62]); l /= np.linalg.norm(l); hv = (l + [0, 0, 1]) / np.linalg.norm(l + [0, 0, 1]); sh = np.ones(H.shape, bool)
    for k in range(1, 60): t = k * .2; sh &= nd.shift(H, (-round(t * .62 / PX), round(t * .75 / PX)), order=0, mode='nearest') <= H + t * .62 + .12
    l2 = np.array([.8, -.1, .5]); l2 /= np.linalg.norm(l2); v = (.12 + .85 * np.clip(n @ l, 0, 1) * nd.gaussian_filter(sh.astype(np.float32), 1) + .16 * np.clip(n @ l2, 0, 1)) * (1 - .75 * C) + .5 * np.clip(n @ hv, 0, 1) ** 26 * sh
    col = np.array([(.16, .11, .09), (1, .72, .32), (1, .80, .42), (.92, .64, .28), (.42, .05, .04), (1, .93, .78), (.13, .09, .07)])[M] * v[..., None]; Image.fromarray((np.clip(col[::-1], 0, 1) ** (1 / 1.9) * 255).astype(np.uint8)).resize((1400, 1400), Image.LANCZOS).save(path)
if __name__ == '__main__':
    build(sys.argv[1]); C, W = cavity(); np.savez(sys.argv[2], H=H, M=M, C=C, W=W, B=B); print(sys.argv[1], H.min(), H.max())
    if len(sys.argv) > 3: look(sys.argv[3], C)
