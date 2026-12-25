"""The people and beasts of the friezes, cut on the bench of carve.py, and the great march of the terrace wall.

    python3 tools/blender/frieze.py <outdir> look:<figure>[:k]     one figure enlarged, no Blender (draft)
    python3 tools/blender/frieze.py <outdir> march[:age]           the whole march, 1100 x 144 px, at 1x and 2x

Dress, turbans, weapons, trees and gates follow the gateways of Sanchi and the railing of Bharhut (2nd to 1st century BCE); no gods, no signs of worship.
"""
import sys
from carve import *

sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
def mix(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def add(a, b, k=1.): return (a[0] + b[0] * k, a[1] + b[1] * k)
def unit(a, b): d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d) or 1; return (d[0] / L, d[1] / L)
def ang(a, b): return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# ------------------------------------------------------------------ people: 100 units from the sole to the crown
def head(c, hat='turban', cloth=PALE, trim=COL, moustache=True, woman=False, small=False, beard=False):
    """Profile to the right, chin at 0, crown at 20."""
    z = c.z; F = c.poly([(-7.6, 5), (-3, 2.2, 1), (1.4, .1), (4.6, .2), (6, 1.8), (5.9, 3.1, 1), (7.4, 3.9), (6.6, 4.9, 1), (7.8, 5.9), (6.9, 7.2, 1), (10.6, 8), (10.2, 9.4), (8.3, 13), (8.2, 14.6), (7.4, 18), (0, 21), (-8, 18), (-9.6, 11)], PALE, 4.4, 5)
    if hat != 'crownless':          # hair behind the ear
        h = c.poly([(-10.4, 15), (-3.4, 15), (-3.8, 9), (-5.6, 3.4), (-10, 2), (-12.4, 7)] if not woman else [(-10, 17), (-3, 17), (-3, 9), (-5, 4), (-12, 4), (-16, 10), (-14, 16)], INK, 3, 3, clip=None, ink=0)
        for q in ((0, 1) if small else (0, 1, 2)): c.cut([(-5.2 - 2.3 * q, 14), (-6 - 2.5 * q, 8), (-7.2 - 2 * q, 3.4)], .6, h, SHADE, .4)
    if small: c.cut([(.2, 11), (3.6, 12.6), (7.8, 10.8)], .75, F); c.pit(4.7, 10.7, .62, F); c.cut([(1, 14.6), (4, 15.8), (8, 14.8)], .5, F, SHADE)
    else:
        c.on(c.shape(('poly', [(-.2, 10.6), (3, 13), (6.6, 12), (7.9, 10.6), (4, 8.9)])), INK, F, 0, 1, 0, -.3); c.on(c.shape(('poly', [(1.1, 10.7), (3.4, 12), (6, 11.4), (7, 10.6), (4, 9.6)])), PALE, F, .5, 1, 0, .2); c.pit(4.7, 10.8, .8, F); c.cut([(-.6, 13.6), (3.4, 15.6), (8, 14.2)], .75, F)
    c.cut([(3, 4.7), (6.9, 4.9)], .65, F)
    if moustache: c.cut([(7.6, 6.5), (4.4, 6), (1.2, 7.4)], 1. if small else 1.2, F, d=.3)
    elif not small: c.pit(8.4, 8, .4, F, SHADE)
    if beard: b = c.on(c.shape(('poly', [(-3.4, 6), (0, 4.6), (3, 3.2), (6.4, 2.8, 1), (6, -2), (2, -4.4, 1), (-2.6, -.6)])), INK, None, .6, 2, 0, .6)
    c.disc(-2.7, 9.4, 1.9, 3.1, PALE, 1.6, 1.2, ink=.6); c.disc(-2.9, 4, 2.5, 2.5, trim, 1.8, 1.4, ink=.7)
    if not small: c.pit(-2.9, 4, .45)
    if hat == 'turban':
        for a, w in (([(-6, 25.4), (0, 28), (5.6, 26)], 5.6), ([(-9.6, 21.8), (-1, 25), (8, 22.6)], 5.6), ([(-10.6, 18), (-1, 21), (9.2, 19)], 5.4), ([(-10, 14.4), (-1.6, 17), (8.8, 16.2)], 4.8)):
            b = c.limb(a, [w * .7, w, w, w * .7], cloth, 3.4, w * c.u * .5, ink=.8)
        k = c.disc(5.4, 27.6, 5, 5, trim, 3.4, ink=1.); c.cut([(2, 27), (4.4, 30.6), (8.2, 28.8), (6.6, 25.6), (4.6, 27)], .7, k)
    elif hat == 'wide':                     # wound low and broad, a loose end hanging behind
        c.limb([(-9, 17), (-14, 11), (-13, 2)], [4, 5, 6], cloth, 2.4)
        for a, w in (([(-8, 25), (0, 27.4), (7, 24.6)], 6), ([(-11.6, 20.4), (-1, 23.6), (9.6, 20.6)], 6), ([(-11, 15.6), (-1.6, 18.4), (9.4, 16.8)], 5.6)): c.limb(a, [w * .7, w, w, w * .7], cloth, 3.4, w * c.u * .5, ink=.8)
        c.disc(.8, 27.8, 3.6, 3, trim, 3, ink=.9)
    elif hat == 'jewel':                    # a prince: gold band, high front
        b = c.poly([(-9.4, 15), (-9.6, 21), (-4, 26), (1, 35), (6, 27), (9.4, 21), (9, 15.6), (0, 17.4)], trim, 3.6, 4, ink=.9); c.cut([(-8.6, 20.8), (0, 24.4), (8.4, 21)], .9, b); c.rib([(-8.6, 16.6), (0, 19.2), (8.6, 17)], 1.6, PALE, b); c.on(c.shape(('disc', 2, 27, 2.1, 3)), PALE, b, 1.2, 1, .6)
    elif hat == 'bun':                      # own hair wound up in a knot, a band round it
        c.poly([(-9.6, 13), (-9.8, 19), (-3, 23.6), (5, 21.6), (8.4, 16), (0, 17.4)], INK, 3.4, 4, ink=0); [c.cut([(-8 + 3.4 * i, 15 + i * .8), (-5.4 + 3 * i, 21.4)], .6, None, SHADE, .3) for i in range(4)]; c.disc(-1.4, 26, 5, 4.4, INK, 3.4); c.cut([(-4.4, 25), (-1.6, 28.4), (1.8, 26)], .6, None, SHADE, .3); c.limb([(-9.8, 15), (-1, 17.6), (8.6, 15.8)], [2.6], cloth, 2.2, ink=.8); c.disc(-1.4, 22, 3.4, 1.4, trim, 2, ink=.7)
    elif hat == 'cap':                      # quilted cap of a foot soldier, flap over the neck
        c.poly([(-8, 16, 1), (-4.6, 5), (-9, 2, 1), (-13.4, 4), (-12, 14)], cloth, 2.4, 2.4); b = c.poly([(-10.4, 14.6, 1), (-10, 21), (-3, 26.6), (5, 24), (9, 16, 1), (0, 17.6)], cloth, 4, 5); [c.cut([(x * 1.3, 17), (x, 25)], .7, b) for x in (-5, -1, 3)]; c.rib([(-10.4, 15.6), (0, 18.6), (9, 16.8)], 1.7, trim, b, 1.2, .5); c.limb([(-1.6, 26), (-1.6, 30)], [2.4, 1.4], trim, 2, ink=.7)
    elif hat == 'hair':
        c.disc(-11, 13, 6.4, 6.4, INK, 3.4); c.cut([(-15, 11), (-11, 16), (-7, 13)], .6, None, SHADE, .3)
        c.poly([(-9, 13), (-9.4, 19), (-2, 23.4), (6, 20.6), (8.2, 16), (2, 18.4), (-4, 16)], INK, 3, 3, ink=0); c.dots([(-8.4, 20), (-1, 22.6), (7, 18.6)], 1.15, 2.2, PALE, None, .5); c.flower(-11, 13, 4.4, 6, PALE, trim)


def foot(c, a, rot=0, col=PALE):
    with c.at(*a, rot):
        F = c.poly([(-2.8, 4), (-4.4, -1), (-3.4, -4.6, 1), (11.4, -4.6, 1), (12.4, -2.8), (7, -.6), (2.8, 4)], col, 3, 3, soft=(0, 4, 4.6))
        c.cut([(9.4, -2.4), (10.8, -4.2)], .55, F, INK, 1, False); c.cut([(-4, 1), (0, -.2), (3.8, 1.2)], .6, F); c.rib([(-4, 3), (0, 1.8), (4, 3.2)], 1.3, COL, None, 1, .4)


def leg(c, hip, knee, ank, rot=0, bare=PALE):
    n = unit(knee, ank); back = (-n[1] * -1, n[0] * -1); calf = add(mix(knee, ank, .36), back, 1.5)
    L = c.limb([hip, mix(hip, knee, .5), knee, calf, mix(knee, ank, .75), ank], [14, 13, 9.6, 10, 7, 5.6], bare, 4); foot(c, ank, rot); c.cut([add(knee, (-1, -2.6)), add(knee, (3, -3.4))], .6, L, SHADE); return L


def drape(c, hip, knee, over=9, w=(17, 17), col=COL, trim=PALE, folds=3, front=1):
    """The cloth about one thigh: folds that fall from the belt, a hem with a border."""
    u = unit(hip, knee); n = (-u[1], u[0]); e = add(knee, u, over); P = lambda p, v: add(p, n, v); a, b = w[0] / 2, w[1] / 2; bend = (e[0] * .5 + knee[0] * .5, e[1])
    S = c.poly([P(hip, a) + (1,), P(mix(hip, knee, .5), a * 1.06), P(e, b) + (1,), P(add(e, u, 1.6), 0), P(e, -b) + (1,), P(mix(hip, knee, .5), -a * 1.06), P(hip, -a) + (1,)], col, 4, 6)
    for i in range(folds): t = (i + .7) / (folds + .4) * 2 - 1; c.cut([P(hip, a * front * .9), P(mix(hip, e, .45), a * t * .8), P(add(e, u, -3.4), b * t)], .75, S)
    for q, h in ((1.0, 1.5),): c.rib([P(add(e, u, -q - .4), b), P(add(e, u, 1.6 - q - .4), 0), P(add(e, u, -q - .4), -b)], h, trim, S, 1, .6)
    return S


def fall(c, x, y0, y1, w=8, col=PALE, trim=COL, sway=0.):
    """Pleats hanging in front between the legs, their edge in steps."""
    n = 4; P = [(x - w * .32, y0, 1), (x + w * .32, y0, 1)]; h = y0 - y1
    for i in range(n): v = 1 - 2 * i / n; P += [(x + sway + w * .62 * v, y1 + (i % 2) * h * .06, 1), (x + sway + w * .62 * (v - 1.6 / n), y1 + h * .05 * (i % 2 == 0), 1)]
    S = c.poly(P, col, 2.4, 2.4); [c.cut([(x + w * .3 * v, y0 - 1), (x + sway * .5 + w * .5 * v, (y0 + y1) / 2), (x + sway + w * .6 * v, y1)], .7, S, INK, 1, False) for v in (-.45, 0, .45)]
    return S


def hand(c, p, a, kind='fist', col=PALE):
    with c.at(*p, a):
        if kind == 'fist':
            F = c.poly([(-3, -3), (-3, 3), (1, 4), (4.4, 3.2), (4.8, -2.6), (1, -4)], col, 3, 2.4, ink=.8); [c.cut([(1.2, v), (4.8, v)], .55, F, INK, .8, False) for v in (-1.4, .9)]; c.limb([(-1.6, -2.8), (2.4, -3.8)], [2.4, 1.8], col, 2.4, ink=.6)
        else:
            F = c.poly([(-3, -2.8), (-3, 2.8), (2, 3.8), (9.6, 2.6), (10, .4), (9, -2), (2, -3.4)], col, 2.6, 2.2, ink=.8); [c.cut([(3.4, v), (9.6, v)], .5, F, INK, .8, False) for v in (-.6, 1.2)]; c.limb([(0, -2.6), (4.6, -5)], [2.4, 1.6], col, 2.2, ink=.6)


def arm(c, sh, el, ha, kind='fist', bangle=COL, turn=None, col=PALE):
    A = c.limb([sh, mix(sh, el, .5), el], [8.4, 8.2, 6.4], col, 4, soft=(*sh, 6.4)); B = c.limb([el, mix(el, ha, .35), ha], [6.4, 6.8, 4.6], col, 4, soft=(*el, 4.6)); n = unit(sh, el); q = (-n[1], n[0]); m = mix(sh, el, .42)
    c.rib([add(m, q, 5), add(m, q, -5)], 1.7, bangle, A, 1, .55); n = unit(el, ha); q = (-n[1], n[0])
    for t in (.74, .9): m = mix(el, ha, t); c.rib([add(m, q, 4), add(m, q, -4)], 1.1, bangle, B, 1, .4)
    hand(c, add(ha, n, 2), ang(el, ha) if turn is None else turn, kind, PALE)


def man(c, hip=(0, 52), neck=(0, 80), far=((21, 66), (24, 52)), near=((-20, 64), (-14, 50)), fl=((-6, 28), (-14, 6), 0), nl=((8, 29), (8, 6), 0), hat='turban', cloth=COL, trim=PALE, turban=PALE, kn=COL, tilt=0, nod=0,
        ffront=False, hands=('fist', 'fist'), turns=(None, None), scarf=None, woman=False, moustache=True, small=False, mid=None, seat=False, looks=1, bare=PALE, beard=False, coat=None):
    """A man (or a woman) in the dress of the gateways: chest towards us, head in profile, cloth to the knees, heavy ornaments. mid: what is drawn between the chest and the arms."""
    ac = coat or PALE; body_, bare = coat or bare, bare
    P = lambda u, t, *r: add(mix(hip, neck, t), (u, 0)) + r; sf, sn = P(12.6, .84), P(-12.6, .84)
    if not ffront: arm(c, sf, *far, hands[0], PALE if coat else kn, turns[0], col=ac)
    if seat is False:
        leg(c, add(hip, (-4, -2)), fl[0], fl[1], fl[2], bare); drape(c, add(hip, (-4, 1)), fl[0], 7, (16, 17), cloth, trim, 3, 1); leg(c, add(hip, (4, -2)), nl[0], nl[1], nl[2], bare); drape(c, add(hip, (4, 1)), nl[0], 7, (17, 18), cloth, trim, 3, -1); fall(c, hip[0] + 1, hip[1] - 1, 19, 9, trim, cloth, 2.4)
    B = c.poly([P(-5, 1.02), P(-12.6, .95), P(-15.4, .80), P(-12.4, .5), P(-8.8, .2), P(-10.6, -.1), P(10.6, -.1), P(8.8, .2), P(12.4, .5), P(15.4, .80), P(12.6, .95), P(5, 1.02)], body_, 6, 8)
    c.limb([P(0, .9), P(1.4 * looks, 1.18)], [9, 8], bare, 3.4, soft=None if coat else (*P(0, .94), 8)); c.cut([P(-4.4, 1.0), P(-1, .92)], .55, B, SHADE); c.cut([P(4.6, 1.0), P(1.4, .92)], .55, B, SHADE)
    if woman: [c.disc(*P(u, .62), 5.6, 5.2, bare, 3, ink=.6) for u in (-5.6, 5.6)]; b = c.lay(c.shape(('line', [P(-13, .56), P(-5.6, .62), P(0, .58), P(5.6, .62), P(13, .56)], [8.4, 10, 8.4, 10, 8.4])), cloth, 2.4, 3, clip=B, ink=.8); c.rib([P(-13, .44), P(-5.6, .46), P(0, .44), P(5.6, .46), P(13, .44)], 1.1, trim, b, 1, .4)
    else: c.cut([P(-10.4, .62), P(-5.4, .54), P(0, .60), P(5.4, .54), P(10.4, .62)], .7, B, SHADE); c.cut([P(0, .56), P(.3, .3)], .6, B, SHADE)
    if coat: c.rib([P(-.6, .98), P(0, .5), P(.4, 0)], 1.3, trim if trim != coat else PALE, B, 1, .4); [c.on(c.shape(('disc', *P(3.2, t), .8)), PALE, B, 1, .8) for t in (.62, .42, .22)]
    else: c.pit(*P(.4, .13), .7, B)
    if scarf is not None: S = c.lay(c.shape(('line', [P(-12, .98), P(-3, .55), P(9.6, .1)], [6.6, 6, 5.4])), scarf, 1.8, 2, clip=B, ink=.8); [c.cut([P(-12 + q, .98 + q * .01), P(-3 + q, .55 + q * .01), P(9.6 + q, .1)], .6, S) for q in (-1.4, 1.6)]
    if not small: c.on(c.shape(('line', [P(-7.4, .99), P(-3.6, .80), P(0, .75), P(3.6, .80), P(7.4, .99)], [3.4])), kn, B, 1.4, 1.4, .7)
    c.dots([P(-6.4, 1.0), P(-3, .87), P(0, .84), P(3, .87), P(6.4, 1.0)], .95 if not small else 1., 2.1, PALE if not small else kn, B, .5)
    W = c.limb([P(-10.8, -.02), P(0, -.10), P(10.8, -.02)], [6, 6.4, 6], trim, 2.8); c.cut([P(-10, -.03), P(0, -.12), P(10, -.03)], .6, W)
    if seat is False:          # the sash is knotted at the side, its two ends hang flat with a fringe
        for q, L_ in ((4.4, .74), (0, .92)):
            x = -11 - q * .4; k = c.poly([P(x + 1, -.06), P(x + 3.6, -.16), P(x + 4.6 - q * .5, -L_, 1), P(x - 3.4 - q * .7, -L_ + .03, 1), P(x - 1.6, -.16)], trim, 2, 1.6); c.cut([P(x + 1, -.2), P(x + .8 - q * .6, -L_ + .16)], .6, k, INK, 1, False); c.rib([P(x + 4.4 - q * .5, -L_ + .13), P(x - 3.2 - q * .7, -L_ + .16)], 1.2, cloth, k, 1, .4)
        c.disc(*P(-10, -.06), 3.6, 3, trim, 3)
    if mid: mid(c)
    with c.at(*add(neck, (1.2, 4.2)), tilt): head(c, hat, turban, kn, moustache and not woman, woman, small, beard)
    if ffront: arm(c, sf, *far, hands[0], PALE if coat else kn, turns[0], col=ac)
    arm(c, sn, *near, hands[1], PALE if coat else kn, turns[1], col=ac)


def drummer(c, seed=0):
    """A barrel drum on a strap, one stick up, one down."""
    def drum(c):
        c.limb([(-11, 78), (-2, 64), (14, 52)], [4, 4, 4], COL, 1.8)
        with c.at(4, 46, 6):
            D = c.poly([(-22, 9.4, 1), (-10, 12.6), (0, 13.6), (10, 12.6), (22, 9.4, 1), (22, -9.4, 1), (10, -12.6), (0, -13.6), (-10, -12.6), (-22, -9.4, 1)], COL, 7, 11)
            n = 4; v = lambda j: -10.4 + 20.8 * j / n; bow = lambda y, x: y * (1 + .26 * (1 - (x / 18) ** 2))
            for i in range(n):          # the lacing: cords crossing between the two skins
                for p, q in ((i, i + 1), (i + 1, i)): y0, y1 = v(p), v(q); c.rib([(-17.6, y0), (0, bow((y0 + y1) / 2, 0)), (17.6, y1)], 1.15, PALE, D, 1, .4)
            for x in (-19.4, 19.4): c.lay(c.shape(('line', [(x, -10.4), (x * 1.04, 0), (x, 10.4)], [4.4])), PALE, 2.6, 1.6)
            c.disc(22.6, 0, 3.4, 9.6, PALE, 2.4); c.disc(22.8, 0, 1.7, 5, COL, 1.4, ink=.6)
    s = seed % 2
    man(c, far=((23, 62), (15, 68)), near=((-23, 62), (-11, 70) if not s else (-13, 60)), fl=((-7, 28), (-17, 7), -8), nl=((9, 29), (11, 5), 0), mid=drum, ffront=True, turns=(150, 30), kn=COL, scarf=None, cloth=(COL, PALE)[s], trim=(PALE, COL)[s])
    c.limb([(-10, 71.6), (4, 66), (14, 58)] if not s else [(-16, 61), (0, 63), (12, 57)], [2.6, 2.2, 2.2], PALE, 2.4); c.disc(*((15, 57.4) if not s else (13, 56.6)), 2.7, 2.7, PALE, 2.4)
    hand(c, (-9, 71.6) if not s else (-14.6, 60.6), -20)


# ------------------------------------------------------------------ the elephant: 100 units long without its trunk
def nails(c, x0, x1, n, y=2.6):
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; c.disc(x, y - .7 + .5 * sin(pi * (i + .5) / n), (x1 - x0) / n * .43, 1.9, PALE, 1.8, 1.4, ink=.6)


def pillar_leg(c, pts, x0, x1, n, near=True, body=BODY, go=0., lift=0.):
    """go: how far the foot is set ahead, lift: how far off the ground."""
    top = 46.; f = lambda x, y: (x + go * (1 - y / top) + (1.6 if go > 0 else -1) * abs(go) * .25 * sin(pi * min(1, max(0, y / top))), y + lift * (1 - y / top)) if y < top else (x, y)
    L = c.poly([(*f(*p[:2]), *p[2:]) for p in pts], body, 5 if near else 3.4, 7)
    with c.at(go, lift):
        nails(c, x0, x1, n); yb = 8.6; m = (x0 + x1) / 2 - go * .12; w = (x1 - x0) * .62
        for y, h in ((yb, 1.5), (yb + 5.6, 1.5)): c.rib([(m - w, y + .7), (m, y - .6), (m + w, y + .7)], h, PALE, L, 1, .5)
        if near: [c.on(c.shape(('disc', m - w * .62 + i * w * .42, yb + 2.7, 1.05)), COL, L, .8, 1, 0) for i in range(4)]
    return L


def elephant(c, trunk='down', riders=None, step=0, cloth=COL, small=False, canopy=False, bell=True):
    """In full dress: painted ears and brow, bands on the legs, a fringed cloth with a lotus, a garland of bells; mahout with his hook on the neck."""
    P = PALE; body = BODY; w = c.at
    # the far legs, a pace ahead or behind; the tail
    pillar_leg(c, [(28, 40), (40, 40), (37, 22), (37, 12), (39, 0, 1), (26.5, 0, 1), (27, 10), (26, 22)], 27, 39, 4, False, go=(4, 1)[step]); pillar_leg(c, [(66, 42), (80, 44), (80, 24), (82.5, 12), (85, 0, 1), (72.6, 0, 1), (71.6, 12), (67, 24)], 73, 85, 4, False, go=(3, -14)[step], lift=(3, 0)[step])
    c.limb([(11, 62), (4.4, 54), (3.4, 42), (5, 30)], [4.4, 3.2, 2.8, 2.4], body, 3); t = c.poly([(3.6, 32), (6.8, 32), (9.4, 24), (5, 15, 1), (1.6, 23)], body, 2, 2); [c.cut([(5.2, 31), (5.2 + q, 23), (5.4 + q * .4, 17)], .6, t) for q in (-1.4, 1.4)]
    c.z = 2; B = c.poly([(9, 50), (8.6, 60), (13, 70), (23, 77), (36, 80), (50, 78.6), (62, 77), (74, 77), (82, 66), (81, 48), (72, 36), (58, 30.6), (44, 28.6), (30, 31), (16, 38)], body, 9, 15)
    c.z = 6; hind = pillar_leg(c, [(8.6, 56), (9.6, 42), (13.4, 30), (12.6, 18), (11, 8), (9.6, 0, 1), (25.4, 0, 1), (24.4, 9), (25.4, 20), (30, 31), (35, 40), (33, 52), (20, 60)], 10.4, 25, 5, go=(-3, -4)[step]); fore = pillar_leg(c, [(58, 54), (57.4, 38), (59.4, 24), (58, 10), (56.4, 0, 1), (72.4, 0, 1), (71.4, 10), (72.4, 24), (76, 38), (77, 54), (68, 62)], 57, 72, 5, go=(-3, 15)[step], lift=(0, 5)[step])
    for L, q in ((hind, [(13.6, 21), (18, 19.6), (24, 21)]), (fore, [(60, 25), (65, 23.4), (71, 25)])): c.cut(q, .7, L, SHADE)
    for x, y in ((19, 26), (23, 36), (65.4, 30), (65.6, 40)): c.flower(x, y, 3.2, 6, P, COL, None, 0, h=.6)
    # the cloth
    c.z = 9; top = [(24, 77.6), (36, 81.4), (48, 80.6), (57, 79)]; C = c.poly([(23.6, 77, 1), (36, 81.6), (48, 80.8), (58, 78.4, 1), (59.4, 58), (58.4, 38, 1), (48, 34.6), (36, 34.4), (24, 38, 1), (22, 58)], cloth, 3, 4, ink=1.2)
    edge = lambda d, up: [(23.8 + d, up), (22.4 + d, 58), (24.2 + d, 38 + d * 1.0), (36, 34.4 + d * 1.0), (48, 34.6 + d * 1.0), (58.2 - d, 38 + d * 1.0), (59.2 - d, 58), (57.8 - d, up)]
    c.rib(edge(1., 77.6), 1.7, P, C, 1.2, .5); c.dots(edge(3.9, 77), .95, 2.7, P, C, 0); c.rib(edge(6.6, 77), 1.2, P, C, 1, .5)
    if not small:
        x, y = 40.8, 57; c.on(c.shape(('disc', x, y, 10.2)), P, C, 1.4, 1.2, .8); c.on(c.shape(('disc', x, y, 8.8)), cloth, C, .4, 1, 0, -.6); c.flower(x, y, 8.6, 8, P, cloth, C, .7, inner=.3); c.on(c.shape(('disc', x, y, 1.3)), P, C, 1, 1)
        for a, b in ((30.6, 45), (51, 45), (30.6, 69), (51, 69)): c.flower(a, b, 3.1, 4, P, None, C, 0, rot=45)
    else: c.flower(40.8, 58, 9, 6, P, cloth, C, .7)
    for i in range(9 if not small else 6):          # tassels
        n = 9 if not small else 6; t = (i + .5) / n; x = 24.8 + 33 * t; y = 38 - 3.8 * sin(pi * t) ** .7; c.limb([(x, y), (x, y - 4.6)], [1.3, 2.7], P, 1.8, 1, ink=.7)
    c.z = 8; c.limb([(23.6, 62), (17, 58.6), (10, 60)], [2.4], P, 1.8); c.dots([(22, 61), (17, 58.6), (11, 59.6)], .8, 2.2, COL, None, 0)      # crupper
    c.z = 9; g = [(59.4, 60), (66, 47), (78, 44)]; c.limb(g, [2.6], P, 1.8)
    if bell:
        for x, y in ((63, 50.4), (68.6, 45), (75, 43)): c.poly([(x - 1.4, y, 1), (x + 1.4, y, 1), (x + 3, y - 5.4, 1), (x - 3, y - 5.4, 1)], P, 2.4, 1.6, ink=.8); c.pit(x, y - 5.4, .7)
    if riders:
        for f in riders: f(c)
    # head and trunk of one piece
    c.z = 11; T = {'down': ([(92, 66), (99.5, 56), (102, 42), (100, 28), (98, 16), (101, 7.4), (108, 7)], [22, 17, 13.6, 11, 9, 7.2, 5]), 'up': ([(92, 66), (101, 58), (110, 57), (116.6, 64), (117.6, 76), (112, 85), (104.4, 84)], [22, 15.4, 12.2, 10.6, 9, 7, 5]), 'curl': ([(92, 66), (99.4, 56), (101.6, 41), (99, 26), (91.6, 17.4), (84, 20), (85, 27)], [22, 15.6, 12.4, 10.4, 8.8, 7, 5])}[trunk]
    H = c.lay(c.shape(('poly', [(70, 62), (70, 74), (74, 83), (80, 88.4), (85.4, 86.6), (90, 87.6), (95.4, 83), (98.4, 75), (100, 64), (95, 52), (87, 45.6), (79, 47), (73, 53)]), ('line', *T)), body, 9, 9, ink=1.3)
    q = along(T[0], n=30); W = np.interp(np.linspace(0, 1, 30), np.linspace(0, 1, len(T[1])), T[1])
    for i in range(8, 27, 2): x, y, a = q[i]; r = W[i] * .46; m = 1.3; c.cut([(x - sin(a) * r, y + cos(a) * r), (x + cos(a) * m, y + sin(a) * m), (x + sin(a) * r, y - cos(a) * r)], .75, H)
    c.cut([(84, 46.6), (90, 51), (94, 50)], 1., H)          # mouth
    c.z = 15; t = [(92.6, 55), (100, 49.6), (108, 50.4), (114, 56.4)] if trunk != 'up' else [(92.6, 54), (99, 47.4), (107, 46.4), (114, 50)]; k = c.limb(t, [5.8, 5.4, 4.2, 1.8], P, 3.4, ink=1.1); [c.cut([(x, y - 3.4), (x + .8, y + 3.4)], .9, k, COL, .3, False) for x, y in ((98.4, 50.4 if trunk != 'up' else 47.8), (101.4, 49.6 if trunk != 'up' else 46.8))]
    c.z = 12; e = c.on(c.shape(('poly', [(84.8, 67), (88.4, 70.4), (93.4, 68.6), (94.6, 66.6), (89, 64.4)])), INK, H, 0, 1, 0, -.2); c.on(c.shape(('poly', [(86.4, 67.2), (89, 69), (92.4, 67.8), (93, 66.8), (89, 65.6)])), P, H, .5, 1, 0, .3); c.pit(90, 67.3, .85, H); c.cut([(83.4, 70.6), (88.6, 73.4), (95, 71.2)], .8, H); c.cut([(84, 63.6), (88.6, 61.6), (93, 63)], .6, H, SHADE)
    # the brow: a net of pearls and a pointed plate
    F = c.on(c.shape(('poly', [(80, 88.6, 1), (90, 88, 1), (97.4, 80, 1), (99, 72, 1), (91, 76.4), (84, 80, 1)])), COL, H, .8, 1, .7); c.rib([(80.4, 87.6), (84.4, 80.2), (91, 76.8), (98.6, 73)], 1.4, P, H, 1.2, .5); c.flower(91, 82.2, 3.6, 6, P, None, F, 0); c.dots([(83.6, 85), (86.6, 84.6)], .8, 2.4, P, F)
    # the ear, broad above and pointed below, painted
    c.z = 16; E = c.poly([(77.4, 81), (71, 86.6), (62, 85), (55.6, 77.6), (54.6, 66), (59, 57), (62.6, 48), (69, 40.6), (73.6, 43.6), (75.4, 53), (80, 61), (81.4, 73)], body, 4.4, 4, ink=1.4)
    inn = [(75.4, 76.6), (70, 81), (63.4, 79.6), (59.4, 74), (59, 66), (62.8, 58.6), (66, 50.6), (69.8, 46.6), (71.4, 54), (75.6, 62.6)]; I = c.on(c.shape(('poly', inn)), COL, E, .4, 1, .7, -.5); c.flower(67, 70.4, 6.4, 8, P, COL, I, .5); c.flower(68, 56, 3.2, 5, P, None, I, 0)
    c.dots([(74.6, 83.2), (69.4, 84.4), (62.4, 82.6), (57.4, 76.4), (56.6, 66.4), (60.8, 58), (64.2, 49.4), (69.2, 43.2)], .85, 2.7, P, E, 0)


def sitting(c, x, y, k, **kw):
    """A rider: thigh along the beast's back, shin down its side."""
    with c.at(x, y, 0, k):
        z = c.z; bare = PALE; cl = kw.pop('cloth', COL); tr = kw.pop('trim', PALE); extra = kw.pop('extra', None); hang = kw.pop('hang', True)
        if hang: leg(c, (12, 50), (17, 38), (13, 17), 0); drape(c, (-2, 51), (17, 41), 2, (17, 15), cl, tr, 3, 1)
        else: c.poly([(-13, 56), (0, 58), (12, 56), (19, 48), (17, 42, 1), (-14, 42, 1)], cl, 4, 5); [c.cut([(-8 + 7 * i, 56), (-6 + 8 * i, 43)], .7, None) for i in range(3)]
        man(c, hip=(0, 53), neck=(kw.pop('lean', 0), 80), seat=True, small=k * 1. < .75, cloth=cl, trim=tr, **kw)
        if extra: extra(c)
        c.z = z


def mahout(c, x=74, y=46, k=.60):
    """Sits astride the neck, feet behind the ears, in his hand the hook."""
    def hook(c): c.limb([(16, 60), (38, 86)], [3], COL, 2.4); c.limb([(37, 85), (42, 90), (47, 87), (45.6, 82)], [3.4, 3, 2.6, 1.6], PALE, 2.6); hand(c, (24, 69), 50)
    sitting(c, x, y, k, far=((22, 66), (30, 58)), near=((-16, 62), (18, 66)), hat='wide', turban=PALE, cloth=PALE, trim=COL, extra=hook, hang=False, lean=2)


def king(c, x=48, y=43, k=.66):
    sitting(c, x, y, k, far=((23, 65), (21, 56)), near=((-22, 64), (-4, 60)), hat='jewel', cloth=COL, trim=PALE, scarf=COL, turns=(100, 20))


def parasol(c, x, y0, y1, r):
    """Royal parasol: ribs, scalloped edge with bells."""
    c.limb([(x, y0), (x, y1)], [2.2], PALE, 2.4); D = c.poly([(x - r, y1 - 1, 1), (x - r * .86, y1 + r * .30), (x - r * .4, y1 + r * .52), (x, y1 + r * .58), (x + r * .4, y1 + r * .52), (x + r * .86, y1 + r * .30), (x + r, y1 - 1, 1), (x, y1 + 1.6)], COL, 5, 7)
    for t in (-.62, -.22, .22, .62): c.rib([(x + t * r * .3, y1 + r * .56), (x + t * r * .85, y1 + r * .3), (x + t * r * 1.04, y1)], 1.1, PALE, D, 1, .4)
    c.rib([(x - r, y1 + .6), (x, y1 + 3), (x + r, y1 + .6)], 1.7, PALE, D, 1.2, .6); [c.disc(x + t * r, y1 - 2 + 2.4 * (1 - t * t), 1.7, 2.1, PALE, 2, ink=.7) for t in np.linspace(-.96, .96, 9)]; c.disc(x, y1 + r * .58 + 2, 2.4, 3, PALE, 3)


def royal(c):
    parasol(c, 29, 62, 124, 21)
    def boy(c): sitting(c, 28, 44, .54, far=((20, 66), (22, 76)), near=((-18, 66), (2, 72)), hat='turban', cloth=PALE, trim=COL, hang=False, turns=(90, 90))
    elephant(c, 'down', [boy, lambda c: king(c, 49), mahout])


# ------------------------------------------------------------------ horses: 100 units from the tail to the chest
def hoof(c, p, rot=0): 
    with c.at(*p, rot): c.poly([(-3.1, 1.6, 1), (3.3, 1.6, 1), (5.6, -4.6, 1), (-4, -4.6, 1)], SHADE, 2.4, 2, ink=.7); c.rib([(-3, 2), (3, 2)], 1.3, COL, None, 1, .3)


def shank(c, pts, w, col, rot=0, near=True): L = c.limb(pts, w, col, 4, soft=(*pts[0], w[0] * .62) if near else None); hoof(c, (pts[-1][0], pts[-1][1]), rot); return L


def horse(c, col=PALE, cloth=COL, trim=PALE, gait=0, saddle=True, rider=None, plume=True, reins=None):
    """Arched neck, plaited mane, headgear and breast band with bosses, a fringed cloth; no stirrups, which came later. gait 0: a proud trot, 1: standing on three legs, one pawing, 2: canter."""
    G = [dict(fh=([(24, 52), (34, 40), (28, 26), (35, 9)], 8), ff=([(70, 50), (69, 29), (66, 17), (64, 6)], 0), nh=([(20, 54), (25, 42), (13, 27), (11, 6)], 0), nf=([(74, 53), (90, 45), (88, 32), (82, 24)], -40)),
         dict(fh=([(26, 52), (33, 40), (27, 26), (29, 6)], 0), ff=([(70, 50), (88, 45), (92, 32), (85, 24)], -40), nh=([(20, 54), (24, 42), (14, 27), (16, 6)], 0), nf=([(74, 53), (74, 30), (73, 17), (74, 6)], 0)),
         dict(fh=([(24, 52), (36, 41), (33, 26), (42, 10)], 14), ff=([(70, 50), (86, 47), (93, 35), (89, 25)], -28), nh=([(20, 54), (28, 41), (18, 27), (24, 6)], 0), nf=([(74, 53), (92, 53), (99, 40), (94, 30)], -30))][gait]
    c.z = -2; shank(c, G['fh'][0], [15, 10.6, 7.8, 5.8], col, G['fh'][1], False); shank(c, G['ff'][0], [11, 8.6, 6.6, 5.6], col, G['ff'][1], False)
    c.z = 0; tail = [[(11, 63), (2, 62), (-4, 50), (-2, 34), (-6, 22)], [(11, 61), (4, 57), (1, 46), (4, 32), (1, 19)], [(11, 62), (3, 60), (-1, 48), (1, 33), (-2, 19)]]
    for q in tail: c.limb(q, [4.6, 5.6, 5.4, 4.6, 1.6], BODY if col != BODY else PALE, 2.6, ink=.8)
    c.z = 3; B = c.lay(c.shape(('poly', [(9.4, 58), (14, 65.6), (26, 67.4), (40, 63.6), (53, 63.6), (60, 67.4), (66.4, 79), (73.4, 89.6), (80.6, 95.4), (86.2, 93.6), (92, 84.6), (97.4, 76), (99.2, 71.4), (96.2, 67.8), (91.6, 69.4), (86, 75.4), (80, 78.6), (76.4, 71), (77.4, 61), (76.4, 50), (66, 43.6), (50, 41.6), (35, 43.4), (24, 47), (12, 47)])), col, 8, 11)
    c.z = 5; shank(c, G['nh'][0], [19, 13.4, 8.4, 6.2], col, G['nh'][1]); shank(c, G['nf'][0], [13.4, 9.2, 7, 5.8], col, G['nf'][1]); c.cut([(31, 44), (27, 50), (28, 58)], .7, B, SHADE); c.cut([(68, 62), (73, 56), (72, 48)], .7, B, SHADE)
    # head
    for p in ([(79.6, 93), (78.4, 101), (81, 104.6, 1), (83.6, 100), (83.8, 94)],): c.poly(p, col, 2.6, 2)
    c.on(c.shape(('poly', [(84.4, 88), (87, 89.6), (89.8, 87), (87, 86.2)])), INK, B, 0, 1, 0, -.2); c.pit(87.2, 87.9, .5, B, PALE, -.2); c.cut([(83.6, 90.6), (87.4, 91.6), (90.4, 88.4)], .6, B, SHADE); c.pit(96.6, 74, .75, B); c.cut([(94.4, 69.4), (97.6, 71.2)], .7, B); c.cut([(81.6, 79.4), (86, 79.6), (88.6, 83)], .6, B, SHADE)
    # mane in plaits
    for i, (x, y, t) in enumerate(along([(80, 95), (73, 88), (66.4, 78), (60.4, 69)], n=9)): t = math.degrees(t); c.limb([(x + 1, y + 1), (x + 1 + 5.4 * cos(rad(t + 74)), y + 1 + 5.4 * sin(rad(t + 74))), (x + 9 * cos(rad(t + 58)), y + 9 * sin(rad(t + 58)))], [4.4, 4.2, 2.2], BODY if col != BODY else PALE, 2.6, ink=.8)
    if plume: c.limb([(82, 98), (82.6, 106)], [2], PALE, 2); [c.limb([(82.6, 104), (82.6 + q * .5, 111), (82.6 + q, 113 - abs(q) * .3), (82.6 + q * 1.5, 110)], [2, 4.4, 4.8, 1.6], (COL, PALE)[q == -5], 2.4, ink=.8) for q in (-10, 5, -5)]
    for q in ([(97.6, 77.6), (93.4, 74.6), (90.4, 71)], [(93.4, 83.6), (87, 80.6), (82.6, 79)], [(83.6, 95), (84.6, 87), (92, 75.4)]): c.rib(q, 1.5, COL, B, 1, .5, .6)
    c.disc(92, 75.2, 1.6, 1.6, trim if col != PALE else COL, 1.6, ink=.6)
    c.rib([(62.6, 66), (69, 56), (80.6, 55.6)], 2.6, COL, B, 1.3, .7, .7); c.dots([(64.4, 63), (69.4, 56.6), (79.4, 55.6)], 1., 2.9, trim, B)
    if saddle:
        c.z = 8; x = [(33, 66.4, 1), (45, 64.6), (58, 67, 1), (59.4, 54), (58.6, 42, 1), (46, 38.8), (33.4, 42, 1), (32, 54)]; C = c.poly(x, cloth, 2.6, 3, ink=1.1); e = lambda d: [(33 + d, 66), (32 + d, 54), (33.8 + d, 42 + d), (46, 38.8 + d), (58.2 - d, 42 + d), (59 - d, 54), (57.6 - d, 66)]
        c.rib(e(1), 1.5, trim, C, 1.2, .5); c.rib(e(5), 1., trim, C, 1, .5); [c.limb([(33.6 + 24.6 * t, 41.6 - 2.8 * sin(pi * t)), (33.6 + 24.6 * t, 37 - 2.8 * sin(pi * t))], [1.2, 2.4], trim, 1.8, 1, ink=.7) for t in np.linspace(.02, .98, 7)]; c.flower(40, 49.6, 4.4, 6, trim, None, C, .5)
        c.rib([(31, 62), (22, 60), (12, 62)], 1.8, COL, B, 1.2, .6, .7)
    if rider: rider(c)
    if reins: c.limb([(91, 73.4), (82, 71) if reins[0] > 40 else (62, 72), reins], [1.7], COL, 1.8, ink=.7)


def horseman(c, kind='lance', col=PALE, gait=0, cloth=COL, trim=PALE):
    def r(c):
        k = .72; x, y = 45, 30
        def behind(c):
            if kind == 'lance': c.limb([(-34, 58), (58, 108)], [2.8], PALE, 2.6); c.poly([(56, 110.4, 1), (60, 105.4, 1), (74, 116.6, 1)], COL, 2.6, 2)
            if kind == 'banner': c.limb([(26, 40), (31, 150)], [2.8], PALE, 2.6)
        with c.at(x, y, 0, k): behind(c)
        if kind == 'banner':
            with c.at(x, y, 0, k): pennant(c, 31, 148)
        kw = dict(lance=dict(far=((22, 64), (31, 72)), near=((-21, 66), (-4, 73.6)), turns=(20, 30)), banner=dict(far=((24, 66), (28, 80)), near=((-22, 64), (4, 60)), turns=(80, 0)), sword=dict(far=((22, 64), (30, 62)), near=((-24, 84), (-14, 100)), turns=(0, 60)))[kind]
        sitting(c, x, y, k, hat='turban' if kind != 'lance' else 'wide', cloth=trim, trim=cloth, beard=kind == 'banner', scarf=COL if kind == 'lance' else None, **kw)
        if kind == 'sword':
            with c.at(x, y, 0, k): c.limb([(-17, 97), (-9, 104)], [2.6], COL, 2.4); c.poly([(-13, 104, 1), (-6, 99, 1), (12, 122), (17, 132, 1), (4, 124)], PALE, 2.6, 2); hand(c, (-14, 99), 45)
    horse(c, col, cloth, trim, gait, True, r, reins=(66, 73))


def pennant(c, x, y, w=36, h=20, cloth=COL, trim=PALE):
    """Swallow-tailed, streaming back, a border and three flowers."""
    P = [(x, y, 1), (x - w * .3, y - 2.4), (x - w * .65, y + 1), (x - w, y - 2, 1), (x - w * .8, y - h * .5, 1), (x - w * 1.02, y - h - 1, 1), (x - w * .65, y - h + 2), (x - w * .3, y - h - 1.4), (x, y - h, 1)]
    F = c.poly(P, cloth, 3, 3); c.rib([(x, y - 1.8), (x - w * .3, y - 4), (x - w * .65, y - .8), (x - w * .97, y - 3.6)], 1.3, trim, F, 1, .5); c.rib([(x, y - h + 1.8), (x - w * .3, y - h + .4), (x - w * .65, y - h + 3.8), (x - w * .97, y - h + 1)], 1.3, trim, F, 1, .5)
    [c.flower(x - w * t, y - h * .5 - (.6, -.4, .2)[i], 4.4, 6, trim, None, F, 0) for i, t in enumerate((.18, .44, .68))]


# ------------------------------------------------------------------ on foot
STEP = [dict(fl=((-7, 28), (-17, 7), -10), nl=((9, 29), (11, 5), 0)), dict(fl=((9, 29), (13, 6), 6), nl=((-3, 28), (-9, 5), 0)), dict(fl=((-4, 28), (-8, 5), 0), nl=((6, 28), (7, 5), 0))]


def shieldman(c, seed=0):
    """Long shield with a rounded head and a lotus, spear as tall again as his arm can reach: the guard of the gateways."""
    s = seed % 2; c.limb([(25, -2), (25, 122)], [2.7], BODY, 2.6); c.poly([(25, 136, 1), (29.4, 124), (26.6, 118, 1), (23.4, 118, 1), (20.6, 124)], PALE, 3, 2.4); c.disc(25, 117, 2.6, 1.8, COL, 2)
    man(c, far=((23, 63), (23.5, 80)), near=((-22, 63), (-8, 54)), hat=('turban', 'wide')[s], cloth=(COL, PALE)[s], trim=(PALE, COL)[s], turns=(90, 0), **STEP[seed % 3]); hand(c, (24, 81.6), 176)
    fc = (PALE, COL)[s]; c.z = 8; b = (COL, PALE)[s]
    S = c.poly([(-17, 18, 1), (-19, 40), (-18, 56), (-12, 66), (-1, 70.6), (10, 66), (16, 56), (17, 40), (15, 18, 1), (-1, 14)], b, 4, 6, ink=1.3); e = lambda d: [(-17 + d * .9, 18 + d), (-19 + d, 40), (-18 + d, 56), (-12 + d * .7, 66 - d * .7), (-1, 70.6 - d), (10 - d * .7, 66 - d * .7), (16 - d, 56), (17 - d, 40), (15 - d * .9, 18 + d)]
    q = lambda d: e(d) + [(-1, 14 + d), e(d)[0]]; c.rib(q(1.4), 1.7, fc, S, 1.2, .5); c.dots(q(4.4)[:-1], .95, 3., fc, S, 0, closed=True); c.rib(q(7), 1.1, fc, S, 1, .5)
    c.flower(-1, 43, 11, 10, fc, b, S, .7, inner=.32); c.on(c.shape(('disc', -1, 43, 1.7)), fc, S, 1, 1)
    c.poly([(-6, 26.4), (-1, 31.4, 1), (4, 26.4), (-1, 22.4, 1)], fc, 1.4, 1.2, ink=.6)


def archer(c, seed=0):
    """Bow of a man's height, as the Greeks described it, quiver on the back."""
    c.limb([(-22, 44), (-13, 88)], [9, 9.6], COL, 3); c.rib([(-24.6, 80), (-10.4, 77)], 1.4, PALE, None, 1, .5); c.rib([(-28, 53), (-15, 50)], 1.4, PALE, None, 1, .5)
    for i in range(3): x = -17 + i * 4; c.limb([(x, 88), (x + 2, 97)], [1.4], PALE, 1.6, ink=.7); c.poly([(x - .6, 94, 1), (x + 1.4, 102, 1), (x + 4.6, 95, 1)], PALE, 1.6, 1.2, ink=.7)
    B = [(24, 118), (31, 108), (36.6, 92), (33, 74), (36.6, 56), (31, 40), (24, 29)]; c.limb([(24.4, 117), (24.4, 30)], [1.3], PALE, 1.4, ink=.8); b = c.limb(B, [2.4, 3.4, 4.4, 4, 4.4, 3.4, 2.4], COL, 3); [c.cut([(x - 3, y), (x + 3, y)], .8, b, PALE, -.3, False) for x, y in ((34.4, 84), (34.4, 64))]
    man(c, far=((22, 65), (30, 73)), near=((-20, 62), (-2, 57)), hat='wide', turban=COL, kn=COL, trim=COL, cloth=PALE, scarf=COL, turns=(20, 10), **STEP[(seed + 1) % 3]); c.limb([(-6, 57.6), (38, 60.6)], [1.6], PALE, 1.8, ink=.8); c.poly([(37, 63.4, 1), (45, 61, 1), (37.6, 58, 1)], PALE, 2, 1.4); hand(c, (-1, 57.4), 6); hand(c, (32, 74), 110)


def horn(c, seed=0):
    """The great curved horn, held with both hands."""
    man(c, far=((23, 68), (22, 84)), near=((-19, 65), (6, 80)), hat='turban', cloth=PALE if seed % 2 else COL, trim=COL if seed % 2 else PALE, tilt=6, turns=(70, 40), scarf=None if seed % 2 else COL, moustache=False, **STEP[(seed + 1) % 3])
    c.z = 5; q = [(9, 88), (20, 87.6), (32, 93), (40, 104), (41, 119)]; h = c.limb(q, [3, 5, 7.4, 10, 14], PALE, 4.4, ink=1.2)
    for x, y, a in (along(q, n=12)[i] for i in (3, 4, 7, 8)): c.cut([(x - 7 * sin(a), y + 7 * cos(a)), (x + 7 * sin(a), y - 7 * cos(a))], 1.1, h, COL, -.3, False)
    c.disc(41, 120.6, 7.4, 3, PALE, 2.4); c.disc(41, 120.8, 5, 1.7, INK, 0, ink=0); hand(c, (8.6, 83), 60); hand(c, (22, 86), 100)


def cymbals(c, seed=0):
    man(c, far=((25, 66), (14, 76)), near=((-24, 66), (-10, 74)), hat='wide', turban=PALE, cloth=COL, trim=PALE, turns=(130, 30), ffront=True, **STEP[seed % 3])
    for x, r in ((-3.4, 18), (6.4, -18)): c.disc(x, 77 if x < 0 else 78.6, 3.2, 9, COL if x < 0 else PALE, 3, 2, r); c.disc(x, 77 if x < 0 else 78.6, 1.4, 3.4, PALE if x < 0 else COL, 2, 1.4, r, ink=.7)


def bearer(c, seed=0):
    """A woman of the town with a broad basket of fruit and garlands on her head."""
    s = seed % 2; w = dict(woman=True, hat='hair', cloth=(COL, PALE)[s], trim=(PALE, COL)[s]); arms = (dict(far=((22, 88), (13, 107)), near=((-22, 88), (-13, 107)), turns=(80, 100)), dict(far=((21, 64), (15, 50)), near=((-24, 86), (-13, 106)), turns=(-80, 90)))[s]
    c.z = -1; man(c, **arms, **w, **STEP[(seed + 2) % 3]); c.z = 6
    if s:        # a pot with a full belly and mango leaves
        for a in (90, 58, 122, 30, 150): c.leaf(1, 128, a, 13, 5.6, COL, PALE, 2.4, ink=.8)
        P = c.poly([(-5, 105, 1), (-13, 112), (-13.4, 120), (-6, 125.6, 1), (-7.6, 129, 1), (9.6, 129, 1), (8, 125.6, 1), (15.4, 120), (15, 112), (7, 105, 1)], PALE, 5, 7); c.rib([(-15, 116), (1, 113.4), (17, 116)], 1.6, COL, P, 1.2, .5); c.rib([(-15, 120.4), (1, 118), (17, 120.4)], 1, COL, P, 1, .5)
        c.cut([(-6, 125.8), (1, 124.6), (8, 125.8)], .8, P)
    else:
        for i in range(5): c.disc(-11 + i * 6, 120 + 3.4 * sin(pi * (i + .5) / 5), 4.4, 4.4, (COL, PALE)[i % 2], 4)
        for i in range(4): c.disc(-8 + i * 6, 124.6 + 2 * sin(pi * (i + .5) / 4), 4, 4, (PALE, COL)[i % 2], 4)
        B = c.poly([(-21, 119.6, 1), (-16, 110), (-9, 106.6, 1), (11, 106.6, 1), (18, 110), (23, 119.6, 1), (1, 116.4)], PALE, 4, 5, ink=1.2); c.cut([(-19, 115.4), (1, 112.2), (21, 115.4)], .8, B); [c.cut([(1 + q * 5, 116.6 - abs(q) * -.4), (1 + q * 3.4, 107)], .7, B, COL, .4, False) for q in (-3, -2, -1, 0, 1, 2, 3)]
        for x in (-20, 22): c.limb([(x, 119), (x * 1.02, 112)], [2.4, 3.4], COL, 2.4)
    if not s: hand(c, (-13, 109), 100); hand(c, (14, 109), 80)
    else: hand(c, (-13, 108), 70)


def standard(c, seed=0):
    """Bearer of the long pennant."""
    c.limb([(20, 14), (23, 142)], [2.7], PALE, 2.6); c.disc(23, 143, 3, 3, COL, 2.6); pennant(c, 23, 140, 44, 22)
    man(c, far=((23, 66), (22, 84)), near=((-20, 62), (10, 60)), hat='wide', turban=PALE, cloth=PALE, trim=COL, scarf=COL, beard=True, turns=(90, 0), **STEP[seed % 3]); hand(c, (22.4, 85), 170); hand(c, (13, 60), 10)


def swordsman(c, seed=0):
    """Broad straight sword over the shoulder, round shield of hide with bosses."""
    man(c, far=((23, 66), (26, 80)), near=((-22, 63), (-6, 56)), hat=('cap', 'bun')[seed % 2], turban=(COL, PALE)[seed % 2], cloth=PALE, trim=COL, beard=seed % 2 == 0, coat=(COL, None)[seed % 2], turns=(80, 0), **STEP[seed % 3])
    c.poly([(23, 86, 1), (30, 86, 1), (31, 116), (27, 123, 1), (22.4, 116)], PALE, 3, 2.4); c.cut([(26.6, 89), (26.8, 114)], .8); c.limb([(20.6, 85), (32.6, 85.4)], [2.8], COL, 2.4); hand(c, (26, 80.6), 174)
    c.z = 8; S = c.disc(-3, 50, 16.5, 16.5, COL, 4, 6, ink=1.2); q = lambda r: [(-3 + r * cos(t), 50 + r * sin(t)) for t in np.linspace(0, 2 * pi, 20, endpoint=False)]; c.rib(q(15) + q(15)[:1], 1.8, PALE, S, 1.3, .5); c.rib(q(9.4) + q(9.4)[:1], 1.2, PALE, S, 1, .4)
    for i in range(4): a = pi / 4 + i * pi / 2; c.on(c.shape(('disc', -3 + 5 * cos(a), 50 + 5 * sin(a), 2)), PALE, S, 1.8, 1.4, .6)
    c.dots(q(12.2), .8, 3.4, PALE, S, 0, closed=True)


def spearman(c, seed=0):
    """Spear upright at his side, hand on the hip."""
    c.limb([(27, 1), (27, 110)], [2.7], BODY, 2.6); c.poly([(23, 108, 1), (31, 108, 1), (30.6, 114), (27, 126, 1), (23.4, 114)], PALE, 3, 2.2); c.limb([(23, 107), (31, 107)], [2.6], COL, 2)
    man(c, far=((19, 62), (26, 72)), near=((-25, 68), (-13, 54)), hat=('cap', 'wide', 'bun')[seed % 3], turban=(PALE, COL, PALE)[seed % 3], cloth=PALE, trim=COL, coat=(COL, None, None)[seed % 3], beard=seed % 3 == 1, turns=(80, -20), **STEP[(seed + 1) % 3]); hand(c, (26.6, 74), 174)


def yoke(c, seed=0):
    """A man with two pots hanging from a pole over his shoulder."""
    for x in (-32, 36):
        for d in (-5, 5): c.limb([(x, 80), (x + d, 57)], [1.4], PALE, 1.6, ink=.7)
        P = c.poly([(x - 4, 58, 1), (x - 6, 60.6, 1), (x + 6, 60.6, 1), (x + 4, 58, 1), (x + 10.4, 51), (x + 9, 43), (x, 38.6), (x - 9, 43), (x - 10.4, 51)], (COL, PALE)[x > 0], 5, 7); c.rib([(x - 11, 49.4), (x, 47), (x + 11, 49.4)], 1.5, (PALE, COL)[x > 0], P, 1.2, .5)
    man(c, far=((22, 64), (18, 78)), near=((-21, 66), (-13, 78)), hat='bun', turban=COL, cloth=COL, trim=PALE, moustache=True, turns=(90, 80), **STEP[seed % 3])
    c.limb([(-37, 79), (0, 85), (41, 79)], [3, 3.8, 3], BODY, 3); hand(c, (-13, 81), 90); hand(c, (18, 81), 95)


def fluter(c, seed=0):
    """Transverse flute, held out to the side."""
    man(c, far=((23, 72), (24, 86)), near=((-15, 70), (5, 84)), hat='bun', turban=COL, cloth=PALE, trim=COL, scarf=COL, moustache=False, turns=(100, 60), **STEP[(seed + 2) % 3])
    c.limb([(6, 88.4), (42, 91)], [3], COL, 2.6); [c.pit(x, 88.6 + (x - 6) * .07, .5) for x in (17, 29, 34, 38)]; hand(c, (9, 86), 80); hand(c, (25, 88), 90)


def dog(c, seed=0):
    """The lean hound of the villages, its tail in a ring."""
    c.z = -1; c.limb([(-13, 12), (-17, 7), (-14, 0.6)], [5, 3, 2.4], BODY, 2); c.limb([(13, 14), (18, 7), (16, .6)], [4, 3, 2.4], BODY, 2)
    c.z = 0; c.limb([(-15, 20), (-21, 25), (-19, 31), (-14, 30), (-15, 26)], [3.2, 3, 2.8, 2.2], PALE, 2.4); c.poly([(-16, 19), (-10, 22.6), (4, 22), (14, 23), (18, 17), (14, 11), (6, 12), (-4, 15.4), (-12, 12)], PALE, 4, 5); c.limb([(-12, 16), (-9, 8), (-13, 6), (-11, .6)], [8, 4, 2.8, 2.4], PALE, 3, soft=(-12, 16, 5)); c.limb([(13, 16), (12, 7), (12.6, .6)], [6, 3.2, 2.4], PALE, 3, soft=(13, 16, 4))
    for x in (-14, -10.6, 12.8, 16): c.limb([(x, .4), (x + 3, .2)], [1.8], PALE, 1.4, ink=.6) if x in (-10.6, 12.8) else None
    c.limb([(14, 19), (19, 26)], [8, 6], PALE, 3.4, soft=(14, 19, 5)); c.poly([(16, 30), (20, 33), (25, 31), (33, 27, 1), (32, 24.4, 1), (24, 24), (18, 25)], PALE, 3.6, 3); c.leaf(19.6, 31.6, 128, 8, 4.6, PALE, None, 2, ink=.8); c.pit(24.4, 28.8, .7); c.pit(32, 26.4, .6); c.cut([(27, 25.4), (31.6, 25.6)], .6); c.rib([(15, 27.6), (18.6, 24.4), (22.6, 22.6)], 2, COL, None, 1.4, .5)


def parrot(c, up=True):
    """Ring-necked parakeet on the wing."""
    c.leaf(-3, 0, 188, 15, 4.4, COL, PALE, 2, ink=.8); c.leaf(-3, .6, 176, 13, 3.6, PALE, None, 2, ink=.8)
    for i, a in enumerate((132, 114, 97) if up else (-150, -130, -112)): c.leaf(2 - i, 1, a, 13.4 - i, 5.4, (PALE, COL, PALE)[i], None, 2.2, ink=.8)
    c.poly([(-6, 0), (-1, 3.4), (6, 3), (9, .4), (5, -3), (-1, -3)], PALE, 3.4, 3.4); c.disc(9, 2, 3.2, 3, PALE, 3); c.poly([(11.4, 3.6, 1), (15, 1.4), (12.4, -1.4, 1), (11, .4, 1)], COL, 2.4, 1.6, ink=.7); c.pit(9.8, 2.6, .6); c.rib([(6, 4), (6.6, 1), (6, -2)], 1.2, COL, None, 1, .4)


def calf(c): elephant(c, 'up', None, 1, COL, True, bell=False)


def war(c):
    """An archer drawing his long bow behind the driver."""
    def shot(c):
        x, k = 30, .70
        with c.at(x, 42, 0, k): c.limb([(-23, 50), (-15, 88)], [8.6, 9.4], COL, 3); [c.limb([(-18 + 4 * i, 88), (-16.6 + 4 * i, 97)], [2.2], PALE, 1.6, ink=.8) for i in range(3)]; c.rib([(-26, 78), (-10, 75)], 1.4, PALE, None, 1, .5); c.limb([(33, 117), (-5, 82), (33, 49)], [1.6], PALE, 1.4, ink=.8, r=1)
        sitting(c, x, 42, k, far=((25, 78), (40, 81)), near=((-25, 80), (-7, 81)), hat='turban', cloth=PALE, trim=COL, turns=(0, 0), scarf=COL)
        with c.at(x, 42, 0, k): b = [(33, 118), (43, 106), (46, 82), (43, 60), (33, 48)]; c.limb(b, [2.6, 4.2, 4.6, 4.2, 2.6], COL, 3); c.limb([(-6, 82), (55, 83.6)], [1.8], PALE, 2, ink=.8); c.poly([(54, 87.4, 1), (64, 84, 1), (54.6, 80, 1)], PALE, 2.4, 1.6); hand(c, (45, 83), 90); hand(c, (-5, 82), 0)
    elephant(c, 'curl', [shot, mahout], 1)


def chariot(c):
    """The king's light car: rail panel with lotuses, one wheel in view, driver and archer under a parasol."""
    c.z = -2; parasol(c, -19, 40, 106, 23); c.z = 0
    c.limb([(20, 27), (50, 31), (84, 46)], [5, 4.4, 3.6], BODY, 3)
    with c.at(20, 20, 0, .74): man(c, far=((25, 66), (38, 66)), near=((-16, 62), (20, 62)), hat='wide', cloth=PALE, trim=COL, turns=(10, 0), **STEP[2])
    c.z = 2
    with c.at(-20, 22, 0, .78): man(c, far=((24, 74), (33, 82)), near=((-22, 66), (-10, 60)), hat='jewel', cloth=COL, trim=PALE, scarf=COL, turns=(20, -40), **STEP[2]); c.limb([(24, 120), (33, 106), (36, 84), (33, 60), (24, 44)], [2.6, 4, 4.4, 4, 2.6], COL, 3); hand(c, (35, 83), 100)
    c.z = 5; B = c.poly([(-42, 25, 1), (-43, 46), (-36, 56, 1), (-22, 51), (2, 49), (22, 56), (31, 64, 1), (35, 50), (32, 25, 1)], COL, 4, 6, ink=1.3); c.rib([(-41, 46.4), (-35.4, 53.4), (-22, 48.4), (2, 46.4), (21, 53), (30, 60)], 1.8, PALE, B, 1.2, .6); c.rib([(-42, 28), (32, 28)], 1.8, PALE, B, 1.2, .6)
    for x in (-33, 24): c.flower(x, 39, 6, 8, PALE, COL, B, .6)
    c.z = 8; x, y, r = -6, 21.6, 21; sh = c.shape(('disc', x, y, r)); inner = c.shape(('disc', x, y, r * .79)); 
    c.lay(sh, INK, 1, 1, ink=1.4); hole = c.within(sh, inner)
    for i in range(12): a = i * pi / 6 + .13; c.limb([(x + 4 * cos(a), y + 4 * sin(a)), (x + r * .84 * cos(a), y + r * .84 * sin(a))], [2.7, 1.7], PALE, 2.6, ink=0)
    c.lay(Shape(sh.s, sh.m & ~hole), PALE, 4, 2.2, ink=0); q = lambda k: [(x + r * k * cos(t), y + r * k * sin(t)) for t in np.linspace(0, 2 * pi, 24, endpoint=False)]; c.dots(q(.895), .8, 4.2, COL, sh, 0, closed=True); c.disc(x, y, 5.2, 5.2, PALE, 5, ink=.9); c.disc(x, y, 2.4, 2.4, COL, 3, ink=.8)


# ------------------------------------------------------------------ the town
def towngate(c):
    """Brick wall with stepped battlements, gatehouse with a horseshoe gable under a barrel roof, people at the window, the door leaves open."""
    def bricks(x0, x1, y1, z=-4):
        c.z = z; W = c.shape(('raw', [(x0, -2), (x1, -2), (x1, y1), (x0, y1)])); c.lay(W, INK, 1, 1); h = 7.; b = 13.
        for j in range(int((y1 + 2) / h) + 1):
            x = x0 - (b / 2 if j % 2 else 0)
            while x < x1: c.lay(c.shape(('raw', [(x + .6, -2 + j * h + .6), (x + b - .6, -2 + j * h + .6), (x + b - .6, -2 + j * h + h - .6), (x + .6, -2 + j * h + h - .6)])), COL, 2, 1.2, ink=0, clip=W); x += b
        for i in range(int((x1 - x0) / 15) + 1): x = x0 + 7 + i * 15; c.poly([(x - 5.6, y1, 1), (x - 5.6, y1 + 7, 1), (x - 2.4, y1 + 7, 1), (x - 2.4, y1 + 12, 1), (x + 2.4, y1 + 12, 1), (x + 2.4, y1 + 7, 1), (x + 5.6, y1 + 7, 1), (x + 5.6, y1, 1)], PALE, 2.6, 1.6)
        c.lay(c.shape(('raw', [(x0 - 1, y1 - 2.6), (x1 + 1, y1 - 2.6), (x1 + 1, y1 + 1.4), (x0 - 1, y1 + 1.4)])), PALE, 2, 1.4)
    bricks(-60, -24, 66); bricks(24, 60, 66); R_ = lambda x0, y0, x1, y1, col=PALE, h=3, r=1.6, **k: c.lay(c.shape(('raw', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])), col, h, r, **k)
    c.z = 0; R_(-27, -2, 27, 84, BODY, 4, 2); door = c.shape(('poly', [(-13, -2, 1), (-13, 34), (-17, 42), (-12, 52), (0, 60, 1), (12, 52), (17, 42), (13, 34), (13, -2, 1)])); c.lay(door, PALE, 3, 2)
    d2 = c.shape(('poly', [(-10, -2, 1), (-10, 35), (-13, 42), (-9, 49.6), (0, 55.6, 1), (9, 49.6), (13, 42), (10, 35), (10, -2, 1)])); c.lay(d2, INK, 0, 1, z=-3)
    for f in (-1, 1): L = c.poly([(f * 10, -2, 1), (f * 10, 40, 1), (f * 4.6, 37, 1), (f * 4.6, 1.6, 1)], COL, 2, 1.4, z=-2, ink=.8); [c.on(c.shape(('disc', f * 7.2, 6 + 8 * i, .95)), PALE, L, 1.2, 1) for i in range(5)]
    for f in (-1, 1): R_(f * 20 - 3, -2, f * 20 + 3, 62, PALE, 3, 2.4); R_(f * 20 - 5, -2, f * 20 + 5, 5, PALE, 3); c.flower(f * 20, 52, 3.4, 6, COL, None, None, 0); c.cut([(f * 20, 8), (f * 20, 44)], .8, None, SHADE)
    R_(-31, 62, 31, 67.4, PALE, 4)          # sill on the ends of beams, and the window with its people
    for i in range(9): x = -28 + 7 * i; c.disc(x, 60, 2, 2, COL, 2, ink=.7)
    w = c.shape(('raw', [(-20, 69), (20, 69), (20, 90), (-20, 90)])); c.lay(w, INK, 0, 1, z=-3)
    keep = [a.copy() for a in (c.H, c.P, c.M)]
    for x, hat, wo in ((-9, 'hair', True), (9, 'turban', False)):
        with c.at(x, 34, 0, .50):
            c.z = -1; man(c, far=((20, 64), (8, 66)), near=((-18, 64), (-4, 66)), hat=hat, woman=wo, small=True, seat=True, cloth=COL)
    j = int(c.T([(0, 69)])[0][1] * K); c.H[j:], c.P[j:], c.M[j:] = (a[j:] for a in keep)
    c.z = 3; R_(-24, 66, 24, 69.4, PALE, 3); R_(-24, 75.4, 24, 78, PALE, 3, 1); [R_(-23 + 5.75 * i - 1.1, 69, -23 + 5.75 * i + 1.1, 76, PALE, 2.4, 1, ink=.8) for i in range(9)]
    for f in (-1, 1): R_(f * 21 - 2.4, 78, f * 21 + 2.4, 92, PALE, 3, 1.6)
    c.z = 5; F = c.poly([(-36, 92, 1), (-34.6, 102), (-25, 113), (-10, 118.6), (0, 119.6), (10, 118.6), (25, 113), (34.6, 102), (36, 92, 1), (0, 90)], COL, 6, 9)
    for x in (-30.6, -24.6, -18.6, 18.6, 24.6, 30.6): c.rib([(x * 1.08, 91), (x * .98, 102), (x * .62, 117)], 1.5, PALE, F, 1.2, .5)
    c.poly([(-15, 91, 1), (-17, 99), (-12, 109.6), (-4, 115), (0, 121, 1), (4, 115), (12, 109.6), (17, 99), (15, 91, 1)], PALE, 4, 3); i = c.shape(('poly', [(-10.6, 91, 1), (-12.4, 99), (-8.6, 106.6), (0, 112.4, 1), (8.6, 106.6), (12.4, 99), (10.6, 91, 1)])); c.lay(i, INK, 0, 1, z=1, ink=.6); c.flower(0, 100.6, 7.6, 8, PALE, COL, i, 0); c.cut([(-14.4, 98), (-10.4, 108), (0, 116.6), (10.4, 108), (14.4, 98)], .7, None, COL, .2)
    R_(-39, 88.6, 39, 93, PALE, 4, 1.8); [c.disc(x, (121.4 if x == 0 else 117.6), 2.1, 3.2, PALE, 3, ink=.9) for x in (-17, 0, 17)]


# ------------------------------------------------------------------ trees, garland, ground
def rosette(c, x, y, r, n=7, rot=0., col=COL, vein=PALE, heart=PALE, slim=.44, fruit=False):
    """Leaves spread like a star, as the reliefs show the end of a bough; every leaf apart from the next."""
    for i in sorted(range(n), key=lambda i: -abs(((i / n + rot / 360) % 1) - .75)): c.leaf(x, y, rot + i * 360 / n, r, r * slim, col, vein, 2.4, ink=.9)
    if fruit: [c.disc(x + r * .3 * cos(rad(a)), y + r * .3 * sin(rad(a)), r * .19, r * .19, heart, 2.4, ink=.8) for a in (90, 210, 330)]
    elif heart is not None: c.flower(x, y, r * .46, 6, heart, col, None, .8, 1., rot, .3, 2)


def tree(c, w=38, h0=62, h1=118, kind=0, seed=1, lean=0.):
    """Trunk, boughs, and a crown of separate sprays of leaves."""
    g = random.Random(seed); c.z = -3; top = (lean, h0 + (h1 - h0) * .45)
    pts = []; R_ = 11.6 if kind != 2 else 10.4; cy, ry = (h0 + h1) / 2, (h1 - h0) / 2
    for _ in range(4000):
        a, q = g.uniform(0, 2 * pi), math.sqrt(g.random()); p = (lean + w * .86 * q * cos(a), cy + ry * .84 * q * sin(a))
        if all(math.hypot(p[0] - u[0], p[1] - u[1]) > R_ * 1.42 for u in pts): pts.append(p)
    for x, y in pts: c.limb([(lean * .8, h0 * .82), ((x + lean) / 2 - (y - cy) * .1, (y + h0) / 2 - 2), (x, y)], [3.6, 2.6, 1.8], BODY, 2)
    c.limb([(0, -2), (1.5, h0 * .35), (-1 + lean * .5, h0 * .7), top], [8.4, 6.4, 5.6, 4], BODY, 3.4); [c.cut([(q, 4 + 6 * abs(q)), (q + 1.4, h0 * .35), (q - 1 + lean * .4, h0 * .62)], .7, None, SHADE) for q in (-1.4, 1.2)]
    for x, y in sorted(pts, key=lambda p: -p[1]):
        if kind == 0: rosette(c, x, y, R_ * g.uniform(.94, 1.06), 7, g.uniform(0, 50), COL, PALE, PALE)
        elif kind == 1: rosette(c, x, y, R_, 8, g.uniform(0, 45), BODY, INK, COL, .42, True)
        else: rosette(c, x, y, R_ * 1.05, 6, g.uniform(0, 60), COL, PALE, PALE, .56)


def palm(c, h=92, seed=1, lean=4):
    """Fan palm of the plains."""
    c.z = -3; T = [(0, -2), (1, h * .4), (lean, h)]; L = c.limb(T, [7, 5.4, 5], BODY, 3.4)
    for x, y, a in along(T, 5)[1:-1]: c.cut([(x - 3.4, y - .8), (x, y + 1), (x + 3.4, y - .8)], .8, L)
    for a in (205, -25, 180, 0, 152, 28, 124, 56, 90):
        ex, ey = lean + 15 * cos(rad(a)), h + 15 * sin(rad(a)); c.limb([(lean, h), (ex, ey)], [1.8], PALE, 1.6)
        for b in (-52, 52, -34, 34, -17, 17, 0): c.leaf(ex - 3 * cos(rad(a)), ey - 3 * sin(rad(a)), a + b, 14, 4.4, COL, None, 2, ink=.8)
    for q in (-5, 5, 0): c.disc(lean + q, h - 3 - (q == 0) * 3, 3.6, 3.6, PALE, 3, ink=.9)


def garland(wall, W, span=55., y=2.5, sag=9.5, seed=3):
    """Swags of single leaves and beads under the edge, a flower at every peg and a bud hanging in every bow."""
    c = Cut(W, 30, 0, 0, 1.); c.A = np.array([[1, 0, 0], [0, 1, 0.]]); g = random.Random(seed); n = int(round(W / span)); span = W / n
    for i in range(-1, n + 1):
        a = i * span; q = [(a, y), (a + span * .22, y + sag * .72), (a + span * .5, y + sag), (a + span * .78, y + sag * .72), (a + span, y)]; p = along(q, 5.6); m = len(p)
        for j, (x, v, t) in enumerate(p[1:-1]):
            if abs(j + 1 - (m - 1) / 2) < .8: continue
            f = 1 if x < a + span / 2 else -1; t = math.degrees(t)
            for up in (-1, 1): b = t + (0 if f > 0 else 180) + up * 42; c.poly([(x, v, 1), (x + 3.4 * cos(rad(b - 22)), v + 3.4 * sin(rad(b - 22))), (x + 6.2 * cos(rad(b)), v + 6.2 * sin(rad(b)), 1), (x + 3.4 * cos(rad(b + 22)), v + 3.4 * sin(rad(b + 22)))], PALE, 1.8, 1.2, ink=.7)
        for x, v, t in p[1:-1]: c.disc(x, v, 1.45, 1.45, PALE, 2, ink=.6)
        x, v = a + span / 2, y + sag; c.poly([(x - 1, v + 2, 1), (x + 1, v + 2, 1), (x + 3, v + 6), (x, v + 11, 1), (x - 3, v + 6)], PALE, 2.4, 2, ink=.9); c.disc(x, v + 1, 2.7, 2.7, COL, 2.6, ink=.9)
    for i in range(n + 1):
        for k in range(6): t = k * pi / 3 + .5; c.disc(i * span + 3.3 * cos(t), y + 1 + 3.3 * sin(t), 2.2, 2.2, PALE, 2, ink=.7)
        c.disc(i * span, y + 1, 1.9, 1.9, COL, 2.6, ink=.7)
    put(wall, c, 0, 0, -1, 1.8, 2)


def ground(wall, W, H, y=131., seed=5):
    """The earth they walk on, cut like a band of rock, and a row of beads and lozenges along its foot."""
    c = Cut(W, H, 0, 0, 1.); c.A = np.array([[1, 0, 0], [0, 1, 0.]]); g = random.Random(seed); x = -10; e = []
    while x < W + 20: e.append((x, y + g.uniform(-.9, .9))); x += g.uniform(16, 34)
    c.z = 1; a = c.shape(('raw', [*[tuple(p) for p in spline(e, 8)], (W + 20, y + 4.2), (-10, y + 4.2)])); c.lay(a, PALE, 2.6, 2)
    c.z = -2; b = c.shape(('raw', [(-10, y + 5.2), (W + 20, y + 5.2), (W + 20, H + 6), (-10, H + 6)])); c.lay(b, COL, 2, 1.5, ink=1)
    n = int(W / 11); u = W / n
    for i in range(n + 1): x = (i + .5) * u; m = y + 9.2; c.on(c.shape(('raw', [(x - 3.6, m), (x, m - 2.3), (x + 3.6, m), (x, m + 2.3)])), PALE, b, 1.4, 1.2, .7); c.on(c.shape(('disc', x + u / 2, m, 1.15)), PALE, b, 1.2, 1, .5)
    put(wall, c, 0, 0, 0, 1.6, 2)


def tuft(c, seed=0):
    """Grass and a flower at the edge of the road."""
    g = random.Random(seed)
    for a, L in ((50, 9), (128, 9), (74, 13), (104, 12)): c.leaf(0, -1, a + g.uniform(-5, 5), L, 3.2, COL if seed % 2 else PALE, None, 2, ink=.8)


FIG = {'drummer': (drummer, 90, 112, 40, 104, .8), 'royal': (royal, 124, 138, 12, 130, .87),
       'tree0': (tree, 100, 130, 50, 126, 1.), 'tree1': (lambda c: tree(c, 38, 60, 116, 1, 4), 100, 130, 50, 126, 1.), 'shield': (shieldman, 72, 124, 32, 116, .8), 'archer': (archer, 80, 110, 34, 104, .8), 'horn': (horn, 84, 116, 34, 108, .8), 'cymbals': (cymbals, 72, 106, 34, 100, .8), 'bearer': (bearer, 72, 122, 34, 116, .8), 'standard': (standard, 72, 126, 36, 118, .8),
       'swords': (swordsman, 72, 134, 34, 126, .8), 'spear': (spearman, 92, 134, 36, 126, .8), 'yoke': (yoke, 104, 108, 50, 100, .8), 'flute': (fluter, 84, 108, 34, 100, .8), 'dog': (dog, 62, 38, 25, 34, .8), 'parrot': (parrot, 44, 30, 22, 16, 1.),
       'calf': (calf, 60, 52, 8, 46, .42), 'war': (war, 124, 138, 12, 130, .87), 'lance': (horseman, 112, 124, 18, 116, .84), 'banner': (lambda c: horseman(c, 'banner', BODY, 2), 112, 134, 18, 126, .84), 'sword': (lambda c: horseman(c, 'sword', PALE, 1, PALE, COL), 112, 134, 18, 126, .84),
       'horse': (lambda c, **k: horse(c, **k), 112, 104, 18, 96, .84), 'chariot': (chariot, 120, 124, 48, 118, .92), 'gate': (towngate, 126, 132, 62, 128, 1.), 'palm': (palm, 80, 130, 38, 126, 1.)}


def block(name, k=None, **kw): f, w, h, ox, oy, k0 = FIG[name]; q = (k or k0) / k0; c = Cut(math.ceil(w * q), math.ceil(h * q), ox * q, oy * q, k0 * q); f(c, **kw); return c


GY = 131          # where the feet stand, px from the top


def stand(wall, name, x, dy=0., z=0., k=1., gap=2.4, flip=False, back=False, **kw):
    f, w, h, ox, oy, k0 = FIG[name] if isinstance(name, str) else name; c = Cut(math.ceil(w * k), math.ceil(h * k), (w - ox) * k if flip else ox * k, oy * k, k0 * k, flip); f(c, **kw)
    if back: c.P = np.array([0, 1, BODY, FAR, FAR, FAR, SHADE, 7, 8, 9], np.uint8)[c.P]; c.H = np.where(c.M, c.H * .7, c.H)          # those behind: the same stone, not so high, less light
    put(wall, c, x, GY + dy, z, gap)


def bare(W, H=144): w = Cut(W, H); w.H[:] = -9; return w


def finish(wall, age, name, out):
    """Blender's picture in the two sizes the game loads."""
    L = blender(wall.H, wall.P, age, name, out); shrink(L, 2, .30).save(os.path.join(out, name + '@2x.png')); shrink(L, 4, .42, .6).save(os.path.join(out, name + '.png'))


def march():
    """1100 px, going right; nobody in it twice. Narrow windows show its right end."""
    W = 1100; w = bare(W); B = lambda n, x, dy=-3, k=.98, **kw: stand(w, n, x, dy, -7, k, 1.8, back=True, **kw)
    for n, x, k in (('tree1', 163, 1.), ('palm', 248, 1.), ('tree0', 389, 1.), ('palm', 556, .97), ('tree1', 640, 1.), ('tree0', 806, 1.), ('tree1', 872, .94), ('tree0', 1052, 1.)): stand(w, n, x, -4, -6, k, 2.)
    for x, y, up, f in ((424, 36, True, False),): stand(w, 'parrot', x, y - GY, -6, .92, 1.8, up=up, flip=f)
    ground(w, W, 144, GY); garland(w, W)
    B('spear', 206, seed=1); B('swords', 304, 0, .78, seed=1); B('spear', 443, seed=2); B('archer', 478, seed=2); B('spear', 919, seed=1)
    stand(w, 'gate', 52, -1, -2)
    stand(w, 'bearer', 140, 1, 0, seed=0); stand(w, 'bearer', 180, 2, 0, .97, seed=1); stand(w, 'drummer', 228, 1); stand(w, 'horn', 276, 2, 0, 1.02, seed=0)
    stand(w, 'war', 322, 0); stand(w, 'calf', 426, 2, 2)
    stand(w, 'banner', 490, -1, -2); stand(w, 'lance', 578, 1); stand(w, 'dog', 652, 3, 2)
    stand(w, 'standard', 694, 0, 0, 1.); stand(w, 'shield', 732, 2, seed=0)
    stand(w, 'chariot', 791, 0, -2); stand(w, 'horse', 847, -2, -3, col=BODY, saddle=False, gait=1, reins=(-12, 76)); stand(w, 'horse', 831, 1, 0, saddle=False, gait=0, reins=(7, 75))
    stand(w, 'cymbals', 950, 2, 0, 1.); stand(w, 'swords', 1070, 0, -3, 1., seed=0); stand(w, 'royal', 976, 0)
    return w


def sample():
    w = bare(330); stand(w, 'tree0', 262, -2, -5, 1.); ground(w, 330, 144); garland(w, 330); stand(w, 'royal', 24); stand(w, 'drummer', 205, 1, 0, 1.0); stand(w, 'drummer', 292, 1, 0, 1.0, seed=1); return w


if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for q in sys.argv[2].split(','):
        n, _, a = q.partition(':'); a = a.split(':')[0] if n != 'look' else a
        if n == 'look':
            a, _, age = a.partition(':'); W = sample() if a == 'sample' else march() if a == 'march' else None
            if W is None: c = block(a); W = bare(c.w, c.h); put(W, c, c.A[0, 2], c.A[1, 2])
            im = Image.fromarray(preview(W.H, W.P, int(age or 2))); f = 8 if W.w < 200 else 4; im.resize((W.w * f, W.h * f), Image.LANCZOS).save(os.path.join(OUT, a + '.png'))
        if n == 'march': finish(march(), int(a or 2), 'march' + (a or '2'), OUT)
        if n == 'sample': finish(sample(), int(a or 2), 'sample' + (a or '2'), OUT)
