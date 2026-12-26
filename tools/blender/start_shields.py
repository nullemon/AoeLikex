"""The two shields of the start menu, each a piece of its own, made after real dhals (photographs looked at: steel dhals of the Otago Museum and the Royal Ontario Museum, Rajasthani hide dhal of the Royal Ontario Museum).

    ZOOM=4 SAMPLES=200 KEEP=<folder> python3 tools/blender/start_shields.py <outdir> close      both, on the crimson cloth
    ... shield0 | shield1        one shield with its sabre on a clear ground, a layer that can swing
    ... shadow0 | shadow1        only the shadow it throws on the cloth, on a clear ground

shield0: Rajput steel, blued, a gilt vine in relief round the edge, a hill fort chased in the middle. shield1: hide of the Deccan, lacquered, painted border, brass elephant.
Everything stands where it hangs in the menu (start_menu.py) and is seen by the camera of the pavilion, ZOOM times as large as on a screen of 1920. BOX of the picture in points: 75 to 445, 262 to 474.
"""
import os, sys, math, random
import numpy as np, bpy
from mathutils import Vector, Matrix
from scipy import ndimage as nd
OUT, WHAT = sys.argv[1], sys.argv[2]
import pavilion as P
import relief, ui_kit, start_menu as M
from relief import Slab, spline
from core import mesh, rod, tube, ball, loft, joint
R = math.radians; relief.K = int(os.environ.get('FINE', 4)); K = relief.K; U = .26 / 190; C0 = 200.      # metres of one slab unit; the middle of the slab
CROP = (75, 262, 445, 474)


class Plate(Slab):
    """A slab that only works where the outline is, and remembers what is gilt."""
    def __init__(s, seed): Slab.__init__(s, 400, 400, seed=seed); s.G = np.zeros(s.H.shape); s.T = np.hypot(s.x - C0, s.y - C0) / 190; s.a = np.arctan2(C0 - s.y, s.x - C0)
    def box(s, Q, pad=2):
        r, c = np.where(Q.any(1))[0], np.where(Q.any(0))[0]
        return None if not len(r) else (slice(max(0, r[0] - pad), r[-1] + pad + 1), slice(max(0, c[0] - pad), c[-1] + pad + 1))
    def lay(s, Q, h, r, z=0., col=None, gold=None):
        b = s.box(Q)
        if b is None: return Q
        q = Q[b]; n = z + s.puff(q, h, r); up = q & (n > s.H[b]); s.H[b] = np.where(up, n, s.H[b])
        if gold is not None: s.G[b] = np.where(up, gold, s.G[b])
        out = np.zeros_like(Q); out[b] = up; return out
    def cut(s, Q, h, r=1.5):
        b = s.box(Q)
        if b is not None: s.H[b] = s.H[b] - s.puff(Q[b], h, r)
    def at(s, t, a): return C0 + 190 * t * math.cos(a), C0 - 190 * t * math.sin(a)
    def leaf(s, x, y, ang, l, w, h, z, gold=1., curl=0.):
        c, d = math.cos(ang), math.sin(ang); T = lambda u, v: (x + u * c + (v + curl * (u / l) ** 2) * d, y - u * d + (v + curl * (u / l) ** 2) * c); q = [(l * t, w / 2 * math.sin(math.pi * t ** .72) ** .8) for t in np.linspace(0, 1, 9)]
        Q = s.poly([T(u, v) for u, v in q] + [T(u, -v) for u, v in q[::-1]]); s.lay(Q, h, w * .45, z, gold=gold); s.cut(s.line([T(l * t, 0) for t in np.linspace(.06, .82, 5)], max(.5, w * .10), 3) & Q, h * .42, .6)
    def ring(s, t0, t1, h, r, z=0., gold=None): return s.lay((s.T > t0) & (s.T < t1), h, r, z, gold=gold)


def steel():
    s = Plate(5); pi = math.pi; g = random.Random(8)
    s.H += .55 * s.noise(46, seed=1) + .16 * s.noise(13, seed=2)                       # beaten by hand: never quite even
    for _ in range(16): x, y = s.at(g.uniform(.1, .72), g.uniform(0, 6.28)); s.cut(s.disc(x, y, g.uniform(1.5, 4.5), g.uniform(1.5, 4)), g.uniform(.3, .9), 4)      # dents
    # outer band, gilt, with a dark creeper left free, ended by teeth
    n = 84; a = (s.a / (2 * pi) * n) % 1; tooth = .900 - .022 * (1 - np.abs(a * 2 - 1)); band = (s.T > tooth) & (s.T < .962); s.lay(band, 1.5, 1.2, .7, gold=.92)
    u = s.a * 60; v = (s.T - .932) / .014; curl = np.abs(np.sin(u) * .75 - v); s.G[band & (curl < .20) & (s.T > .91)] = .1; dots = np.hypot(((s.a / (2 * pi) * 120) % 1 - .5) * 9.3, (s.T - (.932 + .012 * np.sign(np.sin(u + .01)) * -1)) * 190); s.G[band & (dots < 1.1)] = .1
    s.ring(.955, 1.01, 5.2, 4.2, .4, gold=.85); s.ring(.950, .957, 1.5, .8, .8, gold=.3)
    # the vine: a stem in waves, a flower of nine petals in every bend, buds between
    N = 10; stem = [s.at(.785 + .042 * math.sin(N * b), b) for b in np.linspace(0, 2 * pi, 420)]; s.lay(s.line(stem, 5.4, 0), 4.4, 2.7, .2, gold=1.); s.cut(s.line(stem, .8, 0), .6, .5)
    for i in range(2 * N):
        b = (i + .5) * pi / N; e = 1 if i % 2 == 0 else -1; t = .785 + .042 * e * -1 * .55; x, y = s.at(t, b)
        out = b if e < 0 else b + pi
        if i % 2 == 0:
            for q in range(9): s.leaf(x, y, out + (q - 4) * .62, 19.5 - abs(q - 4) * .9, 7.6, 4.2, 2.2 + .3 * (q % 2))
            s.lay(s.disc(x, y, 4.4), 4., 4.4, 4., gold=1.); [s.cut(s.disc(x + 5.4 * math.cos(c), y + 5.4 * math.sin(c), 1.), 1.6, .8) for c in np.linspace(0, 2 * pi, 6)[:-1]]
        else:
            for q in (-1, 0, 1): s.leaf(x, y, out + q * .75, 14, 7.6, 3.6, 1.6)
            for q, (du, dv) in enumerate(((0, 0), (5, 3), (5, -3), (10, 0), (10, 6), (10, -6), (15, 3), (15, -3), (19.5, 0))): c, d = math.cos(b), math.sin(b); w = -du * .8 * e * -1; s.lay(s.disc(x + (w * c - dv * .8 * d) * 1, y - (w * d + dv * .8 * c), 2.5), 2.8, 2.5, 1.2, gold=1.)
        for q in (-1, 1): bb = b + q * .115; x1, y1 = s.at(.785 + .042 * math.sin(N * bb), bb); s.leaf(x1, y1, bb + (pi if e < 0 else 0) + q * .8, 9, 4.6, 2.4, .8, curl=q * 2)
    s.G[(np.abs(s.T - .712) < .0035)] = .9; s.G[np.abs(s.T - .702) < .0014] = .9      # two gold wires hammered into the plate
    # gilt collars of the bosses: toothed, pierced
    for i in range(4):
        x, y = s.at(.638, pi / 4 + i * pi / 2); r = np.hypot(s.x - x, s.y - y); b = np.arctan2(s.y - y, s.x - x); Q = r < 22.4 - 3.8 * np.abs(((b / (2 * pi) * 18) % 1) * 2 - 1); s.lay(Q, 2.6, 1.3, .8, gold=1.)
        for c in np.linspace(0, 2 * pi, 19)[:-1]: X_, Y_ = x + 17.6 * math.cos(c), y + 17.6 * math.sin(c); s.cut(s.disc(X_, Y_, 1.25), 3.4, .7); s.G[s.disc(X_, Y_, 1.1)] = 0
    fort(s); return finish(s, .6)


def fort(s):
    """A hill fort chased out of the plate: rock, curtain wall, round bastions, the gate with its cusped arch, the palace above."""
    k, cx, cy = 1.0, C0, C0 - 4; q = lambda x0, y0, x1, y1, r=0: s.rect(cx + x0 * k, cy + y0 * k, cx + x1 * k, cy + y1 * k, r); po = lambda pts, sub=0: s.poly([(cx + a * k, cy + b * k) for a, b in pts], sub); G = .95
    merlon = lambda x, y, w, h: po([(x - w, y), (x - w, y - h * .55), (x - w * .55, y - h * .86), (x, y - h), (x + w * .55, y - h * .86), (x + w, y - h * .55), (x + w, y)])
    courses = lambda Q, y0, y1, st, w, seed, bow=0., xc=0.: [s.cut(po([(xc - 90, y + .35 + bow), (xc, y + .35 - bow), (xc + 90, y + .35 + bow), (xc + 90, y - .35 + bow), (xc, y - .35 - bow), (xc - 90, y - .35 + bow)]) & Q, .8, .5) for y in np.arange(y0, y1, st)] + [s.cut(q(x + (j % 2) * w / 2, y, x + (j % 2) * w / 2 + .7, y + st) & Q, .7, .4) for j, y in enumerate(np.arange(y0, y1, st)) for x in np.arange(-88, 88, w)]
    # the palace on the height behind
    cy += 13 * k
    Q = q(-30, -46, 30, 0); s.lay(Q, 6, 3 * k, 1.5, gold=G); [s.cut(po([(x - 4, -18), (x - 4, -30), (x - 2.6, -34), (x, -37), (x + 2.6, -34), (x + 4, -30), (x + 4, -18)]), 3.6, 1.2) for x in (-21, -7, 7, 21)]; s.lay(q(-33, -48, 33, -44, 1), 6, 1.6 * k, 1.5, gold=G); s.lay(q(-32, -17, 32, -13, 1), 6, 1.6 * k, 1.5, gold=G)
    for x, w, y in ((-22, 9, -48), (22, 9, -48), (0, 12.5, -48)):      # open kiosks with low ribbed roofs
        [s.lay(q(x + u * w * .8 - .9, y - 11, x + u * w * .8 + .9, y), 4.5, .9, 1, gold=G) for u in (-1, -.35, .35, 1)]; s.lay(q(x - w - 1.5, y - 13, x + w + 1.5, y - 10.2), 6.5, 1.3, 1, gold=G)
        D_ = po([(x - w * .84, y - 12.6), (x - w * .84, y - 16), (x - w * .6, y - 12.6 - w * .72), (x, y - 13 - w * .98), (x + w * .6, y - 12.6 - w * .72), (x + w * .84, y - 16), (x + w * .84, y - 12.6)]); s.lay(D_, 7, w * .8 * k, 1, gold=G); [s.cut(s.line([(cx + x * k, cy + (y - 13 - w * .95) * k), (cx + (x + u * w * .55) * k, cy + (y - 12.6 - w * .5) * k), (cx + (x + u * w * .7) * k, cy + (y - 13) * k)], .7) & D_, .8, .5) for u in (-.75, 0, .75)]; s.lay(q(x - .8, y - 19 - w * .95, x + .8, y - 12 - w * .95), 5, .8, 1.5, gold=G); s.lay(s.disc(cx + x * k, cy + (y - 14.6 - w * .98) * k, 1.7 * k), 5, 1.6, 2, gold=G)
    cy -= 13 * k
    # curtain wall
    Q = q(-76, -2, 76, 40); s.lay(Q, 6.5, 4 * k, 2, gold=G); courses(Q, 2, 40, 6.2, 12, 1); [s.lay(merlon(-70 + i * 10, -1, 3.9, 9), 6.5, 2.2, 2, gold=G) for i in range(15)]; s.lay(q(-76, -2.5, 76, .8), 8, 1.4, 2, gold=G)
    # bastions, nearer and rounder
    for x, w, t, h in ((-79, 11, -3, 9), (79, 11, -3, 9), (-44, 17, -11, 16), (44, 17, -11, 16)):
        Q = po([(x - w * 1.1, 45), (x - w, 0), (x - w * .97, t), (x + w * .97, t), (x + w, 0), (x + w * 1.1, 45)]); s.lay(Q, h, w * k, 3, gold=G); st = 6.2
        for j, y in enumerate(np.arange(t + 12, 44, st)):
            s.cut(po([(x + u * w * 1.2, y + 2.2 * (1 - u * u) + .4) for u in np.linspace(-1, 1, 11)] + [(x + u * w * 1.2, y + 2.2 * (1 - u * u) - .4) for u in np.linspace(1, -1, 11)]) & Q, .9, .5)
            for u in np.linspace(-.8, .8, 5): u += (j % 2) * .18; s.cut(q(x + w * math.sin(u * 1.3) - .3, y + 2 * (1 - u * u), x + w * math.sin(u * 1.3) + .4, y + st + 2 * (1 - u * u)) & Q, .7, .4)
        for dy, o, hh in ((8, 1.5, 2.2), (1.5, 2.2, 3.2)): s.lay(po([(x + u * (w + o), t + dy + 2.0 * (1 - u * u) - 1.5) for u in np.linspace(-1, 1, 11)] + [(x + u * (w + o), t + dy + 2.0 * (1 - u * u) + 1.5) for u in np.linspace(1, -1, 11)]), h * .55 + hh, 1.4, 3 + h * .42, gold=G)
        m_ = 5 if w > 15 else 4
        for i in range(m_): u = (i + .5) / m_ * 2 - 1; s.lay(merlon(x + (w + 1) * math.sin(u * 1.35), t + .8 + 1.6 * (1 - u * u), 3.7 * math.cos(u * 1.05) + .4, 11), h * .75 * math.sqrt(max(.1, 1 - (.9 * u) ** 2)) + 2, 2.2, 3, gold=G)
        for y in ((t + 17), ): s.cut(q(x - 1.2, y, x + 1.2, y + 7, .8) & Q, 5, 1.)
    # gate
    Q = q(-21, -12, 21, 45); s.lay(Q, 12, 3.4 * k, 4, gold=G); s.lay(q(-23, -13, 23, -8.6, 1), 14, 1.8, 4, gold=G); [s.lay(merlon(-18 + i * 9, -12, 3.7, 11.5), 11, 2.2, 4, gold=G) for i in range(5)]
    fr = po([(-15.5, 45), (-15.5, 4), (15.5, 4), (15.5, 45)]); s.cut(fr, 1.6, .8); arch = po([(-11.5, 46), (-11.5, 23), (-10.6, 19), (-8, 18), (-7.4, 14), (-4.2, 12.6), (-3, 9.6), (0, 7), (3, 9.6), (4.2, 12.6), (7.4, 14), (8, 18), (10.6, 19), (11.5, 23), (11.5, 46)]); s.cut(arch, 8, 1.2)
    s.cut(q(-.4, 12, .4, 46) & arch, 1.2, .5); [s.lay(s.disc(cx + x * k, cy + y * k, .95), 1.5, .9, 6.6, gold=G) for x in (-8.6, -5.6, -2.6, 2.6, 5.6, 8.6) for y in range(20, 45, 5)]; [s.lay(s.disc(cx + e * 12 * k, cy + 8 * k, 2), 2, 2, 14, gold=G) for e in (-1, 1)]
    # the hill it stands on: ledges of rock that fall away to both sides, a road that winds up to the gate, bushes
    g = random.Random(2); up = lambda u, y: y + 5.5 * u * u + 1.6 * math.sin(u * 7 + y) + .8 * math.sin(u * 17 + y * 2)
    hill = po([(-92, 36), (-60, 33), (-20, 36), (20, 36), (60, 33), (92, 36), (80, 50), (62, 58), (58, 68), (44, 80), (20, 87), (-6, 88), (-28, 85), (-48, 77), (-59, 66), (-64, 57), (-82, 49)], 5); s.lay(hill, 10, 26 * k, 1.5, gold=G)
    for y, w, h in ((40, 88, 13.5), (50, 72, 12.5), (60, 56, 11), (70, 46, 9)):      # each ledge: a rounded brow and a shadow under it
        x = -w
        while x < w - 4:
            d = g.uniform(13, 30); a, b = x / 90, min(w, x + d) / 90; top = [(90 * u, up(u, y) + g.uniform(-1.2, 1.2)) for u in np.linspace(a, b, 6)]; low = [(90 * u, up(u, y) + (7.5 + g.uniform(-2, 2.5)) * math.sin(math.pi * min(1, .12 + .88 * (n / 5))) + 2) for n, u in enumerate(np.linspace(b, a, 6))]; s.lay(po(top + low, 4) & hill, h, 5.5, 1 + g.uniform(-1, 1), gold=G * g.uniform(.86, 1)); x += d * .93
    road = [(0, 42), (9, 48), (26, 52), (30, 57), (10, 61), (-18, 65), (-24, 71), (-4, 77), (10, 86)]; Q = s.line([(cx + a * k, cy + b * k) for a, b in road], 6.5 * k, 10) & hill; m = nd.gaussian_filter(Q.astype(float), .8 * K); flat_ = nd.gaussian_filter(s.H, 5 * K); s.H = s.H * (1 - m) + (flat_ + .4) * m; s.G = np.where(Q, s.G * .93, s.G)
    for _ in range(26):
        x, y = g.uniform(-74, 74), g.uniform(42, 80); X_, Y_ = cx + x * k, cy + y * k; c = (int(Y_ * K), int(X_ * K))
        if hill[c] and not Q[c]: [s.lay(s.disc(X_ + g.uniform(-2.4, 2.4), Y_ + g.uniform(-1.6, 1), g.uniform(1.4, 2.4)), 2.6, 2, s.H[c] - .6, gold=G) for _ in range(5)]


def hide():
    s = Plate(9); pi = math.pi; g = random.Random(5); s.H += .9 * s.noise(60, seed=1) + .30 * s.noise(12, seed=2); s.V = np.zeros(s.H.shape)      # V: gold paint, flat on the lacquer
    for lo, hi in ((.930, .938), (.944, .947), (.800, .808), (.791, .794)): s.V[(s.T > lo) & (s.T < hi)] = 1
    s.ring(.957, 1.01, 5.4, 4.6, .2); s.V[(s.T > .985)] = 1; s.V[(s.T > .957) & (s.T < .963)] = 1
    N = 14; mask = np.zeros(s.H.shape, bool); stem = [s.at(.869 + .030 * math.sin(N * b), b) for b in np.linspace(0, 2 * pi, 500)]; mask |= s.line(stem, 1.9, 0)
    def fl(x, y, ang, l, w): c, d = math.cos(ang), math.sin(ang); q = [(l * t, w / 2 * math.sin(pi * t ** .75) ** .8) for t in np.linspace(0, 1, 8)]; return s.poly([(x + u * c + v * d, y - u * d + v * c) for u, v in q] + [(x + u * c - v * d, y - u * d - v * c) for u, v in q[::-1]])
    for i in range(2 * N):
        b = (i + .5) * pi / N; e = 1 if i % 2 == 0 else -1; x, y = s.at(.869 - .010 * e, b)
        for q in range(6): mask |= fl(x, y, b + q * pi / 3, 7.6, 4.4)
        mask &= ~s.disc(x, y, 1.5)
        for o in (-1, 1):
            for w in (.55, 1.0): bb = b + o * w * .1; t = .869 + .030 * math.sin(N * bb); x1, y1 = s.at(t, bb); mask |= fl(x1, y1, bb + pi / 2 * o + (.8 if w > .6 else -.9), 6.6, 3.)
    s.V[mask] = 1
    for i in range(80): b = i * pi / 40; x, y = s.at(.788, b); d = fl(x, y, b + pi, 11 if i % 2 == 0 else 7, 4.2 if i % 2 == 0 else 2.6); s.V[d] = 1
    s.H += .30 * nd.gaussian_filter(s.V, K * .35)
    # bosses: a rosette of eight broad petals of beaten brass; the knob is turned and stands in it
    for i in range(4):
        x, y = s.at(.655, pi / 4 + i * pi / 2); r = np.hypot(s.x - x, s.y - y); b = np.arctan2(s.y - y, s.x - x); lob = np.abs(np.cos(b * 4)); Q = r < 17.5 + 6.2 * lob ** .7; s.lay(Q, 2.0, 1.1, .8, gold=1.)
        for c in range(8): s.leaf(x + 7 * math.cos(c * pi / 4), y - 7 * math.sin(c * pi / 4), c * pi / 4, 15.4, 9.6, 3.6, 2.0)
        for c in range(8): s.lay(s.disc(x + 19.2 * math.cos((c + .5) * pi / 4), y - 19.2 * math.sin((c + .5) * pi / 4), 1.7), 2.4, 1.7, 1.6, gold=1.)
    tusker(s); s.V = np.where(s.G > .2, 0, s.V); return finish(s, .45)


def tusker(s):
    """War elephant in step, in beaten and chased brass, laid on the hide with small rivets."""
    k, x, y = 1.68, C0 - 5, C0 + 62; H0 = s.H.copy(); s.H[:] = 0; P_ = lambda pts: [(x + (a - 50) * k, y - b * k) for a, b in pts]; po = lambda pts, sub=5: s.poly(P_(pts), sub); ln = lambda pts, w, t=0.: s.line(P_(pts), w * k, taper=t)
    L = lambda Q, h, r, z: s.lay(Q, h, r * k, z)
    # far legs, near legs in step
    L(po([(25, 36), (39, 36), (41, 20), (44, 4), (43, 1), (33, 1), (32, 6), (29, 18)]), 6, 5, .5); L(po([(60, 34), (73, 36), (72, 20), (68, 5), (67, 1), (57, 1), (58, 7), (60, 18)]), 6, 5, .5)
    L(po([(9, 44), (11, 59), (20, 68.5), (36, 72), (54, 71), (68, 70), (76, 58), (73, 38), (60, 28), (42, 25.5), (22, 29)]), 15, 21, 1.)
    B_ = po([(12, 46), (27, 49), (31, 33), (24, 19), (18, 5), (17, 1), (6, 1), (6, 6), (9, 17), (10, 32)]); L(B_, 13, 8, 4)
    F_ = po([(56, 44), (73, 46), (75, 29), (79, 16), (82, 5), (81, 1), (70, 1), (69, 6), (65, 17), (58, 30)]); L(F_, 13, 8, 4)
    for Q, leg in ((B_, [(9 + i * 1.6, 29 - i * 3.4) for i in range(6)]), (F_, [(60 + i * 1.7, 27 - i * 3.6) for i in range(6)])):
        for a, b in leg: s.cut(ln([(a - 4, b + .6), (a + 5, b - .9), (a + 15, b + .8)], .55) & Q, 1.3, .7)
    for a, w in ((6.2, 3), (9.7, 3), (13.2, 3), (70.6, 3), (74.2, 3), (77.6, 3), (34, 2.8), (37.3, 2.8), (58, 2.8), (61.4, 2.8)): s.lay(s.disc(*P_([(a + 1.4, 1.9)])[0], 1.5 * k, 1.9 * k), 4, 2, 9 if a not in (34, 37.3, 58, 61.4) else 3)
    for a0, a1, b in ((6.4, 18.6, 7.4), (68.4, 82.6, 7.6)): [L(ln([(a0, b + d), ((a0 + a1) / 2, b + d - 1.2), (a1, b + d)], 1.7), 4, .9, 12) for d in (0, 2.6)]      # anklets
    L(ln([(10.5, 58), (6, 49), (4.5, 38), (6, 27)], 2.8, .4), 4, 1.4, 3); [L(ln([(6, 28), (5 + d, 21)], 1.1, .5), 3, .6, 3) for d in (-1.5, 1, 3)]
    # head, trunk rolled inward, ear, tusk
    q = [(90, 55), (97.5, 46), (99, 34), (96, 22), (89, 14.5), (82.5, 17), (83, 23.5), (87, 24)]; T_ = ln(q, 12.5, .66); L(T_, 12, 6, 5); c = spline(q, 10)
    for i in range(3, 62, 3):
        a, d = np.array(P_([tuple(c[i])])[0]), np.array(P_([tuple(c[min(i + 1, len(c) - 1)])])[0]); d = (d - a) / (np.hypot(*(d - a)) + 1e-6); n_ = np.array([-d[1], d[0]]) * 9.5 * k * (1 - .6 * i / 70); s.cut(s.line([tuple(a - n_), tuple(a + d * 1.6), tuple(a + n_)], .8) & T_, 1.2, .6)
    L(po([(68, 60), (71, 74), (79, 82), (88, 78), (94.5, 66), (95, 54), (89, 45), (78, 44)]), 17, 14, 5); L(po([(74, 77), (79, 83.5), (85, 82), (88, 77), (82, 73)]), 9, 7, 15)
    s.lay(s.disc(*P_([(87.6, 61.5)])[0], 2.2 * k, 1.6 * k), 2.2, 2, 18); s.cut(s.disc(*P_([(87.8, 61.5)])[0], 1.0 * k), 2.4, .9); [s.cut(ln([(84, 61 + d), (87.4, 64.4 + d), (91, 62 + d)], .45), .9, .5) for d in (0, 1.6)]
    for d, z in ((1.6, 14), (0, 19)): L(ln([(87.5 + d, 49 + d), (94 + d, 42.5 + d), (101.5 + d, 42), (107 + d, 46.5)], 4., .72), 6, 2, z)
    [L(ln([(a, b + 2.6), (a + 1.6, b - 2.2)], 1.3), 3, .7, 23) for a, b in ((92.4, 44.5), (97, 42.2))]
    E_ = po([(60, 71), (70, 76), (79, 69), (80, 57), (76, 44), (70, 37), (66, 41), (62, 53)]); L(E_, 8, 5, 16); s.cut(po([(63.5, 68), (70, 72), (76, 66), (76.6, 57), (73, 47), (69.6, 43), (66, 53)]), 2.6, 5 * k); [s.cut(ln([(75, 68 - i * 2), (69.5 - i * .3, 60 - i * 3.6), (65.5 + i * .6, 56 - i * 3.6)], .6) & E_, 1.2, .6) for i in range(4)]
    # head plate and neck bells
    Q = po([(79, 80), (86, 80.5), (93, 69), (90.5, 63.5), (85.5, 68), (80, 74)]); L(Q, 3, 1.2, 19.5); [s.lay(s.disc(*P_([p])[0], 1.0 * k), 2, 1, 22.5) for p in ((82.5, 77.6), (85.6, 75), (88.4, 71.4), (90.4, 67.4))]
    # quilted cloth of war with a hanging border, girths, the low seat
    C_ = po([(26, 72.5), (42, 75), (60, 73.5), (63, 62), (61.5, 44), (58, 34.5), (44, 32.5), (30, 34), (25, 48), (24, 62)], 4); L(C_, 4, 2, 13.5); b = s.box(C_)
    u, v = (s.x - x) / k + 50, (y - s.y) / k; inner = nd.binary_erosion(C_, iterations=int(5.2 * k * K)); edge_ = C_ & ~inner; quilt = np.abs(np.sin((u + v) * .72)) * np.abs(np.sin((u - v) * .72)); s.H = np.where(inner, s.H - 1.0 + 1.5 * quilt ** .5, s.H); s.cut(nd.binary_dilation(inner, iterations=K) & ~inner, 1.2, .5)
    d_ = np.hypot(((u + v * .25) % 4.4) - 2.2, 0); s.H = np.where(edge_, s.H + .7 * np.clip(1 - np.abs(((u * .9 + v) % 4.) - 2.) / 1.4, 0, 1), s.H)
    [L(ln([(a, b), (a + .2, b - 3.6)], 1.7), 3.5, .8, 12.5) for a, b in [(28 + i * 3.1, 33.4 - 1.2 * math.sin(i / 9.5 * 3.14)) for i in range(10)]]
    L(ln([(60.6, 50), (68, 47), (73, 47.5)], 2.2), 3.5, 1, 15); L(ln([(25, 55), (18, 60), (11.5, 56)], 2.2), 3.5, 1, 14); [s.lay(s.disc(*P_([p])[0], 1.9 * k, 2.3 * k), 4.5, 2.4, 16) for p in ((64, 46.2), (68, 44.6), (72, 45))]
    L(po([(30, 73), (31, 84.5), (34, 86), (35.5, 79.5), (50.5, 79.5), (52, 86), (55, 84.5), (56, 73)], 0), 8, 2.4, 8); [L(ln([(a, 74), (a, 79)], 1.1), 3, .6, 13.5) for a in np.arange(33, 54.5, 3.4)]; L(ln([(29.5, 73.4), (43, 74.6), (56.5, 73.4)], 2.4), 5, 1.2, 13)
    # the ground, a bar with small tufts
    L(ln([(8, -1.0), (48, -.2), (91, -1.0)], 3.), 5, 1.7, 2); [s.leaf(*P_([(a, 0)])[0], math.pi / 2 + d, 8, 3.4, 3, 3) for a, d in ((22, .4), (25, -.3), (48, .5), (51, 0), (54, -.5), (87, .3))]
    fig = s.H > .3; h = s.H; [h.__isub__(0)]; s.H = np.where(fig, h * .92 + 1.4, H0); s.G[fig] = 1.


def finish(s, soft):
    """Wear: edges rounded by the hand, dirt kept in the hollows. Returns heights, gold, paint, hollows."""
    s.H = nd.gaussian_filter(s.H, soft * K * .55); lowp = nd.gaussian_filter(s.H, 2.6 * K); wide = nd.gaussian_filter(s.H, 7 * K); hollow = np.clip((lowp - s.H) / 1.5, 0, 1) * .8 + np.clip((wide - s.H) / 6, 0, 1) * .5; high = np.clip((s.H - lowp - .15) / 1.6, 0, 1)
    s.G = nd.gaussian_filter(s.G, K * .22); V = nd.gaussian_filter(getattr(s, 'V', np.zeros(s.H.shape)), K * .2); return dict(H=s.H.astype('f4'), G=s.G.astype('f4'), V=V.astype('f4'), D=np.clip(hollow, 0, 1).astype('f4'), W=high.astype('f4'))


def carved(name, fn):
    d = os.environ.get('KEEP', os.path.join(OUT, 'keep')); os.makedirs(d, exist_ok=True); f = os.path.join(d, 'dhal_%s_%d.npz' % (name, K))
    if not os.path.exists(f): np.savez(f + '.%d.npz' % os.getpid(), **fn()); os.replace(f + '.%d.npz' % os.getpid(), f)
    return np.load(f)


# ------------------------------------------------------------------ stuffs
def attrs(n, name): a = n.N.new('ShaderNodeAttribute'); a.attribute_name = name; return n.xyz(a.outputs['Color'])


def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = P.Nodes(m.node_tree); return m, n, next(q for q in n.N if q.type == 'BSDF_PRINCIPLED')


def bumped(n, b, h, d, k=1.): q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = d; q.inputs['Strength'].default_value = k; n.put(q.inputs['Height'], h); n.L.new(q.outputs[0], b.inputs['Normal'])


def gold_of(n, p, hollow, high, pale='#f6cb6a', deep='#8a5418'):
    f = n.noise(p, 14., 5, .6); c = n.mix(n.step(.35, .7, f), '#e4b04e', '#cf963c'); c = n.mix(n.math('MULTIPLY', high, .75), c, pale); return n.mix(n.math('MULTIPLY', hollow, .85, clamp=True), c, '#2b1508')


def steel_stuff():
    import desk
    m, n, b = nodes('blued'); p = n.node('TexCoord', 3); g, v, d = attrs(n, 'mask'); w = n.node('Attribute', 2, dict(attribute_name='wear')); f, t = n.noise(p, 7., 6, .62, .5), n.noise(p, 85., 4); M_ = n.math; sc = desk.scratches(n, p, 90., 1., .02); sc2 = desk.scratches(n, p, 260., 2.4, .03)
    s_ = n.mix(n.step(.34, .68, f), '#3d4b5b', '#6b7a8a'); s_ = n.mix(M_('MULTIPLY', n.step(.60, .78, n.noise(p, 19., 6, .7)), .55), s_, '#6e5c4e'); s_ = n.mix(M_('MULTIPLY', M_('MAXIMUM', sc, M_('MULTIPLY', sc2, .6)), .35), s_, '#c4c9ce'); s_ = n.mix(M_('MULTIPLY', w, .5), s_, '#aeb3b8'); s_ = n.mix(M_('MULTIPLY', d, .9), s_, '#0b0a0a')
    worn = n.step(.66, .76, M_('ADD', n.noise(p, 26., 6, .7), M_('MULTIPLY', w, .10))); g2 = M_('MULTIPLY', g, M_('SUBTRACT', 1., M_('MULTIPLY', worn, .75)))      # here and there the gold is rubbed through
    n.put(b.inputs['Base Color'], n.mix(g2, s_, gold_of(n, p, d, w))); b.inputs['Metallic'].default_value = 1.; r = M_('ADD', .31, M_('ADD', M_('MULTIPLY', f, .16), M_('ADD', M_('MULTIPLY', t, .08), M_('MULTIPLY', d, .30)))); n.put(b.inputs['Roughness'], M_('ADD', r, M_('MULTIPLY', g2, -.03)))
    bumped(n, b, M_('SUBTRACT', M_('ADD', M_('MULTIPLY', t, .35), M_('MULTIPLY', n.noise(p, 300., 3), .25)), M_('MULTIPLY', M_('MAXIMUM', sc, sc2), .5)), .00022, .55); return m


def hide_stuff():
    m, n, b = nodes('lacquered'); p = n.node('TexCoord', 3); g, v, d = attrs(n, 'mask'); w = n.node('Attribute', 2, dict(attribute_name='wear')); M_ = n.math; f, t = n.noise(p, 5.5, 6, .62, .8), n.noise(p, 120., 4); grain = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.vec('ADD', p, n.vec('SCALE', n.node('TexNoise', 1, None, Vector=p, Scale=60.), k=.006)), Scale=230.)
    ck = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=n.vec('ADD', p, n.vec('SCALE', n.node('TexNoise', 1, None, Vector=p, Scale=22., Detail=6.), k=.05)), Scale=30.); crack = M_('MULTIPLY', n.step(.030, .006, ck), n.step(.50, .64, n.noise(p, 9., 4)))      # fine cracks of old lacquer, only in places
    c = n.mix(n.step(.32, .72, f), '#140a07', '#3b1a0d'); c = n.mix(M_('MULTIPLY', n.step(.60, .75, n.noise(p, 16., 5, .7)), .5), c, '#5c2c14'); c = n.mix(M_('MULTIPLY', crack, .7), c, '#070302'); rub = n.step(.55, .70, n.noise(p, 48., 5, .7)); v2 = M_('MULTIPLY', v, M_('SUBTRACT', 1., M_('MULTIPLY', M_('MAXIMUM', rub, crack), .7)))
    c = n.mix(v2, c, '#c58f36'); n.put(b.inputs['Base Color'], n.mix(g, c, gold_of(n, p, d, w, '#efc264'))); n.put(b.inputs['Metallic'], M_('MAXIMUM', g, M_('MULTIPLY', v2, .75))); soft = M_('ADD', .34, M_('ADD', M_('MULTIPLY', f, .15), M_('MULTIPLY', t, .10))); metal = M_('ADD', .24, M_('ADD', M_('MULTIPLY', n.noise(p, 11., 5), .16), M_('MULTIPLY', d, .3))); n.put(b.inputs['Roughness'], M_('ADD', M_('MULTIPLY', soft, M_('SUBTRACT', 1., g)), M_('MULTIPLY', metal, g)))
    n.put(b.inputs['Coat Weight'], M_('MULTIPLY', M_('SUBTRACT', 1., g), .55)); b.inputs['Coat Roughness'].default_value = .16
    bumped(n, b, M_('ADD', M_('MULTIPLY', M_('SUBTRACT', 1., g), M_('SUBTRACT', M_('MULTIPLY', n.step(0., .16, grain), .55), M_('MULTIPLY', crack, 1.6))), M_('MULTIPLY', t, .3)), .00042, .7); return m


def beaten(name, col='#c98f34', pale='#f0c263', rough=.24, dark='#2b1508'):
    """Turned or beaten brass for the parts that are not on the plate."""
    m, n, b = nodes(name); p = n.node('TexCoord', 3); M_ = n.math; e = n.node('NewGeometry', 'Pointiness'); f, t = n.noise(p, 30., 5, .6), n.noise(p, 240., 3); c = n.mix(n.step(.35, .7, f), col, '#a96f24'); c = n.mix(M_('MULTIPLY', n.step(.505, .56, e), .6), c, pale); c = n.mix(M_('MULTIPLY', n.step(.495, .45, e), .85), c, dark)
    n.put(b.inputs['Base Color'], c); b.inputs['Metallic'].default_value = 1.; n.put(b.inputs['Roughness'], M_('ADD', rough, M_('MULTIPLY', f, .18))); bumped(n, b, M_('ADD', f, M_('MULTIPLY', t, .3)), .0004, .5); return m


def threads(name, a, c, rough=.8, sheen=.4):
    m, n, b = nodes(name); p = n.node('TexCoord', 3); f, t = n.noise(p, 25., 5), n.noise(p, 500., 3); n.put(b.inputs['Base Color'], n.mix(n.math('ADD', n.math('MULTIPLY', f, .6), n.math('MULTIPLY', t, .4)), a, c)); b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; bumped(n, b, n.math('ADD', t, f), .0006, .6); return m


# ------------------------------------------------------------------ the pieces; x to the right, y away from the eye, z up; metres of a real shield
def plate(q, m, j, D):
    H, G, V, Dd, W_ = (q[k] for k in 'HGVDW'); n = H.shape[0]; c = (np.arange(n) / K - C0) * U; X_, Z_ = np.meshgrid(c, -c); Rr = np.hypot(X_, Z_); t = Rr / .26; keep = t <= 1.004; tt = np.clip(t, 0, 1.01); y0 = D * (1 - tt ** 2.15); dy = -D * 2.15 * tt ** 1.15 / .26; nl = np.sqrt(1 + dy * dy); ex, ez = X_ / np.maximum(Rr, 1e-6), Z_ / np.maximum(Rr, 1e-6); h = H * U
    o = P.surface(X_ - dy / nl * ex * h, -(y0 + h / nl), Z_ - dy / nl * ez * h, m, np.stack([G, V, Dd], -1), keep=keep); me = o.data; me.color_attributes['col'].name = 'mask'; a = me.color_attributes.new('wear', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.repeat(np.concatenate([W_.reshape(-1, 1)] * 3 + [np.ones((n * n, 1))], 1), 1, 0).astype('f4').ravel()); o.parent = j; return o


def on_dome(t, a, D): r = .26 * t; return Vector((r * math.cos(a), -D * (1 - t ** 2.15), r * math.sin(a))), Vector((D * 2.15 * t ** 1.15 / .26 * math.cos(a), -1, D * 2.15 * t ** 1.15 / .26 * math.sin(a))).normalized()


def turned(prof, m, j, at, up, seg=72): q = joint(j, at); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = up.to_track_quat('Z', 'Y'); loft(prof, m, q, seg=seg, sub=6); return q


def dhal(kind, j):
    D = .060 if kind == 0 else .066; g = random.Random(3 + kind); q = carved(('steel', 'hide')[kind], (steel, hide)[kind]); plate(q, (steel_stuff, hide_stuff)[kind](), j, D); br = beaten('boss%d' % kind, *(('#bd8a3a', '#ecc06a', .25) if kind == 0 else ('#c98f34', '#f5cb74', .20)))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; at, up = on_dome(.638 if kind == 0 else .655, a, D); at += up * .003
        if kind == 0: turned([(z * .9, a * .85, a * .85) for z, a in ((0, .0245), (.0015, .0255), (.003, .0245), (.0035, .0222), (.008, .0218), (.014, .0192), (.019, .0142), (.0222, .0080), (.0232, .0035), (.0236, .0002))], br, j, at, up); turned([(0, .0042, .0042), (.0012, .0042, .0042), (.0026, .0026, .0026), (.0031, .0002, .0002)], br, j, at + up * .0205, up, 24)
        else: turned([(0, .0125, .0125), (.002, .0132, .0132), (.004, .0120, .0120), (.0055, .0085, .0085), (.0085, .0078, .0078), (.0105, .0100, .0100), (.0135, .0112, .0112), (.0170, .0096, .0096), (.0195, .0060, .0060), (.0205, .0030, .0030), (.0225, .0028, .0028), (.0240, .0002, .0002)], br, j, at + up * .002, up)
    # small rivets in the edge
    for i in range(24): at, up = on_dome(.9785 if kind == 0 else .9745, i * math.pi / 12 + .06, D); turned([(0, .0030, .0030), (.0010, .0029, .0029), (.0020, .0017, .0017), (.0023, .0002, .0002)], br, j, at + up * .0060, up, 16)
    # the quilted red cushion of the back shows round the edge
    red = threads('cushion', '#40090d', '#74161b'); N, Q = 340, 18; A = np.linspace(0, 2 * math.pi, N + 1)[:-1]; puff = np.abs(np.sin(A * 17)) ** .6; ph = np.linspace(0, 2 * math.pi, Q + 1)[:-1]
    mesh([((.2625 + .0016 * puff[i] + (.0066 + .0020 * puff[i]) * math.cos(b)) * math.cos(A[i]), .008 + (.0066 + .0020 * puff[i]) * math.sin(b), (.2625 + .0016 * puff[i] + (.0066 + .0020 * puff[i]) * math.cos(b)) * math.sin(A[i])) for i in range(N) for b in ph], [(i * Q + a, i * Q + (a + 1) % Q, (i + 1) % N * Q + (a + 1) % Q, (i + 1) % N * Q + a) for i in range(N) for a in range(Q)], red, j)


def tulwar(j, side, hand):
    """One curved sword, 0.78 m, its hilt at the origin's end; along +x, the edge to -y, z towards the eye."""
    L = .67; m, n, b = nodes('watered'); p = n.node('TexCoord', 3); M_ = n.math; q = n.noise(n.vec('MULTIPLY', p, (1., 3.2, 1.)), 110., 8, .72, 1.6); w = n.step(.44, .58, q); f = n.noise(p, 9., 5); import desk; sc = desk.scratches(n, p, 200., 2.)
    c = n.mix(w, '#a3abb2', '#c6cbcf'); c = n.mix(M_('MULTIPLY', n.step(.62, .80, f), .18), c, '#6a5c50'); n.put(b.inputs['Base Color'], c); b.inputs['Metallic'].default_value = 1.; n.put(b.inputs['Roughness'], M_('ADD', .20, M_('ADD', M_('MULTIPLY', w, .06), M_('MULTIPLY', sc, .2)))); bumped(n, b, M_('MULTIPLY', sc, -1.), .0002, .5)
    N, v = 260, []; cur = lambda t: (.06 + t * L, .10 * t * t)
    for i in range(N + 1):      # section: edge, broad bevel, ridge, hollow ground, back with a thickness of its own
        t = i / N; x, y = cur(t); k = (1 - .22 * t) * (1 if t < .84 else math.sqrt(max(0., 1 - ((t - .84) / .16) ** 1.8))) + .012; h = (1 - .35 * t); wd = .0175 * k; sec = [(-wd, 0), (-wd * .30, .0030 * h), (-wd * .22, .0033 * h), (wd * .10, .0024 * h), (wd * .55, .0026 * h), (wd * .72, .0036 * h), (wd * .95, .0036 * h), (wd, .0024 * h), (wd, -.0024 * h), (wd * .72, -.0036 * h), (-wd * .22, -.0033 * h)]; s_ = math.atan(.24 * t / L); v += [(x - a * math.sin(s_), y + a * math.cos(s_), z) for a, z in sec]
    Q = 11; o = mesh(v, [(i * Q + a, i * Q + (a + 1) % Q, i * Q + Q + (a + 1) % Q, i * Q + Q + a) for i in range(N) for a in range(Q)] + [tuple(range(Q))], m, j, smooth=False); e = o.modifiers.new('b', 'BEVEL'); e.width = .0004; e.segments = 2; e.limit_method = 'ANGLE'
    gd = beaten('hilt', '#c08a34', '#f2c56a', .22); T_ = lambda prof, at, d, seg=48: turned(prof, gd, j, Vector(at), Vector(d), seg)
    core = threads('grip', '#3a0b0c', '#7a1a1c', .6, .2); loft([(-.052, .0115, .0100), (-.030, .0142, .0118), (-.008, .0165, .0132), (.012, .0158, .0126), (.034, .0118, .0104)], core, j, (0, 0, 0), (0, 90, 0), seg=32)      # belly of the grip, wound with cord and wire
    rr = lambda x: float(np.interp(x, (-.052, -.030, -.008, .012, .034), (.0108, .0130, .0149, .0142, .0111))); tube([(x, rr(x) * 1.04 * math.cos(a) * 1.10, rr(x) * 1.04 * math.sin(a) * .92) for a, x in zip(np.linspace(0, 2 * math.pi * 13, 420), np.linspace(-.050, .033, 420))], .00105, gd, j, seg=6)
    loft([(.030, .0118, .0104), (.034, .0140, .0125), (.038, .0118, .0104), (.044, .0125, .0105), (.052, .0160, .0100), (.060, .0165, .0092), (.066, .0120, .0072)], gd, j, (0, 0, 0), (0, 90, 0), seg=40)
    tube([(.053, -a, 0) for a in (.000, .008, .016, .023, .029, .033)], [.0072, .0070, .0060, .0056, .0060, .0066], gd, j, seg=16); ball(.0080, gd, j, (.053, -.036, 0), seg=24)      # the guard goes to one side only and runs on into the bow before the hand
    tube([(.052, .006, 0), (.057, .012, 0), (.066, .0155, 0), (.074, .0150, 0)], [.0066, .0058, .0044, .0022], gd, j, seg=16)      # on the back a small lip that lies along the blade: no bar across the grip
    lv = [(.058, -.0085), (.075, -.0080), (.088, -.0062), (.100, -.0030), (.106, 0), (.100, .0030), (.088, .0062), (.075, .0080), (.058, .0085)]
    for z in (-1, 1): mesh([(x, y + .0004, z * .0040) for x, y in lv] + [(x, y * .55 + .0004, z * .0078) for x, y in lv], [(i, i + 1, i + 10, i + 9) for i in range(8)] + [tuple(range(9, 18))], gd, j)      # tongues over the root of the blade
    T_([(0, .0110, .0110), (.004, .0128, .0128), (.007, .0110, .0110)], (-.050, 0, 0), (-1, 0, 0)); T_([(0, .010, .010), (.002, .0290, .0290), (.0042, .0312, .0312), (.0062, .0300, .0300), (.0070, .0255, .0255), (.0078, .0180, .0180), (.0125, .0135, .0135), (.0170, .0070, .0070), (.0195, .0045, .0045), (.0240, .0052, .0052), (.0275, .0030, .0030), (.0295, .0002, .0002)], (-.056, 0, 0), (-.96, 0, .28), 72)      # the disc
    for i in range(20): a = i * math.pi / 10; ball(.0016, gd, j, (-.0635 + .0272 * math.sin(.284) * math.sin(a) * 1.0, .0272 * math.cos(a), .0272 * math.sin(a) * .96 + .002), seg=10)
    tube([tuple(p) for p in spline([(.053, -.036, 0), (.036, -.050, 0), (.004, -.054, 0), (-.034, -.042, 0), (-.052, -.027, .002)], 8)], .0036, gd, j, seg=14)      # knuckle guard


def knot(at, side):
    """Red silk cord on the disc, with a tassel: hangs straight down, in the world."""
    g = random.Random(7 + side); red = threads('silk%d' % side, '#8e1216', '#c22a2a', .55, .6); gd = beaten('knot%d' % side); A = Vector(at); L = .070; tube([A + Vector((.004 * math.sin(i * .5), -.004, -L * i / 14)) for i in range(15)], .0020, red, seg=8); tube([A + Vector((-.004 * math.sin(i * .5), -.001, -L * i / 14)) for i in range(15)], .0020, red, seg=8); B = A + Vector((0, -.003, -L)); ball(.0068, red, None, B, seg=20); ball(.0040, gd, None, B + Vector((0, 0, -.0085)), (1.5, 1.5, .8), seg=20)
    for i in range(110): a, r = g.uniform(0, 6.28), .0052 * math.sqrt(g.random()); e = Vector((r * math.cos(a), r * math.sin(a), 0)); l = g.uniform(.030, .036); tube([B + e * .7 + Vector((0, 0, -.009)), B + e * 1.3 + Vector((0, 0, -.009 - l * .5)), B + e * 1.6 + Vector((g.uniform(-.001, .001), 0, -.009 - l))], .00062, red, seg=5)


def place(i):
    """Shield i with cushion, sabre, knot and strap, where it hangs in the menu."""
    px, row, _ = M.SHIELDS[i]; e = (-1, 1)[i]; k = M.RAD * M.M_ / .268; x, z = M.X(px, M.Y0 - .06), M.Z(row, M.Y0 - .06); j = joint(None, (x, M.Y0 - .050, z)); j.scale = (k,) * 3; j.rotation_euler = (R(-2.0), 0, R(0)); dhal(i, j)
    a = -e * R(36); B = Matrix.Rotation(a, 4, 'Y') @ Matrix(((0, e, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 0), (0, 0, 0, 1))); d = B.to_3x3() @ Vector((1, 0, 0)); c = k * .98; at = Vector((x, 0, z)) - d * .40 * c; at.y = M.Y0 - .034; q = joint(None, (0, 0, 0)); tulwar(q, e, e); q.rotation_mode = 'QUATERNION'; q.matrix_world = Matrix.Translation(at) @ B @ Matrix.Scale(c, 4); bpy.context.view_layer.update(); knot(q.matrix_world @ Vector((-.066, 0, .010)), e)
    # strap of red leather over a brass ring, to the chain of the beam
    gd = beaten('ring%d' % i); lt = threads('strap%d' % i, '#4a0f0d', '#7c2018', .55, .1); u = Vector((M.X(px + e * 56, M.Y0 - .046), M.Y0 - .040, 0)); u.z = z + math.sqrt(max(0, (M.RAD * M.M_) ** 2 - (u.x - x) ** 2)); w = .011; pr = [(-.030, .012), (0, .004), (.018, -.002), (.030, -.004), (.034, 0), (.030, .004), (.018, .006), (0, .010), (-.030, .018)]; mesh([u + Vector((s_ * w, b_, a_)) for a_, b_ in pr for s_ in (-1, 1)], [(2 * n, 2 * n + 1, 2 * n + 3, 2 * n + 2) for n in range(len(pr) - 1)], lt); tube([u + Vector((.0125 * math.cos(t), 0, .034 + .0125 * math.sin(t))) for t in np.linspace(0, 6.283, 33)[:-1]], .0024, gd, seg=10, closed=True)
    return e


def room():
    """What a polished thing sees here: the open window to the right with a low sun in dust, the dark hall to the left with a little cool sky, warm stone below."""
    s = bpy.context.scene; q = bpy.data.worlds.new('q'); s.world = q; q.use_nodes = True; n = P.Nodes(q.node_tree); g = next(g for g in n.N if g.type == 'BACKGROUND'); x, y, z = n.xyz(n.node('TexCoord', 0)); f = n.noise(n.node('TexCoord', 0), 2.2, 4, .6)
    c = n.mix(n.step(-.7, .7, x), '#1b222e', '#7d5f49'); c = n.mix(n.step(.1, -.8, z), c, '#3a2519'); n.put(g.inputs[0], n.mix(n.math('MULTIPLY', n.step(.4, .7, f), .4), c, '#17120f')); g.inputs[1].default_value = .55; c0 = Vector((M.X(258), M.Y0, M.Z(377)))
    for at, size, e, col in (((1.9, -1.7, 1.0), (1.5, 1.7), 95, '#ffd9b0'), ((-1.6, -1.5, .5), (.9, 1.6), 12, '#9fb6dc'), ((.6, -3.2, .9), (2.6, 1.3), 34, '#f0dcc6'), ((.2, -2.2, -1.1), (1.6, .5), 7, '#d99a66'), ((.45, -.6, 1.25), (.30, .30), 9, '#ffe3bd')):
        l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy, l.color = e, P.lin(col); o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = c0 + Vector(at); o.rotation_euler = (o.location - c0).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False


def main():
    k = float(os.environ.get('ZOOM', 4)); W, H = round(1920 * k), round(1080 * k); layer = WHAT != 'close'; s = P.grand(W, H, int(os.environ.get('SAMPLES', 64)), exposure=float(os.environ.get('EXPOSE', 0)), clear=layer); s.cycles.max_bounces = 6; s.cycles.glossy_bounces = 4; P.eye((0, 0, 1.75), P.HALF, P.RISE, W, H); room()
    a = set(bpy.data.objects); br = beaten('menu_brass'); M.cloth(br); [M.hung(px, row, e, br) for (px, row, _), e in zip(M.SHIELDS, (-1, 1))]; ground = [o for o in bpy.data.objects if o not in a]; only = int(WHAT[-1]) if WHAT[-1].isdigit() else None; mine = []
    for i in (0, 1):
        if only in (None, i): a = set(bpy.data.objects); place(i); mine += [o for o in bpy.data.objects if o not in a and o.type in ('MESH', 'CURVE')]
    if WHAT.startswith('shield'): [setattr(o, 'visible_camera', False) for o in ground]
    if WHAT.startswith('shadow'): [setattr(o, 'is_shadow_catcher', True) for o in ground if o.type == 'MESH']; [setattr(o, 'visible_camera', False) for o in mine]
    x0, y0, x1, y1 = CROP if only is None else (CROP[0], CROP[1], 262, CROP[3]) if only == 0 else (254, CROP[1], CROP[2], CROP[3]); r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / 1920, x1 / 1920, 1 - y1 / 1080, 1 - y0 / 1080; os.makedirs(OUT, exist_ok=True); P.snap(os.path.join(OUT, WHAT + '.png'))


main()
