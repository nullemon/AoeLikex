"""Gudapura, about 1180: the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md.
The only source is a poem of Prithviraj's own court. The heads of which it sings are not shown."""
from story_dewair import *

MUD = ('#c99a66', '#a0703f', '#54351c')          # Gudapura: walls of mud and rubble (guessed)
AJMER = ('#d3b48c', '#a5835c', '#54402c')
STONE_R = ('#c9905e', '#e2b783', '#5a3620')       # the pillars of the hall
SAFFRON = '#e07a1a'
MARIGOLD = ('#f2a81c', '#e07214', '#f6d04a')


def pillar(b, x, y0, y1, w, z, cols=STONE_R):
    """A pillar as they were cut in Rajasthan in that time: a square foot, bands, an eight-sided shaft, a pot with leaves, brackets that carry the beam."""
    a, c, dk = cols; h = y0 - y1; sh = lambda q: (lambda X, Y, d: lin(q) * (.62 + .50 * smooth((x + w * .5 - X) / (w * 1.1)))[..., None]); slab = lambda k, u, v, q, hh=.12, zz=.0: b.form([(x - w * k / 2, y0 - h * u), (x - w * k / 2, y0 - h * v), (x + w * k / 2, y0 - h * v), (x + w * k / 2, y0 - h * u)], sh(q), hh, .04, z + zz, line=.012)
    slab(1.55, 0, .06, a, .16, .02); slab(1.30, .06, .085, c, .14, .04); slab(1.42, .085, .15, a, .14, .02); slab(1.0, .15, .70, a, .16)
    for u in (-.24, 0, .24): b.cut([(x + w * u, y0 - h * .19), (x + w * u, y0 - h * .40)], .016, .016, dk, sub=0); b.cut([(x + w * u, y0 - h * .49), (x + w * u, y0 - h * .66)], .016, .016, dk, sub=0)
    for v in (.17, .42, .47, .68): slab(1.16, v - .010, v + .010, c, .12, .10)
    for q in (-1, 0, 1): b.blob(x + q * w * .34, y0 - h * .445, w * .13, c, .06, z=z + .20, line=.008)
    b.form([(x + w * p, y0 - h * v) for p, v in ((-.40, .70), (-.72, .755), (-.66, .81), (-.36, .835), (.36, .835), (.66, .81), (.72, .755), (.40, .70))], sh(c), .18, .16, z + .06, line=.012)
    for q in np.linspace(-.5, .5, 5): b.leaf(x + w * q, y0 - h * .72, -1.57 + q * .5, h * .085, w * .20, dk, a, .04, z + .26)
    slab(1.05, .835, .875, a, .14, .04); b.form([(x - w * 1.35, y1), (x - w * 1.25, y1 + h * .055), (x - w * .55, y1 + h * .125), (x + w * .55, y1 + h * .125), (x + w * 1.25, y1 + h * .055), (x + w * 1.35, y1)], sh(a), .16, .06, z + .08, line=.012)
    for q in (-1, 1): b.blob(x + q * w * .92, y1 + h * .040, w * .20, c, .06, z=z + .22, line=.008)


def garland(b, x0, x1, y, sag, r, z, seed=1):
    """Marigolds on a string."""
    g = random.Random(seed); n = max(5, int(math.hypot(x1 - x0, sag * 2) / (r * 1.45)))
    for k in range(n + 1):
        t = k / n; X = x0 + (x1 - x0) * t; Y = y + sag * 4 * t * (1 - t); c = MARIGOLD[(0, 0, 1, 0, 2)[k % 5]]; b.blob(X, Y, r * g.uniform(.92, 1.08), c, .06, z=z + .01 * (k % 2), line=.007)
        for q in range(5): a = q * 1.257 + k; b.cut([(X, Y), (X + r * .72 * math.cos(a), Y + r * .72 * math.sin(a))], .010, .014, '#a8480e', sub=0)


def road(b, s, pts, c):
    """A trodden way: paler earth that runs out softly to both sides, no edge. pts: place, height, half its width."""
    q = np.array(curve([(x, y) for x, y, _ in pts], 10)); w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(pts)), [p[2] for p in pts]); X, Y = np.meshgrid(b.x0 + np.arange(b.nx) / b.res, b.y0 + np.arange(b.ny) / b.res); k = np.zeros(X.shape)
    for (x, y), v in zip(q, w): k = np.maximum(k, 1 - np.sqrt(((X / s - x) / v) ** 2 + ((Y / s - y) / (v * .34)) ** 2))
    k = smooth(k * 2.2 + .12 * np.sin(X * 5 + 3 * np.sin(Y * 7))) * .72 * b.M; b.C[:] = b.C * (1 - k[..., None]) + lin(c) * k[..., None]


def strand(b, x, y, h, r, z, seed=1):
    g = random.Random(seed)
    for k in range(int(h / (r * 1.5))): b.blob(x + .008 * math.sin(k), y + r * 1.5 * k, r * g.uniform(.92, 1.06), MARIGOLD[(0, 1, 0, 2)[k % 4]], .06, z=z + .01 * (k % 2), line=.006)
    b.leaf(x, y + h, 1.57, r * 3.2, r * 1.5, '#1d4a22', '#6a9a3c', .04, z)


# ------------------------------------------------------------------ 1. The hall at Ajmer. The hill with the fort is measured; the hall is ours
def g1_hill(res):
    z = 8.6; b = full(z, res, 3, -4.2, 3.0); s = 1 + z / D; q0 = eased('gudapura_1', 1.7, .85); f = crest(z, lambda x: q0(x + 1.75), .02); b.crag(f, b.x0, b.x1, 2.6 * s, .44, [('#4a4a2c', '#b8a468', '#80764a'), ('#40482a', '#a49a5c', '#6f6f42')], 5, thick=.10, step=.03, scrub=(.24, WOOD_A))
    w = lambda x: f(x) + .22 * s; xs = np.linspace(-6.5, 6.5, 200); top = float(xs[int(np.argmin([f(x * s) for x in xs]))]); rampart(b, w, (top - 2.0) * s, (top + 2.0) * s, .34 * s, .36, .15 * s, AJMER); [bastion(b, (top + x) * s, w((top + x) * s) + .10 * s, .30 * s, .56 * s, .40, AJMER) for x in (-2.0, -.7, .7, 2.0)]; return b


def g1_town(res):
    z = 6.6; b = ground(res, z, bumps(1.75, (-5, .2, 3), (5, .2, 3)), ('#7a8a42', '#c8bc68', '#48562a'), 8, 40, 6, WOOD_A, y0=-.6); village(b, z, -2.6, 2.0, 1.7, 4, 11); village(b, z, 2.9, 2.05, 1.8, 7, 12); woods(b, z, lambda x: 1.85, -7.9, 7.9, 24, 4, WOOD_A, (.40, .66), .35, .5); return b


def g1_hall(res):
    """The open side of the hall: four pillars, a carved beam, and cloth drawn aside."""
    z = 4.2; b = full(z, res, 9, -4.7, 4.7); s = 1 + z / D; g = random.Random(4); fl = 2.05
    b.form([(b.x0 + .02, fl * s), (b.x1 - .02, fl * s), (b.x1 - .02, (fl + .34) * s), (b.x0 + .02, (fl + .34) * s)], '#a8653a', .10, .03, .06, line=.012); x = -8.
    while x < 8: b.form([(x * s, (fl + .05) * s), ((x + .36) * s, (fl + .05) * s), ((x + .36) * s, (fl + .29) * s), (x * s, (fl + .29) * s)], '#d8a066', .05, .03, .14, line=.010); b.blob((x + .18) * s, (fl + .17) * s, .085 * s, '#8e3a1c', .05, z=.18, line=.008); x += .46      # the low wall between the pillars
    b.form([(b.x0 + .02, -4.6 * s), (b.x1 - .02, -4.6 * s), (b.x1 - .02, -2.75 * s), (b.x0 + .02, -2.75 * s)], '#8a4f2e', .06, .03, .04, line=.012); b.form([(b.x0 + .02, -3.10 * s), (b.x1 - .02, -3.10 * s), (b.x1 - .02, -2.75 * s), (b.x0 + .02, -2.75 * s)], '#cf9660', .08, .03, .12, line=.012)
    for k in range(38): b.blob((-7.9 + .43 * k) * s, -2.92 * s, .10 * s, '#a5241a' if k % 2 else '#2e6a4a', .05, z=.20, line=.010); b.leaf((-7.9 + .43 * k) * s, -3.14 * s, -1.57, .34 * s, .30 * s, '#5a2a18', '#d8a066', .05, .14)
    for x in (-6.55, -2.35, 2.35, 6.55): pillar(b, x * s, (fl + .34) * s, -2.75 * s, .52 * s, .20)
    for x, q in ((-6.2, 1), (6.2, -1)):      # curtains, bound to the pillars
        for k in range(6): u = k / 5; b.form([((x + q * (.05 + 1.35 * u)) * s, -2.75 * s), ((x + q * (.32 + 1.35 * u)) * s, -2.75 * s), ((x + q * (.30 + .75 * u)) * s, -1.6 * s), ((x + q * (.16 + .10 * u)) * s, -.35 * s), ((x + q * (.02 + .06 * u)) * s, -.35 * s), ((x + q * (.06 + .65 * u)) * s, -1.6 * s)], ('#8e1f2c', '#b23a34')[k % 2], .10, .10, .24 + .015 * (5 - k), line=.012, sub=6)
        b.cord([((x - q * .06) * s, -.38 * s), ((x + q * .42) * s, -.32 * s)], .12 * s, '#e0b040', .06, z=.42, gold=.6); b.form([((x + q * .02) * s, -.35 * s), ((x + q * .34) * s, -.30 * s), ((x + q * .46) * s, 1.1 * s), ((x + q * .30) * s, 1.85 * s), ((x - q * .10) * s, 1.85 * s), ((x - q * .06) * s, .8 * s)], '#a02a2e', .12, .12, .24, line=.012, sub=6)
    return b


def g1_floor(res):
    z = 3.4; b = full(z, res, 12, 1.9, 4.7); s = 1 + z / D; y0 = 2.32; Y = [y0 + (4.7 - y0) * (k / 6) ** 1.35 for k in range(7)]; X = lambda u, y: min(max(u * (1 + .42 * (y - y0)) * s, b.x0 + .02), b.x1 - .02)      # slabs of two stones; all joints run towards one point
    for k, (ya, yb) in enumerate(zip(Y, Y[1:])):
        for q in range(-10, 10):
            u, v = q * .92, (q + 1) * .92
            if X(v, yb) - X(u, yb) > .05: b.form([(X(u, ya), ya * s), (X(v, ya), ya * s), (X(v, yb), min(yb * s, b.y1 - .02)), (X(u, yb), min(yb * s, b.y1 - .02))], ('#d8a878', '#a8623e')[(k + q) % 2], .02, .02, .0, line=.010)
    return b


def g1_carpet(res):
    z = 2.9; b = full(z, res, 13, 2.4, 4.4); s = 1 + z / D; q = lambda a: [((-4.7 - .5 * a) * s, (2.86 - .28 * a + .02) * s), ((4.3 + .5 * a) * s, (2.86 - .28 * a + .02) * s), ((5.0 + .55 * a) * s, (3.50 + .16 * a) * s), ((-5.4 - .55 * a) * s, (3.50 + .16 * a) * s)]
    b.form(q(.55), '#23406e', .04, .03, .02, line=.012); b.form(q(.2), '#e0b040', .03, .02, .06, line=.008); b.form(q(0.), '#9a2320', .03, .03, .08, line=.010)
    for k in range(14): x = -4.55 + .66 * k; b.leaf(x * s, 3.18 * s, 0, .34 * s, .18 * s, '#c98a1e', '#f0cf7c', .03, .12); b.leaf(x * s, 3.18 * s, 3.14, .22 * s, .16 * s, '#2e6a4a', '#8fb07c', .03, .12)
    return b


def g1_front(res):      # near the eye: one pillar at each side of the stage, dark
    z = .5; b = full(z, res, 14, -4.7, 4.7); s = 1 + z / D; [pillar(b, x * s, 4.68 * s, -4.1 * s, .95 * s, .10, ('#7a4a30', '#93603e', '#2e1a10')) for x in (-7.55, 7.55)]; return b


# ------------------------------------------------------------------ 2. The camp before Gudapura
def g2_ridge(res):
    z = 8.8; b = full(z, res, 21, -1.5, 3.0); s = 1 + z / D; b.crag(crest(z, eased('gudapura_2', 1.45, 1.5), .03), b.x0, b.x1, 2.2 * s, .36, FAR, 25, thick=.08, step=.03, scrub=(.14, WOOD_A)); return b


def g2_fort(res):
    z = 7.; b = ground(res, z, bumps(1.62, (2.2, .30, 2.8)), ('#a88a42', '#dcc478', '#6a5524'), 22, 60, 4, WOOD_A, y0=-3.0); s = 1 + z / D; f = lambda x: 1.42 * s; halls(b, 2.6 * s, .45 * s, 1.15 * s, .0, 4, ('#d0a470', '#dcb684', '#bc8e5c')); rampart(b, f, -.6 * s, 5.4 * s, 1.0 * s, .30, .21 * s, MUD, courses=4, line=.012, foot=.10)
    [bastion(b, x * s, 1.52 * s, k * s, 1.5 * s, .40, MUD) for x, k in ((-.75, .80), (5.45, .80), (3.95, .62))]; gate(b, 1.75 * s, 1.52 * s, 1.0 * s, 1.35 * s, .42, MUD); woods(b, z, lambda x: 1.35, -7.9, -2.0, 18, 8, WOOD_A, (.44, .75), .25, .4); woods(b, z, lambda x: 1.35, 6.4, 7.9, 6, 9, WOOD_A, (.44, .75), .2, .4); return b


def g2_camp(res):
    z = 5.4; b = ground(res, z, bumps(1.98, (-5, .2, 3), (6, .15, 2)), ('#b8923e', '#e4c878', '#785a20'), 23, 70, 10, DRYC, y0=-1.2); s = 1 + z / D
    for k, (x, y, w, h, c1, c2, fl) in enumerate(((-6.3, 2.1, 1.0, .82, '#a8301c', '#ecdcb4', None), (-4.7, 2.18, 1.25, 1.02, '#c8501e', '#f0d9a0', '#d9861e'), (6.6, 2.15, .95, .78, '#2c5c8c', '#e9dfc4', None))): X, Y = app(x, y, z); tent(b, X, Y, w * s, h * s, c1, c2, .22 + .03 * k, fl)
    return b


DRYC = ('#4a3e18', '#a8913c', '#d8bc62')


def g2_ground(res): return ground(res, 2.9, bumps(2.42, (-6, .20, 2.6), (6, .15, 2)), ('#c0923a', '#ecd088', '#7c5a20'), 24, 90, 20, DRYC)


def g2_front(res):
    b = ground(res, .5, bumps(3.74, (-7, .45, 2.2), (7, .40, 2.2)), ('#94702a', '#d2ae58', '#584010'), 27, 60, 12, DRYC); [b.grass(x, 3.88, .55, 11, ('#4c3c14', '#d0ac50'), .35, .5, int(x * 5)) for x in (-7.3, -6.4, -5.3, -4.1, 4.3, 5.3, 6.4, 7.2)]; return b


# ------------------------------------------------------------------ 3. The gate of Gudapura is open
def g3_wall(res):
    """The gate from near by: thick walls of mud and rubble, two round towers, the doors thrown open, darkness inside."""
    z = 6.; b = full(z, res, 31, -4.6, 3.6); s = 1 + z / D; g = random.Random(6); base = lambda x: 2.15 * s
    rampart(b, base, b.x0 + .02, b.x1 - .02, 2.75 * s, .10, .52 * s, MUD, courses=7, line=.012, foot=.10); [bastion(b, x * s, 2.35 * s, 1.75 * s, 4.1 * s, .26, MUD) for x in (.9, 5.9)]
    x, y, w, h = 3.4 * s, 2.35 * s, 3.4 * s, 4.0 * s; b.form([(x - w * .5, y), (x - w * .5, y - h), (x + w * .5, y - h), (x + w * .5, y)], shaded(MUD[0], x, w), .10, .03, .22, line=.014)
    arch = lambda k: curve([(x - w * .30 * k, y - h * .46), (x - w * .22 * k, y - h * (.50 + .15 * k)), (x, y - h * (.50 + .25 * k)), (x + w * .22 * k, y - h * (.50 + .15 * k)), (x + w * .30 * k, y - h * .46)], 8); full_ = lambda k: [(x - w * .30 * k, y), *arch(k), (x + w * .30 * k, y)]
    b.form(full_(1.22), '#dcae78', .06, .03, .34, line=.012); b.form(full_(1.), lambda X, Y, d: lin('#140a06') + (lin('#4a2a16') - lin('#140a06')) * smooth((Y - (y - h * .8)) / (h * .8))[..., None], .0, .03, .36, line=.012)
    for q in (-1, 1):      # the two leaves of the door, seen from the side
        X = x + q * w * .30; b.form([(X, y), (X, y - h * .46), (X + q * w * .15, y - h * .40), (X + q * w * .15, y + h * .035)], '#6a3c1c', .08, .02, .44, line=.012); [b.cut([(X + q * w * u, y + h * .02), (X + q * w * u, y - h * .42)], .014, .014, '#2a1408', sub=0) for u in (.05, .10)]
        for v in (.08, .20, .32): [b.blob(X + q * w * u, y - h * v, .045 * s, '#8f8a80', .05, z=.54, line=.006) for u in (.025, .075, .125)]
    b.cord([(x - w * .52, y - h * .84), (x + w * .52, y - h * .84)], .16 * s, '#e0b888', .06, z=.36, sub=0, line=.010); n = 9
    for k in range(n): X = x + w * (-.46 + .92 * k / (n - 1)); b.form([(X - w * .044, y - h * .97), (X - w * .044, y - h * 1.05), (X, y - h * 1.10), (X + w * .044, y - h * 1.05), (X + w * .044, y - h * .97)], MUD[0], .06, .04, .34, line=.010)
    for k in range(34):      # what the siege left in the mud: dents, and arrows, whole ones and broken ones
        a, c = g.uniform(-7.8, 7.8), g.uniform(-.2, 1.7)
        if abs(a - 3.4) < 1.9 or -1.2 < a < 1.9 or a > 4.7 or abs(a + 5.1) < .8: continue      # none behind a head: it would look as if it had hit her
        if k % 3 == 2: b.blob(a * s, c * s, g.uniform(.06, .10) * s, '#8a5c34', -.05, z=.24, line=.0); continue
        t = g.uniform(-2.75, -2.05); L = g.uniform(.42, .56) * s if k % 3 == 0 else g.uniform(.16, .26) * s; X, Y = a * s, c * s; e = (X + L * math.cos(t), Y + L * math.sin(t)); b.cord([(X, Y), e], .036 * s, '#5e3a1c', .04, z=.32, sub=0, line=.006); u, v = math.cos(t), math.sin(t)
        if k % 3 == 0: [b.form([(e[0] - u * .17 * s, e[1] - v * .17 * s), (e[0] - u * .13 * s - w_ * v * .065 * s, e[1] - v * .13 * s + w_ * u * .065 * s), (e[0] + u * .03 * s - w_ * v * .065 * s, e[1] + v * .03 * s + w_ * u * .065 * s), e], '#efe4cc' if k % 2 else '#b03a24', .03, .02, .36, line=.006) for w_ in (-1, 1)]
    return b


def g3_ground(res):
    z = 4.6; b = ground(res, z, bumps(2.16, (-6, .15, 2.6)), ('#bd8f44', '#e8c886', '#785420'), 33, 60, 14, DRYC, y0=-.6); s = 1 + z / D; road(b, s, [(3.4, 2.20, 1.15), (2.2, 2.62, 1.35), (-.6, 3.20, 1.7), (-5.2, 4.1, 2.3), (-8.6, 4.9, 2.6)], '#dcbc84'); return b


def g3_front(res):
    b = ground(res, .5, bumps(3.80, (-7, .40, 2.2), (7, .50, 2.2)), ('#8a6428', '#c8a050', '#4c3410'), 37, 50, 12, DRYC); [b.grass(x, 3.9, .5, 11, ('#4c3c14', '#d0ac50'), .35, .5, int(x * 5)) for x in (-7.3, -6.3, 5.2, 6.3, 7.2)]; return b


# ------------------------------------------------------------------ 4. The gate of Ajmer in the evening
def g4_hill(res):
    z = 9.2; b = full(z, res, 41, -4.2, 3.0); s = 1 + z / D; f = crest(z, eased('gudapura_1', 1.9, .70), .02); b.crag(f, b.x0, b.x1, 2.6 * s, .44, [('#3a2c44', '#8a6a78', '#5c4860'), ('#342a40', '#7c6070', '#524258')], 45, thick=.10, step=.03, scrub=(.18, ('#2a2434', '#5a4a50', '#86685a'))); return b


def g4_gate(res):
    """The gate of the town seen straight from the front, high and dark against the evening, with garlands of flowers."""
    z = 6.; b = full(z, res, 42, -4.6, 3.6); s = 1 + z / D; st = ('#b0805c', '#7c553c', '#3a2418'); y = 2.3; base = lambda x: y * s
    rampart(b, base, b.x0 + .02, b.x1 - .02, 2.5 * s, .08, .50 * s, st, courses=6, line=.012, foot=.08); x, w, h = 1.6 * s, 4.0 * s, 4.9 * s; Y = y * s
    [bastion(b, (1.6 + q * 2.55) * s, (y + .06) * s, 1.5 * s, 4.3 * s, .26, st) for q in (-1, 1)]; b.form([(x - w * .5, Y), (x - w * .5, Y - h), (x + w * .5, Y - h), (x + w * .5, Y)], shaded(st[0], x, w), .10, .03, .24, line=.014)
    arch = lambda k: curve([(x - w * .29 * k, Y - h * .44), (x - w * .23 * k, Y - h * (.46 + .14 * k)), (x, Y - h * (.46 + .22 * k)), (x + w * .23 * k, Y - h * (.46 + .14 * k)), (x + w * .29 * k, Y - h * .44)], 8); fl = lambda k: [(x - w * .29 * k, Y), *arch(k), (x + w * .29 * k, Y)]
    b.form(fl(1.25), '#c99468', .06, .03, .36, line=.012); b.form(fl(1.), lambda X, Y_, d: lin('#1a0f14') + (lin('#6a3a20') - lin('#1a0f14')) * smooth((Y_ - (Y - h * .62)) / (h * .6))[..., None], .0, .03, .38, line=.012)
    b.cord([(x - w * .53, Y - h * .80), (x + w * .53, Y - h * .80)], .20 * s, '#c99468', .08, z=.36, sub=0, line=.012)
    for k in range(5): X = x + w * (-.36 + .18 * k); b.form([(X - .22 * s, Y - h * .84), (X - .22 * s, Y - h * .92), (X, Y - h * .965), (X + .22 * s, Y - h * .92), (X + .22 * s, Y - h * .84)], '#24141a', .0, .03, .36, line=.012)      # openings above the gate
    for k in range(10): X = x + w * (-.46 + .92 * k / 9); b.form([(X - w * .040, Y - h * .985), (X - w * .040, Y - h * 1.05), (X, Y - h * 1.09), (X + w * .040, Y - h * 1.05), (X + w * .040, Y - h * .985)], st[0], .06, .04, .34, line=.010)
    a0, a1, yy, r = x - w * .46, x + w * .46, Y - h * .775, .085 * s; m = 4; d = (a1 - a0) / m; [garland(b, a0 + d * k, a0 + d * (k + 1), yy, .34 * s, r, .52, k) for k in range(m)]; [strand(b, a0 + d * k, yy, (1.9 if k in (0, m) else .75) * s, r * .9, .54, k) for k in range(m + 1)]
    for q in (-1, 1): X = x + q * w * .40; b.form([(X - .20 * s, Y - h * .335), (X - .13 * s, Y - h * .30), (X + .13 * s, Y - h * .30), (X + .20 * s, Y - h * .335)], '#4a2c18', .14, .06, z=.46, line=.010); b.leaf(X, Y - h * .33, -1.57, .34 * s, .20 * s, '#ff7a14', '#ffb43c', .05, .54, False); b.leaf(X, Y - h * .33, -1.57, .20 * s, .10 * s, '#ffd45a', '#fff0b0', .04, .60, False)      # two bowls with burning oil
    return b


def g4_ground(res):
    z = 4.4; b = ground(res, z, bumps(2.36, (-6, .10, 2.6)), ('#8a5a40', '#c08a5c', '#4a2c20'), 43, 20, 10, ('#3a2a20', '#7a5a38', '#a8804a'), y0=-.4); s = 1 + z / D; g = random.Random(8); road(b, s, [(1.6, 2.40, 1.15), (1.0, 2.85, 1.4), (-.6, 3.5, 1.9), (-3.4, 4.9, 2.8)], '#b98a62')
    for k in range(60): t = g.random(); b.blob((1.4 - 3.6 * t + g.uniform(-1.6, 1.6) * (.5 + t)) * s, (2.5 + 1.6 * t) * s, .035 * s, g.choice(MARIGOLD), .03, z=.40, line=.004)      # petals on the road
    return b


def g4_front(res):
    b = ground(res, .5, bumps(3.84, (-7, .50, 2.2), (7, .35, 2.2)), ('#3a2420', '#6a4636', '#1e1210'), 47, 30, 10, ('#1e1a16', '#4a3a28', '#6e5636')); [b.grass(x, 3.92, .55, 11, ('#1c1612', '#6a5434'), .35, .5, int(x * 5)) for x in (-7.3, -6.4, -5.3, 5.6, 6.6, 7.3)]; return b


DAY = dict(high='#2f7aa6', mid='#a5d0c4', low='#f8e6b4'); NOON = dict(high='#2f78a4', mid='#9ec8bc', low='#f4e0a8'); LATE = dict(high='#5a86a4', mid='#d2cfae', low='#f6d392'); DUSK = dict(high='#2c2a58', mid='#a65a62', low='#f2a65a')
SCENES = {
    'gudapura_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **DAY, clouds=((3.4, -1.9, 2.2, .42, 6), (-3.9, -2.3, 1.7, .34, 5)))), ('hill', 8.6, g1_hill), ('town', 6.6, g1_town), ('hall', 4.2, g1_hall), ('floor', 3.4, g1_floor), ('carpet', 2.9, g1_carpet), ('front', .5, g1_front)],
        actors=[('guard', 3.0, person('aside', 5.35, 2.95, 1.75, flip=True)), ('second', 2.7, person('counsel', 3.65, 3.05, 1.80, flip=True, gear='bhamashah', bow=8)), ('first', 2.3, person('counsel', 1.95, 3.22, 1.92, flip=True)), ('mother', 2.6, person('regent', -2.05, 3.10, 1.92)), ('boy', 2.2, person('throne', -4.25, 3.28, 1.95))],
        frames=dict(mother=4), move=dict(mother=dict(fps=1.4)), light=dict(fill=1.7),
        cam=[[0, .5, -.1, 0], [.55, -.1, 0, .6], [1, -.6, .08, 1.]], dust=dict(n=34, y=[-2, 3], z=[2, 7], go=[.03, -.03], r=.020, a=.6, c='#fff0c4')),
    'gudapura_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **NOON, clouds=((-3.9, -2.6, 2.6, .48, 7), (.3, -3.0, 1.8, .36, 5)))), ('ridge', 8.8, g2_ridge), ('fort', 7., g2_fort), ('camp', 5.4, g2_camp), ('ground', 2.9, g2_ground), ('front', .5, g2_front)],
        actors=[('elephant', 4.5, rider('elephant', None, -1.75, 2.50, 1.42, '#d98a1e', anim='idle', i=0, n=8)), ('foot', 4.0, group(walker('spearman', 'walk', 2.2, 2.45, 1.35, 'chauhan', SAFFRON, i0=0), walker('spearman', 'walk', 3.2, 2.48, 1.35, 'chauhan', '#a8301c', i0=5), walker('archer', 'walk', 4.2, 2.45, 1.35, None, SAFFRON, i0=2))), ('rest', 2.7, person('camel', -5.0, 2.98, 1.95, sit=True, load='saddle', cloth='#23406e')), ('keeper', 2.5, person('cameleer', -2.45, 3.05, 1.80, flip=True)), ('king', 2.2, rider('prithviraj', None, .55, 3.36, 1.62, '#d9861e', anim='idle', i=0, n=8)), ('camel', 2.0, person('camel', 5.0, 3.42, 1.95, flip=True))],
        frames=dict(foot=8, king=8), move=dict(foot=dict(fps=6), king=dict(fps=3)),
        cam=[[0, .6, 0, 0], [.55, 0, 0, .5], [1, -.5, .05, .8]], dust=dict(n=36, y=[-1, 3.2], z=[1, 7], go=[.06, -.02], r=.020, a=.5, c='#fff0c4')),
    'gudapura_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **LATE, clouds=((-4.6, -2.7, 2.4, .46, 6), (-1.4, -3.1, 1.6, .32, 5)))), ('wall', 6., g3_wall), ('ground', 4.6, g3_ground), ('front', .5, g3_front)],
        actors=[('last', 4.3, group(person('upright', 5.05, 2.50, 1.80, flip=True, gear='villagerw', phase=2), person('follower', 3.75, 2.62, 1.88, flip=True))), ('guard2', 3.4, person('aside', 6.1, 3.02, 2.20, flip=True)), ('guard1', 3.1, person('aside', -5.3, 3.10, 2.35)), ('mother', 2.7, person('upright', 1.22, 3.22, 2.42, flip=True, gear='ladyold', phase=4, hand='ahead')), ('wife', 2.4, person('upright', -.45, 3.34, 2.60, flip=True, gear='lady', hand='back'))],
        frames=dict(wife=8, mother=8, last=8), move=dict(wife=dict(fps=5), mother=dict(fps=5), last=dict(fps=5)), light=dict(tint=(1., .74, .48), key=1.15),
        cam=[[0, .7, -.1, 0], [.55, .1, 0, .6], [1, -.5, .08, 1.]], dust=dict(n=36, y=[-1, 3.2], z=[1, 5], go=[-.05, -.02], r=.020, a=.6, c='#ffe8b4')),
    'gudapura_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **DUSK, clouds=())), ('hill', 9.2, g4_hill), ('gate', 6., g4_gate), ('ground', 4.4, g4_ground), ('front', .5, g4_front)],
        actors=[('boy', 2.6, person('alone', -2.75, 3.52, 2.30))],
        light=dict(key=.50, fill=.80, foot=.60, tint=(1., .66, .46), sky=(.52, .48, .90)), torches=[(.0, .75, 4.6, 160.), (3.3, .75, 4.6, 160.)],
        cam=[[0, .5, -.25, .2], [.5, .3, -.1, .5], [1, -.35, .15, 1.2]], dust=dict(n=30, y=[-2, 3], z=[2, 6], go=[.02, .05], r=.022, a=.6, c='#ffc46a')),
}
