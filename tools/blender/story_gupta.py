#!/usr/bin/env python3
"""Story drawings of Samrat Skandagupta (bareearth, granaries) and of King Prakashadharma and King Yashodharman of Malwa (risthal, sondani).

    OVER=1.5 python3 tools/blender/story_gupta.py <folder> <names…>

The Guptas as in story_ancient.py (short belted coat, trousers, long curls: their gold coins). Hunas: long belted coat, soft boots, short hair under a band of cloth,
moustache and short beard (the heads on the coins of Toramana and Mihirakula; the small moon of those coins is left out, a plain stud stands for it). The kings of Malwa:
cloth round the hips, broad sash, shawl, turban or a narrow band round long hair (guessed, as the wall paintings of Ajanta show men of rank). No face of these people is known; they are ours."""
import math, sys
import numpy as np
import storyplaces as pl, storyshivaji as sh, story_krishnadevaraya as kd, story_chola as ch
from storykit import sp, band, thick, unit, V3
from storyplaces import b, f, lay, stick, box
from storyshivaji import Scene, grasses, woman
from story_drawings import WHO
from story_ancient import one, held, bow, guard, earring, curls, turban, topknot, highcap, shawl, longshield, halls, leaf, onelephant
from story_prithviraj import backbow, mounted as rides
from story_sanga import lying
Z2 = (0, 0)
ring = kd.ring


# ---------------------------------------------------------------- heads
def loosehair(s, H, tone, saffron, lw, b_, f_):
    """Samrat Skandagupta without his cap: the long curls and the large earring of the coins."""
    earring(s, H, lw, (596, 936), 34); curls(False, 1.)(s, H, tone, saffron, lw, b_, f_)
def goldband(s, H, tone, saffron, lw, b_, f_):
    """Long curls under a narrow band of gold."""
    earring(s, H, lw, (596, 936), 34); curls(False, 1., True)(s, H, 0., saffron, lw, b_, f_)
def cropped(s, H, tone, saffron, lw, b_, f_): ch.shorthair(s, H, .5, 0., lw, b_, f_)
def headband(stud=False):
    """Short hair and a band of cloth round the brow, knotted behind: the heads on the Huna coins. stud: one round stone in front."""
    def draw(s, H, tone, saffron, lw, b_, f_):
        q = sp([(500, 640), (600, 560), (720, 506), (866, 490)], 40)
        if stud: s.part(ring((806, 478), 24, 8), .1, 1.6 * lw, (), .1, 5, 0, H)
        s.part([(510, 626, 1), (450, 640), (392, 700, 1), (420, 716), (462, 680), (516, 660, 1)], tone, 1.6 * lw, (), .2, 6, saffron, H); s.part([(506, 650, 1), (462, 700), (440, 780, 1), (468, 784), (490, 720), (524, 672, 1)], tone, 1.6 * lw, (), .2, 6, saffron, H)
        s.part([(*(q[0] - (0, 22)), 1), *map(tuple, q[8:-4:8] - (0, 22)), (*(q[-1] - (0, 22)), 1), (*(q[-1] + (0, 16)), 1), *map(tuple, q[-8:4:-8] + (0, 16)), (*(q[0] + (0, 18)), 1)], tone, 2. * lw, [(q[4:-4:8], [.5, 1.4, .5])], .2, 8, saffron, H); cropped(s, H, tone, saffron, lw, b_, f_)
    return draw
def lowknot(s, H, tone, saffron, lw, b_, f_):
    """A woman's grey hair, parted and tied low in a plain knot."""
    s.part([(520, 640), (450, 590), (360, 620), (326, 710), (360, 800), (440, 830), (520, 780)], .16, 2.2 * lw, [([(500, 650), (420, 660), (380, 740)], [.4, 1.6, .4]), ([(510, 730), (440, 760), (400, 780)], [.4, 1.4, .4])], .2, 14, 0, H)
    H.hairs([(556, 780), (520, 640), (560, 480), (700, 400), (850, 470)], [(600, 740), (570, 620), (600, 460), (670, 360), (720, 340)], 60, 1.6, stray=5); H.ink(); s.part([(560, 800), (500, 720), (470, 580), (500, 440), (580, 350), (700, 318), (810, 370), (864, 470), (868, 506), (800, 490), (700, 520), (630, 600), (606, 700), (590, 790)], .14, 2. * lw, (), .2, 16, 0, H)


# ---------------------------------------------------------------- people
SK = dict(nose=.5, hook=.3, brow=.4, chin=.2, jaw=-.3, lip=.2, eye=.4, thick=.3, mature=-.2, skin=.2)
TO = dict(nose=.7, hook=.6, brow=.6, chin=.3, jaw=-.2, lip=-.2, eye=-.2, thick=.8, mature=.9, skin=-.3)
MI = dict(nose=.6, hook=.5, brow=.7, chin=.5, jaw=.2, lip=-.3, eye=.0, thick=.6, mature=-.3, skin=-.3)
YA = dict(nose=.3, hook=.2, brow=.3, chin=.5, jaw=.5, lip=.3, eye=.5, thick=.4, mature=-.4, skin=.4)
HUNA = dict(dress='jama', coat=.22, skirt=.16, plain=True, boots=True, braids=False, belt=True, sash=None, jewel=False)
LORD = dict(dress='dhoti_long', skirt=.05, sash=.5, beads=True)
WHO.update(
    skanda=dict(WHO['samudragupta'], head=dict(hat=loosehair, moustache='thin', saffron=0., face=SK)), skanda_king=dict(WHO['samudragupta'], head=dict(hat=goldband, moustache='thin', saffron=.5, face=SK)),
    baladitya=dict(WHO['samudragupta'], dress='jama', boots=False, head=dict(hat=curls(), moustache='down', saffron=.5, face=dict(nose=.1, hook=.4, brow=.6, chin=.6, jaw=.8, mature=.5, skin=.3))),
    youngking=dict(WHO['samudragupta'], coat=.10, pattern=(38, .9), head=dict(hat=curls(True, .8), moustache=None, saffron=.3, tone=.1, face=dict(nose=-.3, hook=-.5, brow=-.4, chin=-.2, jaw=-.7, eye=.8, mature=-1., skin=.5))),
    huna=dict(HUNA, head=dict(hat=headband(), moustache='down', beard='short', tone=.12, face=dict(nose=.6, hook=.5, brow=.5, jaw=.4, skin=-.3))),
    toramana=dict(HUNA, coat=.10, skirt=.08, pattern=(50, .9), head=dict(hat=headband(True), moustache='down', beard='short', tone=.0, saffron=.5, face=TO)),
    mihirakula=dict(HUNA, coat=.05, skirt=.05, pattern=(40, 1.), head=dict(hat=headband(True), moustache='down', beard='short', tone=.0, saffron=.5, face=MI)),
    mihirakula_bare=dict(HUNA, coat=.05, skirt=.05, pattern=(40, 1.), belt=False, head=dict(hat=cropped, moustache='down', beard='short', face=MI)),
    prakasha=dict(LORD, over=shawl(.06), head=dict(hat=turban(.8), moustache='down', saffron=.4, tone=.04, face=dict(nose=.2, hook=.1, brow=.5, chin=.6, jaw=.9, thick=.6, mature=.5, skin=.5))),
    yasho=dict(LORD, pattern=(56, .8), over=shawl(.03), head=dict(hat=goldband, moustache='down', saffron=.5, face=YA)),
    oldking=dict(LORD, sash=0., over=shawl(.12), head=dict(hat=turban(.9), moustache='down', beard='short', age=1, tone=.02, face=dict(nose=.6, hook=.5, brow=.2, chin=.1, jaw=-.5, mature=1., skin=.3))),
    richking=dict(LORD, sash=0., skirt=.10, pattern=(40, 1.1), head=dict(hat=highcap, moustache='up', tone=.10, face=dict(nose=.0, hook=-.2, brow=.7, chin=.9, jaw=1., thick=.9, mature=.3, skin=.7))),
    malwa=dict(dress='dhoti', skirt=.06, jewel=False, head=dict(hat=turban(.0, False), moustache='down', tone=.08, face=dict(skin=.6))),
    servant=dict(dress='dhoti', skirt=.04, jewel=False, over=shawl(.10), head=dict(hat=turban(.0, False), moustache='down', age=1, tone=.03, face=dict(mature=1., jaw=-.4))),
    courtier=dict(dress='dhoti_long', skirt=.04, jewel=False, over=shawl(.08), head=dict(hat=topknot, moustache='down', face=dict(skin=.4))),
    farmer83=dict(dress='kilt', coat=.03, skirt=.03, plain=True, braids=False, jewel=False, sash=None, hem=None, head=dict(hat='wound', moustache='down', tone=.0, face=dict(skin=.7))))


# ---------------------------------------------------------------- things
def mud(s, pts):
    """Earth on a coat: a few dry dabs. Call it before the man."""
    for x, y in pts: s.P.b([(x - 9, y - 3), (x + 2, y + 3), (x + 11, y - 1)], [2., 5.5, 1.6], tone=.45 * s.pale, dry=.85, n=10)
    s.P.ink()
def granary(s, x, y, w, h, tone=.12, mouth=True):
    """A round grain store of clay on a ring of stones, with a cap of straw. (x, y): the middle of its foot, w: half width."""
    pl.thatch(s, x, y - h * .70, w * .96, h * .32, tone=.14)
    if mouth: s.part(box(x - w * .17, y - h * .56, x + w * .17, y - h * .40), .7, 2.2, (), 0, 0); s.part(box(x - w * .23, y - h * .58, x + w * .23, y - h * .38), tone * .5, 2.2, (), .2, 4)
    F = [([(x - w * a, y - h * v), (x, y - h * v + h * .025), (x + w * a, y - h * v)], [.5, 1.6, .5]) for v, a in ((.60, .86), (.34, .96), (.20, .93))] + [([(x - w * .5, y - h * .5), (x - w * .46, y - h * .3), (x - w * .5, y - h * .14)], [.3, 1.4, .3])]
    s.part([(x - w * .80, y - h * .72, 1), (x + w * .80, y - h * .72, 1), (x + w * .97, y - h * .42), (x + w * .88, y - h * .07, 1), (x - w * .88, y - h * .07, 1), (x - w * .97, y - h * .42)], tone, 3., F, .3, w * .34)
    s.part([(x - w * .98, y - h * .07, 1), (x + w * .98, y - h * .07, 1), (x + w * 1.02, y, 1), (x - w * 1.02, y, 1)], tone * 2.2, 2.6, [([(x - w * .9 + w * .3 * i, y - h * .06), (x - w * .9 + w * .3 * i + 4, y - 2)], 1.2) for i in range(1, 6)], .3, 8)
def blanket(s, x, y, w, h, tone=.08):
    """A folded blanket that lies over two forearms. (x, y): the middle of its upper edge."""
    s.part([(x - w, y, 1), (x, y - h * .10), (x + w, y, 1), (x + w * 1.04, y + h * .74), (x + w * .96, y + h, 1), (x, y + h * .92), (x - w * .96, y + h, 1), (x - w * 1.04, y + h * .7)], tone, 2.8, [([(x - w * .96, y + h * (.26 + .24 * i)), (x, y + h * (.20 + .24 * i)), (x + w * .96, y + h * (.26 + .24 * i))], [.5, 1.8, .5]) for i in range(3)], .28, w * .3, deco=lambda: band(s.P, [(x - w * .9, y + h * .86), (x, y + h * .80), (x + w * .9, y + h * .86)], 7, 15, m='leaf', lw=1.))
def kinglist(s, x, y0, y1, w, empty=5, n=10):
    """A long strip that hangs from a hand: a stroke for every king, and one place where there is none. No letters."""
    g = s.g; d = (y1 - y0) / (n + 1); F = [([(x - w * .72, y0 + d * (i + 1) + g.normal()), (x - w * .1, y0 + d * (i + 1) - 3), (x + w * g.uniform(.3, .72), y0 + d * (i + 1) + g.normal())], [.6, 2.2, .5]) for i in range(n) if i != empty]
    s.part([(x - w, y0, 1), (x + w, y0 + 4, 1), (x + w * 1.03, (y0 + y1) / 2), (x + w * .98, y1, 1), (x, y1 + 8), (x - w * 1.0, y1 - 4, 1), (x - w * 1.04, (y0 + y1) / 2)], .02, 2.6, F, .14, w * .4); stick(s, (x - w * 1.12, y0), (x + w * 1.12, y0 + 4), 7, .4, 2.)
def bundles(s, ys=(500, 700, 900, 1100), x0=30, x1=1610, tone=.2):
    """Shelves of a room of records: flat bundles of leaves between boards, tied with cord."""
    g = np.random.RandomState(7)
    for y in ys:
        x = x0 + g.uniform(10, 60)
        while x < x1 - 150:
            w = g.uniform(110, 170); n = g.randint(1, 4)
            for i in range(n): a = y - 6 - 30 * (i + 1); s.part(box(x + 4 * i, a, x + w - 5 * i, a + 28), tone * g.uniform(.5, 1.4), 2., [([(x + w * v, a + 2), (x + w * v + 2, a + 26)], 1.3) for v in (.3, .7)], .26, 8)
            x += w + g.uniform(16, 70)
        s.part(box(x0, y - 6, x1, y + 12), tone * 1.6, 2.6, (), .3, 6)
def frontlet(s, on, k, saffron=.6):
    """Gold on the forehead of a war elephant: a plate with a row of bosses, a tassel at the brow. on: the points of the elephant."""
    P = lambda *q: [(*on(p[:2]), *p[2:]) for p in q]
    s.part(P((1151, 176, 1), (1185, 158), (1215, 186, 1), (1246, 300), (1243, 366, 1), (1218, 326), (1185, 250)), 0, 2.2 * k ** .5, [(P((1170, 192), (1202, 220), (1232, 308)), [.5, 1.3, .4])], .2, 6 * k, saffron)
def column(s, x, y0, y1, w, tone=.12):
    """A tall round pillar of one stone that grows thinner upwards; a bell and a plain square block above. Nothing stands on it."""
    h = y1 - y0; s.part(box(x - w * 1.1, y0, x + w * 1.1, y0 + h * .028), tone * 1.4, 2.4, (), .26, 6); s.part([(x - w * .62, y0 + h * .028, 1), (x + w * .62, y0 + h * .028, 1), (x + w * .98, y0 + h * .066), (x + w * .8, y0 + h * .10, 1), (x - w * .8, y0 + h * .10, 1), (x - w * .98, y0 + h * .066)], tone, 2.4, [([(x + w * u * .6, y0 + h * .034), (x + w * u * .9, y0 + h * .094)], [.4, 1.2, .4]) for u in (-.6, -.2, .2, .6)], .26, 8)
    s.part([(x - w * .66, y0 + h * .10, 1), (x + w * .66, y0 + h * .10, 1), (x + w, y1, 1), (x - w, y1, 1)], tone, 2.8, [([(x - w * .3, y0 + h * .14), (x - w * .46, y1 - h * .05)], [.3, 1.4, .3]), ([(x + w * .34, y0 + h * .2), (x + w * .5, y1 - h * .1)], [.3, 1.2, .3])], .3, w * .6)
def peaks(s, y, spec, tone=.05, seed=4):
    """High mountains under snow: sharp crests, bare paper above, a few strokes of rock where the snow has slid off."""
    g = np.random.RandomState(seed)
    for x, w, h in spec:
        T = [(x - w, y, 1), (x - w * .62, y - h * .40), (x - w * .40, y - h * .58, 1), (x - w * .22, y - h * .80), (x - w * .06, y - h * .93, 1), (x, y - h, 1), (x + w * .12, y - h * .84, 1), (x + w * .30, y - h * .70), (x + w * .46, y - h * .46, 1), (x + w * .74, y - h * .26), (x + w, y, 1)]
        F = [([(x + w * u, y - h * v), (x + w * (u + .05), y - h * (v - .10)), (x + w * (u + .03), y - h * (v - .22))], np.array([.4, 2.2, .4]) * g.uniform(.7, 1.3)) for u, v in ((.04, .86), (.14, .66), (.30, .50), (-.20, .56), (-.44, .34), (.52, .28), (-.04, .44), (.20, .34))]
        s.part(T, tone, 2.8, F, .2, w * .3, dry=.6)
def fir(s, x, y, h, tone=.7):
    """A dark tree of the mountains, with snow between its boughs."""
    stick(s, (x, y), (x, y - h), max(1.4, h * .008), .5, 1.2)
    for i in range(11): v = .08 + .08 * i; l = h * .05 + h * .30 * v; [b(s, [(x, y - h * (1.02 - v)), (x + d * l * .5, y - h * (1.0 - v) + l * .18), (x + d * l, y - h * (1.0 - v) + l * .44)], [1.4, max(2.4, h * .034), .8], tone=tone, dry=.5) for d in (-1, 1)]
    lay(s)
def driver(s, on, k, flip=False, seed=5, m=.5):
    """The man on the neck of an elephant. on: its points."""
    q = on((842, 206)); one(s, 'malwa', (float(q[0]), float(q[1]) - 4), m * k / .9, flip, ((100, -190), (170, -196)), None, ('fist', None), (0., 0.), pose='sit', lean=8, seed=seed, own=True)
def base(s, g=(60, 1590), hills=True, y=1386, ys=(960, 950, 960, 940, 950, 930, 940.)):
    s.pale = 1.; hills and kd.far(s, ys); s.ground(y, 40, 1600, 12, .4); grasses(s, g)
def W(at, k, flip, x, y): return at[0] + (-1 if flip else 1) * x * k, at[1] + y * k


# ================================================================ Samrat Skandagupta 1: A Night on the Bare Earth
def bareearth_story_1(folder):
    """Prince Skandagupta stands on a dark field without his cap and looks at the lights of a feast on the other side."""
    s = Scene('bareearth_story_1', 9101); at, k = (440, 1376), 1.04; mud(s, [W(at, k, False, *p) for p in ((-30, -660), (44, -590), (-50, -420), (30, -330))])
    one(s, 'skanda', at, k, False, (Z2, (-84, -480)), (Z2, (150, -470)), ('open', held(s, at, k, False, ((110, -600), (150, -470)), 780, lean=.08)), (.1, -.2), step=.4, tilt=4, seed=9111)
    longshield(s, (880, 1396), 470, 170, 1., .3, 1.42); stick(s, (1130, 1394), (1166, 1270), 3, .5, 1.4); [b(s, [(1166 + d * 2, 1276), (1166 + d * 14, 1262)], [1.4, .5], dry=.2) for d in (-1, 1)]; lay(s)
    s.pale = .66; pl.camp(s, 1090, 690, 1610, 12, 112, seed=3, smoke=3, flags=3); g = np.random.RandomState(5); s.pale = 1.
    for _ in range(30): p = (g.uniform(710, 1590), g.uniform(1010, 1086)); s.part(ring(p, g.uniform(5., 8.5), 6), 0, 1., (), 0, 0, .9, lines=False)
    s.glow(1150, 1040, 420, .4); s.ground(1392, 40, 1600, 12, .4); grasses(s, (80, 700, 1560)); s.night(.42, 1060, (300, 230, 40), 30, ((1190, 1000, 300),)); s.save(folder, 1410, 1440)
def bareearth_story_2(folder):
    """Three soldiers share one small fire; the youngest holds a broken strap where his shield used to be."""
    s = Scene('bareearth_story_2', 9102); pl.fire(s, (800, 1388), .72)
    one(s, 'gupta', (420, 1350), 1.02, False, (Z2, (150, -330)), (Z2, (236, -310)), ('open', 'open'), (.1, .3), pose='kneel', lean=14, tilt=10, seed=9121, head=dict(beard='short', age=1))
    at, k = (1180, 1350), .98; c = W(at, k, True, 216, -404); strap = lambda: (s.part([(c[0] - 8, c[1] - 6, 1), (c[0] + 8, c[1] - 6, 1), (c[0] + 12, c[1] + 110), (c[0] + 2, c[1] + 132, 1), (c[0] - 10, c[1] + 112)], .5, 2., [([(c[0], c[1] + 10), (c[0] + 2, c[1] + 100)], [.4, 1.2, .4])], .2, 4), s.part([(c[0] - 22, c[1] - 4, 1), (c[0] - 10, c[1] - 6, 1), (c[0] - 12, c[1] + 58, 1), (c[0] - 26, c[1] + 46, 1)], .5, 2., (), .2, 4))
    one(s, 'gupta', at, k, True, (Z2, (20, -300)), (Z2, (190, -420)), ('open', ('fist', strap, 6)), (.1, .1), pose='kneel', lean=6, tilt=24, seed=9122, head=dict(moustache=None, face=dict(mature=-1., jaw=-.6, eye=.7)))
    s.pale = .94; guard(s, 'gupta', (1480, 1366), .96, True, 'bow', 9123, tilt=14, own=True); s.pale = .6; [pl.fire(s, p, kk) for p, kk in (((230, 1092), .24), ((1330, 1060), .17), ((960, 1034), .12), ((560, 1044), .10))]; s.pale = 1.; s.glow(800, 1260, 280, .36)
    s.ground(1394, 40, 1600, 12, .4); grasses(s, (90, 1590)); s.night(.44, 1020, None, 34, ((800, 1180, 330), (230, 1070, 90), (1330, 1044, 70))); s.save(folder, 1410, 1440)
def bareearth_story_3(folder):
    """Prince Skandagupta lies down on the ground and sends the servant with the blanket on to a shivering boy."""
    s = Scene('bareearth_story_3', 9103); lying(s, 'skanda', (740, 1398), 1.04, 9131); s.pale = .95; at, k = (1140, 1370), .9; c = W(at, k, False, 186, -560); blanket(s, c[0], c[1] - 16, 92, 150)
    one(s, 'servant', at, k, False, (Z2, (130, -520)), (Z2, (196, -540)), ('open', 'open'), (.1, .1), step=.7, lean=5, tilt=6, seed=9132)
    s.pale = .9; one(s, 'gupta', (1430, 1340), .8, True, (Z2, (70, -380)), (Z2, (-30, -400)), ('fist', 'fist'), (.1, .1), pose='kneel', lean=12, tilt=22, seed=9133, head=dict(moustache=None, face=dict(mature=-1., jaw=-.7, eye=.8)))
    s.pale = .6; pl.fire(s, (300, 1070), .16); s.pale = 1.; s.ground(1396, 40, 1600, 12, .4); grasses(s, (60, 1250, 1590)); s.night(.44, 1080, None, 90, ((300, 1060, 80),)); s.save(folder, 1412, 1440)
def bareearth_truth_1(folder):
    """Prince Skandagupta gets up in the grey morning with earth on his cheek, and the men around him get up too."""
    s = Scene('bareearth_truth_1', 9104); at, k = (600, 1376), 1.06; mud(s, [W(at, k, False, *p) for p in ((-40, -400), (36, -330), (-20, -150))])
    one(s, 'skanda', at, k, False, (Z2, (20, -300)), (Z2, (196, -520)), ('open', held(s, at, k, False, ((150, -560), (196, -520)), 900, lean=.03)), (.1, -.2), pose='kneel', lean=6, tilt=-4, seed=9141)
    s.pale = .95; guard(s, 'gupta', (1210, 1372), .98, True, 'shield', 9142, own=True); s.pale = .88; one(s, 'gupta', (150, 1330), .80, False, (Z2, (20, -300)), (Z2, (150, -260)), ('open', 'open'), (.1, .1), pose='kneel', lean=16, tilt=8, seed=9143)
    s.pale = .8; one(s, 'gupta', (1500, 1300), .70, True, (Z2, (20, -300)), (Z2, (150, -260)), ('open', 'open'), (.1, .1), pose='kneel', lean=10, seed=9144, head=dict(moustache='thin'))
    s.pale = .6; [guard(s, 'gupta', (x, 1150), .34, x > 800, 'none', 9146 + i) for i, x in enumerate((400, 900, 1010, 1380))]; base(s, (70, 1590), ys=(1060, 1058, 1060, 1056, 1060, 1058, 1060.)); s.sky(520, .16, 9); s.save(folder, 1410, 1440)
def bareearth_truth_2(folder):
    """His mother takes his face in both hands; she laughs and cries."""
    s = Scene('bareearth_truth_2', 9105)
    woman(s, (770, 1376), 1.0, True, 'stand', 8, (Z2, (212, -654)), (Z2, (160, -646)), ('open', 'open'), (-.5, -.5), hat=lowknot, age=1, coat=.03, skirt=.02, hem=None, jewel=False, seed=9152, tilt=10, head=dict(mouth=3., face=dict(mature=.9, eye=.5, jaw=-.4)))
    one(s, 'skanda', (520, 1376), 1.05, False, (Z2, (20, -300)), (Z2, (150, -260)), ('open', 'open'), (.1, .1), pose='kneel', lean=4, tilt=-14, seed=9151, head=dict(mouth=2.))
    s.pale = .7; pl.curtain(s, 1236, 1470, 520, 1350, 1, .12, (50, 1.), .62, .5); s.part(box(1170, 470, 1530, 520), .2, 3., (), .26, 10); [s.part(box(x, 520, x + 40, 1380), .2, 3., (), .26, 10) for x in (1186, 1474)]; s.pale = 1.; pl.boards(s, 1390, n=3); s.save(folder, 1420, 1440)
def bareearth_truth_3(folder):
    """A scribe holds a list of kings and looks away while an old man lays a finger on an empty place in it."""
    s = Scene('bareearth_truth_3', 9106); at, k = (500, 1376), 1.0; c = W(at, k, False, 196, -770); KL = lambda: kinglist(s, c[0] + 10, c[1] + 10, c[1] + 600, 84, empty=2)
    one(s, 'courtier', at, k, False, (Z2, (82, -745)), (Z2, (268, -750)), ('fist', 'fist'), (.1, .1), look_back=True, tilt=6, seed=9161)
    one(s, 'courtier', (980, 1376), .98, True, (Z2, (-70, -480)), (Z2, (205, -604)), ('fist', 'point'), (.1, .0), lean=8, tilt=10, seed=9162, over=shawl(.14), head=dict(hat=turban(.7), age=1, beard='short', face=dict(mature=1., nose=.5))); KL()
    s.pale = .8; pl.lamp(s, 1400, 1380, 560); s.pale = .5; bundles(s); s.part(box(-60, 330, 1700, 1340), .2, 2.6, (), .1, 30); s.pale = 1.; s.glow(1420, 800, 300, .38); pl.boards(s, 1390, n=3); s.save(folder, 1420, 1440)


# ================================================================ Samrat Skandagupta 2: The Grain of the Empire
def granaries_story_1(folder):
    """A Huna rider turns in the saddle and shoots backwards at full gallop."""
    s = Scene('granaries_story_1', 9201); backbow(s, (800, 1376), 1.0, False, 'huna', legs='gallop', tone=.22, hseed=6, seed=9211)
    s.pale = .8; rides(s, 'huna', (1400, 1240), .46, False, legs='gallop', tone=.3, hseed=8, seed=9212); s.pale = .72; rides(s, 'huna', (1220, 1180), .36, False, legs='gallop', tone=.12, hseed=9, seed=9213)
    s.pale = .62; [guard(s, 'gupta', (x, y), .30, False, 'shield', 9214 + i, own=True) for i, (x, y) in enumerate(((60, 1150), (130, 1140), (205, 1152), (285, 1142), (360, 1150)))]
    s.pale = 1.; [pl.puffs_(s, (x, 1372), h, w, i, .14) for i, (x, h, w) in enumerate(((250, 300, 330), (470, 190, 260), (1160, 110, 180)))]; s.dust(1060, 1410, .16); base(s, (60, 1590)); s.save(folder, 1412, 1440)
def granaries_story_2(folder):
    """Riders tie sacks behind their saddles before a round storehouse, and one already holds a burning branch."""
    s = Scene('granaries_story_2', 9202); hat, hk = (580, 1380), .96; P = sh.saddle(s, hat, hk); c = P(318, 372)
    one(s, 'huna', (230, 1384), .96, False, (Z2, (180, -640)), (Z2, (236, -690)), ('open', 'open'), (.2, .2), lean=6, seed=9221); pl.sack(s, c[0] + 10, c[1] + 44, 120, 170, .10); pl.sack(s, c[0] - 70, c[1] + 70, 80, 120, .16, -.2); s.horse(hat, hk, False, legs='stand', tone=.22, seed=6)
    at, k = (1390, 1380), 1.0; t = W(at, k, True, 170, -810); one(s, 'huna', at, k, True, (Z2, (-80, -480)), (Z2, (150, -800)), ('fist', ('fist', lambda: pl.torch(s, t[0], t[1], 150, 1.5, -.14), 5)), (.1, .1), seed=9222, step=.5, head=dict(beard=None, tone=.2))
    s.pale = .85; granary(s, 930, 1340, 240, 800); s.pale = .7; granary(s, 1260, 1230, 150, 500, mouth=False); s.pale = .62; granary(s, 560, 1180, 110, 370); granary(s, 1560, 1190, 120, 400, mouth=False); s.pale = .6; rides(s, 'huna', (250, 1160), .34, False, legs='walk', tone=.3, hseed=7, seed=9223)
    base(s, (60, 1150, 1590)); s.save(folder, 1412, 1440)
def granaries_story_3(folder):
    """Samrat Skandagupta stands in the door of a storehouse, grain running through his fingers, and his archers take their places."""
    s = Scene('granaries_story_3', 9203); at, k = (380, 1376), 1.02; h = W(at, k, False, 236, -596); g = np.random.RandomState(3)
    for i in range(28): y = h[1] + 22 + i * 21 + g.uniform(-6, 6); x = h[0] + g.normal() * (5 + i * .5); s.part(ring((x, y), g.uniform(3.4, 5.), 5), 0, 1., (), 0, 0, .9, lines=False)
    one(s, 'skanda_king', at, k, False, (Z2, (-84, -480)), (Z2, (200, -590)), ('fist', 'open'), (.1, .5), step=.4, tilt=10, seed=9231); pl.basket(s, h[0], 1384, 80, 70); s.part([(h[0] - 70, 1318, 1), (h[0] - 20, 1290), (h[0] + 30, 1296), (h[0] + 70, 1318, 1)], 0, 1.6, (), .1, 6, .7)
    guard(s, 'gupta', (900, 1376), 1.0, False, 'bow', 9232, own=True); s.pale = .92; guard(s, 'gupta', (1150, 1340), .88, False, 'bow', 9233, own=True, head=dict(moustache='thin')); s.pale = .84; guard(s, 'gupta', (1350, 1306), .78, False, 'bow', 9234, own=True); s.pale = .76; guard(s, 'gupta', (1510, 1276), .68, False, 'bow', 9235, own=True)
    s.pale = .9; s.part(box(190, 560, 520, 1380), .62, 3.2, (), .2, 30); pl.thatch(s, 300, 400, 420, 250); s.part(box(-40, 400, 640, 1380), .12, 3.2, [([(-20, 700 + 170 * i), (300, 706 + 170 * i), (620, 700 + 170 * i)], [.4, 1.4, .4]) for i in range(4)], .26, 30)
    s.pale = 1.; s.dust(960, 1090, .22); base(s, (700, 1590), ys=(1000, 990, 1000, 985, 990, 980, 985.)); s.save(folder, 1412, 1440)
def granaries_truth_1(folder):
    """Samrat Skandagupta's foot soldiers stand shoulder to shoulder, and the first horses of the Hunas shy before their long shields."""
    s = Scene('granaries_truth_1', 9204); [guard(s, 'gupta', (x, y), .96, False, 'shield', 9241 + i, own=True, head=dict(moustache=('down', 'thin', 'down', 'up')[i])) for i, (x, y) in enumerate(((700, 1380), (500, 1372), (300, 1378), (110, 1370)))]
    rides(s, 'huna', (1260, 1380), .98, True, (Z2, (-60, -600)), (Z2, (150, -640)), ('fist', 'reins'), (.0, .2), legs='stand', tone=.2, hseed=6, lean=-10, seed=9245); s.pale = .85; rides(s, 'huna', (1560, 1320), .72, True, legs='stand', tone=.32, hseed=8, lean=-8, seed=9246)
    s.pale = .6; onelephant(s, (420, 1130), .40, 'skanda_king', seed=9247, legs='stand'); [guard(s, 'gupta', (x, 1150), .30, False, 'bow', 9248 + i, own=True) for i, x in enumerate((40, 760, 840))]; s.pale = .55; s.army(1100, 1050, 1600, 8, 60, .36, flags=1, flip=True)
    s.pale = 1.; [pl.puffs_(s, (x, 1376), h, w, i, .13) for i, (x, h, w) in enumerate(((1040, 150, 220), (1500, 240, 300)))]; s.dust(1070, 1410, .15); base(s, (60, 1590)); s.save(folder, 1412, 1440)
def granaries_truth_2(folder):
    """An old goldsmith weighs a new coin in his hand and lifts his eyebrows."""
    s = Scene('granaries_truth_2', 9205); at, k = (560, 1300), 1.16; c = W(at, k, False, 236, -352); s.part([(c[0] + 26 * math.cos(a), c[1] + 9 * math.sin(a)) for a in np.linspace(0, 6.28, 13)[:-1]], 0, 2., (), .1, 4, .8)
    one(s, 'courtier', at, k, False, (Z2, (-150, -74)), (Z2, (196, -330)), ('fist', 'open'), (.0, 1.3), pose='sit', lean=4, tilt=14, seed=9251, over=None, head=dict(hat=turban(.5, False), moustache='down', beard='short', age=1, tone=.02, face=dict(brow=1., thick=1., eye=.9, mature=1., nose=.4)))
    ch.scale(s, (1130, 930), .62); stick(s, (1130, 930), (1130, 1296), 7, .4, 2.); s.part(box(1090, 1280, 1170, 1300), .4, 2.4, (), .3, 6); s.part(box(930, 1300, 1330, 1322), .3, 2.8, (), .3, 6); [s.part(box(x, 1322, x + 26, 1388), .36, 2.4, (), .3, 5) for x in (960, 1280)]
    s.pale = .9; pl.lamp(s, 1480, 1388, 600); s.pale = .6; x, y, w, h = 300, 900, 150, 470; [s.part(box(x + d * w - (w if d > 0 else 0), y - h, x + d * w + (w if d < 0 else 0), y), .3, 2.6, [([(x + d * w * v, y - h + 8), (x + d * w * v, y - 8)], [.5, 1.4, .5]) for v in (.25, .5, .75)], .26, 14) for d in (-1, 1)]; s.part(box(x - w - 26, y - h - 26, x + w + 26, y + 26), .14, 3., (), .26, 12)
    s.pale = 1.; s.glow(1500, 760, 300, .36); pl.boards(s, 1396, n=3); s.save(folder, 1424, 1440)
def granaries_truth_3(folder):
    """The governor's son holds one end of a cord and a worker the other, across the gap in a great dam."""
    s = Scene('granaries_truth_3', 9206); a, c = (470, 884), (1180, 890); k = .46; p, q = W(a, k, False, 200, -566), W(c, k, True, 200, -566); b(s, [p, ((p[0] + q[0]) / 2, p[1] + 46), q], [1.8, 2.2, 1.8], dry=.15); lay(s)
    s.pale = .9; one(s, 'courtier', a, k, False, (Z2, (-80, -480)), (Z2, (170, -560)), ('fist', 'fist'), (.1, .1), seed=9261, head=dict(moustache='thin', face=dict(mature=-.6))); one(s, 'malwa', c, k, True, (Z2, (-80, -480)), (Z2, (170, -560)), ('fist', 'fist'), (.1, .1), seed=9262); s.pale = 1.
    at, kk = (150, 1384), .92; e = W(at, kk * .93, False, 30, -1010); pl.basket(s, e[0], e[1] + 44, 74, 58); woman(s, at, kk, False, 'stand', 2, (Z2, (-60, -500)), (Z2, (96, -990)), ('open', 'open'), (.1, .1), coat=.26, skirt=.12, seed=9263, step=.6)
    at, kk = (1500, 1384), .94; e = W(at, kk, True, 196, -470); pl.basket(s, e[0], e[1] + 70, 78, 64); one(s, 'malwa', at, kk, True, (Z2, (96, -480)), (Z2, (190, -480)), ('fist', 'fist'), (.1, .1), lean=10, step=.8, seed=9264, head=dict(moustache='thin'))
    s.pale = .9
    for d, x0, x1, xb in ((1, -60, 590, 760), (-1, 1700, 1060, 900)): s.part([(x0, 884 + 6 * d, 1), ((x0 + x1) / 2, 874), (x1, 890, 1), (x1 + d * 40, 1000), (xb - d * 30, 1300), (xb, 1452, 1), (x0, 1452, 1)], .09, 3.2, [([(x, 900 + j * 150), (x + d * 20, 980 + j * 150), (x + d * 26, 1040 + j * 150)], [.4, 2., .4]) for j in range(3) for x in np.linspace(x0 + d * 60, x1 - d * 90, 5) + 40 * j], .2, 60, dry=.7)
    s.pale = .7; pl.water(s, 800, 1452, 560, 1090, .22, 30, 1.); s.pale = .5; kd.rockhills(s, 880, ((300, 150, 380), (1300, 190, 460)), .42); s.pale = 1.; pl.sun(s, 820, 360, 54); s.save(folder, 1424, 1440)


# ================================================================ King Prakashadharma: The Elephants of Toramana
def risthal_story_1(folder):
    """King Prakashadharma sits before his small house and gets up slowly as a messenger tells him who is coming."""
    s = Scene('risthal_story_1', 9301); at, k = (660, 1376), 1.06; X = at[0] + 190 * k
    one(s, 'prakasha', at, k, False, (Z2, (20, -300)), (Z2, (190, -520)), ('open', ('fist', lambda: s.spear((X, at[1] - 1120 * k), (X + 2, at[1] + 4), 4., 96), 5)), (.1, .0), pose='kneel', lean=4, tilt=-4, seed=9311)
    one(s, 'malwa', (1260, 1376), .98, True, (Z2, (-210, -640)), (Z2, (110, -520)), ('point', 'open'), (.0, .1), lean=10, step=.9, tilt=6, seed=9312, head=dict(moustache=None, face=dict(mature=-1.)))
    s.pale = .85; pl.hut(s, 300, 1340, 290, 600, 'thatch'); s.pale = .6; pl.mango(s, 1500, 1180, 330); s.pale = .55; s.hill([(900, 1010), (1040, 950), (1200, 930), (1380, 960), (1640, 1010)], .08, 2.6, 16, 6, 3); base(s, (60, 960, 1590)); s.save(folder, 1412, 1440)
def risthal_story_2(folder):
    """Toramana rides past his war elephants, whose foreheads shine, and is pleased."""
    s = Scene('risthal_story_2', 9302); rides(s, 'toramana', (360, 1388), .84, False, (Z2, (-40, -600)), (Z2, (150, -640)), ('open', 'reins'), (.2, .2), legs='walk', tone=.14, hseed=6, seed=9321, head=dict(mouth=2.))
    for at, k, sd, p in (((780, 1340), .80, 5, .94), ((440, 1250), .60, 7, .8), ((1110, 1220), .50, 9, .72)): s.pale = p; on = s.mount(at, k); frontlet(s, on, k); driver(s, on, k, False, 9322 + sd); s.elephant(at, k, tone=.26, seed=sd, legs='stand' if sd == 5 else 'walk')
    s.pale = .55; s.army(1096, 40, 1600, 14, 60, .36, flags=3); s.pale = 1.; s.dust(1070, 1410, .13); base(s, (60, 1590)); s.save(folder, 1412, 1440)
def risthal_story_3(folder):
    """Behind a bush King Prakashadharma watches a driver who whispers into the ear of his elephant."""
    s = Scene('risthal_story_3', 9303); pl.bush(s, 380, 1420, 230, 470); one(s, 'prakasha', (330, 1384), .98, False, (Z2, (20, -300)), (Z2, (150, -330)), ('open', 'open'), (.1, .1), pose='kneel', lean=8, seed=9331)
    at, k = (1260, 1270), .64; on = s.mount(at, k, True); e = on((800, 430)); m = (1010, 1280); kk = .5; s.pale = .9
    one(s, 'malwa', m, kk, False, (Z2, (-70, -490)), (Z2, ((e[0] - m[0]) / kk - 30, (e[1] - m[1]) / kk)), ('fist', 'open'), (.1, .1), lean=8, tilt=-8, seed=9332); s.elephant(at, k, True, tone=.26, seed=5, legs='stand')
    s.pale = .55; pl.camp(s, 1030, 40, 1600, 10, 70, seed=4, smoke=3, flags=3); pl.mango(s, 130, 1120, 280); base(s, (700, 1590), ys=(950, 940, 950, 930, 940, 925, 935.)); s.save(folder, 1416, 1440)
def risthal_truth_1(folder):
    """Two farmers of our own time turn over a flat stone in a field and wipe it with a wet cloth."""
    s = Scene('risthal_truth_1', 9304); at, k = (1230, 1376), 1.0; c = W(at, k, True, 250, -170); rag = lambda: s.part([(c[0] - 44, c[1] - 24, 1), (c[0] + 6, c[1] - 34), (c[0] + 40, c[1] - 12, 1), (c[0] + 30, c[1] + 40), (c[0] - 10, c[1] + 56, 1), (c[0] - 50, c[1] + 30)], .04, 2.2, [([(c[0] - 30, c[1] - 10), (c[0] - 6, c[1] + 10), (c[0] - 20, c[1] + 40)], [.4, 1.6, .4])], .26, 10)
    one(s, 'farmer83', (420, 1376), 1.0, False, (Z2, (130, -250)), (Z2, (204, -212)), ('fist', 'fist'), (.1, .1), pose='kneel', lean=10, tilt=10, seed=9341); one(s, 'farmer83', at, k, True, (Z2, (20, -300)), (Z2, (220, -166)), ('open', ('fist', rag, 5)), (.1, .1), pose='kneel', lean=16, tilt=14, seed=9342, head=dict(moustache='thin', age=1))
    s.part([(630, 1150, 1), (1040, 1186, 1), (1076, 1384, 1), (600, 1380, 1)], .12, 3.4, [([(680, 1230 + 44 * i), (850, 1240 + 44 * i), (1020, 1252 + 44 * i)], [.3, .8, .3]) for i in range(3)], .3, 26); s.part([(630, 1150, 1), (600, 1380, 1), (566, 1372, 1), (598, 1140, 1)], .3, 3., (), .3, 10)
    s.pale = .6; x, y = 1380, 1060; pl.wheel(s, (x - 30, y - 30), 30, .4, 8); pl.wheel(s, (x + 50, y - 17), 17, .4, 6); s.part([(x - 50, y - 74, 1), (x + 64, y - 70, 1), (x + 68, y - 34, 1), (x - 10, y - 30, 1), (x - 50, y - 44, 1)], .4, 2., (), .3, 6); stick(s, (x + 40, y - 72), (x + 40, y - 112), 3, .5, 1.4); s.part(box(x - 54, y - 104, x - 10, y - 74), .2, 1.8, (), .2, 4)
    [b(s, [(x - 30 + d, y), (900 + d * 3, 1130), (300 + d * 8, 1300), (-60 + d * 12, 1430)], [.8, 1.6, 2.6, 3.6], tone=.5, dry=.6) for d in (0, 34)]; lay(s); s.pale = .55; pl.mango(s, 240, 1050, 300); pl.mango(s, 1560, 1040, 240, seed=2); pl.field(s, 1070, 1300, 40, 1600, 820, 15, .5); base(s, (60, 1590), ys=(1010, 1000, 1010, 995, 1005, 990, 1000.)); s.save(folder, 1416, 1440)
def risthal_truth_2(folder):
    """A driver leads an elephant with whole, shining tusks by the ear to King Prakashadharma, and it lays its trunk on his arm."""
    s = Scene('risthal_truth_2', 9305); at, k = (470, 1384), 1.0; on = s.mount(at, k); t = on((1300, 600)); e = on((880, 400)); ka = (1400, 1368); kk = .84
    m = (790, 1388); mk = .72; one(s, 'malwa', m, mk, False, (Z2, (-70, -490)), (Z2, ((e[0] - m[0]) / mk - 30, (e[1] - m[1]) / mk)), ('fist', 'open'), (.1, .1), step=.8, seed=9352); s.elephant(at, k, tone=.26, seed=5, legs='stand'); s.pale = .96; one(s, 'prakasha', ka, kk, True, (Z2, (-80, -480)), (Z2, ((ka[0] - t[0]) / kk, (t[1] - ka[1]) / kk)), ('fist', 'open'), (.1, .4), tilt=6, seed=9351, step=.4)
    s.pale = .6; sh.elephants(s, 1130, (1500, 1600), .2, True, .3); pl.mango(s, 1540, 1080, 260); base(s, (1500, 1600), ys=(1000, 990, 1000, 985, 990, 980, 985.)); s.save(folder, 1416, 1440)
def risthal_truth_3(folder):
    """Toramana sits among scribes and governors and listens to a farmer with his whole attention."""
    s = Scene('risthal_truth_3', 9306); at, k = (250, 1310), .96; c = W(at, k, False, 150, -150); one(s, 'courtier', at, k, False, (Z2, (-150, -74)), (Z2, (150, -130)), ('fist', ('open', lambda: leaf(s, c, -.1, 1.), 0)), (.0, .1), pose='sit', lean=4, tilt=10, seed=9361)
    one(s, 'toramana', (700, 1130), 1.04, False, (Z2, (-150, -74)), (Z2, (172, -74)), ('fist', 'open'), (.0, .3), pose='sit', lean=10, tilt=-2, seed=9362, sash=None); pl.seat(s, 700, 1376, 250, 250, back=False, saffron=.3)
    one(s, 'malwa', (1150, 1376), 1.0, True, (Z2, (90, -540)), (Z2, (196, -600)), ('open', 'open'), (.3, .3), lean=4, step=.4, seed=9363, head=dict(age=1, beard='short', face=dict(mature=.8)))
    s.pale = .9; one(s, 'huna', (1430, 1366), .94, True, (Z2, (-70, -480)), (Z2, (80, -490)), ('fist', 'fist'), (.1, .1), seed=9364); s.pale = .5; pl.belltent(s, 760, 1330, 640, 1060, flag=0); s.pale = 1.; pl.carpet(s, 380, 1040, 1384, 1430); s.save(folder, 1426, 1440)


# ================================================================ King Yashodharman: Three Friends and One Enemy
def sondani_story_1(folder):
    """Mihirakula leads his riders over a hill, one after another without end."""
    s = Scene('sondani_story_1', 9401); rides(s, 'mihirakula', (1180, 1384), .94, False, (Z2, (-60, -600)), (Z2, (150, -640)), ('fist', 'reins'), (.0, .2), legs='walk', tone=.10, hseed=6, seed=9411)
    for i, (x, y) in enumerate(((790, 1276), (530, 1172), (350, 1088), (224, 1024), (134, 978), (72, 946))): k = (.64, .46, .33, .24, .17, .12)[i]; s.pale = 1. - .07 * (i + 1); rides(s, 'huna', (x, y), k, False, legs='walk', tone=(.3, .14, .24)[i % 3], hseed=7 + i, seed=9412 + i, head=dict(beard=('short', None)[i % 2]))
    s.pale = .9; ch.dune(s, [(-60, 900), (120, 906), (330, 972), (560, 1066), (820, 1168), (1100, 1262), (1400, 1330), (1700, 1360)], tone=.07); s.pale = .6; [pl.puffs_(s, (x, 920), h, w, i, .12) for i, (x, h, w) in enumerate(((60, 260, 360), (330, 150, 300)))]; s.pale = 1.; s.dust(620, 900, .2); s.save(folder, 1424, 1440)
def sondani_story_2(folder):
    """King Yashodharman stands with three kings round a cloth on the ground, and each points at another corner of it."""
    s = Scene('sondani_story_2', 9402); sh.plan(s, (760, 1432), 1.5)
    one(s, 'yasho', (250, 1384), 1.0, False, (Z2, (-80, -480)), (Z2, (236, -500)), ('fist', 'point'), (.1, .5), lean=4, tilt=12, seed=9421); one(s, 'youngking', (1420, 1384), .96, True, (Z2, (-70, -480)), (Z2, (210, -560)), ('fist', 'point'), (.1, .3), tilt=-24, seed=9424)
    s.pale = .94; one(s, 'oldking', (590, 1236), .84, False, (Z2, (-70, -480)), (Z2, (190, -440)), ('fist', 'point'), (.1, .7), lean=6, tilt=14, seed=9422); one(s, 'richking', (1090, 1240), .88, True, (Z2, (-70, -480)), (Z2, (190, -460)), ('fist', 'point'), (.1, .7), lean=4, tilt=12, seed=9423)
    s.pale = .55; pl.camp(s, 1060, 300, 1300, 8, 70, seed=6, smoke=2, flags=2); pl.mango(s, 150, 1080, 330); pl.mango(s, 1500, 1070, 300, seed=3); pl.mango(s, 830, 1040, 240, seed=5); base(s, (60, 1590), ys=(990, 980, 990, 975, 985, 970, 980.), y=1392); s.save(folder, 1434, 1440)
def sondani_story_3(folder):
    """King Yashodharman holds the bridle of the young king's horse and speaks up to him while the first drops of rain fall."""
    s = Scene('sondani_story_3', 9403); hat, hk = (1060, 1384), .98; P = sh.saddle(s, hat, hk, True); m = P(905, 372); at, k = (430, 1384), 1.0
    one(s, 'yasho', at, k, False, (Z2, (-80, -480)), (Z2, ((m[0] - at[0]) / k - 34, (m[1] - at[1]) / k)), ('fist', 'fist'), (.1, .1), tilt=-14, step=.5, seed=9431, head=dict(mouth=1.))
    q = dict(WHO['youngking']); [q.pop(n, None) for n in ('boots', 'dress', 'leg')]; WHO['youngking_rides'] = q; rides(s, 'youngking_rides', hat, hk, True, (Z2, (-60, -600)), (Z2, (150, -640)), ('fist', 'reins'), (.0, .2), legs='stand', tone=.12, hseed=6, tilt=10, seed=9432)
    s.pale = .6; [guard(s, 'malwa', (x, 1160), .32, x < 800, 'none', 9433 + i) for i, x in enumerate((90, 170, 1450, 1540))]; s.pale = 1.
    base(s, (60, 760, 1590)); pl.rain(s, 54, .2, 300, 1370, .5, 64); s.night(.2, 620, None, 0); s.save(folder, 1414, 1440)
def sondani_truth_1(folder):
    """Mihirakula bows his head stiffly before King Yashodharman, who does not smile."""
    s = Scene('sondani_truth_1', 9404); at, k = (520, 1384), 1.02
    one(s, 'yasho', at, k, False, (Z2, (-84, -480)), (Z2, (150, -470)), ('fist', held(s, at, k, False, ((110, -600), (150, -470)), 800, lean=.06)), (.1, -.2), step=.3, seed=9441)
    one(s, 'mihirakula_bare', (1080, 1384), 1.0, True, (Z2, (-80, -480)), (Z2, (84, -480)), ('fist', 'fist'), (.1, .1), tilt=30, seed=9442)
    s.pale = .9; guard(s, 'malwa', (1420, 1366), .9, True, 'none', 9443); guard(s, 'malwa', (170, 1366), .9, False, 'none', 9444, head=dict(moustache='thin')); s.pale = .55; column(s, 800, 250, 1120, 34); column(s, 1260, 330, 1100, 28); base(s, (60, 800, 1590)); s.save(folder, 1414, 1440)
def sondani_truth_2(folder):
    """A mother sits beside her son, King Baladitya, and lays a hand on his arm for the prisoner who waits."""
    s = Scene('sondani_truth_2', 9405)
    woman(s, (400, 1130), .96, False, 'sit', 4, (Z2, (-130, -74)), (Z2, (214, -300)), ('open', 'open'), (.0, .3), hat='veil', age=1, coat=.05, skirt=.03, hem=None, jewel=False, seed=9451, tilt=-4, head=dict(face=dict(mature=1.)))
    one(s, 'baladitya', (700, 1130), 1.02, False, (Z2, (-150, -74)), (Z2, (172, -74)), ('fist', 'fist'), (.0, .0), pose='sit', lean=2, seed=9452, sash=.5); pl.seat(s, 560, 1376, 400, 250, saffron=.3)
    one(s, 'mihirakula_bare', (1230, 1380), 1.0, True, (Z2, (60, -470)), (Z2, (84, -476)), ('fist', 'fist'), (.1, .1), seed=9453); s.pale = .92; guard(s, 'gupta', (1480, 1368), .95, True, 'shield', 9454, own=True)
    s.pale = .55; halls(s, (90, 1000, 1570)); s.pale = 1.; pl.carpet(s, 200, 1400, 1384, 1430); s.save(folder, 1426, 1440)
def sondani_truth_3(folder):
    """Mihirakula stands alone in the snow before the mountains and pulls his coat together."""
    s = Scene('sondani_truth_3', 9406); one(s, 'mihirakula', (800, 1384), .66, False, (Z2, (64, -640)), (Z2, (116, -652)), ('fist', 'fist'), (.1, .1), tilt=8, seed=9461, belt=False)
    [b(s, [(x - 13, 1401 + (i % 2) * 8), (x, 1399 + (i % 2) * 8), (x + 13, 1402 + (i % 2) * 8)], [1., 4.2, 1.6], tone=.45, dry=.3) for i, x in enumerate((730, 672, 610, 552, 490, 430, 368, 310, 246, 188, 126, 66, 10))]
    s.pale = .8; fir(s, 1380, 1300, 330); fir(s, 1520, 1270, 260); s.pale = .7; fir(s, 190, 1230, 220); fir(s, 90, 1250, 170); ch.dune(s, [(-60, 1250), (300, 1236), (700, 1262), (1100, 1240), (1700, 1262)], tone=.03, line=2.)
    s.pale = 1.; s.ridge([0, 120, 250, 330, 420, 560, 640, 760, 900, 1010, 1100, 1230, 1330, 1440, 1560, 1640], np.array([1010, 900, 720, 800, 690, 900, 830, 960, 760, 600, 700, 560, 740, 690, 860, 800.]), .13, 150, 5, rough=3.)
    s.ridge([0, 150, 300, 430, 520, 700, 820, 960, 1080, 1200, 1320, 1480, 1640], np.array([700, 520, 380, 470, 330, 560, 420, 300, 430, 250, 400, 330, 520.]), .07, 200, 9, rough=2.5); pl.sun(s, 640, 220, 46)
    g = np.random.RandomState(2); [s.P.f([(x, y), (x + 3, y + 3)], 1.6) for x, y in zip(g.uniform(60, 1580, 46), g.uniform(120, 1300, 46))]; s.P.ink(tone=.5); s.ground(1404, 40, 1600, 6, .25); s.save(folder, 1424, 1440)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
