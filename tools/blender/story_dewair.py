"""Dewair, autumn 1582 (some say 1583): the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md."""
from story_kumbhalgarh import *

DRY = [('#4a3a22', '#d0a868', '#9a7a44'), ('#43391f', '#bfa35c', '#8a7a3c'), ('#5a4426', '#e0bd7c', '#ac8a50')]      # autumn: the grass is ripe, the thin wood still has leaves
FAR = [('#4a5a70', '#aab4b8', '#7f909e'), ('#525c70', '#bcb8b0', '#8c949c')]
POST = ('#cfa878', '#a07a50', '#54381f')
WOOD_A = ('#2a401c', '#76863a', '#c0a648')


def eased(name, base, k):      # from so near, three times the height would be a wall of rock without a sky
    h = horizon(name, base); return lambda x: base - (base - h(x)) * k


def post_(b, x, y, k, z, beacon=False):
    """A small fort by the road, as the emperor's garrisons held them: four round towers, a gate. How it looked is not known; this is ours."""
    base = lambda q: y; rampart(b, base, x - k, x + k, .62 * k, z, .16 * k, POST, courses=5, line=.012, foot=.02); [bastion(b, x + q * k, y + .03 * k, .42 * k, .95 * k, z + .04, POST) for q in (-1, 1)]; gate(b, x, y, .72 * k, .82 * k, z + .10, POST)
    if beacon:
        X, Y = x + 1.0 * k, y - 1.04 * k; [b.cord([(X - .12 * k, Y + .03 * k * q), (X + .12 * k, Y - .03 * k * q)], .05 * k, '#6a4526', .04, z=z + .40, sub=0) for q in (-1, 1)]; b.blob(X, Y - .06 * k, .10 * k, '#8a5a2c', .05, z=z + .42, line=.008)      # wood laid ready for the signal, not lit


# ------------------------------------------------------------------ 1. The lower end of the valley, looking up it, early in the day
def d1_far(res):
    z = 9.; b = full(z, res, 3, -3.4, 2.6); s = 1 + z / D; f = crest(z, lambda x: .55 - .35 * math.sin(x * .5 + 1.2) - .18 * math.sin(x * 1.4), .03); b.crag(f, b.x0, b.x1, 1.9 * s, .42, FAR, 5, thick=.09, step=.03, scrub=(.12, WOODS)); return b


def d1_walls(res):
    """The two walls of hills as they are measured, and the road between them up to the post."""
    z = 7.6; b = full(z, res, 6, -4.7, 3.2); s = 1 + z / D; h = eased('dewair_1', 1.35, .42); f = crest(z, h, .02); b.crag(f, b.x0, b.x1, 2.0 * s, .46, DRY, 15, thick=.11, step=.035, scrub=(.36, WOOD_A)); return b


def d1_valley(res):
    z = 6.2; b = ground(res, z, bumps(1.10, (-6, .3, 2.4), (6, .3, 2.4)), ('#b9963e', '#e2cc82', '#7a5c24'), 7, 80, 10, y0=-2.2); s = 1 + z / D; X, Y = app(1.55, 1.12, z); post_(b, X, Y, .74 * s, .20, True)
    b.form(curve([(1.42 * s, 1.14 * s), (1.0 * s, 1.40 * s), (2.6 * s, 1.72 * s), (.9 * s, 2.10 * s), (3.4 * s, 2.9 * s), (5.2 * s, 2.9 * s), (2.2 * s, 2.12 * s), (3.35 * s, 1.72 * s), (1.45 * s, 1.40 * s), (1.68 * s, 1.14 * s)], 8), '#ecd9a6', .02, .04, .42, line=.008); woods(b, z, lambda x: 1.25 + .05 * abs(x), -7.8, -.6, 34, 5, WOOD_A, (.45, .8), .35, .40); woods(b, z, lambda x: 1.22, 3.6, 7.8, 24, 8, WOOD_A, (.45, .8), .4, .40); return b


def d1_side(res):      # rocks at the mouth of the valley
    z = 4.; b = full(z, res, 8, -4.4, 4.2); s = 1 + z / D
    for q in (-1, 1): L = lambda x, q=q: 2.7 - 4.4 * float(smooth((x * q - 5.3) / 2.3)); a, c = sorted((q * 5.1 * s, q * 8.15 * s)); b.crag(crest(z, L, .06), a, c, 3.2 * s, .58, DRY, 21 + q, thick=.16, step=.04, scrub=(.20, WOOD_A))
    return b


def d1_ground(res): return ground(res, 2.9, bumps(2.35, (-5, .35, 3), (6, .1, 2)), ('#b8882e', '#e6c878', '#775018'), 12, 90, 20)


def d1_front(res):
    b = ground(res, .5, bumps(3.74, (-7, .5, 2), (7, .5, 2)), ('#8a6a26', '#c9a850', '#4e3a14'), 24, 50, 14); [b.grass(x, 3.88, .55, 11, ('#4a3c14', '#dcc060'), .3, .55, int(x * 7)) for x in (-7.1, -6.0, -4.9, 3.4, 4.6, 5.7, 6.9)]; return b


# ------------------------------------------------------------------ 2. The storm of the post
def d2_hills(res):
    z = 8.8; b = full(z, res, 31, -3.6, 2.8); s = 1 + z / D; b.crag(crest(z, lambda x: .55 - 1.3 * float(smooth((-x - 1.) / 5.5)) - .16 * math.sin(x * 1.5), .03), b.x0, b.x1, 2.2 * s, .44, [('#6a3c34', '#d59a70', '#a06a50'), ('#5c3a3a', '#c48a70', '#8f6054')], 33, thick=.10, step=.035, scrub=(.24, ('#33301c', '#7a7434', '#b89c48'))); return b


def d2_post(res):      # the gate of the post close by, on the right
    z = 5.6; b = full(z, res, 34, -4.6, 3.6); s = 1 + z / D; y = lambda x: 2.25 * s; rampart(b, y, 1.2 * s, b.x1 - .02, 2.55 * s, .10, .52 * s, POST, courses=9, line=.014); [bastion(b, x * s, 2.35 * s, 1.55 * s, 3.55 * s, .24, POST) for x in (1.75, 6.9)]; gate(b, 4.3 * s, 2.28 * s, 2.7 * s, 3.05 * s, .30, POST); w = .50 * s; b.cord([(2.93 * s, -.74 * s), (5.67 * s, -.74 * s)], .12 * s, POST[1], .06, z=.44, sub=0)
    for q in range(5): x, y = (4.3 + .52 * (q - 2)) * s, -.76 * s; b.form([(x - w * .43, y + w * .1), (x - w * .43, y - w * .48), (x - w * .34, y - w * .78), (x - w * .14, y - w * .96), (x, y - w * 1.04), (x + w * .14, y - w * .96), (x + w * .34, y - w * .78), (x + w * .43, y - w * .48), (x + w * .43, y + w * .1)], POST[0], .06, .04, .42, line=.012)
    return b


def d2_mid(res): return ground(res, 4.4, bumps(2.12, (-6, .3, 2.6)), ('#b07a34', '#e3b870', '#6e4418'), 36, 50, 16, y0=-.6)


def d2_front(res):
    b = ground(res, .5, bumps(3.66, (-7, .5, 2), (7.2, .4, 2)), ('#7a4e22', '#b88444', '#442810'), 38, 40, 26); [b.grass(x, 3.84, .5, 11, ('#4a3414', '#d2a850'), .3, .55, int(x * 7)) for x in (-7.0, -5.7, 5.2, 6.6)]; return b


# ------------------------------------------------------------------ 3. The garrison goes home. Dewair on the open upland; the hills behind are measured
def d3_hills(res):
    z = 8.8; b = full(z, res, 41, -3.6, 2.8); s = 1 + z / D; b.crag(crest(z, eased('dewair_3', 1.05, .50), .02), b.x0, b.x1, 2.0 * s, .44, [('#574a5a', '#c3a894', '#8e7a7c'), ('#5e4c50', '#d0b08c', '#988070')], 43, thick=.10, step=.035, scrub=(.24, ('#3a3a24', '#7c7c40', '#b8a454'))); return b


def d3_plain(res):
    z = 6.6; b = ground(res, z, bumps(1.22, (-5, .12, 3)), ('#c09038', '#ecd088', '#7c5620'), 45, 70, 8, y0=-3.6); s = 1 + z / D; X, Y = app(4.7, 1.80, z); post_(b, X, Y, 1.75 * s, .30); woods(b, z, lambda x: 1.30, -7.8, .8, 22, 12, WOOD_A, (.5, .8), .15, .35)
    b.form([(4.2 * s, 1.84 * s), (5.2 * s, 1.84 * s), (4.8 * s, 2.2 * s), (2.0 * s, 2.6 * s), (.6 * s, 3.0 * s), (-1.4 * s, 3.0 * s), (1.2 * s, 2.45 * s), (3.6 * s, 2.15 * s)], '#f0dcaa', .02, .04, .46, line=.008); return b


def d3_arms(res):
    """What they have laid down, in good order: shields, sheathed swords, matchlocks in a stand. The place of this board is before the gate."""
    z = 3.4; b = full(z, res, 46, .4, 3.6); s = 1 + z / D; X, Y = 1.35 * s, 2.40 * s; b.form([(X - .95 * s, Y + .16 * s), (X - 1.05 * s, Y - .04 * s), (X + 1.05 * s, Y - .04 * s), (X + .95 * s, Y + .16 * s)], '#a8301c', .05, .04, .02, line=.012, rim=(.03, '#e8b84a'))      # a cloth
    for k in range(5): u = -.62 + .31 * k; b.cord([(X + (u - .05 + .10 * (k % 2)) * s, Y), (X + (u * .22) * s, Y - 1.45 * s)], .055 * s, '#7a3e1e', .05, z=.10 + .02 * k, sub=0, line=.010); b.cord([(X + (u * .62) * s, Y - .60 * s), (X + (u * .22) * s, Y - 1.45 * s)], .032 * s, '#8a949a', .05, z=.14 + .02 * k, sub=0, line=.008)
    for k, (u, c) in enumerate(((-.62, '#2a3a4a'), (.02, '#6a1e16'), (.64, '#2f5a44'))):
        x, r = X + u * s, .30 * s; b.blob(x, Y - .22 * s, r, '#d9a83a', .10, z=.24 + .03 * k, line=.012, gold=.6); b.blob(x, Y - .22 * s, r * .86, c, .12, z=.28 + .03 * k, line=.008); [b.blob(x + r * .42 * math.cos(a), Y - .22 * s + r * .42 * math.sin(a), r * .11, '#e8bb4a', .06, z=.36 + .03 * k, line=.006, gold=.8) for a in (.78, 2.36, 3.93, 5.5)]
    return b


def d3_ground(res): return ground(res, 2.9, bumps(2.48, (-6, .15, 2.6), (6, .1, 2)), ('#b8842c', '#e8c878', '#74501a'), 47, 70, 18)


def d3_front(res):
    b = ground(res, .5, bumps(3.74, (-7, .4, 2), (7, .5, 2)), ('#85601e', '#c9a34a', '#4a3412'), 48, 50, 12); [b.grass(x, 3.88, .55, 11, ('#4a3c14', '#dcc060'), .3, .55, int(x * 7)) for x in (-7.0, -5.9, 5.0, 6.1, 7.1)]; return b


# ------------------------------------------------------------------ 4. The first ploughing. Which village is ours; far off, small, the long hill of Chittor
def d4_far(res):
    z = 9.2; b = full(z, res, 51, -2.6, 2.4); s = 1 + z / D; h = horizon('chittor_4', 0.); L = lambda x: .62 - .42 * -h((x - 3.2) * 2.6) if -1.2 < x < 7.6 else .62; f = crest(z, lambda x: .72 - .50 * max(0, -h(max(-7.6, min(7.6, (x - 3.4) * 2.2)))) * float(smooth((x - .2) / .9)), 0.); b.crag(f, b.x0, b.x1, 1.6 * s, .34, [('#5a5a7c', '#a9a4b4', '#7f7c98')], 53, thick=.07, step=.03, scrub=(.08, WOODS)); rampart(b, lambda x: f(x) + .03 * s, 1.0 * s, 6.6 * s, .16 * s, .22, .10 * s, ('#c9b4b4', '#8c7f90', '#4c4660'), courses=1, line=.007); return b


def d4_village(res):
    """Houses that are being built up again: some have their roofs, some only walls and bare beams."""
    z = 6.6; b = ground(res, z, bumps(1.15, (-5.5, .2, 2.6)), ('#6f9a3c', '#c3c862', '#3c5f22'), 55, 70, 4, ('#1d3f1c', '#5d9440', '#b7cc62'), y0=-2.8); s = 1 + z / D; woods(b, z, lambda x: 1.05, -7.9, -.4, 20, 16, LEAVES, (.8, 1.35), .1, .16); g = random.Random(5)
    for x, w, h, roof in ((-6.5, 1.35, .82, 1), (-4.75, 1.55, .95, 2), (-2.75, 1.45, .70, 0)):
        X, Y = app(x, 1.85, z); w *= s; h *= s; c = ('#e2c79a', '#efe0bc', '#d8b27e')[roof]; top = [(X - w / 2, Y - h), (X + w / 2, Y - h)] if roof else [(X - w / 2, Y - h), (X - w * .22, Y - h * .96), (X - w * .16, Y - h * .70), (X + w * .10, Y - h * .66), (X + w * .16, Y - h * .92), (X + w / 2, Y - h * .90)]
        b.form([(X - w / 2, Y), *top, (X + w / 2, Y)], shaded(c, X, w), .10, .04, .44, line=.012); b.form([(X - w * .10, Y), (X - w * .10, Y - h * .62), (X + w * .10, Y - h * .62), (X + w * .10, Y)], '#3a2012', 0, .02, .54, line=.010); [b.form([(X + q * w * .32 - w * .05, Y - h * .42), (X + q * w * .32 - w * .05, Y - h * .62), (X + q * w * .32 + w * .05, Y - h * .62), (X + q * w * .32 + w * .05, Y - h * .42)], '#3a2012', 0, .02, .54, line=.008) for q in (-1, 1)]; b.cord([(X - w * .5, Y - .06), (X + w * .5, Y - .06)], .07, '#a8482a', .02, z=.55, sub=0, line=.006)
        if roof == 1: b.form([(X - w * .62, Y - h * .92), (X - w * .40, Y - h * 1.55), (X + w * .40, Y - h * 1.55), (X + w * .62, Y - h * .92)], '#b5562e', .12, .06, .52, line=.012); [b.cut([(X + w * u, Y - h * .95), (X + w * u * .68, Y - h * 1.52)], .014, .016, '#6a2c16', sub=0) for u in np.linspace(-.54, .54, 12)]
        elif roof == 2: b.cord([(X - w * .62, Y - h * .96), (X, Y - h * 1.62)], .07, '#8a5a30', .06, z=.52, sub=0); b.cord([(X + w * .62, Y - h * .96), (X, Y - h * 1.62)], .07, '#8a5a30', .06, z=.53, sub=0); [b.cord([(X - w * .62 * (1 - t), Y - h * (.96 + .66 * t)), (X + w * .62 * (1 - t), Y - h * (.96 + .66 * t))], .045, '#a8743e', .05, z=.50, sub=0) for t in (.02, .3, .6)]
    X, Y = app(-1.35, 1.90, z)
    for k in range(9): r = .13 * s; x = X + (k % 4 - 1.5 + .5 * (k // 4)) * r * 1.9; y = Y - (k // 4) * r * 1.25; b.form([(x - r * .85, y), (x - r * .85, y - r * 1.15), (x + r * .85, y - r * 1.15), (x + r * .85, y)], g.choice(('#cf9a62', '#b9804a', '#dcae78')), .08, .03, .60, line=.010)
    return b


def d4_field(res):
    """The field: long furrows that bend with the ground, dark where the plough has passed."""
    z = 2.9; b = full(z, res, 56, .8, 4.7); s = 1 + z / D; top = lambda x: (2.12 - .10 * math.sin(x / s * .4)) * s; xs = np.linspace(b.x0 + .02, b.x1 - .02, 80)
    for k in range(9):
        off = (.0, .20, .42, .66, .92, 1.2, 1.5, 1.85, 2.2)[k] * s; c0, c1 = (('#7a4a26', '#b07c48') if k < 4 else ('#a8743c', '#dcb06c')); b.form([(x, top(x) + off + .02 * math.sin(x * 3 + k)) for x in xs] + [(b.x1 - .02, b.y1 - .02), (b.x0 + .02, b.y1 - .02)], lambda X, Y, d, c0=c0, c1=c1: lin(c1) * (1 - smooth(d / .16))[..., None] + lin(c0) * smooth(d / .16)[..., None], .14, .10, .05 * k, line=.012, edge='#3e2210')
    g = random.Random(6)
    for k in range(60): x = g.uniform(b.x0 + .2, b.x1 - .2); y = top(x) + g.uniform(1.2, 2.2) * s; b.grass(x, min(y, 4.9), g.uniform(.12, .22) * s, 7, ('#5b4a1a', '#d9bd62'), None, .6, k)
    return b


def d4_front(res):
    b = ground(res, .5, bumps(3.70, (-7, .5, 2.2), (7, .6, 2.2)), ('#4f7c2c', '#a8b850', '#2a4a1a'), 58, 80, 6, ('#1d3f1c', '#5d9440', '#b7cc62')); g = random.Random(3); [b.grass(x, 3.86, .6, 11, ('#1c3c18', '#98b250'), .35, .5, int(x * 5)) for x in (-7.2, -6.2, -5.0, 4.6, 5.7, 6.8)]
    for k in range(20): x, y = g.uniform(-7.6, 7.6), g.uniform(3.75, 4.3); [b.leaf(x, y, a, .08, .05, '#e0a82e' if k % 2 else '#c9512a', '#f3e6c0', .03) for a in np.linspace(0, 6.28, 6)[:-1]]
    return b


EARLY = dict(high='#3d6f9a', mid='#d9b98c', low='#f9dc9a'); FIGHT = dict(high='#7a2a1c', mid='#cf6a30', low='#f4c46a'); EVENING = dict(high='#4a5f8a', mid='#d8a080', low='#fbd488'); PEACE = dict(high='#2f76a0', mid='#a4cfc0', low='#f6e8b4')
SCENES = {
    'dewair_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **EARLY, sun=(4.6, -2.35, .42), clouds=((-1.2, -2.9, 2.2, .42, 6), (1.9, -2.55, 1.5, .30, 5)))), ('far', 9., d1_far), ('walls', 7.6, d1_walls), ('valley', 6.2, d1_valley), ('side', 4., d1_side), ('ground', 2.9, d1_ground), ('front', .5, d1_front)],
        actors=[('riders', 2.7, group(raj(-6.0, 2.62, 1.35, 1, 'rajput', '#23406e', anim='idle', horse_='#43331f', also=sword(-45)), raj(-4.35, 2.72, 1.42, 4, 'jhala', '#d98a1e', anim='idle', horse_='#7e3416', also=sword(-45)))), ('bhils', 2.4, group(person('bowman', 2.55, 3.05, 1.62), person('bowman', 3.35, 2.92, 1.55, .15))), ('pratap', 1.9, rider('rajput', 'pratap', -1.55, 3.20, 1.95, anim='idle', i=0, n=8, also=lambda M: __import__('story_figures').pointing(M)))],
        frames=dict(pratap=8), move=dict(pratap=dict(fps=3)),
        cam=[[0, -.7, 0, 0], [.55, .1, 0, .5], [1, .65, -.05, .9]], dust=dict(n=40, y=[-1, 3.2], z=[1, 8], go=[.07, -.03], r=.018, a=.5, c='#ffe6b0')),
    'dewair_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **FIGHT, puff=('#d8885a', '#7a3a2c'), clouds=((-4.6, -2.7, 2.6, .48, 7), (-.9, -2.95, 1.7, .34, 5)))), ('hills', 8.8, d2_hills), ('post', 5.6, d2_post), ('mid', 4.4, d2_mid), ('dust1', 3.4, lambda r: puffs(r, 3.4, 4, ((-1.25, 2.72, 1.55, 5), (-2.15, 2.15, .72, 3), (-4.75, 2.50, 1.25, 4), (-5.35, 2.05, .50, 2), (-7.0, 2.42, .95, 3)))), ('dust2', 1.2, lambda r: puffs(r, 1.2, 9, ((-.80, 3.32, .95, 4), (-1.62, 3.18, .46, 2), (-4.30, 3.04, .70, 3)))), ('front', .5, d2_front)],
        actors=[('guards', 5.65, group(walker('matchlockman', 'guard', 3.80, -.42, 1.35, team='#2f6a4c', flip=True), walker('matchlockman', 'guard', 5.10, -.42, 1.35, team='#a8301c', flip=True))), ('horse2', 3.0, raj(-5.35, 2.82, 1.55, 5, 'jhala', '#d98a1e', horse_='#7e3416', also=sword(-45))), ('pratap', 2.5, raj(-2.7, 2.98, 1.75, 0, 'pratap', also=sword(-45))), ('amar', 1.9, raj(.95, 3.25, 1.88, 3, 'rajput', '#c4391e', horse_='#e8e0d0', also=lambda M: __import__('story_figures').lance(M)))],
        frames=dict(horse2=8, pratap=8, amar=8), move=dict(horse2=dict(TROT, go=[.05, 0]), pratap=dict(TROT, phase=.3, go=[.06, 0]), amar=dict(TROT, phase=.6, go=[.07, 0]), dust1=dict(bob=[.05, .9], go=[-.05, 0]), dust2=dict(bob=[.05, .8, 1], go=[-.07, 0])),
        cam=[[0, -.75, 0, 0], [.5, 0, 0, .6], [1, .7, -.05, .7]], dust=dict(n=80, y=[0, 3.6], z=[1, 6], go=[-.25, -.06], r=.026, a=.6, c='#ffd79a')),
    'dewair_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **EVENING, puff=('#ecc0a0', '#8a7088'), sun=(-3.9, -1.55, .46), clouds=((3.6, -2.75, 2.6, .46, 6), (-.6, -2.9, 1.8, .34, 5)))), ('hills', 8.8, d3_hills), ('plain', 6.6, d3_plain), ('arms', 3.4, d3_arms), ('ground', 2.9, d3_ground), ('front', .5, d3_front)],
        actors=[('home1', 2.6, person('leaving', -5.7, 3.02, 1.86, flip=True, who=0)), ('home2', 2.5, person('leaving', -3.95, 3.10, 1.90, flip=True, who=1)), ('home3', 2.4, person('leaving', -2.15, 3.16, 1.92, flip=True, who=2)), ('captain', 2.3, person('escort', 3.55, 3.20, 2.05, flip=True))],
        frames=dict(home1=8, home2=8, home3=8), move=dict(home1=dict(fps=8, go=[-.10, 0]), home2=dict(fps=8, phase=.3, go=[-.10, 0]), home3=dict(fps=8, phase=.7, go=[-.10, 0])),
        cam=[[0, .65, 0, 0], [.55, .1, 0, .5], [1, -.6, 0, .7]], dust=dict(n=30, y=[0, 3.2], z=[1, 7], go=[-.05, -.03], r=.020, a=.5, c='#ffd79a')),
    'dewair_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **PEACE, clouds=((-3.9, -2.75, 2.8, .50, 7), (2.6, -2.5, 2.2, .42, 6)))), ('far', 9.2, d4_far), ('village', 6.6, d4_village), ('field', 2.9, d4_field), ('front', .5, d4_front)],
        actors=[('birds', 8., person('bird', 1.2, -1.35, .48)), ('builder', 6.0, walker('villager', 'build', -3.45, 1.92, 1.12, 'mason')), ('woman', 5.8, walker('villagerw', 'haul', -.25, 1.98, 1.12, flip=True, load='stone')), ('plough', 2.3, person('ploughman', .9, 3.12, 1.95))],
        frames=dict(birds=8, builder=6, woman=8, plough=8), move=dict(birds=dict(fps=7, go=[.13, -.015]), builder=dict(fps=7), woman=dict(fps=7, go=[-.05, 0]), plough=dict(fps=6, go=[.07, 0])),
        cam=[[0, -.6, 0, 0], [.5, 0, 0, .5], [1, .7, -.12, .6]], dust=dict(n=26, y=[-1, 3], z=[2, 7], go=[.04, -.02], r=.020, a=.5, c='#f4ffc0')),
}
