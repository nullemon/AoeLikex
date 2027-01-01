"""Scene 4 of "The Drum", 0:14 to 0:17: the commander on his elephant, from the side against the low sun. His arm comes down on the stroke at 16.0 s; then the elephant lifts its trunk.
    python scene4.py first last width samples folder [step]
Pictures 324..419 of the film (12 more before and after 336..407). File number = picture + 1000; a picture that exists is not drawn again. PART=x0,x1,y0,y1 a part only; HERO=0 without the commander,
ARMY=0 without the army; BLUR=0 no shutter; HERO_GPU=0 the processor only. What must be made once before: scene45/HOW.md."""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene45'))
ENV = lambda k, d: float(os.environ.get(k, d)); K0 = 323; N = 100
import crowd as C, seat as ST; from seat import *; from crowd import OF, OA, LA, OD, OC, EL; sys.path.insert(0, ST.S2)
SUN = (ENV('SUNB', 132.), ENV('SUNH', 9.))


class Stand(EL.Walk):
    """The elephant waits: all feet stay where they are, the weight goes slowly from side to side, the breath lifts the back."""
    def foot(s, leg, t):
        rest = (EL.FORE if leg[0] == 'F' else EL.HIND)[3]; sd = 1 if leg[1] == 'L' else -1; ahead = {'HL': .16, 'FL': -.05, 'HR': -.10, 'FR': .12}[leg]; return V3(rest[0] + ahead, sd * (rest[1] - .02), 0), 0., .9, -1
class Herald(EL.Bull):
    """and lifts its trunk when the arm has come down"""
    def __init__(s, *a):
        super().__init__(*a); q = np.linspace(0, 1, EL.NT + 1); s.trunk.hold(np.arange(EL.NT + 1), 150 * (1 - q) ** 2 + 85, 0); s.trunk.lag = 0 * q + 15; s.trunk.pin([0])      # he carries it with strength
    def trunk_goal(s, H, t):
        P0 = super().trunk_goal(H, t); q = ease(t, 15.96, 16.72); a = -.12 * ease(t, 15.75, 16.02) * (1 - ease(t, 16.02, 16.2)); q = q + a
        if abs(q) < 1e-3: return P0
        d = np.diff(P0, axis=0); L = np.linalg.norm(d, axis=1); F = H[:3, 0]; Zu = V3(0, 0, 1); A0 = np.degrees(np.unwrap(np.arctan2(d @ F, -(d @ Zu)))); u = (np.arange(len(L)) + .5) / len(L); goal = np.interp(u, [0, .18, .45, .72, 1.], [62, 104, 146, 172, 214]) + 5 * math.sin(2.3 * t) * u; A = np.radians(A0 * (1 - q) + goal * q); side = (d @ H[:3, 1]) * (1 - .8 * max(q, 0)); f = np.sqrt(np.maximum(L ** 2 - side ** 2, 0)); st = np.outer(np.sin(A) * f, F) - np.outer(np.cos(A) * f, Zu) + np.outer(side, H[:3, 1]); return np.r_[P0[:1], P0[0] + np.cumsum(st, 0)]
def make_bull():
    w = Stand(period=4.6, stride=1e-6, t0=0., seed=3, heavy=.8); b = C.bull('bull4', w, N, 3, (-1.1, .3, 0), K0 / 24, Herald, 4.); return b


class Seat(OA.Howdah):
    """the seat without its old crew: room for the commander; the driver is a man of the same making (cmd1.py mah4)"""
    def static(s): a = super().static(); n = sum(len(m.parts) for m in s.men); t = len(a) - len(s.T.p); s.keep = [i for i in range(n, len(a)) if i >= t and not (s.T.p[i - t][2] in ('spear', 'st1', 'st-1', 'ankus') or s.T.p[i - t][0]['name'] in ('bowl', 'skin', 'lace'))]; return [a[i] for i in s.keep]
    def at(s, k): a = super().at(k); return [a[i] for i in s.keep]


class Waiter:
    """a spearman who stands in his row; only his weight moves"""
    def __init__(s, i): s.f = OA.Foot(i + 20, 0., 0., 1e-4); s.f.T_ = 3.1 + .23 * i
    def static(s): return s.f.static()
    def at(s, k): return s.f.at(k)


class Scene:
    def __init__(s, w, spp):
        import bpy; os.environ.setdefault('WARM', '9200'); s.bpy = bpy; t0 = time.time(); OF.W, OF.H, OF.SAMPLES, OF.BLUR = w, round(w * 9 / 32) * 2, spp, ENV('BLUR', 1) == 1; s.s, s.cam = OF.scene(sun=SUN, exposure=ENV('EXPO', -1.15), clouds=.9, cloudseed=11., power=ENV('POWER', 24.)); C.warm(bpy, ((1.50, .87, .45), (1.12, .92, .77))); import common; c = s.s.cycles; c.device = 'GPU' if common.GPU and common.gpu() else 'CPU'; c.max_bounces, c.diffuse_bounces, c.transparent_max_bounces, c.volume_biased, c.volume_step_rate = 5, 2, 14, True, 1.6; s.s.render.motion_blur_shutter = .4; s.s.cycles_curves.shape = 'RIBBONS'; s.s.cycles_curves.subdivisions = 2; s.cam.data.lens = ENV('LENS', 43.); s.cam.data.dof.use_dof = True; s.cam.data.dof.aperture_fstop = 3.2; M = OD.stuffs(LA.stuffs())
        s.b = make_bull(); old = OA.Howdah; OA.Howdah = Seat; s.e = C.Shown(s.b, M, 0, fine=.0065); OA.Howdah = old; s.seat = s.e.crew.e; s.man = None; s.inst = []; s.kinds = []; g = np.random.RandomState(8)
        if os.environ.get('HERO', '1') == '1': import hero; s.man = hero.Man(OF, 'cmd4'); s.drv = hero.Man(OF, 'mah4'); s.drive()
        if os.environ.get('ARMY', '1') == '1':
            for i in range(9):
                old = set(bpy.data.objects); T_ = LA.Troupe(Waiter(i), M, 'wait%d' % i); q = bpy.data.collections.new('wait%d' % i); [(q.objects.link(o), s.s.collection.objects.unlink(o)) for o in set(bpy.data.objects) - old]; s.kinds.append((T_, q))
            for y in np.r_[np.arange(9, 24, 1.5), np.arange(27, 60, 2.2)]:
                for x in np.arange(-10 - .45 * y, 12 + .35 * y, 1.15):
                    o = bpy.data.objects.new('man', None); o.instance_type = 'COLLECTION'; o.instance_collection = s.kinds[g.randint(9)][1]; s.s.collection.objects.link(o); s.inst.append(o); o.location = (x + g.normal() * .14, y + g.normal() * .18, 0); o.rotation_euler = (0, 0, g.normal() * .06); k = g.uniform(.96, 1.05); o.scale = (k, k, k)
        import meadow; OF.height = lambda x, y: 0 * np.asarray(x, float); G = [(-34, 44, 'nnk'), (-24, 58, 'kdb'), (-14, 40, 'nkb'), (-5, 66, 'nnd'), (4, 47, 'kb'), (-44, 70, 'nnkd'), (14, 60, 'ddk'), (24, 44, 'nk')]
        s.gr = meadow.Meadow((-4., 8.), (-34, 24, -7, 40), [], int(ENV('GRASS', 5000)), wind=(-1.4, .4, 0), groves=G, bushes=[(-9, 7.6, .9), (6.5, 7.2, .8), (-16, 8.2, 1.), (11, 8., .9)], fore=.1)
        for o in s.inst: o.location.z = float(s.gr.high(o.location.x, o.location.y))
        old = set(bpy.data.objects); OF.country(LA, SUN, np.array((1.5, -7.)), clear=16., palms=6, wide=10.); far = sorted((o for o in set(bpy.data.objects) - old if o.name.startswith('hill')), key=lambda o: max(o.dimensions)); [bpy.data.objects.remove(o) for o in far[1:]]
        e = bpy.data.objects.new('land', None); s.s.collection.objects.link(e); e.rotation_euler = (0, 0, R(18))
        for o in set(bpy.data.objects) - old - {e}:
            if o.parent is None and not (o.active_material and any('VOLUME' in n_.type for n_ in o.active_material.node_tree.nodes)): o.parent = e
        s.gr.settle(set(bpy.data.objects) - old - {e})
        for nm, w_, col, size, at, to in (('fill', ENV('FILL', 170.), (1, .80, .60), 3.2, (4.2, -5.2, 3.4), (.3, 0, 4.2)), ('face', ENV('FACE', 120.), (1, .82, .62), .9, (2.6, -1.9, 4.9), (-.05, -.1, 4.72))):      # what the bright land in front of them throws back
            l = bpy.data.lights.new(nm, 'AREA'); l.energy, l.color, l.size = w_, col, size; o = bpy.data.objects.new(nm, l); s.s.collection.objects.link(o); from mathutils import Matrix; o.matrix_world = Matrix(OF.look(at, to).tolist()); o.visible_glossy = o.visible_camera = False
        print('built', round(time.time() - t0), 's', flush=True)
    def drive(s):
        """the goad for the driver's fist; the skirt of his coat is cut short, he sits on it"""
        import bmesh, gun, common; bpy = s.bpy; global HOOK; HOOK = ((-.13, -.36, 1.20), (-.12, -.30, 1)); ir, wo = gun.iron('goad', .3, (.22, .21, .20)), common.plain('goadwood', (.10, .045, .02), .5); s.goad = [gun.tube('shaft4', [(0, 0, -.20), (0, 0, .30)], [.0125, .0115], wo, 16), gun.tube('point4', [(0, 0, .29), (0, 0, .32), (0, 0, .36), (0, 0, .44)], [.0135, .0135, .012, .0008], ir, 16), gun.tube('hook4', [(0, 0, .335), (.025, 0, .350), (.055, 0, .345), (.072, 0, .318), (.070, 0, .285)], [.0075, .0075, .0068, .005, .0008], ir, 12)]
    def to(s, pic):
        k = pic - K0; t = pic / 24; s.gr.go(t); C.ahead([s.e.crew] + [T for T, _ in s.kinds], k); s.e.to(k); [T.to(k) for T, _ in s.kinds]; P = move((float(os.environ.get('STEP', -.10)), -.06, .150)) @ rot('z', float(os.environ.get('FACING', 114)))
        if s.man: s.man.to(pic, [s.seat.M[k + i] @ P for i in (0, 1)])
        if s.man:
            Q = [s.b.rec[k + i]['B'][s.b.J.index('neck')] @ move((1.10, 0, 2.69 - .90)) @ rot('z', 90) @ move((0, .02, 0)) for i in (0, 1)]; s.drv.to(pic, Q); g, d = np.array(HOOK[0]), np.array(HOOK[1]); d = d / np.linalg.norm(d); x = np.cross((1., 0, 0), d); x /= np.linalg.norm(x); G = np.eye(4); G[:3, 0], G[:3, 1], G[:3, 2], G[:3, 3] = x, np.cross(d, x), d, g; [OF.rail(o, [q @ G for q in Q]) for o in s.goad]
        def eye(t): q = min(1, max(0, (t - 13.2) / 4.8)); q = q ** 2.2 * (1.9 - .9 * q); return V3(4.75 - 1.10 * q, -6.55 + 1.75 * q, 2.35 + .14 * q), V3(.98 + .12 * q, 0, 3.74 - .06 * q)
        OF.rail(s.cam, [OF.look(*eye(t + i / 24)) for i in (0, 1)]); a, b = eye(t); f = (b - a) / np.linalg.norm(b - a); s.cam.data.dof.focus_distance = float((V3(.0, -.15, 4.6) - a) @ f)
    def draw(s, pic, out):
        bpy = s.bpy; t0 = time.time(); s.to(pic); t1 = time.time(); r = s.s.render
        if os.environ.get('PART'): r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, os.environ['PART'].split(','))
        C.stats(bpy); s.s.frame_set(1); s.s.cycles.seed = pic; r.filepath = out + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(out + '.part.png', out); print('PICTURE', pic, 'moved', round(t1 - t0, 1), 'drawn', round(time.time() - t1, 1), 's; Cycles holds', C.PEAK[0], 'MB', flush=True)


if __name__ == '__main__':
    if len(sys.argv) < 6: sys.exit(__doc__)
    a, b, w, spp, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(d, exist_ok=True); L = [i for i in range(a, b + 1, st) if not os.path.exists(os.path.join(d, '%04d.png' % (i + 1000)))]
    if L:
        S = Scene(w, spp)
        for i in L: S.draw(i, os.path.join(d, '%04d.png' % (i + 1000)))
