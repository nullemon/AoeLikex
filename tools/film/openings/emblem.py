"""The sign of Age of India, "The call": the golden elephant with raised trunk before the red sun, as a gilt relief in two halves for the royal gate.

    python3 emblem.py                     builds emblem.npz beside this file from nothing (N=1000 points from middle to rim)
    import emblem; left, right = emblem.build(diameter=3.4)      in Blender: two objects with materials, ready to hang on the leaves

How it is made: one field of heights, like a cast relief. Every limb is an outline drawn by hand and blown up (Poisson's equation inside the outline gives a round
section); limbs grow together with a soft maximum; ear, cloth, harness and tusks are laid over with an edge. The field is thinned to a mesh with its true outline, cut at x = 0 and closed.
Measures while modelling: u = 1/100 of the ring's diameter; x to the right, z up, h towards the looker. Everything is our own modelling. More: EMBLEM.md.
"""
import os, sys, math
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__))
N = int(os.environ.get('N', 1000)); PX = 50. / N; EXT = 60.; NX = int(round(EXT / PX))
FIELD, SKIN, CLOTH, FRAME, RED, IVORY, NONE, SUN, WOVEN, EYE = range(10)      # what a point is made of
PLAIN = 0                                  # 0 the real thing; 1 and 2: simpler, for icons
ax = (np.arange(2 * NX + 1) - NX) * PX
H = np.zeros((2 * NX + 1,) * 2, np.float32); M = np.zeros(H.shape, np.uint8); B = np.zeros(H.shape, bool); DB = np.full(H.shape, -9., np.float32); BEAST = [False]
R_IN = 41.0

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
    up = lambda f: nd.map_coordinates(f, np.mgrid[0:d.shape[0], 0:d.shape[1]].reshape(2, -1) / step, order=1, mode='nearest').reshape(d.shape)
    g = up(nd.gaussian_filter(g[tuple(nd.distance_transform_edt(~m, return_distances=False, return_indices=True))], .8)); t = smooth(.5, 1.6, d); return np.sqrt(np.clip(g * np.clip(d, 0, None) * (1 - t) + t * nd.gaussian_filter(up(2 * u), .15 / w.dx), 0, None))      # by the edge its true distance, inside the smooth dome

def along(w, P, step=.06):
    """across (signed), length along, radius, whole length, lengths at the drawn points"""
    C = spline(P, step=step); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]; q = np.c_[w.x.ravel(), w.z.ravel()]; d, i = cKDTree(C[:, :2]).query(q, workers=3); T = np.gradient(C[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    q = q - C[i, :2]; cr = T[i, 0] * q[:, 1] - T[i, 1] * q[:, 0]; d = np.where((i > 0) & (i < len(C) - 1) & (d < .6), np.abs(cr), d); sg = np.sign(cr); t = s[i] + (T[i] * q).sum(1); return (d * sg).reshape(w.shape), t.reshape(w.shape), C[i, 2].reshape(w.shape), s[-1], [s[np.argmin(np.hypot(C[:, 0] - p[0], C[:, 1] - p[1]))] for p in P]
def on_line(P, f=None, s0=None):
    """point, direction at a share or a length of a line"""
    C = spline(P); s = np.r_[0, np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]; v = f * s[-1] if s0 is None else s0; T = np.gradient(C[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; g = lambda a: float(np.interp(v, s, a)); return g(C[:, 0]), g(C[:, 1]), g(T[:, 0]), g(T[:, 1]), s[-1]

def noise(x, z, size, seed, oct=1):
    r = np.random.default_rng(seed); out = 0; a = 1.
    for k in range(oct): g = r.normal(size=(96, 96)); out = out + a * nd.map_coordinates(g, [(z / size + 48.3) % 96, (x / size + 48.7) % 96], order=3, mode='wrap'); size = size / 2.03; a *= .5
    return out
def cells(x, z, size, seed, jit=.42):
    r = np.random.default_rng(seed); a, b = x / size, z / size; I, J = np.meshgrid(np.arange(int(a.min()) - 3, int(a.max()) + 3), np.arange(int(b.min() / .92) - 3, int(b.max() / .92) + 3)); P = np.c_[(I + (J % 2) * .5).ravel(), J.ravel() * .92] + r.uniform(-jit, jit, (I.size, 2)); d, _ = cKDTree(P).query(np.c_[a.ravel(), b.ravel()], k=2, workers=3); return smooth(0, .62, (d[:, 1] - d[:, 0])).reshape(x.shape)

def over(w, h, d, mat, groove=0., gw=.35, only=None):
    a = smooth(-.75 * w.dx, .75 * w.dx, d)
    if only is not None: a = a * only
    if groove: H[w.s] -= groove * np.exp(-np.clip(-d, 0, None) / gw) * (d < .5 * w.dx) * (B[w.s] if BEAST[0] else 1)
    H[w.s] = H[w.s] * (1 - a) + h * a; M[w.s] = np.where(a > .5, mat, M[w.s])
    if BEAST[0]: B[w.s] |= a > .5; DB[w.s] = np.maximum(DB[w.s], d * w.k if only is None else np.minimum(d * w.k, DB[w.s]))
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
def ring():
    """Rim, a band of beads on red, a rope, and the matted ground."""
    x, z = np.meshgrid(ax, ax); r = np.hypot(x, z); a = np.arctan2(z, x); h = 1.0 + .5 * (np.clip(r, 0, R_IN) / R_IN) ** 4 + .05 * noise(x, z, 6, 11, 2) + (0 if PLAIN else matting(x, z)); m = np.full(r.shape, FIELD, np.uint8)
    def torus(rc, b, hb, hh, tw=0):
        nonlocal h, m
        u = (r - rc) / b; k = np.abs(u) < 1; s = dome(u * .98)
        if tw: s = s * (.55 + .45 * dome((((a * tw / (2 * np.pi)) + u * .5) % 1 - .5) * 1.95))
        h = np.where(k, hb + hh * s, h); m = np.where(k, FRAME, m)
    band = r > R_IN; h = np.where(band, 2.0, h); m = np.where(band, FRAME, m)
    if PLAIN == 3: h = np.where(r > 45, 1.3, h); m = np.where(r < 46.4, SUN, FRAME); torus(47.9, 2.1, 1.3, 4.6)
    elif PLAIN: torus(45.5, 4.5, 1.6, 4.4)
    else:
        torus(41.2, .32, 2.0, .7); torus(42.55, 1.08, 2.0, 2.3, tw=104); k = (r > 43.7) & (r < 46.7); h = np.where(k, 2.2, h); m = np.where(k, RED, m)
        n = 108; t = ((a * n / (2 * np.pi)) % 1 - .5) * 2 * np.pi * 45.2 / n; d = np.hypot(r - 45.2, t) / 1.1; k = d < 1; h = np.where(k, 2.2 + 1.35 * dome(d), h); m = np.where(k, FRAME, m); torus(43.85, .28, 2.9, .5); torus(46.6, .28, 2.9, .5); torus(48.4, 1.6, 2.2, 2.6); u = np.abs(r - 48.4); h = h - .16 * bell(u - 1.02, .1) * band
    off = r > 50; H[:] = np.where(off, -1., h); M[:] = np.where(off, NONE, m)

def ledge(z0, water=True):
    w = Win(-R_IN, z0 - 14, R_IN, z0 + 1.); r = np.hypot(w.x, w.z); inn = R_IN + .1 - r; m = (inn > 0) & (w.z < z0 - .5); H[w.s] = np.where(m, 1.25, H[w.s]); M[w.s] = np.where(m, RED, M[w.s]); q = (z0 - w.z) / 2.4; e = np.minimum(np.minimum(z0 - w.z, w.z - z0 + 2.4), inn); over(w, 3.1 + .7 * dome((q - .3) / .32) + .3 * dome((q - .82) / .16), e, FRAME)
def open_lotus(z0, k=1.):
    for s in (-1, 1):
        for cx, dz, L, W, an, kd in ((7.5, 0, 6.2, 1.9, .42, 'bud'), (13.2, .9, 6.0, 1.5, .18, 'leaf')): w = Win(s * cx - 8, z0 - 8, s * cx + 8, z0 + 8); e, h = blade(w, s * cx * k, z0 + dz, math.pi / 2 - s * (math.pi / 2 - an), L * k, W * k, kd); over(w, 1.7 + 1.2 * h, np.minimum(e, R_IN - .4 - np.hypot(w.x, w.z)), FRAME, .15)
    for a_, L, W, up in ((1.25, 6.2, 1.5, .8), (.85, 6.6, 1.65, 1.1), (.44, 6.9, 1.75, 1.4), (0, 7.1, 1.9, 1.9)):
        for s in ((-1, 1) if a_ else (1,)): w = Win(-9, z0 - 3, 9, z0 + 9); e, h = blade(w, 0, z0 - 1.2, math.pi / 2 - s * a_, L * k, W * k); over(w, 1.7 + up * h, np.minimum(e, R_IN - .4 - np.hypot(w.x, w.z)), FRAME, .2)
def sun(cx, cz, R, n, floor, L):
    """The round red sun behind the whole beast, with evenly spread rays: long lotus petals, all of nearly one length."""
    w = Win(-R_IN, floor, R_IN, R_IN); dx, dz = w.x - cx, w.z - cz; r = np.hypot(dx, dz); a = np.arctan2(dz, dx); inn = R_IN + .1 - np.hypot(w.x, w.z); r0 = R + .5
    def ray(off, r1, share, W, tip):
        st = 2 * np.pi / n; ac = (np.floor(a / st + .5 - off) + off) * st; c, s = np.cos(ac), np.sin(ac); cu = cx * c + cz * s; far = -cu + np.sqrt(np.maximum(cu ** 2 - cx * cx - cz * cz + (R_IN - .7) ** 2, 0)); far = np.minimum(far, np.where(s < -.05, (cz - floor - .7) / np.maximum(-s, .05), 99)); far = r0 + (np.minimum(far, r0 + L) - r0) * share
        p, q = r * np.sin(a - ac), r * np.cos(a - ac); v = np.clip((q - r1) / np.maximum(far - r1, 1), 0, 1); hw = W * (.58 + .42 * np.sin(np.pi * np.clip(v / .84, 0, 1))) * np.clip(1 - v ** tip, 0, 1) ** .8; return np.where((q > r1) & (q < far), np.minimum(hw - np.abs(p), q - r1), -9.), p, hw, v
    if not PLAIN:
        e, p, hw, v = ray(.5, r0 + 4.6, .88, .62, 2.2); over(w, 1.6 + .75 * dome(p / np.maximum(hw, .05)), np.minimum(e, inn), FRAME)
    if PLAIN < 2:
        e, p, hw, v = ray(0., r0, 1., np.pi * r0 / n * 1.10, 2.8); lw = .40 if not PLAIN else .75; over(w, 1.6 + .45 * dome(np.clip(p / np.maximum(hw, .05), -1, 1)) - .0 * v, np.minimum(e, inn), RED)
        lip = dome(np.clip((e - lw) / lw, -1, 1)); vein = dome(p / .24) * (e > 1.) * (v < .82) * (PLAIN == 0); k = (e > 0) & (inn > 0) & ((lip > 0) | (vein > 0)); H[w.s] = np.where(k, 1.85 + .85 * np.maximum(lip, .7 * vein), H[w.s]); M[w.s] = np.where(k, FRAME, M[w.s])
    fl = 0 if PLAIN else .06 * np.abs(((a * 72 / (2 * np.pi)) % 1) - .5) * 2 * smooth(3, 12, r); over(w, 1.7 + .9 * dome(r / R * .98) - fl, np.minimum(R - r, inn), SUN); rw = .95 if not PLAIN else 1.3; over(w, 2.1 + 1.2 * dome((r - R) / rw), np.minimum(rw - np.abs(r - R), inn), FRAME)

# ------------------------------------------------------------------ the beast
def wander(t, u, x, z, pitch, seed):
    """Creases across a limb, as hide has them: they wander, start and end where they like and are never evenly spaced."""
    ph = (t + .55 * (1 - u * u) + .30 * u + 1.15 * noise(x, z, 5.2, seed) + .32 * noise(x, z, 1.5, seed + 1)) / pitch; k = np.abs((ph % 1) - .5) * 2; row = np.floor(ph); return smooth(.58, 1., k) * smooth(-.35, .75, noise(x * .55 + row * 7.3, z * .25 + row * 3.1, 1.9, seed + 2))
def leg(w, L, top, K, near, seed):
    """L: P outline, line (hip, thigh, knee, shank, ankle, sole), sole (heel, toe). K = size of the beast."""
    d = inside(w, L['P']); q = blow(w, d); h = top * np.tanh(1.02 * q / top); a, t, r, Ln, s = along(w, L['line']); u = np.clip(a / r, -1, 1); x, z = w.x, w.z; f = 1. if near else .7; D = np.clip(d, 0, None)
    h += f * K * .8 * bell(t - s[2], 2.2 * K) * bell(u - .25, .7); h -= f * K * .45 * bell(t - s[3] + .5, 1.8 * K) * bell(u + .35, .5); h += f * K * .35 * bell(t - s[3] - .3, 2.4 * K) * bell(u - .15, .25); h += f * K * .45 * bell(t - s[5] + 2 * K, 1.7 * K) * smooth(0, 1.4 * K, d)
    if not PLAIN:
        band = smooth(s[1] + 1, s[2] - .5, t) * smooth(s[5] - 1.9 * K, s[5] - 3.2 * K, t); strong = .22 + .78 * (bell(t - s[2] - 2.6 * K, 1.9 * K) + bell(t - s[2] + 2.8 * K, 1.8 * K) + .8 * bell(t - s[4] + 2 * K, 1.5 * K)).clip(0, 1); h -= f * K * (.34 * wander(t / K, u, x / K, z / K, 1.55, seed) * strong + .11 * wander(t / K, u, x / K, z / K, .8, seed + 7) * (.4 + .6 * strong)) * band * smooth(0, .9, D)
    (x0, z0), (x1, z1) = L['sole']; LL = math.hypot(x1 - x0, z1 - z0); cx, cz = (x1 - x0) / LL, (z1 - z0) / LL; A = ((x - x0) * cx + (z - z0) * cz) / K; Bb = (-(x - x0) * cz + (z - z0) * cx) / K; LK = LL / K
    for c0, rw in ((.40, .98), (.62, .98), (.81, .84), (.955, .58)):               # nails: low flat half moons at the edge of the sole
        e = np.where(Bb > .12, 1 - np.hypot((A - c0 * LK) / rw, (Bb - .12) / 1.12), -9.); on = smooth(0, .10, e) * smooth(.02, .16, d); h = h - f * K * .13 * bell(e, .11) * smooth(0, .3, d) + on * f * K * (.17 + .06 * dome((A - c0 * LK) / rw))
    return d, h, a, t, r, s, u

def anklet(w, L, g, K, low):
    if PLAIN > 1: return
    d, h, a, t, r, s, u = g; t0 = s[4] - 1.6 * K; b = soft(w, .5 * K); f = .75 if low else 1.
    for dt, tw in ((0, 1), (1.15 * K, 0)):
        v = (t - t0 - dt - .7 * K * (1 - u * u)) / (.56 * K); e = np.minimum((1 - np.abs(v)) * .56 * K, np.minimum(d + .28 * K, r * 1.6 - np.abs(a))); hh = .8 * K * f * dome(v * .97) * smooth(-.35 * K, .5 * K, d)
        if tw: hh = hh * (.62 + .38 * dome(((u * 3.5 + v * .4) % 1 - .5) * 1.95))
        over(w, b + .1 + hh, e, CLOTH, .2, .25)
    for uu in np.linspace(-.8, .8, 5 if not PLAIN else 0):
        sl = t0 + 2.45 * K + .75 * K * (1 - uu * uu); px, pz, tx, tz, _ = on_line(L['line'], s0=sl); rr = float(np.interp(sl, s, [p[2] for p in L['line']])); X, Z = px - tz * uu * rr, pz + tx * uu * rr; j = w.at(X, Z); R = .72 * K; b0 = float(b[j]); bead(X, Z, R, b0 + .05, CLOTH, .95 * f); ww = Win(X - R, Z - R, X + R, Z + R); H[ww.s] -= .22 * K * bell(ww.z - Z + .1 * K, .09 * K) * (np.hypot(ww.x - X, ww.z - Z) < R * .9)

HEAD = [(10.5, 16.8), (12.6, 20.8), (15.4, 23.9), (18.2, 25.1), (20.7, 24.4), (22.3, 23.3), (24.5, 23.2), (26.5, 21.4), (27.5, 18.6), (28.2, 15.8), (29.8, 12.6), (31.1, 8.6), (31.4, 4), (28.4, 1.4), (26.2, .8), (25.2, -.9), (22.8, -2), (19.6, -.8), (16.4, 1.2), (12.8, 3), (10.2, 9)]
HEAD_OPEN = HEAD[:12] + [(31.0, 5), (29.9, 2.9), (28.4, 1.5), (27.4, .3), (27.7, -1.2), (28.3, -2.7), (27.6, -3.6), (25.9, -3.7), (23.4, -3.9), (20.6, -3.3), (17.6, -1.4), (14.8, 1.2), (12.4, 3.8), (10.2, 9)]
MOUTH = [(24.5, .3), (26.2, 1.3), (28.2, 2.0), (29.8, 1.6), (29.4, -.6), (28.6, -2.0), (27.4, -1.75), (25.8, -.7)]

def paint_skin(w, S, D, seed, k=1.):
    x, z = w.x, w.z; c1 = cells(x + .3 * noise(x, z, 2.5, seed), z + .3 * noise(x, z, 2.5, seed + 1), .60, seed + 2); c2 = cells(x + .2 * noise(x, z, 1.7, seed + 4), z * 1.25, .30, seed + 3); return S - k * (0 if PLAIN else (.010 * (1 - c1) + .005 * (1 - c2)) * smooth(-1.4, .6, noise(x, z, 6, seed + 9))) * smooth(.1, .8, D)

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
    if not PLAIN:
        for P, dep in d['fold']: a, t, r, L, _ = along(w, P); f = smooth(0, .35 * L, t) * smooth(L, .55 * L, t); a = a + .25 * noise(x, z, 3, 55); S += (S > zero) * f * dep * K * (.55 * bell(np.abs(a) - 1.0 * K, .75 * K) - bell(a, .33 * K))
        S -= (S > zero) * .06 * K * wander(z * .8 + x * .55, 0 * x, x, z, 3.1, 131) * smooth(1.5, 4, dt)
    S = paint_skin(w, S, D, 91) + .06 * noise(x, z, 6.5 * K, 95, 1); nx, nz = d['neck']; S -= .04 * wander((x - nx) * .9 + (z - nz) * .3, 0 * x, x, z, 2.0, 97) * G(1, nx, nz, 5 * K, 7 * K); over(w, base + .5 + S, D, SKIN, .3)
    for n in ('hind', 'fore'): anklet(w, d[n], legs[n], K, False)
    if 'crupper' in d: studs(w, d['crupper'], K)
    cloth(w, d['cloth']); necklace(w, d); head(d); BEAST[0] = False

def studs(w, P, K):
    if PLAIN: return
    a, t, r, L, _ = along(w, P); q = np.abs(a) / r; n = 1.5 * K; over(w, soft(w, .5) + .4 + .3 * dome((q - .82) / .2) + .5 * dome(np.hypot(a, (t % n) - n / 2) / (.52 * K)), np.where((t <= 0) | (t >= L), -9, r - np.abs(a)), CLOTH, .15)

def cloth(w, c):
    """c: top [(x, z)], hem [(x, z)], left and right edge as x at v = 0, .33, .67, 1; k size of the pattern"""
    x, z = w.x, w.z; k = c['k']; V = [0, .33, .67, 1.]; f = lambda P: np.interp(x, *zip(*[(p[0], p[1]) for p in spline(P)])); zt, zb = f(c['top']), f(c['hem']); v = (zt - z) / (zt - zb); from scipy.interpolate import PchipInterpolator as PI; vv = np.clip(v, 0, 1); xl, xr = PI(V, c['left'])(vv), PI(V, c['right'])(vv)
    el, er, eb, et = x - xl, xr - x, (z - zb), zt - z; e = np.minimum(np.minimum(el, er), np.minimum(eb, et)); b = np.maximum(soft(w, 1.3) + .6, 4.4 - 2.4 * smooth(1.4, 0, et)); wv = np.sin((x - xr) / (5.6 * k) * 2 * np.pi + 1.2 * v); b = b + c.get('wave', .3) * smooth(.3, 1, v) * wv
    X = (x - xr + 12 * k) / k; Z = (z - zb * .5) / k; ed = np.minimum(np.minimum(el, er), eb) / k; vert = np.minimum(el, er) < eb; hh = np.abs(zt - zb).mean() / k; s = np.where(vert, v * 26, X); p = np.zeros(x.shape); g = np.zeros(x.shape, bool)
    def add(q, on): nonlocal p, g; p = np.where(on, np.maximum(p, q), p); g |= on
    add(.55 * dome((ed - .42) / .42), ed < .84); n = 1.45; dd = np.hypot(ed - 1.62, ((s / n) % 1 - .5) * n) / .62; add(.6 * dome(dd), dd < 1); add(.4 * dome((ed - 2.55) / .22), np.abs(ed - 2.55) < .22)
    pw = 2.2; q = (s / pw) % 1 - .5; t = (ed - 2.95) / 2.5; wd = np.sin(np.pi * np.clip(t, 0, 1) ** .7) * .44; on = (t > 0) & (t < 1) & (np.abs(q) < wd); kk = np.clip(q / np.maximum(wd, .02), -1, 1); add(.2 + .5 * dome(kk * .96) - .28 * bell(np.abs(kk) - .6, .14), on); add(.42 * dome((ed - 5.75) / .24), np.abs(ed - 5.75) < .24)
    if PLAIN > 1: p[:], g[:] = .6, True; q0 = (np.abs(ed - 3.4) < 1.5) & (PLAIN == 2); g[q0] = False; p[q0] = 0
    inn = (ed > 6.1) & (PLAIN < 2); P = 6.8; A, Bb = X / P, Z / P; f1, f2 = A + Bb - .5, A - Bb - .5; d1, d2 = (f1 - np.round(f1)) * P / 2 ** .5, (f2 - np.round(f2)) * P / 2 ** .5
    for a, o in ((d1, f2), (d2, f1)): tt = (o * 8 % 1 - .5) * P / 2 ** .5 / 8; dd = np.hypot(a, tt) / .27; add(.36 * dome(dd), inn & (dd < 1))
    kn = np.hypot(d1, d2) / .62; add(.2 + .4 * dome(kn), inn & (kn < 1)); cx, cz = (np.floor(f1) + np.floor(f2) + 2) * P / 2, (np.floor(f1) - np.floor(f2)) * P / 2; rh, ins = rosette(X - cx, Z - cz, 1.85, 10, .31); add(.15 + .75 * rh, inn & (ins > 0))
    over(w, b + p * k ** .5, e, CLOTH, .4, .4); red = (e > 0) & ~g; M[w.s] = np.where(red, WOVEN, M[w.s])
    x0, x1 = c['left'][-1], c['right'][-1]; n = int((x1 - x0) / (3.5 * k)); fh = lambda q: float(np.interp(q, *zip(*[(p_[0], p_[1]) for p_ in spline(c['hem'])])))
    if PLAIN > 1: return
    for i in range(n + 1): q = x0 + (x1 - x0) * (i + .3) / (n + .6); tassel(q, fh(q), 4.3 * k * (1 + .05 * math.sin(i * 2.1)), 1.3 * k, c.get('sway', 0) + .15 * math.sin(i * 1.7))
def tassel(x0, z0, L, W, sway):
    w = Win(x0 - 1.4 - abs(sway) - W, z0 - L - .6, x0 + 1.4 + abs(sway) + W, z0 + .5); v = (z0 - w.z) / L; c = (w.x - x0 - sway * np.clip(v, 0, 2) ** 1.5) / W; wd = np.interp(v, [0, .08, .16, .30, .36, .44, .8, 1.], [.30, .5, .80, .84, .48, .66, 1., .9]); e = np.where((v < 0) | (v > 1 + .04 * np.sin(c * 9)), -9., (wd - np.abs(c)) * W)
    under = soft(w, 1.5); over(w, under + .25 + .85 * dome(c / np.maximum(wd, .1)) - .2 * v + np.where(v > .42, .14 * np.sin(c * 2 * np.pi * 1.6), 0) + .3 * dome((v - .38) / .05), e, CLOTH, .35, .3)

def necklace(w, d):
    if PLAIN > 2: return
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
    fade = smooth(.04, .16, tn); tr -= (PLAIN < 3) * fade * np.clip(r, 1.2, 4) / 4 * (.62 * smooth(.5, 1, k) + .12 * smooth(.6, 1, k2)) * (.4 + .6 * smooth(-.9, .3, u_o)) * smooth(0, .5, e); tr += .16 * r * bell(u_o + .72, .16) * fade * smooth(0, .4, e)
    F = smax(np.where(dH > 0, h, zero), tr, 1.0); D = np.maximum(dH, e); rr = np.hypot(x - 24.2, (z - 11.9) * 1.15); an2 = np.arctan2(z - 11.9, x - 24.2); F -= .2 * smooth(1.6, 2.1, rr) * smooth(4.8, 2.4, rr) * smooth(.5, 1, np.abs((rr / .8 + .3 * noise(x, z, 1.5, 81)) % 1 - .5) * 2) * (.35 + .65 * bell(np.abs(an2) - 2.2, .9) + .4 * bell(an2 + 1.4, .7)).clip(0, 1); F = paint_skin(w, F, D, 191, .8); over(w, base + K * F, D, SKIN, .5, .6)
    # the open mouth: a dark hollow, the tongue in it, the rolled lower lip
    if not PLAIN:
        e = np.minimum(inside(w, MOUTH), D + .3); h0 = soft(w, .5); over(w, base + K * (1.2 + .5 * smooth(1.5, 0, e)), e, FIELD, 0)
        a, t, r, L, _ = along(w, [(25.2, -.5, .4), (26.6, -1.0, .62), (27.9, -1.5, .45)]); over(w, base + K * (1.7 + 1.2 * r * dome(a / r)), np.minimum(r - np.abs(a), e + .3), RED, .2)
    a, t, r, L, _ = along(w, [(24.3, .2, .34), (26.0, -1.1, .50), (27.5, -2.2, .52), (28.2, -2.75, .34)]); f = smooth(-.5, .5, t) * (D > 0); H[w.s] += f * K * (.75 * bell(a / r, .95) * smooth(.05, .5, D + .35) - .28 * bell(a + 1.05, .30) * smooth(L, .4 * L, t))
    if not PLAIN:                                   # the cheek's soft folds running back from the corner of the mouth
        for P, q in (([(24.6, .4, 1), (23.0, -.5, 1), (21.8, -2.2, 1)], .30), ([(23.4, 1.4, 1), (21.4, .4, 1), (19.9, -1.4, 1)], .20), ([(27.0, -2.9, 1), (25.4, -2.5, 1), (23.8, -2.5, 1)], .16)): a, t, r, L, _ = along(w, P); f = smooth(0, .3 * L, t) * smooth(L, .5 * L, t) * (D > .1); H[w.s] += f * q * K * (.5 * bell(np.abs(a) - .75, .5) - bell(a, .26))
    eye(T); ear(d, T); headband(T); tusk(T, d['tusk'], K, 6.6 + d.get('hup', 0) + 1.2 * (K - 1))
    w = Win(17, -6, 36, 14, T); x, z = w.x, w.z; C, C2 = d['tusk'][:2]; LL = math.hypot(C2[0] - C[0], C2[1] - C[1]); ux, uz = (C2[0] - C[0]) / LL, (C2[1] - C[1]) / LL; t = (x - C[0]) * ux + (z - C[1]) * uz; a = -(x - C[0]) * uz + (z - C[1]) * ux; b0 = 6.7 + d.get('hup', 0); rr = np.interp(t, [-5, -2, 1, 3], [1.2, 2.1, 2.65, 2.7]); u = a / rr; tc = t - 1.0 * (1 - np.clip(u, -1, 1) ** 2)
    sl = np.where((np.abs(u) < 1) & (tc < 1.6), b0 + K * (2.5 * dome(u) * smooth(-6, -.5, t) - 2.2 * smooth(-1, -6, t)), -9.)
    if not PLAIN:
        for c, q, wd in ((.35, .42, .26), (-.75, .34, .26), (-1.95, .24, .28)): sl = sl - K * q * bell(tc - c + .18 * noise(x, z, 1.6, 141), wd) * smooth(1, .75, np.abs(u))      # skin pushed together behind the rim
    iv = M[w.s] == IVORY; H[w.s] = np.where(iv, np.maximum(H[w.s], sl), smax(H[w.s], sl, 1.3 * K)); M[w.s] = np.where((sl > H[w.s] - .3) & (sl > 0), SKIN, M[w.s]); v = (tc - 1.45) / .62; over(w, b0 + K * (2.55 * dome(u * .96) + .15 + .55 * dome(v)), np.minimum((1 - np.abs(v)) * .62 - .55 * smooth(.70, 1.05, np.abs(u)), (1.03 - np.abs(u)) * rr), SKIN, .45, .4)

def eye(T):
    """An elephant's eye: small, dark and round, no white; a heavy hood of wrinkled lid above, long lashes, folds and a soft bag below."""
    w = Win(17, 5, 32, 19, T); K = w.k; q = 1.2; a0 = -.30; X, Z = (w.x - 24.35) / q, (w.z - 11.7) / q; a = X * math.cos(a0) + Z * math.sin(a0); b = -X * math.sin(a0) + Z * math.cos(a0); x, z = w.x, w.z; h = H[w.s].copy(); wob = .07 * noise(x, z, 1.3, 151)
    h -= K * .75 * np.exp(-(a / 2.4) ** 2 - ((b + .1) / 1.7) ** 2); lid = .74 * np.clip(1 - (a / 1.06) ** 2, 0, None) ** .8 - .02; low = -.66 * np.clip(1 - (a / 1.06) ** 2, 0, None) ** .8 - .02; e = np.minimum(lid - b, b - low) * (np.abs(a) < 1.06) - (np.abs(a) >= 1.06); k = smooth(-.03, .06, e)
    dk = h + K * (.72 * dome(np.hypot(a, b) / 1.18) - .28); h = h * (1 - k) + dk * k; M[w.s] = np.where(k > .5, EYE, M[w.s]); o = 1 - k; aw = np.abs(a - .05); up = .72 - .48 * a * a; dn = -.68 + .40 * a * a                     # the lids go on beyond the corners as folds
    U, D_ = b - up - wob, dn - b - wob; hood = smooth(2.1, .8, aw); h += o * K * (.80 * bell(U - .20, .22) * hood - .42 * bell(U - .52, .085) * hood + .46 * bell(U - .80, .22) * smooth(2.4, 1., aw) - .30 * bell(U - 1.12, .09) * smooth(2.3, .9, aw) + .26 * bell(U - 1.4, .24) * smooth(2.5, 1., aw) - .08 * bell(U - 1.75, .12) * smooth(2.2, .8, aw)) * (U > -.35)
    h += o * K * (.42 * bell(D_ - .14, .15) * smooth(1.9, .8, aw) - .30 * bell(D_ - .38, .075) * smooth(1.8, .7, aw) + .30 * bell(D_ - .62, .19) * smooth(2.0, .9, aw) - .14 * bell(D_ - .92, .10) * smooth(1.9, .7, aw) + .20 * bell(D_ - 1.2, .22) * smooth(2.1, .9, aw) - .07 * bell(D_ - 1.55, .12) * smooth(1.8, .6, aw)) * (D_ > -.3)
    if not PLAIN:
        for i, a1 in enumerate(np.linspace(-.5, .95, 6)):                              # lashes, from under the hood outwards and down
            b1 = .70 - .46 * a1 * a1; an = -1.75 + 1.15 * (a1 + .5) / 1.45; L = .66 + .10 * math.sin(i * 2.3); s_ = np.clip((a - a1) * math.cos(an) + (b - b1) * math.sin(an), 0, L); d = np.hypot(a - a1 - s_ * math.cos(an), b - b1 - s_ * math.sin(an) - .22 * (s_ / L) ** 2); wd = .042 * (1.15 - .7 * s_ / L); f = d < wd; h = np.where(f, np.maximum(h, h + K * (.16 + .16 * dome(d / wd))), h); M[w.s] = np.where(f, SKIN, M[w.s])
    H[w.s] = h

def ear(d, T):
    P = d['ear']; w = Win(min(p[0] for p in P) - 2, min(p[1] for p in P) - 2, 22, max(p[1] for p in P) + 2, T); K = w.k; x, z = w.x, w.z; e = inside(w, P); under = soft(w, 1.2); x0 = min(p[0] for p in P); mx, mz = np.mean([p[0] for p in P]), np.mean([p[1] for p in P])
    lift = smooth(19, x0, x); h = np.minimum(under, 8.5) * .35 + 5.6 + d.get('hup', 0) * .6 + K * (2.3 * lift ** 1.3 + .45 * lift * np.sin(z * .62 + 1.2) - .9 * np.exp(-((x - mx) / 4.2) ** 2 - ((z - mz) / 6) ** 2)); front = smooth(15.6, 18.6, x) * smooth(3, 8, z); roll = smooth(mz - 6, mz + 1, z) * (1 - front) * (1 - smooth(15.5, 18, x)); wd = 1.35 + .6 * bell(z - mz - 8, 4); inn = e - wd
    h += K * (roll * (1.25 * dome(np.clip((e - wd * .52) / (wd * .55), -1, 1)) - .55 * bell(inn, .28)) + (1 - roll) * .45 * bell(e - .45, .4) * (1 - front)); P0 = (18.6, 13.5); an = np.arctan2(z - P0[1], x - P0[0]) % (2 * np.pi); rr = np.hypot(x - P0[0], z - P0[1]); m = smooth(wd * 1.1, wd * 1.1 + 1.4, e)
    h += K * m * smooth(2, 7, rr) * (.42 * np.sin(an * 8 + .5 * noise(x, z, 4, 33)) + .25 * bell((an * 2.1 + .12 * noise(x, z, 3, 34)) % 1 - .5, .07)); h -= .006 * (1 - cells(x + .2 * noise(x, z, 2, 35), z, .42, 36)) * smooth(.1, .8, e); h -= K * .6 * smooth(1.4, 0, e) * front; over(w, h, e, SKIN, .9, .9)

def headband(T):
    if PLAIN > 1: return
    w = Win(12, 8, 32, 27, T); K = w.k; P = [(16.2, 21.6, 1.45), (18.6, 18.9, 1.5), (21.6, 17.5, 1.5), (24.8, 17.1, 1.45), (27.9, 17.8, 1.2)]; a, t, r, L, _ = along(w, P); g = soft(w, .8); dh = inside(w, HEAD); lim = np.minimum(np.where((t <= 0) | (t >= L), -9, 9.), dh + .5); q = np.abs(a) / r
    over(w, g + .35, np.minimum(lim, r - np.abs(a)), RED, .25); b = (q - .86) / .2; over(w, g + .4 + .45 * K * dome(b), np.minimum(lim, (1 - np.abs(b)) * .2 * 1.4), CLOTH, .1); n = 1.75; dd = np.hypot(a, (t % n) - n / 2) / .74; over(w, g + .4 + .7 * K * dome(dd), np.minimum(lim, (1 - dd) * .74), CLOTH, .1)
    for i, f in enumerate(np.linspace(.14, .92, 6)): X, Z, _, _, _ = on_line(P, f); LL = 2.6 if i % 2 else 2.0; ee, hh = blade(w, X, Z - 1.5 - LL, math.pi / 2, LL, .72); over(w, soft(w, .4) + .15 + .7 * K * hh, ee, CLOTH, .15)
    hh, ins = rosette(w.x - 21.4, w.z - 17.6, 2.5, 10); over(w, g + .5 + 1.4 * K * hh, np.minimum(ins, 1) * .5, CLOTH, .3)

def part(gap=1.15, keep=None):
    """Clear a dark gap in the ring where the beast breaks through, so that its outline holds."""
    x, z = np.meshgrid(ax, ax); r = np.hypot(x, z); near = nd.distance_transform_edt(~(B & (r > (R_IN if PLAIN < 3 else 46.3) - .6))) * PX; k = (~B) & (near < gap) & (r > (R_IN if PLAIN < 3 else 46.3) - .3) & (r <= 50); H[k] = 1.3; M[k] = FIELD
    k = (~B) & (r > 50); H[k] = -1; M[k] = NONE

def tf(P, dx=0, dz=0): return [(p[0] + dx, p[1] + dz, *p[2:]) for p in P]
def leaf_tuft(x, z, an, L, W): c, s = math.cos(an), math.sin(an); return [(x + c * L * t, z + s * L * t + b, W * r) for t, r, b in ((0, .35, 0), (.25, .8, 0), (.5, 1., -.1), (.78, .7, .1), (1., .06, .5))]
# ------------------------------------------------------------------ B: the call
EAR = [(18.3, 16.6), (16.6, 20.4), (13.2, 23.0), (9.0, 23.8), (5.4, 22.2), (3.0, 18.6), (2.3, 14.2), (2.8, 9.4), (4.4, 4.8), (6.3, 1), (7.8, -2.2), (9.4, -3.0), (11.2, -.2), (13.4, 3.8), (16.4, 7), (18.4, 10.6), (18.9, 13.6)]
CALL = dict(K=1.1, headT=(14, 8, 17.0, 14.6, .42, 1.04), ear=EAR, neck=(19, 4), open=True, outer=-1,
    torso=[(-31.6, -3), (-30.8, 3), (-27.5, 9), (-21, 13.6), (-12, 16.6), (-3, 18.8), (5, 21), (11, 22.6), (18, 21.5), (25, 18.5), (28.4, 11.5), (27, 4.5), (23, -2), (18, -6), (11, -8), (2, -10.4), (-8, -11.8), (-17, -11), (-25, -9), (-30, -7)],
    hind=dict(P=[(-15, -3), (-15, -9), (-16.2, -14), (-19.2, -18), (-21.0, -22), (-21.3, -26), (-20.6, -29), (-20.7, -31), (-21.9, -32), (-25.8, -32.2), (-29.8, -32), (-31, -31), (-31.1, -29), (-30.3, -26), (-29.1, -22.5), (-29, -17), (-30.8, -10), (-31.6, -3), (-28, 6), (-20, 8), (-15.5, 4)], line=[(-23, 2, 8), (-23, -8, 7.6), (-23.2, -15.5, 5.6), (-25, -21.5, 3.8), (-25.8, -26.5, 4.2), (-25.8, -32, 4.8)], sole=((-30.9, -32), (-20.9, -32))),
    fhind=dict(P=[(-20, -8), (-16.5, -14), (-13.7, -19), (-13.0, -24), (-13.7, -28), (-14, -30.8), (-13, -32), (-9, -32.2), (-5, -32), (-3.8, -30.9), (-4, -28.6), (-5, -25.6), (-5.5, -22.5), (-4.5, -17), (-3.5, -10)], line=[(-12, -6, 8), (-10.6, -13, 6.8), (-9.4, -18, 4.8), (-9.2, -23, 3.7), (-9.2, -27.5, 4.4), (-8.9, -32, 4.8)], sole=((-13.7, -32), (-3.9, -32))),
    fore=dict(P=[(22.6, 3), (21.6, -4), (20, -11), (19.6, -15.5), (18.1, -20), (18.1, -25), (19, -28.6), (19.1, -30.9), (18, -32), (14, -32.2), (10, -32), (8.8, -30.9), (8.8, -28.6), (9.5, -25.6), (9.6, -21.5), (8.7, -16.5), (7, -10), (6, -3), (6.5, 6), (11, 12), (18.5, 11)], line=[(14, 4, 8), (13.8, -7, 7), (14, -14, 5.6), (13.8, -21, 4.1), (13.6, -26.5, 4.3), (13.9, -32, 5)], sole=((8.8, -32), (19.1, -32))),
    ffore=dict(P=[(17, 3), (24, .4), (30, -3), (34, -6.4), (35.4, -10), (34.4, -14), (34.3, -17), (35.3, -19.8), (35.2, -21.8), (33.9, -22.9), (30.8, -23.3), (27.8, -22.8), (26.5, -21.6), (26.4, -19.4), (27, -16), (26, -13), (21, -11), (15, -9), (13, -3)], line=[(15, -3, 6), (22, -5, 5.6), (29.2, -7.4, 4.8), (31, -12, 4.), (30.4, -17.4, 3.7), (31.2, -22.6, 4.3)], sole=((26.8, -21.8), (35.5, -22.2))),
    trunk=[(27.0, 21.5, 5.0), (33, 21.2, 5.1), (39.0, 24.0, 4.6), (42.4, 30.2, 4.05), (41.4, 37.2, 3.55), (36.4, 41.6, 3.1), (30.8, 43.2, 2.7), (27.0, 46.6, 2.35), (27.6, 51.4, 2.0), (31.6, 53.0, 1.7), (34.0, 50.6, 1.35)],
    tusk=[(25.4, 5.6, 2.0), (30.2, 2.7, 1.95), (35.6, 1.0, 1.75), (41.0, 1.5, 1.42), (45.4, 4.2, 1.0), (48.0, 8.6, .3)], tusk2=[(28.6, 3.4, 1.7), (33.4, .2, 1.65), (38.8, -1.7, 1.45), (44.0, -1.2, 1.18), (48.2, 1.6, .82), (50.6, 6.0, .25)],
    muscle=[(1.2, -24.5, 0, 5, 7, .3), (-1.1, -14.5, -2, 2.6, 7, -.1), (.7, -23, 9, 3.8, 1.8, .55), (.9, 20, 4, 3.4, 5), (.6, -5, -6, 7, 2.6)], hind_m=[(1.1, -24.5, -5, 4, 6.5), (-.45, -19.4, -8, 1.2, 5, -.15), (.5, -17.4, -8, 1.3, 4.5, -.1)], fore_m=[(1.3, 14.6, 1, 4, 6.5), (.7, 10, -8.6, 2.2, 3.2), (-.5, 14, -9, .9, 4, .1), (.5, 17, -8.5, 1.4, 4)],
    fold=[([(-16.4, -2, 1), (-12.4, -7, 1), (-7, -10, 1), (-1, -10.4, 1)], .42), ([(-17, 3.5, 1), (-12.6, -2.6, 1), (-6, -7.4, 1), (0, -8.4, 1)], .34), ([(-30.4, -1, 1), (-27.6, -6, 1), (-23.4, -9.4, 1)], .36), ([(-30.6, -5, 1), (-28, -10, 1), (-24, -13, 1)], .32), ([(7.4, -6.6, 1), (11, -8.2, 1), (15.6, -7.2, 1)], .30), ([(7.8, -10.2, 1), (12, -11.6, 1), (17, -10.4, 1)], .34)], crease=[([(-14.8, 1, .5), (-14.8, -4, .5), (-15.4, -9, .5)], .6), ([(6., 1, .5), (6., -4, .5), (7, -9, .5)], .6)],
    tail=[(-29.6, 4.4, 1.7), (-33.0, 4, 1.4), (-35.6, .4, 1.15), (-36.4, -4.4, 1.), (-35.8, -9, .9)], tuft=leaf_tuft(-35.8, -8.8, -1.55, 8.6, 2.0), crupper=[(-19.5, 8.2, 1.15), (-25, 8.0, 1.1), (-30, 5, 1.0)],
    cloth=dict(k=.86, top=[(-26, 11.4), (-19, 15.8), (-10, 18.8), (-2, 20.8), (8, 23.6)], hem=[(-30, 2.2), (-24, -.1), (-15, -2.5), (-6, -2.9), (7, -.6)], left=[-18.2, -19.2, -21.2, -24.0], right=[4.4, 4.8, 4.0, 1.9], sway=-1.9, wave=.5), neckl=[(8.6, 7), (11.4, 2.4), (15.2, -.8), (19.6, -1.8), (23.8, -.3), (27.6, 3.4)], bell=(17.4, -3.0))

def grown(d, f, cx, cz, dx=0, dz=0):
    """The whole beast made larger about (cx, cz) and moved."""
    P = lambda p: (cx + (p[0] - cx) * f + dx, cz + (p[1] - cz) * f + dz, *[v * f for v in p[2:]]); o = dict(d); o['K'] = d['K'] * f; T = d['headT']; o['headT'] = (T[0], T[1], *P(T[2:4])[:2], T[4], T[5] * f)
    for k in ('torso', 'trunk', 'tail', 'tuft', 'crupper', 'neckl'):
        if k in d: o[k] = [P(p) for p in d[k]]
    for k in ('neck', 'bell'): o[k] = P(d[k])
    for k in ('hind', 'fore', 'fhind', 'ffore'):
        if k in d: o[k] = {a: [P(p) for p in b] for a, b in d[k].items()}
    for k in ('muscle', 'hind_m', 'fore_m'): o[k] = [(m[0], *P(m[1:3])[:2], m[3] * f, m[4] * f, *m[5:]) for m in d.get(k, ())]
    o['crease'], o['fold'] = [[([P(p) for p in a], b) for a, b in d[k]] for k in ('crease', 'fold')]; c = dict(d['cloth']); c['k'] *= f; c['top'] = [P(p) for p in c['top']]; c['hem'] = [P(p) for p in c['hem']]
    for k in ('left', 'right'): c[k] = [P((v, 0))[0] for v in c[k]]
    o['cloth'] = c; return o


def cavity():
    s = 1; h = H; occ = np.zeros(h.shape, np.float32); nb = 16
    for k in range(nb):
        a = 2 * math.pi * k / nb; best = np.zeros(h.shape, np.float32)
        for d in (.16, .32, .5, .8, 1.3, 2, 3, 4.5, 7): i, j = int(round(d / PX * math.sin(a))), int(round(d / PX * math.cos(a))); L = max(math.hypot(i, j) * PX, PX); best = np.maximum(best, (nd.shift(h, (i, j), order=0, mode='nearest') - h) / L)
        occ += best / np.sqrt(1 + best * best)
    occ /= nb; fine = (nd.gaussian_filter(H, .2 / PX) - H) / .12; mid = (nd.gaussian_filter(H, .6 / PX) - H) / .4; return np.clip(1.15 * occ + .3 * np.clip(fine, 0, 1) + .25 * np.clip(mid, 0, 1), 0, 1).astype(np.float32), (np.clip(-.55 * fine - .5 * mid, 0, 1) * np.clip(1 - 1.6 * occ, 0, 1)).astype(np.float32)

def field(plain=0):
    """The whole sign as a field of heights."""
    global PLAIN; PLAIN = plain; B[:] = False; DB[:] = -9.
    ring(); H0, M0 = H.copy(), M.copy()
    if plain < 2: sun(0, 2., 26., 28 if not plain else 16, -34.6, 15.)
    if not plain:                                                                      # the one ray whose tip would look out of the mouth like a beak is left away
        x, z = np.meshgrid(ax, ax); dz = z - 2.; q = np.arctan2(dz, x) * 28 / (2 * np.pi); k = (q > .36) & (q < 1.5) & (np.hypot(x, dz) > 27.3) & (np.hypot(x, z) < R_IN - .2); H[k] = H0[k]; M[k] = M0[k]
    if plain > 1: M[M == FIELD] = SUN
    if plain < 3: ledge(-34.6)
    w = Win(-40, -42, 40, -36.5); M[w.s] = np.where(M[w.s] == RED, WOVEN, M[w.s]) if not plain else M[w.s]                # the segment below stays without glaze
    x, z = np.meshgrid(ax, ax); r = np.hypot(x, z); M[(r > R_IN + .6) & (M == WOVEN)] = RED
    beast(grown(CALL, 1.05, 0, -32, -.9, -3)); part(1.15 if not plain else 1.7); ins = B | (M != NONE); H[ins] = np.maximum(H[ins], .9)


# ------------------------------------------------------------------ the mesh of the two halves
def half(left, HH, D, faces, cp):
    """One closed half in metres of diameter 1: the thinned front with its true outline, bronze walls, a plain cut (bronze shell, teak core) and the back.
    Returns points, triangles, and for each triangle its part: 0 front, 1 bronze edge, 2 teak."""
    import bpy
    n = HH.shape[0]; c0 = n // 2; cols = slice(0, c0 + 1) if left else slice(c0, n); X, Z = np.meshgrid(ax[cols], ax); h, d = HH[:, cols], D[:, cols]; inn = d > .25 * PX; gz, gx = np.gradient(D, PX); gx, gz = gx[:, cols], gz[:, cols]; g2 = np.maximum(gx ** 2 + gz ** 2, .3)
    q = inn[:-1, :-1] | inn[1:, :-1] | inn[:-1, 1:] | inn[1:, 1:]; idx = np.arange(X.size).reshape(X.shape); a, b, c, e = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]; s = (np.abs(h[:-1, :-1] - h[1:, 1:]) < np.abs(h[:-1, 1:] - h[1:, :-1]))[..., None]
    F = np.concatenate([np.where(s, np.dstack([a, b, c]), np.dstack([a, b, e]))[q], np.where(s, np.dstack([a, c, e]), np.dstack([b, c, e]))[q]]); F = F[inn.ravel()[F].any(1)]
    near = nd.distance_transform_edt(~inn, return_distances=False, return_indices=True); mv = ~inn; stp = np.clip(-d / g2, -1.6 * PX, 1.6 * PX); Xs = np.where(mv, X + gx * stp, X); Zs = np.where(mv, Z + gz * stp, Z); Xs[:, -1 if left else 0] = 0; hs = np.where(mv, h[tuple(near)], h)
    use = np.zeros(X.size, bool); use[F] = True; F = (np.cumsum(use) - 1)[F]; V = np.c_[Xs.ravel(), -hs.ravel(), Zs.ravel()][use] / 100; del Xs, Zs, hs, near, idx, a, b, c, e
    me = bpy.data.meshes.new('h'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(3 * len(F)); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(F), 3, dtype=np.int32)); me.update(calc_edges=True); nf = len(F); del V, F
    ob = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(ob); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1., faces / nf); ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); e = ev.to_mesh()
    V = np.zeros(3 * len(e.vertices), np.float32); e.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float); e.calc_loop_triangles(); F = np.zeros(3 * len(e.loop_triangles), np.int32); e.loop_triangles.foreach_get('vertices', F); F = F.reshape(-1, 3); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    # loose crumbs of the outline away: only the largest piece stays
    from scipy.sparse.csgraph import connected_components
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); _, lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(V),) * 2), directed=False); F = F[lab[F[:, 0]] == np.bincount(lab).argmax()]
    u, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); V = V[u]; p = V[F]
    if np.median(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])[:, 1]) > 0: F = F[:, ::-1]
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); key = np.sort(E, 1); key = key[:, 0].astype(np.int64) * len(V) + key[:, 1]; _, inv, cnt = np.unique(key, return_inverse=True, return_counts=True); Bd = E[cnt[inv] == 1]; bv = np.unique(Bd); r = np.hypot(V[:, 0], V[:, 2]); on = np.zeros(len(V), bool); on[bv] = True
    cut = on & (np.abs(V[:, 0]) < .0012); V[cut, 0] = 0; rim = on & ~cut & (np.abs(r - .5) < .0009); V[rim, 0] *= .5 / r[rim]; V[rim, 2] *= .5 / r[rim]
    # thinning lifts a point here and there off the calm surfaces: put those back on them
    gi, gj = np.clip(np.round(V[:, 2] * 100 / PX).astype(int) + n // 2, 0, n - 1), np.clip(np.round(V[:, 0] * 100 / PX).astype(int) + n // 2, 0, n - 1); lo, hi = nd.minimum_filter(HH, 5), nd.maximum_filter(HH, 5); calm = ~on & ((hi - lo)[gi, gj] < 3 * PX); V[calm, 1] = np.clip(V[calm, 1], -hi[gi, gj][calm] / 100, -lo[gi, gj][calm] / 100)
    # and where thinning has folded a triangle over (or left a sliver that rounding would fold), its loosest point goes to the middle of its neighbours
    E2 = np.concatenate([E, E[:, ::-1]]); cn = np.bincount(E2[:, 0], minlength=len(V))
    for _ in range(6):
        p = V[F]; ny = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])[:, 1]; f = F[(ny > 0) | ((ny > -3e-7) & calm[F].all(1))]; b = np.unique(f[np.arange(len(f)), np.where(on[f], 999, cn[f]).argmin(1)]); b = b[~on[b]]
        if not len(b): break
        g_ = np.zeros(len(V), bool); g_[b] = True; e_ = E2[g_[E2[:, 0]]]; V[b] = np.stack([np.bincount(e_[:, 0], V[e_[:, 1], i], minlength=len(V))[b] for i in range(3)], 1) / cn[b][:, None]
    # walls: on the cut a shell of bronze and a core of teak, elsewhere bronze to the back
    n = len(V); k = len(bv); mp = -np.ones(n, int); mp[bv] = np.arange(k); A, C = mp[Bd[:, 0]], mp[Bd[:, 1]]; W1 = V[bv]; W2 = W1.copy(); W2[:, 1] = np.where(cut[bv], np.minimum(W1[:, 1] + .011, W1[:, 1] * .35), W1[:, 1] * .5); W3 = W1.copy(); W3[:, 1] = 0; isc = cut[Bd].all(1)
    quad = lambda i, j: np.r_[np.c_[A + i, A + j, C + j], np.c_[A + i, C + j, C + i]]; w1 = quad(n, n + k); w2 = quad(n + 2 * k, n + 3 * k)                     # own points for each strip, so that edges stay sharp
    # the back: the outline is not everywhere round, so it is filled by Blender's own tessellation
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    dv, _, df, *_ = delaunay_2d_cdt([Vector((v[0], v[2])) for v in W3], [], [list(map(int, l)) for l in loops(np.c_[A, C])], 1, 0); bk = np.array([(v.x, 0, v.y) for v in dv]); bf = np.array([[f[0], f[i], f[i + 1]] for f in df for i in range(1, len(f) - 1)]); p = bk[bf]; nn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])[:, 1]; bf[nn < 0] = bf[nn < 0][:, ::-1]
    part_ = np.r_[np.zeros(len(F), np.uint8), np.ones(len(w1), np.uint8), np.where(np.r_[isc, isc], 2, 1).astype(np.uint8), np.full(len(bf), 2, np.uint8)]; V = np.r_[V, W1, W2, W2, W3, bk]; F = np.r_[F, w1, w2, bf + n + 4 * k]
    # near things near each other in the file: it packs smaller
    o = np.lexsort((V[:, 0], np.floor(V[:, 2] * 250), (np.arange(len(V)) >= n))); inv = np.empty(len(V), int); inv[o] = np.arange(len(V)); V = V[o]; F = inv[F]; F = np.take_along_axis(F, (np.arange(3)[None] + F.argmin(1)[:, None]) % 3, 1); o = np.lexsort((F[:, 1], F[:, 0])); F, part_ = F[o], part_[o]
    print('left' if left else 'right', len(V), 'points', len(F), 'triangles; border', k, 'cut', int(cut.sum()), 'bounds', V.min(0).round(4), V.max(0).round(4), flush=True); return (np.round(V * 2 ** 16) / 2 ** 16).astype(np.float32), F.astype(np.int32), part_

def loops(E):
    nx = {int(a): int(b) for a, b in E}; out = []
    while nx:
        a = s = next(iter(nx)); l = []
        while s in nx: l.append(s); s = nx.pop(s)
        if len(l) > 2: out.append(l)
    return sorted(out, key=len)[-1:]

def make(out, faces=420000):
    """Builds the sign from nothing and writes the file (N=1000: about 3 minutes, 4 GB)."""
    field(0); C, W = cavity(); x, z = np.meshgrid(ax, ax); D = np.maximum(DB, 50 - np.hypot(x, z)).astype(np.float32); d = {}
    for nm, l in (('left', True), ('right', False)): d[nm + '_v'], d[nm + '_f'], d[nm + '_part'] = half(l, H, D, faces, None)
    # maps, seen from the front, row 0 lowest: one point = PX/100 of the diameter
    hq = np.round((np.where(M == NONE, 0, H) + 4) * 400).clip(0, 65535).astype(np.uint16); d['height'] = np.diff(hq, axis=1, prepend=np.uint16(0)).astype(np.uint16); d['material'] = M; d['cavity'] = np.round(C * 85).astype(np.uint8); d['wear'] = np.round(W * 85).astype(np.uint8); d['extent'] = np.float32(EXT / 100)
    np.savez_compressed(out, **d); print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')

# ------------------------------------------------------------------ gold, patina, enamel, ivory
def colours(m, c, w, x, z):
    """Colour (linear), metal and roughness of each point from its material, hollow and wear: old gilding, dark in the depths, a red bole where the gold is thin, bright on the heights."""
    g = np.isin(m, (SKIN, CLOTH, FRAME))[..., None]; c, w = c[..., None], w[..., None]; pal = np.array([(.024, .015, .012), (.98, .58, .165), (1., .66, .24), (.97, .56, .155), (.19, .003, .005), (.80, .66, .45), (.05, .03, .02), (.36, .013, .001), (.30, .004, .006), (.022, .008, .004)], np.float32); col = pal[m]
    met = np.array([.6, 1, 1, 1, 0, 0, .5, 0, 0, 0], np.float32)[m][..., None]; rough = np.array([.46, .31, .20, .24, .14, .24, .5, .34, .72, .10], np.float32)[m][..., None]; old = (.5 + .5 * np.tanh(.9 * noise(x, z, 5, 501, 3)))[..., None]              # where the years have taken more or less
    t = np.clip((c - .29 - .05 * old) / .44, 0, 1) * g; bole = np.clip(t * 2.2, 0, 1) * np.clip(2.2 - 2.2 * t, 0, 1); col = col * (1 - .45 * bole) + np.array([.46, .14, .030]) * .45 * bole; deep = np.clip((t - .30) / .55, 0, 1); col = col * (1 - .95 * deep) + np.array([.040, .017, .009]) * .95 * deep; met = met * (1 - .45 * deep); rough = rough + .32 * deep + .10 * bole + .07 * (old - .5) * g - .10 * w * g
    col = np.where(g, col + (np.array([1, .80, .43]) - col) * .65 * w * (1 - deep), col); iv = (m == IVORY)[..., None]; col = np.where(iv, col * (1 - np.array([.62, .74, .86]) * np.clip((c - .16) / .4, 0, 1)), col); en = np.isin(m, (RED, SUN, WOVEN))[..., None]; col = np.where(en, col * (1 - .6 * np.clip((c - .25) / .5, 0, 1)), col); return col.astype(np.float32), met[..., 0].astype(np.float32), rough[..., 0].clip(.08, 1).astype(np.float32)

def materials(d):
    """Three Blender materials: the front (from the maps), plain bronze for edges, dark teak for the cut and the back."""
    import bpy
    hq = np.cumsum(d['height'], axis=1, dtype=np.uint16).astype(np.float32) / 400 - 4; m, c, w = d['material'], d['cavity'].astype(np.float32) / 85, d['wear'].astype(np.float32) / 85; n = m.shape[0]; e = float(d['extent']); q = np.linspace(-e * 100, e * 100, n); x, z = np.meshgrid(q, q); col, met, rough = colours(m, c, w, x, z); step = 2 * e * 100 / (n - 1); gz, gx = np.gradient(hq, step); nrm = np.dstack([-gx, -np.ones_like(gx), -gz]); nrm /= np.linalg.norm(nrm, axis=2)[..., None]
    def image(name, rgb, al=None):
        im = bpy.data.images.new(name, n, n, alpha=True, float_buffer=True, is_data=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.dstack([rgb, np.ones((n, n)) if al is None else al]).astype(np.float32).ravel()); im.pack(); return im
    mt = bpy.data.materials.new('emblem_front'); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    def tex(name, rgb, al=None): t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(name, rgb, al); t.extension = 'EXTEND'; return t
    L(tex('emblem_colour', col).outputs[0], b.inputs['Base Color']); sp = nt.nodes.new('ShaderNodeSeparateColor'); orm = tex('emblem_metal_rough_coat', np.dstack([met, rough, np.where(m == RED, .6, np.where(m == SUN, .08, 0))]), np.select([m == WOVEN, m == SUN], [.04, .18], .5)); L(orm.outputs[0], sp.inputs[0]); L(orm.outputs[1], b.inputs['Specular IOR Level']); L(sp.outputs[0], b.inputs['Metallic']); L(sp.outputs[1], b.inputs['Roughness']); L(sp.outputs[2], b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .16
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.space = 'OBJECT'; L(tex('emblem_normal', nrm * .5 + .5).outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal']); out = [mt]
    for name, cl, me, ro in (('emblem_edge', (.52, .25, .07), 1., .38), ('emblem_teak', (.030, .013, .007), 0., .62)):
        mt = bpy.data.materials.new(name); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*cl, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = ro; out.append(mt)
    return out

def build(diameter=3.4, path=None, collection=None, bevel=0.):
    """For the gate scene. Returns (left, right), two objects with their materials. Origin of both: the middle of the ring, on the wood behind it (y = 0); front towards -Y.
    Parent each to its leaf: they then turn with it.
    bevel: distance from the cut to the hinges in metres. Leaves that open AWAY from the looker press the standing relief together at first (about 2 cm); with bevel the two
    cut faces lean back just enough to pass each other, as the meeting edges of real doors do. 0 = a perfectly closed picture, for leaves that open towards the looker or when 2 cm do not matter."""
    import bpy
    d = np.load(path or os.path.join(HERE, 'emblem.npz')); mts = materials(d); e = float(d['extent']); out = []
    for nm in ('left', 'right'):
        v, f, part_ = d[nm + '_v'], d[nm + '_f'], d[nm + '_part']; flat = v[f.ravel()][:, [0, 2]]
        if bevel: k = np.clip(1 - np.abs(v[:, 0]) / .03, 0, 1); v = v.copy(); v[:, 0] += (-1 if nm == 'left' else 1) * k * (v[:, 1] ** 2 * diameter / (2 * bevel) + .0004 * (v[:, 1] < 0))
        me = bpy.data.meshes.new('emblem_' + nm); me.vertices.add(len(v)); me.vertices.foreach_set('co', (v * diameter).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
        for mt in mts: me.materials.append(mt)
        me.polygons.foreach_set('material_index', part_.astype(np.int32)); me.polygons.foreach_set('use_smooth', part_ == 0); uv = me.uv_layers.new(name='front'); p = flat; n = d['material'].shape[0]; uv.data.foreach_set('uv', (((p + e) / (2 * e) * (n - 1) + .5) / n).astype(np.float32).ravel()); ob = bpy.data.objects.new('emblem_' + nm, me); (collection or bpy.context.scene.collection).objects.link(ob); out.append(ob)
    return tuple(out)

if __name__ == '__main__':
    make(os.environ.get('OUT', os.path.join(HERE, 'emblem.npz')), int(os.environ.get('FACES', 420000)))
