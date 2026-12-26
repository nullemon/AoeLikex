"""Age 2, the great empires: fired brick, clay roof tiles, white plaster and polished sandstone. See kit.py for how to run.

The names end in _a2 (house_a2, house2_a2, ...): the game shows them once a kingdom has entered the second age.
What stood where is told in docs/eras.md; much of it comes from carvings of towns made a century or two later."""
from kit import *
import bld_hall as H, bld_military as M, bld_animals as A, houses as D
from bld_hall import Blocks, bricks, kerb, curve, finial, pennant, bud, PI2

FIRED = ['#a4644a', '#96573f', '#b07358', '#884c37', '#9e5e44']
SAND = ['#dcbf8e', '#d2b482', '#e4c998']
TILE, OLD = [lin(c) for c in ('#b26643', '#a65c3a', '#bd764f', '#9a5233')], [lin(c) for c in ('#7f5242', '#70503f', '#8b6150', '#665044')]      # new tiles and those with years of rain on them
STONEW = lambda: mat('#e3c794', .32, noise=.10, scale=7)       # Chunar sandstone, polished until it shines
STONED = lambda: mat('#c9a870', .8, noise=.14, scale=9, bump=.2)
WHITEW = lambda: mat('#f4e6c8', .95, noise=.07, scale=5)
OCHRE = lambda: mat('#b98450', .95, noise=.12, scale=8)
LACQ = lambda: mat('#5f3b2a', .55, noise=.18, scale=14, grain=(3, 3, .5))       # red-lacquered timber
TIMB, WOOD, WOOD2, DARK, GOLD = H.TIMB, H.WOOD, H.WOOD2, H.DARK, H.GOLD


# ------------------------------------------------------------------ clay tiles in place of straw
def tiles(at, courses, parent=None, thick=.05, step=0, skip=None, fringe=0):
    """Rows of curved clay tiles over any surface; takes the same arguments as bld_hall.straw, so that vault() and canopy() can wear them."""
    ok = lambda p: not (skip and skip(p)); n = 30; P = [at(i / 12, k / n) for i in range(13) for k in range(n + 1)]; w = n + 1
    mesh(P, [(i * w + k, i * w + k + 1, i * w + k + w + 1, i * w + k + w) for i in range(12) for k in range(n) if ok(P[i * w + k]) and ok(P[i * w + k + 1])], mat('#5e2c1a', 1), parent, smooth=False)
    small = thick < .05; rows = round(courses * (1.55 if small else 1.7)); size = .075 if small else .105; V, F, C = [], [], []; a, b = rnd.uniform(0, 6), rnd.uniform(0, 6); lift = .020 if small else .030
    for r in range(rows):
        q0, q1 = r / rows, min(1, (r + 1.25) / rows); ln = sum((at(q0, (k + 1) / n) - at(q0, k / n)).length for k in range(n)); m = max(1, round(ln / size))
        if ln < size * .7: continue
        for k in range(m):
            t0, t1 = k / m, (k + 1) / m
            if not ok(at(q0, (t0 + t1) / 2)): continue
            jt = rnd.uniform(-.10, .10) / rows; lo0, lo1, hi0, hi1 = at(max(0, q0 + jt) if r else 0, t0), at(max(0, q0 + jt) if r else 0, t1), at(q1, t0), at(q1, t1); s = lo1 - lo0
            if s.length < 1e-5: continue
            up = s.cross(hi0 - lo0); up = up.normalized() if up.length > 1e-9 else Vector((0, 0, 1)); i = len(V); tilt = rnd.uniform(-.006, .006)
            if r == 0: dn = (lo0 - hi0).normalized() * .035; lo0, lo1 = lo0 + dn, lo1 + dn
            u = t0 * ln; age = min(1, max(0, .30 + .5 * math.sin(u * 2.3 + a + q0 * 3) * math.sin(q0 * 6 + b) + rnd.uniform(-.28, .28))); col = mixed(rnd.choice(TILE), rnd.choice(OLD), age); g = rnd.uniform(.90, 1.10); col = [x * g for x in col]
            for e, bow in ((0, 0), (.22, .75), (.5, 1), (.78, .75), (1, 0)):
                V += [lo0.lerp(lo1, e) + up * (lift * (.55 + bow) + tilt), hi0.lerp(hi1, e) + up * lift * bow * .55, lo0.lerp(lo1, e) - up * .004]; f = .72 + .36 * bow; C += [[x * f for x in col], [x * f * .55 for x in col], [x * .30 for x in col]]
            F += [(i + 3 * j, i + 3 * j + 3, i + 3 * j + 4, i + 3 * j + 1) for j in range(4)] + [(i + 3 * j + 2, i + 3 * j + 5, i + 3 * j + 3, i + 3 * j) for j in range(4)]
    return mesh(V, F, mat('#ffffff', .85, vcol=True), parent, cols=C, smooth=False)


def mixed(a, b, t): return [x + (y - x) * t for x, y in zip(a, b)]


CLAYED = {'#c39c55': '#8f4f3a', '#b8924e': '#8c4c38', '#bf9a56': '#8f4f3a', '#c9a566': '#c08a68', '#bf844c': '#6d4531', '#8f5a31': '#5a3828'}      # straw rolls and pale timber of Age 1 -> ridge tiles and red lacquer


def in_tiles(f, *a, **k):
    """Runs one of the Age 1 roof builders with tiles, clay ridge rolls and lacquered timber."""
    s, m = H.straw, H.mat; H.straw = tiles; H.mat = lambda c, *x, **y: m(CLAYED.get(c, c), *x, **y)
    try: return f(*a, **k)
    finally: H.straw, H.mat = s, m


def vault(*a, **k): return in_tiles(H.vault, *a, **k)
def canopy(*a, **k): return in_tiles(H.canopy, *a, **k)


def hip(cx, cy, ex, ey, rl, z0, z1, courses=5, sag=.06, small=False, axis='x'):
    """Hipped tile roof: eaves half sizes ex, ey; the ridge runs along axis with half length rl (0 makes a pyramid)."""
    rx, ry = (rl, .001) if axis == 'x' else (.001, rl); E = [(-ex, -ey), (ex, -ey), (ex, ey), (-ex, ey)]; T = [(-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry)]
    P = lambda k, q: Vector((cx + E[k][0] + (T[k][0] - E[k][0]) * q, cy + E[k][1] + (T[k][1] - E[k][1]) * q, z0 + (z1 - z0) * q - sag * math.sin(math.pi * q)))
    for k in range(4): tiles(lambda q, t, k=k: P(k, q).lerp(P((k + 1) % 4, q), t), courses, thick=.04 if small else .05)
    r = .030 if small else .045; m = mat('#8f4f3a', .85, noise=.2, scale=20)
    for k in range(4): tube([P(k, i / 8) + Vector((0, 0, r * .8)) for i in range(9)], r, m)
    if rl: tube([P(0, 1) + Vector((0, 0, r)), P(2, 1) + Vector((0, 0, r))], r * 1.3, m)
    return P


# ------------------------------------------------------------------ walls and openings
def brick_wall(B, x, y, X, Y, z0, z1, cols=FIRED, faces='SE'):
    """Fired-brick block with real courses on the faces the camera sees."""
    box(2 * X - .06, 2 * Y - .06, z1 - z0, (x, y, (z0 + z1) / 2), mat('#8d6a50', 1)); n = max(1, round((z1 - z0) / .068)); h = (z1 - z0) / n
    if 'S' in faces: bricks(B, x - X, y - Y + .04, x + X, y - Y + .04, z0, n, .165, h, .09, cols)
    if 'E' in faces: bricks(B, x + X - .04, y - Y, x + X - .04, y + Y, z0, n, .165, h, .09, cols)


def side(s, a, b, c): return (a, b, c) if s == 'S' else (b, a, c)


def window(x, y, z, s, w=.26, h=.36, open_=True, shut=False):
    """Lattice window in a lacquered frame, with a small tiled hood; s is the face it is in, S (left) or E (right)."""
    box(*side(s, w + .08, .07, h + .08), (x, y, z), LACQ()); box(*side(s, w, .085, h), (x, y, z), DARK()); t = TIMB()
    p = lambda u, o, v: (x + u, y - o, z + v) if s == 'S' else (x + o, y + u, z + v)
    for k in range(1, 4): rod(p(-w / 2 + k * w / 4, .045, -h / 2), p(-w / 2 + k * w / 4, .045, h / 2), .010, t, seg=5)
    for k in range(1, 4): rod(p(-w / 2, .048, -h / 2 + k * h / 4), p(w / 2, .048, -h / 2 + k * h / 4), .010, t, seg=5)
    if shut:
        for q in (-1, 1): box(*side(s, w * .42, .03, h), p(q * w * .78, .05, 0), LACQ())
    box(*side(s, w + .14, .11, .03), p(0, .03, -h / 2 - .045), STONEW())


def hood(x, y, z, s, w=.5, d=.24, h=.16):
    """Little tiled roof over a door or window."""
    a = lambda u, o, v: Vector((x + u, y - o, z + v)) if s == 'S' else Vector((x + o, y + u, z + v))
    tiles(lambda q, t: a((t - .5) * w, d * (1 - q), h * q), 2, thick=.04)
    for q in (-1, 1): rod(a(q * w * .42, 0, -.14), a(q * w * .42, d * .8, .015), .018, WOOD2(), seg=6)


def door(x, y, z, s, w=.44, h=1.04, leaf=True):
    """Dark doorway in a stone surround with one plank leaf standing open."""
    p = lambda u, o, v: (x + u, y - o, z + v) if s == 'S' else (x + o, y + u, z + v)
    box(*side(s, w, .07, h), p(0, .0, h / 2), DARK())
    for q in (-1, 1): box(*side(s, .085, .13, h + .02), p(q * (w / 2 + .03), .02, h / 2), STONEW())
    box(*side(s, w + .26, .15, .10), p(0, .03, h + .05), STONEW()); box(*side(s, w + .30, .22, .05), p(0, .07, .025), STONED())
    if leaf:
        an = 62; r = R(an); u0 = -w / 2; q = lambda k: (u0 - math.cos(r) * k * .0 + .02 + k * math.cos(r) * .5, .04 + k * math.sin(r))
        for k in range(4): a, b = q(.05 + k * .10); box(*side(s, .085, .035, h * .94), p(a, b, h * .48), LACQ(), rot=(0, 0, (-an if s == 'S' else an) + 0))
        for v in (.2, .75): a, b = q(.2); box(*side(s, .40, .05, .05), p(a, b, h * v), mat('#d8a03c', .4, .6), rot=(0, 0, -an if s == 'S' else an))


def column(x, y, z0, z1, r=.07, beast=False, m=None):
    """Polished sandstone pillar with a bell of lotus petals and a square slab on top."""
    m = m or STONEW(); h = z1 - z0; b = min(.26, h * .2); s = lambda f: r * f
    loft([(0, s(1.05), s(1.05)), (h - b, s(.82), s(.82))], m, None, (x, y, z0), seg=16, sub=2); box(r * 3, r * 3, .06, (x, y, z0 + .03), STONED())
    loft([(0, s(.95), s(.95)), (b * .08, s(1.15), s(1.15)), (b * .16, s(.95), s(.95)), (b * .30, s(1.75), s(1.75)), (b * .52, s(1.60), s(1.60)), (b * .72, s(1.05), s(1.05))], m, None, (x, y, z1 - b), seg=18, sub=4, fold=.0)
    for k in range(10): a = PI2 * k / 10; rod((x + s(1.62) * math.cos(a), y + s(1.62) * math.sin(a), z1 - b * .66), (x + s(1.06) * math.cos(a), y + s(1.06) * math.sin(a), z1 - b * .28), r * .16, mat('#c39c62', .5), seg=5)
    box(r * 3.2, r * 3.2, b * .26, (x, y, z1 - b * .13), m)


POSTS = set()


def balcony(x0, y0, x1, y1, z, h=.30, m=None):
    m = m or LACQ(); in_tiles(H.rail, x0, y0, x1, y1, z, h, .20, m, True)
    for x, y in ((x0, y0), (x1, y1)):
        k = (round(x, 2), round(y, 2), round(z, 2))
        if k in POSTS: continue      # the next side of the railing starts where this one ends
        POSTS.add(k); box(.095, .095, h * 1.12, (x, y, z + h * .56), m); ball(.05, GOLD(), None, (x, y, z + h * 1.2), seg=10)


def yard(X, Y, z=.05):
    """Paved yard of brick on edge with a sandstone kerb."""
    box(2 * X, 2 * Y, .03, (0, 0, .015), mat('#a87a56', 1, noise=.16, scale=5)); B = Blocks(); kerb(B, X + .04, Y + .04, z, .09, cols=SAND)
    return B


def pave(B, x0, x1, y0, y1, z=.035, a=.17, b=.085, cols=('#b9835c', '#a9714b', '#c5926a', '#b27a53')):
    """Herringbone-like brick floor."""
    for j in range(int((y1 - y0) / b)):
        for i in range(int((x1 - x0) / a) + 1):
            x = x0 + (i + .5 * (j % 2)) * a
            if x0 + a * .4 < x < x1 - a * .3: B.add(x, y0 + (j + .5) * b, z, a - .012, b - .012, .02, cols)


# ------------------------------------------------------------------ town houses
def house():
    """Two-storey house: brick below, plastered timber above, a railed balcony and a vaulted tile roof with a horseshoe gable."""
    B = yard(.95, .95); pave(B, -.93, .93, -.93, -.42); x, y, X, Y = -.02, .16, .78, .60; G, U = 1.16, .86
    box(2 * X + .14, 2 * Y + .14, .10, (x, y, .08), STONED()); brick_wall(B, x, y, X, Y, .12, G)
    door(x - .30, y - Y, .12, 'S', .40, .92); window(x + .34, y - Y, .78, 'S'); window(x + X, y + .02, .76, 'E', .28)
    for s in ('S', 'E'): box(*side(s, 2 * (X if s == 'S' else Y) + .02, .05, .05), (x, y - Y - .01, .40) if s == 'S' else (x + X + .01, y, .40), WHITEW()) if s == 'E' else None
    # floor beams carry the balcony round the two street sides
    box(2 * X + .34, 2 * Y + .34, .07, (x + .05, y - .05, G + .035), WOOD2())
    for k in range(9): u = x - X + .06 + k * .19; rod((u, y - Y, G - .03), (u, y - Y - .26, G - .03), .028, WOOD(), seg=6)
    for k in range(7): u = y - Y + .06 + k * .19; rod((x + X, u, G - .03), (x + X + .26, u, G - .03), .028, WOOD(), seg=6)
    z = G + .07; bx, by = x + X + .20, y - Y - .20; ux, uy = .66, .50; cx, cy = x - .04, y + .04
    box(2 * ux, 2 * uy, U, (cx, cy, z + U / 2), WHITEW()); box(2 * ux + .02, 2 * uy + .02, .16, (cx, cy, z + .08), OCHRE())
    balcony(x - X, by, bx, by, z, .28); balcony(bx, by, bx, y + Y, z, .28)
    for px, py in ((x - X, by), (bx, by), (bx, y + Y), (x + .10, by)): rod((px, py, z), (px, py, z + U), .034, LACQ(), seg=8); box(.16, .10, .04, (px, py, z + U - .02), LACQ()); box(.10, .16, .04, (px, py, z + U - .02), LACQ())
    for u in (-.40, .40): window(cx + u, cy - uy, z + .46, 'S', .22, .34)
    box(.24, .05, .66, (cx, cy - uy - .005, z + .35), DARK()); H.cloth(cx, cy - uy - .03, z + .70, .28, .50, tail=.06, wave=.012)
    for u in (-.24, .24): window(cx + ux, cy + u, z + .46, 'E', .20, .34)
    box(2 * ux + .62, .07, .07, (x + .05, by, z + U + .02), LACQ()); box(.07, 2 * uy + .52, .07, (bx, y - .06, z + U + .02), LACQ())
    j, rz = vault((x + .06, y - .04, z + U + .02), 0, -.96, .98, .80, .74, 5, pots=3, ps=.055)
    D.pot(.62, -.72, 1.0, '#a8502c'); D.pot(.82, -.60, .75, '#8f4526'); D.basket(-.02, -.80, .13, .14, '#e8c04c'); D.flag(-.86, -.84, 1.9, .42, .28); B.done()


def house2():
    """Merchant's house: white walls, a flat terrace with a railing, a cloth shade, and a tiled upper room."""
    B = yard(.95, .95); G = 1.12; X, Y, x, y = .82, .66, -.04, .14
    box(2 * X + .12, 2 * Y + .12, .10, (x, y, .08), STONED()); box(2 * X, 2 * Y, G - .12, (x, y, .12 + (G - .12) / 2), WHITEW()); box(2 * X + .02, 2 * Y + .02, .22, (x, y, .23), OCHRE())
    # brick showing at the corner, a painted band under the terrace
    for k in range(13): w = .16 + .10 * (k % 2); B.add(x + X - w / 2 + .012, y - Y + .02, .16 + k * .074, w, .07, .062, FIRED); B.add(x + X - .02, y - Y + w / 2 - .012, .16 + k * .074, .07, w, .062, FIRED)
    for k in range(14): ball(.030, OCHRE(), None, (x - X + .08 + k * .12, y - Y - .002, G - .12), (1, .3, 1), seg=8)
    for k in range(11): ball(.030, OCHRE(), None, (x + X + .002, y - Y + .08 + k * .12, G - .12), (.3, 1, 1), seg=8)
    door(x + .26, y - Y, .12, 'S', .42, .86); hood(x + .26, y - Y - .02, 1.02, 'S', .74, .26, .14); window(x - .36, y - Y, .66, 'S', .30, .36, shut=True); window(x + X, y + .16, .66, 'E', .28, .36)
    box(2 * X + .16, 2 * Y + .16, .08, (x, y, G + .02), STONED()); z = G + .06
    pave(B, x - X, x + X, y - Y, y + Y, z)
    balcony(x - X, y - Y, x + X, y - Y, z, .26, TIMB()); balcony(x + X, y - Y, x + X, y + Y, z, .26, TIMB())
    # upper room at the back left, hipped roof with a pot on top
    ux, uy, cx, cy, U = .44, .42, x - .34, y + .20, .76; box(2 * ux, 2 * uy, U, (cx, cy, z + U / 2), OCHRE()); box(2 * ux + .02, 2 * uy + .02, .05, (cx, cy, z + .52), WHITEW())
    box(.26, .05, .60, (cx - .10, cy - uy - .004, z + .30), DARK()); box(.36, .06, .05, (cx - .10, cy - uy - .01, z + .62), LACQ()); window(cx + ux, cy + .02, z + .36, 'E', .24, .30)
    hip(cx, cy, ux + .20, uy + .20, .16, z + U - .03, z + U + .52, 5, small=True); finial(cx - .16, cy, z + U + .54, .05); finial(cx + .16, cy, z + U + .54, .05)
    # shade in the owner's colour over the open terrace
    q = [(x + .14, y - Y + .10), (x + X - .08, y - Y + .10), (x + X - .08, y + .36), (x + .14, y + .36)]
    for px, py in q: rod((px, py, z), (px, py, z + (.60 if py < y else .74)), .020, LACQ(), seg=6)
    n = 10; V = [(lambda u, v: (q[0][0] - .04 + (q[1][0] - q[0][0] + .08) * u, q[0][1] - .05 + (q[2][1] - q[0][1] + .1) * v, z + .60 + .14 * v - .09 * math.sin(math.pi * u) * math.sin(math.pi * v) + .012 * math.sin(u * 18)))(i / n, j / n) for i in range(n + 1) for j in range(n + 1)]
    mesh(V, [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)], mat(TEAM, .8))
    D.pot(x + .30, y - .10, .7, '#a8502c', z); D.basket(x + .54, y - .02, .10, .10, '#d8472e', z)
    for k in range(3): D.pot(-.80 + k * .19, -.74, .95 - .12 * k, ('#a8502c', '#8f4526', '#b96a3c')[k])
    M.sack(.72, -.74, .03, 12, 1.0); M.sack(.70, -.70, .14, -14, .9, tone=1); B.done()


def house3():
    """Shop house in the bazaar: open front with goods on display, living rooms above under a gable that faces the street."""
    B = yard(.95, .95); pave(B, -.93, .93, -.93, -.30); x, y, X, Y = 0, .24, .74, .54; G, U = 1.10, .80
    box(2 * X + .14, 2 * Y + .14, .10, (x, y, .08), STONED()); brick_wall(B, x, y, X, Y, .12, G, faces='E'); box(2 * X - .1, .04, G - .14, (x, y - Y + .02, .12 + (G - .14) / 2), DARK())
    for u in (-X + .05, -.25, .25, X - .05): column(x + u, y - Y - .02, .12, G, .048)
    # shelves and goods in the open front
    for k in range(3): box(.42, .30, .05, (x - .47 + k * .47, y - Y - .12, .40), TIMB()); box(.42, .03, .26, (x - .47 + k * .47, y - Y - .26, .26), LACQ())
    for k, c in enumerate(('#e8b02c', '#c8331f', '#7d9a32')): D.heap(x - .47 + k * .47, y - Y - .13, .17, .12, (c, c), 60, .026, .44)
    for k in range(5): rod((x - .55 + k * .28, y - Y + .02, .74), (x - .55 + k * .28, y - Y + .02, .98), .05, mat(('#d9a62e', TEAM, '#3d7f86', TEAM, '#e4d3a8')[k], .85), seg=8)
    window(x + X, y + .06, .72, 'E', .30, .38)
    # striped awning on poles
    n = 12
    for k in range(n):
        u0, u1 = -X - .06 + k * (2 * X + .12) / n, -X - .06 + (k + 1) * (2 * X + .12) / n; P = [(x + u, y - Y - o, zz) for u in (u0, u1) for o, zz in ((-.0, G + .02), (.26, G - .07), (.50, G - .24), (.50, G - .32))]
        mesh(P, [(i, i + 1, i + 5, i + 4) for i in range(3)], mat(TEAM if k % 2 else '#f3e6c4', .85), smooth=False)
    for u in (-X, X): rod((x + u, y - Y - .49, 0), (x + u, y - Y - .49, G - .23), .022, LACQ(), seg=6)
    box(2 * X + .16, 2 * Y + .10, .08, (x, y, G + .05), WOOD2()); z = G + .09
    box(2 * X - .04, 2 * Y - .06, U, (x, y, z + U / 2), WHITEW()); box(2 * X - .02, 2 * Y - .04, .14, (x, y, z + .07), OCHRE())
    for u in (-X + .06, -.24, .24, X - .06): box(.06, .05, U, (x + u, y - Y + .03, z + U / 2), LACQ())
    for u in (-.47, .47): window(x + u, y - Y + .03, z + .44, 'S', .26, .34)
    window(x, y - Y + .03, z + .44, 'S', .28, .42)
    for u in (-.22, .24): window(x + X - .02, y + u, z + .44, 'E', .22, .34)
    j, rz = vault((x, y + .04, z + U), -90, -.74, .80, .92, .76, 5, pots=2, ps=.055)
    D.basket(.74, -.76, .12, .14, '#e8c04c'); D.pot(-.80, -.78, .9, '#a8502c'); D.pot(-.62, -.84, .7, '#8f4526'); B.done()


# ------------------------------------------------------------------ the palace
def town():
    """Pillared palace hall: polished columns, a railed terrace with corner pavilions, and long tiled vaults above."""
    X, GX, GY = H.hallsize(1.72, 1.94); wide = X > 1.9; B = yard(GX, GY, .06); Y0, Y1, F = -.98, 1.74, .50; cy = (Y0 + Y1) / 2; Yh = (Y1 - Y0) / 2; white, ochre, lacq, gold = WHITEW(), OCHRE(), LACQ(), GOLD()
    pave(B, .04 - GX, GX - .04, .04 - GY, Y0 - .05); brick_wall(B, 0, cy, X, Yh, .04, F - .06); box(2 * X + .16, 2 * Yh + .16, .09, (0, cy, F - .03), STONEW()); box(2 * X + .10, 2 * Yh + .10, .10, (0, cy, .08), STONED())
    pave(B, -X, X, Y0, Y0 + .6, F + .012, cols=('#d2b482', '#c6a674', '#dcbf8e'))
    # ground-floor hall
    HH = 1.32; top = F + HH; wx, wy0 = 1.26, -.44; hy = (Y1 - .04 - wy0) / 2; hc = wy0 + hy
    box(2 * wx, 2 * hy, HH, (0, hc, F + HH / 2), white); box(2 * wx + .03, 2 * hy + .03, .24, (0, hc, F + .12), ochre); box(2 * wx + .05, 2 * hy + .05, .04, (0, hc, F + .26), STONEW())
    for u in (-.92, .92): window(u, wy0, F + .74, 'S', .34, .46)
    for u in (-.02, .52, 1.06): window(wx, u, F + .74, 'E', .30, .46)
    box(.66, .10, 1.10, (0, wy0 - .01, F + .55), DARK())
    for q in (-1, 1): box(.11, .16, 1.14, (q * .38, wy0 - .04, F + .57), STONEW()); H.cloth(q * .20, wy0 - .08, F + 1.06, .24, .78, tail=.10, wave=.012)
    box(1.02, .20, .12, (0, wy0 - .05, F + 1.18), STONEW())
    # rows of polished columns
    cx_ = X - .14
    for u in sorted({-cx_, -1.60, -1.12, -.62, .62, 1.12, 1.60, cx_} if wide else {-cx_, -1.12, -.62, .62, 1.12, cx_}): column(u, Y0 + .14, F, top, .070)
    for k in range(1, 6): column(cx_, Y0 + .14 + k * (2 * Yh - .28) / 5, F, top, .070)
    box(2 * X - .06, .13, .12, (0, Y0 + .14, top + .05), lacq); box(.13, 2 * Yh - .06, .12, (cx_, cy, top + .05), lacq); box(.13, 2 * Yh - .06, .12, (-cx_, cy, top + .05), lacq)
    for q in (-1, 1): balcony(q * .62, Y0 + .03, q * X, Y0 + .03, F + .01, .26, STONED())
    balcony(X - .02, Y0 + .03, X - .02, Y1, F + .01, .26, STONED())
    T = top + .28; canopy(0, cy, X + .18, Yh + .18, top - .04, .32, .32, courses=3); box(2 * X - .22, 2 * Yh - .36, .10, (0, cy, T - .03), STONED()); tx, ty = X - .14, Yh - .20
    balcony(-tx, cy - ty, tx, cy - ty, T, .28); balcony(tx, cy - ty, tx, cy + ty, T, .28)
    # upper storey with a pavilion at each front corner
    rx, ry, U, uc = 1.02, .70, .84, cy + .16; box(2 * rx, 2 * ry, U, (0, uc, T + U / 2), white); box(2 * rx + .03, 2 * ry + .03, .16, (0, uc, T + .08), ochre)
    for k in range(5): x = -.80 + k * .40; window(x, uc - ry, T + .50, 'S', .22, .36)
    for k in range(6): x = -1.0 + k * .40; rod((x, uc - ry - .05, T), (x, uc - ry - .05, T + U), .034, lacq, seg=8); box(.15, .10, .04, (x, uc - ry - .05, T + U - .03), lacq)
    for k in range(3): window(rx, uc - .44 + k * .44, T + .50, 'E', .22, .36)
    for sx, yy in ((-1, cy - ty + .32), (1, cy - ty + .32), (1, cy + ty - .30)):
        pv = .29 if wide else .22; px = sx * (tx - .10 - pv); ph = .86 if wide else .78      # in the wide hall the corner pavilions are its wings: larger, and further out
        for a in (-pv, pv):
            for b in (-.22, .22): rod((px + a, yy + b, T), (px + a, yy + b, T + ph), .032, lacq, seg=8); box(.10, .10, .05, (px + a, yy + b, T + ph - .02), gold)
        box(2 * pv + .12, .56, .06, (px, yy, T + ph + .02), lacq); hip(px, yy, pv + .16, .38, pv - .22, T + ph + .02, T + ph + .46 + (pv - .22), 4, small=True)
        for a in ((-1, 1) if wide else (0,)): finial(px + a * (pv - .22), yy, T + ph + .44 + (pv - .22), .065)
        if wide: balcony(px - pv, yy - .22, px + pv, yy - .22, T, .20)
    E = T + U - .02; box(2 * rx + .34, 2 * ry + .30, .08, (0, uc, E + .02), lacq); j, rz = vault((0, uc, E), 0, -1.30, 1.32, .94, .92, 6, pots=5, ps=.07)
    # raised gable over the entrance, facing the street
    _, z = vault((0, uc - .30, E + .24), -90, 0, .70, .52, .72, 5, pots=1, ps=.05)
    # broad stairs between cheek walls with stone elephants
    SW, EX = (1.26, 1.32) if wide else (1.10, 1.10); n = 5; yf = -1.80; run_ = (Y0 - .04 - yf) / n
    for k in range(n): h = F * (k + 1) / (n + .3); box(SW, Y0 - (yf + k * run_), h, (0, (Y0 + yf + k * run_) / 2, h / 2), STONED()); box(SW, run_ + .05, .035, (0, yf + (k + .5) * run_ - .02, h), STONEW())
    for q in (-1, 1): box(.20, .84, .44, (q * (SW / 2 + .11), -1.40, .22), STONED()); box(.26, .90, .05, (q * (SW / 2 + .11), -1.40, .46), STONEW())
    for q in (-1, 1):
        box(.52, .74, .24, (q * EX, -1.44, .14), STONED()); box(.58, .80, .05, (q * EX, -1.44, .27), STONEW()); H.elephant(q * EX, -1.42, .30, .68, mat('#d9bb88', .45, noise=.10, scale=7))
        # a free-standing polished pillar at each corner of the forecourt, with a gilded lotus bud
        bx = q * min(X + .04, GX - .18); by = .22 - GY; column(bx, by, .04, 2.05, .085); loft([(0, .13, .13), (.05, .15, .15), (.10, .13, .13)], STONEW(), None, (bx, by, 2.05), seg=16, sub=2); bud(bx, by, 2.14, .11); H.cloth(bx, by - .11, 1.66, .34, .80, tail=.16)
    for u in (.25, 1.0): H.cloth(X + .09, u, F + .32, .30, .44, 'y', tail=.12)
    B.done()


# ------------------------------------------------------------------ stores and defence
def storehouse():
    """Royal granary: a brick store on a stone plinth, vaulted in tile, with two round silos."""
    B = yard(.95, .95); pave(B, -.93, .93, -.93, -.10); x, y, X, Y, F, G = -.08, .38, .80, .46, .24, 1.22
    box(2 * X + .16, 2 * Y + .16, F - .03, (x, y, F / 2), STONED()); brick_wall(B, x, y, X, Y, F, G)
    for u in (-X + .03, -.27, .27, X - .03): box(.09, .09, G - F, (x + u, y - Y, (F + G) / 2), STONEW())
    door(x, y - Y, F, 'S', .40, .80)
    for u in (-.54, .54):
        for k in range(3): box(.26, .05, .035, (x + u, y - Y - .01, .86 + k * .08), DARK())
    for u in (-.2, .2):
        for k in range(3): box(.05, .22, .035, (x + X + .01, y + u, .86 + k * .08), DARK())
    vault((x, y, G - .02), 0, -.98, 1.0, .64, .64, 5, pots=2, ps=.05)
    for sx, sy, r, h, c in ((.62, -.44, .27, .62, 0), (.14, -.60, .23, .50, 1)):     # silos of plastered brick with tiled caps
        loft([(0, r * 1.06, r * 1.06), (.08, r * 1.05, r * 1.05), (.09, r, r), (h, r * .94, r * .94)], WHITEW(), None, (sx, sy, .03), seg=24, sub=2); loft([(0, r * 1.08, r * 1.08), (.14, r * 1.02, r * 1.02)], OCHRE(), None, (sx, sy, .03), seg=24, sub=1)
        box(.15, .06, .17, (sx - .03, sy - r * .96, .34), LACQ()); box(.10, .07, .12, (sx - .03, sy - r * .98, .34), DARK())
        P = lambda q, t, r=r, sx=sx, sy=sy, h=h: Vector((sx + (r + .10) * (1 - q * .96) * math.cos(PI2 * t), sy + (r + .10) * (1 - q * .96) * math.sin(PI2 * t), .03 + h + .30 * q - .03 * math.sin(math.pi * q)))
        tiles(P, 3, thick=.04); finial(sx, sy, h + .32, .045)
    for a, b, c, k in ((-.62, -.40, .03, 8), (-.62, -.60, .03, -6), (-.60, -.50, .145, 14)): M.sack(a, b, c, k, .95, tone=k % 3)
    M.sack(-.34, -.74, .03, 0, .8, False, 1); D.basket(-.10, -.84, .11, .13, '#e8c04c'); D.pot(.90, -.80, .8, '#8f4526'); D.flag(-.88, -.86, 1.7, .40, .28); B.done()


def tower():
    """Watchtower of a timber-laced city wall: brick foot, planked shaft, railed gallery under a pyramid of tiles."""
    B = yard(.88, .88, .05); G, F = 1.02, 2.40; X = .60; brick_wall(B, 0, 0, X, X, .05, G); box(2 * X + .14, 2 * X + .14, .12, (0, 0, .09), STONED()); box(2 * X + .12, 2 * X + .12, .09, (0, 0, G + .02), STONEW()); lacq, w = LACQ(), WOOD2()
    for k in range(12): u = .15 + .09 * (k % 2); B.add(X - u / 2 + .015, -X + .02, .18 + k * .068, u, .08, .058, SAND); B.add(X - .02, -X + u / 2 - .015, .18 + k * .068, .08, u, .058, SAND)
    door(-.06, -X, .15, 'S', .36, .74); window(X, .04, .62, 'E', .10, .34)
    x = .50; box(2 * x - .06, 2 * x - .06, F - G, (0, 0, (F + G) / 2), WOOD())
    for k in range(9): u = -x + .055 + k * (2 * x - .11) / 8; box(.098, .05, F - G, (u, -x + .02, (F + G) / 2), mat(('#805536', '#734a2f', '#8a5e3d')[k % 3], .85, noise=.3, scale=12, grain=(3, 3, .5))); box(.05, .098, F - G, (x - .02, u, (F + G) / 2), mat(('#734a2f', '#8a5e3d', '#805536')[k % 3], .85, noise=.3, scale=12, grain=(3, 3, .5)))
    for z in (G + .14, (F + G) / 2, F - .16): box(2 * x + .06, .07, .10, (0, -x, z), lacq); box(.07, 2 * x + .06, .10, (x, 0, z), lacq)
    for u in (-x, x): box(.10, .10, F - G, (u, -x, (F + G) / 2), lacq)
    box(.10, .10, F - G, (x, x, (F + G) / 2), lacq)
    for z in (G + .42, F - .42): box(.09, .06, .22, (-.18, -x - .005, z), DARK()); box(.09, .06, .22, (.18, -x - .005, z), DARK()); box(.06, .09, .22, (x + .005, -.18, z), DARK()); box(.06, .09, .22, (x + .005, .18, z), DARK())
    p = .74; box(2 * p + .06, 2 * p + .06, .08, (0, 0, F + .04), w)
    for k in range(5): u = -.56 + k * .28; rod((u, -x, F - .24), (u, -p, F + .01), .030, lacq, seg=6); rod((x, u, F - .24), (p, u, F + .01), .030, lacq, seg=6)
    z = F + .08; balcony(-p, -p, p, -p, z, .32); balcony(p, -p, p, p, z, .32); balcony(-p, p, -p, -p, z, .32)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): rod((a * .58, b * .58, z), (a * .58, b * .58, z + .92), .040, lacq, seg=8)
    for a in (-.58, .58): box(1.36, .08, .08, (0, a, z + .92), lacq); box(.08, 1.36, .08, (a, 0, z + .92), lacq)
    hip(0, 0, .92, .92, 0, z + .90, z + 1.72, 6); finial(0, 0, z + 1.70, .095)
    M.shield((-.30, -p - .06, z + .16), .15); M.shield((.30, -p - .06, z + .16), .15); H.cloth(0, -p - .06, F - .02, .42, .92, tail=.18); H.cloth(p + .06, 0, F - .02, .42, .92, 'y', tail=.18)
    for k in range(3): M.spear(.70, .54 - k * .11, .02, 1.05, None, (-.08, 0))
    D.pot(-.74, -.74, .8, '#a8502c'); B.done()


WALK = .86       # the top of the brick of the rampart (was .66; 26 December: all walls a little bigger)


def wall():
    """One tile of a city rampart: earth cased in brick, with a palisade of pointed logs on top. Tiles stand side by side in any direction."""
    B = Blocks(); G = WALK; w = WOOD2(); brick_wall(B, 0, 0, .5, .5, .10, G, ('#9a5a40', '#8b4f39', '#a5664a', '#7f4734')); box(1.0, 1.0, .12, (0, 0, .06), STONED()); box(1.0, 1.0, .07, (0, 0, G + .02), STONEW())
    logs = [mat(c, .9, noise=.3, scale=12, grain=(3, 3, .5)) for c in ('#8a6242', '#7a5438', '#97704c', '#6e4a31')]
    for i in range(4):
        for j in range(4): x, y, h = -.375 + i * .25, -.375 + j * .25, .52 + .05 * ((i * 3 + j * 5) % 3); loft([(0, .118, .118), (h, .112, .112), (h + .17, .012, .012)], logs[(i + 2 * j) % 4], None, (x, y, G + .05), seg=8, sub=1)
    box(1.0, .05, .07, (0, -.475, G + .38), w); box(.05, 1.0, .07, (.475, 0, G + .38), w)
    B.done()


# ------------------------------------------------------------------ the army
def barracks():
    """Guards' hall: two storeys under a long tiled vault, a gallery for the watch, and a walled drill yard."""
    B = yard(1.45, 1.45); pave(B, -1.42, 1.42, -1.42, .05); x, y, X, Y, F, G, U = -.04, .72, 1.26, .56, .14, 1.20, .72; lacq = LACQ()
    box(2 * X + .16, 2 * Y + .16, F, (x, y, F / 2), STONED()); brick_wall(B, x, y, X, Y, F, G)
    box(.60, .07, .98, (x, y - Y - .01, F + .49), DARK())
    for q in (-1, 1): column(x + q * .37, y - Y - .06, F, G - .02, .055); 
    box(1.0, .18, .10, (x, y - Y - .05, G - .03), STONEW())
    for u in (-.92, .92): window(x + u, y - Y, .80, 'S', .28, .34)
    for u in (-.26, .26): window(x + X, y + u, .80, 'E', .24, .34)
    box(2 * X + .40, 2 * Y + .40, .08, (x + .06, y - .06, G + .04), WOOD2()); z = G + .08; yb = y - Y - .22; xb = x + X + .22
    for k in range(13): u = x - X + .08 + k * .20; rod((u, y - Y, G - .16), (u, yb, G + .01), .026, lacq, seg=6)
    for k in range(6): u = y - Y + .08 + k * .20; rod((x + X, u, G - .16), (xb, u, G + .01), .026, lacq, seg=6)
    box(2 * X - .10, 2 * Y - .12, U, (x, y, z + U / 2), WHITEW()); box(2 * X - .08, 2 * Y - .10, .14, (x, y, z + .07), OCHRE())
    balcony(x - X, yb, xb, yb, z, .28); balcony(xb, yb, xb, y + Y, z, .28)
    for k in range(5): u = x - X + k * (xb - x + X) / 4; rod((u, yb, z), (u, yb, z + U), .034, lacq, seg=8); box(.18, .08, .04, (u, yb, z + U - .02), lacq)
    for k in range(4): window(x - .90 + k * .60, y - Y + .06, z + .44, 'S', .24, .32)
    for u in (-.22, .22): window(x + X - .05, y + u, z + .44, 'E', .20, .32)
    box(xb - x + X + .2, .08, .07, ((xb + x - X) / 2, yb, z + U + .02), lacq); vault((x + .06, y - .02, z + U), 0, -1.48, 1.48, .86, .80, 6, pots=5, ps=.06)
    for u in (-.62, .62): M.shield((x + u, yb - .06, z + .15), .14)
    H.cloth(x, yb - .06, z + .30, .44, .62, tail=.14)
    # low yard wall with stone posts, weapons and a straw man
    for a, b in (((1.40, -1.40), (1.40, -.30)), ((.42, -1.40), (1.40, -1.40)), ((-1.40, -1.40), (-.42, -1.40))): bricks(B, *a, *b, .04, 5, .165, .068, .12, FIRED); box(abs(b[0] - a[0]) + .16, abs(b[1] - a[1]) + .16, .05, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .41), STONEW())
    for px, py in ((1.40, -1.40), (1.40, -.28), (.40, -1.40), (-.40, -1.40), (-1.40, -1.40)): box(.18, .18, .56, (px, py, .30), STONED()); box(.23, .23, .06, (px, py, .60), STONEW())
    for px in (-.40, .40): bud(px, -1.40, .63, .07)
    M.spear_rack(-.92, -.62, 0, 7); M.dummy(.82, -.72, 10); M.banner(-1.22, -1.02, 1.8, .42, .80); D.pot(1.16, -.06, .9, '#a8502c'); B.done()


def archery():
    """Archery yard: a long pillared gallery for the bowyers, and butts of earth and straw against a brick wall."""
    B = yard(1.45, 1.45); box(2.8, 2.8, .035, (0, 0, .02), mat('#a88457', 1, noise=.18, scale=5)); lacq = LACQ(); X0, X1, Y0, Y1, F, G = -1.36, .22, .22, 1.34, .14, 1.26; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    box(X1 - X0 + .1, Y1 - Y0 + .1, F, (cx, cy, F / 2), STONED()); pave(B, X0, X1, Y0, Y1, F + .01); box(X1 - X0, .10, G - F, (cx, Y1, (F + G) / 2), WHITEW()); box(X1 - X0 + .02, .13, .22, (cx, Y1, F + .11), OCHRE())
    for k in range(4): u = X0 + .08 + k * (X1 - X0 - .16) / 3; column(u, Y0 + .06, F, G, .058)
    column(X1 - .08, cy + .02, F, G, .058); column(X1 - .08, Y1 - .04, F, G, .058)
    box(X1 - X0 + .3, .11, .10, (cx, Y0 + .06, G + .04), lacq); box(.11, Y1 - Y0 + .2, .10, (X1 - .08, cy, G + .04), lacq)
    hip(cx, cy, (X1 - X0) / 2 + .26, (Y1 - Y0) / 2 + .24, .42, G + .06, G + .86, 6); 
    for u in (-.42, .42): finial(cx + u, cy, G + .92, .065)
    for k in range(5): M.bow(X0 + .26 + k * .26, F + .30, .72, None, Y1 - .10)
    box(1.24, .34, .06, (cx - .02, Y0 + .36, F + .38), TIMB()); box(1.1, .05, .34, (cx - .02, Y0 + .36, F + .18), lacq)       # bowyer's bench
    for k in range(6): rod((cx - .5 + k * .18, Y0 + .24, F + .43), (cx - .42 + k * .18, Y0 + .50, F + .43), .012, mat('#c99b5e', .8), seg=5)
    # brick wall behind the butts
    bricks(B, .34, 1.36, 1.42, 1.36, .04, 14, .165, .068, .12, FIRED); bricks(B, 1.38, .34, 1.38, 1.42, .04, 14, .165, .068, .12, FIRED); box(1.16, .18, .05, (.88, 1.36, 1.02), STONEW()); box(.18, 1.12, .05, (1.38, .88, 1.02), STONEW())
    for px, py in ((.32, 1.36), (1.38, 1.38), (1.38, .32)): box(.20, .20, 1.14, (px, py, .57), STONED()); box(.26, .26, .06, (px, py, 1.16), STONEW()); bud(px, py, 1.18, .07)
    M.target(.62, .92, .33, .60, 0, ((.1, .1, .1, .06), (-.3, -.1, -.05, .1), (.2, -.4, .08, .02))); M.target(1.10, .30, .33, .60, 12, ((0, .2, .1, .1), (.3, -.2, .1, 0)))
    # quivers and rack in the yard
    J = M.turned((-.70, -.62, 0), (0, 0, 0)); M.trestle(1.0, .70, J, (.22, .62))
    for k in range(6): M.bow(-.38 + k * .14, .04, .92, J, -.14)
    for q in (.40, .66): loft([(0, .08, .08), (.34, .10, .10)], lacq, None, (q, -.70, .03), seg=12, sub=1); [rod((q + .04 * math.cos(a), -.70 + .04 * math.sin(a), .3), (q + .07 * math.cos(a), -.70 + .07 * math.sin(a), .58), .012, mat('#f3ead4', .8), seg=5) for a in range(6)]
    for px, py in ((-1.38, -1.38), (-.46, -1.38), (.46, -1.38), (1.38, -1.38), (1.38, -.52)): box(.13, .13, .44, (px, py, .24), STONED()); box(.18, .18, .05, (px, py, .48), STONEW())
    for a, b in (((-1.38, -1.38), (-.46, -1.38)), ((.46, -1.38), (1.38, -1.38)), ((1.38, -1.38), (1.38, -.52))):
        for z in (.18, .36): rod((*a, z), (*b, z), .030, lacq, seg=8)
    M.banner(-1.18, -1.05, 1.8, .42, .80); M.banner(1.12, -1.02, 1.7, .42, .78); B.done()


def stable():
    """Royal stables: arched brick stalls under one long tiled roof, a chariot wheel to mend, hay and water."""
    B = yard(1.45, 1.45); box(2.8, 2.8, .035, (0, 0, .02), mat('#a88457', 1, noise=.18, scale=5)); lacq = LACQ(); X0, X1, Y0, Y1, G = -1.36, 1.20, .16, 1.32, 1.40; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; n = 4; w = (X1 - X0) / n
    box(X1 - X0 + .12, Y1 - Y0 + .12, .08, (cx, cy, .05), STONED()); box(X1 - X0, .10, G, (cx, Y1 - .05, G / 2), mat('#6e5646', 1)); brick_wall(B, X1 - .06, cy, .06, (Y1 - Y0) / 2, .08, G, faces='SE'); window(X1, cy - .26, .92, 'E', .22, .32); window(X1, cy + .28, .92, 'E', .22, .32); box(.05, Y1 - Y0 + .03, .06, (X1 + .012, cy, .44), STONEW())
    for k in range(n + 1): u = X0 + .06 + k * (X1 - X0 - .12) / n; column(u, Y0, .08, G - .06, .062)
    for k in range(1, n): box(.07, Y1 - Y0 - .1, .84, (X0 + .06 + k * (X1 - X0 - .12) / n, cy + .05, .50), WHITEW())
    box(X1 - X0 + .3, .12, .10, (cx, Y0, G), lacq); box(X1 - X0 + .02, .06, .12, (cx, Y0 + .02, G - .10), OCHRE())
    mid = [X0 + .06 + (k + .5) * (X1 - X0 - .12) / n for k in range(n)]
    for k in (0, 2, 3): box(w - .20, .05, .46, (mid[k], Y0 - .01, .34), lacq); box(w - .16, .07, .05, (mid[k], Y0 - .02, .58), TIMB()); box(w - .16, .07, .05, (mid[k], Y0 - .02, .16), TIMB())
    A.hay(mid[0], Y0 + .55, .22, .30, .70, 420, .08); H.cloth(mid[3], Y0 - .06, .62, .34, .40, tail=.08)
    b = A.horse.Beast('horse', '#5a2f1a'); b.show(-1); b.pose({}, neck=2, head=-6); b.root.rotation_euler = (0, 0, R(-108)); b.root.location = (mid[1] + .04, Y0 + .14, .08); b.root.scale = (.88,) * 3; A.flee(b)
    hip(cx, cy, (X1 - X0) / 2 + .24, (Y1 - Y0) / 2 + .26, .92, G + .04, G + .86, 6); [finial(cx + u, cy, G + .92, .065) for u in (-.92, 0, .92)]
    for u in (-.55, .55):     # two dormers with horseshoe windows
        vault((cx + u, cy - .16, G + .30), -90, 0, .56, .24, .38, 3, detail=1)
    # yard
    for px, py in ((.30, -1.38), (1.38, -1.38), (1.38, -.62), (1.38, .02)): box(.15, .15, .50, (px, py, .27), STONED()); box(.20, .20, .05, (px, py, .54), STONEW())
    for a, b_ in (((.30, -1.38), (1.38, -1.38)), ((1.38, -1.38), (1.38, .02))):
        for z in (.20, .40): rod((*a, z), (*b_, z), .032, lacq, seg=8)
    A.hay(.98, -.92, .30, .32, .44, 700); box(.80, .34, .26, (-.42, -.56, .14), STONED()); box(.68, .22, .03, (-.42, -.56, .26), A.WATER()); A.litter(-1.0, 1.0, -1.2, 0, 160)
    w0 = M.turned((.50, -.36, .40), (78, 0, 14)); tube(ringpts(.36, .36, 0, n=28), .036, lacq, w0, closed=True); ball(.07, GOLD(), w0, (0, 0, 0), (1, 1, 1)); [rod((0, 0, 0), (.35 * math.cos(PI2 * k / 10), .35 * math.sin(PI2 * k / 10), 0), .017, TIMB(), w0, seg=6) for k in range(10)]
    M.banner(-1.16, -1.0, 1.8, .42, .80); B.done()


def elephantpen():
    """Elephant stables: a roof of palace height on stone pillars, brick walls behind, and a gate with banners."""
    B = yard(1.95, 1.95, .06); box(3.8, 3.8, .035, (0, 0, .02), mat('#a88457', 1, noise=.18, scale=5)); lacq = LACQ()
    for a in ((-1.84, 1.84, 1.84, 1.84), (-1.84, -1.70, -1.84, 1.84)): bricks(B, *a, .04, 14, .19, .078, .14, FIRED)
    box(3.86, .22, .06, (0, 1.84, 1.16), STONEW()); box(.22, 3.66, .06, (-1.84, .06, 1.16), STONEW())
    X0, X1, Y0, Y1, G = -1.10, 1.56, .34, 1.62, 2.06; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; box(X1 - X0 + .3, Y1 - Y0 + .3, .07, (cx, cy, .06), STONED()); pave(B, X0 - .1, X1 + .1, Y0 - .1, Y1 + .1, .10)
    for x in (X0, cx, X1):
        for y in (Y0, Y1): column(x, y, .08, G, .105)
    for y in (Y0, Y1): box(X1 - X0 + .5, .16, .14, (cx, y, G + .06), lacq)
    for x in (X0, X1): box(.16, Y1 - Y0 + .4, .14, (x, cy, G + .06), lacq)
    hip(cx, cy, (X1 - X0) / 2 + .34, (Y1 - Y0) / 2 + .34, .86, G + .10, G + .98, 7); zz = G + .96
    box(1.24, .62, .30, (cx, cy, zz - .10), WHITEW())       # raised lantern roof lets the heat out
    for k in range(5): box(.14, .05, .16, (cx - .46 + k * .23, cy - .31, zz - .06), DARK())
    for k in range(2): box(.05, .16, .16, (cx + .62, cy - .14 + k * .28, zz - .06), DARK())
    vault((cx, cy, zz + .04), 0, -.78, .80, .44, .40, 4, pots=3, ps=.05)
    b = A.elephant.Beast('elephant', '#625a51'); b.show(-1); b.pose({'FL': (8, -4), 'RR': (-6, 0)}, neck=-4, tail=6, ear=10); b.root.rotation_euler = (0, 0, R(-112)); b.root.location = (.42, -.10, .01); A.flee(b)
    # stone posts and thick rails; the gate has two tall pillars
    P = [(.10, -1.82), (.96, -1.82), (1.82, -1.82), (1.82, -.92), (1.82, 0), (1.82, .92), (1.82, 1.80)]
    for p in P: box(.20, .20, .80, (*p, .40), STONED()); box(.27, .27, .07, (*p, .82), STONEW())
    for a, c in zip(P, P[1:]):
        for z in (.28, .58): rod((*a, z), (*c, z), .058, lacq, seg=10)
    for x in (-1.50, -.20): column(x, -1.82, .04, 1.95, .11); bud(x, -1.82, 1.95, .12); H.cloth(x, -1.96, 1.58, .36, .86, tail=.16)
    box(1.36, .10, .12, (-.85, -1.82, 1.60), lacq); box(1.36, .10, .12, (-.85, -1.82, 1.38), lacq); [box(.05, .06, .14, (-1.30 + k * .18, -1.82, 1.49), TIMB()) for k in range(6)]
    # fodder, water basin, pots
    box(.96, .60, .30, (1.10, -1.02, .16), STONED()); box(.82, .46, .03, (1.10, -1.02, .31), A.WATER()); green = ['#6d8f34', '#829f42', '#557629', '#98ad50']; A.hay(1.40, -.30, .28, .34, .46, 600, .01, green + ['#c9b04e'], '#43581f'); A.litter(.3, 1.6, -1.4, .1, 120, .03, green + A.HAY)
    A.hay(-1.40, 1.30, .30, .34, .60, 600); D.pot(-1.52, .72, 1.3, '#a8502c'); D.pot(-1.56, .40, 1.0, '#8f4526'); B.done()


THINGS = {'wall_a2': dict(fn=wall, size=1, up=124, side=70, colours=48, flat=True), 'town_a2': dict(fn=town, size=H.HALLTILES, up=330, side=310, colours=96), 'house_a2': dict(fn=house, size=2, up=200, side=130), 'house2_a2': dict(fn=house2, size=2, up=180, side=130), 'house3_a2': dict(fn=house3, size=2, up=200, side=130),
          'storehouse_a2': dict(fn=storehouse, size=2, up=180, side=130), 'tower_a2': dict(fn=tower, size=2, up=260, side=250), 'barracks_a2': dict(fn=barracks, size=3, up=240, side=150), 'range_a2': dict(fn=archery, size=3, up=200, side=130),
          'stable_a2': dict(fn=stable, size=3, up=210, side=130), 'elephantpen_a2': dict(fn=elephantpen, size=4, up=270, side=170, colours=88)}
if __name__ == '__main__': run(THINGS)
