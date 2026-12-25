"""Boards for the story box, cut like a wood carver cuts them: an outline, rounded forms laid one over the other, grooves, leaves; then paint.

A Board holds a field of heights H, colours C (linear) and a mask M, at RES samples per unit; x to the right, y down, in the units of js/story.js.
No Blender in here: look() gives a quick picture to judge the drawing; story_box.py turns a Board into a real relief of wood.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd


def lin(h):
    if not isinstance(h, str): return np.array(h, float)
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def curve(A, sub=8, closed=False):
    A = np.array(A, float); n = len(A); out = []; I = (lambda i: i % n) if closed else (lambda i: min(max(i, 0), n - 1))
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = (A[I(i + k)] for k in (-1, 0, 1, 2))
        for k in range(sub): t = k / sub; out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    if not closed: out.append(A[-1])
    return np.array(out)


class Board:
    def __init__(s, x0, y0, x1, y1, res=60, seed=1):
        s.x0, s.y0, s.x1, s.y1, s.res = x0, y0, x1, y1, res; s.nx, s.ny = int(round((x1 - x0) * res)) + 1, int(round((y1 - y0) * res)) + 1
        s.H = np.zeros((s.ny, s.nx), np.float32); s.C = np.zeros((s.ny, s.nx, 3), np.float32) + .1; s.M = np.zeros((s.ny, s.nx), bool); s.G = np.zeros((s.ny, s.nx), np.float32)      # G: how much gold leaf
        s.g = random.Random(seed); s.top = 0.

    def win(s, pts, pad=.1):
        a = np.array(pts, float); lo, hi = a.min(0) - pad, a.max(0) + pad; i0, j0 = max(0, int((lo[0] - s.x0) * s.res)), max(0, int((lo[1] - s.y0) * s.res)); i1, j1 = min(s.nx, int((hi[0] - s.x0) * s.res) + 2), min(s.ny, int((hi[1] - s.y0) * s.res) + 2)
        return (i0, j0, i1, j1) if i1 - i0 > 2 and j1 - j0 > 2 else None
    def grid(s, w): i0, j0, i1, j1 = w; y, x = np.mgrid[j0:j1, i0:i1]; return x / s.res + s.x0, y / s.res + s.y0

    def form(s, pts, col, h=.1, r=.2, z=None, sub=0, edge=None, line=.012, tone=None, flat=False, gold=0., rim=None):
        """A rounded form. col: colour or f(x, y, d) with d the distance to the edge; r: how far the rounding goes; z: height of its foot (None: just above all before it).
        line: width of the dark contour painted along the edge; rim: (width, colour) of a painted band inside the contour."""
        p = curve(pts, sub, True) if sub else np.array(pts, float); w = s.win(p)
        if not w: return
        i0, j0, i1, j1 = w; K = 2; im = Image.new('L', ((i1 - i0) * K, (j1 - j0) * K)); ImageDraw.Draw(im).polygon([(((x - s.x0) * s.res - i0 + .5) * K, ((y - s.y0) * s.res - j0 + .5) * K) for x, y in p], fill=255)
        a = np.array(im) > 127
        if not a.any(): return
        a = np.pad(a, K); d = nd.distance_transform_edt(a)[K:-K, K:-K].reshape(j1 - j0, K, i1 - i0, K).mean((1, 3)) / K / s.res; m = d > .15 / s.res
        s.lay(w, m, d, col, h, r, z, edge, line, flat, gold, rim)

    def lay(s, w, m, d, col, h, r, z, edge=None, line=.012, flat=False, gold=0., rim=None):
        i0, j0, i1, j1 = w; q = (slice(j0, j1), slice(i0, i1)); t = np.clip(d / r, 0, 1); up = np.sqrt(1 - (1 - t) ** 2) if not flat else smooth(t)
        if z is None: z = float(np.percentile(s.H[q][m & s.M[q]], 85)) if (m & s.M[q]).any() else 0.
        s.H[q] = np.where(m, z + h * up, s.H[q]); X, Y = s.grid(w); c = col(X, Y, d) if callable(col) else np.broadcast_to(lin(col), (*m.shape, 3)); c = np.array(c, float)
        if rim is not None: k = (d > line) & (d < line + rim[0]); c[k] = lin(rim[1])
        if line: l1 = max(line, 1.25 / s.res); k = smooth((l1 * 1.35 - d) / (l1 * .6))[..., None] * (line / l1) ** .6; c = c * (1 - k) + lin('#1c0d08' if edge is None else edge) * k
        s.C[q] = np.where(m[..., None], c, s.C[q]); s.M[q] |= m; s.G[q] = np.where(m, gold, s.G[q])

    def dist(s, pts, w, taper=0.):
        """Distance of every sample in the window to a line of points, and how far along it (0..1)."""
        X, Y = s.grid(w); D = np.full(X.shape, 1e9); T = np.zeros(X.shape); p = np.array(pts, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        for k in range(len(p) - 1):
            a, b = p[k], p[k + 1]; e = b - a; n = e @ e
            if n < 1e-12: continue
            t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / n, 0, 1); d = np.hypot(X - a[0] - t * e[0], Y - a[1] - t * e[1]); c = d < D; D = np.where(c, d, D); T = np.where(c, (L[k] + t * math.sqrt(n)) / L[-1], T)
        return D, T

    def cord(s, pts, w, col, h=.05, taper=0., z=None, line=.01, sub=6, gold=0., edge=None):
        """A raised round bar: trunks, stalks, ropes, poles."""
        p = curve(pts, sub) if sub else np.array(pts, float); q = s.win(p, w)
        if not q: return
        D, T = s.dist(p, q); R = w / 2 * (1 - taper * T); d = R - D; m = d > 0
        if m.any(): s.lay(q, m, d, col if not callable(col) else (lambda X, Y, dd: col(T, dd)), h, float(w / 2), z, edge, line, gold=gold)

    def cut(s, pts, w, deep=.02, col=None, sub=6, inside=True, fade=0.):
        """A groove, or with deep < 0 a ridge, with paint in it."""
        p = curve(pts, sub) if sub else np.array(pts, float); q = s.win(p, w)
        if not q: return
        D, T = s.dist(p, q); i0, j0, i1, j1 = q; r = (slice(j0, j1), slice(i0, i1)); k = smooth(1 - D / (w / 2)) * (1 - fade * abs(2 * T - 1)); k = k * s.M[r] if inside else k; s.H[r] -= deep * k
        if col is not None: k2 = smooth((w / 2 - D) * s.res / 1.2 + .5)[..., None] * (s.M[r][..., None] if inside else 1); s.C[r] = s.C[r] * (1 - k2) + lin(col) * k2

    def leaf(s, x, y, a, l, w, c0, c1, h=.03, z=None, rib=True):
        """One leaf from its foot (x, y) in the direction a (radians, 0 = right, up is negative y)."""
        ca, sa = math.cos(a), math.sin(a); q = s.win([(x, y), (x + l * ca, y + l * sa)], w)
        if not q: return
        X, Y = s.grid(q); u = ((X - x) * ca + (Y - y) * sa) / l; v = (-(X - x) * sa + (Y - y) * ca) / w; half = .5 * np.sin(np.pi * np.clip(u, 0, 1) ** .8) ** .9; m = (u > 0) & (u < 1) & (abs(v) < half)
        if not m.any(): return
        i0, j0, i1, j1 = q; r = (slice(j0, j1), slice(i0, i1)); t = np.where(half > 0, abs(v) / np.maximum(half, 1e-6), 1); base = float(s.H[r][m].mean()) if z is None else z
        s.H[r] = np.where(m, base + h * (.35 + .65 * u) * np.sqrt(np.clip(1 - t * t, 0, 1)) - (h * .45 * smooth(1 - t * 5) if rib else 0), s.H[r])
        k = smooth(u * 1.1)[..., None]; c = lin(c0) * (1 - k) + lin(c1) * k; e = smooth((t - .72) / .2)[..., None] * .55; c = c * (1 - e) + lin('#0d1a0c') * e
        s.C[r] = np.where(m[..., None], c, s.C[r]); s.M[r] |= m; s.G[r] = np.where(m, 0, s.G[r])

    def blob(s, x, y, r, col, h=.05, ry=None, z=None, line=.01, gold=0.):
        n = 28; s.form([(x + r * math.cos(6.2832 * k / n), y + (ry or r) * math.sin(6.2832 * k / n)) for k in range(n)], col, h, min(r, ry or r), z, line=line, gold=gold)

    # ---- things
    def tree(s, x, y, h, r, green=('#12301a', '#3f7a34', '#8fae4a'), kind='mango', flower=None, trunk='#6a3a22', seed=0, z=0., lean=0.):
        """A tree as the painters of Mewar set them: a clear trunk that forks, a round crown in which every leaf is told."""
        g = random.Random(seed * 77 + int(x * 100)); bark = lambda t, d: lin(trunk) * (.65 + .6 * smooth(d / .06))[..., None]; top = y - h; cy = top + r * .95; cxx = x + lean
        s.cord([(x - .02, y + .05), (x + .03 * g.uniform(-1, 1), y - h * .28), (x + lean * .5, cy + r * .5)], r * .22, bark, .10, .35, z)
        for k in (-1, 1): s.cord([(x + lean * .3, y - h * .30), (x + lean * .6 + k * r * .30, cy + r * .62), (cxx + k * r * .55, cy + r * .1)], r * .12, bark, .08, .4, z)
        n = 26; ph = g.uniform(0, 6); s.form([(cxx + r * (1 + .05 * math.sin(5 * a + ph) + .035 * math.sin(9 * a + 2 * ph)) * math.cos(a), cy + r * .93 * (1 + .05 * math.sin(4 * a + ph)) * math.sin(a)) for a in (6.2832 * k / n for k in range(n))], green[0], .30, r * .9, z + .06, 4, line=.014)
        i = 0; pts = []
        st = r * .235 if kind == 'mango' else r * .20
        for tries in range(900):
            a, q = g.uniform(0, 6.2832), math.sqrt(g.random()) * r * .90; p = (cxx + q * math.cos(a), cy + .92 * q * math.sin(a))
            if all((p[0] - u) ** 2 + (p[1] - v) ** 2 > (st * .80) ** 2 for u, v in pts): pts.append(p)
        pts.sort(key=lambda p: -p[1])      # the lower tufts first: each upper one lies over them like tiles
        pts.sort(key=lambda p: p[1])
        for px, py in pts:
            lit = smooth(.62 - .55 * (py - cy) / r - .25 * (px - cxx) / r); lit = float(lit); hz = z + .10 + .26 * math.sqrt(max(0, 1 - ((px - cxx) / r) ** 2 - ((py - cy) / r) ** 2)); c1 = lin(green[1]) * (1 - lit) + lin(green[2]) * lit; c0 = lin(green[0]) * .8 + lin(green[1]) * .3
            m = 7 if kind == 'mango' else 5
            for k in range(m):
                if kind == 'mango': an = math.pi / 2 + (k - (m - 1) / 2) * .42; L = st * (1.02 - .06 * abs(k - 3)); W = st * .30
                else: an = -math.pi / 2 + (k - (m - 1) / 2) * .62; L = st * .82; W = st * .42
                s.leaf(px, py - st * .35 * (1 if kind == 'mango' else -1), an + g.uniform(-.08, .08), L, W, c0, c1 * g.uniform(.85, 1.15), .050, hz)
            if flower and g.random() < .6: [s.blob(px + .32 * st * math.cos(b), py + .32 * st * math.sin(b), st * .13, flower, .05, z=hz + .05, line=0) for b in (g.uniform(0, 6), g.uniform(0, 6))]

    def crag(s, top, x0, x1, foot, cell, cols, seed=0, z=0., thick=.16, grow=1.35, slant=0., step=.055, scrub=None):
        """A slope of rock in the manner of the old painters: shoulders of stone, one row before the other, each split by a ridge into a light and a dark side.
        top(x): the height of the crest; cell: how wide a shoulder is at the crest (grow: how much wider at the foot)."""
        g = random.Random(seed); rows = []; k = 0; dmax = max(foot - top(x) for x in np.linspace(x0, x1, 60)); v = 0.
        while v < 1: w = cell * (1 + (grow - 1) * v); rows.append((v, w)); v += w * .62 / dmax
        for ri, (v, w) in enumerate(rows):
            x = x0 - w * g.uniform(.1, .6)
            while x < x1 + w * .3:
                ww = w * g.uniform(.75, 1.45); cx = x + ww / 2; x += ww * .66; cq = min(max(cx, x0), x1); t = top(cq); Y0 = t + (foot - t) * v + g.uniform(-.18, .12) * w
                if cx < x0 - ww * .25 or cx > x1 + ww * .25 or foot - Y0 < w * .12: continue
                hh = min(ww * g.uniform(1.05, 1.6), foot - Y0 + .06); c = cols[g.randrange(len(cols))]; a, b, m = (lin(q) for q in c); pk = g.uniform(-.20, .16) + slant; f = lambda: g.uniform(-.035, .035) * ww; dim = 1 - .30 * v
                P_ = [(cx - ww * .54, Y0 + hh), (cx - ww * .52 + f(), Y0 + hh * .62), (cx - ww * .40 + f(), Y0 + hh * .30 + f()), (cx - ww * .24 + f(), Y0 + hh * .13 + f()), (cx + ww * pk, Y0), (cx + ww * (pk + .16), Y0 + hh * .03 + f()), (cx + ww * .34 + f(), Y0 + hh * .20 + f()), (cx + ww * .46 + f(), Y0 + hh * .46 + f()), (cx + ww * .55, Y0 + hh)]
                q = curve(P_, 3, True); q = P_ if g.random() < .5 else [tuple(e) for e in q]; bend = g.uniform(-.08, .10); rx = lambda Y: cx + ww * (pk + .10) + (Y - Y0) * (bend + .10)
                def col(X, Y, d, a=a, b=b, m=m, Y0=Y0, hh=hh, rx=rx, ww=ww, dim=dim):
                    u = np.clip((Y - Y0) / hh, 0, 1); side = smooth((X - rx(Y)) / (.03 * ww) + .5)[..., None]; c = b * (1 - side) + m * side; k = smooth((u - .25) * 1.25)[..., None]; c = c * (1 - k * .85) + a * k * .85; pale = np.exp(-(d / (.05 * ww)) ** 2) * (1 - u); return (c + (np.minimum(b * 1.6, .95) - c) * (.6 * pale)[..., None]) * dim
                z0 = z + step * ri + g.uniform(0, .03); w_ = s.win(q); s.form(q, col, thick * ww / cell * .7, ww * .16, z0, line=.013)
                if not w_: continue
                i0, j0, i1, j1 = w_; r = (slice(j0, j1), slice(i0, i1)); X, Y = s.grid(w_); own = s.M[r] & (abs(s.H[r] - z0 - thick * ww / cell * .35) < thick * ww / cell * .36); e = X - rx(Y); u = np.clip((Y - Y0) / hh, 0, 1)
                s.H[r] += np.where(own, thick * ww / cell * (.45 * np.where(e < 0, np.clip(1 + e / (.45 * ww), 0, 1), np.clip(1 - e / (.30 * ww), 0, 1)) - .30 * u), 0)
                for n in range(g.randrange(2, 5)):      # hatching on the dark side, a crack on the light one
                    e = .08 + .075 * n; t0, t1 = .18 + .10 * n + g.uniform(0, .08), .48 + .12 * n + g.uniform(0, .1); s.cut([(rx(Y0 + hh * t0) + e * ww, Y0 + hh * t0), (rx(Y0 + hh * t1) + (e + .03) * ww, Y0 + hh * min(t1, .92))], .012 + .010 * ww, .018, a * .35 * dim, 0, fade=.8)
                if ww > .5: t0 = g.uniform(.25, .45); X_ = rx(Y0 + hh * t0) - ww * g.uniform(.16, .3); s.cut([(X_, Y0 + hh * t0), (X_ - .03 * ww, Y0 + hh * (t0 + .16)), (X_ + .02 * ww, Y0 + hh * (t0 + .32))], .014, .016, a * .5 * dim, 3, fade=.7)
                if scrub and g.random() < scrub[0] and foot - Y0 > w: s.bush(cx + g.uniform(-.2, .2) * ww, Y0 + hh * .12, ww * g.uniform(.16, .28), scrub[1], z=z0 + thick * .6)

    def bush(s, x, y, r, green=('#1d3318', '#4f7434', '#a3ab52'), z=None, n=13):
        """A thorn bush or a tuft on a ledge."""
        g = random.Random(int(x * 91 + y * 57)); z = float(s.H[min(max(int((y - s.y0) * s.res), 0), s.ny - 1), min(max(int((x - s.x0) * s.res), 0), s.nx - 1)]) if z is None else z
        for k in range(n * 2): a = -math.pi / 2 + g.uniform(-1.25, 1.25); l = r * g.uniform(.6, 1.15) * (1 if k < n else .7); s.leaf(x + g.uniform(-.25, .25) * r, y + r * .1, a, l, r * .34, green[0], lin(green[1]) + (lin(green[2]) - lin(green[1])) * g.random(), .05, z + .02 * (k >= n), False)

    def grass(s, x, y, h, n=9, c=('#3a4a1c', '#b8a03c'), z=None, spread=.5, seed=0):
        g = random.Random(seed + int(x * 50))
        for k in range(n): u = (k + .5) / n * 2 - 1; s.leaf(x + u * h * .15, y, -math.pi / 2 + u * spread + g.uniform(-.1, .1), h * g.uniform(.6, 1.05), h * .10, c[0], c[1], .03, z, False)

    def cloud(s, x, y, w, h, n=6, c=('#e9dfc6', '#8fa2b4'), z=.02, seed=0):
        """A bank of cloud in scrolls."""
        g = random.Random(seed); R_ = [h * g.uniform(.62, 1.0) * (1 - .45 * abs((k + .5) / n * 2 - 1)) for k in range(n)]
        for k in sorted(range(n), key=lambda k: -R_[k]):
            cx = x + ((k + .5) / n - .5) * w; r = max(R_[k], w / n * .62); s.blob(cx, y - r * .35, r, lambda X, Y, d, y=y, r=r: lin(c[0]) + (lin(c[1]) - lin(c[0])) * smooth((Y - y + r * .9) / (r * 1.5))[..., None], .07, r * .8, z, .012); sp = [(cx + r * (.72 - .60 * q) * math.cos(-2.4 + 5.2 * q) * (1 if k % 2 else -1), y - r * .35 + r * .8 * (.72 - .60 * q) * math.sin(-2.4 + 5.2 * q)) for q in np.linspace(0, 1, 12)]; s.cut(sp, .022, .02, '#5d7288', 4)

    def look(s, back='#3a2418'):
        """A quick picture without Blender: light from the upper left, dark in the hollows."""
        H = nd.gaussian_filter(s.H, .6); gy, gx = np.gradient(H * s.res); n = np.dstack([-gx, -gy, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True); l = np.array([-.5, -.62, .60]); l /= np.linalg.norm(l); d = np.clip((n * l).sum(2), 0, 1)
        ao = np.clip(1 - 3.2 * np.maximum(nd.gaussian_filter(s.H, s.res * .05) - s.H, 0), .25, 1); c = s.C * (.22 + 1.05 * d)[..., None] * ao[..., None] + s.G[..., None] * .25 * (d ** 6)[..., None]; c = np.where(s.M[..., None], c, lin(back)); return Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
