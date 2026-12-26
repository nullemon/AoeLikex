#!/usr/bin/env python3
"""Story drawings of the early Middle Ages: Pulakeshin II of the Chalukyas (7th century) and Rani Naiki Devi of Gujarat (1178).

    OVER=1.5 python3 tools/blender/story_early.py <folder> <names…>

Figures, animals and brush come from storykit.py, bows, shields and shawls from story_ancient.py; here are the dress and the places of these two centuries.
Cloth round the hips, hair tied up or a tall cap, small round shields: the caves of Badami. Long coat, boots, pointed helmet or fur cap: book pictures of about 1314 for the men of Ghor. Veil and carved pillars: Gujarat of the 12th century."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, thick, V3
from story_drawings import RIDGE, GR, WHO, person, horseman, within, cart, town
from story_ancient import one, onelephant, clad, held, bow, ring, earring, lock, topknot, highcap, turban, curls, shawl, breastband, plates, longsword, leaf, river, trunk_


# ---------------------------------------------------------------- heads
def bun(jewel=True):
    """Hair tied up high in a tall knot, held by a jewelled band: a young king of the Chalukyas."""
    def draw(s, H, tone, saffron, lw, b, f):
        earring(s, H, lw); q = sp([(512, 640), (600, 560), (720, 508), (866, 492)], 40); jewel and band(H, q[::4], 16, 28, m='flower', lw=1.5); H.ink()
        s.part([(*(q[0] - (0, 20)), 1), *map(tuple, q[8:-4:8] - (0, 20)), (*(q[-1] - (0, 20)), 1), (*(q[-1] + (0, 20)), 1), *map(tuple, q[-8:4:-8] + (0, 20)), (*(q[0] + (0, 20)), 1)], 0, 2. * lw, (), .16, 10, saffron, H)
        band(H, [(560, 300), (650, 272), (730, 296)], 12, 20, m='stud', lw=1.4); H.ink(); s.part([(552, 284, 1), (650, 252), (738, 280, 1), (740, 312, 1), (650, 292), (556, 318, 1)], 0, 1.8 * lw, (), .16, 8, saffron, H)
        s.part([(560, 290), (520, 220), (548, 140), (640, 104), (730, 136), (764, 210), (734, 284), (650, 262)], .45, 2.6 * lw, [([(600, 270), (580, 190), (640, 124)], [.5, 2., .4]), ([(650, 262), (660, 180), (650, 116)], [.4, 1.8, .4]), ([(700, 270), (724, 190), (690, 128)], [.5, 2., .4])], .3, 16, 0, H)
        H.hairs([(640, 310), (520, 420), (490, 560), (520, 640)], [(760, 330), (850, 400), (872, 470), (860, 490)], 110, 2.2, stray=8); H.ink(); s.part([(516, 636), (476, 540), (500, 410), (600, 322), (720, 314), (826, 372), (870, 474), (720, 498), (600, 548)], .5, 2.2 * lw, (), .22, 16, 0, H)
        s.part([(560, 620), (512, 640), (500, 760), (520, 880), (560, 850), (580, 740)], .5, 1.6 * lw, [([(540, 640), (526, 760), (540, 860)], [.4, 1.6, .3])], .2, 8, 0, H)
    return draw
def crown3(small=False):
    """A low crown of three leaves on long curling hair."""
    def draw(s, H, tone, saffron, lw, b, f):
        earring(s, H, lw, (596, 936), 34); q = sp([(500, 640), (600, 556), (720, 504), (868, 488)], 40)
        band(H, q[::4], 14, 26, m='flower', lw=1.5); H.ink(); s.part([(*(q[0] - (0, 18)), 1), *map(tuple, q[8:-4:8] - (0, 18)), (*(q[-1] - (0, 18)), 1), (*(q[-1] + (0, 18)), 1), *map(tuple, q[-8:4:-8] + (0, 18)), (*(q[0] + (0, 18)), 1)], 0, 2. * lw, (), .16, 10, saffron, H)
        for x, y, h, w in ((852, 474, 130, 44), (700, 496, 190, 60), (560, 566, 130, 50)): s.part([(x - w, y, 1), (x - w * .9, y - h * .5), (x, y - h, 1), (x + w * .9, y - h * .5), (x + w, y - 6, 1)], tone, 2.2 * lw, [([(x, y - 6), (x, y - h * .7)], [1.4, .4]), ([(x - w * .5, y - 8), (x - w * .3, y - h * .5)], [1.2, .3]), ([(x + w * .5, y - 8), (x + w * .3, y - h * .5)], [1.2, .3])], .2, 10, saffron, H)
        for p, w in () if small else (([(570, 640), (524, 760), (556, 900), (510, 1020), (546, 1110)], 28), ([(530, 640), (466, 760), (500, 890), (442, 1010), (476, 1090)], 30), ([(500, 600), (424, 740), (450, 860), (396, 960), (420, 1040)], 28)): lock(s, H, p, w, .34, lw)
        H.hairs([(640, 312), (520, 420), (490, 560), (510, 660)], [(740, 316), (840, 390), (866, 470), (850, 490)], 90, 2.2, stray=8); H.ink(); s.part([(516, 640), (470, 540), (494, 410), (600, 322), (720, 312), (830, 372), (872, 474), (720, 498), (600, 548)], .5, 2. * lw, (), .2, 16, 0, H)
        small and s.part([(560, 610), (500, 640), (494, 760), (530, 850), (572, 800), (584, 700)], .6, 1.8 * lw, (), .2, 8, 0, H)
    return draw
def furcap(s, H, tone, saffron, lw, b, f):
    """A round cap with a rim of fur."""
    g = s.g; q = sp([(486, 640), (560, 560), (700, 500), (880, 486)], 70)
    for j in range(5):
        for p in q[2:-2:2]: c = p + g.normal(size=2) * (5, 12) + (0, -30 + 15 * j); H.f([c, c + (g.uniform(-10, 4), g.uniform(12, 22))], [1.3, .3], n=4)
    H.ink(); s.part([(480, 660), (456, 610), (520, 530), (690, 452), (870, 430), (912, 470), (890, 520), (720, 540), (580, 610), (520, 670)], .5, 2.4 * lw, (), .3, 16, 0, H, dry=.8)
    s.part([(500, 560), (500, 430), (580, 320), (700, 280), (810, 320), (868, 440), (690, 470)], tone, 2.8 * lw, [([(560, 520), (590, 400), (690, 290)], [.5, 2., .4]), ([(690, 470), (720, 380), (700, 290)], [.4, 1.8, .4])], .26, 20, saffron, H)


CH = dict(dress='dhoti', skirt=.05, jewel=False, shield=True, belt=False)
PK = dict(dress='dhoti_long', skirt=.05, pattern=(56, .8), sword=longsword, sash=.5)
fp = dict(nose=.5, hook=.1, brow=.4, chin=.7, jaw=.6, lip=.2, skin=.35)
WHO.update(
    pulakeshin=dict(PK, head=dict(hat=bun(), moustache='up', saffron=.5, face=dict(fp, mature=.1))), pulakeshin_young=dict(PK, head=dict(hat=bun(), moustache='thin', saffron=.5, face=dict(fp, jaw=.2, mature=-1))),
    pulakeshin_old=dict(PK, over=shawl(.05), head=dict(hat=highcap, moustache='down', age=1, saffron=.5, face=dict(fp, mature=1.))),
    mangalesha=dict(dress='dhoti_long', skirt=.12, pattern=(44, 1.), over=shawl(.16), beads=True, head=dict(hat=highcap, moustache='down', tone=.14, face=dict(nose=.2, hook=.6, brow=.8, chin=-.4, jaw=1.4, thick=1., mature=.8, skin=.5))),
    chalukya=dict(CH, over=breastband(), head=dict(hat=topknot, moustache='down', face=dict(skin=.6))), chalukya2=dict(CH, head=dict(hat=turban(0, False), moustache='up', tone=.10, face=dict(skin=.5))),
    harsha=dict(dress='dhoti_long', skirt=.03, over=shawl(.03), head=dict(hat=crown3(), moustache='thin', tone=.04, saffron=.45, face=dict(nose=.2, hook=-.5, brow=-.2, chin=.0, jaw=-.6, mature=-.8, skin=-.5))),
    northern=dict(dress='kilt', coat=.14, skirt=.08, plain=True, boots=True, leg=.10, head=dict(hat='wound', moustache='down', tone=.06)),
    ravikirti=dict(dress='dhoti_long', skirt=.02, jewel=False, over=shawl(.03), head=dict(hat=topknot, moustache=None, beard='short', face=dict(nose=.8, hook=.3, brow=.3, chin=.2, jaw=-.8, mature=.6, skin=.3))),
    paranjothi=dict(dress='dhoti', skirt=.10, pattern=(44, .8), jewel=True, sword=longsword, head=dict(hat=turban(1.05), moustache='up', tone=.16, face=dict(nose=-.2, hook=.2, brow=.9, chin=.9, jaw=1., mature=.5, skin=.9))),
    vikramaditya=dict(PK, head=dict(hat=bun(), moustache='down', saffron=.5, face=dict(fp, nose=.3, jaw=.3, mature=-.2))),
    villager=dict(dress='dhoti', skirt=.04, jewel=False, head=dict(hat=turban(0, False), moustache='down', tone=.04, face=dict(skin=.6))), villagewife=dict(dress='sari', coat=.24, skirt=.10, pattern=(48, .8), head=dict(hat='veil', moustache=None, tone=.06)),
    naikidevi=dict(dress='sari', mail=True, coat=.18, skirt=.02, jewel=False, head=dict(hat='veil', moustache=None, tone=0., face=dict(nose=.3, chin=.2, mature=-.1))),
    mularaja=dict(dress='kilt', coat=.10, skirt=.08, plain=True, pattern=(40, .7), sash=.5, big=.215, head=dict(hat=crown3(True), moustache=None, saffron=.5, tone=.0, face=dict(eye=1.))),
    ghori=dict(coat=.26, mail=True, skirt=.16, sash=None, pattern=(50, 1.), boots=True, belt=True, braids=False, head=dict(hat='helmet_wound', moustache='down', beard='short', tone=.04, face=dict(nose=.4, hook=.2, brow=.5, chin=.2, jaw=-.4, mature=-.6, skin=-.6))),
    ghorman=dict(coat=.22, skirt=.14, plain=True, boots=True, braids=False, head=dict(hat=furcap, moustache='down', beard='short', tone=.16)), ghormail=dict(coat=.24, mail=True, skirt=.14, boots=True, belt=True, head=dict(hat='helmet', moustache='down', beard='short')),
    abu=dict(dress='kilt', coat=.36, skirt=.24, plain=True, leg=.18, quiver=True, head=dict(hat='bare', moustache='up', face=dict(nose=.6, hook=.6, brow=.4, chin=.1, jaw=-.7, mature=.1, skin=.4))),
    kirtipala=dict(coat=.20, mail=True, skirt=.05, belt=True, sword=True, sash=.0, head=dict(hat='wound', moustache='up', tone=.10, face=dict(nose=.0, hook=.3, brow=.2, chin=.6, jaw=.5, mature=.3, skin=.2))),
    gujarati=dict(dress='dhoti_long', skirt=.03, jewel=False, over=shawl(.08), head=dict(hat='wound', moustache='down', tone=.04)))


def astride(s, who, at, k, flip=False, **z):
    """horseman() for people whose dress is a drawing of its own."""
    q = {n: WHO[who][n] for n in ('over', 'behind', 'front') if n in WHO[who]}; return horseman(s, who, at, k, flip, **clad(s, {**q, 'sword': callable(WHO[who].get('sword')) and None or WHO[who].get('sword', False), 'boots': False, **z}))
def soldiers(s, at, k, seed=1, flip=False, who='chalukya'):
    """One soldier of the Chalukyas with spear and round shield."""
    return one(s, who, at, k, flip, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), seed=seed)
def twohills(s, y, x0=300, x1=1340, h=300, gap=.34, tone=.16, seed=3, bushes=10):
    """The two bare hills of red rock on both sides of Vatapi, steep, flat on top, deep cracks."""
    w = (x1 - x0); g = np.random.RandomState(seed)
    for a, c, d in ((x0, x0 + w * (.5 - gap / 2), 1), (x0 + w * (.5 + gap / 2), x1, -1)):
        r = lambda t: a + (c - a) * t; inner = [(r(1.), y), (r(.97), y - h * .55), (r(.90), y - h * .9)]; outer = [(r(.0), y), (r(.10), y - h * .5), (r(.24), y - h * .82)]
        o = [*outer, (r(.42), y - h), (r(.66), y - h * 1.03), *inner[::-1]] if d > 0 else [(r(.0), y), (r(.03), y - h * .55), (r(.10), y - h * .9), (r(.34), y - h * 1.03), (r(.58), y - h), (r(.76), y - h * .82), (r(.90), y - h * .5), (r(1.), y)]
        s.hill([(r(-.02), y + 10), *o, (r(1.02), y + 10)], tone, 3.4, 26, bushes, seed + (d < 0))
        for v in np.linspace(.2, .85, 7): x = r(v); s.P.b([(x, y - h * g.uniform(.72, .92)), (x + g.normal() * 10, y - h * .5), (x + g.normal() * 16, y - h * g.uniform(.1, .3))], [.5, g.uniform(2., 4.), .4], tone=.8 * s.pale, dry=.5)
    s.P.ink(tone=.6 * s.pale)
def oldtown(s, x0, x1, y, h, seed=4):
    """A town of the 7th century from afar: a rampart of stones, flat roofs of clay and thatch behind it."""
    pl.wall(s, (x0, y), (x1, y), h * .62, h * .62, 5, .2, 'round', h * .3, 2.4, seed); town(s, x0 + 24, x1 - 24, y - h * .5, h * .42, max(3, int((x1 - x0) / 80)), .12, seed, 1)
def stonehall(s, xs, y0=210, y1=1300, w=44, tone=.14):
    """A hall of the Chalukyas: heavy square pillars with a round cushion under the beam."""
    for x in xs:
        s.part([(x - w * 1.9, y0, 1), (x + w * 1.9, y0, 1), (x + w * 1.2, y0 + 58, 1), (x - w * 1.2, y0 + 58, 1)], tone, 3.2, (), .26, 12); s.part([(x - w * .9, y0 + 58, 1), (x + w * .9, y0 + 58, 1), (x + w * 1.32, y0 + 96), (x + w * .9, y0 + 134, 1), (x - w * .9, y0 + 134, 1), (x - w * 1.32, y0 + 96)], tone, 3., [([(x + w * v * .8, y0 + 60), (x + w * v * 1.2, y0 + 96), (x + w * v * .8, y0 + 132)], [.4, 1.5, .4]) for v in (-.8, -.4, 0, .4, .8)], .28, 14)
        s.part(pl.box(x - w * .86, y0 + 134, x + w * .86, y1), tone, 3.2, [([(x - w * .4, y0 + 240), (x - w * .42, y1 - 80)], [.4, 1.2, .4])], .3, 20, deco=lambda: [band(s.P, [(x - w * .8, y), (x + w * .8, y)], 18, 34, m='flower') for y in (y0 + 190, y0 + (y1 - y0) * .55)]); s.part(pl.box(x - w * 1.3, y1, x + w * 1.3, y1 + 46), tone, 3., (), .26, 12)
    s.part(pl.box(20, y0 - 56, 1620, y0), tone * .8, 3.2, [([(60 + 160 * i, y0 - 28), (180 + 160 * i, y0 - 26)], [.3, 1.2, .3]) for i in range(10)], .2, 14)
def smallelephant(s, at, k, flip=False, legs='walk', seed=5, driver='villager', **z):
    """An elephant of the army with its driver only."""
    on = s.mount(at, k, flip); b = on((842, 206)); one(s, driver, (b[0], b[1] - 4), .62 * k / .9, flip, ((100, -190), (170, -196)), ((104, -240), (30, -330)), ('open', 'open'), (0., 0.), pose='sit', lean=6, seed=seed + 1, **z); s.elephant(at, k, flip, legs=legs, cloth=False, seed=seed); return on
def crowncap(s, at, k=1., saffron=.5):
    """The tall cap of a king, held in the hands."""
    H = s.at(*at, k); band(H, [(-58, -12), (0, -4), (58, -12)], 14, 24, m='flower', lw=1.4); H.ink(); s.part([(-64, -30, 1), (0, -22), (64, -30, 1), (66, 2, 1), (0, 12), (-66, 2, 1)], 0, 2.6 * k, (), .18, 8, saffron, H); s.part([(-60, -28, 1), (-56, -90), (-28, -140), (0, -154), (28, -140), (56, -90), (60, -28, 1), (0, -20)], .06, 2.8 * k, [([(-34, -34), (-30, -90), (-12, -140)], [.4, 1.8, .4]), ([(4, -30), (4, -90), (2, -146)], [.4, 1.6, .4]), ([(38, -34), (32, -90), (14, -140)], [.4, 1.7, .4])], .22, 14, 0, H)


# ---------------------------------------------------------------- Pulakeshin II: the uncle
def uncle_story_1(folder):
    """A boy looks on while his uncle sits down on the throne and a servant hands him the umbrella of the king."""
    s = Scene('uncle_story_1', 1001); one(s, 'pulakeshin_young', (330, 1386), .66, False, ((-90, -600), (-30, -500)), ((92, -600), (120, -480)), ('open', 'open'), (.1, .1), tilt=-10, seed=1011, sword=False, pattern=None, big=.215, head=dict(hat='child', moustache=None))
    pl.umbrella(s, 1290, 330, 1130, 170, .5); k = .96; one(s, 'chalukya2', (1400, 1376), k, True, ((-108, -620), (10, -560)), ((60, -640), (114, -720)), ('open', 'fist'), (.1, .1), seed=1012, shield=False)
    one(s, 'mangalesha', (900, 1236), 1.16, True, ((-116, -290), (-150, -190)), ((112, -290), (170, -200)), ('open', 'open'), (.2, .2), pose='sit', tilt=-7, seed=1013); s.part(pl.box(620, 1240, 1180, 1310), .24, 3.6, (), .26, 20, deco=lambda: band(s.P, [(626, 1266), (1174, 1266)], 17, 32, m='flower')); [s.part([(x - 30, 1310, 1), (x + 30, 1310, 1), (x + 22, 1350), (x + 36, 1396, 1), (x - 36, 1396, 1), (x - 22, 1350)], .3, 3.2, (), .26, 10) for x in (680, 1120)]
    s.part([(660, 1240, 1), (650, 900), (700, 830), (900, 790), (1100, 830), (1150, 900), (1140, 1240, 1)], .10, 3.2, (), .22, 24, pattern=(60, .9), deco=lambda: band(s.P, [(672, 1230), (664, 912), (710, 848), (900, 810), (1090, 848), (1136, 912), (1128, 1230)], 13, 24, m='leaf')); s.pale = .6; stonehall(s, (110, 560, 1240, 1560)); s.pale = 1.; s.ground(1394, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def uncle_story_2(folder):
    """By night Pulakeshin II rides out of the town with three friends and stops before a soldier who carries his own flag."""
    s = Scene('uncle_story_2', 1002); k = .92; at = (1290, 1380); f = ((110, -640), (150, -720)); q = (at[0] - 150 * k, at[1] - 720 * k); one(s, 'chalukya', at, k, True, ((-104, -620), (-40, -520)), f, ('open', ('fist', lambda: pl.banner(s, (q[0] - 4, 1392), (q[0] + 4, 200), 240, .05, .5, 1., 'fork'), 7)), (.1, .1), seed=1021)
    astride(s, 'pulakeshin_young', (560, 1376), .92, near=((-108, -622), (-6, -600)), hand='open', legs='stand', tone=.06, hseed=5, seed=1022)
    s.pale = .85; [astride(s, 'chalukya2', (x, y), kk, legs='stand', hand='open', tone=t, hseed=h, seed=1023 + i, shield=False, head=dict(moustache=m)) for i, (x, y, kk, t, h, m) in enumerate(((150, 1290), (-40, 1240), (330, 1230)) and ((190, 1286, .62, .24, 9, 'down'), (40, 1240, .52, .14, 7, 'thin'), (360, 1220, .46, .3, 8, 'up')))]
    s.pale = .6; oldtown(s, 640, 1010, 1130, 120); twohills(s, 1130, 330, 1330, 420, .36, .2, 3); s.pale = 1.; pl.path(s, [(800, 1130), (820, 1200), (760, 1300), (700, 1420)], 30, 190); s.ground(1396, 40, 1600, 12, .4); s.night(.42, 1130, (960, 190, 46), 34, ()); s.save(folder, 1404, 1438)
def uncle_story_3(folder):
    """Pulakeshin II has jumped from a cart and gives the first sack of grain to an old woman."""
    s = Scene('uncle_story_3', 1003); k = 1.08; at = (640, 1384); w = lambda x, y: (at[0] + x * k, at[1] + y * k); one(s, 'pulakeshin_young', at, k, False, ((-40, -590), (170, -500)), ((112, -620), (250, -540)), ('open', 'open'), (-.1, -.1), lean=5, step=.7, tilt=8, seed=1031)
    grainsack(s, *w(236, -470), 190, 230); one(s, 'villagewife', (1130, 1384), .96, True, ((-88, -616), (60, -560)), ((92, -640), (190, -590)), ('open', 'open'), (.0, .0), lean=8, tilt=-4, seed=1032, head=dict(age=1))
    s.pale = .92; cart(s, 230, 1340, .80, False, 5, 0, 1033); s.pale = .7; cart(s, 1360, 1120, .30, True, 5, 1, 1034); s.pale = .6; pl.hut(s, 1500, 1160, 230, 210); s.pale = .5; pl.field(s, 1040, 1150, 60, 1300, 700, 12); RIDGE(s, [930, 915, 925, 900, 910, 890, 905, 885, 895], .08, 50, 21); s.pale = 1.; s.sky(420, .12, 5); s.ground(1394, 40, 1600, 12, .4); GR(s, ((60, 1.), (1580, 1.))); s.save(folder, 1404, 1438)
def grainsack(s, x, y, w, h):
    """A full sack of coarse cloth, bound at the top. (x, y): the middle of its bottom."""
    P = lambda *q: [(x + p[0] * w, y - p[1] * h, *p[2:]) for p in q]; s.part(P((-.10, .86, 1), (-.20, 1.04, 1), (-.05, .99), (.06, 1.05), (.20, 1.02, 1), (.10, .86, 1)), .16, 2.8, [(P((-.04, .88), (-.09, 1.0)), [1.4, .4]), (P((.04, .88), (.09, 1.0)), [1.4, .4])], .24, 8)
    s.part(P((-.12, .90, 1), (.12, .90, 1), (.12, .84, 1), (-.12, .84, 1)), .5, 2.2, (), .2, 4); s.part(P((-.11, .85, 1), (-.34, .76), (-.48, .54), (-.50, .24), (-.44, .02, 1), (0, -.03), (.44, .02, 1), (.50, .24), (.47, .54), (.33, .76), (.11, .85, 1)), .15, 3.4, [(P((-.06, .84), (-.22, .66), (-.28, .42)), [2.2, 2., .4]), (P((0, .84), (-.03, .66), (.02, .48)), [2., 1.7, .3]), (P((.06, .84), (.22, .66), (.27, .40)), [2.2, 2., .4]), (P((-.40, .12), (-.10, .07), (.30, .11)), [.4, 1.7, .4])], .30, 26)
def uncle_truth_1(folder):
    """Ravikirti reads aloud, and at the end of the row one man covers his mouth with his hand."""
    s = Scene('uncle_truth_1', 1004); k = 1.08; at = (330, 1384); one(s, 'ravikirti', at, k, False, ((-90, -620), (46, -600)), ((106, -640), (190, -720)), (('open', lambda: leaf(s, (at[0] + 64 * k, at[1] - 596 * k), -.12, 1.), 0), 'open'), (.0, -.3), step=.3, seed=1041, head=dict(mouth=4.))
    L = ((700, 1330, .92, 'mangalesha', dict(moustache='up', hat=turban(.9), tone=.1), ('open', 'open')), (990, 1330, .90, 'villager', dict(hat=topknot, moustache='down', beard='short'), ('open', 'open')), (1240, 1330, .92, 'villager', dict(age=1, moustache='down', tone=.06), ('open', 'open')))
    one(s, 'villager', (1480, 1330), .92, True, ((-90, -620), (84, -806)), ((108, -620), (60, -520)), ('open', 'open'), (.0, .1), tilt=6, seed=1048, over=shawl(.18), head=dict(hat=turban(.7), tone=.2, moustache=None), jewel=True)
    for i, (x, y, kk, wh, hd, hs) in enumerate(L): s.pale = .95; one(s, wh, (x, y), kk, True, ((-104, -620), (20, -556 - 20 * (i % 2))), ((108, -630), (30, -540)), hs, (.1, .1), seed=1044 + i, head=hd, over=shawl(.05 + .06 * i), jewel=True, beads=False, pattern=None, skirt=.04)
    s.pale = .55; F = pl.Face(V3(60, 420), V3(1580, 400), V3(1580, 1250), V3(60, 1270)); pl.stones(s, F, 8, keep=.4, seed=6); s.part([(60, 420, 1), (1580, 400, 1), (1580, 1250, 1), (60, 1270, 1)], .10, 3.4, (), .2, 60); s.pale = 1.; s.ground(1394, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def uncle_truth_2(folder):
    """Mangalesha, young, stands in a half finished cave and shows a stone cutter how high the pillar shall be."""
    s = Scene('uncle_truth_2', 1005); one(s, 'mangalesha', (560, 1384), 1.12, False, ((-116, -620), (-40, -520)), ((150, -760), (210, -890)), ('open', 'open'), (.1, .0), tilt=-12, step=.3, seed=1051, head=dict(hat=topknot, moustache='thin', face=dict(mature=-1, jaw=.8)))
    k = 1.0; at = (1000, 1386); one(s, 'villager', at, k, True, ((-108, -610), (-60, -490)), ((106, -640), (170, -700)), (('fist', lambda: mallet(s, (at[0] + 62 * k, at[1] - 470 * k), k), 8), 'open'), (.2, .1), tilt=-14, seed=1052, head=dict(age=1, beard='short'))
    pl.lamp(s, 790, 1390, 300); s.pale = .9; g = np.random.RandomState(5)
    for x, y1, done in ((1330, 1330, 1), (240, 1320, 0)):
        s.part([(x - 70, 330, 1), (x + 74, 330, 1), (x + 62, 480), (x + (66 if done else 92), 760), (x + (60 if done else 120), 1060), (x + (70 if done else 130), y1, 1), (x - (70 if done else 120), y1, 1), (x - (58 if done else 104), 1000), (x - (64 if done else 86), 700), (x - 58, 470)], .16, 3.6, [([(x + g.uniform(-50, 50), 420 + 90 * i), (x + g.uniform(-40, 40), 470 + 90 * i)], [2.4, .4]) for i in range(9)], .32, 26, deco=(lambda x=x: [band(s.P, [(x - 56, yy), (x + 58, yy)], 18, 34, m='flower') for yy in (540, 820)]) if done else None)
    s.pale = .8; s.part([(-20, -30, 1), (1660, -30, 1), (1660, 420, 1), (1560, 380), (1400, 350), (1150, 318), (900, 330), (700, 306), (480, 330), (300, 350), (120, 400), (-20, 470, 1)], .42, 5., [([(x, 120 + 40 * (i % 3)), (x + 30, 200 + 30 * (i % 3)), (x + 24, 290)], [.4, 3., .4]) for i, x in enumerate(range(80, 1600, 110))], .3, 50)
    s.pale = .6; s.part([(-20, 240, 1), (1660, 240, 1), (1660, 1250, 1), (-20, 1270, 1)], .34, 2., [([(x, 520 + 130 * (i % 4)), (x + 40, 560 + 130 * (i % 4))], [2.6, .4]) for i, x in enumerate(range(60, 1600, 46))], .2, 60); s.pale = 1.; s.ground(1396, 40, 1600, 14, .5); s.glow(790, 1060, 330, .55); s.save(folder, 1404, 1438)
def mallet(s, c, k=1.):
    """A stone cutter's hammer in his hand."""
    x, y = c; pl.stick(s, (x - 6 * k, y - 60 * k), (x + 4 * k, y + 130 * k), 8 * k, .4); s.part([(x - 48 * k, y - 118 * k, 1), (x + 44 * k, y - 122 * k, 1), (x + 48 * k, y - 60 * k, 1), (x - 44 * k, y - 56 * k, 1)], .34, 3. * k, [([(x - 34 * k, y - 112 * k), (x - 30 * k, y - 62 * k)], 1.4)], .28, 10)
def uncle_truth_3(folder):
    """Pulakeshin II holds out his hand over a river to one lord on a horse, while a second lord turns his horse for war."""
    s = Scene('uncle_truth_3', 1006); one(s, 'pulakeshin', (380, 1384), 1.12, False, ((-116, -620), (-30, -520)), ((112, -646), (242, -640)), ('open', 'open'), (.1, -.1), step=.6, seed=1061)
    astride(s, 'villager', (950, 1200), .60, True, near=((-108, -622), (0, -630)), far=((112, -634), (230, -640)), hand='fist', legs='stand', tone=.08, hseed=5, seed=1062, over=plates(.2, True), jewel=True, head=dict(hat=turban(.8), tone=.05, moustache='down', beard='short'))
    s.pale = .85; astride(s, 'villager', (1410, 1150), .54, False, near=((-108, -622), (-20, -660)), hand=(420, 330, .06), legs='walk', tone=.34, hseed=9, seed=1063, over=plates(.3, True), shield=True, jewel=True, head=dict(hat=turban(.8), tone=.24, moustache='up'))
    s.pale = .9; river(s, 1210, 1340, 20, 1620, .16, 44); s.pale = .5; s.army(1020, 1180, 1640, 9, 80, .26, flags=2); RIDGE(s, [930, 925, 930, 915, 925, 905, 915, 900, 905], .08, 40, 23); s.pale = 1.; s.sky(460, .12, 11); s.ground(1398, 40, 760, 8, .4); GR(s, ((70, 1.), (640, .8), (1570, .9))); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- the Narmada
def narmada_story_1(folder):
    """Samrat Harsha on his elephant receives the bow of one more king and already looks past him to the south."""
    s = Scene('narmada_story_1', 1101); k = .92; at = (1430, 1384); one(s, 'plainking', at, k, True, ((-60, -590), (96, -560)), ((104, -620), (150, -570)), ('open', 'open'), (.0, .0), lean=20, tilt=16, step=.2, seed=1111, over=shawl(.12), head=dict(hat=topknot, age=1, beard='short')); crowncap(s, (at[0] - 172, at[1] - 540), 1.0, .4)
    onelephant(s, (520, 1370), .84, 'harsha', near=((-110, -270), (10, -220)), far=((116, -280), (176, -200)), tilt=-6, hands=('open', 'open'), driver='northern', seed=1112); s.pale = .5; s.elephant((90, 1040), .30, legs='stand'); s.army(1040, 180, 900, 13, 90, .26, flags=4, foot=.4); s.army(1010, 700, 1620, 16, 60, .22, flags=4); RIDGE(s, [890, 885, 895, 880, 890, 870, 880, 865, 875], .08, 40, 31); s.pale = 1.; s.dust(960, 1060, .16); s.sky(360, .12, 6); s.ground(1392, 40, 1600, 12, .4); GR(s, ((60, 1.), (1080, .8), (1590, 1.))); s.save(folder, 1404, 1438)
def narmada_story_2(folder):
    """On a steep path an elephant tries the ground with one foot, and its driver holds his breath."""
    s = Scene('narmada_story_2', 1102); on = smallelephant(s, (680, 1130), .92, legs='walk', driver='northern', head=dict(moustache='thin'))
    s.rock([(1660, 1480, 1), (1660, 1340, 1), (1460, 1330), (1370, 1290), (1300, 1200), (1236, 1136), (900, 1130), (600, 1134), (300, 1124), (60, 1100), (-20, 1090, 1), (-20, 1480, 1)], .2, 4., 12, 60)
    [soldiers(s, (x, y), kk, sd, False, 'northern') for x, y, kk, sd in ((1540, 1336, .46, 1121),)]; s.pale = .75; s.hill([(-40, 1100), (-20, 640), (80, 500), (240, 430), (330, 520), (420, 700), (520, 900), (600, 1130)], .2, 3.6, 34, 18, 7); s.pale = .55; [s.hill(o, .12, 3., 26, 16, i) for i, o in enumerate(([(700, 1000), (900, 760), (1060, 690), (1240, 760), (1420, 980)], [(1200, 1100), (1380, 800), (1540, 700), (1700, 720)]))]; s.pale = .4; RIDGE(s, [800, 780, 760, 740, 700, 720, 700, 680, 700], .08, 80, 12); s.pale = 1.; pl.tufts(s, [(x, 1160 + 40 * (i % 4)) for i, x in enumerate(range(60, 1000, 70))], 16); s.sky(330, .12, 3); s.save(folder, 1404, 1438)
def narmada_story_3(folder):
    """Pulakeshin II listens to three scouts who point at three clouds of dust, and closes his eyes to think."""
    s = Scene('narmada_story_3', 1103); one(s, 'pulakeshin', (330, 1384), 1.18, False, ((-112, -620), (-30, -520)), ((60, -640), (70, -800)), ('open', 'open'), (.1, .0), tilt=14, step=.3, seed=1131, look_back=False)
    for i, (x, y, kk, fl, f) in enumerate(((720, 1360, .82, False, ((112, -690), (220, -760))), (1030, 1330, .78, False, ((150, -700), (270, -700))), (1340, 1350, .80, False, ((150, -740), (220, -840))))): one(s, 'chalukya2' if i % 2 else 'chalukya', (x, y), kk, fl, ((-104, -620), (-40, -520)), f, ('open', 'point'), (.1, .0), lean=6, tilt=-6, step=.5, seed=1132 + i, shield=False)
    s.pale = .9; river(s, 1090, 1190, 20, 1620, .14, 34); s.pale = .8
    for x, y, r in ((880, 900, 80), (1190, 850, 100), (1500, 890, 84)): [s.P.b([(x + dx - r * v, y - 30 * j), (x + dx, y - 14 - 30 * j), (x + dx + r * v, y - 8 - 30 * j)], [2., 16 - 3 * j, 2.], tone=.34, dry=.9) for j, (dx, v) in enumerate(((0, 1.), (12, .8), (26, .6), (44, .4)))]
    s.P.ink(tone=.5); s.pale = .5; RIDGE(s, [1010, 990, 1000, 970, 985, 960, 980, 955, 965], .12, 90, 33); s.pale = 1.; s.ground(1394, 40, 1600, 12, .4); GR(s, ((60, 1.), (640, .8), (1580, 1.))); s.save(folder, 1404, 1438)
def slab(s, x0, y0, x1, y1, tone=.14):
    """A plain wall of smooth stone."""
    F = pl.Face(V3(x0, y0), V3(x1, y0), V3(x1, y1), V3(x0, y1)); pl.stones(s, F, 5, keep=.8, seed=8); s.part([(x0, y0, 1), (x1, y0 - 8, 1), (x1, y1, 1), (x0, y1, 1)], tone, 3.8, (), .24, 40)
def narmada_truth_1(folder):
    """Ravikirti holds his chisel against a wall, smiles at his own joke and strikes."""
    s = Scene('narmada_truth_1', 1104); k = 1.16; at = (640, 1384); w = lambda x, y: (at[0] + x * k, at[1] + y * k)
    one(s, 'ravikirti', at, k, False, ((-150, -700), (-100, -830)), ((130, -660), (236, -690)), (('fist', lambda: mallet(s, w(-102, -860), k), 8), ('fist', lambda: s.part([(*w(196, -704), 1), (*w(196, -690), 1), (*w(330, -686), 1), (*w(338, -696), 1)], .5, 2.6, (), .26, 5), 9)), (.0, .0), lean=3, step=.5, seed=1141, head=dict(mouth=7.))
    [s.P.f([(1030 + 9 * i, 640 + 22 * i + 9 * (i % 3)), (1034 + 9 * i, 644 + 22 * i + 9 * (i % 3))], 1.8, n=4) for i in range(12)]; s.P.ink(tone=.6); s.pale = .9; slab(s, 1028, 150, 1580, 1350, .16); s.pale = .5; RIDGE(s, [1090, 1080, 1086, 1070, 1078, 1070, 1080, 1070, 1076], .08, 40, 35); s.pale = 1.; pl.pot(s, 280, 1390, 60, .2); s.ground(1394, 40, 1600, 12, .4); GR(s, ((70, 1.),)); s.save(folder, 1404, 1438)
def narmada_truth_2(folder):
    """Three men of Maharashtra stand on a path with crossed spears and do not step aside for a rider of the north."""
    s = Scene('narmada_truth_2', 1105); X = (790, 1080, 1370); f = [((104, -640), (150, -700)), ((104, -640), (120, -690)), ((104, -640), (150, -700))]
    for i, x in enumerate(X): k = .96; sl = (-.40, .40, .06)[i]; one(s, 'villager', (x, 1384 - 8 * (i % 2)), k, True, ((-104, -620), (-36, -520)), f[i], ('open', ('lift', 330, 560, sl)), (.1, .1), seed=1151 + i, head=dict(moustache=('up', 'down', 'thin')[i], tone=(.04, .2, .1)[i], age=int(i == 1)))
    s.pale = .95; astride(s, 'northern', (320, 1340), .80, False, near=((-108, -622), (0, -650)), hand='open', legs='stand', tone=.16, hseed=6, seed=1155, sash=.0, pattern=(46, .8), head=dict(hat='wound', beard='short', tone=.02)); s.pale = 1.; pl.path(s, [(60, 1290), (600, 1350), (1100, 1400), (1620, 1420)], 60, 90); s.pale = .55; pl.tableland(s, [(700, 980), (820, 800), (1300, 790), (1420, 960)], None, 1100, 1100) if False else None
    for x0, x1, y in ((60, 620, 860), (760, 1580, 800)): s.hill([(x0 - 40, 1130), (x0 + 40, y + 90), (x0 + 90, y), (x1 - 100, y - 6), (x1 - 40, y + 80), (x1 + 50, 1130)], .12, 3., 24, 14, int(x0)); s.pale = .4
    RIDGE(s, [900, 890, 900, 880, 890, 870, 880, 870, 880], .08, 60, 37); s.pale = 1.; s.sky(360, .12, 12); s.ground(1396, 40, 1600, 12, .4); GR(s, ((60, 1.), (1590, 1.))); s.save(folder, 1404, 1438)
def narmada_truth_3(folder):
    """Pulakeshin II sits on his horse in the water up to its knees, and on the other bank the hills do not end."""
    s = Scene('narmada_truth_3', 1106); y = 1300; [s.P.b([(x, y + dy), (x + 90, y + dy - 6), (x + 200, y + dy + 2)], [1., 5., 1.], tone=.7, dry=.7) for x, dy in ((250, -16), (420, 10), (560, -20), (700, 6), (860, -14))]; s.P.ink(); s.pale = .95; pl.water(s, 1286, 1438, 20, 1620, .16, 40); s.pale = 1.
    astride(s, 'pulakeshin', (620, 1420), 1.06, False, near=((-108, -622), (0, -640)), hand='fist', legs='stand', tone=.08, hseed=5, tilt=-5, seed=1161); s.pale = .85; river(s, 1130, 1290, 20, 1620, .12, 40); pl.forest(s, 1130, 900, 1620, 60, seed=5)
    for i, (dy, p) in enumerate(((0, .62), (-110, .5), (-210, .4), (-300, .3))): s.pale = p; RIDGE(s, [980 + dy, 950 + dy, 970 + dy, 910 + dy, 940 + dy, 890 + dy, 930 + dy, 880 + dy, 900 + dy], .12, 110, 40 + i)
    s.pale = 1.; s.sky(300, .12, 9); s.save(folder, 1404, 1438)
def narmada_truth_4(folder):
    """A ferryman rests on his pole in the middle of the river, with nobody on either bank."""
    s = Scene('narmada_truth_4', 1107); L, x, y = 760, 760, 1170; k = .92; at = (640, 1130); pole = lambda: pl.stick(s, (at[0] + 176 * k, 300), (at[0] + 158 * k, 1160), 8, .3)
    pl.hull(s, x, y, L, 110, .5, .4, .28, 3); one(s, 'villager', at, k, False, ((-40, -640), (150, -660)), ((110, -640), (168, -740)), ('fist', ('fist', pole, 7)), (.0, .1), lean=9, tilt=12, seed=1171, head=dict(age=1, beard='short'))
    [s.P.b([(xx, yy), (xx + 120, yy - 4), (xx + 260, yy + 3)], [1., 5., 1.], tone=.4, dry=.8) for xx, yy in ((420, 1204), (700, 1222), (1000, 1200))]; s.P.ink(tone=.6); pl.water(s, 1010, 1330, 20, 1620, .13, 70); s.pale = .85; pl.path(s, [(1300, 1350), (1400, 1390), (1560, 1430)], 20, 60); s.pale = .6; pl.forest(s, 1010, 900, 1620, 90, seed=6); pl.babul(s, 230, 1010, 260); s.pale = .45; RIDGE(s, [900, 890, 900, 880, 890, 870, 885, 865, 875], .08, 60, 45); s.pale = 1.; s.sky(340, .12, 4); GR(s, ((80, 1.), (500, .9), (1100, 1.), (1570, 1.)), 1410); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Vatapi
def vatapi_story_1(folder):
    """Pulakeshin II, grey now, lays aside the old sword and takes it up again."""
    s = Scene('vatapi_story_1', 1201); k = 1.22; at = (620, 1330); w = lambda x, y: (at[0] + x * k, at[1] + y * k)
    one(s, 'pulakeshin_old', at, k, False, ((-116, -280), (20, -180)), ((116, -290), (210, -230)), (('fist', lambda: sheathed(s, w(-60, -176), w(330, -262), k), 9), 'open'), (.1, .1), pose='sit', lean=4, tilt=10, seed=1211, sword=False)
    s.part(pl.box(200, 1336, 1060, 1400), .2, 3.6, (), .26, 20, deco=lambda: band(s.P, [(206, 1360), (1054, 1360)], 17, 32, m='flower')); pl.lamp(s, 1500, 1396, 420); s.pale = .8
    def lake(): s.pale = .7; pl.water(s, 850, 930, 1000, 1440, .16, 26); s.pale = .6; s.hill([(980, 850), (1040, 640), (1110, 600), (1180, 700), (1200, 850)], .18, 2.6, 16, 6, 3); s.hill([(1260, 850), (1300, 660), (1390, 590), (1460, 700), (1470, 850)], .16, 2.6, 16, 6, 4); s.pale = .8
    m = s.P.inside([p[:2] for p in pl.box(1050, 480, 1400, 930)]); s.part(pl.box(1010, 930, 1440, 972), .16, 3.2, (), .26, 12); within(s, m, lake); s.done(m); s.part(pl.box(1006, 436, 1444, 934), .14, 3.4, (), .24, 18); s.pale = .55; stonehall(s, (110, 900), 210, 1300); s.pale = 1.; s.ground(1402, 40, 1600, 12, .4); s.glow(1500, 960, 240, .4); s.save(folder, 1404, 1438)
def sheathed(s, a, c, k=1.):
    """A long straight sword in its sheath, held across the knees: a the pommel, c the tip."""
    a, c = V3(*a), V3(*c); d = (c - a) / np.linalg.norm(c - a); n = V3(-d[1], d[0]); L = np.linalg.norm(c - a); q = lambda t, v: tuple(a + d * t * L + n * v * k); s.part([(*q(-.02, -9), 1), q(-.05, 0), (*q(-.02, 9), 1), (*q(.2, 7), 1), (*q(.2, -7), 1)], .3, 2.4 * k, [([q(.02 + .03 * i, -7), q(.02 + .03 * i, 7)], 1.2) for i in range(6)], .24, 6); s.part([(*q(.2, -27), 1), (*q(.235, -25), 1), (*q(.235, 25), 1), (*q(.2, 27), 1)], .28, 2.4 * k, (), .24, 6); s.part([(*q(.235, -15), 1), q(.6, -16), (*q(.96, -13), 1), (*q(1., 0), 1), (*q(.96, 13), 1), q(.6, 16), (*q(.235, 15), 1)], .48, 2.8 * k, [([q(t, -15), q(t, 15)], 1.8) for t in (.27, .29, .6, .62, .92)], .28, 10)
def vatapi_story_2(folder):
    """Paranjothi stands on the plain before Vatapi and measures the two hills with his eyes."""
    s = Scene('vatapi_story_2', 1202); one(s, 'paranjothi', (420, 1384), 1.18, False, ((-116, -610), (-30, -520)), ((112, -650), (70, -760)), ('fist', 'open'), (.1, .0), tilt=-7, step=.4, seed=1221); s.pale = .7; s.army(1230, 1080, 1620, 10, 100, .34, foot=1., flags=1, flip=True); s.pale = .8; oldtown(s, 910, 1270, 1100, 150); s.pale = .75; twohills(s, 1120, 560, 1620, 470, .34, .18, 5, 14);
    s.pale = .4; RIDGE(s, [930, 925, 930, 920, 925, 915, 920, 910, 915], .08, 40, 47); s.pale = 1.; s.sky(420, .12, 8); s.ground(1394, 40, 1600, 14, .4); GR(s, ((60, 1.), (760, .8), (1580, 1.))); s.save(folder, 1404, 1438)
def vatapi_story_3(folder):
    """A boy with a tiny lamp leads Pulakeshin II's men down a gap in the rock by night."""
    s = Scene('vatapi_story_3', 1203); k = .66; at = (1040, 1350); one(s, 'villager', at, k, False, ((-90, -600), (-20, -540)), ((96, -620), (190, -600)), ('open', ('open', lambda: oillamp(s, (at[0] + 226 * k, at[1] - 616 * k), .9), 0)), (.1, .0), step=.8, tilt=4, seed=1231, big=.215, head=dict(hat='child', moustache=None))
    for i, (x, y, kk, wh) in enumerate(((730, 1290, .92, 'chalukya'), (490, 1210, .86, 'chalukya2'), (290, 1130, .78, 'chalukya'))): s.pale = 1. - .06 * i; one(s, wh, (x, y), kk, False, ((-124, -620), (-150, -740)), ((104, -630), (170, -560)), (('spear', 260, .0), 'open'), (.2, .1), lean=5, step=.7, tilt=8, seed=1232 + i)
    s.pale = 1.; s.rock([(-20, 1480, 1), (-20, 1080, 1), (200, 1120), (420, 1200), (640, 1270), (860, 1330), (1240, 1370), (1660, 1390, 1), (1660, 1480, 1)], .3, 4., 10, 50)
    s.pale = .9; s.rock([(1660, 1400, 1), (1240, 1380, 1), (1290, 1100), (1270, 820), (1340, 560), (1320, 300), (1400, -30, 1), (1660, -30, 1)], .5, 4.6, 10, 60); s.rock([(-20, 1100, 1), (-20, -30, 1), (300, -30, 1), (270, 240), (180, 460), (200, 760), (110, 960), (130, 1110, 1)], .5, 4.6, 8, 60)
    s.pale = .7; [pl.fire(s, (x, 1050 + 14 * (i % 2)), .3) for i, x in enumerate((880, 1010, 1130, 1210))]; s.pale = .5; pl.camp(s, 1070, 800, 1260, 5, 50, .12, 5, 0, 0); RIDGE(s, [1010, 1000, 1008, 995, 1000, 990, 1000, 990, 995], .1, 40, 49); s.pale = 1.; s.night(.46, 1090, None, 30, ()); s.glow(at[0] + 240 * k, at[1] - 650 * k, 170, .6); s.save(folder, 1404, 1438)
def oillamp(s, c, k=1.):
    """A tiny lamp of clay with one flame."""
    x, y = c; pl.flame(s, (x + 34 * k, y - 14 * k), 46 * k); s.part([(x - 34 * k, y - 10 * k, 1), (x, y - 6 * k), (x + 42 * k, y - 14 * k, 1), (x + 24 * k, y + 12 * k), (x, y + 18 * k), (x - 24 * k, y + 12 * k)], .34, 2.4 * k, (), .26, 7)
def frombehind(s, at, k, hat='cap', shield=False, seed=1, saffron=0., step=1., hair=.5):
    """A man seen from the back who walks away: bare back, long cloth round the hips, tall cap or tied hair."""
    x, y = at; X = lambda a, b: (x + a * k, y + b * k); P = lambda *q: [(*X(*p[:2]), *p[2:]) for p in q]; ln = 3. * k ** .5
    if shield: s.shield(X(-104, -640), 130 * k, k, .9)
    if hat == 'cap':
        s.part(P((-54, -936, 1), (0, -926), (54, -936, 1), (54, -908, 1), (0, -898), (-54, -908, 1)), 0, ln, (), .18, 8 * k, saffron); s.part(P((-52, -932, 1), (-50, -1000), (-28, -1044), (0, -1054), (28, -1044), (50, -1000), (52, -932, 1), (0, -922)), .08, ln, [(P((v, -930), (v * .9, -990), (v * .4, -1046)), [.4, 1.8, .4]) for v in (-30, 0, 30)], .24, 14 * k, saffron)
    else: s.part(P((-24, -960), (-30, -1004), (0, -1026), (30, -1004), (24, -960), (0, -952)), hair, ln, [(P((v, -960), (v * 1.2, -1010)), [.4, 1.6, .4]) for v in (-14, 0, 14)], .24, 8 * k)
    s.part(P((-46, -850), (-56, -900), (-50, -950), (0, -974), (50, -950), (56, -900), (46, -850), (0, -838)), hair, ln, [(P((v, -960), (v * 1.2, -900), (v * .9, -846)), [.4, 1.8, .4]) for v in (-34, -17, 0, 17, 34)], .24, 14 * k)
    for d in (-1, 1): s.part(P((d * 92, -780), (d * 122, -700), (d * 124, -600), (d * 122, -510), (d * 118, -462), (d * 104, -446), (d * 92, -480), (d * 92, -600), (d * 84, -690)), .12, ln, [(P((d * 100, -610), (d * 112, -600)), [.4, 1.4, .4])], .3, 12 * k)
    s.part(P((-38, -850, 1), (-46, -824), (-96, -796), (-104, -730), (-84, -660), (-70, -560), (-72, -510, 1), (72, -510, 1), (70, -560), (84, -660), (104, -730), (96, -796), (46, -824), (38, -850, 1)), .10, ln, [(P((0, -800), (2, -680), (0, -540)), [.4, 2.2, .4]), (P((-70, -760), (-44, -720), (-30, -660)), [.4, 1.8, .3]), (P((70, -760), (44, -720), (30, -660)), [.4, 1.8, .3]), (P((-50, -600), (-30, -570)), [1.2, .3]), (P((50, -600), (30, -570)), [1.2, .3])], .3, 20 * k)
    s.part(P((-76, -524, 1), (0, -510), (76, -524, 1), (76, -482, 1), (0, -466), (-76, -482, 1)), 0, ln, [(P((-70, -506), (0, -490), (70, -506)), [.4, 1.6, .4])], .2, 8 * k, saffron)
    s.part(P((-74, -486, 1), (-96, -300), (-104, -70, 1), (-30, -52), (40, -66), (106, -44, 1), (98, -300), (74, -486, 1), (0, -470)), .05, ln, [(P((v, -474), (v * 1.2, -280), (v * 1.4, -70)), np.array([.5, 2.6, .5])) for v in (-54, -36, -16, 6, 26, 48)] + [(P((0, -470), (30, -300), (8, -60)), [.6, 3., .6])], .24, 26 * k, 0., deco=lambda: band(s.P, P((-100, -82), (-30, -64), (40, -78), (102, -56)), 8 * k, 14 * k, m='leaf', lw=1.2))
    for d, dy in ((-1, -6), (1, 4 * step)): s.part(P((d * 44 - 20, -70 + dy, 1), (d * 44 + 20, -70 + dy, 1), (d * 44 + 24, -10 + dy), (d * 44 + 18, 6 + dy), (d * 44 - 18, 6 + dy), (d * 44 - 24, -10 + dy)), .10, ln, [(P((d * 44 - 14, -14 + dy), (d * 44, -8 + dy), (d * 44 + 14, -14 + dy)), [.4, 1.4, .4])], .28, 8 * k)
def vatapi_truth_1(folder):
    """Pulakeshin II walks out of the gate at evening with the last of his men, his back to us."""
    s = Scene('vatapi_truth_1', 1204); frombehind(s, (820, 1390), 1.08, 'cap', False, 1, .5)
    for i, (x, y, kk) in enumerate(((560, 1330, .84), (1100, 1334, .84), (380, 1280, .72), (1290, 1286, .72))): s.pale = 1. - .05 * i; d = 1 if x > 800 else -1; s.spear((x + d * 106 * kk, y - 1080 * kk), (x + d * 118 * kk, y - 20), 5 * kk, 100 * kk); frombehind(s, (x, y), kk, 'hair', i % 2 == 0, 2 + i, 0., (-1) ** i)
    s.pale = 1.; k_ = s.pale
    for a, c, d in ((-20, 190, 1), (1450, 1660, -1)): F = pl.Face(V3(a, -20), V3(c, -20), V3(c, 1390), V3(a, 1390)); pl.stones(s, F, 11, keep=.8, seed=4 + d); s.part(pl.box(a, -20, c, 1390), .36, 4.6, (), .3, 40); s.part(pl.box(a - 20, 1330, c + 26 * d if d > 0 else c, 1396), .3, 4., (), .26, 14)
    s.part([(-20, -20, 1), (1660, -20, 1), (1660, 150, 1), (-20, 150, 1)], .40, 4.6, [([(80 + 210 * i, 30), (190 + 210 * i, 34)], [.4, 2., .4]) for i in range(8)], .3, 30, deco=lambda: band(s.P, [(0, 118), (1640, 118)], 26, 46, m='flower')); [s.part([(x, 150, 1), (x + d * 130, 150, 1), (x + d * 110, 196), (x + d * 40, 230), (x, 300, 1)], .32, 4., (), .3, 16) for x, d in ((190, 1), (1450, -1))]
    s.pale = .7; pl.path(s, [(820, 1020), (820, 1100), (820, 1240), (820, 1420)], 40, 480); s.dust(880, 1010, .5); s.pale = .5; [s.P.b([(x - 160, y), (x, y - 14), (x + 180, y + 4)], [2., 18., 2.], tone=.3, dry=.9) for x, y in ((600, 950), (820, 920), (1040, 946), (740, 890), (930, 880))]; s.P.ink(tone=.5); RIDGE(s, [1010, 1005, 1010, 1000, 1006, 1000, 1008, 1000, 1004], .08, 30, 51); s.pale = 1.; within(s, s.y < 990, lambda: s.glow(820, 990, 420, .5)); s.ground(1398, 200, 1440, 10, .4); s.save(folder, 1404, 1438)
def vatapi_truth_2(folder):
    """Vikramaditya walks through the open gate of Vatapi and lays his hand on the doorpost of his father's house, while people come out of their doors."""
    s = Scene('vatapi_truth_2', 1205); one(s, 'vikramaditya', (620, 1384), 1.14, False, ((-116, -620), (-30, -520)), ((112, -670), (222, -760)), ('open', 'open'), (.1, -.3), step=.6, tilt=-5, seed=1251, shield=True)
    s.part(pl.box(872, 300, 944, 1390), .30, 4., [([(896, 340), (892, 1360)], [.4, 1.6, .4]), ([(922, 340), (924, 1360)], [.4, 1.6, .4])], .3, 20, deco=lambda: [band(s.P, [(876, y), (940, y)], 18, 34, m='flower') for y in (420, 800, 1200)]); s.part(pl.box(944, 300, 1130, 1390), .72, 3.4, (), .2, 30); s.part(pl.box(1130, 300, 1200, 1390), .30, 4., [([(1164, 340), (1162, 1360)], [.4, 1.6, .4])], .3, 20); s.part(pl.box(820, 226, 1250, 304), .3, 4., (), .28, 20, deco=lambda: band(s.P, [(828, 264), (1242, 264)], 24, 44, m='leaf')); F = pl.Face(V3(1200, 304), V3(1640, 304), V3(1640, 1380), V3(1200, 1380)); one(s, 'villagewife', (1370, 1386), .90, True, ((-88, -640), (40, -700)), ((92, -640), (150, -700)), ('open', 'open'), (.1, .1), tilt=-6, seed=1252); one(s, 'villager', (1540, 1384), .92, True, ((-104, -620), (30, -560)), ((108, -630), (150, -760)), ('open', 'open'), (.1, .1), seed=1253, head=dict(age=1)); pl.stones(s, F, 9, keep=.4, seed=7); s.part(pl.box(1200, 304, 1660, 1380), .14, 3.4, (), .22, 40)
    s.pale = .85; one(s, 'villagewife', (180, 1290), .66, False, ((-88, -640), (0, -700)), ((92, -640), (150, -700)), ('open', 'open'), (.1, .1), seed=1254); one(s, 'villager', (330, 1280), .56, False, ((-90, -640), (-160, -740)), ((92, -640), (150, -760)), ('open', 'open'), (.1, .1), seed=1255, big=.215, head=dict(hat='child', moustache=None)); s.pale = .7; pl.hut(s, 150, 1190, 280, 260, 'thatch'); s.pale = .5; oldtown(s, 360, 860, 1110, 110); twohills(s, 1110, -40, 900, 440, .3, .18, 8); s.pale = 1.; s.ground(1396, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def vatapi_truth_3(folder):
    """On one side a cutter in a cave, on the other a cutter at a boulder by the sea; both blow the dust away in the same way."""
    s = Scene('vatapi_truth_3', 1206); g = np.random.RandomState(3)
    for at, fl, sd, hd in (((330, 1384), False, 1261, dict(hat=topknot, moustache='down')), ((1310, 1384), True, 1262, dict(hat=turban(.8, False), moustache='up', tone=.16))):
        d = -1 if fl else 1; k = .98; w = lambda x, y: (at[0] + d * x * k, at[1] + y * k); one(s, 'villager', at, k, fl, ((-108, -610), (0, -500)), ((112, -640), (178, -590)), (('fist', lambda: mallet(s, w(2, -480), .9 * k), 8), ('fist', lambda: s.part([(*w(150, -650), 1), (*w(168, -654), 1), (*w(204, -500), 1), (*w(192, -496), 1)], .5, 2.4, (), .26, 5), 8)), (.2, .4), lean=9, tilt=6, step=.4, seed=sd, head=hd)
        for j in range(3): s.P.b([w(196, -826 + 22 * j), w(236, -820 + 26 * j), w(276, -800 + 34 * j)], [1., 6., 1.], tone=.22, dry=.9)
        [s.P.f([w(214 + 10 * i, -800 + 12 * (i % 5)), w(217 + 10 * i, -797 + 12 * (i % 5))], 1.7, n=4) for i in range(9)]; s.P.ink(tone=.6)
    s.part([(620, 1390, 1), (640, 1100), (618, 820), (650, 560), (600, 400), (440, 320), (260, 300), (100, 340), (-20, 380, 1), (-20, -30, 1), (760, -30, 1), (790, 300), (770, 700), (796, 1100), (780, 1390, 1)], .34, 4.6, [([(660 + 10 * (i % 4), 420 + 84 * i), (720 + 8 * (i % 3), 450 + 84 * i)], [2.6, .4]) for i in range(11)] + [([(80 + 90 * i, 120 + 30 * (i % 3)), (110 + 90 * i, 200 + 20 * (i % 3))], [2.8, .4]) for i in range(7)], .3, 50); s.pale = .7; s.part([(-20, 380, 1), (100, 340), (260, 300), (440, 320), (600, 400), (650, 560), (620, 1290, 1), (-20, 1300, 1)], .22, 2., [([(40 + 50 * i, 480 + 150 * (i % 5)), (70 + 50 * i, 520 + 150 * (i % 5))], [2.2, .4]) for i in range(12)], .2, 50)
    s.pale = .95; s.rock([(822, 1398, 1), (826, 1220), (850, 1000), (900, 850), (980, 790), (1050, 812), (1096, 930), (1116, 1130), (1124, 1398, 1)], .2, 4., 5, 50); s.pale = .7; pl.waves(s, 1150, 1100, 1620, 26, 4, 60); s.pale = .6; pl.water(s, 1010, 1120, 1080, 1620, .12, 24); s.pale = 1.; s.ground(1396, 40, 1600, 12, .4); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Rani Naiki Devi: Kasahrada, 1178
def gujarathall(s, xs, y0=230, y1=1300, tone=.12):
    """Slender carved pillars of Gujarat, a flowing arch between them."""
    pl.arcade(s, xs, y0, 26, 190, tone, 3., 'cusp', 7, 60); [pl.pillar(s, x, y0, y1, 28, 'mughal', tone, 3., 0) for x in xs]
def kasahrada_story_1(folder):
    """Rani Naiki Devi sits beside the throne of her small son and holds his hand under her cloth, so that nobody sees it."""
    s = Scene('kasahrada_story_1', 1301); k = .74; at = (980, 1190); one(s, 'mularaja', at, k, True, ((-90, -280), (-10, -210)), ((104, -270), (190, -180)), ('open', 'open'), (.1, .1), pose='sit', tilt=-3, seed=1311)
    s.part([(700, 1170, 1), (770, 1100), (860, 1070), (900, 1100), (880, 1160), (800, 1220), (720, 1240, 1)], .0, 3., [([(716, 1210), (790, 1160), (880, 1096)], [.4, 2.2, .4]), ([(726, 1230), (800, 1190), (870, 1140)], [.4, 1.8, .4])], .18, 16)
    one(s, 'naikidevi', (560, 1300), 1.16, False, ((-100, -270), (10, -200)), ((100, -280), (176, -160)), ('open', 'open'), (.1, .1), pose='sit', seed=1312); s.part(pl.box(300, 1306, 800, 1370), .18, 3.6, (), .24, 20, deco=lambda: band(s.P, [(306, 1330), (794, 1330)], 16, 30, m='leaf')); s.part(pl.box(810, 1196, 1180, 1270), .24, 3.6, (), .24, 20, deco=lambda: band(s.P, [(816, 1230), (1174, 1230)], 18, 34, m='flower')); [s.part([(x - 24, 1270, 1), (x + 24, 1270, 1), (x + 18, 1320), (x + 30, 1392, 1), (x - 30, 1392, 1), (x - 18, 1320)], .3, 3.2, (), .26, 10) for x in (850, 1140)]
    s.part([(850, 1196, 1), (840, 860), (880, 780), (995, 730), (1110, 780), (1150, 860), (1140, 1196, 1)], .10, 3.2, (), .22, 24, 0., pattern=(54, .9), deco=lambda: band(s.P, [(862, 1190), (854, 872), (892, 798), (995, 752), (1098, 798), (1136, 872), (1128, 1190)], 13, 24, m='leaf')); s.pale = .6; one(s, 'gujarati', (1430, 1330), .86, True, ((-90, -620), (20, -570)), ((100, -620), (20, -550)), ('open', 'open'), (.1, .1), lean=9, tilt=10, seed=1313); gujarathall(s, (150, 700, 1290, 1570)); s.pale = 1.; s.ground(1396, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def kasahrada_story_2(folder):
    """Muhammad of Ghor lets his thirsty horse smell at an empty leather bag and looks to the south."""
    s = Scene('kasahrada_story_2', 1302); k = 1.10; at = (980, 1384); w = lambda x, y: (at[0] - x * k, at[1] + y * k); one(s, 'ghori', at, k, True, ((-116, -620), (-40, -520)), ((112, -630), (200, -600)), ('open', ('fist', lambda: waterbag(s, w(214, -560), .9), 7)), (.1, .1), look_back=True, step=.3, seed=1321, sword=True)
    s.horse((440, 1376), .98, False, legs='stand', tone=.10, seed=6); s.pale = .85; [one(s, wh, (x, 1310), .72, False, seed=1322 + i, step=.4) for i, (x, wh) in enumerate(((1290, 'ghorman'), (1480, 'ghormail')))]; s.pale = .5; s.army(1060, 60, 700, 9, 80, .26, flags=2); s.pale = .7
    [s.P.b([(x, y), (x + w_ * .4, y - h), (x + w_, y + 4)], [1., 4., 1.], tone=.5, dry=.8) for x, y, w_, h in ((40, 1160, 560, 40), (640, 1120, 640, 50), (1100, 1170, 520, 36), (300, 1220, 500, 24))]; s.P.ink(tone=.5); s.pale = .4; RIDGE(s, [1010, 1000, 1008, 995, 1002, 990, 1000, 985, 992], .06, 40, 53, 6); s.pale = 1.; s.sky(330, .12, 14); s.ground(1396, 40, 1600, 14, .35); s.save(folder, 1404, 1438)
def waterbag(s, c, k=1.):
    """An empty leather bag: flat, creased, hanging from its neck."""
    x, y = c; P = lambda *q: [(x + p[0] * k, y + p[1] * k, *p[2:]) for p in q]; s.part(P((-16, -30, 1), (16, -30, 1), (14, 10), (50, 60), (62, 150), (34, 214), (-20, 220), (-54, 160), (-44, 60), (-14, 10)), .4, 3., [(P((-8, 14), (-20, 90), (-34, 170)), [.5, 2.4, .5]), (P((6, 14), (14, 100), (4, 200)), [.5, 2.6, .5]), (P((20, 30), (40, 110), (34, 180)), [.4, 2., .4])], .3, 18)
def kasahrada_story_3(folder):
    """The narrow way lies empty in the evening light, and one scout of Rani Naiki Devi lays his hand on the ground to listen."""
    s = Scene('kasahrada_story_3', 1303); k = 1.06; at = (430, 1384); one(s, 'bhil', at, k, False, ((-116, -350), (-150, -240)), ((126, -300), (246, -30)), ('open', 'open'), (.1, .6), pose='kneel', lean=26, tilt=22, seed=1331, skirt=.12, quiver=True, head=dict(hat='bare', moustache=None, face=dict(mature=-1))); bow_ = (at[0] - 156 * k, at[1] - 240 * k)
    s.pale = .9; s.hill([(980, 1400), (1060, 1120), (1100, 860), (1190, 620), (1330, 420), (1500, 330), (1720, 300)], .22, 4., 44, 30, 6); s.hill([(-60, 1180), (-20, 700), (90, 520), (230, 480), (380, 640), (520, 860), (640, 1130)], .2, 4., 40, 24, 9); s.pale = .8; pl.path(s, [(840, 960), (800, 1050), (860, 1170), (760, 1290), (840, 1420)], 26, 200); s.pale = .7; river(s, 930, 970, 640, 1060, .14, 14); s.pale = .5; s.hill([(480, 960), (620, 700), (760, 560), (900, 540), (1040, 660), (1180, 900)], .12, 3., 30, 16, 14); s.pale = 1.; within(s, s.y < 900, lambda: s.glow(830, 560, 380, .42)); s.ground(1396, 40, 1600, 12, .4); GR(s, ((60, 1.), (980, .9), (1580, 1.))); s.save(folder, 1404, 1438)
def kasahrada_story_4(folder):
    """The lord of Abu lies in the leaves above a narrow road, a finger on his lips; the other lords wait below on their horses, and Rani Naiki Devi lifts her son up to her on the elephant."""
    s = Scene('kasahrada_story_4', 1304); k = .84; one(s, 'abu', (290, 812), k, False, ((-112, -340), (-60, -230)), ((70, -380), (96, -556)), ('open', 'point'), (.1, .0), pose='kneel', lean=8, tilt=6, seed=1341)
    s.rock([(-20, 1480, 1), (-20, 820, 1), (90, 790), (260, 786), (480, 800), (600, 860), (640, 1000), (690, 1200), (720, 1480, 1)], .24, 4.4, 9, 60); pl.bush(s, 90, 830, 130, 130); pl.bush(s, 540, 880, 110, 110)
    x, y, K = 1060, 1376, .58; on = s.mount((x, y), K); a = on((585, 70)); m = .62; one(s, 'mularaja', (a[0] + 96 * m, a[1] - 60 * m), .40, False, ((-92, -300), (-120, -400)), ((96, -300), (120, -400)), ('open', 'open'), (.0, .0), pose='sit', seed=1342); one(s, 'naikidevi', (a[0] - 10, a[1] - 4), m, False, ((-60, -270), (90, -300)), ((104, -270), (170, -260)), ('open', 'open'), (.0, .0), pose='sit', seed=1343); s.part([(*on((430, 62)), 1), (*on((760, 62)), 1), (*on((754, 120)), 1), (*on((440, 120)), 1)], .10, 3.2, (), .2, 8, deco=lambda: band(s.P, [on((438, 92)), on((752, 92))], 16 * K, 26 * K, m='leaf')); b = on((842, 206)); one(s, 'gujarati', (b[0], b[1] - 4), .5 * K / .9, False, ((100, -190), (170, -196)), None, ('fist', None), (0., 0.), pose='sit', lean=8, seed=1344, over=None); s.elephant((x, y), K, legs='stand')
    s.pale = .9; [horseman(s, 'kirtipala', (xx, yy), kk, True, legs='stand', hand=(380, 300, .0), tone=t, hseed=h, seed=1345 + i, shield=bool(i), head=dict(tone=.10 + .12 * i, moustache=mo, face=dict(jaw=.5 - i))) for i, (xx, yy, kk, t, h, mo) in enumerate(((1470, 1300, .48, .08, 5, 'up'), (1560, 1230, .42, .3, 9, 'down')))]; s.pale = .8; pl.mango(s, 60, 790, 760); s.pale = .5; s.hill([(520, 1120), (700, 760), (860, 560), (1040, 470), (1260, 520), (1460, 720), (1700, 1000)], .13, 3., 34, 24, 15); s.pale = 1.; s.ground(1396, 700, 1600, 9, .4); GR(s, ((780, 1.), (1590, 1.))); s.save(folder, 1404, 1438)
def kasahrada_truth_1(folder):
    """Soldiers of Ghor lead their tired horses back into the desert; Muhammad walks among them and does not speak."""
    s = Scene('kasahrada_truth_1', 1305); one(s, 'ghori', (1130, 1384), 1.08, False, ((-112, -620), (-60, -500)), ((104, -630), (110, -500)), ('open', 'open'), (.1, .1), lean=4, tilt=20, step=.6, seed=1351, sword=True)
    k = .86; one(s, 'ghorman', (800, 1370), k, False, ((-120, -610), (-150, -480)), ((104, -630), (150, -520)), ('fist', 'open'), (.1, .1), lean=7, tilt=14, step=.8, seed=1352); s.horse((280, 1376), .80, False, legs='walk', tone=.2, seed=8, cloth=True, reins=(800 - 150 * k, 1370 - 480 * k)); s.pale = .85; one(s, 'ghormail', (1440, 1310), .74, False, ((-120, -610), (-90, -500)), ((104, -630), (150, -520)), ('open', 'open'), (.1, .1), lean=7, tilt=12, step=.8, seed=1353)
    s.pale = .7; [s.P.b([(x, y), (x + w_ * .4, y - h), (x + w_, y + 4)], [1., 4., 1.], tone=.5, dry=.8) for x, y, w_, h in ((900, 1130, 620, 44), (60, 1160, 560, 30), (500, 1200, 520, 22))]; s.P.ink(tone=.5); s.pale = .45; s.hill([(-60, 1130), (60, 860), (200, 740), (340, 800), (460, 720), (600, 900), (760, 1100)], .12, 3., 28, 16, 16); s.pale = 1.; s.sky(420, .12, 17); s.ground(1396, 40, 1600, 14, .36); s.save(folder, 1404, 1438)
def kasahrada_truth_2(folder):
    """A teller of tales sets a doll of a boy on his knee, and the listeners bend forward."""
    s = Scene('kasahrada_truth_2', 1306); k = 1.18; at = (430, 1370); w = lambda x, y: (at[0] + x * k, at[1] + y * k); one(s, 'gujarati', at, k, False, ((-112, -290), (40, -210)), ((116, -300), (200, -330)), (('open', lambda: doll(s, w(96, -120), 1.05 * k), 0), 'open'), (.1, .0), pose='sit', lean=5, tilt=4, seed=1361, head=dict(age=1, beard='full', mouth=4.))
    for i, (x, y, kk, wh, hd) in enumerate(((960, 1376, .82, 'gujarati', dict(tone=.14)), (1220, 1380, .82, 'villagewife', {}), (1460, 1376, .84, 'gujarati', dict(moustache='up', tone=.0)), (1100, 1290, .60, 'villager', dict(hat='child', moustache=None)), (1350, 1290, .74, 'villagewife', dict(tone=.2)))): s.pale = 1. if i < 3 else .85; one(s, wh, (x, y), kk, True, ((-104, -240), (0, -190)), ((104, -240), (160, -170)), ('open', 'open'), (.1, .1), pose='sit', lean=11, tilt=-2, seed=1362 + i, head=hd, **(dict(big=.215) if i == 3 else {}))
    s.pale = .34; onelephant(s, (980, 800), .40, 'naikidevi', near=((-70, -260), (90, -230)), far=((110, -240), (170, -200)), hands=('open', 'open'), driver='gujarati', seed=1370, legs='walk'); s.P.b([(760, 850), (1000, 830), (1300, 850)], [1., 10., 1.], tone=.2, dry=.9); s.P.ink(tone=.4); s.pale = .8; pl.banyan(s, 130, 1290, 1160) if False else None; s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); GR(s, ((60, 1.), (720, .7), (1590, 1.))); s.save(folder, 1404, 1438)
def doll(s, c, k=1.):
    """A doll of cloth and wood: a boy with a little crown."""
    x, y = c; P = lambda *q: [(x + p[0] * k, y + p[1] * k, *p[2:]) for p in q]; s.part(P((-20, -138, 1), (-22, -164, 1), (-10, -152), (0, -170, 1), (10, -152), (22, -164, 1), (20, -138, 1)), 0, 2.2, (), .2, 5, .5); s.part(P((-20, -140), (-24, -118), (-14, -98), (0, -92), (14, -98), (24, -118), (20, -140)), .10, 2.4, [(P((-9, -120), (-7, -120)), 2.6), (P((9, -120), (11, -120)), 2.6), (P((-6, -106), (0, -103), (7, -106)), [.4, 1.4, .4])], .22, 7)
    for d in (-1, 1): s.part(P((d * 16, -88), (d * 44, -64), (d * 52, -44), (d * 42, -38), (d * 18, -62)), .16, 2.2, (), .24, 6); s.part(P((d * 5, -26, 1), (d * 24, -26, 1), (d * 22, 6), (d * 26, 16), (d * 6, 16)), .3, 2.2, (), .24, 6)
    s.part(P((-18, -92, 1), (18, -92, 1), (22, -60), (34, -20, 1), (-34, -20, 1), (-22, -60)), .10, 2.4, [(P((v, -50), (v * 1.5, -22)), [.4, 1.3, .4]) for v in (-14, 0, 14)], .24, 10)
def kasahrada_truth_3(folder):
    """Rani Naiki Devi looks at a map by night while her son sleeps with his head on her lap."""
    s = Scene('kasahrada_truth_3', 1307); k = 1.22; at = (660, 1330); w = lambda x, y: (at[0] + x * k, at[1] + y * k)
    # the boy lies on his side, his head on her knee
    b = (900, 1262); H = s.head((b[0] + 50, b[1] - 24), .215, -1.25, False, 'child', None, seed=1372)
    s.part([(b[0] + 34, b[1] - 60, 1), (b[0] + 90, b[1] - 92), (b[0] + 190, b[1] - 84), (b[0] + 310, b[1] - 66), (b[0] + 420, b[1] - 40), (b[0] + 470, b[1] + 20), (b[0] + 470, b[1] + 120, 1), (b[0] + 110, b[1] + 124, 1), (b[0] + 60, b[1] + 60), (b[0] + 24, b[1] + 6)], .12, 3.2, [([(b[0] + 100 + 52 * i, b[1] - 70), (b[0] + 130 + 52 * i, b[1] + 10), (b[0] + 110 + 54 * i, b[1] + 100)], [.4, 2.2, .4]) for i in range(7)], .24, 30, pattern=(50, .9))
    one(s, 'naikidevi', at, k, False, ((-100, -280), (-40, -200)), ((100, -280), (210, -160)), ('open', 'open'), (.1, .4), pose='sit', lean=6, tilt=14, seed=1371, mail=False, coat=.03)
    s.part([(240, 1290, 1), (560, 1270, 1), (590, 1392, 1), (200, 1396, 1)], .02, 2.8, [([(280, 1376), (330, 1340), (420, 1346), (540, 1300)], [.6, 1.8, .6]), ([(360, 1300), (400, 1330), (470, 1376)], [.5, 1.4, .5]), ([(290, 1320), (310, 1306), (330, 1320)], [.6, 1.8, .6]), ([(470, 1320), (490, 1304), (512, 1318)], [.6, 1.8, .6])], .14, 14); pl.lamp(s, 170, 1300, 420); pl.carpet(s, 80, 1580, 1330, 1420); s.pale = .55; gujarathall(s, (90, 640, 1180, 1590), 230, 1240); s.pale = 1.; s.night(.34, 1240, None, 0, ((170, 880, 460),)); s.glow(170, 880, 330, .5); s.save(folder, 1404, 1438)
def kasahrada_truth_4(folder):
    """An old gardener of the palace sets a small lamp on an empty balcony."""
    s = Scene('kasahrada_truth_4', 1308); k = 1.12; at = (560, 1384); w = lambda x, y: (at[0] + x * k, at[1] + y * k); oillamp(s, w(262, -560), 1.5); one(s, 'villager', at, k, False, ((-60, -600), (110, -560)), ((112, -620), (214, -560)), ('open', 'open'), (.0, .0), lean=9, tilt=14, step=.4, seed=1381, dress='dhoti', head=dict(age=1, beard='full'))
    y = w(0, -534)[1]; s.part(pl.box(740, y, 1660, y + 44), .16, 3.6, (), .26, 14, deco=lambda: band(s.P, [(746, y + 22), (1656, y + 22)], 12, 24, m='leaf')); [s.part([(x - 14, y + 44, 1), (x + 14, y + 44, 1), (x + 26, y + 150), (x + 14, y + 250), (x + 24, 1330, 1), (x - 24, 1330, 1), (x - 14, y + 250), (x - 26, y + 150)], .14, 3., (), .28, 10) for x in range(790, 1660, 110)]; s.part(pl.box(740, 1330, 1660, 1396), .18, 3.6, (), .26, 14)
    s.pale = .8; pl.pillar(s, 1480, 210, y, 34, 'mughal', .16, 3.2, 0); pl.pillar(s, 180, 210, 1390, 34, 'mughal', .16, 3.2, 0); s.part(pl.box(-20, 130, 1660, 210), .18, 3.4, (), .26, 18, deco=lambda: band(s.P, [(0, 170), (1640, 170)], 20, 38, m='flower')); s.pale = .6; town(s, 640, 1640, 960, 90, 9, .16, 9, 2); s.pale = 1.; s.ground(1400, 40, 740, 6, .4); s.night(.42, 980, (880, 340, 44), 30, ()); c = w(262, -560); s.glow(c[0] + 50, c[1] - 50, 230, .55); s.save(folder, 1404, 1438)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
