"""The things on the campaign map: one object for each legend, every kind of thing only once. Modelled whole, seen a little from above, light from the upper left,
no shadow (the page lays it), clear around.

    python3 tools/blender/objects.py <outdir> pratap,shivaji [quick]      obj_<name>.png, 768 x 768; quick: smaller and grainier
    python3 tools/blender/objects.py <outdir> sheet                       everything in <outdir> on parchment, large and at 96 pixels
What each thing rests on: docs/figures/OBJECTS.md. No god, no sacred sign, no letters, nothing crossed; helmets and coats are empty.

Every surface is a fine mesh that carries its own colour, metal and gloss at every point (Skin); one material reads them and adds wear on edges and dirt in hollows.
"""
import os, sys, math
import numpy as np
from scipy import ndimage as nd
if len(sys.argv) < 3: sys.exit(__doc__)
OUT, WHAT, QUICK = sys.argv[1], sys.argv[2], 'quick' in sys.argv[3:]
R = math.radians; TAU = 2 * math.pi
V = lambda *a: np.array(a, float)
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def lin(c):
    if not isinstance(c, str): return np.array(c, float)
    a = np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


# colour, metal, roughness
STEEL, DARKSTEEL, IRON, BRASS, GOLD, COPPER, BRONZE = ('#9a9c9e', 1, .30), ('#5c5f64', 1, .36), ('#3a3835', 1, .52), ('#c08a35', 1, .32), ('#e0a93e', 1, .26), ('#a85a38', 1, .38), ('#80602e', 1, .42)
WOOD, DARKWOOD, REDWOOD, BAMBOO, LEATHER, HIDE, CREAM = ('#7a4a26', 0, .50), ('#3c2214', 0, .45), ('#6e2716', 0, .36), ('#c39a55', 0, .48), ('#5e341c', 0, .58), ('#d8bd8c', 0, .60), ('#e9dcc0', 0, .8)
RED, SAFFRON, WHITE, GREEN, BLUE, BLACK = ('#a5160f', 0, .82), ('#e0600f', 0, .85), ('#ece4d2', 0, .85), ('#1d5b36', 0, .82), ('#1c3a72', 0, .82), ('#16130f', 0, .7)


def spline(P, n=16, closed=False):
    P = np.array(P, float); m = len(P)
    if m < 3 and not closed: t = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - t) + P[-1] * t
    Q = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = Q[i:i + 4]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + ([] if closed else [P[-1:]]))


def even(P, n):
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, L[-1], n); return np.stack([np.interp(t, L, P[:, i]) for i in range(P.shape[1])], 1)


class Thing:
    """Collects meshes: points, faces, and at every point colour (3), metal, gloss, how much it wears."""
    def __init__(s): s.v, s.f, s.c, s.n = [], [], [], 0; s.inst = []; s.S = 1.          # S: a stretch along the axes, for things too thin when small
    def add(s, P, F, stuff, wear=.5, M=None):
        P = np.asarray(P, float).reshape(-1, 3); P = P if M is None else P @ M[:3, :3].T + M[:3, 3]; col, met, ro = stuff; C = np.zeros((len(P), 6)); C[:, :3] = lin(col) if isinstance(col, str) else np.asarray(col).reshape(-1, 3); C[:, 3] = np.ravel(met); C[:, 4] = np.ravel(ro); C[:, 5] = wear; s.v.append(P * s.S); s.f.append(np.asarray(F) + s.n); s.c.append(C); s.n += len(P); return s
    def grid(s, P, stuff, wear=.5, cu=False, cv=False, M=None, thick=0, caps=False):
        """P: (nu, nv, 3); cu, cv: joined round; thick: gives the sheet a back."""
        nu, nv = P.shape[:2]; I = np.arange(nu * nv).reshape(nu, nv); I = np.vstack([I, I[:1]]) if cu else I; I = np.hstack([I, I[:, :1]]) if cv else I; F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); s.add(P, F, stuff, wear, M)
        if thick:
            N = normals(P, cu, cv); s.add(P - N * thick, F[:, ::-1], stuff, wear, M)
            n = nu * nv; e = []
            if not cv: e += [I[:, 0], I[::-1, -1]]
            if not cu: e += [I[0, ::-1], I[-1, :]]
            for q in e: a = np.stack([q[:-1], q[1:], q[1:] + n, q[:-1] + n], -1); s.f.append(a + s.n - 2 * n)
        if caps:
            b, C0 = s.n - nu * nv, s.c[-1]
            for row, rev in ((I[0, :nv], False), (I[-1, :nv], True)): c = P.reshape(-1, 3)[row].mean(0); k = s.n; cc = C0[row[0]]; s.v.append((c if M is None else M[:3, :3] @ c + M[:3, 3])[None]); s.c.append(cc[None].copy()); s.n += 1; j = np.r_[row, row[:1]] + b; q = np.stack([j[1:], j[:-1], np.full(nv, k), np.full(nv, k)], -1); s.f.append(q[:, [1, 0, 2, 3]] if rev else q)
        return s
    def lathe(s, prof, stuff, n=96, M=None, wear=.5, sub=10, caps=False, wave=None, sq=1.):
        """prof: (radius, height); wave(angle, k) multiplies the radius; sq: narrower the other way."""
        q = spline(prof, sub) if sub else np.array(prof, float); a = np.linspace(0, TAU, n, endpoint=False); r = np.maximum(q[:, 0], 1e-4)[:, None] * (np.ones(n) if wave is None else wave(a[None], np.linspace(0, 1, len(q))[:, None])); P = np.stack([r * np.cos(a), r * np.sin(a) * sq, np.broadcast_to(q[:, 1][:, None], r.shape)], -1); return s.grid(P, stuff, wear, cv=True, M=M, caps=caps)
    def tube(s, path, r, stuff, n=14, sub=12, M=None, wear=.5, closed=False, flat=1., up=None, caps=True):
        """r: number, or function of 0..1 along the way; flat: the section is so much thinner along the normal."""
        q = spline(path, sub, closed) if sub else np.array(path, float); T, N, B = frames(q, closed, up); t = np.linspace(0, 1, len(q)); rr = np.array([r(x) for x in t]) if callable(r) else np.full(len(q), r); a = np.linspace(0, TAU, n, endpoint=False); P = q[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * B[:, None] + flat * np.sin(a)[None, :, None] * N[:, None]); return s.grid(P, stuff, wear, cu=closed, cv=True, M=M, caps=caps and not closed)
    def ball(s, c, r, stuff, M=None, n=24, wear=.5): r = np.broadcast_to(np.asarray(r, float), 3); a = np.linspace(0, TAU, n, endpoint=False)[None]; b = np.linspace(0, math.pi, n // 2 + 1)[:, None]; P = np.stack([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b) * np.ones_like(a)], -1) * r + np.asarray(c); return s.grid(P, stuff, wear, cv=True, M=M)
    def slab(s, outline, h, stuff, M=None, wear=.6, bevel=.02, sub=8, soft=True):
        """A flat plate with that outline (x, y), h thick, its edges broken."""
        q = spline(outline, sub, True) if soft else np.array(outline, float); q = q if area(q) > 0 else q[::-1]; t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; nn = np.stack([t[:, 1], -t[:, 0]], 1); rows = [(-bevel, -h / 2), (0, -h / 2 + bevel), (0, h / 2 - bevel), (-bevel, h / 2)]; P = np.stack([np.c_[q + nn * o, np.full(len(q), z)] for o, z in rows]); s.grid(P, stuff, wear, cv=True, M=M)
        F = earclip(q); m = len(q); b = s.n - 4 * m; s.f.append(np.c_[F[:, ::-1], F[:, 0]] + b); s.f.append(np.c_[F, F[:, 2]] + b + 3 * m); return s


def area(q): return .5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
def earclip(q):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    F = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in q]])); d = q[F]; w = np.cross(np.c_[d[:, 1] - d[:, 0], np.zeros(len(F))], np.c_[d[:, 2] - d[:, 0], np.zeros(len(F))])[:, 2]; F[w < 0] = F[w < 0][:, ::-1]; return F
def frames(q, closed=False, up=None):
    T = np.roll(q, -1, 0) - np.roll(q, 1, 0) if closed else np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; n = np.asarray(up if up is not None else (0, 0, 1) if abs(T[0, 2]) < .9 else (1, 0, 0), float); N = []
    for t in T: n = n - t * (n @ t); n = n / (np.linalg.norm(n) + 1e-12); N.append(n)
    N = np.array(N); return T, N, np.cross(T, N)
def normals(P, cu=False, cv=False):
    g = lambda ax, c: (np.roll(P, -1, ax) - np.roll(P, 1, ax)) if c else np.gradient(P, axis=ax); N = np.cross(g(0, cu), g(1, cv)); return N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12)
def move(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def turn(ax, deg): c, d = math.cos(R(deg)), math.sin(R(deg)); M = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]; M[i, i] = M[j, j] = c; M[i, j] = -d; M[j, i] = d; return M
def scale(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def noise(shape, f, seed=0, wrap=('nearest', 'nearest')): f = np.broadcast_to(f, 2); a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), f, mode=list(wrap)); return a / a.std()
def mixc(a, b, t): t = np.asarray(t, float)[..., None]; return lin(a) * (1 - t) + lin(b) * t
def blend(a, b, t): """Two stuffs, t of the second."""; t = np.asarray(t, float); return mixc(a[0], b[0], t), a[1] * (1 - t) + b[1] * t, a[2] * (1 - t) + b[2] * t
def raised(P, h, cu=False, cv=False): return P + normals(P, cu, cv) * np.asarray(h)[..., None]


def leafwork(u, v, w=1.):
    """A running vine with leaves for bands; u runs along (one leaf per unit), v across 0..1. 1 where the ornament is."""
    c = .5 + .22 * np.sin(u * math.pi); stem = np.abs(v - c) < .045 * w; out = stem.astype(float)
    for k in (0, 1):
        x = (u + k * 1. + .5) % 2 - 1; y = v - (.5 + (.17 if k == 0 else -.17)); a = R(38 if k == 0 else -38); p, q = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); out = np.maximum(out, (np.abs(q) < .17 * w * np.clip(1 - (p / .44) ** 2, 0, 1)) & (np.abs(q) > .018)); y2 = v - (.5 - (.27 if k == 0 else -.27)); out = np.maximum(out, x * x * 1. + y2 * y2 < .0085 * w)
    return out


def tassel(t, top, l, r, stuff, cap=GOLD, seed=0, lean=(0, 0)):
    """A silk tassel: knob, and threads that hang and spread a little."""
    top = np.array(top, float); g = np.random.default_rng(seed); t.ball(top + (0, 0, -r * .5), (r * .62, r * .62, r * .7), cap, n=14); n = 26; a = np.linspace(0, TAU, n, endpoint=False)
    for k, x in enumerate(a): rr = r * (.86 + .2 * g.random()); d = V(math.cos(x), math.sin(x), 0); e = l * g.uniform(.92, 1.04); t.tube([top + d * r * .3 + (0, 0, -r), top + d * rr * .82 + (lean[0] * e * .3, lean[1] * e * .3, -r - e * .4), top + d * rr + (lean[0] * e, lean[1] * e, -r - e)], r * .15, stuff, n=5, sub=4, caps=False)
    t.lathe([(.01, -r), (r * .75, -r * 1.05), (r * .8, -r - l * .5), (r * .85, -r - l * .92)], stuff, n=18, M=move(*(top + (lean[0] * l * .3, lean[1] * l * .3, 0))), sub=4)


# ------------------------------------------------------------------ the three first things
def pratap(t):
    """Rajput war helmet, about 1570 to 1590: steel bowl damascened with gold, sliding nose guard with leaf-shaped ends, a skirt of mail with brass rings among the steel ones."""
    nu, nv = 420, 900; prof = even(spline([(1.0, 0), (1.005, .16), (.985, .38), (.90, .66), (.72, .92), (.46, 1.09), (.22, 1.175), (.10, 1.23)], 30), nu); a = np.linspace(0, TAU, nv, endpoint=False); s_ = np.linspace(0, 1, nu)[:, None]; r, z = prof[:, 0][:, None], prof[:, 1][:, None]; A = a[None]
    P = np.stack([r * np.cos(A) * 1.06, r * np.sin(A) * .94, z * np.ones_like(A)], -1); band = (s_ > .035) & (s_ < .150); u = A / TAU * 44; vine = band * leafwork(u, (s_ - .035) / .115); lines = (np.abs(s_ - .030) < .006) | (np.abs(s_ - .155) < .006) | (np.abs(s_ - .172) < .003); lob = np.abs(((A / TAU * 16) % 1) * 2 - 1); tip = .20 + .36 * (1 - lob ** 1.7); leafl = (np.abs(s_ - tip) < .011) & (s_ > .18); low = np.clip(tip - s_, 0, 1); mid = (lob < .10 * np.clip(low * 5, 0, 1)) & (s_ > .24) & (s_ < tip - .05); crown = (s_ > .80) & (((A / TAU * 24) % 1 * 2 - 1) ** 2 + ((s_ - .80) / .155) ** 2 < 1); star = np.zeros_like(P[..., 0])
    for q in (.50, .64, .75): k = {.50: 16, .64: 16, .75: 16}[q]; o = .5 if q == .64 else 0; x = ((A / TAU * k + o) % 1 - .5) * TAU / k * r; y = (s_ - q) * 1.75; star = np.maximum(star, x * x + y * y < .00075)
    G = np.maximum.reduce([np.broadcast_to(q, (nu, nv)).astype(float) for q in (vine, lines, leafl, mid, crown, star)]); G = nd.gaussian_filter(G.astype(float), (.6, .6), mode=('nearest', 'wrap')); rub = sm((noise((nu, nv), 9, 3, ('nearest', 'wrap')) + 1.6) / 1.2); dents = -.006 * sm(noise((nu, nv), 26, 5, ('nearest', 'wrap')) - .8); H = .010 * G + dents + .012 * lines
    t.grid(raised(P, -(H), cv=True), blend(DARKSTEEL, GOLD, np.clip(G * 1.3, 0, 1) * rub), .5, cv=True, thick=-.03)
    t.tube([(1.075 * math.cos(x), .955 * math.sin(x), .005) for x in np.linspace(0, TAU, 60, endpoint=False)], .030, BRASS, sub=2, closed=True); t.grid(np.stack([np.stack([q * 1.06 * np.cos(a[::6]), q * .94 * np.sin(a[::6]), np.full(150, w)], -1) for q, w in ((.965, .02), (.955, .30), (.86, .62), (.5, .95), (.02, 1.05))]), ('#6e120c', 0, .9), .1, cv=True)
    # finial: moulded base, four-sided spike
    t.lathe([(.17, 1.20), (.185, 1.225), (.12, 1.25), (.085, 1.29), (.125, 1.335), (.13, 1.365), (.07, 1.40), (.052, 1.43)], GOLD, n=48); t.lathe([(.050, 1.42), (.060, 1.50), (.040, 1.72), (.006, 1.98)], STEEL, n=4, sub=6)
    # two sockets for plumes beside the brow, empty as they are kept
    for sd in (-1, 1): M = move(.90, sd * .40, .32) @ turn('z', sd * 24) @ turn('y', 9); t.lathe([(.036, 0), (.044, .02), (.036, .06), (.034, .30), (.048, .34), (.046, .37), (.030, .372)], GOLD, n=20, M=M, caps=True); t.slab([(-.07, 0), (-.035, .07), (0, .12), (.035, .07), (.07, 0), (0, -.05)], .018, GOLD, M=move(.965, sd * .415, .30) @ turn('z', sd * 24) @ turn('y', 90) @ turn('z', 90))
    # nose guard: flat bar in a bracket, leaf above, broad leaf below
    M = move(1.125, 0, 0) @ turn('y', -4) @ turn('z', 90) @ turn('x', 90)
    bar = [(-.030, -.52), (.030, -.52), (.030, .52), (-.030, .52)]; t.slab(bar, .035, STEEL, M=M, soft=False); leaf = [(0, -.92), (-.07, -.845), (-.165, -.76), (-.19, -.66), (-.13, -.585), (-.07, -.555), (-.03, -.49), (.03, -.49), (.07, -.555), (.13, -.585), (.19, -.66), (.165, -.76), (.07, -.845)]; t.slab(leaf, .036, DARKSTEEL, M=M); inner = [(x * .72, (y + .70) * .76 - .70) for x, y in leaf]; t.slab(inner, .046, GOLD, M=M, bevel=.012); t.slab([(x * .55, (y + .70) * .60 - .70) for x, y in leaf], .054, DARKSTEEL, M=M, bevel=.012)
    top = [(0, .86), (-.055, .78), (-.12, .70), (-.115, .62), (-.05, .55), (-.03, .49), (.03, .49), (.05, .55), (.115, .62), (.12, .70), (.055, .78)]; t.slab(top, .034, DARKSTEEL, M=M); t.slab([(x * .66, (y - .67) * .72 + .67) for x, y in top], .044, GOLD, M=M, bevel=.012)
    t.slab([(-.085, .11), (.085, .11), (.085, .235), (-.085, .235)], .075, GOLD, M=M, bevel=.02, soft=False); t.ball((1.185, 0, .172), .030, STEEL)
    # the mail: each ring by itself, four through one; it hangs open at the face and ends in points
    rng = np.random.default_rng(2); ncol, R0 = 96, .046; tor = torus(R0, .0125, 14, 6)
    for j in range(31):
        for i in range(ncol):
            b = (i + .5 * (j % 2)) / ncol * 298 + 31; k = abs(((b - 31) / 298 * 9) % 1 * 2 - 1); L = (.94 + .42 * math.sin(R((b - 31) / 298 * 180)) ** 1.5) - .16 * k; h = .02 + j * .046
            if h > L or (j > 1 and min(b - 31, 329 - b) < 0): continue
            w = R(b); open_ = 1 - .05 * h * h; flare = 1.015 + .05 * math.sin(h * 2.2) + .012 * math.sin(b * .11 + h * 3); c = V(1.06 * flare * math.cos(w), .94 * flare * math.sin(w), -h); e = 2 * i + j % 2; brass = (e + j) // 2 % 12 == 0 or (e - j) // 2 % 12 == 0 or h > L - .05 or j < 1
            Mm = move(*c) @ turn('z', b) @ turn('y', 90 + rng.uniform(-5, 5)) @ turn('y', 24 if j % 2 else -24) @ turn('x', rng.uniform(-5, 5)); t.add(tor[0], tor[1], BRASS if brass else (STEEL[0], 1, .34), .4, Mm)
    return dict(yaw=-124, pitch=17)


def torus(R0, r, n=16, m=6): a, b = np.linspace(0, TAU, n, endpoint=False), np.linspace(0, TAU, m, endpoint=False); P = np.stack([(R0 + r * np.cos(b))[None] * np.cos(a)[:, None], (R0 + r * np.cos(b))[None] * np.sin(a)[:, None], np.broadcast_to(r * np.sin(b), (n, m))], -1); I = np.arange(n * m).reshape(n, m); J = np.roll(I, -1, 0); K_ = np.roll(I, -1, 1); return P.reshape(-1, 3), np.stack([I, J, np.roll(J, -1, 1), K_], -1).reshape(-1, 4)


def shivaji(t):
    """The plain deep orange flag with two tails on a war spear."""
    nu, nv = 520, 330; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); W, Ht = 3.35, 1.95; L = 1 - .40 * (1 - np.abs(2 * v - 1)) ** .92; x = u * L * W; ph = x * 2.9 - v * 1.5; amp = .40 * sm(x / .8) * (1 + .12 * x); y = amp * (np.sin(ph) + .22 * np.sin(2 * ph + .6)) + .085 * sm(x) * np.sin(2.1 * ph + 1.6 + v * 3.4) + .022 * np.sin(x * 9 + v * 7) * sm(x / .5); xs = x * .82 + .085 * np.cos(ph) * sm(x); drop = .035 * x ** 1.9 + .035 * x * np.sin(ph * .8 + .5); z = Ht * (v - .5) * (1 - .035 * x) - drop
    for vv, k in ((1, 1), (0, .8), (.5, .4)): e = np.exp(-((v - vv) / .16) ** 2) * np.exp(-x / .55) * k; y += .065 * e * np.sin((x + (vv - v) * 1.3) * 26)
    P = np.stack([xs + .055, y, z + 2.12], -1); d = np.minimum.reduce([v * Ht, (1 - v) * Ht, (1 - u) * L * W * .86]); hem = d < .115; st = ((np.abs(d - .098) < .008) | (np.abs(d - .020) < .007)) & ((np.where(np.abs(v - .5) > .44, x, v * Ht) * 26) % 1 < .62); seam = np.abs(((v * 3) % 1) - .5) > .4965; seam &= (v > .1) & (v < .9); wv = .0012 * (np.sin(u * nu * .85) + np.sin(v * nv * .85)); age = noise((nu, nv), 42, 4) * .10 + noise((nu, nv), 7, 5) * .035; c = mixc('#e0680a', '#963c06', np.clip(hem * .45 + st * .4 + seam * .3 + age + .10 + .16 * sm(1 - x / .35), 0, 1)); c = c * (1 + .10 * sm((x - 1.4) / 1.4))[..., None]
    t.grid(raised(P, .024 * nd.gaussian_filter(hem * 1., 1.5) - .012 * st + 1.6 * wv), (c, 0, .80), .30, thick=.026)
    # sleeve with ties, spear shaft of bamboo, blade, tassel of black hair
    t.lathe([(.058, 1.13), (.064, 1.16), (.062, 2.1), (.064, 3.08), (.058, 3.11)], ('#b4500a', 0, .86), n=28, wave=lambda a, k: 1 + .05 * np.sin(a * 5 + k * 14), sub=16)
    nodes = [.02, .60, 1.18, 1.86, 2.5, 3.1]; q = np.linspace(-.5, 3.42, 500); rr = .040 + sum(.0085 * np.exp(-((q - n) / .016) ** 2) - .004 * np.exp(-((q - n - .035) / .02) ** 2) for n in nodes); age = np.stack([np.repeat(noise((500, 1), (9, 1), 3), 28, 1) * .12 + noise((500, 28), (40, 1), 6, ('nearest', 'wrap')) * .14 + sum(.6 * np.exp(-((q - n) / .02) ** 2) for n in nodes)[:, None]], 0)[0]; a = np.linspace(0, TAU, 28, endpoint=False)
    t.grid(np.stack([rr[:, None] * np.cos(a), rr[:, None] * np.sin(a), np.repeat(q[:, None], 28, 1)], -1), (mixc('#a9793a', '#4e2f12', np.clip(.30 + age, 0, 1)), 0, .42), .6, cv=True)
    t.lathe([(.046, -.52), (.056, -.50), (.052, -.38), (.044, -.32)], BRASS, n=24); t.lathe([(.046, -.51), (.034, -.6), (.006, -.80)], IRON, n=20, caps=True)
    for h in (1.22, 1.67, 2.12, 2.57, 3.02): [t.tube([(.070 * math.cos(b), .070 * math.sin(b), h + .013 * k) for b in np.linspace(0, TAU, 16, endpoint=False)], .010, ('#e6cf9a', 0, .8), n=6, sub=2, closed=True) for k in (-1, 0, 1)]
    t.lathe([(.048, 3.33), (.066, 3.36), (.058, 3.40), (.052, 3.55), (.074, 3.60), (.050, 3.64), (.034, 3.70)], BRASS, n=36)
    ln = np.linspace(0, 1, 90); w = np.interp(ln, [0, .10, .22, .36, .60, .85, 1], [.030, .075, .150, .172, .125, .052, .001]); X = np.linspace(-1, 1, 41); zz = 3.68 + ln * .92; Pb = np.stack([w[:, None] * X, np.zeros((90, 41)), np.repeat(zz[:, None], 41, 1)], -1)
    for sd in (1, -1): Q = Pb.copy(); Q[..., 1] = sd * (.030 * (1 - np.abs(X)[None] ** 1.1) * np.minimum(1, w / .09)[:, None] + .012 * np.exp(-(X / .10) ** 2)[None] * np.minimum(1, w / .09)[:, None]); t.grid(Q if sd < 0 else Q[:, ::-1], (STEEL[0], 1, .24), .8)
    tassel(t, (0, -.0, 3.42), .36, .115, ('#1a1410', 0, .75), BRASS, 3, (-.10, 0)); return dict(yaw=-16, pitch=13)


def samudragupta(t):
    """The bow-shaped veena (arched harp): a boat-like body covered with skin, a neck that rises and bends over, strings of gut tied to it with cords."""
    n, m = 300, 120; s_ = np.sin(np.linspace(-1, 1, n) * math.pi / 2); x = 1.62 * s_; w = .43 * np.clip(1 - np.abs(s_) ** 2.6, 0, 1) ** .62 + .006; deep = .47 * np.clip(1 - np.abs(s_ + .06) ** 2.8, 0, 1) ** .60 + .008; lift = .15 * np.abs(s_) ** 2.4 + .05 * s_; a = np.linspace(0, math.pi, m); c, d = np.cos(a), np.sin(a); P = np.stack([np.repeat(x[:, None], m, 1), -w[:, None] * c, lift[:, None] - deep[:, None] * d ** .86], -1); S, A = np.meshgrid(s_, a / math.pi, indexing='ij'); rim = np.minimum(A, 1 - A); G = (np.abs(rim - .150) < .010) | (np.abs(rim - .285) < .010); vb = (rim > .165) & (rim < .270); G = np.maximum(G, vb * leafwork(S * 15, (rim - .165) / .105)); rib = np.zeros_like(S)
    for q in (-.80, -.40, 0, .40, .80): G = np.maximum(G, (np.abs(S - q) < .012) & (rim > .285)); G = np.maximum(G, (np.abs(np.abs(S - q) - .022) < .004) & (rim > .285))
    G = nd.gaussian_filter(G.astype(float), .7); grain = noise((n, m), (16, 1.2), 3) * .16 + noise((n, m), (40, 5), 4) * .12; wood = mixc('#5a1f10', '#2a0d07', np.clip(.35 + grain, 0, 1)); g2 = G[..., None]; col = wood * (1 - g2) + lin(GOLD[0]) * g2; t.grid(raised(P, .012 * G)[:, ::-1], (col[:, ::-1], G[:, ::-1] * 1., (.34 - .06 * G)[:, ::-1]), .55, caps=False)
    # the skin, drawn tight over the opening, laced under the rim; the rib under it to which the strings go
    k = np.linspace(-1, 1, 90); S, K_ = np.meshgrid(s_, k, indexing='ij'); ridge = .055 * np.exp(-(K_ * w[:, None] / .045) ** 2) * (np.abs(S) < .86); sag = -.045 * (1 - K_ ** 2) * (1 - S ** 2); Z = lift[:, None] + .024 + sag + ridge; Ps = np.stack([np.repeat(x[:, None], 90, 1), K_ * (w[:, None] + .012), Z], -1); stain = noise((n, 90), 16, 8) * .10 + noise((n, 90), 3, 9) * .04 + .42 * sm((np.abs(K_) - .74) / .26) + .25 * sm((np.abs(S) - .8) / .2); holes = np.zeros_like(S)
    for hx in (-.42, .30):
        for sd in (-1, 1): dd = np.hypot((S - hx) * 1.62, K_ * w[:, None] - sd * .22); holes = np.maximum(holes, dd < .055); Z += .006 * (np.abs(dd - .062) < .010)
    Ps[..., 2] = Z - .07 * nd.gaussian_filter(holes, 1); cs = mixc('#e2c795', '#94612e', np.clip(.10 + stain, 0, 1)); cs = cs * (1 - holes[..., None] * .93); t.grid(Ps, (cs, 0, .48), .35)
    for sd in (-1, 1):
        q = [(x[i], sd * (w[i] + .016), lift[i] + .012) for i in range(12, n - 12, 6)]; t.tube(q, .020, ('#8c1a10', 0, .7), n=8, sub=3)
        for j_ in np.linspace(-.95, .95, 42):
            i = int(np.argmin(abs(s_ - j_))); t.tube([(x[i], sd * (w[i] + .02), lift[i] + .01), (x[i] + .016, sd * (w[i] * .985 + .022), lift[i] - deep[i] * .085), (x[i] + .034, sd * (w[i] * .95 + .012), lift[i] - deep[i] * .20)], .0085, ('#d8b27a', 0, .7), n=6, sub=4); t.ball((x[i] + .036, sd * (w[i] * .95 + .010), lift[i] - deep[i] * .205), .019, GOLD, n=10)
    # the neck
    N = np.array(spline([(1.42, 0, .10), (1.66, 0, .28), (1.95, 0, .72), (2.02, 0, 1.28), (1.86, 0, 1.86), (1.48, 0, 2.36), (.98, 0, 2.66), (.62, 0, 2.74)], 40)); N = even(N, 420); rr = np.interp(np.linspace(0, 1, 420), [0, .06, .3, .7, 1], [.125, .135, .105, .080, .058]); T, Nn, B = frames(N, up=(0, 1, 0)); b = np.linspace(0, TAU, 40, endpoint=False); Pn = N[:, None] + rr[:, None, None] * (np.cos(b)[None, :, None] * B[:, None] + np.sin(b)[None, :, None] * Nn[:, None]); l = np.linspace(0, 1, 420)[:, None]; Gd = np.zeros((420, 40))
    for q in (.075, .10, .93, .955, .98): Gd = np.maximum(Gd, np.abs(l - q) < .006)
    Gd = np.maximum(Gd, ((l > .11) & (l < .20)) * leafwork(b[None] / TAU * 4, (l - .11) / .09)); Gd = nd.gaussian_filter(Gd * 1., .6); g2 = Gd[..., None]; cw = mixc('#5e2111', '#2a0d07', np.clip(.35 + noise((420, 40), (30, 1.2), 12, ('nearest', 'wrap')) * .2, 0, 1)); t.grid(raised(Pn, .010 * Gd, cv=True), (cw * (1 - g2) + lin(GOLD[0]) * g2, Gd, .32), .5, cv=True)
    e = N[-1]; f = N[-1] - N[-8]; f /= np.linalg.norm(f); t.ball(e + f * .035, .080, GOLD, n=28); t.ball(e + f * .125, .050, REDWOOD, n=20); t.ball(e + f * .185, .026, GOLD, n=16)
    # seven strings, as the old texts give them, each wound to the neck with red cord whose ends hang down
    g = np.random.default_rng(5)
    for i in range(7):
        q = .40 + i * .078; j = int(q * 419); p = N[j]; tj = T[j]; bx = 1.02 - i * .32; k_ = int(np.argmin(abs(x - bx))); foot = V(bx, 0, lift[k_] - .02 + .075); inn = foot - p; inn /= np.linalg.norm(inn)
        for h in range(5): c = p + tj * (h - 2) * .0215; t.tube([c + (rr[j] + .010) * (math.cos(y) * B[j] + math.sin(y) * Nn[j]) for y in np.linspace(0, TAU, 14, endpoint=False)], .0125, ('#a11a10', 0, .72), n=7, sub=2, closed=True)
        t.tube([p + inn * rr[j] * .8, foot], .0105, ('#f4e8c6', 0, .35), n=6, sub=2); t.ball(foot, .021, DARKWOOD, n=10)
        s0 = p + V(0, -rr[j] - .012, -.01); l_ = .30 + .05 * g.random(); t.tube([s0, s0 + (.012, -.03, -l_ * .4), s0 + (.0, -.035, -l_)], .011, ('#a11a10', 0, .72), n=6, sub=6); tassel(t, s0 + (0, -.035, -l_ + .02), .13, .033, ('#b3200f', 0, .75), GOLD, i)
    t.ball((-1.655, 0, lift[0] + .005), .050, GOLD, n=20); t.ball((-1.72, 0, lift[0] + .012), .026, REDWOOD, n=14)
    # two low feet so that it stands
    for q in (-.62, .52): i = int(np.argmin(abs(s_ - q))); t.tube([(x[i], -.27, lift[i] - deep[i] - .075), (x[i], -.12, lift[i] - deep[i] + .02), (x[i], .12, lift[i] - deep[i] + .02), (x[i], .27, lift[i] - deep[i] - .075)], .050, DARKWOOD, n=14, sub=10)
    return dict(yaw=24, pitch=21)


PLAY = 'porus chandragupta ashoka samudragupta pulakeshin naiki prithviraj hammir krishnadevaraya sanga durgavati pratap shivaji bajirao chandbibi akbar'.split()
THINGS = PLAY + 'rajaraja rajendra rudrama skandagupta yashodharman lachit marthanda tipu'.split()


def maker(name):
    if name in globals(): return globals()[name]
    import importlib
    for m in ('things_a', 'things_b', 'things_c'):
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), m + '.py')) and hasattr(importlib.import_module(m), name): return getattr(importlib.import_module(m), name)


# ------------------------------------------------------------------ light and camera
def material(bpy):
    m = bpy.data.materials.new('skin'); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; new = T.nodes.new; L = T.links.new
    c = new('ShaderNodeVertexColor'); c.layer_name = 'col'; q = new('ShaderNodeVertexColor'); q.layer_name = 'q'; s = new('ShaderNodeSeparateColor'); L(q.outputs[0], s.inputs[0]); co = new('ShaderNodeTexCoord')
    def tex(scale, det, rough=.6): n = new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; L(co.outputs['Object'], n.inputs['Vector']); return n
    def ramp(src, a, b_): r = new('ShaderNodeMapRange'); r.inputs[1].default_value = a; r.inputs[2].default_value = b_; r.interpolation_type = 'SMOOTHSTEP'; L(src, r.inputs[0]); return r.outputs[0]
    def math_(op, a, b_): n = new('ShaderNodeMath'); n.operation = op; [L(v, n.inputs[i]) if not isinstance(v, (int, float)) else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, b_))]; return n.outputs[0]
    def mix(f, a, b_): n = new('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0]) if not isinstance(f, float) else setattr(n.inputs[0], 'default_value', f); [L(v, n.inputs[i]) if not isinstance(v, tuple) else setattr(n.inputs[i], 'default_value', v) for i, v in ((6, a), (7, b_))]; return n.outputs[2]
    big, small = tex(2.6, 5), tex(24, 4); g = new('ShaderNodeNewGeometry'); ao = new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .16; ao.samples = 6
    blot = new('ShaderNodeHueSaturation'); L(c.outputs[0], blot.inputs['Color']); L(math_('ADD', math_('MULTIPLY', big.outputs[0], .55), math_('ADD', math_('MULTIPLY', small.outputs[0], .22), .60)), blot.inputs['Value'])
    dirt = math_('MULTIPLY', ramp(ao.outputs['AO'], .95, .25), .80); c1 = mix(dirt, blot.outputs[0], (.012, .007, .004, 1)); edge = math_('MULTIPLY', ramp(g.outputs['Pointiness'], .515, .60), math_('MULTIPLY', s.outputs[2], .55)); lite = new('ShaderNodeHueSaturation'); lite.inputs['Value'].default_value = 1.7; lite.inputs['Saturation'].default_value = .85; L(c.outputs[0], lite.inputs['Color']); L(mix(edge, c1, lite.outputs[0]), b.inputs['Base Color'])
    L(math_('MULTIPLY', s.outputs[0], math_('SUBTRACT', 1., math_('MULTIPLY', dirt, .7))), b.inputs['Metallic']); L(math_('ADD', s.outputs[1], math_('ADD', math_('MULTIPLY', math_('SUBTRACT', big.outputs[0], .5), .30), math_('MULTIPLY', dirt, .35))), b.inputs['Roughness'])
    bp = new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .02; L(small.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m


def picture(name):
    import bpy
    from mathutils import Matrix, Vector
    t = Thing(); view = maker(name)(t); P, F, C = np.vstack(t.v), np.vstack(t.f), np.vstack(t.c); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; tri = F[:, 2] == F[:, 3]
    loops = np.concatenate([F[~tri].ravel(), F[tri][:, :3].ravel()]); tot = np.concatenate([np.full((~tri).sum(), 4), np.full(tri.sum(), 3)]); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops.astype('i4')); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(tot)[:-1]].astype('i4')); me.polygons.foreach_set('loop_total', tot.astype('i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(tot), bool))
    for n, A in (('col', C[:, :3]), ('q', C[:, 3:6])): a = me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[A, np.ones(len(A))].astype('f4').ravel())
    me.set_sharp_from_angle(angle=R(42)); me.materials.append(material(bpy)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    # the camera looks along -Y, from pitch above; the thing is turned by yaw
    M = turn('x', view.get('lean', 0)) @ turn('y', view.get('roll', 0)) @ turn('z', view['yaw']); o.matrix_world = Matrix(M.tolist()); Q = P @ M[:3, :3].T; p = R(view['pitch']); fw = V(0, math.cos(p), -math.sin(p)); up = V(0, math.sin(p), math.cos(p)); X, Y = Q[:, 0], Q @ up; cx, cy = (X.min() + X.max()) / 2, (Y.min() + Y.max()) / 2; size = max(np.ptp(X), np.ptp(Y)) * 1.03
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = size; cam.clip_end = 200; k = bpy.data.objects.new('c', cam); mid = V(cx, 0, 0) + up * cy; k.location = mid - fw * 40; k.rotation_euler = Vector(fw).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(k); sc.camera = k
    def light(d, e, s, col): L = bpy.data.lights.new('l', 'AREA'); L.energy = e * size * size; L.size = s * size; L.color = col; q = bpy.data.objects.new('l', L); loc = mid + (V(1, 0, 0) * d[0] + up * d[1] - fw * d[2]) * size; q.location = loc; q.rotation_euler = Vector(mid - loc).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(q)
    light((-1.25, 1.35, 1.15), 62, .85, (1, .95, .86)); light((1.6, .5, -.4), 26, .9, (.80, .88, 1)); light((.5, -1.0, 1.7), 9, 1.6, (1, .90, .78)); light((-1.5, -.1, .2), 10, .7, (1, .93, .84))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; T = w.node_tree; bg = T.nodes['Background']; co, sp, r = T.nodes.new('ShaderNodeTexCoord'), T.nodes.new('ShaderNodeSeparateXYZ'), T.nodes.new('ShaderNodeValToRGB'); T.links.new(co.outputs['Generated'], sp.inputs[0]); mr = T.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; T.links.new(sp.outputs[2], mr.inputs[0]); T.links.new(mr.outputs[0], r.inputs[0]); T.links.new(r.outputs[0], bg.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0, (.26, .19, .12, 1); e[1].position, e[1].color = 1, (.95, .93, .90, 1); [setattr(e.new(q), 'color', c) for q, c in ((.46, (.13, .10, .08, 1)), (.56, (.30, .29, .29, 1)))]; bg.inputs[1].default_value = .62
    n = 384 if QUICK else 768; sc.render.engine = 'CYCLES'; sc.cycles.samples = 40 if QUICK else 160; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 5; sc.cycles.seed = 2; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = n; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', 2)); sc.cycles.filter_width = 1.1
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; f = os.path.abspath(os.path.join(OUT, 'obj_%s.png' % name)); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    from PIL import Image
    im = Image.open(f).convert('RGBA'); im.save(f, optimize=True); a = np.array(im)[..., 3] > 8; ys, xs = np.nonzero(a); print('object', name, len(P), 'points, picture', xs.min(), ys.min(), xs.max(), ys.max(), flush=True)


def sheet():
    from PIL import Image, ImageDraw, ImageFont
    got = [n for n in THINGS if os.path.exists(os.path.join(OUT, 'obj_%s.png' % n))]; B = 384 if len(got) < 7 else 256; W = min(len(got), 6); rows = -(-len(got) // W); f = ImageFont.load_default(15); o = Image.new('RGB', (W * (B + 16) + 16, rows * (B + 150) + 10)); g = np.random.default_rng(1); a = nd.gaussian_filter(g.standard_normal((o.height, o.width)), 14); a = a / a.std() * 5 + g.standard_normal(a.shape) * 2; o = Image.fromarray(np.clip(np.array([209, 184, 138]) + a[..., None], 0, 255).astype('uint8')); d = ImageDraw.Draw(o)
    for i, n in enumerate(got): im = Image.open(os.path.join(OUT, 'obj_%s.png' % n)); x, y = 16 + i % W * (B + 16), 10 + i // W * (B + 150); b = im.resize((B, B), Image.LANCZOS); o.paste(b, (x, y), b); b = im.resize((96, 96), Image.LANCZOS); o.paste(b, (x + 20, y + B + 14), b); d.text((x + 130, y + B + 60), n, (50, 34, 18), f, 'lm')
    o.save(os.path.join(OUT, 'sheet.png'), optimize=True); print('sheet', o.size)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if WHAT == 'sheet': sheet()
    else: [picture(n) for n in WHAT.split(',')]
