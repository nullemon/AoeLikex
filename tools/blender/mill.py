"""The Mill, where the harvest is brought in, winnowed, ground and kept, in the four ages (mill, mill_a2, mill_a3, mill_a4). See kit.py for how to run.

An Indian mill, so no wind wheel and no water wheel: the grain is ground between two round stones turned by hand (chakki, jata), here a big one that stands in the open front
of the house with its two millers. No beast walks round and round it. What marks it in every age, from far off: the great quern in front with its ring of white flour, the heaps
of golden grain on the threshing floor, sheaves of ripe corn, and a house that is open in front, beside a tall round granary.
Models: the village's tall mud grain bins (kothi, kuthla), the public granaries named in Maurya inscriptions, for the beehive with its stair the much later Golghar in Patna.
What is known and what is free drawing: docs/mill.md.
The millers are part of the picture and never harmed: in the pictures of fire and of the fall they are simply not there (PEOPLE in vidya.py)."""
from kit import *
import bld_hall as H, bld_military as M, houses as D, age2 as T2, age3 as T3, age4 as T4, bazaar as BZ, vidya as VD
from core import OUT, WHAT
import core as pa

rnd = T3.rnd
CORN = ['#d99c28', '#c98a1e', '#e3ae3c', '#bd7c18', '#dda433']
GRAIN = lambda: mat('#d8982a', .9, noise=.18, scale=34, bump=.3)
FLOUR = lambda: mat('#e4dcc9', .95, noise=.06, scale=30)
MUD = lambda: mat('#c08a56', .95, noise=.22, scale=7, bump=.5)
STEM = lambda k=0: mat(['#e3b94e', '#d3a43c', '#eccb6a'][k % 3], .9)
GRANITE = lambda: mat('#8f887c', .9, noise=.24, scale=11, bump=.7)
PALEST = lambda: mat('#b0a898', .9, noise=.20, scale=12, bump=.6)


# ------------------------------------------------------------------ the things of the mill
def quern(x, y, z=.0, s=1., base=None, stone=None, turn=50):
    """The great hand mill: a round floor, a trough into which the flour falls, the lying stone and the turning stone with its eye full of grain and two upright handles."""
    st, up = stone or GRANITE(), PALEST(); b = base or MUD()
    loft([(0, .43 * s, .43 * s), (.06 * s, .42 * s, .42 * s), (.15 * s, .405 * s, .405 * s), (.17 * s, .385 * s, .385 * s), (.15 * s, .36 * s, .36 * s), (.115 * s, .345 * s, .345 * s)], b, None, (x, y, z), seg=36, sub=2)
    loft([(0, .37 * s, .37 * s), (.03 * s, .36 * s, .36 * s), (.075 * s, .30 * s, .30 * s), (.09 * s, .24 * s, .24 * s)], FLOUR(), None, (x, y, z + .125 * s), seg=36, sub=2)      # the flour that has run out all round
    loft([(0, .27 * s, .27 * s), (.10 * s, .275 * s, .275 * s)], st, None, (x, y, z + .14 * s), seg=32, sub=1)
    loft([(0, .255 * s, .255 * s), (.02 * s, .27 * s, .27 * s), (.10 * s, .27 * s, .27 * s), (.135 * s, .24 * s, .24 * s), (.145 * s, .09 * s, .09 * s), (.165 * s, .085 * s, .085 * s), (.165 * s, .06 * s, .06 * s)], up, None, (x, y, z + .235 * s), seg=32, sub=1)
    ball(.066 * s, GRAIN(), None, (x, y, z + .40 * s), (1, 1, .45), seg=12); dk = mat('#6e675c', .95)
    for k in range(10): a = R(turn + 18 + 36 * k); rod((x + .115 * s * math.cos(a), y + .115 * s * math.sin(a), z + .381 * s), (x + .225 * s * math.cos(a + .22), y + .225 * s * math.sin(a + .22), z + .373 * s), .008 * s, dk, seg=4)      # the stone is dressed with cut lines
    for e in (0, 180): a = R(turn + e); c, d = math.cos(a), math.sin(a); rod((x + .20 * s * c, y + .20 * s * d, z + .34 * s), (x + .20 * s * c, y + .20 * s * d, z + .54 * s), .026 * s, M.wood(3), seg=8); ball(.036 * s, M.wood(3), None, (x + .20 * s * c, y + .20 * s * d, z + .55 * s), seg=8)


def miller(x, y, z, to, k=0, s=.86):
    """One who turns the stone, sitting on the ground with the face to it, both hands at the handle at the point `to`. k chooses skin, waistcloth and turban."""
    if not VD.PEOPLE: return
    a = math.atan2(to[1] - y, to[0] - x); j = M.turned((x, y, z), (0, 0, math.degrees(a))); j.scale = (s, s, s); d = math.hypot(to[0] - x, to[1] - y) / s; h = (to[2] - z) / s; sk = mat(VD.SKINS[k % 4], .7); dh = mat(['#f4ead2', '#e9d9b4'][k % 2], .9); tb = mat(['#f6efe0', '#c8862a'][k % 2], .9)
    ball(.19, dh, j, (.03, 0, .075), (1.0, 1.28, .42), seg=14); [ball(.075, dh, j, (.13, e * .15, .07), (1.1, .9, .7), seg=10) for e in (-1, 1)]
    loft([(.06, .115, .15), (.16, .105, .15, .02), (.30, .10, .17, .05), (.37, .07, .12, .06)], sk, j, seg=12, sub=3); rod((.07, 0, .36), (.095, 0, .43), .042, sk, j, seg=8); ball(.085, sk, j, (.10, 0, .475), (1, .95, 1.05), seg=14)
    ball(.095, tb, j, (.085, 0, .52), (1.08, 1.08, .60), seg=14); tube(ringpts(.082, .082, .515, .018, 14, .088), .024, tb, j, 6, True)
    for e in (-1, 1): m = (.10 + (d - .10) * .45, e * .17, .20 + (h - .2) * .25); rod((.05, e * .155, .33), m, .040, sk, j, .034, 8); rod(m, (d, e * .02, h + e * .03), .033, sk, j, .028, 8); ball(.036, sk, j, (d, e * .02, h + e * .03), seg=8)


def millers(x, y, z=.0, s=1.02, turn=50, at=(168, 30), d=.60):
    """The two who turn it, sitting across from each other, each at a handle."""
    for i, a in enumerate(at): b = R(turn + 180 * (1 - i)); miller(x + d * math.cos(R(a)), y + d * math.sin(R(a)), z, (x + .20 * s * math.cos(b), y + .20 * s * math.sin(b), z + .50 * s), i)


def heap(x, y, r, h, z=.02, n=None):
    """A heap of clean grain, a cone with a soft foot and loose corns lying about it."""
    loft([(0, r, r), (h * .22, r * .84, r * .84), (h * .60, r * .47, r * .47), (h * .88, r * .16, r * .16), (h, r * .06, r * .06)], GRAIN(), None, (x, y, z), seg=28, sub=4)
    D.heap(x, y, r * 1.02, h * 1.0, CORN, n or int(230 * r), .015, z + .004)
    for _ in range(int(34 * r)): a, q = rnd.uniform(0, 6.28), r * rnd.uniform(1.0, 1.28); ball(.014, mat(CORN[_ % 5], .8), None, (x + q * math.cos(a), y + q * math.sin(a), z + .008), (1.6, .8, .6), (0, 0, rnd.uniform(0, 180)), seg=6)


def sheaf(x, y, z=.0, h=.62, r=.085, tilt=(0, 0), n=34):
    """A sheaf of ripe corn standing on its cut end: tied in the middle, the heavy ears bending out at the top."""
    J = M.turned((x, y, z), (tilt[0], tilt[1], rnd.uniform(0, 90)))
    loft([(0, r * 1.12, r * 1.12), (h * .25, r * .84, r * .84), (h * .46, r * .66, r * .66), (h * .62, r * .95, r * .95), (h * .76, r * 1.35, r * 1.35)], mat('#d6a83f', .9, noise=.3, scale=30, grain=(1, 1, .1)), J, seg=16, sub=3)
    for k in range(n):
        a, q = k * 2.4, r * ((k + .5) / n) ** .5; c, d = math.cos(a), math.sin(a); f = rnd.uniform(.92, 1.06); w, t = q * .55, q * 1.75
        tube([(q * 1.25 * c, q * 1.25 * d, 0), (w * c, w * d, h * .46), (t * c, t * d, h * .80 * f)], .011, STEM(k), J, 5)
        ball(.026, mat(CORN[k % 5], .85), J, ((t + .022) * c, (t + .022) * d, h * .88 * f), (.62, .62, 2.3), (-18 * d, 18 * c, 0), seg=6)
    tube(ringpts(r * .74, r * .74, h * .46, n=14), .016, mat('#8a5a2c', .9), J, 5, True)


def tray(x, y, z, r=.17, rot=(0, 0, 0), grain=.6):
    """A round winnowing tray of split bamboo."""
    J = M.turned((x, y, z), rot); loft([(0, r * .84, r * .84), (.012, r * .94, r * .94), (.040, r, r), (.034, r * .92, r * .92), (.016, r * .80, r * .80)], mat('#c99a50', .9, noise=.3, scale=30), J, seg=24, sub=1); tube(ringpts(r, r, .038, n=22), .013, mat('#8d5f28', .9), J, 5, True)
    for q in (.35, .62): tube(ringpts(r * q, r * q, .019, n=16), .005, mat('#9a6c30', .9), J, 4, True)
    if grain: loft([(0, r * grain, r * grain), (.02, r * grain * .7, r * grain * .7), (.042, r * .06, r * .06)], GRAIN(), J, (0, 0, .018), seg=16, sub=2)


def kothi(x, y, z=.0, s=1., col='#c98f58', line='#f3e6c8', lid=True):
    """The tall grain jar of the village, built up of mud and chaff by hand, higher than a child: small feet, a bung low down to let the grain run out, a lid, painted lines."""
    m = mat(col, .95, noise=.18, scale=7, bump=.5); [ball(.06 * s, m, None, (x + e * .11 * s, y + f * .11 * s, z + .04 * s), (1, 1, .9), seg=8) for e in (-1, 1) for f in (-1, 1)]
    P = [(.06, .15), (.10, .20), (.30, .245), (.52, .25), (.70, .215), (.80, .145), (.84, .125), (.87, .14)]; loft([(a * s, b * s, b * s) for a, b in P], m, None, (x, y, z), seg=26, sub=4)
    w = mat(line, .9); r_ = lambda v: float(np.interp(v, [p[0] for p in P], [p[1] for p in P])) + .006
    for v in (.34, .62): tube(ringpts(r_(v) * s, r_(v) * s, z + v * s, n=26, cx=x, cy=y), .010 * s, w, None, 4, True)
    q = 22; tube([(x + (r_(.48 + .05 * (k % 2)) + .002) * s * math.cos(PI2 * k / q), y + (r_(.48 + .05 * (k % 2)) + .002) * s * math.sin(PI2 * k / q), z + (.455 + .055 * (k % 2)) * s) for k in range(q)], .009 * s, w, None, 4, True)
    for a in (-45,): c, d = math.cos(R(a)), math.sin(R(a)); ball(.045 * s, mat('#7a5230', .9), None, (x + .225 * s * c, y + .225 * s * d, z + .17 * s), seg=10)
    if lid: loft([(0, .165 * s, .165 * s), (.03 * s, .165 * s, .165 * s), (.07 * s, .06 * s, .06 * s), (.12 * s, .045 * s, .045 * s)], m, None, (x, y, z + .865 * s), seg=22, sub=2)
    else: ball(.125 * s, GRAIN(), None, (x, y, z + .865 * s), (1, 1, .5), seg=16)


PI2 = 2 * math.pi


def spill(x, y, a, r, z=.02, h=.26, R_=.22, wood=None):
    """The hatch of a granary stands open and the grain runs down a wooden shoot into a heap. x, y, r: the round granary; a: the side (degrees)."""
    c, d = math.cos(R(a)), math.sin(R(a)); w = wood or M.wood(2); f = lambda q, v, s=0: (x + q * c - s * d, y + q * d + s * c, z + v)
    for s in (-.07, .07): rod(f(r - .02, h + .13, s), f(r + .20, h - .02, s), .018, w, seg=6)
    mesh([f(r - .02, h + .11, -.07), f(r - .02, h + .11, .07), f(r + .20, h - .04, .07), f(r + .20, h - .04, -.07)], [(0, 1, 2, 3)], w); tube([f(r - .03, h + .15), f(r + .10, h + .06), f(r + .20, h - .01), f(r + .25, h - .10)], .05, GRAIN(), None, 8); heap(x + (r + .24) * c, y + (r + .24) * d, R_, h * .82, z)


def scoop(x, y, z=.02, rot=0):
    """The wooden shovel with which the grain is thrown up in the wind."""
    J = M.turned((x, y, z), (0, 0, rot)); rod((0, 0, .02), (.44, 0, .05), .016, M.wood(3), J, seg=6); box(.17, .15, .018, (-.07, 0, .012), M.wood(1), J)


def airhole(x, y, r, a, z=.98):
    """A barred opening in a frame of marble, high up in a round wall."""
    c, d = math.cos(R(a)), math.sin(R(a)); w = mat('#e6dfd3', .6); box(.05, .22, .30, (x + r * c, y + r * d, z), w, rot=(0, 0, a)); box(.05, .15, .22, (x + (r + .012) * c, y + (r + .012) * d, z), T4.DARK(), rot=(0, 0, a))
    for e in (-1, 0, 1): box(.055, .014, .22, (x + (r + .02) * c - e * .045 * d, y + (r + .02) * d + e * .045 * c, z), w, rot=(0, 0, a))


LIMED, KAVI_, TREAD = ['#d6bd93', '#cfb488', '#dcc59d', '#d2b98f'], ['#b4532f', '#a94b2a', '#bc5c36'], ['#c9ae82', '#c0a478', '#d1b88e']


def gola(S, x, y, r, h, z=.03, steps=17, a0=-98, courses=12, n=18):
    """The round granary: a high beehive of lime-washed blocks laid in rings, the two lowest rings red, with a stair that runs up round it to a hatch near the crown (a0: where it starts, in degrees)."""
    P = [(0, 1.0), (.10, 1.0), (.30, .985), (.48, .92), (.64, .80), (.78, .62), (.89, .41), (.96, .22), (1.0, .13)]; rr = lambda v: float(np.interp(v, [p[0] for p in P], [p[1] for p in P])) * r
    S.lathe(x, y, z, [(0, r + .07), (.05, r + .07), (.08, r + .03)], T3.GRAN, 32)
    for c in range(courses):
        v0, v1 = c / courses, (c + 1) / courses; q0, q1 = rr(v0), rr(v1) + .003; t = .10; m = max(6, round(n * min(1, q0 / r + .1))); col = KAVI_ if c < 2 else LIMED; o = .012 if c < 2 else 0
        for k in range(m):
            b0, b1 = PI2 * (k + .5 * (c % 2)) / m + .006, PI2 * (k + 1 + .5 * (c % 2)) / m - .006; bs = (b0, (b0 + b1) / 2, b1); i, g = len(S.v), S.col(col)
            for b in bs: S.v += [(x + q * math.cos(b), y + q * math.sin(b), z + v * h) for q, v in ((q0 + o, v0 + .002), (q1 + o, v1 - .002), (max(.01, q1 - t), v1 - .002), (max(.01, q0 - t), v0 + .002))]
            S.c += [g] * 12; S.f += [(i, i + 1, i + 2, i + 3), (i + 11, i + 10, i + 9, i + 8)] + [(i + 4 * e + a, i + 4 * e + 4 + a, i + 4 * e + 4 + (a + 1) % 4, i + 4 * e + (a + 1) % 4) for e in (0, 1) for a in range(4)]
    for k in range(steps): v = .06 + .82 * k / (steps - 1); a = a0 + 205 * k / (steps - 1); q = rr(v) + .055; S.add(x + q * math.cos(R(a)), y + q * math.sin(R(a)), z + v * h, .16, .13, .06, TREAD, a)
    for a, v, w in ((-88, .60, .15), (-120, .34, .07), (-150, .34, .07)):        # the hatch and two air holes: the frame and the dark inside, leaning with the wall
        c, d = math.cos(R(a)), math.sin(R(a)); f = lambda e, o, u: (x + (rr(v + u) + o) * c - e * d, y + (rr(v + u) + o) * d + e * c, z + (v + u) * h)
        for ww, hh, o, col in ((w / 2 + .035, w / 2 + .045, .018, TREAD), (w / 2, w / 2 + .01, .028, ['#33231a'])):
            i, g, u = len(S.v), S.col(col), hh / h; S.v += [f(e * ww, q, s * u) for q in (o, -.05) for e, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; S.c += [g] * 8; S.f += [(i, i + 1, i + 2, i + 3), (i + 7, i + 6, i + 5, i + 4)] + [(i + b, i + 4 + b, i + 4 + (b + 1) % 4, i + (b + 1) % 4) for b in range(4)]
    S.lathe(x, y, z + h - .05, [(0, .11), (.03, .14), (.07, .12)], T3.PALE, 16); return z + h


# ------------------------------------------------------------------ I
def mill():
    """Gram Age: an open shed of posts under a low broad thatch; under its eaves the great quern, beside it the tall grain jars, in front the threshing floor with its heaps."""
    M.earth(1.0, 1.0, '#c0945a'); x0, x1, y0, y1, Zw = -.22, .90, .10, .88, 1.0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for x in (x0, cx, x1): [M.pillar(x, y, .02, Zw + (.0 if y == y0 else .0), .045, 'x') for y in (y0, y1)]
    for y in (y0, y1): rod((x0 - .12, y, Zw), (x1 + .12, y, Zw), .038, M.wood(2))
    for x in (x0, cx, x1): rod((x, y0 - .1, Zw + .03), (x, y1 + .1, Zw + .03), .032, M.wood())
    M.wall((x0, y1 - .06), (x1, y1 - .06), .02, .74, .16, 3); box(x1 - x0, .06, .70, (cx, y1 - .03, .36), M.mud()); M.weave(.62, .52, (x1 + .01, cy + .02, .06), 90)
    at = M.hip(cx, cy, (x1 - x0) / 2 + .24, (y1 - y0) / 2 + .24, Zw + .04, .40, .03, Zw + .56, bulge=.07, droop=.07); M.straw(at, 6, seed=9, fresh=.8); M.straw(lambda q, t: at(.80 + .20 * q, t), 1, .08, seed=4, eave=False, fresh=.85); [M.batten(at, q) for q in (.36, .82)]
    M.crest([Vector((cx + .44 * (k / 7 - 1), cy, Zw + .60 + .04 * (1 - (k / 7 - 1) ** 2))) for k in range(15)], .055, 6, ())
    # inside: jars and sacks in the shade
    M.sack(.60, .52, .02, 10, .95); M.sack(.60, .50, .14, -6, .95, tone=1); M.sack(.24, .60, .02, 0, 1., False, 2); [sheaf(.86, .20 + .15 * k, .02, .60, .07) for k in range(2)]
    # the tall jars on the left
    kothi(-.62, .52, .01, 1.22); kothi(-.72, .02, .01, 1.0, '#bd8049')
    quern(.12, -.40, .01, 1.02); millers(.12, -.40, .02, 1.04, d=.60)
    heap(.68, -.62, .29, .30, .015); heap(-.60, -.62, .24, .22, .015); scoop(.34, -.88, .02, 160); tray(-.20, -.84, .02, .18); tray(.90, -.12, .10, .18, (0, -62, 0), 0)
    M.basket(-.86, -.32, 0, .12, .15, '#d8982a', .7); M.wisps([(-.2, -.6), (.5, -.3), (-.4, -.2), (.3, -.9)], 7); D.flag(-.92, .90, 1.75, .42, .30)


# ------------------------------------------------------------------ II
def mill_a2():
    """Nagar Age: a mill house of fired brick, open in front between lacquered columns, under one long slope of tiles; big painted jars on a shelf of brick, the quern on a round brick floor."""
    T2.TILE, T2.OLD, T2.mat = [lin(c) for c in ('#b26643', '#a65c3a', '#bd764f', '#9a5233')], [lin(c) for c in ('#7f5242', '#70503f', '#8b6150', '#665044')], mat      # age3 changes them when it is loaded
    B = T2.yard(.95, .95); T2.pave(B, -.93, .93, -.93, .10); F, G = .12, .92; x0, x1, y0, y1 = -.20, .90, .12, .88; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box(x1 - x0 + .06, y1 - y0 + .06, F - .02, (cx, cy, F / 2), T2.STONED()); T2.brick_wall(B, cx, y1 - .07, (x1 - x0) / 2, .10, F, G + .40); T2.brick_wall(B, x1 - .06, cy + .06, .08, .30, F, G + .12); T2.brick_wall(B, x0 + .05, cy + .06, .08, .30, F, G + .12); box(x1 - x0 - .2, .03, .72, (cx, y1 - .185, F + .38), T2.DARK())
    # gable ends following the slope
    for u in (x0 + .05, x1 - .06): mesh([(u + e * .08, y, z) for e in (-1, 1) for y, z in ((y0 + .08, G - .02), (y1 - .02, G - .02), (y1 - .02, G + .42), (y0 + .08, G + .06))], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7)], T2.WHITEW(), smooth=False)
    for u in (x0 + .05, cx, x1 - .06): T2.column(u, y0 + .02, F, G - .04, .048)
    box(x1 - x0 + .1, .10, .09, (cx, y0 + .02, G - .01), T2.LACQ()); BZ.lean(x0 - .05, x1 + .16, y0 - .26, G - .06, y1 + .02, G + .50, courses=5); BZ.lean(x0 - .05, x1 + .16, y1 + .22, G + .28, y1 + .02, G + .50, courses=1); [H.finial(u, y1 + .02, G + .53, .045) for u in (x0, cx, x1)]
    T2.window(x1 + .015, cy + .08, F + .46, 'E', .22, .28)
    for k in range(3): kothi(.10 + .27 * k, .56, F, .56, ['#b5562c', '#a8502c', '#c0693a'][k], lid=False)
    # the granary: a round brick drum, white, with a cap of tiles
    sx, sy, r, h = -.62, .38, .31, .98; loft([(0, r * 1.09, r * 1.09), (.10, r * 1.07, r * 1.07), (.12, r, r), (h, r * .95, r * .95)], T2.WHITEW(), None, (sx, sy, .03), seg=30, sub=2); loft([(0, r * 1.10, r * 1.10), (.20, r * 1.03, r * 1.03)], T2.OCHRE(), None, (sx, sy, .03), seg=30, sub=1); [tube(ringpts(r * 1.0, r * 1.0, v, n=28, cx=sx, cy=sy), .016, T2.OCHRE(), None, 5, True) for v in (.62, .92)]
    T2.tiles(lambda q, t: Vector((sx + (r + .13) * (1 - q * .97) * math.cos(PI2 * t), sy + (r + .13) * (1 - q * .97) * math.sin(PI2 * t), .03 + h + .36 * q - .03 * math.sin(math.pi * q))), 4, thick=.04); H.finial(sx, sy, h + .38, .05); a = R(-80); box(.10, .20, .24, (sx + (r - .02) * math.cos(a), sy + (r - .02) * math.sin(a), .76), T2.LACQ(), rot=(0, 0, -80)); box(.11, .13, .17, (sx + (r - .015) * math.cos(a), sy + (r - .015) * math.sin(a), .76), T2.DARK(), rot=(0, 0, -80))
    for e in (-1, 1): b = R(-80 + e * 17); rod((sx + (r + .30) * math.cos(b), sy + (r + .30) * math.sin(b), .04), (sx + (r + .02) * math.cos(b), sy + (r + .02) * math.sin(b), .66), .018, T2.WOOD2(), seg=6)
    for k in range(5): q = .12 + .18 * k; f = lambda e: (sx + (r + .30 - .28 * q) * math.cos(R(-80 + e * 17)), sy + (r + .30 - .28 * q) * math.sin(R(-80 + e * 17)), .04 + .62 * q); rod(f(-1), f(1), .014, T2.WOOD2(), seg=5)
    quern(.16, -.38, .03, 1.02, T2.STONED()); millers(.16, -.38, .04, 1.02)
    heap(.68, -.66, .26, .27, .035); heap(-.56, -.66, .26, .25, .035); scoop(.30, -.86, .04, 170); tray(-.16, -.84, .04, .17)
    M.sack(.78, -.14, .03, 90, .9); M.sack(.80, -.13, .14, 78, .85, tone=1); D.pot(-.88, -.34, .7, '#a8502c'); D.flag(-.90, .88, 1.95, .42, .30); B.done()


# ------------------------------------------------------------------ III
def mill_a3():
    """Kila Age: a stone mill hall open between carved pillars under a slope of stone slabs, and beside it the great round granary, a lime-washed beehive with steps running up round it."""
    S = T3.yard(.95, .95); T3.flat(S, -.93, .93, -.93, .10, .04, T3.GRAN, .26); F, G = .20, 1.00; x0, x1, y0, y1 = .06, .92, .18, .88; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; X, Y = (x1 - x0) / 2, (y1 - y0) / 2
    T3.plinth(S, cx, cy, X, Y, .02, F, T3.GRAN, teeth=False); S.wall(cx, y1 - .08, X, .09, F, G, T3.SAND, faces='S'); S.wall(x1 - .08, cy + .10, .08, Y - .10, F, G, T3.SAND); S.wall(x0 + .08, cy + .10, .08, Y - .10, F, G, T3.SAND); box(2 * X - .3, .03, .76, (cx, y1 - .185, F + .39), T3.DARK())
    for u in (x0 + .07, cx, x1 - .07): T3.column(S, u, y0 + .05, F, G - .04, .052, 'x')
    BZ.lintels(S, x0 + .05, y0 + .05, x1 - .05, y0 + .05, G); t = T3.eave(S, cx, cy, X, Y, G + .04, .15, .11, kud=.36, r=.038); T3.slabs(S, cx, cy, X + .08, Y + .08, X - .26, .04, t - .02, t + .34, 3, .22, T3.SLAB); [H.finial(cx + e * (X - .30), cy, t + .40, .05) for e in (-1, 1)]
    box(.05, .20, .10, (x1 + .01, cy + .12, .74), T3.DARK()); S.add(x1 + .02, cy + .12, .67, .07, .26, .035, T3.PALE)
    for k in range(2): kothi(.34 + .30 * k, .56, F, .60, ['#b5562c', '#c0693a'][k], lid=False)
    gola(S, -.47, .40, .46, 1.24)
    quern(.20, -.40, .04, 1.06, mat('#a59c90', .9, noise=.15, scale=12)); millers(.20, -.40, .05, 1.04, d=.62)
    heap(.70, -.68, .25, .27, .045); spill(-.47, .40, -128, .46, .045, .27, .23); heap(-.68, -.76, .20, .19, .045); tray(-.22, -.84, .05, .17)
    sheaf(-.86, -.34, .04, .56, .08); sheaf(.90, .04, .04, .56, .08); M.sack(.80, -.16, .04, 90, .9); M.sack(.80, -.15, .15, 80, .85, tone=1); D.flag(-.92, -.10, 1.75, .40, .28); S.done()


# ------------------------------------------------------------------ IV
def mill_a4():
    """Shahi Age: a mill hall of red sandstone with an open arcade under a terrace, and beside it the high round granary under its ribbed dome; a stone quern as big as a cart wheel, and the work goes on as ever."""
    RED, MARB, ROSE = T4.RED, T4.MARB, T4.ROSE; S = T4.yard(.95, .95); T3.flat(S, -.93, .93, -.93, .10, .04, ROSE, .24); F, G = .20, 1.12; x0, x1, y0, y1 = -.04, .90, .16, .88; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; X, Y = (x1 - x0) / 2, (y1 - y0) / 2
    T4.mplinth(S, cx, cy, X, Y, .02, F, niche=0); S.wall(cx, y1 - .08, X, .09, F, G, RED, faces='S'); S.wall(x1 - .06, cy + .06, .07, Y - .06, F, G, RED); S.wall(x0 + .06, cy + .06, .07, Y - .06, F, G, RED); box(2 * X - .24, .03, .84, (cx, y1 - .185, F + .43), T4.DARK())
    T4.arcade(S, (x0 + .03, y0 + .05), (x1 - .03, y0 + .05), 2, F, G, RED, MARB, .042, .10, 5, spring=.56); T4.jali(S, T4.P4('E', x1 + .01, cy + .08), 0, F + .50, .26, .40)
    z = T4.inlay(S, cx, cy, X, Y, G, .08); t = T4.chhajja(S, cx, cy, X, Y, z + .02, .17, .08, br=.25, bh=.17); T3.flat(S, cx - X, cx + X, cy - Y, cy + Y, t, ROSE, .24); T4.parapet(S, cx, cy, X - .02, Y - .02, t + .01, w=.15, h=.18, t=.07)
    [BZ.rug(cx + .0, cy, .6, .4, 0, '#d9a32c', '#8e2f24', t + .02)]; heap(cx, cy, .19, .17, t + .035)      # grain drying on the terrace
    for k in range(2): kothi(.26 + .33 * k, .56, F, .62, ['#b5562c', '#2f8a90'][k], lid=False)
    gx, gy, r = -.50, .38, .36; S.lathe(gx, gy, .02, [(0, r + .10), (.05, r + .10), (.10, r + .05), (.16, r + .05)], MARB, 32)
    for k in range(7): S.lathe(gx, gy, .18 + k * .145, [(0, r + .01), (.137, r + .01)], RED, 32, .97 + .06 * (k % 2))
    for v in (.62, 1.16): S.lathe(gx, gy, v, [(0, r + .035), (.045, r + .035)], MARB, 32)
    for a in (-82, -22, -145): airhole(gx, gy, r, a)
        c, d = math.cos(R(a)), math.sin(R(a)); box(.05, .22, .30, (gx + (r + .0) * c, gy + (r + .0) * d, .98), mat('#e6dfd3', .6), rot=(0, 0, a)); box(.05, .15, .22, (gx + (r + .012) * c, gy + (r + .012) * d, .98), T4.DARK(), rot=(0, 0, a)); [box(.055, .014, .22, (gx + (r + .02) * c - e * .045 * d, gy + (r + .02) * d + e * .045 * c, .98), mat('#e6dfd3', .6), rot=(0, 0, a)) for e in (-1, 0, 1)]
    a = -40; c, d = math.cos(R(a)), math.sin(R(a)); box(.06, .30, .40, (gx + (r + .0) * c, gy + (r + .0) * d, .38), mat('#e6dfd3', .6), rot=(0, 0, a)); box(.07, .21, .32, (gx + (r + .012) * c, gy + (r + .012) * d, .35), mat('#6a3f27', .8, noise=.2, scale=14), rot=(0, 0, a))
    T4.eaves8(S, gx, gy, 1.24, r + .0, .15, 16, ROSE, MARB); T4.dome(S, gx, gy, 1.22, r * .98, .34, ROSE, 18, .05, None, False, None, petals=False)
    quern(.20, -.40, .04, 1.08, mat('#e6dfd3', .7, noise=.08, scale=14)); millers(.20, -.40, .05, 1.04, d=.63)
    heap(.71, -.68, .25, .28, .045); spill(gx, gy, -112, r, .045, .27, .23); heap(-.68, -.76, .20, .19, .045); tray(-.22, -.84, .05, .17)
    sheaf(-.86, -.36, .04, .56, .08); sheaf(.92, .04, .04, .56, .08); M.sack(.80, -.16, .04, 90, .9); M.sack(.80, -.15, .15, 80, .85, tone=1); T4.hanging(x1 + .17, cy + .30, G - .10, .17, .50, 'E'); D.flag(-.92, -.10, 1.75, .40, .28); S.done()


THINGS = {'mill': dict(fn=mill, size=2, up=180, side=140, colours=96), 'mill_a2': dict(fn=mill_a2, size=2, up=200, side=140, colours=96), 'mill_a3': dict(fn=mill_a3, size=2, up=210, side=140, colours=96), 'mill_a4': dict(fn=mill_a4, size=2, up=230, side=150, colours=104)}
if __name__ == '__main__':
    run(THINGS); T4.calm(os.path.join(OUT, WHAT + ('_fall.png' if os.environ.get('FALL') else '.png')))
