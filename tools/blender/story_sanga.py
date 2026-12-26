#!/usr/bin/env python3
"""Story drawings of Maharana Sangram Singh, called Sanga: Khatoli, Dholpur, Gagron, Bayana, Khanwa (1517-1527).

    OVER=1.5 python3 tools/blender/story_sanga.py <folder> <names…>

No likeness of his time is known. What the histories tell is kept: strong, one eye closed for ever, after Khatoli the left arm lost, the sleeve pinned up. His left side is seen when he looks to the left (flip)."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, thick, unit, band, V3
from story_drawings import RIDGE, WHO, within, town, cart, bed, stool
from story_ancient import one, held, clad, onelephant, topknot, turban, shawl, halls
from story_early import furcap, oillamp
from story_akbar import GR, foot_, end, bank, bread, bundle, cityline
from story_prithviraj import mounted, saddle, hillfort, sleeper
from story_hammir import frame, far_, spearman, lowtable, ranthambore, opening


# ---------------------------------------------------------------- people
SF = dict(nose=.3, hook=.6, brow=.9, chin=.8, jaw=.7, eye=.5, mature=.7, skin=-.3)
WHO.update(
    sanga=dict(coat=.03, skirt=.02, plain=True, sash=.5, belt=True, braids=False, head=dict(hat='wound', moustache='up', saffron=.5, tone=0., face=dict(SF))),
    sanga_mail=dict(coat=.22, mail=True, skirt=.03, sash=.5, belt=True, head=dict(hat='wound', moustache='up', saffron=.5, tone=0., face=dict(SF))),
    ibrahim=dict(coat=.24, mail=True, skirt=.10, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='helmet_wound', moustache='thin', beard='short', tone=.04, face=dict(nose=.5, hook=.1, brow=.4, chin=.2, jaw=-.5, mature=-.6, skin=-.2))),
    afghan=dict(coat=.20, skirt=.12, plain=True, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='helmet_wound', moustache='down', beard='short', tone=.12, face=dict(skin=.0))),
    lodi=dict(coat=.10, skirt=.06, pattern=(44, .9), boots=True, braids=False, sash=.0, head=dict(hat='bare', moustache=None, face=dict(nose=.2, hook=.1, brow=-.2, chin=.1, jaw=-.6, mature=-1., skin=-.3))),
    healer=dict(coat=.02, skirt=.02, plain=True, sash=.0, braids=False, head=dict(hat='wound', moustache='down', beard='short', age=1, tone=.03, face=dict(nose=.7, hook=.4, brow=.1, chin=.1, jaw=-.7, mature=.8, skin=.3))),
    noble1=dict(coat=.03, skirt=.02, plain=True, sash=.0, belt=True, sword=True, braids=False, head=dict(hat='wound', moustache='up', age=1, tone=.08, face=dict(nose=.4, hook=.5, brow=.5, chin=.4, jaw=.2, mature=.9, skin=.1))),
    noble2=dict(coat=.08, skirt=.04, sash=.0, belt=True, sword=True, head=dict(hat='wound', moustache='down', tone=.16, face=dict(nose=.1, hook=.1, brow=.4, chin=.3, jaw=1., mature=.3, skin=.3))),
    makhan=dict(coat=.22, skirt=.14, plain=True, boots=True, braids=False, sash=.0, belt=True, head=dict(hat='wound', moustache='down', beard='short', tone=.10, face=dict(nose=.2, hook=.0, brow=.9, chin=.2, jaw=1., mature=.6, skin=.2))),
    maruf=dict(coat=.10, skirt=.06, pattern=(46, .9), boots=True, braids=False, sash=.0, head=dict(hat='wound', moustache='thin', beard='full', tone=.03, face=dict(nose=.8, hook=.6, brow=.0, chin=-.2, jaw=-.9, mature=.7, skin=-.1))),
    husain=dict(coat=.34, skirt=.26, plain=True, boots=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', beard='short', age=1, tone=.05, face=dict(nose=.4, hook=.8, brow=.3, chin=.1, jaw=.1, mature=1., skin=-.3))),
    drummer=dict(coat=.08, skirt=.05, plain=True, sash=.0, braids=False, head=dict(hat='wound', moustache='down', tone=.05, face=dict(skin=.4))),
    daulat=dict(coat=.14, skirt=.08, pattern=(46, .9), boots=True, braids=False, sash=.0, belt=True, sword=True, head=dict(hat='wound', moustache='down', beard='full', age=1, tone=.04, face=dict(nose=.3, hook=.2, brow=.7, chin=.2, jaw=1.2, mature=.9, skin=-.2))),
    courier=dict(coat=.16, skirt=.12, plain=True, boots=True, braids=False, belt=True, head=dict(hat=furcap, moustache='thin', tone=.14, face=dict(nose=-.3, brow=.0, jaw=.6, mature=-.7, skin=.0))),
    medini=dict(coat=.12, skirt=.08, sash=.0, head=dict(hat='wound', moustache='up', beard=None, tone=.20, face=dict(nose=.0, hook=.3, brow=.6, chin=.6, jaw=.9, thick=.9, mature=.5, skin=.3))),
    mahmud=dict(coat=.14, mail=True, skirt=.05, pattern=(40, 1.), boots=True, braids=False, sash=.4, belt=True, head=dict(hat='wound', moustache='thin', beard='short', tone=0., face=dict(nose=.6, hook=.2, brow=.1, chin=.3, jaw=-1., mature=.0, skin=-.4))),
    mahmud_court=dict(coat=.08, skirt=.05, pattern=(40, 1.), boots=True, braids=False, sash=.4, head=dict(hat='wound', moustache='thin', beard='short', tone=0., face=dict(nose=.6, hook=.2, brow=.1, chin=.3, jaw=-1., mature=.0, skin=-.4))),
    gujarati=dict(coat=.12, skirt=.08, plain=True, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', tone=.10, face=dict(skin=.2))),
    gujgeneral=dict(coat=.30, skirt=.22, plain=True, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', beard='short', age=1, tone=.10, face=dict(nose=.1, hook=.4, brow=.6, chin=.1, jaw=.4, mature=.8, skin=.3))),
    babur=dict(coat=.12, skirt=.08, pattern=(50, 1.), boots=True, braids=False, sash=.4, belt=True, head=dict(hat='wound', moustache='thin', beard='short', tone=.0, face=dict(nose=.3, hook=-.1, brow=-.1, chin=.2, jaw=-.7, eye=-.3, mature=.3, skin=-.6))),
    turani=dict(coat=.18, skirt=.12, plain=True, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='helmet', moustache='thin', beard='short', face=dict(skin=-.2))),
    turani2=dict(coat=.08, skirt=.05, plain=True, boots=True, belt=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', tone=.14, face=dict(skin=-.1))),
    hasan=dict(coat=.30, skirt=.20, plain=True, boots=True, belt=True, sword=True, braids=False, sash=.0, head=dict(hat='wound', moustache='down', beard='short', tone=.05, face=dict(nose=.2, hook=.3, brow=.7, chin=.5, jaw=1.1, mature=.4, skin=.3))),
    mlodi=dict(coat=.12, skirt=.06, pattern=(44, .9), boots=True, braids=False, sash=.0, head=dict(hat='wound', moustache='thin', beard=None, tone=.02, face=dict(nose=.4, hook=.0, brow=.1, chin=.1, jaw=-.7, mature=-.7, skin=-.2))),
    ajja=dict(coat=.22, mail=True, skirt=.05, sash=.5, belt=True, head=dict(hat='wound', moustache='up', age=1, tone=.10, face=dict(nose=.2, hook=.4, brow=.6, chin=.6, jaw=.4, mature=.8, skin=.2))),
    bearer=dict(dress='dhoti', skirt=.05, jewel=False, head=dict(hat='wound', moustache='down', tone=.05, face=dict(skin=.5))))


# ---------------------------------------------------------------- things
def pinned(near=False, tone=.03):
    """The empty sleeve, folded up and pinned."""
    d = -1 if near else 1
    def draw(H, up, k, lw):
        s = draw.s; p = lambda *q: [up((d * x, y) + tuple(c)) for x, y, *c in q]
        s.part(p((46, -806, 1), (84, -800), (106, -758), (112, -700), (106, -640, 1), (84, -628), (62, -636, 1), (54, -700), (50, -760)), tone, lw, [(p((66, -790), (84, -720), (80, -640)), [.4, 2., .4]), (p((60, -664), (84, -654), (108, -668)), [.5, 2.2, .5]), (p((64, -682), (86, -676), (108, -690)), [.4, 1.6, .4])], .24, 14 * k, 0, H); H.f(p((80, -672), (92, -668)), [2.2, 2.2]); H.ink()
    return draw
def sanga(s, at, k, flip=False, arm=((-104, -620), (10, -510)), hand='open', turn=.1, who='sanga', **z):
    """Maharana Sanga after Khatoli: the right arm and an empty sleeve. arm is given in his own points as for near or, with flip, for far."""
    t = .22 if who.endswith('mail') else .03
    if flip: h = dict(face=dict(SF, shut=1), **z.pop('head', {})); return one(s, who, at, k, True, None, arm, (None, hand), (0, turn), front=pinned(True, t), head=h, **z)
    return one(s, who, at, k, False, arm, None, (hand, None), (turn, 0), over=pinned(False, t), **z)
def sangarides(s, at, k, flip=False, arm=((-108, -622), (60, -590)), hand='reins', turn=.0, legs='stand', tone=.04, hseed=6, who='sanga_mail', **z):
    """Maharana Sanga on his horse. hand: reins, open, or a drawn sword."""
    x, y = at; t = .22 if who.endswith('mail') else .03; q = {**WHO[who], **z}; q['head'] = {**WHO[who]['head'], **z.get('head', {})}; q.pop('sword', None); q['front' if flip else 'over'] = pinned(flip, t); q = clad(s, q); w = saddle(at, k, flip); lean = q.pop('lean', 0.)
    if flip: q['head']['face'] = dict(SF, shut=1)
    s.rider(s.at(x - 460 * k * (-1 if flip else 1), y - 960 * k, k, 0, flip), k, flip, lean, near=None if flip else arm, far=arm if flip else None, hands=(None, hand) if flip else (hand, None), turns=(turn, turn), **q); s.horse((x, y), k, flip, legs=legs, tone=tone, seed=hseed, reins=w(*(arm[1] if hand == 'reins' else (70, -540))))
def drawn(s, c, a, l=330, k=1.):
    """A drawn sword from the hand c in the direction a (0: right, -90 degrees: up)."""
    d = V3(math.cos(a), math.sin(a)); n = V3(-d[1], d[0]); c = V3(*c); q = lambda t, w: tuple(c + d * t * k + n * w * k)
    def go():
        s.part([(*q(-34, -7), 1), (*q(-44, 0), 1), (*q(-34, 7), 1), (*q(24, 6), 1), (*q(24, -6), 1)], .5, 2., (), .2, 4); s.part([(*q(22, -24), 1), (*q(32, -24), 1), (*q(32, 24), 1), (*q(22, 24), 1)], .4, 2., (), .2, 4)
        s.part([(*q(32, -9), 1), q(l * .6, -9), (*q(l, 2), 1), q(l * .7, 11), (*q(32, 9), 1)], .03, 2.6, [([q(44, 0), q(l * .8, 2)], [.4, 1.2, .3])], .2, 5)
    return go
def armed(s, at, k, flip, p, a, l=360):
    """The hand p of one() with a drawn sword."""
    d = -1 if flip else 1; return ('fist', drawn(s, (at[0] + d * p[0] * k, at[1] + p[1] * k), a if not flip else math.pi - a, l, k), 6 * k)
def chain(s, a, c, sag=30, r=13):
    """Iron links between two carts."""
    a, c = V3(*a), V3(*c); n = max(4, int(np.linalg.norm(c - a) / (r * 1.5))); e = np.linspace(0, 6.3, 16)
    for i in range(n):
        t = (i + .5) / n; p = a + (c - a) * t + (0, sag * 4 * t * (1 - t)); g = math.atan2(c[1] - a[1] + sag * 4 * (1 - 2 * t), c[0] - a[0]); w, h = r, r * (.62 if i % 2 else .22); q = np.stack([w * np.cos(e), h * np.sin(e)], 1); R = np.array([[math.cos(g), math.sin(g)], [-math.sin(g), math.cos(g)]]); s.P.b((q @ R + p)[::2], [2.4 * r / 13] * 3, dry=0.)
    s.P.ink()
def wagon(s, x, y, k=1., flip=False): cart(s, x, y, k, flip, 0, 0, 5)
def matchlock(s, a, c, w=7.):
    """A long gun from the butt a to the mouth c, the burning cord wound about its stock."""
    a, c = V3(*a), V3(*c); d = unit(c - a); n = V3(-d[1], d[0]); n = n if n[1] > 0 else -n; L = np.linalg.norm(c - a); q = lambda t, h: tuple(a + d * L * t + n * h * w)
    s.part([(*q(0, -.6), 1), (*q(.02, 3.4), 1), q(.14, 2.2), q(.24, 1.6), (*q(.72, 1.1), 1), (*q(.72, -.2), 1), q(.2, -.6)], .5, 2.8, [([q(.02, 1.4), q(.2, .8), q(.6, .5)], [.4, 1.4, .3])], .26, 5); s.part([(*q(.16, -1.2), 1), (*q(1, -.9), 1), (*q(1, .4), 1), (*q(.16, .4), 1)], .72, 2.4, [([q(.2, -.7), q(.96, -.5)], [.3, 1., .3])], .2, 4); [s.P.b([q(t, -1.3), q(t, 1.3)], 2., dry=0.) for t in (.36, .52, .68)]; s.P.ink()
def carpet_(s): pl.carpet(s, 40, 1600, 1310, 1412, .05)
def grass_(s, x0, x1, y, h, n=70, seed=2):
    """Tall dry grass."""
    g = np.random.RandomState(seed)
    for x in np.linspace(x0, x1, n): a, l = g.uniform(-.3, .3), h * g.uniform(.6, 1.1); X = x + g.uniform(-12, 12); s.P.b([(X, y), (X + a * l * .4, y - l * .6), (X + a * l, y - l)], [2.6, 2., .3], dry=.3, tone=.8 * s.pale)
    s.P.ink()
def tentwall(s, x0=-20, x1=1660, y0=230, y1=1300):
    """Inside a tent: cloth in long folds under a tongued border."""
    pl.valance(s, x0, x1, y0, 90, None, .1); [s.P.b([(x, y0 + 100), (x + 5, y1)], [.4, 2., .4], dry=.4, tone=.4 * s.pale) for x in np.linspace(x0 + 90, x1 - 90, 9)]; s.P.ink()
def rajputs(s, L, seed=1):
    """Riders in a row: (x, y, k, flip, legs)."""
    for i, (x, y, k, fl, legs) in enumerate(L): mounted(s, ('mewar_mail', 'mewar')[i % 2], (x, y), k, fl, near=((-150, -640), (-176, -760)), hands=(('fist', spear(s, (x, y), k, fl, (-176, -760)), 5), 'reins'), legs=legs, tone=(.05, .28, .14)[i % 3], hseed=6 + i, seed=seed + i, shield=False)
def spear(s, at, k, flip, p, up_=620, down=260, lean=.06): h = V3(*saddle(at, k, flip)(*p)); d = -1 if flip else 1; m = .755 * k; return lambda: s.spear(tuple(h + V3(d * lean * up_, -up_) * m), tuple(h + V3(-d * lean * down, down) * m), 5 * m, 90 * m)


# ---------------------------------------------------------------- Khatoli
def khatoli_story_1(folder):
    """Maharana Sanga sits straight in the saddle and turns his face with the one closed eye to us."""
    s = Scene('khatoli_story_1', 4001); mounted(s, 'sanga_mail', (780, 1384), 1.08, True, near=((-108, -622), (20, -580)), hands=('open', 'reins'), legs='stand', tone=.05, hseed=6, head=dict(face=dict(SF, mature=.4, shut=1)), seed=4002); s.pale = .6; s.army(1130, 1080, 1600, 7, 90, .26, flags=1, foot=0., flip=True); far_(s, [1060, 1056, 1062, 1054, 1060, 1056, 1062]); GR(s, 1394); foot_(s, (60, 200, 1590)); end(s, folder, 360, 71)
def khatoli_story_2(folder):
    """Ibrahim Lodi rides in front of his Afghan nobles, and dust rises behind them."""
    s = Scene('khatoli_story_2', 4011); mounted(s, 'ibrahim', (1010, 1384), .98, False, near=((-108, -622), (10, -590)), hands=('open', 'reins'), legs='walk', tone=.32, hseed=8, seed=4012); s.pale = .9
    for i, (x, y, k) in enumerate(((480, 1340, .74), (180, 1290, .62))): mounted(s, ('afghan', 'makhan')[i], (x, y), k, False, near=((-150, -640), (-176, -760)), hands=(('fist', spear(s, (x, y), k, False, (-176, -760)), 5), 'reins'), legs='walk', tone=.06 + .1 * i, hseed=6 + i, seed=4013 + i)
    s.pale = .6; s.army(1140, 40, 900, 12, 110, .28, flags=2, foot=.0); s.pale = 1.; s.dust(1000, 1180, .28); far_(s, [1060, 1056, 1062, 1054, 1060, 1056, 1062]); GR(s, 1394); foot_(s, (60, 1590)); end(s, folder)
def khatoli_story_3(folder):
    """Maharana Sanga pulls his belt tight round the saddle bow, and his riders do the same."""
    s = Scene('khatoli_story_3', 4021)
    for i, (w, x, y, k, t) in enumerate((('sanga_mail', 480, 1384, 1.0, .05), ('mewar_mail', 1120, 1340, .76, .26), ('mewar', 1420, 1300, .62, .12))):
        f = saddle((x, y), k); s.pale = 1. - .08 * i
        mounted(s, w, (x, y), k, False, near=((-96, -640), (32, -566)), far=((130, -640), (150, -536)), hands=(('fist', lambda f=f, k=k: pl.rope(s, [f(8, -548), f(60, -546), f(106, -516)], 7. * k, .06), 6 * k), ('fist', lambda f=f, k=k: pl.rope(s, [f(106, -516), f(150, -502), f(178, -462), f(186, -392)], 7. * k, .06), 6 * k)), turns=(.1, .2), legs='stand', tone=t, hseed=6 + i, reins=False, head=dict(face=dict(SF, mature=.4)) if not i else {}, tilt=14, lean=4, seed=4022 + i)
    s.pale = .6; s.army(1110, 60, 1580, 16, 60, .3, flags=3, foot=.4, flip=True); far_(s, [1050, 1046, 1052, 1044, 1050, 1046, 1052]); GR(s, 1394); foot_(s, (60, 860, 1590)); end(s, folder)
def khatoli_truth_1(folder):
    """A young Lodi prince sits by a camp fire with his hands free, and an older Rajput holds out a blanket to him."""
    s = Scene('khatoli_truth_1', 4031); k = 1.02; one(s, 'lodi', (420, 1360), k, False, ((-104, -250), (0, -190)), ((112, -260), (180, -190)), pose='sit', tilt=-10, seed=4032); at = (1120, 1384); c = (at[0] - 210 * k, at[1] - 560 * k)
    one(s, 'noble1', at, k, True, ((-20, -620), (170, -590)), ((130, -610), (240, -580)), ('open', 'open'), (.1, .1), sword=False, lean=4, tilt=10, seed=4033); s.part([(c[0] - 90, c[1] - 16, 1), (c[0] + 60, c[1] - 24, 1), (c[0] + 74, c[1] + 60), (c[0] + 66, c[1] + 150, 1), (c[0] + 10, c[1] + 136), (c[0] - 50, c[1] + 156), (c[0] - 98, c[1] + 140, 1), (c[0] - 106, c[1] + 60)], .16, 3.2, [([(c[0] - 50 + 40 * i, c[1] - 10), (c[0] - 58 + 42 * i, c[1] + 136)], [.4, 2., .4]) for i in range(3)], .28, 18, 0, deco=lambda: band(s.P, [(c[0] - 98, c[1] + 122), (c[0] - 20, c[1] + 122), (c[0] + 66, c[1] + 132)], 8, 14, m='leaf'))
    pl.fire(s, (760, 1384), 1.1); s.pale = .7; s.horse((1420, 1180), .34, True, legs='stand', tone=.1, seed=6); one(s, 'mewar', (1260, 1190), .30, True, ((-104, -250), (0, -190)), pose='sit', seed=4034); s.pale = 1.; s.night(.46, 1120, (250, 250, 46), 40, [(760, 1240, 280)]); far_(s, [1060, 1056, 1062, 1054, 1060, 1056, 1062]); GR(s, 1396); end(s, folder)
def khatoli_truth_2(folder):
    """By lamplight a healer washes his hands, and Maharana Sanga, a clean cloth round his shoulder, looks at the roof of the tent and says nothing."""
    s = Scene('khatoli_truth_2', 4041); k = 1.02; c = (1230 - 226 * k, 1350 - 236 * k)
    s.part([(c[0] - 120, c[1] + 6, 1), (c[0], c[1] + 18), (c[0] + 120, c[1] + 6, 1), (c[0] + 84, c[1] + 84), (c[0] + 44, c[1] + 110, 1), (c[0] - 44, c[1] + 110, 1), (c[0] - 84, c[1] + 84)], .34, 3., [([(c[0] - 112, c[1] + 28), (c[0], c[1] + 42), (c[0] + 112, c[1] + 28)], 1.4)], .3, 18); s.part([(c[0] - 44, c[1] + 110, 1), (c[0] + 44, c[1] + 110, 1), (c[0] + 26, c[1] + 160), (c[0] + 60, 1388, 1), (c[0] - 60, 1388, 1), (c[0] - 26, c[1] + 160)], .26, 3., (), .3, 14)
    one(s, 'healer', (1230, 1350), k, True, ((40, -350), (196, -262)), ((160, -360), (240, -266)), ('open', 'open'), (.5, .5), pose='kneel', lean=10, tilt=18, seed=4042)
    one(s, 'sanga', (430, 1300), k, False, ((-120, -270), (-40, -190)), None, ('open', None), pose='sit', lean=-8, tilt=-24, over=shawl(.0), sword=False, belt=False, seed=4043); pl.bolster(s, 170, 1290, 210, 280, .14, saffron=.0); pl.seat(s, 420, 1392, 660, 90, back=False); pl.lamp(s, 745, 1390, 380)
    s.pale = .34; s.talwar((1545, 760), 1.75, 440, 1.2); s.pale = .7; tentwall(s); s.pale = 1.; s.glow(745, 990, 330, .7); GR(s, 1400); end(s, folder)
def khatoli_truth_3(folder):
    """A grey noble takes the hand of Maharana Sanga, who sits on the bare floor, and points to the empty throne."""
    s = Scene('khatoli_truth_3', 4051); k = 1.04; sanga(s, (400, 1384), k, False, ((-32, -225), (104, -320)), 'open', -.1, pose='sit', tilt=-8, sword=False, seed=4052); one(s, 'noble1', (830, 1384), 1.02, True, ((-90, -690), (-215, -640)), ((205, -565), (270, -430)), ('open', 'open'), (.0, .0), lean=24, tilt=4, sword=False, seed=4053)
    s.pale = .9; pl.umbrella(s, 1330, 420, 1010, 180, saffron=.0); pl.bolster(s, 1330, 1130, 250, 130, .06, saffron=.4); pl.seat(s, 1330, 1384, 420, 250); s.pale = .75; one(s, 'noble2', (150, 1330), .74, False, tilt=14, sword=True, seed=4054); s.pale = .6; halls(s, (60, 640, 1090, 1580)); s.pale = 1.; GR(s, 1398); end(s, folder)


# ---------------------------------------------------------------- Dholpur
def dholpur_story_1(folder):
    """Ibrahim Lodi points at three generals with three angry fingers, and they look at the floor."""
    s = Scene('dholpur_story_1', 4061); one(s, 'ibrahim', (330, 1384), 1.06, False, ((-120, -620), (-120, -480)), ((130, -680), (250, -700)), ('fist', 'point'), (.1, .0), tilt=4, seed=4062)
    for i, (w, x, y, k) in enumerate((('makhan', 850, 1376, .98), ('husain', 1160, 1384, 1.0), ('maruf', 1460, 1372, .96))): one(s, w, (x, y), k, True, ((-90, -600), (30, -500)), ((112, -600), (20, -480)), tilt=24, seed=4063 + i)
    pl.carpet(s, 40, 1600, 1310, 1412, .05); s.pale = .7; tentwall(s, y1=1290); s.pale = 1.; end(s, folder)
def dholpur_story_2(folder):
    """Three drummers beside three drums each wait for the other to begin."""
    s = Scene('dholpur_story_2', 4071)
    for i, (x, y, k, fl, age, dx) in enumerate(((300, 1384, .96, False, 1, 1), (860, 1330, .80, False, 0, -1), (1430, 1370, .92, True, 0, 1))):
        d = -1 if fl else 1; s.pale = 1. - .06 * (i == 1); hx = lambda p: (x + d * p[0] * k, y + p[1] * k); st = lambda g: (lambda: (s.part([(hx(g)[0] + d * 150 * k + 9 * k * math.cos(t), hx(g)[1] + 50 * k + 9 * k * math.sin(t)) for t in np.linspace(0, 6.28, 9)[:-1]], .3, 2., (), .2, 4), pl.stick(s, (hx(g)[0] - d * 48 * k, hx(g)[1] - 16 * k), (hx(g)[0] + d * 150 * k, hx(g)[1] + 50 * k), 4.5 * k, .3, 1.8))); a, b_ = (60, -530), (180, -560)
        one(s, 'drummer', (x, y), k, fl, ((-104, -610), a), ((120, -620), b_), (('fist', st((90, -515)), 4), ('fist', st((204, -536)), 4)), (.0, .0), head=dict(moustache=('down', 'up', None)[i], age=age, tone=(.02, .14, .06)[i]), coat=(.06, .22, .12)[i], look_back=i == 1, seed=4072 + i); pl.drum(s, x + d * 230 * k, y - 230 * k, 120 * k)
    s.pale = .6; [pl.camp(s, y, a, b_, 4, h, seed=5 + i, smoke=0) for i, (y, a, b_, h) in enumerate(((1130, 40, 330, 64), (1090, 620, 900, 54), (1120, 1250, 1610, 64)))]; far_(s, [1020, 1010, 1024, 1006, 1020, 1010, 1024]); GR(s, 1396); foot_(s, (60, 640, 1590)); end(s, folder, 380, 72)
def dholpur_story_3(folder):
    """Mian Husain hears a noise from the next camp, tilts his head and goes on eating."""
    s = Scene('dholpur_story_3', 4081); k = 1.12; at = (560, 1340); p = (190, -360); one(s, 'husain', at, k, False, ((-104, -260), (0, -200)), ((150, -250), p), ('open', ('fist', lambda: bread(s, (at[0] + 222 * k, at[1] - 420 * k), 50), 5)), (.1, .0), pose='sit', tilt=-14, seed=4082)
    s.pale = 1.; bread(s, (960, 1296), 70); pl.pot(s, 1090, 1320, 44, .3); s.part([(860, 1310, 1), (1200, 1306, 1), (1170, 1340), (890, 1344)], .2, 3., (), .24, 10); pl.carpet(s, 160, 1300, 1330, 1412, .04); s.pale = .7; pl.awning(s, 600, 1300, 1000, 960); s.pale = .6; s.hill([(1140, 1180), (1260, 1060), (1420, 1010), (1560, 1050), (1680, 1130), (1680, 1180)], .16, 3., 16, 6, 5); [pl.smoke_(s, (x, 1040), 420, 5 + i, .24, .2) for i, x in enumerate((1360, 1480))]; far_(s, [1120, 1110, 1124, 1106, 1120, 1110, 1124]); GR(s, 1398); end(s, folder)
def dholpur_story_4(folder):
    """Maharana Sanga lifts his one arm with the sword, and all his men lift theirs at the same moment."""
    s = Scene('dholpur_story_4', 4091); at = (420, 1384); k = 1.02; p = (-150, -900); a = -math.pi / 2 + .12; sanga(s, at, k, False, ((-170, -760), p), armed(s, at, k, False, p, a), -.1, who='sanga_mail', step=.6, seed=4092)
    for i, (x, y, q) in enumerate(((820, 1370, .86), (1080, 1350, .80), (1310, 1330, .74), (1510, 1310, .68))): s.pale = .95 - .05 * i; one(s, ('mewar_mail', 'mewar')[i % 2], (x, y), q, False, ((-150, -760), (-130, -890)), ((112, -620), (140, -500)), (armed(s, (x, y), q, False, (-130, -890), a), 'open'), (-.1, .1), step=.4, sword=False, seed=4093 + i)
    s.pale = .6; bank(s, [(-20, 1392, 1), (-20, 1010), (160, 990), (330, 1030), (400, 1130), (470, 1392, 1)], .16, 5); bank(s, [(1000, 1392, 1), (1060, 1110), (1200, 1010), (1420, 980), (1660, 990), (1660, 1392, 1)], .16, 8); far_(s, [960, 950, 964, 946, 960, 950, 964]); GR(s, 1396); end(s, folder)
def dholpur_truth_1(folder):
    """Maharana Sanga has got off his horse beside a big drum that was left behind and lays his hand on the skin to quiet it."""
    s = Scene('dholpur_truth_1', 4101); sanga(s, (460, 1384), 1.06, False, ((-40, -600), (150, -420)), 'open', .3, who='sanga_mail', lean=14, tilt=18, step=.4, seed=4102); s.part([(780 + 288 * math.cos(a), 1015 + 62 * math.sin(a)) for a in np.linspace(0, 6.2832, 25)[:-1]], .10, 3.4, [([(600, 1000), (740, 978), (930, 992)], [.4, 1.6, .4]), ([(650, 1040), (800, 1056), (960, 1036)], [.4, 1.4, .4])], .16, 30, deco=lambda: band(s.P, [(780 + 268 * math.cos(a), 1015 + 52 * math.sin(a)) for a in np.linspace(.05, 3.09, 14)], 10, 22, m='stud')); pl.drum(s, 780, 1392, 290); s.horse((1330, 1356), .62, False, legs='stand', tone=.05, seed=6, cloth=True)
    s.pale = .5; pl.camp(s, 1130, 60, 420, 4, 60, seed=7, smoke=0); far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 360, 73)
def dholpur_truth_2(folder):
    """Mian Husain sits on his horse on a hill, his hands on the saddle, and looks on."""
    s = Scene('dholpur_truth_2', 4111); mounted(s, 'husain', (520, 1120), .86, False, near=((-100, -610), (60, -540)), far=((112, -620), (130, -540)), hands=('open', 'open'), turns=(.2, .3), legs='stand', tone=.06, hseed=6, tilt=10, seed=4112); s.pale = .9; mounted(s, 'afghan', (190, 1110), .60, False, legs='stand', tone=.3, hseed=8, seed=4113); s.pale = 1.
    bank(s, [(-20, 1450, 1), (-20, 1116), (300, 1110), (700, 1124), (900, 1170), (960, 1290), (1080, 1400), (1100, 1450, 1)]); s.pale = .5; s.army(1240, 1080, 1610, 12, 50, .3, flags=2, foot=.3); s.pale = 1.; s.dust(1090, 1270, .34); s.pale = .6; [pl.puffs_(s, (x, 1210), 150, 200, i, .16) for i, x in enumerate((1200, 1460))]; far_(s, [1010, 1000, 1014, 996, 1010, 1000, 1014]); end(s, folder, 380, 74)
def dholpur_truth_3(folder):
    """Old Daulat Khan folds a letter, and a messenger in a felt cap opens his bag."""
    s = Scene('dholpur_truth_3', 4121); k = 1.10; at = (470, 1340); c = (at[0] + 96 * k, at[1] - 250 * k); one(s, 'daulat', at, k, False, ((-104, -290), (30, -250)), ((130, -300), (190, -250)), (('open', lambda: s.letter(c, -.05, 1.3), 0), 'open'), (-.1, 2.8), pose='sit', sword=False, tilt=16, seed=4122); pl.seat(s, 470, 1392, 560, 60, back=False)
    at = (1200, 1384); k = 1.0; b_ = (at[0] - 130 * k, at[1] - 460 * k); one(s, 'courier', at, k, True, ((-70, -590), (60, -510)), ((130, -600), (190, -510)), ('open', 'open'), (.3, .3), lean=4, tilt=14, seed=4123); s.part([(b_[0] - 80, b_[1] - 30, 1), (b_[0], b_[1] - 14), (b_[0] + 80, b_[1] - 30, 1), (b_[0] + 92, b_[1] + 80), (b_[0] + 60, b_[1] + 116), (b_[0] - 60, b_[1] + 116), (b_[0] - 92, b_[1] + 80)], .34, 3., [([(b_[0] - 76, b_[1] - 4), (b_[0], b_[1] + 12), (b_[0] + 78, b_[1] - 4)], 1.8)], .3, 18)
    s.pale = .7; opening(s, 820, 860, 200, 480, 'cusp', lambda: (town(s, 600, 1040, 850, 100, 5, .08, 4, 2), far_(s, [650, 640, 654, 636, 650, 640, 654]))); s.pale = .6; s.P.b([(40, 1270), (1600, 1266)], [.6, 2.4, .6], dry=.3); s.P.ink(); s.pale = 1.; GR(s, 1398); end(s, folder)


# ---------------------------------------------------------------- Gagron
def gagron_story_1(folder):
    """Medini Rai, his turban full of dust, stands before Maharana Sanga and shows an empty sword belt."""
    s = Scene('gagron_story_1', 4131); sanga(s, (430, 1384), 1.06, False, ((-120, -620), (0, -560)), 'open', .1, tilt=6, sword=True, seed=4132); k = 1.02; at = (1060, 1384); c = V3(at[0] - 172 * k, at[1] - 562 * k); T = lambda *q: [(c[0] + a, c[1] + b_, *r) for a, b_, *r in q]; strap = lambda: (s.part(T((22, 170, 1), (50, 168, 1), (54, 204, 1), (24, 208, 1)), .0, 2.6, [(T((30, 180), (46, 178), (47, 196)), 1.4)], .1, 5), s.part(T((-18, -16, 1), (4, -18, 1), (6, 110), (-6, 240), (-14, 262, 1), (-30, 238), (-18, 110)), .5, 2.8, [(T((-8, 0), (-6, 120), (-18, 232)), [.4, 1.4, .4])], .24, 8), s.part(T((2, -18, 1), (24, -14, 1), (44, 80), (50, 172, 1), (26, 174, 1), (22, 84)), .4, 2.8, (), .24, 8))
    one(s, 'medini', at, k, True, ((0, -630), (140, -575)), ((160, -635), (275, -700)), (('fist', strap, 5), 'open'), (.0, .1), tilt=6, seed=4133); s.pale = .7; pl.gate(s, 800, 1290, 900, 'maratha', open=1.); pl.wall(s, (-20, 1300), (500, 1290), 560, 560, 9, .16, 'round', 76, 3., 6); pl.wall(s, (1100, 1290), (1660, 1300), 560, 560, 9, .16, 'round', 76, 3., 7); s.pale = 1.; GR(s, 1396); end(s, folder)
def gagron_story_2(folder):
    """Riders of Gujarat slide from their saddles, and one falls asleep standing, his face on his horse's neck."""
    s = Scene('gagron_story_2', 4141); one(s, 'gujarati', (500, 1384), .94, False, ((0, -630), (140, -660)), ((172, -650), (255, -750)), ('open', 'open'), (.0, .0), lean=10, tilt=24, head=dict(face=dict(shut=1, skin=.2)), seed=4142); s.horse((400, 1380), .94, False, legs='stand', tone=.08, seed=6, cloth=True)
    s.pale = .9; s.horse((1330, 1350), .72, True, legs='stand', tone=.3, seed=8, cloth=True); one(s, 'gujarati', (1500, 1356), .74, True, ((0, -620), (130, -590)), ((150, -625), (265, -580)), ('open', 'open'), lean=6, tilt=14, head=dict(tone=.03, moustache='up'), seed=4143); s.pale = .7; [pl.stick(s, (x, 1300), (x + 14, 800), 5, .5) for x in (1010, 1040, 1070)]
    s.pale = .6; pl.water(s, 1130, 1200, 700, 1620, .14, 24); ranthambore(s, 960, 1640, 800, 1130, 30, 7); far_(s, [1060, 1050, 1064, 1046, 1060, 1050, 1064]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def gagron_story_3(folder):
    """Maharana Sanga pushes down the spear of one of his own men with his sword before Mahmud, who has nobody left beside him."""
    s = Scene('gagron_story_3', 4151); at = (500, 1384); k = 1.02; p = (120, -520); sanga(s, at, k, False, ((-70, -590), p), armed(s, at, k, False, p, .16, 400), .0, who='sanga_mail', step=.6, seed=4152); L = lambda t: (20 + 990 * t, 954 + 286 * t)
    s.pale = .95; one(s, 'mewar', (180, 1350), .90, False, ((-104, -560), (-60, -440)), ((140, -540), (180, -373)), (('fist', lambda: pl.stick(s, L(0), L(.222), 6.5, .5), 6), ('fist', lambda: s.spear(L(1), L(.218), 6.5, 110), 6)), (.3, .3), step=.8, lean=6, tilt=6, sword=False, seed=4153); s.pale = 1.; one(s, 'mahmud', (1320, 1384), 1.0, True, ((-120, -610), (-130, -470)), ((112, -620), (150, -510)), ('open', 'open'), (.1, .1), tilt=-4, seed=4154)
    s.pale = .6; s.army(1140, 60, 760, 9, 90, .26, flags=1, foot=.4); s.pale = 1.; s.dust(960, 1190, .4); s.dust(860, 1040, .2); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def gagron_truth_1(folder):
    """Mahmud stands by his saddled horse and points forward; the old general from Gujarat asks him to wait."""
    s = Scene('gagron_truth_1', 4161); one(s, 'mahmud', (470, 1384), 1.0, False, ((-104, -620), (-60, -500)), ((140, -700), (270, -720)), ('open', 'point'), (.1, .0), step=.7, tilt=-4, lean=-3, seed=4162); s.horse((560, 1384), .94, False, legs='stand', tone=.05, seed=6, cloth=True); one(s, 'gujgeneral', (1400, 1384), .98, True, ((-100, -620), (30, -660)), ((130, -610), (210, -600)), ('open', 'open'), (-.2, -.3), tilt=6, seed=4163)
    s.pale = .6; s.army(1140, 60, 420, 5, 110, .3, flags=1, foot=0.); s.army(1130, 1000, 1240, 5, 100, .3, foot=0.); far_(s, [1050, 1040, 1054, 1036, 1050, 1040, 1054]); GR(s, 1396); foot_(s, (60, 1150, 1590)); end(s, folder, 360, 75)
def gagron_truth_2(folder):
    """Mahmud lies in Maharana Sanga's own tent, and Sanga sits on the floor beside him, as low as his guest."""
    s = Scene('gagron_truth_2', 4171); k = 1.02; s.part([(990, 1180, 1), (1080, 1150), (1250, 1160), (1400, 1210), (1500, 1236), (1560, 1300, 1), (1550, 1376, 1), (980, 1380, 1), (950, 1290)], .02, 3.4, [([(1020, 1180), (1090, 1260), (1060, 1366)], [.5, 2.2, .4]), ([(1200, 1166), (1260, 1260), (1240, 1370)], [.5, 2.2, .4]), ([(1380, 1206), (1420, 1290), (1400, 1370)], [.5, 2., .4])], .28, 34)
    one(s, 'mahmud_court', (1000, 1370), k, False, ((-104, -300), (30, -250)), ((112, -300), (170, -240)), ('open', 'open'), (.2, .2), pose='sit', lean=-10, tilt=-6, coat=.02, pattern=None, plain=True, head=dict(hat=bandage), look_back=True, seed=4172); pl.bolster(s, 780, 1330, 190, 300, .14, saffron=.3); sanga(s, (380, 1384), 1.06, False, ((-90, -260), (60, -200)), 'open', .1, pose='sit', sword=False, tilt=2, seed=4173)
    pl.lamp(s, 640, 1392, 330); s.pale = .7; tentwall(s); s.pale = 1.; s.glow(640, 1040, 320, .7); pl.carpet(s, 40, 1600, 1330, 1412, .04); end(s, folder)
def bandage(s, H, tone, saffron, lw, b, f):
    """A clean cloth wound about the head, the hair above it."""
    o = [(520, 620, 1), (560, 540), (660, 480), (770, 460), (866, 486, 1), (864, 540, 1), (770, 520), (680, 544), (590, 610), (550, 690, 1)]; s.part(o, .0, lw * .8, [([(540, 640), (640, 540), (780, 490), (864, 510)], [.6, 1.6, .5])], .2, 10, 0, H); q = [(530, 640), (500, 560), (530, 430), (620, 350), (740, 330), (840, 390), (866, 490), (770, 462), (660, 484), (560, 545)]; H.hairs([(660, 340), (540, 430), (520, 600)], [(840, 400), (700, 460), (580, 540)], 90, 2., stray=8); H.ink(tone=.95 * s.pale); s.part(q, .4, lw * .6, (), .2, 14, 0, H)
def gagron_truth_3(folder):
    """Mahmud gives his cap and golden belt into Maharana Sanga's hand and lays an arm round his small son."""
    s = Scene('gagron_truth_3', 4181); k = 1.04; sanga(s, (400, 1384), k, False, ((10, -635), (160, -576)), 'open', -.1, tilt=6, sword=True, seed=4182); m = (400 + 212 * k, 1384 - 570 * k); s.part([(m[0] - 66, m[1] - 6, 1), (m[0] - 50, m[1] - 80), (m[0], m[1] - 112), (m[0] + 50, m[1] - 80), (m[0] + 66, m[1] - 6, 1)], .06, 3., [([(m[0] - 30, m[1] - 10), (m[0] - 14, m[1] - 100)], [.4, 1.6, .4]), ([(m[0] + 30, m[1] - 10), (m[0] + 14, m[1] - 100)], [.4, 1.6, .4])], .28, 14, .5, deco=lambda: band(s.P, [(m[0] - 62, m[1] - 18), (m[0] + 62, m[1] - 18)], 9, 16, m='leaf'))
    s.part([(m[0] - 20, m[1] + 14, 1), (m[0] + 20, m[1] + 14, 1), (m[0] + 34, m[1] + 170), (m[0] + 10, m[1] + 280, 1), (m[0] - 14, m[1] + 276, 1), (m[0] - 4, m[1] + 160)], .1, 2.8, [([(m[0], m[1] + 20), (m[0] + 14, m[1] + 170), (m[0], m[1] + 270)], [.4, 1.4, .4])], .24, 8, .6)
    one(s, 'boy', (1046, 1384), .68, True, ((-104, -640), (-60, -520)), ((112, -640), (150, -530)), coat=.10, pattern=(36, .8), tilt=4, seed=4183); one(s, 'mahmud_court', (1240, 1384), 1.0, True, ((60, -600), (180, -520)), ((160, -700), (460, -560)), ('open', 'open'), (.0, .1), tilt=8, seed=4184) if 0 else one(s, 'mahmud_court', (1240, 1384), 1.0, True, ((40, -640), (170, -560)), ((200, -660), (350, -612)), ('open', 'open'), (.2, .0), tilt=10, head=dict(hat='bare'), seed=4184)
    s.pale = .6; mounted(s, 'mewar', (1450, 1120), .30, True, legs='stand', seed=4185); mounted(s, 'mewar_mail', (820, 1110), .28, False, legs='stand', tone=.3, seed=4186); far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 360, 76)
def gagron_truth_4(folder):
    """Two old men on a bench argue about Maharana Sanga; one lays a hand on his heart, and the other taps his forehead."""
    s = Scene('gagron_truth_4', 4191); one(s, 'noble1', (470, 1230), 1.0, False, ((-104, -280), (20, -330)), ((130, -290), (200, -330)), ('open', 'open'), (-.2, -.2), pose='sit', sword=False, belt=False, head=dict(mouth=1.), seed=4192); one(s, 'gujgeneral', (1080, 1230), 1.0, True, ((-104, -250), (0, -190)), ((150, -330), (140, -520)), ('open', 'point'), (.1, -.4), pose='sit', coat=.14, skirt=.08, belt=False, head=dict(mouth=.6), seed=4193)
    s.part(pl.box(150, 1238, 1400, 1276), .2, 3.4, [([(180, 1256), (1370, 1258)], [.3, 1.6, .3])], .24, 16); [s.part(pl.box(x - 20, 1276, x + 20, 1386), .3, 3., (), .24, 8) for x in (230, 780, 1320)]; s.pale = .75; pl.mango(s, 1450, 1210, 900); s.pale = .5; s.hill([(-40, 1160), (200, 1000), (420, 960), (640, 1020), (860, 960), (1060, 940), (1300, 1010), (1660, 1080), (1660, 1160)], .14, 3., 40, 16, 5); s.pale = 1.; GR(s, 1396); foot_(s, (40, 1590)); end(s, folder)


# ---------------------------------------------------------------- Bayana
def bayana_story_1(folder):
    """Babur unrolls a map on an open treasure chest and does not close the lid; an officer looks sadly at the road home."""
    s = Scene('bayana_story_1', 4201); k = 1.04; one(s, 'babur', (620, 1384), k, False, ((-40, -620), (130, -540)), ((140, -600), (300, -530)), ('open', 'open'), (.2, .2), lean=8, tilt=18, seed=4202); s.part([(720, 850, 1), (1010, 836, 1), (1050, 900), (1040, 960, 1), (740, 976, 1), (712, 910)], .02, 3., [([(740, 880), (830, 900), (920, 880), (1020, 890)], [.4, 1.6, .4]), ([(800, 930), (900, 940), (1000, 926)], [.4, 1.2, .4])], .24, 16)
    pl.chest(s, 890, 1384, 420, 400, open=True); one(s, 'turani', (1370, 1380), .96, False, tilt=8, seed=4203); s.pale = .7; one(s, 'bearer', (260, 1200), .34, False, ((-40, -560), (120, -430)), ((120, -560), (170, -400)), ('fist', 'fist'), lean=14, tilt=14, seed=4204); pl.stick(s, (296, 1000), (330, 1196), 4, .4); one(s, 'bearer', (120, 1210), .34, False, ((-40, -560), (120, -430)), ((120, -560), (170, -400)), ('fist', 'fist'), lean=10, tilt=14, seed=4205); pl.stick(s, (158, 1010), (190, 1206), 4, .4)
    s.pale = .6; [pl.bush(s, x, 1150, 60, 50) for x in (60, 240, 420)]; pl.path(s, [(1640, 1050), (1520, 1090), (1560, 1150), (1480, 1230)], 14, 90); far_(s, [1040, 1030, 1044, 1026, 1000, 960, 930]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def bayana_story_2(folder):
    """Maharana Sanga, Hasan Khan and young Mahmud Lodi sit round one dish."""
    s = Scene('bayana_story_2', 4211); sanga(s, (330, 1330), 1.04, False, ((-60, -290), (120, -240)), 'open', .3, pose='sit', sword=False, tilt=6, seed=4212); one(s, 'hasan', (1300, 1330), 1.04, True, ((-60, -290), (120, -230)), ((130, -260), (180, -190)), ('open', 'open'), (.3, .1), pose='sit', sword=False, tilt=8, seed=4213)
    s.part([(620, 1330, 1), (820, 1316), (1020, 1330, 1), (960, 1376), (880, 1396, 1), (760, 1396, 1), (680, 1376)], .3, 3.2, [([(640, 1346), (820, 1360), (1000, 1346)], 1.6)], .3, 18); pl.heap(s, 820, 1330, 250, 60, 16, .06); s.pale = .92; one(s, 'mlodi', (830, 1250), .84, False, ((-104, -250), (0, -190)), ((112, -260), (170, -190)), pose='sit', tilt=12, seed=4214)
    s.pale = .6; pl.camp(s, 1120, 40, 1610, 10, 96, seed=6, smoke=2, flags=3); far_(s, [1020, 1010, 1024, 1006, 1020, 1010, 1024]); s.pale = 1.; GR(s, 1400); foot_(s, (60, 1590)); end(s, folder)
def bayana_story_3(folder):
    """Rajput riders wait in the tall grass beside a road and look along it."""
    s = Scene('bayana_story_3', 4221); grass_(s, 30, 1130, 1420, 230, 110, 2); rajputs(s, ((760, 1376, .84, False, 'stand'), (420, 1340, .74, False, 'stand'), (150, 1300, .64, False, 'stand')), 4222); s.pale = .7; pl.path(s, [(1180, 1110), (1240, 1170), (1220, 1260), (1330, 1430)], 26, 250); s.pale = .6; tab(s, 1000, 1660); far_(s, [1060, 1050, 1064, 1046, 1060, 1050, 1064]); GR(s, 1410, 1100, 1600, 5); end(s, folder)
def tab(s, x0, x1, tower=False, y=1110):
    """Bayana: a long flat hill with a wall on its edge."""
    w = x1 - x0; pl.farfort(s, lambda x: y - 206 + 8 * math.sin(x * .02), x0 + w * .16, x1 - w * .1, 30, towers=6, house=3) if 0 else None; q = [(x0 + w * .16, y - 200), (x1 - w * .08, y - 210)]
    if tower: pl.stick(s, (x0 + w * .55, y - 230), (x0 + w * .55, y - 430), 13, .3); s.part(pl.box(x0 + w * .55 - 24, y - 446, x0 + w * .55 + 24, y - 428), .3, 2., (), .2, 4)
    [pl.bastion(s, x, y - 196, 60, 22, None, .2, line=2., seed=int(x)) for x in np.linspace(q[0][0] + 20, q[1][0] - 20, 5)]; pl.wall(s, q[0], q[1], 44, 44, 4, .18, 'round', 18, 2., 3); s.hill([(x0, y), (x0 + w * .06, y - 110), (x0 + w * .15, y - 200), (x0 + w * .5, y - 206), (x1 - w * .07, y - 208), (x1 - w * .02, y - 110), (x1 + 20, y)], .16, 3., 26, 8, 5)
def bayana_truth_1(folder):
    """Scouts of Babur crouch in the grass and see Rajput riders before every gate."""
    s = Scene('bayana_truth_1', 4231); grass_(s, 20, 900, 1424, 190, 90, 3)
    one(s, 'turani', (620, 1384), .92, False, ((-60, -400), (60, -330)), ((170, -330), (300, -385)), ('open', 'point'), (.1, .0), pose='kneel', lean=14, tilt=-4, seed=4232); one(s, 'turani2', (270, 1376), .86, False, ((-60, -350), (30, -270)), ((150, -322), (232, -255)), ('open', 'open'), (.1, .0), pose='kneel', lean=16, tilt=-4, seed=4233)
    s.pale = .8; [mounted(s, 'mewar', (x, 1110), .24, fl, legs='stand', tone=t, seed=4234 + i) for i, (x, fl, t) in enumerate(((980, True, .06), (1180, False, .3), (1380, True, .1), (1560, False, .2)))]; s.pale = .7; tab(s, 700, 1660, True, 1080); [s.part(pl.arch(x, 1080, 34, 60), .7, 2., (), .1, 4) for x in (950, 1230, 1470)]; s.pale = .8; far_(s, [1050, 1040, 1054, 1036, 1050, 1040, 1054]); s.ground(1130, 640, 1600, 10, .3); end(s, folder, 400, 77)
def lying(s, who, at, k, seed):
    """A man flat on the ground on his elbows, the head up, looking to the right."""
    x, y = at; q = WHO[who]; P = lambda *p: [(x + a * k, y + b_ * k, *c) for a, b_, *c in p]; ln = 3.3 * k ** .5; c = q['coat']; s.head((x + 92 * k, y - 236 * k), .17 * k, 0., False, seed=seed, **q['head'])
    s.palm((x + 250 * k, y - 22 * k), .9 * k, .05); s.part(P((236, -44, 1), (252, -40, 1), (252, -6, 1), (236, -4, 1)), .0, ln * .8, (), .1, 4)
    s.part(P((112, -70, 1), (180, -58), (238, -46, 1), (238, -4, 1), (160, 2), (84, 2, 1), (70, -30)), c, ln, [(P((130, -56), (170, -40), (220, -34)), [.5, 1.8, .4])], .28, 12 * k)          # forearm on the ground
    s.part(P((26, -200, 1), (70, -226), (108, -206), (124, -150), (128, -70), (112, -22), (74, -14), (56, -60), (40, -130)), c, ln, [(P((70, -210), (104, -130), (100, -40)), [.5, 2.2, .4]), (P((56, -70), (84, -60), (120, -76)), [.5, 1.8, .4])], .28, 14 * k)          # upper arm
    s.part(P((-196, -128, 1), (-180, -130, 1), (-166, -10, 1), (-190, -8, 1)), .02, ln * .8, [(P((-188, -110), (-176, -30)), [.4, 1.4, .4])], .2, 5); s.part(P((-180, -126, 1), (-90, -150), (20, -206), (96, -224, 1), (128, -190), (110, -110), (60, -40), (-30, -14), (-168, -10, 1)), c, ln, [(P((-150, -110), (-60, -110), (10, -150)), [.4, 2.2, .4]), (P((-130, -30), (-40, -50), (30, -100)), [.4, 2., .4])], .3, 24 * k)
    s.part(P((-190, -128, 1), (-290, -124), (-390, -96, 1), (-410, -50), (-396, 0, 1), (-280, 0), (-186, -8, 1)), q.get('skirt', .1), ln, [(P((-200, -100 + 22 * i), (-300, -92 + 22 * i), (-398, -78 + 19 * i)), [.6, 2., .5]) for i in range(5)], .28, 18 * k)
    for dx, dy, t in ((0, 0, .3), (24, -34, .4)): s.part(P((-560 + dx, -50 + dy, 1), (-600 + dx, -66 + dy), (-632 + dx, -110 + dy, 1), (-664 + dx, -104 + dy), (-652 + dx, -40 + dy), (-620 + dx, -2 + dy), (-560 + dx, -4 + dy, 1)), t + .1, ln * .9, (), .3, 8 * k); s.part(P((-380 + dx, -72 + dy, 1), (-470 + dx, -60 + dy), (-566 + dx, -52 + dy, 1), (-566 + dx, -4 + dy, 1), (-460 + dx, 0 + dy), (-380 + dx, 0 + dy, 1)), .12, ln, [(P((-400 + dx, -34 + dy), (-540 + dx, -30 + dy)), [.4, 1.6, .4])], .3, 12 * k)
def bayana_truth_2(folder):
    """Tired riders lead their horses into the camp, and their officer holds a pole without its flag."""
    s = Scene('bayana_truth_2', 4241); one(s, 'turani', (1000, 1384), 1.02, False, ((-124, -620), (-150, -740)), ((112, -620), (150, -500)), (('fist', lambda: pl.stick(s, (1000 - 153 * 1.02 + 10, 1388), (1000 - 153 * 1.02 - 16, 330), 7, .4), 6), 'open'), (.2, .1), tilt=16, step=.7, seed=4242); s.pale = .94
    one(s, 'turani2', (620, 1366), .86, False, ((-120, -620), (-210, -580)), ((112, -620), (140, -500)), ('fist', 'open'), (.1, .1), tilt=20, lean=5, step=.8, seed=4243); s.horse((160, 1360), .64, False, legs='walk', tone=.1, seed=6, cloth=True); s.pale = .7; wagon(s, 1390, 1250, .5); pl.belltent(s, 1230, 1190, 110, 190); pl.belltent(s, 1540, 1180, 120, 200); s.pale = .5; pl.camp(s, 1120, 700, 1610, 6, 60, seed=5, smoke=1); far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 320, 78)
def cup(s, c, k=1., over=False, broken=False, tone=.1):
    """A small silver cup; over: upside down; broken: a piece is gone."""
    x, y = c; f = -1 if over else 1; P = lambda *q: [(x + a * k, y + f * b_ * k, *z) for a, b_, *z in q]; rim = ((-40, -50, 1), (40, -50, 1)) if not broken else ((-40, -50, 1), (-16, -44), (-6, -14, 1), (10, -34, 1), (22, -10, 1), (40, -46, 1)); s.part(P(*rim, (32, -8), (12, 10), (8, 30), (26, 44, 1), (-26, 44, 1), (-8, 30), (-12, 10), (-32, -8)), tone, 2.8, [(P((-34, -30), (0, -24), (34, -30)), 1.4)], .3, 10 * k)
def bayana_truth_3(folder):
    """Babur holds a silver cup upside down, and the last drop falls on the ground."""
    s = Scene('bayana_truth_3', 4251); k = 1.08; at = (560, 1384); p = (230, -620); c = (at[0] + (p[0] + 34) * k, at[1] + (p[1] + 6) * k); one(s, 'babur', at, k, False, ((-104, -620), (-60, -500)), ((140, -650), p), ('open', ('fist', lambda: cup(s, c, 1., True), 4)), (.1, .0), tilt=12, seed=4252); s.part([(c[0] - 7, c[1] + 210), (c[0], c[1] + 186, 1), (c[0] + 7, c[1] + 210), (c[0], c[1] + 220)], .7, 1.4, (), .1, 3)
    [cup(s, (x, y), 1., False, True, t) for x, y, t in ((1010, 1330, .12), (1130, 1346, .3), (1250, 1330, .1))]; s.part([(900, 1360, 1), (1370, 1352, 1), (1410, 1396, 1), (880, 1400, 1)], .06, 3., [([(930, 1376), (1360, 1370)], [.4, 1.6, .4])], .2, 14); s.pale = .9; one(s, 'turani2', (1330, 1300), .82, True, ((-104, -620), (-60, -500)), ((112, -620), (40, -520)), tilt=14, seed=4253); one(s, 'turani', (1530, 1290), .78, True, tilt=14, seed=4254); s.pale = .6; pl.camp(s, 1110, 700, 1610, 6, 80, seed=6, smoke=1); far_(s, [1030, 1020, 1034, 1016, 1030, 1020, 1034]); GR(s, 1400); foot_(s, (60, 1590)); end(s, folder)
def bayana_truth_4(folder):
    """Two men pull an iron chain tight between two carts, and Babur tests it with his foot."""
    s = Scene('bayana_truth_4', 4261); chain(s, (410, 1192), (1260, 1192), 34, 15); one(s, 'babur', (800, 1384), 1.0, False, ((-104, -620), (-60, -500)), ((112, -620), (170, -520)), tilt=20, feet=((-60, 0), (110, -110)), seed=4262)
    s.pale = .94; one(s, 'turani2', (300, 1376), .84, False, ((-10, -360), (112, -235)), ((178, -345), (228, -228)), ('fist', 'fist'), (.0, .0), pose='kneel', lean=10, tilt=14, seed=4263); one(s, 'turani', (1370, 1376), .84, True, ((-10, -360), (112, -235)), ((178, -345), (228, -228)), ('fist', 'fist'), (.0, .0), pose='kneel', lean=10, tilt=14, seed=4264); wagon(s, 290, 1330, .74, False); wagon(s, 1390, 1330, .74, True); s.pale = .6; [wagon(s, x, 1120, .22) for x in range(180, 1600, 170)]; [chain(s, (x + 40, 1090), (x + 130, 1090), 8, 5) for x in range(180, 1500, 170)]; far_(s, [1030, 1020, 1034, 1016, 1030, 1020, 1034]); GR(s, 1396); end(s, folder)


# ---------------------------------------------------------------- Khanwa
def khanwa_story_1(folder):
    """Matchlock men kneel between chained carts and blow on their burning cords."""
    s = Scene('khanwa_story_1', 4271)
    for i, (w, x, y, k) in enumerate((('turani2', 560, 1376, 1.02), ('turani', 1080, 1370, .98))):
        p = (240, -470); h = (x + p[0] * k + 32 * k, y + p[1] * k - 14 * k); g = (x + 20 * k, y - 300 * k); one(s, w, (x, y), k, False, ((-90, -340), (20, -290)), ((165, -352), p), (('fist', lambda g=g, k=k: matchlock(s, (g[0] - 190 * k, g[1] + 96 * k), (g[0] + 400 * k, g[1] - 60 * k), 8.), 5), ('fist', lambda h=h: (s.P.b(sp([(h[0] + 8, h[1] + 90), (h[0] - 6, h[1] + 30), h, (h[0] - 6, h[1] - 40), (h[0] - 24, h[1] - 58)], 30), 5., dry=.1), s.P.ink(), s.glow(h[0] - 24, h[1] - 60, 40, .9)), 4)), (.0, .6), pose='kneel', tilt=12, quiver=False, seed=4272 + i)
    s.pale = .92; chain(s, (330, 1190), (1420, 1190), 50, 14); wagon(s, 190, 1330, .70, True); wagon(s, 1480, 1330, .70, False); s.pale = .7; pl.cannon(s, 850, 1200, .8, False, .06); s.pale = .6; [wagon(s, x, 1090, .18) for x in range(120, 1600, 150)]; far_(s, [1020, 1010, 1024, 1006, 1020, 1010, 1024]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 380, 79)
def khanwa_story_2(folder):
    """A boy who holds Maharana Sanga's horse counts the scars on his arm and gives up."""
    s = Scene('khanwa_story_2', 4281); at = (560, 1384); k = 1.06; arm = ((-60, -602), (100, -562)); sanga(s, at, k, False, arm, 'open', .0, sword=True, tilt=16, head=dict(mouth=.8), barearms=True, seed=4282); [s.P.b([(at[0] + (x - 7) * k, at[1] + (y + 14) * k), (at[0] + (x + 5) * k, at[1] + (y - 14) * k)], [.6, 2.6, .5], dry=0.) for x, y in ((-28, -593), (6, -584), (40, -575), (74, -567))]; s.P.ink()
    one(s, 'boy', (925, 1384), .76, True, ((10, -630), (122, -715)), ((165, -640), (285, -668)), ('open', 'open'), (-.2, -.1), tilt=-6, coat=.08, seed=4283); s.horse((1290, 1384), .92, False, legs='stand', tone=.05, seed=6, cloth=True); s.pale = .6; pl.camp(s, 1130, 40, 700, 6, 90, seed=6, smoke=1); s.pale = 1.; within(s, s.y < 1060, lambda: s.glow(300, 1050, 380, .5)); far_(s, [1060, 1050, 1064, 1046, 1060, 1050, 1064]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder)
def khanwa_story_3(folder):
    """Maharana Sanga raises his sword to one side, not to the middle, and Hasan Khan nods."""
    s = Scene('khanwa_story_3', 4291); at = (430, 1384); k = .92; w = saddle(at, k); p = (170, -800); arm = ((-20, -760), p); sangarides(s, at, k, False, arm, ('fist', drawn(s, w(*p), -.62, 420, .8), 5), -.6, legs='stand', tone=.05, seed=4292); s.pale = .96; mounted(s, 'hasan', (1010, 1376), .84, True, near=((-108, -622), (30, -590)), hands=('open', 'reins'), legs='stand', tone=.3, hseed=8, tilt=20, seed=4293)
    s.pale = .85; rajputs(s, ((1450, 1300, .54, True, 'stand'),), 4294); s.pale = .6; [wagon(s, x, 1090, .16) for x in range(560, 1300, 110)]; far_(s, [1040, 1030, 1044, 1026, 1040, 1030, 1044]); GR(s, 1396); foot_(s, (60, 720, 1590)); end(s, folder)
def khanwa_truth_1(folder):
    """Rajput riders come out of the smoke and see one more row of chained carts."""
    s = Scene('khanwa_truth_1', 4301); rajputs(s, ((640, 1384, .90, False, 'gallop' if 0 else 'walk'), (300, 1330, .74, False, 'walk'), (110, 1280, .58, False, 'walk')), 4302); s.pale = .9; chain(s, (1180, 1210), (1420, 1210), 20, 11); wagon(s, 1130, 1310, .5); wagon(s, 1470, 1310, .5); s.pale = .7; [wagon(s, x, 1120, .24) for x in range(980, 1620, 150)]; [chain(s, (x + 46, 1090), (x + 106, 1090), 8, 5) for x in range(980, 1500, 150)]
    s.pale = .8; [pl.puffs_(s, (x, y), h, w, i, .22) for i, (x, y, h, w) in enumerate(((160, 1040, 420, 420), (480, 1000, 460, 420), (820, 1010, 300, 300)))]; s.pale = 1.; s.dust(1010, 1200, .24); GR(s, 1396); foot_(s, (60, 960, 1590)); end(s, folder)
def khanwa_truth_2(folder):
    """Ajja climbs on the elephant and takes the seat under the royal umbrella; six men carry a closed litter away."""
    s = Scene('khanwa_truth_2', 4311); at = (335, 1384); k = .70; on = s.mount(at, k, False); u = on((500, 80)); pl.umbrella(s, u[0] - 20, u[1] - 640, u[1], 170, saffron=.5); onelephant(s, at, k, 'ajja', driver='driver', legs='stand', seed=4312, m=.66, near=((-70, -260), (40, -210)), far=((110, -240), (190, -190)), hands=('open', 'open'))
    s.pale = .92; X, Y, q = 1348, 1380, .50; closed(s, X, Y - 100, q); [one(s, 'bearer', (X + dx * q, Y - dy), q * .64 / .64, False, ((-104, -620), (-70, -500)), ((112, -620), (140, -500)), ('open', 'open'), (.1, .1), step=1., tilt=8, seed=4313 + i) for i, (dx, dy) in enumerate(((-560, 0), (-420, 0), (-300, 14), (330, 14), (440, 0), (560, 0)))]
    s.pale = .6; s.army(1130, 700, 1600, 14, 80, .28, flags=2, foot=.0, flip=True); s.pale = 1.; s.dust(1010, 1160, .3); GR(s, 1396); foot_(s, (60, 800, 1590)); end(s, folder)
def closed(s, x, y, k):
    """A litter with its curtains drawn."""
    s.part([(x - 200 * k, y - 556 * k, 1), (x + 200 * k, y - 556 * k, 1), (x + 206 * k, y - 250 * k, 1), (x - 206 * k, y - 250 * k, 1)], .08, 3., [([(x + (-170 + 48 * i) * k, y - 550 * k), (x + (-176 + 50 * i) * k, y - 256 * k)], [.5, 2., .5]) for i in range(8)], .26, 20 * k); pl.litter(s, x, y, k, .1, curtains=False)
def khanwa_truth_3(folder):
    """Babur stands alone on the field at evening and has taken off his turban."""
    s = Scene('khanwa_truth_3', 4321); k = 1.04; at = (560, 1384); p = (60, -520); c = (at[0] + 84 * k, at[1] - 470 * k); one(s, 'babur', at, k, False, ((-104, -600), (20, -500)), ((120, -600), (130, -500)), (('open', lambda: s.part([(c[0] - 84, c[1] + 26), (c[0] - 70, c[1] - 26), (c[0] - 10, c[1] - 54), (c[0] + 58, c[1] - 40), (c[0] + 86, c[1] + 10), (c[0] + 50, c[1] + 50), (c[0] - 30, c[1] + 54)], .02, 3., [([(c[0] - 76, c[1] + 10), (c[0] - 10, c[1] - 24), (c[0] + 74, c[1] - 10)], [.6, 2.2, .6]), ([(c[0] - 66, c[1] + 34), (c[0] + 6, c[1] + 4), (c[0] + 80, c[1] + 20)], [.6, 2., .6])], .26, 16), 0), 'open'), (.2, 2.6), tilt=20, head=dict(hat='bare'), seed=4322)
    for i, (x, y, l, d) in enumerate(((980, 1360, 420, 1), (1250, 1290, 320, -1), (1010, 1220, 220, 1))): s.pale = .9 - .12 * i; f = (x + d * l * .5, y - 24); s.part([(f[0], f[1], 1), (f[0] - d * l * .16, f[1] + 34), (f[0] - d * l * .34, f[1] + 30, 1), (f[0] - d * l * .28, f[1] + 6), (f[0] - d * l * .12, f[1] - 4)], .2, 2.6, [([(f[0], f[1] + 4), (f[0] - d * l * .3, f[1] + 24)], [.4, 1.4, .4])], .24, 10); pl.stick(s, (x - d * l * .5, y), f, 5, .5); s.grass(x - 40, y + 14, .8, 10); s.grass(x + 90, y + 10, .7, 10)
    s.pale = 1.; far_(s, [1080, 1072, 1084, 1068, 1080, 1072, 1084]); within(s, s.y < 1080, lambda: s.glow(1160, 1070, 440, .5)); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 340, 80)
def khanwa_truth_4(folder):
    """Maharana Sanga sits on a string bed on a hill, a plain cloth round his head, and looks towards Chittor; behind him the nobles talk in low voices."""
    s = Scene('khanwa_truth_4', 4331); sanga(s, (840, 1186), .98, False, ((-90, -260), (60, -200)), 'open', .1, pose='sit', sword=False, belt=False, tilt=-4, head=dict(hat=turban(0, False), saffron=.0, tone=.02), seed=4332); s.part(pl.box(560, 1192, 1130, 1222), .28, 3.2, [([(580, 1207), (1110, 1208)], [.3, 1.4, .3])], .24, 8); [s.P.f([(x, 1194), (x + 26, 1220)], 1.4) for x in range(570, 1110, 26)]; s.P.ink(); [s.part([(x - 15, 1180, 1), (x + 15, 1180, 1), (x + 9, 1270), (x + 16, 1330), (x + 9, 1390, 1), (x - 9, 1390, 1), (x - 16, 1330), (x - 9, 1270)], .4, 2.8, (), .3, 7) for x in (576, 1114)]
    s.pale = .9; one(s, 'noble1', (170, 1376), .86, False, ((-104, -600), (20, -540)), ((112, -620), (150, -640)), seed=4333, tilt=8); one(s, 'noble2', (440, 1370), .84, True, ((-104, -600), (20, -540)), ((112, -620), (60, -660)), ('open', 'open'), seed=4334, tilt=10); s.pale = 1.; bank(s, [(-20, 1450, 1), (-20, 1384), (600, 1380), (1180, 1386), (1260, 1450, 1)]); s.pale = .5; [s.hill([(x0, y + 60), ((x0 * 2 + x1) / 3, y - h), ((x0 + 2 * x1) / 3, y - h * .8), (x1, y + 60)], .14 - .02 * i, 2.8, 20, 8, i + 3) for i, (x0, x1, y, h) in enumerate(((1130, 1680, 1330, 110), (1000, 1500, 1220, 100), (1240, 1700, 1130, 90), (900, 1400, 1080, 60)))]; far_(s, [1010, 1000, 1014, 996, 1000, 980, 990]); end(s, folder, 380, 81)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
