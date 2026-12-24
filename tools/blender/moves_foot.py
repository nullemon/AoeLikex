"""How each foot soldier stands, fights, takes a blow: every unit its own movements. Loaded at the end of people.py.

Every movement is a list of key poses (frame, pose); frames between two keys are blended. The blow of an attack lands in frame 3,
which the game shows at 0.32 s when an attack of 8 frames lasts 0.8 s. The feet stay on their marks (gL, gR) unless a foot is lifted.
Attacks begin and end in the guard. People from the left foot forward: shield side to the enemy, weapon arm behind.
"""
from people import P, SETS, TIMES, TWIN, STAND, SHIELD, NW, ND, NR, DIE, at

NAT = 8
PLAY = (0, 0, 1, 2, 2, 1, 0, 3)      # standing at ease: four pictures, each stored once, played in this order in 5.6 s


def keyed(*keys):
    """keys: (frame, pose); the last one is held."""
    return lambda i, n: at(keys, i) if len(keys) > 1 else keys[0][1]


def loop(*keys):
    """keys at 0..1 of the round; it leads back to the first."""
    ks = [*keys, (1, keys[0][1])]; return lambda i, n: at(ks, i / n)


def own(kind, item, anims, **times):
    """anims: {name: (frames, movement)}; walk, die and rot are kept unless named."""
    old = {n: (c, q) for n, c, _, q in SETS[kind]}; old.update(anims); ease = old['idle'][1]; old['idle'] = (len(PLAY), lambda i, n: ease(PLAY[i], 4))
    TWIN[kind] = {i: PLAY.index(q) for i, q in enumerate(PLAY) if PLAY.index(q) != i}
    SETS[kind] = [(n, old[n][0], item, old[n][1]) for n in ('idle', 'walk', 'attack', 'attack2', 'guard', 'hurt', 'die', 'rot') if n in old]
    TIMES[kind] = {'idle': 5.6, 'attack': .8, 'attack2': .8, **times}


def stance(base):
    """A maker of poses that differ from base in what is named."""
    return lambda **k: P(**{**base, **k})


def fall(guard, hand=(.30, -.36, .95), tumble=70, left=(.10, .36, .80)):
    """Struck, a step back, the knees give, he sits down hard and goes over on his back. The weapon leaves the hand and falls beside him.
    The last frame is the pose in which the dead lie (rot)."""
    x, y, z = hand[0] - .20, hand[1] + .58, hand[2]
    return keyed((0, guard(sp=-17, sy=16, sr=-6, hy=-6, head=-26, x=-.05, dz=.06, oR=(.08, -.40, 1.02), vR=(-.4, -1, -.4), oL=left, sf=(.5, 1, .1), fL=-12, fR=0)),
                 (1, guard(sp=4, sy=22, sr=-10, hy=-14, head=14, x=-.13, dz=.13, oR=(.16, -.38, .70), vR=(-.3, -1, -.2), oL=(left[0] + .04, left[1] - .04, left[2] - .16), sf=(.4, 1, 0), gR=(-.27, -.12, 0), tR=52, fR=0, fL=-14)),
                 (2, guard(sp=16, sy=18, sr=-8, hy=-12, head=30, x=-.17, dz=.31, armR=0, aR=(34, 26, 0), eR=30, oL=(left[0] + .06, left[1] - .06, left[2] - .30), sf=(.3, 1, 0), gR=(-.27, -.12, 0), tR=56, fR=16, loose=1, lw=(x, y, z * .72, tumble))),
                 (3, P(pitch=-34, sp=10, sy=10, roll=5, x=.20, head=18, aR=(20, 58, 0), eR=36, aL=(26, 46, 0), eL=34, hL=(78, 16), kL=98, hR=(62, 14), kR=84, tw=(20, -20, 10, 20), loose=1, lw=(x * .5, y * .4, z * .26, tumble * .4))),
                 (4, P(pitch=-66, sp=2, sy=6, roll=5, x=.40, head=2, aR=(46, 92, 0), eR=30, aL=(40, 52, 0), eL=30, hL=(50, 18), kL=80, hR=(36, 13), kR=54, tw=(40, -50, 25, 45), loose=1, lw=(.02, .03, .06, -10))),
                 (5, P(pitch=-88, sp=1, x=.455, head=-10, hy=8, aR=(14, 112, -3), eR=28, aL=(16, 48, 3), eL=22, hL=(15, 21), kL=66, hR=(12, 11), kR=22, tw=(75, -75, 42, 74), loose=1)),
                 (6, P(pitch=-90, sp=0, x=.46, head=0, hy=24, aR=(2, 119, -7), eR=43, aL=(-2, 41, 5), eL=32, hL=(1, 23), kL=60, hR=(0, 9), kR=12, tw=(88, -88, 49, 86), loose=1)),
                 (7, DIE[-1][1]))


# ------------------------------------------------------------------ swordsman: round shield before him, sword drawn back beside the head
SW = stance(dict(foot=1, armR=1, armL=1, gL=(.15, .078, 0), gR=(-.15, -.085, 0), tL=6, tR=44, fR=6, dz=.055, sp=8, sy=-22, hy=18, head=-2,
                 oR=(-.03, -.27, .90), vR=(-.5, -1, -.5), ax=(.50, .12, .85), oL=(.27, -.02, .82), vL=(-.1, 1, -.7), sf=(1, .30, .10)))
sw_guard = loop((0, SW()), (.25, SW(dz=.066, sp=9, sy=-25, hy=21, x=.012, oR=(-.05, -.27, .885), ax=(.40, .02, .92), oL=(.28, -.03, .81))),
               (.5, SW(dz=.076, sp=10, sy=-26, hy=22, x=.018, oR=(-.04, -.27, .87), ax=(.60, .06, .80), oL=(.29, -.03, .80))), (.75, SW(dz=.066, sp=9, sy=-22, hy=18, x=.006, oR=(-.01, -.265, .885), ax=(.68, .14, .72), oL=(.275, -.01, .81))))
sw_cut = keyed((0, SW(sy=-32, hy=27, sp=3, x=-.03, oR=(-.09, -.26, 1.02), ax=(.05, -.05, 1), gL=(.15, .078, .012), fL=-6)),      # falling cut from the right shoulder to the left hip
               (1, SW(sy=-44, hy=36, sp=-5, x=-.055, dz=.045, oR=(-.10, -.20, 1.20), ax=(-.70, -.20, .68), gL=(.19, .078, .035), fL=-12, oL=(.29, .02, .86))),
               (2, SW(sy=-10, hy=6, sp=7, x=.03, dz=.07, oR=(.20, -.18, 1.16), ax=(.42, -.16, .90), gL=(.27, .078, 0), fL=-4, fR=14, oL=(.22, .10, .82), sf=(1, .7, 0))),
               (3, SW(sy=28, hy=-18, sp=18, head=-8, x=.10, dz=.10, oR=(.42, -.03, .92), ax=(.94, .16, -.02), gL=(.27, .078, 0), fR=26, oL=(.10, .20, .78), sf=(.6, 1, 0))),
               (4, SW(sy=44, hy=-30, sp=25, head=-10, x=.11, dz=.115, oR=(.31, .15, .66), ax=(.55, .60, -.55), gL=(.27, .078, 0), fR=30, oL=(.04, .24, .76), sf=(.4, 1, 0), vR=(-.2, -1, .2))),
               (5, SW(sy=38, hy=-26, sp=21, head=-8, x=.09, dz=.105, oR=(.27, .16, .66), ax=(.35, .85, -.35), gL=(.27, .078, 0), fR=26, oL=(.08, .22, .78), sf=(.6, 1, 0), vR=(-.2, -1, .1))),
               (6, SW(sy=6, hy=-2, sp=13, x=.03, dz=.08, oR=(.20, -.12, .76), ax=(.80, .35, .45), gL=(.20, .078, .018), fL=-6, fR=14, oL=(.20, .10, .81), sf=(1, .6, .05))),
               (7, SW(sy=-16, hy=13, sp=9, x=.005, dz=.065, oR=(.02, -.25, .85), ax=(.66, .14, .74))))
_p = dict(tR=26)
sw_shove = keyed((0, SW(sy=-30, hy=26, sp=12, x=-.03, dz=.09, oR=(-.12, -.24, .74), ax=(.95, .10, .10), oL=(.20, -.03, .80), vR=(-1, -.45, -1))),      # the shield is rammed forward, then the point goes in beside it with a full step
                 (1, SW(sy=8, hy=-4, sp=16, x=.075, dz=.085, oR=(-.06, -.24, .74), ax=(.97, .08, .04), oL=(.38, -.02, .88), fR=30, gR=(-.10, -.085, .03), vR=(-1, -.45, -1), sf=(1, 0, .15))),
                 (2, SW(sy=20, hy=-12, sp=14, x=.15, dz=.09, oR=(.12, -.20, .80), ax=(.99, .06, .04), oL=(.28, .12, .84), gR=(.16, -.085, .045), fR=-8, fL=8, tR=16, vR=(-.7, -1, -.3), sf=(1, .6, .1))),
                 (3, SW(sy=40, hy=-28, sp=20, head=-6, x=.26, dz=.135, oR=(.44, -.08, .84), ax=(1, .02, .02), oL=(.06, .22, .78), gR=(.47, -.085, 0), tR=8, fR=0, fL=15, tL=22, sf=(.4, 1, 0))),
                 (4, SW(sy=42, hy=-30, sp=21, head=-6, x=.27, dz=.14, oR=(.43, -.08, .83), ax=(1, .02, -.03), oL=(.05, .22, .78), gR=(.47, -.085, 0), tR=8, fR=0, fL=17, tL=22, sf=(.4, 1, 0))),
                 (5, SW(sy=18, hy=-10, sp=14, x=.15, dz=.095, oR=(.16, -.20, .82), ax=(.95, .06, .30), oL=(.20, .14, .80), gR=(.26, -.085, .035), tR=16, fR=-6, fL=10, tL=12, sf=(.8, .8, 0))),
                 (6, SW(sy=-6, hy=6, sp=10, x=.05, dz=.075, oR=(.04, -.25, .84), ax=(.80, .06, .60), oL=(.25, .04, .82), gR=(-.06, -.085, .025), tR=36, fR=12)),
                 (7, SW(sy=-20, hy=16, sp=9, x=.005, dz=.065, oR=(-.01, -.27, .87), ax=(.62, .10, .78))))
sw_hurt = keyed((0, SW(sp=-7, sy=-34, sr=-4, hy=30, head=12, x=-.075, dz=.115, oR=(-.14, -.28, .84), ax=(.20, -.25, .95), oL=(.17, -.05, .92), sf=(1, .1, .35), fL=-10, gL=(.15, .078, .0))),      # the blow is caught on the shield; it drives him down and back
                (1, SW(sp=3, sy=-28, hy=24, head=4, x=-.035, dz=.09, oR=(-.08, -.28, .87), ax=(.35, -.05, .92), oL=(.23, -.03, .87), sf=(1, .2, .2))))
SI = stance({**STAND, **SHIELD, 'armR': 1, 'oR': (.15, -.235, .635), 'vR': (-.7, -.5, -.8), 'ax': (.60, -.26, .78)})
sw_idle = loop((0, SI()), (.25, SI(sp=0, dz=-.006, hy=22, aL=(22, 15, -30))), (.5, SI(sp=1, dz=-.004, hy=40, sy=-3, y=-.010, sr=2, oR=(.13, -.24, .650), ax=(.70, -.30, .60))), (.75, SI(sp=5, hy=-12, y=-.026, oR=(.16, -.232, .628), ax=(.56, -.20, .84))))
own('swordsman', 'sword', dict(idle=(4, sw_idle), attack=(NAT, sw_cut), attack2=(NAT, sw_shove), guard=(4, sw_guard), hurt=(2, sw_hurt), die=(ND, fall(SW))))


# ------------------------------------------------------------------ spearman: long hide shield, the spear held over it
SP = stance(dict(foot=1, armR=1, armL=1, gL=(.16, .075, 0), gR=(-.16, -.085, 0), tL=6, tR=46, fR=8, dz=.075, sp=10, sy=-28, hy=24, head=-2,
                 oR=(-.02, -.24, .80), vR=(-.9, -.8, -.4), ax=(.97, .10, .22), oL=(.25, .02, .91), vL=(-.1, .8, -1), sf=(1, .35, .06), su=(-.05, .02, 1)))
sp_guard = loop((0, SP()), (.25, SP(dz=.087, sp=11, sy=-31, hy=27, x=.010, oR=(-.05, -.24, .79), ax=(.98, .10, .24), oL=(.255, .01, .895))),
               (.5, SP(dz=.097, sp=12, sy=-29, hy=25, x=.018, oR=(-.01, -.24, .78), ax=(.98, .08, .16), oL=(.265, .02, .885))), (.75, SP(dz=.085, sp=11, sy=-25, hy=21, x=.006, oR=(.03, -.235, .795), ax=(.98, .08, .17), oL=(.26, .03, .895))))
sp_over = keyed((0, SP(sy=-32, hy=28, sp=5, x=-.02, dz=.06, oR=(-.05, -.27, .98), vR=(-.4, -1, .1), ax=(.98, .08, .10), gL=(.16, .075, .012), fL=-6)),      # overarm: up beside the ear, then down over the rim of the enemy's shield
                (1, SP(sy=-44, hy=38, sp=-4, x=-.055, dz=.045, oR=(-.13, -.24, 1.16), vR=(-.2, -1, .3), ax=(.98, .10, -.06), gL=(.20, .075, .035), fL=-12, oL=(0.27, 0.03, 0.95))),
                (2, SP(sy=-12, hy=8, sp=8, x=.03, dz=.07, oR=(.12, -.21, 1.17), vR=(-.2, -1, .2), ax=(.96, .08, -.20), gL=(.29, .075, 0), fL=-4, fR=14, oL=(0.22, 0.1, 0.91), sf=(1, .6, 0))),
                (3, SP(sy=30, hy=-20, sp=20, head=-6, x=.11, dz=.105, oR=(.42, -.09, 1.00), vR=(-.3, -1, 0), ax=(.93, .05, -.34), gL=(.29, .075, 0), fR=26, oL=(0.12, 0.19, 0.87), sf=(.8, .9, 0))),
                (4, SP(sy=33, hy=-22, sp=22, head=-6, x=.115, dz=.11, oR=(.41, -.08, .97), vR=(-.3, -1, 0), ax=(.92, .05, -.38), gL=(.29, .075, 0), fR=28, oL=(0.11, 0.19, 0.87), sf=(.8, .9, 0))),
                (5, SP(sy=8, hy=-4, sp=13, x=.06, dz=.08, oR=(.17, -.20, 1.02), vR=(-.4, -1, -.1), ax=(.97, .06, -.16), gL=(.29, .075, 0), fR=16, oL=(0.2, 0.1, 0.89), sf=(1, .6, 0))),
                (6, SP(sy=-14, hy=12, sp=10, x=.02, dz=.07, oR=(.02, -.25, .92), vR=(-.7, -1, -.2), ax=(.98, .08, .06), gL=(.21, .075, .018), fL=-6, fR=10, oL=(0.24, 0.05, 0.9))),
                (7, SP(sy=-25, hy=21, dz=.075, oR=(-.01, -.245, .83), ax=(.975, .10, .17))))
sp_low = keyed((0, SP(sy=-36, hy=32, sp=14, x=-.03, dz=.125, oR=(-.10, -.23, .68), vR=(-1, -.5, -.7), ax=(.99, .08, .06), oL=(0.24, 0, 0.85))),      # low, from behind the shield: down into the knees, a long lunge, the point rising under the enemy's guard
               (1, SP(sy=-46, hy=42, sp=16, x=-.06, dz=.165, oR=(-.15, -.22, .62), vR=(-1, -.5, -.6), ax=(.98, .10, .04), oL=(0.25, -0.02, 0.81), gL=(.20, .075, .03), fL=-8, sf=(1, .15, .1))),
               (2, SP(sy=-14, hy=10, sp=22, x=.05, dz=.17, oR=(.06, -.20, .62), vR=(-1, -.6, -.5), ax=(.99, .07, .10), oL=(0.28, 0.02, 0.81), gL=(.32, .075, .008), fL=-6, fR=22, sf=(1, .25, .1))),
               (3, SP(sy=30, hy=-20, sp=29, head=-14, x=.15, dz=.20, oR=(.41, -.12, .66), vR=(-.8, -.8, -.3), ax=(.98, .03, .19), oL=(0.24, 0.15, 0.81), gL=(.38, .075, 0), fR=34, sf=(1, .6, .1))),
               (4, SP(sy=32, hy=-22, sp=30, head=-14, x=.16, dz=.205, oR=(.41, -.11, .67), vR=(-.8, -.8, -.3), ax=(.97, .03, .21), oL=(0.24, 0.15, 0.81), gL=(.38, .075, 0), fR=36, sf=(1, .6, .1))),
               (5, SP(sy=2, hy=2, sp=22, head=-6, x=.08, dz=.155, oR=(.12, -.21, .68), vR=(-1, -.8, -.1), ax=(.98, .06, .12), oL=(0.26, 0.06, 0.84), gL=(.38, .075, 0), fL=-4, fR=22, sf=(1, .4, .05))),
               (6, SP(sy=-20, hy=17, sp=14, x=.025, dz=.11, oR=(-.02, -.24, .74), ax=(.98, .08, .14), oL=(0.26, 0.03, 0.88), gL=(.25, .075, .02), fL=-8, fR=12)),
               (7, SP(sy=-26, hy=22, sp=11, dz=.085, oR=(-.02, -.24, .785), ax=(.975, .10, .19))))
sp_hurt = keyed((0, SP(sp=2, sy=-40, sr=-4, hy=36, head=16, x=-.07, dz=.145, oR=(-.13, -.25, .74), ax=(.93, .02, .40), oL=(0.17, -0.02, 0.95), sf=(1, .15, .25), su=(-.35, .1, 1), fL=-10)),
                (1, SP(sp=7, sy=-34, hy=30, head=5, x=-.03, dz=.11, oR=(-.07, -.25, .78), ax=(.95, .06, .30), oL=(0.22, 0, 0.93), sf=(1, .25, .15))))
PI = stance({**STAND, **SHIELD, 'armR': 1, 'oR': (.13, -.235, .655), 'vR': (-.5, -.5, -1), 'ax': (.06, -.05, 1)})
sp_idle = loop((0, PI()), (.25, PI(sp=0, dz=-.006, hy=-20, oR=(.13, -.237, .665))), (.5, PI(sp=1, dz=-.003, hy=-38, sr=2, y=-.008, sy=-13, ax=(.12, -.09, 1))), (.75, PI(sp=5, hy=22, sr=6, y=-.028, ax=(.08, -.03, 1))))
own('spearman', 'spear', dict(idle=(4, sp_idle), attack=(NAT, sp_over), attack2=(NAT, sp_low), guard=(4, sp_guard), hurt=(2, sp_hurt), die=(ND, fall(SP, (.30, -.36, .90), 50))))


# ------------------------------------------------------------------ longbowman: a bow as long as the man
# Arrian, Indica 16: they rest it on the ground, set the left foot against it and draw the string far back. That is his second shot.
AR = stance(dict(foot=1, armL=1, armR=1, gL=(.14, .05, 0), gR=(-.14, -.05, 0), tL=14, tR=72, py=-30, dz=.03, sp=4, sy=-22, hy=40, head=-2,
                 oL=(.37, .06, .82), vL=(-.1, .5, -1), oR=(.10, -.10, .80), vR=(-1, -.8, .1), ax=(.14, .08, 1), draw=.5, ikR=1, vQ=(-.9, -1, -.7)))
ar_guard = loop((0, AR()), (.25, AR(sp=3, dz=.024, oL=(.375, .06, .83), hy=44)), (.5, AR(sp=4, dz=.032, x=.008, oL=(.38, .055, .845), ax=(.10, .08, 1), hy=48)), (.75, AR(sp=5, dz=.038, x=.006, oL=(.37, .06, .825))))
_off = dict(draw=0, ikR=0)
ar_shot = keyed((0, AR(sp=1, sy=-36, hy=56, oL=(.46, .02, .92), ax=(.02, .09, 1), vQ=(-1, -.9, -.2))),                                    # standing: draw to the cheek, loose, over the shoulder for the next arrow
                (1, AR(sp=-4, sy=-49, hy=70, x=-.015, oL=(.53, -.02, .985), ax=(-.09, .10, 1), draw=1, vQ=(-1, -.8, .25))),
                (2, AR(sp=-6, sy=-51, hy=72, x=-.02, oL=(.53, -.02, 1.00), ax=(-.12, .10, 1), draw=1, vQ=(-1, -.8, .25))),
                (3, AR(**_off, sp=-3, sy=-54, hy=75, x=-.005, oL=(.54, -.02, .975), oR=(-.11, -.18, .98), vR=(-1, -.6, .2), ax=(.10, .10, 1))),
                (4, AR(**_off, sp=2, sy=-34, hy=52, oL=(.44, .04, .84), oR=(-.10, -.16, 1.17), vR=(.3, -1, .5), ax=(.20, .10, 1), aa=(-.05, .42, -.90))),
                (5, AR(**_off, sp=3, sy=-24, hy=38, oL=(.38, .07, .79), oR=(.00, -.19, 1.27), vR=(.4, -1, .2), ax=(.20, .08, 1), aa=(-.20, .35, -.90))),
                (6, AR(**_off, sp=8, sy=-18, hy=30, head=10, oL=(.35, .07, .79), oR=(.17, -.10, .88), vR=(-.4, -1, -.2), ax=(.17, .08, 1), aa=(.95, .22, -.12))),
                (7, AR(sp=6, sy=-20, hy=36, head=4, dz=.033, oL=(.365, .06, .81))))
ar_brace = keyed((0, AR(sp=8, sy=-28, hy=46, dz=.10, oL=(.40, .05, .72), ax=(.02, .06, 1), gL=(.21, .055, .03), fL=-8)),       # low: the foot of the bow on the ground against his left foot, a long draw, a high arrow
                 (1, AR(sp=-2, sy=-42, hy=62, x=-.03, dz=.21, oL=(.42, .015, .585), ax=(-.16, .05, 1), gL=(.31, .06, 0), fR=22, vR=(-1, -.8, .3), draw=1)),
                 (2, AR(sp=-10, sy=-50, hy=72, head=-8, x=-.06, dz=.235, oL=(.42, .015, .585), ax=(-.24, .05, 1), gL=(.31, .06, 0), fR=26, vR=(-1, -.8, .3), draw=1)),
                 (3, AR(**_off, sp=-7, sy=-52, hy=74, head=-10, x=-.04, dz=.225, oL=(.42, .015, .585), ax=(-.10, .05, 1), oR=(-.16, -.20, .62), vR=(-1, -.6, .2), gL=(.31, .06, 0), fR=24)),
                 (4, AR(**_off, sp=-3, sy=-46, hy=68, head=-10, x=-.02, dz=.21, oL=(.42, .015, .59), ax=(-.06, .05, 1), oR=(-.18, -.24, .60), vR=(-1, -.6, .2), gL=(.31, .06, 0), fR=22)),
                 (5, AR(**_off, sp=6, sy=-28, hy=42, x=0, dz=.12, oL=(.39, .05, .70), ax=(.08, .06, 1), oR=(-.06, -.17, 1.10), vR=(.3, -1, .5), gL=(.24, .055, .025), fL=-6, fR=10, aa=(-.12, .40, -.90))),
                 (6, AR(**_off, sp=8, sy=-20, hy=32, head=8, dz=.05, oL=(.36, .07, .78), oR=(.14, -.12, .92), vR=(-.4, -1, -.2), ax=(.14, .08, 1), aa=(.93, .22, .02))),
                 (7, AR(sp=6, sy=-20, hy=36, head=4, dz=.036, oL=(.365, .06, .81))))
ar_hurt = keyed((0, AR(sp=16, sy=-4, sr=-7, hy=14, head=20, x=-.07, dz=.10, oL=(.27, .16, .74), ax=(.35, .20, .92), draw=0, ikR=0, oR=(.14, .02, .90), vR=(-.2, -1, -.6), fL=-10)),      # no shield: he doubles up, the arm before his breast
                (1, AR(sp=9, sy=-14, sr=-3, hy=28, head=8, x=-.03, dz=.06, oL=(.33, .10, .78), ax=(.22, .12, 1), draw=0, ikR=0, oR=(.14, -.06, .86), vR=(-.6, -1, -.4))))
AI = stance({**STAND, 'armL': 1, 'oL': (.10, .225, .575), 'vL': (-.7, .5, -.6), 'aR': (4, 10, -12), 'eR': 22, 'ax': (.03, .05, 1)})
ar_idle = loop((0, AI()), (.25, AI(sp=0, dz=-.006, hy=24, head=-4, aR=(8, 12, -14), eR=30)), (.5, AI(sp=0, dz=-.004, hy=40, sy=-2, head=-8, y=-.012, aR=(26, 20, -44), eR=84, ax=(.05, .08, 1))), (.75, AI(sp=5, hy=-10, y=-.028, aR=(14, 14, -26), eR=52)))
own('archer', 'bow', dict(idle=(4, ar_idle), attack=(NAT, ar_shot), attack2=(NAT, ar_brace), guard=(4, ar_guard), hurt=(2, ar_hurt),
                          die=(ND, fall(lambda **k: AR(**{**_off, 'ax': (.25, .30, .9), **k}), (.42, -.06, .74), -40, (.22, .26, .84)))), attack=.85, attack2=.85)


# ------------------------------------------------------------------ royal guardsman: tall ox-hide shield, broad sword
# Arrian, Indica 16: broad swords, three cubits long, swung with both hands for a heavier blow.
GU = stance(dict(foot=1, armR=1, armL=1, gL=(.15, .08, 0), gR=(-.16, -.09, 0), tL=8, tR=48, fR=5, dz=.045, sp=6, sy=-20, hy=17, head=-2,
                 oR=(.05, -.235, .76), vR=(-.7, -1, -.7), ax=(.16, -.22, 1), oL=(.25, .02, .89), vL=(-.1, .8, -1), sf=(1, .38, .04), su=(-.04, .0, 1), lh=-.075))
gu_guard = loop((0, GU()), (.25, GU(dz=.056, sp=7, sy=-23, hy=20, x=.008, oR=(.045, -.24, .745), ax=(.10, -.26, 1), oL=(.255, .01, .88))),
                (.5, GU(dz=.064, sp=8, sy=-23, hy=20, x=.014, oR=(.05, -.24, .74), ax=(.24, -.20, 1), oL=(.26, .015, .872))), (.75, GU(dz=.054, sp=7, sy=-18, hy=15, x=.006, oR=(.06, -.23, .75), ax=(.28, -.14, 1), oL=(.255, .025, .88))))
_two = dict(ikL=1, vL=(.2, 1, -.2), sf=(.30, 1, .1), su=(0, 0, 1), sr=0)
gu_cleave = keyed((0, GU(sy=-16, hy=13, sp=1, x=-.02, dz=.03, oR=(.10, -.14, .98), vR=(-.3, -1, -.3), ax=(-.10, -.10, 1), oL=(.16, .06, .93), sf=(.55, 1, .05), gL=(.15, .08, .012), fL=-6)),      # both fists on the hilt, over the head, straight down
                  (1, GU(**_two, sy=-12, hy=10, sp=-11, head=10, x=-.055, dz=.02, oR=(.03, -.05, 1.27), vR=(.2, -1, .1), ax=(-.88, .02, .42), gL=(.20, .08, .04), fL=-14)),
                  (2, GU(**_two, sy=-2, hy=2, sp=6, x=.03, dz=.05, oR=(.27, -.04, 1.20), vR=(.1, -1, 0), ax=(.30, .02, .95), gL=(.29, .08, 0), fL=-4, fR=14)),
                  (3, GU(**_two, sy=8, hy=-5, sp=25, head=-12, x=.11, dz=.12, oR=(.37, -.02, .84), vR=(-.1, -1, 0), ax=(.97, .04, -.06), gL=(.29, .08, 0), fR=26)),
                  (4, GU(**_two, sy=10, hy=-6, sp=33, head=-14, x=.12, dz=.15, oR=(.33, .00, .62), vR=(-.2, -1, 0), ax=(.90, .06, -.42), gL=(.29, .08, 0), fR=30)),
                  (5, GU(**_two, sy=4, hy=-2, sp=24, head=-8, x=.09, dz=.12, oR=(.31, -.04, .68), vR=(-.4, -1, -.2), ax=(.96, .02, .14), gL=(.29, .08, 0), fR=22)),
                  (6, GU(sy=-10, hy=9, sp=12, x=.03, dz=.07, oR=(.18, -.18, .76), ax=(.72, -.08, .68), oL=(.22, .08, .87), sf=(.8, .8, .03), gL=(.21, .08, .02), fL=-8, fR=10)),
                  (7, GU(sy=-19, hy=16, sp=7, dz=.05, oR=(.07, -.23, .76), ax=(.32, -.18, 1))))
gu_back = keyed((0, GU(sy=4, hy=-2, sp=9, x=.0, dz=.07, oR=(.20, -.06, .92), vR=(-.2, -1, .1), ax=(.10, .45, .90), oL=(.22, .13, .83), sf=(1, .7, 0))),      # coiled over the shield, then the back edge right round with a step of the right foot
                (1, GU(sy=34, hy=-24, sp=11, x=.015, dz=.09, oR=(.17, .13, 1.00), vR=(.3, -1, .2), ax=(-.55, .75, .42), oL=(.13, .20, .76), sf=(.8, 1, 0), gR=(-.10, -.09, .03), fR=20)),
                (2, GU(sy=20, hy=-13, sp=12, x=.10, dz=.09, oR=(.37, .08, .97), vR=(.2, -1, .2), ax=(.45, .88, .08), oL=(.10, .22, .78), sf=(.7, 1, 0), gR=(.18, -.10, .04), fR=-8, tR=20, fL=6)),
                (3, GU(sy=-8, hy=8, sp=13, x=.21, dz=.11, oR=(.43, -.14, .90), vR=(-.2, -1, 0), ax=(.98, .05, -.02), oL=(.09, .24, .82), sf=(.7, 1, 0), gR=(.42, -.11, 0), fR=0, tR=14, fL=16, tL=20)),
                (4, GU(sy=-38, hy=32, sp=10, x=.21, dz=.11, oR=(.24, -.40, .88), vR=(-.4, -1, 0), ax=(.30, -.93, .05), oL=(.16, .18, .84), sf=(.9, .8, 0), gR=(.42, -.11, 0), fR=0, tR=14, fL=16, tL=20)),
                (5, GU(sy=-42, hy=36, sp=8, x=.15, dz=.09, oR=(.10, -.40, .86), vR=(-.5, -1, -.2), ax=(-.10, -.88, .45), oL=(.21, .10, .86), sf=(1, .6, 0), gR=(.24, -.10, .035), fR=-6, tR=20, fL=8, tL=14)),
                (6, GU(sy=-30, hy=26, sp=7, x=.05, dz=.065, oR=(.05, -.31, .80), ax=(.05, -.50, .88), oL=(.24, .04, .88), gR=(-.06, -.09, .025), fR=10, tR=40)),
                (7, GU(sy=-22, hy=19, sp=6, dz=.05, oR=(.05, -.25, .765), ax=(.12, -.28, 1))))
gu_hurt = keyed((0, GU(sp=3, sy=-32, sr=-5, hy=29, head=16, x=-.07, dz=.13, oR=(-.05, -.28, .70), ax=(-.10, -.35, .95), oL=(.18, -.01, .90), sf=(1, .2, .22), su=(-.3, .05, 1), fL=-10)),
                (1, GU(sp=5, sy=-26, sr=-2, hy=23, head=6, x=-.03, dz=.085, oR=(.0, -.26, .74), ax=(.02, -.28, 1), oL=(.22, .01, .89), sf=(1, .3, .12), su=(-.15, .02, 1))))
GI = stance({**STAND, **SHIELD, 'armR': 1, 'oR': (.10, -.225, .66), 'vR': (-.8, -.5, -.7), 'ax': (.04, .04, 1), 'sf': (.55, 1, 0), 'su': (0, 0, 1)})      # on duty: the blade upright against the shoulder
gu_idle = loop((0, GI()), (.25, GI(sp=0, dz=-.006, hy=16, oR=(.10, -.226, .668))), (.5, GI(sp=1, dz=-.003, hy=32, y=-.018, oR=(.10, -.226, .665), ax=(.09, .03, 1))), (.75, GI(sp=4, hy=-22, y=-.028, sr=6)))
own('guardsman', 'sword', dict(idle=(4, gu_idle), attack=(NAT, gu_cleave), attack2=(NAT, gu_back), guard=(4, gu_guard), hurt=(2, gu_hurt), die=(ND, fall(GU))))


# ------------------------------------------------------------------ Chola guard: barefoot and quick, tall spear with a broad leaf blade that cuts as well as it stabs
CH = stance(dict(foot=1, armR=1, armL=1, gL=(.19, .085, 0), gR=(-.18, -.10, 0), tL=8, tR=50, fR=10, dz=.10, sp=13, sy=-34, hy=29, head=-4,
                 oR=(-.06, -.25, .72), vR=(-1, -.7, -.5), ax=(.97, .20, .02), oL=(.22, .06, .87), vL=(-.1, 1, -.8), sf=(1, .45, .05)))
ch_guard = loop((0, CH()), (.25, CH(dz=.115, sp=14, sy=-37, hy=32, x=.012, oR=(-.07, -.25, .70), ax=(.97, .20, .07), oL=(.225, .055, .855))),
                (.5, CH(dz=.125, sp=15, sy=-35, hy=30, x=.024, oR=(-.04, -.25, .69), ax=(.97, .17, .03), oL=(.23, .06, .845))), (.75, CH(dz=.11, sp=14, sy=-31, hy=26, x=.012, oR=(-.03, -.245, .71), ax=(.98, .17, -.02), oL=(.225, .07, .86))))
ch_leap = keyed((0, CH(sy=-42, hy=37, sp=12, x=-.04, dz=.14, oR=(-.14, -.25, .72), ax=(.98, .16, .02))),      # gathers himself, springs forward on the right foot, the whole weight behind the point
                (1, CH(sy=-50, hy=45, sp=8, x=-.06, dz=.15, oR=(-.18, -.24, .76), ax=(.98, .16, -.02), gR=(-.18, -.10, .015), fR=26, gL=(.19, .085, 0))),
                (2, CH(sy=-6, hy=4, sp=18, x=.12, dz=.07, oR=(.10, -.22, .82), vR=(-.8, -1, -.2), ax=(.99, .10, -.02), oL=(.18, .15, .84), sf=(.9, .8, 0), gR=(.20, -.10, .07), fR=-10, tR=22, fL=18)),
                (3, CH(sy=38, hy=-26, sp=26, head=-12, x=.28, dz=.15, oR=(.43, -.10, .86), vR=(-.4, -1, -.1), ax=(.99, .06, -.03), oL=(-.04, .26, .78), sf=(.2, 1, 0), gR=(.50, -.09, 0), fR=0, tR=8, fL=24, tL=24)),
                (4, CH(sy=40, hy=-28, sp=27, head=-12, x=.29, dz=.16, oR=(.42, -.10, .85), vR=(-.4, -1, -.1), ax=(.99, .06, -.05), oL=(-.05, .26, .78), sf=(.2, 1, 0), gR=(.50, -.09, 0), fR=0, tR=8, fL=26, tL=24)),
                (5, CH(sy=6, hy=-2, sp=18, head=-6, x=.18, dz=.11, oR=(.12, -.21, .80), vR=(-.8, -1, -.3), ax=(.98, .14, .03), oL=(.14, .17, .82), sf=(.8, .9, 0), gR=(.28, -.10, .04), fR=-8, tR=20, fL=12, tL=14)),
                (6, CH(sy=-22, hy=19, sp=14, x=.05, dz=.09, oR=(-.01, -.24, .75), ax=(.97, .18, .03), oL=(.20, .09, .85), gR=(-.07, -.10, .03), fR=12, tR=42)),
                (7, CH(sy=-32, hy=27, dz=.10, oR=(-.05, -.25, .725))))
ch_sweep = keyed((0, CH(sy=-44, hy=38, sp=9, x=-.02, dz=.09, oR=(-.04, -.33, .84), vR=(-.6, -1, -.3), ax=(.70, -.62, .28))),      # the spear swung in a wide half circle, the broad blade cutting across
                 (1, CH(sy=-58, hy=50, sp=4, x=-.05, dz=.08, oR=(-.10, -.36, .98), vR=(-.6, -1, .1), ax=(.02, -.92, .38), oL=(.27, .02, .88), gL=(.21, .085, .03), fL=-10)),
                 (2, CH(sy=-22, hy=16, sp=11, x=.03, dz=.09, oR=(.20, -.34, .98), vR=(-.3, -1, .2), ax=(.72, -.66, .12), oL=(.21, .13, .84), sf=(.9, .8, 0), gL=(.29, .085, 0), fR=16)),
                 (3, CH(sy=22, hy=-14, sp=17, head=-6, x=.10, dz=.12, oR=(.40, -.08, .93), vR=(-.2, -1, .1), ax=(.99, .10, -.06), oL=(.08, .22, .78), sf=(.5, 1, 0), gL=(.29, .085, 0), fR=26)),
                 (4, CH(sy=46, hy=-32, sp=21, head=-6, x=.11, dz=.13, oR=(.33, .14, .86), vR=(0, -1, .1), ax=(.60, .78, -.16), oL=(-.02, .26, .74), sf=(.1, 1, 0), gL=(.29, .085, 0), fR=32)),
                 (5, CH(sy=40, hy=-28, sp=19, head=-5, x=.09, dz=.12, oR=(.28, .10, .84), vR=(-.1, -1, .0), ax=(.70, .70, -.10), oL=(.02, .25, .75), sf=(.2, 1, 0), gL=(.29, .085, 0), fR=28)),
                 (6, CH(sy=0, hy=2, sp=15, x=.04, dz=.10, oR=(.12, -.16, .78), vR=(-.6, -1, -.3), ax=(.90, .42, .0), oL=(.16, .15, .82), sf=(.9, .8, 0), gL=(.23, .085, .02), fL=-6, fR=16)),
                 (7, CH(sy=-28, hy=24, dz=.10, oR=(-.03, -.245, .73), ax=(.97, .24, .02))))
ch_hurt = keyed((0, CH(sp=1, sy=-46, sr=-6, hy=42, head=18, x=-.09, dz=.17, oR=(-.15, -.27, .70), ax=(.92, .12, -.20), oL=(.15, -.03, .93), sf=(1, .1, .35), fL=-10)),
                (1, CH(sp=8, sy=-40, sr=-2, hy=35, head=6, x=-.04, dz=.135, oR=(-.10, -.26, .71), ax=(.95, .16, -.10), oL=(.19, .02, .90), sf=(1, .3, .2))))
CI = stance({**STAND, **SHIELD, 'armR': 1, 'oR': (.13, -.235, .70), 'vR': (-.5, -.5, -1), 'ax': (.06, -.05, 1)})
ch_idle = loop((0, CI()), (.25, CI(sp=0, dz=-.006, hy=26, oR=(.13, -.237, .708))), (.5, CI(sp=1, dz=-.002, hy=42, sr=1, y=-.006, ax=(.10, -.09, 1))), (.75, CI(sp=5, hy=-24, sr=7, y=-.030, py=9, ax=(.08, -.02, 1))))
own('cholaguard', 'spear', dict(idle=(4, ch_idle), attack=(NAT, ch_leap), attack2=(NAT, ch_sweep), guard=(4, ch_guard), hurt=(2, ch_hurt), die=(ND, fall(CH, (.30, -.38, .84), 40))))


# ------------------------------------------------------------------ man of the phalanx: the sarissa in both hands, the small shield on the forearm
PH = stance(dict(foot=1, armR=1, ikL=1, lh=.34, gL=(.17, .08, 0), gR=(-.17, -.09, 0), tL=8, tR=52, fR=6, dz=.06, sp=9, sy=-38, hy=33, head=-2,
                 oR=(-.12, -.20, .72), vR=(-1, -.6, -.4), ax=(.98, .16, .07), vL=(.2, .8, -1), sf=(.40, 1, .12), su=(0, 0, 1)))
ph_guard = loop((0, PH()), (.25, PH(dz=.068, sp=10, x=.006, oR=(-.125, -.20, .712), ax=(.98, .165, .085))), (.5, PH(dz=.076, sp=10, sy=-40, hy=35, x=.012, oR=(-.12, -.20, .705), ax=(.98, .16, .06))), (.75, PH(dz=.068, sp=9, x=.006, oR=(-.11, -.20, .712), ax=(.98, .15, .05))))
ph_push = keyed((0, PH(sy=-43, hy=38, sp=7, x=-.035, dz=.075, oR=(-.17, -.20, .72), ax=(.98, .16, .06))),      # level at the hip, driven by the step of the whole body as the ranks push
                (1, PH(sy=-50, hy=45, sp=4, x=-.075, dz=.085, oR=(-.23, -.19, .73), ax=(.98, .17, .05), gL=(.21, .08, .035), fL=-12)),
                (2, PH(sy=-34, hy=28, sp=13, x=.05, dz=.09, oR=(-.08, -.20, .74), ax=(.985, .14, .04), gL=(.33, .08, .004), fL=-5, fR=18)),
                (3, PH(sy=-16, hy=10, sp=24, head=-10, x=.16, dz=.14, oR=(.13, -.18, .76), vR=(-1, -.8, -.4), ax=(.99, .09, .03), gL=(.36, .08, 0), fR=30)),
                (4, PH(sy=-15, hy=9, sp=25, head=-10, x=.17, dz=.145, oR=(.13, -.18, .755), vR=(-1, -.8, -.4), ax=(.99, .09, .02), gL=(.36, .08, 0), fR=32)),
                (5, PH(sy=-26, hy=20, sp=18, head=-6, x=.10, dz=.115, oR=(.0, -.19, .74), ax=(.985, .12, .05), gL=(.36, .08, 0), fR=20)),
                (6, PH(sy=-34, hy=29, sp=12, x=.035, dz=.08, oR=(-.08, -.20, .73), ax=(.98, .15, .07), gL=(.25, .08, .02), fL=-6, fR=10)),
                (7, PH(sy=-37, hy=32, sp=9, dz=.063, oR=(-.115, -.20, .722))))
ph_down = keyed((0, PH(sy=-40, hy=35, sp=5, x=-.02, dz=.05, oR=(-.12, -.20, .88), vR=(-.6, -1, -.1), ax=(.985, .16, .0), vL=(.3, 1, -.5))),      # lifted over the shields of the front rank and stabbed down
                (1, PH(sy=-46, hy=41, sp=-3, x=-.05, dz=.035, oR=(-.14, -.18, 1.09), vR=(-.3, -1, .3), ax=(.985, .15, -.06), vL=(.4, 1, 0), gL=(.21, .08, .03), fL=-10)),
                (2, PH(sy=-34, hy=28, sp=5, x=.03, dz=.05, oR=(-.02, -.18, 1.13), vR=(-.3, -1, .3), ax=(.98, .13, -.11), vL=(.4, 1, 0), gL=(.29, .08, 0), fL=-4, fR=14)),
                (3, PH(sy=-16, hy=10, sp=18, head=-8, x=.12, dz=.095, oR=(.14, -.17, 1.06), vR=(-.4, -1, .3), ax=(.97, .09, -.20), vL=(.4, 1, -.2), gL=(.29, .08, 0), fR=26)),
                (4, PH(sy=-14, hy=8, sp=20, head=-8, x=.125, dz=.10, oR=(.14, -.17, 1.03), vR=(-.4, -1, .3), ax=(.97, .09, -.22), vL=(.4, 1, -.2), gL=(.29, .08, 0), fR=28)),
                (5, PH(sy=-26, hy=20, sp=13, x=.07, dz=.08, oR=(.0, -.19, .95), vR=(-.6, -1, .1), ax=(.98, .13, -.08), vL=(.3, 1, -.5), gL=(.29, .08, 0), fR=16)),
                (6, PH(sy=-33, hy=28, sp=10, x=.02, dz=.065, oR=(-.08, -.20, .83), vR=(-.9, -.8, -.2), ax=(.98, .15, .01), gL=(.22, .08, .02), fL=-6, fR=10)),
                (7, PH(sy=-37, hy=32, sp=9, dz=.06, oR=(-.115, -.20, .75), ax=(.98, .16, .05))))
ph_hurt = keyed((0, PH(sp=0, sy=-46, sr=-6, hy=42, head=18, x=-.08, dz=.13, oR=(-.17, -.20, .78), ax=(.95, .16, .20), sf=(.8, .8, .3), vL=(.1, 1, -.2), fL=-10)),
                (1, PH(sp=5, sy=-41, sr=-3, hy=37, head=6, x=-.035, dz=.09, oR=(-.14, -.20, .74), ax=(.97, .16, .12), sf=(.6, 1, .2), vL=(.2, 1, -.6))))
HI = stance({**STAND, 'armR': 1, 'aL': (24, 12, -30), 'eL': 78, 'oR': (.14, -.22, .74), 'vR': (-.4, -.6, -1), 'ax': (.045, -.03, 1)})
ph_idle = loop((0, HI()), (.25, HI(sp=0, dz=-.006, hy=-18, oR=(.14, -.221, .748), aL=(25, 13, -30))), (.5, HI(sp=1, dz=-.003, hy=-34, y=-.010, ax=(.065, -.045, 1))), (.75, HI(sp=5, hy=20, sr=7, y=-.030, ax=(.055, -.01, 1))))
own('phalangite', 'spear', dict(idle=(4, ph_idle), attack=(NAT, ph_push), attack2=(NAT, ph_down), guard=(4, ph_guard), hurt=(2, ph_hurt),
                                die=(ND, fall(lambda **k: PH(**{'armL': 1, 'ikL': 0, 'vL': (-.1, 1, -.8), **k}), (.30, -.36, .90), 25))))
