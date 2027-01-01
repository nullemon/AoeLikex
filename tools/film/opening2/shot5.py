"""New cut of the opening film: near the commander on his elephant. On the stroke he throws his arm at the enemy with the whole body behind it, then the elephant calls.
    python act.py ... first (five short jobs, see there), then    python shot5.py first last width samples folder [step]
Pictures as in scene4.py of The Drum (336..407, stroke 384). EYE=x,y,z:x,y,z  LENS"""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); [os.environ.setdefault(k, v) for k, v in dict(LENS='62', FACING='97', STOP='4', STEP='.34', SUNB='222', SUNH='13', POWER='30', FACE='170', FILL='130', EXPO='-1.25', GRASS='1500').items()]; sys.path.insert(0, _h)
import act; S4 = act.herald()
sys.path.insert(0, os.path.join(_h, '..', 'drum', 'scene45')); import meadow, numpy as np      # this meadow, not the one of scene 2, which has the same name
OF, V3, C, ease = S4.OF, S4.V3, S4.C, S4.ease; ENV = S4.ENV
def eye(t):
    if 'EYE' in os.environ: return [V3(*map(float, q.split(','))) for q in os.environ['EYE'].split(':')]
    q = min(1, max(0, (t - 13.8) / 3.4)); q = q * q * (3 - 2 * q); return V3(3.95 - .25 * q, -3.15 + .15 * q, 4.10 + .03 * q), V3(1.10 - .03 * q, .05, 4.97 - .47 * ease(t, 15.50, 16.10) + .01 * q)
def castle(bpy, at, scale, turn):
    """the enemy's great fort far off, in the place of the old one: palace, towers with courses and the broken rock of fort.py; the country's own haze is laid on it with everything else"""
    sys.path.insert(0, os.path.join(_h, '..', 'men', 'scripts')); import fort
    class Air:
        t = 0.
        def veil(s, *a, **k): pass
    old = set(bpy.data.objects); F = fort.Fort(at, turn, scale, at[2] + 15.); a = Air(); m = F.rock(a); F.palace(a); F.cliffs(m); return set(bpy.data.objects) - old
_fort = S4.LA.fort
def _new(X, Y, Z, x0, x1, *a, **k):
    import bpy
    i = np.where((X[:, 0] >= x0) & (X[:, 0] <= x1))[0]; z = Z[i].max(1); q = i[int(np.argmax(z))]; j = int(np.argmax(Z[q])); P = (float(X[q, j]), float(Y[q, j]), float(Z[q, j])); print('the old fort stood at', P, flush=True)
    o = castle(bpy, (P[0] + ENV('FX', -190.), P[1] + ENV('FY', 0.), P[2] - ENV('FZ', 64.)), ENV('FS', .95), ENV('FT', 200.)); e = bpy.data.objects.new('castle', None); bpy.context.scene.collection.objects.link(e)
    for q in o: q.parent = e
    bpy.context.view_layer.update(); [print('CASTLE', q.name, [[round(f((q.matrix_world @ __import__('mathutils').Vector(c))[i] for c in q.bound_box)) for i in range(3)] for f in (min, max)], flush=True) for q in o]; print('RIDGE', [(round(float(X[i, 0])), round(float(Z[i].max()))) for i in range(0, len(X), 12)], flush=True)
    return e
S4.LA.fort = _new
class Scene(S4.Scene):
    def __init__(s, w, spp):
        super().__init__(w, spp); bpy = s.bpy; old = set(bpy.data.objects); s.b2 = C.bull('bull4b', S4.Stand(period=5.1, stride=1e-6, t0=0., seed=9, heavy=.8), S4.N, 9, (-1.1, .3, 0), S4.K0 / 24, warm=4.); s.e2 = C.Shown(s.b2, s.e.crew.M if hasattr(s.e.crew, 'M') else S4.OD.stuffs(S4.LA.stuffs()), 1, fine=.010, near=False); s.e2.e.location = (ENV('BX', -3.8), ENV('BY', 6.4), 0); s.e2.e.rotation_euler = (0, 0, np.radians(ENV('BR', 7)))
        for o in s.e.ob + s.e2.ob:      # the creases of the hide from so near: finer and not so deep, or it looks like dry mud
            for m in (o.data.materials if o.type == 'MESH' else ()):
                if m and m.node_tree and not m.get('near') and (v := [n for n in m.node_tree.nodes if n.type == 'TEX_VORONOI']):
                    m['near'] = 1
                    for n in v: n.inputs['Scale'].default_value *= ENV('CREASE', 1.6)
                    for n in m.node_tree.nodes:
                        if n.type == 'BUMP': n.inputs['Strength'].default_value *= ENV('DEEP', .5)
        s.cam.data.dof.use_dof = True; s.cam.data.dof.aperture_fstop = ENV('STOP', 2.2)
    def drive(s): super().drive(); S4.HOOK = act.HOOK
    def to(s, pic):
        s.e2.to(pic - S4.K0); super().to(pic); t = pic / 24; OF.rail(s.cam, [OF.look(*(np.array(eye(t + i / 24)) + .004 * np.sin([2.1 * t + i / 11, 1.7 * t + i / 14, 2.6 * t + i / 9]))) for i in (0, 1)]); a, b = eye(t); f = (b - a) / np.linalg.norm(b - a); s.cam.data.dof.focus_distance = float((V3(.05, -.15, 4.75) - a) @ f)
if __name__ == '__main__':
    a, b, w, spp, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(d, exist_ok=True); L = [i for i in range(a, b + 1, st) if not os.path.exists(os.path.join(d, '%04d.png' % (i + 1000)))]
    if L:
        S = Scene(w, spp)
        for i in L: S.draw(i, os.path.join(d, '%04d.png' % (i + 1000)))
