"""Age 4, the Padshah Age (1200-1707): red sandstone and white marble, cusped arches, pierced stone lattice, deep bracketed eaves, roof kiosks, ribbed domes, water and gardens.
See kit.py for how to run. The names end in _a4. The first half of this file is the shared kit of the age (age4_war.py uses it too), the second half the civic buildings.

Models looked at: Fatehpur Sikri (Panch Mahal, Diwan-i-Khas, 1571-85), the palaces in the forts of Agra and Amber, Jag Mandir at Udaipur, the Lotus Mahal of Vijayanagara, the granary of
Gingee, merchants' havelis of Rajasthan. Domes and arches stand on palaces, houses, stores and garden pavilions only: no sacred sign, no writing, no tomb, no tower of prayer.

Everything is laid block by block in a T3.Stone (S = Stone() ... S.done()), so that ruin.py lets it fall block by block. Walls: 's' is the side, S (left face), E (right face), N, W.
P4(s, x, y) gives p(u, o, v): u along the wall, o out of it, v up. along(a, b) gives the same for any line on the plan."""
from kit import *
import bld_hall as H, bld_military as M, bld_animals as A, houses as D, age2 as T2, age3 as T3
from core import OUT, WHAT
from bld_hall import finial, PI2
from age3 import Stone, flat, stairs, shell, lamp

RED = ['#ae6a55', '#a35f4b', '#ba7862', '#975643', '#ab6551']          # red sandstone of Agra and Fatehpur Sikri
ROSE = ['#c79c86', '#bc907a', '#d2a993', '#b18470']                    # its paler, pinkish bed: paving, roofs of terraces
MARB = ['#e6dfd3', '#dad3c6', '#ede7dc', '#cec7bb', '#e1dacd']         # white marble
CREAM = ['#eccf9f', '#e4c593', '#f2d8ab']                              # warm lime plaster laid in fields
GREY = ['#a89f94', '#9a9187', '#b5aca0', '#8f867c']                    # paving of the street
TILE = ['#2f8a90', '#3c9c9b', '#27788a']                               # glazed tile: thin lines and small stars only
GILT = ['#e8ae34', '#d99c2a']
DARK, GOLD, TEAK = H.DARK, H.GOLD, T3.TEAK
PLASTER = lambda: mat('#f0d9b0', .95, noise=.07, scale=5)
CORE = lambda: mat('#5a3a2c', 1)
rnd = T3.rnd


# ------------------------------------------------------------------ frames of reference and plain shapes
def P4(s, x, y):
    return {'S': lambda u, o, v: (x + u, y - o, v), 'E': lambda u, o, v: (x + o, y + u, v), 'N': lambda u, o, v: (x - u, y + o, v), 'W': lambda u, o, v: (x - o, y - u, v)}[s]


def along(a, b):
    """Frame of the line a-b (going round a building anticlockwise): u = 0 in its middle, o points outward. Returns p and half the length."""
    a, b = Vector(a[:2]), Vector(b[:2]); L = (b - a).length; d = (b - a) / L; m = (a + b) / 2; return (lambda u, o, v: (m.x + d.x * u + d.y * o, m.y + d.y * u - d.x * o, v)), L / 2


def sides(cx, cy, X, Y, which='SE'):
    """(s, p, half length) for the chosen sides of a rectangle."""
    return [(s, P4(s, *{'S': (cx, cy - Y), 'E': (cx + X, cy), 'N': (cx, cy + Y), 'W': (cx - X, cy)}[s]), X if s in 'SN' else Y) for s in which]


def prism(S, p, o0, o1, poly, cols, k=1.):
    """A flat piece in the plane of the wall: poly is a list of (u, v), it reaches from o0 to o1 out of the wall."""
    i, n, c = len(S.v), len(poly), [q * k for q in S.col(cols)]; S.v += [p(u, o, v) for o in (o1, o0) for u, v in poly]; S.c += [c] * (2 * n)
    S.f += [tuple(range(i, i + n)), tuple(range(i + n, i + 2 * n))[::-1]] + [(i + j, i + n + j, i + n + (j + 1) % n, i + (j + 1) % n) for j in range(n)]


def fin(S, p, u, t, poly, cols, k=1.):
    """A piece standing out from the wall, t thick: poly is a list of (o, v)."""
    i, n, c = len(S.v), len(poly), [q * k for q in S.col(cols)]; S.v += [p(u + e * t / 2, o, v) for e in (-1, 1) for o, v in poly]; S.c += [c] * (2 * n)
    S.f += [tuple(range(i, i + n)), tuple(range(i + n, i + 2 * n))[::-1]] + [(i + j, i + n + j, i + n + (j + 1) % n, i + (j + 1) % n) for j in range(n)]


def bar(S, p, u0, u1, z0, z1, o0, o1, cols, k=1.): prism(S, p, o0, o1, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], cols, k)


# ------------------------------------------------------------------ cusped arches
def cusp(w, h, lobes=5, rise=None):
    """The cusped arch as a list of lobes, each a list of (u, v): from the left spring over the point to the right one. h is the height of the point, rise the part above the springs."""
    rise = rise or min(h * .55, w * .62); b = lambda t: (t * w / 2, h - rise + rise * (.84 * max(0, 1 - abs(t) ** 2.1) ** .58 + .16 * (1 - abs(t)))); K = [b(math.sin(math.pi / 2 * (-1 + 2 * k / lobes))) for k in range(lobes + 1)]; out = []
    for a, c in zip(K, K[1:]):
        L = math.hypot(c[0] - a[0], c[1] - a[1]); n = (-(c[1] - a[1]) / L, (c[0] - a[0]) / L); q = []
        mid = abs(a[0] + c[0]) < 1e-6
        for i in range(7):
            t = i / 6; g = L * (.30 * math.sin(math.pi * t) if not mid else .34 * math.sin(math.pi * t) ** .8 + .16 * max(0, 1 - abs(2 * t - 1) * 1.6)); q.append((max(-w / 2, min(w / 2, a[0] + (c[0] - a[0]) * t + n[0] * g)), a[1] + (c[1] - a[1]) * t + n[1] * g))
        out.append(q)
    return out


def spandrel(S, p, u, z, w, h, W, H_, o0, o1, cols=RED, edge=MARB, lobes=5, rise=None, r=.014, back=False):
    """The stones round a cusped opening w wide and h high, filling a field W wide up to H_: one stone to a lobe, and an edge of marble along the curve."""
    C = cusp(w, h, lobes, rise)
    for q in C: prism(S, p, o0, o1, [(u + a, z + b) for a, b in q] + [(u + q[-1][0], z + H_), (u + q[0][0], z + H_)], cols)
    zs = z + C[0][0][1]
    if W > w + .01:
        for e in (-1, 1): bar(S, p, *sorted((u + e * w / 2, u + e * W / 2)), zs, z + H_, o0, o1, cols)
    if edge:
        for q in C:
            for a, b in zip(q[::2], q[2::2]): S.rod(p(u + a[0], o1, z + a[1]), p(u + b[0], o1, z + b[1]), r, edge, 5); back and S.rod(p(u + a[0], o0, z + a[1]), p(u + b[0], o0, z + b[1]), r, edge, 5)


def jali(S, p, u, z, w, h, cols=MARB, cell=.095, frame=.03, o=.03, dark=True, r=.0125):
    """Pierced stone lattice, a net of diamonds with a knob on every crossing, in a flat frame; u, z: its middle; o: how far it stands out."""
    if dark: x0, y0, _ = p(u - w / 2, -.02, 0); x1, y1, _ = p(u + w / 2, o - .02, 0); box(abs(x1 - x0) or .02, abs(y1 - y0) or .02, h, ((x0 + x1) / 2, (y0 + y1) / 2, z), DARK()) if min(abs(x1 - x0), abs(y1 - y0)) < .2 else bar(S, p, u - w / 2, u + w / 2, z - h / 2, z + h / 2, -.02, o - .02, ['#1d120b'])
    if frame:
        for e in (-1, 1): bar(S, p, u + e * (w / 2 + frame / 2) - frame / 2, u + e * (w / 2 + frame / 2) + frame / 2, z - h / 2 - frame, z + h / 2 + frame, -.01, o + .015, cols); bar(S, p, u - w / 2, u + w / 2, z + e * (h / 2 + frame / 2) - frame / 2, z + e * (h / 2 + frame / 2) + frame / 2, -.01, o + .015, cols)
    n, m = max(1, round(w / cell)), max(1, round(h / cell)); a, b = w / n, h / m
    for d in (-1, 1):       # the two sets of slanting bars, each cut where it meets the frame
        for k in range(-m, n + 1):
            i0, i1 = max(0, -k), min(m, n - k)
            if i1 > i0: f = lambda i: ((-w / 2 + (k + i) * a) * d, -h / 2 + i * b); (u0, v0), (u1, v1) = f(i0), f(i1); S.rod(p(u + u0, o, z + v0), p(u + u1, o, z + v1), r, cols, 4)
    for i in range(1, n):
        for j in range(1, m): S.lathe(*p(u - w / 2 + i * a, o, z - h / 2 + j * b - .013), [(0, .016), (.026, .016)], cols, 4)


def arch(S, p, u, z, w, h, W=None, H_=None, d=.07, back='dark', cols=RED, edge=MARB, lobes=5, line=True, rise=None):
    """A cusped arch bay standing on a wall: opening w x h with its foot at z, in a field W x H_ of stones d thick, framed by a marble line. back: 'dark' an opening, 'jali' a lattice, 'blind' a white niche, None."""
    W, H_ = W or w + .16, H_ or h + .10; spandrel(S, p, u, z, w, h, W, H_, 0, d, cols, edge, lobes, rise); zs = cusp(w, h, lobes, rise)[0][0][1]
    if back == 'dark': bx = p(u, .004, z + h / 2); ax = p(u + 1, .004, 0); box(*((w, .02, h) if abs(ax[0] - bx[0]) > .5 else (.02, w, h)), bx, DARK())
    if back == 'blind': bar(S, p, u - w / 2, u + w / 2, z, z + h, -.01, .012, MARB, .93)
    if back == 'jali': jali(S, p, u, z + h / 2, w, h, MARB, frame=0, o=.024)
    for e in (-1, 1): bar(S, p, *sorted((u + e * w / 2, u + e * W / 2)), z, z + zs, 0, d, cols); edge and S.rod(p(u + e * w / 2, d, z), p(u + e * w / 2, d, z + zs), .014, edge, 5)
    if line:
        for e in (-1, 1): bar(S, p, *sorted((u + e * (W / 2 - .032), u + e * (W / 2 - .008))), z, z + H_ - .008, d, d + .008, MARB)
        bar(S, p, u - W / 2 + .032, u + W / 2 - .032, z + H_ - .032, z + H_ - .008, d, d + .008, MARB); [star(S, p, u + e * (w * .36), z + h - .02 + (H_ - h) * .1, .030, d) for e in (-1, 1)]


def star(S, p, u, z, r, o, cols=TILE, cols2=GILT):
    """Small eight-pointed inlay: a glazed star with a gilded eye."""
    prism(S, p, o - .01, o + .010, [((r if k % 2 == 0 else r * .62) * math.cos(PI2 * k / 16) + u, (r if k % 2 == 0 else r * .62) * math.sin(PI2 * k / 16) + z) for k in range(16)], cols)
    if r > .035: prism(S, p, o, o + .016, [(u + r * .34 * math.cos(PI2 * k / 6), z + r * .34 * math.sin(PI2 * k / 6)) for k in range(6)], cols2)


def panel(S, p, u, z, w, h, cols=MARB, t=.022, o=.0, mid=True, fill=None):
    """A field on a wall outlined in marble, u, z its middle, with a small star in it."""
    if fill: bar(S, p, u - w / 2, u + w / 2, z - h / 2, z + h / 2, o - .01, o + .006, fill)
    for e in (-1, 1): bar(S, p, u + e * w / 2 - t / 2, u + e * w / 2 + t / 2, z - h / 2, z + h / 2, o - .01, o + .012, cols); bar(S, p, u - w / 2, u + w / 2, z + e * h / 2 - t / 2, z + e * h / 2 + t / 2, o - .01, o + .012, cols)
    if mid: star(S, p, u, z, min(w, h) * .26, o + .006)


# ------------------------------------------------------------------ pillars and arcades
def post(S, x, y, z0, z1, r=.045, cols=RED, seg=12):
    """Slender pillar: square foot, a vase of leaves, a tapering shaft with a ring, a spreading cap."""
    h = z1 - z0; S.lathe(x, y, z0, [(0, r * 1.45), (.05, r * 1.45)], cols, 4); S.lathe(x, y, z0 + .05, [(0, r * .9), (.03, r * 1.35), (.07, r * 1.25), (.10, r * .8)], MARB if cols is not MARB else ROSE, seg)
    S.lathe(x, y, z0 + .15, [(0, r * 1.02), (h * .45 - .15, r * .92)], cols, seg, 1.04); S.lathe(x, y, z0 + h * .45, [(0, r * 1.15), (.025, r * 1.15)], cols, seg); S.lathe(x, y, z0 + h * .45 + .025, [(0, r * .92), (h * .55 - .14, r * .82)], cols, seg)
    S.lathe(x, y, z1 - .115, [(0, r * .85), (.03, r * 1.25), (.05, r * 1.0), (.075, r * 1.5)], cols, seg, 1.05); S.lathe(x, y, z1 - .04, [(0, r * 1.6), (.04, r * 1.6)], cols, 4)


def arcade(S, a, b, n, z0, z1, cols=RED, edge=MARB, r=.045, d=.09, lobes=5, ends=(True, True), fill=(), rail=0, spring=.60, post_cols=None):
    """An open row of n cusped arches from a to b (outside to the right when walking a to b) on slender pillars; the arch wall reaches up to z1.
    fill: numbers of the bays closed by a lattice; rail: height of a lattice parapet between the pillars; ends: whether a pillar stands at each end."""
    p, L = along(a, b); W = 2 * L / n; H_ = z1 - z0; w = W - 2 * r
    for k in range(n + 1):
        if (k == 0 and not ends[0]) or (k == n and not ends[1]): continue
        q = p(-L + k * W, 0, 0); post(S, q[0], q[1], z0, z0 + H_ * spring + .02, r, post_cols or cols); e0, e1 = (0 if k == 0 else -r), (0 if k == n else r); bar(S, p, -L + k * W + e0, -L + k * W + e1, z0 + H_ * spring + .02, z1, -d / 2, d / 2, cols)
        k % n and star(S, p, -L + k * W, z1 - .10, .030, d / 2)
    for k in range(n):
        u = -L + (k + .5) * W; h = H_ - .07; spandrel(S, p, u, z0, w, h, w, H_, -d / 2, d / 2, cols, edge, lobes, h - H_ * spring)
        if k in fill: jali(S, p, u, z0 + H_ * .46, w, H_ * .92, MARB, frame=0, o=0, dark=True)
        if rail: jali(S, p, u, z0 + rail / 2, w, rail - .03, MARB, .085, .0, d * .2, False); bar(S, p, u - w / 2, u + w / 2, z0 + rail - .035, z0 + rail, -.02, .05, MARB)


# ------------------------------------------------------------------ eaves, bands, plinths, battlements
def chhajja(S, cx, cy, X, Y, z, out=.20, drop=.09, cols=ROSE, br=.30, faces='SENW', bcols=RED, lip=MARB, bh=.26):
    """Deep eave of thin slabs sloping down and outward on curved brackets. X, Y: the wall below; z: where the slabs meet the wall. br: distance between brackets (0: none). Returns the top."""
    S.course(cx, cy, X, Y, [(out, z - drop), (out, z - drop + .022), (0, z + .045)], cols, .30, .03, faces); S.course(cx, cy, X, Y, [(out - .02, z - drop - .022), (out + .012, z - drop - .022), (out + .012, z - drop + .024), (out - .02, z - drop + .036)], lip, .36, .02, faces)
    if br:
        g = min(out * .84, out); poly = [(-.01, z - drop), (-.01, z - drop - bh), (.035, z - drop - bh), (.055, z - drop - bh * .72), (.050, z - drop - bh * .52), (g * .50, z - drop - bh * .34), (g * .62, z - drop - bh * .14), (g, z - drop - .02), (g, z - drop)]
        for s, p, L in sides(cx, cy, X, Y, [f for f in faces if f in 'SE']): n = max(1, round(2 * L / br)); [fin(S, p, -L + .03 + k * (2 * L - .06) / n, .042, poly, bcols, 1.04) for k in range(n + 1)]
    return z + .045


def inlay(S, cx, cy, X, Y, z, h=.09, o=.018, base=MARB, mark=RED, step=.17, faces='SE', tile=True):
    """Band of white marble round a building with diamonds of red stone let into it and a blue-green dot between them."""
    S.course(cx, cy, X, Y, [(o, z), (o, z + h)], base, .40, .10)
    for s, p, L in sides(cx, cy, X, Y, faces):
        n = max(1, round(2 * L / step))
        for k in range(n):
            u = -L + (k + .5) * 2 * L / n; a, b = L / n * .62, h * .34; prism(S, p, o - .01, o + .007, [(u - a, z + h / 2), (u, z + h / 2 - b), (u + a, z + h / 2), (u, z + h / 2 + b)], mark)
            if tile and k: q = u - L / n; prism(S, p, o - .01, o + .008, [(q + .017 * math.cos(PI2 * i / 6), z + h / 2 + .017 * math.sin(PI2 * i / 6)) for i in range(6)], TILE)
    return z + h


def mplinth(S, cx, cy, X, Y, z, h, cols=RED, niche=.36, top=ROSE, faces='SENW'):
    """Plinth: a spreading foot, red blocks with a row of small white niches (niche: their distance, 0 none), and a projecting edge of marble. X, Y: half sizes at the top; top: colours of its paving or None."""
    box(2 * X - .12, 2 * Y - .12, h - .02, (cx, cy, z + h / 2 - .01), CORE()); f = min(.06, h * .25); S.course(cx, cy, X, Y, [(.06, z), (.06, z + f * .7), (.03, z + f)], cols, .40, k=.92); n = max(1, round((h - f - .05) / .14)); c = (h - f - .05) / n
    for k in range(n): S.course(cx, cy, X, Y, [(0, z + f + k * c), (0, z + f + (k + 1) * c - .006)], cols, .33 + .03 * (k % 2))
    S.course(cx, cy, X, Y, [(.045, z + h - .05), (.060, z + h - .035), (.060, z + h - .01), (.045, z + h)], MARB, .42, .16)
    if niche and h > .33:
        for s, p, L in sides(cx, cy, X, Y):
            m = max(1, round(2 * L / niche)); hh = h - f - .10
            for k in range(m):
                u = -L + (k + .5) * 2 * L / m; w = min(.20, L / m * 1.1); C = [q for l in cusp(w, hh, 3) for q in l[::2]]; z1 = z + f + .02; prism(S, p, -.01, .006, [(u - w / 2, z1)] + [(u + a, z1 + b) for a, b in C] + [(u + w / 2, z1)], ROSE, .80)
                for a, b in zip([(-w / 2, 0)] + C, C + [(w / 2, 0)]): S.rod(p(u + a[0], .006, z1 + a[1]), p(u + b[0], .006, z1 + b[1]), .011, MARB, 4)
    if top: flat(S, cx - X, cx + X, cy - Y, cy + Y, z + h - .012, top, .28)


def merlons(S, a, b, z, cols=RED, w=.18, h=.22, t=.08, mark=MARB, foot=MARB):
    """Row of leaf-shaped merlons from a to b, each with a small white leaf let into it, on a line of marble."""
    p, L = along(a, b); n = max(1, round(2 * L / w)); W = 2 * L / n * .90; shape = [(-.5, 0), (.5, 0), (.5, .50), (.36, .72), (.15, .84), (0, 1.02), (-.15, .84), (-.36, .72), (-.5, .50)]
    if foot: m = max(1, round(2 * L / .4)); [bar(S, p, -L + 2 * L * k / m, -L + 2 * L * (k + 1) / m - .005, z, z + .035, -t * .75, t * .75, foot) for k in range(m)]; z += .035
    for k in range(n):
        u = -L + (k + .5) * 2 * L / n; prism(S, p, -t / 2, t / 2, [(u + e * W, z + v * h) for e, v in shape], cols)
        if mark: prism(S, p, t / 2 - .01, t / 2 + .008, [(u + e * W * .46, z + h * (.22 + .52 * v)) for e, v in shape], mark)


def parapet(S, cx, cy, X, Y, z, faces='SE', **k):
    """Merlons round the edge of a flat roof."""
    c = {'S': ((-X, -Y), (X, -Y)), 'E': ((X, -Y), (X, Y)), 'N': ((X, Y), (-X, Y)), 'W': ((-X, Y), (-X, -Y))}
    for s in faces: (x0, y0), (x1, y1) = c[s]; merlons(S, (cx + x0, cy + y0), (cx + x1, cy + y1), z, **k)


# ------------------------------------------------------------------ roofs
def dome(S, x, y, z, r, h=None, cols=MARB, ribs=16, neck=.10, crown=GILT, gold=True, line=TILE, rows=None, petals=True):
    """Ribbed dome that swells a little over its neck, a lotus turned down over the top and a plain gilded finial. r: radius of the neck; h: height without the finial; neck: height of the drum."""
    h = h or r * 1.22; n = ribs; S.lathe(x, y, z, [(0, r * 1.0), (neck, r * 1.0)], cols, max(16, n), .94); line and S.lathe(x, y, z + neck * .45, [(0, r * 1.025), (neck * .3, r * 1.025)], line, max(16, n)); z += neck
    P = [(0, 1.0), (.05, 1.045), (.16, 1.065), (.30, 1.04), (.46, .95), (.62, .79), (.76, .59), (.88, .36), (.96, .16), (1, .04)]; big = r > .30; core = [(z + h * v, r * q * .90, r * q * .90) for v, q in P]; loft(core, mat('#8d8478', 1), None, (x, y, 0), seg=20, sub=2) if big else None
    c0 = [S.col(cols) for _ in range(n)]; cut = rows or (3 if big else 1); step = (len(P) - 1) / cut
    for i in range(n):
        a0, a1 = PI2 * i / n, PI2 * (i + 1) / n; am = (a0 + a1) / 2
        for q in range(cut):
            lo, hi = round(q * step), round((q + 1) * step); j0 = len(S.v); m = hi - lo + 1; g = rnd.uniform(.95, 1.04)
            for v, k in P[lo:hi + 1]:
                for a, f in ((a0 + .012, .985), (a0 + .28 * (a1 - a0), 1.045), (a0 + .72 * (a1 - a0), 1.045), (a1 - .012, .985), (am, .86)): S.v.append((x + r * k * f * math.cos(a), y + r * k * f * math.sin(a), z + h * v)); S.c.append([t * g for t in c0[i]])
            for t in range(m - 1): S.f += [(j0 + 5 * t + s, j0 + 5 * t + (s + 1) % 5, j0 + 5 * t + 5 + (s + 1) % 5, j0 + 5 * t + 5 + s) for s in range(5)]
            S.f += [tuple(range(j0, j0 + 5))[::-1], tuple(range(j0 + 5 * (m - 1), j0 + 5 * m))]
    if petals:       # the leaves lying over the crown
        m = 8 if r < .3 else 12
        for k in range(m):
            a = PI2 * k / m; f = lambda q, e: (x + r * q * math.cos(a + e), y + r * q * math.sin(a + e)); w = math.pi / m * .8
            i = len(S.v); c = S.col(crown or cols); S.v += [(*f(.10, 0), z + h * 1.0), (*f(.40, -w), z + h * .915), (*f(.62, 0), z + h * .800), (*f(.40, w), z + h * .915), (*f(.08, 0), z + h * .93), (*f(.36, 0), z + h * .84)]; S.c += [c] * 6; S.f += [(i, i + 1, i + 2, i + 3), (i + 4, i + 5, i + 1, i), (i + 4, i, i + 3, i + 5), (i + 5, i + 2, i + 1), (i + 5, i + 3, i + 2)]
    S.lathe(x, y, z + h * .97, [(0, r * .16), (h * .05, r * .20), (h * .08, r * .10)], MARB if cols is not MARB else ROSE, 10)
    if gold: finial(x, y, z + h * 1.03, max(.04, min(.13, r * .26)))
    return z + h


def eaves8(S, x, y, z, r, out, n, cols=ROSE, lip=MARB, a0=None):
    """Sloping eave of a kiosk with n sides, a stone to a side."""
    a0 = math.pi / n if a0 is None else a0; f = 1 / math.cos(math.pi / n)
    for k in range(n):
        A0, A1 = a0 + PI2 * k / n, a0 + PI2 * (k + 1) / n; c = lambda a, q, v: (x + q * f * math.cos(a), y + q * f * math.sin(a), z + v)
        for prof, col in (([(0, .035), (out, -.06), (out, -.085), (0, -.01)], cols), ([(out - .012, -.050), (out + .010, -.058), (out + .010, -.095), (out - .012, -.090)], lip)):
            i, q = len(S.v), S.col(col); S.v += [c(a, r + o, v) for a in (A0 + .004, A1 - .004) for o, v in prof]; S.c += [q] * 8; S.f += [(i, i + 1, i + 2, i + 3), (i + 7, i + 6, i + 5, i + 4)] + [(i + j, i + 4 + j, i + 4 + (j + 1) % 4, i + (j + 1) % 4) for j in range(4)]


def chhatri(S, x, y, z, r=.20, h=.46, dh=None, cols=RED, top=MARB, n=4, base=True, gold=True, pr=.030, ribs=None, rail=0, turn=None):
    """Roof kiosk: n slender pillars (4, 6 or 8) carrying small cusped arches, a sloping eave and a ribbed dome. r: half width between the pillars, h: height of the pillars, dh: height of the dome. Returns the top."""
    f = 1 / math.cos(math.pi / n); a0 = turn if turn is not None else (math.pi / 4 if n == 4 else math.pi / n); P = [(x + r * f * math.cos(a0 + PI2 * k / n), y + r * f * math.sin(a0 + PI2 * k / n)) for k in range(n)]; R_ = r * f
    if base: S.lathe(x, y, z, [(0, (r + .055) * (1 if n == 4 else f)), (.03, (r + .055) * (1 if n == 4 else f))], MARB, n if n == 4 else 4 * n); z += .03
    for px, py in P: S.lathe(px, py, z, [(0, pr * 1.6), (.045, pr * 1.6), (.055, pr * 1.0), (h * .62, pr * .85), (h * .66, pr * 1.5), (h * .70, pr * 1.5)], cols, 8)
    for k in range(n):
        p, L = along(P[k], P[(k + 1) % n]); spandrel(S, p, 0, z, 2 * L, h * .93, 2 * L, h, -pr * .9, pr * .9, cols, MARB if cols is not MARB else ROSE, 3 if L < .16 else 5, h * .30, .010)
        if rail: jali(S, p, 0, z + rail / 2, 2 * L - pr, rail, MARB, .075, 0, 0, False); bar(S, p, -L, L, z + rail, z + rail + .025, -.02, .03, MARB)
    z += h; out = min(.13, r * .62); eaves8(S, x, y, z + .03, r, out, n, ROSE, MARB, a0); S.lathe(x, y, z, [(0, r * (1 if n == 4 else f)), (.07, r * (1 if n == 4 else f) * .98)], cols, n if n == 4 else 4 * n, .95); z += .06
    return dome(S, x, y, z, r * .92, dh or r * 1.16, top, ribs or (12 if r < .3 else 16), min(.07, r * .3), gold=gold)


def bangla(S, cx, cy, z, L, W, T, axis='x', cols=MARB, bow=.22, pots=3, ps=.05, gable=RED, seg=.20, ribs=None, lip=None):
    """Curved roof of two slopes whose ridge and eaves droop to the ends like a bent bamboo roof. L, W: half length and half width at the eaves; T: height; bow: how far the ends hang, as part of T."""
    at = (lambda a, b, v: (cx + a, cy + b, z + v)) if axis == 'x' else (lambda a, b, v: (cx + b, cy + a, z + v)); f = lambda a, b, l=0.: at(a * L, b * W, T * (1 - abs(b) ** 1.75) * (1 - .10 * a * a) - bow * T * a * a + bow * T * .6 + l)
    n, m = max(4, round(2 * L / seg)), 5
    for i in range(n):
        for s in (-1, 1):
            for j in range(m):
                a0, a1, b0, b1 = -1 + 2 * i / n + .004, -1 + 2 * (i + 1) / n - .004, s * (1 - j / m), s * (1 - (j + 1) / m); k, c = len(S.v), S.col(cols); S.v += [f(a, b, l) for l in (.0, -.045) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; S.c += [c] * 8
                S.f += [(k, k + 1, k + 2, k + 3), (k + 7, k + 6, k + 5, k + 4), (k, k + 4, k + 5, k + 1), (k + 1, k + 5, k + 6, k + 2), (k + 2, k + 6, k + 7, k + 3), (k + 3, k + 7, k + 4, k)]
    for i in range(n):
        a0, a1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; S.rod(f(a0, 0, .012), f(a1, 0, .012), .026, ribs or cols, 6, 1.02); [S.rod(f(a0, s, -.02), f(a1, s, -.02), .026, lip or (GILT if cols is MARB else MARB), 6) for s in (-1, 1)]
    for a in [-1, 1] + [-1 + 2 * i / n for i in range(2, n - 1, 2)]:
        B = [-1 + k / 5 for k in range(11)]; [S.rod(f(a, b, .004), f(a, c, .004), .026 if abs(a) == 1 else .015, ribs or cols, 5, 1.0 if abs(a) == 1 else .90) for b, c in zip(B, B[1:])]
    B = [-.92 + 1.84 * k / 12 for k in range(13)]
    for e in (-1, 1):       # the end walls under the curve
        for b, c in zip(B, B[1:]): i, q = len(S.v), S.col(gable); lo = at(e * L * .88, 0, -.02)[2]; S.v += [(*f(e * g, k)[:2], v) for g in (.86, .82) for k, v in ((b, lo), (c, lo), (c, f(e * .9, c, -.05)[2]), (b, f(e * .9, b, -.05)[2]))]; S.c += [q] * 8; S.f += [(i, i + 1, i + 2, i + 3), (i + 7, i + 6, i + 5, i + 4), (i + 2, i + 6, i + 7, i + 3), (i, i + 4, i + 5, i + 1), (i + 1, i + 5, i + 6, i + 2), (i, i + 3, i + 7, i + 4)]
    for k in range(pots): a = 0 if pots == 1 else -.8 + 1.6 * k / (pots - 1); finial(*f(a, 0, .02), ps)
    return z + T * (1 + bow * .6)


# ------------------------------------------------------------------ balcony, awning, garden
def jharokha(S, s, x, y, z, w=.52, h=.62, o=.22, roof='bangla', cols=MARB, bays=1, rail=.20, bcols=RED, cloth=False, rh=None):
    """Balcony on brackets before a wall: x, y the wall, z its floor, w its width, h the height of its pillars, o how far it stands out. Lattice parapet, cusped arches, sloping eave, and a roof: 'bangla', 'dome' or 'flat'."""
    p = P4(s, x, y); L = w / 2; ex = (lambda a, b, c: (a, b, c)) if s in 'SN' else (lambda a, b, c: (b, a, c)); g = max(2, round(w / .20))
    for k in range(g + 1): fin(S, p, -L + .03 + k * (w - .06) / g, .05, [(-.01, z - .05), (-.01, z - .34), (.03, z - .34), (.06, z - .25), (.05, z - .20), (o * .55, z - .14), (o * .65, z - .09), (o * .95, z - .05)], bcols)
    bar(S, p, -L - .03, L + .03, z - .05, z, -.01, o + .04, MARB); b0 = p(0, -.002, z + h / 2); box(*ex(w - .06, .02, h), b0, DARK())
    if cloth: q = p(0, .05, z + h * .92); H.cloth(*q, w * .42, h * .66, 'x' if s in 'SN' else 'y', tail=.08)
    A_, B_, C_, D_ = p(-L + .02, 0, 0), p(-L + .02, o, 0), p(L - .02, o, 0), p(L - .02, 0, 0)
    arcade(S, B_, C_, bays, z, z + h, cols, RED if cols is MARB else MARB, .024, .045, 5, rail=rail, spring=.60)
    for a, b in ((A_, B_), (C_, D_)): q, l = along(a, b); spandrel(S, q, 0, z, 2 * l, h - .05, 2 * l, h, -.02, .02, cols, None, 3, h * .28); jali(S, q, 0, z + rail / 2, 2 * l - .02, rail - .02, MARB, .08, 0, .01, False); bar(S, q, -l, l, z + rail - .03, z + rail, -.02, .035, MARB)
    m = p(0, o / 2, 0); X, Y = (L, o / 2 + .02) if s in 'SN' else (o / 2 + .02, L); zz = chhajja(S, m[0], m[1], X, Y, z + h + .06, .11, .06, ROSE, 0); S.add(m[0], m[1], zz - .05, 2 * X, 2 * Y, .08, cols)
    if roof == 'bangla': bangla(S, m[0], m[1], zz - .03, L + .06, o / 2 + .08, rh or min(.24, w * .42), 'x' if s in 'SN' else 'y', MARB, .30, 3 if w > .5 else 1, .036, cols, .13)
    if roof == 'dome': dome(S, m[0], m[1], zz - .02, min(L, o / 2 + .06) * .86, rh, MARB, 12, .05)
    return zz


def awning(S, x, y, z, s='S', w=.8, out=.42, drop=.20, foot=.04, stripes=True, poles=True, n=8, front=None):
    """Cloth awning in the owner's colour stretched from the wall (middle x, y, height z) to two poles, with a scalloped edge. front: cream or another colour for every second strip."""
    p = P4(s, x, y); f = lambda i, t: p(-w / 2 + w * i, .02 + out * t, z - drop * t - .035 * math.sin(math.pi * t)); m = 6
    for k in range(n):
        c = mat(TEAM if k % 2 == 0 or not stripes else front or '#f3e6c4', .8); V = [f((k + a) / n, j / m) for a in (0, 1) for j in range(m + 1)]; mesh(V, [(j, j + 1, m + 2 + j, m + 1 + j) for j in range(m)], c); q = [(k + t / 6) / n for t in range(7)]; dp = [.045 + .040 * math.sin(math.pi * t / 6) for t in range(7)]
        mesh([p(-w / 2 + w * a, .02 + out + .002, z - drop - e * d) for e in (0, 1) for a, d in zip(q, dp)], [(t, t + 1, t + 8, t + 7) for t in range(6)], c)
    if poles:
        for e in (-1, 1): a = p(e * (w / 2 - .02), out, 0); S.rod((a[0], a[1], foot), (a[0], a[1], z - drop + .03), .020, ['#7a4a2c'], 7); ball(.030, GOLD(), None, (a[0], a[1], z - drop + .06), seg=8)


def hanging(x, y, z, w, h, s='S', tail=.12): H.cloth(x, y, z, w, h, 'x' if s in 'SN' else 'y', tail=tail, wave=.012)


LEAF = ['#4f7a2e', '#5f8c38', '#426a28', '#6d9942']
BLOOM = ['#e8433a', '#f2c230', '#f4efe2', '#d8608f', '#ef8a2c']


def cypress(S, x, y, z=.05, h=.9, r=.11):
    """Slim dark tree of the gardens, clipped to a flame."""
    S.rod((x, y, z), (x, y, z + .12), .022, ['#6d4a2c'], 6); n = max(6, round(h / .055))
    for k in range(n):
        t = k / (n - 1); q = r * (math.sin(math.pi * min(1, .16 + t * .86)) ** .8) * (1 - .25 * t) + .012
        for j in range(6): a = k * .9 + PI2 * j / 6; S.ball(x + q * .55 * math.cos(a), y + q * .55 * math.sin(a), z + .12 + (h - .12) * t, q * .58, q * .58, .055, ['#2f5a34', '#3a6a3a', '#28502f', '#46783f'], rnd.uniform(.85, 1.15), 6)


def garden(S, x0, x1, y0, y1, z=.04, tree=0, kerb=MARB, flowers=1., high=.07):
    """Flower bed in a stone kerb: clipped green with rows of flowers. tree: height of a cypress in the middle, 0 none."""
    cx, cy, X, Y = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; S.course(cx, cy, X, Y, [(0, z), (0, z + high), (-.012, z + high + .012)], kerb, .30, .05); box(2 * X - .08, 2 * Y - .08, high, (cx, cy, z + high / 2), mat('#4c6a2a', 1, noise=.3, scale=14))
    n = round(4 * X * Y * 150)
    for k in range(n): S.ball(rnd.uniform(x0 + .07, x1 - .07), rnd.uniform(y0 + .07, y1 - .07), z + high + rnd.uniform(0, .02), .034, .034, .026, LEAF, 1, 6)
    for k in range(round(n * .42 * flowers)): c = BLOOM[int(rnd.random() * 5)]; S.ball(rnd.uniform(x0 + .08, x1 - .08), rnd.uniform(y0 + .08, y1 - .08), z + high + .030, .019, .019, .017, [c], 1, 6)
    if tree: cypress(S, cx, cy, z + high * .6, tree)


def basin(S, x, y, X, Y, z=.04, h=.13, jet=.34, kerb=MARB, seg=0):
    """Water basin with a marble kerb; X, Y half sizes (seg: number of sides for a round one of radius X); jet: height of a fountain in the middle, 0 none."""
    W = mat('#36727f', .2, noise=.22, scale=9)
    if seg: S.lathe(x, y, z, [(0, X + .03), (h * .4, X + .03), (h * .5, X), (h, X), (h, X - .06), (h * .62, X - .06)], kerb, seg); loft([(0, X - .05, X - .05), (.01, X - .05, X - .05)], W, None, (x, y, z + h * .66), seg=seg, sub=1)
    else: S.course(x, y, X, Y, [(.03, z), (.03, z + h * .4), (0, z + h * .5), (0, z + h - .012), (-.012, z + h)], kerb, .30, .06); box(2 * X - .08, 2 * Y - .08, h * .7, (x, y, z + h * .35), W)
    if jet:
        S.lathe(x, y, z + .02, [(0, .05), (h, .035), (h + .03, .09), (h + .05, .10), (h + .06, .03), (h + .10, .02)], MARB, 12); w = mat('#e6f4f6', .3)
        rod((x, y, z + h + .1), (x, y, z + h + jet), .012, w, r2=.005, seg=6)
        for k in range(6):
            a = PI2 * k / 6 + .3
            for q in (.22, .42, .60, .76, .90): e = q * (X - .06) * .62; ball(.013 + .004 * q, w, None, (x + e * math.cos(a), y + e * math.sin(a), z + h * .8 + jet * (.98 - 1.0 * q * q)), seg=6)


def channel(S, x0, y0, x1, y1, z=.03, w=.20, kerb=MARB):
    """Straight water channel between marble kerbs."""
    X, Y = abs(x1 - x0) / 2 + (w / 2 if x0 == x1 else 0), abs(y1 - y0) / 2 + (w / 2 if y0 == y1 else 0); c = ((x0 + x1) / 2, (y0 + y1) / 2); box(2 * X, 2 * Y, .03, (*c, z + .02), mat('#36727f', .2, noise=.22, scale=9)); f = 'EW' if x0 == x1 else 'SN'
    S.course(*c, X + .05, Y + .05, [(0, z - .02), (0, z + .055), (-.05, z + .055)], kerb, .32, .01, f)


def yard(X, Y, z=.05, dirt='#b58f66', cols=GREY):
    """The plot: beaten earth in a kerb. Returns the Stone everything is laid in."""
    box(2 * X, 2 * Y, .03, (0, 0, .015), mat(dirt, 1, noise=.18, scale=5)); S = Stone(); S.course(0, 0, X + .02, Y + .02, [(0, 0), (0, z), (-.02, z + .015)], cols, .36, .10); return S


# ------------------------------------------------------------------ homes
def kit_test():
    S = yard(1.94, 1.94); mplinth(S, -.3, .5, 1.3, 1.1, .03, .36); S.wall(-.3, .9, 1.1, .6, .39, 1.6, RED); p = P4('S', -.3, .3); [arch(S, p, u, .39, .40, .86, .56, 1.0, back=b) for u, b in ((-.7, 'jali'), (0, 'dark'), (.7, 'blind'))]
    p = P4('E', .8, .9); jali(S, p, 0, .95, .5, .5); inlay(S, -.3, .9, 1.1, .6, 1.45); z = chhajja(S, -.3, .9, 1.1, .6, 1.66); flat(S, -1.4, .8, .3, 1.5, z, ROSE); parapet(S, -.3, .9, 1.06, .56, z + .02); chhatri(S, -1.05, .7, z, .22); chhatri(S, .3, .9, z, .26, .5, n=8); jharokha(S, 'E', .8, .9, 1.05 + .6, .5)
    arcade(S, (-1.5, -.5), (.9, -.5), 5, .39, 1.2, rail=.2); dome(S, 1.45, 1.2, .1, .36); bangla(S, 1.35, .1, .3, .45, .3, .3); basin(S, 1.3, -1.2, .4, .3); garden(S, -.2, .7, -1.6, -1.0, tree=.8); awning(S, -1.2, -.62, .9, w=.7); basin(S, -1.2, -1.5, .25, 0, seg=16); S.done()


def house():
    """Courtyard house: a red ground floor, a plastered upper storey with a lattice balcony on each street side, a lower wing with a terrace, and a court with a water basin."""
    S = yard(.95, .95); flat(S, -.93, .93, -.93, .02, .04, ROSE, .24); F = .20; x, y, X, Y, G, U = .0, .46, .87, .43, 1.26, .80; mplinth(S, 0, .30, .90, .60, .02, F, niche=0); S.wall(x, y, X, Y, F, G, RED)
    p = P4('S', x, y - Y); arch(S, p, .34, F, .42, .86, .66, 1.00, back='dark'); q = P4('E', x + X, y); [arch(S, q, u, F + .16, .28, .66, .40, .80, .05, 'jali') for u in (-.21, .21)]
    for k in range(4): a = .055 + k * .05; box(.05, .035, .74, (.34 - .20 + .035 * k, y - Y - .03 - a * .9, F + .37), TEAK(), rot=(0, 0, -62))       # a leaf of the door standing open
    S.lathe(.34, y - Y - .10, F - .02, [(0, .24), (.05, .24)], MARB, 20); inlay(S, x, y, X, Y, G, .10)
    # wing on the left of the court
    wx, wy, WX, WY, W1 = -.56, -.40, .34, .50, 1.06; mplinth(S, wx, wy, WX, WY, .02, F, niche=0, top=None); S.wall(wx, wy, WX, WY, F, W1, RED); arch(S, P4('S', wx, wy - WY), 0, F + .12, .34, .62, .50, .74, .05, 'jali'); arch(S, P4('E', wx + WX, wy), -.02, F, .30, .72, .44, .82, .05, 'dark')
    z = chhajja(S, wx, wy, WX, WY, W1, .13, .06, br=.24, bh=.16); flat(S, wx - WX, wx + WX, wy - WY, wy + WY, z, ROSE, .22); parapet(S, wx, wy, WX - .05, WY - .05, z + .01, w=.16, h=.18, t=.07); D.pot(wx - .1, wy + .22, .8, '#a8502c', z + .02); D.pot(wx - .12, wy - .12, .65, '#2f8a90', z + .02)
    # upper storey: plaster between red pilasters
    z = G + .10; ux, uy = .82, .38; shell(x, y, ux, uy, z, z + U, PLASTER())
    for s, p, L in sides(x, y, ux, uy):
        for u in ([-L + .035, L - .035] + ([-.30, .04] if s == 'S' else [])): bar(S, p, u - .035, u + .035, z, z + U, -.02, .028, RED)
        bar(S, p, -L, L, z, z + .07, -.02, .034, RED); bar(S, p, -L, L, z + U - .20, z + U - .17, -.02, .030, RED); m = round(2 * L / .16); [star(S, p, -L + (k + .5) * 2 * L / m, z + U - .11, .032, .0) for k in range(m)]
    p = P4('S', x, y - uy); arch(S, p, -.57, z + .12, .24, .40, .34, .46, .03, 'jali', MARB, RED, line=False); arch(S, p, -.13, z + .12, .20, .40, .28, .46, .03, 'jali', MARB, RED, line=False)
    jharokha(S, 'S', x + .42, y - uy, z + .06, .56, .50, .20, 'bangla', cloth=True, bays=1); jharokha(S, 'E', x + ux, y, z + .06, .50, .50, .19, 'dome', rh=.22)
    zz = chhajja(S, x, y, ux, uy, z + U, .18, .08, br=.27); flat(S, x - ux, x + ux, y - uy, y + uy, zz, ROSE, .24); parapet(S, x, y, ux - .05, uy - .05, zz + .01, w=.17, h=.20, t=.07); chhatri(S, x - .44, y + .02, zz, .20, .52, .31)
    # court: marble basin, flower bed, low lattice wall
    basin(S, .42, -.52, .26, .22, .04, .11, .30); garden(S, .76, .90, -.86, -.20, .04, .0); garden(S, .56, .70, -.90, -.80, .04, .0); cypress(S, .83, -.27, .06, .62, .075)
    hanging(x + .42, y - uy - .25, z + .04, .30, .36); hanging(wx + WX + .10, wy + .30, W1 - .06, .18, .40, 'E')
    for a, b in (((-.16, -.91), (.50, -.91)),): p, L = along(a, b); jali(S, p, 0, .19, 2 * L, .22, MARB, .09, 0, 0, False); bar(S, p, -L, L, .30, .345, -.045, .045, MARB); [S.lathe(*p(u, 0, .04), [(0, .055), (.32, .055), (.33, .075), (.37, .075), (.38, .03), (.44, .045), (.50, .005)], MARB, 8) for u in (-L, L)]
    D.pot(.12, -.14, .8, '#a8502c', .04); D.flag(-.90, -.93, 2.2, .42, .28); S.done()


def house2():
    """Merchant's haveli: three storeys of red sandstone, a high gateway with benches, marble balconies one above the door and one on the lane, and an airy marble room under a curved roof on top."""
    S = yard(.95, .95); flat(S, -.93, .93, -.93, -.6, .04, ROSE, .24); F = .26; x, y, X, Y, G, U = 0, .14, .80, .70, 1.30, .84; mplinth(S, 0, .06, .86, .80, .02, F, niche=0); S.wall(x, y, X, Y, F, G, RED); p, q = P4('S', x, y - Y), P4('E', x + X, y)
    steps(S, P4('S', 0, -.76), 0, .0, .54, F, 3, .075, cheek=0); arch(S, p, 0, F, .46, .86, .72, 1.00, .09); star(S, p, 0, F + .965, .0301, .09)
    for a in (-1, 1): arch(S, p, a * .575, F + .28, .24, .52, .34, .62, .04, 'jali'); S.add(a * .58, y - Y - .09, F + .09, .36, .17, .18, RED); S.add(a * .58, y - Y - .095, F + .20, .40, .21, .04, MARB); H.cloth(a * .30, y - Y - .13, F + .90, .13, .62, tail=.06)
    for u in (-.42, 0, .42): arch(S, q, u, F + .14, .26, .68, .36, .80, .05, 'jali' if u else 'blind')
    inlay(S, x, y, X, Y, G, .10); z = G + .10; S.wall(x, y, X - .02, Y - .02, z, z + U, RED, .12, .28); X -= .02; Y -= .02; p, q = P4('S', x, y - Y), P4('E', x + X, y)
    jharokha(S, 'S', x, y - Y, z + .08, .74, .54, .22, 'bangla', bays=3, cloth=True, rh=.26); jharokha(S, 'E', x + X, y, z + .08, .66, .54, .20, 'bangla', bays=3, rh=.24)
    for r in (p, q):
        for a in (-1, 1): arch(S, r, a * .58, z + .14, .20, .46, .28, .56, .04, 'jali')
    zz = chhajja(S, x, y, X, Y, z + U, .19, .08, br=.28); flat(S, x - X, x + X, y - Y, y + Y, zz, ROSE, .24); parapet(S, x, y, X - .05, Y - .05, zz + .01, w=.17, h=.19, t=.07)
    # the summer room on the roof
    a, b, h = .44, .36, .64; cx, cy = x - .10, y + .16; S.course(cx, cy, a + .06, b + .06, [(0, zz), (0, zz + .07)], MARB, .3); S.add(cx, cy, zz + .05, 2 * a, 2 * b, .05, ROSE); zz += .07
    arcade(S, (cx - a, cy - b), (cx + a, cy - b), 3, zz, zz + h, MARB, RED, .030, .06, 5, rail=.16); arcade(S, (cx + a, cy - b), (cx + a, cy + b), 2, zz, zz + h, MARB, RED, .030, .06, 5, (False, True), rail=.16); arcade(S, (cx - a, cy + b), (cx - a, cy - b), 2, zz, zz + h, MARB, RED, .030, .06, 5, (True, False)); bar(S, P4('N', cx, cy + b), -a, a, zz, zz + h, -.03, .03, MARB, .9)
    t = chhajja(S, cx, cy, a + .03, b + .03, zz + h, .14, .07, ROSE, 0); S.add(cx, cy, t - .03, 2 * a + .1, 2 * b + .1, .06, MARB); bangla(S, cx, cy, t - .02, a + .10, b + .10, .34, 'x', MARB, .26, 3, .055, RED, .16)
    D.pot(-.84, -.86, .8, '#a8502c'); D.basket(.72, -.84, .11, .12, '#e8c04c'); D.pot(.52, y + .5, .7, '#a8502c', z + U + .06); S.done()


def vat(S, x, y, r, col, z=.04):
    """Dyer's tub: a lime-washed ring with coloured water in it."""
    S.lathe(x, y, z, [(0, r * 1.05), (.20, r), (.24, r * 1.08), (.24, r * .84), (.18, r * .82)], CREAM, 14); loft([(0, r * .84, r * .84), (.01, r * .84, r * .84)], mat(col, .35), None, (x, y, z + .20), seg=14, sub=1)


def wares(x, y, z, c, folded=False):
    """A bolt of cloth lying on its shelf, or a folded piece on the counter."""
    if folded: box(.17, .15, .035, (x, y, z), mat(c, .85), rot=(0, 0, rnd.uniform(-6, 6)))
    else: rod((x, y - .085, z), (x, y + .085, z), .046, mat(c, .85), seg=8)


def wet_cloth():
    """The piece hanging over the edge of a tub."""
    mesh([(.46 + .03 * i, -.80 - .02 * (j == 2), (.27, .30, .06)[j]) for i in range(6) for j in range(3)], [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(5) for j in range(2)], mat(TEAM, .8))


def house3():
    """Cloth dyer's house: an open shop behind three cusped arches with bolts of cloth, tubs of dye before it, a lattice storey above and lengths of wet cloth drying on the roof."""
    S = yard(.95, .95); flat(S, -.93, .93, -.93, .0, .04, ROSE, .24); F = .16; x, X, y0, y1, G, U = -.04, .84, -.32, .88, 1.16, .74; cy, Y = (y0 + y1) / 2, (y1 - y0) / 2; mplinth(S, x, cy, X + .04, Y + .04, .02, F, niche=0)
    wy = .06; hy = (y1 - wy) / 2; S.wall(x, wy + hy, X, hy, F, G, RED); box(2 * X - .1, .03, .86, (x, wy - .01, F + .45), mat('#6b4632', 1))
    arcade(S, (x - X, y0 + .05), (x + X, y0 + .05), 3, F, G, RED, MARB, .050, .10, 5, spring=.56); arcade(S, (x + X - .05, y0 + .1), (x + X - .05, wy), 1, F, G, RED, MARB, .03, .10, 5, (False, False), spring=.56)
    # shelves with bolts of cloth, the counter, a heap of folded cloth
    cl = [TEAM, '#e9c04a', '#f1e3c4', '#2f7f86', TEAM, '#d97a2c', '#f1e3c4', TEAM]
    for j in range(3):
        S.add(x, wy - .10, F + .20 + j * .25, 2 * X - .2, .16, .03, ['#7a4a2c'])
        for k in range(13): wares(x - X + .16 + k * .115, wy - .115, F + .265 + j * .25, cl[(k * 3 + j * 5) % 8])
    S.add(x - .28, y0 - .06, F + .10, .94, .20, .22, RED); S.add(x - .28, y0 - .07, F + .225, 1.0, .26, .035, MARB); [wares(x - .62 + k * .21, y0 - .08, F + .26 + .036 * j, cl[(k * 2 + j) % 8], True) for k in range(4) for j in range(2 + k % 2)]
    p = P4('E', x + X, .47); arch(S, p, 0, F + .14, .34, .66, .48, .80, .05, 'jali')
    inlay(S, x, cy, X, Y, G, .09); z = G + .09; S.add(x, cy, z - .03, 2 * X - .1, 2 * Y - .1, .05, ROSE); awning(S, x - .28, y0 - .02, G - .06, 'S', 1.0, .36, .20, n=10)
    # upper storey set back behind a terrace with a lattice parapet
    uy0 = .16; uy, uc = (y1 - .02 - uy0) / 2, (y1 - .02 + uy0) / 2; ux = X - .02; shell(x, uc, ux, uy, z, z + U, PLASTER()); flat(S, x - X, x + X, y0, uy0, z, ROSE, .22)
    for a, b in (((x - X + .04, y0 + .04), (x + X - .04, y0 + .04)), ((x + X - .04, y0 + .04), (x + X - .04, uy0))): p, L = along(a, b); jali(S, p, 0, z + .12, 2 * L, .17, MARB, .085, 0, 0, False); bar(S, p, -L, L, z + .21, z + .245, -.035, .035, MARB); n = max(1, round(2 * L / .42)); [bar(S, p, u - .03, u + .03, z, z + .27, -.035, .035, RED) for u in (-L + 2 * L * k / n for k in range(n + 1))]
    for s, p, L in sides(x, uc, ux, uy):
        for u in (-L + .035, L - .035): bar(S, p, u - .035, u + .035, z, z + U, -.02, .028, RED)
        bar(S, p, -L, L, z + U - .13, z + U - .10, -.02, .03, RED); [arch(S, p, u, z + (.12 if u else 0), .22 + .04 * (not u), .42 + .10 * (not u), .32, .50 + .08 * (not u), .04, 'jali' if u else 'dark', RED, MARB, line=False) for u in ((-.52, 0, .52) if s == 'S' else (-.16, .17))]
    zz = chhajja(S, x, uc, ux, uy, z + U, .17, .07, br=.26, bh=.20); flat(S, x - ux, x + ux, uc - uy, uc + uy, zz, ROSE, .22); S.course(x, uc, ux - .03, uy - .03, [(0, zz), (0, zz + .10), (.02, zz + .11), (.02, zz + .14)], MARB, .34, .06)
    chhatri(S, x - ux + .26, uc + .02, zz, .17, .40, .26)
    for a in (-.10, .74): S.rod((x + a, uc, zz), (x + a, uc, zz + .66), .022, ['#7a4a2c'], 7); S.rod((x + a, uc - .2, zz + .60), (x + a, uc + .2, zz + .60), .014, ['#7a4a2c'], 6)
    for v, cs in ((-.17, (TEAM, '#f1e3c4', TEAM)), (.17, ('#e9c04a', TEAM, '#2f7f86'))):
        rod((x - .14, uc + v, zz + .60), (x + .78, uc + v, zz + .60), .008, H.ROPE(), seg=5)
        for k, c in enumerate(cs): n = 7; x0 = x - .07 + k * .27; V = [(x0 + .25 * i / n, uc + v + .012 * math.sin(i * 1.7 + j * .6), zz + .60 - (.40 + .06 * (k % 2)) * j / 5) for i in range(n + 1) for j in range(6)]; mesh(V, [(i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6) for i in range(n) for j in range(5)], mat(c, .85))
    vat(S, .52, -.66, .16, TEAM); vat(S, .80, -.42, .13, '#e0a52a'); vat(S, .80, -.82, .12, '#2a5f8a'); S.done(); wet_cloth()
    D.pot(-.84, -.84, .8, '#a8502c'); D.basket(-.56, -.82, .11, .12, '#d8472e')


# ------------------------------------------------------------------ stores
def scales(S, x, y, h=.74):
    """Weighing beam on three poles with two brass pans."""
    for a in (90, 210, 330): S.rod((x + .16 * math.cos(R(a)), y + .16 * math.sin(R(a)), .04), (x, y, h), .018, ['#7a4a2c'], 6)
    S.rod((x - .24, y, h - .07), (x + .24, y, h - .05), .014, GILT, 6)
    for e in (-1, 1): z = h - .36 - .02 * e; [S.rod((x + e * .24, y, h - .06), (x + e * .24 + .08 * math.cos(R(a)), y + .08 * math.sin(R(a)), z), .005, ['#c9a566'], 4) for a in (30, 150, 270)]; S.lathe(x + e * .24, y, z - .03, [(0, .04), (.03, .095)], GILT, 12)


def grainbin(S, bx, by):
    """Domed bin for the seed corn."""
    loft([(0, .27, .27), (.06, .27, .27), (.08, .235, .235), (.44, .225, .225)], PLASTER(), None, (bx, by, .03), seg=24, sub=2); loft([(0, .275, .275), (.10, .27, .27)], mat(RED[0], .95), None, (bx, by, .03), seg=24, sub=1); S.lathe(bx, by, .44, [(0, .25), (.04, .27), (.07, .25)], MARB, 24); dome(S, bx, by, .49, .225, .25, CREAM, 12, .03, line=None); box(.15, .05, .17, (bx - .02, by - .225, .28), TEAK())


def storehouse():
    """Royal granary: thick red walls with buttresses and small air holes on a vented plinth, under one great curved roof; a domed bin, scales and sacks in front."""
    S = yard(.95, .95); flat(S, -.93, .93, -.93, -.06, .04, ROSE, .24); x, y, X, Y, F, G = -.02, .36, .82, .48, .32, 1.30; mplinth(S, x, y, X + .04, Y + .04, .02, F, niche=0); S.wall(x, y, X, Y, F, G, RED, .16, .32); p, q = P4('S', x, y - Y), P4('E', x + X, y)
    for r, us in ((P4('S', x, y - Y - .04), (-.68, -.42, .42, .68)), (P4('E', x + X + .04, y), (-.26, .26))): [bar(S, r, u - .07, u + .07, .14, .21, -.01, .012, ['#1d120b']) for u in us]
    arch(S, p, 0, F, .44, .72, .66, .84, .09); steps(S, P4('S', x, y - Y - .08), 0, .0, .54, F, 3, .11, cheek=.07)
    for a in (-1, 1): bar(S, p, a * .11 - .10, a * .11 + .10, F, F + .60, .02, .045, ['#6a3f27']); [S.ball(*p(a * .11 + b * .05, .05, F + .12 + c * .13), .016, .016, .016, GILT, 1, 6) for b in (-1, 1) for c in range(4)]
    for r, us in ((p, (-X + .06, -.42, .42, X - .06)), (q, (-Y + .06, 0, Y - .06))):
        for u in us: fin(S, r, u, .13, [(-.01, F), (.12, F), (.085, F + .45), (.05, G - .16), (-.01, G - .06)], RED); fin(S, r, u, .15, [(-.01, G - .16), (.065, G - .16), (.065, G - .12), (-.01, G - .12)], MARB)
    for r, us in ((p, (-.61, .61)), (q, (-.22, .22))): [jali(S, r, u, F + .56, .16, .20, MARB, .08, .025, .02) for u in us]
    z = inlay(S, x, y, X, Y, G, .08); z = chhajja(S, x, y, X, Y, z + .02, .17, .07, br=.27, bh=.18); S.add(x, y, z, 2 * X, 2 * Y, .06, MARB); r_ = bangla(S, x, y, z + .02, X + .06, Y + .06, .60, 'x', ['#c9b192', '#c4ab8b', '#cfb899', '#bfa584'], .18, 4, .06, RED, .20, RED, MARB); S.add(x, y, r_ - .04, .40, .40, .14, RED); chhatri(S, x, y, r_ + .02, .135, .32, .20, pr=.024)
    g = P4('E', x + X - .02, y); arch(S, g, 0, z + .06, .26, .28, .36, .33, .06, 'jali', RED, MARB, line=False)
    grainbin(S, .62, -.60)
    for a, b, c, k in ((-.66, -.42, .05, 8), (-.66, -.64, .05, -6), (-.64, -.53, .165, 14)): M.sack(a, b, c, k, .95, tone=k % 3)
    M.sack(-.34, -.86, .05, 0, .8, False, 1); scales(S, .12, -.78); D.basket(-.58, -.88, .10, .12, '#e8c04c'); D.pot(.34, -.88, .6, '#8f4526'); [hanging(x + e * .42, y - Y - .15, G - .12, .17, .56) for e in (-1, 1)]; hanging(x + X + .15, y, G - .12, .20, .56, 'E'); D.flag(-.88, -.88, 2.1, .44, .30); S.done()


# ------------------------------------------------------------------ the palace
def town():
    """Royal palace: a high red plinth, a pillared hall of cusped arches behind a tall gate, a marble storey with a throne balcony, and an open pavilion with a ribbed dome; roof kiosks on every corner, fountains and flower beds before it."""
    X, GX, GY = H.hallsize(1.68, 1.94); wide = X > 1.9; d = GX - 1.94; S = yard(GX, GY, .06); F = .64; Y0, Y1 = -.84, 1.72; cy, Y = (Y0 + Y1) / 2, (Y1 - Y0) / 2; flat(S, .02 - GX, GX - .02, .02 - GY, Y0, .05, ROSE, .30); mplinth(S, 0, cy, X + .08, Y + .08, .04, F - .04, niche=.30); top = F + 1.30
    wx, wy0 = 1.20, -.20; hy = (Y1 - wy0) / 2; hc = wy0 + hy; S.wall(0, hc, wx, hy, F, top, RED); p, q = P4('S', 0, wy0), P4('E', wx, hc)
    for u in (-.82, .82): arch(S, p, u, F, .40, .92, .60, 1.08, .06, 'jali')
    for u in (-.62, 0, .62): arch(S, q, u, F, .36, .92, .54, 1.08, .06, 'jali' if u else 'dark')
    ax, ay = X - .05, Y0 + .05
    for a, b, n, e in (((-ax, ay), (-.52, ay), 3 if wide else 2, (True, True)), ((.52, ay), (ax, ay), 3 if wide else 2, (True, True)), ((ax, ay), (ax, Y1 - .05), 5, (False, True))): arcade(S, a, b, n, F, top, RED, MARB, .050, .11, 5, e, rail=.24, spring=.60)
    S.wall(-ax, cy, .05, Y - .05, F, top, RED, .13, .30, 'W')
    T = chhajja(S, 0, cy, X, Y, top + .10, .26, .12, br=.29, bh=.20); S.course(0, cy, X, Y, [(0, top), (0, top + .10)], RED, .3); flat(S, -X, X, Y0, Y1, T, ROSE, .30); tx, ty = X - .08, Y - .08
    # the gate: taller than the hall, a marble-lined arch with the owner's hangings
    gx, gy0, gt = .52, Y0 - .14, top + .56; S.wall(0, gy0 + .20, gx, .20, F, gt, RED); g = P4('S', 0, gy0); arch(S, g, 0, F, .60, 1.12, .84, 1.36, .10, 'dark', RED, MARB, 7); [bar(S, g, e * .47 - .045, e * .47 + .045, F, gt, -.01, .06, RED) for e in (-1, 1)]; box(1.04, .42, F, (0, gy0 + .22, F / 2), CORE())
    for k in range(3): panel(S, g, -.28 + k * .28, F + 1.51, .20, .18, o=.005, fill=RED)
    for e in (-1, 1): T3.curtain(e * .17, gy0 - .04, F + 1.02, .22, .74); [panel(S, P4('E', gx, gy0 + .20), 0, F + .30 + k * .5, .24, .36, fill=RED) for k in range(3)] if e > 0 else None
    inlay(S, 0, gy0 + .20, gx, .20, gt, .08); gz = chhajja(S, 0, gy0 + .20, gx, .20, gt + .10, .12, .05, br=0); S.add(0, gy0 + .20, gz, 2 * gx, .40, .05, ROSE); merlons(S, (-gx + .20, gy0 + .05), (gx - .20, gy0 + .05), gz, w=.16, h=.18, t=.07); [chhatri(S, e * (gx - .10), gy0 + .14, gz, .10, .30, .17, pr=.022) for e in (-1, 1)]
    merlons(S, (-tx + .42, cy - ty), (-gx, cy - ty), T + .01, w=.19, h=.22); merlons(S, (gx, cy - ty), (tx - .42, cy - ty), T + .01, w=.19, h=.22); merlons(S, (tx, cy - ty + .42), (tx, cy + ty - .42), T + .01, w=.19, h=.22)
    for px, py in ((-tx + .24, cy - ty + .24), (tx - .24, cy - ty + .24), (tx - .24, cy + ty - .24), (-tx + .24, cy + ty - .24)): pr = .06 if wide else 0; px -= math.copysign(pr, px); py += pr * (1 if py < cy else -1); S.course(px, py, .30 + pr, .30 + pr, [(0, T), (0, T + .12), (.02, T + .13), (.02, T + .16)], RED, .3); S.add(px, py, T + .13, .60 + 2 * pr, .60 + 2 * pr, .05, ROSE); chhatri(S, px, py, T + .155, .22 + pr, .50 + pr, .34 + pr, rail=.13, n=4)      # in the wide hall the corner kiosks are its wings: larger, and further out
    # the marble storey
    rx, ry, U, uc = .96, .66, .94, cy + .16; S.course(0, uc, rx + .06, ry + .06, [(.03, T), (.03, T + .07), (0, T + .09)], RED, .34); z = T + .09; S.wall(0, uc, rx, ry, z, z + U, MARB, .16, .34); p, q = P4('S', 0, uc - ry), P4('E', rx, uc)
    for u in (-.70, .70): arch(S, p, u, z + .02, .30, .66, .44, .80, .05, 'jali', MARB, RED, line=False)
    for u in (-.42, 0, .42): arch(S, q, u, z + .02, .26, .66, .38, .80, .05, 'jali' if u else 'dark', MARB, RED, line=False)
    for r, us in ((p, (-.93, -.46, .46, .93)), (q, (-.63, -.21, .21, .63))): [bar(S, r, u - .025, u + .025, z, z + U, -.01, .03, RED) for u in us]
    jharokha(S, 'S', 0, uc - ry, z + .14, .72, .60, .26, 'bangla', RED, 3, cloth=False, rh=.30); H.cloth(0, uc - ry - .34, z + .12, .46, .34, tail=.10); inlay(S, 0, uc, rx, ry, z + U - .10, .10)
    E_ = chhajja(S, 0, uc, rx, ry, z + U + .04, .22, .10, br=.27, bh=.18); flat(S, -rx, rx, uc - ry, uc + ry, E_, MARB + ROSE[:2], .26); parapet(S, 0, uc, rx - .05, ry - .05, E_ + .01, cols=MARB, mark=RED, w=.17, h=.17, t=.07, foot=RED)
    for a in (-1, 1): [chhatri(S, a * (rx - .15), uc + b * (ry - .15), E_ + .02, .115, .34, .19, pr=.022) for b in (-1, 1)]
    # the pavilion on top
    a, h = .42, .74; S.course(0, uc, a + .08, a + .08, [(0, E_), (0, E_ + .08), (.02, E_ + .10)], MARB, .3); S.add(0, uc, E_ + .08, 2 * a, 2 * a, .05, ROSE); v = E_ + .10; c = [(-a, uc - a), (a, uc - a), (a, uc + a), (-a, uc + a)]
    for k in range(4): arcade(S, c[k], c[(k + 1) % 4], 3, v, v + h, RED, MARB, .034, .07, 5, (True, False), rail=.16)
    t = chhajja(S, 0, uc, a + .03, a + .03, v + h + .05, .20, .09, br=0); S.course(0, uc, a + .02, a + .02, [(0, v + h), (0, v + h + .06)], RED, .3); S.add(0, uc, t - .02, 2 * a, 2 * a, .08, MARB); parapet(S, 0, uc, a - .02, a - .02, t + .01, w=.14, h=.11, t=.05, foot=None); dome(S, 0, uc, t + .02, .36, .50, MARB, 20, .13)
    # steps, fountains and beds, standards
    steps(S, P4('S', 0, gy0 - .02), 0, .0, 1.04 if wide else .92, F, 6, .13, cheek=.12)
    for q in (-1, 1):
        basin(S, q * (1.24 + d * .5), -1.44, .30 + d * .2, .26 + d * .2, .05, .13, .42); garden(S, *sorted((q * (.72 + d * .15), q * (.86 + d * .15))), -1.74, -1.10, .05); garden(S, *sorted((q * (1.62 + d), q * (1.78 + d))), -1.60, -1.10, .05); [cypress(S, q * (1.70 + d), v, .08, .74, .09) for v in (-1.48, -1.22)]; lamp(q * (.79 + d * .15), -1.84, .05, .60)
        M.banner(q * (1.74 + d), .14 - GY, 2.1, .40, .92)
    for u in (-.44, .06, .56, 1.06): H.cloth(X + .13, cy + u - .32, F + .22, .24, .44, 'y', tail=.10)
    S.done()


# ------------------------------------------------------------------ the wonder
def steps(S, p, u, o, w, h, n, d=.10, cols=ROSE, cheek=.09):
    """Flight of steps against a wall: middle u, its top step ends at o out of the wall, each step d deep; cheek: width of the marble side stones."""
    for k in range(n): bar(S, p, u - w / 2, u + w / 2, .03, h * (n - k) / n, o + k * d, o + (k + 1) * d, cols); bar(S, p, u - w / 2, u + w / 2, h * (n - k) / n - .022, h * (n - k) / n + .004, o + k * d, o + (k + 1) * d + .012, MARB)
    if cheek: [fin(S, p, u + e * (w + cheek) / 2, cheek, [(o, .03), (o + n * d + .06, .03), (o + n * d + .06, .10), (o + .04, h + .07), (o, h + .07)], MARB) for e in (-1, 1)]


def chute(S, p, u, o, w, h, run):
    """Water sliding down a sloping marble slab carved like scales (a chadar) from the edge of a terrace."""
    fin(S, p, u, w, [(o, .03), (o + run, .03), (o + run, .10), (o, h - .02)], MARB); n = 9; m = mat('#8fc3cf', .25)
    for k in range(n):
        for j in range(4): t = (k + .5) / n; prism(S, lambda a, b, c, t=t: p(u + a, o + run * t + b, .10 + (h - .12) * (1 - t) + c), .0, .02, [(-w / 2 + w * (j + .12) / 4 + (k % 2) * .012, -.02), (-w / 2 + w * (j + .88) / 4 + (k % 2) * .012, -.02), (-w / 2 + w * (j + .5) / 4 + (k % 2) * .012, .035)], ['#dfeef0', '#9fcad3'])
    for e in (-1, 1): fin(S, p, u + e * (w / 2 + .035), .07, [(o, .03), (o + run + .05, .03), (o + run + .05, .16), (o + .03, h + .07), (o, h + .07)], MARB)


def octagon(x, y, r): return [(x + r / math.cos(math.pi / 8) * math.cos(math.pi / 8 + k * math.pi / 4), y + r / math.cos(math.pi / 8) * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def wonder():
    """Garden palace: a marble palace of three open storeys under one great ribbed dome, on a red terrace from which water runs down into the channels, pools and flower beds of a walled garden."""
    S = yard(2.94, 2.94, .06); flat(S, -2.9, 2.9, -2.9, 2.9, .045, ROSE, .36); cx, cy, F, TT = -.46, .46, .62, 1.84
    # garden wall: high behind, low and pierced in front, with a kiosk on each corner
    w = 2.80
    for a, b in (((w, w), (-w, w)), ((-w, w), (-w, -w))): p, L = along(a, b); n = 14; [bar(S, p, -L + 2 * L * k / n, -L + 2 * L * (k + 1) / n - .006, .04 + .15 * j, .185 + .15 * j, -.08, .08, RED) for k in range(n) for j in range(4)]; merlons(S, b, a, .64, w=.20, h=.20)
    for a, b in (((-w, -w), (cx - .50, -w)), ((cx + .50, -w), (w - .52, -w)), ((w, -w + .52), (w, cy - .50)), ((w, cy + .50), (w, w)), ((w - .52, -w), (w, -w + .52))):
        p, L = along(a, b); n = max(2, round(2 * L / .46)); W = 2 * L / n; bar(S, p, -L, L, .04, .10, -.07, .07, RED); bar(S, p, -L, L, .32, .365, -.07, .07, MARB)
        for k in range(n): jali(S, p, -L + (k + .5) * W, .21, W - .10, .22, MARB, .095, 0, .0, False)
        for k in range(n + 1): u = -L + k * W; bar(S, p, u - .05, u + .05, .10, .32, -.06, .06, RED); star(S, p, u, .21, .034, .06); S.lathe(*p(u, 0, .365), [(0, .05), (.02, .06), (.05, .035), (.09, .045), (.15, .005)], MARB, 8)
    for x, y in ((cx - .50, -w), (cx + .50, -w), (w, cy - .50), (w, cy + .50)): S.lathe(x, y, .03, [(0, .13), (.06, .13), (.07, .10), (.62, .10), (.63, .14), (.68, .14)], RED, 8); dome(S, x, y, .71, .10, .15, MARB, 8, .03)
    for x, y in ((-w, -w), (w, w), (-w, w)): S.lathe(x, y, .03, [(0, .30), (.08, .30), (.10, .26), (.50, .25), (.51, .29), (.56, .29)], RED, 8); chhatri(S, x, y, .59, .16, .44, .28, n=8)
    # terrace, its lattice parapet and corner kiosks
    mplinth(S, cx, cy, TT, TT, .04, F - .04, niche=.33); q = TT - .05
    for a, b in (((-q, -q), (-.62, -q)), ((.62, -q), (q, -q)), ((q, -q), (q, -.62)), ((q, .62), (q, q))):
        p, L = along((cx + a[0], cy + a[1]), (cx + b[0], cy + b[1])); jali(S, p, 0, F + .12, 2 * L, .18, MARB, .09, 0, 0, False); bar(S, p, -L, L, F + .21, F + .25, -.04, .04, MARB); n = 4; [S.lathe(*p(-L + 2 * L * k / n, 0, F), [(0, .04), (.27, .04), (.28, .055), (.31, .055), (.35, .01)], MARB, 8) for k in range(n + 1)]
    for a in (-1, 1): [chhatri(S, cx + a * (q - .22), cy + b * (q - .22), F, .22, .62, .36, n=8, rail=0) for b in (-1, 1)]
    P, Q = P4('S', cx, cy - TT - .06), P4('E', cx + TT + .06, cy)
    for r in (P, Q): chute(S, r, 0, .0, .26, F, .62); [steps(S, r, e * .40, .0, .36, F, 6, .10, cheek=.06) for e in (-1, 1)]
    # ground storey: an open gallery round a marble core
    g, h1 = 1.24, 1.16; T1 = F + h1; S.wall(cx, cy, .95, .95, F, T1, MARB, .16, .32); c = [(cx - g, cy - g), (cx + g, cy - g), (cx + g, cy + g), (cx - g, cy + g)]
    for k in (0, 1): r = P4('SE'[k], *((cx, cy - .95), (cx + .95, cy))[k]); [arch(S, r, u, F, .34, .86, .50, 1.02, .05, 'jali' if u else 'dark', MARB, RED, line=False) for u in (-.60, 0, .60)]
    for k in range(4): arcade(S, c[k], c[(k + 1) % 4], 5, F, T1, RED, MARB, .048, .11, 5, (True, False), spring=.60)
    z = chhajja(S, cx, cy, g + .05, g + .05, T1 + .10, .26, .11, br=.25, bh=.18); S.course(cx, cy, g + .05, g + .05, [(0, T1), (0, T1 + .10)], MARB, .3); flat(S, cx - g, cx + g, cy - g, cy + g, z, ROSE, .28); parapet(S, cx, cy, g - .03, g - .03, z + .01, w=.18, h=.18, t=.07)
    for a in (-1, 1): [chhatri(S, cx + a * (g - .20), cy + b * (g - .20), z + .02, .16, .46, .28, n=4) for b in (-1, 1)]
    # porches with curved roofs over the head of the water
    for s, x, y in (('S', cx, cy - g), ('E', cx + g, cy)):
        r = P4(s, x, y); A_, B_, C_, D_ = r(-.36, .0, 0), r(-.36, .34, 0), r(.36, .34, 0), r(.36, 0, 0); arcade(S, B_, C_, 1, F, T1 + .06, MARB, RED, .05, .10, 7, spring=.56); arcade(S, A_, B_, 1, F, T1 + .06, MARB, RED, .04, .08, 3, (False, False), spring=.60); arcade(S, C_, D_, 1, F, T1 + .06, MARB, RED, .04, .08, 3, (False, False), spring=.60)
        m = r(0, .20, 0); X, Y = (.40, .22) if s == 'S' else (.22, .40); t = chhajja(S, m[0], m[1], X, Y, T1 + .14, .13, .06, br=0); S.add(m[0], m[1], T1 + .10, 2 * X, 2 * Y, .10, MARB); bangla(S, m[0], m[1], t - .02, .48, .32, .34, 'x' if s == 'S' else 'y', MARB, .26, 3, .055, RED, .15)
    # second storey: marble walls, lattice windows, a balcony on each side
    g2, h2 = .86, .92; z2 = z + .02; S.course(cx, cy, g2 + .05, g2 + .05, [(.02, z), (.02, z + .08), (0, z + .10)], RED, .32); z2 = z + .10; S.wall(cx, cy, g2, g2, z2, z2 + h2, MARB, .155, .32)
    for s, r in (('S', P4('S', cx, cy - g2)), ('E', P4('E', cx + g2, cy))):
        [arch(S, r, u, z2 + .04, .28, .66, .42, .78, .05, 'jali', MARB, RED, line=False) for u in (-.56, .56)]; [bar(S, r, u - .025, u + .025, z2, z2 + h2, -.01, .035, RED) for u in (-.83, .83)]; m = r(0, 0, 0); jharokha(S, s, m[0], m[1], z2 + .16, .52, .54, .22, 'dome', MARB, 1, cloth=True, rh=.26)
    inlay(S, cx, cy, g2, g2, z2 + h2 - .10, .10); z = chhajja(S, cx, cy, g2, g2, z2 + h2 + .05, .22, .10, br=.25, bh=.18); flat(S, cx - g2, cx + g2, cy - g2, cy + g2, z, ROSE, .26); parapet(S, cx, cy, g2 - .04, g2 - .04, z + .01, cols=MARB, mark=RED, w=.17, h=.16, t=.07, foot=RED)
    for a in (-1, 1): [chhatri(S, cx + a * (g2 - .15), cy + b * (g2 - .15), z + .02, .12, .40, .22, pr=.024) for b in (-1, 1)]
    # the open octagon and its dome
    o, h3 = .56, .66; S.lathe(cx, cy, z, [(0, o + .12), (.10, o + .12)], MARB, 8); z3 = z + .10; C = octagon(cx, cy, o)
    for k in range(8): arcade(S, C[k], C[(k + 1) % 8], 1, z3, z3 + h3, RED, MARB, .042, .09, 5, (True, False), rail=.17, spring=.58)
    S.lathe(cx, cy, z3 + h3, [(0, o / math.cos(math.pi / 8) + .03), (.11, o / math.cos(math.pi / 8) + .03)], MARB, 8); eaves8(S, cx, cy, z3 + h3 + .11, o + .03, .20, 8); z4 = z3 + h3 + .12
    for k in range(8): merlons(S, C[k], C[(k + 1) % 8], z4 + .01, w=.15, h=.12, t=.05, foot=None)
    dome(S, cx, cy, z4 + .02, .53, .74, MARB, 24, .17)
    # the garden: channels round two sides, joined in a pool, beds and trees
    k_ = 2.14; channel(S, -2.66, -k_, 1.72, -k_, .045, .20); channel(S, k_, -1.72, k_, 2.66, .045, .20); basin(S, k_ - .04, -k_ + .04, .46, 0, .045, .16, .60, seg=8)
    for r in (P, Q): basin(S, *(r(0, .80, 0)[:2]), .19, 0, .045, .10, .0, seg=8)
    for a, b in ((-2.62, -1.24), (.32, 1.60)): garden(S, a, b, -1.94, -1.62, .045, high=.05); garden(S, a, b if b < 0 else 1.46, -2.66, -2.36, .045, high=.05)
    for a, b in ((-1.60, -.32), (1.24, 2.62)): garden(S, 1.62, 1.94, a, b, .045, high=.05); garden(S, 2.36, 2.66, a if a > 0 else -1.46, b, .045, high=.05)
    for u in (-2.42, -1.93, -1.44, .52, .96, 1.40): cypress(S, u, -1.78, .09, .80, .095)
    for v in (2.42, 1.93, 1.44, -.52, -.96, -1.40): cypress(S, 1.78, v, .09, .80, .095)
    # the owner's colours
    for k in range(5):
        u = -g + (k + .5) * 2 * g / 5
        if k != 2: hanging(cx + u, cy - g - .09, T1 - .02, .26, .52); hanging(cx + g + .09, cy + u, T1 - .02, .26, .52, 'E')
    for x, y in ((cx - .80, -2.44), (2.44, cy + .80)): M.banner(x, y, 1.9, .38, .86)
    S.done()


THINGS = {'town_a4': dict(fn=town, size=H.HALLTILES, up=360, side=330, colours=110), 'house_a4': dict(fn=house, size=2, up=230, side=140, colours=84), 'house2_a4': dict(fn=house2, size=2, up=270, side=150, colours=84), 'house3_a4': dict(fn=house3, size=2, up=230, side=140, colours=88),
          'wonder_a4': dict(fn=wonder, size=6, up=350, side=250, colours=120), 'storehouse_a4': dict(fn=storehouse, size=2, up=230, side=140, colours=84), 'kit_test': dict(fn=kit_test, size=4, up=230, side=170)}


def calm(path):
    """Takes the loose specks out of the soft edge of the shadow: a shadow pixel stays only if most of its neighbours are covered too."""
    a = np.array(Image.open(path).convert('RGBA')); c = a[..., 3] > 0; n = sum(np.roll(c, (y, x), (0, 1)).astype(int) for y in range(-2, 3) for x in range(-2, 3)); a[(a[..., 3] < 255) & (n < 14)] = 0; save_png(Image.fromarray(a), path)


if __name__ == '__main__':
    run(THINGS); calm(os.path.join(OUT, WHAT + ('_fall.png' if os.environ.get('FALL') else '.png')))
