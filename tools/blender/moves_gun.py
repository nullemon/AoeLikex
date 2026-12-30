"""How the soldiers of the Shahi Age stand, march, shoot, load again and fall. Loaded at the end of people.py; what they wear and hold is in gunpowder.py.

A blow is given at 0.32 s, so the shot is always the fourth picture of an attack (a tenth of a second each). An attack goes on after the shot:
the whole of loading is part of it. Its pictures are played from a list, so that a man can ram twice or wait without a new picture being stored.
"""
from core import *
from people import P, SETS, TIMES, TWIN, STAND, NW, ND, NR, DIE, walk


def played(anims, **times):
    """anims: (name, item, [pictures], [order in which they are shown]). Returns the unit's SETS, TWIN and TIMES. A picture named as (animation, number) is borrowed from one that comes earlier."""
    sets, twin, first, seen, n = [], {}, {}, {}, 0
    for name, item, pics, order in anims:
        for f, k in enumerate(order):
            key = k if isinstance(k, tuple) else (name, k)
            if key in seen: twin[n + f] = seen[key]
            else: seen[key] = n + f
        table = [k if isinstance(k, tuple) else (name, k) for k in order]; first[name] = pics
        sets.append((name, len(order), item, (lambda table: lambda i, n_: first[table[i][0]][table[i][1]])(table))); n += len(order)
    return sets, twin, times


# ------------------------------------------------------------------ the matchlock man
_M = dict(foot=1, armR=0, armL=0, gL=(.17, .06, 0), gR=(-.15, -.09, 0), tL=8, tR=58, py=-24, dz=.045, sp=7, sy=-24, hy=44, head=2, hr=6, vR=(-.6, -1, -.5), vL=(.1, .6, -1),
          gp=(.175, -.105, .825), gd=(1, .035, .0), gu=(0, 0, 1), gr=(1, -.01, 0, -.02), gl=(1, .33, 0, -.035), rl=0, ron=1, rb=(1.0, 0, 0), rd=(0, 0, 1), rod=-1, horn=0, hd=(.5, .1, -.8), lk=.15, em=1, fl=0, blade=0)
def M(**k): return P(**{**_M, **k})
def UP(**k):      # the gun stands upright before him, butt on the ground, the rest leans in the crook of his left arm
    return M(**{**dict(gL=(.08, .10, 0), gR=(-.06, -.09, 0), tL=20, tR=24, py=-6, dz=.012, sp=6, sy=-6, hy=4, head=16, hr=0, gp=(.285, .035, .302), gd=(.03, -.02, 1), gu=(1, 0, 0), gr=(0, 0, 0, 0), gl=(1, .42, .02, 0), armR=1, oR=(.20, -.16, .80), ron=0, rb=(.20, .23, 0), rd=(-.10, .06, 1), vL=(-.3, 1, -.6), vR=(-.3, -1, -.5), lk=0), **k})


m_guard = [M(), M(sp=9, dz=.056, hy=48, x=.010, gp=(.185, -.105, .818)), M(sp=6, dz=.050, hy=34, x=.004, head=-3, gp=(.180, -.105, .822), gd=(1, .05, .008))]
# before: he leans into the stock, knee bent, and the match glows; the act: pan, shot, and the kick that throws his shoulder back; after: he looks over the barrel at what he has done, takes the gun to his hip, and loads
m_shot = [M(sp=11, sy=-30, hy=56, head=10, hr=12, dz=.062, x=.012, lk=.35, em=1.5),                          # cheek to the stock, his weight on the left foot
          M(sp=14, sy=-31, hy=58, head=13, hr=14, dz=.074, x=.022, lk=.72, em=2.1, gp=(.186, -.105, .824)),   # the match glows and goes down
          M(sp=14, sy=-31, hy=58, head=13, hr=14, dz=.074, x=.022, lk=1, em=1.6, fl=2, gp=(.186, -.105, .824)),   # it dips, the pan flares
          M(sp=0, sy=-37, hy=57, head=4, hr=9, x=-.035, dz=.048, lk=1, fl=1, gp=(.120, -.112, .848), gd=(1, .03, .085), fL=-7),
          M(sp=-13, sy=-45, hy=54, head=-10, hr=-2, x=-.072, dz=.036, lk=.6, gp=(.070, -.122, .892), gd=(1, .01, .255), fL=-14, tR=62),      # the kick
          M(sp=-3, sy=-36, hy=44, head=-6, hr=-4, x=-.030, dz=.046, lk=.35, gp=(.125, -.120, .815), gd=(1, .03, .10), fL=-5),      # he comes forward again and looks over the barrel
          M(sp=4, sy=-22, hy=38, head=-2, hr=0, dz=.040, py=-18, tR=52, gp=(.150, -.150, .640), gd=(1, .16, .30), gr=(1, -.01, 0, -.02), gl=(1, .30, 0, -.035), ron=0, rb=(.50, .24, 0), rd=(-.06, -.04, 1), lk=.1),      # the gun down at his hip
          M(sp=3, sy=-14, hy=22, head=4, hr=0, dz=.02, py=-14, gL=(.12, .08, 0), gR=(-.10, -.09, 0), tR=40, gp=(.22, -.06, .62), gd=(.42, .04, .90), gu=(-.9, 0, .42), gl=(1, .28, 0, -.02), ron=0, rb=(.30, .22, 0), rd=(-.02, .02, 1), lk=0),      # upright
          UP(oR=(.10, -.20, .60), sr=7, sp=9, head=20, hy=-24),                                                 # butt down, the right hand goes for the flask
          UP(horn=1, oR=(.275, -.055, 1.235), hd=(.35, .25, -.90), vR=(-.2, -1, -.1), head=4, sp=2),            # powder down the barrel
          UP(horn=1, oR=(.255, -.090, 1.215), hd=(.75, .30, -.35), vR=(-.2, -1, -.1), head=10, sp=5),
          UP(rod=.40, vR=(-.2, -1, .0), head=-7, sp=-3, sy=-12, dz=.004),                                       # the rod: up, and down on the ball
          UP(rod=.04, vR=(-.3, -1, -.1), head=14, sp=15, sy=0, dz=.045),
          M(sp=8, sy=-12, hy=16, head=22, hr=0, py=-14, dz=.03, gL=(.12, .08, 0), gR=(-.12, -.09, 0), tR=40, gp=(.20, -.10, .70), gd=(1, .30, .22), gr=(0, 0, 0, 0), armR=1, oR=(.24, -.13, .80), horn=1, hd=(.45, .35, -.80), gl=(1, .22, 0, -.035), ron=0, rb=(.52, .22, 0), rd=(-.05, -.05, 1), lk=0, vR=(-.3, -1, -.2)),      # priming the pan
          M(sp=6, sy=-20, hy=32, head=4, gp=(.17, -.105, .82), gd=(1, .05, .06), lk=0)]                          # laid in the fork again
SHOOT = [0, 1, 2, 3, 4, 5, 5, 6, 6, 7, 8, 9, 10, 9, 10, 8, 11, 12, 11, 12, 11, 12, 12, 11, 7, 13, 13, 13, 13, 14, ('guard', 0), ('guard', 1)]      # 0.1 s each; the shot is the fourth
_K = dict(gL=(.24, .08, 0), gR=(-.27, -.10, 0), tL=4, tR=20, fR=62, py=-10, dz=.265, sp=12, sy=-34, hy=46, head=4, hr=10, gp=(.185, -.105, .600), rb=(1.25, .55, 0), gl=(1, .30, 0, -.035))
m_kneel = [M(sp=14, sy=-24, dz=.13, gL=(.22, .07, 0), gR=(-.20, -.095, 0), tR=36, fR=30, gp=(.18, -.105, .73), rb=(1.25, .4, 0), lk=.3, em=1.5),      # down on the right knee; the rest is slanted
           M(**{**_K, 'lk': .7, 'em': 2.1}), M(**{**_K, 'lk': 1, 'em': 1.6, 'fl': 2, 'head': 8, 'hr': 13}),
           M(**{**_K, 'lk': 1, 'fl': 1, 'sp': 5, 'sy': -40, 'x': -.03, 'gp': (.130, -.11, .618), 'gd': (1, .03, .08)}),
           M(**{**_K, 'lk': .6, 'sp': -8, 'sy': -47, 'hy': 46, 'head': -9, 'hr': -2, 'x': -.060, 'gp': (.085, -.120, .655), 'gd': (1, .02, .24)}),
           M(sp=12, sy=-16, dz=.13, gL=(.20, .08, 0), gR=(-.18, -.095, 0), tR=34, fR=30, hy=24, gp=(.21, -.07, .55), gd=(.55, .03, .82), gu=(-.8, 0, .5), gl=(1, .28, 0, -.02), ron=0, rb=(.40, .24, 0), rd=(-.04, .02, 1), lk=0)]
KNEEL = [0, 1, 2, 3, 4, 4, 5, 5] + [('attack', k) for k in [8, *SHOOT[9:-2]]] + [('guard', 0), ('guard', 1)]
_I = {**STAND, 'armR': 0, 'ron': 0, 'gp': (.115, -.265, .302), 'gd': (.05, .05, 1), 'gu': (1, 0, 0), 'gr': (1, .40, .0, .0), 'gl': (0, 0, 0, 0), 'rb': (.165, .245, 0), 'rd': (-.03, -.03, 1), 'rl': .60, 'vR': (-.6, -1, -.4), 'vL': (-.6, 1, -.4), 'lk': 0, 'hr': 2, 'head': 0, 'tL': 22, 'tR': 10, 'fL': 0}
def I(**k): return M(**{**_I, **k})
m_idle = [I(), I(sp=0, dz=-.006, hy=26), I(sp=1, dz=-.004, hy=38, y=-.010, sr=2), I(sp=14, sy=-16, hy=-22, head=24, y=-.030, dz=.004)]      # the last: he bends and blows on his match
def m_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.cos(2 * math.pi * i / NW); q = max(0, s); b = .012 * math.cos(4 * math.pi * i / NW)
        p.update({k: v for k, v in _M.items() if k not in p or k in ('vR', 'vL')}); p.update(ron=0, gp=(.165, -.165, .725 + b), gd=(-.60, .055, .80), gu=(.80, 0, .60), gr=(1, -.16, 0, -.03), gl=(0, 0, 0, 0), rl=.58, lk=0, fl=0, hy=p['hy'] * .5, armR=0, armL=0,      # gun on the shoulder, the rest for a walking stick
                                                                       rb=(.20 - .20 * s, .235, .05 * max(0, math.sin(2 * math.pi * i / NW))), rd=(.05 + .10 * s, -.02, 1), sy=p['sy'] * .6); out.append(p)
    return out
m_hurt = [M(sp=-8, sy=-34, sr=-6, hy=30, head=14, x=-.07, dz=.09, gp=(.12, -.10, .82), gd=(1, .20, .22), fL=-10, lk=0, rb=(.7, .1, 0)), M(sp=2, sy=-28, hy=38, head=6, x=-.03, dz=.065, gp=(.15, -.105, .825), gd=(1, .10, .09), lk=0)]
def _down():
    f = [M(sp=-17, sy=12, sr=-6, hy=-6, head=-26, x=-.05, dz=.06, gp=(.10, -.18, .92), gd=(.75, .35, .60), gl=(0, 0, 0, 0), armL=1, oL=(.10, .36, .84), fL=-12, tR=44, ron=0, rb=(.62, .10, 0), rd=(.30, .25, 1), py=-10, lk=0),
         M(sp=4, sy=22, sr=-10, hy=-14, head=14, x=-.13, dz=.13, gp=(.16, -.30, .74), gd=(.80, -.10, .35), gl=(0, 0, 0, 0), armL=1, oL=(.14, .32, .68), gR=(-.27, -.12, 0), tR=52, fL=-14, ron=0, rb=(.66, .16, 0), rd=(.10, .75, .70), py=0, lk=0),
         P(foot=1, gL=(.17, .06, 0), gR=(-.27, -.12, 0), tL=8, tR=56, fR=16, sp=16, sy=18, sr=-8, hy=-12, head=30, x=-.17, dz=.31, aR=(34, 26, 0), eR=30, armL=1, oL=(.16, .30, .54), loose=1, lw=(.10, .22, .50, 50))]
    f += [P(pitch=-34, sp=10, sy=10, roll=5, x=.20, head=18, aR=(20, 58, 0), eR=36, aL=(26, 46, 0), eL=34, hL=(78, 16), kL=98, hR=(62, 14), kR=84, tw=(20, -20, 10, 20), loose=1, lw=(.05, .10, .18, 20)),
          P(pitch=-66, sp=2, sy=6, roll=5, x=.40, head=2, aR=(46, 92, 0), eR=30, aL=(40, 52, 0), eL=30, hL=(50, 18), kL=80, hR=(36, 13), kR=54, tw=(40, -50, 25, 45), loose=1, lw=(.02, .03, .05, -8)),
          P(pitch=-88, sp=1, x=.455, head=-10, hy=8, aR=(14, 112, -3), eR=28, aL=(16, 48, 3), eL=22, hL=(15, 21), kL=66, hR=(12, 11), kR=22, tw=(75, -75, 42, 74), loose=1),
          P(pitch=-90, sp=0, x=.46, head=0, hy=24, aR=(2, 119, -7), eR=43, aL=(-2, 41, 5), eL=32, hL=(1, 23), kL=60, hR=(0, 9), kR=12, tw=(88, -88, 49, 86), loose=1), DIE[-1][1]]
    return f


m_die = _down(); EIGHT = list(range(8))
SETS['matchlockman'], TWIN['matchlockman'], TIMES['matchlockman'] = played([('idle', 'gun', m_idle, [0, 0, 1, 2, 2, 1, 0, 3]), ('walk', 'gun', m_walk(), EIGHT), ('guard', 'gun', m_guard, [0, 1, 0, 2]), ('attack', 'gun', m_shot, SHOOT), ('attack2', 'gun', m_kneel, KNEEL), ('hurt', 'gun', m_hurt, [0, 1]),
    ('die', 'gun', m_die, EIGHT), ('rot', 'gun', [DIE[-1][1]] * NR, list(range(NR)))], idle=5.6, attack=3.2, attack2=3.2, guard=1.8)


# ------------------------------------------------------------------ the savar: lance first, then the sabre. Horse and rider together, as in moves_horse.py
import moves_horse as mh

_l = dict(armL=1, oL=(.27, .08, .73), vL=(-.4, .9, -.7), blade=0)
sv = mh.rider(dict(**_l, armR=1, sp=2, head=2, oR=(.13, -.265, .72), vR=(-.7, -.7, -.7), ax=(.10, -.12, 1)))
def sg(**k): return sv(**{**dict(sp=8, sy=-14, hy=12, oR=(.06, -.275, .72), vR=(-.9, -.6, -.5), ax=(.93, -.02, .30)), **k})
sv_lance = mh.play(mh.lunge(.8, .20), f0=sg(), f1=sg(sy=-26, hy=22, sp=8, oR=(-.08, -.27, .77), ax=(1, .03, .09), vR=(-.7, -1, -.3)), f2=sg(sy=-36, hy=32, sp=12, oR=(-.15, -.25, .80), ax=(1, .06, .0), vR=(-.6, -1, -.2), sz=.04), f3=sg(sy=-8, hy=4, sp=24, head=-8, oR=(.10, -.23, .79), ax=(1, .03, -.05), vR=(-.5, -1, -.3), sx=.05, sz=.06),
                   f4=sg(sy=28, hy=-20, sp=37, head=-14, oR=(.47, -.17, .74), ax=(1, .02, -.10), vR=(-.3, -.9, -.6), sx=.09, sz=.05, pull=(.06, 0, -.02)), f5=sg(sy=30, hy=-22, sp=38, head=-14, oR=(.46, -.17, .72), ax=(1, .02, -.11), vR=(-.3, -.9, -.6), sx=.09, sz=.04, pull=(.06, 0, -.02)),
                   f6=sg(sy=6, hy=-3, sp=22, oR=(.22, -.24, .74), ax=(1, 0, .02), sx=.04, sz=.01), f7=sg(sy=-8, hy=7, sp=12, oR=(.09, -.27, .725), ax=(.96, -.02, .20)), f8=sg(sp=8.5, ax=(.935, -.02, .29)))
_b = dict(blade=1)
sv_sabre = mh.play(mh.brace(.12, 16), f0=sg(ax=(.60, -.10, .8)), f1=sg(**_b, sp=4, sy=18, hy=-6, oR=(.20, .02, .92), ax=(-.55, .55, .62), vR=(.1, -1, .1)),                                                                       # out of the scabbard across the body
                   f2=sg(**_b, sp=-6, sy=-34, hy=30, oR=(-.06, -.24, 1.24), ax=(-.60, -.20, .78), vR=(-.2, -1, .3), sz=.07), f3=sg(**_b, sp=12, sy=-6, hy=2, sr=6, oR=(.24, -.29, 1.20), ax=(.55, -.26, .80), vR=(-.1, -1, .2), sz=.09, sx=.04),
                   f4=sg(**_b, sp=31, sy=28, hy=-20, sr=14, head=-12, oR=(.44, -.33, .84), ax=(.95, -.10, -.30), vR=(-.1, -1, -.1), sz=.04, sx=.05), f5=sg(**_b, sp=36, sy=40, hy=-28, sr=16, head=-12, oR=(.30, -.34, .60), ax=(.45, .10, -.88), vR=(-.2, -1, 0), sz=.02, sx=.04),
                   f6=sg(**_b, sp=20, sy=14, hy=-8, sr=8, oR=(.12, -.42, .72), ax=(-.45, -.55, -.35), vR=(-.5, -1, .1), sz=.01), f7=sg(**_b, sp=9, sy=-8, hy=8, sr=2, oR=(.04, -.36, .96), ax=(.10, -.35, .93), vR=(-.6, -1, -.2)), f8=sg(sp=8, oR=(.08, -.27, .74), ax=(.55, -.10, .85)))
mh.WHO = (*mh.WHO, 'savar'); mh.UNIT['savar'] = (sv, sg, sv_lance, sv_sabre, dict(oR=(.12, -.27, .74), ax=(.40, -.10, .95), sp=15), {})
_n = [('idle', len(mh.IDLE_PLAY)), ('walk', NW), ('attack', mh.NAT), ('attack2', mh.NAT), ('guard', 4), ('hurt', 2), ('die', ND), ('rot', NR)]; SETS['savar'] = [(a, c, 'spear', None) for a, c in _n]
TWIN['savar'], TIMES['savar'] = {k: v for k, v in TWIN['ghuridlancer'].items() if v != mh.IDLE_PLAY.index(0) + 28 + NW + 2 * mh.NAT}, dict(TIMES['ghuridlancer'])


# ------------------------------------------------------------------ the gun and its crew. A picture: where the gun is, what it does, and for each man (x, y, which way he looks, his pose, what he holds)
OX = dict(size=1.0, stride=1.047, x=.74, y=.365, hitch=(.36, 0, .47)); HEAP = (.02, .98, 0)
STEP = .57      # men beside a slow team take short steps
_c = dict(foot=1, gL=(.06, .085, 0), gR=(-.05, -.085, 0), tL=22, tR=22, dz=.006, vR=(-.4, -1, -.5), vL=(-.4, 1, -.5))
def C_(**k): return P(**{**_c, **k})
def G(**k): return C_(**{**dict(armR=1, oR=(.17, -.20, .70), ax=(.18, -.10, 1), aL=(4, 14, -10), eL=24), **k})      # gunner, linstock upright
def EARS(**k): return C_(**{**dict(armR=1, armL=1, oR=(.085, -.105, .985), oL=(.085, .105, .985), vR=(.1, -1, -.25), vL=(.1, 1, -.25), sp=10, sr=0, head=14, dz=.05, tL=26, tR=26), **k})
def shot_at(**k): return {**dict(x=0, lift=0, roll=0, tip=0, turn=0, spin=0, spun=0, el=2, off=(0, 0, 0), wheels=(None, None), fl=0, rod=('held', (.13, -.25, .0), (-.03, -.02, 1), .82, None)), **k}


g_at, r_at, l_at = (-.62, .78, -72), (.34, -.98, 62), (.40, 1.10, -62)
def crew(g, r, l, gp=g_at, rp=r_at, lp=l_at, li='', **k): return shot_at(gunner=(*gp, g, 'linstock'), rammer=(*rp, r, 'rammer'), loader=(*lp, l, li), **k)
_ram = dict(gL=(.13, .10, 0), gR=(-.12, -.10, 0), tL=10, tR=40, dz=.045)
r_ease, l_ease = C_(sr=-3, hy=10, aL=(4, 14, -10), eL=20), C_(armR=1, armL=1, oR=(.03, -.20, .63), oL=(.03, .20, .63), vR=(-.7, -1, 0), vL=(-.7, 1, 0), sp=2)      # hands on his hips
c_idle = [crew(G(), r_ease, l_ease), crew(G(sp=0, hy=14), C_(sr=-4, hy=-12, sp=5, aL=(4, 14, -10), eL=20, head=4), C_(armR=1, armL=1, oR=(.03, -.20, .63), oL=(.03, .20, .63), vR=(-.7, -1, 0), vL=(-.7, 1, 0), hy=22, sp=0)),
          crew(G(hy=-16, sp=3), C_(sp=6, head=10, armL=1, oL=(.115, -.035, 1.02), vL=(.2, 1, -.6), sr=-3), C_(sp=4, hy=-14, armR=1, armL=1, oR=(.03, -.20, .63), oL=(.03, .20, .63), vR=(-.7, -1, 0), vL=(-.7, 1, 0))),                # wipes his brow
          crew(G(sp=12, head=20, oR=(.16, -.08, .78), ax=(.10, .02, 1), sy=10), C_(sr=-4, hy=6, aL=(4, 14, -10), eL=20, sp=1), C_(sp=44, head=-10, dz=.12, gL=(.10, .11, 0), gR=(-.06, -.11, 0), armR=1, armL=1, oR=(.34, -.10, .30), oL=(.34, .08, .30), tL=30, tR=30))]      # sees to the match; counts the shot
c_guard = [crew(G(sp=6, armL=1, oL=(.22, .02, .84), oR=(.15, -.18, .78), ax=(.62, .10, .75), dz=.02), C_(sp=5, hy=22, dz=.02, armL=1, oL=(.16, -.10, .86)), C_(sp=8, hy=24, dz=.025, aR=(14, 14, -10), eR=40, aL=(10, 14, -10), eL=34)),
           crew(G(sp=8, armL=1, oL=(.22, .02, .84), oR=(.15, -.18, .775), ax=(.66, .10, .72), dz=.026), C_(sp=7, hy=24, dz=.028, armL=1, oL=(.16, -.10, .855)), C_(sp=10, hy=26, dz=.032, aR=(16, 14, -10), eR=42, aL=(12, 14, -10), eL=36))]
def fire(el, x, tip, fl, g, k=0, **kw):      # the two at the muzzle have stepped back and stop their ears
    return crew(g, EARS(sp=10 + k, dz=.05 + .002 * k), EARS(sp=9 + k, dz=.055 + .002 * k), rp=(-.10, -1.08, 40), lp=(.22, 1.22, -50), el=el, x=x, tip=tip, fl=fl, rod=('held', (.02, -.30, 0), (-.05, -.12, 1), None, None), spun=math.degrees(x / .50), **kw)
def touch(**k): return G(**{**dict(sp=13, sy=14, gL=(.14, .08, 0), gR=(-.12, -.09, 0), tR=40, dz=.045, head=-4, oR=(.33, -.10, .80), ax=(.93, .10, -.18), armL=1, oL=(-.02, .16, .62), vL=(-.7, 1, 0)), **k})
def shots(el): return [fire(el, 0, 0, 0, touch(sp=4, sy=2, dz=.02, oR=(.24, -.18, .88), ax=(.75, .10, .55))), fire(el, 0, 0, 0, touch(oR=(.30, -.13, .84), ax=(.92, .10, .05)), 2), fire(el, 0, 0, 2, touch(), 4),
                       fire(el + 1, -.07, -1.5, 1, touch(sp=8, sy=8), 8), fire(el + 7, -.24, -4, 0, touch(sp=-2, sy=-10, hy=14, oR=(.20, -.20, .90), ax=(.60, .05, .75), dz=.03), 12), fire(el + 3, -.34, -1, 0, G(sp=-1, sy=-8, hy=12, oR=(.17, -.20, .80), ax=(.25, -.05, 1)), 6)]
m_at, b_at, X = (.93, -.40, 146), (.80, .46, -128), -.33
g_wait, l_wait = G(hy=26, sp=4), C_(hy=20, sp=5, aR=(10, 14, -10), eR=36, aL=(8, 14, -10), eL=30)
def load(r, rod_, l=l_wait, lp=l_at, li='', rp=m_at, g=g_wait, **k): return crew(g, r, l, rp=rp, lp=lp, li=li, rod=rod_, x=X, el=k.pop('el', 0), spun=math.degrees(X / .50), **k)
def R_(sp, sy, **k): return C_(**{**_ram, **dict(sp=sp, sy=sy, hy=-sy * .5, vR=(-.5, -1, -.4), vL=(-.2, 1, -.6)), **k})
c_load = [load(C_(sp=6, hy=20, gL=(.10, .08, 0), gR=(-.12, -.08, 0), tR=36), ('held', (.18, -.16, .30), (.35, .30, .90), .55, .85), rp=(.66, -.74, 100)),                                                     # 6 comes forward with the sponge
          load(R_(2, -14), ('bore', .06, .78, .42)), load(R_(14, 2), ('bore', .42, .86, .60)), load(R_(28, 16, dz=.07), ('bore', .78, 1.06, .92)),                                        # 7 8 9 in to the bottom
          load(C_(sp=2, hy=-22, sy=-6), ('held', (.12, -.26, 0), (.0, -.05, 1), .85, None), C_(sp=10, armR=1, armL=1, oR=(.23, -.05, .74), oL=(.23, .06, .72), gL=(.10, .08, 0), gR=(-.10, -.08, 0)), (.86, .72, -115), 'shot', rp=(.98, -.60, 130)),      # 10 the ball is brought
          load(C_(sp=5, hy=-24, sy=-6), ('held', (.12, -.26, 0), (.0, -.05, 1), .85, None), C_(sp=18, head=8, armR=1, armL=1, oR=(.335, -.04, .72), oL=(.33, .06, .69), gL=(.13, .08, 0), gR=(-.12, -.08, 0), tR=34, dz=.03), b_at, 'shot', rp=(.98, -.60, 130)),   # 11 and put in
          load(R_(4, -12), ('bore', .10, .80, .44)), load(R_(18, 6), ('bore', .46, .88, .62)), load(R_(33, 20, dz=.085), ('bore', .74, 1.04, .90)),                                      # 12 13 14 rammed home
          crew(G(sp=8, sy=8, hy=6), C_(sp=36, head=-14, dz=.10, gL=(.20, .09, 0), gR=(-.22, -.09, 0), tL=6, tR=30, armR=1, armL=1, oR=(.31, -.12, .74), oL=(.31, .12, .78)), C_(sp=36, head=-14, dz=.10, gR=(.20, -.09, 0), gL=(-.22, .09, 0), tR=6, tL=30, armR=1, armL=1, oR=(.31, -.12, .78), oL=(.31, .12, .74)),
               rp=(-1.02, -.50, 12), lp=(-1.02, .50, -12), gp=(-.95, 1.05, -50), x=-.28, el=0, spun=math.degrees(-.28 / .50), rod=('held', (.10, -.42, .010), (1, .05, .02), None, None)),                                                                          # 15 back to the wheels, and push
          crew(G(sp=8, sy=8, hy=6), C_(sp=40, head=-16, dz=.12, gR=(.20, -.09, 0), gL=(-.24, .09, 0), tR=6, tL=30, armR=1, armL=1, oR=(.32, -.12, .74), oL=(.32, .12, .78)), C_(sp=40, head=-16, dz=.12, gL=(.20, .09, 0), gR=(-.24, -.09, 0), tL=6, tR=30, armR=1, armL=1, oR=(.32, -.12, .78), oL=(.32, .12, .74)),
               rp=(-.84, -.50, 10), lp=(-.84, .50, -10), gp=(-.82, .95, -58), x=-.12, el=1, spun=math.degrees(-.12 / .50), rod=('held', (.04, -.42, .010), (1, .05, .02), None, None))]                                                                              # 16
FIRE = [0, 1, 2, 3, 4, 5, 5, 5]; LOAD = [6, 6, 7, 8, 9, 8, 9, 9, 8, 7, 10, 10, 11, 11, 11, 10, 12, 13, 14, 13, 14, 13, 14, 14, 13, 12, 6, 6, 15, 15, 16, 15, 16, 16]; _g = [('guard', 0)] * 6
def c_walk():
    out = []
    for i, w in enumerate(walk(NW)):
        def man(k, **kw): q = dict(walk(NW)[(i + k) % NW]); q.update(gL=(q['gL'][0] * STEP, .055, q['gL'][2] * .8), gR=(q['gR'][0] * STEP, -.055, q['gR'][2] * .8), dz=.004, sy=q['sy'] * .5, py=q['py'] * .6); q.update(kw); return q
        s = math.sin(4 * math.pi * i / NW); out.append(shot_at(x=-.93, tip=16 + .5 * s, el=6, spun=-120 * i / NW, gunner=(.30, .92, -4, man(0, armR=1, oR=(.20, -.14, .80), ax=(.88, .28, .42), vR=(-.4, -1, -.5), head=0, hy=-10), 'linstock'), rammer=(-.95, -.86, 0, man(3), 'rammer'), loader=(-1.25, .84, 0, man(5), ''), rod=('held', (.36, -.17, .66), (-.86, .02, .50), .22, None)))
    return out
c_hurt = [crew(G(sp=-10, sr=-8, sy=-14, x=-.04, dz=.03, oR=(.10, -.26, .82), ax=(-.10, -.40, 1), armL=1, oL=(.16, .18, 1.06)), C_(sp=16, dz=.10, tL=34, tR=34, armL=1, oL=(.12, -.02, 1.10), vL=(.3, 1, .2), head=16), C_(sp=20, dz=.11, tL=34, tR=34, armR=1, armL=1, oR=(.12, -.05, 1.10), oL=(.13, .07, 1.08), vR=(.3, -1, .2), vL=(.3, 1, .2), head=18), x=-.03, tip=-1.5),
          crew(G(sp=2, sr=-3, sy=-8, dz=.02, oR=(.15, -.21, .74), ax=(.25, -.2, 1)), C_(sp=9, dz=.05, tL=28, tR=28, head=8, armL=1, oL=(.16, -.02, .98), vL=(.3, 1, .2)), C_(sp=11, dz=.06, tL=28, tR=28, head=10, aR=(40, 20, -10), eR=70, aL=(30, 20, -10), eL=60))]
def c_die():
    """The right wheel breaks from the axle, the carriage goes down on that side and the barrel rolls from its bed; the three fall one after the other."""
    out = []; f = _down()
    for i in range(ND):
        t = i / (ND - 1); q = min(1, t * 1.6) ** 1.6; b = max(0, min(1, (t - .30) / .45)); fall_ = lambda k: f[max(0, min(7, round(i * 1.0 - k)))]
        flat = min(1, t * 1.35) ** 1.5; w = (.10 * q, -.34 - .52 * q, .06 * q, -84 * flat, 20 * q, 10 * q)
        s = lambda k, side, hold: C_(**{**dict(sp=-6 - 4 * k, sr=side * 6, dz=.03, x=-.03, head=-12), **hold}) if i < k else P(**{**f[max(0, min(7, i - k + 1 if i < 7 else 7))], 'loose': 1})
        g = s(1, 1, dict(armR=1, oR=(.12, -.24, .80), ax=(.0, -.4, 1))); r = s(2, -1, dict(armL=1, oL=(.14, .05, .86))); l = s(1, 1, dict(armR=1, oR=(.12, -.05, .84)))
        out.append(shot_at(x=-.05 * q, roll=19 * q, tip=1.5 * q, turn=-6 * q, wheels=(None, w), off=(.10 * b, -.16 * b, -.14 * b * b), spin=70 * b, el=2 - 9 * b, gunner=(-.72 - .10 * t, .95 + .12 * t, -72 + 30 * t, g, 'linstock' if i < 1 else ''), rammer=(.42 + .18 * t, -1.15 - .20 * t, 75, r, 'rammer'), loader=(.95 + .10 * t, 1.10 + .10 * t, -160, l, '')))
    return out


_d = c_die(); GUN = dict(idle=[c_idle[k] for k in (0, 0, 1, 1, 0, 2, 0, 3)], walk=c_walk(), guard=[c_guard[k] for k in (0, 1)], hurt=c_hurt, die=_d, rot=[_d[-1]] * NR)
_all = dict(attack=shots(2) + c_load, attack2=shots(13)); _t = dict(attack=FIRE + LOAD + _g, attack2=FIRE + [('attack', k) for k in LOAD] + _g)
for _a, _o in _t.items(): GUN[_a] = [c_guard[k[1]] if isinstance(k, tuple) and k[0] == 'guard' else _all['attack'][k[1]] if isinstance(k, tuple) else _all[_a][k] for k in _o]
SETS['cannon'], TWIN['cannon'], TIMES['cannon'] = played([('idle', '', c_idle, [0, 0, 1, 1, 0, 2, 0, 3]), ('walk', '', GUN['walk'], EIGHT), ('guard', '', c_guard, [0, 1]), ('attack', '', _all['attack'], _t['attack']), ('attack2', '', _all['attack2'], _t['attack2']), ('hurt', '', c_hurt, [0, 1]), ('die', '', _d, EIGHT), ('rot', '', _d, list(range(NR)))], idle=6.4, attack=4.8, attack2=4.8, guard=2.0)
