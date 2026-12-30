"""How every horseman stands, rides, fights, takes a blow and falls: horse and rider together, each unit its own way.

A movement is a list of key poses (frame, horse, rider); frames between two keys are blended.
Horse: x, y, z, pitch (nose down +), roll, neck, head (up +), side (neck bent left +), tail (raised), swish, ears (left, right laid back)
  and for every leg where its hoof is, counted from where it stands at rest: (ahead, lift, toe tipped down). The leg bends itself to reach it,
  so a standing hoof stays on its spot whatever the body does. In the fall the legs are given as joint angles instead (four numbers).
Rider: a pose of people.py (P) for the upper body; sx, sz: how far he shifts ahead and up out of the saddle, with his feet staying where they are.
The rider keeps himself upright: only a part of the horse's pitch reaches him.
An attack has 9 frames in 0.72 s. The blow lands in frame 4, which the game shows at 0.32 s. Attacks begin and end in the guard.
"""
from core import *
from people import LIKE, P, SETS, TIMES, TWIN, ND, NR, NW, DIE, POOL, SCALE, HIPZ, THIGH, SHIN, NOCK, apply, at
import horse
from horse import FORE, HIND, REST, PLACE, H, GALLOP

WHO = ('horseman', 'companion', 'alexander', 'ashoka', 'rajput', 'ghuridarcher', 'ghuridlancer', 'prithviraj')
PACE = 3.9            # walk frames per tile covered, as in js/sprites.js
SEG = {'F': [math.dist(a, b) * H for a, b in zip(FORE, FORE[1:])], 'R': [math.dist(a, b) * H for a, b in zip(HIND, HIND[1:])]}
ZC = .74 * H
FOLD = {'F': (np.array(REST['F']) + np.cumsum((36, 34, -108, -44)), .46), 'R': (np.array((34., -80., -44., -84.)), .34)}      # a leg drawn up, and how high the hoof then is


# ------------------------------------------------------------------ legs that find the ground
def shoulder(n, p):
    """Where the top of a leg is, for a body moved and tipped as in p."""
    (x, z), a = PLACE[n][0][0], R(p['pitch']); x, z = x * H, z * H - ZC; return np.array((p['x'] + x * math.cos(a) + z * math.sin(a), ZC + p['z'] - x * math.sin(a) + z * math.cos(a)))


def leg(n, p, target, hint, toe=None):
    """Bends a leg from the posture `hint` (angle of each bone, forward of straight down) until its hoof is at target. toe: tilt of the hoof on the ground."""
    L = np.array(SEG[n[0]]); S = shoulder(n, p); w = np.array(hint, float); flat = toe is not None
    if flat: w[3] = REST[n[0]][3] - toe
    for _ in range(40):
        a = np.radians(w); e = target - S - np.array(((L * np.sin(a)).sum(), -(L * np.cos(a)).sum()))
        if np.hypot(*e) < .001: break
        J = np.array((L * np.cos(a), L * np.sin(a))); 
        if flat: J[:, 3] = 0
        else: J[:, 2] += J[:, 3]; J[:, 3] = 0
        J = J * np.array((1, .8, 1.1, 1)); d = J.T @ np.linalg.solve(J @ J.T + np.eye(2) * .002, e); d = np.degrees(d) * np.array((1, .8, 1.1, 1)); d = np.clip(d, -12, 12); w[:3] += d[:3]
        if not flat: w[3] += d[2]
        if n[0] == 'F': w[2] = min(w[2], w[1] + 6)                      # a knee does not bend forward
        else: w[2] = max(w[2], w[1] + 8)                                # nor a hock backward
    return w


def turns(n, w, pitch):
    d = np.array(w) + pitch - REST[n[0]]; return tuple(d - np.r_[0, d[:-1]])


def planted(p):
    """Horse pose with hooves -> joint turns for horse.Beast.pose."""
    legs, spread = {}, {}
    for n in PLACE:
        q = p[n]
        if len(q) == 4: legs[n] = q; continue
        k = n[0]; x, z = PLACE[n][0][4]; f, top = FOLD[k]; u = min(1, q[1] / top); hint = np.array(REST[k]) * (1 - u) + f * u
        legs[n] = turns(n, leg(n, p, np.array((x * H + q[0], z * H + q[1])), hint, q[2] if q[1] < .12 else None), p['pitch']); spread[n] = -p['roll'] - math.degrees(math.atan2(p['y'], .78 * H))
    return dict({k: p[k] for k in ('x', 'y', 'z', 'pitch', 'roll', 'yaw', 'neck', 'head', 'side', 'tail', 'swish', 'ears')}, legs=legs, spread={**spread, **p['spread']} if p['spread'] else spread)


# ------------------------------------------------------------------ the gallop
DUTY = .30                                                     # part of the stride a hoof is on the ground
LAND = {'RL': 0., 'RR': .12, 'FL': .32, 'FR': .46}             # four beats: left hind, right hind, left fore, right fore; then all four are gathered in the air
STRIDE = NW / PACE / .88                                       # ground covered in one stride
REACH = {'F': .03, 'R': .10}                                    # middle of the stance, from the resting place


def gallop(t, neck=0, gather=1.):
    c = lambda a: math.cos(2 * math.pi * (t - a))
    p = HO(z=-.035 + .040 * c(.88) * gather, pitch=-4.6 * c(.10) * gather, neck=-10 + neck + 8 * c(.02), head=6 - 5 * c(.06), tail=36 + 9 * c(.55), swish=5 * c(.3), ears=(26, 26), roll=1.2 * c(.2)); legs = {}
    for n in PLACE:
        k = n[0]; q = (t - LAND[n]) % 1; x0, z0 = PLACE[n][0][4]; c0 = x0 * H + REACH[k] + STRIDE * DUTY / 2
        w = lambda q: np.radians(0) + np.array(REST[k]) + np.cumsum(horse.stride(k, .25 * q / DUTY if q < DUTY else .25 + .75 * (q - DUTY) / (1 - DUTY), 1))
        if q < DUTY + .001: a = leg(n, p, np.array((c0 - STRIDE * q, z0 * H)), w(q) - p['pitch'], (0, 0, 34)[min(2, int(q / DUTY * 3))] * min(1, max(0, q / DUTY - .55) / .4) if q > .5 * DUTY else -10 * (1 - 2 * q / DUTY))
        else:
            a = w(q) - p['pitch']; L = np.array(SEG[k]); S = shoulder(n, p); u = (q - DUTY) / (1 - DUTY); at_ = S + np.array(((L * np.sin(np.radians(a))).sum(), -(L * np.cos(np.radians(a))).sum()))
            # the end of the swing runs into the next footfall, its beginning out of the last one
            free = at_.copy(); free[1] = max(free[1], z0 * H + .10 * math.sin(math.pi * u) ** .6)
            for near, spot in ((max(0, 1 - u / .22), (c0 - STRIDE * (DUTY + .05), z0 * H + .05)), (max(0, 1 - (1 - u) / .22), (c0 + .03, z0 * H + .05))): free = free * (1 - near) + np.array(spot) * near
            a = leg(n, p, free, a)
        legs[n] = turns(n, a, p['pitch'])
    return dict(p, **legs)


# ------------------------------------------------------------------ poses
_HO = dict(x=0, y=0, z=0, pitch=0, roll=0, yaw=0, neck=0, head=0, side=0, tail=0, swish=0, ears=(0, 0), FL=(0, 0, 0), FR=(0, 0, 0), RL=(0, 0, 0), RR=(0, 0, 0), spread=None)
def HO(**k): return dict(_HO, **k)
def HG(**k): return HO(**{**dict(z=-.012, neck=9, head=-13, tail=14, ears=(10, 10), FL=(.07, 0, 0), FR=(-.05, 0, 0), RL=(.08, 0, 0), RR=(-.06, 0, 0)), **k})      # on the bit, legs under him: ready to go
def RI(**k): return dict(dict(P(), sx=0, sz=0, rein=0, pull=(0, 0, 0)), **k)


def both(*keys):
    """keys: (frame, horse, rider)"""
    a, b = [(f, {k: v for k, v in h.items() if v is not None}) for f, h, _ in keys], [(f, r) for f, _, r in keys]
    def go(i, n):
        h, r = dict(_HO, **at(a, i)), dict(at(b, i)); near = min(b, key=lambda q: (abs(q[0] - i), -q[0]))[1]
        for k in ('draw', 'ikR', 'ikL', 'armR', 'armL', 'loose', 'rein'): r[k] = near[k]      # these are on or off
        return h, r
    return go


def loop(n, *keys): f0, h0, r0 = keys[0]; return both(*keys, (n, h0, r0))


# --- the horse while its rider only sits or waits. Pictures 0..5: at rest with a hind leg eased; ears and tail; tail to the other side; head going up; tossed; a forehoof lifted
EASE = dict(RL=(.10, .030, 42), z=-.012, roll=-1.6, y=-.010, pitch=.6)
IDLE = (HO(**EASE, neck=2, head=-5), HO(**EASE, neck=0, head=-6, side=5, swish=22, tail=9, ears=(34, 4)), HO(**EASE, neck=-3, head=-6, side=-4, swish=-20, tail=8, ears=(4, 34)),
        HO(neck=10, head=-20, z=-.006, tail=6, swish=-6, ears=(20, 20), roll=.4), HO(neck=17, head=10, z=0, pitch=-1.2, tail=10, swish=8, ears=(38, 38), side=3), HO(neck=8, head=-16, z=-.010, pitch=.8, side=-3, FR=(.10, .15, 30), ears=(0, 0), swish=6, tail=4))
IDLE_PLAY = (0, 0, 0, 1, 2, 0, 0, 0, 0, 3, 4, 3, 4, 0, 0, 0, 1, 1, 0, 0, 5, 0, 5, 0, 0, 2, 1, 0)      # 28 steps of a fifth of a second
GUARD_PLAY = (0, 1, 2, 1)
GUARD = (HG(), HG(x=-.03, z=-.024, pitch=-1.6, neck=14, head=-19, swish=14, ears=(26, 26), side=3), HG(x=-.045, z=-.018, pitch=-2.6, neck=19, head=-6, swish=-10, ears=(36, 36), FL=(.10, .13, 24), roll=-1, side=-2))


# --- horse's part in the blows
def lunge(up=1., go=.15, drop=1.):
    """Sits back, lifts the forehand, throws itself forward on to it."""
    return {0: HG(), 1: HG(x=-.05, z=-.045, pitch=-6 * up, neck=16, head=-22, tail=22, ears=(40, 40), FL=(.08, .10, 20), FR=(.0, .02, 10)), 2: HG(x=-.07, z=-.02 + .02 * up, pitch=-15 * up, neck=17, head=-24, tail=30, ears=(50, 50), FL=(.16, .20 + .16 * up, 0), FR=(.08, .13 + .14 * up, 0)),
            3: HG(x=.04 + go * .3, z=-.01, pitch=-7 * up, neck=2, head=-8, tail=34, ears=(56, 56), FL=(.30, .10, 0), FR=(.20, .16, 0), RR=(-.06, 0, 12)), 4: HG(x=go, z=-.050 * drop, pitch=3.4 * drop, neck=-14, head=2, tail=32, ears=(60, 60), FL=(.33, 0, 0), FR=(.20, 0, 0), RR=(-.06, 0, 30), RL=(.08, 0, 14)),
            5: HG(x=go + .015, z=-.058 * drop, pitch=4 * drop, neck=-15, head=4, tail=26, ears=(56, 56), FL=(.33, 0, 0), FR=(.20, 0, 0), RR=(-.06, 0, 34), RL=(.08, 0, 18)), 6: HG(x=go * .7, z=-.035, pitch=1, neck=-2, head=-6, tail=22, ears=(40, 40), FL=(.22, .10, 16), FR=(.20, 0, 0), RR=(-.06, 0, 16)),
            7: HG(x=go * .3, z=-.026, pitch=-1.2, neck=8, head=-14, tail=17, ears=(24, 24), FL=(.09, .02, 0), FR=(.06, .10, 16)), 8: HG(x=.01, z=-.016, neck=10, head=-15, tail=15, ears=(14, 14))}


def brace(go=.06, side=10):
    """Steps in with the right fore and bends its neck out of the way of a blow on the right."""
    return {0: HG(), 1: HG(x=-.02, z=-.03, pitch=-2, neck=14, head=-18, side=side * .5, roll=1.5, ears=(30, 30), FR=(.05, .12, 20), tail=18), 2: HG(x=0, z=-.02, pitch=-3, neck=16, head=-18, side=side, roll=2, ears=(44, 44), FR=(.17, .14, 10), tail=22),
            3: HG(x=go * .7, z=-.03, pitch=0, neck=8, head=-14, side=side, roll=-1, ears=(50, 50), FR=(.22, .03, 0), tail=24, swish=10), 4: HG(x=go, z=-.052, pitch=2.4, neck=0, head=-8, side=side, roll=-3, y=-.02, ears=(54, 54), FR=(.20, 0, 0), RL=(.08, 0, 16), tail=22, swish=18),
            5: HG(x=go, z=-.056, pitch=2.6, neck=0, head=-6, side=side * .9, roll=-3, y=-.02, ears=(50, 50), FR=(.20, 0, 0), RL=(.08, 0, 18), tail=18, swish=10), 6: HG(x=go * .7, z=-.036, pitch=1, neck=6, head=-10, side=side * .5, roll=-1, FR=(.20, 0, 0), ears=(34, 34), tail=16),
            7: HG(x=go * .3, z=-.026, neck=9, head=-13, side=side * .2, FR=(.07, .09, 18), ears=(20, 20), tail=15), 8: HG(x=.01, z=-.016, neck=10, head=-14, ears=(13, 13))}


def rear(top=1., go=.12):
    """Stands up on its hind legs, strikes out with the forehooves and comes down hard."""
    return {0: HG(), 1: HG(x=-.10, z=-.05, pitch=-14 * top, neck=16, head=-26, tail=24, ears=(50, 50), FL=(.10, .20 * top, 0), FR=(.04, .12 * top, 0)), 2: HG(x=-.17, z=.055 * top, pitch=-33 * top, neck=15, head=-24, tail=30, ears=(60, 60), FL=(.10, .74 * top, 0), FR=(-.02, .60 * top, 0), RL=(.08, 0, 6), RR=(-.02, 0, 6)),
            3: HG(x=-.08, z=.045 * top, pitch=-26 * top, neck=4, head=-10, tail=34, ears=(64, 64), FL=(.30, .56 * top, 0), FR=(.34, .66 * top, 0), RR=(-.02, 0, 8)), 4: HG(x=go * .75, z=-.03, pitch=-5 * top, neck=-10, head=0, tail=36, ears=(60, 60), FL=(.34, .05, 0), FR=(.34, .10, 0), RR=(-.02, 0, 26)),
            5: HG(x=go, z=-.070, pitch=4.5, neck=-14, head=4, tail=24, ears=(50, 50), FL=(.28, 0, 0), FR=(.22, 0, 0), RR=(-.02, 0, 30), RL=(.08, 0, 14)), 6: HG(x=go * .7, z=-.045, pitch=2, neck=0, head=-6, tail=20, ears=(36, 36), FL=(.26, 0, 0), FR=(.12, .10, 16), RR=(-.02, 0, 12)),
            7: HG(x=go * .3, z=-.028, neck=8, head=-13, tail=17, ears=(22, 22), FL=(.13, .08, 16), RR=(-.04, 0, 0)), 8: HG(x=.01, z=-.016, neck=10, head=-15, tail=15, ears=(14, 14))}


def still(rear_=0.):
    """An archer's horse: stands like a rock and lowers its head out of the line of the shot, starts a little when the string snaps."""
    return {0: HG(), 1: HG(z=-.018, neck=2, head=-12, ears=(24, 24)), 2: HG(z=-.024, neck=-8, head=-8, ears=(36, 36), side=-4), 3: HG(z=-.026, neck=-10, head=-8, ears=(40, 40), side=-5), 4: HG(x=-.020, z=-.034, pitch=-1.4, neck=-6, head=-12, ears=(56, 56), side=-5, tail=22, swish=12),
            5: HG(x=-.024, z=-.030, pitch=-1.6, neck=0, head=-14, ears=(46, 46), side=-3, tail=20, swish=16), 6: HG(x=-.014, z=-.024, neck=6, head=-13, ears=(30, 30), tail=17, swish=4), 7: HG(x=-.005, z=-.018, neck=8, head=-13, ears=(20, 20)), 8: HG(ears=(14, 14), swish=-3)}


FLINCH = (HG(x=-.10, z=-.050, pitch=-5, neck=24, head=14, side=12, ears=(70, 70), tail=30, swish=-16, roll=2.5, FL=(.07, 0, 0), FR=(-.05, .07, 20)), HG(x=-.05, z=-.030, pitch=-2, neck=17, head=-6, side=5, ears=(46, 46), tail=20, swish=6, roll=1))


# --- the fall: struck, the knees go, the nose ploughs in, it rolls over its shoulder, slams down, legs flung out, settles
def fallen(t=1.): p = horse.collapse('horse', t); return HO(**{k: p[k] for k in ('pitch', 'roll', 'neck', 'head', 'y', 'tail', 'side', 'spread')}, **p['legs'])
_S0 = dict(FL=0., FR=0., RL=0., RR=0.)
def FA(sp=None, **k): return HO(**k, spread={**_S0, **(sp or {})})
DOWN = ((0, FA(pitch=-7, neck=22, head=16, side=10, tail=22, ears=(60, 60), swish=-14, FL=(14, 8, -20, 0), FR=(-4, 0, 0, 10), RL=(16, -14, 8, -4), RR=(8, -10, 8, -2))),
        (1, FA(pitch=6, neck=-4, head=8, side=8, tail=26, ears=(60, 60), roll=3, FL=(28, 34, -96, -30), FR=(18, 16, -52, -10), RL=(4, -14, 12, -4), RR=(-4, -10, 10, 2))),
        (2, FA(pitch=21, neck=-26, head=22, side=4, tail=34, ears=(50, 50), roll=9, FL=(34, 44, -132, -30), FR=(30, 40, -122, -30), RL=(-8, -8, 14, -10), RR=(-18, -4, 14, -18))),
        (3, FA(pitch=19, neck=-8, head=20, side=-8, tail=30, ears=(40, 40), roll=34, y=.02, sp=dict(FL=14, RL=8), FL=(30, 40, -118, -30), FR=(26, 40, -124, -30), RL=(14, -34, 30, -20), RR=(8, -40, 40, -30))),
        (4, FA(pitch=7, neck=4, head=0, side=-24, tail=26, ears=(30, 30), roll=70, y=.05, sp=dict(FL=24, RL=26, FR=22, RR=20), FL=(24, 22, -60, -20), FR=(24, 34, -92, -30), RL=(18, -34, 26, -10), RR=(26, -44, 36, -16))),
        (5, FA(pitch=-2, neck=14, head=14, side=8, tail=30, swish=20, ears=(20, 20), roll=92, y=.07, sp=dict(FL=-10, RL=-8, FR=20, RR=26), FL=(-6, 10, -18, 6), FR=(24, 8, -22, -6), RL=(-10, 2, 4, -6), RR=(28, -8, 4, -4))),
        (6, FA(pitch=0, neck=0, head=2, side=-14, tail=6, swish=6, ears=(10, 10), roll=84, y=.06, sp=dict(FL=-14, RL=-12, FR=6, RR=8), FL=(8, 18, -44, -20), FR=(16, 26, -62, -30), RL=(6, -10, 12, -16), RR=(20, -20, 12, -12))),
        (7, None))


# ------------------------------------------------------------------ riders. Reins in the left hand, unless both hands are needed (rein=1: they lie on the horse's neck)
L_ = dict(armL=1, oL=(.27, .07, .72), vL=(-.4, .8, -.8))
def rider(base): return lambda **k: RI(**{**base, **k})
def two(d=.26, **k):
    """Left hand on the shaft, d ahead of the right."""
    o, a = k['oR'], Vector(k['ax']).normalized(); return dict(k, armL=1, rein=1, oL=tuple(o[i] + a[i] * d / SCALE for i in range(3)))
def play(h, **r): keys = sorted((int(k[1:]), v) for k, v in r.items()); return both(*((f, h[f], v) for f, v in keys))
def waits(rest, *turned):
    """Idle: the rider looks about while the horse fidgets."""
    r = [rest(), rest(hy=24, hr=2, sp=5), rest(hy=30, sp=5), rest(sp=2, hy=4, head=3, pull=(-.02, 0, .02)), rest(sp=0, hy=0, head=4, pull=(-.04, 0, .04)), rest(hy=-24, sp=7, head=-6)]
    return [(IDLE[k], r[k]) for k in range(6)]


# --- horseman: bamboo lance in one hand. A thrust from the hip with the whole horse behind it; a stab from above the head
ho = rider(dict(**L_, armR=1, sp=5, oR=(.10, -.245, .70), vR=(-.7, -.6, -.6), ax=(.10, -.10, 1)))
hg = rider(dict(**L_, armR=1, sp=9, sy=-12, hy=10, oR=(.05, -.265, .70), vR=(-.9, -.6, -.5), ax=(.90, -.02, .36)))
lance_thrust = play(lunge(1, .16), f0=hg(), f1=hg(sy=-30, hy=26, sp=4, oR=(-.10, -.27, .74), ax=(1, .02, .10), vR=(-.7, -1, -.4)), f2=hg(sy=-44, hy=38, sp=1, oR=(-.19, -.27, .75), ax=(1, .05, .02), vR=(-.6, -1, -.3), sz=.03),
                    f3=hg(sy=-8, hy=4, sp=12, oR=(.12, -.23, .76), ax=(1, .02, -.05), vR=(-.5, -1, -.4), sx=.04, sz=.05), f4=hg(sy=34, hy=-24, sp=26, head=-6, oR=(.52, -.14, .79), ax=(1, .02, -.12), vR=(-.3, -.9, -.6), sx=.07, sz=.04, pull=(.05, 0, -.02)),
                    f5=hg(sy=36, hy=-26, sp=28, head=-6, oR=(.51, -.14, .77), ax=(1, .02, -.13), vR=(-.3, -.9, -.6), sx=.07, sz=.03, pull=(.05, 0, -.02)), f6=hg(sy=8, hy=-4, sp=17, oR=(.22, -.24, .74), ax=(1, 0, .04), sx=.03, sz=.01), f7=hg(sy=-8, hy=7, sp=11, oR=(.08, -.26, .71), ax=(.94, -.02, .27)), f8=hg(sp=9.5, oR=(.055, -.265, .70), ax=(.905, -.02, .34)))
_v = (-.2, -1, .3)
lance_stab = play(brace(.08, 12), f0=hg(), f1=hg(sy=-20, hy=20, sp=2, oR=(.00, -.30, .98), ax=(.98, 0, .14), vR=(-.6, -1, -.1), sz=.03), f2=hg(sy=-34, hy=30, sp=-5, oR=(-.08, -.24, 1.20), ax=(.94, .04, -.12), vR=_v, sz=.07, head=2),
                  f3=hg(sy=-6, hy=2, sp=10, sr=4, oR=(.14, -.24, 1.20), ax=(.88, .02, -.42), vR=_v, sz=.08, head=-8), f4=hg(sy=26, hy=-16, sp=30, sr=8, head=-14, oR=(.40, -.24, .94), ax=(.80, -.02, -.66), vR=(-.1, -1, .1), sz=.04, sx=.03, pull=(.03, 0, 0)),
                  f5=hg(sy=28, hy=-18, sp=33, sr=9, head=-14, oR=(.40, -.24, .89), ax=(.78, -.02, -.68), vR=(-.1, -1, .1), sz=.03, sx=.03, pull=(.03, 0, 0)), f6=hg(sy=6, hy=-2, sp=18, sr=4, oR=(.22, -.28, .95), ax=(.96, -.02, -.18), vR=(-.4, -1, -.1), sz=.01), f7=hg(sy=-6, hy=6, sp=11, oR=(.09, -.27, .79), ax=(.96, -.02, .20)), f8=hg(sp=9.5, oR=(.055, -.265, .71), ax=(.91, -.02, .33)))

# --- companion: the xyston in both hands. A long low thrust; both hands high, a stab over the horse's neck
co = rider(dict(**L_, armR=1, sp=4, oR=(.12, -.245, .72), vR=(-.7, -.6, -.6), ax=(.22, -.12, 1)))
def cg(**k): return RI(**two(k.pop('d', .30), **{**dict(armR=1, sp=10, sy=-26, hy=22, oR=(-.06, -.235, .74), vR=(-1, -.8, -.2), vL=(.1, 1, -.8), ax=(.95, .12, .20)), **k}))
xyston_low = play(lunge(.8, .20), f0=cg(), f1=cg(sy=-36, hy=32, sp=6, oR=(-.14, -.23, .77), ax=(1, .14, .10)), f2=cg(sy=-42, hy=38, sp=4, oR=(-.18, -.22, .80), ax=(1, .15, .03), sz=.03),
                  f3=cg(sy=-20, hy=14, sp=18, oR=(.02, -.21, .79), ax=(1, .10, -.03), sx=.04, sz=.05), f4=cg(sy=4, hy=-2, sp=34, head=-10, d=.24, oR=(.28, -.17, .76), ax=(1, .05, -.09), sx=.08, sz=.05), f5=cg(sy=5, hy=-3, sp=36, head=-12, d=.24, oR=(.28, -.17, .74), ax=(1, .05, -.10), sx=.08, sz=.04),
                  f6=cg(sy=-12, hy=8, sp=20, oR=(.08, -.22, .74), ax=(1, .09, .02), sx=.03, sz=.01), f7=cg(sy=-22, hy=18, sp=13, oR=(-.02, -.235, .74), ax=(.97, .11, .14)), f8=cg(sp=10.5, oR=(-.055, -.235, .74), ax=(.955, .12, .19)))
xyston_high = play(brace(.10, -8), f0=cg(), f1=cg(sy=-24, hy=20, sp=2, oR=(-.08, -.22, .98), ax=(.98, .16, .12), vR=(-.5, -1, .1), sz=.04), f2=cg(sy=-28, hy=24, sp=-6, d=.32, oR=(-.10, -.16, 1.16), ax=(.94, .18, -.12), vR=(-.4, -1, .4), vL=(.2, 1, 0), sz=.09),
                   f3=cg(sy=-14, hy=8, sp=10, head=-8, oR=(.06, -.14, 1.15), ax=(.86, .16, -.42), vR=(-.4, -1, .4), vL=(.2, 1, 0), sz=.10, sx=.03), f4=cg(sy=4, hy=0, sp=30, head=-16, d=.24, oR=(.20, -.12, .99), ax=(.78, .14, -.62), vR=(-.5, -1, .3), sz=.07, sx=.06), f5=cg(sy=4, hy=0, sp=33, head=-16, d=.24, oR=(.20, -.12, .94), ax=(.76, .14, -.64), vR=(-.5, -1, .3), sz=.06, sx=.06),
                   f6=cg(sy=-10, hy=6, sp=18, oR=(.05, -.17, .94), ax=(.95, .15, -.20), vR=(-.7, -1, 0), sz=.03), f7=cg(sy=-20, hy=16, sp=12, oR=(-.03, -.215, .81), ax=(.97, .13, .10)), f8=cg(sp=10.5, oR=(-.055, -.232, .75), ax=(.955, .12, .19)))

# --- Alexander: Bucephalas rears and strikes, the lance comes down with him; a low thrust, leaning far out
al = rider(dict(**L_, armR=1, sp=1, head=3, oR=(.16, -.27, .84), vR=(-.6, -.8, -.6), ax=(.30, -.16, 1)))
ag = rider(dict(**L_, armR=1, sp=6, sy=-16, hy=14, oR=(.02, -.29, .98), vR=(-.7, -1, -.2), ax=(.96, 0, .10)))
rear_stab = play(rear(1, .13), f0=ag(), f1=ag(sp=14, sy=-24, hy=20, oR=(-.02, -.28, 1.08), ax=(.96, .02, .10), sz=.04, sx=.02), f2=ag(sp=22, sy=-34, hy=28, oR=(-.04, -.23, 1.22), ax=(.95, .04, -.14), vR=_v, sz=.08, sx=.05, pull=(.04, 0, .06)), f3=ag(sp=24, sy=-10, hy=6, oR=(.12, -.23, 1.24), ax=(.86, .02, -.44), vR=_v, sz=.09, sx=.06, head=-8, pull=(.05, 0, .05)),
                 f4=ag(sp=34, sy=26, hy=-16, sr=5, head=-14, oR=(.44, -.21, .96), ax=(.84, 0, -.55), vR=(-.1, -1, .1), sz=.05, sx=.05), f5=ag(sp=32, sy=28, hy=-18, sr=6, head=-12, oR=(.44, -.21, .90), ax=(.82, 0, -.58), vR=(-.1, -1, .1), sz=.02, sx=.04), f6=ag(sp=18, sy=4, hy=0, sr=2, oR=(.22, -.26, .96), ax=(.98, 0, -.14), sz=.01), f7=ag(sp=10, sy=-10, hy=9, oR=(.07, -.285, .97), ax=(.98, 0, .05)), f8=ag(sp=6.5))
low_thrust = play(lunge(.5, .14), f0=ag(), f1=ag(sp=10, sy=-32, hy=28, sr=6, oR=(-.12, -.29, .86), ax=(1, .02, .03), vR=(-.7, -1, -.2)), f2=ag(sp=16, sy=-44, hy=38, sr=12, oR=(-.18, -.31, .74), ax=(1, .05, -.02), vR=(-.7, -1, 0)), f3=ag(sp=28, sy=-8, hy=4, sr=17, oR=(.14, -.31, .70), ax=(1, .03, -.08), vR=(-.5, -1, -.2), sx=.03, sz=.02),
                  f4=ag(sp=42, sy=30, hy=-22, sr=20, head=-16, oR=(.54, -.25, .62), ax=(.98, .02, -.18), vR=(-.3, -1, -.3), sx=.06, sz=.03, pull=(.05, 0, 0)), f5=ag(sp=43, sy=32, hy=-24, sr=20, head=-16, oR=(.53, -.25, .60), ax=(.98, .02, -.20), vR=(-.3, -1, -.3), sx=.06, sz=.02, pull=(.05, 0, 0)),
                  f6=ag(sp=24, sy=6, hy=-2, sr=10, oR=(.22, -.29, .76), ax=(1, 0, -.02), sx=.03), f7=ag(sp=12, sy=-9, hy=8, sr=3, oR=(.07, -.29, .92), ax=(.98, 0, .07)), f8=ag(sp=7, oR=(.025, -.29, .975)))

# --- Ashoka: overhand thrust with a full swing of the shoulder; the spear swept round from right to left at arm's length
ak = rider(dict(**L_, armR=1, sp=1, head=2, oR=(.15, -.265, .80), vR=(-.6, -.8, -.6), ax=(.05, -.10, 1)))
kg = rider(dict(**L_, armR=1, sp=5, sy=-14, hy=12, oR=(.08, -.285, .86), vR=(-.8, -.9, -.4), ax=(.72, -.10, .66)))
king_over = play(lunge(.6, .12), f0=kg(), f1=kg(sp=0, sy=-28, hy=26, oR=(-.05, -.29, 1.08), ax=(.92, -.02, .36), vR=(-.5, -1, 0)), f2=kg(sp=-7, sy=-44, hy=40, oR=(-.17, -.24, 1.20), ax=(.98, .06, .10), vR=(-.2, -1, .4), sz=.05), f3=kg(sp=10, sy=-10, hy=6, oR=(.12, -.22, 1.22), ax=(.97, .02, -.16), vR=_v, sz=.07, sx=.03),
                 f4=kg(sp=25, sy=32, hy=-22, head=-10, oR=(.49, -.15, 1.03), ax=(.95, .02, -.32), vR=(-.1, -1, .1), sz=.05, sx=.06, pull=(.04, 0, 0)), f5=kg(sp=28, sy=35, hy=-24, head=-10, oR=(.48, -.14, .98), ax=(.94, .02, -.36), vR=(-.1, -1, .1), sz=.04, sx=.06, pull=(.04, 0, 0)), f6=kg(sp=14, sy=8, hy=-4, oR=(.27, -.23, .95), ax=(.95, -.02, .14), sx=.02), f7=kg(sp=8, sy=-8, hy=7, oR=(.12, -.28, .88), ax=(.80, -.08, .55)), f8=kg(sp=5.5, ax=(.74, -.10, .64)))
sweep_ = play(brace(.05, 6), f0=kg(), f1=kg(sp=2, sy=-32, hy=28, oR=(.02, -.36, .92), ax=(.40, -.86, .34), vR=(-.6, -.6, -.8)), f2=kg(sp=-2, sy=-50, hy=44, oR=(-.10, -.40, .96), ax=(-.22, -.96, .24), vR=(-.6, -.3, -.9), sr=-4, sz=.02), f3=kg(sp=12, sy=-18, hy=12, oR=(.24, -.43, .92), ax=(.60, -.80, .02), vR=(-.4, -.6, -.9), sr=4, sz=.04),
                f4=kg(sp=22, sy=26, hy=-16, sr=6, head=-6, oR=(.46, -.16, .87), ax=(.98, .06, -.12), vR=(-.2, -.8, -.8), sz=.04, sx=.03), f5=kg(sp=21, sy=46, hy=-34, sr=4, head=-6, oR=(.38, .02, .90), ax=(.74, .66, .02), vR=(0, -1, -.6), sz=.03, sx=.03, pull=(-.04, .03, -.04)), f6=kg(sp=13, sy=22, hy=-14, oR=(.30, -.08, .95), ax=(.80, .42, .40), sz=.01, pull=(-.02, .02, -.02)), f7=kg(sp=8, sy=-4, hy=4, oR=(.16, -.24, .89), ax=(.78, .06, .60)), f8=kg(sp=5.5, sy=-13, oR=(.09, -.28, .865), ax=(.74, -.08, .65)))

# --- Rajput: the straight khanda, shield on the rein arm. A cut from high over the right shoulder; a backhand from across his body
SH = dict(armL=1, oL=(.22, .13, .76), vL=(-.4, 1, -.5), sf=(.35, 1, .10))
ra = rider(dict(**SH, armR=1, sp=3, head=2, oR=(.20, -.255, .76), vR=(-.7, -.6, -.8), ax=(.26, -.14, .96)))
rg = rider(dict(**{**SH, 'oL': (.25, .10, .82), 'sf': (.8, 1, .10)}, armR=1, sp=6, sy=-20, hy=18, oR=(.00, -.31, 1.00), vR=(-.5, -1, -.5), ax=(.30, -.12, .95)))
khanda_cut = play(lunge(.9, .13), f0=rg(), f1=rg(sp=0, sy=-34, hy=30, oR=(-.09, -.27, 1.16), ax=(-.40, -.20, .88), vR=(-.4, -1, 0)), f2=rg(sp=-6, sy=-44, hy=40, oR=(-.11, -.20, 1.25), ax=(-.82, -.10, .52), vR=(-.2, -1, .3), sz=.06, oL=(.27, .06, .88)), f3=rg(sp=12, sy=-8, hy=4, sr=5, oR=(.22, -.27, 1.20), ax=(.52, -.14, .84), vR=(-.1, -1, .2), sz=.08, sx=.04),
                  f4=rg(sp=30, sy=26, hy=-18, sr=12, head=-12, oR=(.46, -.29, .86), ax=(.96, -.04, -.26), vR=(-.1, -1, -.1), sz=.04, sx=.05, oL=(.20, .16, .76), sf=(.3, 1, 0)), f5=rg(sp=36, sy=36, hy=-26, sr=15, head=-12, oR=(.34, -.31, .62), ax=(.62, -.04, -.78), vR=(-.2, -1, 0), sz=.02, sx=.04, oL=(.16, .18, .74), sf=(.2, 1, 0)), f6=rg(sp=23, sy=18, hy=-12, sr=9, oR=(.16, -.37, .68), ax=(-.10, -.30, -.94), vR=(-.5, -1, .1), sz=.01, oL=(.20, .15, .77), sf=(.4, 1, 0)),
                  f7=rg(sp=12, sy=-8, hy=8, sr=3, oR=(.06, -.37, .90), ax=(.60, -.52, .60), oL=(.24, .11, .81)), f8=rg(sp=7, sy=-18, hy=16, oR=(.01, -.315, .99), ax=(.34, -.15, .93)))
khanda_back = play(brace(.06, 14), f0=rg(), f1=rg(sp=6, sy=10, hy=-4, oR=(.24, -.12, 1.10), ax=(.10, .60, .80), vR=(-.1, -1, .1), oL=(.21, .17, .74), sf=(.2, 1, 0)), f2=rg(sp=8, sy=36, hy=-26, oR=(.20, .10, 1.09), ax=(-.62, .66, .42), vR=(.4, -1, .2), sz=.05, oL=(.17, .20, .70), sf=(0, 1, 0)), f3=rg(sp=14, sy=18, hy=-12, sr=6, oR=(.36, -.06, 1.02), ax=(.62, .74, .24), vR=(.2, -1, .1), sz=.06, oL=(.17, .19, .71), sf=(0, 1, 0)),
                   f4=rg(sp=21, sy=-12, hy=10, sr=13, head=-10, oR=(.42, -.32, .88), ax=(.97, -.20, -.10), vR=(-.1, -.8, -.6), sz=.05, sx=.03, oL=(.21, .14, .76), sf=(.3, 1, 0)), f5=rg(sp=16, sy=-34, hy=28, sr=14, head=-6, oR=(.18, -.52, .86), ax=(.28, -.95, -.10), vR=(-.4, -.3, -.9), sz=.03, oL=(.25, .10, .80)), f6=rg(sp=8, sy=-40, hy=34, sr=8, oR=(-.02, -.50, .94), ax=(-.38, -.82, .42), vR=(-.6, -.4, -.8), sz=.01), f7=rg(sp=6, sy=-30, hy=26, sr=2, oR=(-.03, -.38, 1.00), ax=(-.10, -.45, .88)), f8=rg(sp=6, sy=-22, hy=20, oR=(-.005, -.32, 1.0), ax=(.26, -.16, .94)))

# --- Ghurid lancer: the long lance pinned under the arm, horse and man one weight; then both hands lift it for a stab from above
la = rider(dict(**L_, armR=1, sp=4, oR=(.13, -.255, .70), vR=(-.7, -.6, -.7), ax=(.06, -.08, 1)))
def lg(**k): return RI(**two(k.pop('d', .30), **{**dict(armR=1, sp=8, sy=-18, hy=15, oR=(.02, -.215, .80), vR=(-.8, -1, 0), vL=(.1, 1, -.8), ax=(.94, .10, .30)), **k}))
couched = play(lunge(.45, .24), f0=lg(), f1=lg(sp=14, sy=-22, hy=18, oR=(-.02, -.205, .82), ax=(.99, .10, .10)), f2=lg(sp=20, sy=-24, hy=20, oR=(-.04, -.20, .83), ax=(1, .10, .02), sz=.03), f3=lg(sp=30, sy=-16, hy=12, head=-10, oR=(.04, -.20, .82), ax=(1, .07, -.03), sx=.06, sz=.05),
               f4=lg(sp=42, sy=-6, hy=4, head=-18, d=.26, oR=(.20, -.185, .77), ax=(1, .05, -.06), sx=.10, sz=.05), f5=lg(sp=38, sy=-10, hy=8, head=-16, d=.26, oR=(.15, -.19, .78), ax=(1, .05, -.02), sx=.06, sz=.03), f6=lg(sp=22, sy=-14, hy=11, oR=(.08, -.205, .80), ax=(.99, .08, .10), sx=.02), f7=lg(sp=13, sy=-17, hy=14, oR=(.03, -.215, .80), ax=(.96, .10, .22)), f8=lg(sp=9))
lifted = play(rear(.55, .10), f0=lg(), f1=lg(sp=6, sy=-22, hy=18, oR=(-.03, -.21, .98), ax=(.97, .14, .20), sz=.04, vR=(-.5, -1, .2)), f2=lg(sp=6, sy=-28, hy=24, d=.34, oR=(-.08, -.15, 1.17), ax=(.97, .18, -.04), sz=.09, vR=(-.3, -1, .5), vL=(.2, 1, .1)), f3=lg(sp=16, sy=-16, hy=10, head=-8, oR=(.05, -.14, 1.17), ax=(.92, .15, -.32), sz=.10, sx=.04, vR=(-.3, -1, .5), vL=(.2, 1, .1)),
              f4=lg(sp=32, sy=2, hy=0, head=-16, d=.24, oR=(.23, -.13, .98), ax=(.86, .10, -.50), sz=.06, sx=.06, vR=(-.4, -1, .3)), f5=lg(sp=33, sy=3, hy=0, head=-16, d=.24, oR=(.22, -.13, .93), ax=(.85, .10, -.52), sz=.03, sx=.05, vR=(-.4, -1, .3)), f6=lg(sp=19, sy=-9, hy=7, oR=(.09, -.18, .90), ax=(.99, .10, -.08), sz=.01), f7=lg(sp=11, sy=-16, hy=13, oR=(.03, -.21, .82), ax=(.96, .10, .20)), f8=lg(sp=8.5))

# --- horse archers. Guard: an arrow on the string, bow low. Reins on the neck while the hands are busy
_a = dict(armL=1, vL=(-.1, .8, -.9), vR=(-1, -.8, .35), rein=1)
def aim(o, r, draw=0, **k): return RI(**{**_a, **dict(oL=o, armR=1, oR=r, draw=draw, ikR=1 if draw else 0), **k})
def archer(high=0.):
    z = high; q = dict(py=-14)
    return dict(f0=aim((.33, .20, .76), (.16, -.02, .76), .5, sp=8, sy=-10, hy=22, ax=(.42, -.16, .90), **q), f1=aim((.46, .20, .92 + z), (.2, 0, .9), .5, sp=4, sy=-24, hy=38, ax=(.12, -.08, 1), **q), f2=aim((.52, .17, .98 + z), (.1, 0, .98), 1, sp=1, sy=-38, hy=52, ax=(-.02, -.05, 1), sz=.03, **q), f3=aim((.525, .165, .985 + z), (.1, 0, .98), 1, sp=0, sy=-42, hy=56, ax=(-.02, -.05, 1), sz=.04, **q),
                f4=aim((.54, .17, .97 + z), (-.12, -.20, 1.00 + z), sp=0, sy=-46, hy=60, ax=(.16, -.04, 1), sz=.04, **q), f5=aim((.50, .19, .92 + z), (-.16, -.24, .98), sp=2, sy=-42, hy=56, ax=(.30, -.05, .95), sz=.02, **q), f6=aim((.42, .22, .84), (-.10, -.17, 1.10), sp=5, sy=-26, hy=38, ax=(.40, -.10, .92), vR=(-.4, -1, .6), **q),
                f7=aim((.36, .21, .79), (.10, -.10, .96), sp=7, sy=-14, hy=26, ax=(.42, -.14, .90), vR=(-.5, -1, .1), **q), f8=aim((.335, .20, .765), (.16, -.02, .76), .5, sp=8, sy=-10, hy=22, ax=(.42, -.16, .90), **q))
gu = rider(dict(armL=1, oL=(.27, .25, .76), vL=(-.6, .8, -.8), ax=(.46, -.20, .86), sp=6, armR=1, oR=(.27, -.07, .74), vR=(-.4, -.8, -.7), rein=2))
shot = play(still(), **archer())
_o = dict(py=-8)
low_shot = play(brace(.02, -12), f0=archer()['f0'], f1=aim((.38, .34, .82), (.2, .1, .8), .5, sp=16, sy=-8, hy=26, sr=-10, ax=(.30, .30, .90), **_o), f2=aim((.50, .42, .74), (.1, .1, .7), 1, sp=30, sy=-22, hy=36, sr=-22, ax=(.26, .52, .80), head=-8, **_o), f3=aim((.51, .43, .72), (.1, .1, .7), 1, sp=33, sy=-24, hy=38, sr=-25, ax=(.26, .54, .80), head=-8, **_o),      # hangs out over the horse's left shoulder and shoots past its neck
                f4=aim((.53, .43, .71), (-.10, .10, .80), sp=33, sy=-28, hy=42, sr=-25, ax=(.40, .50, .78), head=-8, vR=(-1, .1, .5), **_o), f5=aim((.49, .42, .73), (-.14, .04, .86), sp=28, sy=-28, hy=42, sr=-21, ax=(.46, .40, .80), vR=(-1, -.2, .4), **_o), f6=aim((.42, .32, .78), (-.10, -.12, 1.06), sp=16, sy=-20, hy=34, sr=-10, ax=(.44, .10, .90), vR=(-.4, -1, .6), **_o), f7=aim((.36, .23, .77), (.10, -.10, .94), sp=10, sy=-13, hy=26, sr=-3, ax=(.42, -.10, .90), vR=(-.5, -1, .1), **_o), f8=archer()['f8'])

# --- Prithviraj: upright in the saddle, the bow drawn to the ear; then he stands in the stirrups and shoots down over his rearing horse
pr_ = rider(dict(armL=1, oL=(.26, .27, .82), vL=(-.6, .8, -.8), ax=(.30, -.12, .94), sp=1, head=3, armR=1, oR=(.26, -.08, .75), vR=(-.4, -.8, -.7), rein=2))
king_shot = play(still(), **{k: dict(v, sp=v['sp'] - 5) for k, v in archer(.05).items()})
_h = dict(py=-14)
high_shot = play(rear(.55, .02), f0=dict(archer(.05)['f0'], sp=3), f1=aim((.44, .20, 1.00), (.2, 0, .95), .5, sp=10, sy=-20, hy=34, ax=(.10, -.06, 1), sz=.10, sx=.03, **_h), f2=aim((.50, .16, .98), (.1, 0, .98), 1, sp=20, sy=-38, hy=52, ax=(.22, -.05, 1), sz=.17, sx=.05, **_h), f3=aim((.50, .16, .95), (.1, 0, .98), 1, sp=22, sy=-42, hy=56, ax=(.28, -.05, 1), sz=.18, sx=.06, **_h),
                 f4=aim((.52, .17, .92), (-.12, -.20, 1.04), sp=20, sy=-46, hy=60, ax=(.42, -.04, .95), sz=.15, sx=.05, **_h), f5=aim((.49, .19, .88), (-.16, -.24, 1.0), sp=14, sy=-42, hy=56, ax=(.44, -.05, .92), sz=.08, sx=.02, **_h), f6=aim((.42, .22, .86), (-.10, -.17, 1.10), sp=6, sy=-26, hy=38, ax=(.40, -.10, .92), vR=(-.4, -1, .6), sz=.03, **_h), f7=dict(archer(.05)['f7'], sp=3), f8=dict(archer(.05)['f8'], sp=3))


def guard(g): return [(GUARD[0], g()), (GUARD[1], g(sp=g()['sp'] + 2, pull=(-.03, 0, .02))), (GUARD[2], g(sp=g()['sp'] + 4, hy=g()['hy'] - 8, pull=(-.045, 0, .03)))]
def struck(g, **k):
    r = g(); a = dict(r, sp=r['sp'] - 20, sr=r['sr'] - 9, sy=r['sy'] - 14, head=14, hy=r['hy'] + 6, sx=-.03, oR=tuple(np.add(r['oR'], (-.06, -.06, .05))), pull=(-.07, 0, .05)); a.update(k)
    if a['rein'] == 1 and a['armL']: a['oL'] = tuple(np.add(r['oL'], (-.06, -.06, .05)))
    b = dict(at([(0, r), (1, a)], .45), draw=r['draw'], ikR=r['ikR'], rein=r['rein']); return [(FLINCH[0], a), (FLINCH[1], b)]
def shoots(high): return lambda **k: dict(archer(high)['f0'], **k)


# unit: idle rider, guard rider, two blows, how he rides (on top of his idle bearing), extra for the blow he takes
RIDE = dict(sp=17, head=-6, sz=.045, sx=.03)
UNIT = {'horseman': (ho, hg, lance_thrust, lance_stab, dict(oR=(.10, -.25, .73), ax=(.34, -.10, 1)), {}),
        'companion': (co, cg, xyston_low, xyston_high, dict(oR=(.10, -.25, .72), ax=(.62, -.10, .85)), {}),
        'alexander': (al, ag, rear_stab, low_thrust, dict(oR=(.12, -.28, .90), ax=(.70, -.12, .75)), {}),
        'ashoka': (ak, kg, king_over, sweep_, dict(oR=(.13, -.265, .82), ax=(.30, -.10, 1), sp=11), {}),
        'rajput': (ra, rg, khanda_cut, khanda_back, dict(oR=(.10, -.30, .90), ax=(-.05, -.18, 1)), dict(oL=(.24, .02, .96), sf=(1, .35, .30))),
        'ghuridarcher': (gu, shoots(0), shot, low_shot, dict(oL=(.28, .25, .78), ax=(.62, -.20, .76), sp=20), {}),
        'ghuridlancer': (la, lg, couched, lifted, dict(oR=(.12, -.255, .74), ax=(.42, -.06, 1), sp=19), {}),
        'prithviraj': (pr_, shoots(.05), king_shot, high_shot, dict(oL=(.27, .26, .84), ax=(.40, -.14, .92), sp=12), {})}
NAT = 9
for _k in WHO:
    _i = len(SETS[_k]) and SETS[_k][0][2]; _n = [('idle', len(IDLE_PLAY)), ('walk', NW), ('attack', NAT), ('attack2', NAT), ('guard', 4), ('hurt', 2), ('die', ND), ('rot', NR)]; SETS[_k] = [(a, c, _i, None) for a, c in _n]
    _s = {}; _f = 0
    for a, c in _n: _s[a] = _f; _f += c
    TWIN[_k] = {_s['idle'] + f: _s['idle'] + IDLE_PLAY.index(q) for f, q in enumerate(IDLE_PLAY) if IDLE_PLAY.index(q) != f}
    TWIN[_k].update({_s['guard'] + 3: _s['guard'] + 1, _s['attack']: _s['guard'], _s['attack2']: _s['guard']}); TIMES[_k] = {'idle': 5.6, 'attack': .72, 'attack2': .72, 'guard': 1.3}


def ride(who, t):
    """The rider at the gallop: stands a little in his seat, folds as the horse comes up and opens as it falls away; his hand follows the horse's mouth."""
    rest, *_, how, _h = UNIT[who]; r = rest(**{**RIDE, **how}); c = lambda a: math.cos(2 * math.pi * (t - a)); r['sp'] += 5 * c(.96); r['sz'] += .028 * c(.40); r['sx'] += .018 * c(.55); r['head'] -= 3 * c(.96); r['pull'] = (.035 * c(.55), 0, -.012 * c(.55))
    key = 'oL' if r['rein'] == 2 else 'oR'; o = r[key]; r[key] = (o[0] + .012 * c(.6), o[1], o[2] + .016 * c(.40)); a = r['ax']; r['ax'] = (a[0] + .07 * c(.5), a[1], a[2]); return r


# --- the charge (js/charge.js calls these): `lift`, half a stride in which the horse gathers and the lance comes down; `rush`, the gallop flat out behind the lowered point; `wind`, after the blow: it steps short and tosses its head, the rider lifts his arm.
GREAT = (('lift', 4), ('rush', 8), ('wind', 4))
def great(kind):
    """Adds the three to a unit's movements, behind all the others: only for those whose pictures are made (moment_pics.py)."""
    if not any(a == 'rush' for a, *_ in SETS[kind]): SETS[kind] = [*SETS[kind], *((a, c, SETS[kind][0][2], None) for a, c in GREAT)]; TIMES[kind] = {**TIMES[kind], 'wind': .62}


LEVEL = {'horseman': dict(oR=(-.02, -.265, .75), ax=(1, .02, .03), sy=-26, hy=24), 'companion': dict(oR=(-.08, -.225, .80), ax=(1, .13, .02), sy=-30, hy=26), 'ghuridlancer': dict(oR=(.00, -.205, .82), ax=(1, .09, .0), sy=-20, hy=16),
         'alexander': dict(oR=(-.06, -.235, .84), ax=(1, .10, .02), sy=-28, hy=24), 'ashoka': dict(oR=(-.03, -.255, .86), ax=(1, .06, .02), sy=-24, hy=20),
         'savar': dict(oR=(-.04, -.265, .78), ax=(1, .03, .02), sy=-24, hy=20), 'rajput': dict(oR=(.13, -.30, 1.16), ax=(.62, -.16, .74), vR=(-.2, -1, .1), sy=-14, hy=12)}      # how the weapon is held in the rush: lances level, the sword high
def between(a, b, w):
    """The pose a, w of the way to b; what is on or off is taken from the nearer one."""
    m = lambda p, q: p + (q - p) * w; return {k: (b if w > .5 else a).get(k, v) if k in ('draw', 'ikR', 'ikL', 'armR', 'armL', 'loose', 'rein', 'blade', 'spread') or v is None else tuple(map(m, v, b.get(k, v))) if isinstance(v, tuple) else m(v, b.get(k, v)) for k, v in a.items()}
def rushing(who, t, w=1.):
    """Rider and horse at full stretch; w: how far they have got there from the common gallop."""
    a, b = gallop(t, 0), gallop(t, -13, 1.12); b.update(head=b['head'] + 13, ears=(58, 58), tail=b['tail'] + 14); h = between(a, b, w); rest = ride(who, t); c = lambda a: math.cos(2 * math.pi * (t - a))
    g = UNIT[who][1](**{**dict(sp=30 + 5 * c(.96), head=-14 - 3 * c(.96), sz=.070 + .028 * c(.40), sx=.065 + .018 * c(.55)), **(LEVEL.get(who) or LEVEL[LIKE.get(who, who)])}); g['pull'] = (.035 * c(.55), 0, -.012 * c(.55)); o = g['oR']; g['oR'] = (o[0] + .010 * c(.6), o[1], o[2] + .012 * c(.40)); ax = g['ax']; g['ax'] = (ax[0], ax[1], ax[2] + .03 * c(.5))
    if g['rein'] == 1: g['oL'] = two(.30, **{k: v for k, v in g.items() if k in ('oR', 'ax')})['oL']
    if w >= 1: return h, g
    r = between(rest, g, w)
    if r['rein'] == 1: r['oL'] = two(.30, **{k: v for k, v in r.items() if k in ('oR', 'ax')})['oL']
    if 'blade' in g: r['blade'] = 0
    return h, r


def gathered(who, i):
    """Half a stride: the horse comes back on its haunches, neck arched, chin in; the rider sits down and brings the point from the sky to the enemy."""
    w = (.22, .48, .74, .92)[i]; h, r = rushing(who, i / 8, w); k = (.7, 1.25, 1.15, .55)[i]; h.update(neck=h['neck'] + 17 * k, head=h['head'] - 24 * k, pitch=h['pitch'] - 4.5 * k, z=h['z'] - .015 * k, ears=(40, 40)); r['sp'] -= 9 * k; r['sz'] -= .03 * k; return h, r


def spent(who, i):
    """After the charge: short steps, the head thrown up and shaken; the arm goes up with the weapon and comes down into the guard."""
    g = UNIT[who][1]; h = (HG(x=.02, z=-.040, pitch=-5, neck=20, head=8, side=8, tail=30, swish=14, ears=(50, 50), FL=(.12, .16, 26), FR=(.02, 0, 0), RL=(.14, 0, 0), RR=(.0, .05, 24)), HG(x=.01, z=-.034, pitch=-7, neck=27, head=20, side=-14, roll=1.5, tail=36, swish=-20, ears=(64, 64), FL=(.08, .03, 6), FR=(.06, .20, 30), RL=(.12, 0, 0)),
                          HG(z=-.026, pitch=-1, neck=6, head=-24, side=13, tail=26, swish=18, ears=(24, 24), FL=(.08, 0, 0), FR=(.0, .05, 12)), HG(z=-.016, neck=11, head=-10, side=-5, tail=18, swish=-8, ears=(12, 30)))[i]
    if LIKE.get(who, who) in ('rajput', 'shivajirides'): up_ = dict(oR=(.10, -.32, 1.36), ax=(.12, -.16, 1), vR=(-.1, -1, .2))
    else: up_ = dict(oR=(.08, -.30, 1.22), ax=(.20, -.14, 1), vR=(-.2, -1, 0), armL=1, rein=0, oL=(.27, .07, .74), vL=(-.4, .8, -.8))      # one hand is enough for that: the other takes the reins
    top = g(**{**up_, 'sp': -6, 'sy': -16, 'hy': 14, 'head': 8, 'sz': .05}); q = (.55, 1, .85, .30)[i]; r = between(g(), top, q)
    if q > .5: r['oL'], r['vL'] = top['oL'], top['vL']
    elif r['rein'] == 1: r['oL'] = two(.30, **{k: v for k, v in r.items() if k in ('oR', 'ax')})['oL']
    if 'blade' in r: r['blade'] = 0
    return h, r


BOWS = ('prithviraj', 'ghuridarcher')
def looks_after(who, i):
    """After the shot of a rider with a bow (`wind`): he rises in the stirrups with the string hand open, sinks the bow and looks after his arrow, then reaches for the next; the horse shakes its neck a little."""
    g = UNIT[who][1]; z = .05 if who == 'prithviraj' else 0.; q = dict(py=-14); calm = guard(g)[0][0]; h = between(calm, spent('horseman', (1, 2, 3, 3)[i])[0], (.35, .60, .75, .30)[i])
    r = (aim((.47, .19, .90 + z), (-.20, -.34, .98), sp=-4, sy=-44, hy=58, head=6, ax=(.30, -.06, .95), sz=.07, vR=(-.6, -1, .3), **q), aim((.42, .24, .76), (-.12, -.40, .74), sp=-6, sy=-34, hy=50, head=12, ax=(.62, -.10, .78), sz=.09, vR=(-.8, -1, -.3), **q),
         aim((.36, .25, .70), (-.02, -.33, .68), sp=-2, sy=-24, hy=38, head=10, ax=(.72, -.12, .68), sz=.04, vR=(-.8, -1, -.4), **q), aim((.35, .22, .75), (-.06, -.18, 1.04), sp=4, sy=-18, hy=30, ax=(.52, -.14, .84), vR=(-.4, -1, .5), **q))[i]
    return h, r


def moment(who, anim, i, n):
    """(horse, rider) of one frame."""
    if anim == 'wind' and LIKE.get(who, who) in BOWS: return looks_after(who, i)
    if anim in ('lift', 'rush', 'wind'): return gathered(who, i) if anim == 'lift' else rushing(who, i / 8) if anim == 'rush' else spent(who, i)
    rest, g, one, other, _, hit = UNIT[who]
    if anim == 'idle': return waits(rest)[IDLE_PLAY[i]]
    if anim == 'walk': return gallop(i / n, 5 if who == 'alexander' else -4 if who == 'ghuridlancer' else 0), ride(who, i / n)
    if anim == 'guard': return guard(g)[GUARD_PLAY[i]]
    if anim == 'hurt': return struck(g, **hit)[i]
    return (one if anim == 'attack' else other)(i, n)


# ------------------------------------------------------------------ one frame
def legs_of(r, k):
    """Directions of thigh and shin so that the feet stay on the horse's flanks while the seat shifts and tips by k degrees."""
    d = Vector((r['sx'], 0, r['sz'])) / SCALE; q = Matrix.Rotation(R(k), 3, 'Y'); T, S = [], []
    for s in (1, -1):
        u, w = Vector((.150, s * .190, -.195)).normalized(), Vector((-.075, s * -.030, -.28)).normalized(); top = Vector((0, s * .054, -.03)); F = q @ (top + u * THIGH + w * SHIN) - q @ d - top; D = min(F.length, THIGH + SHIN - .004); f = F.normalized()
        knee = q @ u; e = (knee - f * knee.dot(f)).normalized(); c = (THIGH ** 2 + D * D - SHIN ** 2) / (2 * THIGH * D); u = f * c + e * math.sqrt(max(0, 1 - c * c)); w = (f * D - u * THIGH).normalized(); T.append((u.x, s * u.y, u.z)); S.append((w.x, s * w.y, w.z))
    return T, S


THROW = ((3, (.06, -.16, 1.02), (18, 26, 0)), (4, (.00, -.52, .74), (62, -10, -8)), (5, (-.06, -.80, .22), (30, -52, -6)))      # frames of the fall: hips (ahead, left, up), turned about the horse's length, across it, upright axis
def pose(M, anim, i, n, d):
    """Sets everything for one frame of a mounted.Mounted."""
    from mounted import sit_astride
    who, (b, _), (J, item, seat, land) = M.who, M.beasts[0], M.riders[0]; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); fall = i if anim == 'die' else None
    J['gait'] = anim      # (apply() below is always told 'idle')
    if fall is None: h, r = moment(who, anim, i, n)
    else:
        keys = [(k, q or fallen()) for k, q in DOWN]; h = keys[i][1]; g = UNIT[who][0]
        r = {0: g(sp=-14, head=18, sr=-8, sy=-14, sx=-.02), 1: g(sp=14, head=-8, sr=6, sx=.03, sz=.02), 2: g(sp=40, head=6, sr=10, sx=.10, sz=.06, rein=1)}.get(i)
    b.root.matrix_basis = F @ Matrix.Scale(b.scale, 4); b.show(-1); b.pose(**planted(h)); bpy.context.view_layer.update(); low = b.low()
    if anim not in ('walk', 'rush') or low < 0 or i / n < .74 or i / n > .99: b.root.location.z -= low; bpy.context.view_layer.update()      # only in the gallop, and only once a stride, is it off the ground
    if r:
        k = -h['pitch'] * (.8 if anim != 'die' else .5); hip = Vector((0, 0, .605 * SCALE)); m = b.tr.matrix_world.copy(); m.translation.z += 0
        S = m @ Matrix.Translation(Vector(seat) + Vector((r['sx'], 0, r['sz'])) + hip) @ Matrix.Rotation(R(k), 4, 'Y') @ Matrix.Rotation(R(-h['roll'] * .6), 4, 'X') @ Matrix.Translation(-hip)
        if r['rein'] != 1 or LIKE.get(who, who) in ('rajput', 'shivajirides'): q = r['pull']; key = 'oR' if r['rein'] == 2 else 'oL'; r[key] = tuple(r[key][a] + q[a] for a in range(3))
        r = dict(r, hL=(56, 38), hR=(56, 38), kL=78, kR=78); apply(J, r, d, 'idle', 0, item, seat=S); T, W = legs_of(r, -k); sit_astride(J, T, W)
        if who in M.STIRRUPS: M.stirrups(J)
        M.rein(J, {0: None, 1: 'rest', 2: 'handR'}[r['rein']])
    else:      # thrown off over the falling shoulder, down on his back beside the horse
        _, at_, (x, y, z) = THROW[min(i, 5) - 3]
        if i <= 5:
            S = F @ Matrix.Translation(at_) @ Euler((R(x), R(y), R(z))).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -HIPZ * SCALE))
            e = [P(sp=26, head=8, sy=-10, aR=(60, 70, 0), eR=40, aL=(70, 40, 0), eL=50, hL=(52, 30), hR=(40, 34), kL=74, kR=80), P(sp=6, head=-14, sy=16, aR=(84, 88, 0), eR=20, aL=(60, 70, 0), eL=30, hL=(66, 26), hR=(30, 20), kL=70, kR=50, loose=1), P(sp=-10, head=-20, aR=(110, 70, 0), eR=20, aL=(70, 60, 0), eL=20, hL=(56, 22), hR=(38, 12), kL=66, kR=40, loose=1)][i - 3]
            e = dict(e, ax=(.2, -.5, .8)) if i == 3 else e; apply(J, e, d, 'idle', 0, item, seat=S)
            if i == 5: bpy.context.view_layer.update(); lo = min((J['co'][o.name] @ np.array(o.matrix_world)[2]).min() for o in J['meshes'] if o.name not in J['skipz'] and not o.hide_render); J['root'].location.z -= lo
        else: apply(J, at([(0, dict(DIE[-1][1], aR=(26, 118, -9), aL=(22, 44, 5), hL=(16, 24), hR=(10, 9), kL=50, kR=26, head=10)), (1, DIE[-1][1])], .35), d, 'die', i, item, at=(*land, 0))
        q = F.to_4x4(); g = J['loose']; end = q @ Vector((land[0] + .20, land[1] - .58, .03))
        if i == 4: g.location = q @ Vector((land[0] + .16, land[1] - .22, .62)); g.rotation_euler = (R(60), R(-30), R(-45 * d + 5))
        else: g.location = end + Vector((0, 0, .06 if i == 5 else 0)); g.rotation_euler = (R(88), R(-6 if i == 5 else 0), R(-45 * d + (18 if i == 5 else 28)))
        if i == 3: M.rein(J, 'rest')
    bpy.context.view_layer.update()
    if M.extra: extra(M, b, anim, i, n, d, F, h)
    r_ = POOL.get((anim, i), 0) * 1.35; pl = M.pool; c = F @ Vector((.05, -.25, 0)); pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r_, .01),) * 3
    for o in [pl, *pl.children]: o.hide_render = not r_


def extra(M, b, anim, i, n, d, F, h):
    """The king's parasol or banner, set behind the saddle: sways with the horse, topples in the fall."""
    j, up, down, tilt = M.extra; t = i / n; m = b.tr.matrix_world @ Matrix.Translation(up) @ Matrix.Rotation(R(-h['pitch'] * .55), 4, 'Y')
    if anim == 'die':
        v = (0, .04, .12, .34, .66, .92, 1)[i]; m = b.tr.matrix_world @ Matrix.Translation(up); a, e = m.translation.copy(), F @ down
        m = Matrix.Translation(a.lerp(e, v)) @ (F.to_3x3() @ Matrix.Rotation(R(tilt[2] * v), 3, 'Z') @ Matrix.Rotation(R(tilt[0] * v), 3, 'X') @ Matrix.Rotation(R(tilt[1] * v + (0, 5, 14, 10, 4, 0, 0)[i]), 3, 'Y')).to_4x4(); m.translation.z = max(e.z, a.z * (1 - v ** 3))
    j.matrix_world = m
    for o in j.children_recursive: o.hide_render = False
    if M.who == 'prithviraj':
        t = IDLE_PLAY[i] / 6 if anim == 'idle' else t if anim == 'walk' else GUARD_PLAY[i] / 3 if anim == 'guard' else i / 9; M.lines.append(M.pennant(t, 1 if anim != 'die' else 1 - .9 * v, j, 1.35, 1.6, .55 if anim != 'die' else .55 * (1 - v)))
    bpy.context.view_layer.update()
