"""The Hydaspes, 326 BCE: the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md."""
from story_tarain2 import *

STORMG = ('#3a4a34', '#6f8254', '#1e2a1c'); WETW = ('#0c1c18', '#2c4a34', '#547450'); SALT = [('#4a3a34', '#b09078', '#7c6254'), ('#52423a', '#bca084', '#8a6e5c')]


def river(b, s, y0, y1, cols, seed=1, glints='#cfe0dc', n=5):
    """A big river in flood: long braided strands, no plants."""
    a, c = (lin(q) for q in cols); b.form([(b.x0 + .02, y0 * s), (b.x1 - .02, y0 * s), (b.x1 - .02, y1 * s), (b.x0 + .02, y1 * s)], lambda X, Y, d: a + (c - a) * np.clip(.12 + .42 * np.maximum(0, np.sin(Y * 40 / s + 3.2 * np.sin(X * 1.3 + Y * 2) + X * .8)) ** 2 + .30 * smooth(1 - (Y / s - y0) / .4), 0, 1)[..., None], .02, .03, .10, line=.012); g = random.Random(seed)
    for k in range(int((b.x1 - b.x0) * n)): x, y = g.uniform(b.x0 + .4, b.x1 - .4), (y0 + .06 + (y1 - y0 - .1) * g.random() ** .8) * s; w = g.uniform(.14, .5) * s; b.cut([(x - w, y), (x - w * .3, y - .03 * s), (x + w * .3, y + .02 * s), (x + w, y - .01 * s)], .020, -.012, glints, sub=4)


def shine(b, s, x, y, h, w=.5, c='#e88a34'):
    """The light of a fire on the water below it."""
    g = random.Random(int(x * 10) + 77)
    for k in range(9): v = k / 8; q = w * (.35 + .65 * g.random()) * (.5 + v); b.cut([((x - q) * s, (y + h * v) * s), ((x + q) * s, (y + h * v + .01) * s)], .030, -.014, c, sub=0)


# ------------------------------------------------------------------ 1. Fires on both banks
def h1_far(res):
    """The other bank: flat land (measured), trees, a long row of fires."""
    z = 8.6; b = ground(res, z, flat(.62, .02), ('#1c2438', '#38425a', '#101626'), 11, 8, 0, NWOODS, y0=-2.2); s = 1 + z / D; woods(b, z, lambda x: .56, -7.9, 7.9, 46, 32, NWOODS, (.30, .52), .12, .1); river(b, s, .98, 4.4, ('#0f1c34', '#33506e'), 3, '#7f9ab4', 4)
    for k in range(12): x = -7.2 + 1.3 * k + .3 * math.sin(k * 2.3); fire(b, s, x, .90, .085, .5, .8); shine(b, s, x, 1.08, .55, .10)
    return b
def h1_ground(res):
    z = 3.; b = ground(res, z, bumps(2.36, (-5.6, .24, 2.4), (6, .10, 2)), ('#2a2c38', '#5c5862', '#161822'), 14, 60, 18, NWOODS); s = 1 + z / D; fire(b, s, -3.05, 3.12, .38, .5)
    X, Y = app(5.6, 2.96, z); w = 3.2 * s; h = 1.9 * s; b.form([(X - w * .56, Y), (X - w * .06, Y - h), (X + w * .06, Y - h), (X + w * .56, Y)], shaded('#8a7a62', X, w), .16, .06, .24, line=.014); b.form([(X - w * .15, Y), (X, Y - h * .70), (X + w * .15, Y)], '#120d10', .0, .03, .42, line=.012); b.form([(X - w * .15, Y), (X, Y - h * .70), (X - w * .30, Y - h * .02)], '#a08c6c', .05, .03, .44, line=.012); [b.cut([(X + w * u, Y - .03), (X + w * u * .2, Y - h * .97)], .014, .016, '#3a3028', sub=0) for u in (-.42, .30, .42)]; return b
def h1_front(res): return ground(res, .5, bumps(3.92, (-7, .40, 2.2), (7, .40, 2.2)), ('#141620', '#3c3a44', '#0a0c12'), 15, 60, 10, NWOODS)


# ------------------------------------------------------------------ 2. The storm: over the river by night
def h2_bolt(res):
    z = 10.2; b = full(z, res, 21, -4.4, 1.0); s = 1 + z / D; g = random.Random(12); L = [(1.6, -4.2)]
    while L[-1][1] < .3: L.append((L[-1][0] + g.uniform(-.55, .42), L[-1][1] + g.uniform(.25, .5)))
    b.cord([(x * s, y * s) for x, y in L], .16 * s, '#fdfbff', .06, .55, z=.1, sub=0, line=0)
    for k, sg in ((3, -1), (5, 1), (8, -1)):
        x, y = L[k]; M = [(x, y)]
        for _ in range(5): M.append((M[-1][0] + sg * g.uniform(.15, .5), M[-1][1] + g.uniform(.15, .36)))
        b.cord([(p * s, q * s) for p, q in M], .085 * s, '#e6ecff', .05, .8, z=.1, sub=0, line=0)
    return b
def h2_hills(res): z = 8.8; b = full(z, res, 22, -3.2, 2.6); s = 1 + z / D; b.crag(crest(z, eased('hydaspes_2', .70, 1.25), .02), b.x0, b.x1, 1.7 * s, .42, [('#1a2430', '#56687a', '#34424f'), ('#1e2830', '#5e7078', '#3a4850')], 25, thick=.12, step=.03, scrub=(.24, WETW)); return b
def h2_island(res):
    z = 7.; b = full(z, res, 23, -2.4, 4.2); s = 1 + z / D; river(b, s, .82, 4.1, ('#142632', '#4c6c78'), 5, '#a9c2c8', 6); b.form(curve([(-7.9 * s, 1.24 * s), (-6.5 * s, .86 * s), (-2.6 * s, .84 * s), (-1.2 * s, 1.16 * s), (-3.4 * s, 1.36 * s), (-7.9 * s, 1.40 * s)], 6, True), '#3c4c34', .10, .2, .2, line=.012); woods(b, z, lambda x: .84, -7.6, -1.9, 44, 26, WETW, (.62, 1.05), .30, .35); return b
def h2_water(res): 
    z = 3.4; b = full(z, res, 24, 1.6, 4.7); s = 1 + z / D; f = lambda x: 2.04 + .05 * math.sin(x * 2.2) + .025 * math.sin(x * 5.3 + 1); xs = np.linspace(-8.1, 8.1, 160); b.form([(x * s, f(x) * s) for x in xs] + [(b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], '#1c3440', .05, .08, .02, line=.014); river(b, s, 2.16, 4.68, ('#10222e', '#466672'), 6, '#b4ccd0', 6); g = random.Random(8)
    for x0 in (-6.6, -4.6, -2.6, -.6):      # the water breaks at the chests of the horses
        for q, w in ((.62, .5), (.95, 1.), (1.3, .7)): b.cut([((x0 + q * math.cos(t)) * s, (2.19 + .05 * q + .10 * q * math.sin(t)) * s) for t in np.linspace(.2 + q, 3.6 + q, 16)], .026 * w, -.014, '#d5e6e8', sub=0)
    return b
def h2_bank(res):
    """The bank, deep and soft: the ruts of wheels fill with water."""
    z = 2.7; b = full(z, res, 26, 1.2, 4.7); s = 1 + z / D; f = lambda x: 2.40 + 2.2 * max(0., (1.0 - x) / 2.6) ** 1.5; xs = np.linspace(-1.6, 8.1, 60); b.form([(x * s, f(x) * s) for x in xs] + [(b.x1 - .02, b.y1 - .02), (-1.6 * s, b.y1 - .02)], lambda X, Y, d: lin('#4a3a2a') * (.85 + .35 * np.sin(Y * 9 / s + 1.5 * np.sin(X * 1.2)) ** 2)[..., None], .10, .3, .12, line=.014); g = random.Random(8)
    for y in (3.02, 3.34, 3.66): b.cut([(x * s, (y + .05 * math.sin(x * 2 + y)) * s) for x in np.linspace(1.6, 8.0, 24)], .10, .07, '#1c1812'); b.cut([(x * s, (y + .012 + .05 * math.sin(x * 2 + y)) * s) for x in np.linspace(2.0, 7.9, 24)], .03, .0, '#8aa4a8')
    for _ in range(60): x, y = g.uniform(.8, 8), g.uniform(2.6, 4.5); b.stone(x * s, y * s, g.uniform(.04, .10) * s, ('#5a4a3a', '#33291e', '#80705c'), z=.3) if hasattr(b, 'stone') else b.blob(x * s, y * s, g.uniform(.04, .09) * s, '#5a4a38', .04, z=.3, line=.006)
    return b
def h2_mud(res):
    """Soft mud in front: the hooves and the wheels have gone in."""
    z = 1.9; b = full(z, res, 28, 2.4, 4.7); s = 1 + z / D; f = lambda x: 3.26 + .10 * math.sin(x * 1.9) + .05 * math.sin(x * 4.7) + 1.5 * max(0., (3.0 - x) / 2.) ** 1.5; xs = np.linspace(1.4, 8.1, 60); b.form([(x * s, min(f(x), 4.66) * s) for x in xs] + [(b.x1 - .02, b.y1 - .02), (1.4 * s, b.y1 - .02)], lambda X, Y, d: lin('#54422f') * (.80 + .35 * np.sin(Y * 11 / s + 1.8 * np.sin(X * 1.5)) ** 2)[..., None], .14, .3, .10, line=.014)
    for y in (3.55, 3.86): b.cut([(x * s, (y + .06 * math.sin(x * 2 + y)) * s) for x in np.linspace(3.2, 8.0, 24)], .08, .06, '#1c1812'); b.cut([(x * s, (y + .014 + .06 * math.sin(x * 2 + y)) * s) for x in np.linspace(3.5, 7.9, 24)], .03, .0, '#8aa4a8')
    return b


def h2_front(res):
    b = ground(res, .5, bumps(3.98, (-7, .52, 2.2), (7, .46, 2.2)), ('#1a261a', '#4c6440', '#0c140c'), 27, 70, 6, WETW); [b.grass(x, 4.0, 1.0, 12, ('#0a160e', '#4a6a44'), .35, .4, int(x * 5)) for x in (-7.4, -6.5, -5.4, 6.4, 7.3)]; return b


# ------------------------------------------------------------------ 3. Porus stays
def h3_far(res): z = 9.2; b = ground(res, z, flat(1.10, .03), ('#5c6a48', '#a4a870', '#3c4830'), 31, 30, 0, GREYC, y0=-1.6); woods(b, z, lambda x: 1.04, -7.9, 7.9, 34, 36, ('#26301e', '#5a6a3c', '#8a9458'), (.24, .44), .1, .1); return b
def h3_mid(res): return ground(res, 5.8, flat(1.82, .05, 1), ('#6e6a44', '#aca670', '#46442a'), 32, 50, 8, DRYC, y0=.8)
def h3_ground(res):
    """A field after the storm and the fight: puddles, shields, broken spears."""
    z = 2.8; b = ground(res, z, flat(2.62, .06, 2), ('#6a5c3c', '#ac9a68', '#40361f'), 33, 80, 16, DRYC); s = 1 + z / D
    for x, y, w in ((-5.4, 3.02, .9), (4.9, 3.5, 1.1), (-1.9, 3.75, .8)): b.form(curve([((x + w * u) * s, (y + v) * s) for u, v in ((-1, 0), (-.4, -.09), (.5, -.08), (1, .02), (.4, .10), (-.5, .09))], 6, True), lambda X, Y, d: lin('#6a7c80') + (lin('#d8d2b8') - lin('#6a7c80')) * smooth((np.sin(X * 5 + Y * 30) - .3) * 2)[..., None] * .7, -.01, .03, .38, line=.010)
    for x, y, c in ((5.9, 3.10, '#8a2a20'), (-4.1, 3.44, '#b8862e')): X, Y = app(x, y, z); b.form(curve([(X + .42 * s * math.cos(t), Y - .14 * s + .19 * s * math.sin(t)) for t in np.linspace(0, 6.28, 18)[:-1]], 3, True), c, .14, .16, .40, line=.012); b.blob(X, Y - .16 * s, .11 * s, '#d8a23a', .08, .07 * s, z=.55, line=.008, gold=.6)
    for a, c_ in (((-6.9, 3.36), (-4.9, 3.20)), ((3.2, 3.22), (4.6, 3.10)), ((6.3, 3.56), (7.6, 3.44))): b.cord([(a[0] * s, a[1] * s), (c_[0] * s, c_[1] * s)], .055 * s, '#7a5230', .06, z=.42, sub=0, line=.010)
    return b
def h3_spears(res):
    """The long spears of the phalanx come in from both sides; the men who hold them are outside the picture."""
    z = 1.2; b = full(z, res, 34, -4.0, 4.7); s = 1 + z / D; g = random.Random(5)
    for sg in (-1, 1):
        for k in range(7):
            y0 = .6 + .42 * k; y1 = -.9 + .50 * k + g.uniform(-.08, .08); x1 = 4.3 + .28 * abs(k - 3) + g.uniform(-.1, .1); p, q = (sg * 8.1 * s, y0 * s), (sg * x1 * s, y1 * s); d = np.array(q) - np.array(p); L = np.hypot(*d); d /= L; n = np.array((-d[1], d[0])); e = np.array(q); b.cord([p, q], .075 * s, ('#8a5c34', '#7a4e2a')[k % 2], .07, z=.1 + .03 * k, sub=0, line=.012)
            b.form([tuple(e - d * .05 * s + n * .03 * s), tuple(e + d * .12 * s + n * .085 * s), tuple(e + d * .50 * s), tuple(e + d * .12 * s - n * .085 * s), tuple(e - d * .05 * s - n * .03 * s)], '#b8bcc0', .10, .05, .12 + .03 * k, line=.012, gold=.4); b.cord([tuple(e - d * .16 * s), tuple(e - d * .02 * s)], .10 * s, '#c89a3c', .08, z=.12 + .03 * k, sub=0, line=.008)
    return b
def h3_front(res): return ground(res, .5, bumps(3.96, (-7, .32, 2.2), (7, .32, 2.2)), ('#3c3820', '#8a8450', '#201e10'), 35, 80, 12, DRYC)


# ------------------------------------------------------------------ 4. A bowl of water
def h4_hills(res): z = 9.2; b = full(z, res, 41, -3.0, 2.8); s = 1 + z / D; b.crag(crest(z, eased('hydaspes_4', .80, 1.35), .02), b.x0, b.x1, 1.9 * s, .42, SALT, 45, thick=.12, step=.03, scrub=(.12, WOOD_A)); return b
def h4_river(res): z = 7.4; b = ground(res, z, flat(1.02, .03), ('#8a8a4c', '#c8c078', '#5a5a30'), 42, 40, 0, WOOD_A, y0=-1.0); s = 1 + z / D; river(b, s, 1.20, 1.62, ('#4a7078', '#d8c8a0'), 7, '#fbeacb', 5); woods(b, z, lambda x: .98, -7.9, 7.9, 26, 51, WOOD_A, (.24, .42), .1, .1); g = random.Random(4); [b.grass(g.uniform(-7.8, 7.8) * s, (1.68 + .10 * g.random()) * s, g.uniform(.14, .34) * s, 7, ('#4a5a2c', '#b4b060'), .3, .3, k) for k in range(26)]; return b
def h4_mid(res): return ground(res, 5.2, flat(1.86, .05, 1), ('#94804a', '#d0b878', '#5e5028'), 43, 60, 8, DRYC, y0=.9)
def h4_ground(res):
    z = 2.8; b = ground(res, z, flat(2.62, .05, 2), ('#94743e', '#d8b474', '#5a4420'), 44, 80, 18, DRYC); s = 1 + z / D; X, Y = app(-3.7, 3.52, z); vessel(b, X, Y, .30 * s, '#a8562e', .4); return b
def h4_front(res):
    b = ground(res, .5, bumps(3.90, (-7, .42, 2.2), (7, .42, 2.2)), ('#5a4c20', '#a89450', '#342a10'), 45, 70, 10, DRYC); [b.grass(x, 3.96, .9, 12, ('#4a4a1c', '#b8b060'), .35, .4, int(x * 5)) for x in (-7.4, -6.4, 6.0, 7.0)]; return b


THUNDER = dict(high='#0c1220', mid='#233244', low='#4c6070'); CLEAR = dict(high='#4a6278', mid='#a8b0a0', low='#f2dc9c'); GOLDEN = dict(high='#5c7c98', mid='#e0c08c', low='#ffd894')


def greek(kind, x, y, k, i, anim='walk', flip=False, c='#7a2a6a', n=8, also=None): return rider(kind, None, x, y, k, c, anim=anim, i=i, n=n, flip=flip, also=also)
def tilted(make, deg):
    def go(frame, z): o = make(frame, z); o.rotation_euler.y += math.radians(deg); return o
    return go
def jumbo(x, y, k, i=0, gear=None, c='#d98a1e', anim='idle', flip=False, also=None): return lambda f, z: rider('elephant', gear, x, y, k, c, anim=anim, i=(i + f) % 8, n=8, flip=flip, also=also)(0, z)


SCENES = {
    'hydaspes_1': dict(
        boards=[('sky', 10.5, stars), ('far', 8.6, h1_far), ('ground', 3., h1_ground), ('front', .5, h1_front)],
        actors=[('elephants', 8.0, group(jumbo(-1.9, .80, .60, 0), jumbo(1.9, .79, .60, 2, flip=True), jumbo(4.3, .80, .60, 3))), ('guard', 2.7, person('aside', 1.75, 2.95, 1.95, flip=False, gear='phalangite')), ('king', 2.5, person('besieger', -.55, 3.12, 2.20, gear='alexander')), ('warm1', 2.4, person('warming', -4.35, 3.30, 2.00, gear='phalangite')), ('warm2', 2.3, person('warming', -1.95, 3.36, 2.00, flip=True, gear='companion'))],
        frames=dict(king=4, warm1=4, warm2=4), move=dict(king=dict(fps=.6), warm1=dict(fps=1.3), warm2=dict(fps=1.1, phase=.5)), lamps=[[-3.05, 2.85, 2.4, 2.95], *[[-7.2 + 1.3 * k + .3 * math.sin(k * 2.3), .84, .5, 8.55] for k in range(12)]],
        light=dict(key=.24, fill=.72, foot=.40, tint=(1., .72, .5), sky=(.36, .46, 1.)), cam=[[0, -.5, .05, .1], [.55, 0, 0, .6], [1, .6, -.15, 1.4]], dust=dict(n=36, y=[-.5, 3.4], z=[2, 8], go=[.02, -.22], r=.014, a=.8, c='#ffa24a')),
    'hydaspes_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **THUNDER, puff=('#5a6a7c', '#202c3c'), clouds=((-5.4, -2.5, 3.6, .84, 6), (-1.4, -2.9, 3.2, .72, 5), (3.0, -2.6, 3.6, .80, 6), (6.6, -2.9, 2.6, .66, 5)))), ('bolt', 10.2, h2_bolt), ('hills', 8.8, h2_hills), ('island', 7., h2_island), ('water', 3.4, h2_water), ('bank', 2.7, h2_bank), ('mud', 1.9, h2_mud), ('front', .5, h2_front)],
        actors=[('others', 4.4, group(greek('companion', -6.6, 2.60, 1.42, 2), greek('companion', -4.6, 2.66, 1.42, 5), greek('companion', -2.6, 2.58, 1.42, 0))), ('chariot', 2.2, tilted(rider('chariot', None, 5.1, 3.46, 1.72, '#d98a1e', anim='idle', i=1, n=8, flip=True), 6)), ('king', 3.6, greek('alexander', -.60, 2.98, 1.85, 0))],
        frames=dict(king=8), move=dict(bolt=dict(bolt=[7., 5.2]), king=dict(fps=8, bob=[.03, 7]), others=dict(go=[.05, 0], bob=[.03, 5]), water=dict(bob=[.03, 1.6]), chariot=dict(bob=[.015, 6])),
        light=dict(key=.55, fill=.95, foot=.10, tint=(.80, .88, 1.), sky=(.45, .58, 1.)), cam=[[0, -.6, 0, 0], [.55, .1, 0, .6], [1, .6, .05, 1.1]], dust=dict(n=230, y=[-4, 4], z=[1.2, 9], go=[-2.4, 8.5], r=.010, a=.5, c='#c4d6e4', rain=1)),
    'hydaspes_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **CLEAR, sun=(.2, -1.75, .80), clouds=((-5.0, -2.5, 3.0, .60, 7), (5.0, -2.7, 3.0, .56, 7)))), ('far', 9.2, h3_far), ('mid', 5.8, h3_mid), ('ground', 2.8, h3_ground), ('spears', 1.2, h3_spears), ('front', .5, h3_front)],
        actors=[('fleeing', 7.4, group(*[rider('horseman', None, x, 1.62 + .05 * (k % 2), .82, '#d98a1e', i=k * 3 % 8, n=8, flip=k < 3) for k, x in enumerate((-6.4, -4.9, -3.5, 3.4, 4.9, 6.6))])), ('porus', 2.4, jumbo(-.35, 3.24, 2.28, 0, 'porus'))],
        frames=dict(porus=4), move=dict(porus=dict(fps=1.1, order=[0, 1, 2, 3, 2, 1]), spears=dict(bob=[.03, 1.3]), fleeing=dict(bob=[.02, 6])),
        light=dict(tint=(1., .82, .56), key=1.05), cam=[[0, -.4, -.15, 0], [.55, 0, 0, .6], [1, .3, .05, 1.3]], dust=dict(n=50, y=[-1, 3.4], z=[1, 8], go=[-.05, -.02], r=.022, a=.5, c='#fff0b8')),
    'hydaspes_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **GOLDEN, sun=(-4.6, -1.55, .46), clouds=((2.6, -2.7, 2.8, .46, 7), (-1.6, -3.0, 1.9, .34, 5)))), ('hills', 9.2, h4_hills), ('river', 7.4, h4_river), ('mid', 5.2, h4_mid), ('ground', 2.8, h4_ground), ('front', .5, h4_front)],
        actors=[('waiting', 4.9, group(greek('alexander', 6.1, 2.42, 1.35, 0, 'idle', True), greek('companion', 4.6, 2.36, 1.30, 1, 'idle', True))), ('elephant', 3.6, jumbo(-4.6, 2.86, 1.85, 0, also=no_rider)), ('porus', 2.3, person('thirsty', -1.25, 3.38, 2.62)), ('friend', 2.1, person('cupbearer', 1.02, 3.42, 2.35, flip=True))],
        frames=dict(elephant=4, porus=4, friend=4), move=dict(elephant=dict(fps=.9, order=[0, 1, 2, 3, 2, 1]), porus=dict(fps=1.), friend=dict(fps=1.)),
        light=dict(tint=(1., .76, .50)), cam=[[0, .5, 0, 0], [.55, .05, 0, .6], [1, -.2, .10, 1.5]], dust=dict(n=40, y=[-1, 3.2], z=[2, 7], go=[.04, -.02], r=.020, a=.6, c='#ffe6ac')),
}
