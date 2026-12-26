#!/usr/bin/env python3
"""Story drawings: Samrat Samudragupta and the kings of the forest, Samrat Samudragupta before Kanchi, Pulakeshin II before Puri.

    OVER=1.5 python3 tools/blender/story_south.py <folder> <names…>

People, ships and places of the south and the west coast between about 345 and 615; everything else comes from story_ancient.py and story_early.py."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3
from story_drawings import RIDGE, GR, WHO, within
from story_ancient import one, held, bow, guard, earring, topknot, highcap, turban, shawl, breastband, longsword, leaf, river, trunk_, halls
from story_early import astride, soldiers, stonehall, smallelephant, frombehind, sheathed, bun


# ---------------------------------------------------------------- people
def flowerknot(s, H, tone, saffron, lw, b, f):
    """Hair tied up, a flower in the knot, a string of beads round the brow: a king of the forest."""
    c = V3(610, 250); [s.part([tuple(c + V3(math.cos(a), math.sin(a)) * 16), tuple(c + V3(math.cos(a - .4), math.sin(a - .4)) * 84), tuple(c + V3(math.cos(a), math.sin(a)) * 112), tuple(c + V3(math.cos(a + .4), math.sin(a + .4)) * 84)], 0, 1.6 * lw, (), .12, 6, saffron, H) for a in np.linspace(0, 6.2832, 6)[:-1]]
    earring(s, H, lw, (546, 922), 30); band(H, [(512, 640), (600, 560), (720, 510), (864, 494)], 12, 22, m='stud', lw=1.5); H.ink(); topknot(s, H, tone, saffron, lw, b, f)
def tallcrown(s, H, tone, saffron, lw, b, f):
    """The tall narrow crown of the kings of Kanchi."""
    earring(s, H, lw); q = sp([(510, 650), (600, 570), (720, 516), (868, 500)], 40); band(H, q[::4], 17, 30, m='flower', lw=1.5); H.ink(); s.part([(*(q[0] - (0, 22)), 1), *map(tuple, q[8:-4:8] - (0, 22)), (*(q[-1] - (0, 22)), 1), (*(q[-1] + (0, 22)), 1), *map(tuple, q[-8:4:-8] + (0, 22)), (*(q[0] + (0, 22)), 1)], 0, 2. * lw, (), .16, 10, saffron, H)
    for y, w in ((330, 124), (190, 92)): band(H, [(690 - w, y + 26), (690, y), (690 + w, y - 4)], 9, 18, m='stud', lw=1.3); H.ink()
    s.part([(524, 610, 1), (548, 420), (592, 210), (636, 70), (680, 10), (722, 60), (776, 200), (836, 370), (862, 486, 1), (720, 496), (600, 548)], tone, 3. * lw, [([(600, 540), (620, 300), (670, 60)], [.5, 2., .4]), ([(700, 500), (700, 300), (686, 60)], [.5, 1.8, .4]), ([(790, 490), (766, 300), (706, 70)], [.4, 1.8, .3])], .24, 20, saffron, H)
    s.part([(560, 620), (512, 640), (500, 780), (530, 900), (570, 830), (582, 720)], .5, 1.6 * lw, [([(540, 640), (526, 760), (544, 870)], [.4, 1.6, .3])], .2, 8, 0, H)


SK = dict(dress='dhoti_long', skirt=.04, pattern=(54, .8), beads=True)
WHO.update(
    forestking=dict(dress='dhoti', skirt=.14, pattern=(40, .8), beads=True, belt=False, head=dict(hat=flowerknot, moustache='up', saffron=.5, face=dict(nose=-.1, hook=.1, brow=.6, chin=.8, jaw=.8, mature=.3, skin=.9))),
    forestman=dict(dress='dhoti', skirt=.10, jewel=False, head=dict(hat=topknot, moustache='thin', face=dict(skin=.8))), forestwife=dict(dress='sari', coat=.28, skirt=.14, jewel=True, head=dict(hat='veil', moustache=None, tone=.16)),
    vishnugopa=dict(SK, sword=longsword, sash=.5, head=dict(hat=tallcrown, moustache='thin', saffron=.4, face=dict(nose=.4, hook=.0, brow=.0, chin=.3, jaw=-.6, mature=-.3, skin=.6))),
    ugrasena=dict(SK, over=shawl(.12), head=dict(hat=highcap, moustache='up', tone=.10, face=dict(nose=.1, brow=.8, chin=.8, jaw=1., mature=.8, skin=.8))),
    hastivarman=dict(SK, skirt=.08, head=dict(hat=highcap, moustache='down', beard='short', tone=.03, face=dict(nose=.8, hook=.7, brow=.4, chin=.1, jaw=-.6, mature=.4, skin=.5))),
    nilaraja=dict(SK, skirt=.12, over=shawl(.02), head=dict(hat=highcap, moustache='thin', tone=.18, face=dict(nose=-.5, hook=-.4, brow=.0, chin=.4, jaw=.2, mature=-.8, skin=1.))),
    southman=dict(dress='dhoti_long', skirt=.03, jewel=False, head=dict(hat=topknot, moustache='down', face=dict(skin=.8))), southwife=dict(dress='sari', coat=.26, skirt=.08, pattern=(48, .8), head=dict(hat='veil', moustache=None, tone=.04)),
    lordofpuri=dict(dress='dhoti_long', skirt=.05, beads=True, sword=longsword, over=shawl(.05, .5), head=dict(hat=turban(.85), moustache='down', beard='short', tone=.05, saffron=.35, face=dict(nose=.3, hook=.4, brow=.7, chin=.3, jaw=.3, mature=.8, skin=1.))),
    fisher=dict(dress='dhoti', skirt=.08, jewel=False, head=dict(hat=turban(0, False), moustache='down', tone=.12, face=dict(skin=1.))))


# ---------------------------------------------------------------- ships and places
def oldship(s, x, y, L=700, flip=False, furled=.5, tone=.30, crew=None, oars=True):
    """A sea-going ship of the time of the Ajanta paintings: both ends high, three masts in a row with tall narrow sails, two steering oars. (x, y): the middle of its water line. furled: how far the sails are down."""
    d = -1 if flip else 1; k = L / 700; X = lambda v: x + d * v * L; h = 96 * k
    crew and crew(X, y - h * .9)
    for v, H in ((-.22, .60), (.04, .68), (.30, .58)):
        m = X(v); top = y - h * .8 - H * L; w = .105 * L; t = top + .05 * L; yb = y - h * 1.2 - .05 * L; ys = t + (yb - t) * furled; p = s.P; pl.stick(s, (m - w * 1.15, ys), (m + w * 1.15, ys - 6 * k), 5 * k, .4)
        s.part([(m - w, ys + 4, 1), (m + w, ys - 2, 1), (m + w * 1.10, (ys + yb) / 2), (m + w * .96, yb, 1), (m, yb + 12 * k), (m - w * .96, yb + 2, 1), (m - w * .90, (ys + yb) / 2)], .05, 2.8 * k ** .5, [([(m - w * .95, ys + (yb - ys) * u), (m + d * 8 * k, ys + (yb - ys) * u + 10 * k), (m + w, ys + (yb - ys) * u - 2)], [.4, 1.5, .4]) for u in (.2, .4, .6, .8)], .24, 20)
        pl.stick(s, (m, top), (m, y - h * .7), 7 * k, .4); [s.P.b([(m, top + 6), (m + e * L * .13, y - h * .95)], 1.1, dry=.2) for e in (-1, 1)]; s.P.ink(tone=.8 * s.pale)
    if oars:
        for v in (-.44, -.40): a = (X(v), y - h * 1.35); c = (X(v - .055), y + h * .35); pl.stick(s, a, c, 6 * k, .4); s.part([(c[0] - 14 * k, c[1] - 40 * k), (c[0] + 12 * k, c[1] - 44 * k), (c[0] + 8 * k, c[1] + 16 * k), (c[0] - 18 * k, c[1] + 14 * k)], .4, 2.4, (), .26, 6)
    return pl.hull(s, x, y, L, h, .95, .95, tone, 4, 3.2, flip)
def palmhouse(s, x, y, w, h): pl.hut(s, x, y, w, h, 'thatch', .10)
def headland(s, x0, x1, y, h, seed=5, town_=True):
    """The headland of Puri: low rock in the sea, houses of wood and palm leaves on it."""
    w = x1 - x0; top = lambda t: y - h * (.62 + .38 * math.sin(t * 3.1))
    if town_: [palmhouse(s, x0 + w * t, top(t) + h * .30 + 5 * (i % 2), h * .62, h * .72) for i, t in enumerate((.22, .36, .50, .63, .78))]; [pl.coconut(s, x0 + w * t, top(t) + h * .3, h * 1.5, .1 * (-1) ** i) for i, t in enumerate((.12, .44, .70, .9))]
    s.hill([(x0 - 10, y + 6), (x0 + w * .05, y - h * .5), *[(x0 + w * t, top(t) + h * .24) for t in (.15, .3, .5, .7, .85)], (x1 - w * .04, y - h * .45), (x1 + 10, y + 6)], .2, 3., 26, 10, seed)
def bamboohut(s, x, y, w, h): pl.hut(s, x, y, w, h, 'thatch', .14); pl.bamboo(s, x - w * .6, y, h * 1.6, 5)
def ranges(s, y0, n=4, dy=95, seed=60, low=.72, step=.12):
    """Ridge behind ridge, each paler."""
    p = s.pale
    for i in range(n): s.pale = max(.24, low - step * i); g = np.random.RandomState(seed + i); RIDGE(s, [y0 - dy * i + g.uniform(-34, 34) for _ in range(9)], .13, 100, seed + i, 40)
    s.pale = p
def cityofkanchi(s, x0, x1, y, h, gate=None):
    """A long wall of brick and earth with one gate; palms and flat roofs behind it, no tower."""
    gx = gate or (x0 + x1) / 2; w = h * .5
    s.part(pl.box(gx - w * .36, y - h * .74, gx + w * .36, y), .62, 3., (), .2, 16); s.part([(gx - w * .9, y - h * 1.16, 1), (gx, y - h * 1.5), (gx + w * .9, y - h * 1.16, 1), (gx + w * .7, y - h * 1.0, 1), (gx - w * .7, y - h * 1.0, 1)], .2, 2.8, [([(gx - w * v, y - h * 1.02), (gx - w * v * .8, y - h * 1.34)], [.4, 1.3, .4]) for v in (-.5, -.2, .2, .5)], .24, 14); s.part(pl.box(gx - w * .66, y - h * 1.02, gx + w * .66, y - h * .74), .12, 2.8, (), .2, 10); [s.part(pl.box(gx + d * w * .36 if d > 0 else gx - w * .78, y - h * .76, gx + w * .78 if d > 0 else gx - w * .36, y), .2, 3., (), .24, 14) for d in (-1, 1)]
    pl.wall(s, (x0, y), (gx - w * .78, y), h * .62, h * .62, 5, .16, 'round', h * .2, 2.6, 3); pl.wall(s, (gx + w * .78, y), (x1, y), h * .62, h * .62, 5, .16, 'round', h * .2, 2.6, 4); g = np.random.RandomState(7); [pl.coconut(s, x, y - h * .4, h * g.uniform(1.1, 1.6), g.uniform(-.14, .14)) for x in np.linspace(x0 + 40, x1 - 40, 7)]; [pl.thatch(s, x, y - h * .62, h * .7, h * .34) for x in np.linspace(x0 + 90, x1 - 90, 5) if abs(x - gx) > h * .8]


# ---------------------------------------------------------------- the kings of the forest
def forestkings_story_1(folder):
    """Samrat Samudragupta stands on the last low hill of the plain with two of his men, and before them valley opens behind valley."""
    s = Scene('forestkings_story_1', 1401); one(s, 'samudragupta', (520, 1240), 1.08, False, ((-112, -620), (-30, -520)), ((112, -650), (220, -640)), ('open', 'open'), (.1, -.1), step=.4, seed=1411); guard(s, 'gupta', (250, 1260), .90, False, 'bow', 1412); s.pale = .95; guard(s, 'gupta', (70, 1240), .84, False, 'shield', 1413); s.pale = 1.
    s.hill([(-60, 1460), (-60, 1240), (200, 1238), (500, 1244), (700, 1262), (860, 1330), (980, 1460)], .16, 4.2, 24, 12, 3); s.pale = .8; pl.forest(s, 1330, 860, 1640, 170, seed=4); ranges(s, 1080, 5, 120, 61, .74, .11); s.pale = 1.; s.sky(300, .12, 5); s.save(folder, 1404, 1438)
def forestkings_story_2(folder):
    """Samrat Samudragupta walks through an empty forest village and stops at a cold hearth; an archer behind him lowers his bow."""
    s = Scene('forestkings_story_2', 1402); one(s, 'samudragupta', (700, 1384), 1.12, False, ((-112, -620), (-40, -510)), ((108, -630), (150, -510)), ('open', 'open'), (.1, .1), tilt=16, step=.6, seed=1421); f = ((112, -610), (176, -510)); at, k = (250, 1360), .96; one(s, 'gupta', at, k, False, ((-104, -620), (-50, -510)), f, ('open', held(s, at, k, False, f, 860, lean=.5)), (.1, .2), step=.5, seed=1422)
    [pl.stick(s, (1060 + 14 * i, 1376 - 14 * (i % 2)), (1100 + 18 * i, 1350 + 16 * (i % 2)), 6, .7) for i in range(4)]
    for x, y, r in ((1010, 1384, 30), (1060, 1398, 34), (1120, 1392, 32), (1170, 1376, 28), (1120, 1356, 24), (1050, 1356, 24)): s.part([(x - r, y, 1), (x - r * .9, y - r * .5), (x - r * .1, y - r * .74), (x + r * .8, y - r * .5), (x + r, y, 1), (x, y + 6)], .16, 2.8, (), .3, 10)
    pl.pot(s, 1260, 1388, 46, .3); s.pale = .9; bamboohut(s, 1430, 1290, 330, 380); s.pale = .75; bamboohut(s, 980, 1190, 230, 260); bamboohut(s, 480, 1170, 190, 210); s.pale = .7; pl.teak(s, 1200, 1210, 1000); pl.teak(s, 90, 1190, 960); pl.teak(s, 720, 1150, 860); s.pale = .5; pl.forest(s, 1130, 40, 1600, 260, seed=8); s.pale = 1.; s.ground(1396, 40, 1600, 12, .4); GR(s, ((60, 1.), (1580, 1.))); s.save(folder, 1404, 1438)
def forestkings_story_3(folder):
    """A king of the forest stands on the road behind a row of his archers, and on a small path at the edge of the wood Samrat Samudragupta comes round with a few men."""
    s = Scene('forestkings_story_3', 1403); k = .84
    for i, x in enumerate((230, 480, 730)): f = ((106, -640), (176, -640)); at = (x, 1384 - 8 * (i % 2)); one(s, 'forestman', at, k, True, ((-104, -620), (-50, -510)), f, ('open', held(s, at, k, True, f, 880)), (.1, -.2), seed=1431 + i)
    s.pale = .96; one(s, 'forestking', (960, 1290), .92, True, ((-116, -620), (-30, -520)), ((112, -640), (80, -520)), ('fist', 'open'), (.1, .1), step=.3, seed=1435); s.pale = .8; one(s, 'samudragupta', (1370, 1010), .46, True, ((-112, -620), (-30, -540)), ((104, -640), (180, -650)), ('open', 'open'), (.1, .0), step=.8, seed=1436); [guard(s, 'gupta', (x, y), kk, True, a, 1437 + i) for i, (x, y, kk, a) in enumerate(((1470, 990, .42, 'bow'), (1560, 980, .40, 'shield')))]
    s.pale = .85; pl.path(s, [(620, 1010), (600, 1130), (560, 1250), (420, 1420)], 40, 330); pl.path(s, [(1640, 990), (1420, 1018), (1240, 1040), (1080, 1010)], 20, 46); s.pale = .75; pl.teak(s, 1230, 1190, 1020); pl.teak(s, 1480, 1230, 1080); pl.forest(s, 960, 1050, 1640, 280, seed=9); s.pale = .6; s.hill([(860, 1010), (980, 680), (1160, 500), (1380, 440), (1720, 420)], .18, 3., 30, 26, 6); s.hill([(-60, 1010), (-20, 560), (140, 500), (300, 620), (440, 840), (540, 1010)], .18, 3., 30, 26, 7); s.pale = 1.; s.ground(1396, 40, 1600, 12, .4); GR(s, ((60, 1.), (1100, .9), (1580, 1.))); s.save(folder, 1404, 1438)
def forestkings_truth_1(folder):
    """Harishena sits before Samrat Samudragupta and holds up a very short palm leaf, and both look at how little is on it."""
    s = Scene('forestkings_truth_1', 1404); k = 1.10; at = (430, 1370); one(s, 'plainking', at, k, False, ((-104, -290), (0, -220)), ((116, -320), (196, -430)), ('open', ('open', lambda: s.part([(at[0] + 176 * k, at[1] - 520 * k, 1), (at[0] + 262 * k, at[1] - 532 * k, 1), (at[0] + 268 * k, at[1] - 500 * k, 1), (at[0] + 182 * k, at[1] - 488 * k, 1)], .03, 2.4, [([(at[0] + 192 * k, at[1] - 506 * k), (at[0] + 240 * k, at[1] - 512 * k)], [.4, 1., .4])], .16, 6), 0)), (.1, -.3), pose='sit', tilt=-6, seed=1441, over=shawl(.02), head=dict(hat=topknot, moustache='down', age=0, face=dict(jaw=-1, nose=.4, mature=.6)), jewel=False)
    one(s, 'samudragupta', (1140, 1210), 1.08, True, ((-116, -290), (20, -230)), ((112, -300), (176, -210)), ('open', 'open'), (.1, .0), pose='sit', lean=6, tilt=2, seed=1442, dress='jama', boots=False, sash=.5); s.part(pl.box(800, 1216, 1480, 1290), .22, 3.6, (), .24, 20, deco=lambda: band(s.P, [(806, 1240), (1474, 1240)], 16, 30, m='flower')); [s.part(pl.box(x, 1290, x + 44, 1390), .3, 3.2, (), .24, 10) for x in (840, 1396)]; s.pale = .55; halls(s, (90, 700, 1300)); s.pale = 1.; s.ground(1394, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def forestkings_truth_2(folder):
    """A king of the forest sits on a rock with two of his people and looks out over his valley at evening."""
    s = Scene('forestkings_truth_2', 1405); one(s, 'forestking', (660, 1120), 1.10, False, ((-116, -290), (-90, -180)), ((112, -280), (176, -200)), ('open', 'open'), (.1, .1), pose='sit', tilt=-5, seed=1451); one(s, 'forestwife', (370, 1130), .80, False, ((-104, -240), (0, -190)), ((104, -240), (150, -170)), ('open', 'open'), (.1, .1), pose='sit', seed=1452); s.pale = .95; f = ((106, -640), (170, -650)); at = (890, 1160); one(s, 'forestman', (at[0] - 760, at[1] + 10), .84, False, ((-104, -620), (-50, -510)), f, ('open', held(s, (at[0] - 760, at[1] + 10), .84, False, f, 880)), (.1, -.2), seed=1453); s.pale = 1.
    s.rock([(-20, 1480, 1), (-20, 1190, 1), (120, 1140), (420, 1128), (840, 1130), (930, 1180), (970, 1290), (1030, 1480, 1)], .2, 4.2, 10, 60); s.pale = .8; pl.forest(s, 1340, 1030, 1640, 190, seed=12); s.pale = .7; pl.path(s, [(1180, 900), (1240, 980), (1130, 1060), (1220, 1160), (1100, 1290)], 20, 90, .2, 30); s.pale = .6; pl.forest(s, 1130, 760, 1640, 110, seed=13); s.pale = .5; pl.tableland(s, [(700, 860), (860, 720), (1300, 700), (1560, 740), (1660, 800)], None, 1000, 1000) if False else s.hill([(700, 1010), (820, 760), (900, 690), (1300, 676), (1520, 690), (1640, 800), (1720, 1010)], .14, 3., 30, 20, 8); s.pale = .36; RIDGE(s, [820, 800, 810, 780, 790, 770, 785, 770, 780], .1, 70, 65); s.pale = 1.; within(s, s.y < 800, lambda: s.glow(1120, 760, 400, .44)); s.sky(300, .12, 7); s.save(folder, 1404, 1438)
def forestkings_truth_3(folder):
    """A lord of a later time hands a thin copper plate to a farmer at a village near Khoh; any marks on the plate are too far away to read."""
    s = Scene('forestkings_truth_3', 1406); k = 1.12; at = (500, 1384); w = lambda x, y: (at[0] + x * k, at[1] + y * k); plate = lambda: s.part([(*w(150, -640), 1), (*w(300, -650), 1), (*w(306, -560), 1), (*w(156, -548), 1)], .30, 3., [([w(170, -620 + 16 * i), w(230, -624 + 16 * i), w(288, -628 + 16 * i)], [.3, .8, .3]) for i in range(4)], .26, 12, .2)
    one(s, 'plainking', at, k, False, ((-40, -600), (150, -560)), ((112, -640), (220, -610)), (('open', plate, 0), 'open'), (-.1, -.1), lean=3, step=.3, seed=1461, over=shawl(.12), head=dict(moustache='up', tone=.05, saffron=.4)); one(s, 'farmer', (1120, 1384), 1.0, True, ((-60, -600), (110, -590)), ((112, -620), (216, -600)), ('open', 'open'), (-.1, -.1), lean=5, tilt=4, seed=1462, head=dict(hat=turban(0, False), age=1, moustache='down'))
    s.pale = .75; pl.hut(s, 1430, 1230, 300, 260); pl.hut(s, 830, 1130, 190, 160); s.pale = .6; pl.field(s, 1030, 1140, 40, 640, 300, 10); s.pale = .5; s.hill([(900, 1060), (1060, 800), (1240, 640), (1440, 600), (1720, 560)], .14, 3., 30, 26, 9); s.pale = .4; RIDGE(s, [980, 978, 980, 970, 940, 880, 840, 800, 780], .08, 50, 67); s.pale = 1.; s.sky(380, .12, 3); s.ground(1394, 40, 1600, 12, .4); GR(s, ((60, 1.), (1590, 1.))); s.save(folder, 1404, 1438)
def forestkings_truth_4(folder):
    """The old king of the Long Valley walks away along a forest path with a child by the hand, and both have their backs to us."""
    s = Scene('forestkings_truth_4', 1407); x, y, k = 760, 1384, 1.10; bow(s, (x - 124 * k, y - 510 * k), 900 * k, True, k, 0.); X = lambda a, b: (x + a * k, y + b * k); hand = [X(118, -500), X(128, -460), X(150, -440)]
    s.part([X(100, -520), X(130, -505), X(152, -462), X(160, -424), X(138, -420), X(112, -470)], .10, 3., (), .28, 8); frombehind(s, (x, y), k, 'hair', False, 1, .4, 1., .06); q = .56; frombehind(s, (x + 230 * k, y - 6), q, 'hair', False, 2, 0.)
    a = V3(*X(150, -436)); c = V3(x + 230 * k - 88 * q, y - 6 - 760 * q); s.part([tuple(a + (-8, 0)), tuple(a + (10, -4)), tuple(c + (10, -8)), tuple(c + (16, 24)), tuple(a + (6, 34))], .10, 2.8, (), .26, 7)
    s.pale = .9; pl.path(s, [(900, 760), (880, 900), (800, 1080), (840, 1420)], 26, 460, .26, 26); s.pale = .85; trunk_(s, 150, 1370, 1420, 86); pl.roots(s, 150, 1372, 110); trunk_(s, 1480, 1350, 1400, 96); pl.roots(s, 1480, 1352, 120); s.pale = .7; trunk_(s, 420, 1190, 1230, 46); pl.roots(s, 420, 1192, 64); trunk_(s, 1230, 1170, 1210, 50); pl.roots(s, 1230, 1172, 68); s.pale = .55; [pl.teak(s, xx, yy, hh) for xx, yy, hh in ((290, 1080, 880), (560, 1010, 800), (1070, 1000, 800), (1360, 1070, 880))]; s.pale = .4; pl.forest(s, 960, 40, 1600, 420, seed=15); s.pale = 1.; [pl.fern(s, xx, 1392, 120) for xx in (60, 330, 1300, 1590)]; s.ground(1396, 40, 1600, 10, .4); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Kanchi
def kanchi_story_1(folder):
    """Samrat Samudragupta reins in his horse at the head of a tired column and sees Kanchi in the plain before him."""
    s = Scene('kanchi_story_1', 1501); q = dict(WHO['samudragupta']); [q.pop(n, None) for n in ('boots', 'dress', 'leg')]; WHO['samudragupta_rides'] = q; astride(s, 'samudragupta_rides', (720, 1376), .98, False, near=((-108, -622), (0, -640)), hand='fist', legs='stand', tone=.12, hseed=6, tilt=-4, seed=1511)
    for i, (x, y, kk, a) in enumerate(((330, 1370, .90, 'shield'), (130, 1350, .84, 'bow'), (30, 1290, .70, 'none'))): s.pale = 1. - .06 * i; guard(s, 'gupta', (x, y), kk, False, a, 1512 + i, tilt=10, lean=4)
    s.pale = .8; cityofkanchi(s, 1010, 1640, 900, 110, 1310); s.pale = .6; pl.water(s, 1010, 1070, 900, 1640, .10, 16); [s.P.b([(x, y), (x + 150, y - 8), (x + 330, y + 4)], [1., 7., 1.], tone=.26, dry=.9) for x, y in ((980, 1110), (1200, 1090), (1300, 1130), (1060, 990))]; s.P.ink(tone=.5); s.pale = .4; RIDGE(s, [860, 858, 860, 856, 858, 855, 857, 855, 856], .06, 20, 71, 60); s.pale = 1.; s.sky(420, .12, 9); s.ground(1396, 40, 1600, 12, .4); GR(s, ((60, 1.), (1120, .9), (1580, 1.))); s.save(folder, 1404, 1438)
def kanchi_story_2(folder):
    """Prince Vishnugopa stands on the wall beside a small boy and shows him the three camps that have come to help."""
    s = Scene('kanchi_story_2', 1502); one(s, 'vishnugopa', (420, 1190), 1.10, False, ((-112, -620), (-30, -520)), ((130, -690), (250, -720)), ('open', 'point'), (.1, .0), step=.3, seed=1521); one(s, 'mularaja', (720, 1200), .62, False, ((-90, -600), (10, -560)), ((92, -620), (150, -640)), ('open', 'open'), (.1, .0), tilt=-6, seed=1522, dress='dhoti', sash=None, beads=True, pattern=(36, .7))
    F = pl.Face(V3(-20, 1196), V3(1660, 1196), V3(1660, 1460), V3(-20, 1460)); pl.stones(s, F, 5, keep=.6, seed=9); s.part([(-20, 1192, 1), (1660, 1200, 1), (1660, 1470, 1), (-20, 1470, 1)], .2, 4.2, (), .26, 50); s.pale = .95; pl.wall(s, (820, 1196), (1660, 1200), 120, 120, 2, .18, 'round', 90, 3.4, 5) ; s.pale = .8
    for i, (x, y, h) in enumerate(((880, 990, 90), (1190, 930, 80), (1490, 980, 90))): pl.camp(s, y, x - 130, x + 130, 4, h, .08 + .07 * i, 6 + i, 1, 1)
    s.pale = .55; pl.water(s, 1040, 1080, 700, 1640, .10, 14); [pl.coconut(s, x, 890, 150, .1) for x in (700, 1040, 1350, 1600)]; s.pale = .4; RIDGE(s, [850, 848, 850, 846, 848, 845, 847, 845, 846], .06, 20, 73, 60); s.pale = 1.; s.sky(380, .12, 13); s.save(folder, 1404, 1438)
def kanchi_story_3(folder):
    """Three kings stand upright and unbound before Samrat Samudragupta, who holds the sword of one of them and thinks."""
    s = Scene('kanchi_story_3', 1503); k = 1.12; at = (390, 1384); w = lambda x, y: (at[0] + x * k, at[1] + y * k); one(s, 'samudragupta', at, k, False, ((-90, -590), (40, -540)), ((112, -620), (190, -556)), (('fist', lambda: sheathed(s, w(-60, -540), w(330, -560), k), 9), 'open'), (.0, .0), tilt=14, step=.3, seed=1531)
    for i, (x, wh, f) in enumerate(((910, 'ugrasena', ((108, -630), (120, -500))), (1190, 'hastivarman', ((108, -630), (30, -540))), (1460, 'nilaraja', ((108, -630), (130, -510))))): s.pale = 1. - .03 * i; one(s, wh, (x, 1380 - 6 * i), 1.0, True, ((-112, -620), (-60, -500)), f, ('open', 'open'), (.1, .1), tilt=-4, step=.25, seed=1532 + i)
    s.pale = .6; pl.camp(s, 1080, 520, 1600, 7, 90, .10, 8, 1, 2); s.pale = .7; river(s, 1090, 1170, 20, 1620, .12, 20); s.pale = .45; [pl.coconut(s, x, 1000, 240, .1 * (-1) ** i) for i, x in enumerate((140, 700, 1090, 1600))]; s.pale = 1.; s.sky(330, .12, 10); s.ground(1394, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def kanchi_story_4(folder):
    """Old men and women from a far village wait at the edge of the camp and ask a guard for their king; beside the guard stands a closed chest."""
    s = Scene('kanchi_story_4', 1504); pl.chest(s, 1130, 1390, 230, 150); guard(s, 'gupta', (1370, 1380), 1.04, True, 'shield', 1541)
    for i, (x, wh, kk, h, f, hd) in enumerate(((740, 'southman', 1.0, 'open', ((112, -640), (216, -640)), dict(age=1, beard='short')), (480, 'southwife', .98, 'open', ((92, -630), (130, -560)), dict(age=1)), (230, 'southman', .96, 'stick', ((112, -640), (150, -720)), dict(age=1, moustache='down')))): at = (x, 1384); one(s, wh, at, kk, False, ((-100, -620), (0, -560)), f, ('open', ('fist', (lambda at=at, kk=kk: pl.stick(s, (at[0] + 156 * kk, at[1] - 850 * kk), (at[0] + 150 * kk, at[1] + 6), 8, .4)), 7) if h == 'stick' else 'open'), (.1, .0), lean=6, tilt=2, step=.3, seed=1542 + i, head=hd)
    s.pale = .85; one(s, 'southwife', (70, 1310), .78, False, ((-88, -616), (0, -560)), ((92, -630), (130, -560)), ('open', 'open'), (.1, .1), lean=5, seed=1546); s.pale = .7; pl.belltent(s, 1520, 1230, 260, 260); pl.path(s, [(560, 960), (640, 1040), (520, 1150), (620, 1260), (520, 1420)], 14, 170); s.pale = .6; pl.water(s, 930, 1000, 700, 1640, .14, 26, 1., False); [pl.coconut(s, x, 1010, 260, .1) for x in (330, 440)]; s.pale = .7; [s.P.b([(x - w_, y + 6), (x, y - 14), (x + w_, y + 2)], [2., v, 2.], tone=t, dry=.95) for x, y, w_, v, t in ((980, 640, 300, 46, .34), (1240, 590, 330, 52, .4), (1130, 700, 380, 40, .3), (1380, 680, 230, 34, .34))]; s.P.ink(tone=.6); pl.rain(s, 40, .2, 730, 920, .3, 60) if False else None; s.pale = 1.; s.ground(1394, 40, 1600, 12, .4); GR(s, ((60, 1.), (960, .8), (1590, 1.))); s.save(folder, 1404, 1438)
def kanchi_truth_1(folder):
    """Samrat Samudragupta gives a southern king his umbrella back with both hands, and the king takes it without bowing."""
    s = Scene('kanchi_truth_1', 1505); k = 1.10; at = (440, 1384); x = at[0] + 222 * k; pl.umbrella(s, x, 250, 1100, 180, .5); one(s, 'samudragupta', at, k, False, ((-40, -600), (186, -560)), ((112, -650), (200, -700)), ('fist', 'fist'), (-.1, -.1), lean=3, step=.4, seed=1551); one(s, 'ugrasena', (960, 1384), 1.08, True, ((-40, -600), (150, -590)), ((112, -650), (240, -680)), ('open', 'open'), (-.1, -.1), step=.3, tilt=-3, seed=1552, head=dict(age=1, moustache='up'))
    s.pale = .85; one(s, 'southman', (1230, 1310), .72, False, ((-104, -620), (-40, -520)), ((112, -640), (206, -640)), ('open', 'fist'), (.1, .0), seed=1553); s.horse((1440, 1306), .56, True, legs='stand', tone=.12, seed=5); s.pale = .6; pl.path(s, [(1300, 960), (1380, 1040), (1290, 1130), (1420, 1260)], 14, 130); [pl.coconut(s, x_, 1040, 280, .1 * (-1) ** i) for i, x_ in enumerate((110, 740, 1060, 1590))]; s.pale = .4; RIDGE(s, [960, 955, 958, 950, 955, 948, 952, 945, 950], .06, 30, 75, 50); s.pale = 1.; s.sky(240, .12, 16); s.ground(1394, 40, 1600, 12, .4); GR(s, ((60, 1.), (1590, 1.))); s.save(folder, 1404, 1438)
def kanchi_truth_2(folder):
    """A king of the south sits again on his own veranda, and two servants load a gift on a quiet elephant for the long road north."""
    s = Scene('kanchi_truth_2', 1506); one(s, 'hastivarman', (380, 1180), 1.02, False, ((-116, -290), (-20, -220)), ((112, -290), (200, -280)), ('open', 'open'), (.1, .0), pose='sit', tilt=2, seed=1561, head=dict(saffron=.45)); s.part(pl.box(40, 1186, 720, 1250), .16, 3.6, (), .24, 18, deco=lambda: band(s.P, [(46, 1218), (714, 1218)], 15, 28, m='flower')); s.part(pl.box(20, 1250, 740, 1392), .24, 3.6, [([(60 + 90 * i, 1290), (120 + 90 * i, 1294)], [.4, 1.6, .4]) for i in range(7)], .26, 30); s.pale = .8; [pl.pillar(s, x, 560, 1186, 24, 'wada', .18, 3., .8) for x in (90, 670)]; pl.thatch(s, 380, 560, 700, 330); s.pale = .7; s.part(pl.box(120, 620, 640, 1186), .22, 2.6, [([(170 + 60 * i, 640), (170 + 60 * i, 1170)], [.4, 1.2, .4]) for i in range(8)], .24, 40); s.pale = 1.
    k = .80; a = (850, 1388); pl.chest(s, a[0] + 178 * k, a[1] - 486 * k, 170, 110); one(s, 'southman', a, k, False, ((-90, -590), (110, -500)), ((112, -610), (240, -520)), ('open', 'open'), (.0, .0), tilt=-6, step=.4, seed=1562); on = s.mount((1310, 1376), .56); r = on((560, 90)); s.part([(r[0] - 120, r[1] - 50, 1), (r[0] + 90, r[1] - 60, 1), (r[0] + 116, r[1] - 26), (r[0] + 96, r[1] + 10, 1), (r[0] - 116, r[1] + 16, 1), (r[0] - 138, r[1] - 18)], .16, 3., [([(r[0] - 100 + 50 * i, r[1] - 52), (r[0] - 92 + 50 * i, r[1] + 10)], 1.6) for i in range(4)], .24, 16, pattern=(30, .8)); b_ = on((842, 206)); one(s, 'southman', (b_[0], b_[1] - 4), .34, False, ((100, -190), (170, -196)), None, ('fist', None), (0., 0.), pose='sit', lean=4, seed=1563); s.elephant((1310, 1376), .56, legs='stand', seed=6); s.pale = .6; [pl.coconut(s, x, 1150, 700, .12 * (-1) ** i) for i, x in enumerate((830, 1580))]; s.pale = 1.; s.ground(1394, 760, 1600, 9, .4); GR(s, ((790, .8), (1590, 1.))); s.save(folder, 1404, 1438)
def kanchi_truth_3(folder):
    """Samrat Samudragupta stands in the rain under a tree and looks south, while Harishena beside him holds his palm leaf closed."""
    s = Scene('kanchi_truth_3', 1507); one(s, 'samudragupta', (820, 1384), 1.12, False, ((-112, -620), (-20, -540)), ((104, -630), (30, -556)), ('open', 'open'), (.1, .1), step=.3, seed=1571); k = 1.0; at = (460, 1384); one(s, 'plainking', at, k, False, ((-90, -610), (30, -560)), ((104, -620), (110, -520)), (('open', lambda: leaf(s, (at[0] + 10, at[1] - 590), -.35, .9), 0), 'open'), (.0, .1), tilt=8, step=.3, seed=1572, over=shawl(.02), head=dict(hat=topknot, moustache='down', age=0, face=dict(jaw=-1, nose=.4, mature=.6)), jewel=False)
    pl.mango(s, 560, 1376, 1330); pl.rain(s, 170, .20, 60, 1390, .42, 70); s.pale = .8; pl.water(s, 1010, 1240, 860, 1640, .16, 50); pl.water(s, 1020, 1160, 20, 420, .14, 14); s.pale = .45; pl.forest(s, 1010, 900, 1640, 80, seed=17); RIDGE(s, [930, 925, 930, 920, 925, 915, 920, 915, 918], .08, 40, 77); s.pale = 1.; pl.splashes(s, 1396, 60, 1580, 26); s.ground(1396, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def kanchi_truth_4(folder):
    """Four kings ride side by side towards Kanchi, as our story imagines it, and Prince Vishnugopa comes out of the gate to meet them on foot."""
    s = Scene('kanchi_truth_4', 1508); s.pale = .95; one(s, 'vishnugopa', (1230, 1370), .86, True, ((-112, -640), (-130, -520)), ((112, -650), (216, -690)), ('open', 'open'), (.1, -.1), step=.7, seed=1581); s.pale = 1.
    for i, (x, y, kk, wh, t, h) in enumerate(((420, 1380, .76, 'ugrasena', .08, 5), (560, 1330, .70, 'hastivarman', .28, 9), (680, 1284, .64, 'nilaraja', .14, 7), (780, 1240, .58, 'southman', .22, 8))): s.pale = 1. - .07 * i; astride(s, wh, (x, y), kk, False, near=((-108, -622), (0, -640)), hand='open', legs='walk', tone=t, hseed=h, seed=1582 + i, look_back=i == 3, beads=True, over=None, head=dict(hat=highcap) if i == 3 else {})
    s.pale = .85; cityofkanchi(s, 980, 1680, 1180, 330, 1440); s.pale = .6; pl.field(s, 1040, 1150, 20, 940, 500, 12); s.pale = .45; [pl.coconut(s, x, 1040, 220, .1) for x in (120, 330, 900)]; RIDGE(s, [960, 955, 958, 950, 955, 948, 952, 945, 950], .06, 30, 79, 50); s.pale = 1.; s.sky(330, .12, 21); s.ground(1396, 40, 1600, 12, .4); GR(s, ((60, 1.), (1590, 1.))); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Puri of the western sea
def openchest(s, x, y, w, h):
    """An empty chest, its lid thrown back; one looks into it from a little above."""
    a, c = x - w / 2, x + w / 2; t = y - h * .62; b_ = t - h * .24
    s.part([(a, t, 1), (c, t, 1), (c, y, 1), (a, y, 1)], .24, 3.6, [([(a + 6, t + h * .16), (c - 6, t + h * .16)], 1.6)], .28, 20, deco=lambda: [band(s.P, [(v, t + 4), (v, y - 4)], 11, 26, m='stud', lw=1.6) for v in (a + w * .2, c - w * .2)]); s.part([(a, t, 1), (c, t, 1), (c - w * .05, b_, 1), (a + w * .05, b_, 1)], .72, 2.8, (), .2, 14)
    s.part([(a + w * .05, b_, 1), (c - w * .05, b_, 1), (c - w * .02, b_ - h * .50, 1), (x, b_ - h * .60), (a + w * .02, b_ - h * .50, 1)], .36, 3.4, [([(a + w * .1, b_ - h * .1), (a + w * .08, b_ - h * .44)], [.4, 1.6, .4]), ([(c - w * .1, b_ - h * .1), (c - w * .08, b_ - h * .44)], [.4, 1.6, .4])], .3, 18)
def puri_story_1(folder):
    """Pulakeshin II, just made king, opens an empty chest before two of his men, and one points to the west."""
    s = Scene('puri_story_1', 1601); one(s, 'pulakeshin', (440, 1384), 1.12, False, ((-90, -600), (90, -470)), ((116, -620), (214, -470)), ('open', 'open'), (.2, .3), lean=9, tilt=14, step=.4, seed=1611, head=dict(face=dict(mature=-.5))); openchest(s, 770, 1392, 330, 210)
    soldiers(s, (1090, 1380), .98, 1612, True); one(s, 'chalukya2', (1310, 1376), .98, False, ((-104, -620), (-30, -540)), ((150, -700), (270, -730)), ('open', 'point'), (.1, .0), look_back=True, step=.4, seed=1613); s.pale = .6; stonehall(s, (100, 610, 1240, 1570)); s.pale = 1.; s.ground(1396, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def puri_story_2(folder):
    """The lord of Puri walks along his harbour in the morning, and two merchants put down their bales to greet him."""
    s = Scene('puri_story_2', 1602); one(s, 'lordofpuri', (440, 1384), 1.14, False, ((-112, -620), (-30, -520)), ((112, -640), (206, -650)), ('open', 'open'), (.1, .0), step=.7, seed=1621)
    [one(s, 'gujarati', (x, 1384), .96, True, ((-90, -610), (60, -640)), ((104, -620), (150, -640)), ('open', 'open'), (.0, .0), lean=10, tilt=6, step=.3, seed=1622 + i, head=dict(hat='wound', tone=.04 + .12 * i, moustache=('down', 'up')[i]), over=shawl(.04 + .14 * i)) for i, x in enumerate((970, 1290))]; [bale(s, x, 1392, w_, h_) for x, w_, h_ in ((1130, 150, 110), (1470, 170, 120))]
    s.pale = .85; oldship(s, 820, 1170, 420, False, .75, .3); s.pale = .7; headland(s, 1060, 1640, 1120, 150, 6); s.pale = .8; pl.water(s, 1110, 1270, 20, 1620, .14, 50); s.pale = .6; pl.waves(s, 1080, 30, 1000, 14, 2, 50); s.pale = 1.; s.sky(360, .12, 3); s.ground(1396, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def bale(s, x, y, w, h):
    """A bale of cloth bound with cord."""
    s.part([(x - w * .5, y, 1), (x - w * .54, y - h * .5), (x - w * .46, y - h, 1), (x, y - h * 1.06), (x + w * .46, y - h * .98, 1), (x + w * .54, y - h * .5), (x + w * .5, y, 1)], .12, 3., [([(x + w * v, y - h * 1.02), (x + w * v * 1.1, y - h * .5), (x + w * v, y - 4)], 2.2) for v in (-.24, .24)] + [([(x - w * .5, y - h * .5), (x, y - h * .44), (x + w * .5, y - h * .5)], 2.2)], .26, 18)
def puri_story_3(folder):
    """Pulakeshin II stands on the bank of a wide creek at low water, and one soldier wades in up to his knees to try the ground."""
    s = Scene('puri_story_3', 1603); one(s, 'pulakeshin', (420, 1384), 1.12, False, ((-112, -620), (-30, -520)), ((104, -630), (30, -550)), ('open', 'open'), (.1, .1), step=.3, seed=1631, head=dict(face=dict(mature=-.5))); s.pale = .95; [s.P.b([(x, y), (x + 90, y - 5), (x + 190, y + 3)], [1., 5., 1.], tone=.6, dry=.7) for x, y in ((1000, 1202), (1090, 1210), (1200, 1200))]; s.P.ink(); pl.water(s, 1196, 1330, 760, 1640, .15, 40)
    k = .80; at = (1130, 1310); f = ((112, -620), (176, -600)); within(s, s.y < 1200, lambda: one(s, 'chalukya', at, k, False, ((-104, -620), (-10, -560)), f, ('open', ('fist', lambda: s.spear((at[0] + 172 * k, at[1] - 1000 * k), (at[0] + 180 * k, at[1] - 60 * k), 5, 90), 7)), (.1, .0), lean=6, tilt=14, seed=1632, shield=False))
    s.pale = .75; mud_(s, 1070, 1190); s.pale = .7; headland(s, 760, 1600, 1060, 170, 8); s.pale = .5; pl.water(s, 960, 1030, 20, 760, .12, 20, 1., False); s.pale = 1.; s.sky(420, .12, 8); s.ground(1396, 40, 760, 8, .4); GR(s, ((60, 1.), (700, .8))); s.save(folder, 1404, 1438)
def mud_(s, y0, y1):
    """Bare mud at low water, pools between."""
    g = np.random.RandomState(4)
    for i in range(16): x = g.uniform(20, 1400); w = g.uniform(130, 330); y = g.uniform(y0, y1); s.P.b([(x, y), (x + w * .5, y - 6), (x + w, y + 3)], [1.5, g.uniform(5, 10), 1.], tone=.34, dry=.9)
    s.P.ink(tone=.5 * s.pale); [s.wash(s.P.inside([(x - w, y), (x, y - 9), (x + w, y), (x, y + 9)]), None, .1, .14 * s.pale, .8) for x, y, w in ((260, 1130, 120), (620, 1100, 100), (900, 1150, 110), (1380, 1120, 130))]
def puri_story_4(folder):
    """Three big ships lie off the coast with their sails half down, and a sailor in the nearest one shades his eyes and looks for a place to land."""
    s = Scene('puri_story_4', 1604)
    def crew(X, y): one(s, 'fisher', (X(.165), y + 40), .44, False, ((-104, -620), (-40, -520)), ((60, -690), (96, -850)), ('open', 'open'), (.1, .2), lean=5, seed=1641); one(s, 'fisher', (X(-.33), y + 30), .40, False, ((-104, -620), (-140, -540)), ((104, -630), (30, -560)), ('open', 'open'), (.1, .1), seed=1642, head=dict(tone=.02))
    pl.waves(s, 1330, 30, 1610, 24, 3, 70); oldship(s, 560, 1300, 860, False, .45, .3, crew); s.pale = .75; oldship(s, 1170, 1120, 400, False, .45, .24); s.pale = .6; oldship(s, 1420, 1050, 270, False, .45, .2); s.pale = .8; pl.waves(s, 1180, 900, 1610, 16, 2, 54); s.pale = .7; pl.wall(s, (1080, 900), (1660, 880), 60, 60, 3, .2, 'round', 26, 2.4, 4); [soldiers(s, (x, 838), .15, 1643 + i, True, 'chalukya') for i, x in enumerate((1230, 1480))]; s.pale = .5; [pl.coconut(s, x, 850, 170, .1 * (-1) ** i) for i, x in enumerate((1140, 1340, 1420, 1600))]; pl.water(s, 930, 1080, 20, 1620, .10, 40, 1., False); s.pale = 1.; s.save(folder, 1404, 1438)
def puri_truth_1(folder):
    """Ravikirti stands on a hill above the sea with his palm leaf, and before him so many sails lie on the water that sea and sky run into each other."""
    s = Scene('puri_truth_1', 1605); k = 1.10; at = (380, 1290); one(s, 'ravikirti', at, k, False, ((-90, -620), (46, -600)), ((106, -640), (200, -680)), (('open', lambda: leaf(s, (at[0] + 64 * k, at[1] - 596 * k), -.12, 1.), 0), 'open'), (.0, -.3), step=.4, seed=1651); s.hill([(-60, 1460), (-60, 1280), (200, 1284), (460, 1296), (640, 1340), (800, 1460)], .16, 4.2, 24, 10, 3)
    g = np.random.RandomState(5)
    for j, (y, L, p, n) in enumerate(((1270, 300, .85, 3), (1120, 210, .66, 5), (1000, 150, .52, 7), (910, 104, .4, 10), (840, 74, .32, 13), (780, 52, .26, 16))):
        for i in range(n): x = 720 + (900 / n) * (i + .5) + g.uniform(-20, 20) if j < 2 else 60 + (1540 / n) * (i + .5) + g.uniform(-14, 14); s.pale = p; smallship(s, x, y + g.uniform(-14, 14), L * g.uniform(.86, 1.1), bool(i % 3 == 1))
        s.pale = p * .8; pl.waves(s, y + 30, 620 if j < 2 else 30, 1610, 12 - j, 1, 60 - 6 * j)
    s.pale = 1.; s.save(folder, 1404, 1438)
def smallship(s, x, y, L, flip=False):
    """A ship of the fleet, far off: hull and three narrow sails."""
    for v, H in ((-.22, .56), (.04, .64), (.30, .54)): m = x + (-1 if flip else 1) * v * L; w = .10 * L; t = y - L * (.10 + H); s.part([(m - w, t, 1), (m + w, t - 2, 1), (m + w * 1.12, t + H * L * .4), (m + w, y - L * .13, 1), (m - w, y - L * .13, 1), (m - w * .9, t + H * L * .4)], .04, max(1.3, L / 150), (), .22, L * .03)
    d = -1 if flip else 1; s.part([(x - d * L * .52, y - L * .19, 1), (x - d * L * .34, y - L * .11), (x, y - L * .09), (x + d * L * .34, y - L * .11), (x + d * L * .54, y - L * .2, 1), (x + d * L * .40, y - L * .02), (x, y + 2), (x - d * L * .40, y - L * .02)], .34, max(1.4, L / 140), (), .26, L * .03)
def puri_truth_2(folder):
    """The lord of Puri walks down to the shore and lays his sword on the wet sand; nobody stands behind him to force him."""
    s = Scene('puri_truth_2', 1606); k = 1.14; at = (620, 1366); w = lambda x, y: (at[0] + x * k, at[1] + y * k); one(s, 'lordofpuri', at, k, False, ((-90, -360), (110, -180)), ((116, -340), (250, -150)), ('open', 'open'), (.5, .6), pose='kneel', lean=22, tilt=10, seed=1661, sword=False)
    sheathed(s, w(70, -34), w(470, -14), k * 1.1); s.pale = .9; [s.P.b([(x, y), (x + 170, y - 8), (x + 380, y + 4)], [1., 6., 1.], tone=.4, dry=.85) for x, y in ((900, 1330), (1130, 1290), (760, 1270), (1240, 1350), (980, 1390))]; s.P.ink(tone=.6); s.pale = .8; pl.waves(s, 1210, 30, 1610, 18, 3, 64); s.pale = .7; pl.water(s, 1010, 1170, 20, 1620, .13, 40, 1., False); s.pale = .6; headland(s, 60, 560, 1010, 110, 9); [pl.stick(s, (x, 940), (x, 1070), 7, .4) for x in (900, 990, 1080)]; s.part(pl.box(860, 944, 1120, 962), .2, 2.4, (), .2, 6); s.pale = 1.; within(s, s.y < 1004, lambda: s.glow(1300, 1000, 360, .46)); s.sky(420, .12, 19); s.save(folder, 1404, 1438)
def puri_truth_3(folder):
    """Two people of our time stand on a hill with a map between them, and each points to a different headland."""
    s = Scene('puri_truth_3', 1607); m = lambda: s.part([(700, 740, 1), (780, 726), (880, 742), (960, 728, 1), (968, 900, 1), (880, 916), (780, 898), (694, 912, 1)], .02, 3., [([(780, 728), (780, 896)], [.8, 1.4, .8]), ([(880, 742), (880, 914)], [.8, 1.4, .8]), ([(716, 860), (760, 800), (830, 820), (900, 770), (950, 780)], [.5, 1.6, .5]), ([(800, 870), (840, 850), (870, 872)], [.5, 1.3, .5])], .16, 18)
    m(); one(s, 'villagewife', (560, 1330), 1.02, False, ((-60, -620), (170, -560)), ((112, -690), (250, -770)), ('open', 'point'), (-.1, .0), step=.3, seed=1671, coat=.10, skirt=.12, head=dict(age=1, tone=.0, saffron=.5)); one(s, 'gupta', (1060, 1330), 1.06, True, ((-60, -620), (126, -560)), ((-150, -700), (-270, -760)), ('open', 'point'), (-.1, .0), look_back=True, step=.4, seed=1672, coat=.04, skirt=.04, jewel=False, sash=None, hem=None, over=None, leg=.44, head=dict(hat='bare', moustache=None, face=dict(mature=-.2)))
    s.hill([(-60, 1470), (-60, 1370), (260, 1340), (700, 1330), (1100, 1334), (1400, 1356), (1700, 1390), (1700, 1470)], .16, 4.2, 30, 14, 3); s.pale = .6; s.hill([(-60, 1130), (-20, 1010), (120, 950), (260, 970), (380, 1060), (440, 1130)], .16, 3., 20, 14, 4); s.hill([(1240, 1120), (1320, 1030), (1450, 960), (1600, 950), (1720, 980), (1720, 1120)], .16, 3., 20, 14, 5); s.pale = .5; s.hill([(740, 1010), (800, 960), (880, 940), (960, 966), (1010, 1010)], .14, 2.6, 14, 10, 6); pl.water(s, 1000, 1290, 20, 1620, .11, 80, 1., False); s.pale = 1.; s.sky(460, .12, 12); s.save(folder, 1404, 1438)
def puri_truth_4(folder):
    """Two fishermen wade home over the creek with a net between them, and the water is just coming back round their feet."""
    s = Scene('puri_truth_4', 1608); y = 1350; [s.P.b([(x, y + dy), (x + 100, y + dy - 6), (x + 220, y + dy + 3)], [1., 5., 1.], tone=.6, dry=.7) for x, dy in ((330, -4), (460, 12), (900, -6), (1040, 10), (1200, -10))]; s.P.ink(); pl.water(s, 1346, 1438, 20, 1620, .14, 40)
    k = 1.0; A, B = (430, 1386), (1090, 1376); dr = lambda f_: within(s, s.y < 1362, f_); net(s, (A[0] + 160 * k, A[1] - 540 * k), (B[0] - 176 * k, B[1] - 560 * k), 210); dr(lambda: one(s, 'fisher', A, k, False, ((-104, -620), (-120, -500)), ((112, -620), (166, -540)), ('open', 'fist'), (.1, .1), step=.6, lean=3, seed=1681, head=dict(age=1))); dr(lambda: one(s, 'fisher', B, k, False, ((-120, -620), (-180, -560)), ((112, -620), (150, -510)), ('fist', 'open'), (.1, .1), step=.8, lean=3, seed=1682, head=dict(moustache='up', tone=.02)))
    s.pale = .8; pl.water(s, 1110, 1330, 20, 1620, .12, 60); s.pale = .36; smallship(s, 1430, 1050, 120); s.pale = .5; pl.forest(s, 1100, 20, 1000, 80, seed=18); ranges(s, 1000, 3, 80, 90, .5, .1); s.pale = 1.; s.sky(420, .12, 23); s.save(folder, 1404, 1438)
def net(s, a, c, d):
    """A fishing net that hangs between two hands."""
    a, c = V3(*a), V3(*c); T = lambda t: a * (1 - t) + c * t; lo = lambda t: T(t) + (0, d * math.sin(3.1416 * (.06 + .88 * t)) ** .7); hi = lambda t: T(t) + (0, d * .22 * math.sin(3.1416 * t))
    for i in range(26):
        t = i / 25
        for e in (.16, -.16): u = min(1, max(0, t + e)); s.P.f([hi(t), (hi(t) + lo(u)) / 2, lo(u)], .9)
    for v in (.3, .6): s.P.f([hi(t) * (1 - v) + lo(t) * v for t in np.linspace(0, 1, 20)], 1.)
    s.P.b([hi(t) for t in np.linspace(0, 1, 16)], [2., 3., 2.], dry=.2); s.P.b([lo(t) for t in np.linspace(0, 1, 16)], [1.6, 2.6, 1.6], dry=.3); s.P.ink(); [s.part([(p[0] - 9, p[1]), (p[0], p[1] - 9), (p[0] + 9, p[1]), (p[0], p[1] + 9)], .4, 1.8, (), .2, 4) for p in (lo(t) for t in np.linspace(.08, .92, 8))]


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
