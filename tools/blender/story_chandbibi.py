#!/usr/bin/env python3
"""Story drawings of Sultana Chand Bibi: the siege of Ahmadnagar 1595-96 and the battle near Sonpet 1597.

    OVER=1.5 python3 tools/blender/story_chandbibi.py <folder> <names…>

Mail, sword and a veil below the eyes: told by Ferishta, who lived in the Deccan then. No likeness of hers is known; the look is ours. She is never shown hurt."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3
from story_drawings import RIDGE, WHO, within, town
from story_ancient import one, held, onelephant, turban, shawl, halls
from story_akbar import GR, foot_, end, bank, bread
from story_prithviraj import mounted, saddle, sleeper
from story_hammir import frame, far_, spearman, lowtable, opening
from story_sanga import tentwall, drawn, lying, closed
from story_bajirao import rubble


# ---------------------------------------------------------------- people
CF = dict(nose=.2, hook=.2, brow=.4, eye=.3, mature=.4, skin=-.1)
WHO.update(
    chand=dict(dress='ghagra', mail=True, coat=.20, skirt=.04, pattern=(50, .8), belt=True, jewel=False, head=dict(hat='veil', moustache=None, saffron=.5, tone=0., face=dict(CF))),
    chandrobe=dict(dress='ghagra', coat=.08, skirt=.04, pattern=(50, .8), jewel=False, head=dict(hat='veil', moustache=None, saffron=.5, tone=0., face=dict(CF))),
    nurse=dict(dress='sari', coat=.16, skirt=.08, jewel=False, head=dict(hat='veil', moustache=None, tone=.10)),
    noble_a=dict(coat=.06, skirt=.04, pattern=(44, .9), sash=.0, braids=False, belt=True, head=dict(hat='mughal', moustache='down', beard='short', tone=.04, face=dict(nose=.5, hook=.4, jaw=-.6, mature=.4, skin=.1))),
    noble_b=dict(coat=.24, skirt=.14, sash=.0, braids=False, belt=True, head=dict(hat='wound', moustache='down', tone=.16, face=dict(nose=-.2, jaw=1.2, mature=.2, skin=.4))),
    noble_c=dict(coat=.14, skirt=.06, pattern=(48, .9), sash=.0, braids=False, belt=True, head=dict(hat='wound', moustache='up', age=1, tone=.02, face=dict(nose=.3, hook=.6, jaw=.2, mature=1., skin=.0))),
    noble_d=dict(coat=.04, skirt=.10, plain=True, sash=.0, braids=False, belt=True, head=dict(hat='mughal', moustache='thin', tone=.18, face=dict(nose=.2, jaw=-.4, mature=-.4, skin=-.2))),
    digger=dict(dress='dhoti', skirt=.08, jewel=False, head=dict(hat=turban(0, False), moustache='down', tone=.06, face=dict(skin=.6))),
    digwoman=dict(dress='sari', coat=.20, skirt=.10, jewel=False, head=dict(hat='veil', moustache=None, tone=.12)),
    builder=dict(coat=.05, skirt=.04, plain=True, sash=.0, braids=False, head=dict(hat='wound', moustache='down', beard='full', age=1, tone=.02, face=dict(nose=.4, jaw=-.9, mature=1., skin=.4))),
    oldman=dict(dress='dhoti', skirt=.04, jewel=False, head=dict(hat=turban(0, False), moustache='down', age=1, tone=.02, face=dict(jaw=-.4, mature=1., skin=.6))),
    envoy_m=dict(coat=.10, skirt=.05, pattern=(40, 1.), sash=.0, braids=False, head=dict(hat='mughal', moustache='down', beard='short', age=1, tone=.10, face=dict(nose=.1, hook=.1, jaw=.8, mature=.8, skin=-.3))),
    suhail=dict(coat=.03, mail=False, skirt=.02, plain=True, belt=True, braids=False, sash=.0, sword=True, head=dict(hat='wound', moustache=None, tone=.02, saffron=.5, face=dict(nose=-.7, hook=-.9, brow=.1, chin=.5, jaw=.9, lip=1., mature=.2, skin=1.9))),
    deccani=dict(coat=.12, skirt=.08, plain=True, belt=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', beard='short', tone=.10, face=dict(skin=.4))),
    deccani2=dict(coat=.03, skirt=.03, plain=True, belt=True, braids=False, sash=.0, head=dict(hat='mughal', moustache='thin', tone=.02, face=dict(skin=.6))),
    rahim=dict(coat=.18, skirt=.06, pattern=(40, .9), belt=True, braids=False, sash=.0, sword=True, head=dict(hat='mughal', moustache='down', beard='short', tone=.04, face=dict(nose=.4, hook=.3, brow=.2, chin=.0, jaw=-.8, mature=.1, skin=-.3))),
    traitor=dict(coat=.40, skirt=.34, plain=True, belt=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', beard='short', tone=.3, face=dict(nose=.3, jaw=.2, mature=.2, skin=.2))))
def chand(s, at, k, flip=False, near=((-104, -620), (-40, -510)), far=((112, -620), (140, -500)), hands=('open', 'open'), turns=(.1, .1), who='chand', **z): return one(s, who, at, k, flip, near, far, hands, turns, **z)
def fortwall(s, x0, x1, y, h, seed=5, tone=.16):
    """The wall of Ahmadnagar: round towers, dark stone, leaf-shaped battlements."""
    [pl.bastion(s, x, y, h * 1.12, h * .34, None, tone + .04, line=2.6, seed=int(x)) for x in np.linspace(x0 + h * .4, x1 - h * .4, 3)]; pl.wall(s, (x0, y), (x1, y), h * .86, h * .86, 6, tone, 'leaf', h * .15, 2.8, seed)


# ---------------------------------------------------------------- Ahmadnagar
def ahmednagar_story_1(folder):
    """Four groups of nobles pull at four corners of the same carpet, and a rider in the door has brought a stranger's flag."""
    s = Scene('ahmednagar_story_1', 7001); y = 900
    one(s, 'noble_a', (250, 1384), .94, False, ((20, -600), (190, -520)), ((150, -600), (250, -530)), ('fist', 'fist'), (.1, .1), lean=-12, step=1.2, seed=7002); one(s, 'noble_b', (1390, 1384), .94, True, ((20, -600), (190, -520)), ((150, -600), (250, -530)), ('fist', 'fist'), (.1, .1), lean=-12, step=1.2, seed=7003)
    top = [(420, 886), (600, 936), (810, 956), (1020, 936), (1210, 886)]; low = [(470, 1030), (640, 1092), (815, 1110), (990, 1092), (1160, 1030)]; mid = lambda q: [(a + (c - a) * q, b_ + (d - b_) * q) for (a, b_), (c, d) in zip(top, low)]
    s.part([(*top[0], 1), *top[1:4], (*top[4], 1), (*low[4], 1), *low[3:0:-1], (*low[0], 1)], .10, 3.4, [(mid(.22), [.8, 1.6, .8]), (mid(.78), [.8, 1.6, .8])], .28, 30, deco=lambda: (band(s.P, mid(.5), 16, 30, m='leaf'), band(s.P, mid(.10), 6, 18, m='stud'), band(s.P, mid(.90), 6, 18, m='stud')))
    s.pale = .9; one(s, 'noble_c', (560, 1250), .70, False, ((20, -620), (150, -470)), ((150, -620), (220, -470)), ('fist', 'fist'), (.2, .2), lean=-8, tilt=8, seed=7004); one(s, 'noble_d', (1080, 1250), .70, True, ((20, -620), (150, -470)), ((150, -620), (220, -470)), ('fist', 'fist'), (.2, .2), lean=-8, tilt=8, seed=7005)
    s.pale = .8; pl.throne(s, 250, 1010, .5) if 0 else None; s.pale = .75; s.flag((925, 980), (918, 400), 110, .4); mounted(s, 'mughal', (825, 1010), .40, True, near=((-150, -640), (-176, -700)), hands=('open', 'reins'), legs='stand', seed=7006); frame(s, 820, 330, 1190, 440, 44); s.pale = .6; s.P.b([(20, 1194), (640, 1194)], [.6, 2.4, .6], dry=.3); s.P.b([(1000, 1194), (1620, 1194)], [.6, 2.4, .6], dry=.3); s.P.ink(); s.pale = 1.; GR(s, 1400); end(s, folder)
def ahmednagar_story_2(folder):
    """Sultana Chand Bibi, without armour, lifts the small boy on to the throne and keeps her hand on his back."""
    s = Scene('ahmednagar_story_2', 7011); one(s, 'boy', (1010, 1150), .54, False, ((-104, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', sash=.2, dress='coat', coat=.06, skirt=.04, seed=7012); chand(s, (640, 1384), 1.02, False, ((-60, -560), (110, -440)), ((150, -580), (280, -420)), turns=(.1, -.1), who='chandrobe', lean=6, tilt=14, seed=7013); pl.seat(s, 1010, 1384, 560, 240); s.pale = .9; one(s, 'nurse', (300, 1370), .88, False, ((-60, -560), (30, -470)), ((112, -560), (60, -460)), tilt=12, seed=7014)
    s.pale = .6; pl.arcade(s, (90, 820, 1550), 260, 30, 150, .1, 3., 'cusp', 7, 60); [pl.pillar(s, x, 260, 1310, 30, 'bijapur', .14) for x in (90, 820, 1550)]; s.pale = 1.; GR(s, 1400); end(s, folder)
def ahmednagar_story_3(folder):
    """By night Sultana Chand Bibi holds a lamp over a pit, and a man lays his ear to the ground."""
    s = Scene('ahmednagar_story_3', 7021); k = 1.0; at = (470, 1370); p = (260, -560); h = (at[0] + (p[0] + 34) * k, at[1] + (p[1] + 14) * k); s.part([(h[0] - 54, h[1] - 6, 1), (h[0], h[1] + 4), (h[0] + 60, h[1] - 12, 1), (h[0] + 40, h[1] + 24), (h[0] - 30, h[1] + 26)], .3, 2.8, (), .26, 7); s.part([(h[0] + 34, h[1] - 10), (h[0] + 46, h[1] - 56, 1), (h[0] + 62, h[1] - 14)], 0, 1.4, (), 0, 0, .9); chand(s, at, k, far=((150, -620), p), hands=('open', 'open'), turns=(.1, .0), lean=4, tilt=18, seed=7022)
    s.part([(700, 1360, 1), (780, 1326), (960, 1318), (1110, 1336), (1160, 1366), (1080, 1400), (900, 1410), (760, 1398)], .86, 3.4, (), .1, 30); listener(s, (1260, 1384), .84); s.pale = .7; fortwall(s, -20, 1660, 1230, 420, 5); s.pale = 1.; s.night(.54, 1200, None, 44, [(h[0] + 46, h[1] - 30, 330)]); GR(s, 1402); end(s, folder)
# The man who listens at the ground: on one knee, the other foot before him, his ear on the soil.
def listener(s, at=None, k=1.):
    Pp = lambda *p: list(p); ln = 3.0
    C = (1238, 1343); sn, cs = math.sin(.10), math.cos(.10)
    F = lambda *p: [(C[0] - cs * v - sn * u, C[1] + sn * v - cs * u, *c) for u, v, *c in p]      # the face from the front, lying on its side: u to its left, v to the crown
    # the arm: the elbow out, the hand flat on the ground before him
    s.part(Pp((1290, 1380, 1), (1262, 1384), (1238, 1392), (1226, 1399), (1236, 1404), (1246, 1402), (1240, 1409), (1254, 1411), (1276, 1409), (1296, 1402, 1)), .10, 2.2, [(Pp((1240, 1399), (1256, 1395), (1272, 1393)), [.3, 1., .3]), (Pp((1250, 1405), (1264, 1401), (1276, 1400)), [.3, 1., .3])], .16, 5, open=(1,))
    s.part(Pp((1322, 1300), (1344, 1304), (1356, 1334), (1355, 1372), (1338, 1394), (1312, 1402), (1290, 1406, 1), (1284, 1379, 1), (1308, 1370), (1314, 1354), (1306, 1328)), .0, 2.6, [(Pp((1334, 1318), (1342, 1344), (1334, 1370)), [.4, 1.7, .4]), (Pp((1322, 1366), (1314, 1380), (1298, 1388)), [.4, 1.4, .4])], .24, 10, open=(0,))
    # the head: turban, face, moustache, eyes wide awake
    s.part(F((-37, 24, 1), (-44, 38), (-34, 60), (0, 71), (34, 60), (45, 38), (38, 24, 1), (0, 31)), .0, 2.6, [(F((-41, 34), (0, 42), (42, 34)), [.4, 1.2, .4]), (F((-41, 44), (-4, 53), (40, 45)), [.4, 1.1, .4]), (F((-30, 58), (2, 62), (28, 59)), [.4, 1., .4]), (F((-16, 32), (6, 48), (12, 68)), [.4, 1.2, .4])], .22, 10)
    for q in (-1, 1): s.part(F((q * 2, -19), (q * 10, -18), (q * 19, -23), (q * 25, -31), (q * 15, -27), (q * 4, -25)), .84, .8, (), 0, 0)
    eye = lambda q: [(F((q * 26, 3), (q * 17, 8), (q * 7, 2)), [.6, 2., .8]), (F((q * 23, 0), (q * 16, -2), (q * 9, 1)), [.3, .8, .3]), (F((q * 17 - 1, 6), (q * 17, 2)), [2.4, 2.]), (F((q * 29, 14), (q * 18, 19), (q * 7, 14)), [.6, 2.3, .8])]
    s.part(F((-36, 26, 1), (-36, 2), (-31, -24), (-17, -46), (0, -53), (17, -46), (31, -24), (36, 2), (37, 26, 1)), .09, 2.5,
        eye(-1) + eye(1) + [(F((5, 8), (4, -4), (8, -11), (1, -15), (-5, -12)), [.3, 1., 1.2, 1., .3]), (F((-8, -34), (0, -36), (8, -34)), [.4, 1.3, .4]), (F((-5, -42), (1, -43), (6, -42)), [.2, .7, .2])], .20, 9, open=(1,))
    s.part(F((34, 10), (43, 12), (45, -3), (38, -14), (33, -9)), .10, 1.7, [(F((38, 6), (40, -2), (36, -8)), [.3, .9, .3])], .1, 3)
    s.part(Pp((1276, 1316, 1), (1296, 1306), (1326, 1294, 1), (1334, 1364, 1), (1306, 1374), (1276, 1370, 1)), .13, 2., [(Pp((1290, 1320), (1304, 1322), (1316, 1318)), [.4, 1.2, .4])], .2, 8, open=(1, 3))      # neck
    # the near leg: bare foot flat on the ground, knee up under the cloth
    s.part(Pp((1440, 1352, 1), (1446, 1376), (1438, 1391), (1400, 1393), (1362, 1392), (1354, 1385), (1376, 1376), (1398, 1364), (1404, 1346, 1)), .10, 2.6, [(Pp((1368, 1387), (1376, 1382)), [.9, .4]), (Pp((1426, 1364), (1433, 1374)), [.4, 1.2])], .2, 7, open=(1,))
    s.part(Pp((1500, 1196, 1), (1440, 1204), (1396, 1226), (1380, 1254), (1386, 1300), (1394, 1356, 1), (1420, 1364), (1452, 1358, 1), (1458, 1318), (1486, 1290), (1530, 1262)), .06, ln, [(Pp((1398, 1250), (1440, 1244), (1494, 1222)), [.4, 2., .4]), (Pp((1396, 1268), (1432, 1282), (1476, 1262)), [.5, 2.2, .4]), (Pp((1404, 1280), (1416, 1318), (1412, 1352)), [.4, 1.8, .4]), (Pp((1432, 1294), (1442, 1322), (1436, 1350)), [.4, 1.5, .4])], .28, 17)
    # back and chest: low in front, the hips high
    s.part(Pp((1300, 1304, 1), (1336, 1262), (1392, 1212), (1450, 1176), (1504, 1166), (1540, 1186), (1546, 1222), (1510, 1262, 1), (1430, 1312), (1370, 1356), (1322, 1366, 1)), .0, ln, [(Pp((1344, 1276), (1390, 1236), (1440, 1204)), [.4, 1.8, .4]), (Pp((1486, 1180), (1512, 1200), (1518, 1236)), [.4, 1.8, .4])], .28, 18)
    # the far leg: thigh upright, knee and shin on the ground, sole behind
    s.part(Pp((1500, 1200, 1), (1546, 1206), (1562, 1244), (1556, 1300), (1556, 1340), (1596, 1352), (1604, 1376), (1594, 1391), (1520, 1393), (1470, 1391), (1458, 1372), (1470, 1326), (1480, 1270)), .12, ln, [(Pp((1536, 1230), (1534, 1290), (1504, 1350)), [.5, 2.2, .4]), (Pp((1510, 1260), (1504, 1310), (1484, 1354)), [.4, 1.8, .4]), (Pp((1500, 1374), (1550, 1368), (1588, 1370)), [.4, 1.6, .4])], .28, 18)
    s.part(Pp((1590, 1356, 1), (1610, 1348), (1622, 1360), (1620, 1382), (1608, 1391), (1588, 1391, 1)), .14, 2.4, (), .2, 5, open=(1,))
def ahmednagar_truth_1(folder):
    """A woman and an old man lift a wet sack out of a tunnel, and a mason lays the first stone of a new wall."""
    s = Scene('ahmednagar_truth_1', 7041); pl.sack(s, 480, 1040, 190, 170, .3); one(s, 'digwoman', (260, 1384), .92, False, ((-20, -560), (150, -480)), ((130, -560), (190, -420)), ('open', 'open'), (.2, .3), lean=8, tilt=14, seed=7042); one(s, 'oldman', (700, 1384), .92, True, ((-20, -560), (150, -480)), ((130, -560), (190, -420)), ('open', 'open'), (.2, .3), lean=8, tilt=14, seed=7043); s.part([(330, 1392, 1), (350, 1300), (420, 1240), (510, 1236), (580, 1290), (610, 1392, 1)], .86, 3.4, (), .1, 24)
    k = .96; at = (1330, 1384); c = (at[0] - 200 * k, at[1] - 250 * k); s.part([(c[0] - 90, c[1] - 50, 1), (c[0] + 60, c[1] - 54, 1), (c[0] + 64, c[1] + 40, 1), (c[0] - 92, c[1] + 44, 1)], .12, 3.2, (), .3, 12); one(s, 'builder', at, k, True, ((-20, -330), (150, -250)), ((130, -350), (230, -250)), ('open', 'open'), (.2, .1), pose='kneel', lean=10, tilt=16, seed=7044); [s.part([(1020 + 96 * i, 1290, 1), (1110 + 96 * i, 1288, 1), (1112 + 96 * i, 1390, 1), (1018 + 96 * i, 1392, 1)], (.18, .1, .24)[i], 3., (), .3, 12) for i in range(2)]
    s.pale = .75; rubble(s, 560, 1080, 1290); fallenwall(s, 1210, 520); s.pale = 1.; s.dust(950, 1120, .2); GR(s, 1400); end(s, folder)
def fallenwall(s, y, h):
    """The wall of the fort with a gap of 25 metres in it."""
    s.part([(-20, y - h, 1), (300, y - h, 1), (350, y - h * .84), (330, y - h * .66), (420, y - h * .52), (440, y - h * .34), (560, y - h * .2), (620, y, 1), (-20, y, 1)], .16, 3.2, [([(x, y - h * q), (x + 130, y - h * q - 4)], [.4, 1.4, .4]) for q, x in ((.8, 40), (.6, 120), (.42, 30), (.24, 260), (.7, 180))], .28, 40)
    s.part([(1660, y - h, 1), (1390, y - h, 1), (1330, y - h * .8), (1360, y - h * .62), (1270, y - h * .5), (1250, y - h * .3), (1130, y - h * .18), (1060, y, 1), (1660, y, 1)], .16, 3.2, [([(x, y - h * q), (x + 130, y - h * q - 4)], [.4, 1.4, .4]) for q, x in ((.8, 1460), (.6, 1400), (.42, 1480), (.24, 1290), (.7, 1500))], .28, 40); [s.part([(x - 34, y - h, 1), (x - 34, y - h - 40), (x, y - h - 74), (x + 34, y - h - 40), (x + 34, y - h, 1)], .12, 2.8, (), .26, 10) for x in (40, 120, 200, 270, 1440, 1520, 1600)]
def ahmednagar_truth_2(folder):
    """Sultana Chand Bibi stands on the broken wall with a drawn sword; two elephants are led away because she has said no."""
    s = Scene('ahmednagar_truth_2', 7051); at = (640, 1010); k = .94; p = (-172, -718); chand(s, at, k, near=((-128, -620), (-170, -740)), far=((130, -640), (240, -640)), hands=(('fist', lambda: blade(s, (at[0] + p[0] * k, at[1] + p[1] * k), -.9, 380), 5), 'open'), turns=(.1, -.9), seed=7052)
    breach(s, 640, 1404, 520, 400); s.pale = .85; s.elephant((1330, 1360), .44, False, legs='walk', cloth=False); one(s, 'driver', (1010, 1384), .40, False, ((-104, -620), (-60, -500)), ((130, -700), (190, -820)), ('open', 'open'), seed=7053); s.pale = .75; s.elephant((1480, 1190), .28, False, legs='walk', cloth=False); s.pale = .6; fortwall(s, 1000, 1660, 1130, 330, 5); s.pale = 1.; s.dust(1010, 1200, .3); s.pale = .7; [s.flag((x, 1130), (x, 900 + 14 * i), 60, .3) for i, x in enumerate((50, 130, 210))]; s.pale = 1.; GR(s, 1404); end(s, folder)
def breach(s, x, y, w, h, seed=5):
    """A slope of broken wall, block on block, on which somebody stands."""
    g = np.random.default_rng(seed); n = 8
    for r_ in range(n):
        yy = y - h + (r_ + .5) * h / n; W = w * (.26 + .74 * (r_ + 1) / n); m = max(3, int(W / 48))
        for i in range(m):
            if r_ and g.random() < .16: continue
            c = x - W + (i + .5) * 2 * W / m + g.normal() * 8; u, v, a = W / m * g.uniform(.92, 1.2), h / n * g.uniform(.56, .74), g.uniform(-.3, .3); q, d = math.cos(a), math.sin(a); s.part([(c + p * u * q - z * v * d, yy + p * u * d * .6 + z * v * q, 1) for p, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float(g.choice([.06, .12, .18, .26])), 2.8, (), .28, 9)
    s.part([(x - w * .30, y - h, 1), (x + w * .30, y - h, 1), (x + w * .62, y - h * .55), (x + w * 1.05, y, 1), (x - w * 1.05, y, 1), (x - w * .62, y - h * .55)], .2, 2.6, (), .3, 40)
def blade(s, h, a=-.36, l=430):
    """A drawn straight sword held up in the fist h."""
    u = V3(math.sin(a), -math.cos(a)); n = V3(-u[1], u[0]); H = V3(*h); q = lambda t, w: tuple(H + u * t + n * w); s.part([(*q(30, -11), 1), q(l * .8, -10), (*q(l, 0), 1), q(l * .8, 10), (*q(30, 11), 1)], .0, 2.8, [([q(40, 0), q(l * .86, 0)], [.5, 1.6, .4])], .2, 5); s.part([(*q(22, -34), 1), (*q(32, -34), 1), (*q(32, 34), 1), (*q(22, 34), 1)], .5, 2.2, (), .1, 3); s.P.b([q(24, 0), q(-34, 0)], [7., 8., 5.], dry=0.); s.P.ink()
def ahmednagar_truth_3(folder):
    """At dawn Sultana Chand Bibi, tired, hands Prince Murad's envoy a paper, and both look at the bread on the table."""
    s = Scene('ahmednagar_truth_3', 7061); k = 1.04; at = (430, 1384); p = (240, -590); c = (at[0] + (p[0] + 36) * k, at[1] + (p[1] - 10) * k); chand(s, at, k, far=((130, -540), p), hands=('open', ('open', lambda: s.letter((at[0] + 232 * k, at[1] - 566 * k), -.12, 1.25), 0)), turns=(.1, .0), tilt=16, seed=7062); one(s, 'envoy_m', (1150, 1384), 1.0, True, ((-104, -620), (-60, -500)), ((130, -630), (240, -560)), tilt=16, seed=7063); bread(s, (770, 1174), 60); lowtable(s, 790, 1392, 360, 210) ; canvas = tentwall
    s.pale = .7; [pl.curtain(s, a, b_, 260, 1240, d, .1, tie=.6) for a, b_, d in ((-20, 220, -1), (1430, 1660, 1))]; s.pale = .5; fortwall(s, 560, 1100, 1120, 150, 5); s.pale = 1.; within(s, s.y < 1090, lambda: s.glow(820, 960, 330, .5)); GR(s, 1398); end(s, folder)


# ---------------------------------------------------------------- Sonpet
def sonpet_story_1(folder):
    """Suhail Khan bows from the saddle to three flags that have never stood together before."""
    s = Scene('sonpet_story_1', 7071); mounted(s, 'suhail', (440, 1384), .96, False, near=((-110, -600), (30, -650)), hands=('open', 'reins'), turns=(-.2, .2), legs='stand', tone=.05, hseed=6, lean=10, tilt=12, seed=7072)
    for i, (x, w, t) in enumerate(((1000, 'deccani', .4), (1240, 'deccani2', .12), (1470, 'deccani', .7))): at = (x, 1350 - 6 * i); q = .64; h = (at[0] - 150 * q, at[1] - 740 * q); s.pale = .9; s.flag((h[0], at[1]), (h[0], h[1] - 400), 150, t); one(s, w, at, q, True, ((104, -630), (140, -510)) if 0 else ((-104, -620), (-60, -500)), ((130, -640), (150, -740)), ('open', 'fist'), head=dict(tone=.03 + .08 * i, beard=(None, 'short', 'full')[i]), seed=7073 + i)
    s.pale = .6; [s.army(1140, a, a + 300, 9, 80, .3, flags=1, foot=.5, flip=True) for a in (640, 980, 1320)]; s.pale = 1.; far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def sonpet_story_2(folder):
    """Rahim closes a small book of poems, puts it in his coat and takes his sword."""
    s = Scene('sonpet_story_2', 7081); k = 1.10; at = (700, 1384); c = (at[0] + 98 * k, at[1] - 592 * k); book = lambda: s.part([(c[0] - 50, c[1] - 62, 1), (c[0] + 34, c[1] - 74, 1), (c[0] + 48, c[1] + 30, 1), (c[0] - 38, c[1] + 42, 1)], .5, 3., [([(c[0] - 36, c[1] - 50), (c[0] - 24, c[1] + 30)], 1.6)], .24, 6, deco=lambda: band(s.P, [(c[0] - 40, c[1] - 52), (c[0] + 28, c[1] - 62)], 4, 14, m='stud')); one(s, 'rahim', at, k, False, ((-70, -612), (45, -560)), ((165, -640), (110, -510)), (('open', book, 0), 'fist'), (-.1, .1), tilt=10, seed=7082)
    s.pale = .8; s.horse((1240, 1340), .66, True, legs='stand', tone=.1, seed=6, cloth=True); s.pale = .7; pl.water(s, 1130, 1230, 20, 1620, .16, 40); s.pale = .5; pl.forest(s, 1110, 40, 760, 60, seed=5); s.pale = 1.; far_(s, [1050, 1040, 1054, 1036, 1050, 1040, 1054]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def sonpet_story_3(folder):
    """Suhail Khan stands at night in the way of his own men, who already look at the enemy's tents."""
    s = Scene('sonpet_story_3', 7091); one(s, 'suhail', (980, 1384), 1.06, True, ((-150, -680), (-300, -700)), ((150, -680), (290, -690)), ('open', 'open'), (-.9, -.9), step=.7, seed=7092)
    for i, (w, x, y, q) in enumerate((('deccani', 470, 1384, .94), ('deccani2', 210, 1370, .90))): one(s, w, (x, y), q, False, step=.6, tilt=-2, head=dict(beard=('short', None)[i]), seed=7093 + i)
    s.pale = .85; one(s, 'deccani', (350, 1290), .74, False, head=dict(moustache='up', beard=None, tone=.2), seed=7096); s.pale = .7; pl.camp(s, 1140, 1230, 1620, 6, 80, seed=5, smoke=0); s.pale = 1.; s.night(.54, 1120, (330, 250, 46), 44); far_(s, [1110, 1100, 1114, 1096, 1110, 1100, 1114]); GR(s, 1396); end(s, folder)
def sonpet_truth_1(folder):
    """Two soldiers of two armies sit by the same small fire, and each believes that his side has won."""
    s = Scene('sonpet_truth_1', 7101); one(s, 'deccani', (470, 1384), .94, False, ((-100, -270), (10, -240)), ((130, -300), (236, -280)), ('open', 'open'), (.1, .0), pose='sit', lean=10, tilt=8, sword=False, seed=7102); one(s, 'mughal', (1190, 1384), .94, True, ((-100, -270), (10, -240)), ((130, -300), (236, -280)), ('open', 'open'), (.1, .0), pose='sit', lean=10, tilt=8, sword=False, seed=7103)
    pl.fire(s, (830, 1394), .8); s.pale = .8; s.shield((150, 1240), 90, .7, .9); pl.belltent(s, 1510, 1210, 130, 210); s.pale = 1.; s.night(.52, 1090, None, 60, [(830, 1300, 330)]); far_(s, [1070, 1060, 1074, 1056, 1070, 1060, 1074]); GR(s, 1402); end(s, folder)
def side(s, who, at, k, flip, seed):
    """A man who lies on the ground, leaning on one elbow, his face to the fire. at: the elbow."""
    x, y = at; d = -1 if flip else 1; q = WHO[who]; P = lambda *p: [(x + d * a * k, y + b_ * k, *c) for a, b_, *c in p]; ln = 3.3 * k ** .5; c = q['coat']; h = dict(q['head']); h['mouth'] = 1.; s.head((x + d * 6 * k, y - 318 * k), .17 * k, .05 * d, flip, seed=seed, **h)
    s.palm((x + d * 160 * k, y - 120 * k), .86 * k, -.5 if not flip else math.pi + .5, flip); s.part(P((-10, -310, 1), (50, -300), (74, -230), (150, -150, 1), (136, -116, 1), (50, -160), (10, -220)), c, ln, [(P((20, -280), (50, -210), (110, -150)), [.5, 1.8, .4])], .28, 12 * k)
    s.part(P((-70, -300, 1), (-20, -300), (0, -210), (4, -90), (28, -50), (110, -40, 1), (112, 0, 1), (0, 6), (-46, -20), (-60, -120)), c, ln, [(P((-30, -260), (-20, -120), (0, -40)), [.5, 2., .4])], .28, 14 * k); s.palm((x + d * 116 * k, y - 18 * k), .86 * k, 0. if not flip else math.pi, flip)
    s.part(P((-90, -320, 1), (0, -330), (50, -290), (30, -200), (-60, -110), (-190, -40), (-300, -10, 1), (-330, -130, 1), (-230, -190), (-150, -260)), c, ln, [(P((-80, -270), (-140, -170), (-260, -90)), [.5, 2.2, .4]), (P((-20, -270), (-60, -170), (-170, -80)), [.5, 2., .4])], .3, 26 * k)
    s.part(P((-300, -150, 1), (-380, -160), (-480, -130), (-560, -80, 1), (-560, -10, 1), (-420, 0), (-290, 0, 1)), q.get('skirt', .1), ln, [(P((-310, -130 + 28 * i), (-440, -120 + 26 * i), (-552, -66 + 14 * i)), [.6, 2., .5]) for i in range(4)], .28, 18 * k); s.part(P((-540, -74, 1), (-640, -56), (-700, -50, 1), (-700, 0, 1), (-540, 0, 1)), .12, ln, (), .3, 10 * k); s.part(P((-690, -54, 1), (-730, -100, 1), (-762, -96), (-756, -30), (-740, 2), (-690, 2, 1)), .5, ln, (), .3, 8 * k)
def sonpet_truth_2(folder):
    """Rahim sits on his horse at sunrise with a handful of men, too tired to lift his sword."""
    s = Scene('sonpet_truth_2', 7111); at = (640, 1384); k = 1.0; w = saddle(at, k); h = w(-150, -470); mounted(s, 'rahim', at, k, False, near=((-140, -610), (-150, -470)), hands=(('fist', lambda: blade(s, h, math.pi + .3, 360), 5), 'reins'), legs='stand', tone=.05, hseed=6, tilt=16, sword=False, seed=7112); s.pale = .85; mounted(s, 'mughal', (1470, 1330), .58, True, legs='stand', tone=.3, hseed=8, tilt=14, seed=7113); one(s, 'mughal_mail', (1330, 1250), .46, True, tilt=16, seed=7114); one(s, 'mughal', (110, 1340), .62, False, tilt=14, seed=7115)
    s.pale = .5; s.army(1090, 1180, 1620, 9, 40, .4, flags=1, foot=0.); s.pale = 1.; within(s, s.y < 1070, lambda: s.glow(1080, 1040, 330, .7)); s.dust(1060, 1130, .2); far_(s, [1070, 1060, 1074, 1056, 1070, 1060, 1074]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def sonpet_truth_3(folder):
    """Sultana Chand Bibi stands at a window with a letter in her hand; behind her in the doorway an officer has heard too much."""
    s = Scene('sonpet_truth_3', 7121); k = 1.04; at = (900, 1384); p = (230, -590); chand(s, at, k, far=((130, -540), p), hands=('open', ('open', lambda: s.letter((at[0] + 222 * k, at[1] - 564 * k), -.12, 1.15), 0)), turns=(.1, .0), who='chandrobe', seed=7122); s.pale = .92; one(s, 'traitor', (300, 1350), .92, False, look_back=False, tilt=4, seed=7123); s.part([(140, 480, 1), (470, 480, 1), (470, 1350, 1), (140, 1350, 1)], .66, 2.8, (), .1, 14); frame(s, 305, 480, 1350, 350, 46)
    s.pale = .75; opening(s, 1330, 1000, 240, 500, 'cusp', lambda: ([one(s, w, (x, 1010), .24, False, seed=7124 + i) for i, (w, x) in enumerate((('digger', 1296), ('nurse', 1360), ('digwoman', 1430), ('oldman', 1500)))], fortwall(s, 1130, 1530, 900, 120, 5))); s.pale = .6; s.P.b([(500, 1290), (1620, 1288)], [.6, 2.4, .6], dry=.3); s.P.ink(); s.pale = 1.; GR(s, 1400); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
