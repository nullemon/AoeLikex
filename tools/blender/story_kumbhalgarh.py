"""Kumbhalgarh, October 1577 to 3 April 1578: the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md.
Temples stood inside the fort; none is shown."""
from story_chittor import *

FORT = ('#d9b98a', '#a98558', '#5c4028')
HILLS = [('#24401f', '#7f9a46', '#51722f'), ('#2a451f', '#93a552', '#5d7a35'), ('#33462a', '#a3a45a', '#6c7a3c')]      # after the rains: green that begins to turn


def bastion(b, x, y, w, h, z, cols=FORT):
    """One of the great round bastions, wide at the foot like a pot, for which this wall is known."""
    st, mid, dk = cols; prof = lambda t: .50 + .16 * (1 - t) ** 1.6 + .03 * math.sin(t * math.pi); T = np.linspace(0, 1, 16); b.form([(x - w * prof(t), y - h * t) for t in T] + [(x + w * prof(t), y - h * t) for t in T[::-1]], shaded(st, x, w * 1.2), .20, w * .55, z + .08, line=.014)
    for t in (.16, .32, .48, .64, .80): b.cut([(x + w * prof(t) * u, y - h * t + .05 * w * (1 - u * u)) for u in np.linspace(-.97, .97, 13)], .012, .012, dk, sub=0)
    b.cord([(x + w * .53 * u, y - h * .97 + .05 * w * (1 - u * u)) for u in np.linspace(-1, 1, 11)], h * .055, mid, .05, z=z + .24, sub=0, line=.010); m = 5; t = w * 1.0 / m
    for q in range(m): X = x - w * .5 + t * (q + .5); Y = y - h; b.form([(X - t * .42, Y + t * .1), (X - t * .42, Y - t * .5), (X - t * .28, Y - t * .86), (X, Y - t * 1.05), (X + t * .28, Y - t * .86), (X + t * .42, Y - t * .5), (X + t * .42, Y + t * .1)], st, .05, .03, z + .24, line=.009)


def woods(b, z, f, x0, x1, n, seed, cols=LEAVES, h=(.35, .60), drop=.8, zz=.3):
    """A forest: round crowns one before the other, down a slope."""
    g = random.Random(seed); s = 1 + z / D; q = sorted((g.random() ** 1.3 * drop, g.uniform(x0, x1)) for _ in range(n))
    for k, (d, x) in enumerate(q): r = g.uniform(*h); b.tree(x * s, (f(x) + d) * s, r * s, r * .40 * s, cols, 'round' if k % 3 else 'mango', seed=k + seed, z=zz + .002 * k)


def dry_tree(b, x, y, h, seed, z=.6):
    """A tree in the dry months: a crooked stem, forked branches that show, and thin dusty leaves in uneven tufts."""
    g = random.Random(seed); bark = '#6b4a34'; tips = []
    def limb(x, y, a, L, w, n):
        X, Y = x + L * math.cos(a), y - L * math.sin(a); m = ((x + X) / 2 + g.uniform(-.12, .12) * L, (y + Y) / 2 + g.uniform(-.06, .06) * L); b.cord([(x, y), m, (X, Y)], w, bark, w * .5, .25, z=z, sub=5, line=.009)
        if n == 0: tips.append((X, Y)); return
        for k in range(3 if n > 1 else 2): limb(X, Y, a + g.uniform(.25, .75) * (1, -1, .1)[k] * (1.15 if n > 1 else 1), L * g.uniform(.52, .80), w * .62, n - 1)
    limb(x, y, 1.57 + g.uniform(-.14, .14), h * .40, h * .085, 3)
    for X, Y in tips:
        if g.random() < .22: continue      # some twigs are bare
        r = h * g.uniform(.07, .13)
        for k in range(g.randint(7, 13)): t, u = g.uniform(0, 6.28), g.random() ** .6 * r; q = g.choice((('#4d4a22', '#a39a50'), ('#5c5426', '#bdab5c'), ('#6a5526', '#c9a856'))); b.leaf(X + u * 1.25 * math.cos(t), Y - u * .75 * math.sin(t), g.uniform(-2.6, -.5), h * .085, h * .034, *q, .03, z + .05 + .01 * (k % 3), False)


# ------------------------------------------------------------------ 1. The ridge from the east, a morning after the rains
RIDGE = lambda: horizon('kumbhalgarh_1', 1.75)


def k1_ridge(res):
    z = 8.4; b = full(z, res, 3, -3.6, 3.0); s = 1 + z / D; r = RIDGE(); f = crest(z, r, 0.); halls(b, .55 * s, f(.55 * s) + .04, 1.15 * s, .0, 2, ('#d8b888', '#ecd0a0', '#c4a272')); b.crag(f, b.x0, b.x1, 2.4 * s, .44, HILLS, 5, thick=.10, step=.03, scrub=(.34, WOODS))
    w = lambda x: f(x) + (.32 + .22 * math.sin(x * .9 + 1)) * s; rampart(b, w, -7.9 * s, 7.9 * s, .40 * s, .36, .17 * s, FORT); [bastion(b, x * s, w(x * s) + .14 * s, .36 * s, .72 * s, .40) for x in (-6.9, -5.4, -4.0, -2.5, -1.0, .6, 2.1, 3.6, 5.1, 6.6)]
    return b


def k1_spur(res):      # nearer: a second ridge, and the wall climbs it like a snake
    z = 6.2; b = full(z, res, 6, -3.4, 3.6); s = 1 + z / D; L = lambda x: 1.75 - 2.45 * float(smooth((x - 1.0) / 6.2)) - .10 * math.sin(x * 1.9); f = crest(z, L, 0.); b.crag(f, b.x0, b.x1, 3.2 * s, .52, HILLS, 15, thick=.12, step=.035, scrub=(.30, WOODS))
    w = lambda x: f(x) + .30 * s; rampart(b, w, 1.9 * s, 7.95 * s, .74 * s, .42, .27 * s, FORT, courses=4, line=.012); [bastion(b, x * s, w(x * s) + .22 * s, k * s, 1.75 * k * s, .48) for x, k in ((2.1, .58), (3.75, .68), (5.4, .78), (7.0, .88))]
    woods(b, z, lambda x: L(x) + .85, .4, 7.8, 46, 4, ('#17331c', '#4f7c36', '#a7b050'), (.40, .66), .9, .62); return b


def k1_mist(res):      # morning mist in the valleys, laid in curls as in the paintings
    z = 5.4; b = full(z, res, 7, .3, 3.2); s = 1 + z / D
    for k, (x, y, w, h, n) in enumerate(((-5.6, 1.72, 3.6, .42, 8), (-1.4, 1.92, 4.2, .46, 9), (3.4, 2.02, 4.0, .42, 9), (6.9, 1.86, 2.4, .36, 6))): b.cloud(x * s, y * s, w * s, h * s, n, ('#f6ead2', '#b9bfb4'), .03, seed=k + 3)
    return b


def k1_camp(res):
    z = 4.6; b = ground(res, z, bumps(2.05, (-5.5, .20, 3)), ('#6f8a3c', '#bcb860', '#3c5524'), 8, 50, 6, y0=-.6); s = 1 + z / D; T = [(-6.6, 2.15, .80, .66, '#2c5c8c', '#e9dfc4', None), (-5.5, 2.10, .66, .54, '#c07a22', '#efe3c4', None), (-4.4, 2.18, .86, .70, '#2f7050', '#ecdcb4', '#2f7a4a'), (1.9, 2.30, .70, .56, '#a8301c', '#ecdcb4', None), (3.1, 2.38, .90, .74, '#2f7050', '#f0d9a0', '#2f7a4a'), (4.4, 2.34, .72, .58, '#2c5c8c', '#e9dfc4', None), (5.6, 2.42, .86, .70, '#c07a22', '#efe3c4', None), (6.9, 2.36, .74, .6, '#a8301c', '#ecdcb4', '#2f7a4a')]
    for k, (x, y, w, h, c1, c2, f) in enumerate(T): X, Y = app(x, y, z); tent(b, X, Y, w * s, h * s, c1, c2, .20 + .03 * k, f)
    return b


def k1_ground(res): return ground(res, 2.6, bumps(2.55, (-6, .30, 2.4), (6, .10, 2)), ('#7d8a38', '#cdbf62', '#454f20'), 12, 90, 14)


def k1_front(res):
    b = ground(res, .5, bumps(3.70, (-7, .45, 2), (7, .55, 2)), ('#4f6a2a', '#97a048', '#2a3c18'), 24, 60, 8); [b.grass(x, 3.85, .55, 11, ('#1d3a1c', '#a7a84a'), .3, .55, int(x * 7)) for x in (-7.0, -5.9, -4.6, -3.2, 3.9, 5.0, 6.1, 7.1)]; return b


# ------------------------------------------------------------------ 2. The tank inside the fort, in the hot season. Ours: which tank, and how it looked
WATER = 2.62      # the height of what is left; the dark marks on the steps show where it once stood


def k2_wall(res):
    z = 8.; b = full(z, res, 13, -3.6, 1.6); s = 1 + z / D; base = lambda x: .35 * s; halls(b, -3.6 * s, .1 * s, 1.9 * s, .0, 3, ('#e0c08e', '#efd6a6', '#cda878')); rampart(b, base, b.x0 + .02, b.x1 - .02, 1.35 * s, .30, .36 * s, FORT, courses=6, line=.012); [bastion(b, x * s, .55 * s, .95 * s, 2.0 * s, .42) for x in (-6.2, 1.55, 5.6)]
    for x, h, r in ((-1.6, 1.9, .62), (3.6, 1.7, .55)): dry_tree(b, x * s, .50 * s, h * 1.15 * s, int(h * 10), .62)
    return b


def k2_steps(res):
    """The far side of the tank and both its sides: broad steps going down. What was under water until lately is dark and green."""
    z = 5.; b = full(z, res, 14, -.2, 4.6); s = 1 + z / D; n = 9; y0, y1 = .42, WATER + .06; g = random.Random(7); wet = 3.2
    b.form([(b.x0 + .02, .30 * s), (b.x1 - .02, .30 * s), (b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], '#d9b984', .05, .03, 0, line=.012)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n; e = lambda t: 7.9 - 4.35 * t ** .92; ya, yb = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1; low = smooth(np.array((k - wet) / 1.2)); top = lin('#efd4a0') * (1 - low) + lin('#8d9a6a') * low; face = lin('#b48c5c') * (1 - low) + lin('#4f5f44') * low; h = yb - ya; a, c = e(t0) * s, e(t1) * s
        b.form([(-a, ya * s), (a, ya * s), (a, (ya + h * .34) * s), (-a, (ya + h * .34) * s)], np.broadcast_to(top, (3,)).copy() if False else (lambda X, Y, d, q=top: np.broadcast_to(q, (*np.shape(X), 3)) * (1 + .05 * np.sin(X * 7))[..., None]), .09, .03, .30 - .03 * k, line=.010)      # where one treads
        b.form([(-a, (ya + h * .34) * s), (a, (ya + h * .34) * s), (a, yb * s), (-a, yb * s)], lambda X, Y, d, q=face: np.broadcast_to(q, (*np.shape(X), 3)) * (.85 + .15 * np.sin(X * 3 + 1))[..., None], .02, .02, .26 - .03 * k, line=.008); x = -a + .2
        while x < a: b.cut([(x, (ya + h * .36) * s), (x, (yb - .01) * s)], .010, .012, '#4a3422', sub=0); x += g.uniform(.45, 1.0)
        for q in (-1, 1): b.form([(q * a, ya * s), (q * a, yb * s), (q * c, yb * s), (q * c, ya * s)], '#a98253' if k < 4 else '#58684a', .16, .03, .40 - .03 * k, line=.010)      # the side steps, seen from their ends
    for k in range(9): x = g.uniform(-3.2, 3.2); b.grass(x * s, (y1 - .30 - .1 * (k % 3)) * s, .12, 6, ('#2c4a24', '#6f8a4a'), .4, .6, k)
    return b


def k2_water(res):
    z = 4.2; b = full(z, res, 15, 2.0, 4.6); s = 1 + z / D; top = WATER * s
    b.form([(b.x0 + .02, top + .12 * s), (-3.0 * s, top), (3.0 * s, top), (b.x1 - .02, top + .12 * s), (b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], '#6b5c40', .04, .05, 0, line=.012)      # drying mud
    P_ = [(-1.55, .24), (-.7, .17), (.5, .15), (1.5, .20), (2.0, .32), (1.7, .52), (.8, .66), (-.4, .68), (-1.4, .56), (-1.8, .40)]; rim = curve([(x * s, top + y * s) for x, y in P_], 8, True); b.form(rim, lambda X, Y, d: lin('#1c4650') + (lin('#8fb4a4') - lin('#1c4650')) * (.22 + .22 * np.sin(Y * 34 + 1.6 * np.sin(X * 2.2)))[..., None], -.02, .04, .03, line=.014, edge='#3a3222')
    b.form([(-2.35 * s, top + .60 * s), (-2.15 * s, top + .44 * s), (-.42 * s, top + .44 * s), (-.30 * s, top + .60 * s)], '#a7a87c', .10, .03, .10, line=.012); b.form([(-2.35 * s, top + .60 * s), (-.30 * s, top + .60 * s), (-.30 * s, top + .80 * s), (-2.35 * s, top + .80 * s)], '#6a7050', .08, .03, .10, line=.012)      # the last stone, on which she squats
    g = random.Random(3)      # the cracks of the mud round it
    for k in range(70):
        a = g.uniform(0, 6.28); r = g.uniform(1.12, 1.7); x, y = 2.0 * r * math.cos(a), .42 + .36 * r * math.sin(a)
        if y > .10: b.cut([(x * s, top + y * s), ((x + g.uniform(-.25, .25)) * s, top + (y + g.uniform(-.07, .07)) * s), ((x + g.uniform(-.4, .4)) * s, top + (y + .1) * s)], .012, .012, '#33281a', sub=0)
    return b


def k2_near(res):
    """The near side: a landing with two flights of steps that come down from left and right."""
    z = 1.6; b = full(z, res, 16, .0, 4.7); s = 1 + z / D; g = random.Random(9)
    for q in (-1, 1):
        for k in range(8):
            x0, x1 = q * (7.95 - .62 * k), q * (7.95 - .62 * (k + 1) - .15); y = 1.62 + .24 * k; low = float(smooth((k - 3.) / 2.)); c = lin('#ecd09a') * (1 - low) + lin('#9aa070') * low; f = lin('#b98f5c') * (1 - low) + lin('#5d6a48') * low; X0, X1 = sorted((q * 8.15, x1))
            b.form([(X0 * s, y * s), (X1 * s, y * s), (X1 * s, (y + .10) * s), (X0 * s, (y + .10) * s)], lambda X, Y, d, c=c: np.broadcast_to(c, (*np.shape(X), 3)), .10, .03, .05 * k + .06, line=.012); b.form([(X0 * s, (y + .10) * s), (X1 * s, (y + .10) * s), (X1 * s, 4.65 * s), (X0 * s, 4.65 * s)], lambda X, Y, d, f=f: np.broadcast_to(f, (*np.shape(X), 3)) * (.85 + .15 * np.sin(X * 4))[..., None], .06, .03, .05 * k + .02, line=.010)
            for u in range(3): x = (x1 + q * (.12 + .5 * u)) * s; b.cut([(x, (y + .12) * s), (x, (y + .24) * s)], .010, .012, '#4a3422', sub=0)
    b.form([(-8.15 * s, 3.72 * s), (8.15 * s, 3.72 * s), (8.15 * s, 4.65 * s), (-8.15 * s, 4.65 * s)], '#8f9468', .10, .04, .46, line=.012); x = -8.
    while x < 8: b.cut([(x * s, 3.74 * s), (x * s, 4.6 * s)], .014, .014, '#39402a', sub=0); x += g.uniform(.7, 1.4)
    return b


# ------------------------------------------------------------------ 3. The forest in the west by night
NHILL = [('#0e1a2e', '#46587a', '#24344f'), ('#101c30', '#506488', '#293a58'), ('#0c182a', '#3e5070', '#20304a')]
NWOOD = ('#081620', '#1c3a42', '#4a6a68')


def k3_sky(res):
    b = sky(res, high='#080e2a', mid='#162650', low='#3a4a7c', clouds=()); z = 10.5; s = 1 + z / D; g = random.Random(16)
    for k in range(80): x, y = app(g.uniform(-7.9, 7.9), g.uniform(-4.1, -.4), z); r = g.choice((.030, .045, .065)) * s; b.form([(x + (r if q % 2 == 0 else r * .3) * math.cos(q * math.pi / 4), y + (r if q % 2 == 0 else r * .3) * math.sin(q * math.pi / 4)) for q in range(8)], '#f0dca0', .03, .02, .05, line=.004, gold=.4)
    X, Y = app(-5.1, -2.7, z); r = .44 * s; T = np.linspace(-1.9, 1.9, 24); b.form([(X + r * math.cos(t), Y + r * math.sin(t)) for t in T] + [(X + r * (.42 * math.cos(t) - .02) - r * .30, Y + r * .945 * math.sin(t)) for t in T[::-1]], '#f3e8c4', .06, .05, .08, line=.010, gold=.2); return b      # a young moon


def k3_ridge(res):
    z = 8.4; b = full(z, res, 23, -3.6, 3.0); s = 1 + z / D; r0 = horizon('kumbhalgarh_3', 2.2); r = lambda x: sum(r0(x + q) for q in np.linspace(-.5, .5, 9)) / 9; f = crest(z, r, 0.); halls(b, 3.55 * s, f(3.55 * s) + .04, 1.0 * s, .0, 2, ('#3c4668', '#4a5578', '#343e5e')); b.crag(f, b.x0, b.x1, 2.7 * s, .44, NHILL, 25, thick=.10, step=.03, scrub=(.36, NWOOD))
    w = lambda x: f(x) + (.30 + .12 * math.sin(x)) * s; st = ('#8d8698', '#5d5a74', '#1a1c30'); rampart(b, w, -1.2 * s, 7.9 * s, .42 * s, .36, .17 * s, st); [bastion(b, x * s, w(x * s) + .14 * s, .38 * s, .74 * s, .40, st) for x in (-.9, .7, 2.3, 4.0, 5.7, 7.2)]
    for x in (.7, 2.3, 4.0, 5.7, 7.2): X, Y = x * s, w(x * s) - .64 * s; b.blob(X, Y - .10, .10, '#ff8a1c', .05, .15, z=.80, line=0, gold=0); b.blob(X, Y - .07, .055, '#ffe07a', .04, .09, z=.84, line=0)      # the fires on the wall
    return b


def k3_woods(res):
    z = 6.; b = full(z, res, 24, -2.2, 4.0); s = 1 + z / D; f = lambda x: 1.55 - .25 * math.sin(x * .7) - .5 * float(smooth((x - 3) / 4)); b.crag(crest(z, f, .03), b.x0, b.x1, 3.8 * s, .55, NHILL, 27, thick=.10, step=.04); woods(b, z, f, -7.9, 7.9, 90, 9, NWOOD, (.75, 1.15), 1.3, .25); return b


def k3_trunks(res):      # the great trees between which the path runs
    z = 4.4; b = full(z, res, 25, -4.7, 4.2); s = 1 + z / D
    for x, y, h, r, k in ((-6.6, 2.6, 5.6, 1.9, 1), (-3.7, 2.45, 4.7, 1.5, 2), (6.9, 2.6, 5.0, 1.6, 3)): b.tree(x * s, y * s, h * s, r * s, ('#07141c', '#1f4044', '#527470'), 'mango' if k % 2 else 'round', trunk='#4a3630', seed=k + 5, z=.1)
    return b


def k3_ground(res):
    z = 2.9; b = ground(res, z, bumps(2.25, (-6, .20, 2.6), (6, .25, 2.4)), ('#27405a', '#5b7a86', '#142238'), 26, 60, 14, ('#0a1a22', '#24464a', '#5a7c74')); s = 1 + z / D; b.form([(-8.1 * s, 2.72 * s), *[(x * s, (2.70 + .05 * math.sin(x * 1.3)) * s) for x in np.linspace(-7, 7, 20)], (8.1 * s, 2.62 * s), (8.1 * s, 3.02 * s), *[(x * s, (3.14 + .05 * math.sin(x * 1.1 + 1)) * s) for x in np.linspace(7, -7, 20)], (-8.1 * s, 3.2 * s)], '#6f7484', .03, .06, .42, line=.010); return b      # the path


def k3_front(res):
    z = .5; b = full(z, res, 27, .2, 4.7); s = 1 + z / D; b.crag(crest(z, bumps(3.75, (-7.6, 1.0, 1.4), (7.7, 1.5, 1.5)), .05, 2.2), b.x0, b.x1, 4.66 * s, .52, [('#060c18', '#1f2f48', '#111c30')] * 2, 43, thick=.16, step=.05, scrub=(.45, ('#04101a', '#14303a', '#2f5258'))); g = random.Random(5)
    for k in range(26): x = g.uniform(-7.8, 7.8); b.grass(x, 3.9 + g.uniform(-.05, .4), g.uniform(.4, .8), 11, ('#06141c', '#38605f'), .5, .5, k)
    return b


# ------------------------------------------------------------------ 4. A refuge in the hills. Where and when Bhamashah came is not known
def k4_far(res):
    z = 8.8; b = full(z, res, 33, -3.0, 2.8); s = 1 + z / D
    for k, (y, h, c) in enumerate(((.35, 1.5, [('#4c6a7c', '#a9c0bc', '#7b9aa2')]), (1.05, 1.1, [('#2f5a4a', '#8fb07c', '#5e8a5c'), ('#33604c', '#9dba80', '#669062')]))): b.crag(crest(z, lambda x, y=y, h=h, k=k: y - h * (.5 + .32 * math.sin(x * (.62 + .2 * k) + 1 + 2 * k) + .18 * math.sin(x * 1.7 + k)), .03), b.x0, b.x1, 2.5 * s, .44, c, 35 + k, z=.25 * k, thick=.10, step=.035, scrub=(.12 + .2 * k, WOODS))
    return b


def k4_mid(res):      # huts of leaves and wattle, and the wood
    z = 6.4; b = ground(res, z, bumps(1.55, (-5, .25, 3), (6, .2, 2.4)), ('#5f8a3a', '#b4bf5c', '#33541f'), 37, 60, 4, ('#1d3f1c', '#5d9440', '#b7cc62'), y0=-2.6); s = 1 + z / D; woods(b, z, lambda x: 1.32, -7.9, 7.9, 44, 6, LEAVES, (.75, 1.2), .25, .2)
    for x, w in ((4.0, 1.5), (5.75, 1.25)):
        X, Y = app(x, 1.95, z); w *= s; b.form([(X - w * .40, Y), (X - w * .40, Y - w * .42), (X + w * .40, Y - w * .42), (X + w * .40, Y)], '#a8743e', .08, .04, .75, line=.012); [b.cut([(X + w * u, Y), (X + w * u, Y - w * .40)], .014, .014, '#5a3818', sub=0) for u in np.linspace(-.35, .35, 9)]; b.form([(X - w * .11, Y), (X - w * .11, Y - w * .30), (X + w * .11, Y - w * .30), (X + w * .11, Y)], '#2c170c', 0, .02, .82, line=.008); b.form([(X - w * .62, Y - w * .32), (X - w * .10, Y - w * .84), (X + w * .10, Y - w * .84), (X + w * .62, Y - w * .32)], '#c9a24c', .14, .10, .84, line=.014)
        for q in range(15): u = -.56 + 1.12 * q / 14; b.cut([(X + w * u, Y - w * .33), (X + w * u * .2, Y - w * .82)], .014, .016, '#7d5a20', sub=0)
    return b


def k4_banyan(res):
    """An old banyan with hanging roots; under it the Rana has his seat."""
    z = 4.; b = full(z, res, 38, -4.7, 3.4); s = 1 + z / D; g = random.Random(12); bark = '#7a5236'
    for x0, x1, w in ((-4.9, -4.3, .62), (-4.2, -4.0, .46), (-3.6, -3.9, .36), (-5.6, -4.7, .34)): b.cord([(x0 * s, 2.55 * s), ((x0 * .7 + x1 * .3) * s, 1.4 * s), (x1 * s, .1 * s), ((x1 + (x1 + 4.2) * .5) * s, -1.6 * s)], w * s, bark, .16, z=.10, sub=6, line=.014)
    for x, y in ((-7.4, -1.7), (-6.3, -2.2), (-2.2, -2.2), (-.7, -1.9), (.7, -1.75)): b.cord([(-4.2 * s, -.9 * s), ((x - 4.2) / 2 * s, (y + .1) * s), (x * s, y * s)], .24 * s, bark, .10, .5, z=.14, sub=8, line=.012)
    for k in range(17): x = g.uniform(-7.2, .6); y1 = g.uniform(-.6, .9) if -6.5 < x else 2.4; b.cord([(x * s, -1.9 * s), ((x + .03) * s, (y1 - 1.) * s), ((x - .02) * s, y1 * s)], .045 * s, '#8f6a46', .04, .3, z=.18, sub=5, line=.007)
    for k in range(17): t = k / 16; x = -7.9 + 9.4 * t; y = -2.45 - 1.05 * math.sin(math.pi * min(1, .12 + t * .95)) + .18 * math.sin(k * 2.3); b.tree(x * s, (y + 1.32) * s, 1.62 * s, .92 * s, ('#0f2c1c', '#2f7038', '#9cbd52'), 'mango', trunk=bark, seed=k + 30, z=.24 + .012 * k)
    return b


def k4_ground(res): return ground(res, 2.9, bumps(2.12, (-6, .20, 2.6), (6, .15, 2)), ('#8a8a3c', '#d6c06a', '#4c4f20'), 41, 70, 16, ('#1d3f1c', '#5d9440', '#b7cc62'))


def k4_front(res):
    b = ground(res, .5, bumps(3.72, (-7, .55, 2.2), (7, .45, 2.2)), ('#3f6a2a', '#8fa848', '#22401a'), 43, 70, 8, ('#1d3f1c', '#5d9440', '#b7cc62')); [b.grass(x, 3.85, .6, 11, ('#16351a', '#86ad4c'), .35, .5, int(x * 5)) for x in (-7.2, -6.3, -5.2, -3.9, 4.2, 5.4, 6.4, 7.3)]; return b


MORNING = dict(high='#3f7fa6', mid='#a9cbbd', low='#fbe3ae'); HEAT = dict(high='#5b93ab', mid='#cfd2b4', low='#f7dca2'); CLEAR = dict(high='#2a6f9c', mid='#9ccabf', low='#f3e2ae')
SCENES = {
    'kumbhalgarh_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **MORNING, sun=(-3.6, -2.45, .40), clouds=((3.9, -2.95, 2.4, .46, 6), (-.2, -2.75, 1.7, .34, 5)))), ('ridge', 8.4, k1_ridge), ('spur', 6.2, k1_spur), ('mist', 5.4, k1_mist), ('camp', 4.6, k1_camp), ('ground', 2.6, k1_ground), ('front', .5, k1_front)],
        actors=[('men', 2.5, group(walker('matchlockman', 'idle', -5.75, 3.02, 1.55, team='#2f6a4c'), walker('matchlockman', 'idle', -4.75, 3.14, 1.55, team='#a8301c'))), ('khan', 2.0, rider('savar', 'shahbaz', -1.75, 3.42, 1.72, '#2f6a4c', anim='idle', i=0, n=8, horse_='#7e3416'))],
        frames=dict(khan=8), move=dict(khan=dict(fps=3), mist=dict(go=[.05, 0], bob=[.03, .5])),
        cam=[[0, -.7, .05, 0], [.55, .1, -.05, .4], [1, .7, -.05, .8]], dust=dict(n=30, y=[-1, 3.2], z=[1, 8], go=[.06, -.02], r=.018, a=.5, c='#fff0c4')),
    'kumbhalgarh_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **HEAT, sun=(4.4, -2.75, .40), clouds=())), ('wall', 8., k2_wall), ('steps', 5., k2_steps), ('water', 4.2, k2_water), ('near', 1.6, k2_near)],
        actors=[('far1', 4.7, person('waiting_hip', -3.0, 1.46, 1.30)), ('far2', 4.7, person('waiting', 2.7, 1.46, 1.30, flip=True, gear='mason')), ('old', 1.9, person('sitting', -5.35, 2.62, 1.75, gear='elder')), ('guard', 1.9, person('waiting', 5.05, 2.62, 1.75, flip=True, kind='swordsman', gear='rajput', c='#d9a033', r=.11)), ('woman', 3.9, person('drawer', -1.15, WATER + .60, 2.35))],
        frames=dict(woman=4), move=dict(woman=dict(fps=1.6)),
        cam=[[0, .5, -.15, 0], [.6, .1, 0, .6], [1, -.25, .05, 1.]], dust=dict(n=40, y=[-1, 3], z=[2, 8], go=[.04, -.02], r=.018, a=.5, c='#fff0c4')),
    'kumbhalgarh_3': dict(
        boards=[('sky', 10.5, k3_sky), ('ridge', 8.4, k3_ridge), ('woods', 6., k3_woods), ('trunks', 4.4, k3_trunks), ('ground', 2.9, k3_ground), ('front', .5, k3_front)],
        actors=[('ahead', 2.6, group(walker('villager', 'walk', -5.6, 3.0, 1.75, 'mason', flip=True, i0=3, load='bundle'), walker('archer', 'walk', -4.0, 2.95, 1.75, 'bhil', flip=True, i0=6))), ('rana', 2.2, person('looking_back', -.55, 3.22, 2.12)), ('lamp', 2.0, person('lamplighter', 2.15, 3.32, 1.98, flip=True))],
        light=dict(key=.16, fill=.62, foot=.10, tint=(.60, .74, 1.), sky=(.30, .42, 1.)), torches=[(1.05, 2.00, 1.35, 420.)], lamps=[[1.52, 2.55, 2.0, 1.9]],
        cam=[[0, -.6, .05, 0], [.6, .0, 0, .6], [1, .5, -.08, .7]], dust=dict(n=34, y=[0, 3.4], z=[1, 5], go=[.02, -.03], r=.020, a=.8, c='#d8f08a')),
    'kumbhalgarh_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **CLEAR, clouds=((4.6, -2.5, 2.8, .5, 7), (1.9, -3.0, 1.9, .38, 5)))), ('far', 8.8, k4_far), ('mid', 6.4, k4_mid), ('banyan', 4., k4_banyan), ('ground', 2.9, k4_ground), ('front', .5, k4_front)],
        actors=[('bhil', 2.6, person('bowman', -5.6, 2.95, 1.72)), ('carrier', 2.6, walker('villager', 'haul', 5.6, 3.0, 1.72, 'bearer', flip=True, load='bundle')), ('rana', 2.2, person('receiver', -1.65, 3.25, 2.15)), ('giver', 2.0, person('giver', 2.35, 3.32, 2.12, flip=True))],
        cam=[[0, .6, 0, 0], [.55, .1, .05, .6], [1, -.35, .08, .9]], dust=dict(n=30, y=[-1, 3], z=[2, 7], go=[.03, .05], r=.022, a=.5, c='#d9f0a0')),
}
