"""Pixel-style barracks, archery yard and storehouse. See kit.py for how to run."""
from kit import *

pi = math.pi
STRAW = ['#d9b25a', '#c99c45', '#e6c673', '#b98a3a', '#cfa650', '#a87a34']


# ------------------------------------------------------------------ materials
def wood(k=0): return mat(['#6d4526', '#7d5230', '#5c3a20', '#8a5a32'][k % 4], .85, noise=.35, scale=14, bump=.5, grain=(3, 3, .5))
def mud(): return mat('#ecd09a', .95, noise=.16, scale=5, bump=.5)
def dado(): return mat('#b0603a', .95, noise=.12, scale=7)
def dark(): return mat('#1d120b', 1)
def rope(): return mat('#d8b878', .9)
def bronze(): return mat('#e0a838', .3, .75)
def steel(): return mat('#dfe6ee', .3, .35)
def stone(k=0): return mat(['#b0a084', '#9c8c72', '#c0b094'][k % 3], .9, noise=.2, scale=10)
def team(): return mat(TEAM, .8)


# ------------------------------------------------------------------ shared pieces
def turned(loc, rot=(0, 0, 0), parent=None):
    j = joint(parent, loc); j.rotation_euler = [R(a) for a in rot]; return j


def earth(hx, hy, col='#a8794a', cx=0, cy=0, corner=1.32):
    """Trodden ground with an uneven edge, pebbles along it and scuffed patches."""
    n = 72; v = [(cx, cy, .012)]; E = []
    for k in range(n):
        a = 2 * pi * k / n; q = min(1 / max(abs(math.cos(a)), abs(math.sin(a))), corner) * (.96 + .025 * math.sin(a * 7 + 1) + rnd.uniform(-.02, .015))
        E.append((cx + hx * q * math.cos(a), cy + hy * q * math.sin(a))); v.append((*E[-1], .006))
    mesh(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat(col, 1, noise=.26, scale=4), smooth=False)
    for k in range(26 + int(26 * hx)):
        x, y = rnd.choice(E); q = rnd.uniform(.78, .98); r = rnd.uniform(.014, .034)
        ball(r, stone(k), None, (cx + (x - cx) * q, cy + (y - cy) * q, .012), (1, rnd.uniform(.7, 1.2), .7), seg=6)


def thatch(cx, cy, low, top, courses=None, core=True, sag=.09):
    """Straw bundles in overlapping courses on the four faces between two rectangles, each (half x, half y, z). A zero half size at the top makes a ridge."""
    (ex, ey, ez), (tx, ty, tz) = low, top; J = joint(None, (cx, cy, 0))
    if core:
        i = .05; v = [(sx * (x - i * w), sy * max(y - i * w, 0), z - .05 * (1 - w)) for x, y, z, w in ((ex, ey, ez, 1), (tx, ty, tz, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        mesh(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0)], mat('#5b431f', 1), J, smooth=False)
    slope = math.hypot(tz - ez, min(ex - tx, ey - ty)); courses = courses or max(3, round(slope / .098)); V, F, K = [], [], []
    def edge(q, s):
        x, y = ex + (tx - ex) * q, ey + (ty - ey) * q; z = ez + (tz - ez) * (q - sag * math.sin(pi * q))
        return {'S': ((-x, -y, z), (x, -y, z)), 'E': ((x, -y, z), (x, y, z)), 'N': ((x, y, z), (-x, y, z)), 'W': ((-x, y, z), (-x, -y, z))}[s]
    for s in 'NWSE':
        for ci in range(courses):
            q0, q1 = ci / courses, min(1, (ci + 1.9) / courses)
            a0, b0 = map(Vector, edge(q0, s)); a1, b1 = map(Vector, edge(q1, s))
            if (b0 - a0).length < .03: continue
            nb = max(3, int((b0 - a0).length / .029)); layer = .046 + .016 * (ci % 2); nrm = (b0 - a0).cross(a1 - a0).normalized(); al = (b0 - a0).normalized()
            for k in range(nb + 1):
                t = min(1, max(0, (k + rnd.uniform(-.4, .4)) / nb)); lo, hi = a0.lerp(b0, t), a1.lerp(b1, t)
                lo = lo + (lo - hi).normalized() * rnd.uniform(0, .065); sv = al * rnd.uniform(.0145, .0275); up = nrm * (layer + rnd.uniform(-.008, .016)); i0 = len(V)
                V += [lo - sv + up * .75, lo + up * 1.35, lo + sv + up * .75, hi - sv * .8 + up * .1, hi + up * .5, hi + sv * .8 + up * .1]
                F += [(i0, i0 + 1, i0 + 4, i0 + 3), (i0 + 1, i0 + 2, i0 + 5, i0 + 4), (i0, i0 + 2, i0 + 1)]
                g = rnd.uniform(.8, 1.12); K += [[x * g for x in lin(rnd.choice(STRAW))]] * 6
    mesh(V, F, mat('#ffffff', .95, vcol=True), J, cols=K, smooth=False)


def ridge(cx, cy, z, half, axis='x', r=.085, ties=7, horns=.26):
    """Straw roll along the ridge, bound with rope, with crossed poles at both ends."""
    J = turned((cx, cy, z), (0, 0, 0 if axis == 'x' else 90)); L = half + .12
    tube([(-L + 2 * L * k / 14, 0, .02 + .02 * abs(k - 7) / 7) for k in range(15)], r, mat('#b88a3c', .95, noise=.35, scale=20, grain=(.4, 4, 4)), J)
    for k in range(ties):
        x = -half + 2 * half * k / (ties - 1); q = r * 1.09
        tube([(x, q * math.cos(a), .025 + q * math.sin(a)) for a in (2 * pi * i / 14 for i in range(14))], .015, mat('#5e3b1d', .9), J, closed=True)
    for x in (-L + .02, L - .02):
        for s in (-1, 1):
            rod((x, -s * .16, -.14), (x, s * .17, horns), .024, wood(2), J, r2=.016)


def banner(x, y, h=1.9, w=.44, drop=.84, rot=0, foot=True):
    """Hanging swallow-tailed team banner on a pole with a bronze bud."""
    J = turned((x, y, 0), (0, 0, rot)); w2 = w / 2
    rod((0, 0, 0), (0, 0, h), .026, wood(), J, r2=.02); rod((-w2 - .06, -.06, h - .12), (w2 + .06, -.06, h - .12), .02, wood(3), J)
    ball(.062, mat('#f0b840', .4, .25), J, (0, 0, h + .05), (1, 1, 1.35), seg=12)
    for s in (-1, 1): ball(.028, bronze(), J, (s * (w2 + .07), -.06, h - .12), seg=8)
    n, m = 8, 10; V = []; F = []
    for j in range(m + 1):
        for i in range(n + 1):
            u = i / n; t = j / m; cut = .22 * (1 - abs(2 * u - 1)) * t
            V.append(((u - .5) * w * (1 - .05 * t), -.085 - .03 * math.sin(u * 7 + t * 2.4) * (.3 + t), h - .13 - drop * (t - cut)))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    mesh(V, F, team(), J)
    if foot: loft([(0, .11, .11), (.10, .10, .10), (.12, .06, .06)], stone(1), J, sq=6, sub=2)


def shield(loc, r=.17, rot=(80, 0, 0), parent=None):
    """Round team shield; its face looks along local +Z."""
    J = turned(loc, rot, parent); ball(r, team(), J, (0, 0, 0), (1, 1, .28), seg=20)
    tube(ringpts(r, r, 0, n=20), .022, wood(3), J, closed=True); ball(r * .28, bronze(), J, (0, 0, r * .25), (1, 1, .7), seg=10)
    for k in range(4): ball(.017, bronze(), J, (r * .66 * math.cos(k * pi / 2 + .78), r * .66 * math.sin(k * pi / 2 + .78), r * .2), seg=6)


def spear(x, y, z, L, J, lean=(0, 0)):
    a, b = Vector((x, y, z)), Vector((x + lean[0], y + lean[1], z + L)); rod(a, b, .017, mat('#b07a44', .8), J, seg=6)
    d = turned(b, (math.degrees(-math.atan2(lean[1], L)), math.degrees(math.atan2(lean[0], L)), 0), J)
    rod((0, 0, -.05), (0, 0, .01), .025, bronze(), d, seg=6)
    mesh([(0, 0, 0), (.045, 0, .07), (0, 0, .24), (-.045, 0, .07), (0, -.022, .08), (0, .022, .08)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], steel(), d, smooth=False)


def trestle(w, h, J, bars, d=.17):
    """A-frame ends joined by cross bars at the given heights."""
    for s in (-1, 1):
        for q in (-1, 1): rod((s * w / 2, q * d, 0), (s * w / 2, -q * .02, h), .028, wood(), J, r2=.024)
        rod((s * w / 2, -d * .6, h * .35), (s * w / 2, d * .6, h * .35), .02, wood(3), J)
    for z in bars: rod((-w / 2 - .05, -.03 - (h - z) * d / h * .6, z), (w / 2 + .05, -.03 - (h - z) * d / h * .6, z), .026, wood(1), J)


def spear_rack(x, y, rot=0, n=6, L=1.05):
    J = turned((x, y, 0), (0, 0, rot)); w = n * .125 + .1; trestle(w, .68, J, (.22, .6))
    for k in range(n): spear((k - (n - 1) / 2) * .125, -.13, .02, L + rnd.uniform(-.04, .04), J, (rnd.uniform(-.02, .02), .10))


def dummy(x, y, rot=0, armed=True):
    """Straw practice man on a post."""
    J = turned((x, y, 0), (0, 0, rot)); st = mat('#dcb35a', .95, noise=.4, scale=16, bump=.8, grain=(3, 3, .5)); tie = mat('#5e3b1d', .9)
    rod((0, 0, 0), (0, 0, .6), .035, wood(), J)
    for a in (.4, 2.5, 4.6): rod((.17 * math.cos(a), .17 * math.sin(a), 0), (0, 0, .22), .022, wood(1), J)
    loft([(.42, .15, .12), (.52, .13, .11), (.68, .11, .09), (.88, .17, .11), (1.0, .10, .08), (1.03, .05, .05)], st, J, seg=16, fold=.10, nfold=7)
    rod((-.36, 0, .92), (.36, 0, .92), .05, st, J, r2=.05)
    ball(.105, st, J, (0, 0, 1.15), (1, 1, 1.15), seg=14)
    for z, r in ((.68, .118), (1.03, .075)): tube(ringpts(r, r * .85, z, n=16), .016, tie, J, closed=True)
    for s in (-.30, .30): tube([(s, .056 * math.cos(a), .92 + .056 * math.sin(a)) for a in (2 * pi * i / 12 for i in range(12))], .014, tie, J, closed=True)
    for k in range(26):   # loose straw at the hem and the hands
        a = 2 * pi * k / 26; c, d = math.cos(a), math.sin(a); m = mat(STRAW[k % 6], .95)
        rod((.14 * c, .11 * d, .46), (.19 * c, .15 * d, .33 + rnd.uniform(-.03, .03)), .014, m, J, r2=.008, seg=5)
        if k < 14: q = 1 if k % 2 else -1; rod((q * .33, .03 * c, .92 + .03 * d), (q * rnd.uniform(.44, .50), .07 * c, .92 + .07 * d), .013, m, J, r2=.008, seg=5)
    if armed:
        shield((.32, -.09, .84), .15, (84, 0, 8), J); rod((-.35, -.03, .80), (-.42, -.16, 1.30), .02, wood(3), J)


def palisade(a, b, h=.62, step=.105):
    """Sharpened stakes lashed to two rails, with stout end posts."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b - a).length; n = int(L / step)
    for k in range(1, n):
        p = a.lerp(b, k / n); q = h + rnd.uniform(-.04, .04); m = wood(rnd.choice((0, 1, 3)))
        rod(p, p + Vector((0, 0, q)), .045, m, seg=8); rod(p + Vector((0, 0, q)), p + Vector((0, 0, q + .13)), .045, mat('#dcb47a', .9), r2=.004, seg=8)
    nrm = Vector(((b - a).y, -(b - a).x, 0)).normalized()
    if nrm.x - nrm.y < 0: nrm = -nrm
    for z in (.2, .46): rod(a + nrm * .06 + Vector((0, 0, z)), b + nrm * .06 + Vector((0, 0, z)), .024, rope())
    for p in (a, b):
        rod(p, p + Vector((0, 0, h + .16)), .068, wood(2), seg=12); ball(.07, wood(3), None, p + Vector((0, 0, h + .17)), (1, 1, .6), seg=12)
        for z in (.2, .46, h + .06): tube([(p.x + .072 * math.cos(t), p.y + .072 * math.sin(t), z) for t in (2 * pi * i / 12 for i in range(12))], .018, rope(), closed=True)


def fence(a, b, h=.35, gap=.52, caps=True):
    """Low post and rail fence."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); n = max(1, round((b - a).length / gap))
    for k in range(n + 1):
        p = a.lerp(b, k / n); rod(p, p + Vector((0, 0, h + .10)), .046, wood(2), seg=8, r2=.042)
        if caps: ball(.05, wood(3), None, p + Vector((0, 0, h + .11)), (1, 1, .7), seg=10)
    for z in (.20, h): rod(a + Vector((0, 0, z)), b + Vector((0, 0, z)), .025, wood(1), seg=8)


def weave(w, h, loc, rot=0, cell=.075, parent=None):
    """Woven bamboo mat standing upright, facing local -Y, its lower middle at loc."""
    J = turned(loc, (0, 0, rot), parent); nx, nz = max(2, round(w / cell)), max(2, round(h / cell)); V, F, K = [], [], []; tone = [lin(c) for c in ('#d6ac60', '#b88d4a', '#8c632c')]
    for i in range(nx):
        for j in range(nz):
            x0, x1, z0, z1 = -w / 2 + w * i / nx, -w / 2 + w * (i + 1) / nx, h * j / nz, h * (j + 1) / nz; k = (i + j) % 2; i0 = len(V); g = rnd.uniform(.88, 1.1)
            y0, y1 = (-.02, 0) if k else (0, -.02)
            V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); K += [[c * g for c in tone[0 if k else 1]]] * 4
    mesh(V, F, mat('#ffffff', .9, vcol=True), J, cols=K, smooth=False); box(w, .02, h, (0, .02, h / 2), mat('#5b431f', 1), J)


def planks(w, h, J, n=5, t=.03, k0=0, straps=(.2, .8)):
    """Door leaf hung on its left edge."""
    for k in range(n): box(w / n * .94, t, h, (w / n * (k + .5), 0, h / 2), mat(['#a87242', '#95613a', '#b37d4a'][(k + k0) % 3], .8, noise=.2, scale=14, grain=(3, 3, .4)), J)
    for q in straps:
        box(w * .96, .03, .05, (w / 2, -.02, h * q), wood(2), J)
        for k in range(3): ball(.019, bronze(), J, (w * (.2 + .3 * k), -.04, h * q), seg=6)


def sack(x, y, z, rot=0, s=1., flat=True, tone=0):
    J = turned((x, y, z), (0, 0, rot)); m = mat(['#c39c66', '#b58c58', '#cda873'][tone % 3], .95, noise=.15, scale=10, bump=.5)
    if flat:
        loft([(0, .13, .08), (.04, .19, .12), (.09, .19, .12), (.125, .12, .07)], m, J, sq=3.2, seg=24, sub=4).scale = (s, s, s)
        for q in (-1, 1): rod((q * .185 * s, -.09 * s, .06 * s), (q * .185 * s, .09 * s, .06 * s), .016, mat('#a37d4c', .95), J, seg=6)
    else:
        loft([(0, .12, .11), (.06, .16, .15), (.18, .145, .135), (.28, .06, .06), (.31, .05, .05), (.36, .085, .08)], m, J, seg=20, sub=4, fold=.05, nfold=6).scale = (s, s, s)
        tube(ringpts(.058 * s, .058 * s, .30 * s, n=12), .016, wood(2), J, closed=True)


def basket(x, y, z, r=.16, h=.2, fill='#f0c75a', heap=.55):
    J = joint(None, (x, y, z)); loft([(0, r * .72, r * .72), (h * .5, r * .92, r * .92), (h, r, r)], mat('#b98543', .9, noise=.3, scale=18), J, sub=3)
    for q in (.15, .42, .7): tube(ringpts(r * (.76 + .24 * q), r * (.76 + .24 * q), h * q, n=18), .013, mat('#80561f', .9), J, closed=True)
    tube(ringpts(r, r, h, n=18), .022, mat('#d3a35a', .9), J, closed=True)
    if fill: ball(r * .93, mat(fill, .95, noise=.25, scale=30, bump=.8), J, (0, 0, h), (1, 1, heap), seg=16)


def logs(x, y, rows, L=.36, r=.055, ax='x'):
    """Stacked logs, cut ends facing +X (ax x) or -Y (ax y)."""
    for j, cnt in enumerate(rows):
        for k in range(cnt):
            o = (k + (rows[0] - cnt) * .5 - (rows[0] - 1) / 2) * r * 2.05; z = r + j * r * 1.76; e = rnd.uniform(-.03, .03)
            p, q = ((x - L / 2, y + o, z), (x + L / 2 + e, y + o, z)) if ax == 'x' else ((x + o, y + L / 2, z), (x + o, y - L / 2 - e, z))
            rod(p, q, r, wood(k + j)); d = Vector(q) + (Vector(q) - Vector(p)).normalized() * .003
            sc = (.2, 1, 1) if ax == 'x' else (1, .2, 1)
            ball(r * .84, mat('#dcb47a', .9), None, d, sc, seg=12); ball(r * .40, mat('#b98549', .9), None, d + (Vector(q) - Vector(p)).normalized() * .009, sc, seg=8)


def bow(x, z, L, J, y=0.):
    """Strung bow standing upright in a rack, belly to the left."""
    P = [(x + .12 * (1 - (2 * t - 1) ** 2), y, z + L * t) for t in (i / 14 for i in range(15))]
    tube(P, [.014 + .015 * math.sin(pi * i / 14) for i in range(15)], mat('#9a4a22', .6), J, seg=6); rod(P[0], P[-1], .007, mat('#cdb88e', .9), J, seg=5)
    rod(P[6], P[8], .03, mat('#e8cf94', .9), J, seg=8)


def arrow(tip, tail, J=None, r=.011):
    """Arrow stuck in something: shaft from tip to tail with white feathers."""
    a, b = Vector(tip), Vector(tail); d = (b - a).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); u = s.cross(d)
    rod(a, b, r, mat('#7a4d28', .8), J, seg=5); w = mat('#fbf6ea', .8)
    for v in (s, u): mesh([b - d * .14 + v * .008, b - d * .10 + v * .04, b + d * .01 + v * .045, b + d * .01 - v * .045, b - d * .10 - v * .04, b - d * .14 - v * .008], [(0, 1, 2, 3, 4, 5)], w, J, smooth=False)


def target(x, y, r=.38, h=.62, rot=0, hits=()):
    """Coiled straw disc on a tripod, facing -Y and leaning back a little."""
    J = turned((x, y, 0), (0, 0, rot))
    for s in (-1, 1): rod((s * r * .95, -.10, 0), (s * r * .35, .06, h + r * .9), .032, wood(1), J, r2=.026)
    rod((0, .45, 0), (0, .08, h + r * .7), .03, wood(), J)
    D = turned((0, 0, h), (78, 0, 0), J); s1, red = mat('#ecd49a', .95, noise=.18, scale=16), mat('#5b3a1e', .95, noise=.15, scale=16)
    loft([(-.07, r * .96, r * .96), (0, r, r), (.05, r * .97, r * .97)], mat('#d2a552', .95, noise=.3, scale=16), D, seg=30, sub=2)
    for q, m, z in ((.92, s1, .055), (.70, red, .064), (.47, s1, .073), (.24, red, .082)):
        tube(ringpts(r * q, r * q, z - .012, n=28), .022, m, D, closed=True); ball(r * q, m, D, (0, 0, z - .012), (1, 1, .03), seg=28)
    for k in range(10):
        a = 2 * pi * k / 10; rod((r * .93 * math.cos(a), r * .93 * math.sin(a), .072), (r * 1.01 * math.cos(a), r * 1.01 * math.sin(a), 0), .014, mat('#8a5a30', .9), D, seg=6)
    for px, py, dx, dy in hits: arrow((px * r, py * r, .05), (px * r + dx, py * r + dy, .42), D)


# ------------------------------------------------------------------ barracks
def barracks():
    earth(1.5, 1.5); X, Y, cy, Z0, Zw = 1.32, .62, .77, .14, 1.44; f = cy - Y
    loft([(0, X + .13, Y + .13), (.10, X + .11, Y + .11), (Z0, X + .08, Y + .08)], mat('#8d6b49', .95, noise=.25, scale=7, bump=.8), None, (0, cy, 0), sq=12, seg=64, sub=2)
    loft([(Z0 - .01, X, Y), (Zw, X - .02, Y - .02)], mud(), None, (0, cy, 0), sq=20, seg=80, sub=2)
    loft([(Z0, X + .012, Y + .012), (Z0 + .2, X + .006, Y + .006)], dado(), None, (0, cy, 0), sq=20, seg=80, sub=1)
    # heavy posts and beams
    xs = (-1.32, -.72, .08, .70, 1.32)
    def post(x, y):
        rod((x, y, 0), (x, y, Zw), .055, wood(), r2=.048, seg=12); loft([(0, .085, .085), (.10, .08, .08), (.12, .06, .06)], stone(1), None, (x, y, .02), sq=5, seg=16, sub=1)
        for z in (.42, 1.12): tube(ringpts(.058, .058, z, n=14, cx=x, cy=y), .016, rope(), closed=True)
    for x in xs: post(x, f - .06)
    for q in (.33, .67, 1): post(X + .05, f - .06 + q * 2 * (Y + .04))
    rod((-X - .16, f - .06, Zw - .03), (X + .16, f - .06, Zw - .03), .045, wood(2)); rod((X + .05, f - .2, Zw), (X + .05, cy + Y + .16, Zw), .045, wood(2))
    # double door, one leaf ajar
    dx = -.32; fy = f - .02; box(.58, .04, 1.12, (dx, fy, Z0 + .56), dark())
    for s in (-1, 1): box(.06, .1, 1.16, (dx + s * .29, fy - .02, Z0 + .57), wood(2))
    planks(.27, 1.08, turned((dx - .27, fy - .05, Z0), (0, 0, -66)), 4); planks(.27, 1.08, turned((dx, fy - .03, Z0)), 4)
    for k in range(3): box(.74 - .02 * k, .13, .06, (dx, f - .32 + k * .1, .03 + k * .05), stone(2 - k % 2))
    # barred windows and team shields hung between the posts
    for x in (-1.02, .52, 1.14):
        box(.15, .03, .30, (x, fy, Z0 + .68), dark())
        for z in (.52, .85): box(.23, .06, .035, (x, fy - .01, Z0 + z), wood())
        for q in (-.09, 0, .09): rod((x + q, fy - .025, Z0 + .53), (x + q, fy - .025, Z0 + .84), .012, wood(1), seg=6)
    for x in (.27, .89): shield((x, f - .05, Z0 + .68), .15)
    for y in (f + .24, f + 1.06):
        box(.03, .16, .28, (X, y, Z0 + .70), dark())
        for z in (.55, .86): box(.06, .24, .035, (X + .01, y, Z0 + z), wood())
        for q in (-.05, .05): rod((X + .03, y + q, Z0 + .56), (X + .03, y + q, Z0 + .85), .012, wood(1), seg=6)
    shield((X + .06, f + .65, Z0 + .68), .15, (0, 80, 0))
    # two-stage thatched roof with a timber clerestory between
    for k in range(17): x = -X - .1 + k * (2 * X + .2) / 16; rod((x, f, Zw + .06), (x, f - .22, Zw - .05), .022, wood(1), seg=6)
    for k in range(9): y = f - .05 + k * (2 * Y + .1) / 8; rod((X, y, Zw + .06), (X + .22, y, Zw - .05), .022, wood(1), seg=6)
    thatch(0, cy, (X + .22, Y + .24, Zw - .02), (.92, .24, Zw + .50))
    box(1.86, .54, .30, (0, cy, Zw + .52), mud())
    for k in range(8): box(.05, .05, .32, (-.93 + k * 1.86 / 7, cy - .27, Zw + .52), wood(2)); rod((-.93 + k * 1.86 / 7, cy - .27, Zw + .52), (-.93 + k * 1.86 / 7, cy - .42, Zw + .66), .024, wood())
    for y in (-.27, 0, .27): box(.05, .05, .32, (.93, cy + y, Zw + .52), wood(2)); rod((.93, cy + y, Zw + .52), (1.08, cy + y, Zw + .66), .024, wood())
    thatch(0, cy, (1.16, .50, Zw + .64), (.72, 0, Zw + 1.12)); ridge(0, cy, Zw + 1.14, .72)
    # the drill yard
    banner(-.72, -.22, 2.0); banner(.56, -.22, 2.0)
    palisade((-1.42, .0), (-1.42, -.62), .55); palisade((1.42, .0), (1.42, -.52), .55)
    spear_rack(-1.0, -1.0, 0, 6); dummy(.86, -.98, 15)
    # shield rail at the front
    J = turned((-.08, -1.26, 0))
    for s in (-1, 1): rod((s * .5, 0, 0), (s * .5, 0, .52), .045, wood(2), J); ball(.05, bronze(), J, (s * .5, 0, .55), seg=10)
    for z in (.12, .42): rod((-.5, 0, z), (.5, 0, z), .026, wood(1), J)
    for k in range(3): shield((-.31 + k * .31, -.06, .27), .15, (76, 0, 0), J)


# ------------------------------------------------------------------ archery yard
def archery():
    earth(1.5, 1.5, '#b07e4b')
    # tall mat screen behind the butts
    ys = 1.40
    for x in (-.62, .06, .74, 1.42):
        rod((x, ys, 0), (x, ys, 1.40), .055, wood(2), r2=.05, seg=12); ball(.065, bronze(), None, (x, ys, 1.42), (1, 1, .7), seg=12)
        for z in (.2, 1.22): tube(ringpts(.06, .06, z, n=14, cx=x, cy=ys), .018, rope(), closed=True)
    for x in (-.28, .40, 1.08): weave(.60, 1.12, (x, ys, .12))
    for z in (.11, 1.26): rod((-.66, ys - .02, z), (1.46, ys - .02, z), .034, wood())
    target(-.26, 1.02, .37, .62, 0, ((.1, .05, -.10, .06), (-.45, .2, -.16, .02), (.4, -.35, .02, .05)))
    target(.46, 1.02, .37, .62, 0, ((-.05, 0, -.10, .02), (.3, .5, .02, .10)))
    target(1.16, 1.02, .32, .54, 0, ((0, .1, -.12, .05), (-.3, -.3, -.12, 0), (.35, .1, .0, .08)))
    # thatched shelter along the left side, open to the yard
    cx, cy, X, Y, Z0, Zw = -1.05, .10, .36, 1.0, .10, 1.22
    loft([(0, X + .10, Y + .10), (Z0, X + .06, Y + .06)], mat('#8d6b49', .95, noise=.25, scale=7, bump=.8), None, (cx, cy, 0), sq=12, seg=64, sub=2)
    box(.06, 2 * Y, Zw - Z0, (cx - X + .06, cy, (Zw + Z0) / 2), mud()); box(.07, 2 * Y, .18, (cx - X + .065, cy, Z0 + .09), dado())
    box(.34, .06, Zw - Z0, (cx - .17, cy - Y + .03, (Zw + Z0) / 2), mud()); box(.35, .07, .18, (cx - .17, cy - Y + .03, Z0 + .09), dado())
    for y in (-1, -.34, .33, 1):
        rod((cx + X, cy + y * Y, Z0), (cx + X, cy + y * Y, Zw), .05, wood(), r2=.044, seg=12); loft([(0, .08, .08), (.08, .075, .075)], stone(1), None, (cx + X, cy + y * Y, Z0 - .01), sq=5, seg=16, sub=1)
        for z in (.36, 1.02): tube(ringpts(.054, .054, z, n=14, cx=cx + X, cy=cy + y * Y), .016, rope(), closed=True)
    rod((cx - X, cy - Y, 0), (cx - X, cy - Y, Zw), .05, wood()); rod((cx, cy - Y - .02, Z0), (cx, cy - Y - .02, Zw), .04, wood(1))
    rod((cx + X, cy - Y - .16, Zw), (cx + X, cy + Y + .16, Zw), .042, wood(2)); rod((cx - X - .1, cy - Y, Zw), (cx + X + .14, cy - Y, Zw), .042, wood(2))
    for y in (-.42, .42):   # benches
        box(.18, .56, .04, (cx + .12, cy + y, Z0 + .30), wood(3))
        for q in (-.22, .22): box(.14, .05, .28, (cx + .12, cy + y + q, Z0 + .14), wood())
    for k in range(4): bow_y = cy - .7 + k * .46; shield((cx - X + .12, bow_y, .82), .13, (0, 82, 0))
    thatch(cx, cy, (X + .2, Y + .2, Zw), (0, .72, Zw + .66)); ridge(cx, cy, Zw + .68, .72, 'y')
    # bow rack and arrow baskets on the right
    J = turned((.94, -.66, 0), (0, 0, 45))   # square to the viewer, so the bows read
    for q in (-1, 1): rod((q * .42, 0, 0), (q * .42, 0, .88), .042, wood(2), J, r2=.036, seg=8); rod((q * .42, .26, 0), (q * .42, .02, .6), .024, wood(), J)
    for z in (.26, .80): rod((-.46, -.04, z), (.46, -.04, z), .03, wood(1), J)
    for k in range(4): bow(-.35 + k * .20, .10, 1.14, J, -.10)
    for x, y in ((.34, -.84), (1.22, .06)):
        basket(x, y, 0, .115, .30, None); ball(.10, dark(), None, (x, y, .29), (1, 1, .1), seg=12)
        for k in range(9): a = k * 2.4; q = .025 * math.sqrt(k); arrow((x + q * math.cos(a), y + q * math.sin(a), .1), (x + 1.9 * q * math.cos(a), y + 1.9 * q * math.sin(a), .56 + rnd.uniform(-.04, .05)))
    # low fence round the near sides with a gate, team banners beside it
    fence((-1.42, -1.0), (-1.42, -1.42), gap=.42); fence((-1.42, -1.42), (-.30, -1.42)); fence((.46, -1.42), (1.42, -1.42)); fence((1.42, -1.42), (1.42, 1.32))
    banner(-.24, -1.36, 1.65, .4, .76); banner(.42, -1.36, 1.65, .4, .76)


# ------------------------------------------------------------------ storehouse
def storehouse():
    earth(1.0, 1.0); F, H = .46, 1.02; X, y0, y1, yv = .80, -.22, .84, -.62; Zw = F + H; cx = -.06; cy = (y0 + y1) / 2; Y = (y1 - y0) / 2
    # posts with flat stone rat guards
    for x in (-.74, -.02, .68):
        for y in (yv + .06, .1, .78):
            rod((cx + x, y, 0), (cx + x, y, F), .07, wood(2), r2=.055, seg=12); loft([(0, .10, .10), (.03, .15, .15), (.07, .09, .09)], mat('#8f7c62', .9, noise=.2, scale=10), None, (cx + x, y, .24), sub=2, seg=18)
    mesh([(cx - .7, yv + .2, .02), (cx + .66, yv + .2, .02), (cx + .66, .7, .02), (cx - .7, .7, .02)], [(0, 1, 2, 3)], mat('#6b4a2c', 1), smooth=False)
    # floor: beams and planks
    for y in (yv + .06, .1, .78): rod((cx - X - .1, y, F - .02), (cx + X + .1, y, F - .02), .045, wood(2))
    n = 14
    for k in range(n): w = (2 * X + .08) / n; box(w * .93, y1 - yv + .06, .05, (cx - X - .04 + w * (k + .5), (y1 + yv) / 2, F + .045), wood([0, 1, 3][k % 3]))
    F += .07
    # timber frame with woven walls
    box(2 * X - .06, 2 * Y - .06, H, (cx, cy, F + H / 2 - .04), mat('#5b431f', 1)); xs = (-.80, -.44, .12, .46, .80); f = y0 - .02
    for x in xs: rod((cx + x, f, F), (cx + x, f, Zw), .05, wood(), r2=.045, seg=10)
    for y in (y0 + Y, y1): rod((cx + X + .02, y, F), (cx + X + .02, y, Zw), .05, wood(), r2=.045, seg=10)
    for z in (F + .05, Zw - .06): box(2 * X + .06, .06, .07, (cx, f - .01, z), wood(2)); box(.06, 2 * Y + .06, .07, (cx + X + .02, cy, z), wood(2))
    for a, b in ((-.80, -.44), (.12, .46), (.46, .80)): weave(b - a - .06, H - .16, (cx + (a + b) / 2, y0 + .01, F + .07))
    for y in (y0 + Y / 2, y0 + 1.5 * Y): weave(Y - .06, H - .16, (cx + X - .01, y, F + .07), 90)
    # door, one leaf ajar on a dark store
    dx = cx - .16; box(.46, .05, .94, (dx, y0 - .01, F + .47), dark()); box(.56, .09, .06, (dx, f - .03, F + .96), wood(2))
    planks(.23, .92, turned((dx - .23, f - .04, F + .01), (0, 0, -70)), 4); planks(.23, .92, turned((dx, f - .03, F + .01)), 4)
    # veranda rail and ladder
    for a, b in ((-.82, -.42), (.12, .84)):   # open in front of the sacks
        for x in ((a, b) if b - a < .5 else (a, b)): rod((cx + x, yv, F), (cx + x, yv, F + .32), .034, wood(2), seg=8)
        for z in (.28,)[:b < 0]: rod((cx + a, yv, F + z), (cx + b, yv, F + z), .022, wood(1), seg=8)
    rod((cx + .84, yv, F + .28), (cx + .84, f, F + .28), .022, wood(1))
    for s in (-1, 1): rod((dx + s * .17, -1.0, 0), (dx + s * .17, yv + .02, F + .24), .032, wood(3))
    for k in range(5): t = .12 + k * .15; y = -1.0 + (yv + .02 + 1.0) * t; rod((dx - .19, y, (F + .24) * t), (dx + .19, y, (F + .24) * t), .024, wood(1))
    # stores on the veranda
    for x, y, z, r in ((.62, -.44, 0, 6), (.27, -.46, 0, -8), (.45, -.44, .125, 3)): sack(cx + x, y, F + z, r, .95, tone=int(z * 9))
    sack(cx - .64, -.42, F, 0, .85, False)
    # stores on the ground: logs, baskets, a fat sack
    logs(.80, .40, (6, 5, 4), .40); basket(.62, -.80, 0, .16, .19); basket(.90, -.62, 0, .12, .15, '#93a04c', .5); sack(.36, -.84, 0, 20, .9, False, 2); logs(-.74, -.80, (3, 2), .34, .05, 'y')
    # roof in three stepped layers, bound at each step
    for k in range(11): x = cx - X - .06 + k * (2 * X + .12) / 10; rod((x, y0, Zw + .05), (x, y0 - .24, Zw - .05), .02, wood(1), seg=6)
    for k in range(7): y = y0 - .03 + k * (2 * Y + .06) / 6; rod((cx + X, y, Zw + .05), (cx + X + .22, y, Zw - .05), .02, wood(1), seg=6)
    B = ((X + .22, Y + .26, Zw), (.40, 0, Zw + .86)); at_ = lambda q: tuple(p + (r - p) * q for p, r in zip(*B))
    for a, b in ((0, .40), (.34, .74), (.68, 1)):
        lo, hi = at_(a), at_(b); d = .10 * (a > 0); thatch(cx, cy, (lo[0], lo[1], lo[2] + d), (hi[0], hi[1], hi[2] + (.02 if b < 1 else 0)), sag=.03)
    ridge(cx, cy, Zw + .87, .40, ties=5)
    banner(cx - .66, yv - .08, 1.78, .44, .80)


run({'barracks': dict(fn=barracks, size=3, up=200), 'range': dict(fn=archery, size=3, up=180), 'storehouse': dict(fn=storehouse, size=2, up=180)})
