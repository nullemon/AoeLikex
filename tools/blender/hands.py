"""Hands for the ink drawings, stroke by stroke: round an upright shaft, with the reins, on a sword, open, pointing. The shape was checked with a hand posed round a cylinder in Blender, the arm after Ravi Varma's lance bearer.
Points of a hand: the middle of the fist is (0, 0), the wrist near (-200, 0), first finger above. k = .44 gives a hand for a figure whose face is 100 from chin to brow.
    python3 tools/blender/hands.py <folder>      a sheet with all five"""
import math, os, sys
import numpy as np
from scipy import ndimage as nd
from hand import sp, unit
from ink import f4, g1, V3


class Paw:
    def __init__(s, H, c, k, turn, flip=1, lay=None):
        """H: hand.Hand whose own scale is one point; lay(mask, dark, from, tone): how a wash is laid."""
        s.H, s.B, s.c, s.k, s.flip = H, H.B, V3(*c), k, flip; a, z = math.cos(turn), math.sin(turn); s.M = np.array([[a, z], [-z, a]]); s.w = (k / .44) ** .72; s.D = []; s.all = np.zeros((s.B.H, s.B.W), bool)
        s.lay = lay or (lambda m, D, lo, tone: s.B.wash(np.where(m, .5, 0) if D is None else D, m, lo, tone, 3., 7, (.55, .1)))
    def q(s, p): return s.c + (np.asarray(p, float) * [s.flip, 1]) @ s.M * s.k
    def b(s, p, w, dry=.12, n=60, **z): s.H.b(s.q(p), np.asarray(w, float) * s.w, dry=dry, n=n, **z)
    def f(s, p, w=.8, n=24): s.H.f(s.q(p), np.asarray(w, float) * s.w, n=n)
    def m(s, p, n=160): return s.H.inside(sp(s.q(p), n))
    def o(s, p, w, dry=.22, low=.24, ends=(.08, .2), n=90, mid=(-160, 0)):
        """Outer contour: thin where the light falls (upper right), full on the side away from it."""
        q = sp(np.asarray(p, float), n); r = s.q(q); d = np.gradient(r, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; m = np.stack([d[:, 1], -d[:, 0]], 1); c = s.q([mid])[0]; m *= np.where(np.sum(m * (r - c), 1) < 0, -1, 1)[:, None]; k = np.clip(.5 - .5 * m @ unit(V3(.62, -.78)), 0, 1) ** 1.4; k = nd.gaussian_filter1d(low + (1 - low) * k, 5, mode='nearest'); s.H.b(r[::3], w * s.w * k[::3], dry=dry, n=n, ends=ends)
    def close(s, m, skin=True):
        """This part is finished: whatever comes later lies behind it."""
        s.H.ink()
        if s.B.cover is None: s.B.cover = np.zeros((s.B.H, s.B.W), f4)
        if skin: s.all |= m & (s.B.cover < .5)
        np.maximum(s.B.cover, g1(nd.binary_erosion(m).astype(f4), .5), out=s.B.cover)
    def shade(s, p, v=1., r=5.): s.D.append((s.q(p), v, r))
    def skin(s, base=.09, mid=.13, deep=.15):
        """Three quiet tones: skin, the planes away from the light, the depth between the fingers."""
        T = np.zeros((s.B.H, s.B.W), f4)
        for p, v, r in s.D: np.maximum(T, g1(s.H.inside(sp(p, 120)).astype(f4), r * s.k * s.B.u) * v, out=T)
        c, s.B.cover = s.B.cover, None; s.lay(s.all, None, .1, base); s.lay(s.all, T, .28, mid); s.lay(s.all, T, .62, deep); s.B.cover = c; s.D = []; m, s.all = s.all, np.zeros_like(s.all); return m
    def nail(s, p, w=.8): s.f(p, w, 18)
    def cuff(s, bend=0., hem=True, x=-236, h=46, l=62, y=6):
        """The tight white cuff behind the wrist, with its seam; returns where the sleeve goes on: middle, half width, direction."""
        a, z = math.cos(bend), math.sin(bend); r = lambda p: (x + (p[0] * a - p[1] * z), y + p[0] * z + p[1] * a); C = [r(p) for p in ((6, -h), (12, 0), (6, h), (-l, h + 9), (-l + 4, 0), (-l, -h - 9))]; o = np.concatenate([sp(C[:3], 20), sp(C[3:], 20)])
        s.b(C[:3], [1.4, 1.9, 1.7]); s.b([C[2], C[3]], [1.6, 2.2], .2); s.b([C[0], C[5]], [1., 1.3], .3)
        if hem: s.f([r(p) for p in ((-6, -h - 1), (0, 0), (-6, h + 1))], 1.); s.f([r(p) for p in ((-12, -h - 2), (-6, 0), (-12, h + 2))], .6); [s.f([r((-l + 8, t * h)), r((-l + 30, t * h * .94 + 3))], [.9, .2], 8) for t in (-.5, .1, .6)]
        m = s.H.inside(s.q(o)); s.close(m, False); s.lay(m, None, .1, .03); s.lay(m, g1(s.H.inside(s.q([r(p) for p in ((10, h * .3), (10, h + 4), (-l, h + 12), (-l, h * .4))])).astype(f4), 4 * s.k * s.B.u), .3, .16); d = V3(-a, -z) * [s.flip, 1] @ s.M; return s.q([r((-l + 2, 0))])[0], (h + 7) * s.k, d


def dots(H, p, w, step, lw):
    """A hem: a row of dots between two lines."""
    q = sp(p, 80); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.stack([-t[:, 1], t[:, 0]], 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; [H.f((q + n * k * w)[::2], lw, raw=True, wob=.1) for k in (-1, 1)]
    for x in np.arange(step * .6, d[-1], step): c = V3(np.interp(x, d, q[:, 0]), np.interp(x, d, q[:, 1])); H.f([c - (.3, 0), c + (.3, 0)], w * .30, n=4)


def sleeve(s, cf, elbow, shoulder, w, tone=.28, line=3.2, border='dots', wide=1.15, shoulder_w=1.12, top=False, upper=None, **k):
    """Forearm and upper arm in cloth: cf is what the cuff gave, w the half width at the elbow. s: storykit.Scene. The forearm lies in front; the folds spring from the inside of the elbow."""
    c, h, d = cf; e, o = V3(*elbow), V3(*shoulder); g = s.g; f = unit(c - e); L = np.linalg.norm(c - e); n = V3(-f[1], f[0]); u = unit(e - o); m = V3(-u[1], u[0]); side = 1. if u[0] * f[1] - u[1] * f[0] > 0 else -1.; n, m = n * side, m * side; h = h * wide; nc = V3(-d[1], d[0]); nc = nc if nc @ n > 0 else -nc; fc = -d; fc = fc if fc @ f > 0 else -fc          # n, m point to the inside of the bend; nc, fc: across and along the cuff
    a = e - n * w * .86 - f * w * .16; z = e - f * w * .74 - n * w * .16; i = e + n * w * .92 + f * w * .10; F = []
    for t, q, x in ((.10, .95, 1.5), (.02, .75, 1.7), (.24, .72, 1.2), (.36, .5, 1.)): p = i + (c + nc * h - i) * t - n * w * .05; l = min(1., L / w / 1.6); F.append(([p, p - n * w * q * .7 + f * w * (.10 + t * .5) * l, p - n * w * q * 1.35 + f * w * (.05 + t * .9) * l], np.array([x, x * .9, .2]) * line / 2.6))
    L > w * 2 and F.append(([e - n * w * .55 + f * L * .3, e - n * w * .4 + f * L * .5, c - n * h * .3 - f * h * 1.1], np.array([.3, 1.3, .3]) * line / 3))
    p, q = c - nc * h - fc * h * .05, c + nc * h - fc * h * .05
    s.part([(*p, 1), tuple(p * .55 + a * .45 - n * w * .07), tuple(p * .2 + a * .8 - n * w * .10), tuple(a), tuple(z), tuple(z + n * w * .55 + f * w * .12), (*i, 1), tuple((q + i) / 2 + n * w * .03), (*q, 1), tuple(c + fc * h * .16)], tone, line, F, w=w * .5, shade=.26, deco=lambda: dots(s.P, [c - fc * h * .52 - nc * h * .97, c - fc * h * .36, c - fc * h * .52 + nc * h * .97], h * .16, h * .30, line * .36), **k)
    if upper: return upper()
    b1, b2 = o + m * w * shoulder_w, o - m * w * shoulder_w; F = []
    for t, q in ((.06, .9), (.20, .7), (.36, .5)): p = e + m * w * .95 - u * w * (.1 + t * 3); F.append(([p, p - m * w * q * .8 - u * w * .16, p - m * w * q * 1.6 - u * w * (.2 + t)], np.array([1.5, 1.2, .2]) * line / 2.6))
    F.append(([o - m * w * .5 + u * w * .6, o - m * w * .62 + u * w * 1.5, o - m * w * .5 + u * w * 2.3], np.array([.3, 1.6, .3]) * line / 3))
    return s.part([(*b2, 1), tuple((b2 + e - m * w) / 2 - m * w * .08), tuple(e - m * w * .98), tuple(e + u * w * .55), (*(e + m * w * .96), 1), tuple((b1 + e + m * w * .95) / 2 + m * w * .02), (*b1, 1), tuple(o - u * w * .8)], tone, line, F, w=w * .55, shade=.26, open=() if top else (2,), **k)


def grip(H, c, k=.44, turn=0., flip=1, hold=None, half=9., lay=None, bend=0., cuff=True):
    """Closed round a shaft, seen on the back of the hand. Drawn over a hand of one skin that was posed in Blender (points of that picture, 1000 x 1000).
    c: where the axis of the shaft passes the middle of the fist; half: half the thickness of the shaft. The shaft leans 13 degrees to the right against the hand: turn = lean of the shaft - .23. hold() draws the shaft behind the hand."""
    K = k / 2; P = Paw(H, c, K, turn, flip, lay); P.w = (k / .44) ** .72; o, f = P.o, P.f; sh = half / K; X = lambda p: [((x - 598 - sh if x < 700 else 102 - sh + (x - 700) * (.45 + sh / 180)), y - 600) for x, y in p]
    # one silhouette: back of the hand, knuckles, four fingers that turn away behind the shaft
    up = X([(130, 565), (182, 522), (240, 480), (340, 440), (420, 418), (500, 424), (560, 440), (590, 441)]); ix = X([(566, 446), (590, 441), (640, 451), (740, 452), (786, 443), (818, 450), (840, 474), (836, 502), (818, 520)]); mi = X([(818, 520), (826, 548), (822, 580), (806, 608)]); ri = X([(802, 606), (806, 636), (800, 664), (782, 688)]); li = X([(778, 688), (786, 712), (780, 738), (758, 750), (736, 756), (700, 767), (650, 763), (590, 769), (540, 778)]); lo = X([(560, 777), (420, 769), (260, 753), (140, 741), (40, 752)])
    o(up[:5], 2.1, .3); f(up[4:], [.9, .8, .7, .2], 24); o(ix, 2.1, .15); o(mi, 2.3, .1); o(ri, 2.3, .1); o(li, 2.7, .15); o(lo, 3., .35)
    # between the fingers one thin line that dies out towards the knuckles
    for q in (((816, 521), (740, 526), (640, 526), (585, 536)), ((804, 608), (720, 611), (620, 616), (570, 626)), ((780, 689), (700, 690), (600, 697), (556, 706))): f(X(q), [1.5, 1., .8, .1], 40)
    for q in (((808, 452), (817, 476), (806, 512)), ((800, 534), (808, 566), (796, 600)), ((772, 616), (781, 648), (766, 680)), ((728, 700), (742, 722), (724, 750))): f(X(q), [.2, .8, .2], 14)
    for x, y in ((576, 480), (582, 572), (572, 656), (546, 730)): f(X([(x + 10, y - 17), (x - 3, y), (x + 8, y + 16)]), [.1, .75, .1], 12)
    f(X([(330, 520), (430, 505), (520, 486)]), [.1, .6, .1]); f(X([(300, 610), (400, 594), (520, 578)]), [.1, .6, .1])
    body = P.H.inside(np.concatenate([P.q(sp(q, 40)) for q in (up, ix[1:], mi, ri, li, lo)]))
    P.shade(X([(0, 700), (240, 690), (420, 700), (556, 712), (700, 730), (740, 760), (540, 790), (260, 766), (0, 770)]), .9, 26); P.shade(X([(120, 600), (360, 560), (520, 560), (556, 640), (540, 720), (300, 700), (100, 690)]), .42, 40); P.shade(X([(800, 446), (850, 470), (830, 520), (826, 610), (806, 690), (770, 700), (806, 640), (800, 540)]), .6, 10)
    for q in (((580, 520), (700, 512), (820, 508), (820, 526), (580, 534)), ((570, 606), (700, 598), (806, 594), (806, 612), (570, 622)), ((556, 688), (700, 678), (780, 674), (780, 692), (556, 704))): P.shade(X(q), .6, 8)
    G = Paw(H, P.q([(0, 0)])[0], k, turn, flip, lay); cf = G.cuff(bend, x=-268, h=43, y=24) if cuff else None; P.close(body); hold and hold()
    # the thumb goes over to the far side of the shaft; its tip comes round and lies above the first finger
    e = lambda y: 698 + (600 - y) * .23 / (.45 + sh / 180) - (102 - 2 * sh) / (.45 + sh / 180) + 2      # right edge of the shaft at the height y, in the points of the pose
    tp = X([(e(362) - 8, 362), (786, 356), (814, 362), (840, 382), (852, 408), (846, 432), (828, 450)]); o(tp, 2.2, .1); f(X([(800, 366), (826, 380), (838, 402)]), [.2, .8, .2], 12); f(X([(772, 384), (782, 402), (778, 424)]), [.1, .7, .1], 10); P.close(P.m(np.concatenate([tp, X([(790, 462), (e(440) - 10, 460), (e(362) - 14, 380)])])))
    bl = X([(400, 418), (470, 391), (530, 373), (580, 363), (640, 355), (690, 351)]); o(bl, 2., .3); f(X([(540, 392), (570, 408), (586, 438)]), [.2, 1.1, .5], 16); P.shade(X([(560, 396), (640, 384), (720, 384), (720, 460), (590, 444)]), 1., 9); P.close(P.m(np.concatenate([bl, X([(720, 360), (720, 460), (590, 446), (480, 440)])]))); return P.skin(), cf


def reins(H, c, k=.44, turn=0., flip=1, lay=None, bend=0., cuff=True):
    """The left hand with the reins, back upwards, the side of the thumb to us; drawn over the same posed hand. The strap comes from the horse behind the fingers; its end falls out under the thumb: the caller draws both after the hand (first value: the hand, second: the cuff, third: where the end leaves the hand)."""
    K = k / 2; P = Paw(H, c, K, turn, flip, lay); P.w = (k / .44) ** .72 * (1.35 if k < .3 else 1.); o, f = P.o, P.f; X = lambda p: [(x - 700, y - 500) for x, y in p]; m0 = (-100, 10)
    up = X([(110, 350), (220, 342), (310, 351), (430, 346), (540, 340), (600, 334), (642, 345), (690, 352), (740, 358), (774, 371), (788, 394)]); a = X([(786, 392), (804, 408), (814, 440)]); b_ = X([(812, 436), (820, 466), (818, 494)]); c_ = X([(818, 490), (814, 524), (804, 556), (796, 584)]); th = X([(796, 590), (788, 626), (775, 658), (745, 680), (704, 692), (662, 712), (620, 714), (570, 696), (500, 683), (420, 656), (330, 628), (252, 600), (205, 562), (180, 541), (110, 533)])
    o(up, 2., .3, mid=m0); [o(q, 2.1, .1, mid=m0) for q in (a, b_)]; o(c_, 2.2, .15, mid=m0); o(th, 2.9, .2, mid=m0)
    f(X([(800, 406), (730, 387), (660, 362)]), [1.3, .9, .1]); f(X([(814, 442), (742, 428), (650, 392)]), [1.4, 1., .1]); f(X([(804, 556), (770, 548), (700, 531), (616, 512), (560, 486)]), [1.4, 1.5, 1.3, .8, .1]); f(X([(300, 482), (400, 530), (470, 560), (560, 600), (640, 611), (735, 590), (782, 594)]), [.2, .9, 1.3, 1.6, 1.5, 1.4, .8], 50); f(X([(738, 604), (766, 606), (780, 622), (768, 640), (742, 640)]), [.3, .9, .9, .7, .2]); f(X([(604, 632), (612, 654), (606, 678)]), [.1, .8, .1], 12); f(X([(590, 636), (596, 656)]), [.6, .1], 8); f(X([(764, 462), (780, 486), (776, 516)]), [.1, .8, .1], 12)
    for x, y in ((604, 356), (598, 384), (592, 436)): f(X([(x + 8, y - 12), (x - 5, y), (x + 5, y + 14)]), [.1, .7, .1], 12)
    G = Paw(H, P.q([(0, 0)])[0], k, turn, flip, lay); cf = G.cuff(bend, x=-262, h=48, y=-28) if cuff else None
    P.shade(X([(470, 556), (560, 500), (640, 520), (780, 546), (790, 590), (730, 586), (640, 606), (560, 596)]), 1., 7); P.shade(X([(100, 480), (230, 520), (330, 580), (500, 640), (640, 680), (760, 660), (740, 700), (600, 724), (330, 640), (180, 560), (100, 545)]), .9, 22); P.shade(X([(300, 420), (520, 420), (590, 460), (560, 490), (470, 548), (380, 510)]), .45, 30); P.close(P.H.inside(np.concatenate([P.q(sp(q, 40)) for q in (up, a, b_, c_, th)]))); return P.skin(), cf, P.q([(-60, 200)])[0]


def finger(P, m, j, t, w, nail=True, close=True, first=False):
    """A stretched finger from the knuckle m over the joint j to the tip t; w: half width at the knuckle."""
    m, j, t = (V3(*q) for q in (m, j, t)); d0, d1 = unit(j - m), unit(t - j); n0, n1 = V3(-d0[1], d0[0]), V3(-d1[1], d1[0]); nj = unit(n0 + n1); mid = j + (t - j) * .52; o = [m - n0 * w * 1.02, m + (j - m) * .5 - n0 * w * .86, j - nj * w * .96, mid - n1 * w * .84, t - d1 * w * .8 - n1 * w * .74, t - n1 * w * .28, t + n1 * w * .26, t - d1 * w * .8 + n1 * w * .74, mid + n1 * w * .86, j + nj * w * .96, m + (j - m) * .5 + n0 * w * .9, m + n0 * w * 1.02]
    P.b(o[:7], [.3 if not first else 1.5, 1.2, 1.7, 1.2, 1.4, 1.5, 1.5], .1); P.b(o[5:], [1.4, 1.8, 1.9, 1.6, 2., 1.6, .3], .1)
    for a, l in ((j - d0 * 5, .5), (j + d1 * 3, .6), (mid - d1 * 2, .42), (mid + d1 * 4, .3)): P.f([a - n0 * w * l, a + d0 * 2, a + n0 * w * l], [.2, .85, .2], 10)
    if nail: P.nail([t - d1 * w * .3 - n1 * w * .56, t - d1 * w * 1.05 - n1 * w * .54, t - d1 * w * 1.3 - n1 * w * .16, t - d1 * w * 1.05 + n1 * w * .2, t - d1 * w * .3 + n1 * w * .24], [.2, .75, .9, .75, .2])
    P.shade([m + n0 * w * .4, j + n0 * w * .35, t + n1 * w * .3, t - d1 * w * .5 + n1 * w, j + n0 * w * 1.1, m + n0 * w * 1.1], .75, 3.5)
    if close: P.close(P.m(o))
    return o


def back(P, knuckles, top, low):
    """Back of the hand down to the wrist."""
    P.b(top, [1.4, 1.8, 1.5, 1.2, .9], .25); P.b(low, [1.4, 2.3, 2., 1.6, 1.2], .25)
    for x, y in knuckles: P.f([(x - 6, y - 9), (x - 15, y - 1), (x - 8, y + 8)], [.2, 1., .2], 12); P.f([(x - 24, y), (x - 60, y * .8), (x - 104, y * .55)], [.1, .75, .1], 20)
    P.f([(-214, -30), (-206, 4), (-212, 34)], [.2, 1., .2]); P.shade([low[0], low[1], low[2], low[4], (-240, 4), (-140, 26), (-60, 34)], .85, 9); P.close(P.m([*top, *low[::-1], (-40, 40), (-40, -50)]))


def openhand(H, c, k=.44, turn=0., flip=1, lay=None, bend=0., cuff=True, behind=None, give=False, hold=None):
    """Open, the fingers together and easy, each a little more bent than the one before; behind(): what lies behind the fingers and in front of nothing. hold(): a flat thing that lies on the fingers, under the thumb."""
    P = Paw(H, c, k, turn, flip, lay); g = 14 if give else 0
    if hold:
        finger(P, (-122, -74), (-44, -98), (44, -78), 18, nail=True, first=True); W = P.m([(-196, -46), (-150, -80), (-112, -94), (-84, -92), (-66, -66), (-120, -50)]); P.b([(-196, -50), (-164, -68), (-134, -90)], [.6, 1.6, 1.4], .25); P.close(W); hold()
    for i, (m, j, t, w) in enumerate((((-58, -50), (44, -58), (134, -48 + g), 19), ((-52, -14), (60, -18), (160, -4 + g), 19.5), ((-58, 22), (48, 24), (140, 38 + g), 18), ((-74, 54), (10, 62), (82, 74 + g), 14.5))): finger(P, m, j, t, w, first=i == 0)
    cf = P.cuff(bend) if cuff else None; back(P, ((-66, -48), (-60, -13), (-66, 22), (-82, 52)), [(-54, -70), (-96, -70), (-150, -60), (-208, -44), (-240, -42)], [(-76, 69), (-110, 72), (-160, 60), (-208, 46), (-240, 50)])
    if behind: behind()
    if hold: P.shade([(-190, -46), (-120, -80), (-60, -86), (0, -62), (-60, -50), (-120, -48)], .7, 6); m = P.skin(); return m, cf
    a = finger(P, (-128, -82), (-58, -122), (14, -138 if not give else -112), 18, nail=not give, first=True); P.b([(-196, -50), (-164, -70), (-134, -98)], [.6, 1.6, 1.4], .25); W = P.m([(-196, -46), (-150, -82), (-112, -100), (-84, -96), (-66, -72), (-120, -56)]); P.f([(-104, -72), (-92, -86), (-80, -98)], [.3, .9, .2]); P.shade([(-190, -46), (-120, -84), (-70, -96), (-60, -70), (-120, -58)], .8, 6); P.close(W); m = P.skin(); return m, cf


def pointing(H, c, k=.44, turn=0., flip=1, lay=None, bend=0., cuff=True):
    """The first finger stretched out, the others closed, the thumb laid against them."""
    P = Paw(H, c, k, turn, flip, lay); b, f = P.b, P.f
    finger(P, (-64, -56), (44, -52), (144, -40), 18.5, first=True)
    T = [(-58, -34), (-10, -36), (26, -32), (52, -20), (56, -6), (42, 4), (18, 0), (-10, -8), (-40, -14)]; b(T[2:9], [.8, 1.7, 2., 2.1, 1.7, 1.2, .3], .1); P.nail([(28, -26), (42, -20), (50, -9), (40, -5), (26, -12)], [.5, .9, .9, .7, .3]); f([(4, -32), (-1, -20), (4, -8)], [.2, .9, .2], 10); P.shade([(-40, -10), (18, 0), (46, 4), (54, -8), (20, -10), (-30, -20)], .8, 4); P.close(P.m(T))
    for i, (xm, xp, xe, y, w) in enumerate(((-82, -4, 44, -12, 19.5), (-82, -10, 38, 25, 18.5), (-74, -20, 24, 58, 15))):
        o = [(xm, y - w), (xm + 40, y - w * .95), (xp, y - w), (xe - 14, y - w * .85), (xe - 2, y - w * .4), (xe, y + w * .15), (xe - 7, y + w * .75), (xe - 22, y + w), (xp, y + w), (xm + 36, y + w * .95), (xm, y + w * .9)]; b(o[2:9], [.5, 1.2, 1.7, 2., 2.1, 1.8, 1.4], .08); b(o[7:], [1.5, 1.8, 1.2, .2], .2); f([(xp - 6, y - w * .6), (xp + 1, y), (xp - 4, y + w * .5)], [.3, 1.1, .3], 12); f([(xp - 12, y - w * .4), (xp - 8, y + w * .3)], [.7, .2], 8); P.shade([(xm + 14, y + w * .4), (xe - 6, y + w * .4), (xe - 10, y + w), (xm + 14, y + w * 1.1)], .75, 3.5); P.close(P.m(o))
    cf = P.cuff(bend) if cuff else None; back(P, ((-72, -54), (-88, -13), (-88, 24), (-80, 56)), [(-60, -76), (-100, -74), (-150, -62), (-208, -44), (-240, -42)], [(-72, 73), (-108, 74), (-160, 61), (-208, 46), (-240, 50)])
    A = [(-170, -58), (-120, -92), (-72, -104), (-30, -98), (0, -72), (-60, -70), (-110, -66)]; b(A[:5], [.7, 1.7, 1.9, 1.6, .8], .2); f([(-74, -100), (-80, -88), (-76, -78)], [.8, .8, .2]); P.shade([(-160, -58), (-70, -88), (0, -76), (-60, -68)], .85, 5); P.close(P.m(A)); m = P.skin(); return m, cf


def sheet(folder, u=1.):
    import storykit
    from hand import band
    s = storykit.Scene('hands', 5, 2000, 1640, u); H = s.P; lay = lambda m, D, lo, t: s.wash(m, D, lo, t, .55, soften=3)
    arm = lambda cf, e, o, w: sleeve(s, cf, e, o, w, line=4.2)
    # the spear
    k = 1.15; c = V3(570, 560); a, z = c - V3(.191, .982) * 400, c + V3(.191, .982) * 500; _, cf = grip(H, c, k, -.24, hold=lambda: s.spear(tuple(a), tuple(z), 15, 120, .5), lay=lay, bend=-.62); arm(cf, (170, 960), (330, 420), 92)
    # the reins
    def strap(q): band(H, q, 10, 22, 2.4, lw=2.); m = H.inside(np.concatenate([sp(q, 40) + (0, 10), (sp(q, 40) - (0, 10))[::-1]])); s.done(m); s.wash(m, None, .1, .4)
    _, cf, e = reins(H, (1300, 420), 1.25, .10, lay=lay, bend=.3); e = V3(*e); arm(cf, (860, 130), (1010, 20), 84); strap([e, e + (6, 60), e + (40, 130), e + (110, 150)]); strap([V3(1360, 400), V3(1470, 440), V3(1600, 440), V3(1760, 400)])
    # the sword
    def hilt():
        D = s.at(1560, 960, 1., -1.25); s.part([(-150, -14, 1), (-60, -20), (60, -16, 1), (60, 16, 1), (-60, 20), (-150, 14, 1)], .3, 2.6, (), .3, 10, 0, D); s.part([(-150, -52), (-166, -44), (-168, 44), (-150, 52), (-142, 0)], .3, 3., (), .3, 12, 0, D); s.part([(150, -74, 1), (166, -62), (170, 0), (166, 62), (150, 74, 1), (140, 30), (128, 0), (140, -30)], .3, 3., (), .3, 10, 0, D); q = sp([(168, 0), (320, 10), (470, 0), (640, -60)], 60); a_, b_ = storykit.thick(q, [24, 25, 24, 20, 2]); s.part([(*a_[0], 1), *a_[8:-4:8], (*a_[-1], 1), *b_[-8:4:-8], (*b_[0], 1)], .10, 3., [((a_ * .3 + b_ * .7)[2:50:8], [.6, 1.4, .3])], .26, 14, 0, D)
        s.part([(60, -15, 1), (140, -16, 1), (140, 16, 1), (60, 15, 1)], .3, 2.4, (), .3, 8, 0, D)
    _, cf = grip(H, (1560, 960), 1.05, .32, hold=hilt, lay=lay, bend=-.2); arm(cf, (1060, 900), (960, 700), 80)
    _, cf = openhand(H, (640, 1440), 1.05, .08, lay=lay, bend=-.1); arm(cf, (180, 1390), (60, 1190), 78)
    _, cf = pointing(H, (1560, 1460), 1.05, -.12, lay=lay, bend=.1); arm(cf, (1090, 1520), (960, 1310), 78)
    s.save(folder, 1630, 1640)


def spearhand(folder, u=1.):
    """The hand with the lance: large, and as it stands in the picture."""
    import storykit
    s = storykit.Scene('hand_spear', 5, 1500, 1240, u); H = s.P
    for c, k, half, e, sh, w in (((800, 560), 1.7, 34, (150, 1150), (330, 480), 120), ((1300, 620), .44, 8.5, (1152, 770), (1226, 560), 36)):
        c = V3(*c); a, z = c - V3(.191, .982) * 2000 * k / 1.9, c + V3(.191, .982) * 1400 * k / 1.9; lay = lambda m, D, lo, t: s.wash(m, D, lo, t, .55, soften=3); _, cf = grip(H, c, k, -.42, hold=lambda: s.spear(tuple(a), tuple(z), half, half * 19, .42), half=half, lay=lay, bend=-.35); sleeve(s, cf, e, sh, w, line=2.6 * (k / .44) ** .5)
    s.save(folder, 1230, 1240)


if __name__ == '__main__': globals()[sys.argv[2] if len(sys.argv) > 2 else 'sheet'](sys.argv[1])
