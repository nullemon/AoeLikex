"""The market of the four ages (market, market_a2, market_a3, market_a4): a low, open place full of wares, never a house with a door. See kit.py for how to run.

What marks it in every age: striped awnings and round sunshades over heaps of spice, cloth, brass, pots and fruit, a great pair of scales, and a money-changer with his silver coins.
Models looked at: the potters' and weavers' markets of the villages; the shop rows of the towns in the Arthashastra, where a superintendent watches weights and prices, and its
punch-marked silver coin, the pana; the long pillared bazaar streets of Vijayanagara (Hampi), older in form than their present stones; the arcaded squares (chowk) and covered bazaars of Fatehpur Sikri and Delhi.
No sacred sign and no figure of a god. No animal, meat, fish or leather is sold here: grain, fruit, spices, cloth, brass, pots, milk and ghee. Money and measures are plain: small square silver bits, stone weights, a beam with two pans."""
from kit import *
import bld_hall as H, bld_military as M, bld_animals as A, houses as D, age2 as T2, age3 as T3, age4 as T4
from core import OUT, WHAT
from bld_hall import PI2

CREAM = '#f4e8c8'
SPICE = ['#f2b51e', '#c9281a', '#7f9f34', '#e07a1c', '#f1e4c2', '#7a4326', '#2f57a6']      # turmeric, chilli, fennel, saffron, rice, pepper, indigo
CLOTHS = ['#e9b82e', TEAM, '#2f7f86', '#f1e3c4', '#d9702a', '#33589c', TEAM, '#5f8d3c']
BRASS = lambda: mat('#edb53c', .32, .5)
POLE = lambda: mat('#8a5a34', .8, noise=.25, scale=12)
CORD = lambda: mat('#c9a566', .95, noise=.3, scale=40)
rnd = T3.rnd


# ------------------------------------------------------------------ wares
def heap_of(x, y, z, r, col, h=None, dish='#a9773e'):
    """A cone of ground spice or grain on a flat dish."""
    h = h or r * 1.05; loft([(0, r * .95, r * .95), (.02, r * 1.12, r * 1.12), (.035, r * 1.12, r * 1.12)], mat(dish, .8, noise=.2, scale=20), None, (x, y, z), seg=16, sub=1)
    loft([(.02, r, r), (h * .38, r * .70, r * .70), (h * .78, r * .28, r * .28), (h, .008, .008)], mat(col, .95, noise=.20, scale=34), None, (x, y, z), seg=16, sub=2)


def spices(x0, y0, x1, y1, n, z=.03, r=.10, k0=0, cols=None):
    """A row of such cones between two points."""
    for k in range(n): t = k / max(1, n - 1); heap_of(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, r, (cols or SPICE)[(k + k0) % len(cols or SPICE)])


def rolls(x0, y0, x1, y1, z, n, up=2, along='x', r=.05, L=.30, k0=0):
    """Bolts of cloth lying side by side in layers, their ends towards the buyer. along: the way the row runs."""
    for j in range(up):
        m = n - j
        for k in range(m):
            t = (k + .5 + j * .5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; zz = z + r + j * r * 1.75; c = CLOTHS[(k * 3 + j * 5 + k0) % 8]; d = (0, L / 2) if along == 'x' else (L / 2, 0)
            rod((x - d[0], y - d[1], zz), (x + d[0], y + d[1], zz), r * .96, mat(c, .85), seg=10); e = (x, y - L / 2 - .003, zz) if along == 'x' else (x + L / 2 + .003, y, zz); ball(r * .38, mat('#7a4a2c', .9), None, e, (1, .2, 1) if along == 'x' else (.2, 1, 1), seg=8)


def folded(x, y, z, n=4, w=.20, d=.16, k0=0, rot=0):
    """A pile of folded cloth."""
    for k in range(n): box(w - .012 * (k % 2), d, .036, (x, y, z + .018 + k * .037), mat(CLOTHS[(k * 3 + k0) % 8], .85), rot=(0, 0, rot + rnd.uniform(-5, 5)), jitter=.004)


def vessel(x, y, z, s=1., m=None):
    """Round water vessel with a narrow neck."""
    loft([(0, .04 * s, .04 * s), (.03 * s, .085 * s, .085 * s), (.08 * s, .10 * s, .10 * s), (.13 * s, .070 * s, .070 * s), (.15 * s, .045 * s, .045 * s), (.18 * s, .065 * s, .065 * s)], m or BRASS(), None, (x, y, z), seg=14, sub=2)


def brassware(x, y, z=.03, s=1.):
    """Towers of vessels, a great dish standing on edge, small pots before it."""
    for dx, n in ((-.13, 3), (.11, 2)): [vessel(x + dx * s, y, z + .165 * s * k, s * (1 - .10 * k)) for k in range(n)]
    loft([(0, .15 * s, .15 * s), (.012, .17 * s, .17 * s), (.03, .15 * s, .15 * s)], BRASS(), None, (x + .01, y + .16 * s, z + .30 * s), (78, 0, 8), seg=20, sub=1); [vessel(x + (-.06 + .13 * k) * s, y - .17 * s, z, .55 * s) for k in range(3)]


def crockery(x, y, z=.02, n=3, s=.62, cols=('#b1552e', '#a04a27', '#bf6538')):
    """A potter's pile: n rows of round pots, each layer in the hollows of the last."""
    r = .235 * s
    for j in range(n):
        for a in range(n - j):
            for b in range(n - j): D.pot(x + (a - (n - j - 1) / 2) * r * 1.12, y + (b - (n - j - 1) / 2) * r * 1.12, s, cols[(a + 2 * b + j) % 3], z + j * .185 * s, band=(a + b + j) % 2 == 0)


def fruit(x, y, z, r, col, h=.10, leaf=False):
    """A broad basket heaped with round fruit."""
    loft([(0, r * .78, r * .78), (h, r * 1.03, r * 1.03)], mat('#a9773e', .9, noise=.3, scale=22), None, (x, y, z), seg=16, sub=1); tube(ringpts(r * 1.03, r * 1.03, h, n=16, cx=x, cy=y), .014, mat('#cf9f56', .9), closed=True).location.z = z; m = mat(col, .6, noise=.10, scale=20); s = r * .30; ball(r * .9, mat('#4a2f18', 1), None, (x, y, z + h * .9), (1, 1, .28), seg=12)
    for q, n, zz in ((.72, 9, .1), (.40, 6, .55), (0, 1, .95)):
        for k in range(n): a = PI2 * k / n + q; ball(s, m, None, (x + q * r * math.cos(a), y + q * r * math.sin(a), z + h + s * (.35 + zz)), seg=8)
    if leaf: [ball(s * .8, mat('#5f8f35', .8), None, (x + r * .95 * math.cos(a), y + r * .95 * math.sin(a), z + h * 1.15), (1.3, .7, .35), (0, 0, math.degrees(a)), seg=8) for a in (.4, 2.2, 4.0, 5.4)]


def bale(x, y, z, rot=0, c=CREAM, s=1.):
    """Pressed bale of cotton or cloth in sacking, corded both ways."""
    j = M.turned((x, y, z), (0, 0, rot)); loft([(0, .17 * s, .13 * s), (.04 * s, .195 * s, .15 * s), (.18 * s, .195 * s, .15 * s), (.22 * s, .17 * s, .13 * s)], mat(c, .95, noise=.12, scale=14), j, sq=5, seg=24, sub=2)
    for u in (-.09, .09): tube([(u * s, -.155 * s, .01), (u * s, -.158 * s, .11 * s), (u * s, -.13 * s, .226 * s), (u * s, .13 * s, .226 * s), (u * s, .158 * s, .11 * s)], .011, CORD(), j, seg=5)
    tube([(.20 * s * a, .155 * s * b, .11 * s) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .011, CORD(), j, seg=5, closed=True)


def scales(x, y, h=1.0, w=.36, rot=0, z=.02, post=None, loads=(SPICE[0], None)):
    """The great pair of scales: a post on a foot, a brass beam, two hanging pans, one with goods and one with stone weights."""
    j = M.turned((x, y, z), (0, 0, rot)); m = post or POLE(); b = BRASS(); box(.34, .20, .05, (0, 0, .025), m, j); rod((0, 0, .04), (0, 0, h), .030, m, j, seg=10); ball(.048, b, j, (0, 0, h + .02), seg=10)
    for e in (-1, 1): rod((e * .13, 0, .05), (0, 0, .24), .018, m, j, seg=6)
    rod((-w, 0, h - .05), (w, 0, h - .11), .022, b, j, seg=8)
    for e in (-1, 1):
        t = h - .08 - .03 * e; low = .20 - .05 * e; [rod((e * w, 0, t), (e * w + .11 * math.cos(R(a)), .11 * math.sin(R(a)), low + .03), .006, CORD(), j, seg=4) for a in (30, 150, 270)]; loft([(0, .06, .06), (.03, .125, .125), (.045, .125, .125)], b, j, (e * w, 0, low), seg=16, sub=1)
        if e < 0: loft([(0, .10, .10), (.05, .06, .06), (.085, .008, .008)], mat(loads[0], .95, noise=.2, scale=30), j, (e * w, 0, low + .03), seg=12, sub=2)
        else: [box(.07, .07, q, (e * w + dx, dy, low + .03 + q / 2), mat('#8d857a', .9, noise=.2), j) for dx, dy, q in ((-.035, 0, .09), (.045, .02, .06))]


def changer(x, y, rot=0, z=.02, seatc=None):
    """The money-changer: a low desk with rows of square silver bits, his chest, a cushion and a small balance."""
    j = M.turned((x, y, z), (0, 0, rot)); box(.62, .50, .018, (0, .10, .009), mat(seatc or '#8e2f24', .95), j); [box(.62, .028, .020, (0, .10 + e * .22, .012), mat('#e9b82e', .9), j) for e in (-1, 1)]
    box(.44, .20, .03, (0, -.06, .15), mat('#8a5330', .7, noise=.2, scale=14), j); [box(.03, .16, .14, (e * .19, -.06, .07), mat('#6d4526', .8), j) for e in (-1, 1)]; box(.40, .17, .008, (0, -.06, .169), mat('#7d2331', .9), j); s = mat('#f2f5f7', .25, .30)
    for a in range(6):
        for b in range(3): box(.036, .034, .012 + .012 * ((a * 2 + b) % 3), (-.155 + a * .062, -.115 + b * .050, .178), s, j, rot=(0, 0, rnd.uniform(-20, 20)))
    box(.22, .14, .13, (.17, .20, .07), mat('#7a4526', .7, noise=.2), j); box(.225, .145, .02, (.17, .20, .10), BRASS(), j); box(.225, .145, .02, (.17, .20, .03), BRASS(), j); [box(.030, .030, .03, (.10 + .035 * a, .16 + .04 * (a % 2), .15), s, j, rot=(0, 0, 17 * a)) for a in range(5)]
    ball(.14, mat(TEAM, .85), j, (-.14, .20, .05), (1, .85, .42), seg=14)


def rug(x, y, w, d, rot=0, c='#9b2c22', c2='#e9b82e', z=.016):
    """Cloth or carpet spread on the ground for the goods."""
    j = M.turned((x, y, z), (0, 0, rot)); box(w, d, .014, (0, 0, .007), mat(c, .95, noise=.12, scale=16), j)
    for e in (-1, 1): box(w, .026, .018, (0, e * (d / 2 - .045), .009), mat(c2, .9), j); box(.026, d, .018, (e * (w / 2 - .045), 0, .009), mat(c2, .9), j)


# ------------------------------------------------------------------ shade
def sunshade(x, y, h=1.02, r=.42, z=.02, cols=(TEAM, CREAM), n=10, fringe=True, rise_=.20, tip=None, lean=0):
    """Great round sunshade of cloth (or of palm leaf) on a pole, with a scalloped edge."""
    j = M.turned((x, y, z), (0, lean, 0)); rod((0, 0, 0), (0, 0, h + rise_), .024, POLE(), j, seg=8); ball(.04, tip or BRASS(), j, (0, 0, h + rise_ + .03), (1, 1, 1.3), seg=10); loft([(0, .10, .10), (.05, .08, .08), (.07, .03, .03)], mat('#8d857a', .9), j, seg=12, sub=1)
    prof = [(1, 0), (.72, .46), (.38, .82), (0, 1)]
    for k in range(n):
        V = [(r * q * math.cos(PI2 * (k + a / 4) / n), r * q * math.sin(PI2 * (k + a / 4) / n), h + rise_ * v - .010 * math.sin(math.pi * a / 4) * q) for q, v in prof for a in range(5)]; m = mat(cols[k % len(cols)], .8); mesh(V, [(i * 5 + a, i * 5 + a + 1, i * 5 + a + 6, i * 5 + a + 5) for i in range(3) for a in range(4)], m, j, smooth=False)
        if fringe: P = [(r * 1.004 * math.cos(PI2 * (k + a / 6) / n), r * 1.004 * math.sin(PI2 * (k + a / 6) / n), .035 + .04 * math.sin(math.pi * a / 6)) for a in range(7)]; mesh([(a, b, h - e * d) for e in (0, 1) for a, b, d in P], [(t, t + 1, t + 8, t + 7) for t in range(6)], m, j, smooth=False)
        a = PI2 * k / n; rod((r * .98 * math.cos(a), r * .98 * math.sin(a), h - .008), (0, 0, h + rise_ * .72), .007, POLE(), j, seg=4)


def leafshade(x, y, h=.95, r=.46, z=.02, lean=0):
    """The same of palm leaves sewn together, as villagers carry it."""
    sunshade(x, y, h, r, z, ('#c9a650', '#b18c3c', '#d8b968', '#bd9845'), 16, False, .17, mat('#7a5a2c', .9), lean)


def shade(p, q, n=8, cols=(TEAM, CREAM), sag=.05, poles=(True, True), ground=.0, r=.022, m=None, wave=True, back=False):
    """Awning of sewn strips from the high edge p = (a, b) to the low edge q = (a, b), with scallops along q (and p, if it stands free); poles: at the ends of q and of p."""
    a, b = [Vector(v) for v in p]; c, d = [Vector(v) for v in q]; up = Vector((0, 0, 1)); k_ = 7; f = lambda u, t: a.lerp(b, u).lerp(c.lerp(d, u), t) - up * (sag * math.sin(math.pi * t) * (.5 + .5 * math.sin(math.pi * u)) + .010 * math.sin(u * 23) * t)
    for i in range(n):
        mm = mat(cols[i % len(cols)], .8); V = [f((i + e / 2) / n, t / k_) for e in range(3) for t in range(k_ + 1)]; mesh(V, [(e * (k_ + 1) + t, e * (k_ + 1) + t + 1, (e + 1) * (k_ + 1) + t + 1, (e + 1) * (k_ + 1) + t) for e in range(2) for t in range(k_)], mm)
        for t in ((1, 0) if back else (1,)):
            if wave: P = [(f((i + s / 6) / n, t), .045 + .045 * math.sin(math.pi * s / 6)) for s in range(7)]; o = (c - a).normalized() * (.004 if t else -.004); mesh([v + o - up * (e * g) for e in (0, 1) for v, g in P], [(s, s + 1, s + 8, s + 7) for s in range(6)], mm, smooth=False)
    m = m or POLE()
    for on, e in ((poles[0], (c, d)), (poles[1], (a, b))):
        if on: [(rod((v.x, v.y, ground), (v.x, v.y, v.z + .03), r, m, seg=8), ball(r * 1.6, BRASS(), None, (v.x, v.y, v.z + .05), seg=8)) for v in e]


# ------------------------------------------------------------------ furniture of the yard
def wheel(j, y, r, m, n=8):
    tube([(r * math.cos(a), y, r * math.sin(a)) for a in (PI2 * k / 24 for k in range(24))], .028, m, j, closed=True, seg=8); ball(.05, m, j, (0, y, 0), (1, 1.3, 1), seg=10); [rod((0, y, 0), (r * math.cos(PI2 * k / n), y, r * math.sin(PI2 * k / n)), .014, m, j, seg=6) for k in range(n)]


def cart(x, y, rot=0, load='sacks', s=1.):
    """Bullock cart at rest on its yoke pole: two spoked wheels, a plank bed with stakes, a load."""
    j = M.turned((x, y, .0), (0, 0, rot)); j.scale = (s,) * 3; w, w2 = mat('#7d5230', .85, noise=.3, scale=14), mat('#a87242', .85, noise=.25, scale=14); ax = M.turned((0, 0, .27), (0, 0, 0), j); [wheel(ax, e * .27, .26, w) for e in (-1, 1)]; rod((0, -.31, 0), (0, .31, 0), .028, w, ax)
    b = M.turned((0, 0, .32), (0, 7, 0), j); [box(.84, .082, .03, (0, -.17 + k * .085, 0), mat(('#a87242', '#95613a', '#b37d4a')[k % 3], .85, noise=.2, scale=14), b) for k in range(5)]; [rod((-.40, e * .19, .015), (1.02, e * .03, -.03), .024, w, b) for e in (-1, 1)]; rod((1.0, -.24, 0), (1.0, .24, 0), .026, w2, b)
    for e in (-1, 1):
        [rod((u, e * .20, 0), (u, e * .23, .20), .014, w, b, seg=6) for u in (-.38, -.12, .14, .38)]; rod((-.41, e * .23, .18), (.41, e * .23, .18), .014, w2, b, seg=6)
    if load == 'sacks': [M.sack(0, 0, 0, 0, .9, tone=k).__class__ for k in ()]; [loft([(0, .13, .08), (.04, .19, .12), (.09, .19, .12), (.125, .12, .07)], mat(('#c39c66', '#cda873', '#b58c58')[k % 3], .95, noise=.15, scale=10), b, (u, v, zz), (0, 0, a), sq=3.2, seg=20, sub=3) for k, (u, v, zz, a) in enumerate(((-.2, -.05, .02, 90), (.14, .04, .02, 84), (-.02, .0, .13, 92)))]
    if load == 'cotton': [loft([(0, .15, .13), (.10, .19, .16), (.20, .10, .09)], mat('#f6f1e4', .95, noise=.1, scale=18), b, (u, 0, .02), seg=14, sub=3) for u in (-.24, .0, .24)]


def dairy(x, y, z=.02, rot=0):
    """Milk and ghee: a low bench with white-washed ghee jars under cloth lids, a broad pan of milk and a brass can with its ladle before it."""
    j = M.turned((x, y, z), (0, 0, rot)); w = mat('#8a5a34', .8, noise=.25, scale=12); box(.70, .26, .04, (0, .08, .20), w, j); [box(.05, .22, .19, (e * .28, .08, .095), w, j) for e in (-1, 1)]; clay, lid, milk = mat('#d9b48a', .8, noise=.15, scale=14), mat('#f4e8c8', .9), mat('#fffaf0', .5)
    for k in range(3):
        q = M.turned((-.22 + .22 * k, .08, .22), (0, 0, 0), j); loft([(0, .06, .06), (.06, .10, .10), (.13, .095, .095), (.18, .06, .06), (.20, .065, .065)], clay, q, seg=14, sub=2); loft([(.195, .080, .080), (.215, .075, .075), (.235, .03, .03)], mat(TEAM, .85) if k == 1 else lid, q, seg=12, sub=1); tube(ringpts(.066, .066, .185, n=12), .010, CORD(), q, 5, True)
    loft([(0, .10, .10), (.05, .17, .17), (.075, .175, .175), (.075, .155, .155)], mat('#b1552e', .8, noise=.2), j, (-.20, -.20, 0), seg=18, sub=1); loft([(0, .158, .158), (.008, .150, .150)], milk, j, (-.20, -.20, .066), seg=18, sub=1)
    loft([(0, .09, .09), (.10, .105, .105), (.17, .07, .07), (.21, .085, .085)], BRASS(), j, (.18, -.19, 0), seg=16, sub=2); loft([(0, .070, .070), (.006, .066, .066)], milk, j, (.18, -.19, .205), seg=14, sub=1); rod((.19, -.19, .20), (.27, -.15, .40), .010, BRASS(), j, seg=6)


def mudbench(x, y, X, Y, h, col='#b98a58'): loft([(0, X + .03, Y + .03), (h * .8, X, Y), (h, X - .02, Y - .02)], mat(col, .95, noise=.2, scale=6, bump=.5), None, (x, y, 0), sq=8, seg=32, sub=2)


# ------------------------------------------------------------------ I: the village market
def market():
    """Village market: one open shed of thatch, awnings of cloth on bamboo, wares on mats in a trodden yard."""
    M.earth(1.5, 1.5, '#b88650'); bam = mat('#c39b52', .7, noise=.2, scale=8)
    # the shed at the back: open on every side, wares on a mud bench
    cx, cy, X, Y, Zw = -.10, .92, 1.10, .40, 1.14; mudbench(cx, cy, X + .06, Y + .08, .16); [M.pillar(cx + a * X, cy + b * Y, .16, Zw, .044, 'x') for a in (-1, -.34, .34, 1) for b in (-1, 1)]
    [rod((cx - X - .16, cy + b * Y, Zw), (cx + X + .16, cy + b * Y, Zw), .040, M.wood(2)) for b in (-1, 1)]; [rod((cx + a * X, cy - Y - .1, Zw + .03), (cx + a * X, cy + Y + .1, Zw + .03), .034, M.wood()) for a in (-1, -.34, .34, 1)]
    M.weave(2 * X - .1, .60, (cx, cy + Y - .02, .18)); at = M.hip(cx, cy, X + .26, Y + .28, Zw + .05, .76, .03, Zw + .72, bulge=.07, droop=.10); M.straw(at, 6, seed=5); M.straw(lambda q, t: at(.82 + .18 * q, t), 1, .08, seed=8, eave=False, fresh=.25); M.batten(at, .34); M.batten(at, .82, .11); M.crest([Vector((cx + .84 * (k / 7 - 1), cy, Zw + .76 + .05 * (1 - (k / 7 - 1) ** 2))) for k in range(15)], .055, 7)
    mudbench(cx, cy - .16, X - .10, .15, .40, '#a87848'); rolls(cx - X + .16, cy - .16, cx - .42, cy - .16, .40, 5, 2); [vessel(cx - .24 + .20 * k, cy - .16, .40, .95) for k in range(3)]; spices(cx + .46, cy - .16, cx + X - .20, cy - .16, 3, .40, .095, 1)
    [H.cloth(cx + a * .68 * X, cy - Y - .05, Zw - .02, .30, .38, tail=.08) for a in (-1, 1)]
    # cloth awnings on bamboo before it
    shade([(-1.38, .16, 1.12), (-.42, .16, 1.12)], [(-1.38, -.52, .84), (-.42, -.52, .84)], 8, m=bam, back=True); D.mat_on_ground(-.90, -.22, .94, .60); spices(-1.24, -.40, -.56, -.40, 4, .03, .105, 0); spices(-1.24, -.14, -.56, -.14, 4, .03, .105, 4)
    shade([(.56, .20, 1.02), (1.36, .20, 1.02)], [(.56, -.42, .78), (1.36, -.42, .78)], 6, ('#e2a02a', CREAM), m=bam, back=True); D.mat_on_ground(.96, -.14, .78, .54); fruit(.76, -.28, .03, .14, '#e9a21d'); fruit(1.10, -.30, .03, .15, '#c5321f'); fruit(.92, -.02, .03, .14, '#79a63a'); fruit(1.24, -.04, .03, .13, '#f0c63a')
    # the potter's corner, milk and ghee, the scales, a cart
    leafshade(.22, -.98, .98, .46); crockery(.30, -1.14, .02, 3, .60); D.pot(.70, -1.20, .95); D.pot(.76, -.96, .7, '#8f4526')
    dairy(-1.02, -1.06, .02, 6); scales(.12, -.40, 1.02, .30, 12); cart(1.18, -.92, 118, 'sacks', .92)
    M.basket(-.46, -1.14, 0, .15, .16, '#e9c04a'); M.basket(-.20, -1.32, 0, .13, .14, '#93a04c', .5); M.sack(-.44, -.84, 0, 24, .9); M.wisps([(1.0, -1.2), (-1.0, -.9), (.5, -.7)]); D.flag(-1.40, -1.36, 1.72, .50, .34)


# ------------------------------------------------------------------ II: the shops of the city
def lean(x0, x1, y0, z0, y1, z1, s='S', courses=3):
    """Tiled lean-to from the low edge y0 at z0 up to y1 at z1; s 'E': the same along the other wall, x and y changed over."""
    P = (lambda u, v, z: Vector((u, v, z))) if s == 'S' else (lambda u, v, z: Vector((v, u, z)))
    T2.tiles(lambda q, t: P(x0 + (x1 - x0) * t, y0 + (y1 - y0) * q, z0 + (z1 - z0) * q), courses, thick=.045)
    m = mat('#8f4f3a', .85, noise=.2, scale=20); [rod(P(u, y0, z0 + .03), P(u, y1, z1 + .03), .034, m, seg=8) for u in (x0, x1)]; rod(P(x0, y1, z1 + .02), P(x1, y1, z1 + .02), .044, m, seg=8)


def counter(x, y, w, d, h, s='S', m=None):
    box(*T2.side(s, w, d, .045), (x, y, h), T2.TIMB()); box(*T2.side(s, w - .06, d - .06, h - .12), (x, y, h / 2 + .06), m or T2.LACQ())


def market_a2():
    """Shops of brick and timber round two sides of a paved yard, one tiled roof running round, an upper room for the overseer of trade on the corner."""
    T2.TILE, T2.OLD, T2.mat = [lin(c) for c in ('#b26643', '#a65c3a', '#bd764f', '#9a5233')], [lin(c) for c in ('#7f5242', '#70503f', '#8b6150', '#665044')], mat      # age3 changes them when it is loaded
    B = T2.yard(1.45, 1.45); T2.pave(B, -1.43, 1.43, -1.43, .52); lacq, F, G = T2.LACQ(), .12, 1.10
    # back row: a brick block with its shops open to the yard
    box(2.80, .86, F - .02, (0, .98, F / 2), T2.STONED()); T2.brick_wall(B, .02, 1.14, 1.34, .26, F, G); box(2.6, .05, .86, (.0, .87, F + .45), T2.DARK()); px = (-.60, .05, .70, 1.33)
    for u in px: T2.column(u, .60, F, G - .04, .048)
    box(2.02, .10, .09, (.37, .60, G - .02), lacq); [box(.05, .28, .86, (u, .74, F + .43), T2.WHITEW()) for u in px]
    lean(-.66, 1.46, .40, G - .02, 1.10, G + .42); T2.brick_wall(B, .40, 1.26, 1.00, .14, G, G + .34); lean(-.66, 1.46, 1.46, G + .10, 1.10, G + .42, courses=1)
    [counter(u, .68, .56, .22, F + .34) for u in (-.27, .38, 1.02)]; z = F + .365
    rolls(-.52, .68, -.02, .68, z, 5, 2, L=.22); spices(.19, .68, .57, .68, 3, z, .080, 0); [vessel(.86 + .16 * k, .68, z, .85) for k in range(3)]; [vessel(.94 + .16 * k, .70, z + .15, .7) for k in range(2)]
    for k in range(6): rod((-.53 + k * .095, .84, .88), (-.53 + k * .095, .84, 1.02), .036, mat(CLOTHS[(k * 3 + 1) % 8], .85), seg=8)
    # left row, its shops facing the yard
    box(.70, 1.36, F - .02, (-1.06, -.06, F / 2), T2.STONED()); T2.brick_wall(B, -1.22, -.08, .18, .66, F, G); box(.05, 1.2, .86, (-1.03, -.08, F + .45), T2.DARK())
    for v in (-.70, -.08, .56): T2.column(-.76, v, F, G - .04, .048)
    box(.10, 1.40, .09, (-.76, -.08, G - .02), lacq); [box(.28, .05, .86, (-.90, v, F + .43), T2.WHITEW()) for v in (-.70, -.08)]
    lean(-.80, .62, -.56, G - .02, -1.24, G + .42, 'E'); lean(-.80, .62, -1.46, G + .16, -1.24, G + .42, 'E', 1)
    V = [(-1.44, -.755, G - .1), (-.60, -.755, G - .1), (-.60, -.755, G), (-1.24, -.755, G + .40), (-1.44, -.755, G + .14)]; mesh(V, [(0, 1, 2, 3, 4)], T2.WHITEW(), smooth=False); T2.window(-1.20, -.74, .72, 'S', .22, .30)
    [counter(-.86, v, .52, .20, F + .34, 'E') for v in (-.39, .24)]; spices(-.86, -.56, -.86, -.22, 3, z, .072, 3); [fruit(-.86, .13 + .20 * k, z, .085, c, .06) for k, c in enumerate(('#e9a21d', '#c5321f'))]
    # the overseer's room on the corner
    ux, uy, a, b, zu, U = -1.00, 1.02, .40, .40, G - .02, 1.06; T2.brick_wall(B, ux, uy, a, b, F, zu); box(2 * a + .16, 2 * b + .16, .08, (ux, uy, zu + .40), T2.WOOD2()); box(2 * a - .04, 2 * b - .04, U, (ux, uy, zu + .4 + U / 2 - .4), T2.WHITEW()); zz = zu + .44; box(2 * a - .02, 2 * b - .02, .12, (ux, uy, zz + .06), T2.OCHRE())
    [T2.window(ux + u, uy - b + .02, zz + .36, 'S', .20, .30) for u in (-.17, .17)]; T2.window(ux + a - .02, uy, zz + .36, 'E', .24, .30); T2.balcony(ux - a - .06, uy - b - .06, ux + a + .06, uy - b - .06, zz - .02, .20); T2.balcony(ux + a + .06, uy - b - .06, ux + a + .06, uy + b, zz - .02, .20)
    T2.vault((ux, uy, zu + U - .02), -90, -.52, .60, .56, .50, 4, pots=2, ps=.055); H.cloth(ux, uy - b - .10, zz + .10, .30, .44, tail=.10)
    # awnings, the money-changer, the scales and the bales in the yard
    shade([(-.02, .42, G - .08), (.78, .42, G - .08)], [(-.02, -.02, .80), (.78, -.02, .80)], 7, poles=(True, False), m=lacq); shade([(-.58, .50, G - .08), (-.58, -.30, G - .08)][::-1], [(-.16, .50, .82), (-.16, -.30, .82)][::-1], 7, ('#e2a02a', CREAM), poles=(True, False), m=lacq)
    rug(.40, .08, .70, .30, 0, '#2f6f78'); fruit(.18, .10, .04, .11, '#79a63a', .07); fruit(.42, .06, .04, .11, '#e9a21d', .07); fruit(.65, .10, .04, .11, '#c5321f', .07)
    sunshade(.92, -.78, 1.02, .46); changer(.92, -.86, 6); scales(.08, -.66, 1.06, .34, 8, post=lacq); brassware(1.18, .06, .03, .95)
    bale(-.98, -1.12, .03, 6); bale(-.60, -1.16, .03, -8, '#e6cf9c'); bale(-.80, -1.14, .245, 14, '#efe0bd'); folded(-.24, -1.18, .03, 5, .22, .18, 1); folded(.02, -1.22, .03, 4, .22, .18, 4)
    spices(.36, -1.26, 1.08, -1.26, 4, .03, .115, 0); D.pot(1.33, -1.28, .75, '#a8502c'); D.pot(1.32, -.42, .75, '#8f4526'); M.banner(-1.32, -1.32, 1.75, .40, .74); B.done()


# ------------------------------------------------------------------ III: the bazaar street of pillars
def lintels(S, x0, y0, x1, y1, z, w=.12, h=.10, cols=None):
    S.add((x0 + x1) / 2, (y0 + y1) / 2, z, abs(x1 - x0) + w, abs(y1 - y0) + w, h, cols or T3.SAND)


def market_a3():
    """Bazaar street in stone, like the long rows of Hampi: pillared galleries on a moulded plinth, two storeys high behind and one at the side, shops between the pillars, the king's scales in the open street."""
    S = T3.yard(1.45, 1.45); T3.flat(S, -1.43, 1.43, -1.43, .5, .04, T3.GRAN, .30); F = .26; G = 1.14; U = .74
    # back gallery
    T3.plinth(S, 0, .96, 1.36, .44, .02, F, T3.GRAN); S.wall(0, 1.26, 1.34, .14, F, G + .1 + U, T3.SAND); box(2.6, .03, .84, (0, 1.105, F + .43), T3.DARK()); px = (-.62, .02, .66, 1.29)
    for u in (-1.29, *px): T3.column(S, u, .60, F, G - .04, .052, 'x')
    T3.column(S, 1.29, .96, F, G - .04, .052, 'y'); lintels(S, -1.29, .60, 1.29, .60, G); lintels(S, 1.29, .60, 1.29, 1.2, G); T = T3.eave(S, 0, .96, 1.36, .44, G + .04, .17, .11, kud=.36, r=.040); T3.flat(S, -1.36, 1.36, .52, 1.4, T, T3.SLAB, .28)
    z = T + .02
    for u in (-1.24, -.62, 0, .62, 1.24): T3.column(S, u, .66, z, z + U, .042, 'x')
    T3.column(S, 1.24, 1.0, z, z + U, .042, 'y'); lintels(S, -1.24, .66, 1.24, .66, z + U + .04, .10, .08); lintels(S, 1.24, .66, 1.24, 1.2, z + U + .04, .10, .08); box(2.3, .03, U - .1, (0, 1.11, z + U / 2), T3.DARK())
    for a, b in ((-1.20, -.66), (.66, 1.20)): T3.seat(S, a, .62, b, .62, z, .20)
    t = T3.eave(S, 0, .98, 1.30, .38, z + U + .08, .15, .10, kud=.36, r=.036); T3.flat(S, -1.30, 1.30, .60, 1.36, t, T3.SLAB, .28); T3.merlons(S, (-1.26, .64), (1.26, .64), t + .01, w=.17, h=.17, t=.07); T3.merlons(S, (1.26, .64), (1.26, 1.34), t + .01, w=.17, h=.17, t=.07); T3.pavilion(S, 0, .98, t, .19, .36, .34, T3.SAND)
    [T3.curtain(u, .62, z + U - .02, .34, .46) for u in (-.31, .31)]
    # side gallery, one storey
    T3.plinth(S, -1.06, -.32, .30, .82, .02, F, T3.GRAN); S.wall(-1.28, -.30, .08, .78, F, G, T3.SAND, faces='SE'); box(.03, 1.40, .84, (-1.19, -.30, F + .43), T3.DARK())
    for v in (-1.06, -.50, .06): T3.column(S, -.84, v, F, G - .04, .050, 'y')
    lintels(S, -.84, -1.06, -.84, .5, G); lintels(S, -1.28, -1.06, -.84, -1.06, G); q = T3.eave(S, -1.06, -.30, .30, .82, G + .04, .15, .11, kud=.36, r=.038); T3.flat(S, -1.36, -.76, -1.12, .52, q, T3.SLAB, .28); T3.merlons(S, (-1.34, -1.08), (-.80, -1.08), q + .01, w=.17, h=.17, t=.07); T3.merlons(S, (-.80, -1.08), (-.80, .42), q + .01, w=.17, h=.17, t=.07)
    # shops between the pillars
    b = F + .24; [(S.add(u, .74, F + .11, .54, .24, .20, T3.SAND), S.add(u, .73, F + .225, .60, .30, .035, T3.PALE)) for u in (-.30, .34, .97)]; rolls(-.54, .74, -.06, .74, b, 5, 2, L=.24); spices(.16, .74, .52, .74, 3, b, .078, 0); [vessel(.80 + .16 * k, .74, b, .85) for k in range(3)]; [vessel(.88 + .16 * k, .76, b + .15, .7) for k in range(2)]
    [(S.add(-.96, v, F + .11, .22, .44, .20, T3.SAND), S.add(-.95, v, F + .225, .28, .50, .035, T3.PALE)) for v in (-.78, -.22, .34)]; spices(-.94, -.93, -.94, -.63, 3, b, .070, 2); [fruit(-.94, -.32 + .20 * k, b, .085, c, .06) for k, c in enumerate(('#e9a21d', '#79a63a'))]; [folded(-.95, .26 + .19 * k, b, 4, .16, .20, k * 3) for k in range(2)]
    # awnings from the pillars into the street
    y = G - .16; shade([(.06, .50, y), (.98, .50, y)], [(.06, .06, .82), (.98, .06, .82)], 8, poles=(True, False)); shade([(-.68, -.80, y), (-.68, .04, y)], [(-.28, -.80, .84), (-.28, .04, .84)], 7, ('#d9702a', CREAM), poles=(True, False))
    rug(.52, .16, .84, .30, 0, '#33589c'); fruit(.26, .18, .04, .115, '#c5321f', .07); fruit(.54, .14, .04, .115, '#e9a21d', .07); fruit(.80, .18, .04, .115, '#79a63a', .07)
    # the king's scales on a low platform in the open, the money-changer beside it, both in the shade of cloth; wares in the street
    hx, hy = .02, -.56; T3.plinth(S, hx, hy, .36, .24, .03, .15, T3.GRAN, teeth=False); scales(hx, hy, 1.10, .32, 6, .18); sunshade(.82, -.78, 1.06, .50, .03); changer(.80, -.88, 6, .05); sunshade(-.42, -1.10, .92, .38, .03, ('#e2a02a', CREAM)); brassware(1.26, -.10, .05, .85)
    rug(-.44, -1.16, .74, .36, 0, '#9b2c22'); spices(-.68, -1.18, -.20, -1.18, 3, .05, .105, 0); bale(1.22, -1.28, .05, 80); bale(.86, -1.32, .05, -6, '#e6cf9c'); spices(.12, -1.24, .56, -1.24, 3, .05, .105, 3)
    D.pot(-.98, -1.32, .7, '#a8502c'); D.pot(1.32, -.62, .75, '#8f4526'); M.banner(-1.33, -1.34, 1.78, .40, .74); S.done()


# ------------------------------------------------------------------ IV: the royal chowk
def market_a4():
    """Royal market square: red sandstone arcades with marble cusped arches round two sides, a high gate with a curved roof, kiosks on the corners, striped awnings, and wares spread on carpets round a fountain."""
    RED, MARB, ROSE = T4.RED, T4.MARB, T4.ROSE; S = T4.yard(1.45, 1.45); T3.flat(S, -1.43, 1.43, -1.43, .5, .04, ROSE, .28); F, G = .24, 1.18
    # arcade at the back
    T4.mplinth(S, 0, .96, 1.36, .44, .02, F, niche=0); S.wall(0, 1.24, 1.34, .16, F, G, RED); box(2.6, .03, .84, (0, 1.065, F + .43), T4.DARK())
    T4.arcade(S, (-1.32, .60), (-.40, .60), 2, F, G, RED, MARB, .044, .10, 5, spring=.58); T4.arcade(S, (.40, .60), (1.32, .60), 2, F, G, RED, MARB, .044, .10, 5, spring=.58); T4.arcade(S, (1.32, .60), (1.32, 1.08), 1, F, G, RED, MARB, .040, .10, 5, (False, True), spring=.58)
    t = T4.chhajja(S, 0, .96, 1.36, .44, G + .08, .17, .08, br=.26, bh=.18); S.course(0, .96, 1.36, .44, [(0, G), (0, G + .08)], RED, .3); T3.flat(S, -1.36, 1.36, .52, 1.4, t, ROSE, .26)
    T4.merlons(S, (-1.30, .56), (-.42, .56), t + .01, w=.15, h=.18, t=.07); T4.merlons(S, (.42, .56), (.96, .56), t + .01, w=.15, h=.18, t=.07); T4.merlons(S, (1.32, .96), (1.32, 1.36), t + .01, w=.15, h=.18, t=.07); T4.chhatri(S, 1.13, .76, t + .01, .18, .46, .28);
    # the gate in the middle
    gx, gy, gt = .38, .50, G + .62; S.wall(0, gy + .44, gx, .44, F, gt, RED); g = T4.P4('S', 0, gy); T4.arch(S, g, 0, F, .46, 1.00, .66, 1.22, .08, 'dark', RED, MARB, 7); [T4.panel(S, g, u, F + 1.36, .17, .15, o=.005, fill=RED) for u in (-.22, 0, .22)]; T4.panel(S, T4.P4('E', gx, gy + .30), 0, gt - .22, .20, .24, fill=RED)
    q = T4.chhajja(S, 0, gy + .44, gx, .44, gt + .04, .14, .06, br=.24, bh=.14); S.add(0, gy + .44, q - .03, 2 * gx, .88, .08, MARB); T4.bangla(S, 0, gy + .44, q, gx + .10, .52, .36, 'x', MARB, .26, 3, .055, RED, .15); T4.steps(S, T4.P4('S', 0, .52), 0, .0, .56, F, 3, .075, cheek=0); [T3.curtain(e * .14, gy - .03, F + .92, .18, .60) for e in (-1, 1)]
    # arcade at the side
    T4.mplinth(S, -1.06, -.32, .30, .82, .02, F, niche=0); S.wall(-1.27, -.30, .09, .80, F, G, RED); box(.03, 1.40, .84, (-1.165, -.30, F + .43), T4.DARK()); T4.arcade(S, (-.82, -1.08), (-.82, .50), 3, F, G, RED, MARB, .042, .10, 5, spring=.58); T4.arcade(S, (-1.22, -1.08), (-.82, -1.08), 1, F, G, RED, MARB, .038, .10, 5, (True, False), spring=.58)
    k = T4.chhajja(S, -1.06, -.30, .30, .82, G + .08, .16, .08, br=.26, bh=.18); S.course(-1.06, -.30, .30, .82, [(0, G), (0, G + .08)], RED, .3); T3.flat(S, -1.36, -.76, -1.12, .52, k, ROSE, .26); T4.merlons(S, (-.80, -.70), (-.80, .40), k + .01, w=.15, h=.18, t=.07); T4.chhatri(S, -1.05, -.88, k + .01, .20, .46, .30)
    # wares on marble counters under the arches
    b = F + .235; [(S.add(u, .76, F + .11, .40, .22, .20, RED), S.add(u, .75, F + .22, .44, .28, .035, MARB)) for u in (-.62, .63, 1.09)]; rolls(-.80, .75, -.44, .75, b, 4, 2, L=.22); spices(.50, .75, .76, .75, 2, b, .085, 0); [vessel(1.0 + .17 * u, .75, b, .85) for u in range(2)]; vessel(1.08, .76, b + .15, .75)
    [(S.add(-.98, v, F + .11, .20, .38, .20, RED), S.add(-.97, v, F + .22, .26, .42, .035, MARB)) for v in (-.82, -.29, .24)]; spices(-.96, -.92, -.96, -.72, 2, b, .078, 1); [folded(-.97, -.38 + .19 * u, b, 5, .16, .17, u * 3) for u in range(2)]; [fruit(-.96, .15 + .19 * u, b, .085, c, .06) for u, c in enumerate(('#e9a21d', '#c5321f'))]
    # striped awnings
    y = G - .12; shade([(.46, .48, y), (1.30, .48, y)], [(.46, .04, .84), (1.30, .04, .84)], 8, poles=(True, False)); shade([(-.68, -1.02, y), (-.68, .10, y)], [(-.24, -1.02, .86), (-.24, .10, .86)], 9, ('#e2a02a', CREAM), poles=(True, False))
    # carpets round a small fountain, the money-changer under his sunshade
    T4.basin(S, .34, -.40, .26, 0, .045, .13, .30, seg=8); rug(.88, .14, .74, .30, 0, '#2a6a74'); fruit(.62, .16, .05, .11, '#e9a21d', .07); fruit(.88, .12, .05, .11, '#79a63a', .07); fruit(1.13, .16, .05, .11, '#c5321f', .07)
    rug(-.46, -.46, .34, .92, 0, '#9b2c22'); brassware(-.44, -.72, .05, .82); spices(-.46, -.34, -.46, -.08, 2, .05, .10, 3); sunshade(.98, -.86, 1.04, .46); changer(.98, -.94, 6, .05); rug(.14, -1.10, .72, .40, 0, '#8e2a35'); folded(-.08, -1.08, .05, 6, .20, .18, 2); folded(.14, -1.12, .05, 4, .20, .18, 5); rolls(.26, -1.10, .46, -1.10, .05, 2, 2, L=.30, k0=3)
    scales(1.22, -.36, .94, .26, 0, .05); D.pot(1.30, -1.32, .75, '#2f8a90'); spices(-.98, -1.27, -.38, -1.27, 4, .05, .115, 0); T4.hanging(1.42, .84, G - .10, .18, .46, 'E'); M.banner(-1.33, -1.34, 1.78, .40, .74); S.done()


THINGS = {'market': dict(fn=market, size=3, up=190, side=130, colours=96), 'market_a2': dict(fn=market_a2, size=3, up=230, side=140, colours=104), 'market_a3': dict(fn=market_a3, size=3, up=240, side=150, colours=104), 'market_a4': dict(fn=market_a4, size=3, up=230, side=150, colours=112)}
if __name__ == '__main__':
    run(THINGS); T4.calm(os.path.join(OUT, WHAT + ('_fall.png' if os.environ.get('FALL') else '.png')))
