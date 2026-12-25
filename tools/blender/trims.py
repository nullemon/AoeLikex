"""The carved parts of the play screen and of the first gate, cut on the bench of carve.py: lintel with its birds and beasts, cornice, half pillars, the niche of the
portrait, the frame of the map, the jamb of the pause door, the beam, pillar and capital of the first screen.

    python3 tools/blender/trims.py <outdir> look:<piece>:<age>     draft without Blender, 4 times enlarged
    python3 tools/blender/trims.py <outdir> <piece>[:age],...      Blender; writes <piece><age>.png (1x) and <piece><age>@2x.png
"""
import sys
import frieze as fz
from frieze import *

R_ = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def slab(W, H, pad=0, padv=0):
    """A bench whose y runs down from the upper edge, as on the screen. pad: a piece that repeats sideways."""
    c = Cut(W + 2 * pad, H + 2 * padv, 0, 0, 1.); c.A = np.array([[1, 0, pad], [0, 1, padv]], float); c.W, c.Hh, c.pad, c.padv = W, H, pad, padv; return c


def rect(c, x0, y0, x1, y1, col=ROCK, h=3., r=2., **kw): return c.lay(c.shape(('raw', R_(x0, y0, x1, y1))), col, h, r, **kw)


def petals(c, x0, x1, y0, y1, step, col=PALE, in_=COL, z=None, back=ROCK):
    """Lotus petals hanging with their tips down, a smaller one between each pair."""
    n = max(1, int(round((x1 - x0) / step))); u = (x1 - x0) / n; h = y1 - y0
    for i in range(-1, n + 1): x = x0 + (i + 1) * u; c.poly([(x - u * .34, y0, 1), (x + u * .34, y0, 1), (x + u * .26, y0 + h * .6), (x, y1 - h * .06, 1), (x - u * .26, y0 + h * .6)], back, 2, 1.6, z=(c.z if z is None else z) - 1, ink=.8)
    for i in range(-1, n + 1):
        x = x0 + (i + .5) * u; P = c.poly([(x - u * .43, y0, 1), (x + u * .43, y0, 1), (x + u * .43, y0 + h * .45), (x + u * .24, y0 + h * .78), (x, y1, 1), (x - u * .24, y0 + h * .78), (x - u * .43, y0 + h * .45)], col, 2.8, 2.4, z=z, ink=.8)
        if in_ is not None and u > 5: c.on(c.shape(('poly', [(x - u * .2, y0 + .4, 1), (x + u * .2, y0 + .4, 1), (x + u * .2, y0 + h * .42), (x, y0 + h * .74, 1), (x - u * .2, y0 + h * .42)])), in_, P, .5, 1, .4, -.6)


def lotus(c, x, y, r, n=8, ring=True, col=PALE, heart=COL):
    """The great lotus in a disc."""
    if ring: c.disc(x, y, r, r, col, 2.6, 2.2); c.lay(c.shape(('disc', x, y, r * .86)), COL, .6, 1, z=c.z + .4, ink=.7)
    r *= .84 if ring else 1.
    for i in range(n): a = (i + .5) * 2 * pi / n; petal(c, x, y, a, r * .5, r, 2 * pi / n * r * .34, BODY)
    for i in range(n): a = i * 2 * pi / n; petal(c, x, y, a, r * .26, r * .93, 2 * pi / n * r * .33, col)
    c.disc(x, y, r * .3, r * .3, heart, 2.6, ink=.8)
    if r > 11: c.disc(x, y, r * .1, r * .1, col, 2, ink=.5); [c.pit(x + r * .2 * cos(k * pi / 3), y + r * .2 * sin(k * pi / 3), .5, None, PALE, -.4) for k in range(6)]


def petal(c, x, y, a, r0, r1, w, col, vein=True):
    q = lambda u, v: (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)); m = r0 + (r1 - r0) * .55; P = c.poly([q(r0, -w * .5), q(m, -w), q(r1, 0) + (1,), q(m, w), q(r0, w * .5)], col, 2.4, max(1, w * .8), ink=.8)
    if vein and w * c.u > 2.6: c.cut([q(r0 + (r1 - r0) * .2, 0), q(r0 + (r1 - r0) * .72, 0)], .6, P, SHADE, .6)


# ------------------------------------------------------------------ birds, beasts and flowers for the narrow friezes; 1 unit is 1 px where the frieze is 23 high
NECKS = {'alert': [(4.6, 9), (8, 11.6), (7.6, 15.6), (9.4, 18.6)], 'reach': [(4.6, 9), (9, 10.6), (13, 12.6)], 'back': [(4.6, 9), (8.6, 12), (7.4, 16.6), (3.4, 17.6)], 'feed': [(4.6, 9), (10, 10.4), (12.4, 7), (13, 3.4)]}
def goose(c, neck='alert', wing='shut', step=0):
    """The wild goose of the friezes."""
    d = 2 if step else 0; c.limb([(-1, 6), (-2 - d, 2.6), (-2.4 - d, .8)], [1.7, 1.3], PALE, 1.4, ink=.7); c.limb([(-3 - d, .7), (.6 - d, .6)], [1.3], PALE, 1.4, ink=.7); c.limb([(2, 6), (3 + d, 2.8), (2.8 + d, .8)], [1.7, 1.3], PALE, 1.4, ink=.7); c.limb([(2.6 + d, .7), (6 + d, .6)], [1.3], PALE, 1.4, ink=.7)
    big = c.u > 1.2
    for a, L in ((196, 8), (178, 9.4), (160, 8.4)): c.leaf(-5.6, 9, a, L, 4, (PALE, COL, PALE)[int(a == 178)], (COL, PALE)[int(a == 178)] if big else None, 2, ink=.7)
    if wing == 'up':
        for i, a in enumerate((138, 118, 98, 80)): c.leaf(0, 10.4, a, 11.6 - i * .4, 4.2, (PALE, COL)[i % 2], None, 2, ink=.8)
    c.poly([(-9, 10.6), (-4, 12.6), (2, 12.2), (6.4, 9.4), (6, 6), (1, 4.2), (-5, 5.6)], PALE, 3.4, 4)
    if wing == 'shut': [c.leaf(4.4 - i * 1.2, 9.8 - i * 1.7, 180 - 3 * i, 11.4 - 1.4 * i, 3.5, (COL, BODY, COL)[i], None, 1.6, ink=.7) for i in (2, 1, 0)]
    n = NECKS[neck]; N = c.limb(n, [4.6, 3.4, 2.6, 2.6], PALE, 3, soft=(4, 8.6, 3)); x, y = n[-1]
    if big: [c.cut([(p + 1.6 * sin(t), q - 1.6 * cos(t)), (p + .5 * cos(t), q + .5 * sin(t)), (p - 1.6 * sin(t), q + 1.6 * cos(t))], .8, N, COL, .6) for p, q, t in along(n, 1.7)[1:-1]]
    f = -1 if neck == 'back' else 1; t = -70 if neck == 'feed' else 0
    with c.at(x, y, t): c.poly([(f * 1, 1.5, 1), (f * 6, -.2, 1), (f * 1, -1.5, 1)], COL, 2, 1.2, ink=.7); c.disc(f * .4, .2, 2.3, 2., PALE, 2.6); c.pit(f * .9, .6, .6)


def peacock(c, up=False):
    """Its train laid down behind, or spread."""
    big = c.u > 1.2
    if up and big:
        for r, n, w in ((14.4, 13, 2.2), (9.6, 9, 2.)):
            for i in range(n):
                a = rad(190 - i * 200 / (n - 1)); x, y = -1 + r * cos(a), 7.6 + r * .96 * sin(a); c.limb([(-1, 8), (x, y)], [1, 2], (PALE, BODY)[i % 2], 1.6, ink=.7); c.disc(x, y, w, w, PALE, 2.4, ink=.8); c.disc(x, y, w * .58, w * .58, COL, 1.6, ink=.5); c.disc(x, y, w * .24, w * .24, PALE, 1.4, ink=0)
    elif up:
        for i in range(9):
            a = rad(180 - 14 - i * 19); x, y = -1 + 13.6 * cos(a), 7.6 + 13.4 * sin(a); c.limb([(-1, 8), (x, y)], [1.6, 2.4], PALE, 1.6, ink=.7); c.disc(x, y, 2.5, 2.5, PALE, 2.4, ink=.8); c.disc(x, y, 1.2, 1.2, COL, 1.6, ink=0)
    elif big:
        for i in range(7):
            x, y = -22 + abs(i - 2) * 1.1, 13.4 - i * 2.05; q = [(-3, 9.6 - i * .5), (-11, 11 - i * 1.4), (x, y)]; c.limb(q, [1.6, 1.8, 1.4], (PALE, BODY)[i % 2], 1.8, ink=.7); [c.disc(p, v, 1.05, .95, (COL, PALE)[i % 2], 1.6, ink=.5) for p, v, _ in along(q, n=6)[2:-1]]
            c.disc(x, y, 1.9, 1.7, PALE, 2.4, ink=.8); c.disc(x, y, 1., .95, COL, 1.4, ink=.4)
    else:
        for i in range(4): x, y = -20 + i * 1.4 + (i == 3) * 2, 12.6 - i * 3.5; c.limb([(-3, 9.6 - i * .8), (-11, 10.8 - i * 2.4), (x, y)], [2.4, 2.2, 1.8], (PALE, BODY)[i % 2], 1.8, ink=.7); c.disc(x, y, 2.3, 2.3, PALE, 2.4, ink=.8); c.pit(x, y, 1., None, COL)
    for x in (-1, 2.6): c.limb([(x, 6), (x + .6, .8)], [1.5, 1.2], PALE, 1.4, ink=.7); c.limb([(x + .2, .7), (x + 3.6, .6)], [1.2], PALE, 1.2, ink=.7)
    c.poly([(-6, 9.6), (-1, 11.6), (4.6, 10), (5, 6.4), (0, 4.4), (-5, 6.4)], PALE, 3.2, 3.6); c.leaf(3.6, 8.6, 184, 9, 4, COL, None, 1.8, ink=.7); c.limb([(3.4, 8.6), (6.4, 12), (5.4, 15.6), (6.8, 18)], [4.4, 3, 2.4, 2.4], PALE, 2.8, soft=(3, 8, 2.6))
    if big: [c.cut([(p + 1.7 * sin(t), q - 1.7 * cos(t)), (p + .6 * cos(t), q + .6 * sin(t)), (p - 1.7 * sin(t), q + 1.7 * cos(t))], .8, None, COL, .6) for p, q, t in along([(3.4, 8.6), (6.4, 12), (5.4, 15.6), (6.8, 18)], 1.5)[1:-2]]; [c.cut([(1.6 - i * 2.4, 9.8), (-1 - i * 2.4, 8.2)], .7, None, PALE, -.2) for i in range(3)]
    c.poly([(7.4, 19, 1), (11.6, 17.4, 1), (7.4, 16.8, 1)], COL, 1.8, 1, ink=.6); c.disc(7, 18, 2, 1.8, PALE, 2.4); c.pit(7.6, 18.3, .55); [c.limb([(6.6, 19.6), (6.6 + q, 22.4)], [.9], PALE, 1, ink=.5) for q in (-2, 0, 2)]


def deer(c, leap=True):
    L = [([(-7, 8.6), (-12, 5.6), (-15, 2.4)], [(-6, 8.4), (-9.6, 4.6), (-12, 1.4)], [(6, 9), (11, 8.4), (13.4, 5)], [(7, 9.4), (12.6, 10), (15.6, 7.4)]), ([(-6, 8), (-7.6, 4.6), (-6.4, .8)], [(-7, 8), (-10, 4.6), (-9.6, .8)], [(5, 8.4), (4.4, .8)], [(6.6, 8.6), (8, 4.6), (7.4, .8)])][0 if leap else 1]
    for q in (L[0], L[2]): c.limb(q, [3, 2, 1.5], BODY, 2, ink=.7)
    c.limb([(-8.6, 11.4), (-11, 12.6)], [2.2, 1.4], PALE, 1.6, ink=.7); B = c.poly([(-9.4, 9), (-8, 12), (-2, 12), (4, 12.4), (8, 12.2), (8, 9), (3, 7.8), (-3, 7.6)], PALE, 3.2, 3.4)
    for q in (L[1], L[3]): c.limb(q, [4, 2, 1.5], PALE, 2.4, soft=(*q[0], 2.4), ink=.7)
    c.limb([(7, 11), (9.4, 14.4), (10, 16.8)], [4.4, 3, 2.6], PALE, 2.8, soft=(6.4, 10.6, 2.8)); c.limb([(9.6, 18.4), (7, 20), (7.4, 24)], [1.2, 1, .7], PALE, 1.4, ink=.6); c.limb([(7.4, 20.4), (5, 22.4)], [.9, .6], PALE, 1.4, ink=.6); c.limb([(9.8, 18.4), (10.4, 21), (12.6, 23)], [1.1, .7], PALE, 1.4, ink=.6); c.leaf(9, 17.6, 170, 3.6, 2, PALE, None, 1.6, ink=.6); c.poly([(8.6, 18.6), (11, 19), (15, 16.6), (14.4, 15.4), (10, 15.4)], PALE, 2.6, 1.8); c.pit(11.2, 17.6, .6)
    [c.on(c.shape(('disc', x, y, .85)), COL, B, .4, .8) for x, y in ((-6, 10.6), (-3, 9.6), (0, 10.8), (3, 9.8), (5.4, 11))]
    if c.u > 1.2: c.dots([(6, 12.4), (8, 11.4), (10.6, 12.6)], 1.2, 2.8, COL, None, .5); c.cut([(11.6, 16.2), (14.6, 16.2)], .6, None, SHADE); [c.on(c.shape(('disc', x, y, .6)), COL, B, .4, .6) for x, y in ((-7.6, 9.4), (-4.4, 11), (-1.4, 9), (1.6, 11.4), (4.4, 9.2))]


def tusker(c, up=True):
    for x in (-5.6, 5.4): c.poly([(x - 2.6, 9), (x - 2.2, .4, 1), (x + 2.2, .4, 1), (x + 2.6, 9)], BODY, 2, 2, ink=.7)
    c.poly([(-11, 6), (-10.6, 12), (-5, 15.4), (2, 15.6), (8, 14.6), (9, 9), (5, 6.4), (-2, 5.6)], PALE, 4, 5)
    for x in (-8.4, 2.8): L = c.poly([(x - 2.6, 9), (x - 2.4, .4, 1), (x + 2.4, .4, 1), (x + 2.8, 9)], PALE, 3, 2.4, soft=(x, 9, 3), ink=.7); c.rib([(x - 3, 2.8), (x + 3, 2.8)], 1.1, COL, L, 1, .3)
    c.limb([(-10.6, 11), (-12.8, 7), (-12.4, 4)], [1.4], PALE, 1.4, ink=.6); C = c.poly([(-5.4, 16, 1), (2.6, 16.2, 1), (3.2, 7.4, 1), (-5.8, 7.2, 1)], COL, 2, 2); c.rib([(-4.8, 8.6), (2.2, 8.8)], 1.2, PALE, C, 1, .3); c.flower(-1.4, 12.2, 2.4, 6, PALE, None, C, 0)
    q = [(11, 11.6), (15, 10), (17, 13), (15.6, 16.6)] if up else [(11, 11.6), (14.4, 8.6), (14.2, 4), (16, 1.6)]; c.lay(c.shape(('poly', [(6.6, 9), (7.6, 14.6), (10.6, 17), (13.4, 14.6), (13.4, 10), (10, 7.6)]), ('line', q, [6, 3.6, 2.6, 2])), PALE, 4, 3.6); c.limb([(12, 9), (14.4, 7.4), (16.4, 8.2)], [1.6, 1], PALE, 1.8, ink=.7); c.pit(11.6, 12.8, .65)
    E = c.poly([(8.6, 15), (4.6, 15), (3.8, 11.4), (6.4, 7.6), (8.6, 11)], COL, 2, 1.6); c.cut([(6.4, 13.4), (6, 11)], .6, E, PALE, -.2)


def lily(c, h=14, col=COL, tip=PALE, lean=0.):
    """A lotus on its stalk, seen from the side."""
    c.limb([(0, 0), (lean * .3 - .8, h * .4), (lean, h - 4)], [1.3], PALE, 1.6, ink=.7)
    with c.at(lean, h - 4.4, -lean * 3):
        for a, L in ((14, 7), (166, 7), (40, 8), (140, 8), (66, 8.8), (114, 8.8), (90, 9)): c.leaf(0, 0, a, L, 4.2, tip if a in (90, 40, 140) else col, None, 2.4, ink=.8)


def sprig(c, h=8, col=PALE):
    for a, L in ((44, h), (136, h), (90, h * 1.15)): c.leaf(0, 0, a, L, h * .42, col if a != 90 else COL, None, 2, ink=.7)


def daisy(c, r=4, col=COL, heart=PALE): [c.leaf(0, 0, 22 + i * 60, r, r * .74, col, None, 2, ink=.7) for i in range(6)]; c.disc(0, 0, r * .36, r * .36, heart, 2.4, ink=.6)


def parade(c, W, y, k, n):
    """Birds and beasts going both ways between lotuses; nothing is the same twice."""
    who = [lambda c: goose(c, 'alert', 'shut', 1), lambda c: peacock(c), lambda c: deer(c), lambda c: goose(c, 'feed', 'shut'), lambda c: tusker(c), lambda c: goose(c, 'back', 'up', 1), lambda c: peacock(c, True), lambda c: goose(c, 'reach', 'up'), lambda c: deer(c, False), lambda c: goose(c, 'alert', 'up', 1), lambda c: tusker(c, False), lambda c: goose(c, 'back', 'shut')]
    off = [0, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; u = W / n
    for t in (-1, 0, 1):
        for i in range(n):
            x = (i + .3) * u + t * W
            if not -60 < x < W + 60: continue
            s = i % 12; fl = s in (3, 5, 8, 10)
            for dx, f, hh in ((.42, 0, 13 + i % 3), (.60, 1, 8), (.27, 2, 0)):
                X = x + dx * u
                with c.at(X, y, 0, k): c.stack.append(c.A); c.A = c.A @ np.diag([1., -1., 1.]); (lily(c, 17 + i % 2 * 2, COL, PALE, 1.5 * (-1) ** i) if f == 0 else (c.stack.append(c.A), setattr(c, 'A', c.A @ np.array([[1, 0, 0], [0, 1, (14 if (i % 2) else 7)], [0, 0, 1.]])), daisy(c, 4.6, (COL, PALE)[i % 2], (PALE, COL)[i % 2]), setattr(c, 'A', c.stack.pop())) if f == 1 else sprig(c, 8, (PALE, BODY)[i % 2])); c.A = c.stack.pop()
            with c.at(x - 2 + off[s], y, 0, k):
                c.stack.append(c.A); c.A = c.A @ np.diag([-1. if fl else 1., -1., 1.]); b = Cut(math.ceil(44 * k) + 8, math.ceil(26 * k) + 4, (22 * k + 4), 25 * k, k, fl); who[s](b); p = c.T([(0, 0)])[0]; c.A = c.stack.pop(); put(c, b, *p, 0, 1.5, 1.5)


def lintel(small=False, beasts=True):
    """The beam along the top, 40 px high (30 on phones), 768 or 576 long with its frieze, 96 plain."""
    W, H = ((576 if small else 768) if beasts else 96), (30 if small else 40); c = slab(W, H, 24); k = .72 if small else 1.; f0, f1 = (3.4, 21) if small else (4.2, 28); X0, X1 = -30, W + 30
    c.z = 0; rect(c, X0, -8, X1, f1 + 3, ROCK, 1, 1); c.z = 1
    if beasts: c.H[c.shape(('raw', R_(X0, f0, X1, f1))).s] = -6; F = c.shape(('raw', R_(X0, f0, X1, f1))); c.P[F.s] = GROUND_
    rect(c, X0, -8, X1, f0 - .8, PALE, 2.4, 1.6, ink=.9)
    if beasts: c.z = -5; parade(c, W, f1 - .8, k, 12)
    c.z = 1; petals(c, 0, W, f1 + 2.6, H - .4, 8 if not small else 6.4); rect(c, X0, f1 + .2, X1, f1 + 3, PALE, 2.6, 1.4, ink=.9)
    if beasts: n = int(W / 6); [c.on(c.shape(('disc', (i + .5) * W / n, f1 + 1.6, .8)), COL, None, .6, 1) for i in range(-4, n + 4)]
    return c


def place(c, fn, x, y, k, w, h, ox, oy, flip=False, gap=1.6, z=0., **kw):
    """A figure of frieze.py (y upwards) set on a bench of this file; w, h, ox, oy in its own units."""
    b = Cut(math.ceil(w * k) + 8, math.ceil(h * k) + 8, ((w - ox) if flip else ox) * k + 4, oy * k + 4, k, flip); fn(b, **kw); p = c.T([(x, y)])[0]; put(c, b, *p, z, gap, 1.6)


def recess(c, x0, y0, x1, y1, z=-6, col=GROUND_):
    F = c.shape(('raw', R_(x0, y0, x1, y1))); c.H[F.s] = np.where(F.m, z, c.H[F.s]); c.P[F.s] = np.where(F.m, col, c.P[F.s]); c.M[F.s] |= F.m
    e = nd.distance_transform_edt(np.pad(F.m, 1))[1:-1, 1:-1] / K; r = F.m & (e < 1.1); c.P[F.s][r] = INK; return F


def hole(c, sh, rim=1.):
    """Cut right through: a picture or the map is seen there. A thin dark edge stays."""
    e = nd.distance_transform_edt(np.pad(sh.m, 1))[1:-1, 1:-1] / K; r = sh.m & (e <= rim); c.P[sh.s][r] = INK; c.H[sh.s][r] = -3; c.M[sh.s][sh.m & ~r] = False


def cornice(small=False):
    """Upper edge of the wall below: 18 px high, 7 on phones, 108 a repeat."""
    W, H = 108, (7 if small else 18); c = slab(W, H, 16); X0, X1 = -20, W + 20
    rect(c, X0, -8, X1, 3 if small else 12, ROCK, 1, 1)
    if small: petals(c, 0, W, 2.4, 6.8, 6, PALE, COL); rect(c, X0, -8, X1, 2.4, PALE, 2, 1.4, ink=.8); return c
    c.z = 1; petals(c, 0, W, 10, 17.8, 9)
    rect(c, X0, 8.6, X1, 11.2, PALE, 2.4, 1.3, ink=.8); rect(c, X0, -8, X1, 2.6, PALE, 2.4, 1.6, ink=.8); recess(c, X0, 3, X1, 8.2, -3, COL)
    for i in range(-2, 11): x = (i + .5) * 12; c.z = -3; c.lay(c.shape(('raw', [(x - 3.4, 5.6), (x, 3.7), (x + 3.4, 5.6), (x, 7.5)])), PALE, 2, 1.2, ink=.8); c.disc(x + 6, 5.6, 1.4, 1.4, PALE, 2, ink=.7)
    return c


def pilaster():
    """Half pillar between two bays, 18 x 144."""
    c = slab(18, 144); x = 9.; rect(c, 1.6, 6, 16.4, 138, ROCK, 5, 7); [c.cut([(q, 28), (q, 124)], .8, None, INK, 1, False) for q in (5.4, 12.6)]; c.z = 2
    for y0, y1, w, col in ((0, 5, 9, PALE), (5.6, 9.4, 7.6, COL), (27, 30, 7.8, PALE), (117, 120.4, 7.8, PALE), (137.6, 144, 9, PALE)): rect(c, x - w, y0, x + w, y1, col, 3, 1.8)
    B = c.poly([(2.2, 10, 1), (15.8, 10, 1), (16.6, 17), (15, 23), (15.4, 26.6, 1), (2.6, 26.6, 1), (3, 23), (1.4, 17)], PALE, 4, 6); [c.cut([(x + q * 2.7, 10.4), (x + q * 3.1, 17), (x + q * 2.6, 26)], .8, B, INK, 1, False) for q in (-1.6, -.55, .55, 1.6)]
    B = c.poly([(4, 121, 1), (14, 121, 1), (16.6, 128), (15.8, 136.6, 1), (2.2, 136.6, 1), (1.4, 128)], PALE, 4, 6); [c.cut([(x + q * 1.8, 121.4), (x + q * 3.2, 129), (x + q * 2.8, 136)], .8, B, COL, 1, False) for q in (-1.6, -.55, .55, 1.6)]
    for y, r in ((73.5, 8.4), (42.5, 5.4), (104.5, 5.4)): lotus(c, x, y, r, 8 if r > 6 else 6)
    for y, a in ((52, 1), (61, -1), (86, 1), (95, -1)): c.disc(x, y + a * .4, 1.7, 1.7, PALE, 2.4)
    return c


def arch():
    """Niche of the portrait, 116 x 144: the horseshoe gable of the cave fronts, flowers in its corners, a rail of lotuses for a sill."""
    W, H = 116, 144; c = slab(W, H); u = H / 332; cx, cy = W / 2, 160 * u; sill = 126.4
    def out(r, tip):
        r, tip = r * u, tip * u; q = [(cx + r * sin(a), cy - r * cos(a)) for a in np.linspace(rad(20), rad(144), 24)]; L = [(2 * cx - x, y) for x, y in q[::-1]]; return [(cx, cy - r - tip), (cx + r * .15, cy - r - tip * .3), *q, (cx + r * .80, sill + 4), (cx - r * .80, sill + 4), *L, (cx - r * .15, cy - r - tip * .3)]
    rect(c, 0, 0, W, H, ROCK, 1, 1); recess(c, 3.4, 3.4, W - 3.4, sill, -7)
    c.z = 0; fr = c.shape(('raw', R_(0, 0, W, H))); inn = c.shape(('raw', R_(3, 3, W - 3, H))); m = fr.m.copy(); m[c.within(fr, inn)] = False; c.lay(Shape(fr.s, m), PALE, 2.4, 1.5, ink=.9)
    c.z = -7
    for f in (-1, 1):          # corners: a lotus above, buds and leaves; below a flower between leaves
        q = lambda x: cx + f * x
        for x, y, a, L in ((49, 9, 150, 13), (52, 32, 96, 13), (29, 8, 172, 11), (51, 100, -88, 12), (45, 119, 176, 9), (52, 118, -92, 14)): c.leaf(q(x), y, -a if f > 0 else a - 180, L, 6, PALE if x in (29, 51) else COL, INK if x in (29, 51) else PALE, 2.4, ink=.9)
        for x, y, r, n in ((44.4, 17.4, 9, 8), (48.4, 111, 6.6, 6)): lotus(c, q(x), y, r, n, False)
        c.disc(q(33.5), 9, 2.2, 2.2, PALE, 2.4); c.disc(q(52.4), 33.6, 2.2, 2.2, PALE, 2.4)
    c.z = 0; Z = c.lay(c.shape(('raw', out(124, 26))), PALE, 4.4, 2.6, ink=1.8); I = c.lay(c.shape(('raw', out(116, 21))), COL, .6, 1, z=1.6, ink=.8); q = [p for p in out(109, 17)]; L = len(q)
    c.dots([(cx + 109 * u * sin(rad(a)), cy - 109 * u * cos(rad(a))) for a in np.linspace(9, 143, 30)], 1.7, 6.2, PALE, I, .7); c.dots([(cx - 109 * u * sin(rad(a)), cy - 109 * u * cos(rad(a))) for a in np.linspace(9, 143, 30)], 1.7, 6.2, PALE, I, .7)
    c.lay(c.shape(('raw', out(102, 13))), PALE, 3, 1.8, z=1.4, ink=.9); c.z = 3; c.poly([(cx, 0.6, 1), (cx + 5.4, 7.4), (cx + 3, 14, 1), (cx - 3, 14, 1), (cx - 5.4, 7.4)], PALE, 4, 4, ink=1.1); c.cut([(cx, 3.4), (cx, 11.6)], .8, None, COL)
    hole(c, c.shape(('raw', out(93, 9)))); c.z = 2; rect(c, 0, sill + 1.4, W, H + 6, ROCK, 1, 1, ink=1.2); rect(c, -4, sill - 1, W + 4, sill + 2.4, PALE, 3, 1.7, ink=1); n = 7; d = W / n
    for i in range(n): lotus(c, (i + .5) * d, 137, 6.2, 8)
    for i in range(1, n): c.lay(c.shape(('raw', [(i * d - 1.9, 137), (i * d, 131.6), (i * d + 1.9, 137), (i * d, 142.4)])), PALE, 2.4, 1.4, ink=.8)
    return c


def edging(c, x0, y0, x1, y1, d0, d1, step, z=0, beads=True):
    """Round an opening: a rope of beads on a pale roll, then lotus petals with their tips outward, from d0 to d1 px away."""
    for s_ in range(4):
        L = (x1 - x0) if s_ < 2 else (y1 - y0); n = int(round(L / step)); u = L / n; at = [lambda a, b: (x0 + a, y0 - b), lambda a, b: (x0 + a, y1 + b), lambda a, b: (x0 - b, y0 + a), lambda a, b: (x1 + b, y0 + a)][s_]
        if d1 > d0:
            for i in range(n): t = (i + .5) * u; P = c.poly([at(t - u * .44, d0) + (1,), at(t + u * .44, d0) + (1,), at(t + u * .4, d0 + (d1 - d0) * .5), at(t, d1) + (1,), at(t - u * .4, d0 + (d1 - d0) * .5)], PALE, 2.4, 2, z=z - 1, ink=.8); c.cut([at(t, d0 + .4), at(t, d0 + (d1 - d0) * .62)], 1., P, COL, .6, False)
    r = c.shape(('raw', R_(x0 - d0, y0 - d0, x1 + d0, y1 + d0))); m = r.m.copy(); m[c.within(r, c.shape(('raw', R_(x0, y0, x1, y1))))] = False; B = c.lay(Shape(r.s, m), COL, 2, 1.4, z=z, ink=.8)
    if beads:
        for a, b in (((x0, y0 - d0 / 2), (x1, y0 - d0 / 2)), ((x0, y1 + d0 / 2), (x1, y1 + d0 / 2)), ((x0 - d0 / 2, y0), (x0 - d0 / 2, y1)), ((x1 + d0 / 2, y0), (x1 + d0 / 2, y1))): c.dots([a, b], d0 * .40, d0 * 1.28, PALE, B, .6)


def mapbay():
    """Frame of the map, 264 x 144, window 206 x 121; at its right a pillar that carries the two zoom stones."""
    W, H = 264, 144; c = slab(W, H); x0, y0, x1, y1 = 12, 11.5, 218, 132.5; rect(c, 0, 0, W, H, PALE, 2.4, 1.4); recess(c, 2, 2, W - 2, H - 2, -5); edging(c, x0, y0, x1, y1, 3.6, 9.2, 7.4, -1)
    X = 244.5; c.z = -1; rect(c, X - 16.6, 2.4, X + 16.6, H - 2.4, PALE, 3, 1.6, ink=1.2); F = rect(c, X - 14.4, 4.6, X + 14.4, H - 4.6, COL, .6, 1, z=0, ink=.8)
    c.z = 0; lotus(c, X, 72, 12.4, 10)
    for q in (-1, 1):
        for a, L in ((38, 11), (-38, 11), (0, 13)): c.leaf(X + a * .11, 72 + q * 12.6, q * 90 + a, L, 6.4, PALE, COL, 2.6, ink=.9)
    for y in (21, 123): c.disc(X, y, 17.4, 17.4, PALE, 3.4, 2.4, ink=1.1); c.lay(c.shape(('disc', X, y, 14.8)), ROCK, .4, 1, z=0, ink=.8)
    c.z = 1
    for x in (x0 - 1.6, x1 + 1.6):
        for y in (y0 - 1.6, y1 + 1.6): lotus(c, x, y, 9.8, 8)
    hole(c, c.shape(('raw', R_(x0, y0, x1, y1)))); return c


def mapbay_s():
    """The same on phones, 116 x 70, cut in nine: borders 12."""
    W, H = 116, 70; c = slab(W, H); x0, y0, x1, y1 = 6, 4.6, 110, 65.4; rect(c, 0, 0, W, H, PALE, 2.4, 1.2); r = c.shape(('raw', R_(1.6, 1.4, W - 1.6, H - 1.4))); B = c.lay(r, COL, .8, 1, z=0, ink=.7)
    for a, b in (((12, 2.9), (W - 12, 2.9)), ((12, H - 2.9), (W - 12, H - 2.9)), ((3.7, 12), (3.7, H - 12)), ((W - 3.7, 12), (W - 3.7, H - 12))): c.dots([a, b], 1.1, 3.8, PALE, B, .5)
    c.z = 1; [lotus(c, x, y, 5.6, 6) for x in (5.7, W - 5.7) for y in (5.7, H - 5.7)]; hole(c, c.shape(('raw', R_(x0, y0, x1, y1))), .8); w = c.shape(('raw', R_(0, 0, 12, 12))); return c


def gate():
    """Jamb of the closed door on the pause page, 34 px of carved stone, cut in nine: runs of 96."""
    C, L = 34, 96; W = 2 * C + L; c = slab(W, W); rect(c, 0, 0, W, W, PALE, 3, 1.8); recess(c, 4, 4, W - 4, W - 4, -5); H_ = c.shape(('raw', R_(C, C, W - C, W - C)))
    c.z = -1; r = c.shape(('raw', R_(C - 7, C - 7, W - C + 7, W - C + 7))); c.lay(r, PALE, 3, 1.6, ink=1); B = c.lay(c.shape(('raw', R_(C - 5, C - 5, W - C + 5, W - C + 5))), COL, .6, 1, z=0, ink=.7)
    for a, b in (((C, C - 2.5), (W - C, C - 2.5)), ((C, W - C + 2.5), (W - C, W - C + 2.5)), ((C - 2.5, C), (C - 2.5, W - C)), ((W - C + 2.5, C), (W - C + 2.5, W - C))): c.dots([mix(a, b, 1 / 32), mix(a, b, 31 / 32)], 1.7, 6, PALE, B, .7, n=16)
    c.z = -5; mid = 15.6
    for s_ in range(4):
        q = [lambda t, d: (C + t, d), lambda t, d: (W - d, C + t), lambda t, d: (W - C - t, W - d), lambda t, d: (d, W - C - t)][s_]; base = (0, 90, 180, 270)[s_]; T = [q(t, mid + 5.4 * sin(t * 2 * pi / 48)) for t in range(-6, L + 7, 4)]; clip = None
        c.limb(T, [2.4], PALE, 2.2, ink=.9)
        for i in range(4):
            t = 12 + 24 * i; up = 1 if i % 2 == 0 else -1
            for a, L_ in ((-34 * up, 9), (-146 * up, 9)): c.leaf(*q(t + (5 if abs(a) < 90 else -5), mid + 4.6 * up), base + a, L_, 5.4, PALE, None, 2.2, ink=.9)
            if up > 0: lotus(c, *q(t, mid - 1.6), 8.6, 8, False)
            else: [c.leaf(*q(t, mid + 6.4), base - 90 + a, L_, 5.4, (COL, PALE)[a == 0], None, 2.6, ink=.9) for a, L_ in ((48, 9), (-48, 9), (24, 11), (-24, 11), (0, 12))]
    for x in (17, W - 17):
        for y in (17, W - 17): c.z = 0; rect(c, x - 17, y - 17, x + 17, y + 17, PALE, 3, 1.8, ink=1); c.lay(c.shape(('raw', R_(x - 14.4, y - 14.4, x + 14.4, y + 14.4))), COL, .5, 1, z=1, ink=.8); c.z = 1; lotus(c, x, y, 13.4, 12, False); [c.disc(x + a * 12, y + b * 12, 1.7, 1.7, PALE, 2, ink=.6) for a in (-1, 1) for b in (-1, 1)]
    hole(c, H_); return c


def joint(small=False):
    """Block that ends a carved stretch of the lintel, 14 x 40, 11 x 30 on phones."""
    W, H = (11, 30) if small else (14, 40); c = slab(W, H); b = H - (7 if small else 9); rect(c, .4, 0, W - .4, b, PALE, 3, 1.8); rect(c, 1.4, b - 1.4, W - 1.4, H - 2.6, ROCK, 3, 2, ink=.9); c.z = 2; m = b / 2 - .2; r = W / 2 - 1.5
    c.lay(c.shape(('raw', R_(2.2, 2.6, W - 2.2, b - 2.6))), COL, .5, 1, z=1, ink=.8)
    for q in (-1, 1): c.leaf(W / 2, m + q * (r - 1), 90 * q, m - r - .6, r * 1.1, PALE, None, 2.2, ink=.8)
    lotus(c, W / 2, m, r + .5, 8, False); return c


def ring(small=False):
    """Seat of a goods picture, 37 px across, 28 on phones: an open lotus, its heart hollow and plain."""
    W = 28 if small else 37; c = slab(W, W); m = W / 2; n = 16 if small else 20
    for i in range(n): petal(c, m, m, (i + .5) * 2 * pi / n, m * .7, m - .3, m * .14, BODY, False)
    for i in range(n): petal(c, m, m, i * 2 * pi / n, m * .68, m - .9, m * .135, PALE, False)
    q = m * .745; c.z = 2; c.disc(m, m, q + 1.5, q + 1.5, COL, 2.4, 1.6, ink=.9); [c.disc(m + q * cos(a), m + q * sin(a), 1.05, 1.05, PALE, 1.6, ink=.5) for a in np.linspace(0, 2 * pi, 24 if small else 30, endpoint=False)]; c.lay(c.shape(('disc', m, m, q - 1.5)), GROUND_, 0, 1, z=-3, ink=.8)
    return c


def field(c, x0, y0, x1, y1, z=-3):
    """The smooth dark middle that carries words."""
    F = c.shape(('raw', R_(x0, y0, x1, y1))); c.lay(F, WORD, 0, 1, z=z, ink=1.); return F


def plaque():
    """Panel for a name, 80 x 60, cut in nine: borders 14."""
    W, H = 80, 60; c = slab(W, H); c.lay(c.shape(('poly', [(1, 5, 1), (5, 1, 1), (W - 5, 1, 1), (W - 1, 5, 1), (W - 1, H - 5, 1), (W - 5, H - 1, 1), (5, H - 1, 1), (1, H - 5, 1)])), PALE, 3, 1.8); c.lay(c.shape(('raw', R_(3.4, 3.4, W - 3.4, H - 3.4))), COL, .6, 1, z=1, ink=.8)
    for a, b, n in (((14, 6.2), (W - 14, 6.2), 9), ((14, H - 6.2), (W - 14, H - 6.2), 9), ((6.2, 14), (6.2, H - 14), 6), ((W - 6.2, 14), (W - 6.2, H - 14), 6)):
        for i in range(n):
            x, y = mix(a, b, (i + .5) / n); c.z = 1; v = a[0] == b[0]; u = 2.9; c.lay(c.shape(('raw', [(x - (1.7 if v else u), y), (x, y - (u if v else 1.7)), (x + (1.7 if v else u), y), (x, y + (u if v else 1.7))])), PALE, 2, 1.2, ink=.7)
    c.z = 1; rect(c, 9, 9, W - 9, H - 9, PALE, 2.6, 1.4, ink=.9); field(c, 11.4, 11.4, W - 11.4, H - 11.4); c.z = 2; [lotus(c, x, y, 5.4, 6) for x in (6.6, W - 6.6) for y in (6.6, H - 6.6)]; return c


def tablet():
    """Frame of a page of words, 76 x 76, cut in nine: borders 13."""
    W = 76; c = slab(W, W); c.lay(c.shape(('poly', [(1, 5.4, 1), (5.4, 1, 1), (W - 5.4, 1, 1), (W - 1, 5.4, 1), (W - 1, W - 5.4, 1), (W - 5.4, W - 1, 1), (5.4, W - 1, 1), (1, W - 5.4, 1)])), PALE, 2.6, 1.6); c.lay(c.shape(('raw', R_(3, 3, W - 3, W - 3))), COL, .5, 1, z=0, ink=.8)
    edging(c, 13, 13, W - 13, W - 13, 2.4, 9.4, 5, 1, False); r = c.shape(('raw', R_(10.6, 10.6, W - 10.6, W - 10.6))); c.lay(r, PALE, 2.6, 1.3, z=1, ink=.8); field(c, 13, 13, W - 13, W - 13); c.z = 2; [lotus(c, x, y, 6, 8) for x in (6.8, W - 6.8) for y in (6.8, W - 6.8)]; return c


def sunk():
    """Smooth sunk slab for words, 56 x 56, borders 8."""
    W = 56; c = slab(W, W); rect(c, 0, 0, W, W, ROCK, 2, 1.4); rect(c, 1.2, 1.2, W - 1.2, W - 1.2, PALE, 2, 1.2, ink=.6); rect(c, 3.2, 3.2, W - 3.2, W - 3.2, ROCK, .6, 1, ink=.7); field(c, 5.2, 5.2, W - 5.2, W - 5.2); return c


# ------------------------------------------------------------------ the first screen: age 2 stone
def beam():
    """A walk through the royal park, 768 x 76: elephants, horses, deer, peacocks and geese among trees."""
    W, H = 768, 76; c = slab(W, H, 60); X0, X1 = -64, W + 64; G = 61.; rect(c, X0, -8, X1, H + 8, ROCK, 1, 1); recess(c, X0, 6.6, X1, G, -7); c.z = -6
    def tr(x, k, kind, seed): place(c, lambda b: tree(b, 34, 52, 100, kind, seed), x, G + 1, k, 100, 124, 50, 118, gap=1.6, z=-2)
    def pl(x, k): place(c, palm, x, G + 1, k, 90, 124, 42, 118, gap=1.6, z=-2)
    for o in (-W, 0, W):
        X = lambda x: x + o
        if o:          # only what is near the seam is cut again
            show = lambda x: -70 < X(x) < W + 70
        else: show = lambda x: True
        for x, kd, sd in ((16, 1, 3), (238, 0, 5), (452, 1, 7), (618, 0, 9)):
            if show(x): tr(X(x), .5, kd, sd)
        for x in (150, 352, 536, 734):
            if show(x): pl(X(x), .52)
        for x, fn, k, box, fl, kw in ((38, elephant, .56, (124, 100, 12, 92), False, dict(trunk='down', small=True)), (112, elephant, .33, (124, 100, 12, 92), False, dict(trunk='up', small=True, step=1, bell=False)), (170, horse, .46, (112, 124, 14, 116), False, dict(gait=0)), (262, deer, 1.75, (44, 26, 22, 25), False, dict(leap=True)), (322, deer, 1.75, (44, 26, 22, 25), True, dict(leap=False)), (404, peacock, 2.0, (50, 26, 26, 25), False, dict(up=False)), (500, peacock, 1.9, (50, 26, 26, 25), True, dict(up=True)),
                                     (560, goose, 1.5, (44, 26, 22, 25), False, dict(neck='alert', step=1)), (596, goose, 1.35, (44, 26, 22, 25), False, dict(neck='feed')), (668, elephant, .54, (124, 100, 12, 92), False, dict(trunk='curl', small=True, step=1))):
            if show(x): place(c, fn, X(x), G, k, *box, flip=fl, **kw)
    c.z = 0; rect(c, X0, -8, X1, 6, PALE, 3, 2, ink=1); n = 64; [c.on(c.shape(('disc', (i + .5) * W / n, 3.1, 1.2)), COL, None, 1, 1) for i in range(-6, n + 6)]; petals(c, 0, W, G + 4.6, H - .6, 12); rect(c, X0, G + .4, X1, G + 4.8, PALE, 3, 1.8, ink=1); return c


def post():
    """Pillar of the gate, 72 x 144 a repeat: lotus discs and leaves between beaded edges."""
    W, H = 72, 144; c = slab(W, H, 0, 24); Y0, Y1 = -30, H + 30; rect(c, 0, Y0, W, Y1, PALE, 5, 4); recess(c, 14, Y0, W - 14, Y1, -3)
    for x in (7, W - 7): c.z = 2; B = rect(c, x - 3.4, Y0, x + 3.4, Y1, COL, .5, 1, z=3, ink=.8); [c.disc(x, (i + .5) * 7.2, 2.5, 2.5, PALE, 2.4, z=3, ink=.7) for i in range(-5, 26)]
    c.z = -2
    for o in (-H, 0, H):
        for y, n in ((36, 12), (108, 8)):
            if -40 < y + o < H + 40: lotus(c, 36, y + o, 20.6, n)
        for y in (0, 72):
            if -40 < y + o < H + 40:
                for a in (38, 142, -38, -142): c.leaf(36, y + o, a, 17.6, 7.6, PALE, COL, 2.8, ink=1)
                c.disc(36, y + o, 4, 4, PALE, 3); c.disc(36, y + o, 1.6, 1.6, COL, 2, ink=.7)
    return c


def capital():
    """Two elephants back to back under the beam, 132 x 92."""
    W, H = 132, 92; c = slab(W, H); c.z = -4; c.poly([(38, 8, 1), (94, 8, 1), (90, 80, 1), (42, 80, 1)], COL, 4, 8)
    for i in range(8): x = 20 + i * 13.1; c.z = 0; c.poly([(x - 5.6, 91.6, 1), (x - 5.8, 84), (x, 77.6, 1), (x + 5.8, 84), (x + 5.6, 91.6, 1)], PALE, 3, 3); c.cut([(x, 81), (x, 90)], 1.1, None, COL)
    for f in (True, False): place(c, elephant, 66 + (-1 if f else 1) * -5, 78.6, .69, 124, 100, 12, 92, flip=f, gap=1.8, trunk='curl')
    c.z = 6; B = rect(c, 60.6, 13, 71.4, 60, PALE, 3, 2.4); [lotus(c, 66, y, 4.4, 6) for y in (20, 31, 42)]
    rect(c, 1, 0, W - 1, 11, PALE, 3.4, 2.4, ink=1.3); q = c.lay(c.shape(('raw', R_(4, 3, W - 4, 8))), COL, .5, 1, z=c.z + 1, ink=.7); n = 12
    for i in range(n): x = 4 + (W - 8) * (i + .5) / n; c.lay(c.shape(('raw', [(x - 3.8, 5.5), (x, 3.6), (x + 3.8, 5.5), (x, 7.4)])), PALE, 2, 1.2, z=c.z + 1, ink=.7)
    return c


def base():
    """Foot of the pillar: a full pot with leaves over its rim on a stepped slab, 132 x 92."""
    W, H = 132, 92; c = slab(W, H); rect(c, 30, 0, W - 30, 16, PALE, 3, 2.4)
    for i, (w, y0, y1) in enumerate(((90, 54, 67), (111, 64, 79), (131, 76, 92))): c.z = i * 2; rect(c, 66 - w / 2, y0, 66 + w / 2, y1, (PALE, COL, PALE)[i], 3.4, 2.4, ink=1.1)
    n = 9; [lotus(c, 66 + (i - 4) * 14.2, 84.4, 6, 8) for i in range(n)]; [c.disc(66 + (i - 7) * 7.2, 71.6, 2.3, 2.3, PALE, 2.4) for i in range(15)]
    c.z = 4; P = c.poly([(49, 16), (83, 16), (95, 25), (106, 37), (101, 49), (88, 56.6), (44, 56.6), (31, 49), (26, 37), (37, 25)], PALE, 9, 18, ink=1.4); g = [(26, 35), (46, 40.6), (66, 42.4), (86, 40.6), (106, 35)]; c.rib([(x, y - 4) for x, y in g], 1.6, COL, P, 1.4, .5); c.rib([(x, y + 4.4) for x, y in g], 1.6, COL, P, 1.4, .5); c.dots(g, 2, 6, COL, P, .7)
    for q in (-1, 1): c.leaf(66 + q * 20, 15, -90 + q * 34, 24, 12, COL, PALE, 3); c.leaf(66 + q * 11, 15, -90 + q * 14, 17, 9, COL, PALE, 3)
    c.leaf(66, 15, -90, 17, 9.6, COL, PALE, 3); rect(c, 40, 10.6, W - 40, 17.6, PALE, 4, 3, ink=1.2); return c


def volute():
    """Rolled end of the beam, 76 x 76: a spiral of beads round a lotus."""
    W = 76; c = slab(W, W); m = 38.; c.disc(m, m, 37.4, 37.4, PALE, 6, 9); t = np.linspace(0, 2.15 * 2 * pi, 90); r = 36.2 - t / (2 * pi) * 9.4; S = [(m + q * cos(a - .6), m + q * sin(a - .6)) for q, a in zip(r, t)]
    c.limb([(x, y) for x, y in S], [5.4], COL, 1, 1, z=2, ink=.9); c.dots(S[2:], 1.7, 5.4, PALE, None, .7); c.z = 4; lotus(c, m, m, 14.6, 10); return c


def step():
    """Doorstep, 96 x 22 a repeat."""
    W, H = 96, 22; c = slab(W, H, 20); rect(c, -24, -6, W + 24, H + 8, ROCK, 1, 1)
    for i in range(-3, 12): x = (i + .5) * 12; c.poly([(x - 5.2, 23, 1), (x - 5.4, 15), (x, 9.4, 1), (x + 5.4, 15), (x + 5.2, 23, 1)], PALE, 3, 3); c.cut([(x, 12.6), (x, 21)], 1.1, None, COL)
    rect(c, -24, -8, W + 24, 7, PALE, 3.4, 2.4, ink=1.1); return c


# ------------------------------------------------------------------ small pictures in natural colours ("age" 5)
def rim(c, w=1.):
    """A dark line round the whole, so that it stands out from any ground."""
    e = nd.distance_transform_edt(~c.M) / K; g = (e <= w) & ~c.M; c.P[g] = INK; c.H[g] = -4; c.M |= g; return c


def bust(c, x, y, k, turban=COL, cloth=BODY, hat='turban', small=False, beard=False):
    """A villager to the chest, y the line of the chin; shoulders run out of the picture or end in a clean curve."""
    b = Cut(c.w, c.h, x, y, k); b.line = .9; b.poly([(-19, -26, 1), (-20, -14), (-13, -7), (-4, -4.6), (7, -4.6), (15, -7), (21, -14), (20, -26, 1)], PALE, 5, 7); b.lay(b.shape(('line', [(-14, -8), (-3, -18), (4, -28)], [8, 8, 8])), cloth, 2.4, 2.4); b.dots([(-6.4, -5.4), (0, -11), (8.4, -5.4)], 1.1, 2.6, SEC, None, .7); b.limb([(.4, -6), (.8, 3)], [9, 8], PALE, 3.4, soft=(.4, -7, 6)); head(b, hat, turban, SEC, True, False, small, beard); m = b.M; c.H[m], c.P[m] = b.H[m], b.P[m]; c.M |= m


def people(): c = Cut(28, 28); bust(c, 13.2, 21.4, .66, small=True); return tidy(rim(c, .9))
def tidy(c): c.W, c.Hh, c.pad, c.padv = c.w, c.h, 0, 0; return c


def select():
    """The same villager between the four corners of a drawn box."""
    c = Cut(52, 52); bust(c, 24.6, 34.6, .84, cloth=COL); c.A = np.array([[1, 0, 0], [0, 1, 0.]]); c.z = 2
    for x in (-1, 1):
        for y in (-1, 1): q = lambda a, b: (26 + x * a, 26 + y * b, 1); c.lay(c.shape(('raw', [q(24.6, 24.6), q(11, 24.6), q(11, 20.4), q(20.4, 20.4), q(20.4, 11), q(24.6, 11)])), SEC, 3, 1.8)
    return tidy(rim(c))


def dismiss():
    """A man in undyed cotton, and the crossed staves that say: no more."""
    c = Cut(52, 52); bust(c, 20.6, 36, .92, BODY, COL, 'wide', beard=True); c.A = np.array([[1, 0, 0], [0, 1, 0.]]); c.z = 14
    for a, b in (((33, 30), (48, 47)), ((48, 30), (33, 47))): c.limb([a, b], [5], COL, 3.4, ink=1.2)
    return tidy(rim(c))


PIECES = {'lintel': lintel, 'lintels': lambda: lintel(True), 'lintelp': lambda: lintel(False, False), 'lintelps': lambda: lintel(True, False), 'cornice': cornice, 'cornices': lambda: cornice(True), 'pil': pilaster, 'arch': arch, 'mapbay': mapbay, 'mapbays': mapbay_s,
          'gate': gate, 'joint': joint, 'joints': lambda: joint(True), 'ring': ring, 'rings': lambda: ring(True), 'plaque': plaque, 'tablet': tablet, 'sunk': sunk, 'beam': beam, 'post': post, 'capital': capital, 'base': base, 'step': step, 'volute': volute, 'g_people': people, 'g_box': select, 'g_dismiss': dismiss}


def make(name, age, out, look=False):
    import carve
    c = PIECES[name](); p, v = c.pad, c.padv; carve.TILE = (p, v); f = os.path.join(out, name + ('' if age == 5 else str(age))); crop = lambda im, q: im.crop((round(p * q), round(v * q), round(p * q) + c.W * q, round(v * q) + c.Hh * q))
    if look: im = Image.fromarray(preview(c.H, c.P, age)); im.putalpha(Image.fromarray(c.M)); crop(im, K).resize((c.W * 4, c.Hh * 4), Image.LANCZOS).save(f + '_look.png'); return
    L = blender(c.H, c.P, age, name, out)
    for q, tag, s, r in ((2, '@2x', .3, .7), (1, '', .42, .6)): im = shrink(L, 4 / q, s, r).convert('RGB'); a = np.asarray(alpha(c.M, K / q)); im.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))); crop(im, q).save(f + tag + '.png')


def pack(src, dst, gain=1., gamma=1.):
    """The finished pictures as the game loads them: <piece><age>.webp for fine screens, <piece><age>_1x.webp for ordinary ones."""
    big = 0
    for f in sorted(os.listdir(src)):
        n, x = os.path.splitext(f); fine = n.endswith('@2x'); n = n[:-3] if fine else n; stem = n.rstrip('1234')
        if x != '.png' or stem not in (*PIECES, 'march') or not os.path.exists(os.path.join(src, n + '@2x.png')): continue
        if stem in ('beam', 'post', 'capital', 'base', 'step', 'volute'): n = stem
        im = Image.open(os.path.join(src, f)).convert('RGBA')
        if stem == 'gate':          # the corner stones' groove must not be repeated with every length of the border
            a = np.asarray(im).copy(); q = 68 if fine else 34; e = a.shape[0] - q; k = 3 if fine else 2
            for v in (a, a.transpose(1, 0, 2)): v[:, q:q + k] = v[:, q + k:q + k + 1]; v[:, e - k:e] = v[:, e - k - 1:e - k]
            im = Image.fromarray(a)
        al = im.getchannel('A'); k = 1.5 if stem.startswith('g_') else 1.
        rgb = np.asarray(im.convert('RGB')).astype(np.float32) / 255; im = Image.fromarray((np.clip(rgb ** gamma * gain * k, 0, 1) * 255 + .5).astype(np.uint8)); im.putalpha(al)
        ext = '.png' if stem in ('base', 'step', 'volute') else '.webp'; o = os.path.join(dst, n + ('' if fine else '_1x') + ext)
        if ext == '.png': im.save(o, optimize=True)
        else: small = im.width * im.height < 30000; im.save(o, method=6, exact=False, **(dict(lossless=True, quality=100) if small and not fine else dict(quality=89 if stem == 'march' and fine else 90, alpha_quality=100)))
        big = max(big, os.path.getsize(o))
    print('largest file', big)


if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    if sys.argv[2] == 'pack': pack(OUT, sys.argv[3], *map(float, sys.argv[4:])); sys.exit()
    for q in sys.argv[2].split(','):
        a = q.split(':'); look = a[0] == 'look'; a = a[1:] if look else a
        for g in (a[1] if len(a) > 1 else '5' if a[0].startswith('g_') else '2' if a[0] in ('beam', 'post', 'capital', 'base', 'step', 'volute') else '1234'): make(a[0], int(g), OUT, look)
