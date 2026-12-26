#!/usr/bin/env python3
"""Story drawings of the first thousand years: King Porus at the Hydaspes, Samrat Ashoka in Kalinga, Samrat Samudragupta and the three kings.

    OVER=1.5 python3 tools/blender/story_ancient.py <folder> <names…>

Figures, animals and brush come from storykit.py; here are the dress and the gear of those centuries.
Turban with a round knot in front, cloth round the hips, shawl, heavy round earrings, bows as tall as a man, long hide shields: the gateways of Sanchi and the relief of Kanaganahalli. Linen armour, bronze helmets, long pikes: Greek art. Coat, trousers and long curls: the gold coins of the Guptas."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, thick, unit, V3
from story_drawings import RIDGE, GR, WHO, person, within

ring = lambda c, r, n=9, sq=1.: [(c[0] + r * sq * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 6.2832, n + 1)[:-1]]


# ---------------------------------------------------------------- heads (points of the head: the face looks right, the ear is at 520, 780)
def earring(s, H, lw, c=(546, 922), r=40): s.part(ring((c[0], c[1]), r, 9, .8), 0., 2. * lw, [([(c[0] - 7, c[1]), (c[0] + 7, c[1])], 5.)], .3, 10, 0, H)
def turban(knot=1., rings=True):
    """Wound close round the head; the ends are tied into a round knot over the brow."""
    def draw(s, H, tone, saffron, lw, b, f):
        if rings: earring(s, H, lw)
        if knot:
            c = V3(800, 338); r = 92 * knot; q = [tuple(c + V3(x, y) * r) for x, y in ((-.72, .62), (-1.02, 0), (-.78, -.74), (0, -1.05), (.76, -.74), (1.02, .02), (.72, .66), (0, .82))]
            s.part(q, tone, 2.8 * lw, [([c + V3(-.62 + .31 * i, .7) * r, c + V3(-.95 + .475 * i, -.1) * r, c + V3(-.52 + .26 * i, -.86) * r], np.array([1.8, 1.8, .5])) for i in range(5)] , .24, 16, saffron, H, deco=lambda: band(H, [tuple(c + V3(x, y) * r) for x, y in ((-.74, .66), (0, .84), (.76, .66))], 9, 15, m='stud', lw=1.3))
        o = [(512, 700), (452, 610), (430, 490), (478, 372), (590, 306), (730, 300), (842, 362), (884, 450), (866, 526), (782, 506), (690, 528), (590, 604)]; F = [(p, np.array([1., 2.6, 1.6, .6])) for p in ([(450, 590), (570, 460), (720, 400), (880, 430)], [(436, 520), (540, 390), (690, 336), (846, 372)], [(486, 660), (600, 520), (740, 456), (878, 470)], [(470, 400), (560, 340), (660, 316)], [(560, 330), (640, 420), (780, 486), (868, 506)])]
        s.part(o, tone, 3. * lw, F, .2, 20, saffron, H)
    return draw
def lock(s, H, pts, w, tone, lw): a, c = thick(sp(pts, 40), [w * .5, w, w * .9, w * .2]); s.part([(*a[0], 1), *map(tuple, a[7:-4:8]), (*a[-1], 1), *map(tuple, c[-8:4:-8]), (*c[0], 1)], tone, 1.7 * lw, [(a[4:36:7] * (1 - t) + c[4:36:7] * t, [.5, 1.5, .3]) for t in (.28, .52, .76)], .24, 8, 0, H, dry=.25)
def waves(s, H, tone, saffron, lw, b, f):
    """Alexander: thick short waves to the nape, two locks rise from the middle of the brow."""
    for p, w in (([(812, 470), (838, 410), (880, 384), (916, 430)], 26), ([(806, 470), (796, 410), (760, 372), (712, 392)], 26), ([(700, 500), (690, 560), (640, 600), (650, 660)], 26), ([(640, 520), (600, 600), (610, 660), (572, 720)], 28), ([(560, 560), (520, 650), (546, 710), (500, 780)], 30), ([(500, 640), (460, 740), (500, 830), (470, 910)], 32), ([(540, 800), (500, 860), (530, 930), (500, 990)], 28), ([(790, 400), (720, 350), (640, 350), (590, 400)], 32), ([(800, 450), (720, 430), (660, 450), (620, 510)], 30), ([(690, 340), (600, 330), (530, 390), (510, 470)], 34), ([(640, 440), (570, 450), (520, 520), (490, 610)], 32), ([(560, 380), (490, 440), (470, 530), (450, 620)], 32)): lock(s, H, p, w, .22, lw)
    s.part([(560, 820), (480, 760), (456, 600), (490, 440), (600, 340), (740, 330), (840, 400), (852, 500), (780, 480), (680, 520), (600, 620), (580, 740)], .5, 1.6 * lw, (), .2, 16, 0, H)
def curls(cap=True, long=1., tie=False):
    """Long curling hair on the shoulders; cap: the close cap with a string of pearls that the Gupta coins show; tie: only a cloth round the brow."""
    def draw(s, H, tone, saffron, lw, b, f):
        if cap: earring(s, H, lw, (596, 936), 34)
        L = long; y = lambda v: 700 + (v - 700) * L
        for p, w in (([(604, 640), (572, 760), (606, 880), (566, 990), (590, 1070)], 25), ([(566, 640), (520, 760), (552, 900), (504, 1020), (540, 1120)], 28), ([(530, 620), (466, 760), (500, 900), (440, 1030), (478, 1140)], 30), ([(500, 600), (420, 740), (450, 880), (388, 1000), (420, 1100)], 30), ([(476, 580), (390, 700), (410, 820), (350, 930), (372, 1010)], 28)): lock(s, H, [(a, y(c)) for a, c in p], w, .34, lw)
        if cap:
            band(H, [(520, 640), (600, 560), (720, 500), (864, 486)], 13, 24, m='stud', lw=1.5); H.ink(); q = sp([(520, 640), (600, 560), (720, 500), (864, 486)], 40); m = H.inside(np.concatenate([q - (0, 13), (q + (0, 13))[::-1]])); s.done(m)
            s.part([(505, 650), (468, 540), (500, 420), (600, 336), (730, 322), (830, 376), (872, 486), (720, 500), (600, 560)], tone, 2.8 * lw, [([(560, 580), (590, 450), (660, 340)], [.6, 2., .4]), ([(660, 520), (690, 420), (720, 330)], [.5, 1.8, .4]), ([(760, 490), (780, 420), (780, 350)], [.4, 1.6, .3])], .22, 18, saffron, H)
        else:
            if tie: q = sp([(500, 640), (600, 560), (720, 506), (866, 490)], 40); s.part([(*(q[0] - (0, 20)), 1), *map(tuple, q[8:-4:8] - (0, 20)), (*(q[-1] - (0, 20)), 1), (*(q[-1] + (0, 14)), 1), *map(tuple, q[-8:4:-8] + (0, 14)), (*(q[0] + (0, 16)), 1)], tone, 2. * lw, [(q[4:-4:8], [.5, 1.4, .5])], .2, 8, saffron, H)
            H.hairs([(700, 326), (560, 400), (490, 540), (500, 660)], [(850, 420), (740, 440), (630, 540), (600, 660)], 110, 2.1, stray=14); H.ink(); s.part([(600, 660), (500, 670), (466, 560), (490, 420), (600, 326), (740, 316), (840, 390), (866, 494), (720, 500), (620, 570)], .5, 2. * lw, (), .2, 16, 0, H)
    return draw
def helmet(s, H, tone, saffron, lw, b, f):
    """Bronze, of the time of Alexander: the crown leans forward into a point, a rim over the brow, a cheek plate."""
    s.part([(560, 610, 1), (690, 566), (752, 580, 1), (742, 700), (770, 800), (800, 890), (770, 950), (700, 930), (630, 850), (590, 740)], tone, 2.2 * lw, [([(606, 640), (690, 600), (726, 604)], [.6, 1.4, .5]), ([(616, 700), (660, 830), (750, 916)], [.4, 1.5, .3])], .26, 16, 0, H)
    s.part([(500, 640, 1), (600, 580), (730, 524), (890, 500, 1), (884, 536, 1), (740, 560), (620, 612), (520, 676, 1)], .06, 2.4 * lw, [([(560, 622), (700, 556), (880, 520)], [.4, 1.2, .4])], .2, 10, 0, H)
    s.part([(500, 650, 1), (462, 540), (486, 410), (570, 310), (670, 250), (760, 196), (850, 190), (892, 236), (866, 286), (818, 300), (850, 390), (872, 500, 1), (730, 526), (600, 582)], tone, 3. * lw, [([(800, 200), (836, 240), (820, 290)], [.4, 1.8, .4]), ([(540, 570), (560, 430), (680, 300)], [.4, 2., .3]), ([(640, 540), (660, 420), (770, 290)], [.3, 1.4, .3])], .3, 24, 0, H)
    s.part([(520, 660, 1), (500, 650, 1), (450, 740), (430, 850), (470, 880), (520, 860), (560, 800, 1)], tone, 2.2 * lw, (), .3, 14, 0, H)
def highcap(s, H, tone, saffron, lw, b, f):
    """A king of the plain: a tall cap of cloth in a jewelled band, hair on the nape."""
    earring(s, H, lw); q = sp([(510, 650), (600, 570), (720, 516), (868, 500)], 40); band(H, q[::4], 18, 30, m='flower', lw=1.5); H.ink(); s.part([(*(q[0] - (0, 22)), 1), *map(tuple, q[8:-4:8] - (0, 22)), (*(q[-1] - (0, 22)), 1), (*(q[-1] + (0, 22)), 1), *map(tuple, q[-8:4:-8] + (0, 22)), (*(q[0] + (0, 22)), 1)], 0, 2. * lw, (), .16, 10, 0, H)
    s.part([(512, 640, 1), (500, 480), (530, 300), (620, 210), (720, 196), (800, 250), (850, 380), (866, 490, 1), (720, 500), (600, 552)], tone, 3. * lw, [([(566, 580), (580, 380), (650, 220)], [.5, 2.2, .4]), ([(660, 520), (670, 360), (710, 210)], [.5, 2., .4]), ([(766, 496), (768, 360), (756, 230)], [.4, 1.8, .3]), ([(506, 470), (660, 380), (838, 340)], [.4, 1.5, .3])], .24, 22, saffron, H)
    for p, w in (([(560, 640), (510, 760), (540, 880), (500, 990)], 30), ([(520, 640), (450, 760), (470, 880), (430, 960)], 30)): lock(s, H, p, w, .02 if highcap.grey else .34, lw * (.7 if highcap.grey else 1.))
highcap.grey = False
def topknot(s, H, tone, saffron, lw, b, f):
    """Hair drawn up and tied in a knot at the back of the crown."""
    s.part([(560, 380), (490, 370), (440, 300), (470, 220), (550, 200), (620, 250), (620, 340)], .4, 2.4 * lw, [([(580, 370), (510, 300), (540, 220)], [.5, 2., .4]), ([(600, 340), (560, 280), (590, 240)], [.4, 1.6, .3])], .3, 14, 0, H); H.hairs([(560, 366), (500, 480), (490, 640), (540, 820)], [(840, 480), (720, 500), (620, 600), (590, 780)], 120, 2.2, stray=10); H.ink(); s.part([(548, 830), (490, 700), (470, 560), (510, 420), (600, 346), (740, 330), (840, 400), (858, 500), (800, 480), (700, 510), (620, 600), (590, 720), (580, 820)], .42, 2. * lw, (), .2, 16, 0, H)


# ---------------------------------------------------------------- dress (points of man(): near side is -x)
def shawl(tone=.06, saffron=0., border='leaf'):
    """A long cloth over the far shoulder, across the breast and under the near arm, its end thrown back."""
    def draw(H, up, k, lw):
        s = draw.s; q = [up(p) for p in ((66, -834, 1), (84, -800), (76, -756, 1), (40, -690), (-14, -612), (-70, -548, 1), (-84, -600), (-86, -668, 1), (-44, -716), (0, -776), (26, -846, 1))]; F = [([up(p) for p in P], w) for P, w in ((((76, -790), (24, -690), (-74, -574)), [.4, 2.2, .5]), (((62, -812), (12, -712), (-78, -600)), [.4, 2.4, .5]), (((48, -826), (0, -734), (-82, -626)), [.4, 2., .5]), (((36, -838), (-12, -748), (-84, -650)), [.4, 1.7, .4]))]
        s.part(q, tone, lw * .95, F, .2, 16 * k, saffron, H, deco=lambda: band(H, [up(p) for p in ((74, -758), (36, -684), (-18, -606), (-68, -556))], 6, 10, m=border, lw=1.2))
    return draw
def breastband(tone=.3):
    """A broad crossed strap, all that covers the chest of these soldiers."""
    def draw(H, up, k, lw):
        s = draw.s; s.part([up(p) for p in ((-88, -806, 1), (-52, -826, 1), (10, -700), (76, -572, 1), (68, -536, 1), (30, -560), (-34, -686))], tone, lw * .8, [([up(p) for p in ((-70, -812), (-4, -690), (70, -556))], [.4, 1.3, .4])], .22, 10 * k, 0, H)
    return draw
def scales(s, H, up, poly, k, x0=-84, x1=84, y0=-840, y1=-540, d=17):
    """Rows of small overlapping plates."""
    m = H.inside(sp([up(p) for p in poly], 160))
    for j, y in enumerate(np.arange(y0, y1, d * .8)):
        for x in np.arange(x0 + (j % 2) * d / 2, x1, d):
            c = up((x, y)); i, h = (np.array(H.to(c))).astype(int)
            if 0 <= h < m.shape[0] and 0 <= i < m.shape[1] and m[h, i]: H.f([up((x - d * .48, y - 2)), up((x - d * .36, y + d * .5)), up((x, y + d * .74)), up((x + d * .36, y + d * .5)), up((x + d * .48, y - 2))], [.5, 1.4, .5], n=9)
def plates(tone=.26, both=False):
    """Armour of small plates without sleeves. both=False: it hangs from the far shoulder only, the near one is bare, as Arrian tells of King Porus."""
    def draw(H, up, k, lw):
        s = draw.s; o = ((-46, -834, 1), (-20, -806), (10, -796), (34, -810), (48, -834, 1), (74, -814), (86, -776), (80, -700), (82, -640), (70, -590), (72, -530, 1), (0, -516), (-68, -530, 1), (-68, -590), (-84, -650), (-92, -716), (-90, -780), (-74, -816)) if both else ((36, -834, 1), (58, -834), (82, -806), (92, -770), (84, -706), (84, -640), (70, -590), (72, -530, 1), (0, -516), (-68, -530, 1), (-68, -590), (-84, -650), (-94, -706, 1), (-50, -726), (-6, -764))
        rim = ((-46, -830), (-20, -802), (10, -792), (34, -806), (48, -830)) if both else ((38, -828), (-2, -758), (-48, -720), (-90, -700)); s.part([up(p) for p in o], tone, lw, [], .24, 22 * k, 0, H, deco=lambda: (band(H, [up(p) for p in rim], 7, 11, m='stud', lw=1.3), band(H, [up(p) for p in ((-66, -541), (0, -528), (70, -541))], 7, 11, m='stud', lw=1.3), scales(s, H, up, [p[:2] for p in o], k)))
    return draw
def linen(tone=.0, muscle=False):
    """Greek armour: stiff layers of linen, two flaps over the shoulders tied on the breast, strips below the belt. muscle: a breastplate of bronze."""
    def draw(H, up, k, lw):
        s = draw.s; u = lambda *q: [up(p) for p in q]
        for sg in (-1, 1): x = lambda v: sg * v + 2; s.part(u((x(28), -838, 1), (x(62), -828), (x(74), -800), (x(56), -752), (x(38), -720, 1), (x(16), -728, 1), (x(26), -780)), tone, lw * .85, [(u((x(56), -812), (x(48), -770), (x(30), -730)), [.4, 1.2, .3])], .2, 10 * k, 0, H); H.b(u((x(26), -724), (x(14), -704), (x(4), -690)), [1.6, 1.4, .6], dry=.1)
        H.ink()
        for i in range(8): x = -70 + 20 * i; s.part(u((x - 9, -536, 1), (x + 10, -536, 1), (x + 12, -452, 1), (x - 11, -450, 1)), tone, lw * .75, [], .18, 8 * k, 0, H, deco=lambda: H.f(u((x - 9, -462), (x + 10, -463)), [1., 1.4, 1.]))
        o = ((-40, -838, 1), (0, -806), (42, -838, 1), (72, -816), (78, -780), (76, -700), (76, -536, 1), (0, -526), (-74, -536, 1), (-80, -700), (-84, -780), (-76, -816)); F = [(u((-60, -690), (-30, -672), (0, -684)), [.4, 2., .3]), (u((56, -690), (32, -672), (12, -684)), [.4, 1.8, .3]), (u((4, -680), (5, -620), (3, -560)), [.3, 1.4, .3]), (u((-46, -640), (-24, -632), (-6, -640)), [.3, 1.3, .2]), (u((46, -640), (28, -632), (14, -640)), [.3, 1.2, .2])] if muscle else [(u((-78, -640), (0, -626), (76, -640)), [.8, 1.3, .8]), (u((-77, -610), (0, -597), (76, -610)), [.8, 1.3, .8])]
        s.part(u(*o), .16 if muscle else tone, lw, F, .24, 20 * k, 0, H, deco=lambda: band(H, u((-74, -548), (0, -537), (74, -548)), 9, 15, m='leaf', lw=1.4))
    return draw
def cloak(tone=.18, saffron=0., low=-250):
    """Hangs from both shoulders down the back; drawn behind him."""
    def draw(ab): s = draw.s; q = [ab(p) for p in ((-40, -836, 1), (-90, -800), (-124, -690), (-150, -520), (-176, low, 1), (-110, low + 16), (-40, low + 2), (40, low + 14, 1), (60, -500), (20, -800))]; q = [(*a, *p[2:]) for a, p in zip(q, ((0, 0, 1), (0, 0), (0, 0), (0, 0), (0, 0, 1), (0, 0), (0, 0), (0, 0, 1), (0, 0), (0, 0)))]; s.part(q, tone, 3., [([ab(a), ab(b), ab(c)], [.4, 2.6, .6]) for a, b, c in (((-70, -790), (-104, -600), (-140, low + 6)), ((-60, -760), (-84, -560), (-104, low + 10)), ((-50, -700), (-60, -500), (-70, low + 6)))], .24, 24, saffron)
    return draw


def longsword(H, up, k, lw):
    """Straight and broad, in a plain sheath at the near hip, as on the gateways of Sanchi and the coins of the Guptas."""
    s = longsword.s; p = lambda x, y: up((x, y)); d = unit(V3(-.46, .89)); n = V3(d[1], -d[0]); o = V3(34, -520); q = lambda a, w: up(tuple(o + d * a + n * w))
    s.part([(*q(-62, -8), 1), q(-68, 0), (*q(-62, 8), 1), (*q(-8, 6), 1), (*q(-8, -6), 1)], .3, lw * .7, [([q(-50 + 11 * i, -6), q(-50 + 11 * i, 6)], 1.1) for i in range(4)], .24, 5, 0, H); s.part([(*q(-8, -22), 1), (*q(-8, 22), 1), (*q(4, 20), 1), (*q(4, -20), 1)], .24, lw * .7, (), .24, 5, 0, H); s.part([(*q(4, -13), 1), (*q(4, 13), 1), q(150, 14), q(280, 12), (*q(318, 0), 1), q(280, -12), q(150, -14)], .5, lw * .8, [([q(24, -13), q(24, 13)], 1.6), ([q(36, -13), q(36, 13)], 1.6), ([q(270, -11), q(270, 11)], 1.6)], .26, 9, 0, H)
longsword.__name__ = 'draw'


def clad(s, z):
    """The makers of dress need the picture they paint into."""
    for q in ('over', 'front', 'behind', 'sword'):
        if z.get(q) is not None and callable(z[q]) and z[q].__name__ == 'draw': z[q].s = s
    return z


# ---------------------------------------------------------------- arms and gear
def bow(s, c, h, flip=False, k=1., lean=0., belly=.13):
    """Unstrung hand to hand as tall as a man; c: where the hand holds it, h: its height."""
    d = -1 if flip else 1; R = lambda x, y: (c[0] + d * (x * math.cos(lean) - y * math.sin(lean)), c[1] + x * math.sin(lean) + y * math.cos(lean)); q = sp([R(-h * belly, -h * .5), R(-h * .03, -h * .36), R(0, -h * .12), R(0, h * .12), R(-h * .03, h * .36), R(-h * belly, h * .5)], 80); a, b = thick(q, [2.4 * k, 6 * k, 8 * k, 8 * k, 6 * k, 2.4 * k]); s.part([(*a[0], 1), *map(tuple, a[8:-4:8]), (*a[-1], 1), (*b[-1], 1), *map(tuple, b[-8:4:-8]), (*b[0], 1)], .34, 2.2, [([a[i], b[i]], 1.4) for i in (14, 17, 62, 65)], .24, 5); s.P.b([q[0], q[-1]], [1.2, 1.3, 1.2], dry=.1, tone=.8 * s.pale); s.P.ink()
def longshield(s, foot, h, w, k=1., tone=.30, turn=0.):
    """Of raw hide, narrower than its bearer and nearly as tall; it stands on the ground."""
    H = s.at(*foot, 1., turn); o = [(-w * .5, -6), (-w * .5, -h * .5), (-w * .48, -h * .86), (-w * .3, -h * .97), (0, -h), (w * .3, -h * .97), (w * .48, -h * .86), (w * .5, -h * .5), (w * .5, -6), (0, 2)]; i = [(x * .80, y * .945 - h * .022) for x, y in o]; s.part(o, tone, 3. * k, [([(-w * .2, -h * .8), (-w * .16, -h * .5), (-w * .2, -h * .2)], [.3, 1.6, .3]), ([(w * .1, -h * .7), (w * .14, -h * .45), (w * .1, -h * .15)], [.3, 1.4, .3])], .24, w * .2, 0, H, deco=lambda: band(H, [*i, i[0]], w * .035, w * .08, m='stud', lw=1.3))
def pike(s, a, z, k=1.): s.spear(a, z, 4.2 * k, 62 * k, .4)
def harp(s, at, k=1., flip=False):
    """The arched harp of the coin of Samudragupta: a boat-shaped body on the lap, a curved neck, seven strings."""
    H = s.at(*at, k, 0, flip); neck = [(150, -10), (196, -60), (204, -150), (164, -236)]; A = sp(neck, 40); [H.b([A[8 + 4 * i], (-104 + 34 * i, -22)], [1., 1.1, 1.], dry=.05) for i in range(7)]; H.ink(); a, c = thick(A, [11, 9, 8, 6]); s.part([(*a[0], 1), *map(tuple, a[7:-4:8]), (*a[-1], 1), (*c[-1], 1), *map(tuple, c[-8:4:-8]), (*c[0], 1)], .34, 2.4 * k, (), .24, 6, 0, H); s.part([(-150, -34, 1), (-60, -20), (60, -16), (170, -26, 1), (150, 20), (60, 44), (-50, 40), (-130, 8)], .24, 3. * k, [([(-130, -14), (0, 6), (150, -4)], [.4, 1.5, .4]), ([(-100, 12), (0, 28), (110, 18)], [.3, 1.4, .3])], .28, 20, 0, H)
def chariot(s, x, y, k=1., flip=False, sunk=0.):
    """A light car on two wheels, open behind, a rail round it. x, y: the ground under the axle. Gives back the end of the pole."""
    d = -1 if flip else 1; X = lambda a, b: (x + d * a * k, y + b * k); r = 118 * k; pl.wheel(s, (x, y - r + sunk * k), r, .3, 12); P = lambda *q: [(*X(*p[:2]), *p[2:]) for p in q]
    s.part(P((-150, -150, 1), (120, -150, 1), (128, -176, 1), (-156, -176, 1)), .34, 3., (), .24, 10); top = [(-130, -300), (-60, -350), (50, -380), (126, -372)]; pl.stick(s, X(126, -372), X(120, -170), 6 * k, .4); pl.stick(s, X(-126, -300), X(-136, -170), 6 * k, .4); [pl.stick(s, X(v, np.interp(v, (-130, -60, 50, 126), (-300, -350, -380, -372))), X(v, -172), 4 * k, .4, 1.6) for v in (-70, -10, 50)]
    s.part([*[(*X(*p), 1) if i in (0, 3) else X(*p) for i, p in enumerate(top)], (*X(130, -340), 1), X(50, -346), X(-60, -316), (*X(-126, -268), 1)], .2, 2.6, (), .22, 8); s.part(P((-128, -270, 1), (-60, -318), (50, -348), (124, -342, 1), (120, -176, 1), (-134, -176, 1)), .12, 2.4, [(P((-100 + 40 * i, -290), (-98 + 40 * i, -230), (-100 + 40 * i, -180)), [.3, 1.2, .3]) for i in range(6)], .2, 20)
    e = X(470, -330); a, c = thick(sp([X(120, -160), X(260, -170), X(380, -250), e], 40), [9 * k, 8 * k, 7 * k, 6 * k]); s.part([(*a[0], 1), *map(tuple, a[7:-4:8]), (*a[-1], 1), (*c[-1], 1), *map(tuple, c[-8:4:-8]), (*c[0], 1)], .4, 2.4, (), .24, 6); s.pale *= .7; pl.wheel(s, (x + d * 40 * k, y - r - 10 * k + sunk * k), r * .97, .3, 12); s.pale /= .7; return e


WHO.update(
    ashoka=dict(dress='dhoti_long', skirt=.04, jewel=True, sword=longsword, over=shawl(.06, .5), step=.35, head=dict(hat=turban(), moustache='down', saffron=.5, face=dict(nose=-.1, hook=-.6, brow=.2, chin=.3, jaw=1., lip=.8, mature=.0, skin=.2))),
    maurya=dict(dress='dhoti', skirt=.05, jewel=False, over=breastband(), head=dict(hat=turban(.8, False), moustache='down', tone=.10, face=dict(skin=.5))),
    kalinga=dict(dress='dhoti', skirt=.06, jewel=False, head=dict(hat=topknot, moustache='thin', face=dict(skin=.6))), kalinga_turban=dict(dress='dhoti', skirt=.03, jewel=False, head=dict(hat=turban(.0, False), moustache='down', tone=.05, face=dict(skin=.5))),
    kalingawife=dict(dress='sari', coat=.26, skirt=.10, pattern=(50, .8), head=dict(hat='veil', moustache=None, tone=.10)),
    porus=dict(dress='dhoti_long', skirt=.04, jewel=False, over=plates(), sword=longsword, sash=.5, head=dict(hat=turban(.7), moustache='down', beard='short', saffron=.5, face=dict(nose=.7, hook=.5, brow=.7, chin=.6, jaw=.5, mature=.3, skin=.3))),
    porusson=dict(dress='dhoti', skirt=.04, jewel=False, over=plates(.22, True), sash=.5, head=dict(hat=turban(.7), moustache='thin', saffron=.4, face=dict(nose=.5, hook=.4, brow=.2, chin=.4, jaw=-.3, mature=-1, skin=.2))),
    paurava=dict(dress='dhoti', skirt=.05, jewel=False, over=breastband(), head=dict(hat=turban(.0, False), moustache='down', beard='short', tone=.10, face=dict(skin=.5))),
    alexander=dict(dress='kilt', coat=.03, skirt=.03, plain=True, barelegs=True, boots=True, hem=None, over=linen(muscle=True), behind=cloak(.20), jewel=False, barearms=True, sash=None, head=dict(hat=waves, moustache=None, face=dict(nose=.0, hook=-.8, brow=.5, chin=.6, jaw=.2, lip=.6, mature=-.8, skin=-1.))),
    greek=dict(dress='kilt', coat=.06, skirt=.06, plain=True, barelegs=True, boots=True, hem=None, over=linen(), jewel=False, barearms=True, sash=None, head=dict(hat=helmet, moustache=None, tone=.22, face=dict(hook=-.4, skin=-.8))),
    samudragupta=dict(dress='kilt', coat=.05, skirt=.05, plain=True, boots=True, leg=.04, pattern=(46, .7), sash=.5, head=dict(hat=curls(), moustache='thin', saffron=.5, face=dict(nose=.3, hook=-.2, brow=.1, chin=.5, jaw=.5, mature=-.6, skin=.1))),
    gupta=dict(dress='kilt', coat=.16, skirt=.08, plain=True, boots=True, leg=.10, head=dict(hat=curls(False, .8, True), moustache='down', tone=.05, face=dict(skin=.4))),
    plainking=dict(dress='dhoti_long', skirt=.05, over=shawl(.10), head=dict(hat=highcap, moustache='down', tone=.10)))


def one(s, who, at, k, flip=False, near=((-104, -620), (-60, -500)), far=((104, -630), (150, -520)), hands=('open', 'open'), turns=(.1, .1), **z):
    q = {n: WHO[who][n] for n in ('over', 'behind', 'sword', 'front') if n in WHO[who]}; return person(s, who, at, k, flip, near, far, hands, turns, **clad(s, {**q, **z}))
def held(s, at, k, flip, j, h, **z):
    """A tall bow in the hand j[1] of one(): for hands."""
    d = unit(V3(*j[1]) - V3(*j[0])) * 34; c = (at[0] + (-1 if flip else 1) * (j[1][0] + d[0]) * k, at[1] + (j[1][1] + d[1]) * k); return ('fist', lambda: bow(s, c, h * k, flip, k, **z), 7 * k)      # in the closed fingers, not at the wrist
def guard(s, who, at, k, flip=False, arm='bow', seed=1, **z):
    """A soldier who waits: with his tall bow, with spear and long shield, or with both hands free."""
    if arm == 'bow': f = ((106, -640), (176, -640)); return one(s, who, at, k, flip, ((-104, -620), (-50, -510)), f, ('open', held(s, at, k, flip, f, 900)), (.1, -.2), seed=seed, **z)
    if arm == 'shield': longshield(s, (at[0] + (-1 if flip else 1) * 44 * k, at[1] + 10 * k), 640 * k, 210 * k, k); return one(s, who, at, k, flip, ((-124, -620), (-150, -740)), ((100, -620), (44, -640)), (('spear', 300, .0), 'open'), (.2, .2), seed=seed, **z)
    return one(s, who, at, k, flip, seed=seed, **z)
def onelephant(s, at, k, who, flip=False, near=((-70, -260), (20, -190)), far=((110, -190), (196, -110)), hands=('open', 'fist'), turns=(.0, .0), driver='maurya', m=.64, legs='stand', seed=5, lean=0., tilt=0., pattern=True, **z):
    """A king on the back of his elephant, the driver on its neck."""
    on = s.mount(at, k, flip); a = on((585, 70)); q = {n: WHO[who][n] for n in ('over', 'behind') if n in WHO[who]}; one(s, who, (a[0], a[1] - 4), m * k / .9, flip, near, far, hands, turns, pose='sit', lean=lean, tilt=tilt, seed=seed, **{'sword': False, **z}); s.part([(*on((430, 62)), 1), (*on((760, 62)), 1), (*on((754, 120)), 1), (*on((440, 120)), 1)], .10, 3.2, (), .2, 8, deco=lambda: band(s.P, [on((438, 92)), on((752, 92))], 16 * k, 26 * k, m='leaf'))
    b = on((842, 206)); one(s, driver, (b[0], b[1] - 4), .5 * k / .9, flip, ((100, -190), (170, -196)), None, ('fist', None), (0., 0.), pose='sit', lean=8, seed=seed + 1, over=None); s.elephant(at, k, flip, legs=legs, pattern=pattern); return on


# ---------------------------------------------------------------- King Porus at the Hydaspes
def hydaspes_story_1(folder):
    """King Porus on his war elephant on the river bank; before him a messenger bows. He does not bow back."""
    s = Scene('hydaspes_story_1', 701); one(s, 'greek', (1475, 1376), .80, True, ((-92, -600), (30, -560)), ((96, -640), (60, -560)), ('open', 'open'), (.0, -.2), lean=20, tilt=18, step=.2, seed=731, head=dict(hat=waves, tone=0.), over=None)
    onelephant(s, (560, 1370), .86, 'porus', near=((-110, -270), (30, -236)), far=((116, -270), (188, -196)), tilt=10, hands=('open', 'open'), driver='paurava', seed=732)
    s.pale = .62; [chariot_team(s, x, y, .34, seed=i) for i, (x, y) in enumerate(((1400, 1010), (1130, 1000)))]; s.pale = .5; s.elephant((120, 1010), .30, legs='stand'); s.pale = .7; pl.water(s, 1040, 1130, 700, 1620, .14, 26); s.pale = .55; RIDGE(s, [900, 890, 905, 880, 890, 870, 880, 865, 875], .09, 50, 7); s.pale = 1.; s.sky(520, .12, 3); s.ground(1390, 40, 1600, 12, .4); GR(s, ((70, 1.), (1080, .8), (1570, 1.))); s.save(folder, 1404, 1438)
def chariot_team(s, x, y, k, flip=False, seed=0, who='paurava'):
    """A chariot with its driver and two horses, small, for the background."""
    d = -1 if flip else 1; [s.horse((x + d * (640 + 34 * i) * k, y - 8 * i), k * .92, flip, legs='stand' if (seed + i) % 2 else 'walk', tone=.12 + .10 * i, seed=6 + i, cloth=False) for i in range(2)]; one(s, who, (x - d * 6 * k, y - 172 * k), k * .84, flip, ((-104, -620), (60, -590)), ((104, -630), (170, -560)), ('fist', 'fist'), (.1, .1), seed=760 + seed); chariot(s, x, y, k, flip)
def hydaspes_story_2(folder):
    """Rain and lightning: three soldiers of Alexander carry a boat on their shoulders through dark trees."""
    s = Scene('hydaspes_story_2', 702); k = .86; X = (330, 740, 1150)
    pl.rain(s, 200, .22, 40, 1390, .5, 80)
    for i, x in enumerate(X): one(s, 'greek', (x, 1360 + 10 * (i % 2)), k, False, ((-136, -690), (-92, -806)), ((104, -640), (150, -520)), ('open', 'open'), (.2, .1), step=.5 + .2 * (i % 2), lean=4, seed=740 + i)
    pl.hull(s, 750, 670, 1330, 190, .5, .3, .26, 3); bolt(s, [(1290, 40), (1240, 150), (1300, 170), (1210, 330), (1262, 340), (1190, 470)])
    s.pale = .75; [trunk_(s, x, 1260, h, w) for x, h, w in ((90, 1330, 46), (560, 1310, 34), (980, 1340, 42), (1480, 1330, 52))]; [pl.roots(s, x, 1262, w * 1.5) for x, w in ((90, 46), (560, 34), (980, 42), (1480, 52))]; s.pale = .5; pl.water(s, 1110, 1230, 60, 1600, .2, 24); s.pale = .55; pl.forest(s, 1110, 500, 900, 90, seed=3); s.pale = 1.; pl.path(s, [(40, 1300), (700, 1330), (1600, 1300)], 30, 60); s.ground(1392, 40, 1600, 12, .4); s.night(.40, 1080, None, 0, ()); s.save(folder, 1404, 1438)
def bolt(s, q):
    """Lightning: bare paper with a thin edge."""
    q = np.asarray(q, float); a = q + (7, 0); m = s.P.inside(np.concatenate([q, a[::-1]])); s.P.f(q, .8, raw=True, wob=.2); s.P.ink(tone=.5); s.done(m)
def trunk_(s, x, y, h, w):
    """A great tree whose crown is above the picture."""
    q = sp([(x, y), (x + 8, y - h * .3), (x - 6, y - h * .65), (x + 10, y - h)], 40); pl.trunk(s, q, [w * .75, w * .5, w * .42, w * .4], .5)
def hydaspes_truth_1(folder):
    """A driver kneels in the wet clay and pushes with both arms at the wheel of a chariot; his king's son jumps down to help."""
    s = Scene('hydaspes_truth_1', 703); pl.rain(s, 170, .20, 40, 1390, .45, 70); one(s, 'paurava', (300, 1390), 1.02, False, ((-30, -420), (120, -380)), ((130, -400), (236, -330)), ('open', 'open'), (-.2, -.2), pose='kneel', lean=16, seed=751)
    one(s, 'porusson', (1060, 1396), .92, True, ((-120, -640), (-196, -560)), ((110, -650), (196, -640)), ('open', 'open'), (.2, .0), feet=((-80, -34), (104, -6)), step=.4, lean=12, seed=752)
    y = 1450; pl.wheel(s, (650, y - 210), 200, .3, 12); mud(s, 1386, 380, 940, 3)
    d = lambda a, b: (650 + a * 1.75, y - 20 + b * 1.6); s.part([(*d(-150, -150), 1), (*d(160, -150), 1), (*d(166, -178), 1), (*d(-156, -178), 1)], .34, 3.4, (), .24, 10); s.part([(*d(-134, -262), 1), d(-60, -306), d(60, -330), (*d(150, -326), 1), (*d(154, -176), 1), (*d(-138, -176), 1)], .14, 3., [([d(-104 + 42 * i, -290), d(-102 + 42 * i, -230), d(-104 + 42 * i, -180)], [.3, 1.4, .3]) for i in range(6)], .22, 24, deco=lambda: band(s.P, [d(-134, -254), d(-60, -296), d(60, -320), d(150, -316)], 9, 16, m='leaf', lw=1.4))
    s.pale = .9; s.horse((1330, 1340), .74, False, legs='walk', tone=.16, seed=6, cloth=False); s.pale = 1.; pl.stick(s, d(150, -170), (1270, 950), 10, .4)
    s.pale = .5; s.army(1010, 60, 560, 9, 70, .26, foot=1.); RIDGE(s, [930, 920, 930, 910, 920, 905, 915, 900, 910], .08, 50, 9); s.pale = 1.; pl.splashes(s, 1400, 60, 1580, 30); mud(s, 1404, 60, 1580, 5); s.save(folder, 1404, 1438)
def mud(s, y, x0, x1, seed):
    """Wet clay: long flat dry strokes."""
    g = np.random.RandomState(seed)
    for i in range(12): x = g.uniform(x0, x1 - 160); w = g.uniform(120, 340); yy = y + g.uniform(-16, 26); s.P.b([(x, yy), (x + w * .5, yy - 5), (min(x + w, x1), yy + 3)], [1.5, g.uniform(5, 11), 1.], tone=.34 * s.pale, dry=.9)
    s.P.ink(tone=.4 * s.pale)
def hydaspes_truth_2(folder):
    """King Porus, a clean cloth round his right shoulder, stands a head taller before Alexander and looks him straight in the eyes."""
    s = Scene('hydaspes_truth_2', 704); one(s, 'porus', (560, 1384), 1.24, False, ((-108, -620), (-70, -490)), ((104, -640), (140, -510)), step=.3, seed=761, sword=False, front=dressing(.02))
    one(s, 'alexander', (1120, 1384), 1.02, True, ((-106, -620), (-50, -510)), ((104, -650), (190, -660)), ('open', 'open'), (.1, -.1), step=.4, tilt=-8, seed=762)
    s.pale = .7; s.elephant((165, 1240), .38, legs='stand'); [one(s, 'greek', (x_, 1270), .52, True, seed=765 + i) for i, x_ in enumerate((1400, 1530))]; s.pale = .45; s.army(1060, 60, 420, 8, 80, .24, foot=1.); s.army(1060, 760, 980, 5, 80, .24, foot=1., flip=True); RIDGE(s, [960, 940, 955, 930, 940, 925, 935, 920, 930], .08, 50, 4); s.pale = 1.; s.sky(420, .12, 6); s.ground(1396, 40, 1600, 12, .4); GR(s, ((80, 1.), (1560, 1.))); s.save(folder, 1404, 1438)
def dressing(tone=.0):
    """A clean linen cloth round the near shoulder."""
    def draw(H, up, k, lw):
        s = draw.s; u = lambda *q: [up(p) for p in q]; s.part(u((-44, -846, 1), (-86, -830), (-116, -790), (-122, -730, 1), (-92, -716), (-62, -724, 1), (-50, -780), (-20, -826, 1)), tone, lw * .9, [(u((-50, -836), (-88, -800), (-104, -734)), [.4, 1.9, .4]), (u((-36, -830), (-68, -790), (-80, -728)), [.4, 1.7, .4]), (u((-100, -800), (-80, -780), (-58, -776)), [.4, 1.5, .3]), (u((-116, -764), (-90, -750), (-58, -750)), [.4, 1.5, .3])], .18, 14 * k, 0, H)
    return draw
def hydaspes_truth_3(folder):
    """Alexander gives King Porus back his bow with both hands."""
    s = Scene('hydaspes_truth_3', 705); k = 1.02; n, f = ((-60, -600), (120, -560)), ((108, -640), (210, -606)); x = 480; q = (x + 236 * k, 1384 - 590 * k)
    q0 = [(q[0] - 24, q[1] - 440), (q[0] + 34, q[1] - 300), (q[0] + 16, q[1] - 60), (q[0] + 16, q[1] + 80), (q[0] + 34, q[1] + 300), (q[0] - 24, q[1] + 440)]
    one(s, 'alexander', (x, 1384), k, False, n, f, ('open', 'open'), (-.1, -.1), step=.4, tilt=-5, seed=771); one(s, 'porus', (1130, 1384), 1.22, True, ((-60, -600), (150, -566)), ((110, -640), (236, -590)), ('open', 'open'), (-.1, -.1), step=.3, seed=772, sword=False)
    a, c = thick(sp(q0, 80), [3, 7, 10, 10, 7, 3]); s.part([(*a[0], 1), *map(tuple, a[8:-4:8]), (*a[-1], 1), (*c[-1], 1), *map(tuple, c[-8:4:-8]), (*c[0], 1)], .34, 2.6, [([a[i], c[i]], 1.6) for i in (32, 36, 44, 48)], .26, 6); s.P.b([q0[0], q0[-1]], [1.2, 1.4, 1.2], dry=.1, tone=.85); s.P.ink()
    s.pale = .8; [one(s, 'greek', (x_, 1290), .58, False, seed=780 + i) for i, x_ in enumerate((110, 260))]; [guard(s, 'paurava', (x_, 1290), .58, True, a_, 790 + i) for i, (x_, a_) in enumerate(((1530, 'bow'), (1390, 'none')))]; s.pale = .45; RIDGE(s, [960, 945, 955, 930, 945, 925, 940, 925, 935], .08, 50, 8); s.pale = 1.; s.ground(1396, 40, 1600, 12, .4); GR(s, ((70, 1.), (1570, 1.))); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Samrat Ashoka in Kalinga
def river(s, y0=1060, y1=1180, x0=20, x1=1620, tone=.14, n=36): pl.water(s, y0, y1, x0, x1, tone, n)
def kalinga_story_1(folder):
    """Samrat Ashoka by a river at evening, a hand on his sword, looks at the other bank; two of his soldiers wait behind him."""
    s = Scene('kalinga_story_1', 711); one(s, 'ashoka', (960, 1384), 1.20, False, ((-92, -640), (28, -556)), ((104, -640), (130, -500)), ('fist', 'open'), (.1, .1), step=.4, seed=801)
    guard(s, 'maurya', (580, 1360), .98, False, 'shield', 802); guard(s, 'maurya', (150, 1350), .94, False, 'bow', 803)
    s.pale = .8; river(s, 1070, 1230, 60, 1610); s.pale = .5; pl.forest(s, 1070, 1000, 1620, 90, seed=5); s.pale = .45; RIDGE(s, [990, 980, 990, 970, 980, 960, 970, 955, 965], .08, 40, 5); s.pale = 1.; within(s, s.y < 1000, lambda: s.glow(1300, 1000, 380, .46)); s.sky(560, .12, 9); s.ground(1392, 40, 1600, 12, .4); GR(s, ((60, 1.), (1500, 1.2), (1580, 1.))); s.save(folder, 1404, 1438)
def kalinga_story_2(folder):
    """Behind an earth wall a whole people stands close together: an old man, a mother, a boy with a spear too long for him."""
    s = Scene('kalinga_story_2', 712); earthwall(s, 1130, 1440)
    k = .62; at = (1120, 1300); f = ((92, -600), (150, -640)); one(s, 'kalinga', at, k, False, ((-88, -590), (-40, -520)), f, ('open', ('fist', lambda: s.spear((at[0] + 150 * k + 25, 430), (at[0] + 150 * k + 15, 1290), 5, 90), 7)), (.1, -.2), seed=811, head=dict(hat='child', moustache=None), big=.215)
    one(s, 'kalingawife', (860, 1396), .98, False, ((-88, -616), (10, -560)), ((92, -636), (170, -560)), ('open', 'open'), (.1, .1), seed=812); one(s, 'kalinga_turban', (500, 1400), 1.0, False, ((-104, -620), (-10, -560)), ((104, -640), (170, -700)), ('open', ('fist', lambda: pl.stick(s, (676, 640), (668, 1330), 8, .4), 8)), (.1, -.1), seed=813, head=dict(age=1, beard='full'))
    for i, (x, w, a) in enumerate(((230, 'kalinga', 'shield_'), (1400, 'kalinga_turban', 'none'), (1560, 'kalinga', 'none'), (690, 'kalinga', 'none'), (60, 'kalingawife', 'none'), (1260, 'kalingawife', 'none'), (380, 'kalinga_turban', 'none'))): s.pale = .8; one(s, w, (x, 1370 - 24 * (i % 3)), .86, x > 800, seed=820 + i)
    s.pale = .55; [s.spear((x, 560 + 20 * (i % 3)), (x + 6, 1200), 3.4, 60) for i, x in enumerate((140, 330, 600, 760, 1010, 1330, 1480))]; s.pale = .45; [pl.fire(s, (x, 1096), .22) for x in (1180, 1330, 1500)]; s.pale = 1.; s.sky(420, .12, 8); s.save(folder, 1404, 1438)
def earthwall(s, y, y1):
    """A rampart of beaten earth, its top worn, grass on it."""
    g = np.random.RandomState(4); top = [(x, y + 14 * math.sin(x / 170.) + g.normal() * 4) for x in np.linspace(-20, 1660, 14)]; s.part([(-20, y1 + 60, 1), (*top[0], 1), *top[1:-1], (*top[-1], 1), (1660, y1 + 60, 1)], .16, 4., [([(x, y + 40 + g.uniform(0, 40)), (x + 60, y + 90 + g.uniform(0, 60)), (x + 150, y + 100 + g.uniform(0, 90))], np.array([.4, 2., .3]) * g.uniform(.6, 1.2)) for x in np.linspace(20, 1480, 15)], .2, 60); pl.tufts(s, [(x, y + 40 + g.uniform(0, 220)) for x in np.linspace(60, 1580, 22)], 16)
def kalinga_story_3(folder):
    """A stone cutter on a rock blows the dust from what he has just cut; nobody can read it from here."""
    s = Scene('kalinga_story_3', 713); at = (620, 1130); k = 1.02
    w = lambda x, y: (at[0] + x * k, at[1] + y * k); one(s, 'kalinga_turban', at, k, False, ((-110, -400), (30, -300)), ((120, -390), (190, -250)), (('fist', lambda: (pl.stick(s, w(24, -372), w(38, -200), 9, .4), s.part([(*w(-24, -430), 1), (*w(74, -438), 1), (*w(78, -372), 1), (*w(-20, -366), 1)], .34, 3., [([w(-10, -420), w(-6, -374)], 1.4)], .28, 10)), 9), ('fist', lambda: s.part([(*w(180, -330), 1), (*w(198, -332), 1), (*w(216, -150), 1), (*w(204, -148), 1)], .5, 2.4, (), .26, 5), 9)), (.1, .4), pose='kneel', lean=20, tilt=6, seed=831, head=dict(age=1, moustache='down'))
    s.P.b([(796, 640), (850, 700), (900, 790)], [1., 5., 1.], tone=.18, dry=.95); s.P.b([(806, 620), (880, 670), (950, 750)], [1., 5., 1.], tone=.16, dry=.95); [s.P.f([(840 + 14 * i, 700 + 11 * i + 9 * (i % 3)), (844 + 14 * i, 703 + 11 * i + 9 * (i % 3))], 1.6, n=4) for i in range(9)]; s.P.ink(tone=.5)
    s.rock([(-20, 1480, 1), (-20, 1170, 1), (140, 1120), (420, 1118), (800, 1124), (860, 1080), (900, 880), (980, 760), (1150, 700), (1400, 720), (1560, 800), (1660, 900, 1), (1660, 1480, 1)], .18, 4.2, 12, 60)
    s.pale = .6; river(s, 640, 720, 60, 860, .14, 20); s.pale = .5; pl.farfort(s, lambda x: 600 + 6 * math.sin(x / 90.), 120, 760, 60, 'round', 5); s.pale = 1.; s.sky(420, .12, 5); s.save(folder, 1404, 1438)
def kalinga_truth_1(folder):
    """Samrat Ashoka stands on the empty field after the battle with his head bowed; an old woman walks past him without looking."""
    s = Scene('kalinga_truth_1', 714); one(s, 'ashoka', (520, 1384), 1.16, False, ((-104, -620), (-40, -500)), ((104, -636), (120, -500)), tilt=20, step=.25, seed=841)
    k = .98; one(s, 'kalingawife', (1160, 1390), k, False, ((-86, -640), (-10, -720)), ((92, -640), (150, -560)), (('fist', None, 0) if False else 'fist', 'open'), (.2, .1), lean=16, step=.7, seed=842, head=dict(age=1), behind=lambda ab: s.part([(*ab((-60, -820)), 1), ab((-130, -850)), ab((-206, -790)), ab((-210, -690)), ab((-150, -630)), ab((-84, -650)), (*ab((-56, -720)), 1)], .16, 3.2, [([ab((-66, -800)), ab((-130, -790)), ab((-190, -730))], [.6, 2., .4]), ([ab((-70, -760)), ab((-120, -720)), ab((-160, -650))], [.6, 1.8, .4])], .26, 26))
    for x, y, w in ((760, 330, 30), (830, 290, 24), (900, 350, 26), (1330, 420, 22)): s.P.b([(x - w, y - w * .4), (x - w * .4, y - w * .7), (x, y), (x + w * .4, y - w * .7), (x + w, y - w * .4)], [.4, 2.2, 2.6, 2.2, .4], dry=.2)
    s.P.ink(); s.pale = .45; RIDGE(s, [1010, 1000, 1008, 990, 1000, 985, 995, 980, 990], .08, 40, 12); s.pale = .8; [s.ground(y, 60, 1580, 8, .25) for y in (1080, 1170, 1270)]; s.pale = 1.; s.ground(1394, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def kalinga_truth_2(folder):
    """Samrat Ashoka has laid his sword on the ground before him and sits down beside it."""
    s = Scene('kalinga_truth_2', 715); k = 1.24; blade(s, (1250, 1392), 520); one(s, 'ashoka', (640, 1380), k, False, ((-116, -290), (20, -236)), ((112, -286), (190, -216)), ('open', 'open'), (.1, .2), pose='sit', lean=5, tilt=14, seed=851, sword=False, jewel=False, over=shawl(.05), head=dict(saffron=0., hat=turban(.8, False)))
    s.pale = .6; pl.camp(s, 1080, 60, 1580, 9, 80, .10, 3); s.pale = .45; RIDGE(s, [980, 970, 985, 960, 975, 955, 965, 950, 960], .08, 40, 14); s.pale = 1.; within(s, s.y < 985, lambda: s.glow(1240, 985, 380, .40)); s.sky(520, .12, 3); s.ground(1400, 40, 1600, 12, .4); GR(s, ((70, 1.), (1580, 1.))); s.save(folder, 1404, 1438)
def blade(s, c, l):
    """A drawn sword that lies on the ground."""
    x, y = c; h = l / 2; s.part([(x - h, y - 7, 1), (x - h * .62, y - 7, 1), (x - h * .62, y + 8, 1), (x - h, y + 8, 1), (x - h - 14, y)], .4, 2.4, [([(x - h + 18 * i, y - 7), (x - h + 18 * i, y + 8)], 1.2) for i in range(1, 5)], .24, 6); s.part([(x - h * .62, y - 26, 1), (x - h * .57, y - 26, 1), (x - h * .57, y + 24, 1), (x - h * .62, y + 24, 1)], .4, 2.4, (), .24, 6); s.part([(x - h * .57, y - 13, 1), (x + h * .5, y - 14), (x + h * .86, y - 11), (x + h, y, 1), (x + h * .86, y + 9), (x + h * .5, y + 12), (x - h * .57, y + 12, 1)], .06, 2.8, [([(x - h * .5, y), (x, y - 1), (x + h * .8, y)], [.8, 1.2, .3])], .2, 8)
def kalinga_truth_3(folder):
    """Children play again before the city gate while a potter sets out his pots."""
    s = Scene('kalinga_truth_3', 716); one(s, 'kalinga_turban', (420, 1384), 1.0, False, ((-90, -400), (70, -330)), ((116, -400), (216, -310)), ('open', 'open'), (.0, .0), pose='kneel', lean=14, seed=861)
    pl.pot(s, 672, 1150, 58, .2); [pl.pot(s, x, y, r, t) for x, y, r, t in ((690, 1384, 62, .22), (800, 1390, 44, .34), (885, 1386, 56, .26), (640, 1300, 0, 0)) if r]; pl.pot(s, 742, 1300, 46, .3)
    kid = dict(jewel=False, big=.215); child = lambda x, y, k, f, n, a, h, sd: one(s, 'kalinga', (x, y), k, f, n, a, h, (.1, .1), step=.9, seed=sd, head=dict(hat='child', moustache=None), big=.215)
    child(1130, 1370, .60, False, ((-100, -640), (-170, -730)), ((92, -640), (170, -720)), ('open', 'open'), 862); child(1410, 1360, .56, True, ((-90, -600), (-30, -520)), ((96, -640), (180, -700)), ('open', 'open'), 863); s.part([(x_, y_) for x_, y_ in ring((1270, 880), 24, 8)], .3, 2.6, (), .3, 8)
    s.pale = .72; gateway(s, 1000, 1210, 620); s.pale = 1.; s.sky(300, .12, 4); s.ground(1394, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def gateway(s, x, y, h, half=700):
    """The gate of a walled city two thousand years ago: brick bastions, beams, an upper room with a barrel roof of thatch; ramparts of earth and brick to both sides."""
    w = h * .30; s.part([(x - w * .52, y - h * .62, 1), (x + w * .52, y - h * .62, 1), (x + w * .52, y - h * .58, 1), (x - w * .52, y - h * .58, 1)], .3, 3.); s.part(pl.box(x - w * .42, y - h * .58, x + w * .42, y), .62, 3., (), .2, 30)
    r = [(x - w * 1.02, y - h * .82, 1), (x - w * .9, y - h * .95), (x - w * .5, y - h * 1.02), (x, y - h * 1.04), (x + w * .5, y - h * 1.02), (x + w * .9, y - h * .95), (x + w * 1.02, y - h * .82, 1), (x, y - h * .84)]; s.part(r, .22, 3.4, [([(x + w * v, y - h * 1.01), (x + w * v * 1.12, y - h * .84)], [.4, 1.3, .4]) for v in np.linspace(-.8, .8, 13)], .24, 24); s.part(pl.box(x - w * .82, y - h * .83, x + w * .82, y - h * .62), .10, 3., (), .2, 18, deco=lambda: [pl.stick(s, (x + w * v, y - h * .83), (x + w * v, y - h * .62), 5, .3) for v in (-.8, -.4, 0, .4, .8)])
    for d in (-1, 1): a, c = x + d * w * .52, x + d * w * 1.25; a, c = min(a, c), max(a, c); F = pl.Face(V3(a, y - h * .62), V3(c, y - h * .62), V3(c + 8, y), V3(a - 8, y)); pl.stones(s, F, 12, keep=.5, seed=3 + d); s.part([(a, y - h * .62, 1), (c, y - h * .62, 1), (c + 8, y, 1), (a - 8, y, 1)], .22, 3.4, (), .24, 30)
    for d in (-1, 1): a = x + d * w * 1.25; z = x + d * half; a, z = min(a, z), max(a, z); F = pl.Face(V3(a, y - h * .40), V3(z, y - h * .40), V3(z, y), V3(a, y)); pl.stones(s, F, 8, keep=.4, seed=8 + d); s.part([(a, y - h * .40, 1), (z, y - h * .40, 1), (z, y, 1), (a, y, 1)], .16, 3., (), .2, 40)


# ---------------------------------------------------------------- Samrat Samudragupta and the three kings
def halls(s, xs=(90, 560, 1080, 1560)):
    """Round wooden pillars with a bell under the beam."""
    for x in xs:
        s.part(pl.box(x - 70, 250, x + 70, 286), .14, 3.); s.part([(x - 34, 286, 1), (x + 34, 286, 1), (x + 52, 330), (x + 44, 372, 1), (x - 44, 372, 1), (x - 52, 330)], .16, 3., [([(x - 30 + 15 * i, 290), (x - 40 + 20 * i, 330), (x - 32 + 16 * i, 368)], [.5, 1.4, .5]) for i in range(5)], .26, 14); s.part(pl.box(x - 30, 372, x + 30, 1240), .12, 3., [([(x - 12, 400), (x - 12, 1220)], [.4, 1.2, .4]), ([(x + 10, 400), (x + 10, 1220)], [.4, 1.2, .4])], .24, 18, deco=lambda: [band(s.P, [(x - 28, yy), (x + 28, yy)], 13, 20, m='leaf') for yy in (440, 1160)]); s.part([(x - 46, 1240, 1), (x + 46, 1240, 1), (x + 56, 1290), (x + 50, 1310, 1), (x - 50, 1310, 1), (x - 56, 1290)], .2, 3., (), .26, 12)
    s.part(pl.box(20, 196, 1620, 250), .10, 3., [([(60 + 150 * i, 224), (170 + 150 * i, 226)], [.3, 1.2, .3]) for i in range(10)], .2, 14)
def threekings_story_1(folder):
    """The old king embraces Samrat Samudragupta before everybody; at the side a brother looks at the floor."""
    s = Scene('threekings_story_1', 721); highcap.grey = True; one(s, 'plainking', (560, 1384), 1.12, False, ((-20, -640), (150, -650)), ((110, -660), (230, -700)), ('open', 'open'), (.0, .0), lean=6, step=.3, seed=871, head=dict(age=1, beard='short', saffron=.3), over=shawl(.03, .0)); highcap.grey = False; one(s, 'samudragupta', (850, 1384), 1.14, True, ((-90, -600), (40, -560)), ((110, -640), (190, -600)), ('open', 'open'), (.0, .0), lean=5, tilt=8, step=.3, seed=872)
    s.pale = .92; one(s, 'plainking', (1340, 1376), 1.04, True, ((-86, -620), (30, -560)), ((90, -620), (-10, -540)), ('open', 'open'), (.1, .1), tilt=18, step=.2, seed=873, head=dict(hat=curls(True, .9), moustache='thin', tone=.12)); s.pale = .6; halls(s); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); s.save(folder, 1404, 1438)
def threekings_story_2(folder):
    """Three kings on elephants look along three different roads towards the same city."""
    s = Scene('threekings_story_2', 722)
    for x, y, k, m, sd, mo in ((330, 1372, .62, .64, 881, 'down'), (1080, 1330, .50, .64, 884, 'up'), (840, 960, .30, .64, 887, 'thin')): s.pale = 1. if k > .4 else .8; onelephant(s, (x, y), k, 'plainking', near=((-104, -270), (-6, -220)), far=((116, -280), (190, -330)), hands=('open', 'open'), driver='maurya', m=m, legs='stand' if k > .55 else 'walk', seed=sd, head=dict(moustache=mo, tone=.04 + .05 * (sd % 3), saffron=0.))
    s.pale = .75; city(s, 1390, 820); [pl.path(s, q, 8, w) for q, w in (([(1360, 830), (1200, 930), (900, 1180), (700, 1420)], 110), ([(1400, 830), (1460, 960), (1500, 1160), (1560, 1420)], 100), ([(1330, 826), (1180, 850), (1020, 900), (900, 980)], 50))]; s.pale = .5; s.dust(900, 1040, .2); RIDGE(s, [800, 790, 800, 780, 790, 780, 785, 775, 780], .08, 40, 15); s.pale = 1.; s.ground(1392, 40, 1600, 10, .4); s.save(folder, 1404, 1438)
def city(s, x, y, k=1.):
    """A walled city far off: rampart, gate, some roofs."""
    g = np.random.RandomState(6); [s.part([(x + a - 32, y - 62, 1), (x + a - 18, y - 88, 1), (x + a + 18, y - 88, 1), (x + a + 32, y - 62, 1)], .2, 2., (), .2, 8) for a in (-150, -86, 74, 140)]; s.part(pl.box(x - 24, y - 60, x + 24, y), .5, 2.2); s.part([(x - 46, y - 74, 1), (x, y - 104), (x + 46, y - 74, 1), (x + 40, y - 60, 1), (x - 40, y - 60, 1)], .2, 2.2, (), .2, 8); F = pl.Face(V3(x - 220, y - 60), V3(x + 210, y - 60), V3(x + 220, y), V3(x - 230, y)); pl.stones(s, F, 4, keep=.35, seed=4); s.part([(x - 220, y - 60, 1), (x + 210, y - 60, 1), (x + 220, y, 1), (x - 230, y, 1)], .2, 2.8, (), .22, 20)
def threekings_story_3(folder):
    """Night. Samrat Samudragupta, a foot already at his horse, holds up one finger to his men: first the one."""
    s = Scene('threekings_story_3', 723); x, y, k = 560, 1376, .96; m = .755 * k; a = V3(x + 18 * k, y - 576 * k); q = {**WHO['samudragupta']}; q.pop('boots'); [q.pop(n, None) for n in ('dress', 'leg')]
    s.rider(s.at(x - 460 * k, y - 960 * k, k), k, near=((-40, -590), (190, -604)), far=((126, -650), (166, -800)), hands=('fist', 'point'), turns=(.1, .0), seed=891, look_back=False, **q); s.horse((x, y), k, legs='stand', tone=.14, seed=6, reins=tuple(a + V3(220, -98) * m), cloth=False)
    guard(s, 'gupta', (1180, 1376), .98, True, 'bow', 892); guard(s, 'gupta', (1440, 1366), .94, True, 'shield', 893); s.pale = .55; pl.wall(s, (60, 1130), (1600, 1130), 250, 250, 7, .22, 'round', 56, shade=0.); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); s.night(.42, 1100, (300, 210, 46), 34, ()); s.save(folder, 1404, 1438)
def leaf(s, at, turn=0., k=1.):
    """A palm leaf with scratched lines that nobody can read."""
    H = s.at(*at, k, turn); s.part([(0, -15, 1), (170, -17, 1), (176, 0), (170, 16, 1), (0, 15, 1), (-6, 0)], .04, 2.2, [([(14, y), (150, y)], [.4, .9, .4]) for y in (-7, 1, 8)], .16, 8, 0, H)
def threekings_truth_1(folder):
    """Harishena reads his poem to Samrat Samudragupta, who smiles and shakes his head a little."""
    s = Scene('threekings_truth_1', 724); k = 1.06; at = (420, 1384); one(s, 'plainking', at, k, False, ((-90, -620), (40, -600)), ((106, -640), (200, -690)), (('open', lambda: leaf(s, (at[0] + 60 * k, at[1] - 596 * k), -.12, 1.0), 0), 'open'), (.0, -.3), step=.3, seed=901, over=shawl(.02), head=dict(hat=topknot, moustache='down', age=0, face=dict(jaw=-1, nose=.4, mature=.6)), jewel=False)
    one(s, 'samudragupta', (1130, 1210), 1.06, True, ((-116, -290), (20, -230)), ((112, -300), (190, -330)), ('open', 'open'), (.1, .0), pose='sit', tilt=-8, seed=902, dress='jama', boots=False, sash=.5, head=dict(mouth=4.)); s.part(pl.box(790, 1216, 1470, 1290), .22, 3.6, (), .24, 20, deco=lambda: band(s.P, [(796, 1240), (1464, 1240)], 16, 30, m='flower')); [s.part(pl.box(x, 1290, x + 44, 1390), .3, 3.2, (), .24, 10) for x in (830, 1386)]
    pl.lamp(s, 690, 1384, 400); s.pale = .5; halls(s, (90, 640, 1190)); s.pale = 1.; s.ground(1394, 40, 1600, 12, .4); s.glow(690, 960, 260, .4); s.save(folder, 1404, 1438)
def threekings_truth_2(folder):
    """A soldier draws three lines in the sand for his friends and puts a pebble where they meet."""
    s = Scene('threekings_truth_2', 725); at = (440, 1330); k = 1.04; one(s, 'gupta', at, k, False, ((-110, -400), (20, -300)), ((120, -380), (250, -190)), ('open', ('fist', lambda: pl.stick(s, (at[0] + 236 * k, at[1] - 320 * k), (at[0] + 296 * k, at[1] + 20), 6, .4), 7)), (.1, .5), pose='kneel', lean=18, tilt=8, seed=911)
    one(s, 'gupta', (1150, 1340), 1.0, True, ((-110, -390), (40, -300)), ((116, -390), (200, -280)), ('open', 'open'), (.1, .1), pose='kneel', lean=10, tilt=8, seed=912, head=dict(moustache='thin')); guard(s, 'gupta', (1440, 1360), .98, True, 'bow', 913)
    P = s.P; c = (800, 1366); [P.b([c, ((c[0] + q[0]) / 2 + 10, (c[1] + q[1]) / 2 + 4), q], [2.4, 3.4, 1.4], dry=.3) for q in ((520, 1392), (800, 1436), (1070, 1386))]; P.ink(); s.part([(x, y) for x, y in ring((c[0], c[1] - 10), 20, 7)], .3, 2.6, (), .3, 8)
    s.pale = .7; river(s, 1010, 1130); s.pale = .5; pl.forest(s, 1010, 60, 1580, 70, seed=9); s.pale = 1.; s.sky(520, .12, 9); GR(s, ((70, 1.), (1590, 1.))); s.save(folder, 1404, 1438)
def threekings_truth_3(folder):
    """Samrat Samudragupta sits with a small harp on his knee and plays; old scars show on his arms."""
    s = Scene('threekings_truth_3', 726); at = (720, 1290); k = 1.22; w = lambda x, y: (at[0] + x * k, at[1] + y * k)
    [s.P.b([w(*a), w(*b)], [.4, 2., .4], dry=.2) for a, b in (((-112, -352), (-92, -338)), ((-116, -334), (-96, -322)))]; s.P.ink(); one(s, 'samudragupta', at, k, False, ((-116, -290), (30, -190)), ((116, -290), (150, -200)), ('open', 'open'), (.1, .7), pose='sit', tilt=8, seed=921, dress='dhoti_long', boots=False, sash=.5, pattern=None, front=None, over=lambda H, up, k_, lw: harp(s, w(96, -120), 1.0), head=dict(mouth=3.))
    s.part(pl.box(330, 1296, 1130, 1376), .2, 3.6, (), .24, 20, deco=lambda: band(s.P, [(336, 1322), (1124, 1322)], 16, 30, m='flower')); s.pale = .7; x = 1400; s.part([(x - 26, 330, 1), (x + 26, 330, 1), (x + 50, 1350, 1), (x - 50, 1350, 1)], .10, 3.4, [([(x - 6, 380), (x - 10, 1200)], [.3, 1.2, .3])], .26, 24); s.pale = .5; RIDGE(s, [1160, 1150, 1158, 1145, 1155, 1140, 1150, 1140, 1145], .08, 40, 18); s.pale = 1.; s.sky(420, .12, 3); s.ground(1394, 40, 1600, 12, .4); GR(s, ((70, 1.), (1250, .8), (1570, 1.))); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- two more for the longer tellings
def stoneelephant(s, x, y, k):
    """The fore part of an elephant that a mason has let step out of the living rock: head, trunk, two legs."""
    P = lambda *q: [(x + p[0] * k, y + p[1] * k, *p[2:]) for p in q]; ln = 3.6 * k ** .5
    s.part(P((96, -372), (110, -384), (128, -376), (114, -366)), .3, 2.2, (), .2, 4)
    s.part(P((-40, -470), (-110, -440), (-130, -340), (-100, -250), (-40, -220), (10, -280), (20, -390)), .22, ln, [(P((-90, -420), (-60, -340), (-80, -270)), [.4, 2., .4]), (P((-40, -440), (-20, -350), (-40, -260)), [.4, 1.8, .4])], .3, 22 * k)
    s.part(P((150, -300, 1), (176, -240), (180, -130), (166, -40), (190, -14), (176, 6), (134, 0), (118, -60), (116, -170), (96, -262, 1)), .16, ln, [(P((124, -240 + 34 * i), (150, -232 + 34 * i), (176, -240 + 34 * i)), [.4, 1.6, .4]) for i in range(6)], .28, 16 * k)
    s.part(P((-40, -480, 1), (40, -520), (120, -490), (170, -400), (166, -300), (120, -240), (40, -230), (-20, -270)), .14, ln, [(P((60, -500), (90, -440), (70, -400)), [.4, 1.8, .4])], .28, 30 * k)
    s.part(P((-30, -460, 1), (-130, -450), (-210, -370), (-236, -250), (-230, -120), (-190, -104), (-80, -150), (40, -160), (100, -190), (110, -300)), .2, ln, [(P((-150, -400), (-190, -300), (-190, -200)), [.4, 2., .4]), (P((-60, -240), (-50, -190), (-80, -150)), [.4, 1.8, .4])], .3, 30 * k)
    for a, t in ((-20, .16), (84, .34)): s.part(P((a - 50, -260, 1), (a + 60, -250, 1), (a + 50, -120), (a + 60, 0, 1), (a - 56, 0, 1), (a - 50, -120)), t, ln, [(P((a - 44, -110), (a, -100), (a + 44, -110)), [.4, 1.8, .4]), (P((a - 30, -6), (a - 20, -24), (a - 8, -6)), [.6, 1.4, .6]), (P((a + 6, -6), (a + 18, -24), (a + 30, -6)), [.6, 1.4, .6])], .3, 20 * k)
def kalinga_long_1(folder):
    """The rock of Dhauli: the fore part of an elephant steps out of the stone; below it a smoothed face with rows of small marks that cannot be read, and a man who looks at them."""
    s = Scene('kalinga_long_1', 721); one(s, 'kalinga_turban', (330, 1384), .80, False, ((-104, -620), (-50, -500)), ((112, -640), (190, -660)), ('open', 'open'), (.1, .0), tilt=-8, seed=871); g = np.random.default_rng(5)
    face = [(640, 960, 1), (1180, 950, 1), (1200, 1250, 1), (630, 1262, 1)]
    for r_ in range(8):
        x = 676
        while x < 1150: s.P.b([(x, 990 + 32 * r_), (x + g.uniform(3, 9), 984 + 32 * r_), (x + g.uniform(9, 15), 996 + 32 * r_)], [1., 2., .8], tone=.5, dry=.6); x += g.uniform(18, 30)
    s.P.ink(tone=.5); s.part(face, .04, 2.4, (), .16, 14); stoneelephant(s, 900, 860, .95)
    s.rock([(520, 1400, 1), (540, 1180), (560, 960), (600, 860), (700, 800), (760, 520), (820, 360), (960, 330), (1120, 420), (1210, 620), (1330, 760), (1470, 900), (1560, 1120), (1640, 1400, 1)], .20, 4.4, 9, 60)
    s.pale = .6; river(s, 1060, 1120, 20, 560); s.pale = .5; RIDGE(s, [980, 960, 970, 940, 950, 930, 940, 920, 930], .09, 60, 7); s.pale = 1.; s.ground(1394, 40, 1600, 12, .4); GR(s, ((60, 1.), (480, .8), (1590, 1.))); s.sky(260, .12, 5); s.save(folder, 1404, 1438)
def hydaspes_long_1(folder):
    """King Porus on his elephant in the first line; before him the long spears of Alexander's men give way. Nobody is hurt."""
    s = Scene('hydaspes_long_1', 722); at = (400, 1376); k = .80
    for i, (x, y, kk) in enumerate(((1275, 1384, .70), (1430, 1376, .68), (1590, 1384, .70))): c = (x - 90 * kk, y - 560 * kk); one(s, 'greek', (x, y), kk, True, ((-60, -620), (84, -560)), ((116, -640), (176, -600)), (('fist', lambda c=c, kk=kk: pike(s, (c[0] - 130, c[1] - 560), (c[0] + 60, c[1] + 260), 1.), 6), 'open'), (-.7, -.6), lean=-7, step=.9, seed=875 + i)
    onelephant(s, at, k, 'porus', near=((-110, -270), (20, -236)), far=((116, -290), (196, -340)), tilt=2, hands=('open', 'open'), driver='paurava', legs='walk', seed=872)
    s.pale = .7; on = s.mount((1000, 1130), .34, False); b = on((842, 206)); one(s, 'paurava', (b[0], b[1] - 2), .19, False, ((100, -190), (170, -196)), None, ('fist', None), (0., 0.), pose='sit', lean=8, seed=880); s.elephant((1000, 1130), .34, legs='walk', seed=7); s.pale = .55; s.elephant((760, 1080), .24, legs='walk', seed=8, cloth=False); s.army(1130, 1240, 1660, 9, 110, .24, foot=1., flip=True); s.army(1110, 20, 180, 4, 90, .2, foot=1.)
    s.pale = 1.; s.dust(1090, 1280, .18); RIDGE(s, [960, 950, 960, 940, 950, 935, 945, 930, 940], .08, 50, 7); s.ground(1392, 40, 1600, 12, .4); GR(s, ((60, 1.), (860, .8), (1590, 1.))); s.save(folder, 1404, 1438)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
