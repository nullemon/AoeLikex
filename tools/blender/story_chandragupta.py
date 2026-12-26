#!/usr/bin/env python3
"""Story drawings of Samrat Chandragupta Maurya: The Hot Dish, Pataliputra, Seleucus at the Indus (322 to 303 BCE).

    OVER=1.5 python3 tools/blender/story_chandragupta.py <folder> <names…>

No likeness of him is known: the dress follows the figures of the 2nd and 1st centuries BCE (turban with a knot, heavy earrings, folded cloth), the face is a guess.
Pataliputra had a wall and towers of wood, as Megasthenes tells. Seleucus after his coins: broad, clean shaven, a band in the hair."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3
from story_drawings import WHO, within, town, cart
from story_ancient import one, turban, topknot, waves, curls, helmet, earring, shawl, linen, cloak, longsword, bow, longshield, pike, onelephant
from story_early import astride, smallelephant, oillamp, soldiers
from story_akbar import GR, foot_, end, bank
from story_hammir import far_, lowtable, opening


# ---------------------------------------------------------------- people
def onelock(s, H, tone, saffron, lw, b, f):
    """A shaved head with one lock of hair at the back of the crown."""
    s.part([(560, 372), (500, 380), (450, 440), (430, 540), (452, 640), (436, 700), (470, 660), (490, 560), (508, 470), (580, 410)], .5, 2.2 * lw, [([(556, 392), (490, 430), (462, 560)], [.4, 1.8, .4])], .3, 10, 0, H)
    s.part([(560, 830), (512, 700), (496, 560), (530, 430), (620, 346), (744, 330), (838, 392), (868, 500), (760, 540), (640, 640), (596, 760)], .13, .1, (), .34, 60, 0, H, lines=False)
    b([(560, 830), (512, 700), (496, 560), (530, 430), (620, 346), (744, 330), (838, 392), (868, 500)], [1.6, 3.2, 3.6, 2.6, 2., 1.4, 1.2, .8], dry=.2); f([(596, 700), (560, 640), (560, 560)], [.3, 1., .3]); f([(640, 400), (700, 384), (760, 392)], [.3, .9, .3]); H.ink()
def headband(s, H, tone, saffron, lw, b, f):
    """The white band of a Greek king over his hair."""
    s.part([(560, 640, 1), (690, 560), (860, 486, 1), (872, 520, 1), (706, 600), (572, 680, 1)], 0., 2.2 * lw, (), .14, 8, 0, H); s.part([(560, 640), (500, 700), (470, 800), (500, 812), (530, 730), (576, 680)], 0., 2. * lw, [([(556, 660), (512, 730), (488, 800)], [.4, 1.2, .3])], .16, 8, 0, H); waves(s, H, tone, saffron, lw, b, f)
CF = dict(nose=.2, hook=-.3, brow=.1, chin=.5, jaw=.2, lip=.4, eye=.5, mature=-.7, skin=.3)
WHO.update(
    cg=dict(dress='dhoti_long', skirt=.04, jewel=False, sword=longsword, over=shawl(.05), step=.35, head=dict(hat=turban(), moustache='thin', saffron=.5, face=dict(CF))),
    cgking=dict(dress='dhoti_long', skirt=.05, jewel=True, sword=longsword, over=shawl(.05, .5), step=.35, head=dict(hat=turban(1.15), moustache='down', saffron=.5, face=dict(CF, jaw=.8, mature=.2, eye=.2))),
    chanakya=dict(dress='dhoti_long', skirt=.02, jewel=False, over=shawl(.0), head=dict(hat=onelock, moustache=None, face=dict(nose=.7, hook=.5, brow=.6, chin=.3, jaw=-.9, lip=-.5, mature=.7, skin=.0))),
    forest=dict(dress='dhoti', skirt=.14, jewel=False, head=dict(hat=topknot, moustache='thin', face=dict(nose=-.4, hook=-.4, jaw=.2, mature=-.2, skin=.9))),
    forest2=dict(dress='dhoti', skirt=.10, jewel=False, head=dict(hat=topknot, moustache='down', beard='short', face=dict(nose=.1, hook=.0, jaw=-.4, mature=.3, skin=.8))),
    veteran=dict(dress='dhoti', skirt=.05, jewel=False, over=None, head=dict(hat=turban(.0, False), moustache='down', beard='short', age=1, tone=.10, face=dict(nose=.5, hook=.4, mature=1., skin=.4))),
    nanda=dict(dress='dhoti', skirt=.05, jewel=False, head=dict(hat=turban(.7, False), moustache='down', tone=.16, face=dict(skin=.5))),
    grandam=dict(dress='sari', coat=.10, skirt=.03, jewel=False, head=dict(hat='veil', moustache=None, tone=.02, age=1, face=dict(nose=.4, hook=.3, chin=.3, jaw=-.5, mature=1., skin=.3))),
    mother=dict(dress='sari', coat=.20, skirt=.08, pattern=(48, .7), head=dict(hat='veil', moustache=None, tone=.08, face=dict(nose=.0, chin=.1, mature=-.2, skin=.3))),
    kid=dict(dress='dhoti', skirt=.06, jewel=False, big=.215, head=dict(hat='child', moustache=None, face=dict(skin=.4))), kidgirl=dict(dress='ghagra', coat=.16, skirt=.06, big=.215, jewel=False, head=dict(hat='child', moustache=None)),
    oldpeasant=dict(dress='dhoti', skirt=.03, jewel=False, over=shawl(.06), head=dict(hat='wound', moustache='down', beard='short', age=1, tone=.03, face=dict(nose=.2, mature=1., skin=.5))),
    bhaddasala=dict(dress='dhoti_long', skirt=.12, jewel=True, over=shawl(.18), sword=longsword, head=dict(hat=turban(.9), moustache='up', tone=.26, face=dict(nose=.2, hook=.1, brow=.6, chin=-.2, jaw=1., eye=-.3, mature=.6, skin=.4))),
    dhana=dict(dress='dhoti_long', skirt=.08, jewel=True, beads=True, over=shawl(.12), step=1., head=dict(hat=topknot, moustache='down', face=dict(nose=.4, hook=.5, brow=.1, chin=-.4, jaw=.9, eye=.0, mature=.9, skin=.1))),
    actor=dict(dress='dhoti_long', skirt=.10, jewel=True, over=shawl(.20), head=dict(hat=curls(), moustache='up', tone=.10, face=dict(nose=.0, brow=.7, chin=.1, jaw=-.2, eye=.8, mature=-.5, skin=.2))),
    listener=dict(dress='dhoti', skirt=.05, jewel=False, over=shawl(.08), head=dict(hat=curls(), moustache=None, tone=.0, face=dict(skin=.4))),
    seleucus=dict(dress='kilt', coat=.04, skirt=.05, plain=True, barelegs=True, boots=True, hem=None, over=linen(.12, muscle=True), behind=cloak(.30), jewel=False, barearms=True, sash=None, head=dict(hat=headband, moustache=None, face=dict(nose=.3, hook=.3, brow=.7, chin=.8, jaw=1., lip=-.3, mature=.7, skin=-.8))),
    megasthenes=dict(dress='dhoti_long', skirt=.02, jewel=False, over=shawl(.10), head=dict(hat=waves, moustache='down', beard='short', face=dict(nose=.5, hook=-.6, brow=.0, chin=.1, jaw=-.5, eye=.4, mature=.3, skin=-.8))))


def W(at, k, flip, p): return (at[0] + (-1 if flip else 1) * p[0] * k, at[1] + p[1] * k)
def bowhand(s, at, k, flip, p, h=900, lean=0.): return ('fist', lambda: bow(s, W(at, k, flip, p), h * k, flip, k, lean), 7 * k)
def staff(s, at, k, flip, p, up_=360): x, y = W(at, k, flip, p); return ('fist', lambda: pl.stick(s, (x - 6 * k, y - up_ * k), (x - 10 * k, at[1] + 4), 8 * k, .3), 7 * k)


# ---------------------------------------------------------------- the city of wood
def logs(s, x0, x1, y, h, w=16, line=2.4, tone=.16):
    """A wall of tree trunks set side by side, pointed at the top, held by two beams."""
    n = max(3, int((x1 - x0) / w)); w = (x1 - x0) / n; g = np.random.default_rng(int(x0) % 97 + 3); top = [(x0, y - h + w * .9, 1)]
    for i in range(n): a = x0 + i * w; e = g.uniform(-.2, .2) * w; top += [(a + w * .5, y - h - w * .5 + e, 1), (a + w, y - h + w * .9, 1)]
    for v in (.24, .74): s.part(pl.box(x0, y - h * v - w * .34, x1, y - h * v + w * .34), tone * 1.4, line * .8, (), .2, 5)
    s.part([*top, (x1, y, 1), (x0, y, 1)], tone, line, [([(x0 + i * w, y - h + w), (x0 + i * w + g.uniform(-1, 1), y - h * .4), (x0 + i * w, y - 4)], [.6, 1.5, .7]) for i in range(1, n)], .24, w)
def watch(s, x, y, w, h, line=2.6, tone=.16, roof=True):
    """A tower of beams with an open floor for archers under a roof of reed."""
    if roof: pl.thatch(s, x, y - h * 1.28, w * 1.3, h * .18, line=line * .9)
    for d in (-1, 1): s.part(pl.box(x + d * w * .46 - w * .05, y - h * 1.28, x + d * w * .46 + w * .05, y - h), tone * 2, line * .8, (), .2, 4)
    s.part(pl.box(x - w * .62, y - h * 1.09, x + w * .62, y - h), tone * 1.3, line, [([(x - w * .62 + w * 1.24 * t, y - h * 1.09), (x - w * .62 + w * 1.24 * t, y - h)], 1.2) for t in (.2, .4, .6, .8)], .2, 6)
    s.part([(x - w * .5, y - h, 1), (x + w * .5, y - h, 1), (x + w * .58, y, 1), (x - w * .58, y, 1)], tone, line, [([(x - w * .5, y - h * v), (x + w * .5, y - h * v + 2)], [.6, 1.4, .6]) for v in np.linspace(.1, .9, 8)], .3, w * .3)
def woodcity(s, x0, x1, y, h, gate=None, n=5, roofs=True, w=15):
    """The wall of Pataliputra with its towers; gate: x of the open gate."""
    X = np.linspace(x0, x1, n)
    if gate is not None:
        s.part(pl.box(gate - h * .34, y - h * .84, gate + h * .34, y), .85, 2.6, (), .2, 10); [watch(s, gate + d * h * .62, y, h * .46, h * 1.25) for d in (-1, 1)]; s.part(pl.box(gate - h * .4, y - h * 1.02, gate + h * .4, y - h * .82), .24, 2.6, (), .2, 6)
    for x in X:
        if gate is None or abs(x - gate) > h * 1.2: watch(s, x, y, h * .42, h * 1.12)
    logs(s, x0, x1, y, h, w)
    if roofs: a = s.pale; s.pale = a * .7; town(s, x0 + 20, x1 - 20, y - h * .8, h * .8, max(4, int((x1 - x0) / 90)), .09, 6, 2); s.pale = a
def woodhall(s, xs, y0=190, y1=1300, w=46, tone=.14):
    """The hall of the Nandas: round polished pillars of wood in rings of metal."""
    for x in xs:
        s.part([(x - w * 1.7, y0, 1), (x + w * 1.7, y0, 1), (x + w * .9, y0 + 74, 1), (x - w * .9, y0 + 74, 1)], tone * 1.4, 3.2, (), .26, 12); [s.part(pl.box(x - w * .62, y, x + w * .62, y + 34), .0, 2.6, (), .26, 10, deco=lambda y=y: band(s.P, [(x - w * .5, y + 17), (x + w * .5, y + 17)], 11, 20, m='stud')) for y in (y0 + 150, y0 + (y1 - y0) * .62)]
        s.part([(x - w * .5, y0 + 74, 1), (x + w * .5, y0 + 74, 1), (x + w * .58, y1, 1), (x - w * .58, y1, 1)], tone, 3.2, [([(x - w * .2, y0 + 220), (x - w * .22, y1 - 60)], [.3, 1.4, .3]), ([(x + w * .14, y0 + 300), (x + w * .16, y1 - 200)], [.3, 1.1, .3])], .32, w * .5); s.part(pl.box(x - w, y1, x + w, y1 + 44), tone * 1.6, 3., (), .26, 12)
    s.part(pl.box(20, y0 - 50, 1620, y0), tone, 3.2, [([(60 + 160 * i, y0 - 26), (180 + 160 * i, y0 - 24)], [.3, 1.2, .3]) for i in range(10)], .2, 14)
def pikes(s, x0, x1, y, n, k=.42, seed=5):
    """Greek soldiers in a row, pikes upright."""
    for i, x in enumerate(np.linspace(x0, x1, n)): pike(s, (x + 58 * k, y - 1560 * k), (x + 62 * k, y), k); one(s, 'greek', (x, y), k, False, ((-104, -620), (-60, -500)), ((110, -640), (150, -640)), ('open', 'open'), seed=seed + i)
def dish(s, x, y, r):
    """A flat dish of rice that steams."""
    for i in (-1, 0, 1): s.P.b(sp([(x + i * r * .4, y - r * .7), (x + i * r * .4 + 14, y - r * 1.1), (x + i * r * .4 - 8, y - r * 1.5), (x + i * r * .4 + 6, y - r * 1.9)], 20), [.6, 3., 2.4, .4], tone=.3, dry=.6)
    s.P.ink(); s.part([(x - r * .72, y - r * .34, 1), (x - r * .4, y - r * .58), (x, y - r * .68), (x + r * .4, y - r * .58), (x + r * .72, y - r * .34, 1), (x, y - r * .26)], .0, 2.6, [([(x + a * r, y - (.42 + .1 * (i % 2)) * r), (x + a * r + 10, y - (.44 + .1 * (i % 2)) * r)], 1.4) for i, a in enumerate(np.linspace(-.5, .5, 9))], .2, 14)
    s.part([(x - r, y - r * .36, 1), (x, y - r * .22), (x + r, y - r * .36, 1), (x + r * .6, y), (x - r * .6, y)], .34, 3., (), .3, 14)
def village(s, x0, y, k, n=3, seed=3): [pl.hut(s, x0 + i * 300 * k, y - 10 * (i % 2), 250 * k, 200 * k, 'thatch', .10, 2.6 * k ** .3, seed + i, False) for i in range(n)]


# ---------------------------------------------------------------- The Hot Dish
def hotdish_story_1(folder):
    """Chanakya, with his staff, points far ahead; young Chandragupta beside him follows the finger."""
    s = Scene('hotdish_story_1', 8011); at = (900, 1384); n = ((-124, -620), (-150, -740)); one(s, 'chanakya', at, .98, False, n, ((140, -730), (300, -780)), (staff(s, at, .98, False, n[1]), 'point'), (.0, -.05), tilt=-4, step=.4, seed=8012)
    a = (440, 1384); f = ((-128, -600), (-150, -520)); one(s, 'cg', a, 1.04, False, f, ((112, -620), (150, -500)), (bowhand(s, a, 1.04, False, f[1]), 'open'), (.0, .1), tilt=-8, seed=8013)
    pl.path(s, [(1560, 960), (1400, 1010), (1430, 1100), (1240, 1220), (1300, 1420)], 8, 200); s.pale = .7; s.hill([(1180, 985), (1330, 860), (1500, 800), (1660, 830), (1660, 990)], .12, 2.8, 20, 8, 4); s.pale = 1.; far_(s, [950, 940, 954, 930, 936, 920, 900]); GR(s, 1396); foot_(s, (60, 1180, 1580)); end(s, folder, 300, 81)
def hotdish_story_2(folder):
    """Hands laid on one another over a map drawn in the sand; Chandragupta's is on top."""
    s = Scene('hotdish_story_2', 8021); one(s, 'cg', (420, 1384), 1.0, False, ((-100, -400), (-20, -300)), ((170, -440), (330, -400)), ('open', 'open'), (.1, .0), pose='kneel', lean=10, tilt=10, sword=None, seed=8022)
    one(s, 'forest', (1190, 1384), .96, True, ((-100, -400), (-20, -300)), ((170, -400), (370, -350)), ('open', 'open'), (.1, .0), pose='kneel', lean=12, tilt=12, seed=8023); one(s, 'veteran', (930, 1270), .84, True, ((-100, -400), (-40, -290)), ((60, -360), (170, -210)), ('open', 'open'), (.1, .2), pose='kneel', lean=10, tilt=14, seed=8024); one(s, 'forest2', (680, 1240), .80, False, ((-100, -400), (-40, -290)), ((80, -360), (130, -200)), ('open', 'open'), (.1, .2), pose='kneel', lean=10, tilt=14, seed=8025)
    [s.P.b(sp(q, 40), [1., 4., 3., .8], tone=.7, dry=.3) for q in ([(560, 1400), (740, 1360), (900, 1390), (1060, 1352)], [(700, 1420), (760, 1376), (740, 1340)], [(880, 1424), (930, 1392), (990, 1410)])]; s.P.ink(); [s.part([(x + r * math.cos(a), y + r * .5 * math.sin(a)) for a in np.linspace(0, 6.28, 9)[:-1]], .4, 2.2, (), .3, 5) for x, y, r in ((820, 1412, 15), (1010, 1376, 12), (640, 1412, 11))]
    s.pale = .8; [bow(s, (1410 + 50 * i, 1010), 480, i % 2 == 1, .7, .10 - .08 * i) for i in range(3)]; pl.mango(s, 1470, 1260, 860); s.pale = 1.; far_(s, [1010, 1000, 1014, 990, 1004, 990, 1000]); GR(s, 1396); foot_(s, (70, 1580)); end(s, folder)
def hotdish_story_3(folder):
    """From a low hill young Chandragupta sees an army without end pour out of the gate; he lets his bow sink."""
    s = Scene('hotdish_story_3', 8031); a = (330, 1130); f = ((112, -600), (170, -440)); one(s, 'cg', a, .90, False, ((-104, -620), (-70, -500)), f, ('open', bowhand(s, a, .90, False, f[1], 760, .5)), (.1, .3), tilt=6, seed=8032)
    bank(s, [(-20, 1450, 1), (-20, 1120), (160, 1124), (420, 1136), (560, 1200), (690, 1310), (760, 1450, 1)], .16)
    for r, (y, k) in enumerate(((1390, .40), (1290, .33), (1210, .27))):
        for i in range(5 - r % 2): x = 880 + 170 * i + 60 * r; one(s, 'nanda', (x, y), k, True, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), step=1., seed=8040 + 7 * r + i)
    s.pale = .8; s.army(1130, 940, 1360, 9, 80, .4, foot=1., flip=True); woodcity(s, 700, 1660, 1080, 170, 1180, 6); s.pale = 1.; s.dust(1090, 1200, .3); far_(s, [900, 890, 904, 884, 896, 886, 892]); GR(s, 1398, 780); end(s, folder)
def hotdish_truth_1(folder):
    """An old woman tells a story to a ring of children in the evening."""
    s = Scene('hotdish_truth_1', 8051); one(s, 'kid', (690, 1398), .50, True, ((-100, -250), (-30, -230)), ((110, -260), (60, -330)), ('open', 'open'), pose='sit', lean=12, tilt=-10, seed=8052); one(s, 'grandam', (470, 1384), .96, False, ((-100, -250), (0, -190)), ((130, -330), (230, -450)), ('open', 'open'), (.1, -.3), pose='sit', lean=4, tilt=8, seed=8053)
    for i, (w, x, y, k, fl) in enumerate((('kidgirl', 930, 1390, .56, True), ('kid', 1160, 1396, .54, True), ('kidgirl', 1370, 1380, .52, True), ('kid', 1050, 1290, .46, True), ('kid', 1270, 1286, .46, True))): one(s, w, (x, y), k, fl, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', lean=4, tilt=-6, seed=8054 + i)
    s.pale = .8; pl.hut(s, 300, 1290, 520, 420, 'thatch', .12, 3., 4, True); s.pale = .6; village(s, 1130, 1130, .7, 2, 6); s.pale = 1.; s.glow(860, 1080, 330, .5); far_(s, [1070, 1060, 1074, 1056, 1066, 1050, 1064]); GR(s, 1398); foot_(s, (1560,)); end(s, folder)
def hotdish_truth_2(folder):
    """A mother points at the edge of the hot dish while her child blows on its fingers; a tired young man in the shadow of the door lifts his head."""
    s = Scene('hotdish_truth_2', 8061); one(s, 'kid', (760, 1390), .60, False, ((-60, -300), (40, -330)), ((160, -350), (120, -440)), ('open', 'open'), (.0, -.5), pose='sit', tilt=6, seed=8062); one(s, 'mother', (1330, 1384), .96, True, ((-100, -250), (0, -190)), ((130, -330), (290, -190)), ('open', 'point'), (.1, .35), pose='sit', lean=8, tilt=10, seed=8063); dish(s, 1010, 1396, 96)
    s.pale = .86; one(s, 'cg', (360, 1330), .74, False, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', tilt=-6, sword=None, seed=8064); s.pale = 1.
    s.part(pl.box(210, 640, 236, 1340), .3, 3., (), .2, 8); s.part(pl.box(500, 640, 526, 1340), .3, 3., (), .2, 8); s.part(pl.box(190, 606, 546, 644), .3, 3., (), .2, 8); s.part(pl.box(236, 644, 500, 1340), .66, 1.6, (), .3, 40)
    [pl.pot(s, x, y, r, t) for x, y, r, t in ((1530, 1300, 52, .3), (1450, 1296, 36, .2))]; s.pale = .8; pl.thatch(s, 820, 560, 1500, 190); s.part([(60, 560, 1), (1580, 560, 1), (1580, 1340, 1), (60, 1340, 1)], .06, 3., [([(700 + 180 * i, 760 + 90 * (i % 3)), (780 + 180 * i, 764 + 90 * (i % 3))], [.3, 1.4, .3]) for i in range(5)], .12, 30); s.pale = 1.; s.glow(1010, 1240, 240, .45); GR(s, 1400); end(s, folder)
def hotdish_truth_3(folder):
    """Young Chandragupta walks out of the village before sunrise, his bow on his back, and laughs for the first time."""
    s = Scene('hotdish_truth_3', 8071); a = (780, 1384); one(s, 'cg', a, 1.06, False, ((-118, -610), (-90, -480)), ((116, -620), (190, -540)), ('open', 'open'), (.1, -.1), step=1., tilt=-8, lean=3, seed=8072, head=dict(mouth=.8)); bow(s, (a[0] - 150, 900), 900, False, 1., .10)
    pl.path(s, [(1330, 1040), (1200, 1090), (1240, 1170), (980, 1280), (900, 1420)], 8, 240); s.pale = .8; village(s, 150, 1230, 1., 2, 8); s.pale = .8; s.hill([(980, 1050), (1130, 960), (1310, 930), (1480, 900), (1660, 940), (1660, 1056)], .12, 2.8, 20, 8, 4); s.pale = 1.; far_(s, [1000, 990, 1004, 980, 996, 984, 990]); within(s, s.y < 990, lambda: s.glow(1310, 940, 260, .8)); GR(s, 1396); foot_(s, (70, 1180, 1570)); end(s, folder)


# ---------------------------------------------------------------- Pataliputra
def pataliputra_story_1(folder):
    """Chandragupta turns his horse away from the towers of the great city and points at a small village."""
    s = Scene('pataliputra_story_1', 8111); astride(s, 'cg', (680, 1384), .92, False, near=((-108, -622), (0, -650)), far=((160, -740), (250, -850)), hand='point', turn=.1, legs='walk', tone=.05, hseed=6, tilt=0, seed=8112)
    s.pale = .8; village(s, 1250, 1180, .74, 2, 5); pl.mango(s, 1570, 1190, 300); s.pale = .5; woodcity(s, -20, 520, 1010, 150, None, 4); s.pale = 1.; pl.path(s, [(1330, 1190), (1240, 1230), (1190, 1300), (1130, 1430)], 26, 200); far_(s, [930, 920, 934, 914, 926, 916, 922]); GR(s, 1396); foot_(s, (60, 1560)); end(s, folder, 300, 82)
def pataliputra_story_2(folder):
    """Farmers load sacks on a cart, and an old man turns the ox with his hand towards Chandragupta's camp."""
    s = Scene('pataliputra_story_2', 8121); one(s, 'oldpeasant', (1500, 1384), .92, True, ((-104, -620), (-60, -500)), ((130, -620), (220, -560)), ('open', 'open'), (.1, .0), tilt=6, seed=8122); at = (150, 1384); pl.sack(s, 322, 1384 - 480 * .92, 190, 150, .10); one(s, 'villager', at, .92, False, ((-20, -560), (130, -480)), ((130, -560), (250, -470)), ('open', 'open'), (.0, .0), lean=6, seed=8123); cart(s, 560, 1384, .82, False, 5, 1, 5)
    one(s, 'villager', (520, 1290), .78, True, ((-60, -560), (40, -560)), ((112, -620), (150, -560)), seed=8126, head=dict(hat=topknot)); s.pale = .7; pl.banner(s, (820, 1130), (820, 660), 110, .1, .6); village(s, 90, 1130, .8, 2, 7); s.pale = .6; pl.camp(s, 1130, 1260, 1640, 4, 70, .10, 5, 0, 2); s.pale = 1.; far_(s, [1020, 1010, 1024, 1004, 1016, 1006, 1012]); GR(s, 1396); foot_(s, (60, 1570)); end(s, folder)
def pataliputra_story_3(folder):
    """The general Bhaddasala looks into an empty grain jar; a kitchen boy lifts his shoulders."""
    s = Scene('pataliputra_story_3', 8131); at = (560, 1384); one(s, 'bhaddasala', at, 1.06, False, ((-20, -560), (120, -430)), ((130, -580), (240, -430)), ('open', 'open'), (.2, .2), lean=8, tilt=24, seed=8132); x, y = 830, 1384; s.part([(x - 74, y - 392, 1), (x, y - 378), (x + 74, y - 392, 1), (x + 60, y - 408), (x, y - 414), (x - 60, y - 408)], .85, 2.6, (), .2, 8)
    s.part([(x - 78, y - 396, 1), (x, y - 380), (x + 78, y - 396, 1), (x + 66, y - 350), (x + 150, y - 260), (x + 156, y - 130), (x + 80, y - 8), (x, y), (x - 80, y - 8), (x - 156, y - 130), (x - 150, y - 260), (x - 66, y - 350)], .24, 3.6, [([(x - 128, y - 270), (x, y - 252), (x + 128, y - 270)], [.5, 1.8, .5]), ([(x - 132, y - 250), (x, y - 232), (x + 132, y - 250)], [.4, 1.3, .4])], .32, 50)
    one(s, 'kid', (1200, 1384), .74, True, ((-150, -700), (-210, -790)), ((150, -700), (210, -790)), ('open', 'open'), (-.5, -.5), tilt=-8, seed=8133); s.pale = .7
    for i, x_ in enumerate((90, 220, 1390, 1510, 1630)): soldiers(s, (x_, 1250), .50, 8140 + i, x_ > 800, 'nanda')
    s.pale = .5; s.army(1130, 100, 1560, 22, 84, .3, foot=0.); woodcity(s, -20, 1660, 1070, 130, None, 7, False); s.pale = 1.; GR(s, 1396); end(s, folder)
def pataliputra_truth_1(folder):
    """Chandragupta stands alone in the great hall of the Nandas and touches a wooden pillar with one finger."""
    s = Scene('pataliputra_truth_1', 8151); one(s, 'cg', (628, 1384), 1.04, False, ((-104, -620), (-60, -500)), ((136, -700), (240, -760)), ('open', 'point'), (.1, -.1), tilt=-10, seed=8152)
    woodhall(s, (960,), 160, 1330, 62, .16); s.pale = .7; woodhall(s, (130, 1420), 170, 1290, 48, .14); s.pale = .45; woodhall(s, (360, 740, 1190, 1590), 200, 1210, 34, .12); s.pale = 1.; s.ground(1215, 40, 1600, 10, .3); GR(s, 1398); end(s, folder)
def pataliputra_truth_2(folder):
    """An actor with a painted moustache hides behind a curtain with a letter; the listeners on their mats hold their breath."""
    s = Scene('pataliputra_truth_2', 8161); at = (380, 1330); k = .98; f = ((130, -600), (210, -660)); c = W(at, k, False, (226, -676))
    one(s, 'actor', at, k, False, ((-104, -620), (-40, -540)), f, ('open', ('open', lambda: s.letter(c, -.2, 1.2), 0)), (.1, .0), tilt=8, seed=8162); s.part([(560, 260, 1), (760, 260, 1), (790, 560), (770, 900), (800, 1330, 1), (600, 1330, 1), (580, 900), (600, 560)], .20, 3.6, [([(590 + 32 * i, 270), (612 + 30 * i, 700), (616 + 32 * i, 1320)], [.6, 2.6, .8]) for i in range(6)], .3, 40, pattern=(56, .8))
    for i, (x, y, kk) in enumerate(((1000, 1396, .62), (1230, 1400, .62), (1460, 1396, .62), (1110, 1280, .52), (1330, 1284, .52), (1540, 1280, .52))): one(s, 'mother' if i in (1, 3) else 'listener', (x, y), kk, True, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', lean=4, tilt=-10, seed=8164 + i)
    s.part(pl.box(40, 1330, 830, 1392), .16, 3.2, [([(80 + 150 * i, 1362), (190 + 150 * i, 1364)], [.3, 1.3, .3]) for i in range(5)], .24, 12); s.part(pl.box(30, 214, 1620, 262), .16, 3.2, (), .24, 12); [s.part(pl.box(x - 18, 262, x + 18, 1330), .14, 3., (), .28, 10) for x in (60, 1590)]; [oillamp(s, (x, 1186), 1.5) for x in (900, 1220, 1500)]; s.pale = .7; s.part(pl.box(860, 1206, 1560, 1226), .2, 2.6, (), .2, 5); s.pale = 1.; [s.glow(x + 40, 1150, 150, .6) for x in (900, 1220, 1500)]; GR(s, 1404, 830); end(s, folder)
def pataliputra_truth_3(folder):
    """Dhana Nanda, without his turban, walks out through a side door and looks back once."""
    s = Scene('pataliputra_truth_3', 8171); one(s, 'dhana', (820, 1384), 1.0, False, ((-116, -610), (-90, -490)), ((116, -620), (160, -510)), ('open', 'open'), (.1, .1), look_back=True, tilt=4, seed=8172)
    s.part(pl.box(250, 470, 286, 1370), .26, 3.4, (), .26, 10); s.part(pl.box(560, 470, 596, 1370), .26, 3.4, (), .26, 10); s.part(pl.box(220, 424, 626, 472), .24, 3.4, (), .26, 12, deco=lambda: band(s.P, [(230, 448), (616, 448)], 14, 26, m='flower')); s.part(pl.box(286, 472, 560, 1370), .72, 2., (), .3, 50); logs(s, -20, 1660, 1330, 780, 54, 3., .08)
    s.part([(-20, 1330, 1), (1660, 1330, 1), (1660, 1352, 1), (-20, 1352, 1)], .14, 2.6, (), .2, 6); GR(s, 1398); end(s, folder, 300, 83)


# ---------------------------------------------------------------- Seleucus
def seleucus_story_1(folder):
    """Seleucus stands at the wide river and lays his hand on a stone, as if it were his."""
    s = Scene('seleucus_story_1', 8211); one(s, 'seleucus', (700, 1384), 1.04, False, ((-106, -620), (-60, -510)), ((130, -600), (240, -500)), ('open', 'open'), (.1, .1), tilt=-2, seed=8212); pl.boulder(s, [(850, 1396, 1), (860, 1090), (900, 900), (980, 850), (1070, 870), (1130, 1010), (1170, 1396, 1)], .22)
    s.pale = .8; pikes(s, 90, 420, 1270, 4, .48); s.pale = .7; pl.water(s, 1070, 1220, 1000, 1640, .16, 30); s.pale = .6; pl.water(s, 1060, 1180, 440, 860, .16, 20); s.pale = .5; s.hill([(900, 1060), (1100, 1010), (1350, 990), (1660, 1000), (1660, 1066)], .10, 2.4, 14, 10, 3); s.pale = 1.; far_(s, [1000, 990, 1004, 980, 960, 950, 966]); GR(s, 1396); foot_(s, (70, 1330, 1570)); end(s, folder, 320, 84)
def seleucus_story_2(folder):
    """A tired soldier shakes sand out of his shoe while a rider hands Seleucus a letter from home."""
    s = Scene('seleucus_story_2', 8221); at = (290, 1390); k = .86; c = W(at, k, False, (258, -346)); one(s, 'greek', at, k, False, ((-100, -260), (-10, -210)), ((136, -270), (226, -330)), ('open', ('fist', lambda: s.boot((c[0] + 6, c[1] + 4), .9, False, 2.8, .4), 8)), (.1, .0), pose='sit', lean=6, tilt=14, seed=8222, head=dict(hat=waves, tone=0.)); [s.P.f([(c[0] + 40 + 9 * i, c[1] + 60), (c[0] + 40 + 9 * i, c[1] + 130 + 20 * (i % 2))], [1.6, .8], raw=True) for i in range(4)]; s.P.ink()
    s.part([(130, 1300), (180, 1262), (240, 1300), (232, 1350), (140, 1352)], .22, 2.8, (), .3, 14)
    a = (760, 1384); l = W(a, .98, False, (262, -650)); one(s, 'seleucus', a, .98, False, ((-106, -620), (-60, -510)), ((130, -620), (226, -620)), ('open', 'open'), (.1, -.1), tilt=-6, seed=8223); s.letter((l[0] - 4, l[1] - 10), -.1, 1.2); one(s, 'greek', (1190, 1384), .92, True, ((-104, -620), (-60, -500)), ((130, -640), (196, -640)), ('open', 'open'), (.1, .0), step=.6, tilt=8, lean=4, seed=8224); s.horse((1370, 1350), .60, False, legs='stand', tone=.24, seed=8, cloth=True)
    s.pale = .6; pl.water(s, 1080, 1200, 340, 1640, .16, 34); s.pale = .8; [pl.hull(s, x, 1120, 130, 30, .4, .4, .3, 1, 2.) for x in range(420, 1660, 160)]; s.part(pl.box(330, 1074, 1660, 1090), .2, 2., (), .2, 5); s.pale = 1.; far_(s, [1020, 1010, 1024, 1004, 1016, 1006, 1012]); GR(s, 1398); end(s, folder)
def seleucus_story_3(folder):
    """Chandragupta stands before a line of elephants, arms at ease; behind him two men put up a tent."""
    s = Scene('seleucus_story_3', 8231); one(s, 'cgking', (520, 1384), 1.06, False, ((-110, -600), (-20, -470)), ((114, -610), (60, -460)), ('open', 'open'), (.2, .2), tilt=0, seed=8232)
    k = .60; pl.stick(s, (1290, 1330), (1290, 720), 9, .3); one(s, 'forest', (1130, 1340), k, False, ((40, -700), (150, -800)), ((120, -690), (230, -680)), ('open', 'open'), (-.3, -.1), lean=4, tilt=-10, seed=8233); one(s, 'forest2', (1530, 1350), k, True, ((-20, -560), (110, -430)), ((120, -600), (180, -540)), (('fist', lambda: pl.rope(s, [(1431, 1078), (1451, 1108), (1462, 1180), (1456, 1250)], 3.), 4), ('fist', lambda: pl.rope(s, [(1294, 726), (1355, 890), (1409, 1042), (1431, 1078)], 3.), 4)), (.1, .1), lean=-14, seed=8234); s.part([(1290, 724, 1), (1330, 860), (1400, 1010), (1470, 1330, 1), (1290, 1346, 1), (1180, 1330, 1), (1220, 1010), (1262, 860)], .06, 3.4, [([(1290, 740), (1300 + 40 * d, 1000), (1300 + 90 * d, 1320)], [.5, 2.4, .6]) for d in (-1, -.3, .5, 1.3)], .24, 30)
    s.pale = .8; [s.elephant((x, 1230), .42, False, legs='stand', seed=5 + i) for i, x in enumerate((880, 560, 230))]; s.pale = .5; pl.water(s, 1010, 1070, 40, 1600, .14, 26); s.army(1000, 900, 1560, 10, 40, .3, foot=0.); s.pale = 1.; far_(s, [960, 950, 964, 944, 956, 946, 952]); GR(s, 1396); foot_(s, (70, 1580)); end(s, folder, 300, 85)
def seleucus_truth_1(folder):
    """Chandragupta and Seleucus sit opposite each other in an open tent, one bowl of fruit between them."""
    s = Scene('seleucus_truth_1', 8241); x, y = 830, 1270; [s.part([(cx + 24 * math.cos(a), cy + 24 * math.sin(a)) for a in np.linspace(0, 6.28, 10)[:-1]], .14, 2.6, (), .3, 12, .5 * (i % 2)) for i, (cx, cy) in enumerate(((x - 44, y - 62), (x, y - 70), (x + 44, y - 62), (x - 22, y - 96), (x + 24, y - 98)))]; s.part([(x - 92, y - 62, 1), (x, y - 48), (x + 92, y - 62, 1), (x + 50, y - 6), (x - 50, y - 6)], .24, 3., (), .3, 16); lowtable(s, x, 1392, 330, 122)
    one(s, 'cgking', (430, 1384), .98, False, ((-100, -250), (0, -190)), ((130, -300), (230, -280)), pose='sit', tilt=2, sword=None, seed=8242); one(s, 'seleucus', (1230, 1384), .96, True, ((-100, -250), (0, -190)), ((130, -300), (220, -260)), pose='sit', tilt=2, behind=None, seed=8243); pl.carpet(s, 120, 1540, 1330, 1412, .05); pl.awning(s, 830, 1330, 700, 1000, .06, 2); s.pale = .7; [s.elephant((x, 1190), .30, False, legs='stand', seed=5 + i) for i, x in enumerate((470, 230))]; pikes(s, 1080, 1440, 1190, 5, .30); s.pale = 1.; far_(s, [1050, 1040, 1054, 1036, 1046, 1040, 1050]); GR(s, 1404); end(s, folder)
def seleucus_truth_2(folder):
    """Two families stand before each other; a girl's hand comes out of the curtain of a litter."""
    s = Scene('seleucus_truth_2', 8251); x, y = 830, 1530; LC = lambda: s.part([(x - 200, y - 560, 1), (x - 40, y - 552, 1), (x - 34, y - 380), (x - 60, y - 250, 1), (x - 205, y - 256, 1)], .12, 3., [([(x - 180 + 28 * i, y - 552), (x - 176 + 26 * i, y - 400), (x - 186 + 26 * i, y - 262)], [.5, 1.8, .5]) for i in range(5)], .24, 16, pattern=(40, .8)); LC(); s.palm((x + 74, 1172), .74, -.2, False); s.part([(x - 90, 1186, 1), (x + 20, 1160), (x + 72, 1150, 1), (x + 78, 1190, 1), (x + 20, 1216), (x - 90, 1252, 1)], .10, 2.8, [([(x - 34, 1190), (x + 10, 1186), (x + 50, 1176)], [.5, 1.6, .4]), ([(x - 30, 1222), (x + 14, 1206)], [.5, 1.4, .4])], .2, 8, deco=lambda: [band(s.P, [(x + 52 - 12 * i, 1154), (x + 58 - 12 * i, 1194)], 3, 9, m='stud') for i in range(2)]); k = .98
    one(s, 'cgking', (330, 1376), .92, False, ((-104, -620), (-60, -500)), ((112, -620), (60, -560)), ('open', 'open'), (.1, .0), seed=8252); one(s, 'mother', (130, 1350), .80, False, ((-60, -600), (40, -540)), ((112, -600), (60, -530)), seed=8253); one(s, 'seleucus', (1320, 1376), .90, True, ((-104, -620), (-60, -500)), ((112, -620), (60, -560)), ('open', 'open'), (.1, .0), seed=8254); one(s, 'mother', (1530, 1350), .80, True, ((-60, -600), (40, -540)), ((112, -600), (60, -530)), pattern=None, coat=.02, skirt=.02, head=dict(tone=.0, face=dict(skin=-.8)), seed=8255)
    s.part([(x - 46, y - 552, 1), (x + 200, y - 560, 1), (x + 205, y - 256, 1), (x - 58, y - 250, 1), (x - 36, y - 380)], .10, 3., [([(x - 20 + 32 * i, y - 552), (x - 26 + 34 * i, y - 400), (x - 40 + 36 * i, y - 262)], [.5, 1.8, .5]) for i in range(1, 7)], .24, 16, pattern=(40, .8)); pl.litter(s, x, y, k, .10, .4, None, False)
    [pl.torch(s, x_, 860, 90, 1.1) for x_ in (520, 1140)]; [pl.stick(s, (x_, 880), (x_, 1370), 8, .3) for x_ in (520, 1140)]; GR(s, 1396); s.night(.40, 1080, None, 40, [(520, 830, 260), (1140, 830, 260)]); end(s, folder)
def seleucus_truth_3(folder):
    """Megasthenes sits on a step in Pataliputra and writes; a boy leads an elephant past him."""
    s = Scene('seleucus_truth_3', 8261); at = (330, 1270); k = .92; c = W(at, k, False, (70, -240)); one(s, 'megasthenes', at, k, False, ((-100, -270), (40, -290)), ((116, -260), (40, -170)), (('open', lambda: (pl.stick(s, (c[0] - 34, c[1] - 30), (c[0] - 6, c[1] - 84), 3.4, .3, 1.8), s.part([(c[0] - 80, c[1] - 26, 1), (c[0] + 70, c[1] - 40, 1), (c[0] + 90, c[1] + 26, 1), (c[0] - 66, c[1] + 44, 1)], .10, 2.8, [([(c[0] - 56, c[1] - 8 + 16 * i), (c[0] + 60, c[1] - 20 + 16 * i)], [.4, 1.2, .4]) for i in range(3)], .2, 10)), 0), 'open'), (.1, .1), pose='sit', lean=6, tilt=16, seed=8262)
    s.part(pl.box(60, 1270, 640, 1330), .12, 3.2, [([(90 + 140 * i, 1302), (190 + 140 * i, 1304)], [.3, 1.4, .3]) for i in range(4)], .24, 14); s.part(pl.box(20, 1330, 700, 1396), .16, 3.2, [([(60 + 160 * i, 1364), (170 + 160 * i, 1366)], [.3, 1.4, .3]) for i in range(4)], .24, 14)
    one(s, 'kid', (1510, 1390), .60, False, ((-140, -700), (-200, -760)), ((116, -620), (150, -510)), ('open', 'open'), (.2, .1), step=1., seed=8263); s.elephant((905, 1384), .54, False, legs='walk', seed=5); s.pale = .7; [watch(s, x, 1180, 130, 400, 2.8) for x in (640, 1180, 1590)]; logs(s, 420, 1660, 1180, 290, 24, 2.4, .12); logs(s, -20, 420, 1180, 290, 24, 2.4, .12); s.pale = 1.; GR(s, 1398); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
