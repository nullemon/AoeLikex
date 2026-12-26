#!/usr/bin/env python3
"""Story drawings of Hammir Dev Chauhan at Ranthambore: 1290, the pass of Hinduvat, the stone, the last gate (1301).

    OVER=1.5 python3 tools/blender/story_hammir.py <folder> <names…>

No likeness of his time is known: he and his brother keep faces of our own that are kin to each other. Dress of the Rajputs after carvings of western India, of Delhi and the Mongol guests after pictures of about 1314."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3
from story_drawings import RIDGE, WHO, within, town
from story_ancient import one, held, bow, topknot, turban, shawl, breastband, longsword, halls
from story_early import gujarathall, oillamp, furcap, grainsack
from story_akbar import GR, foot_, end, bank, bread, scales, ranthambore
from story_prithviraj import mounted, saddle, hillfort, sleeper


# ---------------------------------------------------------------- people
HF = dict(nose=.15, hook=.5, brow=.65, chin=.65, jaw=.9, lip=.0, eye=.1, mature=.35, skin=.25)
MF = dict(nose=-.5, hook=-.4, brow=.1, chin=.2, jaw=.8, eye=-.8, mature=.1, skin=.1)
WHO.update(
    hammir=dict(dress='kilt', coat=.03, skirt=.02, plain=True, sash=.5, over=shawl(.05, .5), sword=longsword, head=dict(hat=turban(.9), moustache='up', saffron=.5, tone=0., face=dict(HF))),
    hammir_mail=dict(dress='kilt', coat=.22, mail=True, skirt=.03, sash=.5, belt=True, sword=longsword, head=dict(hat=turban(.9), moustache='up', saffron=.5, tone=0., face=dict(HF))),
    virama=dict(dress='kilt', coat=.05, skirt=.04, studs=True, sash=.0, belt=True, sword=longsword, head=dict(hat=turban(.8), moustache='thin', tone=.10, face=dict(HF, mature=-.5, jaw=.5, brow=.3))),
    jalal=dict(coat=.06, skirt=.04, plain=True, boots=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', beard='full', age=1, tone=0., face=dict(nose=.5, hook=.4, brow=.7, chin=.1, jaw=-.2, mature=1., skin=-.5))),
    alauddin=dict(coat=.20, skirt=.14, pattern=(48, .9), boots=True, braids=False, belt=True, sash=.0, head=dict(hat='wound', moustache='down', beard='short', tone=.12, face=dict(nose=.1, hook=.1, brow=.8, chin=.5, jaw=.7, eye=-.3, mature=.3, skin=-.2))),
    khusrau=dict(coat=.10, skirt=.06, plain=True, boots=True, braids=False, sash=.0, head=dict(hat=turban(0, False), moustache='thin', beard='short', tone=.05, face=dict(nose=.3, hook=.2, brow=-.3, chin=.1, jaw=-.6, eye=.6, mature=.0, skin=.0))),
    historian=dict(coat=.34, skirt=.26, plain=True, boots=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', beard='full', age=1, tone=.02, face=dict(nose=.8, hook=.6, brow=.3, chin=-.1, jaw=-.8, mature=.9, skin=.1))),
    mshah=dict(coat=.18, skirt=.12, plain=True, boots=True, braids=False, belt=True, quiver=True, head=dict(hat=furcap, moustache='thin', tone=.14, face=dict(MF))),
    mshah_bare=dict(coat=.18, skirt=.12, plain=True, boots=True, braids=False, head=dict(hat=furcap, moustache='thin', tone=.14, face=dict(MF))),
    mongol=dict(coat=.24, skirt=.18, plain=True, boots=True, braids=False, quiver=True, head=dict(hat=furcap, moustache='down', tone=.22, face=dict(MF, jaw=.3, mature=.4))),
    ulugh=dict(coat=.24, mail=True, skirt=.10, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='helmet_wound', moustache='down', beard='short', tone=.06, face=dict(nose=.2, hook=.2, brow=.6, chin=.4, jaw=.5, mature=.2, skin=-.2))),
    nusrat=dict(coat=.30, skirt=.16, studs=True, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='helmet', moustache='up', beard='short', tone=.10, face=dict(nose=.6, hook=.5, brow=.7, chin=.6, jaw=.1, mature=.7, skin=.1))),
    delhi=dict(coat=.20, skirt=.14, plain=True, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', tone=.06, face=dict(jaw=.2, skin=-.1))),
    delhimail=dict(coat=.24, mail=True, skirt=.14, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='helmet', moustache='down', beard='short', face=dict(skin=0.))),
    envoy13=dict(coat=.08, skirt=.05, pattern=(44, .9), boots=True, braids=False, sash=.0, head=dict(hat='wound', moustache='thin', beard='short', tone=0., age=1, face=dict(nose=.7, hook=.3, brow=.1, chin=.3, jaw=-.9, mature=.6, skin=-.7))),
    minister1=dict(dress='kilt', coat=.04, skirt=.03, plain=True, sash=.0, over=shawl(.14), head=dict(hat=turban(0, False), moustache='down', beard='short', age=1, tone=.02, face=dict(nose=.6, hook=.5, brow=.3, chin=.2, jaw=-.6, mature=.8, skin=.1))),
    minister2=dict(dress='kilt', coat=.06, skirt=.04, plain=True, sash=.0, over=shawl(.20), head=dict(hat=turban(0, False), moustache='up', tone=.12, face=dict(nose=.0, hook=.1, brow=.8, chin=.3, jaw=1.3, mature=.6, skin=.4))),
    ranipal=dict(dress='kilt', coat=.22, mail=True, skirt=.06, belt=True, sash=.0, head=dict(hat='wound', moustache='down', tone=.14, face=dict(nose=.5, hook=.6, brow=.5, chin=.0, jaw=-.5, mature=.6, skin=.2))),
    ratipal=dict(dress='kilt', coat=.12, studs=True, skirt=.05, belt=True, sash=.0, head=dict(hat=turban(0, False), moustache='up', tone=.04, face=dict(nose=.1, hook=.0, brow=.3, chin=.6, jaw=1.1, thick=.8, mature=.4, skin=.3))),
    grainman=dict(dress='dhoti_long', skirt=.03, over=shawl(.08), jewel=False, head=dict(hat=turban(0, False), moustache='down', age=1, tone=.02, face=dict(nose=.9, hook=.5, brow=.2, chin=-.1, jaw=-1.2, mature=1., skin=.3))),
    crew=dict(dress='dhoti', skirt=.06, jewel=False, head=dict(hat=turban(0, False), moustache='down', tone=.05, face=dict(skin=.6))),
    timberman=dict(coat=.06, skirt=.04, plain=True, sash=.0, braids=False, head=dict(hat='wound', moustache='down', tone=.10, face=dict(skin=.3))))
REST = dict(near=((-104, -620), (-60, -500)), far=((112, -620), (140, -500)))


# ---------------------------------------------------------------- things
def torchhand(s, at, k, flip, p, h=150):
    """A torch in the hand p of a figure."""
    d = -1 if flip else 1; c = (at[0] + d * p[0] * k, at[1] + p[1] * k); return ('fist', lambda: pl.torch(s, c[0], c[1], h * k, 1.9 * k, d * .16), 5)
def tiger(s, at, k, flip=False):
    """A tiger that walks along its path, heavy shoulders, head low; the only colour in the picture."""
    H = s.at(*at, k, 0, flip); L = 3.2 * k ** .5; S = lambda a, w=5.: (a, [.4, w, w * .7, .3])
    # head: ear, brow, muzzle, ruff
    s.part([(238, -232, 1), (236, -258), (252, -268), (270, -250), (272, -232, 1)], .1, L * .9, [([(248, -240), (254, -256)], [2., 3.4])], .2, 4, .5, H)
    s.part([(214, -210), (240, -240), (284, -240), (312, -214), (326, -190), (356, -176), (366, -156), (356, -134), (330, -126), (300, -116), (262, -100), (226, -112), (208, -160)], .02, L, [([(304, -200), (314, -194), (324, -194)], [.8, 4., .8]), ([(356, -172), (366, -164)], [2., 5.]), ([(318, -138), (338, -142), (356, -146)], [.4, 2., .8]), S([(262, -238), (280, -222), (276, -206)], 4.), S([(284, -238), (298, -226), (300, -212)], 3.4), S([(238, -228), (246, -190), (232, -164)], 5.), S([(258, -206), (268, -176), (258, -148)], 5.), S([(284, -168), (288, -148), (278, -130)], 4.), S([(246, -150), (252, -130), (246, -112)], 4.)] + [([(334, -148 + 6 * i), (314, -146 + 10 * i)], [.8, .3]) for i in range(3)], .24, 12, .55, H)
    # near legs
    s.part([(92, -196, 1), (112, -214), (160, -206), (180, -160), (172, -110), (166, -56), (174, -20), (204, -10), (208, 4), (196, 10), (142, 10), (130, -16), (126, -60), (108, -112), (90, -150)], .05, L, [S([(108, -176), (134, -164), (168, -172)], 5.), S([(112, -140), (138, -130), (168, -138)], 5.), S([(124, -96), (144, -90), (164, -96)], 4.), S([(130, -60), (148, -54), (162, -58)], 4.), ([(182, -6), (184, 6)], 1.2), ([(196, -6), (198, 5)], 1.2)], .28, 14, .55, H)
    s.part([(-160, -196, 1), (-128, -170), (-112, -130), (-126, -96), (-166, -74), (-178, -50), (-164, -18), (-132, -8), (-128, 4), (-140, 10), (-196, 10), (-206, -20), (-216, -56), (-214, -86), (-232, -120), (-242, -160), (-226, -196)], .05, L, [S([(-228, -164), (-190, -156), (-150, -170)], 6.), S([(-228, -132), (-190, -122), (-140, -136)], 6.), S([(-216, -100), (-184, -92), (-144, -100)], 5.), S([(-212, -60), (-196, -54), (-182, -58)], 3.6), ([(-154, -5), (-152, 6)], 1.2), ([(-142, -4), (-140, 5)], 1.2)], .28, 16, .55, H)
    # body
    s.part([(-236, -176, 1), (-222, -212), (-170, -228), (-90, -222), (-10, -216), (60, -230), (116, -250), (170, -244), (222, -222, 1), (232, -160), (218, -110), (170, -88), (90, -80), (0, -78), (-80, -90), (-150, -110), (-220, -130)], .03, L, [S([(-196, -222), (-188, -200), (-196, -182)], 6.)] + [S([(x, -222 - (x > 60) * 14), (x + 14, -186), (x + 4, -144 + 10 * (i % 2)), (x + 14, -116)], 7.5 - 2. * (i % 2)) for i, x in enumerate(range(-140, 90, 38))] + [S([(x + 18, -92), (x + 24, -112), (x + 18, -132)], 4.) for x in range(-110, 90, 44)] + [S([(180, -240), (196, -206), (186, -176)], 7.), S([(206, -226), (216, -196), (208, -170)], 5.), S([(190, -98), (196, -126), (188, -146)], 4.)], .26, 30, .55, H)
    # far legs and tail
    s.part([(176, -110, 1), (226, -120, 1), (244, -72), (256, -26), (290, -14), (294, 0), (282, 6), (232, 6), (220, -20), (204, -56)], .16, L, [S([(200, -84), (220, -80), (240, -86)], 4.), S([(216, -50), (230, -46), (248, -52)], 4.)], .3, 10, .55, H)
    s.part([(-140, -110, 1), (-60, -96, 1), (-76, -64), (-112, -46), (-96, -18), (-62, -10), (-60, 2), (-70, 6), (-122, 6), (-138, -20), (-150, -50)], .16, L, [S([(-134, -80), (-104, -76), (-76, -82)], 4.), S([(-140, -44), (-126, -40), (-112, -44)], 3.4)], .3, 10, .55, H)
    s.part([(-226, -204, 1), (-268, -178), (-300, -120), (-330, -84), (-372, -78), (-396, -104), (-384, -112), (-364, -98), (-338, -106), (-312, -142), (-280, -200), (-232, -178, 1)], .04, L, [([(-262, -182), (-276, -196)], 5.), ([(-284, -148), (-302, -158)], 5.), ([(-306, -112), (-322, -126)], 5.), ([(-338, -84), (-344, -102)], 5.), ([(-368, -80), (-368, -98)], 5.), ([(-388, -94), (-392, -110)], 6.)], .26, 10, .55, H)
def thrower(s, x, y, k, flip=False, down=True, wheels=False):
    """The stone thrower of the game (stonethrower.py) from the side: a long beam on two trestles, a sling at its long end, ropes at its short one. Gives back the short end."""
    d = -1 if flip else 1; P = lambda a, b: (x + d * a * k, y + b * k); a, c = (P(130, -640), P(-420, -150)) if down else (P(200, -330), P(-330, -900))
    pl.stick(s, P(-170, 0), P(6, -560), 13 * k, .3, 2.6); pl.stick(s, P(170, 0), P(-6, -560), 13 * k, .3, 2.6); pl.stick(s, P(-230, -20), P(230, -20), 15 * k, .4, 2.6); pl.stick(s, P(-96, -240), P(96, -240), 10 * k, .4, 2.4); s.part([P(math.cos(t) * 26, -545 + 26 * math.sin(t)) for t in np.linspace(0, 6.2832, 11)[:-1]], .5, 2.6, (), .3, 6)
    pl.stick(s, a, c, 14 * k, .3, 2.8); [s.P.b([(a[0] + (c[0] - a[0]) * t - 12 * k, a[1] + (c[1] - a[1]) * t - 16 * k), (a[0] + (c[0] - a[0]) * t + 12 * k, a[1] + (c[1] - a[1]) * t + 18 * k)], 2.6, dry=.1) for t in (.08, .11, .5, .53, .9)]
    g = (c[0] + d * 40 * k, c[1] + 130 * k) if down else (c[0] - d * 90 * k, c[1] + 120 * k); s.P.b(sp([c, ((c[0] + g[0]) / 2 - 12 * k, (c[1] + g[1]) / 2 + 10 * k), g], 30), 2.2, dry=.1); s.P.ink(); down and pl.boulder(s, [(g[0] - 34 * k, g[1] + 4, 1), (g[0] - 26 * k, g[1] - 36 * k), (g[0] + 14 * k, g[1] - 42 * k), (g[0] + 36 * k, g[1] - 14 * k), (g[0] + 26 * k, g[1] + 8, 1)], .3, 2.6, 2, 12); return a
def cliff(s, o, tone=.2, seed=6): s.rock(o, tone, 4., 7, 60)
def frame(s, x, y0, y1, w, t=54):
    """A door in the wall: two posts and a lintel, dark behind."""
    s.part(pl.box(x - w / 2 - t - 20, y0 - t, x + w / 2 + t + 20, y0), .18, 3.2, (), .24, 14, deco=lambda: band(s.P, [(x - w / 2 - t, y0 - t / 2), (x + w / 2 + t, y0 - t / 2)], 16, 26, m='leaf')); [s.part(pl.box(x + d * (w / 2 + t / 2) - t / 2, y0, x + d * (w / 2 + t / 2) + t / 2, y1), .14, 3.2, [([(x + d * (w / 2 + t / 2) - 8, y0 + 20), (x + d * (w / 2 + t / 2) - 8, y1 - 10)], [.4, 1.4, .4])], .26, 12) for d in (-1, 1)]
def opening(s, x, y, w, h, kind, view):
    """A window with what is seen through it."""
    m = pl.window(s, x, y, w, h, kind); keep = s.B.cover.copy(); s.B.cover[:] = np.maximum(keep, (~m).astype(np.float32)); view(); s.B.cover[:] = np.where(m, s.B.cover, keep)
def lowtable(s, x, y, w, h=70): [s.part(pl.box(x + d * w * .42 - 12, y - h + 18, x + d * w * .42 + 12, y), .3, 2.6, (), .2, 6) for d in (-1, 1)]; s.part(pl.box(x - w / 2, y - h, x + w / 2, y - h + 22), .2, 3., [([(x - w * .4, y - h + 10), (x + w * .4, y - h + 12)], [.3, 1.4, .3])], .2, 8)
def spearman(s, who, at, k, flip=False, **z): return one(s, who, at, k, flip, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), **z)
def far_(s, ridge, tone=.07): s.pale = .5; RIDGE(s, ridge, tone, 40, 9); s.pale = 1.


# ---------------------------------------------------------------- 1290
def ranthambore_story_1(folder):
    """Hammir Dev Chauhan stands on the edge of his wall, and far below a tiger crosses the path."""
    s = Scene('ranthambore_story_1', 3001); one(s, 'hammir', (420, 1010), .92, False, ((-104, -620), (10, -510)), ((112, -620), (170, -510)), turns=(.1, .1), tilt=14, seed=3002); pl.wall(s, (-20, 1010), (720, 1010), 40, 40, 1, .16, 'round', 80, 3.2, 3, slits=False); cliff(s, [(-20, 1450, 1), (-20, 1016, 1), (720, 1016, 1), (736, 1130), (700, 1240), (740, 1340), (720, 1450, 1)], .26)
    s.pale = .95; tiger(s, (1230, 1262), .58); s.pale = .7; pl.path(s, [(1640, 1130), (1420, 1210), (1160, 1270), (980, 1350), (860, 1440)], 30, 120); pl.forest(s, 1130, 760, 1640, 150, seed=5); s.pale = .5; s.hill([(740, 1140), (900, 920), (1080, 860), (1260, 900), (1420, 840), (1660, 900), (1660, 1140)], .12, 3., 24, 12, 5); s.ridge(np.linspace(0, s.W, 9), np.array([760, 740, 760, 720, 700, 690, 720, 700, 690.]), .08, 70, 7, 20); s.pale = 1.; end(s, folder, 380, 60)
def ranthambore_story_2(folder):
    """Jalaluddin measures the great rock with his eyes while carpenters behind him tie the frame of a stone thrower."""
    s = Scene('ranthambore_story_2', 3011); one(s, 'jalal', (1010, 1384), 1.06, False, ((-104, -620), (-30, -520)), ((120, -690), (110, -850)), ('open', 'open'), (.1, .1), tilt=-10, seed=3012); s.pale = .94
    one(s, 'timberman', (170, 1376), .84, False, ((-60, -660), (120, -700)), ((112, -640), (176, -600)), ('fist', 'fist'), (-.2, -.1), lean=5, step=.8, seed=3013); one(s, 'timberman', (720, 1370), .82, True, ((-60, -600), (110, -560)), ((112, -620), (170, -520)), ('fist', 'fist'), (.0, .0), lean=6, tilt=8, head=dict(tone=.02, moustache='up'), seed=3014)
    thrower(s, 440, 1350, .92, flip=False); s.pale = .7; ranthambore(s, 1120, 1700, 760, 1120, 30, 9); far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1394); foot_(s, (60, 1330, 1590)); end(s, folder)
def ranthambore_story_3(folder):
    """By night Hammir Dev Chauhan's men run downhill with torches in their hands towards the machines."""
    s = Scene('ranthambore_story_3', 3021); L = [('hammir_mail', (900, 1300), .92), ('chauhan', (520, 1180), .74), ('chauhan2', (230, 1070), .62)]
    for i, (w, at, k) in enumerate(L): s.pale = 1. - .05 * i; p = (120, -860); one(s, w, at, k, False, ((-150, -640), (-200, -540)), ((180, -720), p), ('fist', torchhand(s, at, k, False, p)), (.2, -.1), lean=10, step=1.2, sword=False if i else longsword, seed=3022 + i)
    s.pale = 1.; bank(s, [(-20, 1450, 1), (-20, 1060), (180, 1072), (420, 1156), (640, 1226), (880, 1306), (1120, 1370), (1330, 1420), (1400, 1450, 1)]); s.pale = .7; thrower(s, 1400, 1210, .42, True); thrower(s, 1130, 1170, .32, True); s.pale = .5; pl.camp(s, 1150, 1180, 1620, 4, 60, seed=5, smoke=0); s.pale = 1.
    s.night(.46, 1140, (1330, 220, 46), 40, [(at[0] + 130 * k, at[1] - 960 * k, 190 * k + 60) for _, at, k in L]); end(s, folder)
def ranthambore_truth_1(folder):
    """Jalaluddin lifts his hand to a carved flower on a pillar and does not touch it; a young poet watches him."""
    s = Scene('ranthambore_truth_1', 3031); one(s, 'jalal', (620, 1384), 1.08, False, ((-104, -620), (-30, -520)), ((130, -700), (200, -830)), ('open', 'open'), (.1, .0), tilt=-6, seed=3032); one(s, 'khusrau', (1370, 1376), .98, True, ((-104, -620), (10, -600)), ((112, -610), (-20, -560)), ('open', 'open'), (.1, .1), tilt=2, seed=3033)
    c = (930, 500); pl.flower(s, c, 56, 8); s.P.ink(); [pl.flower(s, (930, y), 26, 6) for y in (360, 660, 780)]; s.P.ink(); s.part(pl.box(856, 270, 1004, 1290), .10, 3.6, [([(872, 290), (872, 1270)], [.4, 1.6, .4]), ([(988, 290), (988, 1270)], [.4, 1.6, .4]), ([(872, 860), (988, 862)], 1.6), ([(872, 890), (988, 892)], 1.6)], .26, 26); s.part(pl.box(826, 1290, 1034, 1384), .18, 3.4, (), .26, 20); s.part(pl.box(816, 214, 1044, 270), .16, 3.4, (), .26, 20)
    s.pale = .6; gujarathall(s, (90, 520, 930, 1260, 1590), 230, 1290); s.pale = .5; pl.window(s, 380, 860, 170, 330, 'square'); s.pale = 1.; GR(s, 1396); end(s, folder)
def ranthambore_truth_2(folder):
    """The old Sultan sits on his horse before the rock, shakes his head and turns the horse round."""
    s = Scene('ranthambore_truth_2', 3041); mounted(s, 'jalal', (640, 1384), 1.02, True, near=((-108, -622), (30, -580)), hands=('open', 'reins'), legs='walk', tone=.06, hseed=6, tilt=10, seed=3042); s.pale = .9; spearman(s, 'delhimail', (1130, 1330), .74, True, seed=3043, tilt=6); spearman(s, 'delhi', (1350, 1320), .72, True, seed=3044, tilt=8)
    s.pale = .75; ranthambore(s, 820, 1720, 500, 1130, 44, 9); s.pale = .6; s.army(1140, 20, 420, 6, 100, .24, flags=1, foot=1., flip=True); far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1394); foot_(s, (60, 960, 1590)); end(s, folder)
def ranthambore_truth_3(folder):
    """Alauddin walks behind his uncle and smiles while the old man is not looking."""
    s = Scene('ranthambore_truth_3', 3051); one(s, 'jalal', (980, 1384), 1.02, False, REST['near'], ((112, -620), (170, -520)), step=.8, tilt=6, seed=3052); one(s, 'alauddin', (500, 1384), 1.08, False, ((-110, -610), (-120, -480)), ((112, -610), (-20, -560)), ('open', 'open'), (.1, .1), step=.8, head=dict(mouth=1.), seed=3053)
    s.pale = .75; pl.stick(s, (1400, 1130), (1404, 800), 6, .4); pl.hull(s, 1400, 1160, 420, 70, tone=.26); s.pale = .7; pl.water(s, 1120, 1270, 20, 1620, .16, 46); s.pale = .5; pl.forest(s, 1100, 40, 800, 80, seed=6); far_(s, [1020, 1010, 1024, 1006, 1020, 1010, 1024]); GR(s, 1394); foot_(s, (60, 1590)); end(s, folder, 420, 61)


# ---------------------------------------------------------------- the pass of Hinduvat
def hinduvat_story_1(folder):
    """Hammir Dev Chauhan stands in his gate with a torch, and Muhammad Shah bows with his hand on his heart."""
    s = Scene('hinduvat_story_1', 3061); at = (400, 1384); k = 1.04; p = (150, -760); one(s, 'hammir', at, k, False, ((-104, -620), (-60, -500)), ((190, -640), p), ('open', torchhand(s, at, k, False, p, 170)), (.1, .0), tilt=8, seed=3062); one(s, 'mshah', (1010, 1384), 1.02, True, ((-104, -600), (20, -640)), ((112, -600), (120, -460)), ('open', 'open'), (.1, .1), lean=14, tilt=12, step=.3, seed=3063)
    s.pale = .8; s.part(pl.box(230, 330, 560, 1390), .82, 2.6, (), .1, 20); frame(s, 395, 330, 1390, 330); pl.wall(s, (-20, 1390), (170, 1390), 1240, 1240, 9, .22, 'round', 70, 3.4, 3); pl.wall(s, (620, 1390), (780, 1390), 1240, 1240, 9, .22, 'round', 70, 3.4, 4)
    s.pale = .85; [one(s, 'mongol', (x, y), q, True, ((-104, -620), (-40, -500)), REST['far'], tilt=14, seed=3064 + i) for i, (x, y, q) in enumerate(((1320, 1330, .66), (1500, 1300, .60)))]; s.pale = .6; mounted(s, 'mongol', (1430, 1000), .26, True, legs='walk', seed=3067); mounted(s, 'mongol', (1560, 900), .20, True, legs='walk', seed=3068)
    pl.path(s, [(1640, 860), (1500, 930), (1380, 1020), (1250, 1160), (1130, 1420)], 24, 280); s.pale = .5; s.hill([(780, 1200), (1000, 1040), (1240, 960), (1440, 820), (1660, 700), (1660, 1200)], .14, 3., 24, 10, 5); s.pale = 1.; s.night(.34, 1100, (1180, 240, 46), 30, [(560, 520, 260)]); GR(s, 1396, 700); end(s, folder)
def hinduvat_story_2(folder):
    """A minister lays two fingers on a letter; the king pushes it slowly back to him."""
    s = Scene('hinduvat_story_2', 3071); lowtable(s, 850, 1390, 380, 90); s.letter((800, 1276), -.02, 1.3)
    one(s, 'hammir', (420, 1340), 1.08, False, ((-104, -250), (0, -190)), ((150, -260), (300, -120)), ('open', 'open'), (.1, .1), pose='sit', sword=False, tilt=6, seed=3072); one(s, 'minister1', (1270, 1340), 1.04, True, ((-60, -240), (110, -170)), ((150, -260), (300, -110)), ('open', 'point'), (.1, .2), pose='sit', lean=6, tilt=8, seed=3073)
    s.pale = .85; one(s, 'minister2', (1500, 1330), .84, True, ((-110, -600), (30, -600)), ((112, -600), (-20, -560)), seed=3074); s.pale = .95; pl.seat(s, 420, 1392, 520, 60, back=False); pl.seat(s, 1270, 1392, 500, 46, back=False); s.pale = .6; halls(s, (90, 850, 1560)); s.pale = 1.; GR(s, 1400); end(s, folder)
def hinduvat_story_3(folder):
    """Hammir Dev Chauhan and Muhammad Shah stand side by side on the height, and below them an empty saddle is led home."""
    s = Scene('hinduvat_story_3', 3081); one(s, 'hammir_mail', (330, 1010), .86, False, ((-104, -620), (10, -510)), ((112, -620), (150, -510)), tilt=16, seed=3082); at = (610, 1004); f = ((112, -640), (180, -640)); one(s, 'mshah', at, .84, False, ((-104, -620), (-60, -500)), f, ('open', held(s, at, .84, False, f, 620)), (.1, -.1), tilt=16, seed=3083)
    bank(s, [(-20, 1450, 1), (-20, 1010), (240, 1004), (560, 1000), (780, 1016), (850, 1110), (820, 1250), (880, 1360), (860, 1450, 1)]); s.pale = .9; one(s, 'chauhan', (970, 1390), .56, True, ((-104, -620), (-60, -500)), ((-150, -620), (-240, -600)), ('open', 'fist'), (.1, .1), tilt=16, step=.7, seed=3084); s.horse((1330, 1386), .56, True, legs='walk', tone=.1, seed=6, cloth=True)
    s.pale = .6; pl.path(s, [(1500, 960), (1380, 1060), (1500, 1190), (1300, 1430)], 30, 260); s.hill([(860, 1180), (980, 900), (1100, 660), (1200, 620), (1290, 800), (1340, 1000), (1360, 1180)], .16, 3.2, 26, 14, 5); s.hill([(1430, 1180), (1470, 960), (1540, 700), (1660, 600), (1660, 1180)], .16, 3.2, 20, 10, 8); far_(s, [900, 890, 904, 886, 900, 890, 904]); end(s, folder, 380, 62)
def hinduvat_truth_1(folder):
    """From all sides men with torches run down to a sleeping camp, and Muhammad Shah points with his bow."""
    s = Scene('hinduvat_truth_1', 3091); at = (400, 1384); k = 1.04; f = ((150, -690), (290, -720)); c = (at[0] + f[1][0] * k, at[1] + f[1][1] * k); one(s, 'mshah', at, k, False, ((-104, -620), (-60, -500)), f, ('open', ('fist', lambda: bow(s, c, 640, False, k, 1.1), 7)), (.1, .0), step=.7, seed=3092)
    q = [(760, 1330, .36, False), (900, 1050, .24, False), (1590, 1310, .34, True), (1500, 1040, .24, True), (1000, 1390, .40, False), (1180, 960, .19, False)]; p = (110, -860); s.pale = .9; [one(s, ('chauhan', 'mongol')[i % 2], (x, y), kk, fl, ((-150, -640), (-200, -540)), ((180, -720), p), ('fist', torchhand(s, (x, y), kk, fl, p, 200)), (.2, -.1), lean=12, step=1.3, seed=3093 + i) for i, (x, y, kk, fl) in enumerate(q)]
    s.pale = .7; [pl.belltent(s, x, y, w, w * 1.6, open=False, flag=0) for x, y, w in ((1220, 1300, 130), (1400, 1280, 120), (1130, 1200, 96), (1300, 1180, 100), (1450, 1170, 90), (1230, 1100, 74), (1380, 1090, 70))]; s.pale = .5; s.hill([(560, 1140), (760, 940), (960, 820), (1120, 800), (1240, 880), (1400, 800), (1560, 840), (1660, 920), (1660, 1140)], .14, 3., 20, 10, 7); s.pale = 1.
    s.night(.46, 1120, None, 40, [(x + (-1 if fl else 1) * 130 * kk, y - 1000 * kk, 70 + 150 * kk) for x, y, kk, fl in q]); GR(s, 1396); end(s, folder)
def hinduvat_truth_2(folder):
    """A farmer turns his empty bag inside out before a tax officer."""
    s = Scene('hinduvat_truth_2', 3101); k = 1.02; at = (520, 1384); a = V3(at[0] + 200 * k, at[1] - 600 * k); one(s, 'peasant', at, k, False, ((-40, -640), (150, -600)), ((140, -660), (250, -610)), ('fist', 'fist'), (.0, .0), tilt=6, head=dict(mouth=1.), seed=3102); s.part([(a[0] - 70, a[1], 1), (a[0], a[1] + 14), (a[0] + 70, a[1] - 4, 1), (a[0] + 84, a[1] + 120), (a[0] + 60, a[1] + 236), (a[0] + 6, a[1] + 214), (a[0] - 58, a[1] + 240), (a[0] - 84, a[1] + 130)], .08, 3., [([(a[0] - 30, a[1] + 20), (a[0] - 40, a[1] + 120), (a[0] - 30, a[1] + 210)], [.5, 2., .4]), ([(a[0] + 30, a[1] + 20), (a[0] + 44, a[1] + 130), (a[0] + 36, a[1] + 200)], [.5, 2., .4]), ([(a[0], a[1] + 30), (a[0] + 4, a[1] + 100)], [.5, 1.6, .4])], .28, 22)
    at = (1130, 1384); t = (at[0] - 40 * k, at[1] - 600 * k); one(s, 'minister1', at, k, True, ((-90, -600), (40, -560)), ((112, -600), (150, -640)), (('open', lambda: s.part([(t[0] - 150, t[1] - 16, 1), (t[0] + 60, t[1] - 26, 1), (t[0] + 64, t[1] + 16, 1), (t[0] - 146, t[1] + 30, 1)], .06, 2.6, [([(t[0] - 140, t[1] + 6 * i - 4), (t[0] + 56, t[1] + 6 * i - 14)], 1.) for i in range(4)], .2, 6), 0), 'open'), (.0, .1), tilt=10, seed=3103)
    s.pale = .8; pl.hut(s, 210, 1250, 420, 420); s.pale = .6; mounted(s, 'chauhan2', (1450, 1130), .32, True, legs='walk', seed=3104); mounted(s, 'chauhan2', (1330, 1110), .26, True, legs='walk', tone=.3, seed=3105); pl.drum(s, 1376, 1040, 26); pl.field(s, 1100, 1240, 460, 1300, 860, 10); far_(s, [1000, 990, 1004, 986, 1000, 990, 1004]); GR(s, 1394); foot_(s, (60, 860, 1590)); end(s, folder, 400, 63)
def hinduvat_truth_3(folder):
    """Two men on a bench tell the same story and shake their heads at each other; a third looks up at the rock."""
    s = Scene('hinduvat_truth_3', 3111); one(s, 'bard', (330, 1230), 1.0, False, ((-104, -250), (0, -190)), ((130, -300), (180, -390)), pose='sit', tilt=4, head=dict(mouth=1.), seed=3112); one(s, 'peasant', (790, 1230), .98, True, ((-104, -250), (0, -190)), ((130, -290), (190, -350)), pose='sit', tilt=4, head=dict(mouth=1., moustache='up', tone=.14), seed=3113); one(s, 'crew', (1230, 1384), .92, False, ((-104, -620), (-60, -500)), ((130, -700), (90, -880)), tilt=-14, seed=3114)
    s.part(pl.box(60, 1238, 1060, 1276), .2, 3.4, [([(90, 1256), (1030, 1258)], [.3, 1.6, .3])], .24, 16); [s.part(pl.box(x - 20, 1276, x + 20, 1386), .3, 3., (), .24, 8) for x in (130, 560, 990)]
    s.pale = .7; ranthambore(s, 960, 1720, 520, 1120, 36, 9); s.pale = .75; pl.mango(s, 120, 1200, 880); far_(s, [1050, 1040, 1054, 1036, 1050, 1040, 1054]); GR(s, 1396); foot_(s, (40, 1590)); end(s, folder)


# ---------------------------------------------------------------- the stone
def stone_story_1(folder):
    """Ulugh Khan and Nusrat Khan ride towards each other from two camps, and Hammir Dev Chauhan looks down on both."""
    s = Scene('stone_story_1', 3121); mounted(s, 'ulugh', (330, 1384), .74, False, hands=('open', 'reins'), legs='walk', tone=.24, hseed=8, seed=3122); mounted(s, 'nusrat', (1310, 1384), .74, True, near=((-150, -640), (-60, -500)), hands=('open', 'reins'), legs='walk', tone=.05, hseed=6, seed=3123)
    s.pale = .92; one(s, 'hammir', (820, 610), .46, False, ((-104, -620), (10, -510)), REST['far'], tilt=18, seed=3124); pl.wall(s, (520, 640), (1120, 640), 70, 70, 2, .16, 'round', 46, 3., 3); s.pale = .8; cliff(s, [(400, 1392, 1), (490, 1080), (480, 900), (540, 760), (520, 640, 1), (1120, 640, 1), (1110, 780), (1170, 920), (1150, 1080), (1250, 1392, 1)], .22); s.pale = .6
    pl.camp(s, 1160, 30, 440, 5, 90, seed=5, smoke=1); pl.camp(s, 1160, 1220, 1620, 5, 90, seed=8, smoke=1); far_(s, [980, 970, 984, 966, 980, 970, 984]); GR(s, 1394); foot_(s, (60, 820, 1590)); end(s, folder, 360, 64)
def stone_story_2(folder):
    """The messenger of Delhi, pale and very straight, holds his letter, and Hammir Dev Chauhan has risen from his seat."""
    s = Scene('stone_story_2', 3131); k = 1.0; at = (1030, 1384); c = (at[0] - 60 * k, at[1] - 610 * k); one(s, 'envoy13', at, k, True, ((-90, -610), (60, -590)), ((112, -600), (40, -560)), (('open', lambda: s.letter((c[0] - 60, c[1]), .0, 1.1), 0), 'open'), (.0, .0), tilt=-4, seed=3132); one(s, 'hammir', (470, 1384), 1.10, False, ((-120, -620), (-120, -480)), ((130, -640), (220, -560)), ('fist', 'open'), (.1, .0), step=.7, seed=3133)
    pl.seat(s, 210, 1384, 330, 150, saffron=0.); s.pale = .85; one(s, 'chauhan2', (1480, 1370), .88, True, ((-140, -640), (-60, -700)), REST['far'], seed=3134); s.pale = .7; s.part(pl.box(1290, 420, 1420, 1330), .34, 3.2, [([(1354, 440), (1354, 1310)], 1.8)] + [([(1300, y), (1410, y)], 1.6) for y in (640, 860, 1080)], .28, 16); frame(s, 1400, 400, 1340, 320, 40); s.pale = .6; halls(s, (90, 760)); s.pale = 1.; GR(s, 1396); end(s, folder)
def stone_story_3(folder):
    """Nusrat Khan rides along the gorge and points with his whip; high above, one man on the wall lifts his hand."""
    s = Scene('stone_story_3', 3141); k = .98; at = (520, 1384); w = saddle(at, k); p = (190, -870); h = V3(*w(*p)); mounted(s, 'nusrat', at, k, False, near=((-108, -622), (0, -620)), far=((170, -740), p), hands=('open', ('fist', lambda: s.P.b(sp([tuple(h + (-14, 12)), tuple(h + (70, -50)), tuple(h + (150, -70)), tuple(h + (190, -30))], 40), [6., 4., 2., .6], dry=0.) or s.P.ink(), 5)), turns=(.0, -.1), legs='walk', tone=.05, hseed=6, tilt=-4, seed=3142)
    s.pale = .8; one(s, 'chauhan', (1400, 380), .30, True, ((-104, -620), (-60, -500)), ((130, -720), (150, -880)), tilt=16, seed=3143); s.pale = .85; pl.wall(s, (1130, 420), (1660, 400), 60, 60, 2, .16, 'round', 44, 3., 3); cliff(s, [(1000, 1390, 1), (1060, 1180), (1030, 960), (1110, 760), (1090, 580), (1130, 420, 1), (1660, 400, 1), (1660, 1390, 1)], .24)
    s.pale = .5; pl.camp(s, 1130, 30, 900, 8, 70, seed=7, smoke=1); s.hill([(-40, 1130), (60, 960), (220, 860), (420, 900), (620, 980), (860, 1080), (980, 1130)], .12, 3., 20, 10, 6); s.pale = 1.; GR(s, 1394, 40, 1040); foot_(s, (60, 960)); end(s, folder, 300, 65)
def stone_story_4(folder):
    """Four men pull the ropes of a stone thrower, and a fifth looks along his thumb."""
    s = Scene('stone_story_4', 3151); X = ((830, 1384, .70), (990, 1390, .72), (1140, 1376, .70), (1290, 1386, .72)); top = (560 + 130 * 1.0, 1370 - 640)
    for i, (x, y, k) in enumerate(X):
        a, b_ = (x - 90 * k, y - 700 * k), (x - 60 * k, y - 560 * k); q = lambda a=a, b_=b_: pl.rope(s, [top, ((top[0] + a[0]) / 2, (top[1] + a[1]) / 2 + 14), a, b_, (b_[0] + 10, b_[1] + 150 * k)], 3.6); one(s, 'crew', (x, y), k, True, ((-20, -640), (60, -560)), ((70, -720), (90, -700)), (('fist', q, 4), 'fist'), (-.4, -.4), lean=-12, step=1.1, head=dict(tone=.02 + .06 * i, moustache=('up', 'down', 'thin', 'down')[i]), seed=3152 + i)
    at = (180, 1384); one(s, 'crew', at, .96, False, ((-104, -620), (-60, -500)), ((150, -720), (240, -850)), ('open', 'point'), (.1, -.3), head=dict(beard='short', age=1), seed=3157); thrower(s, 560, 1370, 1.0, False)
    s.pale = .8; pl.wall(s, (-20, 1400), (1660, 1400), 200, 200, 3, .18, 'round', 78, 3.2, 3); far_(s, [1010, 1000, 1014, 996, 1010, 1000, 1014]); end(s, folder, 340, 66)
def stone_truth_1(folder):
    """Nusrat Khan's grey horse stands with an empty saddle, and an officer holds it and looks up at the wall."""
    s = Scene('stone_truth_1', 3161); one(s, 'delhimail', (1030, 1384), 1.0, False, ((-150, -610), (-222, -560)), ((112, -620), (150, -510)), ('fist', 'open'), (.1, .1), tilt=-14, seed=3162); s.horse((420, 1380), .92, False, legs='stand', tone=.24, seed=6, cloth=True)
    s.pale = .85; [pl.sack(s, x, y, 90, 74, .10 + .04 * (i % 2)) for i, (x, y) in enumerate(((1260, 1390), (1360, 1392), (1460, 1388), (1560, 1392), (1310, 1330), (1410, 1332), (1520, 1330), (1380, 1272), (1480, 1270)))]; s.hill([(1140, 1400), (1230, 1250), (1340, 1130), (1500, 1070), (1660, 1050), (1660, 1400)], .2, 3.6, 24, 4, 5)
    s.pale = .7; pl.wall(s, (1080, 560), (1660, 540), 90, 90, 3, .16, 'round', 50, 3., 3); cliff(s, [(900, 1392, 1), (980, 1100), (1000, 860), (1070, 720), (1080, 560, 1), (1660, 540, 1), (1660, 1392, 1)], .20); s.pale = .5; pl.camp(s, 1120, 30, 880, 7, 70, seed=6, smoke=0); far_(s, [1030, 1020, 1034, 1016, 1030, 1020, 1034]); GR(s, 1394, 40, 1040); foot_(s, (60, 640)); end(s, folder)
def stone_truth_2(folder):
    """Amir Khusrau counts riders and writes; beside him another man writes down twenty times as many and nods."""
    s = Scene('stone_truth_2', 3171); k = 1.06
    for i, (w, x, z) in enumerate((('khusrau', 430, dict(tilt=-4)), ('historian', 1050, dict(tilt=18)))):
        at = (x, 1370); X = lambda a, b: (at[0] + a * k, at[1] + b * k); h = X(170, -222); s.P.b([(h[0] + 22, h[1] - 60), (h[0] + 6, h[1] + 4), (h[0] - 14, h[1] + 66)], [5., 3.6, 1.2], dry=0.); s.P.ink(); sh = [(*X(44, -168), 1), (*X(210, -176), 1), (*X(236, -60), 1), (*X(60, -50), 1)] if not i else [(*X(44, -168), 1), (*X(210, -176), 1), X(238, -80), X(262, 0), (*X(480, 12), 1), (*X(470, 34), 1), X(180, 34), X(84, -10), (*X(60, -80), 1)]
        s.part(sh, .0, 3., [([X(62 + 4 * j, -150 + 22 * j), X(130 + 4 * j, -152 + 22 * j), X(200 + 5 * j, -156 + 22 * j)], [.4, 1.8, .4]) for j in range(4 + 2 * i)] + [([X(270 + 30 * j, 10), X(266 + 30 * j, 26)], 1.4) for j in range(7 * i)], .18, 14); one(s, w, at, k, False, ((-90, -300), (30, -214)), ((130, -300), (170, -222)), ('open', 'fist'), (.1, .2), pose='sit', seed=3172 + i, **z)
    s.pale = .6; s.army(1080, 300, 1200, 10, 120, .3, flags=1, foot=0.); s.pale = 1.; s.dust(1010, 1130, .2); far_(s, [900, 890, 904, 886, 900, 890, 904]); GR(s, 1398); end(s, folder, 380, 67)
def stone_truth_3(folder):
    """Alauddin gets down from his horse before the rock, tired from the road, and has his tent put up."""
    s = Scene('stone_truth_3', 3181); one(s, 'alauddin', (790, 1384), 1.02, False, ((-150, -640), (-190, -560)), ((112, -620), (150, -500)), ('open', 'open'), (.1, .1), tilt=12, step=.5, seed=3182); s.horse((500, 1376), .80, True, legs='stand', tone=.34, seed=9, cloth=True)
    s.pale = .9; at = (1040, 1370); one(s, 'delhi', at, .72, False, ((-20, -660), (100, -720)), ((110, -660), (170, -640)), ('fist', 'fist'), (-.2, -.2), lean=-4, step=.9, seed=3183); one(s, 'timberman', (1480, 1376), .72, True, ((-60, -300), (50, -200)), ((130, -300), (180, -190)), ('fist', 'fist'), pose='kneel', lean=12, tilt=12, seed=3184); pl.rope(s, [(1115, 850), (1190, 650), (1250, 500)], 3.); pl.rope(s, [(1340, 1230), (1300, 800), (1262, 500)], 3.)
    s.pale = .85; pl.stick(s, (1254, 480), (1256, 1330), 9, .4); s.part([(1254, 500, 1), (1330, 760), (1420, 1040), (1470, 1310, 1), (1350, 1290), (1250, 1320), (1150, 1290), (1080, 1310, 1), (1140, 1040), (1200, 780)], .06, 3.4, [([(1254, 520), (1240 + 40 * i, 900), (1160 + 90 * i, 1290)], [.4, 2.2, .4]) for i in range(-1, 3)], .28, 40); s.pale = .6; ranthambore(s, 620, 1130, 760, 1100, 28, 9); far_(s, [1030, 1020, 1034, 1016, 1030, 1020, 1034]); GR(s, 1394); foot_(s, (60, 860, 1590)); end(s, folder)


# ---------------------------------------------------------------- the last gate
def lastgate_story_1(folder):
    """Alauddin stands before his tent on the hill and looks across a gorge into the eyes of Hammir Dev Chauhan on his wall."""
    s = Scene('lastgate_story_1', 3191); one(s, 'alauddin', (390, 1080), .86, False, ((-104, -620), (-40, -510)), REST['far'], seed=3192); one(s, 'hammir_mail', (1310, 1050), .84, True, ((-104, -620), (10, -510)), REST['far'], seed=3193)
    pl.wall(s, (1090, 1056), (1660, 1050), 40, 40, 1, .16, 'round', 76, 3.2, 3, slits=False); cliff(s, [(1050, 1450, 1), (1090, 1290), (1070, 1160), (1100, 1056, 1), (1660, 1050, 1), (1660, 1450, 1)], .26); bank(s, [(-20, 1450, 1), (-20, 1080), (240, 1076), (520, 1078), (600, 1130), (580, 1270), (630, 1370), (610, 1450, 1)])
    s.pale = .75; pl.pavilion(s, 130, 1070, 340, 480, flag=0); s.pale = .5; pl.forest(s, 1380, 600, 1090, 120, seed=5); s.pale = .45; s.ridge(np.linspace(0, s.W, 9), np.array([960, 950, 960, 930, 950, 940, 950, 930, 940.]), .10, 120, 7, 24); s.pale = 1.; end(s, folder, 380, 68)
def lastgate_story_2(folder):
    """A long row of men carries sandbags down into the gorge, and the first of them starts again where all is burnt."""
    s = Scene('lastgate_story_2', 3201); Q = [(1010, 1384, .74, 0), (740, 1270, .66, 1), (500, 1160, .58, 1), (300, 1070, .50, 1), (140, 1000, .43, 1)]
    for i, (x, y, k, up) in enumerate(Q):
        s.pale = 1. - .05 * i
        if up: pl.sack(s, x - 150 * k, y - 806 * k, 230 * k, 160 * k, .12); one(s, ('delhi', 'timberman')[i % 2], (x, y), k, False, ((-190, -740), (-150, -900)), ((112, -620), (150, -510)), ('open', 'open'), (.0, .1), lean=4, step=.9, tilt=12, seed=3202 + i)
        else: pl.sack(s, x + 210 * k, y - 330 * k, 210 * k, 170 * k, .12); one(s, 'delhi', (x, y), k, False, ((-20, -560), (170, -470)), ((130, -560), (250, -420)), ('open', 'open'), (.2, .2), lean=20, step=.8, tilt=14, seed=3202)
    s.pale = 1.; [pl.stick(s, (x, 1404), (x + dx, y), 9, .75) for x, dx, y in ((1310, 20, 1270), (1400, -26, 1230), (1480, 30, 1290))]; pl.heap(s, 1390, 1410, 330, 90, 18, .7); bank(s, [(-20, 1450, 1), (-20, 990), (140, 1000), (320, 1074), (520, 1164), (760, 1276), (940, 1370), (1120, 1410), (1200, 1450, 1)])
    s.pale = .6; [pl.smoke_(s, (x, 1290), 420, i, .16, .22) for i, x in enumerate((1330, 1460))]; s.pale = .75; pl.wall(s, (1180, 480), (1660, 460), 110, 110, 3, .16, 'round', 54, 3., 3); cliff(s, [(1130, 1300, 1), (1160, 1120), (1130, 940), (1190, 760), (1170, 600), (1180, 480, 1), (1660, 460, 1), (1660, 1300, 1)], .22); s.pale = 1.; far_(s, [900, 890, 904, 886, 900, 890, 904]); end(s, folder)
def lastgate_story_3(folder):
    """Hammir Dev Chauhan holds a lamp into an empty grain room, and behind him two generals look at each other."""
    s = Scene('lastgate_story_3', 3211); k = 1.04; at = (850, 1384); c = (at[0] + 250 * k, at[1] - 640 * k); one(s, 'hammir', at, k, False, ((-104, -620), (10, -510)), ((140, -610), (240, -620)), ('open', ('open', lambda: oillamp(s, c, 1.), 0)), (.1, .0), tilt=8, seed=3212)
    s.pale = .92; one(s, 'ranipal', (190, 1370), .92, False, ((-110, -600), (30, -560)), ((112, -610), (150, -500)), seed=3213); one(s, 'ratipal', (520, 1366), .92, True, ((-104, -620), (-60, -500)), ((112, -610), (40, -560)), seed=3214)
    s.pale = 1.; s.part([(1220, 1392, 1), (1210, 1350), (1250, 1330), (1330, 1340), (1380, 1318), (1430, 1350), (1440, 1390, 1)], .10, 3., [([(1240, 1360), (1320, 1364), (1400, 1350)], [.4, 2., .4]), ([(1380, 1322), (1390, 1360)], [.4, 1.8, .4])], .28, 14); s.pale = .9; s.part(pl.box(1010, 330, 1560, 1330), .80, 3., [([(1030, 1250), (1540, 1250)], [.3, 1.4, .3])], .1, 40); s.pale = .8; frame(s, 1285, 330, 1390, 550, 50); s.part(pl.box(-20, 250, 1660, 1330), .14, 2.6, (), .2, 60); s.pale = 1.; s.glow(c[0] + 30, c[1] - 30, 260, .6); GR(s, 1396); end(s, folder)
def lastgate_story_4(folder):
    """Muhammad Shah breaks his flat bread in two and gives the king the larger half."""
    s = Scene('lastgate_story_4', 3221); k = 1.08; a, b_ = (450, 1360), (1160, 1360); p, q = (a[0] + 290 * k, a[1] - 240 * k), (a[0] + 20 * k, a[1] - 160 * k)
    one(s, 'mshah_bare', a, k, False, ((-90, -250), (20, -170)), ((140, -240), (270, -230)), (('open', lambda: bread(s, (q[0] + 26, q[1] - 14), 40, -1), 0), ('open', lambda: bread(s, (p[0] + 20, p[1] - 10), 66, 1), 0)), (.1, .0), pose='sit', head=dict(mouth=.6), seed=3222); one(s, 'hammir', b_, k, True, ((-104, -250), (0, -190)), ((140, -250), (240, -200)), ('open', 'open'), (.1, .0), pose='sit', sword=False, tilt=4, seed=3223); pl.lamp(s, 1520, 1392, 420)
    s.pale = .7; pl.wall(s, (-20, 1250), (1660, 1250), 560, 560, 6, .24, 'round', 76, 3., 3); s.pale = 1.; s.night(.52, 1240, (1270, 240, 46), 40, [(1520, 960, 240)]); GR(s, 1398); end(s, folder)
def lastgate_truth_1(folder):
    """A merchant lays one grain of rice on a scale, and on the other side lie two grains of gold."""
    s = Scene('lastgate_truth_1', 3231); k = 1.12; at = (620, 1330); c = (at[0] + 306 * k, at[1] - 450 * k); one(s, 'grainman', at, k, False, ((-30, -300), (86, -222)), ((190, -400), (296, -450)), ('point', ('fist', lambda: scalepans(s, c, 1.), 5)), (.1, -.3), pose='sit', lean=4, tilt=14, seed=3232)
    s.part(pl.box(260, 1336, 1220, 1392), .2, 3.4, [([(290, 1362), (1190, 1364)], [.3, 1.6, .3])], .24, 16); s.pale = .85; pl.pot(s, 330, 1330, 50, .2); s.pale = .6; town(s, 1230, 1680, 1210, 190, 3, .10, 5, 2); pl.path(s, [(1330, 1210), (1350, 1280), (1390, 1330), (1440, 1430)], 60, 260); s.pale = .7; pl.awning(s, 560, 1250, 900, 760); s.pale = 1.; GR(s, 1398); end(s, folder, 300, 69)
def scalepans(s, c, k=1.):
    """Small scales: one white grain on the left, two golden ones on the right."""
    x, y = c; a, d = (x - 170 * k, y + 60 * k), (x + 170 * k, y + 40 * k)
    for q, n in ((a, 1), (d, 2)):
        m = (q[0], q[1] + 210 * k); [s.part([(m[0] - 13 + 26 * (j - (n - 1) / 2), m[1] - 6), (m[0] + 26 * (j - (n - 1) / 2), m[1] - 17), (m[0] + 15 + 26 * (j - (n - 1) / 2), m[1] - 8), (m[0] + 26 * (j - (n - 1) / 2), m[1] - 1)], 0., 2.2, (), .1, 3, .95 if n == 2 else 0.) for j in range(n)]
        s.part([(m[0] - 78 * k, m[1], 1), (m[0], m[1] + 8 * k), (m[0] + 78 * k, m[1], 1), (m[0] + 50 * k, m[1] + 32 * k), (m[0] - 50 * k, m[1] + 32 * k)], .4, 2.6, (), .3, 8); [s.P.f([q, (m[0] + v * 74 * k, m[1])], 1.6) for v in (-1, 1)]
    s.P.ink(); pl.stick(s, a, d, 6 * k, .5); s.P.b([(x, y), (x, y + 50 * k)], 2.4, dry=0.); s.P.ink()
def lastgate_truth_2(folder):
    """In the last night Hammir Dev Chauhan ties the sword belt of Muhammad Shah, and Virama strings his bow."""
    s = Scene('lastgate_truth_2', 3241); one(s, 'hammir_mail', (420, 1384), 1.04, False, ((-20, -590), (190, -500)), ((130, -590), (250, -510)), ('open', 'open'), (.0, .0), lean=8, tilt=14, seed=3242); one(s, 'mshah', (770, 1384), 1.02, True, ((-130, -640), (-190, -560)), ((150, -700), (110, -640)), ('open', 'open'), (.1, .1), sword=longsword, tilt=6, seed=3243)
    s.pale = .92; at = (1260, 1370); k = .96; c = (at[0] - 90 * k, at[1] - 560 * k); one(s, 'virama', at, k, True, ((-40, -620), (70, -700)), ((120, -600), (110, -440)), (('fist', lambda: bow(s, c, 720, True, k, -.18), 6), 'fist'), (.0, .0), lean=8, tilt=12, sword=False, seed=3244)
    s.pale = .7; hillfort(s, 60, 1640, 1200, 640, gate=1000, n=4); s.pale = 1.; s.night(.30, 1000, None, 14, [(1000, 960, 200)]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def lastgate_truth_3(folder):
    """Muhammad Shah, a clean cloth round his shoulder, sits upright before Alauddin and looks at him without fear."""
    s = Scene('lastgate_truth_3', 3251); one(s, 'mshah_bare', (440, 1384), 1.10, False, ((-104, -250), (0, -190)), ((112, -260), (170, -180)), pose='sit', over=shawl(.0), tilt=-4, seed=3252); one(s, 'alauddin', (1170, 1230), 1.06, True, ((-104, -250), (0, -190)), ((112, -260), (170, -180)), pose='sit', tilt=8, seed=3253); pl.seat(s, 1170, 1392, 560, 150, back=False); pl.lamp(s, 800, 1384, 330)
    s.pale = .8; spearman(s, 'delhimail', (1500, 1360), .84, True, seed=3254); s.pale = .75; pl.curtain(s, -20, 180, 300, 1330, 1, .16); pl.valance(s, -20, 1660, 230, 90, None, .1); [s.P.b([(x, 330), (x + 4, 1290)], [.4, 1.8, .4], dry=.4, tone=.4) for x in (330, 560, 1010, 1300)]; s.P.ink(); s.pale = 1.; s.glow(800, 1030, 330, .6); pl.carpet(s, 30, 1610, 1300, 1412, .03); end(s, folder)
def lastgate_truth_4(folder):
    """Rain falls on the open gate, and Alauddin stands under it alone with his hand held out to the drops."""
    s = Scene('lastgate_truth_4', 3261); s.pale = .8; pl.rain(s, 230, .18, 40, 1390, .5, 80); s.pale = 1.; one(s, 'alauddin', (520, 1384), 1.02, False, ((-104, -620), (-60, -500)), ((130, -640), (250, -650)), ('open', 'open'), (.1, .0), tilt=-6, seed=3262)
    s.pale = .85; pl.wall(s, (-20, 1392), (270, 1392), 1000, 1000, 9, .24, 'round', 80, 3.6, 3); frame(s, 520, 420, 1392, 420, 64); pl.wall(s, (770, 1392), (960, 1392), 1000, 1000, 9, .24, 'round', 80, 3.6, 4); s.part(pl.box(250, 300, 790, 366), .22, 3.4, (), .24, 20); s.pale = .5; within(s, s.x > 960, lambda: ranthambore(s, 1000, 1720, 560, 1130, 32, 9)); s.pale = .7; pl.splashes(s, 1396, 800, 1600); pl.path(s, [(1300, 1130), (1200, 1210), (1000, 1290), (760, 1430)], 40, 240); s.pale = .6; s.sky(300, .3, 5); s.sky(480, .24, 9); far_(s, [1060, 1050, 1064, 1046, 1060, 1050, 1064]); GR(s, 1396); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
