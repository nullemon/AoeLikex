"""The kit of the story drawings: people, animals, houses and land that are drawn by hand once, stroke by stroke, and set together anew for every paragraph.
Every person is shown from the side, as painters in India did. The brush is brush.py, the strokes are those of hand.py.
    import storykit as kit; s = kit.Scene('haldighati_story_1'); ...; s.save(folder)      the drawings themselves: story_drawings.py
Points: 1640 x 1440. The light comes from the upper right. What stands in front is drawn first, everything later keeps clear of it."""
import json, math, os
import numpy as np
from scipy import ndimage as nd
import brush, hand, storybody as body
from hand import Hand, sp, unit, band, tassel, fingers
from ink import f4, g1, soft, V3
HERE = os.path.dirname(os.path.abspath(__file__)); L = unit(V3(.62, -.78))


def press(n, g):
    """The pressure of the hand along one stroke: it goes down soon, then lifts to a dry, thin end."""
    t = np.linspace(0, 1, n); a = g.uniform(.22, .42); return .52 + .78 * np.exp(-((t - a) / np.where(t < a, .20, .36)) ** 2)


def thick(q, w):
    """The outline of a limb along q with half widths w."""
    t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.stack([-t[:, 1], t[:, 0]], 1); w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(w)), w)[:, None]; return q + n * w, q - n * w


class Scene:
    def __init__(s, name, seed=1, W=1640, H=1440, u=float(os.environ.get('OVER', 1.25))):
        s.name, s.W, s.H, s.u = name, W, H, u; s.B = B = brush.Board(int(W * u), int(H * u), u, seed); B.cover = np.zeros((B.H, B.W), f4); s.P = Hand(B, (0, 0), u, seed + 4); s.g = s.P.g; s.N = [B.field(22, seed), B.field(70, seed + 50), B.field(48, seed + 9)]; s.y, s.x = np.mgrid[0:B.H, 0:B.W].astype(f4) / u; s.pale = 1.
    def at(s, x, y, k=1., turn=0., flip=False, seed=2): return Hand(s.B, V3(x, y) * s.u, k * s.u, seed, turn, flip)
    def done(s, *m):
        s.P.ink()
        for q in m: np.maximum(s.B.cover, g1(nd.binary_erosion(q).astype(f4), .5), out=s.B.cover)
    # ---- washes: only where they are needed
    def wash(s, m, D=None, lo=.4, tone=.2, t=.6, colour=False, rim=.45, soften=5., wet=0.):
        ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0))
        if not len(ys): return
        u = s.u; e = int(8 * u); y0, y1, x0, x1 = max(ys[0] - e, 0), min(ys[-1] + e, s.B.H), max(xs[0] - e, 0), min(xs[-1] + e, s.B.W); c = np.s_[y0:y1, x0:x1]; k = m[c]; N, M, F = (q[c] for q in s.N); inside = np.clip(1 - nd.distance_transform_edt(~k) / (1.3 * u), 0, 1)
        q = (np.ones(k.shape, f4) if D is None else g1(np.where(k, D[c], 0).astype(f4), soften * u) / (g1(k.astype(f4), soften * u) + .02)) - lo + .035 * N + .02 * M; hard = np.clip(q * 90 / u + .5, 0, 1); wet = soft(q / .22 + .5); f = np.clip(.5 + .9 * F + wet, 0, 1); a = (hard * (1 - f) + wet * f) * inside; b = hard * inside > .5; de = nd.distance_transform_edt(b); r = np.exp(-(de / (2. * u)) ** 1.4) * b * (1 - .75 * f)
        a = np.clip(a * tone * (1 + rim * r + .13 * M + .07 * N) * (1 + .045 * s.B.grain[c]), 0, 1).astype(f4)
        if colour: a = a * (1 - s.B.cover[c]); s.B.Y[c] = np.maximum(s.B.Y[c], a); T = s.B.T[c]; T[:] = np.where((a > .04) & (T > 1.5), t, T); return
        s.B.ink((y0, y1, x0, x1), a, (t + .1 * np.clip(de / (60 * u), 0, 1)).astype(f4))
    def dark(s, m, w):
        """The side of a form that is turned away from the light, w wide."""
        d = np.round(L * w * s.u).astype(int); o = np.roll(np.roll(m, -d[1], 0), -d[0], 1); return g1((m & ~np.roll(np.roll(m, d[1], 0), d[0], 1)).astype(f4), w * .45 * s.u) if w else o
    # ---- a piece of a figure: outline with pressure, base tone, shadow, folds
    def part(s, pts, tone=0., line=3., folds=(), shade=.2, w=26, saffron=0., H=None, dry=.4, t=.6, keep=True, tone2=None, lines=True, open=(), deco=None, pattern=None):
        """pts: the outline; a third number makes a corner. folds: (path, width). line: half width of the contour on the side of the shadow."""
        H = H or s.P; p = [tuple(q) for q in pts]; c = [i for i, q in enumerate(p) if len(q) > 2]; xy = [q[:2] for q in p]
        if c: i0 = c[0]; xy = xy[i0:] + xy[:i0]; c = [i - i0 for i in c] + [len(p)]; seg = [sp((xy + xy[:1])[a:b + 1], max(12, 14 * (b - a))) for a, b in zip(c, c[1:])]
        else: q = sp(xy[-2:] + xy + xy[:3], 40 * len(xy)); n = len(q); d = np.linalg.norm(q - V3(*xy[0]), axis=1); a = int(np.argmin(d[:n // 2])); b = n // 2 + int(np.argmin(d[n // 2:])); q = q[a:b + 1]; k = int(np.argmin(q @ V3(-.5, .8))); q = np.concatenate([q[k:], q[:k + 1]]); seg = [q[:len(q) // 2 + 1], q[len(q) // 2:]]
        full = np.concatenate(seg); m = H.inside(full); R = H.to(full); turn = np.sign(np.sum(R[:, 0] * np.roll(R[:, 1], -1) - np.roll(R[:, 0], -1) * R[:, 1]))
        if deco: deco(); s.P.ink(); H.ink()
        if pattern: s.sprigs(m, *pattern)
        if lines:
            for i_, q in enumerate(seg):
                if i_ in open: continue
                r = H.to(q); d = np.gradient(r, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; n = np.stack([d[:, 1], -d[:, 0]], 1) * turn; k = np.clip(.5 - .5 * n @ L, 0, 1); k = nd.gaussian_filter1d(.34 + .95 * k ** 1.3, max(1, len(q) / 14), mode='nearest') * press(len(r), s.g); s.B.stroke(r, 1.3 * line * k, .93 * s.pale, dry=dry * s.g.uniform(.9, 1.6), ends=(.10, .34), dt=.003)
        for q, k in folds: H.b(q, np.asarray(k, float), dry=s.g.uniform(.45, .85), ends=(.12, .55), tone=.93 * s.pale)
        if tone: s.wash(m, None, .1, tone * s.pale, t)
        if shade: D = s.dark(m, w); s.wash(m, D, .30, shade * s.pale, t + .05); s.wash(m, D, .62, (tone2 or shade * 1.25) * s.pale, t + .1)
        if saffron: s.wash(m, None, .1, saffron, t + .28, colour=True, rim=.25)
        if keep: s.done(m)
        return m
    def limb(s, joints, wd, tone=0., line=3., wrinkles=5, **k):
        """A sleeve or a leg through shoulder, elbow, wrist, with the folds at the bend."""
        q = sp(joints, 60); a, b = thick(q, wd); f = []; g = s.g; J = V3(*joints[1]) if len(joints) > 2 else q[30]; j = int(np.argmin(np.linalg.norm(q - J, axis=1)))
        if len(joints) > 2: z1, z2 = unit(q[max(j - 9, 0)] - q[0]), unit(q[59] - q[min(j + 9, 59)]); inner = a if z1[0] * z2[1] - z1[1] * z2[0] > 0 else b; outer = b if inner is a else a
        else: inner, outer = a, b
        for i in range(wrinkles):
            t = int(np.clip(j + (i - wrinkles / 2 + .5) * 26 / wrinkles + g.normal() * 1.5, 5, 55)); far = int(np.clip(t + (t - j) * .9 + g.normal() * 3, 2, 57)); p, e = inner[t], outer[far]; z = g.uniform(.4, .8); c = p + (e - p) * z * .5 + unit(q[min(far + 1, 59)] - q[max(far - 1, 0)]) * (5 if far > j else -5); f.append(([p, c, p + (e - p) * z], np.array([1.5, 1.7, .3]) * line / 3 * g.uniform(.7, 1.2)))
        n0 = unit(q[0] - q[3]) * wd[0] * .75; k.setdefault('open', (3,))
        return s.part([(*a[0], 1), *a[8:-6:8], (*a[-1], 1), (*b[-1], 1), *b[-8:6:-8], (*b[0], 1), tuple(q[0] + n0)], tone, line, f, **k)
    def folds(s, a, b, n, w=1.6, bend=.0, lo=.1, hi=1.):
        """Falling folds between the lines a (above) and b (below)."""
        a, b = sp(a, 100), sp(b, 100); g = s.g; o = []
        for i in range(n): t = int(np.clip((i + g.uniform(.2, .8)) / n * 99, 1, 98)); c0, c1 = (lo + g.uniform(0, .06), g.uniform(.45, .95) * hi) if i % 3 else (g.uniform(.35, .6), hi); p, q = a[t], b[t]; n_ = V3(-(q - p)[1], (q - p)[0]) * g.uniform(-.03, .03) + V3(bend, 0); o.append(([p + (q - p) * c0, p + (q - p) * (c0 + c1) / 2 + n_, p + (q - p) * c1], np.array([.5, 1.7, 1.2, .3]) * w * g.uniform(.5, 1.4)))
        return o
    def sprigs(s, m, d=46, k=1., tone=.8):
        """Small flowers printed on a cloth, row by row, every second row moved."""
        ys, xs = np.flatnonzero(m.any(1)) / s.u, np.flatnonzero(m.any(0)) / s.u; P, g = s.P, s.g; P.ink()
        for i, y in enumerate(np.arange(ys[0] + d * .4, ys[-1], d * .8)):
            for x in np.arange(xs[0] + d * (.3 + .5 * (i % 2)), xs[-1], d):
                c = V3(x, y) + g.normal(size=2) * 2; e = c * s.u
                if not (0 <= e[0] < s.B.W and 0 <= e[1] < s.B.H and m[int(e[1]), int(e[0])]): continue
                P.f([c + (0, 8 * k), c + (1, 2 * k)], .8 * k, n=6); [P.f([c, c + V3(math.cos(q), math.sin(q)) * 4 * k + (0, -1), c + V3(math.cos(q), math.sin(q)) * 7.5 * k], [.5 * k, 1.7 * k, .2], n=7, wob=.03) for q in (-2.8, -2.2, -1.57, -.95, -.35)]; [P.f([c + (0, 5 * k), c + (z * 4 * k, 3 * k), c + (z * 6 * k, 5 * k)], [.4 * k, 1.1 * k, .1], n=6, wob=.03) for z in (-1, 1)]
        P.ink(tone=tone * s.pale)

    def pleats(s, H, waist, hem, n=13, tone=.03, line=3., shade=.22, border='leaf', pattern=None, saffron=0., bell=.16, short=0., side=(), seed=1):
        """A skirt of much cloth: every fold is one stroke from the hem upwards, ends in a dent of the hem and has its own shade beside it. waist, hem: from the left to the right; bell: how far the sides swing out."""
        g = np.random.RandomState(seed); a, b = sp(waist, 200), sp(hem, 200); k = H.k / s.u; t = np.clip((np.arange(n) + .5 + g.uniform(-.24, .24, n)) / n, .03, .97); t = np.sort(t); w = np.linalg.norm(b[-1] - b[0]) / n; at_ = lambda c, x: V3(np.interp(x, np.linspace(0, 1, 200), c[:, 0]), np.interp(x, np.linspace(0, 1, 200), c[:, 1])); x = np.linspace(0, 1, 200); e = np.r_[0, t, 1]; dent = np.min(np.abs(x[:, None] - t[None]) * n, 1); hm = b + np.stack([0 * x, w * .30 * np.clip(dent, 0, .5) * 1.4 - w * .06], 1)
        l0, l1 = V3(*waist[0]), hm[0]; r0, r1 = V3(*waist[-1]), hm[-1]; sw = np.linalg.norm(l1 - l0) * bell; sl = side or ([tuple(l0 * .55 + l1 * .45 + (-sw * .35, 0))], [tuple(r0 * .45 + r1 * .55 + (sw * .35, 0))])
        o = [(*l0, 1), *sl[0], (*l1, 1), *hm[8:-8:8], (*r1, 1), *sl[1], (*r0, 1), *a[-30:20:-40]]; F, T = [], np.zeros_like(s.B.A)
        for i, x_ in enumerate(t):
            p, q = at_(a, .5 + (x_ - .5) * .94), at_(hm, x_); m = p * .5 + q * .5 + V3((x_ - .5) * sw * .9, 0) + g.normal(size=2) * w * .05; full = sp([p, m, q], 40); c = 0 if i % 2 else g.uniform(.18, .5); c1 = 1. if i % 3 else g.uniform(.86, 1.); d = full[int(c * 39):max(int(c * 39) + 8, int(c1 * 39) + 1)]; F.append((d[::-1][::max(1, len(d) // 7)], np.array([1.2, 2.3, 1.7, .9, .25]) * line / 3. * g.uniform(.6, 1.35)))
            ww = w * g.uniform(.34, .62); T_ = H.inside(np.concatenate([full[4:], (full + np.stack([-ww * np.linspace(.15, 1, 40), 0 * full[:, 0]], 1))[:3:-1]])); np.maximum(T, g1(T_.astype(f4), 2.2 * k * s.u) * g.uniform(.45, .95), out=T)
        for i in range(n): x_ = g.uniform(.04, .96); p = at_(a, x_); d = at_(hm, x_) - p; l = g.uniform(.06, .16); F.append(([p + d * .01, p + d * l * .5 + (g.normal() * 2, 0), p + d * l], np.array([1.7, 1.1, .2]) * line / 3. * g.uniform(.6, 1.1)))
        m = s.part(o, tone, line, F, 0, 0, saffron, H, keep=False, pattern=pattern, deco=(lambda: band(H, [tuple(p + (0, -11)) for p in hm[4:-4:12]], 7, 12, m=border)) if border else None); D = np.maximum(T, s.dark(m, 26 * k) * .8); s.wash(m, D, .34, shade * s.pale * .8, .65, soften=2.); s.wash(m, D, .66, shade * 1.2 * s.pale, .7, soften=2.); s.done(m); return m
    def braids(s, m, x0, x1, y0, y1, n, mid=None):
        """Rows of braided cord across the chest, with a loop at each end."""
        P = s.P
        for i in range(n):
            t = i / max(1, n - 1); y = y0 + (y1 - y0) * t; a, b = (np.interp(t, np.linspace(0, 1, len(z)), z) for z in (x0, x1)); c = int((b - a) / 6)
            for j in range(c): p = V3(a + (b - a) * j / c, y + 4 * math.sin(3 * j / c)); P.f([p + (0, 3), p + (2, -1), p + (4.2, 1), p + (6.4, -3)], [.5, 1.7, 1.7, .4], n=8, wob=.03)
            for x in (a - 4, b + 4): e = np.linspace(0, 6.3, 14); P.f(np.stack([x + 4 * np.cos(e), y + 4 * np.sin(e)], 1), 1.4, raw=True)
        P.ink()
    # ---- heads, all in the points of hand.pratap (1100 x 1300)
    def pratap(s, neck, k=.2, turn=0., flip=False, helmet=True, seed=2, grey=False):
        """Maharana Pratap (grey: in his later years); neck: where the throat meets the pearls."""
        H = s.at(0, 0, k, turn, flip, seed); H.o = V3(*neck) * s.u - V3(680, 1140) @ H.M.T * H.k; hand.pratap(H, helmet, grey); H.ink(); s.done(*hand.tones(H, s.B, helmet)); return H
    def head(s, neck, k=.2, turn=0., flip=False, hat='mughal', moustache='down', beard=None, age=0, nose=0., mouth=0., seed=3, saffron=0., tone=0., look=0., face=None):
        """Any other man (hat: mughal, wound, helmet, bare; beard: None, short, full; age 1: white hair), a woman (hat='veil') or a child (hat='child'). face: what makes this face his own, each from -1 to 1: nose (length), hook, brow, chin, jaw, lip, eye (size), thick (eyebrows), mature (lines), skin (light, dark), shut (1: the eye is closed for ever), helm (1: a steel cap over the veil), mask (1: a veil across the face below the eyes); what is not given comes from seed."""
        ch = dict(zip(('nose', 'hook', 'brow', 'chin', 'jaw', 'lip', 'eye', 'thick', 'mature', 'skin'), np.random.RandomState(seed * 13 + 5).uniform(-1, 1, 10))); ch.update(face or {}); H = s.at(0, 0, k, turn, flip, seed); H.o = V3(*neck) * s.u - V3(680, 1120) @ H.M.T * H.k; w_ = 1.7 * np.clip(.24 / k, 1, 1.7) ** .6; g = H.g; young = hat in ('child', 'veil'); b = lambda p, w, **z: H.b(p, np.asarray(w, float) * w_, **{'tone': .93 * s.pale, **z}); f = lambda p, w=.8, **z: H.f(p, np.asarray(w, float) * w_, **z); hair = .34 if age else .93
        # hat first, the face below it
        if ch.get('mask'):          # a veil across the face, below the eyes
            s.part([(520, 640, 1), (610, 716), (740, 740), (870, 716), (926, 742, 1), (968, 800), (972, 900), (990, 1060), (1016, 1240), (1030, 1420, 1), (930, 1476), (800, 1500), (660, 1470), (560, 1430, 1), (548, 1200), (524, 960), (500, 780)], .02, 2.6 * w_ * k * 3.2, [([(560, 700), (590, 960), (610, 1420)], [.4, 1.8, .5]), ([(630, 744), (680, 1000), (690, 1450)], [.3, 1.8, .5]), ([(740, 760), (780, 1040), (780, 1470)], [.3, 2., .5]), ([(850, 750), (872, 1000), (866, 1460)], [.3, 1.8, .5]), ([(930, 800), (930, 1040), (950, 1440)], [.3, 1.6, .5]), ([(900, 776), (950, 830), (964, 880)], [.3, 1.4, .3])], .2, 22, 0., H, deco=lambda: band(H, [(572, 1396), (660, 1434), (800, 1462), (930, 1440), (1016, 1390)], 11, 19, m='stud', lw=1.2 * w_))
        if ch.get('helm'):          # a pointed steel cap worn over the veil
            s.part([(462, 600, 1), (436, 500), (452, 380), (530, 264), (640, 196), (700, 170), (770, 200), (850, 290), (886, 400), (880, 492, 1), (770, 466), (620, 500)], .24, 2.8 * w_ * k * 3.2, [([(470, 440), (560, 340), (690, 290), (866, 380)], [.8, 1.8, .6]), ([(700, 176), (704, 300), (690, 460)], [1.4, 1.4, .5]), ([(540, 262), (560, 380), (550, 500)], [.6, 1.4, .4]), ([(840, 284), (820, 380), (826, 460)], [.6, 1.4, .4])], .28, 18, 0, H, deco=lambda: band(H, [(458, 560), (610, 476), (770, 442), (878, 464)], 11, 19, m='stud', lw=1.2 * w_)); b([(700, 172), (698, 120), (701, 60)], [4., 2.4, .4], dry=.1); H.ink()
        if callable(hat): hat(s, H, tone, saffron, w_ * k * 3.2, b, f)          # a head-dress from another file (story_ancient.py)
        elif hat == 'mughal':
            o = [(560, 640), (520, 560), (520, 470), (570, 380), (660, 330), (770, 326), (850, 372), (880, 450), (868, 524), (800, 508), (700, 528), (620, 580)]; F = [([(530, 520), (640, 440), (770, 408), (872, 430)], [1., 2.4, 1.6]), ([(524, 480), (620, 400), (740, 366), (850, 384)], [1., 1.8, .8]), ([(548, 600), (640, 500), (760, 460), (876, 476)], [1.2, 2.4, 1.4]), ([(560, 390), (600, 460), (596, 560)], [.8, 2., .6]), ([(660, 334), (720, 380), (820, 400)], [.6, 1.6, .5])]
            s.part(o, tone, 3. * w_ * k * 3.2, F, .16, 16, saffron, H); s.part([(520, 500), (478, 490), (452, 530), (470, 590), (520, 610), (548, 580)], tone, 2. * w_ * k * 3.2, [([(530, 510), (490, 530), (476, 570)], [.6, 1.6, .5])], .2, 12, saffron, H)
        elif hat == 'wound':
            o = [(500, 690), (440, 600), (400, 470), (440, 340), (560, 260), (720, 244), (850, 300), (896, 410), (872, 526), (790, 506), (690, 528), (590, 600)]; F = [(p, np.array([1., 2.6, 1.6, .6])) for p in ([(430, 560), (560, 420), (720, 360), (886, 380)], [(410, 480), (520, 350), (690, 290), (850, 306)], [(470, 640), (600, 500), (740, 440), (888, 450)], [(420, 400), (520, 300), (640, 262)], [(560, 270), (640, 380), (780, 470), (872, 500)], [(500, 660), (560, 560), (620, 540)])]
            s.part(o, tone, 3. * w_ * k * 3.2, F, .18, 20, saffron, H)
        elif hat == 'maratha':          # low and broad, wound flat, leaning over the brow, a twisted band across it
            tw = [(470, 560), (560, 470), (680, 420), (800, 414), (912, 452)]; band(H, tw, 15, 20, m='leaf', lw=1.2 * w_); H.ink(); q_ = sp(tw, 40); m_ = H.inside(np.concatenate([q_ + (0, 16), (q_ - (0, 16))[::-1]])); s.wash(m_, None, .1, .10 * s.pale); saffron and s.wash(m_, None, .1, saffron, .9, colour=True); s.done(m_)
            o = [(520, 650), (470, 600), (446, 520), (480, 430), (560, 370), (660, 336), (770, 330), (870, 366), (930, 430), (928, 490), (876, 530), (780, 508), (680, 530), (590, 596), (548, 650)]; F = [(p, np.array([1., 2.4, 1.4, .5])) for p in ([(484, 470), (580, 400), (700, 366), (880, 384)], [(500, 440), (610, 370), (740, 344), (850, 360)], [(500, 620), (600, 530), (740, 470), (926, 470)], [(530, 636), (640, 540), (780, 490), (900, 506)], [(560, 372), (600, 410), (610, 440)])]; s.part(o, tone, 2.8 * w_ * k * 3.2, F, .2, 18, saffron, H)
        elif hat in ('helmet', 'helmet_wound'):
            if hat == 'helmet_wound': o = [(520, 650), (486, 590), (500, 510), (580, 440), (700, 400), (820, 392), (890, 420), (900, 476), (876, 532), (780, 510), (680, 530), (590, 590), (548, 650)]; F = [(p, np.array([1., 2.4, 1.4, .5])) for p in ([(506, 600), (600, 510), (740, 450), (892, 450)], [(500, 550), (590, 470), (720, 420), (860, 410)], [(536, 636), (640, 540), (770, 482), (892, 494)], [(560, 460), (620, 500), (650, 540)], [(700, 404), (760, 450), (800, 506)])]; s.part([(516, 590), (470, 580), (440, 640), (430, 740), (410, 840), (450, 850), (480, 760), (510, 690), (536, 640)], tone, 2.2 * w_ * k * 3.2, [([(510, 610), (466, 680), (436, 830)], [.6, 1.8, .4]), ([(520, 640), (490, 700), (456, 830)], [.6, 1.6, .4])], .2, 12, saffron, H); s.part(o, tone, 2.8 * w_ * k * 3.2, F, .2, 16, saffron, H)
            o = [(548, 620), (520, 520), (530, 400), (590, 290), (690, 226), (780, 250), (850, 340), (872, 440), (868, 520), (760, 500), (640, 540)]; s.part(o, .22, 3. * w_ * k * 3.2, [([(536, 560), (660, 470), (780, 436), (872, 460)], [1.6, 1.8, 1.4]), ([(530, 520), (650, 436), (780, 404), (868, 420)], [1., 1.2, .8])], .26, 18, 0, H); b([(690, 226), (686, 190), (690, 120)], [2.4, 1.6, .4], dry=.1); f([(600, 300), (640, 400)], 1.); f([(700, 236), (712, 340), (716, 420)], 1.); [f([(560 + 40 * i, 536 - 14 * i), (572 + 40 * i, 520 - 14 * i)], 1., n=5) for i in range(7)]
            M = [(548, 610), (600, 560), (598, 700), (610, 900), (640, 1100), (560, 1190), (420, 1200), (470, 1060), (520, 900), (530, 740)]; H.rings(M, [(548, 610), (520, 900), (420, 1200)], [(600, 560), (610, 900), (640, 1120)], 9., None, 1.); s.part(M, .2, 2. * w_ * k * 3.2, (), .2, 14, 0, H)
        elif hat == 'veil':
            e = np.linspace(0, 6.3, 20); hoop = lambda c, rr, w: f(np.stack([c[0] + rr * np.cos(e), c[1] + rr * np.sin(e)], 1), w, raw=True)
            if not k > .2: hoop((584, 908), 17, 1.5); [f([(584 + dx_, 928), (584 + dx_ * 1.3, 952)], [2., 2.6], n=5) for dx_ in (-12, 0, 12)]; H.ink(); s.done(H.inside(np.stack([584 + 20 * np.cos(e), 918 + 36 * np.sin(e)], 1)))
            H.hairs([(846, 430), (740, 470), (640, 560), (590, 700)], [(862, 512), (770, 512), (680, 590), (622, 700)], 110, 2., stray=8); H.ink(); s.part([(846, 428, 1), (740, 452), (636, 540), (586, 660), (580, 730, 1), (622, 700), (672, 596), (760, 512), (862, 516, 1)], .5, 1.2 * w_ * k * 3.2, (), 0, 0, 0, H)
            o = [(866, 470, 1), (836, 372), (760, 292), (640, 256), (520, 284), (434, 380), (404, 520), (412, 680), (400, 860), (360, 1010), (300, 1130), (270, 1230, 1), (400, 1250), (520, 1230), (600, 1200, 1), (560, 1090), (540, 960), (552, 820), (570, 690), (628, 552), (736, 458)]; Fv = [([(820, 372), (680, 380), (560, 500), (508, 700), (496, 900), (460, 1090), (400, 1220)], [.5, 2., 1.6, 1., .4]), ([(760, 300), (600, 340), (480, 480), (452, 700), (440, 900), (390, 1080)], [.5, 2., 1.4, .4]), ([(840, 420), (720, 424), (606, 530), (546, 680), (530, 840)], [.4, 1.6, 1., .3]), ([(520, 940), (520, 1060), (480, 1210)], [.3, 1.9, .4]), ([(552, 1000), (560, 1110), (540, 1210)], [.3, 1.5, .3])]
            s.part(o, tone, 2.6 * w_ * k * 3.2, Fv, .16, 20, saffron, H, deco=lambda: band(H, [(856, 462), (736, 474), (636, 562), (580, 694), (562, 822), (552, 960), (574, 1086)], 9, 17, m='stud', lw=1.1 * w_))
        elif hat == 'child':
            o = [(540, 720), (500, 580), (520, 440), (620, 350), (760, 344), (850, 420), (862, 520), (800, 500), (740, 540), (640, 580), (590, 660), (584, 740)]; s.part(o, .62, 2.6 * w_ * k * 3.2, (), .3, 16, 0, H); H.hairs([(640, 360), (520, 470), (520, 700)], [(840, 420), (680, 520), (590, 720)], 50, 1.4, stray=9)
        if hat == 'bare':
            o = [(548, 830), (500, 700), (480, 560), (520, 420), (620, 330), (750, 320), (840, 390), (858, 500), (800, 470), (700, 500), (620, 590), (590, 720), (580, 820)]; [H.hairs(p_, q_, n_, w2, stray=12) for p_, q_, n_, w2 in (([(660, 326), (520, 440), (492, 620), (540, 840)], [(740, 360), (610, 500), (560, 640), (584, 820)], 90, 2.2), ([(700, 322), (640, 420), (570, 620), (572, 800)], [(850, 400), (790, 470), (680, 520), (592, 690)], 90, 2.))]; H.ink(tone=(.45 if age else .95) * s.pale); s.part(o, .06 if age else .40, 2. * w_ * k * 3.2, (), .2, 16, 0, H)
        # face: the line of the profile, with its own nose
        z = nose; pr = [(858, 520), (853, 566), (857, 606), (868, 640), (884 + 6 * z, 690), (908 + 10 * z, 738), (934 + 10 * z, 774), (944 + 8 * z, 790), (936 + 6 * z, 804), (908, 816), (898, 836), (906, 852), (903, 864), (893, 872), (901, 884), (898, 898), (886, 912), (890, 932), (901, 956), (900, 984), (880, 1008), (842, 1020), (796, 1016), (736, 998), (672, 966), (614, 920), (574, 868), (552, 820)]
        if not young:          # a grown face: strong nose, brow ridge, chin and jaw
            ns, hk, bw, ci, jw, lp = 1.16 + .16 * ch['nose'], 5 + 9 * ch['hook'], 5 + 4 * ch['brow'], 4 + 11 * ch['chin'], 10 + 16 * ch['jaw'], 4 * ch['lip']; q = []
            for i, (x, y) in enumerate(pr):
                if 640 <= y <= 816 and x > 860: x = 862 + (x - 862) * ns; x += hk * math.exp(-((y - 716) / 34) ** 2); y += (3 + 4 * ch['hook']) * (y > 760)
                if y in (566, 606): x += bw
                if y == 640: x -= bw * .5
                if 830 < y < 905 and x > 880: x += lp
                if y > 905: x += ci * np.clip((x - 700) / 180, 0, 1); y += jw * math.exp(-((x - 720) / 110) ** 2) + 4 * ch['chin'] * (x > 830)
                q.append((x, y))
            pr = q
        if young: pr = [(x - (8 if 690 <= y <= 804 else 0), y) if x > 800 else (x, y - 12) for x, y in pr]
        fc = H.inside(np.concatenate([sp(pr, 300), sp([(552, 820), (540, 720), (580, 600), (660, 540), (760, 500), (858, 520)], 60)])) | H.inside(sp([(530, 690), (506, 720), (500, 790), (512, 850), (534, 880), (552, 860), (580, 760)], 60)); nx = (lambda q: [(700 + (x - 700) * .80, y) for x, y in q]) if hat == 'veil' else (lambda q: q); nk = H.inside(sp(nx([(560, 830), (680, 960), (800, 1010), (850, 1014), (838, 1060), (846, 1130), (870, 1210), (560, 1210), (520, 1100), (520, 960), (520, 850)]), 100)) & ~fc
        b(pr[:10], [.7, 1., 1.1, 1.3, 1.6, 1.8, 1.6, .7], dry=.12, n=90, ends=(.06, .1)); b(pr[9:18], [.5, .9, 1.1, 1.3, 1., 1.2, .8], dry=.1); b(pr[17:23], [.8, 1.4, 2., 2.2, 1.3], dry=.2); b(pr[22:], [1.2, 1.5, 1.3, .4], dry=.45); b(nx([(846, 1020), (838, 1060), (848, 1128)]), [1., 1.6, .7], dry=.4); b(nx([(522, 880), (518, 980), (524, 1090), (500, 1160)]), [.8, 1.6, .7], dry=.5)
        b([(886, 786), (880, 798), (887, 809)], [.3, 1.2, .3], dry=.1); b([(904, 806), (914, 802), (924, 804)], [.3, 1.4, .2], dry=0.); b([(894, 870), (872, 870 + 3 * mouth), (846, 874 + 8 * mouth)], [1.3, 1.1, .3], dry=.1)
        b([(850, 604 - 6 * ch['brow']), (806, 582), (752, 577), (700, 594 + 5 * ch['brow']), (654, 628)], np.array([2.2, 3.6, 3.4, 2., .3]) * (.6 if young else 1.25 + .4 * ch['thick']), dry=.5, tone=hair); es = 1. if young else .84 + .06 * ch['eye']; E = lambda q: [(772 + (x - 772) * es, 678 + (y - 678) * es) for x, y in q]; up = E([(696, 688), (724, 670), (758, 657), (792, 654), (822, 661), (842, 678)]); dn = E([(696, 688), (726, 697), (768, 700), (808, 695), (842, 678)]); shut = ch.get('shut'); shut or b(up, [1., 3., 4., 4.2, 3.2, 1.], dry=0., ends=(.1, .1)); f(dn, [.6, 1., 1., .7]) if not shut else b(E([(696, 684), (730, 700), (772, 706), (812, 700), (842, 682)]), [.8, 2.4, 3.2, 2.6, .8], dry=.1); f(E([(694, 668), (728, 644), (768, 629), (810, 628), (846, 644)]), [.2, 1., 1.1, .8, .2]); U, D_ = sp(up, 60), sp(dn, 60); cI = V3(796 + 10 * look, 676); a = np.linspace(0, 6.3, 30)
        for q in (() if shut else np.arange(1.5, 23, 2.6)): O = cI + np.stack([np.cos(a) * .92, np.sin(a)], 1) * q * es; ok = (O[:, 1] > np.interp(O[:, 0], U[:, 0], U[:, 1]) - 1) & (O[:, 1] < np.interp(O[:, 0], D_[:, 0], D_[:, 1])); e = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0])); [f(O[i:j], 1.4, raw=True, wob=.03) for i, j in zip(e[::2], e[1::2]) if j - i > 2]
        b([(530, 690), (506, 720), (500, 786), (510, 846), (532, 880), (546, 858)], [1., 1.7, 1.6, 1.4, 1.], dry=.2); f([(526, 710), (514, 760), (520, 820)], [.3, 1., .4]); f([(540, 740), (530, 780), (542, 820)], [.4, 1., .4])
        if not young:          # lines of a grown face: below the eye, beside the nose, cheekbone, the muscle of the neck
            mt = .75 + .35 * ch['mature'] + .5 * bool(age); f([(716, 716), (752, 728), (800, 722), (830, 706)], [.2, 1. * mt, .9 * mt, .2]); f([(880, 806), (856, 828), (846, 862)], [.4, 1.5 * mt, .2]); f([(690, 770), (730, 800), (784, 812)], [.2, 1.1 * mt, .2]); f([(690, 700), (672, 712), (654, 716)], [.6, .9 * mt, .2]); f([(886, 918), (872, 926), (856, 922)], [.3, 1.2, .2]); b([(566, 930), (640, 1040), (740, 1130), (800, 1196)], [.6, 2.2, 1.6, .3], dry=.5); f([(846, 1060), (836, 1090), (842, 1124)], [.3, 1.4, .3]); ch['mature'] > .2 and f([(852, 580), (842, 596), (846, 614)], [.3, 1.2, .2]); mt > .8 and [f([(760, 548 + 14 * i), (806, 542 + 14 * i), (848, 550 + 14 * i)], [.2, .9, .2]) for i in range(2)]
        if age: f([(700, 712), (690, 724), (672, 732)], [.8, .7, .1]); f([(700, 700), (682, 706), (664, 706)], [.7, .6, .1]); f([(862, 800), (836, 840), (826, 880)], [.3, 1.2, .2]); f([(730, 548), (790, 540), (836, 550)], [.2, .9, .2]); f([(720, 716), (756, 726), (800, 720)], [.2, .9, .2])
        H.ink(tone=.95 * s.pale); n0 = len(H.fine); dense = 1 if not age else .8
        if moustache == 'down': H.hairs([(904, 822), (866, 828), (820, 852), (796, 900)], [(902, 846), (870, 862), (836, 890), (806, 928)], int(80 * dense), 1.3, stray=5); not age and b([(902, 834), (866, 846), (826, 874), (800, 914)], [3., 6., 5., .8], dry=.5, tone=.9 * s.pale)
        elif moustache == 'up': H.hairs([(906, 820), (866, 828), (820, 838), (780, 832), (762, 812)], [(904, 842), (866, 858), (814, 868), (766, 852), (750, 818)], int(100 * dense), 1.3, stray=4); not age and b([(904, 830), (864, 842), (816, 854), (774, 842), (754, 810)], [3., 8., 8., 5., .5], dry=.4, tone=.9 * s.pale)
        elif moustache == 'thin': H.hairs([(904, 824), (860, 834), (820, 850)], [(902, 838), (862, 850), (824, 862)], 34, 1.1, stray=3)
        if beard == 'long':          # falls to the breast, combed, a little lighter at the point
            O = sp([(560, 770), (590, 880), (690, 960), (790, 1000), (872, 1004)], 100); I = sp([(606, 960), (650, 1110), (730, 1250), (810, 1310), (900, 1130)], 100); [f([O[int(q * 99)] + (g.uniform(-6, 8), g.uniform(-40, 4)), O[int(q * 99)] * .45 + I[int(q * 99)] * .55 + (g.uniform(-8, 14), 0), I[int(q * 99)] + (g.uniform(-14, 12), g.uniform(-50, 14))], [.9, 1.7, .2], n=12) for q in np.r_[tuple([np.linspace(0, 1, 90)] * 3)]]; H.hairs([(580, 740), (590, 840), (620, 920)], [(612, 730), (640, 840), (700, 940)], 90, 1.2, stray=6, cut=(0, 1)); H.hairs([(886, 912), (860, 930), (800, 960)], [(894, 940), (870, 980), (800, 1000)], 40, 1.2, stray=6); H.ink(); m_ = H.inside(np.concatenate([O, I[::-1]])); s.wash(m_, None, .1, .34 * s.pale, .6, rim=0.); lo_ = 1.25; hidden = m_
        elif beard: lo_ = 1.12 if beard == 'full' else 1.; O = [(560, 780), (600, 880), (690, 960), (780, 1000), (860, 1000)]; I = [(570, 800), (606, 930), (700, 1030 * lo_), (800, 1080 * lo_), (900, 1060 * lo_)]; H.hairs([(580, 740), (590, 840), (620, 920)], [(612, 730), (640, 840), (700, 940)], 90, 1.2, stray=6, cut=(0, 1)); bb = np.linspace(0, 1, 60 if beard == 'short' else 95); A_, C_ = sp(O, 100), sp(I, 100); [f([A_[int(q * 99)] + (g.uniform(-6, 10), g.uniform(-34, 6)), (A_[int(q * 99)] + C_[int(q * 99)]) / 2 + (g.uniform(-4, 12), 0), C_[int(q * 99)] + (g.uniform(-8, 14), g.uniform(-24, 8))], [.8, 1.5, .2], n=12) for q in np.r_[bb, bb, bb]]; H.hairs([(886, 912), (860, 930), (800, 960)], [(894, 940), (870, 980), (800, 1000)], 40, 1.2, stray=6)
        white = []
        if age and moustache in ('down', 'up'):
            Q_ = ([(906, 818), (866, 826), (820, 848), (796, 900)], [(904, 848), (870, 866), (838, 892), (800, 934)]) if moustache == 'down' else ([(908, 816), (866, 822), (820, 832), (776, 824), (752, 800)], [(906, 846), (866, 866), (814, 878), (762, 860), (738, 806)]); white.append(H.inside(np.concatenate([sp(Q_[0], 40), sp(Q_[1], 40)[::-1]]))); b(Q_[1], [.8, 1.6, 1.4, .5], dry=.3)
        if age and beard: white.append(H.inside(np.concatenate([sp([(590, 760), (640, 850), (740, 920), (850, 930), (896, 920)], 60), sp([(560, 780), (600, 930), (700, 1030 * lo_), (800, 1080 * lo_), (900, 1050 * lo_)], 60)[::-1]])))
        H.ink(tone=(.62 if age else .95) * s.pale)
        if white: Q_ = g1(np.any(white, 0).astype(f4), .8 * s.u); s.wash(np.any(white, 0), None, .1, .035 * s.pale, .55); np.maximum(s.B.cover, Q_, out=s.B.cover)
        T = np.zeros((s.B.H, s.B.W), f4)
        for p, v, r in (([(500, 640), (640, 540), (680, 580), (640, 720), (640, 860), (730, 950), (850, 1014), (700, 1000), (540, 880)], .75, 26), ([(690, 640), (850, 612), (846, 650), (780, 640), (700, 690)], .6, 12), ([(640, 540), (740, 500), (858, 520), (850, 548), (740, 530), (620, 590)], .8, 12), ([(700, 950), (890, 980), (850, 1016), (740, 1000)], .8, 12)): np.maximum(T, g1(H.inside(p).astype(f4), r * H.k) * v, out=T)
        
        if not young:          # hollow cheek, side of the nose, under the lip
            for p, v, r in (([(600, 800), (690, 812), (800, 880), (820, 940), (760, 960), (660, 920)], .52, 24), ([(870, 660), (892, 720), (906, 806), (868, 800), (852, 730)], .6, 7), ([(850, 896), (890, 902), (888, 922), (846, 920)], .7, 6)): np.maximum(T, g1(H.inside(p).astype(f4), r * H.k) * v, out=T)
        p_ = s.pale; sk = 1. if young else 1.18 + .42 * ch['skin']; s.wash(fc, None, .1, .085 * p_ * sk, .55); s.wash(fc, T, .3, .14 * p_ * sk, .6, soften=3); s.wash(fc, T, .58, .18 * p_ * sk, .66, soften=3); s.wash(nk, None, .1, .10 * p_ * sk, .55); T[:] = 0; np.maximum(T, g1(H.inside([(520, 860), (680, 960), (850, 1010), (846, 1060), (680, 1060), (520, 980)]).astype(f4), 16 * H.k), out=T); s.wash(nk, T, .4, .24 * p_, .66, soften=3); s.done(fc, nk); beard == 'long' and s.done(hidden); return H
    # ---- hands: closed (hand.fingers), open, pointing. at: the wrist
    def fist(s, at, k=.9, turn=0., flip=1, tone=.10, ring=False): m = s.P.inside(fingers(s.P, at, k, turn, flip, ring)); s.P.ink(); s.wash(m, None, .1, tone * s.pale, .55); s.wash(m, s.dark(m, 12), .4, .16 * s.pale, .62); s.done(m); return m
    def palm(s, at, k=1., turn=0., flip=False, point=False):
        """An open hand, seen from the side of the thumb; it points along +x."""
        H = s.at(*at, k, turn, flip); b, f = H.b, H.f; o = [(-6, -13), (14, -17), (40, -15), (66, -12), (78, -8), (78, -2), (68, 1), (77, 6), (76, 12), (64, 12), (70, 18), (66, 23), (52, 21), (36, 24), (14, 20), (-6, 14)]
        if point: o = [(-6, -13), (14, -18), (40, -16), (72, -14), (84, -11), (84, -5), (70, -3), (46, -1), (52, 6), (48, 14), (40, 20), (20, 22), (-6, 14)]
        q = sp(o, 160); b(q[::4], [1., 1.3, 1., 1.6, 1.4, 1.6, 1.4, 1.8, 2., 1.2], dry=.2, n=150)
        for p in (([(38, -5), (54, -3), (68, 0)], [(36, 4), (52, 8), (64, 11)], [(32, 13), (44, 17), (52, 20)]) if not point else ([(26, 4), (40, 3), (50, 4)], [(24, 11), (38, 12), (46, 13)])): f(p, [.3, 1.1, .6])
        b([(8, -15), (22, -26), (40, -29), (47, -25), (42, -20), (30, -16)], [1., 1.6, 1.4, 1.5, .6], dry=.2); f([(40, -28), (45, -25), (41, -22)], .5, n=8); m = H.inside(q) | H.inside(sp([(8, -15), (22, -26), (40, -29), (47, -25), (42, -20), (30, -14), (12, -8)], 60)); H.ink(tone=.95 * s.pale); s.wash(m, None, .1, .10 * s.pale, .55); s.wash(m, s.dark(m, 9), .4, .14 * s.pale, .62); s.done(m); return m
    # ---- dress
    def sash(s, l, r_, h, saffron=.5, n=4, ends=()):
        """Wound round the waist between the points l and r_, h high."""
        l, r_ = V3(*l), V3(*r_); c = (l + r_) / 2 + (0, h * .28); o = [(*l, 1), tuple(c - (0, h * .5)), (*r_, 1), (*(r_ + (2, h)), 1), tuple(c + (0, h * .72)), (*(l + (-2, h)), 1)]; F = [([l + (0, h * t), c + (0, h * (t - .5) + h * .1), r_ + (0, h * t)], [1.8, 1.2, 1.8]) for t in np.linspace(.2, .85, n - 1)]
        for t in np.linspace(.1, .9, n): [F.append(([l * (1 - x) + r_ * x + (0, h * t + h * .36 * math.sin(3.14 * x) - 4), l * (1 - x) + r_ * x + (7, h * t + h * .36 * math.sin(3.14 * x) + 2)], [.4, 1.3, .3])) for x in np.linspace(.06, .92, 9)]
        for p, w in ends: a, b = thick(sp(p, 40), [w * .7, w, w * 1.1]); s.part([(*a[0], 1), *a[8:-4:8], (*a[-1], 1), (*b[-1], 1), *b[-8:4:-8], (*b[0], 1)], 0, 2.4, [(a[2:36:6] * (1 - t) + b[2:36:6] * t, [.3, 1.2, .3]) for t in (.3, .55, .78)] + [([a[j], b[j]], 1.3) for j in (33, 36)], .24, 8, saffron); [s.P.f([a[-1] * (1 - t) + b[-1] * t, a[-1] * (1 - t) + b[-1] * t + (s.g.normal(), 13)], [1.1, .3], n=6) for t in np.linspace(.05, .95, 9)]
        return s.part(o, 0, 2.8, F, .26, 14, saffron)
    def shoe(s, heel, k=1., flip=False, turn=0., tone=.74):
        H = s.at(*heel, k, turn, flip); return s.part([(-10, -34, 1), (16, -38), (34, -34, 1), (60, -18), (92, -10), (112, -20), (118, -34), (124, -22), (116, -2), (90, 4), (40, 5), (0, 4, 1), (-14, -12)], tone, 2.8 * k, [([(2, -8), (40, -6), (90, -4)], [.4, 1.2, .3])], .3, 10, 0, H)
    def boot(s, heel, k=1., flip=False, turn=0., tone=.45): H = s.at(*heel, k, turn, flip); return s.part([(-15, -74, 1), (4, -80), (25, -74, 1), (26, -44), (48, -30), (80, -20), (90, -6), (82, 3), (40, 5), (-6, 4, 1), (-18, -14), (-12, -42)], tone, 2.6 * k, [([(-13, -62), (6, -57), (24, -62)], [.8, 1.5, .8]), ([(-10, -38), (6, -30), (20, -40)], [.3, 1.4, .3]), ([(26, -44), (38, -26), (36, -10)], [.3, 1.2, .3])], .28, 10, 0, H)
    # ---- things
    def spear(s, a, z, w=4., blade=80, tone=.55):
        a, z = V3(*a), V3(*z); d = unit(z - a); n = V3(-d[1], d[0]); b = s.P.b; q = s.P.inside([a - n * w, a + n * w, z + n * w, z - n * w]); b([a - n * w, z - n * w], [1.2, 1.6, 1.2], dry=.6, tone=.93 * s.pale); b([a + n * w, z + n * w], [1.8, 2.4, 1.8], dry=.5, tone=.93 * s.pale); s.wash(q, None, .1, tone * s.pale); s.done(q); t = a - d * blade; s.part([(*a, 1), *[tuple(p) for p in (a - d * blade * .10 + n * w * 1.1, a - d * blade * .34 + n * w * 1.9, a - d * blade * .66 + n * w * 1.3)], (*t, 1), *[tuple(p) for p in (a - d * blade * .66 - n * w * 1.3, a - d * blade * .34 - n * w * 1.9, a - d * blade * .10 - n * w * 1.1)]], .12, 2., [([a, t + d * 10], [1., .3])], .3, 5)
    def talwar(s, at, turn, l=300, k=1., flip=False):
        """Sheathed at the side: grip, guard, curved sheath with its mounts."""
        H = s.at(*at, k, turn, flip); f = H.f; e = np.linspace(0, 6.3, 20); s.part([(-52, -7), (-60, -16), (-66, 0), (-60, 16), (-52, 7)], .3, 1.8 * k, (), .2, 6, 0, H); s.part([(-54, -5, 1), (-30, -8), (-8, -5, 1), (-8, 5, 1), (-30, 8), (-54, 5, 1)], .25, 1.6 * k, [([(-44 + 9 * i, -7), (-40 + 9 * i, 7)], 1.) for i in range(4)], .2, 5, 0, H); s.part([(-8, -22), (0, -20), (2, 0), (2, 20), (-8, 24), (-10, 0)], .2, 1.8 * k, (), .2, 5, 0, H); q = sp([(0, 0), (l * .35, 10), (l * .7, 2), (l, -26)], 60); a, b = thick(q, [8, 9, 8, 6, 2]); s.part([(*a[0], 1), *a[8:-4:8], (*a[-1], 1), *b[-8:4:-8], (*b[0], 1)], .74, 2.2 * k, [([a[j], b[j]], 1.6) for j in (5, 8, 28, 31, 54)], .3, 6, 0, H)
    def letter(s, at, turn=0., k=1.): H = s.at(*at, k, turn); s.part([(0, -20, 1), (86, -26, 1), (92, 16, 1), (4, 22, 1)], 0, 2., [([(4, -6), (48, -2), (90, -12)], [.4, 1.2, .4])], .10, 8, 0, H); m = s.part([(50, 0), (57, -7), (64, 0), (57, 7)], .7, 1.4, (), 0, 0, 0, H)
    def fire(s, at, k=1.): import storyplaces as pl; pl.fire(s, at, k * .95)
    # ---- a whole person in points of his own height: 1000 high, feet at (0, 0), up is minus, looking along +x
    model = bull = None
    POSES = {  # shift of the trunk, skirt
        'stand': ((0, 0), [(-150, -205), (-60, -196), (30, -208), (140, -200)]), 'kneel': ((0, 270), [(-196, 4), (-60, 14), (80, 2), (176, 10)]), 'sit': ((0, 414), None), 'ride': ((0, 0), None)}
    def foot(s, heel, k=1., flip=False, turn=0., tone=.10):
        """A bare foot from the side of the big toe; heel: where the heel stands."""
        H = s.at(*heel, k, turn, flip); [H.f([(66 - 10 * i, -16 - 2 * i), (74 - 10 * i, -11 - i), (77 - 10 * i, -1)], [.4, 2., .8], n=8) for i in range(4)]; H.f([(80, -13), (86, -12), (88, -7)], [.4, 1.3, .4], n=8); H.ink(); return s.part([(-13, -44, 1), (-19, -14), (-12, 3), (20, 4), (48, 3), (82, 3), (89, -6), (78, -15), (52, -23), (28, -38), (19, -50, 1)], tone, 2.6 * k, [([(4, -6), (28, -10), (46, -4)], [.2, 1.1, .2]), ([(2, -30), (8, -24), (6, -16)], [.2, 1.2, .2])], .26, 9 * k, 0, H)
    def shield(s, at, r=130, k=1., wide=.55, turn=.17):
        """A round shield of black hide, seen at an angle: studs along the rim, small flowers and one boss."""
        H = s.at(*at, 1.); e = np.linspace(0, 6.2832, 120); el = lambda q: np.stack([r * wide * q * np.cos(e), r * q * np.sin(e)], 1) @ np.array([[math.cos(turn), math.sin(turn)], [-math.sin(turn), math.cos(turn)]]).T; m = H.inside(el(1.)); ring = H.inside(el(.985)) & ~H.inside(el(.88)); z = r / 212.; free = np.zeros_like(s.B.A)
        band(H, el(.935), 7.5 * z, 15 * z, 2.6 * z, lw=1.4); free = np.maximum(free, ring.astype(f4)); C_ = el(.62)
        for i in range(0, 120, 15): c = C_[i]; q = c + np.stack([15 * z * wide ** .5 * np.cos(e) * (1 + .3 * np.cos(5 * e)), 16 * z * np.sin(e) * (1 + .3 * np.cos(5 * e))], 1); free = np.maximum(free, H.inside(q).astype(f4)); H.f([c - (1, 0), c + (1, 0)], 2.4 * z, n=4)
        q = el(.09) * (1.2, 1.); free = np.maximum(free, H.inside(q).astype(f4)); H.f([(-1, 0), (1, 0)], 3. * z, n=4); H.b(el(1.)[::4], [2., 3.4, 4., 3., 2.], dry=.2, n=160); H.ink(); keep = s.B.cover.copy(); np.maximum(s.B.cover, free * .92, out=s.B.cover); D = s.dark(m, 46 * z); s.wash(m, None, .1, .80 * s.pale, .7, rim=.2); s.wash(m, D, .4, .55 * s.pale, .8); s.B.cover[:] = keep; s.wash(m, None, .1, .05, .6); s.done(m); return m
    def quiver(s, at, l=300, turn=0., k=1., n=7):
        """At the hip, mouth up: feathered ends of arrows. at: the mouth."""
        H = s.at(*at, k, turn); g = s.g
        for i in range(n):
            x = -22 + 44 * i / (n - 1); a_ = V3(x * 1.5 + g.normal() * 2, -58 - g.uniform(0, 26)); H.b([(x, 4), a_], 1.3, dry=.2)
            for d in (-1, 1): H.f([a_ + (0, 2), a_ + (d * 6, 10), a_ + (d * 5, 30), a_ + (0, 38)], [.6, 1.5, 1.2, .4], n=10); [H.f([a_ + (0, 8 + 7 * j), a_ + (d * 5.5, 14 + 7 * j)], .6, n=4) for j in range(4)]
        H.ink(); return s.part([(-30, 0, 1), (0, 6), (30, 0, 1), (30, l * .5), (20, l, 1), (0, l + 7), (-18, l, 1), (-28, l * .5)], .55, 2.6 * k, [([(-24, l * .3), (0, l * .32), (28, l * .3)], [1., 1.6, 1.]), ([(-22, l * .7), (0, l * .72), (25, l * .7)], [1., 1.6, 1.])], .3, 14, 0, H, deco=lambda: (band(H, [(-28, 14), (0, 20), (28, 14)], 7, 11, m='leaf'), band(H, [(-20, l - 16), (0, l - 10), (20, l - 16)], 6, 11)))
    def man(s, at, k=.8, flip=False, pose='stand', lean=0., near=None, far=None, hands=('fist', 'fist'), turns=(0., 0.), coat=.12, skirt=.03, pattern=None, sash=0., leg=.12, head=None, tilt=0., pratap=False, sword=False, hem='leaf', feet=None, belt=False, seed=3, mail=False, beads=False, dress='jama', bare=False, braids=None, shield=False, quiver=False, step=0., behind=None, big=.168, plain=False, jewel=True, look_back=False, studs=False, front=None, over=None, barelegs=False, boots=False, barearms=False):
        """near, far: (elbow, wrist) of the arm on our side and the other one. head: the words for head(). What he holds is drawn before him.
        braids: rows of cord on the chest; None: warriors have them.
        dress: jama (long coat with a skirt), kilt (short coat over trousers), dhoti (bare chest, short cloth, bare feet), dhoti_long, sari, ghagra (a woman's full skirt). step: weight on one leg, the other foot put forward. behind(ab): drawn after him, before what lies at his back. look_back: he turns his head over the shoulder. studs: a padded coat with studs. front(H, up, k, lw), over(H, up, k, lw): dress from another file, drawn before the near arm and before the chest. barelegs, barearms: under a kilt, beside a breastplate. sash=None: no sash. sword: True, or a function like over. boots: soft, without a curled tip."""
        u = s.u; H = s.at(*at, k, 0, flip, seed); (dx, dy), lo = s.POSES[pose]; a = math.radians(lean); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); hip = V3(dx, dy - 520); up = lambda p: tuple(R @ (V3(*p[:2]) + (dx, dy) - hip) + hip) + tuple(p[2:]); ab = lambda p: tuple(H.to(p[:2]) / u); g = s.g; lw = 3.4 * k ** .5 * 1.05; sg = -1 if flip else 1; naked = bare or dress in ('dhoti', 'dhoti_long'); woman = dress in ('sari', 'ghagra'); skin = .10; P = s.P; hd = dict(hat='mughal', moustache='down'); hd.update(head or {}); fold = lambda *q: [up(x) for x in q]; strap = belt or bool(shield) or quiver; child = big > .2; lady = woman and not child; wy = -562 if lady else -506; dy += 54 if lady and pose != 'stand' else 0; k = k * .93 if lady and pose != 'ride' else k; H = s.at(*at, k, 0, flip, seed); w_ = .82 if woman else .84 if child else 1.; upc = (lambda p: up((p[0] * .86, *p[1:]))) if child else up
        cords = braids if braids is not None else (strap or sword) and not (naked or woman or mail or studs or plain); dr = dict(naked=naked or barearms, woman=woman, mail=mail, coat=coat, pattern=pattern, lw=lw, jewel=jewel, slim=.70 if lady else .8 if child else 1., lady=lady); J = lambda q: (q[0] * w_ * (.90 if lady else 1.), q[1] + (12 if lady else 0)); arm = lambda j, h_, tu, sh: body.arm(s, H, ab, up, k, j, h_, tu, J(sh), sg, dr, 1 if sh is body.FAR else -1)
        veil = lady and hd.get('hat') == 'veil'; vt = hd.get('tone', .06); vs = hd.get('saffron', 0.) if veil else 0.
        if veil and pose != 'ride':          # the veil falls softly over the near shoulder
            s.part([up(p) for p in ((-14, -846, 1), (-34, -834), (-62, -806), (-78, -764), (-84, -706), (-92, -640, 1), (-76, -628), (-62, -640), (-48, -626, 1), (-46, -690), (-38, -750), (-18, -806))], vt, lw * .85, [(fold((-24, -832), (-52, -790), (-66, -720), (-74, -640)), [.4, 2., 1.4, .4]), (fold((-18, -826), (-40, -776), (-52, -700), (-58, -644)), [.4, 1.7, 1.2, .3]), (fold((-44, -816), (-68, -770), (-80, -690)), [.3, 1.4, .3])], .16, 12 * k, vs, H, deco=lambda: band(H, fold((-88, -650), (-74, -639), (-62, -650), (-50, -637)), 4, 8, m='leaf', lw=1.1))
        # in front: the near arm; then the face, the far arm, the chest
        if front: front(H, up, k, lw)
        if near: arm(near, hands[0], turns[0], body.NEAR)
        if callable(sword): sword(H, up, k, lw)
        elif sword and pose != 'ride': s.talwar(ab((36, dy - 508)), (math.radians(118) if not flip else -math.radians(118)), 330 * k, k * 1.05, flip)
        nk = ab(up((8 if not look_back else -10, -843))); hf = flip != look_back; tl_ = math.radians(tilt) * (-1 if hf else 1)
        pratap(s, tuple(nk), big * k, tl_, hf) if callable(pratap) else s.pratap(tuple(nk), big * k, tl_, hf, pratap == 'helmet', grey=pratap == 'grey') if pratap else s.head(tuple(nk), big * k, tl_, hf, seed=seed, **hd)
        if far: arm(far, hands[1], turns[1], body.FAR)
        if over: over(H, up, k, lw)
        if veil and not mail or dress == 'sari' and not mail:          # the end of the veil, or of the sari, lies across the breast; its edge is embroidered
            dt = skirt if dress == 'sari' else vt; q = [up(p) for p in ((-24, -842, 1), (-6, -800), (22, -742), (46, -690), (54, -640), (48, -590, 1), (0, -580), (-46, -590, 1), (-50, -640), (-64, -690), (-70, -750), (-58, -800), (-40, -826))]; s.part(q, dt, lw * .85, [(fold((-32, -826), (-6, -744), (42, -640)), [.4, 1.9, .3]), (fold((-44, -812), (-26, -720), (28, -604)), [.4, 2., .4]), (fold((-54, -792), (-44, -700), (4, -596)), [.4, 1.8, .3]), (fold((-62, -740), (-52, -670), (-18, -594)), [.3, 1.5, .3])], .16, 14 * k, vs if dress != 'sari' else 0, H, deco=lambda: band(H, fold((-15, -838), (2, -794), (30, -736), (53, -680), (60, -634)), 5, 9, m='leaf', lw=1.1))
        if naked: body.bare(s, H, upc, k, lw, skin, jewel, hd.get('age', 0), child)
        else: body.coat(s, H, upc, k, lw, coat, pattern, woman, strap, mail, studs, cords, plain, not barearms, seed=seed)
        l_, r_ = ab((-74 + dx, dy - 542)), ab((74 + dx, dy - 542)); l_, r_ = (r_, l_) if flip else (l_, r_)
        if quiver and pose != 'ride': s.quiver(ab((-100, dy - 636)), 262 * k, .22 * sg, k)
        if woman:
            if pose != 'ride': wb = lambda x, y: (x + dx, y + dy + wy + 506); s.part([(*wb(*p[:2]), *p[2:]) for p in ((-44, -540, 1), (0, -530), (46, -540, 1), (54, -500, 1), (0, -488), (-52, -500, 1))], skirt, lw * .8, [([wb(-46, -520), wb(0, -508), wb(48, -520)], [.6, 1.4, .5]), ([wb(-48, -510), wb(0, -498), wb(50, -510)], [.4, 1.1, .3])], .2, 8 * k, 0, H)
            if veil and pose == 'stand': q = [up(p) for p in ((-40, -830), (-84, -792), (-104, -700), (-112, -560), (-124, -400), (-130, -300, 1), (-104, -286), (-84, -302), (-64, -288, 1), (-62, -420), (-56, -560), (-54, -760))]; s.part(q, vt, lw * .85, [(fold((-70, -770), (-86, -620), (-92, -440), (-102, -310)), [.4, 2., 1.6, .4]), (fold((-60, -740), (-70, -560), (-76, -400), (-80, -312)), [.4, 1.7, 1.3, .3]), (fold((-88, -760), (-100, -600), (-114, -330)), [.3, 1.5, .4])], .2, 16 * k, vs, H, deco=lambda: band(H, fold((-126, -312), (-104, -299), (-84, -314), (-67, -302)), 5, 9, m='leaf', lw=1.1))
        if pose != 'ride' and not woman and sash is not None: s.sash(l_, r_, 38 * k, sash, 4, [] if naked else [([ab((36, dy - 502)), ab((52, dy - 484)), ab((78, dy - 462))], 11 * k)] if pose == 'sit' else [([ab((44, dy - 502)), ab((60 + step * 14, dy - 440)), ab((52 + step * 10, dy - 370))], 13 * k), ([ab((26, dy - 502)), ab((34, dy - 450)), ab((24, dy - 392))], 11 * k)])
        wx = 54 if lady else 76; W0 = [(-wx + dx, dy + wy), (0 + dx, dy + wy + 12), (wx + dx, dy + wy)]; plk = dict(line=lw, border=hem, pattern=pattern, seed=seed); shoe = lambda f, tu=0.: s.boot(ab((f[0] - 8, f[1])), .92 * k, flip, tu) if boots else (s.foot(ab((f[0] - 6, f[1] - 1)), (.88 if lady else 1.04) * k, flip, tu) if naked or woman or barelegs else s.shoe(ab((f[0] - 12, f[1] - 2)), .86 * k, flip, tu)); legc = skin if naked or woman or barelegs else leg
        if pose == 'sit':          # cross-legged on the ground: one shin lies in front, the knees go out to both sides, the cloth falls over them
            hy = dy + wy
            o = [(-76, hy, 1), (-122, hy + 8), (-200, hy + 36), (-238, -22), (-226, 8, 1), (-150, 14), (-84, 6, 1), (-48, -26), (20, -46), (84, -46), (126, -30), (140, -8), (128, 12, 1), (196, 16), (246, 8), (268, -20), (258, -48), (222, hy + 36), (124, hy + 8), (76, hy, 1), (0, hy + 12)]
            F = [([(-66, hy + 8), (-130, hy + 26), (-206, -22)], [1.2, 2.4, .5]), ([(-56, hy + 14), (-110, hy + 44), (-168, 6)], [1.2, 2.4, .6]), ([(-44, hy + 18), (-80, hy + 54), (-104, 4)], [1., 2.2, .6]), ([(-26, hy + 18), (-44, hy + 44), (-50, -26)], [1., 1.8, .4]), ([(8, hy + 18), (20, hy + 34), (12, -46)], [1., 1.6, .3]), ([(36, hy + 14), (80, hy + 28), (94, -44)], [1., 2.2, .4]), ([(52, hy + 10), (128, hy + 28), (160, 8)], [1.2, 2.4, .6]), ([(62, hy + 8), (158, hy + 28), (200, 12)], [1.2, 2.4, .6]), ([(70, hy + 6), (184, hy + 26), (240, 4)], [1.2, 2.2, .6]), ([(-190, hy + 48), (-212, -26), (-200, 4)], [.4, 2., .6]), ([(148, -30), (170, -16), (176, 10)], [.4, 1.7, .5])]
            m = s.part(o, skirt, lw, F, .20, 22 * k, 0, H, pattern=pattern, keep=False, deco=(lambda: (band(H, [(-222, -6), (-150, 1), (-88, -6)], 6, 11, m='leaf'), band(H, [(-50, -37), (20, -58), (88, -57), (134, -39), (152, -10), (146, 4)], 6, 11, m='leaf'))) if hem else None); body.tones(s, m, [([(-60, hy + 12), (-120, hy + 34), (-190, 0), (-150, 8), (-90, 0), (-40, hy + 40)], .8), ([(-20, hy + 14), (20, hy + 14), (30, -56), (-30, -34)], .7), ([(60, hy + 16), (150, hy + 34), (190, 8), (156, 8), (100, -52), (50, hy + 30)], .7)], k, .16, H); s.done(m); s.P.ink(); H.ink(); s.foot(ab((-34, 6)), .92 * k, flip, 0.) if naked or woman else s.shoe(ab((-30, 4)), .74 * k, flip); q = sp([(210, -22), (120, -16), (40, -10), (-20, -9)], 60); a_, b_ = thick(q, [28, 27, 23, 18, 15]); s.part([(*a_[0], 1), *a_[8:-5:8], (*a_[-1], 1), (*b_[-1], 1), *b_[-8:5:-8], (*b_[0], 1)], legc, lw, [([(x, -36), (x - 6, -18), (x + 4, 2)], [1.5, 1.6, .3]) for x in ((30, 8, -6) if not (naked or woman) else ())] + [([(120, -8), (80, -2), (30, 2)], [.3, 1.5, .3])], .24, 14 * k, 0, H, open=(1, 3)); body.under(s, *ab((10, 6)), 300 * k)
        elif pose == 'kneel':
            # one knee on the ground, the lower leg behind it; the other thigh lies level, its knee lifts the cloth, which falls open over the shin
            nk_ = naked or woman or barelegs; K = V3(196, -214); foot_ = (164, 8)
            if boots: s.boot(ab((foot_[0] - 6, foot_[1] - 1)), .92 * k, flip)
            elif nk_: s.foot(ab(foot_), (.88 if lady else 1.) * k, flip)
            else: s.shoe(ab((foot_[0] - 8, foot_[1])), .84 * k, flip)
            hem_ = [(208, -92), (176, -70), (138, -84), (104, -52), (62, -8), (0, 6), (-70, 2), (-140, 8), (-222, 2)]; H.ink()
            F = [([(22, -230), (90, -222), (176, -226)], [1.2, 2.4, .5]), ([(30, -222), (100, -200), (182, -202)], [.8, 1.8, .4]), ([(188, -214), (160, -150), (144, -92)], [.5, 2.4, .6]), ([(194, -206), (184, -140), (178, -80)], [.5, 2., .5]), ([(180, -208), (130, -150), (108, -62)], [.4, 2.4, .6]), ([(166, -206), (96, -140), (66, -16)], [.4, 2.2, .5]), ([(120, -200), (54, -120), (22, -4)], [.3, 1.9, .4]), ([(-52, -224), (-66, -140), (-120, -44)], [1.2, 2.4, .4]), ([(-34, -222), (-34, -120), (-58, -10)], [1.1, 2.2, .5]), ([(-14, -222), (-4, -120), (-16, -4)], [1., 1.9, .4]), ([(6, -222), (24, -140), (10, -40)], [.9, 1.7, .3]), ([(-30, -26), (-110, -44), (-196, -22)], [.4, 2., .4]), ([(-60, -8), (-120, -18), (-180, -6)], [.3, 1.4, .3])]
            m = s.part([(-76, -236, 1), (-112, -170), (-128, -96), (-190, -58), (-232, -26), (-222, 2, 1), *hem_[1:-1][::-1], (208, -92, 1), (216, -160), (206, -216), (166, -244), (110, -248), (76, -236, 1), (0, -224)], skirt, lw, F, .20, 26 * k, 0, H, pattern=pattern, keep=False, deco=(lambda: band(H, [(x, y - 11) for x, y in hem_], 6, 11, m='leaf')) if hem else None)
            body.tones(s, m, [([(60, -206), (176, -206), (150, -140), (112, -66), (70, -20), (30, -110)], .7), ([(-70, -220), (-40, -220), (-46, -60), (-120, -40), (-124, -100)], .7), ([(-10, -200), (16, -200), (10, 0), (-30, 0)], .5), ([(-210, -10), (-60, -20), (-60, 6), (-216, 6)], .6)], k, .15, H); s.done(m)
            back = (lambda: s.foot(ab((-262, 8)), .86 * k, flip, 0.)) if nk_ and not boots else (lambda: s.shoe(ab((-268, 6)), .74 * k, flip, 0.) if not boots else s.boot(ab((-262, 6)), .8 * k, flip)); back()
            s.limb([(176, -110), (170, -60), (166, -20)], [27, 22, 17], legc, lw, 0 if nk_ else 3, H=H, w=12 * k); body.under(s, *ab((-10, 6)), 300 * k); body.under(s, *ab((foot_[0] + 30, foot_[1] + 5)), 92 * k)
        elif pose == 'stand':
            v_ = np.random.RandomState(seed * 7 + 3); step = step if step or feet or big > .2 else v_.uniform(.12, .75); sl, sw, bl = v_.uniform(-13, 13), v_.uniform(-14, 18), v_.uniform(.08, .26)          # slant and swing of the hem
            f0, f1 = feet or ((-46 - 26 * step, 0), (50 + 66 * step, 6)); kn = lambda f, x, front: (f[0] * .55 + x * .45 + (10 + 16 * step if front else 2), f[1] * .5 - 266 + 4 * step * front); limbs = [(f1, 32, True), (f0, -36, False)] if step else [(f0, -36, False), (f1, 32, True)]
            if dress in ('jama', 'ghagra', 'sari', 'dhoti_long'):
                y0 = {'jama': -196, 'dhoti_long': -90}.get(dress, -34); wd = {'jama': 146, 'ghagra': 176, 'sari': 104, 'dhoti_long': 110}[dress] * w_ if dress != 'ghagra' else 190; hm = [(-wd - 14 * step, y0 - 4), (-wd * .45, y0 + 9), (wd * .15 + 12 * step, y0 - 2), (wd * .62 + 30 * step, y0 + 10), (wd + 44 * step, y0 - 2)]; hm = [(x + sw, y + sl * x / wd + 5 * math.sin(i * 2.1 + seed)) for i, (x, y) in enumerate(hm)]
                if dress in ('sari', 'dhoti_long'): F = [([(40, -500), (52 + 10 * i, -340), (16 + 15 * i + 20 * step, y0 + 6)], [1., 2., .6]) for i in range(5)] + [([(-60, -496 + 40 * i), (0, -440 + 52 * i), (60, -420 + 54 * i)], [.4, 1.8, .3]) for i in range(6)]; Y_ = (lambda y: y - 56 * max(0., min(1., (-y - 200) / 300))) if lady else (lambda y: y); o = [(-74 * w_, -508, 1), (-98 * w_, -400), (-94 * w_, -240), (hm[0][0], y0, 1), *hm[1:-1], (*hm[-1], 1), (98 + 20 * step, -260), (90, -420), (74 * w_, -508, 1), (0, -496)]; o = [(x * (.94 if lady else 1), Y_(y), *c) for x, y, *c in o]; F = [([(x * (.9 if lady else 1), Y_(y)) for x, y in p], w) for p, w in F]; m = s.part(o, skirt, lw, F, .20, 28 * k, 0, H, pattern=pattern, keep=False, deco=lambda: band(H, [(x, y - 13) for x, y in hm], 8, 13, m='leaf') if hem else None); body.tones(s, m, [([(-60, -470), (20, -420), (30, -200), (-30, y0), (-80, y0), (-90, -300)], .6), ([(46, -490), (70, -340), (50, y0), (26, y0), (36, -300)], .8)], k, .15, H); s.done(m)
                else: s.pleats(H, W0, hm, int(v_.randint(12, 17)), skirt, bell=bl, **plk)
            else:          # both legs are seen below the short cloth or the short coat
                y0 = -330 if dress == 'dhoti' else -300; hm = [(-112 - 22 * step, y0 + 4), (-44 - 10 * step, y0 + 16), (10 + 10 * step, y0 - 10), (70 + 34 * step, y0 + 22), (120 + 40 * step, y0 - 2)]; hm = [(x + sw * .6, y + sl * x / 120) for x, y in hm]
                if dress == 'dhoti': F = [([(-60, -500), (-84 - 10 * step, -420), (-96 - 18 * step, y0 + 8)], [1.4, 2.4, .7]), ([(-44, -498), (-68, -420), (-84 - 14 * step, y0 + 10)], [1., 1.6, .4]), ([(-30, -496), (-50, -420), (-60 - 10 * step, y0 + 12)], [1., 2., .6]), ([(-6, -494), (-18, -420), (-26, y0 + 10)], [1., 2.2, .5])] + [([(20 + 7 * i, -496), (30 + 13 * i + 10 * step, -420), (20 + 18 * i + 24 * step, y0 + 12 - 4 * i)], np.array([1.4, 2.4, .5]) * g.uniform(.6, 1.1)) for i in range(6)] + [([(-60, -470), (0, -440), (76, -452)], [.4, 1.8, .4]), ([(-70, -430), (0, -396), (60, -404)], [.4, 1.8, .2]), ([(-74, -396), (-20, -366), (30, -368)], [.4, 1.5, .2])]; m = s.part([(-74, -508, 1), (-108 - 10 * step, -420), (hm[0][0], hm[0][1], 1), *hm[1:-1], (*hm[-1], 1), (114 + 20 * step, -430), (76, -508, 1), (0, -496)], skirt, lw, F, .20, 24 * k, 0, H, pattern=pattern, keep=False, deco=lambda: band(H, [(x, y - 11) for x, y in hm], 6, 11) if hem else None); body.tones(s, m, [([(-70, -480), (-20, -440), (-24, y0 + 6), (-60, y0 + 10), (-96, -400)], .7), ([(0, -480), (24, -440), (14, y0), (-14, y0)], .85), ([(70, -470), (92, -400), (70, y0 + 16), (56, y0 + 10)], .5)], k, .16, H); s.done(m)
                else: s.pleats(H, W0, hm, int(v_.randint(10, 15)), skirt, bell=bl, **plk)
            for f, x, front in limbs: shoe(f); body.leg(s, H, (x, -480), kn(f, x, front), f, k, lw, legc, naked or woman or barelegs)
            for f, _, _ in limbs: body.under(s, *ab((f[0] + 30, f[1] + 5)), 92 * k)
        if shield: s.shield(ab(up((-112, -700))), 150 * k, k)
        if behind: behind(ab)
        P.ink(); H.ink(); return H, ab
    # ---- animals, 1000 high, feet at (0, 1000)
    def mount(s, at, k=1., flip=False):
        """Where things on an elephant are: a function from its points to those of the picture. Back (590, 145), nape (800, 215), brow (1130, 130)."""
        H = s.at(at[0], at[1], k, 0, flip); H.o = V3(*at) * s.u - V3(590, 1000) @ H.M.T * H.k; return lambda q: tuple(H.to(q) / s.u)
    def elephant(s, at, k=1., flip=False, tone=.26, cloth=True, seed=5, legs='walk', tusks=True, pattern=True):
        """at: the ground under the point x = 590. The bull of the film (story_elephant.npz) from the side, calm, unhurt. legs: walk, stand (one forefoot lifted)."""
        H = s.at(at[0], at[1], k, 0, flip, seed); H.o = V3(*at) * s.u - V3(590, 1000) @ H.M.T * H.k; b, f, g = H.b, H.f, H.g; lw = 4. * k ** .5; z_ = max(1., k) ** .5
        if Scene.bull is None: Scene.bull = dict(np.load(os.path.join(HERE, 'story_elephant.npz')))
        Z = {n[len(legs) + 1:]: q for n, q in Scene.bull.items() if n.startswith(legs + '_')}; P_ = {n: q.astype(float) for n, q in Z.items() if q.ndim == 2 and q.shape[1] < 4}; L_ = lambda n: np.pad(np.where(Z[n + '_light'] == 0, 255, Z[n + '_light']), ((0, 0), (120, 0)), constant_values=255)
        near = P_['near']; B = lambda p, w, **z: b(p, np.asarray(w, float) * z_, **{'tone': .93 * s.pale, **z}); F_ = lambda p, w=.8, **z: f(p, np.asarray(w, float) * z_, **z)
        def tusk_(q, t):
            a_, c_ = thick(q[:, :2], q[::4, 2] * .95); o = [(*a_[0], 1), *a_[6:-3:7], (*a_[-1], 1), *c_[-4:5:-7], (*c_[0], 1)]; s.part(o, t, lw * .6, [(q[4:22:4, :2], [.2, 1.1, .2])], .2, 9 * k, 0, H)
        if tusks: tusk_(P_['tusk'], 0)
        # eye: small, under heavy folds
        e = V3(1172, 236) if legs == 'walk' else V3(1168, 238); q = lambda *p: [e + x for x in p]
        B(q((-15, 1), (-6, -6), (5, -6), (15, 2)), [.8, 2.2, 2.4, .7], dry=0.); F_(q((-14, 2), (-3, 6), (13, 3)), [.6, 1.2, .5]); [B(q((-5 + i, 0), (3 + i, -1 + i * .4)), 2.4, dry=0., n=10) for i in range(3)]
        for d, w in ((((-24, 0), (-6, -15), (20, -6)), 1.4), (((-28, -8), (-8, -25), (18, -17)), 1.), (((-20, 9), (0, 15), (20, 7)), 1.2), (((-24, 17), (0, 26), (24, 17)), .9), (((-34, 2), (-48, 10), (-58, 24)), .8), (((-32, 10), (-44, 22), (-48, 36)), .7)): F_(q(*d), [.2, w, .2])
        # the rings of the trunk go round it between its two edges; the folds of the cheek
        mt = H.inside(near); T_ = []; x0 = near[near[:, 1] > 620]; tr = x0[(x0[:, 0] > 1205)]
        for y in np.arange(470, 900, 21):
            r = near[(abs(near[:, 1] - y) < 9) & (near[:, 0] > 1195)]
            if len(r) < 2: continue
            a_, c_ = r[:, 0].min(), r[:, 0].max(); a_ = max(a_, 1212) if y < 560 else a_; w_ = c_ - a_
            if w_ < 20: continue
            z = g.uniform(.38, .8); T_.append(([(c_ - 2, y - 3), (c_ - w_ * z * .5, y + 7 + g.normal() * 2), (c_ - w_ * z, y + 4)], np.array([1.7, 1.3, .2]) * g.uniform(.6, 1.2))); g.rand() < .5 and T_.append(([(a_ + 2, y + 6), (a_ + w_ * .2, y + 10)], [1.4, .2]))
        for i in range(7): T_.append(([(1348 - 3 * abs(i - 4), 330 + 21 * i), (1310, 336 + 21 * i + g.normal() * 3), (1268 + g.normal() * 14, 328 + 21 * i)], np.array([1.5, 1.2, .2]) * g.uniform(.5, 1.1)))
        T_ += [([(1176, 452), (1196, 490), (1222, 508)], [.4, 2.2, .4]), ([(1096, 440), (1130, 420), (1168, 424)], [.3, 1.8, .3]), ([(1142, 150), (1120, 190), (1124, 240)], [.2, 1.3, .2]), ([(1060, 330), (1080, 390), (1076, 440)], [.2, 1.5, .2])]
        # ear with its veins and the rolled upper edge, all torn and thin below
        o = P_['ear']; oc = o.mean(0); root = o[np.argmax(o[:, 0])] * (1, 0) + (-14, oc[1] - 40); vein = []
        for a_ in np.linspace(.55, 1.42, 8): d = V3(-math.sin(a_ * 2.05), -math.cos(a_ * 2.05) * -1 if False else math.cos(a_ * 2.05) * -1); p = root + d * 40; z = root + d * g.uniform(110, 150); vein.append(([p, (p + z) / 2 + (g.normal() * 5, 4), z], np.array([.3, 1.5, .2]) * g.uniform(.6, 1.1)))
        s.fuse(H, [o], tone * 1.12, lw * .85, .24, 16 * k, vein, light=L_('ear'))
        # a string of beads over the brow, and the great cloth with border and tassels
        if cloth:
            H.pearls([(1010, 122), (1070, 158), (1134, 168), (1183, 156)], 7.); H.pearls([(1006, 138), (1070, 174), (1136, 184), (1190, 173)], 5.); H.ink()
            up = lambda x: np.interp(x, *(lambda r: (r[np.argsort(r[:, 0]), 0], r[np.argsort(r[:, 0]), 1]))(near[(near[:, 1] < 330) & (near[:, 0] < 1000)])); xs = np.linspace(400, 766, 8)
            o = [(400, up(400) - 5, 1), *[(x, up(x) - 7) for x in xs[1:-1]], (766, up(766) - 5, 1), (778, 330), (786, 460), (782, 566, 1), (690, 588), (590, 596), (480, 592), (372, 574, 1), (370, 460), (384, 320)]; edge = [(400, 300), (388, 460), (391, 556), (480, 573), (590, 577), (690, 569), (764, 549), (768, 460), (760, 300)]
            s.part(o, .10, lw, [([(450, 170), (430, 320), (440, 520)], [.6, 2.6, .5]), ([(520, 160), (510, 300), (516, 420)], [.4, 1.8, .4]), ([(640, 170), (652, 340), (644, 540)], [.6, 2.4, .5]), ([(716, 190), (730, 340), (722, 480)], [.5, 2., .4]), ([(580, 420), (574, 500), (584, 560)], [.3, 1.8, .4])], .22, 40 * k, 0, H, deco=lambda: band(H, edge, 13, 22, m='flower', lw=1.8), pattern=(70 * k, 1.4 * k ** .5) if pattern else None); H.ink()
            for i in range(11): t_ = i / 10; x = 380 + 396 * t_; tassel(H, (x, np.interp(x, (372, 480, 590, 690, 782), (580, 598, 602, 594, 572))), 46, 17)
            H.ink()
        # toenails, then the body with the near legs, its light and the wrinkles of the hide
        def nails(poly):
            low = poly[poly[:, 1] > 950]
            for on in ([low[:, 0] < 560, low[:, 0] >= 560] if np.ptp(low[:, 0]) > 250 else [low[:, 0] > 0]):
                c = low[on]
                if len(c) < 6 or c[:, 1].max() < 984: continue          # a lifted foot is seen from its sole
                x1 = c[:, 0].max(); y1 = c[c[:, 0] > x1 - 40][:, 1].max()
                for j, w in enumerate((17, 21, 18)): x = x1 - 12 - 24 * j; B([(x - w / 2, y1 - 5), (x - w / 2 + 1, y1 - 19), (x + w / 4, y1 - 22 + j), (x + w / 2, y1 - 7)], [.7, 1.4, 1.3, .7], dry=.1)
        nails(near); H.ink(); bk = V3(*near[near[:, 0].argmin()]); y0 = 350; tl = near[(abs(near[:, 1] - y0) < 12)][:, 0].min(); B([(tl + 8, y0 - 24), (tl - 14, y0 + 40), (tl - 20, y0 + 170), (tl - 16, y0 + 350)], [4.4, 5., 4., 3.6], dry=.05, ends=(.1, .05)); [B([(tl - 16, y0 + 322), (tl - 24 + 6 * i, y0 + 390), (tl - 30 + 11 * i, y0 + 460)], [1., 3., .4], dry=.7) for i in range(4)]; H.hairs([(tl - 20, y0 + 322), (tl - 34, y0 + 390), (tl - 36, y0 + 462)], [(tl - 10, y0 + 322), (tl, y0 + 390), (tl + 6, y0 + 456)], 34, 1.6, stray=6); H.ink()
        W_ = lambda p, w: T_.append((p, np.array([.2, w, .2]) * g.uniform(.7, 1.2)))
        for i in range(9): x = 400 + 44 * i + g.normal() * 9; W_([(x, 606 - g.rand() * 10), (x + 10, 620), (x + 8 + g.normal() * 6, 634)], 1.2)
        for i in range(6): x = 418 + 15 * i; W_([(x + 20, 500 + 8 * i), (x + 6, 550 + 5 * i), (x - 10, 600 + 2 * i)], 1.7)       # the flank before the thigh
        for i in range(7): W_([(190 + 14 * i, 430 + 26 * i), (240 + 12 * i, 440 + 27 * i), (296 + 8 * i, 432 + 27 * i)], 1.2)
        for i in range(5): W_([(752 + 5 * i, 676 + 24 * i), (800, 690 + 24 * i), (838 - 3 * i, 678 + 24 * i)], 1.5)
        for i in range(4): W_([(804 + 22 * i, 420 + 24 * i), (780 + 24 * i, 480 + 18 * i), (772 + 26 * i, 530 + 12 * i)], 1.6)
        for q_ in (near,):          # small wrinkles at the ankles
            for lo_, hi_ in ((0, 420), (700, 900)):
                for y in (880, 896, 912): r = q_[(abs(q_[:, 1] - y) < 9) & (q_[:, 0] > lo_) & (q_[:, 0] < hi_)]; len(r) > 1 and W_([(r[:, 0].min() + 6, y), (r[:, 0].mean(), y + 7), (r[:, 0].max() - 5, y - 2)], 1.2)
        T_ = [(p, w) for p, w in T_ if all(mt[int(np.clip(H.to(q_)[1], 0, s.B.H - 1)), int(np.clip(H.to(q_)[0], 0, s.B.W - 1))] for q_ in p)]
        s.fuse(H, [near], tone, lw, .26, 0, T_, light=L_('near')); H.ink()
        for n in ('farfore', 'farhind'):
            q_ = P_[n]; nails(q_); H.ink(); x_ = lambda y: q_[abs(q_[:, 1] - y) < 9][:, 0]; s.fuse(H, [q_], tone * 1.5 + .06, lw * .85, .24, 0, [([(x_(y).min() + 6, y), (x_(y).mean(), y + 7), (x_(y).max() - 5, y - 2)], [.2, 1.3, .2]) for y in (720, 744, 768, 880, 900)], light=L_(n))
        if tusks: tusk_(P_['tusk_far'], .12)
        H.ink(); return H
    # legs: elbow (stifle), knee (hock), fetlock, hoof; first the two near legs, then the far ones
    LEGS = {'stand': (((686, 600), (681, 750), (682, 886), (700, 926)), ((284, 580), (228, 748), (234, 886), (252, 926)), ((722, 596), (726, 748), (728, 884), (747, 924)), ((334, 585), (304, 748), (308, 884), (326, 924))),
            'walk': (((694, 596), (790, 664), (770, 784), (752, 820)), ((276, 580), (196, 742), (170, 872), (182, 914)), ((716, 596), (708, 750), (706, 886), (725, 926)), ((338, 585), (330, 752), (352, 886), (372, 926))),
            'gallop': (((704, 590), (836, 690), (934, 796), (962, 826)), ((262, 560), (122, 690), (22, 782), (-6, 812)), ((708, 600), (742, 752), (742, 884), (760, 924)), ((290, 570), (176, 716), (96, 826), (74, 862)))}
    FORE = (((0., 44, 38), (.35, 34, 30), (.7, 22, 21), (.93, 22, 18)), ((.08, 23, 19), (.3, 14, 15), (.7, 13, 15), (.93, 16, 21)), ((.35, 15, 18), (1.02, 21, 19)))
    HIND = (((-.12, 40, 60), (.04, 66, 68), (.3, 54, 50), (.6, 32, 31), (.82, 21, 22), (.96, 22, 34)), ((.12, 22, 25), (.4, 16, 17), (.8, 15, 17), (.95, 17, 23)), ((.35, 15, 19), (1.02, 21, 19)))
    def leg(s, J, form):
        """Outline of a leg with its joints, and the hoof."""
        J = [V3(*q) for q in J]; d = [unit(b - a) for a, b in zip(J, J[1:])]; F, B = [], []
        for i, seg in enumerate(form):
            for t, a, b in seg: e = unit(d[i] * (1 - max(0, t - .75) * 1.6) + (d[i + 1] * max(0, t - .75) * 1.6 if i + 1 < len(d) else 0) + (d[i - 1] * max(0, .25 - t) * 1.6 if i else 0)); n = V3(e[1], -e[0]); p = J[i] + (J[i + 1] - J[i]) * t; F.append(p + n * a); B.append(p - n * b)
        n = V3(d[2][1], -d[2][0]); c = J[3]; flat = c[1] > 900; h = [c + n * 23, c + (46, 34) if flat else c + d[2] * 36 + n * 34, c + (-22, 34) if flat else c + d[2] * 32 - n * 20, c - n * 21]; return np.array(F + B[::-1]), np.array(h)
    def fuse(s, H, polys, tone, line, shade=.26, w=40, folds=(), dry=.45, deco=None, D=None, light=None):
        """Several outlines that are one body: only the outer contour is drawn, swelling on the side away from the light."""
        Q = [np.r_[q, q[:1]] if isinstance(q, np.ndarray) and len(q) > 40 else np.asarray(sp([*q, q[0]], 40 + 24 * len(q))) for q in polys]; M = [H.inside(q) for q in Q]; E = [nd.binary_erosion(m, iterations=max(2, int(2 * s.u))) for m in M]; deco and deco(); s.P.ink(); H.ink()
        for i, q in enumerate(Q):
            r = H.to(q); a = np.sign(np.sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1])); x, y = np.clip(r[:, 0], 0, s.B.W - 1).astype(int), np.clip(r[:, 1], 0, s.B.H - 1).astype(int); on = np.ones(len(q), bool)
            for j, m in enumerate(E):
                if j != i: on &= ~m[y, x]
            d = np.gradient(r, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; n = np.stack([d[:, 1], -d[:, 0]], 1) * a; k = nd.gaussian_filter1d(.32 + .95 * np.clip(.5 - .5 * n @ L, 0, 1) ** 1.3, 5, mode='wrap'); st = 0 if on.all() else int(np.argmin(on)); o = np.roll(np.arange(len(q)), -st); on = on[o]; c = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
            for z0, z1 in zip(c[::2], c[1::2]):
                if z1 - z0 < 5: continue
                cut = [z0]; l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[o], axis=0), axis=1))]
                while l_[z1 - 1] - l_[cut[-1]] > 330: cut.append(int(np.searchsorted(l_, l_[cut[-1]] + s.g.uniform(170, 300))))
                for a_, b_ in zip(cut, cut[1:] + [z1]): part = o[max(z0, a_ - 2):min(z1, b_ + 3)]; len(part) > 4 and s.B.stroke(r[part], 1.3 * line * k[part] * press(len(part), s.g), .93 * s.pale, dry=dry * s.g.uniform(.8, 1.5), ends=(.08, .26), dt=.003)
        for q, k in folds: H.b(q, np.asarray(k, float), dry=s.g.uniform(.5, .9), ends=(.15, .6), tone=.9 * s.pale)
        m = np.any(M, 0); tone and s.wash(m, None, .1, tone * s.pale); T = s.dark(m, w) if w else np.zeros_like(s.B.A)
        for q, v, rr in D or (): np.maximum(T, g1(H.inside(sp(q, 60)).astype(f4), rr * H.k) * v, out=T)
        if light is not None:          # the light of the model: broad and soft over the muscles
            yy, xx = np.nonzero(m); p = ((np.stack([xx, yy], 1) - H.o) @ H.M) / H.k; T = np.zeros_like(s.B.A); v = 1 - nd.map_coordinates(light.astype(f4) / 255, [p[:, 1], p[:, 0] + 120], order=1, mode='constant', cval=1.); T[yy, xx] = np.maximum(np.clip(v, 0, 1), .5 * T[yy, xx]); [s.wash(m, T, lo, a * shade * s.pale, .65, rim=.42, soften=3, wet=.05) for lo, a in ((.27, .75), (.43, 1.15), (.60, .7))]; s.done(m); return m
        s.wash(m, T, .30, shade * s.pale, .65); s.wash(m, T, .62, shade * 1.2 * s.pale, .7); s.done(m); return m
    def horse(s, at, k=1., flip=False, legs='stand', tone=.12, hair=.93, cloth=True, seed=6, rear=0., hoof=True, reins=None):
        """at: the ground under the point x = 460. A Marwari from the side: ears curved to each other, dry head, arched neck, deep chest, clean joints. legs: stand, walk (the lifted foreleg of a proud horse), gallop. reins: a point of the picture, the hand."""
        H = s.at(at[0], at[1], k, math.radians(rear) * (-1 if not flip else 1), flip, seed); H.o = V3(*at) * s.u - V3(460, 960) @ H.M.T * H.k; b, f, g = H.b, H.f, H.g; p_ = s.pale; lw = 3. * k ** .5; z_ = max(1., k) ** .6; B = lambda p, w, **z: b(p, np.asarray(w, float) * z_, tone=.93 * p_, **z); fast = legs == 'gallop'; F_ = lambda p, w=.8, **z: f(p, np.asarray(w, float) * z_, **z)
        if s.model is None: Scene.model = dict(np.load(os.path.join(HERE, 'story_horse.npz')))
        # the head after the film horse, seen from the side. Eye: narrow, almost all dark, under a lid with lashes, on the ridge of its socket
        up_, dn_ = sp([(820, 201), (828, 196), (836, 195), (843, 199), (847, 206)], 50), sp([(820, 201), (829, 203.5), (839, 206.5), (847, 206)], 50)
        for t in np.linspace(.04, .96, 9): q = up_ * (1 - t) + dn_ * t; on = np.hypot(q[:, 0] - 838, q[:, 1] - 199.2) > 1.1; on[:3] = on[-3:] = False; c = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); [F_(q[x0:x1], .7, raw=True, wob=.02) for x0, x1 in zip(c[::2], c[1::2]) if x1 - x0 > 2]
        B(up_[::6], [.4, 1.3, 1.7, 1.4, .5], dry=0.); F_(dn_[::6], [.2, .6, .6, .4]); F_([(813, 198), (823, 189), (836, 186), (847, 191), (853, 201)], [.2, 1., 1.2, 1., .2]); F_([(822, 209), (833, 214), (845, 213)], [.1, .8, .1]); F_([(821, 201), (814, 204)], [.8, .1], n=8); [F_([up_[a_], up_[a_] + (2.5 + a_ * .05, 3.5 - a_ * .02), up_[a_] + (4. + a_ * .07, 8.5)], [.8, .5, .1], n=6) for a_ in (22, 28, 34, 40, 45)]
        # forelock, bones of the face, nostril, lips
        H.hairs([(804, 152), (820, 164), (838, 182), (850, 206)], [(822, 150), (842, 166), (858, 190), (870, 226)], 34, .9, stray=4); [b([(806 + 4 * a_, 152), (824 + 5 * a_, 163), (842 + 3.4 * a_, 180), (851 + 4 * a_, 202 + 6 * a_)], np.array([1.2, 2.6, 1.8, .3]) * z_ * .8, dry=.75, tone=hair * p_) for a_ in range(5)]
        for q, w in (([(846, 226), (856, 248), (868, 272)], [.1, 1.2, .1]), ([(862, 292), (874, 312)], [.1, .7, .1]), ([(836, 222), (838, 244), (828, 264)], [.1, 1., .1]), ([(812, 182), (806, 172)], [.6, .1]), ([(888, 340), (880, 344), (877, 352)], [.1, .8, .1]), ([(874, 262), (884, 284)], [.1, .6, .1])): F_(q, w)
        B([(902, 361), (904, 351), (910, 346), (916, 350)], [.4, 2.2, 2.4, .5], dry=.05); F_([(916, 350), (917, 358), (911, 363)], [.5, .6, .1]); F_([(897, 364), (897, 350), (905, 340), (916, 341)], [.1, 1., 1., .1]); B([(923, 377), (912, 375), (900, 371), (888, 365)], [.9, 1.3, 1., .3], dry=.1); F_([(906, 380), (898, 377)], [.6, .1], n=6); [F_([(908 + 3 * a_, 367 + (a_ % 2) * 3), (909 + 3 * a_, 368 + (a_ % 2) * 3)], .6, n=3) for a_ in range(4)]; [F_([(884 + 5 * a_, 374 + 2 * a_), (882 + 5 * a_, 381 + 2 * a_)], [.4, .1], n=4) for a_ in range(4)]
        for q, w in (([(784, 188), (808, 183), (822, 176)], 3.4), ([(788, 192), (800, 236), (836, 304), (880, 356)], 3.3), ([(840, 318), (866, 312), (896, 300)], 3.6)): band(H, q, w, 9, 1.2, lw=.9 * z_)
        a = np.linspace(0, 6.3, 14); F_(np.stack([881 + 6 * np.cos(a), 361 + 7 * np.sin(a)], 1), 1.4, raw=True); H.ink(tone=.95 * p_)
        # ears: they turn to each other, as only the horses of Marwar have them
        sh_ = lambda q, x, y, c=.9: [(q[0][0] + x + (a_ - q[0][0]) * c, q[0][1] + y + (b_ - q[0][1]) * c) for a_, b_ in q]; near_ = sh_([(796, 176), (784, 152), (786, 128), (802, 108), (826, 98), (815, 116), (817, 138), (813, 170)], -4, -18); far_ = sh_([(822, 170), (829, 148), (829, 126), (822, 106), (842, 112), (854, 130), (854, 152), (844, 176)], -13, -14)
        F_([(794, 146), (793, 122), (804, 102)], [.4, 1.8, .4]); H.hairs([(795, 150), (792, 126), (800, 104)], [(806, 150), (805, 126), (808, 106)], 14, .7, stray=2.5); H.hairs([(815, 150), (821, 132), (818, 110)], [(822, 154), (828, 134), (825, 110)], 11, .7, stray=2.5); H.ink(tone=.9 * p_); s.part(near_, tone, lw * .75, (), .3, 8 * k, 0, H); s.part(far_, tone * 1.6 + .05, lw * .65, (), .3, 8 * k, 0, H)
        s.fuse(H, [[(796, 150), (806, 148), (822, 158), (842, 180), (854, 200), (862, 220), (870, 240), (880, 264), (890, 286), (901, 307), (912, 326), (920, 340), (925, 353), (926, 366), (923, 379), (914, 385), (902, 382), (890, 375), (878, 369), (871, 360), (869, 349), (857, 334), (842, 319), (822, 304), (806, 294), (790, 287), (774, 270), (765, 244), (764, 216), (772, 184)]], tone, lw * .72, .26, 0, [([(774, 272), (792, 284), (814, 280), (830, 264)], [.8, 1.8, 1.2, .2])], light=s.model['head_light'])
        if reins is not None:
            h_ = V3(*reins); m_ = s.P; t0 = H.to((880, 362)) / s.u
            for a_, (sag, t1) in enumerate(((16, (0, -5)), (46, (2, 9)))): q = sp([t0, t0 + (h_ + t1 - t0) * .33 + (0, sag * k * .85), t0 + (h_ + t1 - t0) * .68 + (0, sag * k * .8), h_ + t1], 80); band(m_, q, 3.6 * k ** .5, 13, 1.1, lw=1.); m_.ink(); s.wash(m_.inside(np.concatenate([q + (0, 4 * k ** .5), (q - (0, 4 * k ** .5))[::-1]])), None, .1, .05); s.done(m_.inside(np.concatenate([q + (0, 4.4 * k ** .5), (q - (0, 4.4 * k ** .5))[::-1]])))
        # forelock, mane, tail
        root = sp([(790, 158), (736, 176), (686, 220), (648, 280), (616, 338)], 60)
        for t in np.sort(g.uniform(0, 1, 34)):
            q = root[int(t * 59)] + (3, 5); l = g.uniform(60, 125) * (1.3 if fast else 1); d = unit(V3(-1, (.05 if fast else .62) + g.normal() * .25)) if fast else unit(V3(-.35 + g.normal() * .22, 1)); m = V3(d[1], -d[0]) * 14 * (1 if not fast else 1.3); z = q + d * l; A = [q, q + d * l * .35 + m, q + d * l * .7 + m * .6, z]; g.rand() < .7 and b(A, np.array([1.4, 4.4, 2.8, .4]) * g.uniform(.6, 1.2) * z_, dry=g.uniform(.5, .9), tone=hair * p_, ends=(.04, .6)); H.hairs([A[0] + (-4, 0), A[1] + (-4, -6), A[2] + (-2, -8), z + (-3, -8)], [A[0] + (4, 2), A[1] + (4, 6), A[2] + (4, 8), z + (4, 14)], 9, .9, stray=8)
        H.ink(tone=hair * p_)
        for i in range(30): t = g.rand(); z = ([(206, 446), (130, 412 + 40 * t), (40, 420 + 70 * t), (-60 - 50 * g.rand(), 470 + 130 * t)] if fast else [(206, 436), (172, 428 + 26 * t), (142 - 20 * t, 500 + 40 * t), (130 - 18 * t, 640), (112 + 54 * t, 770 + 90 * g.rand())]); z = [V3(*q) + g.normal(size=2) * 6 * min(j, 1) for j, q in enumerate(z)]; i % 2 and b(z, np.interp(np.linspace(0, 1, len(z)), (0, .35, .7, 1), (2.4, 7., 5., .5)) * g.uniform(.5, 1.1) * z_, dry=g.uniform(.6, .95), tone=hair * p_, ends=(.04, .55)); H.hairs([q + (0, -7) for q in z], [q + (0, 9) for q in z], 9, 1., stray=13)
        H.ink(tone=hair * p_)
        # saddle cloth with border and tassels, breast strap
        if cloth:
            o = [(420, 380, 1), (560, 374, 1), (586, 460), (580, 560), (566, 600, 1), (470, 616), (396, 598, 1), (392, 480)]; e_ = [(412, 390), (404, 480), (410, 586), (470, 602), (554, 588), (568, 540), (572, 460), (556, 384)]; q = sp(e_, 100); bm = H.inside(np.concatenate([sp([V3(*x) + unit(V3(488, 480) - x) * -9 for x in e_], 60), sp([V3(*x) + unit(V3(488, 480) - x) * 9 for x in e_], 60)[::-1]])); band(H, e_, 8, 13, m='flower', lw=1.4 * z_); H.ink(); s.wash(bm, None, .1, .06); keep = s.B.cover.copy(); np.maximum(s.B.cover, bm.astype(f4), out=s.B.cover); s.part(o, .78, lw, (), .2, 24 * k, 0, H, keep=False); s.B.cover[:] = keep; s.done(s.P.H.inside(H.q(o)) if False else H.inside(sp([x[:2] for x in o] + [o[0][:2]], 90)))
            for i in range(7): tassel(H, (410 + 25 * i, 606 + 5 * math.sin(i / 2)), 30, 10)
            H.ink(); st = [(764, 508), (690, 560), (580, 540)]; band(H, st, 7, 12, m='flower', lw=1.3 * z_); H.ink(); q = sp(st, 60); s.done(H.inside(np.concatenate([q + (0, 7.5), (q - (0, 7.5))[::-1]])))
        Z = {n[len(legs) + 1:]: q.astype(float) if q.ndim == 2 and q.shape[1] == 2 else q for n, q in s.model.items() if n.startswith(legs + '_')}; dy = 0 if not fast else 20
        hoofs = lambda n, t: (s.fuse(H, [Z[n]], t, lw * .75, .2, 8 * k), [f([Z[n].min(0) * (1 - x) + Z[n].max(0) * x + (0, 0), Z[n].min(0) * (1 - x) + Z[n].max(0) * x + (3, 3)], .3, n=4) for x in ()])
        neck = [(800, 156), (756, 156), (702, 194), (658, 256), (627, 326), (598, 384 + dy), (560, 424 + dy), (610, 500), (690, 560), (744, 520), (762, 474 + dy), (757, 410), (764, 350), (780, 306), (800, 250)]; kx, hx = V3(*s.LEGS[legs][0][1]), V3(*s.LEGS[legs][1][1])
        [hoofs(n, .7) for n in ('hoof_nf', 'hoof_nh')]
        folds = [([(616, 380), (664, 436), (712, 520)], [.3, 1.7, .3]), ([(622, 480), (612, 540), (628, 590)], [.3, 1.9, .3]), ([(780, 340), (740, 400), (716, 470)], [.5, 2.2, .4]), ([(748, 256), (710, 330), (680, 400)], [.2, 1.4, .2]), ([(384, 470), (398, 520), (388, 586)], [.2, 1.5, .2])]
        if not fast: folds += [([(300, 424), (264, 470), (250, 530)], [.2, 1.5, .2]), ([(214, 500), (222, 580), (236, 640)], [.2, 1.6, .2]), ([(300, 660), (270, 700), (236, 716)], [.2, 1.4, .2]), ([(352, 560), (356, 600), (336, 640)], [.2, 1.3, .2])]
        T = np.zeros_like(s.B.A)
        s.fuse(H, [neck, Z['near']], tone, lw, .26, 0, folds, D=(([(790, 300), (764, 350), (756, 430), (716, 440), (736, 350), (764, 296)], .8, 16), ([(700, 212), (664, 268), (634, 330), (664, 340), (700, 270), (740, 216)], .6, 12)), light=np.where(Z['near_light'] == 127, 255, Z['near_light']))
        H.ink()
        for a_, h_ in (('farfore', 'hoof_ff'), ('farhind', 'hoof_fh')): hoofs(h_, .72); s.fuse(H, [Z[a_]], tone * 1.7 + .10, lw * .8, .24, 0, light=np.where(Z[a_ + '_light'] == 127, 255, Z[a_ + '_light']))
        H.ink(); return H
    def rider(s, H, k, flip=False, lean=0., near=None, far=None, hands=('fist', 'fist'), seat=(478, 384), coat=.2, skirt=.03, spread=None, **z):
        """A man in the saddle of horse(): the same words as man(). near, far in his own points, the saddle at (0, -500)."""
        a = H.to(seat) / s.u; m = 1.02 * k * .74; P0 = s.at(a[0], a[1] + 505 * m, m, 0, flip); lw = 3.2 * k ** .5; to = lambda p: tuple(P0.to(p) / s.u); sh = z.pop('shield', False); bh = z.pop('behind', None); l_, r_ = to((-78, -540)), to((78, -540)); l_, r_ = (r_, l_) if flip else (l_, r_)
        if z.pop('sword', False): s.talwar(to((60, -512)), math.radians(80) * (-1 if flip else 1), 320 * m, m * 1.05, flip)
        s.man((a[0], a[1] + 505 * m), m, flip, 'ride', lean, near, far, hands, coat=coat, skirt=skirt, belt=z.pop('belt', False) or bool(sh), **z); s.sash(l_, r_, 40 * m, z.get('sash', 0.), 4, [([to((30, -502)), to((36, -440)), to((24, -372))], 13 * m)])
        s.shoe(to((86, -92)), .66 * m, flip); s.P.ink(); hm = spread or [(-226, -262), (-110, -234), (20, -226), (150, -216)]
        s.pleats(P0, [(-78, -506), (0, -494), (78, -506)], hm, 13, skirt, lw, side=([(-160, -436), (-208, -340)], [(170, -310), (146, -430)]), pattern=z.get('pattern'), seed=z.get('seed', 3)); s.limb([(60, -330), (120, -230), (100, -110)], [44, 32, 24], .14, lw, 5, H=P0, w=14 * m); s.P.ink()
        if sh: s.shield(to((-98, -690)), 150 * m, m)
        bh and bh(to)
    # ---- more things
    def tent(s, at, w, h, tone=.06, door=True):
        x, y = at; F = [([(x, y - h), (x + w * t * .5, y - h * .7), (x + w * t, y - h * .46)], [.6, 1.8, .5]) for t in (-.7, -.35, .3, .66)]
        if door: s.part([(x - w * .16, y - h * .42, 1), (x + w * .02, y - h * .42, 1), (x + w * .06, y, 1), (x - w * .24, y, 1)], .6, 2.4, (), .2, 8)
        s.part([(x - w, y - h * .46, 1), (x - w * .4, y - h * .72), (x, y - h, 1), (x + w * .4, y - h * .72), (x + w, y - h * .46, 1), (x + w * .5, y - h * .42), (x, y - h * .40), (x - w * .5, y - h * .42)], tone, 3., F, .22, w * .12, deco=lambda: band(s.P, [(x - w * .96, y - h * .475), (x, y - h * .43), (x + w * .96, y - h * .475)], 6, 12, m='leaf')); s.part([(x - w * .92, y - h * .44, 1), (x + w * .92, y - h * .44, 1), (x + w * .98, y, 1), (x - w * .98, y, 1)], tone, 2.6, [([(x + w * t, y - h * .42), (x + w * t * 1.04, y - 6)], [.6, 1.6, .5]) for t in (-.7, -.45, .3, .52, .76)], .2, w * .1); [s.P.b([(x + d * w * .96, y - h * .45), (x + d * w * 1.3, y - 2)], 1.3, tone=.7 * s.pale, dry=.4) for d in (-1, 1)]; s.P.b([(x, y - h), (x, y - h - 26)], [2.6, 1.6], tone=.9 * s.pale, dry=.1); s.P.ink()
    def flag(s, foot, top, l=120, tone=.3, saffron=0.): x, y = top; s.part([(x, y, 1), (x + l * .4, y + 10), (x + l, y + l * .22, 1), (x + l * .4, y + l * .36), (x, y + l * .5, 1)], tone, 2.4, [([(x + 6, y + l * .2), (x + l * .4, y + l * .22), (x + l * .8, y + l * .24)], [.5, 1.6, .3])], .2, 10, saffron); s.P.b([foot, (x, y - 20)], [2.4, 2.], tone=.9 * s.pale, dry=.4); s.P.ink()
    def army(s, y, x0, x1, n, h=60, tone=.4, spears=True, flags=0, foot=0., flip=False, gait='walk'):
        """A far row in the flat, wet brush: riders on the horses of the kit, men on foot between them (foot: their share), each with a thin gap of paper to the one behind. h: height of a man's head above the ground, about 1.5 of a man on foot."""
        from PIL import Image, ImageDraw
        if s.model is None: Scene.model = dict(np.load(os.path.join(HERE, 'story_horse.npz')))
        g = s.g; Z = s.model; im = Image.new('L', (s.B.W, s.B.H)); dr = ImageDraw.Draw(im); k = h / 940 * 1.0; u = s.u; sg = -1 if flip else 1; hd = [(800, 156), (760, 130), (790, 90), (812, 84), (830, 140), (862, 220), (901, 307), (926, 366), (914, 385), (878, 369), (822, 304), (774, 270), (764, 350), (762, 474), (744, 520), (690, 560), (610, 500), (560, 424), (598, 384), (658, 256), (702, 194)]
        for z in np.sort(g.uniform(-.5, .5, n)):
            i = g.rand(); x = x0 + (x1 - x0) * i; yy = y + z * h * .34; v = int(255 * np.clip(g.uniform(.62, 1.) * (1 - .25 * (.5 - z)), 0, 1)); walk = g.rand() < foot; kk = k * g.uniform(.94, 1.06); at = lambda q, cx=460.: [tuple(p) for p in (np.stack([(np.asarray(q, float)[:, 0] - cx) * sg * kk + x, (np.asarray(q, float)[:, 1] - 960) * kk + yy], 1) * u)]
            def shape(q, w=v, cx=460.):
                p = at(q, cx); dr.polygon(p, fill=w)
            def group(L_, cx=460.):
                for q in L_: p = at(q, cx); dr.line(p + p[:2], fill=0, width=max(2, int(2.2 * u)))
                for q, w in zip(L_, W_): dr.polygon(at(q, cx), fill=int(v * w))
            tl = g.normal() * 16
            if walk:
                st = g.uniform(30, 90); q = [[(-st, 960), (-st + 44, 960), (0, 560), (40, 540), (-50, 520)], [(st - 20, 960), (st + 40, 960), (st + 10, 780), (60, 540), (-20, 540)], [(-90, 700), (100, 690), (70, 470), (-64, 470)], [(-70, 480), (-88, 300), (-50, 218), (30, 214), (76, 290), (70, 480)], [(-34, 214), (-40, 140), (0, 96), (46, 130), (44, 190), (20, 222)], [(-52, 140), (-40, 84), (10, 66), (56, 96), (54, 136)], [(20, 270), (110, 380), (150, 330), (120, 300), (60, 236)]]; W_ = [1, 1, .6, .8, .8, 1, .8]; cx = 0.
            else:
                gt = gait if g.rand() < .7 else 'stand'; q = [Z[gt + '_farfore'], Z[gt + '_farhind'], Z[gt + '_near'], hd, [(210, 440), (140, 420), (100, 560), (116, 760), (160, 740), (176, 520)], [(400, 380), (352, 500), (346, 590), (590, 590), (556, 400)], [(470, 560), (540, 560), (520, 700), (560, 716), (470, 720)], [(420, 400), (404, 250), (440, 166), (520, 164), (556, 270), (544, 400)], [(456, 170), (450, 100), (490, 62), (536, 90), (536, 150), (510, 178)], [(436, 104), (450, 46), (500, 26), (548, 56), (548, 98)], [(510, 220), (610, 330), (672, 300), (660, 268), (560, 186)]]; W_ = [1, 1, .9, .95, 1.2, .55, .9, .75, .75, 1.1, .75]; cx = 460.
            v = min(v, 210); group(q, cx)
            if spears and g.rand() < .62: X = (128, 640)[not walk]; Y = (320, 300)[not walk]; l = g.uniform(500, 640); p = at([(X - tl, Y + 260), (X + tl, Y - l)], cx); dr.line(p, fill=v, width=max(1, int(1.5 * u))); e = np.array(p[1]); dr.polygon([tuple(e + (-3.2 * u, 0)), tuple(e + (0, -h * .16 * u)), tuple(e + (3.2 * u, 0)), tuple(e + (0, h * .03 * u))], fill=v)
        for i in range(flags):
            x = x0 + (x1 - x0) * (i + .5) / flags + g.normal() * 20; t_ = y - h * 1.9; w = h * g.uniform(.6, .8); q = sp([(x, t_), (x + w * .4, t_ + h * .05), (x + w, t_ + h * .14), (x + w * .5, t_ + h * .24), (x, t_ + h * .34)], 40); dr.line([(x * u, y * u), (x * u, (t_ - h * .08) * u)], fill=200, width=max(1, int(1.7 * u))); dr.polygon([tuple(p * u) for p in q], fill=190)
        a = g1(np.asarray(im).astype(f4) / 255, .5 * u); ys = np.flatnonzero(a.max(1) > .02)
        if not len(ys): return
        y0_, y1_ = max(ys[0] - 4, 0), min(ys[-1] + 4, s.B.H); c = np.s_[y0_:y1_]; low = np.clip(1.15 - .55 * soft(np.clip((s.y[c] - (y - h * .30)) / (h * .42), 0, 1)), .25, 1.); q = np.clip(a[c] * tone * s.pale * 1.5 * low * (1 + .22 * s.N[1][c] + .12 * s.N[0][c]) * (1 + .05 * s.B.grain[c]), 0, 1).astype(f4); s.B.ink((y0_, y1_, 0, s.B.W), q, .55); np.maximum(s.B.cover, g1(nd.binary_fill_holes(a > .05).astype(f4), .4), out=s.B.cover) if False else np.maximum(s.B.cover, (a > .05).astype(f4), out=s.B.cover)
    def rock(s, o, tone=.2, line=3.6, n=6, w=40):
        """A boulder: planes with the dry side of the brush."""
        g = s.g; q = np.array([p[:2] for p in o], float); c = q.mean(0); size = np.ptp(q, 0); z = np.array([*q, q[0]])
        for a in (.10, .07): m = (z[1:] + z[:-1]) / 2; d = z[1:] - z[:-1]; m = m + np.stack([-d[:, 1], d[:, 0]], 1) * g.uniform(-a, a, (len(m), 1)); w_ = np.empty((len(z) + len(m), 2)); w_[::2], w_[1::2] = z, m; z = w_
        z = z[:-1]; cn = [(*p, 1) if i % 3 == 0 else tuple(p) for i, p in enumerate(z)]; F = []; T = np.zeros_like(s.B.A); m0 = s.P.inside(z); isin = lambda q: bool(m0[int(np.clip(q[1] * s.u, 0, s.B.H - 1)), int(np.clip(q[0] * s.u, 0, s.B.W - 1))])
        lo_, hi_ = z.min(0), z.max(0); n = max(2, min(5, n // 3 + 1)); fall = g.uniform(-.10, .10)
        for i in range(n):          # a few long clefts from the edge down, each with the plane beside it in shade; short dry strokes give the grain
            x = lo_[0] + size[0] * (i + g.uniform(.35, .65)) / n; top = z[:, 1][np.abs(z[:, 0] - x) < size[0] * .12]; y = (top.min() if len(top) else lo_[1]) + size[1] * g.uniform(.03, .10); l = size[1] * g.uniform(.45, .8); path = [V3(x, y)]
            for j in range(3): path.append(path[-1] + (l * (fall + g.normal() * .05) + (x - c[0]) * .06, l / 3 * g.uniform(.8, 1.2)))
            path = [q_ for q_ in path if isin(q_)]
            if len(path) < 3: continue
            F.append((path, np.array([1.8, 3.2, 1.6, .3]) * g.uniform(.7, 1.15))); wd = size[0] / n * g.uniform(.28, .5); np.maximum(T, g1(s.P.inside(np.array([*path, path[-1] + (-wd * .7, -l * .06), path[len(path) // 2] + (-wd, -l * .05), path[0] + (-wd * .4, l * .05)])).astype(f4), 5 * s.u) * g.uniform(.6, .95), out=T)
            for _ in range(3): p = path[0] + (g.uniform(.1, .6) * wd, l * g.uniform(.05, .8)); isin(p) and isin(p + (8, l * .2)) and s.P.b([p, p + (l * fall * .2, l * .10), p + (l * fall * .4, l * .20)], [.5, g.uniform(2, 5), .4], tone=.34 * s.pale, dry=.96, n=14, dt=.0003)
        m = s.part(cn, tone, line, F, .26, w, keep=False); s.wash(m, T, .3, .16 * s.pale, .7, soften=3); s.wash(m, T, .65, .16 * s.pale, .75, soften=3); s.done(m); return m
    def hill(s, o, tone=.12, line=3.4, n=26, bushes=8, seed=1, saffron=0.):
        """A steep hill: the line of its crest from the left foot to the right one, with strokes that run down its sides and dabs of scrub."""
        g = np.random.RandomState(seed); q = sp(o, 160); q = q + np.stack([0 * q[:, 0], nd.gaussian_filter1d(g.normal(size=160) * 22, 2)], 1); y1 = max(q[0, 1], q[-1, 1]); top = q[np.argmin(q[:, 1])]; F = []
        for i in range(n):
            j = g.randint(8, 152); p = q[j] + (g.normal() * 8, g.uniform(4, 30) + (g.rand() < .5) * g.uniform(0, .5) * (y1 - q[j, 1])); l = g.uniform(.12, .42) * (y1 - p[1]); w = (p[0] - top[0]) * .22 * l / max(60, y1 - top[1]) + g.normal() * 6; F.append(([p, p + (w * .3 + g.normal() * 5, l * .35), p + (w * .8 + g.normal() * 7, l * .7), p + (w, l)], np.array([.4, 2.4, 1.4, .3]) * g.uniform(.5, 1.3)))
        keep_ = s.pale
        for i in range(bushes):
            j = g.randint(14, 146); c = q[j] + (g.normal() * 14, (g.rand() ** 1.3) * .8 * (y1 - q[j, 1]) - 4); [s.P.b([c + (g.normal() * 13, g.normal() * 6), c + (g.normal() * 13, -8 + g.normal() * 6)], g.uniform(2.5, 5.5), dry=.5, tone=.5 * s.pale, n=8) for _ in range(9)]
        m = s.part([(*q[0], 1), *q[6:-6:6], (*q[-1], 1), (q[-1, 0], y1 + 6, 1), (q[0, 0], y1 + 6, 1)], 0, line, F, 0, 0, saffron, open=(1, 2, 3), keep=False); h = y1 - top[1]; k = soft(np.clip((y1 - s.y) / (h * .45), 0, 1)) * m; N = 1 + .16 * s.N[1] + .10 * s.N[0]; s.B.ink((0, s.B.H, 0, s.B.W), np.clip((tone * s.pale * N + .22 * s.pale * g1(s.dark(m, 60), 6 * s.u)) * k, 0, 1).astype(f4), .6); s.done(m); return m
    def glow(s, x, y, r, a=.4):
        """Warm light low in the sky, without an edge: what stands before it is drawn first."""
        q = np.clip(1 - np.hypot(s.x - x, s.y - y) / r, 0, 1); q = (q * q * (3 - 2 * q) * a * (1 + .10 * s.N[1])).astype(f4) * (1 - s.B.cover); s.B.Y = np.maximum(s.B.Y, q); s.B.T[:] = np.where((q > .02) & (s.B.T > 1.5), .92, s.B.T)
    def camel(s, at, k=1., flip=False, tone=.14, seed=5):
        """A riding camel from the side, standing, calm. at: the ground under the point x = 500."""
        H = s.at(at[0], at[1], k, 0, flip, seed); H.o = V3(*at) * s.u - V3(500, 1000) @ H.M.T * H.k; b, f, g = H.b, H.f, H.g; lw = 3.8 * k ** .5; B = lambda p, w, **z: b(p, w, **{'tone': .93 * s.pale, **z})
        # head: half closed eye with long lashes, split lip, small ear, halter
        B([(1018, 128), (1028, 121), (1040, 122), (1048, 129)], [.8, 2., 2., .6], dry=0.); f([(1020, 129), (1034, 134), (1047, 130)], [.6, 1.3, .5]); B([(1026, 127), (1036, 127)], 2.6, dry=0., n=8); [f([(1032 + 4 * i, 122), (1038 + 5 * i, 116)], [.9, .2], n=5) for i in range(4)]; B([(1118, 196), (1100, 202), (1076, 200), (1060, 192)], [1., 1.6, 1.4, .3], dry=.1); B([(1108, 158), (1114, 164), (1108, 170)], [.6, 1.9, .5], dry=0.); f([(1064, 140), (1080, 152), (1098, 156)], [.2, 1., .2]); H.hairs([(985, 96), (1000, 92), (1016, 98)], [(980, 78), (998, 72), (1016, 82)], 22, 1., stray=4)
        band(H, [(1072, 128), (1066, 160), (1076, 206)], 4, 9, 1.2); band(H, [(1000, 104), (990, 140), (1010, 184)], 4, 9, 1.2); band(H, [(998, 158), (1034, 166), (1070, 168)], 4, 9, 1.2); H.ink()
        s.part([(984, 104, 1), (962, 88), (956, 74), (972, 76), (992, 92, 1)], tone * 1.6, lw * .7, (), .3, 6 * k, 0, H)
        head = [(968, 130), (990, 100), (1024, 100), (1062, 120), (1100, 138), (1122, 158), (1126, 182), (1116, 200), (1108, 214), (1086, 218), (1056, 208), (1024, 206), (1000, 214), (972, 200)]
        s.fuse(H, [head], tone, lw * .8, .24, 12 * k, [([(1000, 180), (1022, 192), (1044, 186)], [.3, 1.5, .2])])
        body = [(232, 420), (240, 360), (276, 318), (330, 296), (384, 268), (424, 214), (462, 172), (506, 160), (546, 180), (580, 232), (620, 286), (680, 316), (742, 340), (790, 372), (834, 392), (874, 370), (906, 310), (924, 240), (938, 180), (960, 130), (1000, 130), (1004, 206), (994, 270), (976, 350), (944, 430), (892, 494), (830, 534), (788, 572), (742, 610), (660, 606), (560, 600), (450, 588), (370, 556), (300, 540)]
        near = [[(690, 480), (700, 560), (716, 650), (722, 714), (716, 760), (722, 850), (722, 930), (706, 972), (704, 988), (742, 994), (790, 992), (800, 980), (780, 958), (762, 926), (760, 850), (766, 766), (776, 724), (770, 660), (786, 580), (804, 520), (770, 450)], [(236, 400), (228, 480), (236, 560), (250, 620), (240, 680), (222, 716), (220, 750), (240, 800), (252, 870), (256, 930), (242, 972), (240, 988), (280, 994), (326, 992), (336, 980), (316, 958), (296, 926), (288, 850), (274, 776), (276, 730), (306, 680), (346, 620), (380, 560), (380, 440), (300, 380)]]
        F = [([(706, 470), (690, 530), (704, 600)], [.4, 2.2, .4]), ([(800, 420), (790, 480), (760, 540)], [.4, 1.8, .3]), ([(960, 200), (950, 290), (916, 380)], [.3, 1.6, .3]), ([(380, 470), (376, 540), (350, 600)], [.4, 2., .4]), ([(280, 420), (270, 490), (286, 550)], [.3, 1.6, .3]), ([(730, 700), (748, 716), (766, 706)], [.4, 1.4, .3]), ([(728, 752), (744, 760), (762, 752)], [.3, 1.2, .3]), ([(236, 716), (256, 728), (270, 720)], [.4, 1.4, .3])] + [([(440 + 34 * i, 596), (450 + 34 * i, 576), (446 + 34 * i, 552)], [1.4, 1.2, .2]) for i in range(8)]
        H.hairs([(932, 440), (880, 500), (820, 544)], [(940, 470), (886, 540), (822, 590)], 60, 1.2, stray=8); H.hairs([(440, 196), (500, 158), (566, 204)], [(434, 176), (504, 132), (580, 186)], 50, 1.1, stray=6); H.ink(tone=.8 * s.pale)
        for x in (744, 282): B([(x + 22, 990), (x + 18, 980), (x + 26, 972)], [1.2, 1.4, .4], dry=.1)
        s.fuse(H, [body, *near], tone, lw, .26, 40 * k, F, D=(([(300, 540), (450, 570), (620, 590), (760, 590), (740, 640), (440, 620)], .8, 14), ([(840, 400), (900, 390), (930, 330), (960, 360), (900, 480), (820, 520)], .6, 14)))
        B([(236, 376), (214, 430), (208, 520), (214, 610)], [3.4, 3.4, 2.6, 2.], dry=.2); H.hairs([(210, 560), (202, 610), (200, 680)], [(218, 560), (228, 620), (226, 676)], 30, 1.4, stray=5); H.ink()
        for q in ([(640, 560), (646, 660), (650, 716), (640, 770), (640, 860), (632, 930), (612, 966), (612, 980), (650, 984), (696, 982), (702, 970), (684, 950), (672, 920), (680, 850), (692, 766), (700, 716), (712, 600)], [(330, 560), (356, 640), (346, 700), (336, 730), (350, 800), (356, 880), (352, 940), (338, 968), (340, 982), (380, 986), (424, 982), (430, 970), (408, 950), (394, 920), (392, 850), (390, 760), (404, 700), (440, 620), (460, 560)]): s.fuse(H, [q], tone * 1.7 + .08, lw * .8, .24, 16 * k)
        H.ink(); return H
    def drum(s, at, r, k=1., tilt=0.):
        """A kettle drum: skin on top, laced over a bowl of copper. at: the middle of the skin."""
        H = s.at(*at, k, tilt); e = np.linspace(0, 6.3, 60); el = np.stack([r * np.cos(e), r * .30 * np.sin(e)], 1); m = H.inside(el); H.b(el[::3], [2., 3., 2.], dry=.1, n=100); H.b((el * .86)[::3], 1., dry=.3, n=80); s.wash(m, None, .1, .06 * s.pale); s.wash(m, H.inside(el * (.4, .5)).astype(f4), .4, .16 * s.pale, soften=6); s.done(m); q = sp([(-r, 4), (-r * .93, r * .55), (-r * .5, r * 1.05), (0, r * 1.2), (r * .5, r * 1.05), (r * .93, r * .55), (r, 4)], 60); L_ = []
        for i in range(10): x = -r * .92 + r * 1.84 * i / 9; y = lambda v: math.sqrt(max(0, 1 - (v / r) ** 2)) * r * .30; x2 = -r * .84 + r * 1.68 * (i + .5) / 9; i < 9 and L_.extend([([(x, y(x) + 4), (x2 * .93, r * .62 + y(x2) * .5)], 1.6), ([(x2 * .93, r * .62 + y(x2) * .5), (x + r * 1.84 / 9, y(x + r * .2) + 4)], 1.6)])
        return s.part([(*q[0], 1), *q[5:-5:5], (*q[-1], 1), *[(p[0], p[1]) for p in el[2:28:4]]], .34, 3. * k, L_ + [([(-r * .8, r * .72), (0, r * .94), (r * .8, r * .72)], [1.4, 2.2, 1.4])], .34, r * .3 * k, 0, H)
    def umbrella(s, top, foot, r=150, saffron=.55):
        """The umbrella of a king on its long staff."""
        x, y = top; h = r * .62; o = sp([(x - r, y + h), (x - r * .82, y + h * .42), (x - r * .4, y + h * .08), (x, y), (x + r * .4, y + h * .08), (x + r * .82, y + h * .42), (x + r, y + h)], 80); P = s.P; s.part([(x - 7, y - 4), (x - 12, y - 18), (x, y - 40), (x + 12, y - 18), (x + 7, y - 4)], .2, 2., (), .3, 6)
        n = 9; v = [(x - r + 2 * r * i / n, y + h + 6 + 10 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for a, b in zip(v, v[1:]): P.f([((a[0] + b[0]) / 2, b[1] + 20), ((a[0] + b[0]) / 2, b[1] + 36)], [2.2, .6], n=6)
        lo = [q for a, b in zip(v, v[1:]) for q in ((*a, 1), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 26))] + [(*v[-1], 1)]; s.part([(x - r, y + h - 8, 1), *lo, (x + r, y + h - 8, 1), (x, y + h + 2)], .02, 2.6, (), .2, 10, deco=lambda: band(P, [(x - r * .98, y + h + 1), (x, y + h + 12), (x + r * .98, y + h + 1)], 6, 11))
        s.part([(*o[0], 1), *o[6:-6:6], (*o[-1], 1), (x, y + h + 8)], 0, 3.4, [([(x + t * 6, y + 3), (x + t * r * .55, y + h * (.12 + .25 * abs(t))), (x + t * r * .98, y + h * .98)], [.8, 2., 1.2]) for t in (-.8, -.52, -.2, .16, .5, .8)], .22, r * .16, saffron); a, b = V3(x, y + h), V3(*foot); q = P.inside([a - (4, 0), a + (4, 0), b + (4, 0), b - (4, 0)]); [P.b([a + (d * 4, 0), b + (d * 4, 0)], [1.6, 2.2, 1.6], dry=.3, ends=(.02, .02)) for d in (-1, 1)]; s.wash(q, None, .1, .4 * s.pale); s.done(q)
    def hall(s, xs=(96, 770, 1500), curtain=(840, 1426), y=1240, light=(960, 640)):
        """The far side of a plain hall: pillars with brackets, a rolled curtain, light on the wall. Call it last."""
        P = s.P; p0 = s.pale; s.pale = .42; w = 46
        for x in xs:
            s.part([(x - w, 260, 1), (x + w, 260, 1), (x + w, y, 1), (x - w, y, 1)], .10, 3.4, [([(x - w * .3, 280), (x - w * .3, y - 10)], [1., 1.6, 1.]), ([(x + w * .3, 280), (x + w * .3, y - 10)], [1., 1.6, 1.])], .30, 26); s.part([(x - w * 1.5, y, 1), (x + w * 1.5, y, 1), (x + w * 1.7, y + 60, 1), (x - w * 1.7, y + 60, 1)], .14, 3.2, (), .3, 16)
            s.part([(x - w * 1.3, 214, 1), (x + w * 1.3, 214, 1), (x + w, 260, 1), (x - w, 260, 1)], .16, 3., (), .3, 14); [s.part([(x + d * w, 214, 1), (x + d * w * 1.2, 150), (x + d * w * 2.0, 104), (x + d * w * 3., 84, 1), (x + d * w * 2.9, 60, 1), (x, 60, 1), (x, 214, 1)], .10, 3., [([(x + d * w * .8, 190), (x + d * w * 1.1, 130), (x + d * w * 2., 84)], [.5, 1.6, .5])], .24, 16) for d in (-1, 1)]; [P.b(p, 1.6, tone=.4) for p in ([(x - w, 420), (x + w, 420)], [(x - w, 440), (x + w, 440)], [(x - w, y - 110), (x + w, y - 110)])]
        if curtain: a, b = curtain; c = [(a + 6, 74), (a + (b - a) * .24, 150), ((a + b) / 2, 176), (a + (b - a) * .77, 150), (b - 6, 74)]; s.part([(a, 60, 1), *c, (b, 60, 1)], .16, 3., [([(a + (b - a) * (.03 + .1 * i), 62), (a + (b - a) * (.085 + .09 * i), 100 + 50 * math.sin((i + 1) / 10 * 3.14)), (a + (b - a) * (.15 + .075 * i), 80 + 80 * math.sin((i + 1) / 10 * 3.14))], [.6, 2., .4]) for i in range(9)], .3, 20, deco=lambda: band(P, [(q[0], q[1] - 12) for q in c], 7, 14, m='leaf'))
        s.pale = p0
    def tree(s, at, h, tone=.8, lean=0., crown=1., bare=False):
        """A tree with a dense crown (storyplaces.py): dry teak when bare, a thorn tree when it leans, else a mango."""
        import storyplaces as pl; h = h * .82 if h > 500 else h
        if bare: pl.teak(s, *at, h, tone, True)
        elif abs(lean) > .08: pl.babul(s, *at, h, lean, tone)
        else: pl.mango(s, *at, h, tone)
    # ---- the land
    def ridge(s, xs, ys, tone, depth=60, seed=0, trees=0, rough=1.):
        """A line of hills in pale wash; its ridge dry with the side of the brush."""
        u, B, g = s.u, s.B, s.g; X = np.arange(B.W) / u; r = np.interp(X, xs, ys) + rough * (6 * B.field(26, 70 + seed)[int(200 * u)] + 2.5 * B.field(7, 75 + seed)[int(120 * u)]); d = s.y - r[None]; e = soft(np.clip(np.minimum(s.x - 10, s.W - 10 - s.x) / 170 + .3 * s.N[1], 0, 1)); a = np.clip(d / 1.4 + .5, 0, 1) * np.exp(-np.maximum(d, 0) / depth) * tone * (1 + .45 * s.N[2]) * e; B.ink((0, B.H, 0, B.W), np.clip(a, 0, 1).astype(f4), .95)
        for x0 in np.arange(40, s.W - 160, 110):
            x1 = x0 + g.uniform(120, 260); q = np.linspace(x0, min(x1, s.W - 20), 40); g.rand() < .85 and s.P.b(np.stack([q, np.interp(q, X, r) + 5], 1)[::3], np.array([1., 5., 7., 2.]) * g.uniform(.5, 1.1), tone=min(.8, tone * 2.1), dry=.97, ends=(.1, .6), dt=.0004)
            for _ in range(5): x = g.uniform(x0, x1); y = np.interp(x, X, r); l = g.uniform(20, 70) * depth / 60; z = l * .5 * g.normal(); s.P.b([(x, y + 8), (x + z * .35, y + 8 + l * .5), (x + z, y + 8 + l)], [.6, g.uniform(2, 6), .5], tone=min(.7, tone * 1.2), dry=.96, dt=.0003)
        for _ in range(trees): x = g.uniform(60, s.W - 40); y = np.interp(x, X, r) + abs(g.normal()) * 26; z = g.uniform(3, 9); s.P.b([(x - z, y), (x, y - z * .7), (x + z, y)], [1., z * .6, .8], tone=min(.8, tone * g.uniform(1., 2.2)), dry=.7, dt=.0002)
        return X, r
    def skyline(s, key, y, height=3., tone=.12, **k):
        """The measured skyline of a place (story_skylines.json, tools/story_skyline.py); height: how many times as high as in truth."""
        d = np.array(json.load(open(os.path.join(HERE, 'story_skylines.json')))[key]['degrees'], float); n = len(d); v = json.load(open(os.path.join(HERE, 'story_skylines.json')))[key]['view'][3]; return s.ridge(np.linspace(0, s.W, n), y - (d - d.min()) * s.W / v * height, tone, **k)
    def sky(s, y1=760, tone=.10, seed=1, y0=30):
        """Empty paper; in every third picture (seed) one or two long flat strokes with a dry end, very pale and high up."""
        if seed % 3: return
        g = np.random.default_rng(seed + 60); d = g.choice((-1, 1)); y = y0 + g.uniform(60, 110)
        for i in range(g.integers(1, 3)):
            L = g.uniform(560, 900) * (1 - .35 * i); a = g.uniform(120, s.W - 120 - L); x = np.linspace(0, 1, 9); p = np.stack([a + x * L, y + 14 * np.sin(x * 2.6 + g.uniform(0, 2)) + g.normal(size=9) * 1.5], 1); s.B.stroke(p[::d] * s.u, np.interp(x, (0, .3, .7, 1), (9., 17., 15., 6.)) * (1 - .3 * i), min(tone, .13) * .95, dry=.75, wet=.12, ends=(.12, .5)); y += g.uniform(56, 84); d = -d
    def dust(s, y0, y1, tone=.2):
        """Dust: flat strokes that follow the movement and run dry; paper between them."""
        g = np.random.default_rng(int(y0 + 7 * y1)); n = max(3, int((y1 - y0) / 34))
        for i in range(n):
            y = y0 + (y1 - y0) * (i + .5 + g.uniform(-.3, .3)) / n; L = g.uniform(260, 640); a = g.uniform(20, s.W - 40 - L); x = np.linspace(0, 1, 8); h = g.uniform(4, 11); s.B.stroke(np.stack([a + x * L, y + g.uniform(4, 12) * np.sin(x * 3.1) + g.normal(size=8)], 1)[::g.choice((-1, 1))] * s.u, h * np.interp(x, (0, .3, 1), (.7, 1., .5)), tone * g.uniform(.5, .9), dry=.8, wet=.1, ends=(.1, .5))
    def night(s, tone=.42, y1=1100, moon=None, stars=40, light=()):
        """The sky of the night: level strokes of a broad brush, one below the other, thinner towards the ground and near a light; paper for moon and stars. Call it last."""
        g = np.random.default_rng(int(y1) + stars); q = nd.gaussian_filter(g.normal(size=(180, 60)), (1.6, 9)); q /= q.std(); q = nd.zoom(q, (s.B.H / 180, s.B.W / 60), order=1)[:s.B.H, :s.B.W]; hair = nd.gaussian_filter(g.normal(size=(s.B.H, 80)), (.8 * s.u, 5)); hair /= hair.std(); hair = nd.zoom(hair, (1, s.B.W / 80), order=1)[:, :s.B.W]
        rag = 70 * np.abs(nd.zoom(nd.gaussian_filter(g.normal(size=(s.B.H // 8 + 2, 1)), (2., 0)), (8, 1), order=1)[:s.B.H]) * 3; e = np.clip((np.minimum(s.x - 16, s.W - 16 - s.x) - rag) / 26 + .3 * hair, 0, 1) * np.clip((s.y - 26) / 14 + .4 * hair, 0, 1) * soft(np.clip((y1 - s.y) / 420 + .10 * q, 0, 1)); a = e * tone * (1 + .13 * q + .07 * hair); keep = np.ones_like(a)
        if moon: d = np.hypot(s.x - moon[0], s.y - moon[1]); r = moon[2]; keep *= np.clip((d - r) * s.u + .5, 0, 1) * (1 - .45 * np.exp(-np.maximum(d - r, 0) / (r * 1.4)))
        for x, y, r in light: keep *= 1 - .75 * np.exp(-(np.hypot(s.x - x, s.y - y) / r) ** 2)
        for _ in range(stars): x, y = g.uniform(60, s.W - 60), g.uniform(40, y1 * .55); r = g.uniform(1.2, 2.8); keep *= 1 - .95 * np.clip(r + .5 - np.hypot(s.x - x, s.y - y), 0, 1)
        s.B.ink((0, s.B.H, 0, s.B.W), np.clip(a * keep, 0, .9).astype(f4), .96)
    def grass(s, x, y, k=1., n=12, tone=.9):
        for _ in range(n): q = np.clip(s.g.normal() * .32 + .16, -.6, .8); l = s.g.uniform(50, 120) * k; x0 = x + s.g.normal() * 26 * k; y0 = y + s.g.normal() * 7 * k; P = [(x0, y0), (x0 + q * l * .3, y - l * .6), (x0 + q * l * 1.1, y - l * (1 - .3 * abs(q)))]; s.P.b(P, np.array([1.2, 2.8, 1.7, .3]) * k * s.g.uniform(.5, 1.2), tone=tone * s.g.uniform(.3, .85), dry=s.g.uniform(.6, .98), ends=(.35, .5))
    def ground(s, y, x0=60, x1=1580, n=8, tone=.5):
        for _ in range(n): a = s.g.uniform(x0, x1 - 200); l = s.g.uniform(120, 420); z = y + s.g.uniform(-14, 26); s.P.b([(a, z), (a + l * .35, z - s.g.uniform(2, 9)), (a + l * .7, z + s.g.uniform(-3, 6)), (min(a + l, x1), z - 2)], np.array([.5, 4., 3., .4]) * s.g.uniform(.5, 1.5), tone=tone * s.g.uniform(.5, 1.1), dry=.97, ends=(.25, .6))
    def save(s, folder, y0=1350, y1=1438):
        s.P.ink(); s.B.cover = None; brush.fade(s.B, y0, y1); e = soft(np.clip(np.minimum(np.minimum(s.x, s.W - s.x) / 40, (s.H - s.y) / 60), 0, 1)); s.B.A *= e; s.B.Y *= e; s.B.save((s.W, s.H), os.path.join(folder, s.name)); return s
