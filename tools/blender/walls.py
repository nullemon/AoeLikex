"""Walls and gates a player can build, one set for each age. See kit.py for how to run.

wall: a bamboo and timber palisade on an earth bank (age 1); wall_a3: a rampart of dressed granite. Each is one sheet of 16 pictures, one for every way the
neighbours can stand (1: west, 2: east, 4: north, 8: south, added up), so that rows and corners join. The brick rampart of age 2 is in age2.py.
gate_x*, gate_y*: four tiles long, the two in the middle are the way through; the names with _open have the gate drawn up. gate_y is gate_x mirrored.
No floor is drawn in the gateway, because people walking through are drawn behind the picture. foundation1, foundationx, foundationy: marked-out plots."""
from kit import *
import bld_hall as H, bld_military as M, houses as D, age2 as T2, age3 as T3
from bld_hall import Blocks, bricks, bud, finial, PI2
from mathutils import noise as mn

BAMBOO = ['#cfae5e', '#bd9a4c', '#d9bd72', '#a98a45', '#b7a653']
CUT = lambda: mat('#d9bc7c', .9)
ROPE = lambda: mat('#d8b878', .9)
YY = False       # building the gate that lies along the other way
# 26 December, the owner: all walls and gates a little bigger, so that an elephant with its howdah fits through a gate. The measures stand here in one place.
FENCE, RAILS = 1.04, (.36, .80)      # the palisade: height of the stakes over the bank (was .84), the two rails (were .30, .64)
G3 = 1.275       # the wall walk of the granite wall (was 1.02): ten courses for eight
E1, E2, E3 = .56, .65, .64      # how much higher the way through each gate is than it was (the posts, towers and all above rise with it)


def pole(a, b, r, col, tip=True, knots=True):
    """Bamboo culm with its joints, cut slantwise to a point."""
    a, b = Vector(a), Vector(b); m = mat(col, .6, noise=.16, scale=9, grain=(4, 4, .6)); rod(a, b, r, m, seg=8); L = (b - a).length; d = (b - a) / L
    if knots:
        z = rnd.uniform(.05, .16)
        while z < L - .03: p = a + d * z; rod(p - d * .008, p + d * .008, r * 1.17, mat('#7d6430', .9), seg=8); z += rnd.uniform(.17, .23)
    if tip: rod(b, b + d * r * 2.4, r, CUT(), r2=r * .12, seg=8)


def tie(x, y, z, r, n=3):
    for k in range(n): tube([(x + r * math.cos(a), y + r * math.sin(a), z + (k - (n - 1) / 2) * .024) for a in (PI2 * i / 10 for i in range(10))], .013, ROPE(), closed=True, seg=5)


# ------------------------------------------------------------------ age 1: palisade on a bank
def ways(mask): return [(d, e) for b, d, e in ((1, -1, 0), (2, 1, 0), (4, 0, 1), (8, 0, -1)) if mask & b]


def bank(cx, cy, mask, top=.34, n=30):
    """Earth thrown up along the middle of the tile, sloping away on the open sides. What touches the next tile depends only on the place along the edge, so pieces join."""
    W = ways(mask); V, C, F = [], [], []; e1, e2, gr = lin('#75573c'), lin('#8f7050'), (lin('#6f7f36'), lin('#5c6d2c'), lin('#87903f'))
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -.5 + i / n, -.5 + j / n; d = math.hypot(x, y)
            for a, b in W: t = max(0, x * a + y * b); d = min(d, math.hypot(x - a * t, y - b * t))
            w = .5 * math.sin(PI2 * x) * math.sin(PI2 * y + 1) + .3 * math.sin(PI2 * 2 * x + 2) + .3 * math.sin(PI2 * 2 * y + .7) + .25 * math.sin(PI2 * 5 * x) * math.sin(PI2 * 4 * y)
            q = min(1, max(0, (.455 + .02 * w - d) / .27)); h = top * q * q * (3 - 2 * q) + .016 * w * (q > 0); V.append((cx + x, cy + y, h if q > .02 else -.03))
            k = rnd.random(); c = [a + (b - a) * k for a, b in zip(e1, e2)]
            if q < .30 and rnd.random() < .62: c = [v * rnd.uniform(.8, 1.1) for v in rnd.choice(gr)]
            C.append(c)
    F = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]; F = [f for f in F if max(V[k][2] for k in f) > 0]
    for E in ([j for j in range(n + 1)], [n * (n + 1) + j for j in range(n + 1)], [i * (n + 1) for i in range(n + 1)], [i * (n + 1) + n for i in range(n + 1)]):      # the cut ends
        for p, q in zip(E, E[1:]):
            if max(V[p][2], V[q][2]) > .02: k = len(V); V += [(V[p][0], V[p][1], -.03), (V[q][0], V[q][1], -.03)]; C += [[v * .8 for v in e1]] * 2; F.append((p, q, k + 1, k))
    mesh(V, F, mat('#ffffff', 1, vcol=True, noise=.28, scale=9, bump=.5), cols=C)
    for _ in range(46):       # tufts of grass at the foot, clods higher up
        x, y = rnd.uniform(-.5, .5), rnd.uniform(-.5, .5); d = min([math.hypot(x, y)] + [math.hypot(x - a * max(0, x * a + y * b), y - b * max(0, x * a + y * b)) for a, b in W])
        if .34 < d < .47:
            for k in range(4): rod((cx + x, cy + y, .0), (cx + x + rnd.uniform(-.05, .05), cy + y + rnd.uniform(-.05, .05), rnd.uniform(.07, .15)), .010, mat(rnd.choice(('#6f8a35', '#8a9c42', '#56702a')), .9), r2=.002, seg=4)
        elif .20 < d < .34: ball(rnd.uniform(.018, .034), mat(rnd.choice(('#9a6c42', '#b98a58', '#7a5232')), 1), None, (cx + x, cy + y, top * .55 * (1 - (d - .2) / .2) + .05), (1.2, 1, .7), seg=7)


def fence(cx, cy, mask, z0=.30, h=None):
    """Bamboo stakes between timber posts, held by two rails."""
    h = h or FENCE; log = mat('#7a5230', .9, noise=.35, scale=12, bump=.5, grain=(3, 3, .5)); W = ways(mask)
    rod((cx, cy, z0 - .1), (cx, cy, z0 + h + .10), .072, log, seg=12); rod((cx, cy, z0 + h + .10), (cx, cy, z0 + h + .27), .072, CUT(), r2=.006, seg=10)
    for a, b in W:
        for k in range(1, 5):
            t = k * .125; edge = k == 4; g = h - .04 + (.03 if edge else rnd.uniform(-.05, .05)); s = (0, 0) if edge else (rnd.uniform(-.012, .012), rnd.uniform(-.012, .012)); pole((cx + a * t, cy + b * t, z0 - .1), (cx + a * t + s[0], cy + b * t + s[1], z0 + g), .059, BAMBOO[2] if edge else rnd.choice(BAMBOO))
        o = (0, -.075) if a else (.075, 0)
        for z in RAILS: rod((cx + o[0], cy + o[1], z0 + z), (cx + a * .5 + o[0], cy + b * .5 + o[1], z0 + z), .026, mat('#a5803e', .7, noise=.2, scale=12), seg=7); tie(cx + a * .25, cy + b * .25, z0 + z, .072, 2)
    for z in RAILS: tie(cx, cy, z0 + z, .083)


def stakes(cx, cy, mask):
    """Short thorns of split bamboo pointing outward from the foot of the bank."""
    for bit, a, b in ((2, 1, 0), (8, 0, -1)):
        if mask & bit or mask in (0,): continue
        for t in (-.375, -.125, .125, .375):
            p = (cx + a * .27 + (t if b else 0), cy + b * .27 + (t if a else 0)); pole((*p, .14), (p[0] + a * .20 + rnd.uniform(-.03, .03), p[1] + b * .20 + rnd.uniform(-.03, .03), .36), .020, BAMBOO[1], knots=False)


def wall1(mask, cx=0, cy=0): bank(cx, cy, mask); fence(cx, cy, mask); stakes(cx, cy, mask)


# ------------------------------------------------------------------ age 3: dressed granite
GRAN = T3.GRAN


def wall3(mask):
    """Granite blocks laid without mortar on a sloping foot, a rounded string course, and a parapet of merlons with rounded tops round the wall walk."""
    S = T3.Stone(); a, G = .43, G3; W = {b: bool(mask & b) for b in (1, 2, 4, 8)}; x0, x1, y0, y1 = (-.5 if W[1] else -a), (.5 if W[2] else a), (-.5 if W[8] else -a), (.5 if W[4] else a)
    dark = mat('#5e574e', 1)
    box(x1 - x0 - .06, 2 * a - .06, G - .02, ((x0 + x1) / 2, 0, G / 2), dark); box(2 * a - .06, y1 - y0 - .06, G - .03, (0, (y0 + y1) / 2, G / 2 - .005), dark)      # a hair lower: two tops at one height flicker black
    def face(p, q, out):       # one stretch of outer face from p to q, seen from outside
        p, q = Vector(p), Vector(q); o = Vector(out); n = round(G / .1275); h = G / n; L = (q - p).length; an = math.degrees(math.atan2(q.y - p.y, q.x - p.x)); d = (q - p) / L; bl = .25
        for c in range(n):
            lean = .065 * max(0, 1 - c / 3.) ** 1.5; m = max(1, round(L / bl)); w = L / m
            for k in range(m + c % 2):
                lo, hi = max(0, (k - .5 * (c % 2)) * w), min(L, (k + 1 - .5 * (c % 2)) * w); t = (lo + hi) / 2; lo, hi = lo + (.005 if lo else -.012), hi - (.005 if hi < L - 1e-6 else -.012); t = (lo + hi) / 2; e = p + d * t + o * (lean - .05); S.add(e.x, e.y, (c + .5) * h, hi - lo, .13 + rnd.uniform(-.012, .012), h - .010, GRAN, an)
        for z, r, k in ((G + .005, .045, 1.08),):
            m = max(1, round(L / .25))
            for i in range(m): u, v = p + d * L * i / m, p + d * L * (i + 1) / m; S.rod((*(u + o * .025), z), (*(v + o * .025 - d * .006), z), r, GRAN, 8, k)
    def crown(p, q, out): p, q, o = Vector(p), Vector(q), Vector(out); T3.merlons(S, p - o * .055, q - o * .055, G + .03, GRAN, .25, .27, .13)
    # the stretches: along the middle square where a side is open, and along the arms to the neighbours
    for bit, out, along in ((8, (0, -1), (1, 0)), (2, (1, 0), (0, 1)), (4, (0, 1), (-1, 0)), (1, (-1, 0), (0, -1))):
        o, l = Vector(out), Vector(along); ends = {(1, 0): 2, (-1, 0): 1, (0, 1): 4, (0, -1): 8}; lo = .5 if W[ends[(-along[0], -along[1])]] else a; hi = .5 if W[ends[along]] else a
        if not W[bit]:
            face(o * a - l * lo, o * a + l * hi, out); crown(o * a - l * (.5 if lo == .5 else a), o * a + l * hi, out)
    T3.flat(S, x0 + .02, x1 - .02, -a + .05, a - .05, G + .01, GRAN, .25)
    if W[4] or W[8]: T3.flat(S, -a + .05, a - .05, y0 + .02, y1 - .02, G + .012, GRAN, .25)
    S.done()


# ------------------------------------------------------------------ gates, facing -Y
# 28 December, the owner: the gates no longer swing (people walking through had the leaves in their way), they are drawn up into the gatehouse. One heavy
# panel runs in grooves behind the front; open, only its pointed feet still hang under the arch. js/liftgate.js shows the way between from the two pictures.
HANG = .17      # how much of it still shows when it is up
def passage(B, x, y0, y1, h, cols, bh=.17, t=.05):
    """The inner walls of the way through, which one sees when the gate is up: cut stones in courses instead of a blank slab. x: where they stand out to."""
    n = round(h / bh); bh = h / n; L = y1 - y0; g = .012
    for s in (-1, 1):
        for k in range(n):
            cut = (0, .5, 1) if k % 2 else (0, .27, .77, 1)
            for a, b in zip(cut, cut[1:]): B.add(s * (x + t / 2), y0 + (a + b) / 2 * L, (k + .5) * bh, t, (b - a) * L - g, bh - g, cols)


def lift(w, h, make, open_, y=-.16):
    """The gate that is drawn up. w: half the way, h: how high the way is. Shut it stands on the ground; open a short end of it hangs from above."""
    J = joint(None, (0, y, .03 if not open_ else h - HANG)); make(J, w, HANG + .10 if open_ else h, h); return J


def feet(J, w, n, m, t=.07, z=.13):
    """The pointed iron-shod feet along the lower edge."""
    for k in range(n): x = -w + (k + .5) * 2 * w / n; rod((x, 0, z), (x, 0, -.015), t, m, J, r2=.012, seg=8)


def bars(h, H_, zs): return [z for z in zs if z < h - .03] if h < H_ else zs


def bamboo_lift(J, w, h, H_):
    n = 13
    for k in range(n):
        x = -w + (k + .5) * 2 * w / n; m = mat(BAMBOO[(k * 3) % 5], .6, noise=.16, scale=9, grain=(4, 4, .6)); rod((x, 0, .12), (x, 0, h), w / n * .98, m, J, seg=8); rod((x, 0, .13), (x, 0, -.015), w / n * .96, mat('#e6cf94', .7), J, r2=.012, seg=8)
        for z in [.30 + .36 * i for i in range(max(0, int((h - .2) / .36) + 1))]:
            if z + .04 * (k % 3) < h: rod((x, 0, z + .04 * (k % 3) - .008), (x, 0, z + .04 * (k % 3) + .008), w / n * 1.10, mat('#7d6430', .9), J, seg=8)
    for f in (-1, 1):
        for z in bars(h, H_, (.20, H_ * .36, H_ * .64, H_ - .14)):
            rod((-w, f * .085, z), (w, f * .085, z), .042, mat('#7a5230', .9, noise=.3, scale=12), J, seg=8)
            for x in (-w * .72, -w * .24, w * .24, w * .72): rod((x, f * .085, z - .05), (x, f * .085, z + .05), .052, mat('#c9a866', .9), J, seg=8)
    if h == H_:
        for x in (-w * .48, w * .48): rod((x, -.10, .2), (x, -.10, H_ - .14), .040, mat('#8a6038', .9), J, seg=8)


def plank_lift(col, boss, iron='#4a3a34', foot='#6d6a66'):
    """Thick planks under a grid of iron bands, a boss on every crossing."""
    def make(J, w, h, H_):
        n = 9; N = 5
        for k in range(n): box(2 * w / n * .95, .08, h - .12, (-w + (k + .5) * 2 * w / n, 0, .12 + (h - .12) / 2), mat(col[k % len(col)], .75, noise=.3, scale=12, grain=(3, 3, .5)), J)
        feet(J, w, n, mat(foot, .5, .5), .072, .15)
        for f in (-1, 1):
            for z in bars(h, H_, (.17, H_ * .34, H_ * .52, H_ * .70, H_ - .12)):
                box(2 * w * .985, .028, .075, (0, f * .050, z), mat(iron, .5, .4), J)
            for k in range(N): x = -w + (k + .5) * 2 * w / N; box(.070, .030, h - .14, (x, f * .052, .14 + (h - .14) / 2), mat(iron, .5, .4), J)
            for z in bars(h, H_, (.17, H_ * .34, H_ * .52, H_ * .70, H_ - .12)):
                for k in range(N): ball(.036, mat(boss, .35, .6), J, (-w + (k + .5) * 2 * w / N, f * .068, z), seg=8)
    return make


def spike_lift(col, iron, steel, n=8, rows=(.28, .46, .64, .82)):
    """The same against elephants: between the bands long spikes stand out on the side of the enemy."""
    def make(J, w, h, H_):
        for k in range(n): box(2 * w / n * .95, .09, h - .12, (-w + (k + .5) * 2 * w / n, 0, .12 + (h - .12) / 2), mat(col[k % len(col)], .8, noise=.32, scale=12, grain=(3, 3, .5)), J)
        feet(J, w, n, steel, .075, .15)
        for f in (-1, 1):
            for z in bars(h, H_, (.17, H_ * .37, H_ * .55, H_ * .73, H_ - .10)): box(2 * w * .985, .024, .065, (0, f * .054, z), iron, J)
            for i, q in enumerate(rows):
                if h < H_: break
                for k in range(5 + i % 2): x = -w + (k + .5) * 2 * w / (5 + i % 2); ball(.038, iron, J, (x, f * .052, H_ * q), (1, .5, 1), seg=8); rod((x, f * .05, H_ * q), (x, f * (.21 if f < 0 else .10), H_ * q + .012), .026, steel, J, r2=.003, seg=7)
    return make


def gate1(open_):
    """Palisade gate: great posts tied with beams, and a thatched lookout of bamboo over the way."""
    log = lambda k=0: mat(('#7a5230', '#6b4526', '#8a5f3a')[k % 3], .9, noise=.35, scale=12, bump=.5, grain=(3, 3, .5)); T = 1.70 + E1
    for s in (-1, 1):
        wall1(3, s * 1.5)
        for y in (-.32, .32): rod((s * .98, y, 0), (s * .98, y, T + .92), .100, log(1), r2=.086, seg=14); [tie(s * .98, y, z, .112, 4) for z in (.70, T - .06, T + .52)]
        for k in range(5): rod((s * 1.07, -.40 + k * .2, 0), (s * 1.07, -.40 + k * .2, .52), .055, log(k), seg=9)      # logs that hold back the end of the bank
        rod((s * 1.60, -.36, .30), (s * 1.02, -.34, T - .1), .045, log(2), seg=9)
    for y in (-.33, .33): rod((-1.28, y, T), (1.28, y, T), .080, log(), seg=12); rod((-1.18, y, T - .20), (1.18, y, T - .20), .050, log(2), seg=10)
    for k in range(20): x = -1.18 + k * 2.36 / 19; pole((x, -.52, T + .11), (x, .52, T + .11), .052, BAMBOO[(k * 2) % 5], tip=False, knots=k % 2 == 0)
    z = T + .16
    for y in (-.50, .50):
        for x in (-1.14, -.57, 0, .57, 1.14): rod((x, y, T), (x, y, z + .40), .036, log(2), seg=8)
        for q in (.10, .25, .40): rod((-1.20, y, z + q), (1.20, y, z + q), .026 if q < .4 else .036, mat(BAMBOO[int(q * 10) % 5], .6), seg=8)
    for x in (-1.14, 1.14): [rod((x, -.52, z + q), (x, .52, z + q), .026 if q < .4 else .036, mat(BAMBOO[1], .6), seg=8) for q in (.10, .25, .40)]
    for k in range(4): M.weave(.50, .24, (-.855 + k * .57, -.53, z + .02), 0, .06)
    M.weave(.92, .24, (1.17, 0, z + .02), 90, .06)
    for x in (-.98, 0, .98): rod((x, -.32, z), (x, -.32, T + .96), .045, log(1), seg=9); rod((x, .32, z), (x, .32, T + .96), .045, log(1), seg=9)
    for y in (-.33, .33): rod((-1.2, y, T + .96), (1.2, y, T + .96), .05, log(), seg=9)
    H.vault((0, 0, T + .94), 0, -1.26, 1.28, .60, .56, 4, pots=3, ps=.05)
    for s in (-1, 1): H.cloth(s * .98, -.46, T + .06, .32, .74, tail=.14); M.shield((s * .30, -.57, z + .22), .13)
    lift(.86, 1.46 + E1, bamboo_lift, open_, -.10)


def walls_of(B, x, y, X, Y, z0, z1, cols, bl=.165, bh=.068):
    box(2 * X - .06, 2 * Y - .06, z1 - z0, (x, y, (z0 + z1) / 2), mat('#8d6a50', 1)); n = max(1, round((z1 - z0) / bh)); h = (z1 - z0) / n; i = .04
    for a in ((x - X, y - Y + i, x + X, y - Y + i), (x + X - i, y - Y, x + X - i, y + Y), (x - X + i, y + Y, x - X + i, y - Y)): bricks(B, *a, z0, n, bl, h, .09, cols)


def gate2(open_):
    """Brick gateway of a great city: two towers, a horseshoe arch of timber and stone, and a guard room under tiles."""
    B = Blocks(); E = E2; G, T = 1.62 + E, 1.66 + E; lacq, st = T2.LACQ(), T2.STONEW(); BR = ('#9a5a40', '#8b4f39', '#a5664a', '#7f4734')
    for s in (-1, 1):
        x = s * 1.5; walls_of(B, x, 0, .5, .5, .10, G, BR); box(1.0, 1.0, .14, (x, 0, .07), T2.STONED()); box(1.04, 1.04, .08, (x, 0, .84 + round(E / 2 / .068) * .068), st); box(1.08, 1.08, .09, (x, 0, G + .02), st)
        for k in range(11 + round(E / .13)): u = .15 + .08 * (k % 2); [B.add(x + q * (.5 - u / 2 + .012), -.485, .19 + k * .13, u, .08, .115, T2.SAND) for q in (-1, 1)]; B.add(x + .485, -.5 + u / 2 - .012, .19 + k * .13, .08, u, .115, T2.SAND)
        for u in (-.0,): box(.10, .06, .34, (x + u, -.50, 1.22 + E), T2.DARK()); box(.06, .10, .34, (x + .50, u, 1.22 + E), T2.DARK())
        z = G + .06; T2.balcony(x - .50, -.50, x + .50, -.50, z, .30)
        (T2.balcony(x + .50, -.50, x + .50, .50, z, .30) if s > 0 else None); T2.balcony(x + .5, .5, x - .5, .5, z, .30); (T2.balcony(x - .50, .50, x - .50, -.50, z, .30) if s < 0 else None)
        for a in (-.36, .36):
            for b in (-.36, .36): rod((x + a, b, z), (x + a, b, z + .80), .036, lacq, seg=8)
        for a in (-.36, .36): box(.90, .07, .07, (x, a, z + .80), lacq); box(.07, .90, .07, (x + a, 0, z + .80), lacq)
        T2.hip(x, 0, .62, .62, 0, z + .78, z + 1.34, 5, small=True); finial(x, 0, z + 1.33, .075); H.cloth(x, -.57, G - .02, .40, .92, tail=.18); M.shield((x, -.56, z + .17), .13)
    # the arch: jambs of stone, a horseshoe rim, the corners filled with timber
    for s in (-1, 1): box(.12, .66, .98 + E, (s * .94, 0, .49 + E / 2), st); box(.17, .74, .07, (s * .92, 0, .96 + E), st)
    A_ = H.hoop(H.ARCH, .96, .62, 44); A_ = [(a, .95 + E + b) for a, b in A_]
    for y, sg in ((-.31, 1), (.31, -1)): i = len(A_); mesh([(a, y, b) for a, b in A_] + [(max(-1, min(1, a * 1.05)), y, T) for a, b in A_], [(k, k + 1, i + k + 1, i + k) for k in range(i - 1)], mat('#6d4531', .6, noise=.2, scale=12), smooth=False)
    for y, t, r, m in ((-.33, .10, .16, mat('#c08a68', .7)), (-.40, .03, .10, T2.GOLD())):
        for p, q in zip(A_, A_[1:]): rod((p[0], y, p[1]), (q[0], y, q[1]), t / 2, m, seg=7)
    for p in A_[4:-4:4]: ball(.035, T2.GOLD(), None, (p[0] * 1.10, -.33, .95 + E + (p[1] - .95 - E) * 1.17), seg=8)
    box(2.06, .78, .12, (0, 0, T + .02), lacq); box(2.10, .86, .05, (0, 0, T + .10), st)
    for k in range(11): box(.07, .92, .07, (-.95 + k * .19, 0, T - .05), T2.WOOD2())
    # guard room with its balcony and long vault
    z, U = T + .13, .66; box(1.94, .62, U, (0, .06, z + U / 2), T2.WHITEW()); box(1.96, .64, .12, (0, .06, z + .06), T2.OCHRE())
    for k in range(5): box(.06, .05, U, (-.92 + k * .46, -.255, z + U / 2), lacq)
    for k in range(4): T2.window(-.69 + k * .46, -.25, z + .38, 'S', .24, .32)
    T2.balcony(-1.0, -.44, 1.0, -.44, z, .24)
    T2.vault((0, .04, z + U - .02), 0, -1.12, 1.14, .60, .62, 5, pots=4, ps=.055); T2.vault((0, -.10, z + U + .04), -90, 0, .66, .40, .52, 4, pots=1, ps=.045)
    passage(B, .865, -.33, .33, .92 + E, T2.SAND, .145)
    lift(.86, 1.58 + E, plank_lift(('#5f3b2a', '#6b4431', '#553424'), '#d8a03c'), open_, -.10)
    B.done()


def gate3(open_):
    """Granite gateway: moulded and pilastered towers, a lintel carved with small arches, and a wagon roof of stone, the beginning of the southern gate tower."""
    S = T3.Stone(); G, SA, PA = GRAN, T3.SAND, T3.PALE; E = E3; nj = round((1.35 + E) / .27); hj = (1.35 + E) / nj
    for s in (-1, 1):
        x = s * 1.5; X, Y = .44, .44; T3.plinth(S, x, 0, X, Y, 0, .34, G, frieze=True); S.wall(x, 0, X - .04, Y - .04, .34, 1.36 + E, G, .128, .28, 'SEW')
        for sd, a, b, L in (('S', x, -Y + .04, X), ('E', x + X - .04, 0, Y)):
            p = T3.P3(sd, a, b)
            for u in (-.32, .32): T3.pilaster(S, p, sd, u, .34, 1.34 + E, .08, G)
        T3.kudu(S, T3.P3('S', x, -Y + .04), 0, .05, 1.02 + E, .10);
        zz = T3.eave(S, x, 0, X, Y, 1.36 + E, .12, .12, G, kud=.30, r=.036); T3.band(S, x, 0, X - .02, Y - .02, zz, .06, cols=PA)
        S.course(x, 0, X - .06, X - .06, [(0, zz + .06), (0, zz + .16), (.03, zz + .18), (.03, zz + .22)], SA, .2); T3.flat(S, x - X + .08, x + X - .08, -Y + .08, Y - .08, zz + .20, SA)
        T3.dome(S, x, 0, zz + .22, .27, .62, 4, SA)
        for a in (-1, 1): T3.dome(S, x + a * .33, -.33, zz + .22, .075, .20, 4, SA, gold=False)
        T3.dome(S, x + .33, .33, zz + .22, .075, .20, 4, SA, gold=False)
        # jambs of the way through, one frame inside the other
        for k, c in enumerate((PA, G)):
            for b in range(nj): S.add(s * (.90 + k * .07), -.30 + k * .10 - .02, (b + .5) * hj, .075, .16, hj - .008, c)
        for b in range(nj): S.add(s * .97, .05, (b + .5) * hj, .10, .72, hj - .008, G)
        H.cloth(x, -Y - .16, 1.34 + E, .30, .72, tail=.15)
    z = 1.35 + E
    for k in range(5): S.add(-.80 + k * .40, .02, z + .10, .394, .80, .20, G)      # lintel stones
    for k in range(12): S.ball(-.88 + k * .16, -.40, z + .10, .045, .03, .05, PA)
    for k in range(5): T3.kudu(S, T3.P3('S', 0, -.40), -.72 + k * .36, .03, z + .30, .075)
    S.course(0, 0, .98, .42, [(.02, z + .20), (.05, z + .23), (.05, z + .27), (0, z + .30)], PA, .28)
    z += .34; X, Y = 1.02, .36; S.wall(0, 0, X - .04, Y - .03, z, z + .46, SA, .115, .24, 'SEW')
    for u in (-.92, -.46, 0, .46, .92): T3.pilaster(S, T3.P3('S', 0, -Y + .03), 'S', u, z, z + .46, .06, SA)
    for u in (-.69, -.23, .23, .69): T3.screen(S, u, -Y + .02, z + .23, 'S', .20, .24, top=False)
    T3.screen(S, X - .05, 0, z + .23, 'E', .24, .24, top=False); z = T3.eave(S, 0, 0, X, Y, z + .46, .16, .12, SA, kud=.34, r=.040); S.course(0, 0, .94, .30, [(0, z), (0, z + .07)], SA, .25, k=.8); box(1.8, .52, .08, (0, 0, z + .03), mat('#5b4a3a', 1))
    T3.barrel(S, 0, 0, z + .06, 1.0, .40, .52, 'x', SA, 5, .058, .2)
    lift(.86, 1.34 + E, plank_lift(('#6a3f27', '#75482e', '#5e3722'), '#e0b04a'), open_, -.10)
    S.done()


# ------------------------------------------------------------------ plots
def plot(n):
    """Levelled strip with pegs and string, spoil, and the first poles."""
    def go():
        X = n / 2; mesh([(0, 0, .02)] + [(max(-X + .03, min(X - .03, 1.42 * X * math.cos(a))) + rnd.uniform(-.03, .03), max(-.46, min(.46, .72 * math.sin(a))) + rnd.uniform(-.03, .03), .006) for a in (PI2 * k / (24 * n) for k in range(24 * n))], [(0, 1 + k, 1 + (k + 1) % (24 * n)) for k in range(24 * n)], mat('#8a6b48', 1, noise=.28, scale=5), smooth=False)
        box(2 * X - .16, .34, .02, (0, 0, .018), mat('#5f4630', 1, noise=.25, scale=7)); end = mat('#e2bf86', .9); P = [(-X + .07, -.40), (X - .07, -.40), (X - .07, .40), (-X + .07, .40)]
        for i, (x, y) in enumerate(P):
            rod((x, y, 0), (x, y, .24), .024, end, seg=7); a, b = Vector((x, y, .19)), Vector((*P[(i + 1) % 4], .19)); tube([a.lerp(b, t / 6) - Vector((0, 0, .03 * math.sin(math.pi * t / 6))) for t in range(7)], .010, mat('#f4e6c0', .9), seg=5)
        for k in range(16 * n): x = rnd.uniform(-X + .12, X - .12); ball(rnd.uniform(.03, .065), mat(rnd.choice(('#9a6c42', '#8a5c36', '#b98a58')), 1), None, (x, .27 + rnd.uniform(-.06, .06), .03 + rnd.uniform(0, .07)), (1.3, 1, .8), seg=7)
        for k in range(3 * n): x = -X + .22 + k * .30; pole((x, 0, 0), (x, 0, rnd.uniform(.16, .5)), .045, BAMBOO[k % 5], tip=k % 2 == 0)
        if n > 1:
            for k in range(4): pole((-1.1 + .02 * k, -.30 + k * .05, .06 + .06 * (k % 2)), (.3 + .05 * k, -.26 + k * .05, .06 + .06 * (k % 2)), .034, BAMBOO[k], tip=False)
            for s in (-1, 1): rod((s, 0, 0), (s, 0, .95), .075, mat('#7a5230', .9, noise=.3, scale=12), seg=11); ball(.07, end, None, (s, 0, .95), (1, 1, .2), seg=10)
            B = Blocks(); [B.add(1.35 + (i % 3) * .2, -.22 + (i // 3 % 2) * .12, .05 + (i // 6) * .09, .185, .105, .08, H.BRICK) for i in range(12)]; B.done(); H.pennant(X - .10, .30, 0, 1.25, L=.42, h=.26, dx=.72, dy=.69)
    return go


# ------------------------------------------------------------------ running it
def mirrored(fn):
    """The same thing lying along the other way: what faced -Y now faces +X."""
    def go():
        fn(); bpy.context.view_layer.update(); obs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.is_shadow_catcher]; W = [o.matrix_world.copy() for o in obs]; T = Matrix(((0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        for o, m in zip(obs, W): o.parent = None; o.matrix_parent_inverse = Matrix(); o.matrix_world = T @ m
        bpy.context.view_layer.update()
    return go


def sheet(fn, up, colours_=60):
    """All 16 pieces of a wall on one sheet, with one palette."""
    W, H_, AX, AY = fit(84, up + 26, 42, up); fr = []
    for m in range(16):
        if os.environ.get('MASKS') and str(m) not in os.environ['MASKS'].split(','): continue
        pa.rnd.seed(40 + m); g = scene(W, H_, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1; fn(m)
        rgb, cov, sh = render_layers(g, W, H_); fr.append((*crisp(rgb, cov), sh * 0))
    pal = palette_of([f[:2] for f in fr], colours_); ims = [sprite(*f, pal) for f in fr]; pos, x, y, row = [], 0, 0, 0; cut = []
    for im in ims:
        b = im.getchannel('A').getbbox(); im = im.crop(b)
        if x + im.width > 1100: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); cut.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row)); [a.paste(im, p[:2]) for im, p in zip(cut, pos)]; save_png(a, os.path.join(OUT, WHAT + '.png'))
    json.dump({'group': 'buildings', 'entry': {'file': WHAT + '.png', 'pixel': DENS, 'w': cut[0].width, 'h': cut[0].height, 'ax': pos[0][4], 'ay': pos[0][5], 'frames': pos}}, open(os.path.join(OUT, WHAT + '.json'), 'w'))
    if len(ims) == 16: town_plan(cut, pos)
    else: v = Image.new('RGBA', a.size, (98, 128, 58, 255)); v.alpha_composite(a); v.resize((a.width * 3, a.height * 3), 0).convert('RGB').save(os.path.join(OUT, WHAT + '_view.png'))
    print('done', WHAT, a.size); os.path.exists(TMP) and os.remove(TMP)


def town_plan(cut, pos):
    """Preview: a small walled court with inner corners, a crossing, a loose piece and a dead end."""
    T = {(i, j) for i in range(7) for j in range(6) if i in (0, 6) or j in (0, 5)} | {(3, j) for j in range(6)} | {(8, 2), (8, 3), (8, 5)} - {(2, 5)}; k = int(32 * DENS); v = Image.new('RGBA', (15 * k, 9 * k), (98, 128, 58, 255)); ox, oy = 6 * k + 20, 2 * k
    for i, j in sorted(T, key=lambda t: t[0] + t[1]): m = ((i - 1, j) in T) + 2 * ((i + 1, j) in T) + 4 * ((i, j - 1) in T) + 8 * ((i, j + 1) in T); v.alpha_composite(cut[m], (ox + (i - j) * k - pos[m][4], oy + (i + j + 1) * k // 2 - pos[m][5]))
    v.convert('RGB').save(os.path.join(OUT, WHAT + '_view.png'))


G = dict(size=4, side=20, colours=88, flat=True)
THINGS = {'foundation1': dict(fn=plot(1), size=1, up=60, flat=True), 'foundationx': dict(fn=plot(4), size=4, up=80, side=40, flat=True), 'foundationy': dict(fn=mirrored(plot(4)), size=4, up=80, side=40, flat=True)}
for age_, fn_, up_ in (('', gate1, 205), ('_a2', gate2, 210), ('_a3', gate3, 210)):
    for op in (False, True):
        for way in 'xy': f_ = (lambda fn_=fn_, op=op: fn_(op)); THINGS['gate_%s%s%s' % (way, '_open' if op else '', age_)] = dict(fn=f_ if way == 'x' else mirrored(f_), up=up_, **G)
SHEETS = {'wall': (wall1, 86), 'wall_a3': (wall3, 88)}
for n_, (f_, u_) in SHEETS.items(): THINGS[n_] = dict(fn=lambda f_=f_: f_(3), size=1, up=u_ + 20, side=40, flat=True)      # for the collapse
if __name__ == '__main__':
    if WHAT in SHEETS and not os.environ.get('FALL'): sheet(*SHEETS[WHAT])
    else: run(THINGS)
