"""Scene 4 of "The Drum", 0:14 to 0:17, second making: the commander on his elephant against the morning, in the land of scenes 3 and 11. He throws his arm towards the enemy on the stroke at 16.0 s, then the elephant calls.
    python scene4b.py first last width samples folder [step]
Pictures 324..419 (film 336..407). File number = picture + 1000; a picture that exists is not drawn again. PART=x0,x1,y0,y1  EYE=x,y,z:x,y,z  LENS  EXPO  ARMY=0  HERO=0  SECOND=0
Once before: tools/film/opening2/act.py bull, cmd4, finish cmd4, mah4, finish mah4, into HERO_TMP (HOW-4-5.md). scene4.py is the library below it and is used by the opening film as well: not changed here."""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); [os.environ.setdefault(k, v) for k, v in dict(LENS='46', FACING='97', STOP='4', STEP='.34', FACE='60', FILL='70', SUNB='196', SUNH='7.5').items()]
sys.path[:0] = [os.path.join(_h, 'scene45'), os.path.join(_h, '..', 'opening2')]
import meadow, act; S4 = act.herald(); import land45 as L; from land45 import *
OF, V3, C, ease, ENV = S4.OF, S4.V3, S4.C, S4.ease, S4.ENV; CASTLE = (ENV('CX', -395.), ENV('CY', 800.), ENV('CT', 46.))
def eye(t):
    if 'EYE' in os.environ: return [V3(*map(float, q.split(','))) for q in os.environ['EYE'].split(':')]
    q = min(1, max(0, (t - 13.6) / 3.8)); q = q * q * (3 - 2 * q); return V3(5.15 - .42 * q, -4.20 + .26 * q, 2.62 + .07 * q), V3(1.38 - .04 * q, .10, 3.62 + .05 * q)
class Nothing:
    """stands where the old land stood while the old scene is built"""
    def __init__(s, *a, **k): pass
    def high(s, x, y): return 0. * np.asarray(x)
    def go(s, *a): pass
    def settle(s, *a): pass
def groves():
    P = [(-48, 92, 8, 4, dict(neem=2, babul=1), 1.0), (-16, 84, 7, 3, dict(palash=2, babul=1), .95), (-118, 118, 13, 5, dict(banyan=1, neem=2), 1.1), (-34, 150, 11, 6, dict(mango=2, palmyra=3), 1.), (-96, 205, 16, 9, dict(neem=2, palmyra=2, mango=1), 1.05), (-172, 190, 15, 7, dict(banyan=1, mango=2), 1.1), (-60, 300, 20, 12, dict(neem=2, mango=2, palmyra=2), 1.1), (-190, 330, 24, 14, dict(neem=2, palmyra=3, banyan=1), 1.1), (-300, 360, 24, 12, dict(mango=2, neem=1), 1.1), (-120, 470, 30, 18, dict(neem=2, mango=2, palmyra=1), 1.1), (-420, 520, 34, 18, dict(neem=2, palmyra=2), 1.1), (30, 120, 10, 4, dict(neem=1, palash=1), 1.)]
    return P
class Scene(S4.Scene):
    def __init__(s, w, spp):
        old = meadow.Meadow, OF.country, S4.Waiter; meadow.Meadow, OF.country = Nothing, lambda *a, **k: None; Soft = L.soft(S4.OA)
        class Waiter(S4.Waiter):
            def __init__(q, i): q.f = Soft.dress(Soft(i + 20, 0., 0., 1e-4), i); q.f.T_ = 3.1 + .23 * i; q.f.how = ('upright', 'upright', 'slant')[i % 3]
        S4.Waiter = Waiter
        try: super().__init__(w, spp)
        finally: meadow.Meadow, OF.country, S4.Waiter = old
        bpy = s.bpy; s.two = ENV('SECOND', 1) == 1
        if s.two: s.b2 = C.bull('bull4b', S4.Stand(period=5.1, stride=1e-6, t0=0., seed=9, heavy=.8), S4.N, 9, (-1.1, .3, 0), S4.K0 / 24, warm=4.); s.e2 = C.Shown(s.b2, S4.OD.stuffs(S4.LA.stuffs()), 1, fine=.010, near=False); s.e2.e.location = (ENV('BX', -5.2), ENV('BY', 8.2), 0); s.e2.e.rotation_euler = (0, 0, np.radians(ENV('BR', 7)))
        L.tame(s.e.ob + (s.e2.ob if s.two else [])); s.cam.data.dof.use_dof = True; s.cam.data.dof.aperture_fstop = ENV('STOP', 4.)
        s.air = air = field.Air(sunway(*S4.SUN), foot=.4, mist=ENV('MIST', .0060), high=3.4, far=ENV('FAR', 1500.), start=9., disc=0., mid=(.46, .42, .43), top=(.17, .22, .34)); G = s.gr = Land(4, (-9., 12.), CASTLE, wind=(-1.4, .4, 0))
        G.build(air, S4.K0 / 24, (4., -8.), groves(), lambda x, y: (y > 6) & (np.abs(x + .55 * y) < 60 + .8 * y), ((6, 70, 1.6, 0), (70, 210, .55, 1), (210, 560, .07, 2)), view=(math.pi - 1.0, math.pi + .75), rocks=.4)
        for o in s.inst: o.location.z = float(G.high(o.location.x, o.location.y))
        if s.two: s.e2.e.location.z = float(G.high(s.e2.e.location.x, s.e2.e.location.y))
        L.banks(air, [(-28, 62, .2, 130, 5., .34), (-60, 130, .8, 260, 9, .42), (-130, 260, 1.6, 520, 14, .50), (-260, 520, 2.6, 900, 22, .60)], 14., 3)
        for o in bpy.data.objects:
            if o.name.startswith('wisp'): o.rotation_euler = (0, 0, R(ENV('WTURN', 40)))      # square to the eye
        air.veil(list(bpy.data.materials)); L.light(s, air, OF, S4.SUN, ENV('POWER', 7.5), (1, .68, .38), ENV('EXPO', 0.)); print('land built', flush=True)
    def drive(s): super().drive(); S4.HOOK = act.HOOK
    def to(s, pic):
        if s.two: s.e2.to(pic - S4.K0)
        super().to(pic); t = pic / 24; OF.rail(s.cam, [OF.look(*(np.array(eye(t + i / 24)) + .004 * np.sin([2.1 * t + i / 11, 1.7 * t + i / 14, 2.6 * t + i / 9]))) for i in (0, 1)]); a, b = eye(t); f = (b - a) / np.linalg.norm(b - a); s.cam.data.dof.focus_distance = float((V3(.05, -.15, 4.75) - a) @ f)
if __name__ == '__main__': L.film(Scene)
