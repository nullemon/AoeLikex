"""How the animals of beasts.py stand, walk, run, leap, feed and fall.

A pose: x, z the trunk moved ahead and up; pitch (nose up +), roll, yaw; bend: the back rounded (+, hips tucked under) or stretched (-); chest: the chest alone;
  neck: the neck raised (+) or lowered; arch: its upper part curled down (+); head: tilt of the head against the ground, whatever the neck does (nose up +);
  side, tilt: neck turned to the left, head leaning; tail (lifted), swish, ears (left, right): laid back (+) or pricked (-), or a pair (back, turned);
  long tails: swish at the root, flick at the brush, or tails: turn of every bone; flap: the dewlap ahead and sideways; jaw (sideways, open);
  push: for each leg how far its shoulder blade or hip slides up; and for every leg either where its hoof is, counted from its resting place:
  (ahead, lift, toe tipped down, how far folded 0..1), or true directions of its bones (a list). A leg bends itself to reach its hoof, so a planted hoof stays put.
"""
import math
import numpy as np
from mathutils import Matrix, Euler, Vector
R = math.radians
import sys; LOOK = 'look' in sys.argv[3:]      # for the quick look also what only the team does
WALK_N, RUN_N = 24, 16          # pictures in one stride: as many as the eye needs to see one movement and not single steps
LEGS = ('FL', 'FR', 'RL', 'RR'); PIVOT = (0., .80)
_P = dict(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., bend=0., chest=0., neck=0., arch=0., head=0., side=0., tilt=0., tail=0., swish=0., ears=(0., 0.), earturn=(0., 0.), push=(0., 0., 0., 0.), limp=0, spread=(0., 0., 0., 0.), flick=0., tails=None, flap=(0., 0.), jaw=(0., 0.), FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), RL=(0, 0, 0, 0), RR=(0, 0, 0, 0))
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
    if B.tail > 2:
        for i in range(B.tail): T['tail%d' % i] = (p['swish'] * (.55, .30, .10, .05)[i] + p['flick'] * (0, .15, .45, .40)[i], -p['tail'] * (.62, .30, -.30, -.40)[i], 0, None) if p['tails'] is None else (*p['tails'][i], None)
    if any(p['flap']): T['_sway'] = p['flap']
    if 'jaw' in B.names: T['jaw'] = (p['jaw'][0] * .77, -p['jaw'][1], p['jaw'][0] * .64, None)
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
    # The owner, 27 December 2026: the run was jumpy. The trunk glides now, the legs do the work.
    b = 11 * c_(t, .93) + 2 * c_(t, .90, 2)
    return P(z=-.050 + .019 * c_(t, .325, 2) + .007 * c_(t, .33), pitch=2.6 * c_(t, .24), bend=b, neck=-18 + 4 * c_(t, .56), arch=2 - 3 * c_(t, .45), head=5 + 2 * c_(t, .50), tail=96 + 8 * c_(t, .15), swish=5 * c_(t, .4), ears=(52, 52), roll=1.4 * c_(t, .5), side=1.5 * c_(t, .3), push=(.012 * c_(t, .60), .012 * c_(t, .50), .01 * c_(t, .10), .01 * c_(t, .16)))


# --- the high bound: all four gathered, thrown up by the hind legs, the forelegs tucked under, down on the forelegs
BOUND_KEYS = {'F': ((42, -20, 24, 22, 44), (34, -46, 2, -2, 48), (24, -58, -30, -34, -6), (22, -62, -26, -100, -122), (34, -44, 26, -112, -160), (42, -28, 48, -108, -158), (47, -10, 58, -52, -84), (47, -8, 42, 36, 24)),
              'R': ((62, -18, 22, 48), (40, -46, -4, 48), (-8, -44, -34, -20), (-14, -52, -52, -80), (-6, -68, -62, -104), (18, -88, -56, -108), (62, -62, -10, -46), (72, -22, 24, 26))}
BOUND_LAND = {'RL': 0., 'RR': .025, 'FL': .64, 'FR': .69}
def bound_body(t):
    # off the ground from about .20 to .64: a thrown arc
    u = (t - .19) / .47; arc = max(0., 4 * u * (1 - u)) if 0 < u < 1 else 0.; dip = lambda a, w: math.exp(-(((t - a + .5) % 1 - .5) / w) ** 2)
    return P(z=-.02 + .36 * arc - .05 * dip(.04, .07) - .035 * dip(.76, .07) + .02 * dip(.92, .05), pitch=15 * dip(.20, .13) - 13 * dip(.62, .13) + 3 * dip(.97, .07), bend=16 * dip(.97, .10) - 15 * dip(.27, .13) + 5 * dip(.50, .10) - 4 * dip(.72, .08), neck=-6 + 7 * c_(t, .30), arch=0, head=4 + 4 * c_(t, .3), tail=128, swish=6 * c_(t, .3), ears=(46, 46), side=0)


def gait(kind, name):
    if name == 'walk': return Gait(1.04, {'RL': 0., 'FL': .23, 'RR': .5, 'FR': .73}, {'F': .63, 'R': .64}, {'F': -.025, 'R': .025}, WALK_KEYS, walk_body, {'F': .050, 'R': .045}, WALK_N)
    if name == 'run': return Gait(2.90, RUN_LAND, {'F': .20, 'R': .21}, {'F': -.075, 'R': .0}, RUN_KEYS, run_body, {'F': .10, 'R': .10}, RUN_N)
    if name == 'bound': return Gait(4.20, BOUND_LAND, {'F': .15, 'R': .17}, {'F': -.03, 'R': .02}, BOUND_KEYS, bound_body, {'F': .10, 'R': .10}, 16)


# ------------------------------------------------------------------ on the spot
def blend(a, b, t):
    a, b = dict(_P, **a), dict(_P, **b); mixv = lambda x, y: x if x is None or y is None else tuple(mixv(p, q) for p, q in zip(x, y)) if isinstance(x, (tuple, list, np.ndarray)) else x + (y - x) * t; return {k: mixv(a[k], b[k]) for k in a}
CALM = dict(FL=(.02, 0, 0, 0), FR=(-.035, 0, 0, 0), RL=(-.05, 0, 0, 0), RR=(.045, 0, 0, 0), z=-.006, neck=13, head=1, arch=2)
def C(**k): return P(**{**CALM, **k})
# 0 calm; 1-3 the head goes round to the left; 4-6 to the right; 7 an ear; 8, 9 the tail; 10 nose lowered, chewing
STAND = [C(), C(side=20, neck=26, earturn=(8, 0)), C(side=48, neck=20, head=1, earturn=(16, -8)), C(side=64, neck=21, head=1, earturn=(18, -20)), C(side=-20, neck=16), C(side=-46, neck=20, head=1, earturn=(-8, 14)), C(side=-60, neck=21, head=1, earturn=(-20, 18)), C(ears=(58, -4), side=3, tilt=5, earturn=(26, 0)), C(tail=62, swish=24, ears=(10, 10)), C(tail=48, swish=-26, ears=(4, 30)), C(neck=6, head=-9, arch=8)]
# what it does on the spot, in eighths of a second: clips of 16 steps, each beginning and ending calm, so that js/life.js can put them one after the other
STAND_PLAY = (0, 0, 10, 0, 10, 0, 0, 7, 0, 7, 0, 0, 0, 0, 0, 0,  0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 2, 1, 0, 0, 0, 0,  0, 4, 5, 6, 6, 6, 6, 6, 6, 6, 5, 4, 0, 0, 0, 0,  0, 0, 8, 9, 8, 9, 0, 0, 10, 0, 10, 0, 10, 0, 0, 0)
# feeding: one foreleg ahead with a bent knee behind it, chest lowered between the shoulders
FEED = dict(FL=(.175, 0, -4, 0), FR=(-.135, 0, 22, .12), RL=(-.05, 0, 0, 0), RR=(.045, 0, 0, 0), x=.02, z=-.055, pitch=-7, chest=-7, neck=-126, arch=-18, head=-30, push=(.045, .040, 0, 0), ears=(22, 22), tail=0)
def G(**k): return P(**{**FEED, **k})
GRAZE = [G(), G(neck=-120, head=-14, side=5, x=.012), G(neck=-122, head=-22, side=13, ears=(40, 10)), G(neck=-125, head=-27, side=-11, tail=40, swish=22), G(neck=-125, head=-26, side=-9, tail=34, swish=-22, ears=(10, 46)), blend(C(), G(), .30), blend(C(), G(), .68)]
GRAZE_PLAY = (0, 0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0,  0, 2, 2, 1, 2, 2, 1, 2, 0, 0, 1, 0, 0, 0, 1, 0,  0, 3, 4, 3, 4, 0, 0, 1, 0, 3, 3, 1, 0, 0, 1, 0)
# alarm: it starts together, then stands tall with pricked ears, and stamps a forehoof
ALERT = [P(z=-.055, x=-.04, pitch=2, bend=6, neck=20, head=8, ears=(30, 30), tail=70, FL=(.10, 0, 0, 0), FR=(-.03, 0, 0, 0), RL=(.05, 0, 0, 0), RR=(-.04, 0, 0, 0)), P(z=.0, neck=25, head=3, arch=-4, ears=(-18, -18), tail=92, FL=(.02, 0, 0, 0), FR=(-.03, 0, 0, 0), RL=(-.04, 0, 0, 0), RR=(.04, 0, 0, 0)),
         P(z=.0, neck=25, head=2, arch=-4, side=26, ears=(-18, 10), tail=96, FL=(.02, 0, 0, 0), FR=(-.03, 0, 0, 0), RL=(-.04, 0, 0, 0), RR=(.04, 0, 0, 0)), P(z=.002, neck=26, head=4, arch=-4, ears=(-18, -18), tail=92, FL=(.02, 0, 0, 0), FR=(.06, .165, 0, .75), RL=(-.04, 0, 0, 0), RR=(.04, 0, 0, 0))]
ALERT_PLAY = (0, 0, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1, 2, 2, 2, 2, 1, 1, 3, 1, 3, 1, 1, 1)


def fall(side):
    """The forelegs give way, the quarters sink, it rolls on to its side and lies as if asleep. side 1: legs to its right."""
    def lay(b): return [np.array(q, float) for q in b]
    legs = dict(FL=[40, -34, 62, -96, -116], FR=[30, -40, 44, -104, -128], RL=[48, -76, 24, 12], RR=[40, -80, 34, 26]); f = dict(neck=-84, arch=-8, head=-8, ears=(34, 34), tail=6)
    K = [P(z=-.09, pitch=-7, neck=14, head=16, ears=(50, 50), bend=6, FL=(.05, 0, 0, 0), FR=(-.07, 0, 24, 0), RL=(.03, 0, 0, 0), RR=(-.05, 0, 0, 0), tail=50),
         P(x=.05, z=-.30, pitch=-17, neck=6, head=6, ears=(50, 50), bend=8, FL=[42, -28, 62, -84, -104], FR=[36, -36, 44, -92, -112], RL=(.05, 0, 0, 0), RR=(-.06, 0, 12, 0), tail=30, roll=7),
         P(x=.08, z=-.47, pitch=-5, neck=-6, head=-4, ears=(40, 40), bend=9, FL=[44, -30, 56, -74, -92], FR=[38, -36, 48, -70, -88], RL=[72, -64, 18, 10], RR=[62, -72, 4, -8], tail=14, roll=34, limp=1, spread=(8, 4, 10, 4)),
         P(x=.09, z=-.60, neck=-20, head=-10, ears=(36, 36), bend=6, FL=[34, -42, 34, -36, -50], FR=[36, -38, 38, -26, -40], RL=[52, -56, 12, 2], RR=[52, -54, 14, 4], tail=8, roll=66, limp=1, spread=(10, 2, 12, 2)),
         P(x=.10, z=-.60, bend=5, roll=84, spread=(-15, 4, -15, 4), side=-10, limp=1, **legs, **f)]
    if side < 0:
        for i, p in enumerate(K):
            q = dict(p); q['FL'], q['FR'], q['RL'], q['RR'] = p['FR'], p['FL'], p['RR'], p['RL']; a, b, c, d = p['spread']; q.update(roll=-p['roll'], spread=(b, a, d, c)); K[i] = q
    return K


# ------------------------------------------------------------------ cattle: slow, heavy, always at ease; they are never harmed, so no fall
COW_WALK = {'F': ((41, -34, 22, 19, 44), (33, -48, 3, 1, 34), (25, -56, -21, -25, -8), (25, -54, -9, -56, -74), (32, -43, 17, -46, -60), (38, -34, 32, -10, -20), (41, -31, 31, 17, 20), (41, -32, 25, 22, 40)),
            'R': ((50, -36, 15, 40), (35, -47, 1, 34), (15, -55, -21, -2), (17, -59, -27, -38), (30, -61, -24, -48), (45, -55, -7, -26), (53, -43, 12, 10), (53, -36, 18, 36))}
def cow_walk(t, pull=0):
    # the heavy trunk rolls from side to side, the dewlap and the tail follow late
    return P(z=-.018 + .006 * c_(t, .18, 2) - .026 * pull, x=.045 * pull, pitch=.6 * c_(t, .05, 2) - 2.6 * pull, roll=2.2 * c_(t, .20), yaw=.4 * c_(t, .05), bend=1. * c_(t, .30, 2) + 2 * pull, neck=-3 - 19 * pull + (3.4 - pull) * c_(t, .02, 2), arch=2 + 9 * pull, head=-2 - 17 * pull - 2.6 * c_(t, .06, 2),
             swish=9 * c_(t, .10), flick=-10 * c_(t, .28), ears=(4 + 6 * c_(t, .1, 2), 4 + 6 * c_(t, .15, 2)), side=1.8 * c_(t, .3), flap=(.012 * c_(t, .16, 2), .034 * c_(t, .36)), push=tuple(.013 * c_(t, a) for a in (.23 + .32, .73 + .32, .32, .82)))
TROT_KEYS = {'F': ((44, -28, 26, 24, 48), (34, -47, 3, 0, 50), (24, -58, -26, -30, -6), (22, -58, -18, -76, -98), (30, -46, 16, -90, -118), (40, -32, 42, -44, -62), (45, -24, 40, 12, 4), (45, -24, 32, 28, 34)),
             'R': ((56, -30, 18, 46), (37, -46, 0, 44), (8, -54, -28, -8), (6, -62, -42, -62), (24, -72, -44, -84), (48, -65, -20, -56), (61, -47, 6, -6), (60, -32, 22, 30))}
TROT_KEYS = {k: tuple(tuple(.62 * a + .38 * b for a, b in zip(p, q)) for p, q in zip(TROT_KEYS[k], COW_WALK[k])) for k in 'FR'}      # low, heavy steps
def cow_trot(t):
    # two beats: right fore with left hind, left fore with right hind; it hardly leaves the ground
    return P(z=-.030 - .017 * c_(t, .22, 2), pitch=.4 + 1. * c_(t, .1, 2), roll=3.2 * c_(t, .2), yaw=.5 * c_(t, .1), bend=2. * c_(t, .92, 2), neck=1 + 3.2 * c_(t, .30, 2), arch=2, head=-1 + 2.4 * c_(t, .34, 2), tail=78 + 8 * c_(t, .3, 2), swish=14 * c_(t, .4), flick=18 * c_(t, .6), ears=(26 + 8 * c_(t, .4, 2), 26 + 8 * c_(t, .4, 2)), side=2.5 * c_(t, .3),
             flap=(.020 * c_(t, .30, 2), .050 * c_(t, .40)), push=(.012 * c_(t, .72), .012 * c_(t, .22), .012 * c_(t, .22), .012 * c_(t, .72)))
def cattle_gait(name):
    if name == 'walk': return Gait(.98, {'RL': 0., 'FL': .24, 'RR': .5, 'FR': .74}, {'F': .65, 'R': .65}, {'F': -.02, 'R': .03}, COW_WALK, cow_walk, {'F': .040, 'R': .034}, WALK_N)
    if name == 'pull': return Gait(.88, {'RL': 0., 'FL': .24, 'RR': .5, 'FR': .74}, {'F': .68, 'R': .69}, {'F': -.065, 'R': -.025}, COW_WALK, lambda t: cow_walk(t, 1), {'F': .036, 'R': .030}, 12)
    if name == 'trot': return Gait(1.36, {'RL': 0., 'FR': .02, 'RR': .5, 'FL': .52}, {'F': .45, 'R': .47}, {'F': -.045, 'R': .02}, TROT_KEYS, cow_trot, {'F': .062, 'R': .052}, RUN_N)


CALM_COW = dict(FL=(.03, 0, 0, 0), FR=(-.04, 0, 0, 0), RL=(-.06, 0, 0, 0), RR=(.05, 0, 0, 0), z=-.006, neck=0, head=0, arch=2)
def K_(**k): return P(**{**CALM_COW, **k})
# 0 calm; 1, 2 chewing; 3, 4 the head goes round to the left, 5, 6 to the right; 7, 8 ears; 9-11 the tail swings; 12 the head lowered
COW_STAND = [K_(), K_(jaw=(9, 5)), K_(jaw=(-8, 9)), K_(side=26, neck=2), K_(side=56, neck=3, tilt=3), K_(side=-24, neck=2), K_(side=-54, neck=3, tilt=-3), K_(ears=(48, 0), earturn=(20, 0), tilt=4), K_(ears=(0, 48), earturn=(0, 20), tilt=-4),
             K_(swish=34, flick=30), K_(swish=-10, flick=-46), K_(swish=-38, flick=-24, tail=14), K_(neck=-15, head=-8, arch=6, ears=(16, 16))]
COW_STAND_PLAY = (0, 1, 2, 2, 1, 2, 2, 1, 2, 2, 1, 7, 2, 1, 0, 0,  0, 0, 3, 4, 4, 4, 4, 4, 4, 4, 3, 0, 0, 0, 0, 0,  0, 0, 5, 6, 6, 6, 6, 6, 6, 6, 5, 0, 0, 0, 0, 0,  0, 9, 10, 11, 10, 9, 0, 0, 0, 8, 0, 8, 0, 0, 0, 0,  0, 0, 12, 12, 12, 7, 12, 12, 12, 12, 0, 1, 2, 2, 1, 0)
FEED_COW = dict(FL=(.150, 0, -3, 0), FR=(-.115, 0, 14, .10), RL=(-.06, 0, 0, 0), RR=(.05, 0, 0, 0), x=.01, z=-.075, pitch=-7, chest=-8, neck=-88, arch=-14, head=-18, push=(.040, .035, 0, 0), ears=(12, 12))
def F_(**k): return P(**{**FEED_COW, **k})
COW_GRAZE = [F_(), F_(neck=-83, head=-12, side=6, jaw=(6, 8)), F_(neck=-85, head=-18, side=15, ears=(36, 6), jaw=(-5, 10)), F_(neck=-87, head=-21, side=-12, swish=34, flick=28), F_(neck=-86, head=-20, side=-9, swish=-30, flick=-44, jaw=(5, 8), ears=(6, 36)), blend(K_(), F_(), .30), blend(K_(), F_(), .68)]
# drinking: forelegs a little apart, muzzle stretched to the water, now and then lifted
WATER = dict(FEED_COW, FL=(.10, 0, 0, 0), FR=(.05, 0, 0, 0), spread=(5, 5, 0, 0), z=-.085, x=.03, neck=-86, arch=-14, head=-6, ears=(4, 4))
def W_(**k): return P(**{**WATER, **k})
COW_DRINK = [W_(), W_(neck=-84.5, jaw=(0, 5), ears=(30, 30)), W_(swish=32, flick=28, jaw=(0, 3)), W_(neck=-55, arch=-10, head=-2, jaw=(6, 8)), blend(K_(), W_(), .30), blend(K_(), W_(), .66)]
COW_DRINK_PLAY = (0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0,  0, 0, 1, 0, 2, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0,  0, 0, 1, 0, 0, 1, 0, 3, 3, 3, 3, 3, 0, 0, 1, 0)
# lying down: first the knees, then the quarters; then it rests on its breast and one hip, the forelegs folded under it, both hind legs out to one side, and chews.
# Getting up is the same backwards, quarters first, as all cattle do.
UNDER = dict(FL=[28, -62, 85, -96, -112], FR=[30, -58, 82, -94, -110], RL=[42, -68, 80, 74], RR=[56, -74, 84, 80])
LAID = dict(z=-.46, pitch=1.5, roll=9, bend=5, neck=16, arch=2, head=4, push=(.075, .075, .02, .02), spread=(3, 5, 34, -26), limp=1, tails=[(4, 14, 0), (8, 10, 0), (28, -30, 0), (30, -40, 0)], **UNDER)
def L_(**k): return P(**{**LAID, **k})
KNEEL = P(z=-.165, x=.0, pitch=-13, chest=-4, bend=5, neck=8, head=0, FL=[34, -34, 40, -84, -100], FR=[36, -40, 47, -80, -98], RL=(.03, 0, 0, 0), RR=(.10, 0, 0, 0), swish=8, push=(.03, .03, 0, 0), ears=(14, 14))
SINK = P(z=-.250, x=.0, pitch=-13, roll=2, bend=7, neck=5, head=0, FL=[30, -58, 80, -94, -110], FR=[32, -55, 78, -92, -108], RL=(.00, 0, 0, 0), RR=(.08, 0, 0, 0), push=(.04, .04, 0, 0), spread=(3, 5, 4, -2), swish=8, ears=(16, 16))
# 0 at rest; 1, 2 chewing; 3, 4 looks round; 5 ear; 6 asleep with the head laid back along the flank; 7 half way there; 8, 9 going down
COW_LIE = [L_(), L_(jaw=(9, 5)), L_(jaw=(-8, 9)), L_(side=26, neck=17), L_(side=-40, neck=17), L_(ears=(48, 0), earturn=(20, 0), tilt=4), L_(side=112, neck=-52, arch=0, head=-30, ears=(26, 26)), L_(side=66, neck=-22, arch=4, head=-12, ears=(16, 16)), KNEEL, SINK]
COW_LIE_PLAY = (0, 1, 2, 2, 1, 2, 2, 1, 2, 2, 1, 2, 2, 1, 5, 0,  0, 1, 2, 2, 1, 5, 2, 5, 1, 2, 2, 1, 2, 2, 1, 0,  0, 3, 3, 3, 3, 3, 3, 0, 0, 4, 4, 4, 4, 5, 0, 0,  0, 7, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 0)


# the buffalo in the river, up to the shoulders: the head low, the muzzle just over the water; chews, looks round, flaps the ears, dips the nose, dozes with the chin on the water, tosses the head at the flies
def B_(**k): return P(**{**CALM_COW, **dict(neck=-14, head=33, arch=4), **k})
# 0 at rest; 1, 2 chewing; 3, 4 looks left; 5, 6 right; 7, 8, 9 ears; 10 nose in the water, 11 on the way; 12 dozing; 13 the head thrown up, 14 back over the flank; 15 a breath deeper
RIVER = [B_(), B_(jaw=(9, 5)), B_(jaw=(-8, 9)), B_(side=28), B_(side=58, tilt=4), B_(side=-26), B_(side=-54, tilt=-4), B_(ears=(46, 0), earturn=(22, 0), tilt=5), B_(ears=(0, 46), earturn=(0, 22), tilt=-5), B_(ears=(34, 34), neck=-12),
         B_(neck=-26, head=24), B_(neck=-20, head=28), B_(neck=-20, head=36, ears=(20, 20), z=-.016), B_(neck=4, head=46, ears=(30, 30)), B_(side=74, neck=-4, head=34, tilt=16, ears=(40, 10)), B_(z=-.020)]
RIVER_PLAY = (0, 1, 2, 2, 1, 2, 2, 1, 2, 2, 1, 7, 2, 1, 15, 15,  0, 3, 4, 4, 4, 4, 4, 4, 9, 4, 4, 3, 0, 0, 15, 15,  0, 5, 6, 6, 6, 6, 8, 6, 6, 5, 0, 1, 2, 2, 1, 0,  0, 11, 10, 10, 10, 10, 10, 11, 13, 13, 9, 0, 0, 15, 15, 0,
              0, 12, 12, 12, 12, 12, 7, 12, 12, 12, 12, 12, 12, 12, 12, 0,  0, 3, 14, 14, 3, 14, 14, 3, 0, 9, 0, 9, 0, 0, 15, 15)


def cattle_moves(name):
    M = dict(stand=COW_STAND, graze=COW_GRAZE, drink=COW_DRINK, lie=COW_LIE) if name != 'oxteam' else dict(stand=COW_STAND[:3])
    for g in ('walk', 'trot') if name[:3] == 'cow' else ('walk', 'trot', *(('pull',) if LOOK else ())) if name == 'ox' else ('pull',): G_ = cattle_gait(g); M[g] = [(G_, i / G_.n) for i in range(G_.n)]
    return M, dict(stand=COW_STAND_PLAY, graze=GRAZE_PLAY, drink=COW_DRINK_PLAY, lie=COW_LIE_PLAY)


# ------------------------------------------------------------------ goats and sheep: the deer's joints, shorter and quicker steps, the head lower
def small_moves(kind):
    sheep = kind[:2] == 'sh'; low = 7 if sheep else 4; still = lambda p: dict(p, neck=p['neck'] - low - 2, z=p['z']); down = dict(z=-.105, pitch=-11, chest=-9, arch=-11)
    stand = [still(p) for p in STAND]
    if not sheep: stand = [dict(p, tail=p['tail'] + 58) for p in stand]
    else: stand = [dict(p, tail=min(p['tail'], 8)) for p in stand]
    graze = [dict(p, **down, neck=p['neck'] + 15, head=p['head'] - 4, tail=(p['tail'] if sheep else p['tail'] + 50)) for p in GRAZE[:5]]; graze += [blend(stand[0], graze[0], .30), blend(stand[0], graze[0], .68)]
    def walk(t): b = walk_body(t, neck=-3 - low, nod=.9); return dict(b, tail=2 if sheep else 58, ears=(4 + 7 * c_(t, .2, 2), 4 + 7 * c_(t, .25, 2)))
    def run(t): b = run_body(t); return dict(b, neck=b['neck'] + 12, tail=30 + 10 * c_(t, .1, 2) if sheep else 104, ears=(18 + 22 * c_(t, .2), 18 + 22 * c_(t, .2)))
    M = dict(stand=stand, graze=graze); W_ = Gait(.94, {'RL': 0., 'FL': .23, 'RR': .5, 'FR': .73}, {'F': .63, 'R': .64}, {'F': -.025, 'R': .025}, WALK_KEYS, walk, {'F': .050, 'R': .045}, WALK_N); R_ = Gait(2.25, RUN_LAND, {'F': .24, 'R': .25}, {'F': -.060, 'R': .0}, RUN_KEYS, run, {'F': .10, 'R': .10}, RUN_N)
    for g, G_ in (('walk', W_), ('run', R_)): M[g] = [(G_, i / G_.n) for i in range(G_.n)]
    if sheep: M['die'] = ['fall%d' % i for i in range(5)]
    return M, dict(stand=STAND_PLAY, graze=GRAZE_PLAY)


# ------------------------------------------------------------------ the blackbuck: the deer's steps, and its long flat run
def buck_moves(kind):
    M = dict(stand=[dict(p, tail=p['tail'] * .5) for p in STAND], graze=[dict(p, neck=p['neck'] + 5, z=p['z'] - .02) for p in GRAZE])
    for g, k in (('walk', 'walk'), ('run', 'run')): G_ = gait(kind, k); M[g] = [(G_, i / G_.n) for i in range(G_.n)]
    return M, dict(stand=STAND_PLAY, graze=GRAZE_PLAY)


# ------------------------------------------------------------------ the dog
DLAID = dict(z=-.48, pitch=4, bend=4, neck=4, head=6, FL=[34, -66, 84, 88, 90], FR=[30, -62, 80, 86, 90], RL=[66, -74, 78, 84], RR=[72, -78, 80, 86], spread=(4, 6, 16, 10), limp=1, tail=-62, swish=30)
def D_(**k): return P(**{**DLAID, **k})
SAT = dict(z=-.300, x=-.02, pitch=41, bend=16, chest=2, neck=-8, head=2, FL=(-.060, 0, 0, 0), FR=(-.085, 0, 0, 0), RL=[98, -58, 74, 84], RR=[96, -56, 72, 84], spread=(0, 0, 12, 12), tail=-42)
def S_(**k): return P(**{**SAT, **k})
def scratching(t):     # the left hind foot goes to the neck and works there; the head leans down to it
    c = c_(t, 0); return S_(roll=-9, bend=22, neck=-34, side=44, tilt=-24, head=-8, ears=(26, 6), RL=[137 + 4 * c, 92 + 15 * c, 164 + 9 * c, 176 + 9 * c], spread=(0, 0, 24, 14), swish=-14)
def dog_moves():
    still = lambda p: dict(p, neck=p['neck'] - 10, z=p['z'], tail=0, ears=tuple(e * .5 for e in p['ears'])); stand = [still(p) for p in STAND[:8]] + [dict(still(STAND[0]), swish=q, tail=4) for q in (30, 0, -30)]
    lie = [D_(), D_(side=34, neck=8, earturn=(10, -6)), D_(side=-40, neck=8, earturn=(-6, 10)), D_(neck=-38, head=-8, z=-.485), D_(neck=-38, head=-8, ears=(30, 0), z=-.485), D_(neck=-72, head=17, side=6), D_(neck=10, head=16)]
    def walk(t): b = walk_body(t, neck=-14, nod=.8); return dict(b, tail=2 + 3 * c_(t, .1, 2), swish=10 * c_(t, .2), ears=(3, 3))
    def run(t): b = run_body(t); return dict(b, neck=b['neck'] + 4, tail=-46 + 8 * c_(t, .2), swish=4 * c_(t, .3), ears=(34, 34))
    W_ = Gait(1.02, {'RL': 0., 'FL': .20, 'RR': .5, 'FR': .70}, {'F': .60, 'R': .61}, {'F': -.025, 'R': .025}, WALK_KEYS, walk, {'F': .055, 'R': .050}, WALK_N); R_ = Gait(2.45, RUN_LAND, {'F': .22, 'R': .23}, {'F': -.060, 'R': .0}, RUN_KEYS, run, {'F': .10, 'R': .10}, RUN_N)
    M = dict(stand=stand, sit=[S_(), S_(side=36, neck=-5), S_(side=-40, neck=-5), S_(jaw=(0, 8), head=8, neck=-4), S_(ears=(30, 0), tilt=8)], lie=lie, scratch=[scratching(i / 4) for i in range(4)] + [S_()]); M['walk'] = [(W_, i / WALK_N) for i in range(WALK_N)]; M['trot'] = [(R_, i / RUN_N) for i in range(RUN_N)]
    return M, dict(stand=(0, 0, 0, 7, 0, 7, 0, 0, 0, 0, 8, 9, 10, 9, 8, 9,  0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 2, 1, 0, 0, 0, 0,  0, 4, 5, 6, 6, 6, 6, 6, 6, 6, 5, 4, 0, 0, 0, 0), sit=(0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 4, 0, 4, 0, 0, 0,  0, 0, 3, 3, 3, 3, 3, 3, 3, 0, 0, 2, 2, 2, 2, 0),
                   lie=(0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 6, 6, 6, 0,  0, 0, 2, 2, 2, 2, 2, 0, 0, 0, 3, 3, 3, 3, 3, 0,  0, 3, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 3, 0,  0, 3, 5, 5, 5, 5, 3, 4, 3, 4, 3, 3, 5, 5, 3, 0), scratch=(4, 4, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 4, 4))


# ------------------------------------------------------------------ the langur: mostly he sits, knees up, hands on them, eats, looks about, scratches, nods off
PERCH = dict(z=-.52, pitch=58, bend=20, chest=-6, neck=-46, head=2, FL=[92, -26, 64, 50, 22], FR=[92, -32, 68, 54, 26], RL=[122, -8, 78, 88], RR=[118, -10, 78, 88], spread=(5, 5, 14, 14), limp=1, seated=1, ears=(0, 0))
def M_(**k): return P(**{**PERCH, **k})
EATS = [92, 12, 160, 186, 212]
def langur_moves():
    still = lambda p: dict(p, neck=p['neck'] - 22, tail=0, swish=p['swish'] * .3, ears=(0, 0), earturn=(0, 0)); stand = [still(p) for p in STAND[:7]]
    # 0 rest; 1, 2 left; 3, 4 right; 5 hand on its way to the mouth, 6 there, 7 chews; 8, 9 scratches his side; 10 nods off; 11 looks up
    sit = [M_(), M_(side=36), M_(side=72, neck=-42), M_(side=-36), M_(side=-70, neck=-42), M_(FR=[92, -6, 108, 108, 110], head=-4), M_(FR=EATS, head=-6, neck=-50), M_(FR=[92, 8, 144, 158, 172], head=-2), M_(FL=[80, -28, 92, 110, 130], side=26, tilt=8, neck=-52), M_(FL=[80, -40, 70, 96, 120], side=26, tilt=8, neck=-52), M_(neck=-70, head=-26), M_(neck=-34, head=24)]
    def walk(t): b = walk_body(t, neck=-24, nod=.5); return dict(b, tail=0, swish=5 * c_(t, .2), ears=(0, 0), z=b['z'] - .015)
    def run(t): b = run_body(t); return dict(b, neck=b['neck'] - 4, tail=-12 + 12 * c_(t, .2), swish=0, ears=(0, 0))
    W_ = Gait(.98, {'RL': 0., 'FL': .24, 'RR': .5, 'FR': .74}, {'F': .62, 'R': .63}, {'F': -.025, 'R': .025}, WALK_KEYS, walk, {'F': .050, 'R': .045}, WALK_N); R_ = Gait(2.20, RUN_LAND, {'F': .24, 'R': .25}, {'F': -.060, 'R': .0}, RUN_KEYS, run, {'F': .10, 'R': .10}, RUN_N)
    M = dict(sit=sit, stand=stand); M['walk'] = [(W_, i / WALK_N) for i in range(WALK_N)]; M['trot'] = [(R_, i / RUN_N) for i in range(RUN_N)]
    return M, dict(sit=(0, 0, 0, 1, 2, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0, 0,  0, 5, 6, 6, 7, 6, 7, 6, 6, 7, 6, 7, 5, 0, 0, 0,  0, 0, 3, 4, 4, 4, 4, 4, 3, 0, 0, 11, 11, 11, 0, 0,  0, 8, 9, 8, 9, 8, 9, 8, 9, 0, 0, 0, 0, 1, 1, 0,  0, 0, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 0, 0, 0),
                   stand=(0, 0, 0, 1, 2, 3, 3, 3, 3, 2, 1, 0, 0, 0, 0, 0,  0, 0, 4, 5, 6, 6, 6, 6, 5, 4, 0, 0, 0, 0, 0, 0))


def moves(kind):
    """name -> list of (pose or (gait, moment)); and how the still ones are played, in eighths of a second."""
    if kind in ('buck', 'doe'): return buck_moves(kind)
    if kind == 'dog': return dog_moves()
    if kind == 'langur': return langur_moves()
    if kind[:2] in ('go', 'sh'): return small_moves(kind)
    if kind == 'buffalo': return dict(lie=RIVER), dict(lie=RIVER_PLAY)
    if kind[:2] in ('co', 'ox'): return cattle_moves(kind)
    M = dict(stand=STAND, graze=GRAZE, alert=ALERT)
    for g in ('walk', 'run'): G_ = gait(kind, g); M[g] = [(G_, i / G_.n) for i in range(G_.n)]
    M['die'] = ['fall%d' % i for i in range(5)]; return M, dict(stand=STAND_PLAY, graze=GRAZE_PLAY, alert=ALERT_PLAY)
