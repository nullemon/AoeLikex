"""Ranthambore, 1291: the scenes of the first story of Hammira, and what all four of his stories share. What is known, what is ours: docs/story-scenes.md."""
from story_kalinga import *
from story_haldighati import river as stream

SANDST = [('#5a3826', '#c89468', '#94644a'), ('#523428', '#b98460', '#865a44'), ('#64402a', '#d8a878', '#a4734e')]      # the sandstone of these ridges
SCRUBR = ('#3a4220', '#808442', '#c0ac5c'); WALLR = ('#c79a6c', '#a0734a', '#50341f'); DHAK = ('#7e2a10', '#dc5a1c', '#f6963a')
MAIN = '#a5241a'; MONGOL = '#2f6a7c'; DELHI = '#6a2438'


def rock(b, z, f, wall=True, h=.30, foot=2.4, cell=.40, seed=3, x0=None, x1=None, cols=SANDST, scrub=(.20, SCRUBR), towers=(), walled=None):
    """The rock of Ranthambore: cliffs under a long rim, and on the rim a low plain wall. f is its line on the stage."""
    s = 1 + z / D; q = crest(z, f, .015); a, c = (b.x0 if x0 is None else x0 * s), (b.x1 if x1 is None else x1 * s); b.crag(q, a, c, foot * s, cell, cols, seed, thick=.12, step=.03, scrub=scrub)
    if wall: rampart(b, lambda x: q(x) + .10 * s, a + .02, (c if walled is None else walled * s) - .02, h * s, .42, .13 * s, WALLR, towers=[(x * s, .42 * s, 1.35) for x in towers], courses=3, line=.008)


def bagheap(b, s, pts, base, r=.10, seed=1, z=.3):
    """Bags of sand thrown one upon another: pts is the upper line of the heap, base its foot."""
    g = random.Random(seed); xs = [p[0] for p in pts]; top = lambda x: float(np.interp(x, xs, [p[1] for p in pts])); b.form([(x * s, y * s) for x, y in pts] + [(xs[-1] * s, base * s), (xs[0] * s, base * s)], '#8a6a44', .06, .05, z - .05, line=.010); y = base
    while y > min(p[1] for p in pts):
        x = xs[0] + g.uniform(0, r)
        while x < xs[-1]:
            if top(x) < y - r * .2: q = lin(g.choice(('#cbb184', '#b99a68', '#dcc598', '#a98a5c'))); b.blob(x * s, y * s, r * 1.15 * s, q, .07, r * .66 * s, z=z + .02 * ((base - y) / r % 2), line=.008); g.random() < .5 and b.cut([((x + r * .7) * s, (y - r * .3) * s), ((x + r * .9) * s, (y + r * .25) * s)], .014, .014, '#5c4426', sub=0)
            x += r * g.uniform(1.75, 2.1)
        y -= r * .92


def reeds(b, s, x0, x1, y, n, seed=1, h=(.35, .7)):
    g = random.Random(seed)
    for k in range(n): x = g.uniform(x0, x1); b.grass(x * s, (y + g.uniform(-.05, .08)) * s, g.uniform(*h) * s, 7, ('#3d5422', '#a8b058'), .40, .32, k)


def dhak(b, x, y, h, seed, z=.5):
    """Flame of the forest: in spring the tree has no leaves, only orange flowers."""
    g = random.Random(seed); b.cord([(x, y), (x + .08 * h, y - .3 * h), (x - .02 * h, y - .55 * h)], h * .085, '#5c4636', .06, .5, z=z, sub=5, line=.009); q = []
    for k in range(6): a = -2.5 + .37 * k + g.uniform(-.1, .1); X, Y = x + h * .44 * math.cos(a), y - .52 * h + h * .40 * math.sin(a); b.cord([(x, y - .46 * h), ((x + X) / 2 + .03 * h, (y - .5 * h + Y) / 2), (X, Y)], h * .040, '#5c4636', .05, .6, z=z + .01, sub=4, line=.008); q.append((X, Y))
    for X, Y in q:
        for k in range(26): t, u = g.uniform(0, 6.28), g.random() ** .6 * h * .16; b.leaf(X + u * 1.2 * math.cos(t), Y + u * .8 * math.sin(t), g.uniform(-2.8, -.3), h * .085, h * .044, *g.choice(((DHAK[0], DHAK[1]), (DHAK[1], DHAK[2]))), .04, z + .05 + .01 * (k % 3), False)


# ------------------------------------------------------------------ 1. The dry march
HOT = dict(high='#5c8ca4', mid='#d4c89c', low='#f8d48c')
def r1_far(res): z = 9.; b = full(z, res, 3, -3.6, 2.8); s = 1 + z / D; b.crag(crest(z, eased('ranthambore_1', 1.25, .62), .02), b.x0, b.x1, 2.0 * s, .42, [('#7a5a48', '#cda888', '#a27e66'), ('#74564a', '#bf9c84', '#967462')], 5, thick=.10, step=.03, scrub=(.12, SCRUBR)); return b
def r1_plain(res): z = 7.2; b = ground(res, z, flat(1.42, .04), ('#c49a5c', '#e6cc94', '#8e6a3a'), 6, 60, 8, DRYC, y0=-.8); thorns(b, z, flat(1.42, .04), ((-7.0, .8), (-2.8, .6), (7.0, .9)), seed=4); return b
def r1_ground(res):
    z = 2.9; b = ground(res, z, bumps(2.40, (-6, .14, 2.6), (6.4, .16, 2.)), ('#b8863e', '#e6c07a', '#76501e'), 7, 80, 26, DRYC); s = 1 + z / D; stream(b, z, [(7.6, 2.95, .20), (5.0, 2.98, .16), (2.0, 3.30, .15), (-1.5, 3.62, .16), (-7.6, 3.70, .22)], ('#c89c5c', '#e8cc94'))      # the bed of the stream, dry
    b.blob(3.2 * s, 3.16 * s, .62 * s, '#4f7c86', .02, .13 * s, z=.36, line=.010); b.cut([(2.8 * s, 3.15 * s), (3.5 * s, 3.13 * s)], .02, -.012, '#d8efe6', sub=0); return b
def r1_front(res):
    z = .5; b = ground(res, z, bumps(3.92, (-7, .34, 2.), (7, .40, 1.8)), ('#7c5424', '#c89a50', '#46300f'), 8, 70, 18, DRYC); s = 1 + z / D; dhak(b, 6.7 * s, 4.1 * s, 3.3 * s, 3); return b


# ------------------------------------------------------------------ 2. The empty palace of Jhain
PLASTER = '#e9dcbc'
def goose(b, x, y, k, z, q=1, c='#c89a64'):
    """A goose of the frieze, cut into the stone."""
    b.form(curve([(x + q * u * k, y - v * k) for u, v in ((-.62, .30), (-.30, .10), (.10, .06), (.34, .22), (.30, .50), (.42, .80), (.62, .82), (.60, .94), (.36, 1.0), (.16, .84), (.14, .52), (-.10, .42), (-.44, .52), (-.74, .56))], 4, True), c, .05, .06, z, line=.008); b.cut([(x - q * .40 * k, y - .34 * k), (x + q * .10 * k, y - .24 * k)], .012, .014, '#5a3620', sub=0)


def little_elephant(b, x, y, k, z, q=1, c='#c89a64'):
    b.form(curve([(x + q * u * k, y - v * k) for u, v in ((-.56, 0), (-.60, .46), (-.50, .74), (-.10, .84), (.20, .74), (.30, .88), (.56, .80), (.66, .50), (.70, .14), (.84, .10), (.80, .02), (.62, .02), (.54, .30), (.40, .42), (.36, 0), (.16, 0), (.14, .30), (-.24, .30), (-.28, 0))], 3, True), c, .06, .06, z, line=.008); b.cut(curve([(x + q * u * k, y - v * k) for u, v in ((.20, .72), (.12, .50), (.26, .42), (.36, .56))], 3), .012, .014, '#5a3620', sub=0)


def carved_pillar(b, x, y0, y1, w, z):
    """The pillar before which the Sultan stood still: leaves, geese, elephants. No gods."""
    pillar(b, x, y0, y1, w, z); h = y0 - y1
    for v, n in ((.30, 3), (.56, 3)): b.form([(x - w * .49, y0 - h * (v - .075)), (x - w * .49, y0 - h * (v + .075)), (x + w * .49, y0 - h * (v + .075)), (x + w * .49, y0 - h * (v - .075))], '#a4683c', .03, .02, z + .16, line=.010)
    little_elephant(b, x - w * .02, y0 - h * .268, w * .62, z + .20); goose(b, x - w * .20, y0 - h * .525, w * .46, z + .20); goose(b, x + w * .28, y0 - h * .525, w * .40, z + .20)


def r2_wall(res):
    """The back wall: plaster as smooth as a mirror, a window of pierced stone, beams of dark wood."""
    z = 5.4; b = full(z, res, 9, -4.7, 3.4); s = 1 + z / D; b.form([(b.x0 + .02, -4.6 * s), (b.x1 - .02, -4.6 * s), (b.x1 - .02, 2.5 * s), (b.x0 + .02, 2.5 * s)], lambda X, Y, d: lin(PLASTER) * (.52 + .30 * smooth(1 - np.abs(X / s - 1.) / 7) + .16 * smooth(1 - np.abs((X + .55 * Y) / s - 2.2) / 1.5))[..., None], .02, .02, 0, line=0)
    for y0, y1, c in ((2.04, 2.5, '#a8683e'), (-2.62, -2.36, '#a8683e')): b.form([(b.x0 + .02, y0 * s), (b.x1 - .02, y0 * s), (b.x1 - .02, y1 * s), (b.x0 + .02, y1 * s)], c, .08, .03, .06, line=.012)
    for k in range(30): goose(b, (-7.7 + .53 * k) * s, -2.40 * s, .20 * s, .14, 1, '#d8a873')
    x0, x1, y0, y1 = 3.0, 5.2, -1.65, .85; b.form([(x0 * s, y1 * s), (x0 * s, y0 * s), (x1 * s, y0 * s), (x1 * s, y1 * s)], '#fff3cc', .02, .02, .08, line=.012)      # daylight behind the lattice
    for k in range(-14, 26):      # the lattice, cut out of one slab
        for q in (-1, 1):
            u = [(x0 + .16 * k + q * t * 1.25, y0 + t * 2.5) for t in np.linspace(0, 1, 60)]; u = [(a * s, c * s) for a, c in u if x0 <= a <= x1]
            if len(u) > 3: b.cord([u[0], u[-1]], .050 * s, '#b47a4c', .05, z=.14, sub=0, line=.006)
    for a, c in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))): b.cord([(a[0] * s, a[1] * s), (c[0] * s, c[1] * s)], .20 * s, '#b87e50', .08, z=.18, sub=0, line=.012)
    for k in range(9): x = -7.6 + 1.9 * k; b.form([(x * s, -4.6 * s), ((x + .46) * s, -4.6 * s), ((x + .46) * s, -2.62 * s), (x * s, -2.62 * s)], '#3c2416', .14, .06, .12, line=.012)
    x, y = -5.6, 2.5; b.form([((x - .85) * s, y * s), ((x - .85) * s, -1.7 * s), ((x + .85) * s, -1.7 * s), ((x + .85) * s, y * s)], '#2a160e', .0, .03, .12, line=.014); [b.cord([((x + q * .95) * s, y * s), ((x + q * .95) * s, -1.75 * s)], .26 * s, '#a8683e', .10, z=.18, sub=0, line=.012) for q in (-1, 1)]; b.cord([((x - 1.2) * s, -1.85 * s), ((x + 1.2) * s, -1.85 * s)], .30 * s, '#b87e50', .10, z=.22, sub=0, line=.012); return b


def r2_pillars(res):
    z = 3.8; b = full(z, res, 10, -4.7, 4.0); s = 1 + z / D; b.form([(b.x0 + .02, -4.6 * s), (b.x1 - .02, -4.6 * s), (b.x1 - .02, -3.0 * s), (b.x0 + .02, -3.0 * s)], '#4a2c1a', .10, .04, .04, line=.012); carved_pillar(b, .55 * s, 2.72 * s, -3.0 * s, 1.0 * s, .10); [pillar(b, x * s, 2.72 * s, -3.0 * s, .72 * s, .10) for x in (-7.2, 7.0)]; return b


def tiles(res, z, y0, cols, seed=12):
    """A floor of stone slabs; all joints run towards one point."""
    b = full(z, res, seed, y0 - .3, 4.7); s = 1 + z / D; Y = [y0 + (4.7 - y0) * (k / 6) ** 1.35 for k in range(7)]; X = lambda u, y: min(max(u * (1 + .42 * (y - y0)) * s, b.x0 + .02), b.x1 - .02)
    for k, (ya, yb) in enumerate(zip(Y, Y[1:])):
        for q in range(-10, 10):
            u, v = q * .92, (q + 1) * .92
            if X(v, yb) - X(u, yb) > .05: b.form([(X(u, ya), ya * s), (X(v, ya), ya * s), (X(v, yb), min(yb * s, b.y1 - .02)), (X(u, yb), min(yb * s, b.y1 - .02))], cols[(k + q) % 2], .02, .02, .0, line=.010)
    return b


def cushion(b, x, y, w, h, c, z=.3): b.form(curve([(x - w, y), (x - w * 1.08, y - h * .5), (x - w * .9, y - h), (x, y - h * 1.12), (x + w * .9, y - h), (x + w * 1.08, y - h * .5), (x + w, y), (x, y + h * .06)], 5, True), c, .16, h * .5, z, line=.012, rim=(.03, '#e0b040'))


def r2_floor(res):
    z = 3.4; b = tiles(res, z, 2.28, ('#c9a684', '#b08a68')); s = 1 + z / D; q = [(2.6, 2.75), (5.0, 2.75), (6.7, 3.7), (3.3, 3.7)]; X, Y = np.meshgrid(b.x0 + np.arange(b.nx) / b.res, b.y0 + np.arange(b.ny) / b.res)
    b.form([(-4.9 * s, 3.0 * s), (-3.4 * s, 3.0 * s), (-3.0 * s, 3.5 * s), (-5.0 * s, 3.5 * s)], '#8e2a2a', .03, .03, .10, line=.012, rim=(.05, '#d8a83a')); cushion(b, -4.35 * s, 3.22 * s, .50 * s, .40 * s, '#c8782a', .16)
    x, y = 6.1 * s, 3.05 * s; b.form([(x - .28 * s, y), (x - .20 * s, y - .10 * s), (x - .05 * s, y - .14 * s), (x - .05 * s, y - 1.0 * s), (x - .24 * s, y - 1.10 * s), (x + .24 * s, y - 1.10 * s), (x + .05 * s, y - 1.0 * s), (x + .05 * s, y - .14 * s), (x + .20 * s, y - .10 * s), (x + .28 * s, y)], '#c08a34', .10, .06, .20, line=.010, gold=.6); return b      # a lamp that nobody lit again


def r2_front(res): z = .5; b = full(z, res, 11, -4.7, 4.7); s = 1 + z / D; pillar(b, 7.1 * s, 4.6 * s, -4.4 * s, 1.1 * s, .05, ('#5a3a26', '#7e5436', '#2c1a10')); return b


def mirrored(gear, x, y, k):
    """What the plaster gives back of the man before it: a pale shape without a face."""
    def make(f, z):
        import story_figures as F, story_box as B
        o = F.of_stone(F.stands(0, gear, 'touch', head=-8), '#cdbb94'); X, Y = app(x, y, z); o = B.place(o, X, Y, z, k * (1 + z / D), press=.10); o.visible_shadow = False; return o
    return make


# ------------------------------------------------------------------ 3. The old Sultan before the rock
def r3_rock(res): z = 8.4; b = full(z, res, 13, -4.4, 2.8); q = eased('ranthambore_3', 1.35, 1.72); rock(b, z, q, h=.34, foot=1.9, cell=.46, seed=14, towers=(-4.2, -.6, 2.9, 4.55), walled=4.6); return b
def r3_lake(res): z = 6.6; b = full(z, res, 15, -1.2, 3.6); s = 1 + z / D; b.form([(b.x0 + .02, 1.30 * s), (b.x1 - .02, 1.26 * s), (b.x1 - .02, 1.6 * s), (b.x0 + .02, 1.6 * s)], '#9aa24e', .06, .06, 0, line=.012); woods(b, z, lambda x: 1.34 + .02 * math.sin(x), -7.9, 7.9, 44, 5, LEAVES, (.30, .56), .08, .1); lake(b, s, 1.48, 3.5, ('#2a5a6c', '#d8c088')); return b
def r3_ground(res): z = 3.; b = ground(res, z, bumps(2.55, (-5.5, .42, 2.8), (6.4, .26, 2.)), ('#8f8a3c', '#d6c46c', '#565420'), 16, 100, 14, WOOD_A); reeds(b, 1 + z / D, .5, 4.2, 2.75, 26, 4); return b
def r3_trees(res):      # the engine stands half behind them
    z = 2.4; b = full(z, res, 17, -4.2, 3.9); s = 1 + z / D; b.tree(-7.0 * s, 3.3 * s, 3.9 * s, 1.35 * s, LEAVES, 'mango', seed=5, z=.1); b.tree(-4.5 * s, 3.42 * s, 1.35 * s, .62 * s, LEAVES, 'round', seed=8, z=.3); g = random.Random(4); [b.blob((-3.45 + .17 * (k % 5) + .08 * (k // 5 % 2)) * s, (3.44 - .13 * (k // 5)) * s, .095 * s, g.choice(('#8d8478', '#a8a090', '#776f64')), .10, z=.34, line=.009) for k in range(13)]; return b
def r3_front(res): return ground(res, .5, bumps(3.96, (-7, .30, 2.), (7, .36, 2.)), ('#4e5020', '#a09848', '#2a2c10'), 18, 90, 10, WOOD_A)


# ------------------------------------------------------------------ 4. Hammira on his wall
def ridges(z, name, base, k, seed, cols, cell=.4, foot=2.2):
    def make(res): b = full(z, res, seed, -3.4, 3.2); s = 1 + z / D; b.crag(crest(z, eased(name, base, k), .02), b.x0, b.x1, foot * s, cell, cols, seed, thick=.10, step=.03, scrub=(.16, SCRUBR)); return b
    return make
PINKR = [('#7a5a6c', '#d8aea4', '#a8848c'), ('#725870', '#cca09e', '#9c7a88')]
def r4_near(res): z = 7.2; b = full(z, res, 22, -1.6, 3.6); s = 1 + z / D; b.crag(crest(z, bumps(1.62, (-5.6, .52, 2.2), (1.4, .20, 2.6), (6.8, .5, 1.8)), .03), b.x0, b.x1, 3.2 * s, .42, SANDST, 23, thick=.12, step=.03, scrub=(.30, SCRUBR)); return b
def r4_mist(res):
    z = 7.9; b = full(z, res, 24, -.6, 3.0); s = 1 + z / D
    for k, (x, y, w) in enumerate(((-5.2, 1.22, 3.4), (-1.0, 1.36, 3.0), (3.4, 1.26, 3.6), (7.0, 1.30, 2.4))): b.cloud(x * s, y * s, w * s, .40 * s, 8, ('#f8e2d4', '#d8b4b8'), .05 + .02 * k, 30 + k)
    return b
def r4_valley(res): z = 6.2; b = ground(res, z, bumps(1.92, (-7, .26, 2.), (6.8, .2, 2.)), ('#96904c', '#d4c480', '#5e5a2a'), 25, 60, 8, WOOD_A, y0=.4); s = 1 + z / D; road(b, s, [(-7.8, 2.34, .16), (-3.0, 2.28, .14), (1.6, 2.24, .13), (7.8, 2.14, .11)], '#e2c08c'); return b


def r4_wall(res):
    """The wall walk: the parapet towards the outside, a gap in it that is being closed, stones and earth beside it."""
    z = 3.4; b = full(z, res, 26, .4, 4.7); s = 1 + z / D; g = random.Random(8); gap = (1.9, 4.5)
    for a, c in ((b.x0 + .02, gap[0] * s), (gap[1] * s, b.x1 - .02)): rampart(b, lambda x: 3.36 * s, a, c, .74 * s, .06, .40 * s, WALLR, courses=6, line=.012, foot=.10)
    for r in range(4):
        for q in range(9):
            x = gap[0] - .15 + .33 * q + .16 * (r % 2); y = 3.42 - .22 * r
            if r > 1 + (q > 6) and gap[0] + .2 < x < gap[1] - .2: continue
            e = lambda: g.uniform(-.02, .02) * s; b.form([((x - .16) * s + e(), y * s + e()), ((x - .16) * s + e(), (y - .20) * s + e()), ((x + .16) * s + e(), (y - .20) * s + e()), ((x + .16) * s + e(), y * s + e())], g.choice(('#c8a078', '#ac8258', '#dcb68a')), .12, .05, .20, line=.013)
    b.form([(b.x0 + .02, 3.34 * s), (b.x1 - .02, 3.34 * s), (b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], '#b88c60', .05, .04, .16, line=.012)
    for k in range(60): x, y = g.uniform(-7.9, 7.9) * s, g.uniform(3.45, 4.5) * s; w = g.uniform(.25, .5) * s; b.cut([(x - w, y), (x, y + .02), (x + w, y - .01)], .014, .014, '#7a5434', sub=3)
    return b
def r4_front(res):
    z = 1.; b = full(z, res, 27, 2.4, 4.7); s = 1 + z / D; g = random.Random(2)
    for k in range(26): x = (g.choice((-6.3, 6.4)) + g.gauss(0, .7)) * s; y = (4.25 + g.uniform(-.30, .3)) * s; r = g.uniform(.16, .32) * s; b.form([(x - r, y), (x - r * .85, y - r * .8), (x + r * .1, y - r * 1.05), (x + r * .9, y - r * .6), (x + r, y)], g.choice(('#8a6444', '#6e4e34', '#a07a54')), r * .7, r * .4, .3, line=.014)
    return b


ROSE = dict(high='#5a6c9a', mid='#e0aca4', low='#fbdcb0'); GOLDL = dict(high='#3f7698', mid='#c6c69c', low='#fbd48a')
lane = lambda *m: group(*m)
def delhi(kind, x, y, k, i, **q): return ghur(kind, x, y, k, i, **{'c': DELHI, **q})


SCENES = {
    'ranthambore_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **HOT, sun=(5.2, -1.55, .46), clouds=((-4.4, -2.7, 2.2, .34, 5), (.6, -3.1, 1.7, .28, 5)))), ('far', 9., r1_far), ('plain', 7.2, r1_plain), ('ground', 2.9, r1_ground), ('front', .5, r1_front)],
        actors=[('waiting', 6.7, group(*[raj(x, 1.66 + .02 * (k % 2), .56, k * 3 % 8, 'rajput', '#d98a1e' if k % 3 == 0 else '#b3261a', anim='idle', flip=True) for k, x in enumerate((3.9, 4.5, 5.1, 5.7, 6.3, 6.9))], raj(2.7, 1.74, .64, 1, 'jhala', '#d98a1e', anim='idle', flip=True))),
                ('riders', 4.0, group(*[delhi((GA, GL)[k % 2], x, 2.62, 1.42, k * 3 % 8, flip=False) for k, x in enumerate((-6.4, -4.3, -2.2))])),
                ('camel2', 2.5, person('camel', -5.9, 3.16, 1.95, load='water', cloth='#7a3a2a')), ('leader2', 2.3, walker('villager', 'walk', -3.95, 3.24, 1.86, 'porter', DELHI, i0=2)), ('camel1', 1.9, person('camel', -1.75, 3.52, 2.15, load='water', cloth='#a5241a')), ('leader1', 1.7, walker('villager', 'walk', .42, 3.60, 2.02, 'officer', DELHI, i0=6))],
        frames=dict(riders=8, leader1=8, leader2=8), move=dict(riders=dict(fps=6, go=[.03, 0]), leader1=dict(fps=5), leader2=dict(fps=5)), light=dict(tint=(1., .86, .64)),
        cam=[[0, .5, 0, 0], [.55, 0, 0, .4], [1, -.5, .05, .8]], dust=dict(n=46, y=[0, 3.4], z=[1, 7], go=[.08, -.03], r=.022, a=.55, c='#ffe6b0')),
    'ranthambore_2': dict(
        boards=[('wall', 5.4, r2_wall), ('pillars', 3.8, r2_pillars), ('floor', 3.4, r2_floor), ('front', .5, r2_front)],
        actors=[('mirror', 4.7, mirrored('jalal', 2.55, 2.30, 1.75)), ('officer', 3.0, person('stands', -5.35, 2.98, 2.02, gear='officer', arms='before', sp=4, head=6)), ('poet', 2.6, person('stands', -3.05, 3.24, 2.16, gear='poet', arms='before', holds='tablet', head=4, breath=.5)), ('sultan', 2.3, person('stands', -.95, 3.34, 2.36, gear='jalal', arms='touch', sp=3, head=-8, breath=.6))],
        frames=dict(sultan=4, poet=4), move=dict(sultan=dict(fps=1.2), poet=dict(fps=1.1)), light=dict(fill=1.5, tint=(1., .92, .78)), lamps=[],
        cam=[[0, .5, 0, 0], [.55, .1, -.1, .7], [1, -.3, -.15, 1.3]], dust=dict(n=40, y=[-2, 3], z=[2, 5], go=[-.02, .02], r=.018, a=.7, c='#fff0c4')),
    'ranthambore_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **GOLDL, clouds=((-4.8, -3.1, 2.3, .36, 6), (4.2, -3.2, 2.0, .30, 5)))), ('rock', 8.4, r3_rock), ('lake', 6.6, r3_lake), ('ground', 3., r3_ground), ('trees', 2.4, r3_trees), ('front', .5, r3_front)],
        actors=[('engine', 2.75, person('engine', -5.35, 3.12, 1.35)), ('wait', 3.6, group(delhi(GL, -2.7, 2.92, 1.50, 0, anim='idle', flip=False), delhi(GA, -1.0, 2.86, 1.46, 3, anim='idle', flip=False))), ('heron', 2.9, person('heron', 4.7, 2.98, 1.35, flip=True)), ('sultan', 1.8, delhi(GA, 1.75, 3.52, 2.05, 0, anim='idle', flip=False, gear='jalal', c='#8a6a3a', also=lambda M: __import__('story_figures').dismounted(M))), ('birds', 7.6, person('bird', -2.0, -1.5, .55))],
        frames=dict(birds=8, sultan=8, wait=8), move=dict(birds=dict(fps=7, go=[.10, -.02]), sultan=dict(fps=2.5), wait=dict(fps=2.2)), light=dict(tint=(1., .80, .54)),
        cam=[[0, .5, .1, 0], [.55, 0, -.1, .4], [1, -.4, -.2, .9]], dust=dict(n=30, y=[-1, 3.2], z=[1, 7], go=[.03, -.02], r=.020, a=.6, c='#ffe6b0')),
    'ranthambore_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **ROSE, clouds=((-3.6, -2.6, 2.6, .38, 6), (3.2, -3.0, 2.0, .30, 5)))), ('far', 9.4, ridges(9.4, 'ranthambore_4', .95, 1.0, 21, PINKR)), ('mist', 7.9, r4_mist), ('near', 7.2, r4_near), ('valley', 6.2, r4_valley), ('wall', 3.4, r4_wall), ('front', 1., r4_front)],
        actors=[('caravan', 5.9, group(*[person('camel', x, 2.28, .50, load='bales', cloth=c) for x, c in ((-1.4, '#a5241a'), (-.2, '#2c5a86'), (1.0, '#7a5a24'))])), ('mason2', 2.9, walker('villager', 'build', 4.75, 3.62, 1.95, 'mason', MAIN, flip=True, i0=3)), ('mason1', 2.7, walker('villager', 'build', 2.15, 3.74, 2.02, 'mason', MAIN)), ('water', 2.4, person('carrying', 6.35, 3.84, 2.05, flip=True)), ('hammira', 2.2, person('stands', -3.35, 3.80, 2.40, gear='hammira', arms='stone', flip=True, head=-4, breath=.8))],
        frames=dict(mason1=8, mason2=8, water=8, hammira=4), move=dict(mason1=dict(fps=6), mason2=dict(fps=5), water=dict(fps=5, go=[-.05, 0]), hammira=dict(fps=1.3), caravan=dict(go=[.05, 0]), mist=dict(bob=[.03, .5])), light=dict(tint=(1., .80, .72)),
        cam=[[0, .5, 0, 0], [.55, 0, 0, .5], [1, -.5, .05, .9]], dust=dict(n=30, y=[-1, 3.2], z=[1, 7], go=[.02, -.02], r=.020, a=.6, c='#ffe8d0')),
}
