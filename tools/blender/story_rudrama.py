#!/usr/bin/env python3
"""Story drawings of Rani Rudrama Devi: Orugallu (about 1262), Warangal (about 1268 to 1270), Chandupatla (1289).

    OVER=1.5 python3 tools/blender/story_rudrama.py <folder> <names…>

No likeness of hers is sure: two stones at Bollikunta are said to show her. Her face, and all other faces here, are ours. She wears a king's knot of hair, a short coat, a long cloth, a shawl and a straight sword."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3, unit
from story_drawings import WHO, within, town
from story_ancient import one, turban, topknot, shawl, cloak, longsword, highcap, onelephant, earring
from story_early import stonehall, oillamp
from story_akbar import GR, foot_, end, bank, bundle
from story_prithviraj import mounted, saddle, hillfort
from story_hammir import far_, lowtable, spearman
from story_bajirao import spear_
from story_lachit import G, straight, earth
import story_chandragupta          # the children


# ---------------------------------------------------------------- people
def kingknot(hair=.45, jewel=True):
    """Hair tied up high in a knot under a jewelled band, as a king wears it. hair: how dark."""
    def draw(s, H, tone, saffron, lw, b, f):
        earring(s, H, lw); q = sp([(512, 640), (600, 560), (720, 508), (866, 492)], 40); jewel and band(H, q[::4], 13, 26, m='stud', lw=1.5); H.ink()
        s.part([(*(q[0] - (0, 17)), 1), *map(tuple, q[8:-4:8] - (0, 17)), (*(q[-1] - (0, 17)), 1), (*(q[-1] + (0, 17)), 1), *map(tuple, q[-8:4:-8] + (0, 17)), (*(q[0] + (0, 17)), 1)], 0, 2. * lw, (), .16, 10, saffron, H)
        s.part([(566, 322, 1), (640, 290), (716, 316, 1), (718, 346, 1), (640, 326), (570, 352, 1)], 0, 1.8 * lw, (), .16, 8, saffron, H)
        lw *= .5 if hair < .2 else 1.          # white hair: fine lines only
        s.part([(576, 326), (540, 260), (566, 196), (644, 170), (716, 200), (740, 262), (708, 322), (640, 298)], hair, 2.6 * lw, [([(604, 312), (590, 246), (640, 186)], [.5, 2., .4]), ([(646, 300), (656, 236), (650, 180)], [.4, 1.8, .4]), ([(690, 308), (708, 246), (680, 194)], [.5, 2., .4])], .3, 16, 0, H)
        hair > .2 and H.hairs([(620, 340), (520, 430), (490, 560), (520, 640)], [(740, 340), (840, 404), (870, 470), (860, 490)], 110, 2.2, stray=6); H.ink()
        s.part([(516, 636), (476, 540), (500, 420), (590, 346), (710, 336), (826, 382), (870, 474), (720, 498), (600, 548)], hair + .04, 2.2 * lw, [([(530, 600), (520, 480), (610, 370)], [.4, 1.7, .4]), ([(600, 540), (600, 440), (670, 352)], [.4, 1.7, .4]), ([(740, 494), (730, 420), (716, 350)], [.4, 1.6, .4]), ([(840, 470), (800, 410), (736, 346)], [.4, 1.5, .4])], .22, 16, 0, H)
        s.part([(560, 620), (512, 640), (500, 740), (516, 830), (554, 800), (578, 710)], hair, 1.6 * lw, [([(540, 640), (526, 730), (538, 810)], [.4, 1.6, .3])], .2, 8, 0, H)
    return draw
RU = dict(nose=.2, hook=.1, brow=.4, chin=.5, jaw=.5, lip=.1, eye=.4, skin=.5)
KA = dict(nose=.1, jaw=.2, skin=.8)
Q = dict(dress='sari', coat=.12, skirt=.04, pattern=(56, .8), jewel=True, belt=True, sword=longsword, over=shawl(.05, .5))
WHO.update(
    rudrama=dict(Q, head=dict(hat=kingknot(), moustache=None, saffron=.0, face=dict(RU, mature=.3))),
    rudramagirl=dict(dress='sari', coat=.12, skirt=.04, jewel=False, head=dict(hat=kingknot(jewel=False), moustache=None, face=dict(RU, jaw=-.2, chin=.2, mature=-1.))),
    rudramaold=dict(Q, coat=.05, over=shawl(.03, .5), head=dict(hat=kingknot(.05), moustache=None, age=1, face=dict(RU, mature=1., skin=.3))),
    ganapati=dict(dress='dhoti_long', skirt=.05, jewel=True, sash=.3, over=shawl(.10), sword=longsword, head=dict(hat=highcap, moustache='down', age=1, tone=.10, face=dict(RU, nose=.4, hook=.3, mature=1.))),
    kaka=dict(dress='dhoti', skirt=.14, jewel=False, shield=True, head=dict(hat=turban(.0, False), moustache='down', tone=.12, face=dict(KA))), kaka2=dict(dress='kilt', coat=.22, skirt=.20, studs=True, barelegs=True, belt=True, sash=.0, head=dict(hat=turban(.0, False), moustache='thin', tone=.04, face=dict(KA, nose=-.2, jaw=-.3))),
    lord1=dict(dress='dhoti_long', skirt=.08, jewel=True, over=shawl(.16), sword=longsword, head=dict(hat=turban(.9), moustache='up', tone=.10, face=dict(nose=.0, hook=.1, brow=.6, chin=.4, jaw=1., mature=.3, skin=.6))),
    lord2=dict(dress='dhoti_long', skirt=.03, jewel=True, over=shawl(.05), sword=longsword, head=dict(hat=turban(.7), moustache='down', beard='short', age=1, tone=.03, face=dict(nose=.6, hook=.5, brow=.3, chin=.2, jaw=-.5, mature=1., skin=.3))),
    lord3=dict(dress='dhoti_long', skirt=.14, jewel=True, over=shawl(.26), sword=longsword, head=dict(hat=turban(.0), moustache='thin', tone=.24, face=dict(nose=-.2, hook=-.2, brow=.0, chin=.5, jaw=.1, eye=.3, mature=-.6, skin=.8))),
    mahadeva=dict(dress='dhoti_long', skirt=.04, jewel=True, beads=True, sash=.3, over=shawl(.06), head=dict(hat=highcap, moustache='up', tone=.06, saffron=.0, face=dict(nose=.5, hook=.4, brow=.1, chin=.2, jaw=.8, eye=.2, mature=.3, skin=.1))),
    dev=dict(coat=.16, skirt=.14, studs=True, braids=False, belt=True, sash=.0, head=dict(hat='wound', moustache='down', tone=.10, face=dict(nose=.2, skin=.4))), dev2=dict(dress='kilt', coat=.08, skirt=.08, studs=True, braids=False, barelegs=True, belt=True, sash=.0, head=dict(hat='wound', moustache='thin', tone=.02, face=dict(nose=-.3, jaw=-.4, skin=.5))),
    youngman=dict(dress='dhoti', skirt=.05, jewel=False, head=dict(hat=topknot, moustache=None, face=dict(nose=-.1, hook=-.2, brow=.2, chin=.3, jaw=-.2, mature=-.7, skin=.9))),
    latewriter=dict(dress='dhoti_long', skirt=.03, jewel=False, over=shawl(.10), head=dict(hat='wound', moustache='down', tone=.05, face=dict(nose=.7, hook=.3, brow=.0, chin=-.2, jaw=-.7, eye=.5, mature=.5, skin=.2))),
    singer=dict(dress='dhoti', skirt=.10, jewel=False, sash=.4, over=shawl(.14), head=dict(hat='wound', moustache='up', tone=.10, saffron=.3, face=dict(nose=.3, brow=-.1, chin=.1, jaw=.3, eye=.6, mature=.1, skin=.5))),
    poet1=dict(dress='dhoti_long', skirt=.02, jewel=False, over=shawl(.04), head=dict(hat=topknot, moustache=None, face=dict(nose=.4, hook=.2, chin=.0, jaw=-.6, mature=.4, skin=.3))), poet2=dict(dress='dhoti_long', skirt=.10, jewel=False, over=shawl(.18), head=dict(hat=turban(.0, False), moustache='down', tone=.06, face=dict(nose=.0, hook=.1, chin=.2, jaw=.9, mature=.2, skin=.2))),
    ambadeva=dict(dress='kilt', coat=.26, skirt=.10, studs=True, barelegs=True, belt=True, sash=.0, sword=longsword, head=dict(hat='wound', moustache='up', tone=.20, face=dict(nose=.4, hook=.2, brow=.9, chin=.7, jaw=.6, lip=-.3, mature=.3, skin=.7))),
    mallik=dict(dress='kilt', coat=.10, skirt=.05, studs=True, barelegs=True, belt=True, sash=.0, sword=longsword, head=dict(hat=turban(.0, False), moustache='up', age=1, tone=.04, face=dict(nose=.2, hook=.3, brow=.7, chin=.6, jaw=1.1, mature=.8, skin=.6))),
    pratapa=dict(dress='dhoti_long', skirt=.03, pattern=(56, .8), jewel=True, over=shawl(.05, .5), head=dict(hat=kingknot(), moustache='thin', face=dict(RU, jaw=-.3, chin=.3, mature=-.9))),
    oldsoldier=dict(dress='dhoti', skirt=.10, jewel=False, head=dict(hat='bare', moustache='down', age=1, face=dict(nose=.3, hook=.3, brow=.4, chin=.3, jaw=.3, mature=1., skin=.7))),
    officer_a=dict(dress='kilt', coat=.16, skirt=.08, studs=True, barelegs=True, belt=True, sash=.0, head=dict(hat='bare', moustache='down', face=dict(nose=.2, jaw=.6, mature=.4, skin=.6))), officer_b=dict(dress='dhoti', skirt=.12, jewel=False, over=shawl(.12), head=dict(hat='bare', moustache='thin', face=dict(nose=-.2, jaw=-.4, mature=-.2, skin=.8))),
    carver=dict(dress='dhoti_long', skirt=.05, jewel=False, over=shawl(.03), head=dict(hat=topknot, moustache='thin', face=dict(nose=.5, jaw=-.8, mature=.2, skin=.4))))


# ---------------------------------------------------------------- things
BIT = (972, 806)          # the ring of the bridle of the horse in chandupatla_story_2
def palmleaf(s, c, a=0., l=190, k=1.):
    """A long strip of palm leaf, held in its middle; its lines cannot be read."""
    H = s.at(*c, k, a); s.part([(-l / 2, -13, 1), (0, -17), (l / 2, -12, 1), (l / 2, 14, 1), (0, 12), (-l / 2, 15, 1)], .04, 2.4, [([(-l * .42, y), (0, y - 3), (l * .4, y)], [.3, .9, .3]) for y in (-5, 5)], .2, 6, 0, H)
def chairof(s, x, y, w=340): pl.seat(s, x, y, w, 170, .3)
def sidesaddle(s, x, y, k=1.):
    """An empty saddle with its cloth."""
    P = lambda *q: [(x + p[0] * k, y + p[1] * k, *p[2:]) for p in q]
    s.part(P((-150, -70, 1), (-164, -150), (-120, -176, 1), (-90, -130), (-20, -100), (60, -108), (110, -150), (130, -190, 1), (166, -160), (150, -70, 1), (0, -50)), .36, 3.2, [(P((-130, -90), (0, -72), (130, -90)), [.4, 1.8, .4])], .3, 22); s.part(P((-190, -72, 1), (0, -52), (190, -72, 1), (206, 40, 1), (0, 62), (-206, 40, 1)), .10, 3., [(P((-150 + 60 * i, -60), (-160 + 64 * i, 46)), [.4, 1.7, .4]) for i in range(6)], .26, 24, deco=lambda: band(s.P, P((-196, 24), (0, 46), (196, 24)), 9 * k, 17 * k, m='leaf'))
def warangalwall(s, x0, x1, y, h, gate=None, n=5, seed=4): hillfort(s, x0, x1, y, h, gate, n, .20, seed)
def wallmen(s, L, who='kaka', flip=True):
    for i, (x, y, k) in enumerate(L): one(s, who if i % 2 == 0 else 'kaka2', (x, y), k, flip, shield=False, quiver=False, seed=200 + i)
def tent_on_pole(s, A, B, k, who, seed, flip=False):
    """Two men carry a rolled tent on a pole; in front of it nothing."""
    j = ((-60, -690), (30, -790)); c, e = G(A, k, flip, j), G(B, k, flip, j); c, e = (c, e) if c[0] < e[0] else (e, c); y = (c[1] + e[1]) / 2; m = (c[0] + e[0]) / 2
    s.part([(c[0] + 80, y - 34, 1), (m, y - 56), (e[0] - 110, y - 36, 1), (e[0] - 90, y + 50), (m + 40, y + 120), (m - 60, y + 124), (c[0] + 70, y + 60)], .12, 3.4, [([(c[0] + 110 + (e[0] - c[0] - 220) * i / 5, y - 30), (c[0] + 126 + (e[0] - c[0] - 230) * i / 5, y + 80)], [.4, 2., .5]) for i in range(6)], .3, 34)
    hold = lambda p, q: (lambda: pl.stick(s, (p, y - 3), (q, y + 2), 8, .3))
    for i, (at, w) in enumerate(((A, who[0]), (B, who[1]))): x = G(at, k, flip, j)[0]; one(s, w, at, k, flip, j, ((112, -620), (150, -500)), (('fist', hold(x - 100, m) if x < m else hold(m, x + 100), 6), 'open'), (.0, .1), step=1.2, seed=seed + i)


# ---------------------------------------------------------------- Orugallu
def orugallu_story_1(folder):
    """King Ganapati teaches his daughter to hold a sword; the girl is quite serious."""
    s = Scene('orugallu_story_1', 9401); at = (880, 1384); k = .74; j = ((20, -580), (150, -600)); c = G(at, k, False, j, -.5); one(s, 'rudramagirl', at, k, False, j, ((112, -600), (176, -560)), (('fist', lambda: straight(s, (c[0] - 24, c[1] + 42), -1.05, 420, .86, .8, True), 5), 'open'), (-.5, .0), tilt=-4, seed=9402)
    one(s, 'ganapati', (500, 1384), 1.0, False, ((-104, -620), (-30, -500)), ((150, -600), (262, -552)), ('open', 'open'), (.1, .1), lean=6, tilt=14, seed=9403); s.pale = .8; stonehall(s, (100, 1540)); s.pale = .6; pl.wall(s, (150, 1190), (1500, 1190), 200, 200, 5, .12, 'round', 40, 2.6, 5); [pl.mango(s, x, 1010, 330, .7) for x in (420, 1260)]; s.pale = 1.; GR(s, 1400); end(s, folder)
def orugallu_story_2(folder):
    """Rani Rudrama Devi sits on her horse before the shut gates of her own city and looks up."""
    s = Scene('orugallu_story_2', 9411); mounted(s, 'rudrama', (430, 1384), .96, False, ((-108, -622), (0, -560)), ((112, -634), (194, -600)), ('open', 'reins'), (.1, .2), 'stand', .05, 6, tilt=-14, seed=9412); s.pale = .95; [s.P.f([(x, y), (x + w, y + 2)], 1.6) for x, y, w in ((980, 660, 90), (1120, 690, 110), (1290, 650, 100), (1400, 710, 50), (990, 900, 70), (980, 1010, 60), (1000, 1130, 60), (985, 1240, 70), (1380, 930, 70), (1390, 1050, 60), (1375, 1180, 70), (1395, 1280, 50))]; [s.P.f([(x, y), (x + 2, y + 60)], 1.4) for x, y in ((1070, 664), (1230, 692), (1040, 906), (1020, 1016), (1420, 934), (1410, 1186))]; s.P.ink(); warangalwall(s, 900, 1700, 1330, 720, 1230, 3); wallmen(s, ((1000, 960, .44), (1470, 950, .44))); GR(s, 1398); foot_(s, (60, 800)); end(s, folder, 300, 101)
def orugallu_story_3(folder):
    """Rani Rudrama Devi walks into a hall without being called, and the lords on their cushions stop talking."""
    s = Scene('orugallu_story_3', 9421); one(s, 'rudrama', (380, 1384), 1.02, False, ((-120, -620), (-90, -500)), ((112, -620), (160, -500)), ('open', 'open'), (.1, .1), step=1.1, tilt=-2, seed=9422)
    for i, (w, x, y, k, t) in enumerate((('lord1', 880, 1384, .92, -4), ('lord2', 1210, 1350, .84, 4), ('lord3', 1490, 1384, .90, -6))): one(s, w, (x, y), k, True, ((-100, -250), (0, -190)), ((112, -250), (150, -330)) if i == 1 else ((112, -250), (60, -180)), ('open', 'open'), (.1, .1), pose='sit', sword=False, tilt=t, seed=9423 + i); pl.bolster(s, x + 150 * k, y, 90 * k, 150 * k, .1)
    s.pale = .8; stonehall(s, (90, 620, 1100, 1560)); s.pale = 1.; pl.carpet(s, 700, 1620, 1340, 1412, .05); GR(s, 1400); end(s, folder)
def orugallu_truth_1(folder):
    """Three lords bow before Rani Rudrama Devi, the first one deeply, the last one only a little."""
    s = Scene('orugallu_truth_1', 9431); one(s, 'rudrama', (330, 1384), 1.04, False, ((-104, -620), (-40, -520)), ((112, -620), (160, -510)), ('open', 'open'), (.1, .1), tilt=4, seed=9432)
    for i, (w, x, k, l, t) in enumerate((('lord2', 840, .96, 26, 22), ('lord1', 1180, .96, 12, 14), ('lord3', 1480, .98, 0, 5))): one(s, w, (x, 1384), k, True, ((-60, -600), (50, -500)), ((112, -600), (60, -480)), ('open', 'open'), (.1, .1), lean=l, tilt=t, sword=longsword if i else False, seed=9433 + i)
    s.pale = .8; stonehall(s, (90, 600, 1080, 1570)); s.pale = 1.; pl.carpet(s, 130, 1560, 1340, 1412, .05); GR(s, 1400); end(s, folder)
def orugallu_truth_2(folder):
    """A writer of a later time dips his pen, looks at the ceiling, and on the wall stand the shadows of two brothers."""
    s = Scene('orugallu_truth_2', 9441); at = (560, 1384); k = 1.06; f = ((130, -290), (220, -260)); c = G(at, k, False, f, .1); lowtable(s, 900, 1392, 420, 116); 
    one(s, 'latewriter', at, k, False, ((-100, -250), (10, -190)), f, ('open', ('fist', lambda: pl.stick(s, (c[0] - 26, c[1] - 74), (c[0] + 20, c[1] + 50), 3.4, .3, 1.8), 3)), (.1, .1), pose='sit', tilt=-24, seed=9442)
    pl.pot(s, 806, 1276, 24, .5); s.part([(880, 1262, 1), (1030, 1250, 1), (1056, 1276, 1), (890, 1282, 1)], .0, 2.4, [([(900, 1268 + 5 * i), (1030, 1260 + 5 * i)], [.3, 1., .3]) for i in range(2)], .16, 6); [s.P.f([(x + 13 * math.cos(t), 1268 + 9 * math.sin(t)) for t in np.linspace(0, 6.2832, 20)], 2.2) for x in (700, 734)]; s.P.f([(713, 1266), (721, 1266)], 2.); s.P.ink(); oillamp(s, (1240, 1180), 2.); pl.stick(s, (1240, 1186), (1240, 1392), 9, .3)
    for x, w, d in ((1010, 1., 1), (1390, .94, -1)):          # shadows on the wall: no lines
        P = lambda *q: [(x + p[0] * w, 1010 + p[1] * w, *p[2:]) for p in q]; s.pale = .55; s.part([(x + d * p[0] * w, 1010 + p[1] * w, *p[2:]) for p in ((-150, 10, 1), (-146, -130), (-116, -196), (-40, -226), (-34, -270), (-66, -320), (-70, -380), (-40, -430), (16, -440), (56, -410), (64, -372), (62, -346), (86, -312, 1), (66, -300), (64, -268), (40, -250), (24, -222), (100, -196), (140, -130), (146, 10, 1))], .34, .1, (), .1, 40, lines=False); s.pale = 1.
    s.pale = .7; pl.window(s, 220, 760, 150, 230, 'cusp', 3); s.pale = 1.; s.glow(1240, 1130, 330, .5); pl.carpet(s, 200, 1160, 1346, 1412, .05); GR(s, 1400); end(s, folder)
def orugallu_truth_3(folder):
    """Rani Rudrama Devi lays a sword in the hands of a young man whose feet are still dusty from the field."""
    s = Scene('orugallu_truth_3', 9451); a, b_ = (500, 1384), (1010, 1384); f = ((150, -580), (270, -500)); c = G(a, 1.02, False, f, .1); straight(s, (c[0] - 120, c[1] - 6), .02, 420, 1., .8)
    one(s, 'rudrama', a, 1.02, False, ((0, -590), (140, -500)), f, ('open', 'open'), (.1, .1), lean=4, tilt=16, sword=False, seed=9452); one(s, 'youngman', b_, .98, True, ((-20, -430), (150, -450)), ((150, -450), (290, -470)), ('open', 'open'), (.0, .0), pose='kneel', tilt=-10, seed=9453)
    s.pale = .9; [one(s, w, (x, 1330), .80, True, tilt=t, seed=9454 + i) for i, (w, x, t) in enumerate((('lord1', 1290, 6), ('lord3', 1490, -6)))]; s.pale = .8; stonehall(s, (90, 700, 1130, 1580)); s.pale = 1.; GR(s, 1400); end(s, folder)


# ---------------------------------------------------------------- Warangal
def warangal_story_1(folder):
    """King Mahadeva on his elephant smiles at the wall before him like a man who already has the key."""
    s = Scene('warangal_story_1', 9501); onelephant(s, (560, 1370), .86, 'mahadeva', near=((-110, -270), (30, -236)), far=((116, -270), (188, -200)), hands=('open', 'open'), driver='dev2', tilt=-2, seed=9502); s.pale = .66; warangalwall(s, 1120, 1720, 1170, 270, None, 4); wallmen(s, ((1230, 1050, .18), (1400, 1050, .18), (1560, 1050, .18))); s.pale = .6; s.army(1120, 40, 1100, 12, 80, .4, flags=2, foot=0.); far_(s, [1040, 1030, 1044, 1026, 1040, 1032, 1044]); s.pale = 1.; GR(s, 1398); foot_(s, (60, 1180)); end(s, folder, 300, 102)
def warangal_story_2(folder):
    """Rani Rudrama Devi walks along the top of the earth wall and pushes a stone with her foot; it does not move."""
    s = Scene('warangal_story_2', 9511); one(s, 'rudrama', (440, 1072), .90, False, ((-104, -620), (-60, -500)), ((112, -620), (160, -510)), ('open', 'open'), (.1, .1), feet=((-54, 0), (150, -26)), tilt=16, seed=9512); s.part([(556, 1070, 1), (550, 1000), (590, 966), (690, 960), (740, 990), (746, 1068, 1)], .22, 3.4, [([(580, 1000), (640, 984), (710, 992)], [.4, 1.8, .4]), ([(700, 970), (716, 1050)], [.4, 1.8, .4])], .32, 26)
    s.pale = .95; spearman(s, 'kaka2', (180, 1074), .74, False, seed=9513); s.pale = 1.; earth(s, -40, 940, 1394, 326, False, .18, 11); s.pale = .8; warangalwall(s, 1010, 1720, 1150, 390, None, 4); wallmen(s, ((1120, 940, .22), (1320, 940, .22), (1500, 940, .22))); s.pale = .9; pl.water(s, 1170, 1400, 930, 1640, .2, 40); s.pale = 1.; end(s, folder, 320, 103)
def warangal_story_3(folder):
    """Rani Rudrama Devi draws the fifteenth line on a doorpost with a piece of chalk, and a soldier takes hold of the bolt."""
    s = Scene('warangal_story_3', 9521); at = (430, 1384); k = 1.; f = ((150, -640), (270, -690)); c = G(at, k, False, f, -.1); one(s, 'rudrama', at, k, False, ((-104, -620), (-50, -500)), f, ('open', ('fist', lambda: s.part([(c[0] - 30, c[1] + 28, 1), (c[0] + 22, c[1] + 12, 1), (c[0] + 26, c[1] + 24, 1), (c[0] - 26, c[1] + 40, 1)], 0, 1.8, (), .1, 3), 3)), (.1, -.1), tilt=2, seed=9522)
    x0 = c[0] + 24; b_ = (1240, 1384); j, g_ = ((-20, -560), (150, -540)), ((140, -580), (300, -540)); A, B = G(b_, .94, True, j), G(b_, .94, True, g_); y = (A[1] + B[1]) / 2; m = (A[0] + B[0]) / 2
    one(s, 'kaka', b_, .94, True, j, g_, (('fist', lambda: s.part(pl.box(m, y - 17, 1500, y + 17), .3, 2.8, [([(m, y - 4), (1490, y - 3)], [.4, 1.4, .4])], .26, 8), 15), ('fist', lambda: s.part(pl.box(880, y - 17, m, y + 17), .3, 2.8, [([(890, y - 4), (m, y - 3)], [.4, 1.4, .4])], .26, 8), 15)), (.0, .0), shield=False, tilt=2, seed=9523)
    for i in range(15): u, v = i % 5, i // 5; q = (x0 + 14 + 20 * u, c[1] - 150 + 74 * v); (v < 2 or u < 5) and s.part([(q[0] - 3, q[1], 1), (q[0] + 4, q[1] - 2, 1), (q[0] + 5, q[1] + 48, 1), (q[0] - 2, q[1] + 50, 1)], 0., .1, (), 0, 0, lines=False)
    s.part(pl.box(x0, 330, x0 + 124, 1392), .52, 3.4, [([(x0 + 30 + 30 * i, 350), (x0 + 28 + 30 * i, 1380)], [.4, 1.4, .4]) for i in range(3)], .26, 20)
    for x1, x2 in ((880, 1196), (1202, 1520)): s.part(pl.box(x1, 400, x2, 1386), .26, 3.4, [([(x1 + (x2 - x1) * t, 404), (x1 + (x2 - x1) * t, 1382)], 1.6) for t in (.2, .4, .6, .8)], .26, 20, deco=lambda: [band(s.P, [(x1 + 6, yy), (x2 - 6, yy)], 14, 34, m='stud') for yy in (520, 1240)])
    s.part(pl.box(x0 - 10, 270, 1640, 396), .2, 3.4, (), .28, 20); s.part(pl.box(1524, 330, 1640, 1392), .3, 3.4, (), .26, 20); s.pale = .7; pl.stones(s, pl.Face((20, 280), (x0 - 4, 280), (x0 - 4, 1386), (20, 1386)), 11, tone=.6); s.pale = 1.; GR(s, 1400); end(s, folder)
def warangal_truth_1(folder):
    """Men of Devagiri carry their tents away, and one of them has only one shoe left."""
    s = Scene('warangal_truth_1', 9531); at = (330, 1384); k = .92; f = ((130, -600), (210, -520)); c = G(at, k, True, f, .2); one(s, 'dev2', at, k, True, ((-104, -620), (-50, -500)), f, ('open', ('fist', lambda: s.shoe((c[0] + 10, c[1] + 34), 1.0, True, .5), 4)), (.1, .2), step=.8, tilt=18, seed=9532)
    tent_on_pole(s, (760, 1384), (1270, 1384), .90, ('dev', 'dev2'), 9533, True); s.pale = .7; pl.belltent(s, 1500, 1230, 170, 230, open=True); [bundle(s, x, 1290, 34) for x in (560, 620)]; s.pale = .6; warangalwall(s, 700, 1720, 1090, 200, None, 6); s.army(1130, 40, 560, 7, 70, .3, foot=.3, flip=True); far_(s, [1040, 1030, 1044, 1026, 1040, 1032, 1044]); s.pale = 1.; GR(s, 1398); end(s, folder)
def warangal_truth_2(folder):
    """A market singer throws ten pebbles in the air for ten million pieces of gold, and the children catch them."""
    s = Scene('warangal_truth_2', 9541); one(s, 'singer', (470, 1384), 1.0, False, ((-104, -620), (-50, -510)), ((150, -720), (240, -850)), ('open', 'open'), (.1, .0), head=dict(mouth=.8), tilt=-10, seed=9542); pl.drum(s, 250, 1390, 66, .2, 'nagara')
    [pl.ball(s, p, 9) for p in ((720, 430), (790, 372), (860, 480), (930, 400), (1000, 520), (1060, 440), (1130, 560), (1180, 480), (1250, 640), (900, 600))]; s.P.ink()
    for i, (w, x, k, u) in enumerate((('kid', 900, .60, False), ('kidgirl', 1130, .56, True), ('kid', 1370, .62, True))): one(s, w, (x, 1384), k, u, ((-200, -800), (-190, -960)), ((180, -790), (230, -940)), ('open', 'open'), (.0, .0), step=.5, tilt=-22, seed=9543 + i)
    s.pale = .7; pl.awning(s, 1330, 1230, 420, 420, .08); [pl.basket(s, x, 1236, 110, 70) for x in (1230, 1380)]; [pl.heap(s, x, 1172, 46, 26) for x in (1230, 1380)]; [pl.pot(s, x, 1220, 40) for x in (1500, 1080)]; pl.hut(s, 760, 1190, 330, 270); s.pale = 1.; GR(s, 1400); end(s, folder)
def warangal_truth_3(folder):
    """Two poets, back to back, each read their own story to their own king."""
    s = Scene('warangal_truth_3', 9551)
    for i, (w, x, u) in enumerate((('poet1', 690, True), ('poet2', 960, False))): f = ((130, -640), (230, -680)); c = G((x, 1384), .96, u, f, -.1); one(s, w, (x, 1384), .96, u, ((-104, -620), (-50, -510)), f, ('open', ('fist', lambda c=c: palmleaf(s, (c[0], c[1] - 16), 0., 230), 4)), (.1, -.1), head=dict(mouth=.7), tilt=2, seed=9552 + i)
    s.pale = .95; one(s, 'rudrama', (260, 1240), .70, False, ((-100, -250), (0, -190)), ((112, -250), (170, -200)), pose='sit', sword=False, seed=9554); one(s, 'mahadeva', (1390, 1240), .70, True, ((-100, -250), (0, -190)), ((112, -250), (170, -200)), pose='sit', seed=9555); chairof(s, 260, 1384, 380); chairof(s, 1390, 1384, 380)
    s.pale = .55; warangalwall(s, 60, 1600, 960, 190, None, 7); pl.water(s, 975, 1030, 20, 1620, .18, 24); earth(s, -20, 1660, 1130, 90, False, .14, 12); s.pale = 1.; GR(s, 1400); end(s, folder)


# ---------------------------------------------------------------- Chandupatla
def chandupatla_story_1(folder):
    """Ambadeva pulls his horse round on a hill and looks over the land as if it were his."""
    s = Scene('chandupatla_story_1', 9601); at = (600, 1190); k = .90; mounted(s, 'ambadeva', at, k, True, ((-150, -640), (-176, -760)), ((112, -634), (160, -640)), (spear_(s, at, k, True, up_=600, down=300), 'reins'), (.0, .2), 'walk', .30, 6, rear=.12, look_back=True, seed=9602); bank(s, [(-20, 1450, 1), (-20, 1200), (240, 1180), (760, 1184), (980, 1200), (1080, 1290), (1130, 1450, 1)], .22)
    s.pale = .6; pl.camp(s, 1290, 1180, 1620, 5, 56, seed=4, smoke=2); s.hill([(900, 1330), (1100, 1200), (1330, 1150), (1540, 1170), (1700, 1240), (1700, 1340)], .1, 2.6, 20, 12, 5); far_(s, [1090, 1070, 1088, 1064, 1084, 1070, 1086]); s.pale = 1.; end(s, folder, 300, 104)
def chandupatla_story_2(folder):
    """Mallikarjuna holds the bridle of the queen's horse and shakes his head; the old Rani Rudrama Devi gently lifts her hand to put his away."""
    s = Scene('chandupatla_story_2', 9611); f = ((150, -640), (193, -730)); am = (1200, 1384); c = G(am, .76, True, f); one(s, 'mallik', am, .76, True, ((-104, -620), (-40, -520)), f, ('open', ('fist', lambda: (s.P.f([(c[0] + 24, c[1] + 22), (c[0] - 20, c[1] + 18), (BIT[0], BIT[1])], 2.6), s.P.ink()), 3)), (.1, .0), tilt=12, head=dict(moustache='down', mouth=-1.), seed=9612); mounted(s, 'rudramaold', (560, 1384), .98, False, ((-108, -622), (0, -560)), ((130, -640), (260, -600)), ('open', 'open'), (.1, .1), 'stand', .03, 6, tilt=8, seed=9613)
    s.pale = .65; [pl.belltent(s, x, 1220, 170, 240) for x in (150, 1520)]; pl.camp(s, 1130, 300, 1400, 5, 60, seed=5, smoke=2); far_(s, [1040, 1030, 1044, 1026, 1040, 1032, 1044]); s.pale = 1.; within(s, s.y < 1030, lambda: s.glow(1000, 1030, 300, .5)); GR(s, 1398); foot_(s, (60, 1560)); end(s, folder)
def chandupatla_story_3(folder):
    """The old queen rides slowly past her soldiers, and they all stand up straighter."""
    s = Scene('chandupatla_story_3', 9621); mounted(s, 'rudramaold', (520, 1384), .94, False, ((-108, -622), (0, -560)), ((112, -634), (194, -600)), ('open', 'reins'), (.1, .2), 'walk', .03, 6, tilt=2, seed=9622); s.pale = .95; [spearman(s, ('kaka', 'kaka2')[i % 2], (x, 1320), .80, True, tilt=-4, seed=9623 + i) for i, x in enumerate((1180, 1360, 1540))]; s.pale = .85; [spearman(s, ('kaka2', 'kaka')[i % 2], (x, 1250), .62, True, tilt=-4, seed=9627 + i) for i, x in enumerate((1030, 250, 100))]
    s.pale = .6; [pl.hut(s, x, 1110, 220, 170, things=False) for x in (640, 1010, 1420)]; s.pale = 1.; GR(s, 1398); foot_(s, (60, 1000)); end(s, folder, 300, 105)
def chandupatla_truth_1(folder):
    """An old soldier has set up a small stone at the edge of a field and holds his headcloth in his hands."""
    s = Scene('chandupatla_truth_1', 9631); at = (560, 1384); n, f = ((-60, -600), (50, -500)), ((112, -600), (60, -480)); c = G(at, 1., False, n, .1); cloth = lambda: s.part([(c[0] - 40, c[1] - 16), (c[0] + 20, c[1] - 30), (c[0] + 80, c[1] - 10), (c[0] + 74, c[1] + 50), (c[0] + 60, c[1] + 120, 1), (c[0] + 10, c[1] + 110, 1), (c[0] - 20, c[1] + 40)], .05, 2.6, [([(c[0] - 20 + 24 * i, c[1] - 12), (c[0] + 8 + 14 * i, c[1] + 100)], [.4, 1.8, .4]) for i in range(4)], .24, 14, .5)
    one(s, 'oldsoldier', at, 1., False, n, f, (('fist', cloth, 5), 'open'), (.1, .1), tilt=20, lean=8, over=shawl(.10), seed=9632); s.part([(960, 1392, 1), (966, 1060), (1000, 1010), (1080, 990), (1150, 1016), (1180, 1070), (1186, 1392, 1)], .16, 3.8, [([(1000, 1100), (1010, 1350)], [.4, 1.6, .4]), ([(1140, 1080), (1150, 1340)], [.4, 1.4, .4])], .32, 34, deco=lambda: band(s.P, [(984, 1090), (1070, 1066), (1164, 1090)], 12, 22, m='leaf')); [pl.balls(s, x, 1396, 12) for x in ()]; pl.tufts(s, [(950, 1394), (1200, 1394), (1010, 1396)])
    s.pale = .6; [pl.hut(s, x, 1120, w, 190, things=False) for x, w in ((230, 240), (1390, 260))]; pl.mango(s, 1540, 1120, 380, .7); pl.field(s, 1130, 1330); s.pale = 1.; GR(s, 1400); end(s, folder, 320, 106)
def chandupatla_truth_2(folder):
    """An empty saddle, sword and shawl laid across it, is carried through the camp by four silent men."""
    s = Scene('chandupatla_truth_2', 9641); k = .88; j = ((-60, -690), (30, -790)); A, B = (330, 1384), (1190, 1384); c, e = G(A, k, False, j), G(B, k, False, j); y = (c[1] + e[1]) / 2; m = (c[0] + e[0]) / 2
    straight(s, (m - 130, y - 96), .06, 380, .8, .8); s.part([(m - 90, y - 128), (m + 10, y - 104), (m + 90, y - 122, 1), (m + 100, y - 10), (m + 116, y + 90, 1), (m - 70, y + 96, 1), (m - 84, y - 20)], .04, 3., [([(m - 60 + 34 * i, y - 116), (m - 56 + 36 * i, y + 86)], [.4, 2., .5]) for i in range(5)], .24, 24, .5, deco=lambda: band(s.P, [(m - 70, y + 78), (m + 110, y + 72)], 7, 13, m='leaf')); sidesaddle(s, m, y - 26, 1.)
    s.part(pl.box(m - 270, y + 4, m + 270, y + 26), .24, 2.8, (), .24, 8); hold = lambda p, q: (lambda: pl.stick(s, (p, y + 1), (q, y + 1), 8, .3))
    for i, (at, w) in enumerate(((A, 'officer_a'), (B, 'officer_b'))): x = G(at, k, False, j)[0]; one(s, w, at, k, False, j, ((112, -620), (150, -500)), (('fist', hold(x - 100, m) if x < m else hold(m, x + 250), 6), 'open'), (.0, .1), step=1., tilt=16, seed=9642 + i)
    s.pale = .92; [one(s, w, (x, 1318), .84, False, ((-60, -690), (30, -790)), ((112, -620), (150, -500)), (('fist', lambda q=G((x, 1318), .84, False, ((-60, -690), (30, -790))): pl.stick(s, (q[0] - 120, q[1]), (q[0] + 130, q[1]), 7, .3), 5), 'open'), (.0, .1), step=1., tilt=16, seed=9644 + i) for i, (w, x) in enumerate((('officer_b', 470), ('officer_a', 1330)))]; s.pale = .7; [one(s, ('kaka', 'kaka2')[i % 2], (x, 1230), .52, x > 800, ((-60, -600), (50, -500)), ((112, -600), (60, -480)), tilt=22, shield=False, seed=9646 + i) for i, x in enumerate((110, 640, 790, 960, 1560))]
    s.pale = .55; pl.camp(s, 1110, 60, 1600, 7, 70, seed=5, smoke=0); s.pale = 1.; GR(s, 1398); end(s, folder)
def chandupatla_truth_3(folder):
    """Ambadeva listens as his scribe reads, and with a look at the ground he lifts his hand: leave that out."""
    s = Scene('chandupatla_truth_3', 9651); one(s, 'ambadeva', (1110, 1384), 1.02, True, ((-104, -620), (-40, -520)), ((140, -650), (210, -760)), ('open', 'open'), (.1, .0), tilt=30, head=dict(mouth=-1.6), seed=9652); at = (470, 1384); n, f = ((-60, -310), (80, -290)), ((130, -310), (190, -300)); c = G(at, 1., False, f, -.1); one(s, 'carver', at, 1., False, n, f, ('open', ('fist', lambda: palmleaf(s, (c[0] - 10, c[1] - 16), -.04, 250), 4)), (.1, -.1), pose='sit', head=dict(mouth=.6), tilt=6, seed=9653)
    s.pale = .85; x = 1430; s.part([(x - 130, 1330, 1), (x - 126, 700, 1), (x - 60, 660), (x + 40, 664), (x + 120, 710, 1), (x + 126, 1330, 1)], .16, 3.6, [([(x - 90, 1000), (x - 60, 1300)], [.4, 1.8, .4]), ([(x + 60, 960), (x + 80, 1280)], [.4, 1.6, .4])], .3, 34, deco=lambda: [band(s.P, [(x - 110, yy), (x + 106, yy)], 9, 20, m='leaf') for yy in (750, 800, 850)]); [pl.balls(s, x + d, 1340, 13) for d in (-60, 40)]
    s.pale = .7; stonehall(s, (90, 760, 1580)); s.pale = 1.; pl.carpet(s, 160, 780, 1340, 1412, .05); GR(s, 1400); end(s, folder)
def chandupatla_truth_4(folder):
    """Prataparudra stands before the empty throne and holds his grandmother's sword."""
    s = Scene('chandupatla_truth_4', 9661); at = (560, 1384); f = ((150, -580), (270, -540)); c = G(at, 1.02, False, f, .1); straight(s, (c[0] - 170, c[1] - 14), .02, 440, 1., .8); one(s, 'pratapa', at, 1.02, False, ((-10, -590), (130, -540)), f, ('open', 'open'), (.1, .1), tilt=14, seed=9662)
    pl.seat(s, 1190, 1384, 460, 250, .3, saffron=.2); s.pale = .8; stonehall(s, (90, 770, 1560)); s.pale = 1.; s.glow(1190, 900, 300, .35); pl.carpet(s, 300, 1560, 1350, 1412, .05); GR(s, 1400); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
