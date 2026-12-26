"""The body of a person in the story drawings: shoulders, arms, trunk, legs. storykit.Scene.man() calls it.
Points: a man is 1000 high, his feet stand at (0, 0), up is minus, he looks along +x. The chest is turned three quarters to us and the head is seen from the side, as painters in Rajasthan did: so both shoulders are seen."""
import math
import numpy as np
from scipy import ndimage as nd
import hands
from hand import sp, unit, band
from ink import f4, g1, V3
NEAR, FAR = (-80, -768), (72, -770)          # the joints of the shoulders


def thick2(q, a, c):
    """The outline of a limb along q with its own width on each side: a in front, c behind (pairs: where, how wide)."""
    t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.stack([t[:, 1], -t[:, 0]], 1); x = np.linspace(0, 1, len(q)); w = lambda z: nd.gaussian_filter1d(np.interp(x, *zip(*z)), len(q) / 34, mode='nearest')[:, None]; return q + n * w(a), q - n * w(c)


def tones(s, m, polys, k, tone, H, soft_=9., lo=.36):
    """Washes on the forms: polys (outline, strength), each with an edge that partly dries hard."""
    T = np.zeros_like(s.B.A)
    for p, v in polys: np.maximum(T, g1(H.inside(p).astype(f4), soft_ * k * s.u) * v, out=T)
    s.wash(m, T, lo, tone * s.pale, .62, soften=3); s.wash(m, T, lo + .27, tone * 1.15 * s.pale, .68, soften=3)


# ---------------------------------------------------------------- arms
def outside(o, u, c):
    """Across the upper arm, away from the chest whose middle is c."""
    m = V3(-u[1], u[0]); return m if m @ (o - c + V3(0, -.3 * np.linalg.norm(o - c))) > 0 else -m


def upper(s, H, e, o, c, w, k, lw, tone, naked, pattern=None, deco=None, unit_=1.):
    """The upper arm from the elbow e to the shoulder o: the round of the shoulder runs into the line of the neck. w: half its width; unit_: how large one point is."""
    u = unit(e - o); m = outside(o, u, c); l = np.linalg.norm(e - o); X = lambda a, b: o + m * w * a + u * (b if b > 5 or b < -5 else w * b); g = s.g; q = lambda t: o + (e - o) * t
    if naked: O = [e + m * w * .74 + u * w * .10, q(.80) + m * w * .78, q(.62) + m * w * .82, q(.48) + m * w * .86, q(.30) + m * w * 1.12, X(1.10, .35), X(.86, -.45), X(.30, -.92)]; I = [q(.24) - m * w * .92, q(.45) - m * w * 1.02, q(.62) - m * w * 1.06, q(.80) - m * w * .82, e - m * w * .72 + u * w * .10]
    else: O = [e + m * w * .92 + u * w * .10, q(.75) + m * w * 1.0, q(.5) + m * w * 1.02, q(.28) + m * w * 1.12, X(1.10, .30), X(.84, -.50), X(.28, -.94)]; I = [q(.24) - m * w * 1.0, q(.5) - m * w * 1.02, q(.75) - m * w * .98, e - m * w * .92 + u * w * .10]
    top = X(-.52, -.86); F = [([top, X(-.72, -.2), I[0] + u * w * .1], [1.3, 1.5, .5])]          # the seam at the shoulder
    if naked: F = [([top, X(-.66, .1), q(.36) - m * w * .1, q(.50) + m * w * .3], [.8, 1.8, 1.3, .2]), ([O[3], q(.40) + m * w * .4, q(.34) - m * w * .1], [1.4, 1.5, .2]), ([I[3], q(.70) - m * w * .55, q(.56) - m * w * .4], [1.4, 1.3, .2]), ([q(.78) + m * w * .3, q(.62) + m * w * .28, q(.52) + m * w * .1], [.3, 1.1, .2])]
    else:
        for t, a in ((.90, .9), (.80, .75), (.68, .5)): F.append(([q(t) - m * w * .96, q(t - .05) - m * w * (.96 - a), q(t - .13) - m * w * (.96 - 1.7 * a)], np.array([1.7, 1.5, .2]) * g.uniform(.8, 1.2)))
        F += [([X(.2, .05), q(.26) + m * w * .34, q(.46) + m * w * .30], [.3, 1.9, .3]), ([X(-.42, .4), q(.34) - m * w * .3, q(.5) - m * w * .1], [.6, 1.5, .2]), ([q(.86) + m * w * .9, q(.76) + m * w * .45, q(.68) + m * w * .1], [1.5, 1.3, .2])]
    m_ = s.part([(*e_, 1) if n_ in (0,) else tuple(e_) for n_, e_ in enumerate(O)] + [(*top, 1), (*I[0], 1), *map(tuple, I[1:-1]), (*I[-1], 1)], tone, lw, F, .18, w * .5 * unit_, 0, H, keep=False, open=(1, 3), pattern=pattern, deco=deco); dk = O if (O[2] - I[1]) @ V3(-.62, .78) > 0 else I; sg = 1 if dk is O else -1
    f_ = lambda a, b: [q(t) + m * w * v for t, v in ((a, 1.3 * sg), (b, 1.3 * sg), (b, .45 * sg), ((a + b) / 2, .28 * sg), (a, .5 * sg))]; tones(s, m_, [(f_(.02, 1.1), .9), ([X(-1.1, -.3), X(-.5, -.3), q(.4) - m * w * .5, q(.4) - m * w * 1.2], .6)], k, .13 if naked else .08 + .5 * (tone or 0), H, 6.); s.done(m_); return m_


def bare_arm(s, H, wr, d, el, o, c, k, lw, tone=.10, slim=1., blouse=None):
    """Forearm in front, upper arm behind it, with their muscles. wr: the wrist, d: the direction of the forearm."""
    e, w0 = V3(*el), wr + d * 6; u = unit(e - o); n = V3(-d[1], d[0]); n = n if n @ (o - e) < 0 else -n; L = np.linalg.norm(w0 - e); p = lambda t, a: e + d * L * t + n * a * slim          # n: to the side of the point of the elbow
    if u @ d > .30:
        if blouse: blouse(o, e, u)
        q = sp([tuple(w0), tuple(w0 * .5 + e * .5), tuple(e), tuple(e * .5 + o * .5), tuple(o), tuple(o - u * 22)], 100); m = outside(o, u, c); W = lambda z: [(a, b * slim) for a, b in z]; ex = W([(0, 13), (.14, 15), (.28, 23), (.38, 21), (.46, 21), (.55, 21), (.66, 24), (.78, 30), (.88, 31), (1, 12)]); iv = W([(0, 13), (.14, 14), (.28, 20), (.38, 20), (.46, 21), (.56, 25), (.68, 28), (.78, 26), (.88, 27), (1, 12)]); a_, b_ = thick2(q, ex, iv)
        if (a_[70] - q[70]) @ m < 0: a_, b_ = thick2(q, iv, ex); a_, b_ = b_, a_
        soft_ = slim < .95; F = [([a_[42], q[40], b_[38] * .8 + q[38] * .2], [.8, 1.2, .2]), ([a_[32] * .6 + q[32] * .4, a_[22] * .5 + q[22] * .5, a_[12] * .4 + q[12] * .6], [.2, 1.2, .2])] + ([] if soft_ else [([a_[78], a_[72] * .6 + q[72] * .4, q[64]], [1., 1.7, .2]), ([b_[56], b_[62] * .5 + q[62] * .5, b_[72] * .4 + q[72] * .6], [.8, 1.4, .2]), ([a_[46], a_[43] * .7 + q[43] * .3, a_[38] * .8 + q[38] * .2], [1., 1.3, .2])]); m_ = s.part([(*a_[0], 1), *a_[6:-3:7], (*a_[-1], 1), (*b_[-1], 1), *b_[-4:4:-7], (*b_[0], 1)], tone, lw * .9, F, .18, 11 * k, 0, H, keep=False, open=(1, 3)); lo_ = a_ if (a_[50] - b_[50]) @ V3(-.62, .78) > 0 else b_; tones(s, m_, [(np.concatenate([lo_[3:97], (lo_ * .55 + q * .45)[3:97][::-1]]), .85)], k, .13, H, 5.); s.done(m_); return
    out = [p(1, 13), p(.8, 14.5), p(.55, 19), (p(.28, 24)), p(.08, 25), p(-.06, 21)]; inn = [p(-.11, 6), p(-.06, -14), p(.10, -23), p(.30, -25), p(.55, -19), p(.8, -14), p(1, -13)]
    F = [([p(.10, -22), p(.12, -10), p(.06, 0)], [1.4, 1.5, .2]), ([p(.22, 16), p(.45, 10), p(.72, 4)], [.3, 1.3, .2]), ([p(.02, 14), p(.06, 9), p(.01, 4)], [.3, 1.3, .3])]; m = s.part([(*out[0], 1), *map(tuple, out[1:]), *map(tuple, inn[:-1]), (*inn[-1], 1)], tone, lw * .9, F, .18, 11 * k, 0, H, keep=False, open=(1,)); low = 1 if n @ V3(-.62, .78) > 0 else -1; tones(s, m, [([p(t, a * low) for t, a in ((1, 14), (.5, 24), (0, 27), (-.1, 10), (.1, 9), (.5, 7), (1, 5))], .85)], k, .13, H, 5.); s.done(m)
    if blouse: blouse(o, e, u)
    upper(s, H, e, o, c, 27.5 * slim, k, lw * .9, tone, True)


def bends(sh, el, wr):
    """Which way the elbow bends: below 0 the forearm folds forward, as it does in life (the man looks along +x); above 0 it folds back, which only a far arm set akimbo may show. The sine of the angle at the elbow."""
    a, b = unit(V3(*el[:2]) - V3(*sh[:2])), unit(V3(*wr[:2]) - V3(*el[:2])); return float(a[0] * b[1] - a[1] * b[0])


def side(sh, wr, places, out, hand='fist'):
    """Of the two places for an elbow the one that a body allows: the near arm, and the hand with the reins, always fold forward; the far arm may stand akimbo when its hand is at his own side."""
    ok = [p for p in places if bends(sh, p, wr) < .02] if (out < 0 or hand == 'reins' or wr[0] - sh[0] > 70) and wr[1] > sh[1] + 40 else places          # a hand lifted beside the head may turn outwards
    return max(ok or places, key=lambda p: p[1] + .4 * out * p[0])


def check(s, sh, el, wr, out, hand, turn, slim=1.):
    """Says when an arm cannot be right: folded the wrong way, a part too long or too short beside the body, the wrist bent too far."""
    a, b = (float(np.linalg.norm(V3(*p[:2]) - V3(*q[:2]))) for p, q in ((el, sh), (wr, el))); z = bends(sh, el, wr); f = []
    up_ = wr[1] < el[1] - 60 and wr[0] < sh[0]          # the hand lifted at his own side, round a spear: the arm is turned outwards
    if z > .12 and (out < 0 or hand == 'reins') and not up_: f.append('elbow bends the wrong way (%.2f)' % z)
    if z > .12 and out > 0 and hand != 'reins' and wr[0] - sh[0] > 70: f.append('far elbow bends the wrong way (%.2f)' % z)
    if not 118 * slim < a < 200: f.append('upper arm %d (should be about 160)' % a)
    if not 104 * slim < b < 190: f.append('forearm %d (should be about 150)' % b)
    if abs(turn) > .95: f.append('wrist bent %d degrees' % math.degrees(turn))
    f and print('   ARM', s.name, 'near' if out < 0 else 'far', hand, 'wrist (%d, %d):' % tuple(wr[:2]), '; '.join(f), flush=True)


def elbow(sh, el, wr, out, hand='fist'):
    """Where the elbow lies: the given place, if an arm can reach it from the shoulder; else the place that fits both, outwards and down."""
    sh, el, wr = V3(*sh), V3(*el), V3(*wr); a, d = np.linalg.norm(el - sh), np.linalg.norm(wr - sh)
    if 80 <= a <= 194 and (el[0] - sh[0]) * out > -52: return el
    l1, l2 = 166., float(np.clip(np.linalg.norm(wr - el), 118, 158)); f = max(1., d / (l1 + l2 - 6)); l1, l2 = l1 * f, l2 * f
    if d < l1 - l2 + 6: l2 = l1 - d + 6 if l1 - d + 6 < 170 else l2
    x = (d * d + l1 * l1 - l2 * l2) / (2 * d + 1e-6); h = math.sqrt(max(l1 * l1 - x * x, 0)); u = (wr - sh) / (d + 1e-6); n = V3(-u[1], u[0]); return side(sh, wr, (sh + u * x + n * h, sh + u * x - n * h), out, hand)


def arm(s, H, ab, up, k, j, hand_, turn, sh, sg, dress, out=-1):
    """dress: naked, woman, mail, coat, pattern, lw, jewel, blouse. hand_: fist, reins, open, point; (fist, what it holds, half its thickness) when it holds a shaft: that lies between the fingers and the thumb; (open, what lies on it, 0)."""
    P = s.P; naked, woman, lw = dress['naked'], dress['woman'], dress['lw']; el, wr = V3(*j[0]), V3(*j[1]); sh = up(sh)[:2]; d = unit(wr - el); a_ = math.atan2(d[1], d[0]) + turn; what = hand_[0] if isinstance(hand_, tuple) else hand_; el = elbow(sh, el, wr, out, what); d = unit(wr - el); turn = (a_ - math.atan2(d[1], d[0]) + math.pi) % (2 * math.pi) - math.pi; check(s, sh, el, wr, out, what, turn, dress.get('slim', 1.)); t = a_ * sg; q, hold, half = hand_ if isinstance(hand_, tuple) else (hand_, None, 8 * k); c = ab(wr + V3(math.cos(a_), math.sin(a_)) * 34); lay = lambda m, D, lo, t: s.wash(m, D, lo, t * s.pale, .55, soften=3); skin = naked or woman and not dress['mail']; z = dict(k=(.243 if not dress.get('lady') else .20) * k, turn=t, flip=sg, lay=lay, bend=-turn * .5)
    if q == 'fist': _, cf = hands.grip(P, c, hold=hold, half=half, cuff=not skin, **z)
    elif q == 'reins':
        _, cf, e = hands.reins(P, c, cuff=not naked, **z); e = V3(*e); e = sp([e + (0, -16 * k), e + (3 * sg * k, 14 * k), e + (-3 * sg * k, 46 * k), e + (7 * sg * k, 78 * k)], 40); r = 4.2 * k ** .5; band(P, e, r, 13, 1.1, lw=1.); P.ink(); m = P.inside(np.concatenate([e + (r, 0), (e - (r, 0))[::-1]])); s.wash(m, None, .1, .05); s.done(m)          # the end of the reins hangs out of the fist
    else: cf = (hands.pointing if q == 'point' else hands.openhand)(P, c, cuff=not skin, **z, **({'hold': hold} if hold and q == 'open' else {}))[1]
    mid = V3(*up((-4, -760))[:2]); sh = V3(*sh)
    if not skin:
        w = (29 if not dress['mail'] else 32) * (.76 if dress.get('lady') else 1); e2, o2, c2 = (V3(*ab(q)) for q in (el, sh, mid)); hands.sleeve(s, cf, tuple(e2), tuple(o2), w * k, dress['coat'] or 0, lw * .9, upper=lambda: upper(s, P, e2, o2, c2, w * k * 1.04, k, lw * .9, dress['coat'] or 0, False, dress['pattern']), **({'pattern': dress['pattern']} if dress['pattern'] else {})); return
    w_ = dress.get('slim', 1.); n = V3(-d[1], d[0])
    if woman or dress['jewel']: [H.b([wr - d * (4 + 8 * i) + n * (15 + i) * w_, wr - d * (1 + 8 * i), wr - d * (4 + 8 * i) - n * (15 + i) * w_], [1.2, 2.2 if i % 2 else 1.5, 1.2], dry=0.) for i in range(5 if woman else 1)]
    P.ink(); H.ink()
    def blouse(o, e, u):
        m_ = o + (e - o) * .56; v = V3(-u[1], u[0]); upper(s, H, m_, o, mid, 29 * w_ if dress.get('lady') else 26, k, lw * .9, dress['coat'], False, deco=lambda: band(H, [tuple(m_ - v * 26 * w_ - u * 4), tuple(m_ - u * 2), tuple(m_ + v * 26 * w_ - u * 4)], 4, 8, m='leaf'))
    bare_arm(s, H, wr, d, el, sh, mid, k, lw, slim=w_, blouse=blouse if woman else None)


# ---------------------------------------------------------------- trunk
def shape(woman):
    """From the neck round the near side to the waist and up again."""
    if woman: return [(-18, -848), (-32, -828), (-56, -806), (-70, -768), (-66, -720), (-62, -686), (-50, -642), (-42, -612), (-46, -588, 1), (2, -578), (48, -588, 1), (44, -612), (52, -644), (66, -688), (64, -730), (62, -772), (50, -808), (28, -830), (20, -848)]
    return [(-28, -850), (-48, -832), (-78, -814), (-96, -780), (-94, -716), (-80, -650), (-64, -590), (-62, -536, 1), (2, -525), (64, -536, 1), (67, -590), (82, -650), (94, -704), (90, -780), (72, -814), (46, -832), (32, -850)]


def bare(s, H, up, k, lw, tone=.10, jewel=True, age=0, child=False):
    """Breast, ribs and belly without cloth."""
    fold = lambda *q: [up(p) for p in q]; o = [up(p) for p in shape(False)]
    F = [(fold((-6, -820), (-40, -816), (-84, -806)), [1.6, 1.8, .2]), (fold((20, -820), (48, -818), (78, -806)), [1.5, 1.6, .2]), (fold((-14, -812), (-46, -806), (-74, -798)), [.2, .9, .2]), (fold((2, -816), (8, -808), (15, -816)), [.4, 1.4, .4]), (fold((8, -796), (6, -752), (8, -712)), [.2, 1.3, .3])]
    F += [(fold((-84, -744), (-70, -708), (-36, -694), (0, -706)), [.8, 2.2, 1.9, .3]), (fold((84, -742), (72, -708), (44, -694), (14, -706)), [.6, 1.7, 1.6, .3]), (fold((-24, -664), (-40, -646), (-50, -620)), [.2, 1.1, .2]), (fold((36, -664), (50, -646), (58, -622)), [.2, 1., .2]), (fold((8, -676), (9, -630), (8, -592)), [.2, 1.2, .3]), (fold((-68, -574), (-46, -556), (-36, -536)), [.4, 1.6, .5]), (fold((66, -574), (48, -556), (42, -538)), [.4, 1.5, .5])]
    F += [(fold((-84 + 2 * i, -676 + 20 * i), (-72 + 2 * i, -668 + 20 * i), (-60 + 3 * i, -670 + 20 * i)), [.3, 1.4, .2]) for i in range(4)] + [(fold((82 - 2 * i, -672 + 20 * i), (74 - 2 * i, -666 + 20 * i), (66 - 2 * i, -668 + 20 * i)), [.3, 1.2, .2]) for i in range(3)] + [(fold((-26, -632 + 26 * i), (-8, -627 + 26 * i), (4, -630 + 26 * i)), [.2, 1.1, .2]) for i in range(2)] + [(fold((14, -630 + 26 * i), (26, -627 + 26 * i), (38, -631 + 26 * i)), [.2, 1., .2]) for i in range(2)]
    if child: F = [(fold((-6, -820), (-40, -816), (-74, -808)), [1., 1.2, .2]), (fold((20, -820), (46, -818), (68, -808)), [1., 1.1, .2]), (fold((-56, -716), (-36, -704), (-14, -708)), [.2, 1.2, .2]), (fold((56, -716), (40, -704), (22, -708)), [.2, 1.1, .2]), (fold((-60, -570), (-44, -552), (-34, -536)), [.3, 1.3, .3])]
    if age: F += [(fold((-30, -590 + 9 * i), (6, -582 + 9 * i), (40, -589 + 9 * i)), [.2, 1.1, .2]) for i in range(3)]
    H.b([up((3, -578)), up((8, -568)), up((13, -578))], [.6, 2.2, .6], dry=0.); H.f([up((8, -578)), up((8, -572))], 2.4, n=4); [H.f([up((x - 1.4, -722)), up((x + 1.4, -722))], 2.4, n=5) for x in (-46, 50)]
    if jewel: H.pearls([up((-30, -838)), up((-14, -790)), up((10, -768)), up((32, -788)), up((36, -838))], 3.6); H.ink()
    m = s.part(o, tone, lw, F, .18, 20 * k, 0, H, keep=False); z = lambda *q: [up(p) for p in q]
    if child: tones(s, m, [(z((-100, -760), (-60, -720), (-52, -640), (-60, -536), (-100, -536)), .8), (z((-40, -850), (40, -850), (22, -822), (-10, -820)), .8)], k, .13, H, 9.); s.done(m); return m
    tones(s, m, [(z((-100, -760), (-70, -712), (-36, -698), (2, -708), (0, -690), (-36, -676), (-60, -640), (-70, -536), (-60, -536), (-100, -640)), .95), (z((14, -706), (46, -696), (80, -712), (78, -690), (50, -676), (30, -668), (14, -684)), .7), (z((-52, -636), (-30, -660), (2, -676), (2, -580), (-20, -540), (-60, -536)), .5), (z((-4, -800), (12, -800), (12, -710), (-6, -712)), .55), (z((-40, -850), (40, -850), (22, -822), (-10, -820)), .9)], k, .15, H, 7.); s.done(m); return m


def coat(s, H, up, k, lw, tone, pattern=None, woman=False, belt=False, mail=False, studs=False, cords=False, plain=False, collar=True, seed=3):
    """A coat on the chest: collar, crossed front with its edging, cords or ties, folds that run from the armpits and gather over the sash."""
    g = np.random.RandomState(seed + 5); fold = lambda *q: [up(p) for p in q]; o = [up(p) for p in shape(woman)]; w = .82 if woman else 1.; n_ = lambda a: g.normal() * a; F = []
    if woman and not mail: F += [(fold((-58, -704), (-40, -676), (-8, -680)), [.4, 1.8, .3]), (fold((62, -702), (44, -676), (14, -680)), [.4, 1.7, .3]), (fold((-58, -760), (-44, -742), (-36, -716)), [.2, 1.2, .2])] + [(fold((x, -588), (x * .96, -604), (x * .9 + n_(3), -622 - g.uniform(0, 16))), [1.5, 1.2, .2]) for x in (-34, -18, 0, 18, 34)]
    if not mail and not woman:
        F += [(fold((-90 * w, -728 + 9 * i), (-66 * w + 6 * i, -712 + 15 * i + n_(3)), (-34 * w + 9 * i + n_(4), -712 + 20 * i)), np.array([1.9, 1.7, .2]) * g.uniform(.6, 1.15)) for i in range(4)] + [(fold((90 * w, -730 + 9 * i), (72 * w - 5 * i, -716 + 14 * i + n_(3)), (50 * w - 6 * i, -716 + 20 * i)), np.array([1.6, 1.5, .2]) * g.uniform(.6, 1.1)) for i in range(3)]
        F += [(fold((-79 * w + 3 * i, -640 + 26 * i), (-66 * w, -618 + 25 * i), (-36 * w + n_(5), -606 + 20 * i)), np.array([.7, 1.8, .2]) * g.uniform(.7, 1.2)) for i in range(3)] + [(fold((79 * w - 3 * i, -636 + 26 * i), (66 * w, -614 + 24 * i), (44 * w + n_(4), -604 + 19 * i)), np.array([.6, 1.5, .2]) * g.uniform(.7, 1.1)) for i in range(3)]
        F += [(fold((x * w, -536 + 6 * (1 - (x / 70) ** 2)), (x * w * .98 + n_(3), -562 - g.uniform(0, 12)), (x * w * .9 + n_(5), -590 - g.uniform(0, 44))), np.array([2.2, 1.5, .2]) * g.uniform(.6, 1.15)) for x in np.linspace(-62, 62, 11)]
        F += [(fold((-70 * w, -800), (-60 * w, -780), (-62 * w, -752)), [.3, 1.5, .2]), (fold((66 * w, -802), (58 * w, -780), (60 * w, -756)), [.3, 1.4, .2])]
    cross = [(30, -842), (30, -790), (4, -700), (-32, -620), (-58, -548)] if not woman else [(26, -838), (18, -790), (-6, -720), (-34, -640), (-50, -560)]; strap = [(-70, -816), (-24, -736), (30, -634), (64, -540)]
    def deco():
        if woman: H.pearls([up((-16, -838)), up((-6, -808)), up((6, -796)), up((18, -808)), up((22, -838))], 3.2); H.ink()
        elif collar: q = fold((-32, -846), (-22, -828), (4, -814), (28, -826), (36, -846)); band(H, q, 7.5, 9, m='dots' if False else 'stud', lw=1.3); H.ink(); m_ = H.inside(np.concatenate([sp(q, 40) + (0, 8), (sp(q, 40) - (0, 8))[::-1]])); np.maximum(s.B.cover, m_.astype(f4), out=s.B.cover)
        if belt: q = fold(*strap); band(H, q, 10, 16, m='flower', lw=1.5); H.ink(); m_ = H.inside(np.concatenate([sp(q, 40) + (10, -4), (sp(q, 40) - (10, -4))[::-1]])); s.wash(m_, None, .1, .05); np.maximum(s.B.cover, m_.astype(f4), out=s.B.cover)
        elif not mail and not studs and not woman:
            if plain: H.b(fold(*cross), [1., 2., 1.8, 1.2], dry=.4)
            else: q = fold(*cross); band(H, q, 7, 11, m='leaf', lw=1.3); H.ink(); m_ = H.inside(np.concatenate([sp(q, 40) + (7, 0), (sp(q, 40) - (7, 0))[::-1]])); np.maximum(s.B.cover, m_.astype(f4) * .85, out=s.B.cover)
            if not cords:          # the ribbons that tie the front under the arm
                for y in (-690, -640): x = np.interp(y, (-790, -700, -620, -548), (30, 4, -32, -58)) - 12; [H.b([up((x, y)), up((x - 8, y + 16 + 4 * i)), up((x - 5 - 9 * i, y + 34 + 6 * i))], [2., 2.6, 1.2], dry=.2) for i in range(2)]; H.f([up((x - 2, y - 2)), up((x + 2, y + 2))], 3.4, n=5)
        if cords:
            for i in range(9):
                y = -778 + 26 * i; xm = np.interp(y, (-816, -736, -634, -540), (-70, -24, 30, 64)) if belt else np.interp(y, (-842, -790, -700, -620, -548), (30, 30, 4, -32, -58)); e = np.interp(y, (-800, -700, -560), (80, 80, 58)) * w; gap = 16 if belt else 13
                for x0, x1 in ((max(-e, xm - 72), xm - gap), (xm + gap, min(xm + 72, e))):
                    n = int((x1 - x0) / 7)
                    if n < 2: continue
                    y_ = lambda x: y + 7 * (1 - (x / 90) ** 2)          # they lie round the chest
                    for j in range(n): x = x0 + (x1 - x0) * j / n; H.f([up((x, y_(x) + 3.4)), up((x + 2.4, y_(x) - 1)), up((x + 5, y_(x) + 1)), up((x + 7.4, y_(x) - 3.4))], [.5, 1.8, 1.8, .4], n=8)
                    x = x0 - 4 if x1 < xm else x1 + 4; a = np.linspace(0, 6.3, 12); H.f([up((x + 4 * math.cos(t), y_(x) + 4 * math.sin(t))) for t in a], 1.4, n=16)
        if studs:
            for i in range(12):
                for j in range(-5, 6): x = 18 * j + 9 * (i % 2); y = -806 + 24 * i + 7 * (1 - (x / 90) ** 2); abs(x) < 84 - i * 1.2 and H.f([up((x - .6, y)), up((x + .6, y))], 2.5, n=4)
            for x in (-60, -20, 20, 58): H.f(fold((x, -804), (x * 1.06, -680), (x * .9, -545)), [.4, 1.1, .4], n=20)
        if mail: H.rings([p[:2] for p in o], [o[1][:2], o[4][:2], o[7][:2]], [o[-2][:2], o[-5][:2], o[-8][:2]], 7.5, None, 1.)
    m = s.part(o, tone, lw, F, .20, 24 * k, 0, H, pattern=pattern, deco=deco, keep=False); z = lambda *q: [up(p) for p in q]
    if woman: tones(s, m, [(z((-76, -750), (-54, -700), (-10, -678), (-36, -650), (-34, -590), (-60, -590)), .85), (z((66, -716), (40, -680), (14, -680), (36, -656), (36, -590), (56, -590)), .6), (z((-30, -850), (30, -850), (22, -816), (-14, -812)), .6)], k, .10 + .55 * (tone or 0), H); s.done(m); return m
    tones(s, m, [(z((-110, -760), (-64, -716), (-20, -704), (-40, -680), (-58, -620), (-34, -590), (-46, -536), (-80, -536), (-110, -660)), .95), (z((96, -734), (60, -712), (40, -700), (62, -676), (72, -620), (60, -560), (74, -536), (96, -640)), .55), (z((-20, -600), (10, -640), (34, -590), (30, -536), (-16, -536)), .5), (z((-40, -850), (40, -850), (30, -812), (-20, -808)), .7)], k, .10 + .55 * (tone or 0), H); s.done(m); return m


# ---------------------------------------------------------------- legs
def leg(s, H, hip, knee, foot, k, lw, tone, naked):
    """Thigh, knee, calf and ankle, turned a little to us. The shin is nearly straight, the calf swells behind it, the knee has its cap."""
    hip, kn, an = V3(*hip), V3(*knee), V3(foot[0] + 2, foot[1] - 30); g = s.g; u, v = unit(kn - hip), unit(an - kn); q = np.concatenate([hip + (kn - hip) * np.linspace(0, 1, 60)[:, None], kn + (an - kn) * np.linspace(0, 1, 61)[1:, None]]); q = nd.gaussian_filter1d(q, 4, axis=0, mode='nearest'); c = 1. if naked else 1.04
    a = [(0, 48), (.18, 47), (.34, 38), (.44, 28), (.49, 30), (.53, 27), (.60, 22), (.74, 19), (.90, 13), (1, 14)]; b = [(0, 50), (.18, 45), (.36, 33), (.46, 25), (.54, 24), (.61, 35), (.68, 38), (.78, 28), (.90, 14), (1, 15)]
    if not naked: a = [(t, w * (c if t < .9 else 1.25)) for t, w in a]; b = [(t, w * (c if t < .9 else 1.25)) for t, w in b]
    A, B_ = thick2(q, a, b); n = V3(v[1], -v[0]); X = lambda x, y: kn + n * x + v * y
    F = [([X(16, -22), X(25, -6), X(22, 12), X(10, 20)], [.3, 1.8, 1.5, .2]), ([X(-6, -14), X(-10, 2), X(-4, 14)], [.2, 1.3, .2]), ([X(12, 28), X(12, 70), X(8, 130)], [.3, 1.3, .2]), ([B_[88], B_[84] * .7 + A[84] * .3, B_[74] * .62 + A[74] * .38], [.4, 1.8, .3])] if naked else [([X(20, -20), X(8, -8), X(-14, -10)], [1.4, 1.5, .2]), ([X(-22, 6), X(-4, 10), X(14, 2)], [1.4, 1.5, .2])]
    if naked: F += [([hip * .5 + kn * .5 + n * 10 - u * 40, hip * .3 + kn * .7 + n * 14, kn - u * 34 + n * 8], [.2, 1.5, .2]), ([an + (-3, 2), an + (4, -4), an + (9, 3), an + (3, 8)], [.8, 1.5, 1.3, .4]), ([B_[118], B_[112] * .8 + A[112] * .2], [.6, 1.])]
    else: F += [([B_[j] if i % 2 else A[j], (A[j] + B_[j]) / 2 + v * (7 + g.normal() * 2), (A[j] if i % 2 else B_[j]) * .8 + (B_[j] if i % 2 else A[j]) * .2 - v * 2], np.array([1.5, 1.4, .2]) * g.uniform(.7, 1.2)) for i, j in enumerate((84, 93, 100, 106, 111, 116))]
    m = s.part([(*A[0], 1), *A[8:-4:7], (*A[-1], 1), (*B_[-1], 1), *B_[-5:7:-7], (*B_[0], 1)], tone, lw, F, .20, 13 * k, 0, H, keep=False, open=(1, 3)); tones(s, m, [(np.concatenate([B_[4:118], (B_ * .58 + A * .42)[4:118][::-1]]), .85), ([X(24, 14), X(4, 24), X(-20, 10), X(-16, 40), X(10, 44)], .7)], k, .14 if naked else .10 + .4 * tone, H, 5.); s.done(m)


def under(s, x, y, w, a=.34):
    """The weight on the ground: a small dark wash under a foot or a seat."""
    e = np.clip(1 - np.hypot((s.x - x) / w, (s.y - y) / max(5., w * .13)), 0, 1); e = e * e * (3 - 2 * e); s.B.ink((0, s.B.H, 0, s.B.W), np.clip(e * a * s.pale * (1 + .3 * s.N[1]) * (1 - s.B.cover), 0, 1).astype(f4), .85)
