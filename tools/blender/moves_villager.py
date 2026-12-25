"""Every movement of the villager, each with a body line, a tool and a rhythm of its own. Loaded at the end of people.py.

A work loop is a list of different pictures and the order in which they are shown (one tenth of a second each, 1.1 s in all), so that he
pauses with the axe behind his shoulder and strikes fast, and pictures shown twice are stored once. The tool lands in picture 8 of 11.

    python tools/blender/moves_villager.py <outdir> check:villager     how high the tools hang in every frame (nothing may go through the ground)
    python tools/blender/moves_villager.py <outdir> heads:villager     where the load sits on his head, written to the manifest
"""
import json
from PIL import Image
from core import *
import people
from people import NOCK, P, SETS, TIMES, TWIN, STAND, NW, ND, NR, DIE, SHIN, SCALE, lin, C, dyed, on, weave, MAD, CRM, TUR, walk, at

V = {}      # movement: (pictures, order in which they are shown)


def of(base):
    return lambda **k: P(**{**base, **k})


def mv(name, item, poses, order): V[name] = (item, poses, order)


# ------------------------------------------------------------------ wood: hips and shoulders turn away, the axe comes round in a slant and bites the trunk; then it is wrenched free
W = of(dict(foot=1, armR=1, ikL=1, gL=(.17, .085, 0), gR=(-.13, -.10, 0), tL=4, tR=50, vR=(-.4, -.8, -.6), vL=(.2, .7, -1), ed=(.2, .4, -.9)))
mv('attack', 'axe', [
    W(sp=13, py=-4, sy=-6, hy=8, dz=.06, oR=(.27, -.12, .70), ax=(.86, .02, .45), sl=.03, ed=(.3, .3, -.8)),
    W(sp=3, py=-18, sy=-18, hy=30, x=-.03, dz=.045, oR=(.13, -.25, .90), ax=(.18, -.42, .88), sl=.14, ed=(.9, 0, .1)),
    W(sp=-7, py=-30, sy=-26, hy=48, x=-.065, dz=.05, fL=8, oR=(-.05, -.26, 1.05), ax=(-.62, -.30, .72), sl=.12, ed=(.5, -.2, .85)),
    W(sp=-10, py=-34, sy=-30, hy=54, x=-.085, dz=.06, fL=14, oR=(-.09, -.25, 1.10), ax=(-.86, -.20, .42), sl=.07, ed=(.3, -.3, .9)),
    W(sp=6, py=0, sy=-20, hy=14, x=.02, dz=.075, fR=12, oR=(.16, -.27, 1.03), ax=(.30, -.62, .66), sl=.03, ed=(.75, .5, -.1)),
    W(sp=23, py=18, sy=12, hy=-24, head=-6, x=.055, dz=.115, fR=30, oR=(.40, -.05, .66), ax=(.95, .10, -.16), ed=(.05, .45, -.9)),
    W(sp=27, py=20, sy=15, hy=-27, head=-6, x=.06, dz=.135, fR=32, oR=(.395, -.03, .62), ax=(.93, .16, -.22), ed=(.05, .45, -.9)),
    W(sp=2, py=2, sy=-4, hy=4, x=-.065, dz=.105, fL=-10, oR=(.22, -.08, .70), ax=(.96, .10, .10), sl=.05, ed=(.05, .4, -.9)),
], [0, 1, 2, 2, 3, 3, 4, 5, 6, 6, 7])

# ------------------------------------------------------------------ stone and iron: feet side by side, the pick goes straight up over his head, he drops into his knees with it and prises the piece loose
M = of(dict(foot=1, armR=1, ikL=1, gL=(.06, .135, 0), gR=(-.04, -.135, 0), tL=22, tR=26, vR=(-.3, -1, -.4), vL=(-.1, 1, -.5)))
mv('mine', 'pick', [
    M(sp=33, dz=.17, x=-.03, oR=(.29, -.06, .47), ax=(.93, .03, -.05), sl=.10),
    M(sp=14, sy=-10, hy=6, dz=.09, oR=(.24, -.14, .80), ax=(.50, -.10, .86), sl=.18),
    M(sp=-6, sy=-6, hy=5, dz=.03, head=-4, oR=(.08, -.12, 1.17), ax=(-.50, -.04, .86), sl=.12),
    M(sp=-15, dz=-.005, x=-.015, fL=14, fR=14, head=6, oR=(.00, -.07, 1.24), ax=(-.93, .03, .10), sl=.02),
    M(sp=12, dz=.07, x=.01, fL=4, fR=4, oR=(.34, -.06, 1.04), ax=(.66, .02, .72)),
    M(sp=50, dz=.24, x=-.05, head=-12, oR=(.45, -.05, .47), ax=(.87, .04, -.40)),
    M(sp=44, dz=.215, x=-.075, head=-10, oR=(.40, -.05, .55), ax=(.78, .04, -.56)),
    M(sp=38, dz=.19, x=-.06, head=-6, oR=(.33, -.06, .50), ax=(.90, .03, -.24), sl=.05),
], [0, 1, 2, 3, 3, 3, 4, 5, 6, 6, 7])

# ------------------------------------------------------------------ field: the short kodali. He works bent low, chops the blade into the soil and drags the clod towards his feet
H = of(dict(foot=1, armR=1, ikL=1, lh=-.17, gL=(.12, .10, 0), gR=(-.15, -.09, 0), tL=14, tR=36, vR=(-.5, -.9, -.3), vL=(.1, 1, -.4), head=-10))
mv('hoe', 'hoe', [
    H(sp=43, dz=.10, x=-.03, oR=(.30, -.11, .56), ax=(.92, .02, .16)),
    H(sp=26, sy=-12, hy=6, dz=.06, x=-.03, oR=(.23, -.17, .90), ax=(.42, -.10, .90)),
    H(sp=38, sy=-2, dz=.10, x=.0, oR=(.42, -.09, .72), ax=(.88, .02, .42)),
    H(sp=55, sy=6, dz=.15, x=.02, fR=14, oR=(.44, -.06, .33), ax=(.88, .04, -.44)),
    H(sp=52, sy=0, dz=.14, x=-.03, oR=(.33, -.08, .33), ax=(.86, .04, -.46)),
    H(sp=49, sy=-6, dz=.12, x=-.06, oR=(.23, -.11, .43), ax=(.90, .03, -.26)),
], [5, 0, 0, 1, 1, 1, 2, 3, 3, 4, 4])

# ------------------------------------------------------------------ harvest: squatting, the left hand gathers the stalks, the sickle is drawn through them and the bunch is laid aside
Q = of(dict(foot=1, armR=1, armL=1, x=-.10, dz=.37, gL=(.09, .12, 0), gR=(-.08, -.11, 0), tL=24, tR=30, fL=14, fR=34, head=-14, vR=(-.2, -1, .15), vL=(-.1, 1, .2)))
mv('reap', 'sickle', [
    Q(sp=40, sy=-6, oL=(.42, .07, .30), oR=(.26, -.26, .24), ax=(.65, -.65, .10)),
    Q(sp=45, sy=8, oL=(.42, .07, .28), oR=(.44, -.13, .12), ax=(.55, .80, .05)),
    Q(sp=41, sy=-6, x=-.12, oL=(.40, .07, .29), oR=(.30, -.13, .13), ax=(.70, .68, .05)),
    Q(sp=34, sy=-16, hy=10, x=-.13, oL=(.36, .10, .42), oR=(.15, -.26, .20), ax=(.75, .30, .10)),
    Q(sp=30, sy=26, hy=-4, x=-.11, oL=(.20, .30, .34), oR=(.24, -.18, .26), ax=(.80, -.10, .35)),
    Q(sp=36, sy=10, x=-.10, oL=(.33, .17, .34), oR=(.24, -.24, .26), ax=(.72, -.45, .25)),
], [5, 0, 0, 0, 1, 1, 2, 3, 3, 4, 4])
SHEAF = {0: 1, 1: 1, 2: 1, 3: 2, 4: 3}      # reap picture: stalks standing, lifted, laid aside

# ------------------------------------------------------------------ after the hunt: the same squat, the left hand holds, the right draws a short knife towards him in long quiet strokes
mv('carve', 'knife', [
    Q(sp=42, sy=4, oL=(.41, .09, .22), oR=(.46, -.27, .18), ax=(.72, .62, -.30)),
    Q(sp=40, sy=-1, x=-.105, oL=(.41, .09, .22), oR=(.42, -.32, .17), ax=(.72, .62, -.34)),
    Q(sp=37, sy=-7, x=-.115, oL=(.40, .10, .23), oR=(.36, -.36, .18), ax=(.74, .58, -.30)),
    Q(sp=34, sy=-10, hy=4, x=-.12, oL=(.38, .11, .27), oR=(.31, -.34, .23), ax=(.80, .45, -.10)),
    Q(sp=37, sy=-3, x=-.11, oL=(.39, .10, .25), oR=(.39, -.29, .26), ax=(.76, .52, -.12)),
], [0, 0, 1, 2, 2, 3, 3, 3, 4, 4, 0])

# ------------------------------------------------------------------ berries: a basket on his left hip; he stretches on his toes, plucks and drops them in
F = of(dict(foot=1, armR=1, armL=1, gL=(.07, .09, 0), gR=(-.05, -.08, 0), tL=18, tR=20, oL=(.17, .23, .60), vL=(-.6, 1, -.2), vR=(.1, -1, -.4)))
mv('forage', '', [
    F(sp=4, sy=10, hy=-6, sr=-3, dz=.015, head=-6, oR=(.27, -.13, .96)),
    F(sp=8, sy=24, hy=-14, sr=-7, x=.035, dz=-.005, fL=16, fR=20, head=-20, oR=(.33, -.06, 1.27)),
    F(sp=3, sy=8, hy=-2, sr=-3, dz=.03, x=-.01, head=-12, oR=(.30, -.10, 1.10)),
    F(sp=8, sy=12, hy=8, dz=.035, y=.01, head=10, oR=(.24, -.02, .84)),
    F(sp=13, sy=16, hy=22, sr=5, dz=.045, y=.015, head=20, oR=(.16, .12, .74)),
], [0, 1, 1, 1, 2, 2, 3, 4, 4, 4, 3])
FRUIT = (2, 3)

# ------------------------------------------------------------------ building: on one knee he sets a peg with a light tap and drives it with the mallet ...
B = of(dict(foot=1, armR=1, armL=1, x=-.02, dz=.335, gL=(.24, .10, 0), gR=(-.25, -.08, 0), tL=12, tR=8, fR=62, oL=(.42, .055, .20), vL=(0, 1, .1), vR=(-.6, -.9, -.4), head=-6))
mv('build', 'hammer', [
    B(sp=20, sy=0, oR=(.24, -.14, .56), ax=(.72, .24, .66)),
    B(sp=24, sy=6, hy=-4, oR=(.27, -.085, .455), ax=(.86, .42, -.02)),
    B(sp=10, sy=-16, hy=14, oR=(.13, -.23, .74), ax=(.15, .02, .98)),
    B(sp=1, sy=-28, hy=24, x=-.035, oR=(.00, -.26, .87), ax=(-.62, -.10, .78)),
    B(sp=30, sy=12, hy=-8, x=.005, dz=.345, oR=(.275, -.080, .435), ax=(.86, .42, -.05)),
    B(sp=26, sy=8, hy=-5, oR=(.27, -.09, .50), ax=(.83, .38, .30)),
], [5, 1, 0, 2, 3, 3, 0, 4, 4, 5, 0])
# ... or he lashes a bamboo to a post: the rope goes round, then he throws his weight back to draw it tight
L = of(dict(foot=1, armR=1, armL=1, gL=(.10, .11, 0), gR=(-.12, -.10, 0), tL=14, tR=32, vR=(-.3, -1, -.5), vL=(-.1, 1, -.5)))
mv('build2', '', [
    L(sp=10, dz=.03, x=.0, oR=(.33, -.10, .84), oL=(.33, .10, .78)),
    L(sp=14, sy=12, hy=-8, x=.02, dz=.035, oR=(.45, -.10, .93), oL=(.34, .11, .74)),
    L(sp=13, sy=-10, hy=6, x=.02, dz=.045, oR=(.31, -.09, .72), oL=(.45, .10, .88)),
    L(sp=2, x=-.04, dz=.04, oR=(.24, -.15, .84), oL=(.24, .15, .84)),
    L(sp=-9, x=-.13, dz=.075, fL=-6, sy=-6, head=4, oR=(.09, -.22, .86), oL=(.11, .20, .86), vR=(-1, -.7, -.3), vL=(-1, .7, -.3)),
    L(sp=-15, x=-.18, dz=.105, fL=-12, sy=-9, head=8, oR=(.02, -.24, .84), oL=(.05, .22, .84), vR=(-1, -.7, -.3), vL=(-1, .7, -.3)),
], [0, 1, 1, 2, 2, 0, 3, 4, 5, 5, 3])
KNOT = (.47, 0, .83)

# ------------------------------------------------------------------ in danger: a bamboo stick held in both hands across the body, and one hard blow from above
D = of(dict(foot=1, armR=1, ikL=1, lh=-.25, gL=(.15, .085, 0), gR=(-.14, -.09, 0), tL=6, tR=44, vR=(-.5, -.9, -.6), vL=(.1, .8, -1), dz=.055, sp=9, sy=-16, py=-6, hy=18, oR=(.17, -.17, .84), ax=(.52, -.30, .80)))
mv('guard', 'lathi', [D(), D(dz=.072, sp=11, x=.012, hy=14, oR=(.18, -.17, .82), ax=(.56, -.24, .79))], [0, 0, 1, 1])
mv('fight', 'lathi', [
    D(sp=-3, sy=-28, py=-14, hy=34, x=-.05, dz=.05, fL=-6, oR=(.00, -.23, 1.04), ax=(-.25, -.35, .90)),
    D(sp=-7, sy=-26, py=-16, hy=34, x=-.05, dz=.05, gL=(.21, .085, .035), fL=-10, oR=(.02, -.18, 1.16), ax=(-.72, -.25, .62)),
    D(sp=21, sy=10, py=12, hy=-18, x=.10, dz=.11, gL=(.28, .085, 0), fR=26, oR=(.42, -.07, .86), ax=(.98, .08, .02)),
    D(sp=27, sy=16, py=14, hy=-24, head=-6, x=.11, dz=.125, gL=(.28, .085, 0), fR=30, oR=(.38, -.04, .66), ax=(.90, .20, -.36)),
    D(sp=16, sy=-4, py=2, hy=4, x=.04, dz=.085, gL=(.21, .085, .02), fL=-6, fR=12, oR=(.27, -.13, .76), ax=(.86, -.05, .46)),
], [0, 1, 1, 2, 3, 3, 4, 4])
mv('hurt', 'lathi', [
    D(sp=-13, sy=-34, py=-10, sr=-5, hy=40, head=16, x=-.085, dz=.10, fL=-12, oR=(.08, -.24, .90), ax=(.10, -.35, .92)),
    D(sp=0, sy=-24, py=-8, hy=26, head=6, x=-.04, dz=.085, oR=(.13, -.20, .86), ax=(.34, -.32, .86)),
], [0, 1])

# ------------------------------------------------------------------ at rest: he breathes, eases his weight onto the other leg and looks about, wipes his brow with his forearm
I = of({**STAND, 'aR': (2, 9, -12), 'eR': 16, 'aL': (6, 11, -14), 'eL': 24})
brow = dict(armR=1, vR=(.3, -1, -.1))
mv('idle', '', [
    I(),
    I(sp=0, head=1, aR=(3, 11, -13), eR=20, aL=(7, 13, -15), eL=28),
    I(y=.020, pr=4, sr=-5, py=-4, sy=2, sp=3, hy=40, hr=-3, aR=(8, 9, -12), eR=22, aL=(0, 11, -14), eL=15),
    I(sp=4, head=6, oR=(.17, -.16, .88), **brow),
    I(sp=1, head=9, hy=-6, oR=(.115, -.035, 1.105), **brow),
], [0] * 5 + [1] * 4 + [0] * 4 + [1] * 4 + [0] * 2 + [2] * 8 + [0] * 4 + [1] * 4 + [3] + [4] * 5 + [3] + [0] * 6)
# others lean on their stick, or squat on their heels as villagers do
S2 = of(dict(foot=1, armR=1, ikL=1, lh=.47, sl=.40, ax=(-.03, .04, 1), y=-.026, pr=-6, sr=7, py=8, sy=-8, sp=9, gR=(-.03, -.066, 0), gL=(.095, .040, 0), tR=12, tL=34, fL=10, hy=0, head=4, oR=(.20, -.13, .80), vR=(-.3, -1, -.5), vL=(.1, 1, -.6)))
mv('idle2', 'lathi', [S2(), S2(sp=11, dz=.006, head=6), S2(sp=8, hy=-42, sy=-12, head=0)], [0] * 6 + [1] * 5 + [0] * 5 + [1] * 5 + [2] * 9 + [0] * 5 + [1] * 5)
S3 = of(dict(foot=1, armR=1, armL=1, x=-.13, dz=.43, gL=(.04, .115, 0), gR=(.00, -.11, 0), tL=30, tR=32, sp=30, head=-16, oR=(.30, -.13, .38), oL=(.30, .11, .40), vR=(-.1, -1, .1), vL=(-.1, 1, .1)))
mv('idle3', '', [S3(), S3(sp=26, oR=(.30, -.13, .39), oL=(.30, .11, .41)), S3(sp=28, sy=10, hy=40, head=-10), S3(sp=42, head=-4, sy=8, oR=(.37, -.04, .13))], [0] * 5 + [1] * 5 + [0] * 5 + [2] * 9 + [0] * 4 + [3] * 3 + [0] + [3] * 4 + [1] * 4)

# ------------------------------------------------------------------ struck down: he folds over the wound, his knees give way and he drops on his back
G_ = dict(aR=(30, 14, -58), eR=92, aL=(26, 14, -60), eL=88)
FALL = [(0, P(sp=10, head=6, aR=(20, 14, -34), eR=60, aL=(18, 14, -34), eL=60)),
        (.15, P(sp=34, sy=-12, pitch=-3, head=26, hL=(36, 8), kL=46, hR=(10, 8), kR=40, **G_)),
        (.34, P(sp=20, sy=-6, pitch=-14, roll=4, x=.04, head=10, hL=(60, 12), kL=104, hR=(42, 14), kR=104, **G_)),
        (.56, P(sp=4, pitch=-55, sy=6, roll=5, x=.20, head=-6, aR=(40, 60, -30), eR=66, aL=(34, 40, -40), eL=70, hL=(44, 16), kL=78, hR=(26, 12), kR=56, tw=(30, -40, 25, 45), loose=1)), *DIE[-2:]]

# ------------------------------------------------------------------ with a load on his head: back straight, one hand up to hold it, the other arm swings a little, hips do the walking


def haul(i, n):
    p = walk(NW)[i]; s = math.cos(2 * math.pi * i / NW)
    p.update(sp=0, head=3, hy=0, hr=0, sy=p['sy'] * .45, py=p['py'] * 1.3, sr=-p['pr'] * 1.1, armR=1, oR=(.035, -.150 - p['y'], 1.215), vR=(.35, -1, -.25), aL=(3 - 17 * s, 13, -12), eL=22 - 6 * s)
    return p



# ------------------------------------------------------------------ hunting: a short bow of bamboo, arrows in a tube at his right hip. He goes softly, bent a little, and looks ahead
def stalk(i, n):
    p = walk(NW)[i]; s = math.cos(2 * math.pi * i / NW)
    p.update(sp=13, head=-9, dz=.022, sy=p['sy'] * .5, armL=1, oL=(.20 - .04 * s, .195, .70), vL=(-.7, .7, -.7), ax=(.55, .02, .84)); p['aR'] = (4 + 14 * s, 13, -12); p['eR'] = 34 + 6 * s
    return p


N = of(dict(foot=1, armL=1, armR=1, gL=(.17, .055, 0), gR=(-.16, -.06, 0), tL=12, tR=66, py=-28, dz=.055, sp=9, sy=-22, hy=38, head=-4, oL=(.37, .06, .80), vL=(-.1, .5, -1), oR=(.10, -.10, .80), vR=(-1, -.8, .1), ax=(.26, .08, 1), draw=.5, ikR=1, vQ=(-.9, -1, -.7)))
free = dict(draw=0, ikR=0)
mv('shoot', 'bow', [      # the arrow leaves between the third picture and the fourth
    N(sp=4, sy=-34, hy=54, dz=.05, oL=(.46, .03, .90), ax=(.10, .09, 1), vQ=(-1, -.9, -.2)),
    N(sp=1, sy=-46, hy=66, x=-.01, oL=(.52, -.01, .955), ax=(.02, .10, 1), draw=1, vQ=(-1, -.8, .2)),
    N(sp=0, sy=-48, hy=68, x=-.018, oL=(.52, -.01, .965), ax=(.00, .10, 1), draw=1, vQ=(-1, -.8, .2)),
    N(**free, sp=3, sy=-50, hy=70, x=-.004, oL=(.53, -.01, .945), oR=(-.055, -.155, .93), vR=(-1, -.7, .0), ax=(.20, .10, 1)),
    N(**free, sp=8, sy=-36, hy=52, dz=.05, oL=(.44, .05, .82), oR=(-.09, -.225, .70), vR=(-1, -.8, .1), ax=(.32, .10, 1), aa=(.25, .02, -1)),
    N(**free, sp=9, sy=-28, hy=42, dz=.05, oL=(.38, .07, .78), oR=(.06, -.23, .82), vR=(-.8, -1, -.2), ax=(.34, .08, 1), aa=(.55, .05, -.84)),
    N(**free, sp=12, sy=-18, hy=30, head=6, oL=(.35, .07, .77), oR=(.17, -.10, .85), vR=(-.4, -1, -.2), ax=(.28, .08, 1), aa=(.95, .22, -.10)),
    N(),
], list(range(8)))
mv('aim', 'bow', [N(), N(sp=10, hy=46, dz=.063, x=.006, oL=(.375, .055, .815))], [0, 0, 1, 1])

KEEP = {'stalk': (NW, stalk), 'walk': (NW, None), 'haul': (NW, haul), 'die': (ND, FALL), 'load': (4, lambda i, n: haul(0, 8)), 'rot': (NR, None)}
SETS['villager'], TWIN['villager'], n0 = [], {}, 0
LOADS = ('food', 'wood', 'stone', 'iron')
for k in ('idle', 'idle2', 'idle3', 'walk', 'haul', 'attack', 'mine', 'hoe', 'reap', 'forage', 'build', 'build2', 'guard', 'fight', 'hurt', 'load', 'die', 'rot', 'stalk', 'shoot', 'aim'):      # new ones go to the end, so that pictures already rendered keep their numbers
    if k in KEEP: c, q = KEEP[k]; SETS['villager'].append((k, c, 'bow' if k == 'stalk' else '', q)); n0 += c; continue
    it, poses, order = V[k]; SETS['villager'].append((k, len(order), it, (lambda ps, od: lambda i, n: ps[od[i]])(poses, order)))
    for i, o in enumerate(order):
        if order.index(o) != i: TWIN['villager'][n0 + i] = n0 + order.index(o)
    n0 += len(order)
for k in (4, 3): TWIN['villager'][n0 - k] = n0 - 5      # he waits as the shot ends
for k in ('carve', 'bundle'):      # the hunter's: rendered later, so they stand behind everything else
    c, it, q = (1, '', lambda i, n: haul(0, 8)) if k == 'bundle' else (len(V[k][2]), V[k][0], (lambda ps, od: lambda i, n: ps[od[i]])(*V[k][1:]))
    SETS['villager'].append((k, c, it, q))
    if k in V: TWIN['villager'].update({n0 + i: n0 + V[k][2].index(o) for i, o in enumerate(V[k][2]) if V[k][2].index(o) != i})
    n0 += c
TIMES['villager'] = {**{k: len(V[k][2]) * .17 for k in ('idle', 'idle2', 'idle3')}, 'fight': .75, 'guard': 1.2, 'shoot': .85, 'aim': 1.4}


# ------------------------------------------------------------------ his tools and what he works on
def tools(J):
    """Called while the villager is modelled. Things whose name begins with + do not hang in the right hand; after() places them."""
    wood, cord, iron, edge, bam, knot, straw, green = mat('#8a5a30', .8), mat('#e8cf94', .9), mat('#8d999a', .4, .3), mat('#f2f7ee', .3, .2), mat('#dfa035', .6), mat('#8f5c18', .7), mat('#e3b84a', .9), mat('#a9a03a', .9)
    held = lambda: joint(J['handR'], (0, 0, -.018)); T = J['items']
    def rings(g, a, b, r, cols, n):
        for k in range(n): x = a + (b - a) * k / n; rod((x, 0, 0), (x + (b - a) / n, 0, 0), r, mat(cols[k % len(cols)], .7), g, seg=8)
    def cane(g, a, b, r, n=6, at_=lambda x: (x, 0, 0)):
        rod(at_(a), at_(b), r, bam, g)
        for k in range(1, n): x = a + (b - a) * k / n; rod(at_(x - .006), at_(x + .006), r * 1.35, knot, g)
    g = T['hoe'] = held()      # kodali: a broad blade square to a short handle, edge turned towards the man
    rod((-.22, 0, 0), (.34, 0, 0), .0135, wood, g); rings(g, .29, .345, .021, ('#5b371d', '#8d999a'), 3)
    v = [(x, y * w, z) for z, w, x in ((.012, .032, .318), (-.050, .058, .312), (-.165, .066, .272)) for y in (-1, 1)]; v += [(x + .012, y, z) for x, y, z in v]
    mesh(v, [(0, 1, 3, 2), (2, 3, 5, 4), (6, 8, 9, 7), (8, 10, 11, 9), (0, 2, 8, 6), (2, 4, 10, 8), (1, 7, 9, 3), (3, 9, 11, 5), (0, 6, 7, 1), (4, 5, 11, 10)], iron, g, smooth=False); box(.016, .134, .024, (.279, 0, -.160), edge, g)
    g = T['sickle'] = held()      # hansiya: the blade springs from the handle in a half circle
    rod((-.055, 0, 0), (.060, 0, 0), .0125, wood, g); tube([(.060 + .098 * math.sin(R(q)), .078 - .082 * math.cos(R(q)), 0) for q in range(0, 200, 22)], [.009, .012, .013, .0135, .013, .012, .010, .008, .006, .003], edge, g, seg=6)
    g = T['knife'] = held()      # a short straight blade in a wooden handle
    rod((-.050, 0, 0), (.045, 0, 0), .0130, wood, g); rod((.040, 0, 0), (.052, 0, 0), .0150, iron, g); mesh([(.050, y * .0045, z) for y in (-1, 1) for z in (-.017, .015)] + [(.150, y * .0040, z) for y in (-1, 1) for z in (-.016, .012)] + [(.190, 0, .006)], [(0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5), (4, 5, 8), (6, 8, 7), (4, 8, 6), (5, 7, 8), (0, 2, 3, 1)], edge, g, smooth=False)
    g = T['lathi'] = held(); cane(g, -.34, .62, .0140, 7); rod((-.36, 0, 0), (-.31, 0, 0), .017, iron, g); rod((.59, 0, 0), (.635, 0, 0), .018, iron, g); rings(g, -.06, .06, .0165, ('#6b3c1c', '#a56a35'), 6)
    g = T['bow'] = joint(J['handL'], (0, 0, -.018)); L, Z0 = .43, .085; q = [Vector((x * L, 0, .092 * abs(x) ** 1.7 - .004)) for x in [k / 12 for k in range(-12, 13)]]      # a split bamboo, bent and strung, its grip wound with cord
    tube([tuple(p) for p in q], [.0165 - .0065 * abs(k / 12 - 1) for k in range(25)], bam, g, seg=8)
    for k in (2, 7, 17, 22): rod(q[k] - (q[k + 1] - q[k]) * .16, q[k] + (q[k + 1] - q[k]) * .16, .0175, knot, g, seg=8)
    rings(g, -.045, .045, .0195, ('#6b3c1c', '#a56a35'), 5); J['strings'] = []; fl, shaft = mat('#e9dfc6', .9), mat('#c79a54', .8)
    for k, z in enumerate((Z0, .24, NOCK)):
        o = [rod((e * L * .99, 0, Z0), (0, 0, z), .0070, cord, g, seg=5) for e in (-1, 1)]
        if k: o += [rod((0, 0, z), (0, 0, z - .43), .0062, shaft, g, seg=6), rod((0, 0, z - .43), (0, 0, z - .475), .011, iron, g, .001, seg=6), rod((0, 0, z - .012), (0, 0, z - .062), .0115, fl, g, seg=5)]
        J['strings'].append(o)
    g = J['arrow'] = joint(J['handR'], (.012, 0, -.030)); rod((-.10, 0, 0), (.33, 0, 0), .0062, shaft, g, seg=6); rod((.33, 0, 0), (.375, 0, 0), .011, iron, g, .001, seg=6); rod((-.09, 0, 0), (-.035, 0, 0), .0115, fl, g, seg=5)
    g = T['+quiver'] = joint(J['pel'], (-.050, -.150, -.060)); g.rotation_euler = (R(6), R(-24), 0); rod((0, 0, -.12), (0, 0, .13), .031, bam, g, .034, seg=12)      # one length of thick bamboo at the hip, four arrows in it
    for z in (-.118, .012, .126): tube(ringpts(.034, .034, z, n=14), .006, knot, g, closed=True, seg=6)
    for k in range(4): x, y = .016 * math.cos(k * 1.7), .016 * math.sin(k * 1.7); rod((x, y, .10), (x * 1.6, y * 1.6, .235 + .012 * (k % 2)), .0055, shaft, g, seg=5); rod((x * 1.4, y * 1.4, .180), (x * 1.6, y * 1.6, .228), .012, fl, g, seg=5)
    g = T['+sheaf'] = joint(J['body'])      # a bunch of ripe stalks, held a third of the way up
    for k in range(15):
        a = k * 2.4; r = .010 + .0028 * k; x, y = r * math.cos(a), r * math.sin(a); t = 1.75 + .25 * math.sin(k * 5); q = Vector((x * t, y * t, .20 + .03 * math.sin(k * 3)))
        rod((x * 1.05, y * 1.05, -.24), (x * .6, y * .6, 0), .0062, green, g, seg=5); rod((x * .6, y * .6, 0), q, .0062, straw, g, seg=5); rod(q, q + Vector((x * .9, y * .9, .070)), .0135, mat('#f0ca55', .9), g, .004, seg=6)
    g = T['+basket'] = joint(J['pel'], (.040, .205, -.012)); g.rotation_euler = (R(-8), 0, 0)
    dyed([(.075, .098, .092), (.045, .102, .096), (-.02, .092, .086), (-.070, .066, .060)], weave('check', 14, .030, '#d8a24e', '#9a6224', '#6d4014'), g, n=1, amp=0, dark=0, seg=56); tube(ringpts(.100, .094, .076, n=20), .0095, mat('#7a4a1c', .8), g, closed=True, seg=6)
    for k in range(16): a = k * 2.4; r = .082 * math.sqrt(k / 16); ball(.021, mat(('#c0281f', '#8e1626', '#d8431f')[k % 3], .35), g, (r * math.cos(a), r * math.sin(a), .080 + .016 * (1 - k / 16)), seg=8)
    g = T['+fruit'] = joint(J['handR'], (.010, 0, -.055))
    for x, y, z in ((.012, .008, 0), (-.012, -.008, -.008), (.004, -.014, .014), (0, .012, -.022)): ball(.0165, mat('#c0281f', .35), g, (x, y, z), seg=8)
    rod((0, 0, .02), (.02, .03, .045), .010, mat('#4f7a2a', .8), g, .002, seg=5)
    g = T['+peg'] = joint(J['body']); rod((.475, .035, -.01), (.475, .035, .375), .021, wood, g, .024, seg=8); rod((.475, .035, .362), (.475, .035, .383), .027, mat('#c08a4a', .8), g, seg=8)
    g = T['+post'] = joint(J['body']); cane(g, 0, 1.16, .019, 5, lambda z: (KNOT[0], 0, z)); cane(g, -.30, .30, .016, 5, lambda y: (KNOT[0] - .030, y, KNOT[2] + .012))
    for k in range(4): rod((KNOT[0] - .045, -.030, KNOT[2] - .022 + k * .017), (KNOT[0] - .045, .030, KNOT[2] - .010 + k * .017), .0085, cord, g, seg=5)
    for sd in 'RL': T['+rope' + sd] = joint(); rod((0, 0, 0), (0, 0, 1), .0072, cord, T['+rope' + sd], seg=5)
    for n in LOADS:      # what he carries: a coiled cloth on the crown, then a wide basket or a bundle of firewood across
        g = T['+' + n] = joint(J['root']); tube(ringpts(.052, .050, .012, n=16), .017, mat(MAD, .9), g, closed=True, seg=8)
        if n == 'wood':
            q = joint(g, (0, 0, .105)); q.rotation_euler = (0, 0, R(80)); J['wood'] = []
            for k in range(14):
                a, u = k * 2.4, .068 * math.sqrt((k + .4) / 14); y, z = u * math.cos(a), u * math.sin(a); e = .03 * math.sin(k * 7); l = .345 + .04 * math.sin(k * 3.1)
                J['wood'].append(rod((-l + e, y, z), (l + e, y * .9, z * .9), .0195, mat(('#8a5a30', '#6e4524', '#a0703e')[k % 3], .9), q, .017, seg=6)); J['wood'] += [rod((s * l + e - .003, y * (.95 + .05 * s), z), (s * l + e + .003, y, z), .0185, mat('#e0b878', .9), q, seg=6) for s in (-1, 1)]
            for x in (-.17, .17): J['wood'].append(tube([(x, .092 * math.cos(R(b)), .092 * math.sin(R(b))) for b in range(0, 360, 24)], .009, cord, q, closed=True, seg=6))
            continue
        dyed([(.112, .172, .172), (.085, .176, .176), (.050, .158, .158), (.022, .100, .100)], weave('check', 22, .030, '#d8a24e', '#9a6224', '#6d4014'), g, n=1, amp=0, dark=0, seg=88); tube(ringpts(.174, .174, .113, n=26), .0105, mat('#7a4a1c', .8), g, closed=True, seg=6)
        cols, m, sz = {'food': (('#d8431f', '#e8a62a', '#b01f2a', '#e2c044', '#5f8a2e'), 34, .036), 'stone': (('#c4bfb2', '#a9a397', '#d2cdc0'), 20, .052), 'iron': (('#5b5a60', '#77706e', '#a8522c', '#494a52'), 20, .052)}[n]
        for k in range(m):
            a = k * 2.4; u = math.sqrt((k + .3) / m); o = ball(sz * (.85 + .25 * math.sin(k * 5)), mat(cols[k % len(cols)], .35 if n == 'food' else .8), g, (.140 * u * math.cos(a), .140 * u * math.sin(a), .110 + .055 * (1 - u * u)), (1, 1, .9) if n == 'food' else (1.1, .85, .8), (k * 40, k * 25, k * 70), seg=10 if n == 'food' else 6)
    g = T['+bundle'] = joint(J['root']); tube(ringpts(.052, .050, .012, n=16), .017, mat('#d8c39a', .9), g, closed=True, seg=8)      # what a hunter carries: a long bundle wrapped in broad leaves and tied three times
    q = joint(g, (0, 0, .098)); q.rotation_euler = (0, 0, R(76)); J['bundle'] = [rod((-.215, 0, 0), (.215, 0, 0), .066, mat('#3f6a2c', .85), q, seg=14)]
    for k in range(9):      # leaves laid one over the other, each with a pale midrib
        a = R(k * 40 + 12); c, col = (-.075, .080, .0)[k % 3], ('#46692f', '#567c39', '#3a5c2a')[k % 3]; v = []
        for i in range(9):
            t = i / 8; x = c - .180 + .360 * t; w = .62 * math.sin(math.pi * min(1, .06 + t * .94)) ** .7 if t < 1 else 0; r = .076 * (1 - max(0, (abs(x) - .10) / .17) ** 2 * .62) + .004 * (k % 3)
            for j in range(-2, 3): b = a + w * j / 2; z = r + .005 * (1 - abs(j) / 2); v.append((x, z * math.cos(b), z * math.sin(b)))
        J['bundle'] += [mesh(v, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(8) for j in range(4)], mat(col, .7), q), tube([Vector(v[i * 5 + 2]) + Vector((0, math.cos(a), math.sin(a))) * .003 for i in range(9)], .0042, mat('#a9bd6a', .8), q, seg=5)]
    for x in (-.135, 0, .135): r = .087 - .012 * (x != 0); J['bundle'].append(tube([(x, r * math.cos(R(b)), r * math.sin(R(b))) for b in range(0, 360, 24)], .0085, cord, q, closed=True, seg=6))
    J['after'] = after


def crown(J): return J['head'].matrix_world @ Vector((-.006, 0, .122))


def after(J, p, d, anim, i, item):
    """Puts the things that he works on where they belong in this picture."""
    T, face = J['items'], Matrix.Rotation(R(-45 * d), 3, 'Z'); k = V[anim][2][i] if anim in V else -1
    show = {'reap': ['+sheaf'] if k in SHEAF else [], 'forage': ['+basket'] + ['+fruit'] * (k in FRUIT), 'build': ['+peg'], 'build2': ['+post', '+ropeR', '+ropeL'], 'stalk': ['+quiver'], 'shoot': ['+quiver'], 'aim': ['+quiver']}.get(anim, [])
    only = anim in ('load', 'bundle')
    for o in J['wood'] + J['bundle']: o.hide_render = True
    for o in J['meshes']: o.visible_camera = not only
    if only:      # the load alone; the man under it is not seen
        n = '+' + (LOADS[i] if anim == 'load' else anim); bpy.context.view_layer.update(); T[n].location = J['root'].matrix_world.inverted() @ crown(J)
        for o in [*T[n].children, *(J['wood'] if n == '+wood' else J['bundle'] if n == '+bundle' else [])]: o.hide_render = False; o.visible_camera = True
    for n in show:
        for o in T[n].children: o.hide_render = False
    bpy.context.view_layer.update(); up = J['root'].matrix_world.translation.z; B = J['body']; fist = lambda sd: J['hand' + sd].matrix_world @ Vector((0, 0, -.022))
    for n in ('+peg', '+post'): T[n].location = (-p['x'], 0, -up / SCALE)      # they stand on the ground whatever he does
    if anim == 'reap':
        T['+sheaf'].location = B.matrix_world.inverted() @ fist('L'); z = {0: (.05, .05, 1), 1: (-.05, .03, 1), 2: (-.12, -.02, 1), 3: (-.10, .12, 1), 4: (.75, .45, .45)}.get(k, (0, 0, 1))
        T['+sheaf'].rotation_euler = Vector(z).to_track_quat('Z', 'Y').to_euler()
    if anim == 'build2':
        a = Matrix.Rotation(R(-45 * d), 4, 'Z') @ Vector((*KNOT[:2], 0)) * SCALE; a.z = KNOT[2] * SCALE
        for s, sd in ((-1, 'R'), (1, 'L')):
            g = T['+rope' + sd]; b = a + face @ Vector((-.045, s * .025, 0)) * SCALE; q = fist(sd) - b; g.location = b; g.rotation_euler = q.to_track_quat('Z', 'Y').to_euler(); g.scale = (SCALE, SCALE, q.length)
    bpy.context.view_layer.update()


def measure(who='villager'):
    """Where the load is drawn in every picture in which he can carry one: so many sprite pixels from where it is in its own picture, and whether his hand is in front of it."""
    from pixel_art import SIZE
    J = people.soldier(who); fr = people.frames_of('villager'); k = PPU * SIZE; right, up, view = Vector((.7071, .7071, 0)), Vector((-.35355, .35355, .86603)), Vector((-.61237, .61237, -.5)); out, first = {}, [f for f, q in enumerate(fr) if q[0] == 'load'][0]
    for f, (anim, i, n, item, keys) in enumerate(fr):
        if f != first and (anim not in ('idle', 'walk', 'haul') or f in TWIN['villager']): continue
        for d in range(8):
            people.apply(J, people.frame_pose('villager', anim, i, n, keys), d, anim, i, item); c = crown(J); h = J['handR'].matrix_world.translation; out.setdefault(f, []).append((c.dot(right) * k, -c.dot(up) * k, int((h - c).dot(view) < 0 and anim == 'haul')))
    return {str(f): [[round(x - a), round(y - b), w] for (x, y, w), (a, b, _) in zip(q, out[first])] for f, q in out.items() if f != first}


for m in (SETS, TWIN, TIMES): m['villagerw'] = m['villager']      # the woman does the same work


if __name__ == '__main__':
    what = WHAT.split(':')[0]
    if what == 'heads': who = WHAT.split(':')[1]; h = measure(who); manifest(lambda m: m['units'][who].__setitem__('heads', h)); print(len(h), 'pictures')
    if what == 'bare':      # the loads cast no shadow of their own: the man's is there already
        for d in range(8):
            p = os.path.join(OUT, '%s_%d.npz' % (WHAT.split(':')[1], d)); z = dict(np.load(p))
            for f, q in enumerate(people.frames_of('villager')):
                if q[0] in ('load', 'bundle') and str(f) in z: z[str(f)][..., 4] = 0
            np.savez_compressed(p, **z)
    if what == 'add':      # add:<who>:<folder>  <folder> has pictures rendered with FR=; they join those of the whole figure in <outdir>, and the sheet is packed again
        import pixel_art, shutil
        who, new = WHAT.split(':')[1:3]; old = json.load(open(os.path.join(pixel_art.SPR, 'manifest.json')))['units'][who].get('heads'); full = os.path.join(new, 'full'); os.makedirs(full, exist_ok=True)
        for d in range(8):
            n = '%s_%d.npz' % (who, d); z = dict(np.load(os.path.join(OUT, n))); z.update(np.load(os.path.join(new, n))); lack = [f for f in range(len(people.frames_of(who))) if str(f) not in z and f not in TWIN[who]]; assert not lack, (n, 'has no pictures', lack); np.savez(os.path.join(full, n), **z)
        pixel_art.OUT = full; pixel_art.assemble(who); manifest(lambda m: m['units'][who].__setitem__('heads', old)); shutil.rmtree(full)
    if what == 'join':      # join:<who>  the pictures in <outdir> that stand behind those of the present sheet are laid under it, in its own colours; what is there stays as it is, pixel for pixel
        import pixel_art as pa; who = WHAT.split(':')[1]; m = json.load(open(os.path.join(pa.SPR, 'manifest.json')))['units'][who]; fr = people.frames_of(who); n = len(m['frames']) // 8; assert n < len(fr) and not m.get('files'), 'nothing to join'
        old = Image.open(os.path.join(pa.SPR, m['file'])).convert('RGBA'); c = np.unique(np.array(old).reshape(-1, 4), axis=0); c = c[c[:, 3] == 255][:, :3].astype(np.float32); pal = c[~pa.team_of(c[None])[0]]; raw, cut = {}, {}
        for d in range(8):
            z = np.load(os.path.join(OUT, '%s_%d.npz' % (who, d)))
            for f in range(n, len(fr)):
                if f in TWIN[who]: continue
                v = z[str(f)].copy(); v[..., 4] *= fr[f][0] != 'bundle'; raw[d, f] = pa.settle(pa.unpink(v[..., :3]), v[..., 3] > .5, v[..., 4], False, .5, False)      # the load has no shadow of its own
        leaf = np.concatenate([pal, pa.palette_of([v[:2] for (d, f), v in raw.items() if fr[f][0] == 'bundle'], 12)])
        x, y, row, W = 0, old.height + 1, 0, old.width; ax, ay = round(pa.SAX * pa.SIZE), round(pa.SAY * pa.SIZE); pos = {}; cotton = pa.Cotton(who) if who in pa.COTTON else None
        for (d, f), v in raw.items():
            im = pa.sprite(*v, leaf if fr[f][0] == 'bundle' else pal); b = im.getchannel('A').getbbox(); assert b[0] > 0 and b[1] > 0 and b[2] < im.width and b[3] < im.height, ('cut off', d, f); cut[d, f] = (cotton(im.crop(b), d, f, ax - b[0], ay - b[1])[0] if cotton else im.crop(b), ax - b[0], ay - b[1])
        for q in sorted(cut, key=lambda q: -cut[q][0].height):
            w, h = cut[q][0].size
            if x + w > W: x, y, row = 0, y + row + 1, 0
            pos[q] = (x, y); x += w + 1; row = max(row, h)
        new = Image.new('RGBA', (W, y + row)); assert new.height <= 4096; new.paste(old, (0, 0)); [new.paste(cut[q][0], p) for q, p in pos.items()]
        cells = [q for d in range(8) for q in m['frames'][d * n:d * n + n] + [[*pos[d, g], *cut[d, g][0].size, *cut[d, g][1:]] for f in range(n, len(fr)) for g in [TWIN[who].get(f, f)]]]; anims, n0 = {}, 0
        for k, c_, _, _ in SETS[who]: anims[k] = [n0, c_]; n0 += c_
        assert all(anims[k] == v for k, v in m['anims'].items()); pa.save_png(new, os.path.join(pa.SPR, m['file'])); assert (np.array(Image.open(os.path.join(pa.SPR, m['file'])).convert('RGBA'))[:old.height] == np.array(old)).all()
        manifest(lambda q: q['units'][who].update(frames=cells, anims=anims)); print(who, new.size, 'colours', len(leaf), {k: v for k, v in anims.items() if v[0] >= n})
    if what == 'check':
        J = people.soldier('villager')
        for f, (anim, i, n, item, keys) in enumerate(people.frames_of('villager')):
            if not item or item == 'bow' or f in TWIN['villager']: continue
            p = people.frame_pose('villager', anim, i, n, keys); people.apply(J, p, 0, anim, i, item)
            P_ = np.concatenate([J['co'][o.name] @ np.array(o.matrix_world).T for o in J['items'][item].children]); a, b = P_[:, 2].argmin(), P_[:, 0].argmax(); gap = (J['handL'].matrix_world.translation - J['items'][item].matrix_world @ Vector((p['lh'], 0, 0))).length
            print('%-7s %2d low %+.3f at %.2f | reach %.2f at height %.2f | left hand off by %.3f' % (anim, V[anim][2][i], P_[a, 2], P_[a, 0], P_[b, 0], P_[b, 2], gap * p['ikL']))
