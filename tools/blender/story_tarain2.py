"""Tarain, 1192: the scenes of the last story of Prithviraj. What is known, what is ours: docs/story-scenes.md."""
from story_tarain import *

NIGHTG = ('#20283a', '#4a5468', '#121826'); NWOODS = ('#0e141c', '#26303a', '#3e4a50'); GREYD = ('#5c625c', '#a2a294', '#3c423e')
BRASS = dict(gold=.7)


# ------------------------------------------------------------------ 1. Fires burn, and nobody sits at them
def n1_far(res): z = 9.4; b = ground(res, z, flat(1.00, .03), ('#1c2436', '#3a445c', '#101624'), 11, 10, 0, NWOODS, y0=-1.0); woods(b, z, lambda x: .94, -7.9, 7.9, 34, 32, NWOODS, (.24, .42), .1, .1); return b


def camp(res, z, y, spots, tents, seed):
    """One row of the camp: tents with open doors and fires, all of them bright and nobody there."""
    b = ground(res, z, flat(y, .04, seed), NIGHTG, seed, 30, 6, NWOODS, y0=-2.2); s = 1 + z / D
    for x, w, h, c in tents:
        X, Y = app(x, y + .30, z); w *= s; h *= s; b.form([(X - w * .60, Y), (X - w * .10, Y - h), (X + w * .10, Y - h), (X + w * .60, Y)], shaded(c, X, w), .16, .06, .24, line=.014); b.cord([(X, Y - h * .98), (X, Y - h * 1.12)], .05 * s, '#2a2018', .04, z=.28, sub=0); b.form([(X - w * .15, Y), (X, Y - h * .66), (X + w * .15, Y)], '#120d10', .0, .03, .42, line=.012); b.form([(X + w * .15, Y), (X, Y - h * .66), (X + w * .30, Y - h * .02)], c, .05, .03, .44, line=.012)      # round felt tents, their flap turned back
        for u in (-.36, .36): b.cut([(X + w * u, Y - .03), (X + w * u * .28, Y - h * .97)], .014, .016, '#1c1614', sub=0)
    for x, dy, r in spots: fire(b, s, x, y + dy, r, .5, .9)
    return b


def n1_a(res): return camp(res, 8.2, 1.22, ((-6.6, .42, .13), (-3.9, .40, .13), (-1.5, .44, .13), (1.1, .40, .13), (3.8, .43, .13), (6.5, .41, .13)), ((-5.3, 1.0, .62, '#5a4a50'), (-2.7, .95, .58, '#4c4250'), (-.2, 1., .62, '#5e4c4a'), (2.5, .95, .60, '#4a4452'), (5.2, 1., .62, '#5a4a4c')), 12)
def n1_b(res): return camp(res, 5.8, 1.86, ((-5.0, .62, .20), (-.9, .58, .20), (3.0, .62, .20), (7.0, .60, .20)), ((-7.0, 1.7, 1.05, '#6a5046'), (-2.9, 1.6, 1.0, '#54464e'), (1.05, 1.6, 1.02, '#66504a'), (5.0, 1.7, 1.05, '#504450')), 13)
def n1_c(res):
    """The nearest fire: a pot hangs over it, three felt mats lie round it, a cap was left."""
    z = 2.9; b = ground(res, z, flat(2.62, .05, 3), ('#2a2c38', '#5a5660', '#161822'), 14, 60, 18, NWOODS); s = 1 + z / D
    for x, y, w, c in ((-3.7, 3.34, 1.35, '#7a2a24'), (.9, 3.44, 1.4, '#2f5660'), (-1.6, 3.86, 1.5, '#8a6a34')): b.form(curve([(( x + w * u) * s, (y + v) * s) for u, v in ((-.5, .02), (-.36, -.14), (.36, -.14), (.5, .02), (.36, .15), (-.36, .15))], 5, True), c, .05, .05, .40, line=.012); b.form(curve([((x + w * u * .78) * s, (y + v * .70) * s) for u, v in ((-.5, .02), (-.36, -.14), (.36, -.14), (.5, .02), (.36, .15), (-.36, .15))], 5, True), '#c8a878', .02, .03, .46, line=.010); b.form(curve([((x + w * u * .60) * s, (y + v * .5) * s) for u, v in ((-.5, .02), (-.36, -.14), (.36, -.14), (.5, .02), (.36, .15), (-.36, .15))], 5, True), c, .02, .03, .49, line=.008)
    fire(b, s, -1.45, 3.34, .42, .5); x, y = app(-1.45, 3.34, z)
    for q in (-1, 1): b.cord([(x + q * .85 * s, y + .06 * s), (x + q * .06 * s, y - 1.35 * s)], .065 * s, '#5a3a22', .08, z=.78, sub=0, line=.010)
    b.cord([(x, y - 1.30 * s), (x, y - .98 * s)], .025 * s, '#1c1410', .03, z=.80, sub=0); b.form([(x + .30 * s * u, y - (.96 - .42 * v) * s) for u, v in ((-1, 0), (-1.05, .3), (-.8, .75), (-.35, 1), (.35, 1), (.8, .75), (1.05, .3), (1, 0))], '#3a2c26', .22, .16, .80, line=.012); b.cord([(x - .33 * s, y - .97 * s), (x + .33 * s, y - .97 * s)], .06 * s, '#6a4c34', .05, z=.98, sub=0)      # the pot
    x, y = app(1.05, 3.36, z); b.form([(x - .20 * s, y), (x - .15 * s, y - .16 * s), (x, y - .26 * s), (x + .15 * s, y - .16 * s), (x + .20 * s, y)], '#a8242a', .14, .12, .56, line=.010); b.cord([(x - .24 * s, y), (x + .24 * s, y)], .09 * s, '#8a6a48', .08, z=.62, sub=0)      # a cap with a rim of fur
    return b


def n1_front(res): return ground(res, .5, bumps(3.94, (-7, .34, 2.2), (7, .34, 2.2)), ('#141620', '#3c3a44', '#0a0c12'), 15, 50, 10, NWOODS)


# ------------------------------------------------------------------ 2. Before sunrise: they shoot over the tails of their horses
def n2_far(res):
    z = 9.2; b = ground(res, z, flat(1.10, .03), ('#5c6670', '#949a98', '#424a52'), 21, 20, 0, GREYC, y0=-1.6); s = 1 + z / D; woods(b, z, lambda x: 1.02, -7.9, -3.4, 18, 34, ('#2c343a', '#5a6668', '#828c88'), (.24, .40), .1, .1)
    for k, x in enumerate((3.2, 4.4, 5.5, 6.7)): X, Y = app(x, 1.34, z); tent(b, X, Y, .95 * s, (.72 + .1 * (k % 2)) * s, ('#7a4a44', '#8a6a4a', '#4a5a6a')[k % 3], '#b8b2a0', .1)
    return b
def n2_mid(res): return ground(res, 5.8, flat(1.80, .05, 1), ('#6c7068', '#a8a898', '#4a4e4a'), 22, 50, 8, GREYC, y0=.8)
def n2_ground(res): return ground(res, 2.7, flat(2.66, .05, 2), ('#74746a', '#b6b09c', '#4e4e48'), 23, 80, 22, GREYC, y0=1.7)
def n2_front(res): return ground(res, .5, bumps(3.86, (-7, .30, 2.2), (7, .32, 2.2)), ('#4c4e48', '#8e8c7c', '#2c2e2c'), 24, 70, 16, GREYC)


# ------------------------------------------------------------------ 3. The elephant without a rider
def n3_far(res): z = 9.2; b = ground(res, z, flat(1.10, .03), ('#7a4a4a', '#b87a60', '#4c2e34'), 31, 20, 0, DRYC, y0=-1.6); woods(b, z, lambda x: 1.04, -7.9, 7.9, 30, 36, ('#30242c', '#6a4a48', '#94685a'), (.24, .42), .1, .1); return b
def n3_mid(res): z = 5.6; b = ground(res, z, flat(1.90, .05, 1), ('#8a5644', '#c88e68', '#543230'), 32, 50, 8, DRYC, y0=-1.9); thorns(b, z, flat(1.90, .05, 1), ((-6.3, 2.2),), ('#2a2024', '#6a4a44', '#a07058'), 5); return b
def n3_ground(res):
    """What was left behind: a drum, a shield, a parasol, a banner on the ground. No people."""
    z = 2.7; b = ground(res, z, flat(2.66, .05, 2), ('#8c5a42', '#cf9870', '#583630'), 33, 80, 22, DRYC); s = 1 + z / D
    x, y = app(4.4, 3.34, z); b.form(curve([(x + .46 * s * math.cos(t), y - .16 * s + .22 * s * math.sin(t)) for t in np.linspace(0, 6.28, 18)[:-1]], 3, True), '#7a2a20', .12, .16, .40, line=.012); b.blob(x, y - .18 * s, .12 * s, '#d8a23a', .08, .07 * s, z=.54, line=.008, gold=.6); [b.blob(x + .28 * s * math.cos(t), y - .17 * s + .13 * s * math.sin(t), .035 * s, '#d8a23a', .05, z=.54, line=.005, gold=.6) for t in np.arange(6) * 1.047]      # a round shield
    x, y = app(-4.1, 3.36, z); f = lambda t: (x + (.55 - 1.75 * t) * s, y + (.08 - 1.95 * t) * s); b.cord([f(0), f(1)], .075 * s, '#6a4026', .06, z=.40, sub=0, line=.010)      # a banner still leans in the ground; no wind, its cloth hangs down
    p0, p1 = f(.95), f(.40); w = p1[0] - p0[0]; b.form([p0, p1, (p1[0] - .02 * w, p1[1] + .16 * s), (p0[0] + .80 * w, p1[1] + .02 * s), (p0[0] + .60 * w, p1[1] + .34 * s), (p0[0] + .44 * w, p1[1] + .10 * s), (p0[0] + .20 * w, p1[1] + .44 * s), (p0[0] + .02 * w, p1[1] + .20 * s)], '#d9761e', .06, .10, .46, line=.012, rim=(.055 * s, '#e8bc58')); [b.cut([(p0[0] + u * w, p0[1] + (u * (p1[1] - p0[1])) + .12 * s), (p0[0] + (u - .05) * w, p1[1] + .06 * s)], .028, .028, '#9a4412', sub=0) for u in (.22, .42, .62, .80)]; e = f(1); b.leaf(e[0] + .03 * s, e[1] + .04 * s, math.atan2(f(1)[1] - f(0)[1], f(1)[0] - f(0)[0]), .26 * s, .10 * s, '#8a9298', '#e8edf0', .04, .46)
    x, y = app(6.2, 3.02, z); b.form([(x - .34 * s, y), (x - .40 * s, y - .30 * s), (x - .30 * s, y - .56 * s), (x + .30 * s, y - .56 * s), (x + .40 * s, y - .30 * s), (x + .34 * s, y)], '#8a3c22', .24, .26, .36, line=.012); b.form(curve([(x + .32 * s * math.cos(t), y - .56 * s + .10 * s * math.sin(t)) for t in np.linspace(0, 6.28, 16)[:-1]], 3, True), '#e6d2a8', .04, .05, .62, line=.010); [b.cut([(x + (u - .06) * s, y - .06 * s), (x + u * s, y - .46 * s), (x + (u + .06) * s, y - .06 * s)], .018, .02, '#e6d2a8', sub=0) for u in (-.24, -.08, .08, .24)]      # a drum
    return b
def n3_front(res): return ground(res, .5, bumps(3.90, (-7, .32, 2.2), (7, .32, 2.2)), ('#4e2c28', '#9a6450', '#2a1618'), 34, 70, 16, DRYC)


# ------------------------------------------------------------------ 4. One coin with two names
def n4_street(res):
    """A street of traders in Delhi under Aibak: stalls with awnings before a plain town wall."""
    z = 7.6; b = ground(res, z, flat(1.55, .02), ('#c09a68', '#e2c696', '#8a6844'), 41, 10, 4, DRYC, y0=-3.6); s = 1 + z / D; st = ('#c9a27c', '#94704f', '#4e3626'); rampart(b, lambda x: 1.5 * s, b.x0 + .02, b.x1 - .02, 2.7 * s, .06, .30 * s, st, courses=7, line=.012, foot=.06); [bastion(b, x * s, 1.58 * s, 1.5 * s, 3.0 * s, .16, st) for x in (-6.2, 6.6)]; g = random.Random(3)
    for k, (x, w, c1, c2) in enumerate(((-4.0, 2.3, '#a8301c', '#ecdcb4'), (-1.2, 2.2, '#2f6a5c', '#efe2bc'), (1.7, 2.3, '#c8801e', '#f2e4be'), (4.5, 2.2, '#2c5c8c', '#e9dfc4'))):
        X, Y = app(x, 2.05, z); w *= s; h = 1.75 * s; [b.cord([(X + q * w * .44, Y), (X + q * w * .44, Y - h * .80)], .07 * s, '#6a4228', .06, z=.44, sub=0) for q in (-1, 1)]; b.form([(X - w * .44, Y - .02 * s), (X - w * .44, Y - h * .78), (X + w * .44, Y - h * .78), (X + w * .44, Y - .02 * s)], '#4a2c20', .0, .03, .36, line=.010)
        b.form([(X - w * .54, Y - h * .70), (X - w * .44, Y - h), (X + w * .44, Y - h), (X + w * .54, Y - h * .70)], lambda P, Q, d, X=X, w=w, c1=c1, c2=c2: np.where((np.floor((P - X + w * .54) / w * 9) % 2 < 1)[..., None], lin(c1), lin(c2)), .12, .05, .56, line=.012); b.form([(X - w * .46, Y), (X - w * .46, Y - h * .30), (X + w * .46, Y - h * .30), (X + w * .46, Y)], '#8a5a36', .12, .04, .58, line=.012)
        for q in range(6): r = .13 * s; b.blob(X + w * (-.36 + .144 * q), Y - h * .32, r, ('#d8a23a', '#b5532e', '#6f9a4a', '#e2c27a')[(k + q // 2) % 4], .10, r * .75, z=.62, line=.008)
    return b


def n4_table(res):
    """The board of a money changer with scales, seen close."""
    z = 3.2; b = full(z, res, 42, .1, 4.7); s = 1 + z / D; b.form([(b.x0 + .02, 2.75 * s), (b.x1 - .02, 2.75 * s), (b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], '#6e4028', .08, .05, .05, line=.014); [b.cut([(b.x0 + .05, (2.75 + .36 * k) * s), (b.x1 - .05, (2.75 + .36 * k) * s)], .016, .016, '#3a2014', sub=0) for k in range(1, 6)]
    b.form([(b.x0 + .02, 2.62 * s), (b.x1 - .02, 2.62 * s), (b.x1 - .02, 2.86 * s), (b.x0 + .02, 2.86 * s)], '#a8302a', .10, .05, .14, line=.014); [b.blob(x * s, 2.74 * s, .06 * s, '#e0b04a', .05, z=.24, line=.006, gold=.6) for x in np.arange(-7.8, 8, .42)]
    X, Y = app(5.0, 2.70, z); b.cord([(X, Y), (X, Y - 2.0 * s)], .08 * s, '#b8862e', .10, z=.02, sub=0, gold=.6); b.cord([(X - .95 * s, Y - 1.80 * s), (X, Y - 1.96 * s), (X + .95 * s, Y - 1.92 * s)], .06 * s, '#d8a23a', .08, z=.05, sub=4, gold=.6); b.blob(X, Y - 2.0 * s, .11 * s, '#d8a23a', .10, z=.08, gold=.6); b.form([(X - .3 * s, Y), (X - .2 * s, Y - .12 * s), (X + .2 * s, Y - .12 * s), (X + .3 * s, Y)], '#b8862e', .12, .05, .26, gold=.6)
    for x0, y0 in ((-.95, 1.80), (.95, 1.92)):      # two pans on cords
        for q in (-.34, 0, .34): b.cord([(X + x0 * s, Y - y0 * s), (X + (x0 + q) * s, Y - (y0 - .95) * s)], .030 * s, '#e6d2a8', .02, z=.02, sub=0, line=0)
        b.form([(X + (x0 - .40) * s, Y - (y0 - .95) * s), (X + (x0 - .26) * s, Y - (y0 - 1.12) * s), (X + (x0 + .26) * s, Y - (y0 - 1.12) * s), (X + (x0 + .40) * s, Y - (y0 - .95) * s)], '#d8a23a', .10, .06, .04, line=.010, gold=.6)
    g = random.Random(4); X, Y = app(-5.4, 2.66, z)
    for k in range(34): q = g.gauss(0, .36); b.blob(X + q * s, Y - (.05 + .30 * g.random() * max(0, 1 - abs(q) / .8)) * s, .10 * s, ('#a8a49a', '#8f8a80', '#c2bdb0')[k % 3], .05, .055 * s, z=.2 + .004 * k, line=.006, gold=.5)      # a heap of small coins
    return b


def n4_hand(res):
    """An open hand, and in it one coin of dark silver. Real ones measure about 15 mm; this one is larger, so that it can be seen."""
    z = 1.3; b = full(z, res, 43, -2.6, 4.7); s = 1 + z / D; sk, sh = '#8f5630', '#5a3018'; P = lambda x, y: (x * s, y * s)
    b.form(curve([P(-8.0, 3.2), P(-5.6, 2.55), P(-3.9, 2.35), P(-3.6, 3.7), P(-5.2, 4.3), P(-8.0, 4.68)], 6), sk, .40, .6, .10, line=.018)      # the arm
    b.form(curve([P(-8.0, 2.75), P(-5.6, 2.25), P(-5.0, 2.30), P(-4.85, 3.3), P(-5.3, 4.40), P(-6.2, 4.66), P(-8.0, 4.68)], 6), '#e8dcc0', .30, .4, .40, line=.018); b.form([P(-5.30, 2.20), P(-4.86, 2.24), P(-4.72, 3.3), P(-5.12, 4.45), P(-5.55, 4.40), P(-5.16, 3.3)], '#a8301c', .10, .1, .62, line=.014); [b.blob((-5.05 - .02 * k) * s, (2.55 + .27 * k) * s, .07 * s, '#e0b04a', .06, z=.74, line=.006, gold=.6) for k in range(7)]      # sleeve and hem
    for k, (y0, x1, y1, w) in enumerate(((1.66, 3.20, 1.22, .45), (2.14, 3.80, 1.82, .48), (2.62, 3.62, 2.40, .47), (3.08, 2.85, 2.98, .42))):      # four fingers
        L = [P(-.4, y0 + .10), P(.7, y0), P((.7 + x1) / 2, (y0 + y1) / 2 - .06), P(x1, y1 - .10)]; b.cord(L, w * 1.12 * s, sk, .26, .20, z=.22 + .06 * k, sub=8, line=.013)
        for t in (.42, .74): x, y = L[1][0] + (L[3][0] - L[1][0]) * t, L[1][1] + (L[3][1] - L[1][1]) * t; b.cut([(x - .03 * s, y - w * .34 * s), (x + .05 * s, y), (x - .03 * s, y + w * .34 * s)], .034, .012, '#74421f')
    b.form(curve([P(-4.4, 2.35), P(-2.6, 1.75), P(-1.0, 1.35), P(.4, 1.36), P(.95, 2.2), P(.75, 3.2), P(-.6, 3.72), P(-2.6, 3.95), P(-4.2, 3.75)], 7, True), sk, .34, .8, .44, line=.010, edge='#4a2612')      # the palm
    b.form(curve([P(-3.4, 2.5), P(-2.2, 1.70), P(-1.2, .85), P(-.35, .22), P(.10, .28), P(.08, .72), P(-.55, 1.35), P(-1.2, 2.25), P(-2.2, 2.95)], 7, True), sk, .22, .55, .76, line=.007, edge='#5a3018'); b.blob(*P(-.10, .42), .14 * s, '#c48a62', .04, .11 * s, z=.96, line=.008)      # the thumb
    b.cut([P(-2.6, 3.55), P(-1.5, 3.2), P(-.9, 2.6), P(-.75, 1.9)], .030, .03, sh); b.cut([P(.5, 1.75), P(-.2, 2.1), P(-.6, 2.7)], .024, .024, sh); b.cut([P(.62, 2.65), P(.0, 2.8), P(-.5, 3.2)], .024, .024, sh)
    X, Y = P(-.05, 2.42); R0 = .87 * s; e = .80; ring = lambda r: [(X + r * math.cos(t), Y + r * e * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]; c0, c1 = '#77736b', '#b9b4a6'
    b.form(ring(R0), c0, .10, .06, 1.02, line=.018, gold=.5); b.cut([*ring(R0 * .90), ring(R0 * .90)[0]], .03, .03, '#2e2b28', sub=0); [b.blob(X + R0 * .82 * math.cos(t), Y + R0 * .82 * e * math.sin(t), .045 * s, c1, .06, .038 * s, z=1.10, line=.004, gold=.5) for t in np.arange(40) * 2 * math.pi / 40]
    q = lambda *p: [(X + u * R0, Y + v * R0 * e) for u, v in p]; B = lambda pts, h=.09, zz=1.12: b.form(curve(q(*pts), 5, True), c1, h, .08, zz, line=.010, gold=.5)      # the rider of these coins, as plain as the die cutters made him
    B(((-.46, .02), (-.30, -.14), (.10, -.12), (.32, -.10), (.36, .10), (.10, .20), (-.30, .22), (-.48, .16))); B(((.10, -.10), (.24, -.40), (.38, -.58), (.47, -.58), (.68, -.34), (.62, -.27), (.49, -.36), (.43, -.12), (.37, .10))); b.cord(q((.40, -.56), (.41, -.68)), .05 * s, c1, .05, z=1.14, sub=0, line=.006, gold=.5); b.cut(q((.22, -.32), (.32, -.50), (.40, -.55)), .02, .03, '#4a463f'); B(((-.44, .02), (-.62, .10), (-.66, .40), (-.56, .30), (-.50, .14)), .06)
    for a in (((-.38, .14), (-.46, .38), (-.40, .62)), ((-.22, .16), (-.20, .40), (-.28, .60)), ((.18, .14), (.24, .38), (.16, .60)), ((.30, .08), (.50, .26), (.46, .48))): b.cord(q(*a), .085 * s, c1, .08, .6, z=1.12, sub=5, line=.008, gold=.5)
    B(((-.16, -.10), (-.14, -.44), (.06, -.44), (.10, -.10)), .10, 1.16); b.blob(*q((-.03, -.56))[0], .12 * s, c1, .10, .11 * s, z=1.18, line=.008, gold=.5); b.cord(q((.02, -.34), (.24, -.24), (.40, -.18)), .06 * s, c1, .06, z=1.20, sub=4, line=.006, gold=.5); b.cord(q((-.62, -.62), (-.30, -.34), (.30, -.02)), .035 * s, c1, .05, z=1.22, sub=0, line=.006, gold=.5); b.cord(q((-.05, -.08), (.06, .10), (-.02, .26)), .07 * s, c1, .06, z=1.22, sub=4, line=.006, gold=.5)
    return b


def n4_front(res):
    z = .3; b = full(z, res, 44, 3.2, 4.7); s = 1 + z / D; b.form(curve([(b.x0 + .02, 4.25 * s), (-3 * s, 4.42 * s), (2 * s, 4.40 * s), (b.x1 - .02, 4.2 * s), (b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], 4), '#7a2a22', .10, .2, .1, line=.014); return b


def no_shadow(make):
    """Somebody who moves far away before the sky: his shadow would stay behind on it."""
    def made(f, z): o = make(f, z); o.visible_shadow = False; return o
    return made


def left_alone(M, f): import story_figures as F; F.nobody(M); F.trunk_down(M, f)


NIGHT_ = dict(high='#070b1e', mid='#152446', low='#34456a'); DAWN = dict(high='#3c4c64', mid='#8c98a0', low='#d8c4ac'); LASTL = dict(high='#3a1f3a', mid='#a84a44', low='#f2a45c'); MARKET = dict(high='#3f86a8', mid='#b4d4c4', low='#f8e8bc')


def stars(res):
    b = sky(res, **NIGHT_, clouds=()); g = random.Random(6); s = 1 + 10.5 / D
    for k in range(150): x, y = g.uniform(-8, 8) * s, (-4.6 + 5.2 * g.random() ** 1.4) * s; b.blob(x, y, g.choice((.018, .024, .034)) * s, '#e8e4cc', .02, z=.05, line=0)
    return b


SCENES = {
    'tarain2_1': dict(
        boards=[('sky', 10.5, stars), ('far', 9.4, n1_far), ('a', 8.2, n1_a), ('b', 5.8, n1_b), ('c', 2.9, n1_c), ('front', .5, n1_front)],
        actors=[('gone', 9.0, group(*[ghur((GL, GA)[k % 2], -7.0 + .82 * k, 1.13 + .02 * (k % 3), .50, k * 3 % 8, 'idle', c='#3a3040') for k in range(6)]))],
        frames={}, move=dict(gone=dict(go=[-.06, 0], bob=[.01, 5])), lamps=[[-1.45, 3.05, 2.6, 2.85], *[[x, 1.86 + .50, 1.0, 5.75] for x in (-5.0, -.9, 3.0, 7.0)], *[[x, 1.22 + .36, .62, 8.15] for x in (-6.6, -3.9, -1.5, 1.1, 3.8, 6.5)]],
        light=dict(key=.32, fill=.95, foot=.55, tint=(1., .72, .5), sky=(.36, .46, 1.)), cam=[[0, .6, .05, .2], [.55, 0, 0, .7], [1, -.6, -.1, 1.3]], dust=dict(n=40, y=[-.5, 3.4], z=[2, 8], go=[.02, -.22], r=.014, a=.8, c='#ffa24a')),
    'tarain2_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **DAWN, clouds=((-3.8, -2.6, 3.0, .42, 7), (3.0, -2.9, 2.4, .34, 6)))), ('far', 9.2, n2_far), ('mid', 5.8, n2_mid), ('dust2', 4.6, lambda r: puffs(r, 4.6, 5, ((-6.4, 2.3, 1.7, 5), (-1.9, 2.36, 1.3, 4), (2.6, 2.3, 1.9, 6), (6.4, 2.34, 1.5, 4)), ('#d8d4c4', '#8c8a80'))), ('ground', 2.7, n2_ground), ('dust1', 1.4, lambda r: puffs(r, 1.4, 9, ((1.2, 3.92, 1.5, 5), (6.6, 3.82, 1.9, 6)), ('#dcd6c4', '#908c80'))), ('front', .5, n2_front)],
        actors=[('wing', 6.4, group(*[ghur(GA, x, 1.72 + .05 * (k % 2), 1.04, k * 3 % 8, c=('#8a1a22', '#2f5a6c')[k % 2], also=back_shot) for k, x in enumerate((-6.8, -5.0, -3.2, -1.4))], *[raj(x, 1.70, 1.02, k * 3 % 8, flip=True, also=sword(-45)) for k, x in enumerate((1.6, 3.3))])), ('second', 3.4, ghur(GA, 1.35, 2.86, 1.60, 4, c='#2f5a6c', also=back_shot)), ('chaser', 2.9, raj(5.6, 3.02, 1.72, 1, 'jhala', '#d98a1e', flip=True, also=sword(-45))), ('first', 2.0, ghur(GA, -3.0, 3.34, 2.15, 0, also=back_shot))],
        frames=dict(first=8, second=8, chaser=8), move=dict(ground=dict(tile=1, go=[2.2, 0]), front=dict(tile=1, go=[2.4, 0]), first=dict(fps=11, bob=[.03, 8]), second=dict(fps=11, phase=.35, go=[-.03, 0]), chaser=dict(fps=9, phase=.6, go=[.05, 0]), wing=dict(go=[-.05, 0], bob=[.02, 6]), dust1=dict(bob=[.05, .9]), dust2=dict(bob=[.05, .7, 1])),
        light=dict(key=.80, fill=1.1, tint=(1., .88, .76)), cam=[[0, .5, 0, 0], [1, -.5, 0, .8]], dust=dict(n=70, y=[.6, 3.6], z=[1, 6], go=[1.2, -.08], r=.028, a=.5, c='#e8e0cc')),
    'tarain2_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **LASTL, sun=(4.4, .35, .66), clouds=((-3.8, -2.6, 2.8, .42, 7), (1.0, -3.0, 1.9, .32, 5)))), ('far', 9.2, n3_far), ('mid', 5.6, n3_mid), ('ground', 2.7, n3_ground), ('front', .5, n3_front)],
        actors=[('birds', 7.6, person('bird', 5.2, -1.9, .6)), ('rider', 8.4, no_shadow(rider('prithviraj', None, -4.1, 1.42, .74, '#d9861e', i=2, n=8, flip=True))), ('elephant', 2.3, lambda f, z: rider('elephant', None, -.2, 3.22, 2.30, '#d98a1e', anim='idle', i=(0, 1, 2, 3)[f], n=8, also=lambda M: left_alone(M, f))(0, z))],
        frames=dict(birds=8, elephant=4), move=dict(birds=dict(fps=7, go=[-.12, -.02]), rider=dict(go=[-.07, 0], bob=[.012, 9]), elephant=dict(fps=.9, order=[0, 1, 2, 3, 2, 1])),
        light=dict(tint=(1., .60, .40), key=.95), cam=[[0, -.5, -.05, 0], [.55, 0, 0, .6], [1, .5, .05, 1.2]], dust=dict(n=50, y=[-1, 3.4], z=[1, 8], go=[-.06, -.02], r=.024, a=.5, c='#ffb880')),
    'tarain2_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **MARKET, clouds=((-4.0, -2.9, 2.4, .42, 6), (3.0, -3.05, 1.9, .34, 5)))), ('street', 7.6, n4_street), ('table', 3.2, n4_table), ('hand', 1.3, n4_hand), ('front', .3, n4_front)],
        actors=[('buyer', 6.6, group(person('counsel', -5.0, 2.16, 1.50, gear='minister', bow=8), person('waiting', -2.9, 2.18, 1.45, flip=True, kind='villagerw')))],
        frames={}, move=dict(hand=dict(bob=[.035, .9])),
        cam=[[0, -.4, -.05, 0], [.5, 0, .05, .5], [1, .25, .15, 1.1]], dust=dict(n=34, y=[-2, 3], z=[1, 6], go=[.04, -.02], r=.020, a=.6, c='#fff0c4')),
}
