"""Soldiers with the weapons of their own land (docs/weapons.md), all on foot.

    python3 tools/blender/soldiers.py <outdir> <unit>:<dir>                 one direction, every frame
    python3 tools/blender/soldiers.py <outdir> <unit>:<dir>:<frame,frame>   chosen frames only; "test" picks a few
    python3 tools/blender/soldiers.py <outdir> sheet:<unit>                 all eight directions into the game's sheet
    python3 tools/blender/soldiers.py <outdir> look:<unit,unit>             what is rendered so far, enlarged and at true size (look.png)
    python3 tools/blender/soldiers.py <outdir> check:<unit>                 builds him and puts him into every pose; draws nothing
    units: longbowman, pattabaz, khandait, rocketman, trumpeter

longbowman, of King Porus, 326 BCE. Known (Arrian, Indica 16): a bow as long as the man, set on the ground and pressed with the left foot, the string drawn far back; an arrow of about
three cubits; a cotton tunic to the middle of the shin, a cloth round shoulders and head, beards dyed in several colours, shoes of white leather with thick soles, a broad sword. Ours: which colour the beard has.
pattabaz, of the Marathas, 17th century. Known (Wikipedia, Pata): a straight two-edged blade fixed to a gauntlet that covers hand and forearm, swung rather than thrust, also one on each arm,
"much like a windmill". Ours: his clothes, after Grant Duff's words on the foot soldiers (short drawers, turban, band round the loins).
khandait, a Rajput. Known: the broad straight khanda, the round hide shield, the katar with its H-shaped grip and the blade in line with the fist. Ours: the katar in the hand behind the shield; coat and colours.
rocketman, of Mysore, about 1780 to 1799. Known (Wikipedia, Mysorean rockets): a tube of hammered iron, 20 cm long, bound to a bamboo, some with a blade. Tiger stripes on
the clothes of Tipu Sultan's soldiers and rocket men are described in works on his emblem (docs/weapons.md); their colours here, turban and sash are ours.
Ours: that he sets the rocket on the ground to fire it, and the bundle on his back. The tube is shown a little too large, so that it is seen at the size of the game.
trumpeter, a Mavala with the tutari. Known: the tutari (sringa) is a horn of brass bent like a C, blown in war and at feasts (https://en.wikipedia.org/wiki/Sringa); at Panhala in 1673 trumpets were blown on all
sides (docs/campaigns.md). Ours: his clothes, after Grant Duff's words on the foot soldiers, and how large the horn is. He has no other weapon: his attack is the call.
The player's colour is on sash and shawl or turban.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); LOOK, SHEET, CHECK = (JOB[0] == q for q in ('look', 'sheet', 'check')); WHO_ = JOB[1].split(',')[0] if LOOK or SHEET or CHECK else JOB[0]
sys.argv[2] = 'mavala:0'      # maratha.py then readies the picture for a man on foot
import maratha as ma
import pixel_art as X, people as pe, gunpowder as gu, moves_foot as mf
from core import *
from people import edged, on, beads, dyed, ringpts, C, CRM, GLD, MAD, P, NW, ND, STAND

GEAR = pe.GEAR; COTTON, NIGHT, PEACOCK, TIGER = '#f1ead8', '#27345c', '#1c5f68', '#5b3a78'
GEAR['longbowman'] = dict(skin='#8a5230', torso='tunic', coat=edged(COTTON, (.010, '#3a5a8c')), skirt=COTTON, sleeve=edged(COTTON, (.010, '#3a5a8c')), dhoti=COTTON, nopleat=True, hem=.275, beard='full', tache='droop', hat='pagri', plain=True, cloth='#f4efe2', trim=TEAM,
                          shins='boot', boot=('#efe9da', '#b9a988', COTTON), shawl=True, quiver=True, baldric=True)
GEAR['pattabaz'] = dict(skin='#94582f', torso='tunic', coat=edged(NIGHT, (.012, GLD)), skirt=edged(NIGHT, (.012, GLD)), sleeve=NIGHT, dhoti=edged('#f3ead2', (.014, MAD)), nopleat=True, hem=.175, beard=None, tache='up', hat='pagri', cloth='#e88a1c', trim=GLD, shins=None, barefoot=False, torque=True)
GEAR['khandait'] = dict(skin='#a86538', torso='quilt', coat=(PEACOCK, '#e0a02c', CRM), edge=GLD, sleeve=PEACOCK, long=PEACOCK, dhoti=PEACOCK, nopleat=True, hem=.268, beard='full', tache='up', hat='pagri', cloth='#f0b429', trim='#a3201f', shins='boot', boot=('#7a2a18', GLD, '#f6ead0'), baldric=True)


def babri(u, d):
    """The tiger stripes of Tipu Sultan: short pale flames in rows on violet."""
    k = int(d / .034); x = (u * 11 + .5 * (k % 2)) % 1 - .5; y = (d / .034) % 1; return C('#efe6cf') if abs(x + .16 * math.sin(3 * y)) < .17 * math.sin(math.pi * min(1, y * 1.25)) else C(TIGER)


GEAR['rocketman'] = dict(skin='#7d4a2a', torso='tunic', coat=babri, skirt=babri, sleeve=TIGER, dhoti=edged('#efe4c8', (.012, '#2f4f8a')), nopleat=True, hem=.250, beard=None, tache='up', hat='pagri', plain=True, cloth='#b3241c', trim='#e8c46a', shins=None, barefoot=False, baldric=True, girdle=False)
GEAR['trumpeter'] = dict(skin='#8f5630', torso='tunic', coat=edged('#b5672a', (.012, GLD)), skirt=edged('#b5672a', (.012, GLD)), sleeve=edged('#b5672a', (.012, GLD)), dhoti=edged('#f3ead2', (.012, MAD)), nopleat=True, hem=.175, beard=None, tache='droop', hat='pagri', plain=True, cloth=TEAM, trim=CRM, shins=None, barefoot=False)
SIZES = {'trumpeter': .74, 'longbowman': .74, 'pattabaz': .74, 'khandait': .75, 'rocketman': .74}
KIN = dict(trumpeter='swordsman', longbowman='archer', pattabaz='swordsman', khandait='swordsman', rocketman='spearman')      # what they are for people.py; the movements are below
for k, v in KIN.items():
    pe.KIN[k] = pe.KIN.get(v, v); pe.SETS[k] = list(pe.SETS[v])
    for table in (pe.TIMES, pe.TWIN):
        if v in table: table[k] = table[v]
pe.OWN = (*pe.OWN, *KIN); ma.SIZES.update(SIZES); ma.JOB = JOB; X.SIZE = SIZES[WHO_]; pe.WHAT = WHO_
old = {k: {n: (c, q) for n, c, _, q in pe.SETS[k]} for k in KIN}      # before the new movements: idle is already spread over its eight places there
ease = lambda k: (lambda i, n: old[k]['idle'][1](mf.PLAY.index(i), 8))      # the four pictures of the old idle


def walked(**arms):
    """The common walk with other arms. arms: a function (swing -1..1) -> what differs."""
    f = arms['f']; out = []
    for i, p in enumerate(pe.walk(NW)): s = math.cos(2 * math.pi * i / NW); p.update(f(s)); out.append(p)
    return lambda i, n: out[i % NW]


# ------------------------------------------------------------------ longbowman: every shot with the foot of the bow on the ground against his left foot
LB = .78      # half his bow
LO = dict(draw=0, ikR=0)
L = mf.stance(dict(foot=1, armL=1, armR=1, gL=(.30, .045, .010), gR=(-.15, -.05, 0), tL=8, tR=74, fL=-14, fR=6, py=-30, dz=.075, sp=5, sy=-24, hy=42, head=-3, oL=(.40, .045, .80), vL=(-.1, .5, -1), oR=(.08, -.10, .80), vR=(-1, -.8, .1), ax=(-.04, .05, 1), draw=.5, ikR=1, vQ=(-.9, -1, -.5)))
lb_guard = mf.loop((0, L()), (.25, L(dz=.070, hy=46)), (.5, L(dz=.080, x=.006, hy=50, sp=4)), (.75, L(dz=.082, hy=44)))
def lb_shot(tilt, deep):
    up = lambda k: (-tilt * k, .05, 1)
    return mf.keyed((0, L(sp=4, sy=-32, hy=52, dz=.10, ax=up(.4), gL=(.33, .045, .012), fL=-18)),
                    (1, L(sp=-4, sy=-46, hy=66, x=-.03, dz=deep, ax=up(.8), gL=(.36, .045, .014), fL=-22, fR=20, draw=1, vQ=(-1, -.8, .1))),
                    (2, L(sp=-10, sy=-52, hy=74, head=-8, x=-.06, dz=deep + .02, ax=up(1), gL=(.36, .045, .014), fL=-24, fR=24, draw=1, vQ=(-1, -.8, .2))),
                    (3, L(**LO, sp=-7, sy=-54, hy=75, head=-9, x=-.045, dz=deep + .01, ax=up(.6), gL=(.36, .045, .014), fL=-20, fR=22, oR=(-.16, -.24, .92), vR=(-1, -.6, .2))),
                    (4, L(**LO, sp=-3, sy=-46, hy=68, head=-9, x=-.02, dz=deep - .02, ax=up(.4), gL=(.35, .045, .012), fL=-16, fR=18, oR=(-.18, -.26, .84), vR=(-1, -.6, .2))),
                    (5, L(**LO, sp=5, sy=-28, hy=42, dz=.09, gL=(.32, .045, .010), oR=(-.04, -.18, 1.22), vR=(.3, -1, .5), aa=(-.15, .38, -.90))),
                    (6, L(**LO, sp=8, sy=-20, hy=34, head=8, dz=.075, oR=(.15, -.10, .90), vR=(-.4, -1, -.2), aa=(.95, .22, .02))),
                    (7, L(sp=6, head=2)))
LI = mf.stance({**STAND, 'armL': 1, 'oL': (.17, .235, .80), 'vL': (-.5, .8, -.8), 'aR': (4, 10, -12), 'eR': 22, 'ax': (.0, .03, 1)})
lb_idle = mf.loop((0, LI()), (.25, LI(sp=0, dz=-.004, hy=24, head=-4, aR=(8, 12, -14), eR=30)), (.5, LI(sp=0, hy=40, sy=-2, head=-8, y=-.012, aR=(26, 20, -44), eR=84)), (.75, LI(sp=5, hy=-10, y=-.028, aR=(14, 14, -26), eR=52)))
lb_hurt = mf.keyed((0, L(**LO, sp=15, sy=-6, sr=-7, hy=16, head=18, x=-.07, dz=.11, oL=(.33, .10, .80), ax=(.10, .14, 1), oR=(.14, .02, .90), vR=(-.2, -1, -.6))), (1, L(**LO, sp=9, sy=-16, sr=-3, hy=30, head=8, x=-.03, dz=.085, ax=(.03, .10, 1), oR=(.14, -.06, .86), vR=(-.6, -1, -.4))))
mf.own('longbowman', 'bow', dict(idle=(4, lb_idle), walk=(NW, walked(f=lambda s: dict(armL=1, oL=(.13 - .04 * s, .225, .72), vL=(-.8, .6, -.8), ax=(.80, .06, .60)))), attack=(8, lb_shot(.16, .19)), attack2=(8, lb_shot(.24, .23)), guard=(4, lb_guard), hurt=(2, lb_hurt),
                                 die=(ND, mf.fall(lambda **k: L(**{**LO, 'ax': (.15, .25, .95), 'gL': (.14, .05, 0), **k}), (.42, -.06, .74), -40, (.22, .26, .84)))), attack=1.2, attack2=1.2)

# ------------------------------------------------------------------ dandpatta: a blade on each arm, both always moving; the blade goes on in the line of the forearm
D = mf.stance(dict(foot=1, armR=1, armL=1, gL=(.15, .085, 0), gR=(-.14, -.095, 0), tL=10, tR=46, fR=6, dz=.065, sp=8, sy=-12, hy=10, head=-2, oR=(.24, -.33, .88), vR=(-1, -.35, .1), oL=(.33, .17, 1.00), vL=(-.7, .9, -.5)))
da_guard = mf.loop((0, D()), (.25, D(dz=.078, sy=-16, hy=14, oR=(.21, -.35, .93), oL=(.35, .15, .95))), (.5, D(dz=.085, sy=-10, hy=9, x=.012, oR=(.26, -.32, 1.00), oL=(.31, .20, .89))), (.75, D(dz=.076, sy=-7, hy=6, oR=(.27, -.31, .94), oL=(.31, .19, .94))))
da_wheel = mf.keyed((0, D(sy=-40, hy=30, sp=2, x=-.02, oR=(-.16, -.50, 1.12), vR=(-.6, .2, -1), oL=(.30, -.02, .92), vL=(0, 1, -.6), fL=-6)),      # the wheel: the right blade sweeps level from behind to the front, the left follows it round
                    (1, D(sy=-58, hy=44, sp=-2, x=-.04, oR=(-.34, -.42, 1.24), vR=(-.3, .3, -1), oL=(.26, -.12, .84), vL=(.2, 1, -.6), gL=(.18, .085, .02), fL=-10)),
                    (2, D(sy=-18, hy=10, sp=8, x=.03, dz=.08, oR=(.18, -.58, 1.12), vR=(-.6, .2, -1), oL=(.14, .20, .82), vL=(-.3, 1, -.4), gL=(.26, .085, 0), fR=14)),
                    (3, D(sy=30, hy=-20, sp=14, x=.08, dz=.10, oR=(.52, -.12, 1.02), vR=(-.6, -1, -.4), oL=(-.14, .48, .98), vL=(.3, .4, -1), gL=(.26, .085, 0), fR=24)),
                    (4, D(sy=58, hy=-40, sp=14, x=.08, dz=.105, oR=(.36, .30, .94), vR=(.2, -1, -.3), oL=(-.38, .30, 1.10), vL=(.4, .3, -1), gL=(.26, .085, 0), fR=30)),
                    (5, D(sy=22, hy=-12, sp=12, x=.06, dz=.09, oR=(.20, .16, .80), vR=(0, -1, -.4), oL=(.10, .60, 1.14), vL=(-.4, -.1, -1), gL=(.24, .085, .0), fR=18)),
                    (6, D(sy=-14, hy=12, sp=10, x=.03, dz=.075, oR=(.14, -.24, .78), vR=(-1, -.6, -.1), oL=(.48, .16, 1.06), vL=(-.5, 1, -.4), gL=(.19, .085, .014), fL=-6)),
                    (7, D(sy=-14, hy=12)))
da_cross = mf.keyed((0, D(sy=-8, hy=6, sp=0, x=-.02, oR=(.06, -.36, 1.30), vR=(-.6, -.6, -.6), oL=(.10, .34, 1.30), vL=(-.6, .6, -.6), fL=-6)),      # both blades go up and come down crossing each other
                    (1, D(sy=0, hy=0, sp=-7, x=-.05, dz=.05, oR=(-.06, -.32, 1.50), vR=(.2, -1, -.2), oL=(-.04, .32, 1.52), vL=(.2, 1, -.2), gL=(.20, .085, .04), fL=-14)),
                    (2, D(sy=6, hy=-4, sp=8, x=.04, dz=.08, oR=(.32, -.28, 1.36), vR=(-.4, -1, -.2), oL=(.30, .28, 1.38), vL=(-.4, 1, -.2), gL=(.29, .085, 0), fR=16)),
                    (3, D(sy=10, hy=-6, sp=20, head=-8, x=.11, dz=.115, oR=(.48, .02, .98), vR=(-.5, -1, .1), oL=(.48, -.02, 1.03), vL=(-.5, 1, .1), gL=(.29, .085, 0), fR=28)),
                    (4, D(sy=10, hy=-6, sp=25, head=-10, x=.12, dz=.13, oR=(.32, .24, .74), vR=(-.4, -1, .3), oL=(.34, -.22, .77), vL=(-.4, 1, .3), gL=(.29, .085, 0), fR=30)),
                    (5, D(sy=0, hy=0, sp=18, head=-6, x=.08, dz=.10, oR=(.24, -.02, .76), vR=(-.6, -1, 0), oL=(.26, .06, .80), vL=(-.6, 1, 0), gL=(.27, .085, 0), fR=20)),
                    (6, D(sy=-6, hy=6, sp=11, x=.03, dz=.08, oR=(.24, -.25, .80), oL=(.32, .15, .90), gL=(.19, .085, .014), fL=-6)), (7, D(sy=-11, hy=9)))
da_hurt = mf.keyed((0, D(sp=-8, sy=-24, sr=-4, hy=22, head=12, x=-.075, dz=.11, oR=(.18, -.12, 1.16), vR=(-.3, -1, -.4), oL=(.22, .10, 1.10), vL=(-.3, 1, -.4), fL=-10)), (1, D(sp=3, sy=-18, hy=16, head=4, x=-.035, dz=.085, oR=(.21, -.24, 1.02), oL=(.28, .14, 1.05))))
DI = mf.stance({**STAND, 'armR': 1, 'armL': 1, 'oR': (.17, -.25, .58), 'vR': (-1, -.3, -.1), 'oL': (.19, .26, .58), 'vL': (-1, .3, -.1)})
da_idle = mf.loop((0, DI()), (.25, DI(sp=0, dz=-.004, hy=24, oR=(.19, -.25, .60))), (.5, DI(sp=1, hy=38, sy=-3, y=-.010, oR=(.24, -.21, .72), oL=(.20, .26, .60))), (.75, DI(sp=5, hy=-14, y=-.026, oL=(.23, .23, .66))))
def limp(f):
    """As he falls the arms with the blades are thrown out to the sides, so that the steel does not go through him."""
    def q(i, n):
        p = dict(f(i, n)); p['loose'] = 0; p['lw'] = (0, 0, 0, 0)
        if i >= 5: p.update(aR=(2, 86, 0), eR=6, aL=(-2, 80, 0), eL=8)
        return p
    return q
mf.own('pattabaz', 'pata', dict(idle=(4, da_idle), walk=(NW, walked(f=lambda s: dict(armR=1, armL=1, oR=(.20 + .06 * s, -.27, .62 + .03 * s), vR=(-1, -.35, -.1), oL=(.20 - .06 * s, .27, .62 - .03 * s), vL=(-1, .35, -.1)))), attack=(8, da_wheel), attack2=(8, da_cross), guard=(4, da_guard), hurt=(2, da_hurt),
                               die=(ND, limp(mf.fall(D)))))

# ------------------------------------------------------------------ khandait: the great cut, and the stab with the katar from behind the shield
K = mf.SW
kh_cut = mf.keyed((0, K(sy=-36, hy=30, sp=2, x=-.03, oR=(-.08, -.26, 1.10), ax=(-.10, -.10, 1), fL=-6)),
                  (1, K(sy=-48, hy=40, sp=-7, x=-.06, dz=.045, oR=(-.06, -.18, 1.32), vR=(.1, -1, .2), ax=(-.92, -.10, .30), gL=(.20, .078, .045), fL=-14, oL=(.30, .02, .90))),
                  (2, K(sy=-12, hy=8, sp=6, x=.03, dz=.07, oR=(.20, -.17, 1.36), vR=(-.1, -1, .1), ax=(.30, -.10, .95), gL=(.29, .078, 0), fR=14, oL=(.20, .12, .84), sf=(1, .7, 0))),
                  (3, K(sy=26, hy=-16, sp=22, head=-8, x=.11, dz=.115, oR=(.46, -.05, 1.00), ax=(.97, .08, -.10), gL=(.29, .078, 0), fR=28, oL=(.08, .22, .80), sf=(.6, 1, 0))),
                  (4, K(sy=38, hy=-26, sp=30, head=-12, x=.13, dz=.14, oR=(.38, .08, .66), ax=(.75, .25, -.60), gL=(.29, .078, 0), fR=32, oL=(.02, .26, .78), sf=(.4, 1, 0), vR=(-.2, -1, .2))),
                  (5, K(sy=30, hy=-20, sp=24, head=-8, x=.10, dz=.12, oR=(.32, .06, .68), ax=(.70, .55, -.30), gL=(.29, .078, 0), fR=26, oL=(.06, .22, .80), sf=(.6, 1, 0))),
                  (6, K(sy=4, hy=0, sp=13, x=.03, dz=.08, oR=(.18, -.14, .78), ax=(.80, .30, .50), gL=(.20, .078, .018), fL=-6, fR=14, oL=(.20, .10, .81), sf=(1, .6, .05))), (7, K(sy=-18, hy=14)))
kh_stab = mf.keyed((0, K(sy=8, hy=-4, sp=10, x=-.02, dz=.08, oL=(.12, .16, .84), vL=(-1, .6, -.2), sf=(.1, 1, .1), oR=(.02, -.30, 1.04), ax=(.20, -.10, 1))),
                   (1, K(sy=26, hy=-20, sp=8, x=-.05, dz=.095, oL=(-.02, .24, .84), vL=(-1, .5, -.1), sf=(0, 1, .1), oR=(.10, -.28, 1.12), ax=(.20, -.05, 1), gL=(.20, .078, .035), fL=-10)),
                   (2, K(sy=-6, hy=4, sp=14, x=.06, dz=.11, oL=(.28, .12, .92), vL=(-1, .7, -.2), sf=(0, 1, .1), oR=(-.02, -.32, 1.10), ax=(-.10, -.20, 1), gL=(.36, .078, 0), fR=20)),
                   (3, K(sy=-40, hy=34, sp=20, head=-8, x=.15, dz=.16, oL=(.56, .02, .98), vL=(-.6, 1, -.3), sf=(0, 1, .2), oR=(-.16, -.32, 1.12), ax=(-.40, -.25, .90), gL=(.40, .078, 0), fR=34)),
                   (4, K(sy=-43, hy=36, sp=21, head=-8, x=.155, dz=.165, oL=(.57, .02, .97), vL=(-.6, 1, -.3), sf=(0, 1, .2), oR=(-.17, -.32, 1.11), ax=(-.45, -.25, .88), gL=(.40, .078, 0), fR=36)),
                   (5, K(sy=-24, hy=20, sp=14, x=.08, dz=.12, oL=(.30, .10, .90), vL=(-1, .8, -.3), sf=(.3, 1, .1), oR=(-.08, -.29, 1.02), ax=(.10, -.10, 1), gL=(.36, .078, .01), fR=20)),
                   (6, K(sp=10, x=.03, dz=.08, oL=(.24, .04, .84), sf=(1, .6, .1), oR=(-.04, -.27, .94), ax=(.35, .05, .92), gL=(.22, .078, .018), fL=-8)), (7, K()))
mf.own('khandait', 'sword', dict(idle=(4, ease('khandait')), attack=(8, kh_cut), attack2=(8, kh_stab)))

# ------------------------------------------------------------------ rocketman: down on one knee, the bamboo on the ground, the match to the tube
T = mf.stance(dict(foot=1, armR=1, armL=1, gL=(.16, .08, 0), gR=(-.15, -.085, 0), tL=8, tR=40, fR=8, dz=.06, sp=9, sy=-18, hy=16, head=-2, oR=(.10, -.23, .84), vR=(-.8, -.8, -.4), ax=(.78, .06, .60), oL=(.27, .19, .80), vL=(-.6, .8, -.6)))
ro_guard = mf.loop((0, T()), (.25, T(dz=.07, sy=-21, hy=19)), (.5, T(dz=.078, x=.01, hy=22, ax=(.80, .06, .55))), (.75, T(dz=.07, sy=-16, hy=14)))
KNEEL = dict(gL=(.22, .10, 0), gR=(-.20, -.08, 0), fR=52, tR=12, dz=.27, sp=10)
def ro_fire(rise):
    a = (1 - rise * .5, .02, rise)
    return mf.keyed((0, T(dz=.14, sp=14, gR=(-.18, -.08, 0), fR=28, oR=(.10, -.20, .70), ax=a)),
                    (1, T(**KNEEL, sy=-12, hy=10, oR=(.10, -.17, .56), ax=a, oL=(.36, .10, .74), vL=(-.4, 1, -.6))),
                    (2, T(**{**KNEEL, 'sp': 4}, sy=-14, hy=14, head=-6, oR=(.10, -.17, .56), ax=a, oL=(.34, .12, .72), vL=(-.4, 1, -.6))),
                    (3, T(**{**KNEEL, 'sp': -6}, sy=-24, hy=26, head=-10, oR=(.05, -.24, .60), ax=a, oL=(.12, .30, .84), vL=(-.4, 1, -.3))),
                    (4, T(**{**KNEEL, 'sp': -3}, sy=-22, hy=24, head=-14, oR=(.02, -.26, .62), ax=a, oL=(.12, .30, .80), vL=(-.4, 1, -.3))),
                    (5, T(dz=.18, gR=(-.18, -.08, 0), fR=34, sp=6, sy=-30, hy=30, head=-6, oR=(-.07, -.20, 1.22), vR=(.3, -1, .4), ax=a, oL=(.20, .22, .76))),
                    (6, T(dz=.10, sp=9, fR=18, oR=(.08, -.24, .98), vR=(-.2, -1, 0), ax=(.55, .05, .84))), (7, T(sp=9)))
ro_hurt = mf.keyed((0, T(sp=-7, sy=-28, sr=-4, hy=26, head=12, x=-.07, dz=.11, oR=(.04, -.26, .90), ax=(.45, -.1, .88), oL=(.20, .10, 1.02), vL=(-.3, 1, -.4), fL=-10)), (1, T(sp=3, sy=-22, hy=20, head=4, x=-.03, dz=.08, ax=(.65, 0, .75))))
TI = mf.stance({**STAND, 'armR': 1, 'oR': (.15, -.235, .82), 'vR': (-.5, -.8, -.8), 'ax': (.05, -.04, 1), 'aL': (8, 12, -20), 'eL': 34})
ro_idle = mf.loop((0, TI()), (.25, TI(sp=0, dz=-.004, hy=-20, aL=(12, 14, -26), eL=50)), (.5, TI(sp=1, hy=-36, sr=2, y=-.008, aL=(26, 18, -40), eL=80)), (.75, TI(sp=5, hy=22, sr=6, y=-.028)))
mf.own('rocketman', 'rocket', dict(idle=(4, ro_idle), walk=(NW, walked(f=lambda s: dict(armR=1, oR=(.16 + .03 * s, -.215, .98), vR=(-.3, -1, -.6), ax=(-.62, .05, .78)))), attack=(8, ro_fire(.80)), attack2=(8, ro_fire(1.05)), guard=(4, ro_guard), hurt=(2, ro_hurt),
                                   die=(ND, mf.fall(T, (.26, -.36, .95), 60))), attack=1.2, attack2=1.2)


# ------------------------------------------------------------------ trumpeter: the horn hangs from his hand, goes up to his lips and calls
U = mf.stance(dict(foot=1, armR=1, armL=1, gL=(.12, .080, 0), gR=(-.12, -.085, 0), tL=8, tR=36, fR=4, dz=.030, sp=3, sy=-6, hy=4, head=-4, oR=(.20, -.16, .80), vR=(-.4, -1, -.7), oL=(.24, .10, .74), vL=(-.4, 1, -.7), ax=(.10, .0, 1)))
UP = dict(oR=(.21, -.06, 1.14), oL=(.36, .06, 1.12), vR=(-.1, -1, -.7), vL=(-.1, 1, -.7))      # blow() then puts the horn to his lips and both hands on it
tr_call = mf.keyed((0, U(sp=8, oR=(.20, -.12, .94), oL=(.28, .10, .92))), (1, U(**UP, sp=4, head=-6)), (2, U(**UP, sp=-5, head=-12, x=-.02)), (3, U(**UP, sp=-9, head=-15, x=-.03, dz=.036)), (4, U(**UP, sp=-10, head=-16, x=-.03, dz=.036, sy=-2)), (5, U(**UP, sp=-7, head=-13, x=-.02)), (6, U(**UP, sp=0, head=-8)), (7, U(sp=6, oR=(.20, -.13, .92), oL=(.27, .10, .88))))
tr_guard = mf.loop((0, U()), (.25, U(dz=.036, hy=16, sy=-9)), (.5, U(dz=.040, hy=4)), (.75, U(dz=.036, hy=-10, sy=-2)))
TR = mf.stance({**STAND, 'armR': 1, 'oR': (.25, -.200, .72), 'vR': (-.6, -.8, -.6), 'ax': (.10, .0, 1), 'aL': (8, 12, -20), 'eL': 34})
tr_idle = mf.loop((0, TR()), (.25, TR(sp=0, dz=-.004, hy=-18, aL=(12, 14, -26), eL=50)), (.5, TR(sp=1, hy=-32, y=-.008, aL=(26, 18, -40), eL=80)), (.75, TR(sp=5, hy=22, sr=6, y=-.028)))
tr_hurt = mf.keyed((0, U(sp=-8, sy=-20, sr=-4, hy=22, head=12, x=-.07, dz=.10, oR=(.12, -.24, .92), oL=(.22, .10, 1.02), vL=(-.3, 1, -.4), fL=-10)), (1, U(sp=2, sy=-12, hy=12, head=4, x=-.03, dz=.06)))
mf.own('trumpeter', 'tutari', dict(idle=(4, tr_idle), walk=(NW, walked(f=lambda s: dict(armR=1, oR=(.25 + .04 * s, -.200, .76), vR=(-.6, -.8, -.6), ax=(.16, .0, 1)))), attack=(8, tr_call), attack2=(8, tr_call), guard=(4, tr_guard), hurt=(2, tr_hurt), die=(ND, mf.fall(U, (.20, -.30, .90), 60))), attack=1.5, attack2=1.5)
pe.TWIN['trumpeter'].update({24 + k: 16 + k for k in range(8)})      # one call only: the other blow is the same picture


# ------------------------------------------------------------------ the weapons
def tutari(par, held=True):
    """The horn: a tube of brass that widens along a great C, rings where its pieces join, a wide bell. The hand holds it at the origin; +X is up along the horn."""
    g = joint(par, (0, 0, -.018)); br, ring = mat('#dca73c', .28, .6), mat('#8a4a1c', .4, .5); q = spline([tuple(p) for p in HORN], 6); n = len(q) - 1; rad = [.0085 + .021 * (k / n) ** 1.7 for k in range(n + 1)]; tube([tuple(p) for p in q], rad, br, g, seg=12)
    e = Vector(q[-1]); w = (e - Vector(q[-3])).normalized(); b = joint(g, e); b.rotation_euler = w.to_track_quat('Z', 'Y').to_euler(); loft([(-.02, .029, .029), (.030, .040, .040), (.062, .062, .062), (.080, .088, .088), (.084, .090, .090), (.078, .080, .080), (.045, .044, .044), (.02, .030, .030)], br, b, sub=2, seg=22); ball(.034, mat('#2a1608', .9), b, (0, 0, .030), (1, 1, .4), seg=12)
    for k in (.16, .36, .56, .76): i = round(k * n); j = joint(g, q[i]); j.rotation_euler = (Vector(q[i + 1]) - Vector(q[i - 1])).to_track_quat('Z', 'Y').to_euler(); ball(rad[i] * 1.75, ring, j, (0, 0, 0), (1, 1, .75), seg=12)
    j = joint(g, q[0]); j.rotation_euler = (Vector(q[1]) - Vector(q[0])).to_track_quat('Z', 'Y').to_euler(); loft([(-.012, .017, .017), (.0, .019, .019), (.012, .011, .011)], ring, j, sub=2, seg=12)
    i = round(.36 * n); a, c = Vector(q[i]), Vector(q[round(.76 * n)]); tube([tuple(a), tuple((a + c) / 2 + Vector((0, 0, .045))), tuple(c)], .0055, mat('#a5281a', .8), g, seg=5); m = (a + c) / 2 + Vector((0, 0, .045)); loft([(0, .006, .006), (-.02, .016, .016), (-.075, .022, .022), (-.080, .004, .004)], mat(TEAM, .8), g, loc=tuple(m), rot=(0, 90, 0), sub=2, seg=10)
    bpy.context.view_layer.update(); inv = g.matrix_world.inverted()      # every part hangs directly on the horn: people.py shows and hides only those
    for o in [o for o in g.children_recursive if o.type == 'MESH' and o.parent != g]: M = inv @ o.matrix_world; o.parent = g; o.matrix_parent_inverse = Matrix(); o.matrix_basis = M
    return g


# (up along the horn, side, back): from the mouthpiece forward and up in a great bow, the bell high and ahead. x of the hand's frame is up, -z ahead
HORN = [(-.120, 0, .325), (-.145, 0, .225), (-.110, 0, .105), (0, 0, 0), (.160, 0, -.045), (.320, 0, -.020), (.440, 0, .065), (.510, 0, .175)]      # the right hand carries it at the origin


def blow(J, p, d, anim, i, item):
    """While he calls, the mouthpiece lies at his lips and both hands hold the tube."""
    if not anim.startswith('attack') or p['loose'] > .5 or not 1 <= i <= 6: return
    face = Matrix.Rotation(R(-45 * d), 3, 'Z'); bpy.context.view_layer.update(); H = J['head'].matrix_world; lips = H @ Vector((.094, 0, -.050)); up = R({1: -6, 2: 4, 3: 10, 4: 12, 5: 8, 6: 0}[i]); g = J['items']['tutari']; s = pe.SCALE
    x, z = Vector((-math.sin(up), 0, math.cos(up))), Vector((-math.cos(up), 0, -math.sin(up))); M = face @ Matrix((x, z.cross(x), z)).transposed(); at_ = lambda q: lips + M @ ((Vector(q) - Vector(HORN[0])) * s)
    for _ in range(3): pe.reach(J, 'R', at_(HORN[2]), face @ Vector((-.1, -1, -.8))); pe.reach(J, 'L', at_(HORN[3]), face @ Vector((-.1, 1, -.8)))
    bpy.context.view_layer.update(); W = Matrix.Translation(at_((0, 0, 0))) @ M.to_4x4() @ Matrix.Scale(s, 4); g.matrix_basis = (g.parent.matrix_world @ g.matrix_parent_inverse).inverted() @ W


# ------------------------------------------------------------------ the weapons of the others
def longbow(par, held=True, strings=None):
    """A bow of bamboo as long as the man, bound with sinew, horn at the tips; the string at rest, half and fully drawn, with its long arrow."""
    g = joint(par, (0, 0, -.018)); n = 28; zs = lambda x: .165 * abs(x) ** 1.8 - .004; q = [Vector((k / n * LB, 0, zs(k / n))) for k in range(-n, n + 1)]; v, f, c = [], [], []
    for i, p in enumerate(q):
        a = (q[min(i + 1, 2 * n)] - q[max(i - 1, 0)]).normalized(); m = Vector((-a.z, 0, a.x)); k = abs(i - n); r = .0205 - .0095 * k / n
        c += [C('#2a160c') if k > n - 2 else C('#7d2416') if k % 7 in (5, 6) else C('#d8a850') * (1.05 if k % 7 < 3 else .92)] * 8; v += [p + m * r * math.cos(R(45 * j)) + Vector((0, 1, 0)) * r * math.sin(R(45 * j)) for j in range(8)]
    for i in range(2 * n): f += [(i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j) for j in range(8)]
    mesh(v, f, mat('#ffffff', .5, vcol=True), g, cols=c); [rod((x, 0, -.004), (x + .014, 0, -.004), .0235, mat('#5b2a18' if k % 2 else '#c9a063', .8), g, seg=8) for k, x in enumerate(-.055 + .0157 * j for j in range(7))]; cord, tan, steel = mat('#f3ead2', .9), mat('#a56a35', .7), mat('#cfd9dc', .3, .5)
    for k, z in enumerate((zs(1), .24, pe.NOCK) if held else (zs(1),)):
        o = [rod((e * LB, 0, zs(1)), (0, 0, z), .0055, cord, g, seg=5) for e in (-1, 1)]
        if k: o += [rod((0, 0, z), (0, 0, z - .66), .0070, tan, g, seg=6), rod((0, 0, z - .66), (0, 0, z - .735), .0155, steel, g, .001, seg=6)] + [rod((0, 0, z - a), (0, 0, z - b), .0130, mat(col, .9), g, seg=5) for a, b, col in ((.01, .05, '#f6efdc'), (.05, .09, '#b5301c'))]
        if strings is not None: strings.append(o)
    return g


BLADE = .66
def pata(ha):
    """The gauntlet sword: a brass cuff over hand and forearm, two arms along a long straight blade with a dark groove. It points down the forearm (-Z of the hand)."""
    g = joint(ha); brass, dark, st = mat('#e0a63a', .3, .6), mat('#5a2418', .6), mat('#e3ecee', .3, .3)
    loft([(.215, .050, .046), (.200, .047, .044), (.120, .042, .040), (.040, .041, .039), (.0, .046, .043), (-.040, .044, .040), (-.070, .030, .028), (-.082, .012, .012)], brass, g, sub=3, seg=18)
    for z, r in ((.212, .0505), (.105, .0425), (.012, .0465)): tube(ringpts(r, r - .003, z, n=18), .0060, dark, g, closed=True, seg=5)
    for s in (1, -1): tube([(s * .026, 0, -.055), (s * .024, 0, -.110), (s * .016, 0, -.165)], [.0085, .0075, .0035], brass, g, seg=6)
    v = []
    for z, w, t in ((-.060, .0215, .008), (-.40, .0195, .0065), (-.060 - BLADE * .92, .0165, .005), (-.060 - BLADE, .002, .002)): v += [(w, 0, z), (0, t, z), (-w, 0, z), (0, -t, z)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(3) for i in range(4)], st, g, smooth=False); box(.0065, .0175, BLADE * .55, (0, 0, -.10 - BLADE * .275), mat('#53626a', .5), g)
    return g


def katar(ha):
    """The punching dagger: two side bars along the wrist, two grips across them, a broad three-cornered blade before the fist."""
    g = joint(ha, (0, 0, -.020)); gold, st = mat('#f0b030', .3, .6), mat('#e3ecee', .3, .3)
    for s in (1, -1): rod((s * .034, 0, .085), (s * .034, 0, -.050), .0075, gold, g, seg=6)
    for z in (-.006, .014): rod((-.034, 0, z), (.034, 0, z), .0065, gold, g, seg=6)
    box(.090, .022, .018, (0, 0, -.052), gold, g); v = []
    for z, w, t in ((-.055, .044, .010), (-.17, .026, .008), (-.285, .002, .002)): v += [(w, 0, z), (0, t, z), (-w, 0, z), (0, -t, z)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(2) for i in range(4)], st, g, smooth=False)
    return g


def rocket(par, blade=True, half=.62):
    """An iron tube lashed to a bamboo with hide thongs, its mouth to the rear; before it a straight blade."""
    g = joint(par, (0, 0, -.018)); bam, iron, thong = mat('#d2a552', .6), mat('#4c545b', .4, .5), mat('#e8dcc0', .9); rod((-half, 0, 0), (half, 0, 0), .0120, bam, g, seg=8)
    for k in range(-3, 4): rod((k * half / 3.6 - .005, 0, 0), (k * half / 3.6 + .005, 0, 0), .0150, mat('#a67a34', .7), g, seg=8)
    a, b, up = half - .20, half + .06, .046; rod((a, 0, up), (b, 0, up), .0370, iron, g, seg=14); rod((b, 0, up), (b + .035, 0, up), .0370, iron, g, .016, seg=14); rod((a - .008, 0, up), (a + .004, 0, up), .0400, mat('#c9582a', .5), g, seg=14)
    for x in (a + .045, a + .13, a + .215): tube([(x, .040 * math.cos(q), up * .76 + .051 * math.sin(q)) for q in (2 * math.pi * k / 14 for k in range(14))], .0068, thong, g, closed=True, seg=5)
    if blade:
        v = []
        for x, w in ((half - .04, .017), (half + .24, .015), (half + .34, .001)): v += [(x, w, 0), (x, 0, .005), (x, -w, 0), (x, 0, -.005)]
        mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(2) for i in range(4)], mat('#e3ecee', .3, .3), g, smooth=False)
    return g


gu.ARMS.update(trumpeter={'tutari': tutari}, longbowman={'bow': longbow}, pattabaz={'pata': joint}, khandait={'sword': ma.khanda()}, rocketman={'rocket': rocket})


# ------------------------------------------------------------------ what each has of his own
def show(g, yes): [setattr(o, 'hide_render', not yes) for o in g.children_recursive]


def blades(J, p, d, anim, i, item):
    """Both gauntlets go on in the line of the forearms; they stay on the arms of a fallen man, and do not lift him off the ground."""
    J['handR'].rotation_euler = J['handL'].rotation_euler = (0, 0, 0); bpy.context.view_layer.update()


def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd); gold = mat('#f0b030', .3, .6)
    if role not in KIN: return
    if J.get('shield'): [bpy.data.objects.remove(o) for o in list(J['shield'].children_recursive)]
    if role == 'longbowman':
        for o in list(J['items']['bow'].children_recursive): bpy.data.objects.remove(o)
        J['strings'].clear(); J['items']['bow'] = longbow(J['handL'], True, J['strings'])
        for o in list(J['loose'].children_recursive): bpy.data.objects.remove(o)
        J['loose'] = longbow(None, False)
        dye = mat('#b8431f', .7); loft([(-.098, .012, .013, .052), (-.080, .030, .032, .044), (-.064, .040, .039, .035), (-.044, .040, .049, .022), (-.024, .018, .052, .006)], dye, hd, sub=4)      # the dyed beard
        g = joint(pel, (.040, .118, .015)); g.rotation_euler = (0, R(-52), R(8)); box(.40, .016, .058, (-.20, 0, 0), mat('#6b3a1e', .7), g); box(.030, .022, .066, (-.395, 0, 0), gold, g); box(.026, .024, .090, (.010, 0, 0), gold, g); rod((.02, 0, 0), (.105, 0, 0), .0125, mat('#efe6cf', .6), g, seg=8); ball(.020, gold, g, (.112, 0, 0), seg=10)      # the broad sword in its sheath
        J['after'] = lambda J, p, *a: ma.skirt(J, p, *a, look=lambda u, q: C(COTTON), cut=1.0, hem='#3a5a8c', band='#3a5a8c')
    if role == 'trumpeter':
        g = J['items']['tutari']; rest_ = g.matrix_basis.copy()
        def after(J, p, *a): g.matrix_basis = rest_; blow(J, p, *a)
        J['after'] = after
    if role == 'pattabaz':
        J['patas'] = [pata(J['hand' + q]) for q in 'RL']; J['after'] = blades
        for y in (-.030, .012): tube([on(a, z, .020) for a, z in ((-60, .04 + y), (-20, .10 + y), (20, .16 + y), (60, .22 + y))], .006, gold, sp, seg=5)
    if role == 'khandait':
        ma.dhal(J['shield'], .148); katar(J['handL']); st = mat('#c3ccd0', .32, .45)
        for q in 'LR':      # steel over the forearms
            el = J['el' + q]; loft([(.030, .020, .018, -.012), (.0, .037, .036, -.004), (-.050, .039, .037, .001), (-.110, .032, .031, .002), (-.160, .0265, .0255)], st, el, sub=3, seg=16)
            for z, r in ((.0, .0375), (-.080, .0360), (-.160, .0268)): tube(ringpts(r, r - .001, z, n=14), .0048, gold, el, closed=True, seg=5)
        for a0 in (-34, 34, 146, 214):      # four plates over breast and back
            n, m = 8, 5; w = n + 1; v = [on(a0 - 27 + 54 * i / n, .055 + .145 * j / m, .034) for j in range(m + 1) for i in range(w)]; mesh(v, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)], st, sp); e = [v[i] for i in range(w)] + [v[j * w + n] for j in range(1, m + 1)] + [v[m * w + i] for i in range(n - 1, -1, -1)] + [v[j * w] for j in range(m - 1, 0, -1)]; tube(e, .0068, gold, sp, closed=True, seg=5); ball(.014, gold, sp, on(a0, .128, .038), seg=8)
        J['after'] = lambda J, p, *a: ma.skirt(J, p, *a, look=lambda u, q: C(PEACOCK), cut=.86, hem=GLD, band='#f0b429')
    if role == 'rocketman':
        g = joint(sp, (-.100, -.020, .100)); g.rotation_euler = (R(-24), 0, 0); loft([(-.17, .040, .056), (.06, .046, .064)], mat('#7a4a26', .8), g, sub=2, seg=18); tube(ringpts(.047, .065, .055, n=20), .0085, mat(TEAM, .8), g, closed=True, seg=6)
        for k, (x, y) in enumerate(((.012, -.034), (-.014, 0), (.012, .034))):
            s = joint(g, (x, y, .02)); s.rotation_euler = (R(-4 + 4 * k), R(-90), 0); rocket(s, False, .30)
        cord = joint(J['handL'], (0, 0, -.02)); tube([(0, .02, .05), (.01, .03, 0), (.03, .02, -.02), (.055, 0, -.030)], .0065, mat('#d9cba6', .9), cord, seg=5); ball(.0125, gu.glow('#ff8a1e', 2.0), cord, (.058, 0, -.031), seg=8)      # the match cord
        J['spark'] = gu.flash(J['handR'], (0, 0, 0), .17, .055, 4); J['blast'] = gu.flash(J['handR'], (0, 0, 0), .52, .15, 7)
        for o in (J['spark'], J['blast']): o.parent = J['items']['rocket']; o.location = (.62 - .21, 0, .046); o.rotation_euler = (0, 0, R(180))
        def after(J, p, d, anim, i, item):
            live = anim.startswith('attack') and p['loose'] < .5; show(J['spark'], live and i == 2); show(J['blast'], live and i == 3)
            if live and i in (3, 4, 5): [setattr(o, 'hide_render', True) for o in J['items']['rocket'].children if o not in (J['spark'], J['blast'])]
        J['after'] = after


_dress = gu.dress; gu.dress = dress


# The pattabaz is modelled in night blue; in the finished picture the fourteen blues of his cloth become fourteen steps of the owner's colour. His approved sheet was made in this way, so new pictures of him match it point for point.
PATA_CLOTH = {'#050b20': '#2b072b', '#0e1c4f': '#6a126a', '#121827': '#340834', '#141c38': '#4b0c4b', '#1e2541': '#570e57', '#212a4c': '#661166', '#242f57': '#751375', '#273c83': '#b01db0', '#2f3859': '#781478', '#333e66': '#891789', '#3a4671': '#981998', '#414f7e': '#aa1caa', '#4a5a8e': '#bf20bf', '#586ba2': '#da25da'}
if WHO_ == 'pattabaz':
    _sprite = X.sprite; _rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    def in_colour(rgb, s, shadow, pal):
        im = np.array(_sprite(rgb, s, shadow, np.unique(np.concatenate([pal, np.float32([_rgb(h) for h in PATA_CLOTH])]), axis=0))); was = im.copy()
        for a, b in PATA_CLOTH.items(): im[(was[..., :3] == _rgb(a)).all(-1) & (was[..., 3] == 255), :3] = _rgb(b)
        return Image.fromarray(im)
    X.sprite = in_colour


def check():
    """Every pose once, without a picture."""
    X.scene(X.SW, X.SH, X.SAX, X.SAY); J = pe.soldier(WHO_); fr = pe.frames_of(WHO_)
    for d in (0, 3):
        for a, i, n, item, keys in fr: pe.apply(J, X.frame_pose(WHO_, a, i, n, keys), d, a, i, item)
    print('ok', WHO_, len(fr), 'pictures in each direction;', len(J['meshes']), 'parts')


if __name__ == '__main__':
    if LOOK: ma.look()
    elif CHECK: check()
    elif SHEET: X.assemble(WHO_)
    else:
        if len(JOB) > 2:
            at = {}; [at.setdefault(f[0], n) for n, f in enumerate(pe.frames_of(WHO_))]
            os.environ['FR'] = JOB[2] if JOB[2] != 'test' else ','.join(str(n) for n in (at['idle'], at['walk'] + 2, at['attack'] + 1, at['attack'] + 3, at['attack2'] + 3))
        X.render_dir(WHO_, int(JOB[1])); print('done', sys.argv[1], ':'.join(JOB))
    if os.path.exists(X.TMP): os.remove(X.TMP)
