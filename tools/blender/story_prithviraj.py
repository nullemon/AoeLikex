#!/usr/bin/env python3
"""Story drawings of Prithviraj Chauhan: Gudapura, Mahoba, the first and the second battle of Tarain.

    OVER=1.5 python3 tools/blender/story_prithviraj.py <folder> <names…>

No likeness of Prithviraj Chauhan is known: he keeps one guessed face through all his ages. Dress after carvings of the 12th century (hair tied up, cotton cloths, mail), Ghor after pictures of about 1314."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3
from story_drawings import RIDGE, WHO, within, horseman, helmet, town
from story_ancient import one, held, bow, clad, onelephant, topknot, highcap, turban, shawl, breastband, longsword, leaf, trunk_, halls, river
from story_early import astride, gujarathall, oillamp, bun, furcap, sheathed
from story_akbar import GR, foot_, end, bundle


# ---------------------------------------------------------------- people
def tiedback(s, H, tone, saffron, lw, b, f):
    """Long hair combed back and tied behind the neck: Prithviraj Chauhan as a boy."""
    F = [([(800, 500), (700, 400), (560, 420), (470, 560), (470, 700)], [.5, 2.4, 2.4, 1.6, .5]), ([(840, 480), (740, 360), (600, 350), (480, 470)], [.5, 2.2, 2., .5]), ([(760, 540), (640, 500), (560, 580), (520, 720)], [.5, 2.2, 1.8, .5]), ([(860, 440), (780, 330), (660, 300)], [.5, 1.8, .4])]
    s.part([(480, 760, 1), (440, 800), (420, 900), (440, 1010), (430, 1110, 1), (490, 1040), (520, 940), (540, 820), (560, 770, 1)], .55, 2.2 * lw, [([(500, 780), (460, 900), (450, 1060)], [.5, 2., .4]), ([(530, 790), (500, 920), (464, 1050)], [.5, 1.8, .4])], .24, 14, 0, H); s.part([(470, 730, 1), (560, 740, 1), (556, 786, 1), (470, 776, 1)], 0, 1.8 * lw, (), .2, 8, saffron, H)
    s.part([(560, 770), (476, 740), (440, 620), (450, 470), (540, 340), (690, 280), (820, 320), (882, 420), (880, 486, 1), (820, 500), (730, 520), (650, 580), (612, 680, 1), (600, 760)], .55, 2.8 * lw, F, .24, 30, 0, H)


PF = dict(nose=.35, hook=.35, brow=.45, chin=.5, jaw=.3, lip=.1, eye=.4, skin=.1)
WHO.update(
    prithvi11=dict(dress='kilt', coat=.05, skirt=.04, plain=True, sash=.5, big=.225, head=dict(hat=topknot, moustache=None, saffron=.5, face=dict(PF, mature=-1, jaw=-.2, eye=1.))),
    prithvi14=dict(dress='kilt', coat=.22, mail=True, skirt=.03, sash=.5, belt=True, sword=longsword, big=.180, head=dict(hat=tiedback, moustache=None, saffron=.5, face=dict(PF, mature=-1, jaw=-.1, eye=.8))),
    prithvi14_plain=dict(dress='kilt', coat=.05, skirt=.03, plain=True, sash=.5, big=.180, head=dict(hat=tiedback, moustache=None, saffron=.5, face=dict(PF, mature=-1, jaw=-.1, eye=.8))),
    prithvi16=dict(dress='kilt', coat=.22, mail=True, skirt=.03, sash=.5, belt=True, sword=longsword, quiver=True, head=dict(hat='wound', moustache='thin', saffron=.5, tone=0., face=dict(PF, mature=-.8))),
    prithvi=dict(dress='kilt', coat=.22, mail=True, skirt=.03, sash=.5, belt=True, sword=longsword, head=dict(hat=turban(1.), moustache='up', saffron=.5, tone=0., face=dict(PF, jaw=.6, mature=.0))),
    prithvi_bare=dict(dress='kilt', coat=.22, mail=True, skirt=.03, sash=.5, belt=False, head=dict(hat=tiedback, moustache='up', saffron=0., face=dict(PF, jaw=.6, mature=.1))),
    karpuradevi=dict(dress='sari', coat=.02, skirt=.02, jewel=False, head=dict(hat='veil', moustache=None, tone=0., face=dict(nose=.3, hook=.2, chin=.3, mature=.1))),
    kadambavasa=dict(dress='dhoti_long', skirt=.05, over=shawl(.12), jewel=False, head=dict(hat=turban(0, False), moustache='down', beard='short', age=1, tone=.02, face=dict(nose=.4, hook=.4, brow=.5, mature=.9, skin=.1))),
    bhuvana=dict(dress='kilt', coat=.26, mail=True, skirt=.10, belt=True, sash=.0, head=dict(hat='wound', moustache='up', tone=.20, face=dict(nose=.0, hook=.1, brow=.8, chin=.7, jaw=1.6, thick=1., mature=.5, skin=.5))),
    skanda=dict(dress='kilt', coat=.12, studs=True, skirt=.06, belt=True, sash=.0, head=dict(hat=turban(0, False), moustache='thin', tone=.04, face=dict(nose=.8, hook=.5, brow=.2, chin=.0, jaw=-.9, mature=.0, skin=.3))),
    nagarjuna=dict(dress='dhoti_long', skirt=.06, pattern=(48, .8), over=shawl(.18), beads=True, sword=longsword, head=dict(hat=bun(), moustache='thin', saffron=0., face=dict(nose=.5, hook=.3, brow=.6, chin=.5, jaw=-.1, mature=-.9, skin=-.1))),
    nagarjuna_plain=dict(dress='dhoti', skirt=.06, head=dict(hat=topknot, moustache='thin', face=dict(nose=.5, hook=.3, brow=.6, chin=.5, jaw=-.1, mature=-.9, skin=-.1))),
    courtpoet=dict(dress='dhoti_long', skirt=.02, jewel=False, over=shawl(.04), head=dict(hat=topknot, moustache=None, beard='short', face=dict(nose=.7, hook=.2, chin=.0, jaw=-1., mature=.5, skin=.1))),
    paramardi=dict(dress='dhoti_long', skirt=.05, pattern=(42, .9), beads=True, over=shawl(.05), head=dict(hat=highcap, moustache='thin', tone=.10, saffron=0., face=dict(nose=-.2, hook=-.4, brow=-.4, chin=-.2, jaw=.9, mature=-.6, skin=-.1))),
    chauhan=dict(dress='dhoti', skirt=.05, jewel=False, over=breastband(), shield=True, belt=False, head=dict(hat=topknot, moustache='down', face=dict(skin=.5))), chauhan2=dict(dress='kilt', coat=.10, studs=True, skirt=.05, belt=True, sash=.0, head=dict(hat='wound', moustache='up', tone=.10, face=dict(skin=.4))),
    alha=dict(dress='kilt', coat=.16, studs=True, skirt=.05, belt=True, sash=.0, head=dict(hat=turban(1.), moustache='up', tone=.18, face=dict(nose=.2, hook=.3, brow=.6, chin=.7, jaw=1.2, thick=.8, mature=.3, skin=.4))),
    udal=dict(dress='kilt', coat=.04, studs=True, skirt=.03, belt=True, sash=.5, head=dict(hat=turban(1.), moustache='thin', saffron=.5, tone=.0, mouth=1., face=dict(nose=.2, hook=.3, brow=-.1, chin=.6, jaw=.5, mature=-.8, skin=.3))),
    peasant=dict(dress='dhoti', skirt=.05, jewel=False, head=dict(hat=turban(0, False), moustache='down', tone=.03, face=dict(skin=.7))), peasantwife=dict(dress='sari', coat=.24, skirt=.08, jewel=False, head=dict(hat='veil', moustache=None, tone=.08)), peasantwife2=dict(dress='sari', coat=.12, skirt=.03, pattern=(48, .8), jewel=False, head=dict(hat='veil', moustache=None, tone=.18)),
    lad=dict(dress='dhoti', skirt=.06, jewel=False, big=.225, head=dict(hat='child', moustache=None)), bard=dict(dress='dhoti_long', skirt=.03, jewel=False, over=shawl(.05), head=dict(hat=turban(1.05), moustache='down', beard='short', age=1, tone=.03, face=dict(nose=.3, mature=1., skin=.6))),
    northking=dict(dress='dhoti_long', skirt=.10, beads=True, over=shawl(.14), sword=longsword, head=dict(hat=highcap, moustache='down', beard='short', tone=.16, face=dict(nose=.4, hook=.5, brow=.6, chin=.2, jaw=.4, mature=.6, skin=.2))),
    govindrai=dict(dress='kilt', coat=.24, mail=True, skirt=.05, belt=True, sash=.0, head=dict(hat=turban(1.), moustache='up', tone=.08, face=dict(nose=.1, hook=.2, brow=.7, chin=.8, jaw=1.4, thick=.9, mature=.6, skin=.3))),
    ghoryouth=dict(coat=.10, skirt=.08, plain=True, boots=True, braids=False, head=dict(hat=furcap, moustache=None, tone=.10, face=dict(mature=-1, jaw=-.4, skin=-.6))),
    aibak=dict(coat=.20, skirt=.12, pattern=(48, .9), boots=True, belt=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', beard='short', tone=.05, face=dict(nose=.1, hook=.0, brow=.4, chin=.3, jaw=.6, mature=.1, skin=-.4))))
FOLD = dict(near=((-110, -600), (56, -610)), far=((112, -600), (-30, -640)), hands=('open', 'open'), turns=(.1, .1))
def cousin(s, *a, **k): return one(s, *a, **{**FOLD, **k})


def mounted(s, who, at, k, flip=False, near=((-108, -622), (0, -620)), far=((112, -634), (194, -600)), hands=('open', 'reins'), turns=(.0, .2), legs='walk', tone=.12, hseed=6, reins=True, rear=0., **z):
    """A rider with his own arms. hands may ask for things at the hand: use saddle(at, k, flip)."""
    x, y = at; sg = -1 if flip else 1; q = {**WHO[who], **z}; q['head'] = {**WHO[who].get('head', {}), **z.get('head', {})}; q = clad(s, q); q['sword'] = bool(q.get('sword')) and not callable(q.get('sword')); a = V3(x + 18 * k * sg, y - 576 * k)
    s.rider(s.at(x - 460 * k * sg, y - 960 * k, k, 0, flip), k, flip, z.get('lean', 0.), near=near, far=far, hands=hands, turns=turns, **{n: v for n, v in q.items() if n != 'lean'}); s.horse((x, y), k, flip, legs=legs, tone=tone, seed=hseed, reins=tuple(a + V3(220 * sg, -98) * .755 * k) if reins else None)
def saddle(at, k, flip=False):
    """Points of a rider in the picture: w(x, y) in his own measure."""
    sg = -1 if flip else 1; a = V3(at[0] + 18 * k * sg, at[1] - 576 * k); return lambda x, y: tuple(a + V3(x * sg, y + 505) * .755 * k)
def shortbow(s, c, h, d=1, k=1.):
    """The short bow of a rider, drawn: the string back to the hand e. d: the side to which it shoots."""
    q = sp([(c[0] - d * h * .24, c[1] - h * .5), (c[0] - d * h * .10, c[1] - h * .47), (c[0] - d * h * .0, c[1] - h * .26), (c[0] - d * h * .03, c[1]), (c[0], c[1] + h * .26), (c[0] - d * h * .10, c[1] + h * .47), (c[0] - d * h * .24, c[1] + h * .5)], 60); s.P.b(q[::6], np.array([1., 3., 5., 6., 5.6, 6., 5., 4.4, 3., 1.]) * 1.3 * k ** .5, dry=.05); s.P.ink()
def shaftarrow(s, a, b_, k=1.): pl.stick(s, a, b_, 2.6 * k, .6, 1.4)
def backbow(s, at, k, flip=False, who='ghormail', **z):
    """A mounted archer of Ghor who turns in the saddle and shoots backwards."""
    w = saddle(at, k, flip); m = .755 * k; d = 1 if flip else -1; b_, e = (-250, -720), (6, -742)
    def gear(): shaftarrow(s, w(20, -740), w(-330, -716), m); [s.P.f([w(-196, -720 + v), w(10, -742)], 1.3) for v in (-150, 150)]; s.P.ink(); shortbow(s, w(-262, -720), 320 * m, d, m)
    mounted(s, who, at, k, flip, near=((-136, -700), b_), far=((100, -700), e), hands=(('fist', gear, 0), 'fist'), turns=(.0, .0), look_back=True, quiver=False, **z)
def dhol(s, c, r, tilt=.0): H = s.at(*c, r / 100, tilt); s.part([(120, -84, 1), (150, 0), (120, 84, 1), (96, 0)], .03, 2.6, (), .1, 5, 0, H); s.part([(-120, -76, 1), (0, -112), (120, -84, 1), (98, 0), (120, 84, 1), (0, 112), (-120, 76, 1), (-138, 0)], .26, 3., [([(-116, -70 + 34 * i), (0, -88 + 40 * i), (108, -76 + 36 * i)], [.6, 1.6, .6]) for i in range(5)] + [([(-60, -98), (-46, 0), (-60, 98)], [1., 2.2, 1.]), ([(56, -98), (66, 0), (56, 98)], [1., 2.2, 1.])], .3, 24, 0, H)
def hillfort(s, x0, x1, y, h, gate=None, n=4, tone=.22, seed=4):
    """A fort of the 12th century: walls of rubble, round towers with rounded merlons, a plain gate with a lintel."""
    if gate: w = h * .22; [s.part(pl.box(gate + d * w * .38 - w * .36, y - h * .6, gate + d * w * .38 + w * .36, y), .5, 2.6, [([(gate + d * w * .38 - w * .3, y - h * v), (gate + d * w * .38 + w * .3, y - h * v)], 1.6) for v in (.12, .3, .48)], .3, 10) for d in (-1, 1)]; s.part([(gate - w * 1.6, y, 1), (gate - w * 1.6, y - h * 1.02, 1), (gate + w * 1.6, y - h * 1.02, 1), (gate + w * 1.6, y, 1), (gate + w * .76, y, 1), (gate + w * .76, y - h * .6, 1), (gate - w * .76, y - h * .6, 1), (gate - w * .76, y, 1)], tone, 3.2, [([(gate - w * 1.5, y - h * .70), (gate + w * 1.5, y - h * .70)], 1.8), ([(gate - w * 1.5, y - h * .62), (gate + w * 1.5, y - h * .62)], 1.4)], .28, 20)
    for i, x in enumerate(np.linspace(x0, x1, n)):
        if not gate or abs(x - gate) > h * .5: pl.bastion(s, x, y, h * 1.05, h * .30, None, tone, line=3., seed=seed + i)
    for a, b_ in (((x0 - 60, gate - h * .32), (gate + h * .32, x1 + 60)) if gate else ((x0 - 60, x1 + 60),)): pl.wall(s, (a, y), (b_, y), h * .76, h * .76, 7, tone * .8, 'round', h * .14, 2.8, seed)


# ---------------------------------------------------------------- Gudapura
def gudapura_story_1(folder):
    """A boy king sits on a seat too big for him while his mother and an old minister speak above his head."""
    s = Scene('gudapura_story_1', 2501); one(s, 'karpuradevi', (340, 1384), 1.02, False, ((-60, -620), (90, -640)), ((112, -640), (190, -690)), ('open', 'open'), (-.1, -.2), tilt=2, seed=2502); one(s, 'kadambavasa', (1280, 1384), 1.06, True, ((-104, -620), (-50, -500)), ((116, -640), (200, -680)), ('open', 'open'), (.1, -.1), tilt=2, sword=longsword, seed=2503)
    one(s, 'prithvi11', (800, 1090), .62, False, ((-104, -250), (-60, -170)), ((104, -250), (120, -170)), ('open', 'open'), (.1, .1), pose='sit', tilt=-6, seed=2504); pl.seat(s, 800, 1330, 250, 250); s.pale = .6; gujarathall(s, (80, 560, 1060, 1560)); s.pale = 1.; GR(s, 1396); end(s, folder)
def gudapura_story_2(folder):
    """On the wall of the fort Nagarjuna leans on the stones, crosses his arms and smiles down."""
    s = Scene('gudapura_story_2', 2511); within(s, s.y < 1030, lambda: cousin(s, 'nagarjuna', (560, 1540), 1.22, False, lean=8, tilt=14, head=dict(mouth=1.), sword=False, seed=2512))
    pl.wall(s, (-20, 1440), (980, 1440), 400, 400, 6, .22, 'round', 100, 3.8, 4); s.pale = .8; pl.path(s, [(1200, 1130), (1240, 1220), (1160, 1320), (1300, 1430)], 60, 190); s.pale = .7; hillfort(s, 1120, 1700, 1130, 330, gate=1240, n=3); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([900, 880, 860, 880, 840, 800, 780, 790, 760.]), .09, 80, 6, 26); s.pale = 1.; end(s, folder, 420, 41)
def gudapura_story_3(folder):
    """Three commanders stand in a row with folded arms, and every eye is on the boy before them, not on the fort."""
    s = Scene('gudapura_story_3', 2521); one(s, 'prithvi14', (380, 1384), .84, False, ((-104, -620), (-66, -500)), ((104, -630), (140, -510)), ('open', 'open'), (.1, .1), tilt=-4, seed=2522)
    for i, (x, w, k, z) in enumerate(((800, 'kadambavasa', 1.0, {}), (1130, 'bhuvana', 1.10, {}), (1440, 'skanda', 1.02, {}))): s.pale = 1. - .04 * i; cousin(s, w, (x, 1380), k, True, tilt=8, seed=2523 + i, **z)
    s.pale = .6; hillfort(s, 60, 620, 800, 150, n=4); s.hill([(-60, 1100), (-20, 860), (100, 800), (420, 790), (660, 810), (780, 920), (900, 1100)], .14, 3.4, 34, 20, 7); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([960, 940, 920, 930, 900, 860, 840, 850, 830.]), .09, 80, 6, 26); s.pale = 1.; GR(s, 1392); end(s, folder, 420, 42)
def gudapura_story_4(folder):
    """Prithviraj Chauhan walks first towards the fort; behind him the commanders take up their weapons after all."""
    s = Scene('gudapura_story_4', 2531); one(s, 'prithvi14', (1050, 1386), .98, False, ((-116, -620), (-120, -490)), ((112, -630), (160, -520)), ('open', 'open'), (.1, .1), step=1., lean=3, seed=2532)
    s.pale = .94; one(s, 'skanda', (620, 1370), .96, False, ((-116, -620), (-130, -700)), ((104, -630), (140, -510)), (('spear', 330, .03), 'open'), (.1, .1), step=.6, seed=2533); at = (290, 1376); k = .96; a, c = (at[0] - 40 * k, at[1] - 560 * k), (at[0] + 330 * k, at[1] - 440 * k); one(s, 'kadambavasa', at, k, False, ((-100, -620), (-10, -556)), ((116, -640), (196, -500)), (('open', lambda: sheathed(s, a, c, 1.3), 0), 'open'), (.1, .2), tilt=14, seed=2534)
    s.pale = .6; hillfort(s, 1180, 1640, 720, 170, gate=1400, n=3); s.hill([(860, 1080), (960, 880), (1100, 740), (1300, 712), (1720, 710), (1720, 1080)], .14, 3.4, 34, 20, 7); s.pale = .8; pl.path(s, [(1390, 740), (1330, 860), (1430, 980), (1330, 1100), (1240, 1420)], 20, 260); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([960, 940, 920, 930, 900, 860, 840, 850, 830.]), .09, 80, 6, 26); s.pale = 1.; GR(s, 1396); end(s, folder)
def gudapura_truth_1(folder):
    """By night Nagarjuna lets himself down from the wall by a rope and looks back up once."""
    s = Scene('gudapura_truth_1', 2541); at = (900, 1290); k = .80; r = 990; one(s, 'nagarjuna_plain', at, k, False, ((-20, -720), (104, -800)), ((130, -760), (114, -930)), ('fist', 'fist'), (-.1, -.1), lean=-6, tilt=-26, feet=((40, -60), (110, -10)), seed=2542); x = at[0] + 116 * k; pl.rope(s, [(x + 6, 380), (x + 2, 700), (x - 2, 1000), (x - 20, 1200), (x + 10, 1410)], 6)
    pl.wall(s, (760, 1440), (1680, 1440), 1090, 1040, 15, .34, 'round', 100, 4., 4); s.pale = .7; s.hill([(-60, 1440), (-40, 1200), (160, 1120), (400, 1160), (640, 1260), (800, 1440)], .3, 3.4, 30, 26, 7); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([960, 940, 920, 950, 980, 990, 980, 990, 980.]), .2, 80, 6, 26); s.pale = 1.; s.night(.46, 1160, (330, 330, 44), 60, ()); end(s, folder)
def gudapura_truth_2(folder):
    """A poet reads to the young king, who looks away as if the words were too loud."""
    s = Scene('gudapura_truth_2', 2551); k = 1.10; at = (440, 1376); leaf(s, (at[0] + 96 * k, at[1] - 214 * k), -.12, 1.5); one(s, 'courtpoet', at, k, False, ((-104, -250), (90, -200)), ((130, -300), (210, -390)), ('open', 'open'), (.0, -.3), pose='sit', tilt=4, head=dict(mouth=1.), seed=2552)
    one(s, 'prithvi14_plain', (1160, 1180), .96, True, ((-104, -250), (0, -190)), ((112, -260), (170, -170)), ('open', 'open'), (.1, .1), pose='sit', look_back=True, tilt=2, seed=2553); pl.seat(s, 1160, 1330, 230, 150); s.pale = .6; gujarathall(s, (90, 700, 1560)); s.pale = 1.; GR(s, 1396); end(s, folder)
def gudapura_truth_3(folder):
    """Prithviraj Chauhan holds out his hand, and Bhuvanaikamalla, much larger, bends down and takes it."""
    s = Scene('gudapura_truth_3', 2561); one(s, 'prithvi14', (520, 1384), .94, False, ((-104, -620), (-66, -500)), ((124, -630), (262, -580)), ('open', 'open'), (.1, .0), tilt=-6, seed=2562); one(s, 'bhuvana', (1040, 1384), 1.24, True, ((-40, -560), (110, -450)), ((130, -560), (218, -440)), ('open', 'open'), (.0, .0), lean=18, tilt=6, seed=2563)
    s.pale = .8; one(s, 'kadambavasa', (1390, 1290), .72, True, seed=2564); one(s, 'skanda', (1550, 1280), .70, True, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), seed=2565); s.pale = .55; hillfort(s, 60, 660, 1010, 220, gate=330, n=4); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([900, 880, 860, 880, 840, 800, 780, 790, 760.]), .09, 80, 6, 26); s.pale = 1.; GR(s, 1392); foot_(s, (60, 760, 1590)); end(s, folder)
def gudapura_truth_4(folder):
    """Prithviraj Chauhan sits alone on the step of the won fort with his helmet beside him, and does not look glad."""
    s = Scene('gudapura_truth_4', 2571); helmet(s, (870, 1216), 1.0); one(s, 'prithvi14', (600, 1250), 1.08, False, ((-60, -250), (90, -190)), ((112, -250), (170, -180)), ('open', 'open'), (.1, .1), pose='sit', tilt=16, head=dict(mouth=-1.), sword=False, seed=2572)
    [s.part([(180 - 40 * i, y, 1), (1180 + 50 * i, y, 1), (1186 + 50 * i, y + 70, 1), (176 - 40 * i, y + 70, 1)], .14 + .03 * i, 3.4, [([(300 + 280 * j, y + 6), (306 + 280 * j, y + 64)], [.6, 1.6, .4]) for j in range(3)], .24, 14) for i, y in enumerate((1250, 1320))]
    s.pale = .8; pl.path(s, [(1090, 1040), (1120, 1100), (1080, 1180), (1120, 1250)], 60, 160); m = (s.x > 930) & (s.x < 1240) & (s.y > 520) & (s.y < 1250); within(s, m, lambda: s.ridge(np.linspace(0, s.W, 5), np.array([960, 940, 950, 930, 940.]), .09, 60, 6, 26)); s.pale = 1.; s.part([(870, 1250, 1), (870, 440, 1), (1300, 440, 1), (1300, 1250, 1), (1240, 1250, 1), (1240, 520, 1), (930, 520, 1), (930, 1250, 1)], .3, 3.8, [([(880, 480), (1290, 480)], 1.8)], .3, 16)
    k0 = s.B.cover.copy(); s.B.cover[:] = np.maximum(s.B.cover, m.astype(np.float32)); pl.wall(s, (-20, 1250), (1660, 1250), 980, 980, 13, .18, 'round', 96, 3.6, 4); s.B.cover[:] = np.where(m, k0, s.B.cover); GR(s, 1400); end(s, folder)


# ---------------------------------------------------------------- Mahoba
def lake(s, y0, y1, seed=5):
    """The lake of Mahoba with its low hills."""
    pl.water(s, y0, y1, 20, 1620, .16, 44); s.pale *= .8; s.ridge(np.linspace(0, s.W, 9), y0 + np.array([-70, -110, -90, -150, -120, -80, -130, -100, -70.]), .12, 60, seed, 26)
def mahoba_story_1(folder):
    """Paramardi sits by a window over a lake and hears a messenger who points to the north-west."""
    s = Scene('mahoba_story_1', 2601); one(s, 'chauhan2', (420, 1384), 1.0, False, ((-150, -690), (-270, -740)), ((108, -620), (60, -520)), ('point', 'open'), (.0, .1), lean=4, tilt=2, head=dict(tone=.04, moustache='thin', mouth=1.), belt=False, coat=.04, seed=2602); one(s, 'paramardi', (1130, 1186), 1.02, True, ((-104, -250), (0, -190)), ((112, -260), (180, -200)), ('open', 'open'), (.1, .1), pose='sit', tilt=2, seed=2603); pl.seat(s, 1130, 1336, 240, 150, back=False); pl.bolster(s, 1330, 1186, 90, 80)
    x0, x1, y0, y1 = 640, 1000, 480, 900; m = (s.x > x0) & (s.x < x1) & (s.y > y0) & (s.y < y1); s.pale = .65; within(s, m, lambda: lake(s, 790, 900)); s.pale = .8; s.part([(x0 - 40, y1 + 40, 1), (x0 - 40, y0 - 40, 1), (x1 + 40, y0 - 40, 1), (x1 + 40, y1 + 40, 1), (x1, y1, 1), (x1, y0, 1), (x0, y0, 1), (x0, y1, 1), (x1, y1, 1), (x1 + 40, y1 + 40, 1)], .18, 3.4, (), .26, 10); s.pale = .6; halls(s, (90, 1560)); s.pale = 1.; GR(s, 1396); end(s, folder)
def mahoba_story_2(folder):
    """Prithviraj Chauhan is in the saddle and tells his men with one hand: quickly."""
    s = Scene('mahoba_story_2', 2611); mounted(s, 'prithvi16', (620, 1380), 1.06, False, near=((-130, -700), (-190, -830)), hands=('open', 'reins'), turns=(-.2, .2), legs='walk', tone=.08, hseed=6, look_back=True, head=dict(mouth=1.), seed=2612)
    s.pale = .85; [mounted(s, w, (x, y), k, False, legs='walk', tone=t, hseed=7 + i, seed=2613 + i) for i, (x, y, k, w, t) in enumerate(((1260, 1250, .52, 'chauhan2', .2), (1480, 1200, .42, 'chauhan', .1)))]; s.pale = .55; s.army(1130, 1100, 1660, 10, 110, .24, flags=2, foot=0.); s.pale = .5; pl.camp(s, 1090, 30, 480, 5, 80, seed=5, smoke=0); RIDGE(s, [930, 920, 930, 910, 920, 905, 915, 900, 910], .08, 60, 9); s.pale = 1.; s.dust(1130, 1260, .16); GR(s, 1394); foot_(s, (60, 1000, 1590)); end(s, folder, 420, 43)
def mahoba_story_3(folder):
    """Alha and Udal stand shoulder to shoulder on the road before Mahoba, shields ready."""
    s = Scene('mahoba_story_3', 2621); k = 1.12; s.shield((640 + 120 * k, 1384 - 560 * k), 150 * k, k, .8); one(s, 'alha', (640, 1384), k, False, ((-104, -620), (-60, -500)), ((112, -620), (120, -560)), ('open', 'fist'), (.1, .1), sword=longsword, seed=2622)
    s.shield((990 + 120 * 1.04, 1376 - 560 * 1.04), 140, 1.04, .8); one(s, 'udal', (990, 1376), 1.04, False, ((-116, -620), (-150, -740)), ((112, -620), (120, -560)), (('spear', 330, .02), 'fist'), (.1, .1), seed=2623); s.pale = .6; lake(s, 1000, 1110); pl.path(s, [(1300, 1110), (1260, 1180), (1000, 1290), (820, 1430)], 60, 420); s.pale = 1.; GR(s, 1392); foot_(s, (60, 300, 1590)); end(s, folder, 420, 44)
def mahoba_story_4(folder):
    """Hungry soldiers stand at a fork of the road, and an old village woman watches them from her door with a full pot in her arms."""
    s = Scene('mahoba_story_4', 2631); k = 1.02; at = (1230, 1384); c = (at[0] - 130 * k, at[1] - 530 * k); one(s, 'peasantwife', at, k, True, ((-80, -600), (120, -520)), ((120, -620), (170, -560)), (('open', lambda: pl.pot(s, c[0], c[1] + 40, 74, .3), 0), 'open'), (.0, .0), head=dict(age=1), seed=2632)
    for i, (x, y, kk, w, z) in enumerate(((385, 1376, .88, 'chauhan', dict(tilt=6)), (610, 1350, .80, 'chauhan2', dict(tilt=12)), (170, 1340, .74, 'chauhan2', dict(tilt=14)))): s.pale = 1. - .06 * i; one(s, w, (x, y), kk, False, ((-124, -620), (-150, -740)) if i != 1 else ((-60, -600), (60, -520)), ((104, -630), (140, -510)) if i != 1 else ((112, -620), (50, -500)), (('spear', 300, .0), 'open') if i != 1 else ('open', 'open'), (.2, .1), seed=2633 + i, **z)
    s.pale = .95; pl.door(s, 1430, 1350, 110, 700); pl.hut(s, 1500, 1350, 760, 1000, 'thatch', things=False); s.pale = .7; pl.path(s, [(820, 1000), (760, 1090), (850, 1210), (700, 1430)], 24, 300); pl.path(s, [(420, 1010), (560, 1080), (760, 1180), (860, 1260)], 20, 70); s.pale = .6; pl.forest(s, 1010, 30, 560, 200, seed=5); s.hill([(560, 1010), (700, 820), (860, 740), (1020, 820), (1180, 1010)], .14, 3.4, 26, 14, 7); s.pale = 1.; GR(s, 1396); end(s, folder)
def mahoba_truth_1(folder):
    """A farmer's family stands with folded bundles before a field with the harvest trodden flat."""
    s = Scene('mahoba_truth_1', 2641); k = .98; bundle(s, 1130 - 4, 1384 - 922 * .92, 84); one(s, 'peasantwife2', (1130, 1384), .92, True, ((-176, -750), (-100, -905)), ((112, -620), (150, -500)), ('open', 'open'), (-.2, .1), seed=2642); one(s, 'peasant', (830, 1384), k, True, ((-104, -620), (-60, -500)), ((112, -620), (140, -500)), ('open', 'open'), tilt=8, seed=2643); bundle(s, 660, 1390, 74); one(s, 'lad', (1370, 1388), .60, True, ((-104, -640), (-60, -520)), ((112, -640), (180, -640)), ('open', 'open'), tilt=6, seed=2644)
    s.pale = .8; g = np.random.default_rng(4)
    for _ in range(190): x, y = g.uniform(20, 1000), g.uniform(1010, 1330); l = (y - 900) * g.uniform(.10, .26); a = g.uniform(-.24, .24); s.P.b([(x, y), (x + l * .6, y - l * .10 + a * l), (x + l, y + l * .14)], [2.2, 1.6, .4], dry=.5, tone=g.uniform(.4, .9)); s.P.b([(x + l, y + l * .14), (x + l * 1.12, y + l * .18)], [3.4, .6], dry=.2, tone=.7)
    s.P.ink(); s.pale = .5; s.army(980, 60, 700, 9, 80, .26, flags=1, foot=0., flip=True); pl.forest(s, 960, 760, 1640, 90, seed=5); s.pale = 1.; RIDGE(s, [880, 870, 880, 860, 870, 855, 865, 850, 860], .07, 50, 9); GR(s, 1396); end(s, folder, 420, 45)
def mahoba_truth_2(folder):
    """Prithviraj Chauhan rides home at the head of tired men, and Paramardi in his palace lifts the lamp again."""
    s = Scene('mahoba_truth_2', 2651); k = .90; at = (1240, 1384); c = (at[0] - 210 * k, at[1] - 700 * k); one(s, 'paramardi', at, k, True, ((-104, -620), (-50, -500)), ((120, -640), (190, -690)), ('open', ('open', lambda: oillamp_(s, c, .9), 0)), (.1, .0), seed=2652); s.pale = .8; pl.pillar(s, 1500, 380, 1380, 40, 'mughal', .14, 3.2, 0); pl.pillar(s, 940, 380, 1380, 40, 'mughal', .14, 3.2, 0); s.part(pl.box(880, 320, 1660, 380), .14, 3.4, (), .24, 14, deco=lambda: band(s.P, [(890, 350), (1650, 350)], 18, 30, m='flower'))
    s.pale = .9; mounted(s, 'prithvi16', (480, 1300), .62, True, legs='walk', tone=.08, hseed=6, tilt=10, seed=2653); s.pale = .75; one(s, 'chauhan', (740, 1290), .46, True, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), tilt=16, step=.6, seed=2654); one(s, 'chauhan2', (850, 1280), .44, True, ((-104, -620), (-60, -500)), ((104, -630), (140, -510)), tilt=18, step=.6, seed=2655); s.pale = .6; within(s, s.x < 1500, lambda: lake(s, 1010, 1100)); s.pale = 1.; s.night(.26, 1010, None, 10, ((c[0], c[1] - 60, 200),)); GR(s, 1396); end(s, folder)
def oillamp_(s, c, k=1.):
    """A small oil lamp in the hand."""
    x, y = c; pl.flame(s, (x - 40 * k, y - 34 * k), 60 * k); s.part([(x - 62 * k, y - 34 * k, 1), (x + 50 * k, y - 30 * k, 1), (x + 34 * k, y + 6 * k), (x - 20 * k, y + 10 * k), (x - 48 * k, y - 8 * k)], .4, 2.8, (), .3, 8)
def mahoba_truth_3(folder):
    """A singer beats a small drum with wide eyes, and the village boys fence with sticks as Alha and Udal."""
    s = Scene('mahoba_truth_3', 2661); k = 1.10; at = (380, 1376); c = (at[0] + 110 * k, at[1] - 170 * k); one(s, 'bard', at, k, False, ((-90, -260), (30, -290)), ((124, -300), (236, -250)), ('open', 'open'), (.1, .3), pose='sit', tilt=-4, head=dict(mouth=1., face=dict(eye=1.)), seed=2662); dhol(s, (at[0] + 120 * k, at[1] - 130 * k), 84)
    for i, (x, fl) in enumerate(((960, False), (1400, True))): d = -1 if fl else 1; q = (x + d * 196 * .66, 1386 - 700 * .66); one(s, 'lad', (x, 1386), .66, fl, ((-116, -650), (-170, -560)), ((120, -650), (196, -700)), ('open', ('fist', lambda q=q, d=d: pl.stick(s, (q[0] - d * (40 if d > 0 else 8), q[1] + 40), (q[0] + d * (126 if d > 0 else 20), q[1] - (90 if d > 0 else 240)), 6, .4), 5)), (.1, -.2), step=1., lean=6, head=dict(mouth=1.), seed=2663 + i)
    s.pale = .36; mounted(s, 'alha', (980, 800), .50, False, near=((-130, -690), (-150, -830)), hands=('open', 'reins'), legs='gallop', seed=2665); mounted(s, 'udal', (1400, 760), .50, False, near=((-130, -690), (-150, -830)), hands=('open', 'reins'), legs='gallop', hseed=8, seed=2666); s.pale = .6; town(s, 640, 1600, 1130, 100, 6, .06, 8, 1); s.pale = 1.; GR(s, 1396); end(s, folder)
def jar(s, x, y, r, tone=.3): pl.pot(s, x, y, r, tone)
def mahoba_truth_4(folder):
    """Two women fill their jars at the lake, as women have done here for a thousand years."""
    s = Scene('mahoba_truth_4', 2671); k = 1.08; at = (480, 1330); c = (at[0] + 230 * k, at[1] - 40 * k); jar(s, *c, 84); one(s, 'peasantwife2', at, k, False, ((60, -340), (190, -160)), ((150, -380), (250, -190)), ('open', 'open'), (.3, .3), pose='kneel', lean=18, tilt=14, seed=2672)
    k = 1.0; at = (1090, 1290); jar(s, at[0] + 2, at[1] - 908 * k, 84); one(s, 'peasantwife', at, k, True, ((-180, -760), (-106, -925)), ((112, -620), (150, -500)), ('open', 'open'), (-.1, .1), step=.5, seed=2673); s.hill([(-20, 1440), (-20, 1320), (300, 1310), (700, 1320), (1000, 1290), (1400, 1280), (1700, 1290), (1700, 1440)], .10, 3.4, 20, 8, 5); s.pale = .8; pl.water(s, 1080, 1330, 20, 1620, .18, 60); s.pale = .6; s.hill([(860, 1080), (1000, 900), (1160, 800), (1320, 780), (1500, 880), (1700, 1080)], .16, 3.4, 30, 20, 8); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([960, 940, 960, 930, 950, 920, 940, 930, 950.]), .10, 70, 6, 26); s.pale = 1.; end(s, folder, 420, 46)
def mahoba_truth_5(folder):
    """Three kings turn their backs on each other, each with a hand on his own sword."""
    s = Scene('mahoba_truth_5', 2681); k = 1.06
    for i, (x, w, f, y, kk) in enumerate(((1250, 'prithvi16', False, 1384, 1.06), (400, 'paramardi', True, 1384, 1.04), (830, 'northking', True, 1356, 1.06))): s.pale = 1. - .06 * (i == 2); one(s, w, (x, y), kk, f, ((-110, -610), (10, -500)), ((112, -620), (140, -500)), ('open', 'open'), (.1, .1), sword=longsword, quiver=False, seed=2682 + i)
    s.pale = .6; s.army(1080, 520, 1160, 9, 70, .3, flags=1, foot=0.); s.pale = .5; RIDGE(s, [1010, 1004, 1010, 1000, 1006, 996, 1004, 998, 1006], .08, 60, 9); s.pale = 1.; GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 420, 47)


# ---------------------------------------------------------------- Tarain
def tarain_story_1(folder):
    """Muhammad of Ghor on his horse looks over the plain and holds a letter that says no."""
    s = Scene('tarain_story_1', 2701); at = (560, 1384); k = 1.10; w = saddle(at, k); mounted(s, 'ghori', at, k, False, near=((-90, -610), (40, -640)), hands=(('open', lambda: s.letter(w(56, -634), -.3, .95), 0), 'reins'), turns=(-.2, .2), legs='stand', tone=.10, hseed=6, seed=2702)
    s.pale = .65; hillfort(s, 1080, 1560, 1080, 200, gate=1320, n=4); s.pale = .5; pl.camp(s, 1080, 30, 420, 5, 70, seed=5, smoke=0); RIDGE(s, [1020, 1016, 1022, 1018, 1024, 1016, 1020], .07, 40, 9); s.pale = 1.; GR(s, 1392); foot_(s, (60, 940, 1590)); end(s, folder, 460, 48)
def tarain_story_2(folder):
    """Prithviraj Chauhan sits on his elephant and gazes over an empty plain where grass bends in the wind."""
    s = Scene('tarain_story_2', 2711); onelephant(s, (560, 1376), .90, 'prithvi', driver='peasant', legs='stand', seed=2712, m=.72, near=((-90, -260), (0, -190)), far=((110, -240), (170, -170)), hands=('open', 'open')); s.pale = .6; g = np.random.default_rng(3)
    for i, x in enumerate((90, 230)): s.elephant((x - 40, 1130 + 10 * i), .22, cloth=True, seed=6 + i)
    s.army(1140, 20, 420, 6, 110, .26, flags=1, foot=0.); s.pale = 1.
    for _ in range(150): x, y = g.uniform(1000, 1620), g.uniform(1080, 1400); l = (y - 960) * g.uniform(.10, .24); s.P.b([(x, y), (x + l * .24, y - l * .7), (x + l * .9, y - l)], [2.4, 1.8, .3], dry=.4, tone=.3 + .5 * (y - 1080) / 320)
    s.P.ink(); s.pale = .5; RIDGE(s, [1056, 1052, 1058, 1054, 1060, 1052, 1056], .07, 26, 9); s.pale = 1.; GR(s, 1396); end(s, folder, 420, 49)
def tarain_truth_1(folder):
    """Govind Rai on his elephant and Muhammad of Ghor on his horse come at each other, javelin against lance, a moment before they meet."""
    s = Scene('tarain_truth_1', 2721); k = .78; A, B = (350, 1376), (1420, 1372); wb = saddle(B, k, True); e = s.mount(A, .74)((585, 70)); m = .72 * .74 / .9; q = (e[0] - 60 * m, e[1] - 4 - 656 * m)
    lb = lambda: s.spear(wb(390, -900), wb(-240, -478), 5., 90); jav = lambda: s.spear((q[0] + 310, q[1] + 12), (q[0] - 230, q[1] - 14), 4.4, 80)
    onelephant(s, A, .74, 'govindrai', driver='chauhan2', legs='walk', seed=2722, m=.72, near=((-176, -500), (-60, -656)), far=((116, -280), (200, -330)), hands=(('fist', jav, 5), 'open'), turns=(-1.5, -.1)); mounted(s, 'ghori', B, k, True, near=((-116, -600), (20, -640)), hands=(('fist', lb, 5), 'reins'), turns=(-1.5, .2), legs='gallop', tone=.08, hseed=6, seed=2723)
    s.pale = .5; s.army(1130, 20, 520, 8, 100, .24, flags=1, foot=0., flip=True); s.army(1130, 1140, 1660, 8, 100, .24, flags=1, foot=0.); s.pale = 1.; s.dust(1130, 1330, .2); RIDGE(s, [1020, 1016, 1022, 1018, 1024, 1016, 1020], .07, 40, 9); GR(s, 1392); end(s, folder)
def tarain_truth_2(folder):
    """A young soldier sits behind the ruler of Ghor, holds him in the saddle and leads the horse out of the fight."""
    s = Scene('tarain_truth_2', 2731); at = (760, 1380); k = 1.08; w = saddle(at, k); m = .755 * k; q = w(-150, 0); one(s, 'ghoryouth', (q[0], q[1] + 10), m, False, ((-40, -650), (150, -600)), ((110, -650), (260, -630)), ('open', 'open'), (.0, .0), pose='ride', lean=4, tilt=2, seed=2732); W = lambda *p: [(*w(a - 150, b), *c) for a, b, *c in p]; s.part(W((-40, -190), (28, -186), (34, -110), (20, -60), (70, -30), (66, -10), (-22, -10), (-24, -70)), .55, 3., (), .2, 8); s.part(W((-60, -512, 1), (56, -512, 1), (96, -420), (110, -300), (92, -196), (20, -170), (-90, -176), (-150, -230), (-140, -340), (-92, -430)), .08, 3.2, [(W((v, -500), (v * 1.7, -360), (v * 1.8 - 10, -196)), [.5, 2.2, .5]) for v in (-44, -24, -4, 16, 38)], .26, 22)
    mounted(s, 'ghori', at, k, False, near=((-90, -600), (30, -650)), far=((112, -600), (60, -560)), hands=('open', 'open'), turns=(-.1, .1), legs='walk', tone=.08, hseed=6, lean=8, tilt=16, belt=False, seed=2733); s.pale = .5; s.army(1130, 20, 480, 7, 100, .22, flags=1, foot=0.); s.pale = 1.; s.dust(1060, 1330, .24); RIDGE(s, [1020, 1016, 1022, 1018, 1024, 1016, 1020], .07, 40, 9); GR(s, 1392); foot_(s, (60, 1590)); end(s, folder, 460, 50)
def tarain_truth_3(folder):
    """Before the wall of Tabarhind Prithviraj Chauhan sits in the grass with his chin on his hand; it will take long."""
    s = Scene('tarain_truth_3', 2741); one(s, 'prithvi', (520, 1376), 1.20, False, ((-104, -240), (10, -180)), ((130, -190), (76, -372)), ('open', 'open'), (.1, -.2), pose='sit', tilt=8, sword=False, seed=2742); s.pale = .85; one(s, 'chauhan', (1100, 1270), .52, False, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), seed=2743); one(s, 'chauhan2', (1290, 1250), .50, False, ((-104, -240), (0, -190)), ((104, -240), (140, -180)), ('open', 'open'), pose='sit', seed=2744); s.pale = .7; hillfort(s, 860, 1640, 1110, 400, gate=1250, n=4); s.pale = .5; pl.camp(s, 1090, 30, 760, 7, 70, seed=6, smoke=1); RIDGE(s, [1010, 1006, 1012, 1008, 1014, 1006, 1010], .07, 40, 9); s.pale = 1.; GR(s, 1392); foot_(s, (60, 180, 820, 920, 1500)); end(s, folder, 420, 51)


# ---------------------------------------------------------------- the second battle
def tarain2_story_1(folder):
    """Muhammad of Ghor stands in his stirrups at the edge of the same field and looks across the stream."""
    s = Scene('tarain2_story_1', 2751); mounted(s, 'ghori', (1080, 1380), 1.08, True, near=((-108, -622), (0, -620)), hands=('open', 'reins'), legs='stand', tone=.10, hseed=6, tilt=-4, seed=2752); s.pale = .7; pl.water(s, 1130, 1210, 20, 1620, .18, 40); s.pale = .6; [pl.belltent(s, x, 1090 + 14 * (i % 2), 58, 110, open=i % 2 == 0, flag=0) for i, x in enumerate(range(70, 760, 96))]; s.pale = .45; [pl.belltent(s, x, 1056, 40, 76, open=False, flag=0) for x in range(50, 820, 76)]; s.pale = .5; s.army(1090, 1180, 1660, 8, 90, .24, flags=1, foot=0., flip=True); RIDGE(s, [990, 986, 992, 988, 994, 986, 990], .07, 40, 9); s.pale = 1.; GR(s, 1392); foot_(s, (60, 480, 1590)); end(s, folder, 420, 52)
def tarain2_story_2(folder):
    """A messenger of Ghor bows politely with a letter; Prithviraj Chauhan nods, already tired."""
    s = Scene('tarain2_story_2', 2761); k = 1.06; at = (1180, 1384); c = (at[0] - 230 * k, at[1] - 560 * k); one(s, 'ghorman', at, k, True, ((-60, -560), (110, -480)), ((130, -570), (214, -520)), ('open', ('open', lambda: s.letter((c[0] - 60, c[1] + 10), .0, 1.), 0)), (.0, .0), lean=16, tilt=6, seed=2762); one(s, 'prithvi', (460, 1384), 1.10, False, ((-104, -620), (-60, -500)), ((112, -620), (190, -540)), ('open', 'open'), (.1, .0), tilt=12, seed=2763)
    s.pale = .8; pl.curtain(s, -20, 210, 300, 1330, 1, .16); pl.curtain(s, 1420, 1660, 300, 1330, -1, .16); pl.valance(s, -20, 1660, 230, 90, None, .1); s.pale = .5; pl.camp(s, 1090, 240, 1400, 9, 80, seed=6, smoke=1); s.pale = 1.; within(s, s.y < 1040, lambda: s.glow(800, 1030, 460, .4)); RIDGE(s, [1010, 1006, 1012, 1008, 1014, 1006, 1010], .07, 40, 9); GR(s, 1396); end(s, folder)
def sleeper(s, at, k, seed=1, tone=.14, flip=False):
    """A man asleep on the ground under his cloth, the head on his arm."""
    x, y = at; d = -1 if flip else 1; P = lambda *q: [(x + d * p[0] * k, y + p[1] * k, *p[2:]) for p in q]; ln = 3. * k ** .5
    s.part(P((-262, -44), (-226, -50), (-196, -40), (-196, -24), (-230, -18), (-268, -26)), .06, ln, [(P((-262, -36), (-232, -38)), [.4, 1.2, .3])], .2, 5 * k); s.part(P((-150, -118), (-96, -104), (-52, -58), (-66, -26), (-120, -14), (-204, -18, 1), (-204, -42, 1), (-130, -48), (-128, -66), (-176, -84)), .06, ln, [(P((-120, -50), (-96, -44), (-80, -50)), [.4, 1.8, .4])], .3, 14 * k)   # the arm under the cheek
    s.head((x - d * 262 * k, y - 62 * k), .15 * k, -1.18 * d, flip, hat='wound' if seed % 2 else topknot, moustache='down', tone=.1, seed=seed, look=0.)
    for u in (0, 34): s.part(P((452 + u, -34), (488 + u, -40), (520 + u, -58), (532 + u, -48), (520 + u, -14), (470 + u, 0), (448 + u, -6)), .08, ln, [(P((470 + u, -28), (500 + u, -26)), [.4, 1.3, .3])], .2, 6 * k)                  # bare feet
    s.part(P((-128, 0, 1), (-104, -40), (-86, -112, 1), (-20, -120), (60, -150), (140, -160), (220, -132), (280, -100), (330, -112), (380, -84), (440, -52), (476, -30), (472, 0, 1), (200, 8)), tone, ln, [(P((90, -152), (120, -90), (80, -10)), [.5, 2.4, .4]), (P((160, -150), (210, -90), (300, -60)), [.5, 2.2, .4]), (P((-30, -112), (10, -60), (0, -6)), [.5, 2., .4]), (P((320, -104), (352, -60), (340, -8)), [.5, 2.2, .4]), (P((230, -40), (320, -30), (420, -34)), [.4, 1.8, .4])], .3, 30 * k, deco=lambda: band(s.P, P((-112, -8), (-88, -50), (-72, -108)), 9 * k, 16 * k, m='leaf', lw=1.))
    s.part(P((-190, -20, 1), (-196, -70), (-170, -118), (-110, -124), (-60, -118, 1), (-70, 0, 1)), .10, ln, (), .24, 14 * k); s.part(P((-360, 0, 1), (-368, -30), (-330, -46), (-250, -44), (-190, -38), (-176, -14), (-190, 2, 1)), .3, ln, [(P((-330, -40), (-318, -20), (-330, -2)), [.4, 1.6, .4])], .3, 10 * k)
def tarain2_story_3(folder):
    """A sleeping camp: one guard sits up and turns his head to the dark."""
    s = Scene('tarain2_story_3', 2771); sleeper(s, (400, 1396), .92, 5); sleeper(s, (1345, 1384), .82, 8, .06, True); one(s, 'chauhan', (890, 1300), .94, False, ((-104, -240), (-110, -110)), ((110, -260), (190, -200)), ('open', 'open'), (.1, .0), pose='sit', tilt=-4, seed=2772); s.pale = .8; sleeper(s, (330, 1250), .62, 3, .2); s.pale = .8; pl.belltent(s, 170, 1180, 150, 300, open=False, flag=0); pl.belltent(s, 430, 1140, 110, 220, open=False, flag=0); s.pale = .7; pl.water(s, 1040, 1080, 560, 1640, .1, 14); s.pale = .9; [pl.fire(s, (x, 1010 + 4 * (i % 2)), .10) for i, x in enumerate(np.linspace(640, 1600, 15))]; s.pale = 1.; s.night(.50, 1020, None, 50, [(x, 996, 60) for x in np.linspace(640, 1600, 8)]); GR(s, 1410); end(s, folder)
def tarain2_story_4(folder):
    """Mounted archers of Ghor turn in the saddle and shoot backwards while they ride away."""
    s = Scene('tarain2_story_4', 2781); backbow(s, (1010, 1380), 1.0, False, 'ghormail', legs='gallop', tone=.12, hseed=6, seed=2782); s.pale = .85; backbow(s, (500, 1250), .62, False, 'ghorman', legs='gallop', tone=.24, hseed=8, seed=2783); s.pale = .7; backbow(s, (1440, 1170), .44, False, 'ghorman', legs='gallop', tone=.10, hseed=9, seed=2784); s.pale = .45; s.army(1090, 20, 700, 10, 80, .2, flags=1, foot=0.); s.pale = 1.; s.dust(1110, 1330, .18); RIDGE(s, [1000, 996, 1002, 998, 1004, 996, 1000], .1, 40, 9); GR(s, 1392); end(s, folder, 460, 53)
def tarain2_truth_1(folder):
    """Two men feed fires in an empty camp, while behind them riders lead their horses away in silence."""
    s = Scene('tarain2_truth_1', 2791); k = 1.06; at = (420, 1376); pl.fire(s, (800, 1390), .9); q = (at[0] + 226 * k, at[1] - 300 * k); one(s, 'ghorman', at, k, False, ((-90, -360), (40, -280)), ((130, -380), (226, -300)), ('open', ('fist', lambda: pl.stick(s, (q[0] - 60, q[1] - 40), (q[0] + 120, q[1] + 90), 8, .4), 6)), (.1, .3), pose='kneel', lean=6, tilt=10, seed=2792)
    s.pale = .85; pl.fire(s, (1420, 1290), .52); one(s, 'ghormail', (1230, 1290), .56, False, ((-90, -360), (40, -280)), ((130, -380), (226, -300)), ('open', 'open'), pose='kneel', lean=6, tilt=10, seed=2793); s.pale = .65; [(one(s, 'ghorman', (x + 190 * .46, y), .44, False, ((-130, -620), (-170, -500)), ((104, -630), (140, -510)), ('fist', 'open'), step=.8, seed=2794 + i), s.horse((x, y), .42, legs='walk', tone=.2 - .06 * i, seed=6 + i, reins=(x + 115 * .46 * 1.0, y - 500 * .44))) for i, (x, y) in enumerate(((200, 1110), (520, 1100), (840, 1096)))]; pl.belltent(s, 1200, 1090, 90, 170, flag=0); pl.belltent(s, 1430, 1090, 90, 170, flag=0); pl.water(s, 1130, 1170, 20, 1620, .1, 20); s.pale = 1.; s.night(.44, 1090, None, 50, ((800, 1240, 300), (1420, 1200, 170))); GR(s, 1400); end(s, folder)
def tarain2_truth_2(folder):
    """Prithviraj Chauhan on his elephant shades his eyes and sees fresh riders in mail come out of the dust."""
    s = Scene('tarain2_truth_2', 2801); onelephant(s, (500, 1376), .87, 'prithvi', driver='peasant', legs='stand', seed=2802, m=.72, near=((-90, -260), (0, -190)), far=((176, -420), (112, -508)), hands=('open', 'open'), turns=(.0, -1.2)); s.pale = .8; mounted(s, 'ghormail', (1440, 1250), .44, True, legs='gallop', tone=.1, hseed=6, seed=2803); s.pale = .65; mounted(s, 'ghormail', (1230, 1190), .32, True, legs='gallop', tone=.2, hseed=8, seed=2804); mounted(s, 'ghormail', (1560, 1180), .30, True, legs='gallop', tone=.06, hseed=9, seed=2805); s.pale = .5; s.army(1150, 1060, 1660, 9, 90, .26, flags=2, foot=0., flip=True); s.pale = 1.; s.dust(1060, 1260, .24); within(s, s.y < 1030, lambda: s.glow(1330, 1000, 360, .5)); RIDGE(s, [1030, 1026, 1032, 1028, 1034, 1026, 1030], .07, 30, 9); GR(s, 1392); end(s, folder)
def tarain2_truth_3(folder):
    """Prithviraj Chauhan stands upright between two guards, without his sword, and looks past them."""
    s = Scene('tarain2_truth_3', 2811); one(s, 'prithvi_bare', (780, 1384), 1.14, False, ((-108, -620), (-110, -490)), ((108, -630), (130, -500)), ('open', 'open'), (.1, .1), tilt=-3, seed=2812); s.pale = .94; one(s, 'ghormail', (380, 1366), 1.0, False, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), tilt=6, seed=2813); one(s, 'ghorman', (1170, 1366), 1.0, True, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), tilt=6, seed=2814)
    s.pale = .75; s.horse((1500, 1270), .50, True, legs='stand', tone=.16, seed=6); s.pale = .5; pl.camp(s, 1080, 30, 1620, 10, 80, seed=6, smoke=0); RIDGE(s, [1000, 996, 1002, 998, 1004, 996, 1000], .07, 40, 9); s.pale = 1.; GR(s, 1392); foot_(s, (60, 1590)); end(s, folder, 420, 54)
def tarain2_truth_4(folder):
    """A poet with closed eyes sings at a village fire, and a boy pretends to draw a bow; in the air a tall archer, light as a dream."""
    s = Scene('tarain2_truth_4', 2821); k = 1.08; one(s, 'bard', (330, 1376), k, False, ((-104, -240), (10, -200)), ((130, -300), (230, -380)), ('open', 'open'), (.1, -.3), pose='sit', tilt=-14, head=dict(mouth=1., face=dict(eye=-1.)), seed=2822); pl.fire(s, (780, 1390), .8); kk = .66; at = (1190, 1386); q = (at[0] + 190 * kk, at[1] - 680 * kk); one(s, 'lad', at, kk, False, ((-140, -690), (-30, -690)), ((120, -670), (206, -690)), ('open', 'open'), (.0, -.1), step=.9, seed=2823); s.pale = .92; one(s, 'peasant', (1470, 1380), .84, True, ((-104, -240), (0, -190)), ((104, -240), (140, -180)), ('open', 'open'), pose='sit', seed=2824)
    s.pale = .36; at = (960, 1000); kk = .80; w = lambda x, y: (at[0] + x * kk, at[1] + y * kk)
    def gear(): shaftarrow(s, w(-60, -742), w(330, -742), 1.4); [s.P.f([w(210, -742 + v), w(-40, -742)], 1.4) for v in (-220, 220)]; s.P.ink(); shortbow(s, w(236, -742), 470 * kk, 1, .9)
    one(s, 'prithvi_bare', at, kk, False, ((-150, -760), (-20, -742)), ((130, -720), (224, -742)), ('fist', ('fist', gear, 0)), (.0, .0), step=.6, seed=2825); s.pale = .7; pl.hut(s, 160, 1130, 360, 330, 'thatch', seed=2); pl.hut(s, 1480, 1120, 360, 330, 'thatch', seed=4); s.pale = 1.; s.night(.24, 1060, None, 10, ((780, 1250, 300),)); GR(s, 1400); end(s, folder)
def cord(s, a, c, n=6):
    """A measuring cord with knots."""
    q = sp([a, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2 + 90), c, (c[0] + 6, c[1] + 120), (c[0] - 10, c[1] + 230)], 80); s.P.b(q[::8], 3., dry=.1); [s.part([(x - 8, y), (x, y - 9), (x + 9, y), (x, y + 9)], .5, 2., (), .2, 3) for x, y in q[8::11]]; s.P.ink()
def tarain2_truth_5(folder):
    """Aibak stands before a half built gate at Delhi, and an old mason shows him a cord with knots."""
    s = Scene('tarain2_truth_5', 2831); k = 1.02; at = (1090, 1384); cord(s, (at[0] - 210 * k, at[1] - 640 * k), (at[0] - 20 * k, at[1] - 590 * k)); one(s, 'peasant', at, k, True, ((-90, -620), (20, -600)), ((124, -640), (204, -640)), ('open', 'open'), (.0, .0), tilt=-4, head=dict(age=1), seed=2832); one(s, 'aibak', (560, 1384), 1.10, False, ((-110, -610), (-30, -510)), ((116, -630), (180, -550)), ('open', 'open'), (.1, .0), tilt=8, seed=2833)
    s.pale = .75; [pl.stick(s, (x, 260), (x + 6, 1250), 9, .4) for x in (640, 860, 1240, 1460)]; [pl.stick(s, (600, y), (1520, y - 8), 7, .4) for y in (440, 720, 980)]; g = np.random.default_rng(3); s.pale = .6
    for x0, tops in ((690, (520, 560, 600)), (1290, (760, 700, 820))):
        for j, t in enumerate(tops): [s.part(pl.box(x0 + 60 * j, y, x0 + 60 * j + 60, y + 60), .08 + .12 * g.random(), 2.4, (), .22, 8) for y in range(1190, t, -60)]
    [s.part(pl.box(x, 1250, x + 110, 1300), .14, 2.8, (), .26, 10) for x in (1330, 1460, 160)]; s.part(pl.box(190, 1196, 310, 1250), .10, 2.8, (), .26, 10); s.pale = .45; town(s, 20, 560, 1100, 90, 5, .06, 6, 2); RIDGE(s, [960, 956, 962, 958, 964, 956, 960], .07, 40, 9); s.pale = 1.; GR(s, 1396); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
