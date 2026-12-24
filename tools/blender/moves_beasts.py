"""How the animals of beasts.py stand, walk, run, leap, feed and fall.

A pose: x, z the trunk moved ahead and up; pitch (nose up +), roll, yaw; bend: the back rounded (+, hips tucked under) or stretched (-); chest: the chest alone;
  neck: the neck raised (+) or lowered; arch: its upper part curled down (+); head: tilt of the head against the ground, whatever the neck does (nose up +);
  side, tilt: neck turned to the left, head leaning; tail (lifted), swish, ears (left, right): laid back (+) or pricked (-), or a pair (back, turned);
  push: for each leg how far its shoulder blade or hip slides up; and for every leg either where its hoof is, counted from its resting place:
  (ahead, lift, toe tipped down, how far folded 0..1), or true directions of its bones (a list). A leg bends itself to reach its hoof, so a planted hoof stays put.
"""
import math
import numpy as np
from mathutils import Matrix, Euler, Vector
R = math.radians
LEGS = ('FL', 'FR', 'RL', 'RR'); PIVOT = (0., .80)
_P = dict(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., bend=0., chest=0., neck=0., arch=0., head=0., side=0., tilt=0., tail=0., swish=0., ears=(0., 0.), earturn=(0., 0.), push=(0., 0., 0., 0.), limp=0, spread=(0., 0., 0., 0.), FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), RL=(0, 0, 0, 0), RR=(0, 0, 0, 0))
def P(**k): return dict(_P, **k)
smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1., max(0., t)))
# folded leg: true directions of the bones when it is drawn up
FOLD = {'F': np.array((40., -34., 34., -78., -118.)), 'R': np.array((58., -62., -28., -78.))}
WAY = {'F': np.array((.30, .9, 1.1, 1.0, 0.)), 'R': np.array((.8, 1.1, 1.0, 0.))}          # how readily each bone gives way


def rot(a, p): c, s = math.cos(R(a)), math.sin(R(a)); return np.array((p[0] * c - p[1] * s, p[0] * s + p[1] * c))


def bends(p): return p['chest'] - .38 * p['bend'], .62 * p['bend']           # chest, hips against the middle of the trunk


def top(B, n, p):
    """Where a leg begins, seen from the side, and how far its part of the trunk is turned."""
    ch, hp = bends(p); a, bone = (ch, 'chest') if n[0] == 'F' else (hp, 'hips'); q = B.P[n + '0'][[0, 2]]; j = B.P[bone][[0, 2]]; i = LEGS.index(n)
    w = j + rot(a, q - j) + (0, p['push'][i]); c = np.array(PIVOT); return c + rot(p['pitch'], w - c) + (p['x'], p['z']), p['pitch'] + a


def limits(k, a):
    """No joint turns the wrong way."""
    if k == 'F':
        a[1] = min(a[1], a[0] - 38)                      # shoulder stays bent
        a[2] = max(a[2], a[1] + 22)                      # elbow never quite straight
        a[3] = min(a[3], a[2] + 3)                       # the knee only folds backwards
    else:
        a[1] = min(a[1], a[0] - 24)                      # stifle points forward
        a[2] = max(a[2], a[1] + 16)                      # hock points backwards
    return a


def reach(B, n, p, goal, hint, last=None):
    """Bones of a leg so that its hoof is at target, as near as can be to the posture `hint`. last: direction of the last bone, if given."""
    target = goal; k = n[0]; L = B.long[k]; S, _ = top(B, n, p); h = np.array(hint, float); w = WAY[k].copy(); a = h.copy(); m = len(L); far_ = target - S; most = .955 * L.sum() if k == 'F' else .945 * L.sum(); target = S + far_ * min(1, most / np.linalg.norm(far_))
    if last is not None: h[-1] = a[-1] = last
    for it in range(60):
        r = np.radians(a); e = target - S - np.array(((L * np.sin(r)).sum(), -(L * np.cos(r)).sum())); J = np.array((L * np.cos(r), L * np.sin(r)))
        if last is None: J[:, -2] += J[:, -1]; J[:, -1] = 0
        back = (h - a) * (1 if it < 40 else 0); back[-1] = 0 if last is not None else back[-2]; g = np.radians(back); G = J * w; d = g + w * (J.T @ np.linalg.solve(G @ J.T + np.eye(2) * 1e-5, e - J @ g)) ; d = np.clip(np.degrees(d), -16, 16) * .8
        if last is None: d[-1] = d[-2]
        a = limits(k, h + np.clip(a + d - h, -34, 34))
        if last is None: a[-1] = a[-2] + h[-1] - h[-2]
    r = np.radians(a); miss = np.linalg.norm(goal - S - np.array(((L * np.sin(r)).sum(), -(L * np.cos(r)).sum()))); return a, miss


def toe_at(B, n, p, a): L = B.long[n[0]]; S, _ = top(B, n, p); r = np.radians(a); return S + np.array(((L * np.sin(r)).sum(), -(L * np.cos(r)).sum()))


def solve(B, p, log=None):
    """Pose -> turn of every bone and the place of the whole, for Body.posed."""
    p = dict(_P, **p); ch, hp = bends(p); T = {}; T['chest'] = (0, ch, 0, None); T['hips'] = (0, hp, 0, None); nk, ar = p['neck'], p['arch']; a = (nk * .46 + ar * .30, nk * .30 - ar * .15, nk * .24 - ar * .55); sd = p['side']
    for i in range(3): T['neck%d' % i] = (0, a[i], sd * (.36, .34, .22)[i], None)
    T['head'] = (p['tilt'], p['head'] - (p['pitch'] + ch + sum(a)) * (1 - .0), sd * .30, None); T['tail0'] = (p['swish'] * .3, -p['tail'], -p['swish'] * .8, None); T['tail1'] = (0, -p['tail'] * .22, -p['swish'] * .4, None)
    for s, n, e, t in ((1, 'earL', p['ears'][0], p['earturn'][0]), (-1, 'earR', p['ears'][1], p['earturn'][1])): T[n] = (0, e * .55, s * (e * .55 + t), None)
    angles = {}
    for i, n in enumerate(LEGS):
        q = p[n]; k = n[0]; rest = B.rest[k]; m = len(rest)
        if isinstance(q, (list, np.ndarray)): ab = np.array(q, float)
        else:
            x, z = (B.S['fore'] if k == 'F' else B.S['hind'])[-1]; u = q[3] if len(q) > 3 else min(1, q[1] / .30); _, tr = top(B, n, p); hint = (rest + np.r_[tr, np.zeros(m - 1)]) * (1 - u) + FOLD[k] * u
            ab, miss = reach(B, n, p, np.array((x + q[0], z + q[1])), hint, rest[-1] - q[2] if q[1] < .10 else None)
            if log is not None: log.append((n, miss))
        angles[n] = ab; _, tr = top(B, n, p); d = ab - rest; loc = d - np.r_[tr, d[:-1]]; side = 1 if n[1] == 'L' else -1; lean_ = side * p['spread'][i] - (0 if isinstance(q, (list, np.ndarray)) and p.get('limp') else p['roll'])
        for j in range(m): T[n + str(j)] = (lean_ if j == 0 else 0, loc[j], 0, (0, 0, p['push'][i]) if j == 0 else None)
    c = np.array((PIVOT[0], 0, PIVOT[1])); r = np.array(Euler((R(p['roll']), R(-p['pitch']), R(p['yaw']))).to_matrix()); M = np.eye(4); M[:3, :3] = r; M[:3, 3] = c - r @ c + np.array((p['x'], p['y'], p['z'])); return T, M, angles


# ------------------------------------------------------------------ gaits
def keyed(K, at, q):
    """Smooth closed curve through poses K at the moments `at` (0..1)."""
    q %= 1; n = len(K); i = max(k for k in range(n) if at[k] <= q + 1e-9); t0, t1 = at[i], at[i + 1] if i + 1 < n else 1. + at[0]; h = t1 - t0; t = (q - t0) / h
    A = [np.array(K[(i + k) % n], float) for k in (-1, 0, 1, 2)]; g0 = h / ((at[i] - at[i - 1]) % 1 or 1); e = at[(i + 2) % n] - at[(i + 1) % n]; g1 = h / (e % 1 or 1)
    m0 = ((A[1] - A[0]) * g0 * g0 + (A[2] - A[1])) / (g0 + 1) if g0 else 0; m1 = ((A[2] - A[1]) + (A[3] - A[2]) * g1 * g1) / (1 + g1) if g1 else 0
    # tangents in units of this span
    m0 = ((A[2] - A[1]) + (A[1] - A[0]) * g0) / 2; m1 = ((A[2] - A[1]) + (A[3] - A[2]) * g1) / 2
    return (2 * t ** 3 - 3 * t * t + 1) * A[1] + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * A[2] + (t ** 3 - t * t) * m1


class Gait:
    """A closed stride. stride: ground covered; land: when each hoof comes down; duty: part of the stride it stays; mid: middle of the ground it covers, from the
    resting place; keys: true directions of the leg's bones, three while it carries (0, .5, 1) and five while it swings (at SWING); body(t): the trunk."""
    SWING = (.17, .36, .55, .74, .90)
    def __init__(self, stride, land, duty, mid, keys, body, clear, n, air=()): self.stride, self.land, self.duty, self.mid, self.keys, self.body, self.clear, self.n = stride, land, duty, mid, keys, body, clear, n

    def leg(self, B, n, t, p):
        """(bone directions, on the ground?, miss)"""
        k = n[0]; D = self.duty[k]; q = (t - self.land[n]) % 1; at = [0, D * .5, D] + [D + (1 - D) * u for u in self.SWING]; K = self.keys[k]; x0, z0 = (B.S['fore'] if k == 'F' else B.S['hind'])[-1]; c0 = x0 + self.mid[k] + self.stride * D / 2; w = lambda q: keyed(K, at, q)
        if q <= D + 1e-9:
            u = q / D; h = w(q); a, miss = reach(B, n, p, np.array((c0 - self.stride * q, z0 + self.roll(B, k, u))), h, h[-1]); return a, True, miss
        u = (q - D) / (1 - D); e0, e1 = [], []
        # what is missing between the free swing and the last and next footfall is spread over the swing
        for m, qq, x, uu in ((e0, D, c0 - self.stride * D, 1), (e1, 1 - 1e-6, c0, 0)):
            tt = (self.land[n] + qq) % 1; pp = self.body(tt); aa = keyed(K, at, qq if qq == D else 0.); m.append(np.array((x, z0 + self.roll(B, k, uu))) - toe_at(B, n, pp, aa))
        h = w(q); free = toe_at(B, n, p, h); goal = free + e0[0] * (1 - smooth(u / .45)) + e1[0] * smooth((u - .55) / .45); low = z0 + self.clear[k] * math.sin(math.pi * min(1, u * 1.02)) ** .7
        if goal[1] < low: goal[1] = low
        a, miss = reach(B, n, p, goal, h); return a, False, miss

    def roll(self, B, k, u): return .030 * smooth((u - .70) / .30)          # the heel leaves the ground first, the hoof tips over its toe

    def frame(self, B, t):
        p = self.body(t); legs = {n: self.leg(B, n, t, p) for n in LEGS}; return dict(p, **{n: v[0] for n, v in legs.items()}), {n: (v[1], v[2]) for n, v in legs.items()}


c_ = lambda t, a, k=1: math.cos(2 * math.pi * k * (t - a))

# --- the walk of a deer: left hind, left fore, right hind, right fore; always two or three hooves down; the head nods once for every foreleg
WALK_KEYS = {'F': ((40, -30, 21, 19, 40), (32, -48, 3, 1, 34), (24, -57, -21, -25, -8), (25, -54, -8, -62, -78), (32, -42, 20, -46, -60), (38, -32, 34, -6, -14), (41, -28, 32, 20, 22), (41, -28, 25, 23, 38)),
             'R': ((50, -32, 17, 40), (33, -46, 1, 36), (12, -55, -22, -2), (14, -60, -27, -40), (30, -62, -24, -50), (48, -54, -6, -26), (56, -40, 14, 10), (54, -33, 20, 34))}
def walk_body(t, neck=-16, nod=1.):
    # hind left lands at 0, hind right at .5; a hip sinks as its leg swings
    return P(z=-.018 + .007 * c_(t, .18, 2), pitch=.7 * c_(t, .05, 2), roll=1.1 * c_(t, .20), bend=1.2 * c_(t, .30, 2), neck=neck + 3.6 * nod * c_(t, .02, 2), arch=6, head=-4 - 3.2 * nod * c_(t, .06, 2), swish=5 * c_(t, .1), ears=(8 + 5 * c_(t, .2), 8 - 5 * c_(t, .2)), tail=2, side=1.2 * c_(t, .3),
             push=tuple(.013 * c_(t, a) for a in (.23 + .32, .73 + .32, .32, .82)))


# --- the gallop: hind, hind, the long stretched flight, fore, fore, and the short gathered flight, when the hind legs swing past the forelegs
RUN_KEYS = {'F': ((44, -20, 26, 24, 46), (34, -48, 2, -3, 52), (22, -60, -34, -38, -8), (20, -64, -34, -104, -128), (26, -54, 2, -118, -165), (36, -30, 48, -72, -112), (45, -10, 58, 14, -14), (46, -10, 40, 38, 34)),
            'R': ((62, -16, 24, 48), (38, -42, -2, 46), (-6, -50, -36, -14), (-10, -62, -62, -88), (8, -86, -64, -114), (46, -80, -30, -88), (74, -44, 4, -26), (74, -20, 26, 28))}
RUN_LAND = {'RL': 0., 'RR': .09, 'FR': .445, 'FL': .545}
def run_body(t):
    # two flights: stretched about .37, gathered about .87. The back is roundest just before the hind hooves land and straight in the stretched flight.
    b = 15 * c_(t, .93) + 3 * c_(t, .90, 2)
    return P(z=-.044 + .037 * c_(t, .325, 2) + .012 * c_(t, .33), pitch=5.0 * c_(t, .24), bend=b, neck=-20 + 7 * c_(t, .56), arch=2 - 6 * c_(t, .45), head=6 + 4 * c_(t, .50), tail=118 + 14 * c_(t, .15), swish=5 * c_(t, .4), ears=(52, 52), roll=1.4 * c_(t, .5), side=1.5 * c_(t, .3), push=(.012 * c_(t, .60), .012 * c_(t, .50), .01 * c_(t, .10), .01 * c_(t, .16)))


# --- the high bound: all four gathered, thrown up by the hind legs, the forelegs tucked under, down on the forelegs
BOUND_KEYS = {'F': ((42, -20, 24, 22, 44), (34, -46, 2, -2, 48), (24, -58, -30, -34, -6), (22, -62, -26, -100, -122), (34, -44, 26, -112, -160), (42, -28, 48, -108, -158), (47, -10, 58, -52, -84), (47, -8, 42, 36, 24)),
              'R': ((62, -18, 22, 48), (40, -46, -4, 48), (-8, -44, -34, -20), (-14, -52, -52, -80), (-6, -68, -62, -104), (18, -88, -56, -108), (62, -62, -10, -46), (72, -22, 24, 26))}
BOUND_LAND = {'RL': 0., 'RR': .025, 'FL': .64, 'FR': .69}
def bound_body(t):
    # off the ground from about .20 to .64: a thrown arc
    u = (t - .19) / .47; arc = max(0., 4 * u * (1 - u)) if 0 < u < 1 else 0.; dip = lambda a, w: math.exp(-(((t - a + .5) % 1 - .5) / w) ** 2)
    return P(z=-.02 + .36 * arc - .05 * dip(.04, .07) - .035 * dip(.76, .07) + .02 * dip(.92, .05), pitch=15 * dip(.20, .13) - 13 * dip(.62, .13) + 3 * dip(.97, .07), bend=16 * dip(.97, .10) - 15 * dip(.27, .13) + 5 * dip(.50, .10) - 4 * dip(.72, .08), neck=-6 + 7 * c_(t, .30), arch=0, head=4 + 4 * c_(t, .3), tail=128, swish=6 * c_(t, .3), ears=(46, 46), side=0)


def gait(kind, name):
    if name == 'walk': return Gait(1.04, {'RL': 0., 'FL': .23, 'RR': .5, 'FR': .73}, {'F': .63, 'R': .64}, {'F': -.025, 'R': .025}, WALK_KEYS, walk_body, {'F': .050, 'R': .045}, 12)
    if name == 'run': return Gait(2.90, RUN_LAND, {'F': .20, 'R': .21}, {'F': -.075, 'R': .0}, RUN_KEYS, run_body, {'F': .10, 'R': .10}, 12)
    if name == 'bound': return Gait(4.20, BOUND_LAND, {'F': .15, 'R': .17}, {'F': -.03, 'R': .02}, BOUND_KEYS, bound_body, {'F': .10, 'R': .10}, 16)


# ------------------------------------------------------------------ on the spot
def blend(a, b, t):
    a, b = dict(_P, **a), dict(_P, **b); mixv = lambda x, y: tuple(mixv(p, q) for p, q in zip(x, y)) if isinstance(x, (tuple, list, np.ndarray)) else x + (y - x) * t; return {k: mixv(a[k], b[k]) for k in a}
CALM = dict(FL=(.02, 0, 0, 0), FR=(-.035, 0, 0, 0), RL=(-.05, 0, 0, 0), RR=(.045, 0, 0, 0), z=-.006, neck=-6, head=-2, arch=4)
def C(**k): return P(**{**CALM, **k})
# 0 calm; 1-3 the head goes round to the left; 4-6 to the right; 7 an ear; 8, 9 the tail; 10 nose lowered, chewing
STAND = [C(), C(side=20, neck=-3, earturn=(8, 0)), C(side=48, neck=1, head=1, earturn=(16, -8)), C(side=64, neck=2, head=1, earturn=(18, -20)), C(side=-20, neck=-3), C(side=-46, neck=1, head=1, earturn=(-8, 14)), C(side=-60, neck=2, head=1, earturn=(-20, 18)), C(ears=(58, -4), side=3, tilt=5, earturn=(26, 0)), C(tail=62, swish=24, ears=(10, 10)), C(tail=48, swish=-26, ears=(4, 30)), C(neck=-13, head=-9, arch=8)]
# what it does on the spot, in eighths of a second: clips of 16 steps, each beginning and ending calm, so that js/life.js can put them one after the other
STAND_PLAY = (0, 0, 10, 0, 10, 0, 0, 7, 0, 7, 0, 0, 0, 0, 0, 0,  0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 2, 1, 0, 0, 0, 0,  0, 4, 5, 6, 6, 6, 6, 6, 6, 6, 5, 4, 0, 0, 0, 0,  0, 0, 8, 9, 8, 9, 0, 0, 10, 0, 10, 0, 10, 0, 0, 0)
# feeding: one foreleg ahead with a bent knee behind it, chest lowered between the shoulders
FEED = dict(FL=(.175, 0, -4, 0), FR=(-.135, 0, 22, .12), RL=(-.05, 0, 0, 0), RR=(.045, 0, 0, 0), x=.02, z=-.055, pitch=-7, chest=-7, neck=-126, arch=-18, head=-30, push=(.045, .040, 0, 0), ears=(22, 22), tail=0)
def G(**k): return P(**{**FEED, **k})
GRAZE = [G(), G(neck=-120, head=-14, side=5, x=.012), G(neck=-122, head=-22, side=13, ears=(40, 10)), G(neck=-125, head=-27, side=-11, tail=40, swish=22), G(neck=-125, head=-26, side=-9, tail=34, swish=-22, ears=(10, 46)), blend(C(), G(), .30), blend(C(), G(), .68)]
GRAZE_PLAY = (0, 0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0,  0, 2, 2, 1, 2, 2, 1, 2, 0, 0, 1, 0, 0, 0, 1, 0,  0, 3, 4, 3, 4, 0, 0, 1, 0, 3, 3, 1, 0, 0, 1, 0)
# alarm: it starts together, then stands tall with pricked ears, and stamps a forehoof
ALERT = [P(z=-.055, x=-.04, pitch=2, bend=6, neck=20, head=8, ears=(30, 30), tail=70, FL=(.10, 0, 0, 0), FR=(-.03, 0, 0, 0), RL=(.05, 0, 0, 0), RR=(-.04, 0, 0, 0)), P(z=.0, neck=15, head=3, arch=-4, ears=(-18, -18), tail=92, FL=(.02, 0, 0, 0), FR=(-.03, 0, 0, 0), RL=(-.04, 0, 0, 0), RR=(.04, 0, 0, 0)),
         P(z=.0, neck=15, head=2, arch=-4, side=26, ears=(-18, 10), tail=96, FL=(.02, 0, 0, 0), FR=(-.03, 0, 0, 0), RL=(-.04, 0, 0, 0), RR=(.04, 0, 0, 0)), P(z=.002, neck=16, head=4, arch=-4, ears=(-18, -18), tail=92, FL=(.02, 0, 0, 0), FR=(.06, .165, 0, .75), RL=(-.04, 0, 0, 0), RR=(.04, 0, 0, 0))]
ALERT_PLAY = (0, 0, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1, 2, 2, 2, 2, 1, 1, 3, 1, 3, 1, 1, 1)


def fall(side):
    """The forelegs give way, the quarters sink, it rolls on to its side and lies as if asleep. side 1: legs to its right."""
    def lay(b): return [np.array(q, float) for q in b]
    legs = dict(FL=[26, -52, 12, -26, -34], FR=[34, -40, 30, 4, -8], RL=[30, -52, 4, -6], RR=[40, -40, 22, 12]); f = dict(neck=-34, arch=-8, head=-20, ears=(34, 34), tail=6)
    K = [P(z=-.09, pitch=-7, neck=14, head=16, ears=(50, 50), bend=6, FL=(.05, 0, 0, 0), FR=(-.07, 0, 24, 0), RL=(.03, 0, 0, 0), RR=(-.05, 0, 0, 0), tail=50),
         P(x=.05, z=-.30, pitch=-17, neck=6, head=6, ears=(50, 50), bend=8, FL=[42, -28, 62, -84, -104], FR=[36, -36, 44, -92, -112], RL=(.05, 0, 0, 0), RR=(-.06, 0, 12, 0), tail=30, roll=7),
         P(x=.08, z=-.47, pitch=-5, neck=-6, head=-4, ears=(40, 40), bend=9, FL=[44, -30, 56, -74, -92], FR=[38, -36, 48, -70, -88], RL=[72, -64, 18, 10], RR=[62, -72, 4, -8], tail=14, roll=34, limp=1, spread=(8, 4, 10, 4)),
         P(x=.09, z=-.60, neck=-20, head=-10, ears=(36, 36), bend=6, FL=[34, -42, 34, -36, -50], FR=[36, -38, 38, -26, -40], RL=[52, -56, 12, 2], RR=[52, -54, 14, 4], tail=8, roll=66, limp=1, spread=(10, 2, 12, 2)),
         P(x=.10, z=-.66, bend=5, roll=87, spread=(-15, 4, -15, 4), side=-13, limp=1, **legs, **f)]
    if side < 0:
        for i, p in enumerate(K):
            q = dict(p); q['FL'], q['FR'], q['RL'], q['RR'] = p['FR'], p['FL'], p['RR'], p['RL']; a, b, c, d = p['spread']; q.update(roll=-p['roll'], spread=(b, a, d, c)); K[i] = q
    return K


def moves(kind):
    """name -> list of (pose or (gait, moment)); and how the still ones are played, in eighths of a second."""
    M = dict(stand=STAND, graze=GRAZE, alert=ALERT)
    for g in ('walk', 'run', 'bound'): G_ = gait(kind, g); M[g] = [(G_, i / G_.n) for i in range(G_.n)]
    M['die'] = ['fall%d' % i for i in range(5)]; return M, dict(stand=STAND_PLAY, graze=GRAZE_PLAY, alert=ALERT_PLAY)
