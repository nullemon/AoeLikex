"""Scene 4 of "The Drum", 0:14 to 0:17, second making: the commander on his elephant against the morning, in the land of scenes 3 and 11. He throws his arm towards the enemy on the stroke at 16.0 s, then the elephant calls.
    python scene4b.py first last width samples folder [step]
Pictures 324..419 (film 336..407). File number = picture + 1000; a picture that exists is not drawn again. PART=x0,x1,y0,y1  EYE=x,y,z:x,y,z  LENS  EXPO  ARMY=0  HERO=0
Once before: tools/film/opening2/act.py bull, cmd4, finish cmd4, and scene45/driver2.py, thin.py, host.py: HOW-4-5.md. scene4.py is the library below it and is used by the opening film as well: not changed here."""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); [os.environ.setdefault(k, v) for k, v in dict(LENS='40', FACING='97', STOP='4', STEP='.34', FACE='95', FILL='75', SUNB='196', SUNH='7.5').items()]
sys.path[:0] = [os.path.join(_h, 'scene45'), os.path.join(_h, '..', 'opening2')]
import meadow, act; S4 = act.herald(); import land45 as L; from land45 import *
OF, V3, C, ease, ENV = S4.OF, S4.V3, S4.C, S4.ease, S4.ENV; CASTLE = (ENV('CX', -536.), ENV('CY', 714.), ENV('CT', 57.))
def eye(t):
    if 'EYE' in os.environ: return [V3(*map(float, q.split(','))) for q in os.environ['EYE'].split(':')]
    q = min(1, max(0, (t - 13.6) / 3.8)); q = q * q * (3 - 2 * q); return V3(5.15 - .42 * q, -4.20 + .26 * q, 2.62 + .07 * q), V3(1.34 - .04 * q, .10, 3.66 + .05 * q + .20 * (1 - ease(t, 15.55, 16.5)))
class Nothing:
    """stands where the old land stood while the old scene is built"""
    def __init__(s, *a, **k): pass
    def high(s, x, y): return 0. * np.asarray(x)
    def go(s, *a): pass
    def settle(s, *a): pass
def groves():
    P = [(-30, 84, 7, 3, dict(neem=2, babul=1), .95), (-6, 84, 7, 3, dict(palash=2, babul=1), .95), (-118, 118, 13, 5, dict(banyan=1, neem=2), 1.1), (-34, 150, 11, 6, dict(mango=2, palmyra=3), 1.), (-96, 205, 16, 9, dict(neem=2, palmyra=2, mango=1), 1.05), (-172, 190, 15, 7, dict(banyan=1, mango=2), 1.1), (-40, 300, 20, 12, dict(neem=2, mango=2, palmyra=2), 1.1), (-190, 330, 24, 14, dict(neem=2, palmyra=3, banyan=1), 1.1), (-300, 360, 24, 12, dict(mango=2, neem=1), 1.1), (-120, 470, 30, 18, dict(neem=2, mango=2, palmyra=1), 1.1), (-420, 520, 34, 18, dict(neem=2, palmyra=2), 1.1), (30, 120, 10, 4, dict(neem=1, palash=1), 1.)]
    return P
class Scene(S4.Scene):
    def __init__(s, w, spp):
        old = meadow.Meadow, OF.country, S4.Waiter; meadow.Meadow, OF.country = Nothing, lambda *a, **k: None; Soft = L.soft(S4.OA)
        class Waiter(S4.Waiter):
            def __init__(q, i): q.f = Soft.dress(Soft(i + 20, 0., 0., 1e-4), i); q.f.T_ = 3.1 + .23 * i; q.f.how = ('upright', 'upright', 'slant')[i % 3]
        S4.Waiter = Waiter
        try: super().__init__(w, spp)
        finally: meadow.Meadow, OF.country, S4.Waiter = old
        bpy = s.bpy
        [o.modifiers.remove(m) for o in s.e.ob for m in list(o.modifiers) if m.type == 'SUBSURF' and o.name.startswith('hide')]; L.tame(s.e.ob); s.cam.data.dof.use_dof = True; s.cam.data.dof.aperture_fstop = ENV('STOP', 4.)
        s.air = air = field.Air(sunway(*S4.SUN), foot=.4, mist=ENV('MIST', .0060), high=3.4, far=ENV('FAR', 1500.), start=9., disc=0., mid=(.47, .45, .47), top=(.17, .24, .37), low=(.84, .58, .40), cloud=.8, glow=1.5); G = s.gr = Land(4, (-9., 12.), CASTLE, wind=(-1.4, .4, 0))
        G.build(air, S4.K0 / 24, (4., -8.), groves(), lambda x, y: (y > 6) & (np.abs(x + .55 * y) < 60 + .8 * y), ((6, 70, 1.6, 0), (70, 210, .55, 1), (210, 560, .07, 2)), view=(math.pi - 1.0, math.pi + .75), rocks=.4)
        for o in s.inst: o.location.z = float(G.high(o.location.x, o.location.y))
        s.ranks = None
        if os.environ.get('ARMY', '1') == '1':
            s.ranks = H = L.Ranks(air, 0.); r = np.random.default_rng(12); E = eye(16.)[0]; at = lambda b, d: (E[0] + d * math.cos(R(b)), E[1] + d * math.sin(R(b)))
            for i, (b, d) in enumerate(((148.5, 36), (139, 58), (122.5, 44), (111.5, 62), (130, 86), (117, 98), (152, 90))): x, y = at(b, d); H.put('bull%d' % (i % 2), 31 * i, x, y, float(G.high(x, y)) - .03, 90 + r.normal(0, 7), r.uniform(.95, 1.08))
            big = [tuple(q) for q in H.spots]
            for b, d, n in ((144, 46, 7), (126, 66, 9), (114, 78, 8), (135, 104, 10)):
                for i in range(n): x, y = at(b + r.normal(0, 2.2), d + r.normal(0, 5)); q = int(r.integers(0, 6)); ok = all(math.hypot(x - u, y - v) > 2.6 for u, v in H.spots); ok and H.put('horse%d' % q, 13 * q + 66 * (i % 2), x, y, float(G.high(x, y)) - .02, 90 + r.normal(0, 9), r.uniform(.95, 1.05))
            for o in list(s.inst):
                if any(math.hypot(o.location.x - u, o.location.y - v) < (3.4 if (u, v) in big else 1.5) for u, v in H.spots): s.inst.remove(o); bpy.data.objects.remove(o)
        L.banks(air, [(-28, 62, .2, 130, 5., .34), (-60, 130, .8, 260, 9, .42), (-130, 260, 1.6, 520, 14, .50), (-260, 520, 2.6, 900, 22, .60)], 14., 3)
        for o in bpy.data.objects:
            if o.name.startswith('wisp'): o.rotation_euler = (0, 0, R(ENV('WTURN', 40)))      # square to the eye
        air.veil(list(bpy.data.materials)); L.light(s, air, OF, S4.SUN, ENV('POWER', 7.5), (1, .68, .38), ENV('EXPO', 0.)); print('land built', flush=True)
    def drive(s): super().drive(); S4.HOOK = act.HOOK
    def to(s, pic):
        if s.ranks: s.ranks.go(pic - S4.K0)
        super().to(pic); t = pic / 24; OF.rail(s.cam, [OF.look(*(np.array(eye(t + i / 24)) + .004 * np.sin([2.1 * t + i / 11, 1.7 * t + i / 14, 2.6 * t + i / 9]))) for i in (0, 1)]); a, b = eye(t); f = (b - a) / np.linalg.norm(b - a); s.cam.data.dof.focus_distance = float((V3(.05, -.15, 4.75) - a) @ f); L.spare(s)
if __name__ == '__main__': L.film(Scene)
