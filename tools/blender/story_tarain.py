"""Tarain, 1191: the scenes of the story after the chapter. What is known, what is ours: docs/story-scenes.md.
The plain is flat to the horizon (measured); nothing else of the field is known."""
from story_mahoba import *

BRICKF = ('#b8764c', '#8a5236', '#4a2818')        # Tabarhind: walls of brick (guessed)
WINTER = ('#8a7a4e', '#d6c594', '#5c5030'); GREYC = ('#4a5240', '#868862', '#b3ae84')
THORNW = ('#343c28', '#6c7046', '#a5a06a')


def thorns(b, z, f, spots, cols=THORNW, seed=1):
    """Thorn trees of the dry plains with flat thin crowns: (place, height)."""
    s = 1 + z / D
    for k, (x, h) in enumerate(spots):
        X, Y = x * s, (f(x) + .06) * s; H = h * s; tr = '#4a3626'; b.cord([(X, Y), (X + .04 * H, Y - .34 * H), (X - .03 * H, Y - .60 * H)], .085 * H, tr, .06, .5, z=.30, sub=6, line=.010)
        for q, (u, v) in enumerate(((-.44, .72), (-.18, .92), (.12, .98), (.42, .80), (.60, .64))): b.cord([(X, Y - .48 * H), (X + u * .5 * H, Y - (v - .12) * H), (X + u * H, Y - v * H)], .040 * H, tr, .04, .4, z=.32, sub=6, line=.008); b.tree(X + u * H * .92, Y - (v - .16) * H, .40 * H, .20 * H, cols, 'round', trunk=tr, seed=seed + 7 * k + q, z=.34 + .008 * q)


def fire(b, s, x, y, r, z=.4, hot=1.):
    """A camp fire: logs laid crosswise, flames, the glow on the ground."""
    X, Y = x * s, y * s; r *= s; gx, gy = np.meshgrid(b.x0 + np.arange(b.nx) / b.res, b.y0 + np.arange(b.ny) / b.res); k = np.clip(1 - np.sqrt(((gx - X) / (r * 4.6)) ** 2 + ((gy - Y) / (r * 1.7)) ** 2), 0, 1) ** 1.6 * .85 * hot * b.M; b.C[:] = b.C * (1 - k[..., None]) + lin('#e88a34') * k[..., None]
    for a, c in ((-.5, '#5a341c'), (.5, '#6a3e20'), (.0, '#4a2a16')): b.cord([(X - r * .8 * math.cos(a), Y + r * .30 * math.sin(a)), (X + r * .8 * math.cos(a), Y - r * .30 * math.sin(a) - r * .08)], r * .26, c, .07, z=z, sub=0, line=.008)
    for dx, h, w in ((-.36, 1.1, .5), (.34, 1.3, .5), (-.05, 1.9, .68)): b.leaf(X + dx * r, Y - r * .05, -1.57 + dx * .25, h * r, w * r, '#e8541a', '#ff9a2c', .06, z + .08, False)
    for dx, h, w in ((-.18, .7, .32), (.16, .8, .32), (0, 1.15, .40)): b.leaf(X + dx * r, Y - r * .02, -1.57 + dx * .2, h * r, w * r, '#ffc23c', '#fff0b0', .05, z + .14, False)


def fort(b, z, x, y, w, h, st=BRICKF, mound=.35):
    """A fort of brick upon a low mound: high plain walls with round bastions."""
    s = 1 + z / D; X0, X1, Y = (x - w / 2) * s, (x + w / 2) * s, y * s
    b.form(curve([(X0 - 1.1 * s, Y + .12 * s), (X0 - .3 * s, Y - mound * s), (X1 + .3 * s, Y - mound * s), (X1 + 1.1 * s, Y + .12 * s)], 6, True), '#a68a58', .16, .5, .05, line=.010); Y -= mound * .82 * s
    rampart(b, lambda q: Y, X0, X1, h * s, .16, .17 * s, st, courses=7, line=.012, foot=.06); n = max(3, int(w / 1.15))
    for k in range(n): bastion(b, X0 + (X1 - X0) * k / (n - 1), Y + .05 * s, .62 * s, h * 1.12 * s, .26, st)
    gx = X0 + (X1 - X0) * (n // 2 - .5) / (n - 1); b.form([(gx - .24 * s, Y + .02 * s), *[(gx + .24 * s * u, Y - h * s * (.40 + .20 * (1 - abs(u) ** 1.6))) for u in np.linspace(-1, 1, 15)], (gx + .24 * s, Y + .02 * s)], '#3a2014', .02, .03, .52, line=.014)


def flat(y, a=.05, seed=0): return lambda x: y + a * math.sin(x * .55 + seed) + a * .4 * math.sin(x * 1.7 + 2 * seed)


# ------------------------------------------------------------------ 1. A cold morning on the way home: he turns round
def t1_far(res): z = 9.2; b = ground(res, z, flat(1.05, .03), ('#7c8078', '#b4b49c', '#5a605c'), 61, 40, 0, GREYC, y0=-2.6); fort(b, z, -4.6, 1.30, 3.3, .98); woods(b, z, lambda x: .98, -1.2, 7.9, 34, 12, THORNW, (.26, .46), .12, .1); return b
def t1_mid(res): z = 6.4; b = ground(res, z, flat(1.62, .05, 2), ('#8a8468', '#c9bf98', '#625c44'), 62, 70, 6, GREYC, y0=-1.4); thorns(b, z, flat(1.62, .05, 2), ((-7.0, 1.5), (3.4, 1.3), (7.2, 1.7)), seed=3); return b
def t1_ground(res): return ground(res, 2.9, flat(2.52, .06, 1), WINTER, 63, 90, 20, GREYC)
def t1_front(res):
    b = ground(res, .5, bumps(3.84, (-7, .40, 2.2), (7, .38, 2.2)), ('#5c5430', '#a59a64', '#38321c'), 64, 60, 10, GREYC); [b.grass(x, 3.94, .8, 12, ('#3c3a20', '#b8ac70'), .35, .4, int(x * 5)) for x in (-7.3, -6.3, 5.6, 6.6, 7.4)]; return b


# ------------------------------------------------------------------ 2. The javelin: midday in the dust
def t2_far(res): z = 9.2; b = ground(res, z, flat(1.10, .03), ('#c09a5a', '#e4c68c', '#8a6836'), 71, 30, 0, DRYC, y0=-1.2); woods(b, z, lambda x: 1.04, -7.9, 7.9, 40, 15, ('#5c5a34', '#9a9050', '#c4b472'), (.24, .42), .1, .1); return b
def t2_mid(res): return ground(res, 5.6, flat(1.86, .05, 1), ('#b0823e', '#dcb878', '#704e22'), 72, 50, 8, DRYC, y0=.9)
def t2_front(res): return ground(res, .5, bumps(3.70, (-7, .30, 2.2), (7, .30, 2.2)), ('#94682c', '#d0a45c', '#563812'), 74, 70, 16, DRYC)


# ------------------------------------------------------------------ 3. Two on one horse: the low sun of the afternoon, the army streams away
def t3_far(res): z = 9.2; b = ground(res, z, flat(1.12, .03), ('#94603c', '#d29a5c', '#5e3820'), 81, 30, 0, DRYC, y0=-1.2); woods(b, z, lambda x: 1.06, -7.9, 7.9, 34, 18, ('#4a3a2a', '#8a6a40', '#b88c54'), (.24, .42), .1, .1); return b
def t3_mid(res): z = 5.4; b = ground(res, z, flat(1.92, .06, 3), ('#a06c38', '#dca866', '#5e3a1a'), 82, 60, 8, DRYC, y0=-1.6); thorns(b, z, flat(1.92, .06, 3), ((-6.2, 1.9), (5.9, 1.6)), ('#3a3420', '#7c6a38', '#b89a54'), 9); return b
def t3_ground(res): return ground(res, 2.6, flat(2.72, .05, 1), ('#a87038', '#e4b472', '#6a421e'), 83, 80, 24, DRYC, y0=1.8)
def t3_front(res): return ground(res, .5, bumps(3.88, (-7, .30, 2.2), (7, .34, 2.2)), ('#74481e', '#c48e4a', '#40240c'), 84, 80, 18, DRYC)


# ------------------------------------------------------------------ 4. Thirteen months before Tabarhind: evening, bare winter plain
def t4_fort(res): z = 7.6; b = ground(res, z, flat(1.40, .03), ('#7a6a6c', '#b49c88', '#4e4248'), 91, 40, 0, GREYC, y0=-3.4); woods(b, z, lambda x: 1.32, -7.9, -3.6, 14, 21, THORNW, (.30, .5), .1, .1); fort(b, z, 1.9, 1.75, 7.6, 1.95, ('#a8705a', '#7a4a40', '#3c221e'), .40); return b
def t4_camp(res):
    z = 4.9; b = ground(res, z, flat(1.98, .05, 2), ('#86725c', '#c0a680', '#54463a'), 92, 60, 8, GREYC, y0=-1.4); s = 1 + z / D
    for x, y, w, h, c1, c2, fl in ((-6.5, 2.30, 1.9, 1.5, '#9c3a26', '#dcc8a0', None), (-4.2, 2.36, 1.7, 1.35, '#a8642c', '#e4d2a6', '#d9861e'), (6.7, 2.34, 1.8, 1.45, '#2c4c6c', '#d6c8a4', None)): X, Y = app(x, y, z); tent(b, X, Y, w * s, h * s, c1, c2, .20, flag=fl)
    return b
def t4_ground(res): b = ground(res, 2.9, flat(2.62, .06, 1), ('#7c6650', '#c4a67c', '#4c3c2e'), 93, 80, 24, GREYC); fire(b, 1 + 2.9 / D, -2.05, 3.28, .30); return b
def t4_front(res): return ground(res, .5, bumps(3.90, (-7, .36, 2.2), (7, .36, 2.2)), ('#4c3e30', '#94805c', '#2c221a'), 94, 60, 12, GREYC)


COLD = dict(high='#4c6a8c', mid='#b9b8b4', low='#f6cfa4'); DUSTY = dict(high='#5c96ac', mid='#d2cc9c', low='#f6dc9c'); AMBER = dict(high='#7a4a3c', mid='#d8904c', low='#ffd27a'); FADE = dict(high='#2c3458', mid='#80708a', low='#f0a878')


def ghur(kind, x, y, k, i, anim='walk', flip=True, c='#8a1a22', gear=None, n=8, horse_=None, also=None): return rider(kind, gear, x, y, k, c, anim=anim, i=i, n=n, flip=flip, horse_=horse_, also=also)
def two_up(M):
    import story_figures as F; F.two_on_a_horse(M)
def back_shot(M):
    import story_figures as F; F.turned_back(M)
def no_rider(M):
    import story_figures as F; F.nobody(M)
GL, GA = 'ghuridlancer', 'ghuridarcher'


SCENES = {
    'tarain_1': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **COLD, sun=(2.45, .10, .46), clouds=((-3.4, -2.8, 2.6, .40, 7), (1.6, -3.1, 1.8, .30, 5)))), ('far', 9.2, t1_far), ('mid', 6.4, t1_mid), ('ground', 2.9, t1_ground), ('front', .5, t1_front)],
        actors=[('column', 5.4, group(*[ghur((GL, GA)[k % 2], x, y, 1.12, k * 3 % 8, 'idle', c=('#8a1a22', '#2a2430')[k % 2]) for k, (x, y) in enumerate(((-6.6, 2.05), (-5.2, 2.0), (-3.8, 2.08), (-2.4, 2.02), (-1.0, 2.1)))])), ('scout', 2.6, ghur(GA, 4.75, 3.05, 1.78, 0, c='#c9b48a')), ('muizz', 2.0, ghur(GL, -.7, 3.22, 2.20, 3, 'idle', False, gear='muizz'))],
        frames=dict(scout=8), move=dict(scout=dict(fps=10, go=[-.09, 0], bob=[.02, 9]), column=dict(go=[-.05, 0], bob=[.015, 5])),
        cam=[[0, -.6, -.05, 0], [.55, .1, 0, .6], [1, .6, .05, 1.1]], dust=dict(n=44, y=[-.5, 3.4], z=[2, 8], go=[-.06, -.01], r=.030, a=.35, c='#fff4e0')),
    'tarain_2': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **DUSTY, sun=(.4, -2.75, .40), clouds=((-4.4, -2.5, 2.4, .44, 6), (4.8, -2.7, 2.0, .38, 5)))), ('far', 9.2, t2_far), ('mid', 5.6, t2_mid), ('dust2', 4.0, lambda r: puffs(r, 4.0, 3, ((-6.6, 2.55, 2.3, 6), (-.2, 2.62, 1.5, 4), (3.5, 2.50, 1.9, 5), (6.9, 2.6, 2.4, 7)))), ('dust1', 1.5, lambda r: puffs(r, 1.5, 9, ((-5.9, 3.75, 1.5, 5), (-1.4, 3.92, 1.0, 4), (5.9, 3.80, 2.0, 6)))), ('front', .5, t2_front)],
        actors=[('lines', 6.6, group(*[raj(x, 1.70 + .06 * (k % 2), 1.02, k * 3 % 8, 'jhala' if k % 2 else 'rajput', ('#d98a1e', '#c4391e')[k % 2], also=sword(-45)) for k, x in enumerate((-6.9, -5.5, -4.1))], *[ghur((GL, GA)[k % 2], x, 1.72 + .05 * (k % 2), 1.02, k * 5 % 8, flip=False) for k, x in enumerate((3.6, 5.1, 6.6))])), ('govind', 3.0, lambda f, z: rider('elephant', 'govind', -2.35, 3.05, 1.98, '#d98a1e', anim='attack', i=(0, 1, 2)[f], n=8)(0, z)), ('muizz', 2.2, lambda f, z: ghur(GL, 3.05, 3.26, 2.05, (1, 2, 3)[f], 'attack', gear='muizz')(0, z))],
        frames=dict(govind=3, muizz=3), move=dict(dust1=dict(bob=[.05, .8], go=[-.03, 0]), dust2=dict(bob=[.05, .7, 1], go=[.03, 0]), govind=dict(fps=1.7, order=[0, 1, 2, 1], bob=[.03, 1.3]), muizz=dict(fps=1.9, order=[0, 1, 2, 1], phase=.3, bob=[.03, 1.6]), lines=dict(bob=[.03, 5])),
        cam=[[0, -.7, 0, 0], [.5, 0, -.05, .8], [1, .6, -.1, 1.2]], dust=dict(n=90, y=[-1.5, 3.4], z=[1, 7], go=[-.22, -.06], r=.026, a=.6, c='#ffe6b4')),
    'tarain_3': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **AMBER, sun=(-3.6, -.55, .62), clouds=((3.2, -2.6, 3.0, .48, 7), (-1.6, -3.0, 2.0, .34, 5)))), ('far', 9.2, t3_far), ('mid', 5.4, t3_mid), ('ground', 2.6, t3_ground), ('dust1', 1.5, lambda r: puffs(r, 1.5, 9, ((3.5, 3.72, 2.0, 6), (6.3, 3.62, 2.6, 7)), ('#f6cc8a', '#b87434'))), ('front', .5, t3_front)],
        actors=[('host', 6.8, group(*[ghur((GA, GL)[k % 2], x, y, .96, k * 3 % 8) for k, (x, y) in enumerate(((-6.9, 1.62), (-5.3, 1.56), (-3.5, 1.64), (-1.4, 1.58), (.9, 1.63), (3.4, 1.57)))])), ('last', 3.6, ghur(GA, 5.1, 2.62, 1.42, 2, c='#2f5a6c')), ('two', 1.9, ghur(GL, -.55, 3.36, 2.42, 0, gear='muizz', also=two_up))],
        frames=dict(two=8, last=8), move=dict(ground=dict(tile=1, go=[2.4, 0]), front=dict(tile=1, go=[2.5, 0]), two=dict(fps=11, bob=[.03, 8]), last=dict(fps=11, phase=.4, go=[-.04, 0]), host=dict(go=[-.05, 0], bob=[.02, 6]), dust1=dict(bob=[.05, .9])),
        light=dict(tint=(1., .68, .38), key=1.1), cam=[[0, .5, 0, 0], [1, -.5, 0, .7]], dust=dict(n=80, y=[.6, 3.6], z=[1, 6], go=[1.4, -.08], r=.030, a=.6, c='#ffcf80')),
    'tarain_4': dict(
        boards=[('sky', 10.5, lambda r: sky(r, **FADE, clouds=((-4.4, -2.5, 2.8, .40, 7), (3.4, -2.9, 2.2, .32, 6)))), ('fort', 7.6, t4_fort), ('camp', 4.9, t4_camp), ('ground', 2.9, t4_ground), ('front', .5, t4_front)],
        actors=[('birds', 7.0, person('bird', -1.5, -1.5, .55)), ('watch', 4.2, person('aside', 4.6, 2.45, 1.55)), ('king', 2.6, person('besieger', 1.35, 3.12, 2.35)), ('fire1', 2.5, person('warming', -3.25, 3.36, 2.10)), ('fire2', 2.4, person('warming', -.85, 3.40, 2.10, flip=True, side=1))],
        frames=dict(birds=8, king=4, fire1=4, fire2=4), move=dict(birds=dict(fps=7, go=[.12, -.02]), king=dict(fps=.6), fire1=dict(fps=1.4), fire2=dict(fps=1.1, phase=.5)), lamps=[[-2.05, 3.05, 2.2, 2.85]],
        light=dict(key=.62, fill=.85, tint=(1., .74, .56)), cam=[[0, -.6, .05, .3], [.55, .1, 0, .5], [1, .6, -.10, 1.2]], dust=dict(n=26, y=[-1, 3.2], z=[2, 6], go=[.02, -.06], r=.018, a=.6, c='#ffc080')),
}
