"""Haldighati, 18 June 1576: the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md.
A scene lists its boards from the back to the front: (name, depth, f(res) -> Board). app(x, y, z) turns a place on the picture into the place on a board at depth z."""
import json, os
from story_carve import *

D = 18.
app = lambda x, y, z: (x * (1 + z / D), y * (1 + z / D))
YELLOW = [('#5e2c0e', '#e9b030', '#b06f18'), ('#5a290f', '#dba22c', '#9d5c18'), ('#6b3a14', '#f0cb5a', '#c48a24'), ('#5c2a12', '#d58d36', '#94501f')]      # crushed, the rock is as yellow as turmeric, haldi: hence the name
MAUVE = [('#3c3a58', '#a99bb8', '#76709a'), ('#3f3c56', '#bda9b4', '#857a98'), ('#36405c', '#98a6bf', '#68799c')]
OCHRE = [('#6b4a1c', '#e2c27a', '#b58d44'), ('#64431b', '#d6b064', '#a67c38')]
SCRUB = ('#1d3318', '#567a34', '#b0b356')
LEAVES = ('#0f2c1c', '#2f6f3a', '#8fb04a')


def bumps(*p):
    """A crest line in the measure of the picture: base, then (place, height, width) of every rise."""
    base, *q = p; return lambda x: base - sum(h * math.exp(-((x - c) / w) ** 2) for c, h, w in q)


HORIZON = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'story_skylines.json')))


def horizon(name, base):
    """The measured line of the real hills (tools/story_skyline.py) over the width of the stage, three times as high as it is, since otherwise a carver could not show it."""
    d = np.array(HORIZON[name]['degrees']); xs = np.linspace(-7.6, 7.6, len(d)); return lambda x: base - .72 * float(np.interp(x, xs, d))


def river(b, z, pts, water=('#2f6f8a', '#8fc4c4'), soft=None):
    """A river lying in the plain: pts are (x, y, half its width) in the measure of the picture. A sandy bank on both sides and a few lines of current."""
    s = 1 + z / D; q = np.array(curve([(a, c) for a, c, _ in pts], 8)); w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(pts)), [p[2] for p in pts]); rim = lambda k: [(x * s, (y - v * k) * s) for (x, y), v in zip(q, w)] + [(x * s, (y + v * k) * s) for (x, y), v in list(zip(q, w))[::-1]]
    if soft:      # soft: the colours of sand and of the land. The bank runs out in uneven tongues of sand, with grass on them
        g = random.Random(5); u = np.linspace(0, 1, len(q))
        for k, (c, m) in enumerate(((soft[0], 3.3), (soft[1], 2.3))):
            e = [[m * (1 + .38 * math.sin(t * 41 + 2 * k + n) * math.sin(t * 17 + n) + .16 * math.sin(t * 97 + n)) for t in u] for n in (0, 3)]; b.form([(x * s, (y - v * a) * s) for (x, y), v, a in zip(q, w, e[0])] + [(x * s, (y + v * a) * s) for (x, y), v, a in list(zip(q, w, e[1]))[::-1]], c, .015, .12, .30 + .004 * k, line=0)
        for k in range(130): n = g.randrange(len(q)); x, y = q[n]; t = g.choice((-1, 1)) * g.uniform(1.1, 3.2); b.grass(x * s + g.uniform(-.1, .1), (y + w[n] * t) * s, g.uniform(.08, .20) * s, 7, g.choice(soft[2:]), .34, .6, k)
        for k in range(26): n = g.randrange(len(q)); x, y = q[n]; r = g.uniform(.03, .07) * s; b.blob(x * s, (y + w[n] * g.choice((-1, 1)) * g.uniform(1.1, 2.2)) * s, r, soft[1], .04, r * .6, z=.33, line=.006)
    else: b.form(rim(1.9), '#e6cf98', .02, .03, .30, line=.006)
    b.form(rim(1.), lambda X, Y, d: lin(water[0]) + (lin(water[1]) - lin(water[0])) * (.5 + .5 * np.sin(Y * 60 + 2 * np.sin(X * 3)))[..., None] * .6, -.01, .03, .31, line=.010)


def village(b, z, x, y, k, seed=0, n=9):
    """Flat-roofed houses of mud and stone, one behind the other; what stood at Khamnor in 1576 is not known."""
    g = random.Random(seed); s = 1 + z / D
    for q in range(n):
        X, Y = (x + k * g.uniform(-1, 1)) * s, (y - k * .22 * (1 - q / n)) * s; w, h = k * g.uniform(.24, .40) * s, k * g.uniform(.20, .34) * s; c = g.choice(('#e8dcc0', '#d8b684', '#c99a62', '#efe6d0')); b.form([(X - w / 2, Y), (X - w / 2, Y - h), (X + w / 2, Y - h), (X + w / 2, Y)], lambda A, B_, d, c=c, X=X, w=w: lin(c) * (.72 + .36 * smooth((X + w * .3 - A) / (w * .5)))[..., None], .05, .02, .32 + .02 * q, line=.009)
        b.form([(X - w * .56, Y - h * .92), (X - w * .56, Y - h * 1.08), (X + w * .56, Y - h * 1.08), (X + w * .56, Y - h * .92)], c, .05, .02, .34 + .02 * q, line=.007); b.form([(X - w * .10, Y), (X - w * .10, Y - h * .48), (X + w * .10, Y - h * .48), (X + w * .10, Y)], '#2f1a10', 0, .02, .35 + .02 * q, line=0)


def crest(z, f, wave=0., n=2.):
    """The same line on a board at depth z."""
    s = 1 + z / D; return lambda x: s * (f(x / s) + wave * (math.sin(x * n) + .5 * math.sin(x * n * 2.3 + 1)))


def full(z, res, seed=1, y0=-4.7, y1=4.7, x=8.2): s = 1 + z / D; return Board(-x * s, y0 * s, x * s, y1 * s, res, seed)


def sky(res, high='#1d4a78', mid='#6fa7ad', low='#f0d79a', sun=None, clouds=(), z=10.5, puff=('#e9dfc6', '#8fa2b4')):
    b = full(z, res); s = 1 + z / D; x0, x1, y0, y1 = b.x0 + .02, b.x1 - .02, b.y0 + .02, b.y1 - .02
    def col(X, Y, d):
        v = np.clip((Y / s + 3.9) / 4.6, 0, 1)[..., None]; k1, k2 = smooth(v * 2), smooth(v * 2 - 1); c = lin(high) * (1 - k1) + lin(mid) * k1; c = c * (1 - k2) + lin(low) * k2; return c * (1 + .018 * np.sin(Y * 23 + 1.5 * np.sin(X * .9)))[..., None]      # broad strokes of a brush
    b.form([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, .05, .05, 0, line=0)
    if sun:
        x, y = app(*sun[:2], z); r = sun[2] * s
        for k in range(32): a = 6.2832 * k / 32; L = r * (1.55 if k % 2 else 1.95); w = r * .085; b.form([(x + r * 1.12 * math.cos(a - w / r), y + r * 1.12 * math.sin(a - w / r)), (x + L * math.cos(a), y + L * math.sin(a)), (x + r * 1.12 * math.cos(a + w / r), y + r * 1.12 * math.sin(a + w / r))], '#f2b431', .05, .04, .05, line=.008, gold=.25)
        b.blob(x, y, r * 1.04, '#a5301a', .05, z=.05); b.blob(x, y, r * .95, '#f8c948', .12, z=.08, gold=.3)
    for k, (cx, cy, w, h, n) in enumerate(clouds): X, Y = app(cx, cy, z); b.cloud(X, Y, w * s, h * s, n, puff, seed=k)
    return b


def ground(res, z, f, cols, seed=1, tufts=0, stones=0, c=SCRUB, y1=4.7, y0=-1.5):
    """A strip of open earth: long low swells, tufts of dry grass, small stones."""
    b = full(z, res, seed, y0, y1); s = 1 + z / D; g = random.Random(seed); top = crest(z, f, .015, 1.7); xs = np.linspace(b.x0 + .02, b.x1 - .02, 90); a, m, d_ = (lin(q) for q in cols)
    for k in range(5):
        off = .26 * k * s * (1 + .5 * k); line = [(x, top(x) + off + (.05 * math.sin(x * (1.1 + .3 * k) + k * 2) * s if k else 0)) for x in xs]
        def col(X, Y, d, k=k): v = smooth(d / (.45 + .2 * k)); q = m * (1 - v[..., None]) + a * v[..., None]; return (q * (1 - .09 * k)) * (1 + .05 * np.sin(X * 9 + 6 * np.sin(Y * 5)))[..., None]
        b.form([*line, (xs[-1], b.y1 - .02), (xs[0], b.y1 - .02)], col, .10, .22, .06 * k, line=.012 if k == 0 else .006, edge='#4a2a12' if k == 0 else d_)
    for k in range(stones): x = g.uniform(b.x0, b.x1); y = top(x) + g.uniform(.12, 1.8) * s; r = g.uniform(.05, .13) * s; b.form([(x - r, y), (x - r * .7, y - r * .7), (x + r * .1, y - r * .95), (x + r * .8, y - r * .5), (x + r, y)], lambda X, Y, d, y=y, r=r: lin('#8a5a2a') + (lin('#ecc878') - lin('#8a5a2a')) * smooth((y - Y) / r)[..., None], r * .8, r * .4, line=.01)
    for k in range(tufts): x = g.uniform(b.x0, b.x1); y = top(x) + g.uniform(.05, 1.7) * s; b.grass(x, y, g.uniform(.16, .34) * s, 8, ('#5b4a1a', '#d9bd62') if k % 3 else ('#33491d', '#8b9a45'), None, .6, k)
    return b


# ------------------------------------------------------------------ things on boards
def tent(b, x, y, w, h, c1, c2, z=.1, flag=None):
    """A ridge tent seen from its long side, with a scalloped valance, as in paintings of Akbar's camps."""
    n = 8; b.form([(x - w / 2, y), (x - w / 2, y - h * .52), (x + w / 2, y - h * .52), (x + w / 2, y)], lambda X, Y, d: np.where((np.floor((X - x + w / 2) / w * n) % 2 < 1)[..., None], lin(c1), lin(c2)) * (.8 + .2 * np.sin((X - x) / w * n * math.pi) ** 2)[..., None], .06, .03, z, line=.012)
    b.form([(x - w * .11, y), (x - w * .10, y - h * .34), (x, y - h * .43), (x + w * .10, y - h * .34), (x + w * .11, y)], '#2a130c', .0, .05, z + .02, line=0)
    b.form([(x - w * .58, y - h * .50), (x - w * .36, y - h), (x + w * .36, y - h), (x + w * .58, y - h * .50)], lambda X, Y, d: np.where((np.floor((X - x + w / 2) / w * n + 40) % 2 < 1)[..., None], lin(c1), lin(c2)) * (.75 + .5 * np.clip((y - Y) / h - .4, 0, 1))[..., None], .09, .07, z + .05, line=.012)
    for k in range(n): u = x - w * .58 + w * 1.16 * (k + .5) / n; b.blob(u, y - h * .485, w * .072, c1 if k % 2 else '#e8b13a', .03, h * .07, z + .10, .008)
    for k in (-1, 1): b.blob(x + k * w * .36, y - h * 1.04, h * .05, '#f0b838', .05, z=z + .1, line=.006, gold=.8)
    if flag: b.cord([(x, y - h), (x, y - h * 1.75)], .035, '#5a2f16', .03, z=z + .02, sub=0); b.form([(x, y - h * 1.75), (x + w * .42, y - h * 1.60), (x, y - h * 1.42)], flag, .03, .03, z + .03, line=.010, rim=(.022, '#f0c050'))


# ------------------------------------------------------------------ 1. Before: three hours after sunrise, at the mouth of the pass
def s1_far(res):
    z = 8.6; b = full(z, res, 3, -3.2, 3.2); b.crag(crest(z, horizon('haldighati_1', .86), .02, 2.4), b.x0, b.x1, 2.6, .30, MAUVE, 5, thick=.08, step=.025, scrub=(.10, ('#24423a', '#4f7d64', '#93ab84'))); return b


def s1_plain(res):      # from the mouth of the pass to the north-east: the bend of the Banas, Khamnor on this side of it, the camp beyond, towards Molela
    z = 7.; b = ground(res, z, bumps(.80), ('#c9a043', '#ecd58c', '#8a6526'), 7, 46, 10); s = 1 + z / D
    river(b, z, [(-8.3, 1.62, .10), (-5.5, 1.66, .10), (-3.2, 1.72, .11), (-2.0, 1.66, .10), (-1.3, 1.44, .07), (-.6, 1.24, .05), (.8, 1.13, .035), (3.5, 1.09, .028), (8.3, 1.06, .024)])
    for k, (x, y, w, h, c1, c2, f) in enumerate([(-1.55, .98, .62, .50, '#2c5c8c', '#e9dfc4', None), (-.75, .92, .5, .42, '#a8301c', '#ecdcb4', None), (1.75, .94, .56, .46, '#2f7050', '#ecdcb4', None), (.0, 1.03, .98, .78, '#a8301c', '#f0d9a0', '#2f7a4a'), (1.04, 1.03, .72, .58, '#2c5c8c', '#e9dfc4', '#2f7a4a'), (4.6, .99, .56, .46, '#c07a22', '#efe3c4', None)]): X, Y = app(x + 1.75, y, z); tent(b, X, Y, w * s, h * s, c1, c2, .30 + .03 * k, f)
    village(b, z, 3.55, 1.52, .85, 3)
    for k, (x, y, h, r) in enumerate([(-3.35, 1.42, .95, .34), (-2.6, 1.30, .72, .27), (4.65, 1.50, .95, .36), (2.45, 1.50, .72, .28)]): X, Y = app(x, y, z); b.tree(X, Y, h * s, r * s, LEAVES, 'mango' if k % 2 else 'round', seed=k, z=.30)
    return b


def s1_right(res):
    z = 5.; b = full(z, res, 4); b.crag(crest(z, bumps(1.75, (7.4, 4.5, 2.1), (4.9, 1.0, .8)), .06, 2.1), 3.0 * (1 + z / D), b.x1, 3.4 * (1 + z / D), .55, YELLOW, 21, thick=.15, step=.05, scrub=(.13, SCRUB), slant=-.05)
    for x, y, h, r in ((4.75, 1.05, 1.25, .46), (6.2, -.55, 1.0, .38)): X, Y = app(x, y, z); b.tree(X, Y, h * 1.28, r * 1.28, LEAVES, 'round', flower=None if x > 6 else '#d9481f', seed=int(x * 9), z=.42)      # flame of the forest keeps only leaves in June; the red is the wild pomegranate
    return b


def s1_left(res):
    z = 3.7; b = full(z, res, 5); b.crag(crest(z, bumps(2.1, (-7.6, 6.0, 2.7), (-4.3, 1.3, .8)), .07, 1.9), b.x0, -2.3 * (1 + z / D), 3.6 * (1 + z / D), .66, YELLOW, 32, thick=.17, step=.055, scrub=(.13, SCRUB), slant=.03)
    for x, y, h, r in ((-4.55, .55, 1.6, .56),): X, Y = app(x, y, z); b.tree(X, Y, h * 1.2, r * 1.2, LEAVES, 'mango', seed=3, z=.50)
    return b


def s1_ground(res): return ground(res, 2.9, bumps(1.85, (-6, .35, 2), (6, .25, 2)), ('#d09a34', '#f0cf7c', '#875416'), 11, 60, 26)


def s1_front(res):
    z = .5; b = full(z, res, 6, .2, 4.7); dark = [tuple(np.array(lin(c)) * k for c, k in zip(q, (.6, .62, .55))) for q in YELLOW]; b.crag(crest(z, bumps(3.62, (-7.6, 2.0, 1.7), (7.7, 1.55, 1.5)), .05, 2.2), b.x0, b.x1, 4.65, .62, dark, 41, thick=.17, step=.05, scrub=(.22, SCRUB))
    for k, x in enumerate((-4.9, -3.6, 4.4, 5.6, 2.9, -1.9)): b.grass(x, 3.75 if abs(x) < 5 else 3.2, .55, 11, ('#33451a', '#a6a04a'), .24, .55, k)
    return b


def rider(kind='rajput', gear='pratap', x=0., y=0., k=1.5, team='#c4391e', anim='walk', i=3, n=16, flip=False, horse_=None, wear=.35, also=None):
    def make(frame, z):
        import story_figures as F, story_box as B, mounted, horse
        keep = horse.GREY
        if horse_: horse.GREY = horse_
        o = F.cast(kind, anim, i + frame, n, team, gear, wear, also=also); horse.GREY = keep; X, Y = app(x, y, z); return B.place(o, X, Y, z, k * (1 + z / D), flip)
    return make


def person(name, x, y, k, z_=0., flip=False, **q):
    """Somebody on foot; name: a function of story_figures.py."""
    def make(frame, z):
        import story_figures as F, story_box as B
        X, Y = app(x, y, z); return B.place(getattr(F, name)(frame, **q), X, Y, z + z_, k * (1 + z / D), flip)
    return make


def group(*makers): return lambda frame, z: [m(frame, z) for m in makers]


def waving(x, y, k, L, phase=0., flip=False, n=8, **q):
    def make(frame, z):
        import story_figures as F, story_box as B
        X, Y = app(x, y, z); return B.place(F.flag(phase + frame / n, L, **q), X, Y, z, k * (1 + z / D), flip)
    return make


def sword(deg):
    """Tilts the blade in the fist, so that it does not stand before the face."""
    def also(M):
        for r in M.riders:
            it = r[0]['items'].get('sword')
            if it: it.rotation_euler.y += math.radians(deg)
    return also


def lean(deg, head=0, arm=None, bare=False):
    """The rider bends forward over the neck of the horse."""
    def also(M):
        J = M.riders[0][0]; J['spine'].rotation_euler.y += math.radians(deg); J['head'].rotation_euler.y += math.radians(head)
        if bare:      # the sword is put away
            for o in J['items']['sword'].children_recursive: o.hide_render = True
        if arm: J['armR'].rotation_euler = [math.radians(v) for v in arm]
    return also


def pennon(b, x, y, h, l, col, rim='#f0c050', emblem=None, z=.3, flip=1, pole='#5a2f16', w=.045):
    """A pole with a three-cornered flag, cut in the wind: long waves run through it."""
    b.cord([(x, y), (x + .02, y - h)], w, pole, .05, z=z, sub=0); hh = l * .55; n = 14; wave = lambda u: .07 * l * math.sin(u * 5.2 + .5) * u
    up_, lo = [(x + flip * l * u, y - h + .04 + hh * .46 * u + wave(u)) for u in np.linspace(0, 1, n)], [(x + flip * l * u, y - h + .04 + hh * (1 - .50 * u) + wave(u)) for u in np.linspace(1, 0, n)]
    b.form(up_ + lo, lambda X, Y, d: lin(col) * (1 + .38 * np.sin((X - x) * flip / l * 5.2 * 1.6 + .4))[..., None], .06, .05, z + .05, line=.012, rim=(l * .045, rim))
    if emblem: ex, ey, r = x + flip * l * .27, y - h + .04 + hh * .5, hh * .19; [b.leaf(ex, ey, 6.2832 * k / 12, r * 1.55, r * .5, '#d99a24', '#f6cd55', .03, z + .10, False) for k in range(12)]; b.blob(ex, ey, r * .72, '#f4bb3a', .05, z=z + .12, line=.008, gold=.8)
    b.blob(x + .02, y - h - .03, w * 1.1, '#f0b838', .06, z=z + .05, line=.008, gold=.8)


def dustbank(res, z, seed, y, h, spans, c=('#f3dfae', '#c9962f')):
    """Dust thrown up by hooves, carved in scrolls like the clouds."""
    b = full(z, res, seed, -1.2, 4.7); s = 1 + z / D
    for k, (x, w, hh, n) in enumerate(spans): X, Y = app(x, y - .15 * (k % 2), z); b.cloud(X, Y, w * s, h * hh * s, n, c, .05 + .04 * k, seed + k)
    return b


def puffs(res, z, seed, spots, c=('#f3dfae', '#c9962f')):
    """Dust behind single hooves: (place, height, width, how many scrolls), no two alike."""
    b = full(z, res, seed, -1.2, 4.7); s = 1 + z / D
    for k, (x, y, w, n) in enumerate(spots): X, Y = app(x, y, z); b.cloud(X, Y, w * s, w * .42 * s, n, c, .05 + .03 * k, seed + 3 * k)
    return b


# ------------------------------------------------------------------ 2. The drums: noon on the open ground beyond the pass
def s2_far(res):
    z = 8.8; b = full(z, res, 13, -3.4, 3.2); b.crag(crest(z, horizon('haldighati_2', .72), .02, 2.2), b.x0, b.x1, 2.4, .42, MAUVE, 15, thick=.09, step=.03, scrub=(.12, ('#24423a', '#4f7d64', '#93ab84'))); return b


def s2_ridge(res):      # the rear guard comes over a low rise: a thicket of flags and lances
    z = 7.4; b = ground(res, z, bumps(.62, (3.2, .10, 3.4)), ('#b98a30', '#e3c06a', '#7d5a20'), 17, 34, 6, y0=-2.2); s = 1 + z / D; g = random.Random(5); river(b, z, [(-8.3, 1.16, .07), (-4., 1.12, .07), (0, 1.02, .055), (4., 1.0, .05), (8.3, 1.06, .05)])      # the Banas flows to the right, to the north-east
    for k in range(34): x = 1.4 + 5.9 * (k + .5) / 34 + g.uniform(-.05, .05); X, Y = app(x, .62, z); t = g.uniform(.95, 1.35); b.cord([(X, Y), (X + .04 * s, Y - t * s)], .030, '#5a3a1c', .03, z=.02, sub=0); b.leaf(X + .04 * s, Y - t * s + .04, -math.pi / 2, .20, .07, '#8a9298', '#e8edf0', .03, .04)
    for k, (x, h, l, c) in enumerate([(1.9, 1.7, .72, '#2f6a4c'), (2.9, 1.95, .80, '#a8301c'), (3.9, 1.75, .74, '#2f6a4c'), (4.9, 2.0, .84, '#2f6a4c'), (5.9, 1.7, .72, '#c98a22'), (6.8, 1.9, .8, '#2f6a4c')]): X, Y = app(x, .62, z); pennon(b, X, Y, h * s, l * s, c, z=.10 + .02 * k, flip=-1)
    return b


def s2_mid(res):
    z = 5.2; b = ground(res, z, bumps(1.22, (-7, .5, 2), (7, .25, 1.5)), ('#c79232', '#ecc970', '#835a1c'), 19, 40, 14, y0=-2.4); s = 1 + z / D
    for x, y, h, r, k in ((-6.3, .92, 1.9, .62, 1), (-5.0, 1.12, 1.35, .46, 2), (6.9, 1.12, 1.7, .56, 3)): X, Y = app(x, y, z); b.tree(X, Y, h * s, r * s, LEAVES, 'mango' if k % 2 else 'round', seed=k, z=.10)
    for k, (x, h, l, c, e) in enumerate([(-4.0, 2.7, 1.15, '#a81d14', True), (-2.55, 2.35, .9, '#d98a1e', False), (-5.6, 2.3, .9, '#a81d14', True)]): X, Y = app(x, 1.25, z); pennon(b, X, Y, h * s, l * s, c, emblem=e, z=.06 + .03 * k, flip=-1)
    return b


def s2_front(res):
    z = .5; b = ground(res, z, bumps(3.42, (-7, .35, 2), (7, .3, 2)), ('#a8761f', '#d9ac4a', '#6a4312'), 23, 30, 22); [b.grass(x, 3.75, .5, 11, ('#33451a', '#a6a04a'), .3, .55, int(x * 7)) for x in (-6.4, -5.1, -2.2, 3.1, 5.4, 6.7)]; return b


# ------------------------------------------------------------------ 3. The signs of a king: the way back through the pass
def s3_far(res):
    z = 8.8; b = full(z, res, 33, -4.6, 3.2); b.crag(crest(z, horizon('haldighati_3', .55), .03, 2.0), b.x0, b.x1, 2.4, .48, [('#1b2140', '#5b6796', '#3b4672'), ('#1f2444', '#6c709c', '#454a78')], 25, thick=.10, step=.03, scrub=(.08, ('#142a2c', '#2f5a52', '#5d8272'))); return b


def s3_field(res):      # what stays behind on the right: the battle round the umbrella
    z = 7.2; b = ground(res, z, bumps(.86, (4.4, .22, 2.2)), ('#b0762a', '#dfae58', '#734818'), 37, 30, 6, y0=-2.2); s = 1 + z / D; g = random.Random(9)
    for k in range(30): x = 2.0 + 5.2 * (k + .5) / 30 + g.uniform(-.06, .06); X, Y = app(x, .9, z); t = g.uniform(.8, 1.25); b.cord([(X, Y), (X + g.uniform(-.14, .14), Y - t * s)], .030, '#4a2c14', .03, z=.02, sub=0); b.leaf(X, Y - t * s, -math.pi / 2, .20, .07, '#8a9298', '#e8edf0', .03, .04)
    for k, (x, h, l, c) in enumerate([(2.5, 1.5, .7, '#2f6a4c'), (3.4, 1.75, .8, '#a8301c'), (5.7, 1.7, .8, '#2f6a4c'), (6.6, 1.5, .7, '#c98a22')]): X, Y = app(x, .9, z); pennon(b, X, Y, h * s, l * s, c, z=.10 + .02 * k, flip=-1 if k < 2 else 1)
    return b


def s3_rock(res):      # tall rocks on rollers: they pass behind the rider
    z = 4.6; b = full(z, res, 34); s = 1 + z / D; per = 17.2 * s; b = Board(-per / 2, -4.7 * s, per / 2, 4.7 * s, res, 34); f = lambda x: 2.45 - sum(h * math.exp(-(((x - c + 8.6) % 17.2 - 8.6) / w) ** 2) for c, h, w in ((-6.1, 4.5, 1.05), (-4.5, 2.3, .9), (-.9, 1.9, 1.0), (5.9, 3.7, 1.0), (4.3, 1.5, .8)))      # at both ends the rocks sink below the ground, so that the seam is not seen
    b.crag(lambda x: s * f(x / s), b.x0, b.x1, 3.0 * s, .60, YELLOW, 45, thick=.16, step=.05, scrub=(.13, SCRUB))
    for x, y, h, r in ((-2.7, 2.05, 2.3, .60), (2.4, 2.05, 1.9, .50)): X, Y = app(x, y, z); b.tree(X, Y, h * s, r * s, LEAVES, 'mango', seed=int(x * 3), z=.50)
    return b


def s3_front(res):      # dark rocks and thorn bushes close to the eye, on rollers
    z = .7; s = 1 + z / D; per = 17.2 * s; b = Board(-per / 2, 1.6 * s, per / 2, 4.7 * s, res, 39); f = lambda x: 4.62 - sum(h * math.exp(-(((x - c + 8.6) % 17.2 - 8.6) / w) ** 2) for c, h, w in ((-5.9, 1.65, 1.0), (-1.0, 1.15, 1.2), (4.6, 1.75, .9)))
    dark = [tuple(np.array(lin(c)) * k for c, k in zip(q, (.6, .62, .55))) for q in YELLOW]; b.crag(lambda x: s * f(x / s), b.x0, b.x1, 4.65 * s, .58, dark, 47, thick=.14, step=.05, scrub=(.22, SCRUB)); [b.grass(x * s, (f(x) + .22) * s, .5, 11, ('#33451a', '#a6a04a'), .22, .55, k) for k, x in enumerate((-6.7, -4.9, -1.7, .0, 3.7, 5.5))]; return b


def s3_ground(res):
    z = 2.9; s = 1 + z / D; per = 17.2 * s; b = Board(-per / 2 - .7, 1.2 * s, per / 2 + .7, 4.7 * s, res, 38)      # longer than it is seen, so that its ends do not darken the seam
    w = 2 * math.pi / per; xs = np.linspace(b.x0, b.x1, 131); g = random.Random(4); a, m = lin('#c88a2e'), lin('#ecc56c')
    for k in range(5):
        ln = [(x, (1.95 + .30 * k * (1 + .35 * k)) * s + .07 * math.sin(w * x * (2 + k) + k) + .04 * math.sin(w * x * (5 + k))) for x in xs]
        def col(X, Y, d, k=k): v = smooth(d / (.45 + .2 * k))[..., None]; return (m * (1 - v) + a * v) * (1 - .09 * k)
        b.form([(b.x0 - .5, ln[0][1]), *ln, (b.x1 + .5, ln[-1][1]), (b.x1 + .5, b.y1 + .5), (b.x0 - .5, b.y1 + .5)], col, .10, .22, .06 * k, line=.012 if k == 0 else .006, edge='#4a2a12' if k == 0 else '#875416')
    for k in range(46): x = g.uniform(b.x0 + 1.3, b.x1 - 1.3); b.grass(x, g.uniform(2.3, 3.9) * s, g.uniform(.18, .36), 8, ('#5b4a1a', '#d9bd62') if k % 3 else ('#33491d', '#8b9a45'), None, .6, k)
    return b


# ------------------------------------------------------------------ 4. What is left: Khamnor, after the rains
def chhatri(b, x, y, w, z=.2, seed=0):
    """A memorial pavilion of weathered sandstone: a stepped plinth with a row of lotus petals, slim pillars with brackets, scalloped arches, a sloping eave and a ribbed dome that rises from petals. The shape is ours: docs/story-scenes.md."""
    from story_case import petals
    st, sh, dk = '#dcb584', '#a87c4e', '#5c3c22'; g = random.Random(seed)
    def shade(c, a):      # light from the left; and the years: darker streaks where the rain runs down
        return lambda X, Y, d: lin(c) * ((.66 + .46 * smooth((x + w * a - X) / (w * 1.2))) * (.90 + .10 * np.sin(X * 31 / w + 3 * np.sin(X * 7 + seed)) * np.sin(Y * 2.1 / w + 1)))[..., None]
    slab = lambda ww, ya, yb_, c, h, r, zz, a=.5, line=.012: b.form([(x - w * ww / 2, ya), (x - w * ww / 2, yb_), (x + w * ww / 2, yb_), (x + w * ww / 2, ya)], shade(c, a), h, r, zz, line=line)
    for k, (ww, h) in enumerate(((1.42, .12), (1.27, .12))): y0 = y - .12 * w * k; slab(ww, y0, y0 - h * w, (st, sh)[k % 2], .10, .03, z + .16 - .04 * k); [b.cut([(q, y0 - .01 * w), (q, y0 - h * w + .01 * w)], .012, .012, dk, sub=0) for q in (x + w * ww * (-.5 + u) for u in ((.18, .41, .66, .88), (.10, .30, .55, .79))[k])]
    y0 = y - .24 * w; slab(1.10, y0, y0 - .20 * w, sh, .06, .03, z + .06); petals(b, x - .55 * w, x + .55 * w, y0 - .015 * w, .13 * w, 13, True, ('#e6c596', '#b5713a'), z + .12); slab(1.16, y0 - .15 * w, y0 - .21 * w, st, .10, .03, z + .12)
    yb = y0 - .21 * w; yt = yb - .82 * w; b.form([(x - w * .44, yb), (x - w * .44, yt), (x + w * .44, yt), (x + w * .44, yb)], lambda X, Y, d: lin('#3a2430') * (.55 + .75 * smooth((Y - yt) / (yb - yt)))[..., None], .0, .05, z - .02, line=0)
    b.form([(x - .10 * w, yb), (x - .10 * w, yb - .30 * w), (x - .06 * w, yb - .37 * w), (x + .06 * w, yb - .37 * w), (x + .10 * w, yb - .30 * w), (x + .10 * w, yb)], '#8f6640', .04, .03, z + .0, line=.010)      # the stone inside; what is cut on it is not known, so it is left blank
    P_ = (-.46, -.155, .155, .46)
    for q in P_:
        X = x + q * w; pw = w * .072; b.form([(X - pw / 2, yb), (X - pw / 2, yt), (X + pw / 2, yt), (X + pw / 2, yb)], shade(st, .5), .08, pw * .5, z + .10, line=.010)
        for yy, k in ((yb - .03 * w, 1.75), (yb - .10 * w, 1.35), (yb - .40 * w, 1.25), (yt + .20 * w, 1.35), (yt + .05 * w, 1.9)): b.form([(X - pw * k / 2, yy + .032 * w), (X - pw * k / 2, yy - .032 * w), (X + pw * k / 2, yy - .032 * w), (X + pw * k / 2, yy + .032 * w)], shade(st if k > 1.5 else sh, .5), .10, .03, z + .11, line=.008)
        for u in (-.012, .012): b.cut([(X + u * w, yb - .14 * w), (X + u * w, yb - .36 * w)], .010, .010, dk, sub=0)
    for a, c in zip(P_, P_[1:]):      # a scalloped arch between every two pillars
        xa, xc = x + (a + .036) * w, x + (c - .036) * w; m = 40; top = yt + .02 * w; arc = [(xa + (xc - xa) * t, yt + w * (.21 - .15 * math.sin(math.pi * t) ** .8 - .018 * abs(math.sin(math.pi * t * 5)))) for t in np.linspace(0, 1, m)]; b.form([(xa, top - .03 * w), *arc, (xc, top - .03 * w)], shade('#cfa06a', .5), .05, .03, z + .08, line=.010)
    slab(1.10, yt + .03 * w, yt - .10 * w, st, .10, .03, z + .18)
    for q in np.linspace(-.5, .5, 13): b.blob(x + w * q, yt - .035 * w, w * .022, sh, .03, z=z + .27, line=.005)
    b.form([(x - w * .74, yt - .05 * w), (x - w * .58, yt - .20 * w), (x + w * .58, yt - .20 * w), (x + w * .74, yt - .05 * w)], shade('#c99a62', .5), .14, .06, z + .24, line=.012)
    for q in np.linspace(-.52, .52, 14): b.cut([(x + w * q * 1.30, yt - .065 * w), (x + w * q * 1.04, yt - .185 * w)], .014, .014, dk, sub=0)
    slab(1.04, yt - .18 * w, yt - .29 * w, sh, .08, .03, z + .22); petals(b, x - .51 * w, x + .51 * w, yt - .275 * w, .125 * w, 15, True, ('#e6c596', '#b5713a'), z + .26)
    ht = .55 * w; yd = yt - .33 * w; b.form([(x + w * .46 * math.cos(a), yd - ht * math.sin(a) ** .9) for a in np.linspace(0, math.pi, 25)], shade('#e3c092', .3), .30, w * .40, z + .16, line=.014)
    for q in (-.37, -.25, -.125, 0, .125, .25, .37): b.cut([(x + w * q, yd - .01 * w), (x + w * q * .95, yd - ht * .36), (x + w * q * .72, yd - ht * .72), (x + w * q * .18, yd - ht * .97)], .020, .020, dk)
    yy = yd - ht; petals(b, x - .13 * w, x + .13 * w, yy + .055 * w, .10 * w, 5, True, ('#e6c596', '#b5713a'), z + .42)
    for k, (o, r) in enumerate(((.045, .060), (.115, .044), (.170, .030), (.210, .016))): b.blob(x, yy - o * w, r * w, '#d8aa52', .06, z=z + .46, line=.008, gold=.6)
    for k in range(16): u = g.uniform(-.80, .80); b.grass(x + u * w, y + g.uniform(-.02, .09) * w, g.uniform(.13, .26) * w, 9, ('#1d3f1c', '#8fb050') if k % 4 else ('#5b4a1a', '#d0b45a'), z + .30, .55, k)      # grass grows up to the steps, so that they stand in the ground


GREENS = [('#16351f', '#6f9a4a', '#3f6f38'), ('#1a3a24', '#88a854', '#4c7a3c'), ('#1d3a2a', '#5d8a56', '#35623e')]


def s4_far(res):
    z = 8.8; b = full(z, res, 53, -4.2, 3.2); b.crag(crest(z, horizon('haldighati_4', 1.05), .03, 2.0), b.x0, b.x1, 2.4, .50, [('#1c3a44', '#7fa098', '#4b747a'), ('#20384a', '#8ea6a8', '#527286')], 27, thick=.10, step=.03, scrub=(.30, ('#173526', '#3f7348', '#7fa35c'))); return b


def s4_mid(res):
    z = 5.6; b = ground(res, z, bumps(1.0, (-5, .25, 3), (6, .3, 2.4)), ('#4f7c34', '#a9b956', '#2c4c20'), 57, 70, 4, ('#1d3f1c', '#5d9440', '#b7cc62'), y0=-4.4); s = 1 + z / D
    for x, y, w in ((-2.35, 1.60, 2.16), (2.10, 1.44, 1.96)): X, Y = app(x, y, z); chhatri(b, X, Y, w * s, .30, int(x * 4))
    for x, y, h, r, k in ((-6.4, 1.05, 2.5, .95, 1), (-4.75, 1.0, 1.6, .56, 2), (6.0, 1.0, 2.6, .98, 3), (4.35, .98, 1.4, .5, 4)): X, Y = app(x, y, z); b.tree(X, Y, h * s, r * s, ('#0f2c1c', '#2f7a3a', '#a3c455'), 'mango' if k % 2 else 'round', seed=k + 20, z=.18)
    return b


def s4_front(res):
    z = .6; b = ground(res, z, bumps(3.05, (-7, .7, 2.2), (7, .55, 2.2)), ('#3f6a2a', '#8fa848', '#22401a'), 63, 90, 10, ('#1d3f1c', '#5d9440', '#b7cc62')); g = random.Random(2)
    for k in range(18): x = g.uniform(-7.6, 7.6); b.grass(x, 3.5 + g.uniform(-.1, .5), g.uniform(.4, .75), 11, ('#16351a', '#86ad4c'), .35, .5, k)
    for k in range(26): x, y = g.uniform(-7.6, 7.6), g.uniform(3.3, 4.2); [b.leaf(x, y, a, .09, .06, '#c9512a' if k % 2 else '#d8b22e', '#f3e6c0', .03) for a in np.linspace(0, 6.28, 6)[:-1]]
    return b


NOON = dict(high='#2f7fae', mid='#a8cdb8', low='#f8dc94'); RED_SKY = dict(high='#6a1410', mid='#b8371c', low='#e8a03a'); RAIN = dict(high='#1d2f58', mid='#8a7f98', low='#f7b765')
def raj(x, y, k, i, gear='rajput', c='#c4391e', **q): return rider('rajput', gear, x, y, k, c, i=i, n=8, **q)
def savar(x, y, k, i, c='#2f6a4c', **q): return rider('savar', None, x, y, k, c, i=i, n=8, flip=True, **q)
def tusker(x, y, k, c, phases, flip=False):      # of the eight phases only those in which the trunk is seen from the side
    return lambda frame, z: rider('warelephant', None, x, y, k, c, anim='attack', i=phases[frame], n=8, flip=flip)(0, z)
def with_drums(M):
    import story_figures as F; F.drums(M)
def under_umbrella(M):
    import story_figures as F; F.canopy(Vector((-.30, -.05, 1.35)), 1.35, .56, slant=.10)


from mathutils import Vector
FLAG, TROT = dict(fps=8), dict(fps=11)
SCENES = {
    'haldighati_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, sun=(4.15, -2.35, .42), clouds=((-3.9, -2.45, 2.6, .5, 6), (2.1, -2.75, 1.9, .38, 5), (.35, -1.75, 1.3, .28, 4)))), ('far', 8.6, s1_far), ('plain', 7., s1_plain), ('right', 5., s1_right), ('left', 3.7, s1_left), ('ground', 2.9, s1_ground), ('front', .5, s1_front)],
        actors=[('flag2', 2.75, waving(-5.55, 2.35, 1.6, .95, .4, col='#d98a1e', pole=2.05)), ('hakim', 2.6, rider('savar', None, 3.85, 2.55, 1.46, '#2f6a4c', anim='idle', i=1, n=8)), ('jhala', 2.5, rider('rajput', 'jhala', -4.72, 2.62, 1.46, '#d98a1e', anim='idle', i=2, n=8, horse_='#7e3416')), ('flag1', 2.3, waving(-2.98, 2.75, 1.75, .78, 0., sun=True, pole=2.25)), ('pratap', 1.9, rider('rajput', 'pratap', .08, 3.10, 1.92, anim='idle', i=0, n=8)), ('bearer', 1.6, person('bearer', -.89, 3.24, 1.92)), ('bhils', 1.2, group(person('bowman', -6.55, 2.75, 1.62), person('bowman', -5.75, 3.05, 1.62, .25)))],
        frames=dict(flag1=8, flag2=8), move=dict(flag1=FLAG, flag2=dict(fps=7), sky=dict()),
        cam=[[0, -.75, -.10, 0], [.55, .10, 0, .5], [1, .65, .05, .9]], dust=dict(n=46, y=[-2.6, 3.2], z=[1, 8], go=[.10, -.03], r=.018, a=.55, c='#ffe2a0')),
    'haldighati_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **NOON, sun=(0, -2.55, .40), clouds=((-4.8, -2.3, 2.3, .44, 6), (4.6, -2.75, 1.9, .36, 5)))), ('far', 8.8, s2_far), ('ridge', 7.4, s2_ridge), ('mid', 5.2, s2_mid), ('dust2', 4.2, lambda r: dustbank(r, 4.2, 4, 1.75, .62, ((-5.4, 2.6, 1, 7), (.2, 3.4, 1.1, 8), (5.6, 2.8, 1, 7)))), ('dust1', 1.4, lambda r: dustbank(r, 1.4, 8, 3.30, .50, ((-4.2, 3.4, 1, 9), (3.9, 3.6, 1, 9)))), ('front', .5, s2_front)],
        actors=[('drums', 7.1, group(savar(2.6, .95, .92, 2, also=with_drums), savar(4.3, 1.0, .92, 5, also=with_drums), savar(6.1, .95, .92, 0, c='#a8301c', also=with_drums))), ('back', 4.6, group(raj(-5.9, 1.7, 1.15, 3, 'jhala', '#d98a1e', also=sword(-45)), raj(-4.4, 1.62, 1.15, 6, also=sword(-45)), savar(5.9, 1.7, 1.15, 1), savar(4.5, 1.62, 1.15, 4, c='#a8301c'))), ('tusk1', 3.3, tusker(-2.44, 2.35, 1.62, '#b3261a', (0, 1, 7))), ('tusk2', 3.0, tusker(2.44, 2.40, 1.62, '#2f6a4c', (1, 0, 7), True)), ('horse1', 2.0, raj(-5.0, 3.05, 1.62, 0, also=sword(-45))), ('horse2', 1.9, raj(5.05, 3.10, 1.62, 4, 'rajput', '#23406e', flip=True, horse_='#43331f', also=sword(-45)))],
        frames=dict(tusk1=3, tusk2=3, horse1=8, horse2=8), move=dict(dust1=dict(bob=[.06, .9], go=[-.03, 0]), dust2=dict(bob=[.05, .7, 1], go=[.03, 0]), tusk1=dict(fps=1.8, order=[0, 1, 2, 1], bob=[.03, 1.4]), tusk2=dict(fps=1.6, order=[0, 1, 0, 2], phase=.3, bob=[.03, 1.2, 2]), horse1=dict(TROT, go=[.02, 0]), horse2=dict(TROT, go=[-.02, 0]), back=dict(bob=[.03, 5]), drums=dict(go=[-.06, 0], bob=[.02, 6])),
        cam=[[0, -.8, 0, 0], [.5, 0, -.05, .7], [1, .7, 0, .2]], dust=dict(n=90, y=[-1.5, 3.4], z=[1, 7], go=[-.22, -.06], r=.026, a=.6, c='#ffe0a0')),
    'haldighati_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **RED_SKY, clouds=((-3.4, -2.3, 3.0, .5, 7), (4.4, -2.5, 2.2, .42, 6)))), ('far', 8.8, s3_far), ('field', 7.2, s3_field), ('rock', 4.6, s3_rock), ('ground', 2.9, s3_ground), ('front', .7, s3_front)],
        actors=[('signs', 6.7, group(raj(2.55, 1.05, 1.06, 2, 'jhala', '#d98a1e', horse_='#7e3416', also=under_umbrella), rider('savar', None, 4.65, 1.0, 1.0, '#2f6a4c', i=5, n=8), rider('savar', None, .65, 1.05, 1.0, '#2f6a4c', i=0, n=8), rider('savar', None, 6.9, 1.05, 1.0, '#a8301c', i=3, n=8))), ('friend', 2.6, raj(5.55, 2.66, 1.50, 3, flip=True, horse_='#7e3416', also=sword(-45))), ('pratap', 1.9, raj(-1.0, 3.22, 2.30, 0, 'pratap', flip=True, also=lean(26, -8, bare=True)))],
        frames=dict(pratap=8, friend=8), move=dict(front=dict(tile=1, go=[2.5, 0]), ground=dict(tile=1, go=[2.5, 0]), rock=dict(tile=1, go=[2.0, 0]), pratap=dict(fps=12, bob=[.03, 9]), friend=dict(fps=12, phase=.45, go=[-.05, 0]), signs=dict(go=[.04, 0], bob=[.02, 7])),
        cam=[[0, .5, 0, 0], [1, -.5, 0, .6]], dust=dict(n=70, y=[.8, 3.6], z=[1, 5], go=[1.5, -.10], r=.030, a=.6, c='#ffc070')),
    'haldighati_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **RAIN, clouds=((-5.6, -2.6, 2.9, .60, 7), (-.10, -2.85, 2.3, .50, 6), (5.4, -2.5, 3.0, .64, 7)))), ('far', 8.8, s4_far), ('mid', 5.6, s4_mid), ('path', 4.3, lambda r: ground(r, 4.3, bumps(2.36, (-6, .10, 2.5), (6, .12, 2.5)), ('#3f6a2a', '#a4b450', '#264620'), 59, 60, 4, ('#1d3f1c', '#5d9440', '#b7cc62'), y0=1.5)), ('front', .6, s4_front)],
        actors=[('birds', 7.5, person('bird', -1.2, -1.35, .62)), ('birds2', 7.0, person('bird', -2.4, -1.05, .56)), ('visitor', 4.6, person('visitor', .42, 2.42, 2.12, flip=True))],
        frames=dict(birds=8, birds2=8), move=dict(birds=dict(fps=7, go=[.16, -.02]), birds2=dict(fps=8, phase=.4, go=[.15, -.015])), lamps=[[-.77, 1.52, 2.0, 4.55]],
        cam=[[0, -.7, 0, 0], [1, .6, 0, 1.]], dust=dict(n=22, y=[0, 3.2], z=[2, 6], go=[.03, -.02], r=.022, a=.7, c='#d9ff9a')),
}
