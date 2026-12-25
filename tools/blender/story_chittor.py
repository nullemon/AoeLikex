"""Chittor, 23 October 1567 to 23 February 1568: the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md.
Built like story_haldighati.py, from which the hills, tents, trees and flags come. The two great towers of the fort and all temples are left out: they are places of worship or stand beside them."""
from story_haldighati import *

ROCK = [('#4a3a34', '#c9ae8c', '#8f7660'), ('#4d3b30', '#d6bb92', '#9c8062'), ('#43383a', '#b79f8c', '#80695c')]      # grey-brown rock with thin dry wood on the slopes
STONE = ('#e0c796', '#a88a5a', '#5e452a')
WOODS = ('#24401f', '#5f8040', '#a9ad58')


def shaded(c, x, w): return lambda X, Y, d: lin(c) * (.70 + .40 * smooth((x + w * .4 - X) / (w * .9)))[..., None]


def rampart(b, f, x0, x1, h, z, merlon=.16, cols=STONE, towers=(), courses=3, line=.010, foot=.35):
    """A wall along the line f (on the board), with rounded merlons, a string course and round bastions."""
    n = max(4, int((x1 - x0) / .10)); xs = np.linspace(x0, x1, n); st, mid, dk = cols; b.form([(x, f(x) + h * foot) for x in xs] + [(x, f(x) - h) for x in xs[::-1]], lambda X, Y, d: lin(st) * (.80 + .16 * np.sin(X * 1.7 + 1))[..., None], .08, .03, z, line=line)
    for k in range(1, courses + 1): b.cut([(x, f(x) - h * k / (courses + 1)) for x in xs], .012, .012, dk)
    if courses > 5:      # seen from near: the joints between the blocks, and blocks of a slightly different colour
        g = random.Random(courses); hh = h / (courses + 1)
        for k in range(courses + 1):
            x = x0 + g.uniform(0, hh)
            while x < x1 - hh * .8:
                w = hh * g.uniform(1.3, 2.4); xe = min(x + w, x1 - .02); y = f(x) - hh * k
                if g.random() < .45: q = lin(st) * g.uniform(.72, 1.12); b.form([(x + .03, y - .03), (x + .03, y - hh + .03), (xe - .03, y - hh + .03), (xe - .03, y - .03)], lambda X, Y, d, q=q: np.broadcast_to(q, (*np.shape(X), 3)), .03, .03, z + .06, line=0)
                b.cut([(xe, y - .02), (xe, y - hh + .02)], .012, .012, dk, sub=0); x = xe
    b.cord([(x, f(x) - h * .97) for x in xs], h * (.10 if courses < 6 else .045), mid, .05, z=z + .05, sub=0, line=line)
    def teeth(a, c, top, zz):
        m = max(2, int((c - a) / merlon)); w = (c - a) / m; t = w * .92
        for q in range(m):
            x = a + w * (q + .5); y = top(x); b.form([(x - w * .43, y + t * .1), (x - w * .43, y - t * .48), (x - w * .34, y - t * .78), (x - w * .14, y - t * .96), (x, y - t * 1.04), (x + w * .14, y - t * .96), (x + w * .34, y - t * .78), (x + w * .43, y - t * .48), (x + w * .43, y + t * .1)], st, .05, .03, zz, line=line * .8)
    teeth(x0, x1, lambda x: f(x) - h, z + .02)
    for x, w, k in towers:
        y = f(x); b.form([(x - w * .56, y + h * .45), (x - w * .48, y - h * k), (x + w * .48, y - h * k), (x + w * .56, y + h * .45)], shaded(st, x, w), .16, w * .45, z + .10, line=line); b.cord([(x - w * .50, y - h * k * .92), (x + w * .50, y - h * k * .92)], h * (.09 if courses < 6 else .045), mid, .05, z=z + .24, sub=0, line=line)
        for q in range(1, courses + 1): b.cut([(x - w * .5, y - h * k * q / (courses + 1)), (x + w * .5, y - h * k * q / (courses + 1))], .012, .012, dk)
        teeth(x - w * .50, x + w * .50, lambda _: y - h * k, z + .18)


def gate(b, x, y, w, h, z, cols=STONE):
    """A fort gate of that time: a pointed arch, wooden doors with iron spikes."""
    st, mid, dk = cols; b.form([(x - w * .5, y), (x - w * .5, y - h), (x + w * .5, y - h), (x + w * .5, y)], st, .10, .03, z + .10, line=.012)
    arch = lambda k: [(x - w * .26 * k, y), (x - w * .26 * k, y - h * .42), (x - w * .18 * k, y - h * (.42 + .20 * k)), (x, y - h * (.42 + .32 * k)), (x + w * .18 * k, y - h * (.42 + .20 * k)), (x + w * .26 * k, y - h * .42), (x + w * .26 * k, y)]
    b.form(arch(1.25), mid, .04, .03, z + .20, line=.010); b.form(arch(1.), '#4a2a16', .0, .03, z + .21, line=.010); b.cut([(x, y), (x, y - h * .70)], .014, .02, '#1c0f08', sub=0)
    for i in (-.16, -.07, .07, .16):
        for j in (.10, .24, .38): b.blob(x + w * i, y - h * j, w * .020, '#8f8a80', .03, z=z + .24, line=.004)


def halls(b, x, y, k, z, seed=1, cols=('#d8bd8c', '#e6d0a2', '#c4a676')):
    """The palace of Rana Kumbha, seen from far: blocks of storeys, flat roofs with a parapet, a low open gallery on the higher ones; no domes, which would be read as a temple or a tomb. Its outline in 1567 is not known; this is ours."""
    for q, (u, w, h) in enumerate(((-.62, .50, .52), (.10, .62, .78), (.66, .44, .46), (-.22, .40, .60))):
        X = x + u * k; ww = w * k; hh = h * k; b.form([(X - ww / 2, y), (X - ww / 2, y - hh), (X + ww / 2, y - hh), (X + ww / 2, y)], shaded(cols[q % 3], X, ww), .06, .03, z + .02 * q, line=.008)
        for i in range(3): xx = X + (i - 1) * ww * .28; b.form([(xx - ww * .06, y - hh * .52), (xx - ww * .06, y - hh * .70), (xx, y - hh * .78), (xx + ww * .06, y - hh * .70), (xx + ww * .06, y - hh * .52)], '#3a2418', 0, .02, z + .08 + .02 * q, line=0)
        flat = lambda x0, x1, ya, yb, c, zz: b.form([(x0, ya), (x0, yb), (x1, yb), (x1, ya)], c, .06, .02, zz, line=.007)
        if q in (1, 3):      # the gallery: a flat roof on short pillars
            g0, g1, gy = X - ww * .30, X + ww * .30, y - hh - ww * .30; flat(g0, g1, y - hh, gy, '#3a2418', z + .03); [flat(xx - ww * .025, xx + ww * .025, y - hh, gy, cols[1], z + .08) for xx in np.linspace(g0 + ww * .03, g1 - ww * .03, 4)]; flat(g0 - ww * .07, g1 + ww * .07, gy + ww * .03, gy - ww * .06, cols[1], z + .10)
        flat(X - ww * .54, X + ww * .54, y - hh + ww * .02, y - hh - ww * .09, cols[(q + 1) % 3], z + .12); [b.cut([(X + ww * u, y - hh - ww * .07), (X + ww * u, y - hh)], .010, .012, '#5e452a', sub=0) for u in np.linspace(-.44, .44, 9)]


def hill(b, z, name, base, seed, cols=ROCK, scrub=.30, woods=WOODS):
    """The long hill as it is measured, with the wood on its slope. Gives back its crest line on the board."""
    f = crest(z, horizon(name, base), 0.); b.crag(f, b.x0, b.x1, (base + .55) * (1 + z / D), .40, cols, seed, thick=.10, step=.03, scrub=(scrub, woods)); return f


def carved_smoke(b, x, y, h, w, z, c=('#cfc3b4', '#6f6a70'), seed=1):
    """A thin plume of smoke: three bands side by side that rise, widen and bend with the wind, each ending in a curl, as the painters of Mewar draw it."""
    for q in range(3):
        n = 26; T = np.linspace(0, 1, n); H = h * (1 - .20 * q); cx = lambda t: x + w * (.75 * t ** 1.6 + .26 * math.sin(t * 7.5 + seed + q * .35) * (.3 + t) + (q - 1) * .24 * t); wd = lambda t: w * (.10 + .15 * t); L, R_ = [(cx(t) - wd(t), y - H * t) for t in T], [(cx(t) + wd(t), y - H * t) for t in T]
        b.form(L + R_[::-1], lambda X, Y, d: lin(c[1]) * (.75 + .25 * smooth((Y - y + H) / H))[..., None] + (lin(c[0]) - lin(c[1])) * smooth((y - Y) / H)[..., None], .05, w * .12, z + .03 * q, line=.010); b.cut([(cx(t), y - H * t) for t in T[3:-2]], .010, .010, c[1], sub=0)
        r = w * .27; X, Y = cx(1) + w * .12, y - H - r * .45; b.blob(X, Y, r, c[0], .06, z=z + .03 * q + .05, line=.010); b.cut([(X + r * .80 * (1 - k / 26) * math.cos(-k * .42 + 2.6), Y + r * .80 * (1 - k / 26) * math.sin(-k * .42 + 2.6)) for k in range(25)], .014, .014, c[1], sub=0)


def walker(kind, anim, x, y, k, gear=None, team='#a5241a', flip=False, i0=0, z_=0., load=None, **q):
    """Somebody on foot, in one of the movements of the game."""
    def make(frame, z):
        import story_figures as F, story_box as B
        if load: q['also'] = lambda J: F.loaded(J, load)
        if anim == 'build': q['also'] = F.no_peg
        X, Y = app(x, y, z); return B.place(F.afoot(kind, anim, i0 + frame, gear, team, **q), X, Y, z + z_, k * (1 + z / D), flip)
    return make


# ------------------------------------------------------------------ 1. The long hill, seen from the camp in the east, in the cool season
def c1_hill(res):
    z = 8.6; b = full(z, res, 3, -3.6, 3.0); s = 1 + z / D; f = crest(z, horizon('chittor_1', 1.02), 0.)
    X = 1.30 * s; halls(b, X, f(X) + .02, .85 * s, .0, 2)
    for k, x in enumerate((-5.9, -4.6, -3.3, -2.1, -.9, 2.6, 3.5, 4.4)): X = x * s; b.tree(X, f(X) + .05, .46 * s, .20 * s, WOODS, 'round', seed=k, z=.0)
    hill(b, z, 'chittor_1', 1.02, 5); rampart(b, lambda x: f(x) + .05 * s, -7.9 * s, 4.95 * s, .30 * s, .34, .15 * s, towers=[(x * s, .34 * s, 1.35) for x in (-6.9, -5.3, -3.7, -2.1, 1.7, 3.2, 4.7)])
    gate(b, 0, f(0) + .16 * s, .72 * s, .62 * s, .42)
    for q in (-.46, .46): b.form([(q * s - .17 * s, f(0) + .20 * s), (q * s - .15 * s, f(0) - .52 * s), (q * s + .15 * s, f(0) - .52 * s), (q * s + .17 * s, f(0) + .20 * s)], shaded(STONE[0], q * s, .3 * s), .14, .12, .50, line=.010)
    b.cord([(0, f(0) + .20 * s), (.35 * s, f(0) + .62 * s), (-.25 * s, f(0) + 1.05 * s), (.5 * s, 1.0 * s)], .10 * s, '#dcc190', .03, z=.52, line=.008); return b      # the path down from Suraj Pol


def c1_plain(res):
    z = 7.; b = ground(res, z, bumps(.98), ('#b9a04a', '#dfd08c', '#7d6a2c'), 7, 60, 8, y0=-2.0); s = 1 + z / D
    T = [(-6.3, 1.18, .74, .60, '#2c5c8c', '#e9dfc4', None), (-5.2, 1.12, .6, .48, '#a8301c', '#ecdcb4', None), (-4.1, 1.20, .78, .62, '#2f7050', '#ecdcb4', '#2f7a4a'), (3.4, 1.16, .66, .54, '#2f7050', '#ecdcb4', None), (4.5, 1.24, 1.05, .86, '#a8301c', '#f0d9a0', '#2f7a4a'), (5.8, 1.18, .78, .62, '#2c5c8c', '#e9dfc4', '#2f7a4a'), (6.8, 1.10, .62, .5, '#c07a22', '#efe3c4', None), (-7.2, 1.10, .6, .5, '#c07a22', '#efe3c4', None)]
    for k, (x, y, w, h, c1, c2, f) in enumerate(T): X, Y = app(x, y, z); tent(b, X, Y, w * s, h * s, c1, c2, .12 + .03 * k, f)
    for k, (x, y, h, r) in enumerate([(-2.9, 1.42, .92, .34), (2.35, 1.40, .8, .30)]): X, Y = app(x, y, z); b.tree(X, Y, h * s, r * s, LEAVES, 'mango' if k else 'round', seed=k, z=.40)
    return b


def c1_side(res):      # two old trees frame the view
    z = 3.8; b = full(z, res, 9, -4.7, 3.4); s = 1 + z / D
    for x, y, h, r, k in ((-7.0, 2.15, 4.3, 1.45, 1), (7.2, 2.10, 3.7, 1.25, 2)): X, Y = app(x, y, z); b.tree(X, Y, h * s, r * s, LEAVES, 'mango', seed=k, z=.10)
    return b


def c1_ground(res): return ground(res, 2.9, bumps(1.95, (-6, .20, 2), (6, .15, 2)), ('#c79c46', '#ead090', '#80602a'), 11, 60, 22)


def c1_front(res):
    b = ground(res, .5, bumps(3.60, (-7, .45, 2), (7, .35, 2)), ('#9a7430', '#cfa956', '#5e4218'), 23, 40, 20); [b.grass(x, 3.80, .5, 11, ('#3b4a1e', '#b0a452'), .3, .55, int(x * 7)) for x in (-6.6, -5.0, -3.1, 3.6, 5.2, 6.7)]; return b


# ------------------------------------------------------------------ 2. The covered way: earth walls, a strong roof, and the work inside it, cut open for the eye
FLOOR = lambda x: 3.10 - .115 * (x + 7.2)      # the floor of the covered way climbs to the right, towards the wall


def c2_hill(res):
    z = 8.8; b = full(z, res, 13, -3.8, 3.2); s = 1 + z / D; f = crest(z, lambda x: 1.0 - 2.4 * float(smooth((x + 7.5) / 9.5)) - .12 * math.sin(x * 1.3), 0.); b.crag(f, b.x0, b.x1, 2.4 * s, .46, ROCK, 17, thick=.10, step=.03, scrub=(.30, WOODS))
    rampart(b, lambda x: f(x) + .10 * s, -2.6 * s, 3.2 * s, .52 * s, .40, .22 * s, towers=[(x * s, .52 * s, 1.35) for x in (-1.9, .3, 2.2)]); return b


def c2_wall(res):      # the great wall close by on the right, with a gap that has been closed again
    z = 6.; b = full(z, res, 14, -4.6, 3.4); s = 1 + z / D; b.crag(crest(z, lambda x: 1.35 - .5 * float(smooth((x - 1.5) / 3)) + 1.3 * float(smooth((2.2 - x) / 1.2)), .03), 1.6 * s, b.x1, 3.3 * s, .50, ROCK, 19, thick=.14, step=.04, scrub=(.18, WOODS))
    rampart(b, lambda x: 1.10 * s, 2.7 * s, b.x1 - .02, 2.35 * s, .55, .56 * s, towers=[(3.35 * s, 1.25 * s, 1.12)], courses=9, line=.014); g = random.Random(4)
    for r in range(8):      # rough stones in the gap
        for q in range(4): w = .36 * s; x = (5.35 + .40 * q + .2 * (r % 2) + g.uniform(-.03, .03)) * s; y = (1.02 - .27 * r) * s; b.form([(x - w * .5, y), (x - w * .46, y - .24 * s), (x + w * .44, y - .25 * s), (x + w * .5, y - .01)], g.choice(('#b8a58a', '#cdb890', '#9c8a74', '#d9c8a4')), .10, .05, .70, line=.014)
    return b


def c2_way(res):
    z = 3.4; s = 1 + z / D; b = Board(-8.2 * s, -2.9, 5.2 * s, 4.7, res, 15); F_ = lambda x: FLOOR(x / s) * s; x0, x1 = b.x0 + .02, 4.35 * s; xs = np.linspace(x0, x1, 60); H = 2.62 * s; g = random.Random(3)
    b.form([(x, F_(x) + .05) for x in xs] + [(x, F_(x) - H) for x in xs[::-1]], lambda X, Y, d: lin('#9a6a3e') * (.55 + .5 * smooth((Y - F_(X) + H) / H))[..., None], .02, .05, 0, line=.010)      # the far wall, of beaten earth
    for k in range(9): x = x0 + (x1 - x0) * (k + .5) / 9; b.form([(x - .10, F_(x) - H * .52), (x - .10, F_(x) - H * .66), (x + .10, F_(x) - H * .68), (x + .10, F_(x) - H * .54)], '#f0cf86', .0, .02, .04, line=.012)      # openings to shoot from
    for k in range(10): x = x0 + (x1 - x0) * k / 9; b.cord([(x, F_(x) + .1), (x + .02, F_(x) - H)], .17, '#8a5a30', .10, z=.10, sub=0)      # posts
    b.form([(x, F_(x) - H * .98) for x in xs] + [(x, F_(x) - H * 1.30) for x in xs[::-1]], '#9c7440', .10, .10, .22, line=.012)      # the roof: beams, bundles of brushwood, earth on top
    for k in range(120): x = g.uniform(x0 + .3, x1 - .3); y = F_(x) - H * g.uniform(1.06, 1.26); b.cord([(x - .28, y + .03), (x + .28, y - .035)], .045, g.choice(('#7a5226', '#b08a4a', '#8f6a34', '#6a6a34')), .04, z=.30, sub=0, line=.006)
    b.form([(x, F_(x) - H * 1.24) for x in xs] + [(x, F_(x) - H * 1.36 - .05 * math.sin(x * 5) - .03 * math.sin(x * 11)) for x in xs[::-1]], '#c9a25a', .12, .10, .34, line=.014)
    for k in range(46): x = x0 + (x1 - x0) * (k + .5) / 46; b.blob(x, F_(x) - H * 1.01, .095, ('#c08a4c', '#a8733a')[k % 2], .08, z=.36, line=.014); b.cut([(x + .05 * math.cos(a), F_(x) - H * 1.01 + .05 * math.sin(a)) for a in np.linspace(0, 6.28, 14)], .010, .01, '#5e3a1c', sub=0)
    for k in range(22): x = g.uniform(x0, x1 - .2); b.grass(x, F_(x) - H * 1.35, g.uniform(.12, .24), 7, ('#5b4a1a', '#c9ad5a'), None, .6, k)
    return b


def c2_ground(res):
    z = 1.8; s = 1 + z / D; b = full(z, res, 16, .2, 4.7); top = lambda x: (FLOOR(x / s) - .02) * s; xs = np.linspace(b.x0 + .02, b.x1 - .02, 90); g = random.Random(8)
    for k in range(6): b.form([(x, top(x) + (.34 * k + .05 * k * k) * s + .04 * math.sin(x * 2 + k * 2)) for x in xs] + [(b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], lambda X, Y, d, k=k: (lin('#dcb873') * (1 - smooth(d / .5))[..., None] + lin('#a8763a') * smooth(d / .5)[..., None]) * (1 - .08 * k), .10, .2, .06 * k, line=.012, edge='#4a2a12')
    for k in range(30): x = g.uniform(b.x0 + .2, b.x1 - .2); b.grass(x, min(top(x) + g.uniform(.4, 2.6), 4.5), g.uniform(.2, .4), 8, ('#5b4a1a', '#d9bd62') if k % 3 else ('#33491d', '#8b9a45'), None, .6, k)
    for k in range(26): x = g.uniform(b.x0 + .2, b.x1 - .2); r = g.uniform(.07, .17); y = top(x) + g.uniform(.25, 2.4); b.form([(x - r, y), (x - r * .7, y - r * .8), (x + r * .2, y - r), (x + r, y - r * .4), (x + r * .9, y)], g.choice(('#cdb48a', '#a08a6c', '#b99c70')), r * .7, r * .4, line=.012)
    return b


# ------------------------------------------------------------------ 3. The night of 22 February. The next day was the feast of Holi, so the moon was nearly full.
def c3_sky(res):
    b = sky(res, high='#0a1230', mid='#1b2c5a', low='#4a5684', clouds=()); z = 10.5; s = 1 + z / D; g = random.Random(6); X, Y = app(-4.6, -2.45, z); [b.blob(X, Y, r * s, c, .05, z=.05 + .02 * k, line=.010, gold=q) for k, (r, c, q) in enumerate(((.52, '#6d7596', 0), (.44, '#f0e8cc', .2)))]
    for u, v, r in ((-.10, -.08, .09), (.14, .06, .07), (-.04, .18, .06)): b.blob(X + u * s, Y + v * s, r * s, '#d6ccb0', .02, z=.10, line=0)
    for k in range(60):
        x, y = app(g.uniform(-7.9, 7.9), g.uniform(-4.1, -.6), z); r = g.choice((.035, .05, .07)) * s
        if math.hypot(x - X, y - Y) > .8 * s: b.form([(x + (r if q % 2 == 0 else r * .3) * math.cos(q * math.pi / 4), y + (r if q % 2 == 0 else r * .3) * math.sin(q * math.pi / 4)) for q in range(8)], '#f0dca0', .03, .02, .05, line=.004, gold=.4)
    return b


NSTONE = ('#b39b86', '#7c6a62', '#2c2230')
GAP = (-1.55, 1.75)


def c3_back(res):      # the fort behind the wall
    z = 7.6; b = full(z, res, 21, -3.4, 2.6); s = 1 + z / D; halls(b, 4.6 * s, .9 * s, 2.3 * s, .0, 3, ('#4a4a6c', '#565678', '#40405f'))
    for k, (x, h, r) in enumerate(((1.6, 1.9, .62), (6.9, 2.1, .7), (-1.4, 1.5, .5))): b.tree(x * s, .95 * s, h * s, r * s, ('#0a1a22', '#1d3b3c', '#3b5c50'), 'mango', seed=k, z=.2)
    return b


def c3_wall(res):
    z = 4.8; b = full(z, res, 22, -2.8, 4.7); s = 1 + z / D; g = random.Random(12); base = lambda x: 2.1 * s
    for a, c, t in ((b.x0 + .02, GAP[0] * s, -5.6), (GAP[1] * s, b.x1 - .02, 6.3)): rampart(b, base, a, c, 2.75 * s, .05, .60 * s, NSTONE, [(t * s, 1.5 * s, 1.10)], 10, .014)
    for r in range(9):      # the broken edges, and the new courses of rough stone rising between them
        y = (2.35 - .29 * r) * s
        for q in range(14):
            x = (GAP[0] - .55 + .32 * q + .16 * (r % 2)) * s; u = x / s; inside = GAP[0] + .1 < u < GAP[1] - .1; ragged = .25 + .10 * ((r * 7) % 3)
            if inside and r > 4 - (u > .4): continue
            if not inside and (u < GAP[0] - ragged or u > GAP[1] + ragged): continue
            w = .33 * s; e = lambda: g.uniform(-.025, .025) * s; b.form([(x - w / 2 + e(), y + e()), (x - w / 2 + e(), y - .27 * s + e()), (x + w / 2 + e(), y - .27 * s + e()), (x + w / 2 + e(), y + e())], g.choice(('#c2a88c', '#a58d78', '#d3bb98', '#8d786a') if inside else ('#8d786a', '#a58d78')), .12, .06, .22, line=.016)
    return b


def c3_ground(res):
    z = 3.; b = ground(res, z, bumps(2.02, (0, .30, 2.6)), ('#5a4a52', '#a08a72', '#2c2230'), 25, 24, 0, y0=-1); s = 1 + z / D; g = random.Random(15)
    for k in range(46): x = g.gauss(.1, 1.9) * s; y = (2.35 + abs(g.gauss(0, .35))) * s; r = g.uniform(.09, .24) * s; b.form([(x - r, y), (x - r * .8, y - r * .8), (x + r * .1, y - r * 1.05), (x + r * .9, y - r * .55), (x + r, y)], g.choice(('#b89e84', '#94806e', '#cdb392')), r * .7, r * .4, .3, line=.014)
    return b


def c3_trench(res):      # in front, in the dark: the head of the covered way, baskets of earth
    z = .8; b = full(z, res, 26, .6, 4.7); s = 1 + z / D; dark = [tuple(np.array(lin(c)) * k for c, k in zip(q, (.8, .42, .42))) for q in ROCK]; b.crag(crest(z, bumps(3.75, (7.6, .5, 2.2), (2.4, .10, 1.)), .05, 2.2), b.x0, b.x1, 4.68 * s, .50, dark, 41, thick=.16, step=.05, scrub=(.14, ('#10181c', '#2c3a34', '#4d5c48')))
    for k, x in enumerate((-5.75, -5.05, -4.35, -3.65, -2.95)): X = x * s; y = 4.10 * s; w, h = .34 * s, (.92 - .10 * (k == 2)) * s; b.form([(X - w * .85, y), (X - w, y - h), (X + w, y - h), (X + w * .85, y)], shaded('#6a4c34', X, w * 2), .16, w * .8, .32, line=.014); [b.cut([(X - w * .95, y - h * q), (X + w * .95, y - h * (q - .02))], .022, .02, '#24161a', sub=0) for q in (.16, .34, .52, .70, .88)]; b.blob(X, y - h, w * .95, '#6b563f', .10, w * .4, z=.40, line=.012)
    return b


# ------------------------------------------------------------------ 4. The hill seen from the west, beyond the Gambhiri. One looks east, so the red sky is a sunrise: the first morning after the fall
def c4_hill(res):
    z = 8.6; b = full(z, res, 33, -3.8, 3.0); s = 1 + z / D; f = crest(z, horizon('chittor_4', .98), 0.)
    for x, w, h, k in ((2.5, .72, 2.0, 3), (-2.4, .55, 1.25, 11)): carved_smoke(b, x * s, f(x * s) + .1, h * s, w * s, .0, ('#a58890', '#3e2f42'), k)
    halls(b, -.55 * s, f(-.55 * s) + .02, .95 * s, .05, 2, ('#a07a6c', '#b48c78', '#8c6a64')); cols = [('#2a2038', '#9a7480', '#604a62'), ('#2c2238', '#a87e80', '#6c5062')]
    hill(b, z, 'chittor_4', .98, 8, cols, .26, ('#1c2830', '#465a50', '#7c7c5c')); st = ('#c89a84', '#8c6a68', '#40283a'); rampart(b, lambda x: f(x) + .05 * s, -4.75 * s, 7.9 * s, .30 * s, .34, .15 * s, st, [(x * s, .34 * s, 1.35) for x in (-4.4, -3.1, -1.7, .9, 2.4, 3.9, 5.4, 6.8)])
    y0 = lambda x: f(x * s) + .34 * s      # the road with its bends; the gate at its upper end is Ram Pol
    b.cord([(-.35 * s, y0(-.35)), (-1.5 * s, y0(-1.5) + .30 * s), (.3 * s, y0(.3) + .85 * s), (-1.2 * s, y0(-1.2) + 1.35 * s), (-.2 * s, 1.25 * s)], .10 * s, '#d9a98a', .03, z=.52, line=.008); gate(b, -.35 * s, f(-.35 * s) + .16 * s, .52 * s, .50 * s, .42, st); return b


def c4_plain(res):
    z = 6.6; b = ground(res, z, bumps(.98), ('#8a6a44', '#c79a64', '#4c3226'), 27, 60, 8, y0=-2.2); s = 1 + z / D; river(b, z, [(-8.3, 1.52, .13), (-4.5, 1.58, .14), (-1.5, 1.50, .13), (1.5, 1.60, .15), (4.5, 1.72, .17), (8.3, 1.80, .18)], ('#3f5470', '#d8b48c'))
    for k, (x, y, h, r) in enumerate([(-6.2, 1.30, 1.3, .46), (-5.1, 1.22, .9, .32), (5.9, 1.28, 1.25, .44), (3.9, 1.22, .8, .30)]): X, Y = app(x, y, z); b.tree(X, Y, h * s, r * s, ('#141f1e', '#3a5236', '#8c7c44'), 'mango' if k % 2 else 'round', seed=k, z=.30)
    return b


def c4_ground(res): return ground(res, 2.9, bumps(2.15, (-6, .25, 2), (6, .25, 2)), ('#8a5c34', '#cf9658', '#4a2c1c'), 31, 60, 18)


def c4_front(res):
    b = full(.5, res, 34, .2, 4.7); dark = [tuple(np.array(lin(c)) * k for c, k in zip(q, (.6, .42, .40))) for q in ROCK]; b.crag(crest(.5, bumps(3.80, (-7.6, 1.3, 1.5), (7.7, 1.0, 1.4)), .05, 2.2), b.x0, b.x1, 4.65, .58, dark, 43, thick=.16, step=.05, scrub=(.20, ('#1a2018', '#4a5230', '#86794a'))); return b


COOL = dict(high='#2a6a9c', mid='#9cc4c4', low='#f4e2b4'); WHITE_DAY = dict(high='#3a7aa4', mid='#b4cfc4', low='#f3e0b0'); DAWN = dict(high='#3a2348', mid='#b8523c', low='#f6b45c')
CLIMB = [.10, -.0115]
SCENES = {
    'chittor_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **COOL, sun=(-4.2, -2.55, .40), clouds=((4.6, -2.6, 2.4, .46, 6), (.4, -2.95, 1.9, .36, 5)))), ('hill', 8.6, c1_hill), ('plain', 7., c1_plain), ('side', 3.8, c1_side), ('ground', 2.9, c1_ground), ('front', .5, c1_front)],
        actors=[('akbar', 2.4, rider('rajput', 'akbar', -4.35, 2.72, 1.42, '#2f6a4c', anim='walk', i=2, n=8, horse_='#e8e0d0', also=lambda M: (sword(-45)(M), under_umbrella(M)))), ('gun', 1.9, person('gun_team', .85, 3.26, 1.62))],
        frames=dict(gun=8, akbar=8), move=dict(gun=dict(fps=6, go=[.05, 0]), akbar=dict(fps=7, go=[.04, 0])),
        cam=[[0, .6, -.10, 0], [.55, 0, -.05, .4], [1, -.6, 0, .8]], dust=dict(n=40, y=[-1, 3.2], z=[1, 8], go=[.08, -.03], r=.018, a=.5, c='#fff0c4')),
    'chittor_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **WHITE_DAY, clouds=((-4.4, -2.6, 2.8, .5, 7), (-.4, -3.0, 1.9, .36, 5)))), ('hill', 8.8, c2_hill), ('wall', 6., c2_wall), ('way', 3.4, c2_way), ('ground', 1.8, c2_ground)],
        actors=[('guards', 6.05, group(walker('matchlockman', 'guard', 4.55, -1.12, 1.35, team='#d98a1e', flip=True), walker('archer', 'idle', 6.25, -1.16, 1.35, 'bhil', flip=True))), ('haul1', 2.9, walker('villager', 'haul', -5.7, 2.90, 1.80, load='stone')), ('haul2', 2.9, walker('villager', 'haul', -3.15, 2.61, 1.80, 'mason', i0=3, load='stone')), ('haul3', 2.9, walker('villagerw', 'haul', -.60, 2.32, 1.76, i0=5, load='stone')), ('mason', 2.7, walker('villager', 'attack', 2.05, 2.02, 1.80, 'mason', item='pick'))],
        frames=dict(haul1=8, haul2=8, haul3=8, mason=11), move=dict(haul1=dict(fps=8, go=CLIMB), haul2=dict(fps=8, phase=.3, go=CLIMB), haul3=dict(fps=8, phase=.6, go=CLIMB), mason=dict(fps=9)),
        cam=[[0, -.75, 0, 0], [.6, .1, 0, .5], [1, .7, -.05, .7]], dust=dict(n=60, y=[-.5, 3.2], z=[1, 5], go=[.05, -.05], r=.022, a=.55, c='#ffe6b0')),
    'chittor_3': dict(
        boards=[('sky', 10.5, c3_sky), ('back', 7.6, c3_back), ('wall', 4.8, c3_wall), ('ground', 3., c3_ground), ('trench', .8, c3_trench)],
        actors=[('mason2', 2.9, walker('villager', 'haul', .75, 2.62, 1.72, 'mason', flip=True, load='stone')), ('torch', 2.7, person('torchman', 4.25, 2.78, 1.92, flip=True)), ('mason1', 2.6, walker('villager', 'build', -1.25, 2.84, 1.80, 'mason')), ('jaimal', 2.5, person('jaimal', 2.55, 2.95, 2.12, flip=True)), ('akbar', 1.2, walker('matchlockman', 'guard', -5.05, 4.45, 1.95, 'akbar', '#2f6a4c'))],
        frames=dict(jaimal=2, mason1=6), move=dict(jaimal=dict(fps=.5), mason1=dict(fps=7)), light=dict(key=.20, fill=.50, foot=.22, tint=(.62, .74, 1.), sky=(.30, .40, .95)), torches=[(3.30, -.35, 1.5, 620.)], lamps=[[3.38, -.55, 2.8, 2.6]],
        cam=[[0, .7, 0, 0], [.6, .25, .05, .6], [1, -.45, .1, .5]], dust=dict(n=40, y=[-1, 3], z=[1, 5], go=[.02, -.12], r=.018, a=.8, c='#ffb050')),
    'chittor_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **DAWN, clouds=((-4.8, -2.5, 3.0, .52, 7), (5.0, -2.8, 2.6, .46, 6)))), ('hill', 8.6, c4_hill), ('plain', 6.6, c4_plain), ('ground', 2.9, c4_ground), ('front', .5, c4_front)],
        actors=[('birds', 7.5, person('bird', 4.4, -1.75, .50, flip=True)), ('friend', 2.5, walker('villager', 'walk', -5.15, 3.05, 2.05, 'bearer', flip=True, i0=3)), ('man', 2.3, walker('villager', 'haul', -2.85, 3.15, 2.10, flip=True, load='bundle')), ('woman', 2.1, walker('villagerw', 'idle', -.35, 3.25, 2.10, head=-14))],
        frames=dict(birds=8), move=dict(birds=dict(fps=7, go=[-.16, -.02])),
        cam=[[0, .7, 0, 0], [1, -.6, 0, .9]], dust=dict(n=26, y=[-1, 3.2], z=[2, 7], go=[.05, -.04], r=.022, a=.5, c='#ffbf80')),
}
