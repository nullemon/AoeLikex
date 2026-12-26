#!/usr/bin/env python3
"""Story drawings of Emperor Krishnadevaraya: Diwani 1509, Udayagiri 1513, Kondavidu 1515, Raichur 1520.

    OVER=1.5 python3 tools/blender/story_krishnadevaraya.py <folder> <names…>

At court he looks like the bronze at Tirumala: tall round-topped cap of brocade, bare chest with necklaces, long pleated cloth, bare feet; in the field he wears the kabayi, the long white coat, and a straight sword. Paes, who saw him about 1520: middle height, rather stout, white cloth with roses of gold, diamonds at the neck, a cap of brocade.
Lords of the Deccan after later paintings of Bijapur; Portuguese of 1520: doublet, slashed breeches, hose, flat cap or steel hat."""
import math, sys
import numpy as np
import storybody as body, storyplaces as pl, storyshivaji as sh
from storykit import sp, band, thick, unit, V3
from storyplaces import b, f, lay, stick
from storyshivaji import Scene, bijapuri, cliffs, grasses, mounted, pata, shaft, woman, boy, boulders_hill


# ---------------------------------------------------------------- heads
def ring(c, r, n=9, sq=1.): return [(c[0] + r * sq * math.cos(a), c[1] + r * math.sin(a)) for a in np.linspace(0, 6.2832, n + 1)[:-1]]
def nape(s, H, lw):          # the hair, tied low at the back of the neck
    H.hairs([(560, 620), (500, 700), (470, 800)], [(600, 700), (540, 800), (480, 880)], 40, 1.8, stray=4); H.ink(); s.part([(540, 640), (470, 680), (400, 780), (396, 880), (450, 930), (520, 890), (556, 790), (590, 700)], .5, 1.8 * lw, [([(550, 660), (470, 760), (430, 880)], [.4, 1.7, .4]), ([(570, 700), (510, 800), (460, 900)], [.4, 1.5, .4])], .24, 12, 0, H)
def kullayi(high=1., rich=True):
    """The tall cap of the court of Vijayanagara: a cone of stiff cloth with a round top; rich: brocade with a jewelled band."""
    def draw(s, H, tone, saffron, lw, b_, f_):
        s.part(ring((546, 922), 38, 9, .8), 0., 2. * lw, [([(539, 922), (553, 922)], 5.)], .3, 10, 0, H); y = lambda v: 560 + (v - 560) * high
        if rich:
            q = sp([(510, 654), (600, 574), (720, 518), (870, 500)], 40); band(H, q[::4], 17, 30, m='flower', lw=1.5); H.ink(); s.part([(*(q[0] - (0, 23)), 1), *map(tuple, q[8:-4:8] - (0, 23)), (*(q[-1] - (0, 23)), 1), (*(q[-1] + (0, 21)), 1), *map(tuple, q[-8:4:-8] + (0, 21)), (*(q[0] + (0, 21)), 1)], 0, 2. * lw, (), .16, 10, 0, H)
            for v, c, w in ((300, 672, 150), (110, 660, 112)): band(H, [(c - w, y(v) + 34), (c, y(v)), (c + w, y(v) - 10)], 11, 22, m='stud', lw=1.4)
            for v, xs in ((400, (560, 672, 790)), (210, (606, 706)), (20, (654,))):          # small roses of gold thread
                for x in xs: [f_([(x, y(v)), (x + 15 * math.cos(a), y(v) + 15 * math.sin(a))], [1.5, .8], n=4) for a in np.linspace(.3, 6.58, 6)[:-1]]
            H.ink()
        s.part([(512, 640, 1), (486, y(500)), (500, y(330)), (536, y(140)), (580, y(-10)), (640, y(-84)), (704, y(-66)), (762, y(60)), (808, y(230)), (848, y(390)), (868, 492, 1), (720, 506), (600, 560)], tone, 3. * lw, [([(560, 580), (556, y(330)), (610, y(0))], [.5, 2.2, .4]), ([(800, 500), (780, y(330)), (716, y(20))], [.4, 1.8, .3])] + ([] if rich else [([(508, y(470)), (660, y(390)), (850, y(420))], [.4, 1.6, .3]), ([(660, 520), (680, y(300)), (670, y(0))], [.4, 1.7, .3])]), .26, 26, saffron, H); nape(s, H, lw)
    return draw
def smallturban(s, H, tone, saffron, lw, b_, f_):
    """A strip of cloth wound twice round the hair, the hair tied behind."""
    s.part([(506, 660, 1), (478, 580), (520, 500), (640, 440), (780, 424), (872, 452), (884, 510, 1), (740, 524), (610, 582)], tone, 2.6 * lw, [([(486, 610), (620, 500), (880, 476)], [.6, 2., .5]), ([(500, 560), (640, 468), (820, 440)], [.5, 1.6, .4]), ([(560, 620), (640, 540), (700, 470)], [.4, 1.5, .3])], .22, 14, saffron, H)
    H.hairs([(520, 500), (600, 400), (760, 380), (850, 440)], [(560, 520), (640, 450), (760, 430), (840, 450)], 60, 2., stray=6); H.ink(); s.part([(510, 540, 1), (520, 440), (620, 366), (740, 352), (830, 400), (862, 458, 1), (700, 460), (590, 500)], .46, 2. * lw, (), .2, 14, 0, H); nape(s, H, lw)
def knot(s, H, tone, saffron, lw, b_, f_):
    """Hair of a man of Odisha: combed back, a round knot high behind, a narrow band."""
    q = sp([(520, 640), (610, 556), (730, 506), (862, 496)], 30); s.part([(*(q[0] - (0, 13)), 1), *map(tuple, q[6:-4:6] - (0, 13)), (*(q[-1] - (0, 13)), 1), (*(q[-1] + (0, 13)), 1), *map(tuple, q[-6:4:-6] + (0, 13)), (*(q[0] + (0, 13)), 1)], 0, 1.8 * lw, (), .16, 8, saffron, H)
    s.part([(500, 470), (420, 450), (380, 380), (420, 310), (500, 300), (556, 350), (560, 420)], .42, 2.3 * lw, [([(520, 460), (450, 400), (480, 320)], [.5, 2., .4])], .3, 14, 0, H); H.hairs([(560, 380), (500, 480), (490, 640), (520, 780)], [(850, 480), (720, 490), (620, 590), (590, 760)], 110, 2.1, stray=8); H.ink(); s.part([(540, 800), (490, 700), (470, 560), (510, 430), (600, 350), (740, 330), (840, 396), (860, 500), (800, 480), (700, 510), (620, 600), (590, 700), (580, 790)], .42, 2. * lw, (), .2, 16, 0, H)
def flatcap(s, H, tone, saffron, lw, b_, f_):
    """The flat cap of the time of 1520, worn aslant, straight hair to the jaw."""
    s.part([(470, 560), (430, 500), (470, 430), (620, 380), (800, 372), (900, 400), (926, 450), (880, 490), (740, 500), (590, 540), (520, 580)], tone, 2.8 * lw, [([(460, 520), (640, 450), (900, 440)], [.5, 2., .4]), ([(500, 470), (640, 410), (820, 400)], [.4, 1.5, .3])], .26, 16, saffron, H)
    H.hairs([(660, 520), (560, 560), (490, 640), (470, 740)], [(640, 720), (590, 840), (520, 900), (450, 900)], 80, 2., stray=8); H.ink(); s.part([(660, 520, 1), (560, 540), (480, 620), (444, 760), (440, 890, 1), (520, 920), (600, 900, 1), (610, 760), (640, 640)], .5, 1.8 * lw, (), .2, 14, 0, H)
def steelhat(s, H, tone, saffron, lw, b_, f_):
    """A plain steel hat with a narrow brim, hair to the jaw."""
    s.part([(420, 600), (520, 580), (700, 530), (860, 480), (950, 470), (940, 500), (800, 560), (620, 620), (470, 640)], .2, 2.4 * lw, [([(440, 612), (680, 566), (930, 486)], [.4, 1.4, .3])], .24, 10, 0, H)
    s.part([(480, 596, 1), (476, 480), (540, 360), (660, 290), (780, 320), (860, 410), (880, 484, 1), (700, 534)], .14, 3. * lw, [([(560, 570), (580, 430), (660, 300)], [.5, 2., .4]), ([(740, 520), (760, 420), (700, 300)], [.4, 1.7, .3])], .34, 24, 0, H)
    s.part([(640, 600, 1), (560, 610), (490, 640), (452, 760), (450, 880, 1), (520, 910), (596, 890, 1), (610, 760)], .5, 1.8 * lw, [([(560, 630), (500, 760), (500, 880)], [.4, 1.6, .3])], .2, 14, 0, H)


# ---------------------------------------------------------------- people
FACE = dict(nose=.1, hook=.1, brow=.5, chin=.5, jaw=1., lip=.5, eye=.5, thick=.7, mature=.0, skin=.7)
class full:
    """Paes saw him: of medium height, of good figure, rather fat than thin. So his breast is broad and his waist full."""
    O = [(-30, -850), (-50, -832), (-82, -814), (-99, -780), (-98, -716), (-86, -650), (-76, -594), (-68, -536, 1), (2, -524), (70, -536, 1), (79, -594), (88, -650), (98, -704), (93, -780), (74, -814), (48, -832), (34, -850)]
    def __enter__(z): z.old = body.shape, body.bare; body.shape = lambda woman: z.old[0](True) if woman else list(z.O); body.bare = z.bare
    def __exit__(z, *a): body.shape, body.bare = z.old
    @staticmethod
    def bare(s, H, up, k, lw, tone=.10, jewel=True, age=0, child=False):
        q = lambda *P: [up(p) for p in P]
        F = [(q((-6, -820), (-40, -816), (-86, -806)), [1.6, 1.8, .2]), (q((20, -820), (48, -818), (80, -806)), [1.5, 1.6, .2]), (q((2, -816), (8, -808), (15, -816)), [.4, 1.4, .4]), (q((8, -782), (6, -748), (8, -716)), [.2, 1.1, .3]), (q((-88, -744), (-72, -710), (-38, -699), (-2, -707)), [.8, 2., 1.5, .3]), (q((88, -742), (74, -710), (46, -699), (16, -707)), [.6, 1.6, 1.3, .3]), (q((8, -672), (9, -640), (8, -612)), [.2, 1., .2])]
        F += [(q((-88, -640), (-78, -622), (-60, -616)), [.3, 1.5, .2]), (q((90, -640), (82, -622), (66, -616)), [.3, 1.4, .2]), (q((-62, -572), (-48, -556), (-38, -538)), [.3, 1.4, .4]), (q((64, -572), (52, -556), (44, -538)), [.3, 1.3, .4])]
        H.b(q((1, -590), (8, -580), (15, -590)), [.6, 2.4, .6], dry=0.); [H.f([up((x - 1.4, -722)), up((x + 1.4, -722))], 2.4, n=5) for x in (-48, 52)]
        for a, b_, r in ((30, -800, 3.6), (44, -770, 4.2), (58, -728, 4.4)): H.pearls(q((-a * .8, -838), (-a * .7, (-838 + b_) / 2 - 6), (3 - a * .3, b_), (3 + a * .3, b_), (a * .72, (-838 + b_) / 2 - 6), (a * .86, -838)), r)
        H.ink(); m = s.part(q(*full.O), tone, lw, F, .18, 20 * k, 0, H, keep=False)
        body.tones(s, m, [(q((-104, -760), (-74, -708), (-38, -694), (2, -704), (0, -688), (-40, -674), (-70, -640), (-78, -536), (-104, -536)), .95), (q((16, -702), (48, -692), (86, -708), (82, -688), (50, -674), (30, -668), (14, -682)), .7), (q((-40, -850), (40, -850), (22, -822), (-10, -820)), .9)], k, .15, H, 7.); s.done(m); return m
def emperor(s, at, k, *a, court=False, mood='up', head={}, **w):
    """Emperor Krishnadevaraya. court: as the bronze shows him; else in the kabayi."""
    hd = {**dict(hat=kullayi(), moustache=mood, saffron=.5, face=FACE), **head}
    z = dict(dress='dhoti_long', skirt=0., pattern=(56, 1.), beads=True, sash=.5) if court else dict(coat=0., skirt=0., pattern=(56, 1.), beads=True, sash=.5, braids=False)
    with full(): return s.man(at, k, *a, head=hd, **{**z, **w})
def empride(s, at, k, *a, head={}, mood='up', **w):
    with full(): return mounted(s, at, k, *a, who={**dict(hat=kullayi(), moustache=mood, saffron=.5, face=FACE), **head}, **{**dict(coat=0., skirt=0., pattern=(56, 1.), beads=True, sash=.5, braids=False), **w})
def cloth(s, tone=.02, saffron=0.):
    """A long cloth over the far shoulder and across the bare breast."""
    def draw(H, up, k, lw):
        s.part([up(p) for p in ((66, -834, 1), (84, -800), (76, -756, 1), (40, -690), (-14, -612), (-70, -548, 1), (-84, -600), (-86, -668, 1), (-44, -716), (0, -776), (26, -846, 1))], tone, lw * .95, [([up(p) for p in P], [.4, 2.1, .5]) for P in (((76, -790), (24, -690), (-74, -574)), ((62, -812), (12, -712), (-78, -600)), ((48, -826), (0, -734), (-82, -626)), ((36, -838), (-12, -748), (-84, -650)))], .2, 16 * k, saffron, H, deco=lambda: band(H, [up(p) for p in ((74, -758), (36, -684), (-18, -606), (-68, -556))], 6, 10, m='leaf', lw=1.2))
    return draw
def timmarasu(s, at, k, *a, head={}, **w): return s.man(at, k, *a, head={**dict(hat=kullayi(.72, False), moustache='down', age=2, tone=.0, face=dict(nose=.5, hook=.5, brow=-.2, chin=.2, jaw=-.6, lip=-.4, thick=.8, mature=1., skin=.5)), **head}, **{**dict(dress='dhoti_long', skirt=0., over=cloth(s), sash=0., jewel=False), **w})
def soldier(s, at, k, *a, seed=5, head={}, **w):
    """A foot soldier of Vijayanagara: bare chest or padded coat."""
    r = np.random.RandomState(seed); hd = {**dict(hat=smallturban if seed % 3 else knot, moustache=('up', 'down', 'thin')[seed % 3], beard='short' if seed % 5 == 0 else None, tone=(.05, .3, .14)[seed % 3], face=dict(skin=r.uniform(.4, 1.))), **head}
    z = dict(dress='kilt', studs=True, coat=.12, skirt=.08, barelegs=True, hem=None) if seed % 2 == 0 else dict(dress='dhoti', skirt=.04 + .1 * (seed % 3 == 0), hem=None, jewel=False); return s.man(at, k, *a, seed=seed, head=hd, **{**z, **w})
def cutter(s, at, k, *a, seed=5, **w): return soldier(s, at, k, *a, seed=seed | 1, **{'sash': 0., **w})
def lord(s, at, k, *a, **w): return bijapuri(s, at, k, *a, **{'hat': 'wound', 'pattern': (54, 1.), 'coat': .14, 'skirt': .08, **w})
SULTAN = dict(hat='wound', moustache='thin', beard='short', nose=.5, tone=.03, face=dict(nose=.5, jaw=-1., chin=-.2, mature=.4, eye=-.6, skin=.1))
def sultan(s, at, k, *a, head={}, **w): return s.man(at, k, *a, head={**SULTAN, **head}, **{**dict(coat=.06, skirt=.02, pattern=(44, 1.), beads=True, sash=0., braids=False), **w})
LORDS = (dict(hat='wound', moustache='down', beard='full', nose=.4, tone=.2, face=dict(skin=.4)), dict(hat='wound', moustache='up', beard='short', nose=-.2, tone=.04, face=dict(skin=.8)), dict(hat='helmet_wound', moustache='down', beard='full', age=1, nose=.6, tone=.1), dict(hat='wound', moustache='thin', beard=None, nose=.2, tone=.34))
def seatpoint(s, at, k, flip): a = V3(*sh.saddle(s, at, k, flip)(478, 384)); sg = -1 if flip else 1; return lambda x, y: tuple(a + V3(x * sg, y + 505) * .755 * k)
def flagrider(s, at, k, flip=False, legs='walk', tone=.2, kind='fork', saffron=0., size=150, **w):
    """A rider with a flag."""
    q = seatpoint(s, at, k, flip); x, y = q(68, -655); l = lambda: pl.banner(s, (x - 4 * k, y + 330 * k), (x + 6 * k, y - 640 * k), size * k * (-1 if flip else 1), tone=tone, saffron=saffron, kind=kind)
    return mounted(s, at, k, flip, legs, ((-60, -610), (36, -655)), None, (('fist', l, 6 * k), 'reins'), **w)
def rider(s, at, k, flip=False, legs='walk', seed=5, **w):
    r = seed % 3; return sh.lancer(s, at, k, flip, legs, .10, seed=seed, **{**dict(who=dict(hat=smallturban, moustache=('up', 'down', 'thin')[r], tone=(.05, .3, .14)[r]), coat=(.04, .16, .1)[r], horse=dict(tone=(.05, .24, .12)[r], seed=seed)), **w})
def portuguese(s, at, k, flip=False, lean=0., near=None, far=None, hands=('fist', 'fist'), coat=.3, hose=.12, breeches=.2, hat=flatcap, sword=False, step=.4, seed=5, tilt=0., head={}, **w):
    """A Portuguese of 1520: doublet with a small shirt collar, slashed breeches that end above the knee, close hose, broad shoes."""
    f0, f1 = (-46 - 26 * step, 0), (50 + 66 * step, 6)
    def over(H, up, k_, lw):
        Q = lambda *L: [up(a) for a in L]
        s.part(Q((-34, -850, 1), (-10, -842), (10, -842), (36, -850, 1), (42, -826), (20, -812), (2, -808), (-24, -814), (-42, -828)), 0., lw * .7, [(Q((x, -842), (x * 1.1, -816)), [1.2, .5]) for x in (-24, -10, 4, 18, 30)], .1, 6 * k, 0, H)
        s.part([up(a) for a in body.shape(False)], coat, lw, [(Q((4, -806), (6, -660), (3, -530)), [1.4, 2.2, 1.6])] + [(Q((x, y), (x + 3, y + 34)), [.6, 2.4, .6]) for y in (-770, -700, -630) for x in (-46, -22, 28, 50)], .24, 24 * k, 0, H)
        s.part([(-68, -544, 1), (-92, -470), (-98, -432, 1), (-40, -424), (4, -430, 1), (50, -422), (102, -434, 1), (92, -480), (68, -544, 1), (0, -532)], coat, lw, [([(4, -532), (4, -432)], [1.4, 1.8]), ([(-44, -530), (-60, -432)], [1., 1.8]), ([(44, -530), (62, -430)], [1., 1.8])], .24, 16 * k, 0, H)
        for ft, x in ((f1, 34), (f0, -34)):
            kn = (ft[0] * .55 + x * .45 + 10, ft[1] * .5 - 262); q = lambda L: [(a + ft[0] - 8, c + ft[1], *z) for a, c, *z in L]
            s.part(q([(-16, -36, 1), (6, -30), (28, -36, 1), (46, -28), (76, -24), (96, -14), (98, 0), (84, 6), (-10, 6, 1), (-20, -14)]), .66, 2.7 * k ** .5, [([(-14, -12), (30, -4), (90, -4)], [.4, 1.4, .3])], .28, 9 * k, 0, H)
            y0 = kn[1] - 44; s.part([(x - 44, -470, 1), (x - 66, -400), (kn[0] - 62, y0 - 26), (kn[0] - 40, y0, 1), (kn[0], y0 + 7), (kn[0] + 38, y0, 1), (kn[0] + 60, y0 - 28), (x + 62, -400), (x + 40, -470, 1)], breeches, lw, [([(x + d, -450), (x + d * 1.5, -390), (kn[0] + d, y0 - 6)], [.8, 3.4, .6]) for d in (-34, -12, 10, 32)], .26, 18 * k, 0, H)
            c = [(kn[0] - 36, y0 - 6, 1), (kn[0] - 31, kn[1] + 14), (kn[0] - 38, kn[1] + 74), (ft[0] - 24, ft[1] - 110), (ft[0] - 17, ft[1] - 28, 1), (ft[0] + 16, ft[1] - 32, 1), (ft[0] + 17, ft[1] - 110), (kn[0] + 24, kn[1] + 70), (kn[0] + 30, kn[1] + 4), (kn[0] + 34, y0 - 6, 1)]; s.part(c, hose, lw, [([(kn[0] - 22, kn[1] + 4), (kn[0], kn[1] + 10), (kn[0] + 22, kn[1] + 2)], [.4, 1.5, .4]), ([(ft[0] - 13, ft[1] - 50), (ft[0] + 4, ft[1] - 44), (ft[0] + 13, ft[1] - 52)], [.3, 1.2, .3])], .22, 13 * k, 0, H)
        ab = lambda a: tuple(H.to(a) / s.u); [body.under(s, *ab((g_[0] + 30, g_[1] + 5)), 92 * k) for g_ in (f0, f1)]
    keep = body.leg, body.coat; body.leg = lambda *a, **z: None; body.coat = lambda *a, **z: None; s.boot = s.pleats = lambda *a, **z: None
    try: return s.man(at, k, flip, 'stand', lean, near, far, hands, (0, 0), dress='kilt', plain=True, boots=True, jewel=False, hem=None, sash=None, coat=coat, step=step, sword=sword, over=over, tilt=tilt, seed=seed, head={**dict(hat=hat, moustache='down', beard='full', nose=.4, tone=.5, face=dict(skin=-.9)), **head}, **w)
    finally: body.leg, body.coat = keep; del s.boot, s.pleats


# ---------------------------------------------------------------- things
def matchlock(s, a, c, k=1.):
    """a: the butt, c: the muzzle. Iron barrel on a wooden stock that widens to the butt, the curved match holder."""
    a, c = V3(*a), V3(*c); d = unit(c - a); n = V3(-d[1], d[0]); n = n if n[1] > 0 else -n; l = np.linalg.norm(c - a); P = lambda x, y, *z: tuple(a + d * x * l + n * y * k) + z
    s.part([P(.36, -9, 1), P(.7, -8), P(1., -7, 1), P(1., 2, 1), P(.7, 3), P(.36, 4, 1)], .6, 2.2 * k ** .5, (), .2, 5); s.P.b([P(.38, -10), P(.35, -26), P(.41, -24)], [2.6, 3., 1.], dry=.1); lay(s)
    s.part([P(0, -10, 1), P(.16, -9), P(.34, -5, 1), P(.86, 3, 1), P(.86, 9, 1), P(.40, 14), P(.30, 18), P(.18, 22), P(.02, 34, 1)], .3, 2.6 * k ** .5, [([P(.04, 10), P(.2, 8), P(.4, 6)], [.5, 1.5, .4])], .28, 7)
def purse(s, c, k=1.): x, y = c; s.part([(x - 10 * k, y - 34 * k, 1), (x + 10 * k, y - 34 * k, 1), (x + 8 * k, y - 22 * k), (x + 30 * k, y + 4 * k), (x + 20 * k, y + 26 * k), (x - 20 * k, y + 26 * k), (x - 30 * k, y + 4 * k), (x - 8 * k, y - 22 * k)], .34, 2.4 * k ** .5, [([(x - 4 * k, y - 20 * k), (x - 14 * k, y + 4 * k), (x - 8 * k, y + 20 * k)], [.4, 1.6, .3]), ([(x + 4 * k, y - 20 * k), (x + 14 * k, y + 6 * k)], [.4, 1.5, .3])], .3, 8 * k)
def handlamp(s, c, k=1.): x, y = c; pl.flame(s, (x + 40 * k, y - 10 * k), 44 * k); s.part([(x - 34 * k, y - 8 * k, 1), (x + 10 * k, y - 6 * k), (x + 48 * k, y - 12 * k, 1), (x + 26 * k, y + 12 * k), (x - 20 * k, y + 14 * k)], .4, 2.2 * k ** .5, (), .26, 6 * k)
def hammer(s, a, c, w=6): a, c = V3(*a), V3(*c); d = unit(c - a); n = V3(-d[1], d[0]); s.part([(*(c - n * 34 - d * 16), 1), (*(c + n * 34 - d * 16), 1), (*(c + n * 34 + d * 16), 1), (*(c - n * 34 + d * 16), 1)], .6, 2.4, (), .3, 7); stick(s, tuple(a), tuple(c), w, .3, 2.)
def waterskin(s, c, k=1.): x, y = c; s.part([(x - 74 * k, y - 28 * k, 1), (x - 56 * k, y - 40 * k), (x - 10 * k, y - 34 * k), (x + 44 * k, y - 40 * k), (x + 78 * k, y - 30 * k, 1), (x + 64 * k, y - 14 * k), (x + 58 * k, y + 34 * k), (x + 10 * k, y + 62 * k), (x - 44 * k, y + 44 * k), (x - 60 * k, y - 6 * k)], .34, 2.8 * k ** .5, [([(x - 50 * k, y - 26 * k), (x - 34 * k, y + 14 * k), (x - 8 * k, y + 44 * k)], [.4, 1.8, .4]), ([(x + 50 * k, y - 26 * k), (x + 36 * k, y + 10 * k), (x + 14 * k, y + 40 * k)], [.4, 1.7, .4])], .3, 13 * k)
def goat(s, x, y, k=1., flip=False, tone=.1, seed=1):
    """A goat of the country, calm; (x, y): the ground under its forefeet."""
    H = s.at(x, y - 26 * k, k, 0, flip, seed); P = lambda pts, t, w, F=(), sh_=.24, r=12: s.part(pts, t, w * k ** .5, F, sh_, r * k, 0, H)
    P([(52, -252, 1), (34, -268), (6, -262), (-8, -250, 1), (10, -240), (40, -238)], tone + .05, 1.8)                                              # ear
    P([(40, -262, 1), (30, -300), (4, -318), (-8, -314, 1), (18, -294), (26, -258, 1)], .4, 1.8)                                                       # horn
    f(s, [tuple(H.to((76, -240)) / s.u), tuple(H.to((84, -238)) / s.u)], 3. * k)
    P([(28, -262), (56, -268), (92, -240), (118, -206), (112, -190), (84, -192), (66, -176), (60, -150, 1), (52, -180), (30, -200), (24, -232)], tone, 2.4, [([(98, -204), (114, -200)], [1.2, .5])])          # head with its beard
    P([(26, -236, 1), (2, -210), (-30, -176), (-20, -120), (14, -96), (30, -130), (40, -176), (54, -196, 1)], tone, 2.6, [([(16, -200), (2, -160), (12, -120)], [.4, 1.6, .3])])
    P([(-222, -178), (-250, -214), (-244, -226), (-216, -196)], tone + .1, 1.8)
    P([(10, -190), (-60, -188), (-150, -194), (-218, -180), (-236, -130), (-216, -84), (-150, -70), (-60, -66), (10, -84), (36, -130)], tone, 3., [([(-200, -170), (-190, -120), (-206, -92)], [.4, 1.7, .4]), ([(-14, -170), (-24, -120), (-6, -90)], [.4, 1.7, .4])], .26, 26)
    for x0, t in ((8, tone), (-206, tone), (-20, tone + .12), (-178, tone + .12)): P([(x0 - 16, -104, 1), (x0 - 9, -40), (x0 - 8, 18), (x0 - 12, 28, 1), (x0 + 12, 28, 1), (x0 + 8, 18), (x0 + 8, -40), (x0 + 18, -104, 1)], t, 2.2, [([(x0 - 9, 14), (x0 + 9, 14)], 1.4)], .22, 6)
    body.under(s, *(H.to((-100, 30)) / s.u), 170 * k)
def plough(s, x, y, k=1.):
    """A wooden plough: handle, sole with its iron share, the long beam. (x, y): the ground under the sole."""
    stick(s, (x - 40 * k, y - 400 * k), (x + 10 * k, y - 40 * k), 10 * k, .3); stick(s, (x - 76 * k, y - 392 * k), (x - 6 * k, y - 404 * k), 9 * k, .3); stick(s, (x + 4 * k, y - 80 * k), (x + 420 * k, y - 250 * k), 10 * k, .3); s.part([(x - 60 * k, y - 60 * k, 1), (x + 40 * k, y - 50 * k), (x + 150 * k, y - 4 * k, 1), (x + 120 * k, y + 6 * k), (x - 50 * k, y - 14 * k, 1)], .3, 2.8, [([(x - 40 * k, y - 40 * k), (x + 50 * k, y - 28 * k), (x + 130 * k, y - 2 * k)], [.4, 1.6, .3])], .3, 9)
def udayagiri(s, y=1140, x=(980, 1330), base=(760, 1560), top=330, pale=.6):
    """The fort on its mountain."""
    z = s.pale; s.pale = pale; at = pl.tableland(s, x, base, top, y, trees=50, seed=8); pl.farfort(s, at, x[0] + 14, x[1] - 14, 32, towers=6, house=2); s.pale = z
def stonehall(s, xs, y0=190, y1=1300, w=46, tone=.16):
    """Straight square pillars of grey stone with broad brackets, and the beam on them."""
    for x in xs: [s.part([(x - w * a, y, 1), (x + w * a, y, 1), (x + w * c, y + h, 1), (x - w * c, y + h, 1)], tone, 3., (), .3, 12) for a, c, y, h in ((1.9, 1., y0, 60), (.62, .62, y0 + 60, 60), (.9, .9, y0 + 120, (y1 - y0) * .34), (.62, .62, y0 + 120 + (y1 - y0) * .34, 90), (.9, .9, y0 + 210 + (y1 - y0) * .34, y1 - y0 - 210 - (y1 - y0) * .34))]
    s.part([(xs[0] - 200, y0 - 74, 1), (xs[-1] + 200, y0 - 74, 1), (xs[-1] + 200, y0, 1), (xs[0] - 200, y0, 1)], tone, 3.4, [([(xs[0] - 190, y0 - 40), (xs[-1] + 190, y0 - 42)], [1., 2., 1.])], .28, 16)
def rockhills(s, y, spec, pale=.5): [boulders_hill(s, x, y, w, h, i + 3, pale) for i, (x, w, h) in enumerate(spec)]
def far(s, ys=(960, 950, 960, 940, 950, 930, 940.), tone=.08, seed=3): s.ridge(np.linspace(0, s.W, 7), np.array(ys, float), tone, 40, seed)


# ================================================================ 1 The First Year
def diwani_story_1(folder):
    """Lords of the Deccan ride side by side to the south, and each looks at the other's flag and not at the road."""
    s = Scene('diwani_story_1', 9101); flagrider(s, (470, 1374), .88, False, 'walk', .06, 'fork', who=LORDS[0], coat=.2, skirt=.1, mail=True, tilt=-12, seed=4, horse=dict(tone=.06, seed=4)); flagrider(s, (1130, 1350), .84, False, 'walk', .5, 'fork', who=LORDS[1], coat=.05, skirt=.03, pattern=(50, 1.), look_back=True, tilt=-10, seed=7, horse=dict(tone=.3, seed=8))
    s.pale = .7; flagrider(s, (820, 1180), .42, False, 'walk', .3, 'fork', who=SULTAN, coat=.08, seed=6, horse=dict(tone=.1, seed=5)); flagrider(s, (150, 1180), .40, False, 'walk', .02, 'fork', who=LORDS[3], coat=.3, seed=9, horse=dict(tone=.2, seed=6)); s.pale = .55; s.army(1090, 40, 1560, 15, 60, .36, flags=3); s.pale = 1.; far(s); s.dust(1100, 1400, .13); s.ground(1386, 40, 1600, 12, .4); grasses(s, (60, 1590)); s.save(folder, 1412, 1440)
def camps(s, spec, seed=3):
    """Groups of tents, each with its fire."""
    for i, (x, y, k) in enumerate(spec): pl.flame(s, (x + 6 * k, y + 16 * k), 40 * k); [pl.belltent(s, x + d * k, y - e * k, w * k, h * k, open=False, line=2.2) for d, e, w, h in ((-110, 0, 120, 100), (112, 2, 124, 104), (0, 34, 130, 112))]
def diwani_story_2(folder):
    """Emperor Krishnadevaraya and Timmarasu look from a dark hill at five camps, each with its own fire."""
    s = Scene('diwani_story_2', 9102); timmarasu(s, (560, 1290), .92, False, 'kneel', 10, ((0, 0), (120, -300)), ((0, 0), (300, -390)), ('fist', 'open'), (0, 0), seed=6); s.pale = .97; emperor(s, (250, 1280), .98, False, 'kneel', 12, ((0, 0), (110, -290)), ((0, 0), (190, -300)), ('fist', 'fist'), (0, 0), seed=4, sword=True); s.pale = 1.
    s.rock([(-60, 1470), (-60, 1330), (160, 1292), (420, 1286), (700, 1296), (860, 1350), (930, 1470)], .3, 4., 8, 50); spec = ((1010, 960, .62), (1330, 930, .56), (1500, 1070, .74), (1160, 1130, .80), (1440, 1260, .92)); s.pale = .85; camps(s, spec[::-1]); s.pale = .6; far(s, (860, 850, 860, 840, 850, 840, 850), .1); s.pale = 1.; pl.night(s, .46, 900, (1240, 260, 34), 90, tuple((x + 6 * k, y - 10 * k, 170 * k) for x, y, k in spec)); [s.glow(x + 6 * k, y - 6 * k, 120 * k, .34) for x, y, k in spec]; s.save(folder, 1420, 1440)
def tentroom(s, lampx=None):
    pl.valance(s, 40, 1600, 170, 110, tone=.06); [stick(s, (a, 190), (a, 1370), 10, .3) for a in (80, 1560)]; pl.curtain(s, 30, 230, 270, 1366, 0); pl.curtain(s, 1420, 1610, 270, 1366, 1)
def diwani_story_3(folder):
    """Timmarasu shows five fingers with one hand and one finger with the other."""
    s = Scene('diwani_story_3', 9103); timmarasu(s, (560, 1366), 1.02, False, 'stand', 0, ((0, -620), (140, -600)), ((215, -715), (180, -872)), ('point', 'open'), (-.2, .0), seed=6, step=.4); emperor(s, (1130, 1366), .98, True, 'stand', 0, ((0, 0), (-70, -470)), ((0, 0), (206, -610)), ('fist', 'open'), (0, 0), court=True, seed=4, tilt=6, step=.3); s.pale = .9; pl.lamp(s, 840, 1376, 420); s.pale = .7; tentroom(s); s.pale = 1.; s.glow(840, 940, 330, .34); s.ground(1386, 60, 1580, 10, .4); s.save(folder, 1412, 1440)
def sling(s, H, up, k, lw):
    """A white cloth that carries the hurt arm."""
    s.part([up(p) for p in ((-96, -590, 1), (-90, -640), (-20, -700), (30, -800, 1), (46, -790, 1), (60, -690), (84, -620), (70, -580, 1), (0, -560))], 0., lw * .8, [([up(p) for p in P], [.4, 1.8, .4]) for P in (((36, -780), (20, -680), (-70, -600)), ((44, -770), (46, -670), (10, -580)), ((-80, -630), (-20, -610), (60, -620)))], .16, 14 * k, 0, H)
def diwani_truth_1(folder):
    """Two lords help Sultan Mahmud, whose arm lies in a sling, to a quiet horse."""
    s = Scene('diwani_truth_1', 9104); lord(s, (330, 1370), 1.0, False, 'stand', 6, ((0, 0), (120, -560)), ((0, 0), (250, -640)), ('open', 'open'), (0, 0), head=LORDS[0], mail=True, sword=True, seed=5, step=.5); sultan(s, (690, 1368), .98, False, 'stand', 10, None, ((0, 0), (200, -640)), ('fist', 'open'), (0, 0), seed=4, tilt=16, step=.3, front=lambda H, up, k, lw: sling(s, H, up, k, lw)); s.horse((1090, 1364), .92, False, legs='stand', tone=.05, seed=9, reins=None); s.pale = .85; lord(s, (1500, 1350), .92, True, 'stand', 4, ((0, 0), (110, -560)), ((0, 0), (150, -620)), ('fist', 'fist'), (0, 0), head=LORDS[1], coat=.24, seed=8)
    s.pale = .6; s.army(1100, 60, 700, 12, 66, .4, flags=0, flip=True); [pl.banner(s, (x, 1120), (x + 90, 960 + i * 14), 90, tone=.2) for i, x in enumerate((120, 300, 470))]; s.pale = 1.; far(s); s.ground(1386, 40, 1600, 12, .4); grasses(s, (60, 1000, 1590)); s.save(folder, 1412, 1440)
def diwani_truth_2(folder):
    """Emperor Krishnadevaraya rides with his army under a dark hill fort, and the riders before him turn away."""
    s = Scene('diwani_truth_2', 9105); at, k = (640, 1374), .98; a, m = V3(*sh.saddle(s, at, k)(478, 384)), .755 * k; hilt = lambda: s.talwar(tuple(a + V3(20, -2) * m), math.radians(125), 320 * m, m * 1.05); empride(s, at, k, False, 'walk', ((0, 0), (8, -548)), ((0, 0), (190, -620)), (('fist', hilt, 6 * m), 'reins'), 4, turns=(-.2, .1), seed=4, horse=dict(tone=.05, seed=9)); s.pale = .9; rider(s, (230, 1330), .76, seed=7); s.pale = .8; rider(s, (60, 1250), .56, seed=8); rider(s, (430, 1210), .46, seed=10); s.pale = .7; [flagrider(s, (x, y), k, False, 'gallop', .3, who=LORDS[i], coat=c, seed=9 + i, horse=dict(tone=t, seed=5 + i)) for i, (x, y, k, c, t) in enumerate(((1330, 1210, .46, .2, .2), (1520, 1140, .34, .06, .06)))]
    s.pale = .62; at = pl.tableland(s, (1060, 1400), (860, 1640), 420, 1100, trees=50, seed=8, tone=.3); pl.farfort(s, at, 1074, 1386, 34, towers=6, house=2, tone=.5); s.pale = .55; s.army(1110, 40, 700, 14, 62, .36, flags=2); s.pale = 1.; far(s); s.dust(1120, 1400, .1); s.ground(1386, 40, 1600, 12, .4); grasses(s, (60, 1590)); s.save(folder, 1412, 1440)
def diwani_truth_3(folder):
    """Emperor Krishnadevaraya leads the thin Sultan back to his seat; behind the curtain a minister looks on."""
    s = Scene('diwani_truth_3', 9106); emperor(s, (390, 1370), .98, False, 'stand', 0, ((0, 0), (-80, -480)), ((0, 0), (250, -560)), ('fist', 'open'), (0, 0), seed=4, sword=True, step=.5); sultan(s, (950, 1370), .98, False, 'stand', 4, ((-195, -655), (-272, -575)), ((128, -615), (104, -480)), ('open', 'open'), (0, 0), seed=5, look_back=True, tilt=8, step=.7, own=True); s.pale = .95; pl.curtain(s, 1430, 1610, 300, 1366, 1, tone=.2); s.pale = .8; lord(s, (1400, 1350), .86, True, 'stand', 6, ((0, 0), (90, -480)), ((0, 0), (120, -500)), ('fist', 'fist'), (0, 0), head=LORDS[2], seed=8, tilt=8); s.pale = .9; pl.seat(s, 1170, 1376, 250, 150, saffron=0.)
    s.pale = .6; pl.arcade(s, [90, 560, 1060, 1560], 150, 30, 150); s.pale = 1.; pl.carpet(s, 60, 1580, 1376, 1424); s.save(folder, 1424, 1440)


# ================================================================ 2 The Road Up the Rock
def crag(s, x0, x1, y0, y1, tone=.24, seed=1):
    """Broad blocks of broken granite, one beside and one before the other: flat tops in steps, chipped corners, cracks. y0: the highest top, y1: the ground."""
    g = np.random.RandomState(seed); W, H = x1 - x0, y1 - y0
    def block(a, e, top, foot, tn, lw=4.):
        w, h = e - a, foot - top; j = lambda v: g.uniform(-v, v); q = lambda u, v, *z: (a + w * u, top + h * v) + z
        o = [q(.015, 1., 1), q(-.01 + j(.01), .62, 1), q(.03, .40 + j(.03), 1), q(.015, .20 + j(.04), 1), q(.09, .07 + j(.02), 1), q(.30 + j(.04), .035, 1), q(.36, .0, 1), q(.63 + j(.05), .02 + j(.02), 1), q(.69, .085, 1), q(.90, .10 + j(.02), 1), q(.975, .24 + j(.03), 1), q(.955, .46, 1), q(1.005, .60 + j(.04), 1), q(1., 1., 1)]
        fl = g.rand() < .5; r_ = lambda u, v: q(1 - u, v) if fl else q(u, v); F = []
        def crack(u, v, du, n, l_, wt):          # straight pieces that change direction sharply, each a little thinner
            P = [(u, v)]
            for i in range(n): P.append((P[-1][0] + du + g.uniform(-.045, .045) * (1 if i % 2 else -1.4), P[-1][1] + l_ * g.uniform(.6, 1.3)))
            for i in range(n): a_, b_ = P[i], P[i + 1]; F.append(([r_(*a_), r_(*b_)], [wt * (1 - i / n) + .5, wt * .8 * (1 - (i + 1) / n) + .3]))
            return P
        e_ = g.uniform(.58, .74); K = [(0., g.uniform(.34, .44)), (g.uniform(.14, .24), g.uniform(.24, .30)), (g.uniform(.36, .48), g.uniform(.28, .36)), (e_, g.uniform(.22, .28)), (1., g.uniform(.34, .46))]
        for a_, b_ in list(zip(K, K[1:]))[g.randint(0, 2):]: F.append(([r_(*a_), r_(*b_)], [g.uniform(.6, 2.4), g.uniform(.5, 1.8)]))
        P1 = crack(*K[3], g.uniform(-.02, .03), 4, .17, 3.4); crack(g.uniform(.22, .4), g.uniform(.32, .38), g.uniform(-.04, .04), 3, .17, 2.4)
        m = s.part(o, tn, lw, F, .2, 14, keep=False); sh_ = lambda *L: s.P.inside(np.array([r_(*z) for z in L], float)).astype(np.float32)
        s.wash(m, sh_(*K[3:], (1.02, 1.02), (P1[-1][0], 1.02), *P1[::-1]), .55, .2 * s.pale, .7, soften=3); s.wash(m, sh_(*K, (1.02, 1.02), (-.02, 1.02)), .3, .08 * s.pale, .7, soften=3); s.done(m)
    block(x0 + W * .30, x0 + W * .62, y0 + H * .62, y1 + H * .03, tone * .8, 3.4); block(x0, x0 + W * .56, y0 + H * .22, y1, tone); block(x0 + W * .48, x1, y0, y1, tone * 1.15)
def udayagiri_story_1(folder):
    """Soldiers climb a path one behind the other, and the first one has to turn sideways to get past a rock."""
    s = Scene('udayagiri_story_1', 9201); g = lambda x: 1330 - (x - 200) * .40
    for x, k, sd, h in ((960, .82, 5, ((0, 0), (110, -700))), (690, .84, 7, None), (400, .86, 11, None), (110, .88, 8, None)):
        y = g(x) + 12; q = (lambda p, x=x, y=y, k=k: (x + p[0] * k, y + p[1] * k)); hold = ('fist', shaft(s, q((150, -1010)), q((132, -60)), 7), 6)
        if x == 960: soldier(s, (x, y), k, False, 'stand', 4, ((0, 0), (178, -650)), ((0, 0), (262, -690)), ('open', 'open'), (-.7, -.7), seed=sd, step=.5)
        else: soldier(s, (x, y), k, False, 'stand', 10, ((0, 0), (110, -560)), ((0, 0), (190, -640)), (hold, 'open'), (0, 0), seed=sd, shield=sd != 8, step=.9)
    s.part([(-60, 1470, 1), (-60, g(-60) + 8, 1), (200, g(200) + 6, 1), (250, g(250) + 14, 1), (480, g(480) + 8, 1), (760, g(760) + 6, 1), (800, g(800) + 16, 1), (1100, g(1100) + 6, 1), (1240, g(1240), 1), (1720, g(1600) + 40, 1), (1720, 1470, 1)], .2, 4., [(L, w) for L, w in (([(250, g(250) + 14), (300, 1400)], [2.6, 1.6]), ([(300, 1400), (280, 1440)], [1.6, .4]), ([(800, g(800) + 16), (764, 1220)], [3.4, 2.4]), ([(764, 1220), (800, 1310)], [2.4, 1.6]), ([(800, 1310), (780, 1400)], [1.6, .4]), ([(1240, g(1240)), (1290, 1080)], [3.2, 2.6]), ([(1290, 1080), (1262, 1190)], [2.6, 1.8]), ([(1262, 1190), (1300, 1330)], [1.8, .4]), ([(520, 1300), (560, 1392)], [1.8, .4]), ([(1020, 1130), (1000, 1230)], [2., .5]), ([(1450, 1020), (1490, 1150)], [2.4, 1.2]), ([(1490, 1150), (1470, 1260)], [1.2, .3]))], .24, 60); crag(s, 1120, 1900, 380, 1080, .24, 3); udayagiri(s, 1120, (420, 760), (250, 960), 330, .5); s.sky(560, .1, 2); s.save(folder, 1426, 1440)
def udayagiri_story_2(folder):
    """Emperor Krishnadevaraya sits on a boulder and pats it with his hand like a man who has time."""
    s = Scene('udayagiri_story_2', 9202); emperor(s, (560, 1150), 1.06, False, 'sit', 0, ((0, 0), (-170, -30)), ((0, 0), (170, -74)), ('open', 'open'), (0, .5), seed=4, court=True, tilt=-4); s.rock([(140, 1420), (170, 1270), (270, 1180), (460, 1160), (700, 1158), (860, 1190), (960, 1290), (990, 1420)], .2, 4.2, 6, 60)
    s.pale = .9; q = (1190 + 200 * .86, 1366 - 560 * .86); cutter(s, (1330, 1366), .88, True, 'stand', 0, ((0, 0), (70, -500)), ((0, 0), (110, -480)), (('fist', lambda: hammer(s, (1290, 760), (1186, 1350), 7), 6), 'fist'), (0, 0), seed=5, tilt=6); s.pale = .8; cutter(s, (1520, 1340), .78, True, 'stand', 0, ((0, 0), (100, -500)), ((0, 0), (130, -480)), (('fist', shaft(s, (1424, 740), (1420, 1340), 6), 6), 'fist'), (0, 0), seed=7); udayagiri(s, 1130, (1050, 1360), (850, 1600), 330, .5); s.pale = 1.; far(s); s.ground(1398, 40, 1600, 12, .4); grasses(s, (60, 1100, 1590)); s.save(folder, 1418, 1440)
def udayagiri_story_3(folder):
    """Stonecutters lift a boulder out of the way with iron bars, and high above small heads look over the wall."""
    s = Scene('udayagiri_story_3', 9203)
    for x, k, fl, sd, a, c in ((300, 1.0, False, 5, (150, 560), (700, 1360)), (1270, .98, True, 7, (1420, 580), (930, 1372))):
        d = unit(V3(*c) - V3(*a)); sg = -1 if fl else 1; p1 = V3(*a) + d * (210 if not fl else 190); p2 = p1 + d * 190; w = lambda p: ((p[0] - x) * sg / k, (p[1] - 1366) / k); bar = lambda a=a, c=c: stick(s, a, c, 7, .6, 2.4)
        cutter(s, (x, 1366), k, fl, 'stand', 12, ((0, 0), tuple(w(p1))), ((0, 0), tuple(w(p2))), (('fist', bar, 7), 'fist'), (0, 0), seed=sd, own=False, step=.8)
    crag(s, 520, 1070, 1150, 1382, .24, 5); s.pale = .9; [pl.boulder(s, [(x - r, 1384), (x - r * .8, 1384 - r * .9), (x, 1384 - r * 1.2), (x + r * .8, 1384 - r * .8), (x + r, 1384)], .2, 3., 3, 20) for x, r in ((1510, 56), (1590, 38), (90, 44))]
    s.pale = .62; pl.wall(s, (640, 480), (1200, 480), 70, 70, mw=34, tone=.24); [soldier(s, (x, 480), .125, x > 900, 'stand', 16, None, None, ('fist', 'fist'), (0, 0), seed=3, tilt=20) for x in (760, 850, 960, 1050)]; at = pl.tableland(s, (620, 1220), (360, 1500), 470, 1120, trees=60, seed=8); s.pale = 1.; far(s); s.ground(1392, 40, 1600, 12, .4); s.save(folder, 1412, 1440)
def udayagiri_truth_1(folder):
    """Nuniz stands on a wide new road with his horse on a rope and looks up at the fort."""
    s = Scene('udayagiri_truth_1', 9204); portuguese(s, (840, 1370), 1.02, False, -3, ((0, 0), (-190, -560)), ((0, 0), (110, -480)), ('fist', 'fist'), tilt=-20, seed=6, sword=False); pl.rope(s, [(650, 806), (600, 850), (560, 830), (520, 800)], 4.); s.horse((250, 1366), .86, False, legs='stand', tone=.2, seed=9, cloth=True); s.pale = .8; [pl.boulder(s, [(x - r, y), (x - r * .8, y - r * .9), (x, y - r * 1.2), (x + r * .8, y - r * .8), (x + r, y)], .2, 3., 3, 20) for x, y, r in ((1530, 1390, 80), (1430, 1396, 44), (1180, 1130, 40), (1000, 1080, 26))]
    s.pale = .7; cutter(s, (1420, 1250), .42, True, 'stand', 10, ((0, 0), (100, -480)), ((0, 0), (170, -500)), (('fist', shaft(s, (1330, 900), (1376, 1240), 4), 3), 'fist'), (0, 0), seed=5); s.pale = .6; pl.path(s, [(1190, 560), (1140, 640), (1230, 740), (1110, 860), (1240, 1000), (1060, 1180), (1060, 1410)], 26, 420, .4, 30); at = pl.tableland(s, (1040, 1390), (820, 1620), 360, 1080, trees=50, seed=8); pl.farfort(s, at, 1054, 1376, 40, towers=6, house=2); s.pale = 1.; far(s); s.ground(1386, 40, 1600, 12, .4); grasses(s, (60, 1590)); s.save(folder, 1412, 1440)
def udayagiri_truth_2(folder):
    """Tirumala Rautaraya, uncle of the king of Odisha, goes down on one knee and lays his turban at the feet of Emperor Krishnadevaraya, who holds out an open hand to him."""
    s = Scene('udayagiri_truth_2', 9205); emperor(s, (430, 1370), .98, False, 'stand', 4, ((0, 0), (-70, -480)), ((0, 0), (196, -560)), ('fist', 'open'), (0, .5), seed=4, tilt=14, mood='down', step=.3)
    s.man((1210, 1340), 1., True, 'kneel', 50, ((0, 0), (346, -196)), ((0, 0), (474, -194)), ('open', 'open'), (.8, .9), dress='dhoti_long', skirt=.05, beads=True, sash=0., over=cloth(s, .1), jewel=False, head=dict(hat=knot, moustache='down', age=1, tone=.3, nose=.4, face=dict(nose=.4, jaw=.4, chin=.3, mature=.9, skin=.4)), tilt=20, seed=6)
    x, y = 786, 1268; s.part([(x + 34, y - 6, 1), (x + 64, y - 14), (x + 82, y + 8), (x + 84, y + 44, 1), (x + 60, y + 46, 1), (x + 56, y + 20), (x + 36, y + 12)], .04, 2.6, [([(x + 48, y - 2), (x + 68, y + 12), (x + 72, y + 40)], [.4, 1.5, .4])], .24, 7); s.part([(x - 90, y - 22), (x - 83, y - 53), (x - 34, y - 43), (x + 33, y - 43), (x + 83, y - 56), (x + 92, y - 24), (x + 70, y + 4), (x, y + 12), (x - 70, y + 4)], .07, 3.4, [([(x - 84, y - 36), (x - 15, y - 25), (x + 86, y - 40)], [.6, 2.4, .6]), ([(x - 86, y - 19), (x - 7, y - 7), (x + 87, y - 24)], [.5, 2.2, .5]), ([(x - 71, y - 3), (x, y + 3), (x + 49, y - 7)], [.4, 1.8, .4])], .26, 14)
    s.part([(x - 77, y - 44), (x - 68, y - 77), (x - 25, y - 96), (x + 28, y - 96), (x + 70, y - 75), (x + 77, y - 44), (x, y - 34)], .12, 3.2, [([(x - 70, y - 59), (x - 4, y - 71), (x + 49, y - 89)], [.5, 2.2, .5]), ([(x - 49, y - 84), (x + 7, y - 64), (x + 71, y - 55)], [.5, 2.2, .5]), ([(x - 15, y - 96), (x + 33, y - 80), (x + 73, y - 67)], [.4, 1.8, .4])], .26, 14); body.under(s, x, 1340, 150)
    s.pale = .78; [soldier(s, (x, 1330), k, fl, 'stand', 2, ((0, 0), (70, -480)), ((0, 0), (90, -470)), (('fist', lambda x=x, k=k, fl=fl: s.spear((x + (-1 if fl else 1) * 104 * k, 1330 - 1090 * k), (x + (-1 if fl else 1) * 104 * k, 1330), 3.4, 90), 5), 'fist'), (0, 0), seed=sd, tilt=26) for x, k, fl, sd in ((130, .78, False, 7), (1400, .78, True, 5), (1560, .76, True, 8))]; s.pale = .55; pl.wall(s, (-40, 1190), (1700, 1190), 430, 430, mw=70, tone=.14, seed=5); s.pale = 1.; s.ground(1386, 40, 1600, 12, .4); s.save(folder, 1412, 1440)
def udayagiri_truth_3(folder):
    """Two farmers of today, a father and his daughter, walk with their goats through a ruined hall of grey stone."""
    s = Scene('udayagiri_truth_3', 9206); c = V3(700 + 190 * .98, 1370 - 560 * .98); s.man((700, 1370), .98, False, 'stand', 2, ((0, 0), (150, -560)), ((0, 0), (60, -480)), (('fist', shaft(s, (880, 640), (884, 1376), 7), 6), 'fist'), (0, 0), coat=.02, skirt=.0, dress='dhoti_long', bare=False, over=cloth(s), hem=None, plain=True, sash=None, jewel=False, head=dict(hat='wound', moustache='down', tone=.02, saffron=.5, age=0, nose=.2, face=dict(skin=.8, mature=.5)), seed=5, step=.6)
    s.man((400, 1372), .72, False, 'stand', 0, ((0, 0), (60, -470)), ((0, 0), (168, -640)), ('fist', 'open'), (0, 0), dress='ghagra', coat=.24, skirt=.10, big=.21, over=lambda H, up, k, lw: s.part([up(p) for p in ((-46, -620, 1), (-52, -540), (-66, -462, 1), (0, -452), (66, -462, 1), (54, -540), (46, -620, 1))], .24, lw * .9, [([up((x_, -590)), up((x_ * 1.4, -466))], [.4, 1.5]) for x_ in (-22, 6, 28)], .2, 14 * k, 0, H), hem='leaf', jewel=False, head=dict(hat='child', moustache=None, nose=-.4, tone=.4), seed=6); goat(s, 1260, 1376, 1.05, False, .06, 3); goat(s, 1560, 1360, .92, False, .4, 4); goat(s, 170, 1384, .74, False, .2, 5)
    s.pale = .7; stonehall(s, (250, 640, 1040), 200, 1300, 44); s.pale = .8; pl.boulder(s, [(1290, 1310), (1300, 1220), (1400, 1190), (1560, 1230), (1580, 1310)], .2, 3., 4, 30); s.pale = .62; [s.part([(x - 40, y, 1), (x - 38, 1300, 1), (x + 38, 1300, 1), (x + 40, y + 34, 1), (x + 6, y + 12)], .16, 3., (), .3, 12) for x, y in ((1420, 640), (1230, 820))]; rockhills(s, 1180, ((1330, 260, 300), (840, 200, 200), (460, 200, 240)), .42); s.pale = 1.; pl.sun(s, 1400, 300, 60); s.ground(1386, 40, 1600, 12, .4); grasses(s, (60, 1040, 1590)); s.save(folder, 1412, 1440)


# ================================================================ 3 The Eastern Gate
def kondavidu_story_1(folder):
    """Tired soldiers sit with their backs to a ladder, and one looks along the road home."""
    s = Scene('kondavidu_story_1', 9301); soldier(s, (330, 1330), .96, False, 'sit', 4, ((0, 0), (90, -140)), ((0, 0), (150, -130)), ('open', 'open'), (0, 0), seed=5, tilt=30, head=dict(face=dict(shut=1, skin=.8))); soldier(s, (790, 1336), .98, False, 'sit', -4, ((0, 0), (-150, -74)), ((0, 0), (150, -120)), ('fist', 'open'), (0, 0), seed=8, tilt=24, head=dict(moustache='down')); soldier(s, (1230, 1334), .96, False, 'sit', 0, ((0, 0), (-150, -74)), ((0, 0), (170, -160)), ('fist', 'open'), (0, 0), seed=7, tilt=-6, head=dict(moustache='down')); s.pale = .9; s.shield((1010, 1300), 96, 1., .8, .3)
    pl.ladder(s, (120, 1040), (1440, 980), 40, 24); [stick(s, (x, 950), (x + d, 1360), 9, .3) for x, d in ((210, -50), (210, 60), (1380, -60), (1380, 50))]; s.pale = .6; pl.path(s, [(1560, 900), (1500, 960), (1580, 1060), (1500, 1200), (1600, 1400)], 14, 130, .45, 10); s.pale = .6; at = pl.tableland(s, (180, 760), (40, 1000), 560, 1080, trees=70, seed=5); pl.farfort(s, at, 196, 744, 44, towers=8, house=2); s.pale = .45; pl.tableland(s, (860, 1100), (740, 1260), 700, 1060, trees=30, seed=9); s.pale = 1.; far(s); pl.sun(s, 1420, 560, 66); s.ground(1386, 40, 1600, 12, .4); s.save(folder, 1412, 1440)
def kondavidu_story_2(folder):
    """Timmarasu lays a small purse in the hand of Emperor Krishnadevaraya, who had expected something larger."""
    s = Scene('kondavidu_story_2', 9302); k = 1.; timmarasu(s, (1130, 1370), k, True, 'stand', 4, ((0, 0), (90, -480)), ((0, 0), (224, -690)), ('fist', ('fist', lambda: purse(s, (872, 716), 1.25), 5)), (0, 0), seed=6, step=.4); emperor(s, (560, 1370), .98, False, 'stand', 0, ((0, 0), (-80, -480)), ((0, 0), (262, -564)), ('fist', 'open'), (0, 0), seed=4, tilt=16, mood='down', sword=True, step=.4)
    s.pale = .75; pl.cannon(s, 1470, 1290, .8, True); pl.cannon(s, 190, 1290, .74, False); s.pale = .6; at = pl.tableland(s, (620, 1040), (420, 1260), 480, 1090, trees=50, seed=5); pl.farfort(s, at, 636, 1024, 34, towers=6, house=1); s.pale = 1.; far(s); s.ground(1386, 40, 1600, 12, .4); grasses(s, (60, 860, 1590)); s.save(folder, 1412, 1440)
def kondavidu_story_3(folder):
    """An old mason draws a small door in the sand for Timmarasu and looks over his shoulder."""
    s = Scene('kondavidu_story_3', 9303); s.man((520, 1330), 1.02, False, 'kneel', 22, ((0, 0), (110, -280)), ((0, 0), (262, -330)), ('fist', ('fist', shaft(s, (806, 850), (788, 1384), 5), 5)), (0, 0), dress='dhoti', skirt=.04, jewel=False, hem=None, look_back=True, seed=8, head=dict(hat=smallturban, moustache='down', beard='full', age=2, nose=.5, tone=.0, face=dict(skin=1., mature=1.))); timmarasu(s, (1240, 1330), .98, True, 'kneel', 16, ((0, 0), (110, -290)), ((0, 0), (236, -330)), ('fist', 'open'), (0, 0), seed=6, tilt=14)
    s.part([(872, 1426, 1), (872, 1384), (904, 1356), (936, 1384), (936, 1426, 1)], .5, 2.4, (), .2, 8); q = [(846, 1428), (846, 1372), (872, 1342), (904, 1328), (936, 1342), (962, 1372), (962, 1428)]; [b(s, p, w, dry=.2) for p, w in ((q, [4., 5., 5., 5., 4.]), ([(782, 1386), (784, 1428), (846, 1428)], [2., 3.6, 4.]), ([(962, 1428), (1040, 1430), (1180, 1427)], [4., 3., 1.]))]; lay(s); s.pale = .6; pl.wall(s, (-40, 1190), (1700, 1190), 620, 560, mw=80, tone=.2, seed=6); s.pale = 1.; s.ground(1360, 40, 500, 5, .3); s.ground(1360, 1300, 1600, 4, .3); s.save(folder, 1434, 1440)
def kondavidu_truth_1(folder):
    """Soldiers stand on a wooden platform as high as the wall of the fort and step over onto it; below, Timmarasu points up to them."""
    s = Scene('kondavidu_truth_1', 9304); timmarasu(s, (300, 1370), 1., False, 'stand', 2, ((0, 0), (-80, -480)), ((0, 0), (232, -800)), ('fist', 'point'), (0, 0), seed=6, step=.5, tilt=-14); s.pale = .92; soldier(s, (600, 1364), .9, False, 'stand', 6, ((0, 0), (100, -560)), ((0, 0), (150, -520)), (('fist', lambda: s.spear((722, 440), (730, 1364), 3.4, 90), 5), 'fist'), (0, 0), seed=5, shield=True, tilt=-16)
    y = 650; s.pale = .9; soldier(s, (930, y), .5, False, 'stand', 4, ((0, 0), (70, -480)), ((0, 0), (90, -470)), (('fist', lambda: s.spear((986, y - 560), (984, y), 2.6, 60), 4), 'fist'), (0, 0), seed=8); soldier(s, (1110, y), .5, False, 'stand', 10, ((0, 0), (90, -560)), ((0, 0), (150, -600)), ('fist', 'open'), (0, 0), seed=7, step=1.2, shield=True); s.pale = .84; soldier(s, (1330, y - 6), .48, False, 'stand', 4, ((0, 0), (80, -480)), ((0, 0), (120, -520)), ('fist', 'fist'), (0, 0), seed=10, step=.8)
    s.pale = .95; pl.ladder(s, (700, 1384), (812, y), 34, 16); s.part([(780, y, 1), (1200, y, 1), (1200, y + 26, 1), (780, y + 26, 1)], .3, 3.2, [([(800, y + 13), (1180, y + 13)], [.4, 1.5, .4])], .3, 10); [stick(s, (x, y + 20), (x + d, 1386), 15, .3) for x, d in ((830, -10), (1000, 0), (1170, 8))]; [stick(s, (816, y_), (1180, y_ + 6), 10, .3) for y_ in (900, 1150)]; [stick(s, a, c, 8, .34) for a, c in (((832, 900), (998, 676)), ((1002, 900), (1168, 676)), ((828, 1150), (998, 906)), ((1002, 1150), (1172, 906)), ((826, 1380), (998, 1156)), ((1002, 1380), (1174, 1156)))]
    s.pale = .85; pl.wall(s, (1190, 1380), (1700, 1390), 730, 760, mw=96, tone=.26, seed=6); s.pale = 1.; far(s); pl.sun(s, 500, 260, 60); s.ground(1390, 40, 1600, 12, .4); grasses(s, (60, 1100)); s.save(folder, 1412, 1440)
VIRA = dict(hat=knot, moustache='thin', tone=.0, saffron=.5, nose=.3, face=dict(nose=.3, jaw=-.4, chin=.1, mature=-1., eye=.4, skin=.5))
def kondavidu_truth_2(folder):
    """Prince Virabhadra stands upright in a pillared hall and takes the rolled grant of a district from an officer of the emperor."""
    s = Scene('kondavidu_truth_2', 9305); y = 724; roll = lambda: (s.part([(752, y - 34, 1), (774, y - 34, 1), (778, y + 34, 1), (756, y + 34, 1), (750, y)], .5, 2.4, (), .3, 7), b(s, [(766, y + 31), (758, y + 74), (770, y + 112)], [2.6, 2., .5]), s.part(ring((764, y + 122), 17), .62, 2.4, (), .3, 7), s.part(ring((890, y), 32, 11, .5), .04, 3., [(ring((890, y), 20, 11, .5), 2.), (ring((890, y), 9, 9, .5), 1.8)], .16, 6), s.part([(612, y - 31, 1), (890, y - 32, 1), (870, y), (890, y + 32, 1), (612, y + 31, 1), (600, y)], .07, 3.6, [([(618, y - 31), (740, y - 33), (888, y - 32)], [2., 3.4, 2.]), ([(630, y + 14), (740, y + 19), (866, y + 16)], [.4, 1.8, .4]), ([(790, y - 16), (830, y - 14), (866, y - 16)], [.3, 1.4, .3])], .34, 18), lay(s))
    s.man((1120, 1370), 1.02, True, 'stand', -2, ((0, 0), (-70, -480)), ((0, 0), (142, -622)), ('fist', 'open'), (0, -.12), dress='dhoti_long', skirt=.02, pattern=(50, 1.), beads=True, sash=.5, over=cloth(s, .06), head=VIRA, tilt=-4, seed=4, step=.4)
    s.man((450, 1370), 1., False, 'stand', 2, ((0, 0), (-70, -480)), ((0, 0), (226, -646)), ('fist', ('fist', roll, 5)), (0, 0), dress='dhoti_long', skirt=.03, over=cloth(s, .08), sash=0., jewel=False, beads=True, head=dict(hat=kullayi(.72, False), moustache='up', tone=.12, face=dict(nose=.2, jaw=.6, chin=.3, mature=.3, skin=.7)), seed=9, step=.5, tilt=4)
    s.pale = .8; soldier(s, (1490, 1340), .8, True, 'stand', 2, ((0, 0), (70, -480)), ((0, 0), (90, -470)), (('fist', lambda: s.spear((1490 - 104 * .8, 1340 - 1090 * .8), (1490 - 104 * .8, 1340), 3.4, 90), 5), 'fist'), (0, 0), seed=7, tilt=10); s.pale = .6; stonehall(s, (196, 1316, 1800)); s.part([(20, 130, 1), (1620, 130, 1), (1620, 190, 1), (20, 190, 1)], .16, 3., (), .26, 12); s.pale = .45; rockhills(s, 1180, ((400, 300, 200), (1200, 360, 170)), .4); s.pale = 1.; pl.boards(s, 1386, n=3); s.save(folder, 1420, 1440)
def bridalveil(s, H, up, k, lw):
    """A veil that covers the whole face, and strings of flowers on it."""
    [s.part([(p[0] + 9 * k * math.cos(a), p[1] + 9 * k * math.sin(a)) for a in np.linspace(0, 6.28, 7)[:-1]], .1, lw * .5, (), 0, 0, .6, H) for q in (((-60, -960), (-20, -930), (30, -926), (74, -950)), ((-62, -930), (-24, -896), (30, -890), (78, -920))) for p in map(up, map(tuple, sp(q, 8)))]
    s.part([up(p) for p in ((-70, -1000), (-30, -1040), (30, -1044), (76, -1000), (98, -900), (110, -790), (124, -650, 1), (80, -630), (40, -650), (-10, -634), (-60, -652), (-116, -640, 1), (-106, -780), (-90, -900))], .04, lw, [([up(p) for p in P], [.4, 2., .4]) for P in (((-40, -1010), (-62, -860), (-80, -660)), ((0, -1020), (-14, -840), (-24, -650)), ((30, -1020), (40, -840), (36, -660)), ((56, -1000), (80, -840), (88, -650)))], .2, 20 * k, 0., H, deco=lambda: band(H, [up(p) for p in ((-112, -656), (-60, -668), (-10, -650), (40, -666), (80, -646), (120, -666))], 7, 12, m='leaf', lw=1.2))
def kondavidu_truth_3(folder):
    """A bride from Odisha comes down from an elephant over a little stair, and Emperor Krishnadevaraya holds out his hand to her."""
    s = Scene('kondavidu_truth_3', 9306); emperor(s, (420, 1372), .98, False, 'stand', 2, ((0, 0), (-80, -480)), ((0, 0), (272, -640)), ('fist', 'open'), (0, 0), court=True, seed=4, step=.4); woman(s, (900, 1306), .92, True, 'stand', 0, ((0, 0), (70, -500)), ((0, 0), (190, -610)), ('open', 'open'), (0, 0), coat=.2, skirt=.0, seed=6, front=lambda H, up, k, lw: bridalveil(s, H, up, k, lw)); s.pale = .95
    [s.part([(x_, y_, 1), (1080, y_, 1), (1080, y_ + 58, 1), (x_ - 4, y_ + 58, 1)], .26, 3., [([(x_ + 10, y_ + 14), (1070, y_ + 14)], [1.2, 1.6, 1.2])], .28, 9) for x_, y_ in ((790, 1318), (1000, 1250))]; s.pale = .9; s.elephant((1270, 1366), .96, False, legs='stand'); s.pale = .7; s.pale = .6; pl.water(s, 1040, 1180, 20, 1620, .16, 40, 1.); s.pale = 1.; far(s); pl.sun(s, 720, 330, 66); s.ground(1390, 40, 1600, 12, .4); s.save(folder, 1412, 1440)


# ================================================================ 4 Raichur
def raichur_story_1(folder):
    """A farmer leans on his plough between two rivers and lets two kings' messengers take his tax at the same time, one from each side."""
    s = Scene('raichur_story_1', 9401); s.man((800, 1370), .96, False, 'stand', 0, ((0, 0), (-190, -520)), ((0, 0), (200, -520)), ('open', 'open'), (0, 0), dress='dhoti', skirt=.04, hem=None, jewel=False, head=dict(hat='wound', moustache='down', beard='full', age=2, nose=.3, tone=.02, face=dict(skin=1., mature=1.)), seed=8, step=.2); soldier(s, (330, 1370), .96, False, 'stand', 6, ((0, 0), (-80, -480)), ((0, 0), (250, -560)), ('fist', 'open'), (0, 0), seed=7, sword=True, head=dict(saffron=.5)); lord(s, (1290, 1370), .96, True, 'stand', 6, ((0, 0), (-80, -480)), ((0, 0), (260, -560)), ('fist', 'open'), (0, 0), head=LORDS[1], seed=5, sword=True)
    s.pale = .85; plough(s, 640, 1330, .7); s.pale = .7; pl.field(s, 1150, 1330, 420, 1240, 820, 11); s.pale = .7; pl.water(s, 1060, 1300, 10, 330, .22, 26, 1.); pl.water(s, 1060, 1300, 1330, 1640, .22, 26, 1.); s.pale = .5; pl.forest(s, 1060, 20, 1620, 40, seed=5); rockhills(s, 1050, ((420, 200, 220), (1200, 230, 260)), .42); s.pale = 1.; pl.sun(s, 820, 300, 60); s.ground(1386, 40, 1600, 12, .4); s.save(folder, 1412, 1440)
def raichur_story_2(folder):
    """A Muslim archer and a Hindu spearman of the same army share one water bag, and gunners in the other camp do the same."""
    s = Scene('raichur_story_2', 9402); waterskin(s, (660, 800), 1.); soldier(s, (400, 1370), 1.0, False, 'stand', 4, ((0, 0), (110, -480)), ((0, 0), (206, -600)), (('fist', lambda: s.spear((536, 250), (560, 1370), 3.6, 100), 6), 'open'), (0, 0), seed=7, shield=True); s.man((930, 1370), 1.0, True, 'stand', 4, ((0, 0), (90, -480)), ((0, 0), (218, -590)), ('fist', 'open'), (0, 0), coat=.1, skirt=.04, sash=.5, quiver=True, head=dict(hat='wound', moustache='thin', beard='full', nose=.4, tone=.03), seed=5)
    s.pale = .7; pl.cannon(s, 1500, 1160, .46, True); waterskin(s, (1302, 948), .5); [bijapuri(s, (x_, 1170), .46, fl, 'stand', 4, ((0, 0), (90, -480)), ((0, 0), (190, -590)), ('fist', 'open'), (0, 0), hat='wound', coat=c, seed=sd) for x_, fl, c, sd in ((1180, False, .1, 5), (1420, True, .24, 9))]; [pl.heap(s, x_, 1210, 130, 40) for x_ in (1160, 1330, 1520)] ; s.pale = .5; pl.camp(s, 1060, 1000, 1620, 6, 60, flags=2); pl.camp(s, 1050, 40, 620, 6, 56, flags=2); s.pale = 1.; far(s); s.ground(1386, 40, 1600, 12, .4); grasses(s, (60, 700, 1590)); s.save(folder, 1412, 1440)
def raichur_story_3(folder):
    """Gunners of Bijapur jump back from their cannon with their hands on their ears."""
    s = Scene('raichur_story_3', 9403); pl.cannon(s, 960, 1370, 1.5); [bijapuri(s, (x_, 1370), k, True, 'stand', ln, ((e - 62, -774), (e + 56, -860)), ((e + 250, -748), (e + 150, -868)), ('open', 'open'), (-.32, 0), own=True, hat='wound', coat=c, seed=sd, tilt=14, step=.9, beard=bd, moustache='down', tone=t) for x_, k, ln, c, sd, bd, t, e in ((560, .98, -10, .06, 5, 'short', .2, -142), (280, .92, -14, .2, 9, 'full', .03, -160))]
    s.pale = 1.; [pl.puffs_(s, (x_, y_), h, w, i, .2) for i, (x_, y_, h, w) in enumerate(((1420, 1180, 420, 300), (1560, 1240, 300, 240)))]; b(s, [(1290, 1120), (1360, 1100), (1430, 1106)], [3., 8., 1.], dry=.7); lay(s, .6); s.pale = .72; mounted(s, (330, 1130), .44, False, 'stand', ((0, 0), (-70, -590)), None, ('fist', 'reins'), 0, who=dict(hat='helmet_wound', moustache='thin', beard='short', tone=.04, nose=.2), coat=.1, mail=True, seed=8, horse=dict(tone=.06, seed=6)); s.pale = .6; [pl.cannon(s, x_, 1130, .34) for x_ in (720, 900, 1080)]; [pl.smoke_(s, (x_, 1080), h, i, .2, .4) for i, (x_, h) in enumerate(((860, 240), (1050, 300), (1230, 330)))]; s.pale = 1.; far(s); s.ground(1390, 40, 1600, 12, .4); s.save(folder, 1412, 1440)
def raichur_truth_1(folder):
    """Emperor Krishnadevaraya on his horse pulls down his cap and rides forward while his line runs back past him."""
    s = Scene('raichur_truth_1', 9404); empride(s, (760, 1376), 1.04, False, 'walk', ((0, 0), (12, -950)), ((0, 0), (190, -620)), ('fist', 'reins'), 8, sword=True, seed=4, mood='down', horse=dict(tone=.05, seed=9)); s.pale = .9; soldier(s, (215, 1370), .86, True, 'stand', 14, ((-110, -650), (-10, -580)), ((185, -600), (290, -640)), ('fist', 'fist'), (0, 0), seed=5, step=1.7, head=dict(moustache='down')); soldier(s, (1480, 1366), .86, True, 'stand', 14, ((-110, -650), (-20, -560)), ((180, -600), (280, -540)), ('fist', 'fist'), (0, 0), seed=8, step=1.7, look_back=True, head=dict(moustache='down'))
    s.pale = .7; [soldier(s, (x_, y_), k, True, 'stand', 14, ((-110, -650), (-20, -570)), ((180, -610), (270, -650)), ('fist', 'fist'), (0, 0), seed=sd, step=1.6) for x_, y_, k, sd in ((1230, 1230, .44, 7), (1560, 1210, .42, 11), (330, 1200, .40, 13), (90, 1180, .38, 7))]; s.pale = .6; s.army(1090, 1000, 1600, 9, 60, .36, flip=True); s.pale = 1.; [pl.puffs_(s, (x_, 1120), h, w, i, .14) for i, (x_, h, w) in enumerate(((1200, 420, 280), (1420, 520, 320), (1590, 380, 240)))]; far(s); s.dust(1120, 1410, .13); s.ground(1390, 40, 1600, 12, .4); s.save(folder, 1412, 1440)
def swimmer(s, x, y, k, flip=False, seed=5):
    """Head, shoulder and one arm of a man who swims."""
    H = s.at(x, y, k, 0, flip, seed); s.part([(22, 4, 1), (48, -22), (92, -46), (112, -60), (126, -58), (120, -46), (104, -34), (72, -10), (56, 6, 1)], .12, 2.6 * k ** .5, (), .24, 8 * k, 0, H); s.part([(-24, 4, 1), (-26, -30), (-8, -58), (18, -58), (34, -34), (32, -10), (26, 4, 1)], .14, 2.8 * k ** .5, (), .2, 8 * k, 0, H, deco=lambda: H.b([(-24, -24), (-6, -50), (22, -48)], [6., 13., 5.], dry=.3)); s.part([(-90, 6, 1), (-60, -14), (-20, -14), (20, 6, 1)], .12, 2.6 * k ** .5, (), .22, 8 * k, 0, H); [H.b([(-120 + d, 12 + e), (-20, 16 + e), (120 - d, 10 + e)], [.5, 2.4, .5], dry=.6) for d, e in ((0, 0), (40, 12))]; H.ink(tone=.7 * s.pale)
def raichur_truth_2(folder):
    """Emperor Krishnadevaraya lifts his open hand at the river, and his riders stop at the edge of the water."""
    s = Scene('raichur_truth_2', 9405); empride(s, (690, 1360), 1.0, False, 'stand', ((0, 0), (110, -540)), ((0, 0), (170, -900)), ('reins', 'open'), 0, sword=True, seed=4, mood='down', horse=dict(tone=.05, seed=9)); s.pale = .9; rider(s, (250, 1320), .76, legs='stand', seed=7); s.pale = .8; rider(s, (110, 1230), .54, legs='stand', seed=8); rider(s, (430, 1200), .46, legs='stand', seed=10); s.pale = .75; [swimmer(s, *q) for q in ((1330, 1180, 1., False, 4), (1500, 1110, .8, False, 5), (1220, 1080, .7, False, 6), (1410, 1040, .56, False, 7), (1560, 1200, .9, False, 8))]
    s.pale = .8; pl.water(s, 985, 1420, 1060, 1640, .24, 60, 1.); s.pale = .6; pl.water(s, 985, 1130, 560, 1200, .16, 24, 1., False); s.pale = .5; s.army(990, 1080, 1580, 9, 40, .34); pl.forest(s, 980, 640, 1620, 36, seed=5); rockhills(s, 980, ((1300, 240, 220),), .4); s.pale = 1.; s.ground(1386, 40, 1080, 9, .4); grasses(s, (60, 980)); s.save(folder, 1418, 1440)
def raichur_truth_3(folder):
    """A Portuguese lowers his matchlock and looks up at an empty wall; behind him men already carry off a chest."""
    s = Scene('raichur_truth_3', 9406); x, y, k = 720, 1370, 1.02; q = lambda p: (x + p[0] * k, y + p[1] * k); g0, g1_ = q((-60, -660)), q((400, -330)); d = unit(V3(*g1_) - V3(*g0)); h1, h2 = V3(*g0) + d * 170 * k, V3(*g0) + d * 330 * k; w = lambda p: ((p[0] - x) / k, (p[1] - y) / k)
    portuguese(s, (x, y), k, False, 0, ((0, 0), tuple(V3(*w(h1)) - (30, 14))), ((0, 0), tuple(V3(*w(h2)) - (27, 33))), (('fist', lambda: matchlock(s, g0, g1_, 1.15), 9), 'fist'), hat=steelhat, tilt=-18, seed=6, sword=False, step=.5)
    s.pale = .85; pl.chest(s, 282, 1000, 220, 120); [soldier(s, (a, 1352), .84, True, 'stand', 6, ((0, 0), (h_, -430)), ((0, 0), (h_ + e, -450)), ('fist', 'fist'), (0, 0), seed=sd, step=1.) for a, sd, h_, e in ((460, 7, 40, 40), (150, 5, -70, 60))]; s.pale = .75; pl.bastion(s, 1330, 1300, 760, 170, tone=.24, top='leaf', seed=5); pl.wall(s, (900, 1300), (1700, 1300), 560, 560, mw=80, tone=.2, seed=3); s.pale = .6; portuguese(s, (1010, 1290), .52, False, 0, ((0, 0), (90, -560)), ((0, 0), (150, -560)), (('fist', lambda: matchlock(s, (1060, 1290), (1080, 760), .6), 5), 'fist'), hat=steelhat, seed=8); s.pale = 1.; [pl.puffs_(s, (a, 1270), h, w_, i, .12) for i, (a, h, w_) in enumerate(((1160, 200, 150), (1530, 260, 180)))]; far(s); s.ground(1386, 40, 1600, 12, .4); s.save(folder, 1412, 1440)


if __name__ == '__main__':
    for n in sys.argv[2:]: globals()[n](sys.argv[1]); print(n, 'done', flush=True)
