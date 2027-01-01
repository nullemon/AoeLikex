"""The commander's great gesture, the driver with his goad out of the way, and the elephant's trumpet call, for shot5.py. Once each, into a folder of its own (HERO_TMP; the other files of tools/film/drum/scene45/HOW.md are not needed):
    python act.py bull            trunk thinner towards its tip, deeper rings, curled                python act.py cmd4 ; python act.py finish cmd4
    python act.py mah4 ; python act.py finish mah4                                                   POSES=1 python act.py look out.png pictures...   his pose in clay"""
import sys, os, math; _h = os.path.dirname(os.path.abspath(__file__)); DR = os.path.join(_h, '..', 'drum'); sys.path[:0] = [os.path.join(DR, 'scene45'), DR, os.path.join(_h, '..', '..', 'blender')]
import types, numpy as np
def elephant():
    """opening_elephant.py with a finer trunk"""
    if 'opening_elephant' in sys.modules: return
    f = os.path.join(_h, '..', '..', 'blender', 'opening_elephant.py'); s = open(f).read(); n = s
    for a, b in (('TR = lambda t: .220 * (1 - t) ** 1.25 + .058 + .012 * t', 'TR = lambda t: .222 * (1 - t) ** 1.12 + .044 + .006 * t'), ('D_ -= .012 * crease(step', 'D_ -= .019 * crease(step')):
        assert a in n, a; n = n.replace(a, b)
    m = types.ModuleType('opening_elephant'); m.__file__ = f; sys.modules['opening_elephant'] = m; exec(compile(n, f, 'exec'), m.__dict__)
elephant()
HOOK = ((-.30, -.30, 1.04), (-.42, -.34, 1))      # the driver's fist and goad: low at his right side, the iron beside the elephant's ear, never before his face
def men_():
    import cmd1, hero
    from mathutils import Vector, Quaternion
    R, ease = cmd1.R, cmd1.ease; cmd1.HOOK = tuple(Vector(q) for q in HOOK)
    hero.LOOK['cmd4'] = {**hero.LOOK.get('cmd4', {}), 'eyebrows-left-down': .95, 'eyebrows-right-down': .90, 'eye-left-slit': .30, 'eye-right-slit': .24, 'mouth-compression': .30, 'nose-left-dilatation': .55, 'nose-right-dilatation': .55}
    def down(t): lift = -.10 * ease(t, 15.15, 15.55) * (1 - ease(t, 15.60, 15.78)); q = min(1, max(0, (t - 15.62) / .38)); q = q ** 2.2 * (1.6 - .6 * q); return lift + q + (.045 * math.exp(-6 * (t - 16.)) * math.sin(19 * (t - 16.)) if t > 16. else 0)
    def take(P, L, t):
        """he gathers himself, then throws arm, shoulder and chest towards the enemy; head up, eyes ahead"""
        X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); q = down(t); br = math.sin(2 * math.pi * t / 3.4); b = ease(t, 15.52, 15.98); up = 1 - min(max(q, 0), 1)
        for o in P.p: o.matrix_basis.identity()
        for n, f in (('spine05', .22), ('spine04', .22), ('spine03', .22), ('spine02', .20), ('spine01', .14)): P.axis(n, X, (-7 + 28 * b + .7 * br) * f); P.axis(n, Z, (-15 + 41 * b) * f); P.axis(n, Y, (6 - 9 * b) * f)
        for n, f in (('neck01', .25), ('neck02', .25), ('head', .5)): P.axis(n, X, (3 - 21 * b - .4 * br) * f); P.axis(n, Z, (-6 - 24 * b + 1.2 * math.sin(.8 * t)) * f); P.axis(n, Y, 3 * b * f)
        P.axis('clavicle.R', Y, 5 + 22 * up); P.axis('shoulder01.R', Y, 14 * up); P.axis('clavicle.R', Z, 13 * b); cmd1.pose.up(); s = P.head('upperarm01.R'); a = 96 - 99 * q; d = Vector((-.22 * up - .05, -math.cos(R(a)), math.sin(R(a)))).normalized(); r = .520 + .020 * (1 - up); w = s + d * r
        pn = Vector((math.cos(R(cmd1.PALM)) * up + .78 * (1 - up), -math.sin(R(cmd1.PALM)) * up, -.62 * (1 - up) - .10)).normalized(); miss = P.limb('upperarm01.R', 'lowerarm01.R', 'wrist.R', w, s + d * .3 + Vector((-.6, .25, -.35))); P.hand('R', d + Vector((.02, 0, .10 * (1 - up))), pn)
        for f, c in ((2, (-7, -11, -8)), (3, (-5, -11, -8)), (4, (-5, -10, -8)), (5, (-4, -9, -7))): P.curl('R', f, c, {2: 1, 3: 0, 4: 0, 5: -2}[f])
        M = P.head('spine05'); t_ = Vector((.235, -.115, 1.025)); P.limb('upperarm01.L', 'lowerarm01.L', 'wrist.L', t_ + Vector((.012, .03, .0)) * b, (.75, .75, 1.15)); P.hand('L', (-.55, -.45, -.60), (-.35, .85, -.2)); [P.curl('L', f, (34, 40, 22)) for f in (2, 3, 4, 5)]; cmd1.pose.up(); return miss
    cmd1.take = take; return cmd1, hero
def herald():
    import scene4 as S4; ease, V3 = S4.ease, S4.V3; Old = S4.Herald
    class Call(Old):
        def trunk_goal(s, H, t):
            P0 = S4.EL.Bull.trunk_goal(s, H, t); q = ease(t, 15.88, 16.52) - .10 * ease(t, 15.70, 15.95) * (1 - ease(t, 15.95, 16.15)); c = ease(t, 16.0, 16.66)
            if abs(q) < 1e-3: return P0
            d = np.diff(P0, axis=0); L = np.linalg.norm(d, axis=1); F = H[:3, 0]; Zu = V3(0, 0, 1); A0 = np.degrees(np.unwrap(np.arctan2(d @ F, -(d @ Zu)))); u = (np.arange(len(L)) + .5) / len(L); k = [0, .16, .34, .54, .72, .86, 1.]; goal = np.interp(u, k, [76, 112, 146, 168, 180, 186, 190]) * (1 - c) + np.interp(u, k, [78, 118, 158, 182, 178, 124, 30]) * c + (3 * math.sin(2.3 * t) + 1.6 * math.sin(17 * t) * c) * u; A = np.radians(A0 * (1 - q) + goal * q); side = (d @ H[:3, 1]) * (1 - .8 * max(q, 0)); f = np.sqrt(np.maximum(L ** 2 - side ** 2, 0)); st = np.outer(np.sin(A) * f, F) - np.outer(np.cos(A) * f, Zu) + np.outer(side, H[:3, 1]); return np.r_[P0[:1], P0[0] + np.cumsum(st, 0)]
    S4.Herald = Call; return S4
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'bull': S4 = herald(); print(len(S4.make_bull().rec)); C = S4.C; C.bull('bull4b', S4.Stand(period=5.1, stride=1e-6, t0=0., seed=9, heavy=.8), S4.N, 9, (-1.1, .3, 0), S4.K0 / 24, warm=4.)
    elif w == 'finish': c, h = men_(); h.finish(sys.argv[2])
    elif w == 'look':
        import bpy; from PIL import Image; c, h = men_(); import common, mh, body, pose; common.reset(); v = mh.shape(**c.men.MEN['cmd4']['shape']); bo, L = body.make(v, common.plain('clay', (.45, .3, .22))); arm, W = body.armature(v); body.bind(bo, arm, W); P = pose.Poser(arm); common.testlight(); T = [int(x) for x in sys.argv[3:]]; A = Image.new('RGB', (420 * len(T), 1040))
        for i, n in enumerate(T):
            c.take(P, L, n / 24)
            for j, e in enumerate(((2.3, -2.9, 1.3), (-2.9, -.6, 1.5))): n_ = 'look%d%d.png' % (i, j); p = common.TMP + n_; common.shot(n_, e, (0, -.15, 1.35) if j == 0 else tuple(P.head('finger3-1.R')), 62, (420, 520), spp=8); A.paste(Image.open(p).convert('RGB'), (i * 420, j * 520)); os.remove(p)
        A.save(sys.argv[2])
    else:
        c, h = men_(); c.WHO = w
        if w == 'mah4': sys.argv = ['cmd1.py', 'mah4']
        import inspect; q = inspect.getsource(c.main).replace("wd.field.strength = 1.3", "wd.field.strength = 12.").replace("math.radians(-25)", "math.radians(-62)"); assert '12.' in q and '-62' in q; exec(q, c.__dict__)      # the morning wind takes coat and sash
        c.main()
