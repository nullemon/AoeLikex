#!/usr/bin/env python3
"""Story drawings of Lachit Borphukan: Itakhuli, The Wall of Earth, Alaboi, Saraighat (1667 to 1671).

    OVER=1.5 python3 tools/blender/story_lachit.py <folder> <names…>

Dress after what a Persian writer of 1662 tells of the Ahoms: a cloth round the hips, one over the shoulder, one round the head, bare feet. No likeness of Lachit Borphukan is known: his face is a guess.
Boats after docs/boats.md: the Ahom war boat is long and low, with one levelled plank at the bow; the Mughal ships are big and carry guns. Raja Ram Singh after the description of his portrait."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3, unit
from story_drawings import WHO, within, bed
from story_ancient import one, turban, topknot, curls, shawl, cloak, longsword, highcap, held
from story_early import oillamp
from story_akbar import GR, foot_, end, bank, bundle
from story_prithviraj import mounted, saddle, sleeper
from story_hammir import far_, lowtable, spearman, opening
from story_sanga import tentwall
from story_bajirao import spear_
import story_sanga


# ---------------------------------------------------------------- people
def warcap(s, H, tone, saffron, lw, b, f):
    """A round war cap of quilted cloth with a stud on top and a flap over the nape."""
    s.part([(700, 214), (676, 190), (690, 160), (716, 160), (730, 190), (712, 214)], .3, 2. * lw, (), .2, 5, 0, H)
    s.part([(450, 604, 1), (560, 556), (700, 506), (890, 470, 1), (894, 516, 1), (710, 556), (570, 606), (462, 660, 1)], .3, 2.2 * lw, (), .2, 8, 0, H, deco=lambda: band(H, [(474, 626), (566, 580), (704, 532), (880, 494)], 13, 24, m='stud', lw=1.4))
    s.part([(450, 604, 1), (430, 480), (470, 350), (560, 256), (690, 212), (800, 246), (868, 350), (890, 472, 1), (700, 506), (560, 556)], tone, 3. * lw, [([(700, 214), (590, 330), (556, 548)], [.4, 2., .5]), ([(702, 214), (690, 340), (700, 500)], [.4, 2., .5]), ([(704, 214), (790, 320), (806, 484)], [.4, 1.8, .4]), ([(690, 214), (520, 320), (470, 580)], [.4, 1.8, .4])], .26, 26, saffron, H)
    s.part([(454, 640, 1), (440, 760), (420, 900), (440, 960, 1), (520, 940), (566, 900, 1), (556, 760), (566, 620, 1)], tone, 2.4 * lw, [([(490, 650), (478, 800), (470, 930)], [.4, 1.6, .4]), ([(530, 640), (520, 780), (530, 900)], [.4, 1.4, .4])], .28, 16, saffron, H)
def japi(s, H, tone, saffron, lw, b, f):
    """The wide hat of palm leaves and split bamboo, hair tied at the nape."""
    s.part([(690, 170, 1), (560, 290), (400, 390), (250, 470, 1), (300, 506), (520, 540), (760, 520), (980, 440), (1040, 390, 1), (900, 340), (800, 262)], .06, 2.8 * lw, [([(690, 176), (560, 340), (400, 500)], [.4, 1.7, .5]), ([(690, 176), (640, 360), (580, 530)], [.4, 1.7, .5]), ([(692, 176), (740, 340), (780, 510)], [.4, 1.7, .5]), ([(694, 176), (840, 320), (930, 450)], [.4, 1.6, .5]), ([(560, 290), (690, 330), (800, 268)], [.4, 1.4, .4]), ([(400, 392), (660, 444), (900, 344)], [.4, 1.5, .4])], .24, 30, 0, H)
    H.hairs([(520, 520), (470, 640), (460, 780), (470, 880)], [(800, 530), (660, 600), (600, 700), (580, 820)], 90, 2.2, stray=8); H.ink(); s.part([(500, 520), (450, 640), (430, 800), (460, 910), (560, 920), (600, 800), (620, 660), (780, 530)], .46, 2. * lw, (), .2, 14, 0, H)
LF = dict(nose=-.2, hook=-.5, brow=.6, chin=.4, jaw=1., lip=.4, eye=-.1, mature=.4, skin=.4)
AH = dict(nose=-.5, hook=-.7, brow=.2, chin=.0, jaw=.5, eye=-.3, skin=.5)
WHO.update(
    lachit=dict(dress='dhoti', skirt=.05, jewel=False, sash=.5, over=shawl(.05, .5), sword=longsword, head=dict(hat=warcap, moustache='down', saffron=.0, tone=.24, face=dict(LF))),
    ill=dict(dress='dhoti', skirt=.05, jewel=False, sash=.06, over=shawl(.05, .5), behind=cloak(.10, low=-330), head=dict(hat=turban(.0, False), moustache='down', tone=.04, face=dict(LF, mature=1., skin=-.2))),
    ahom=dict(dress='dhoti', skirt=.10, jewel=False, head=dict(hat=turban(.0, False), moustache=None, tone=.14, face=dict(AH))), ahom2=dict(dress='dhoti', skirt=.04, jewel=False, over=shawl(.14), head=dict(hat=turban(.0, False), moustache='thin', tone=.04, face=dict(AH, jaw=-.2, nose=-.1))),
    ahom3=dict(dress='dhoti', skirt=.18, jewel=False, head=dict(hat=warcap, moustache=None, tone=.18, face=dict(AH, jaw=.1, brow=.5, mature=.3))),
    captain=dict(dress='dhoti', skirt=.06, jewel=False, over=shawl(.20), sword=longsword, head=dict(hat=warcap, moustache='down', tone=.12, face=dict(AH, mature=.6))), captain2=dict(dress='dhoti', skirt=.12, jewel=False, over=shawl(.06), sword=longsword, head=dict(hat=turban(.0, False), moustache='thin', tone=.20, face=dict(AH, nose=.2, jaw=-.4, mature=.2))),
    ahomking=dict(dress='jama', coat=.06, skirt=.06, pattern=(50, .8), braids=False, jewel=True, sash=.2, boots=True, head=dict(hat=highcap, moustache='thin', tone=.16, face=dict(nose=-.3, hook=-.5, brow=.3, chin=.2, jaw=.4, mature=.0, skin=.0))),
    oldking=dict(dress='dhoti_long', skirt=.05, jewel=False, over=shawl(.10), head=dict(hat=highcap, moustache='down', beard=None, tone=.10, face=dict(nose=-.1, jaw=.1, mature=1., skin=.1))),
    princess=dict(dress='sari', coat=.10, skirt=.05, pattern=(46, .8), head=dict(hat='veil', moustache=None, saffron=.5, tone=.0, face=dict(nose=-.5, hook=-.4, jaw=.1, eye=.4, mature=-1., skin=.0))),
    bagh=dict(dress='dhoti', skirt=.44, jewel=False, sash=.3, head=dict(hat=curls(False), moustache='thin', face=dict(nose=.2, hook=.0, brow=.5, chin=-.1, jaw=-.6, eye=.3, mature=-.4, skin=.6))),
    firuz=dict(coat=.12, skirt=.10, pattern=(50, .8), braids=False, sash=.2, head=dict(hat='mughal', moustache='down', beard='full', tone=.08, face=dict(nose=.4, hook=.4, brow=.2, chin=.2, jaw=.4, mature=.7, skin=-.1))),
    aurang=dict(coat=.0, skirt=.0, braids=False, sash=.04, head=dict(hat='mughal', moustache='down', beard='short', tone=.0, age=.5, face=dict(nose=.9, hook=.7, brow=.1, chin=.1, jaw=-1., lip=-.4, mature=.7, skin=-.2))),
    ramsingh=dict(coat=.02, skirt=.02, braids=False, belt=False, sash=.5, head=dict(hat='mughal', moustache='up', tone=.10, saffron=.0, face=dict(nose=.4, hook=.1, brow=.6, chin=.3, jaw=.3, eye=.5, mature=.1, skin=.1))),
    amber=dict(coat=.20, mail=True, skirt=.06, belt=True, head=dict(hat='wound', moustache='up', tone=.10, face=dict(nose=.3, jaw=.0, skin=.3))), amber2=dict(coat=.14, skirt=.12, belt=True, sash=.1, head=dict(hat='wound', moustache='down', tone=.22, face=dict(nose=.0, jaw=.5, skin=.4))),
    nawab=dict(coat=.14, skirt=.10, braids=False, belt=False, sash=.2, head=dict(hat='bare', moustache='down', beard='short', face=dict(nose=.6, hook=.2, brow=.3, jaw=.2, mature=.4, skin=-.1))),
    madana=dict(coat=.26, mail=True, skirt=.06, belt=True, sash=.3, head=dict(hat='helmet', moustache=None, face=dict(nose=-.4, hook=-.3, jaw=-.6, eye=.4, mature=-.8, skin=.1))),
    basketman=dict(dress='dhoti', skirt=.06, jewel=False, head=dict(hat=japi, moustache=None, face=dict(AH, mature=.0))), basketwoman=dict(dress='sari', coat=.18, skirt=.10, jewel=False, head=dict(hat=japi, moustache=None, face=dict(nose=-.5, jaw=-.2, mature=-.3, skin=.4))),
    scribe=dict(dress='dhoti_long', skirt=.03, jewel=False, over=shawl(.03), head=dict(hat=topknot, moustache=None, age=1, face=dict(nose=.2, jaw=-.6, mature=.8, skin=.2))),
    uncle=dict(dress='dhoti', skirt=.16, jewel=False, over=shawl(.16), head=dict(hat=turban(.0, False), moustache='down', age=1, tone=.04, face=dict(LF, jaw=.6, mature=1.))),
    courtman=dict(dress='dhoti_long', skirt=.08, jewel=True, over=shawl(.16), head=dict(hat=highcap, moustache=None, tone=.06, face=dict(AH, nose=.1, jaw=-.3, mature=-.3, skin=.1))),
    atan=dict(dress='dhoti_long', skirt=.04, jewel=False, over=shawl(.02), head=dict(hat=highcap, moustache='thin', tone=.20, face=dict(nose=.3, hook=-.1, brow=-.1, chin=.4, jaw=-.2, eye=.2, mature=.5, skin=.1))),
    oldrower=dict(dress='dhoti', skirt=.05, jewel=False, over=shawl(.08), head=dict(hat=turban(.0, False), moustache='down', age=1, tone=.03, face=dict(AH, mature=1., jaw=-.1))))


def G(at, k, flip, j, turn=0.):
    """Where the closed fingers of the arm j = (elbow, wrist) of one() are in the picture."""
    d = V3(*j[1]) - V3(*j[0]); a = math.atan2(d[1], d[0]) + turn; return V3(at[0] + (-1 if flip else 1) * (j[1][0] + 34 * math.cos(a)) * k, at[1] + (j[1][1] + 34 * math.sin(a)) * k)
def straight(s, c, a, l=420, k=1., gold=.8, bare_=False):
    """The long straight sword with the golden hilt: c the middle of the hilt, a its direction."""
    d = V3(math.cos(a), math.sin(a)); n = V3(-d[1], d[0]); q = lambda t, w: tuple(V3(*c) + (d * t + n * w) * k)
    s.part([(*q(-46, -9), 1), q(-58, 0), (*q(-46, 9), 1), (*q(40, 8), 1), (*q(40, -8), 1)], .04, 2. * k, [([q(-34 + 14 * i, -8), q(-34 + 14 * i, 8)], 1.1) for i in range(5)], .22, 5, gold); s.part([(*q(40, -26), 1), (*q(40, 26), 1), (*q(54, 22), 1), (*q(54, -22), 1)], .04, 2. * k, (), .2, 5, gold)
    s.part([(*q(54, -13), 1), (*q(54, 13), 1), q(l * .6, 14), q(l * .93, 11), (*q(l, 0), 1), q(l * .93, -11), q(l * .6, -14)], .02 if bare_ else .5, 2.4 * k, [([q(64, 0), q(l * .5, 1), q(l * .92, 0)], [.4, 1.4, .4])] if bare_ else [([q(76, -13), q(76, 13)], 1.6), ([q(l * .9, -11), q(l * .9, 11)], 1.6)], .22, 8)
def skinbag(s, c, k=1., a=0., tone=.3):
    """A water skin, full and heavy, its neck tied."""
    H = s.at(*c, k, a); s.part([(150, -26, 1), (206, -40, 1), (212, 0, 1), (152, 6, 1)], tone, 2.4, [([(166, -30), (168, 2)], 1.6)], .24, 6, 0, H); s.part([(156, -30, 1), (100, -74), (0, -96), (-110, -78), (-164, -20), (-150, 40), (-60, 70), (50, 58), (130, 20), (156, 6, 1)], tone, 3.2, [([(140, -16), (60, -44), (-40, -50)], [.4, 2., .4]), ([(-130, 20), (-40, 40), (60, 30)], [.4, 2., .4]), ([(-140, -30), (-90, -56), (-40, -66)], [.4, 1.6, .3])], .32, 34, 0, H)
def hall(s, xs=(90, 560, 1080, 1550), y0=250, y1=1330):
    """A hall of the Ahoms: posts of whole bamboo, a roof of thatch, walls of split mat."""
    pl.thatch(s, 820, y0 + 40, 800, 210); s.part(pl.box(20, y0 + 40, 1620, y0 + 76), .18, 3., (), .24, 10)
    for x in xs: s.part(pl.box(x - 17, y0 + 76, x + 17, y1), .12, 3., [([(x - 16, y0 + 76 + 150 * i), (x + 16, y0 + 78 + 150 * i)], 2.2) for i in range(1, int((y1 - y0) / 150))], .28, 10)
def bamboohouse(s, x, y, w, h, tone=.12):
    """A house on short posts: walls of woven bamboo under deep thatch."""
    pl.thatch(s, x, y - h * .52, w * .62, h * .48, line=2.4); s.part(pl.box(x - w * .1, y - h * .44, x + w * .1, y - h * .08), .6, 2., (), .2, 6); s.part(pl.box(x - w * .5, y - h * .54, x + w * .5, y - h * .08), tone, 2.4, [([(x - w * .5 + w * i / 12, y - h * .54), (x - w * .5 + w * i / 12, y - h * .08)], 1.) for i in range(1, 12)] + [([(x - w * .5, y - h * v), (x + w * .5, y - h * v)], 1.) for v in (.2, .32, .44)], .22, 10); [pl.stick(s, (x + d * w * .44, y - h * .1), (x + d * w * .44, y), 5, .3, 1.6) for d in (-1, -.3, .3, 1)]
def earth(s, x0, x1, y, h, stakes=True, tone=.16, seed=3, step=None, done=True):
    """The bank of earth: beaten smooth, a row of pointed bamboo on top; step: from here on it is only half as high."""
    g = np.random.default_rng(seed); X = np.linspace(x0, x1, 14); Y = np.array([y - h * (1 if step is None or x < step else .42) + g.uniform(-7, 7) for x in X])
    if stakes:
        for x in np.arange(x0 + 14, (x1 if step is None else step) - 8, 27): t = np.interp(x, X, Y); a = g.uniform(-9, 9); z = g.uniform(-16, 10); s.part([(x - 7, t + 16, 1), (x - 6 + a, t - 58 + z, 1), (x + 3 + a, t - 90 + z, 1), (x + 8 + a, t - 56 + z, 1), (x + 6, t + 16, 1)], .1, 2., (), .24, 5)
    F = [([(x + g.uniform(-10, 10), np.interp(x, X, Y) + h * g.uniform(.05, .3)), (x + g.uniform(-14, 20), y - h * .3), (x + g.uniform(-18, 30), y - 8)], np.array([.3, 1.8, .5]) * g.uniform(.6, 1.2)) for x in np.arange(x0 + 20, x1 - 20, 34)]
    s.part([(x0 - 10, y, 1), *[(a, b_) for a, b_ in zip(X, Y)], (x1 + 10, y, 1)], tone, 3.4, F, .3, 40)
def load(s, c, k=1.): x, y = c; pl.heap(s, x, y - 62 * k, 66 * k, 40 * k, 10, .3); pl.basket(s, x, y, 84 * k, 70 * k)
def carrier(s, who, at, k, flip, seed, step=1.2, full=True):
    """Someone with a basket of earth on the head cloth, both hands at its rim."""
    j, f = ((-150, -760), (-70, -890)), ((112, -620), (150, -500)); d = -1 if flip else 1; full and load(s, (at[0] + d * 16 * k, at[1] - 905 * k), k * 1.1); return one(s, who, at, k, flip, j, f, ('open', 'open'), (.0, .0), step=step, seed=seed)
def paddler(s, at, k, flip, water, seed, who='ahom', a=0):
    """One rower on his bench, his paddle in both fists; at: the place where he sits, water: the height of the river."""
    n, f = ((-60, -300), (60, -250)), ((130, -360), (190, -420)); A, B = G(at, k, flip, n), G(at, k, flip, f); d = unit(A - B); e = A + d * ((water + 16 - A[1]) / d[1]); t = A + d * 20 * k; s.P.b([tuple(e - d * 70 * k), tuple(e)], [6 * k, 26 * k], tone=.8 * s.pale, dry=.1, n=8); lay_ = lambda: pl.stick(s, tuple(B - d * 30 * k), tuple(e), 6 * k, .4, 1.4); return n, f, lay_
def warboat(s, x, y, L, flip=False, men=6, k=None, tone=.36, seed=1, flag=.6, steer=True, gun=True, hold=None):
    """The long low war boat of the Ahoms. y: the water; the prow, one levelled plank, to the right. hold(rim): people who stand in it, drawn first."""
    d = -1 if flip else 1; h = L * .075; k = k or L / 2600; X = lambda t: x + d * L * (t - .5); g = np.random.default_rng(seed); M = []
    up = [(X(-.03), y - h * 2.5), (X(.03), y - h * 1.75), (X(.14), y - h * 1.18), (X(.45), y - h * .95), (X(.78), y - h * 1.02), (X(.93), y - h * 1.18), (X(1.0), y - h * 1.30)]; U = sp(up, 80); rim = lambda t: V3(*U[int(np.clip(t, 0, 1) * 79)])
    T = np.linspace(.22, .74, men)
    for i, t in enumerate(T): p = rim(t); at = (p[0], p[1] + 40 * k); M.append((at, paddler(s, at, k, flip, y, seed + i)))
    for at, (n, f, l) in M: l()
    s.part([(*U[-1], 1), (X(1.07), y - h * 1.34, 1), (X(1.075), y - h * 1.12, 1), (X(.985), y - h * 1.02, 1)], tone * .7, 2.6, (), .2, 6); q = U + (0, h * .13); s.P.f(q[::4], [1.4, 2., 1.4], n=60); pl.lay(s)
    s.part([(*U[0], 1), *map(tuple, U[8:-4:8]), (*U[-1], 1), (X(.985), y - h * .8), (X(.93), y, 1), (X(.5), y + h * .07), (X(.06), y, 1), (X(.0), y - h * 1.2)], tone, 3.2, [([(X(.03), y - h * (v + .3)), (X(.5), y - h * v), (X(.95), y - h * (v + .06))], [.5, 1.6, .5]) for v in (.28, .52, .74)], .3, h * .3)
    for i, (at, (n, f, l)) in enumerate(M): one(s, ('ahom', 'ahom2', 'ahom3')[(i + seed) % 3], at, k, flip, n, f, ('fist', 'fist'), (.0, .0), pose='sit', lean=8, sword=False, over=None, seed=seed + i)
    if gun: p = rim(.88); pl.stick(s, (p[0] - d * L * .035, p[1] - h * .30), (p[0] + d * L * .05, p[1] - h * .46), h * .14, .6, 2.)
    if steer: p = rim(.06); at = (p[0] + d * 10, p[1] + 60 * k); n = ((-120, -560), (-150, -440)); c = G(at, k, flip, n); pl.stick(s, (c[0] + d * 20 * k, c[1] - 120 * k), (X(-.06), y + 14), 7 * k, .4, 1.6); one(s, 'ahom2', at, k, flip, n, ((104, -600), (30, -480)), ('fist', 'fist'), (.1, .1), seed=seed + 20)
    if flag: p = rim(.0); pl.banner(s, tuple(p + (0, 6)), (p[0] - d * 4, p[1] - L * .13), L * .09, .2, flag, d, 'long')
    s.P.b([(X(-.05), y + 6), (X(.3), y + h * .16), (X(.8), y + h * .14), (X(1.05), y + 5)], [.5, 3., 2., .4], dry=.8, tone=.7 * s.pale); return rim
def farboat(s, x, y, L, flip=False, tone=.5, men=7):
    """A war boat far off: one dark stroke, heads and paddles."""
    d = -1 if flip else 1; X = lambda t: x + d * L * (t - .5); h = L * .08; s.part([(X(-.02), y - h * 2, 1), (X(.12), y - h), (X(.6), y - h * .85), (X(1.04), y - h * 1.3, 1), (X(.94), y, 1), (X(.06), y, 1)], tone, 1.8, (), .2, 4)
    for t in np.linspace(.2, .8, men): s.P.b([(X(t), y - h * .9), (X(t) + d * 2, y - h * 2.1)], [L * .022, L * .015], tone=.7 * s.pale, dry=.1, n=6); pl.ball(s, (X(t) + d * 3, y - h * 2.5), L * .012); s.P.b([(X(t + .03), y - h * 1.6), (X(t - .03), y + 3)], 1.4, tone=.7 * s.pale)
    s.P.ink()
def mughalship(s, x, y, L, flip=False, tone=.2, guns=5, men=4, seed=1, sail=True, flag=True):
    """A great river ship of the Mughals: high sides, guns that look out, a cabin with an awning, one square sail."""
    d = -1 if flip else 1; h = L * .20; k = L / 700; X = lambda t: x + d * L * (t - .5); [(pl.stick(s, (X(t) - 0, y - h * .62), (X(t) + d * 26 * k, y - h * .56), 9 * k, .7, 1.8)) for t in np.linspace(.30, .84, guns)]
    s.part([(X(1.0), y - h * 1.24, 1), (X(1.10), y - h * 1.5, 1), (X(1.09), y - h * 1.3, 1), (X(.985), y - h * .95, 1)], .4, 2.2, (), .2, 5); pl.hull(s, x, y, L, h, .35, .6, tone, 4, 3. * k ** .5, flip)
    s.part([(X(.02), y - h * 2.35, 1), (X(.15), y - h * 2.5), (X(.29), y - h * 2.3, 1), (X(.29), y - h * 2.12, 1), (X(.02), y - h * 2.15, 1)], .1, 2.4, [([(X(.06 + .045 * i), y - h * 2.42), (X(.06 + .045 * i), y - h * 2.15)], 1.2) for i in range(5)], .22, 8); [pl.stick(s, (X(t), y - h * 2.15), (X(t), y - h * 1.05), 3.4 * k, .4, 1.6) for t in (.045, .265)]
    for i, t in enumerate(np.linspace(.36, .88, men)): one(s, ('mughal', 'mughal_mail', 'firuz')[(i + seed) % 3], (X(t), y - h * .55), .19 * k, flip, sword=False, seed=seed + i)
    if sail: m = X(.58); H = L * .62; pl.sail(s, ((m - L * .20, y - h - H * .92), (m + L * .20, y - h - H * .92), (m + L * .21, y - h - H * .30), (m - L * .21, y - h - H * .30)), .05, 5, 2.2, 0., .08); pl.stick(s, (m - L * .22, y - h - H * .93), (m + L * .22, y - h - H * .93), 4 * k, .4, 1.6); flag and pl.banner(s, (m, y - h - H), (m, y - h - H * 1.14), 50 * k, .3, 0., d, 'long'); pl.stick(s, (m, y - h - H * 1.02), (m, y - h * .8), 5 * k, .4, 1.8)
    s.P.b([(X(.0), y + 6), (X(.4), y + h * .10), (X(1.02), y + 5)], [.5, 3., .4], dry=.8, tone=.7 * s.pale)
def river(s, y0, y1, pale=.7): a = s.pale; s.pale = pale; pl.water(s, y0, y1, 20, 1620, .18, 60); s.pale = a
def hills(s, y, L, pale=.5, seed=3):
    """The rounded wooded hills on the Brahmaputra. L: (x0, x1, h)."""
    a = s.pale; s.pale = pale
    for i, (x0, x1, h) in enumerate(L): w = x1 - x0; s.hill([(x0, y), (x0 + w * .18, y - h * .62), (x0 + w * .42, y - h), (x0 + w * .64, y - h * .86), (x0 + w * .84, y - h * .4), (x1, y)], .15, 2.8, 24, 22, seed + i)
    s.pale = a
def axe(s, a, c, k=1.):
    """An axe: haft from a to the head at c."""
    a, c = V3(*a), V3(*c); d = unit(c - a); n = V3(-d[1], d[0]); q = lambda t, w: tuple(c + d * t * k + n * w * k); s.part([(*q(-24, -8), 1), (*q(-34, -70), 1), q(4, -80), (*q(40, -66), 1), (*q(22, -8), 1), (*q(22, 14), 1), (*q(-24, 14), 1)], .22, 2.6 * k, [([q(-26, -58), q(4, -66), q(32, -56)], [.4, 1.4, .4])], .26, 8); pl.stick(s, tuple(a), q(24, 0), 7 * k, .2, 2.)
def post(s, x, y, h, w=150):
    """A gatehouse: a room on posts over the bank, open to the river."""
    pl.thatch(s, x, y - h, w * .7, h * .5, line=2.4); s.part(pl.box(x - w * .5, y - h * .6, x + w * .5, y - h * .46), .14, 2.2, (), .2, 6); [pl.stick(s, (x + d * w * .46, y - h), (x + d * w * .46, y), 5, .3, 1.8) for d in (-1, 1)]


# ---------------------------------------------------------------- Itakhuli
def itakhuli_story_1(folder):
    """The king lays a sword with a golden hilt across Lachit Borphukan's open hands."""
    s = Scene('itakhuli_story_1', 9011); a, b_ = (520, 1384), (1130, 1384); n, f = ((-30, -600), (120, -600)), ((150, -590), (250, -600)); c = G(a, 1., False, f); straight(s, (c[0] - 60, c[1] - 14), .0, 440, 1., .8)
    one(s, 'lachit', a, 1., False, n, f, ('open', 'open'), (.0, .0), tilt=16, lean=4, sword=False, seed=9012); one(s, 'ahomking', b_, 1.04, True, ((-20, -590), (110, -560)), ((140, -620), (236, -580)), ('open', 'open'), (.0, .1), tilt=6, seed=9013)
    s.pale = .9; pl.seat(s, 1420, 1330, 300, 190, saffron=0.); s.pale = .8; hall(s); s.pale = .6; hills(s, 1130, ((620, 1000, 120),), .45); s.pale = 1.; pl.carpet(s, 820, 1600, 1330, 1412, .04); GR(s, 1398); end(s, folder)
def itakhuli_story_2(folder):
    """A princess in a covered boat looks back at the bank, where her old father stands."""
    s = Scene('itakhuli_story_2', 9021); x, y, L = 1000, 1260, 1050; d = 1; h = 92; X = lambda t: x + L * (t - .5); at = (900, y - 62); M = [(xx, *paddler(s, (xx, y - 56), .44, False, y, 3)) for xx in (1230, 1370)]; [m[3]() for m in M]; pl.hull(s, x, y, L, h, .5, .9, .3, 3, 3.2)
    one(s, 'princess', at, .56, True, ((-100, -250), (0, -190)), ((112, -290), (120, -430)), ('open', 'open'), (.1, .0), pose='sit', tilt=6, seed=9022)
    s.part([(X(.24), y - 420, 1), (X(.36), y - 500), (X(.52), y - 420, 1), (X(.52), y - 396, 1), (X(.24), y - 396, 1)], .12, 3., [([(X(.27 + .04 * i), y - 440), (X(.27 + .04 * i), y - 398)], 1.4) for i in range(6)], .24, 14); [pl.stick(s, (X(t), y - 396), (X(t), y - 70), 6, .3, 2.) for t in (.25, .51)]
    for i, (xx, n, f, l) in enumerate(M): one(s, ('ahom', 'ahom2')[i], (xx, y - 56), .44, False, n, f, ('fist', 'fist'), (.0, .0), pose='sit', lean=8, over=None, seed=9023 + i)
    bank(s, [(-20, 1450, 1), (-20, 1190), (180, 1180), (330, 1200), (400, 1300), (440, 1450, 1)], .22); s.pale = .95; one(s, 'oldking', (210, 1196), .66, False, ((-104, -620), (-40, -500)), ((112, -620), (150, -500)), tilt=10, seed=9025); s.pale = .8; bamboohouse(s, 80, 1184, 200, 230)
    river(s, 1080, 1400, .8); hills(s, 1080, ((560, 1100, 190), (1080, 1680, 260)), .45); end(s, folder, 330, 72)
def nighthill(s): s.hill([(560, 1400), (700, 1130), (840, 900), (1000, 700), (1160, 560), (1340, 500), (1500, 520), (1680, 640), (1680, 1400)], .30, 3.8, 60, 30, 5)
def itakhuli_story_3(folder):
    """Bagh Hazarika holds a full water skin on his shoulder and points up a steep dark hill."""
    s = Scene('itakhuli_story_3', 9031); at = (770, 1384); k = .98; n = ((-190, -690), (-176, -790)); c = G(at, k, False, n); one(s, 'bagh', at, k, False, n, ((150, -720), (270, -800)), (('open', lambda: skinbag(s, (c[0] - 12, c[1] - 46), .72, math.pi + .16), 0), 'point'), (.0, .0), tilt=-6, step=.6, seed=9032)
    one(s, 'lachit', (230, 1384), .90, False, ((-104, -620), (-40, -540)), ((112, -620), (150, -500)), tilt=-6, seed=9033); s.pale = .8; [pl.cannon(s, cx, cy, .42, False, .06) for cx, cy in ((1330, 512), (1530, 540))]; s.pale = .9; nighthill(s); s.pale = 1.; s.night(.56, 1250, None, 70, []); GR(s, 1400); foot_(s, (60, 1000)); end(s, folder)
def itakhuli_truth_1(folder):
    """Firuz Khan stands at a river without a boat and gives his sword to an Ahom officer."""
    s = Scene('itakhuli_truth_1', 9041); a, b_ = (560, 1384), (1130, 1384); f = ((130, -610), (230, -560)); c = G(a, .98, False, f); 
    one(s, 'firuz', a, .98, False, ((-104, -620), (-60, -500)), f, ('open', ('fist', lambda: s.talwar((c[0] + 14, c[1] + 28), 1.12, 330, 1.05, False), 5)), (.1, .0), tilt=12, seed=9042); one(s, 'captain', b_, .98, True, ((-104, -620), (-50, -500)), ((130, -620), (240, -580)), ('open', 'open'), (.1, .0), seed=9043)
    s.pale = .92; [spearman(s, w, (x, 1340), .74, True, seed=9044 + i) for i, (x, w) in enumerate(((1360, 'ahom'), (1500, 'ahom3')))]; river(s, 1100, 1290, .7); hills(s, 1100, ((-40, 420, 170), (360, 980, 240), (900, 1680, 180)), .4); GR(s, 1398); foot_(s, (70, 820)); end(s, folder, 340, 75)
def itakhuli_truth_2(folder):
    """By night a man pours water into the mouth of a cannon while the gunner beside it sleeps."""
    s = Scene('itakhuli_truth_2', 9051); at = (1405, 1384); k = .92; n, f = ((40, -640), (190, -650)), ((150, -720), (250, -760)); c = G(at, k, True, f); m = (c[0] - 160, c[1] - 32); s.part([(m[0] - 9, m[1], 1), (m[0] + 9, m[1] + 4, 1), (m[0] + 2, m[1] + 110), (1016, 950, 1), (996, 948, 1), (m[0] - 16, m[1] + 100)], .0, 1.8, [([(m[0], m[1] + 10), (m[0] - 8, m[1] + 110), (1006, 940)], [.5, 1.6, .5])], .08, 5); [pl.ball(s, p, 4) for p in ((980, 930), (1034, 926), (970, 962))]
    one(s, 'bagh', at, k, True, n, f, (('open', None, 0), ('open', lambda: skinbag(s, (c[0] - 10, c[1] - 62), .74, math.pi + .10 - .32), 0)), (.0, .0), lean=8, tilt=10, step=.6, seed=9052)
    sleeper(s, (420, 1404), 1.15, 5, .16); pl.cannon(s, 640, 1372, 1.9, False, .52); s.pale = .8; [pl.gabion(s, x, 1310, 70, 170) for x in (60, 220, 380)]; s.pale = .7; s.night(.56, 1120, None, 60, []); river(s, 1130, 1210, .5); end(s, folder)
def itakhuli_truth_3(folder):
    """Aurangzeb lets a letter sink, and Ram Singh stands before him with lowered eyes."""
    s = Scene('itakhuli_truth_3', 9061); a = (470, 1290); k = 1.; f = ((130, -270), (210, -170)); c = G(a, k, False, f); one(s, 'aurang', a, k, False, ((-100, -250), (0, -190)), f, ('open', ('open', lambda: s.letter((c[0] - 14, c[1]), .5, 1.25), 0)), (.1, .0), pose='sit', tilt=14, seed=9062); pl.seat(s, 470, 1392, 600, 130)
    one(s, 'ramsingh', (1180, 1384), 1.0, True, ((-60, -600), (50, -500)), ((112, -600), (60, -480)), ('open', 'open'), (.1, .1), tilt=22, lean=4, seed=9063); s.pale = .7; pl.arcade(s, (90, 620, 1100, 1560), 260, 30, 150, .1, 3., 'cusp', 7, 60); [pl.pillar(s, x, 260, 1320, 30, 'mughal', .10) for x in (90, 620, 1100, 1560)]; s.pale = 1.; pl.carpet(s, 760, 1560, 1340, 1412, .05); GR(s, 1400); end(s, folder)


# ---------------------------------------------------------------- The Wall of Earth
def earthwall_story_1(folder):
    """Lachit Borphukan stands on a half finished bank of earth, and people with baskets pass him on both sides."""
    s = Scene('earthwall_story_1', 9111); carrier(s, 'basketman', (330, 1396), .74, False, 9112); carrier(s, 'basketwoman', (1330, 1398), .72, True, 9113, step=.0); carrier(s, 'basketman', (1540, 1380), .64, True, 9114); carrier(s, 'basketwoman', (110, 1380), .64, False, 9115, step=.0)
    one(s, 'lachit', (800, 1160), .98, False, ((-120, -620), (-60, -520)), ((112, -640), (220, -640)), ('open', 'open'), (.1, .0), tilt=4, seed=9116); earth(s, 420, 1230, 1392, 230, False); s.pale = .85; earth(s, 1180, 1660, 1250, 210, True, step=1400, seed=5); earth(s, -40, 470, 1250, 200, True, seed=7); river(s, 1010, 1150, .5); hills(s, 1010, ((-60, 460, 260), (1140, 1700, 300)), .45); GR(s, 1402); end(s, folder)
def earthwall_story_2(folder):
    """Lachit Borphukan speaks a letter aloud to a scribe, very politely, and one eye is on the workers."""
    s = Scene('earthwall_story_2', 9121); a = (420, 1384); one(s, 'lachit', (900, 1384), 1.02, False, ((-120, -610), (-70, -500)), ((130, -640), (230, -650)), ('open', 'open'), (.1, .0), head=dict(mouth=.7), tilt=-4, seed=9122); k = .96; n = ((-60, -300), (70, -250)); c = G(a, k, False, n, .1)
    def bark(): pl.stick(s, (c[0] + 6, c[1] - 70), (c[0] + 30, c[1] - 2), 3.6, .3, 1.8); s.part([(c[0] - 60, c[1] + 6, 1), (c[0] + 120, c[1] - 14, 1), (c[0] + 146, c[1] + 58, 1), (c[0] - 44, c[1] + 80, 1)], .12, 2.8, [([(c[0] - 34, c[1] + 26 + 15 * i), (c[0] + 60 + 14 * i, c[1] + 14 + 15 * i)], [.4, 1.2, .3]) for i in range(3)], .2, 10)
    one(s, 'scribe', a, k, False, n, ((130, -260), (170, -190)), (('open', bark, 0), 'open'), (.1, .0), pose='sit', lean=6, tilt=8, seed=9123)
    s.pale = .85; [load(s, (x, 1300), .8) for x in (1160, 1290, 1420, 1550)]; carrier(s, 'basketwoman', (1240, 1220), .40, False, 9124, step=.0); carrier(s, 'basketman', (1430, 1216), .40, False, 9125); s.pale = .7; earth(s, 1080, 1680, 1160, 150, True, step=1420); s.pale = .6; earth(s, -40, 330, 1160, 130, True, seed=9); hills(s, 1110, ((340, 1000, 240),), .4); s.pale = 1.; pl.carpet(s, 130, 700, 1340, 1412, .05); GR(s, 1400); end(s, folder)
def earthwall_story_3(folder):
    """Ram Singh reads a long letter in his tent, and outside his horses eat."""
    s = Scene('earthwall_story_3', 9131); at = (470, 1370); k = 1.; n, f = ((-60, -330), (90, -330)), ((140, -350), (200, -420)); c = G(at, k, False, f)
    roll = lambda: s.part([(c[0] - 30, c[1] - 40, 1), (c[0] + 70, c[1] - 56, 1), (c[0] + 84, c[1] + 120), (c[0] + 110, c[1] + 236, 1), (c[0] + 4, c[1] + 246, 1), (c[0] - 14, c[1] + 110)], .0, 2.8, [([(c[0] - 6 + 4 * i, c[1] - 14 + 34 * i), (c[0] + 62 + 5 * i, c[1] - 24 + 34 * i)], [.4, 1.2, .3]) for i in range(6)], .18, 12)
    one(s, 'ramsingh', at, k, False, n, f, ('open', ('fist', roll, 3)), (.0, .0), pose='sit', tilt=10, seed=9132); pl.bolster(s, 250, 1360, 70, 150, .1); pl.carpet(s, 80, 860, 1330, 1412, .05); s.pale = .9; pl.curtain(s, 850, 1000, 330, 1330, 1, .12, tie=.6); pl.valance(s, -20, 960, 240, 90, None, .1); pl.stick(s, (930, 240), (930, 1390), 9, .3)
    s.horse((1330, 1330), .60, True, legs='stand', tone=.06, seed=6, cloth=False); s.horse((1580, 1280), .50, True, legs='stand', tone=.28, seed=7, cloth=False); [bundle(s, x, 1360, 44) for x in (1010, 1120)]; s.pale = .6; pl.camp(s, 1130, 1000, 1620, 4, 60, seed=4, smoke=1); far_(s, [1060, 1050, 1064, 1046, 1060, 1050, 1064]); GR(s, 1402); end(s, folder)
def earthwall_truth_1(folder):
    """Ram Singh rides up to a wall that was not there last week."""
    s = Scene('earthwall_truth_1', 9141); mounted(s, 'ramsingh', (440, 1384), .98, False, ((-108, -622), (0, -560)), ((112, -634), (194, -600)), ('open', 'reins'), (.1, .2), 'stand', .05, 6, tilt=-14, head=dict(mouth=.5), seed=9142); s.pale = .9
    one(s, 'lachit', (1330, 1000), .46, True, ((-104, -620), (-50, -500)), ((104, -620), (50, -500)), seed=9143); [spearman(s, w, (x, 1002), .42, True, seed=9144 + i) for i, (x, w) in enumerate(((1120, 'ahom'), (1500, 'ahom3')))]; earth(s, 960, 1680, 1330, 330, True, .2); s.pale = .6; earth(s, 640, 1000, 1180, 160, True, seed=9); hills(s, 1110, ((260, 820, 260),), .4); s.pale = 1.; GR(s, 1398); foot_(s, (60, 860)); end(s, folder)
def earthwall_truth_2(folder):
    """Ahom soldiers slip out of the mist at night and carry off a tent with all its ropes."""
    s = Scene('earthwall_truth_2', 9151); Y = 1384 - 770 * .9; j = ((-60, -690), (30, -790)); A = (430, 1384); B = (980, 1384); k = .9; c, e = G(A, k, False, j), G(B, k, False, j); y = (c[1] + e[1]) / 2
    s.part([(c[0] + 90, y - 34, 1), (700, y - 60), (e[0] - 130, y - 36, 1), (e[0] - 100, y + 60), (800, y + 150), (640, y + 156), (c[0] + 80, y + 70)], .14, 3.4, [([(c[0] + 130 + 60 * i, y - 30), (c[0] + 150 + 56 * i, y + 40), (c[0] + 150 + 54 * i, y + 110)], [.4, 2., .5]) for i in range(6)], .3, 40)
    [pl.rope(s, [(x, y + 100), (x - 30, y + 260), (x - 130, y + 420), (x - 260, 1396)], 3.) for x in (640, 800)]; hold = lambda p, q: (lambda: pl.stick(s, (p, y - 4), (q, y + 2), 8, .3))
    one(s, 'ahom', A, k, False, j, ((112, -620), (150, -500)), (('fist', hold(c[0] - 110, 700), 6), 'open'), (.0, .1), step=1.3, look_back=True, seed=9152); one(s, 'ahom3', B, k, False, j, ((112, -620), (170, -520)), (('fist', hold(700, e[0] + 110), 6), 'open'), (.0, .1), step=1.3, seed=9153)
    s.pale = .9; one(s, 'ahom2', (1350, 1370), .84, False, ((-104, -620), (-60, -500)), ((130, -640), (210, -700)), ('open', 'point'), (.1, .0), step=1.2, look_back=True, seed=9154); s.pale = .6; [pl.belltent(s, x, 1200, 110, 190) for x in (110, 1560)]; sleeper(s, (780, 1240), .5, 6, .1); pl.camp(s, 1130, 300, 1400, 6, 60, seed=5, smoke=1); s.pale = 1.; s.night(.54, 1060, None, 50, []); s.dust(1090, 1240, .3); GR(s, 1400); end(s, folder)
def earthwall_truth_3(folder):
    """Lachit Borphukan stands before an unfinished bank and an older man; both know what the law says."""
    s = Scene('earthwall_truth_3', 9161); one(s, 'lachit', (520, 1384), 1.0, False, ((-104, -620), (-40, -530)), ((112, -620), (150, -500)), ('open', 'open'), (.1, .1), tilt=6, seed=9162); one(s, 'uncle', (1050, 1384), .96, True, ((-70, -600), (40, -490)), ((104, -600), (50, -480)), ('open', 'open'), (.1, .1), tilt=20, lean=3, seed=9163)
    pl.stick(s, (790, 1210), (790, 1390), 8, .3); oillamp(s, (770, 1206), 1.7); s.pale = .85; one(s, 'basketman', (1430, 1350), .56, True, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', lean=10, tilt=26, seed=9164); load(s, (1580, 1366), .7); one(s, 'basketman', (190, 1330), .50, False, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', lean=10, tilt=26, seed=9165)
    earth(s, 100, 1660, 1270, 260, True, step=860, seed=4); s.pale = 1.; s.night(.54, 1120, None, 50, [(800, 1180, 330)]); GR(s, 1400); end(s, folder)


# ---------------------------------------------------------------- Alaboi
def alaboi_story_1(folder):
    """Lachit Borphukan opens a basket from the king and finds women's clothes and an axe."""
    s = Scene('alaboi_story_1', 9211); at = (560, 1384); k = 1.; f = ((150, -590), (270, -610)); c = G(at, k, False, f); cloth = lambda: s.part([(c[0] - 26, c[1] - 26, 1), (c[0] + 26, c[1] - 30, 1), (c[0] + 60, c[1] + 90), (c[0] + 70, c[1] + 250), (c[0] + 86, c[1] + 330, 1), (c[0] - 40, c[1] + 340, 1), (c[0] - 34, c[1] + 180), (c[0] - 40, c[1] + 60)], .10, 3., [([(c[0] - 6 + 10 * i, c[1] - 14), (c[0] - 16 + 18 * i, c[1] + 140), (c[0] - 26 + 26 * i, c[1] + 326)], [.4, 2., .5]) for i in range(4)], .24, 22, pattern=(44, .8))
    one(s, 'lachit', at, k, False, ((-30, -580), (110, -490)), f, ('open', ('fist', cloth, 4)), (.1, .0), tilt=18, lean=5, seed=9212); axe(s, (950, 1120), (1010, 950)); pl.basket(s, 890, 1180, 130, 110); s.part([(1010, 1186, 1), (1110, 1120), (1150, 1160), (1130, 1186, 1)], .12, 2.6, [([(1040, 1176), (1100, 1140)], [.4, 1.4, .4])], .22, 8) ; lowtable(s, 900, 1392, 460, 210)
    one(s, 'courtman', (1330, 1384), .96, True, ((-70, -600), (30, -520)), ((104, -600), (40, -500)), look_back=True, tilt=10, seed=9213); s.pale = .7; [bamboohouse(s, x, 1200, 240, 250) for x in (170, 1540)]; s.pale = .6; pl.camp(s, 1130, 400, 1300, 5, 60, seed=4, smoke=1); hills(s, 1080, ((300, 900, 200), (840, 1400, 150)), .4); s.pale = 1.; GR(s, 1400); end(s, folder)
def alaboi_story_2(folder):
    """Lachit Borphukan looks from the bank of earth over the open plain and has the gate opened."""
    s = Scene('alaboi_story_2', 9221); one(s, 'lachit', (400, 1060), .84, False, ((-104, -620), (-50, -510)), ((130, -640), (250, -600)), ('open', 'open'), (.1, .1), tilt=4, seed=9222); s.pale = .95; spearman(s, 'ahom', (170, 1064), .70, False, seed=9223)
    j = ((40, -600), (170, -560)); one(s, 'ahom2', (960, 1390), .66, False, j, ((130, -620), (210, -580)), ('open', 'open'), (.0, .0), lean=10, step=1., seed=9224); s.pale = 1.; [pl.stick(s, (x, 960), (x, 1390), 15, .22, 2.8) for x in (770, 1390)]; s.part([(1090, 1010, 1), (1200, 990, 1), (1200, 1404, 1), (1090, 1390, 1)], .2, 3., [([(1112 + 22 * i, 1006), (1112 + 22 * i, 1396)], 1.5) for i in range(4)] + [([(1090, 1090), (1200, 1080)], 2.), ([(1090, 1310), (1200, 1316)], 2.)], .26, 14)
    earth(s, -40, 760, 1392, 330, True); earth(s, 1400, 1680, 1392, 330, True, seed=8); s.pale = .7; s.P.b([(800, 1230), (1000, 1200), (1360, 1210)], [.5, 2., .4], dry=.6); s.P.ink(); s.pale = .6; s.army(1080, 860, 1360, 6, 26, .3, foot=0.); far_(s, [1060, 1052, 1062, 1048, 1060, 1052, 1062]); hills(s, 1066, ((900, 1300, 90),), .35); s.pale = 1.; GR(s, 1402); end(s, folder, 300, 78)
def digger(s, at, k, flip, seed, who='ahom', a=.9):
    """A man who drives a hoe into the ground."""
    n, f = ((-40, -540), (80, -460)), ((130, -560), (210, -520)); A, B = G(at, k, flip, n), G(at, k, flip, f); d = unit(B - A); e = B + V3(d[0], d[1]) * 230 * k; e = V3(B[0] + (-1 if flip else 1) * 190 * k, B[1] + 330 * k); m = (A + B) / 2
    d = unit(e - A); B = A + d * np.linalg.norm(B - A); f = (f[0], ((-1 if flip else 1) * (B[0] - at[0]) / k - 28, (B[1] - at[1]) / k - 18)); s.part([(e[0] - 24 * k, e[1] - 30 * k, 1), (e[0] + 26 * k, e[1] - 20 * k, 1), (e[0] + 34 * k, e[1] + 46 * k, 1), (e[0] - 30 * k, e[1] + 44 * k, 1)], .5, 2.2, (), .22, 6)
    return one(s, who, at, k, flip, n, f, (('fist', lambda: pl.stick(s, tuple(A - d * 60 * k), tuple((A + B) / 2), 7 * k, .3), 6 * k), ('fist', lambda: pl.stick(s, tuple((A + B) / 2 - d * 4 * k), tuple(e), 7 * k, .3), 6 * k)), (.0, .0), lean=18, step=1.2, tilt=14, sword=False, seed=seed)
def trench(s, x0, x1, y, h=60, seed=3):
    """A trench seen from the side of the diggers: a dark mouth and the thrown-up earth beyond."""
    g = np.random.default_rng(seed); X = np.linspace(x0, x1, 12); s.part([(x0, y, 1), *[(x, y - h * .5 + g.uniform(-6, 6)) for x in X[1:-1]], (x1, y, 1), *[(x, y + h * .5 + g.uniform(-6, 6)) for x in X[-2:0:-1]]], .66, 3., (), .1, 20); s.part([(x0 - 20, y - h * .2, 1), *[(x, y - h * .9 - g.uniform(0, h * .5)) for x in X[1:-1]], (x1 + 20, y - h * .2, 1)], .22, 3., [([(x, y - h), (x + 14, y - h * .4)], [.4, 1.8, .4]) for x in np.arange(x0 + 30, x1 - 30, 44)], .3, 16)
def alaboi_story_3(folder):
    """Ahom soldiers dig a trench in a great hurry, and Lachit Borphukan looks behind him at the road back."""
    s = Scene('alaboi_story_3', 9231); one(s, 'lachit', (420, 1384), 1.0, False, ((-120, -620), (-70, -510)), ((112, -620), (150, -500)), look_back=True, seed=9232); digger(s, (820, 1330), .66, False, 9233); digger(s, (1130, 1340), .66, False, 9234, 'ahom3'); digger(s, (1590, 1330), .62, True, 9235, 'ahom'); trench(s, 700, 1640, 1372, 70)
    s.pale = .6; pl.path(s, [(60, 1130), (120, 1180), (70, 1260), (110, 1400)], 14, 110); earth(s, -40, 260, 1130, 90, True); s.army(1090, 1040, 1560, 9, 24, .4, foot=0., flip=True); far_(s, [1070, 1062, 1074, 1056, 1070, 1062, 1072]); s.pale = 1.; GR(s, 1402); end(s, folder)
def alaboi_truth_1(folder):
    """Ahom soldiers lead Mir Nawab, unhurt, over their trench by a plank."""
    s = Scene('alaboi_truth_1', 9241); one(s, 'nawab', (800, 1296), .90, True, ((-104, -600), (-50, -490)), ((104, -600), (50, -490)), step=.7, tilt=10, seed=9242); s.part([(420, 1290, 1), (1240, 1290, 1), (1240, 1318, 1), (420, 1318, 1)], .24, 3.2, [([(450, 1303), (1200, 1304)], [.4, 1.4, .4])], .26, 8)
    one(s, 'captain', (330, 1384), .94, False, ((-104, -620), (-60, -500)), ((130, -620), (230, -600)), ('open', 'open'), (.1, .0), seed=9243); spearman(s, 'ahom', (1330, 1380), .92, True, seed=9244); s.pale = .95; spearman(s, 'ahom3', (1540, 1370), .88, True, seed=9245); s.pale = 1.; trench(s, 520, 1150, 1366, 80); s.pale = .6; s.army(1100, 900, 1600, 9, 40, .3, foot=.5); far_(s, [1070, 1062, 1074, 1056, 1070, 1062, 1072]); s.pale = 1.; GR(s, 1402); end(s, folder, 320, 81)
def ambers(s, L, seed=1):
    for i, (x, y, k, fl, legs) in enumerate(L): mounted(s, ('amber', 'amber2')[i % 2], (x, y), k, fl, near=((-150, -640), (-176, -760)), hands=(spear_(s, (x, y), k, fl, up_=560, down=300), 'reins'), legs=legs, tone=(.06, .28, .14)[i % 3], hseed=6 + i, seed=seed + i)
def alaboi_truth_2(folder):
    """Ram Singh lifts his arm, and a wide row of riders begins to move."""
    s = Scene('alaboi_truth_2', 9251); mounted(s, 'ramsingh', (960, 1384), .96, False, ((-150, -700), (-110, -860)), ((112, -634), (194, -600)), ('open', 'reins'), (.0, .2), 'walk', .05, 6, tilt=-2, head=dict(mouth=.8), seed=9252); s.pale = .94; ambers(s, ((590, 1330, .70, False, 'walk'), (300, 1300, .62, False, 'walk'), (80, 1270, .54, False, 'walk')), 9253)
    s.pale = .6; s.army(1130, 40, 1000, 14, 90, .3, flags=2, foot=0.); s.pale = 1.; s.dust(1010, 1180, .35); far_(s, [1070, 1062, 1074, 1056, 1070, 1062, 1072]); GR(s, 1398); foot_(s, (1500,)); end(s, folder)
def alaboi_truth_3(folder):
    """Madanavati closes the helmet and rides ahead of everybody."""
    s = Scene('alaboi_truth_3', 9261); mounted(s, 'madana', (960, 1384), .98, False, ((-60, -690), (50, -800)), ((112, -634), (194, -600)), ('open', 'reins'), (.0, .2), 'walk', .06, 6, tilt=-2, seed=9262); s.pale = .92; ambers(s, ((470, 1320, .66, False, 'walk'), (190, 1290, .58, False, 'walk')), 9263); s.pale = .6; earth(s, 1220, 1680, 1140, 110, True); hills(s, 1080, ((1160, 1700, 230),), .4); s.army(1130, 40, 620, 8, 80, .3, flags=1, foot=0.); s.pale = 1.; s.dust(1040, 1180, .3); GR(s, 1398); foot_(s, (60, 1560)); end(s, folder, 300, 84)
def coins(s, x, y, w):
    g = np.random.default_rng(4)
    for i in range(26): a, b_ = x + g.normal() * w * .34, y - abs(g.normal()) * 16; s.part([(a + 13 * math.cos(t), b_ + 7 * math.sin(t)) for t in np.linspace(0, 6.28, 9)[:-1]], .04, 1.6, (), .2, 4, .4 * (i % 3 == 0))
def alaboi_truth_4(folder):
    """Atan Burhagohain stands before the captains and pushes a chest of money back with his foot."""
    s = Scene('alaboi_truth_4', 9271); one(s, 'atan', (560, 1384), 1.02, False, ((-104, -620), (-40, -520)), ((130, -640), (240, -640)), ('open', 'open'), (.1, -.2), feet=((-60, 0), (190, -110)), tilt=4, seed=9272); coins(s, 890, 1246, 130); pl.chest(s, 890, 1390, 150, 146, True)
    n, f = ((-90, -590), (70, -560)), ((100, -590), (-50, -540)); [one(s, w, (x, y), k, True, n, f, ('open', 'open'), (.0, .0), seed=9273 + i) for i, (x, y, k, w) in enumerate(((1180, 1384, .96, 'captain'), (1370, 1370, .92, 'captain2'), (1540, 1376, .94, 'captain')))]; s.pale = .7; hall(s, (60, 1000, 1590)); river(s, 1090, 1210, .5); hills(s, 1090, ((120, 720, 170),), .4); s.pale = 1.; GR(s, 1400); end(s, folder)


# ---------------------------------------------------------------- Saraighat
def saraighat_story_1(folder):
    """Great Mughal ships with guns in front come up the river side by side, and a small boat turns round."""
    s = Scene('saraighat_story_1', 9311); warboat(s, 1230, 1360, 640, False, 5, .27, seed=9312); mughalship(s, 420, 1250, 700, False, .2, 5, 4, 9313); s.pale = .8; mughalship(s, 900, 1130, 480, False, .2, 5, 3, 9314); s.pale = .6; mughalship(s, 190, 1060, 330, False, .2, 4, 0, 9315); s.pale = 1.; river(s, 1010, 1410, .8); hills(s, 1010, ((-60, 380, 330), (1120, 1700, 400)), .5); end(s, folder)
def window(s, x, y, w, h, view):
    """A wide window between bamboo posts; view(): what lies outside."""
    [s.part(q, .14, 3., (), .26, 10) for q in (pl.box(x - w / 2 - 30, y - h - 34, x + w / 2 + 30, y - h), pl.box(x - w / 2 - 30, y, x + w / 2 + 30, y + 30), pl.box(x - w / 2 - 26, y - h, x - w / 2, y), pl.box(x + w / 2, y - h, x + w / 2 + 26, y))]; within(s, (s.x > x - w / 2) & (s.x < x + w / 2) & (s.y > y - h) & (s.y < y), view)
def matwall(s, hole, y0=300, y1=1330):
    """A wall of upright canes between two beams."""
    x, y, w, h = hole; draw = lambda: ([s.P.b([(x + s.g.uniform(-3, 3), y0 + 30), (x + s.g.uniform(-3, 3), y1)], [.4, 1.7, .4], dry=.5, tone=.45 * s.pale) for x in np.arange(60, 1600, 46)], s.P.ink())
    within(s, ~((s.x > x - w / 2 - 20) & (s.x < x + w / 2 + 20) & (s.y > y - h - 30) & (s.y < y + 26)), draw); [s.part(pl.box(30, y, 1610, y + 24), .14, 2.4, (), .22, 8) for y in (y0, y1 - 90)]
def saraighat_story_2(folder):
    """Lachit Borphukan lies on a bed at the window of the gatehouse and lifts himself on one elbow."""
    s = Scene('saraighat_story_2', 9321); at = (560, 1236); one(s, 'ill', at, .96, False, ((-150, -190), (-190, -40)), ((130, -300), (210, -340)), ('open', 'open'), (.0, .0), pose='sit', lean=-14, tilt=-2, behind=None, seed=9322)
    pl.bolster(s, 340, 1236, 80, 120, .08); s.part(pl.box(230, 1236, 1000, 1272), .24, 3.2, (), .26, 10); [s.part(pl.box(x - 14, 1272, x + 14, 1390), .3, 2.8, (), .26, 8) for x in (270, 960)]
    view = lambda: ([farboat(s, x, y, l, True) for x, y, l in ((1130, 900, 200), (1330, 850, 170), (1450, 960, 230))], [mughalship(s, x, 800, l, True, .2, 4, 0) for x, l in ((1500, 170),)], river(s, 780, 1010, .8), hills(s, 780, ((960, 1240, 150), (1320, 1620, 180)), .5)); s.pale = .9; window(s, 1260, 1010, 560, 460, view); s.pale = .6; matwall(s, (1260, 1010, 560, 460)); s.pale = 1.; GR(s, 1398); end(s, folder)
def saraighat_story_3(folder):
    """Lachit Borphukan puts his feet on the floor, and two men take him under the arms."""
    s = Scene('saraighat_story_3', 9331); one(s, 'ahom', (500, 1388), .98, False, ((-60, -640), (60, -600)), ((130, -640), (210, -640)), ('open', 'open'), (.0, .0), lean=5, tilt=4, seed=9332); one(s, 'ill', (720, 1384), .98, False, ((-150, -690), (-240, -650)), ((140, -700), (240, -680)), ('open', 'open'), (.1, .0), lean=5, step=.6, tilt=8, seed=9333); one(s, 'ahom2', (960, 1388), .96, True, ((-60, -640), (70, -590)), ((130, -640), (190, -620)), ('open', 'open'), (.0, .0), lean=4, tilt=6, seed=9334)
    s.pale = .9; s.part(pl.box(60, 1230, 420, 1266), .24, 3., (), .26, 10); [s.part(pl.box(x - 13, 1266, x + 13, 1380), .3, 2.6, (), .26, 8) for x in (90, 390)]; pl.bolster(s, 140, 1230, 66, 100, .08); view = lambda: ([farboat(s, x, y, l) for x, y, l in ((1190, 850, 150), (1340, 850, 150), (1490, 852, 150), (1240, 910, 170), (1430, 912, 170), (1200, 980, 190), (1430, 984, 190))], river(s, 790, 1010, .8), hills(s, 790, ((1060, 1360, 140), (1380, 1660, 170)), .5)); window(s, 1330, 1010, 470, 460, view); s.pale = .6; matwall(s, (1330, 1010, 470, 460)); s.pale = 1.; GR(s, 1398); end(s, folder)
def swimmer(s, at, k, flip, seed, arm=((140, -700), (240, -760))):
    """A man in the river up to his chest; at: where the water meets him."""
    x, y = at; w = y + 7 * k * np.sin(s.x / 23.) + 5 * k * np.sin(s.x / 9.); within(s, s.y < w, lambda: one(s, 'ahom', (x, y + 600 * k), k, flip, ((-130, -650), (-190, -700)), arm, ('open', 'open'), (.0, .0), head=dict(mouth=.8), seed=seed))
    for q, a in ((0, 200), (26, 260), (54, 190)): s.P.b([(x - a * k, y + q * k + 6), (x - a * .4 * k, y + q * k - 5), (x + a * .3 * k, y + q * k + 7), (x + a * k, y + q * k)], [.4, 3. - q / 27, .5], dry=.4, tone=.8 * s.pale)
    s.P.ink()
def saraighat_truth_1(folder):
    """Lachit Borphukan, a blanket round him, pushes an oarsman into the water with the flat of his sword, and another holds out a pole to him."""
    s = Scene('saraighat_truth_1', 9341); at = (900, 1170); k = .82; f = ((140, -560), (240, -500)); c = G(at, k, False, f, .1); swimmer(s, (1400, 1320), .56, True, 9342, ((140, -700), (240, -770)))
    q = (560, 1180); j, g_ = ((40, -520), (150, -470)), ((130, -560), (230, -430)); A, B = G(q, .70, False, j), G(q, .70, False, g_); d = unit(V3(1240, 1300) - A); B = A + d * np.linalg.norm(B - A); w = B - V3(*q); g_ = (g_[0], (w[0] / .70 - 24, w[1] / .70 - 24)); P = lambda u: tuple(A + d * u); m = 250; h2 = np.linalg.norm(B - A) / 2; pl.stick(s, P(m), (1240, 1300), 7, .3)
    X = lambda t: 560 + 1500 * (t - .5); up = sp([(X(-.02), 960), (X(.10), 1080), (X(.3), 1130), (X(.62), 1130), (X(.80), 1110), (X(.92), 1086)], 60); s.part([(*up[0], 1), *map(tuple, up[8:-4:8]), (*up[-1], 1), (X(.95), 1100, 1), (X(.90), 1270, 1), (X(.5), 1284), (X(.0), 1270, 1)], .36, 3.6, [([(X(.0), 1110 + 44 * i), (X(.5), 1170 + 32 * i), (X(.91), 1130 + 42 * i)], [.5, 2., .5]) for i in range(3)], .3, 40)
    one(s, 'ahom3', q, .70, False, j, g_, (('fist', lambda: pl.stick(s, P(-90), P(h2), 7, .3), 5), ('fist', lambda: pl.stick(s, P(h2 - 4), P(m + 6), 7, .3), 5)), (.0, .0), lean=12, tilt=10, seed=9343)
    one(s, 'ill', at, k, False, ((-104, -600), (-30, -510)), f, ('open', ('fist', lambda: straight(s, tuple(c), .22, 420, .9, .8, True), 6)), (.1, .1), lean=4, tilt=8, seed=9344); s.pale = .95; [one(s, 'ahom', (x, 1190), .52, False, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', seed=9345 + i) for i, x in enumerate((130, 290))]
    s.pale = .7; [farboat(s, x, yy, l, fl) for x, yy, l, fl in ((1350, 1090, 330, True), (300, 1040, 230, True), (980, 1010, 220, True))]; s.pale = 1.; river(s, 980, 1420, .8); hills(s, 980, ((-60, 500, 220), (1100, 1700, 280)), .45); end(s, folder)
def saraighat_truth_2(folder):
    """Seven small boats go straight at the great ships, and behind them the whole fleet turns round."""
    s = Scene('saraighat_truth_2', 9351); x, y = 560, 1360; warboat(s, x, y, 860, False, 5, .32, seed=9353); one(s, 'ill', (800, 1322), .44, False, ((-104, -600), (-60, -500)), ((130, -640), (250, -650)), ('open', 'point'), (.1, .0), seed=9352); s.pale = .9; warboat(s, 250, 1230, 420, False, 5, .17, seed=9360, flag=0); warboat(s, 760, 1210, 400, False, 5, .16, seed=9366, flag=0); s.pale = .75; [farboat(s, a, b_, l) for a, b_, l in ((180, 1130, 230), (480, 1120, 220), (760, 1100, 200), (130, 1070, 170))]
    s.pale = .9; mughalship(s, 1330, 1200, 560, True, .2, 5, 4, 9371); s.pale = .7; mughalship(s, 1080, 1070, 330, True, .2, 4, 0, 9374); mughalship(s, 1530, 1060, 300, True, .2, 4, 0, 9375); s.pale = 1.; river(s, 1000, 1420, .8); hills(s, 1000, ((-60, 420, 260), (560, 900, 120), (1180, 1700, 300)), .45); end(s, folder)
def saraighat_truth_3(folder):
    """Lachit Borphukan holds back the arm of an archer while the great army marches away."""
    s = Scene('saraighat_truth_3', 9361); a, b_ = (420, 1384), (820, 1384); f = ((140, -620), (280, -610)); one(s, 'lachit', a, 1.02, False, ((-104, -620), (-50, -510)), f, ('open', 'open'), (.1, .0), tilt=4, seed=9362); j = ((140, -640), (250, -650)); one(s, 'ahom', b_, .96, False, ((-120, -640), (-60, -560)), j, ('open', held(s, b_, .96, False, j, 640)), (.1, .0), look_back=True, seed=9363)
    s.pale = .7; mounted(s, 'ramsingh', (1440, 1200), .34, False, legs='walk', tone=.1, seed=9364); s.army(1180, 1040, 1620, 9, 80, .4, flags=2, foot=.4); s.pale = .6; pl.path(s, [(1640, 1090), (1400, 1120), (1250, 1180), (1180, 1290)], 14, 120); hills(s, 1080, ((900, 1300, 150), (1260, 1700, 210)), .4); river(s, 1080, 1130, .4); s.pale = 1.; GR(s, 1400); foot_(s, (70, 1500)); end(s, folder)
def saraighat_truth_4(folder):
    """An old rower puts a garland on an empty boat."""
    s = Scene('saraighat_truth_4', 9371); at = (560, 1384); k = .98; f = ((140, -560), (260, -500)); n = ((-20, -560), (150, -480)); c = G(at, k, False, f); q = sp([(c[0] - 6, c[1] + 16), (c[0] - 26, c[1] + 110), (c[0] + 20, c[1] + 230), (c[0] + 90, c[1] + 262), (c[0] + 140, c[1] + 200), (c[0] + 120, c[1] + 110)], 19)
    for i, p in enumerate(q): s.part([(p[0] + 16 * (1 + .16 * math.cos(6 * t)) * math.cos(t), p[1] + 16 * (1 + .16 * math.cos(6 * t)) * math.sin(t)) for t in np.linspace(0, 6.2832, 25)[:-1]], .02, 1.8, [([(p[0] - 5, p[1] - 4), (p[0] + 5, p[1] + 3)], 1.2)], .16, 5, .75 * (i % 3 != 2))
    one(s, 'oldrower', at, k, False, n, f, ('open', 'open'), (.0, .0), lean=10, tilt=18, seed=9372); X = lambda t: 1330 - 900 * (t - .5); s.part([(X(1.06), 970, 1), (X(1.0), 1000), (X(.9), 1070), (X(.5), 1130), (X(.1), 1120), (X(-.1), 1100, 1), (X(-.1), 1300, 1), (X(.4), 1320), (X(.9), 1300, 1), (X(1.02), 1120)], .30, 3.6, [([(X(1.0), 1060 + 50 * i), (X(.5), 1170 + 38 * i), (X(-.1), 1150 + 40 * i)], [.5, 2., .5]) for i in range(3)], .3, 40); s.part([(X(.98), 1010, 1), (X(.88), 1064), (X(.5), 1116), (X(.1), 1106), (X(-.1), 1086, 1), (X(-.1), 1100, 1), (X(.1), 1120), (X(.5), 1130), (X(.9), 1076, 1)], .5, 2., (), .1, 6)
    river(s, 1080, 1330, .7); hills(s, 1080, ((-60, 460, 170), (700, 1200, 130), (1160, 1700, 200)), .45); within(s, s.y < 1080, lambda: s.glow(1090, 1070, 300, .5)); GR(s, 1400); foot_(s, (70, 900)); end(s, folder)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
