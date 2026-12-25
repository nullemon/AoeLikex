"""Mahoba, about 1182: the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md.
The lakes are older than the war. The temple in Madan Sagar is not shown."""
from story_gudapura import *

GRANITE = [('#4c4650', '#bdb4a8', '#8a8284'), ('#544a4c', '#c9b8a0', '#96857c'), ('#444652', '#a9a8a8', '#777880')]
WETG = [('#1f3a2a', '#86a45c', '#4d7440'), ('#3c4a44', '#a3ab92', '#6c7c6c'), ('#24402e', '#98b066', '#5a8048')]
RAINY = ('#123018', '#3f8a40', '#a5c85a')
STONEG = ('#b8aca0', '#8c8078', '#3f3836')


def lake(b, s, y0, y1, cols=('#1f5f78', '#7fc0c0'), seed=1, x0=None, x1=None):
    """Water as it is painted in Rajasthan and Bundelkhand: long woven lines of light."""
    a, c = (lin(q) for q in cols); x0, x1 = (b.x0 + .02 if x0 is None else x0 * s), (b.x1 - .02 if x1 is None else x1 * s)
    b.form([(x0, y0 * s), (x1, y0 * s), (x1, y1 * s), (x0, y1 * s)], lambda X, Y, d: a + (c - a) * np.clip(.18 + .30 * np.maximum(0, np.sin(Y * 52 / s + 2.2 * np.sin(X * 2.1 + Y * 3))) ** 3 + .40 * smooth(1 - (Y / s - y0) / .5), 0, 1)[..., None], .02, .03, .10, line=.012)
    g = random.Random(seed)
    for k in range(int((x1 - x0) * 5)):
        x, y = g.uniform(x0 + .3, x1 - .3), (y0 + .08 + (y1 - y0 - .1) * g.random() ** .8) * s; w = g.uniform(.10, .34) * s; b.cut([(x - w, y), (x, y - .018 * s), (x + w, y)], .020, -.012, '#d5efe2', sub=4)


def vessel(b, x, y, r, c, z):
    """A water pot of clay, standing at (x, y)."""
    b.form([(x + r * u, y - r * v) for u, v in ((-.45, 0), (-.9, .45), (-1., .85), (-.8, 1.25), (-.42, 1.5), (-.36, 1.7), (.36, 1.7), (.42, 1.5), (.8, 1.25), (1., .85), (.9, .45), (.45, 0))], c, .22, r * .7, z=z, line=.010); b.cord([(x - r * .55, y - r * 1.72), (x + r * .55, y - r * 1.72)], r * .22, c, .06, z=z + .16, sub=0, line=.008); b.cut([(x - r * .86, y - r * 1.12), (x, y - r * 1.02), (x + r * .86, y - r * 1.12)], .022, .012, '#ecd8b0')


def pads(b, s, x0, x1, y0, y1, n, seed=3):
    """Leaves of water plants with a few pink flowers."""
    g = random.Random(seed)
    for k, y in enumerate(sorted(g.uniform(y0, y1) for _ in range(n))):
        x = g.uniform(x0, x1); r = g.uniform(.09, .17) * s; b.blob(x * s, y * s, r, ('#2f6a3a', '#4c8a44', '#6fa04c')[k % 3], .03, r * .42, z=.15, line=.010); b.cut([(x * s, y * s), (x * s + r * .8, y * s - r * .1)], .012, .012, '#1c4424', sub=0)
        if k % 4 == 0: [b.leaf(x * s, y * s - r * .2, -1.57 + q * .5, r * 1.25, r * .55, '#c8486a', '#f6c4cc', .04, .18, False) for q in (-1.4, 1.4, -.7, .7, 0)]


def boulders(b, z, f, spots, cols=GRANITE, seed=5):
    """Round rocks of granite as they stand in the plain of Bundelkhand: (place, height, width)."""
    s = 1 + z / D
    for k, (x, h, w) in enumerate(spots): b.crag(lambda X, x=x, h=h, w=w: (f(X / s) + .1 - h * max(0., 1 - abs((X / s - x) / w) ** 2.4)) * s if abs(X / s - x) < w else 9., (x - w) * s, (x + w) * s, (f(x) + .16) * s, .40 * s, cols, seed + k, z=.10 + .03 * k, thick=.12, step=.035, scrub=(.12, WOODS))


# ------------------------------------------------------------------ 1. Madan Sagar in the morning, the dam of granite steps
def m1_hills(res):
    z = 8.8; b = full(z, res, 3, -3.4, 2.8); s = 1 + z / D; f = crest(z, eased('mahoba_1', 1.0, 1.35), .02); b.crag(f, b.x0, b.x1, 2.0 * s, .42, GRANITE, 5, thick=.12, step=.03, scrub=(.26, WOODS)); return b


def m1_lake(res):
    z = 6.8; b = full(z, res, 6, -1.2, 3.6); s = 1 + z / D; b.form([(b.x0 + .02, .92 * s), (b.x1 - .02, .86 * s), (b.x1 - .02, 1.2 * s), (b.x0 + .02, 1.2 * s)], '#8fae58', .06, .06, .0, line=.012); woods(b, z, lambda x: .98 + .03 * math.sin(x), -7.9, 7.9, 60, 4, LEAVES, (.34, .60), .10, .1); lake(b, s, 1.14, 3.5); pads(b, s, -7.6, -2.6, 1.55, 2.2, 26, 3); pads(b, s, 3.4, 7.8, 1.45, 1.9, 18, 7); return b


def m1_dam(res):
    """The dam: broad steps of granite that go down into the water, seen from above their upper edge."""
    z = 4.4; b = full(z, res, 9, 1.4, 4.7); s = 1 + z / D; g = random.Random(5); n = 5; top = 1.98
    for k in range(n):
        ya, yb = top + .15 * k, top + .15 * (k + 1); c = lin('#cfc4b4') * (.72 + .08 * k); b.form([(b.x0 + .02, ya * s), (b.x1 - .02, ya * s), (b.x1 - .02, yb * s), (b.x0 + .02, yb * s)], lambda X, Y, d, c=c: np.broadcast_to(c, (*np.shape(X), 3)) * (1 + .06 * np.sin(X * 5))[..., None], .05, .02, .05 * k, line=.012); x = b.x0 + .1
        while x < b.x1: b.cut([(x, (ya + .02) * s), (x, (yb - .02) * s)], .012, .014, '#4a4240', sub=0); x += g.uniform(.5, 1.1) * s
    b.form([(b.x0 + .02, (top + .15 * n) * s), (b.x1 - .02, (top + .15 * n) * s), (b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], '#a89c8c', .05, .03, .26, line=.012); return b


def m1_ground(res): return ground(res, 2.9, bumps(2.66, (-6, .10, 2.6), (6, .12, 2)), ('#a88a52', '#ddc48a', '#6a5230'), 12, 70, 16, ('#24461f', '#6b9a44', '#b7c862'))


def m1_front(res):
    b = ground(res, .5, bumps(3.80, (-7, .45, 2.2), (7, .40, 2.2)), ('#4f7a30', '#9ab050', '#2a4a1c'), 17, 60, 8, ('#1d3f1c', '#5d9440', '#b7cc62')); [b.grass(x, 3.92, .8, 12, ('#1c4420', '#9ab850'), .35, .4, int(x * 5)) for x in (-7.4, -6.6, -5.7, 5.4, 6.3, 7.2)]; return b


# ------------------------------------------------------------------ 2. A village after the raid
def m2_far(res):
    z = 9.; b = full(z, res, 21, -1.5, 2.8); boulders(b, z, lambda x: 1.35, ((-5.2, 1.5, 1.5), (-2.9, .8, .9), (3.4, 1.9, 1.9), (6.4, 1.1, 1.2)), seed=25); s = 1 + z / D; b.crag(crest(z, bumps(1.25, (0, .1, 4)), .02), b.x0, b.x1, 2.0 * s, .34, DRY, 27, z=.3, thick=.08, step=.035, scrub=(.2, WOOD_A)); return b


def m2_house(b, s, x, y, w, h, c, door, seed, roof='tile', at=0., wins=(-.34,)):
    """A house of mud with a low verandah. door: shut, or open upon the dark."""
    X, Y = x * s, y * s; w *= s; h *= s; b.form([(X - w / 2, Y), (X - w / 2, Y - h), (X + w / 2, Y - h), (X + w / 2, Y)], shaded(c, X, w), .12, .04, .40, line=.014); b.form([(X - w * .56, Y + .06 * s), (X - w * .54, Y - .10 * s), (X + w * .54, Y - .10 * s), (X + w * .56, Y + .06 * s)], '#a8784a', .14, .05, .50, line=.012)
    dw, dh = w * .13, h * .66; W0 = X; X = X + w * at; b.form([(X - dw * 1.3, Y - .10 * s), (X - dw * 1.3, Y - dh - .10 * s), (X + dw * 1.3, Y - dh - .10 * s), (X + dw * 1.3, Y - .10 * s)], '#7a4a26', .06, .02, .54, line=.012); q = [(X - dw, Y - .10 * s), (X - dw, Y - dh), (X + dw, Y - dh), (X + dw, Y - .10 * s)]
    if door == 'shut': b.form(q, '#8a5a2e', .03, .02, .58, line=.010); [b.cut([(X + dw * u, Y - .12 * s), (X + dw * u, Y - dh)], .012, .014, '#4a2a12', sub=0) for u in (-.5, 0, .5)]; b.cord([(X - dw * .9, Y - dh * .55), (X + dw * .9, Y - dh * .55)], .05 * s, '#5a3416', .04, z=.62, sub=0)
    else: b.form(q, '#140b07', .0, .03, .57, line=.010); b.form([(X + dw, Y - .10 * s), (X + dw, Y - dh), (X + dw * 2.1, Y - dh * .93), (X + dw * 2.1, Y - .02 * s)], '#8a5a2e', .06, .02, .60, line=.012); b.cut([(X + dw * 1.55, Y - .08 * s), (X + dw * 1.55, Y - dh * .94)], .012, .014, '#4a2a12', sub=0)
    X = W0
    for u in wins: b.form([(X + w * (u - .045), Y - h * .50), (X + w * (u - .045), Y - h * .70), (X + w * (u + .045), Y - h * .70), (X + w * (u + .045), Y - h * .50)], '#24140c', .0, .02, .54, line=.010)
    g = random.Random(seed)
    if roof == 'tile':
        b.form([(X - w * .62, Y - h * .90), (X - w * .44, Y - h * 1.48), (X + w * .44, Y - h * 1.48), (X + w * .62, Y - h * .90)], '#b5623a', .14, .06, .56, line=.014); [b.cut([(X + w * u, Y - h * .92), (X + w * u * .71, Y - h * 1.46)], .014, .014, '#6a2e18', sub=0) for u in np.linspace(-.58, .58, 27)]; [b.cut([(X - w * (.62 - .18 * v), Y - h * (.90 + .58 * v)), (X + w * (.62 - .18 * v), Y - h * (.90 + .58 * v))], .022, .026, '#5a2614', sub=0) for v in (.2, .4, .6, .8)]; b.cord([(X - w * .45, Y - h * 1.48), (X + w * .45, Y - h * 1.48)], .11 * s, '#c8764a', .07, z=.66, sub=0, line=.010)
        for u, v in ((g.uniform(-.36, -.06), .30), (g.uniform(.08, .30), .58)):      # tiles are gone: a ragged hole, the rafters in it, and tiles that hang over its edge
            x0, y0, r = X + w * u, Y - h * (.90 + .58 * v), w * .070; q = [(-1.25, .30), (-1.10, -.15), (-.80, -.20), (-.75, -.70), (-.30, -.62), (-.22, -.95), (.30, -.88), (.38, -.55), (.80, -.60), (.92, -.10), (1.25, -.05), (1.10, .42), (.62, .40), (.55, .78), (.10, .70), (.0, .45), (-.50, .55), (-.62, .28)]
            b.form([(x0 + r * (c + g.uniform(-.08, .08)), y0 + r * (d_ + g.uniform(-.08, .08))) for c, d_ in q], '#1e100a', .0, .02, .60, line=.008); [b.cord([(x0 + r * (c - .06), y0 + r * .60), (x0 + r * c, y0 - r * .74)], .050 * s, '#8a6238', .03, z=.61, sub=0, line=.006) for c in (-.42, .18, .70)]; b.cord([(x0 - r * .95, y0 + r * .02), (x0 + r * .98, y0 - r * .02)], .034 * s, '#a87c4a', .02, z=.64, sub=0, line=.005)
            for c, d_, t in ((-.95, .42, .35), (-.18, .72, -.25), (.42, .84, .5), (.98, .40, -.45), (-.55, -.62, .2)): cs, sn = math.cos(t), math.sin(t); b.form([(x0 + r * (c + m * cs - n * sn), y0 + r * (d_ + m * sn + n * cs)) for m, n in ((-.15, -.24), (.15, -.24), (.13, .24), (-.13, .24))], g.choice(('#b5623a', '#c8764a', '#98482a')), .05, .04, .67, line=.007)
    else:
        b.form([(X - w * .66, Y - h * .84), (X - w * .10, Y - h * 1.70), (X + w * .10, Y - h * 1.70), (X + w * .66, Y - h * .84)], '#c49a4e', .16, .10, .56, line=.014, sub=0)
        for k in range(46): u = -.62 + 1.24 * k / 45; b.cut([(X + w * u, Y - h * .86), (X + w * u * .16, Y - h * 1.68)], .012, .016, '#80602a', sub=0)


def m2_village(res):
    z = 5.6; b = ground(res, z, bumps(1.72, (-5, .2, 3), (5, .1, 3)), ('#a8823e', '#d8b870', '#6a4e22'), 23, 50, 10, WOOD_A, y0=-3.4); s = 1 + z / D; b.tree(6.6 * s, 1.95 * s, 3.6 * s, 1.5 * s, ('#24401c', '#5f7f34', '#a8a84c'), 'mango', trunk='#6a4a30', seed=8, z=.05); b.tree(-7.3 * s, 1.9 * s, 3.0 * s, 1.2 * s, ('#24401c', '#5f7f34', '#a8a84c'), 'round', trunk='#6a4a30', seed=9, z=.05)
    m2_house(b, s, -5.1, 2.10, 2.7, 1.25, '#dcbf90', 'shut', 3, 'straw', .20, (-.20,)); m2_house(b, s, -1.15, 2.12, 3.1, 1.45, '#e8d2a4', 'open', 4, at=-.14, wins=(.30,)); m2_house(b, s, 3.55, 2.10, 2.6, 1.25, '#d4ae78', 'shut', 6, at=-.22, wins=(.08, .33)); X, Y = app(-1.15, 2.05, z); vessel(b, X + .98 * s, Y - .02 * s, .20 * s, '#b0603a', .56); vessel(b, X + 1.30 * s, Y + .03 * s, .15 * s, '#96502e', .60); return b


def m2_yard(res):
    """What lies in the yard: an empty bed of wood and cord, a basket turned over with the last of the grain, a broken pot."""
    z = 2.9; b = ground(res, z, bumps(2.44, (-6, .10, 2.6), (6, .10, 2)), ('#b48c46', '#e2c480', '#745424'), 24, 60, 16, WOOD_A); s = 1 + z / D; g = random.Random(7)
    X, Y = app(4.2, 3.05, z); L, H = 1.9 * s, .52 * s; wood = '#7a4e2a'      # the bed
    b.form([(X - L * .5, Y - H * .72), (X - L * .40, Y - H * 1.04), (X + L * .60, Y - H * 1.04), (X + L * .5, Y - H * .72)], '#d9c190', .05, .03, .36, line=.012); [b.cut([(X - L * (.5 - u), Y - H * .74), (X - L * (.40 - u), Y - H * 1.02)], .012, .012, '#8a6e40', sub=0) for u in np.linspace(.05, .95, 15)]; [b.cut([(X - L * (.5 - .1 * v), Y - H * (.72 + .32 * v)), (X + L * (.5 + .1 * v), Y - H * (.72 + .32 * v))], .012, .012, '#8a6e40', sub=0) for v in (.25, .5, .75)]
    for x0, y0 in ((-.40, -1.04), (.60, -1.04)): b.cord([(X + L * x0, Y + H * y0), (X + L * x0, Y - H * .30)], .09 * s, wood, .05, z=.32, sub=0)
    for a, c in (((-.5, -.72), (.5, -.72)), ((-.40, -1.04), (.60, -1.04)), ((-.5, -.72), (-.40, -1.04)), ((.5, -.72), (.60, -1.04))): b.cord([(X + L * a[0], Y + H * a[1]), (X + L * c[0], Y + H * c[1])], .085 * s, wood, .06, z=.40, sub=0)
    for x0 in (-.5, .5): b.cord([(X + L * x0, Y - H * .80), (X + L * x0, Y)], .11 * s, wood, .07, z=.44, sub=0)
    X, Y = app(-3.9, 3.02, z); r = .42 * s; b.form([(X + r * (1.0 + .30 * math.cos(t)), Y - r * .56 + r * .62 * math.sin(t)) for t in np.linspace(0, 6.28, 24)], '#5a3a1c', .02, .05, .36, line=.012); b.form([(X - r * .9, Y - r * .30), (X - r * .82, Y - r * .85), (X + r * .1, Y - r * 1.14), (X + r * 1.0, Y - r * 1.18), (X + r * .82, Y - r * .56), (X + r * 1.0, Y + r * .06), (X, Y + r * .02)], '#b9863e', .22, .22, .38, line=.012); [b.cut([(X - r * (.7 - .5 * k), Y - r * (.80 + .12 * k)), (X - r * (.55 - .5 * k), Y - r * .40), (X - r * (.7 - .5 * k), Y - r * .02)], .016, .02, '#6e4a1c') for k in range(4)]
    for k in range(120): t = g.random() ** .6; b.blob(X + r * (1.0 + 1.5 * t), Y - r * .16 + g.uniform(-.22, .22) * r * (1.6 - t), .022 * s, g.choice(('#e8c060', '#d0a040', '#f0d488')), .02, z=.40, line=.003)
    X, Y = app(-1.5, 3.30, z)      # pieces of a pot
    for k, (x, y, w, a) in enumerate(((0, 0, .26, .2), (.42, .05, .16, -.6), (-.34, .06, .13, .9), (.18, .13, .09, 2.))): c = [(w * s * u, w * s * v) for u, v in ((-1, .1), (-.7, -.7), (-.1, -.95), (.3, -.55), (.55, -.75), (.95, -.1), (.2, .35))]; b.form([(X + x * s + p * math.cos(a) - q * math.sin(a), Y + y * s + p * math.sin(a) + q * math.cos(a)) for p, q in c], '#a8502c', .08, .08, .36, line=.010)
    return b


def m2_front(res): return ground(res, .5, bumps(3.86, (-7, .40, 2.2), (7, .35, 2.2)), ('#8a6428', '#c8a050', '#4c3410'), 27, 50, 10, WOOD_A)


# ------------------------------------------------------------------ 3. The rains: a singer at Kirat Sagar
def m3_hills(res):
    z = 9.; b = full(z, res, 31, -2.4, 2.4); s = 1 + z / D; f = crest(z, eased('mahoba_1', .75, 1.1), .02); b.crag(lambda x: f(-x), b.x0, b.x1, 1.6 * s, .42, WETG, 35, thick=.12, step=.03, scrub=(.40, RAINY)); return b


def m3_lake(res):
    z = 6.4; b = full(z, res, 32, -1.2, 4.0); s = 1 + z / D; b.form([(b.x0 + .02, .70 * s), (b.x1 - .02, .66 * s), (b.x1 - .02, 1.0 * s), (b.x0 + .02, 1.0 * s)], '#6f9a4a', .06, .06, .0, line=.012); woods(b, z, lambda x: .74, -7.9, 7.9, 60, 14, RAINY, (.36, .64), .10, .1); lake(b, s, .94, 3.9, ('#23525e', '#8fb8b4')); g = random.Random(4)
    for k in range(46):      # rings of the drops
        x, y = g.uniform(-7.6, 7.6), g.uniform(1.2, 2.4); r = g.uniform(.06, .15) * s * (.6 + .4 * (y - 1)); b.cut([(x * s + r * math.cos(t), y * s + r * .38 * math.sin(t)) for t in np.linspace(0, 6.28, 16)], .014, -.012, '#cfe6de', sub=0)
    pads(b, s, -7.6, 1.5, 1.5, 2.5, 40, 5); return b


def m3_tree(res):
    """A great old tree at the shore; it keeps the rain from those who listen."""
    z = 4.; b = full(z, res, 33, -4.7, 3.4); s = 1 + z / D; bark = '#5e4432'
    for x0, x1, w in ((3.4, 3.9, .62), (4.3, 4.2, .52), (5.1, 4.5, .44)): b.cord([(x0 * s, 2.7 * s), ((x0 * .6 + x1 * .4) * s, 1.5 * s), (x1 * s, .1 * s), ((x1 * .8 + .9) * s, -1.5 * s), ((x1 * 1.4 - 1.7) * s, -2.6 * s)], w * s, bark, .16, z=.10, sub=6, line=.014)
    for x, y in ((-.2, -1.5), (1.4, -2.1), (3.2, -2.4), (5.6, -2.3), (7.3, -1.8)): b.cord([(4.2 * s, -.7 * s), ((x + 4.2) / 2 * s, (y + .15) * s), (x * s, y * s)], .24 * s, bark, .10, .5, z=.14, sub=8, line=.012)
    for k in range(18): t = k / 17; x = -1.2 + 9.4 * t; y = -2.10 - 1.35 * math.sin(math.pi * min(1, .10 + t * .92)) + .2 * math.sin(k * 2.1); b.tree(x * s, (y + 1.32) * s, 1.62 * s, .94 * s, RAINY, 'mango', trunk=bark, seed=k + 50, z=.24 + .012 * k)
    return b


def m3_ground(res):
    z = 2.9; b = ground(res, z, bumps(2.42, (-6, .10, 2.6), (4, .22, 3.0)), ('#5a8a3c', '#a9c060', '#30541f'), 34, 90, 14, RAINY); s = 1 + z / D
    for x, y, w in ((-4.9, 3.0, .9), (-3.2, 3.62, .7)): b.form(curve([((x + w * u) * s, (y + v) * s) for u, v in ((-1, 0), (-.4, -.10), (.5, -.08), (1, .02), (.4, .11), (-.5, .10))], 6, True), lambda X, Y, d: lin('#3f6a70') + (lin('#a9c8c0') - lin('#3f6a70')) * smooth((np.sin(X * 6 + Y * 30) - .4) * 2)[..., None] * .6, -.01, .03, .38, line=.010)      # puddles
    return b


def m3_front(res):
    b = ground(res, .5, bumps(3.78, (-7, .50, 2.2), (7, .45, 2.2)), ('#2f5a26', '#6f9a44', '#183414'), 37, 70, 6, RAINY); [b.grass(x, 3.92, .8, 12, ('#0f3016', '#7fae4a'), .35, .4, int(x * 5)) for x in (-7.4, -6.5, -5.5, -4.4, 5.6, 6.5, 7.3)]; return b


# ------------------------------------------------------------------ 4. The roof of Paramardi's house, late in the evening
def m4_plain(res):
    z = 9.; b = full(z, res, 41, -1.4, 3.0); s = 1 + z / D; f = crest(z, eased('mahoba_4', 1.05, 1.7), .02); b.crag(f, b.x0, b.x1, 1.9 * s, .36, [('#2a2c4a', '#6a6a88', '#464a6a'), ('#2e2a46', '#7a6a80', '#524a68')], 45, thick=.10, step=.03, scrub=(.2, NWOOD)); return b


def m4_town(res):
    z = 6.8; b = ground(res, z, bumps(1.62, (-5, .1, 3)), ('#3c4458', '#6a6e80', '#222838'), 42, 30, 6, NWOOD, y0=-.8); s = 1 + z / D; g = random.Random(9); woods(b, z, lambda x: 1.52, -7.9, 7.9, 34, 24, NWOOD, (.42, .72), .25, .2); village(b, z, -4.6, 2.05, 2.2, 14, 12); village(b, z, .6, 2.1, 2.0, 17, 10)
    b.C[:] = np.where((b.C.sum(-1, keepdims=True) > .55), b.C * np.array((.26, .30, .48)), b.C); road(b, s, [(-7.8, 1.72, .30), (-5.6, 1.95, .5), (-2.4, 2.6, .9)], '#8a88a0')
    for k in range(9): x, y = g.uniform(-6.6, 2.4), g.uniform(1.75, 2.1); b.blob(x * s, y * s, .035 * s, '#ffb84a', .03, z=.95, line=0)      # lamps in a few houses
    return b


def m4_roof(res):
    """The parapet of the roof with its carved panels, and a slim pavilion with a flat roof."""
    z = 3.8; b = full(z, res, 43, -4.7, 4.7); s = 1 + z / D; st = ('#8f86a0', '#68607e', '#26202e'); y0 = 2.62; top = 1.56
    b.form([(b.x0 + .02, y0 * s), (b.x1 - .02, y0 * s), (b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], '#5e5670', .04, .03, .0, line=.012)
    for k in range(6): y = y0 + .10 + .30 * k * (1 + .12 * k); b.cut([(b.x0 + .05, y * s), (b.x1 - .05, y * s)], .014, .014, '#2a2434', sub=0)
    for q in range(-9, 10): b.cut([(q * .95 * s, y0 * s), (q * 1.55 * s, 4.68 * s)], .014, .014, '#2a2434', sub=0)
    b.form([(b.x0 + .02, top * s), (b.x1 - .02, top * s), (b.x1 - .02, y0 * s), (b.x0 + .02, y0 * s)], st[1], .10, .03, .10, line=.012); x = -8.0
    while x < 8.:
        b.form([((x + .06) * s, (top + .20) * s), ((x + .94) * s, (top + .20) * s), ((x + .94) * s, (y0 - .14) * s), ((x + .06) * s, (y0 - .14) * s)], st[0], .05, .03, .20, line=.012); c = ((x + .5) * s, (top + .53) * s); b.blob(*c, .11 * s, st[1], .05, z=.26, line=.010); [b.leaf(c[0] + .10 * s * math.cos(t), c[1] + .10 * s * math.sin(t), t, .22 * s, .13 * s, st[2], st[0], .04, .26) for t in np.arange(8) * .7854]; x += 1.0
    b.form([(b.x0 + .02, (top - .14) * s), (b.x1 - .02, (top - .14) * s), (b.x1 - .02, (top + .08) * s), (b.x0 + .02, (top + .08) * s)], st[0], .16, .05, .22, line=.014)
    for x in (3.3, 6.5): pillar(b, x * s, y0 * s, -2.1 * s, .46 * s, .42, st)
    b.form([(2.3 * s, -2.10 * s), (2.3 * s, -2.42 * s), (7.6 * s, -2.42 * s), (7.6 * s, -2.10 * s)], st[0], .16, .04, .60, line=.014); b.form([(2.0 * s, -2.36 * s), (2.35 * s, -2.66 * s), (7.6 * s, -2.66 * s), (7.8 * s, -2.36 * s)], st[1], .20, .06, .66, line=.014); [b.blob(x * s, -2.26 * s, .07 * s, '#8a5a6a', .05, z=.78, line=.008) for x in np.arange(2.5, 7.6, .36)]; return b


def m4_front(res):
    """In front: a low seat with cushions, which nobody uses, and a lamp on its stand."""
    z = .9; b = full(z, res, 47, 1.0, 4.7); s = 1 + z / D; X, Y = app(4.9, 3.72, z); w = 3.0 * s
    x, y = app(1.9, 3.80, z); b.form([(x - .30 * s, y), (x - .24 * s, y - .10 * s), (x + .24 * s, y - .10 * s), (x + .30 * s, y)], '#b8862e', .10, .05, .12, line=.012, gold=.6); b.cord([(x, y - .08 * s), (x, y - 1.30 * s)], .07 * s, '#b8862e', .08, z=.16, sub=0, gold=.6); [b.blob(x, y - q * s, .085 * s, '#d8a23a', .08, z=.20, line=.008, gold=.6) for q in (.35, .75, 1.12)]
    b.form(curve([(x - .24 * s, y - 1.42 * s), (x - .12 * s, y - 1.28 * s), (x + .12 * s, y - 1.28 * s), (x + .24 * s, y - 1.42 * s)], 5, True), '#c8963a', .14, .08, .20, line=.010, gold=.6); b.leaf(x, y - 1.40 * s, -1.57, .34 * s, .18 * s, '#ff7a14', '#ffb43c', .05, .26, False); b.leaf(x, y - 1.40 * s, -1.57, .20 * s, .09 * s, '#ffd45a', '#fff0b0', .04, .32, False)      # the lamp
    b.form([(X - w * .5, Y), (X - w * .5, Y - .26 * s), (X + w * .5, Y - .26 * s), (X + w * .5, Y)], '#6a3a22', .16, .04, .1, line=.014); b.form(curve([(X - w * .48, Y - .26 * s), (X - w * .48, Y - .50 * s), (X, Y - .55 * s), (X + w * .48, Y - .50 * s), (X + w * .48, Y - .26 * s)], 5, True), '#8a2430', .20, .14, .14, line=.014); b.form(curve([(X + w * .10, Y - .50 * s), (X + w * .12, Y - .92 * s), (X + w * .30, Y - 1.0 * s), (X + w * .46, Y - .92 * s), (X + w * .48, Y - .50 * s)], 6, True), '#d8c08c', .24, .24, .20, line=.014); [b.blob(X + w * u, Y - .13 * s, .06 * s, '#d8a23a', .05, z=.28, line=.008, gold=.6) for u in np.linspace(-.44, .44, 11)]
    return b


MIST = dict(high='#3a86a8', mid='#a9d6cc', low='#fbeac0'); AFTER = dict(high='#6a8a94', mid='#cfc6a2', low='#f0cc8c'); MONSOON = dict(high='#2c3a4c', mid='#5a7078', low='#b4bca4'); LATE_ = dict(high='#0e1234', mid='#3c3468', low='#c06a58')
SCENES = {
    'mahoba_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **MIST, sun=(4.6, -2.35, .42), clouds=((-4.2, -2.6, 2.4, .44, 6), (.2, -2.95, 1.7, .34, 5)))), ('hills', 8.8, m1_hills), ('lake', 6.8, m1_lake), ('dam', 4.4, m1_dam), ('ground', 2.9, m1_ground), ('front', .5, m1_front)],
        actors=[('birds', 7.6, person('bird', -1.6, -1.2, .55)), ('buffaloes', 5.6, group(person('beast', 1.6, 1.86, 1.5, what='buffalo', move='stand', scale=.74), person('beast', 3.65, 1.76, 1.4, what='buffalo', move='look', scale=.74, flip=True))), ('washer', 3.7, person('drawer', -3.1, 2.62, 1.65)), ('herd', 2.7, person('sitting', 4.7, 3.12, 1.85, flip=True, gear='farmhand')), ('second', 2.5, person('carrying', -1.55, 3.18, 1.88, flip=True, gear='lady')), ('first', 2.2, person('carrying', .05, 3.34, 1.96, flip=True))],
        frames=dict(birds=8, washer=4, first=8, second=8), move=dict(birds=dict(fps=7, go=[.13, -.015]), washer=dict(fps=1.6), first=dict(fps=6, go=[-.07, 0]), second=dict(fps=6, phase=.4, go=[-.07, 0])),
        cam=[[0, .6, -.05, 0], [.55, .1, 0, .5], [1, -.6, .05, .9]], dust=dict(n=30, y=[-1, 3], z=[2, 8], go=[.04, -.02], r=.018, a=.5, c='#fff6d4')),
    'mahoba_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **AFTER, clouds=((3.9, -2.75, 2.5, .46, 6), (-1.6, -3.0, 1.7, .34, 5)))), ('far', 9., m2_far), ('village', 5.6, m2_village), ('yard', 2.9, m2_yard), ('front', .5, m2_front)],
        actors=[('dog', 2.7, person('beast', .85, 3.02, 1.75, what='dog', move='sit', scale=.62))],
        frames=dict(dog=4), move=dict(dog=dict(fps=.8)),
        cam=[[0, -.6, 0, 0], [.55, -.1, 0, .6], [1, .35, .05, 1.1]], dust=dict(n=44, y=[0, 3.4], z=[1, 7], go=[.10, -.03], r=.022, a=.5, c='#f6dca4')),
    'mahoba_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **MONSOON, puff=('#8a98a4', '#3c4a5c'), clouds=((-5.2, -2.4, 3.4, .80, 6), (-1.6, -2.85, 3.0, .66, 5), (3.0, -2.6, 3.4, .74, 6)))), ('hills', 9., m3_hills), ('lake', 6.4, m3_lake), ('tree', 4., m3_tree), ('ground', 2.9, m3_ground), ('front', .5, m3_front)],
        actors=[('woman', 2.75, person('seated', 1.35, 3.00, 1.95, kind='villagerw', gear='lady', head=-2)), ('singer', 2.2, person('singer', 4.35, 3.28, 2.05, flip=True)), ('child', 2.4, person('seated', .55, 3.26, 1.95, gear='farmhand', size=.72, sp=2, head=-12)), ('old', 2.1, person('seated', -1.35, 3.36, 1.95, gear='elder', head=2))],
        frames=dict(singer=6), move=dict(singer=dict(fps=6)),
        cam=[[0, -.6, 0, 0], [.55, .1, 0, .6], [1, .6, .05, 1.1]], dust=dict(n=190, y=[-4, 4], z=[1.2, 9], go=[-1.1, 7.5], r=.010, a=.55, c='#dcecf0', rain=1)),
    'mahoba_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **LATE_, clouds=())), ('plain', 9., m4_plain), ('town', 6.8, m4_town), ('roof', 3.8, m4_roof), ('front', .9, m4_front)],
        actors=[('king', 2.8, person('gazing', -.65, 3.08, 2.35, flip=True)), ('guard', 2.6, person('aside', 3.0, 3.10, 1.90, flip=True, gear='chauhan'))],
        frames=dict(king=4), move=dict(king=dict(fps=.6)), light=dict(key=.50, fill=1.15, foot=.46, tint=(1., .70, .56), sky=(.42, .46, 1.)),
        cam=[[0, .5, 0, .3], [.55, 0, 0, .6], [1, -.6, -.1, 1.]], dust=dict(n=24, y=[-2, 3], z=[2, 7], go=[.02, -.02], r=.018, a=.5, c='#c8c4e8')),
}
