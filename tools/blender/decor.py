"""Small things that only dress the ground: tufts, ferns, flowers, stones, reeds, water lilies. See kit.py for how to run.
The game scatters them by itself (js/ground.js); the first letters of the name decide where they may stand."""
from kit import *
from scenery import foliage, rock, paint_stone, shade, limb, bark


UPV = Vector((0, 0, 1))
GREEN = ['#5f8238', '#6f9142', '#80a04e', '#527430']; DRY = ['#a3955a', '#b5a66a', '#8d8250', '#7f8248']


def grass_tuft(n, h, spread, cols, w=.016, at=(0, 0), droop=.5, r0=.07, heads=None, lean=(0, 0)):
    """Thin bending blades, darker at the foot. heads=(colour, every nth blade) adds bulrush heads."""
    V, F, C = [], [], []; tones = [lin(c) for c in cols]; lean = Vector((*lean, 0))
    for k in range(n):
        a = rnd.uniform(0, 6.283); q = rnd.uniform(0, 1) ** .6; top = heads and k % heads[1] == 0; q = q * .8 if top else q; H = h * (rnd.uniform(.85, 1.15) if top else rnd.uniform(.45, 1.12) * (1 - .30 * q)); o = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-.7 * o.y + .5, .7 * o.x + .5, 0)).normalized() * w * rnd.uniform(.8, 1.3); b = Vector((at[0], at[1], 0)) + o * r0 * q; i0 = len(V); c = rnd.choice(tones); S = 5; d = 0 if top else droop * rnd.uniform(.4, 1.5)
        for i in range(S + 1):
            t = i / S; p = b + (o * spread * q * (.6 if top else 1) + lean) * t ** 1.8 + UPV * H * (t - d * q * t ** 3); k2 = .9 if top else 1 - t ** 2 * .75; V += [p - sd * k2, p + sd * k2]; C += [shade(c, .62 + .72 * t)] * 2
        F += [(i0 + 2 * i, i0 + 2 * i + 1, i0 + 2 * i + 3, i0 + 2 * i + 2) for i in range(S)]
        if top: rod(tuple(b), tuple(p), .013, mat(cols[0], .8), seg=5); rod(tuple(p - UPV * .10), tuple(p + UPV * .05), .018, mat(heads[0], .9), seg=7); rod(tuple(p + UPV * .05), tuple(p + UPV * .11), .006, mat(heads[0], .9), seg=4)
    return mesh(V, F, mat('#ffffff', .8, vcol=True), cols=C, smooth=False)


def tufts(cols, *spots):
    for n, h, r, at in spots: grass_tuft(n, h, r, cols, at=at, r0=r * .4, lean=(rnd.uniform(-.05, .05), rnd.uniform(-.05, .05)))
def tuft1(): tufts(GREEN, (62, .34, .24, (0, .02)), (26, .20, .16, (.16, -.14)), (14, .14, .12, (-.22, .04)))
def tuft2(): tufts(GREEN, (40, .33, .20, (.02, .08)), (32, .25, .18, (.22, -.12)), (24, .20, .16, (-.22, -.08)), (12, .13, .12, (.02, -.26)))
def dry1(): tufts(DRY, (66, .40, .26, (0, .02)), (26, .22, .18, (.18, -.14)), (12, .14, .12, (-.24, .02)))
def dry2(): tufts(DRY, (42, .36, .20, (0, .08)), (34, .27, .18, (.22, -.10)), (24, .22, .16, (-.24, -.06)))


def fern():
    """Arching fronds with paired leaflets, clearly apart from each other."""
    V, F, C = [], [], []; tones = [lin(c) for c in ('#4a7430', '#58843a', '#699448', '#7a9a48')]
    for k in range(9):
        a = k * .7 + rnd.uniform(-.12, .12); o = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-o.y, o.x, 0)); L = rnd.uniform(.36, .46); c = rnd.choice(tones); up = rnd.uniform(.55, .85) if k % 3 else rnd.uniform(.95, 1.15); n = 8
        P = lambda t: o * L * t + UPV * (up * t - up * .92 * t * t + .02)
        for i in range(n):
            t = .14 + .86 * i / n; w = .080 * math.sin(math.pi * min(1, t * .85 + .12)) + .012; g = (.62 + .5 * t) * rnd.uniform(.88, 1.12)
            for s in (-1, 1): i0 = len(V); tip = P(min(1.1, t + .13)) + sd * s * w - UPV * .02; V += [P(t), P(t + .075), tip]; F.append((i0, i0 + 1, i0 + 2)); C += [shade(c, g * .6), shade(c, g * .9), shade(c, g * (1.25 if s > 0 else 1.05))]
        rod(tuple(P(0)), tuple(P(.5)), .006, mat('#5e6a30', .8), seg=4)
    mesh(V, F, mat('#ffffff', .75, vcol=True), cols=C, smooth=False)


def flowers(cols, eye, tall=.22):
    tufts(GREEN, (26, .16, .17, (0, .08)), (22, .15, .16, (.20, -.10)), (22, .15, .16, (-.20, -.10)), (14, .14, .14, (.16, .22)), (14, .13, .13, (0, -.26)))
    for k in range(17):
        a = k * 2.4 + rnd.uniform(-.3, .3); q = .34 * math.sqrt((k + .5) / 17) * rnd.uniform(.8, 1.15); x, y, z = q * math.cos(a), q * math.sin(a), tall * rnd.uniform(.55, 1.15); rod((x, y, 0), (x, y, z), .007, mat('#4f7032', .8), seg=4); c = mat(cols[k % len(cols)], .7); r = rnd.uniform(.017, .024)
        for j in range(5): b = j * 1.257 + k; ball(r, c, None, (x + r * 1.05 * math.cos(b), y + r * 1.05 * math.sin(b), z), (1, 1, .5), seg=6)
        ball(r * .7, mat(eye, .7), None, (x, y, z + .010), seg=6)
def flowerA(): flowers(['#dcae34', '#cf922c', '#d8b850'], '#8f5a1c')          # marigold colours, but duller than fruit
def flowerB(): flowers(['#e2dccb', '#d5d0bc', '#c9cbd8'], '#c0a040')


def shrub():
    m = bark('#7a6a50')
    for k in range(7): a = k * .9; limb([(0, 0, 0), (.10 * math.cos(a), .10 * math.sin(a), .16), (.22 * math.cos(a), .22 * math.sin(a), .30)], .016, .007, m, 3, 6)
    foliage([(0, .05, .28, .19, .8), (.20, -.07, .19, .15, .8), (-.20, -.06, .20, .15, .8), (.03, -.18, .14, .11, .8), (.16, .18, .20, .13, .8), (-.14, .20, .22, .12, .8)], ['#587c34', '#66883c', '#4b6e2e'], L=.066, wide=.62, tint=1.02, warm='#94a04c', cool='#33582a', under='#2c4419')


def brown(p, n):
    """Dull field stones, so nobody takes them for stone that can be mined."""
    c = paint_stone(p, n); return (c[0] * .46, c[1] * .40, c[2] * .33)


def rocks1():
    for s, at, c, t in (((.17, .14, .24), (-.06, .06), 10, .4), ((.12, .11, .15), (.18, -.04), 9, 1.7), ((.08, .08, .09), (-.04, -.18), 8, 2.6), ((.05, .05, .06), (.12, -.22), 7, 1)): rock([q * .8 for q in s], at, brown, c, t)
    tufts(GREEN, (28, .20, .16, (-.22, -.06)), (14, .13, .12, (.08, -.28)))
def rocks2():
    for s, at, c, t in (((.26, .20, .30), (0, .02), 11, .9), ((.10, .09, .12), (.27, -.12), 8, .2), ((.07, .06, .07), (-.20, -.20), 8, .7)): rock([q * .8 for q in s], at, brown, c, t)
    tufts(GREEN, (26, .20, .16, (.08, -.24)), (14, .15, .12, (-.26, .02)))


def log1():
    """A fallen, half rotten bough: grey, split and mossy, not cut timber."""
    m = bark('#75685a', .5); limb([(-.50, .18, .07), (-.2, .05, .085), (.1, -.03, .075), (.46, -.18, .06)], .080, .050, m); limb([(.05, -.02, .10), (.14, .12, .20), (.17, .17, .30), (.24, .22, .34)], .026, .008, m, 3, 7); limb([(-.24, .06, .10), (-.30, -.06, .18), (-.38, -.12, .20)], .024, .008, m, 3, 7)
    ball(.047, mat('#a08a64', 1, noise=.5, scale=30), None, (.462, -.181, .06), (.3, 1, 1), (0, 0, -22), seg=9)
    moss = mat('#66803a', 1, noise=.5, scale=30)
    for k in range(9): t = rnd.uniform(-.40, .25); ball(rnd.uniform(.018, .034), moss, None, (t + rnd.uniform(-.01, .01), .03 - .38 * t + rnd.uniform(-.03, .03), .135), (1.7, 1, .35), (0, 0, -20), seg=7)
    tufts(GREEN, (26, .17, .15, (-.20, -.12)), (18, .15, .13, (.32, -.30)), (14, .16, .12, (.10, .18)))


def mound():
    """Termite hill, a common sight on the plains: fused, furrowed earth spires."""
    m = mat('#83664e', 1, noise=.35, scale=11, bump=1., grain=(1.6, 1.6, .5))
    for x, y, r, h in ((0, .03, .15, .66), (.15, .05, .12, .44), (-.15, .03, .12, .48), (.07, -.13, .11, .34), (-.09, -.13, .10, .25), (.17, -.07, .09, .19), (-.20, -.03, .09, .16)):
        V, F = [], []; n, S = 18, 11; ph = rnd.uniform(0, 6)
        for i in range(S + 1):
            t = i / S; q = r * (.72 * (1 - t) ** 2.4 + .50 * (1 - t ** 3.5)); cx, cy = x * (1.15 - .15 * t), y * (1.15 - .15 * t)
            for k in range(n): a = 6.2832 * k / n; w = 1 + .16 * math.sin(a * 5 + ph + t * 2) + .10 * math.sin(a * 3 - ph + t * 9) + rnd.uniform(-.05, .05); V.append((cx + q * w * math.cos(a), cy + q * w * math.sin(a), h * t))
        F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(S) for k in range(n)]; mesh(V, F, m)
    tufts(DRY, (24, .18, .15, (.20, -.18)), (20, .16, .14, (-.26, -.10)), (12, .12, .12, (.0, -.28)))


REED = ['#6d8a42', '#7f9a50', '#5a7636', '#98a45e']
def reeds(*spots):
    for n, h, at in spots: grass_tuft(n, h, .20, REED, .018, at, .45, .10, ('#66482c', 14), (rnd.uniform(-.04, .04), rnd.uniform(-.04, .04)))
def reeds1(): reeds((38, .86, (0, .1)), (30, .70, (.24, -.06)), (26, .60, (-.24, 0)), (12, .36, (.06, -.20)))
def reeds2(): reeds((32, .66, (.06, .04)), (24, .48, (-.16, -.08)), (10, .30, (.20, -.14)))


LEAF = ('#547f42', '#628c48', '#46703a', '#738f48')
def pad(x, y, r, k, z=.014):
    """One floating leaf: a notched disc with pale veins and a rim that catches the light."""
    c = lin(LEAF[k % 4]); V, C, F = [(x, y, z)], [shade(c, .62)], []; a0 = k * 1.9 + .3; n = 22
    for ring, q in enumerate((.55, .92, 1.)):
        for i in range(n + 1):
            a = a0 + i * (5.75 / n); w = r * q * (1 + .03 * math.sin(a * 5 + k)); V.append((x + w * math.cos(a), y + w * math.sin(a), z + (0, .004, .016)[ring])); C.append(shade(c, (.98 if i % 4 else 1.22) if ring < 2 else 1.3))
    m = n + 1; F = [(0, i, i + 1) for i in range(1, m)] + [(1 + g * m + i, 1 + g * m + m + i, 1 + g * m + m + i + 1, 1 + g * m + i + 1) for g in (0, 1) for i in range(n)]
    mesh(V, F, mat('#ffffff', .45, vcol=True), cols=C, smooth=False)


def lotus():
    for k, (x, y, r) in enumerate([(0, .02, .15), (.29, .12, .13), (-.27, .15, .13), (.13, -.27, .12), (-.23, -.19, .11), (.42, -.14, .09), (.0, .35, .11), (.20, .33, .06), (-.44, -.03, .07)]): pad(x, y, r, k)
    for x, y, s in ((.09, .12, 1), (-.21, -.03, .8), (.34, -.08, .65)):       # white lotus, only the tips warm
        for n, tilt, L, c in ((9, 22, .095, '#d9d3c0'), (7, 50, .092, '#e8e0cc'), (4, 74, .075, '#e6cfa8')):
            for j in range(n):
                a = 6.283 * j / n + tilt; e = R(tilt); q = L * s; ball(q * .5, mat(c, .6), None, (x + math.cos(a) * math.cos(e) * q * .55, y + math.sin(a) * math.cos(e) * q * .55, .04 + math.sin(e) * q * .55), (1, .46, .24), (0, -tilt, math.degrees(a)), seg=8)
        ball(.018 * s, mat('#d8b24a', .6), None, (x, y, .09 * s + .02), seg=6)
def pads():
    for k in range(11): a = k * 2.4; q = .43 * math.sqrt((k + .3) / 11); pad(q * math.cos(a), q * math.sin(a), rnd.uniform(.055, .125), k)


T = dict(group='decor', side=70, up=80, colours=40)
if __name__ == '__main__': run({k: dict(T, fn=globals()[k]) for k in 'tuft1 tuft2 dry1 dry2 fern flowerA flowerB shrub rocks1 rocks2 log1 mound reeds1 reeds2 lotus pads'.split()})
