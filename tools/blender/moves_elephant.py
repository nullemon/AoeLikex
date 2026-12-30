"""Movements of the war elephants (elephant, warelephant and the heroes on their sheets) and of the two-horse chariot.

Every sheet has a small set of different pictures (the keys below) and a score for each movement: which picture is
seen when. A score may hold a picture, or go back and forth through a few, and each picture is still stored once (people.TWIN).
A blow lands 0.32 s after it starts (rule of the game), which is where the fifth beat of 0.95 / 15 s begins.
"""
from core import *
from people import *
import people, elephant, horse
from elephant import REST_NOSE, plant

BLOW = dict(attack=.95, attack2=.95)
SCORE = {
    'elephant': dict(
        idle=[0, 1, 2, 3, 4, 5, 4, 3, 2, 1], walk=list(range(8)), attack=['g0', 1, 2, 2, 3, 4, 4, 5, 5, 5, 6, 6, 6, 'g0', 'g0'],
        guard=[0, 1, 2, 1], attack2=['g0', 1, 2, 2, 3, 4, 4, 4, 5, 5, 5, 6, 6, 'g0', 'g0'], hurt=[0, 0, 1], die=list(range(8)), rot=list(range(5))),
    'warelephant': dict(
        idle=[0, 1, 2, 3, 4, 5, 4, 3, 2, 1], walk=list(range(8)), attack=['g0', 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 5, 6, 'g0', 'g0'],
        guard=[0, 1, 2, 1], attack2=['g0', 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 5, 6, 'g0', 'g0'], hurt=[0, 0, 1], die=list(range(8)), rot=list(range(5))),
    'chariot': dict(
        idle=[0, 1, 2, 3, 2, 1], walk=list(range(8)), attack=['g0', 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 5, 6, 'g0', 'g0'],
        guard=[0, 1, 2, 1], attack2=['g0', 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 5, 6, 'g0', 'g0'], hurt=[0, 0, 1], die=list(range(8)), rot=list(range(5))),
}
# the three moments of a blow: `rush`, the walk of the last steps with head, trunk and ears raised (`lift`: half way there, at the first and the fifth step), and `wind`, the shaking and coming to rest after it. js/charge.js calls them.
SCORE['elephant'].update(lift=[0, 1], rush=list(range(8)), wind=[0, 1, 2, 3, 4, 4]); SCORE['warelephant'].update(lift=[0, 1], rush=list(range(8)), wind=[0, 1, 3]); BLOW['elephant'] = .80; BLOW['warelephant'] = .42
SCORE['naiki'] = {k: v for k, v in SCORE['warelephant'].items() if k not in ('die', 'rot', 'lift', 'rush', 'wind')}      # she is led away, never struck down
PICTURES = {}
for _k, _s in SCORE.items():
    SETS[_k] = [(a, len(q), '', None) for a, q in _s.items()]; TIMES[_k] = {**{a: v for a, v in BLOW.items() if a in _s}, **({'wind': BLOW[_k]} if 'wind' in _s else {})}; seen, _p, _f = {}, [], 0; TWIN[_k] = {}
    _g = sum(len(q) for a, q in list(_s.items())[:list(_s).index('guard')])
    for a, q in _s.items():
        for c in q:
            name = ('guard', 0) if c == 'g0' else (a, c); _p.append(name); seen.setdefault(name, []).append(_f); _f += 1
    for l in seen.values():
        for f in l[1:]: TWIN[_k][f] = l[0]
    PICTURES[_k] = _p

mix = lambda a, b, t: mixed(a, b, t) if isinstance(a, tuple) else a + (b - a) * t
CURL = (-4, 8, 26, 44, 58, 60)          # trunk drawn up in front, out of harm's way
TUCK = (-22, -26, -30, -26, -10, 10)    # rolled in under the chin, tusks free
TRUMPET = (64, 34, 16, 4, -16, -30)     # thrown up in an S


# ------------------------------------------------------------------ the elephant
def body(x=0, y=0, roll=0, pitch=0, crouch=.004, feet=None, up=(), **k):
    legs, z = plant(x, y, roll, pitch, crouch, feet, up); return dict(legs=legs, x=x, y=y, z=z, roll=roll, pitch=pitch, **{'nose': REST_NOSE, **k})


def idle(k):
    """Weight goes slowly from one side to the other; ears fan, the trunk swings and curls, one hind leg is eased."""
    s = -1 + 2 * k / 5; e = (0, 24, 5, 28, 3, 20)[k]; c = (0, .1, .35, .55, .8, 1)[k]
    return body(y=.045 * s, roll=2.2 * s, crouch=.006, feet={'RR': (.05, 0, 0, 7 * max(0, s)), 'RL': (-.05, 0, 0, 7 * max(0, -s)), 'FR': (.06, 0, 0, 0)}, neck=-4 + 2 * s, head=-2 + 3 * math.sin(2.2 * s), turn_=7 * s,
                ear=e, swing=24 * s, tail=(0, 14, 4, 18, 2, 12)[k], nose=mixed((-12, -2, 0, 6, 16, 26), (0, 16, 26, 44, 58, 56), c))


STANCE = {'FL': (.10, .02, 0, 0), 'FR': (-.06, -.02, 0, 0), 'RL': (-.06, .02, 0, 0), 'RR': (.08, -.02, 0, 0)}
def feet(**k): return {**STANCE, **k}


def guard(k, tower=False):
    """Facing the enemy: ears spread, trunk drawn up, the head threatens from side to side."""
    s = (-1, 0, 1)[k]
    return body(x=-.03 + .02 * s, y=.030 * s, roll=1.5 * s, crouch=.020, feet=feet(), neck=3 - 2 * s, head=4 - 5 * s, turn_=8 * s, ear=(34, 22, 38)[k], swing=16 * s, tail=(10, 18, 12)[k], nose=mixed(CURL, (4, 14, 30, 40, 40, 30), (k / 2)))


def gore(k):
    """The whole weight goes into the tusks: back and down, a step in, thrust, then the head tears upwards."""
    return [None,
            body(x=-.12, pitch=-3, crouch=.03, feet=feet(FR=(-.02, -.02, .06, 14)), up=('FR',), neck=2, head=0, turn_=-6, ear=44, swing=-8, tail=20, nose=mixed(CURL, TUCK, .6)),
            body(x=-.20, pitch=1, crouch=.06, feet=feet(FR=(.10, -.02, .13, 22)), up=('FR',), neck=-15, head=-14, turn_=-9, ear=50, swing=-10, tail=30, nose=TUCK),
            body(x=.04, pitch=4, crouch=.05, feet=feet(FR=(.34, -.02, .05, -6)), up=('FR',), neck=-18, head=-10, turn_=-4, ear=20, swing=0, tail=36, nose=TUCK),
            body(x=.36, pitch=10, crouch=.13, feet=feet(FR=(.42, -.02, 0, 0), RL=(-.06, .02, 0, 22), RR=(.08, -.02, 0, 14)), neck=-24, head=2, turn_=2, ear=-6, tail=44, swing=6, nose=TUCK),      # the lowest point: all the weight lies on the forelegs
            body(x=.27, pitch=0, crouch=.02, feet=feet(FR=(.40, -.02, 0, 0), RL=(-.06, .02, 0, 14)), neck=10, head=24, turn_=12, ear=30, tail=12, swing=22, nose=(46, 30, 24, 10, -6, -16)),
            body(x=.08, pitch=1, crouch=.03, feet=feet(FR=(.16, -.02, .07, 12)), up=('FR',), neck=4, head=9, turn_=2, ear=36, tail=8, swing=6, nose=mixed((46, 30, 24, 10, -6, -16), CURL, .6))][k]


def stamp(k):
    """Trunk up, forehand off the ground, then down with both feet; the trunk lashes across after it."""
    F = lambda x, z, t: dict(FL=(.10 + x, .02, z, t), FR=(-.06 + x, -.02, z * .85, t)); W = ('FL', 'FR')
    return [None,
            body(x=-.12, pitch=3, crouch=.10, feet=feet(), neck=-6, head=6, turn_=4, ear=30, tail=16, swing=-6, nose=mixed(CURL, TRUMPET, .35)),
            body(x=-.20, pitch=-17, crouch=.06, feet=feet(**F(.10, .42, 40)), up=W, neck=12, head=16, turn_=6, ear=46, tail=34, nose=TRUMPET),
            body(x=-.04, pitch=-8, crouch=.05, feet=feet(**F(.18, .22, 6)), up=W, neck=2, head=4, turn_=0, ear=30, tail=30, swing=-10, nose=(48, 30, 20, 14, 0, -10)),
            body(x=.15, pitch=11, crouch=.125, feet=feet(**F(.20, 0, 0)), neck=-19, head=-8, turn_=-6, ear=-8, tail=6, swing=-34, nose=(16, 2, 8, 22, 30, 28)),
            body(x=.12, pitch=3, crouch=.05, feet=feet(**F(.20, 0, 0)), neck=-6, head=-4, turn_=15, ear=24, tail=18, swing=62, nose=(18, 6, 8, 10, 8, 4)),
            body(x=.02, pitch=1, crouch=.03, feet=feet(FL=(.18, .02, 0, 0), FR=(.05, -.02, .08, 14)), up=('FR',), neck=0, head=2, turn_=2, ear=34, tail=12, swing=14, nose=mixed((18, 6, 8, 10, 8, 4), CURL, .7))][k]


def brace(k, second):
    """Under the archers the animal stands to give them a steady floor. It lowers its head out of the line of the arrows, or lifts and sets down a forefoot and lashes its trunk."""
    if not second:
        q = (0, .5, 1, .9, .5, .3, .1)[k]
        return body(x=-.03 - .05 * q - (.03 if k == 3 else 0), y=.030 * (q - 1), roll=-1.5 * (1 - q), pitch=1.5 * q, crouch=.02 + .03 * q, feet=feet(), neck=4 - 14 * q, head=8 - 12 * q, turn_=-8 + 9 * q, ear=(0, 14, 2, 36, 22, 40, 30)[k], tail=(0, 14, 8, 26, 10, 20, 12)[k], swing=(0, 6, 10, -14, 10, 18, -4)[k], nose=mixed(CURL, TUCK, q * .75))
    q = (0, .6, 1, .2, 0, 0, 0)[k]; s = (0, -10, -20, -46, 20, 52, 10)[k]
    return body(x=-.04 - .04 * q, y=-.03 + .06 * q, roll=1.5 * q - 1.5 * (1 - q), pitch=-2.5 * q + (2 if k == 3 else 0), crouch=.02 + (.03 if k == 3 else 0), feet=feet(FR=(-.06 + .10 * q, -.02, .20 * q if k < 3 else 0, 40 * q if k < 3 else 0)), up=('FR',) if k in (1, 2) else (), neck=4 + 4 * q, head=4 + 8 * q, turn_=s * .25, ear=(0, 40, 48, 8, 26, 40, 34)[k], tail=(0, 10, 20, 30, 12, 6, 10)[k],
                swing=s, nose=(None, mixed(CURL, TRUMPET, .4), mixed(CURL, TRUMPET, .85), (22, 10, 10, 14, 14, 8), (14, 4, 6, 12, 18, 20), (10, 4, 8, 16, 24, 26), mixed((10, 4, 8, 16, 24, 26), CURL, .7))[k])


def rush(k):
    """The last steps before the enemy: the legs walk on as ever, head and trunk go up, the ears stand out like sails, the tail is stiff."""
    p = elephant.walk(k / 8); b = math.sin(4 * math.pi * (k / 8 - .1)); p.update(neck=13 + 2 * b, head=17 - 3 * b, turn_=p['turn_'] * .5, ear=47 + 5 * b, swing=.35 * p['swing'], tail=36 + 4 * b, nose=tuple(a + 4 * math.sin(4 * math.pi * k / 8 - q * .6) for q, a in enumerate(TRUMPET))); return p


def lift(k):
    """Half way from the walk to the rush, at its first and its fifth step."""
    a, b = elephant.walk(k / 2), rush(4 * k); return {**a, **{q: mix(a[q], b[q], .5) for q in ('neck', 'head', 'turn_', 'ear', 'swing', 'tail', 'nose')}}


def shake(k):
    """After the blow it shakes its head from side to side, the ears clap, the trunk swings after them; then the ears fall and it stands."""
    s = (-1, 1, -.62, .25, 0)[k]; q = (0, .25, .5, .8, 1)[k]
    return body(x=.03 * (1 - q), y=.030 * -s, roll=2.4 * -s, pitch=1.5 * (1 - q), crouch=.03 - .02 * q, feet=feet(), neck=mix(-7, -2, q), head=mix(-6, 0, q), turn_=24 * s, ear=(50, 16, 44, 8, 2)[k], swing=(18, -52, 46, -20, 6)[k], tail=(26, 10, 22, 8, 4)[k], nose=mixed((4, 2, 8, 14, 22, 26), REST_NOSE, q))


def hurt(k):
    """Struck: the head goes back, the trunk up, and it trumpets."""
    if k: return body(x=-.08, y=.02, roll=2, pitch=-2, crouch=.04, feet=feet(), neck=8, head=12, turn_=-7, ear=44, tail=26, swing=-10, nose=mixed(TRUMPET, CURL, .55))
    return body(x=-.13, y=.05, roll=4, pitch=-5, crouch=.05, feet=feet(), neck=16, head=25, turn_=-14, ear=52, tail=40, swing=-18, nose=TRUMPET)


FLAT = elephant.collapse('elephant', 1.)
def fall(k):
    """Trumpets, its knees give way, it sinks on to its chest and goes over on its side; the ground throws the head and legs up once more."""
    if k == 0: return body(x=-.10, y=.03, roll=3, pitch=-6, crouch=.05, feet=feet(), neck=16, head=26, turn_=-10, ear=50, tail=36, nose=TRUMPET)
    if k == 1: return body(x=.02, roll=2, pitch=9, crouch=.11, feet=feet(), neck=6, head=10, turn_=6, ear=34, tail=20, swing=10, nose=(50, 34, 22, 8, -4, -10))
    if k == 2: return body(x=.10, y=.02, roll=5, pitch=15, crouch=.28, feet=feet(FL=(-.10, .02, 0, 34), FR=(-.20, -.02, 0, 40)), neck=-2, head=4, turn_=10, ear=10, tail=8, swing=20, nose=(34, 28, 24, 18, 14, 10))
    kneel = body(x=.12, y=.04, roll=14, pitch=9, crouch=.44, feet=feet(FL=(-.16, .05, 0, 46), FR=(-.26, .02, 0, 50), RL=(-.02, .04, 0, 10), RR=(.10, 0, 0, 14)), neck=-8, head=0, turn_=8, ear=16, tail=4, nose=(34, 26, 20, 16, 16, 14))
    if k == 3: return kneel
    roll, q, legs, head, ear, y = {4: (43, .35, 16, 8, 38, .06), 5: (74, .75, 20, 12, 44, .09), 6: (85, 1, 9, 12, 40, .10), 7: (82, 1, 0, 0, 24, .10)}[k]; p = dict(FLAT)
    p['legs'] = {n: tuple(mix(a, b, q) for a, b in zip(kneel['legs'][n][:3], FLAT['legs'][n])) for n in FLAT['legs']}; p['legs'] = {n: (v[0] + legs * (1 if n[0] == 'F' else .6), v[1] - legs * .8, v[2]) for n, v in p['legs'].items()}
    p.update(roll=roll, pitch=9 * (1 - q), x=.12 * (1 - q), y=y, sag=15 * q, neck=mix(-8, -12, q) + head, head=mix(0, 0, q) + head, turn_=0, ear=ear, nose=tuple(n + head * .7 for n in mixed(kneel['nose'], FLAT['nose'], q)), tail=legs); return p


WIDE = dict(hL=(74, 50), hR=(74, 50), kL=86, kR=86)
NECK = dict(hL=(30, 20), hR=(30, 20), kL=72, kR=72)
FEET = dict(hL=(8, 6), hR=(-8, 6), kL=6, kR=6)


# ------------------------------------------------------------------ the crew
def ankusha(J):
    """The driver's goad: a short staff with a point and a hook."""
    if 'ankus' in J['items']: return
    g = J['items']['ankus'] = joint(J['handR']); wood, br = mat('#7a3e1c', .7), mat('#e0a838', .3, .75); rod((-.13, 0, 0), (.27, 0, 0), .0125, wood, g, seg=7); rod((-.14, 0, 0), (-.11, 0, 0), .018, br, g, seg=7); rod((.25, 0, 0), (.40, 0, 0), .016, br, g, .003, seg=7)
    tube([(.28, 0, 0), (.33, 0, .035), (.33, 0, .080), (.28, 0, .105), (.23, 0, .095)], [.013, .013, .012, .009, .003], br, g, seg=6)


def spearman(anim, k, tilt):
    """Fights on his own account from the seat, with the long spear, down past the animal's head and shoulders."""
    up = lambda **q: P(**{**dict(armR=1, oR=(.10, -.27, .92), vR=(-.6, -1, -.2), ax=(.80, -.22, -.12), aL=(40, 14, -30), eL=46, sp=4 - tilt, sy=-22, hy=14), **WIDE, **q})
    back = dict(oR=(-.16, -.27, .97), ax=(.86, -.20, -.40), sy=-46, hy=36, sp=-4 - tilt); jab = dict(oR=(.36, -.38, .86), ax=(.68, -.56, -.48), sy=30, hy=-22, sp=22 - tilt, head=-6, vR=(-.3, -1, -.1)); half = dict(oR=(.12, -.32, .92), ax=(.76, -.40, -.40), sy=-6, hy=4, sp=8 - tilt)
    if anim == 'idle': s = -1 + 2 * k / 5; return P(aR=(26, 24, -20), eR=66, ax=(.12, -.10, 1), aL=(34, 10, -30), eL=48, sp=3 + 1.5 * abs(s), sr=-3 * s, sy=6 * s, hy=(-16, -14, 0, 12, 24, 26)[k], **WIDE)
    if anim == 'walk': b = math.sin(4 * math.pi * k / 8); s = math.sin(2 * math.pi * (k / 8 - .12)); return P(aR=(26, 24, -20), eR=66, ax=(.14 + .04 * b, -.10, 1), aL=(34, 10, -30), eL=48, sp=5 + 3 * b, sr=-3.5 * s, sy=5 * s, hy=-5 * s, **WIDE)
    if anim == 'guard': return up(**(up() and ({}, half, {**jab, 'sp': 16 - tilt})[k]))
    if anim == 'hurt': return up(sp=(-16, -6)[k], sr=(8, 3)[k], sy=(-30, -24)[k], head=(-14, -6)[k], oR=(-.02, -.30, .98), ax=(.70, -.30, .30), aL=(70, 50, -10), eL=30)
    if anim in ('rush', 'lift'): return up(sp=8 + 2 * math.sin(math.pi * k) - tilt, **{**dict(oR=(-.04, -.28, .98), ax=(.84, -.22, .12)), 'sy': -30, 'hy': 24}) if anim == 'rush' else spearman('walk', 4 * k, tilt)
    if anim == 'wind': q = (0, .15, .35, .75, 1)[k]; return up(sp=mix(12, 1, q) - tilt, sr=(5, -5, 3, 0, 0)[k], sy=mix(-10, 4, q), hy=mix(6, -8, q), oR=mixed((.12, -.32, .92), (.16, -.30, .84), q), ax=mixed((.76, -.40, -.30), (.14, -.10, 1), q), aL=(48, 12, -26), eL=36)
    if anim == 'attack': return up(**[{}, {**back, 'sy': -34}, back, back, {**half, 'sp': 16 - tilt}, jab, half][k])
    return up(**[{}, back, dict(oR=(.06, -.28, .84), ax=(.70, -.25, .50), sp=8 - tilt, aL=(66, 6, -10), eL=20), dict(oR=(-.10, -.28, .98), ax=(.84, -.24, -.10), sp=2 - tilt, sy=-34, hy=26, aL=(60, 8, -14), eL=26), {**half, 'sp': 20 - tilt, 'head': -8}, {**jab, 'ax': (.46, -.74, -.50), 'sy': 10, 'hy': -34}, half][k])


def driver(anim, k, tilt):
    """Sits on the neck, steers with knees and toes, and points the way with the goad."""
    base = lambda **q: P(**{**dict(armR=1, oR=(.27, -.17, .76), vR=(-.5, -1, -.4), ax=(.85, .10, .35), aL=(48, 8, -14), eL=20, sp=8 - tilt), **NECK, **q})
    if anim == 'idle': s = -1 + 2 * k / 5; return base(sp=6, sr=-2.5 * s, hy=(20, 16, 8, -6, -18, -20)[k], oR=(.25, -.17, .72 + .01 * k), ax=(.80, .15, .10 + .06 * k))
    if anim == 'walk': b = math.sin(4 * math.pi * k / 8); s = math.sin(2 * math.pi * (k / 8 - .12)); return base(sp=9 + 3 * b, sr=-3 * s, oR=(.28, -.17, .75 + .012 * b))
    if anim == 'guard': return base(**(dict(oR=(.22, -.22, .90), ax=(.60, 0, .80)), dict(oR=(.28, -.20, .84), ax=(.75, 0, .60)), dict(oR=(.33, -.16, .78), ax=(.90, .05, .30)))[k], sr=(2, 0, -2)[k])
    if anim == 'hurt': return base(sp=(-16, -4)[k], sr=(6, 2)[k], head=(-12, 0)[k], oR=(.14, -.32, .92), ax=(.3, -.3, .9), aL=(70, 6, -10), eL=12)
    if anim == 'rush': b = math.sin(4 * math.pi * k / 8); return base(sp=-2 + 2 * b - tilt, oR=(.10, -.22, 1.10), ax=(.45, -.05, .9), aL=(52, 8, -14), eL=14)      # leans back, goad high
    if anim == 'lift': return base(sp=5 - tilt, oR=(.20, -.20, .94), ax=(.70, 0, .70))
    if anim == 'wind': q = (0, .2, .45, .8, 1)[k]; return base(sp=mix(20, -3, q) - tilt, sr=(4, -4, 3, 0, 0)[k], head=mix(-8, 4, q), oR=mixed((.34, -.16, .80), (.14, -.24, .92), q), ax=mixed((.95, 0, .10), (.45, -.1, .9), q), aL=(mix(60, 40, q), 8, -14), eL=mix(8, 26, q))      # thrown forward, he sits up again
    if anim == 'attack': return base(**[{}, dict(oR=(.05, -.24, 1.12), ax=(-.10, -.10, 1), sp=2 - tilt), dict(oR=(0, -.24, 1.16), ax=(-.30, -.10, .9), sp=0 - tilt), dict(oR=(.20, -.22, 1.10), ax=(.70, 0, .70), sp=8 - tilt), dict(oR=(.36, -.18, .96), ax=(1, 0, .05), sp=20 - tilt), dict(oR=(.34, -.18, .92), ax=(1, 0, .15), sp=10 - tilt), dict(oR=(.26, -.21, .90), ax=(.70, 0, .65), sp=9 - tilt)][k])
    return base(**[{}, dict(sp=12 - tilt), dict(sp=12 - tilt, aL=(66, 6, -10), eL=6, oR=(.30, -.10, .90), ax=(.60, .1, .8)), dict(sp=2 - tilt, oR=(.24, -.20, .96), ax=(.4, 0, .9)), dict(sp=17 - tilt, head=-6, oR=(.34, -.16, .80), ax=(.95, 0, .10)), dict(sp=10 - tilt, oR=(.32, -.28, .86), ax=(.8, -.5, .2)), dict(oR=(.25, -.21, .88), ax=(.65, 0, .72))][k])


_B = dict(armL=1, armR=1, py=-30, vL=(-.1, .5, -1), vR=(-1, -.8, .35))
NOCKED, DRAWN = dict(sp=4, sy=-34, hy=54, ax=(.16, .10, 1), oL=(.38, .05, .84), oR=(.12, -.10, .80), draw=.5, ikR=1), dict(sp=-3, sy=-48, hy=70, ax=(0, .10, 1), oL=(.52, -.02, .965), oR=(.05, -.05, .96), draw=1, ikR=1)
LOOSED, REACH, FETCH = dict(sp=-5, sy=-54, hy=74, ax=(.16, .10, 1), oL=(.53, -.02, .95), oR=(-.13, -.17, .99)), dict(sp=1, sy=-34, hy=46, ax=(.20, .08, 1), oL=(.42, .05, .84), oR=(-.10, -.10, 1.08), vR=(-.5, -1, .8)), dict(sp=7, sy=-26, hy=42, head=-8, ax=(.30, .10, .95), oL=(.36, .08, .78), oR=(.22, -.05, .84))
def bend(t):
    """The bow t of the way drawn (0 = arrow on the string, 1 = full)."""
    q = {k: mix(NOCKED[k], DRAWN[k], t) for k in NOCKED if k not in ('draw', 'ikR')}; return P(**{**_B, **q, 'draw': .5 if t < .5 else 1, 'ikR': 1, **FEET})
def bow(q): return P(**{**_B, **q, **FEET})


def archer(anim, k, first, tilt, up=0):
    """first: whether this man shoots in the first kind of attack or in the second; between his shots he picks his next mark. Returns pose and turn on his feet."""
    if anim == 'lift': anim, k = 'walk', 4 * k
    if anim == 'wind': return dict(bend((.05, .15, 0, .1, 0)[k]), sr=(5, -5, 3, 0, 0)[k]), (0 if first else 22) + (0, 3, 2, 1, 0)[k]
    if anim in ('idle', 'walk', 'rush'):
        s = -1 + 2 * k / (5 if anim == 'idle' else 7); w = anim != 'idle'; b = math.sin(4 * math.pi * k / 8) if w else 0; r = math.sin(2 * math.pi * (k / 8 - .12)) if w else s
        return P(armL=1, oL=(.18, .215, .60 + .01 * b), vL=(-.7, .5, -.6), aR=(18, 16, -14), eR=34, ax=(.16, .05, 1), sp=3 + 2.5 * b, sr=-3 * r, hy=(0 if w else (26, 18, 4, -12, -24, -26)[k] * (1 if first else -1)), sy=(0 if w else 6 * s), **FEET), 0
    turn = 0 if first else 22
    if anim == 'hurt': return bow(dict(NOCKED, sp=(-14, -3)[k], sr=(9, 4)[k], head=(-12, 0)[k])), turn
    if anim == 'guard': return dict(bend((0, .22, .4)[k] if first else (.05, .3, .1)[k]), sr=(2, 0, -2)[k]), turn + (0, 4, 9)[k] * (1 if first else -1)
    if (anim == 'attack') == first:
        p = [None, bend(.6), bend(1), bow(LOOSED), bow(REACH), bow(FETCH), bend(-.12)][k]; p['sp'] -= tilt + up * (0, .6, 1, 1, .5, .2, 0)[k]; return p, turn * (0, .4, 0, 0, .3, .6, .9)[k]
    p = bend((0, .1, .25, .3, .3, .2, .05)[k]); p['sp'] -= tilt; return p, turn + (0, 3, 8, 12, 12, 6, 2)[k] * (1 if first else -1)


# ------------------------------------------------------------------ the pair of horses
def pair(anim, k, n):
    """Pose of horse n (0 on the left)."""
    L = lambda s, q: {s + 'L': tuple(30 * q if i == 0 else (34, -104, -40)[i - 1] * q for i in range(4))}
    side = lambda v: v if n == 0 else {a[0] + ('R' if a[1] == 'L' else 'L'): b for a, b in v.items()}
    ease = {'RR' if n else 'RL': (12, -20, 12, -18)}
    if anim == 'idle': a, h, t, s = ((-2, -5, 0, -3), (-10, -12, 8, 0), (-16, -14, 2, 5), (-12, -6, 12, 9))[k] if n else ((4, -4, 4, 4), (6, 0, 0, 1), (0, -8, 10, -3), (-8, -10, 2, -6))[k]; return dict(legs=ease, neck=a, head=h, tail=t, side=s)
    if anim == 'guard': a, h, t, s, q = ((6, 2, 10, 4, 0), (0, -8, 16, 0, 0), (8, 6, 8, -4, 0))[k] if n else ((-4, -8, 12, -3, 0), (4, 0, 8, 2, .35), (-2, -6, 18, 5, .75))[k]; return dict(legs=side(L('F', q)), neck=a, head=h, tail=t, side=s)
    if anim == 'hurt': u = (1, .45)[k] * (1 if n else .8); return dict(legs=side(L('F', .55 * u)) if n else {}, neck=16 * u, head=(12, -14)[n] * u, tail=26 * u, side=(-9, 8)[n] * u, pitch=-3 * u)
    q = (0, .4, .8, 1, .7, .4, .15)[k]      # the string twangs above their backs: heads up, ears back
    if anim == 'attack': return dict(legs=side(L('F', .3 * q)) if n else {}, neck=mix((-4, 6)[n], (8, -4)[n], q), head=mix((-8, 2)[n], (4, -12)[n], q), tail=10 + 14 * q, side=(-3, 4)[n] + (6, -6)[n] * q)
    return dict(legs={} if n else side(L('F', .45 * q)), neck=mix((-4, 6)[n], (-10, 12)[n], q), head=mix((-8, 2)[n], (-14, 8)[n], q), tail=12 + 10 * q, side=(-3, 4)[n] + (-5, 5)[n] * q)


SPIN = 216      # degrees the wheels turn in one round of the walk: a wheel of .414 tiles covers 1.56 tiles, and the spokes fall on their own places again


# ------------------------------------------------------------------ one picture
def pose(M, f_anim, i, n, d):
    """Sets animals, crew and vehicle of Mounted M for one frame."""
    kind = M.kind; who = M.who if M.who in SCORE else kind; score = SCORE[who][f_anim][i]; anim, k = ('guard', 0) if score == 'g0' else (f_anim, score)
    for o in M.lines: bpy.data.objects.remove(o)
    M.lines = []; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); rot = k if anim == 'rot' else -1; dead = anim in ('die', 'rot'); step_ = 7 if anim == 'rot' else k; tilt = 0
    if kind == 'elephant':
        b = M.beasts[0][0]; tower = who in ('warelephant', 'naiki'); b.root.matrix_basis = F @ Matrix.Scale(b.scale, 4)
        p = fall(step_) if dead else idle(k) if anim == 'idle' else elephant.walk(k / 8) if anim == 'walk' else guard(k) if anim == 'guard' else hurt(k) if anim == 'hurt' else rush(k) if anim == 'rush' else lift(k) if anim == 'lift' else shake(k) if anim == 'wind' else brace(k, anim == 'attack2') if tower else gore(k) if anim == 'attack' else stamp(k)
        b.show(rot); tilt = p.get('pitch', 0) * .8
        for _ in range(9):      # the trunk curls out of the way of the ground
            b.pose(**p); bpy.context.view_layer.update()
            if dead and step_ > 3 or b.low() > -.02: break
            p['nose'] = tuple(a + q for a, q in zip(p['nose'], (0, 2, 5, 8, 8, 6)))
        if dead and step_ > 3: b.root.location.z -= b.low()
    else: tilt = car(M, anim, k, step_, rot, dead, F)
    bpy.context.view_layer.update()
    for q, (J, item, at_, land) in enumerate(M.riders):
        base = M.cbody if M.car else M.beasts[0][0].tr; off = Vector(at_) - (Vector((-.80, 0, .47)) if M.car else Vector()); seat = base.matrix_world.copy() @ Matrix.Translation(off); arch = item == 'bow'
        if item in ('queen', 'boy'): apply(J, royal(anim, k, item == 'queen', tilt), d, anim, k, '', seat=seat @ Matrix.Scale(1 if item == 'queen' else .66, 4)); continue
        if not arch and item != 'spear' and not M.car: ankusha(J); item = 'ankus'
        sit = {} if M.car or arch else NECK if item == 'ankus' else WIDE
        if dead:
            if step_ < 3:      # still holding on
                q_ = dict(P(sp=(-16, 14, 20)[step_], sr=(6, -4, -10)[step_], head=(-14, 0, 6)[step_], aR=((60, 60, 0), (50, 40, -10), (70, 80, 0))[step_], eR=40, aL=((50, 40, 0), (60, 20, -10), (80, 60, 0))[step_], eL=36, ax=(.5, -.5, .7) if not arch else (0, 0, 0)), **(sit or FEET)); apply(J, q_, d, 'die', 0, item, seat=seat)
            else:
                u = min(1, (0, 0, 0, .18, .48, .80, 1, 1)[step_] + .05 * (q % 2) * (step_ < 6)); v = min(1, u / .85); s = Vector(at_) + Vector((.10, -.12, -.30 if not M.car else -.10)); z = s.z * (1 - v ** 1.7)
                apply(J, at(DIE, .30 + .70 * u), d, anim if rot >= 0 else 'die', k if rot >= 0 else step_, item, at=(s.x + (land[0] - s.x) * v, s.y + (land[1] - s.y) * v, z))
            continue
        if arch:
            first = q == 1 and not (who == 'naiki' and anim == 'attack2'); w, turn = archer(anim, k, first if not M.car else anim != 'attack2', tilt, up=0 if not M.car else 3); lean = 0
            if M.car and anim == 'attack2': e = (0, .5, 1, 1, .7, .4, .15)[k]; w['sr'] += 13 * e; w['oL'] = (w['oL'][0], w['oL'][1] - .03 * e, w['oL'][2]); turn = -20 * e      # leans out over the rail and shoots past the horses' flank
            elif M.car: turn = 0
            elif who == 'naiki': turn += 30 if anim in ('attack', 'attack2') else 0      # past the queen, not over her shoulder
            seat = seat @ Matrix.Rotation(R(turn), 4, 'Z')
        elif item == 'spear': w = spearman(anim, k, tilt)
        elif M.car: w = reins(anim, k, tilt)
        else: w = driver(anim, k, tilt)
        apply(J, w, d, anim, k, item, seat=seat)
        if M.car and q == 0: M.rein(J)
    if M.extra:      # the parapet rides along, then drops beside the fallen animal and rots away with the cloth
        j, up, down, lie = M.extra; m = M.beasts[0][0].tr.matrix_world @ Matrix.Translation(up)
        if dead and step_ > 2:
            v = (0, 0, 0, .12, .45, .85, 1, 1)[step_]; m0 = m.copy(); a, e = m.translation.copy(), F @ down; m = Matrix.Translation(a.lerp(e, v)) @ (F.to_3x3() @ Matrix.Rotation(R(lie[2] * v), 3, 'Z') @ Matrix.Rotation(R(lie[0] * v), 3, 'X') @ Matrix.Rotation(R(lie[1] * v), 3, 'Y')).to_4x4()
            if v < 1: m.translation.z = max(e.z, a.z * (1 - v * v))
        j.matrix_world = m
        for o in j.children_recursive: o.hide_render = rot >= 3
    bpy.context.view_layer.update(); big = {'chariot': 1.7, 'elephant': 1.95}[kind]; r = POOL.get((anim, k), 0) * big; pl = M.pool
    c = F @ Vector((.05 if not M.car else .45, -.25 if kind != 'elephant' else -.38, 0)); pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r, .01),) * 3
    for o in [pl, *pl.children]: o.hide_render = not r


def royal(anim, k, queen, tilt):
    """The queen stands behind her son, one hand on his shoulder, and points her men the way; the boy holds on to the rail."""
    b = math.sin(4 * math.pi * k / 8) if anim == 'walk' else 0; s = -1 + 2 * k / 5 if anim == 'idle' else 0; q = (0, .4, .9, 1, 1, .6, .2)[k] if anim in ('attack', 'attack2') else (.3, .5, .7)[k] if anim == 'guard' else 0; back = (1, .3)[k] if anim == 'hurt' else 0
    if queen: return P(sp=3 + 2 * b - tilt - 8 * back, sr=-2 * s, hy=(14, 10, 4, -6, -12, -14)[k] if anim == 'idle' else -4 * q, head=-3 + 5 * back, aL=(34 + 14 * back, 4, -10), eL=34, aR=(16 + 62 * q, 12, -16 + 14 * q), eR=58 - 46 * q, wR=0, **FEET)
    return P(sp=5 + 2 * b - tilt - 5 * back, hy=(-20, -12, 0, 12, 20, 22)[k] if anim == 'idle' else 6 * q, head=-6, armL=1, oL=(.225, .10, .69), vL=(-.5, .6, -.6), armR=1, oR=(.225, -.12, .69), vR=(-.5, -.6, -.6), wR=0, **FEET)


def reins(anim, k, tilt):
    """The chariot's driver: gives with the horses, hauls back when they start."""
    hold = lambda sp=8, up=58, el=16, **q: P(sp=sp - tilt, aL=(up, 4, -14), eL=el, aR=(up, 4, -14), eR=el, **{**dict(hL=(10, 6), hR=(-8, 6), kL=12, kR=6), **q})
    if anim == 'idle': return hold(6, 54, 24, hy=(0, 10, 22, 26)[k], sy=(0, 2, 5, 6)[k])
    if anim == 'walk': b, s = math.sin(4 * math.pi * k / 8), math.sin(2 * math.pi * k / 8); return hold(13 + 4 * b, 62 + 7 * s, 14 - 6 * s, sr=2 * s, kL=18 + 5 * b, kR=14 + 5 * b, hL=(16, 6), hR=(2, 6))
    if anim == 'guard': return hold((6, 9, 5)[k], (52, 58, 50)[k], (34, 22, 38)[k], hy=(-4, 0, 6)[k])
    if anim == 'hurt': return hold((-12, -3)[k], (40, 48)[k], (70, 50)[k], sr=(-7, -3)[k], head=(-12, 0)[k], hL=(24, 8), kL=20)
    q = (0, .4, .8, 1, .6, .3, .1)[k]; return hold(7 + 12 * q, 54 + 6 * q, 32 - 6 * q, hy=6 * q, sr=6 * q, head=6 * q, hL=(14, 6), kL=14 + 16 * q, kR=8 + 16 * q)      # ducks away from the bow


def car(M, anim, k, step_, rot, dead, F):
    """Horses, body and wheels. Returns how far the floor leans forward."""
    u = (0, .10, .30, .50, .70, .88, 1., 1.)[step_] if dead else None; t = k / 8
    for n, (b, (x, y)) in enumerate(M.beasts):
        b.root.matrix_basis = F @ Matrix.Translation((x, y, 0)) @ Matrix.Scale(b.scale, 4)
        if dead:
            b.root.matrix_basis = b.root.matrix_basis @ Matrix.Translation(((-.10, .16)[n] * u, 0, 0)) @ Matrix.Rotation(R((13, 5)[n] * min(1, u * 1.2)), 4, 'Z')     # not mirror images of each other
            p = horse.collapse('horse', min(1, u * (1.0 if n == 0 else 1.15)), n == 0); p['y'] = (-.18 if n else .20) * min(1, u * 1.3)
            if step_ == 6: p['head'] += 10; p['neck'] += 7
        elif anim == 'walk': q = t + .05 * n; p = dict(legs=horse.gait('horse', q, TROT, (0, .5, .5, 0)), neck=-4 + 3 * math.sin(4 * math.pi * q), head=2 - 2 * math.sin(4 * math.pi * q), tail=24 + 5 * math.sin(2 * math.pi * q), z=.02 * (1 + math.sin(4 * math.pi * q)))
        else: p = pair(anim, k, n)
        b.show(rot); b.pose(**p); bpy.context.view_layer.update(); b.root.location.z -= b.low() - p.get('z', 0)
    q = 0 if not dead else min(1, u / .7); q = q * q * (3 - 2 * q); M.croot.matrix_basis = F; rock = [0, 0, 0]      # roll, pitch, lift of the body
    if anim == 'walk': rock = [1.6 * math.sin(2 * math.pi * t), 1.8 * math.sin(4 * math.pi * t + .8), .010 * math.sin(4 * math.pi * t)]
    elif anim in ('attack', 'attack2') and not dead: e = (0, .3, .7, 1, .5, .1, 0)[k]; rock = [-2.2 * e if anim == 'attack2' else .5 * e, -1.4 * e, 0]
    elif anim == 'hurt': rock = [(3.0, 1.0)[k], (-3.5, -1.2)[k], (.02, 0)[k]]
    elif anim == 'guard': rock = [(.5, 0, -.5)[k], (.4, -.3, .3)[k], 0]
    M.cbody.rotation_euler = (R(-34 * q + rock[0]), R(16 * q + rock[1]), 0); M.cbody.location = (-.80 - .05 * q, .05 * q, .47 - .10 * q + rock[2]); inv = Euler(M.cbody.rotation_euler).to_matrix().inverted()
    for w, y in zip(M.wheels, (1, -1)):
        w.rotation_euler = (R(76 * q) if y > 0 else 0, R(SPIN * t) if anim == 'walk' else R(40 * min(1, (u or 0) * 2)), 0); w.location = (-.08 - .30 * q * (y > 0), y * .45 + .10 * q * (y > 0), -.16 * q if y > 0 else 0)
        if not dead:      # wheels stay on the ground while the body rocks on them
            w.location = inv @ (Vector((-.88, y * .45, .47)) - M.cbody.location); w.rotation_euler = (inv @ Matrix.Rotation(R(SPIN * t if anim == 'walk' else 0), 3, 'Y')).to_euler()
    for o in M.car: o.hide_render = False
    for o in M.shaft[1:]: o.hide_render = dead
    if rot < 3: M.lines.append(M.pennant({'walk': t, 'idle': (0, .16, .33, .5)[k % 4], 'guard': (0, .2, .4)[k % 3]}.get(anim, .15 * k), 1 if not dead else max(.25, 1 - u)))
    bpy.context.view_layer.update()
    if dead:
        low = min((M.carco[o.name] @ np.array(o.matrix_world)[2]).min() for o in M.car if not o.hide_render); M.croot.location.z -= low * q
    return rock[1]


TROT = .66
