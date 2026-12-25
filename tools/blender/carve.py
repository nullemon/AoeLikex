"""The mason's bench for the carvings of the interface: clear outlines, engraved lines of even width, real depth, real light.

A figure is drawn part by part from the back to the front, like cut-out layers of stone. Every part is an exact outline (splines), gets a rounded
face, and a dark groove of even width all round it, so nothing melts into its neighbour. Colours are kept as numbers of a small palette (INK, GROUND_,
PALE, COL, BODY, SEC), so the same carving is dressed in the stone of every age. render() makes a mesh of the heights and lights it in Blender.

All lengths called px are screen pixels at 1x. K samples per px (8 = four times the finest picture that is shown).
"""
import os, sys, math, random
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFilter

K = int(os.environ.get('K', 8))
GROUND_, INK, PALE, COL, BODY, SEC, SHADE, ROCK, WORD, FAR = range(10)      # SHADE: a softer groove; ROCK: the plain stone of beams and frames; WORD: smooth and dark, for letters


def spline(P, sub=8, closed=False):
    """Smooth curve through points. A point with a third value that is true is a sharp corner."""
    P = [tuple(p) for p in P]; n = len(P); xy = [np.array(p[:2], float) for p in P]; cr = [len(p) > 2 and bool(p[2]) for p in P]
    out = []; m = n if closed else n - 1
    for i in range(m):
        a, b = i, (i + 1) % n; p1, p2 = xy[a], xy[b]
        p0 = xy[a - 1] if (closed or a > 0) and not cr[a] else 2 * p1 - p2 if cr[a] else p1
        p3 = xy[(b + 1) % n] if (closed or b < n - 1) and not cr[b] else 2 * p2 - p1 if cr[b] else p2
        # centripetal: never loops, whatever the spacing
        d1, d2, d3 = (max(1e-4, math.hypot(*(v - u))) ** .5 for u, v in ((p0, p1), (p1, p2), (p2, p3)))
        t1 = ((p1 - p0) / d1 - (p2 - p0) / (d1 + d2) + (p2 - p1) / d2) * d2; t2 = ((p2 - p1) / d2 - (p3 - p1) / (d2 + d3) + (p3 - p2) / d3) * d2
        for k in range(sub):
            t = k / sub; out.append(p1 * (2 * t ** 3 - 3 * t * t + 1) + t1 * (t ** 3 - 2 * t * t + t) + p2 * (3 * t * t - 2 * t ** 3) + t2 * (t ** 3 - t * t))
    if not closed: out.append(xy[-1])
    return np.array(out)


def along(P, gap=None, n=None, closed=False, sub=10):
    """Points at even distances along a smooth curve, with the direction there."""
    q = spline(P, sub, closed); q = np.vstack([q, q[:1]]) if closed else q; L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = n or max(2, int(round(L[-1] / gap)) + (0 if closed else 1)); t = np.linspace(0, L[-1], n, endpoint=not closed)
    x, y = np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1]); e = L[-1] / 200
    dx, dy = np.interp(t + e, L, q[:, 0]) - np.interp(t - e, L, q[:, 0]), np.interp(t + e, L, q[:, 1]) - np.interp(t - e, L, q[:, 1])
    return list(zip(x, y, np.arctan2(dy, dx)))


def ring(m, w, lit=.36, dark=1.15):
    """The groove round a part: narrow on the side of the light (above, left), broad where the shadow falls. Distance, and which samples belong to it."""
    e, (j, i) = nd.distance_transform_edt(~m, return_indices=True); y, x = np.ogrid[:m.shape[0], :m.shape[1]]; c = ((x - i) * .6 + (y - j) * .8) / np.maximum(e, 1e-3); e = (e / K).astype(np.float32)
    return e, (e <= w * np.clip((lit + dark) / 2 + (dark - lit) / 2 * 1.25 * c, lit, dark)) & ~m


class Shape:
    """A window of the block and what is cut there."""
    __slots__ = ('s', 'm')
    def __init__(o, s, m): o.s, o.m = s, m


class Cut:
    """A block of stone. Units: x right, y up, k px each, origin on the ground at (ox, oy) px from the upper left corner."""
    def __init__(s, w, h, ox=0., oy=None, k=1., flip=False):
        s.w, s.h, s.nx, s.ny = w, h, int(w * K), int(h * K); s.H = np.full((s.ny, s.nx), -99., np.float32); s.P = np.zeros((s.ny, s.nx), np.uint8); s.M = np.zeros((s.ny, s.nx), bool)
        s.A = np.array([[-k if flip else k, 0, ox], [0, -k, h if oy is None else oy]], float); s.stack = []; s.z = 0.; s.line = 1.; s.fine = True
    # ---- where the chisel stands
    def at(s, x=0., y=0., rot=0., k=1., flip=False):
        s.stack.append(s.A); a = math.radians(rot); c, d = math.cos(a) * k, math.sin(a) * k; f = -1 if flip else 1
        s.A = s.A @ np.array([[c * f, -d, x], [d * f, c, y], [0, 0, 1.]]); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.A = s.stack.pop()
    @property
    def u(s): return math.hypot(s.A[0, 0], s.A[1, 0])      # px per unit
    def T(s, P): P = np.asarray(P, float); return P @ s.A[:, :2].T + s.A[:, 2]
    # ---- outlines
    def shape(s, *items, pad=6):
        """Union of outlines: ('poly', points), ('line', points, widths), ('disc', x, y, rx, ry, rot), ('raw', points). Widths in units."""
        todo = []; lo, hi = np.array([1e9, 1e9]), -np.array([1e9, 1e9])
        for it in items:
            if it[0] in ('poly', 'raw'): q = s.T(spline(it[1], 8, True) if it[0] == 'poly' else [p[:2] for p in it[1]]); todo.append((q, None)); r = 0
            elif it[0] == 'line':
                q = spline(it[1], 10); w = np.atleast_1d(np.array(it[2], float)); t = np.linspace(0, len(it[1]) - 1, len(q)); r = np.interp(t, np.linspace(0, len(it[1]) - 1, len(w)), w) * s.u / 2; q = s.T(q); todo.append((q, r)); r = r.max()
            else:
                _, x, y, rx = it[:4]; ry = it[4] if len(it) > 4 else rx; a = math.radians(it[5]) if len(it) > 5 else 0; t = np.linspace(0, 2 * math.pi, 40, endpoint=False)
                q = s.T(np.stack([x + rx * np.cos(t) * math.cos(a) - ry * np.sin(t) * math.sin(a), y + rx * np.cos(t) * math.sin(a) + ry * np.sin(t) * math.cos(a)], 1)); todo.append((q, None)); r = 0
            lo = np.minimum(lo, q.min(0) - r); hi = np.maximum(hi, q.max(0) + r)
        x0, y0 = np.maximum(0, np.floor((lo - pad) * K)).astype(int); x1, y1 = np.minimum((s.nx, s.ny), np.ceil((hi + pad) * K)).astype(int)
        if x1 <= x0 or y1 <= y0: return Shape((slice(0, 1), slice(0, 1)), np.zeros((1, 1), bool))
        im = Image.new('L', (int(x1 - x0), int(y1 - y0))); d = ImageDraw.Draw(im); f = lambda q: [(float(a) * K - x0, float(b) * K - y0) for a, b in q]
        for q, r in todo:
            if r is None: d.polygon(f(q), fill=255); continue
            g = f(q)
            for i, (a, b) in enumerate(g):
                R_ = r[i] * K; d.ellipse((a - R_, b - R_, a + R_, b + R_), fill=255)
                if i:
                    a0, b0 = g[i - 1]; L = math.hypot(a - a0, b - b0)
                    if L > 1e-6: n = (-(b - b0) / L, (a - a0) / L); r0 = r[i - 1] * K; d.polygon([(a0 + n[0] * r0, b0 + n[1] * r0), (a + n[0] * R_, b + n[1] * R_), (a - n[0] * R_, b - n[1] * R_), (a0 - n[0] * r0, b0 - n[1] * r0)], fill=255)
        return Shape((slice(int(y0), int(y1)), slice(int(x0), int(x1))), np.array(im) > 127)
    def within(s, sh, clip):
        if clip is None: return sh.m
        o = np.zeros(sh.m.shape, bool); (ay, ax), (by, bx) = sh.s, clip.s; y0, y1, x0, x1 = max(ay.start, by.start), min(ay.stop, by.stop), max(ax.start, bx.start), min(ax.stop, bx.stop)
        if y1 > y0 and x1 > x0: o[y0 - ay.start:y1 - ay.start, x0 - ax.start:x1 - ax.start] = clip.m[y0 - by.start:y1 - by.start, x0 - bx.start:x1 - bx.start]
        return sh.m & o
    # ---- cutting
    def lay(s, sh, col=PALE, h=3., r=3., ink=None, z=None, clip=None, dome=.5, soft=None):
        """A part in front of what is there: rounded face h px high, rising over r px from its edge, and a dark groove ink px wide outside it.
        soft=(x, y, r): within r of that point the part grows out of the one below without a groove, as an arm out of a shoulder."""
        m = s.within(sh, clip); h = h * 1.3 if h > 2.5 else h; ink = s.line if ink is None else ink; z = s.z if z is None else z; w = sh.s
        if not m.any(): return sh
        d = nd.distance_transform_edt(m).astype(np.float32) / K; t = np.clip(d / r, 0, 1); f = z + h * np.sqrt(1 - (1 - t) ** 2) ** (2 * dome)
        if soft:
            q = s.T([soft[:2]])[0]; yy, xx = np.ogrid[w[0].start:w[0].stop, w[1].start:w[1].stop]; far = np.hypot(xx / K - q[0], yy / K - q[1]) / (soft[2] * s.u); near = far < 1; t = np.clip(far * 1.6 - .6, 0, 1); old = nd.gaussian_filter(np.where(s.M[w], s.H[w], f), 1.1 * K)
            f = np.where(near & m & s.M[w], old * (1 - t) + np.maximum(f, old) * t, f)
        if ink:
            e, g = ring(m, ink * 1.1); g &= s.M[w]
            if clip is not None: g &= s.within(Shape(w, np.ones(m.shape, bool)), clip)
            if soft: g &= ~near
            s.P[w][g] = INK; s.H[w][g] = np.minimum(s.H[w][g], z) - 2.4 * np.sqrt(np.clip(1 - e[g] / ink / 1.3, 0, 1)) - .6
        s.H[w][m] = f[m]; s.P[w][m] = col; s.M[w] |= m; return Shape(w, m)
    def poly(s, pts, col=PALE, h=3., r=3., **kw): return s.lay(s.shape(('poly', pts)), col, h, r, **kw)
    def limb(s, pts, w, col=PALE, h=3., r=None, **kw): w = np.atleast_1d(w); return s.lay(s.shape(('line', pts, w)), col, h, r or max(.6, float(np.max(w)) * s.u * .5), **kw)
    def disc(s, x, y, rx, ry=None, col=PALE, h=2., r=None, rot=0, **kw): return s.lay(s.shape(('disc', x, y, rx, ry or rx, rot)), col, h, r or min(rx, ry or rx) * s.u, **kw)
    def cut(s, pts, w=1., clip=None, col=INK, d=1.5, taper=True, sub=True):
        """An engraved line w px wide (px, not units, so that all lines are of one hand); it runs out thin at both ends."""
        w = w / s.u; W = [w * .45, w, w, w, w * .45] if taper else [w]; pts = spline(pts, 8) if sub and len(pts) > 2 else pts
        sh = s.shape(('line', pts, W)); m = s.within(sh, clip) & s.M[sh.s]
        if m.any(): q = nd.distance_transform_edt(m) / K; s.H[sh.s][m] -= (d * np.clip(q / (w * s.u * .5), 0, 1))[m]; s.P[sh.s][m] = col
    def pit(s, x, y, r, clip=None, col=INK, d=1.2, ry=None, rot=0):
        sh = s.shape(('disc', x, y, r / s.u, (ry or r) / s.u, rot)); m = s.within(sh, clip) & s.M[sh.s]; s.H[sh.s][m] -= d; s.P[sh.s][m] = col
    def rib(s, pts, w, col=PALE, clip=None, h=1.2, ink=0, lift=.4):
        """A fine raised line lying on what is there (border, thread, painted stroke); w in px."""
        return s.on(s.shape(('line', pts, [w / s.u])), col, clip, h, w * .5, ink, lift)
    def on(s, sh, col, clip=None, h=1.2, r=1., ink=0, lift=.4):
        """Something laid on a surface and following it."""
        m = s.within(sh, clip) & s.M[sh.s]; w = sh.s
        if not m.any(): return sh
        if ink: e, g = ring(m, ink * 1.1); g &= s.M[w] & (True if clip is None else s.within(Shape(w, np.ones(m.shape, bool)), clip)); s.P[w][g] = INK; s.H[w][g] -= 1.
        d = np.clip(nd.distance_transform_edt(m) / K / r, 0, 1); s.H[w][m] += (lift + h * np.sqrt(1 - (1 - d) ** 2))[m]; s.P[w][m] = col; return Shape(w, m)
    def dots(s, pts, r, gap, col=PALE, clip=None, ink=0, h=1.4, closed=False, n=None):
        """Row of beads along a curve; r and gap in px."""
        for x, y, a in along(pts, gap / s.u, n, closed): s.on(s.shape(('disc', x, y, r / s.u)), col, clip, h, r, ink)
    def flower(s, x, y, r, n=8, col=PALE, heart=COL, clip=None, ink=.6, fat=.9, rot=0., inner=.3, h=1.4):
        """Open flower or lotus, r units: n pointed petals round a heart, every petal by itself."""
        for i in range(n):
            a = math.radians(rot) + i * 2 * math.pi / n; w = r * math.sin(math.pi / n) * fat; q = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
            s.on(s.shape(('poly', [q(r * inner * .7, 0), q(r * .62, w), q(r, 0) + (1,), q(r * .62, -w)])), col, clip, h, max(.5, w * s.u * .8), ink)
        if heart is not None: s.on(s.shape(('disc', x, y, r * inner)), heart, clip, h, max(.4, r * inner * s.u), ink)
    def leaf(s, x, y, ang, L, w, col=COL, vein=None, h=2., ink=None, curl=0., z=None):
        """A pointed leaf, foot at x, y; ang in degrees, 0 right, 90 up."""
        a = math.radians(ang); q = lambda t, v: (x + t * L * math.cos(a) - (v + curl * t * t) * math.sin(a), y + t * L * math.sin(a) + (v + curl * t * t) * math.cos(a))
        o = s.poly([q(0, 0) + (1,), q(.3, w * .42), q(.6, w * .45), q(1, 0) + (1,), q(.6, -w * .45), q(.3, -w * .42)], col, h, max(.6, w * s.u * .45), ink=ink, z=z)
        if vein is not None: s.cut([q(.05, 0), q(.45, 0), q(.85, 0)], .7, o, vein, .8)
        return o


def put(wall, f, x, y, z=0., gap=2.4, dig=3.):
    """Set a finished figure into the wall, its origin at x, y px; round it a dark undercut gap px wide."""
    X, Y = int(round((x - f.A[0, 2]) * K)), int(round((y - f.A[1, 2]) * K)); a0, b0, a1, b1 = max(0, -X), max(0, -Y), min(f.nx, wall.nx - X), min(f.ny, wall.ny - Y)
    if a1 <= a0 or b1 <= b0: return
    S = (slice(Y + b0, Y + b1), slice(X + a0, X + a1)); m = f.M[b0:b1, a0:a1]; e, g = ring(m, gap, .3, 1.35)
    wall.P[S][g] = INK; H = wall.H[S]; H[g] = np.minimum(H[g], z - dig) - dig * np.clip(1 - e[g] / gap, 0, 1); H[m] = f.H[b0:b1, a0:a1][m] + z; wall.P[S][m] = f.P[b0:b1, a0:a1][m]; wall.M[S] |= m


# ------------------------------------------------------------------ dressing and light
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


# the stone of each age: ground, groove, raised stone, colour, the bodies of beasts, second colour, soft groove
STONE = {
    1: ('#36260f', '#21150a', '#e2bf78', '#94501c', '#b1843c', '#66642c', '#6a4820', '#8c692c', '#2a2212', '#6b4e22'),       # Gram: dark bronze and ochre
    2: ('#472d16', '#29170b', '#f3d9a8', '#ae4a22', '#d3a55f', '#35607c', '#86582e', '#bd9150', '#2e1a12', '#8a6434'),       # Nagar: golden sandstone, madder
    3: ('#2b3037', '#131519', '#cfcdc0', '#7c3a38', '#878f95', '#2f6d6c', '#4b545e', '#5a646d', '#141a20', '#525b64'),       # Kila: grey granite, lac
    4: ('#521c12', '#2a0f0a', '#f6dfc0', '#b5452b', '#cf8560', '#2e6474', '#83402a', '#a2442f', '#260d09', '#8a3c28')}       # Shahi: red sandstone, cream
STONE[5] = ('#3a1c0e', '#2a1007', '#c47f4a', '#c42a18', '#f3e4bd', '#efb43a', '#7a3f1e', '#a87038', '#2a120a', '#8a5a30')      # not stone but life, for the small pictures: skin, red cotton, white cotton, gold


def noise(shape, f, seed):
    """Soft unevenness, features about f px; it closes on itself both ways, so that repeating pieces have no seam. pad: see TILE."""
    ny, nx = shape; px, py = TILE; core = (ny - 2 * py * K, nx - 2 * px * K); g = np.random.default_rng(seed); n = [max(12, int(round(q / (f * K / 4)))) for q in core]
    a = nd.gaussian_filter(g.standard_normal(n), 2, mode='wrap'); a = (a - a.mean()) / a.std(); y, x = [((np.arange(-p * K, q + p * K) + .5) / q * m - .5) for q, m, p in zip(core, n, (py, px))]
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int); v, u = (y - y0)[:, None].astype(np.float32), (x - x0)[None].astype(np.float32); A = a.astype(np.float32); r = lambda j, i: A[np.ix_((y0 + j) % n[0], (x0 + i) % n[1])]
    return (r(0, 0) * (1 - u) + r(0, 1) * u) * (1 - v) + (r(1, 0) * (1 - u) + r(1, 1) * u) * v


TILE = (0, 0)       # px added at the sides and above and below of a piece that repeats, cut away after the render


def weather(H, wear=1.):
    """What years do to a carving: soft edges, the grain of the stone, here and there a chip."""
    H = nd.gaussian_filter(np.clip(H, -22, 60), .2 * K); rel = H - nd.gaussian_filter(H, 1.2 * K); edge = np.clip((rel - .25) / 1.2, 0, 1)
    chip = np.clip(noise(H.shape, 3.2, 11) - 1.5, 0, 1) * edge * 2.2; pit = np.clip(noise(H.shape, 1.2, 12) - 2.2, 0, 1)
    return H + wear * (.13 * noise(H.shape, .9, 5) + .15 * noise(H.shape, 3.4, 6) + .35 * noise(H.shape, 12, 7) - chip - .7 * pit)


def colours(H, P, age, wear=None):
    """Stone and what is left of its paint: worn from the high places, kept in the folds; dust in the hollows, blotches in the stone itself."""
    wear = (.25 if age == 5 else 1.) if wear is None else wear; pal = np.array([lin(c) for c in STONE[age]], np.float32); C = pal[P]; rel = H - nd.gaussian_filter(H, 2.2 * K); hi = np.clip((rel - .4) / 2.6, 0, 1); lo = np.clip(-rel / 3.5, 0, 1); word = P == WORD
    n1, n2, n3 = noise(H.shape, 9, 21), noise(H.shape, 2.4, 22), noise(H.shape, 1., 23); mix = lambda C, w, to: C * (1 - w[..., None]) + pal[to] * w[..., None]
    paint = (P == COL) | (P == SEC); C = mix(C, wear * paint * np.clip(.55 * hi + .22 * n2 + .13 * n1 - .28, 0, .55), BODY)                       # paint rubbed off
    pale = P == PALE; C = mix(C, wear * pale * np.clip(.20 + .13 * n1 + .09 * n2 - .22 * hi + .5 * lo, 0, .7), BODY)                                  # cream stone, darker in its hollows
    C = mix(C, ((P == BODY) | (P == ROCK) | (P == FAR)) * np.clip(.38 * hi + .05 * n2, 0, .5) * (age != 5), PALE); C = mix(C, (P != INK) * ~word * lo * .42, INK); C = mix(C, (P == INK) * np.clip(.16 + .1 * n2, 0, .4), SHADE)
    return np.clip(C * (1 + wear * np.where(word, .3, 1.) * (.06 * noise(H.shape, 26, 1) + .05 * n2 + .05 * n3))[..., None], 0, 1)


def preview(H, P, age):
    """A quick look without Blender: slope, a little hollow shading."""
    C = colours(H, P, age); H = nd.gaussian_filter(weather(H), .1 * K); gy, gx = np.gradient(H * K); n = np.stack([-gx, -gy, np.ones_like(H) * 1.0], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.array([-.5, -.62, .6]); l /= np.linalg.norm(l); s = np.clip(n @ l, 0, 1); ao = np.clip(1 + (H - nd.gaussian_filter(H, 3 * K)) / 14, .4, 1.1)
    L = C * ((.42 * ao + .95 * s)[..., None]); return to8(L)


def to8(L): L = np.clip(L, 0, 1); return (255 * np.where(L <= .0031308, L * 12.92, 1.055 * L ** (1 / 2.4) - .055) + .5).astype(np.uint8)


def blender(H, P, age, name, out, over=2, samples=None, sun=3.1, sky=.24, margin=18, cols=1100, warm=(1., .93, .8)):
    """The heights as a mesh under the lamp, strip by strip; returns the picture at 2 * over pixels per px."""
    import bpy
    samples = samples or int(os.environ.get('SAMPLES', 32)); C = colours(np.clip(H, -22, 60), P, age).astype(np.float32); H = weather(H)
    ny, nx = H.shape; q = K / (2 * over); PX = lambda n: int(round(n / q)); full = np.zeros((PX(ny), PX(nx), 3), np.float32); mg = margin * K; step = max(K * 8, cols // (2 * K) * 2 * K)
    for x0 in range(0, nx, step):
        x1 = min(nx, x0 + step); a, b = max(0, x0 - mg), min(nx, x1 + mg); h, c = H[:, a:b], C[:, a:b]; m = b - a
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 2; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 1))
        s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.cycles.seed = 3; s.cycles.pixel_filter_type = 'BOX'
        yy, xx = np.mgrid[0:ny, 0:m]; v = np.stack([(xx + .5) / K, (ny - yy - .5) / K, h], -1).astype(np.float32); n = ny * m; i = np.arange(n).reshape(ny, m); f = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new('m'); me.vertices.add(n); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.update(calc_edges=True)
        ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([c, np.ones((ny, m, 1), np.float32)], -1).ravel())
        mt = bpy.data.materials.new('s'); mt.use_nodes = True; N, Lk = mt.node_tree.nodes, mt.node_tree.links; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'; bs = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); Lk.new(at.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .9; bs.inputs['Specular IOR Level'].default_value = .1
        me.materials.append(mt); o = bpy.data.objects.new('m', me); s.collection.objects.link(o)
        w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.86, .92, 1., 1); bg.inputs[1].default_value = sky; s.world = w
        from mathutils import Vector
        ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = sun; ld.angle = math.radians(9); ld.color = warm; lo = bpy.data.objects.new('sun', ld); lo.rotation_euler = Vector((.56, -.70, -.80)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(lo)
        cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; W, Hh = (x1 - x0) / K, ny / K; cd.ortho_scale = max(W, Hh); cd.clip_end = 500; co = bpy.data.objects.new('c', cd); co.location = ((x0 - a) / K + W / 2, Hh / 2, 200); s.collection.objects.link(co); s.camera = co
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = PX(x1 - x0), PX(ny), 100; tmp = os.path.join(out, '_%s_%d_%d.exr' % (name, os.getpid(), x0)); s.render.filepath = tmp; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; px = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(px); full[:, PX(x0):PX(x0) + im.size[0]] = px.reshape(im.size[1], im.size[0], 4)[::-1, :, :3]; os.remove(tmp)
    Image.fromarray(to8(full)).save(os.path.join(out, '%s%d_raw.png' % (name.rstrip('1234'), age)))
    return full


def alpha(M, f):
    """Cover of the piece in the small picture, f samples to a pixel."""
    return Image.fromarray(M.astype(np.float32), 'F').resize((round(M.shape[1] / f), round(M.shape[0] / f)), Image.BOX)


def shrink(L, f, sharp=.35, r=.7):
    """Linear light, a true Lanczos filter down to 1/f, then a light touch of the chisel."""
    im = [Image.fromarray(np.clip(L[..., i], 0, 1).astype(np.float32), 'F').resize((round(L.shape[1] / f), round(L.shape[0] / f)), Image.LANCZOS) for i in range(3)]
    a = to8(np.stack([np.asarray(x) for x in im], -1)).astype(np.float32); b = np.stack([nd.gaussian_filter(a[..., i], r) for i in range(3)], -1); return Image.fromarray(np.clip(a + sharp * 2 * (a - b), 0, 255).astype(np.uint8))
