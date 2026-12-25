"""Story drawings in the manner of the painted cloths of Srikalahasti (kalamkari): even black pen lines, flat plant colours on tan cloth, the ground filled with leaves, flowers and birds.
Every form is a flat model: closed outlines, pen ribbons and pattern bands, laid one over the other like cut cloth. The horse's outline and stance are taken from our horse (opening_horse.py, posed in HORSE below).

    python3 tools/blender/kalamkari.py <outdir> quick     <outdir>/kalam_quick.png   the forms drawn flat in a few seconds, to look at while drawing
    python3 tools/blender/kalamkari.py <outdir> render    <outdir>/kalam.png         the same forms as meshes in Blender, with the unevenness of cloth and dye in the material
A king, no god: no halo, no marks on the forehead, no sacred signs."""
import math, os, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity
W, H = 1640, 1440
CLOTH, SKIN, PALE, RED, DEEP, GREEN, OCHRE, SAND, BLUE, INK, ORANGE = '#cda768', '#a9713f', '#e7cf9b', '#983829', '#74281f', '#626b57', '#b57d38', '#c4934c', '#77858a', '#231d1a', '#bf6a2b'
g = np.random.RandomState(4); A = lambda *a: np.array(a, float); ITEMS = []; PEN = 4.6; FINE = 1.


# ------------------------------------------------------------------ the tools
def crom(P, n=14):
    """A smooth open curve through the points."""
    P = np.asarray(P, float)
    if len(P) < 3: return np.linspace(P[0], P[-1], n)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        ab, bc, cd = [max(np.linalg.norm(v - u) ** .5, 1e-3) for u, v in ((a, b), (b, c), (c, d))]; m1 = (b - a) / ab - (c - a) / (ab + bc) + (c - b) / bc; m2 = (c - b) / bc - (d - b) / (bc + cd) + (d - c) / cd; m1, m2 = m1 * bc, m2 * bc
        k = max(4, min(n, int(np.linalg.norm(c - b) / 3) + 2)); t = np.linspace(0, 1, k, endpoint=False)[:, None]; out.append((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m1 + (-2 * t ** 3 + 3 * t ** 2) * c + (t ** 3 - t ** 2) * m2)
    return np.vstack(out + [P[-1:]])
def ring(P):
    """A smooth closed curve; a point with a third entry is a corner."""
    k = [i for i, p in enumerate(P) if len(p) > 2]; X = [p[:2] for p in P]
    if not k: n = len(X); c = crom(X + X + X); d = np.linalg.norm(c[:, None] - np.array(X[:1], float), axis=2)[:, 0]; i = np.flatnonzero(d < 1e-6); return c[i[1] if len(i) > 2 else i[0]:i[2] if len(i) > 2 else i[1]]
    X = X[k[0]:] + X[:k[0]] + [X[k[0]]]; k = [i - k[0] for i in k] + [len(X) - 1]; return np.vstack([crom(X[a:b + 1])[:-1] for a, b in zip(k, k[1:])])
def poly(P): q = Polygon(ring(P)); return q if q.is_valid else q.buffer(0)
def add(s, col):
    if not s.is_empty: ITEMS.append((s, col))
    return s
def shake(c, a=.8):
    """The hand is sure, but it is a hand."""
    n = len(c); k = np.arange(n); p = g.uniform(0, 6.3, 4); return c + a * np.stack([np.sin(k / 17. + p[0]) + .5 * np.sin(k / 7. + p[1]), np.sin(k / 19. + p[2]) + .5 * np.sin(k / 8. + p[3])], 1) * .6
def ribbon(c, w):
    """A band along c with half widths w (a number or one for every point)."""
    c = np.asarray(c, float); w = np.broadcast_to(np.asarray(w, float), len(c)); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; m = np.stack([-t[:, 1], t[:, 0]], 1); a, b = c + m * w[:, None], c - m * w[:, None]
    q = Polygon(np.vstack([a, b[::-1]])); return q if q.is_valid else unary_union([Polygon([a[i], a[i + 1], b[i + 1], b[i]]).buffer(.3) for i in range(len(c) - 1)])
def line(P, w=PEN, taper=(.35, .35), col=INK, smooth=True, clip=None):
    """One stroke of the pen, a little thinner where it begins and ends."""
    c = shake(crom(P) if smooth else np.asarray(P, float), .6); n = len(c); u = np.linspace(0, 1, n); e = np.minimum(1, np.minimum(taper[0] + u / .18, taper[1] + (1 - u) / .25)); s = ribbon(c, w * FINE / 2 * e)
    return add(s if clip is None else s.intersection(clip), col)
def edge(s, w=PEN, col=INK):
    for q in (s.geoms if hasattr(s, 'geoms') else [s]):
        if q.geom_type != 'Polygon': continue
        for r in [q.exterior, *q.interiors]: c = np.array(r.coords); add(LineString(c).buffer(w * FINE / 2), col)
def form(P, fill, w=PEN, wob=.7):
    s = Polygon(shake(ring(P), wob)); s = s if s.is_valid else s.buffer(0); add(s, fill); edge(s, w); return s
def disc(x, y, r, fill, w=PEN, e=1.): s = affinity.scale(Point(x, y).buffer(r, 24), 1, e); add(s, fill); w and edge(s, w); return s
def dots(s, d, r, col, seed=0, grow=0.):
    """Rows of dots, set by hand, inside a form."""
    b = s.buffer(-r - 4); x0, y0, x1, y1 = s.bounds; q = np.random.RandomState(seed); D = []
    for j, y in enumerate(np.arange(y0, y1, d * .87)):
        for x in np.arange(x0 + (j % 2) * d / 2, x1, d):
            p = Point(x + q.normal() * d * .06, y + q.normal() * d * .06)
            if b.contains(p): D.append(p.buffer(r * q.uniform(.8, 1.2), 5))
    if D: add(MultiPolygon(D), col)
def along(c, step, at=0.):
    c = np.asarray(c, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; n = max(1, int(round((d[-1] - 2 * at) / step))); s = at + (np.arange(n) + .5) * (d[-1] - 2 * at) / n; p = np.stack([np.interp(s, d, c[:, k]) for k in (0, 1)], 1); e = np.stack([np.interp(s + 1, d, c[:, k]) - np.interp(s - 1, d, c[:, k]) for k in (0, 1)], 1); e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-9; return p, e
def band(P, w, fill, pat='', col=PALE, pen=3.6, clip=None, smooth=True):
    """An ornamental strip: beads, dots, comb, lines, drops."""
    c = shake(crom(P) if smooth else np.asarray(P, float), .4); s = ribbon(c, w / 2); s = s if clip is None else s.intersection(clip); add(s, fill); I = lambda q: q if clip is None else q.intersection(clip)
    if pat == 'beads':
        for p, e in zip(*along(c, w * .92)): q = I(Point(*p).buffer(w * .40, 8)); add(q, col); edge(q, 2.6)
    if pat == 'dots': add(I(MultiPolygon([Point(*p).buffer(w * .17, 6) for p, e in zip(*along(c, w * .75))])), col)
    if pat == 'comb': [add(I(LineString([p + A(-e[1], e[0]) * w * .5, p - A(-e[1], e[0]) * w * .5]).buffer(1.3)), INK) for p, e in zip(*along(c, w * .42))]
    if pat == 'lines':
        for f in (-.22, .22): t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; add(I(LineString(c + np.stack([-t[:, 1], t[:, 0]], 1) * w * f).buffer(1.4)), INK)
    if pat == 'zig': p, e = along(c, w * .55); n = np.stack([-e[:, 1], e[:, 0]], 1); add(I(LineString(p + n * w * .27 * np.where(np.arange(len(p)) % 2, 1, -1)[:, None]).buffer(1.8)), col)
    if pat == 'petals':
        for p, e in zip(*along(c, w * .8)): n = A(-e[1], e[0]); q = I(poly([(*(p - e * w * .34 + n * w * .4), 1), tuple(p + n * w * .1 - e * w * .2), (*(p - n * w * .38), 1), tuple(p + n * w * .1 + e * w * .2), (*(p + e * w * .34 + n * w * .4), 1)])); add(q, col); edge(q, 2.2)
    edge(s, pen); return s
def scales(s, d, dir_=(0, 1), pen=2.2, shift=0):
    """Mail as this manner draws it: rows of small bows."""
    x0, y0, x1, y1 = s.bounds; L = []
    for j, y in enumerate(np.arange(y0 - d, y1 + d, d * .62)):
        for x in np.arange(x0 - d + (j % 2) * d / 2, x1 + d, d): t = np.linspace(0, np.pi, 8); L.append(LineString(np.stack([x + np.cos(t) * d / 2, y + np.sin(t) * d * .6], 1)).buffer(pen / 2, 2))
    add(unary_union(L).intersection(s.buffer(-1)), INK)
def tassel(x, y, l=46, w=20, col=RED):
    disc(x, y + 5, 6.5, OCHRE, 2.8); s = form([(x - 5, y + 11, 1), (x - w * .55, y + l * .7), (x - w * .5, y + l, 1), (x, y + l + 5), (x + w * .5, y + l, 1), (x + w * .55, y + l * .7), (x + 5, y + 11, 1)], col, 3.2)
    for k in (-.22, .05, .28): line([(x + k * 8, y + 18), (x + k * w * 1.2, y + l)], 1.9)
    return s


# ------------------------------------------------------------------ the horse
hx = lambda x, y: ((x - 82) * 1.3 + 250, (y - 425) * 1.3 + 800)       # from the side view of the posed model to the cloth
def hs(P): return [(*hx(*p[:2]), *p[2:]) for p in P]
FAR = [[(330, 640, 1), (310, 700), (285, 728), (245, 745), (207, 795), (208, 840), (235, 930), (250, 965), (283, 1022, 1), (238, 1029, 1), (230, 965), (208, 940), (180, 838), (160, 805), (165, 770), (240, 690, 1)],
       [(600, 670, 1), (628, 835), (627, 930), (623, 948), (638, 975), (638, 1028, 1), (684, 1028, 1), (658, 965), (653, 930), (656, 850), (667, 822), (664, 740), (674, 670, 1)]]
BODY = [(540, 430), (572, 384), (606, 318), (640, 246), (668, 182), (700, 158), (752, 220), (752, 300), (758, 360), (756, 430), (758, 500), (768, 560), (752, 606), (716, 646), (668, 690), (600, 700), (520, 702), (430, 692), (365, 676), (326, 668), (302, 694), (276, 722), (232, 744), (172, 790), (160, 822), (170, 930), (178, 968), (205, 1028, 1), (158, 1028, 1), (157, 972), (142, 944), (133, 830), (112, 776), (150, 734), (182, 700), (140, 622), (98, 560), (80, 498), (86, 456), (116, 438), (165, 422), (235, 420), (300, 424), (370, 430), (450, 432)]
LEG = [(650, 560), (706, 588), (744, 636), (800, 662), (842, 684), (853, 706), (840, 728), (802, 768), (770, 810), (742, 830), (693, 866, 1), (677, 822, 1), (716, 811), (738, 798), (744, 782), (776, 746), (812, 714), (760, 712), (700, 702), (650, 676), (628, 620)]
HEAD = [(690, 160), (716, 156), (752, 172), (774, 206), (790, 258), (812, 308), (835, 350), (839, 376), (826, 398), (800, 400), (783, 388), (776, 366), (752, 344), (726, 318), (700, 296), (678, 256), (670, 205)]
def horse():
    # tail: a long black fall of hair with curling ends
    form([(262, 842), (232, 868), (200, 930), (176, 1010), (166, 1090), (140, 1150), (150, 1196), (120, 1236), (158, 1262), (196, 1240), (214, 1286), (250, 1262), (246, 1210), (274, 1180), (262, 1120), (278, 1050), (276, 960), (284, 890)], INK, 3)
    for d in range(5): line([(256 + d * 5, 876), (220 + d * 13, 950), (206 + d * 14, 1030), (180 + d * 19, 1100), (186 + d * 15, 1160), (152 + d * 23, 1214 + 8 * (d % 2))], 2.0, col=SAND)
    band([(238, 872), (262, 884), (284, 890)], 15, OCHRE, 'comb'); far = [form(hs(p), '#66747a') for p in FAR]
    body = form(hs(BODY), BLUE, 5.2); dapple(body)
    # mane: black locks, falling from the crest to the near side, each with a curl
    c = crom(hs([(548, 424), (578, 372), (610, 308), (643, 238), (668, 184), (694, 160)])); p, e = along(c, 26); locks = []
    for i, (q, d) in enumerate(zip(p, e)): n = A(-d[1], d[0]); l = 78 - 18 * abs(i / len(p) - .4); locks.append(poly([(*(q - d * 17 - n * 9), 1), tuple(q - d * 4 + n * l * .35 + A(0, 10)), tuple(q - d * 10 + n * l * .72 + A(0, 26)), (*(q - d * 24 + n * l * .92 + A(0, 34)), 1), tuple(q + d * 6 + n * l * .86 + A(0, 24)), tuple(q + d * 14 + n * l * .4 + A(0, 8)), (*(q + d * 17 - n * 9), 1)]))
    m = unary_union(locks); add(m, INK); edge(m, 2.5)
    for q, d in zip(p, e): n = A(-d[1], d[0]); line([q - n * 2, q + n * 26 + A(0, 8) - d * 2, q + n * 52 + A(0, 20) - d * 6], 1.7, col=SAND, clip=m)
    for l, x0, x1 in ((far[0], 225, 300), (far[1], 620, 700), (body, 140, 220)): (a, b), (c, _) = hx(x0, 1000), hx(x1, 1000); h = l.intersection(Polygon([(a, b), (c, b + 6), (c, b + 90), (a, b + 90)])); add(h, INK); band([(max(a, h.bounds[0]) + 1, b - 3), (min(c, h.bounds[2]) - 6, b)], 13, OCHRE, 'comb', clip=l)
    # what bends: shoulder, elbow, stifle, flank
    line(hs([(628, 470), (600, 530), (604, 590), (640, 640)]), 3.6); line(hs([(250, 530), (292, 588), (322, 640), (326, 668)]), 3.6); line(hs([(218, 560), (240, 625), (236, 690)]), 2.6); line(hs([(160, 770), (150, 800), (158, 826)]), 2.4)
    leg = form(hs(LEG), BLUE, PEN); add(poly(hs([(636, 575), (690, 590), (738, 645), (700, 690), (655, 670)])), BLUE); dapple(leg, 40); line(hs([(790, 680), (815, 690), (828, 706)]), 2.6)
    hoof = poly(hs([(716, 811, 1), (742, 830, 1), (693, 866, 1), (677, 822, 1)])); add(hoof, INK); band(hs([(738, 792), (752, 812), (762, 818)]), 13, OCHRE, 'comb')
    return unary_union([body, leg, *far])
def dapple(s, d=56, seed=3):
    """The grey coat: small rosettes of pale dots."""
    q = np.random.RandomState(seed); b = s.buffer(-20); x0, y0, x1, y1 = s.bounds; D = []
    for j, y in enumerate(np.arange(y0, y1, d * .8)):
        for x in np.arange(x0 + (j % 2) * d / 2, x1, d):
            p = A(x, y) + q.normal(size=2) * 4
            if b.contains(Point(*p)): D += [Point(*(p + 7.5 * A(math.cos(t), math.sin(t)))).buffer(1.9, 4) for t in np.arange(5) * 1.2566 + q.rand()] + [Point(*p).buffer(1.9, 4)]
    if D: add(unary_union(D).intersection(b), PALE)
def horsehead():
    form(hs([(694, 166, 1), (690, 140), (704, 112), (730, 104, 1), (726, 128), (716, 152), (708, 166, 1)]), '#66747a', 4); h = form(hs(HEAD), BLUE, PEN)
    e = form(hs([(706, 168, 1), (700, 138), (716, 112), (752, 98, 1), (744, 124), (736, 148), (728, 166, 1)]), BLUE, 4); line(hs([(716, 158), (716, 134), (738, 110)]), 2.4)
    s = poly(hs([(752, 180), (770, 212), (786, 262), (806, 306), (824, 344), (812, 350), (788, 306), (768, 258), (752, 212)])); add(s, PALE)
    # eye, nostril, lip, cheek
    ex, ey = hx(748, 218); w = form([(ex - 27, ey - 4, 1), (ex - 8, ey - 17), (ex + 13, ey - 11), (ex + 27, ey + 11, 1), (ex + 4, ey + 11), (ex - 14, ey + 8)], PALE, 4); disc(ex + 1, ey - 2, 9.5, INK, 0); disc(ex + 4, ey - 5, 2.4, PALE, 0); line([(ex - 34, ey - 13), (ex - 10, ey - 27), (ex + 15, ey - 21), (ex + 31, ey - 2)], 3.4)
    line(hs([(812, 366), (820, 358), (828, 366), (822, 376)]), 4); line(hs([(786, 380), (802, 382), (818, 388)]), 3); line(hs([(686, 250), (704, 284), (730, 296), (752, 280), (754, 250)]), 3.2)
    # bridle and plume
    band(hs([(684, 196), (712, 196), (746, 186), (768, 192)]), 17, RED, 'dots'); band(hs([(712, 198), (712, 240), (736, 284), (770, 318)]), 15, RED, 'dots'); band(hs([(770, 334), (786, 330), (806, 318), (816, 316)]), 16, RED, 'dots')
    for x, y, r in ((712, 198, 13), (772, 326, 12)): disc(*hx(x, y), r, OCHRE, 3.2); disc(*hx(x, y), r * .45, RED, 2.4)
    px, py = hx(748, 176); disc(px, py, 12, OCHRE, 3.2)
    for a, l in ((-62, 66), (-84, 82), (-106, 70)): t = A(math.cos(math.radians(a)), math.sin(math.radians(a))); n = A(-t[1], t[0]); q = A(px, py - 10); form([(*(q), 1), tuple(q + t * l * .55 + n * 12), (*(q + t * l), 1), tuple(q + t * l * .55 - n * 12)], RED if a == -84 else PALE, 3.4); line([q + t * 6, q + t * l * .86], 2)
    tassel(*hx(712, 246), 44, 18)
    return h


# ------------------------------------------------------------------ the king
FX = lambda x, y: (725 + (x - 725) * 1.2, 392 + (y - 365) * 1.2)
def fs(P): return [(*FX(*p[:2]), *p[2:]) for p in P]
def back():
    """What lies behind him: shield and sword."""
    x, y, r = 862, 486, 142; disc(x, y, r, INK, 5); disc(x, y, r - 9, RED, 3.4); disc(x, y, r - 34, INK, 3.4)
    for t in np.arange(26) * 2 * np.pi / 26: disc(x + (r - 21.5) * math.cos(t), y + (r - 21.5) * math.sin(t), 6.8, SAND, 2.2)
    for t in np.radians((-72, -18, 36, 90)): a, b = x + 58 * math.cos(t), y + 58 * math.sin(t); disc(a, b, 15, OCHRE, 3.4); disc(a, b, 6, PALE, 2.4)
    c = crom([(700, 700), (590, 768), (470, 806), (350, 812), (292, 800)]); n = len(c); s = ribbon(c, np.linspace(17, 11, n)); add(s, RED); edge(s); band(c[-22:-4:4], 27, OCHRE, 'comb'); disc(*(c[-1] + A(-5, 0)), 7, OCHRE, 3); dots(s, 24, 3, PALE)
def saddle():
    s = form([(512, 806, 1), (640, 822), (780, 826), (884, 812, 1), (900, 900), (906, 1000), (898, 1072, 1), (780, 1092), (640, 1090), (508, 1066, 1), (498, 980), (500, 890)], RED); dots(s, 30, 4, SAND, 5)
    P = [(526, 812), (514, 890), (512, 980), (522, 1052, ), (640, 1074), (780, 1076), (884, 1057), (892, 1000), (886, 900), (872, 820)]
    b = Polygon(s.exterior).difference(s.buffer(-30)); add(b, OCHRE); edge(b, 3.2); c = np.array(s.buffer(-15).exterior.coords); p, e = along(c, 26)
    for q in p: disc(*q, 7.6, PALE, 2.4); disc(*q, 2.4, RED, 0)
    for x in range(540, 890, 44): tassel(x, 1090 - 14 * abs((x - 715) / 175) ** 2, 40, 19, RED if (x // 44) % 2 else GREEN)
    line([(690, 1100), (704, 1130), (700, 1152)], 4)
def harness():
    for k, y in enumerate((0, 30)): band(hs([(612 - k * 4, 452 + y), (654, 500 + y), (706, 524 + y), (766, 520 + y)]), 21 - 7 * k, (RED, OCHRE)[k], ('dots', 'comb')[k])
    for x, y in ((634, 520), (664, 540), (696, 553), (730, 555), (758, 549)): tassel(*hx(x, y), 44, 20, RED)
    band(hs([(648, 240), (672, 288), (712, 326), (752, 340)]), 17, OCHRE, 'beads'); band(hs([(100, 452), (150, 498), (220, 508), (300, 496)]), 20, RED, 'dots'); [tassel(*hx(x, y), 42, 19, GREEN) for x, y in ((140, 502), (180, 512), (222, 516), (264, 510))]
def leg():
    # shin in narrow trousers, shoe with a turned-up point, stirrup
    s = form([(772, 900, 1), (850, 880), (876, 918), (860, 990), (836, 1064), (780, 1066, 1), (778, 1000), (764, 940)], PALE); [line([(784 + k * 2, 960 + 21 * k), (822, 968 + 21 * k), (858 - 5 * k, 956 + 21 * k)], 2.6) for k in range(5)]
    band([(778, 1062), (808, 1068), (840, 1062)], 15, OCHRE, 'comb'); form([(776, 1072, 1), (806, 1076), (840, 1070), (874, 1086), (906, 1090), (930, 1068), (922, 1046, 1), (946, 1062), (944, 1094), (912, 1116), (860, 1122), (800, 1120), (768, 1112), (764, 1090)], RED); line([(840, 1072), (858, 1090), (856, 1118)], 2.8); dots(poly([(864, 1088), (900, 1094), (930, 1084), (900, 1114), (862, 1118)]), 15, 2.4, PALE)
    band([(842, 910), (846, 1000), (838, 1040)], 9, DEEP, ''); s = LineString(crom([(838, 1036), (794, 1090), (786, 1130), (838, 1134), (890, 1128), (882, 1088), (838, 1036)])).buffer(4.5); add(s, OCHRE); edge(s, 2.8)
    # the white skirt in pleats, then the long coat over it
    sk = form([(630, 676, 1), (790, 676, 1), (850, 752), (920, 838), (952, 918), (940, 946, 1), (900, 938), (868, 962), (830, 950), (792, 982), (750, 974), (708, 1004), (664, 992), (616, 1006), (574, 984), (534, 978, 1), (548, 900), (580, 790)], PALE)
    for a, b in zip(np.linspace(640, 786, 15), [(546, 972), (574, 978), (606, 998), (640, 994), (668, 986), (706, 996), (738, 974), (770, 972), (796, 972), (822, 948), (850, 952), (880, 944), (904, 934), (924, 936), (942, 930)]): line([(a, 690), (a * .55 + b[0] * .45 + 6, 690 * .5 + b[1] * .5), b], 2.6)
    co = form([(604, 668, 1), (724, 676, 1), (752, 770), (800, 880), (826, 930, 1), (770, 954), (700, 972), (620, 974), (540, 956), (496, 930, 1), (520, 840), (568, 746)], GREEN); dots(co, 34, 3.6, SAND, 7)
    b = co.intersection(LineString(crom([(724, 676), (752, 770), (800, 880), (826, 930)])).buffer(26)); add(b, RED); edge(b, 3.2); h = crom([(826, 930), (770, 954), (700, 972), (620, 974), (540, 956), (496, 930)]); b = co.intersection(LineString(h).buffer(27)); add(b, RED); edge(b, 3.2)
    for c in (crom([(712, 690), (740, 775), (787, 884), (806, 922)]), crom([(790, 932), (700, 959), (620, 961), (544, 944), (512, 926)])):
        for q in along(c, 27)[0]: disc(*q, 6.6, OCHRE, 2.4)
    line([(640, 700), (606, 790), (584, 900)], 3); line([(672, 700), (664, 800), (670, 920)], 3); line([(700, 740), (716, 830), (744, 910)], 3)
def body():
    # far arm first
    far = form([(806, 428), (838, 440), (868, 500), (890, 566), (906, 604), (936, 632), (950, 650, 1), (922, 690, 1), (880, 668), (846, 640), (818, 580), (796, 510)], GREEN); dots(far, 34, 3.6, SAND, 2); [line([(846 + 5 * k, 586 + 13 * k), (872 + 4 * k, 584 + 13 * k), (890 + 4 * k, 572 + 14 * k)], 2.6) for k in range(3)]
    band([(948, 640), (936, 664), (916, 690)], 21, RED, 'dots'); hand2()
    t = form([(660, 402), (606, 414), (576, 446), (584, 520), (606, 590), (604, 676, 1), (800, 676, 1), (806, 600), (828, 520), (836, 462), (812, 424), (768, 404)], GREEN); dots(t, 34, 3.6, SAND, 1)
    # breast piece with loops and buttons, as on the old portrait
    for k, y in enumerate(range(462, 606, 25)):
        a, b = 652 + 1.2 * k, 802 - 2.4 * k; band([(a, y + 2), (725, y + 9), (b, y)], 13, OCHRE, 'comb', pen=2.8)
        for x in (a, b): disc(x, y + 1, 8, OCHRE, 2.8)
    band([(737, 440), (735, 520), (730, 610)], 17, RED, ''); [disc(736 - k * .8, 462 + 25 * k, 7, PALE, 2.6) for k in range(6)]
    b = band([(818, 436), (742, 520), (640, 600), (600, 628)], 27, RED, 'zig', PALE); edge(b, 3.6)
    sash()
def sash():
    s = form([(596, 602, 1), (690, 622), (812, 600, 1), (818, 650), (810, 700, 1), (700, 720), (592, 702, 1), (586, 652)], ORANGE)
    for k, (c, w) in enumerate(((RED, 15), (PALE, 8), (RED, 15), (PALE, 8), (RED, 15))): y = 618 + 18.5 * k; band([(580, y), (690, y + 20), (824, y - 2)], w, c, 'dots' if c == RED else '', SAND, 2.8, clip=s)
    edge(s)
    # push dagger in the sash
    band([(700, 548), (716, 640)], 15, OCHRE, 'comb', pen=3); band([(728, 544), (744, 636)], 15, OCHRE, 'comb', pen=3); band([(704, 578), (734, 573)], 9, RED); band([(708, 598), (738, 593)], 9, RED)
    for a in (0, 1): c = crom([(622 + 22 * a, 700), (612 + 22 * a, 770), (626 + 24 * a, 840 - 26 * a)]); band(np.vstack([c[:-3:6], c[-1:]]), 26, (RED, ORANGE)[a], 'lines'); q = c[-1]; [line([(q[0] - 10 + 5 * k, q[1]), (q[0] - 12 + 6 * k, q[1] + 22)], 2.6, col=INK) for k in range(5)]
def neck():
    """Mail from the helmet to the shoulders, neck, collar, pearls."""
    m = form(fs([(664, 232, 1), (652, 290), (640, 340), (606, 378), (584, 404, 1), (622, 424), (668, 420), (720, 432), (776, 420), (806, 400, 1), (790, 372), (780, 330, 1)]), '#8b9087'); scales(m, 21); band(fs([(584, 402), (622, 424), (668, 421), (720, 433), (776, 421), (806, 401)]), 13, OCHRE, 'comb')
    form(fs([(690, 330, 1), (692, 366), (684, 392, 1), (722, 408), (768, 392, 1), (762, 366), (764, 340, 1)]), SKIN); line(fs([(694, 372), (724, 384), (762, 370)]), 2.6)
    band(fs([(680, 388), (722, 407), (772, 388)]), 17, RED, 'dots'); band(fs([(672, 398), (722, 424), (780, 398)]), 15, OCHRE, 'beads'); band(fs([(664, 408), (688, 436), (726, 452), (764, 436), (788, 408)]), 14, OCHRE, 'beads'); x, y = FX(727, 468); disc(x, y, 14, RED, 3.4); disc(x, y, 5.5, PALE, 2.6); disc(x, y + 21, 6.5, PALE, 2.8)
def face():
    f = form(fs([(668, 206), (662, 250), (664, 290), (676, 326), (700, 352), (730, 366), (754, 363), (775, 344), (788, 318), (794, 290), (791, 268), (798, 244), (796, 212), (736, 196)]), SKIN, PEN)
    # ear with ring
    form(fs([(670, 246, 1), (656, 238), (647, 250), (651, 272), (662, 290), (671, 286, 1)]), SKIN, 4); line(fs([(662, 251), (656, 261), (664, 274)]), 2.4); x, y = FX(661, 302); disc(x, y, 12.5, OCHRE, 3.2); disc(x, y, 5, RED, 2.4); [disc(x - 9 + 9 * k, y + 17 + 2 * (k == 1), 4.6, PALE, 2.4) for k in range(3)]
    # whiskers before the ear
    q = poly(fs([(664, 222, 1), (675, 224, 1), (674, 250), (676, 280), (687, 306, 1), (671, 292), (664, 258)])); add(q, INK)
    # eyes: large almonds with a long outer corner, round pupils that look into the distance
    for cx, cy, w, s in ((708, 264, 31, 1), (769, 263, 21, -1)):
        a, b = (cx - w * 1.12, cy - 1) if s > 0 else (cx - w, cy + 2), (cx + w, cy + 3) if s > 0 else (cx + w * 1.02, cy - 2)
        E = form(fs([(*a, 1), (cx - w * .45, cy - 12.5), (cx + w * .2, cy - 14), (cx + w * .72, cy - 7), (*b, 1), (cx + w * .35, cy + 8.5), (cx - w * .35, cy + 8.5)]), '#f0dfb6', 4.2); px, py = FX(cx + (10.5 if s > 0 else 6.5), cy - 3.2); add(Point(px, py).buffer(11.4).intersection(E), INK); disc(px + 3.4, py - 4, 2.3, '#f0dfb6', 0)
        line(fs([(a[0] - 3, a[1] - 7), (cx - w * .45, cy - 20.5), (cx + w * .25, cy - 21), (b[0] - 1, b[1] - 9)]), 2.7); line(fs([(cx - w * .5, cy + 14.5), (cx + w * .1, cy + 16.5), (cx + w * .6, cy + 12.5)]), 1.9)
    add(poly(fs([(664, 247, 1), (684, 230), (712, 224), (740, 233, 1), (739, 239, 1), (712, 232), (686, 239)])), INK); add(poly(fs([(754, 234, 1), (770, 224), (788, 227), (799, 238, 1), (786, 234), (770, 231), (755, 240, 1)])), INK)
    # nose, in one line from the brow
    line(fs([(749, 238), (747, 262), (754, 285), (763, 301), (761, 311), (748, 314)]), 3.9); line(fs([(748, 313), (741, 317), (733, 313), (733, 305), (738, 300)]), 3.4)
    # moustache of a Sisodia: full, brushed out and turned up
    add(poly(fs([(746, 318, 1), (732, 319), (712, 326), (692, 326), (677, 315), (673, 298, 1), (669, 316), (676, 334), (696, 343), (720, 341), (738, 334), (748, 330, 1), (760, 334), (776, 336), (794, 327), (804, 309), (803, 293, 1), (797, 309), (786, 319), (772, 321), (758, 318)])), INK)
    for k in range(3): line(fs([(740, 324 + 3 * k), (716, 331 + 3 * k), (694, 333 + 2.4 * k), (680, 324 + 2 * k)]), 1.5, col=SAND); line(fs([(754, 323 + 3 * k), (772, 326 + 3 * k), (788, 322 + 2 * k), (798, 312)]), 1.5, col=SAND)
    add(poly(fs([(734, 340, 1), (748, 338), (765, 340, 1), (757, 345), (741, 345.5)])), DEEP); line(fs([(731, 340.5), (748, 339.5), (767, 340)]), 2.6); line(fs([(740, 354), (748, 356), (756, 354)]), 2.4); line(fs([(728, 300), (720, 312)]), 2)
def helmet():
    # steel dome with ribs, spike, then the saffron cloth wound round it
    d = form(fs([(664, 196, 1), (668, 150), (696, 118), (732, 108), (770, 120), (796, 154), (800, 196, 1)]), '#8b9087'); [line(fs([(732, 110), (732 + k * 26, 134), (732 + k * 36, 196)]), 2.6) for k in (-1.6, -.8, 0, .8, 1.6)]
    band(fs([(712, 117), (732, 110), (753, 117)]), 12, OCHRE, 'comb'); x, y = FX(732, 103); disc(x, y, 9, OCHRE, 3.2); form([(x - 6, y - 8, 1), (x - 4, y - 24), (x, y - 46, 1), (x + 4, y - 24), (x + 6, y - 8, 1)], OCHRE, 3.2)
    # tail of the cloth behind
    form(fs([(668, 176, 1), (640, 158), (612, 164), (596, 190), (604, 214, 1), (612, 200), (622, 216), (632, 204), (640, 222, 1), (660, 206)]), ORANGE); line(fs([(662, 184), (636, 176), (612, 188)]), 2.6); line(fs([(662, 194), (642, 192), (626, 204)]), 2.6)
    T = [([(656, 220), (664, 184), (724, 158), (802, 186), (806, 214), (738, 196)], None)]
    s = form(fs([(654, 226, 1), (650, 196), (668, 170), (704, 152), (744, 148), (784, 160), (808, 186), (810, 222, 1), (780, 208), (738, 202), (692, 208)]), ORANGE)
    for k, P in enumerate(([(650, 202), (700, 186), (756, 180), (810, 204)], [(664, 174), (712, 166), (770, 172), (806, 190)], [(690, 158), (740, 156), (786, 164)])): band(fs(P), (13, 11, 9)[k], (RED, PALE, RED)[k], ('dots', '', '')[k], PALE, 2.8, clip=s)
    line(fs([(652, 214), (698, 197), (750, 191), (810, 213)]), 2.6); edge(s)
    # jewel with plume at the front
    x, y = FX(770, 178); 
    for a, l in ((-100, 70), (-78, 84), (-58, 68)): t = A(math.cos(math.radians(a)), math.sin(math.radians(a))); n = A(-t[1], t[0]); q = A(x, y - 12); form([(*q, 1), tuple(q + t * l * .6 + n * 8.5), (*(q + t * l + n * 7), 1), tuple(q + t * l * .55 - n * 8.5)], (INK, PALE, INK)[a == -78] if a != -78 else PALE, 3.2)
    form([(x, y - 22, 1), (x + 15, y), (x, y + 21, 1), (x - 15, y)], OCHRE, 3.2); disc(x, y, 6.5, RED, 2.6)
def hand2():
    """The left hand with the reins."""
    form([(930, 652), (944, 632), (972, 622), (1000, 628), (1012, 650), (1006, 684), (984, 702), (952, 702), (934, 684)], SKIN, 4)
    for k in range(4): x, y = 984 + 2.5 * k, 640 + 16 * k; form([(x - 16, y - 7), (x + 8, y - 9), (x + 24, y - 1), (x + 20, y + 8), (x - 14, y + 8)], SKIN, 3.2)
    form([(936, 650), (952, 626), (980, 614), (1002, 618), (1004, 630), (982, 634), (964, 650), (950, 664)], SKIN, 3.4); line([(990, 620), (997, 624)], 1.8)
def reins(): c = hs([(772, 334), (742, 392), (690, 420), (668, 408), (654, 372), (650, 340)]); band(c, 10, DEEP, 'dots', SAND, 3)
def spear():
    a, b = A(420, 158), A(494, 1130); c = np.linspace(a, b, 40); s = ribbon(c, 7.5); add(s, OCHRE); edge(s, 3.6); u = (b - a) / np.linalg.norm(b - a); n = A(-u[1], u[0])
    for k in np.arange(.10, .98, .085): p = a + (b - a) * k; band([p - n * 9.5, p + n * 9.5], 17, RED, pen=2.8, smooth=False)
    t = a; form([(*(t + n * 6), 1), tuple(t + n * 19 - u * 34), (*(t - u * 124), 1), tuple(t - n * 19 - u * 34), (*(t - n * 6), 1)], '#a3a89c'); line([t - u * 4, t - u * 108], 2.6); disc(*(t + u * 6), 11, OCHRE, 3.2)
    for k in (-1, 0, 1): q = t + u * 20 + n * k * 9; form([(*(q - n * 4), 1), tuple(q + u * 36 + n * (k * 9 - 9)), (*(q + u * 64 + n * k * 16), 1), tuple(q + u * 34 + n * (k * 9 + 8)), (*(q + n * 4), 1)], RED, 3.2)
def arm():
    """The right arm that holds the spear."""
    s = form([(600, 420), (570, 432), (546, 480), (520, 552), (488, 596), (474, 560), (464, 524, 1), (424, 536, 1), (430, 596), (452, 652), (490, 672), (536, 650), (584, 596), (622, 530), (634, 466), (624, 430)], GREEN); dots(s, 34, 3.6, SAND, 9); [line([(484 - 3 * k, 654 - 9 * k), (508 - 6 * k, 630 - 15 * k), (510 - 9 * k, 606 - 15 * k)], 2.8) for k in range(3)]; line([(612, 452), (604, 520), (572, 580)], 3)
    band([(560, 470), (592, 484), (628, 490)], 22, RED, 'dots'); band([(420, 542), (444, 536), (470, 528)], 25, RED, 'dots'); band([(420, 526), (442, 521), (466, 513)], 11, OCHRE, 'comb')
def hand():
    form([(424, 514, 1), (416, 482), (414, 448), (428, 424), (452, 420), (472, 432), (476, 466), (468, 504, 1)], SKIN, 4)
    for k in range(4): y = 426 + 19.5 * k; form([(424, y), (450, y - 5), (474, y - 2), (483, y + 8), (474, y + 17), (448, y + 15), (424, y + 16)], SKIN, 3.4); line([(470, y + 3), (475, y + 8), (470, y + 13)], 1.8)
    form([(420, 482), (412, 452), (416, 420), (430, 400), (442, 406), (438, 432), (440, 466)], SKIN, 3.6); line([(428, 408), (434, 412)], 1.8)


# ------------------------------------------------------------------ the garden, the birds, the rocks
def leaf(p, a, l, w, fill, bend=.25, dry=False):
    """Its form alone, to see whether there is room: (outline, midrib)."""
    u = np.linspace(0, 1, 26); t = np.radians(a) + bend * (u - .1) * 2.2; c = np.asarray(p, float) + np.cumsum(np.stack([np.cos(t), np.sin(t)], 1), 0) * l / 26; h = w * np.sin(np.pi * u ** .8) ** .9 * (1 - .15 * u); s = ribbon(c, np.maximum(h, .5)); return s, c, h
def drawleaf(q, fill, veins=True):
    s, c, h = q; s = s if s.geom_type == 'Polygon' else s.buffer(.1); add(s, fill); edge(s, 3.8); line(c[:-1:3], 2.8, (1, .2)); n = len(c)
    if veins and h.max() > 9:
        t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); m = np.stack([-t[:, 1], t[:, 0]], 1)
        for i in range(5, n - 5, 4):
            for d in (-1, 1): line([c[i], c[i] + m[i] * d * h[i] * .45 + t[i] * h[i] * .35, c[min(i + 3, n - 1)] + m[i] * d * h[i] * .76 + t[i] * h[i] * .25], 1.8, (1, .1))
def flower(x, y, r, n=9, c1=RED, c2=OCHRE, turn=0.):
    """Two rows of petals with notched ends, a ring of seeds."""
    for row, (R_, col, k) in enumerate(((r, c1, n), (r * .66, c2, n))):
        for i in range(k):
            a = turn + (i + row * .5) * 2 * math.pi / k; t = A(math.cos(a), math.sin(a)); m = A(-t[1], t[0]); q = A(x, y); w = R_ * math.pi / k * 1.08
            form([(*(q + t * r * .2), 1), tuple(q + t * R_ * .62 + m * w * .92), tuple(q + t * R_ * .95 + m * w * .55), (*(q + t * R_ * .90), 1), tuple(q + t * R_ * .95 - m * w * .55), tuple(q + t * R_ * .62 - m * w * .92)], col, 3.6)
            line([q + t * R_ * .42, q + t * R_ * .76], 2); r > 34 and [line([q + t * R_ * .45 + m * d * w * .28, q + t * R_ * .72 + m * d * w * .46], 1.6) for d in (-1, 1)]
    disc(x, y, r * .33, PALE, 3.6); r > 34 and [disc(x + r * .24 * math.cos(t), y + r * .24 * math.sin(t), r * .055, RED, 1.8) for t in np.arange(11) * 2 * math.pi / 11]; disc(x, y, r * .13, INK, 0); disc(x, y, r * .05, PALE, 0)
def bloom(x, y, a, r, c=RED):
    """A half open flower from the side, like that of the pomegranate."""
    t = A(math.cos(math.radians(a)), math.sin(math.radians(a))); m = A(-t[1], t[0]); q = A(x, y); P = lambda u, v: q + t * u * r + m * v * r
    for v, k in ((-.62, .8), (.62, .8), (-.3, 1.), (.3, 1.), (0, 1.1)): form([(*P(.1, v * .3), 1), tuple(P(.55, v * 1.15 - .26)), (*P(k, v * 1.35), 1), tuple(P(.55, v * 1.15 + .26))], c if abs(v) != .3 else ORANGE, 3.5); line([P(.35, v * .8), P(k * .78, v * 1.2)], 1.9)
    form([(*P(-.12, 0), 1), tuple(P(.08, .3)), (*P(.42, .46), 1), tuple(P(.36, .2)), (*P(.52, 0), 1), tuple(P(.36, -.2)), (*P(.42, -.46), 1), tuple(P(.08, -.3))], GREEN, 3.5); line([P(-.05, 0), P(.36, 0)], 1.9)
def rose(x, y, r, c=OCHRE):
    for i in range(7): t = i * 2 * math.pi / 7; disc(x + r * .62 * math.cos(t), y + r * .62 * math.sin(t), r * .36, c, 3)
    disc(x, y, r * .36, RED, 3); disc(x, y, r * .13, PALE, 0)


def parakeet(x, y, k=1., f=1):
    """On its branch, with a long tail. f = -1 looks to the left."""
    T = lambda P: [(x + f * k * p[0], y + k * p[1], *p[2:]) for p in P]; L = lambda P, w, **q: line(T(P), w, **q)
    for d, c in ((-12, OCHRE), (0, GREEN), (11, RED)): form(T([(-52, 44, 1), (-84 + d, 110), (-116 + d * 1.6, 206), (-122 + d * 2.0, 262 - abs(d) * 2, 1), (-96 + d * 1.6, 210), (-62 + d, 120), (-34, 56, 1)]), c, 3.6); L([(-54, 66), (-90 + d * 1.2, 160), (-116 + d * 1.9, 240)], 2)
    b = form(T([(12, -92), (-22, -84), (-38, -54), (-48, -14), (-58, 34), (-44, 66), (-8, 62), (26, 34), (40, -8), (42, -46), (36, -78)]), GREEN); br = poly(T([(36, -40), (42, -10), (28, 32), (-6, 60), (-24, 58), (4, 20), (16, -20)])).intersection(b); add(br, SAND); edge(br, 2.8); dots(br, 13, 2.1, RED)
    w = form(T([(-28, -44), (4, -46), (14, -16), (0, 26), (-34, 62), (-76, 96, 1), (-66, 50), (-52, 4)]), OCHRE, 3.8)
    for j in range(5): L([(-44 - 3 * j, -22 + 13 * j), (-26 - 4 * j, -10 + 13 * j), (-10 - 6 * j, -20 + 13 * j), (4 - 5 * j, -12 + 12 * j)], 2.2, clip=w)
    for j in range(3): L([(-50 + 12 * j, 30), (-60 + 10 * j, 60), (-70 + 5 * j, 86)], 2, clip=w)
    band(T([(-34, -56), (0, -44), (40, -56)]), 9 * k, RED, pen=2.8); form(T([(34, -86, 1), (56, -84), (62, -64), (50, -46, 1), (48, -60), (36, -62, 1)]), RED, 3.6); L([(36, -70), (46, -68), (54, -58)], 2)
    disc(*T([(14, -76)])[0], 10.5 * k, PALE, 3.2); disc(*T([(15, -76)])[0], 5 * k, INK, 0); [form(T([(a, 56, 1), (a - 5, 74), (a + 4, 82), (a + 13, 74), (a + 10, 54, 1)]), SAND, 3) for a in (-22, 0)]
def hoopoe(x, y, k=1., f=1):
    T = lambda P: [(x + f * k * p[0], y + k * p[1], *p[2:]) for p in P]; L = lambda P, w, **q: line(T(P), w, **q)
    for d in (-9, 5): t = form(T([(-60, 28, 1), (-112, 44 + d), (-168, 74 + d * 1.5, 1), (-158, 92 + d, 1), (-104, 76 + d), (-54, 54, 1)]), INK, 3.4); band(T([(-118, 40 + d), (-112, 74 + d)]), 11 * k, PALE, pen=0.1)
    c = A(8, -92)
    for a in (-168, -146, -124, -102, -80): t = A(math.cos(math.radians(a)), math.sin(math.radians(a))); m = A(-t[1], t[0]); P = lambda u, v: tuple(c + t * u + m * v); q = form(T([(*P(6, 0), 1), P(34, 7), P(54, 6), (*P(66, 0), 1), P(54, -6), P(34, -7)]), ORANGE, 3); tip = poly(T([(*P(52, 7), 1), (*P(67, 0), 1), (*P(52, -7), 1)])).intersection(q); add(tip, INK)
    form(T([(14, -112), (-10, -104), (-18, -78), (-34, -44), (-58, -6), (-68, 34), (-50, 58), (-8, 56), (30, 30), (44, -10), (38, -52), (36, -84), (30, -104)]), ORANGE); form(T([(32, -100, 1), (66, -96), (104, -78, 1), (68, -86), (34, -84, 1)]), INK, 3)
    w = form(T([(-30, -36), (4, -38), (18, -12), (2, 22), (-40, 48), (-92, 62, 1), (-74, 26), (-54, -8)]), PALE, 3.8)
    for j in range(5): b = ribbon(crom(T([(-20 - 15 * j, -50 + 20 * j), (-8 - 12 * j, -20 + 15 * j), (2 - 13 * j, 14 + 16 * j)])), 5.4 * k).intersection(w); add(b, INK)
    edge(w, 3.8); disc(*T([(16, -92)])[0], 9 * k, PALE, 3); disc(*T([(17, -92)])[0], 4.6 * k, INK, 0); [L([(a, 54), (a + 1, 78)], 4) for a in (-18, 2)]; [L([(a - 9, 82), (a + 2, 78), (a + 14, 82)], 3.4) for a in (-18, 2)]


def garden(keep):
    """Stems first, big flowers next, then leaves wherever there is room, the large ones before the small."""
    q = np.random.RandomState(11); stems = [
        [(40, 1450), (70, 1240), (44, 1040), (86, 860), (52, 690), (120, 540), (92, 380), (170, 250), (150, 110), (230, -10)], [(60, 960), (110, 900), (170, 800), (178, 742)], [(105, 470), (200, 420), (300, 440), (330, 520), (300, 620), (330, 700)], [(160, 230), (250, 190), (330, 230), (346, 320)], [(170, 160), (270, 90), (340, 60), (372, -10)],
        [(1600, 1450), (1560, 1270), (1590, 1080), (1530, 900), (1580, 720), (1510, 560), (1560, 400), (1490, 250), (1520, 110), (1450, -10)], [(1535, 880), (1440, 850), (1370, 890), (1330, 990), (1350, 1090)], [(1525, 590), (1440, 620), (1360, 590), (1300, 640), (1290, 740)], [(1575, 1160), (1480, 1130), (1410, 1170), (1370, 1250)], [(1520, 280), (1420, 330), (1330, 300)],
        [(1500, 190), (1380, 110), (1240, 90), (1120, 150), (1010, 120), (930, 190), (940, 280)], [(1230, 92), (1160, 40), (1060, 30), (960, 50), (900, -10)], [(940, 60), (860, 90)], [(1300, 1100), (1270, 1180), (1310, 1260), (1290, 1330)]]
    busy = keep; S = []
    for P in stems: s = LineString(crom(P)).buffer(5.2).difference(busy); S.append((s, crom(P)))
    big = [(1366, 318, 92, 'f', .2), (128, 640, 74, 'f', .5), (1016, 210, 66, 'f', .1), (1430, 1010, 70, 'f', .7), (330, 380, 0, 'b', 60, 62), (330, 690, 0, 'b', 95, 58), (236, 62, 0, 'b', -40, 60), (1290, 748, 0, 'b', 95, 60), (1120, 66, 0, 'b', -20, 50), (1490, 60, 0, 'b', -120, 58), (60, 330, 0, 'b', -120, 56), (1590, 860, 0, 'b', -50, 52), (1238, 420, 0, 'r', 26), (1186, 250, 0, 'r', 24), (60, 1130, 0, 'r', 30), (1390, 1230, 0, 'r', 26), (880, 110, 0, 'r', 24), (1590, 520, 0, 'r', 26)]
    birds = [box(80, 700, 260, 800), box(1370, 380, 1560, 760)]; room = [busy]
    F = []
    for b in big:
        c, r = Point(b[0], b[1]), b[2] or (b[5] * 1.05 if b[3] == 'b' else b[4] * 1.1)
        if b[3] == 'b': c = Point(b[0] + math.cos(math.radians(b[4])) * b[5] * .5, b[1] + math.sin(math.radians(b[4])) * b[5] * .5); r = b[5] * .72
        d = c.buffer(r + 4)
        if d.intersection(busy).area < 60: F.append(b); busy = busy.union(d)
        else: print('no room for', b)
    sl = unary_union([s for s, _ in S]); L = []; wall = busy.buffer(3); cols = [GREEN, GREEN, OCHRE, GREEN, OCHRE, SAND, RED]; from shapely.prepared import prep
    def grow(sizes, step, tries):
        nonlocal wall
        for s, c in S:
            p, e = along(c, step)
            for i, (a, t) in enumerate(zip(p, e)):
                for side in ((1, -1) if i % 2 else (-1, 1)):
                    if not (-30 < a[0] < W + 30 and -30 < a[1] < H + 30): continue
                    best = None
                    for l in sizes:
                        for ang in q.permutation(tries):
                            r = leaf(a + A(-t[1], t[0]) * side * 4, math.degrees(math.atan2(t[1], t[0])) + side * ang, l, l * q.uniform(.17, .215), '', bend=-side * q.uniform(.1, .5)); body = r[0]
                            if not body.is_valid: continue
                            cut = body.intersection(wall)
                            if cut.area < 6: best = r; break
                        if best: break
                    if best and best[0].difference(box(-60, -60, W + 60, H + 60)).area < 1: L.append((best, cols[q.randint(len(cols))])); wall = wall.union(best[0].buffer(3.2))
    grow((112, 96, 80), 58, (34, 52, 70)); grow((70, 58, 46), 34, (30, 55, 80, 105)); grow((38, 30), 22, (40, 70, 100))
    for s, c in S: add(s, GREEN); edge(s, 3.4)
    for r, c in L: drawleaf(r, c)
    # curls and small buds in what is left
    for s, c in S:
        for a, t in zip(*along(c, 40)):
            side = q.choice((-1, 1)); m = A(-t[1], t[0]) * side; u = np.linspace(0, 1, 30); th = 4.6 * u; ctr = a + m * 26 + t * 10; r = 15 * (1 - .75 * u); C_ = np.vstack([a, ctr + np.stack([np.cos(th * side + math.atan2(-m[1], -m[0])) * r, np.sin(th * side + math.atan2(-m[1], -m[0])) * r], 1)]); z = LineString(C_).buffer(5)
            if z.intersection(wall).area < 3 and box(0, 0, W, H).contains(z): line(C_, 4.2, (1, .3), smooth=False); disc(*C_[-1], 4, RED, 2); wall = wall.union(z.buffer(4))
    for b in F: flower(b[0], b[1], b[2], 9, turn=b[4]) if b[3] == 'f' else bloom(b[0], b[1], b[4], b[5]) if b[3] == 'b' else rose(b[0], b[1], b[4])
    return wall
def rocks(row):
    """The rocks of the yellow pass: broken blocks with split layers, one row behind the hooves and one before them."""
    q = np.random.RandomState(8 + row); out = []; cols = ('#c99a3f', OCHRE, '#d0a548', SAND); x = -70.
    while x < W + 60:
        w = q.uniform(200, 330); t = (1374, 1412)[row] + q.uniform(-14, 12) - (0 if row else 24 * max(0, abs(x + w / 2 - 740) / 800 - .5) * 2); a, b = q.uniform(.18, .34), q.uniform(.62, .82); d = q.uniform(8, 26, 4)
        P = [(x, H + 60, 1), (x - 4, t + 34 + d[0], 1), (x + w * .07, t + 14 + d[1] * .5), (x + w * a, t + d[2] * .3, 1), (x + w * (a + b) / 2, t - 7), (x + w * b, t + d[3] * .4, 1), (x + w * .95, t + 22 + d[0] * .6), (x + w + 5, t + 48, 1), (x + w, H + 60, 1)]
        s = form(P, cols[q.randint(4)], PEN); out.append(s); m = x + w * a
        line([(m, t + d[2] * .3), (m + 7, t + 26), (m - 5, t + 58), (m + 3, t + 110)], 3.2, (1, .3), clip=s); n = x + w * b; line([(n, t + d[3] * .4), (n - 9, t + 22), (n - 4, t + 46)], 2.8, (1, .2), clip=s)
        for k in range(4): y = t + 20 + 17 * k; line([(m + 12, y + q.uniform(-3, 3)), ((m + n) / 2, y - 6), (n - 14 - 13 * (k % 2), y + 3)], 2.2, clip=s); line([(x + 9, y + 26), (m - 14, y + 14)], 2.0, clip=s); line([(n + 8, y + 12), (x + w - 9, y + 26)], 2.0, clip=s)
        x += w * q.uniform(.86, .97)
    return unary_union(out)
def fill(busy, n=230):
    """Small flowers, sprigs and seeds in every gap that is left, the widest first."""
    from PIL import Image, ImageDraw
    from scipy import ndimage as nd
    global FINE; q = np.random.RandomState(6); k = 4; im = Image.new('L', (W // k, H // k), 1); d = ImageDraw.Draw(im)
    for p in parts(busy): d.polygon([(x / k, y / k) for x, y in p.exterior.coords], fill=0); [d.polygon([(x / k, y / k) for x, y in r.coords], fill=1) for r in p.interiors]
    O = np.array(im, bool); yy, xx = np.mgrid[:H // k, :W // k]
    for i in range(n):
        E = nd.distance_transform_edt(np.pad(O, 1, constant_values=True))[1:-1, 1:-1]; y, x = np.unravel_index(E.argmax(), E.shape); r = E[y, x] * k - 5; X, Y = x * k + 2., y * k + 2.
        if r < 8: break
        FINE = float(np.clip(r / 60, .48, .95)); a = q.uniform(0, 360); u = lambda t: A(math.cos(math.radians(t)), math.sin(math.radians(t)))
        if r > 34:
            r = min(r, 78); m = i % 3; f = r * (.62 if m else .56)
            for j in range(8 if m else 6): t = a + j * 360 / (8 if m else 6); drawleaf(leaf(A(X, Y) + u(t) * f * .8, t - 12, r - f * .8, r * .17, '', bend=.25), (GREEN, OCHRE, GREEN, SAND)[(i + j * (m == 1)) % 4], r > 50)
            flower(X, Y, f, 7 if m else 6, (RED, ORANGE, RED)[m], (OCHRE, RED, PALE)[m], q.rand())
        elif r > 21:
            if i % 2: bloom(*(A(X, Y) - u(a) * r * .45), a, r * 1.05); [drawleaf(leaf(A(X, Y) - u(a) * r * .5, a + s * 78, r * .72, r * .2, '', bend=-s * .5), GREEN, False) for s in (-1, 1)]
            else: [drawleaf(leaf(A(X, Y) + u(a + j * 72) * r * .2, a + j * 72, r * .78, r * .24, '', bend=.1), (GREEN, OCHRE)[i % 4 == 0], False) for j in range(5)]; disc(X, Y, r * .24, RED, 3)
        elif r > 14: rose(X, Y, r * .98, (OCHRE, RED, PALE)[i % 3])
        else: disc(X, Y, min(r * .6, 7), (RED, OCHRE, GREEN)[i % 3], 2.8)
        O &= (xx * k + 2 - X) ** 2 + (yy * k + 2 - Y) ** 2 > (r + 3) ** 2
    FINE = 1.


def run(s, col):
    """The dye does not stop at the line: here it runs over a little, there it falls short."""
    if col in (INK, '#f0dfb6') or s.area < 700 or s.geom_type != 'Polygon': return s
    f = lambda c: c + np.stack([2.3 * np.sin(c[:, 0] / 31 + c[:, 1] / 47) + 1.3 * np.sin(c[:, 1] / 13 + 1), 2.1 * np.sin(c[:, 1] / 29 - c[:, 0] / 53 + 2) + 1.3 * np.sin(c[:, 0] / 12)], 1)
    z = s.buffer(.9).segmentize(6); z = Polygon(f(np.array(z.exterior.coords)), [f(np.array(r.coords)) for r in z.interiors]); return z if z.is_valid else z.buffer(0)
def pratap():
    """Maharana Pratap on Chetak."""
    global ITEMS, g
    def record(f): global ITEMS; keep, ITEMS = ITEMS, []; r = f(); mine, ITEMS = ITEMS, keep; return mine, r
    def king(): horse(); back(); saddle(); harness(); horsehead(); leg(); body(); reins(); hand2(); neck(); face(); helmet(); arm(); spear(); hand()
    F = (.88, 0, 0, .88, 132, -4); put = lambda L: [(affinity.affine_transform(a, F), c) for a, c in L]
    K, _ = record(king); K = put(K); R1, r1 = record(lambda: rocks(0)); R2, r2 = record(lambda: rocks(1)); shape = unary_union([a.buffer(.5) for a, _ in K]).buffer(9)
    B, _ = record(lambda: (parakeet(172, 800, .98, 1), hoopoe(1452, 560, 1.02, -1))); bs = unary_union([a.buffer(.5) for a, _ in B]).buffer(8)
    keep = unary_union([shape, bs, r1.buffer(4), r2]); G_, _ = record(lambda: garden(keep)); full = unary_union([keep] + [a.buffer(2) for a, _ in G_]); X_, _ = record(lambda: fill(full))
    ITEMS = X_ + G_ + B + R1 + K + R2
    cut = box(0, 0, W, H); ITEMS = [(run(s, c).intersection(cut), c) for s, c in ITEMS if s.intersects(cut)]


# ------------------------------------------------------------------ to look at, and to render
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def parts(s): return [p for p in (s.geoms if hasattr(s, 'geoms') else [s]) if p.geom_type == 'Polygon' and p.area > .3] if s.geom_type != 'GeometryCollection' else [q for p in s.geoms for q in parts(p)]
def quick(path, k=2):
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (W * k, H * k), rgb(CLOTH)); d = ImageDraw.Draw(im)
    for s, c in ITEMS:
        for p in parts(s):
            if not p.interiors: d.polygon([(x * k, y * k) for x, y in p.exterior.coords], fill=rgb(c)); continue
            x0, y0, x1, y1 = [int(v * k) for v in p.bounds]; m = Image.new('1', (x1 - x0 + 3, y1 - y0 + 3)); e = ImageDraw.Draw(m); o = lambda r: [(x * k - x0 + 1, y * k - y0 + 1) for x, y in r.coords]; e.polygon(o(p.exterior), fill=1); [e.polygon(o(r), fill=0) for r in p.interiors]; im.paste(rgb(c), (x0 - 1, y0 - 1), m)
    im.resize((W, H), Image.LANCZOS).save(path)


def render(path, samples=24):
    """The forms as flat meshes, one over the other, before a camera without perspective. No lamp and no shade: only the dye, taken up a little unevenly by the threads of the cloth."""
    import bpy
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; V, T, C, K = [], [], [], []; lin = lambda h: [(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (v / 255 for v in rgb(h))]
    for i, (s, c) in enumerate([(box(-5, -5, W + 5, H + 5), CLOTH)] + ITEMS):
        for p in parts(s):
            p = p.simplify(.12); L = [list(r.coords)[:-1] for r in [p.exterior, *p.interiors]]; f = [v for r in L for v in r]
            if min(map(len, L)) < 3: continue
            t = tessellate_polygon([[Vector((x, y, 0)) for x, y in r] for r in L]); n = len(V); V += [(x / 100, (H - y) / 100, i * .0002) for x, y in f]; T += [tuple(n + k for k in q) for q in t]; C += [(*lin(c), 1.)] * len(f); K += [1. if c == INK else (.0 if i == 0 else .5)] * len(f)
    m = bpy.data.meshes.new('cloth'); m.from_pydata(V, [], T); a = m.color_attributes.new('dye', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(C, 'f').ravel()); b = m.attributes.new('ink', 'FLOAT', 'POINT'); b.data.foreach_set('value', np.array(K, 'f')); o = bpy.data.objects.new('cloth', m); sc.collection.objects.link(o)
    M = bpy.data.materials.new('dye'); M.use_nodes = True; t = M.node_tree; N, L = t.nodes, t.links; N.clear(); m.materials.append(M)
    def node(k, **q): x = N.new(k); [setattr(x, a, v) for a, v in q.items()]; return x
    def noise(sx, sy, scale, detail=3.): c = node('ShaderNodeMapping'); c.inputs['Scale'].default_value = (sx, sy, 0); L.new(G.outputs['Object'], c.inputs[0]); n = node('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; L.new(c.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def calc(op, a, b=None): x = node('ShaderNodeMath', operation=op); [L.new(v, x.inputs[i]) if hasattr(v, 'node') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None]; return x.outputs[0]
    around = lambda v, k: calc('MULTIPLY', calc('SUBTRACT', v, .5), k)
    G = node('ShaderNodeTexCoord'); D = node('ShaderNodeAttribute', attribute_name='dye'); I = node('ShaderNodeAttribute', attribute_name='ink'); ink = calc('GREATER_THAN', I.outputs['Fac'], .9)
    cloud, patch, warp, weft, grain = noise(1, 1, .5), noise(1, 1, 3.2, 5.), noise(34, 1.6, 1.), noise(1.6, 34, 1.), noise(1, 1, 22., 2.)
    v = calc('ADD', calc('ADD', around(cloud, .22), around(patch, .20)), calc('ADD', calc('ADD', around(warp, .20), around(weft, .20)), around(grain, .14)))
    hsv = node('ShaderNodeHueSaturation'); L.new(D.outputs['Color'], hsv.inputs['Color']); L.new(calc('ADD', .98, v), hsv.inputs['Value']); L.new(calc('ADD', 1., around(patch, -.25)), hsv.inputs['Saturation'])
    thin = node('ShaderNodeMix', data_type='RGBA'); f = calc('MULTIPLY', ink, calc('MAXIMUM', 0., calc('ADD', around(patch, .55), around(warp, .35)))); L.new(f, thin.inputs[0]); L.new(hsv.outputs[0], thin.inputs[6]); thin.inputs[7].default_value = (*lin('#7a5a3c'), 1)
    e = node('ShaderNodeEmission'); L.new(thin.outputs[2], e.inputs[0]); u = node('ShaderNodeOutputMaterial'); L.new(e.outputs[0], u.inputs[0])
    c = bpy.data.cameras.new('eye'); c.type = 'ORTHO'; c.ortho_scale = W / 100; o = bpy.data.objects.new('eye', c); o.location = (W / 200, H / 200, 20); sc.collection.objects.link(o); sc.camera = o; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = path; bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); pratap(); print(len(ITEMS), 'forms')
    if sys.argv[2] == 'quick': quick(os.path.join(out, 'kalam_quick.png'))
    if sys.argv[2] == 'render': render(os.path.join(out, 'kalam.png'))
