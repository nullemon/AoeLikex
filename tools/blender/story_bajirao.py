#!/usr/bin/env python3
"""Story drawings of Peshwa Bajirao: Palkhed 1728, Jaitpur 1729, Delhi 1737, Bhopal 1737-38.

    OVER=1.5 python3 tools/blender/story_bajirao.py <folder> <names…>

Peshwa Bajirao after what is told of the old painting of Pune: slim, moustache, white coat, small turban, long spear. The Nizam after the description of his portrait of about 1745."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3
from story_drawings import RIDGE, WHO, within, town, cart
from story_ancient import one, held, onelephant, turban, shawl, halls
from story_early import grainsack
from story_akbar import GR, foot_, end, bank, bundle, cityline, bread
from story_prithviraj import mounted, saddle, hillfort
from story_hammir import frame, far_, spearman, lowtable, torchhand, opening
from story_sanga import tentwall, cup, armed, drawn
import storyshivaji as sj


# ---------------------------------------------------------------- people
BF = dict(nose=.4, hook=.4, brow=.3, chin=.4, jaw=-.4, eye=.4, mature=-.2, skin=.1)
NF = dict(nose=.5, hook=.7, brow=.5, chin=.1, jaw=-.2, eye=-.2, mature=.9, skin=-.4)
WHO.update(
    bajirao=dict(coat=.02, skirt=.02, plain=True, sash=.5, belt=False, sword=True, head=dict(hat='maratha', moustache='up', saffron=.5, tone=0., face=dict(BF))),
    nizam=dict(coat=.10, skirt=.08, pattern=(44, .9), sash=.0, braids=False, head=dict(hat='mughal', moustache='down', beard='short', age=1, tone=.10, face=dict(NF))),
    rival=dict(coat=.12, skirt=.06, pattern=(40, 1.), sash=.0, braids=False, head=dict(hat='bare', moustache='thin', face=dict(nose=.0, hook=.0, brow=.2, chin=.3, jaw=.6, mature=-.6, skin=.2))),
    mrider=dict(dress='kilt', coat=.10, skirt=.06, plain=True, belt=True, sash=.0, head=dict(hat='maratha', moustache='down', tone=.12, face=dict(skin=.4))),
    mrider2=dict(dress='kilt', coat=.04, skirt=.04, plain=True, belt=True, sash=.0, head=dict(hat='maratha', moustache='up', tone=.03, face=dict(skin=.5))),
    deccan=dict(coat=.20, skirt=.12, belt=True, braids=False, sash=.0, head=dict(hat='mughal', moustache='down', beard='short', tone=.14, face=dict(skin=.2))),
    deccan2=dict(coat=.08, skirt=.06, plain=True, belt=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', tone=.04, face=dict(skin=.3))),
    chhatrasal=dict(coat=.02, skirt=.02, plain=True, sash=.4, braids=False, belt=True, head=dict(hat='mughal', moustache='down', beard='full', age=1, saffron=.4, tone=0., face=dict(nose=.6, hook=.6, brow=.6, chin=.4, jaw=.3, mature=1., skin=.1))),
    bangash=dict(coat=.24, mail=True, skirt=.10, boots=True, belt=True, braids=False, sash=.0, sword=True, head=dict(hat='wound', moustache='down', beard='full', age=1, tone=.05, face=dict(nose=.8, hook=.5, brow=.4, chin=.1, jaw=-1.2, mature=1., skin=-.3))),
    qaim=dict(coat=.26, mail=True, skirt=.12, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='helmet', moustache='down', beard='short', face=dict(nose=.5, jaw=.5, skin=-.2))),
    mastani=dict(dress='ghagra', coat=.10, skirt=.05, pattern=(44, .9), jewel=False, head=dict(hat='veil', moustache=None, tone=.04)),
    singer18=dict(dress='ghagra', coat=.24, skirt=.10, pattern=(44, .9), head=dict(hat='veil', moustache=None, tone=.10)),
    general1=dict(coat=.08, skirt=.05, pattern=(40, 1.), sash=.0, braids=False, head=dict(hat='mughal', moustache='down', tone=.04, face=dict(jaw=1.2, nose=-.1, mature=.4, skin=-.2))),
    general2=dict(coat=.24, skirt=.14, pattern=(48, 1.), sash=.0, braids=False, head=dict(hat='mughal', moustache='down', beard='short', tone=.16, face=dict(nose=.6, hook=.4, jaw=-.6, mature=.6, skin=.1))),
    general3=dict(coat=.14, skirt=.08, sash=.0, braids=False, head=dict(hat='wound', moustache='up', age=1, tone=.02, face=dict(nose=.3, hook=.0, jaw=.5, mature=.9, skin=-.1))),
    mirhasan=dict(coat=.24, mail=True, skirt=.06, pattern=(44, .9), belt=True, sash=.0, braids=False, sword=True, head=dict(hat='bare', moustache='up', face=dict(nose=.4, hook=.1, brow=.3, chin=.4, jaw=.2, mature=.0, skin=-.3))),
    seller=dict(dress='dhoti_long', coat=.0, skirt=.05, jewel=False, over=shawl(.12), head=dict(hat='maratha', moustache='down', tone=.05, face=dict(jaw=1.2, nose=-.2, skin=.4))),
    olddelhi=dict(coat=.12, skirt=.08, plain=True, sash=None, braids=False, head=dict(hat='mughal', moustache='down', beard='full', age=1, tone=.03, face=dict(nose=.7, hook=.4, jaw=-.9, mature=1., skin=.0))),
    cook=dict(coat=.03, skirt=.02, plain=True, sash=.0, braids=False, barearms=True, head=dict(hat='wound', moustache='down', tone=.02, face=dict(jaw=1.4, nose=-.3, thick=.9, mature=.2, skin=.4))),
    courier18=dict(dress='kilt', coat=.12, skirt=.06, plain=True, sash=.0, belt=True, head=dict(hat='maratha', moustache='thin', tone=.14, face=dict(jaw=-.6, mature=-.6, skin=.4))),
    rajput18=dict(coat=.12, skirt=.05, sash=.0, belt=True, sword=True, head=dict(hat='wound', moustache='up', tone=.10, face=dict(nose=.3, hook=.4, jaw=.6, mature=.3, skin=.2))),
    bundela=dict(coat=.04, skirt=.10, plain=True, sash=.0, belt=True, sword=True, head=dict(hat='mughal', moustache='thin', tone=.02, face=dict(nose=-.1, jaw=-.5, mature=-.7, skin=.4))),
    oldrider=dict(dress='kilt', coat=.10, skirt=.06, plain=True, sash=.0, head=dict(hat='bare', moustache='down', age=1, face=dict(nose=.4, hook=.4, jaw=.2, mature=1., skin=.5))))
def bajirao(s, at, k, flip=False, near=((-104, -620), (-40, -510)), far=((112, -620), (140, -500)), hands=('open', 'open'), turns=(.1, .1), **z): return one(s, 'bajirao', at, k, flip, near, far, hands, turns, **z)
def spear_(s, at, k, flip=False, p=(-176, -760), up_=1000, down=360, lean=.05):
    """The very long spear of a Maratha rider in the hand p."""
    h = V3(*saddle(at, k, flip)(*p)); d = -1 if flip else 1; m = .755 * k; return ('fist', lambda: s.spear(tuple(h + V3(d * lean * up_, -up_) * m), tuple(h + V3(-d * lean * down, down) * m), 4.4 * m, 90 * m), 5 * k)
def riders(s, L, seed, who=('mrider', 'mrider2')):
    """Maratha riders: (x, y, k, flip, legs)."""
    for i, (x, y, k, fl, legs) in enumerate(L): mounted(s, who[i % 2], (x, y), k, fl, near=((-150, -640), (-176, -760)), hands=(spear_(s, (x, y), k, fl), 'reins'), legs=legs, tone=(.06, .28, .14)[i % 3], hseed=6 + i, seed=seed + i)
def ring(s, c, r, w=4.):
    """A line drawn in the sand."""
    e = np.linspace(.2, 6.35, 60); s.P.b(np.stack([c[0] + r * np.cos(e), c[1] + r * .26 * np.sin(e)], 1), [w * .5, w, w * .8, w, w * .4], dry=.5, tone=.8 * s.pale); s.P.ink()
def brokenland(s, y=1130, h=300, x0=-40, x1=1680, seed=5, pale=.5):
    """Dry flat-topped hills with broken edges."""
    s.pale = pale; w = x1 - x0; s.hill([(x0, y), (x0 + w * .04, y - h * .5), (x0 + w * .09, y - h * .8), (x0 + w * .26, y - h * .84), (x0 + w * .32, y - h * .4), (x0 + w * .42, y - h * .26), (x0 + w * .52, y - h * .3), (x0 + w * .58, y - h * .8), (x0 + w * .63, y - h), (x0 + w * .84, y - h * .98), (x0 + w * .9, y - h * .5), (x1, y - h * .3), (x1, y)], .13, 3., 46, 0, seed); s.pale = 1.
def canvas(s, x0=-20, x1=1660): s.pale = .7; tentwall(s, x0, x1); s.pale = 1.
def delhiwall(s, y=1130, x0=700, x1=1660, h=150, gate=None):
    """The long wall of Delhi with a gate, flat roofs and slim turrets behind it."""
    if gate: pl.gate(s, gate, y, h * 1.9, 'rajput' if 0 else 'maratha', open=.0)
    [pl.bastion(s, x, y, h * 1.14, h * .30, None, .18, line=2.4, seed=int(x)) for x in np.linspace(x0 + h * .3, x1 - h * .3, 4)]; pl.wall(s, (x0, y), (x1, y), h * .84, h * .84, 6, .15, 'leaf', h * .15, 2.4, 4); town(s, x0 + h * .3, x1 - h * .3, y - h * .8, h * .7, 9, .08, 6, 2)


def rubble(s, x0, x1, y, seed=5):
    """Bricks and broken wall on the ground."""
    g = np.random.default_rng(seed); L = sorted(((g.uniform(x0, x1), y - g.uniform(0, 1) ** 2 * 110 * (1 - abs((i % 9) / 4 - 1) * .3)) for i in range(54)), key=lambda p: -p[1])
    for x, yy in L: w, h, a = g.uniform(26, 48), g.uniform(16, 26), g.uniform(-.4, .4); c, d = math.cos(a), math.sin(a); s.part([(x + u * w * c - v * h * d, yy + u * w * d * .6 + v * h * c, 1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float(g.uniform(.05, .34)), 2.6, (), .28, 6)


# ---------------------------------------------------------------- Palkhed
def palkhed_story_1(folder):
    """The Nizam sits in the best house of Pune and sets a turban with a jewel straight on the rival king's head."""
    s = Scene('palkhed_story_1', 6001); one(s, 'nizam', (470, 1340), 1.08, False, ((-30, -212), (110, -250)), ((228, -345), (330, -488)), ('open', 'open'), (-.1, .1), pose='sit', lean=5, seed=6002); one(s, 'rival', (925, 1340), 1.02, True, ((-104, -250), (0, -190)), ((112, -250), (170, -180)), pose='sit', head=dict(hat='mughal', tone=.02), seed=6003)
    pl.seat(s, 690, 1392, 1120, 60, back=False); s.pale = .7; pl.cannon(s, 1400, 1330, .62, True, .06); frame(s, 1400, 520, 1340, 300, 44); s.pale = .6; pl.arcade(s, (90, 660, 1220), 250, 30, 150, .1, 3., 'cusp', 7, 60); [pl.pillar(s, x, 250, 1310, 30, 'wada', .14) for x in (90, 660, 1220)]; s.pale = 1.; GR(s, 1400); end(s, folder)
def palkhed_story_2(folder):
    """Peshwa Bajirao pours a handful of grain into a rider's bag, and that is all the baggage."""
    s = Scene('palkhed_story_2', 6011); k = 1.04; bajirao(s, (460, 1384), k, far=((130, -640), (250, -600)), near=((-40, -600), (120, -560)), hands=('open', 'open'), turns=(.1, .5), tilt=16, seed=6012); c = (460 + 312 * k, 1384 - 520 * k); s.P.f([(c[0] - 6, c[1] - 58), (c[0], c[1] - 20)], 5.); [s.P.f([(c[0] - 8 + 5 * i, c[1] - 56 + 6 * (i % 3)), (c[0] - 7 + 5 * i, c[1] - 20)], 1.6) for i in range(4)]; s.P.ink()
    s.part([(c[0] - 64, c[1] - 16, 1), (c[0], c[1] - 4), (c[0] + 64, c[1] - 16, 1), (c[0] + 90, c[1] + 90), (c[0] + 62, c[1] + 166), (c[0] - 60, c[1] + 166), (c[0] - 90, c[1] + 90)], .14, 3.2, [([(c[0] - 40, c[1]), (c[0] - 56, c[1] + 80), (c[0] - 40, c[1] + 150)], [.5, 2., .4]), ([(c[0] + 40, c[1]), (c[0] + 56, c[1] + 80), (c[0] + 40, c[1] + 150)], [.5, 2., .4])], .28, 20); one(s, 'mrider', (1010, 1384), .98, True, ((-20, -600), (150, -520)), ((130, -600), (240, -540)), ('open', 'open'), (.2, .1), tilt=12, seed=6013)
    s.pale = .8; s.horse((1420, 1340), .62, True, legs='stand', tone=.1, seed=6, cloth=True); s.pale = .7; s.horse((1590, 1290), .50, True, legs='stand', tone=.3, seed=8, cloth=True); s.pale = 1.; brokenland(s, 1130, 200); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 340, 111)
def palkhed_story_3(folder):
    """Peshwa Bajirao rides over dry hills and looks back at one dust cloud; he is pleased with it."""
    s = Scene('palkhed_story_3', 6021); at = (980, 1384); k = 1.0; mounted(s, 'bajirao', at, k, False, near=((-150, -640), (-176, -760)), hands=(spear_(s, at, k, up_=720), 'reins'), legs='walk', tone=.04, hseed=6, look_back=True, head=dict(mouth=1.), seed=6022); s.pale = .8; riders(s, ((1480, 1290, .52, False, 'walk'),), 6023); s.pale = .7; [pl.puffs_(s, (x, 1130), h, w, i, .24) for i, (x, h, w) in enumerate(((180, 170, 200), (330, 120, 160)))]; brokenland(s, 1150, 260, pale=.5); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def palkhed_truth_1(folder):
    """The Nizam climbs from his elephant beside a great gun stuck in the sand, looks at the horizon and leaves it there."""
    s = Scene('palkhed_truth_1', 6031); one(s, 'nizam', (830, 1384), .96, False, ((-104, -620), (-60, -500)), ((112, -620), (170, -560)), belt=True, sword=True, seed=6032); s.pale = .95; pl.cannon(s, 1300, 1420, 1.15, False, .08); pl.heap(s, 1290, 1410, 330, 50, 16, .06); s.elephant((400, 1376), .64, True, legs='stand'); s.pale = .8; one(s, 'driver', (330 + 150, 1376 - 520), .30, False, ((100, -190), (170, -196)), None, ('fist', None), pose='sit', seed=6033) if 0 else None
    s.dust(1010, 1130, .3); brokenland(s, 1130, 200); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 360, 112)
def palkhed_truth_2(folder):
    """Soldiers of the Nizam sit round a dry well, and on every hill stands one Maratha rider."""
    s = Scene('palkhed_truth_2', 6041); one(s, 'deccan', (330, 1340), .92, False, ((-104, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', tilt=20, seed=6042); one(s, 'deccan2', (1250, 1344), .92, True, ((-104, -250), (0, -190)), ((128, -212), (215, -150)), ('open', 'open'), (.1, .1), pose='sit', tilt=22, seed=6043); pl.pot(s, 610, 1380, 50, .3); pl.well(s, 800, 1360, 180, frame=False); s.pale = .9; one(s, 'deccan2', (1000, 1240), .66, True, ((-60, -560), (60, -420)), ((112, -560), (150, -440)), lean=8, tilt=20, belt=False, seed=6044)
    s.pale = .75; riders(s, ((170, 916, .26, False, 'stand'), (1230, 880, .26, True, 'stand'), (770, 1036, .20, True, 'stand')), 6045); brokenland(s, 1150, 270, pale=.55); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def palkhed_truth_3(folder):
    """Peshwa Bajirao and the Nizam sit on one carpet, and a servant puts a jug of water between them."""
    s = Scene('palkhed_truth_3', 6051); bajirao(s, (330, 1350), 1.04, near=((-104, -250), (0, -190)), far=((112, -260), (170, -190)), pose='sit', sword=False, tilt=4, seed=6052); one(s, 'nizam', (1310, 1350), 1.04, True, ((-104, -250), (0, -190)), ((112, -260), (170, -190)), pose='sit', tilt=4, seed=6053); pl.pot(s, 820, 1376, 56, .24); s.pale = .95
    one(s, 'deccan2', (900, 1320), .86, True, ((-20, -360), (110, -170)), ((130, -360), (180, -200)), ('open', 'open'), (.5, .5), pose='kneel', lean=16, tilt=16, belt=False, seed=6054); s.pale = 1.; pl.carpet(s, 40, 1600, 1310, 1412, .06); s.pale = .75; pl.awning(s, 820, 1310, 1420, 1000); brokenland(s, 1130, 180); end(s, folder)
def palkhed_truth_4(folder):
    """A farmer's family comes back to its house and finds the door gone."""
    s = Scene('palkhed_truth_4', 6061); one(s, 'farmer', (300, 1384), .96, False, ((-104, -620), (-60, -500)), ((130, -620), (210, -540)), tilt=4, seed=6062); one(s, 'farmwife', (560, 1384), .88, False, ((-60, -600), (60, -640)), ((112, -620), (150, -530)), tilt=2, seed=6063); one(s, 'boy', (750, 1384), .50, False, dress='dhoti', skirt=.06, seed=6064); s.pale = .9; x, y, w, h = 1200, 1340, 660, 560
    s.part([(x - w * .1, y - h * .56, 1), (x + w * .1, y - h * .56, 1), (x + w * .1, y, 1), (x - w * .1, y, 1)], .84, 2.8, (), .1, 10); [s.part(pl.box(x + d * w * .1 - 8, y - h * .57, x + d * w * .1 + 8, y), .3, 2.4, (), .2, 4) for d in (-1, 1)]; [pl.stick(s, (x + 90 + 34 * i, y + 40), (x + 220 + 20 * i, y + 16 + 8 * i), 7, .4) for i in range(3)]; pl.thatch(s, x, y - h * .62, w, h * .40); s.part(pl.box(x - w * .42, y - h * .62, x + w * .42, y), .08, 3.2, [([(x - w * .36, y - 40), (x - w * .16, y - 44)], [.4, 1.3, .4])], .26, 40)
    s.pale = .5; s.army(1100, 60, 700, 8, 40, .4, flags=1, foot=0.); s.pale = 1.; brokenland(s, 1110, 140); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 380, 113)


# ---------------------------------------------------------------- Jaitpur
def jaitpur_story_1(folder):
    """Old Maharaja Chhatrasal writes a letter himself by lamplight; his sword lies beside the paper."""
    s = Scene('jaitpur_story_1', 6071); k = 1.12; at = (560, 1330); X = lambda a, b: (at[0] + a * k, at[1] + b * k); h = X(304, -222); s.P.b([(h[0] + 34, h[1] - 64), (h[0] + 8, h[1] + 2), (h[0] - 14, h[1] + 50)], [5., 3.6, 1.2], dry=0.); s.P.ink(); s.part([(*X(110, -170), 1), (*X(330, -176), 1), (*X(350, -146), 1), (*X(96, -140), 1)], .0, 3., [([X(120, -160 + 9 * j), X((300, 210)[j], -164 + 9 * j)], [.4, 1.6, .4]) for j in range(2)], .16, 8)
    one(s, 'chhatrasal', at, k, False, ((-90, -215), (50, -190)), ((160, -200), (270, -226)), ('open', 'fist'), (.1, .3), pose='sit', lean=5, tilt=16, belt=False, seed=6072); s.talwar(X(390, -190), .02, 290, 1.2); pl.lamp(s, 1480, 1390, 420); lowtable(s, 960, 1390, 740, 220); pl.seat(s, 480, 1398, 620, 60, back=False)
    s.pale = .8; opening(s, 1130, 900, 190, 420, 'cusp', lambda: ([pl.fire(s, (x, 890 - 8 * (i % 2)), .12) for i, x in enumerate(range(960, 1310, 56))], s.night(.6, 1000, None, 10))); s.pale = 1.; s.glow(1480, 960, 320, .7); s.pale = .6; s.P.b([(20, 1290), (1620, 1288)], [.6, 2.4, .6], dry=.3); s.P.ink(); s.pale = 1.; GR(s, 1402); end(s, folder)
def jaitpur_story_2(folder):
    """Peshwa Bajirao lets his food stand, a letter in his hand, and is already on his feet."""
    s = Scene('jaitpur_story_2', 6081); k = 1.06; at = (560, 1384); c = (at[0] + 296 * k, at[1] - 702 * k); bajirao(s, at, k, near=((-120, -620), (-110, -480)), far=((150, -630), (262, -690)), hands=('open', ('open', lambda: s.letter((c[0] + 10, c[1] - 4), -.2, 1.2), 0)), turns=(.1, .2), step=.8, seed=6082); bread(s, (290, 1340), 70); pl.pot(s, 420, 1360, 32, .3); s.part([(200, 1352, 1), (480, 1350, 1), (450, 1384), (230, 1386)], .2, 3., (), .24, 10)
    one(s, 'courier18', (1110, 1384), .98, True, ((-60, -340), (40, -250)), ((130, -340), (180, -220)), ('open', 'open'), (.1, .3), pose='kneel', lean=10, tilt=12, seed=6083); canvas(s); GR(s, 1398); end(s, folder)
def jaitpur_story_3(folder):
    """Peshwa Bajirao draws a ring in the sand and then a second one round it."""
    s = Scene('jaitpur_story_3', 6091); k = 1.06; at = (520, 1370); p = (270, -290); h = (at[0] + p[0] * k, at[1] + p[1] * k); s.P.b([(h[0] - 40, h[1] - 110), h, (h[0] + 104, h[1] + 276)], [5., 6., 3.], dry=.1); s.P.ink(); ring(s, (1020, 1352), 105, 5.); ring(s, (1020, 1352), 215, 5.); bajirao(s, at, k, near=((-60, -360), (100, -250)), far=((160, -400), p), hands=('open', 'fist'), turns=(.3, .6), pose='kneel', lean=14, tilt=20, sword=False, seed=6092)
    s.pale = .9; one(s, 'mrider', (1400, 1310), .80, True, tilt=18, seed=6093); one(s, 'mrider2', (1570, 1296), .77, True, tilt=18, seed=6094); s.pale = .6; hillfort(s, 640, 1200, 800, 100, 900, 4); s.pale = .5; s.hill([(440, 1140), (560, 900), (660, 800), (900, 790), (1190, 800), (1300, 920), (1420, 1140)], .14, 3., 26, 14, 5); s.pale = 1.; far_(s, [1090, 1080, 1094, 1076, 1090, 1080, 1094]); s.ground(1270, 60, 1580, 8, .3); foot_(s, (60, 1590)); end(s, folder, 380, 114)
def jaitpur_truth_1(folder):
    """Maharaja Chhatrasal and Peshwa Bajirao embrace; the old man is a hand taller."""
    s = Scene('jaitpur_truth_1', 6101); one(s, 'chhatrasal', (940, 1384), 1.14, True, ((-10, -640), (160, -640)), ((150, -680), (290, -690)), ('open', 'open'), (.0, .0), lean=4, tilt=14, shield=True, seed=6102); bajirao(s, (610, 1384), 1.02, near=((-30, -640), (130, -640)), far=((140, -650), (260, -660)), lean=4, tilt=-8, head=dict(mouth=1.), seed=6103)
    s.pale = .7; riders(s, ((170, 1210, .36, False, 'stand'), (320, 1180, .30, False, 'stand')), 6104); riders(s, ((1420, 1210, .36, True, 'stand'), (1290, 1180, .30, True, 'stand')), 6106, ('bundela', 'rajput18')); s.pale = .5; pl.forest(s, 1100, 40, 1610, 70, seed=6); s.pale = 1.; far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 340, 115)
def jaitpur_truth_2(folder):
    """Muhammad Khan Bangash looks over the wall for his son, whose riders turn away on the far hills."""
    s = Scene('jaitpur_truth_2', 6111); pl.wall(s, (-20, 1450), (860, 1450), 330, 330, 5, .2, 'round', 120, 4., 3, slits=False); one(s, 'bangash', (420, 1290), 1.06, False, ((-104, -620), (-60, -500)), ((130, -700), (90, -850)), seed=6112); s.pale = .65; mounted(s, 'qaim', (1190, 1090), .24, False, look_back=True, legs='walk', seed=6113); s.army(1070, 1290, 1600, 9, 60, .4, flags=1, foot=0.); s.pale = 1.; s.dust(1040, 1120, .2)
    s.pale = .5; s.hill([(860, 1200), (960, 1120), (1160, 1086), (1380, 1070), (1680, 1060), (1680, 1200)], .14, 3., 20, 10, 5); s.pale = 1.; far_(s, [1000, 990, 1004, 986, 980, 960, 950]); end(s, folder, 380, 116)
def jaitpur_truth_3(folder):
    """Muhammad Khan Bangash lays his hand on his heart before Maharaja Chhatrasal and gives his word."""
    s = Scene('jaitpur_truth_3', 6121); one(s, 'bangash', (450, 1384), 1.02, False, ((-110, -600), (30, -660)), ((112, -610), (150, -480)), ('open', 'open'), (-.2, .1), lean=7, tilt=10, sword=False, seed=6122); one(s, 'chhatrasal', (1010, 1384), 1.08, True, ((-104, -620), (-60, -500)), ((130, -640), (200, -590)), ('open', 'open'), (.1, .1), shield=True, tilt=4, seed=6123); s.pale = .8; one(s, 'bundela', (1400, 1350), .84, True, seed=6124)
    s.pale = .6; pl.path(s, [(800, 1060), (760, 1120), (820, 1210), (700, 1430)], 20, 240); hillfort(s, 1180, 1640, 1080, 120, 1400, 3); pl.forest(s, 1090, 40, 640, 60, seed=5); s.pale = 1.; far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def jaitpur_truth_4(folder):
    """Mastani rides beside Peshwa Bajirao through the rain, and a curtain in a window falls closed."""
    s = Scene('jaitpur_truth_4', 6131); pl.rain(s, 170, .18, 40, 1390, .45, 70); mounted(s, 'mastani', (420, 1384), .84, False, near=((-104, -620), (30, -600)), hands=('open', 'reins'), legs='walk', tone=.05, hseed=6, seed=6132); s.pale = .96; mounted(s, 'bajirao', (900, 1350), .82, False, near=((-108, -622), (0, -600)), hands=('open', 'reins'), legs='walk', tone=.3, hseed=8, seed=6133)
    s.pale = .75; x, y = 1400, 900; pl.curtain(s, x - 80, x + 84, y - 190, y - 6, 0, .3, tie=0) if 0 else s.part([(x - 70, y - 200, 1), (x + 74, y - 200, 1), (x + 76, y - 10), (x + 30, y - 4), (x - 20, y - 12), (x - 72, y - 4, 1)], .3, 2.8, [([(x - 50 + 30 * i, y - 196), (x - 54 + 32 * i, y - 14)], [.5, 2., .5]) for i in range(4)], .28, 14); s.part(pl.box(x - 78, y - 206, x + 82, y), .8, 2.6, (), .1, 10); s.part(pl.box(x - 104, y - 232, x + 108, y + 26), .1, 3., (), .24, 10); pl.wada(s, 1420, 1230, 560, 760, tone=.12) if 1 else None
    s.pale = .6; s.sky(300, .28, 5); s.sky(430, .2, 9); far_(s, [1060, 1050, 1064, 1046, 1060, 1050, 1064]); pl.splashes(s, 1396, 60, 1600); GR(s, 1396); end(s, folder)


# ---------------------------------------------------------------- Delhi
def delhi_story_1(folder):
    """Three generals lift their cups at a feast, and a singer stops, for she hears hooves."""
    s = Scene('delhi_story_1', 6141)
    for i, (w, x, k, fl) in enumerate((('general1', 230, .96, False), ('general2', 560, .90, False), ('general3', 1070, .94, True))): p = (190, -400); d = -1 if fl else 1; c = (x + d * 195 * k, 1340 - 474 * k); one(s, w, (x, 1340), k, fl, ((-104, -250), (0, -190)), ((150, -300), p), ('open', ('fist', lambda c=c: cup(s, c, 1.1), 5)), (.1, -.3), pose='sit', head=dict(mouth=1.), seed=6142 + i)
    one(s, 'singer18', (1400, 1384), .96, False, ((-104, -610), (-20, -560)), ((130, -690), (90, -840)), ('open', 'open'), (.1, .0), look_back=False, tilt=-4, seed=6146); pl.carpet(s, 40, 1220, 1310, 1412, .04); s.pale = .8; [pl.torch(s, x, 700, 130, 2.) for x in (420, 830, 1230)]; [pl.stick(s, (x, 720), (x, 1300), 7, .4) for x in (420, 830, 1230)]; s.pale = .7; pl.pavilion(s, 620, 1290, 600, 1000, flag=0, door=False) if 0 else None; s.pale = 1.; s.night(.50, 1130, None, 40, [(x, 560, 190) for x in (420, 830, 1230)]); GR(s, 1400); end(s, folder)
def delhi_story_2(folder):
    """Peshwa Bajirao stops his horse and looks at the walls of Delhi as at an old memory."""
    s = Scene('delhi_story_2', 6151); at = (500, 1384); k = 1.02; mounted(s, 'bajirao', at, k, False, near=((-150, -640), (-176, -760)), hands=(spear_(s, at, k, up_=640), 'reins'), legs='stand', tone=.04, hseed=6, tilt=-2, seed=6152); s.pale = .6; delhiwall(s, 1130, 830, 1660, 170, 1250); pl.water(s, 1140, 1200, 900, 1620, .12, 20); s.pale = 1.; far_(s, [1070, 1060, 1074, 1056, 1070, 1060, 1074]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 340, 117)
def delhi_story_3(folder):
    """Peshwa Bajirao pushes down the arm of a rider who holds a torch."""
    s = Scene('delhi_story_3', 6161); k = 1.02; a2 = (930, 1384); p = (240, -520); bajirao(s, (500, 1384), 1.06, near=((-104, -620), (-60, -500)), far=((85, -608), (198, -566)), turns=(.1, .1), step=.5, tilt=6, seed=6162); one(s, 'mrider', a2, k, True, ((-120, -620), (-110, -480)), ((122, -616), p), ('fist', torchhand(s, a2, k, True, p, 130)), (.1, .2), tilt=8, seed=6163)
    s.pale = .85; s.horse((1370, 1340), .62, True, legs='stand', tone=.1, seed=6, cloth=True); s.pale = .6; [pl.hut(s, x, 1140, 170, 150, things=False) for x in (110, 320, 640, 860)]; delhiwall(s, 1080, 60, 1620, 120); s.pale = 1.; s.night(.40, 1000, (1320, 230, 44), 34, [(760, 760, 220)]); GR(s, 1396); end(s, folder)
def delhi_truth_1(folder):
    """A sweet seller stands beside his overturned stall and holds his little daughter tight."""
    s = Scene('delhi_truth_1', 6171); one(s, 'girl', (640, 1384), .52, True, ((-104, -640), (-20, -600)), ((112, -640), (150, -700)), tilt=-10, seed=6172); one(s, 'seller', (470, 1384), 1.0, False, ((-40, -600), (120, -420)), ((160, -600), (200, -400)), ('open', 'open'), (.6, 1.0), tilt=20, seed=6173); s.pale = .95
    s.part([(890, 1110, 1), (930, 1090, 1), (1330, 1340, 1), (1300, 1384, 1)], .2, 3.4, [([(920, 1118), (1290, 1350)], [.4, 1.8, .4])], .26, 12); pl.stick(s, (930, 1130), (880, 1384), 10, .4); pl.stick(s, (1120, 1220), (1240, 1080), 9, .4); pl.stick(s, (1230, 1290), (1370, 1160), 9, .4); g = s.g; [s.part([(x - 15, y), (x, y - 15), (x + 15, y), (x, y + 13)], .04, 2.2, (), .3, 5, .3 if i % 3 == 0 else 0.) for i, (x, y) in enumerate((g.uniform(960, 1540), g.uniform(1376, 1420)) for _ in range(16))]; pl.basket(s, 1440, 1384, 70, 76)
    s.pale = .55; [pl.awning(s, x, 1160, 190, 170) for x in (980, 1230, 1480)]; [pl.stick(s, (x, 1150), (x + 4, 860), 4, .4) for x in (760, 1100, 1370)]; s.pale = 1.; far_(s, [1070, 1060, 1074, 1056, 1070, 1060, 1074]); GR(s, 1400); foot_(s, (60, 1590)); end(s, folder, 380, 118)
def delhi_truth_2(folder):
    """Mir Hasan Khan holds his feathered helmet and turns his horse round in a crowd of long spears."""
    s = Scene('delhi_truth_2', 6181); mounted(s, 'mirhasan', (780, 1384), .94, True, near=((-208, -856), (-84, -950)), hands=('open', 'reins'), legs='walk', tone=.05, hseed=6, head=dict(hat='helmet'), turns=(.3, .2), tilt=4, seed=6182); s.pale = .9; riders(s, ((250, 1330, .66, False, 'walk'), (1400, 1330, .66, True, 'walk')), 6183); s.pale = .8; riders(s, ((90, 1270, .52, False, 'stand'), (1200, 1250, .48, True, 'stand'), (1560, 1260, .50, True, 'stand')), 6185)
    s.pale = .55; delhiwall(s, 1110, 420, 1100, 150, 760); s.pale = 1.; s.dust(1090, 1240, .26); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def delhi_truth_3(folder):
    """Peshwa Bajirao rides off by night without a sound, the hooves wrapped in cloth."""
    s = Scene('delhi_truth_3', 6191); at = (900, 1384); k = .98; wraps(s, at, k); mounted(s, 'bajirao', at, k, False, near=((-108, -622), (0, -600)), hands=('open', 'reins'), legs='walk', tone=.05, hseed=6, seed=6192); s.pale = .85; a2 = (350, 1330); wraps(s, a2, .70); mounted(s, 'mrider', a2, .70, False, legs='walk', tone=.3, hseed=8, seed=6193)
    s.pale = .7; [s.part([(x - 5, 916), (x, 896, 1), (x + 5, 916), (x, 922)], 0, 1, (), 0, 0, .8, lines=False) for x in range(80, 760, 84)]; s.pale = .6; delhiwall(s, 1080, -20, 780, 160); s.pale = 1.; s.night(.54, 1110, (1380, 230, 46), 50, [(x, 910, 40) for x in range(80, 760, 84)]); far_(s, [1110, 1100, 1114, 1096, 1110, 1100, 1114]); GR(s, 1396); end(s, folder)
def wraps(s, at, k, flip=False):
    """Cloth tied about the hooves of a walking horse."""
    d = -1 if flip else 1
    for a, b_ in ((186, 940), (281, 943), (673, 946), (703, 812)): x, y = at[0] + d * (a - 460) * k, at[1] + (b_ - 960) * k; s.part([(x - 34 * k, y + 20 * k, 1), (x - 36 * k, y - 20 * k), (x - 22 * k, y - 54 * k, 1), (x + 24 * k, y - 54 * k, 1), (x + 40 * k, y - 14 * k), (x + 42 * k, y + 20 * k, 1)], .0, 2.6 * k ** .5, [([(x - 24 * k, y - 36 * k), (x + 28 * k, y - 34 * k)], 2.4), ([(x - 20 * k, y - 20 * k), (x - 24 * k, y + 14 * k)], [.4, 1.4, .3]), ([(x + 14 * k, y - 24 * k), (x + 22 * k, y + 14 * k)], [.4, 1.4, .3])], .24, 7 * k)
def delhi_truth_4(folder):
    """An old man of Delhi locks his door and then sees that the wall beside it is gone."""
    s = Scene('delhi_truth_4', 6201); one(s, 'olddelhi', (640, 1384), 1.02, True, ((-60, -620), (30, -560)), ((150, -640), (250, -620)), ('open', 'fist'), (.1, .0), look_back=True, tilt=6, seed=6202); s.pale = .95; pl.door(s, 270, 1384, 250, 760, open=False) if 0 else s.part(pl.box(150, 640, 390, 1384), .3, 3.4, [([(270, 650), (270, 1376)], 2.2)] + [([(160, y), (380, y)], 1.6) for y in (760, 1000, 1240)], .28, 20); s.part([(366, 760, 1), (386, 760, 1), (386, 800, 1), (366, 800, 1)], .7, 2., (), .1, 3)
    s.part([(60, 480, 1), (470, 480, 1), (474, 610), (440, 680), (470, 780), (440, 900), (476, 1040), (450, 1200), (480, 1390, 1), (390, 1390, 1), (390, 640, 1), (150, 640, 1), (150, 1390, 1), (60, 1390, 1)], .12, 3.6, (), .26, 30, deco=None); rubble(s, 860, 1620, 1400); s.pale = .5; town(s, 860, 1640, 1180, 260, 6, .1, 5, 3); pl.path(s, [(1180, 1180), (1200, 1240), (1160, 1320)], 60, 160); s.pale = 1.; GR(s, 1400); end(s, folder, 380, 119)


# ---------------------------------------------------------------- Bhopal
def bhopal_story_1(folder):
    """The old Nizam strokes the barrel of a great cannon and has a second rope tied round it."""
    s = Scene('bhopal_story_1', 6211); one(s, 'nizam', (430, 1384), 1.02, False, ((-104, -620), (-50, -500)), ((200, -628), (285, -512)), ('open', 'open'), (.1, .1), lean=8, tilt=16, head=dict(beard='full'), belt=True, seed=6212); one(s, 'deccan2', (1300, 1384), .92, True, ((70, -625), (160, -530)), ((245, -600), (232, -480)), ('fist', 'fist'), (.1, .1), lean=20, tilt=14, seed=6213)
    [pl.rope(s, sp(q, 12), 5.) for q in ([(1136, 904), (1140, 1010), (1130, 1114)], [(1070, 948), (1092, 1030), (1100, 1114)])]; pl.cannon(s, 830, 1396, 2.8, False, .04); s.pale = .7; [pl.cannon(s, x, 1160 + 4 * i, .34 - .02 * i, False, .06) for i, x in enumerate((1300, 1430, 1560))]; [pl.cannon(s, x, 1150, .26, False, .06) for x in (80, 200)]; s.pale = 1.; far_(s, [1060, 1050, 1064, 1046, 1060, 1050, 1064]); GR(s, 1400); foot_(s, (60, 1590)); end(s, folder, 360, 120)
def bhopal_story_2(folder):
    """Peshwa Bajirao rests in the grass under a tree with a stalk in his mouth, and a rider points at the town."""
    s = Scene('bhopal_story_2', 6221); k = 1.02; at = (460, 1370); f = V3(at[0] + (8 + 190 * .168 / .168 * 0) * k + 40, at[1] - 470 * k); s.P.b([(f[0] + 6, f[1] - 14), (f[0] + 60, f[1] - 44), (f[0] + 108, f[1] - 40)], [1.4, 2.2, .5], dry=0.); s.P.ink(); bajirao(s, at, k, near=((-120, -260), (-100, -110)), far=((140, -270), (170, -190)), pose='sit', lean=-9, tilt=-8, sword=False, head=dict(face=dict(BF, mature=.4)), seed=6222)
    one(s, 'mrider', (960, 1384), .96, False, ((-104, -620), (-60, -500)), ((140, -700), (270, -720)), ('open', 'point'), (.1, .0), seed=6223); s.pale = .9; pl.mango(s, 210, 1370, 1080); s.pale = .6; pl.water(s, 1130, 1210, 860, 1620, .16, 26); delhiwall(s, 1120, 1080, 1640, 90, 1360); s.pale = 1.; far_(s, [1060, 1050, 1064, 1046, 1040, 1030, 1044]); GR(s, 1398); foot_(s, (60, 700, 1590)); end(s, folder)
def bhopal_story_3(folder):
    """Peshwa Bajirao turns a grain cart round by the bridle of its oxen, gently."""
    s = Scene('bhopal_story_3', 6231); bajirao(s, (330, 1384), 1.0, near=((-104, -620), (-40, -510)), far=((140, -560), (250, -460)), turns=(.1, .1), tilt=10, head=dict(face=dict(BF, mature=.4)), seed=6232); cart(s, 1230, 1370, .80, True, 9, 2, 5); s.pale = .9; one(s, 'farmer', (1500, 1350), .80, True, tilt=8, head=dict(age=1), seed=6233)
    s.pale = .32; one(s, 'bajirao', (820, 640), .46, False, head=dict(tone=.1, saffron=0., face=dict(BF, jaw=.4, nose=.0)), sash=.0, seed=6234); pl.water(s, 660, 700, 560, 1240, .12, 12); s.pale = 1.; far_(s, [1060, 1050, 1064, 1046, 1060, 1050, 1064]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def bhopal_truth_1(folder):
    """The Nizam's cook shows him an empty sack, and the Nizam holds up one finger: not a word outside."""
    s = Scene('bhopal_truth_1', 6241); k = 1.0; at = (1010, 1384); c = (at[0] - 200 * k, at[1] - 580 * k); one(s, 'cook', at, k, True, ((-20, -620), (150, -590)), ((140, -620), (250, -600)), ('fist', 'fist'), (.0, .0), tilt=10, seed=6242); s.part([(c[0] - 70, c[1], 1), (c[0], c[1] + 16), (c[0] + 70, c[1] - 4, 1), (c[0] + 92, c[1] + 150), (c[0] + 74, c[1] + 290, 1), (c[0], c[1] + 276), (c[0] - 76, c[1] + 296, 1), (c[0] - 92, c[1] + 150)], .10, 3.2, [([(c[0] - 34, c[1] + 16), (c[0] - 46, c[1] + 150), (c[0] - 34, c[1] + 270)], [.5, 2.2, .4]), ([(c[0] + 34, c[1] + 16), (c[0] + 46, c[1] + 150), (c[0] + 34, c[1] + 270)], [.5, 2.2, .4])], .28, 22)
    one(s, 'nizam', (430, 1384), 1.06, False, ((-104, -620), (-40, -510)), ((140, -660), (170, -830)), ('open', 'point'), (.1, .0), head=dict(beard='full'), tilt=4, seed=6243); s.pale = .7; pl.cannon(s, 1440, 1250, .5, False, .06); pl.cannon(s, 1290, 1210, .4, False, .06); s.pale = .7; pl.pavilion(s, 180, 1290, 420, 760, flag=0); s.pale = 1.; far_(s, [1090, 1080, 1094, 1076, 1090, 1080, 1094]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 300, 121)
def bhopal_truth_2(folder):
    """A small army creeps along between its own cannon, and Maratha riders keep step with it on every side."""
    s = Scene('bhopal_truth_2', 6251); riders(s, ((230, 1396, .46, False, 'walk'), (820, 1410, .46, False, 'walk'), (1400, 1396, .46, False, 'walk')), 6252); s.pale = .8; [pl.cannon(s, x, y, .50, False, .06) for x, y in ((250, 1100), (560, 1110), (1060, 1110), (1390, 1100))]; [one(s, ('deccan', 'deccan2')[i % 2], (x, 1080), .28, False, step=1., seed=6256 + i) for i, x in enumerate((330, 400, 470, 650, 1160, 1230, 1300, 1480))]; s.elephant((840, 1090), .26, False, legs='walk'); s.pale = .6; riders(s, ((170, 830, .15, False, 'walk'), (500, 816, .15, False, 'walk'), (840, 810, .15, False, 'walk'), (1180, 816, .15, False, 'walk'), (1500, 830, .15, False, 'walk')), 6270)
    s.pale = 1.; s.ground(1120, 60, 1580, 10, .3); s.ground(840, 60, 1580, 8, .24); far_(s, [760, 752, 764, 748, 760, 752, 764]); GR(s, 1402); foot_(s, (60, 1590)); end(s, folder, 420, 122)
def bhopal_truth_3(folder):
    """A Rajput and a Bundela of the Nizam's army warm their hands at the same fire."""
    s = Scene('bhopal_truth_3', 6261); one(s, 'rajput18', (430, 1350), 1.04, False, ((-60, -290), (110, -270)), ((130, -290), (230, -270)), ('open', 'open'), (.0, .0), pose='sit', sword=False, tilt=6, seed=6262); one(s, 'bundela', (1190, 1350), 1.0, True, ((-60, -290), (110, -270)), ((130, -290), (230, -270)), ('open', 'open'), (.0, .0), pose='sit', sword=False, tilt=6, seed=6263); pl.fire(s, (800, 1394), 1.0)
    s.pale = .7; pl.water(s, 1130, 1230, 40, 1610, .2, 44); s.pale = 1.; s.night(.50, 1090, (1240, 260, 46), 40, [(800, 1230, 300)]); far_(s, [1100, 1090, 1104, 1086, 1100, 1090, 1104]); GR(s, 1400); end(s, folder)
def bhopal_truth_4(folder):
    """Peshwa Bajirao's horse stands saddled by the river Narmada, and an old rider holds its bridle and looks at the water."""
    s = Scene('bhopal_truth_4', 6271); one(s, 'oldrider', (1070, 1384), 1.0, False, ((-150, -610), (-216, -560)), ((112, -620), (140, -500)), (('fist', lambda: pl.rope(s, [(752, 806), (786, 838), (827, 844), (846, 900), (836, 980)], 4.5), 5), 'open'), (.1, .1), tilt=10, seed=6272); s.horse((380, 1380), .92, False, legs='stand', tone=.04, seed=6, cloth=True); s.pale = .7; pl.water(s, 1130, 1290, 20, 1620, .18, 60); s.pale = .5; pl.forest(s, 1110, 40, 900, 70, seed=5); s.hill([(800, 1110), (980, 980), (1180, 930), (1400, 960), (1660, 900), (1660, 1110)], .12, 3., 26, 10, 5); s.pale = 1.
    within(s, s.y < 1100, lambda: s.glow(1180, 1000, 360, .5)); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
