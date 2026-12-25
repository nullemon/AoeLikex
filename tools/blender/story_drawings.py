"""The drawings of the stories, one function for every paragraph of docs/writing/drawings.json, put together from the kit (storykit.py).
    python3 tools/blender/story_drawings.py <folder> haldighati_story_1 [more names]      gives <folder>/<name>_saffron_paper.jpg to look at, <name>_saffron.png and <name>_order.png for tools/story/still.py"""
import math, os, sys
import numpy as np
import hands, storykit as kit, storyplaces as pl
from storykit import Scene, sp, band, tassel, thick, V3


def haldighati_story_1(folder):
    """Maharana Pratap, upright on a low seat, gives the letter back unopened; the envoy bows with stiff lips. Behind them the pillars of a plain hall."""
    s = Scene('haldighati_story_1', 11); P = s.P
    k = 1.42; at = V3(478, 1192); w = lambda p: at + V3(*p) * k; c_ = w((244, -300))
    s.man(tuple(at), k, False, 'sit', 0, ((-116, -226), (24, -150)), ((132, -240), (212, -286)), ('open', ('open', lambda: s.letter(tuple(c_ + (10, -14)), -.14, 1.3), 0)), (.25, .2), coat=.28, skirt=.03, sash=.5, belt=True, pratap='bare', seed=71)
    # low seat with its cloth, bolster behind him
    s.part([(300, 880), (250, 860), (206, 890), (190, 980), (196, 1090), (216, 1180), (300, 1186)], .12, 3.4, [([(240, 880), (222, 990), (232, 1130)], [.8, 2.4, .6]), ([(290, 890), (284, 1000), (290, 1120)], [.6, 1.6, .4])], .3, 30, pattern=(44, 1.1))
    top = [(140, 1186, 1), (860, 1186, 1), (866, 1226, 1), (134, 1226, 1)]; s.part(top, .06, 3., (), .2, 10, deco=lambda: band(P, [(150, 1206), (500, 1206), (852, 1206)], 12, 26, m='flower'))
    s.part([(150, 1226, 1), (850, 1226, 1), (846, 1296, 1), (154, 1296, 1)], .5, 2.6, [([(160 + 46 * i, 1230), (164 + 46 * i, 1260), (160 + 46 * i, 1290)], [.6, 2., .6]) for i in range(15)], .3, 14)
    for x in (170, 494, 812): s.part([(x - 14, 1290, 1), (x + 18, 1290, 1), (x + 12, 1330), (x + 20, 1362, 1), (x - 16, 1362, 1), (x - 8, 1330)], .6, 2.6, (), .3, 8)
    # the envoy: both arms forward, back bent
    s.man((1272, 1368), 1.06, True, 'stand', 17, ((20, -590), (150, -500)), ((190, -640), (252, -520)), ('open', 'open'), (-.1, -.3), coat=.10, skirt=.04, pattern=(48, 1.), sword=True, braids=False, step=.35, tilt=10, head=dict(hat='mughal', moustache='down', nose=.4, mouth=1., tone=.04), seed=72)
    s.hall()
    s.pale = 1.; s.ground(1318, 40, 1600, 10, .34); s.ground(1386, 60, 1580, 8, .3)
    s.save(folder, 1404, 1438)



def shaft(s, w0, w1, turn, k, up, down, lean=0., w=6., blade=120, flip=False, ground=None):
    """What a man holds in his fist: a function that draws the spear through it. w0, w1: elbow and wrist in the picture; up, down: how far it reaches; ground: the height on which its foot stands."""
    a, b = V3(*w0), V3(*w1); t = math.atan2(*(b - a)[::-1]) + turn; c = b + V3(math.cos(t), math.sin(t)) * 34 * k; d = V3(math.sin(lean), -math.cos(lean)); down = down if ground is None else (c[1] - ground) / d[1]; return lambda: s.spear(tuple(c + d * up), tuple(c - d * down), w, blade)


def haldighati_story_2(folder):
    """Man Singh on his elephant looks at the narrow pass, a hand over his eyes against the sun."""
    s = Scene('haldighati_story_2', 12); P = s.P; k = .90; x, y = 560, 1366; on = s.mount((x, y), k); m = .60
    a = on((590, 62)); s.man((a[0], a[1] - 6), m, False, 'sit', 3, ((40, -430), (110, -520)), ((110, -190), (196, -76)), ('open', 'fist'), (-2.2, 0.), coat=.30, skirt=.05, pattern=(40, .7), sash=.5, belt=True, head=dict(hat='wound', moustache='down', nose=.4, tone=.14), seed=4)
    s.part([on((440, 60)) + (1,), on((450, -70)), on((486, -96)), on((506, -40)), on((506, 60)) + (1,)], .22, 3.2, [([on((456, -50)), on((470, 0)), on((464, 50))], [.6, 2., .5]), ([on((490, -80)), on((496, -20)), on((492, 50))], [.4, 1.6, .4])], .28, 18, pattern=(34, .7))
    s.part([on((430, 58)) + (1,), on((760, 58)) + (1,), on((752, 120)) + (1,), on((440, 120)) + (1,)], .08, 3.2, (), .2, 8, deco=lambda: band(P, [on((438, 90)), on((752, 90))], 16, 30, m='flower'))
    b = on((842, 206)); g_ = on((952, -26)); P.b([on((960, 118)), g_], [2.6, 2.2], dry=.1); P.b([g_, on((980, -36)), on((984, -12))], [2.4, 2.2, .5], dry=.1); P.ink()
    s.man((b[0], b[1] - 4), .52, False, 'sit', 10, ((100, -190), (170, -196)), None, ('fist', None), (0., 0.), coat=.04, skirt=.03, head=dict(hat='wound', moustache='thin', tone=.0), seed=6)
    s.elephant((x, y), k)
    # the pass: two steep hills that nearly touch, the road goes in between them, the sun stands low behind
    s.pale = .62; s.hill([(1446, 1066), (1462, 900), (1500, 700), (1540, 520), (1590, 420), (1640, 390), (1720, 380)], .15, 3.8, 30, 12, 3); s.hill([(960, 1066), (1010, 960), (1080, 800), (1150, 660), (1220, 560), (1262, 540), (1310, 620), (1360, 780), (1398, 940), (1410, 1066)], .18, 3.8, 34, 12, 5); s.pale = 1.
    P.b([(1420, 1066), (1416, 1130), (1380, 1230), (1300, 1340)], [2., 6., 9., 4.], tone=.18, dry=.95); P.b([(1440, 1066), (1470, 1130), (1500, 1230), (1500, 1350)], [2., 6., 9., 4.], tone=.18, dry=.95)
    s.glow(1404, 690, 300, .62)
    s.army(1040, 30, 420, 12, 116, .30, flags=2, foot=.4); s.ridge(np.linspace(0, s.W, 9), np.array([760, 740, 750, 716, 690, 640, 600, 560, 600.]), .09, 80, 1, 0); s.skyline('haldighati_2', 900, 3., .12, depth=60, seed=3, trees=40)
    s.dust(1310, 1440, .14); s.ground(1386, 40, 1600, 12, .4); [s.grass(gx, 1406, gk, 12) for gx, gk in ((60, 1.), (470, .7), (860, .8), (1180, 1.), (1560, 1.1))]
    s.sky(700, .13, 4); s.save(folder, 1404, 1438)


def haldighati_story_3(folder):
    """Hakim Khan Sur tightens his sword belt; beside him a Bhil archer on a rock lays an arrow to the string. Far off the front line of riders."""
    s = Scene('haldighati_story_3', 13); P = s.P
    s.man((400, 1360), 1.2, False, 'stand', 0, ((-128, -622), (0, -544)), ((114, -628), (46, -548)), ('fist', 'fist'), (.1, -.2), coat=.26, skirt=.08, pattern=(56, 1.1), sash=.5, belt=True, mail=True, step=.55, head=dict(hat='helmet_wound', moustache='down', beard='short', tone=.10), sword=True, seed=5)
    # the archer stands on the boulder, one foot higher; the string is only just drawn
    k = .92; at = V3(1110, 1012); w = lambda p: tuple(at + V3(*p) * k); st = V3(*w((84, -716))); g_ = V3(*w((286, -744))); e = [(g_[0] + a, g_[1] + b) for a, b in ((-70, -262), (-12, -216), (14, -110), (2, 0), (14, 110), (-12, 216), (-70, 262))]
    d = kit.unit(g_ + (0, -24) - st); tip = st + d * 330 * k; q = P.inside([st - (d[1] * 2.4, -d[0] * 2.4), tip - (d[1] * 2.4, -d[0] * 2.4), tip + (d[1] * 2.4, -d[0] * 2.4), st + (d[1] * 2.4, -d[0] * 2.4)]); n = V3(-d[1], d[0]); s.part([tuple(tip + n * 8) + (1,), tuple(tip + d * 40) + (1,), tuple(tip - n * 8) + (1,), tuple(tip + d * 6) + (1,)], .8, 1.6, (), 0, 0); [P.b([st + n * z, tip + n * z], [1.4, 1.5, 1.4], dry=.05, ends=(.02, .02)) for z in (-2., 2.)]
    for i in range(7): [P.b([st + d * (24 + 7 * i), st + d * (13 + 7 * i) + n * z * 10], [1.5, .4], dry=.2, n=8) for z in (-1, 1)]
    s.done(q)
    def bow():
        a_, b_ = kit.thick(sp(e, 90), [3., 6.5, 7.5, 6.5, 7.5, 6.5, 3.]); s.part([(*a_[0], 1), *a_[8:-4:8], (*a_[-1], 1), (*b_[-1], 1), *b_[-8:4:-8], (*b_[0], 1)], .34, 2.4, [([a_[j], b_[j]], 1.6) for j in (12, 26, 38, 52, 64, 78)], .24, 6)
    s.man(tuple(at), k, False, 'stand', 0, ((-124, -634), (52, -706)), ((150, -742), (254, -738)), ('fist', ('fist', bow, 7)), (.0, .1), dress='dhoti', step=1., feet=((-74, 0), (112, -54)), quiver=True, coat=0., skirt=.05, head=dict(hat='wound', moustache='thin', tone=.2), seed=9)
    for q_ in (e[0], e[-1]): P.b([q_, tuple(st)], 1.3, dry=.05, ends=(.02, .02))
    s.rock([(1140, 1130), (1160, 1020), (1200, 966), (1270, 956), (1350, 968), (1400, 1030), (1430, 1130)], .16, 3.6, 7, 30); s.rock([(850, 1372), (868, 1240), (900, 1130), (940, 1050), (1010, 1016), (1140, 1012), (1290, 1030), (1400, 1070), (1450, 1150), (1480, 1260), (1500, 1372)], .24, 4., 12, 60)
    s.pale = .6; s.rock([(1390, 1372), (1420, 1200), (1480, 1090), (1560, 1060), (1690, 1080), (1690, 1372)], .16, 3.6, 12, 40); s.pale = 1.; s.tree((1560, 1064), 420, .5, -.15)
    s.army(1060, 30, 1000, 20, 170, .30, flags=3); s.army(960, 40, 1500, 34, 100, .20, flags=2)
    s.skyline('haldighati_3', 800, 2.4, .12, depth=70, seed=5, trees=40); s.ridge(np.linspace(0, s.W, 8), np.array([900, 890, 902, 896, 880, 870, 860, 850.]), .10, 40, 6, 30)
    s.sky(760, .15, 2); s.dust(980, 1200, .10); s.ground(1356, 40, 1600, 12, .4); [s.grass(gx, 1400, gk, 12) for gx, gk in ((90, 1.), (250, .8), (800, 1.), (1440, 1.1), (1570, .9))]
    s.save(folder, 1404, 1438)


def haldighati_story_4(folder):
    """Maharana Pratap leans forward on his horse with the spear lowered, one breath before the charge; behind him a long row of riders in dust."""
    s = Scene('haldighati_story_4', 14); k = 1.26; x, y = 680, 1356; H = s.at(x - 460 * k, y - 960 * k, k)
    m = .755 * k; a = V3(x + 18 * k, y - 576 * k); c = a + V3(152, -80) * m; d = V3(math.cos(.27), math.sin(.27)); lance = lambda: s.spear(tuple(c + d * 640), tuple(c - d * 540), 6.5, 170)
    s.rider(H, k, False, 17, near=((-70, -610), (112, -590)), far=((120, -640), (196, -610)), hands=(('fist', lance, 7), 'reins'), turns=(.1, .2), coat=.30, sash=.5, belt=True, braids=True, sword=True, shield=True, pratap='helmet', seed=4)
    s.horse((x, y), k, legs='walk', tone=.10, seed=8, reins=tuple(a + V3(222, -100) * m))
    s.pale = .45
    for qx, qy, qk, sd in ((190, 1230, .60, 3),):
        t = V3(qx + 74 * qk, qy - 890 * qk); l = lambda t=t, qk=qk: s.spear(tuple(t + V3(-.12, -1) * 520 * qk), tuple(t + V3(.12, 1) * 420 * qk), 5 * qk, 110 * qk)
        s.rider(s.at(qx - 460 * qk, qy - 960 * qk, qk), qk, near=((-70, -610), (24, -664)), far=((80, -640), (150, -610)), hands=(('fist', l, 5 * qk), 'reins'), turns=(.1, .2), head=dict(hat='wound', moustache='down', beard='short' if sd == 3 else None), coat=.16, shield=sd == 3, sash=0., seed=sd); s.horse((qx, qy), qk, legs='walk' if sd == 3 else 'stand', tone=.14, hair=.8, seed=sd)
    s.pale = 1.; s.army(1110, 20, 1620, 30, 190, .26, flags=4); s.army(1010, 20, 1620, 36, 130, .16, flags=3)
    s.skyline('haldighati_4', 820, 3., .10, depth=80, seed=8, trees=30); s.dust(1000, 1400, .22); s.ground(1360, 40, 1600, 12, .4); [s.grass(gx, 1400, gk, 12) for gx, gk in ((70, 1.), (520, .7), (1100, .9), (1500, 1.1))]
    s.sky(700, .13, 6); s.save(folder, 1404, 1438)


def haldighati_truth_1(folder):
    """A drummer on a camel beats his two great drums; the tired soldiers of Akbar turn and point. Dust and flags."""
    s = Scene('haldighati_truth_1', 21); P = s.P; k = 1.0; x, y = 530, 1364; X = lambda p: (x + (p[0] - 500) * k, y + (p[1] - 1000) * k)
    # tired men in front on the right: one leans on his spear and looks back, one points
    kn = .78; at = V3(1500, 1372); w = lambda p: tuple(at + V3(-p[0], p[1]) * kn); s.man(tuple(at), kn, True, 'stand', 3, ((10, -640), (150, -770)), ((110, -650), (170, -590)), ('point', 'fist'), (.3, .1), dress='kilt', coat=.18, skirt=.05, step=.7, sword=True, shield=True, head=dict(hat='wound', moustache='down', beard='short', tone=.12), seed=11)
    at = V3(1310, 1384); kn = .74; l = lambda c=at + V3(-128, -636) * kn: s.spear(tuple(c + V3(-.04, -1) * 470), tuple(c + V3(.04, 1) * 470), 5.5, 120); s.man(tuple(at), kn, True, 'stand', 8, ((-60, -620), (98, -652)), None, (('fist', l, 6), 'open'), (.1, 0.), dress='jama', coat=.08, skirt=.04, pattern=(44, .8), step=.3, tilt=8, head=dict(hat='mughal', moustache='down', tone=.05), seed=12)
    # the drummer between his drums, both sticks in the air
    m = .66; c = X((500, 196)); W = lambda p: tuple(V3(*c) + V3(p[0], p[1] + 478 - 478) * m)
    for q, e in ((W((250, -388)), W((196, -470))), (W((236, -300)), W((330, -392)))): pass
    st = lambda a, b: (lambda: (s.part([tuple(p) for p in np.array(kit.thick(sp([a, b], 12), [3.4, 4.6, 6.5]))[0]] + [tuple(p) for p in np.array(kit.thick(sp([a, b], 12), [3.4, 4.6, 6.5]))[1][::-1]], .5, 1.8, (), .2, 4)))
    s.man(c, m, False, 'sit', 6, ((60, -330), (150, -440)), ((96, -300), (196, -330)), (('fist', st(W((150, -480)), W((290, -536))), 5), ('fist', st(W((214, -372)), W((330, -300))), 5)), (.2, .1), coat=.22, skirt=.06, sash=.5, belt=True, head=dict(hat='mughal', moustache='down', beard='short', tone=.05), seed=13)
    d1, d2 = X((690, 250)), X((330, 300)); s.drum(d1, 104, 1., .06); s.drum((d1[0] + 128, d1[1] - 34), 88, 1., -.04)
    s.part([X((392, 206)) + (1,), X((500, 176)), X((612, 210)) + (1,), X((636, 330)), X((640, 470)) + (1,), X((520, 492)), X((396, 470)) + (1,), X((384, 330))], .12, 3.4, [([X((450, 210)), X((440, 330)), X((446, 460))], [.6, 2.2, .5]), ([X((560, 210)), X((576, 330)), X((570, 460))], [.6, 2.2, .5])], .22, 34, pattern=(54, 1.1), deco=lambda: band(P, [X((400, 455)), X((520, 476)), X((632, 455))], 11, 19, m='flower')); [tassel(P, X((402 + 30 * i, 476 + 14 * math.sin(i / 8 * 3.14))), 36, 13) for i in range(9)]; P.ink()
    s.camel((x, y), k); s.drum(X((730, 214)), 92, 1., .06) if False else None
    s.army(1130, 20, 1620, 22, 200, .28, flags=3, foot=.6); s.army(1020, 20, 1620, 34, 130, .17, flags=4, foot=.3)
    s.skyline('haldighati_1', 860, 3., .10, depth=80, seed=9, trees=30); s.dust(960, 1300, .26); s.ground(1366, 40, 1600, 12, .4); [s.grass(gx, 1404, gk, 12) for gx, gk in ((70, 1.), (560, .8), (1010, .9), (1590, 1.))]
    s.sky(700, .13, 7); s.save(folder, 1404, 1438)


def haldighati_truth_2(folder):
    """The chief of the Jhalas takes the royal umbrella into his own hand; Maharana Pratap, tired, a cloth round his arm, is held in the saddle by a friend and led away. Riders close in."""
    s = Scene('haldighati_truth_2', 22); P = s.P
    k = .92; x, y = 1130, 1368; H = s.at(x - 460 * k, y - 960 * k, k); m = .755 * k; a = V3(x + 18 * k, y - 576 * k); t_ = math.atan2(-100, 206) + .1; c_ = a + (V3(146, -195) + V3(math.cos(t_), math.sin(t_)) * 34) * m; staff = lambda: s.umbrella((c_[0] + 8, 150), (c_[0] - 6, c_[1] + 300), 190)
    s.rider(H, k, False, 3, near=((-60, -600), (146, -700)), far=((112, -640), (190, -590)), hands=(('fist', staff, 5), 'reins'), turns=(.1, .2), coat=.24, belt=True, sword=True, shield=True, sash=0., head=dict(hat='wound', moustache='up', age=1, tone=.08), seed=21)
    s.horse((x, y), k, legs='stand', tone=.16, seed=5, reins=tuple(a + V3(214, -86) * m))
    # Maharana Pratap and his friend ride off to the left
    k = .80; x, y = 450, 1300; m = .755 * k; a = V3(x - 18 * k, y - 576 * k); to = lambda p: tuple(a + V3(-p[0], p[1] + 505) * m)
    q = [to(p) for p in ((-88, -700), (-50, -712), (-10, -704), (-12, -672), (-52, -668), (-92, -660))]; s.part([to((-86, -674)) + (1,), to((-110, -650)), to((-116, -612)) + (1,), to((-98, -620)), to((-80, -664)) + (1,)], 0, 2., [([to((-90, -664)), to((-104, -630))], [1.2, .3])], .16, 5); s.part([(*p, 1) if n in (0, 2, 3, 5) else p for n, p in enumerate(q)], 0, 2.4, [([to((-88, -688)), to((-50, -698)), to((-14, -692))], [.8, 1.4, .8]), ([to((-90, -674)), to((-50, -682)), to((-14, -682))], [.8, 1.2, .8])], .16, 6)
    H = s.at(x + 460 * k, y - 960 * k, k, 0, True); s.rider(H, k, True, 13, near=((-56, -600), (90, -560)), far=((100, -620), (170, -580)), hands=('reins', 'fist'), turns=(.1, .1), coat=.30, sash=.5, belt=True, braids=True, pratap='helmet', tilt=9, seed=22)
    s.horse((x, y), k, True, legs='walk', tone=.10, seed=8, reins=to((132, -556)))
    s.pale = .8; k2 = .78; x2, y2 = 715, 1262; H = s.at(x2 + 460 * k2, y2 - 960 * k2, k2, 0, True); s.rider(H, k2, True, 8, near=((60, -690), (190, -700)), far=None, hands=('open', 'open'), turns=(.1, .1), coat=.12, shield=False, head=dict(hat='wound', moustache='down', beard='short', tone=.2), seed=23); s.horse((x2, y2), k2, True, legs='walk', tone=.22, seed=9)
    s.pale = 1.; s.army(1150, 1230, 1640, 9, 250, .32, flags=1, flip=True, gait='gallop'); s.army(1060, 900, 1640, 18, 170, .2, flags=2, flip=True, gait='gallop'); s.army(1020, 20, 700, 10, 120, .14, flip=True)
    s.skyline('haldighati_3', 830, 3., .10, depth=80, seed=9, trees=30); s.dust(980, 1360, .26); s.ground(1362, 40, 1600, 12, .4); [s.grass(gx, 1402, gk, 12) for gx, gk in ((70, 1.), (560, .8), (860, .9), (1560, 1.))]
    s.sky(700, .13, 8); s.save(folder, 1404, 1438)


def haldighati_truth_3(folder):
    """Badayuni, a scholar with a sword beside his ink pot, sits by a small fire with his pen and counts on his fingers. Tents and resting men."""
    s = Scene('haldighati_truth_3', 23); P = s.P; k = 1.62; at = V3(560, 1352); w = lambda p: tuple(at + V3(p[0], p[1]) * k)
    c_ = V3(*w((220, -253))); pen = lambda: (s.part([tuple(c_ + V3(*p) * k) + q for p, q in (((26, -74), (1,)), ((31, -71), (1,)), ((4, 34), ()), ((-6, 62), (1,)), ((-2, 30), ()))], .5, 2., (), .3, 4))
    s.man(tuple(at), k, False, 'sit', 5, ((-110, -206), (6, -220)), ((112, -196), (190, -236)), ('open', ('fist', pen, 4)), (-.35, .0), coat=.12, skirt=.05, sash=0., head=dict(hat='mughal', moustache='thin', beard='short', nose=.5, tone=.03, face=dict(nose=.9, hook=.8, chin=-.3, mature=.8, skin=0.)), seed=31)
    # before him on the carpet: sheets, ink pot, his sword
    s.part([(1050, 1322), (1042, 1288), (1064, 1264), (1062, 1248, 1), (1102, 1248, 1), (1100, 1264), (1122, 1288), (1114, 1322)], .7, 3., [([(1048, 1294), (1082, 1300), (1118, 1294)], [1., 1.6, 1.])], .3, 14); s.talwar((1050, 1380), .02, 200, 1.4)
    s.part([(1140, 1338, 1), (1166, 1304, 1), (1316, 1308, 1), (1306, 1346, 1)], .02, 2.4, [([(1170 + 2 * i, 1312 + 7 * i), (1240, 1313 + 7 * i), (1304 - 2 * i, 1315 + 7 * i)], [.8, 1., .6]) for i in range(4)], .1, 6)
    s.part([(170, 1250, 1), (1330, 1250, 1), (1440, 1414, 1), (60, 1414, 1)], .10, 3.2, (), .16, 12, deco=lambda: (band(P, [(82, 1400), (750, 1400), (1418, 1400)], 9, 16, m='leaf', lw=1.4), band(P, [(196, 1262), (750, 1262), (1310, 1262)], 5, 14, m='leaf'), band(P, [(186, 1262), (134, 1330), (84, 1396)], 7, 14, m='leaf'), band(P, [(1316, 1262), (1366, 1330), (1414, 1396)], 7, 14, m='leaf'), P.ink()), pattern=(74, 1.3))
    s.fire((1520, 1330), 1.2)
    s.pale = .5
    for x, y, q, fl, sd in ((1130, 1170, .62, True, 32), (1440, 1140, .56, True, 33), (130, 1150, .58, False, 34)): s.man((x, y), q, fl, 'sit', 12, ((40, -210), (110, -160)), None, ('open', None), (0., 0.), coat=.18, skirt=.08, head=dict(hat='wound' if sd != 33 else 'mughal', moustache='down', beard='short' if sd == 32 else None, tone=.1), seed=sd)
    s.tent((1290, 1120), 210, 460); s.tent((290, 1080), 190, 420); s.pale = .34; s.tent((820, 1010), 150, 320); s.tent((1560, 1010), 130, 290); s.pale = 1.
    s.skyline('haldighati_1', 800, 2.6, .10, depth=70, seed=4, trees=20); s.sky(800, .16, 3); s.ground(1180, 40, 1600, 8, .2)
    s.save(folder, 1404, 1438)


def haldighati_truth_4(folder):
    """Man Singh in court dress before a curtain; the servant at the door lifts his hand: not today."""
    s = Scene('haldighati_truth_4', 24); P = s.P
    s.man((500, 1362), 1.16, False, 'stand', 0, ((-92, -640), (40, -580)), ((104, -640), (150, -560)), ('fist', 'open'), (.1, .2), coat=.26, skirt=.08, pattern=(52, 1.1), sash=.5, sword=True, step=.35, head=dict(hat='mughal', moustache='down', nose=.4, tone=.06), seed=41)
    s.man((1130, 1356), 1.04, True, 'stand', -2, ((-86, -640), (20, -560)), ((130, -700), (180, -800)), ('fist', 'open'), (.1, -.1), coat=.05, skirt=.03, sash=0., step=.2, head=dict(hat='mughal', moustache='down', beard='full', age=1, tone=.0), seed=42)
    # the curtain he guards, drawn shut, in a door with a plain frame
    s.pale = .72; c = [(1150, 1238), (1210, 1250), (1290, 1240), (1370, 1252), (1452, 1240)]; s.pleats(P, [(1150, 240), (1300, 246), (1452, 240)], c, 15, .20, 3.2, .26, 'leaf', (66, 1.1), bell=0., seed=4)
    s.pale = .55; [s.part([(x0, 190, 1), (x1, 190, 1), (x1, 1290, 1), (x0, 1290, 1)], .12, 3.4, [([((x0 + x1) / 2, 210), ((x0 + x1) / 2, 1280)], [1., 1.6, 1.])], .28, 14) for x0, x1 in ((1098, 1150), (1452, 1504))]; s.part([(1080, 130, 1), (1522, 130, 1), (1522, 240, 1), (1080, 240, 1)], .10, 3.4, (), .26, 18, deco=lambda: band(P, [(1096, 186), (1300, 186), (1506, 186)], 20, 38, m='flower')); s.pale = 1.
    s.hall((110, 800), (180, 736), light=(520, 620)); s.ground(1318, 40, 1600, 10, .34); s.ground(1390, 60, 1580, 8, .3)
    s.save(folder, 1404, 1438)


def haldighati_truth_5(folder):
    """An old singer tells the children of Chetak's leap; one boy lifts his arms like a leaping horse. In the hills, light as a dream, a horse with its rider."""
    s = Scene('haldighati_truth_5', 25); P = s.P; k = 1.42; at = V3(430, 1300); w = lambda p: V3(*at) + V3(*p) * k
    # the ravanhatta: a long neck of bamboo on half a coconut, held against the chest, and its bow
    a, z = w((56, -258)), w((330, -420)); d = kit.unit(z - a); n = V3(-d[1], d[0])
    def neck_(low=False):
        if low: e_ = a + (z - a) * .52; q = P.inside([a + n * 8, e_ + n * 7.5, e_ - n * 7.5, a - n * 8]); [P.b([a + n * t, e_ + n * t], 1.1, dry=.05, ends=(.02, .02)) for t in (-3, 0, 3)]; [P.b([a + n * 8 * v, e_ + n * 7.5 * v], [1.8, 2.1], dry=.1, ends=(.02, .02)) for v in (-1, 1)]; P.ink(); s.wash(q, None, .1, .22); s.done(q); return
        q = P.inside([a + n * 8, z + n * 7, z - n * 7, a - n * 8]); [P.b([a + n * t, z + n * t], 1.1, dry=.05, ends=(.02, .02)) for t in (-3, 0, 3)]; [P.b([a + n * 8 * e_, z + n * 7 * e_], [1.8, 2.4, 1.8], dry=.2, ends=(.02, .05)) for e_ in (-1, 1)]; [P.b([z - d * (20 + 26 * i) - n * 7, z - d * (20 + 26 * i) - n * 26], [2.6, 3.4], dry=.05, n=8) for i in range(4)]; [tassel(P, tuple(z - d * (12 + 30 * i) + n * 8), 34, 12) for i in range(3)]; P.ink(); s.wash(q, None, .1, .22); s.done(q)
    b0, b1 = w((62, -122)), w((250, -290)); bd = kit.unit(b1 - b0); bn = V3(-bd[1], bd[0])
    def bow_(): P.b([b0, (b0 + b1) / 2 + bn * 34, b1], [2., 3.4, 2.], dry=.1, ends=(.03, .05)); [P.b([b0 + bn * t, b1 + bn * t], .9, dry=.05, ends=(.02, .02)) for t in (0, 3)]; [P.f([b0 + bd * (60 + 50 * i) + bn * (20 + 8 * i), b0 + bd * (60 + 50 * i) + bn * (32 + 8 * i)], [2.6, 1.6], n=6) for i in range(3)]; P.ink()
    c = a - d * 20; s.part([tuple(c + d * math.cos(v) * 38 + n * math.sin(v) * 46) for v in np.linspace(0, 6.28, 14)[:-1]], .34, 3., [([c - n * 30 - d * 8, c - d * 22, c + n * 30 - d * 8], [.6, 1.6, .5]), ([c - n * 24 + d * 12, c + d * 18, c + n * 24 + d * 12], [.4, 1.2, .4])], .3, 14); neck_(True)
    s.man(tuple(at), k, False, 'sit', 4, ((-90, -180), (46, -140)), ((130, -236), (214, -330)), (('fist', bow_, 4), ('fist', neck_, 7)), (.1, .2), coat=.05, skirt=.05, sash=.5, head=dict(hat='wound', moustache='up', age=1, saffron=.5), seed=51, big=.18, behind=None)
    # children
    ch = lambda at_, kk, **z: s.man(at_, kk, True, plain=True, big=.215, **z)
    ch((1000, 1366), .62, pose='sit', lean=8, near=((40, -200), (120, -150)), far=None, hands=('open', None), coat=.20, skirt=.10, sash=0., head=dict(hat='child', moustache=None), seed=52)
    ch((1230, 1352), .62, dress='dhoti', skirt=.04, step=.9, near=((50, -740), (184, -800)), far=((160, -800), (262, -862)), hands=('open', 'open'), turns=(.5, .5), jewel=False, head=dict(hat='child', moustache=None), seed=53)
    ch((1450, 1372), .60, pose='sit', lean=4, near=((50, -200), (110, -260)), far=None, hands=('open', None), coat=.36, skirt=.14, sash=0., head=dict(hat='veil', moustache=None, tone=.04), seed=54)
    # the dream
    s.pale = .30; kd = .62; x, y = 1130, 640; H = s.at(x - 460 * kd, y - 960 * kd, kd); a_ = V3(x + 18 * kd, y - 576 * kd); m = .755 * kd
    s.rider(H, kd, False, 16, near=((-60, -600), (110, -600)), far=((110, -640), (190, -600)), hands=('fist', 'reins'), coat=.3, pratap='helmet', seed=55); s.horse((x, y), kd, legs='gallop', tone=.10, seed=8, reins=tuple(a_ + V3(220, -100) * m)); s.pale = 1.
    s.wash(s.B.cover < .5, np.clip(1 - np.hypot((s.x - 1130) / 620, (s.y - 640) / 120), 0, 1), .3, .16, .9, soften=20, wet=1., rim=0.)
    s.skyline('haldighati_1', 1020, 3., .12, depth=80, seed=4, trees=40); s.tree((120, 1290), 760, .7, .1); s.ground(1330, 40, 1600, 10, .34); s.ground(1392, 60, 1580, 8, .3); [s.grass(gx, 1406, gk, 12) for gx, gk in ((70, 1.), (840, .8), (1590, 1.))]
    s.save(folder, 1404, 1438)


def haldighati_amber_story_1(folder):
    """Man Singh and Maharana Pratap sit opposite each other over an untouched meal; behind them the lake of Udaipur."""
    s = Scene('haldighati_amber_story_1', 31); P = s.P; k = 1.06
    # the meal: a tray on a low stool, bowls, a jug, bread; nobody has touched it
    y = 1196
    for x, r in ((726, 40), (822, 46), (914, 38)): s.part([(x - r, y - 26, 1), (x, y - 20), (x + r, y - 26, 1), (x + r * .72, y + 6), (x + r * .4, y + 14, 1), (x - r * .4, y + 14, 1), (x - r * .72, y + 6)], .10, 2.6, [([(x - r * .84, y - 14), (x, y - 8), (x + r * .84, y - 14)], [.8, 1.3, .8])], .24, 9); P.b([(x - r, y - 26), (x - r * .4, y - 48), (x + r * .3, y - 50), (x + r, y - 26)], [1., 2., 1.8, 1.], dry=.3); s.wash(P.inside(sp([(x - r, y - 26), (x - r * .4, y - 48), (x + r * .3, y - 50), (x + r, y - 26)], 30)), None, .1, .07)
    s.part([(620, y + 14, 1), (1020, y + 14, 1), (1010, y + 40, 1), (630, y + 40, 1)], .30, 3., [([(640, y + 27), (820, y + 30), (1000, y + 27)], [1., 1.6, 1.])], .24, 8); [s.part([(x - 12, y + 40, 1), (x + 12, y + 40, 1), (x + 7, y + 80), (x + 16, y + 112, 1), (x - 16, y + 112, 1), (x - 7, y + 80)], .4, 2.6, (), .3, 7) for x in (670, 970)]
    # Maharana Pratap on the left in a white coat, Man Singh on the right; their hands lie still
    s.man((400, 1296), k * 1.12, False, 'sit', -2, ((-24, -190), (96, -118)), ((110, -200), (176, -120)), ('open', 'open'), (.2, .2), coat=.03, skirt=.03, sash=.5, belt=True, braids=False, sword=False, pratap='bare', seed=61)
    s.man((1290, 1296), k * 1.08, True, 'sit', -2, ((-30, -190), (100, -110)), ((110, -210), (180, -150)), ('open', 'open'), (.2, .3), coat=.30, skirt=.05, pattern=(48, 1.), sash=0., belt=True, head=dict(hat='mughal', moustache='down', nose=.4, tone=.08), seed=62)
    s.part([(130, 1300, 1), (1560, 1300, 1), (1630, 1384, 1), (60, 1384, 1)], .10, 3., (), .16, 12, deco=lambda: (band(P, [(84, 1370), (840, 1370), (1606, 1370)], 9, 17, m='flower')))
    # the parapet of the terrace, the lake with its island, the hills
    s.pale = .5; s.part([(0, 990, 1), (1640, 990, 1), (1640, 1030, 1), (0, 1030, 1)], .10, 3., (), .24, 10); s.part([(0, 1030, 1), (1640, 1030, 1), (1640, 1200, 1), (0, 1200, 1)], .06, 2.6, [([(40 + 60 * i, 1050), (40 + 60 * i, 1180)], [.8, 1.6, .8]) for i in range(27)], .12, 8)
    s.pale = .42; g = s.g
    for _ in range(46): x, y = g.uniform(40, 1600), g.uniform(800, 976); l = (y - 740) * g.uniform(.2, .7); P.b([(x - l, y), (x, y + 3), (x + l, y - 1)], [.5, 1.6, .5], dry=.7, tone=.5)
    s.pale = .4; s.part([(700, 806, 1), (716, 780), (770, 768), (900, 764), (1010, 776), (1040, 806, 1)], .2, 2.6, (), .24, 8); [s.tree((x, 776), h, .5, l) for x, h, l in ((740, 110, .1), (800, 150, -.1), (930, 130, .1), (990, 100, -.1))]; s.part([(836, 770, 1), (836, 700, 1), (900, 700, 1), (900, 770, 1)], .05, 2.4, [([(852, 716), (852, 768)], 1.2), ([(868, 716), (868, 768)], 1.2), ([(884, 716), (884, 768)], 1.2)], .2, 6); s.pale = 1.
    s.skyline('haldighati_2', 790, 3., .12, depth=60, seed=5, trees=50); s.ridge(np.linspace(0, s.W, 9), np.array([640, 600, 630, 580, 610, 560, 600, 570, 620.]), .07, 70, 4, 10)
    s.sky(700, .13, 12); s.save(folder, 1404, 1438)


def haldighati_amber_story_2(folder):
    """A Rajput of Man Singh's army lowers the hand from his eyes: in the other line he has seen a cousin."""
    s = Scene('haldighati_amber_story_2', 32); P = s.P
    s.man((420, 1356), 1.18, False, 'stand', 2, ((-60, -640), (96, -716)), ((112, -650), (150, -520)), ('open', 'open'), (-.5, .2), coat=.20, skirt=.05, pattern=(54, 1.1), sash=.5, belt=True, sword=True, shield=True, step=.6, head=dict(hat='wound', moustache='up', nose=-.2, tone=.24, mouth=1.), seed=71)
    # the other line across the valley: one man there looks back at him
    s.pale = .55; at = V3(1330, 1190); kn = .56; l = lambda c=at + V3(-128, -636) * kn: s.spear(tuple(c + V3(0, -1) * 330), tuple(c + V3(0, 1) * 330), 4., 80); s.man(tuple(at), kn, True, 'stand', 0, ((-60, -620), (98, -652)), None, (('fist', l, 5), 'open'), (.1, 0.), coat=.06, skirt=.03, step=.3, shield=True, head=dict(hat='wound', moustache='up', nose=-.2, tone=.2), seed=72)
    for x, sd in ((1110, 73), (1540, 74)): at = V3(x, 1180); kn = .5; l = lambda c=at + V3(-128, -636) * kn, kn=kn: s.spear(tuple(c + V3(0, -1) * 300), tuple(c + V3(0, 1) * 300), 3.6, 70); s.man(tuple(at), kn, True, 'stand', 0, ((-60, -620), (98, -652)), None, (('fist', l, 5), 'open'), (.1, 0.), dress='dhoti' if sd == 74 else 'jama', coat=.14, skirt=.04, head=dict(hat='wound', moustache='down', tone=.1), seed=sd)
    s.pale = 1.; s.army(1120, 960, 1640, 16, 190, .24, flags=2, foot=.7, flip=True); s.army(1050, 20, 380, 8, 170, .26, foot=.5, flags=1)
    s.pale = .6; s.hill([(1260, 1060), (1290, 900), (1350, 720), (1420, 560), (1500, 470), (1580, 440), (1720, 430)], .14, 3.6, 28, 14, 7); s.hill([(640, 1060), (700, 960), (800, 800), (900, 660), (980, 590), (1060, 600), (1130, 740), (1180, 900), (1220, 1060)], .16, 3.6, 30, 14, 8); s.pale = 1.
    s.ridge(np.linspace(0, s.W, 9), np.array([820, 780, 800, 760, 720, 700, 690, 660, 690.]), .08, 70, 2, 0); s.dust(1060, 1300, .14); s.ground(1360, 40, 1600, 12, .4); [s.grass(gx, 1404, gk, 12) for gx, gk in ((80, 1.), (700, .8), (1080, 1.), (1500, 1.1))]
    s.sky(700, .13, 13); s.save(folder, 1404, 1438)


def haldighati_amber_story_3(folder):
    """Man Singh holds his riders back with an open hand and turns his ear to the rear. Dust between two hills."""
    s = Scene('haldighati_amber_story_3', 33); P = s.P; k = 1.1; x, y = 1050, 1362; m = .755 * k; a = V3(x + 18 * k, y - 576 * k)
    H = s.at(x - 460 * k, y - 960 * k, k); on = s.mount((850, 1378), .86)
    b = on((590, 62)); e_ = .62; s.man((b[0], b[1] - 6), e_, True, 'sit', 0, ((40, -330), (190, -380)), ((96, -200), (150, -110)), ('open', 'fist'), (-1.0, .2), coat=.30, skirt=.05, pattern=(40, .7), sash=.5, belt=True, tilt=-4, head=dict(hat='wound', moustache='down', nose=.4, tone=.14), seed=81)
    s.part([on((430, 58)) + (1,), on((760, 58)) + (1,), on((752, 120)) + (1,), on((440, 120)) + (1,)], .08, 3.2, (), .2, 8, deco=lambda: band(P, [on((438, 90)), on((752, 90))], 16, 30, m='flower'))
    b = on((842, 206)); s.man((b[0], b[1] - 4), .5, False, 'sit', 6, ((90, -180), (150, -150)), None, ('fist', None), (0., 0.), coat=.04, skirt=.03, head=dict(hat='wound', moustache='thin'), seed=82)
    s.elephant((850, 1366), .86, legs='stand')
    s.pale = .8; k2 = .66; x2, y2 = 250, 1330; a2 = V3(x2 + 18 * k2, y2 - 576 * k2); m2 = .755 * k2; c = a2 + V3(40, -140) * m2; l = lambda: s.spear(tuple(c + V3(-.1, -1) * 330), tuple(c + V3(.1, 1) * 300), 5, 100)
    s.rider(s.at(x2 - 460 * k2, y2 - 960 * k2, k2), k2, near=((-70, -610), (6, -640)), far=((80, -640), (170, -600)), hands=(('fist', l, 5), 'reins'), turns=(.0, .2), coat=.14, shield=True, head=dict(hat='wound', moustache='up', tone=.1), seed=83); s.horse((x2, y2), k2, legs='stand', tone=.16, seed=6, reins=tuple(a2 + V3(204, -96) * m2)); s.pale = 1.
    s.army(1120, 20, 560, 9, 220, .26, flags=2); s.army(1040, 1200, 1640, 10, 130, .2, flags=1, flip=True, gait='gallop')
    s.pale = .6; s.hill([(1470, 1060), (1500, 900), (1550, 720), (1600, 600), (1720, 540)], .14, 3.6, 22, 10, 9); s.hill([(1030, 1060), (1080, 940), (1150, 780), (1220, 640), (1280, 600), (1340, 700), (1390, 880), (1430, 1060)], .16, 3.6, 24, 12, 10); s.pale = 1.
    s.ridge(np.linspace(0, s.W, 9), np.array([760, 700, 720, 680, 700, 660, 640, 620, 650.]), .08, 70, 3, 0); s.dust(900, 1130, .30); s.dust(1300, 1420, .12); s.ground(1384, 40, 1600, 12, .4); [s.grass(gx, 1406, gk, 12) for gx, gk in ((80, 1.), (560, .8), (1300, 1.), (1560, 1.1))]
    s.sky(700, .13, 14); s.save(folder, 1404, 1438)


def haldighati_amber_truth_1(folder):
    """While his men run, young Madho Singh sits still on his horse and does not move back. The charge comes on in dust."""
    s = Scene('haldighati_amber_truth_1', 34); P = s.P; k = 1.10; x, y = 640, 1364; m = .755 * k; a = V3(x + 18 * k, y - 576 * k); H = s.at(x - 460 * k, y - 960 * k, k)
    t_ = math.atan2(-60, 130) + .05; c = a + (V3(76, -165) + V3(math.cos(t_), math.sin(t_)) * 34) * m; l = lambda: s.spear(tuple(c + V3(-.05, -1) * 440), tuple(c + V3(.05, 1) * 470), 6., 140)
    s.rider(H, k, False, 0, near=((-60, -610), (76, -670)), far=((112, -640), (190, -600)), hands=(('fist', l, 6), 'reins'), turns=(.05, .2), coat=.18, sash=.5, belt=True, braids=True, sword=True, shield=True, head=dict(hat='wound', moustache='thin', nose=.2, tone=.16), seed=91)
    s.horse((x, y), k, legs='stand', tone=.12, seed=8, reins=tuple(a + V3(214, -96) * m))
    s.pale = .8
    for x2, q, sd, dr in ((1330, .72, 92, 'kilt'), (130, .66, 93, 'kilt')): s.man((x2, 1350 if sd == 92 else 1330), q, True, 'stand', 13, ((-120, -650), (-30, -560)), ((110, -660), (190, -740)), ('fist', 'open'), (.2, .1), dress=dr, coat=.10, skirt=.04, step=1.6, feet=((-150, -46), (120, 4)), quiver=sd == 92, shield=sd == 93, head=dict(hat='wound' if sd == 92 else 'mughal', moustache='down', beard='short' if sd == 93 else None, tone=.1), seed=sd)
    s.pale = 1.; s.army(1160, 1080, 1640, 9, 300, .30, flags=2, flip=True, gait='gallop'); s.army(1060, 900, 1640, 16, 200, .20, flags=2, flip=True, gait='gallop'); s.army(1090, 20, 420, 7, 190, .2, foot=1., spears=False, flip=True)
    s.skyline('haldighati_4', 820, 3., .10, depth=80, seed=11, trees=30); s.dust(960, 1330, .28); s.ground(1366, 40, 1600, 12, .4); [s.grass(gx, 1404, gk, 12) for gx, gk in ((70, 1.), (960, .8), (1180, .9), (1580, 1.))]
    s.sky(700, .13, 15); s.save(folder, 1404, 1438)


def haldighati_amber_truth_2(folder):
    """Mihtar Khan beside his great drums; far ahead the chief of the Jhalas takes the umbrella, and a friend leads Maharana Pratap away."""
    s = Scene('haldighati_amber_truth_2', 35); P = s.P; k = 1.14; at = V3(420, 1360)
    st = lambda a, b: (lambda: s.part([tuple(p) for p in kit.thick(sp([a, b], 12), [3.4, 4.6, 7.])[0]] + [tuple(p) for p in kit.thick(sp([a, b], 12), [3.4, 4.6, 7.])[1][::-1]], .5, 1.8, (), .2, 4)); w = lambda p: tuple(at + V3(*p) * k)
    s.man(tuple(at), k, False, 'stand', 3, ((-40, -640), (110, -620)), ((116, -680), (226, -760)), (('fist', st(w((100, -668)), w((232, -520))), 5), ('fist', st(w((220, -800)), w((350, -880))), 5)), (.05, .1), coat=.16, skirt=.05, sash=.5, belt=False, step=.5, head=dict(hat='mughal', moustache='down', beard='short', age=1, nose=.2, tone=.05), seed=101)
    s.drum((760, 1010), 176, 1., .04); s.drum((1040, 1050), 140, 1., -.03)
    [s.part([(x - 10, 1180, 1), (x + 12, 1180, 1), (x + 18, 1366, 1), (x - 12, 1366, 1)], .4, 2.8, (), .3, 7) for x in (640, 880, 960, 1140)]
    # far ahead
    s.pale = .62; q = .40; x, y = 1440, 960; a = V3(x + 18 * q, y - 576 * q); m = .755 * q; t_ = math.atan2(-100, 206) + .1; c = a + (V3(146, -195) + V3(math.cos(t_), math.sin(t_)) * 34) * m; H = s.at(x - 460 * q, y - 960 * q, q)
    s.rider(H, q, near=((-60, -600), (146, -700)), far=((112, -640), (190, -590)), hands=(('fist', lambda: s.umbrella((c[0] + 3, 430), (c[0] - 2, c[1] + 120), 92), 4), 'reins'), turns=(.1, .2), coat=.24, shield=True, head=dict(hat='wound', moustache='up', age=1, tone=.1), seed=102); s.horse((x, y), q, tone=.18, seed=5)
    q = .36; x, y = 1010, 930; m = .755 * q; H = s.at(x + 460 * q, y - 960 * q, q, 0, True); s.rider(H, q, True, 13, near=((-56, -600), (90, -560)), far=((100, -620), (170, -580)), hands=('reins', 'fist'), coat=.3, sash=0., pratap='helmet', tilt=9, seed=103); s.horse((x, y), q, True, legs='walk', tone=.10, seed=8)
    x, y = 1120, 910; q = .35; H = s.at(x + 460 * q, y - 960 * q, q, 0, True); s.rider(H, q, True, 8, near=((60, -690), (190, -700)), hands=('open', 'open'), coat=.12, head=dict(hat='wound', moustache='down', tone=.2), seed=104); s.horse((x, y), q, True, legs='walk', tone=.22, seed=9); s.pale = 1.
    s.army(950, 1480, 1640, 7, 130, .26, flip=True, gait='gallop', flags=1); s.army(900, 700, 1640, 22, 90, .16, flags=2); s.army(1100, 20, 330, 6, 260, .26, foot=.7)
    s.skyline('haldighati_1', 760, 3., .10, depth=80, seed=12, trees=30); s.dust(860, 1200, .22); s.ground(1370, 40, 1600, 12, .4); [s.grass(gx, 1404, gk, 12) for gx, gk in ((70, 1.), (1220, .8), (1400, .9), (1580, 1.))]
    s.sky(700, .13, 16); s.save(folder, 1404, 1438)


def haldighati_amber_truth_3(folder):
    """Man Singh presses the lance of a young rider down with his flat hand and looks after the dust in the hills: nobody rides after them."""
    s = Scene('haldighati_amber_truth_3', 36); P = s.P; k = 1.02; x, y = 540, 1364; m = .755 * k; a = V3(x + 18 * k, y - 576 * k); H = s.at(x - 460 * k, y - 960 * k, k)
    # Man Singh stands beside the horse of the young man, his hand flat on the shaft
    at = V3(1336, 1366); kn = 1.02; w = lambda p: at + V3(-p[0], p[1]) * kn; c = w((312, -490)) + (0, 26)
    s.man(tuple(at), kn, True, 'stand', 0, ((-112, -610), (-34, -540)), ((170, -630), (264, -522)), ('fist', 'open'), (.1, -.35), coat=.30, skirt=.06, pattern=(48, 1.), sash=.5, sword=True, step=.4, head=dict(hat='mughal', moustache='down', nose=.4, tone=.1), seed=111)
    tt = math.atan2(-20, 150) + .1; t0 = a + (V3(80, -170) + V3(math.cos(tt), math.sin(tt)) * 34) * m; dl = kit.unit(c - t0); lance = lambda: s.spear(tuple(c + dl * 30), tuple(t0 - dl * 300), 6., 96)
    s.rider(H, k, False, 8, near=((-70, -655), (80, -675)), far=((120, -640), (196, -600)), hands=(('fist', lance, 6), 'reins'), turns=(.1, .2), coat=.08, sash=0., belt=True, shield=True, head=dict(hat='wound', moustache=None, tone=.12, nose=-.4), seed=112)
    s.horse((x, y), k, legs='stand', tone=.16, seed=7, reins=tuple(a + V3(222, -96) * m))
    s.pale = .6; s.hill([(1400, 1060), (1430, 940), (1500, 780), (1570, 680), (1720, 640)], .14, 3.6, 22, 10, 13); s.hill([(1000, 1060), (1050, 940), (1130, 800), (1200, 720), (1270, 760), (1320, 900), (1360, 1060)], .15, 3.6, 22, 12, 14); s.pale = 1.; s.army(1030, 1290, 1480, 5, 90, .24, flags=1)
    s.army(1130, 20, 420, 6, 220, .24, flags=2); s.skyline('haldighati_2', 860, 3., .10, depth=70, seed=13, trees=40); s.dust(900, 1120, .26); s.ground(1370, 40, 1600, 12, .4); [s.grass(gx, 1404, gk, 12) for gx, gk in ((70, 1.), (840, .8), (1300, .9), (1580, 1.))]
    s.sky(700, .13, 17); s.save(folder, 1404, 1438)


def haldighati_amber_truth_4(folder):
    """Badayuni among the riders, his bow half drawn: he does not know at which of the Rajputs to aim."""
    s = Scene('haldighati_amber_truth_4', 37); P = s.P; k = 1.12; x, y = 560, 1364; m = .755 * k; a = V3(x + 18 * k, y - 576 * k); H = s.at(x - 460 * k, y - 960 * k, k); w = lambda p: a + V3(p[0], p[1] + 505) * m
    st = V3(*w((92, -752))); g_ = V3(*w((272, -806))); e = [(g_[0] + p, g_[1] + q) for p, q in ((-40, -170), (-6, -160), (30, -110), (22, -50), (0, 0), (22, 50), (30, 110), (-6, 160), (-40, 170))]; d = kit.unit(g_ + (0, -20) - st); n = V3(-d[1], d[0]); tip = st + d * 250
    s.part([tuple(tip + n * 7) + (1,), tuple(tip + d * 32) + (1,), tuple(tip - n * 7) + (1,), tuple(tip + d * 5) + (1,)], .8, 1.6, (), 0, 0); [P.b([st + n * z, tip + n * z], [1.3, 1.4, 1.3], dry=.05, ends=(.02, .02)) for z in (-2., 2.)]; [P.b([st + d * (22 + 7 * i), st + d * (12 + 7 * i) + n * z * 9], [1.4, .4], dry=.2, n=8) for i in range(6) for z in (-1, 1)]; s.done(P.inside([st + n * 2.4, tip + n * 2.4, tip - n * 2.4, st - n * 2.4]))
    def bow(): a_, b_ = kit.thick(sp(e, 90), [2.5, 5.5, 7., 6., 7., 6., 7., 5.5, 2.5]); s.part([(*a_[0], 1), *a_[6:-4:6], (*a_[-1], 1), (*b_[-1], 1), *b_[-6:4:-6], (*b_[0], 1)], .5, 2.2, [([a_[j], b_[j]], 1.6) for j in (10, 38, 52, 80)], .24, 5)
    s.rider(H, k, False, 3, near=((-90, -690), (62, -742)), far=((126, -720), (240, -796)), hands=('fist', ('fist', bow, 6)), turns=(0., .1), coat=.12, sash=.5, belt=True, sword=True, head=dict(hat='mughal', moustache='thin', beard='short', nose=.5, tone=.04), seed=121); [P.b([q, tuple(st)], 1.2, dry=.05, ends=(.02, .02)) for q in (e[0], e[-1])]
    s.horse((x, y), k, legs='stand', tone=.18, seed=6)
    # the riders before him: all wear the same turbans and coats
    s.pale = .6
    for x2, y2, q, fl, sd in ((1300, 1290, .62, False, 122), (1010, 1180, .50, True, 123), (1500, 1180, .50, True, 124)):
        sg = -1 if fl else 1; a2 = V3(x2 + sg * 18 * q, y2 - 576 * q); c = a2 + V3(sg * 44, -140) * .755 * q; l = lambda c=c, q=q: s.spear(tuple(c + V3(-.08, -1) * 480 * q), tuple(c + V3(.08, 1) * 420 * q), 5 * q + 1, 130 * q)
        s.rider(s.at(x2 - sg * 460 * q, y2 - 960 * q, q, 0, fl), q, fl, near=((-70, -610), (10, -640)), far=((80, -640), (170, -600)), hands=(('fist', l, 5), 'reins'), coat=.14, shield=True, head=dict(hat='wound', moustache='up', tone=.16), seed=sd); s.horse((x2, y2), q, fl, legs='walk', tone=.14, seed=sd)
    s.pale = 1.; s.army(1090, 20, 1620, 26, 190, .24, flags=3); s.army(1010, 20, 1620, 30, 130, .16, flags=3, flip=True)
    s.skyline('haldighati_3', 820, 3., .10, depth=80, seed=15, trees=30); s.dust(960, 1340, .24); s.ground(1366, 40, 1600, 12, .4); [s.grass(gx, 1404, gk, 12) for gx, gk in ((70, 1.), (860, .8), (1100, .9), (1580, 1.))]
    s.sky(700, .13, 18); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Chittor
def spade(s, a, z):
    """A long-handled spade from its grip a to its blade z."""
    a, z = V3(*a), V3(*z); d = kit.unit(z - a); n = V3(-d[1], d[0]); s.part([(*(z - d * 12 - n * 26), 1), (*(z - d * 12 + n * 26), 1), tuple(z + d * 34 + n * 24), (*(z + d * 62), 1), tuple(z + d * 34 - n * 24)], .55, 2.6, [([z - d * 8, z + d * 40], [1.4, .4])], .3, 8); pl.stick(s, tuple(a), tuple(z - d * 6), 5.5, .3, 2.2)


def rock_of_chittor(s, x0, x1, y0, y1, fort=26, smoke=(), seed=3):
    """The long flat rock with its wall along the edge."""
    w = x1 - x0; at = pl.tableland(s, (x0 + w * .07, x1 - w * .06), (x0, x1), y0, y1, ((0, .34),), .12, 3., seed, 24, .28, 5); pl.farfort(s, at, x0 + w * .10, x1 - w * .09, fort, 'round', max(5, int(w / 130)), .22, 1.5, int(w / 200), seed)
    for x in smoke: pl.smoke_(s, (x, at(x) - fort), 300, seed, .22)
    return at


def chittor_story_1(folder):
    """Akbar, 25 years old, looks up at Chittor from a low rise; two men with spades wait for his word."""
    s = Scene('chittor_story_1', 41); P = s.P; k = .98; x, y = 520, 1290; m = .755 * k; a = V3(x + 18 * k, y - 576 * k)
    for ax, q, sd, dr, hat in ((1190, .70, 131, 'dhoti', 'wound'), (1450, .72, 132, 'kilt', 'mughal')):
        at = V3(ax, 1376); w = lambda p, at=at, q=q: tuple(at + V3(-p[0], p[1]) * q); s.man(tuple(at), q, True, 'stand', 0, ((-60, -620), (100, -646)), ((100, -640), (120, -540)), (('fist', lambda w=w: spade(s, w((140, -900)), w((132, -52))), 5), 'fist'), (.05, 0.), dress=dr, coat=.14, skirt=.05, step=.4, tilt=-10, head=dict(hat=hat, moustache='down' if sd == 131 else 'thin', tone=.10), seed=sd)
    s.rider(s.at(x - 460 * k, y - 960 * k, k), k, near=((-66, -610), (70, -590)), far=((112, -640), (192, -600)), hands=('fist', 'reins'), turns=(.1, .2), coat=.06, pattern=(44, .8), sash=.5, belt=True, sword=True, tilt=-7, head=dict(hat='mughal', moustache='down', nose=-.3, tone=.0, saffron=.5), seed=133)
    s.horse((x, y), k, legs='stand', tone=.15, seed=6, reins=tuple(a + V3(214, -96) * m))
    s.rock([(60, 1386), (110, 1330), (230, 1300), (420, 1290), (640, 1286), (820, 1296), (930, 1330), (1010, 1386)], .14, 3.6, 7, 30)
    s.pale = .55; rock_of_chittor(s, 330, 1700, 560, 900, 34); s.pale = .7; pl.camp(s, 1010, 60, 1600, 12, 70, seed=4); s.pale = 1.; s.army(1140, 20, 420, 6, 170, .24, flags=2); s.dust(980, 1200, .12); s.ground(1384, 40, 1600, 12, .4); [s.grass(gx, 1408, gk, 12) for gx, gk in ((70, 1.), (1030, .8), (1590, 1.))]
    s.sky(600, .13, 41)
    s.save(folder, 1404, 1438)


def chittor_story_2(folder):
    """Prince Pratap rides behind his father's men on a hill path and turns in the saddle to look back at Chittor."""
    s = Scene('chittor_story_2', 42); k = 1.10; x, y = 820, 1364; m = .755 * k; a = V3(x + 18 * k, y - 576 * k)
    s.rider(s.at(x - 460 * k, y - 960 * k, k), k, near=((-80, -610), (54, -596)), far=((112, -640), (196, -600)), hands=('fist', 'reins'), turns=(.1, .2), coat=.10, sash=.5, belt=True, sword=True, look_back=True, pratap='bare', seed=141)
    s.horse((x, y), k, legs='walk', tone=.10, seed=8, reins=tuple(a + V3(218, -96) * m))
    s.pale = .6
    for x2, y2, q, sd in ((1440, 1170, .46, 142), (1250, 1100, .36, 143)): c = V3(x2 + 18 * q, y2 - 576 * q) + V3(44, -140) * .755 * q; l = lambda c=c, q=q: s.spear(tuple(c + V3(-.08, -1) * 480 * q), tuple(c + V3(.08, 1) * 400 * q), 4., 60); s.rider(s.at(x2 - 460 * q, y2 - 960 * q, q), q, near=((-70, -610), (10, -640)), far=((80, -640), (170, -600)), hands=(('fist', l, 4), 'reins'), coat=.14, shield=True, head=dict(hat='wound', tone=.14), seed=sd); s.horse((x2, y2), q, legs='walk', tone=.14, seed=sd)
    s.pale = .8; s.tree((1560, 1060), 480, .6, -.15); s.pale = .7; s.hill([(980, 1120), (1080, 980), (1220, 800), (1360, 660), (1500, 600), (1720, 560)], .13, 3.6, 34, 22, 21); s.pale = .42; rock_of_chittor(s, 40, 620, 700, 820, 15, seed=5); s.pale = 1.
    s.ridge(np.linspace(0, s.W, 9), np.array([830, 836, 820, 826, 790, 740, 700, 690, 700.]), .07, 60, 5, 10); pl.path(s, [(1300, 1130), (1210, 1190), (1010, 1270), (700, 1330), (300, 1400)], 24, 150); s.ground(1372, 40, 1600, 10, .34); [s.grass(gx, 1406, gk, 12) for gx, gk in ((70, 1.), (300, .8), (1180, .9), (1560, 1.1))]
    s.sky(600, .13, 42)
    s.save(folder, 1404, 1438)


def chittor_story_3(folder):
    """By the light of one torch the captains Jaimal and Patta set a great stone into the hole in the wall."""
    s = Scene('chittor_story_3', 43); P = s.P; k = 1.14
    st = [(640, 1326, 1), (628, 1180), (660, 1084, 1), (800, 1060), (960, 1072, 1), (1000, 1190), (984, 1326, 1), (810, 1340)]
    s.man((420, 1330), k, False, 'kneel', 14, ((60, -330), (204, -236)), ((150, -400), (226, -330)), ('open', 'open'), (.1, .2), coat=.24, skirt=.06, studs=True, belt=True, sash=0., head=dict(hat='wound', moustache='down', age=1, nose=.3, tone=.10), seed=151)
    s.man((1220, 1334), k * .98, True, 'kneel', 12, ((60, -330), (204, -210)), ((150, -400), (226, -330)), ('open', 'open'), (.1, .2), coat=.20, skirt=.05, mail=True, belt=True, sash=.5, shield=True, head=dict(hat='wound', moustache='thin', nose=-.2, tone=.2), seed=152)
    s.part(st, .26, 4., [([(700, 1090), (690, 1190), (710, 1290)], [.6, 2., .4]), ([(900, 1100), (930, 1160), (920, 1260)], [.6, 2., .4]), ([(740, 1150), (820, 1160), (880, 1150)], [.4, 1.8, .3])], .34, 60)
    pl.torch(s, 1500, 700, 120, 1.7); s.part([(1478, 726, 1), (1524, 726, 1), (1518, 748, 1), (1484, 748, 1)], .6, 2.4, (), .3, 6)
    # the breach: masonry with a ragged gap, behind it men with baskets in a line against the night
    F = pl.Face((20, 90), (1620, 90), (1620, 1350), (20, 1350)); gap = [(560, 1350, 1), (548, 1200), (500, 1120, 1), (520, 1010), (470, 900, 1), (520, 780), (560, 690, 1), (700, 640), (850, 610, 1), (980, 660), (1080, 720, 1), (1090, 850), (1140, 960, 1), (1100, 1080), (1120, 1200, 1), (1090, 1350, 1)]; hole = s.P.inside(sp([q[:2] for q in gap], 200))
    s.pale = .62
    for bx, sd in ((640, 153), (800, 154), (960, 155)): pl.basket(s, bx + 44, 846, 34, 40); s.man((bx, 1080), .34, False, 'stand', 4, ((30, -640), (110, -640)), None, ('open', None), dress='dhoti', coat=0., skirt=.1, step=.5, head=dict(hat='wound', tone=.2), seed=sd)
    s.pale = 1.; keep = s.B.cover.copy(); s.wash(hole, None, .1, .62, .9, rim=.1); s.B.cover[:] = np.maximum(keep, hole.astype(np.float32)); pts = np.array([q[:2] for q in gap], float); s.P.b(pts[:8], [3., 5., 3.4], dry=.3); s.P.b(pts[7:], [2., 3.6, 2.4], dry=.3)
    pl.stones(s, F, 16, seed=4, keep=.75, lw=1.5); wall_ = np.ones_like(hole); lit = np.clip(np.hypot(s.x - 1500, s.y - 620) / 900, 0, 1); a = np.clip((.10 + .36 * lit) * kit.soft(np.clip((s.y - 70 + 40 * s.N[1]) / 60, 0, 1)) * (1 + .12 * s.N[1]), 0, 1).astype(np.float32); s.B.ink((0, s.B.H, 0, s.B.W), a, .8); s.glow(1500, 600, 240, .45); s.ground(1370, 40, 1600, 10, .34)
    s.save(folder, 1404, 1438)


def chittor_truth_1(folder):
    """Three miners of the army of Akbar push a sack into a tunnel under the wall; one holds up a hand to listen."""
    s = Scene('chittor_truth_1', 44); P = s.P; k = .86
    pl.sack(s, 1130, 1330, 250, 220, .12); [P.f([(1060 + 30 * i, 1110), (1066 + 30 * i, 1124)], [2., .6], n=5) for i in range(5)]
    s.man((880, 1336), k, False, 'kneel', 24, ((90, -330), (200, -262)), ((150, -400), (214, -340)), ('open', 'open'), (.1, .2), dress='dhoti', coat=0., skirt=.08, hem=None, jewel=False, head=dict(hat='wound', tone=.2), seed=161)
    s.man((560, 1340), k * .98, False, 'kneel', 4, ((40, -420), (120, -540)), ((116, -330), (180, -250)), ('open', 'open'), (.0, .1), dress='dhoti', coat=0., skirt=.05, hem=None, jewel=False, look_back=False, tilt=-6, head=dict(hat='wound', moustache='thin', beard='short', tone=.06), seed=162)
    w = V3(300, 1340); lamp_ = lambda: (s.part([(398, 1000, 1), (470, 1000, 1), (458, 1030), (410, 1030)], .6, 2.4, (), .3, 6), pl.flame(s, (462, 996), 56))
    s.man((250, 1344), k * .96, False, 'kneel', 8, ((40, -380), (150, -330)), None, ('open', None), (-.15, .1), dress='dhoti', coat=0., skirt=.12, hem=None, jewel=False, head=dict(hat='mughal', moustache='down', age=1, tone=.05), seed=163); lamp_()
    pl.stick(s, (1330, 1350), (1420, 1040), 7, .4); s.part([(1370, 1050, 1), (1420, 1020), (1490, 1030, 1), (1430, 1046), (1376, 1068, 1)], .6, 2.6, (), .3, 6)
    # the mouth of the earth around them; above, the foot of the wall
    g = s.g; top = sp([(20, 760), (180, 700), (420, 660), (700, 676), (980, 720), (1240, 800), (1440, 930), (1560, 1120), (1600, 1390)], 160) + np.stack([0 * np.arange(160.), g.normal(size=160) * 5], 1); cave = P.inside(np.concatenate([top, [(20, 1390)]])); s.B.stroke(top * s.u, np.interp(np.linspace(0, 1, 160), (0, .5, 1), (4., 7., 5.)), .93, dry=.4)
    s.B.cover[:] = np.maximum(s.B.cover, 0); q = np.clip(np.hypot(s.x - 470, s.y - 960) / 760, 0, 1); a = np.where(cave, (.12 + .72 * q) * (1 + .10 * s.N[1]), 0).astype(np.float32); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(a, 0, .9), .85); s.glow(470, 960, 230, .42); s.B.cover[:] = np.maximum(s.B.cover, cave)
    for _ in range(70): x, y = g.uniform(40, 1600), g.uniform(470, 1300); s.P.b([(x, y), (x + g.uniform(8, 40), y + g.normal() * 8)], g.uniform(1, 4), tone=.4, dry=.8, n=8)
    F = pl.Face((60, 60), (1580, 60), (1610, 440), (30, 440)); pl.stones(s, F, 8, seed=6, keep=.8, lw=1.3); s.part([(60, 40, 1), (1580, 40, 1), (1612, 440, 1), (28, 440, 1)], .16, 3.6, (), .24, 40); e = np.clip((s.y - 440) / 200, 0, 1); s.B.ink((0, s.B.H, 0, s.B.W), np.clip((.12 + .10 * e) * (1 + .3 * s.N[1]) * (s.y > 440), 0, 1).astype(np.float32), .7); s.save(folder, 1404, 1438)


def chittor_truth_2(folder):
    """Jaimal stands on the broken wall by torchlight and shows a mason where the next stone must go."""
    s = Scene('chittor_truth_2', 45); P = s.P; k = .92
    s.man((560, 1010), k, False, 'stand', 0, ((-40, -640), (120, -650)), ((110, -640), (150, -540)), ('point', 'fist'), (.1, .1), coat=.24, skirt=.06, studs=True, belt=True, sword=True, sash=.5, step=.5, head=dict(hat='wound', moustache='down', age=1, nose=.3, tone=.10), seed=171)
    at = V3(1130, 1150); q = .84; w = lambda p: tuple(at + V3(-p[0], p[1]) * q); ham = lambda: (s.part([w((70, -470)) + (1,), w((150, -462)) + (1,), w((148, -424)) + (1,), w((68, -432)) + (1,)], .6, 2.6, (), .3, 8), pl.stick(s, w((112, -640)), w((108, -460)), 5, .3))
    s.man(tuple(at), q, True, 'stand', 6, ((-50, -620), (76, -600)), ((116, -640), (190, -560)), (('fist', ham, 5), 'open'), (.05, .1), dress='dhoti', coat=0., skirt=.05, step=.6, jewel=False, tilt=-12, head=dict(hat='wound', moustache='down', beard='short', tone=.0), seed=172)
    pl.torch(s, 330, 640, 130, 1.5); pl.stick(s, (330, 660), (330, 1010), 6, .4)
    # the broken wall: a stepped edge, loose stones
    pl.heap(s, 900, 1130, 150, 110, 8); o = [(40, 1010, 1), (700, 1010, 1), (712, 1064, 1), (800, 1070, 1), (806, 1130, 1), (1290, 1150, 1), (1300, 1210, 1), (1400, 1220, 1), (1420, 1390, 1), (40, 1390, 1)]; pl.stones(s, pl.Face((40, 1010), (1420, 1010), (1420, 1390), (40, 1390)), 7, seed=8, keep=.8, lw=1.6); s.part(o, .24, 4.2, (), .3, 60)
    s.pale = .6; [P.b([(900 + 90 * i, 1330 - 10 * i), (980 + 90 * i, 1316 - 10 * i), (1010 + 90 * i, 1340 - 10 * i)], [3., 7., 4.], tone=.7, dry=.6) for i in range(4, 8)]; pl.camp(s, 1260, 1440, 1610, 3, 46, seed=2, smoke=0, flags=0); s.pale = 1.; s.glow(1520, 1220, 50, .6)
    s.ridge(np.linspace(0, s.W, 7), np.array([1000, 980, 970, 960, 970, 950, 960.]), .20, 60, 6, 10); pl.night(s, .46, 1150, (1330, 230, 50), 36, ((330, 560, 330),)); s.glow(330, 540, 260, .45); s.save(folder, 1404, 1438)


def chittor_truth_3(folder):
    """An old farmer with his grandchild and his bundle looks back from the plain at the silent rock."""
    s = Scene('chittor_truth_3', 46); P = s.P; k = 1.02; at = V3(1000, 1366); w = lambda p: tuple(at + V3(-p[0], p[1]) * k)
    # the child holds his hand; the bundle hangs from a stick on his shoulder
    s.man((752, 1376), .60, True, 'stand', 0, ((-50, -600), (40, -520)), ((60, -740), (-40, -830)) if False else None, ('open', None), (0., 0.), dress='ghagra', coat=.16, skirt=.10, pattern=(36, .7), plain=True, big=.215, head=dict(hat='veil', moustache=None, tone=.04), seed=181)
    s.man(tuple(at), k, True, 'stand', 5, ((-70, -620), (60, -720)), ((112, -620), (196, -500)), (('fist', lambda: pl.stick(s, w((130, -700)), w((-210, -812)), 6, .35), 5), 'open'), (.0, .2), dress='dhoti_long', skirt=.05, step=.5, sash=.5, jewel=False, head=dict(hat='wound', moustache='down', age=1, tone=.0), seed=182)
    b = V3(*w((-196, -800))); s.part([tuple(b + p) for p in ((-10, -4), (-50, 40), (-84, 110), (-60, 176), (10, 190), (74, 170), (92, 100), (56, 40), (16, -2))], .14, 3.4, [([b + (0, 4), b + (-30, 60), b + (-40, 140)], [2., 2.2, .4]), ([b + (4, 4), b + (24, 60), b + (30, 130)], [2., 2., .4]), ([b + (0, 6), b + (0, 50), b + (-6, 90)], [1.6, 1.6, .3])], .26, 26, pattern=(40, .8)); s.part([tuple(b + p) for p in ((-14, -4), (-34, -30), (-10, -24), (4, -34), (14, -22), (34, -26), (16, 0))], .1, 2.4, (), .2, 6)
    s.pale = .5; at_ = rock_of_chittor(s, -40, 1330, 650, 960, 30, (420, 760), 7); s.pale = 1.; pl.field(s, 1010, 1330, n=0) if False else None; s.pale = .6; pl.babul(s, 1500, 1090, 300); pl.babul(s, 170, 1120, 240); s.pale = 1.; s.ridge(np.linspace(0, s.W, 7), np.array([960, 958, 962, 956, 950, 940, 944.]), .07, 40, 8, 10); pl.path(s, [(620, 990), (680, 1060), (640, 1160), (860, 1390)], 10, 170); s.ground(1372, 40, 1600, 12, .36); [s.grass(gx, 1406, gk, 12) for gx, gk in ((70, 1.), (420, .8), (1250, .9), (1560, 1.1))]
    s.sky(600, .13, 44)
    s.save(folder, 1404, 1438)


def chittor_truth_4(folder):
    """At Agra a father lifts his son to look at two stone riders on elephants beside a gate; an old man turns his head away."""
    s = Scene('chittor_truth_4', 47); P = s.P; k = .80; at = V3(560, 1372)
    # the boy sits on his father's arm
    b = (at[0] + 96, at[1] - 520 * k); s.man((b[0] - 10, b[1] - 6), .50, False, 'sit', 0, ((60, -330), (170, -350)), None, ('point', None), (0., 0.), coat=.16, skirt=.05, sash=.5, plain=True, big=.215, head=dict(hat='child', moustache=None), seed=191)
    s.man(tuple(at), k, False, 'stand', -3, ((-40, -560), (110, -540)), ((110, -560), (150, -520)), ('open', 'open'), (-.05, 0.), coat=.12, skirt=.05, pattern=(44, .8), step=.3, tilt=-8, head=dict(hat='mughal', moustache='down', tone=.05), seed=192)
    s.man((230, 1378), .78, True, 'stand', 6, ((-60, -620), (60, -560)), None, ('fist', None), (.1, 0.), coat=.04, skirt=.03, step=.2, sash=0., tilt=14, head=dict(hat='mughal', moustache='down', beard='full', age=1), seed=193)
    # the statues: worn stone, the features no longer to be read
    s.pale = .62; q = .46
    for x, fl in ((1010, False), (1500, True)):
        on = s.mount((x, 1080), q, fl); c = on((640, 190)); H = s.at(c[0], c[1] + 520 * .36, .36, 0, fl)
        s.fuse(H, [[(-30, -840), (-44, -900), (-34, -970), (6, -994), (46, -970), (52, -910), (44, -860), (30, -832)], [(-40, -850), (-84, -810), (-100, -700), (-84, -560), (0, -536), (80, -560), (96, -690), (70, -810), (30, -850)], [(-80, -560), (-104, -430), (-60, -330), (20, -320), (90, -360), (96, -470), (70, -560)], [(40, -800), (110, -690), (190, -640), (196, -610), (130, -620), (40, -700)]], .14, 2.6, .30, 10, ()); s.elephant((x, 1080), q, fl, tone=.16, cloth=False, legs='stand', tusks=False, seed=7)
        pl.stones(s, pl.Face((x - 250, 1080), (x + 250, 1080), (x + 250, 1230), (x - 250, 1230)), 3, seed=5, keep=.6); s.part([(x - 262, 1070, 1), (x + 262, 1070, 1), (x + 262, 1100, 1), (x + 250, 1100, 1), (x + 250, 1236, 1), (x - 250, 1236, 1), (x - 250, 1100, 1), (x - 262, 1100, 1)], .12, 3., (), .26, 26)
    s.pale = .46; pl.gate(s, 1254, 1190, 900, 'mughal', open=1., tone=.14); s.pale = 1.; s.ground(1300, 40, 1600, 10, .3); s.ground(1386, 40, 1600, 10, .36); s.sky(560, .12, 46); s.save(folder, 1404, 1438)


def chittor_truth_5(folder):
    """Maharana Pratap, 32 years old, stands alone on a hill and looks towards Chittor."""
    s = Scene('chittor_truth_5', 48); P = s.P; k = 1.02
    s.man((480, 1210), k, False, 'stand', 0, ((-88, -640), (36, -574)), ((104, -640), (128, -500)), ('fist', 'open'), (.1, .2), coat=.10, skirt=.03, sash=.5, belt=True, sword=True, step=.5, pratap='bare', seed=201)
    s.rock([(40, 1390), (90, 1290), (200, 1226), (380, 1212), (600, 1208), (720, 1226), (830, 1290), (900, 1390)], .22, 4., 9, 50); s.pale = .8; s.tree((150, 1240), 560, .7, .12); s.pale = 1.
    s.pale = .30; rock_of_chittor(s, 860, 1600, 800, 900, 16, seed=9); s.pale = 1.; s.glow(1240, 800, 420, .34); s.pale = .7; s.hill([(800, 1390), (930, 1260), (1080, 1180), (1240, 1150), (1420, 1190), (1720, 1290)], .13, 3.4, 30, 26, 22); s.pale = 1.
    for i, y in enumerate((930, 1000, 1080)): s.pale = .4 + .15 * i; s.ridge(np.linspace(0, s.W, 9), y + np.array([0, 16, -14, 10, -8, 20, 0, 14, -10.]), .06, 50, 20 + i, 14)
    s.pale = 1.; [s.grass(gx, 1300 + 4 * i, gk, 12) for i, (gx, gk) in enumerate(((760, .9), (240, .8)))]; s.sky(560, .12, 47); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- people who come back; what is given in the call wins
WHO = dict(
    pratap=dict(pratap='bare', coat=.20, mail=True, belt=True, sword=True, sash=.5, skirt=.03), pratap_helmet=dict(pratap='helmet', coat=.20, mail=True, belt=True, sword=True, sash=.5, skirt=.03), pratap_plain=dict(pratap='bare', coat=.05, sash=.5, skirt=.03, sword=True, belt=True, braids=False), pratap_old=dict(pratap='grey', coat=.03, sash=.5, skirt=.02),
    amar=dict(coat=.18, mail=True, belt=True, sword=True, sash=.5, skirt=.04, head=dict(hat='wound', moustache='thin', saffron=.45, face=dict(nose=.5, hook=.4, brow=.2, chin=.3, jaw=-.6, mature=-1, skin=-.4))),
    bhamashah=dict(coat=.0, skirt=.0, sash=.0, head=dict(hat='wound', moustache='down', tone=.0, face=dict(nose=.1, hook=-.6, chin=.2, jaw=.9, brow=-.6, mature=.1, skin=-.8))),
    mewar=dict(coat=.12, skirt=.05, belt=True, sash=.0, head=dict(hat='wound', moustache='up', tone=.12)), mewar_mail=dict(coat=.20, mail=True, skirt=.05, belt=True, head=dict(hat='wound', moustache='down', tone=.06)),
    mughal=dict(coat=.20, skirt=.10, belt=True, braids=False, head=dict(hat='mughal', moustache='down', beard='short', tone=.10)), mughal_mail=dict(coat=.24, mail=True, skirt=.10, belt=True, head=dict(hat='helmet', moustache='down', beard='short')),
    akbar=dict(coat=.08, skirt=.04, sash=.5, pattern=(44, .8), braids=False, head=dict(hat='mughal', moustache='down', saffron=.5, tone=0., face=dict(nose=.0, hook=-.2, brow=.3, chin=.1, jaw=.9, mature=.1, skin=-.1))),
    bhil=dict(dress='dhoti', coat=0., skirt=.08, head=dict(hat='wound', moustache='thin', tone=.18, face=dict(skin=.8))), farmer=dict(dress='dhoti', coat=0., skirt=.03, jewel=False, head=dict(hat='wound', moustache='down', tone=.02)), farmwife=dict(dress='ghagra', coat=.30, skirt=.10, pattern=(48, .9), head=dict(hat='veil', moustache=None, tone=.05)),
    shahbaz=dict(coat=.14, skirt=.05, sash=.0, pattern=(50, .9), braids=False, head=dict(hat='mughal', moustache='down', beard='full', tone=.03, face=dict(nose=.7, hook=.7, brow=.8, chin=.4, jaw=-.2, mature=.8, skin=-.2))),
    mujahid=dict(coat=.22, mail=True, skirt=.09, belt=True, sword=True, sash=.0, head=dict(hat='helmet_wound', moustache='down', beard='short', tone=.10, face=dict(nose=-.2, hook=.3, brow=.6, chin=-.2, jaw=.7, mature=.5, skin=.3))),
    jagannath=dict(coat=.20, mail=True, skirt=.05, belt=True, sword=True, sash=.5, head=dict(hat='wound', moustache='up', tone=.05, face=dict(nose=.2, hook=.2, brow=.1, chin=.6, jaw=.8, mature=.3, skin=.1))),
    durgavati=dict(dress='sari', mail=True, coat=.20, skirt=.06, beads=True, head=dict(hat='veil', moustache=None, saffron=.5, tone=0.)))


def person(s, who, at, k, flip=False, near=None, far=None, hands=('open', 'open'), turns=(0., 0.), pose='stand', lean=0., **z):
    """man() with the dress of WHO. A hand ('spear', up, lean) holds a spear whose foot stands on his ground, ('lift', up, down, lean) one that is carried."""
    q = {**WHO[who], **z}; q['head'] = {**WHO[who].get('head', {}), **z.get('head', {})}; at = V3(*at); sg = -1 if flip else 1; w = lambda p: tuple(at + V3(p[0] * sg, p[1]) * k); h = []
    for j, t, x in zip((near, far), turns, hands):
        if isinstance(x, tuple) and x[0] == 'spear': x = ('fist', shaft(s, w(j[0]), w(j[1]), t * sg, k, x[1], 0, x[2] * sg, 5.4 * k, 105 * k, ground=at[1] + 6), 6 * k)
        elif isinstance(x, tuple) and x[0] == 'lift': x = ('fist', shaft(s, w(j[0]), w(j[1]), t * sg, k, x[1], x[2], x[3] * sg, 5.4 * k, 105 * k), 6 * k)
        h.append(x)
    return s.man(tuple(at), k, flip, pose, lean, near, far, tuple(h), turns, **q)


def horseman(s, who, at, k, flip=False, near=((-108, -622), (0, -650)), far=((112, -634), (194, -600)), hand='fist', turn=.05, legs='walk', lean=0., tone=.12, hseed=6, **z):
    """A rider of WHO on a horse that stands at at. hand: fist, open, point or (up, down, lean): a lance."""
    x, y = at; m = .755 * k; sg = -1 if flip else 1; a = V3(x + 18 * k * sg, y - 576 * k); q = {**WHO[who], **z}; q['head'] = {**WHO[who].get('head', {}), **z.get('head', {})}; H = s.at(x - 460 * k * sg, y - 960 * k, k, 0, flip); w = lambda p: tuple(a + V3(p[0] * sg, p[1] + 505) * m)
    if isinstance(hand, tuple): hand = ('fist', shaft(s, w(near[0]), w(near[1]), turn * sg, m, hand[0], hand[1], hand[2] * sg, 5.4 * m, 110 * m), 6 * m)
    s.rider(H, k, flip, lean, near=near, far=far, hands=(hand, 'reins'), turns=(turn, .2), **q); s.horse((x, y), k, flip, legs=legs, tone=tone, seed=hseed, reins=tuple(a + V3(220 * sg, -98) * m))


def people_study(folder):
    """Three men, large: standing in a coat, sitting, bare to the waist. Only to look at the kit."""
    s = Scene('people_study', 90); k = 1.24; at = V3(330, 1372); w = lambda p: tuple(at + V3(p[0], p[1]) * k)
    s.man(tuple(at), k, False, 'stand', 0, ((-150, -622), (-172, -758)), ((112, -624), (138, -494)), (('fist', shaft(s, w((-150, -622)), w((-172, -758)), .5, k, 330, 860, .03, 6., ground=1378), 7), 'open'), (.5, .1), coat=.22, skirt=.04, sash=.5, belt=True, sword=True, step=.4, head=dict(hat='wound', moustache='up'), seed=231)
    s.man((850, 1376), k, False, 'sit', 0, ((-118, -286), (6, -236)), ((112, -280), (176, -196)), ('open', 'open'), (.1, .2), coat=.08, skirt=.03, sash=.5, head=dict(hat='mughal', moustache='down', beard='short', age=1), seed=232)
    at2 = V3(1350, 1372); w2 = lambda p: tuple(at2 + V3(-p[0], p[1]) * k * .97); s.man(tuple(at2), k * .97, True, 'stand', 0, ((-122, -616), (-62, -512)), ((112, -630), (156, -760)), ('fist', ('fist', shaft(s, w2((112, -630)), w2((156, -760)), -.6, k, 360, 910, -.02, 5., ground=1378), 6)), (.1, .6), dress='dhoti', skirt=.05, step=.6, sash=.0, head=dict(hat='bare', moustache='thin'), seed=233)
    s.ground(1392, 40, 1600, 10, .3); s.save(folder, 1404, 1438)


def people_study_2(folder):
    """The rest of the kit: a captain in mail kneeling, a woman with a jar, a village woman sitting, a rider with shield and lance."""
    s = Scene('people_study_2', 91); k = 1.0; at = V3(250, 1376); w = lambda p: tuple(at + V3(p[0], p[1]) * k)
    s.man(tuple(at), k, False, 'kneel', 6, ((-118, -360), (30, -300)), ((120, -350), (168, -230)), ('open', 'open'), (.1, .2), coat=.24, skirt=.06, sash=.5, belt=True, mail=True, head=dict(hat='helmet_wound', moustache='down', beard='short'), seed=241)
    s.man((540, 1376), .92, False, 'stand', 0, ((-112, -620), (-26, -540)), ((106, -626), (130, -500)), ('open', 'open'), (.2, .1), dress='ghagra', coat=.30, skirt=.10, pattern=(52, 1.), step=.4, head=dict(hat='veil', moustache=None, tone=.05), seed=242)
    s.man((790, 1330), .72, True, 'sit', 3, ((-104, -226), (40, -190)), ((100, -230), (150, -190)), ('open', 'open'), (.0, .1), dress='sari', coat=.26, skirt=.10, head=dict(hat='veil', moustache=None, tone=.10), seed=243)
    x, y, q = 1190, 1370, .92; m = .755 * q; a = V3(x + 18 * q, y - 576 * q); c = a + V3(20, -159) * m
    s.rider(s.at(x - 460 * q, y - 960 * q, q), q, near=((-122, -616), (-14, -664)), far=((118, -634), (200, -598)), hands=(('fist', lambda: s.spear(tuple(c + (30, -600)), tuple(c + (-24, 480)), 5., 110), 6), 'reins'), turns=(.05, .2), coat=.22, sash=.5, belt=True, sword=True, shield=True, head=dict(hat='wound', moustache='up'), seed=244)
    s.horse((x, y), q, legs='walk', tone=.12, seed=6, reins=tuple(a + V3(220, -98) * m)); s.ground(1396, 40, 1600, 10, .3); s.save(folder, 1404, 1438)


def bazbahadur_story_1(folder):
    """Rani Durgavati stands before a round hut and speaks with an old village woman, eye to eye."""
    s = Scene('bazbahadur_story_1', 92); person(s, 'durgavati', (560, 1376), 1.16, False, ((-96, -620), (10, -560)), ((96, -636), (180, -640)), ('open', 'open'), (.0, .0), step=.3, seed=301)
    person(s, 'farmwife', (1080, 1380), 1.10, True, ((-88, -616), (-6, -560)), ((92, -630), (150, -560)), ('open', 'open'), (.1, .1), step=.3, lean=3, coat=.24, skirt=.08, head=dict(age=1), seed=302)
    s.pale = .75; pl.hut(s, 1420, 1240, 360, 520); s.pale = .6; s.hill([(-60, 1130), (120, 860), (300, 760), (520, 720), (760, 840), (1000, 1100)], .12, 3.2, 26, 20, 5); s.pale = .7; pl.forest(s, 1150, 60, 1240, 150, seed=4); s.pale = 1.; s.sky(700, .13, 9); s.ground(1392, 40, 1600, 12, .34); [s.grass(gx, 1406, gk, 12) for gx, gk in ((80, 1.), (820, .8), (1560, 1.))]
    s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- things for the chapters of Mewar
def helmet(s, c, k=1., turn=0.):
    """A helmet that is carried: steel bowl with its spike, a border, a short curtain of mail. c: the middle of its rim."""
    H = s.at(*c, k, turn); s.part([(-62, 0, 1), (-60, -34), (-40, -72), (0, -92), (40, -72), (60, -34), (62, 0, 1), (0, 9)], .34, 3. * k, [([(-26, -74), (-38, -40), (-36, -10)], [.4, 1.7, .4]), ([(4, -86), (6, -50), (4, -8)], [.4, 1.5, .4]), ([(34, -70), (46, -40), (44, -10)], [.4, 1.7, .4])], .3, 16 * k, 0, H, deco=lambda: band(H, [(-58, -10), (0, -2), (58, -10)], 5, 10, lw=1.)); s.part([(-6, -90, 1), (0, -136, 1), (6, -90, 1)], .5, 2. * k, (), .2, 3, 0, H); m = s.part([(-58, 2, 1), (0, 10), (58, 2, 1), (52, 48), (28, 58), (0, 50), (-30, 60), (-52, 46)], .28, 2.4 * k, [([(x, 12), (x + 4, 30), (x, 48)], [.4, 1.2, .3]) for x in range(-44, 50, 14)], .25, 10 * k, 0, H)


def beacon(s, x, y, w, h, n=11, seed=3, thick_=.034):
    """Dry trunks set up like a tent and bound with rope: a fire that waits. (x, y): the middle of its foot."""
    g = np.random.default_rng(seed)
    for i in sorted(range(n), key=lambda i: -abs(i - n / 2)): u = (i + .5) / n * 2 - 1; pl.stick(s, (x + u * w * .5, y + g.uniform(-8, 6) - (1 - abs(u)) * 4), (x + u * w * .10 + g.uniform(-.09, .09) * w, y - h * g.uniform(.82, 1.06)), w * thick_, .18 + .26 * g.random(), min(2.8, max(1.1, w * .012)))


def barricade(s, x, y, w, k=1., seed=2):
    """A street closed with a cart on its side, a bed, beams and baskets. (x, y): the left foot; w: how wide."""
    g = np.random.default_rng(seed); pl.basket(s, x + w * .10, y, 110 * k, 100 * k); pl.sack(s, x + w * .24, y + 4, 120 * k, 100 * k); pl.wheel(s, (x + w * .52, y - 112 * k), 112 * k); pl.basket(s, x + w * .88, y + 2, 120 * k, 112 * k)
    [pl.stick(s, (x + w * a, y - b_ * k), (x + w * c, y - d * k), 9 * k, .3) for a, b_, c, d in ((.02, 118, .46, 150), (.40, 214, 1.0, 186), (.60, 60, .98, 52))]
    # the bed: a frame with its net, on its side
    q = [(x + w * .64, y - 8 * k, 1), (x + w * .66, y - 250 * k, 1), (x + w * .93, y - 262 * k, 1), (x + w * .95, y - 8 * k, 1)]; s.part(q, .10, 3.4 * k, [([(x + w * (.655 + .036 * i), y - 240 * k), (x + w * (.655 + .036 * i), y - 20 * k)], [.7, 1.2, .7]) for i in range(8)] + [([(x + w * .65, y - (30 + 30 * i) * k), (x + w * .94, y - (32 + 30 * i) * k)], [.7, 1.1, .7]) for i in range(8)], .2, 12 * k)
    s.part([(x + w * .02, y, 1), (x + w * .05, y - 190 * k, 1), (x + w * .62, y - 206 * k, 1), (x + w * .60, y, 1)], .30, 3.4 * k, [([(x + w * .05, y - (40 + 42 * i) * k), (x + w * .3, y - (44 + 42 * i) * k), (x + w * .61, y - (46 + 42 * i) * k)], [.6, 2., .6]) for i in range(4)], .26, 16 * k)


def town(s, x0, x1, y, h, n=9, tone=.10, seed=4, depth=2):
    """The houses of a small town of Mewar from afar: flat roofs, mud and stone, small doors and windows, a few of straw. y: the ground of the nearest row, h: a house."""
    g = np.random.default_rng(seed); lw = max(1.4, h * .022)
    for r_ in range(depth):
        w = (x1 - x0) / n * 1.18; e = s.pale; s.pale = e * (1 - .22 * r_)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5 * (r_ % 2)) / n + g.uniform(-.1, .1) * w; hh = h * g.uniform(.62, 1.05) * (1 + .5 * r_); yy = y - h * .42 * r_ + g.uniform(-3, 3); a, b_ = x - w * .5, x + w * .5
            for u in ((.26, .68) if hh > .8 * h else (.3,)): cx = a + w * u; s.part([(cx - w * .06, yy - hh * .56, 1), (cx + w * .06, yy - hh * .56, 1), (cx + w * .06, yy - hh * .36, 1), (cx - w * .06, yy - hh * .36, 1)], .72, lw * .6, (), 0, 0)
            cx = a + w * .72; s.part([(cx - w * .08, yy, 1), (cx - w * .08, yy - hh * .30, 1), (cx + w * .08, yy - hh * .30, 1), (cx + w * .08, yy, 1)], .7, lw * .6, (), 0, 0) if r_ == 0 else None
            s.part([(a, yy, 1), (a + 2, yy - hh, 1), (b_ - 2, yy - hh * 1.02, 1), (b_, yy, 1)], tone * g.uniform(.6, 1.6), lw, [([(a, yy - hh * .90), (x, yy - hh * .91), (b_, yy - hh * .92)], [.6, 1.4, .6])], .3, w * .2)
        s.pale = e


def cart(s, x, y, k=1., flip=False, load=6, oxen=1, seed=5):
    """A cart of the country with its oxen in front, sacks on it. (x, y): the ground under the wheel; it goes to the right."""
    import storyshivaji as sj; sg = -1 if flip else 1; X = lambda u: x + u * sg * k
    if oxen: sj.ox(s, (X(560), y), k * .80, flip, .03, seed); oxen > 1 and sj.ox(s, (X(620), y - 14 * k), k * .78, flip, .14, seed + 1)
    pl.wheel(s, (x, y - 128 * k), 128 * k); pl.stick(s, (X(-190), y - 196 * k), (X(560), y - 330 * k), 11 * k, .4); pl.stick(s, (X(-240), y - 204 * k), (X(240), y - 214 * k), 13 * k, .4)
    for i in range(load): pl.sack(s, X(-160 + 70 * (i % 5) + 30 * (i // 5)), y - (214 + 84 * (i // 5)) * k, 116 * k, 100 * k, .08 + .04 * (i % 3))


def spears(s, x0, x1, y, h, n=9, slant=.03):
    """New spears that lean in a row on a rail."""
    for i in range(n): x = x0 + (x1 - x0) * i / (n - 1); s.spear((x + slant * h + s.g.uniform(-4, 4), y - h * s.g.uniform(.96, 1.03)), (x, y), h * .0062, h * .13)
    [pl.stick(s, (x0 - 40, y - h * v), (x1 + 50, y - h * v), h * .009, .34) for v in (.56,)]; [pl.stick(s, (x, y - h * .60), (x, y + 6), h * .012, .4) for x in (x0 - 30, x1 + 40)]


# ---------------------------------------------------------------- Dewair, 1582
def dewair_story_1(folder):
    """Maharana Pratap stands up from a camp fire and picks up his helmet; the men around him look up."""
    s = Scene('dewair_story_1', 201); k = 1.12; at = V3(560, 1372); w = lambda p: tuple(at + V3(*p) * k)
    person(s, 'mewar', (1290, 1372), 1.08, True, ((-104, -240), (-10, -190)), ((104, -240), (166, -180)), pose='sit', tilt=-14, coat=.10, seed=202)
    pl.fire(s, (930, 1388), 1.25)
    person(s, 'pratap', at, k, False, ((-124, -610), (-6, -540)), ((104, -640), (190, -560)), ('open', ('open', lambda: helmet(s, w((226, -596)), 1.0), 0)), (.0, .1), lean=2, sash=.5, shield=False, seed=203)
    person(s, 'mewar_mail', (1000, 1240), .74, False, ((-104, -240), (-20, -190)), ((104, -240), (150, -170)), pose='sit', tilt=-12, seed=204); person(s, 'mewar', (190, 1250), .74, False, ((-104, -240), (10, -200)), ((104, -240), (160, -200)), pose='sit', tilt=-14, head=dict(moustache='down', tone=.05), seed=205)
    s.pale = .7; s.ridge(np.linspace(0, s.W, 9), np.array([800, 740, 700, 720, 660, 640, 690, 720, 690.]), .34, 260, 5, 40); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); [s.grass(gx, 1408, gk, 12) for gx, gk in ((70, 1.), (770, .7), (1590, 1.))]
    pl.night(s, .30, 760, None, 34, ((940, 1240, 420),)); s.save(folder, 1404, 1438)


def dewair_story_2(folder):
    """Bhamashah pours out coins on a cloth, and a smith already measures a boy for a coat of mail."""
    s = Scene('dewair_story_2', 211); P = s.P; k = 1.18; at = V3(330, 1366); w = lambda p: tuple(at + V3(*p) * k)
    def purse():
        c = V3(*w((268, -398))); s.part([(*(c + p[:2]), *p[2:]) for p in ((40, 26, 1), (12, 40, 1), (-30, 24), (-78, 4), (-92, -40), (-58, -70), (-8, -58), (28, -16))], .2, 3., [([c + (30, 24), c + (-10, 0), c + (-60, -20)], [1.4, 1.6, .3]), ([c + (20, 34), c + (-20, 18), c + (-66, 0)], [1.2, 1.4, .3])], .28, 14)
        for i in range(26): u = i / 25; s.part([tuple(c + (30 + 34 * u + s.g.uniform(-26, 26) * (.3 + u), 44 + 300 * u) + V3(9 * math.cos(a), 5.5 * math.sin(a))) for a in np.linspace(0, 6.28, 7)[:-1]], .10, 1.3, (), .2, 2, .5 if i % 3 == 0 else 0)
    person(s, 'bhamashah', at, k, False, ((-96, -380), (40, -330)), ((140, -412), (222, -392)), ('open', ('open', purse, 0)), (.0, .15), pose='kneel', tilt=8, seed=212)
    # the heap of coins on its cloth
    for i in range(60): u = s.g.normal() * .4; x, y = 650 + u * 90, 1368 - max(0, 1 - abs(u)) * 40 * s.g.random(); s.part([(x + 11 * math.cos(a), y + 6 * math.sin(a)) for a in np.linspace(0, 6.28, 8)[:-1]], .10, 1.4, (), .25, 3, .5 if i % 4 == 0 else 0)
    s.part([(490, 1366, 1), (640, 1350), (816, 1364, 1), (850, 1402, 1), (660, 1410), (452, 1404, 1)], .05, 3., [([(520, 1376), (540, 1390), (530, 1400)], [.4, 1.6, .3]), ([(760, 1372), (790, 1386), (800, 1398)], [.4, 1.6, .3])], .2, 12, pattern=(44, .9))
    # the smith with his cord, the boy with his arms a little lifted
    q = 1.02; a = V3(960, 1372); W = lambda p: tuple(a + V3(*p) * q); B_ = V3(1290, 1372)
    P.b([W((214, -640)), W((262, -628)), W((330, -634)), W((396, -650))], [2.4, 3., 2.4], dry=.1); [P.b([W((226 + 26 * i, -640)), W((226 + 26 * i, -626))], 1.6, n=6) for i in range(7)]; P.ink()
    s.part([(*W((-62, -500)), 1), W((0, -488)), (*W((74, -500)), 1), W((92, -400)), (*W((98, -262)), 1), W((10, -246)), (*W((-84, -262)), 1), W((-78, -400))], .5, 3., [([W((-40, -480)), W((-50, -380)), W((-52, -280))], [.5, 2., .4]), ([W((40, -484)), W((52, -380)), W((54, -276))], [.5, 2., .4])], .28, 20)
    person(s, 'farmer', a, q, False, ((-70, -620), (90, -610)), ((116, -660), (196, -640)), ('fist', 'fist'), (.0, .0), lean=4, step=.3, dress='jama', coat=.10, skirt=.10, belt=False, braids=False, jewel=False, tilt=4, head=dict(moustache='down', beard='short', tone=.1, face=dict(mature=.8, jaw=.6, skin=.5)), seed=213)
    person(s, 'mewar', B_, .98, True, ((-150, -640), (-190, -520)), ((140, -650), (170, -540)), ('open', 'open'), (.3, .3), dress='dhoti', coat=.04, skirt=.04, belt=False, sash=0., tilt=-3, head=dict(moustache=None, tone=.05, face=dict(mature=-1, jaw=-.5, skin=-.3, nose=-.3)), seed=214)
    s.pale = .75; spears(s, 560, 960, 1180, 640, 9); spears(s, 1420, 1590, 1180, 640, 5); s.pale = .55; s.skyline('haldighati_1', 900, 3., .10, depth=80, seed=9, trees=40); s.pale = 1.; s.ground(1386, 40, 1600, 12, .36); s.sky(640, .13, 21); s.save(folder, 1404, 1438)


def dewair_story_3(folder):
    """Maharana Pratap and Prince Amar Singh ride side by side at full speed towards a small post on a hill."""
    s = Scene('dewair_story_3', 221); horseman(s, 'pratap_helmet', (520, 1372), .90, legs='gallop', lean=14, hand=(520, 420, 1.02), near=((-110, -620), (0, -600)), tone=.05, hseed=5, shield=True, seed=222)
    horseman(s, 'amar', (930, 1240), .74, legs='gallop', lean=14, hand=(520, 400, .98), near=((-110, -620), (0, -600)), tone=.42, hseed=8, seed=223)
    s.pale = .72; beacon(s, 1530, 650, 120, 150, 7); pl.bastion(s, 1385, 656, 130, 62, line=2.6, moss=False)
    s.hill([(1130, 1180), (1180, 960), (1250, 780), (1320, 660), (1420, 640), (1560, 644), (1700, 700)], .14, 3.6, 26, 14, 6); s.pale = .55; s.ridge(np.linspace(0, s.W, 9), np.array([860, 830, 800, 820, 790, 760, 800, 790, 760.]), .10, 90, 3, 30); s.pale = 1.
    s.dust(1180, 1400, .26); s.ground(1386, 40, 1600, 14, .4); [s.grass(gx, 1406, gk, 12) for gx, gk in ((90, 1.), (900, .8), (1300, .9), (1570, 1.))]; s.sky(620, .13, 22); s.save(folder, 1404, 1438)


def dewair_truth_1(folder):
    """Men of Mewar pull a beacon apart with their hands while the guard of the post runs away downhill."""
    s = Scene('dewair_truth_1', 231); k = 1.06
    def log(x0, y0, x1, y1): return lambda: pl.stick(s, (x0, y0), (x1, y1), 13, .34, 2.8)
    a = V3(300, 1366); w = lambda p: a + V3(*p) * k; p1, p2 = w((214, -520)), w((40, -430)); person(s, 'mewar', a, k, False, ((-96, -600), (30, -530)), ((112, -640), (190, -560)), ('fist', ('fist', log(*(p2 + (-150, 70)), *(p1 + (330, -140))), 12)), (.0, .1), lean=-12, step=1.1, tilt=4, sword=True, seed=232)
    b_ = V3(1130, 1366); w = lambda p: b_ + V3(-p[0], p[1]) * k; p1 = w((222, -640)); person(s, 'mewar_mail', b_, k, True, ((-90, -610), (40, -570)), ((112, -650), (196, -650)), ('fist', ('fist', log(*(p1 + (230, 74)), *(p1 + (-190, -62))), 12)), (.0, .0), lean=-12, step=1.1, tilt=4, seed=233)
    beacon(s, 716, 1372, 470, 900, 9, 5, .040); [pl.stick(s, (560 + 60 * i, 1392 + 8 * (i % 2)), (760 + 60 * i, 1400 - 8 * (i % 2)), 11, .34) for i in range(3)]
    s.rock([(-20, 1420), (60, 1384), (420, 1376), (900, 1378), (1180, 1390), (1270, 1420)], .12, 3.2, 5, 20)
    s.pale = .7; [person(s, 'mughal', (x, y), q, False, ((-120, -640), (-150, -520)), ((130, -640), (210, -620)), ('fist', 'fist'), lean=12, step=1., seed=234 + i) for i, (x, y, q) in enumerate(((1430, 1290, .40), (1560, 1230, .34), (1370, 1150, .28)))]
    s.pale = .5; [s.part([(x - r, y, 1), (x - r * .8, y - h, 1), (x + r * .8, y - h, 1), (x + r, y, 1)], .3, 1.8, (), .3, 6) for x, y, r, h in ((1390, 900, 12, 60), (1190, 930, 9, 44), (300, 900, 10, 50))]; s.hill([(-40, 1150), (120, 950), (260, 880), (420, 900), (560, 1010), (660, 1130)], .12, 3., 20, 10, 8); s.hill([(1130, 1150), (1240, 950), (1380, 890), (1520, 860), (1700, 800)], .12, 3., 20, 10, 9); s.pale = .45; s.ridge(np.linspace(0, s.W, 9), np.array([800, 780, 840, 900, 930, 900, 860, 790, 760.]), .10, 90, 6, 30); s.pale = 1.; s.sky(680, .13, 23); s.save(folder, 1404, 1438)


def dewair_truth_2(folder):
    """Prince Amar Singh rides with his spear held high; an officer on the other side lifts his shield, still far from him."""
    s = Scene('dewair_truth_2', 241); horseman(s, 'amar', (500, 1372), .98, legs='gallop', lean=10, hand=(430, 520, .16), near=((-196, -700), (-150, -830)), turn=.2, tone=.10, hseed=5, seed=242)
    s.pale = .85; x, y, k = 1370, 1230, .56; m = .755 * k; a = V3(x - 18 * k, y - 576 * k); s.shield(tuple(a + V3(-150, -190) * m), 150 * m, 1.); horseman(s, 'mughal_mail', (x, y), k, True, ((-108, -640), (0, -640)), ((120, -640), (196, -650)), 'fist', legs='stand', lean=-4, tone=.36, hseed=9, seed=243, head=dict(face=dict(mature=.6)))
    s.pale = .8; s.army(1130, 1130, 1700, 6, 150, .26, flags=1, flip=True); s.army(1110, 20, 420, 6, 150, .26, flags=1); s.pale = .55; s.skyline('haldighati_2', 850, 3., .11, depth=80, seed=11, trees=40); s.pale = 1.; s.dust(1000, 1390, .30); s.ground(1386, 40, 1600, 14, .4); [s.grass(gx, 1406, gk, 12) for gx, gk in ((90, 1.), (980, .8), (1570, 1.))]; s.sky(620, .13, 24); s.save(folder, 1404, 1438)


def dewair_truth_3(folder):
    """Maharana Pratap, 56, grey, sits under a tree with his grandson on his knee and points at the hills that are his again."""
    s = Scene('dewair_truth_3', 251); k = 1.36; at = V3(590, 1330); w = lambda p: tuple(at + V3(*p) * k)
    person(s, 'mewar', w((96, -44)), .56 * k, False, ((40, -230), (130, -250)), None, ('open', None), pose='sit', plain=True, big=.215, belt=False, coat=.16, skirt=.08, tilt=-6, head=dict(hat='child', moustache=None), seed=252)
    person(s, 'pratap_old', at, k, False, ((-108, -230), (10, -160)), ((176, -372), (292, -420)), ('open', 'point'), (.0, .0), pose='sit', seed=253); pl.carpet(s, 200, 1010, 1300, 1394)
    pl.mango(s, 190, 1330, 1150); s.pale = .45; rock_of_chittor(s, 1130, 1600, 800, 900, 14); s.pale = .62; s.hill([(860, 1190), (960, 1080), (1080, 1030), (1240, 1010), (1420, 960), (1700, 940)], .13, 3., 26, 26, 7); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([960, 930, 900, 920, 900, 890, 910, 890, 900.]), .11, 60, 7, 50); s.pale = 1.; s.ground(1360, 40, 1600, 12, .4); [s.grass(gx, 1404, gk, 12) for gx, gk in ((70, 1.), (1140, .9), (1420, 1.), (1590, .8))]; s.sky(640, .12, 25); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Gogunda, 1576
def gogunda_story_1(folder):
    """Maharana Pratap stands among trees above the town and holds back a young man who wants to run down."""
    s = Scene('gogunda_story_1', 261); person(s, 'pratap', (500, 1370), 1.16, False, ((-116, -620), (-10, -540)), ((170, -690), (270, -700)), ('fist', 'open'), (.1, -.1), sash=.5, step=.3, seed=262)
    person(s, 'mewar', (900, 1374), 1.06, False, ((-130, -620), (-150, -500)), ((130, -640), (230, -560)), ('fist', 'open'), (.0, .0), lean=7, step=.9, belt=True, head=dict(moustache=None, face=dict(mature=-1, jaw=-.5)), seed=263)
    pl.teak(s, 120, 1330, 1240); s.pale = .8; pl.teak(s, 270, 1220, 940); s.pale = .8; pl.mango(s, 1560, 1330, 620); s.pale = .62; barricade(s, 1120, 1090, 250, .34); town(s, 1010, 1520, 1070, 96, 6, .08, 4, 3); s.pale = .5; s.hill([(700, 960), (900, 840), (1100, 770), (1300, 790), (1500, 730), (1720, 700)], .12, 3., 26, 16, 8); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); [s.grass(gx, 1406, gk, 12) for gx, gk in ((70, 1.), (700, .8), (1180, .9), (1580, 1.))]; s.sky(640, .13, 26); s.save(folder, 1404, 1438)


def gogunda_story_2(folder):
    """A Bhil draws the paths of the hills with a stick in the dust while Maharana Pratap kneels beside him."""
    s = Scene('gogunda_story_2', 271); P = s.P; k = 1.22; at = V3(400, 1262); w = lambda p: tuple(at + V3(*p) * k)
    person(s, 'bhil', at, k, False, ((-100, -330), (10, -250)), ((130, -370), (186, -270)), ('open', ('fist', lambda: pl.stick(s, w((180, -330)), w((286, 66)), 6, .4), 6)), (.0, .3), pose='kneel', tilt=12, lean=8, seed=272)
    person(s, 'pratap', (1210, 1262), k, True, ((-100, -360), (0, -260)), ((120, -370), (190, -290)), ('open', 'open'), (.0, .1), sword=False, pose='kneel', tilt=12, lean=4, seed=273)
    # his map: paths, a hill or two, small stones for the places
    for q, v in (([(330, 1396), (470, 1352), (610, 1372), (752, 1346), (900, 1376), (1070, 1340), (1240, 1356)], 4.6), ([(610, 1372), (700, 1410), (860, 1420), (1010, 1404), (1070, 1340)], 4.2), ([(752, 1346), (760, 1316), (840, 1296), (920, 1300)], 3.6), ([(470, 1352), (520, 1320), (600, 1312)], 3.4)): P.b(q, [1.2, v, v, 1.2], dry=.5, tone=.85)
    [P.b([(x - r, y), (x - r * .45, y - r * .9), (x + r * .3, y - r * .8), (x + r, y)], [.6, 2.6, .6], dry=.4, tone=.8) for x, y, r in ((400, 1420, 40), (560, 1410, 34), (930, 1350, 34), (1150, 1412, 42), (660, 1326, 28))]; P.ink(); [s.part([(x - 13, y), (x, y - 13), (x + 14, y - 3), (x + 6, y + 8)], .4, 2.2, (), .3, 4) for x, y in ((612, 1370), (900, 1374), (1070, 1338), (472, 1350))]
    s.pale = .66; [cart(s, x, 1000 + d, .22, False, 6, 1, 5 + i) for i, (x, d) in enumerate(((330, 0), (640, 4), (950, -2), (1260, 2)))]; pl.forest(s, 960, 20, 1620, 110, seed=6); s.pale = .5; s.hill([(-60, 960), (200, 780), (420, 700), (620, 760), (860, 880), (1060, 780), (1300, 690), (1500, 740), (1720, 860)], .12, 3., 34, 20, 9); s.pale = .8; pl.path(s, [(-20, 1012), (500, 1016), (1100, 1012), (1660, 1006)], 16, 22, stonesn=4); s.pale = 1.
    s.ground(1330, 40, 1600, 12, .34); [s.grass(gx, 1404, gk, 12) for gx, gk in ((70, 1.), (1500, .9), (1600, 1.))]; s.sky(600, .13, 27); s.save(folder, 1404, 1438)


def gogunda_story_3(folder):
    """Two Bhils sit on a rock over the road and turn a cart back with one lifted hand; the driver scratches his head."""
    s = Scene('gogunda_story_3', 281); k = 1.02; person(s, 'bhil', (420, 1010), k, False, ((-104, -240), (0, -190)), ((140, -400), (190, -520)), ('open', 'open'), (.0, .1), pose='sit', seed=282)
    person(s, 'bhil', (170, 1000), .98, False, ((-104, -240), (-10, -190)), ((104, -240), (150, -190)), ('open', 'open'), pose='sit', head=dict(moustache='down', tone=.3, face=dict(nose=.5, hook=.6, mature=.6, skin=.7)), seed=283)
    s.rock([(-20, 1420), (-20, 1030), (120, 1000), (330, 1008), (540, 1012), (600, 1060), (618, 1180), (640, 1300), (664, 1420)], .22, 3.8, 9, 50)
    x, y, q = 1400, 1384, .66; person(s, 'farmer', (x - 60, y - 210 * q), .80, True, ((-176, -420), (-96, -540)), ((96, -230), (150, -170)), ('open', 'open'), (.1, .0), pose='sit', coat=.12, tilt=-8, head=dict(tone=.0, face=dict(mature=.3, jaw=.3)), seed=284)
    cart(s, x, y, q, True, 6, 2, 7); s.pale = .55; town(s, 760, 1560, 900, 84, 9, .08, 8, 2); s.hill([(560, 900), (760, 760), (980, 700), (1200, 730), (1420, 660), (1720, 620)], .11, 3., 26, 16, 10); s.pale = 1.; pl.path(s, [(1040, 900), (1100, 1000), (1000, 1140), (1160, 1400)], 12, 330); s.ground(1392, 640, 1600, 10, .4); [s.grass(gx, 1406, gk, 12) for gx, gk in ((770, .9), (1590, 1.))]; s.sky(560, .13, 28); s.save(folder, 1404, 1438)


def gogunda_truth_1(folder):
    """Soldiers of Man Singh turn over an empty sack behind a barricade of beds and carts, and one laughs without joy."""
    s = Scene('gogunda_truth_1', 291); k = 1.04; at = V3(560, 1300); w = lambda p: at + V3(*p) * k
    def empty():
        c = w((214, -640)); s.part([(*(c + p[:2]), *p[2:]) for p in ((-84, -16, 1), (0, -30), (96, -22, 1), (104, 80), (88, 190), (112, 262, 1), (40, 250), (0, 268), (-60, 246), (-88, 264, 1), (-66, 170), (-92, 70))], .12, 3.2, [([c + (-50, -10), c + (-34, 90), c + (-50, 210)], [.6, 2., .4]), ([c + (0, -16), c + (12, 100), c + (0, 220)], [.6, 2., .4]), ([c + (56, -14), c + (48, 80), c + (66, 200)], [.6, 2., .4]), ([c + (-84, 236), c + (0, 246), c + (100, 236)], [1., 1.8, 1.])], .26, 24); [s.part([tuple(c + (x - 5, y)), tuple(c + (x, y - 6)), tuple(c + (x + 6, y)), tuple(c + (x, y + 5))], .1, 1.2, (), 0, 0) for x, y in ((-10, 300), (16, 340), (4, 392))]
    person(s, 'mughal', at, k, False, ((-60, -650), (110, -690)), ((120, -690), (240, -690)), ('fist', ('open', empty, 0)), (.0, -.1), tilt=8, seed=292)
    person(s, 'mughal', (1080, 1300), k, True, ((-110, -620), (-30, -540)), ((112, -650), (170, -540)), ('fist', 'open'), (.0, .2), lean=-4, tilt=-6, coat=.06, sword=True, head=dict(hat='mughal', beard=None, moustache='down', mouth=-1., tone=.02, face=dict(nose=.4, jaw=-.3, skin=-.3)), seed=293)
    person(s, 'mughal_mail', (180, 1290), .98, False, ((-110, -620), (-20, -540)), ((120, -650), (170, -640)), ('open', ('spear', 420, .02)), (.1, .1), seed=294)
    s.pale = .8; barricade(s, 1230, 1290, 420, .92, 5); s.pale = .62; pl.hut(s, 1420, 1080, 420, 420, 'tiles'); pl.hut(s, 860, 1010, 300, 320, 'thatch', seed=2); pl.hut(s, 330, 1050, 420, 400, 'tiles', seed=3); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([660, 620, 600, 640, 600, 560, 590, 600, 560.]), .10, 90, 8, 30); s.pale = 1.; s.ground(1330, 40, 1600, 12, .36); s.ground(1392, 40, 1600, 8, .3); s.sky(520, .13, 29); s.save(folder, 1404, 1438)


def gogunda_truth_2(folder):
    """Maharana Pratap comes home on foot, leading his horse, and an old woman of the town touches the doorpost for him."""
    s = Scene('gogunda_truth_2', 301); k = 1.08; at = V3(950, 1372); w = lambda p: tuple(at + V3(*p) * k)
    person(s, 'pratap', at, k, False, ((-134, -620), (-150, -500)), ((110, -640), (180, -540)), ('fist', 'open'), (.0, .1), step=.7, tilt=3, seed=302); s.horse((370, 1366), .78, legs='walk', tone=.05, seed=5, reins=w((-150, -470)))
    person(s, 'farmwife', (1330, 1376), .98, True, ((-120, -640), (-176, -740)), ((92, -630), (120, -540)), ('open', 'open'), (.2, .2), tilt=4, coat=.22, skirt=.12, head=dict(age=1), seed=303)
    pl.door(s, 1560, 1340, 110, 760); s.part([(1390, 1340, 1), (1386, 470, 1), (1660, 452, 1), (1660, 1340, 1)], .10, 3.6, [([(1330, 560), (1360, 640), (1350, 700)], [.4, 1.6, .3])], .2, 30); s.pale = .6; barricade(s, 640, 1130, 200, .42, 6); barricade(s, 60, 1140, 240, .46, 7); town(s, 40, 1240, 1080, 180, 6, .08, 9, 2); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([700, 660, 640, 690, 640, 600, 620, 620, 600.]), .10, 90, 9, 30); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); s.sky(560, .13, 30); s.save(folder, 1404, 1438)


def gogunda_truth_3(folder):
    """Akbar rides at the head of his army into the hills, while on a ridge above Maharana Pratap turns his horse into the forest."""
    s = Scene('gogunda_truth_3', 311); horseman(s, 'akbar', (560, 1374), .94, legs='walk', hand='fist', tone=.10, hseed=6, sword=True, belt=True, seed=312)
    s.pale = .8; horseman(s, 'mughal_mail', (150, 1290), .66, hand=(420, 300, .03), tone=.3, hseed=9, shield=True, seed=313); s.pale = .9
    s.pale = .8; horseman(s, 'pratap_helmet', (1240, 560), .36, legs='walk', tone=.05, hseed=5, hand='fist', seed=314); s.pale = .72; pl.mango(s, 1520, 566, 300); pl.teak(s, 1430, 560, 320); pl.mango(s, 1610, 580, 330)
    s.hill([(860, 1392), (950, 980), (1030, 760), (1110, 600), (1230, 556), (1400, 552), (1700, 560)], .15, 3.8, 32, 24, 12); s.pale = .8; s.army(1130, 20, 860, 13, 150, .26, flags=3); s.army(1040, 300, 880, 14, 80, .18, flags=2); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([900, 860, 820, 860, 800, 760, 700, 700, 700.]), .11, 90, 10, 30); s.pale = 1.; s.dust(1120, 1300, .16); s.ground(1386, 40, 1600, 12, .4); [s.grass(gx, 1406, gk, 12) for gx, gk in ((70, 1.), (960, .8), (1200, 1.), (1580, 1.))]; s.sky(500, .13, 31); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Kumbhalgarh, 1578
GR = lambda s, xs, y=1406: [s.grass(gx, y, gk, 12) for gx, gk in xs]
def within(s, m, draw):
    """Draws only inside the mask m: what is seen through a window or a door."""
    keep = s.B.cover.copy(); s.B.cover[:] = np.maximum(keep, (~m).astype(np.float32)); draw(); s.B.cover[:] = np.where(m, s.B.cover, keep)


def shutters(s, x, y, w, h, who=None):
    """A window with both leaves of its shutter open; who: draws the one who looks out. (x, y): the middle of the sill."""
    m = s.P.inside([(x - w, y), (x - w, y - h), (x + w, y - h), (x + w, y)]); who and within(s, m, who)
    for d in (-1, 1): a, b = x + d * w, x + d * w * 1.72; s.part([(a, y, 1), (a, y - h, 1), (b, y - h * 1.06, 1), (b, y + h * .06, 1)], .3, 2.8, [([(a + (b - a) * v, y - h * .97), (a + (b - a) * v, y - h * .03)], 1.3) for v in (.33, .66)] + [([(a, y - h * v), (b, y - h * (v + .03))], 1.8) for v in (.2, .78)], .3, 8)
    within(s, m, lambda: s.wash(m, None, .1, .62, .9, rim=.1)); s.done(m); s.part([(x - w * 1.2, y, 1), (x + w * 1.2, y, 1), (x + w * 1.2, y + h * .07, 1), (x - w * 1.2, y + h * .07, 1)], .14, 2.8, (), .3, 6); s.part([(x - w * 1.14, y - h, 1), (x - w * 1.14, y - h * 1.1, 1), (x + w * 1.14, y - h * 1.1, 1), (x + w * 1.14, y - h, 1)], .2, 2.8, (), .3, 6)


RIDGE = lambda s, ys, tone=.10, depth=80, seed=3, trees=30: s.ridge(np.linspace(0, s.W, len(ys)), np.array(ys, float), tone, depth, seed, trees)


def kumbhalgarh_story_1(folder):
    """Maharana Pratap lays his palm on the old wall of Kumbhalgarh and looks down at the camp fires."""
    s = Scene('kumbhalgarh_story_1', 321); person(s, 'pratap', (560, 1378), 1.18, False, ((-116, -620), (-14, -540)), ((130, -640), (232, -600)), ('fist', 'open'), (.1, -.1), tilt=9, sash=.5, step=.3, seed=322)
    pl.wall(s, (790, 1392), (1660, 1300), 640, 470, tone=.24, top='round', mw=130, seed=6); s.pale = .7; pl.wall(s, (-20, 1200), (330, 1130), 210, 170, tone=.18, mw=44, line=2.4, seed=7)
    s.pale = .6; at = lambda x: 640 + 40 * math.sin(x / 170) - .10 * x; pl.farfort(s, at, 700, 1640, 40, 'round', 7, .26, 1.8, 0, 4); s.pale = .5; s.hill([(640, 900), (760, 640), (980, 560), (1240, 470), (1460, 500), (1720, 440)], .13, 3., 30, 20, 11); RIDGE(s, [760, 730, 740, 700, 640, 600, 560, 560, 540], .12, 120, 4); s.pale = 1.
    s.ground(1392, 40, 1600, 10, .36); GR(s, ((70, 1.), (760, .8))); pl.night(s, .34, 900, (1290, 190, 46), 40, ()); [s.glow(x, y, 26, .7) for x, y in ((90, 960), (190, 930), (300, 970), (400, 940))]; s.save(folder, 1404, 1438)


def kumbhalgarh_story_2(folder):
    """A girl lets a bucket down into the cistern and it hangs in the air; a soldier looks in over her shoulder."""
    s = Scene('kumbhalgarh_story_2', 331); k = .80; at = V3(620, 1080); w = lambda p: tuple(at + V3(*p) * k); top = w((262, -560)); line = lambda: pl.rope(s, [w((236, -640)), top, (top[0] + 6, 900), (top[0] + 2, 1150)], 4.)
    person(s, 'farmwife', at, k, False, ((-40, -600), (110, -600)), ((104, -640), (190, -600)), ('fist', ('fist', line, 4)), (.1, .1), lean=9, tilt=14, coat=.24, skirt=.10, head=dict(face=dict(mature=-1)), seed=332)
    x, y = top[0] + 2, 1150; s.part([(x - 46, y + 40, 1), (x + 46, y + 40, 1), (x + 36, y + 128, 1), (x - 36, y + 128, 1)], .3, 3., [([(x - 42, y + 70), (x, y + 76), (x + 42, y + 70)], 1.6), ([(x - 40, y + 100), (x, y + 106), (x + 38, y + 100)], 1.4)], .3, 16); P = s.P; P.b([(x - 44, y + 42), (x - 26, y + 4), (x, y - 4), (x + 26, y + 4), (x + 44, y + 42)], [2., 3., 2.], dry=.1); P.ink()
    person(s, 'mewar_mail', (380, 1076), .92, False, ((-116, -620), (-20, -560)), ((100, -640), (120, -560)), ('fist', 'open'), (.1, .2), lean=8, tilt=12, sword=True, seed=333)
    # the edge of the cistern, its steps, a little water deep down, pillars around it
    s.part([(-20, 1080, 1), (760, 1080, 1), (764, 1124, 1), (-20, 1124, 1)], .14, 3.4, (), .24, 14); F = pl.Face((-20, 1124), (756, 1124), (756, 1400), (-20, 1400)); pl.stones(s, F, 5, seed=5, keep=.7, lw=1.5); s.part([(-20, 1124, 1), (756, 1124, 1), (756, 1420, 1), (-20, 1420, 1)], .34, 3.4, (), .3, 60)
    s.pale = .85; [pl.pillar(s, px, 330, 1090, 44, 'stone', .16) for px in (1010, 1290, 1560)]; s.part([(900, 270, 1), (1660, 270, 1), (1660, 336, 1), (900, 336, 1)], .16, 3.2, [([(910, 306), (1300, 310), (1650, 306)], 1.6)], .24, 16); s.pale = .6; [pl.pillar(s, px, 420, 1050, 28, 'stone', .22, 2.4) for px in (930, 1150, 1420)]; s.part([(880, 380, 1), (1660, 380, 1), (1660, 424, 1), (880, 424, 1)], .2, 2.4, (), .24, 12); s.pale = 1.
    s.part([(900, 1086, 1), (1660, 1086, 1), (1660, 1124, 1), (900, 1124, 1)], .14, 3., (), .24, 12); s.part([(900, 1124, 1), (1660, 1124, 1), (1660, 1330, 1), (900, 1330, 1)], .4, 3., [([(910, 1180), (1300, 1184), (1650, 1180)], 1.4), ([(910, 1250), (1300, 1254), (1650, 1250)], 1.4)], .3, 40)
    s.pale = .8; pl.water(s, 1380, 1430, 760, 1620, .3, 14, bank=False); s.pale = 1.; s.wash(s.B.cover < .5, np.clip(1 - np.hypot((s.x - 500) / 700, (s.y - 520) / 500), 0, 1), .2, .14, .9, soften=30, wet=1., rim=0.); s.save(folder, 1404, 1438)


def kumbhalgarh_story_3(folder):
    """By night Maharana Pratap goes first down a forest path and gives his hand to an old man behind him."""
    s = Scene('kumbhalgarh_story_3', 341); person(s, 'pratap', (980, 1376), 1.10, False, ((-150, -640), (-262, -650)), ((110, -620), (150, -520)), ('open', 'fist'), (.0, .2), mail=False, coat=.46, skirt=.40, sash=0., belt=False, braids=False, sword=True, step=.8, look_back=True, seed=342)
    person(s, 'farmer', (470, 1306), .98, False, ((-96, -620), (-20, -520)), ((130, -660), (238, -660)), (('fist', lambda: pl.stick(s, (452, 700), (470, 1310), 6, .4), 6), 'open'), (.1, .0), dress='jama', coat=.04, belt=False, braids=False, lean=9, step=.6, tilt=4, head=dict(age=1, beard='full'), seed=343)
    s.pale = .8; person(s, 'farmwife', (190, 1236), .74, False, ((-90, -600), (10, -560)), ((100, -620), (150, -540)), ('open', 'open'), step=.4, seed=344); s.pale = 1.; pl.path(s, [(60, 1240), (420, 1310), (760, 1372), (1300, 1420)], 60, 150)
    pl.teak(s, 1420, 1360, 1330, .9); s.pale = .8; pl.teak(s, 1240, 1240, 1080); pl.mango(s, 1590, 1290, 760); s.pale = .7; pl.teak(s, 330, 1160, 940); pl.teak(s, 80, 1170, 1000); s.pale = .55; pl.wall(s, (560, 720), (1130, 640), 70, 54, tone=.2, mw=18, line=1.6, seed=3); s.hill([(300, 1130), (480, 780), (640, 690), (880, 650), (1130, 620), (1400, 700)], .24, 3., 26, 20, 12); s.pale = 1.
    s.ground(1400, 40, 1600, 10, .36); GR(s, ((90, 1.), (1180, .8), (1580, 1.))); pl.night(s, .44, 1150, (760, 190, 44), 40, ()); [s.glow(x, y, 24, .8) for x, y in ((650, 640), (830, 612), (1020, 590))]; s.save(folder, 1404, 1438)


def kumbhalgarh_truth_1(folder):
    """A great gun lies split on its bed of wood; the gunner, unhurt, holds his ears, and an officer looks into an empty water jar."""
    s = Scene('kumbhalgarh_truth_1', 351); P = s.P; person(s, 'mewar', (330, 1372), 1.02, False, ((-150, -690), (-60, -850)), ((140, -680), (72, -850)), ('open', 'open'), (.2, -.2), dress='dhoti', coat=0., belt=False, step=.4, head=dict(moustache='down', tone=.05), seed=352)
    k = 1.06; at = V3(1290, 1374); w = lambda p: tuple(at + V3(-p[0], p[1]) * k); c = V3(*w((216, -580)))
    jar = lambda: s.part([(*(c + (-46, -92)), 1), (*(c + (46, -92)), 1), tuple(c + (34, -66)), tuple(c + (84, -10)), tuple(c + (62, 52)), tuple(c + (0, 66)), tuple(c + (-62, 52)), tuple(c + (-84, -10)), tuple(c + (-34, -66))], .34, 3.2, [([c + (-40, -82), c + (0, -74), c + (40, -82)], [1., 2.2, 1.]), ([c + (-60, 6), c + (0, 16), c + (62, 4)], [.5, 1.4, .5])], .32, 26)
    person(s, 'mewar_mail', at, k, True, ((-50, -620), (100, -560)), ((130, -650), (196, -540)), ('open', ('open', jar, 0)), (.1, -.1), tilt=16, lean=4, sword=True, seed=353)
    # the gun: bronze, its breech open like a pod
    x, y = 830, 1240; s.part([(x - 250, y - 96, 1), (x - 120, y - 116), (x - 60, y - 150, 1), (x - 20, y - 96), (x + 30, y - 128, 1), (x + 80, y - 92), (x + 300, y - 86, 1), (x + 300, y - 104, 1), (x + 332, y - 104, 1), (x + 332, y - 8, 1), (x + 300, y - 8, 1), (x + 300, y - 24, 1), (x + 90, y - 20), (x + 30, y - 40, 1), (x - 10, y - 10), (x - 60, y - 34, 1), (x - 110, y - 4), (x - 250, y - 4, 1), (x - 290, y - 50)], .5, 4., [([(x - 250, y - 90), (x - 236, y - 50), (x - 250, y - 10)], 2.4), ([(x - 60, y - 140), (x - 30, y - 90), (x - 4, y - 66), (x - 40, y - 40)], [1., 5., 3., 1.]), ([(x + 30, y - 120), (x + 14, y - 80), (x + 40, y - 46)], [1., 4., 1.]), ([(x + 180, y - 88), (x + 188, y - 56), (x + 180, y - 22)], 2.), ([(x + 206, y - 88), (x + 214, y - 56), (x + 206, y - 22)], 2.), ([(x + 316, y - 90), (x + 322, y - 56), (x + 316, y - 20)], 4.)], .34, 26)
    s.part([(x - 300, y - 8, 1), (x + 270, y - 26, 1), (x + 284, y + 62, 1), (x - 300, y + 62, 1)], .24, 3.4, [([(x - 290, y + 18), (x, y + 10), (x + 276, y + 6)], [.6, 1.8, .6]), ([(x - 290, y + 42), (x, y + 38), (x + 280, y + 34)], [.6, 1.6, .6])], .28, 16); [s.part([(x + d - 34, y + 62, 1), (x + d + 34, y + 62, 1), (x + d + 34, y + 120, 1), (x + d - 34, y + 120, 1)], .4, 3., (), .3, 14) for d in (-210, 180)]
    s.pale = .8; pl.wall(s, (-20, 1290), (1660, 1290), 330, 330, tone=.18, mw=88, line=2.8, seed=8); pl.smoke_(s, (800, 1040), 520, 3, .24); s.pale = .5; RIDGE(s, [740, 700, 660, 690, 640, 620, 650, 640, 620], .12, 120, 5); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); s.sky(560, .13, 51); s.save(folder, 1404, 1438)


def bed(s, x, y, w, h=120, tone=.30):
    """A bed of the country: turned legs, net of rope, a folded sheet, a round cushion; nobody has slept in it."""
    pl.bolster(s, x + w * .42, y - h - 4, w * .10, 90, .06); s.part([(x - w * .47, y - h - 26, 1), (x + w * .33, y - h - 30, 1), (x + w * .34, y - h, 1), (x - w * .47, y - h, 1)], .03, 2.8, [([(x - w * .45, y - h - 14), (x, y - h - 18), (x + w * .32, y - h - 16)], [.5, 1.5, .5])], .2, 8, pattern=(40, .8)); s.part([(x - w * .5, y - h, 1), (x + w * .5, y - h, 1), (x + w * .5, y - h + 26, 1), (x - w * .5, y - h + 26, 1)], tone, 3., (), .3, 8)
    [s.part([(x + d - 14, y - h - 40 * 0 + 26, 1), (x + d + 14, y - h + 26, 1), (x + d + 8, y - h * .5), (x + d + 17, y - h * .25), (x + d + 8, y, 1), (x + d - 8, y, 1), (x + d - 17, y - h * .25), (x + d - 8, y - h * .5)], tone + .1, 2.6, (), .3, 7) for d in (-w * .46, w * .46)]


def kumbhalgarh_truth_2(folder):
    """Shahbaz Khan stands in an empty room with one lamp still burning and touches a bed that nobody has slept in."""
    s = Scene('kumbhalgarh_truth_2', 361); person(s, 'shahbaz', (560, 1366), 1.18, False, ((-120, -620), (-70, -500)), ((150, -580), (246, -440)), ('fist', 'open'), (.2, .1), lean=12, tilt=12, step=.3, seed=362)
    bed(s, 1130, 1360, 760, 230); pl.lamp(s, 170, 1366, 520); s.pale = .8
    m = pl.window(s, 1130, 800, 190, 440, 'point'); within(s, m, lambda: (RIDGE(s, [590, 560, 540, 580, 540, 510, 540, 520, 540], .34, 180, 6, 40), pl.night(s, .34, 800, (1200, 440, 26), 16, ()))); s.done(m); s.pale = 1.; pl.boards(s, 1378); s.wash(s.B.cover < .5, np.clip(np.hypot((s.x - 170) / 900, (s.y - 800) / 800), 0, 1) * (s.y < 1364), .2, .40, .9, soften=20, wet=1., rim=0.); s.glow(170, 830, 240, .42); s.save(folder, 1404, 1438)


def kumbhalgarh_truth_3(folder):
    """Shahbaz Khan's riders search a forest path, while behind a rock three men of Mewar hold their breath."""
    s = Scene('kumbhalgarh_truth_3', 371); s.rock([(560, 1430), (590, 1250), (640, 1010), (720, 900), (840, 860), (900, 930), (930, 1100), (980, 1290), (1010, 1430)], .24, 4., 8, 50)
    for i, (x, y, q, wh) in enumerate(((500, 1376, 1.02, 'mewar_mail'), (290, 1376, 1.0, 'mewar'), (90, 1376, .98, 'mewar'))): person(s, wh, (x, y), q, False, ((-104, -360), (20, -330)), ((120, -390), (180, -330)), ('fist', 'open'), (.1, .2), pose='kneel', tilt=2, shield=i == 1, head=dict(moustache=('down', 'up', 'thin')[i], tone=.05 + .07 * i), seed=372 + i)
    s.pale = .8; horseman(s, 'mughal_mail', (1290, 1190), .60, legs='walk', hand=(380, 330, .03), tone=.26, hseed=9, look_back=True, seed=376); horseman(s, 'mughal', (1560, 1130), .52, legs='walk', hand='fist', tone=.14, hseed=7, seed=377); pl.path(s, [(1660, 1140), (1300, 1200), (1080, 1300), (1120, 1420)], 60, 170)
    pl.teak(s, 1130, 1130, 1010); pl.teak(s, 1440, 1060, 900); s.pale = .7; pl.teak(s, 180, 1180, 1040); pl.mango(s, 470, 1150, 640); s.pale = .5; [RIDGE(s, [y + d for d in (0, -30, 10, -20, 20, -40, 0, -20, 10)], .09, 60, 20 + i) for i, y in enumerate((880, 790, 700))]; s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); GR(s, ((60, 1.), (1080, .9), (1590, 1.))); s.sky(520, .13, 52); s.save(folder, 1404, 1438)


def kumbhalgarh_truth_4(folder):
    """Bhamashah kneels and opens a chest of coins before Maharana Pratap, who sits on a stone and hides his eyes with one hand."""
    s = Scene('kumbhalgarh_truth_4', 381); person(s, 'pratap', (1150, 1270), 1.20, True, ((-104, -230), (10, -170)), ((168, -340), (66, -452)), ('open', 'open'), (.1, .3), pose='sit', tilt=14, lean=4, sword=False, seed=382)
    s.rock([(870, 1430), (880, 1300), (960, 1268), (1150, 1262), (1370, 1270), (1440, 1310), (1450, 1430)], .22, 3.8, 7, 40)
    person(s, 'bhamashah', (330, 1372), 1.10, False, ((-90, -390), (40, -330)), ((140, -400), (228, -330)), ('open', 'open'), (.1, .1), pose='kneel', tilt=6, seed=383)
    for i in range(46): x, y = 716 + s.g.normal() * 52, 1216 - max(0, 24 - abs(s.g.normal() * 14)); s.part([(x + 11 * math.cos(a), y + 6 * math.sin(a)) for a in np.linspace(0, 6.28, 8)[:-1]], .10, 1.4, (), .25, 3, .5 if i % 4 == 0 else 0)
    pl.chest(s, 716, 1384, 250, 160, True); pl.fire(s, (1545, 1392), .8)
    # the mouth of the cave
    P = s.P; g = s.g; e = sp([(30, 1390), (60, 1000), (150, 640), (330, 330), (620, 160), (960, 130), (1270, 250), (1480, 520), (1580, 860), (1610, 1390)], 200) + g.normal(size=(200, 2)) * 4; hole = P.inside(e); s.B.stroke(e * s.u, np.interp(np.linspace(0, 1, 200), (0, .5, 1), (5., 9., 6.)), .93, dry=.45); s.pale = .5; RIDGE(s, [900, 860, 800, 830, 780, 740, 760, 800, 820], .14, 160, 9, 40); s.pale = 1.; s.wash(~hole & (s.B.cover < .5), None, .1, .56, .7, rim=.1, soften=8, wet=.6); [P.b([(x, y), (x + g.uniform(-20, 20), y + g.uniform(40, 110))], g.uniform(2, 6), tone=.6, dry=.8, n=10) for x, y in zip(g.uniform(20, 1620, 60), g.uniform(20, 1200, 60)) if not hole[min(hole.shape[0] - 1, int(y * s.u)), min(hole.shape[1] - 1, int(x * s.u))]]; s.B.cover[:] = np.maximum(s.B.cover, ~hole); s.ground(1392, 60, 1580, 12, .4); s.sky(760, .12, 53); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- the last hunt, 1584
def lasthunt_story_1(folder):
    """Jagannath Kachhwaha listens to a guide who points in one direction while a second guide points in another."""
    s = Scene('lasthunt_story_1', 391); person(s, 'farmer', (330, 1376), 1.0, True, ((-104, -620), (-10, -540)), ((190, -720), (300, -770)), ('open', 'point'), (.1, .0), look_back=True, step=.4, head=dict(moustache='up', tone=.12, face=dict(mature=-.6)), seed=392)
    person(s, 'jagannath', (800, 1378), 1.10, False, ((-124, -610), (-20, -540)), ((104, -620), (110, -500)), ('fist', 'open'), (.1, .2), step=.3, seed=393)
    person(s, 'farmer', (1230, 1376), .98, False, ((-130, -620), (-160, -500)), ((180, -720), (290, -790)), ('open', 'point'), (.0, .0), look_back=True, step=.4, coat=0., head=dict(moustache='down', age=1), seed=394)
    s.pale = .8; s.army(1080, 20, 420, 6, 110, .26, flags=1); s.army(1040, 600, 1000, 8, 80, .22, flags=1); s.army(1090, 1200, 1640, 6, 110, .26, flags=1); s.pale = .5; s.skyline('haldighati_2', 850, 3., .11, depth=90, seed=12, trees=40); s.pale = 1.; s.dust(1000, 1150, .16); s.ground(1386, 40, 1600, 12, .4); GR(s, ((70, 1.), (560, .8), (1010, .8), (1590, 1.))); s.sky(620, .13, 54); s.save(folder, 1404, 1438)


def lasthunt_story_2(folder):
    """Maharana Pratap throws earth on a camp fire; a woman already lifts her sack and a child its cooking pot."""
    s = Scene('lasthunt_story_2', 401); k = 1.12; at = V3(420, 1372); w = lambda p: tuple(at + V3(*p) * k)
    def earth():
        c = V3(*w((250, -470))); [s.P.b([c + (s.g.uniform(-10, 40) + 60 * u, 30 + 330 * u), c + (s.g.uniform(-10, 40) + 64 * u, 50 + 330 * u)], s.g.uniform(1.4, 4.5), tone=.8, dry=.5, n=6) for u in s.g.uniform(0, 1, 60)]; s.P.ink()
    person(s, 'pratap', at, k, False, ((-90, -600), (50, -540)), ((130, -600), (218, -520)), ('open', ('open', earth, 0)), (.1, .4), lean=9, tilt=14, step=.6, sword=True, seed=402); pl.fire(s, (770, 1394), .62); pl.smoke_(s, (770, 1330), 560, 4, .2)
    def sack_(): x, y = 1160, 800; pl.sack(s, x + 90, y + 150, 210, 230, .12, 8)
    person(s, 'farmwife', (1080, 1376), 1.04, False, ((-40, -600), (84, -530)), ((130, -640), (180, -520)), (('open', sack_, 0), 'open'), (.2, .2), lean=-4, step=.5, coat=.26, skirt=.12, seed=404)
    c = (1478, 1040); s.part([(c[0] - 50, c[1] - 66, 1), (c[0] + 50, c[1] - 66, 1), (c[0] + 44, c[1] - 48), (c[0] + 72, c[1]), (c[0] + 44, c[1] + 50), (c[0], c[1] + 58), (c[0] - 44, c[1] + 50), (c[0] - 72, c[1]), (c[0] - 44, c[1] - 48)], .5, 3., [([(c[0] - 46, c[1] - 56), (c[0], c[1] - 50), (c[0] + 46, c[1] - 56)], 1.8)], .3, 20)
    s.man((1420, 1378), .64, False, 'stand', 0, ((-30, -600), (60, -480)), ((110, -620), (140, -480)), ('open', 'open'), (.1, .1), dress='dhoti', skirt=.06, plain=True, big=.215, step=.6, jewel=False, head=dict(hat='child', moustache=None), seed=405)
    # tents that come down
    s.pale = .7; pl.belltent(s, 180, 1130, 190, 300); q = [(820, 1140, 1), (860, 1000), (960, 940), (1040, 860, 1), (1060, 960), (1160, 1020), (1240, 1060), (1300, 1140, 1)]; s.part(q, .06, 3., [([(1040, 868), (1000, 980), (900, 1120)], [.6, 2., .4]), ([(1044, 868), (1080, 1000), (1200, 1120)], [.6, 2., .4]), ([(960, 950), (1000, 1040), (1060, 1130)], [.4, 1.8, .4])], .26, 26); pl.stick(s, (1034, 850), (1090, 1140), 6, .4); s.pale = .6; pl.forest(s, 1050, 20, 1620, 220, seed=5); s.pale = .5; RIDGE(s, [800, 760, 720, 770, 720, 690, 720, 700, 680], .11, 120, 7); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); GR(s, ((70, 1.), (880, .7), (1590, 1.))); s.sky(620, .13, 55); s.save(folder, 1404, 1438)


def lasthunt_story_3(folder):
    """Soldiers of Jagannath stand round a cold fire place, and one holds up a single wooden spoon."""
    s = Scene('lasthunt_story_3', 411); k = 1.06; at = V3(520, 1366); w = lambda p: V3(*at) + V3(*p) * k; c = w((262, -790))
    def spoon(): s.part([tuple(c + p) for p in ((-22, -92), (0, -126), (24, -92), (14, -54), (-12, -54))], .3, 2.6, [([c + (-8, -100), c + (4, -84), c + (4, -66)], [.4, 1.4, .3])], .3, 8); pl.stick(s, tuple(c + (0, -60)), tuple(c + (-8, 90)), 5.5, .36, 2.2)
    person(s, 'mughal', at, k, False, ((-112, -620), (-20, -540)), ((150, -650), (228, -770)), ('fist', ('fist', spoon, 5)), (.1, -.1), tilt=-5, step=.3, sword=True, seed=412); person(s, 'mughal_mail', (1190, 1366), 1.04, True, ((-110, -620), (-30, -540)), ((120, -640), (190, -560)), ('fist', 'open'), (.1, .3), tilt=-4, shield=True, seed=413)
    person(s, 'mughal', (190, 1340), .94, False, ((-110, -620), (-20, -540)), ((130, -640), (170, -640)), ('open', ('spear', 420, .02)), (.1, .1), coat=.08, head=dict(beard=None, tone=.02), seed=414); person(s, 'mughal', (1470, 1330), .92, True, ((-110, -620), (-20, -540)), ((100, -620), (90, -500)), ('fist', 'open'), (.1, .2), coat=.30, head=dict(moustache='up', beard='full'), seed=415)
    [s.part([(850 + 44 * i - 24, 1400, 1), (850 + 44 * i - 20, 1376), (850 + 44 * i, 1366), (850 + 44 * i + 20, 1378), (850 + 44 * i + 24, 1400, 1)], .3, 2.6, (), .3, 8) for i in (-3, 3, -2, 2)]; [pl.stick(s, (800 + 24 * i, 1398), (826 + 24 * i, 1374 + 6 * (i % 2)), 6, .8) for i in range(4)]; s.wash(s.B.cover < .5, np.clip(1 - np.hypot((s.x - 850) / 150, (s.y - 1400) / 30), 0, 1), .2, .4, .9, soften=8, wet=1., rim=0.)
    s.pale = .7; pl.forest(s, 1080, 20, 1620, 330, seed=8, tone=.42); s.pale = .5; RIDGE(s, [760, 700, 660, 710, 660, 620, 660, 640, 620], .11, 120, 8); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); s.sky(560, .13, 56); s.save(folder, 1404, 1438)


def lasthunt_truth_1(folder):
    """Jagannath Kachhwaha looks from his horse into a wood that gives no answer."""
    s = Scene('lasthunt_truth_1', 421); horseman(s, 'jagannath', (500, 1374), 1.0, legs='stand', hand='fist', tone=.30, hseed=9, seed=422); pl.teak(s, 1180, 1360, 1300, .9); pl.teak(s, 1500, 1390, 1360, .95); s.pale = .8; pl.teak(s, 1340, 1240, 1080); pl.mango(s, 1080, 1230, 620); s.pale = .7; pl.teak(s, 1590, 1190, 960); pl.teak(s, 1240, 1160, 860); pl.forest(s, 1140, 940, 1640, 360, tone=.6, seed=9); s.pale = .7; horseman(s, 'mewar_mail', (120, 1210), .52, hand=(380, 330, .03), tone=.16, hseed=7, seed=423)
    s.pale = .5; RIDGE(s, [780, 730, 700, 740, 690, 660, 640, 640, 620], .14, 160, 9); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); GR(s, ((70, 1.), (900, .9), (1330, 1.))); s.sky(700, .26, 57); s.pale = .6; pl.rain(s, 150, .24, 60, 1000, .4); s.pale = 1.; s.save(folder, 1404, 1438)


def lasthunt_truth_2(folder):
    """Maharana Pratap and a dozen men come out of a side valley, just when the tail of the army has gone by."""
    s = Scene('lasthunt_truth_2', 431); horseman(s, 'pratap_helmet', (640, 1376), .92, legs='walk', hand='fist', tone=.05, hseed=5, seed=432); s.pale = .92
    for i, (x, y, q, h) in enumerate(((330, 1276, .66, 8), (110, 1220, .54, 7), (560, 1180, .46, 6))): horseman(s, 'mewar_mail' if i % 2 else 'mewar', (x, y), q, legs='walk', hand=(420, 330, .03 + .02 * i), shield=i == 0, tone=.10 + .10 * i, hseed=h, seed=433 + i)
    s.pale = .8; s.army(1130, 60, 480, 6, 96, .3, flags=0); s.hill([(-60, 1300), (-40, 700), (120, 560), (300, 660), (440, 900), (520, 1110)], .16, 3.8, 28, 22, 14); s.pale = .7; s.army(1010, 1180, 1660, 9, 84, .24, flags=4); s.pale = .62; s.hill([(1080, 1000), (1200, 780), (1350, 660), (1520, 620), (1720, 560)], .13, 3.2, 28, 22, 15); s.pale = .8; pl.path(s, [(1640, 1010), (1300, 1030), (1000, 1130), (760, 1400)], 30, 260); s.pale = 1.; s.dust(960, 1080, .24); s.pale = .5; RIDGE(s, [800, 780, 760, 800, 770, 740, 740, 720, 700], .10, 80, 10); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); GR(s, ((70, 1.), (1130, .9), (1580, 1.))); s.sky(520, .13, 58); s.save(folder, 1404, 1438)


def lasthunt_truth_3(folder):
    """People of Udaipur open their shutters, and Maharana Pratap rides slowly down the street with his helmet off."""
    s = Scene('lasthunt_truth_3', 441); horseman(s, 'pratap', (640, 1376), .98, legs='walk', hand='open', near=((-112, -620), (-6, -560)), tone=.05, hseed=5, seed=442)
    # houses on the right with open shutters, people in the windows; an old woman at a door on the left
    shutters(s, 1210, 640, 84, 250, lambda: person(s, 'farmwife', (1230, 960), .52, True, ((-100, -640), (10, -690)), ((120, -700), (200, -760)), ('open', 'open'), coat=.2, tilt=8, seed=443)); shutters(s, 1510, 640, 84, 250, lambda: person(s, 'farmer', (1520, 940), .52, True, ((-104, -620), (0, -600)), ((120, -700), (210, -790)), ('open', 'open'), dress='jama', coat=.05, tilt=8, head=dict(age=1), seed=444))
    person(s, 'farmer', (1420, 1360), .86, True, ((-104, -620), (0, -560)), ((130, -680), (200, -720)), ('open', 'open'), step=.4, tilt=-6, seed=445); person(s, 'farmwife', (1260, 1340), .82, True, ((-84, -600), (0, -560)), ((100, -640), (140, -560)), ('open', 'open'), tilt=-4, seed=446)
    s.part([(1060, 1350, 1), (1056, 300, 1), (1100, 296, 1), (1100, 268, 1), (1660, 250, 1), (1660, 1350, 1)], .09, 3.8, [([(1060, 760), (1360, 766), (1650, 762)], [.6, 2., .6]), ([(1090, 312), (1380, 306), (1650, 300)], [.6, 2., .6]), ([(1100, 420), (1130, 470), (1120, 540)], [.4, 1.4, .3])], .22, 40)
    s.pale = .6; town(s, 30, 420, 1010, 150, 3, .10, 12, 2); town(s, 700, 1050, 960, 100, 4, .09, 13, 2); s.pale = .8; pl.water(s, 860, 940, 380, 760, .2, 16, bank=False); s.pale = .5; RIDGE(s, [780, 750, 730, 760, 740, 700, 690, 700, 690], .11, 90, 11); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); s.sky(560, .13, 59)
    s.save(folder, 1404, 1438)


def lasthunt_truth_4(folder):
    """At Chavand Nasiruddin the painter kneels with his brush over a sheet, and Maharana Pratap bends down to look."""
    s = Scene('lasthunt_truth_4', 451); k = 1.10; at = V3(1080, 1360); w = lambda p: tuple(at + V3(-p[0], p[1]) * k)
    person(s, 'mughal', at, k, True, ((-90, -350), (10, -240)), ((130, -390), (206, -230)), ('open', ('fist', lambda: (pl.stick(s, w((226, -300)), w((250, -130)), 3.6, .5, 1.8), s.part([w((246, -140)), w((254, -140)), w((256, -112)), w((252, -96))], .8, 1.2, (), 0, 0)), 4)), (.0, .5), pose='kneel', tilt=16, lean=10, coat=.12, skirt=.04, belt=False, pattern=(44, .8), head=dict(hat='wound', moustache='down', beard='short', tone=.04), seed=452)
    person(s, 'pratap', (430, 1362), 1.14, False, ((-90, -600), (40, -520)), ((120, -610), (190, -470)), ('open', 'open'), (.1, .2), lean=17, tilt=16, step=.3, mail=False, braids=False, belt=False, sword=False, coat=.02, skirt=.02, sash=.5, seed=453)
    # the low board with the sheet: hills, a horse's back, nothing finished; shells with colour
    s.part([(700, 1226, 1), (900, 1214, 1), (918, 1258, 1), (690, 1272, 1)], .0, 2.4, [([(740, 1252), (766, 1234), (800, 1246), (840, 1226), (880, 1244)], [.6, 1.6, .4]), ([(750, 1262), (820, 1258), (890, 1252)], [.4, 1.2, .3])], .1, 6); s.part([(670, 1270, 1), (934, 1256, 1), (940, 1284, 1), (668, 1298, 1)], .4, 3., (), .3, 8); [s.part([(x - 12, 1286, 1), (x + 14, 1286, 1), (x + 10, 1366, 1), (x - 8, 1366, 1)], .44, 2.6, (), .3, 6) for x in (700, 908)]; [s.part([(x - 22, 1378), (x, 1370), (x + 22, 1378), (x + 12, 1392), (x - 12, 1392)], .1, 2., [([(x - 14, 1380), (x, 1384), (x + 14, 1380)], [1., 3., 1.])], .3, 5, sf) for x, sf in ((740, .5), (800, 0), (860, 0))]
    s.pale = .8; pl.mango(s, 1500, 1180, 700); [pl.bush(s, x, 1180, 190, 110) for x in (130, 760, 1180)]; [s.part([(x + r_ * math.cos(a), y + r_ * math.sin(a)) for a in np.linspace(0, 6.28, 7)[:-1]], .0, 1.2, (), .2, 2, .4) for x, y, r_ in ((90, 1110, 9), (170, 1090, 8), (720, 1096, 9), (800, 1112, 8), (1150, 1100, 9), (1230, 1112, 8))]; s.part([(-20, 1180, 1), (-20, 990, 1), (1660, 984, 1), (1660, 1180, 1)], .10, 3., [([(-10, 1012), (800, 1008), (1650, 1006)], 1.6)], .2, 20); s.pale = .5; RIDGE(s, [800, 760, 720, 760, 720, 680, 700, 690, 680], .11, 90, 12); s.pale = 1.; s.ground(1386, 40, 1600, 12, .36); s.sky(600, .12, 60); s.save(folder, 1404, 1438)


def lasthunt_truth_5(folder):
    """Amar Singh, now grey, stands before Prince Khurram; both have laid a hand on the heart."""
    s = Scene('lasthunt_truth_5', 461); person(s, 'amar', (520, 1376), 1.14, False, ((-124, -610), (24, -680)), ((104, -640), (124, -520)), ('open', 'open'), (-.1, .2), mail=False, coat=.03, skirt=.02, braids=False, tilt=4, head=dict(age=1, beard='short', moustache='down', face=dict(nose=.5, hook=.4, brow=.2, chin=.3, jaw=-.3, mature=.8, skin=-.3)), seed=462)
    person(s, 'akbar', (1090, 1376), 1.10, True, ((-124, -610), (24, -680)), ((104, -640), (124, -520)), ('open', 'open'), (-.1, .2), sword=True, beads=True, belt=True, tilt=4, coat=.14, skirt=.06, head=dict(beard='short', saffron=0., tone=.04, face=dict(nose=.3, hook=.2, brow=.3, chin=.2, jaw=-.4, mature=-.4, skin=-.5)), seed=463)
    s.pale = .8; [person(s, 'mewar', (x, y), q, False, ((-110, -620), (-10, -540)), ((104, -630), (130, -510)), ('open', 'open'), (.1, .2), coat=.08 * i, head=dict(moustache=('down', 'up', 'thin')[i], tone=.06 * i), seed=464 + i) for i, (x, y, q) in enumerate(((250, 1250, .72), (110, 1230, .70), (370, 1200, .64)))]; [person(s, 'mughal', (x, y), q, True, ((-110, -620), (-10, -540)), ((104, -630), (130, -510)), ('open', 'open'), (.1, .2), coat=.10 + .1 * i, head=dict(beard=('short', None, 'full')[i], tone=.08 * i), seed=468 + i) for i, (x, y, q) in enumerate(((1370, 1250, .72), (1520, 1230, .70), (1250, 1200, .64)))]
    s.pale = .8; pl.awning(s, 1330, 1240, 330, 760, saffron=.3); s.pale = .5; RIDGE(s, [800, 760, 720, 760, 720, 700, 720, 710, 700], .11, 100, 13); s.pale = 1.; pl.carpet(s, 330, 1290, 1340, 1404); s.ground(1392, 40, 1600, 8, .3); s.sky(560, .12, 61); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Mohi, 1577 to 1578
def stool(s, x, y, w, h):
    """A folding seat of a camp: two pairs of slanting legs, a cloth on top."""
    s.part([(x - w * .5, y - h, 1), (x + w * .5, y - h, 1), (x + w * .5, y - h + 24, 1), (x, y - h + 36), (x - w * .5, y - h + 24, 1)], .2, 3., (), .3, 8, deco=lambda: band(s.P, [(x - w * .46, y - h + 12), (x + w * .46, y - h + 12)], 7, 14, m='leaf')); [pl.stick(s, (x + d * w * .44, y - h + 20), (x + d * w * .30, y), 8, .4) for d in (-1, 1)]


def mohi_story_1(folder):
    """Akbar sits on a folding seat in camp and rolls up a map; a rider before him opens his empty hands."""
    s = Scene('mohi_story_1', 471); k = 1.16; at = V3(480, 1240); w = lambda p: V3(*at) + V3(*p) * k; a, b_ = w((86, -236)), w((262, -262))
    def roll(): d = kit.unit(b_ - a); n = V3(-d[1], d[0]); s.part([tuple(b_ + d * 10 - n * 20) + (1,), tuple(b_ + d * 22) , tuple(b_ + d * 10 + n * 20) + (1,), tuple(a - d * 40 + n * 20) + (1,), tuple(a - d * 52), tuple(a - d * 40 - n * 20) + (1,)], .02, 2.8, [([b_ + d * 6 - n * 12, b_ + d * 14, b_ + d * 6 + n * 12], [.8, 1.6, .8])], .24, 9); s.part([tuple(a + n * 18 + d * 20) + (1,), tuple(b_ + n * 18 - d * 30) + (1,), tuple(b_ + n * 130 - d * 26) + (1,), tuple(a + n * 132 + d * 24) + (1,)], .03, 2.6, [([a + n * 60 + d * 30, a + n * 40 + d * 70, a + n * 70 + d * 110], [.5, 1.6, .4]), ([a + n * 96 + d * 40, a + n * 80 + d * 90, a + n * 100 + d * 130], [.5, 1.4, .4])], .16, 8)
    person(s, 'akbar', at, k, False, ((-100, -240), (56, -200)), ((130, -260), (214, -226)), ('open', ('open', roll, 0)), (-.1, -.2), pose='sit', tilt=6, seed=472); stool(s, 490, 1376, 400, 142)
    k = 1.06; person(s, 'mughal', (1170, 1376), k, True, ((-110, -620), (-20, -500)), ((130, -620), (220, -540)), ('open', 'open'), (.3, .1), lean=5, tilt=6, step=.4, sword=True, head=dict(beard=None, moustache='thin', face=dict(mature=-.7)), seed=473)
    s.pale = .8; s.horse((1500, 1270), .46, True, legs='stand', tone=.2, seed=7); s.pale = .7; pl.pavilion(s, 250, 1160, 330, 520, inside=.72); pl.belltent(s, 820, 1110, 140, 230); q = [(960, 1120, 1), (1000, 1020), (1090, 960), (1140, 890, 1), (1170, 1000), (1240, 1050), (1300, 1120, 1)]; s.part(q, .06, 2.8, [([(1140, 900), (1100, 1000), (1040, 1110)], [.6, 2., .4]), ([(1144, 900), (1180, 1020), (1240, 1100)], [.6, 2., .4])], .26, 22); s.army(1090, 1330, 1640, 7, 74, .22, flags=1); s.pale = .5; RIDGE(s, [820, 800, 790, 810, 800, 780, 790, 780, 780], .09, 60, 14); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); GR(s, ((70, 1.), (860, .8), (1590, 1.))); s.sky(520, .13, 62); s.save(folder, 1404, 1438)


def mohi_story_2(folder):
    """Mujahid Beg stands on the plain and watches the last column march away; a few of his riders look at each other."""
    s = Scene('mohi_story_2', 481); person(s, 'mujahid', (520, 1378), 1.14, False, ((-124, -610), (-20, -540)), ((104, -640), (130, -510)), ('fist', 'open'), (.1, .2), step=.3, seed=482); s.pale = .95
    horseman(s, 'mughal', (1040, 1330), .60, True, legs='stand', hand='fist', look_back=True, tone=.12, hseed=6, seed=483); horseman(s, 'mughal_mail', (1390, 1346), .62, True, legs='stand', hand=(400, 330, .02), tone=.34, hseed=9, seed=484); s.pale = .85; horseman(s, 'mughal', (170, 1270), .52, False, legs='stand', hand='fist', tone=.2, hseed=7, head=dict(beard=None), seed=485)
    s.pale = .8; s.army(1000, 780, 1600, 26, 50, .24, flags=5); s.pale = .8; pl.path(s, [(1500, 1010), (1200, 1060), (900, 1160), (760, 1400)], 20, 190); s.pale = .6; pl.babul(s, 1500, 1080, 220); s.pale = .45; RIDGE(s, [930, 920, 926, 916, 910, 890, 880, 890, 880], .09, 50, 15); s.pale = 1.; s.dust(930, 1020, .34); s.ground(1390, 40, 1600, 12, .4); GR(s, ((70, 1.), (770, .8), (1590, 1.))); s.sky(700, .13, 63); s.save(folder, 1404, 1438)


def mohi_story_3(folder):
    """Maharana Pratap lies on a hill edge beside Amar Singh and counts workers who carry stones for a wall."""
    s = Scene('mohi_story_3', 491); s.rock([(-20, 1430), (-20, 1190), (120, 1160), (330, 1172), (560, 1150), (800, 1176), (900, 1240), (960, 1330), (1000, 1430)], .22, 4., 9, 50)
    person(s, 'pratap', (600, 1440), 1.06, False, ((-60, -340), (70, -270)), ((130, -420), (226, -470)), ('open', 'point'), (.0, .0), pose='kneel', lean=16, tilt=2, seed=492); person(s, 'amar', (270, 1440), 1.0, False, ((-40, -340), (90, -290)), ((120, -350), (170, -290)), ('open', 'open'), (.0, .0), pose='kneel', lean=16, tilt=2, head=dict(moustache=None, face=dict(nose=.5, hook=.4, brow=.2, chin=.3, jaw=-.7, mature=-1, skin=-.4)), seed=493)
    s.pale = .72
    for i, (x, y, q) in enumerate(((1120, 1250, .24), (1230, 1210, .22), (1350, 1240, .23), (1010, 1190, .20), (1480, 1270, .24))): fl = i % 2 == 1; sg = -1 if fl else 1; pl.basket(s, x + 14 * sg, y - 1010 * q, 44, 26); person(s, 'farmer', (x, y), q, fl, ((-90, -880), (-10, -990)), ((100, -880), (70, -990)), ('open', 'open'), step=.8, seed=494 + i)
    pl.wall(s, (1080, 1130), (1420, 1110), 110, 104, tone=.18, mw=30, line=2., seed=9, slits=False); pl.heap(s, 1500, 1130, 130, 70, 10); pl.heap(s, 1010, 1130, 90, 44, 7); pl.camp(s, 1040, 1130, 1600, 5, 50, seed=5); s.pale = .45; RIDGE(s, [900, 890, 896, 886, 880, 870, 876, 866, 870], .08, 40, 16); s.pale = 1.; s.ground(1330, 1020, 1600, 8, .34); GR(s, ((1080, .9), (1560, 1.))); GR(s, ((60, .9), (800, .8)), 1186); s.sky(620, .13, 64); s.save(folder, 1404, 1438)


def mohi_truth_1(folder):
    """Riders of Akbar set up their tents, and one hammers in the first peg at Mohi."""
    s = Scene('mohi_truth_1', 501); k = 1.12; at = V3(560, 1372); w = lambda p: tuple(at + V3(*p) * k)
    def mallet(): c = V3(*w((192, -470))); pl.stick(s, tuple(c + (-46, 70)), tuple(c + (30, -50)), 7, .34); s.part([tuple(c + p) for p in ((-4, -64), (22, -100), (84, -56), (56, -18))], .4, 3., [([c + (16, -74), c + (70, -36)], 1.6)], .3, 10)
    pl.stick(s, (770, 1396), (796, 1276), 9, .4); pl.rope(s, [(792, 1300), (980, 1080), (1130, 900)], 3.4)
    person(s, 'mughal', at, k, False, ((-104, -360), (-10, -250)), ((130, -430), (180, -500)), ('open', ('fist', mallet, 6)), (.1, .1), pose='kneel', tilt=10, lean=5, seed=502)
    person(s, 'mughal', (1390, 1366), .98, True, ((-110, -640), (20, -720)), ((130, -660), (190, -780)), ('fist', 'fist'), (-.1, .0), lean=-6, step=.8, coat=.08, head=dict(beard=None, tone=.02), seed=503); pl.stick(s, (1190, 560), (1170, 1360), 9, .36); q = [(1180, 580, 1), (1250, 640), (1330, 700), (1440, 900), (1600, 1120), (1660, 1300, 1), (1400, 1330), (1180, 1310, 1), (1010, 1290, 1), (1080, 1000), (1140, 760)]; s.part(q, .05, 3.6, [([(1184, 600), (1240, 860), (1300, 1280)], [.8, 2.4, .4]), ([(1176, 610), (1130, 900), (1080, 1260)], [.8, 2.4, .4]), ([(1200, 620), (1340, 860), (1480, 1220)], [.6, 2.2, .4])], .24, 40)
    s.pale = .75; s.horse((230, 1190), .46, legs='stand', tone=.24, seed=8); s.horse((90, 1170), .42, True, legs='stand', tone=.1, seed=7); pl.belltent(s, 660, 1090, 130, 210); pl.belltent(s, 880, 1070, 110, 180); s.pale = .45; RIDGE(s, [930, 924, 930, 920, 916, 910, 914, 906, 910], .08, 36, 17); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); GR(s, ((70, 1.), (900, .8), (1590, 1.))); s.sky(700, .13, 65); s.save(folder, 1404, 1438)


def mohi_truth_2(folder):
    """Men of Mewar come out of the dark with shields raised, and Mujahid Beg reaches for his helmet at the door of his tent."""
    s = Scene('mohi_truth_2', 511); k = 1.10; at = V3(1130, 1376); w = lambda p: tuple(at + V3(-p[0], p[1]) * k); c = w((236, -470)); helmet(s, (c[0], c[1] + 34), .92); pl.stick(s, (c[0], c[1] + 60), (c[0], 1376), 8, .4)
    person(s, 'mujahid', at, k, True, ((-110, -610), (-20, -540)), ((130, -640), (206, -540)), ('fist', 'open'), (.1, .1), lean=4, step=.6, head=dict(hat='wound'), seed=512)
    for i, (x, y, q, wh) in enumerate(((400, 1372, .98, 'mewar_mail'), (170, 1330, .88, 'mewar'), (600, 1230, .66, 'mewar'), (60, 1220, .62, 'mewar_mail'))): s.pale = 1. if i < 2 else .8; a = V3(x, y); s.shield(tuple(a + V3(190, -700) * q), 150 * q, 1.); person(s, wh, (x, y), q, False, ((-120, -600), (-40, -500)), ((120, -660), (190, -700)), ('fist', 'fist'), (.1, .1), lean=9, step=.9, sword=False, seed=513 + i)
    s.pale = 1.; pl.pavilion(s, 1330, 1340, 330, 900); s.pale = .6; pl.camp(s, 1080, 420, 1000, 6, 110, seed=6); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); GR(s, ((70, 1.), (720, .8))); pl.night(s, .42, 1140, (330, 200, 46), 44, ((1130, 1000, 300),)); s.save(folder, 1404, 1438)


def mohi_truth_3(folder):
    """Shahbaz Khan gets on his horse and takes his staff from a servant; his face says that he will stay as long as it takes."""
    s = Scene('mohi_truth_3', 521); k = .98; x, y = 560, 1374; staff = (946, 700)
    s.man((1130, 1376), .98, True, 'stand', 4, ((-60, -640), (80, -640)), ((120, -660), (166, -640)), (('fist', lambda: pl.stick(s, (1010, 590), (1024, 1140), 7, .36), 6), 'open'), (.0, -.1), dress='jama', coat=.05, skirt=.03, step=.4, tilt=-10, jewel=False, head=dict(hat='mughal', moustache='thin', tone=.05), seed=523)
    horseman(s, 'shahbaz', (x, y), k, legs='stand', near=((-108, -622), (0, -650)), far=((150, -650), (270, -660)), hand='reins', tone=.16, hseed=6, sword=True, belt=True, seed=522)
    s.pale = .6; pl.gate(s, 1330, 1160, 620, 'mughal', open=1., tone=.16); s.pale = .8; s.army(1150, 20, 400, 5, 130, .26, flags=2); s.army(1130, 1500, 1660, 3, 120, .26); s.pale = .45; RIDGE(s, [860, 840, 850, 830, 820, 810, 820, 800, 810], .10, 70, 18); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); GR(s, ((70, 1.), (900, .8), (1590, 1.))); s.sky(560, .13, 66); s.save(folder, 1404, 1438)


def mohi_truth_4(folder):
    """Farmers of Mewar push the first stone out of a newly built wall and look happy at the open road."""
    s = Scene('mohi_truth_4', 531); person(s, 'farmer', (430, 1376), 1.06, False, ((60, -640), (196, -600)), ((150, -700), (236, -700)), ('open', 'open'), (-.2, -.1), lean=13, step=1.1, head=dict(mouth=-1.), seed=532); person(s, 'farmwife', (170, 1370), 1.0, False, ((-90, -610), (-10, -550)), ((130, -690), (180, -800)), ('open', 'open'), (.1, .0), tilt=-4, coat=.26, head=dict(mouth=-1.), seed=533)
    s.part([(700, 720, 1), (870, 700, 1), (930, 800, 1), (900, 830, 1), (724, 838, 1)], .2, 3.8, [([(760, 740), (770, 780), (766, 820)], [.4, 1.6, .3])], .3, 30); pl.wall(s, (680, 1390), (1190, 1360), 540, 500, tone=.16, top='round', mw=86, line=3.4, seed=10, moss=False, slits=False); pl.heap(s, 1010, 1404, 260, 90, 10)
    person(s, 'farmer', (1420, 1370), .92, True, ((-104, -620), (0, -540)), ((130, -700), (180, -820)), ('open', 'open'), step=.4, look_back=True, head=dict(mouth=-1., age=1, moustache='down'), seed=534)
    s.pale = .8; pl.path(s, [(1330, 960), (1290, 1020), (1360, 1130), (1240, 1400)], 12, 150); s.pale = .6; s.army(960, 1240, 1480, 14, 28, .22, flags=2, spears=False); s.pale = .5; RIDGE(s, [890, 870, 880, 860, 850, 860, 850, 830, 840], .10, 60, 19); s.pale = .7; pl.babul(s, 1560, 1080, 260); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); GR(s, ((60, 1.), (1590, 1.))); s.sky(600, .13, 67); s.save(folder, 1404, 1438)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
