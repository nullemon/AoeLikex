"""Scene 5 of "The Drum", 0:17 to 0:22, second making: the charge through the land of scenes 3 and 11. The camera runs low beside the young rider; on the stroke at 19.0 s his blade goes up.
    python scene5b.py first last width samples folder [step]
Pictures 396..539 (film 408..527). File number = picture + 1000; a picture that exists is not drawn again. Switches as in scene5.py (PART, HERO=0, ARMY=0, STRANDS, EYE, LENS, FILL, EXPO) and GRASS=n.
Once before: the jobs of scene45/HOW.md for scene 5 (HOW-4-5.md). scene5.py is the library below it and is used by the opening film as well: not changed here."""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); [os.environ.setdefault(k, v) for k, v in dict(FILL='16', SUNB='186', SUNH='7.5').items()]
sys.path.insert(0, os.path.join(_h, 'scene45'))
import meadow, scene5 as S5; import land45 as L; from land45 import *
OF, V3, C, OA, ENV = S5.OF, S5.V3, S5.C, S5.OA, S5.ENV; CASTLE = (ENV('CX', -672.), ENV('CY', 464.), ENV('CT', 76.))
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
        mats = list(s.bpy.data.materials); s.air.veil(mats); L.light(s, s.air, OF, S5.SUN, ENV('POWER', 7.5), (1, .68, .38), ENV('EXPO', 0.)); print('land built', flush=True)
        if s.hero: s.ears()
    def ears(s): pass
    def land(s):
        tr = [0.] + [q[2] for q in S5.RIDERS] + [q[1] + d for q in S5.BULLS for d in (-.35, .35)]; s.air = air = field.Air(sunway(*S5.SUN), foot=.2, mist=ENV('MIST', .0062), high=3.0, far=ENV('FAR', 1500.), start=7., disc=0., mid=(.46, .42, .43), top=(.17, .22, .34)); G = s.gr = Land(5, (-.8, 20.), CASTLE, lanes=tr, eye=-2.8, box=(-44, 58, -4.6, 26), fore=.10)
        G.build(air, 17., (16., -26.), groves(), lambda x, y: (y > 20) & (np.abs(x - 14) < 75 + .9 * y), ((30, 100, 1.5, 0), (100, 240, .55, 1), (240, 620, .07, 2)), rocks=.35, near=110, view=(math.pi - .9, math.pi + 1.5))
        print('moving tufts', G.near(air, int(ENV('GRASS', 15000)), 17.)); L.banks(air, [(8, 52, .3, 190, 4.6, .30), (20, 110, 1., 330, 8, .40), (0, 230, 2., 620, 13, .50), (40, 480, 3., 1200, 22, .60)], 17., 5)
if __name__ == '__main__': L.film(Scene)
