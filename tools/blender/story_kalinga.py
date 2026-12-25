"""Kalinga, about 261 BCE: the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md.
The plain between Dhauli and Sisupalgarh is flat (measured). No fallen people are shown."""
from story_hydaspes import *

LUSH = ('#1c3c22', '#4f8442', '#a3bc62'); PALM = ('#24461f', '#7f9c44', '#b5bc62'); EARTHW = ('#b98a5c', '#8a5e3c', '#4c3020'); DARKG = [('#3a3638', '#938a7c', '#665f58'), ('#403a38', '#9c9080', '#6e665a')]; GNEISS = [('#4a4448', '#aaa196', '#7a736e'), ('#524a48', '#b6aa98', '#867a70')]


def palms(b, z, f, spots, cols=PALM):
    """Palmyra palms: a bare straight trunk and a round head of stiff fans: (place, height)."""
    s = 1 + z / D
    for k, (x, h) in enumerate(spots):
        X, Y, H = x * s, (f(x) + .05) * s, h * s; q = .05 * H * (-1) ** k; b.cord([(X, Y), (X + q * .6, Y - H * .5), (X + q, Y - H * .86)], .055 * H, '#5c4632', .06, .25, z=.30, sub=6, line=.010); [b.cut([(X + q * v - .022 * H, Y - H * v * .86), (X + q * v + .022 * H, Y - H * (v * .86 + .006))], .012, .012, '#3a2a1c', sub=0) for v in np.linspace(.12, .94, 9)]
        for j, a in enumerate(np.linspace(math.radians(200), math.radians(-20), 11)): b.leaf(X + q, Y - H * .86, -a, .24 * H, .11 * H, cols[0], cols[1 + j % 2], .06, .34 + .006 * j, True)


def hut(b, s, x, y, w, h, c='#d9b888', seed=0):
    """A house of mud with a deep roof of thatch, as they still stand in Odisha."""
    X, Y, w, h = x * s, y * s, w * s, h * s; b.form([(X - w * .5, Y), (X - w * .5, Y - h * .55), (X + w * .5, Y - h * .55), (X + w * .5, Y)], shaded(c, X, w), .08, .03, .40, line=.010); b.form([(X - w * .10, Y), (X - w * .10, Y - h * .42), (X + w * .10, Y - h * .42), (X + w * .10, Y)], '#2e1a10', .0, .02, .48, line=.008); b.form(curve([(X - w * .70, Y - h * .42), (X - w * .40, Y - h * .82), (X, Y - h * 1.12), (X + w * .40, Y - h * .82), (X + w * .70, Y - h * .42), (X, Y - h * .50)], 4, True), '#a8803f', .14, .10, .52, line=.012)
    for q in np.linspace(-.56, .56, 13): b.cut([(X + w * q, Y - h * .48), (X + w * q * .30, Y - h * 1.02)], .012, .014, '#6e4e22', sub=0)


def earthwall(b, s, x0, x1, y, h, st=EARTHW):
    """The rampart of the city: a high bank of earth with a facing of brick, a walk of timber on top; two gates in each side (excavated)."""
    X0, X1, Y, H = x0 * s, x1 * s, y * s, h * s; b.form([(X0 - .9 * H, Y), (X0, Y - H), (X1, Y - H), (X1 + .9 * H, Y)], lambda X, Q, d: lin(st[0]) * (.84 + .12 * np.sin(X * 1.6) + .06 * np.sin(Q * 30))[..., None], .12, .3, .12, line=.014); [b.cut([(X0 - .9 * H * (1 - t), Y - H * t), (X1 + .9 * H * (1 - t), Y - H * t)], .012, .012, st[2], sub=0) for t in (.2, .4, .6, .8)]
    b.form([(X0, Y - H), (X0, Y - H * 1.16), (X1, Y - H * 1.16), (X1, Y - H)], '#8a5a34', .10, .03, .26, line=.012); n = int((X1 - X0) / (.16 * s))
    for k in range(n): x = X0 + (X1 - X0) * (k + .5) / n; b.form([(x - .055 * s, Y - H * 1.12), (x - .055 * s, Y - H * 1.34), (x, Y - H * 1.42), (x + .055 * s, Y - H * 1.34), (x + .055 * s, Y - H * 1.12)], '#7a4a2a', .06, .02, .28, line=.008)
    for t in (.30, .72):
        x = X0 + (X1 - X0) * t
        for q in (-1, 1): b.form([(x + q * .52 * s - .26 * s, Y), (x + q * .52 * s - .22 * s, Y - H * 1.62), (x + q * .52 * s + .22 * s, Y - H * 1.62), (x + q * .52 * s + .26 * s, Y)], shaded(st[0], x + q * .52 * s, .5 * s), .14, .12, .32, line=.014); b.form([(x + q * .52 * s - .34 * s, Y - H * 1.60), (x + q * .52 * s - .20 * s, Y - H * 1.98), (x + q * .52 * s + .20 * s, Y - H * 1.98), (x + q * .52 * s + .34 * s, Y - H * 1.60)], '#a8703c', .12, .06, .36, line=.012); [b.cut([(x + q * .52 * s + u * .27 * s, Y - H * 1.62), (x + q * .52 * s + u * .17 * s, Y - H * 1.95)], .014, .014, '#5a3416', sub=0) for u in (-.8, -.4, 0, .4, .8)]
        b.form([(x - .28 * s, Y), (x - .28 * s, Y - H * .98), (x + .28 * s, Y - H * .98), (x + .28 * s, Y)], '#3a2012', .02, .03, .36, line=.012); [b.cut([(x + u * .28 * s, Y), (x + u * .28 * s, Y - H * .96)], .014, .014, '#1c0e08', sub=0) for u in (-.5, 0, .5)]; b.form([(x - .34 * s, Y - H * .98), (x - .34 * s, Y - H * 1.22), (x + .34 * s, Y - H * 1.22), (x + .34 * s, Y - H * .98)], '#8a5a34', .10, .03, .38, line=.012)


# ------------------------------------------------------------------ 1. The river and the walled city, in the morning before
def k1_far(res):
    z = 8.2; b = ground(res, z, flat(.92, .03), ('#4f7a40', '#a4b860', '#2f5228'), 11, 40, 0, LUSH, y0=-2.8); s = 1 + z / D; woods(b, z, lambda x: .86, -7.9, 7.9, 44, 12, LUSH, (.34, .56), .10, .08); g = random.Random(5)
    for x in (-3.2, -2.1, -.6, .9, 2.1, 3.3, 4.6): w = g.uniform(.5, .8) * s; X, Y = app(x, .62, z); b.form([(X - w * .5, Y), (X - w * .5, Y - .30 * s), (X + w * .5, Y - .30 * s), (X + w * .5, Y)], '#d9b888', .06, .03, .09, line=.010); b.form([(X - w * .62, Y - .26 * s), (X, Y - .66 * s), (X + w * .62, Y - .26 * s)], '#a87a3c', .10, .06, .12, line=.010)      # roofs of thatch behind the wall
    earthwall(b, s, -4.4, 5.6, 1.16, .52); palms(b, z, lambda x: .98, ((-6.9, 1.9), (-6.1, 1.5), (7.2, 1.8))); return b
def k1_river(res):
    z = 6.4; b = full(z, res, 13, .6, 4.4); s = 1 + z / D; river(b, s, 1.30, 4.38, ('#3a7a84', '#a8d0bc'), 5, '#e2f2e0', 5); pads(b, s, 2.4, 7.6, 1.62, 1.95, 16, 7); X, Y = app(-2.6, 1.74, z); L = 1.7 * s; b.form(curve([(X - L * .52, Y - .20 * s), (X - L * .34, Y), (X + L * .30, Y), (X + L * .54, Y - .24 * s), (X + L * .28, Y - .13 * s), (X - L * .30, Y - .12 * s)], 5, True), '#7a4a28', .12, .12, .3, line=.012); b.cord([(X + L * .1, Y - .1 * s), (X - L * .15, Y - 1.0 * s)], .03 * s, '#a87a48', .04, z=.4, sub=0); return b      # an empty boat
def k1_ground(res): z = 2.9; b = ground(res, z, bumps(2.42, (-5.4, .28, 2.4), (6, .10, 2)), ('#6a8a3c', '#bcc468', '#40601f'), 14, 90, 12, LUSH); return b
def k1_front(res):
    b = ground(res, .5, bumps(3.86, (-7, .44, 2.2), (7, .44, 2.2)), ('#3c6428', '#8caa48', '#203c16'), 15, 70, 8, LUSH); [b.grass(x, 3.94, .9, 12, ('#1c4420', '#9ab850'), .35, .4, int(x * 5)) for x in (-7.4, -6.5, -5.5, 5.6, 6.6, 7.4)]; return b


# ------------------------------------------------------------------ 2. Afterwards: an empty field
def k2_far(res): z = 9.; b = ground(res, z, flat(1.06, .03), ('#6a6c64', '#a8a694', '#4a4c48'), 21, 30, 0, GREYC, y0=-2.6); s = 1 + z / D; woods(b, z, lambda x: 1.0, -7.9, 7.9, 30, 22, ('#2c3630', '#5e6c58', '#8c957c'), (.28, .48), .10, .1); earthwall(b, s, 1.4, 6.6, 1.24, .30, ('#8c7866', '#6a584a', '#3a3029')); palms(b, z, lambda x: 1.08, ((-6.6, 1.6), (-5.7, 1.3)), ('#2c3a2c', '#6c7a54', '#8f9670')); return b
def k2_mid(res): return ground(res, 5.8, flat(1.80, .05, 1), ('#74705c', '#b4ac8c', '#504c3c'), 22, 50, 8, GREYC, y0=.8)
def k2_ground(res):
    """What lies there: a wheel, a shield, spears, a bow, a drum. Between them young grass."""
    z = 2.7; b = ground(res, z, flat(2.58, .05, 2), ('#786a50', '#b8a684', '#4c4030'), 23, 70, 20, DRYC); s = 1 + z / D
    X, Y = app(-3.5, 3.40, z); R = 1.02 * s; w = '#7a4e2c'; n = 16; P = lambda t, r: (X + r * math.cos(t) * .96, Y - R * .80 + r * math.sin(t))      # a wheel of a chariot, half sunk; two spokes are gone, a piece of the rim is broken out
    b.cord([P(t, R) for t in np.linspace(-2.2, 3.55, 40)], .17 * s, w, .12, z=.40, sub=0, line=.014); b.cord([P(t, R * 1.03) for t in np.linspace(-2.1, 3.4, 40)], .05 * s, '#4a4642', .05, z=.54, sub=0, line=.006); [b.cord([P(k * 2 * math.pi / n, R * .16), P(k * 2 * math.pi / n, R * (.93 if k not in (10, 11) else .5))], .075 * s, w, .07, z=.36, sub=0, line=.008) for k in range(n) if k != 12]; b.blob(X, Y - R * .80, .20 * s, '#8a5c34', .14, z=.46, line=.012); b.blob(X, Y - R * .80, .09 * s, '#c89a3c', .10, z=.60, line=.008, gold=.6)
    [b.grass(X + u * s, Y + .04 * s, h * s, 8, ('#3f6a2c', '#a4c05c'), .35, .74, k) for k, (u, h) in enumerate(((-.75, .30), (-.42, .40), (-.08, .46), (.28, .42), (.62, .36), (.95, .24)))]
    for x, y, a, L in ((.55, 3.10, -1.32, 1.9), (1.35, 3.24, -1.75, 1.5), (-1.15, 3.16, -1.82, 1.7)):      # spears that still stand; near the middle, because further out one would see the side of the board and a pole would look like a plank
        X, Y = app(x, y, z); e = (X + L * s * math.cos(a), Y + L * s * math.sin(a)); b.cord([(X, Y), e], .060 * s, '#7a5230', .06, z=.22, sub=0, line=.010); c, q = math.cos(a), math.sin(a); b.form([(e[0] - q * .07 * s, e[1] + c * .07 * s), (e[0] + c * .34 * s, e[1] + q * .34 * s), (e[0] + q * .07 * s, e[1] - c * .07 * s)], '#a8a8a4', .08, .04, .24, line=.010, gold=.3)
    X, Y = app(3.3, 3.44, z); b.form(curve([(X + .30 * s * math.cos(t) * (1 + .15 * math.sin(t)), Y - .22 * s + .52 * s * math.sin(t) * .62) for t in np.linspace(0, 6.28, 18)[:-1]], 3, True), '#8a5a34', .14, .16, .40, line=.012); [b.cut([(X - .24 * s, Y - .22 * s + v * s), (X + .24 * s, Y - .22 * s + v * s)], .016, .016, '#d8b27a', sub=0) for v in (-.14, 0, .14)]
    b.cord([app(4.3, 3.62, z), app(5.0, 3.40, z), app(5.9, 3.44, z), app(6.6, 3.68, z)], .07 * s, '#8a5c30', .07, z=.42, sub=8, line=.010); b.cut([app(4.3, 3.62, z), app(5.3, 3.72, z)], .014, .0, '#e2d6b4', sub=0); return b
def k2_front(res):
    b = ground(res, .5, bumps(3.92, (-7, .36, 2.2), (7, .36, 2.2)), ('#4c4632', '#8e8664', '#2a261a'), 24, 60, 12, GREYC); return b


# The script of Ashoka's time (Brahmi), drawn by us stroke by stroke after the Unicode chart. x to the right, y down, the sign one high.
_arc = lambda cx, cy, rx, ry, a, b, n=9: [(cx + rx * math.cos(math.radians(t)), cy + ry * math.sin(math.radians(t))) for t in np.linspace(a, b, n)]
_DA = [(0, 0), (0, .24), *_arc(0, .5, .34, .26, -90, 90), (0, .76), (0, 1)]; _VA = [[(.1, 0), (.1, .54)], _arc(.1, .77, .22, .22, 0, 360, 15)]; _PA = [(0, 0), (0, .72), *_arc(.24, .72, .24, .26, 180, 0), (.48, .64)]
_YA = [[(.38, 0), (.38, .80)], [(0, .66), *_arc(.19, .74, .19, .24, 180, 0)], [*_arc(.57, .74, .19, .24, 180, 0), (.76, .66)]]; _LA = [(.62, 0), (.62, .72), *_arc(.40, .74, .22, .24, 0, 180), (.18, .68), (-.10, .68)]; _HA = [(0, 0), (0, .72), *_arc(.22, .74, .22, .24, 180, 0), (.44, .68), (.70, .68)]
_JA = [[(.42, 0), *_arc(.30, .25, .26, .24, -90, -270), (.42, .49)], [(.42, .49), *_arc(.30, .74, .26, .24, -90, -270), (.42, .98)]]
SIGNS = dict(de=[_DA, [(0, .02), (-.36, .02)]], va=[*_VA, [(.1, .02), (.46, .02)]], nam=[[(.24, 0), (.24, .94)], [(0, .94), (.50, .94)], [(.24, -.24), (.24, -.17)]], pi=[_PA, [(0, .02), (.28, .02), (.28, -.18)]], ye=[*_YA, [(.38, .02), (.04, .02)]], ya=_YA, da=[_DA],
             si=[[(.30, 0), (.30, .72), *_arc(.54, .72, .24, .26, 180, 0), (.78, .64)], [(.30, .52), (.18, .48), (.04, .58), (.0, .74), (0, 1)], [(.30, .02), (.60, .02), (.60, -.18)]], la=[_LA, [(.62, .02), (.92, .02)]], ja=[*_JA, [(.42, .49), (.72, .49)]], he=[_HA, [(0, .02), (-.34, .02)]], vam=[*_VA, [(.1, -.24), (.1, -.17)]],
             a=[[(.44, 0), (.44, 1)], [(0, 0), (.04, .28), (.24, .49), (.04, .70), (0, 1)], [(.24, .49), (.70, .49)]], ha=[_HA, [(0, .02), (.32, .02)]])
WORDS = ['de va nam pi ye'.split() + [' '] + 'pi ya da si'.split(), 'la ja'.split() + [' '] + 'he vam'.split() + [' '] + 'a ha'.split()]      # "devanampiye piyadasi laja hevam aha": the king Piyadasi, Beloved-of-the-Gods, speaks thus


def write(b, signs, x, y, h, c, w=.036):
    """Cuts the signs into the stone; x, y is the upper left corner on the board, h the height of a sign."""
    for q in signs:
        if q == ' ': x += .45 * h; continue
        P = SIGNS[q]; lo, hi = min(p[0] for L in P for p in L), max(p[0] for L in P for p in L)
        for L in P: b.cut([(x + (p[0] - lo) * h, y + p[1] * h) for p in L], w, w, c, sub=0)
        x += (hi - lo + .30) * h


# ------------------------------------------------------------------ 3. Words are cut into stone
def k3_far(res): z = 9.2; b = full(z, res, 31, -2.8, 2.8); s = 1 + z / D; b.crag(crest(z, bumps(1.10, (-5.5, 1.3, 1.9), (-2.2, .8, 1.6), (2.0, .5, 1.6)), .03), b.x0, b.x1, 1.9 * s, .44, DRY, 35, thick=.12, step=.03, scrub=(.30, WOOD_A)); return b
def k3_mid(res): z = 6.; b = ground(res, z, flat(1.78, .06, 1), ('#9a7a44', '#d6b878', '#624a24'), 32, 60, 10, DRYC, y0=-1.8); woods(b, z, lambda x: 1.72, -7.8, -.8, 12, 33, WOOD_A, (.6, .95), .16, .3); return b
def k3_rock(res):
    """A great boulder, smoothed on one side, with the first words of the inscription."""
    z = 4.; b = full(z, res, 34, -4.7, 4.0); s = 1 + z / D; f = lambda X: (2.9 - 6.0 * max(0., 1 - abs((X / s - 5.4) / 4.6) ** 3.2)) * s if abs(X / s - 5.4) < 4.6 else 9.; b.crag(f, .8 * s, b.x1 - .02, 2.9 * s, .95 * s, GNEISS, 36, z=.05, thick=.16, step=.05, scrub=(.05, WOOD_A))
    b.form(curve([(2.15 * s, 2.35 * s), (2.05 * s, .2 * s), (2.7 * s, -1.75 * s), (4.4 * s, -2.25 * s), (6.6 * s, -2.15 * s), (7.7 * s, -1.4 * s), (7.8 * s, 1.0 * s), (7.4 * s, 2.35 * s), (4.6 * s, 2.55 * s)], 6, True), lambda X, Y, d: lin('#b0a594') * (.90 + .08 * np.sin(X * 2 + Y) + .05 * np.sin(X * 5 + 3 * np.sin(Y * 3)) * np.sin(Y * 7 + 2 * np.sin(X * 2.3)))[..., None], .06, .3, .62, line=.012)
    write(b, WORDS[0], 2.62 * s, -1.05 * s, .50 * s, '#4e463e'); write(b, WORDS[1][:5], 2.40 * s, -.10 * s, .50 * s, '#4e463e')      # the mason has only begun: his chisel is where the third line begins
    for y in (-1.42, -.47, .48): b.cut([(2.3 * s, y * s), (7.5 * s, (y - .02) * s)], .010, .010, '#8a8072', sub=0)      # the lines drawn beforehand
    return b
def k3_ground(res): return ground(res, 2.9, flat(2.62, .06, 2), ('#a8864c', '#e0c488', '#6c5228'), 37, 80, 26, DRYC)
def k3_front(res):
    b = ground(res, .5, bumps(3.92, (-7, .40, 2.2), (7, .34, 2.2)), ('#6a5428', '#b89c58', '#3c2e12'), 38, 70, 14, DRYC); [b.grass(x, 3.98, .9, 12, ('#4a4a1c', '#b8b060'), .35, .4, int(x * 5)) for x in (-7.4, -6.4, -5.4)]; return b


# ------------------------------------------------------------------ 4. The stone elephant above the river
def k4_far(res):
    z = 9.2; b = ground(res, z, flat(1.02, .03), ('#5a7a48', '#b0bc70', '#38562c'), 41, 40, 0, LUSH, y0=-1.8); s = 1 + z / D; woods(b, z, lambda x: .96, -7.9, 7.9, 40, 42, LUSH, (.26, .44), .10, .08); river(b, s, 1.26, 1.60, ('#5a8a90', '#e8d8a8'), 7, '#fff0c8', 5); woods(b, z, lambda x: 1.70, -7.9, 7.9, 30, 47, LUSH, (.26, .46), .16, .3); palms(b, z, lambda x: 1.5, ((3.3, 1.5), (4.2, 1.9), (7.0, 1.6))); return b
def k4_village(res): z = 6.6; b = ground(res, z, flat(1.80, .05, 1), ('#6c8a40', '#c0c468', '#466022'), 43, 60, 6, LUSH, y0=-.6); s = 1 + z / D; [hut(b, s, x, y, w, h, c) for x, y, w, h, c in ((2.7, 2.02, .95, .95, '#c9a070'), (6.9, 2.00, .95, .95, '#d9b888'), (3.7, 2.14, 1.15, 1.15, '#d9b888'), (6.0, 2.18, 1.2, 1.2, '#c48a5c'))]; woods(b, z, lambda x: 1.80, .6, 1.8, 5, 9, LUSH, (.5, .8), .1, .3); return b
def k4_rock(res):
    """The rock from which the elephant comes; below it the smoothed face with its lines."""
    z = 2.6; b = full(z, res, 44, -4.7, 4.7); s = 1 + z / D; f = lambda X: (3.2 - 6.0 * max(0., 1 - abs((X / s + 6.6) / 4.0) ** 3.4)) * s if abs(X / s + 6.6) < 4.0 else 9.; b.crag(f, b.x0, -2.6 * s, 3.3 * s, 1.0 * s, DARKG, 46, z=.05, thick=.16, step=.05, scrub=(.10, LUSH)); return b
def k4_ledge(res):
    z = 1.9; b = full(z, res, 45, .8, 4.7); s = 1 + z / D; f = lambda x: 2.30 + .10 * math.sin(x * 1.3) + 1.75 * max(0., min(1., (x - .9) / 1.7)) ** 1.6; xs = np.linspace(-8.1, 8.1, 90); b.form([(x * s, f(x) * s) for x in xs] + [(b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], lambda X, Y, d: lin('#8f8574') * (.80 + .10 * np.sin(X * 1.7 + Y * 2) + .06 * np.sin(X * 4 + 3 * np.sin(Y * 3.3)) * np.sin(Y * 8 + 2 * np.sin(X * 2.1)))[..., None], .12, .5, .1, line=.014); g = random.Random(3)
    write(b, WORDS[0] + [' '] + WORDS[1], -6.7 * s, 2.80 * s, .22 * s, '#6e6558', .020)
    for r in range(5):      # the rest is worn: only the light shows that there were lines
        y = 3.14 + .24 * r
        for x in np.arange(-6.6 + .1 * r, -.3 - .1 * r, .16):
            if g.random() < .7: b.cut([((x + g.uniform(-.03, .03)) * s, (y - .05) * s), ((x + g.uniform(-.03, .03)) * s, (y + g.uniform(.0, .05)) * s)], .018, .014, '#857a6a', sub=0)
    for k, (x, y) in enumerate(((1.7, 3.7), (3.0, 4.3), (5.2, 4.35), (-7.4, 2.7), (.6, 2.62))): b.grass(x * s, y * s, .30 * s, 9, ('#2c5424', '#9ab452'), .35, .4, k)
    return b
def k4_front(res):
    b = ground(res, .5, bumps(4.05, (-7, .20, 2.2), (6.5, .55, 2.4)), ('#33582a', '#84a048', '#1a3214'), 48, 70, 8, LUSH); [b.grass(x, 4.0, 1.0, 12, ('#1c4420', '#9ab850'), .35, .4, int(x * 5)) for x in (4.6, 5.7, 6.6, 7.4)]; return b


SOFTM = dict(high='#3a84a4', mid='#a9d2c4', low='#fbe8b4'); ASHEN = dict(high='#58666e', mid='#a4a69c', low='#d8c8a4'); WARMD = dict(high='#3f84a4', mid='#b4cfb8', low='#f6dfa4'); EVEN = dict(high='#4a5c8a', mid='#d8a088', low='#ffd28c')


SCENES = {
    'kalinga_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **SOFTM, sun=(4.9, -2.2, .42), clouds=((-3.8, -2.7, 2.6, .46, 7), (.8, -3.0, 1.8, .34, 5)))), ('far', 8.2, k1_far), ('river', 6.4, k1_river), ('ground', 2.9, k1_ground), ('front', .5, k1_front)],
        actors=[('birds', 7.6, person('bird', -1.2, -1.3, .55)), ('host', 2.8, group(jumbo(-5.9, 2.92, 1.60, 0), person('aside', -3.85, 2.98, 1.66, gear='spearman'), person('aside', -3.1, 3.04, 1.66, gear='spearman'))), ('ashoka', 2.2, rider('ashoka', None, -.7, 3.26, 2.10, '#a5241a', anim='idle', i=0, n=8)), ('guard', 2.0, person('aside', 1.55, 3.36, 2.00, gear='swordsman'))],
        frames=dict(birds=8), move=dict(birds=dict(fps=7, go=[.13, -.015]), river=dict(bob=[.012, 1.1])),
        cam=[[0, -.6, 0, 0], [.55, .1, 0, .6], [1, .6, -.1, 1.2]], dust=dict(n=34, y=[-1, 3.2], z=[2, 8], go=[.04, -.02], r=.018, a=.55, c='#fff6d4')),
    'kalinga_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **ASHEN, clouds=((-4.2, -2.5, 3.2, .52, 7), (3.4, -2.8, 2.8, .46, 7)))), ('far', 9., k2_far), ('mid', 5.8, k2_mid), ('ground', 2.7, k2_ground), ('front', .5, k2_front)],
        actors=[('birds', 7.6, person('bird', -.6, -1.1, .62)), ('birds2', 7.4, person('bird', .9, -1.5, .5)), ('woman', 5.0, person('upright', 1.9, 2.28, 1.30, flip=True, gear='ladyold', phase=2))],
        frames=dict(birds=8, birds2=8), move=dict(birds=dict(fps=6, go=[.10, -.01]), birds2=dict(fps=7, phase=.4, go=[.11, -.02])),
        light=dict(key=.85, tint=(1., .88, .74)), cam=[[0, .6, -.05, 0], [.55, 0, 0, .5], [1, -.5, .10, 1.2]], dust=dict(n=40, y=[-1, 3.4], z=[1, 8], go=[-.10, -.02], r=.020, a=.45, c='#efe6cc')),
    'kalinga_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **WARMD, clouds=((-4.4, -2.6, 2.6, .46, 7), (-.4, -3.0, 1.8, .34, 5)))), ('far', 9.2, k3_far), ('mid', 6., k3_mid), ('rock', 4., k3_rock), ('ground', 2.9, k3_ground), ('front', .5, k3_front)],
        actors=[('guards', 4.8, group(person('aside', -5.9, 2.36, 1.50, gear='spearman'), rider('ashoka', None, -4.0, 2.40, 1.35, '#a5241a', anim='idle', i=1, n=8, also=no_rider))), ('mason', 2.7, person('chiseling', 1.55, 3.10, 2.10)), ('scribe', 2.4, person('reading', .15, 3.28, 2.05)), ('ashoka', 2.1, person('besieger', -2.35, 3.40, 2.35, gear='ashoka', bow=22))],
        frames=dict(mason=4, ashoka=4), move=dict(mason=dict(fps=4, order=[0, 1, 2, 2, 1, 0, 0]), ashoka=dict(fps=.5)),
        light=dict(tint=(1., .82, .60)), cam=[[0, -.6, 0, .2], [.55, .1, 0, .6], [1, .75, -.10, 1.4]], dust=dict(n=44, y=[-2, 3.2], z=[2, 6], go=[-.04, .03], r=.018, a=.6, c='#fff0cc')),
    'kalinga_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **EVEN, sun=(3.2, -.75, .56), clouds=((-1.4, -2.8, 2.6, .42, 7), (5.4, -2.7, 2.2, .36, 6)))), ('far', 9.2, k4_far), ('village', 6.6, k4_village), ('rock', 2.6, k4_rock), ('ledge', 1.9, k4_ledge), ('front', .5, k4_front)],
        actors=[('birds', 7.8, person('bird', 1.2, -1.6, .55)), ('elephant', 2.75, person('rock_elephant', -2.95, 2.66, 2.55)), ('people', 5.2, group(person('upright', 3.9, 2.55, 1.55, flip=True, gear='lady', phase=5), person('seated', 5.6, 2.62, 1.50, flip=True, gear='farmhand')))],
        frames=dict(birds=8), move=dict(birds=dict(fps=7, go=[.12, -.015])),
        light=dict(tint=(1., .74, .52)), cam=[[0, .5, .05, .2], [.55, 0, 0, .6], [1, -.5, -.05, 1.3]], dust=dict(n=40, y=[-1, 3.2], z=[2, 7], go=[.04, -.02], r=.020, a=.6, c='#ffe2ac')),
}
