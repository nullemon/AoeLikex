"""Scene 4 of "The Drum", 0:14 to 0:17, second making: the commander on his elephant against the morning, in the land of scenes 3 and 11. He throws his arm towards the enemy on the stroke at 16.0 s, then the elephant calls.
    python scene4b.py first last width samples folder [step]
Pictures 324..419 (film 336..407). File number = picture + 1000; a picture that exists is not drawn again. PART=x0,x1,y0,y1  EYE=x,y,z:x,y,z  LENS  EXPO  ARMY=0  HERO=0
Once before: tools/film/opening2/python scene4b.py bull; scene45/commander2.py, driver2.py, thin.py, host.py: HOW-4-5.md. scene4.py is the library below it and is used by the opening film as well: not changed here."""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); [os.environ.setdefault(k, v) for k, v in dict(LENS='41', FACING='97', STOP='5.6', STEP='.34', FACE='40', FILL='40', EYES='42', SUNB='232', SUNH='9').items()]
sys.path[:0] = [os.path.join(_h, 'scene45'), os.path.join(_h, '..', 'opening2')]
import head2, meadow, act; S4 = act.herald(); import land45 as L; from land45 import *
OF, V3, C, ease, ENV = S4.OF, S4.V3, S4.C, S4.ease, S4.ENV; CASTLE = (ENV('CX', -430.), ENV('CY', 745.), ENV('CT', 50.))
def eye(t):
    if 'EYE' in os.environ: return [V3(*map(float, q.split(','))) for q in os.environ['EYE'].split(':')]
    q = near(t); return V3(5.45 - .30 * q, -5.45 + .35 * q, 2.80 + .02 * q), V3(1.32, .02, 3.68 - .06 * q)      # from the side: all of the elephant's head with eye, ear and trunk, the commander above it
def near(t): q = min(1, max(0, (t - 13.95) / 2.25)); return .92 * q * q * (3 - 2 * q) + .08 * min(1, max(0, (t - 13.5) / 4))      # one move: from the elephant's brow, hand up, in to him; near when the arm flies
ROUND = ENV('ROUND', 2.)      # the land was laid out for an eye farther to the side: all of it goes round with the eye
def gone(x, y): c, q = math.cos(R(ROUND)), math.sin(R(ROUND)); return 4.6 + (x - 4.6) * c - (y + 3.) * q, -3. + (x - 4.6) * q + (y + 3.) * c
class Call(S4.Herald):
    """the call of a beast of four tons: as the hand falls the trunk begins slowly at its root and unrolls over some twenty pictures, the tip last; it still curls at the cut. One ear flaps once in the long wait."""
    def trunk_goal(s, H, t):
        P0 = S4.EL.Bull.trunk_goal(s, H, t); d = np.diff(P0, axis=0); n = np.linalg.norm(d, axis=1); u = (np.arange(len(n)) + .5) / len(n); up = lambda x, a, b: (lambda q: q * q * q * (q * (6 * q - 15) + 10))(np.clip((x - a) / (b - a), 0, 1)); x = np.clip((t - .10 * u - 15.28) / 1.74, 0, 1); q = .55 * x * x * (3 - 2 * x) + .45 * x ** 1.5 * (2.5 - 1.5 * x); c = up(t, 16.45, 17.45)
        if np.abs(q).max() < 1e-3: return P0
        F = H[:3, 0]; Zu = V3(0, 0, 1); A0 = np.degrees(np.unwrap(np.arctan2(d @ F, -(d @ Zu)))); k = [0, .16, .34, .54, .72, .86, 1.]; goal = np.interp(u, k, [76, 110, 142, 160, 166, 160, 150]) * (1 - c) + np.interp(u, k, [78, 118, 158, 182, 178, 124, 30]) * c + 2.5 * math.sin(2.3 * t) * u; A = np.radians(A0 * (1 - q) + goal * q); side = (d @ H[:3, 1]) * (1 - .8 * np.maximum(q, 0)); f = np.sqrt(np.maximum(n ** 2 - side ** 2, 0)); st = np.outer(np.sin(A) * f, F) - np.outer(np.cos(A) * f, Zu) + np.outer(side, H[:3, 1]); return np.r_[P0[:1], P0[0] + np.cumsum(st, 0)]
    def bones(s, t, dt, sub):
        if not hasattr(s, 'ear0'): s.ear0 = [e[1].copy() for e in s.ears]
        for j, (c, P, sd) in enumerate(s.ears):
            x = t - (14.62 if sd < 0 else 14.70); w = R(34) * (math.sin(math.pi * min(1, max(0, x / .62))) ** 2 - .28 * math.sin(math.pi * min(1, max(0, (x - .50) / .55))) ** 2); Q = s.ear0[j]; E = Q.reshape(S4.EL.EU, S4.EL.EV, 3)[:, 0]; a = E[-1] - E[0]; a = a / np.linalg.norm(a); a = a if a[2] > 0 else -a; v = Q - E[0]; w = -w * sd; s.ears[j] = (c, E[0] + v * math.cos(w) + np.cross(a, v) * math.sin(w) + np.outer(v @ a, a) * (1 - math.cos(w)), sd)
        return super().bones(t, dt, sub)
S4.Herald = Call
def breeze(man):
    """the morning wind in the hem of his coat: it lifts behind him and runs round the folds; what lies before his legs moves little"""
    K = man.D['skirt'].astype(float); z = K[0][:, 2]; h = np.clip((z.max() - z) / (z.max() - z.min()), 0, 1) ** 2.2; c = K[0][:, :2].mean(0)
    for k in range(len(K)):
        t = (man.first + k) / 24; v = K[k][:, :2] - c; r = np.linalg.norm(v, axis=1) + 1e-6; n = v / r[:, None]; a = np.arctan2(v[:, 1], v[:, 0]); back = np.clip(.35 + .65 * n[:, 1], .1, 1); gust = .62 + .38 * math.sin(1.05 * t + .8) + .2 * math.sin(2.7 * t); K[k][:, 1] += h * back * (.050 * gust); w = h * back * (.016 * np.sin(5.2 * t - 3 * a + 2.5 * z) + .010 * np.sin(8.3 * t + 5 * a)); K[k][:, :2] += n * np.maximum(w + .010 * h * back, 0)[:, None]; K[k][:, 2] += h * back * .010 * gust
    man.D['skirt'] = K.astype('f')
class Nothing:
    """stands where the old land stood while the old scene is built"""
    def __init__(s, *a, **k): pass
    def high(s, x, y): return 0. * np.asarray(x)
    def go(s, *a): pass
    def settle(s, *a): pass
def groves():
    P = [(-17, 88, 7, 3, dict(neem=2, babul=1), .95), (2, 84, 7, 3, dict(palash=2, babul=1), .95), (-118, 118, 13, 5, dict(banyan=1, neem=2), 1.1), (-34, 150, 11, 6, dict(mango=2, palmyra=3), 1.), (-158, 160, 15, 8, dict(neem=2, palmyra=2, mango=1), 1.05), (-172, 190, 15, 7, dict(banyan=1, mango=2), 1.1), (-40, 300, 20, 12, dict(neem=2, mango=2, palmyra=2), 1.1), (-275, 300, 24, 12, dict(neem=2, palmyra=3, banyan=1), 1.1), (-300, 360, 24, 12, dict(mango=2, neem=1), 1.1), (-120, 470, 30, 18, dict(neem=2, mango=2, palmyra=1), 1.1), (-420, 520, 34, 18, dict(neem=2, palmyra=2), 1.1), (30, 120, 10, 4, dict(neem=1, palash=1), 1.)]
    return [(*gone(g[0], g[1]), *g[2:]) for g in P]
class Scene(S4.Scene):
    def __init__(s, w, spp):
        old = meadow.Meadow, OF.country, S4.Waiter; meadow.Meadow, OF.country = Nothing, lambda *a, **k: None; Soft = L.soft(S4.OA)
        class Waiter(S4.Waiter):
            def __init__(q, i): q.f = Soft.dress(Soft(i + 20, 0., 0., 1e-4), i); q.f.T_ = 3.1 + .23 * i; q.f.how = ('upright', 'upright', 'slant')[i % 3]
        S4.Waiter = Waiter
        import hero; hero.BLINK['cmd4'] = (353,)      # never just after the throw
        try: super().__init__(w, spp)
        finally: meadow.Meadow, OF.country, S4.Waiter = old
        bpy = s.bpy; old = set(bpy.data.objects); head2.cloth(s.e.T, OF); [setattr(o, 'parent', s.e.e) for o in set(bpy.data.objects) - old]
        [o.modifiers.remove(m) for o in s.e.ob for m in list(o.modifiers) if m.type == 'SUBSURF' and o.name.startswith('hide')]; L.tame(s.e.ob); s.cam.data.dof.use_dof = True; s.cam.data.dof.aperture_fstop = ENV('STOP', 4.)
        for o in bpy.data.objects: o.hide_render |= o.name.startswith('baldric')      # the strap on their chests looked like a branch
        s.air = air = field.Air(sunway(*S4.SUN), foot=.4, mist=ENV('MIST', .0060), high=3.4, far=ENV('FAR', 1500.), start=9., disc=0., mid=(.47, .45, .47), top=(.17, .24, .37), low=(.84, .58, .40), cloud=.8, glow=1.5); G = s.gr = Land(4, (-9., 12.), CASTLE, wind=(-1.4, .4, 0))
        G.build(air, S4.K0 / 24, (4., -8.), groves(), lambda x, y: (y > 3.2) & (np.abs(x + .9 * y) < 80 + 1. * y), ((6, 70, 1.6, 0), (70, 210, .55, 1), (210, 560, .07, 2)), view=(math.pi - .8, math.pi + 1.3), ranges=125., rocks=.4)
        if os.environ.get('ARMY', '1') == '1':      # more companies farther round
            r = np.random.default_rng(5)
            for y in np.r_[np.arange(10, 30, 1.6), np.arange(33, 66, 2.4)]:
                for x in np.arange(-34 - 1.5 * y, -11.5 - .45 * y, 1.2):
                    if r.random() < .12 or ground.noise(x, y, 14, 77) < .36: continue
                    o = bpy.data.objects.new('man', None); o.instance_type = 'COLLECTION'; o.instance_collection = s.kinds[r.integers(9)][1]; s.s.collection.objects.link(o); s.inst.append(o); k = r.uniform(.96, 1.05); o.location = (x + r.normal(0, .16), y + r.normal(0, .2), 0); o.rotation_euler = (0, 0, r.normal(0, .06)); o.scale = (k, k, k)
            s.front(Soft)
        for o in s.inst: o.location.z = float(G.high(o.location.x, o.location.y))
        if s.man: breeze(s.man)
        s.ranks = None
        if os.environ.get('ARMY', '1') == '1':
            s.ranks = H = L.Ranks(air, 0.); r = np.random.default_rng(12); E = eye(16.)[0]; at = lambda b, d: (E[0] + d * math.cos(R(b)), E[1] + d * math.sin(R(b)))
            for i, (b, d) in enumerate((b_ + 1, d_) for b_, d_ in ((148.5, 36), (139, 58), (122.5, 44), (111.5, 62), (130, 86), (117, 98), (152, 90))): x, y = at(b, d); H.put('bull%d' % (i % 2), 31 * i, x, y, float(G.high(x, y)) - .03, 90 + r.normal(0, 7), r.uniform(.95, 1.08))
            big = [tuple(q) for q in H.spots]
            for b, d, n in ((146, 46, 7), (128, 66, 9), (112, 78, 8), (137, 104, 10)):
                for i in range(n): x, y = at(b + r.normal(0, 2.2), d + r.normal(0, 5)); q = int(r.integers(0, 6)); ok = all(math.hypot(x - u, y - v) > 2.6 for u, v in H.spots); ok and H.put('horse%d' % q, 13 * q + 66 * (i % 2), x, y, float(G.high(x, y)) - .02, 90 + r.normal(0, 9), r.uniform(.95, 1.05))
            for o in list(s.inst):
                if any(math.hypot(o.location.x - u, o.location.y - v) < (3.4 if (u, v) in big else 1.5) for u, v in H.spots): s.inst.remove(o); bpy.data.objects.remove(o)
        L.banks(air, [(*gone(a, b), *c) for a, b, *c in ((-28, 62, .2, 130, 5., .34), (-60, 130, .8, 260, 9, .42), (-130, 260, 1.6, 520, 14, .50), (-260, 520, 2.6, 900, 22, .60))], 14., 3)
        for o in bpy.data.objects:
            if o.name.startswith('wisp'): o.rotation_euler = (0, 0, R(ENV('WTURN', 38)))      # square to the eye
        air.veil(list(bpy.data.materials)); L.light(s, air, OF, S4.SUN, ENV('POWER', 7.5), (1, .68, .38), ENV('EXPO', 0.)); 
        from mathutils import Matrix; l = bpy.data.lights.new('eyes', 'AREA'); l.energy, l.color, l.size = ENV('EYES', 26.), (1, .80, .56), .7; o = bpy.data.objects.new('eyes', l); s.s.collection.objects.link(o); o.matrix_world = Matrix(OF.look((2.3, -1.3, 4.05), (.05, -.15, 4.72)).tolist()); o.visible_glossy = o.visible_camera = False      # the bright land before him, from below into his eyes
        print('land built', flush=True)
    def front(s, Soft):
        """the nearest rows: coats with sleeves in white, red and saffron; every man of his own height, looking his own way"""
        bpy = s.bpy; r = np.random.default_rng(21); new = []; M = S4.OD.stuffs(S4.LA.stuffs()); HEAD = ('head', 'eyes', 'moustache', 'beard', 'helmet', 'mail', 'turban', 'tail', 'hair')
        class Front(S4.Waiter):
            def __init__(q, i):
                q.f = Soft.dress(Soft(i + 31, 0., 0., 1e-4), i); q.f.T_ = 3.2 + .21 * i; q.f.how = ('upright', 'slant', 'upright')[i % 3]; q.turn = (-34, 14, 26, -12, 42, -4, -24, 20)[i]; q.ph = 1.7 * i; c0 = np.array(((.62, .56, .46), (.34, .040, .026), (.60, .27, .045), (.55, .50, .42), (.29, .032, .040), (.58, .22, .035), (.64, .60, .52), (.40, .060, .030))[i]); P = q.f.m.parts
                for k, p_ in enumerate(P):
                    V, c = p_[1], np.array(p_[5], float)
                    if p_[0] in ('tunic', 'coat_'): g = c.mean(1, keepdims=True); c = c0 * np.clip(g / np.median(g), .55, 1.35)
                    elif p_[0] == 'body': y = np.abs(V[:, 1]); m = (L.sm(.13, .15, y) * L.sm(.462, .452, y) * (V[:, 2] > 1.))[:, None]; c = c * (1 - m) + c0 * (.86 + .14 * np.sin(y * 90))[:, None] * m      # sleeves to the wrist
                    else: continue
                    P[k] = (*p_[:5], c, *p_[6:])
                q.hd = [k for k, d in enumerate(q.f.static()) if d['name'] in HEAD]
            def at(q, k):
                a = [np.asarray(v, float) for v in super().at(k)]; w = R(q.turn + 5 * math.sin(.9 * k / 24 + q.ph)); c, n = math.cos(w), math.sin(w); m = a[q.hd[0]].mean(0)
                for j in q.hd: v = a[j] - m; a[j] = np.stack([v[:, 0] * c - v[:, 1] * n, v[:, 0] * n + v[:, 1] * c, v[:, 2]], 1) + m
                return a
        for i in range(8):
            old = set(bpy.data.objects); T_ = S4.LA.Troupe(Front(i), M, 'front%d' % i); q = bpy.data.collections.new('front%d' % i); [(q.objects.link(o), s.s.collection.objects.unlink(o)) for o in set(bpy.data.objects) - old]; new.append((T_, q))
        s.kinds += new; last = -1
        for o in sorted((o for o in s.inst if o.location.y < 16.5 or r.random() < .45 * (o.location.y < 27)), key=lambda o: (round(o.location.y / 1.5), o.location.x)):
            j = int(r.integers(8)); j = (j + 3) % 8 if j == last else j; last = j; o.instance_collection = new[j][1]; k = r.uniform(.90, 1.07); o.scale = (k, k, k); o.rotation_euler = (0, 0, r.normal(0, .16)); o.location.x += r.normal(0, .16)
    def drive(s): super().drive(); S4.HOOK = act.HOOK
    def to(s, pic):
        if s.ranks: s.ranks.go(pic - S4.K0)
        super().to(pic); t = pic / 24; s.cam.data.lens = ENV('LENS', 38.) + 1.5 * near(t); OF.rail(s.cam, [OF.look(*(np.array(eye(t + i / 24)) + .004 * np.sin([2.1 * t + i / 11, 1.7 * t + i / 14, 2.6 * t + i / 9]))) for i in (0, 1)]); a, b = eye(t); f = (b - a) / np.linalg.norm(b - a); s.cam.data.dof.focus_distance = float((V3(.05, -.15, 4.75) - a) @ f); L.spare(s)
if __name__ == '__main__': print(len(S4.make_bull().rec)) if sys.argv[1:] == ['bull'] else L.film(Scene)      # python scene4b.py bull: the elephant, once
