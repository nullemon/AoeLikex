"""Pen and outline tools for the game's own two typefaces. The letters themselves are drawn in glyphs_text.py and glyphs_title.py.

A letter is made the way a scribe makes it: strokes of a cut reed along a path, plus chisel cuts. The reed of Nagari writing is cut on the
opposite slant to the Roman broad pen, so rising strokes (/) come out heavy and falling ones (\\) light; `Pen.nib` does that.
The strokes are joined to one outline, and smooth curves are fitted to it, so the font files hold clean, small outlines.
"""
import math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

R = math.radians


# ------------------------------------------------------------------ smooth paths (Hobby's splines, as in Metafont)
def _rho(a, b):
    s, c = math.sin, math.cos
    return max(.1, min(4, (2 + math.sqrt(2) * (s(a) - s(b) / 16) * (s(b) - s(a) / 16) * (c(a) - c(b))) / (3 * (1 + .5 * (math.sqrt(5) - 1) * c(a) + .5 * (3 - math.sqrt(5)) * c(b)))))


def _run(z, d0, d1, ten):
    """Cubic pieces through the points z (complex); d0, d1 are directions in radians or None."""
    n = len(z) - 1; d = [z[i + 1] - z[i] for i in range(n)]; L = [abs(q) for q in d]
    psi = [0.] * (n + 1)
    for i in range(1, n): psi[i] = float(np.angle(d[i] / d[i - 1]))
    A, B = np.zeros((n + 1, n + 1)), np.zeros(n + 1)
    if d0 is not None: A[0, 0] = 1; B[0] = float(np.angle(np.exp(1j * d0) / (d[0] / L[0])))
    else: A[0, 0] = A[0, 1] = 1; B[0] = -psi[1] if n > 1 else 0
    for i in range(1, n):
        A[i, i - 1] = 1 / L[i - 1]; A[i, i] = 2 / L[i - 1] + 2 / L[i]; A[i, i + 1] = 1 / L[i]; B[i] = -2 * psi[i] / L[i - 1] - psi[i + 1] / L[i]
    if d1 is not None: A[n, n] = 1; B[n] = float(np.angle(np.exp(1j * d1) / (d[-1] / L[-1])))
    else: A[n, n - 1] = A[n, n] = 1
    if d0 is None and d1 is None and n == 1: th = [0, 0]
    else: th = np.linalg.solve(A, B)
    out = []
    for i in range(n):
        a = th[i]; b = -psi[i + 1] - th[i + 1] if i + 1 < n else -th[n]
        if i + 1 == n: b = -th[n]
        out.append((z[i], z[i] + d[i] * np.exp(1j * a) * _rho(a, b) / ten, z[i + 1] - d[i] * np.exp(-1j * b) * _rho(b, a) / ten, z[i + 1]))
    return out


def path(nodes, closed=False, ten=1.):
    """nodes: (x, y[, direction in degrees or None[, weight]]). Returns points, tangents, weights along the way, closely spaced."""
    N = [tuple(q) + (None, 1.)[len(q) - 2:] for q in nodes]
    if closed: N = N + [N[0]]
    z = [complex(q[0], q[1]) for q in N]; P, T, W = [], [], []
    k = [i for i in range(len(N)) if N[i][2] is not None or i in (0, len(N) - 1)]
    for a, b in zip(k, k[1:]):
        dr = [None if N[i][2] is None else R(N[i][2]) for i in (a, b)]
        for i, (p0, p1, p2, p3) in enumerate(_run(z[a:b + 1], dr[0], dr[1], ten)):
            m = max(4, int(abs(p3 - p0) / 7)); t = np.arange(m + (a + i + 1 == len(N) - 1)) / m
            P.append(p0 * (1 - t) ** 3 + 3 * p1 * t * (1 - t) ** 2 + 3 * p2 * t * t * (1 - t) + p3 * t ** 3)
            d = 3 * ((p1 - p0) * (1 - t) ** 2 + 2 * (p2 - p1) * t * (1 - t) + (p3 - p2) * t * t); T.append(d / np.maximum(abs(d), 1e-9))
            s = t * t * (3 - 2 * t); W.append(N[a + i][3] * (1 - s) + N[a + i + 1][3] * s)
    return np.concatenate(P), np.concatenate(T), np.concatenate(W)


XY = lambda z: [(float(q.real), float(q.imag)) for q in z]


class Pen:
    """One letter being drawn. thick, thin and lean describe the reed: the direction in which it draws its heaviest line."""
    def __init__(g, thick=94, thin=73, lean=72):
        g.thick, g.thin, g.lean, g.add_, g.off, g.lsb, g.rsb, g.adv = thick, thin, lean, [], [], 40, 40, None

    def nib(g, t):
        a = np.angle(t) - R(g.lean); return np.sqrt((g.thick * np.cos(a)) ** 2 + (g.thin * np.sin(a)) ** 2)

    def s(g, nodes, a=None, b=None, w=None, closed=False, ten=1., cut=False):
        """A stroke. a, b: the slant of the cut at its start and end in degrees (0 level, 90 upright). w: fixed width instead of the reed's."""
        z, t, k = path(nodes, closed, ten); h = (g.nib(t) if w is None else np.full(len(z), float(w))) * k / 2
        l, r = z + 1j * t * h, z - 1j * t * h; run = np.concatenate([[0], np.cumsum(abs(np.diff(z)))]); parts = [[], [], []]
        def quad(*c): q = Polygon(XY(c)); return (q if q.is_valid else q.convex_hull).buffer(.02, join_style=2)
        for i in range(len(z) - 1):
            k = 1 if a is not None and run[i] < h[0] * 1.6 else 2 if b is not None and run[-1] - run[i + 1] < h[-1] * 1.6 else 0
            parts[k].append(quad(l[i], l[i + 1], r[i + 1], r[i]))
        for part, i, d, ang in ((1, 0, -1, a), (2, -1, 1, b)):        # run the end on a little, then cut it off at the slant of the pen
            if closed or ang is None: continue
            u, e = t[i] * d, h[i] * 2.4; q = unary_union(parts[part] + [quad(l[i], l[i] + u * e, r[i] + u * e, r[i])])
            c = np.exp(1j * R(ang)); n = 1j * c; n = n if (n * np.conj(u)).real > 0 else -n; m = h[i] * 6
            parts[part] = [q.difference(Polygon(XY([z[i] - c * m, z[i] + c * m, z[i] + c * m + n * m, z[i] - c * m + n * m])))]
        shape = unary_union(parts[0] + parts[1] + parts[2])
        (g.off if cut else g.add_).append(shape); return g

    def p(g, *pts, cut=False):
        """A straight-sided piece."""
        (g.off if cut else g.add_).append(Polygon(pts).buffer(0)); return g

    def f(g, *runs, cut=False):
        """A filled shape with an outline of several smooth runs that meet in corners. Each run is a list of nodes; a run of two bare points is straight."""
        z = np.concatenate([path(r)[0] for r in runs]); (g.off if cut else g.add_).append(Polygon(XY(z)).buffer(0)); return g

    def flip(g, cx, cy=None):
        """Mirror everything so far left to right about cx; with cy turn it half round instead."""
        from shapely.affinity import scale
        k = lambda q: scale(q, -1, 1 if cy is None else -1, origin=(cx, cy or 0))
        g.add_, g.off = [k(q) for q in g.add_], [k(q) for q in g.off]; return g

    def sb(g, l, r): g.lsb, g.rsb = l, r; return g

    def shape(g):
        q = unary_union(g.add_)
        if g.off: q = q.difference(unary_union(g.off))
        q = q.buffer(1.2, join_style=2, mitre_limit=8).buffer(-2.4, join_style=2, mitre_limit=8).buffer(1.2, join_style=2, mitre_limit=8)     # heal hairline gaps and slivers
        return q.simplify(.012)


# ------------------------------------------------------------------ clean outlines
def _bez(c, t): t = t[:, None]; return c[0] * (1 - t) ** 3 + 3 * c[1] * t * (1 - t) ** 2 + 3 * c[2] * t * t * (1 - t) + c[3] * t ** 3


def _fit(P, t0, t1, err, out):
    """Schneider's curve fitting: one cubic if it is close enough, else two."""
    n = len(P); L = np.linalg.norm(P[-1] - P[0])
    if n < 3: out.append(np.array([P[0], P[0] + t0 * L / 3, P[-1] - t1 * L / 3, P[-1]])); return
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u /= u[-1]
    for it in range(12):
        b0, b1, b2, b3 = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
        A0, A1 = b1[:, None] * t0, b2[:, None] * -t1; T = P - ((b0 + b1)[:, None] * P[0] + (b2 + b3)[:, None] * P[-1])
        M = np.array([[np.sum(A0 * A0), np.sum(A0 * A1)], [np.sum(A0 * A1), np.sum(A1 * A1)]]); V = [np.sum(A0 * T), np.sum(A1 * T)]
        try: x = np.linalg.solve(M, V)
        except np.linalg.LinAlgError: x = [L / 3, L / 3]
        if min(x) < L * .02: x = [L / 3, L / 3]
        c = np.array([P[0], P[0] + t0 * x[0], P[-1] - t1 * x[1], P[-1]]); q = _bez(c, u); d = np.linalg.norm(q - P, axis=1); k = int(d.argmax())
        if d[k] < err: out.append(c); return
        d1 = 3 * ((c[1] - c[0]) * (1 - u[:, None]) ** 2 + 2 * (c[2] - c[1]) * u[:, None] * (1 - u[:, None]) + (c[3] - c[2]) * u[:, None] ** 2)
        d2 = 6 * ((c[2] - 2 * c[1] + c[0]) * (1 - u[:, None]) + (c[3] - 2 * c[2] + c[1]) * u[:, None])
        den = np.sum(d1 * d1, 1) + np.sum((q - P) * d2, 1); u = np.clip(u - np.sum((q - P) * d1, 1) / np.where(abs(den) < 1e-9, 1, den), 0, 1)
    k = min(max(k, 1), n - 2); t = P[min(k + 1, n - 1)] - P[k - 1]; t = t / np.linalg.norm(t)
    _fit(P[:k + 1], t0, t, err, out); _fit(P[k:], t, t1, err, out)


def ring(pts, err=.9, corner=17, straight=34):
    """One closed outline as a list of ('l', p) and ('c', p1, p2, p3) from its first point."""
    P = np.array(pts, float); P = P[:-1] if np.allclose(P[0], P[-1]) else P
    keep = [i for i in range(len(P)) if np.linalg.norm(P[i] - P[i - 1]) > .8]; P = P[keep]; n = len(P)
    e = np.roll(P, -1, 0) - P; L = np.linalg.norm(e, axis=1); u = e / L[:, None]; long = L > straight
    turn = np.degrees(np.abs(np.arctan2(np.roll(u, 1, 0)[:, 0] * u[:, 1] - np.roll(u, 1, 0)[:, 1] * u[:, 0], np.sum(np.roll(u, 1, 0) * u, 1))))
    hard = turn > corner; stop = hard | long | np.roll(long, 1)
    for i in range(n):                                  # nodes at the highest, lowest, leftmost and rightmost points
        a, b = u[i - 1], u[i]
        for ax in (0, 1):
            if a[ax] * b[ax] < 0 and not stop[max(0, i - 2):i + 3].any(): stop[i] = True
    k = np.flatnonzero(stop)
    if len(k) == 0: k = np.array([0])
    def tan(i, side):
        a, b = u[i - 1], u[i]
        if hard[i]:                                     # leave a corner along the curve itself, not along its first short chord
            j = [(i + m) % n for m in range(4)] if side > 0 else [(i - m) % n for m in range(4)]
            c = P[j[1]] - P[j[0]], P[j[2]] - P[j[1]]; q = (1.5 * c[0] / np.linalg.norm(c[0]) - .5 * c[1] / np.linalg.norm(c[1])) if not hard[j[1]] else c[0]
            q = q * side; return q / np.linalg.norm(q)
        if long[i]: return b
        if long[i - 1]: return a
        q = a + b; q = q / np.linalg.norm(q)
        for ax in (0, 1):
            if a[ax] * b[ax] < 0: q = np.eye(2)[1 - ax] * np.sign(q[1 - ax])
        return q
    out = [('m', P[k[0]])]
    for i, j in zip(k, np.roll(k, -1)):
        m = (j - i) % n or n
        if m == 1 and (long[i] or L[i] < 12 or (hard[i] and hard[j])): out.append(('l', P[j])); continue
        c = []; _fit(P[[(i + q) % n for q in range(m + 1)]], tan(i, 1), tan(j, -1), err, c); out += [('c', q[1], q[2], q[3]) for q in c]
    return out


def outline(q, err=.9):
    q = q.geoms if isinstance(q, MultiPolygon) else [q]; out = []
    for g in q:
        if g.area < 60: continue
        for r, ccw in [(g.exterior, False)] + [(r, True) for r in g.interiors]:
            c = list(r.coords)
            if r.is_ccw != ccw: c = c[::-1]
            if Polygon(c).area > 40: out.append(ring(c, err))
    return out


# ------------------------------------------------------------------ the font file
def build(family, style, weight, glyphs, chars, out, asc, desc, cap, xh, kern, liga=(), hint=True):
    """glyphs: name -> Pen. chars: character -> name. kern: (left, right) -> units."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen
    names = ['.notdef', 'space'] + [n for n in glyphs]; gl, mt, shapes = {}, {}, {}
    p = TTGlyphPen(None)
    for x0, y0, x1, y1 in ((50, 0, 450, cap),): p.moveTo((x0, y0)); p.lineTo((x0, y1)); p.lineTo((x1, y1)); p.lineTo((x1, y0)); p.closePath()
    gl['.notdef'] = p.glyph(); mt['.notdef'] = (500, 50); gl['space'] = TTGlyphPen(None).glyph(); mt['space'] = (glyphs.pop('_space', 230) if '_space' in glyphs else 230, 0)
    names = [n for n in names if n != '_space']
    for n, g in glyphs.items():
        q = g.shape(); x0, _, x1, _ = q.bounds; dx = g.lsb - x0 if g.adv is None else (g.adv - (x1 - x0)) / 2 - x0 + g.lsb
        adv = g.adv or x1 - x0 + g.lsb + g.rsb; tt = TTGlyphPen(None); c = Cu2QuPen(tt, .7, reverse_direction=False); at = lambda z: (round(z[0] + dx), round(z[1]))
        for r in outline(q):
            r = [r[0]] + [k for i, k in enumerate(r[1:])]
            c.moveTo(at(r[0][1]))
            for k in r[1:]:
                if k[0] == 'l': c.lineTo(at(k[1]))
                else: c.curveTo(*(at(z) for z in k[1:]))
            c.closePath()
        gl[n] = tt.glyph(); mt[n] = (round(adv), 0); shapes[n] = (q, dx, adv)
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(names); cm = {ord(c): n for c, n in chars.items()}; cm[32] = cm[0xa0] = 'space'; fb.setupCharacterMap(cm)
    fb.setupGlyf(gl); gt = fb.font['glyf']
    fb.setupHorizontalMetrics({n: (mt[n][0], getattr(gt[n], 'xMin', 0) or 0) for n in names})
    fb.setupHorizontalHeader(ascent=asc, descent=desc); fb.setupOS2(version=4, sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0, usWinAscent=asc, usWinDescent=-desc, sxHeight=xh, sCapHeight=cap, usWeightClass=weight, fsSelection=(1 << 7) | (32 if weight > 600 else 64), achVendID='AOI ')
    fb.font['head'].macStyle = int(weight > 600); fb.setupNameTable({'familyName': family, 'styleName': style, 'uniqueFontIdentifier': family + style + ' 1.0', 'fullName': family + ' ' + style, 'psName': family.replace(' ', '') + '-' + style, 'version': 'Version 1.000', 'description': 'Drawn for the game Age of India from its own strokes.'}); fb.setupPost()
    if kern or liga:
        from fontTools.feaLib.builder import addOpenTypeFeaturesFromString as fea
        t = ''
        if kern: t += 'feature kern {\n' + ''.join(f' pos {a} {b} {int(v)};\n' for (a, b), v in sorted(kern.items())) + '} kern;\n'
        fea(fb.font, t)
    tmp = out[:-6] + '.ttf'; fb.save(tmp)
    if hint:
        try:
            import ttfautohint; d = ttfautohint.ttfautohint(in_buffer=open(tmp, 'rb').read(), hinting_range_min=9, hinting_range_max=30, hinting_limit=60, gray_stem_width_mode=0, gdi_cleartype_stem_width_mode=0, dw_cleartype_stem_width_mode=0, increase_x_height=0, no_info=True); open(tmp, 'wb').write(d)
        except ImportError: print('no ttfautohint: letters are not fitted to the pixel grid')
    from fontTools.ttLib import TTFont
    import os
    f = TTFont(tmp); f.flavor = 'woff2'; f.save(out); os.remove(tmp); print(out, os.path.getsize(out), 'bytes', len(names), 'glyphs', len(kern), 'pairs'); return shapes


def gaps(q, dx, adv, lo, hi, step=20, deep=110):
    """How far a letter stands back from its left and right edge at each height."""
    from shapely.geometry import box as bx
    l, r = [], []
    for y in range(lo, hi, step):
        b = q.intersection(bx(-3000, y, 3000, y + step))
        if b.is_empty: l.append(None); r.append(None)
        else: l.append(b.bounds[0] + dx); r.append(adv - b.bounds[2] - dx)
    return l, r


def optical(shapes, pairs, lo, hi, want, deep=120, tight=None, most=-90, least=8):
    """Kerning by the white between two letters: both sides count only so far in, as the eye sees them."""
    G = {n: gaps(*v, lo, hi) for n, v in shapes.items()}; out = {}
    for a, b in pairs:
        if a not in G or b not in G: continue
        r, l = G[a][1], G[b][0]; both = [(x, y) for x, y in zip(r, l)]; w = []
        ys = [i for i, (x, y) in enumerate(both) if x is not None or y is not None]
        for i in ys: x, y = both[i]; w.append(min(deep, x if x is not None else deep) + min(deep, y if y is not None else deep))
        near = min([x + y for x, y in both if x is not None and y is not None] or [999]); k = want - np.mean(w)
        if k < 0: k = max(k * .8, (tight or want * .45) - near, most)
        k = min(k, 30)
        if abs(k) >= least: out[a, b] = round(k)
    return out
