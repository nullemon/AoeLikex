"""Age 3, the regional powers (c. 550-1200): carved granite and sandstone, moulded plinths, pillared halls, roofs of stone. See kit.py for how to run.

The names end in _a3: the game shows them once a kingdom has entered the third age. What is known and what is guessed is told in docs/eras.md:
only temples, tanks and a few palace floors of the time still stand, so houses, stables and stores borrow the forms of the pillared halls of
Aihole, Badami, Mamallapuram and the Chola country. No sacred sign and no figure of a god or a person is used on them."""
from kit import *
import bld_hall as H, bld_military as M, bld_animals as A, houses as D, age2 as T2
from bld_hall import finial, bud, curve, PI2
from mathutils import noise as mn

SAND = ['#cf9f6c', '#c29160', '#daac7a', '#b68557', '#c79566']       # warm sandstone of Badami and the west
GRAN = ['#a59c90', '#978e83', '#b2a99c', '#8b8379', '#a39488']       # granite of the south
SLAB = ['#8b7a6a', '#7c6c5d', '#978674', '#6f6052', '#837161']       # roof stone, darkened by rain
PALE = ['#e2bd88', '#d8b17c', '#e9c896']
LIME = lambda: mat('#f6e9cf', .95, noise=.08, scale=5)
KAVI = lambda: mat('#a8462c', .95, noise=.12, scale=8)              # red ochre wash
TEAK = lambda: mat('#6a3f27', .6, noise=.2, scale=14, grain=(3, 3, .5))
DARK, GOLD = H.DARK, H.GOLD
T2.TILE, T2.OLD = [lin(c) for c in ('#8d5a43', '#7f4e3a', '#97654c')], [lin(c) for c in ('#69523f', '#5b4a3e', '#755f4e')]      # flat, sun-browned tiles
T2.mat = lambda c, *a, **k: mat({'#8f4f3a': '#6f4a39'}.get(c, c), *a, **k)        # and ridge tiles to match


# ------------------------------------------------------------------ cut stone: every block is a piece of its own, so that a building falls block by block
class Stone(H.Blocks):
    def col(self, cols, dirt=0.):
        g = rnd.uniform(.88, 1.10) * (1 - dirt); return [q * g for q in lin(rnd.choice(cols))]

    def add(self, x, y, z, sx, sy, sz, cols, rot=0., j=0.):
        """A block; a long beam is made of several stones, so that it breaks when it falls."""
        super().add(x, y, z, sx, sy, sz, cols, rot, j); L = max(sx, sy); n = round(L / .55)
        if L < .9 or rot or sz > .2 or min(sx, sy) > .3: return
        c, k = self.c[-1], 0 if sx > sy else 1; del self.v[-8:], self.c[-8:], self.f[-6:]
        for q in range(n):
            i, m = len(self.v), [x, y]; m[k] += L * ((q + .5) / n - .5); h = [sx / 2, sy / 2]; h[k] = L / n / 2
            self.v += [(m[0] + a * h[0], m[1] + b * h[1], z + d * sz / 2) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; self.c += [c] * 8; self.f += [(i + a, i + b, i + e, i + d) for a, b, e, d in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]

    def lathe(self, x, y, z, rings, cols, seg=16, k=1.):
        """Turned or facetted piece from (z, r) rings; seg 4 makes a square block with half side r."""
        i, c = len(self.v), self.col(cols); a0, f = (math.pi / 4, 2 ** .5) if seg == 4 else (math.pi / seg, 1); n = len(rings); c = [q * k for q in c]
        for h, r in rings:
            for s in range(seg): a = a0 + PI2 * s / seg; self.v.append((x + r * f * math.cos(a), y + r * f * math.sin(a), z + h)); self.c.append(c)
        for j in range(n - 1): self.f += [(i + j * seg + s, i + j * seg + (s + 1) % seg, i + j * seg + seg + (s + 1) % seg, i + j * seg + seg + s) for s in range(seg)]
        self.f += [tuple(range(i, i + seg))[::-1], tuple(range(i + (n - 1) * seg, i + n * seg))]

    def rod(self, a, b, r, cols, seg=6, k=1.):
        a, b = Vector(a), Vector(b); q = (b - a).to_track_quat('Z', 'Y').to_matrix(); i, c = len(self.v), [x * k for x in self.col(cols)]
        for p in (a, b):
            for s in range(seg): self.v.append(tuple(p + q @ Vector((r * math.cos(PI2 * s / seg), r * math.sin(PI2 * s / seg), 0)))); self.c.append(c)
        self.f += [(i + s, i + (s + 1) % seg, i + seg + (s + 1) % seg, i + seg + s) for s in range(seg)] + [tuple(range(i, i + seg))[::-1], tuple(range(i + seg, i + 2 * seg))]

    def ball(self, x, y, z, sx, sy, sz, cols, k=1., seg=8):
        i, c, n = len(self.v), [q * k for q in self.col(cols)], seg // 2
        for a in range(n + 1):
            for s in range(seg): t, g = math.pi * a / n, PI2 * s / seg; self.v.append((x + sx * math.sin(t) * math.cos(g), y + sy * math.sin(t) * math.sin(g), z + sz * math.cos(t))); self.c.append(c)
        for a in range(n): self.f += [(i + a * seg + s, i + a * seg + seg + s, i + a * seg + seg + (s + 1) % seg, i + a * seg + (s + 1) % seg) for s in range(seg)]

    def course(self, cx, cy, X, Y, prof, cols, seg=.34, deep=.10, faces='SENW', gap=.006, k=1.):
        """One moulded course round a rectangle (half sizes X, Y): prof lists (out, z) from the bottom up. Mitred corners, joints every seg."""
        n = len(prof)
        for s in faces:
            L = 2 * (X if s in 'SN' else Y); m = max(1, round(L / seg)); g = gap / L
            for b in range(m):
                i, c = len(self.v), [q * k for q in self.col(cols)]
                for t in (b / m + g * (b > 0), (b + 1) / m - g * (b < m - 1)):
                    for o, z in [*prof, (prof[-1][0] - deep, prof[-1][1]), (min(prof[0][0], prof[-1][0]) - deep, prof[0][1])]:
                        ax, ay = X + o, Y + o; self.v.append({'S': (cx - ax + 2 * ax * t, cy - ay, z), 'E': (cx + ax, cy - ay + 2 * ay * t, z), 'N': (cx + ax - 2 * ax * t, cy + ay, z), 'W': (cx - ax, cy + ay - 2 * ay * t, z)}[s]); self.c.append(c)
                q = n + 2; self.f += [(i + j, i + q + j, i + q + (j + 1) % q, i + (j + 1) % q) for j in range(q)] + [tuple(range(i, i + q)), tuple(range(i + q, i + 2 * q))[::-1]]

    def wall(self, cx, cy, X, Y, z0, z1, cols=SAND, bh=.13, bl=.30, faces='SE'):
        """Ashlar: squared blocks in level courses with staggered joints round a dark core."""
        box(2 * X - .10, 2 * Y - .10, z1 - z0 - .02, (cx, cy, (z0 + z1) / 2 - .01), mat('#5b4a3a', 1)); n = max(1, round((z1 - z0) / bh)); h = (z1 - z0) / n
        for s in faces:
            a = {'S': (cx - X, cy - Y + .045, cx + X, cy - Y + .045), 'E': (cx + X - .045, cy - Y, cx + X - .045, cy + Y), 'N': (cx + X, cy + Y - .045, cx - X, cy + Y - .045), 'W': (cx - X + .045, cy + Y, cx - X + .045, cy - Y)}[s]
            H.bricks(self, *a, z0, n, bl, h, .09, cols)


def P3(s, x, y):
    """Points on a wall: u along it, o out of it, v up. s is S (left face) or E (right face)."""
    return (lambda u, o, v: (x + u, y - o, v)) if s == 'S' else (lambda u, o, v: (x + o, y + u, v))


def flat(S, x0, x1, y0, y1, z, cols=GRAN, a=.30):
    """Paving of large slabs, cut to no exact size."""
    n = max(1, round((y1 - y0) / a))
    for j in range(n):
        x = x0
        while x < x1 - .02:
            w = min(rnd.uniform(.8, 1.5) * a, x1 - x); w = x1 - x if x1 - x - w < .10 else w; S.add(x + w / 2, y0 + (j + .5) * (y1 - y0) / n, z, w - .012, (y1 - y0) / n - .012, .03, cols); x += w


def yard(X, Y, z=.05, dirt='#b08a5c'):
    box(2 * X, 2 * Y, .03, (0, 0, .015), mat(dirt, 1, noise=.18, scale=5)); S = Stone(); S.course(0, 0, X + .02, Y + .02, [(0, 0), (0, z), (-.02, z + .015)], GRAN, .36, .10); return S


# ------------------------------------------------------------------ mouldings and carving
def round_(o, z, r, h, n=5): return [(o + r * math.sin(math.pi * i / n), z + h * i / n) for i in range(n + 1)]


def plinth(S, cx, cy, X, Y, z, h, cols=GRAN, frieze=False, teeth=True, top=True):
    """The moulded base of the age: a broad foot, a rounded roll, a recessed neck set with short posts, a projecting band. X, Y: half sizes at the top edge."""
    a, b, c, d = h * .30, h * .22, h * .26, h * .22; box(2 * X - .12, 2 * Y - .12, h - .02, (cx, cy, z + h / 2 - .01), mat('#6a6055', 1))
    S.course(cx, cy, X, Y, [(.07, z), (.07, z + a * .8), (.035, z + a)], cols, .42); S.course(cx, cy, X, Y, round_(-.01, z + a, .055, b), cols, .36, k=1.05)
    S.course(cx, cy, X, Y, [(-.035, z + a + b), (-.035, z + a + b + c)], cols, .40, k=.80); S.course(cx, cy, X, Y, [(.015, z + a + b + c), (.06, z + a + b + c + d * .35), (.06, z + h)], cols, .34, k=1.08)
    zc = z + a + b + c / 2
    for s, x, y, L in (('S', cx, cy - Y, X), ('E', cx + X, cy, Y)):
        p = P3(s, x, y)
        if frieze:
            n = max(1, round((2 * L - .1) / .27)); [walker(S, p, s, -L + .05 + (k + .5) * (2 * L - .1) / n, zc, c * .98) for k in range(n)]
        elif teeth:
            n = max(2, round(2 * L / .15))
            for k in range(n + 1): S.add(*p(-L + .02 + k * (2 * L - .04) / n, -.02, zc), *T2.side(s, .05, .05, c), cols)
    if top: flat(S, cx - X, cx + X, cy - Y, cy + Y, z + h - .012, cols)


def walker(S, p, s, u, z, h, cols=PALE):
    """A little elephant carved in a frieze, walking to the left."""
    b = lambda du, dv, ru, rv, k=1.: S.ball(*p(u + du * h, .0, z + dv * h), *(T2.side(s, ru * h, .045, rv * h)), cols, k)
    b(.08, .12, .42, .30); b(-.40, .20, .22, .24); b(-.26, .20, .10, .18, .72)
    for k in (-.16, .02, .24, .40): S.add(*p(u + k * h, .0, z - .28 * h), *T2.side(s, .13 * h, .05, .44 * h), cols)
    S.rod(p(u - .56 * h, .015, z + .16 * h), p(u - .62 * h, .015, z - .30 * h), .065 * h, cols)


def kudu(S, p, u, o, z, r, cols=PALE):
    """The horseshoe gable, shrunk to an ornament: a ring with a dark eye and a leaf on top."""
    V = [(math.cos(a) * r * (1 + .1 * math.sin(a)), math.sin(a) * r) for a in (math.radians(-38 + 256 * i / 10) for i in range(11))]
    for a, b in zip(V, V[1:]): S.rod(p(u + a[0], o, z + a[1]), p(u + b[0], o, z + b[1]), r * .30, cols, 5)
    S.rod(p(u, o, z + r), p(u, o, z + r * 1.75), r * .22, cols, 5); S.rod(p(u, o - .03, z), p(u, o + .004, z), r * .72, ['#2a1c12'], 10)


def eave(S, cx, cy, X, Y, z, out=.20, h=.13, cols=SAND, kud=.44, ribs=True, r=.045, seg=.34):
    """The rolled stone eave: a thick quarter-round lip over ribs like rafter ends, with small horseshoe arches along it. X, Y: the wall below; z: underside."""
    prof = [(out - .015, z - .035), (out, z - .01), (out - .01, z + h * .28), (out * .78, z + h * .62), (out * .45, z + h * .88), (0, z + h)]
    S.course(cx, cy, X, Y, prof[:3] + [(out * .86, z + h * .52)], PALE, seg, .08); S.course(cx, cy, X, Y, [(out * .84, z + h * .40)] + prof[3:], SLAB, seg, .06, k=1.12)
    for s, x, y, L in (('S', cx, cy - Y, X), ('E', cx + X, cy, Y)):
        p = P3(s, x, y)
        if ribs:
            n = max(2, round(2 * L / .13))
            for k in range(n + 1): S.add(*p(-L + k * 2 * L / n, out * .42, z - .015), *T2.side(s, .05, out * .84, .05), cols)
        if kud:
            n = max(1, round(2 * L / kud))
            for k in range(n): kudu(S, p, -L + (k + .5) * 2 * L / n, out * .84, z + h * .52, r)
    return z + h


def band(S, cx, cy, X, Y, z, h, o=.02, cols=PALE, teeth=.12):
    S.course(cx, cy, X, Y, [(o, z), (o, z + h)], cols, .36)
    for s, x, y, L in (('S', cx, cy - Y, X), ('E', cx + X, cy, Y)):
        p = P3(s, x, y); n = max(2, round(2 * L / teeth))
        for k in range(n): S.ball(*p(-L + (k + .5) * 2 * L / n, o, z + h / 2), *T2.side(s, .036, .022, h * .36), cols, .95)


def column(S, x, y, z0, z1, r=.065, arms='xy', cols=SAND):
    """Carved pillar: square foot, eight-sided shaft, square block, sixteen-sided neck, round cushion and a cross of brackets under the beam."""
    h = z1 - z0; f = h / 1.1; b = .075; q = lambda a, c, k, seg, w=1.: S.lathe(x, y, z0 + a, [(0, r * k), (c - a, r * k)], cols, seg, w)
    q(0, .05, 1.65, 4); q(.05, .27 * f, 1.18, 4, 1.05); S.lathe(x, y, z0 + .27 * f, [(0, r * 1.05), (.25 * f, r * 1.0)], cols, 8); q(.52 * f, .64 * f, 1.18, 4, 1.05); q(.64 * f, h - .27, .92, 16)
    S.lathe(x, y, z1 - .27, [(0, r * .85), (.02, r * 1.25), (.05, r * .95), (.07, r * 1.15), (.10, r * 1.5), (.135, r * 1.5), (.16, r * 1.0)], cols, 16, 1.06); S.lathe(x, y, z1 - .11, [(0, r * 1.55), (.035, r * 1.7)], cols, 4)
    for a in arms:
        for L, zz in ((r * 6.4, z1 - .022), (r * 4.4, z1 - .056)): S.add(x, y, zz, *((L, r * 1.7) if a == 'x' else (r * 1.7, L)), .044, cols)
    for s, u in (('S', x), ('E', y)):       # a medallion on each square block
        p = P3(s, x, y); S.rod(p(0, r * 1.1, z0 + .58 * f), p(0, r * 1.36, z0 + .58 * f), r * .72, PALE, 8); S.rod(p(0, r * 1.3, z0 + .58 * f), p(0, r * 1.5, z0 + .58 * f), r * .26, cols, 6)


def pilaster(S, p, s, u, z0, z1, w=.09, cols=SAND):
    """Half pillar on a wall."""
    a = lambda k, d, lo, hi: S.add(*p(u, d / 2 - .01, (lo + hi) / 2), *T2.side(s, w * k, d + .02, hi - lo), cols)
    a(1.5, .055, z0, z0 + .07); a(1, .04, z0 + .07, z1 - .15); a(1.35, .06, z1 - .15, z1 - .12); a(1, .04, z1 - .12, z1 - .08); a(1.7, .07, z1 - .08, z1 - .035); a(2.6, .055, z1 - .035, z1)


def screen(S, x, y, z, s, w=.30, h=.34, cols=PALE, top=True):
    """Window with a pierced stone screen in a moulded frame, under a small arch; z is its middle."""
    p = P3(s, x, y); box(*T2.side(s, w, .05, h), p(0, .005, z), DARK()); n, m = max(2, round(w / .085)), max(2, round(h / .085))
    for q in (-1, 1): S.add(*p(q * (w / 2 + .025), .02, z), *T2.side(s, .055, .09, h + .10), cols)
    S.add(*p(0, .02, z + h / 2 + .03), *T2.side(s, w + .18, .10, .055), cols); S.add(*p(0, .03, z - h / 2 - .03), *T2.side(s, w + .20, .13, .055), cols)
    for k in range(1, n): S.rod(p(-w / 2 + k * w / n, .036, z - h / 2), p(-w / 2 + k * w / n, .036, z + h / 2), .013, cols, 4)
    for k in range(1, m): S.rod(p(-w / 2, .038, z - h / 2 + k * h / m), p(w / 2, .038, z - h / 2 + k * h / m), .013, cols, 4)
    for a in range(n):
        for b in range(m):
            if (a + b) % 2: S.ball(*p(-w / 2 + (a + .5) * w / n, .034, z - h / 2 + (b + .5) * h / m), *T2.side(s, .021, .014, .021), cols, 1, 6)
    if top: kudu(S, p, 0, .06, z + h / 2 + .12, .055)


def door(S, x, y, z, s, w=.42, h=.98, leaf=True, cols=PALE, bands=2, sill=True):
    """Doorway: nested jambs, a heavy lintel with a small arch over it, a half-moon step, and one plank leaf standing open."""
    p = P3(s, x, y); box(*T2.side(s, w, .06, h), p(0, .005, z + h / 2), DARK())
    for k in range(bands):
        d = w / 2 + .03 + k * .062
        for q in (-1, 1): S.add(*p(q * d, .045 - k * .018, z + (h + .06 * k) / 2), *T2.side(s, .056, .10, h + .06 * k), cols if k % 2 == 0 else SAND)
        S.add(*p(0, .045 - k * .018, z + h + .028 + .058 * k), *T2.side(s, w + .12 + .124 * k, .10, .054), cols if k % 2 == 0 else SAND)
    for q in (-1, 1): S.lathe(*p(q * (w / 2 + .06), .075, z), [(0, .05), (.05, .055), (.09, .035), (.15, .05), (.19, .03)], cols, 10)
    kudu(S, p, 0, .07, z + h + .15, .055)
    if sill: S.lathe(*p(0, .06, z - .03), [(0, w * .52), (.05, w * .52)], GRAN, 20)
    if leaf:
        an, u0, c = 62, -w / 2 + .02, .036
        for k in range(4): a, b = u0 + math.cos(R(an)) * (.05 + k * .10) * .5, .05 + (.05 + k * .10) * math.sin(R(an)); box(*T2.side(s, .085, c, h * .95), p(a, b, z + h * .48), TEAK(), rot=(0, 0, -an if s == 'S' else an))
        for v in (.2, .52, .8): a, b = u0 + math.cos(R(an)) * .1, .05 + .2 * math.sin(R(an)); box(*T2.side(s, .40, .05, .04), p(a, b, z + h * v), GOLD(), rot=(0, 0, -an if s == 'S' else an))


# ------------------------------------------------------------------ roofs of stone
def slabs(S, cx, cy, ex, ey, rx, ry, z0, z1, rows=3, w=.24, cols=SLAB, log=.030, sides='SENW'):
    """Sloping roof of stone slabs with a stone log over every joint, as if it were timber. From eaves (half sizes ex, ey) up to rx, ry."""
    box(2 * rx + .1, 2 * ry + .1, z1 - z0, (cx, cy, (z0 + z1) / 2 - .06), mat('#5b4a3a', 1)) if rx > .1 and ry > .1 else None
    S.add(cx, cy, z1 + .035, 2 * rx + .09, 2 * ry + .09, .07, cols)
    for s in sides:
        e, r, E, RR = (ex, rx, ey, ry) if s in 'SN' else (ey, ry, ex, rx); g = 1 if s in 'SE' else -1; run_ = E - RR; L = math.hypot(run_, z1 - z0); nz, no = run_ / L, (z1 - z0) / L
        def at(u, q, l=0.):
            o = E + (RR - E) * q + no * l; z = z0 + (z1 - z0) * q + nz * l; return (cx + u, cy - g * o, z) if s in 'SN' else (cx + g * o, cy + u, z)
        lim = lambda q: e + (r - e) * q; n = max(2, round(2 * e / w)); us = [-e + 2 * e * k / n for k in range(n + 1)]
        for a, b in zip(us, us[1:]):
            for j in range(rows):
                q0, q1 = max(0, j / rows - .02 * (j > 0)), (j + 1) / rows; c0, c1 = lim(q0), lim(q1); P = [(max(-c0, min(c0, a)), q0), (max(-c0, min(c0, b)), q0), (max(-c1, min(c1, b)), q1), (max(-c1, min(c1, a)), q1)]
                if P[1][0] - P[0][0] < .02: continue
                i, c, t = len(self_v := S.v), S.col(cols, rnd.random() ** 3 * .22), .052; lift = .012 * (rows - 1 - j) + rnd.uniform(0, .008)
                self_v += [at(u, q, lift + (t if q == q0 else t * .7)) for u, q in P] + [at(u, q, -.01) for u, q in P]; S.c += [c] * 8; S.f += [(i, i + 1, i + 2, i + 3), (i + 4, i + 5, i + 1, i), (i + 5, i + 6, i + 2, i + 1), (i + 7, i + 4, i, i + 3), (i + 6, i + 7, i + 3, i + 2)]
        for u in us[1:-1]:
            q = 1 if abs(u) <= r else (e - abs(u)) / max(1e-6, e - r)
            if q > .12:
                m = max(1, round(q * rows * .8))
                for j in range(m): S.rod(at(u, q * j / m - (.03 if j == 0 else 0), .060), at(u, q * (j + 1) / m - .008, .060), log, cols, 7, 1.12)
        for sg in ((1,) if s != 'x' else ()):
            for j in range(rows): S.rod(at(sg * lim(j / rows), j / rows, .065), at(sg * lim((j + 1) / rows), (j + 1) / rows, .065), log * 1.35, cols, 7, 1.12)


def tiers(S, cx, cy, X, Y, z, n=4, h=.15, last=.18, cols=SAND, kud=True, k0=1.):
    """Stepped roof: slabs with rolled edges, one on the other, each smaller than the last."""
    for i in range(n):
        t = i / max(1, n - 1) * .999; x, y = X + (min(X, last) - X) * t, Y + (min(Y, last * Y / X if Y < X else last) - Y) * t; box(2 * x - .16, 2 * y - .16, h, (cx, cy, z + h / 2), mat('#5b4a3a', 1))
        S.course(cx, cy, x, y, [(-.05, z), (-.05, z + h * .32)], cols, .30, .08, k=.78); S.course(cx, cy, x, y, [(0, z + h * .32), (.035, z + h * .45), (.02, z + h * .72), (-.05, z + h)], cols, .30, .14, k=k0 * 1.04)
        S.add(cx, cy, z + h - .02, 2 * x - .24, 2 * y - .24, .05, cols) if y > .14 else S.add(cx, cy, z + h - .02, 2 * x - .06, 2 * y - .06, .05, cols)
        if kud:
            for s, a, b, L in (('S', cx, cy - y, x), ('E', cx + x, cy, y)):
                m = max(1, round(2 * L / .40)) if L > .16 else 1
                for j in range(m): kudu(S, P3(s, a, b), -L + (j + .5) * 2 * L / m, .035, z + h * .60, min(.042, h * .30))
        z += h
    return z


def dome(S, x, y, z, r, h, seg=4, cols=SAND, gold=True):
    """Small curved roof, four- or eight-sided, swelling out over its neck, with a gilded pot on top."""
    S.lathe(x, y, z, [(0, r * .86), (h * .12, r * .86)], cols, seg, .8); S.lathe(x, y, z + h * .12, [(0, r * 1.18), (h * .05, r * 1.22), (h * .14, r * 1.05), (h * .30, r * 1.0), (h * .50, r * .86), (h * .68, r * .58), (h * .80, r * .28)], cols, seg, 1.05)
    f, a0 = (2 ** .5, math.pi / 4) if seg == 4 else (1, math.pi / seg)
    for s in range(seg):
        a = a0 + PI2 * s / seg; Q = [(x + r * k * f * math.cos(a), y + r * k * f * math.sin(a), z + h * v) for k, v in ((1.22, .17), (1.05, .26), (1.0, .42), (.86, .62), (.58, .80), (.28, .92))]
        for p, q in zip(Q, Q[1:]): S.rod(p, q, r * .055, PALE, 5)
    if seg == 4: [kudu(S, P3(s, *c), 0, r * 1.04, z + h * .40, r * .30) for s, c in (('S', (x, y)), ('E', (x, y)))]
    S.lathe(x, y, z + h * .90, [(0, r * .42), (h * .05, r * .48), (h * .10, r * .30)], PALE, 12)
    if gold: finial(x, y, z + h * .99, r * .30)


def pavilion(S, x, y, z, r=.22, h=.56, top=.42, cols=SAND, seg=4, n=0):
    """Open turret on four short pillars, under a small curved or stepped roof."""
    for a in (-1, 1):
        for b in (-1, 1): S.lathe(x + a * r, y + b * r, z, [(0, .050), (.05, .050), (.06, .034), (h - .07, .032), (h - .06, .055), (h, .060)], cols, 8)
    S.course(x, y, r + .03, r + .03, [(0, z + h), (.075, z + h + .015), (.06, z + h + .055), (-.03, z + h + .09)], cols, .3, .20); S.add(x, y, z + h + .06, 2 * r, 2 * r, .05, cols)
    if n: finial(x, y, tiers(S, x, y, r + .04, r + .04, z + h + .09, n, top / n, .09, cols), .05)
    else: dome(S, x, y, z + h + .08, r * .98, top, seg, SLAB)


BARREL = [(1.13, 0), (1.15, .06), (1.0, .17), (1.0, .34), (.93, .58), (.75, .80), (.46, .94), (.16, 1.0)]      # half section of a stone wagon roof with a flared foot


def barrel(S, cx, cy, z, L, W, T, axis='x', cols=SAND, pots=3, ps=.06, seg=.26, gable=True):
    """Wagon roof of curved stones between ribs, with a great horseshoe arch at the end you see. L, W: half length and width; T: height."""
    at = (lambda a, b, v: (cx + a, cy + b, z + v)) if axis == 'x' else (lambda a, b, v: (cx - b, cy - a, z + v)); n = max(2, round(2 * L / seg)); B = [(b * W, v * T) for b, v in BARREL]; Q = B + [(-b, v) for b, v in B[::-1]]
    core = [(a * .95, v - .02) for a, v in Q]; m = len(core); mesh([at(s, a, v) for s in (-L + .03, L - .16) for a, v in core], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)] + [tuple(range(m)), tuple(range(m, 2 * m))], mat('#4a382a', 1), smooth=False)
    for k in range(n):
        a0, a1 = -L + 2 * L * k / n, -L + 2 * L * (k + 1) / n
        for (b0, v0), (b1, v1) in zip(Q, Q[1:]):
            i, c = len(S.v), S.col(cols, rnd.random() ** 3 * .2); S.v += [at(a, b * f, v * f) for f in (1, .93) for a, b, v in ((a0 + .004, b0, v0), (a1 - .004, b0, v0), (a1 - .004, b1, v1), (a0 + .004, b1, v1))]; S.c += [c] * 8
            S.f += [(i, i + 1, i + 2, i + 3), (i, i + 3, i + 7, i + 4), (i + 1, i + 5, i + 6, i + 2), (i, i + 4, i + 5, i + 1), (i + 3, i + 2, i + 6, i + 7)]
        if k:
            for p, q in zip(Q, Q[1:]): S.rod(at(a0, p[0] * 1.01, p[1] * 1.01), at(a0, q[0] * 1.01, q[1] * 1.01), .022, cols, 5, 1.1)
    for j in (3, 5):       # rolls running along the roof
        for q in (-1, 1): S.rod(at(-L, q * B[j][0] * 1.01, B[j][1] * 1.01), at(L, q * B[j][0] * 1.01, B[j][1] * 1.01), .026, cols, 6, .92)
    for k in range(max(2, round(2 * L / .11))): S.ball(*at(-L + .05 + k * .11, 0, T * 1.02), .05, .05, .035, PALE, 1, 6)
    for i in range(pots): finial(*at(-L + 2 * L * (i + .5) / pots, 0, T * 1.02), ps)
    if gable:
        A_ = H.hoop([(0, 1.10), (.13, 1.0), (.40, .92), (.72, .76), (.98, .50), (1.04, .28), (.96, .12), (1.10, .0)], W * 1.04, T, 26)
        for f, o, r, c in ((1.0, .03, .050, PALE), (.87, .0, .034, cols), (.74, -.03, .026, PALE)):
            for p, q in zip(A_, A_[1:]): S.rod(at(L + o, p[0] * f, p[1] * f), at(L + o, q[0] * f, q[1] * f), r * (W / .5) ** .5, c, 6)
        mesh([at(L - .10, 0, .02)] + [at(L - .10, a, v) for a, v in A_], [(0, i + 1, i + 2) for i in range(len(A_) - 1)], DARK(), smooth=False)
        S.add(*at(L - .02, 0, .04), *((.12, 1.9 * W) if axis == 'x' else (1.9 * W, .12)), .08, PALE)
        for a in (-.5, -.25, 0, .25, .5): S.rod(at(L - .05, a * W, .06), at(L - .05, a * W, T * (.80 - abs(a) * .55)), .020 * (W / .5) ** .5, cols, 6)
        S.rod(at(L - .05, -W * .66, T * .36), at(L - .05, W * .66, T * .36), .022, cols, 6); S.ball(*at(L + .05, 0, T * 1.14), .05, .05, .09, PALE, 1.05)


def merlons(S, a, b, z, cols=SAND, w=.19, h=.24, t=.10):
    """Parapet of close-set stones with rounded, pointed tops along a line."""
    a, b = Vector(a), Vector(b); L = (b - a).length; n = max(1, round(L / w)); d = (b - a) / L; o = Vector((d.y, -d.x)); W = L / n * .92
    shape = [(-.5, 0), (.5, 0), (.5, .52), (.40, .74), (.20, .90), (0, 1), (-.20, .90), (-.40, .74), (-.5, .52)]
    for k in range(n):
        c = a + d * (k + .5) * L / n; i, col = len(S.v), S.col(cols); q = len(shape); S.v += [(c.x + d.x * u * W + o.x * s * t / 2, c.y + d.y * u * W + o.y * s * t / 2, z + v * h) for s in (1, -1) for u, v in shape]; S.c += [col] * (2 * q)
        S.f += [tuple(range(i, i + q)), tuple(range(i + q, i + 2 * q))[::-1]] + [(i + (j + 1) % q, i + j, i + q + j, i + q + (j + 1) % q) for j in range(q)]


def seat(S, x0, y0, x1, y1, z, h=.30, cols=SAND):
    """Low wall with a stone seat whose back leans outward, as round an open hall."""
    a, b = Vector((x0, y0)), Vector((x1, y1)); L = (b - a).length; d = (b - a) / L; o = Vector((d.y, -d.x)); n = max(1, round(L / .30)); an = math.degrees(math.atan2(d.y, d.x))
    for k in range(n):
        c = a + d * (k + .5) * L / n; w = L / n - .008; S.add(c.x, c.y, z + h * .20, w, .10, h * .40, cols, an); S.add(c.x + o.x * .02, c.y + o.y * .02, z + h * .44, w, .18, h * .10, PALE, an)
        i, col = len(S.v), S.col(cols); e = d * w / 2; S.v += [(p.x, p.y, zz) for q in (-1, 1) for p, zz in ((c + e * q + o * .02, z + h * .48), (c + e * q + o * .06, z + h * .48), (c + e * q + o * .15, z + h), (c + e * q + o * .11, z + h))]; S.c += [col] * 8
        S.f += [(i, i + 1, i + 2, i + 3), (i + 7, i + 6, i + 5, i + 4), (i, i + 4, i + 5, i + 1), (i + 1, i + 5, i + 6, i + 2), (i + 2, i + 6, i + 7, i + 3), (i + 3, i + 7, i + 4, i)]
        for u in (-.33, 0, .33): m = c + d * w * u; S.rod((m.x + o.x * .066, m.y + o.y * .066, z + h * .52), (m.x + o.x * .155, m.y + o.y * .155, z + h * .97), .016, PALE, 5)


# ------------------------------------------------------------------ small things
def shell(cx, cy, X, Y, z0, z1, m=None):
    """Plastered wall as a fine grid, so that it breaks off raggedly in a fire."""
    n, k = 14, 10; ring = [(-X + 2 * X * i / n, -Y) for i in range(n)] + [(X, -Y + 2 * Y * i / n) for i in range(n)] + [(X - 2 * X * i / n, Y) for i in range(n)] + [(-X, Y - 2 * Y * i / n) for i in range(n)]; w = len(ring)
    V = [(cx + a, cy + b, z0 + (z1 - z0) * j / k) for j in range(k + 1) for a, b in ring]; mesh(V, [(j * w + i, j * w + (i + 1) % w, (j + 1) * w + (i + 1) % w, (j + 1) * w + i) for j in range(k) for i in range(w)] + [tuple(range(k * w, k * w + w))], m or LIME(), smooth=False)


def lamp(x, y, z=0., h=.62):
    """Standing brass oil lamp with small flames."""
    g = GOLD(); loft([(0, .10, .10), (.03, .09, .09), (.06, .03, .03), (h * .45, .022, .022), (h * .5, .045, .045), (h * .55, .02, .02), (h * .84, .02, .02), (h * .86, .09, .09), (h * .92, .10, .10), (h * .93, .03, .03), (h * 1.1, .035, .035), (h * 1.2, .006, .006)], g, None, (x, y, z), seg=12, sub=2)
    for k in range(5): a = PI2 * k / 5 + .3; ball(.022, mat('#ffe27a', .5), None, (x + .10 * math.cos(a), y + .10 * math.sin(a), z + h * .97), (1, 1, 1.8), seg=6)


def awning(a, b, m=None, sag=.07, n=10, striped=False):
    """Team cloth stretched between two parallel edges a = (p, q) and b = (p, q)."""
    a, b = [Vector(p) for p in a], [Vector(p) for p in b]; V = [a[0].lerp(a[1], i / n).lerp(b[0].lerp(b[1], i / n), j / n) - Vector((0, 0, sag * math.sin(math.pi * j / n) + .012 * math.sin(i * 1.9))) for i in range(n + 1) for j in range(n + 1)]
    for i in range(n): mesh([V[(i + d) * (n + 1) + j] for d in (0, 1) for j in range(n + 1)], [(j, j + 1, n + 2 + j, n + 1 + j) for j in range(n)], mat('#f3e6c4' if striped and i % 2 else TEAM, .8))


def stairs(S, x, y0, y1, w, h, n, cols=GRAN, sides=True):
    """Steps climbing towards +Y from y0 to y1, between side stones that end in a scroll."""
    d = (y1 - y0) / n
    for k in range(n): zz = h * (k + 1) / (n + .2); S.add(x, (y0 + k * d + y1) / 2, zz / 2, w, y1 - y0 - k * d, zz, cols); S.add(x, y0 + (k + .5) * d - .01, zz, w, d + .03, .03, PALE)
    if sides:
        for q in (-1, 1):
            u = x + q * (w / 2 + .07); i, c = len(S.v), S.col(cols); S.v += [(u + s * .06, y, z) for s in (-1, 1) for y, z in ((y0 - .05, 0), (y1, 0), (y1, h + .10), (y1 - .12, h + .10), (y0 + .06, .20), (y0 - .05, .16))]; S.c += [c] * 12
            S.f += [tuple(range(i, i + 6)), tuple(range(i + 6, i + 12))[::-1]] + [(i + (j + 1) % 6, i + j, i + 6 + j, i + 6 + (j + 1) % 6) for j in range(6)]
            S.rod((u - .08, y0 - .02, .13), (u + .08, y0 - .02, .13), .12, PALE, 12); S.rod((u - .09, y0 - .02, .13), (u + .09, y0 - .02, .13), .05, cols, 8, .75)


def curtain(x, y, z, w, h, s='S'):
    H.cloth(x, y, z, w, h, 'x' if s == 'S' else 'y', tail=.10, wave=.012)


# ------------------------------------------------------------------ houses
def house():
    """Courtyard house of the south: a white upper storey under a low tiled roof with a stone eave, a pillared veranda, and a wing beside the court."""
    S = yard(.95, .95); flat(S, -.93, .93, -.93, .0, .04, GRAN, .26); F = .20; x, y, X, Y = .0, .46, .88, .44; G, U = 1.16, .74; zf = F + .0
    plinth(S, 0, .30, .90, .60, .02, F); S.wall(x, y, X, Y, F, G, SAND)
    p = P3('S', x, y - Y); door(S, .30, y - Y, F, 'S', .38, .84); screen(S, X, y, F + .58, 'E', .28, .32); [pilaster(S, P3('E', X, y), 'E', u, F, G, .08) for u in (-Y + .06, Y - .06)]
    for u in (-.84, .0, .60, .84)[1:]: column(S, u, -.22, F, G - .06, .052, 'x')
    S.add(.42, -.22, G - .02, 1.04, .11, .09, SAND); S.add(.84, -.06, G - .02, .11, .42, .09, SAND)
    slabs(S, .42, .0, .60, .36, .50, .06, G - .03, G + .16, 1, .20, sides='SE')      # lean-to of slabs over the veranda
    # wing on the left of the court, flat roofed
    wx, wy, WX, WY = -.56, -.28, .34, .60; plinth(S, wx, wy, WX, WY, .02, F, top=False); S.wall(wx, wy, WX, WY, F, 1.0, SAND); screen(S, wx, wy - WY, .66, 'S', .28, .32); door(S, wx + WX, wy + .06, F, 'E', .30, .70, leaf=False, bands=1, sill=False)
    z = eave(S, wx, wy, WX, WY, 1.0, .13, .10, kud=.34, r=.04); flat(S, wx - WX, wx + WX, wy - WY, wy + WY, z, SLAB, .24); merlons(S, (wx - WX, wy - WY + .03), (wx + WX, wy - WY + .03), z + .01, w=.17, h=.17, t=.07); merlons(S, (wx + WX - .03, wy - WY), (wx + WX - .03, wy + WY - .05), z + .01, w=.17, h=.17, t=.07)
    # upper storey
    band(S, x, y, X, Y, G, .09); z = G + .09; ux, uy = .80, .38; shell(x, y, ux, uy, z, z + U); box(2 * ux + .02, 2 * uy + .02, .12, (x, y, z + .06), KAVI()); box(2 * ux + .015, 2 * uy + .015, .035, (x, y, z + U - .12), KAVI())
    for u in (-.50, .0, .50): screen(S, x + u, y - uy, z + .42, 'S', .22, .30, top=False)
    for u in (-.16, .20)[:1]: screen(S, x + ux, y + u + .16, z + .42, 'E', .24, .32)
    for u in (-ux + .04, ux - .04): pilaster(S, P3('S', x, y - uy), 'S', u, z, z + U, .06)
    for u in (-uy + .04, uy - .04): pilaster(S, P3('E', x + ux, y), 'E', u, z, z + U, .06)
    zz = eave(S, x, y, ux, uy, z + U, .17, .10, kud=.40, r=.042)
    T2.hip(x, y, ux + .10, uy + .10, .52, zz - .03, zz + .50, 5, small=True); [finial(x + u, y, zz + .52, .055) for u in (-.50, 0, .50)]
    # court: low wall, round well, pots, washing in the owner's colour
    for a, b in (((.92, -.82), (.92, -.36)), ((.42, -.90), (.84, -.90))): H.bricks(S, *a, *b, .04, 2, .24, .13, .10, SAND); S.add((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .32, abs(b[0] - a[0]) + .13, abs(b[1] - a[1]) + .13, .045, PALE)
    S.add(.92, -.90, .19, .17, .17, .34, SAND); S.lathe(.92, -.90, .36, [(0, .10), (.03, .11), (.06, .07), (.12, .08), (.18, .01)], PALE, 12)
    S.lathe(.40, -.60, .04, [(0, .17), (.05, .17), (.06, .15), (.18, .15), (.19, .18), (.23, .18)], GRAN, 14); S.rod((.40, -.60, .26), (.40, -.60, .275), .13, ['#22485a'], 14)
    D.pot(.70, -.66, .9, '#a8502c'); D.pot(.06, -.78, .75, '#8f4526'); lamp(.74, -.34, .20, .46); curtain(-.02 + .02, -.30, G - .10, .30, .46); D.flag(-.86, -.93, 2.1, .42, .28); S.done()


def house2():
    """Stone town house: benches on each side of the door, sloping slabs with stone logs over the joints, and a raised room that lets in light."""
    S = yard(.95, .95); F = .26; x, y, X, Y, G = 0, .12, .80, .70, 1.20; plinth(S, 0, .04, .86, .84, .02, F, GRAN)
    S.wall(x, y, X, Y, F, G, SAND); door(S, 0, y - Y, F, 'S', .38, .80); stairs(S, 0, -1.0, -.80, .44, F, 2, sides=False)
    for q in (-1, 1): S.add(q * .52, y - Y - .10, F + .10, .50, .22, .20, GRAN); S.add(q * .52, y - Y - .11, F + .21, .54, .26, .04, PALE); screen(S, q * .50, y - Y, F + .60, 'S', .28, .32, top=False)
    for u in (-.78, -.30, .30, .78): column(S, u, -.74, F, G - .06, .050, 'x')
    for u in (-.60, 0, .60): pilaster(S, P3('E', X, y), 'E', u, F, G, .08)
    for u in (-.30, .30): screen(S, X, y + u, F + .54, 'E', .26, .34)
    S.add(0, -.74, G - .02, 1.76, .11, .09, SAND); band(S, x, y, X, Y, G - .07, .08)
    slabs(S, 0, .06, 1.02, .98, .52, .46, G - .02, G + .34, 3, .22); z = G + .30; cx, cy, a, b, U = 0, .08, .50, .44, .52
    shell(cx, cy, a, b, z, z + U); S.course(cx, cy, a, b, [(.03, z), (.03, z + .09), (0, z + .12)], SAND, .3); 
    for u in (-.25, .25): screen(S, cx + u, cy - b, z + .32, 'S', .22, .20, top=False)
    for u in (-.20, .20): screen(S, cx + a, cy + u, z + .32, 'E', .20, .20, top=False)
    for u in (-a + .04, 0, a - .04): pilaster(S, P3('S', cx, cy - b), 'S', u, z + .1, z + U, .06)
    for u in (-b + .04, 0, b - .04): pilaster(S, P3('E', cx + a, cy), 'E', u, z + .1, z + U, .06)
    zz = eave(S, cx, cy, a, b, z + U, .14, .09, kud=.34, r=.036); slabs(S, cx, cy, a + .06, b + .06, .16, .10, zz - .03, zz + .22, 2, .20); finial(cx, cy, zz + .22, .075)
    curtain(-.54, -.81, G - .10, .34, .44); curtain(.54, -.81, G - .10, .34, .44); D.pot(-.82, -.86, .8, '#a8502c'); D.basket(.62, -.90, .11, .12, '#e8c04c'); lamp(.30, -.88, .04, .5); S.done()


def house3():
    """Merchant's house of the west: honey sandstone, a balcony on brackets under its own stepped roof, and a terrace with rounded battlements."""
    S = yard(.95, .95); flat(S, -.93, .93, -.93, -.4, .04, GRAN, .26); F = .18; x, y, X, Y, G, U = -.02, .20, .80, .68, 1.14, .92; plinth(S, x, y, X + .03, Y + .03, .02, F, SAND)
    S.wall(x, y, X, Y, F, G, SAND); band(S, x, y, X, Y, G, .10); z = G + .10; S.wall(x, y, X - .03, Y - .03, z, z + U, PALE + SAND[2:3], .12, .28)
    door(S, x - .28, y - Y, F, 'S', .40, .80); box(.62, .06, .62, (x + .42, y - Y - .005, F + .50), DARK())        # open shop front with its counter
    S.add(x + .42, y - Y - .10, F + .20, .68, .24, .06, PALE); S.add(x + .42, y - Y - .08, F + .08, .60, .16, .20, SAND); [D.heap(x + .24 + k * .18, y - Y - .12, .08, .08, (c, c), 26, .022, F + .23) for k, c in enumerate(('#e8b02c', '#c8331f', '#7d9a32'))]
    for k in range(4): rod((x + .20 + k * .15, y - Y - .03, F + .56), (x + .20 + k * .15, y - Y - .03, F + .78), .045, mat((TEAM, '#e4d3a8', '#3d7f86', TEAM)[k], .85), seg=8)
    awning(((x + .06, y - Y, G - .04), (x + .80, y - Y, G - .04)), ((x + .06, y - Y - .36, G - .22), (x + .80, y - Y - .36, G - .22)), sag=.02, striped=True)
    for u in (x + .07, x + .79): S.rod((u, y - Y - .35, .04), (u, y - Y - .35, G - .22), .024, PALE, 6)
    screen(S, x + X, y - .26, F + .56, 'E', .28, .34); screen(S, x + X, y + .30, F + .56, 'E', .28, .34); [pilaster(S, P3('E', x + X, y), 'E', u, F, G, .08) for u in (-Y + .06, .02, Y - .06)]
    # balconies on brackets, one on each street side
    for s, bx, by, w in (('S', x - .05, y - Y + .03, .40), ('E', x + X - .03, y - .02, .32)):
        p = P3(s, bx, by)
        for u in (-w + .06, 0, w - .06):
            for a, h_, o in ((.10, .10, .05), (.18, .08, .09), (.26, .07, .13)): S.add(*p(u, o, z - .20 + (a - .10) * .9), *T2.side(s, .08, a, h_), SAND)
        q = p(0, .14, z + .0); S.add(*q, *T2.side(s, 2 * w + .06, .32, .06), PALE); c = [p(-w, .27, 0), p(w, .27, 0), p(-w, .02, 0), p(w, .02, 0)]
        if s == 'S': seat(S, c[0][0], c[0][1], c[1][0], c[1][1], z + .03, .28); seat(S, c[1][0], c[1][1], c[3][0], c[3][1], z + .03, .28)
        else: seat(S, c[0][0], c[0][1], c[1][0], c[1][1], z + .03, .28); seat(S, c[2][0], c[2][1], c[0][0], c[0][1], z + .03, .28)
        box(*T2.side(s, 2 * w - .12, .05, .58), p(0, .0, z + .34), DARK())
        for u in (-w + .02, w - .02): S.lathe(*p(u, .25, z + .03), [(0, .045), (.20, .045), (.22, .032), (.52, .030), (.54, .050), (.60, .055)], SAND, 8)
        curtain(*p(0, .04, z + .60), .26, .42, s); m = p(0, .13, 0); hx, hy = (w, .15) if s == 'S' else (.15, w); S.course(m[0], m[1], hx, hy, [(.02, z + .63), (.09, z + .645), (.07, z + .69), (0, z + .73)], SAND, .3, .12); S.add(m[0], m[1], z + .69, 2 * hx, 2 * hy, .05, SAND)
        finial(m[0], m[1], tiers(S, m[0], m[1], hx + .02, hy + .02, z + .73, 3, .10, .10), .05)
    for u in (.60,): screen(S, x + u, y - Y + .03, z + .46, 'S', .22, .34)
    screen(S, x - .61, y - Y + .03, z + .46, 'S', .20, .34); screen(S, x + X - .03, y + .48, z + .46, 'E', .20, .34)
    zz = eave(S, x, y, X - .03, Y - .03, z + U, .15, .10, kud=.40, r=.04); flat(S, x - X, x + X, y - Y, y + Y, zz, SLAB, .28); X1, Y1 = X - .05, Y - .05
    merlons(S, (x - X1, y - Y1), (x + X1, y - Y1), zz + .01, w=.18, h=.20, t=.08); merlons(S, (x + X1, y - Y1), (x + X1, y + Y1), zz + .01, w=.18, h=.20, t=.08)
    pavilion(S, x - .34, y + .24, zz, .23, .44, .38, SAND); D.pot(.10, .20, .9, '#a8502c', zz + .02); D.pot(-.84, -.72, .9, '#8f4526'); D.basket(.70, -.84, .11, .13, '#d8472e'); S.done()


# ------------------------------------------------------------------ the palace
def town():
    """Stone palace: a carved plinth with a row of elephants, an open hall of pillars, corner turrets, and an upper storey under a wagon roof."""
    X, GX, GY = H.hallsize(1.70, 1.94); wide = X > 1.9; S = yard(GX, GY, .06); F = .60; Y0, Y1 = -.86, 1.72; cy, Y = (Y0 + Y1) / 2, (Y1 - Y0) / 2; flat(S, .02 - GX, GX - .02, .02 - GY, Y0, .05, GRAN, .32)
    plinth(S, 0, cy, X + .06, Y + .06, .04, F - .04, GRAN, frieze=True); HH = 1.20; top = F + HH
    # inner walls, then the ring of pillars
    wx, wy0 = 1.18, -.14; hy = (Y1 - wy0) / 2; hc = wy0 + hy; S.wall(0, hc, wx, hy, F, top, SAND)
    door(S, 0, wy0, F, 'S', .56, .96, leaf=False, bands=3); [curtain(q * .15, wy0 - .06, F + .94, .24, .70) for q in (-1, 1)]
    for u in (-.78, .78): screen(S, u, wy0, F + .60, 'S', .34, .44)
    for u in (-.60, .0, .60): screen(S, wx, hc + u, F + .60, 'E', .30, .44)
    for u in (-1.1, -.46, .46, 1.1): pilaster(S, P3('S', 0, wy0), 'S', u, F, top, .09)
    cx_ = X - .12; xs = sorted({-cx_, -1.58, -1.06, -.54, .54, 1.06, 1.58, cx_}); ys = [Y0 + .12 + k * (2 * Y - .24) / 5 for k in range(6)]
    for u in xs: column(S, u, Y0 + .12, F, top - .05, .066)
    for v in ys[1:]: column(S, cx_, v, F, top - .05, .066)
    S.add(0, Y0 + .12, top, 2 * X - .1, .14, .10, SAND); S.add(cx_, cy, top, .14, 2 * Y - .1, .10, SAND); S.add(-cx_, cy, top, .14, 2 * Y - .1, .10, SAND)
    for a, b in ((-cx_, -.60), (.60, cx_)): seat(S, a, Y0 + .05, b, Y0 + .05, F, .30)
    seat(S, X - .05, Y0 + .10, X - .05, Y1, F, .30)
    T = eave(S, 0, cy, X, Y, top + .05, .24, .16, kud=.42, r=.055); flat(S, -X, X, Y0, Y1, T, SLAB, .32)
    # parapet, corner turrets, upper storey
    tx, ty = X - .10, Y - .10; S.course(0, cy, tx, ty, [(0, T), (0, T + .05), (.03, T + .06), (.03, T + .09)], SAND, .34)
    merlons(S, (-tx + .5, cy - ty), (tx - .5, cy - ty), T + .08, w=.20, h=.20, t=.09); merlons(S, (tx, cy - ty + .5), (tx, cy + ty - .5), T + .08, w=.20, h=.20, t=.09)
    for px, py in ((-tx + .24, cy - ty + .24), (tx - .24, cy - ty + .24), (tx - .24, cy + ty - .24)): pr = .06 if wide else 0; px -= math.copysign(pr, px); py += pr * (1 if py < cy else -1); S.course(px, py, .27 + pr, .27 + pr, [(0, T), (0, T + .10), (.02, T + .13)], PALE, .27); S.add(px, py, T + .115, .56 + 2 * pr, .56 + 2 * pr, .04, SLAB); pavilion(S, px, py, T + .13, .21 + pr, .50 + pr, .48 + pr, SAND)      # in the wide hall the corner turrets are its wings: larger, and further out
    rx, ry, U, uc = .98, .62, .86, cy + .20; plinth(S, 0, uc, rx + .02, ry + .02, T, .20, SAND, top=False); z = T + .18; shell(0, uc, rx, ry, z, z + U); box(2 * rx + .02, 2 * ry + .02, .10, (0, uc, z + .06), KAVI())
    for u in (-.94, -.66, -.22, .22, .66, .94): pilaster(S, P3('S', 0, uc - ry), 'S', u, z, z + U, .075)
    for u in (-.58, .0, .58): pilaster(S, P3('E', rx, uc), 'E', u, z, z + U, .075)
    for u in (-.44, .44): screen(S, u, uc - ry, z + .42, 'S', .22, .36)
    for u in (-.29, .29): screen(S, rx, uc + u, z + .42, 'E', .20, .36)
    box(.28, .05, .66, (0, uc - ry - .003, z + .33), DARK()); curtain(0, uc - ry - .05, z + .70, .28, .50)
    E_ = eave(S, 0, uc, rx, ry, z + U, .18, .12, kud=.40, r=.046); zz = E_
    for k, (a, b) in enumerate(((rx - .06, ry - .05), (rx - .20, ry - .15))): zz = tiers(S, 0, uc, a, b, zz, 1, .17, a)
    barrel(S, 0, uc, zz, rx - .22, .43, .62, 'x', SLAB, 5, .075)
    # porch over the stairs, its arch facing the street
    pz = T + .02; S.course(0, Y0 + .06, .44, .20, [(0, pz), (0, pz + .06), (.05, pz + .09), (.05, pz + .13)], PALE, .3); S.add(0, Y0 + .06, pz + .06, .86, .38, .12, SAND); barrel(S, 0, Y0 + .08, pz + .12, .24, .38, .48, 'y', SLAB, 1, .06)
    SW, EX = (1.14, 1.38) if wide else (.92, 1.18); stairs(S, 0, -1.78, Y0 - .06, SW, F, 6)
    for q in (-1, 1):
        S.course(q * EX, -1.46, .24, .34, [(.04, .04), (.04, .12), (0, .15), (0, .24), (.05, .27), (.05, .32)], GRAN, .4); S.add(q * EX, -1.46, .20, .46, .66, .22, GRAN); H.elephant(q * EX, -1.44, .32, .62, mat('#b8aa98', .8, noise=.14, scale=8))
        lamp(q * (SW / 2 + .28), -1.72, .05, .62); bx = q * min(X + .06, GX - .18); by = .20 - GY; column(S, bx, by, .05, 1.70, .070, '', GRAN); S.lathe(bx, by, 1.70, [(0, .14), (.05, .15), (.07, .09)], PALE, 12); bud(bx, by, 1.77, .10); H.cloth(bx, by - .12, 1.46, .34, .80, tail=.16)
    for u in (-.05, .75): H.cloth(X + .30, u, F + .24, .28, .40, 'y', tail=.12)
    S.done()


# ------------------------------------------------------------------ stores and defence
def storehouse():
    """Royal granary: thick stone walls raised on a vented plinth under a long wagon roof, with a small lime-washed bin in front."""
    S = yard(.95, .95); flat(S, -.93, .93, -.93, -.06, .04, GRAN, .26); x, y, X, Y, F, G = -.02, .36, .82, .48, .30, 1.10; plinth(S, x, y, X + .04, Y + .04, .02, F, GRAN, teeth=False); S.wall(x, y, X, Y, F, G, SAND, .16, .34)
    for s, a, b, L, us in (('S', x, y - Y - .02, X, (-.68, -.42, .42, .68)), ('E', x + X + .02, y, Y, (-.26, .26))):       # vents in the plinth keep the grain dry
        for u in us: box(*T2.side(s, .14, .05, .06), P3(s, a, b)(u, .02, .19), DARK())
    door(S, x, y - Y, F, 'S', .38, .66); stairs(S, x, -.52, y - Y - .08, .50, F, 3)
    for u in (-X + .06, -.42, .42, X - .06): pilaster(S, P3('S', x, y - Y), 'S', u, F, G, .10)
    for u in (-Y + .06, 0, Y - .06): pilaster(S, P3('E', x + X, y), 'E', u, F, G, .10)
    for u in (-.60, .60):
        for k in range(2): S.add(x + u, y - Y - .02, .72 + k * .12, .20, .07, .035, PALE); box(.18, .05, .05, (x + u, y - Y - .01, .78 + k * .12), DARK())
    for u in (-.22, .22): box(.05, .18, .10, (x + X + .01, y + u, .82), DARK()); S.add(x + X + .02, y + u, .75, .07, .24, .035, PALE)
    z = eave(S, x, y, X, Y, G, .15, .11, kud=.42, r=.042); barrel(S, x, y, z - .02, X - .02, Y - .02, .66, 'x', SLAB, 3, .06, .24)
    loft([(0, .27, .27), (.06, .27, .27), (.08, .23, .23), (.46, .22, .22)], LIME(), None, (.62, -.60, .03), seg=24, sub=2); loft([(0, .28, .28), (.12, .275, .275)], KAVI(), None, (.62, -.60, .03), seg=24, sub=1); dome(S, .62, -.60, .47, .22, .30, 12, SLAB); box(.14, .06, .16, (.60, -.82, .30), TEAK())
    for a, b, c, k in ((-.62, -.46, .05, 8), (-.62, -.66, .05, -6), (-.60, -.56, .165, 14)): M.sack(a, b, c, k, .95, tone=k % 3)
    M.sack(-.26, -.78, .05, 0, .8, False, 1); D.basket(.10, -.84, .11, .13, '#e8c04c'); D.pot(.30, -.86, .7, '#8f4526'); D.flag(-.88, -.88, 1.8, .40, .28); S.done()


def ring(S, z, r0, r1, h, cols=SAND, bl=.24, d=.10, seg=None, k=0):
    """Course of blocks in a circle, r0 at the bottom and r1 at the top."""
    n = seg or round(PI2 * r0 / bl)
    for i in range(n):
        a0, a1 = PI2 * (i + .5 * (k % 2) + .02) / n, PI2 * (i + .5 * (k % 2) + .98) / n; m = (a0 + a1) / 2; q, c = len(S.v), S.col(cols); S.v += [((r - e) * math.cos(a), (r - e) * math.sin(a), zz) for e in (0, d) for r, zz in ((r0, z), (r1, z + h - .008)) for a in (a0, m, a1)]; S.c += [c] * 12
        S.f += [(q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4), (q + 3, q + 4, q + 10, q + 9), (q + 4, q + 5, q + 11, q + 10), (q, q + 3, q + 9, q + 6), (q + 2, q + 8, q + 11, q + 5), (q, q + 6, q + 7, q + 1), (q + 1, q + 7, q + 8, q + 2)]


def tower():
    """Round watch bastion of dressed stone: battered foot, a carved band, rounded battlements on brackets, and an open pavilion for the lookout."""
    S = yard(.88, .88); T = 2.30; r = lambda z: .74 - .20 * min(1, z / 1.5) ** .7; n = 17; h = (T - .20) / n; loft([(0, .60, .60), (.8, .50, .50), (T, .45, .45)], mat('#5b4a3a', 1), None, (0, 0, .05), seg=20, sub=2)
    ring(S, .05, .82, .82, .09, GRAN, .3); ring(S, .14, .78, .76, .07, GRAN, .3)
    for k in range(n): z = .20 + k * h; ring(S, z, r(z) + .0, r(z + h), h, GRAN if k < 5 else SAND, .25, .09, 16, k)
    for z, w in ((.20 + 5 * h, .035), (1.55, .03)): S.lathe(0, 0, z - .03, [(0, r(z) + w), (.03, r(z) + w + .02), (.07, r(z) + w)], PALE, 28)
    for k in range(28): a = PI2 * k / 28; S.ball((r(1.6) + .02) * math.cos(a), (r(1.6) + .02) * math.sin(a), 1.66, .035, .035, .045, PALE, .95)
    door(S, 0, -.66, .16, 'S', .34, .70)
    for a, z in ((-90, 1.28), (0, 1.02), (-45, 1.20), (-90, 1.92), (0, 1.92), (-45, 1.92)):      # arrow slits
        c, s_ = math.cos(R(a)), math.sin(R(a)); q = r(z); box(.06, .07, .24, (q * c, q * s_, z), DARK(), rot=(0, 0, a)); [S.add((q + .01) * c - e * s_ * .06, (q + .01) * s_ + e * c * .06, z, .06, .045, .30, PALE, a) for e in (-1, 1)]
    for k in range(24):       # brackets under the gallery
        a = PI2 * k / 24; c, s_ = math.cos(a), math.sin(a)
        for j, q in enumerate((.56, .62, .69)): S.add(q * c, q * s_, T - .22 + j * .075, .14, .075, .07, SAND, math.degrees(a))
    S.lathe(0, 0, T, [(0, .78), (.03, .82), (.08, .80)], PALE, 32); S.lathe(0, 0, T + .06, [(0, .76), (.03, .76)], SLAB, 28); z = T + .08; m = 18
    P = [(.76 * math.cos(PI2 * k / m), .76 * math.sin(PI2 * k / m)) for k in range(m)]
    for k in range(m): merlons(S, P[k], P[(k + 1) % m], z, w=.3, h=.30, t=.09)
    for k in range(m): a = PI2 * (k + .5) / m; box(.03, .05, .09, (.795 * math.cos(a), .795 * math.sin(a), z + .12), DARK(), rot=(0, 0, math.degrees(a)))
    # lookout pavilion
    for a in (-1, 1):
        for b in (-1, 1): column(S, a * .34, b * .34, z, z + .80, .046, 'xy')
    S.add(0, 0, z + .82, .84, .84, .06, SAND); q = eave(S, 0, 0, .40, .40, z + .84, .20, .11, kud=.40, r=.042); q = tiers(S, 0, 0, .44, .44, q, 3, .13, .20, SLAB); dome(S, 0, 0, q, .20, .30, 8, SLAB)
    M.shield((-.30, -.80, z + .02), .15); M.shield((.30, -.80, z + .02), .15); H.cloth(0, -.86, T - .02, .40, .92, tail=.18); H.cloth(.87, 0, T - .02, .40, .92, 'y', tail=.18)
    for k in range(3): M.spear(.80, .30 - k * .11, .02, 1.05, None, (-.10, 0))
    D.pot(-.76, -.74, .8, '#a8502c'); S.done()


# ------------------------------------------------------------------ the army
def club(S, x, y, z, h, r=.075):
    """Stone-headed training club standing on its head."""
    S.ball(x, y, z + r, r, r, r, GRAN); rod((x, y, z + r), (x, y, z + h), .018, TEAK(), seg=6); ball(.028, GOLD(), None, (x, y, z + h), seg=8)


def barracks():
    """Training hall: a long pillared hall under two steps of stone slab roof, open to a yard with a wrestling pit, clubs, lifting stones and spears."""
    S = yard(1.45, 1.45); flat(S, -1.42, 1.42, -1.42, .02, .035, GRAN, .30); x, y, X, Y, F, G = 0, .68, 1.30, .66, .26, 1.24; plinth(S, x, y, X, Y, .02, F, GRAN); wy = .30
    S.wall(x, y + wy / 2 + .05, X - .10, Y - wy / 2 - .08, F, F + .28, SAND); shell(x, y + wy / 2 + .05, X - .12, Y - wy / 2 - .10, F + .27, G + .02); box(2 * X - .23, 2 * (Y - wy / 2) - .19, .07, (x, y + wy / 2 + .05, F + .32), KAVI()); fy = y + wy / 2 + .05 - (Y - wy / 2 - .08)
    door(S, x, fy, F, 'S', .50, .84, leaf=False); [screen(S, x + u, fy, F + .54, 'S', .30, .36) for u in (-.78, .78)]; [curtain(x + q * .13, fy - .06, F + .82, .20, .56) for q in (-1, 1)]
    for u in (-.36, .02, .40): screen(S, x + X - .10, y + u + .10, F + .54, 'E', .22, .34, top=False)
    for u in (-1.20, -.72, -.30, .30, .72, 1.20): column(S, x + u, y - Y + .08, F, G - .05, .058, 'x')
    S.add(x, y - Y + .08, G, 2 * X - .06, .13, .10, SAND); S.add(x + X - .08, y, G, .12, 2 * Y - .1, .10, SAND)
    slabs(S, x, y, X + .20, Y + .22, X - .34, Y - .32, G + .02, G + .40, 3, .24); z = G + .38; a, b, U = X - .36, Y - .34, .34
    shell(x, y, a, b, z, z + U); S.course(x, y, a, b, [(.03, z), (.03, z + .07), (0, z + .10)], SAND, .3)
    for k in range(6): u = -a + .16 + k * (2 * a - .32) / 5; screen(S, x + u, y - b, z + .21, 'S', .16, .13, top=False)
    for u in (-.14, .14): screen(S, x + a, y + u, z + .21, 'E', .14, .13, top=False)
    zz = eave(S, x, y, a, b, z + U, .13, .09, kud=.36, r=.036); slabs(S, x, y, a + .08, b + .08, a - .26, .05, zz - .03, zz + .26, 2, .22)
    for k in range(3): finial(x + (k - 1) * (a - .28), y, zz + .28, .065)
    stairs(S, x, y - Y - .34, y - Y - .06, .64, F, 3)
    # wrestling pit of red earth with a stone rim, clubs and lifting stones
    S.course(.72, -.78, .50, .42, [(.05, .03), (.05, .11), (0, .13)], PALE, .28, .10); box(.98, .82, .04, (.72, -.78, .075), mat('#7a4128', 1, noise=.35, scale=7, bump=.6))
    for k in range(3): club(S, .02, -.46 - k * .20, .04, .54 - .05 * k)
    S.lathe(-.02, -1.16, .04, [(0, .13), (.10, .13)], GRAN, 14); S.lathe(-.28, -1.24, .04, [(0, .09), (.12, .09)], GRAN, 14, .9)
    M.spear_rack(-.86, -.66, 0, 7); M.banner(-1.24, -1.10, 1.9, .42, .80); M.dummy(.80, -.74, 10)
    for u in (-.50, .50): M.shield((x + u, y - Y - .02, G - .30), .13)
    for px, py in ((1.38, -1.38), (-1.38, -1.38)): S.lathe(px, py, .04, [(0, .10), (.30, .09), (.31, .12), (.37, .12), (.38, .06), (.44, .08), (.52, .01)], PALE, 8)
    lamp(-.42, y - Y + .02, F, .5); S.done()


def archery():
    """Archery ground: a gallery of pillars with a turret at its end, bows on the wall, and butts of straw before a battlemented wall."""
    S = yard(1.45, 1.45, .05); box(2.8, 2.8, .035, (0, 0, .02), mat('#b08a5c', 1, noise=.18, scale=5)); X0, X1, Y0, Y1, F, G = -1.36, .16, .30, 1.36, .22, 1.18; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2
    plinth(S, cx, cy, X, Y, .02, F, GRAN); S.wall(cx, Y1 - .05, X, .08, F, G, SAND); [column(S, X0 + .08 + k * (2 * X - .16) / 3, Y0 + .06, F, G - .05, .056, 'x') for k in range(4)]; column(S, X1 - .08, cy + .06, F, G - .05, .056, 'y')
    S.add(cx, Y0 + .06, G, 2 * X, .12, .10, SAND); S.add(X1 - .08, cy, G, .12, 2 * Y, .10, SAND); seat(S, X1 - .02, Y0 + .10, X1 - .02, Y1 - .1, F, .28)
    z = eave(S, cx, cy, X, Y, G + .05, .20, .13, kud=.40, r=.045); slabs(S, cx, cy, X + .02, Y + .02, X - .42, Y - .42, z - .04, z + .20, 2, .22); pavilion(S, cx, cy, z + .18, .24, .42, .44); [M.bow(X0 + .28 + k * .24, F + .22, .72, None, Y1 - .16) for k in range(5)]
    S.add(cx - .1, Y0 + .32, F + .30, 1.0, .28, .06, PALE); [S.add(cx - .1 + q * .38, Y0 + .32, F + .14, .10, .22, .26, SAND) for q in (-1, 1)]; [rod((cx - .5 + k * .16, Y0 + .20, F + .35), (cx - .42 + k * .16, Y0 + .44, F + .35), .012, mat('#c99b5e', .8), seg=5) for k in range(6)]
    # battlemented wall that stops the arrows
    S.wall(.80, 1.36, .56, .08, .04, .92, GRAN, .13, .28, 'S'); S.wall(1.38, .80, .08, .60, .04, .92, GRAN, .13, .28, 'SEW')
    S.course(.80, 1.36, .56, .08, [(.03, .92), (.03, .97)], PALE, .3); S.course(1.38, .80, .08, .60, [(.03, .92), (.03, .97)], PALE, .3); merlons(S, (.26, 1.36), (1.30, 1.36), .97); merlons(S, (1.38, .22), (1.38, 1.40), .97)
    M.target(.62, .90, .33, .60, 0, ((.1, .1, .1, .06), (-.3, -.1, -.05, .1), (.2, -.4, .08, .02))); M.target(1.08, .26, .33, .60, 12, ((0, .2, .1, .1), (.3, -.2, .1, 0)))
    J = M.turned((-.70, -.56, 0), (0, 0, 0)); M.trestle(1.0, .70, J, (.22, .62)); [M.bow(-.38 + k * .14, .04, .92, J, -.14) for k in range(6)]
    for q in (.30, .56):
        S.lathe(q, -.76, .03, [(0, .10), (.05, .10), (.06, .075), (.26, .095), (.34, .10)], SAND, 12); [rod((q + .04 * math.cos(a), -.76 + .04 * math.sin(a), .3), (q + .07 * math.cos(a), -.76 + .07 * math.sin(a), .60), .012, mat('#f3ead4', .8), seg=5) for a in range(6)]
    for k in range(5): S.add(-.9 + k * .45, -1.0 + .0 * k, .045, .36, .06, .02, PALE)       # the line the archers stand on
    P = [(-1.36, -1.36), (-.46, -1.36), (.46, -1.36), (1.36, -1.36), (1.36, -.50)]; [S.lathe(px, py, .04, [(0, .09), (.32, .08), (.33, .11), (.39, .11), (.40, .055), (.46, .075), (.53, .01)], PALE, 8) for px, py in P]
    for a, b in ((P[0], P[1]), (P[2], P[3]), (P[3], P[4])): S.rod((*a, .24), (*b, .24), .035, SAND, 8)
    M.banner(-1.18, -1.00, 1.9, .42, .80); [curtain(X0 + .08 + (k + .5) * (2 * X - .16) / 3, Y0 + .02, G - .08, .28, .42) for k in (0, 2)]; S.done()


def nag(col, x, y, turn, k=.88, head=0):
    b = A.horse.Beast('horse', col); b.show(-1); b.pose({}, neck=2 + head, head=-6); b.root.rotation_euler = (0, 0, R(turn)); b.root.location = (x, y, .08); b.root.scale = (k,) * 3; A.flee(b)


def stable():
    """Horse lines: a long shed of stone pillars with two horses at their mangers, a flat slab roof, and a stepped watering place."""
    S = yard(1.45, 1.45, .05); box(2.8, 2.8, .035, (0, 0, .02), mat('#b08a5c', 1, noise=.18, scale=5)); X0, X1, Y0, Y1, G = -1.36, 1.30, .22, 1.36, 1.38; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2
    S.course(cx, cy, X, Y, [(.05, .02), (.05, .10), (0, .12)], GRAN, .36, .12); flat(S, X0, X1, Y0, Y1, .10, GRAN, .28); S.wall(cx, Y1 - .06, X, .08, .10, G, SAND, .14, .32); S.wall(X1 - .06, cy + .10, .08, Y - .10, .10, G, SAND, .14, .32, 'SE'); [screen(S, X1 + .02, cy + u, .86, 'E', .26, .34) for u in (-.18, .36)]; [pilaster(S, P3('E', X1 + .02, cy), 'E', u, .10, G, .09) for u in (-.42, .10, .60)[:2]]
    n = 4; xs = [X0 + .08 + k * (2 * X - .16) / n for k in range(n + 1)]; mid = [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    for u in xs: column(S, u, Y0 + .06, .10, G - .05, .060, 'x')
    for u in xs[1:-1]: S.add(u, cy + .16, .44, .08, .74, .66, SAND); S.add(u, cy + .16, .79, .12, .78, .05, PALE)
    S.add(cx, Y0 + .06, G, 2 * X, .13, .10, SAND); S.add(X1 - .06, cy, G, .14, 2 * Y, .10, SAND)
    for k in range(n): S.add(mid[k], Y1 - .28, .40, xs[1] - xs[0] - .10, .26, .10, PALE)
    nag('#6b3519', mid[1] + .05, Y0 + .20, -106); nag('#d9d0c2', mid[3] - .02, Y0 + .16, -100, .86, 6); A.hay(mid[0], Y0 + .55, .24, .30, .66, 420, .10); curtain(mid[2], Y0 - .02, G - .10, .34, .44)
    z = eave(S, cx, cy, X, Y, G + .05, .22, .14, kud=.42, r=.048); slabs(S, cx, cy, X + .02, Y + .02, X - .46, Y - .42, z - .05, z + .24, 2, .24)
    a, b = X - .48, Y - .44; S.wall(cx, cy, a, b, z + .20, z + .38, SAND, .09, .22); [box(.14, .04, .10, (cx - a + .18 + k * (2 * a - .36) / 5, cy - b - .005, z + .32), DARK()) for k in range(6)]; q = tiers(S, cx, cy, a + .10, b + .08, z + .38, 2, .11, a - .14, SLAB); [finial(cx + u, cy, q, .06) for u in (-.6, 0, .6)]
    # stepped watering place, hay, hitching stones
    for k, (w, h) in enumerate(((.46, .16), (.36, .11))): S.course(-.50, -.62, w, w * .72, [(0, .02), (0, h), (-.02, h + .015)], PALE if k == 0 else GRAN, .26, .11)
    box(.56, .36, .03, (-.50, -.62, .06), A.WATER()); A.hay(.92, -.98, .30, .32, .44, 700); A.litter(-1.0, 1.0, -1.2, 0, 160)
    P = [(.36, -1.36), (1.36, -1.36), (1.36, -.62), (1.36, .0)]; [S.lathe(px, py, .04, [(0, .09), (.36, .08), (.37, .11), (.43, .11), (.44, .055), (.50, .075), (.57, .01)], PALE, 8) for px, py in P]
    for a_, b_ in zip(P, P[1:]): S.rod((*a_, .28), (*b_, .28), .036, SAND, 8)
    for u in (.10, .52): S.lathe(u, -.36, .03, [(0, .075), (.30, .065), (.38, .02)], GRAN, 10); H.ring(u, -.44, .24, .045, .010, GOLD(), 'y' if False else 'x')
    D.pot(-1.12, -.30, .9, '#a8502c'); M.banner(-1.18, -1.04, 1.9, .42, .80); S.done()


def elephantpen():
    """Elephant hall: a stone roof of palace height on heavy granite pillars, a battlemented yard, a gate of two tall posts, and a stepped tank."""
    S = yard(1.95, 1.95, .06); box(3.8, 3.8, .035, (0, 0, .02), mat('#b08a5c', 1, noise=.18, scale=5)); S.wall(0, 1.84, 1.90, .08, .04, 1.08, GRAN, .15, .34, 'S'); S.wall(-1.84, 0, .08, 1.84, .04, 1.08, GRAN, .15, .34, 'SE')
    S.course(0, 1.84, 1.90, .08, [(.03, 1.08), (.03, 1.14)], PALE, .36); S.course(-1.84, 0, .08, 1.84, [(.03, 1.08), (.03, 1.14)], PALE, .36); merlons(S, (-1.84, 1.84), (1.90, 1.84), 1.14, w=.24, h=.26); merlons(S, (-1.84, 1.84), (-1.84, -1.80), 1.14, w=.24, h=.26)
    X0, X1, Y0, Y1, G = -1.10, 1.58, .36, 1.64, 2.02; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2; S.course(cx, cy, X + .16, Y + .16, [(.04, .02), (.04, .09), (0, .11)], GRAN, .40, .14); flat(S, X0 - .16, X1 + .16, Y0 - .16, Y1 + .16, .09, GRAN, .32)
    for x in (X0, cx, X1):
        for y in (Y0, Y1): column(S, x, y, .10, G - .06, .105, 'xy', GRAN)
    for y in (Y0, Y1): S.add(cx, y, G, 2 * X + .5, .18, .13, SAND)
    for x in (X0, X1): S.add(x, cy, G, .18, 2 * Y + .4, .13, SAND)
    band(S, cx, cy, X + .10, Y + .10, G + .06, .10); z = eave(S, cx, cy, X + .10, Y + .10, G + .14, .26, .17, kud=.44, r=.058); slabs(S, cx, cy, X + .08, Y + .08, X - .42, Y - .30, z - .05, z + .30, 2, .26)
    a, b = X - .44, Y - .32; S.wall(cx, cy, a, b, z + .24, z + .46, SAND, .11, .24); [box(.16, .04, .12, (cx - a + .20 + k * (2 * a - .4) / 4, cy - b - .005, z + .38), DARK()) for k in range(5)]; [box(.04, .14, .12, (cx + a + .005, cy + u, z + .38), DARK()) for u in (-.15, .15)]
    q = tiers(S, cx, cy, a + .12, b + .10, z + .46, 3, .14, a - .30, SLAB); [finial(cx + u, cy, q, .08) for u in (-.36, 0, .36)]; [pavilion(S, cx + sx * (X - .10), cy - Y + .10, z + .06, .15, .34, .32) for sx in (-1, 1)]
    e = A.elephant.Beast('elephant', '#625a51'); e.show(-1); e.pose({'FL': (8, -4), 'RR': (-6, 0)}, neck=-4, tail=6, ear=10); e.root.rotation_euler = (0, 0, R(-112)); e.root.location = (.42, -.10, .01); A.flee(e)
    # thick posts and stone rails; gate posts with banners
    P = [(.10, -1.82), (.96, -1.82), (1.82, -1.82), (1.82, -.92), (1.82, 0), (1.82, .92), (1.82, 1.70)]; [S.lathe(*p, .04, [(0, .12), (.12, .12), (.13, .10), (.60, .095), (.61, .14), (.70, .14), (.71, .07), (.78, .10), (.88, .015)], GRAN, 8) for p in P]
    for c, d in zip(P, P[1:]):
        for z in (.26, .52): S.rod((*c, z), (*d, z), .055, SAND, 8)
    for x in (-1.50, -.20): column(S, x, -1.82, .04, 1.86, .105, 'x', GRAN); dome(S, x, -1.82, 1.86, .16, .32, 4, SLAB); H.cloth(x, -1.98, 1.50, .36, .86, tail=.16)
    S.add(-.85, -1.82, 1.60, 1.40, .14, .12, SAND); S.add(-.85, -1.82, 1.76, 1.56, .22, .06, PALE); [S.lathe(-1.15 + k * .30, -1.82, 1.79, [(0, .07), (.05, .08), (.10, .04), (.17, .01)], PALE, 10) for k in range(3)]; [kudu(S, P3('S', -.85, -1.90), -.36 + k * .36, .0, 1.60, .05) for k in range(3)]
    # stepped tank, fodder, tethering stones
    for k, (w, d, h) in enumerate(((.62, .46, .24), (.52, .36, .17))): S.course(1.04, -1.08, w, d, [(0, .02), (0, h), (-.015, h + .015)], (PALE, GRAN)[k], .28, .11)
    box(.84, .52, .03, (1.04, -1.08, .12), A.WATER()); green = ['#6d8f34', '#829f42', '#557629', '#98ad50']; A.hay(1.42, -.30, .26, .32, .44, 600, .01, green + ['#c9b04e'], '#43581f'); A.litter(.3, 1.6, -1.4, .1, 120, .03, green + A.HAY); A.hay(-1.40, 1.26, .30, .34, .60, 600)
    for u, v in ((-.92, -.50), (-1.32, -.06)): S.lathe(u, v, .03, [(0, .11), (.36, .10), (.37, .13), (.45, .13), (.50, .05)], GRAN, 8); tube(ringpts(.125, .125, .16, n=14, cx=u, cy=v), .018, mat('#4b4038', .5, .5), closed=True)
    D.pot(-1.56, .62, 1.3, '#a8502c'); D.pot(-1.58, .30, 1.0, '#8f4526'); S.done()


THINGS = {'town_a3': dict(fn=town, size=H.HALLTILES, up=330, side=310, colours=96), 'house_a3': dict(fn=house, size=2, up=200, side=130), 'house2_a3': dict(fn=house2, size=2, up=180, side=130), 'house3_a3': dict(fn=house3, size=2, up=230, side=130),
          'storehouse_a3': dict(fn=storehouse, size=2, up=180, side=130), 'tower_a3': dict(fn=tower, size=2, up=280, side=270), 'barracks_a3': dict(fn=barracks, size=3, up=230, side=150), 'range_a3': dict(fn=archery, size=3, up=200, side=130),
          'stable_a3': dict(fn=stable, size=3, up=210, side=130), 'elephantpen_a3': dict(fn=elephantpen, size=4, up=290, side=170, colours=88)}
if __name__ == '__main__': run(THINGS)
