"""Scene 5 of "The Drum", 0:17 to 0:22, second making: the charge through the land of scenes 3 and 11. The camera runs low beside the young rider; on the stroke at 19.0 s his blade goes up.
    python scene5b.py first last width samples folder [step]
Pictures 396..539 (film 408..527). File number = picture + 1000; a picture that exists is not drawn again. Switches as in scene5.py (PART, HERO=0, ARMY=0, STRANDS, EYE, LENS, FILL, EXPO) and GRASS=n.
Once before: the jobs of scene45/HOW.md for scene 5 (HOW-4-5.md). scene5.py is the library below it and is used by the opening film as well: not changed here."""
import sys, os, types, math; _h = os.path.dirname(os.path.abspath(__file__)); [os.environ.setdefault(k, v) for k, v in dict(LENS='30', FUR='120000', STRANDS='.55', FILL='42', SUNB='186', SUNH='7.5').items()]
sys.path[:0] = [os.path.join(_h, 'scene45'), _h]
import meadow, ride2, seat as ST; import scene5 as S5; import land45 as L; from land45 import *      # ride2 before scene5: it changes gallop and sword
from seat import move, rot
_f = os.path.join(_h, 'scene45', 'horse5.py'); _s = open(_f).read()
for _a, _b in (('c = .30 + .10 * math.sin(2 * math.pi * q / .5 + e) + .16 * math.sin(1.7 * q + 2 * e)', 'c = 1. + .05 * math.sin(2 * math.pi * q / .5 + e)'), ("rot('x', -22 * c) @ turn(ax, e * 46 * c)", "rot('x', -56 * c) @ turn(ax, e * 14 * c)"),
               ('S = [s.skin(B) for B in A];', 'S = [s.skin(B) for B in A]; S[1] = (S[0][0] + (S[1][0] - S[0][0]) * (1 - .75 * np.clip(s.D["hd"], 0, 1))[:, None], S[1][1]);'), ("O.rail(o, [B['head'] @ HM @ m @ np.linalg.inv(HM) @ X for B, m in zip(A, r)])", "q = [B['head'] @ HM @ m @ np.linalg.inv(HM) @ X for B, m in zip(A, r)]; O.rail(o, [q[0], q[0] + .25 * (q[1] - q[0])])")): assert _a in _s, _a; _s = _s.replace(_a, _b)      # ears laid back, as in opening2/shot6.py; a quarter of the shutter for the head, so that eye and bridle stay sharp
horse5 = types.ModuleType('horse5'); horse5.__file__ = _f; sys.modules['horse5'] = horse5; exec(compile(_s, _f, 'exec'), horse5.__dict__)
OF, V3, C, OA, ENV = S5.OF, S5.V3, S5.C, S5.OA, S5.ENV; V_ = ST.GAIT.v
# a wall of horses: two ranks close behind him and a third; they keep his speed (he goes at 9 m/s, scene5.py reckons with 8)
PLACE = {0: (-2.75, 1.75), 1: (2.55, 2.05), 4: (-5.7, 2.15), 2: (-4.2, 3.35), 3: (-.75, 3.15), 5: (1.55, 3.75), 6: (4.9, 3.45), 7: (-2.3, 4.75)}
S5.RIDERS = [(r[0], PLACE[r[0]][0] + (V_ - 8) * 2.5, PLACE[r[0]][1], r[3], r[4] + V_ - 8, r[5], r[6], {**r[7], 'high': r[7].get('high', 0) - 9}, {**r[8], 'lean': r[8].get('lean', 0) + 7}, r[9]) for r in S5.RIDERS]
S5.BULLS = [(7.5, 8.6, .76, 2.30), (15.5, 11.8, .80, 2.36), (25., 15.5, .72, 2.22)]
def eye(t):
    """low in the grass beside him; he draws level with us"""
    q = (t + .5) / 6; q = q * q * (3 - 2 * q) * .5 + q * .5; return V3(2.05 - .95 * q, -3.55 + .10 * q, .58 + .10 * q), V3(.50 - .08 * q, 0, 1.54 + .20 * S5.ease(t, .75, 1.65))
S5.eye = eye
def groves():
    return [(-112, 38, 9, 5, dict(neem=2, babul=1), 1.05), (-44, 92, 8, 4, dict(neem=1, palash=2), 1.), (-8, 78, 9, 5, dict(banyan=1, neem=1), 1.), (26, 60, 6, 3, dict(babul=2, palash=1), 1.), (52, 84, 9, 5, dict(mango=2, neem=1), 1.), (84, 70, 8, 4, dict(neem=2, palash=1), 1.), (-210, 62, 16, 7, dict(mango=2, neem=2), 1.1), (-92, 150, 12, 8, dict(palmyra=4, mango=1), 1.), (18, 140, 12, 7, dict(palmyra=3, neem=1), 1.), (76, 150, 14, 8, dict(banyan=1, mango=2), 1.05), (126, 130, 12, 6, dict(palmyra=2, neem=2), 1.), (-150, 210, 20, 11, dict(neem=2, mango=2), 1.1), (-30, 230, 18, 11, dict(neem=2, palmyra=2), 1.1), (60, 270, 20, 11, dict(mango=2, neem=2), 1.1), (190, 250, 20, 10, dict(neem=2, palmyra=2), 1.1), (-120, 380, 28, 16, dict(neem=2, palmyra=2), 1.1), (110, 420, 28, 16, dict(neem=2, mango=2), 1.1), (-10, 520, 34, 18, dict(neem=2, mango=1), 1.1), (300, 440, 28, 14, dict(mango=2, palmyra=1), 1.1)]
class Scene(S5.Scene):
    def __init__(s, w, spp):
        Soft = L.soft(OA); old = S5.Runner
        class Runner(old):
            def __init__(q, i): super().__init__(i); Soft.dress(q.f, i)
        S5.Runner = Runner
        try: super().__init__(w, spp)
        finally: S5.Runner = old
        [o.modifiers.remove(m) for o in s.bpy.data.objects if not o.name.startswith('fin_') for m in list(o.modifiers) if m.type == 'SUBSURF']; mats = list(s.bpy.data.materials); s.air.veil(mats); L.light(s, s.air, OF, S5.SUN, ENV('POWER', 7.5), (1, .68, .38), ENV('EXPO', .2)); print('land built', flush=True)
        if s.hero: s.ears()
    def ears(s):
        """shorter than they were made, and apart, as in scene 3"""
        H = horse5.H2; z = np.diag([.77, .77, .77, 1.])
        for i, (o, X, e) in enumerate(s.h.head):
            if e: b0 = V3(*H.hp(.012, .052, e * .030)); s.h.head[i] = (o, horse5.HM @ move(b0) @ rot('y', e * 11) @ z @ move(-b0) @ np.linalg.inv(horse5.HM) @ X, e)
        j = horse5.HO.J.index('loin')
        def low(f):
            """the saddle's horn and the edge of its pad stay under his coat"""
            def g(Ms):
                P = np.array(f(Ms), float); M = Ms[j]; q = (P - M[:3, 3]) @ np.linalg.inv(M[:3, :3]).T; k = L.sm(.10, .20, q[:, 0]) * L.sm(.52, .44, q[:, 0]) * (np.abs(q[:, 1]) < .30); top = 1.50 - .10 * np.clip(np.abs(q[:, 1]) / .2, 0, 1.5) ** 2; q[:, 2] -= k * np.maximum(q[:, 2] - top, 0) * .92; return q @ M[:3, :3].T + M[:3, 3]
            return g
        s.h.tack = [(low(f), m) for f, m in s.h.tack]
    def to(s, pic): super().to(pic); L.spare(s)
    def land(s):
        tr = [0.] + [q[2] for q in S5.RIDERS] + [q[1] + d for q in S5.BULLS for d in (-.35, .35)]; s.air = air = field.Air(sunway(*S5.SUN), foot=.2, mist=ENV('MIST', .0062), high=3.0, far=ENV('FAR', 1500.), start=7., disc=0., mid=(.47, .45, .47), top=(.17, .24, .37), low=(.84, .58, .40), cloud=.8, glow=1.5); G = s.gr = Land(5, (-.8, 20.), None, lanes=tr, eye=-3.5, box=(-44, 62, -5.4, 26), fore=.06)
        G.build(air, 17., (16., -26.), groves(), lambda x, y: (y > 20) & (np.abs(x - 14) < 75 + .9 * y), ((30, 100, 1.5, 0), (100, 240, .55, 1), (240, 620, .07, 2)), rocks=.35, each=1, near=110, view=(math.pi - .9, math.pi + 1.5))
        print('moving tufts', G.near(air, int(ENV('GRASS', 16000)), 17., whip=(-1.95, -.75, .34))); L.banks(air, [(8, 52, .3, 190, 4.6, .30), (20, 110, 1., 330, 8, .40), (0, 230, 2., 620, 13, .50), (40, 480, 3., 1200, 22, .60)], 17., 5)
if __name__ == '__main__':
    if sys.argv[1:2] == ['prep']: S5.hero_rider() if sys.argv[2] == 'hair' else S5.crowd_rider(int(sys.argv[2]), dressed=False)      # python scene5b.py prep hair; ... prep 0 .. prep 7: flying manes and tails, once
    else: L.film(Scene)
