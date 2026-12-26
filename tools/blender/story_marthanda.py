#!/usr/bin/env python3
"""Story drawings of Maharaja Marthanda Varma of Travancore: Varkala (1739 to 1740), Colachel (1741), Kayamkulam (1742 to 1747).

    OVER=1.5 python3 tools/blender/story_marthanda.py <folder> <names…>

No likeness of Marthanda Varma from his life is known, nor of the others: the faces are ours. Nairs after Canter Visscher (about 1717 to 1723): bare to the waist, white cloth, hair in a knot at the front. The Dutch in the dress of about 1740: three-cornered hat, knee-long coat with a row of buttons, breeches.
The powder of Colachel burns far off as a cloud; the church is not shown."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3, unit
from story_drawings import WHO, within, spade
from story_ancient import one, turban, topknot, shawl, longsword, curls
from story_early import oillamp
from story_akbar import GR, foot_, end, bank, bundle
from story_prithviraj import sleeper
from story_hammir import far_, lowtable
from story_south import net
from story_lachit import G, straight, earth, river, hills
from story_rudrama import palmleaf


# ---------------------------------------------------------------- people
def frontknot(hair=.5):
    """The hair of a Nair: shaved at the sides, the long hair of the crown drawn to the front and tied in a knot over the brow. hair: how dark."""
    def draw(s, H, tone, saffron, lw, b, f):
        s.part([(872, 420), (820, 400), (800, 340), (836, 284), (904, 276), (950, 318), (946, 380), (912, 420)], hair, 2.4 * lw, [([(846, 400), (836, 340), (884, 296)], [.5, 2., .4]), ([(896, 412), (920, 360), (900, 300)], [.5, 1.8, .4])], .3, 12, 0, H); s.part([(846, 424, 1), (900, 418, 1), (896, 446, 1), (850, 452, 1)], 0, 1.8 * lw, (), .14, 5, .0, H)
        s.part([(862, 512), (872, 450), (830, 400), (740, 352), (640, 350), (570, 400), (536, 480), (600, 500), (700, 484), (790, 490)], hair, 2.4 * lw, [([(560, 470), (650, 390), (840, 430)], [.4, 2., .5]), ([(600, 490), (700, 430), (850, 450)], [.4, 1.8, .5]), ([(590, 400), (700, 366), (830, 410)], [.4, 1.7, .4])], .26, 16, 0, H)
        s.part([(560, 830), (512, 700), (496, 560), (530, 440), (620, 380), (744, 380), (838, 430), (868, 500), (760, 540), (640, 640), (596, 760)], .03, .1, (), .34, 60, 0, H, lines=False); b([(560, 830), (512, 700), (496, 560), (530, 440)], [1.6, 3., 3.2, 1.], dry=.2); H.ink()
    return draw
def queue(s, H, tone, saffron, lw, b, f, light=False):
    """Hair combed back and tied in a tail at the nape."""
    h = .03 if light else .4; s.part([(500, 850, 1), (456, 900), (430, 1010), (436, 1130), (460, 1210, 1), (500, 1130), (520, 1000), (540, 880, 1)], h, 2. * lw, [([(490, 880), (464, 1020), (460, 1180)], [.4, 1.7, .4])], .26, 10, 0, H); s.part([(486, 836, 1), (550, 850, 1), (546, 894, 1), (480, 880, 1)], .8, 1.8 * lw, (), .1, 5, 0, H)
    s.part([(862, 512), (846, 400), (750, 320), (620, 322), (510, 400), (466, 540), (470, 700), (500, 850), (560, 860), (596, 780), (600, 680), (650, 590), (760, 500)], h, 2.6 * lw, [([(830, 420), (640, 420), (520, 640), (520, 830)], [.4, 2., .5]), ([(780, 480), (640, 540), (560, 700), (540, 840)], [.4, 2., .5]), ([(730, 340), (580, 400), (490, 600)], [.4, 1.8, .4])] + ([([(500 + 8 * i, y), (560, y + 16), (596, y - 4)], [.5, 2.2, .6]) for i, y in enumerate((640, 700, 760))] if light else []), .24, 20, 0, H)
def tricorne(light=False, braid=True, bob=False):
    """The three-cornered hat of about 1740 over hair tied back, or over a white wig."""
    def draw(s, H, tone, saffron, lw, b, f):
        o = [(400, 520, 1), (500, 440), (610, 370), (740, 350), (880, 372), (1010, 430, 1), (930, 496), (800, 520), (650, 548), (510, 566)]
        braid and s.P.b and band(H, [(430, 516), (540, 436), (660, 384), (800, 374), (980, 432)], 5, 14, m='stud', lw=1.); H.ink(); s.part(o, tone, 3. * lw, [([(470, 530), (640, 440), (860, 420)], [.4, 1.8, .4]), ([(760, 356), (800, 430), (900, 470)], [.4, 1.7, .4])], .3, 24, 0, H)
        s.part([(530, 440), (540, 330), (610, 262), (710, 250), (800, 288), (846, 372), (740, 350), (620, 368)], tone, 2.6 * lw, [([(600, 370), (610, 300), (680, 262)], [.4, 1.6, .4])], .3, 18, 0, H)
        queue(s, H, 0, 0, lw, b, f, light)
    return draw
def strawhat(s, H, tone, saffron, lw, b, f):
    """A low round hat of straw, hair in the nape."""
    s.part([(560, 440), (566, 340), (630, 280), (730, 272), (810, 310), (836, 420), (700, 452)], .06, 2.6 * lw, [([(570, 380), (700, 396), (826, 364)], [.4, 1.5, .4]), ([(590, 330), (700, 336), (800, 312)], [.4, 1.4, .4])], .22, 16, 0, H); s.part([(390, 500), (520, 440), (700, 424), (880, 420), (1000, 456), (940, 500), (760, 524), (560, 540)], .06, 2.8 * lw, [([(420, 502), (640, 474), (970, 462)], [.4, 1.5, .4]), ([(500, 526), (700, 502), (930, 488)], [.4, 1.4, .4])], .26, 16, 0, H)
    s.part([(500, 530), (470, 640), (490, 780), (540, 850), (590, 760), (610, 640), (700, 530)], .44, 2. * lw, (), .2, 14, 0, H)
def loosehair(s, H, tone, saffron, lw, b, f):
    """Long white hair that has come loose."""
    for p, w in (([(560, 600), (500, 780), (520, 940), (450, 1100), (470, 1240)], 34), ([(520, 560), (440, 720), (450, 900), (380, 1040), (400, 1160)], 34), ([(500, 500), (400, 640), (400, 800), (330, 930)], 30)): q = sp(p, 30); n = V3(0, 0); s.part([(*(q[0] - (w * .5, 0)), 1), *map(tuple, q[5:-3:6] - (w, 0)), (*q[-1], 1), *map(tuple, q[-6:4:-6] + (w * .8, 0)), (*(q[0] + (w * .8, 0)), 1)], .02, 1.8 * lw, [([tuple(v) for v in q[::7]], [.4, 1.5, .4])], .2, 8, 0, H)
    s.part([(862, 512), (846, 400), (750, 320), (620, 322), (510, 400), (470, 540), (480, 640), (560, 640), (640, 580), (760, 500)], .02, 2.6 * lw, [([(830, 420), (640, 420), (520, 620)], [.4, 2., .5]), ([(740, 340), (590, 390), (490, 560)], [.4, 1.8, .4])], .22, 20, 0, H)
SKIRT = [True]
def coatfront(belt=True, tone=.0, lace=False, coat=.2):
    """The front of a coat of 1740: a row of buttons, the neckcloth, and a soldier's white belt across it."""
    def draw(H, up, k, lw):
        s = draw.s; Q = lambda *q: [up(p) for p in q]
        if coat is not None:          # one coat from the neck to the knee: smooth over the waist, open in front, the folds only at the side
            [s.part([up((x + 6.5 * math.cos(t), y + 6.5 * math.sin(t))) for t in np.linspace(0, 6.2832, 9)[:-1]], 0, lw * .55, (), .1, 2 * k, 0, H) for x, y in ((37, -544), (37, -510))]
            if SKIRT[0]: s.P.f([H.to(p[:2]) / s.u for p in Q((36, -480), (42, -390), (50, -300))], 2.4 * k); s.P.f([H.to(p[:2]) / s.u for p in Q((-36, -420), (2, -416), (4, -396), (-34, -400), (-36, -420))], 1.7 * k); s.P.ink(tone=.85 * s.pale)
            s.part(Q((-82, -556), (0, -552), (74, -556), (80, -486), (88, -400), (98, -296, 1), (40, -286), (-44, -290, 1), (-40, -400), (-52, -480), (-88, -486)) if SKIRT[0] else Q((-82, -556), (74, -556), (82, -486), (-88, -486)), coat, lw * .1, (), .22, 14 * k, 0, H, lines=False); SKIRT[0] and (s.P.f([H.to(p[:2]) / s.u for p in Q((-52, -480), (-40, -400), (-44, -290))], 1.8 * k), s.P.ink(tone=.7 * s.pale))
        s.part(Q((2, -838, 1), (40, -834, 1), (52, -790), (40, -742, 1), (18, -760), (0, -800)), 0, lw * .8, [(Q((22, -826), (26, -760)), [.4, 1.3, .4])], .16, 5 * k, 0, H)
        if belt: s.part(Q((58, -808, 1), (76, -778, 1), (0, -650), (-70, -556, 1), (-82, -590, 1), (-20, -680)), tone, lw * .9, (), .16, 8 * k, 0, H)
        [s.part([up((x + 6.5 * math.cos(t), y + 6.5 * math.sin(t))) for t in np.linspace(0, 6.2832, 9)[:-1]], 0, lw * .55, (), .1, 2 * k, 0, H) for x, y in ((40, -720), (41, -684), (41, -648), (40, -612), (38, -578))]; s.P.f([H.to(p[:2]) / s.u for p in Q((26, -740), (27, -640), (25, -540))], 1.8 * k); lace and s.P.f([H.to(p[:2]) / s.u for p in Q((56, -740), (57, -640), (54, -540))], 1.6 * k); s.P.ink(tone=.85 * s.pale)
    return draw
NA = dict(dress='dhoti', skirt=.02, jewel=False); D = dict(dress='kilt', plain=True, braids=False, belt=False, sash=None, boots=True, hem=None, jewel=False)
MF = dict(nose=.4, hook=.1, brow=.7, chin=.5, jaw=.7, lip=.1, eye=.5, mature=.2, skin=.5)
WHO.update(
    marthanda=dict(dress='dhoti_long', skirt=.01, pattern=None, jewel=True, sash=.5, over=shawl(.02, .5), sword=longsword, head=dict(hat=frontknot(), moustache='up', face=dict(MF))),
    nair=dict(NA, shield=True, sword=longsword, head=dict(hat=frontknot(), moustache='thin', face=dict(skin=.8))), nair2=dict(NA, skirt=.07, head=dict(hat=frontknot(), moustache='down', face=dict(nose=.3, jaw=.4, skin=.9))), nair3=dict(NA, skirt=.04, head=dict(hat=frontknot(), moustache=None, face=dict(nose=-.4, jaw=-.5, mature=-.8, skin=.7))),
    oldnair=dict(NA, head=dict(hat=frontknot(.05), moustache='down', age=1, face=dict(nose=.4, hook=.3, jaw=.0, mature=1., skin=.8))), nairofficer=dict(dress='dhoti_long', skirt=.02, jewel=True, over=shawl(.12), sword=longsword, head=dict(hat=frontknot(), moustache='down', face=dict(nose=.1, hook=.2, brow=.4, jaw=.9, mature=.5, skin=.6))),
    achyuta=dict(dress='dhoti', skirt=.01, jewel=False, sword=longsword, head=dict(hat=frontknot(.04), moustache='down', age=1, face=dict(nose=.7, hook=.6, brow=.5, chin=.3, jaw=-.8, lip=-.2, mature=1., skin=.5))),
    kollam=dict(dress='dhoti_long', skirt=.05, jewel=True, over=shawl(.16), head=dict(hat=frontknot(), moustache='thin', face=dict(nose=-.1, hook=.0, brow=.0, chin=.0, jaw=.9, mature=.7, skin=.4))),
    guard=dict(dress='kilt', coat=.10, skirt=.02, plain=True, braids=False, barelegs=True, belt=True, sash=None, jewel=False, head=dict(hat=strawhat, moustache='thin', face=dict(skin=.7))),
    dutch=dict(D, coat=.24, skirt=.24, leg=.04, over=coatfront(coat=.24), head=dict(hat=tricorne(), moustache=None, tone=.62, face=dict(nose=.1, skin=-.7))), dutch2=dict(D, coat=.20, skirt=.20, leg=.10, over=coatfront(coat=.20), head=dict(hat=tricorne(), moustache=None, tone=.62, face=dict(nose=-.5, hook=-.3, jaw=.6, mature=-.5, skin=-.5))), dutch3=dict(D, coat=.28, skirt=.28, leg=.04, over=coatfront(coat=.28), head=dict(hat=queue, moustache=None, face=dict(nose=.5, jaw=-.5, mature=.5, skin=-.6))),
    merchant=dict(D, coat=.14, skirt=.14, leg=.04, over=coatfront(False, coat=.14), head=dict(hat=tricorne(), moustache=None, tone=.5, face=dict(nose=.2, hook=-.2, brow=.0, chin=-.2, jaw=1.2, mature=.4, skin=-.7))),
    governor=dict(D, coat=.06, skirt=.06, leg=.0, over=coatfront(False, lace=True, coat=.06), head=dict(hat=tricorne(True), moustache=None, tone=.55, face=dict(nose=.7, hook=.5, brow=.4, chin=.3, jaw=.4, lip=-.4, mature=.7, skin=-.8))),
    rijtel=dict(D, coat=.16, skirt=.16, leg=.04, sash=.5, over=coatfront(False, lace=True, coat=None), sword=True, head=dict(hat=tricorne(), moustache=None, tone=.6, face=dict(nose=.4, hook=.1, brow=-.1, chin=.0, jaw=-.4, lip=-.2, mature=1., skin=-.4))),
    lannoy=dict(D, coat=.08, skirt=.08, leg=.0, over=coatfront(False, coat=.08), head=dict(hat=queue, moustache=None, face=dict(nose=.2, hook=-.2, brow=.2, chin=.5, jaw=-.1, eye=.3, mature=-.8, skin=-.7))),
    fisherman=dict(dress='dhoti', skirt=.10, jewel=False, head=dict(hat=curls(False), moustache='thin', face=dict(jaw=-.2, skin=1.))), fisherman2=dict(dress='dhoti', skirt=.16, jewel=False, head=dict(hat=turban(.0, False), moustache='down', tone=.08, face=dict(jaw=.4, skin=.9))), fisherold=dict(dress='dhoti', skirt=.06, jewel=False, head=dict(hat=turban(.0, False), moustache='down', beard='short', age=1, tone=.03, face=dict(nose=.3, mature=1., skin=.9))),
    fisherwife=dict(dress='sari', coat=.20, skirt=.10, jewel=False, head=dict(hat='veil', moustache=None, tone=.05, face=dict(skin=.8))), fisherwife2=dict(dress='sari', coat=.10, skirt=.18, jewel=False, head=dict(hat='veil', moustache=None, tone=.14, face=dict(nose=.3, mature=.3, skin=.7))),
    oldlady=dict(dress='sari', coat=.03, skirt=.02, jewel=False, head=dict(hat='veil', moustache=None, tone=.0, age=1, face=dict(nose=.4, hook=.3, brow=.3, jaw=-.4, lip=-.4, mature=1., skin=.2))),
    runner=dict(NA, skirt=.01, over=shawl(.03), head=dict(hat=frontknot(), moustache=None, face=dict(nose=.0, jaw=-.3, mature=-.8, skin=.7))), runner2=dict(NA, skirt=.05, head=dict(hat=frontknot(), moustache='thin', face=dict(nose=.4, jaw=.4, mature=-.2, skin=.9))))


# ---------------------------------------------------------------- things
def gun(s, a, c, k=1., bits=(0., 1.)):
    """A musket from the butt a to the mouth c; bits: only this part of it."""
    a, c = V3(*a), V3(*c); L = np.linalg.norm(c - a); d = unit(c - a); n = V3(-d[1], d[0]); n = n if n[1] > 0 else -n; q = lambda t, h: tuple(a + d * L * t + n * h * k); u, v = bits
    if u < .16: s.part([(*q(0, 2), 1), (*q(.02, 42), 1), q(.10, 26), q(.18, 14), (*q(.24, 11), 1), (*q(.24, -8), 1), q(.12, -6)], .42, 2.6 * k ** .5, [([q(.02, 22), q(.18, 4)], [.4, 1.5, .4])], .26, 7 * k); u = .22
    s.part([(*q(u, -8), 1), (*q(v, -6), 1), (*q(v, 5), 1), (*q(u, 11), 1)], .56, 2.4 * k ** .5, [([q(u, 1), q(v, 0)], [.4, 1.2, .4])], .22, 5 * k)
def aim(s, who, at, k, flip, seed, up_=0., **z):
    """A man who has a musket at his shoulder."""
    j, g_ = ((-40, -610), (76, -676 - up_ * .3)), ((130, -640), (250, -692 - up_)); A, B = G(at, k, flip, j), G(at, k, flip, g_); d = unit(B - A); a, c = A - d * 120 * k, B + d * 300 * k; L = np.linalg.norm(c - a); m = (np.linalg.norm(B - a) + np.linalg.norm(A - a)) / 2 / L
    return one(s, who, at, k, flip, j, g_, (('fist', lambda: gun(s, tuple(a), tuple(c), k, (0., m + .004)), 5 * k), ('fist', lambda: gun(s, tuple(a), tuple(c), k, (m, 1.)), 5 * k)), (.0, .0), tilt=6, sword=False, shield=False, seed=seed, **z)
def rest(s, who, at, k, flip, seed, **z):
    """A soldier with his musket upright beside him."""
    j = ((-124, -600), (-150, -640)); c = G(at, k, flip, j); return one(s, who, at, k, flip, j, ((104, -630), (140, -510)), (('fist', lambda: gun(s, (c[0], at[1] + 4), (c[0] + 4, at[1] - 960 * k), k), 5 * k), 'open'), (.2, .1), seed=seed, **{'sword': False, 'shield': False, **z})
def oar(s, a, c, k=1.):
    """An oar from the handle a to the end of its blade c."""
    a, c = V3(*a), V3(*c); d = unit(c - a); n = V3(-d[1], d[0]); q = lambda t, w: tuple(c - d * t * k + n * w * k); s.part([q(0, 0), q(20, 26), q(120, 28), (*q(200, 8), 1), (*q(200, -8), 1), q(120, -28), q(20, -26)], .2, 2.6, [([q(10, 0), q(190, 0)], [.4, 1.5, .4])], .26, 10); pl.stick(s, tuple(a), q(196, 0), 7 * k, .2, 2.)
def palms(s, L, y): [pl.coconut(s, x, y + d, h, l) for x, d, h, l in L]
def palmfort(s, x0, x1, y, h, gate=None, seed=5):
    """The Dutch fort of Colachel: banks of earth and brick, palm trunks set upright on top."""
    g = np.random.default_rng(seed); parts = [(x0, x1)] if gate is None else [(x0, gate - h * .36), (gate + h * .36, x1)]
    for a, b_ in parts:
        for x in np.arange(a + 14, b_ - 8, 34): t = y - h * .72 - g.uniform(-6, 12); s.part([(x - 15, y - h * .4, 1), (x - 14, t - h * .3, 1), (x + 14, t - h * .3 - 3, 1), (x + 15, y - h * .4, 1)], .16, 2.4, [([(x - 13, t - h * .3 + 18 * i), (x + 13, t - h * .3 + 20 * i)], [.4, 1.3, .4]) for i in range(1, 6)], .28, 9)
        earth(s, a, b_, y, h * .66, False, .18, seed)
def fishingboat(s, x, y, L, flip=False, tone=.3): pl.hull(s, x, y, L, L * .13, .8, .8, tone, 3, 2.8, flip)
def ships(s, L):
    a = s.pale; s.pale = .55; [pl.ship(s, x, y, l, f, .2, 6) for x, y, l, f in L]; s.pale = a


# ---------------------------------------------------------------- Varkala
def varkala_story_1(folder):
    """A Dutch merchant puts his hand on a sack of pepper, and Maharaja Marthanda Varma puts his own on top."""
    s = Scene('varkala_story_1', 9701); one(s, 'marthanda', (1090, 1384), 1.0, True, ((-104, -620), (-40, -520)), ((150, -640), (290, -578)), ('open', 'open'), (.1, .1), tilt=4, seed=9702); one(s, 'merchant', (440, 1384), .98, False, ((-104, -620), (-50, -500)), ((150, -610), (290, -540)), ('open', 'open'), (.1, .1), tilt=6, seed=9703)
    pl.sack(s, 770, 1130, 270, 270, .10); pl.sack(s, 700, 1392, 230, 266, .16); pl.sack(s, 880, 1396, 240, 262, .08, .1); s.pale = .7; palms(s, ((120, 0, 620, .1), (1500, 10, 700, -.12), (1600, 0, 560, .1)), 1230); ships(s, ((420, 1060, 330, False), (1290, 1050, 260, True))); river(s, 1050, 1210, .6); s.pale = 1.; GR(s, 1400); end(s, folder, 300, 111)
def varkala_story_2(folder):
    """The Dutch governor lifts his stick to threaten, and Maharaja Marthanda Varma laughs aloud."""
    s = Scene('varkala_story_2', 9711); at = (400, 1384); f = ((150, -700), (190, -850)); c = G(at, 1., False, f); one(s, 'governor', at, 1., False, ((-104, -620), (-50, -500)), f, ('open', ('fist', lambda: pl.stick(s, (c[0] - 46, c[1] + 16), (c[0] + 330, c[1] - 130), 4.6, .5), 6)), (.1, .0), tilt=2, head=dict(mouth=.5), seed=9712)
    one(s, 'marthanda', (1190, 1384), 1.02, True, ((-60, -590), (60, -540)), ((130, -600), (200, -500)), ('open', 'open'), (.1, .1), head=dict(mouth=1.), tilt=-16, lean=-5, seed=9713); lowtable(s, 800, 1392, 380, 330); s.pale = .8; [pl.pillar(s, x, 240, 1310, 28, 'wada', .12) for x in (90, 800, 1560)]; s.part(pl.box(20, 180, 1620, 240), .16, 3., (), .24, 10); s.pale = .6; palms(s, ((620, 0, 520, .1), (1010, 0, 460, -.1)), 1180); river(s, 1080, 1180, .5); s.pale = 1.; GR(s, 1400); end(s, folder)
def varkala_story_3(folder):
    """A messenger points north and a second one points south, and Maharaja Marthanda Varma stands between them."""
    s = Scene('varkala_story_3', 9721); one(s, 'marthanda', (800, 1384), 1.04, False, ((-104, -620), (-50, -500)), ((112, -620), (150, -500)), ('open', 'open'), (.1, .1), tilt=6, seed=9722)
    one(s, 'runner', (440, 1384), .92, True, ((-104, -620), (-50, -500)), ((150, -660), (290, -690)), ('open', 'point'), (.1, .0), step=.8, head=dict(mouth=.6), look_back=True, seed=9723); one(s, 'runner2', (1180, 1384), .92, False, ((-104, -620), (-50, -500)), ((150, -660), (290, -690)), ('open', 'point'), (.1, .0), step=.8, head=dict(mouth=.6), look_back=True, seed=9724)
    s.pale = .6; s.army(1110, 40, 420, 8, 60, .4, foot=1.); s.army(1110, 1180, 1610, 6, 80, .4, flags=1, foot=0.); s.pale = 1.; s.dust(1010, 1150, .3); far_(s, [1050, 1042, 1054, 1036, 1050, 1042, 1052]); GR(s, 1400); foot_(s, (60, 1580)); end(s, folder, 300, 112)
def stonesrow(s, L, r=15): [s.part([(x + r * math.cos(t) * (1. + .1 * (i % 3)), y - r * .6 + r * .7 * math.sin(t)) for t in np.linspace(0, 6.2832, 9)[:-1]], .14 + .1 * (i % 3), 2.2, (), .3, 7) for i, (x, y) in enumerate(L)]
def varkala_story_4(folder):
    """Maharaja Marthanda Varma divides a row of small stones on the ground into two heaps."""
    s = Scene('varkala_story_4', 9731); one(s, 'marthanda', (640, 1330), 1.12, False, ((-110, -240), (-30, -170)), ((150, -230), (290, -90)), ('open', 'open'), (.1, .3), pose='sit', lean=10, tilt=22, sword=False, seed=9732); straight(s, (330, 1392), .02, 400, 1., .8)
    stonesrow(s, [(x + dx, 1396 + dy) for x in (890, 1340) for dx, dy in ((-60, 0), (-30, 4), (0, 0), (30, 4), (60, 0), (-44, -18), (-14, -18), (16, -18), (44, -18), (-28, -36), (0, -36), (26, -36))]); stonesrow(s, [(1060, 1398), (1110, 1400), (1160, 1396)]); s.pale = .75; palms(s, ((1130, 0, 760, .1), (1420, 20, 640, -.1), (1570, 0, 560, .12), (120, 10, 640, .1)), 1230); river(s, 1110, 1200, .5); hills(s, 1110, ((300, 900, 130),), .4); s.pale = 1.; GR(s, 1408); end(s, folder)
def varkala_truth_1(folder):
    """Nair soldiers run from a tower of smoke, and an old one stops to pull up a boy."""
    s = Scene('varkala_truth_1', 9741); one(s, 'oldnair', (560, 1384), .96, False, ((-104, -620), (-40, -520)), ((130, -540), (250, -430)), ('open', 'open'), (.1, .1), lean=16, tilt=18, seed=9742); one(s, 'nair3', (980, 1384), .80, True, ((-110, -400), (-60, -260)), ((150, -450), (290, -500)), ('open', 'open'), (.0, .0), pose='kneel', tilt=-14, seed=9743)
    s.pale = .92; [one(s, w, (x, y), k, True, ((-130, -640), (-220, -570)), ((130, -640), (220, -720)), ('fist', 'fist'), (.0, .0), lean=22, step=1.9, sword=False, look_back=i == 1, seed=9744 + i) for i, (w, x, y, k) in enumerate((('nair', 190, 1340, .78), ('nair2', 1330, 1330, .74)))]; s.pale = .8; one(s, 'nair', (1540, 1290), .60, True, ((-130, -640), (-220, -570)), ((130, -640), (220, -720)), ('fist', 'fist'), (.0, .0), lean=22, step=1.9, sword=False, seed=9747)
    s.pale = .8; pl.puffs_(s, (1180, 1080), 760, 230, 5, .3); s.pale = .6; palms(s, ((760, 0, 420, .1), (880, 10, 360, -.1), (1500, 0, 440, .1), (330, 0, 380, .1)), 1130); far_(s, [1070, 1062, 1074, 1056, 1070, 1062, 1072]); s.pale = 1.; GR(s, 1400); foot_(s, (60, 760)); end(s, folder)
def varkala_truth_2(folder):
    """Nair soldiers leave a hill at evening with their spades on their shoulders."""
    s = Scene('varkala_truth_2', 9751)
    for i, (w, x, y, k) in enumerate((('nair2', 1190, 1384, .94), ('oldnair', 800, 1384, .92), ('nair3', 430, 1380, .90))): j = ((-30, -640), (70, -720)); c = G((x, y), k, False, j); one(s, w, (x, y), k, False, j, ((112, -620), (150, -500)), (('fist', lambda c=c, k=k: pl.stick(s, (c[0] + 90 * k, c[1] + 50 * k), (c[0] - 185 * k, c[1] - 84 * k), 8 * k, .3), 6), 'open'), (.0, .1), step=1.1, tilt=12, seed=9752 + i); e = (c[0] - 185 * k, c[1] - 84 * k); d = unit(V3(-420, -200)); n = V3(-d[1], d[0]); p = lambda t, u: tuple(V3(*e) + d * t * k + n * u * k); s.part([(*p(0, -9), 1), (*p(0, 9), 1), (*p(12, 34), 1), (p(60, 37)), (*p(96, 30), 1), (*p(150, 0), 1), (*p(96, -30), 1), (p(60, -37)), (*p(12, -34), 1)], .34, 2.8, [([p(14, 0), p(128, 0)], [.4, 1.5, .4])], .26, 10)
    s.pale = .7; s.hill([(-40, 1290), (60, 1050), (260, 880), (520, 830), (740, 900), (900, 1060), (1010, 1280)], .16, 3., 34, 24, 6); [pl.stick(s, (x, y), (x + 4, y - 64), 5, .3, 1.6) for x, y in ((330, 868), (380, 858), (430, 850), (480, 844), (530, 840), (580, 848), (630, 862))]; river(s, 1090, 1200, .6); s.pale = 1.; within(s, s.y < 1090, lambda: s.glow(1290, 1080, 330, .6)); GR(s, 1400); end(s, folder)
def seated(s, who, at, k, flip, seed, **z): SKIRT[0] = False; one(s, who, at, k, flip, **{'near': ((-100, -250), (0, -190)), 'far': ((112, -250), (60, -180)), 'pose': 'sit', 'seed': seed, **z}); SKIRT[0] = True
def varkala_truth_3(folder):
    """Dutch soldiers wait on the shore beside their packs, on one knee or leaning on their muskets, and look at an empty sea."""
    s = Scene('varkala_truth_3', 9761); kn = dict(near=((0, -380), (120, -270)), far=((120, -340), (70, -210)), hands=('open', 'open'), turns=(.0, .0), pose='kneel'); one(s, 'dutch3', (520, 1384), 1., False, tilt=-6, seed=9762, **kn); bundle(s, 250, 1396, 74); rest(s, 'dutch', (1000, 1384), .94, False, 9763); bundle(s, 1230, 1390, 66); s.pale = .9; one(s, 'dutch2', (1420, 1340), .80, False, tilt=-8, seed=9764, **kn); s.pale = .85; rest(s, 'dutch', (130, 1310), .72, False, 9765)
    s.pale = .6; palms(s, ((60, 0, 460, .1), (240, 0, 520, .1), (420, 6, 420, -.1)), 1120); pl.tiles(s, 330, 960, 170, 90); s.part(pl.box(220, 960, 440, 1110), .1, 2.4, [([(260 + 40 * i, 970), (260 + 40 * i, 1106)], 1.3) for i in range(5)], .22, 10); river(s, 1080, 1230, .7); s.pale = 1.; GR(s, 1408); end(s, folder, 420, 113)


# ---------------------------------------------------------------- Colachel
def colachel_story_1(folder):
    """Commander Rijtel leans on a gate without a lock, and it opens under his hand."""
    s = Scene('colachel_story_1', 9801); one(s, 'rijtel', (560, 1384), 1., False, ((-104, -620), (-40, -520)), ((150, -640), (280, -650)), ('open', 'open'), (.1, .0), lean=10, tilt=12, seed=9802); x = 860; s.part([(x, 560, 1), (x + 210, 610, 1), (x + 210, 1350, 1), (x, 1392, 1)], .22, 3.6, [([(x + 42 * i, 562 + 10 * i), (x + 42 * i, 1390 - 8 * i)], 1.8) for i in range(1, 5)], .28, 24, deco=lambda: [band(s.P, [(x + 6, y), (x + 204, y + d)], 12, 30, m='stud') for y, d in ((680, 26), (1240, -16))]); pl.stick(s, (x + 236, 470), (x + 236, 1392), 26, .3, 3.2)
    s.pale = .9; rest(s, 'dutch', (1420, 1330), .74, True, 9803); s.pale = .8; palmfort(s, 1090, 1680, 1290, 520); palmfort(s, -40, 330, 1290, 520, seed=8); s.pale = .6; palms(s, ((700, 0, 460, .1),), 1120); river(s, 1080, 1180, .5); s.pale = 1.; GR(s, 1400); end(s, folder, 280, 114)
def colachel_story_2(folder):
    """Fishermen sit with their backs to the fort and mend their nets."""
    s = Scene('colachel_story_2', 9811)
    for i, (w, x, k) in enumerate((('fisherold', 960, 1.), ('fisherman', 1400, .96), ('fisherwife', 540, .98))): n, f = ((-30, -310), (100, -300)), ((130, -290), (210, -310)); one(s, w, (x, 1384), k, False, n, f, ('fist', 'fist'), (.0, .0), pose='sit', lean=4, tilt=18, seed=9812 + i); A, B = G((x, 1384), k, False, n), G((x, 1384), k, False, f); net(s, tuple(A), tuple(B + V3(20, -4)), 210); s.P.ink()
    s.pale = .85; palmfort(s, -40, 420, 1230, 420); rest(s, 'dutch', (150, 980), .30, True, 9816); s.pale = .8; fishingboat(s, 1230, 1190, 420); s.pale = .8; pl.waves(s, 1010, 430, 1620, 60, 4, 110); s.pale = 1.; GR(s, 1402); end(s, folder, 300, 115)
def colachel_story_3(folder):
    """Maharaja Marthanda Varma sits down in the sand beside an old fisherman and listens."""
    s = Scene('colachel_story_3', 9821); seated(s, 'marthanda', (520, 1390), 1.10, False, 9822, tilt=8, sword=False); one(s, 'fisherold', (1050, 1390), 1.02, True, ((-100, -250), (0, -190)), ((140, -320), (250, -360)), ('open', 'open'), (.1, .0), pose='sit', head=dict(mouth=.5), tilt=2, seed=9823); straight(s, (200, 1400), .02, 320, .9, .8)
    s.pale = .9; one(s, 'nairofficer', (190, 1290), .66, False, seed=9824); s.pale = .8; fishingboat(s, 1390, 1270, 430, True); fishingboat(s, 760, 1200, 330); s.pale = .7; palms(s, ((1500, 0, 620, -.1), (1590, 0, 500, .1), (60, 0, 560, .1)), 1160); river(s, 1040, 1180, .6); s.pale = 1.; GR(s, 1408); end(s, folder, 340, 116)
def hatin(s, c, k=1.):
    """A three-cornered hat, held."""
    x, y = c; P = lambda *q: [(x + p[0] * k, y + p[1] * k, *p[2:]) for p in q]; s.part(P((-90, 10, 1), (-50, -24), (10, -40), (90, -10, 1), (40, 24), (-30, 30)), .62, 3., [(P((-60, 8), (0, -10), (70, -6)), [.4, 1.6, .4])], .3, 10); s.part(P((-44, -24), (-36, -66), (10, -80), (46, -60), (50, -26), (6, -36)), .62, 2.8, (), .3, 10)
def colachel_truth_1(folder):
    """A Dutch soldier looks into the burnt food store and takes off his hat."""
    s = Scene('colachel_truth_1', 9831); at = (420, 1384); f = ((130, -600), (180, -480)); c = G(at, 1., False, f); one(s, 'dutch3', at, 1., False, ((-104, -620), (-40, -520)), f, ('open', ('fist', lambda: hatin(s, (c[0] + 30, c[1] + 60)), 4)), (.1, .1), tilt=16, seed=9832)
    for x, y0, l in ((760, 640, -10), (980, 560, 6), (1240, 700, 14), (1480, 610, -8)): s.part([(x - 16, 1392, 1), (x - 13 + l, y0 + 20, 1), (x + l, y0 - 16, 1), (x + 12 + l, y0 + 30, 1), (x + 18, 1392, 1)], .8, 3., [([(x + l, y0 + 40), (x, 1370)], [.4, 1.6, .4])], .3, 12)
    pl.stick(s, (754, 652), (930, 1388), 13, .74, 3.); pl.stick(s, (1474, 630), (1318, 1388), 13, .74, 3.); [pl.sack(s, x, 1392, w, h, .55, l) for x, w, h, l in ((850, 150, 120, .1), (1010, 160, 100, -.1), (1360, 160, 110, .1))]; [pl.heap(s, x, 1396, w, h, 18, .5) for x, w, h in ((1180, 130, 60), (1500, 90, 40))]; s.pale = .8; [pl.puffs_(s, (x, 1290), 240, 40, i, .12) for i, x in enumerate((1000, 1300))]
    s.pale = .6; pl.puffs_(s, (300, 1010), 520, 150, 5, .24); palmfort(s, -40, 1680, 1180, 300); s.pale = 1.; GR(s, 1402); end(s, folder)
def colachel_truth_2(folder):
    """Dutch soldiers lay their muskets on the sand in a row before Nair soldiers."""
    s = Scene('colachel_truth_2', 9841); at = (330, 1350); n, f = ((-40, -340), (70, -200)), ((130, -340), (240, -200)); A, B = G(at, .96, False, n), G(at, .96, False, f); a, c = A + (A - B) * 1.1, B + (B - A) * 2.; m = (np.linalg.norm(A - a) + np.linalg.norm(B - a)) / 2 / np.linalg.norm(c - a)
    [gun(s, (520 + 112 * i, 1402 - 8 * (i % 2)), (740 + 112 * i, 1288 - 8 * (i % 2)), .8) for i in range(4)]; SKIRT[0] = False; one(s, 'dutch', at, .96, False, n, f, (('fist', lambda: gun(s, tuple(a), tuple(c), .9, (0., m + .004)), 5), ('fist', lambda: gun(s, tuple(a), tuple(c), .9, (m, 1.)), 5)), (.0, .0), pose='kneel', lean=12, tilt=12, seed=9842); SKIRT[0] = True          # a man who bends: the long front of the coat would stand away from him
    s.pale = .95; one(s, 'nairofficer', (1270, 1384), .94, True, seed=9843); one(s, 'nair', (1480, 1376), .90, True, ((-104, -620), (-40, -520)), seed=9844); s.pale = .85; [one(s, w, (x, 1260), .66, False, tilt=14, seed=9845 + i) for i, (w, x) in enumerate((('dutch2', 120), ('dutch3', 560), ('dutch', 740)))]; ships(s, ((1010, 1020, 230, True),)); s.pale = .7; pl.waves(s, 1040, 30, 1620, 24, 3, 70); river(s, 1010, 1150, .6); s.pale = 1.; GR(s, 1408); end(s, folder, 300, 117)
def colachel_truth_3(folder):
    """De Lannoy stands outside the fort and calls up to it with his hands round his mouth."""
    s = Scene('colachel_truth_3', 9851); one(s, 'lannoy', (560, 1384), 1., False, ((10, -640), (150, -700)), ((170, -690), (150, -800)), ('open', 'open'), (.1, -.3), tilt=-12, lean=2, head=dict(mouth=1.), seed=9852); one(s, 'nairofficer', (250, 1384), .96, False, seed=9853); s.pale = .9; palmfort(s, 980, 1680, 1330, 560); [one(s, w, (x, 1010), .40, True, tilt=8, seed=9854 + i) for i, (w, x) in enumerate((('dutch', 1130), ('dutch2', 1310), ('dutch', 1500)))]
    s.pale = .6; palms(s, ((760, 0, 520, .1), (880, 10, 420, -.1)), 1130); river(s, 1090, 1180, .5); s.pale = 1.; GR(s, 1400); foot_(s, (60, 820)); end(s, folder, 280, 118)
def colachel_truth_4(folder):
    """Fishermen and their wives plant oars in the sand in a long row, like an army."""
    s = Scene('colachel_truth_4', 9861)
    for i, (w, x, k, u) in enumerate((('fisherman2', 430, .96, False), ('fisherwife', 1010, .92, True))): j, g_ = ((40, -640), (170, -650)), ((140, -480), (178, -470)); at = (x, 1384); A, B = G(at, k * (.93 if 'wife' in w else 1), u, j), G(at, k * (.93 if 'wife' in w else 1), u, g_); X = (A[0] + B[0]) / 2; m = (A[1] + B[1]) / 2; one(s, w, at, k, u, j, g_, (('fist', lambda X=X, m=m: oar(s, (X, m), (X + 4, m - 560)), 5), ('fist', lambda X=X, m=m: pl.stick(s, (X, m - 6), (X - 2, 1396), 7, .2), 5)), (.0, .0), tilt=2, seed=9862 + i)
    s.pale = .92; [oar(s, (x, 1360 - 12 * (i % 2)), (x + 6 * (i % 3) - 4, 830 - 10 * (i % 2)), .85) for i, x in enumerate((760, 860, 1180, 1290, 1400, 1510))]; s.pale = .75; [oar(s, (x, 1260), (x + 4, 960), .5) for x in range(80, 1640, 82)]; [one(s, w, (x, 1270), .46, u, ((40, -640), (150, -650)), ((140, -480), (176, -470)), seed=9866 + i) for i, (w, x, u) in enumerate((('fisherman', 200, False), ('fisherwife2', 1560, True), ('fisherman2', 1330, True)))]
    ships(s, ((520, 1010, 180, False), (780, 1004, 150, False), (1150, 1010, 190, True))); river(s, 1000, 1150, .6); s.pale = 1.; GR(s, 1402); end(s, folder)


# ---------------------------------------------------------------- Kayamkulam
def kayamkulam_story_1(folder):
    """Old Achyuta Variyar walks along the wall of Kollam at night and lays a cloth over a sleeping guard."""
    s = Scene('kayamkulam_story_1', 9901); at = (470, 1130); k = .92; n, f = ((-20, -520), (110, -410)), ((150, -520), (270, -400)); A, B = G(at, k, False, n), G(at, k, False, f); g = (1010, 1130)
    cloth = lambda: s.part([(A[0] - 10, A[1] - 14, 1), ((A[0] + B[0]) / 2, A[1] + 12), (B[0] + 14, B[1] - 14, 1), (g[0] - 96, g[1] - 384), (g[0] - 30, g[1] - 398), (g[0] + 30, g[1] - 372, 1), (g[0] + 20, g[1] - 290), (g[0] - 30, g[1] - 200), (g[0] - 110, g[1] - 170, 1), (g[0] - 130, g[1] - 290), (B[0] + 6, B[1] + 44), (A[0] + 30, A[1] + 56, 1), (A[0] - 8, A[1] + 30)], .04, 3.2, [([(A[0] + 30 + 40 * i, A[1] + 4), (A[0] + 40 + 42 * i, A[1] + 44)], [.4, 2., .5]) for i in range(3)] + [([(g[0] - 90 + 40 * i, g[1] - 370), (g[0] - 110 + 36 * i, g[1] - 200 - 20 * i)], [.4, 2., .5]) for i in range(3)], .26, 26, .3)
    one(s, 'achyuta', at, k, False, n, f, (('fist', cloth, 4), 'fist'), (.1, .1), lean=10, tilt=14, seed=9902); one(s, 'nair2', g, .90, False, ((-100, -250), (20, -190)), ((112, -250), (150, -180)), ('open', 'open'), (.0, .0), pose='sit', tilt=44, lean=10, sword=False, seed=9903); pl.stick(s, (g[0] + 200, 1138), (g[0] + 236, 560), 6, .5, 2.4)
    s.part([(-20, 1140, 1), (1660, 1140, 1), (1660, 1450, 1), (-20, 1450, 1)], .2, 3.6, [([(60 + 150 * i, 1200 + 60 * (i % 3)), (170 + 150 * i, 1204 + 60 * (i % 3))], [.4, 1.7, .4]) for i in range(10)], .3, 60)
    s.pale = .6; [pl.fire(s, (x, y), q) for x, y, q in ((1330, 1010, .22), (1450, 1020, .18), (1560, 1006, .22), (120, 1010, .2))]; s.pale = 1.; s.night(.56, 1040, None, 60, [(1450, 1000, 180), (120, 1000, 90)]); end(s, folder)
def kayamkulam_story_2(folder):
    """De Lannoy lifts his stick, and a row of guards lifts its muskets, all but one."""
    s = Scene('kayamkulam_story_2', 9911); at = (300, 1384); f = ((140, -700), (190, -850)); c = G(at, 1., False, f); one(s, 'lannoy', at, 1., False, ((-104, -620), (-50, -500)), f, ('open', ('fist', lambda: pl.stick(s, (c[0] - 60, c[1] + 40), (c[0] + 250, c[1] - 170), 6, .4), 5)), (.1, .0), head=dict(mouth=.8), seed=9912); rest(s, 'guard', (800, 1384), .84, False, 9913)
    s.pale = .95; [aim(s, 'guard', (x, 1360 - 26 * i), .78 - .03 * i, False, 9914 + i, head=dict(moustache=('down', None, 'thin')[i])) for i, x in reversed(list(enumerate((1010, 1200, 1390))))]; s.pale = .7; pl.tiles(s, 1200, 960, 420, 150); [pl.pillar(s, x, 960, 1240, 18, 'wada', .12) for x in (900, 1100, 1300, 1500)]; palms(s, ((560, 0, 560, .1), (680, 0, 460, -.1), (90, 0, 520, .1)), 1150); s.pale = 1.; GR(s, 1400); end(s, folder, 260, 119)
def kayamkulam_story_3(folder):
    """Maharaja Marthanda Varma waits in the shade of a tree with his sword across his knees."""
    s = Scene('kayamkulam_story_3', 9921); at = (620, 1340); k = 1.12; n, f = ((-110, -250), (-60, -110)), ((130, -250), (150, -110)); one(s, 'marthanda', at, k, False, n, f, ('open', 'open'), (.1, .1), pose='sit', tilt=2, seed=9922, front=lambda H, up, k_, lw: None, sword=lambda H, up, k_, lw: straight(s, (at[0] - 170, at[1] - 78), .0, 480, 1., .8)); s.part([(330, 1360), (420, 1326), (640, 1318), (880, 1330), (940, 1370), (900, 1400), (380, 1404)], .2, 3.4, [([(420, 1360), (640, 1350), (860, 1362)], [.4, 1.8, .4])], .3, 20)
    pl.banyan(s, 300, 1380, 1180, tone=.8); s.pale = .65; [aim(s, 'guard', (x, 1240), .42, False, 9923 + i) for i, x in reversed(list(enumerate((1080, 1210, 1340, 1470))))]; one(s, 'lannoy', (960, 1240), .42, False, ((-104, -620), (-50, -500)), ((140, -700), (190, -850)), seed=9929); palms(s, ((1180, 0, 460, .1), (1540, 0, 520, -.1)), 1130); s.pale = 1.; GR(s, 1404); end(s, folder)
def kayamkulam_truth_1(folder):
    """A lord of Kollam and Maharaja Marthanda Varma sign on a palm leaf, and neither looks at the other."""
    s = Scene('kayamkulam_truth_1', 9931); f = ((140, -250), (260, -190)); b1, b2 = (400, 1384), (1200, 1384); c = G(b1, 1.04, False, f, .2); pen = lambda c, d: (lambda: pl.stick(s, (c[0] - 40 * d, c[1] - 60), (c[0] + 16 * d, c[1] + 40), 3.4, .4, 1.8)); c2 = G(b2, 1.04, True, f, .2)
    one(s, 'kollam', b1, 1.04, False, ((-100, -250), (0, -190)), f, ('open', ('fist', pen(c, 1), 3)), (.1, .2), pose='sit', look_back=True, tilt=8, seed=9932); one(s, 'marthanda', b2, 1.04, True, ((-100, -250), (0, -190)), f, ('open', ('fist', pen(c2, -1), 3)), (.1, .2), pose='sit', look_back=True, tilt=2, sword=False, seed=9933); palmleaf(s, (800, 1262), .0, 330, 1.2); lowtable(s, 800, 1392, 420, 118)
    s.pale = .6; s.army(1150, 420, 1180, 8, 60, .4, foot=1.); s.pale = .7; palms(s, ((110, 0, 720, .1), (1530, 0, 760, -.1), (1420, 0, 560, .1)), 1190); river(s, 1040, 1100, .5); s.pale = 1.; GR(s, 1400); end(s, folder, 300, 120)
def kayamkulam_truth_2(folder):
    """Achyuta Variyar stands in the gap of a wall in the morning, shield raised, his white hair loose."""
    s = Scene('kayamkulam_truth_2', 9941); at = (800, 1330); k = 1.0; f = ((150, -650), (220, -740)); n = ((-130, -600), (-150, -470)); c, h = G(at, k, False, f), G(at, k, False, n); s.shield((c[0] + 34, c[1] - 10), 150, 1., .8, .1); one(s, 'achyuta', at, k, False, n, f, (('fist', lambda: straight(s, tuple(h), 1.2, 420, .95, .5, True), 6), 'fist'), (.0, .0), step=.8, head=dict(hat=loosehair), sword=False, tilt=0, seed=9942)
    for o in ([(-20, 1450, 1), (-20, 560, 1), (330, 548, 1), (420, 640), (400, 760), (520, 860), (500, 1010), (600, 1130), (640, 1290), (700, 1450, 1)], [(1660, 1450, 1), (1660, 540, 1), (1290, 556, 1), (1240, 700), (1270, 820), (1130, 950), (1150, 1090), (1040, 1220), (990, 1340), (930, 1450, 1)]): s.part(o, .2, 4., [([(x, y), (x + 90, y + 3)], [.4, 1.9, .4]) for x, y in ((40, 660), (190, 740), (60, 840), (240, 900), (90, 1010), (330, 1040), (180, 1150), (400, 1190), (90, 1270), (330, 1330), (1500, 660), (1370, 760), (1520, 860), (1320, 940), (1470, 1040), (1260, 1090), (1400, 1190), (1150, 1240), (1500, 1290), (1280, 1340)) if (x < 700) == (o[0][0] < 0)], .32, 60)
    [stonesrow(s, [(x, 1400)], r) for x, r in ((640, 30), (720, 22), (900, 26), (980, 34))]; s.pale = .55; [pl.cannon(s, x, 1160, .34, True, .06) for x in (720, 900, 1060)]; far_(s, [1100, 1092, 1104, 1088, 1100, 1092, 1102]); s.pale = 1.; within(s, s.y < 1090, lambda: s.glow(800, 1080, 330, .5)); end(s, folder)
def kayamkulam_truth_3(folder):
    """Maharaja Marthanda Varma has laid his sword down on a stone step and goes out without it; from a window an old lady of a ruling house looks after him."""
    s = Scene('kayamkulam_truth_3', 9951); one(s, 'marthanda', (980, 1350), .94, False, ((-104, -620), (-60, -500)), ((112, -620), (160, -500)), ('open', 'open'), (.1, .1), step=1.2, tilt=8, sword=False, seed=9952); straight(s, (330, 1236), .02, 420, 1., .8); s.part([(180, 1256, 1), (800, 1250, 1), (806, 1330, 1), (174, 1336, 1)], .12, 3.4, [([(220, 1300), (760, 1294)], [.4, 1.6, .4])], .3, 24); s.part([(110, 1336, 1), (900, 1330, 1), (910, 1404, 1), (100, 1410, 1)], .18, 3.4, (), .3, 20)
    view = lambda: one(s, 'oldlady', (420, 1130), .70, False, ((-60, -560), (30, -470)), ((104, -560), (50, -460)), tilt=8, seed=9953); within(s, (s.x > 270) & (s.x < 580) & (s.y > 420) & (s.y < 820), view); s.pale = .9; pl.window(s, 425, 820, 155, 400, 'square', 0); s.pale = .8
    x0, x1 = 1220, 1530; [s.part(q, .2, 3.4, (), .28, 14) for q in (pl.box(x0 - 50, 420, x1 + 50, 480), pl.box(x0 - 40, 480, x0, 1370), pl.box(x1, 480, x1 + 40, 1370))]; within(s, (s.x > x0) & (s.x < x1) & (s.y > 480), lambda: (palms(s, ((1420, 0, 560, .1),), 1180), river(s, 1090, 1180, .5), s.glow(1380, 1080, 300, .7))); s.pale = 1.; GR(s, 1410); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
