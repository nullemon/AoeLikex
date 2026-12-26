#!/usr/bin/env python3
"""Story drawings of Tipu Sultan of Mysore: Pollilur 1780, Annagudi 1782, Mangalore 1783 to 1784, the Tungabhadra 1786, Sathyamangalam 1790, Arakere 1791, the bound hedge before Srirangapatna 1792.

    OVER=1.5 python3 tools/blender/story_tipu.py <folder> <names…>

Tipu Sultan after the portrait of about 1790 (anonymous, "TipuSultan1790.jpg" on Wikimedia Commons) and the words of two men who saw him in 1799: short neck, square shoulders, rather stout, large eyes, arched brows, curved nose, a small moustache and no beard; a wide flat turban, a plain white coat, a sash. He is never shown fallen: the last drawing is the empty wall.
Mysore's foot after Robert Home (1792 to 1794) and Charles Gold (1806): a short jacket with the tiger stripe (babri), short drawers, bare legs, a turban, white cross belts. The rocket: an iron case tied to a bamboo, a small pennon on the shaft (Home, "Mysore rocket man").
The Company's sepoy of Madras: short dark jacket, drawers cut off above the knee, bare legs, a round cap. Europeans in the cocked hat and long coat of the time.
Never here: a temple, a mosque or a church, an ox at a gun or a cart, a prisoner in irons, a forced march, the dead. Elephants stand only with the Nawab and with the Company's siege train."""
import math, sys
import numpy as np
import storyplaces as pl
from storykit import Scene, sp, band, V3, unit
from story_drawings import WHO, RIDGE, within, town
from story_ancient import one, turban, shawl, onelephant
from story_akbar import GR, foot_, end, bank, bundle, thornhedge, sheet
from story_prithviraj import mounted, saddle
from story_hammir import far_, lowtable
from story_lachit import G, earth, river, hills, skinbag, coins, carrier
from story_marthanda import tricorne, queue, coatfront, gun, palms, D
import story_marthanda
import story_bajirao as bj
import storyshivaji as sj
from story_sanga import drawn


# ---------------------------------------------------------------- cloth and hats
_sprigs = Scene.sprigs
def _babri(s, m, d=46, k=1., tone=.8):
    """A cloth printed with the tiger stripe when k is below 0: short bent marks, thick in the middle, row by row; else the small flowers of the kit."""
    if k >= 0: return _sprigs(s, m, d, k, tone)
    k = -k; ys, xs = np.flatnonzero(m.any(1)) / s.u, np.flatnonzero(m.any(0)) / s.u; P, g = s.P, s.g; P.ink()
    if not len(ys): return
    for i, y in enumerate(np.arange(ys[0] + d * .3, ys[-1], d * .62)):
        for x in np.arange(xs[0] + d * (.2 + .5 * (i % 2)), xs[-1], d):
            c = V3(x, y) + g.normal(size=2) * 2; e = c * s.u
            if not (0 <= e[0] < s.B.W and 0 <= e[1] < s.B.H and m[int(e[1]), int(e[0])]): continue
            z = 1 if (i % 2) else -1; P.f([c + (-11 * k, 3 * k * z), c + (-4 * k, -3 * k * z), c + (4 * k, 3 * k * z), c + (11 * k, -2 * k * z)], [.3 * k, 2.3 * k, 2.1 * k, .2], n=8, wob=.03)
    P.ink(tone=tone * s.pale)
Scene.sprigs = _babri
BABRI = (34, -1.)

class _Drawers(str):
    """The mark for short drawers in place of the pleated skirt; it counts as no hem band."""
    def __bool__(s): return False
DRAWERS = _Drawers('drawers')
_pleats = Scene.pleats
def _drawers(s, H, waist, hem, n=13, tone=.03, line=3., shade=.22, border='leaf', pattern=None, saffron=0., bell=.16, short=0., side=(), seed=1):
    """Short loose drawers cut off above the knee when the hem is DRAWERS: two wide legs of cloth with a few folds; else the pleated skirt of the kit."""
    if not isinstance(border, _Drawers): return _pleats(s, H, waist, hem, n, tone, line, shade, border, pattern, saffron, bell, short, side, seed)
    k = H.k / s.u; (lx, ly), (rx, ry) = waist[0], waist[-1]; L, R = hem[0][0] * .8, hem[-1][0] * .8; yh = hem[0][1] - 56; m_ = (L + R) / 2 + 4
    o = [(lx, ly, 1), ((lx + L) / 2 - 3, (ly + yh) / 2), (L, yh, 1), (m_ - 16, yh + 8, 1), (m_, yh - 54), (m_ + 16, yh + 10, 1), (R, yh + 2, 1), ((rx + R) / 2 + 3, (ry + yh) / 2), (rx, ry, 1), ((lx + rx) / 2, ly + 12)]
    F = [([(lx + 20, ly + 20), (L + 22, ly + 90), (L + 16, yh - 6)], [1.2, 2., .5]), ([(m_ - 8, ly + 30), (m_ - 4, yh - 90), (m_, yh - 50)], [.8, 2.2, 1.]), ([(rx - 22, ry + 20), (R - 26, ry + 90), (R - 20, yh - 4)], [1.2, 2., .5]), ([(rx - 50, ry + 30), (R - 60, ry + 80), (m_ + 30, yh - 20)], [.6, 1.6, .3]), ([(L + 6, yh - 14), ((L + m_) / 2, yh - 6), (m_ - 20, yh - 8)], [.3, 1.3, .3]), ([(m_ + 22, yh - 8), ((R + m_) / 2, yh - 4), (R - 6, yh - 12)], [.3, 1.3, .3])]
    m = s.part(o, tone, line, F, .20, 20 * k, 0, H, keep=False); s.done(m)
Scene.pleats = _drawers


def tipuhat(plume=True):
    """Tipu Sultan's turban: wide and flat, wound level, a broad band over the brow and a small jewelled pin in front."""
    def draw(s, H, tone, saffron, lw, b, f):
        if plume: s.part([(884, 372, 1), (872, 300), (890, 236), (930, 196, 1), (940, 250), (930, 310), (916, 372, 1)], .5, 1.6 * lw, [([(896, 360), (902, 290), (924, 216)], [.4, 1.2, .3])], .2, 6, 0, H)
        tw = [(462, 560), (556, 476), (680, 430), (806, 424), (930, 458)]; band(H, tw, 15, 20, m='leaf', lw=.4 * lw); H.ink(); q_ = sp(tw, 40); m_ = H.inside(np.concatenate([q_ + (0, 17), (q_ - (0, 17))[::-1]])); s.wash(m_, None, .1, .10 * s.pale); saffron and s.wash(m_, None, .1, saffron, .9, colour=True); s.done(m_)
        o = [(520, 650), (462, 606), (424, 530), (440, 440), (520, 376), (640, 344), (780, 338), (900, 366), (962, 426), (958, 492), (884, 534), (780, 508), (680, 530), (590, 596), (548, 650)]
        F = [(p, np.array([1., 2.4, 1.4, .5])) for p in ([(452, 480), (570, 406), (710, 372), (930, 392)], [(470, 446), (600, 376), (740, 350), (880, 366)], [(486, 624), (600, 532), (740, 474), (950, 474)], [(520, 640), (640, 544), (780, 492), (910, 508)], [(540, 380), (590, 414), (606, 446)])]; s.part(o, tone, .88 * lw, F, .2, 18, saffron, H)
    return draw
def sepoycap(s, H, tone, saffron, lw, b, f):
    """The round cap of the Madras sepoy: dark, close, a flat knob on top and a pale band over the brow."""
    s.part([(640, 344, 1), (650, 300), (700, 284), (750, 300), (760, 344, 1)], tone, .7 * lw, (), .2, 6, 0, H)
    tw = [(500, 600), (590, 520), (700, 486), (800, 482), (886, 506)]; q_ = sp(tw, 40); m_ = H.inside(np.concatenate([q_ + (0, 13), (q_ - (0, 13))[::-1]])); b(q_ + (0, 13), [1., 1.4, 1.]); b(q_ - (0, 13), [1., 1.4, 1.]); H.ink(); s.wash(m_, None, .1, .04 * s.pale); s.done(m_)
    o = [(520, 650), (480, 590), (470, 500), (506, 410), (590, 352), (700, 334), (800, 350), (872, 410), (892, 480), (876, 530), (780, 508), (680, 530), (590, 596), (548, 650)]; s.part(o, tone, .9 * lw, [([(500, 520), (560, 420), (680, 370), (820, 380)], [.4, 2., 1.2, .4])], .26, 18, 0, H)
def roundhat(s, H, tone, saffron, lw, b, f):
    """The plain round hat that Europeans wore in the field in India about 1790, hair tied at the nape."""
    s.part([(566, 450), (570, 330), (640, 276), (740, 270), (816, 310), (836, 430), (700, 456)], tone, .86 * lw, [([(576, 420), (700, 430), (830, 404)], [.4, 2.2, .4])], .26, 16, 0, H)
    s.part([(380, 520, 1), (520, 452), (700, 436), (880, 430), (1020, 470, 1), (940, 512), (760, 532), (560, 548)], tone, .94 * lw, [([(420, 518), (640, 486), (980, 476)], [.4, 1.5, .4])], .28, 16, 0, H); queue(s, H, 0, 0, lw, b, f)


def belts(pouch=True):
    """Two white belts crossed on the chest, as drilled foot soldiers wore them."""
    def draw(H, up, k, lw):
        s = draw.s; Q = lambda *q: [up(p) for p in q]
        s.part(Q((58, -808, 1), (76, -778, 1), (0, -650), (-70, -556, 1), (-82, -590, 1), (-20, -680)), .0, lw * .9, (), .14, 8 * k, 0, H)
        s.part(Q((-76, -806, 1), (-58, -820, 1), (10, -690), (70, -566, 1), (52, -552, 1), (-10, -660)), .0, lw * .9, (), .14, 8 * k, 0, H)
    return draw


# ---------------------------------------------------------------- people
TF = dict(nose=.5, hook=.8, brow=-.5, chin=.1, jaw=.9, lip=.2, eye=.9, thick=-.5, skin=.0)          # Tipu Sultan: curved nose, large eyes, small arched brows, a full face
MY = dict(dress='kilt', plain=True, braids=False, belt=False, sash=None, barelegs=True, hem=DRAWERS, jewel=False)          # Mysore's foot: jacket and short drawers
EU = dict(D)
WHO.update(
    tipu=dict(coat=.02, skirt=.02, plain=True, sash=.55, belt=False, sword=True, braids=False, big=.176, head=dict(hat=tipuhat(), moustache='thin', saffron=.55, tone=0., face=dict(TF, mature=-.5))),
    tipu40=dict(coat=.02, skirt=.02, plain=True, sash=.55, belt=False, sword=True, braids=False, big=.176, head=dict(hat=tipuhat(), moustache='thin', saffron=.55, tone=0., face=dict(TF, mature=.5, jaw=1.2))),
    haidar=dict(coat=.02, skirt=.02, plain=True, sash=.0, belt=False, braids=False, jewel=False, head=dict(saffron=.55, hat='mughal', moustache=None, age=1, tone=.34, face=dict(nose=.6, hook=.5, brow=.6, chin=.5, jaw=1.3, lip=-.2, eye=-.3, thick=.6, mature=1., skin=.6))),
    kushun=dict(MY, coat=.30, skirt=.30, pattern=BABRI, over=belts(), head=dict(hat='wound', moustache='down', tone=.30, face=dict(skin=.7))),
    kushun2=dict(MY, coat=.24, skirt=.24, pattern=BABRI, over=belts(), head=dict(hat='wound', moustache='thin', tone=.22, face=dict(nose=.3, jaw=.5, mature=-.4, skin=.8))),
    kushun3=dict(MY, coat=.34, skirt=.34, pattern=BABRI, over=belts(), head=dict(hat='wound', moustache='up', tone=.34, face=dict(nose=-.3, jaw=-.4, mature=.4, skin=.6))),
    rocketman=dict(MY, coat=.22, skirt=.22, pattern=BABRI, head=dict(hat='wound', moustache='down', tone=.26, face=dict(nose=.2, jaw=-.5, mature=.2, skin=.9))),
    rocketman2=dict(MY, coat=.28, skirt=.28, pattern=BABRI, head=dict(hat='wound', moustache='thin', tone=.18, face=dict(nose=-.2, jaw=.3, mature=-.6, skin=.8))),
    gunner=dict(MY, coat=.14, skirt=.14, barearms=True, head=dict(hat='wound', moustache='down', tone=.12, face=dict(jaw=.6, skin=.9))),
    gunner2=dict(MY, coat=.20, skirt=.20, barearms=True, head=dict(hat='wound', moustache='up', tone=.06, face=dict(nose=.3, jaw=-.2, mature=.5, skin=.8))),
    mhorse=dict(dress='kilt', coat=.20, skirt=.14, studs=True, braids=False, belt=True, sash=.0, head=dict(hat='wound', moustache='down', tone=.22, face=dict(skin=.6))),
    mhorse2=dict(dress='kilt', coat=.10, skirt=.08, studs=True, braids=False, belt=True, sash=.0, head=dict(hat='wound', moustache='up', tone=.08, face=dict(nose=.4, jaw=.4, skin=.7))),
    burhan=dict(dress='kilt', coat=.30, skirt=.20, studs=True, braids=False, belt=True, sash=.0, sword=True, head=dict(saffron=.55, hat='wound', moustache='up', tone=.05, face=dict(nose=.3, hook=.2, jaw=-.6, mature=-.6, skin=.3))),
    mysoreofficer=dict(coat=.10, skirt=.06, plain=True, sash=.0, belt=True, braids=False, sword=True, head=dict(hat='wound', moustache='down', beard='short', tone=.06, face=dict(nose=.4, hook=.3, jaw=.2, mature=.6, skin=.4))),
    mysoreminister=dict(coat=.03, skirt=.02, pattern=(46, .8), sash=.0, braids=False, head=dict(hat='wound', moustache='down', beard='short', age=1, tone=.03, face=dict(nose=.5, hook=.4, jaw=-.5, mature=1., skin=.3))),
    mysoreminister2=dict(coat=.12, skirt=.06, plain=True, sash=.0, braids=False, head=dict(hat='mughal', moustache='down', tone=.10, face=dict(nose=.1, jaw=.9, mature=.6, skin=.5))),
    munshi=dict(coat=.03, skirt=.02, plain=True, sash=.0, braids=False, jewel=False, head=dict(hat='wound', moustache='thin', tone=.02, face=dict(nose=.4, jaw=-.7, mature=.3, skin=.4))),
    lally=dict(EU, coat=.03, skirt=.03, leg=.0, over=coatfront(False, lace=True, coat=.03), sword=True, head=dict(hat=tricorne(), moustache=None, tone=.62, face=dict(nose=.5, hook=.3, brow=.2, chin=.3, jaw=.1, mature=.5, skin=-.6))),
    french=dict(EU, coat=.05, skirt=.05, leg=.0, over=coatfront(coat=.05), head=dict(hat=tricorne(), moustache=None, tone=.62, face=dict(nose=.1, jaw=.4, skin=-.6))),
    french2=dict(EU, coat=.03, skirt=.03, leg=.04, over=coatfront(coat=.03), head=dict(hat=tricorne(), moustache=None, tone=.62, face=dict(nose=-.3, jaw=-.3, mature=-.5, skin=-.5))),
    engineer=dict(EU, coat=.30, skirt=.30, leg=.02, over=coatfront(False, coat=.30), head=dict(hat=tricorne(), moustache=None, tone=.62, face=dict(nose=.4, hook=.2, jaw=-.4, mature=.3, skin=-.6))),
    frenchgunner=dict(EU, coat=.30, skirt=.30, leg=.02, over=coatfront(False, coat=.30), head=dict(hat=queue, moustache=None, face=dict(nose=.2, jaw=.5, mature=-.2, skin=-.5))),
    sepoy=dict(MY, coat=.36, skirt=.03, over=belts(), head=dict(hat=sepoycap, moustache='thin', tone=.66, face=dict(skin=.9))),
    sepoy2=dict(MY, coat=.36, skirt=.03, over=belts(), head=dict(hat=sepoycap, moustache='down', tone=.66, face=dict(nose=.3, jaw=.5, mature=.3, skin=.8))),
    sepoy3=dict(MY, coat=.36, skirt=.03, over=belts(), head=dict(hat=sepoycap, moustache=None, tone=.66, face=dict(nose=-.3, jaw=-.5, mature=-.8, skin=1.))),
    redcoat=dict(EU, coat=.36, skirt=.36, leg=.02, over=coatfront(coat=.36), head=dict(hat=tricorne(), moustache=None, tone=.66, face=dict(nose=.1, skin=-.7))),
    redcoat2=dict(EU, coat=.36, skirt=.36, leg=.02, over=coatfront(coat=.36), head=dict(hat=roundhat, moustache=None, tone=.62, face=dict(nose=-.4, jaw=.6, mature=-.4, skin=-.5))),
    compofficer=dict(EU, coat=.36, skirt=.36, leg=.0, sash=.55, over=coatfront(False, lace=True, coat=None), sword=True, head=dict(hat=tricorne(), moustache=None, tone=.66, face=dict(nose=.4, hook=.2, jaw=-.2, mature=.4, skin=-.6))),
    compofficer0=dict(EU, coat=.36, skirt=.36, leg=.0, sash=.0, over=coatfront(False, lace=True, coat=None), sword=True, head=dict(hat=tricorne(), moustache=None, tone=.66, face=dict(nose=.4, hook=.2, jaw=-.2, mature=.4, skin=-.6))),
    baillie=dict(EU, coat=.36, skirt=.36, leg=.0, sash=.55, over=coatfront(False, lace=True, coat=None), head=dict(hat=queue, moustache=None, face=dict(nose=.5, hook=.3, brow=.4, chin=.4, jaw=.3, mature=.8, skin=-.5))),
    braithwaite=dict(EU, coat=.36, skirt=.36, leg=.0, sash=.55, over=coatfront(False, lace=True, coat=None), head=dict(hat=queue, moustache=None, face=dict(nose=.2, hook=.0, brow=.1, chin=-.2, jaw=.8, mature=.6, skin=-.6))),
    braithwaite0=dict(EU, coat=.36, skirt=.36, leg=.0, sash=.0, over=coatfront(False, lace=True, coat=None), head=dict(hat=queue, moustache=None, face=dict(nose=.2, hook=.0, brow=.1, chin=-.2, jaw=.8, mature=.6, skin=-.6))),
    campbell=dict(EU, coat=.36, skirt=.36, leg=.0, sash=.55, over=coatfront(False, lace=True, coat=None), sword=True, head=dict(hat=tricorne(), moustache=None, tone=.66, face=dict(nose=.6, hook=.4, brow=.3, chin=.2, jaw=-.9, lip=-.3, mature=1., skin=-.6))),
    cornwallis=dict(EU, coat=.36, skirt=.36, leg=.0, sash=.55, big=.176, over=coatfront(False, lace=True, coat=None), sword=True, head=dict(hat=tricorne(True), moustache=None, tone=.66, face=dict(nose=.3, hook=.1, brow=.2, chin=.6, jaw=1.4, lip=.2, eye=-.2, mature=.9, skin=-.8))),
    haripant=dict(coat=.02, skirt=.02, plain=True, sash=.0, belt=True, sword=True, braids=False, head=dict(saffron=.55, hat='maratha', moustache='up', tone=.36, face=dict(nose=.3, hook=.3, brow=.2, jaw=.5, mature=.7, skin=.3))),
    prince=dict(coat=.02, skirt=.02, plain=True, sash=.0, braids=False, big=.22, head=dict(hat='mughal', moustache=None, tone=.02, face=dict(nose=-.5, hook=-.2, jaw=-.6, eye=.8, mature=-1., skin=.0))),
    ryot=dict(dress='dhoti', coat=.0, skirt=.04, jewel=False, head=dict(hat='wound', moustache='down', tone=.03, face=dict(jaw=-.3, mature=.5, skin=.9))),
    ryot2=dict(dress='dhoti', coat=.0, skirt=.10, jewel=False, head=dict(hat=turban(.0, False), moustache='thin', tone=.10, face=dict(nose=.2, jaw=.4, mature=-.3, skin=1.))),
    ryotold=dict(dress='dhoti', coat=.0, skirt=.03, jewel=False, over=shawl(.05, 0., None), head=dict(hat='wound', moustache='down', beard='short', age=1, tone=.02, face=dict(nose=.4, hook=.3, jaw=-.6, mature=1., skin=.8))),
    ryotwife=dict(dress='sari', coat=.22, skirt=.12, jewel=False, head=dict(hat='veil', moustache=None, tone=.08, face=dict(skin=.8))),
    ryotwife2=dict(dress='sari', coat=.08, skirt=.20, jewel=False, head=dict(hat='veil', moustache=None, tone=.16, face=dict(nose=.3, mature=.4, skin=.7))),
    grandam=dict(dress='sari', coat=.03, skirt=.02, jewel=False, head=dict(hat='veil', moustache=None, tone=.0, age=1, face=dict(nose=.4, hook=.3, jaw=-.4, mature=1., skin=.4))),
    mirasdar=dict(dress='dhoti_long', skirt=.02, jewel=True, over=shawl(.10), head=dict(hat='wound', moustache='down', tone=.04, face=dict(nose=.2, jaw=1.1, mature=.6, skin=.5))),
    painter=dict(dress='dhoti_long', skirt=.03, jewel=False, head=dict(saffron=.55, hat='wound', moustache='down', beard='short', tone=.04, face=dict(nose=.3, jaw=-.4, mature=.7, skin=.6))))


def tipu(s, at, k, flip=False, near=((-104, -620), (-40, -510)), far=((112, -620), (140, -500)), hands=('open', 'open'), turns=(.1, .1), old=False, **z): return one(s, 'tipu40' if old else 'tipu', at, k, flip, near, far, hands, turns, **z)
def rides(s, at, k, flip=False, old=False, **z):
    """Tipu Sultan on his grey horse."""
    z = {'legs': 'walk', 'tone': .22, 'hseed': 11, **z}; mounted(s, 'tipu40' if old else 'tipu', at, k, flip, **z)
def lancers(s, L, seed, who=('mhorse', 'mhorse2'), up_=820):
    """Mysore's horsemen with their long lances: (x, y, k, flip, legs)."""
    for i, (x, y, k, fl, legs) in enumerate(L): mounted(s, who[i % 2], (x, y), k, fl, near=((-150, -640), (-176, -760)), hands=(bj.spear_(s, (x, y), k, fl, up_=up_), 'reins'), legs=legs, tone=(.30, .10, .18)[i % 3], hseed=16 + i, seed=seed + i)


# ---------------------------------------------------------------- things
def musket(s, a, c, k=1., bits=(0., 1.), bay=True):
    """A musket from the butt a to the mouth c, the bayonet fixed."""
    gun(s, a, c, k, bits)
    if bay and bits[1] >= 1.: a_, c_ = V3(*a), V3(*c); d = unit(c_ - a_); n = V3(-d[1], d[0]); s.part([(*(c_ - d * 6 * k + n * 4 * k), 1), (*(c_ + d * 150 * k + n * 1 * k), 1), (*(c_ - d * 6 * k - n * 5 * k), 1)], .02, 1.8 * k ** .5, (), .2, 3 * k)
def shoulder(s, who, at, k, flip, seed, up_=0., low=False, **z):
    """A soldier who aims his musket; low: he holds it levelled at the hip, the bayonet forward."""
    j, g_ = (((-120, -610), (-70, -500)), ((120, -610), (236, -548 - up_))) if low else (((-40, -610), (76, -676 - up_ * .3)), ((130, -640), (250, -692 - up_))); A, B = G(at, k, flip, j), G(at, k, flip, g_); d = unit(B - A); a, c = A - d * 120 * k, B + d * 300 * k; L = np.linalg.norm(c - a); m = (np.linalg.norm(B - a) + np.linalg.norm(A - a)) / 2 / L
    return one(s, who, at, k, flip, j, g_, (('fist', lambda: musket(s, tuple(a), tuple(c), k, (0., m + .004), False), 5 * k), ('fist', lambda: musket(s, tuple(a), tuple(c), k, (m, 1.)), 5 * k)), (.0, .0), **{'tilt': 6, 'sword': False, 'shield': False, 'seed': seed, **z})
def ordered(s, who, at, k, flip, seed, **z):
    """A soldier with his musket upright beside him."""
    j = ((-124, -600), (-150, -640)); c = G(at, k, flip, j); return one(s, who, at, k, flip, j, ((104, -630), (140, -510)), (('fist', lambda: musket(s, (c[0], at[1] + 4), (c[0] + 4, at[1] - 900 * k), k), 5 * k), 'open'), (.2, .1), seed=seed, **{'sword': False, 'shield': False, **z})
def rocket(s, a, c, k=1., pennon=True, tone=.74):
    """A rocket of Mysore from the foot of its bamboo a to the nose of its iron case c: the case a hand and a half long, tied on with thongs of hide."""
    a, c = V3(*a), V3(*c); L = np.linalg.norm(c - a); d = unit(c - a); n = V3(-d[1], d[0]); q = lambda t, h: tuple(c - d * t * k + n * h * k); l = 150
    s.part([(*q(0, -15), 1), q(-9, 0), (*q(0, 15), 1), (*q(l, 16), 1), (*q(l, -16), 1)], tone, 2.6 * k ** .5, [([q(8, -6), q(l - 8, -6)], [.4, 1.6, .4])], .3, 6 * k)
    for t in (36, 104): s.part([(*q(t - 6, -19), 1), (*q(t + 6, -19), 1), (*q(t + 6, 15), 1), (*q(t - 6, 15), 1)], .1, 1.6 * k ** .5, (), .16, 3 * k)
    pl.stick(s, tuple(a), q(l - 4, 13), 6.5 * k, .16, 2.)
    if pennon: p0, p1 = V3(*q(l + 30, 0)), V3(*q(l + 88, 0)); sd = pennon if not isinstance(pennon, bool) else (-1 if d[0] > 0 else 1); tip = (p0 + p1) / 2 + V3(sd * 96 * k, 18 * k); s.part([(*p0, 1), tuple((p0 + tip) / 2 + (0, -6 * k)), (*tip, 1), tuple((p1 + tip) / 2 + (0, 8 * k)), (*p1, 1)], .16, 2. * k ** .5, [([tuple(p0 * .5 + p1 * .5 + (sd * 10 * k, 0)), tuple(tip - (sd * 30 * k, 0))], [.4, 1.4, .3])], .22, 6 * k, .5)
def onback(n=3, dy=0):
    """The rocket man's load: rockets in a sling on his back, the cases up."""
    def draw(ab):
        s = draw.s
        for i in range(n): a, c = ab((-156 - 20 * i, -400 + 16 * i + dy)), ab((-104 - 36 * i, -975 + 26 * i + dy)); rocket(s, a, c, draw.k * .9, False)
    return draw
def rocketeer(s, who, at, k, flip=False, seed=1, n=3, dy=0, **z):
    """A rocket man; his rockets hang behind him."""
    sg = -1 if flip else 1; f = onback(n, dy); f.s = s; f.k = k; r = one(s, who, at, k, flip, **{'seed': seed, **z}); ab = lambda p: (at[0] + p[0] * sg * k, at[1] + p[1] * k); f(ab); return r
def flight(s, pts, k=1., tone=.34, spark=True):
    """A rocket in the air: the smoke it leaves, thin where it was fired and broad behind the case, and the fire at its tail."""
    q = sp(pts, 60); d = unit(q[-1] - q[-4]); n = V3(-d[1], d[0]); c = q[-1]
    if spark: m = np.hypot(s.x - (c - d * 20 * k)[0], s.y - (c - d * 20 * k)[1]) < 15 * k; s.wash(m, None, .1, .8, .9, colour=True, rim=.1)
    s.part([(*(c + d * 46 * k), 1), (*(c + d * 6 * k + n * 9 * k), 1), (*(c - d * 10 * k + n * 9 * k), 1), (*(c - d * 10 * k - n * 9 * k), 1), (*(c + d * 6 * k - n * 9 * k), 1)], .8, 1.8 * k ** .5, (), .1, 3 * k)
    e = q[:-1][::-1]; s.B.stroke(e * s.u, np.interp(np.linspace(0, 1, len(e)), (0, .3, 1), (15, 10, 1.5)) * k, tone * s.pale, dry=.62, wet=.1, ends=(.02, .4)); s.pale *= .8; [pl.b(s, [tuple(p + n * z * (4 + 13 * i / len(e[6::4])) * k * math.sin(i * 1.7 + z)) for i, p in enumerate(e[6::4])], np.array([.6, 4., 9., 11.]) * k, tone=tone, dry=.7) for z in (-1, 1)]; pl.lay(s, tone * .6); s.pale /= .8
def squarefar(s, y, x0, x1, h=64, rows=2, tone=.42, seed=0):
    """A square of foot soldiers far off: close rows with their bayonets up, a flag in the middle."""
    for r in range(rows): s.army(y - r * h * .2, x0 + r * 14, x1 - r * 14, int((x1 - x0) / h * 2.4), h * (1. - .08 * r), tone, spears=True, flags=1 if r == rows - 1 else 0, foot=1.)
def hauled(s, x, y, k=1., flip=False, men=('gunner', 'gunner2', 'kushun2'), seed=1, up=.06, gap=250, cannon=True):
    """A gun drawn by its own crew: the men lean into one long rope, and no beast is harnessed."""
    sg = -1 if flip else 1; L = []
    for i, w in enumerate(men):
        at = (x + sg * (330 + gap * i) * k, y + 4); j = ((-110, -600), (-230, -520)); f_ = ((60, -610), (-60, -540)); L.append(G(at, k, flip, j)); one(s, w, at, k, flip, j, f_, ('fist', 'fist'), (.0, .0), lean=20, step=1.5, tilt=10, sword=False, seed=seed + i)
    pl.rope(s, [(x + sg * 236 * k, y - 150 * k)] + [tuple(p) for p in L], 4.4 * k)
    if cannon: pl.cannon(s, x, y, k, flip, up)
def coracle(s, x, y, w, crew=(), boatman=None, k=.7, tone=.2, seed=1, flip=False):
    """The round basket boat of the southern rivers: split bamboo woven like a basket, hide outside. y: the water line. crew: who sits in it, (who, dx, seed)."""
    h = w * .15; g = np.random.default_rng(seed); e = np.linspace(0, math.pi, 13); rim = [(x + w * .5 * math.cos(t), y - h * 1.05 - w * .045 * math.sin(t)) for t in e[::-1]]; hull = [(x - w * .5, y - h * 1.05, 1), *[(x - w * .5 * math.cos(t) * (1. - .10 * math.sin(t)), y - h * 1.05 + h * 1.5 * math.sin(t) ** .8) for t in e[1:-1]], (x + w * .5, y - h * 1.05, 1)]
    F = [([(x - w * .5 * math.cos(t), y - h), (x - w * .47 * math.cos(t), y - h * .4), (x - w * .40 * math.cos(t), y + h * .2)], [.5, 1.6, .4]) for t in np.linspace(.3, 2.84, 11)] + [([(x - w * .47, y - h * (.78 - .34 * i)), (x, y - h * (.62 - .36 * i)), (x + w * .47, y - h * (.78 - .34 * i))], [.4, 1.3, .4]) for i in range(2)]
    front = [(x - w * .5, y - h * 1.05, 1), *[(x - w * .5 * math.cos(t), y - h * 1.05 + w * .05 * math.sin(t)) for t in e[1:-1]], (x + w * .5, y - h * 1.05, 1), *[p for p in hull[-2:0:-1]]]
    m = s.part([p for p in front if p[1] < y + 2] if False else [(x - w * .5, y - h * 1.05, 1), *[(x - w * .5 * math.cos(t), y - h * 1.05 + w * .05 * math.sin(t)) for t in e[1:-1]], (x + w * .5, y - h * 1.05, 1), (x + w * .44, y - h * .3), (x + w * .36, y + 2, 1), (x - w * .36, y + 2, 1), (x - w * .44, y - h * .3)], tone, 3., [f for f in F], .3, 18)
    band(s.P, [(x - w * .5 * math.cos(t), y - h * 1.05 + w * .05 * math.sin(t) + 9) for t in e], 7, 12, m='stud'); s.P.ink()
    if boatman: boatman(x, y - h * .5)
    for who, dx, sd in crew: one(s, who, (x + dx, y - h * .2), k, flip if dx < w else not flip, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', sword=False, seed=sd)
    s.part([(*rim[0], 1), *rim[1:-1], (*rim[-1], 1), *[(x - w * .5 * math.cos(t), y - h * 1.05 + w * .05 * math.sin(t)) for t in e[::-1][1:-1]]], tone + .2, 2.2, (), .2, 10)
def upturned(s, x, y, w, tone=.2, seed=1):
    """A basket boat laid upside down to dry: a low dome, its ribs showing."""
    h = w * .24; e = np.linspace(0, math.pi, 11); o = [(x - w * .5, y, 1), *[(x - w * .5 * math.cos(t), y - h * math.sin(t) ** .7) for t in e[1:-1]], (x + w * .5, y, 1)]
    s.part(o, tone, 3., [([(x + w * .5 * c_ * .98, y - 3), (x + w * .4 * c_, y - h * .62), (x + w * .1 * c_, y - h * .97)], [.5, 1.6, .4]) for c_ in np.linspace(-.9, .9, 8)] + [([(x - w * .46, y - h * .3), (x, y - h * .46), (x + w * .46, y - h * .3)], [.4, 1.3, .4])], .3, 20)
def palmyra(s, x, y, h, tone=.8, seed=1):
    """The fan palm of the dry south: a straight dark trunk and a round head of stiff fans."""
    g = np.random.default_rng(seed + int(x)); c = V3(x + h * .02, y - h)
    for a in np.linspace(-3.3, .16, 11): r = h * g.uniform(.24, .32); t = c + V3(math.cos(a), math.sin(a) * .9) * r; [pl.b(s, [tuple(c), tuple(c + (t - c) * .5 + V3(-math.sin(a + z), math.cos(a + z)) * r * .05), tuple(t + V3(-math.sin(a), math.cos(a)) * r * z * 1.1)], [1.2, 2.6, .3], tone=tone, dry=.35) for z in (-.36, -.18, 0, .18, .36)]
    for a in (-3.3, .2, 2.6, .9): t = c + V3(math.cos(a), math.sin(a) * .9 + .5) * h * .13; pl.b(s, [tuple(c), tuple(t)], [2., 1.], tone=tone * .7, dry=.5)
    pl.lay(s, tone); pl.trunk(s, [(x, y), (x + h * .01, y - h * .5), (x + h * .02, y - h)], [h * .028, h * .022, h * .018], .34, 2.2, 10)
def farpalms(s, L, y, pale=.6):
    a = s.pale; s.pale = a * pale; [palmyra(s, x, y + d, h, .8, i) for i, (x, d, h) in enumerate(L)]; s.pale = a
def tank(s, y0, y1, x0=20, x1=1620): pl.water(s, y0, y1, x0, x1, .16, 40)


# ---------------------------------------------------------------- Pollilur, 10 September 1780
def pollilur_story_1(folder):
    """Nawab Haidar Ali comes down into the plain on his elephant, his horsemen and foot behind him as far as one can see."""
    s = Scene('pollilur_story_1', 12001); onelephant(s, (640, 1376), .92, 'haidar', driver='driver', legs='walk', seed=12002, m=.68, near=((-70, -260), (60, -230)), far=((110, -240), (200, -250)), hands=('open', 'open'), tilt=4)
    s.pale = .9; lancers(s, ((1440, 1360, .62, False, 'walk'),), 12004)
    s.pale = .62; s.army(1170, 760, 1640, 16, 76, .44, flags=2, foot=.5); s.army(1120, 700, 1640, 22, 52, .36, flags=3, foot=.6); s.army(1150, 20, 200, 4, 70, .4, flags=1, foot=.5); s.dust(1070, 1130, .24); s.pale = .5; s.hill([(-40, 1110), (60, 880), (230, 760), (420, 700), (560, 760), (700, 900), (860, 1010), (1010, 1090)], .14, 3., 30, 16, 5); farpalms(s, ((1180, 0, 230), (1290, 6, 190), (1500, 0, 250)), 1100); s.pale = 1.; far_(s, [1060, 1070, 1090, 1094, 1088, 1094, 1090]); GR(s, 1396); foot_(s, (60, 1590)); end(s, folder, 300, 111)
def pollilur_story_2(folder):
    """Tipu Sultan, not yet thirty, sits his horse and watches a rocket man hold up an iron-cased rocket on its bamboo; behind them a gun waits under cut branches beside the road."""
    s = Scene('pollilur_story_2', 12011); rides(s, (470, 1384), 1.0, False, near=((-108, -622), (0, -620)), hands=('open', 'reins'), seed=12012)
    at = (1020, 1384); k = .88; j = ((-110, -640), (-190, -700)); c = G(at, k, True, j); one(s, 'rocketman', at, k, True, j, ((104, -630), (140, -510)), (('fist', lambda: rocket(s, (c[0] + 10, at[1] + 2), (c[0] - 16, at[1] - 1180 * k), .9, False), 5 * k), 'open'), (.0, .1), tilt=-6, sword=False, seed=12013)
    s.pale = .85; pl.fern(s, 1390, 1316, 150, 6); pl.fern(s, 1560, 1318, 170, 7); pl.cannon(s, 1470, 1320, .62, True, .06); s.pale = .75; one(s, 'gunner', (1380, 1290), .56, True, pose='kneel', near=((0, -380), (120, -270)), far=((120, -340), (70, -210)), sword=False, seed=12014); pl.bush(s, 1500, 1290, 330, 230)
    s.pale = .6; farpalms(s, ((70, 0, 300), (240, 8, 220), (900, 0, 200)), 1100, 1.); s.pale = .5; s.army(1110, 300, 860, 9, 50, .36, flags=1, foot=0.); s.pale = 1.; far_(s, [1070, 1062, 1074, 1056, 1070, 1062, 1072]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 112)
def pollilur_story_3(folder):
    """A rocket man bends down and sets the fire to a rocket laid on a forked stick; a second one shades his eyes: far down the road the column closes up, and the first rocket is already in the air."""
    s = Scene('pollilur_story_3', 12021); at = (620, 1384); k = .96; j = ((150, -560), (290, -440)); c = G(at, k, False, j)
    rocketeer(s, 'rocketman', at, k, False, 12022, 2, near=((-90, -600), (-10, -480)), far=j, hands=('open', ('fist', lambda: (pl.stick(s, (c[0] - 20, c[1] - 8), (c[0] + 120, c[1] + 110), 3., .5), pl.flame(s, (c[0] + 124, c[1] + 112), 34)), 5)), turns=(.0, .3), lean=24, step=1.2, tilt=14, sword=False)
    pl.stick(s, (1100, 1394), (1106, 1236), 6, .3); [pl.stick(s, (1106, 1240), (1106 + d, 1180), 4.6, .3) for d in (-28, 28)]; rocket(s, (930, 1396), (1270, 1056), 1.05, 1)
    s.pale = .95; rocketeer(s, 'rocketman2', (230, 1380), .90, False, 12024, 3, near=((-10, -776), (112, -906)), far=((112, -620), (150, -500)), hands=('open', 'open'), turns=(-2.2, .1), tilt=-4, sword=False)
    s.pale = .6; squarefar(s, 1136, 1180, 1600, 66, 2, .44); s.dust(1090, 1150, .26); s.pale = .5; pl.hut(s, 840, 1096, 130, 80, things=False); pl.hut(s, 1000, 1088, 100, 64, things=False); farpalms(s, ((740, 0, 250), (1090, 4, 200), (1580, 0, 270)), 1094, 1.)
    s.pale = .8; flight(s, [(1020, 1040), (1080, 660), (1240, 430), (1490, 350)], 1.1); s.pale = 1.; far_(s, [1060, 1052, 1064, 1046, 1060, 1052, 1062]); GR(s, 1400); foot_(s, (40, 1600)); end(s, folder)
def pollilur_truth_1(folder):
    """The square from outside: the front rank with bayonets levelled, the second aiming over their shoulders; rockets come over in long curves of smoke, and far inside a tall cloud stands where a powder cart was."""
    s = Scene('pollilur_truth_1', 12031); shoulder(s, 'sepoy', (1010, 1384), .86, True, 12032, low=True, lean=8, step=1.); shoulder(s, 'sepoy3', (1330, 1392), .88, True, 12033, low=True, lean=8, step=1.); s.pale = .95; shoulder(s, 'redcoat', (1190, 1340), .78, True, 12034); shoulder(s, 'sepoy2', (1500, 1346), .78, True, 12035); s.pale = .85; ordered(s, 'compofficer', (1600, 1300), .68, True, 12036)
    s.pale = .8; pl.puffs_(s, (1330, 760), 620, 420, 5, .36); s.pale = .75; lancers(s, ((170, 1250, .34, False, 'stand'), (330, 1230, .30, False, 'walk'), (520, 1216, .26, False, 'stand')), 12037); s.pale = .5; s.army(1130, 20, 700, 12, 46, .4, flags=1, foot=.2)
    s.pale = .8; flight(s, [(60, 1000), (300, 520), (640, 300), (960, 330)], 1.1); flight(s, [(200, 1040), (380, 760), (600, 620), (800, 640)], .8); s.pale = .7; flight(s, [(20, 800), (260, 380), (560, 200), (800, 190)], .7); s.pale = 1.; s.dust(1080, 1150, .2); far_(s, [1066, 1058, 1070, 1052, 1066, 1058, 1068]); GR(s, 1400); foot_(s, (40, 700)); end(s, folder)
def pollilur_truth_2(folder):
    """A French officer in Mysore's service stands with a lifted hand between the horsemen and the men who have laid down their muskets; Colonel Baillie, wounded, sits upright beside his litter."""
    s = Scene('pollilur_truth_2', 12041); at = (740, 1384); j = ((130, -600), (250, -560)); c = G(at, .94, False, j); one(s, 'kushun2', at, .94, False, ((-104, -620), (-60, -500)), j, ('open', ('fist', lambda: pl.pot(s, c[0] + 40, c[1] + 30, 36, .08), 4)), (.1, .2), lean=10, tilt=12, sword=False, seed=12049); one(s, 'lally', (500, 1384), 1.0, True, ((-104, -620), (-60, -500)), ((140, -690), (250, -820)), ('open', 'open'), (.1, -.3), tilt=-2, seed=12042)
    one(s, 'baillie', (1130, 1344), 1., True, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', tilt=-4, sword=False, seed=12043); s.pale = .95; one(s, 'sepoy', (1370, 1380), .92, True, tilt=10, sword=False, seed=12044); s.pale = .9; one(s, 'redcoat2', (1530, 1356), .84, True, tilt=8, sword=False, seed=12045)
    [musket(s, (1180 + 60 * i, 1420 + 6 * (i % 2)), (1420 + 60 * i, 1404 + 6 * (i % 2)), 1., bay=False) for i in range(3)]
    s.pale = .9; lancers(s, ((180, 1384, .80, False, 'stand'),), 12046, up_=700)
    s.pale = .7; pl.litter(s, 1300, 1290, .62, .1, curtains=False); s.pale = .5; s.dust(1080, 1150, .2); farpalms(s, ((560, 0, 200), (900, 6, 240)), 1100, 1.); s.pale = 1.; far_(s, [1066, 1058, 1070, 1052, 1066, 1058, 1068]); GR(s, 1400); foot_(s, (40, 1600)); end(s, folder, 300, 113)
def pollilur_truth_3(folder):
    """Two of Sir Hector Munro's soldiers push a heavy gun down the bank into the tank of Kanchipuram; an officer looks back over his shoulder towards the north."""
    s = Scene('pollilur_truth_3', 12051); one(s, 'redcoat2', (330, 1384), .92, False, ((-20, -600), (130, -470)), ((130, -620), (270, -480)), ('fist', 'fist'), (.0, .0), lean=22, step=1.6, tilt=12, sword=False, seed=12052); one(s, 'sepoy2', (610, 1384), .90, False, ((-20, -560), (130, -440)), ((130, -580), (260, -450)), ('fist', 'fist'), (.0, .0), lean=24, step=1.6, tilt=12, sword=False, seed=12053)
    pl.cannon(s, 1040, 1424, 2.2, False, -.16); s.pale = .9; one(s, 'compofficer', (120, 1320), .72, False, look_back=True, tilt=4, seed=12054)
    s.pale = .9; tank(s, 1260, 1436, 1250, 1640); s.pale = .6; tank(s, 1130, 1260, 760, 1640); farpalms(s, ((240, 0, 300), (430, 10, 240), (640, 0, 200)), 1130, 1.); s.pale = .5; pl.forest(s, 1100, 800, 1640, 60, seed=4); s.pale = 1.; far_(s, [1090, 1084, 1092, 1100, 1100, 1100, 1100]); GR(s, 1402, 40, 1200); foot_(s, (40,)); pl.sun(s, 1330, 470, 56); end(s, folder, 320, 114)
def pollilur_truth_4(folder):
    """In the summer palace a painter on his scaffold paints the battle on the wall, riders and foot in long rows; a boy below grinds his colours."""
    s = Scene('pollilur_truth_4', 12061); at = (520, 1040); k = .9; f = ((140, -690), (270, -780)); c = G(at, k, False, f); one(s, 'painter', at, k, False, ((-104, -620), (-60, -500)), f, ('open', ('fist', lambda: pl.stick(s, (c[0] - 24, c[1] + 16), (c[0] + 70, c[1] - 44), 3., .5), 5)), (.1, .0), tilt=-8, seed=12062)
    s.part(pl.box(250, 1040, 800, 1066), .3, 3., [([(260, 1052), (790, 1054)], [.4, 1.4, .4])], .26, 8); [pl.stick(s, (x, 1066), (x + d, 1396), 9, .3) for x, d in ((290, -30), (760, 30))]; pl.stick(s, (270, 1240), (790, 1232), 6, .3); pl.ladder(s, (900, 1396), (800, 1050), 30, 8)
    one(s, 'boy', (1180, 1350), .62, True, ((-100, -250), (40, -160)), ((112, -250), (120, -150)), pose='sit', tilt=14, seed=12063); [pl.pot(s, x, 1386, r, t) for x, r, t in ((980, 26, .5), (1040, 20, .2), (1300, 30, .34), (1360, 22, .6), (1420, 26, .12))]
    [pl.pillar(s, x, 150, 1340, 34, 'wada', .14) for x in (90, 1540)]; s.part(pl.box(20, 96, 1620, 150), .16, 3., (), .24, 10)
    m = (s.x > 170) & (s.x < 1470) & (s.y > 220) & (s.y < 1000); within(s, m, lambda: (setattr(s, 'pale', .42), s.army(520, 200, 1440, 16, 90, .4, flags=2, foot=.0), s.army(760, 200, 1440, 20, 80, .4, flags=1, foot=1.), s.army(950, 760, 1440, 12, 70, .4, flags=1, foot=.3), setattr(s, 'pale', 1.)))
    s.pale = .7; [pl.b(s, [a_, ((a_[0] + c_[0]) / 2 + 2, (a_[1] + c_[1]) / 2 - 2), c_], [1.4, 2.4, 1.4], dry=.3) for a_, c_ in (((170, 220), (1470, 220)), ((1470, 220), (1470, 1000)), ((1470, 1000), (860, 1000)), ((170, 220), (170, 1000)))]; pl.lay(s); s.pale = 1.; pl.boards(s, 1398); end(s, folder)



# ---------------------------------------------------------------- Annagudi, 17 and 18 February 1782
def keeper(s, at, k, flip=False, seed=5, legs='walk', tone=.26):
    """An elephant of the Company's siege train with its keeper on the neck: calm, unhurt, scenery."""
    on = s.mount(at, k, flip); b = on((842, 206)); one(s, 'driver', (b[0], b[1] - 4), .5 * k / .9, flip, ((100, -190), (170, -196)), None, ('fist', None), (0., 0.), pose='sit', lean=8, seed=seed, over=None); s.elephant(at, k, flip, legs=legs, tone=tone, cloth=False, pattern=False)
def stubble(s, y0, y1, x0, x1, seed=3, tone=.8):
    """A burnt field: short black stalks in rows, ash between them."""
    g = np.random.default_rng(seed)
    for i in range(int((x1 - x0) * (y1 - y0) / 2600)): v = g.uniform(0, 1) ** .7; y = y0 + (y1 - y0) * v; x = g.uniform(x0, x1); h = (8 + 22 * v) * g.uniform(.6, 1.2); s.P.b([(x, y), (x + g.normal() * 3, y - h * .6), (x + g.normal() * 6, y - h)], [2.2 * (.4 + v), 1.2, .3], tone=g.uniform(.5, 1.) * tone * s.pale, dry=.3, n=6)
    s.P.ink()
    for i in range(7): y = y0 + (y1 - y0) * (i + .5) / 7; pl.b(s, [(x0 + g.uniform(0, 80), y), ((x0 + x1) / 2, y + g.normal() * 4), (x1 - g.uniform(0, 80), y + g.normal() * 3)], [.5, 5 + 6 * i / 7, .5], tone=.22, dry=.8)
    pl.lay(s, .3)
def tents(s, L, pale=.8):
    a = s.pale
    for i, (x, y, w, h) in enumerate(L): s.pale = a * (pale if y < 1280 else 1.); pl.belltent(s, x, y, w, h, flag=0, open=i % 2 == 0)
    s.pale = a
def spyglass(s, a, c, k=1.):
    """A small telescope of brass, drawn out."""
    a, c = V3(*a), V3(*c); m = a + (c - a) * .55; pl.stick(s, tuple(a), tuple(m), 7 * k, .5, 2.); pl.stick(s, tuple(m), tuple(c), 5 * k, .2, 1.8)
def annagudi_story_1(folder):
    """The Company's camp among the rice fields: tents in rows, guns parked, a sepoy on guard who leans on his musket and looks at nothing."""
    s = Scene('annagudi_story_1', 12101); ordered(s, 'sepoy2', (470, 1384), 1.0, False, 12102, lean=-3, tilt=8); s.pale = .95; pl.cannon(s, 900, 1380, .78, False, .04); pl.balls(s, 1060, 1392, 13)
    tents(s, ((1300, 1340, 190, 330), (1040, 1270, 130, 230), (1530, 1280, 130, 230), (820, 1230, 96, 170), (1250, 1220, 90, 160), (1430, 1214, 84, 150))); s.pale = .8; ordered(s, 'sepoy', (700, 1270), .56, True, 12104)
    s.pale = .6; palms(s, ((90, 0, 520, .1), (240, 10, 430, -.1), (1600, 0, 470, .12), (660, 0, 330, .08)), 1150); pl.field(s, 1150, 1260, 40, 700, 300, 9, .5); river(s, 1080, 1150, .6); s.pale = 1.; far_(s, [1050, 1042, 1054, 1036, 1050, 1042, 1052]); GR(s, 1398); foot_(s, (60, 1590)); pl.sun(s, 1020, 420, 56); end(s, folder, 300, 121)
def annagudi_story_2(folder):
    """Colonel Braithwaite turns away from a rich man of the country who points across the fields with his whole arm; a spy beside them folds his hands and smiles."""
    s = Scene('annagudi_story_2', 12111); one(s, 'mirasdar', (330, 1384), 1., False, ((-104, -620), (-60, -500)), ((150, -700), (300, -770)), ('open', 'point'), (.1, .0), lean=6, tilt=-4, head=dict(mouth=.7), seed=12112)
    one(s, 'braithwaite', (800, 1384), 1.02, False, ((-150, -640), (-250, -560)), ((112, -620), (150, -500)), ('open', 'open'), (.0, .1), tilt=6, sword=True, seed=12113); one(s, 'ryot2', (1230, 1384), .94, True, ((-10, -610), (110, -690)), ((120, -620), (150, -700)), ('open', 'open'), (.6, .6), lean=6, tilt=8, head=dict(mouth=1.), seed=12114)
    s.pale = .8; tents(s, ((1470, 1300, 150, 270), (1100, 1250, 100, 180)), 1.); s.pale = .6; palms(s, ((560, 0, 420, .1), (1600, 0, 380, -.1)), 1150); pl.field(s, 1150, 1290, 40, 1000, 700, 11, .5); s.pale = 1.; far_(s, [1060, 1052, 1064, 1046, 1060, 1052, 1062]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 122)
def annagudi_story_3(folder):
    """Tipu Sultan on his horse points forward, Monsieur Lally walks at his stirrup with a telescope, and a gun crew leans into the rope of its gun; far off a square is moving."""
    s = Scene('annagudi_story_3', 12121); rides(s, (430, 1384), .96, False, near=((-40, -650), (120, -690)), hands=('point', 'reins'), seed=12122); at = (850, 1384); k = .84; f = ((130, -620), (230, -560)); c = G(at, k, False, f); one(s, 'lally', at, k, False, ((-104, -620), (-60, -500)), f, ('open', ('fist', lambda: spyglass(s, (c[0] - 30, c[1] + 8), (c[0] + 110, c[1] - 30), k), 5 * k)), (.1, .0), step=1., tilt=-2, seed=12123)
    s.pale = .9; hauled(s, 1010, 1330, .6, False, ('gunner', 'gunner2'), 12124, gap=230); s.pale = .55; squarefar(s, 1120, 1180, 1620, 56, 2, .42); s.dust(1076, 1140, .26); s.army(1150, 20, 300, 7, 60, .4, flags=1, foot=.7); s.pale = .5; palms(s, ((700, 0, 300, .1), (1010, 4, 250, -.1)), 1100); s.pale = 1.; far_(s, [1050, 1042, 1054, 1036, 1050, 1042, 1052]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 123)
def annagudi_truth_1(folder):
    """Night. Sepoys of the square, grey with tiredness, stand with their bayonets outwards; one passes his water bottle to the next. Horsemen turn away in the dark."""
    s = Scene('annagudi_truth_1', 12131); pl.fire(s, (1120, 1400), .7); shoulder(s, 'sepoy', (560, 1384), .94, True, 12132, low=True, lean=4, tilt=10); a1 = (940, 1384); f = ((130, -620), (250, -590)); c = G(a1, .94, False, f)
    one(s, 'sepoy2', a1, .94, False, ((-104, -620), (-60, -500)), f, ('open', ('fist', lambda: skinbag(s, (c[0] + 60, c[1] + 4), .42, .2), 5)), (.1, .0), tilt=12, sword=False, seed=12133); one(s, 'sepoy3', (1300, 1384), .92, True, ((-104, -620), (-60, -500)), ((130, -620), (240, -600)), ('open', 'open'), (.1, .4), tilt=14, sword=False, seed=12134); s.pale = .9; ordered(s, 'redcoat2', (1540, 1360), .84, True, 12135, tilt=16)
    s.pale = .6; lancers(s, ((250, 1200, .32, True, 'walk'), (90, 1180, .28, True, 'walk')), 12136); s.pale = 1.; pl.glow(s, (1120, 1340), 240); GR(s, 1400); foot_(s, (40, 1600)); s.night(.44, 1110, None, 30, ((1120, 1300, 240),)); s.save(folder, 1404, 1438)
def annagudi_truth_2(folder):
    """Tipu Sultan has got down from his horse; at his sign a soldier of Mysore gives water to Colonel Braithwaite, who sits by the trail of a gun. Muskets lie in a row on the ground."""
    s = Scene('annagudi_truth_2', 12141); tipu(s, (400, 1384), 1.02, False, far=((140, -640), (280, -590)), hands=('open', 'open'), turns=(.1, .3), seed=12142); a1 = (800, 1384); f = ((140, -560), (260, -470)); c = G(a1, .92, False, f)
    one(s, 'kushun2', a1, .92, False, ((-104, -620), (-60, -500)), f, ('open', ('fist', lambda: skinbag(s, (c[0] + 56, c[1] + 10), .44, .5), 5)), (.1, .2), lean=16, tilt=12, sword=False, seed=12143); one(s, 'braithwaite0', (1160, 1344), 1., True, ((-100, -250), (0, -190)), ((120, -300), (220, -330)), ('open', 'open'), (.0, -.4), pose='sit', tilt=-8, sword=False, seed=12144)
    s.pale = .95; pl.cannon(s, 1440, 1350, .86, False, .05); [musket(s, (560 + 44 * i, 1410 + 5 * (i % 2)), (720 + 44 * i, 1396 + 5 * (i % 2)), .8, bay=False) for i in range(4)]; s.pale = .8; s.horse((130, 1320), .66, False, legs='stand', tone=.22, seed=11, cloth=True); one(s, 'kushun3', (300, 1310), .66, True, seed=12146, sword=False)
    s.pale = .5; s.army(1120, 700, 1600, 12, 60, .4, flags=1, foot=.5); palms(s, ((620, 0, 300, .1), (1560, 0, 330, -.1)), 1100); s.pale = 1.; far_(s, [1050, 1042, 1054, 1036, 1050, 1042, 1052]); GR(s, 1400); foot_(s, (60, 1590)); end(s, folder, 300, 124)
def annagudi_truth_3(folder):
    """A farmer and his wife stand at the edge of a burnt rice field; the grain jar beside them is empty, and the rope at the post holds nothing."""
    s = Scene('annagudi_truth_3', 12151); one(s, 'ryot', (330, 1384), 1., False, ((-104, -620), (-60, -500)), ((112, -620), (150, -500)), ('open', 'open'), (.1, .1), tilt=10, seed=12152); one(s, 'ryotwife', (590, 1384), .96, False, ((-60, -600), (50, -690)), ((112, -620), (150, -530)), ('open', 'open'), (.4, .1), tilt=6, seed=12153)
    pl.pot(s, 800, 1376, 62, .3); pl.stick(s, (1010, 1396), (1014, 1230), 8, .3); pl.rope(s, [(1014, 1260), (1040, 1340), (1100, 1392), (1190, 1398)], 3.6)
    s.pale = .85; stubble(s, 1180, 1380, 900, 1640, 4); s.pale = .7; stubble(s, 1120, 1180, 500, 1640, 5, .6); s.pale = .6; sj.ruin(s, 1330, 1120, 130, 100, 3); pl.smoke_(s, (1180, 1110), 260, 3, .14); palms(s, ((110, 0, 420, .1), (1590, 0, 360, -.1)), 1130); s.pale = 1.; far_(s, [1066, 1058, 1070, 1052, 1066, 1058, 1068]); GR(s, 1400, 40, 900); foot_(s, (60,)); pl.sun(s, 1260, 760, 60); end(s, folder, 300, 125)
def annagudi_truth_4(folder):
    """Night in the camp near Chittoor. Two ministers stand before the closed curtain of the Nawab's tent, a lamp burning inside; a rider with a letter gallops off into the dark."""
    s = Scene('annagudi_truth_4', 12161); one(s, 'mysoreminister', (560, 1384), .98, False, ((-60, -600), (60, -560)), ((112, -610), (130, -540)), ('open', 'open'), (.3, .3), tilt=6, seed=12162); one(s, 'mysoreminister2', (1190, 1384), .98, True, ((-104, -620), (-60, -500)), ((112, -620), (150, -500)), ('open', 'open'), (.1, .1), look_back=True, seed=12163)
    s.pale = .9; pl.curtain(s, 700, 1040, 560, 1330, 0, .10, (50, 1.)); pl.pavilion(s, 870, 1340, 520, 800, door=False, flag=0); s.pale = .6; mounted(s, 'courier18', (200, 1200), .34, True, legs='gallop', seed=12164); tents(s, ((1500, 1230, 90, 150), (1380, 1210, 70, 120)), 1.); [pl.fire(s, (x, 1200), .16) for x in (60, 1600)]
    s.pale = 1.; pl.glow(s, (870, 1000), 420); GR(s, 1400); s.night(.46, 1120, None, 40, ((870, 1000, 360),)); s.save(folder, 1404, 1438)


# ---------------------------------------------------------------- Mangalore, 20 May 1783 to 30 January 1784
def seafort(s, x0, x1, y, h, gate=None, flag=None, seed=4):
    """The fort of Mangalore: low walls of red stone with round corner towers by the river mouth."""
    [pl.bastion(s, x, y, h * 1.2, h * .34, None, .22, line=2.6, seed=seed + i, flag=None) for i, x in enumerate((x0 + h * .34, x1 - h * .34))]
    if gate: pl.gate(s, gate, y, h * 1.5, 'maratha', open=1., tone=.22)
    if flag: pl.banner(s, (flag, y - h), (flag, y - h * 2.2), h * .4, .1, 0., kind='long')
    pl.wall(s, (x0, y), (x1, y), h, h, 5, .18, 'round', h * .2, 2.6, seed)
def rainsky(s, tone=.3, y1=760, n=360):
    """Heavy cloud of the monsoon and the rain that falls from it."""
    pl.night(s, tone, y1, None, 0, (), clouds=True); pl.rain(s, n, .24)
def mangalore_story_1(folder):
    """Before the hill fort of Bednore the Company's garrison marches out; General Matthews, at its head, lowers his sword before Tipu Sultan, who sits his horse and does not smile."""
    s = Scene('mangalore_story_1', 12201); rides(s, (400, 1384), .98, False, seed=12202); at = (940, 1384); k = .96; j = ((-110, -610), (-150, -480)); c = G(at, k, True, j); one(s, 'compofficer0', at, k, True, j, ((112, -620), (150, -500)), (('fist', lambda: drawn(s, tuple(c), 2.0, 300, k)(), 5 * k), 'open'), (.0, .1), tilt=10, sword=False, seed=12203)
    s.pale = .92; ordered(s, 'redcoat', (1230, 1360), .84, True, 12204); ordered(s, 'sepoy', (1420, 1340), .78, True, 12205); s.pale = .82; ordered(s, 'redcoat2', (1570, 1316), .70, True, 12206)
    s.pale = .55; pl.gate(s, 1330, 1130, 250, 'maratha', open=1.); pl.wall(s, (900, 1130), (1210, 1130), 150, 150, 5, .18, 'round', 34, 2.6, 4); pl.wall(s, (1450, 1130), (1660, 1130), 150, 150, 5, .18, 'round', 34, 2.6, 5); s.pale = .5; pl.forest(s, 1130, 20, 900, 110, seed=3); s.hill([(-40, 1130), (160, 900), (460, 780), (800, 760), (1200, 800), (1500, 900), (1680, 1000), (1680, 1130)], .12, 3., 30, 20, 5); s.pale = 1.; GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 131)
def mangalore_story_2(folder):
    """A French engineer kneels with pegs and a measuring cord where the battery shall stand; soldiers of Mysore fill great baskets with earth."""
    s = Scene('mangalore_story_2', 12211); at = (400, 1384); f = ((120, -340), (230, -200)); c = G(at, 1., False, f); one(s, 'engineer', at, 1., False, ((0, -380), (120, -270)), f, ('open', ('fist', lambda: pl.stick(s, (c[0], c[1] - 30), (c[0] + 6, c[1] + 110), 5, .3), 5)), (.0, .0), pose='kneel', tilt=14, seed=12212); pl.rope(s, [(c[0] + 4, c[1] + 70), (800, 1392), (1090, 1384)], 2.6); pl.stick(s, (1090, 1310), (1094, 1398), 5, .3)
    pl.gabion(s, 1250, 1396, 190, 230); s.pale = .95; a1 = (1480, 1384); j = ((-30, -640), (-150, -700)); one(s, 'gunner', a1, .92, True, j, ((120, -640), (30, -720)), ('fist', 'fist'), (.0, .0), lean=10, tilt=12, sword=False, seed=12213, behind=None); cb = G(a1, .92, True, j); pl.basket(s, cb[0] + 40, cb[1] - 10, 120, 80); s.pale = .9; pl.gabion(s, 1010, 1330, 150, 180); one(s, 'gunner2', (800, 1320), .74, False, ((-104, -620), (-60, -500)), ((130, -600), (240, -520)), ('open', 'open'), lean=16, sword=False, seed=12214)
    s.pale = .5; seafort(s, 620, 1040, 1090, 80, flag=830); pl.ship(s, 300, 1080, 250, False, .26, 5, furled=True); pl.waves(s, 1130, 30, 1610, 18, 2, 70, .6); palms(s, ((1150, 0, 330, .1), (1560, 0, 380, -.12)), 1110); s.pale = 1.; GR(s, 1402); foot_(s, (60, 1590)); s.pale = .7; pl.banner(s, (1290, 1150), (1294, 800), 120, .12, .55, 1.0, kind='long'); s.pale = 1.; end(s, folder, 300, 132)
def mangalore_story_3(folder):
    """The first rain. Tipu Sultan looks at the black sky over the sea, and beside him a French officer reads a letter and does not look up."""
    s = Scene('mangalore_story_3', 12221); tipu(s, (520, 1384), 1.04, False, tilt=-12, seed=12222); at = (980, 1384); k = .98; f = ((130, -640), (220, -700)); c = G(at, k, True, f); one(s, 'lally', at, k, True, ((-60, -620), (60, -640)), f, ('open', ('open', lambda: s.letter((c[0] - 16, c[1] - 6), .2, 1.2), 0)), (.3, -.2), tilt=20, head=dict(face=dict(nose=.1, jaw=.8, mature=-.2, skin=-.6)), seed=12223)
    s.pale = .8; pl.gabion(s, 1330, 1380, 170, 200); pl.gabion(s, 1500, 1376, 160, 190); pl.cannon(s, 1420, 1300, .5, True, .08); s.pale = .5; seafort(s, 60, 420, 1100, 76, flag=240); pl.waves(s, 1150, 30, 1610, 20, 3, 70, .7); palms(s, ((1240, 0, 360, .14), (1580, 0, 330, .1)), 1110); s.pale = 1.; GR(s, 1400); pl.splashes(s, 1398, 60, 1580, 20); rainsky(s, .34, 820); s.save(folder, 1410, 1440)
def mangalore_truth_1(folder):
    """French gunners walk away from their siege gun in the rain, their coats over their arms; a gunner of Mysore, the rammer still in his hand, looks after them."""
    s = Scene('mangalore_truth_1', 12231); at = (1150, 1384); j = ((-124, -600), (-150, -640)); c = G(at, .96, True, j); one(s, 'gunner', at, .96, True, j, ((104, -630), (140, -510)), (('fist', lambda: (pl.stick(s, (c[0], at[1] + 4), (c[0] - 6, at[1] - 1000), 6, .3), s.part(pl.box(c[0] - 22, at[1] - 1060, c[0] + 10, at[1] - 990), .5, 2.4, (), .3, 8)), 5), 'open'), (.2, .1), sword=False, seed=12232); pl.cannon(s, 1400, 1396, 1.04, False, .12); pl.gabion(s, 1590, 1340, 150, 210)
    for i, (w, x, y, k) in enumerate((('frenchgunner', 640, 1384, .92), ('french2', 330, 1370, .86), ('french', 110, 1350, .78))): s.pale = 1. - .06 * i; a1 = (x, y); f = ((100, -600), (190, -560)); c1 = G(a1, k, True, f); one(s, w, a1, k, True, ((-104, -620), (-60, -500)), f, ('open', 'open'), (.1, .5), step=1.2, tilt=14, look_back=i == 0, coat=.04 if i == 0 else None or WHO[w]['coat'], behind=None, seed=12233 + i); s.part([(c1[0] - 60 * k, c1[1] - 30 * k, 1), (c1[0] + 50 * k, c1[1] - 40 * k, 1), (c1[0] + 70 * k, c1[1] + 190 * k), (c1[0] - 10 * k, c1[1] + 250 * k, 1), (c1[0] - 80 * k, c1[1] + 170 * k)], .3, 2.8, [([(c1[0] - 30 * k, c1[1]), (c1[0] - 20 * k, c1[1] + 200 * k)], [.5, 1.8, .4]), ([(c1[0] + 20 * k, c1[1]), (c1[0] + 30 * k, c1[1] + 190 * k)], [.5, 1.8, .4])], .26, 16)
    s.pale = .5; seafort(s, 500, 900, 1090, 76); pl.waves(s, 1140, 30, 1000, 18, 2, 70, .6); s.pale = 1.; GR(s, 1400); pl.splashes(s, 1398, 60, 1580, 24); s.pale = .7; pl.banner(s, (1230, 1180), (1234, 800), 120, .12, .55, 0.3, kind='long'); s.pale = 1.; rainsky(s, .3, 760, 420); s.save(folder, 1410, 1440)
def mangalore_truth_2(folder):
    """Colonel Campbell's garrison marches out of the gate with its flag and its muskets shouldered, thin men in step behind a drummer; soldiers of Mysore stand in a row and let them pass."""
    s = Scene('mangalore_truth_2', 12241); ordered(s, 'kushun', (250, 1384), 1., False, 12242); s.pale = .96; ordered(s, 'kushun3', (60, 1370), .94, False, 12243); s.pale = 1.
    at = (720, 1384); k = .92; j = ((-110, -610), (-150, -480)); c = G(at, k, True, j); one(s, 'campbell', at, k, True, j, ((112, -620), (150, -500)), (('fist', lambda: drawn(s, tuple(c), 1.9, 280, k)(), 5 * k), 'open'), (.0, .1), step=1., tilt=4, sword=False, seed=12244)
    for i, (w, x, y, kk) in enumerate((('redcoat', 1000, 1376, .88), ('sepoy3', 1200, 1362, .84), ('redcoat2', 1380, 1346, .80))): s.pale = .96 - .05 * i; a1 = (x, y); jj = ((-90, -640), (-60, -760)); cc = G(a1, kk, True, jj); one(s, w, a1, kk, True, jj, ((112, -620), (150, -500)), (('fist', lambda cc=cc, kk=kk: musket(s, (cc[0] - 14 * kk, cc[1] + 150 * kk), (cc[0] + 60 * kk, cc[1] - 560 * kk), kk), 5 * kk), 'open'), (.0, .1), step=1.2, tilt=6, sword=False, seed=12245 + i)
    pl.banner(s, (1290, 1350), (1300, 560), 150, .12, 0., kind='long'); s.pale = .6; pl.gate(s, 1460, 1250, 420, 'maratha', open=1.); pl.wall(s, (900, 1250), (1300, 1250), 270, 270, 6, .18, 'round', 54, 3., 4); s.pale = .5; pl.waves(s, 1150, 30, 860, 18, 2, 70, .6); pl.ship(s, 330, 1100, 230, True, .26, 5); s.pale = 1.; GR(s, 1400); foot_(s, (500, 1600)); end(s, folder, 300, 133)
def mangalore_truth_3(folder):
    """An officer of Mysore turns out an officer's knapsack over an open chest, and coins fall from it; the Company's officer looks at the ground."""
    s = Scene('mangalore_truth_3', 12251); at = (520, 1384); f = ((150, -640), (280, -600)); c = G(at, 1., False, f); one(s, 'mysoreofficer', at, 1., False, ((-20, -620), (150, -560)), f, ('fist', ('fist', lambda: s.part([(c[0] - 80, c[1] - 30, 1), (c[0] + 60, c[1] - 50, 1), (c[0] + 90, c[1] + 60), (c[0] + 50, c[1] + 150, 1), (c[0] - 70, c[1] + 140, 1), (c[0] - 100, c[1] + 50)], .3, 3., [([(c[0] - 60, c[1]), (c[0] - 40, c[1] + 120)], [.5, 2., .4]), ([(c[0] + 30, c[1] - 20), (c[0] + 40, c[1] + 120)], [.5, 2., .4])], .28, 18), 6)), (.3, .2), tilt=14, seed=12252)
    [s.part([(c[0] - 30 + 26 * i + 9 * math.cos(t), c[1] + 190 + 60 * (i % 3) + 9 * math.sin(t)) for t in np.linspace(0, 6.28, 9)[:-1]], .04, 1.6, (), .2, 4, .5 * (i % 2)) for i in range(5)]; pl.chest(s, 800, 1396, 300, 190, open=True); coins(s, 800, 1250, 220)
    one(s, 'compofficer', (1180, 1384), .98, True, ((-104, -620), (-60, -500)), ((112, -620), (150, -500)), ('open', 'open'), (.1, .1), tilt=24, sword=False, head=dict(hat=queue), seed=12253); s.pale = .9; ordered(s, 'kushun2', (1480, 1350), .82, True, 12254)
    s.pale = .55; pl.wall(s, (-20, 1190), (1660, 1190), 330, 330, 7, .16, 'round', 70, 3., 6); s.pale = 1.; GR(s, 1400); foot_(s, (60, 1590)); end(s, folder)
def mangalore_truth_4(folder):
    """Years later an old man and his wife come back to their house on the coast: the roof has fallen in, grass grows on the step, and he lays his hand on the door post."""
    s = Scene('mangalore_truth_4', 12261); x, y, w, h = 1130, 1350, 640, 520; one(s, 'ryotold', (700, 1384), 1., False, ((-104, -620), (-60, -500)), ((140, -680), (250, -740)), ('open', 'open'), (.1, -.4), tilt=8, seed=12262); one(s, 'grandam', (400, 1384), .94, False, ((-60, -600), (50, -690)), ((112, -620), (150, -530)), ('open', 'open'), (.4, .1), tilt=10, seed=12263); bundle(s, 250, 1390, 60)
    [s.part(pl.box(x - w * .3 + d * w * .1 - 9, y - h * .57, x - w * .3 + d * w * .1 + 9, y), .3, 2.4, (), .2, 4) for d in (-1, 1)]; s.part(pl.box(x - w * .4, y - h * .57, x - w * .2, y), .84, 2.8, (), .1, 10); [s.grass(x - w * .3 + d, y + 6, .8, 10) for d in (-70, -20, 40, 90, 200, 330)]
    s.part([(x - w * .46, y - h * .62, 1), (x - w * .1, y - h * .66), (x + w * .04, y - h * .5, 1), (x + w * .2, y - h * .58), (x + w * .36, y - h * .36, 1), (x + w * .46, y - h * .4, 1), (x + w * .46, y, 1), (x - w * .46, y, 1)], .08, 3.2, [([(x - w * .1, y - 40), (x + w * .2, y - 44)], [.4, 1.3, .4]), ([(x + w * .1, y - h * .4), (x + w * .14, y - h * .2), (x + w * .1, y - 30)], [.4, 1.6, .4])], .26, 40); [pl.stick(s, (x + w * .05 + 60 * i, y - h * .5 + 20 * i), (x + w * .36 + 30 * i, y - h * .78 + 60 * i), 7, .4) for i in range(2)]
    s.pale = .6; palms(s, ((90, 0, 560, .1), (1560, 10, 620, -.12), (880, 0, 430, .1)), 1180); pl.waves(s, 1150, 30, 1610, 18, 2, 70, .6); s.pale = 1.; GR(s, 1398); foot_(s, (60, 1590)); pl.sun(s, 1060, 430, 60); end(s, folder, 300, 134)



# ---------------------------------------------------------------- The Tungabhadra, August 1786
def paddle(s, a, c, k=1.):
    """A boatman's paddle from the grip a to the end of its round blade c."""
    a, c = V3(*a), V3(*c); d = unit(c - a); n = V3(-d[1], d[0]); q = lambda t, w: tuple(c - d * t * k + n * w * k); s.part([q(0, 0), q(16, 30), q(70, 34), (*q(120, 9), 1), (*q(120, -9), 1), q(70, -34), q(16, -30)], .2, 2.6 * k ** .5, [([q(10, 0), q(110, 0)], [.4, 1.5, .4])], .26, 10 * k); pl.stick(s, tuple(a), q(116, 0), 7 * k, .2, 2.)
def ferry(s, x, y, w, crew=('kushun', 'kushun2', 'kushun3'), k=None, seed=1, flip=False, man='ryot2'):
    """A basket boat on the water with its load: soldiers who sit close, and the boatman who stands with his paddle."""
    k = k or w / 760; h = w * .15; sg = -1 if flip else 1; top = y - h * 1.0 + w * .04; at = (x + sg * w * .34, y - h * .1); j = ((90, -600), (190, -500)); f = ((130, -640), (230, -600)); c = G(at, k, flip, j)
    coracle(s, x, y, w, seed=seed)
    within(s, s.y < top, lambda: (one(s, man, at, k, flip, j, f, (('fist', lambda: paddle(s, (c[0] - sg * 40 * k, c[1] - 240 * k), (c[0] + sg * 96 * k, y + 60 * k), k), 5 * k), 'fist'), (.0, .0), lean=8, tilt=6, seed=seed + 1), [one(s, w_, (x - sg * w * (.26 - .22 * i), y + h * .1), k, flip, ((-100, -250), (0, -190)), ((112, -250), (60, -180)), pose='sit', sword=False, seed=seed + 2 + i) for i, w_ in enumerate(crew)]))
    e = np.linspace(0, math.pi, 13); s.part([(x - w * .5, y - h * 1.05, 1), *[(x - w * .5 * math.cos(t), y - h * 1.05 - w * .045 * math.sin(t)) for t in e[1:-1]], (x + w * .5, y - h * 1.05, 1), *[(x + w * .5 * math.cos(t), y - h * 1.05 + w * .05 * math.sin(t)) for t in e[1:-1]]], .4, 2.2, (), .2, 10)
    [pl.b(s, [(x - a * w, y + q_ + 6), (x - a * .4 * w, y + q_ - 4), (x + a * .3 * w, y + q_ + 6), (x + a * w, y + q_)], [.4, 3. - q_ / 20, .5], dry=.4, tone=.8) for q_, a in ((4, .5), (22, .62), (42, .46))]; pl.lay(s)
def raft(s, x, y, k=.6, seed=1):
    """A raft of bound logs with one gun on it and two men who pole it."""
    one(s, 'gunner', (x - 250 * k, y - 16 * k), k * .9, False, ((-60, -600), (60, -520)), ((120, -640), (200, -560)), (('fist', lambda: pl.stick(s, (x - 130 * k, y - 760 * k), (x - 250 * k, y + 60 * k), 5 * k, .3), 4), 'fist'), (.0, .0), lean=10, sword=False, seed=seed); pl.cannon(s, x + 60 * k, y - 18 * k, k, False, .04)
    [s.part([(x - 380 * k, y - 22 * k + 12 * i * k, 1), (x + 400 * k, y - 24 * k + 12 * i * k, 1), (x + 404 * k, y - 8 * k + 12 * i * k, 1), (x - 384 * k, y - 6 * k + 12 * i * k, 1)], .3, 2.2, (), .26, 6) for i in range(2)]; [pl.b(s, [(x - a * 500 * k, y + q_ + 10), (x, y + q_ + 4), (x + a * 500 * k, y + q_ + 8)], [.4, 2.6, .5], dry=.4, tone=.8) for q_, a in ((4, 1.), (22, .8))]; pl.lay(s)
def frame_(s, x, y, w):
    """The frame of a basket boat, half woven: ribs of split bamboo that stand up from a ring."""
    for i, t in enumerate(np.linspace(.2, 2.94, 12)): pl.b(s, [(x - w * .5 * math.cos(t), y), (x - w * .52 * math.cos(t), y - w * .16), (x - w * .46 * math.cos(t) + 6 * math.sin(i), y - w * (.3 + .06 * math.sin(i * 2.2)))], [2.4, 2., .8], tone=.7, dry=.3)
    pl.lay(s); e = np.linspace(0, math.pi, 11); [s.part([(x - w * .5, y - d, 1), *[(x - w * .5 * math.cos(t), y - d + w * .05 * math.sin(t)) for t in e[1:-1]], (x + w * .5, y - d, 1), *[(x + w * .5 * math.cos(t), y - d + w * .05 * math.sin(t) + 12) for t in e[1:-1]]], .16, 2.2, (), .2, 8) for d in (10, w * .12)]
def tungabhadra_story_1(folder):
    """Hari Pant, the Peshwa's general, and a commander of the Nizam sit their horses side by side and look up at the red cliffs of Badami with its fort on top."""
    s = Scene('tungabhadra_story_1', 12301); mounted(s, 'haripant', (420, 1384), .94, False, near=((-108, -622), (0, -620)), hands=('open', 'reins'), tone=.10, hseed=7, tilt=-8, seed=12302); s.pale = .96; mounted(s, 'deccan', (900, 1372), .88, False, near=((-60, -660), (80, -720)), hands=('point', 'reins'), tone=.30, hseed=9, tilt=-8, seed=12303)
    s.pale = .75; bj.riders(s, ((150, 1250, .36, False, 'stand'), (40, 1230, .32, False, 'stand')), 12304); s.pale = .6; at = pl.tableland(s, (1080, 1560), (960, 1700), 520, 1130, steps=((0, .5), (.62, .2)), trees=10, seed=6, cliff=.5); pl.farfort(s, at, 1120, 1520, 40, towers=5, house=1); s.pale = .5; at2 = pl.tableland(s, (560, 900), (440, 1010), 760, 1130, steps=((0, .4),), trees=8, seed=9, cliff=.4); s.pale = 1.; far_(s, [1090, 1084, 1092, 1100, 1100, 1100, 1100]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 141)
def tungabhadra_story_2(folder):
    """Rain. Tipu Sultan stands on the southern bank beside his horse and looks over the wide brown river; a soldier holds the reins."""
    s = Scene('tungabhadra_story_2', 12311); tipu(s, (1080, 1384), 1.02, False, near=((-104, -620), (-60, -500)), far=((112, -620), (150, -500)), old=False, tilt=-2, seed=12312); a1 = (700, 1380); j = ((-120, -640), (-230, -610)); one(s, 'kushun', a1, .92, False, j, ((112, -620), (150, -500)), ('fist', 'open'), (.0, .1), sword=False, seed=12313); c = G(a1, .92, False, j)
    s.pale = .95; s.horse((330, 1360), .80, False, legs='stand', tone=.22, seed=11, cloth=True, reins=tuple(c)); s.pale = .7; pl.water(s, 1120, 1320, 20, 1640, .2, 80); s.pale = .45; pl.camp(s, 1100, 900, 1600, 9, 34, .1, 3, 2, 1); pl.forest(s, 1104, 20, 860, 46, seed=5); s.pale = 1.; GR(s, 1400); foot_(s, (60, 1590)); pl.splashes(s, 1398, 60, 1580, 20); rainsky(s, .3, 760, 400); s.save(folder, 1410, 1440)
def tungabhadra_story_3(folder):
    """Boat builders on the bank: one man stretches a hide over a round frame of split bamboo, another weaves; finished boats lie upside down in a row like great shields, and one is carried off on a man's head."""
    s = Scene('tungabhadra_story_3', 12321); one(s, 'ryot', (330, 1384), 1., False, ((-20, -600), (130, -520)), ((130, -620), (270, -520)), ('open', 'open'), (.4, .4), lean=18, tilt=14, seed=12322); upturned(s, 700, 1398, 470, .24, 2)
    one(s, 'ryot2', (1260, 1350), .96, True, ((-100, -300), (60, -250)), ((112, -320), (200, -270)), ('fist', 'fist'), (.2, .2), pose='sit', tilt=14, seed=12323); frame_(s, 1040, 1398, 300)
    s.pale = .85; [upturned(s, x, y, w, .2, 3 + i) for i, (x, y, w) in enumerate(((560, 1250, 250), (820, 1240, 230), (1050, 1232, 210)))]; a2 = (1480, 1300); one(s, 'ryotold', a2, .76, False, ((-150, -760), (-70, -890)), ((130, -760), (80, -890)), ('open', 'open'), (.0, .0), step=1.2, seed=12324); upturned(s, a2[0] + 10, a2[1] - 900 * .76, 300, .22, 7)
    s.pale = .6; pl.bamboo(s, 130, 1250, 640, 9); river(s, 1090, 1190, .6); s.pale = .5; pl.forest(s, 1090, 700, 1640, 50, seed=5); s.pale = 1.; GR(s, 1402); foot_(s, (60, 1590)); pl.sun(s, 1240, 400, 56); end(s, folder, 300, 142)
def tungabhadra_truth_1(folder):
    """First light. Round basket boats full of soldiers turn slowly as they cross, a boatman with a paddle in each; a gun crosses on a raft."""
    s = Scene('tungabhadra_truth_1', 12331); ferry(s, 520, 1350, 700, seed=12332); s.pale = .88; ferry(s, 1230, 1250, 400, ('kushun2', 'kushun'), seed=12340, man='ryot'); s.pale = .7; raft(s, 760, 1150, .34, 12346); s.pale = .6; ferry(s, 240, 1140, 200, ('kushun3',), seed=12350); ferry(s, 1490, 1130, 170, ('kushun',), seed=12354)
    s.pale = .8; pl.water(s, 1090, 1436, 20, 1640, .16, 90); s.pale = .45; pl.wall(s, (1150, 1080), (1420, 1080), 60, 60, 3, .2, 'round', 16, 2., 3); pl.bastion(s, 1290, 1080, 84, 30, None, .22, line=2.); pl.forest(s, 1084, 20, 1100, 50, seed=7); s.pale = 1.; within(s, s.y < 1070, lambda: s.glow(420, 1060, 420, .5)); pl.sun(s, 420, 1030, 60); end(s, folder, 300, 143)
def tungabhadra_truth_2(folder):
    """Night and rain. Tipu Sultan and his soldiers stand in the middle of an empty camp: tents open, a fire still burning, nobody there."""
    s = Scene('tungabhadra_truth_2', 12361); tipu(s, (640, 1384), 1.02, False, look_back=False, tilt=4, sash=.0, seed=12362); ordered(s, 'kushun', (250, 1380), .94, False, 12363); s.pale = .95; shoulder(s, 'kushun2', (1010, 1376), .9, True, 12364, low=True, look_back=True)
    pl.fire(s, (1250, 1392), .6); pl.pot(s, 1370, 1388, 36, .4); s.pale = .9; tents(s, ((1480, 1350, 210, 360), (1180, 1270, 130, 230), (840, 1250, 110, 190), (400, 1240, 100, 180), (60, 1260, 120, 200)), 1.); s.pale = 1.; pl.glow(s, (1250, 1330), 260); GR(s, 1400); pl.splashes(s, 1398, 60, 1580, 20); pl.night(s, .42, 1120, None, 0, ((1250, 1300, 260),), clouds=True); pl.rain(s, 380, .26); s.save(folder, 1410, 1440)
def tungabhadra_truth_3(folder):
    """In a tent a Maratha envoy and a minister of Mysore sit opposite each other with a sheet between them, and each lays a hand on it."""
    s = Scene('tungabhadra_truth_3', 12371); one(s, 'haripant', (420, 1340), 1.04, False, ((-104, -250), (0, -190)), ((150, -300), (330, -236)), ('open', 'open'), (.1, .5), pose='sit', lean=6, tilt=8, sword=False, head=dict(tone=.1, face=dict(nose=.0, jaw=-.5, mature=.1, skin=.4)), seed=12372); one(s, 'mysoreminister', (1220, 1340), 1.04, True, ((-104, -250), (0, -190)), ((150, -300), (330, -236)), ('open', 'open'), (.1, .5), pose='sit', lean=6, tilt=8, seed=12373)
    sheet(s, (720, 1180), -.04, 200, 130); lowtable(s, 820, 1392, 420, 210); pl.lamp(s, 1520, 1390, 420); pl.carpet(s, 40, 1600, 1310, 1412, .06); bj.canvas(s); s.glow(1520, 960, 300, .6); end(s, folder)
def tungabhadra_truth_4(folder):
    """A house in the hills of Kodagu stands empty: the door open, the pounding stone unused, a basket on its side. Nobody is shown."""
    s = Scene('tungabhadra_truth_4', 12381); x, y, w, h = 980, 1340, 760, 560; pl.pot(s, 430, 1384, 70, .5); pl.stick(s, (500, 1396), (560, 1090), 9, .3); s.part([(250 + 70 * math.cos(t), 1376 + 46 * math.sin(t)) for t in np.linspace(0, 6.28, 13)[:-1]], .14, 2.8, [([(200, 1376), (250, 1350), (300, 1376)], [.4, 1.6, .4]), ([(210, 1390), (250, 1400), (290, 1390)], [.4, 1.4, .4])], .3, 16)
    pl.door(s, x - w * .12, y, 70, 300, True); pl.thatch(s, x, y - h * .56, w, h * .44); s.part(pl.box(x - w * .42, y - h * .56, x + w * .42, y), .08, 3.2, [([(x + w * .1, y - 40), (x + w * .3, y - 44)], [.4, 1.3, .4])], .26, 40); [pl.stick(s, (x + d * w * .47, y - h * .56), (x + d * w * .47, y + 6), 10, .3) for d in (-1, 1)]
    s.pale = .65; palms(s, ((1500, 0, 620, .06), (1600, 10, 520, .08)), 1250); s.pale = .5; hills(s, 1150, ((-100, 700, 300), (500, 1300, 420), (1100, 1760, 280))); s.pale = 1.; GR(s, 1398); foot_(s, (60, 1590)); pl.sun(s, 360, 430, 50); end(s, folder, 420, 144)


# ---------------------------------------------------------------- Sathyamangalam, 13 to 15 September 1790
def ghats(s, y=1130, pale=.5, seed=5):
    """The wall of the hills above the plain of Coimbatore."""
    a = s.pale; s.pale = pale; s.hill([(-40, y), (-40, y - 330), (200, y - 420), (480, y - 380), (700, y - 460), (980, y - 400), (1240, y - 430), (1500, y - 350), (1680, y - 380), (1680, y)], .12, 3., 40, 30, seed); s.pale = a
def sathyamangalam_story_1(folder):
    """General Medows, on his horse, points onward; behind him a few sepoys stay on the wall of a small fort while the column marches on across the plain."""
    s = Scene('sathyamangalam_story_1', 12401); mounted(s, 'compofficer', (560, 1384), .98, False, near=((-40, -650), (120, -690)), hands=('point', 'reins'), tone=.34, hseed=8, seed=12402)
    s.pale = .75; ordered(s, 'sepoy', (1210, 1004), .30, True, 12403); ordered(s, 'sepoy2', (1330, 1004), .30, True, 12404); pl.banner(s, (1420, 1000), (1424, 820), 70, .14, 0., kind='long'); pl.wall(s, (1060, 1180), (1560, 1180), 176, 176, 5, .18, 'round', 40, 2.8, 4); [pl.bastion(s, x, 1180, 210, 60, None, .22, line=2.8, seed=7 + i) for i, x in enumerate((1100, 1520))]
    s.pale = .55; s.army(1140, 20, 420, 10, 60, .4, flags=1, foot=1.); s.army(1120, 700, 1020, 7, 50, .36, foot=1.); s.dust(1090, 1140, .2); farpalms(s, ((930, 0, 250), (260, 6, 220)), 1100, 1.); s.pale = 1.; far_(s, [1070, 1062, 1074, 1056, 1070, 1062, 1072]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 151)
def sathyamangalam_story_2(folder):
    """The steep pass. A gun crew holds its gun back on the rope down the rocky road, foot soldiers go down in file, and Tipu Sultan on his horse watches from a turn above."""
    s = Scene('sathyamangalam_story_2', 12411); L = []
    for i, (w, x) in enumerate((('gunner', 330), ('gunner2', 580))): at = (x, 1384 - 10 * i); j = ((120, -600), (240, -530)); f_ = ((-40, -610), (90, -550)); L.append(G(at, .92, False, j)); one(s, w, at, .92, False, f_, j, ('fist', 'fist'), (.0, .0), lean=-16, step=1.4, tilt=4, sword=False, seed=12412 + i)
    pl.rope(s, [tuple(L[0]), tuple(L[1]), (900, 1250)], 4.2); pl.cannon(s, 1120, 1420, 1.1, False, -.14); s.pale = .8; s.part([(-20, 1010, 1), (300, 1000), (520, 1040), (600, 1120, 1), (-20, 1140, 1)], .2, 3.4, [([(20, 1040), (300, 1030), (540, 1070)], [.5, 2., .5])], .3, 30); rides(s, (260, 1004), .44, False, old=True, seed=12416)
    s.pale = .6; s.army(1190, 1250, 1640, 8, 64, .44, foot=1.); s.army(1280, 1400, 1640, 5, 80, .44, foot=1.); s.pale = .7; sj.cliffs(s, (380, 200), (1300, 1500), 1330, 60, 16, 3); s.pale = 1.; GR(s, 1402); end(s, folder)
def sathyamangalam_story_3(folder):
    """Mysore's horsemen ride through the river Bhavani, the water at their horses' bellies, lances upright."""
    s = Scene('sathyamangalam_story_3', 12421)
    for i, (x, y, k, fl) in enumerate(((560, 1640, .96, False), (1180, 1560, .82, False), (200, 1420, .56, False), (1520, 1380, .5, False))): s.pale = 1. - .1 * i; yw = y - 330 * k; within(s, s.y < yw + 5 * np.sin(s.x / 21.), lambda: lancers(s, ((x, y, k, fl, 'walk'),), 12422 + 3 * i)); [pl.b(s, [(x - a * k, yw + q_ * k + 6), (x - a * .4 * k, yw + q_ * k - 6), (x + a * .3 * k, yw + q_ * k + 7), (x + a * k, yw + q_ * k)], [.4, 3.4 - q_ / 27, .5], dry=.4, tone=.8) for q_, a in ((0, 420), (26, 500), (54, 380))]; pl.lay(s)
    s.pale = .8; pl.water(s, 1110, 1436, 20, 1640, .16, 80); s.pale = .5; pl.camp(s, 1096, 700, 1500, 10, 40, .1, 3, 1, 2); ghats(s, 1100, .4); s.pale = 1.; s.pale = .7; pl.banner(s, (980, 1130), (984, 830), 110, .12, .55, 1.0, kind='long'); s.pale = 1.; end(s, folder, 300, 152)
def sathyamangalam_truth_1(folder):
    """A gun of the Company stands left on the road with one wheel broken; its gunners walk after their column and one looks back. Mysore's horsemen ride up to it."""
    s = Scene('sathyamangalam_truth_1', 12431); pl.wheel(s, (840, 1380), 104, .36, 10, .32); pl.cannon(s, 600, 1396, 1.3, False, -.12, wheels=False); s.part(pl.box(560, 1330, 640, 1400), .3, 2.6, (), .3, 8)
    one(s, 'redcoat2', (1150, 1384), .9, False, ((-104, -620), (-60, -500)), ((112, -620), (150, -500)), ('open', 'open'), (.1, .1), step=1.1, look_back=True, sword=False, seed=12432); s.pale = .92; one(s, 'redcoat', (1420, 1366), .82, False, step=1.2, tilt=14, sword=False, seed=12433); s.pale = .75; lancers(s, ((230, 1260, .42, False, 'walk'), (60, 1230, .36, False, 'walk')), 12434)
    s.pale = .5; s.army(1120, 1100, 1640, 12, 56, .4, flags=1, foot=1.); s.dust(1076, 1130, .22); farpalms(s, ((420, 0, 260), (980, 4, 220)), 1100, 1.); ghats(s, 1090, .34); s.pale = 1.; GR(s, 1400); foot_(s, (60, 1590)); s.pale = .7; pl.banner(s, (330, 1150), (334, 850), 110, .12, .55, 1.0, kind='long'); s.pale = 1.; end(s, folder, 300, 153)
def sathyamangalam_truth_2(folder):
    """Sepoys stand in line behind a thorn hedge, muskets levelled; before it Burhan-ud-din on his horse waves Mysore's foot soldiers forward with his sword."""
    s = Scene('sathyamangalam_truth_2', 12441); thornhedge(s, 1400, 1000, 1660, 250, 4); at = (330, 1384); k = .94; sd = saddle(at, k, False); mounted(s, 'burhan', at, k, False, near=((-60, -700), (40, -860)), hands=(('fist', lambda: drawn(s, sd(40, -870), -1.2, 300, k * .76)(), 5 * k), 'reins'), legs='walk', tone=.5, hseed=13, look_back=True, seed=12442)
    s.pale = .96; shoulder(s, 'kushun', (790, 1384), .86, False, 12444, low=True, lean=10, step=1.2); s.pale = .9; [shoulder(s, w, (x, 1330), .80, True, 12446 + i) for i, (w, x) in enumerate((('sepoy', 1180), ('sepoy2', 1380), ('sepoy3', 1580)))]
    s.pale = .7; pl.puffs_(s, (1300, 900), 200, 420, 4, .2); s.pale = .55; s.army(1140, 20, 700, 12, 66, .42, flags=1, foot=1.); s.pale = 1.; far_(s, [1070, 1062, 1074, 1056, 1070, 1062, 1072]); GR(s, 1400, 40, 1000); foot_(s, (60, 900)); end(s, folder, 300, 154)
def sathyamangalam_truth_3(folder):
    """Tipu Sultan sits his horse on the shore at Pondicherry and looks out at an empty sea; a French officer beside him opens his empty hands."""
    s = Scene('sathyamangalam_truth_3', 12451); rides(s, (500, 1384), 1.0, False, old=True, seed=12452); one(s, 'lally', (1080, 1384), .92, True, ((-110, -600), (-200, -500)), ((120, -600), (230, -500)), ('open', 'open'), (-.4, -.4), tilt=10, head=dict(face=dict(nose=-.1, jaw=.6, mature=.1, skin=-.6)), seed=12453)
    s.pale = .6; pl.hull(s, 1380, 1150, 150, 20, .8, .8, .3, 3, 2.6); palms(s, ((1560, 0, 460, .12),), 1230); pl.waves(s, 1250, 30, 1610, 28, 3, 70, .7); s.pale = 1.; GR(s, 1400); foot_(s, (60, 1590)); end(s, folder, 300, 155)
def sathyamangalam_truth_4(folder):
    """People of Malabar, a family with bundles and a child, walk up to the long wall of Travancore, and a Nair guard at its gate lets them through."""
    s = Scene('sathyamangalam_truth_4', 12461); a1 = (330, 1384); one(s, 'ryot2', a1, .98, False, ((-150, -760), (-70, -890)), ((112, -620), (150, -500)), ('open', 'open'), (.0, .0), step=1.2, seed=12462); bundle(s, a1[0] + 16, a1[1] - 905 * .98, 70)
    one(s, 'ryotwife', (620, 1384), .94, False, ((-60, -600), (60, -560)), ((112, -600), (200, -470)), ('open', 'open'), (.1, .3), step=1., seed=12463); one(s, 'kid', (800, 1384), .52, False, ((-104, -620), (-60, -700)), ((112, -620), (150, -500)), step=1., seed=12464); s.pale = .95; one(s, 'grandam', (130, 1370), .86, False, step=.8, tilt=10, seed=12465)
    one(s, 'nair', (1180, 1384), .98, True, ((-150, -640), (-270, -600)), ((112, -620), (150, -500)), ('open', 'open'), (.0, .1), shield=False, seed=12466)
    s.pale = .8; earth(s, 860, 1280, 1300, 300, True, .16, 3); earth(s, 1460, 1660, 1300, 300, True, .16, 5); [pl.stick(s, (x, 1300), (x, 960), 12, .3) for x in (1290, 1450)]; pl.stick(s, (1270, 970), (1470, 966), 10, .3); s.pale = .5; palms(s, ((1370, 0, 300, .1),), 1200); pl.forest(s, 1100, 20, 860, 60, seed=3); s.pale = 1.; GR(s, 1398); foot_(s, (60, 1590)); pl.sun(s, 520, 420, 56); end(s, folder, 300, 156)



# ---------------------------------------------------------------- Arakere, 15 to 26 May 1791
def whitehair(s, H, tone, saffron, lw, b, f): queue(s, H, tone, saffron, lw, b, f, True)
def barrel(s, x, y, w, h, tone=.3):
    """A cask on its end: staves and two pairs of hoops."""
    o = [(x - w * .42, y - h, 1), (x + w * .42, y - h, 1), (x + w * .5, y - h * .5), (x + w * .42, y, 1), (x - w * .42, y, 1), (x - w * .5, y - h * .5)]
    [s.part([(x - w * .5 + 2, y - h * v - 7, 1), (x + w * .5 - 2, y - h * v - 7, 1), (x + w * .5 - 2, y - h * v + 7, 1), (x - w * .5 + 2, y - h * v + 7, 1)], .6, 1.8, (), .2, 4) for v in (.16, .3, .7, .84)]; s.part(o, tone, 3., [([(x + d * w * .14, y - h + 6), (x + d * w * .17, y - h * .5), (x + d * w * .14, y - 6)], [.4, 1.5, .4]) for d in (-2, -1, 0, 1, 2)], .3, 14)
def rocks(s, L, tone=.2):
    """Great smooth boulders of the Mysore country: (x, y, w, h)."""
    for i, (x, y, w, h) in enumerate(L): s.rock([(x - w * .5, y, 1), (x - w * .46, y - h * .6), (x - w * .2, y - h * .96), (x + w * .16, y - h), (x + w * .44, y - h * .66), (x + w * .5, y, 1)], tone + .04 * (i % 3), 3.4, 5, 30)
def island(s, x0, x1, y, h=70, pale=.5, seed=4, palms_=True):
    """Srirangapatna far off: the long grey wall on its island with round towers, flat roofs and palms behind it. Temple and mosque are left out."""
    a = s.pale; s.pale = a * pale; [pl.bastion(s, x, y, h * 1.2, h * .32, None, .2, line=2., seed=seed + i, moss=False) for i, x in enumerate(np.linspace(x0 + h, x1 - h, max(3, int((x1 - x0) / (h * 5.5)))))]; pl.wall(s, (x0, y), (x1, y), h, h, 4, .16, 'round', h * .2, 2., seed, moss=False); town(s, x0 + h, x1 - h, y - h * .9, h * .6, 12, .08, seed, 2)
    if palms_: s.pale = a * pale * .8; [palmyra(s, x, y - h * .8, h * 1.7, .8, i) for i, x in enumerate(np.linspace(x0 + h * 2, x1 - h * 2, 5))]
    s.pale = a
def arakere_story_1(folder):
    """Lord Cornwallis rides beside his siege train: soldiers haul a heavy gun on ropes, and an elephant with its keeper walks behind it."""
    s = Scene('arakere_story_1', 12501); mounted(s, 'cornwallis', (400, 1384), .96, False, tone=.36, hseed=9, seed=12502); s.pale = .94; hauled(s, 880, 1350, .70, False, ('redcoat2', 'sepoy', 'redcoat'), 12503, gap=240)
    s.pale = .8; keeper(s, (1100, 1210), .50, False, 12507); s.pale = .6; s.army(1150, 20, 300, 6, 60, .4, flags=1, foot=1.); s.dust(1080, 1130, .2); s.pale = .5; sj.boulders_hill(s, 300, 1120, 520, 300, 3, .5); sj.boulders_hill(s, 1480, 1110, 360, 190, 5, .45); s.pale = 1.; far_(s, [1090, 1084, 1092, 1100, 1100, 1100, 1100]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 161)
def arakere_story_2(folder):
    """Country people carry sacks and baskets of grain up to the gate of a fort; far behind them a stack of fodder burns."""
    s = Scene('arakere_story_2', 12511); carrier(s, 'ryot', (760, 1384), .96, False, 12512); carrier(s, 'ryotwife', (480, 1384), .96, False, 12513); a1 = (200, 1376); j = ((-30, -640), (70, -720)); c = G(a1, .9, False, j); one(s, 'ryot2', a1, .9, False, j, ((112, -620), (150, -500)), ('fist', 'open'), (.0, .1), step=1.1, tilt=10, seed=12514); pl.sack(s, c[0] - 30, c[1] + 40, 150, 190, .12, -.5)
    s.pale = .92; ordered(s, 'kushun', (1080, 1340), .8, True, 12515); s.pale = .8; pl.gate(s, 1370, 1300, 480, 'maratha', open=1.); pl.wall(s, (980, 1300), (1200, 1300), 300, 300, 6, .18, 'round', 60, 3., 4)
    s.pale = .55; pl.smoke_(s, (300, 1090), 520, 3, .24, .2); s.part([(240, 1100, 1), (270, 1020), (330, 1010), (370, 1100, 1)], .3, 2.4, (), .3, 10); pl.flame(s, (300, 1040), 50); pl.field(s, 1130, 1260, 40, 900, 500, 9, .5, False); s.pale = 1.; far_(s, [1070, 1062, 1074, 1056, 1070, 1062, 1072]); GR(s, 1398); foot_(s, (60, 900)); end(s, folder, 300, 162)
def arakere_story_3(folder):
    """On a rocky height above the river Tipu Sultan stands among his guns and rocket men and points down at the tents of the Company."""
    s = Scene('arakere_story_3', 12521); tipu(s, (560, 1330), 1.0, False, far=((150, -640), (300, -540)), hands=('open', 'point'), turns=(.1, .1), old=True, seed=12522); rocks(s, ((330, 1420, 420, 150), (800, 1436, 380, 120)))
    at = (240, 1300); k = .86; j = ((-110, -640), (-190, -700)); c = G(at, k, False, j); one(s, 'rocketman', at, k, False, j, ((104, -630), (140, -510)), (('fist', lambda: rocket(s, (c[0] - 10, at[1] + 2), (c[0] + 16, at[1] - 1180 * k), .9, False), 5 * k), 'open'), (.0, .1), sword=False, seed=12523); s.pale = .95; pl.cannon(s, 1180, 1340, .9, False, -.04); pl.gabion(s, 1420, 1340, 150, 190); one(s, 'gunner', (980, 1320), .8, False, sword=False, seed=12524); rocks(s, ((1250, 1430, 520, 110),), .24)
    s.pale = .55; pl.camp(s, 1200, 1000, 1620, 12, 36, .1, 3, 2, 2); pl.water(s, 1110, 1160, 700, 1640, .16, 30); s.pale = .45; sj.boulders_hill(s, 1000, 1100, 500, 160, 7, .45); s.pale = 1.; far_(s, [1090, 1084, 1092, 1100, 1100, 1100, 1100]); end(s, folder, 300, 163)
def arakere_truth_1(folder):
    """Two rocket men on the ridge send their rockets off, while behind them the gun crews draw the guns away on ropes towards the walls."""
    s = Scene('arakere_truth_1', 12531); at = (560, 1384); k = .94; j = ((150, -560), (290, -440)); c = G(at, k, True, j)
    rocketeer(s, 'rocketman2', at, k, True, 12532, 2, near=((-90, -600), (-10, -480)), far=j, hands=('open', ('fist', lambda: (pl.stick(s, (c[0] + 20, c[1] - 8), (c[0] - 120, c[1] + 110), 3., .5), pl.flame(s, (c[0] - 124, c[1] + 112), 34)), 5)), turns=(.0, .3), lean=24, step=1.2, tilt=14, sword=False)
    pl.stick(s, (200, 1394), (194, 1236), 6, .3); [pl.stick(s, (194, 1240), (194 + d, 1180), 4.6, .3) for d in (-28, 28)]; rocket(s, (370, 1396), (40, 1060), 1.05, -1); s.pale = .96; rocketeer(s, 'rocketman', (880, 1380), .88, True, 12534, 3, near=((-10, -776), (112, -906)), far=((112, -620), (150, -500)), hands=('open', 'open'), turns=(-2.2, .1), tilt=-4, sword=False)
    s.pale = .85; hauled(s, 1130, 1300, .56, False, ('gunner', 'gunner2'), 12536, gap=230); s.pale = .7; hauled(s, 1280, 1210, .36, False, ('gunner2', 'gunner'), 12539, gap=230)
    island(s, 1000, 1640, 1100, 60, .45); s.pale = .8; flight(s, [(330, 1000), (300, 620), (180, 380), (40, 300)], 1.1); s.pale = .7; flight(s, [(640, 900), (560, 480), (380, 260), (200, 210)], .8); s.pale = 1.; far_(s, [1100, 1100, 1096, 1090, 1100, 1100, 1100]); GR(s, 1400); foot_(s, (40, 1600)); end(s, folder)
def arakere_truth_2(folder):
    """Gunners of the Company have burst their own siege gun: it lies split on its bed, and Lord Cornwallis, hat in hand, looks at it. The soldiers are thin."""
    s = Scene('arakere_truth_2', 12541); at = (420, 1384); f = ((120, -600), (210, -500)); c = G(at, 1., False, f); one(s, 'cornwallis', at, 1., False, ((-104, -620), (-60, -500)), f, ('open', ('fist', lambda: sj.felt_hat(s, (c[0] + 30, c[1] + 50), 1., 1.2, .66), 5)), (.1, .3), tilt=14, head=dict(hat=whitehair), seed=12542)
    [pl.b(s, [(960 + 70 * i, 1196 + 30 * (i % 2)), (1000 + 70 * i, 1240 - 20 * (i % 2)), (1040 + 70 * i, 1206 + 24 * (i % 2))], [1., 6., 1.], tone=1., dry=.1) for i in range(5)]; pl.lay(s, 1.); pl.cannon(s, 1060, 1400, 1.5, False, .0, block=True, wheels=False); pl.heap(s, 1100, 1404, 520, 40, 12, .1)
    s.pale = .95; one(s, 'redcoat2', (1480, 1376), .9, True, tilt=14, sword=False, seed=12543); s.pale = .9; a1 = (760, 1330); j = ((-124, -600), (-150, -640)); cc = G(a1, .8, False, j); one(s, 'sepoy3', a1, .8, False, j, ((104, -630), (140, -510)), (('fist', lambda: pl.stick(s, (cc[0], a1[1] + 4), (cc[0] + 6, a1[1] - 820), 5, .3), 5), 'open'), (.2, .1), tilt=12, sword=False, seed=12544)
    s.pale = .7; pl.smoke_(s, (1100, 1150), 420, 3, .16); s.pale = .6; tents(s, ((200, 1230, 100, 170), (1300, 1220, 90, 160), (1560, 1230, 100, 170)), 1.); s.pale = 1.; far_(s, [1090, 1084, 1092, 1100, 1100, 1100, 1100]); GR(s, 1400); foot_(s, (60, 1590)); end(s, folder, 420, 164)
def arakere_truth_3(folder):
    """Maratha riders with full sacks on their pack horses meet the Company's hungry column, which is already marching away; an officer covers his eyes with his hand."""
    s = Scene('arakere_truth_3', 12551); bj.riders(s, ((330, 1384, .92, False, 'walk'),), 12552); s.pale = .95; sj.packhorse(s, (830, 1376), .78, False, 'walk', 3, .2); s.pale = 1.
    one(s, 'compofficer', (1250, 1384), .96, True, ((-10, -776), (112, -906)), ((112, -620), (150, -500)), ('open', 'open'), (-2.2, .1), tilt=14, sword=True, seed=12554); s.pale = .9; ordered(s, 'redcoat2', (1500, 1360), .84, True, 12555, tilt=10)
    s.pale = .7; bj.riders(s, ((90, 1250, .40, False, 'walk'),), 12556); s.pale = .55; s.army(1130, 900, 1640, 12, 60, .4, flags=1, foot=1.); s.dust(1080, 1130, .2); s.pale = .5; sj.boulders_hill(s, 620, 1110, 460, 220, 4, .5); s.pale = 1.; far_(s, [1090, 1084, 1092, 1100, 1100, 1100, 1100]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 165)
def arakere_truth_4(folder):
    """Tipu Sultan sits on a low seat and speaks a letter to his writer; a bag of coins and folded cloth lie ready, and a messenger waits."""
    s = Scene('arakere_truth_4', 12561); tipu(s, (430, 1300), 1.06, False, ((-104, -250), (0, -190)), ((140, -320), (290, -360)), ('open', 'open'), (.1, -.2), old=True, pose='sit', sword=False, tilt=2, sash=.0, seed=12562)
    at = (1010, 1350); f = ((140, -300), (196, -226)); h = (at[0] - 196, at[1] - 226); s.P.b([(h[0] - 34, h[1] - 64), (h[0] - 8, h[1] + 2), (h[0] + 14, h[1] + 50)], [5., 3.6, 1.2], dry=0.); s.P.ink(); sheet(s, (700, 1250), -.1, 150, 100); one(s, 'munshi', at, .98, True, ((-100, -290), (60, -190)), f, ('open', 'fist'), (.1, .3), pose='sit', lean=5, tilt=16, seed=12563)
    bundle(s, 1250, 1392, 54); coins(s, 1330, 1396, 90); sj.robe(s, (1180, 1330), .9) if False else s.part([(1140, 1330, 1), (1400, 1326, 1), (1410, 1352), (1404, 1378, 1), (1136, 1380, 1)], .05, 3., [([(1150, 1346), (1396, 1342)], [.4, 1.5, .4]), ([(1150, 1362), (1396, 1360)], [.4, 1.5, .4])], .22, 10, pattern=(40, .8)); s.pale = .95; one(s, 'courier18', (1500, 1340), .84, True, seed=12564)
    pl.seat(s, 430, 1398, 560, 110, back=False); pl.lamp(s, 130, 1396, 440); s.pale = .7; [pl.pillar(s, x, 240, 1310, 30, 'wada', .14) for x in (800, 1590)]; s.part(pl.box(20, 180, 1620, 240), .16, 3., (), .24, 10); s.pale = 1.; s.glow(130, 940, 300, .6); pl.boards(s, 1400); end(s, folder)


# ---------------------------------------------------------------- The bound hedge, 6 February 1792
def redoubt(s, x0, x1, y, h, seed=3):
    """One of the small forts of the camp: a bank of earth with great baskets on it and a gun that looks out between them."""
    w = x1 - x0; [pl.gabion(s, x, y - h * .96, h * .5, h * .56) for x in np.arange(x0 + h * .4, x1 - h * .2, h * .56) if abs(x - (x0 + w * .5)) > h * .5]; pl.cannon(s, x0 + w * .5 - 30, y - h * .9, h / 330, True, .02, wheels=False); earth(s, x0, x1, y, h, False, .18, seed)
def boundhedge_story_1(folder):
    """Lord Cornwallis stands among stacked sacks and barrels and looks through a telescope; behind him the tents of his army run on and on."""
    s = Scene('boundhedge_story_1', 12601); at = (640, 1384); f = ((130, -730), (250, -860)); c = G(at, 1., False, f); one(s, 'cornwallis', at, 1., False, ((-104, -620), (-60, -500)), f, ('open', ('fist', lambda: spyglass(s, (c[0] - 20, c[1] - 4), (c[0] + 170, c[1] - 12), 1.), 5)), (.1, -.3), tilt=-2, seed=12602)
    pl.sack(s, 250, 1396, 220, 200, .10); pl.sack(s, 120, 1392, 200, 190, .16, .1); pl.sack(s, 190, 1200, 210, 190, .08); barrel(s, 400, 1396, 150, 210); s.pale = .95; barrel(s, 960, 1380, 130, 190, .24); ordered(s, 'sepoy', (1160, 1376), .9, True, 12603)
    s.pale = .85; tents(s, ((1440, 1340, 170, 300),), 1.); s.pale = .7; tents(s, ((1240, 1260, 110, 190), (1560, 1256, 100, 180), (900, 1250, 100, 170)), 1.); s.pale = .5; pl.camp(s, 1170, 700, 1640, 16, 44, .1, 3, 2, 3); pl.camp(s, 1130, 400, 1640, 20, 30, .1, 5, 1, 2); island(s, 60, 520, 1090, 36, .4, palms_=False); s.pale = 1.; far_(s, [1100, 1100, 1096, 1090, 1084, 1090, 1100]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 171)
def boundhedge_story_2(folder):
    """The camp from inside: the thick hedge, a small fort of earth with its guns and baskets, soldiers of Mysore at their posts; behind them the river, the island and the long walls."""
    s = Scene('boundhedge_story_2', 12611); ordered(s, 'kushun', (300, 1384), .98, False, 12612); s.pale = .96; ordered(s, 'kushun3', (560, 1376), .92, False, 12613); s.pale = .9; redoubt(s, 900, 1620, 1350, 250); s.pale = .8; thornhedge(s, 1270, 20, 860, 130, 5); pl.banner(s, (1500, 1120), (1504, 820), 110, .12, .5, kind='long')
    s.pale = .6; pl.water(s, 1110, 1160, 20, 1640, .16, 30); island(s, 40, 1600, 1100, 76, .5); s.pale = .4; sj.boulders_hill(s, 1500, 1020, 300, 170, 5, .4); s.pale = 1.; GR(s, 1398, 40, 900); foot_(s, (60, 820)); end(s, folder, 300, 172)
def boundhedge_story_3(folder):
    """Full moon. Rocket men send rocket after rocket into the night sky; beyond the dark hedge, very small, a silent column comes on, its bayonets catching the light."""
    s = Scene('boundhedge_story_3', 12621); at = (480, 1384); k = .94; j = ((150, -560), (290, -440)); c = G(at, k, False, j)
    rocketeer(s, 'rocketman', at, k, False, 12622, 2, near=((-90, -600), (-10, -480)), far=j, hands=('open', ('fist', lambda: (pl.stick(s, (c[0] - 20, c[1] - 8), (c[0] + 120, c[1] + 110), 3., .5), pl.flame(s, (c[0] + 124, c[1] + 112), 34)), 5)), turns=(.0, .3), lean=24, step=1.2, tilt=14, sword=False)
    pl.stick(s, (960, 1394), (966, 1236), 6, .3); [pl.stick(s, (966, 1240), (966 + d, 1180), 4.6, .3) for d in (-28, 28)]; rocket(s, (800, 1396), (1100, 1020), 1.05, 1); s.pale = .95; rocketeer(s, 'rocketman2', (160, 1380), .88, False, 12624, 3, tilt=-10, sword=False)
    s.pale = .9; thornhedge(s, 1250, 20, 1640, 120, 6, 1.); s.pale = .6; s.army(1120, 1000, 1640, 18, 44, .5, flags=0, foot=1.); s.pale = .85; flight(s, [(1000, 1000), (1060, 640), (1220, 400), (1440, 300)], 1.1); flight(s, [(700, 1000), (800, 560), (980, 300), (1180, 220)], .9); s.pale = .7; flight(s, [(1300, 1040), (1360, 800), (1470, 640), (1600, 590)], .7)
    s.pale = 1.; GR(s, 1400); foot_(s, (40, 1600)); pl.night(s, .46, 1110, (330, 250, 56), 40, ((1440, 300, 90), (1180, 220, 80))); s.save(folder, 1404, 1438)
def boundhedge_truth_1(folder):
    """Night. Tipu Sultan rides through the ford with two riders beside him, the water flying; behind him there are flashes in the camp."""
    s = Scene('boundhedge_truth_1', 12631)
    for i, (x, y, k) in enumerate(((760, 1520, 1.0), (1280, 1470, .8), (250, 1450, .74))):
        s.pale = 1. - .08 * i; yw = y - 190 * k
        within(s, s.y < yw + 5 * np.sin(s.x / 21.), (lambda: rides(s, (x, y), k, False, old=True, legs='gallop', sash=.0, seed=12632)) if i == 0 else (lambda: lancers(s, ((x, y, k, False, 'gallop'),), 12634 + 3 * i)))
        [pl.b(s, [(x - a * k, yw + q_ * k + 6), (x - a * .4 * k, yw + q_ * k - 6), (x + a * .3 * k, yw + q_ * k + 7), (x + a * k, yw + q_ * k)], [.4, 3.4 - q_ / 27, .5], dry=.4, tone=.8) for q_, a in ((0, 420), (26, 500), (54, 380))]; pl.lay(s); pl.splashes(s, yw + 10, x - 300 * k, x + 400 * k, 16)
    s.pale = .8; pl.water(s, 1150, 1436, 20, 1640, .2, 80); s.pale = .5; tents(s, ((200, 1120, 70, 110), (420, 1116, 60, 100), (1100, 1120, 70, 110)), 1.); thornhedge(s, 1130, 560, 1000, 60, 6); s.pale = 1.; [s.glow(x, 1080, r, .7) for x, r in ((300, 120), (1040, 90))]; pl.night(s, .46, 1120, (1330, 240, 54), 36, ((300, 1080, 150), (1040, 1080, 120))); s.save(folder, 1410, 1440)
def boundhedge_truth_2(folder):
    """Early morning. People of Kodagu walk home along a road towards wooded hills: men, women, a child, bundles on their heads."""
    s = Scene('boundhedge_truth_2', 12641); KD = dict(dress='kilt', coat=.30, skirt=.30, plain=True, braids=False, belt=False, sash=.0, barelegs=True, jewel=False)
    a1 = (420, 1384); one(s, 'ryot', a1, .98, False, ((-150, -760), (-70, -890)), ((112, -620), (150, -500)), ('open', 'open'), (.0, .0), step=1.2, seed=12642, **KD); bundle(s, a1[0] + 16, a1[1] - 905 * .98, 72)
    one(s, 'ryotwife2', (720, 1384), .94, False, ((-60, -600), (60, -560)), ((112, -600), (200, -470)), ('open', 'open'), (.1, .3), step=1., seed=12643); one(s, 'kid', (900, 1384), .54, False, ((-104, -620), (-60, -700)), ((112, -620), (150, -500)), step=1., seed=12644); a2 = (150, 1376); j = ((-110, -600), (-150, -640)); c = G(a2, .9, False, j)
    s.pale = .96; one(s, 'ryotold', a2, .9, False, j, ((112, -620), (150, -500)), (('fist', lambda: pl.stick(s, (c[0], a2[1] + 4), (c[0] + 20, a2[1] - 860), 6, .3), 5), 'open'), (.2, .1), step=.8, tilt=8, seed=12645, **{**KD, 'coat': .1, 'skirt': .1})
    s.pale = .85; a3 = (1150, 1330); one(s, 'ryotwife', a3, .74, False, ((-150, -760), (-70, -890)), ((112, -620), (150, -500)), ('open', 'open'), (.0, .0), step=1.2, seed=12646); bundle(s, a3[0] + 12, a3[1] - 905 * .74 * .93, 54); one(s, 'ryot2', (1300, 1320), .72, False, step=1.2, seed=12647, **KD); s.pale = .7; one(s, 'ryot', (1450, 1280), .5, False, step=1.2, seed=12648, **KD)
    s.pale = .6; pl.path(s, [(1640, 1130), (1500, 1180), (1200, 1290), (900, 1440)], 10, 90); s.pale = .5; hills(s, 1140, ((500, 1100, 300), (900, 1500, 420), (1300, 1760, 330))); s.pale = 1.; within(s, s.y < 1130, lambda: s.glow(300, 1110, 460, .5)); far_(s, [1100, 1100, 1110, 1120, 1130, 1130, 1130]); GR(s, 1398); foot_(s, (60, 1590)); pl.sun(s, 300, 1060, 64); end(s, folder)
def boundhedge_truth_3(folder):
    """Before his tent Lord Cornwallis bends down and takes the two young princes by the hand; they stand straight, in white with small turbans. A minister of Mysore stands behind them."""
    s = Scene('boundhedge_truth_3', 12651); one(s, 'cornwallis', (1080, 1384), 1., True, ((-60, -600), (70, -470)), ((130, -610), (270, -480)), ('open', 'open'), (.5, .5), lean=12, tilt=10, sword=False, head=dict(hat=whitehair), seed=12652)
    one(s, 'prince', (760, 1384), .66, False, ((-104, -620), (-60, -500)), ((120, -640), (230, -660)), ('open', 'open'), (.1, .0), tilt=-10, seed=12653); one(s, 'prince', (560, 1384), .58, False, ((-104, -620), (-60, -500)), ((120, -640), (230, -660)), ('open', 'open'), (.1, .0), tilt=-12, head=dict(face=dict(nose=-.7, jaw=-.8, eye=1., mature=-1.)), seed=12654)
    one(s, 'mysoreminister', (250, 1384), .98, False, ((-60, -600), (60, -560)), ((112, -610), (130, -540)), ('open', 'open'), (.3, .3), tilt=4, seed=12655); s.pale = .92; one(s, 'compofficer', (1440, 1370), .88, True, seed=12656); s.pale = .8; pl.pavilion(s, 1300, 1330, 380, 720, flag=0); s.pale = .6; tents(s, ((300, 1240, 100, 170), (560, 1230, 90, 150)), 1.); s.army(1140, 700, 960, 5, 60, .4, foot=1.)
    s.pale = 1.; far_(s, [1090, 1084, 1092, 1100, 1100, 1100, 1100]); GR(s, 1398); foot_(s, (60, 1590)); end(s, folder, 300, 173)
def boundhedge_truth_4(folder):
    """Evening. The northern wall of Srirangapatna above the Kaveri, with its water gate; nobody stands on it. The sun is low over the river."""
    s = Scene('boundhedge_truth_4', 12661); s.pale = .9; pl.water(s, 1190, 1436, 20, 1640, .18, 90); s.pale = 1.; s.part([(-20, 1130, 1), (400, 1120), (900, 1132), (1300, 1122), (1660, 1134, 1), (1660, 1200, 1), (900, 1186), (-20, 1196, 1)], .12, 3., [([(60, 1160), (500, 1150), (900, 1166)], [.4, 1.8, .4]), ([(1000, 1160), (1300, 1150), (1600, 1164)], [.4, 1.8, .4])], .26, 30)
    pl.gate(s, 620, 1130, 330, 'maratha', open=0.); [pl.bastion(s, x, 1130, 400, 110, None, .24, seed=9 + i) for i, x in enumerate((1180, 1560))]; pl.wall(s, (-20, 1130), (460, 1130), 320, 320, 7, .2, 'round', 70, 3.4, 4); pl.wall(s, (780, 1130), (1660, 1130), 320, 320, 7, .2, 'round', 70, 3.4, 5)
    s.pale = .6; [palmyra(s, x, 820, 330, .8, i) for i, x in enumerate((140, 330, 930, 1400))]; s.pale = 1.; pl.sun(s, 1010, 560, 64); within(s, s.y < 800, lambda: s.glow(1010, 600, 520, .5)); end(s, folder, 300, 174)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
