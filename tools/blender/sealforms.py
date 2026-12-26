"""The forms on the seals of the campaign map, cut as a die cutter does: a true body seen from the side, pressed into low relief with a firm
outline, then the burin: eyes, hair, folds, straps, joints. seals.py puts them on their metal or wax and lights them.

Bodies come from our own models of the opening film (opening_horse.py, opening_elephant.py) or are built here bone by bone (Clay).
Every form gives (height, outline): height in seal units (the seal is 128 across), K samples per unit, any size of picture; seals.py fits it into the round.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
K = 8
CACHE = os.environ.get('SEALCACHE', '/tmp/sealcache')
R = math.radians
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
G = lambda a, s: nd.gaussian_filter(a.astype(np.float32), s * K)


def spline(P, n=24, closed=False):
    P = np.array(P, float); m = len(P)
    if m < 3 and not closed: t = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - t) + P[-1] * t
    Q = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = Q[i:i + 4]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + ([] if closed else [P[-1:]]))


class Die:
    """A field of heights W x H units, x to the right, y up, with its outline."""
    def __init__(s, W, H): s.W, s.H = W, H; s.nx, s.ny = int(W * K), int(H * K); s.h = np.zeros((s.ny, s.nx), np.float32); s.m = np.zeros((s.ny, s.nx), bool); s.y, s.x = np.mgrid[0:s.ny, 0:s.nx].astype(np.float32); s.x = s.x / K; s.y = H - s.y / K; s.g = np.random.default_rng(4)
    def px(s, P): P = np.asarray(P, float); return np.stack([P[:, 0] * K, (s.H - P[:, 1]) * K], 1)
    def draw(s, fn): im = Image.new('L', (s.nx, s.ny)); fn(ImageDraw.Draw(im)); return np.array(im) > 127
    def poly(s, P, soft=True, n=12): q = s.px(spline(P, n, True) if soft else P); return s.draw(lambda d: d.polygon([tuple(p) for p in q], fill=255))
    def dist(s, M): return nd.distance_transform_edt(np.pad(M, 1))[1:-1, 1:-1].astype(np.float32) / K
    def stroke(s, P, w, taper=(1., 0.), n=24, straight=False):
        """Outline of a stroke of the burin; taper: how much of the width is left at the start and at the end."""
        q = s.px(np.asarray(P, float) if straight else spline(P, n)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; k = max(int(L[-1] / 1.5), 2); t = np.linspace(0, 1, k); q = np.stack([np.interp(t * L[-1], L, q[:, i]) for i in (0, 1)], 1)
        r = np.maximum(w * K / 2 * np.minimum(1, np.minimum(taper[0] + (1 - taper[0]) * t / .3, taper[1] + (1 - taper[1]) * (1 - t) / .45)), .55)
        return s.draw(lambda d: [d.ellipse((x - a, y - a, x + a, y + a), fill=255) for (x, y), a in zip(q, r)])
    def cut(s, P, w, deep=.5, taper=(.3, .0), on=None, **k): M = s.stroke(P, w, taper, **k); M = M if on is None else M & on; s.h -= deep * np.minimum(s.dist(M) / (w / 2), 1); return M
    def lay(s, M, rise, edge=.5, own=True, flat=.35):
        """A thing that lies on what is there: it follows the ground under it, softened, and stands above it by rise."""
        g = np.where(s.m, s.h, 0); base = G(g, 1.2) / np.maximum(G(s.m, 1.2), .15) if s.m.any() else g; base = np.where(s.m | (base > 0), base, 0) * (1 - flat); d = s.dist(M); t = np.clip(d / edge, 0, 1); n = base + rise * np.sqrt(1 - (1 - t) ** 2); s.h = np.where(M, np.maximum(n, s.h * (0 if own else 1)), s.h); s.m = s.m | M; return M
    def strap(s, P, w, rise=.55, **k): return s.lay(s.stroke(P, w, k.pop('taper', (1, 1)), **k), rise, w * .42, flat=0)
    def groove(s, M, w=.45, deep=.5): d = nd.distance_transform_edt(~M) / K; s.h -= np.where(~M & s.m, deep * np.clip(1 - d / w, 0, 1), 0)          # a dark line all round a thing, on what lies below it
    def dome(s, x, y, r, rise, ry=None): t = np.clip(1 - ((s.x - x) / r) ** 2 - ((s.y - y) / (ry or r)) ** 2, 0, 1); M = t > 0; s.h = np.where(M, s.h + rise * np.sqrt(t), s.h); s.m |= M; return M


def noise(shape, f, seed=0, fy=None):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), ((fy or f) * K / 2, f * K / 2)); return (a / a.std()).astype(np.float32)


# ------------------------------------------------------------------ from a true body to low relief
def press(D, m, deep=2.6, fine=1., step=1.0, wide=9., bevel=.35):
    """D: how far each point stands towards us (units). Large forms are pressed flat, muscles and creases stay, what lies behind is set off by a cut line."""
    w = lambda a, s: G(np.where(m, a, 0), s) / np.maximum(G(m, s), 1e-3); lo, md = w(D, wide), w(D, 1.5); a, b = np.percentile(lo[m], (2, 98)); big = np.clip((lo - a) / (b - a + 1e-6), 0, 1)
    out = deep * (.45 * big + .55 * smooth((D - np.percentile(D[m], 1)) / (np.percentile(D[m], 97) - np.percentile(D[m], 1)))) + fine * (1.1 * np.tanh((md - lo) / 2.4) + .9 * np.tanh((D - md) / .8))
    gy, gx = np.gradient(np.where(m, D, w(D, .6)), 1 / K); jump = smooth((np.hypot(gx, gy) - 5) / 9) * m; near = D > w(D, .5); out -= .9 * G(jump * ~near, .12)
    d = nd.distance_transform_edt(m) / K; return np.where(m, np.maximum(out - np.percentile(out[m], 3), -.3) + step, 0) * np.clip(d / bevel, 0, 1) ** .5


def see(V, F, sc, x0, y0, W, H, on=None):
    """Depth of a mesh seen exactly from the side (X to the right, Z up, Y away), in units; sc units per metre."""
    T = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; T = T if on is None else T[on[T].all(1)]; nx, ny = int(W * K), int(H * K); X = np.stack([(x0 + sc * V[:, 0]) * K, (H - y0 - sc * V[:, 2]) * K], 1); z = np.full((ny, nx), 1e9, np.float32); e = np.linalg.norm(X[T[:, 1]] - X[T[:, 0]], axis=1); n = int(np.clip(np.percentile(e, 99) * 1.6, 4, 24)); q = np.linspace(0, 1, n)
    for a in q:
        for b in q:
            if a + b > 1.001: continue
            w = (1 - a - b, a, b); p = sum(X[T[:, i]] * w[i] for i in range(3)); d = sum(V[T[:, i], 1] * w[i] for i in range(3)); x, y = np.round(p).astype(int).T; ok = (x >= 0) & (x < nx) & (y >= 0) & (y < ny); np.minimum.at(z, (y[ok], x[ok]), d[ok].astype(np.float32))
    m = nd.binary_closing(z < 1e8, iterations=2); z = np.where(z < 1e8, z, nd.minimum_filter(z, 5)); D = np.where(m, -z * sc, 0); D = np.where(m, nd.median_filter(D, 5), 0); return D, m


class Clay:
    """A body built over its bones: every bone a cone of its own thickness, muscles as eggs, melted together; near and far side apart."""
    def __init__(s, x, y, z, cell=.0065): s.ax = [np.arange(a, b, cell, np.float32) for a, b in (x, y, z)]; s.P = np.meshgrid(*s.ax, indexing='ij', sparse=True); s.F = np.full([len(a) for a in s.ax], 9., np.float32); s.c = cell
    @staticmethod
    def melt(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
    def put(s, d, k): s.F = s.melt(s.F, d, k) if k else np.minimum(s.F, d); return s
    def cone(s, a, b, ra, rb, fy=1.):
        X, Y, Z = s.P; a, b = np.array(a, float), np.array(b, float); v = b - a; v2 = v @ v; t = np.clip(((X - a[0]) * v[0] + (Y - a[1]) * v[1] + (Z - a[2]) * v[2]) / v2, 0, 1); return np.sqrt((X - a[0] - t * v[0]) ** 2 + ((Y - a[1] - t * v[1]) / fy) ** 2 + (Z - a[2] - t * v[2]) ** 2) - (ra + (rb - ra) * t)
    def bone(s, pts, k=.03, joint=.025, fy=1., n=4):
        """pts: (x, y, z, r) along a limb, run through smoothly."""
        q = spline(pts, n); d = None
        for a, b in zip(q[:-1], q[1:]): e = s.cone(a[:3], b[:3], a[3], b[3], fy); d = e if d is None else s.melt(d, e, joint)
        return s.put(d, k)
    def egg(s, c, r, k=.05, tilt=0.):
        X, Y, Z = s.P; cc, ss = math.cos(R(tilt)), math.sin(R(tilt)); x, z = X - c[0], Z - c[2]; u, w = x * cc + z * ss, -x * ss + z * cc; q = np.sqrt((u / r[0]) ** 2 + ((Y - c[1]) / r[1]) ** 2 + (w / r[2]) ** 2); return s.put((q - 1) * min(r), k)
    def loft(s, rows, k=.05, pw=2.2):
        """Trunk or head: (x, top, bottom, half width) from back to front."""
        A = np.array(rows, float); X, Y, Z = s.P; t = spline(A, 10); f = lambda i: np.interp(X, t[:, 0], t[:, i]).astype(np.float32); hh, md, hw = (f(1) - f(2)) / 2, (f(1) + f(2)) / 2, f(3); q = (np.abs((Z - md) / hh) ** pw + np.abs(Y / hw) ** pw) ** (1 / pw); d = (q - 1) * np.minimum(hh, hw); e = np.maximum(A[0, 0] - X, X - A[-1, 0]); return s.put(np.maximum(d, e), k)
    def depth(s, sc, x0, y0, W, H):
        """The nearest skin towards us, seen along +Y."""
        inside = s.F < 0; m = inside.any(1); j = np.argmax(inside, 1); i, k = np.indices(j.shape); jj = np.maximum(j, 1); a, b = s.F[i, jj - 1, k], s.F[i, jj, k]; t = np.clip(a / (a - b + 1e-9), 0, 1); y = s.ax[1][0] + (jj - 1 + t) * s.c; low = s.F.min(1)
        nx, ny = int(W * K), int(H * K); py, px = np.mgrid[0:ny, 0:nx]; u = ((px / K - x0) / sc - s.ax[0][0]) / s.c; v = ((H - py / K - y0) / sc - s.ax[2][0]) / s.c; at = lambda A, o: nd.map_coordinates(A, [u, v], order=o, mode='nearest'); mm = at(low, 1) < 0; yy = np.where(m, y, 9.); ny_ = nd.distance_transform_edt(~m, return_indices=True)[1]; yy = yy[tuple(ny_)]; D = -at(yy.astype(np.float32), 1) * sc; return np.where(mm, D, 0), mm


# ------------------------------------------------------------------ bodies
def boar_body(sc, x0, y0, W, H):
    """The Indian wild boar: high shoulders, falling back, deep narrow chest, a long straight wedge of a head, thin quick legs."""
    c = Clay((-.10, 1.92), (-.30, .30), (-.03, 1.20))
    c.loft([(.03, .74, .60, .04), (.08, .81, .52, .12), (.20, .87, .44, .175), (.40, .905, .405, .185), (.62, .93, .375, .195), (.84, .985, .345, .200), (1.00, 1.01, .345, .190), (1.13, .985, .39, .165), (1.24, .93, .45, .14), (1.33, .87, .50, .11)], pw=2.1)
    c.loft([(1.20, .86, .52, .10), (1.30, .865, .475, .125), (1.40, .820, .445, .120), (1.50, .735, .425, .092), (1.60, .645, .410, .066), (1.70, .565, .395, .052), (1.78, .520, .385, .048), (1.815, .505, .392, .047)], k=.05, pw=2.4)
    c.egg((1.40, -.075, .53), (.10, .055, .085), .05); c.egg((1.42, 0, .74), (.10, .095, .06), .05, -35); c.egg((1.02, -.10, .72), (.17, .10, .24), .07, 14); c.egg((.23, -.10, .62), (.19, .10, .20), .07, 20)
    for sd, f, h in ((-1, (0, 0), (0, 0)), (1, (.17, .05), (-.15, .03))):          # near legs stand, far legs step
        y = sd * .115; fx, fz = f; hx, hz = h
        c.bone([(.98, y, .62, .115), (.94 + fx * .5, y, .43, .062), (.955 + fx * .95, y, .27 + fz, .036), (.945 + fx, y, .13 + fz * .6, .025), (.955 + fx * 1.02, y, .068 + fz * .5, .030)], .06); c.bone([(.955 + fx * 1.02, y, .070 + fz * .5, .030), (.99 + fx * 1.04, y, .022 + fz * .4, .031)], .015); c.bone([(.945 + fx, y, .085 + fz * .5, .013), (.915 + fx, y, .058 + fz * .5, .009)], .008)
        c.bone([(.25, y, .60, .135), (.33 + hx * .3, y, .44, .085), (.235 + hx * .75, y, .305 + hz, .041), (.215 + hx * .8, y, .27 + hz, .036), (.255 + hx, y, .125 + hz * .6, .025), (.262 + hx, y, .066 + hz * .5, .030)], .06); c.bone([(.262 + hx, y, .068 + hz * .5, .030), (.298 + hx, y, .022 + hz * .4, .031)], .015); c.bone([(.25 + hx, y, .085 + hz * .5, .013), (.218 + hx, y, .058 + hz * .5, .009)], .008)
    c.bone([(.05, 0, .76, .020), (-.02, -.02, .70, .015), (-.035, -.03, .60, .012), (-.02, -.03, .52, .011)], .02); return c.depth(sc, x0, y0, W, H)


def ground(d, x0, x1, y, z=1.5):
    """The line of earth under an animal, as on the old coins, with a few tufts of grass."""
    xs = np.linspace(x0, x1, 40); up = y + .35 * np.sin(xs * .31) + .25 * np.sin(xs * .83 + 1); w = 1.9 * np.sin(np.pi * np.linspace(0, 1, 40)) ** .45; M = d.poly(np.vstack([np.stack([xs, up], 1), np.stack([xs, up - w - .1], 1)[::-1]]), False) & ~d.m; d.h = np.where(M, z * np.clip(d.dist(M) / .7, 0, 1) ** .5, d.h); d.m |= M
    for i in range(9):
        a = x0 + (x1 - x0) * (.08 + .84 * (i + d.g.uniform(-.3, .3)) / 8); b = float(np.interp(a, xs, up)) - .4
        for c in (-1.3, -.5, .3, 1.2): T = d.stroke([(a, b), (a + c * .5, b + 1.8), (a + c * 1.5, b + 3.2 + d.g.uniform(-.6, .8))], .75, (1, .1), n=6) & ~d.m; d.h = np.where(T, 1.3, d.h); d.m |= T


def boar():
    sc, x0, y0 = 58, 14, 12; d = Die(136, 92); at = lambda x, z: (x0 + sc * x, y0 + sc * z); D, m = boar_body(sc, x0, y0, d.W, d.H); d.h = press(D, m, 2.7, 1.1); d.m = m; body = m.copy(); g = d.g; q = lambda *p: [at(*a) for a in p]
    # the mane: one low ridge from the forehead to the loin, of short hairs that lie back
    top = lambda x: float(np.interp(x, [.30, .40, .62, .84, 1.0, 1.13, 1.24, 1.33, 1.42], [.880, .900, .93, .985, 1.01, .985, .93, .872, .80])); xs = np.linspace(1.41, .42, 22); hi = lambda x: .056 * math.sin(math.pi * min(max((x - .40) / 1.03, 0), 1)) ** .85
    M = d.poly([at(x, top(x) - .035) for x in xs] + [at(x - .02, top(x) + hi(x)) for x in xs[::-1]]); d.lay(M & ~body, 2.2, 1.1, flat=.1); d.lay(M & body, .22, .9, flat=0)
    for x in np.linspace(1.40, .43, 62): j = g.uniform(-.008, .008); d.cut(q((x, top(x) - .030 + j), (x - .022, top(x) + .012), (x - .052, top(x) + hi(x) + .012 + j)), .62, .75, (.5, .2), n=6)
    # ear, eye, brow, mouth, tusks, snout
    E = d.poly(q((1.265, .845), (1.250, .955), (1.285, 1.030), (1.345, .955), (1.365, .870), (1.32, .828))); d.groove(E, .6, .8); d.lay(E, .9, .9); d.cut(q((1.305, .855), (1.300, .925), (1.290, .99)), 1.5, .8, (.6, .1))
    ex, ez = at(1.462, .660); M = d.poly([(ex - 1.5, ez - .1), (ex - .4, ez + 1.0), (ex + 1.4, ez - .3), (ex + .1, ez - .9)]); d.groove(M, .6, .7); d.dome(ex - .1, ez + .05, .85, .6); d.cut(q((1.415, .705), (1.465, .700), (1.515, .650)), .8, .7)
    d.cut(q((1.80, .425), (1.70, .440), (1.60, .452), (1.52, .478), (1.475, .515)), .85, 1.1, (.5, .2)); d.cut(q((1.775, .520), (1.752, .465), (1.765, .395)), .8, .7, (.4, .3)); nx, nz = at(1.797, .470); d.cut([(nx - .5, nz - .8), (nx + .3, nz + .7)], 1.1, .9, (.8, .8))
    for a, w in ((((1.665, .440), (1.715, .500), (1.690, .610)), 2.5), (((1.605, .452), (1.622, .500), (1.612, .545)), 1.5)): T = d.stroke(q(*a), w, (1, .12)); d.groove(T, .5, .8); d.lay(T, 1.3, .7, flat=.1)
    for x in (1.58, 1.63, 1.68): d.cut(q((x, .60 - (x - 1.58) * .75), (x + .022, .565 - (x - 1.58) * .75), (x + .02, .53 - (x - 1.58) * .7)), .5, .4, n=8)
    # shoulder, elbow, flank, thigh; hooves; tail
    for a in (((1.155, .90), (1.19, .74), (1.13, .56), (1.05, .47)), ((.80, .80), (.84, .62), (.90, .48)), ((.40, .74), (.455, .60), (.41, .46)), ((.30, .43), (.345, .455), (.41, .47))): d.cut(q(*a), .9, .55, (.0, .0))
    for x, z in ((.965, .058), (.273, .058), (1.142, .083), (.123, .073)): d.cut(q((x - .035, z), (x + .035, z + .012)), .6, .8, (.6, .6), straight=True); d.cut(q((x + .040, z - .012), (x + .028, z - .050)), .55, .8, (.7, .7), straight=True)
    for i in range(7): d.cut(q((-.03 + i * .004, .54), (-.045 + i * .010, .46 + .01 * (i % 3))), .5, .5, n=4)
    T = d.poly(q((-.045, .555), (-.065, .49), (-.03, .425), (.005, .49), (.0, .555))); d.lay(T, 1.6, .7); [d.cut(q((-.025 + i * .008, .545), (-.03 + i * .012, .44)), .45, .7, n=4) for i in (-2, -1, 0, 1, 2)]
    for i in range(520):          # short hair, always along the body, thick on the back, thin below
        x = g.uniform(.06, 1.25); z = top(x) - .05 - .40 * g.random() ** 1.7; l = g.uniform(.020, .038)
        if z > .46: d.cut(q((x, z), (x - l, z - l * .32)), .34, .26, (.4, 0), n=3, on=body)
    ground(d, 10, 124, y0 - .2); return d


def horse_mesh(cell=.0085):
    import opening_horse as oh; os.makedirs(CACHE, exist_ok=True); return oh, oh.shape(cell, CACHE)


def plait(d, P, w, rise=1.7, step=1.45, tuft=True):
    """A braid of hair along P: lozenges that lie over each other in turn, a tie and a loose end."""
    q = spline(P, 40); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = int(L[-1] / step); B = d.stroke(P, w * .9, (1, .75)); d.groove(B, .7, 1.2); d.lay(B, rise * .5, .5, flat=.3); at = lambda l: np.array([np.interp(l, L, q[:, k]) for k in (0, 1)])
    for i in range(n):
        a = at((i + .5) * step); t = at((i + 1) * step) - at(i * step); t /= np.linalg.norm(t) + 1e-9; u = np.array([-t[1], t[0]]) * (1 if i % 2 else -1); k = w * (1 - .3 * i / n); M = d.poly([a + u * k * .52 - t * step * .75, a + u * k * .50 + t * step * .1, a - u * k * .22 + t * step * .85, a - u * k * .30 - t * step * .05], True, 5); d.groove(M, .32, .8); d.lay(M, rise * .62, .55, flat=.0)
    if tuft:
        a = at(L[-1]); t = a - at(L[-1] - 1); t /= np.linalg.norm(t); u = np.array([-t[1], t[0]]); M = d.poly([a - u * w * .30, a + t * 1.6 - u * w * .55, a + t * 3.6 - u * .1, a + t * 1.6 + u * w * .55, a + u * w * .30]); d.groove(M, .4, .8); d.lay(M, rise * .8, .6); d.strap([a - u * w * .4, a + u * w * .4], .7, .8, straight=True); [d.cut([a + t * .6 + u * w * c * .4, a + t * 3.0 + u * w * c * .3], .3, .5, n=3) for c in (-.6, 0, .6)]


def horse_neck():
    """The head and neck of a Marwari war horse: long and narrow, ears that turn to each other, mane in plaits, a plain bridle."""
    oh, S = horse_mesh(); I = np.eye(4); B = {j: I.copy() for j in oh.J}; B['neck1'] = oh.about(oh.N1, oh.rot('y', -24)); B['neck2'] = B['neck1'] @ oh.about(oh.N2, oh.rot('y', 13)); B['head'] = B['neck2'] @ oh.about(oh.PO, oh.rot('y', 27)); W = S['W']; W = W if W.shape[0] == len(S['V']) else W.T
    V = np.zeros_like(S['V'], float); P = np.c_[S['V'], np.ones(len(V))]
    for i, j in enumerate(oh.J): V += W[:, i, None] * (P @ B[j].T)[:, :3]
    sc = 88; x0, y0 = 10, -112; d = Die(128, 100); return (d,) + see(V, S['faces'], sc, x0, y0, d.W, d.H)


def pratap():
    d, D, m = horse_neck(); x, y = d.x, d.y; crest = [(41, 8), (42.5, 22), (47.5, 37.5), (56, 52), (66, 63.5), (76.5, 70.4)]
    m &= ~d.poly([(79, 68.8), (86, 68.2), (92, 72), (92, 84), (78, 84)], False); m &= ~d.poly(np.vstack([spline(crest, 16), [(60, 90), (-5, 90), (-5, 0), (41, 0)]]), False); m &= ~d.poly([(-5, 13), (41, 12.5), (50, 7.5), (60, 4.6), (70, 4.2), (77, 6.2), (90, 11), (90, -5), (-5, -5)], False)
    d.h = press(D, m, 3.1, 1.35); d.m = m; body = m.copy()
    # muscles and veins the burin draws after: cheek bone, line of the jaw, windpipe, face
    for P, w, k in (([(80.2, 40.5), (84, 39.6), (88, 42.4), (89.8, 47.5)], .9, .8), ([(93.2, 51), (95.2, 42), (97.6, 33.5)], .9, .6), ([(91, 50.5), (92.2, 42), (92.6, 36)], .7, .5), ([(76.2, 47), (73.5, 36), (73, 24), (74.6, 12)], 2.6, .55), ([(66, 42), (62.5, 30), (63, 17)], 3.0, .4)): d.cut(P, w, k, (0, 0))
    # eye with lid and brow; nostril; lips
    M = d.poly([(86.9, 56.6), (88.6, 58.9), (91.2, 59.4), (93.4, 57.4), (91.6, 55.7), (89.0, 55.4)]); d.groove(M, .9, .9); g = G(d.h, 1.); d.h = np.where(M, g - .3, d.h); d.dome(90.3, 57.3, 2.5, 1.0, 1.65); d.cut([(86.2, 56.2), (88.4, 59.6), (91.4, 60.2), (94.2, 57.6)], .8, .9, (.2, .2)); d.cut([(86.6, 59.4), (89.6, 62.), (93, 61.4)], .7, .6, (0, 0)); d.cut([(87.6, 54.6), (90, 53.7), (92.6, 54.6)], .6, .5, (0, 0))
    d.cut([(101.4, 19.4), (99.6, 19.0), (99.3, 16.9), (100.9, 15.6)], 1.5, 1.5, (.7, .2)); d.cut([(102.8, 20.4), (100.2, 21.2), (97.9, 19.2), (98.1, 16.2)], .6, .55, (0, 0)); d.cut([(103.3, 12.2), (100, 12.9), (96.6, 15.2), (94.6, 18)], .9, 1.2, (.6, .1)); d.cut([(94, 14.6), (95.4, 13.2), (97.4, 12.2)], .6, .5, (0, 0))
    # ears of a Marwari: two sickles whose points meet
    far = d.poly([(86.6, 67.5), (88.6, 73), (89.9, 77.4), (89.3, 81.4), (87.0, 85), (91.4, 83.2), (94.4, 78), (93.8, 72.4), (91.4, 65.8)]); d.lay(far & ~d.m, 2.4, 1.); d.lay(far & d.m, 1.3, 1.); d.cut([(90.8, 68), (92.0, 73.6), (91.9, 78.4), (89.8, 82.2)], 1.1, .8, (.2, 0))
    ear = d.poly([(79.6, 66), (78.0, 72), (78.2, 78), (81.2, 83.2), (86.5, 85.5), (84.6, 81.4), (84.4, 77), (86.0, 72), (85.8, 67.4)]); d.groove(ear, .7, 1.); d.lay(ear, 2.6, 1.2, flat=.4); d.cut([(82.6, 69), (81.2, 74.2), (81.6, 78.8), (84.2, 82.8)], 2.1, 1.7, (.5, 0)); d.cut([(80.6, 68.6), (79.6, 73.6), (79.9, 77.6)], .5, .4, (0, 0))
    # mane: plaits along the crest, the last ones first; forelock
    c = spline(crest, 30); L = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; roll = d.stroke([tuple(p) for p in c[::6]], 4.2, (.6, .8)); d.groove(roll & body, .7, .9); d.lay(roll, 2.4, 1.6, flat=.1)
    for i in range(30): a = np.array([np.interp((i + .5) / 30 * L[-1], L, c[:, k]) for k in (0, 1)]); d.cut([a + (-1.6, -.4), a + (.2, .4), a + (1.7, -.5)], .5, .6, (.6, .6), n=6)
    for i in range(10): a = np.array([np.interp(L[-1] * (.25 + .715 * i / 9), L, c[:, k]) for k in (0, 1)]); l = 13.5 - .25 * (i - 5) ** 2 * .3; plait(d, [a + (.6, .4), a + (2.8, -l * .42), a + (2.4, -l)], 3.0)
    plait(d, [(86.6, 68.8), (91.0, 66.6), (94.6, 60.5)], 2.0, 1.2, 1.2)
    # bridle: straps with a stitched edge, rosettes, ring of the bit, rein; collar of beads along the cut
    S = lambda P, w=1.5: (d.groove(d.stroke(P, w, (1, 1)), .45, .7), d.strap(P, w, .75), [d.cut(np.array(spline(P, 16)) + o, .22, .28, (1, 1), straight=True) for o in ((-w * .2, 0), (w * .2, 0))])
    S([(83.4, 65.6), (80.4, 54), (80.2, 45), (83.6, 39.4)]); S([(83.6, 65.4), (87.4, 50), (91.2, 34), (95.6, 18.6)]); S([(83.8, 65), (89, 64.4), (94.2, 62)], 1.5); S([(86.4, 33.2), (91.5, 31.6), (96.6, 30), (100.8, 29.4)], 1.7); S([(95.4, 17.4), (89, 20.5), (80, 25.5), (68, 27), (57, 23.5), (50, 18)], 1.35)
    for a, b, q in ((83.8, 65, 1.9), (91.7, 31.6, 1.6)): M = d.stroke([(a, b), (a + .01, b)], q * 2, (1, 1)); d.groove(M, .5, .9); d.lay(M, 1.5, .7); [d.dome(a + q * .55 * math.cos(R(t)), b + q * .55 * math.sin(R(t)), q * .30, .5) for t in range(0, 360, 60)]; d.dome(a, b, q * .32, .7)
    M = d.stroke([(95.4 + 1.7 * math.cos(R(t)), 17.4 + 1.7 * math.sin(R(t))) for t in range(0, 361, 20)], .8, (1, 1), n=4); d.groove(M, .4, .8); d.lay(M, 1.4, .35)
    band = [(41.6, 15.6), (50, 10.8), (60, 7.9), (70, 7.5), (78.4, 9.9)]; S(band, 2.2); q = spline(band, 30); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    for i in range(1, 17): a = [np.interp((i + .5) / 17 * L[-1], L, q[:, k]) for k in (0, 1)]; d.dome(a[0], a[1], .85, .8); d.dome(a[0] + .1, a[1] - 2.2, .75, 1.3, 1.15)
    return d


# ------------------------------------------------------------------ land and walls
def merlons(d, line, w, h, rise=.9, gap=.22, base=None):
    """Round-topped merlons (kangura) along a line of points, each with a loophole."""
    q = np.asarray(line, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(int(round(L[-1] / w)), 1)
    for i in range(n):
        x, y = (np.interp((i + .5) / n * L[-1], L, q[:, k]) for k in (0, 1)); a = L[-1] / n * (1 - gap) / 2; P = [(x - a, y - .4)] + [(x - a * math.cos(R(t)), y + h * .55 + h * .45 * math.sin(R(t)) ** .8) for t in range(0, 181, 20)] + [(x + a, y - .4)]; M = d.poly(P, False); d.lay(M, rise if base is None else base, .3, flat=.2)
        if h > 3: d.cut([(x, y + h * .22), (x, y + h * .58)], .55, .7, (1, 1), straight=True)


def bastion(d, a, b, r, h, z, crown=3, mw=1.3):
    """A round bastion of dressed stone seen from the side, foot at b, with its crown of merlons."""
    M = d.poly([(a - r * 1.14, b), (a + r * 1.14, b), (a + r, b + h), (a - r, b + h)], False); d.groove(M, .6, 1.2); t = np.clip(1 - ((d.x - a) / (r * 1.16)) ** 2, 0, 1); d.h = np.where(M, z + r * .62 * np.sqrt(t), d.h); d.m |= M
    for c in (.36, .70): d.cut([(a - r * 1.1, b + h * c), (a, b + h * c - .4), (a + r * 1.1, b + h * c)], .4, .5, (1, 1), n=8)
    merlons(d, [(a - r * 1.05, b + h), (a + r * 1.05, b + h)], 2 * r / crown, mw, z + r * .55)


def shivaji():
    """A fort of the Sahyadri: a wide flat top, sheer black scarps of trap rock, gullied slopes; a low wall winds along the edge from bastion to bastion, a path climbs to the gate."""
    d = Die(128, 100); x, y = d.x, d.y; n1 = lambda f, sd, fy=None: noise(x.shape, f, sd, fy); xs = np.linspace(0, 128, 1025); w1 = lambda f, sd: (lambda a: a / a.std())(nd.gaussian_filter1d(np.random.default_rng(sd).standard_normal(1025), f * 8)); I = lambda a: np.interp(x, xs, a)
    top = np.interp(xs, [0, 24, 50, 74, 92, 128], [66, 66, 69, 68, 64, 63]) + .35 * w1(4, 9); foot = np.interp(xs, [0, 30, 48, 64, 82, 104, 128], [41, 43, 38, 44, 37, 41, 40]) + .7 * w1(2.2, 5); bench = foot - np.interp(xs, [0, 40, 70, 100, 128], [10, 13, 11, 14, 10]) + .6 * w1(3, 6)
    el = np.interp(y, [0, 9, 20, 30, 40, 43, 54, 57, 66, 100], [-2, 2, 11, 16, 19.5, 21, 22, 23.5, 24, 24]) + .55 * n1(3, 21, 2.5); er = np.interp(y, [0, 9, 20, 30, 40, 43, 54, 57, 66, 100], [130, 126, 117, 112, 108, 106.5, 105.5, 104, 103.5, 103]) + .55 * n1(3, 31, 2.5); body = (x > el) & (x < er) & (y < I(top)) & (y > -2)
    f, b, t = I(foot), I(bench), I(top)
    # slopes: broad spurs with a sharp crest and a gully between, running down and outward from the rock
    u = 64 + (x - 64) / (1 + .0105 * np.maximum(f - y, 0)); u = u + 2.2 * n1(13, 11, 22); tri = lambda a, w, q=0.: np.abs((a / w + q) % 1 * 2 - 1); low = np.clip((f - y) / 24, 0, 1); spur = 1 - tri(u, 9.6) ** 1.15; rill = 1 - tri(u + .4 * n1(6, 13, 16), 3.2, .4)
    slope = 2.2 + 2.6 * low + 3.0 * spur * smooth(low * 3.2) * (.55 + .45 * low) + .40 * rill * smooth(low * 2) ; step = np.clip((y - b) / 1.8, 0, 1); slope += -1.1 * smooth(step) * (y < f) + 1.1 * 0
    # scarp: tall columns with clefts between, one ledge half way
    cx = x + .5 * n1(2.5, 17, 20) + 1.2 * np.sin(x * .23); col = tri(cx, 4.7) ; fine = tri(cx, 1.55, .3); cliff = 4.0 + 1.5 * (1 - col ** 2.4) + .45 * (1 - fine ** 2) + .55 * smooth((y - t + 2.2) / 1.2); led = f + (t - f) * (.50 + .05 * np.sin(x * .19 + 1)); cliff += .9 * smooth((led - y) / .5) - .35 * smooth((y - led) / 5) - 1.1 * np.exp(-((y - led - .3) / .45) ** 2)
    H = np.where(y < f, slope, cliff) + .03 * n1(.9, 27); d.h = np.where(body, H * np.clip(nd.distance_transform_edt(body) / K / .6, .2, 1), 0); d.m = body.copy(); d.h -= 1.7 * np.exp(-((y - f - .2) / .55) ** 2) * body
    for i in range(46):          # scrub in the gullies
        a, c = d.g.uniform(10, 118), d.g.uniform(2, 36); j, k = int((100 - c) * K), int(a * K)
        if body[j, k] and c < np.interp(a, xs, foot) - 2 and spur[j, k] < .45: d.dome(a, c, d.g.uniform(.7, 1.2), .8, d.g.uniform(.6, .9))
    rock = body & (y >= f - .3); before = d.h.copy()
    path = [(38, -1), (41, 5), (52, 11.5), (70, 16.5), (76, 19.5), (64, 23.5), (53, 26.5), (55, 30), (66, 33.5), (70, 37.5), (66.5, 42.5), (68.5, 47), (65.5, 52), (66.2, 57)]; M = d.stroke(path, 1.75, (1.3, .62)); d.groove(M, .6, 1.); g = G(d.h, 1.3); d.h = np.where(M, g + .45, d.h)
    # the wall: along the edge, dipping down the rock to the gate and up again
    tp = lambda a: float(np.interp(a, xs, top)); L1 = [(24.5, 64.8), (31, 63.6), (39, 65.6), (47, 67.4), (53, 65.5), (58, 60), (62.5, 57)]; L2 = [(69.5, 57), (73.5, 60.5), (78, 65.2), (85, 64.4), (93, 61.4), (102.5, 61.8)]
    for L in (L1, L2):
        q = spline(L, 14); M = d.poly(np.vstack([q + (0, 3.7), (q - (0, 1.3))[::-1]]), False); d.groove(M, .6, 1.2); d.lay(M, 4.7, .3, flat=.75); d.cut(q + (0, 1.3), .4, .45, (1, 1), straight=True); merlons(d, q + (0, 3.6), 1.55, 1.7, 4.4, .16)
    for a, c, r, h in ((24.6, 62.2, 2.7, 7), (38.5, 63, 2.3, 6.6), (52.6, 62.4, 2.3, 6.8), (78.6, 62, 2.3, 6.8), (91, 59.6, 2.3, 6.6), (102.8, 59, 2.7, 7), (62.0, 53.4, 2.5, 8), (70.2, 53.4, 2.5, 8)): bastion(d, a, c, r, h, 5.2, 3, 1.8)
    M = d.poly([(64.2, 54), (68, 54), (68, 60.4), (64.2, 60.4)], False); d.lay(M, 5., .3, flat=.8); A = d.poly([(65, 54), (67.2, 54), (67.2, 56.8), (66.1, 58.6), (65, 56.8)], False); d.h = np.where(A, 1.4, d.h)
    # on the flat top only a tank wall, a low roof and trees, small and far
    for a, r in ((43, 1.3), (45.4, 1.6), (84, 1.5), (86.6, 1.2)): d.dome(a, tp(a) + 3.4 + r * .4, r, 1.6, r)
    M = d.poly([(66.8, tp(68) - .5), (74.6, tp(68) - .5), (74.6, tp(68) + 2.), (76, tp(68) + 2.), (72.8, tp(68) + 4.6), (68.6, tp(68) + 4.6), (65.4, tp(68) + 2.), (66.8, tp(68) + 2.)], False) & ~d.m; d.h = np.where(M, 1.6, d.h); d.m |= M; d.cut([(65.6, tp(68) + 2.), (75.8, tp(68) + 2.)], .45, .6, (1, 1), straight=True); d.round = (64, 47.8, 47.7); d.dark = (rock & (d.h <= before + .4)).astype(np.float32)          # the slopes run out under the rim
    return d


FORMS = {f.__name__: f for f in (boar, shivaji, pratap)}


def show(d, col=(.62, .52, .36), path=None):
    h = np.where(d.m, d.h + .3, 0); gy, gx = np.gradient(nd.gaussian_filter(h, .8), 1 / K); nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); L = np.array((-.55, -.58, .60)); a = np.clip((-gx * L[0] - gy * L[1] + L[2]) * nz, 0, 1); rel = h - nd.gaussian_filter(h, 2.2 * K); a = (.18 + 1.0 * a) * (1 + np.clip(rel, -2.2, 1.2) * .26); a = np.where(d.m, a, a * .62); im = Image.fromarray((np.clip(a[..., None] * np.array(col) * 1.5, 0, 1) ** (1 / 1.8) * 255).astype('uint8')); im = im.resize((im.width * 6 // K, im.height * 6 // K), Image.LANCZOS)
    if path: im.save(path)
    return im


if __name__ == '__main__':
    for n in sys.argv[2:]: show(FORMS[n](), path=os.path.join(sys.argv[1], 'form_%s.png' % n)); print('form', n, flush=True)
