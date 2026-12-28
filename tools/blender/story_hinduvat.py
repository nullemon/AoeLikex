"""The guests of Hammira, 1299 to 1300: the scenes of the second story. What is known, what is ours: docs/story-scenes.md."""
from story_ranthambore import *

NIGHTR = [('#141c30', '#4c5a7c', '#2a3450'), ('#182036', '#58668a', '#303c5a')]
NSAND = [('#2a2430', '#7a6a70', '#4c424c'), ('#302830', '#8a7670', '#584a50')]
NWALL = ('#8c7c80', '#5c5058', '#241c26')


def torch(b, x, y, k=1., z=.5):
    """A torch in an iron ring on the wall."""
    b.cord([(x, y), (x + .02 * k, y - .42 * k)], .07 * k, '#4a2c18', .06, z=z, sub=0, line=.010); b.blob(x + .02 * k, y - .44 * k, .085 * k, '#2c1a10', .06, z=z + .02, line=.010)
    for q, w, h, c in ((0, .17, .52, '#e8641c'), (.01, .115, .38, '#f6a428'), (.0, .06, .22, '#fdeea0')): b.form(curve([(x + q - w * k, y - .52 * k), (x - w * .55 * k, y - (.52 + h * .5) * k), (x + .03 * k, y - (.50 + h) * k), (x + w * .75 * k, y - (.52 + h * .42) * k), (x + w * k, y - .54 * k), (x, y - .44 * k)], 5, True), c, .05, .05, z + .06 + .02 * h, line=.0)


# ------------------------------------------------------------------ 1. At the gate, a winter evening
COLDN = dict(high='#0d1530', mid='#2c3c66', low='#7c7a94')
def h1_sky(res):
    b = sky(res, **COLDN, clouds=()); s = 1 + 10.5 / D; g = random.Random(3)
    for k in range(60): b.blob(g.uniform(-8, 8) * s, g.uniform(-4.3, -.2) * s, g.uniform(.014, .034) * s, '#e8ecf4', .03, z=.05, line=0)
    return b
def h1_far(res): z = 9.; b = full(z, res, 4, -3., 3.); s = 1 + z / D; b.crag(crest(z, eased('ranthambore_4', .9, .9), .02), b.x0, b.x1, 2.2 * s, .44, NIGHTR, 6, thick=.10, step=.03); return b


def h1_gate(res):
    """The gate between the cliff and a wall of cut stone. Which stones of today's gates are so old, nobody told us: this one is plain and ours."""
    z = 5.6; b = full(z, res, 7, -4.7, 3.6); s = 1 + z / D; q = crest(z, bumps(1.6, (7.6, 5.2, 2.6)), .04); b.crag(q, 3.6 * s, b.x1, 3.2 * s, .60, NSAND, 8, thick=.16, step=.04, scrub=(.10, NWOODS)); b.crag(crest(z, lambda x: 1.98 - .03 * max(0, -4.5 - x), .04), b.x0, -1.2 * s, 3.55 * s, .46, NSAND, 9, thick=.14, step=.04, scrub=(.12, NWOODS))
    rampart(b, lambda x: 2.0 * s, -4.3 * s, .6 * s, 2.7 * s, .10, .50 * s, NWALL, courses=8, line=.012, foot=.2); bastion(b, -3.9 * s, 2.1 * s, 1.7 * s, 3.7 * s, .26, NWALL); bastion(b, 4.0 * s, 2.1 * s, 1.5 * s, 3.9 * s, .30, NWALL)
    x, y, w, h = 2.0 * s, 2.02 * s, 3.0 * s, 3.7 * s; b.form([(x - w * .5, y), (x - w * .5, y - h), (x + w * .5, y - h), (x + w * .5, y)], shaded(NWALL[0], x, w), .10, .03, .22, line=.014)
    n = 8; [b.form([(X - w * .05, y - h * .97), (X - w * .05, y - h * 1.06), (X, y - h * 1.12), (X + w * .05, y - h * 1.06), (X + w * .05, y - h * .97)], NWALL[0], .06, .04, .36, line=.010) for X in (x + w * (-.45 + .9 * k / (n - 1)) for k in range(n))]
    b.form([(x - w * .32, y), (x - w * .32, y - h * .60), (x - w * .42, y - h * .60), (x - w * .42, y - h * .72), (x + w * .42, y - h * .72), (x + w * .42, y - h * .60), (x + w * .32, y - h * .60), (x + w * .32, y)], '#a08c88', .08, .04, .34, line=.014)      # a gate of posts and a flat beam, as they built before the arch
    b.form([(x - w * .25, y), (x - w * .25, y - h * .60), (x + w * .25, y - h * .60), (x + w * .25, y)], lambda X, Y, d: lin('#3a1c0c') + (lin('#e89a3c') - lin('#3a1c0c')) * smooth(1 - ((X - x) / (w * .34)) ** 2 - ((Y - y + h * .16) / (h * .55)) ** 2)[..., None], .0, .02, .36, line=.012)      # torches burn inside
    for q_ in (-1, 1): X = x + q_ * w * .25; b.form([(X, y), (X, y - h * .60), (X + q_ * w * .13, y - h * .54), (X + q_ * w * .13, y + h * .03)], '#5a3420', .08, .02, .46, line=.012); [b.blob(X + q_ * w * u, y - h * v, .045 * s, '#8f8a80', .05, z=.56, line=.006) for u in (.04, .09) for v in (.10, .24, .38, .50)]
    torch(b, x - w * .62, y - h * .34, 1.1 * s, .5); torch(b, x + w * .60, y - h * .34, 1.1 * s, .6); return b


def h1_path(res):
    """The stone path that climbs to the gate."""
    z = 3.8; b = full(z, res, 9, .8, 4.7); s = 1 + z / D; g = random.Random(6); f = lambda x: 3.05 - .155 * (min(x, 1.2) + 7.2)
    for k in range(17):
        xa, xb = -8.1 + 1.0 * k * .98, -8.1 + 1.0 * (k + 1) * .98 + .02; y = f(xa + .5); q = lin(g.choice(('#8a7a80', '#9c8a88', '#786a74'))); b.form([(max(xa * s, b.x0 + .02), b.y1 - .02), (max(xa * s, b.x0 + .02), y * s), (min(xb * s, b.x1 - .02), y * s), (min(xb * s, b.x1 - .02), b.y1 - .02)], lambda X, Y, d, q=q, y=y: q * (1.08 - .5 * np.clip((Y / s - y) / 1.8, 0, 1))[..., None], .10, .04, .04 * k, line=.014)
        for v in (.34, .72, 1.1): b.cut([((xa + .06) * s, (y + v) * s), ((xb - .06) * s, (y + v + .03) * s)], .014, .016, '#2c2430', sub=0)
    return b
def h1_front(res): z = .6; b = full(z, res, 11, .6, 4.7); dark = [tuple(np.array(lin(c)) * .55 for c in q) for q in NSAND]; b.crag(crest(z, bumps(4.05, (-7.4, 1.5, 1.6), (7.4, 1.2, 2.0)), .05), b.x0, b.x1, 4.68, .55, dark, 12, thick=.16, step=.05, scrub=(.16, NWOODS)); return b


def led(x, y, k, i, flip=False, c=MONGOL):
    """A small sturdy horse, led by its bridle: the rider walks in front of it."""
    return ghur(GA, x, y, k, i, flip=flip, c=c, also=no_rider)


# ------------------------------------------------------------------ 2. The hall of Ranthambore
def hall_back(view, base=1.35, k=.8, tents=False, cols=SANDST):
    def make(res):
        z = 8.6; b = full(z, res, 21, -4.0, 3.2); s = 1 + z / D; b.crag(crest(z, eased(view, base, k), .02), b.x0, b.x1, 2.2 * s, .40, cols, 22, thick=.10, step=.03, scrub=(.20, SCRUBR)); return b
    return make
def hall_valley(tents):
    def make(res):
        z = 7.; b = ground(res, z, flat(1.55, .05), ('#9a8c4c', '#d8c680', '#605428'), 23, 60, 6, WOOD_A, y0=-1.0); s = 1 + z / D
        if tents:
            g = random.Random(4)
            for r in range(4):
                for q in range(12): x = -7.0 + 1.25 * q + .5 * (r % 2) + g.uniform(-.1, .1); tent(b, x * s, (1.78 + .15 * r) * s, .50 * s, .36 * s, g.choice(('#8a2a3a', '#4a5a7a', '#a8703a')), '#e8dcc0', .2 + .05 * r)
            for x in (-4.4, -.6, 3.2): b.cord([(x * s, 1.7 * s), ((x + .12) * s, 1.2 * s), ((x - .05) * s, .7 * s), ((x + .2) * s, .1 * s)], .10 * s, '#c8c4bc', .03, .2, z=.3, line=0)
        else: woods(b, z, lambda x: 1.62, -7.9, 7.9, 30, 5, WOOD_A, (.34, .60), .5, .3)
        return b
    return make


def hall(res):
    """Plain pillars, flat beams of stone, a low wall between them: after buildings of the 12th and 13th centuries in Rajasthan, but ours."""
    z = 4.4; b = full(z, res, 24, -4.7, 4.7); s = 1 + z / D; st = ('#c89a72', '#a3714c', '#4e3220'); fl = 1.95
    b.form([(b.x0 + .02, fl * s), (b.x1 - .02, fl * s), (b.x1 - .02, 2.36 * s), (b.x0 + .02, 2.36 * s)], st[0], .10, .03, .06, line=.012); [b.cut([(x * s, (fl + .05) * s), (x * s, 2.32 * s)], .02, .02, st[2], sub=0) for x in np.arange(-7.8, 8, .62)]; b.cord([(b.x0 + .02, fl * s), (b.x1 - .02, fl * s)], .16 * s, st[1], .07, z=.16, sub=0, line=.012)
    b.form([(b.x0 + .02, -4.6 * s), (b.x1 - .02, -4.6 * s), (b.x1 - .02, -2.55 * s), (b.x0 + .02, -2.55 * s)], '#8a5c3c', .06, .03, .04, line=.012); b.form([(b.x0 + .02, -3.05 * s), (b.x1 - .02, -3.05 * s), (b.x1 - .02, -2.55 * s), (b.x0 + .02, -2.55 * s)], st[1], .09, .03, .12, line=.012)
    for k in range(27): x = -7.8 + .6 * k; b.form([(x * s, -2.80 * s), ((x + .15) * s, -2.95 * s), ((x + .30) * s, -2.80 * s), ((x + .15) * s, -2.65 * s)], st[0], .05, .03, .20, line=.010)
    for x in (-6.7, -3.55, 3.55, 6.7):
        X = x * s; w = .62 * s; sh = shaded(st[0], X, w); y1 = -2.55 * s; y0 = 2.36 * s; h = y0 - y1; slab = lambda k, u, v, c, zz: b.form([(X - w * k / 2, y0 - h * u), (X - w * k / 2, y0 - h * v), (X + w * k / 2, y0 - h * v), (X + w * k / 2, y0 - h * u)], c, .12, .04, zz, line=.012)
        slab(1.5, 0, .07, st[1], .22); slab(1.2, .07, .12, sh, .24); slab(.92, .12, .82, sh, .22); [slab(1.10, v - .012, v + .012, st[1], .32) for v in (.16, .50, .78)]; [b.cut([(X + w * u, y0 - h * .19), (X + w * u, y0 - h * .47)], .018, .018, st[2], sub=0) for u in (-.2, .2)]; [b.cut([(X + w * u, y0 - h * .53), (X + w * u, y0 - h * .75)], .018, .018, st[2], sub=0) for u in (-.2, .2)]
        slab(1.2, .82, .87, st[1], .26); b.form([(X - w * 1.5, y1), (X - w * 1.4, y1 + h * .05), (X - w * .5, y1 + h * .13), (X + w * .5, y1 + h * .13), (X + w * 1.4, y1 + h * .05), (X + w * 1.5, y1)], sh, .16, .06, .28, line=.012)
    return b


def carpet(b, s, x0, x1, y0, y1, c='#8e2a2a', c2='#23406e', skew=.35):
    q = lambda m: [((x0 + m) * s, (y0 + m * .4) * s), ((x1 - m) * s, (y0 + m * .4) * s), ((x1 + skew - m) * s, (y1 - m * .4) * s), ((x0 - skew + m) * s, (y1 - m * .4) * s)]; b.form(q(0), c2, .03, .03, .10, line=.012, rim=(.05, '#d8a83a')); b.form(q(.28), c, .03, .03, .14, line=.010); n = int((x1 - x0) / .62)
    for k in range(n): x = x0 + .5 + (x1 - x0 - 1.) * k / (n - 1); y = (y0 + y1) / 2; [b.leaf(x * s, y * s, a, .15 * s, .09 * s, '#7a4a18', '#e8c070', .03, .18, False) for a in (0, 1.57, 3.14, 4.71)]


def hall_floor(c='#8e2a2a', x0=-4.6, x1=3.6):
    def make(res): z = 3.6; b = tiles(res, z, 2.34, ('#cda884', '#b58d68')); carpet(b, 1 + z / D, x0, x1, 2.72, 3.62, c); return b
    return make


def dais(res):
    """The low seat of the king: a broad bench with cushions, no throne of later courts."""
    z = 3.; b = full(z, res, 26, .4, 4.0); s = 1 + z / D; b.form([(-1.25 * s, 3.05 * s), (-1.25 * s, 2.42 * s), (1.25 * s, 2.42 * s), (1.25 * s, 3.05 * s)], '#8a4c26', .16, .04, .10, line=.014); b.cord([(-1.32 * s, 2.44 * s), (1.32 * s, 2.44 * s)], .13 * s, '#d8a03a', .06, z=.26, sub=0, line=.010, gold=.5); [b.form([((x - .16) * s, 2.94 * s), ((x - .16) * s, 2.60 * s), ((x + .16) * s, 2.60 * s), ((x + .16) * s, 2.94 * s)], '#c08a4a', .04, .03, .26, line=.010) for x in np.linspace(-1.0, 1.0, 5)]
    [b.form([((x - .13) * s, 3.24 * s), ((x - .10) * s, 3.05 * s), ((x + .10) * s, 3.05 * s), ((x + .13) * s, 3.24 * s)], '#6a3a1c', .12, .05, .12, line=.012) for x in (-1.1, 1.1)]; cushion(b, 0, 2.42 * s, 1.1 * s, .20 * s, '#a5241a', .20); cushion(b, -.92 * s, 2.26 * s, .27 * s, .52 * s, '#2f6a5c', .24); return b


def brass_lamp(b, x, y, k, z=.2, lit=False):
    b.form([(x + u * k, y - v * k) for u, v in ((-.28, 0), (-.20, .10), (-.05, .14), (-.05, 1.0), (-.26, 1.10), (.26, 1.10), (.05, 1.0), (.05, .14), (.20, .10), (.28, 0))], '#c08a34', .12, .05, z, line=.010, gold=.6)
    for v in (.35, .62, .86): b.cord([(x - .09 * k, y - v * k), (x + .09 * k, y - v * k)], .06 * k, '#d8a848', .05, z=z + .08, sub=0, line=.008, gold=.6)
    if lit:
        for q in (-.18, 0, .18): b.form(curve([(x + (q - .04) * k, y - 1.12 * k), (x + q * k, y - 1.36 * k), (x + (q + .04) * k, y - 1.12 * k)], 5, True), '#fbd060', .04, .03, z + .12, line=0)


def h2_side(res):
    """A lamp of brass, a jug, a parrot in its cage of cane."""
    z = 2.6; b = full(z, res, 27, -4.2, 4.6); s = 1 + z / D; brass_lamp(b, 6.55 * s, 3.45 * s, 1.25 * s); vessel(b, 5.75 * s, 3.55 * s, .22 * s, '#b5763a', .2); x, y, r = -6.35 * s, -.62 * s, .52 * s
    b.cord([(x, -4.1 * s), (x, y - r * 1.5)], .03 * s, '#4a2c18', .03, z=.1, sub=0, line=.006); q = lambda u: [(x + r * u * math.sin(t), y - r * 1.45 * math.cos(t) if math.cos(t) > 0 else y - r * .72 * math.cos(t)) for t in np.linspace(0, 3.14, 14)]
    b.form(curve([(x - .16 * r, y + .50 * r), (x - .22 * r, y + .05 * r), (x - .08 * r, y - .50 * r), (x + .16 * r, y - .56 * r), (x + .34 * r, y - .36 * r), (x + .18 * r, y - .22 * r), (x + .12 * r, y + .16 * r), (x - .10 * r, y + 1.0 * r)], 5, True), '#4c9a3c', .08, .06, .10, line=.010); b.leaf(x + .20 * r, y - .42 * r, .2, .22 * r, .14 * r, '#a5241a', '#e84a2a', .04, .22, False); b.blob(x + .12 * r, y - .42 * r, .035 * r, '#140c08', .03, z=.24, line=0); b.cord([(x - .8 * r, y + .22 * r), (x + .8 * r, y + .22 * r)], .05 * r, '#7a5228', .03, z=.12, sub=0, line=.006)
    for u in (-1, -.62, -.22, .22, .62, 1): b.cord(q(u), .030 * s, '#d8b06a', .04, z=.24, sub=3, line=.006)
    for v, w in ((.72, 1.0), (.0, 1.0), (-.72, .86)): b.cord([(x - r * w, y + r * v), (x + r * w, y + r * v)], .038 * s, '#b88a48', .04, z=.28, sub=0, line=.006)
    return b


# ------------------------------------------------------------------ 3. Night over the camp
HALFM = dict(high='#0a1028', mid='#1c2a50', low='#4a5478')
def h3_sky(res):
    b = sky(res, **HALFM, clouds=()); s = 1 + 10.5 / D; g = random.Random(7); [b.blob(g.uniform(-8, 8) * s, g.uniform(-4.3, .2) * s, g.uniform(.014, .034) * s, '#e8ecf4', .03, z=.05, line=0) for k in range(70)]
    x, y, r = -4.6 * s, -2.5 * s, .52 * s; b.form([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(-1.57, 1.57, 22)] + [(x + .10 * r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(1.57, -1.57, 14)], '#f4ecd0', .08, .10, .08, line=.010); return b      # a half moon
def h3_far(res): z = 9.; b = full(z, res, 31, -2.6, 2.6); s = 1 + z / D; b.crag(crest(z, eased('hinduvat_3', .55, 1.9), .02), b.x0, b.x1, 1.5 * s, .40, NIGHTR, 32, thick=.10, step=.03); return b


def h3_camp(res):
    """The camp in the mouth of the valley: rows of pale tents, a ditch, a fence of sharpened stakes that burns in two places."""
    z = 7.; b = ground(res, z, flat(.72, .04), ('#2c3040', '#6a6a70', '#181c2a'), 33, 20, 0, NWOODS, y0=-.8); s = 1 + z / D; g = random.Random(9)
    for r in range(5):
        y = .98 + .22 * r
        for q in range(9 + r):
            x = (q - (8 + r) / 2) * (1.02 - .03 * r) + .2 * (r % 2) + g.uniform(-.06, .06); fallen = (r, q) in ((3, 2), (4, 9), (2, 6))
            if fallen: b.form(curve([((x - .42) * s, y * s), ((x - .20) * s, (y - .16) * s), ((x + .05) * s, (y - .07) * s), ((x + .28) * s, (y - .20) * s), ((x + .46) * s, y * s)], 4, True), '#8a8478', .05, .05, .3, line=.010)
            else: tent(b, x * s, y * s, (.52 + .03 * r) * s, (.36 + .025 * r) * s, '#a8a49c', '#d0c8b4', .2 + .05 * r)
    f = lambda x: 2.12 - .010 * x * x; xs = np.linspace(-6.4, 6.4, 92); b.cord([(x * s, (f(x) + .16) * s) for x in xs[::6]], .20 * s, '#0c0e18', -.04, z=.42, line=0)      # the ditch
    for k, x in enumerate(xs): h = .30 + .05 * (k % 3); y = f(x); b.form([((x - .055) * s, y * s), ((x - .05) * s, (y - h) * s), (x * s, (y - h - .10) * s), ((x + .05) * s, (y - h) * s), ((x + .055) * s, y * s)], ('#5a4638', '#6a5444')[k % 2], .06, .04, .50, line=.010)
    b.cord([(x * s, (f(x) - .16) * s) for x in xs[::6]], .05 * s, '#3c2c22', .04, z=.58, line=.006)
    for x in (-3.4, 2.7): [fire(b, s, x + q * .42, f(x) - .04, r_, .62) for q, r_ in ((-1, .22), (0, .34), (1, .24))]; carved_smoke(b, x * s, (f(x) - .62) * s, 1.9 * s, .8 * s, .46, ('#6a5a62', '#2c3048'), int(x + 9))
    return b


def h3_lights(res):
    """Lines of torches come down from both sides; nobody is seen but the small lights."""
    z = 6.2; b = full(z, res, 34, -1.6, 3.2); s = 1 + z / D; q = crest(z, bumps(2.9, (-8.0, 3.0, 2.6), (8.0, 2.9, 2.6)), .03); b.crag(q, b.x0, b.x1, 3.1 * s, .40, NSAND, 35, thick=.12, step=.03, scrub=(.24, NWOODS))
    for pts in (((-7.4, .55), (-6.4, 1.05), (-5.4, 1.75), (-4.7, 2.25)), ((-7.6, 1.5), (-6.4, 2.0), (-5.4, 2.5)), ((7.4, .65), (6.3, 1.15), (5.4, 1.8), (4.7, 2.3)), ((7.6, 1.6), (6.5, 2.1), (5.5, 2.55))):
        for t in np.linspace(0, 1, 9): p = np.array(pts); u = np.linspace(0, 1, len(p)); x, y = np.interp(t, u, p[:, 0]), np.interp(t, u, p[:, 1]); b.blob(x * s, y * s, .10 * s, '#e8741c', .05, z=.6, line=0); b.form(curve([((x - .045) * s, (y + .03) * s), ((x + .01) * s, (y - .20) * s), ((x + .05) * s, (y + .03) * s)], 4, True), '#fcd468', .05, .03, .66, line=0)
    return b
def h3_ground(res): return ground(res, 3., bumps(2.72, (-6, .22, 2.6), (5.4, .30, 2.4)), ('#34303c', '#7a6c68', '#1c1a26'), 36, 70, 22, NWOODS)
def h3_front(res): z = .6; b = full(z, res, 37, 1.6, 4.7); dark = [tuple(np.array(lin(c)) * .5 for c in q) for q in NSAND]; b.crag(crest(z, bumps(4.05, (-7.3, .9, 1.5), (7.2, 1.0, 1.7)), .05), b.x0, b.x1, 4.68, .5, dark, 38, thick=.16, step=.05, scrub=(.20, NWOODS)); return b


# ------------------------------------------------------------------ 4. The price
def h4_hills(res): z = 9.; b = full(z, res, 41, -3.4, 2.6); s = 1 + z / D; b.crag(crest(z, eased('hinduvat_4', .95, .42), .02), b.x0, b.x1, 1.8 * s, .40, SANDST, 42, thick=.10, step=.03, scrub=(.26, SCRUBR)); return b
def h4_village(res):
    z = 6.2; b = ground(res, z, flat(1.72, .04), ('#a88048', '#dcb87c', '#6c4c26'), 43, 40, 6, DRYC, y0=-3.0); s = 1 + z / D
    for x, y, w, h, c, d, k in ((-6.3, 2.0, 2.5, 1.35, '#c08c5c', .3, 1), (-3.2, 1.92, 2.1, 1.20, '#b57f50', -.3, 2), (.2, 1.9, 2.0, 1.15, '#c8966a', .3, 3), (5.9, 1.98, 2.6, 1.35, '#b98658', -.35, 4)): m2_house(b, s, x, y, w, h, c, d, k, 'thatch')
    for x, r in ((-4.75, .30), (-4.2, .24), (4.1, .32)): b.form(curve([((x - r * .8) * s, 2.12 * s), ((x - r) * s, 1.55 * s), ((x - r * .5) * s, 1.05 * s), ((x + r * .5) * s, 1.05 * s), ((x + r) * s, 1.55 * s), ((x + r * .8) * s, 2.12 * s)], 4), shaded('#c49a6a', x * s, 2 * r * s), .20, r * .7 * s, .4, line=.012); b.form([((x - r * .7) * s, 1.06 * s), (x * s, .72 * s), ((x + r * .7) * s, 1.06 * s)], '#a8864a', .10, .06, .55, line=.012)      # bins of clay for the grain
    return b


def h4_tree(res):
    """The neem under which the officer sits, and the well with its wooden wheel."""
    z = 4.; b = full(z, res, 44, -4.7, 3.6); s = 1 + z / D; b.tree(-5.2 * s, 2.7 * s, 6.2 * s, 2.35 * s, ('#24401c', '#5f8638', '#a9b858'), 'mango', trunk='#6a4a30', seed=6, z=.1); x, y = 5.4 * s, 2.72 * s
    b.form(curve([(x - .75 * s, y), (x - .78 * s, y - .42 * s), (x, y - .52 * s), (x + .78 * s, y - .42 * s), (x + .75 * s, y), (x, y + .12 * s)], 4, True), '#a8845c', .18, .10, .16, line=.014); b.blob(x, y - .43 * s, .64 * s, '#1c140e', -.02, .11 * s, z=.30, line=.010); [b.cord([(x + q * .66 * s, y - .30 * s), (x + q * .60 * s, y - 1.62 * s)], .11 * s, '#7a5230', .08, z=.34, sub=0, line=.010) for q in (-1, 1)]; b.cord([(x - .72 * s, y - 1.60 * s), (x + .72 * s, y - 1.60 * s)], .10 * s, '#8a6038', .08, z=.40, sub=0, line=.010)
    b.cord([(x + .30 * s * math.cos(t), y - 1.42 * s + .30 * s * math.sin(t)) for t in np.linspace(0, 6.28, 22)], .07 * s, '#9a6c3c', .06, z=.44, sub=0, line=.008); [b.cord([(x - .28 * s * math.cos(t), y - 1.42 * s - .28 * s * math.sin(t)), (x + .28 * s * math.cos(t), y - 1.42 * s + .28 * s * math.sin(t))], .04 * s, '#9a6c3c', .05, z=.42, sub=0, line=.006) for t in (0, 1.05, 2.1)]; b.cord([(x + .30 * s, y - 1.40 * s), (x + .30 * s, y - .46 * s)], .022 * s, '#d8c090', .03, z=.46, sub=0, line=.005); return b


def h4_ground(res):
    z = 3.; b = ground(res, z, bumps(2.55, (-5.6, .14, 2.8), (6, .12, 2.)), ('#b8874a', '#e6c088', '#775228'), 45, 60, 24, DRYC); s = 1 + z / D
    for x, y, r in ((-3.55, 3.06, .30), (-3.05, 3.12, .27), (-3.35, 2.80, .25)): b.form(curve([((x - r) * s, y * s), ((x - r * 1.05) * s, (y - r * .9) * s), ((x - r * .35) * s, (y - r * 1.55) * s), ((x + r * .35) * s, (y - r * 1.55) * s), ((x + r * 1.05) * s, (y - r * .9) * s), ((x + r) * s, y * s)], 5), '#c8a878', .20, r * .6 * s, .4, line=.012); b.leaf(x * s, (y - r * 1.45) * s, -1.57, .20 * s, .16 * s, '#8a6a40', '#dcc090', .05, .56, False)
    return b


def cot(res):
    """The officer's cot: four turned legs, a net of cord."""
    z = 2.75; b = full(z, res, 46, 1.4, 4.0); s = 1 + z / D; b.form([(-6.35 * s, 3.02 * s), (-6.35 * s, 2.86 * s), (-4.15 * s, 2.86 * s), (-4.15 * s, 3.02 * s)], '#8a5a30', .10, .05, .2, line=.012); [b.cut([((-6.2 + .16 * k) * s, 2.88 * s), ((-6.12 + .16 * k) * s, 3.0 * s)], .018, .018, '#e8d4a4', sub=0) for k in range(13)]; [b.form([((x - .09) * s, 3.45 * s), ((x - .06) * s, 3.2 * s), ((x - .10) * s, 3.02 * s), ((x - .08) * s, 2.76 * s), ((x + .08) * s, 2.76 * s), ((x + .10) * s, 3.02 * s), ((x + .06) * s, 3.2 * s), ((x + .09) * s, 3.45 * s)], '#7a4a24', .12, .06, .26, line=.012) for x in (-6.25, -4.25)]; return b
def h4_front(res): return ground(res, .5, bumps(3.98, (-7, .30, 2.), (7, .34, 2.)), ('#7a5428', '#c49450', '#442c12'), 47, 70, 14, DRYC)


DUSTL = dict(high='#5a7c98', mid='#d8bc90', low='#fbd090'); MORN = dict(high='#3f86a8', mid='#b8d4c0', low='#fbe6b4')
SCENES = {
    'hinduvat_1': dict(
        boards=[('sky', 10.5, h1_sky), ('far', 9., h1_far), ('gate', 5.6, h1_gate), ('path', 3.8, h1_path), ('front', .6, h1_front)],
        actors=[('king', 4.4, group(person('torchman', 3.45, 1.98, 1.62, flip=True), person('stands', 2.15, 1.98, 1.70, gear='hammira', arms='wide', flip=True, head=2))), ('shah', 3.5, person('stands', .35, 2.16, 1.85, gear='guest', kind='archer', arms='heart', team=MONGOL, sp=14, head=10)), ('horse1', 3.2, led(-1.45, 2.42, 1.48, 2)), ('man2', 2.9, walker('archer', 'walk', -3.05, 2.72, 1.90, 'guest', '#7a5a2a', i0=2)), ('horse2', 2.6, led(-4.75, 2.98, 1.62, 6, c='#7a5a2a')), ('man3', 2.2, walker('archer', 'walk', -6.35, 3.32, 2.05, 'guest', '#4a3a5a', i0=5))],
        frames=dict(man2=8, man3=8, horse1=8, horse2=8), move=dict(man2=dict(fps=5), man3=dict(fps=5), horse1=dict(fps=5), horse2=dict(fps=5)), light=dict(key=.46, fill=.9, foot=.6, tint=(.86, .80, .96), sky=(.44, .54, .95)), torches=[(.35, .3, 4.6, 190.), (3.9, .3, 4.4, 190.), (2., 1., 4.9, 120.)],
        cam=[[0, -.5, .15, 0], [.55, .1, .05, .6], [1, .6, -.1, 1.2]], dust=dict(n=26, y=[-1.5, 1.5], z=[3, 6], go=[.02, .06], r=.020, a=.7, c='#ffb45a')),
    'hinduvat_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **MORN, clouds=((-3.6, -1.6, 2.0, .34, 5), (3.9, -1.9, 2.0, .34, 6)))), ('hills', 8.6, hall_back('ranthambore_4')), ('valley', 7., hall_valley(False)), ('hall', 4.4, hall), ('floor', 3.6, hall_floor()), ('dais', 3., dais), ('side', 2.6, h2_side)],
        actors=[('messenger', 3.9, person('stands', 6.35, 2.62, 1.80, gear='envoy', arms='before', flip=True, head=4)), ('ministers', 3.3, group(person('counsel', -5.75, 3.02, 1.92, gear='minister', bow=6), person('counsel', -4.45, 3.06, 1.90, gear='bhamashah', bow=8))), ('letter', 2.7, person('stands', -3.05, 3.30, 2.02, gear='minister', arms='show', holds='letter', team=SAFFRON, sp=8, head=2)), ('king', 2.75, person('seated', .10, 2.62, 1.98, gear='hammira', hands=((.23, .15, .30), (.34, -.14, .72)), team=MAIN, sp=-1, head=0)), ('shah', 2.5, person('stands', 3.05, 3.36, 2.06, gear='guest', kind='archer', arms='before', team=MONGOL, flip=True, sp=6, head=20, breath=.5))],
        frames=dict(shah=4), move=dict(shah=dict(fps=1.1)), light=dict(fill=1.6), cam=[[0, .5, 0, 0], [.55, 0, 0, .6], [1, -.5, -.05, 1.1]], dust=dict(n=34, y=[-2, 3], z=[2, 7], go=[.03, -.03], r=.020, a=.6, c='#fff0c4')),
    'hinduvat_3': dict(
        boards=[('sky', 10.5, h3_sky), ('far', 9., h3_far), ('camp', 7., h3_camp), ('lights', 6.2, h3_lights), ('ground', 3., h3_ground), ('front', .6, h3_front)],
        actors=[('foot', 2.7, group(walker('swordsman', 'walk', 1.1, 3.18, 1.75, 'ranfoot', MAIN, i0=1), walker('swordsman', 'walk', 3.0, 3.10, 1.72, 'ranfoot', '#d9861e', i0=4), walker('swordsman', 'walk', 4.9, 3.06, 1.70, 'ranfoot', MAIN, i0=6))), ('shah', 2.2, ghur(GA, -2.6, 3.42, 1.95, 0, 'idle', flip=False, c=MONGOL, gear='guest'))],
        frames=dict(foot=8, shah=8), move=dict(foot=dict(fps=9, go=[.05, 0]), shah=dict(fps=2.5)), light=dict(key=.40, fill=.85, foot=.55, tint=(.80, .84, 1.), sky=(.42, .52, .98)), torches=[(-3.4, 1.3, 6.2, 260.), (2.7, 1.3, 6.2, 260.), (-3., 3.0, 1.6, 40.)],
        cam=[[0, .5, .1, 0], [.55, .1, .1, .6], [1, -.4, .1, 1.1]], dust=dict(n=40, y=[-.5, 2.4], z=[3, 7], go=[.03, .10], r=.022, a=.8, c='#ff9a3c')),
    'hinduvat_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **DUSTL, sun=(3.4, -1.3, .44), clouds=((.2, -2.7, 2.2, .34, 6), (5.6, -3.1, 1.8, .30, 5)))), ('hills', 9., h4_hills), ('village', 6.2, h4_village), ('tree', 4., h4_tree), ('ground', 3., h4_ground), ('cot', 2.75, cot), ('front', .5, h4_front)],
        actors=[('riders', 4.9, group(*[raj(x, 2.42, 1.30, k * 3 % 8, 'rajput', ('#b3261a', '#d98a1e', '#b3261a')[k], flip=False) for k, x in enumerate((-.9, 1.1, 3.1))])), ('officer', 2.7, person('seated', -5.25, 3.06, 1.92, gear='bhamashah', sp=10, head=6)), ('farmer', 2.6, person('stands', -2.05, 3.30, 1.95, gear='elder', arms='before', holds='bag', flip=True, sp=12, head=-4)), ('farmer2', 2.45, person('waiting', -.45, 3.42, 1.95, kind='villager', gear='farmhand', flip=True)), ('woman', 2.0, person('waiting', 3.55, 3.62, 2.25, kind='villagerw', gear='villagerw', flip=True))],
        frames=dict(riders=8), move=dict(riders=dict(fps=7, go=[.06, 0])), light=dict(tint=(1., .80, .56)), cam=[[0, .5, 0, 0], [.55, 0, 0, .5], [1, -.5, .05, .9]], dust=dict(n=44, y=[0, 3.4], z=[1, 6], go=[.07, -.02], r=.022, a=.55, c='#ffe0a4')),
}
