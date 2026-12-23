"""Small things that only dress the ground: tufts, ferns, flowers, stones, reeds, water lilies. See kit.py for how to run.
The game scatters them by itself (js/ground.js); the first letters of the name decide where they may stand."""
from kit import *
from scenery import foliage, rock, paint_stone, shade, limb, bark


def grass_tuft(n, h, spread, cols, w=.030, at=(0, 0), droop=.5, r0=.05, heads=None):
    V, F, C = [], [], []; tones = [lin(c) for c in cols]
    for k in range(n):
        a = rnd.uniform(0, 6.283); q = rnd.uniform(0, 1) ** .7; H = h * rnd.uniform(.6, 1.15) * (1 - .25 * q); o = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-.7 * o.y + .5, .7 * o.x + .5, 0)).normalized() * w; b = Vector((at[0], at[1], 0)) + o * r0 * q; i0 = len(V); c = rnd.choice(tones); S = 5
        for i in range(S + 1):
            t = i / S; p = b + o * spread * q * t ** 1.8 + UPV * H * (t - droop * q * t ** 3); k2 = w and (1 - t ** 2 * .9); V += [p - sd * k2, p + sd * k2]; C += [shade(c, .7 + 1.0 * t)] * 2
        F += [(i0 + 2 * i, i0 + 2 * i + 1, i0 + 2 * i + 3, i0 + 2 * i + 2) for i in range(S)]
        if heads and k % heads[1] == 0: rod(tuple(p - UPV * .10), tuple(p + UPV * .10), .026, mat(heads[0], .9), seg=6)
    return mesh(V, F, mat('#ffffff', .7, vcol=True), cols=C, smooth=False)


UPV = Vector((0, 0, 1))
GREEN = ['#5c8f2c', '#6fa135', '#86b342', '#4c7a26']; DRY = ['#b5a552', '#cdb968', '#9a8c44', '#8a8a3a']


def tuft1(): grass_tuft(60, .42, .30, GREEN)
def tuft2(): [grass_tuft(34, h, .24, GREEN, at=p) for h, p in ((.40, (0, .06)), (.30, (.20, -.12)), (.26, (-.22, -.08)))]
def dry1(): grass_tuft(64, .50, .34, DRY)
def dry2(): [grass_tuft(34, h, .24, DRY, at=p) for h, p in ((.42, (0, .08)), (.32, (.22, -.10)), (.30, (-.24, -.06)))]


def fern():
    V, F, C = [], [], []; tones = [lin(c) for c in ('#3f7a24', '#4f8f2c', '#639f34')]
    for k in range(11):
        a = k * 2.4; o = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-o.y, o.x, 0)); L = rnd.uniform(.38, .52); c = rnd.choice(tones)
        P = lambda t: o * L * t + UPV * (.42 * t - .40 * t * t + .03)
        for i in range(1, 10):
            t = i / 10; w = .15 * math.sin(math.pi * min(1, t * .9 + .1)) + .01
            for s in (-1, 1): i0 = len(V); V += [P(t), P(t + .07), P(t + .06) + sd * s * w - UPV * .02]; F.append((i0, i0 + 1, i0 + 2)); C += [shade(c, .55), shade(c, .8), shade(c, 1.25)]
    mesh(V, F, mat('#ffffff', .7, vcol=True), cols=C, smooth=False)


def flowers(cols, tall=.26):
    grass_tuft(46, .22, .34, GREEN, r0=.22)
    for k in range(15):
        a = k * 2.4; q = .34 * math.sqrt((k + .5) / 15); x, y, z = q * math.cos(a), q * math.sin(a), tall * rnd.uniform(.7, 1.15); rod((x, y, 0), (x, y, z), .008, mat('#4c7a26', .8), seg=4); c = mat(cols[k % len(cols)], .6)
        for j in range(5): b = j * 1.257; ball(.026, c, None, (x + .028 * math.cos(b), y + .028 * math.sin(b), z), (1, 1, .5), seg=6)
        ball(.018, mat('#c8781c', .7), None, (x, y, z + .014), seg=6)
def flowerA(): flowers(['#f6c62c', '#f09a1e'])          # marigold colours
def flowerB(): flowers(['#fff4e4', '#f3b9cf'])


def shrub():
    foliage([(0, .04, .26, .24, .8), (.22, -.08, .18, .18, .8), (-.22, -.06, .18, .18, .8)], ['#5a8a28', '#6c9c30', '#4a7a22'], L=.10, tint=.85, dens=1.3)


def brown(p, n):
    """Dull field stones, so nobody takes them for stone that can be mined."""
    c = paint_stone(p, n); return (c[0] * .50, c[1] * .42, c[2] * .33)


def rocks1():
    for s, at, c, t in (((.17, .14, .24), (-.06, .06), 10, .4), ((.12, .11, .15), (.18, -.04), 9, 1.7), ((.08, .08, .09), (-.04, -.18), 8, 2.6), ((.05, .05, .06), (.12, -.22), 7, 1)): rock([q * .8 for q in s], at, brown, c, t)
    grass_tuft(26, .24, .16, GREEN, at=(-.22, -.06))
def rocks2():
    for s, at, c, t in (((.26, .20, .30), (0, .02), 11, .9), ((.10, .09, .12), (.27, -.12), 8, .2), ((.07, .06, .07), (-.20, -.20), 8, .7)): rock([q * .8 for q in s], at, brown, c, t)
    grass_tuft(24, .26, .16, GREEN, at=(.10, -.22))


def log1():
    m = bark('#7a5a3c'); limb([(-.52, .16, .10), (-.1, .02, .11), (.46, -.16, .09)], .10, .075, m); limb([(.05, -.02, .12), (.16, .12, .26), (.20, .16, .34)], .035, .018, m, 3)
    ball(.085, mat('#c9a06a', .9), None, (.475, -.165, .09), (.25, 1, 1), (0, 0, -20)); ball(.05, mat('#8f6a40', .9), None, (.485, -.168, .09), (.3, 1, 1), (0, 0, -20))
    for x, y in ((-.3, .09), (-.18, .05), (.28, -.09)): ball(.05, mat('#6d8f38', 1), None, (x, y, .18), (1.5, 1, .4), seg=8)
    grass_tuft(26, .22, .16, GREEN, at=(-.20, -.10)); grass_tuft(20, .20, .14, GREEN, at=(.34, -.30))


def mound():
    """Termite hill, a common sight on the plains."""
    m = mat('#a5673c', 1, noise=.3, scale=9, bump=1.)
    for x, y, r, h in ((0, 0, .17, .72), (.13, .06, .12, .50), (-.13, .05, .12, .44), (.05, -.13, .12, .36), (-.10, -.12, .09, .22)):
        limb([(x, y, 0), (x * .8, y * .8, h * .5), (x * .6 + .02, y * .6, h)], r, .03, m, 5)
    grass_tuft(22, .22, .16, DRY, at=(.22, -.16)); grass_tuft(20, .2, .14, DRY, at=(-.26, -.10))


REED = ['#6f9438', '#86a848', '#5a7f2c', '#a3b55a']
def reeds1(): [grass_tuft(20, h, .22, REED, .020, p, .35, .09, ('#6e4522', 7)) for h, p in ((.92, (0, .1)), (.74, (.24, -.06)), (.66, (-.24, 0)))]
def reeds2(): [grass_tuft(17, h, .18, REED, .020, p, .35, .07, ('#6e4522', 8)) for h, p in ((.70, (.06, .04)), (.52, (-.16, -.08)))]


def lotus():
    pads = [(0, 0, .17), (.30, .10, .14), (-.26, .16, .15), (.12, -.28, .14), (-.24, -.20, .12), (.46, -.18, .10), (-.02, .34, .12)]
    for k, (x, y, r) in enumerate(pads):
        V = [(x, y, .012)]; a0 = k * 1.9; c = lin(('#4f8f3c', '#5fa046', '#3f7c34')[k % 3])
        for i in range(17): a = a0 + .3 + i * (5.7 / 16); V.append((x + r * math.cos(a), y + r * math.sin(a), .022))
        mesh(V, [(0, i, i + 1) for i in range(1, 17)], mat('#ffffff', .4, vcol=True), cols=[shade(c, .7)] + [shade(c, 1.1)] * 17, smooth=False)
    for x, y, s in ((.08, .10, 1), (-.22, -.02, .8), (.34, -.10, .7)):
        for ring, n, tilt, L in ((0, 8, 28, .105), (1, 6, 58, .10)):
            for j in range(n):
                a = 6.283 * j / n + ring * .4; e = R(tilt); q = L * s; ball(q * .5, mat('#f2a8c4' if ring else '#e88bb0', .5), None, (x + math.cos(a) * math.cos(e) * q * .55, y + math.sin(a) * math.cos(e) * q * .55, .05 + math.sin(e) * q * .55), (1, .5, .3), (0, -tilt, math.degrees(a)), seg=8)
        ball(.022 * s, mat('#f4cf4a', .6), None, (x, y, .10 * s + .02), seg=6)
def pads():
    for k in range(9):
        a = k * 2.4; q = .42 * math.sqrt((k + .3) / 9); x, y, r = q * math.cos(a), q * math.sin(a), rnd.uniform(.07, .13); c = lin(('#4f8f3c', '#5fa046', '#6f9c3c')[k % 3]); V = [(x, y, .012)]
        for i in range(15): b = a + .3 + i * (5.7 / 14); V.append((x + r * math.cos(b), y + r * math.sin(b), .02))
        mesh(V, [(0, i, i + 1) for i in range(1, 15)], mat('#ffffff', .4, vcol=True), cols=[shade(c, .7)] + [shade(c, 1.1)] * 15, smooth=False)


T = dict(group='decor', side=70, up=80, colours=32)
run({k: dict(T, fn=globals()[k]) for k in 'tuft1 tuft2 dry1 dry2 fern flowerA flowerB shrub rocks1 rocks2 log1 mound reeds1 reeds2 lotus pads'.split()})
