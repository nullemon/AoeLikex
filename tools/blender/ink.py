"""Draws our Blender figures as a drawing in pen and ink. Nothing is rendered or filtered: from the meshes come the outlines, the folds, the direction of the form and the light; every line is one stroke of the pen with its own pressure.
    import ink; ink.PICTURES['haldighati_1'](folder)      figures: <folder>/<figure>.npz of story_ink.py"""
import ctypes, math, os, subprocess, tempfile
import numpy as np
from scipy import ndimage as nd
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); V3 = lambda *a: np.array(a, float); f4, i4 = np.float32, np.int32
def lib():
    so = os.path.join(tempfile.gettempdir(), 'ink_%d.so' % int(os.path.getmtime(os.path.join(HERE, 'ink.c'))))
    if not os.path.exists(so): subprocess.check_call(['cc', '-O3', '-ffast-math', '-shared', '-fPIC', '-o', so, os.path.join(HERE, 'ink.c'), '-lm'])
    L = ctypes.CDLL(so); F = np.ctypeslib.ndpointer(f4, flags='C'); I = np.ctypeslib.ndpointer(i4, flags='C'); B = np.ctypeslib.ndpointer(np.uint8, flags='C'); i, f = ctypes.c_int, ctypes.c_float
    L.nearest.argtypes = [F, I, i, i, i, F, I, F]; L.streams.argtypes = [F, F, F, I, F, i, i, I, i, f, f, F, i, I, i]; L.pen.argtypes = [F, I, i, F, i, i, f]; L.thin.argtypes = [B, i, i]; L.chains.argtypes = [B, i, i, I, i, I, i]; return L
C = lib()
g1 = nd.gaussian_filter
def soft(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def look(eye, aim): z = eye - aim; z /= np.linalg.norm(z); x = np.cross((0, 0, 1), z); x /= np.linalg.norm(x); return np.stack([x, np.cross(z, x), z], 1)


class View:
    """The eye. W, H: points of the drawing board (the picture is made smaller afterwards)."""
    def __init__(s, eye, aim, lens, W, H, shift=(0, 0)): s.eye, s.R, s.f, s.W, s.H, s.sh = V3(*eye), look(V3(*eye), V3(*aim)), lens / 36 * W, W, H, shift
    def __call__(s, P): q = (P - s.eye) @ s.R; z = np.maximum(-q[:, 2], 1e-3); return np.stack([q[:, 0] / z * s.f + s.W * (.5 + s.sh[0]), -q[:, 1] / z * s.f + s.H * (.5 + s.sh[1]), -q[:, 2]], 1).astype(f4)


def near(P, T, W, H): Z = np.full(W * H, 1e9, f4); I = np.full(W * H, -1, i4); B = np.zeros((W * H, 2), f4); C.nearest(np.ascontiguousarray(P, f4), np.ascontiguousarray(T, i4), len(T), W, H, Z, I, B); return Z, I, B


class Sheet:
    """What the eye sees of one figure, point by point: distance, part, normal, own tone, light and shadow."""
    def __init__(s, D, view, sun, tone):
        W, H = view.W, view.H; s.D, s.view, s.W, s.H = D, view, W, H; V, T = D['V'], D['T']; P = view(V); Z, I, B = near(P, T, W, H); ok = I >= 0; t = T[I[ok]]; b = B[ok]; b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1); X = (V[t] * b[..., None]).sum(1); n = (D['N'][t].astype(f4) * b[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; e = view.eye - X; e /= np.linalg.norm(e, axis=1, keepdims=True); n *= np.sign((n * e).sum(1))[:, None]
        full = lambda a, fill=0.: (lambda o: (o.__setitem__(ok, a), o.reshape((H, W) + a.shape[1:]))[1])(np.full((W * H,) + a.shape[1:], fill, f4)); s.X = full(X.astype(f4)); s.ok = ok.reshape(H, W); s.Z = np.where(s.ok, Z.reshape(H, W), 1e3); s.part = np.where(ok, D['G'][np.maximum(I, 0)], -1).reshape(H, W).astype(i4); s.n = full(n @ view.R); s.nv = full((n * e).sum(1).astype(f4)); own = (D['C'][t].astype(f4) * b).sum(1); s.own = full(own, 1.)
        d = V3(*sun); d /= np.linalg.norm(d); x = np.cross((0, 0, 1), d); x /= np.linalg.norm(x); y = np.cross(d, x); O = V.mean(0); rad = np.abs(np.concatenate([(V - O) @ x, (V - O) @ y])).max() * 1.02; S = 2400; k = S / 2 / rad; Q = np.stack([(V - O) @ x * k + S / 2, (V - O) @ y * k + S / 2, 1e3 - (V - O) @ d], 1); sz, _, _ = near(Q, T, S, S); sx, sy, sd = (X - O) @ x * k + S / 2, (X - O) @ y * k + S / 2, 1e3 - (X - O) @ d; lit = 0.
        for ox, oy in ((0, 0), (1.4, .6), (-.6, 1.4), (-1.4, -.6), (.6, -1.4)): lit = lit + (sz[np.clip(sy + oy, 0, S - 1).astype(int) * S + np.clip(sx + ox, 0, S - 1).astype(int)] > sd - .012)
        s.sun = full((np.clip(n @ d, 0, 1) * lit / 5).astype(f4)); up = full(n[:, 2].astype(f4)); r = view.f / np.median(Z[ok])      # points per metre
        s.r = r; m = s.ok.astype(f4); zz = np.where(s.ok, s.Z, 0); occ = 0.
        for q in (.02, .05, .12):       # corners between two forms
            w = q * r; w0 = g1(m, w) + 1e-6; mean = g1(zz, w) / w0; occ = occ + np.clip((s.Z - mean) / q * 1.2 - .12, 0, 1) * s.ok
        s.occ = occ / 3; s.dark = 1 - np.clip(.22 + .95 * s.sun + .16 * up - .75 * s.occ, 0, 1); s.dark[~s.ok] = 0
        for i, nm in enumerate(D['names']):       # own tone of the parts
            a = next((v for k_, v in tone if k_ in nm), None)
            if a is not None and len(a) > 2: q = s.part == i; m_ = np.median(s.own[q]) if q.any() else 1; s.dark[q] += a[2] * np.clip((m_ - s.own[q]) / m_, -.4, 1)
            if a is not None: q = s.part == i; s.dark[q] = np.clip(s.dark[q] * a[1] + a[0], 0, 1)


class Pen:
    """One drawing board: everything laid here is ink, 0 (paper) to 1."""
    def __init__(s, W, H, unit, seed=1): s.W, s.H, s.u = W, H, unit; s.A = np.zeros((H, W), f4); s.g = np.random.RandomState(seed); s.free = np.ones((H, W), f4)      # free: how much of the pressure is left (edges running out)
    def field(s, size, seed): g = np.random.RandomState(seed); a = g1(g.normal(size=(s.H // 8 + 2, s.W // 8 + 2)), size / 8); a /= a.std(); return nd.zoom(a, 8, order=1)[:s.H, :s.W].astype(f4)
    def lay(s, lines, ink=1.):
        """lines: arrays n x 3 (x, y, half width in points)."""
        L = []
        for q in lines:
            i, j = np.clip(q[:, 0], 0, s.W - 1).astype(int), np.clip(q[:, 1], 0, s.H - 1).astype(int); q = q.copy(); q[:, 2] *= s.free[j, i]; on = q[:, 2] > .16
            if on.any(): c = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); L += [q[a:b] for a, b in zip(c[::2], c[1::2]) if b - a > 1]
        if L: C.pen(np.ascontiguousarray(np.concatenate(L), f4), np.array([len(q) for q in L], i4), len(L), s.A, s.W, s.H, ink)
    # ---- outlines
    def trace(s, mask, least):
        m = np.ascontiguousarray(mask.astype(np.uint8)); C.thin(m, s.W, s.H); X = np.zeros((4000000, 2), i4); L = np.zeros(300000, i4); n = C.chains(m, s.W, s.H, X, len(X), L, len(L)); o, r = 0, []
        for k in L[:n]:
            if k >= least: r.append(X[o:o + k].astype(float))
            o += k
        return r
    def contour(s, chains, width, sm=2.2, wob=.35, over=2.5, split=True):
        """Chains of points become strokes: smoothed, pressed harder on the shadow side, thin at both ends, a little beyond the end. width(x, y, nx, ny) in points."""
        out = []; g = s.g; u = s.u
        for q in chains:
            cut = [q]
            if split and len(q) > 130 * u: k = max(1, int(len(q) / (g.uniform(110, 260) * u))); c = np.sort(g.randint(20, len(q) - 20, k)) if k > 1 else [len(q)]; cut = [a for a in np.split(q, c) if len(a) > 8]
            for a in cut:
                b = nd.gaussian_filter1d(a, sm * u, axis=0, mode='nearest')[::max(1, int(1.6 * u))]
                if len(b) < 3: continue
                t = np.gradient(b, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n_ = np.stack([t[:, 1], -t[:, 0]], 1); m = len(b); ex = min(over * u, m) * g.uniform(.3, 1.2); b = np.concatenate([b[:1] - t[:1] * ex, b, b[-1:] + t[-1:] * ex]); n_ = np.concatenate([n_[:1], n_, n_[-1:]]); w = width(b[:, 0], b[:, 1], n_[:, 0], n_[:, 1]); w = nd.gaussian_filter1d(w, 5, mode='nearest'); l = np.linspace(0, 1, len(b)); e = min(.5, 14 * u / (len(b) * 1.6 * u)); w = w * np.clip(np.minimum(l, 1 - l) / e, 0, 1) ** .6 * (1 + .22 * nd.gaussian_filter1d(g.normal(size=len(b)), 7) * 2.6); b = b + n_ * (nd.gaussian_filter1d(g.normal(size=len(b)), 14, mode='nearest') * 6 * wob * u)[:, None]; out.append(np.column_stack([b, np.maximum(w, 0)]))
        return out
    # ---- hatching
    def hatch(s, dx, dy, dark, part, sep, lo, hi, w0, w1, least=9, most=70, seed=0, gaps=.0):
        """Lines along (dx, dy) where dark > lo; the darker the closer and the heavier (up to hi)."""
        u = s.u; q = np.clip((dark - lo) / (hi - lo), 0, 1); q = np.where(dark > lo, np.maximum(q, 1e-3), 0)
        if gaps: q = np.where(s.field(26 * u, 90 + seed) > gaps, q, 0)
        dist = (sep[0] + (sep[1] - sep[0]) * q) * u; k = np.flatnonzero(q.ravel() > 0); s.g.shuffle(k); k = k[:900000]; k = k[np.argsort(-q.ravel()[k] + s.g.rand(len(k)) * .7)]; X = np.zeros((6000000, 2), f4); L = np.zeros(400000, i4); c = lambda a, t=f4: np.ascontiguousarray(a, t); n = C.streams(c(dx), c(dy), c(q), c(part, i4), c(dist), s.W, s.H, c(k, i4), len(k), least * u, most * u, X, len(X), L, len(L)); out = []; o = 0; g = s.g
        for m in L[:n]:
            p = X[o:o + m][::2]; o += m
            if len(p) < 3: continue
            i, j = p[:, 0].astype(int), p[:, 1].astype(int); l = np.linspace(0, 1, len(p)); l = l if g.rand() < .8 else l[::-1]; w = (w0 + (w1 - w0) * q[j, i]) * u * g.uniform(.75, 1.2); w = w * np.minimum(1, l / .12) ** .5 * np.minimum(1, (1 - l) / .45) ** .7; p = nd.gaussian_filter1d(p.astype(float), 1.5, axis=0, mode='nearest') + g.normal(size=2) * .25 * u; out.append(np.column_stack([p, w]))
        return out


def form(S, pre, near_=.018, bias=.10):
    """The direction across the form (round a limb, over a fold) at every point, smoothed; where the form is flat, the slant of the hand."""
    r = S.r * near_; m = S.ok.astype(f4); J = [0., 0., 0.]
    for k in range(3):
        a = np.where(S.ok, S.n[..., k], 0); gx, gy = g1(a, 1.6 * pre, order=(0, 1)), g1(a, 1.6 * pre, order=(1, 0)); J[0] = J[0] + gx * gx; J[1] = J[1] + gy * gy; J[2] = J[2] + gx * gy
    e = nd.binary_erosion(S.ok & (nd.maximum_filter(S.part, 5) == nd.minimum_filter(S.part, 5)), iterations=3).astype(f4); J = [g1(j * e, r) for j in J]; q = bias * np.percentile((J[0] + J[1])[S.ok], 60); a = math.radians(-48); J = [J[0] + q * math.cos(a) ** 2, J[1] + q * math.sin(a) ** 2, J[2] + q * math.sin(a) * math.cos(a)]; t = .5 * np.arctan2(2 * J[2], J[0] - J[1]); return np.cos(t).astype(f4), np.sin(t).astype(f4)


def turned(dx, dy, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return dx * c - dy * s, dx * s + dy * c


def locks(D):
    """Mane and tail are kept as narrow bands of a mesh: back to single hairs."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for i, nm in enumerate(D['names']):
        if not nm.endswith('hair|hair'): continue
        T = D['T'][D['G'] == i]; a = T.min(); n = T.max() - a + 1; q = T - a; k, l = connected_components(coo_matrix((np.ones(2 * len(q)), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), (n, n)), False); c = np.bincount(l); o = np.argsort(l, kind='stable'); at = np.r_[0, np.cumsum(c)]; H, R = [], []
        for j in range(k):
            if c[j] in (14, 16, 30): v = o[at[j]:at[j + 1]] + a; p = D['V'][v].reshape(-1, 2, 3).mean(1); H.append(p); R.append(len(p))
        if H: D['H'] = np.concatenate([D['H']] + H); D['R'] = np.r_[D['R'], R]; D['HG'] = np.r_[D['HG'], [{15: 'tail', 8: 'mane', 7: 'forelock'}[x] for x in R]]; t = np.zeros(n, bool); t[np.isin(l, np.flatnonzero(np.isin(c, (14, 16, 30))))] = True; keep_ = np.ones(len(D['T']), bool); keep_[np.flatnonzero(D['G'] == i)[t[q[:, 0]]]] = False; D['T'], D['G'] = D['T'][keep_], D['G'][keep_]
    return D


def load(folder, name, drop=('eye_clear', 'eye_wet', 'eye_corner')):
    D = locks(dict(np.load(os.path.join(folder, name + '.npz')))); n = D['names']; bad = np.array([any(q in k for q in drop) for k in n]); k = ~bad[D['G']]; D['T'], D['G'] = D['T'][k], D['G'][k]; return D


def eyes(S, D, gaze):
    """Iris and pupil, dark, with one spot of light."""
    g = V3(*gaze); g /= np.linalg.norm(g)
    for i, nm in enumerate(D['names']):
        if not nm.startswith('eye_ball'): continue
        q = S.part == i
        if not q.any(): continue
        v = D['V'][np.unique(D['T'][D['G'] == i])]; c = (v.min(0) + v.max(0)) / 2; d = S.X[q] - c; d /= np.linalg.norm(d, axis=1, keepdims=True); a = np.degrees(np.arccos(np.clip(d @ g, -1, 1))); S.dark[q] = np.where(a < 30, np.where(a < 11, 1., np.where(a > 23, .95, .72)), .16)


def strands(S, D, pen, view, rules):
    """The hair of the figure, strand by strand. rules: name -> (part of the strands, half width, nearest distance to the light side)."""
    if not len(D['R']): return []
    P = view(D['H']); o = np.r_[0, np.cumsum(D['R'])]; Z = nd.maximum_filter(S.Z, 3); out = []; g = pen.g
    for i, (nm, k) in enumerate(zip(D['HG'], D['R'])):
        r = next((v for a, v in rules.items() if nm.startswith(a)), None)
        if r is None or g.rand() > r[0]: continue
        q = P[o[i]:o[i] + k]; x, y = np.clip(q[:, 0], 0, S.W - 1).astype(int), np.clip(q[:, 1], 0, S.H - 1).astype(int); on = q[:, 2] < Z[y, x] + .012
        if on.sum() < 2: continue
        q = q[on]; t = np.linspace(0, 1, len(q)); f = np.linspace(0, 1, max(4, int(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1).sum() / 3))); q = np.column_stack([np.interp(f, t, q[:, 0]), np.interp(f, t, q[:, 1])]); out.append(np.column_stack([q, r[1] * pen.u * g.uniform(.6, 1.3) * (1 - f) ** .5 * np.minimum(1, f / .1 + .4)]))
    return out


def rings(S, D, pen, view, lo=.25):
    """The shirt of mail: small bows, row by row, dense in the shadow, few in the light."""
    R = D['rings']
    if not len(R): return []
    c = R.mean(1); n = np.cross(R[:, 1] - R[:, 0], R[:, 3] - R[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); P = view(c); x, y = np.clip(P[:, 0], 0, S.W - 1).astype(int), np.clip(P[:, 1], 0, S.H - 1).astype(int); e = view.eye - c; e /= np.linalg.norm(e, axis=1, keepdims=True); k = np.flatnonzero((P[:, 2] < S.Z[y, x] + .02) & ((n * e).sum(1) > .15)); Q = view(R[k].reshape(-1, 3)).reshape(-1, 4, 3); d = S.dark[y[k], x[k]]; g = pen.g; F = pen.field(16 * pen.u, 5); out = []
    for q, a, i in zip(Q, d, k):
        if a + .16 * F[y[i], x[i]] + g.normal() * .05 < lo: continue
        m = q[:, :2].mean(0); u, v = (q[1, :2] - q[0, :2]) * .5, (q[3, :2] - q[0, :2]) * .5; v = v if v[1] > 0 else -v; t = np.linspace(.1, .9, 7) * np.pi; b = m + np.cos(t)[:, None] * u * .8 + np.sin(t)[:, None] * v * .8; out.append(np.column_stack([b, pen.u * (.38 + .75 * a) * np.sin(np.linspace(.25, 2.9, 7))]))
    return out


def figure(D, view, pen, sun, tone, gaze=None, hair=None, weight=1., fill=.90, lines=True):
    """One figure: outlines, folds, shadow in two or three layers, solid blacks."""
    u = pen.u * weight; S = Sheet(D, view, sun, tone); pen.S = S
    if gaze: eyes(S, D, gaze)
    names = list(D['names']); has = lambda *k: np.isin(S.part, [i for i, n in enumerate(names) if any(q in n for q in k)]); mail = has('leather_edge') & False
    dark = g1(S.dark, .8 * u); dark[~S.ok] = 0
    # outlines
    z = S.Z; jump = lambda a, ax: np.abs(np.diff(a, axis=ax)); E = np.zeros_like(S.ok); O = E.copy()
    for ax in (0, 1):
        dz = jump(z, ax); dp = jump(S.part, ax) > 0; a = (slice(0, -1), slice(None)) if ax == 0 else (slice(None), slice(0, -1)); E[a] |= (dz > .022) | dp; O[a] |= dz > .25
    hairy = has('hair'); E &= ~nd.binary_erosion(hairy, iterations=2); E = nd.binary_closing(E, iterations=1); O2 = nd.binary_dilation(O, iterations=3); sh = nd.gaussian_filter(np.where(S.ok, S.dark, .0), 3 * u) / (nd.gaussian_filter(S.ok.astype(f4), 3 * u) + 1e-3); L = V3(*sun) @ view.R; L = L[:2] / np.linalg.norm(L[:2]); at = lambda A, x, y: A[np.clip(y, 0, pen.H - 1).astype(int), np.clip(x, 0, pen.W - 1).astype(int)]
    def width(x, y, nx, ny): return u * (.42 + 1.15 * at(sh, x, y) ** 1.3 + at(O2, x, y) * (.35 + .75 * at(sh, x, y)))
    pen.lay(pen.contour(pen.trace(E, 9 * pen.u), width, sm=1.6))
    # folds: where the surface turns away and comes back
    nv = g1(np.where(S.ok, S.nv, 1), 1.5 * u); xx, yy, xy = (g1(nv, 1.6 * u, order=o) for o in ((0, 2), (2, 0), (1, 1))); h = np.sqrt((xx - yy) ** 2 / 4 + xy ** 2); k = ((xx + yy) / 2 + h) * u * u; inner = nd.binary_erosion(S.ok & ~nd.binary_dilation(E, iterations=int(2 * u)), iterations=2) & ~hairy; th = nd.binary_opening((k > .012) & inner); th &= ~nd.binary_erosion(th, iterations=int(3 * u)); pen.lay(pen.contour(pen.trace(th, 12 * pen.u), lambda x, y, a, b: u * np.clip(.15 + 22 * at(k, x, y), 0, .85) * (.55 + .8 * at(sh, x, y)), sm=2.2, over=1))
    # shadow
    dx, dy = form(S, u); sm = g1(dark, 2.0 * u) / (g1(S.ok.astype(f4), 2.0 * u) + 1e-3); sm = np.where(S.ok & ~hairy, .5 * sm + .5 * dark, 0); part = S.part
    no = has('eye'); a = np.where(no, 0, sm); pen.lay(pen.hatch(dx, dy, a, part, (5.2, 2.7), .40, .85, .30, .72, least=8, most=54, seed=1, gaps=-1.1)); q = turned(dx, dy, 38); pen.lay(pen.hatch(*q, a, part, (4.6, 2.6), .62, .95, .34, .80, least=7, most=44, seed=2)); q = turned(dx, dy, -32); pen.lay(pen.hatch(*q, a, part, (3.6, 2.2), .78, 1., .40, .9, least=6, most=34, seed=3))
    b = g1(np.where(no, S.dark, sm), .7 * u) + pen.field(5 * u, 9) * .025; b = np.where(S.ok & ~hairy, b, 0); blk = np.clip((b - fill) / .02, 0, 1) * pen.free ** .5; pen.A = np.maximum(pen.A, g1(blk.astype(f4), .5) * (blk > 0))
    if hair: pen.lay(strands(S, D, pen, view, hair))
    pen.lay(rings(S, D, pen, view)); return S


def paper(pen, size, path, tint=(.955, .925, .86)):
    """Ink alone with transparency (for the page) and one copy on plain paper, to look at."""
    a = np.clip(pen.A, 0, 1); im = Image.fromarray((a * 255).astype(np.uint8)).resize(size, Image.LANCZOS); k = np.asarray(im) / 255.; ink = V3(.075, .062, .055); g = np.random.RandomState(2); r = 1 - .06 * g1(g.normal(size=k.shape), 1.2) * 1.5; k_ = np.clip(k * r, 0, 1); rgba = np.dstack([np.broadcast_to(ink, k.shape + (3,)), k_]); Image.fromarray((rgba * 255).astype(np.uint8), 'RGBA').save(path + '.png'); p = np.array(tint); Image.fromarray(((p * (1 - k_[..., None]) + ink * k_[..., None]) * 255).astype(np.uint8)).save(path + '_paper.jpg', quality=93)


TONE_HERO = [('herohair', (.75, .3)), ('cloth_turban', (.20, .95)), ('cloth_sash', (.24, .9)), ('cloth_under', (.10, .8)), ('leather_edge', (.25, .8)), ('cloth_', (-.10, .85)), ('steel', (.02, .95)), ('gold', (.0, .8)), ('pearl', (-.2, .8)), ('skin_', (-.06, .95)), ('lance|iron', (.1, .9)), ('lance|hair', (.4, .8)), ('lance', (.15, .9)), ('herocloth', (-.08, .85)), ('herocoat', (-.10, .95, .75)), ('heroeye', (.96, .04)), ('housing', (.24, .85)), ('heroleather', (.45, .7)), ('heroiron', (.35, .7)), ('herobrass', (.1, .8)), ('heroskin', (.0, .9))]
HAIR = {'mane': (.5, .75), 'forelock': (.5, .7), 'tail': (.5, .8), 'tassel': (.8, .5), 'hair_brow': (.55, .55), 'hair_lash': (.8, .5), 'hair_beard': (.22, .5), 'hair_head': (.4, .5), 'plume': (.35, .45)}
def haldighati_1(folder, W=1640, H=1440, over=1.5, only=None):
    w, h = int(W * over), int(H * over); pen = Pen(w, h, over); v = View((7.4, -3.5, 1.15), (-.05, .02, 1.62), 98, w, h, (-.02, 0)); y, x = np.mgrid[0:h, 0:w].astype(f4); n = pen.field(60 * over, 4) * 55 * over; pen.free = (soft((h * .97 - y + n) / (h * .22)) * soft((y + n * .5) / (h * .05) + .3)).astype(f4)
    figure(load(folder, 'hero'), v, pen, (.35, -1., .75), TONE_HERO, gaze=(1, -.10, -.05), hair=HAIR); paper(pen, (W, H), os.path.join(folder, 'haldighati_1'))
PICTURES = dict(haldighati_1=haldighati_1)
