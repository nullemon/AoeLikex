#!/usr/bin/env python3
"""Story drawings of Rajaraja Chola (kandalur, saktivarman, satyashraya) and Rajendra Chola (maski, ganges, srivijaya).

    OVER=1.5 python3 tools/blender/story_chola.py <folder> <names…>

Dress from memory of Chola bronzes, small reliefs and the wall painting of a king in Thanjavur (no picture was at hand): bare chest, long pleated cloth with a border, broad sash, hair combed up into a high knot, strings of pearls. Soldiers: short cloth, knot of hair, round shield, long spear, straight broad sword.
Chalukyas: padded coat, high round cap. Srivijaya: pattern on the long cloth, a stepped crown, houses on posts with roofs that rise at both ends, ships with a tilted square sail and a mast of three poles. No faces of these men are known; they are ours."""
import math, sys
import numpy as np
import storybody as body, storyplaces as pl, storyshivaji as sh, story_krishnadevaraya as kd
from storykit import sp, band, thick, unit, V3
from storyplaces import b, f, lay, stick
from storyshivaji import Scene, grasses, mounted, shaft, woman, boy
from story_krishnadevaraya import knot, smallturban, nape, cloth, ring, stonehall, rockhills, far, purse, seatpoint
Z2 = (0, 0)


# ---------------------------------------------------------------- heads
def hairline(s, H, lw):
    """Hair combed up from brow and neck, tight to the head."""
    H.hairs([(556, 780), (520, 640), (560, 480), (700, 400), (850, 470)], [(600, 740), (570, 620), (600, 460), (670, 360), (720, 340)], 120, 2.1, stray=6); H.ink()
    s.part([(560, 800), (500, 720), (470, 580), (500, 440), (580, 350), (700, 318), (810, 370), (864, 470), (868, 506), (800, 490), (700, 520), (630, 600), (606, 700), (590, 790)], .42, 2. * lw, (), .2, 16, 0, H)
def topknot(high=1., back=0., jewel=True):
    """The high knot of a Chola king: hair combed up and wound to a tall round bun, a band with small stones at its foot."""
    def draw(s, H, tone, saffron, lw, b_, f_):
        X = lambda x, y, *z: (x - back * (330 - y) * .5, 330 + (y - 330) * high) + z
        if jewel: q = sp([X(520, 380), X(620, 316), X(740, 318), X(800, 352)], 40); band(H, q[::4], 13, 24, m='flower', lw=1.4); H.ink(); s.part([(*(q[0] - (0, 20)), 1), *map(tuple, q[8:-4:8] - (0, 20)), (*(q[-1] - (0, 20)), 1), (*(q[-1] + (0, 18)), 1), *map(tuple, q[-8:4:-8] + (0, 18)), (*(q[0] + (0, 18)), 1)], 0, 1.8 * lw, (), .16, 9, saffron, H)
        H.hairs([X(560, 330), X(520, 200), X(560, 90), X(660, 40)], [X(780, 330), X(800, 210), X(760, 100), X(680, 50)], 80, 2.2, stray=5); H.ink()
        s.part([X(560, 340), X(516, 260), X(510, 160), X(560, 74), X(650, 36), X(740, 66), X(796, 150), X(800, 250), X(764, 336), X(660, 350)], .42, 2.4 * lw, [([X(530, 260), X(640, 200), X(790, 190)], [.5, 2.2, .5]), ([X(540, 140), X(640, 110), X(760, 120)], [.4, 1.8, .4]), ([X(540, 310), X(650, 270), X(780, 270)], [.4, 1.8, .4])], .28, 18, 0, H); hairline(s, H, lw)
    return draw
def highcap(s, H, tone, saffron, lw, b_, f_):
    """The high round cap of a Chalukya king: upright, a little wider above, bands of studs."""
    for y, a, c in ((560, 506, 868), (300, 482, 872)): band(H, [(a, y + 40), ((a + c) / 2, y - 18), (c, y - 56)], 14, 26, m='flower', lw=1.4)
    H.ink(); s.part([(506, 640, 1), (480, 520), (466, 360), (480, 230), (560, 150), (690, 126), (810, 160), (874, 250), (880, 380), (870, 490, 1), (720, 512), (600, 566)], tone, 3. * lw, [([(560, 580), (540, 380), (590, 180)], [.5, 2., .4]), ([(800, 490), (816, 320), (770, 170)], [.4, 1.8, .3])], .26, 26, saffron, H); nape(s, H, lw)
def crown(tiers=3):
    """A stepped crown of gold: a leaf-edged band and rings that grow smaller."""
    def draw(s, H, tone, saffron, lw, b_, f_):
        y, w = 420, 200; l = 1.5 * lw
        for i in range(tiers)[::-1]:
            y0 = y - 128 * i; w0 = w * (1 - .25 * i); s.part([(690 - w0, y0 + 14, 1), (690 - w0 * 1.02, y0 - 60), (690 - w0 * .66, y0 - 128, 1), (690 + w0 * .66, y0 - 142, 1), (690 + w0 * 1.02, y0 - 84), (690 + w0, y0 - 10, 1), (690, y0 + 16)], tone, l, [([(690 - w0 * .96, y0 - 30), (690, y0 - 34), (690 + w0 * .96, y0 - 52)], [.4, 1.1, .4])], .16, 16, saffron, H)
        if tiers: a = y - 128 * tiers; s.part([(656, a + 6, 1), (646, a - 40), (684, a - 130, 1), (726, a - 44), (722, a - 2, 1)], tone, l, (), .2, 10, saffron, H)
        q = sp([(494, 640), (586, 552), (720, 500), (878, 486)], 40)
        for i in range(5): c = q[int(4 + 31 * i / 4)]; s.part([(c[0] - 42, c[1] - 14, 1), (c[0] - 34, c[1] - 86), (c[0] + 2, c[1] - 168, 1), (c[0] + 38, c[1] - 90), (c[0] + 42, c[1] - 20, 1)], tone, l, (), .14, 9, saffron, H)
        s.part([(*(q[0] - (0, 30)), 1), *map(tuple, q[8:-4:8] - (0, 30)), (*(q[-1] - (0, 30)), 1), (*(q[-1] + (0, 24)), 1), *map(tuple, q[-8:4:-8] + (0, 24)), (*(q[0] + (0, 24)), 1)], 0, l, [([tuple(q[2]), tuple(q[20]), tuple(q[37])], 1.)], .16, 9, saffron, H); hairline(s, H, lw); nape(s, H, lw)
    return draw
def coronet(s, H, tone, saffron, lw, b_, f_):
    """A small crown: one band with low points, the hair in a knot above it."""
    crown(0)(s, H, tone, saffron, lw, b_, f_)
def flowerhair(s, H, tone, saffron, lw, b_, f_):
    """A woman of the south: hair parted and tied low in a heavy knot, a string of flowers round it."""
    for a in np.linspace(.3, 6., 11): p = V3(436 + 118 * math.cos(a), 700 + 128 * math.sin(a)); s.part(ring(p, 26, 6), 0, 1.3 * lw, (), .1, 6, saffron, H)
    s.part([(520, 640), (450, 590), (360, 620), (326, 710), (360, 800), (440, 830), (520, 780)], .42, 2.4 * lw, [([(500, 650), (420, 660), (380, 740)], [.4, 2., .4]), ([(510, 730), (440, 760), (400, 780)], [.4, 1.7, .4])], .3, 14, 0, H); hairline(s, H, lw)
def glasses(hat):
    """The same head with a pair of glasses."""
    def draw(s, H, tone, saffron, lw, b_, f_):
        b_([(806 + 62 * math.cos(a), 690 + 58 * math.sin(a)) for a in np.linspace(0, 6.4, 26)], [2.2, 2.6, 2.2], dry=0.); b_([(744, 684), (640, 676), (590, 690)], [2., 2.2, 1.], dry=0.); b_([(868, 684), (900, 690)], 2.2, dry=0.); H.ink(); hat(s, H, tone, saffron, lw, b_, f_)
    return draw
def shorthair(s, H, tone, saffron, lw, b_, f_): H.hairs([(550, 740), (490, 600), (560, 420), (740, 360)], [(600, 700), (600, 560), (700, 460), (850, 440)], 90, 2., stray=8); H.ink(); s.part([(556, 780), (496, 700), (470, 560), (510, 420), (620, 340), (760, 336), (852, 400), (872, 490), (780, 480), (660, 520), (610, 610), (600, 720)], tone, 2.2 * lw, (), .22, 16, 0, H)


# ---------------------------------------------------------------- people
RAJARAJA = dict(hat=topknot(1.), moustache='up', saffron=.5, face=dict(nose=.3, hook=.2, brow=.4, chin=.6, jaw=.7, lip=.3, eye=.5, thick=.9, mature=.3, skin=.6))
RAJENDRA = dict(hat=topknot(.80, .5), moustache='down', saffron=.5, face=dict(nose=.5, hook=-.2, brow=.7, chin=.3, jaw=.2, lip=0., eye=.3, thick=.6, mature=.5, skin=.8))
KING = dict(dress='dhoti_long', skirt=0., pattern=(60, 1.), beads=True, sash=.5)
def rajaraja(s, at, k, *a, head={}, **w): return s.man(at, k, *a, head={**RAJARAJA, **head}, **{**KING, **w})
def rajendra(s, at, k, *a, head={}, **w): return s.man(at, k, *a, head={**RAJENDRA, **head}, **{**KING, **w})
def sakti(s, at, k, *a, head={}, **w): return s.man(at, k, *a, head={**dict(hat=knot, moustache='thin', tone=.02, saffron=0., face=dict(nose=0., hook=-.4, brow=-.2, chin=0., jaw=-.4, lip=.3, eye=.6, thick=0., mature=-.6, skin=.3)), **head}, **{**dict(dress='dhoti_long', skirt=.03, beads=True, sash=0., over=cloth(s, .12)), **w})
def araiyan(s, at, k, *a, head={}, **w): return s.man(at, k, *a, head={**dict(hat=topknot(.55, 1., False), moustache='down', face=dict(nose=.6, hook=.5, brow=.6, chin=.5, jaw=.6, thick=.9, mature=.7, skin=.9)), **head}, **{**dict(dress='dhoti', skirt=.10, sash=0., over=cloth(s, .22)), **w})
def trooper(s, at, k, *a, seed=5, head={}, **w):
    """A Chola foot soldier."""
    i = seed % 3; return s.man(at, k, *a, seed=seed, head={**dict(hat=topknot((.5, .42, .6)[i], (1., .4, .8)[i], False), moustache=('down', 'thin', 'up')[i], beard='short' if seed % 7 == 0 else None, face=dict(skin=(.5, .9, .7)[i])), **head}, **{**dict(dress='dhoti', skirt=(.04, .16, .09)[i], hem=None, jewel=False, sash=0.), **w})
def chalukya(s, at, k, *a, seed=5, head={}, **w): return s.man(at, k, *a, seed=seed, head={**dict(hat=smallturban, moustache=('up', 'down')[seed % 2], tone=(.05, .3, .14)[seed % 3], beard='full' if seed % 4 == 1 else None, face=dict(skin=.5)), **head}, **{**dict(dress='kilt', studs=True, coat=.2, skirt=.1, barelegs=True, hem=None, sash=0.), **w})
SATYA = dict(hat=highcap, moustache='up', tone=.0, saffron=0., face=dict(nose=.4, hook=.6, brow=.6, chin=.2, jaw=.1, thick=.8, mature=.4, skin=.2))
JAYA = dict(hat=highcap, moustache='down', tone=.16, saffron=0., face=dict(nose=.2, hook=.2, brow=.4, chin=.5, jaw=.9, thick=1., mature=.4, skin=.6))
def chking(s, at, k, *a, head=SATYA, **w): return s.man(at, k, *a, head=head, **{**dict(dress='kilt', studs=True, coat=.16, skirt=.02, barelegs=True, sash=0., beads=True), **w})
def islander(s, at, k, *a, seed=5, head={}, **w): return s.man(at, k, *a, seed=seed, head={**dict(hat=knot, moustache=(None, 'thin')[seed % 2], tone=.3, face=dict(nose=-.6, hook=-.8, brow=-.2, jaw=.2, lip=.5, skin=.4)), **head}, **{**dict(dress='dhoti_long', skirt=.16, pattern=(40, 1.1), hem='leaf', jewel=False, sash=0.), **w})
def tamil(s, at, k, *a, head={}, **w): return woman(s, at, k, *a, head={**dict(hat=flowerhair, tone=0., face=dict(nose=-.3, hook=-.6, brow=-.9, chin=-.4, jaw=-.9, lip=.6, eye=.8, thick=-.8, mature=-1., skin=.4)), **head}, **w)
def rests(near, far): return near, far
KNEE = ((Z2, (-150, -74)), (Z2, (172, -74)))


# ---------------------------------------------------------------- things
def sword(s, hilt, tip, w=11., tone=.12):
    """A straight broad sword that widens a little before the point. hilt: the hand."""
    a, c = V3(*hilt), V3(*tip); d = unit(c - a); n = V3(-d[1], d[0]); l = np.linalg.norm(c - a); P = lambda x, y, *z: tuple(a + d * x * l + n * y * w) + z
    s.part([P(-.14, -.7, 1), P(-.10, -1.1), P(-.05, -.6, 1), P(.06, -.6, 1), P(.06, .6, 1), P(-.05, .6, 1), P(-.10, 1.1), P(-.14, .7, 1)], .5, 2., (), .3, 4); s.part([P(.05, -1.9, 1), P(.09, -1.9, 1), P(.09, 1.9, 1), P(.05, 1.9, 1)], .5, 1.8, (), .3, 3)
    s.part([P(.09, -.8, 1), P(.5, -.75), P(.84, -1.2), P(1., 0, 1), P(.84, 1.2), P(.5, .75), P(.09, .8, 1)], tone, 2.6, [([P(.10, 0), P(.5, 0), P(.9, 0)], [1., 1.4, .4])], .22, 5)
def jar(s, x, y, r, tone=.12, saffron=0.):
    """A round water jar of metal, (x, y): its foot."""
    s.part([(x - r * .52, y - r * 1.98, 1), (x + r * .52, y - r * 1.98, 1), (x + r * .36, y - r * 1.72), (x + r * .42, y - r * 1.58), (x + r * 1.02, y - r * .92), (x + r * .6, y - r * .08), (x + r * .3, y, 1), (x - r * .3, y, 1), (x - r * .6, y - r * .08), (x - r * 1.02, y - r * .92), (x - r * .42, y - r * 1.58), (x - r * .36, y - r * 1.72)], tone, 2.8, [([(x - r * .92, y - r * 1.12), (x, y - r * 1.02), (x + r * .92, y - r * 1.12)], [.6, 1.7, .6]), ([(x - r * .98, y - r * .84), (x, y - r * .72), (x + r * .98, y - r * .84)], [.6, 1.4, .6]), ([(x - r * .4, y - r * 1.66), (x + r * .4, y - r * 1.66)], 1.4)], .34, r * .4, saffron)
def shallows(s, x0, x1, y0, y1=1452, tone=.12, n=26, shore=False):
    """Water in front of legs: they stand in it."""
    g = s.g; top = [(x, y0 + 7 * math.sin(x * .021) + g.normal() * 2) for x in np.linspace(x0, x1, 15)]; F = []
    if shore: top = [(x, y + (y1 - 30 - y0) * float(np.clip((x - x1 + 420) / 420, 0, 1)) ** 1.6) for x, y in top]
    for _ in range(n): q = g.rand(); y = y0 + 12 + (y1 - y0 - 20) * q; l = g.uniform(60, 190) * (.6 + q); x = g.uniform(x0, x1 - l); F.append(([(x, y), (x + l * .3, y - 6), (x + l * .6, y + 3), (x + l, y - 2)], np.array([.4, 1.6, 2.2, .4]) * g.uniform(.6, 1.3) * (.6 + q)))
    s.part([(*top[0], 1), *top[1:-1], (*top[-1], 1), (x1, y1, 1), (x0, y1, 1)], tone, 1.4, F, .12, 40, dry=.8)
def slab(s, x, y, w, h, tone=.14, marks=5):
    """A smooth standing stone; a short row of cuts that nobody can read."""
    F = [([(x - w * .52 + w * .24 * i + s.g.normal() * 2, y - h * .72), (x - w * .52 + w * .24 * i + 5 + s.g.normal() * 3, y - h * .72 + 22 + s.g.normal() * 3)], [2.6, 1.]) for i in range(marks)]
    s.part([(x - w, y, 1), (x - w * 1.0, y - h * .5), (x - w * .97, y - h * .96, 1), (x - w * .4, y - h * 1.0, 1), (x + w * .5, y - h * .985, 1), (x + w * .96, y - h * .94, 1), (x + w * 1.01, y - h * .4), (x + w, y, 1)], tone, 3.6, F, .28, 20); s.part([(x + w, y, 1), (x + w * .96, y - h * .94, 1), (x + w * 1.14, y - h * .97, 1), (x + w * 1.18, y - 8, 1)], tone * 2.4, 3., (), .3, 10); s.part([(x - w * 1.2, y + 26, 1), (x - w * 1.2, y, 1), (x + w * 1.4, y, 1), (x + w * 1.4, y + 26, 1)], tone * 1.6, 3., (), .3, 8)
def board(s, x, y, k=1.):
    """The board with two rows of hollows for seeds, on low feet."""
    for r in (0, 1):
        for i in range(7): c = (x + (-150 + 50 * i + 12 * r) * k, y - (44 - 26 * r) * k); s.part(ring(c, 17 * k, 12, 1.) if 0 else [(c[0] + 18 * k * math.cos(a), c[1] + 8 * k * math.sin(a)) for a in np.linspace(0, 6.28, 13)[:-1]], .55 if (i + r) % 3 else .2, 1.5, (), 0, 0)
    s.part([(x - 190 * k, y - 60 * k, 1), (x + 180 * k, y - 60 * k, 1), (x + 204 * k, y, 1), (x - 180 * k, y, 1)], .16, 2.8, (), .2, 8); s.part([(x - 180 * k, y, 1), (x + 204 * k, y, 1), (x + 202 * k, y + 22 * k, 1), (x - 178 * k, y + 22 * k, 1)], .34, 2.8, (), .3, 6)
    [s.part([(x + d * k - 13, y + 22 * k, 1), (x + d * k + 13, y + 22 * k, 1), (x + d * k + 9, y + 62 * k, 1), (x + d * k - 9, y + 62 * k, 1)], .4, 2.2, (), .3, 5) for d in (-150, 170)]
def garland(s, a, c, sag=40, n=26, saffron=.6, r=9):
    """A string of flowers between two points."""
    a, c = V3(*a), V3(*c)
    for i in range(n + 1): t = i / n; p = a * (1 - t) + c * t + (0, sag * 4 * t * (1 - t)); s.part(ring(p, r * (1.2 if i % 5 == 0 else 1.), 6), 0 if i % 5 else .3, 1.4, [([p - (3, 3), p + (3, 3)], [1., .4])], .2, 4, saffron if i % 5 else 0)
def crownobj(s, x, y, k=1.):
    """A small crown held in the hands."""
    n = 5; [s.part([(x + (-54 + 27 * i - 13) * k, y - 22 * k, 1), (x + (-54 + 27 * i - 9) * k, y - 48 * k), (x + (-54 + 27 * i) * k, y - 70 * k, 1), (x + (-54 + 27 * i + 9) * k, y - 48 * k), (x + (-54 + 27 * i + 13) * k, y - 22 * k, 1)], 0, 1.9, (), .2, 5, .5) for i in range(n)]
    band(s.P, [(x - 62 * k, y - 10 * k), (x, y - 4 * k), (x + 62 * k, y - 10 * k)], 7 * k, 14 * k, m='stud', lw=1.2); lay(s); s.part([(x - 68 * k, y - 24 * k, 1), (x, y - 18 * k), (x + 68 * k, y - 24 * k, 1), (x + 64 * k, y + 6 * k, 1), (x, y + 12 * k), (x - 64 * k, y + 6 * k, 1)], 0, 2.4, (), .24, 8, .5)
def dune(s, top, y1=1452, tone=.05, line=3.):
    """A hill of sand; top: its edge from left to right."""
    q = sp(top, 60); g = s.g; F = []
    for _ in range(16): i = g.randint(4, 48); y = g.uniform(30, 260); l = g.randint(4, 10); F.append(([q[i] + (0, y), q[i + l // 2] + (0, y + 6), q[min(59, i + l)] + (0, y + 2)], np.array([.3, 1.3, .3]) * g.uniform(.6, 1.3)))
    s.part([(*q[0], 1), *map(tuple, q[6:-5:6]), (*q[-1], 1), (q[-1][0], y1, 1), (q[0][0], y1, 1)], tone, line, F, .14, 60, dry=.7)
def beached(s, x, y, L, flip=False, tone=.24, furled=True):
    """A boat of the coast, high at both ends, that lies on the sand on props; its mast laid down along it."""
    d = -1 if flip else 1; h = L * .15; [stick(s, (x + d * L * t, y - h * .5), (x + d * L * (t + .05 * z), y + h * .10), L * .010, .4, 1.8) for t, z in ((-.24, -1), (.22, 1))]
    if furled: b(s, [(x - d * L * .40, y - h * 1.42), (x, y - h * 1.36), (x + d * L * .40, y - h * 1.5)], [L * .007, L * .013, L * .006], dry=.3); [b(s, [(x + d * L * t, y - h * 1.5), (x + d * L * (t + .01), y - h * 1.26)], 1.6, dry=.1) for t in np.linspace(-.3, .3, 7)]; lay(s)
    pl.hull(s, x, y, L, h, 1.3, 1.0, tone, 3, 3. * (L / 420) ** .5, flip)
def cholaship(s, x, y, L=560, flip=False, tone=.26, saffron=0., furl=False, oars=0, crew=0):
    """A trader or warship of the Chola coast: planked, high at both ends, one mast with a broad sail on a yard, a thatched cabin, a steering oar. (Shape from memory of small reliefs and later sewn boats.)"""
    d = -1 if flip else 1; h = L * .15; k = L / 560; X = lambda t: x + d * L * (t - .5); top, foot = V3(X(.54), y - h - L * .66), V3(X(.52), y - h * .8)
    for t in np.linspace(.28, .78, oars) if oars else (): p = V3(X(t), y - h * .62); q = p + (-d * L * .06, h * .84); stick(s, p, q, 1.8 * k, .5, 1.4 * k); s.P.b([q, q + (-d * 10 * k, 8 * k)], [4.6 * k, 3.4 * k, .6], tone=.85 * s.pale, dry=.2, n=6)
    stick(s, (X(.02), y - h * 1.9), (X(-.03), y + h * .12), 3.4 * k, .4, 1.8 * k ** .5); rim = pl.hull(s, x, y, L, h, 1.25, 1.05, tone, 3, 3.2 * k ** .5, flip)
    [s.shield((X(t), y - h * .62), 30 * k, k * .3, .9, 0.) for t in ()]
    for i in range(crew): t = .30 + .5 * i / max(1, crew - 1); trooper(s, (X(t), y - h * .30), .17 * k, flip, 'stand', 2, (Z2, (90, -520)), (Z2, (120, -560)), ('fist', 'fist'), seed=5 + i, step=.3)
    if furl: b(s, [V3(X(.30), top[1] + 40 * k), V3(X(.78), top[1] + 34 * k)], [5 * k, 10 * k, 5 * k], dry=.3); lay(s)
    else: pl.sail(s, ((X(.27), top[1] + L * .04), (X(.80), top[1] + L * .03), (X(.86), y - h * 1.5), (X(.26), y - h * 1.35)), .04, 6, 2.8 * k ** .5, saffron, .10); stick(s, (X(.24), top[1] + L * .035), (X(.83), top[1] + L * .022), 3. * k, .4, 1.8 * k ** .5)
    pl.banner(s, tuple(top + (0, 4)), tuple(top - (0, L * .10)), L * .11, tone=.1, saffron=.5 if s.pale > .7 and not saffron else 0, kind='fork'); stick(s, tuple(top), tuple(foot), 4.4 * k, .4, 2. * k ** .5); [b(s, [top + (0, 8), V3(X(t), y - h * 1.12)], 1.2 * k, tone=.7, dry=.2) for t in (.12, .92)]; lay(s)
    s.part([(X(.10), y - h * 1.34, 1), (X(.14), y - h * 1.84), (X(.21), y - h * 1.96), (X(.28), y - h * 1.80), (X(.32), y - h * 1.26, 1)], .14, 2.4 * k ** .5, [([(X(.10 + .04 * i), y - h * 1.36), (X(.14 + .025 * i), y - h * 1.8)], [1.2, .4]) for i in range(1, 6)], .28, 8 * k); return rim
def islandship(s, x, y, L=460, flip=False, tone=.3, saffron=0.):
    """A ship of the islands: mast of three poles, tilted square sail."""
    d = -1 if flip else 1; h = L * .14; k = L / 460; X = lambda t: x + d * L * (t - .5); top = V3(X(.52), y - h - L * .56); stick(s, (X(.05), y - h * 1.6), (X(.0), y + h * .1), 3. * k, .4, 1.6 * k ** .5); pl.hull(s, x, y, L, h, 1.1, 1.0, tone, 2, 3. * k ** .5, flip)
    pl.sail(s, ((X(.22), y - h - L * .60), (X(.90), y - h - L * .44), (X(.84), y - h * 1.5), (X(.20), y - h - L * .10)), .06, 7, 2.6 * k ** .5, saffron, .08); stick(s, (X(.18), y - h - L * .61), (X(.94), y - h - L * .43), 3. * k, .4, 1.6 * k ** .5); [stick(s, tuple(top), (X(t), y - h * .85), 3.2 * k, .4, 1.6 * k ** .5) for t in (.42, .52, .60)]
def islandhouse(s, x, y, w, h, tone=.14):
    """A house on posts; the ridge of its roof sinks in the middle and rises at both ends."""
    s.part([(x - w * 1.22, y - h, 1), (x - w * .6, y - h * .84), (x, y - h * .79), (x + w * .6, y - h * .84), (x + w * 1.22, y - h, 1), (x + w * .96, y - h * .70), (x + w * .90, y - h * .52, 1), (x, y - h * .50), (x - w * .90, y - h * .52, 1), (x - w * .96, y - h * .70)], tone * 1.6, 2.8, [([(x + w * u * 1.05, y - h * (.80 + .10 * u * u)), (x + w * u * .92, y - h * .53)], [.6, 1.5, .4]) for u in np.linspace(-.86, .86, 13)], .3, h * .08)
    s.part([(x - w * .76, y - h * .52, 1), (x + w * .76, y - h * .52, 1), (x + w * .72, y - h * .26, 1), (x - w * .72, y - h * .26, 1)], tone * .6, 2.4, [([(x + w * u, y - h * .50), (x + w * u, y - h * .28)], 1.2) for u in (-.56, -.38, .30, .48)], .24, 8); s.part(pl.box(x - w * .14, y - h * .47, x + w * .10, y - h * .26), .7, 1.8, (), 0, 0)
    s.part(pl.box(x - w * .84, y - h * .27, x + w * .84, y - h * .22), .4, 2.2, (), .3, 4); [stick(s, (x + w * u, y - h * .23), (x + w * u, y), max(2.6, w * .04), .4, 1.8) for u in (-.68, -.24, .24, .68)]
def jewelgate(s, x, y, w, h):
    """The war gate of Srivijaya: two carved posts, a beam that rises at both ends, stones set in gold."""
    def gem(c, r, sf=.6): s.part([(c[0], c[1] - r, 1), (c[0] + r * .72, c[1], 1), (c[0], c[1] + r, 1), (c[0] - r * .72, c[1], 1)], 0 if sf else .6, 1.8, [([(c[0] - r * .3, c[1] - r * .1), (c[0] + r * .1, c[1] - r * .5)], [.4, 1.2, .3])], .2, 4, sf)
    for d in (-1, 1): [gem((x + d * w * .86, y - h * v), h * .026, .6 if i % 2 else 0) for i, v in enumerate((.12, .22, .32, .42, .52, .62, .72))]
    [gem((x + w * u, y - h * (.885 + .05 * u * u)), h * .030, .6 if i % 2 == 0 else 0) for i, u in enumerate(np.linspace(-.92, .92, 9))]; gem((x, y - h * .985), h * .046); s.part([(x - w * 1.36, y - h * 1.04, 1), (x - w * .9, y - h * .97), (x, y - h * .94), (x + w * .9, y - h * .97), (x + w * 1.36, y - h * 1.04, 1), (x + w * 1.24, y - h * .90), (x + w * 1.12, y - h * .82, 1), (x, y - h * .81), (x - w * 1.12, y - h * .82, 1), (x - w * 1.24, y - h * .90)], .10, 3.6, (), .28, 14)
    for d in (-1, 1): a = x + d * w * .86; band(s.P, [(a - w * .15, y - 24), (a - w * .15, y - h * .80)], 6, 14, m='leaf'); band(s.P, [(a + w * .15, y - 24), (a + w * .15, y - h * .80)], 6, 14, m='leaf'); lay(s); s.part(pl.box(a - w * .2, y - h * .82, a + w * .2, y), .12, 3.4, (), .28, 12); s.part(pl.box(a - w * .28, y - 20, a + w * .28, y + 14), .3, 3., (), .3, 6)
    for d in (-1, 1): s.part([(x + d * w * .66, y - h * .81, 1), (x + d * w * .04, y - h * .81, 1), (x + d * w * .04, y, 1), (x + d * w * .66, y, 1)], .44, 3., [([(x + d * w * u, y - h * .80), (x + d * w * u, y - 6)], [1., 1.8, 1.]) for u in (.2, .35, .5)] + [([(x + d * w * .06, y - h * v), (x + d * w * .64, y - h * v)], 1.8) for v in (.2, .6)], .3, 12)
def cart(s, x, y, k=1., flip=False, seed=3):
    """A loaded two-wheeled cart that rests on its shafts. (x, y): the ground under the wheel."""
    d = -1 if flip else 1; g = np.random.RandomState(seed); pl.wheel(s, (x, y - 86 * k), 86 * k, .34, 10); s.part([(x - 190 * k, y - 122 * k, 1), (x + 190 * k, y - 122 * k, 1), (x + 190 * k, y - 94 * k, 1), (x - 190 * k, y - 94 * k, 1)], .34, 2.8 * k ** .5, (), .3, 6); stick(s, (x + d * 180 * k, y - 108 * k), (x + d * 400 * k, y - 8 * k), 8 * k, .3, 2. * k ** .5)
    for a, c, w, h in ((-110, 0, 74, 110), (20, 0, 84, 130), (130, 0, 62, 96), (-50, 96, 76, 104), (70, 112, 72, 96)): pl.sack(s, x + a * k, y - (122 + c) * k, w * k, h * k, .06 + .16 * g.rand())
    pl.chest(s, x - 10 * k, y - 316 * k, 78 * k, 62 * k); [stick(s, (x + a * k, y - 120 * k), (x + a * 1.06 * k, y - 250 * k), 5 * k, .4, 1.8 * k ** .5) for a in (-184, 184)]
def scale(s, c, k=1.):
    """A balance held at the middle of its beam, both pans level."""
    x, y = c; stick(s, (x - 190 * k, y + 60 * k), (x + 190 * k, y + 60 * k), 5 * k, .4, 2.); b(s, [(x, y), (x, y + 60 * k)], 2.4, dry=.1)
    for d in (-1, 1): a = x + d * 180 * k; [b(s, [(a, y + 62 * k), (a + z * 62 * k, y + 210 * k)], 1.4, dry=.1) for z in (-1, 0, 1)]; lay(s); [pl.pot(s, a - 14 * k, y + 212 * k, 17 * k, .2, 1.6) if d < 0 else s.part([(a - 40 * k, y + 212 * k, 1), (a - 10 * k, y + 176 * k), (a + 34 * k, y + 212 * k, 1)], .3, 1.8, (), .2, 5)]; s.part([(a - 74 * k, y + 208 * k, 1), (a, y + 216 * k), (a + 74 * k, y + 208 * k, 1), (a + 40 * k, y + 240 * k), (a - 40 * k, y + 240 * k)], .3, 2.4, (), .3, 6)
def reach(s, x0, x1, X0, X1, y0, y1=1452, tone=.2, n=30):
    """A river that comes towards us between its two banks: narrow far off, wide in front, no straight edge."""
    g = s.g; T = np.linspace(0, 1, 8); xl = lambda t: x0 + (X0 - x0) * t ** 1.5 + 12 * math.sin(9 * t); xr = lambda t: x1 + (X1 - x1) * t ** 1.5 + 12 * math.sin(7 * t + 1); Y = lambda t: y0 + (y1 - y0) * t; L = [(xl(t), Y(t)) for t in T]; R = [(xr(t), Y(t)) for t in T]; F = []
    for _ in range(n): q = g.uniform(.03, .97); l = min(g.uniform(50, 170) * (.35 + q), (xr(q) - xl(q)) * .6); x = g.uniform(xl(q) + 14, xr(q) - l - 14); y = Y(q); F.append(([(x, y), (x + l * .3, y - 5), (x + l * .6, y + 3), (x + l, y - 2)], np.array([.4, 1.6, 2.2, .4]) * g.uniform(.6, 1.3) * (.5 + q)))
    s.part([(*L[0], 1), *L[1:-1], (*L[-1], 1), (*R[-1], 1), *R[-2:0:-1], (*R[0], 1)], tone, 1.6, F, .12, 40, dry=.8)
def pillow_dust(s, y0=1120, y1=1410, a=.13): s.dust(y0, y1, a)
def base(s, g=(60, 1590), hills=True, y=1386):
    """The far line, the ground and some grass; full strength."""
    s.pale = 1.; hills and far(s); s.ground(y, 40, 1600, 12, .4); grasses(s, g)
def spearman(s, x, y, k, fl=False, sd=5, who=trooper, lean=2, **w):
    """A man who stands with his spear upright in the near hand."""
    X = x + (-1 if fl else 1) * 106 * k; return who(s, (x, y), k, fl, 'stand', lean, (Z2, (72, -520)), (Z2, (110, -470)), (('fist', lambda: s.spear((X, y - 1130 * k), (X + 2, y), 3.6 * k ** .5, 92 * k), 5), 'fist'), Z2, seed=sd, **w)
def onelephant(s, at, k, who, flip=False, legs='walk', tone=.26, sit=.66, seed=5, **w):
    """A man who sits on the neck cloth of an elephant."""
    q = s.mount(at, k, flip)((610, 128)); who(s, (float(q[0]), float(q[1]) + 6 * k), sit, flip, 'sit', 0, **w); s.elephant(at, k, flip, tone=tone, legs=legs, seed=seed)


# ================================================================ Rajaraja 1: Boats on the Sand
def kandalur_story_1(folder):
    """Rajaraja Chola listens to a merchant who shows him an empty purse and points to the west."""
    s = Scene('kandalur_story_1', 8101); rajaraja(s, (520, 1372), 1.02, False, 'stand', 2, (Z2, (-80, -480)), (Z2, (200, -590)), ('fist', 'open'), Z2, seed=4, sword=True, step=.4)
    s.man((1130, 1370), .98, True, 'stand', 4, (Z2, (150, -600)), (Z2, (150, -960)), (('fist', lambda: s.part([(966, 770, 1), (996, 768, 1), (1004, 830), (1000, 890, 1), (978, 880), (960, 894, 1), (958, 830)], .3, 2.6, [([(980, 780), (976, 870)], [1.6, .5])], .3, 6), 6), 'point'), (0, 0), coat=.08, skirt=.04, sash=0., head=dict(hat='wound', moustache='down', beard='short', age=1, nose=.3, tone=.04), seed=8, step=.4)
    s.pale = .7; stonehall(s, (170, 1460), 210, 1330, 44); s.pale = .5; rockhills(s, 1000, ((330, 220, 300), (560, 190, 220), (1120, 230, 260)), .42); s.pale = 1.; pl.boards(s, 1386, n=3); s.save(folder, 1420, 1440)
def kandalur_story_2(folder):
    """Two young sailors look down on a whole beach full of great boats and swallow."""
    s = Scene('kandalur_story_2', 8102); trooper(s, (250, 1180), .88, False, 'stand', 4, (Z2, (-70, -480)), (Z2, (180, -600)), ('fist', 'open'), (0, 0), seed=7, tilt=14, head=dict(hat=smallturban, tone=.05, moustache=None, saffron=.5, beard=None)); trooper(s, (530, 1210), .90, False, 'stand', 2, (Z2, (90, -500)), (Z2, (110, -480)), ('fist', 'fist'), Z2, seed=10, tilt=14, head=dict(hat=smallturban, tone=.3, moustache='thin'))
    dune(s, [(-60, 1170), (200, 1176), (470, 1196), (640, 1230), (760, 1310), (900, 1452)]); s.pale = .9; beached(s, 1280, 1350, 560); s.pale = .8; beached(s, 1080, 1220, 380, True, .3); beached(s, 1470, 1200, 360, False, .16); s.pale = .7; [beached(s, x, y, L, i % 2 == 1, .2 + .1 * (i % 3)) for i, (x, y, L) in enumerate(((880, 1130, 230), (1130, 1120, 240), (1390, 1110, 230), (1580, 1112, 200), (760, 1070, 150), (940, 1064, 150), (1120, 1060, 150), (1300, 1056, 150), (1480, 1056, 150)))]
    s.pale = .6; pl.water(s, 880, 1020, 420, 1640, .2, 30, 1.); s.pale = .7; pl.coconut(s, 70, 1180, 640, .16); s.pale = 1.; pl.sun(s, 1180, 520, 60); s.save(folder, 1420, 1440)
def kandalur_story_3(folder):
    """By first light Rajaraja Chola lies behind a sand hill and counts the boats with one finger, while a crew sleeps in front of a hut."""
    s = Scene('kandalur_story_3', 8103); dune(s, [(-60, 1010), (180, 1000), (420, 1040), (620, 1120), (760, 1260), (900, 1452)]); rajaraja(s, (330, 1690), 1.06, False, 'stand', 12, (Z2, (70, -600)), (Z2, (290, -790)), ('fist', 'point'), Z2, seed=4)
    s.pale = .85; [trooper(s, (x, y), .5, fl, 'sit', ln, (Z2, (-150, -74)), (Z2, (130, -90)), ('open', 'open'), (0, .4), seed=sd, tilt=30, head=dict(hat=smallturban, tone=.1, face=dict(shut=1))) for x, y, fl, ln, sd in ((1070, 1330, False, 8, 5), (1290, 1346, True, 10, 7), (1500, 1330, True, 6, 9))]; s.pale = .75; pl.hut(s, 1290, 1290, 230, 270, 'thatch'); s.pale = .7; [beached(s, x, y, 250, i % 2 == 0, .24) for i, (x, y) in enumerate(((780, 1010), (1040, 985), (1310, 975), (1560, 985)))]
    s.pale = .6; pl.water(s, 800, 930, 420, 1640, .2, 26, 1.); s.pale = .7; pl.coconut(s, 1560, 1290, 560, -.12); s.pale = 1.; pl.sun(s, 900, 690, 66); s.save(folder, 1420, 1440)
def kandalur_truth_1(folder):
    """A cutter strikes a short sentence into stone while people wait for more, but there is no more."""
    s = Scene('kandalur_truth_1', 8104); ch = lambda: stick(s, (616, 742), (760, 800), 7, .5, 2.2); hm = lambda: (s.part([(520, 640, 1), (590, 628, 1), (596, 672, 1), (526, 684, 1)], .5, 2.6, (), .3, 7), stick(s, (470, 730), (556, 660), 7, .3, 2.))
    s.man((400, 1370), 1.0, False, 'stand', 6, (Z2, (90, -640)), (Z2, (196, -624)), (('fist', hm, 6), ('fist', ch, 5)), Z2, dress='dhoti', skirt=.05, hem=None, jewel=False, seed=8, step=.7, head=dict(hat=smallturban, moustache='down', beard='short', tone=.05, saffron=.5, nose=.3)); slab(s, 850, 1372, 150, 800)
    s.pale = .92; tamil(s, (1180, 1368), .92, True, 'stand', 2, (Z2, (70, -530)), (Z2, (90, -520)), ('open', 'open'), Z2, seed=6, coat=.2, skirt=.04); s.pale = .85; s.man((1370, 1360), .94, True, 'stand', 4, (Z2, (-70, -480)), (Z2, (110, -540)), ('fist', 'open'), Z2, dress='dhoti_long', skirt=.02, sash=0., over=cloth(s), seed=5, head=dict(hat=topknot(.4, 1., False), moustache='down', age=1)); boy(s, (1530, 1364), .62, True, 'stand', 4, (Z2, (60, -480)), (Z2, (90, -480)), dress='dhoti', seed=9, tilt=-12)
    s.pale = .5; s.part([(-40, 520, 1), (1700, 520, 1), (1700, 1330, 1), (-40, 1330, 1)], .10, 2.6, [([(-20, y), (800, y + 3), (1660, y)], [.5, 1.4, .5]) for y in (640, 780, 920, 1060, 1200)], .2, 30); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); s.save(folder, 1418, 1440)
def kandalur_truth_2(folder):
    """Two scholars of our time sit over the same book; one draws a boat in the air and the other a house."""
    s = Scene('kandalur_truth_2', 8105); L = lambda *q: [s.P.b([a, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2 - 2), c], [1.6, 2.4, 1.4], tone=.7, dry=.6) for a, c in zip(q, q[1:])]; s.P.b([(550, 580), (600, 640), (700, 656), (790, 640), (836, 576)], [1.6, 2.6, 1.6], tone=.7, dry=.6); L((550, 580), (836, 576)); L((690, 576), (690, 420), (790, 548), (694, 550)); L((930, 656), (930, 550), (1106, 550), (1106, 656), (930, 656)); L((900, 552), (1018, 450), (1138, 552)); L((994, 654), (994, 594), (1044, 594), (1044, 654))
    woman(s, (380, 1290), 1.12, False, 'sit', 3, (Z2, (120, -96)), (Z2, (196, -500)), ('open', 'point'), (0, 0), age=1, coat=.3, skirt=.05, hem='leaf', seed=6, tilt=4, head=dict(hat=flowerhair, tone=.0, saffron=0., face=dict(nose=.1, brow=-.6, jaw=-.6, lip=.3, eye=.6, thick=-.6, mature=.7)))
    s.man((1270, 1290), 1.12, True, 'sit', 4, (Z2, (110, -96)), (Z2, (200, -480)), ('open', 'point'), (0, 0), coat=.04, skirt=.12, plain=True, sash=None, jewel=False, braids=False, seed=9, head=dict(hat=glasses(shorthair), moustache='down', beard=None, age=2, tone=.03, nose=.3, face=dict(mature=1., skin=.2)))
    s.part([(660, 1216, 1), (740, 1196), (822, 1212, 1), (904, 1196), (984, 1216, 1), (1000, 1250, 1), (910, 1232), (822, 1248, 1), (734, 1232), (644, 1250, 1)], 0, 2.6, [([(676 + 12 * i, 1218 + 5 * i), (740, 1206 + 6 * i), (812, 1220 + 5 * i)], [.4, 1., .4]) for i in range(4)] + [([(834, 1220 + 5 * i), (904, 1206 + 6 * i), (966 + 4 * i, 1218 + 5 * i)], [.4, 1., .4]) for i in range(4)], .16, 8)
    s.part([(600, 1250, 1), (1046, 1250, 1), (1056, 1284, 1), (590, 1284, 1)], .3, 3., (), .3, 8); [stick(s, (x, 1284), (x, 1384), 11, .3, 2.2) for x in (630, 1016)]; s.pale = .6; g = np.random.RandomState(4)
    for y in (420, 640, 860, 1080):
        x = 60
        while x < 1580:
            w = g.uniform(18, 42); h = g.uniform(110, 160)
            if g.rand() < .86 and not (y == 640 and 470 < x < 1150): s.part(pl.box(x, y - h, x + w - 3, y), (.05, .2, .4, .12)[g.randint(4)], 1.8, [([(x + 3, y - h * .8), (x + w - 6, y - h * .8)], 1.2)], .3, 5, .35 if g.rand() < .06 else 0)
            x += w
        [s.part(pl.box(a, y, c, y + 16), .3, 2.2, (), .3, 4) for a, c in (((30, 500), (1180, 1610)) if y == 640 else ((30, 1610),))]
    s.pale = 1.; pl.boards(s, 1386, n=3); s.save(folder, 1420, 1440)
def kandalur_truth_3(folder):
    """Rajaraja Chola walks along the beach after his first victory with wet feet and his sword over his shoulder."""
    s = Scene('kandalur_truth_3', 8106); x, y, k = 900, 1372, 1.04; h = (x + 92 * k, y - 640 * k); rajaraja(s, (x, y), k, False, 'stand', 2, (Z2, (66, -622)), (Z2, (130, -500)), (('fist', lambda: sword(s, h, (x - 190, y - 1030 * k), 12), 7), 'fist'), Z2, seed=4, step=1., skirt=.03)
    s.pale = .85; spearman(s, 500, 1350, .84, False, 5, shield=True); s.pale = .8; spearman(s, 250, 1330, .76, False, 7); s.pale = .75; spearman(s, 90, 1310, .66, False, 9, shield=True); s.pale = 1.; [b(s, [(a, 1400 + 5 * (i % 2)), (a + 26, 1396 + 5 * (i % 2)), (a + 50, 1402 + 5 * (i % 2))], [1., 4., 1.], tone=.4, dry=.5) for i, a in enumerate(range(120, 820, 90))]
    s.pale = .8; pl.water(s, 1130, 1330, 1060, 1640, .2, 34, 1.); pl.water(s, 1000, 1130, 20, 1640, .18, 34, 1.); s.pale = .6; [beached(s, a, z, L, fl, .3) for a, z, L, fl in ((1230, 1010, 200, False), (1440, 1000, 220, True))]; [pl.puffs_(s, (a, 980), h_, 150, i, .16) for i, (a, h_) in enumerate(((1220, 300), (1450, 380)))]; s.pale = 1.; pl.sun(s, 1130, 420, 60); s.ground(1392, 40, 1100, 9, .3); s.save(folder, 1418, 1440)


# ================================================================ Rajaraja 2: The Guest Who Was a King
def saktivarman_story_1(folder):
    """Saktivarman stands at a window of the palace and looks to the north, his food untouched behind him."""
    s = Scene('saktivarman_story_1', 8201); sakti(s, (840, 1372), 1.02, True, 'stand', 2, (Z2, (-60, -500)), (Z2, (220, -640)), ('fist', 'open'), (0, -.3), seed=4, tilt=-4, step=.3); s.pale = .95; sh.plate(s, (1290, 1206), 1.2, 'rice'); pl.pot(s, 1410, 1210, 30); s.part([(1180, 1218, 1), (1460, 1218, 1), (1452, 1240, 1), (1188, 1240, 1)], .3, 3., (), .3, 9); [stick(s, (x, 1238), (x + d, 1380), 8, .3) for x, d in ((1210, -14), (1430, 14))]
    s.pale = .7; pl.curtain(s, 1430, 1600, 230, 1366, 1, tone=.16, saffron=.4); s.pale = .8; pl.window(s, 340, 1010, 300, 740, kind='point', sill=True); s.pale = .55; pl.coconut(s, 200, 1000, 520, .1); pl.coconut(s, 400, 1002, 420, -.1); pl.coconut(s, 520, 1000, 320, .08); rockhills(s, 1000, ((330, 200, 120),), .4); s.pale = 1.; pl.boards(s, 1386, n=3); s.save(folder, 1420, 1440)
def saktivarman_story_2(folder):
    """Rajaraja Chola and Saktivarman play a board game, and Rajaraja's eyes are on the map beside it."""
    s = Scene('saktivarman_story_2', 8202); sh.plan(s, (780, 1424), .62); rajaraja(s, (410, 1300), 1.14, False, 'sit', 4, (Z2, (-150, -74)), (Z2, (184, -130)), ('fist', 'open'), (0, .1), seed=4, tilt=26); sakti(s, (1240, 1300), 1.10, True, 'sit', 6, (Z2, (-150, -74)), (Z2, (186, -140)), ('fist', 'open'), (0, .1), seed=5, tilt=12); board(s, 826, 1224, 1.)
    s.pale = .85; pl.lamp(s, 826, 1150, 640); s.pale = .6; stonehall(s, (130, 1510), 230, 1250, 42); s.pale = 1.; s.glow(840, 540, 360, .34); s.ground(1390, 40, 420, 4, .3); s.ground(1390, 1180, 1600, 4, .3); s.save(folder, 1428, 1440)
def saktivarman_story_3(folder):
    """Saktivarman rides in front of the army into a village, and Rajaraja Chola stays a few steps behind him on purpose."""
    s = Scene('saktivarman_story_3', 8203); mounted(s, (780, 1376), .92, False, 'walk', (Z2, (-70, -560)), (Z2, (190, -620)), ('fist', 'reins'), 2, who=dict(hat=knot, moustache='thin', tone=.02, saffron=.5, face=dict(nose=0., hook=-.4, jaw=-.4, eye=.6, mature=-.6, skin=.3)), seed=4, horse=dict(tone=.04, seed=9), **{**KING, 'over': cloth(s, .12)}); s.pale = .9; mounted(s, (270, 1330), .72, False, 'walk', (Z2, (-70, -560)), (Z2, (190, -620)), ('fist', 'reins'), 2, who=RAJARAJA, seed=5, horse=dict(tone=.3, seed=6), **KING)
    s.pale = .92; hoe = lambda: (s.part([(1378, 1300, 1), (1396, 1330), (1392, 1372, 1), (1318, 1384, 1), (1330, 1340)], .5, 2.6, (), .3, 7), stick(s, (1390, 760), (1386, 1330), 6, .3, 2.)); s.man((1520, 1366), .84, True, 'stand', 8, (Z2, (120, -600)), (Z2, (150, -700)), (('fist', hoe, 6), 'open'), (0, 0), dress='dhoti_long', skirt=.02, sash=None, jewel=False, seed=8, head=dict(hat=smallturban, moustache='down', tone=.05, age=1)); s.pale = .8; tamil(s, (1280, 1290), .62, True, 'stand', 6, (Z2, (130, -600)), (Z2, (150, -620)), ('open', 'open'), Z2, seed=6, coat=.24, skirt=.1); s.pale = .65; pl.hut(s, 1500, 1190, 150, 200, 'thatch'); pl.hut(s, 1240, 1130, 100, 130, 'thatch'); pl.coconut(s, 1600, 1150, 560, -.05)
    s.pale = .6; s.army(1160, 30, 640, 12, 78, .36, flags=2); pl.water(s, 1000, 1090, 20, 1100, .2, 26, 1.); base(s, (60, 1100)); s.save(folder, 1412, 1440)
def saktivarman_truth_1(folder):
    """Rajaraja Chola sets a small crown on Saktivarman's head with both hands."""
    s = Scene('saktivarman_truth_1', 8204); crownobj(s, 936, 706, 1.05); rajaraja(s, (640, 1372), 1.02, False, 'stand', 6, (Z2, (170, -640)), (Z2, (256, -660)), ('open', 'open'), (0, 0), seed=4, tilt=16, step=.5); sakti(s, (960, 1370), 1.0, True, 'kneel', 4, (Z2, (110, -430)), (Z2, (130, -430)), ('open', 'open'), (-.9, -.9), seed=5, tilt=14)
    s.pale = .75; [spearman(s, x, 1330, k, fl, sd, tilt=8) for x, k, fl, sd in ((190, .80, False, 5), (1330, .80, True, 7), (1520, .78, True, 9))]; s.pale = .55; stonehall(s, (60, 380, 1230, 1600), 210, 1290, 40); s.pale = 1.; pl.carpet(s, 380, 1290, 1376, 1420); s.save(folder, 1424, 1440)
def saktivarman_truth_2(folder):
    """Jata Choda Bhima sits high on his elephant before the gate of Kanchi, and a child looks at him from a roof."""
    s = Scene('saktivarman_truth_2', 8205); at, k = (1060, 1376), .80; q = s.mount(at, k, True)((610, 128)); X, Y = float(q[0]) - 62, float(q[1])
    s.man((float(q[0]), Y + 4), .70, True, 'sit', 0, (Z2, (90, -300)), (Z2, (120, -150)), (('fist', lambda: s.spear((X - 22, Y - 540), (X + 20, Y + 40), 3.4, 90), 5), 'fist'), Z2, dress='kilt', studs=True, coat=.3, skirt=.1, barelegs=True, sash=0., hem=None, seed=5, head=dict(hat=smallturban, moustache='up', beard='full', tone=.3, face=dict(jaw=1., chin=.6, brow=.8, thick=1., skin=.6)), tilt=6); s.elephant(at, k, True, tone=.28, seed=5)
    s.pale = .92; boy(s, (246, 740), .40, False, 'stand', 6, (Z2, (100, -500)), (Z2, (140, -520)), dress='dhoti', seed=9, tilt=6, saffron=.5); s.pale = .8; s.part([(20, 742, 1), (440, 742, 1), (440, 776, 1), (20, 776, 1)], .3, 3., (), .3, 8); s.part(pl.box(44, 776, 416, 1340), .06, 3., [([(60, y), (400, y + 3)], [.4, 1.2, .4]) for y in (900, 1060, 1200)], .22, 18); s.part(pl.box(190, 1000, 300, 1340), .6, 2.6, (), 0, 0) if 0 else pl.door(s, 236, 1340, 70, 320, True)
    s.pale = .6; stonehall(s, (520, 860), 330, 1290, 52); pl.wall(s, (980, 1290), (1700, 1290), 470, 470, mw=70, tone=.16, seed=3); s.pale = .5; [pl.hut(s, x, 1000, 90, 120, 'tiles', things=False) for x in (640, 760)]; s.pale = 1.; s.ground(1388, 40, 1600, 12, .4); grasses(s, (60, 1590)); s.save(folder, 1414, 1440)
def saktivarman_truth_3(folder):
    """A bride and a bridegroom sit side by side under flowers, and Rajaraja Chola behind them looks very pleased."""
    s = Scene('saktivarman_truth_3', 8206); tamil(s, (560, 1320), 1.06, False, 'sit', 0, (Z2, (100, -110)), (Z2, (150, -110)), ('open', 'open'), (0, .3), seed=6, coat=.2, skirt=.03, tilt=12, head=dict(saffron=.6), front=lambda H, up, k, lw: garland(s, *[tuple(np.array(H.to(up(p)[:2])) / s.u) for p in ((-44, -800), (44, -800))], 170, 22, .6, 9))
    s.man((1090, 1320), 1.08, True, 'sit', 0, (Z2, (-150, -74)), (Z2, (150, -100)), ('open', 'open'), (0, .3), seed=5, tilt=8, dress='dhoti_long', skirt=.02, pattern=(50, 1.), sash=.5, head=dict(hat=topknot(.55, .6, True), moustache='thin', saffron=.5, face=dict(jaw=-.4, mature=-1., skin=.3)), front=lambda H, up, k, lw: garland(s, *[tuple(np.array(H.to(up(p)[:2])) / s.u) for p in ((-50, -800), (50, -800))], 180, 22, .6, 9))
    s.pale = .92; rajaraja(s, (820, 1250), .92, False, 'stand', 0, (Z2, (60, -500)), (Z2, (100, -500)), ('open', 'open'), Z2, seed=4, tilt=10); s.pale = .9; garland(s, (180, 260), (820, 250), 60, 34, .6, 11); garland(s, (820, 250), (1460, 260), 60, 34, .6, 11); [garland(s, (x, 270), (x + 4, 270 + h), 0, int(h / 22), .6, 9) for x, h in ((260, 330), (1380, 330), (330, 200), (1310, 200))]; s.pale = .7; [stick(s, (x, 236), (x, 1360), 13, .3) for x in (180, 1460)]
    s.pale = .6; [(tamil if i % 2 else trooper)(s, (x, 1250), .5, fl, 'sit', 0, (Z2, (60, -110)), (Z2, (110, -110)), ('open', 'open'), Z2, seed=5 + i) for i, (x, fl) in enumerate(((90, False), (310, False), (1330, True), (1550, True)))]; s.pale = 1.; pl.carpet(s, 260, 1390, 1350, 1410); s.save(folder, 1418, 1440)


# ================================================================ Rajaraja 3: The River Behind Him
def satyashraya_story_1(folder):
    """Rajaraja Chola's elephant steps out of the river on the far bank, and water runs from its sides."""
    s = Scene('satyashraya_story_1', 8301); at, k = (760, 1384), .84; g = s.g; [b(s, [(x, y), (x - 3, y + l * .5), (x + 2, y + l)], [.6, 2.6, .4], tone=.7, dry=.5) for x, y, l in ((g.uniform(480, 1010), g.uniform(1080, 1130), g.uniform(50, 130)) for _ in range(16))]; shallows(s, -40, 860, 1330, shore=True, n=14)
    q = s.mount(at, k)((610, 128)); X, Y = float(q[0]), float(q[1]); rajaraja(s, (X, Y + 4), .72, False, 'sit', 2, (Z2, (-150, -74)), (Z2, (190, -330)), ('fist', 'open'), Z2, seed=4, sash=.5); s.elephant(at, k, tone=.28, seed=5)
    s.pale = .8; [spearman(s, x, y, kk, False, sd, shield=sd % 2 == 1) for x, y, kk, sd in ((290, 1420, .66, 5), (130, 1400, .6, 7))]; s.pale = .65; pl.water(s, 1080, 1340, 20, 780, .22, 40, 1.); s.pale = .55; s.army(1120, 40, 560, 10, 54, .36, flags=2); pl.forest(s, 1060, 20, 700, 50, seed=5); base(s, (1380, 1580)); s.save(folder, 1418, 1440)
def satyashraya_story_2(folder):
    """Rajaraja Chola turns round and sees his long row of heavy carts, and beyond them the wide river."""
    s = Scene('satyashraya_story_2', 8302); rajaraja(s, (1290, 1372), 1.04, True, 'stand', -2, (Z2, (-80, -480)), (Z2, (120, -880)), ('fist', 'open'), (0, .2), seed=4, sword=True, step=.6); s.pale = .92; cart(s, 640, 1372, .98, False, 3); s.pale = .85; trooper(s, (1010, 1330), .74, True, 'stand', 4, (Z2, (-60, -500)), (Z2, (190, -600)), ('fist', 'open'), (0, 0), seed=7)
    s.pale = .8; cart(s, 300, 1240, .60, False, 5); s.pale = .7; cart(s, 610, 1150, .38, False, 7); s.pale = .65; cart(s, 420, 1090, .26, False, 9); cart(s, 580, 1054, .18, False, 11); s.pale = .6; pl.water(s, 930, 1030, 20, 1640, .24, 40, 1.); s.pale = .5; pl.forest(s, 926, 40, 1600, 34, seed=5); s.pale = 1.; far(s, (880, 870, 880, 860, 870, 850, 860.)); s.ground(1392, 40, 1600, 12, .4); grasses(s, (60, 1590)); s.save(folder, 1416, 1440)
def satyashraya_story_3(folder):
    """Spearmen of Satyashraya step to both sides, and an elephant runs through the open lane between them."""
    s = Scene('satyashraya_story_3', 8303); spearman(s, 150, 1404, .70, False, 5, chalukya, -6, shield=True, step=.9); chking(s, (1530, 1404), .72, True, 'stand', -4, (Z2, (-60, -500)), (Z2, (150, -900)), ('fist', ('fist', lambda: sword(s, (1530 - 184 * .72, 1404 - 934 * .72), (1530 - 250 * .72, 1404 - 1250 * .72), 9), 5)), Z2, seed=5, step=.7); s.pale = .9; spearman(s, 40, 1370, .62, False, 8, chalukya, -4); s.pale = 1.; [pl.puffs_(s, (x, 1380), 150, 230, i, .10) for i, x in enumerate((240, 400))]; s.pale = .96; onelephant(s, (500, 1352), .86, trooper, sit=.56, near=(Z2, (-60, -260)), far=(Z2, (160, -260)), hands=('fist', 'fist'), seed=5)
    s.pale = .65; [spearman(s, x, 1150, .40, x > 700, sd, chalukya) for x, sd in ((60, 6), (140, 9), (1340, 7), (1420, 9), (1580, 5))]; s.pale = .55; s.army(1090, 40, 380, 9, 60, .36, flags=1); s.army(1090, 1200, 1600, 9, 60, .36, flags=1, flip=True); s.pale = 1.; s.dust(1080, 1410, .14); base(s, (60, 1590)); s.save(folder, 1414, 1440)
def satyashraya_truth_1(folder):
    """Satyashraya rides away into a dust cloud and looks back over his shoulder, more angry than afraid."""
    s = Scene('satyashraya_truth_1', 8304); mounted(s, (800, 1376), 1.02, False, 'gallop', (Z2, (-70, -560)), (Z2, (190, -620)), ('fist', 'reins'), 8, who=SATYA, seed=5, look_back=True, studs=True, coat=.16, skirt=.02, sash=0., beads=True, horse=dict(tone=.26, seed=6)); s.pale = .7; [kd.flagrider(s, (x, y), k, False, 'gallop', .2, who=dict(hat=smallturban, moustache='down', tone=t), coat=c, seed=sd, horse=dict(tone=t, seed=sd)) for x, y, k, c, t, sd in ((1420, 1250, .46, .2, .1, 6), (1240, 1190, .36, .1, .3, 8))]
    s.pale = .55; [pl.banner(s, (x, 1080), (x + 4, 880 + 8 * i), 80, tone=.1 + .1 * i, saffron=.5 if i == 1 else 0) for i, x in enumerate((90, 210, 330))]; s.army(1090, 40, 420, 9, 56, .36, flags=0); s.pale = 1.; [pl.puffs_(s, (x, 1370), h, w, i, .15) for i, (x, h, w) in enumerate(((1500, 420, 330), (1300, 300, 280), (330, 170, 260), (180, 120, 200)))]; s.dust(1060, 1410, .16); base(s, (60,)); s.save(folder, 1414, 1440)
def satyashraya_truth_2(folder):
    """A farmer's wife stands before her empty grain jar while soldiers walk off with a sack."""
    s = Scene('satyashraya_truth_2', 8305); tamil(s, (330, 1370), 1.0, False, 'stand', 4, (Z2, (100, -520)), (Z2, (196, -560)), ('open', 'open'), Z2, seed=6, coat=.24, skirt=.12, tilt=16, head=dict(face=dict(mature=.2))); s.part([(596, 976, 1), (640, 962), (690, 960), (740, 976, 1), (690, 992), (640, 992)], .85, 2.4, (), 0, 0); s.part([(580, 960, 1), (756, 960, 1), (736, 1000), (800, 1090), (812, 1200), (766, 1330), (716, 1376, 1), (620, 1376, 1), (570, 1330), (524, 1200), (536, 1090), (600, 1000)], .24, 3.6, [([(540, 1100), (668, 1124), (796, 1100)], [.6, 2., .6]), ([(530, 1130), (668, 1156), (806, 1130)], [.6, 1.6, .6])], .34, 30); [f(s, [(500 + 17 * i, 1384 + 5 * (i % 3)), (505 + 17 * i, 1384 + 5 * (i % 3))], 3.) for i in range(9)]; lay(s)
    s.pale = .92; pl.sack(s, 1196, 640, 86, 150, .08); trooper(s, (1230, 1364), .92, False, 'stand', 10, (Z2, (-60, -800)), (Z2, (110, -500)), ('open', 'fist'), (0, 0), seed=5, step=1.1, tilt=6); s.pale = .85; spearman(s, 1480, 1340, .82, False, 7, shield=True, step=.9); s.pale = .65; pl.hut(s, 940, 1200, 170, 240, 'thatch'); pl.hut(s, 90, 1180, 130, 190, 'thatch'); pl.mango(s, 1330, 1120, 260); base(s, (60, 960, 1590)); s.save(folder, 1412, 1440)
def satyashraya_truth_3(folder):
    """Rajaraja Chola and Satyashraya each stand on their own bank of the river, and each lifts his sword as the winner."""
    s = Scene('satyashraya_truth_3', 8306); rajaraja(s, (440, 1372), 1.0, False, 'stand', 0, (Z2, (-80, -480)), (Z2, (150, -990)), ('fist', ('fist', lambda: sword(s, (600, 350), (650, 40), 11), 6)), Z2, seed=4, step=.6); chking(s, (1290, 1372), 1.0, True, 'stand', 0, (Z2, (-80, -480)), (Z2, (150, -990)), ('fist', ('fist', lambda: sword(s, (1130, 350), (1080, 40), 11), 6)), Z2, seed=5, step=.6)
    s.pale = .88; bow = lambda: (b(s, [(214, 680), (256, 840), (254, 990), (212, 1160)], [2., 6., 6., 2.], dry=.2), b(s, [(214, 682), (212, 1158)], 1.4, dry=.1), lay(s)); s.man((170, 1340), .86, False, 'stand', 2, (Z2, (84, -510)), (Z2, (120, -500)), (('fist', bow, 5), 'fist'), Z2, seed=7, quiver=True, head={**RAJENDRA, 'moustache': 'thin', 'face': {**RAJENDRA['face'], 'mature': -.8}}, **{**KING, 'beads': False}); spearman(s, 1530, 1340, .84, True, 9, chalukya, shield=True)
    s.pale = .8; reach(s, 690, 990, 560, 1150, 1026); s.pale = .7; pl.water(s, 1000, 1044, 470, 1210, .2, 14, 1.); s.pale = .55; s.army(1080, 30, 560, 10, 56, .36, flags=2); s.army(1080, 1150, 1610, 10, 56, .36, flags=2, flip=True); base(s, (60, 1590), y=1390); s.save(folder, 1418, 1440)


# ================================================================ Rajendra 1: Two Roads
def maski_story_1(folder):
    """Rajendra Chola holds a letter from his sister, stands up and looks at two doors, one to the east and one to the west."""
    s = Scene('maski_story_1', 8401); sh.palmleaves(s, (962, 772), .74, -.12); rajendra(s, (720, 1372), 1.04, False, 'stand', 0, (Z2, (-80, -490)), (Z2, (196, -590)), ('open', 'open'), (0, 0), seed=4, look_back=True, step=.3, over=cloth(s)); s.man((1130, 1370), .92, True, 'kneel', 6, (Z2, (120, -230)), (Z2, (140, -330)), ('fist', 'open'), Z2, dress='dhoti', skirt=.16, hem=None, jewel=False, sash=0., seed=8, tilt=-10, head=dict(hat=topknot(.4, 1., False), moustache='thin', face=dict(mature=-.6, skin=.8)))
    s.pale = .8; pl.door(s, 250, 1340, 130, 800, True, .3, 3.2); pl.door(s, 1440, 1340, 130, 800, True, .3, 3.2); s.pale = .6; stonehall(s, (470, 1200), 210, 1330, 40); s.pale = .7; pl.seat(s, 730, 1330, 200, 150, back=True, saffron=.3) if 0 else None; s.pale = 1.; pl.boards(s, 1386, n=3); s.save(folder, 1420, 1440)
def maski_story_2(folder):
    """Rajendra Chola and Araiyan Rajarajan stand back to back at a fork of the road, each before his own army."""
    s = Scene('maski_story_2', 8402); rajendra(s, (690, 1372), 1.04, True, 'stand', 0, (Z2, (-60, -500)), (Z2, (240, -690)), ('fist', 'point'), Z2, seed=4, step=.5, sword=True, over=cloth(s)); araiyan(s, (950, 1372), 1.02, False, 'stand', 0, (Z2, (-60, -500)), (Z2, (150, -560)), ('fist', 'fist'), Z2, seed=6, step=.5, sword=True)
    s.pale = .78; [spearman(s, x, y, k, fl, sd, shield=sd % 2 == 1) for x, y, k, fl, sd in ((330, 1290, .60, True, 5), (180, 1270, .56, True, 7), (1290, 1290, .60, False, 9), (1450, 1270, .56, False, 6))]; s.pale = .6; s.army(1130, 30, 540, 11, 74, .38, flags=2, flip=True); s.army(1130, 1100, 1610, 11, 74, .38, flags=2); pl.path(s, [(-20, 1120), (220, 1160), (480, 1260), (800, 1430)], 20, 200, .4, 12); pl.path(s, [(1660, 1120), (1420, 1160), (1160, 1260), (840, 1430)], 20, 200, .4, 12); base(s, (60, 1590), y=1392); s.save(folder, 1418, 1440)
def maski_truth_1(folder):
    """Jayasimha turns his horse, and one of his men tells the scribe with a finger on his lips not to write it."""
    s = Scene('maski_truth_1', 8403); sh.palmleaves(s, (470, 1150), .62, .04); s.man((300, 1330), 1.0, False, 'sit', 6, (Z2, (120, -130)), (Z2, (176, -190)), ('open', ('fist', lambda: stick(s, (486, 1068), (462, 1150), 3.4, .5, 1.6), 5)), Z2, dress='dhoti_long', skirt=.03, sash=0., jewel=False, over=cloth(s, .08), seed=8, tilt=-14, head=dict(hat=topknot(.4, 1., False), moustache='thin', age=0, nose=.4)); chalukya(s, (720, 1372), .98, True, 'stand', 8, (Z2, (-70, -480)), (Z2, (172, -850)), ('fist', 'point'), (0, 0), seed=6, tilt=4, step=.4)
    s.pale = .9; mounted(s, (1210, 1340), .84, False, 'walk', (Z2, (-70, -560)), (Z2, (190, -620)), ('fist', 'reins'), -2, who=JAYA, seed=5, look_back=True, studs=True, coat=.24, skirt=.06, sash=.5, beads=True, horse=dict(tone=.08, seed=9)); s.pale = .55; s.army(1100, 760, 1610, 14, 56, .36, flags=3); rockhills(s, 1060, ((220, 230, 200), (900, 200, 160)), .42); base(s, (60, 900, 1590)); s.save(folder, 1412, 1440)
def maski_truth_2(folder):
    """Chola soldiers stand at the river, up to the ankles in water, and go no farther."""
    s = Scene('maski_truth_2', 8404); shallows(s, -40, 1680, 1336, tone=.14); spearman(s, 300, 1384, .98, False, 5, shield=True, step=.4); trooper(s, (690, 1384), 1.0, False, 'stand', -2, (Z2, (-70, -480)), (Z2, (110, -880)), ('fist', 'open'), (0, .2), seed=7, step=.4); s.pale = .9; spearman(s, 990, 1370, .86, False, 9, shield=True, step=.3); s.pale = .85; spearman(s, 120, 1350, .74, False, 10); spearman(s, 520, 1346, .72, False, 6)
    s.pale = .7; pl.water(s, 1050, 1340, 20, 1640, .22, 70, 1.); s.pale = .5; pl.forest(s, 1046, 40, 1610, 60, seed=5); rockhills(s, 1040, ((1290, 260, 240), (980, 200, 160)), .42); s.pale = 1.; pl.sun(s, 1330, 400, 62); s.save(folder, 1422, 1440)
def maski_truth_3(folder):
    """The nephew sits on the throne of Vengi, his feet close together, and holds the arms of the seat tightly."""
    s = Scene('maski_truth_3', 8405); s.man((880, 1130), 1.02, False, 'sit', 0, (Z2, (-216, -60)), (Z2, (216, -76)), ('fist', 'fist'), Z2, seed=5, tilt=2, dress='dhoti_long', skirt=.02, pattern=(54, 1.), sash=.5, beads=True, head=dict(hat=coronet, moustache='thin', saffron=.5, face=dict(jaw=-.8, brow=-.8, chin=-.4, eye=.9, mature=-1., skin=.2))); pl.seat(s, 880, 1370, 260, 250, saffron=.35)
    s.pale = .95; araiyan(s, (390, 1372), 1.0, False, 'stand', 0, (Z2, (-70, -490)), (Z2, (110, -500)), ('fist', 'fist'), Z2, seed=6, sword=True, step=.4); s.pale = .75; s.man((1290, 1350), .84, True, 'stand', 2, (Z2, (60, -500)), (Z2, (90, -500)), ('open', 'open'), Z2, dress='dhoti_long', skirt=.02, sash=0., over=cloth(s), seed=8, head=dict(hat=topknot(.4, 1., False), moustache='down', age=1)); s.man((1490, 1340), .84, True, 'stand', 2, (Z2, (50, -540)), (Z2, (90, -500)), ('fist', 'fist'), Z2, dress='dhoti_long', skirt=.14, sash=0., seed=9, tilt=12, head=dict(hat=smallturban, moustache='down', tone=.2)); spearman(s, 130, 1330, .80, False, 7)
    s.pale = .55; stonehall(s, (240, 640, 1150, 1600), 190, 1290, 40); s.pale = 1.; pl.carpet(s, 300, 1370, 1380, 1424); s.save(folder, 1426, 1440)
def maski_truth_4(folder):
    """A cook with one pot stands before a line of hungry soldiers that goes on to the horizon."""
    s = Scene('maski_truth_4', 8406); ladle = lambda: (s.part([(462, 806, 1), (512, 800, 1), (506, 836), (486, 846), (466, 836)], .4, 2.4, (), .3, 6), stick(s, (440, 620), (482, 806), 5, .4, 2.)); s.man((270, 1372), 1.0, False, 'stand', 4, (Z2, (-80, -490)), (Z2, (170, -690)), ('fist', ('fist', ladle, 6)), Z2, dress='dhoti', skirt=.05, hem=None, jewel=False, sash=0., seed=8, tilt=-4, step=.4, head=dict(hat=smallturban, moustache='down', beard='short', age=1, tone=.03, saffron=.5, nose=.4))
    [b(s, [(x, 960), (x + 14, 900), (x - 8, 840), (x + 10, 780)], [.6, 3., .4], tone=.4, dry=.7) for x in (560, 610, 660)]; lay(s, .5); s.part([(490, 976, 1), (740, 976, 1), (726, 1004), (766, 1090), (740, 1190), (670, 1236), (560, 1236), (490, 1190), (464, 1090), (504, 1004)], .5, 3.6, [([(476, 1060), (614, 1080), (756, 1060)], [.6, 2., .6])], .34, 26); [pl.boulder(s, [(x - 44, 1386), (x - 40, 1290), (x + 30, 1260), (x + 46, 1386)], .2, 3., 3, 20) for x in (500, 730)]; pl.fire(s, (615, 1384), .62)
    P = [(980, 1366, .90), (1200, 1290, .67), (1352, 1236, .51), (1454, 1196, .39), (1524, 1166, .30), (1570, 1142, .23), (1602, 1122, .175), (1622, 1106, .13)]
    for i, (x, y, k) in enumerate(P): s.pale = max(.55, 1. - .05 * i); trooper(s, (x, y), k, True, 'stand', 4, (Z2, (100, -560)), (Z2, (150, -570)), (('open', lambda x=x, y=y, k=k: s.part([(x - 196 * k, y - 590 * k, 1), (x - 90 * k, y - 590 * k, 1), (x - 112 * k, y - 545 * k), (x - 174 * k, y - 545 * k)], .3, max(1.2, 2.4 * k), (), .3, 5 * k), 4) if k > .3 else 'open', 'open'), Z2, seed=5 + i, step=.4)
    s.pale = .5; pl.camp(s, 1050, 40, 460, 4, 60, flags=1); base(s, (60, 880, 1600), y=1390); s.save(folder, 1416, 1440)


# ================================================================ Rajendra 2: A Jar of Water
def ganges_story_1(folder):
    """Rajendra Chola holds out an empty jar to his general, as if it were nothing."""
    s = Scene('ganges_story_1', 8501); jar(s, 806, 786, 62, .10); rajendra(s, (520, 1372), 1.04, False, 'stand', 0, (Z2, (-80, -490)), (Z2, (236, -556)), ('fist', 'open'), (0, 0), seed=4, step=.4, over=cloth(s)); araiyan(s, (1130, 1372), 1.02, True, 'stand', 4, (Z2, (90, -520)), (Z2, (196, -540)), ('open', 'open'), Z2, seed=6, tilt=14, step=.5, sword=True)
    s.pale = .65; pl.wall(s, (1230, 1250), (1700, 1250), 330, 250, mw=0.1, tone=.16, seed=3) if 0 else s.part([(1250, 1250, 1), (1250, 1010, 1), (1340, 1010, 1), (1340, 930, 1), (1460, 930, 1), (1460, 1040, 1), (1600, 1040, 1), (1660, 1250, 1)], .16, 3., [([(1250, y), (1450, y + 2), (1650, y)], [.6, 1.4, .5]) for y in (1060, 1110, 1160, 1210)] + [([(x, y), (x, y + 48)], 1.3) for y in (1062, 1112, 1162) for x in range(1290 + (y % 100), 1640, 90)], .24, 20); [stick(s, (x, 760), (x, 1250), 6, .4) for x in (1240, 1420, 1590)]; stick(s, (1220, 900), (1620, 896), 6, .4); trooper(s, (1500, 896), .26, True, 'stand', 10, (Z2, (100, -500)), (Z2, (160, -480)), ('fist', 'fist'), Z2, seed=5); trooper(s, (1300, 1012), .26, False, 'stand', 14, (Z2, (90, -480)), (Z2, (160, -470)), ('fist', 'fist'), Z2, seed=7)
    s.pale = .6; stonehall(s, (110, 320), 560, 1250, 30); trooper(s, (240, 1260), .40, False, 'stand', 12, (Z2, (110, -480)), (Z2, (170, -480)), ('fist', 'fist'), Z2, seed=9); pl.basket(s, 330, 1262, 50, 50); base(s, (60, 860, 1590)); s.save(folder, 1412, 1440)
def ganges_story_2(folder):
    """Araiyan Rajarajan looks from a hill over forest, river, forest, river; Rajendra Chola sits down by the Godavari to wait."""
    s = Scene('ganges_story_2', 8502); araiyan(s, (310, 1130), .88, False, 'stand', 0, (Z2, (-70, -490)), (Z2, (124, -884)), ('fist', 'open'), (0, .2), seed=6, sword=True, step=.5); kd.crag(s, -80, 640, 1080, 1470, .2, 3); rajendra(s, (1130, 1350), .98, False, 'sit', -2, (Z2, (-150, -74)), (Z2, (172, -74)), ('open', 'open'), (0, .5), seed=4, tilt=-8, over=cloth(s)); s.pale = .8; spearman(s, 800, 1330, .60, False, 7)
    s.pale = .75; pl.water(s, 1190, 1400, 1240, 1640, .24, 40, 1.); pl.water(s, 1160, 1230, 640, 1640, .22, 30, 1.); s.pale = .65; pl.forest(s, 1160, 560, 1640, 96, seed=5); s.pale = .58; pl.water(s, 1010, 1060, 420, 1640, .2, 26, 1.); s.pale = .52; pl.forest(s, 1010, 440, 1640, 64, seed=7); s.pale = .46; pl.water(s, 912, 940, 440, 1640, .2, 18, 1.); pl.forest(s, 910, 460, 1640, 40, seed=9); s.pale = 1.; far(s, (860, 850, 860, 840, 850, 830, 840.)); pl.sun(s, 1290, 420, 60); s.save(folder, 1420, 1440)
def ganges_story_3(folder):
    """The carrier wades through a river with the empty jar held high, and soldiers walk close round him."""
    s = Scene('ganges_story_3', 8503); shallows(s, -40, 1680, 1150, tone=.12, n=44); jar(s, 832, 470, 84, .06, .45); s.man((820, 1500), 1.02, False, 'stand', 2, (Z2, (-66, -1000)), (Z2, (86, -1000)), ('open', 'open'), (0, 0), dress='dhoti', skirt=.05, hem=None, jewel=False, sash=0., seed=8, head=dict(hat=topknot(.35, 1., False), moustache=None, face=dict(jaw=-.6, mature=-1., skin=.7)), tilt=-4); spearman(s, 470, 1500, 1.0, False, 5, shield=True, tilt=-4); spearman(s, 1170, 1500, 1.0, False, 9, shield=True); s.pale = .85; spearman(s, 230, 1440, .86, False, 7); spearman(s, 1420, 1440, .86, False, 10)
    s.pale = .65; pl.water(s, 990, 1160, 20, 1640, .22, 50, 1.); s.pale = .6; pl.forest(s, 990, 20, 1640, 150, seed=5); s.pale = .7; pl.teak(s, 80, 1010, 560); pl.teak(s, 1580, 1010, 620); s.pale = 1.; s.save(folder, 1424, 1440)
def ganges_truth_1(folder):
    """Two beaten kings carry jars of water on their heads, very straight, and nobody laughs."""
    s = Scene('ganges_truth_1', 8504); W = dict(dress='dhoti_long', skirt=.02, pattern=(54, 1.), beads=True)
    for x, k, h, sd, sf in ((1040, 1.0, dict(hat=coronet, moustache='thin', saffron=.45, tone=.0, face=dict(jaw=-.2, mature=.7, skin=.3)), 5, .5), (540, .98, dict(hat=topknot(.3, 1., False), moustache='down', face=dict(jaw=.5, mature=.4, skin=.7)), 8, 0.)):
        y = 1372; jar(s, x + 16 * k, y - 988 * k + (-14 if sd == 5 else 0), 76, .14); s.man((x, y), k, False, 'stand', 0, (Z2, (-34, -1046)), (Z2, (110, -500)), ('open', 'fist'), (0, 0), sash=sf, seed=sd, step=.7, **{**W, 'skirt': .02 if sd == 5 else .14}, head=h)
    s.pale = .8; [spearman(s, x, 1330, k, fl, sd, tilt=4) for x, k, fl, sd in ((190, .78, False, 7), (1420, .78, True, 9))]; s.pale = .6; pl.path(s, [(1640, 1000), (1500, 1060), (1300, 1180), (700, 1430)], 16, 330, .4, 14); s.army(1100, 40, 560, 12, 56, .36, flags=2); pl.coconut(s, 1560, 1080, 420, .08); base(s, (60, 1600), y=1390); s.save(folder, 1416, 1440)
def ganges_truth_2(folder):
    """A village woman counts with her eyes the soldiers who drink from her well."""
    s = Scene('ganges_truth_2', 8505); woman(s, (300, 1370), 1.0, False, 'stand', 0, (Z2, (60, -520)), (Z2, (100, -540)), ('open', 'open'), Z2, age=0, coat=.04, skirt=.0, hem='leaf', seed=6, nose=.1, head=dict(tone=.0, face=dict(mature=.3, skin=.5))); cup = lambda x, y, k: s.part([(x - 34 * k, y - 26 * k, 1), (x + 34 * k, y - 26 * k, 1), (x + 24 * k, y + 14 * k), (x - 24 * k, y + 14 * k)], .3, 2.4, (), .3, 6)
    cup(1122, 518, 1.); trooper(s, (1190, 1370), .96, True, 'stand', -4, (Z2, (-70, -490)), ((200, -712), (100, -846)), ('fist', 'open'), (0, -.1), seed=7, tilt=-14, step=.4); pl.well(s, 800, 1384, 170, .16, True); s.pale = .92; spearman(s, 1420, 1356, .88, True, 5, shield=True); s.pale = .8; trooper(s, (560, 1300), .72, False, 'stand', 12, (Z2, (100, -500)), (Z2, (262, -590)), ('fist', 'open'), Z2, seed=9); s.pale = .75; spearman(s, 1570, 1320, .74, True, 10); trooper(s, (1050, 1280), .62, True, 'stand', 2, (Z2, (70, -500)), (Z2, (110, -520)), seed=6)
    s.pale = .6; pl.hut(s, 120, 1180, 150, 220, 'thatch'); pl.field(s, 1070, 1300, 420, 1600, 900, 13, .5); pl.bamboo(s, 470, 1080, 330, 7) if 0 else pl.coconut(s, 420, 1130, 480, .1); s.pale = .5; pl.forest(s, 1066, 420, 1640, 60, seed=5); base(s, (60, 560, 1600)); s.save(folder, 1412, 1440)
def ganges_truth_3(folder):
    """Rajendra Chola kneels at the bank of the Godavari and takes the full jar out of the carrier's tired arms."""
    s = Scene('ganges_truth_3', 8506); jar(s, 790, 1000, 88, .10, .45); rajendra(s, (450, 1372), 1.06, False, 'kneel', 6, (Z2, (170, -390)), (Z2, (246, -400)), ('open', 'open'), (0, 0), seed=4, tilt=4, over=cloth(s)); s.man((1040, 1372), .98, True, 'stand', 16, (Z2, (140, -500)), (Z2, (150, -420)), ('open', 'open'), (0, 0), dress='dhoti', skirt=.1, hem=None, jewel=False, sash=0., seed=8, step=.7, tilt=20, head=dict(hat=topknot(.35, 1., False), moustache=None, face=dict(jaw=-.6, mature=-1., skin=.7))); s.pale = .92; araiyan(s, (1390, 1360), .94, True, 'stand', 2, (Z2, (-60, -490)), (Z2, (120, -500)), ('fist', 'open'), Z2, seed=6, sword=True, tilt=8, step=.4)
    s.pale = .65; sh.elephants(s, 1160, (700, 980, 1210), .22, True, .3); s.pale = .7; pl.water(s, 1030, 1290, 20, 1640, .24, 70, 1.); s.pale = .5; pl.forest(s, 1026, 20, 1640, 70, seed=5); s.pale = 1.; pl.sun(s, 330, 420, 62); far(s, (900, 890, 900, 880, 890, 870, 880.)); s.ground(1390, 40, 1600, 12, .4); grasses(s, (60, 780, 1590)); s.save(folder, 1416, 1440)


# ================================================================ Rajendra 3: The War Gate
def srivijaya_story_1(folder):
    """An old monastery keeper on the Chola coast still sweeps the yard that a king of Srivijaya once paid for, while warships go by."""
    s = Scene('srivijaya_story_1', 8601); broom = lambda: ([b(s, [(520, 1210), (540 + 9 * i, 1300), (520 + 20 * i, 1382)], [1.4, 2.6, .6], dry=.3) for i in range(8)], lay(s), stick(s, (330, 640), (524, 1220), 6, .3, 2.)); s.man((300, 1370), .98, False, 'stand', 12, (Z2, (80, -640)), (Z2, (150, -520)), (('fist', broom, 7), 'fist'), Z2, dress='dhoti_long', skirt=.05, hem=None, jewel=False, sash=0., seed=8, tilt=10, step=.5, head=dict(hat=shorthair, moustache='down', beard='full', age=2, tone=.02, nose=.3, face=dict(mature=1.)))
    [b(s, [(620 + 46 * i, 1396 - 7 * (i % 3)), (632 + 46 * i, 1388 - 7 * (i % 3)), (644 + 46 * i, 1394 - 7 * (i % 3))], [.5, 3., .5], tone=.6, dry=.2) for i in range(9)]; s.pale = .75; s.part([(560, 1290, 1), (560, 1130, 1), (1700, 1130, 1), (1700, 1290, 1)], .12, 3., [([(570, y), (1100, y + 3), (1640, y)], [.5, 1.4, .5]) for y in (1172, 1214, 1254)], .24, 16); s.part(pl.box(540, 1108, 1700, 1134), .24, 3., (), .3, 6); s.pale = .7; pl.pillar(s, 90, 420, 1330, 34, 'wada'); s.part(pl.box(-40, 360, 230, 420), .2, 3., (), .3, 10)
    s.pale = .85; cholaship(s, 1240, 1020, 520, True, .26, .5, oars=7); s.pale = .7; cholaship(s, 800, 960, 300, True, .3, 0., oars=6); s.pale = .6; cholaship(s, 1540, 930, 190, True, .3); s.pale = .65; pl.water(s, 900, 1110, 420, 1640, .22, 50, 1.); s.pale = 1.; s.ground(1392, 40, 1600, 12, .3); s.save(folder, 1416, 1440)
def deck(s, x, y, L, h, flip=False):
    """The bow of a great ship close by: planks, a rail. Gives back where one stands."""
    return pl.hull(s, x, y, L, h, .75, .1, .26, 5, 4.4, flip)
CAPTAIN = dict(hat=topknot(.5, .8, False), moustache='down', beard='short', saffron=0., face=dict(nose=.3, brow=.3, jaw=.3, thick=.5, mature=.3, skin=.8))
def captain(s, at, k, *a, head={}, **w): return s.man(at, k, *a, head={**CAPTAIN, **head}, **{**dict(dress='dhoti', skirt=.04, sash=.5, over=cloth(s, .2), sword=True), **w})
def sailor(s, at, k, *a, seed=5, head={}, **w): return trooper(s, at, k, *a, seed=seed, head={**dict(hat=smallturban, tone=(.04, .3, .14)[seed % 3]), **head}, **w)
def srivijaya_story_2(folder):
    """Rajendra Chola's captain stands in the bow of the ship and does not look proud."""
    s = Scene('srivijaya_story_2', 8602); s.pale = 1.; pl.waves(s, 1420, 30, 1610, 30, 2, 50, .7); deck(s, 640, 1400, 1500, 250); captain(s, (1060, 1230), .96, False, 'stand', 0, (Z2, (-70, -490)), (Z2, (120, -500)), ('fist', 'open'), Z2, seed=5, tilt=18, step=.4); s.pale = .9; sailor(s, (620, 1240), .84, False, 'stand', 4, (Z2, (80, -520)), (Z2, (130, -560)), ('fist', 'fist'), Z2, seed=7); s.pale = .85; sailor(s, (330, 1240), .80, False, 'sit', 2, (Z2, (-150, -74)), (Z2, (130, -100)), ('open', 'open'), Z2, seed=9)
    s.pale = .8; pl.sail(s, ((90, 170), (740, 130), (800, 920), (70, 960)), .04, 7, 3., .45, .08); stick(s, (40, 172), (800, 126), 7, .4); stick(s, (430, 40), (436, 1200), 11, .4); [b(s, [(432, 60), (1290, 1130)], 2., tone=.7, dry=.2)]; lay(s); s.pale = .65; cholaship(s, 1420, 1080, 280, False, .3, 0., oars=5); cholaship(s, 1190, 1040, 150, False, .3); s.pale = .7; pl.water(s, 960, 1350, 20, 1640, .22, 90, 1.); s.save(folder, 1428, 1440)
def srivijaya_story_3(folder):
    """Sailors pull a sail round while the captain points along a dark coast with mountains."""
    s = Scene('srivijaya_story_3', 8603); pl.waves(s, 1420, 30, 1610, 30, 2, 50, .7); deck(s, 800, 1400, 1640, 240); captain(s, (1180, 1240), .92, False, 'stand', 2, (Z2, (-70, -490)), (Z2, (290, -790)), ('fist', 'point'), (0, 0), seed=5, step=.5)
    for x, sd, kk in ((760, 7, .88), (520, 10, .86)): a = lambda x=x, kk=kk: pl.rope(s, [(x + 230 * kk, 1240 - 830 * kk), (x + 150 * kk, 1240 - 700 * kk), (x + 40 * kk, 1240 - 560 * kk), (x - 60 * kk, 1240 - 420 * kk)], 4.); sailor(s, (x, 1240), kk, False, 'stand', -14, (Z2, (40, -560)), (Z2, (150, -700)), (('fist', a, 6), 'fist'), (0, 0), seed=sd, step=1.1)
    s.pale = .8; b(s, [(960, 510), (1010, 380), (1050, 250)], [2.4, 3., 2.4], dry=.2); lay(s); pl.sail(s, ((120, 210), (1060, 120), (960, 640), (180, 800)), .04, 8, 3., .45, .10); stick(s, (70, 216), (1110, 114), 8, .4); stick(s, (330, 40), (330, 1230), 11, .4); s.pale = .8; s.ridge(np.linspace(900, s.W, 6), np.array([1010, 900, 780, 840, 700, 760.]), .34, 90, 5, 20); s.pale = .6; cholaship(s, 90, 1080, 200, False, .3); s.pale = .7; pl.water(s, 1000, 1350, 20, 1640, .22, 90, 1.); s.save(folder, 1428, 1440)
def srivijaya_truth_1(folder):
    """Chola soldiers stand with open mouths before a great gate set with jewels; King Sangrama beside it holds his head high."""
    s = Scene('srivijaya_truth_1', 8604); islander(s, (1170, 1372), .98, True, 'stand', -2, (Z2, (-60, -500)), (Z2, (90, -520)), ('fist', 'fist'), Z2, seed=5, tilt=-10, sash=.5, beads=True, skirt=.03, jewel=True, step=.3, head=dict(hat=crown(3), moustache='thin', tone=.0, saffron=.55, face=dict(mature=.3))); spearman(s, 300, 1376, .96, False, 5, shield=True, tilt=-16, head=dict(mouth=1.)); s.pale = .92; trooper(s, (110, 1356), .88, False, 'stand', -4, (Z2, (-70, -490)), (Z2, (150, -600)), ('fist', 'open'), Z2, seed=7, tilt=-20, head=dict(mouth=1.)); trooper(s, (1500, 1366), .92, True, 'stand', -4, (Z2, (-70, -490)), (Z2, (140, -620)), ('fist', 'open'), Z2, seed=9, tilt=-20, head=dict(mouth=1.)) 
    s.pale = .92; jewelgate(s, 730, 1350, 250, 960); s.pale = .6; [islandhouse(s, x, 1200, w, h) for x, w, h in ((180, 150, 380), (1290, 140, 360), (1540, 150, 420))]; s.pale = .5; pl.coconut(s, 1420, 1180, 560, .1); pl.coconut(s, 50, 1180, 500, -.08); s.pale = 1.; far(s); s.ground(1390, 40, 1600, 12, .4); s.save(folder, 1416, 1440)
def srivijaya_truth_2(folder):
    """People of the harbour sit among open chests, and a woman picks up one bowl that is still whole."""
    s = Scene('srivijaya_truth_2', 8605); bowl = lambda x, y, r: (s.part([(x - r, y - r * .5, 1), (x, y - r * .36), (x + r, y - r * .5, 1), (x + r * .6, y + r * .34), (x + r * .3, y + r * .5, 1), (x - r * .3, y + r * .5, 1), (x - r * .6, y + r * .34)], .05, 2.8, [([(x - r * .86, y - r * .1), (x, y + r * .06), (x + r * .86, y - r * .1)], [.6, 1.6, .6])], .26, 8, .5)); bowl(1006, 1070, 60)
    woman(s, (760, 1370), 1.02, False, 'kneel', 10, (Z2, (170, -290)), (Z2, (232, -300)), ('open', 'open'), (0, 0), coat=.12, skirt=.16, pattern=(40, 1.1), hem='leaf', seed=6, tilt=16, head=dict(hat=flowerhair, tone=0., saffron=0., face=dict(nose=-.6, hook=-.8, jaw=-.6, brow=-.8, lip=.6, eye=.5, thick=-.8, mature=-.4, skin=.3))); [s.part([(x, 1392, 1), (x + 16, 1368), (x + 44, 1364, 1), (x + 38, 1384), (x + 52, 1394, 1)], .05, 2., (), .2, 5) for x in (560, 610, 1090, 1150)]
    pl.chest(s, 1330, 1376, 130, 130, True); s.pale = .92; islander(s, (300, 1330), .96, False, 'sit', 8, (Z2, (-150, -74)), (Z2, (150, -100)), ('open', 'open'), (0, .3), seed=7, tilt=24, head=dict(age=1, moustache='down')); s.pale = .85; pl.chest(s, 520, 1250, 90, 90, True); islander(s, (1500, 1300), .80, True, 'sit', 4, (Z2, (-150, -74)), (Z2, (110, -110)), ('open', 'open'), (0, .3), seed=8, tilt=14)
    s.pale = .65; [islandhouse(s, x, 1150, w, h) for x, w, h in ((220, 170, 460), (700, 150, 400), (1160, 170, 470), (1560, 140, 380))]; s.pale = .5; pl.water(s, 960, 1040, 20, 1640, .2, 22, 1.); pl.coconut(s, 440, 1130, 600, .1); pl.coconut(s, 1390, 1130, 560, -.1); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); s.save(folder, 1416, 1440)
def srivijaya_truth_3(folder):
    """A Tamil merchant and a merchant of Srivijaya shake a scale even and smile a little."""
    s = Scene('srivijaya_truth_3', 8606); s.man((330, 1372), 1.02, False, 'stand', 2, (Z2, (-60, -490)), (Z2, (330, -770)), ('fist', ('fist', lambda: scale(s, (700, 576), 1.), 6)), (0, 0), dress='dhoti_long', skirt=.0, sash=.5, over=cloth(s), seed=8, step=.4, head=dict(hat='wound', moustache='up', tone=.03, saffron=0., nose=.2, face=dict(jaw=.6, skin=.8))); islander(s, (1150, 1370), .98, True, 'stand', 4, (Z2, (-70, -490)), (Z2, (176, -600)), ('fist', 'open'), (0, 0), seed=5, tilt=6, step=.4, skirt=.12, head=dict(moustache='up'))
    s.pale = .9; [pl.sack(s, x, 1376, w, h, t) for x, w, h, t in ((690, 80, 120, .06), (830, 90, 140, .16), (760, 70, 110, .1))]; pl.pot(s, 1390, 1380, 66, .3); pl.pot(s, 1520, 1380, 54, .14); s.pale = .75; islandship(s, 1330, 1150, 440, True, .3, .4); s.pale = .7; cholaship(s, 190, 1130, 400, False, .28, 0., furl=True); s.pale = .6; islandship(s, 830, 1060, 200, False, .3); s.pale = .65; pl.water(s, 1020, 1280, 20, 1640, .22, 70, 1.); s.pale = 1.; s.ground(1392, 40, 1600, 12, .4); s.save(folder, 1416, 1440)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
