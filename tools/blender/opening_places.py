"""Great buildings of the opening, larger and richer than any that stands in a match. Baked by opening_cast.py: build:opening_places.palace and so on.
1 unit is a tile; a man is 1.35 tall. The front looks to -Y. Palaces, forts, gates and houses only: no sacred building and no sacred sign."""
from kit import *
import age2 as T2, age3 as T3, age4 as T4
from age4 import *
from age3 import Stone, flat
P2 = 2 * math.pi


def grand_chhatri(S, x, y, z, r, h, n=8, cols=RED, top=MARB): return chhatri(S, x, y, z, r, h, r * 1.25, cols, top, n, pr=r * .10, rail=h * .28 if h > 1 else 0)


def tower8(S, x, y, r, z1, bands=3, cols=RED):
    """Eight-sided corner tower with marble bands, a balcony on brackets and a kiosk on top."""
    f = 1 / math.cos(math.pi / 8); S.lathe(x, y, 0, [(0, r * 1.16 * f), (.5, r * 1.10 * f), (.7, r * f)], cols, 8); n = int((z1 - .7) / .30)
    for k in range(n):
        z = .7 + k * (z1 - .7) / n
        for s in range(8):
            a, b = P2 * (s - .5) / 8, P2 * (s + .5) / 8; q = r * f * (1 - .06 * k / n); u, v = (x + q * math.cos(a), y + q * math.sin(a)), (x + q * math.cos(b), y + q * math.sin(b)); p, L = along(u, v); m = 3; o = (k % 2) * L / m
            for j in range(m + (k % 2)): a0, a1 = max(-L, -L + 2 * L * j / m - o), min(L, -L + 2 * L * (j + 1) / m - o); bar(S, p, a0 + .006, a1 - .006, z + .006, z + (z1 - .7) / n, -.2, 0, cols)
    for k in range(1, bands + 1): z = .7 + (z1 - .7) * k / (bands + .35); S.lathe(x, y, z, [(0, r * 1.03 * f), (.10, r * 1.05 * f), (.16, r * 1.02 * f)], MARB, 8)
    for s in range(8):
        a = P2 * s / 8; p, L = along((x + r * .97 * math.cos(a) + .4 * math.sin(a), y + r * .97 * math.sin(a) - .4 * math.cos(a)), (x + r * .97 * math.cos(a) - .4 * math.sin(a), y + r * .97 * math.sin(a) + .4 * math.cos(a)))
        for k in range(bands): z = .9 + (z1 - .7) * (k + .1) / (bands + .35); arch(S, p, 0, z, min(.62, r * .45), 1.15, min(.8, r * .6), 1.35, .06, 'blind' if k % 2 else 'jali', cols)
    S.lathe(x, y, z1 - .25, [(0, r * f), (.12, r * 1.12 * f), (.25, r * 1.24 * f), (.32, r * 1.26 * f)], ROSE, 8); q = r * 1.2 * f
    for s in range(8): a, b = P2 * (s - .5) / 8, P2 * (s + .5) / 8; merlons(S, (x + q * math.cos(a), y + q * math.sin(a)), (x + q * math.cos(b), y + q * math.sin(b)), z1 + .07, cols, .34, .42, .10)
    grand_chhatri(S, x, y, z1 + .07, r * .72, r * 1.25)


def storey(S, x0, x1, y, z0, z1, n, deep=2.4, rail=.42, fill=(), cols=RED, r=.11, back=True, lob=7):
    """An open gallery: n cusped arches between x0 and x1 along the front y, a dark hall and a coloured back wall behind."""
    arcade(S, (x0, y), (x1, y), n, z0, z1, cols, MARB, r, .22, lob, fill=fill, rail=rail)
    if back:
        S.wall((x0 + x1) / 2, y + deep, (x1 - x0) / 2, .15, z0, z1, ROSE, .3, .6, 'S'); p = P4('S', (x0 + x1) / 2, y + deep - .15); W = (x1 - x0) / n
        for k in range(n): arch(S, p, -(x1 - x0) / 2 + (k + .5) * W, z0, W * .5, (z1 - z0) * .72, W * .7, (z1 - z0) * .86, .08, ('dark', 'jali', 'blind')[k % 3], ROSE)


def palace():
    """The palace over the water garden: a long red front of galleries on a terrace, a stepped pavilion of pillars in the middle, eight-sided towers at the ends."""
    S = Stone(); F = 2.0; mplinth(S, 0, 3, 21, 5.2, 0, F, niche=.9)
    for k in range(23): u = -20 + k * 40 / 22; abs(u) > 3.6 and arch(S, P4('S', 0, -2.2), u, .25, .95, 1.35, 1.35, 1.6, .07, 'blind' if k % 2 else 'jali')
    steps(S, P4('S', 0, -2.2), 0, 0, 6.2, F, 12, .24)
    for e in (-1, 1):
        a, b = sorted((e * 6.2, e * 19.2)); storey(S, a, b, -1.2, F, F + 3.0, 7, 2.6); T = chhajja(S, (a + b) / 2, 2.2, (b - a) / 2, 3.5, F + 3.25, .72, .26, br=.62, bh=.5); flat(S, a, b, -1.2, 5.6, F + 3.2, ROSE, .6); S.course((a + b) / 2, 2.2, (b - a) / 2, 3.4, [(0, F + 3.0), (0, F + 3.5)], RED, .5)
        z = F + 3.5; inlay(S, (a + b) / 2, 2.2, (b - a) / 2, 3.4, z, .16, .03, step=.34, faces='S'); merlons(S, (a, -1.15), (b, -1.15), z + .16, w=.38, h=.46, t=.12)
        S.wall((a + b) / 2, 3.6, (b - a) / 2 - 1.2, 1.6, z, z + 2.3, ROSE, .24, .5, 'SEW'); p = P4('S', (a + b) / 2, 2.0)
        for k in range(7): arch(S, p, -4.6 + k * 1.53, z + .1, .82, 1.5, 1.2, 1.8, .07, ('jali', 'dark')[k % 2], ROSE)
        chhajja(S, (a + b) / 2, 3.6, (b - a) / 2 - 1.2, 1.6, z + 2.35, .5, .2, br=.5, bh=.36); parapet(S, (a + b) / 2, 3.6, (b - a) / 2 - 1.2, 1.6, z + 2.4, 'SEW', w=.34, h=.40, t=.1)
        for k in (0, 1, 2): x = (a + b) / 2 + (k - 1) * 4.6; (bangla(S, x, 3.4, z + 2.5 + 1.15, 1.5, .9, .75, ps=.12) if k == 1 else grand_chhatri(S, x, 3.0, z + 2.45, .68, 1.0)); k == 1 and [post(S, x + i * 1.2, 3.4 + j * .62, z + 2.45, z + 3.65, .08) for i in (-1, -.33, .33, 1) for j in (-1, 1)]
        for k in range(4): x = a + 1.0 + k * (b - a - 2.0) / 3; grand_chhatri(S, x, -.45, z + .16, .42, .72, 4)
        tower8(S, e * 21.2, -.6, 2.0, F + 6.6); tower8(S, e * 21.2, 7.6, 2.0, F + 6.6)
        for x in (a + 2.6, b - 2.6): T3.curtain(x, -1.35, F + 2.6, 1.1, 2.0)
    # the stepped pavilion in the middle, each floor smaller than the one below
    z = F; X = 6.0; Y = -2.0
    for q, (w, hgt_, n, d) in enumerate(((6.0, 3.6, 5, 3.0), (4.9, 2.9, 5, 2.4), (3.6, 2.4, 3, 1.8), (2.2, 2.0, 3, 1.2))):
        y0 = -2.0 + q * 1.0; y1 = 6 - q * .8; storey(S, -w, w, y0, z, z + hgt_, n, d, rail=0 if q == 0 else .45, r=.13 - .015 * q); [arcade(S, *((((e * w, y0), (e * w, y1)) if e > 0 else ((e * w, y1), (e * w, y0)))), 3, z, z + hgt_, RED, MARB, .12, .2, 7, (False, True), rail=.4) for e in (-1, 1)]
        T = chhajja(S, 0, (y0 + y1) / 2, w, (y1 - y0) / 2, z + hgt_ + .22, .85 - .1 * q, .30 - .03 * q, br=.62, bh=.5); flat(S, -w, w, y0, y1, z + hgt_ + .2, ROSE, .6); z += hgt_ + .28; inlay(S, 0, (y0 + y1) / 2, w, (y1 - y0) / 2, z, .16, .03, step=.34, faces='SEW')
        if q < 3: merlons(S, (-w, y0 + .05), (w, y0 + .05), z + .16, w=.36, h=.44, t=.12); [grand_chhatri(S, e * (w - .5), y0 + .5, z + .14, .46 - .04 * q, .95 - .08 * q, 4 if q else 8) for e in (-1, 1)]
    dome(S, 0, (y0 + y1) / 2, z + .1, 1.75, 2.1, ribs=24, neck=.4); [grand_chhatri(S, e * 1.75, y0 + .45, z + .14, .32, .62, 4) for e in (-1, 1)]
    for u in (-1, 1): T3.curtain(u * 2.35, -2.2, F + 3.2, 1.3, 2.6); T3.curtain(u * 4.75, -2.2, F + 3.2, 1.3, 2.6)
    S.done()


def terrace():
    """The near terrace: paving, a parapet of pierced marble between red posts with small domes. Front edge at y = 0, 24 wide, open towards the garden (+Y)."""
    S = Stone(); flat(S, -14, 14, -6, 0, .0, ROSE, .85); flat(S, -14, 14, -.55, 0, .012, MARB, .7)
    for k in range(15):
        x = -14 + 2 * k; S.lathe(x, -.2, 0, [(0, .20), (.12, .20), (.14, .16), (.95, .16), (.98, .21), (1.06, .21)], RED, 4); dome(S, x, -.2, 1.06, .15, .20, ribs=12, neck=.04)
        if k < 14 and k not in (7, 8): jali(S, P4('S', x + 1, -.2), 0, .47, 1.62, .62, MARB, .16, .06, 0, False, .022); bar(S, P4('S', x + 1, -.2), -.84, .84, .82, .93, -.09, .09, MARB); bar(S, P4('S', x + 1, -.2), -.84, .84, 0, .12, -.1, .1, MARB)
    for x in (-1.0, 5.0): S.wall(x, -.35, .5, .5, 0, 1.25, RED, .42, .5, 'SEWN'); [panel(S, P4(q, x + (.5 if q == 'E' else -.5 if q == 'W' else 0), -.85 if q == 'S' else -.35), 0, .64, .62, .8, fill=ROSE) for q in 'SEW']; S.course(x, -.35, .5, .5, [(.05, 1.25), (.08, 1.36), (.02, 1.4)], MARB, .3); S.lathe(x, -.35, 1.4, [(0, .34), (.06, .36), (.12, .20), (.22, .26), (.40, .46), (.46, .50), (.48, .44), (.44, .1)], ['#a8772c', '#94651f'], 20)      # a brass fire bowl
    S.done()


def beds():
    """One quarter of the garden: beds in marble kerbs with cypress and flowers, a cross path. 12 wide (x 0 to 12) and 22 deep (y 0 to 22)."""
    S = Stone(); flat(S, 0, 12, 0, 22, .02, ROSE, .7); 
    for i in range(2):
        for j in range(4):
            x0, y0 = 1.0 + i * 5.7, .8 + j * 5.4; garden(S, x0, x0 + 4.8, y0, y0 + 4.4, .02, 0, flowers=1.6, high=.14)
            if i == 0: [cypress(S, x0 + .45, y0 + b, .1, rnd.uniform(2.3, 2.9), rnd.uniform(.26, .33)) for b in (.5, 3.9)]
            for q in range(3 if i else 1): S.lathe(x0 + 3.0 + rnd.uniform(-1, 1), y0 + 2.2 + rnd.uniform(-1.4, 1.4), .1, [(0, .05), (.5, .05), (.52, .30), (.75, .52), (1.05, .50), (1.3, .28), (1.38, .02)], ['#3f5a24', '#4c6a2a', '#365020'], 12)
    S.done()


def pool():
    """The long water: marble kerbs, small fountains' basins. 5 wide, 48 long from y = 0, water left out (the scene lays it)."""
    S = Stone()
    for e in (-1, 1):
        for k in range(48): S.add(e * 2.65, k + .5, .10, .42, .985, .24, MARB)
        for k in range(12): S.lathe(e * 2.65, 2 + 4 * k, .22, [(0, .16), (.05, .16), (.08, .10), (.26, .13), (.30, .02)], MARB, 8)
    for k in range(6): S.lathe(0, 5 + 7.5 * k, -.1, [(0, .30), (.18, .34), (.30, .62), (.36, .66), (.38, .60), (.36, .10), (.62, .06), (.66, .10), (.68, .02)], MARB, 16)
    S.done()


# ------------------------------------------------------------------ Kila: the granite fort on the hill
GR = ['#8d8880', '#7d7871', '#9b958b', '#6f6b66', '#88807a']


def ashlar(S, a, b, z0, z1, batter=.08, bh=.62, bl=1.1, deep=.7, cols=GR, rough=.05):
    """A wall of great granite blocks from a to b, outside to the right, leaning back as it rises."""
    p, L = along(a, b); n = max(1, round((z1 - z0) / bh)); h = (z1 - z0) / n
    for j in range(n):
        u = -L - rnd.uniform(0, bl * .6); o = -batter * j * h
        while u < L:
            w = bl * rnd.uniform(.6, 1.4); u0, u1 = max(-L, u), min(L, u + w); u += w
            if u1 - u0 < .08: continue
            d = o + rnd.uniform(-rough, rough); i, c = len(S.v), S.col(cols, rnd.uniform(0, .18)); g = .014; e = rnd.uniform(-.02, .02)
            S.v += [p(x, y, z) for x, y, z in ((u0 + g, d - deep, z0 + j * h + g), (u1 - g, d - deep, z0 + j * h + g), (u1 - g, d - .04, z0 + j * h + g), (u0 + g, d - .04, z0 + j * h + g), (u0 + g, d - deep, z0 + (j + 1) * h - g), (u1 - g, d - deep, z0 + (j + 1) * h - g), (u1 - g, d - .04, z0 + (j + 1) * h - g), (u0 + g, d - .04, z0 + (j + 1) * h - g),
                                                (u0 + .07, d + e, z0 + j * h + .06), (u1 - .07, d + e, z0 + j * h + .06), (u1 - .07, d + e, z0 + (j + 1) * h - .06), (u0 + .07, d + e, z0 + (j + 1) * h - .06))]; S.c += [c] * 12
            S.f += [(i + a_, i + b_, i + c_, i + d_) for a_, b_, c_, d_ in ((8, 9, 10, 11), (3, 2, 9, 8), (2, 6, 10, 9), (6, 7, 11, 10), (7, 3, 8, 11), (0, 3, 7, 4), (1, 5, 6, 2), (4, 7, 6, 5))]


def cren(S, a, b, z, w=.95, h=1.0, t=.45, cols=GR):
    """Heavy rounded merlons, each with a slit."""
    p, L = along(a, b); n = max(1, round(2 * L / w)); W = 2 * L / n
    for k in range(n):
        u = -L + (k + .5) * W; q = W * .44; prism(S, p, -t, 0, [(u - q, z), (u + q, z), (u + q, z + h * .55), (u + q * .72, z + h * .84), (u, z + h), (u - q * .72, z + h * .84), (u - q, z + h * .55)], cols, rnd.uniform(.85, 1.1)); bar(S, p, u - .05, u + .05, z + h * .22, z + h * .60, -t - .01, .012, ['#15110e'])
    bar(S, p, -L, L, z - .22, z, -t - .1, .10, cols, 1.05)


def rampart(): S = Stone(); ashlar(S, (-4, 0), (4, 0), -7, 3.0); cren(S, (-4, -.0 + .80), (4, .80), 3.0); flat(S, -4, 4, .8, 2.6, 2.9, GR, .8); S.done()


def bastion(r=2.3, z0=-8, z1=4.2, merl=True, S0=None):
    S = S0 or Stone(); n = 14; f = 1 / math.cos(math.pi / n)
    for k in range(n):
        a, b = P2 * k / n, P2 * (k + 1) / n; q = r * 1.22 * f; ashlar(S, (q * math.cos(a), q * math.sin(a)), (q * math.cos(b), q * math.sin(b)), z0, z1, .036, .60, .62, .9)
        if merl: q = r * f * .84; cren(S, (q * math.cos(a), q * math.sin(a)), (q * math.cos(b), q * math.sin(b)), z1, .9, 1.0, .4)
    S.lathe(0, 0, z1 - .3, [(0, r * .9), (.3, r * .9)], GR, n); S0 or S.done()


def fortgate():
    """The gate of the fort: two round towers, a deep doorway of posts and brackets, a pillared guardroom over it."""
    S = Stone(); n = 14
    for e in (-1, 1):
        r, f = 2.5, 1 / math.cos(math.pi / n)
        for k in range(n):
            a, b = P2 * k / n, P2 * (k + 1) / n; q = r * 1.16 * f; P_ = lambda t, q: (e * 4.3 + q * math.cos(t), q * math.sin(t)); ashlar(S, P_(a, q), P_(b, q), -5, 6.4, .03, .60, .66, .9); q = r * f * .86; cren(S, P_(a, q), P_(b, q), 6.4, .95, 1.05, .4)
        S.lathe(e * 4.3, 0, 6.1, [(0, r * .92), (.3, r * .92)], GR, n); S.lathe(e * 4.3, 0, 2.8, [(0, r * 1.06), (.2, r * 1.12), (.32, r * 1.05)], GR, 20)
    ashlar(S, (-2.4, .9), (-1.55, .9), 0, 4.2, 0, .5, .7); ashlar(S, (1.55, .9), (2.4, .9), 0, 4.2, 0, .5, .7); ashlar(S, (-2.4, .9), (2.4, .9), 4.2, 5.4, 0, .6, 1.4)
    for e in (-1, 1):
        for q in range(3): S.add(e * (1.45 - .22 * q), .9 + .3, 3.0 + .4 * q + .2, .4 + .3 * q, 1.4, .38, GR)
    S.add(0, 1.1, 4.32, 3.4, 1.3, .3, GR); box(3.1, .2, 4.3, (0, 2.2, 2.1), mat('#0c0907', 1))
    W = mat('#4a2f1c', .85, 0, .4, 6, .4, (6, 6, .6))
    for e in (-1, 1):
        J = joint(None, (e * 1.5, 1.9, 0)); J.rotation_euler = (0, 0, R(e * -58)); box(1.45, .12, 3.9, (-e * .72, 0, 1.95), W, J)
        for z in (.5, 1.4, 2.3, 3.2):
            box(1.45, .05, .14, (-e * .72, -.08, z), mat('#3a3836', .5, .6), J)
            for k in range(5): rod((-e * (.18 + .27 * k), -.08, z + .32), (-e * (.18 + .27 * k), -.34, z + .32), .05, mat('#4a4846', .45, .7), J, .004, 6)
    flat(S, -2.4, 2.4, .9, 3.4, 5.42, GR, .8)
    for x in (-2.0, -.68, .68, 2.0):
        for y in (1.1, 3.0): S.lathe(x, y, 5.45, [(0, .22), (.2, .22)], GR, 4); S.lathe(x, y, 5.65, [(0, .13), (1.1, .12)], GR, 8); S.lathe(x, y, 6.75, [(0, .16), (.12, .30), (.2, .32)], GR, 4)
    T = T3.slabs(S, 0, 2.05, 3.0, 1.9, 1.6, .5, 6.95, 7.8, 3, .5, GR); S.add(0, 2.05, 7.95, 3.2, 1.0, .22, GR); [S.lathe(x, 2.05, 8.06, [(0, .10), (.05, .16), (.16, .20), (.28, .12), (.34, .06), (.5, .01)], ['#b8862e'], 12) for x in (-1.2, 0, 1.2)]
    S.done()


def keep():
    """The tall house of the lord on the hill top: three floors of pillars under roofs of stone slabs. A dwelling, no spire."""
    S = Stone(); z = 0; ashlar(S, (-6, -4), (6, -4), -8, 2.4); ashlar(S, (6, -4), (6, 4), -8, 2.4); ashlar(S, (-6, 4), (-6, -4), -8, 2.4); flat(S, -6, 6, -4, 4, 2.4, GR, .8); z = 2.45
    for q, (X, Y, h) in enumerate(((5.0, 3.2, 2.6), (3.6, 2.4, 2.3), (2.2, 1.7, 2.0))):
        ashlar(S, (-X + .8, -Y + .9), (X - .8, -Y + .9), z, z + h, 0, .5, .9); ashlar(S, (X - .8, -Y + .9), (X - .8, Y), z, z + h, 0, .5, .9); ashlar(S, (-X + .8, Y), (-X + .8, -Y + .9), z, z + h, 0, .5, .9); n = 6 - q
        for k in range(n + 1): x = -X + .2 + k * (2 * X - .4) / n; S.lathe(x, -Y + .1, z, [(0, .2), (.2, .2)], GR, 4); S.lathe(x, -Y + .1, z + .2, [(0, .13), (h - .5, .11)], GR, 8); S.lathe(x, -Y + .1, z + h - .32, [(0, .15), (.14, .34), (.32, .36)], GR, 4)
        for k in range(n): u = -X + .2 + (k + .5) * (2 * X - .4) / n; abs(u) < X - 1 and box(.62, .06, 1.25, (u, -Y + .88, z + .85), GLOW())
        T3.slabs(S, 0, 0, X + .5, Y + .5, X - 1.3, Y - 1.3, z + h, z + h + .62, 3, .55, GR); z += h + .62; S.add(0, 0, z - .05, 2 * X - 2.4, 2 * Y - 2.4, .2, GR)
    for x in (-.8, 0, .8): S.lathe(x, 0, z, [(0, .10), (.05, .18), (.18, .22), (.32, .12), (.4, .06), (.6, .01)], ['#b8862e'], 12)
    S.done()


def GLOW():
    """A lamp-lit window."""
    m = mat('#3a1c08', 1); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*lin('#ff9a3a'), 1); b.inputs['Emission Strength'].default_value = 5; return m


# ------------------------------------------------------------------ Nagar: the city of timber and brick
def tall_pillar():
    """A polished sandstone pillar, twelve tall, with a bell of petals, a drum with geese and an elephant standing on it."""
    r = .46; g = mat('#e2c08c', .22, 0, .08, 3); S = Stone(); [S.lathe(0, 0, z, [(0, q), (.22, q)], ['#b9835c', '#a9714b'], 4) for z, q in ((0, 1.6), (.22, 1.3), (.44, 1.0))]
    loft([(0, r, r), (9.4, r * .76, r * .76)], g, None, (0, 0, .6), seg=40, sub=2); loft([(0, .36, .36), (.08, .44, .44), (.16, .37, .37), (.34, .74, .74), (.62, .78, .78), (.95, .56, .56), (1.2, .40, .40)], g, None, (0, 0, 10.0), seg=40, sub=5, fold=.05, nfold=16)
    tube(ringpts(.44, .44, 11.24, n=40), .06, g, closed=True); loft([(0, .70, .70), (.04, .74, .74), (.42, .74, .74), (.46, .70, .70)], g, None, (0, 0, 11.28), seg=40, sub=2, sq=2)
    for k in range(10): a = P2 * k / 10; ball(.11, g, None, (.75 * math.cos(a), .75 * math.sin(a), 11.50), (.45, 1.35, .8), (0, 0, math.degrees(a)), seg=12); ball(.045, g, None, (.79 * math.cos(a + .17), .79 * math.sin(a + .17), 11.60), seg=8)
    S.done(); H.elephant(0, 0, 11.74, 1.5, g)


def citygate():
    """The gate of the city: two square towers of fired brick with timber galleries under tiled roofs, joined by a covered bridge over a passage where an elephant with its riders fits."""
    S = Stone(); BR = T2.FIRED; Wd = lambda: mat('#6d4526', .85, 0, .35, 8, .5, (3, 3, .5))
    for e in (-1, 1):
        x = e * 4.6; S.wall(x, 0, 1.9, 2.2, 0, 6.2, BR, .19, .52, 'SEW')
        for z in (1.6, 3.6, 5.6): S.course(x, 0, 1.9, 2.2, [(.05, z), (.10, z + .08), (.10, z + .2), (.02, z + .26)], ['#d9b27e', '#cda470'], .6)
        for z in (2.2, 4.2): [arch_window(S, x + u, -2.2, z) for u in (-.85, .85)]
        for i in range(5):
            for y in (-2.5, 2.5): rod((x - 2.1 + i * 1.05, y, 6.2), (x - 2.1 + i * 1.05, y, 8.0), .09, Wd())
        box(4.7, 5.5, .22, (x, 0, 6.3), Wd()); T2.rail(x - 2.3, -2.65, x + 2.3, -2.65, 6.4, .8, .5) if hasattr(T2, 'rail') else H.rail(x - 2.3, -2.65, x + 2.3, -2.65, 6.4, .8, .5); box(3.2, 3.6, 1.8, (x, 0, 7.2), mat('#e8cf9c', .95, 0, .12, 4)); T2.hip(x, 0, 2.9, 3.2, 1.0, 8.0, 9.9, 9); [H.finial(x + u, 0, 9.95, .28) for u in (-.8, 0, .8)]
    box(5.6, 3.4, .35, (0, 0, 5.1), Wd()); [rod((e * 2.6, y, 0), (e * 2.6, y, 5.0), .17, Wd()) for e in (-1, 1) for y in (-1.8, 0, 1.8)]
    for k in range(7): box(.16, 4.0, .22, (-2.4 + .8 * k, 0, 5.35), Wd())
    H.rail(-2.7, -1.9, 2.7, -1.9, 5.45, .8, .45); [rod((-2.4 + 1.2 * k, y, 5.4), (-2.4 + 1.2 * k, y, 7.0), .08, Wd()) for k in range(5) for y in (-1.6, 1.6)]; T2.vault((0, 0, 7.0), 0, -2.9, 2.9, 2.1, 1.7, 9, pots=3, ps=.2)
    [H.cloth(u, -2.05, 5.3, 1.1, 2.0, 'x') for u in (-1.6, 0, 1.6)]
    S.done()


def arch_window(S, x, y, z, w=.7, h=1.05): box(w, .06, h, (x, y - .02, z + h / 2), mat('#1a100a', 1)); [box(.09, .16, h + .1, (x + e * (w / 2 + .03), y - .05, z + h / 2), mat('#6d4526', .85)) for e in (-1, 1)]; H.hoop and tube([(x + (w / 2 + .05) * math.cos(a), y - .07, z + h + .36 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], .06, mat('#d9b27e', .8)); mesh([(x, y - .04, z + h)] + [(x + (w / 2) * math.cos(a), y - .04, z + h + .32 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], [(0, k, k + 1) for k in range(1, 12)], mat('#4a2c18', .9))


def citywall():
    """Eight tiles of the city wall: brick below, a timber gallery with a tiled roof above."""
    S = Stone(); Wd = lambda: mat('#6d4526', .85, 0, .35, 8, .5, (3, 3, .5)); S.wall(0, 0, 4, .9, 0, 4.2, T2.FIRED, .19, .52, 'S'); S.course(0, 0, 4, .9, [(.05, 4.0), (.12, 4.1), (.12, 4.25)], ['#d9b27e'], .6, faces='S')
    [rod((-3.9 + 1.3 * k, -.9, 4.2), (-3.9 + 1.3 * k, -.9, 5.6), .08, Wd()) for k in range(7)]; H.rail(-4, -.95, 4, -.95, 4.25, .7, .5); T2.hip(0, 0, 4.15, 1.4, 3.9, 5.6, 6.4, 5); S.done()


# ------------------------------------------------------------------ Gram: the village on the river
def ferry():
    """A broad river boat of planks with a mat hood amidships and a long steering oar. Prow to +X, 7 long, floats at z = 0."""
    Wd = mat('#5b3a22', .85, 0, .45, 7, .6, (.6, 4, 4)); D = mat('#2f1d12', .9); n = 44; V = []; m = 9
    for i in range(n + 1):
        t = i / n * 2 - 1; w = .92 * (1 - abs(t) ** 2.6) ** .8 + .05; k = .50 * abs(t) ** 2.4 * (1.7 if t > 0 else 1.25)
        for j in range(m): a = math.pi * j / (m - 1); V.append((t * 3.5, -w * math.cos(a), k + .42 - .70 * math.sin(a) ** .8 * (1 - .35 * abs(t) ** 3)))
    F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n) for j in range(m - 1)]; mesh(V, F, Wd); mesh([(x * .985, y * .93, z + .035) for x, y, z in V], [f[::-1] for f in F], D)
    for j in (0, m - 1): tube([V[i * m + j] for i in range(n + 1)], .045, Wd)
    for x in (-2.4, -1.5, .1, 1.5, 2.4): box(.16, 1.7 * (1 - abs(x / 3.5) ** 2.6), .06, (x, 0, .30 + .05 * abs(x)), Wd)
    q = 15; hood = [(-1.35 + 1.9 * i / 8, .86 * math.cos(math.pi * j / q), .42 + 1.0 * math.sin(math.pi * j / q) + .02 * (i % 2)) for i in range(9) for j in range(q + 1)]; mesh(hood, [(i * (q + 1) + j, (i + 1) * (q + 1) + j, (i + 1) * (q + 1) + j + 1, i * (q + 1) + j + 1) for i in range(8) for j in range(q)], mat('#b0894a', .95, 0, .35, 16, .8, (1, 8, 8)))
    [tube([hood[i * (q + 1) + j] for j in range(q + 1)], .03, Wd) for i in (0, 4, 8)]; rod((-3.1, .2, 1.05), (-5.4, .55, -.35), .035, Wd); box(.9, .04, .26, (-5.5, .56, -.42), Wd, rot=(0, -31, -8))
    [H.jar(x, y, 1.1) if False else D_pot(x, y) for x, y in ((.95, .3), (1.15, -.25), (1.25, .1))]


def D_pot(x, y, z=.12): loft([(0, .08, .08), (.05, .15, .15), (.16, .19, .19), (.26, .12, .12), (.29, .08, .08), (.33, .11, .11)], mat('#a4532f', .8, 0, .2, 9), None, (x, y, z), seg=16)


def jetty():
    """A landing of posts and planks reaching 5 out over the water (+X), the deck at .5."""
    W = mat('#6a4a2e', .9, 0, .45, 7, .6, (4, .6, 4))
    for k in range(26): box(.17, 1.5 + rnd.uniform(-.1, .1), .05, (.1 + k * .195, rnd.uniform(-.04, .04), .5 + rnd.uniform(-.01, .01)), W, rot=(0, 0, rnd.uniform(-2, 2)))
    for x in (.3, 1.9, 3.5, 5.0):
        for y in (-.68, .68): rod((x, y, -1.2), (x + rnd.uniform(-.05, .05), y, .62 + rnd.random() * .5), .055, W)
        rod((x, -.75, .42), (x, .75, .42), .05, W)


def kiosk():
    """A watch pavilion for a tower: eight pillars with brackets under two roofs of stone slabs and a gilded pot, 3 wide."""
    S = Stone(); X = 1.45; S.course(0, 0, X + .2, X + .2, [(0, 0), (.08, .1), (0, .3)], GR, .6); flat(S, -X, X, -X, X, .3, GR, .6)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            if x or y: a, b = x * (X - .15), y * (X - .15); S.lathe(a, b, .3, [(0, .17), (.2, .17)], GR, 4); S.lathe(a, b, .5, [(0, .11), (.7, .13), (1.2, .10)], GR, 8); S.lathe(a, b, 1.7, [(0, .13), (.14, .30), (.3, .34)], GR, 4)
    S.course(0, 0, X, X, [(0, .3), (.06, .8), (.12, .8)], GR, .5, .1, 'SENW'); T3.slabs(S, 0, 0, X + .65, X + .65, .9, .9, 2.0, 2.6, 3, .5, GR); S.wall(0, 0, .8, .8, 2.55, 3.0, GR, .3, .5, 'SENW'); T3.slabs(S, 0, 0, 1.25, 1.25, .25, .25, 3.0, 3.7, 3, .4, GR)
    S.lathe(0, 0, 3.65, [(0, .26), (.08, .34), (.24, .40), (.42, .30), (.5, .14), (.6, .18), (.72, .08), (1.0, .01)], ['#c8922e'], 16); S.done()
