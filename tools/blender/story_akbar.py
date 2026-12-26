#!/usr/bin/env python3
"""Story drawings: five chapters of Padshah Akbar: Panipat, Ranthambore, the ride to Gujarat, Man Singh in Gogunda, Prince Murad before Ahmadnagar.

    OVER=1.5 python3 tools/blender/story_akbar.py <folder> <names…>

People and places of North India and the Deccan between 1556 and 1596. Samrat Hemu is never shown hurt or taken; no temple and no mosque stands behind Ranthambore or Ahmedabad."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3
from story_drawings import RIDGE, WHO, within, person, horseman, helmet, barricade, town, cart, rock_of_chittor, shutters, stool
from story_ancient import one, held, clad, river, onelephant
from story_early import frombehind, sheathed, oillamp


# ---------------------------------------------------------------- people
def plumed(s, H, tone, saffron, lw, b, f):
    """The flat turban of the court with a small plume."""
    s.part([(790, 350), (800, 260), (780, 170), (730, 110), (690, 130), (724, 190), (748, 270), (756, 350)], .1, 1.6 * lw, [([(772, 344), (772, 250), (724, 140)], [.4, 1.8, .4]), ([(764, 270), (740, 214)], [.3, 1.2, .3]), ([(778, 240), (756, 176)], [.3, 1.2, .3])], .2, 8, 0, H)
    F = [([(530, 520), (640, 440), (770, 408), (872, 430)], [1., 2.4, 1.6]), ([(524, 480), (620, 400), (740, 366), (850, 384)], [1., 1.8, .8]), ([(548, 600), (640, 500), (760, 460), (876, 476)], [1.2, 2.4, 1.4]), ([(560, 390), (600, 460), (596, 560)], [.8, 2., .6])]
    s.part([(560, 640), (520, 560), (520, 470), (570, 380), (660, 330), (770, 326), (850, 372), (880, 450), (868, 524), (800, 508), (700, 528), (620, 580)], tone, 3. * lw, F, .16, 16, saffron, H); s.part([(520, 500), (478, 490), (452, 530), (470, 590), (520, 610), (548, 580)], tone, 2. * lw, [([(530, 510), (490, 530), (476, 570)], [.6, 1.6, .5])], .2, 12, saffron, H)


MS = dict(nose=.4, hook=.1, brow=.4, chin=.3, jaw=.9, mature=-.5, skin=.1)
WHO.update(
    akbar_mail={**WHO['akbar'], 'mail': True, 'coat': .20, 'pattern': None, 'belt': True, 'sword': True},
    akbar13=dict(coat=.05, skirt=.04, sash=.5, pattern=(44, .8), braids=False, sword=True, big=.205, head=dict(hat='mughal', moustache=None, saffron=.5, face=dict(nose=-.3, hook=-.3, brow=.0, chin=-.2, jaw=.1, mature=-1, skin=-.4))),
    aliquli=dict(coat=.24, mail=True, skirt=.08, belt=True, sash=.0, sword=True, head=dict(hat='helmet', moustache='down', beard='short', face=dict(nose=.3, hook=.1, brow=.7, chin=.3, jaw=.2, mature=.1, skin=-.2))),
    bairam=dict(coat=.12, skirt=.05, sash=.0, braids=False, head=dict(hat='mughal', moustache='down', beard='short', age=1, tone=.05)),
    hemu_young=dict(coat=.02, skirt=.02, sash=.0, braids=False, head=dict(hat='wound', moustache='up', tone=.04, face=dict(nose=.1, hook=.2, brow=.4, chin=.6, jaw=1., mature=-.2, skin=.6))),
    hemu=dict(coat=.20, mail=True, skirt=.05, belt=True, sash=.5, head=dict(hat='helmet', moustache='up', saffron=.3, face=dict(nose=.1, hook=.2, brow=.7, chin=.6, jaw=1., mature=.8, skin=.6))),
    hemuman=dict(coat=.14, skirt=.05, belt=True, sash=.0, head=dict(hat='wound', moustache='down', tone=.14)), afghan=dict(coat=.18, skirt=.08, belt=True, braids=False, head=dict(hat='helmet_wound', moustache='down', beard='short', tone=.08)),
    driver=dict(coat=.10, skirt=.04, sash=.0, braids=False, head=dict(hat='wound', moustache='down', tone=.04, face=dict(skin=.7))),
    writer=dict(coat=.03, skirt=.02, sash=.0, braids=False, head=dict(hat='mughal', moustache='thin', tone=.06)), writer_old=dict(coat=.12, skirt=.06, sash=.0, braids=False, head=dict(hat='wound', moustache='down', beard='long', age=1, tone=.02)),
    officer=dict(coat=.16, skirt=.06, sash=.0, braids=False, sword=True, pattern=(50, .8), head=dict(hat='mughal', moustache='down', beard='short', tone=.12)),
    surjan=dict(coat=.01, skirt=.02, sash=.0, belt=True, sword=True, shield=True, braids=False, head=dict(hat='wound', moustache='up', tone=.20, face=dict(nose=.2, hook=.6, brow=.5, chin=.5, jaw=.4, mature=.6, skin=.2))),
    duda=dict(coat=.02, skirt=.02, sash=.0, belt=True, sword=True, braids=False, head=dict(hat='wound', moustache='thin', tone=.24, face=dict(nose=.4, hook=.5, brow=.6, chin=.5, jaw=.0, mature=-1, skin=.1))),
    bhoj=dict(coat=.05, skirt=.03, sash=.0, belt=True, braids=False, head=dict(hat='wound', moustache='thin', tone=.02, face=dict(nose=-.2, hook=.1, brow=-.2, chin=.0, jaw=-.6, mature=-1, skin=-.2))),
    singer=dict(coat=.02, skirt=.02, sash=.0, braids=False, head=dict(hat='wound', moustache='down', age=1, tone=.03, face=dict(mature=1., skin=.5))),
    bhagwant=dict(coat=.20, mail=True, skirt=.05, belt=True, sash=.0, sword=True, head=dict(hat='wound', moustache='up', age=1, tone=.12, face=dict(nose=.3, hook=.3, brow=.3, chin=.4, jaw=.8, mature=.7, skin=.0))),
    saifkhan=dict(coat=.24, mail=True, skirt=.08, belt=True, sash=.0, head=dict(hat='helmet', moustache='down', beard='short', face=dict(nose=-.1, hook=.0, brow=.0, chin=.2, jaw=.4, mature=-.4, skin=-.2))),
    mansingh=dict(coat=.30, skirt=.05, pattern=(48, 1.), sash=.0, belt=True, braids=False, sword=True, head=dict(hat='mughal', moustache='down', tone=.08, face=MS)),
    murad=dict(coat=.04, skirt=.03, sash=.5, pattern=(40, .8), braids=False, head=dict(hat=plumed, moustache='thin', saffron=.5, face=dict(nose=.2, hook=.3, brow=-.1, chin=-.2, jaw=-.7, mature=-.9, skin=-.4))),
    minister=dict(coat=.08, skirt=.03, sash=.0, braids=False, pattern=(46, .7), head=dict(hat='wound', moustache='down', beard='long', age=1, tone=.02, face=dict(nose=.3, hook=.4, mature=1., skin=.3))),
    chandbibi=dict(dress='ghagra', mail=True, coat=.20, skirt=.04, pattern=(50, .8), belt=True, head=dict(hat='veil', moustache=None, saffron=.5, tone=0.)),
    townsman=dict(dress='jama', coat=.04, skirt=.02, sash=.0, braids=False, barelegs=True, head=dict(hat='wound', moustache='down', tone=.04, face=dict(skin=.7))), townwife=dict(dress='sari', coat=.26, skirt=.08, head=dict(hat='veil', moustache=None, tone=.08)),
    boy=dict(coat=.03, skirt=.02, sash=None, braids=False, big=.23, barelegs=True, head=dict(hat='child', moustache=None)), girl=dict(dress='ghagra', coat=.16, skirt=.06, big=.23, jewel=False, head=dict(hat='child', moustache=None)))


def coatback(s, at, k, hat='helmet', tone=.2, saffron=0., seed=1):
    """A man in a long coat seen from the back. hat: turban or none (then his hair is tied)."""
    x, y = at; P = lambda *q: [(x + p[0] * k, y + p[1] * k, *p[2:]) for p in q]; ln = 3. * k ** .5
    if hat == 'turban': s.part(P((-62, -926), (-72, -976), (-44, -1020), (0, -1032), (44, -1020), (72, -976), (62, -926), (0, -908)), .06, ln, [(P((-66, -950), (0, -990), (64, -1000)), [.5, 2., .5]), (P((-60, -984), (0, -950), (66, -950)), [.5, 2., .5]), (P((-40, -1016), (10, -1000), (56, -1008)), [.5, 1.6, .5])], .22, 12 * k, saffron)
    s.part(P((-44, -850), (-54, -900), (-48, -950), (0, -970), (48, -950), (54, -900), (44, -850), (0, -838)), .55, ln, [(P((v, -960), (v * 1.2, -900), (v * .9, -846)), [.4, 1.8, .4]) for v in (-34, -17, 0, 17, 34)], .24, 12 * k)
    for d in (-1, 1): s.part(P((d * 88, -786), (d * 130, -720), (d * 134, -610), (d * 128, -500), (d * 104, -496), (d * 92, -600), (d * 80, -700)), tone, ln, [(P((d * 98, -620), (d * 126, -606)), [.4, 1.8, .4]), (P((d * 96, -600), (d * 124, -580)), [.4, 1.5, .4])], .3, 14 * k); s.part(P((d * 106, -500), (d * 126, -500), (d * 130, -456), (d * 116, -436), (d * 102, -456)), .1, ln, (), .24, 6 * k)
    s.part(P((-78, -536, 1), (0, -520), (78, -536, 1), (78, -486, 1), (0, -470), (-78, -486, 1)), .04, ln, [(P((-72, -512), (0, -496), (72, -512)), [.4, 1.8, .4])], .2, 8 * k, saffron)
    s.part(P((-40, -850, 1), (-46, -826), (-98, -800), (-110, -720), (-88, -640), (-78, -520, 1), (78, -520, 1), (88, -640), (110, -720), (98, -800), (46, -826), (40, -850, 1)), tone, ln, [(P((-44, -828), (0, -812), (44, -828)), [1.2, 3., 1.2]), (P((-50, -834), (0, -822), (50, -834)), [.6, 1.4, .6]), (P((-20, -640), (-8, -580), (-6, -530)), [.4, 1.8, .4]), (P((24, -620), (12, -570), (10, -530)), [.4, 1.6, .4]), (P((-64, -540), (-30, -600)), [2., .3]), (P((64, -540), (30, -600)), [2., .3]), (P((-88, -760), (-60, -700), (-50, -640)), [.4, 1.8, .3]), (P((88, -760), (60, -700), (50, -640)), [.4, 1.8, .3])], .3, 22 * k)
    s.part(P((-76, -490, 1), (-128, -340), (-150, -205, 1), (-60, -188), (20, -200), (90, -186), (150, -205, 1), (126, -340), (76, -490, 1), (0, -474)), tone * .3, ln, [(P((v, -478), (v * 1.4, -340), (v * 1.9, -200)), np.array([.5, 2.4, .5])) for v in (-60, -42, -24, -6, 12, 30, 48, 64)], .26, 26 * k, deco=lambda: band(s.P, P((-146, -222), (-60, -204), (20, -216), (90, -202), (146, -222)), 8 * k, 14 * k, m='leaf', lw=1.1))
    for d in (-1, 1): s.part(P((d * 50 - 28, -210, 1), (d * 50 + 28, -210, 1), (d * 46 + 20, -90), (d * 46 + 24, -10), (d * 46 + 18, 6), (d * 46 - 18, 6), (d * 46 - 24, -10), (d * 46 - 20, -90)), .10, ln, [(P((d * 46 - 20, -60), (d * 46, -52), (d * 46 + 20, -60)), [.5, 1.8, .5]), (P((d * 46 - 20, -100), (d * 46, -92), (d * 46 + 20, -100)), [.5, 1.4, .5])], .3, 10 * k)


# ---------------------------------------------------------------- things
def scales(s, c, k=1., tip=.06):
    """A pair of scales that hangs from a hand at c."""
    x, y = c; a, d = (x - 150 * k, y + (46 + 150 * tip) * k), (x + 150 * k, y + (46 - 150 * tip) * k)
    for i, (q, h) in enumerate(((a, 190), (d, 190))):
        m = (q[0], q[1] + h * k); s.part([(m[0] - 74 * k, m[1], 1), (m[0], m[1] + 8 * k), (m[0] + 74 * k, m[1], 1), (m[0] + 48 * k, m[1] + 30 * k), (m[0] - 48 * k, m[1] + 30 * k)], .4, 2.6, (), .3, 8)
        if i: s.part([(m[0] - 56 * k, m[1] + 2), (m[0] - 20 * k, m[1] - 38 * k), (m[0] + 14 * k, m[1] - 42 * k), (m[0] + 58 * k, m[1] + 2)], .10, 2.2, (), .3, 8)
        else: s.part([(m[0] - 34 * k, m[1] + 2, 1), (m[0] - 30 * k, m[1] - 40 * k, 1), (m[0] + 30 * k, m[1] - 40 * k, 1), (m[0] + 34 * k, m[1] + 2, 1)], .6, 2.2, (), .3, 6)
        [s.P.f([q, (m[0] + v * 70 * k, m[1])], 1.5) for v in (-1, 0, 1)]
    s.P.ink(); pl.stick(s, a, d, 6 * k, .5); s.P.b([(x, y), (x, y + 48 * k)], 2.4, dry=0.); s.P.ink()
def sheet(s, c, turn=-.2, w=150, h=110, lines=True):
    """A sheet on a small board; only strokes, nothing that could be read."""
    H = s.at(*c, 1., turn); s.part([(0, -h, 1), (w, -h, 1), (w + 6, 0, 1), (6, 0, 1)], 0, 2.6, [([(20, -h + 18 + 18 * i), (w * (.55 + .3 * ((i * 7) % 3) / 2), -h + 19 + 18 * i)], [.3, 1.4, .4]) for i in range(int(h / 26))] if lines else (), .1, 8, 0, H); s.part([(-8, 0, 1), (w + 16, 0, 1), (w + 16, 12, 1), (-8, 12, 1)], .5, 2.4, (), .3, 4, 0, H)
def emptyseat(s, on, k):
    """The low seat on the back of an elephant with its rail; nobody sits in it."""
    s.part([(*on((452, 0)), 1), (*on((470, 56)), 1), (*on((722, 56)), 1), (*on((742, -14)), 1), (*on((726, -22)), 1), (*on((706, 30)), 1), (*on((486, 34)), 1), (*on((470, -8)), 1)], .4, 2.8, (), .3, 8); s.part([(*on((476, 56)), 1), (*on((520, 20)),), (*on((680, 18)),), (*on((720, 56)), 1)], .06, 2.8, [([on((520, 24)), on((600, 40)), on((680, 24))], [.4, 1.5, .4])], .24, 10, .4)
    s.part([(*on((430, 56)), 1), (*on((760, 56)), 1), (*on((754, 120)), 1), (*on((440, 120)), 1)], .12, 3.2, (), .2, 8, deco=lambda: band(s.P, [on((438, 90)), on((752, 90))], 16 * k, 26 * k, m='leaf'))
def warelephant(s, at, k, flip=False, legs='stand', seed=5, who='hemuman', archer=True, driver='driver', tilt=0.):
    """An elephant of the army: driver, and an archer with his bow."""
    on = s.mount(at, k, flip); b = on((842, 206)); a = on((590, 62)); q = .60 * k
    if archer: f = ((106, -250), (176, -320)); one(s, who, (a[0], a[1] - 4), q, flip, ((-104, -230), (-10, -190)), f, ('open', held(s, (a[0], a[1] - 4), q, flip, f, 620)), (.1, -.2), pose='sit', tilt=tilt, seed=seed + 2); s.part([(*on((430, 58)), 1), (*on((760, 58)), 1), (*on((752, 120)), 1), (*on((440, 120)), 1)], .12, 3. * k ** .5, (), .2, 8)
    one(s, driver, (b[0], b[1] - 4), .54 * k, flip, ((100, -190), (170, -196)), None, ('fist', None), (0., 0.), pose='sit', lean=8, seed=seed + 1); s.elephant(at, k, flip, legs=legs, seed=seed); return on
def bank(s, o, tone=.2, seed=4):
    """The broken edge of a ravine: earth with cracks that run down."""
    s.rock(o, tone, 3.8, 5, 40)
def thornhedge(s, y, x0, x1, h, seed=3, tone=.8):
    """A hedge of thorn: many thin hooked twigs over a grey body."""
    g = np.random.default_rng(seed); n = int((x1 - x0) / h * 22)
    for _ in range(n): x, v = g.uniform(x0, x1), g.uniform(.05, .8); a = g.uniform(-1.1, 1.1); l = h * g.uniform(.2, .5); q = [(x, y - h * v), (x + math.sin(a) * l * .5, y - h * v - math.cos(a) * l * .5), (x + math.sin(a * 1.4) * l, y - h * v - math.cos(a * 1.2) * l * .9)]; s.P.b(q, [2.4, 1.6, .4], tone=g.uniform(.4, 1.) * tone * s.pale, dry=.4, n=9)
    s.P.ink(); top = [(x, y - h * (.72 + .2 * math.sin(x * .013 + seed) + g.uniform(-.05, .05))) for x in np.linspace(x0, x1, 14)]; s.part([(x0, y + 6, 1), *top, (x1, y + 6, 1)], .24, 0., (), .3, 40, lines=False)
def coveredway(s, x0, x1, y0, y1, n=5):
    """A covered way: posts, beams, hides over it."""
    for x in np.linspace(x0, x1, n): pl.stick(s, (x, y0 + 30), (x + 6, y1), 15, .4, 3.2)
    pl.stick(s, (x0 - 60, y0 + 34), (x1 + 60, y0 + 24), 15, .4, 3.2); w = (x1 - x0 + 140) / 6
    for i in range(6): a = x0 - 80 + w * i; s.part([(a - 10, y0 - 40, 1), (a + w + 14, y0 - 46, 1), (a + w + 4, y0 + 30), (a + w * .7, y0 + 66), (a + w * .4, y0 + 40), (a + w * .16, y0 + 72), (a - 14, y0 + 22)], (.26, .38, .2)[i % 3], 3., [([(a + w * .3, y0 - 30), (a + w * .34, y0 + 30)], [.5, 1.8, .4]), ([(a + w * .7, y0 - 34), (a + w * .66, y0 + 40)], [.5, 1.6, .4])], .3, 20)
def lyinghorse(s, at, k, tone=.12, seed=6):
    """A horse that has lain down to rest: calm, its legs folded under it, the head up."""
    x, y = at; X = lambda a, b: (x + (a - 460) * k, y + b * k); P = lambda *q: [(*X(*p[:2]), *p[2:]) for p in q]; ln = 3. * k ** .5
    # the near foreleg: the knee forward, the shank folded back; the hind leg: thigh, hock, hoof forward
    s.part(P((606, -14, 1), (580, -16), (572, 4), (606, 8, 1)), .7, ln, (), .3, 6 * k); s.part(P((640, -150), (716, -120), (800, -72), (852, -40), (862, -14), (840, 6), (760, 10), (604, 8, 1), (604, -14, 1), (640, -30)), tone, ln, [(P((640, -26), (730, -26), (800, -30)), [.6, 2.2, .5]), (P((824, -44), (838, -26), (830, -8)), [.4, 1.6, .4])], .3, 14 * k)
    s.part(P((470, -18, 1), (500, -20), (512, 6), (474, 8, 1)), .7, ln, (), .3, 6 * k); s.part(P((190, -210), (270, -220), (330, -160), (350, -90), (330, -36), (472, -20, 1), (474, 8, 1), (300, 12), (236, 2), (190, -60)), tone, ln, [(P((330, -150), (346, -90), (322, -40)), [.5, 2.2, .5]), (P((240, -40), (290, -8), (400, -6)), [.4, 1.8, .4])], .3, 22 * k)
    drop = 372; within(s, s.y < y + 2, lambda: s.horse((x, y + drop * k), k, legs='stand', tone=tone, seed=seed, cloth=True))
def thornstone(s, x, y, r, seed=1): pl.boulder(s, [(x - r, y, 1), (x - r * .8, y - r * .6), (x - r * .1, y - r * .9), (x + r * .7, y - r * .5), (x + r, y, 1)], .2, 3., 3, 14)
def cityline(s, x0, x1, y, h, seed=3):
    """The brick wall of a city in the plain with its round towers; flat roofs and trees behind it."""
    [pl.bastion(s, x, y, h * 1.12, h * .34, None, .18, line=2.4, seed=seed + i) for i, x in enumerate(np.linspace(x0 + h * .6, x1 - h * .6, max(2, int((x1 - x0) / h / 3.2))))]; pl.wall(s, (x0, y), (x1, y), h * .86, h * .86, 6, .15, 'round', h * .16, 2.4, seed); town(s, x0 + h * .4, x1 - h * .4, y - h * .8, h * .5, max(5, int((x1 - x0) / h / .9)), .08, seed, 1)
def basket2(s, a, b_): c = ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2); pl.heap(s, c[0], c[1] - 60, 60, 40); pl.basket(s, c[0], c[1] + 40, 150, 110)
def GR(s, y, x0=40, x1=1600, n=12): s.ground(y, x0, x1, n, .4)
def foot_(s, gx): [s.grass(x, 1406, .8 + .2 * (i % 2), 12) for i, x in enumerate(gx)]
def end(s, folder, sky=None, seed=3): sky and s.sky(sky, .12, seed); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Panipat
def panipat_vanguard_story_1(folder):
    """Ali Quli Khan has mounted and looks back once along the road; far behind stand Bairam Khan and the boy Akbar."""
    s = Scene('panipat_vanguard_story_1', 2001); horseman(s, 'aliquli', (1020, 1380), 1.10, False, near=((-108, -622), (-10, -620)), hand='open', legs='walk', tone=.16, hseed=7, look_back=True, quiver=True, seed=2002)
    s.pale = .8; one(s, 'bairam', (250, 1150), .40, False, ((-104, -620), (-40, -520)), ((112, -620), (180, -560)), ('open', 'open'), seed=2003); one(s, 'akbar13', (360, 1156), .30, False, ((-104, -620), (-40, -520)), ((112, -620), (150, -520)), ('open', 'open'), seed=2004)
    s.pale = .55; pl.belltent(s, 130, 1080, 90, 150); pl.belltent(s, 480, 1070, 70, 120, open=False); s.army(1120, 1300, 1640, 7, 120, .24, flags=1, foot=0.); s.pale = .8; pl.path(s, [(300, 1130), (420, 1180), (640, 1280), (820, 1430)], 40, 230); s.pale = 1.; RIDGE(s, [1060, 1056, 1062, 1058, 1064, 1056, 1060], .08, 30, 5, 30); GR(s, 1392); foot_(s, (70, 700, 1560)); end(s, folder, 620, 21)
def panipat_vanguard_story_2(folder):
    """Hemu, years ago, weighs out saltpetre behind the table of his shop; a gunner waits with an empty sack."""
    s = Scene('panipat_vanguard_story_2', 2011); k = 1.06; at = (560, 1330); h = ((118, -640), (190, -790)); c = (at[0] + 196 * k, at[1] - 800 * k)
    q = V3(1290, 1384); k2 = 1.04; hs = lambda: (s.part([(q[0] - 214 * k2, q[1] - 520 * k2, 1), (q[0] - 130 * k2, q[1] - 530 * k2, 1), (q[0] - 116 * k2, q[1] - 380 * k2), (q[0] - 126 * k2, q[1] - 270 * k2, 1), (q[0] - 220 * k2, q[1] - 266 * k2, 1), (q[0] - 226 * k2, q[1] - 400 * k2)], .16, 3., [([(q[0] - 190 * k2, q[1] - 510 * k2), (q[0] - 180 * k2, q[1] - 390 * k2), (q[0] - 196 * k2, q[1] - 290 * k2)], [.5, 2., .4]), ([(q[0] - 150 * k2, q[1] - 510 * k2), (q[0] - 156 * k2, q[1] - 400 * k2)], [.5, 1.8, .4])], .28, 18))
    one(s, 'mughal', tuple(q), k2, True, ((-104, -620), (-60, -500)), ((110, -640), (172, -530)), ('open', ('fist', hs, 0)), (.1, .1), coat=.14, sash=.0, head=dict(beard=None, face=dict(nose=.6, hook=.5, mature=.4)), seed=2012)
    # the table with its sacks and pots, then the man behind it
    pl.sack(s, 140, 1392, 200, 210, .10); [pl.pot(s, x, 1110, r) for x, r in ((250, 44), (346, 34))]; s.part(pl.box(180, 1108, 1010, 1146), .3, 3.4, (), .3, 10); s.part(pl.box(206, 1146, 984, 1392), .14, 3.2, [([(x, 1150), (x + 2, 1388)], [.8, 1.7, .8]) for x in (330, 460, 590, 720, 850)], .26, 20)
    scales(s, c, 1.1); one(s, 'hemu_young', at, k, False, ((-112, -610), (30, -560)), h, ('open', 'fist'), (.0, -.3), seed=2013)
    s.pale = .8; pl.awning(s, 560, 1330, 600, 1090, posts=2); s.pale = .6; pl.hut(s, 1420, 1080, 420, 420, 'tiles'); pl.hut(s, 1010, 1040, 300, 330, 'thatch', seed=2); s.pale = 1.; GR(s, 1396); end(s, folder)
def panipat_vanguard_story_3(folder):
    """Samrat Hemu rides through the open gate of Delhi; people at the side of the road look up at him."""
    s = Scene('panipat_vanguard_story_3', 2021); one(s, 'townwife', (1350, 1388), .66, True, ((-104, -620), (-40, -600)), ((112, -640), (120, -780)), ('open', 'open'), (.0, -.2), tilt=-16, seed=2022); one(s, 'boy', (1235, 1390), .42, True, ((-104, -640), (-60, -520)), ((112, -660), (170, -800)), ('open', 'open'), (.0, -.2), tilt=-16, seed=2023); one(s, 'townsman', (1530, 1386), .74, True, ((-104, -620), (-60, -500)), ((112, -640), (60, -640)), ('open', 'open'), (.0, .0), tilt=-14, coat=.10, seed=2024)
    onelephant(s, (590, 1376), .90, 'hemu', driver='driver', legs='walk', seed=2025, m=.66, near=((-70, -260), (60, -230)), far=((110, -230), (180, -180)), hands=('open', 'open')); s.pale = .7; pl.gate(s, 420, 1290, 760, 'maratha', open=1.); pl.wall(s, (760, 1290), (1660, 1250), 520, 480, 9, .16, 'leaf', 60, 3., 4); s.pale = 1.; GR(s, 1396); end(s, folder)
def panipat_vanguard_story_4(folder):
    """Three riders lie at the edge of a ravine and count a few guns that come up the road; their horses are held behind them."""
    s = Scene('panipat_vanguard_story_4', 2031); o = [(-20, 1430, 1), (-20, 1130), (160, 1090), (420, 1080), (700, 1086), (860, 1100), (930, 1160), (960, 1270), (1010, 1430, 1)]
    k = .92; bank(s, o)
    for i, (x, w, n, f, h) in enumerate(((690, 'aliquli', ((55, -345), (170, -310)), ((205, -320), (335, -375)), ('open', 'point')), (430, 'mughal_mail', ((40, -345), (150, -300)), ((205, -318), (300, -290)), ('open', 'open')), (200, 'mughal', ((40, -330), (150, -290)), None, ('open', None)))): one(s, w, (x, 1270 - 8 * i), k, False, n, f, h, (.0, .0), pose='kneel', lean=20, tilt=-6, sword=False, quiver=i == 1, seed=2032 + i)
    s.pale = .75; s.horse((250, 1010), .44, legs='stand', tone=.2, seed=6); s.horse((60, 1000), .42, legs='stand', tone=.1, seed=9)
    s.pale = .85
    for i, (x, y, q) in enumerate(((1330, 1290, .40), (1230, 1130, .30))): [one(s, 'hemuman', (x + (250 + 230 * j) * q, y - 10 * j), q * .84, False, ((-20, -625), (96, -548)), ((130, -620), (240, -556)), ('fist', 'fist'), (.1, .1), lean=16, step=1.2, sword=False, seed=2036 + i + 2 * j) for j in (0, 1)]; pl.rope(s, [(x + 40 * q, y - 150 * q), (x + 330 * q, y - 462 * q), (x + 760 * q, y - 484 * q)], 5 * q); pl.cannon(s, x - 60 * q, y, q * .9, True, .06)
    pl.path(s, [(1160, 1010), (1240, 1090), (1330, 1180), (1500, 1420)], 26, 230); s.pale = .4
    for i, x in enumerate(np.linspace(760, 1600, 8)): s.elephant((x, 960 + 5 * (i % 2)), .13, True, cloth=False, seed=5 + i)
    s.pale = 1.; s.dust(900, 990, .2); GR(s, 1400, 1020, 1620); end(s, folder)
def panipat_vanguard_truth_1(folder):
    """War elephants have stopped at the edge of a deep ravine, unhurt; from the other side riders look across at them."""
    s = Scene('panipat_vanguard_truth_1', 2041); bank(s, [(-20, 1430, 1), (-20, 1190), (200, 1172), (520, 1176), (730, 1170), (772, 1230), (760, 1330), (800, 1430, 1)]); bank(s, [(1010, 1430, 1), (1050, 1320), (1040, 1230), (1080, 1180), (1300, 1174), (1660, 1184), (1660, 1430, 1)])
    horseman(s, 'mughal_mail', (1345, 1176), .68, True, legs='stand', hand='open', tone=.14, hseed=6, quiver=True, seed=2042); warelephant(s, (430, 1172), .66, legs='stand', seed=2043)
    s.pale = .8; horseman(s, 'mughal', (1540, 1166), .56, True, legs='stand', hand=(300, 420, .03), tone=.24, hseed=9, seed=2047); warelephant(s, (110, 1168), .56, legs='stand', seed=2050, who='afghan')
    s.pale = .5; [pl.smoke_(s, (x, 1140), 240, i, .16, .34) for i, x in enumerate((840, 1000, 1160))]; s.army(1130, 700, 1140, 8, 80, .2, flags=1); s.pale = 1.; RIDGE(s, [1080, 1076, 1082, 1078, 1084, 1076, 1080], .07, 30, 5, 20); end(s, folder, 620, 24)
def panipat_vanguard_truth_2(folder):
    """The tall elephant of Samrat Hemu stands still with an empty seat, unhurt; its driver looks round, the soldiers near it lower their shields."""
    s = Scene('panipat_vanguard_truth_2', 2051); at = (800, 1376); k = .92; on = s.mount(at, k)
    for x, w, kk, fl, sd in ((210, 'hemuman', .84, False, 2052), (1530, 'afghan', .84, True, 2053)): d = -1 if fl else 1; s.shield((x + d * 96 * kk, 1384 - 330 * kk), 136 * kk, kk, .7); one(s, w, (x, 1384), kk, fl, ((-104, -620), (-66, -500)), ((112, -620), (118, -470)), ('open', 'fist'), (.1, .1), tilt=-10, seed=sd)
    b = on((842, 206)); one(s, 'driver', (b[0], b[1] - 4), .54 * k / .9, False, ((-100, -230), (10, -180)), ((104, -230), (150, -180)), ('open', 'open'), (.0, .1), pose='sit', look_back=True, seed=2054); emptyseat(s, on, k); s.elephant(at, k, legs='stand')
    s.pale = .75; one(s, 'afghan', (1240, 1300), .56, True, ((-104, -620), (-66, -500)), ((112, -620), (150, -500)), ('open', 'open'), tilt=8, seed=2055); s.pale = .5; s.army(1170, 1000, 1640, 12, 120, .24, flags=1, foot=1.); s.army(1160, 20, 420, 8, 120, .22, flags=1, foot=1., flip=True); s.pale = 1.; s.dust(1060, 1200, .16); GR(s, 1392); foot_(s, (60, 1580)); end(s, folder)
def panipat_vanguard_truth_3(folder):
    """Two writers sit back to back, each with his own sheet; far behind them the boy Akbar stands alone before a tent."""
    s = Scene('panipat_vanguard_truth_3', 2061); k = 1.16
    for x, w, fl, sd in ((1150, 'writer', False, 2062), (560, 'writer_old', True, 2063)):
        d = -1 if fl else 1; c = (x + d * 121 * k, 1360 - 141 * k); pen = lambda c=c, d=d: pl.stick(s, (c[0] + d * 10, c[1] - 70), (c[0] + d * 44, c[1] + 44), 3.4, .6, 1.8); one(s, w, (x, 1360), k, fl, ((-70, -205), (88, -152)), ((165, -218), (214, -146)), (('fist', pen, 0), 'open'), (.0, .3), pose='sit', tilt=12, seed=sd); sheet(s, (x + (40 if d > 0 else -220) * 1.1, 1360 - 96), 0., 200, 26, False); s.part([(x + d * 70, 1262, 1), (x + d * 250, 1230, 1), (x + d * 262, 1250, 1), (x + d * 80, 1284, 1)], 0, 2.6, (), .1, 6)
    s.pale = .85; one(s, 'akbar13', (850, 1090), .34, False, ((-104, -620), (-40, -520)), ((112, -620), (150, -520)), ('open', 'open'), (.1, .1), seed=2064); s.pale = .6; pl.belltent(s, 980, 1080, 130, 250); pl.belltent(s, 300, 1060, 90, 150, open=False); pl.belltent(s, 1420, 1060, 90, 160, open=False); oillamp(s, (740, 1070), .5); s.pale = 1.; pl.carpet(s, 160, 1560, 1340, 1420, .05); s.night(.34, 1090, None, 20, ((740, 1050, 150),)); end(s, folder)
def panipat_vanguard_truth_4(folder):
    """Samrat Hemu as his people remember him: upright on his elephant in the morning sun; a shopkeeper lifts his small son to see him."""
    s = Scene('panipat_vanguard_truth_4', 2071); k = .84; at = (330, 1388); w = lambda x, y: (at[0] + x * k, at[1] + y * k)
    one(s, 'townsman', at, k, False, ((-70, -610), (150, -650)), ((112, -600), (190, -560)), ('open', 'open'), (-.1, .0), tilt=-12, seed=2073); one(s, 'boy', w(182, -400), .40, False, ((-104, -640), (-60, -520)), ((112, -660), (190, -800)), ('open', 'open'), (.0, -.3), tilt=-6, seed=2072)
    onelephant(s, (985, 1376), .80, 'hemu', driver='driver', legs='walk', seed=2074, m=.66, near=((-70, -260), (60, -230)), far=((110, -230), (180, -180)), hands=('open', 'open')); s.pale = .5; cityline(s, 60, 760, 1110, 90, 5); s.pale = 1.; RIDGE(s, [1080, 1084, 1080, 1086, 1080, 1084, 1080], .07, 26, 5, 20); within(s, s.y < 1080, lambda: s.glow(820, 1060, 520, .46)); GR(s, 1392); foot_(s, (60, 640, 1590)); end(s, folder)


# ---------------------------------------------------------------- Ranthambore
def ranthambore(s, x0, x1, y0, y1, fort=34, seed=9): return rock_of_chittor(s, x0, x1, y0, y1, fort, seed=seed)
def ranthambore_akbar_story_1(folder):
    """Akbar stands in the valley with one man at his side and looks up at the rock; from the wall a few people look down."""
    s = Scene('ranthambore_akbar_story_1', 2101); one(s, 'akbar', (470, 1384), 1.02, False, ((-104, -620), (-10, -540)), ((112, -630), (150, -510)), ('open', 'open'), (.1, .1), tilt=-14, sword=True, seed=2102); one(s, 'officer', (190, 1380), .92, False, ((-104, -620), (-60, -500)), ((104, -630), (60, -540)), ('open', 'open'), (.1, .1), tilt=-12, seed=2103)
    s.pale = .8; pl.forest(s, 1230, 640, 1640, 170, seed=5); s.pale = .7
    for i, (x, t) in enumerate(((1000, 'mewar'), (1080, 'mewar'), (1240, 'farmwife'), (1330, 'mewar'))): within(s, s.y < 410, lambda: one(s, t, (x, 452), .13, True, tilt=14, seed=2104 + i))
    pl.wall(s, (820, 470), (1660, 440), 66, 66, 4, .2, 'round', 22, 2.2, 5); [pl.bastion(s, x, 474, 96, 34, None, .2, line=2.2, seed=i) for i, x in enumerate((900, 1160, 1460))]
    s.pale = .85; s.rock([(640, 1240), (700, 1080), (740, 860), (770, 640), (800, 500), (840, 462), (1100, 456), (1400, 446), (1680, 430), (1700, 1240)], .14, 4., 13, 60); s.pale = 1.; s.ridge(np.linspace(0, s.W, 9), np.array([980, 940, 960, 930, 960, 950, 960, 950, 940.]), .08, 70, 6, 20); GR(s, 1392); foot_(s, (60, 760, 1560)); end(s, folder)
def ranthambore_akbar_story_2(folder):
    """Rao Surjan Hada leans on his wall and looks across the valley at the hill of Ran, as high as his fort."""
    s = Scene('ranthambore_akbar_story_2', 2111); within(s, s.y < 1062, lambda: one(s, 'surjan', (420, 1560), 1.16, False, ((-20, -560), (150, -470)), ((130, -580), (262, -470)), ('open', 'open'), (.0, .0), lean=9, tilt=2, seed=2112))
    pl.wall(s, (-20, 1440), (860, 1440), 380, 380, 6, .22, 'round', 96, 3.8, 4); s.pale = .8; s.hill([(900, 1240), (960, 1000), (1040, 780), (1140, 620), (1280, 560), (1420, 590), (1540, 700), (1720, 860), (1720, 1240)], .14, 3.6, 40, 16, 6); s.pale = .6; pl.forest(s, 1300, 860, 1640, 90, seed=8); s.pale = .45; s.ridge(np.linspace(0, s.W, 9), np.array([900, 860, 880, 840, 820, 850, 820, 800, 820.]), .08, 70, 6, 20); s.pale = 1.; end(s, folder, 460, 26)
def oxrest(s, at, k, flip=False, seed=3, tone=.04):
    """An ox without yoke that stands in the shade and rests."""
    import storyshivaji as sj; sj.ox(s, at, k, flip, tone, seed, yoke=False)
def ranthambore_akbar_story_3(folder):
    """Men with picks and beams open a road up a steep hill for a gun that waits below; the oxen are unharnessed and rest; Akbar points up."""
    s = Scene('ranthambore_akbar_story_3', 2121); one(s, 'akbar', (300, 1388), .96, False, ((-104, -620), (-30, -520)), ((130, -690), (250, -790)), ('open', 'point'), (.1, -.5), tilt=-8, seed=2122); pl.cannon(s, 730, 1388, .84, False, .16)
    s.pale = .95
    for i, (x, y, q, tn) in enumerate(((1010, 1190, .56, .1), (1240, 1010, .48, .24))):
        a = V3(x, y); pk = lambda a=a, q=q: (pl.stick(s, tuple(a + V3(60, -560) * q), tuple(a + V3(250, -860) * q), 9 * q, .4), s.part([tuple(a + V3(160, -900) * q) + (1,), tuple(a + V3(250, -880) * q), tuple(a + V3(340, -790) * q) + (1,), tuple(a + V3(262, -842) * q)], .65, 2.6, (), .3, 5)); one(s, 'bhil', (x, y), q, False, ((40, -640), (116, -650)), ((130, -700), (190, -764)), (('fist', pk, 0), 'fist'), (-.3, -.3), lean=8, step=.9, head=dict(tone=tn), jewel=False, seed=2123 + i)
    pl.stick(s, (1330, 1210), (1610, 1000), 13, .3); a = V3(1470, 1150); one(s, 'bhil', tuple(a), .54, True, ((-60, -640), (60, -700)), ((112, -640), (150, -560)), ('open', 'open'), lean=6, step=.8, head=dict(tone=.02), jewel=False, seed=2126)
    pl.path(s, [(1330, 760), (1240, 880), (1330, 1010), (1130, 1130), (1210, 1240), (980, 1420)], 30, 260); s.hill([(820, 1410), (900, 1240), (1040, 1040), (1180, 860), (1320, 700), (1460, 600), (1700, 540), (1700, 1410)], .13, 3.8, 34, 14, 5); s.pale = .8; pl.mango(s, 640, 1150, 420); oxrest(s, (560, 1160), .32, True, 4); oxrest(s, (770, 1170), .32, False, 6, .1); s.pale = .5; ranthambore(s, 60, 900, 600, 900, 26); s.pale = 1.; GR(s, 1396, 40, 960); end(s, folder)
def ranthambore_akbar_truth_1(folder):
    """Under a covered way of beams and hides three men carry a basket of earth; a fourth looks out towards the rock."""
    s = Scene('ranthambore_akbar_truth_1', 2131); k = .94; a, b_ = (400, 1384), (800, 1384); one(s, 'bhil', (1240, 1380), .94, False, ((-104, -620), (-40, -520)), ((120, -650), (126, -790)), ('open', 'open'), (.1, .0), jewel=False, head=dict(tone=.04), tilt=-8, seed=2132)
    basket2(s, (a[0] + 190 * k, a[1] - 440 * k), (b_[0] - 170 * k, b_[1] - 440 * k)); one(s, 'bhil', a, k, False, ((-60, -600), (108, -470)), ((112, -620), (150, -480)), ('open', 'open'), (.1, .1), lean=6, step=.9, jewel=False, head=dict(tone=.24), seed=2133); one(s, 'bhil', b_, k, True, ((-60, -600), (92, -470)), ((112, -620), (140, -480)), ('open', 'open'), (.1, .1), lean=4, step=.6, jewel=False, head=dict(tone=.1, moustache='up'), seed=2134); s.pale = .85; one(s, 'bhil', (610, 1330), .86, False, ((-104, -620), (-20, -500)), ((112, -600), (120, -460)), ('open', 'open'), jewel=False, head=dict(moustache='down', tone=.02), seed=2135); s.pale = 1.
    coveredway(s, 110, 1400, 330, 1384); s.pale = .6; ranthambore(s, 960, 1760, 640, 1010, 36); s.pale = .5; pl.forest(s, 1130, 900, 1640, 90, seed=3); s.pale = 1.; GR(s, 1394); end(s, folder)
def ranthambore_akbar_truth_2(folder):
    """Akbar has got up from his seat before the tent and goes to meet two young riders, Duda and Bhoj, with open hands."""
    s = Scene('ranthambore_akbar_truth_2', 2141); one(s, 'akbar', (590, 1384), 1.04, False, ((-60, -600), (110, -540)), ((116, -640), (240, -590)), ('open', 'open'), (.0, -.1), step=1., seed=2142); one(s, 'duda', (1060, 1384), .98, True, ((-104, -620), (-40, -500)), ((104, -620), (50, -520)), ('open', 'open'), (.1, .1), seed=2143); one(s, 'bhoj', (1290, 1376), .94, True, ((-124, -610), (-170, -500)), ((104, -620), (150, -520)), ('fist', 'open'), (.1, .1), seed=2144)
    s.pale = .9; s.horse((1500, 1340), .66, True, legs='stand', tone=.18, seed=6, reins=(1290 + 160, 1376 - 470)); s.pale = .9; pl.seat(s, 250, 1330, 190, 110); s.pale = .7; pl.pavilion(s, 330, 1290, 400, 880, saffron=.0); s.pale = .5; pl.camp(s, 1080, 760, 1620, 7, 80, seed=4, smoke=0); ranthambore(s, 800, 1720, 620, 940, 28); s.pale = 1.; GR(s, 1392); end(s, folder)
def lute(s, c, turn=0., k=1.):
    """A plucked instrument with a long neck and a round belly. c: the middle of the belly."""
    H = s.at(*c, k, turn); [s.P.f([H.to(p) / s.u for p in ((-30, v), (430, v * .5))], 1.1) for v in (-7, 0, 7)]; s.P.ink(); [s.part([(x, -16, 1), (x + 6, -42), (x + 14, -42), (x + 12, -16, 1)], .5, 1.8, (), .2, 3, 0, H) for x in (392, 418)]; s.part([(60, -15, 1), (440, -11, 1), (452, 0), (440, 11, 1), (60, 15, 1)], .34, 2.6, (), .3, 6, 0, H); s.part([(-82, 0), (-60, -56), (0, -78), (56, -44), (84, -14, 1), (84, 14, 1), (56, 44), (0, 78), (-60, 56)], .26, 3.2, [([(-44, -30), (-44, 30)], [1.6, 2.6, 1.6])], .3, 20, 0, H)
def ranthambore_akbar_truth_3(folder):
    """A singer sits under a tree with his instrument; in the air above his listeners Rao Surjan Hada stands before Akbar, upright, his sword at his side."""
    s = Scene('ranthambore_akbar_truth_3', 2151); at = (330, 1384); k = 1.02; lu = lambda: lute(s, (at[0] - 20 * k, at[1] - 160 * k), -.42, k)
    one(s, 'singer', at, k, False, ((-116, -250), (-10, -166)), ((120, -300), (216, -262)), (('open', lu, 0), 'open'), (.2, -.2), pose='sit', tilt=-6, seed=2152); lu()
    for i, (x, w, kk) in enumerate(((1010, 'farmer', .70), (1230, 'farmwife', .64), (1440, 'farmer', .70))): one(s, w, (x, 1388), kk, True, ((-100, -240), (0, -190)), ((100, -240), (140, -170)), ('open', 'open'), pose='sit', tilt=-8, head=dict(tone=(.1, .06, .24)[i]), seed=2153 + i)
    s.pale = .42; one(s, 'surjan', (900, 1010), .72, False, ((-104, -620), (-60, -500)), ((104, -630), (140, -510)), seed=2156); one(s, 'akbar', (1240, 1010), .72, True, ((-104, -620), (-60, -500)), ((112, -620), (200, -560)), seed=2157); s.P.b([(760, 1022), (1060, 1030), (1400, 1020)], [.4, 5., .4], dry=.7, tone=.4); s.P.ink(); s.pale = .9; pl.mango(s, 130, 1330, 1060); s.pale = 1.; GR(s, 1394); foot_(s, (680, 1580)); end(s, folder)
def ranthambore_akbar_truth_4(folder):
    """Rao Surjan Hada rides home between his two sons; at a fork in the road Duda looks to the hills and Bhoj to the town."""
    s = Scene('ranthambore_akbar_truth_4', 2161); horseman(s, 'surjan', (820, 1384), .94, False, near=((-108, -622), (0, -620)), hand='open', legs='walk', tone=.08, hseed=6, seed=2162); s.pale = .92; horseman(s, 'duda', (330, 1330), .78, False, near=((-108, -622), (0, -620)), hand='open', legs='walk', tone=.24, hseed=8, look_back=True, seed=2163); s.pale = .85; horseman(s, 'bhoj', (1290, 1290), .70, False, near=((-108, -622), (0, -620)), hand='open', legs='walk', tone=.14, hseed=9, seed=2164)
    s.pale = .6; town(s, 1250, 1640, 960, 90, 5, .10, 5, 2); pl.path(s, [(1500, 960), (1320, 1040), (1000, 1120), (820, 1210), (760, 1420)], 20, 220); pl.path(s, [(240, 900), (380, 970), (600, 1050), (770, 1180)], 20, 70); s.pale = .55; s.hill([(-60, 960), (60, 760), (200, 620), (360, 640), (480, 780), (640, 900), (780, 960)], .15, 3.4, 30, 20, 5); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([860, 820, 800, 830, 800, 780, 790, 770, 780.]), .08, 60, 6, 20); s.pale = 1.; GR(s, 1396); end(s, folder, 460, 27)
def bundle(s, x, y, r): s.part([(x - r, y, 1), (x - r * 1.05, y - r * .7), (x - r * .3, y - r * 1.2), (x + r * .4, y - r * 1.15), (x + r * 1.05, y - r * .6), (x + r, y, 1), (x, y + r * .16)], .12, 3., [([(x - r * .8, y - r * .4), (x, y - r * .9), (x + r * .7, y - r * .3)], [.5, 2., .5]), ([(x - r * .3, y - r * 1.1), (x, y - r * .7), (x + r * .3, y - r * 1.1)], [.5, 1.8, .5])], .28, 16)
def ranthambore_akbar_truth_5(folder):
    """The gate of Ranthambore stands open; a farmer, his wife and their child walk out past the soldiers with their bundles."""
    s = Scene('ranthambore_akbar_truth_5', 2171); k = .86; bundle(s, 962 + 6, 1388 - 1000 * k, 86); one(s, 'farmer', (950, 1388), k, False, ((-176, -750), (-96, -905)), ((112, -620), (150, -500)), ('open', 'open'), (-.2, .1), step=1., seed=2172); one(s, 'boy', (1160, 1390), .52, False, ((-104, -640), (-130, -520)), ((112, -640), (160, -530)), ('open', 'open'), step=1., seed=2173)
    bundle(s, 700 + 100 * .8, 1384 - 470 * .8, 64); one(s, 'farmwife', (690, 1384), .82, False, ((-60, -610), (70, -520)), ((112, -620), (150, -530)), ('open', 'open'), step=.8, seed=2174)
    s.pale = .92; one(s, 'mughal', (260, 1360), .86, False, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), seed=2175); one(s, 'mughal_mail', (1440, 1366), .88, True, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), seed=2176)
    s.pale = .75; pl.gate(s, 700, 1240, 760, 'maratha', open=1.); pl.wall(s, (980, 1240), (1660, 1280), 440, 460, 8, .16, 'round', 70, 3., 6); pl.wall(s, (-20, 1260), (420, 1240), 440, 440, 8, .16, 'round', 70, 3., 7); s.pale = 1.; pl.path(s, [(700, 1240), (760, 1300), (900, 1360), (1240, 1430)], 170, 420); GR(s, 1396); end(s, folder)


# ---------------------------------------------------------------- the ride to Gujarat
def ahmedabad_akbar_story_1(folder):
    """Akbar and Raja Bhagwant Das ride side by side through a narrow lane between hedges of thorn."""
    s = Scene('ahmedabad_akbar_story_1', 2201); thornhedge(s, 1420, -20, 1660, 190, 3); horseman(s, 'akbar_mail', (900, 1370), 1.0, False, near=((-108, -622), (0, -620)), hand='open', legs='walk', tone=.08, hseed=6, seed=2202); horseman(s, 'bhagwant', (560, 1330), .96, False, near=((-120, -622), (-20, -640)), hand=(420, 460, .04), legs='walk', tone=.26, hseed=8, seed=2203)
    s.pale = .75; horseman(s, 'mughal_mail', (130, 1270), .60, False, legs='walk', hand=(360, 420, .02), tone=.2, hseed=9, seed=2204); s.pale = .8; thornhedge(s, 1180, -20, 1660, 230, 5, .7); s.pale = .5; pl.babul(s, 1480, 1010, 300); pl.babul(s, 300, 1000, 240); pl.water(s, 940, 990, 700, 1640, .14, 20); s.pale = 1.; RIDGE(s, [930, 926, 932, 928, 934, 928, 930], .06, 20, 5, 20); end(s, folder, 420, 28)
def saddlebag(s, c, k=1.): x, y = c; [s.part([(x + d * 14 * k, y - 20 * k, 1), (x + d * 110 * k, y - 10 * k, 1), (x + d * 116 * k, y + 100 * k), (x + d * 66 * k, y + 116 * k), (x + d * 18 * k, y + 104 * k)], .3, 3., (), .3, 14, deco=lambda d=d: band(s.P, [(x + d * 24 * k, y + 30 * k), (x + d * 106 * k, y + 36 * k)], 11 * k, 18 * k, m='leaf')) for d in (-1, 1)]; s.part([(x - 30 * k, y - 26 * k, 1), (x + 30 * k, y - 26 * k, 1), (x + 26 * k, y + 6 * k, 1), (x - 26 * k, y + 6 * k, 1)], .2, 2.8, (), .3, 6)
def ahmedabad_akbar_story_2(folder):
    """A messenger covered with dust kneels before Akbar in the courtyard; a servant who was unpacking stops with a saddle bag in his hands."""
    s = Scene('ahmedabad_akbar_story_2', 2211); one(s, 'akbar', (640, 1384), 1.08, False, ((-104, -620), (-60, -500)), ((116, -640), (220, -560)), ('open', 'open'), (.1, .0), tilt=8, lean=2, seed=2212); one(s, 'mughal', (1080, 1384), .98, True, ((-104, -350), (20, -290)), ((124, -380), (220, -400)), ('open', ('open', lambda: s.letter((1080 - 270 * .98, 1384 - 420 * .98), .0, .9), 0)), (.1, .0), pose='kneel', tilt=-14, lean=2, head=dict(beard=None, moustache='thin', tone=.24), seed=2213)
    s.pale = .92; c = (1430 - 90 * .84, 1340 - 520 * .84); one(s, 'singer', (1430, 1340), .84, True, ((-60, -600), (60, -520)), ((112, -620), (150, -530)), ('open', 'open'), (.1, .1), coat=.10, seed=2214, front=None); saddlebag(s, (c[0], c[1] + 20), .8)
    s.pale = .7; [pl.pillar(s, x, 420, 1220, 30, 'wada', .14) for x in (90, 440, 1180, 1560)]; s.part(pl.box(30, 330, 1620, 420), .12, 3.4, (), .24, 16, deco=lambda: band(s.P, [(40, 376), (1610, 376)], 24, 40, m='flower')); s.pale = .55; [pl.stick(s, (x, 330), (x + 4, 90), 8, .4) for x in (980, 1120, 1260, 1400)]; [pl.stick(s, (950, y), (1440, y - 6), 6, .4) for y in (150, 240)]; s.pale = .45; s.part(pl.box(500, 700, 1120, 1190), .10, 3., (), .2, 20); [s.part([(x - 60, 1190, 1), (x - 60, 900, 1), (x, 830), (x + 60, 900, 1), (x + 60, 1190, 1)], .4, 2.6, (), .2, 12) for x in (620, 810, 1000)]; s.pale = 1.; GR(s, 1394); end(s, folder)
def ahmedabad_akbar_story_3(folder):
    """Akbar has got down on a river bank at dawn; his tired riders lean against their horses at the water."""
    s = Scene('ahmedabad_akbar_story_3', 2221); one(s, 'akbar_mail', (330, 1384), 1.08, False, ((-104, -620), (-60, -500)), ((104, -630), (140, -510)), ('open', 'open'), (.1, .1), seed=2222)
    for i, (x, y, k, w, t) in enumerate(((1010, 1320, .62, 'mughal_mail', .2), (1400, 1290, .56, 'mughal', .08), (760, 1240, .46, 'mughal', .3))): s.pale = (1., .92, .8)[i]; one(s, w, (x - 40 * k, y + 12), k * .98, False, ((-60, -650), (70, -700)), ((112, -620), (150, -520)), ('open', 'open'), (-.2, .1), lean=5, tilt=14, head=dict(beard=None) if w == 'mughal' else None or {}, seed=2223 + i); s.horse((x, y), k, legs='stand', tone=t, seed=6 + i)
    s.pale = .85; pl.water(s, 1110, 1250, 480, 1640, .18, 40); s.pale = .5; [pl.belltent(s, x, 1060, 50, 90, open=False) for x in (760, 900, 1420)]; cityline(s, 640, 1640, 1030, 110, 6); s.pale = 1.; within(s, s.y < 1000, lambda: s.glow(1060, 930, 460, .4)); GR(s, 1394); foot_(s, (60, 620, 1590)); end(s, folder)
def ahmedabad_akbar_truth_1(folder):
    """A short line of riders crosses the dry land at a trot under the stars, Akbar at the head."""
    s = Scene('ahmedabad_akbar_truth_1', 2231); horseman(s, 'akbar_mail', (1130, 1376), .92, False, near=((-108, -622), (0, -620)), hand='open', legs='walk', tone=.06, hseed=6, lean=4, seed=2232)
    for i, (x, y, k, t) in enumerate(((620, 1310, .70, .24), (270, 1260, .54, .14), (40, 1220, .42, .3))): s.pale = 1. - .1 * i; horseman(s, ('bhagwant', 'mughal_mail', 'mughal')[i], (x, y), k, False, legs='walk', hand=(360, 420, .04), tone=t, hseed=7 + i, lean=4, seed=2233 + i)
    s.pale = .7; pl.babul(s, 1500, 1150, 260); s.pale = .6; s.hill([(700, 1130), (860, 1050), (1040, 1010), (1240, 1040), (1420, 1100), (1500, 1130)], .3, 3., 18, 10, 5); s.pale = 1.; s.dust(1240, 1330, .16); s.night(.46, 1140, None, 90, ()); GR(s, 1392); foot_(s, (680, 1580)); end(s, folder)
def ahmedabad_akbar_truth_2(folder):
    """Akbar rides under the royal umbrella at the head of a small troop; across the field a much longer line of riders turns to face him."""
    s = Scene('ahmedabad_akbar_truth_2', 2241); s.umbrella((300, 330), (330, 1100), 190); horseman(s, 'akbar_mail', (430, 1384), .96, False, near=((-108, -622), (0, -620)), hand='open', legs='stand', tone=.08, hseed=6, head=dict(hat='helmet', saffron=.3), seed=2242)
    s.pale = .85; horseman(s, 'mughal_mail', (180, 1310), .70, False, legs='stand', hand='open', tone=.22, hseed=9, seed=2243)
    s.pale = .85; horseman(s, 'mughal_mail', (1420, 1290), .52, True, legs='walk', hand='open', tone=.18, hseed=8, quiver=True, seed=2244); s.pale = .75; horseman(s, 'mughal', (1190, 1250), .44, True, legs='stand', hand=(360, 420, .03), tone=.08, hseed=5, seed=2245); s.pale = .7; s.army(1200, 780, 1660, 16, 190, .3, flags=3, foot=0., flip=True); s.pale = .5; s.army(1140, 760, 1660, 18, 130, .22, flags=2, foot=0., flip=True); cityline(s, 900, 1640, 1010, 90, 7); s.pale = 1.; s.dust(1010, 1180, .16); GR(s, 1392); foot_(s, (60, 860, 1590)); end(s, folder, 460, 29)
def ahmedabad_akbar_truth_3(folder):
    """The horse of Akbar has lain down to rest, unhurt; Raja Bhagwant Das throws up his arms and calls it a good sign, Saif Khan smiles."""
    s = Scene('ahmedabad_akbar_truth_3', 2251); lyinghorse(s, (640, 1392), .84); one(s, 'akbar_mail', (420, 1330), .98, False, ((-104, -620), (-60, -500)), ((112, -620), (190, -540)), ('open', 'open'), (.1, .1), tilt=10, seed=2252); one(s, 'bhagwant', (1180, 1380), .98, True, ((-110, -700), (-120, -860)), ((130, -720), (190, -860)), ('open', 'open'), (.0, .0), tilt=-8, head=dict(mouth=1.), seed=2253); one(s, 'saifkhan', (1450, 1370), .90, True, ((-104, -620), (-30, -520)), ((104, -620), (20, -540)), ('open', 'open'), head=dict(mouth=1.), seed=2254)
    s.pale = .6; [horseman(s, ('mughal', 'mughal_mail')[i % 2], (x, 1130), .30, False, legs='stand', hand='open', tone=.2, hseed=5 + i, seed=2255 + i) for i, x in enumerate((760, 940))]; pl.water(s, 1080, 1160, 20, 1620, .16, 40); s.pale = 1.; RIDGE(s, [1050, 1046, 1052, 1048, 1054, 1046, 1050], .07, 30, 5, 30); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 460, 30)
def ahmedabad_akbar_truth_4(folder):
    """In the evening Akbar stands alone on the empty field with his back to us; his men sit round a small fire and do not talk."""
    s = Scene('ahmedabad_akbar_truth_4', 2261); helmet(s, (1170 + 122, 1384 - 392), .82, .0); coatback(s, (1170, 1384), 1.04, 'turban', .2, .5, 2262); s.pale = .92; pl.fire(s, (430, 1330), .62)
    for i, (x, y, fl, w, tl) in enumerate(((220, 1320, False, 'mughal', 14), (650, 1322, True, 'bhagwant', 12), (400, 1240, False, 'mughal', 16))): s.pale = .92 - .1 * (i == 2); one(s, w, (x, y), .56, fl, ((-96, -240), (40, -190)), ((104, -230), (130, -170)), ('open', 'open'), pose='sit', tilt=tl, sword=False, seed=2263 + i)
    s.pale = 1.; s.P.b([(20, 1130), (500, 1124), (1100, 1132), (1620, 1126)], [.4, 2.6, 2.2, .4], dry=.5, tone=.5); s.P.ink(); s.night(.36, 1128, None, 30, ((430, 1240, 260),)); GR(s, 1394); foot_(s, (860, 1500)); end(s, folder)
def ahmedabad_akbar_truth_5(folder):
    """A weaver and a merchant of Ahmedabad hold a long cloth up to the light by the river; far away Akbar and his riders leave for home."""
    s = Scene('ahmedabad_akbar_truth_5', 2271); k = 1.02; a, b_ = (330, 1384), (1300, 1384); A, B = V3(a[0] + 190 * k, a[1] - 790 * k), V3(b_[0] - 190 * k, b_[1] - 800 * k)
    one(s, 'farmer', a, k, False, ((-40, -700), (120, -790)), ((130, -700), (186, -800)), ('open', 'fist'), (-.2, -.2), tilt=-8, head=dict(age=1), seed=2272); one(s, 'writer', b_, k, True, ((-40, -700), (120, -790)), ((130, -700), (186, -800)), ('open', 'fist'), (-.2, -.2), tilt=-8, coat=.12, head=dict(moustache='down', hat='wound'), seed=2273)
    top = sp([tuple(A), tuple(A * .7 + B * .3 + V3(0, 60)), tuple(A * .3 + B * .7 + V3(0, 62)), tuple(B)], 30); n = 340; s.part([(*top[0], 1), *map(tuple, top[4:-4:5]), (*top[-1], 1), (B[0] + 4, B[1] + n, 1), (B[0] - 130, B[1] + n + 34), (B[0] - 270, B[1] + n + 20), (A[0] + 150, A[1] + n + 40), (A[0] - 4, A[1] + n, 1)], 0, 3., [([tuple(top[i]), (top[i][0] + 6, top[i][1] + n * .5), (top[i][0] - 4, top[i][1] + n * .9)], [.4, 1.8, .4]) for i in (4, 9, 14, 19, 25)], .16, 30, .42, deco=lambda: [band(s.P, [(A[0] + 4, A[1] + n * v + 20), (A[0] + 160, A[1] + n * v + 62), (B[0] - 160, B[1] + n * v + 62), (B[0] - 4, B[1] + n * v + 20)], 26, 42, m='flower') for v in (.14, .82)])
    s.pale = .6; pl.water(s, 1090, 1200, 20, 1640, .16, 40); pl.hull(s, 900, 1150, 170, 22); pl.stick(s, (900, 1130), (900, 1010), 4, .4); s.pale = .45; s.army(1068, 1330, 1640, 6, 60, .3, flags=1, foot=0.); cityline(s, 40, 1240, 1060, 100, 8); s.pale = 1.; GR(s, 1394); foot_(s, (60, 800, 1590)); end(s, folder)


# ---------------------------------------------------------------- Man Singh in Gogunda
def gogunda_amber_story_1(folder):
    """Man Singh sits on the steps of the hall at Gogunda with his helmet beside him; nobody is in the square."""
    s = Scene('gogunda_amber_story_1', 2301); helmet(s, (800, 1168), 1.1); one(s, 'mansingh', (540, 1206), 1.16, False, ((-60, -240), (90, -180)), ((112, -240), (180, -190)), ('open', 'open'), (.1, .1), pose='sit', tilt=12, sword=False, seed=2302)
    for i, y in enumerate((1206, 1270, 1336)): s.part([(60 - 30 * i, y, 1), (1020 + 44 * i, y, 1), (1026 + 44 * i, y + 66, 1), (56 - 30 * i, y + 66, 1)], .12 + .03 * i, 3.4, [([(200 + 260 * j, y + 6), (204 + 260 * j, y + 60)], [.6, 1.6, .4]) for j in range(3)], .24, 14)
    pl.door(s, 300, 1200, 120, 760, open=False); s.part(pl.box(-10, 330, 940, 1206), .08, 3.6, [([(700, 420), (730, 520), (716, 600)], [.4, 1.6, .3])], .2, 40); s.part(pl.box(-10, 280, 990, 340), .2, 3.4, (), .26, 14); s.pale = .6; town(s, 1040, 1640, 1080, 160, 4, .08, 9, 2); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([760, 720, 700, 740, 700, 640, 660, 640, 620.]), .10, 90, 9, 30); s.pale = 1.; GR(s, 1410, 1000, 1620); end(s, folder)
def gogunda_amber_story_2(folder):
    """Three soldiers push a cart and a beam across a street at dusk; Man Singh behind them looks up at the dark ridge."""
    s = Scene('gogunda_amber_story_2', 2311); k = .90
    for i, (x, w) in enumerate(((800, 'mughal'), (560, 'mughal_mail'))): one(s, w, (x, 1384 - 8 * i), k, False, ((40, -640), (190, -600)), ((150, -660), (236, -620)), ('open', 'open'), (.0, .0), lean=14, step=1., tilt=-4, seed=2312 + i)
    cart(s, 1250, 1384, .88, False, 3, 0, 7); pl.stick(s, (930, 1210), (1580, 1130), 15, .3); s.pale = .92; one(s, 'mughal', (1530, 1350), .84, True, ((40, -650), (180, -640)), ((150, -660), (220, -640)), ('open', 'open'), (.0, .0), lean=10, step=1., head=dict(beard=None, tone=.02), seed=2314); one(s, 'mansingh', (240, 1376), 1.02, False, ((-104, -620), (-30, -500)), ((104, -630), (150, -520)), ('open', 'open'), tilt=-12, seed=2315)
    s.pale = .65; pl.hut(s, 460, 1090, 420, 420, 'tiles'); pl.hut(s, 1000, 1060, 400, 380, 'tiles', seed=2); pl.hut(s, 1440, 1080, 420, 420, 'thatch', seed=3); s.pale = .9; s.hill([(-60, 900), (160, 700), (400, 560), (640, 480), (860, 500), (1100, 420), (1340, 400), (1720, 500), (1720, 900)], .4, 3.6, 40, 30, 9); s.pale = 1.; s.night(.24, 900, None, 8, ()); GR(s, 1394); end(s, folder)
def gogunda_amber_story_3(folder):
    """A soldier opens the door of an empty house and finds one clay pot upside down on the floor."""
    s = Scene('gogunda_amber_story_3', 2321); one(s, 'mughal', (356, 1384), 1.16, False, ((-104, -620), (-60, -500)), ((130, -680), (190, -770)), ('open', 'open'), (.1, -.2), step=.6, tilt=12, head=dict(beard=None, moustache='thin', tone=.02), seed=2322)
    s.part([(560, 1384, 1), (560, 380, 1), (690, 430, 1), (690, 1330, 1)], .34, 3.6, [([(572, y), (682, y + 8)], 1.8) for y in (560, 800, 1040, 1240)] + [([(626, 404), (626, 1350)], [.8, 1.8, .8])], .3, 16); s.part([(560, 330, 1), (700, 330, 1), (700, 440, 1), (560, 384, 1)], .6, 2., (), .2, 10)
    s.part([(920, 1352, 1), (926, 1240), (950, 1186), (990, 1164), (1040, 1164), (1080, 1186), (1106, 1240), (1112, 1352, 1), (1016, 1364)], .24, 3.6, [([(930, 1330), (1016, 1342), (1104, 1330)], [.6, 2.2, .6]), ([(938, 1240), (1016, 1252), (1096, 1240)], [.4, 1.6, .4])], .32, 24); s.part([(976, 1166), (984, 1146), (1048, 1146), (1056, 1166)], .3, 2.6, (), .3, 5)
    # the back door with the path that goes up to the hills
    x0, x1, y0, y1 = 1240, 1480, 560, 1230; m = (s.x > x0) & (s.x < x1) & (s.y > y0) & (s.y < y1); s.pale = .7; within(s, m, lambda: (pl.path(s, [(1370, 860), (1330, 960), (1400, 1060), (1350, 1240)], 14, 130), s.hill([(1200, 940), (1280, 800), (1370, 700), (1500, 660), (1560, 940)], .14, 3., 18, 8, 5))); s.pale = 1.
    s.part([(x0 - 34, y1, 1), (x0 - 34, y0 - 40, 1), (x1 + 34, y0 - 40, 1), (x1 + 34, y1, 1), (x1, y1, 1), (x1, y0, 1), (x0, y0, 1), (x0, y1, 1)], .30, 3.4, (), .28, 10); keep = s.B.cover.copy(); s.B.cover[:] = np.maximum(s.B.cover, m.astype(np.float32)); s.part([(690, 1250, 1), (690, 300, 1), (1650, 300, 1), (1650, 1250, 1)], .26, 3.4, [([(820, 520), (850, 640), (836, 740)], [.4, 1.6, .3]), ([(1130, 700), (1150, 800)], [.4, 1.4, .3])], .3, 60); s.part([(540, 1400, 1), (690, 1250, 1), (1650, 1250, 1), (1650, 1400, 1)], .10, 3., (), .16, 20); s.B.cover[:] = np.where(m, keep, s.B.cover)
    s.part([(470, 1390, 1), (470, 250, 1), (1650, 250, 1), (1650, 330, 1), (560, 330, 1), (560, 1390, 1)], .12, 3.6, (), .24, 20); GR(s, 1394, 40, 560); end(s, folder)
def gogunda_amber_story_4(folder):
    """Man Singh holds the reins of a young rider who wants to follow two men of Mewar into the hills; a cart with sacks stands safe on the road."""
    s = Scene('gogunda_amber_story_4', 2331); h = (1130 - 180 * 1.04, 1384 - 720 * 1.04); one(s, 'mansingh', (1130, 1384), 1.04, True, ((-104, -620), (-40, -520)), ((124, -660), (180, -720)), ('open', 'fist'), (.1, .0), tilt=-6, seed=2332); horseman(s, 'mughal', (560, 1376), .98, False, near=((-120, -622), (-20, -640)), hand=(420, 460, .04), legs='walk', tone=.14, hseed=6, head=dict(beard=None, moustache='thin', tone=.02, face=dict(mature=-1, jaw=-.4)), seed=2333); s.P.b([h, (h[0] - 30, h[1] + 10), (h[0] - 70, h[1] - 10)], 3.4, dry=.1); s.P.ink()
    s.pale = .8; cart(s, 1400, 1180, .30, False, 6, 2, 7); one(s, 'driver', (1560, 1190), .30, True, seed=2334); s.pale = .6; [horseman(s, 'mewar', (x, y), q, True, legs='stand', hand=(340, 420, .02), tone=t, hseed=8 + i, look_back=i == 1, seed=2335 + i) for i, (x, y, q, t) in enumerate(((1440, 902, .17, .2), (1560, 892, .16, .1)))]; pl.forest(s, 900, 1290, 1640, 150, seed=6); s.pale = .55; s.hill([(760, 960), (900, 900), (1100, 880), (1400, 880), (1720, 860), (1720, 960)], .13, 3., 20, 6, 6); s.pale = .8; pl.path(s, [(-20, 1186), (500, 1196), (1100, 1190), (1660, 1186)], 30, 40, stonesn=6); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([760, 700, 660, 700, 640, 600, 620, 600, 580.]), .10, 90, 9, 30); s.pale = 1.; GR(s, 1392); foot_(s, (60, 840, 1590)); end(s, folder)
def bread(s, c, r, half=0): x, y = c; o = [(x + r * math.cos(a), y + r * .42 * math.sin(a)) for a in np.linspace(0, 6.2832, 15)[:-1]]; o = [p for p in o if not half or (p[0] - x) * half > -r * .2]; s.part(o, .05, 2.8, [([(x - r * .2, y - 4), (x + r * .2, y - 2)], [.4, 1.6, .4]), ([(x + r * .3, y + r * .16), (x + r * .5, y + r * .12)], [.4, 1.4, .4])], .24, 8)
def gogunda_amber_truth_1(folder):
    """Man Singh shares one flat bread with his men behind a barrier of carts and gives away the larger piece."""
    s = Scene('gogunda_amber_truth_1', 2341); k = 1.12; at = (420, 1370); w = lambda x, y: (at[0] + x * k, at[1] + y * k)
    one(s, 'mansingh', at, k, False, ((-104, -240), (20, -210)), ((124, -290), (240, -300)), (('open', lambda: bread(s, w(62, -232), 34, 1), 0), ('open', lambda: bread(s, w(300, -318), 66, -1), 0)), (.0, -.1), pose='sit', sword=False, seed=2342)
    for i, (x, y, kk, wh, hd, t) in enumerate(((1020, 1372, 1.02, 'mughal', ((112, -300), (220, -310)), 2), (1330, 1366, .98, 'mughal_mail', ((104, -240), (140, -180)), 8))): one(s, wh, (x, y), kk, True, ((-104, -240), (0, -190)), hd, ('open', 'open'), (.0, -.1), pose='sit', tilt=t, seed=2343 + i)
    s.pale = .85; one(s, 'mughal', (700, 1250), .84, False, ((-104, -240), (0, -190)), ((104, -240), (140, -180)), ('open', 'open'), pose='sit', head=dict(beard=None, tone=.2), tilt=8, seed=2346); s.pale = .8; barricade(s, 60, 1190, 620, 1.1, 5); barricade(s, 900, 1190, 620, 1.1, 8); s.pale = .6; pl.path(s, [(820, 800), (760, 880), (830, 980), (790, 1180)], 14, 130); s.pale = .55; s.hill([(860, 1000), (960, 840), (1120, 700), (1320, 620), (1720, 560), (1720, 1000)], .13, 3.4, 26, 16, 6); s.hill([(-60, 1000), (-60, 620), (200, 640), (420, 700), (600, 820), (720, 1000)], .13, 3.4, 26, 16, 7); s.pale = 1.; GR(s, 1392); end(s, folder, 420, 31)
def gogunda_amber_truth_2(folder):
    """The army of Man Singh marches out by the northern road; on a ridge above the town Maharana Pratap sits on a brown horse and lets it go."""
    s = Scene('gogunda_amber_truth_2', 2351); horseman(s, 'pratap_helmet', (480, 1200), .98, False, near=((-100, -600), (100, -610)), hand=(500, 480, .10), legs='stand', tone=.40, hseed=9, seed=2352); bank(s, [(-20, 1430, 1), (-20, 1190), (200, 1196), (560, 1194), (820, 1206), (920, 1260), (980, 1340), (1060, 1430, 1)])
    s.pale = .7; town(s, 1040, 1600, 1220, 84, 7, .10, 4, 3); pl.path(s, [(1620, 760), (1500, 840), (1380, 920), (1300, 1040), (1320, 1240)], 16, 80); s.pale = .8; [s.army(y, x0, x1, n, h, .34, flags=f, foot=.8) for y, x0, x1, n, h, f in ((1080, 1230, 1420, 6, 84, 1), (980, 1290, 1470, 7, 62, 1), (890, 1370, 1570, 8, 46, 1))]; s.pale = .5; s.hill([(900, 900), (1040, 780), (1200, 720), (1340, 760), (1440, 830)], .12, 3., 20, 12, 5); s.ridge(np.linspace(0, s.W, 9), np.array([800, 760, 740, 720, 660, 640, 620, 640, 610.]), .10, 90, 9, 30); s.pale = 1.; end(s, folder, 460, 32)
def gogunda_amber_truth_3(folder):
    """Man Singh waits alone outside the door of an audience tent, his arms folded; Akbar inside gets ready for the road and does not call him."""
    s = Scene('gogunda_amber_truth_3', 2361); one(s, 'mansingh', (430, 1384), 1.10, True, ((-110, -600), (56, -610)), ((112, -600), (-30, -640)), ('open', 'open'), (.1, .1), tilt=10, seed=2362)
    m = (s.x > 830) & (s.x < 1330) & (s.y > 560) & (s.y < 1300); s.pale = .92; one(s, 'akbar', (1090, 1290), .74, False, ((-60, -600), (80, -540)), ((112, -610), (110, -520)), ('open', 'open'), (.1, .1), sword=True, tilt=10, seed=2363); pl.chest(s, 1240, 1290, 62, 80)
    s.pale = .85; pl.pavilion(s, 1080, 1300, 480, 1040, inside=.30); s.pale = .65; s.horse((690, 1150), .34, legs='stand', tone=.2, seed=6); one(s, 'driver', (640, 1160), .34, False, ((40, -650), (130, -640)), ((112, -650), (160, -640)), seed=2364); s.horse((180, 1140), .32, legs='stand', tone=.08, seed=9); s.pale = .5; pl.camp(s, 1060, 40, 640, 5, 90, seed=6, smoke=0); s.pale = 1.; RIDGE(s, [1010, 1006, 1012, 1008, 1014, 1006, 1010], .07, 40, 5, 20); GR(s, 1392); foot_(s, (60, 720, 1590)); end(s, folder)
def gogunda_amber_truth_4(folder):
    """A storyteller of our time draws a small cart in the sand with a stick; two children lay pebbles round it for the riders."""
    s = Scene('gogunda_amber_truth_4', 2371); k = 1.12; at = (380, 1300); w = lambda x, y: (at[0] + x * k, at[1] + y * k)
    one(s, 'farmwife', at, k, False, ((-104, -330), (10, -250)), ((116, -230), (194, -200)), ('open', ('fist', lambda: pl.stick(s, w(172, -290), w(300, 72), 6, .4), 6)), (.0, .3), pose='sit', dress='sari', coat=.10, tilt=8, head=dict(age=1, tone=.02), seed=2372)
    for i, (x, y, fl, wh, dr) in enumerate(((1130, 1300, True, 'boy', 0), (1440, 1290, True, 'girl', 0))): one(s, wh, (x, y), .74, fl, ((-60, -340), (60, -240)), ((130, -340), (180, -200)), ('open', 'open'), (.2, .4), pose='kneel', lean=14, tilt=10, seed=2373 + i)
    P = s.P; P.b([(720, 1372), (980, 1366)], [2., 4.4, 2.], dry=.5, tone=.85); P.b([(980, 1366), (1090, 1350)], [3.6, 3., 1.4], dry=.5, tone=.85); P.b([(724, 1372), (716, 1340), (976, 1334), (984, 1364)], [2., 3.6, 3.6, 2.], dry=.5, tone=.85); a = np.linspace(0, 6.4, 24); [P.b(np.stack([x + 34 * np.cos(a), 1388 + 18 * np.sin(a)], 1), 3.4, dry=.5, tone=.85) for x in (790, 920)]; P.ink(); [s.part([(x - 13, y), (x, y - 12), (x + 14, y - 3), (x + 6, y + 8)], .4, 2.2, (), .3, 4) for x, y in ((660, 1400), (690, 1346), (1030, 1406), (1110, 1384), (860, 1420), (1150, 1410))]
    s.pale = .6; town(s, 80, 700, 1010, 80, 6, .06, 8, 1); pl.babul(s, 1500, 1040, 300); s.pale = .5; s.hill([(-60, 980), (200, 800), (420, 720), (640, 780), (880, 890), (1080, 790), (1320, 700), (1500, 750), (1720, 860), (1720, 980)], .12, 3., 34, 20, 9); s.pale = 1.; s.ground(1330, 40, 1600, 12, .3); foot_(s, (60, 1590)); end(s, folder, 520, 33)


# ---------------------------------------------------------------- Prince Murad before Ahmadnagar
def fort(s, x0, x1, y, h, n=4, tone=.24, seed=4, ditch=True, gate=None):
    """The round towers of Ahmadnagar behind their wide dry ditch, no guns seen."""
    if gate: pl.gate(s, gate, y, h * 1.12, 'maratha', open=0.)
    X = [x for x in np.linspace(x0, x1, n) if not gate or abs(x - gate) > h * .55]; [pl.bastion(s, x, y, h * 1.12, h * .32, None, tone, line=3., seed=seed + i) for i, x in enumerate(X)]
    if gate: pl.wall(s, (x0 - 60, y), (gate - h * .4, y), h * .8, h * .8, 8, tone * .8, 'leaf', h * .13, 2.8, seed); pl.wall(s, (gate + h * .4, y), (x1 + 60, y), h * .8, h * .8, 8, tone * .8, 'leaf', h * .13, 2.8, seed + 1)
    else: pl.wall(s, (x0 - 60, y), (x1 + 60, y), h * .8, h * .8, 8, tone * .8, 'leaf', h * .13, 2.8, seed)
def ditch(s, y0, y1, x0=20, x1=1620): s.part([(x0, y0, 1), (x1, y0, 1), (x1, y1, 1), (x0, y1, 1)], .22, 2.6, [([(x0 + (x1 - x0) * t, y0 + 4), (x0 + (x1 - x0) * t + 10, y1 - 6)], [.4, 1.6, .4]) for t in np.linspace(.05, .95, 12)], .3, 20)
def ahmednagar_murad_story_1(folder):
    """Prince Murad rides up with a letter in his hand, and before him the great gate of the fort is just being shut."""
    s = Scene('ahmednagar_murad_story_1', 2401); x, y, k = 560, 1384, .98; m = .755 * k; a = V3(x + 18 * k, y - 576 * k); c = a + V3(60, 505 - 700) * m
    s.rider(s.at(x - 460 * k, y - 960 * k, k), k, near=((-90, -610), (40, -690)), far=((112, -634), (194, -600)), hands=(('open', lambda: s.letter(tuple(c + (6, 6)), -.4, .9), 0), 'reins'), turns=(-.3, .2), **{**WHO['murad'], 'seed': 2402}); s.horse((x, y), k, legs='stand', tone=.08, seed=6, reins=tuple(a + V3(220, -98) * m))
    s.pale = .88; [horseman(s, 'mughal', (x, y), q, False, near=((-120, -622), (-20, -640)), hand='open', legs='stand', tone=t, hseed=8 + i, seed=2403 + i) for i, (x, y, q, t) in enumerate(((150, 1310, .62, .22), ))]; pl.banner(s, (60, 1120), (66, 480), 170, .14, .0, 1.); pl.banner(s, (250, 1120), (256, 540), 150, .10, .0, 1.)
    s.pale = .8; ditch(s, 1180, 1270, 780, 1640); fort(s, 820, 1640, 1180, 560, 3, gate=1230); s.pale = .5; s.army(1160, 20, 700, 10, 90, .2, flags=2, foot=0.); s.pale = 1.; RIDGE(s, [1080, 1076, 1082, 1078, 1084, 1076, 1080], .07, 30, 5, 20); GR(s, 1392); foot_(s, (60, 900, 1590)); end(s, folder, 420, 34)
def ahmednagar_murad_story_2(folder):
    """Three generals stand in the tent of Prince Murad with their backs to one another; the prince looks at a nearly empty grain sack."""
    s = Scene('ahmednagar_murad_story_2', 2411); at = (330, 1384); k = .98; one(s, 'murad', at, k, False, ((-104, -620), (-40, -520)), ((112, -620), (170, -520)), ('open', 'open'), tilt=20, seed=2412); s.part([(708, 1304), (726, 1318), (734, 1350), (728, 1384), (710, 1394), (694, 1380), (688, 1346), (694, 1316)], .7, 3., (), .1, 8); s.part([(690, 1296, 1), (712, 1294, 1), (704, 1318), (690, 1346), (694, 1382), (714, 1400, 1), (680, 1402, 1), (662, 1370), (662, 1330)], .04, 2.8, (), .2, 5); s.part([(676, 1398, 1), (560, 1402), (470, 1396), (452, 1370), (470, 1338), (530, 1322), (570, 1332), (610, 1306), (676, 1298, 1)], .12, 3.4, [([(500, 1350), (560, 1372), (620, 1366)], [.4, 2.2, .4]), ([(570, 1334), (600, 1350), (640, 1340)], [.4, 1.8, .4]), ([(520, 1384), (580, 1388), (650, 1380)], [.4, 1.6, .4])], .3, 20); [s.P.b([(738 + 13 * i, 1392 + 7 * (i % 3)), (746 + 13 * i, 1390 + 7 * (i % 3))], [2., 4., 1.], dry=0.) for i in range(9)]; s.P.ink()
    for i, (x, fl, wh, z) in enumerate(((880, True, 'shahbaz', {}), (1130, False, 'bairam', dict(coat=.2)), (1420, True, 'officer', dict(head=dict(age=1))))): s.pale = .96 - .04 * i; one(s, wh, (x, 1376), .90, fl, ((-110, -600), (56, -610)), ((112, -600), (-30, -640)), ('open', 'open'), (.1, .1), sword=False, **z, seed=2413 + i)
    s.pale = .7; m = (s.x > 560) & (s.x < 800) & (s.y > 480) & (s.y < 1050); within(s, m, lambda: (one(s, 'chandbibi', (680, 800), .10, True, seed=2417), fort(s, 560, 800, 1000, 220, 2))); s.pale = .85
    k0 = s.B.cover.copy(); s.B.cover[:] = np.maximum(s.B.cover, m.astype(np.float32)); pl.curtain(s, 500, 590, 420, 1180, 1); pl.curtain(s, 770, 860, 420, 1180, -1); s.part([(-20, 1250, 1), (-20, 330, 1), (1660, 330, 1), (1660, 1250, 1)], .16, 3.4, [([(x, 400), (x + 4, 1240)], [.8, 2., .6]) for x in (120, 320, 960, 1160, 1360, 1560)], .2, 60); pl.valance(s, -20, 1660, 330, 80, None, .08); s.B.cover[:] = np.where(m, k0, s.B.cover); s.pale = 1.; pl.carpet(s, 30, 1610, 1250, 1410, .03); end(s, folder)
def pick(s, a, z, k=1.): pl.stick(s, z, a, 7 * k, .4); x, y = a; s.part([(x - 90 * k, y + 26 * k, 1), (x - 40 * k, y - 4 * k), (x, y - 14 * k), (x + 40 * k, y - 4 * k), (x + 90 * k, y + 26 * k, 1), (x + 36 * k, y + 12 * k), (x, y + 6 * k), (x - 36 * k, y + 12 * k)], .65, 2.6, (), .3, 5)
def ahmednagar_murad_story_3(folder):
    """Prince Murad stands at the mouth of a tunnel with a miner and looks up at the wall as if he were measuring it; high on it stands a very small woman with a drawn sword."""
    s = Scene('ahmednagar_murad_story_3', 2421); one(s, 'murad', (620, 1384), 1.02, False, ((-104, -620), (-40, -520)), ((112, -640), (60, -700)), ('open', 'open'), tilt=-16, seed=2422); pick(s, (170, 640), (196, 1384)); one(s, 'bhil', (310, 1384), .96, False, ((-120, -640), (-128, -760)), ((104, -620), (140, -510)), ('fist', 'open'), (.1, .1), jewel=False, tilt=-6, head=dict(tone=.12), seed=2423)
    s.pale = .9; c = V3(1030, 1384); s.part([(900, 1390, 1), (890, 1220), (930, 1120), (1030, 1090), (1130, 1120), (1170, 1220), (1160, 1390, 1)], .85, 3., (), .1, 10); [pl.stick(s, (x, 1090), (x + 2, 1390), 15, .4, 3.) for x in (890, 1172)]; pl.stick(s, (850, 1088), (1210, 1080), 17, .4, 3.); s.hill([(740, 1400), (800, 1180), (900, 1040), (1050, 990), (1210, 1030), (1330, 1160), (1420, 1400)], .2, 3.6, 24, 6, 6)
    s.pale = .8; z = (1290, 384); one(s, 'chandbibi', z, .17, True, ((-104, -620), (-60, -500)), ((130, -700), (180, -820)), ('open', ('fist', lambda: s.P.b([(z[0] - 26, z[1] - 120), (z[0] - 50, z[1] - 190)], [3., 2., .6], dry=0.) or s.P.ink(), 0)), seed=2424); fort(s, 760, 1700, 1180, 740, 3); s.pale = 1.; GR(s, 1394); foot_(s, (60, 1500)); end(s, folder)
def tub(s, x, y, w, h):
    P = [(x - w, y - h, 1), (x + w, y - h, 1), (x + w * .86, y, 1), (x - w * .86, y, 1)]; s.part([(x + w * math.cos(a), y - h + w * .2 * math.sin(a)) for a in np.linspace(0, 6.2832, 13)[:-1]], .5, 3., [([(x - w * .5, y - h), (x, y - h + 6), (x + w * .5, y - h)], [.4, 1.6, .4])], .1, 10); s.part(P, .24, 3.4, [([(x + w * t, y - h + w * .18), (x + w * t * .88, y - 4)], [.6, 1.8, .6]) for t in (-.7, -.35, 0, .35, .7)], .3, 20); [s.P.b([(x - w * v, y - h * u), (x, y - h * u + 12), (x + w * v, y - h * u)], [2., 3.4, 2.], dry=.2) for v, u in ((.96, .66), (.9, .24))]; s.P.ink()
def ahmednagar_murad_truth_1(folder):
    """Two people of the fort empty a sack of powder into a tub of water by lamplight; a third keeps an ear to the ground."""
    s = Scene('ahmednagar_murad_truth_1', 2431); k = .98; a, b_ = (430, 1384), (1010, 1384)
    s.part([(560, 760, 1), (640, 720), (760, 730), (850, 790), (840, 880), (800, 930, 1), (770, 1010), (730, 1060, 1), (690, 1000), (680, 930, 1), (600, 900), (556, 830)], .16, 3.4, [([(600, 780), (680, 860), (720, 960)], [.5, 2.2, .4]), ([(800, 790), (770, 880), (740, 970)], [.5, 2.2, .4])], .3, 28); s.P.b([(728, 1050), (730, 1120), (724, 1180)], [9., 14., 6.], dry=.8, tone=.7); s.P.ink(); tub(s, 726, 1388, 170, 200)
    one(s, 'farmer', a, k, False, ((-20, -640), (150, -600)), ((130, -660), (196, -640)), ('open', 'open'), (.0, .0), lean=8, tilt=10, jewel=False, seed=2432); one(s, 'townwife', b_, .96, True, ((-20, -640), (150, -600)), ((130, -660), (196, -640)), ('open', 'open'), (.0, .0), lean=6, tilt=10, seed=2433)
    s.pale = .95; one(s, 'bhil', (1330, 1384), .92, False, ((100, -230), (190, -60)), ((170, -330), (260, -80)), ('open', 'open'), (.6, .5), pose='kneel', lean=44, tilt=24, jewel=False, seed=2434); s.pale = 1.; oillamp(s, (230, 1000), 1.1); s.pale = .9; stool(s, 230, 1390, 130, 370); pl.stones(s, pl.Face((0, 200), (1640, 200), (1640, 1250), (0, 1250)), 11, seed=6, keep=.5, lw=1.3); wall_ = np.clip(np.hypot(s.x - 250, s.y - 960) / 1200, 0, 1); s.B.ink((0, s.B.H, 0, s.B.W), np.clip((.16 + .5 * wall_) * (1 + .06 * s.N[1]) * (s.y < 1260), 0, 1).astype(np.float32), .8); s.glow(250, 960, 330, .5); s.pale = 1.; GR(s, 1394); end(s, folder)
def ahmednagar_murad_truth_2(folder):
    """At first light Prince Murad stands below the wall and lowers his field staff: the gap is closed again, and Sultana Chand Bibi stands on it."""
    s = Scene('ahmednagar_murad_truth_2', 2441); q = (330 + 168 * 1.02, 1384 - 480 * 1.02); one(s, 'murad', (330, 1384), 1.02, False, ((-104, -620), (-40, -520)), ((112, -620), (164, -490)), ('open', ('fist', lambda: pl.stick(s, (q[0] - 40, q[1] - 90), (q[0] + 90, q[1] + 230), 9, .5), 6)), (.1, .3), tilt=-14, seed=2442)
    z = (1120, 800); kk = .50; s.pale = .95
    def face(H, up, k, lw): s.part([up((8 + (p[0] - 680) * .168, -843 + (p[1] - 1120) * .168) + tuple(p[2:])) for p in ((640, 720), (780, 742), (905, 756, 1), (972, 830), (950, 940), (930, 1080), (820, 1190), (660, 1160), (610, 900))], .0, lw * .7, [([up((8 + (p[0] - 680) * .168, -843 + (p[1] - 1120) * .168)) for p in ((680, 780), (760, 960), (780, 1120))], [.4, 1.6, .3])], .16, 6 * k, 0, H)
    sw = V3(z[0] - 190 * kk, z[1] - 520 * kk); one(s, 'chandbibi', z, kk, True, ((-104, -620), (-60, -500)), ((120, -620), (190, -520)), ('open', ('fist', lambda: (s.part([(sw[0] - 5, sw[1] + 24, 1), (sw[0] + 5, sw[1] + 24, 1), (sw[0] + 4, sw[1] + 230), (sw[0], sw[1] + 262, 1), (sw[0] - 4, sw[1] + 230)], .1, 2., (), .2, 3), pl.stick(s, (sw[0] - 22, sw[1] + 22), (sw[0] + 22, sw[1] + 22), 4, .5)), 0)), front=face, seed=2443)
    s.pale = .8; [(pl.basket(s, x + 30, 800 - 440 * .40, 60, 50), one(s, 'farmer', (x, 806), .38, True, ((-20, -600), (60, -480)), ((112, -620), (140, -500)), jewel=False, seed=2444 + i)) for i, x in enumerate((1320, 1470))]
    s.pale = .9; g = np.random.default_rng(4); [pl.boulder(s, [(x - r, y, 1), (x - r * .9, y - r * .9), (x + r * .1, y - r * 1.1), (x + r, y - r * .8), (x + r, y, 1)], .12 + .16 * g.random(), 2.8, 2, 14) for y in np.arange(1180, 800, -62) for x, r in [(xx + g.uniform(-14, 14), 50 + g.uniform(-6, 8)) for xx in np.arange(960 + (1180 - y) * .1, 1570, 96)]]; s.part([(930, 1184, 1), (960, 812, 1), (1590, 806, 1), (1600, 1184, 1)], .46, 2.4, (), .16, 20)
    s.pale = .8; s.part([(1600, 1190, 1), (1580, 900), (1630, 640, 1), (1680, 600, 1), (1680, 1190, 1)], .24, 3.6, (), .3, 30); pl.bastion(s, 760, 1190, 660, 170, None, .24, line=3.4, seed=3); pl.wall(s, (880, 1190), (960, 1190), 560, 420, 9, .2, 'leaf', 50, 3., 4); s.pale = 1.; within(s, s.y < 1100, lambda: s.glow(1220, 760, 520, .42)); GR(s, 1394); foot_(s, (60, 700, 1590)); end(s, folder)
def ahmednagar_murad_truth_3(folder):
    """An envoy of Prince Murad and an old minister of the fort sit at a low table before the gate and share a thin meal while they talk."""
    s = Scene('ahmednagar_murad_truth_3', 2451); k = 1.10; y = 1210; bread(s, (760, y - 22), 60); [s.part([(x - r, y - 40, 1), (x + r, y - 40, 1), (x + r * .6, y - 6), (x - r * .6, y - 6)], .24, 2.6, (), .3, 7) for x, r in ((880, 38), (660, 32))]; s.part([(560, y, 1), (980, y, 1), (970, y + 30, 1), (570, y + 30, 1)], .3, 3.2, (), .3, 8); [s.part([(x - 12, y + 30, 1), (x + 12, y + 30, 1), (x + 16, 1370, 1), (x - 16, 1370, 1)], .4, 2.8, (), .3, 7) for x in (620, 920)]
    one(s, 'shahbaz', (360, 1370), k, False, ((-104, -240), (0, -190)), ((120, -280), (220, -300)), ('open', 'open'), (.0, -.1), pose='sit', sash=.0, head=dict(beard='short'), seed=2452); one(s, 'minister', (1210, 1370), k, True, ((-104, -240), (0, -190)), ((120, -270), (210, -260)), ('open', 'open'), (.0, -.1), pose='sit', seed=2453); pl.carpet(s, 100, 1500, 1350, 1420, .05)
    s.pale = .7; pl.gate(s, 800, 1130, 620, 'maratha', open=.5); [pl.bastion(s, x, 1130, 600, 150, None, .2, line=3., seed=i) for i, x in enumerate((180, 1470))]; pl.wall(s, (-20, 1130), (600, 1130), 440, 440, 8, .17, 'leaf', 60, 2.8, 4); pl.wall(s, (1000, 1130), (1660, 1130), 440, 440, 8, .17, 'leaf', 60, 2.8, 5); s.pale = 1.; end(s, folder)
def ahmednagar_murad_truth_4(folder):
    """Prince Murad sits before his tent and lets a family of the town take back their pots and cloth from a heap; the soldiers who took them look at the ground."""
    s = Scene('ahmednagar_murad_truth_4', 2461); one(s, 'murad', (330, 1206), 1.0, False, ((-104, -240), (0, -190)), ((124, -290), (230, -280)), ('open', 'open'), (.0, -.1), pose='sit', seed=2462); pl.seat(s, 330, 1330, 210, 124, back=False)
    [pl.pot(s, x, y, r, t) for x, y, r, t in ((720, 1390, 44, .3), (800, 1396, 36, .2), (880, 1392, 46, .4), (760, 1330, 34, .24), (836, 1324, 32, .36))]; bundle(s, 650, 1384, 60); k = .84; one(s, 'boy', (980, 1390), .48, True, ((-60, -620), (70, -560)), ((112, -620), (170, -560)), ('open', ('open', lambda: pl.pot(s, 980 - 200 * .48, 1390 - 540 * .48, 34), 0)), seed=2463); c = (1130 - 110 * k, 1384 - 520 * k); s.part([(c[0] - 70, c[1] - 16, 1), (c[0] + 60, c[1] - 20, 1), (c[0] + 66, c[1] + 30, 1), (c[0] - 64, c[1] + 36, 1)], .06, 3., [([(c[0] - 66, c[1] + 6), (c[0] + 62, c[1] + 2)], [.6, 1.8, .6])], .26, 10); one(s, 'townwife', (1130, 1384), k, True, ((-60, -600), (70, -510)), ((112, -620), (160, -520)), ('open', 'open'), (.0, .0), seed=2464); one(s, 'townsman', (1310, 1384), .92, True, ((-104, -620), (-60, -500)), ((104, -620), (20, -640)), ('open', 'open'), (.0, .0), tilt=6, seed=2465)
    s.pale = .85; [one(s, wh, (x, 1340), .80, True, ((-104, -620), (-60, -500)), ((104, -620), (110, -500)), ('open', 'open'), tilt=24, seed=2466 + i) for i, (x, wh) in enumerate(((1470, 'mughal'), (1590, 'mughal_mail')))]; s.pale = .75; pl.pavilion(s, 330, 1300, 400, 960); s.pale = .5; town(s, 800, 1640, 1050, 110, 8, .08, 6, 2); s.pale = 1.; RIDGE(s, [900, 880, 890, 870, 880, 860, 870], .07, 50, 5, 20); GR(s, 1396); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
