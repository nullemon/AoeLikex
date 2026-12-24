"""Pixel-style barracks, archery yard and storehouse. See kit.py for how to run."""
from kit import *
from mathutils import noise as mn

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


def nz(x, y, z=0.): return mn.noise(Vector((x + 7.3, y + 3.1, z + 1.7)))
def step(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


OLD, MID, NEW = lin('#7d6238'), lin('#cfa552'), lin('#f0d78f')


def straw(at, courses=6, layer=.05, gap=.0145, seed=0., eave=True, fresh=0., wide=1.):
    """Combed thatch over any roof surface. at(q, t) gives a point: q runs from eaves 0 to top 1, t from 0 to 1 anticlockwise seen from above.
    Fine straws in thick courses; tufts of neighbouring straws share length and colour, and rain and sun leave broad patches."""
    n = 60; V, F, C = [], [], []
    P = [at(i / 10, k / n) - Vector((0, 0, .02)) for i in range(11) for k in range(n + 1)]
    mesh(P, [(i * (n + 1) + k, i * (n + 1) + k + 1, i * (n + 1) + k + n + 2, i * (n + 1) + k + n + 1) for i in range(10) for k in range(n)], mat('#4a361a', 1), smooth=False)
    for ci in range(-2 if eave else 0, courses):      # two extra layers make the thick cut edge at the eaves
        c0 = max(ci, 0); q0, q1 = c0 / courses, min(1, (c0 + 1.7) / courses); low = min(ci, 0)
        ln = sum((at(q0, (k + 1) / n) - at(q0, k / n)).length for k in range(n)); nb = max(5, int(ln / gap))
        for k in range(nb + 1):
            t = min(1, max(0, (k + rnd.uniform(-.45, .45)) / nb)); lo, hi = at(q0, t), at(q1, t); e = min(t, .995)
            side = (at(q0, e + .005) - at(q0, max(0, e - .005))).normalized(); dn = (lo - hi).normalized(); nrm = side.cross(-dn).normalized()
            tuft = nz(ln * t * 7, ci * 5.3, seed); old = nz(lo.x * 1.3 + ln * t * .4, lo.z * 1.6 + seed, lo.y * 1.3) * 1.8 + tuft * .7 + fresh
            lo = lo + dn * (.030 + .055 * tuft + rnd.uniform(-.014, .036) + (.02 if ci <= 0 else 0) + low * -.012)
            w = side * rnd.uniform(.007, .0125) * wide; up = nrm * (layer * (1 + .5 * low) + rnd.uniform(-.006, .008) + .018 * tuft); i0 = len(V)
            V += [lo - w + up * .8, lo + up * 1.15, lo + w + up * .8, hi - w + up * .12, hi + up * .3, hi + w + up * .12, lo - dn * .02 - w + up * .1, lo - dn * .02 + w + up * .1]
            F += [(i0, i0 + 1, i0 + 4, i0 + 3), (i0 + 1, i0 + 2, i0 + 5, i0 + 4), (i0, i0 + 6, i0 + 7, i0 + 2, i0 + 1)]
            q = min(1, max(-1, old)); g = rnd.uniform(.86, 1.12) * (.62, .80, 1)[low + 2]; c = mixed(MID, NEW if q > 0 else OLD, abs(q)); c = [x * g for x in c]
            C += [[x * 1.06 for x in c]] * 3 + [[x * .55 for x in c]] * 3 + [[x * .42 for x in c]] * 2
    return mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)


def hip(cx, cy, ex, ey, z0, rx, ry, z1, bulge=.05, droop=.10, hump=.05, rr=.16):
    """Curved Indian hut roof: rounded corners, eaves bowed down at the corners, ridge highest in the middle."""
    E = []
    for sx, sy, a0 in ((-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90)):
        for k in range(9): a = R(a0 + 90 * k / 8); E.append(Vector((sx * (ex - rr) + rr * math.cos(a), sy * (ey - rr) + rr * math.sin(a), 0)))
    E.append(E[0]); d = [0]
    for p, q in zip(E, E[1:]): d.append(d[-1] + (q - p).length)
    d = [x / d[-1] for x in d]
    def at(q, t):
        t = min(1, max(0, t)); i = next((i for i in range(len(d) - 2) if d[i + 1] >= t), len(d) - 2); p = E[i].lerp(E[i + 1], (t - d[i]) / max(1e-6, d[i + 1] - d[i]))
        u, v = p.x / ex, p.y / ey; tx, ty = rx * u, ry * v; r = (u * u if rx > ry else v * v)
        return Vector((cx + p.x + (tx - p.x) * q, cy + p.y + (ty - p.y) * q, z0 + (z1 - z0) * (q + bulge * math.sin(pi * q)) - droop * u * u * v * v * (1 - q) + hump * (1 - r) * q))
    return at


BAMB = lambda: mat('#a98445', .8, noise=.25, scale=16)


def batten(at, q, out=.075, m=None, every=.17, r=.016, t0=0., t1=1.):
    """Split bamboo laid across the straw and stitched down with dark cord."""
    n = 60; P = [at(q, t0 + (t1 - t0) * k / n) for k in range(n + 1)]; T = []
    for k, p in enumerate(P):
        s = (P[min(n, k + 1)] - P[max(0, k - 1)]).normalized(); up = (at(min(1, q + .02), t0 + (t1 - t0) * k / n) - p).normalized(); T.append((p + s.cross(up).normalized() * out, up))
    tube([a for a, _ in T], r, m or BAMB(), seg=6); acc = 0
    for k in range(1, n):
        acc += (P[k] - P[k - 1]).length
        if acc > every: acc = 0; a, u = T[k]; o = (a - P[k]).normalized() * .012; rod(a - u * .036 + o, a + u * .036 + o, .013, mat('#4e3118', .9), seg=5)


def crest(P, r=.055, ties=7, pots=(0, .5, 1)):
    """Straw roll along the ridge line P, bound with cord, with fired clay pots on top to keep the rain out."""
    n = len(P) - 1; tube(P, r, mat('#b8934e', .95, noise=.4, scale=22, grain=(.5, 3, 3)), seg=10); d = (P[-1] - P[0]).normalized(); s = d.cross(Vector((0, 0, 1)))
    for k in range(ties):
        f = (.04 + .92 * k / (ties - 1)) * n; i = min(n - 1, int(f)); c = P[i].lerp(P[i + 1], f - i); tube([c + (s * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)) * r * 1.08 for a in (2 * pi * j / 12 for j in range(12))], .013, mat('#4e3118', .9), closed=True)
    for f in pots:
        c = P[min(n, round(f * n))] + d * (.05 if f == 0 else -.05 if f == 1 else 0)
        loft([(0, .05, .05), (.03, .075, .075), (.09, .085, .085), (.14, .045, .045), (.165, .055, .055), (.19, .03, .03), (.25, .008, .008)], mat('#a04a27', .75, noise=.15), None, c + Vector((0, 0, r * .6)), seg=14, sub=3)


def wall(a, b, z0, z1, dado=.2, seed=0., bare=.30, gap=.021, tone='#e9d2a2'):
    """Hand-smoothed mud plaster from a to b (outside on the right-hand side): damp foot, streaks under the eaves, hair cracks, and places where the coat has dropped off the mud brick."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b - a).length; d = (b - a) / L; out = Vector((d.y, -d.x, 0)); n, m = int(L / gap), int((z1 - z0) / gap); V, K = [], []
    base, damp, dirt, red = lin(tone), lin('#a07c50'), lin('#c2a06c'), lin('#a95c38'); br = [lin(c) for c in ('#b08250', '#a07344', '#bd9260', '#94683c')]
    for j in range(m + 1):
        for i in range(n + 1):
            s, h = L * i / n, (z1 - z0) * j / m; x = s + seed * 3.7; o = .008 * nz(x * 3, h * 3); w = nz(x * 1.4, h * 1.8, 2)
            c = mixed(base, dirt, min(1, max(0, .22 + w * 1.1)))
            if dado and h < dado + .012 * nz(x * 5, 1): c = mixed(red, dirt, step(.05, .5, nz(x * 5, h * 5, 4)) * .8)
            c = mixed(c, damp, .75 * step(.20 + .16 * nz(x * 3.2, 5), .02, h)); c = mixed(c, dirt, .7 * step(.1, .5, nz(x * 8, h * .8, 9)) * step(.4, 1, h / (z1 - z0)))
            f = nz(x * 1.9, h * 2.6, 11) + .25 * nz(x * 8, h * 8, 3)
            if f > bare:      # fallen plaster: the brick shows, with a dark broken edge above it
                r = int(h / .075); u = (s / .17 + .5 * (r % 2)) % 1; v = (h / .075) % 1; c = br[(int(s / .17 + .5 * (r % 2)) * 7 + r * 3) % 4]; o -= .011
                if u < .13 or v < .24: c = [q * .55 for q in c]
                if f < bare + .05: c = [q * .6 for q in c]
            elif abs(nz(x * 2.6, h * 2.2, 21)) < .011 and nz(x * 1.3, h, 31) > .02: c = [q * .62 for q in c]
            V.append(a + d * s + Vector((0, 0, z0 + h)) + out * o); K.append(c)
    mesh(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mat('#ffffff', .95, vcol=True), cols=K)


def pillar(x, y, z0, z1, r=.05, arms='x', foot=True):
    """Squared timber post: stone foot, eight-sided shaft with a carved band, and a bracket spreading under the beam."""
    m, m2, h = wood(), wood(3), z1 - z0
    if foot: loft([(-.02, r * 1.9, r * 1.9), (.05, r * 1.8, r * 1.8), (.075, r * 1.3, r * 1.3)], stone(1), None, (x, y, z0), sq=5, seg=16, sub=1)
    box(r * 2.3, r * 2.3, .16, (x, y, z0 + .13), m2); rod((x, y, z0 + .2), (x, y, z1), r, m, seg=8, r2=r * .88)
    for q in (.60, .66): box(r * 2.25, r * 2.25, .025, (x, y, z0 + h * q), m2)
    box(r * 2.4, r * 2.4, .05, (x, y, z1 - .13), m2); l = r * 5.6
    s = lambda a, b, c: (a, b, c) if arms == 'x' else (b, a, c)
    box(*s(l * .62, r * 1.7, .045), (x, y, z1 - .085), m); box(*s(l, r * 1.7, .045), (x, y, z1 - .04), m2)


def jar(x, y, s=1., col='#a9502b'):
    """Fired clay storage jar with a painted white line."""
    loft([(0, .07, .07), (.07, .13, .13), (.17, .135, .135), (.24, .07, .07), (.265, .065, .065), (.29, .085, .085)], mat(col, .7, noise=.15), None, (x, y, .01), seg=18, sub=4).scale = (s, s, s)
    ball(.06 * s, dark(), None, (x, y, .01 + .285 * s), (1, 1, .2), seg=12); tube(ringpts(.137 * s, .137 * s, .01 + .15 * s, n=18, cx=x, cy=y), .010, mat('#f0e2c4', .9), closed=True)


def wisps(pts, n=5, spread=.12):
    """A little fallen straw on the ground."""
    for x, y in pts:
        for k in range(n):
            a = rnd.uniform(0, 3.1); p, q = x + rnd.gauss(0, spread), y + rnd.gauss(0, spread); l = rnd.uniform(.03, .07); rod((p - l * math.cos(a), q - l * math.sin(a), .02), (p + l * math.cos(a), q + l * math.sin(a), .022), .008, mat(rnd.choice(['#d9ba70', '#c4a052']), .95), seg=4)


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
    J = turned(loc, (0, 0, rot), parent); nx, nz = max(2, round(w / cell)), max(2, round(h / cell)); V, F, K = [], [], []; tone = [lin(c) for c in ('#c9a262', '#b08748', '#8c632c')]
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
ARCH = spline([(.92, -.04), (.83, .13), (.79, .34), (.70, .58), (.50, .80), (.24, .95), (0, 1.08)], 6)     # half section of the vaulted roof


def vault(q):
    f = min(1, max(0, q)) * (len(ARCH) - 1); i = min(len(ARCH) - 2, int(f)); return ARCH[i] + (ARCH[i + 1] - ARCH[i]) * (f - i)


def barracks():
    """Long timber hall with a vaulted straw roof and a horseshoe-arched gable, as carved on the oldest Indian reliefs."""
    earth(1.5, 1.5); x0, x1, cy, Y, Z0, Zw = -1.30, 1.00, .76, .60, .14, 1.34; cx = (x0 + x1) / 2; X = (x1 - x0) / 2; f = cy - Y
    loft([(0, X + .20, Y + .25), (.10, X + .18, Y + .23), (Z0, X + .15, Y + .20)], mat('#8d6b49', .95, noise=.3, scale=7, bump=.8), None, (cx, cy, 0), sq=14, seg=64, sub=2)
    box(2 * X - .04, 2 * Y - .04, Zw, (cx, cy, Zw / 2), mud()); wall((x0, f), (x1, f), Z0, Zw, seed=1); wall((x1, f), (x1, cy + Y), Z0, Zw, seed=6, bare=.36, tone='#f0cd90')
    # long side: posts with brackets under the eaves beam, barred windows, shields
    yp = f - .15; xs = [x0 + .02 + k * (2 * X + .04) / 4 for k in range(5)]
    for x in xs: pillar(x, yp, Z0, Zw + .02)
    rod((x0 - .14, yp, Zw + .05), (x1 + .20, yp, Zw + .05), .05, wood(2))
    for k in range(15): x = x0 + .02 + k * 2 * X / 14; rod((x, f, Zw + .10), (x, yp - .12, Zw + .02), .022, wood(1), seg=6)
    for k in range(4):
        x = (xs[k] + xs[k + 1]) / 2
        if k % 2 == 0:
            box(.26, .04, .34, (x, f, Z0 + .66), dark())
            for s in (-1, 1): box(.045, .08, .42, (x + s * .15, f - .01, Z0 + .66), wood(2)); box(.40, .09, .045, (x, f - .015, Z0 + .66 + s * .19), wood(3))
            for q in (-.075, 0, .075): rod((x + q, f - .035, Z0 + .5), (x + q, f - .035, Z0 + .82), .014, wood(1), seg=6)
        else: shield((x, f - .06, Z0 + .66), .18)
    # gable end: door under a lintel, plank front, horseshoe window, timbered gable
    g = x1; box(.06, .50, 1.0, (g, cy, Z0 + .5), dark())
    for s in (-1, 1): box(.12, .075, 1.06, (g + .02, cy + s * .285, Z0 + .53), wood(2)); pillar(g + .10, cy + s * (Y - .02), Z0, Zw + .02, .05, 'y')
    box(.14, .78, .075, (g + .03, cy, Z0 + 1.06), wood(3)); J = turned((g + .05, cy + .24, Z0), (0, 0, -34)); planks(.25, .98, J, 3); planks(.24, .98, turned((g + .04, cy - .245, Z0), (0, 0, 90)), 3)
    box(.13, 2 * Y + .24, .09, (g + .06, cy, Zw + .04), wood(2))
    for k in range(3): box(.12, .62 - .03 * k, .06, (g + .38 - k * .10, cy, .02 + k * .045), stone(2 - k % 2))
    B = [(vault(q / 24)[0] * .90, vault(q / 24)[1] * .93) for q in range(25)]; prof = [(-y, z) for y, z in B] + [(y, z) for y, z in B[::-1][1:]]; gz = Zw + .07; n = len(prof)
    V, F, K = [], [], []     # upright boards filling the arch
    for k in range(14):
        y = -.72 + k * 1.44 / 14; c = [q * (.94 + .1 * (k % 2)) for q in lin('#edca8c')]; i0 = len(V); hh = [np.interp(-abs(y + d), [-p[0] for p in B[6:]], [p[1] for p in B[6:]]) for d in (.006, 1.44 / 14 - .006)]
        V += [(g + .01, cy + y + .006, gz), (g + .01, cy + y + 1.44 / 14 - .006, gz), (g + .01, cy + y + 1.44 / 14 - .006, gz + hh[1]), (g + .01, cy + y + .006, gz + hh[0])]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); K += [c] * 4
    mesh(V, F, mat('#ffffff', .9, vcol=True, noise=.25, scale=12), cols=K, smooth=False); mesh([(g - .02, cy + y, gz + z) for y, z in prof], [tuple(range(n))], dark(), smooth=False)
    c0 = gz + .33; hs = lambda r, o: [(g + o, cy + r * math.cos(a) * (1.02), c0 + r * math.sin(a) * (1 + .22 * max(0, math.sin(a)) ** 8)) for a in (R(-48 + k * 276 / 26) for k in range(27))]
    mesh(hs(.27, .025), [tuple(range(27))], dark(), smooth=False); tube(hs(.29, .05), .042, mat('#a8703e', .8, noise=.2), seg=6)
    for q in (-.16, -.055, .055, .16): rod((g + .04, cy + q, c0 - .18), (g + .04, cy + q, c0 + math.sqrt(.27 ** 2 - q * q)), .014, wood(3), seg=5)
    for q in (-.06, .08): rod((g + .045, cy - .25, c0 + q), (g + .045, cy + .25, c0 + q), .014, wood(3), seg=5)
    # arched bargeboard with pegs along it
    lx = x1 + .26; V, F = [], []
    for o in (-.03, .03):
        for r in (1.0, .86):
            V += [(lx + o, cy + y * r, gz - .06 + z * (r if z > 0 else 1) + (.0)) for y, z in prof]
    for k in range(n - 1): F += [(2 * n + k, 3 * n + k, 3 * n + k + 1, 2 * n + k + 1), (3 * n + k, n + k, n + k + 1, 3 * n + k + 1), (2 * n + k, 2 * n + k + 1, k + 1, k)]
    mesh(V, F, mat('#a06a3a', .8, noise=.3, scale=12), smooth=False)
    for k in range(3, n - 3, 4): y, z = prof[k]; ball(.022, mat('#e2bd78', .8), None, (lx + .035, cy + y * .93, gz - .06 + z * .93), (.5, 1, 1), seg=8)
    for s in (-1, 1): tube([(lx, cy + s * (B[0][0] * .93 + .10 * (1 - math.cos(a)) * .5 + .01), gz - .07 - .05 * math.sin(a)) for a in (R(k * 30) for k in range(7))], .032, wood(3), seg=6)
    # the vaulted roof
    a0, a1 = x0 - .18, x1 + .32; hump = lambda x: .06 * (1 - (2 * (x - a0) / (a1 - a0) - 1) ** 2)
    def at(sg):
        def p(q, t): y, z = vault(q); x = a0 + (a1 - a0) * (t if sg < 0 else 1 - t); return Vector((x, cy + sg * (y + .02), Zw + .04 + z + hump(x) * q))
        return p
    S, N = at(-1), at(1); straw(S, 8, seed=2); straw(N, 5, gap=.04, wide=2.6)
    top = lambda q, t, S=S: S(.80 + .2 * q, t); straw(top, 1, .085, seed=8, eave=False, fresh=.25); straw(lambda q, t: N(.84 + .16 * q, t), 1, .085, gap=.02, eave=False, fresh=.25)
    for q in (.36, .84): batten(S, q, .075 if q < .5 else .115)
    for x in (a0, a1 - .01): tube([(x, cy + y * 1.02, Zw + .09 + z + (.02 if z > .5 else 0)) for y, z in [(-v[0], v[1]) for v in ARCH] + [(v[0], v[1]) for v in ARCH[::-1][1:]]], .062, mat('#c39d55', .95, noise=.45, scale=20, bump=.6), seg=8)
    for k in range(4, 70, 6):
        w = ([(-v[0], v[1]) for v in ARCH] + [(v[0], v[1]) for v in ARCH[::-1][1:]]); y, z = w[min(len(w) - 1, k)]; y2, z2 = w[min(len(w) - 1, k + 1)]; d = Vector((0, y2 - y, z2 - z)).normalized() if (y2, z2) != (y, z) else None
        if d is None: continue
        o = d.cross(Vector((1, 0, 0))); tube([Vector((a1 - .01, cy + y * 1.02, Zw + .09 + z + (.02 if z > .5 else 0))) + (o * math.cos(a) + Vector((1, 0, 0)) * math.sin(a)) * .067 for a in (2 * pi * i / 12 for i in range(12))], .012, mat('#4e3118', .9), closed=True)
    crest([Vector((a0 + (a1 - a0) * k / 16, cy, Zw + 1.20 + hump(a0 + (a1 - a0) * k / 16))) for k in range(17)], .06, 9, (0, .25, .5, .75, 1))
    # the drill yard
    banner(-1.02, -.24, 1.95); banner(.72, -.24, 1.95)
    palisade((-1.42, -.10), (-1.42, -.80), .55)
    spear_rack(-.86, -.98, 0, 6); dummy(.84, -.96, 15)
    J = turned((-.02, -1.26, 0))
    for s in (-1, 1): rod((s * .5, 0, 0), (s * .5, 0, .52), .045, wood(2), J); ball(.05, bronze(), J, (s * .5, 0, .55), seg=10)
    for z in (.12, .42): rod((-.5, 0, z), (.5, 0, z), .026, wood(1), J)
    for k in range(3): shield((-.31 + k * .31, -.06, .27), .15, (76, 0, 0), J)
    wisps([(.84, -.98), (.7, -1.15), (-.4, -.6)])


# ------------------------------------------------------------------ archery yard
def archery():
    earth(1.5, 1.5, '#b07e4b')
    # mud brick wall behind the butts, capped with straw to keep the rain off
    wx0, wx1, ys, wt, wh = -.56, 1.42, 1.32, .10, 1.24
    box(wx1 - wx0 - .04, 2 * wt - .04, wh, ((wx0 + wx1) / 2, ys + wt, wh / 2), mud()); wall((wx0, ys), (wx1, ys), 0, wh, 0, 3, -9); wall((wx1, ys), (wx1, ys + 2 * wt), 0, wh, 0, 5, -9)
    for k in range(11): x = wx0 + .08 + k * (wx1 - wx0 - .16) / 10; rod((x, ys - .11, wh + .0), (x, ys + .1, wh + .05), .02, wood(1), seg=6)
    cap = lambda sg: lambda q, t: Vector((wx0 - .04 + (wx1 - wx0 + .08) * (t if sg < 0 else 1 - t), ys + wt + sg * (.17 * (1 - q) + .01), wh + .03 + .15 * (q + .15 * math.sin(pi * q))))
    straw(cap(-1), 2, .035, seed=4); straw(cap(1), 2, .04, gap=.04, wide=2.6); crest([Vector((wx0 - .05 + (wx1 - wx0 + .06) * k / 12, ys + wt, wh + .215)) for k in range(13)], .045, 11, ())
    mesh([(wx1 + .035, ys + wt + y, wh + z) for y, z in ((-.17, .02), (.17, .02), (.10, .13), (0, .20), (-.10, .13))], [(0, 1, 2, 3, 4)], mat('#b08c4c', .95, noise=.4, scale=20), smooth=False)     # straw packed into the open end
    target(-.24, .98, .37, .62, 0, ((.1, .05, -.10, .06), (-.45, .2, -.16, .02), (.4, -.35, .02, .05)))
    target(.48, .98, .37, .62, 0, ((-.05, 0, -.10, .02), (.3, .5, .02, .10)))
    target(1.14, .98, .32, .54, 0, ((0, .1, -.12, .05), (-.3, -.3, -.12, 0), (.35, .1, .0, .08)))
    # thatched shelter along the left side, open to the yard
    cx, cy, X, Y, Z0, Zw = -1.05, .10, .36, 1.0, .10, 1.22
    loft([(0, X + .10, Y + .10), (Z0, X + .06, Y + .06)], mat('#8d6b49', .95, noise=.25, scale=7, bump=.8), None, (cx, cy, 0), sq=12, seg=64, sub=2)
    box(.06, 2 * Y, Zw - Z0, (cx - X + .06, cy, (Zw + Z0) / 2), mud()); wall((cx - X + .095, cy - Y), (cx - X + .095, cy + Y), Z0, Zw, .18, 2)
    box(.36, .05, Zw - Z0, (cx - .17, cy - Y + .04, (Zw + Z0) / 2), mud()); wall((cx - X, cy - Y), (cx + .02, cy - Y), Z0, Zw, .18, 4.4, .2)
    for y in (-1, -.34, .33, 1):
        pillar(cx + X, cy + y * Y, Z0, Zw + .02, .048, 'y')
    rod((cx - X, cy - Y, 0), (cx - X, cy - Y, Zw), .05, wood()); rod((cx, cy - Y - .02, Z0), (cx, cy - Y - .02, Zw), .04, wood(1))
    rod((cx + X, cy - Y - .16, Zw), (cx + X, cy + Y + .16, Zw), .042, wood(2)); rod((cx - X - .1, cy - Y, Zw), (cx + X + .14, cy - Y, Zw), .042, wood(2))
    for y in (-.42, .42):   # benches
        box(.18, .56, .04, (cx + .12, cy + y, Z0 + .30), wood(3))
        for q in (-.22, .22): box(.14, .05, .28, (cx + .12, cy + y + q, Z0 + .14), wood())
    for k in range(4): bow_y = cy - .7 + k * .46; shield((cx - X + .12, bow_y, .82), .13, (0, 82, 0))
    for k in range(11): y = cy - Y + k * 2 * Y / 10; rod((cx, y, Zw + .16), (cx + X + .17, y, Zw + .01), .02, wood(1), seg=6)
    at = hip(cx, cy, X + .24, Y + .24, Zw + .05, .03, .74, Zw + .74); straw(at, 6, seed=3)
    straw(lambda q, t: at(.80 + .2 * q, t), 1, .085, seed=8, eave=False, fresh=.25); batten(at, .80, .115); batten(at, .30)
    crest([Vector((cx, cy + .80 * (k / 7 - 1), Zw + .78 + .05 * (1 - (k / 7 - 1) ** 2))) for k in range(15)], .055, 7)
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
    wall((cx + X - .005, y0), (cx + X - .005, y1), F, Zw, 0, 5.1, .10, tone='#f0c988')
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
    # one deep curved roof
    for k in range(11): x = cx - X - .02 + k * (2 * X + .04) / 10; rod((x, y0, Zw + .10), (x, y0 - .24, Zw + .0), .02, wood(1), seg=6)
    for k in range(7): y = y0 - .0 + k * 2 * Y / 6; rod((cx + X, y, Zw + .10), (cx + X + .22, y, Zw), .02, wood(1), seg=6)
    at = hip(cx, cy, X + .26, Y + .30, Zw + .06, .42, .03, Zw + .98, bulge=.09, droop=.12); straw(at, 8, seed=6)
    straw(lambda q, t: at(.82 + .18 * q, t), 1, .085, seed=8, eave=False, fresh=.25)
    for q, o in ((.27, .075), (.54, .075), (.82, .115)): batten(at, q, o)
    crest([Vector((cx + .47 * (k / 7 - 1), cy, Zw + 1.02 + .05 * (1 - (k / 7 - 1) ** 2))) for k in range(15)], .06, 6, (0, 1))
    jar(.93, -.16, 1.1); jar(.97, .06, .8, '#9a4524')
    banner(cx - .66, yv - .08, 1.78, .44, .80)


if __name__ == '__main__': run({'barracks': dict(fn=barracks, size=3, up=200), 'range': dict(fn=archery, size=3, up=180), 'storehouse': dict(fn=storehouse, size=2, up=180)})
