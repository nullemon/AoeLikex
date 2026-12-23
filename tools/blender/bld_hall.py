"""Royal Hall, watchtower and building sites, in the pixel style. See kit.py for how to run."""
from kit import *

PI2 = 2 * math.pi
WOOD = lambda: mat('#7a4526', .8, noise=.32, scale=14, bump=.4, grain=(3, 3, .5))
WOOD2 = lambda: mat('#8f5a31', .8, noise=.28, scale=14, bump=.4, grain=(3, 3, .5))
DARK = lambda: mat('#1d120b', 1)
GOLD = lambda: mat('#e8ae34', .38, .55)
STONE = lambda: mat('#b99c68', .9, noise=.16, scale=9, bump=.3)
MUD = lambda: mat('#ecd6a6', .95, noise=.13, scale=6, bump=.4)
RED = lambda: mat('#b0583a', .95, noise=.14, scale=9)
CLOTH = lambda: mat(TEAM, .8)


# ------------------------------------------------------------------ reusable helpers
class Blocks:
    """Many small coloured blocks joined in one mesh: bricks, planks, kerbs."""
    def __init__(self): self.v, self.f, self.c = [], [], []

    def add(self, x, y, z, sx, sy, sz, cols, rot=0., j=0.):
        c, s = math.cos(R(rot)), math.sin(R(rot)); i = len(self.v); g = rnd.uniform(.86, 1.1); col = [q * g for q in lin(rnd.choice(cols))]
        for a in (-.5, .5):
            for b in (-.5, .5):
                for d in (-.5, .5):
                    p, q = a * sx + rnd.uniform(-j, j), b * sy + rnd.uniform(-j, j); self.v.append((x + p * c - q * s, y + p * s + q * c, z + d * sz)); self.c.append(col)
        self.f += [(i + a, i + b, i + e, i + d) for a, b, e, d in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]

    def done(self, m=None): return mesh(self.v, self.f, m or mat('#ffffff', .95, vcol=True, noise=.12, scale=16), cols=self.c, smooth=False)


BRICK = ['#b98a58', '#a97c4c', '#c49762', '#9a6f42', '#b18452']     # sun-dried mud brick: fired brick was rare this early
KERB = ['#b99c68', '#ab8e5c', '#c6aa78', '#a08352']
TONES = ['#d9b25a', '#c99c45', '#e6c673', '#b98a3a', '#cfa650', '#a87a34']


def bricks(B, x0, y0, x1, y1, z0, courses, bl=.17, bh=.075, bd=.10, cols=BRICK):
    """A course-laid wall along a line, joints staggered."""
    L = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(y1 - y0, x1 - x0)); n = max(1, round(L / bl)); w = L / n
    for c in range(courses):
        for k in range(n + c % 2):
            lo, hi = max(0, (k - .5 * (c % 2)) * w), min(L, (k + 1 - .5 * (c % 2)) * w); t = (lo + hi) / 2 / L
            B.add(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (c + .5) * bh, hi - lo - .018, bd, bh - .014, cols, a)


def kerb(B, X, Y, z=.05, w=.11, cx=0, cy=0, bl=.26, cols=KERB):
    X -= w / 2; Y -= w / 2
    for x0, y0, x1, y1 in ((-X, -Y, X, -Y), (X, -Y, X, Y), (X, Y, -X, Y), (-X, Y, -X, -Y)): dx, dy = w / 2 * ((x1 > x0) - (x1 < x0)), w / 2 * ((y1 > y0) - (y1 < y0)); bricks(B, cx + x0 - dx, cy + y0 - dy, cx + x1 - dx, cy + y1 - dy, 0, 1, bl, z, w, cols)


def thatch(cx, cy, ex, ey, z0, rx, ry, z1, course=.13, sag=.09, ropes=(.30,), k=1.45):
    """Straw roof between the eaves rectangle (half sizes ex, ey at z0) and the top one (rx, ry at z1). ry=0 gives a ridge, both 0 a point."""
    P = lambda q, sx, sy, d=0: Vector((cx + sx * (ex + (rx - ex) * q - d), cy + sy * (ey + (ry - ey) * q - d), z0 + (z1 - z0) * (q - sag * math.sin(math.pi * q)) - d))
    c = [P(0, sx, sy, .06) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [P(1, sx, sy, .04) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mid = [P(.5, sx, sy, .05) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    c = c[:4] + mid + c[4:]
    mesh(c, [(3, 2, 1, 0), (8, 9, 10, 11)] + [(r + i, r + (i + 1) % 4, r + 4 + (i + 1) % 4, r + 4 + i) for r in (0, 4) for i in range(4)], mat('#5b431f', 1), smooth=False)
    V, F, C = [], [], []; n = max(4, round(math.hypot(z1 - z0, ey - ry) / course))
    for (ax, ay), (bx, by) in (((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1))):
        for ci in range(-1, n):      # the first two layers make a thick, ragged edge
            q0, q1 = max(0, ci) / n, min(1, (max(0, ci) + 1.9) / n); a0, b0, a1, b1 = P(q0, ax, ay), P(q0, bx, by), P(q1, ax, ay), P(q1, bx, by)
            drop = .05 if ci < 0 else 0; nrm = (b0 - a0).cross(a1 - a0).normalized(); al = (b0 - a0).normalized()
            nb = max(3, int((b0 - a0).length / (.020 * k))); layer = (.035 + .012 * (ci % 2)) * k - drop
            for i in range(nb + 1):
                t = min(1, max(0, (i + rnd.uniform(-.4, .4)) / nb)); lo, hi = a0.lerp(b0, t), a1.lerp(b1, t); dn = (lo - hi).normalized()
                lo = lo + dn * rnd.uniform(0, .045 * k); w = al * min(rnd.uniform(.010, .019) * k, (b0 - a0).length / nb); wh = al * min(w.length * .8, (b1 - a1).length / nb + .003); up = nrm * (layer + rnd.uniform(-.006, .012) * k); j = len(V)
                V += [lo - w + up * .75, lo + up * 1.35, lo + w + up * .75, hi - wh + up * .1, hi + up * .5, hi + wh + up * .1]
                F += [(j, j + 1, j + 4, j + 3), (j + 1, j + 2, j + 5, j + 4), (j, j + 2, j + 1)]; g = rnd.uniform(.8, 1.12) * (.72 if ci < 0 else 1)
                C += [[x * g for x in lin(rnd.choice(TONES))]] * 6
    mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)
    for q in ropes:      # straw binding tied right round, on wooden pegs
        o = .075 * k * .8; p = [P(q, sx, sy) + Vector((sx * o * .6, sy * o * .6, o)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            a, b = p[i], p[(i + 1) % 4]; tube([a.lerp(b, t / 12) for t in range(13)], .026, mat('#8a5f28', .95, noise=.3, scale=30))
            m = max(2, int((b - a).length / .30))
            for t in range(1, m): c = a.lerp(b, t / m); ball(.036, mat('#6b4420', .9), None, c, seg=8)


def ridge(cx, cy, half, z, r=.09, bands=5):
    """Straw roll along the ridge, bound with rope."""
    tube([(cx - half + k * 2 * half / 14, cy, z + .02 * abs(k - 7) / 7) for k in range(15)], r, mat('#b88a3c', .95, noise=.35, scale=30, grain=(.4, 4, 4)))
    for k in range(bands): ring(cx - half + .05 + k * (2 * half - .1) / (bands - 1), cy, z, r * 1.1, .016, mat('#5e3b1d', .9), 'x')


def ring(x, y, z, r, t, m, axis='z'):
    tube([(x, y + r * math.cos(a), z + r * math.sin(a)) if axis == 'x' else (x + r * math.cos(a), y + r * math.sin(a), z) for a in (PI2 * i / 14 for i in range(14))], t, m, closed=True)


def bud(x, y, z, s=.10, m=None):
    """Gilded lotus-bud finial."""
    m = m or GOLD(); loft([(0, s * .45, s * .45), (.25 * s, s * .5, s * .5), (.4 * s, s * .3, s * .3), (.7 * s, s * .85, s * .85), (1.3 * s, s * .95, s * .95), (1.9 * s, s * .45, s * .45), (2.4 * s, .01, .01)], m, None, (x, y, z), seg=12, sub=3)


def cloth(x, y, z, w, h, axis='x', tail=.22, wave=.025, trim=True):
    """Swallow-tailed team banner hanging from a gilded bar; axis is the way the bar runs. The face looks to -Y or +X."""
    n, m = 8, 10; V = []; g = GOLD()
    pt = lambda u, d, o=0: (x + u * w, y - wave * math.sin(d * 5 + u * 3) * d - o, z - d) if axis == 'x' else (x + wave * math.sin(d * 5 + u * 3) * d + o, y + u * w, z - d)
    for i in range(m + 1):
        for k in range(n + 1): u = k / n - .5; V.append(pt(u, (h - tail * (1 - abs(u) * 2)) * i / m))
    mesh(V, [(i * (n + 1) + k, i * (n + 1) + k + 1, i * (n + 1) + n + 2 + k, i * (n + 1) + n + 1 + k) for i in range(m) for k in range(n)], CLOTH())
    rod(pt(-.62, 0), pt(.62, 0), .028, g)
    for s in (-.64, .64): ball(.045, g, None, pt(s, 0), seg=10)
    if trim: tube([pt(-.5, h, .012), pt(-.25, h - tail / 2, .012), pt(0, h - tail, .012), pt(.25, h - tail / 2, .012), pt(.5, h, .012)], .018, g)


def pennant(x, y, z0, z1, L=.6, h=.34, dx=1, dy=0):
    rod((x, y, z0), (x, y, z1), .026, WOOD(), r2=.02); bud(x, y, z1, .045); V = []; nn = 10
    for i in range(nn + 1):
        t = i / nn; o = .05 * math.sin(i * .9)
        for s in (0, 1): V.append((x + dx * L * t - dy * o, y + dy * L * t + dx * o, z1 - .06 - s * h * (1 - t * .75) - h * .30 * t - .04 * t))
    mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(nn)], CLOTH())


def rail(x0, y0, x1, y1, z, h=.30, gap=.115, r=.024):
    """Timber railing with a heavy top beam and turned balusters."""
    w = WOOD(); L = math.hypot(x1 - x0, y1 - y0); ang = math.degrees(math.atan2(y1 - y0, x1 - x0)); c = ((x0 + x1) / 2, (y0 + y1) / 2)
    box(L, .09, .065, (*c, z + h), WOOD2(), rot=(0, 0, ang)); box(L, .08, .05, (*c, z + .05), w, rot=(0, 0, ang)); n = max(1, int(L / gap))
    for k in range(n): t = (k + .5) / n; p = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t); rod((*p, z + .05), (*p, z + h), r, WOOD2(), seg=6)


def pillar(x, y, z0, z1, r=.075):
    """Round timber pillar: square foot, gilded bands, spreading bracket capital."""
    w, g = WOOD(), GOLD(); H = z1 - z0
    box(r * 3, r * 3, .07, (x, y, z0 + .035), w); loft([(.05, r * 1.25, r * 1.25), (.16, r, r), (H * .6, r * .95, r * .95), (H - .10, r * .85, r * .85)], w, None, (x, y, z0), seg=14, sub=2)
    for z in (.12, H * .72): loft([(z, r * 1.22, r * 1.22), (z + .035, r * 1.32, r * 1.32), (z + .07, r * 1.22, r * 1.22)], g, None, (x, y, z0), seg=14, sub=2)
    loft([(H - .20, r, r), (H - .13, r * 1.7, r * 1.7), (H - .10, r * 1.7, r * 1.7)], g, None, (x, y, z0), seg=14, sub=2)
    for s in ((.34, .10), (.10, .34)): box(*s, .08, (x, y, z1 - .05), w)


def ground(X, Y, m=None, z=.02):
    box(2 * X, 2 * Y, z, (0, 0, z / 2), m or mat('#b4703e', 1, noise=.24, scale=5))


# ------------------------------------------------------------------ Royal Hall
def elephant(x, y, z, k, m):
    """Carved elephant looking to -Y."""
    j = joint(None, (x, y, z)); j.rotation_euler = (0, 0, R(-90)); j.scale = (k,) * 3; b = lambda *a, **q: ball(*a, **q)
    sweep([(-.50, .50, .10, .12), (-.44, .56, .24, .24), (-.15, .62, .28, .27), (.15, .62, .27, .26), (.36, .66, .20, .22)], m, j, seg=16)
    for lx in (-.32, .24):
        for ly in (-.15, .15): loft([(0, .105, .105), (.05, .10, .10), (.35, .10, .10), (.55, .13, .13)], m, j, (lx, ly, 0), seg=12, sub=2)
    b(.22, m, j, (.48, 0, .82), (1, .95, 1.15)); b(.12, m, j, (.44, 0, 1.02), (1, 1.2, .8))
    tube([(.62, 0, .80), (.74, 0, .62), (.77, 0, .38), (.76, 0, .18), (.86, 0, .10), (.93, 0, .18)], [.115, .095, .07, .055, .045, .035], m, j)
    for s in (-1, 1):
        b(.20, m, j, (.36, s * .24, .78), (.85, .22, 1.15), (0, 0, s * 24)); tube([(.60, s * .11, .68), (.76, s * .14, .58), (.90, s * .13, .62)], [.032, .028, .014], mat('#fff3d8', .6), j)
        b(.028, DARK(), j, (.62, s * .155, .88), seg=8)
    tube([(-.52, 0, .66), (-.58, 0, .50), (-.57, 0, .25)], .025, m, j)
    o, rows = sweep([(-.30, .62, .275, .27), (-.05, .63, .285, .275), (.16, .63, .275, .265)], CLOTH(), j, sub=2, seg=16, arc=(-12, 192), grow=.018)
    tube(rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[1:-1]][::-1], .026, GOLD(), j, seg=6, closed=True)


def peacock(x, y, z, s, k=.5):
    """Gilded peafowl with its tail raised, looking out along the ridge."""
    g = mat('#f0b838', .42, .5); j = joint(None, (x, y, z)); j.scale = (s * k, k, k)
    ball(.24, g, j, (0, 0, .24), (1.35, .8, .85)); tube([(.18, 0, .28), (.34, 0, .46), (.36, 0, .70), (.44, 0, .86)], [.15, .10, .07, .06], g, j)
    ball(.10, g, j, (.47, 0, .90), (1.1, .8, .9)); rod((.54, 0, .90), (.70, 0, .84), .04, g, j, r2=.01)
    for i in range(3): rod((.45, 0, .97), (.36 + i * .08, 0, 1.16), .022, g, j)
    d = mat('#a5641c', .6, .3)
    for i in range(8):
        a = R(70 + i * 15); p = Vector((-.10 + .82 * math.cos(a), 0, .26 + .82 * math.sin(a))); rod((-.10, 0, .26), p, .05, g, j, r2=.10); ball(.115, g, j, p, (1, .7, 1), seg=10); ball(.06, d, j, p + Vector((0, -.07, 0)), seg=8)


def town():
    wood, w2, dark, gold, stone, mud, red = WOOD(), WOOD2(), DARK(), GOLD(), STONE(), MUD(), RED()
    ground(1.93, 1.93); B = Blocks(); kerb(B, 1.99, 1.99, .06, .12)
    X, Y0, Y1, F = 1.70, -1.02, 1.74, .60; cy = (Y0 + Y1) / 2; Yh = (Y1 - Y0) / 2     # plinth and its floor height
    # plinth: brick foot, plastered panels between timber posts, timber sill
    box(2 * X, 2 * Yh, F - .04, (0, cy, (F - .04) / 2), mud)
    for a in ((-X - .03, Y0 - .03, X + .03, Y0 - .03), (X + .03, Y0 - .03, X + .03, Y1 + .03)): bricks(B, *a, 0, 2, .19, .085, .12)
    for x in (-1.70, -1.18, 1.18, 1.70): box(.13, .10, F, (x, Y0 - .03, F / 2), wood)
    for k in range(5): box(.10, .13, F, (X + .03, Y0 + k * 2 * Yh / 4, F / 2), wood)
    box(2 * X + .16, 2 * Yh + .16, .07, (0, cy, F - .03), w2)
    for k in range(12): B.add(-X + (k + .5) * 2 * X / 12, Y0 + .27, F + .012, 2 * X / 12 - .02, .60, .02, ['#9a6236', '#8a552e', '#a66c3e'])
    # painted rosettes on the plaster panels
    for k in range(4):
        for i in (-1, 0, 1): y = Y0 + (k + .5) * Yh / 2 + i * .17; ball(.052, red, None, (X, y, .37), (.25, 1, 1), seg=10); ball(.02, mat('#f6ecd6', .9), None, (X + .012, y, .37), (.4, 1, 1), seg=8)
    for s in (-1, 1):
        for i in (-.5, .5): ball(.052, red, None, (s * 1.44 + i * .19, Y0, .37), (1, .25, 1), seg=10)
    # inner hall
    wx, wy = 1.24, -.40; H = 1.34; top = F + H
    box(2 * wx, 1.66, H, (0, wy + .83, F + H / 2), mud); box(2 * wx + .03, 1.69, .16, (0, wy + .83, F + .08), red)
    box(.56, .06, 1.10, (0, wy - .01, F + .55), dark)
    for x in (-.32, .32): box(.09, .12, 1.16, (x, wy - .03, F + .58), w2)
    box(.82, .13, .09, (0, wy - .03, F + 1.14), w2)
    for s in (-1, 1): cloth(s * .165, wy - .075, F + 1.08, .20, .62, tail=.0, trim=True, wave=.01)
    def window(x, y, z, side):
        s = lambda a, b, c: (a, b, c) if side == 'S' else (b, a, c)
        box(*s(.30, .05, .36), (x, y, z), w2); box(*s(.21, .06, .27), (x, y, z), dark)
        for d in (-.05, .05): box(*s(.028, .08, .28), (x + d, y, z) if side == 'S' else (x, y + d, z), w2)
    for x in (-.80, .80): window(x, wy - .01, F + .66, 'S')
    for y in (-.05, .55, 1.05): window(wx + .01, y, F + .66, 'E')
    # pillars, architrave, railings
    px, y0, y1 = X - .13, Y0 + .13, Y1 - .13; ys = [y0 + k * (y1 - y0) / 4 for k in range(5)]
    for x in (-px, -1.05, -.52, .52, 1.05, px):
        for y in (y0, y1): pillar(x, y, F, top)
    for y in ys[1:4]: pillar(px, y, F, top); pillar(-px, y, F, top)
    for y in (y0, y1): box(2 * px + .3, .11, .11, (0, y, top + .05), w2)
    for x in (-px, px): box(.11, y1 - y0 + .3, .11, (x, (y0 + y1) / 2, top + .05), w2)
    for s in (-1, 1): rail(s * .66, Y0, s * X, Y0, F); rail(s * X, Y0, s * X, Y1, F)
    rail(-X, Y1, X, Y1, F)
    for x, y in ((X, Y0), (-X, Y0), (X, Y1), (X, cy)): box(.13, .13, .40, (x, y, F + .20), w2); bud(x, y, F + .40, .075)
    # lower roof, clerestory, upper roof
    Z1, zt = top + .03, top + .80; rx, ry = 1.22, .78
    thatch(0, cy, 1.96, Yh + .26, Z1, rx, ry, zt, sag=-.03, ropes=(.30,))
    for k in range(19): x = -1.76 + k * 3.52 / 18; rod((x, Y0 + .1, top + .12), (x, Y0 - .18, top - .02), .026, wood)
    for k in range(16): y = Y0 - .06 + k * 2.88 / 15; rod((X - .1, y, top + .12), (X + .18, y, top - .02), .026, wood)
    cz = zt + .28; box(2 * rx - .06, 2 * ry - .06, .66, (0, cy, cz), mud); box(2 * rx, 2 * ry, .07, (0, cy, zt + .05), w2)
    for k in range(6):
        x = -rx + .06 + k * (2 * rx - .12) / 5; box(.09, .10, .58, (x, cy - ry + .02, cz + .02), w2); rod((x, cy - ry, cz + .08), (x, cy - ry - .20, cz + .32), .036, wood)
        if k < 5: box(.15, .05, .20, (x + .234, cy - ry + .02, cz - .02), dark); box(.028, .07, .20, (x + .234, cy - ry + .02, cz - .02), w2)
    for k in range(4):
        y = cy - ry + .06 + k * (2 * ry - .12) / 3; box(.10, .09, .58, (rx - .02, y, cz + .02), w2); rod((rx, y, cz + .08), (rx + .20, y, cz + .32), .036, wood)
        if k < 3: box(.05, .15, .20, (rx - .02, y + .24, cz - .02), dark); box(.07, .028, .20, (rx - .02, y + .24, cz - .02), w2)
    e1 = zt + .64; z2 = e1 + .86; L = 1.08
    thatch(0, cy, rx + .30, ry + .30, e1, L, 0, z2, sag=-.04, ropes=(.30,))
    # gilded ridge beam with the peacock pair
    box(2 * L + .34, .15, .13, (0, cy, z2 + .08), wood); box(2 * L + .38, .10, .05, (0, cy, z2 + .16), w2)
    for x in (-L, 0, L): box(.12, .18, .17, (x, cy, z2 + .09), gold)
    bud(0, cy, z2 + .18, .10)
    for s in (-1, 1): peacock(s * (L - .02), cy, z2 + .18, s)
    # steps between cheek walls
    n = 6; yf = -1.88; run = (Y0 - .02 - yf) / n
    for k in range(n): h = F * (k + 1) / (n + .3); box(1.02, Y0 - (yf + k * run), h, (0, (Y0 + yf + k * run) / 2, h / 2), mat('#8f7448', .9, noise=.12, scale=9)); box(1.02, run + .05, .035, (0, yf + (k + .5) * run - .02, h), mat('#c4a873', .9, noise=.14, scale=9))
    for s in (-1, 1):
        x0, x1 = s * .51, s * .65; q = [(yf - .02, 0), (yf - .02, .14), (Y0, F + .08), (Y0, 0)]; V = [(x, y, z) for x in (x0, x1) for y, z in q]
        mesh(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], stone, smooth=False)
        box(.20, .20, F + .24, (s * .58, Y0 - .06, F / 2 + .12), stone); box(.24, .24, .05, (s * .58, Y0 - .06, F + .25), stone); bud(s * .58, Y0 - .06, F + .27, .085)
        # elephants on pedestals, banners on tall poles
        box(.44, .72, .20, (s * .94, -1.52, .12), stone); box(.50, .78, .05, (s * .94, -1.52, .045), stone); box(.50, .78, .05, (s * .94, -1.52, .235), stone)
        elephant(s * .94, -1.49, .26, .66, mat('#c0a474', .8, noise=.12, scale=7, bump=.2))
        bx, by = s * 1.82, -1.50; box(.20, .20, .12, (bx, by, .06), stone); rod((bx, by, 0), (bx, by, 2.18), .034, wood); bud(bx, by, 2.18, .085); cloth(bx, by - .05, 2.06, .40, 1.05, tail=.20)
    for y in (ys[1] + .3, ys[2] + .35): cloth(X + .075, y, F + .30, .30, .52, 'y', tail=.14)
    B.done()


# ------------------------------------------------------------------ watchtower
def tower():
    wood, w2, dark, gold, stone, mud = WOOD(), WOOD2(), DARK(), GOLD(), STONE(), MUD()
    ground(.90, .90); B = Blocks(); kerb(B, .97, .97, .05, .10, bl=.24)
    P0, P1, F = .60, .50, 2.55; at_ = lambda z: P0 + (P1 - P0) * z / F
    # low brick base with an earth floor
    b = .74; box(2 * b - .04, 2 * b - .04, .30, (0, 0, .15), mat('#9a5c36', 1, noise=.2, scale=6))
    for a in ((-b, -b, b, -b), (b, -b, b, b), (b, b, -b, b), (-b, b, -b, -b)): bricks(B, *a, 0, 4, .19, .085, .13)
    kerb(B, b + .08, b + .08, .0, .16)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sy in corners:
        rod((sx * P0, sy * P0, .30), (sx * P1, sy * P1, F), .085, wood, r2=.072, seg=12); box(.27, .27, .15, (sx * P0, sy * P0, .38), stone)
        for z in (.52, F - .22): r = at_(z); loft([(z, .10, .10), (z + .04, .108, .108), (z + .08, .10, .10)], gold, None, (sx * r, sy * r, 0), seg=14, sub=1)
        for d in ((1, 0), (0, 1)):      # struts up to the platform edge
            rod((sx * at_(2.2), sy * at_(2.2), 2.18), (sx * (at_(2.2) + d[0] * .24), sy * (at_(2.2) + d[1] * .24), F), .036, w2)
    for i in range(4):
        (ax, ay), (bx, by) = corners[i], corners[(i + 1) % 4]; p = lambda s, z: ((ax, bx)[s] * at_(z), (ay, by)[s] * at_(z), z)
        for z in (.66, 1.50): rod(p(0, z), p(1, z), .046, w2)
        for lo, hi in ((.70, 1.46), (1.54, 2.30)): rod(p(0, lo), p(1, hi), .034, wood); rod(p(1, lo), p(0, hi), .034, wood)
        for z in (1.08, 1.92): q = Vector(p(0, z)).lerp(Vector(p(1, z)), .5); ball(.05, gold, None, q, seg=10)
    # platform
    D = .82; box(2 * D, 2 * D, .10, (0, 0, F + .05), w2)
    for k in range(9): B.add(-D + (k + .5) * 2 * D / 9, 0, F + .11, 2 * D / 9 - .02, 2 * D, .02, ['#9a6236', '#8a552e', '#a66c3e'])
    for k in range(6): t = -D + .1 + k * (2 * D - .2) / 5; box(.08, .10, .09, (t, -D - .02, F + .02), wood); box(.10, .08, .09, (D + .02, t, F + .02), wood)
    fz = F + .12; lx = -.16
    rail(-D, -D, lx - .19, -D, fz, .36); rail(lx + .19, -D, D, -D, fz, .36); rail(D, -D, D, D, fz, .36); rail(D, D, -D, D, fz, .36); rail(-D, D, -D, -D, fz, .36)
    for x in (lx - .19, lx + .19): box(.07, .09, .42, (x, -D, fz + .21), w2)
    for sx, sy in corners: box(.13, .13, .46, (sx * D, sy * D, fz + .22), w2); bud(sx * D, sy * D, fz + .45, .07)
    # roof on four posts
    E = 4.02; r = .56
    for sx, sy in corners:
        rod((sx * r, sy * r, fz), (sx * r, sy * r, E + .08), .058, wood)
        for d in ((1, 0), (0, 1)): rod((sx * r, sy * r, E - .28), (sx * (r - d[0] * .24), sy * (r - d[1] * .24), E + .02), .03, w2)
        loft([(E - .32, .075, .075), (E - .28, .085, .085), (E - .24, .075, .075)], gold, None, (sx * r, sy * r, 0), seg=12, sub=1)
    for s in (-1, 1): box(2 * r + .5, .09, .09, (0, s * r, E + .05), w2); box(.09, 2 * r + .5, .09, (s * r, 0, E + .06), w2)
    thatch(0, 0, .98, .98, E, .06, .06, E + .98, ropes=(.36,))
    loft([(0, .12, .12), (.05, .13, .13), (.09, .07, .07), (.14, .10, .10), (.18, .05, .05)], gold, None, (0, 0, E + .99), seg=14, sub=2); bud(0, 0, E + 1.15, .085)
    # alarm drum slung on the platform
    dj = (.10, .10, fz + .42); rod((dj[0], dj[1] - .20, dj[2]), (dj[0], dj[1] + .20, dj[2]), .17, mat('#a83a22', .7), seg=16)
    rod((dj[0], dj[1] - .215, dj[2]), (dj[0], dj[1] - .20, dj[2]), .15, mat('#f0dfb8', .8), seg=16)
    for y in (-.13, .13): rod((dj[0] - .16, dj[1] + y, fz), (dj[0], dj[1] + y, fz + .30), .025, w2); rod((dj[0] + .16, dj[1] + y, fz), (dj[0], dj[1] + y, fz + .30), .025, w2)
    # ladder on the left-hand face
    A, T = (-.93, .03), (-D - .07, fz + .52)
    lp = lambda s, z: (lx + s * .13, A[0] + (T[0] - A[0]) * (z - A[1]) / (T[1] - A[1]) - .03, z)
    for s in (-1, 1): rod(lp(s, .03), lp(s, T[1]), .036, mat('#a86c3a', .8, noise=.25, scale=14))
    for k in range(14): z = .18 + k * .20; rod(lp(-1.1, z), lp(1.1, z), .026, mat('#b87c46', .8), seg=6)
    # team banner on the right, another beside the ladder
    cloth(D + .09, .16, fz + .36, .50, 1.20, 'y', tail=.26)
    cloth(.50, -D - .09, fz + .36, .40, .95, 'x', tail=.22)
    # spears against the brick
    for k in range(3): y = .28 + k * .10; rod((b + .16, y, .02), (b + .02, y + .02, 1.32), .02, mat('#b88a50', .8), seg=6); rod((b + .02, y + .02, 1.32), (b, y + .02, 1.50), .035, mat('#c8ccd0', .4, .6), r2=.003, seg=6)
    B.done()


def jar(x, y, s=1., m=None):
    m = m or mat('#b5562c', .7, noise=.1); s *= 1.45
    loft([(0, .045 * s, .045 * s), (.05 * s, .085 * s, .085 * s), (.11 * s, .078 * s, .078 * s), (.145 * s, .040 * s, .040 * s), (.175 * s, .055 * s, .055 * s)], m, None, (x, y, .02), sub=4)
    ball(.040 * s, DARK(), None, (x, y, .02 + .172 * s), (1, 1, .2), seg=12); ring(x, y, .02 + .085 * s, .083 * s, .007 * s, mat('#f6ecd6', .9))


# ------------------------------------------------------------------ building sites
def foundation(n):
    def go():
        wood, w2 = WOOD(), WOOD2(); h = n / 2; B = Blocks(); I = h - .30
        # levelled earth with a ragged edge, a dug strip and a raised bed inside it
        m = 26 * n; v = [(0, 0, .02)]
        for k in range(m):
            a = PI2 * k / m; q = 1 / max(abs(math.cos(a)), abs(math.sin(a))); r = min(q, 1.30) * (h - .06 - rnd.uniform(0, .09)); v.append((r * math.cos(a), r * math.sin(a), .008))
        mesh(v, [(0, 1 + k, 1 + (k + 1) % m) for k in range(m)], mat('#a87846', 1, noise=.26, scale=5), smooth=False)
        box(2 * I + .20, 2 * I + .20, .03, (0, 0, .018), mat('#5e3c20', 1, noise=.2, scale=7)); box(2 * I - .16, 2 * I - .16, .07, (0, 0, .036), mat('#c08a52', 1, noise=.22, scale=5, bump=.5))
        # brick footing: finished at the back, still going up at the front
        bk = 4 if n > 2 else 3; bricks(B, -I, I, I, I, 0, bk, .19, .085, .13); bricks(B, -I, -I * .1, -I, I, 0, bk, .19, .085, .13)
        bricks(B, I, -I, I, I, 0, bk - 2, .19, .085, .13); bricks(B, I, I * .35, I, I, (bk - 2) * .085, 2, .19, .085, .13)
        bricks(B, -I, -I, I * .30, -I, 0, 1, .19, .085, .13); bricks(B, -I, -I, -I * .35, -I, .085, 2, .19, .085, .13)
        # first posts, some braced, one beam across the back
        top = .80 + .10 * n; k = n; st = [-I + i * 2 * I / k for i in range(k + 1)]
        for x in st: rod((x, I, 0), (x, I, top), .055, wood, r2=.048); ball(.05, mat('#d8b27a', .9), None, (x, I, top), (1, 1, .2), seg=10)
        for y in st[1:-1]: rod((-I, y, 0), (-I, y, top * .82), .055, wood, r2=.048); ball(.05, mat('#d8b27a', .9), None, (-I, y, top * .82), (1, 1, .2), seg=10)
        for q in ((I, -I, .62), (-I, -I, .70)): rod((q[0], q[1], 0), q, .055, wood, r2=.05); ball(.052, mat('#d8b27a', .9), None, q, (1, 1, .2), seg=10)
        box(2 * I * .62, .08, .08, (-I * .38, I, top + .03), w2)
        rod((-I + .05, I, top - .05), (-I + .45, I - .02, .10), .028, w2); rod((st[-1], I - .04, .5), (st[-1], I - .48, .05), .028, w2)
        # pegs and string round the plot
        S = h - .10; pg = [(-S + i * 2 * S / n, -S) for i in range(n)] + [(S, -S + i * 2 * S / n) for i in range(n)] + [(S - i * 2 * S / n, S) for i in range(n)] + [(-S, S - i * 2 * S / n) for i in range(n)]
        for i, (x, y) in enumerate(pg):
            rod((x, y, 0), (x + rnd.uniform(-.02, .02), y, .24), .026, mat('#c89a5c', .9), seg=6); a, b = Vector((x, y, .19)), Vector((*pg[(i + 1) % len(pg)], .19))
            tube([a.lerp(b, t / 6) - Vector((0, 0, .05 * math.sin(math.pi * t / 6))) for t in range(7)], .012, mat('#f4e6c0', .9), seg=5)
        # timber stack: squared beams crossed in layers
        def stack(x, y, L, c, rot, rows=3):
            for r in range(rows):
                for i in range(c - r):
                    d = (i - (c - r - 1) / 2) * .125; a = R(rot); B.add(x - d * math.sin(a), y + d * math.cos(a), .13 + r * .108, L * rnd.uniform(.94, 1.04), .112, .10, ['#a86c3a', '#96602f', '#b87c46', '#8a552e'], rot + rnd.uniform(-1.5, 1.5))
            for s in (-.32, .32): a = R(rot); B.add(x + s * L * math.cos(a), y + s * L * math.sin(a), .05, .08, c * .135, .06, ['#6d4526'], rot)
        def pile(x, y, w, d, c):
            for z in range(c):
                for i in range(w - (z == c - 1) * (w // 2)):
                    for e in range(d): B.add(x + (i - w / 2 + .5) * .19, y + (e - d / 2 + .5) * .10, .07 + (z + .5) * .078, .172, .088, .066, BRICK, rnd.uniform(-4, 4))
        stack(-.05 * n, .10 * n + (n == 2) * .08, .30 * n + .28, 3 + 2 * (n > 2), 0, 2 + (n > 2))
        pile(.20 * n, -.20 * n, 2 + n // 2 - (n == 2), 3 - (n == 2), 4 - (n == 2))
        if n > 2: stack(.24 * n, .19 * n, .30 * n, 3, 90, 2); pile(-.26 * n, -.10 * n, 2, 4, 3)
        if n > 3: pile(.05 * n, -.30 * n, 3, 3, 2); stack(-.27 * n, .22 * n, .9, 3, 90, 2)
        # mixed mud with a basket and a hoe, water jar, straw bundle
        mx, my = -.17 * n, -.23 * n
        ball(.20 + .02 * n, mat('#7e5530', .8, noise=.2, scale=8, bump=.6), None, (mx, my, .06), (1.2, 1, .55)); loft([(0, .09, .09), (.12, .13, .13), (.13, .12, .12)], mat('#c99c52', .9, noise=.4, scale=40), None, (mx + .34, my - .08, .07), seg=14, sub=2); ball(.115, mat('#6e4826', 1), None, (mx + .34, my - .08, .19), (1, 1, .3), seg=12)
        rod((mx + .02, my - .02, .14), (mx - .22, my + .10, .72), .02, mat('#b88a50', .8), seg=6)
        if n > 2: jar(.02 * n + .16, -.33 * n if n < 4 else -.22 * n, .85)
        if n > 3:      # an inner wall marked out, with holes dug for its posts
            bricks(B, -I + .1, .06, -.42, .06, .06, 1, .19, .07, .12); bricks(B, .30, .06, I - .1, .06, .06, 1, .19, .07, .12)
            for x, y in ((.15, -.45), (.75, -.45), (-.45, -.45)): ball(.10, DARK(), None, (x, y, .072), (1, 1, .06), seg=14); ball(.10, mat('#8a5f36', 1), None, (x + .17, y + .08, .07), (1, .8, .5), seg=10)
        # the owner's marker flag at the near corner
        pennant(I + .12, -I - .12, 0, 1.02 + .06 * n, L=.44 + .04 * n, h=.30, dx=.70, dy=.70)
        B.done()
    return go


run({'town': dict(fn=town, size=4, up=260, side=240, colours=72), 'tower': dict(fn=tower, size=2, up=240, side=230, colours=64),
     **{'foundation%d' % n: dict(fn=foundation(n), size=n, up=60 + 24 * n) for n in (2, 3, 4)}})
