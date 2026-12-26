#!/usr/bin/env python3
"""Story drawings of Rani Durgavati of Garha: Baz Bahadur (about 1556) and the two days of Narrai (1564).

    OVER=1.5 python3 tools/blender/story_durgavati.py <folder> <names…>

Mail over a tucked-up sari, a pointed steel cap, her elephant: as the Akbarnama tells and shows it. No likeness of hers is known; the face is ours. She is never shown hurt."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3
from story_drawings import RIDGE, WHO, within, town
from story_ancient import one, held, bow, onelephant, turban, shawl, halls
from story_akbar import GR, foot_, end, bank, bundle, lute
from story_prithviraj import mounted, saddle, sleeper, hillfort
from story_hammir import frame, far_, spearman, opening


# ---------------------------------------------------------------- people
RF = dict(nose=.3, hook=.2, brow=.4, chin=.4, jaw=.2, mature=.2, skin=.2)
WHO.update(
    rani=dict(dress='sari', mail=True, coat=.20, skirt=.03, jewel=False, belt=True, sword=True, head=dict(hat='veil', moustache=None, saffron=.5, tone=0., face=dict(RF, helm=1))),
    gond=dict(dress='dhoti', skirt=.06, jewel=False, quiver=True, head=dict(hat=turban(0, False), moustache='thin', tone=.05, face=dict(skin=.8))),
    gondspear=dict(dress='dhoti', skirt=.16, jewel=False, shield=True, head=dict(hat=turban(0, False), moustache='down', tone=.16, face=dict(skin=.7))),
    villager=dict(dress='sari', coat=.14, skirt=.10, jewel=False, head=dict(hat='veil', moustache=None, tone=.06)),
    baz=dict(coat=.08, skirt=.05, pattern=(40, .9), sash=.4, braids=False, head=dict(hat='wound', moustache='thin', beard='short', tone=.0, face=dict(nose=.3, hook=-.1, brow=-.2, chin=.2, jaw=-.7, eye=.4, mature=-.7, skin=-.4))),
    malwa=dict(coat=.18, skirt=.10, plain=True, belt=True, braids=False, sash=.0, head=dict(hat='helmet_wound', moustache='down', tone=.06, face=dict(skin=.1))),
    writer=dict(dress='kilt', coat=.05, skirt=.05, plain=True, sash=None, braids=False, hem=None, leg=.30, head=dict(hat='bare', moustache=None, face=dict(nose=.1, hook=.0, brow=-.1, chin=.2, jaw=.1, mature=.0, skin=.3))),
    adhar=dict(coat=.02, skirt=.02, plain=True, sash=.0, braids=False, head=dict(hat=turban(0, False), moustache='down', beard='full', age=1, tone=.02, face=dict(nose=.6, hook=.5, brow=.5, chin=.1, jaw=-.5, mature=1., skin=.3))),
    birnarayan=dict(coat=.18, mail=True, skirt=.04, sash=.5, belt=True, sword=True, head=dict(hat='wound', moustache=None, saffron=.4, tone=0., face=dict(nose=.2, hook=.1, brow=.2, chin=.2, jaw=-.4, mature=-1., skin=.2))),
    officer1=dict(coat=.08, skirt=.05, plain=True, belt=True, sash=.0, braids=False, sword=True, head=dict(hat='wound', moustache='up', age=1, tone=.08, face=dict(nose=.1, hook=.4, brow=.7, chin=.4, jaw=.9, mature=.8, skin=.4))),
    officer2=dict(coat=.18, skirt=.08, belt=True, sash=.0, sword=True, head=dict(hat='wound', moustache='down', tone=.16, face=dict(nose=.7, hook=.2, brow=.2, chin=.1, jaw=-.6, mature=.2, skin=.6))),
    officer3=dict(coat=.04, skirt=.12, studs=True, belt=True, sash=.0, head=dict(hat='wound', moustache='thin', tone=.02, face=dict(nose=-.2, hook=.0, brow=.3, chin=.5, jaw=.4, mature=-.5, skin=.3))),
    abulfazl=dict(coat=.05, skirt=.04, sash=.0, braids=False, head=dict(hat='mughal', moustache='down', tone=.05, face=dict(nose=.0, hook=.0, brow=.0, chin=.3, jaw=1.5, mature=.3, skin=-.4))),
    asaf=dict(coat=.24, mail=True, skirt=.10, belt=True, sash=.0, sword=True, head=dict(hat='mughal', moustache='down', beard='short', tone=.12, face=dict(nose=.5, hook=.6, brow=.6, chin=.4, jaw=.5, mature=.5, skin=-.1))))
REST_ = ((112, -620), (140, -500))
def rani(s, at, k, flip=False, near=((-104, -620), (-40, -510)), far=REST_, hands=('open', 'open'), turns=(.1, .1), helm=True, **z):
    h = z.pop('head', {}); return one(s, 'rani', at, k, flip, near, far, hands, turns, head={**h, 'face': dict(RF, helm=1 if helm else 0)}, **z)
def helmet_(s, c, k=1.):
    """Her steel cap, put down or held."""
    x, y = c; s.part([(x - 74 * k, y, 1), (x - 66 * k, y - 60 * k), (x - 20 * k, y - 104 * k), (x, y - 122 * k, 1), (x + 20 * k, y - 104 * k), (x + 66 * k, y - 60 * k), (x + 74 * k, y, 1), (x, y + 10 * k)], .26, 3., [([(x - 40 * k, y - 12 * k), (x - 14 * k, y - 100 * k)], [.4, 1.5, .4]), ([(x + 40 * k, y - 12 * k), (x + 14 * k, y - 100 * k)], [.4, 1.5, .4])], .3, 14, 0, deco=lambda: band(s.P, [(x - 70 * k, y - 12 * k), (x, y - 4 * k), (x + 70 * k, y - 12 * k)], 8 * k, 14 * k, m='stud')); s.P.b([(x, y - 120 * k), (x, y - 158 * k)], [4., .5], dry=.1); s.P.ink()
def gonds(s, L, seed):
    """Foot soldiers: (x, y, k, flip, bow or spear)."""
    for i, (x, y, k, fl, w) in enumerate(L):
        m = dict(moustache=('thin', 'down', None, 'up')[i % 4], tone=(.03, .16, .08)[i % 3])
        if w == 'bow': f = ((146, -630), (176, -772)); one(s, 'gond', (x, y), k, fl, ((-104, -620), (-60, -500)), f, ('open', held(s, (x, y), k, fl, f, 760)), (.1, -.1), head=m, seed=seed + i)
        else: one(s, 'gondspear', (x, y), k, fl, ((-124, -620), (-150, -740)), ((104, -630), (140, -510)), (('spear', 300, .0), 'open'), (.2, .1), head=m, seed=seed + i)
def roundhut(s, x, y, w, h, tone=.10):
    """A round hut of mud under a cone of grass."""
    r = w * .40; s.part([(x, y - h, 1), (x + w * .28, y - h * .74), (x + w * .56, y - h * .46, 1), (x + w * .28, y - h * .41), (x, y - h * .40), (x - w * .28, y - h * .41), (x - w * .56, y - h * .46, 1), (x - w * .28, y - h * .74)], .14, 3.4, [([(x + w * .03 * t, y - h * .96), (x + w * .26 * t, y - h * .70), (x + w * .50 * t, y - h * .45)], [.4, 2., .5]) for t in np.linspace(-1, 1, 15)] + [([(x - w * .3 * q, y - h * (1 - .56 * q) - 4), (x, y - h * (1 - .60 * q)), (x + w * .3 * q, y - h * (1 - .56 * q) - 4)], [.4, 1.2, .4]) for q in (.4, .7)], .26, 26)
    s.part([(x - w * .10, y - h * .34, 1), (x, y - h * .37), (x + w * .10, y - h * .34, 1), (x + w * .10, y, 1), (x - w * .10, y, 1)], .72, 2.6, (), .1, 10); s.part([(x - r, y - h * .44, 1), (x + r, y - h * .44, 1), (x + r, y, 1), (x, y + 10), (x - r, y, 1)], tone, 3.2, [([(x - r + 20, y - h * .12), (x - w * .14, y - h * .11)], [.4, 1.3, .4]), ([(x + w * .14, y - h * .11), (x + r - 20, y - h * .12)], [.4, 1.3, .4])], .26, 40)


# ---------------------------------------------------------------- Baz Bahadur
def bazbahadur_story_1(folder):
    """Rani Durgavati stands before a round hut and speaks with an old village woman, eye to eye."""
    s = Scene('bazbahadur_story_1', 5001); rani(s, (560, 1384), 1.02, far=((112, -620), (190, -560)), helm=False, seed=5002); one(s, 'villager', (1010, 1384), .96, True, ((-90, -610), (30, -540)), ((112, -620), (170, -600)), ('open', 'open'), (.1, -.2), head=dict(age=1), seed=5003)
    s.pale = .8; roundhut(s, 1370, 1290, 520, 560); s.pale = .85; one(s, 'boy', (210, 1330), .50, False, dress='dhoti', skirt=.08, seed=5004); s.pale = .5; pl.forest(s, 1110, 40, 1100, 90, seed=5); s.hill([(-40, 1100), (160, 930), (380, 880), (620, 960), (860, 900), (1060, 980), (1200, 1100)], .12, 3., 40, 14, 5); s.pale = 1.; GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 380, 91)
def bazbahadur_story_2(folder):
    """Baz Bahadur plays a string instrument in the saddle and does not look at the wooded hills before him."""
    s = Scene('bazbahadur_story_2', 5011); at = (560, 1384); k = 1.0; w = saddle(at, k); c = w(10, -590); mounted(s, 'baz', at, k, False, near=((-120, -640), (10, -590)), far=((140, -650), (226, -700)), hands=('open', ('fist', lambda: lute(s, c, -.42, .62), 4)), turns=(.2, -.5), legs='walk', tone=.05, hseed=6, tilt=12, reins=False, head=dict(mouth=.6), seed=5012)
    s.pale = .6; s.army(1150, 40, 430, 8, 100, .28, flags=2, foot=0.); s.pale = .65; pl.forest(s, 1190, 1080, 1640, 110, seed=6); s.hill([(960, 1190), (1080, 980), (1220, 800), (1380, 720), (1540, 700), (1680, 740), (1680, 1190)], .16, 3.2, 40, 14, 5); s.pale = 1.; far_(s, [1050, 1040, 1054, 1036, 1050, 1040, 1054]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 380, 92)
def bazbahadur_story_3(folder):
    """A farmer takes his bow down from the wall, and his wife hands him a bag of food; the Rani waits outside on her elephant."""
    s = Scene('bazbahadur_story_3', 5021); k = .98; at = (420, 1384); f = ((-150, -700), (-170, -850)); c = (at[0] - 170 * k, at[1] - 850 * k); one(s, 'gond', at, k, False, f, ((130, -600), (220, -560)), (('fist', lambda: bow(s, c, 640, True, k, .12), 6), 'open'), (-.1, .1), quiver=False, seed=5022); bundle(s, 420 + 268 * k, 1384 - 520 * k, 56); one(s, 'villager', (900, 1384), .92, True, ((-20, -620), (150, -560)), ((130, -620), (220, -580)), ('open', 'open'), (.1, .1), seed=5023)
    s.pale = .85; onelephant(s, (1360, 1250), .30, 'rani', flip=True, driver='gond', legs='stand', m=.68, seed=5024, near=((-70, -260), (30, -200)), hands=('open', 'open')); s.pale = .7; [one(s, 'gond', (x, y), q, True, step=1., seed=5026 + i) for i, (x, y, q) in enumerate(((1120, 1130, .16), (1190, 1116, .14)))]; s.pale = .8; pl.stick(s, (1040, 1392), (1040, 470), 16, .3); pl.stick(s, (60, 480), (1090, 470), 16, .3); s.part([(-20, 330, 1), (1130, 330, 1), (1180, 470, 1), (-20, 480, 1)], .14, 3.2, [([(60 + 74 * i, 336), (70 + 78 * i, 470)], [.5, 1.8, .5]) for i in range(14)], .26, 20)
    s.part(pl.box(-20, 480, 700, 1330), .07, 2.4, (), .2, 60); s.pale = .5; pl.forest(s, 1110, 1080, 1620, 100, seed=5); s.pale = 1.; GR(s, 1396); end(s, folder)
def bazbahadur_truth_1(folder):
    """Gond archers kneel behind trees above a pass, and one lifts his hand for silence."""
    s = Scene('bazbahadur_truth_1', 5031); at = (360, 1130); k = .92; f = ((130, -310), (190, -320)); one(s, 'gond', at, k, False, ((-150, -560), (-120, -720)), f, ('open', held(s, at, k, False, f, 640)), (-.1, -.1), pose='kneel', tilt=6, seed=5032); at = (690, 1140); one(s, 'gond', at, .84, False, ((-104, -330), (20, -280)), f, ('open', held(s, at, .84, False, f, 640)), (.1, -.1), pose='kneel', tilt=16, head=dict(tone=.2, moustache='down'), seed=5033)
    s.pale = .95; pl.teak(s, 160, 1140, 1000); pl.bush(s, 560, 1150, 60, 60); pl.bush(s, 860, 1150, 70, 80); s.pale = 1.; bank(s, [(-20, 1450, 1), (-20, 1136), (400, 1130), (860, 1144), (960, 1230), (930, 1330), (990, 1450, 1)]); s.pale = .7; [mounted(s, 'malwa', (x, y), q, True, legs='walk', tone=t, seed=5034 + i) for i, (x, y, q, t) in enumerate(((1130, 1390, .22, .06), (1260, 1330, .19, .3), (1370, 1270, .16, .1)))]; s.army(1230, 1400, 1600, 7, 44, .4, flags=1, foot=0., flip=True)
    pl.path(s, [(1640, 1130), (1520, 1190), (1360, 1260), (1180, 1340), (1040, 1440)], 40, 170); s.pale = .55; s.hill([(960, 1160), (1060, 900), (1180, 700), (1320, 640), (1480, 700), (1660, 900), (1660, 1160)], .15, 3.2, 40, 16, 5); s.pale = 1.; end(s, folder, 300, 93)
def bazbahadur_truth_2(folder):
    """Baz Bahadur rides away alone with a loose turban and looks back once."""
    s = Scene('bazbahadur_truth_2', 5041); at = (860, 1384); k = .98;
    mounted(s, 'baz', at, k, False, near=((-108, -622), (0, -600)), hands=('open', 'reins'), legs='walk', tone=.05, hseed=6, look_back=True, sash=.4, head=dict(hat=loose), seed=5042); s.dust(1260, 1384, .24); s.pale = .6; s.hill([(-40, 1140), (80, 900), (240, 760), (400, 740), (540, 860), (660, 1140)], .16, 3.2, 26, 12, 5); s.hill([(980, 1140), (1080, 940), (1240, 800), (1420, 760), (1600, 860), (1680, 1000), (1680, 1140)], .16, 3.2, 26, 12, 8); s.pale = 1.; far_(s, [1080, 1072, 1084, 1068, 1080, 1072, 1084]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def loose(s, H, tone, saffron, lw, b, f):
    """A turban that has come undone: its end hangs down behind."""
    s.part([(500, 610, 1), (440, 620), (400, 740), (330, 900), (300, 1080), (250, 1200, 1), (330, 1216, 1), (390, 1090), (420, 930), (490, 770), (540, 660, 1)], .02, lw * .9, [([(500, 640), (430, 780), (360, 960), (300, 1200)], [.5, 2., .4]), ([(520, 650), (460, 800), (400, 980), (330, 1200)], [.4, 1.4, .3])], .24, 14, 0, H)
    s.part([(520, 680), (456, 590), (440, 470), (500, 350), (640, 286), (780, 296), (866, 370), (890, 450), (866, 528), (770, 508), (660, 540), (580, 610)], tone, lw, [([(456, 520), (580, 420), (740, 380), (884, 420)], [.6, 2.4, .6]), ([(500, 640), (600, 520), (740, 460), (880, 480)], [.6, 2.2, .6]), ([(480, 420), (600, 330), (760, 310)], [.5, 1.8, .4]), ([(560, 320), (640, 420), (780, 500)], [.4, 1.8, .4])], .2, 18, saffron, H)
def bazbahadur_truth_3(folder):
    """A writer of our own time spreads three stones on a map for three attacks and smiles."""
    s = Scene('bazbahadur_truth_3', 5051); k = 1.06; at = (520, 1384); [s.part([(x - 34, y, 1), (x - 26, y - 34), (x + 6, y - 44), (x + 34, y - 20), (x + 36, y, 1), (x, y + 6)], t, 2.8, (), .3, 12) for x, y, t in ((880, 902, .3), (1070, 924, .14), (1230, 890, .4))]
    one(s, 'writer', at, k, False, ((-10, -615), (95, -505)), ((200, -620), (300, -510)), ('open', 'open'), (.0, .1), lean=10, tilt=16, barearms=True, head=dict(mouth=1.), seed=5052); s.part([(620, 910, 1), (1350, 890, 1), (1440, 980, 1), (660, 1006, 1)], .0, 3., [([(720, 940), (880, 970), (1030, 930), (1220, 960), (1390, 930)], [.6, 1.8, .6]), ([(780, 920), (850, 950), (820, 990)], [.5, 1.4, .5]), ([(1110, 910), (1170, 980)], [.5, 1.4, .5])], .14, 14); s.part([(500, 996, 1), (1520, 980, 1), (1540, 1020, 1), (490, 1038, 1)], .22, 3.4, [([(540, 1016), (1500, 1002)], [.3, 1.5, .3])], .26, 10); [s.part(pl.box(x - 18, 1020, x + 18, 1392), .3, 3., (), .24, 8) for x in (700, 1460)]
    s.pale = .4; hillfort(s, 1000, 1500, 560, 90, None, 3); s.hill([(860, 800), (960, 640), (1080, 560), (1260, 556), (1440, 560), (1560, 660), (1640, 800)], .14, 2.8, 26, 10, 5); s.pale = 1.; GR(s, 1398); end(s, folder)
def bazbahadur_truth_4(folder):
    """Rani Durgavati and her son look from a hill at strange new flags on the border."""
    s = Scene('bazbahadur_truth_4', 5061); rani(s, (330, 1090), .88, far=((112, -620), (180, -540)), tilt=8, seed=5062); one(s, 'birnarayan', (640, 1096), .72, False, ((-104, -620), (-60, -500)), ((130, -700), (90, -850)), tilt=8, sword=False, mail=False, coat=.08, seed=5063); bank(s, [(-20, 1450, 1), (-20, 1090), (260, 1086), (700, 1096), (840, 1150), (830, 1270), (920, 1370), (940, 1450, 1)])
    s.pale = .7; [s.flag((x, 1240), (x, 1240 - h), 60, t) for x, h, t in ((1080, 170, .4), (1210, 190, .2), (1340, 180, .4), (1470, 170, .2))]; pl.camp(s, 1240, 1030, 1600, 5, 50, seed=5, smoke=0); pl.path(s, [(1640, 1130), (1500, 1190), (1300, 1290), (1060, 1430)], 16, 110); s.pale = .5; pl.forest(s, 1120, 900, 1640, 60, seed=7); s.hill([(860, 1120), (1000, 960), (1160, 900), (1340, 950), (1500, 890), (1660, 940), (1660, 1120)], .12, 3., 30, 10, 5); s.pale = 1.; end(s, folder, 360, 94)


# ---------------------------------------------------------------- Narrai, the first day
def narrai_story_1(folder):
    """Rani Durgavati counts the men on the square before her palace, and it does not take long."""
    s = Scene('narrai_story_1', 5071); rani(s, (340, 1384), 1.04, far=((130, -640), (250, -620)), hands=('open', 'point'), turns=(.1, .0), tilt=4, seed=5072); s.pale = .92; one(s, 'officer1', (850, 1370), .92, True, tilt=6, seed=5073)
    for i, (x, y, k, w) in enumerate(((1045, 1330, .56, 'spear'), (1190, 1330, .56, 'bow'), (1354, 1330, .56, 'spear'), (1492, 1330, .56, 'bow'), (1120, 1240, .46, 'bow'), (1262, 1240, .46, 'spear'), (1424, 1240, .46, 'bow'))): s.pale = .92 - .08 * (y < 1300); j = ((-124, -620), (-150, -765)); one(s, 'gond', (x, y), k, True, j, ((104, -630), (140, -510)), (held(s, (x, y), k, True, j, 560), 'open'), (.0, .1), head=dict(moustache='thin', tone=.03), seed=5074 + i) if w == 'bow' else gonds(s, ((x, y, k, True, w),), 5074 + i)          # the bow stands in the near hand, where the next man does not hide it
    s.pale = .6; pl.wall(s, (900, 1150), (1660, 1150), 170, 170, 5, .14, 'round', 50, 2.8, 4); s.pale = 1.; s.dust(1010, 1100, .24); far_(s, [990, 980, 994, 976, 990, 980, 994]); GR(s, 1398); end(s, folder, 360, 95)
def narrai_story_2(folder):
    """Old Adhar lifts both hands to ask her to wait, and Rani Durgavati puts on her helmet."""
    s = Scene('narrai_story_2', 5081); rani(s, (470, 1384), 1.04, near=((-190, -760), (-96, -930)), far=((180, -760), (100, -930)), turns=(-.1, .1), tilt=2, seed=5082); one(s, 'adhar', (950, 1384), .98, True, ((-120, -640), (30, -700)), ((130, -640), (230, -700)), ('open', 'open'), (-.5, -.6), lean=5, tilt=6, seed=5083); s.pale = .8; s.elephant((1420, 1330), .38, True, legs='stand'); s.pale = .6; pl.wall(s, (-20, 1290), (1660, 1290), 330, 330, 6, .13, 'round', 60, 2.8, 4); s.pale = 1.; GR(s, 1398); end(s, folder)
def narrai_story_3(folder):
    """Rani Durgavati stands on a rock above a narrow gorge and shows its width with her two hands."""
    s = Scene('narrai_story_3', 5091); rani(s, (330, 1030), .90, near=((-20, -640), (110, -600)), far=((160, -660), (270, -650)), turns=(-1.1, -1.3), tilt=12, seed=5092); s.pale = .95; gonds(s, ((110, 1024, .74, False, 'spear'), (815, 1040, .70, True, 'bow')), 5093); s.pale = 1.; bank(s, [(-20, 1450, 1), (-20, 1030), (340, 1024), (820, 1040), (880, 1140), (850, 1270), (910, 1370), (900, 1450, 1)], .24)
    s.pale = .8; bank(s, [(1180, 1450, 1), (1170, 1330), (1220, 1190), (1190, 1060), (1260, 940), (1440, 890), (1660, 880), (1660, 1450, 1)], .22, 8); s.pale = .6; pl.water(s, 1330, 1410, 900, 1180, .16, 16); pl.path(s, [(1060, 1010), (1010, 1100), (1060, 1200), (1030, 1330)], 16, 60); s.hill([(800, 1010), (900, 800), (1020, 700), (1100, 760), (1180, 900), (1240, 1010)], .14, 3., 22, 10, 5); s.pale = .5; s.ridge(np.linspace(0, s.W, 9), np.array([860, 850, 830, 800, 790, 770, 740, 760, 740.]), .08, 60, 7, 20); s.pale = 1.; end(s, folder, 300, 96)
def narrai_story_4(folder):
    """A great cannon is stuck in the mud of a road, and ten men push."""
    s = Scene('narrai_story_4', 5101); pl.rain(s, 90, .2, 40, 1390, .4, 60)
    for i, (x, y, k) in enumerate(((530, 1384, .74), (385, 1390, .76), (245, 1380, .73), (110, 1388, .74))): one(s, ('mughal_mail', 'driver')[i % 2], (x, y), k, False, *((((90, -625), (128, -478)), ((235, -575), (275, -480))) if not i else (((40, -540), (190, -380)), ((150, -540), (240, -400)))), ('open', 'open'), (.0, .0), lean=20 if i else 28, step=1.3, tilt=-4, seed=5102 + i)          # the first man has one hand on the breech, one on the wheel
    pl.cannon(s, 880, 1410, 2.2, False, .10); s.pale = .92; R = lambda *p: (lambda: pl.rope(s, p, 5.)); [one(s, ('driver', 'mughal')[i % 2], (x, y), .78, True, ((-20, -560), (160, -500)), ((130, -560), (230, -500)), ((('fist', R((1384, 1014), (1412, 1011), (1520, 1016), (1660, 1036)), 5), ('fist', R((1316, 1004), (1359, 1016), (1386, 1014)), 5)), (('fist', R((1243, 993), (1272, 991), (1318, 1005)), 5), ('fist', R((1172, 1086), (1190, 1036), (1219, 996), (1246, 992)), 5)))[i], (.1, .1), lean=-14, step=1.3, seed=5106 + i) for i, (x, y) in enumerate(((1560, 1390), (1420, 1370)))]
    s.pale = .8; [one(s, 'driver', (x, y), .62, False, *((((120, -660), (190, -525)), ((285, -640), (325, -505))) if not i else (((40, -640), (190, -600)), ((150, -640), (240, -610)))), lean=16 if i else 22, step=1.2, seed=5109 + i) for i, (x, y) in enumerate(((719, 1290), (560, 1240), (420, 1246), (290, 1240)))]; s.pale = .6; s.sky(320, .32, 5); s.sky(470, .26, 9); s.pale = .5; pl.forest(s, 1090, 40, 1610, 80, seed=7); s.pale = 1.; GR(s, 1400); end(s, folder)
def narrai_truth_1(folder):
    """Rani Durgavati rides out on her elephant, and foot soldiers walk on both sides of its great feet."""
    s = Scene('narrai_truth_1', 5111); gonds(s, ((220, 1396, .56, False, 'spear'), (1510, 1396, .56, False, 'bow')), 5112); onelephant(s, (632, 1376), .94, 'rani', driver='gond', legs='walk', m=.68, seed=5114, near=((-58, -205), (72, -185)), far=((140, -212), (250, -285)), hands=('open', 'open'), turns=(.1, .0)); s.pale = .9; gonds(s, ((900, 1350, .50, False, 'spear'), (80, 1350, .50, False, 'bow')), 5116)
    s.pale = .5; pl.forest(s, 1150, 40, 1610, 80, seed=5); s.hill([(-40, 1150), (120, 940), (320, 860), (560, 940), (800, 1010), (1040, 930), (1260, 840), (1460, 880), (1680, 980), (1680, 1150)], .13, 3., 44, 14, 5); s.pale = 1.; GR(s, 1400); end(s, folder)
def narrai_truth_2(folder):
    """Rani Durgavati holds one open hand low, and behind the rocks all bows wait for it."""
    s = Scene('narrai_truth_2', 5121); rani(s, (300, 1110), .90, far=((130, -560), (240, -430)), turns=(.1, .15), tilt=10, seed=5122)
    for i, (x, y, k) in enumerate(((620, 1110, .74), (850, 1130, .70), (1060, 1150, .66))): f = ((130, -310), (190, -320)); s.pale = .96 - .04 * i; one(s, 'gond', (x, y), k, False, ((-104, -330), (20, -280)), f, ('open', held(s, (x, y), k, False, f, 600)), (.1, -.1), pose='kneel', tilt=6, look_back=True, head=dict(moustache=('thin', 'down', 'up')[i], tone=(.04, .16, .1)[i]), seed=5123 + i)
    s.pale = 1.; bank(s, [(-20, 1450, 1), (-20, 1110), (500, 1108), (1180, 1150), (1230, 1240), (1190, 1340), (1260, 1450, 1)], .24); s.pale = .7; [mounted(s, 'mughal', (x, y), q, True, legs='walk', tone=t, seed=5127 + i) for i, (x, y, q, t) in enumerate(((1400, 1390, .20, .06), (1510, 1330, .17, .3), (1590, 1270, .15, .1)))]; s.pale = .55; s.hill([(1160, 1250), (1240, 1000), (1340, 800), (1470, 720), (1660, 700), (1660, 1250)], .16, 3.2, 30, 14, 5); s.pale = 1.; far_(s, [1010, 1000, 1014, 996, 960, 940, 930]); end(s, folder, 340, 97)
def narrai_truth_3(folder):
    """By the fire Rani Durgavati points into the dark, and not one of her officers lifts his eyes."""
    s = Scene('narrai_truth_3', 5131); rani(s, (470, 1384), 1.02, True, ((-104, -620), (-40, -510)), ((150, -700), (280, -720)), ('open', 'point'), (.1, .0), helm=False, tilt=2, seed=5132)
    pl.fire(s, (700, 1396), .8)
    for i, (w, x, y, k) in enumerate((('officer1', 940, 1340, .90), ('officer2', 1210, 1350, .90), ('officer3', 1470, 1340, .88))): one(s, w, (x, y), k, True, ((-104, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', tilt=30, sword=False, seed=5133 + i)
    s.pale = .8; one(s, 'birnarayan', (1080, 1220), .56, True, tilt=8, seed=5137); s.pale = 1.; s.night(.52, 1120, None, 40, [(700, 1250, 280)]); s.pale = .8; [pl.fire(s, (x, 1130 + 4 * (i % 2)), .12) for i, x in enumerate(range(50, 330, 46))]; s.pale = 1.; far_(s, [1110, 1100, 1114, 1096, 1110, 1100, 1114]); GR(s, 1398); end(s, folder)
def narrai_truth_4(folder):
    """Abul Fazl stops writing, looks at his own page and leaves the sentence as it is."""
    s = Scene('narrai_truth_4', 5141); k = 1.16; at = (640, 1330); X = lambda a, b: (at[0] + a * k, at[1] + b * k); h = X(250, -206); s.P.b([(h[0] + 40, h[1] - 64), (h[0] + 6, h[1] + 4), (h[0] - 10, h[1] + 40)], [5., 3.6, 1.2], dry=0.); s.P.ink(); s.part([(*X(80, -176), 1), (*X(254, -186), 1), (*X(276, -60), 1), (*X(96, -48), 1)], .0, 3., [([X(100 + 5 * j, -154 + 22 * j), X(170 + 5 * j, -158 + 22 * j), X((236 if j < 4 else 170) + 5 * j, -160 + 22 * j)], [.4, 1.8, .4]) for j in range(5)], .18, 14)
    one(s, 'abulfazl', at, k, False, ((-100, -205), (34, -160)), ((108, -205), (216, -206)), ('open', 'fist'), (.1, .1), pose='sit', tilt=20, big=.172, seed=5142); pl.bolster(s, 330, 1310, 190, 250, .12); pl.seat(s, 620, 1392, 900, 74, back=False); s.pale = .9; [s.part([(1160 + 8 * i, 1300 - 26 * i, 1), (1390 + 8 * i, 1296 - 26 * i, 1), (1392 + 8 * i, 1318 - 26 * i, 1), (1162 + 8 * i, 1324 - 26 * i, 1)], (.3, .1, .5)[i % 3], 2.6, (), .2, 5) for i in range(4)]; pl.pot(s, 1480, 1330, 34, .4); s.part(pl.box(1120, 1326, 1540, 1390), .2, 3.2, (), .26, 16); s.pale = .7; opening(s, 1240, 940, 220, 520, 'cusp', lambda: (town(s, 1000, 1480, 930, 110, 5, .08, 4, 2), far_(s, [700, 690, 704, 686, 700, 690, 704]))); s.pale = 1.; GR(s, 1398); end(s, folder)


# ---------------------------------------------------------------- Narrai, the evening and the second day
def narrai2_story_1(folder):
    """Rani Durgavati sits among her officers, helmet on her knee, and nobody speaks."""
    s = Scene('narrai2_story_1', 5151); k = 1.04; at = (470, 1340); helmet_(s, (at[0] + 176 * k, at[1] - 98 * k), .9); rani(s, at, k, near=((-90, -260), (20, -190)), far=((130, -290), (180, -220)), turns=(.1, .3), pose='sit', sword=False, helm=False, tilt=8, seed=5152)
    for i, (w, x, y, q, fl) in enumerate((('officer2', 150, 1290, .74, False), ('officer1', 1090, 1350, .92, True), ('officer3', 1400, 1330, .88, True))): s.pale = .94; one(s, w, (x, y), q, fl, ((-104, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', tilt=20, sword=False, seed=5153 + i)
    s.pale = 1.; pl.fire(s, (800, 1392), .9); s.night(.48, 1110, (1300, 260, 44), 40, [(800, 1240, 300)]); far_(s, [1090, 1060, 1000, 1040, 1080, 1000, 960]); GR(s, 1398); end(s, folder)
def narrai2_story_2(folder):
    """An officer rubs his eyes and points at the sleeping men; Rani Durgavati listens for the wheels of the cannon."""
    s = Scene('narrai2_story_2', 5161); rani(s, (440, 1330), 1.0, True, ((-104, -620), (-40, -510)), ((120, -690), (60, -830)), ('open', 'open'), (.1, .0), helm=False, tilt=-2, seed=5162); one(s, 'officer2', (900, 1330), .96, True, ((-150, -640), (-260, -560)), ((150, -700), (50, -858)), ('point', 'open'), (.2, .1), tilt=10, seed=5163)
    s.pale = .95; [sleeper(s, (x, y), q, sd, flip=fl) for x, y, q, sd, fl in ((1290, 1386, .82, 5, False), (1330, 1270, .66, 8, True))]; s.pale = .6; pl.path(s, [(60, 1110), (160, 1160), (120, 1250), (220, 1420)], 14, 150); s.pale = 1.; s.night(.52, 1110, None, 44, [(1180, 1180, 160)]); far_(s, [1090, 1040, 1080, 1090, 1070, 1000, 1040]); GR(s, 1400); end(s, folder)
def narrai2_story_3(folder):
    """Only a few men get up with their spears, and Rani Durgavati counts them with a warm look."""
    s = Scene('narrai2_story_3', 5171); rani(s, (400, 1384), 1.02, far=((130, -640), (240, -590)), hands=('open', 'open'), tilt=6, head=dict(mouth=1.), seed=5172); s.pale = .96; gonds(s, ((900, 1376, .86, True, 'spear'), (1390, 1366, .84, True, 'spear')), 5173); one(s, 'birnarayan', (1150, 1384), .90, True, ((-124, -620), (-150, -740)), REST_, (('spear', 300, .0), 'open'), (.2, .1), seed=5176); s.pale = .9; sleeper(s, (1290, 1270), .56, 5)
    s.pale = .6; s.hill([(560, 1160), (640, 900), (740, 740), (860, 760), (930, 960), (960, 1160)], .3, 3., 24, 10, 5); s.hill([(1060, 1160), (1100, 920), (1220, 720), (1400, 700), (1660, 800), (1660, 1160)], .3, 3., 24, 10, 8); s.pale = 1.; s.night(.46, 1120, None, 40, [(1010, 1080, 120)]); GR(s, 1398); end(s, folder)
def narrai2_story_4(folder):
    """Rani Durgavati stands alone between the fire and the night."""
    s = Scene('narrai2_story_4', 5181); rani(s, (780, 1384), 1.10, near=((-104, -620), (-40, -500)), far=((112, -610), (0, -540)), seed=5182); pl.fire(s, (330, 1390), 1.3); s.night(.54, 1130, (1330, 250, 48), 60, [(330, 1210, 420)]); s.pale = .8; s.hill([(860, 1140), (1000, 960), (1160, 860), (1340, 900), (1500, 820), (1680, 880), (1680, 1140)], .3, 3., 30, 12, 5); s.pale = 1.; far_(s, [1110, 1100, 1114, 1096, 1080, 1060, 1050]); GR(s, 1398); foot_(s, (1140, 1590)); end(s, folder)
def narrai2_truth_1(folder):
    """Two older men lead Bir Narayan's horse away; he turns in the saddle and looks for his mother."""
    s = Scene('narrai2_truth_1', 5191); mounted(s, 'birnarayan', (640, 1384), .94, False, near=((-108, -622), (-20, -570)), far=((112, -620), (110, -540)), hands=('open', 'open'), turns=(.1, .3), legs='walk', tone=.06, hseed=6, look_back=True, seed=5192); s.pale = .97; one(s, 'officer1', (1260, 1384), .94, False, ((-150, -640), (-250, -660)), ((112, -620), (150, -500)), ('fist', 'open'), (.0, .1), step=.9, tilt=10, sword=False, seed=5193); one(s, 'adhar', (1500, 1370), .86, False, step=.8, tilt=12, belt=False, seed=5194)
    s.pale = .65; [pl.cannon(s, x, 1160, .22, False, .06) for x in (90, 190, 290, 390)]; s.hill([(-40, 1120), (40, 900), (120, 780), (200, 900), (240, 1120)], .15, 3., 20, 8, 5); s.hill([(330, 1120), (380, 900), (500, 740), (640, 800), (800, 960), (900, 1120)], .15, 3., 22, 8, 8); [pl.puffs_(s, (x, 1110), 90, 110, x, .16) for x in (240, 400)]; s.pale = 1.; far_(s, [1070, 1060, 1074, 1056, 1070, 1060, 1074]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def narrai2_truth_2(folder):
    """Rani Durgavati stands upright on her elephant in a small ring of men, unhurt, and looks ahead."""
    s = Scene('narrai2_truth_2', 5201); gonds(s, ((90, 1396, .60, True, 'spear'), (1370, 1396, .62, False, 'spear'), (1560, 1390, .60, False, 'bow')), 5202); onelephant(s, (640, 1370), .90, 'rani', driver='gond', legs='stand', m=.70, seed=5206, near=((-58, -205), (72, -185)), far=((140, -212), (250, -285)), hands=('open', 'open')); s.pale = .9; gonds(s, ((760, 1346, .50, False, 'bow'), (1470, 1340, .52, False, 'spear')), 5208)
    s.pale = .55; [s.flag((x, 1150), (x, 960 + 12 * (i % 2)), 60, (.4, .2)[i % 2]) for i, x in enumerate(range(1060, 1610, 90))]; s.army(1150, 1020, 1610, 16, 70, .3, flags=0, foot=.4, flip=True); s.pale = 1.; s.dust(1060, 1180, .24); far_(s, [1060, 1030, 1064, 1046, 1060, 1030, 1000]); GR(s, 1402); end(s, folder)
def narrai2_truth_3(folder):
    """Many years later a girl lays a white stone on a low mound by the path."""
    s = Scene('narrai2_truth_3', 5211); k = .84; at = (560, 1384); p = (250, -200); c = (at[0] + (p[0] + 40) * k, at[1] + (p[1] + 20) * k); stone_ = lambda x, y, r: s.part([(x - r, y, 1), (x - r * .8, y - r * .8), (x + r * .1, y - r * 1.05), (x + r * .9, y - r * .6), (x + r, y, 1), (x, y + r * .2)], .0, 2.8, (), .22, 10)
    stone_(c[0], c[1], 30); one(s, 'girl', at, k, False, ((-20, -420), (170, -240)), ((130, -430), p), ('open', 'open'), (.5, .5), pose='kneel', dress='sari', skirt=.08, big=.21, lean=12, tilt=18, seed=5212); [stone_(x, y, r) for x, y, r in ((800, 1360, 28), (880, 1330, 30), (960, 1310, 32), (1050, 1326, 28), (1130, 1356, 30), (900, 1380, 32), (1000, 1384, 34), (1100, 1390, 28), (930, 1354, 26), (1030, 1356, 28), (980, 1280, 26), (850, 1388, 26))]
    s.hill([(700, 1400), (820, 1320), (980, 1290), (1120, 1320), (1240, 1400)], .1, 3., 10, 4, 5); one(s, 'villager', (250, 1370), .92, False, tilt=14, seed=5213); s.pale = .6; pl.path(s, [(1080, 1090), (1180, 1150), (1300, 1240), (1500, 1430)], 16, 150); s.pale = .5; s.hill([(480, 1120), (640, 900), (820, 780), (940, 860), (1010, 1010), (1040, 1120)], .14, 3., 34, 10, 5); s.hill([(1110, 1120), (1150, 980), (1240, 820), (1400, 760), (1560, 840), (1680, 980), (1680, 1120)], .14, 3., 34, 10, 8); s.pale = 1.; GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 360, 98)
def narrai2_truth_4(folder):
    """Asaf Khan closes the lid of a chest with his foot as a messenger of Akbar comes in."""
    s = Scene('narrai2_truth_4', 5221); one(s, 'asaf', (560, 1384), 1.06, False, ((-120, -620), (-110, -480)), ((112, -610), (10, -540)), ('fist', 'open'), (.1, .1), feet=((-60, 0), (180, -250)), tilt=4, seed=5222); pl.chest(s, 890, 1384, 380, 250); at = (1360, 1384); k = .96; c = (at[0] - 210 * k, at[1] - 590 * k); one(s, 'mughal', at, k, True, ((-60, -600), (90, -560)), ((140, -620), (200, -590)), ('open', ('open', lambda: s.letter((c[0] - 90, c[1]), .0, 1.1), 0)), (.1, .0), step=.6, seed=5223)
    s.pale = .75; [pl.chest(s, x, 1290, 260, 190, tone=t) for x, t in ((130, .3), (330, .2))]; pl.chest(s, 200, 1100, 240, 170, tone=.26); [pl.pot(s, x, 1250, 40, t) for x, t in ((740, .3), (1100, .2))]; frame(s, 1400, 420, 1330, 330, 40); s.pale = .6; s.P.b([(20, 1300), (1200, 1298)], [.6, 2.4, .6], dry=.3); s.P.ink(); s.pale = 1.; GR(s, 1398); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
