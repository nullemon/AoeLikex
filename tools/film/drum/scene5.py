"""Scene 5 of "The Drum", 0:17 to 0:22: the charge. The camera runs low beside the young rider; behind him riders, three elephants, spearmen. On the stroke at 19.0 s his blade goes up.
    python scene5.py first last width samples folder [step]
Pictures 396..539 of the film (12 more before and after 408..527). File number = picture + 1000; a picture that exists is not drawn again. PART=x0,x1,y0,y1 draws a part only; HERO=0 leaves the young
rider out, ARMY=0 the others; STRANDS thins hair; BLUR=0 no shutter; HERO_GPU=0 the processor only. What must be made once before: scene45/HOW.md."""
import sys, os, math, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene45'))
os.environ.setdefault('WARM', '9200'); ENV = lambda k, d: float(os.environ.get(k, d)); K0 = 396; N = 152
import crowd as C, seat as ST; from seat import *; from crowd import OF, OA, LA, OD, OC; sys.path.insert(0, ST.S2)
SUN = (ENV('SUNB', 186.), ENV('SUNH', 7.))
# the others: coat, place beside the hero in the middle of the scene, stride, speed, phase, leading leg, the horse's way, the man's way, dress
RIDERS = [(0, -3.4, 1.5, .489, 8.10, .35, 'L', dict(nod=1.2, high=-3, rock=1.1), dict(lean=6, twist=-7, fore=-.52, side=.22), 0), (1, -.8, 4.1, .512, 7.92, .72, 'R', dict(nod=.8, high=5), dict(lean=-5, twist=5, fore=-.15, side=.10), 1), (2, -4.4, 4.7, .474, 8.05, .10, 'L', dict(nod=1.1), dict(lean=3, twist=9, fore=.32, side=.12), 2),
          (3, -1.7, 7.4, .505, 8.12, .55, 'R', dict(nod=1.3, high=-5), dict(lean=9, twist=-4, rise=1.4, fore=-.2), 3), (4, -7.4, 3.2, .496, 7.95, .86, 'R', dict(high=4), dict(lean=2, twist=-10, fore=.15, side=.2), 4), (5, -5.4, 8.5, .520, 8.00, .22, 'L', dict(nod=.9, high=7), dict(lean=5, twist=3, fore=.28), 5), (6, -9.4, 6.8, .483, 8.10, .47, 'L', dict(nod=1.2), dict(lean=-2, twist=8, fore=-.2), 6), (7, -3.6, 11.6, .508, 7.90, .05, 'R', dict(), dict(lean=4, fore=.2), 7)]
BULLS = [(2.6, 10.2, .76, 2.30), (9.5, 13.4, .80, 2.36), (19., 17.5, .72, 2.22)]      # place beside the hero at the start, stride


def crowd_rider(i, dressed=True): sd, x, y, T, v, ph, lead, way, man, dr = RIDERS[i]; mid = 3.; return C.rider(sd, 8. * (mid - .5) + x - v * mid, y, T, v, ph, lead, way, man, dr, N + 4, fine=(.009 if y < 4 else .012) if dressed else None)
def crowd_bull(i): x, y, T, L = BULLS[i]; return C.bull('bull5_%d' % i, C.Fast(period=T, stride=L, t0=-.31 * i, seed=i + 1, heavy=1.), 156, i + 1, (-2.6, .5, 0))
def hero_rider():
    """the horse of the young rider with its flying hair, moved by the very same gallop as his body"""
    import opening_horse as HO
    class Same:
        def __getattr__(q, k): return getattr(GAIT, k)
        def pose(q, t): return GAIT.pose(t - .5)
    old = HO.Canter; HO.Canter = lambda *a, **k: Same(); f = os.path.join(C.TMP, 'hair5.npz'); kept = np.load(f)['hair'].astype(float) if os.path.exists(f) else None; r = OA.Rider(3, 0, 0, .5, 4., cache=OF.CAST, n=N + 4, wind=OC.Wind((-1., .5, 0), .35, 47), kept=kept); HO.Canter = old
    if kept is None: np.savez_compressed(f + '.part.npz', hair=np.array([np.concatenate(h) for h in r.hair], np.float32)); os.replace(f + '.part.npz', f)
    return r


class Field(OF.Grass):
    """Grass that the wind combs and that gives way where a horse has just gone through."""
    def go(s, t, tracks):
        """tracks: (x, y) of every horse now"""
        from mathutils import Matrix
        P = s.at[:, :3]; w = .5 * s.wind(P + [0, 0, .3], t) + .5 * s.wind(P + [0, 0, .3], t - .25); l = np.linalg.norm(w[:, :2], axis=1); an = np.minimum(.016 * l ** 1.5, .6)[:, None] * w[:, :2] / (l[:, None] + 1e-6)
        for x, y in tracks: d = x + .7 - P[:, 0]; sd = P[:, 1] - y; k = np.exp(-(sd / .42) ** 2) * np.clip(d / .5, 0, 1) * np.exp(-np.maximum(d - .8, 0) / 5.) ; an = an + np.c_[.55 * k, .75 * k * np.sign(sd) * np.exp(-np.abs(sd) / .5)]
        m = np.linalg.norm(an, axis=1); m2 = np.minimum(m, 1.25); ax = np.c_[-an[:, 1], an[:, 0]] / (m[:, None] + 1e-9); c, q = np.cos(m2), np.sin(m2); ca, sa = np.cos(s.at[:, 3]), np.sin(s.at[:, 3]); k = s.at[:, 4]; x, y = ax.T; z = 0 * x
        Rm = np.stack([np.stack([c + x * x * (1 - c), x * y * (1 - c), y * q], -1), np.stack([x * y * (1 - c), c + y * y * (1 - c), -x * q], -1), np.stack([-y * q, x * q, c], -1)], 1); Rz = np.stack([np.stack([ca, -sa, z], -1), np.stack([sa, ca, z], -1), np.stack([z, z, z + 1], -1)], 1); M = np.zeros((len(k), 4, 4)); M[:, :3, :3] = (Rm @ Rz) * k[:, None, None]; M[:, :3, 3] = P; M[:, 3, 3] = 1
        for o, m_ in zip(s.o, M): o.matrix_world = Matrix(m_.tolist())


def eye(t):
    """one sure movement: he slowly draws level with us"""
    q = (t + .5) / 6; q = q * q * (3 - 2 * q) * .6 + q * .4; at = V3(2.95 - .95 * q, -2.85 + .10 * q, .88 + .14 * q); to = V3(.42 - .12 * q, 0, 1.70 + .20 * ease(t, 1.1, 2.1) + .04 * q); return at, to

def view(t): return [V3(*map(float, q.split(','))) for q in os.environ['EYE'].split(':')] if 'EYE' in os.environ else eye(t)      # EYE=x,y,z:x,y,z beside the horse, for a close look


class Runner:
    """one spearman at the run, kept as a member of the crowd"""
    def __init__(s, i): s.f = OA.Foot(i + 3, 0., 0., 3.5); s.f.T_ = .66 + .012 * i
    def static(s): return s.f.static()
    def at(s, k): return [np.asarray(p, float) - [3.5 * k / 24, 0, 0] for p in s.f.at(k)]


class Scene:
    def __init__(s, w, spp):
        import bpy; from mathutils import Matrix
        OF.W, OF.H, OF.SAMPLES, OF.BLUR = w, round(w * 9 / 32) * 2, spp, ENV('BLUR', 1) == 1; s.bpy = bpy; t0 = time.time(); s.s, s.cam = OF.scene(sun=SUN, exposure=ENV('EXPO', -.35), clouds=.8, cloudseed=5., power=ENV('POWER', 24.)); c = s.s.cycles; c.max_bounces, c.diffuse_bounces, c.transparent_max_bounces, c.volume_biased, c.volume_step_rate = 5, 2, 14, True, 1.6; s.s.render.motion_blur_shutter = .36; s.s.cycles_curves.shape = 'RIBBONS'; s.s.cycles_curves.subdivisions = 2
        C.warm(bpy, ((1.45, .92, .52), (1.10, .93, .80))); import common; c.device = 'GPU' if common.GPU and common.gpu() else 'CPU'; s.cam.data.lens = ENV('LENS', 28.5); s.cam.data.dof.use_dof = True; s.cam.data.dof.aperture_fstop = 3.6; M = s.M = OD.stuffs(LA.stuffs()); s.on = os.environ.get('ARMY', '1') == '1'; 
        s.R = []; s.inst = []
        if s.on:
            for q in range(len(RIDERS)): r = crowd_rider(q); s.R.append((LA.Troupe(r, M, 'rider%d' % q), r))
            s.B = []
            for i, (x, y, T, L) in enumerate(BULLS): b = crowd_bull(i); q = C.Shown(b, M, i, fine=.011, near=False); q.e.location = (x - 4., y, 0); s.B.append(q)
            col = bpy.data.collections.new('runners'); g = np.random.RandomState(4); kinds = []
            for i in range(9):
                old = set(bpy.data.objects); T_ = LA.Troupe(Runner(i), M, 'run%d' % i); q = bpy.data.collections.new('run%d' % i); [(q.objects.link(o), s.s.collection.objects.unlink(o)) for o in set(bpy.data.objects) - old]; kinds.append((T_, q))
            s.run = kinds; pl = [(g.uniform(-26, 30), y + g.normal() * .3) for y in np.r_[np.repeat([10.6, 12., 15.4, 19.6, 21.2, 23, 25, 27.5, 30, 33], 13)]]
            for x, y in pl:
                if any(abs(y - b[1]) < 1.7 and abs(x + 4 - b[0]) < 5.5 for b in BULLS): continue
                o = bpy.data.objects.new('man', None); o.instance_type = 'COLLECTION'; o.instance_collection = kinds[g.randint(9)][1]; s.s.collection.objects.link(o); o.rotation_euler = (0, 0, g.normal() * .05); s.inst.append((o, x, y))
        s.land(); s.hero = None
        if os.environ.get('HERO', '1') == '1':
            import horse5, hero
            r = hero_rider()
            old = set(bpy.data.objects); s.h = horse5.Horse(r, M, OF, ENV('STRANDS', 1)); s.man = hero.Man(OF) if os.environ.get('MAN', '1') == '1' else None; s.hero = bpy.data.objects.new('hero', None); s.s.collection.objects.link(s.hero); s.things()
            for o in set(bpy.data.objects) - old:
                if o is not s.hero and o.parent is None: o.parent = s.hero
            face = bpy.data.lights.new('face', 'AREA'); face.energy = ENV('FILL', 26.); face.color = (1, .80, .60); face.size = 1.6; q = bpy.data.objects.new('face', face); s.s.collection.objects.link(q); q.parent = s.hero; q.matrix_basis = Matrix(OF.look((2.7, -1.5, 1.35), (.2, 0, 2.05)).tolist()); q.visible_glossy = False; q.visible_camera = False      # what the bright land before him throws back into his face
        print('built', round(time.time() - t0), 's', flush=True)

    def land(s):
        bpy = s.bpy; m = OF.earth_mat(); q = np.sign(np.linspace(-1, 1, 161)) * np.abs(np.linspace(-1, 1, 161)) ** 3 * 4200; X, Y = np.meshgrid(q + 20, q + 8, indexing='ij'); d = np.hypot(X - 20, Y - 8); p = np.stack([X, Y, 0 * X], -1); OF.flat_mesh('plain', np.stack([X, Y, 14 * np.clip((d - 300) / 1200, 0, 1) * (OF.speck(p, .004) - .6)], -1), OC.grid_faces(161, 161), m); OF.height = lambda x, y: 0 * np.asarray(x, float); g = np.random.RandomState(6); sp_ = []
        n = int(ENV('GRASS', 15000)); x, y = g.uniform(-34, 52, n * 3), -3.4 + 34 * g.rand(n * 3) ** 1.9; near = OF.speck(np.stack([x, y, 0 * x + 3], -1), .45) > .40; x, y = x[near][:n], y[near][:n]; s.gr = Field([(a, b, .95 if b < 2 else 1.1) for a, b in zip(x, y)], OC.Wind((-2.4, .8, 0), .42, 2), tall=.42, blades=40); OF.stones(700, -30, 50, -3.4, 9); old = set(bpy.data.objects); OF.country(LA, SUN, np.array((13., -9.5)), clear=30., palms=5, wide=30.)
        far = sorted((o for o in set(bpy.data.objects) - old if o.name.startswith('hill')), key=lambda o: max(o.dimensions)); [bpy.data.objects.remove(o) for o in far[1:]]      # the farthest ranges shine pale blue before this warm sky
        e = bpy.data.objects.new('land', None); s.s.collection.objects.link(e); e.location = (12, 0, 0); e.rotation_euler = (0, 0, R(ENV('TURN', 20)))
        for o in set(bpy.data.objects) - old - {e}:
            big = max(o.dimensions) if o.type == 'MESH' else 0
            if o.parent is None and not (o.active_material and any(n_.type in ('PRINCIPLED_VOLUME', 'VOLUME_SCATTER') for n_ in (o.active_material.node_tree.nodes if o.active_material.node_tree else ()))): o.parent = e

    def things(s):
        """reins, stirrup leathers and the blade"""
        import gun, fabric; bpy = s.bpy; old = set(bpy.data.objects); k_ = OF.Mat('blade5'); r_ = k_.node('TexCoord', out=3); st = k_.set(Base_Color=k_.mix(k_.map(k_.noise(k_.v('MULTIPLY', r_, (60., 60., 9.)), 1., 5, .7), .35, .7), (.60, .60, .61), (.40, .39, .38)), Metallic=1., Roughness=k_.map(k_.noise(r_, 25., 4), .3, .7, .16, .32)); br = gun.brass('hilt5', False); u = np.linspace(0, 1, 60); L = .74; c = np.stack([.085 * u ** 1.7 * L * 1.6, 0 * u, .055 + L * u], 1); c[:, 0] -= .02 * np.sin(np.pi * u); wd = np.interp(u, [0, .1, .75, .92, 1], [.016, .0155, .0150, .0105, .0006]); th = np.interp(u, [0, .8, 1], [.0030, .0021, .0005]); tg = unit_(np.gradient(c, axis=0)); sd = np.cross(tg, [0, 1., 0]); sd = unit_(sd); sec = [q + sd_ * w * a[:, None] + np.array([0, 1., 0]) * t * b_[:, None] for q, sd_, w, t in zip(c, sd, wd, th) for a, b_ in [(np.array([-1, -.55, .1, 1, .1, -.55]), np.array([.75, 1, .8, 0, -.8, -1]))]]
        s.sw = [gun.loft('blade', sec, st)]; pr = lambda pts, m: [np.c_[r * np.cos(np.linspace(0, 6.283, 40, endpoint=False)), r * .82 * np.sin(np.linspace(0, 6.283, 40, endpoint=False)), np.full(40, z)] for r, z in pts]; s.sw += [gun.loft('grip', pr([(.010, -.062), (.0125, -.045), (.0165, -.005), (.0135, .03), (.011, .05)], 0), br), gun.loft('disc', pr([(.004, -.074), (.030, -.073), (.036, -.069), (.030, -.064), (.010, -.060)], 0), br), gun.tube('guard', [(-.050, 0, .050), (-.03, 0, .053), (0, 0, .054), (.03, 0, .053), (.052, 0, .050)], [.0085, .0062, .0075, .0062, .0085], br, 16), gun.tube('langet', [(0, 0, .03), (0, 0, .092)], [.0065, .0030], br, 12)]
        le = s.h.le; n = 90; f = OF.pipe(np.c_[np.arange(n) * .01, np.zeros(n), np.zeros(n)], np.full(n, .005), 8); s.rn = [OF.Mover(OF.flat_mesh('rein5', f[0], f[1], le)) for _ in (0, 1)]; f = OF.pipe(np.c_[np.arange(12) * .01, np.zeros(12), np.zeros(12)], np.full(12, .009), 8); s.sl = [OF.Mover(OF.flat_mesh('leather5', f[0], f[1], le)) for _ in (0, 1)]

    def cords(s, B, Cn, t):
        """the reins from the bit along the neck, laid on it, up into the left fist and through it; the stirrup leathers"""
        import scipy.spatial as sp; import horse5; H = B['loin']; g = (H @ np.array((.475, .015, 1.715, 1)))[:3]; up = H[:3, :3] @ V3(.30, .10, 1); up /= np.linalg.norm(up); i = s.h.neck; V = Cn[i]; Nn = horse5.normals(Cn, s.h.R.S['faces'])[i]; T = sp.cKDTree(V); out = []; ph = 2 * math.pi * t / .5
        for k, sd in enumerate((1, -1)):
            b = (B['head'] @ s.h.ring[k])[:3]; e = g - up * .055 + H[:3, 1] * .006 * sd; a = np.linspace(0, 1, 62); h = 4 * a * (1 - a); P = np.outer(1 - a, b) + np.outer(a, e); P[:, 2] -= (.085 + .02 * math.cos(ph - 1.)) * h; P += np.outer(sd * .11 * h, H[:3, 1])
            for r in range(26):
                d, j = T.query(P); m = ((P - V[j]) * Nn[j]).sum(1); P[1:-1] += (np.clip(.010 + .012 * a - m, 0, .06)[:, None] * Nn[j] * (d < .15)[:, None])[1:-1]
                if r < 25: P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
            w = np.linspace(0, 1, 27)[1:, None]; tl = g + up * .06 + np.outer(np.sin(np.minimum(w[:, 0] * 4, 1.57)), H[:3, 1] * -.05 * (1 + .3 * sd) + H[:3, 0] * .05) + H[:3, 1] * .006 * sd; tl[:, 2] -= .30 * w[:, 0] ** 1.6 - .02 * np.sin(np.minimum(w[:, 0] * 8, 3.14)); tl += np.outer(w[:, 0] ** 2, H[:3, 0]) * (-.05 - .03 * math.cos(ph - .6)); P = np.r_[P, [g + H[:3, 1] * .004 * sd, g + up * .05 + H[:3, 1] * .005 * sd], tl]; out.append(OF.pipe(P, np.full(len(P), .0048), 8)[0])
        L = []
        for sd in (1, -1): a = np.linspace(0, 1, 12)[:, None]; b = (H @ np.array((.08, .205 * sd, 1.46, 1)))[:3]; e = (H @ np.array((.10, .305 * sd, .965, 1)))[:3]; L.append(OF.pipe(b * (1 - a) + e * a + np.outer(np.sin(np.pi * a[:, 0]) * .03 * sd, H[:3, 1]), np.full(12, .009), 8)[0])
        return out, L

    def to(s, pic):
        k = pic - K0; t = k / 24 - .5; dt = 1 / 24; X = [GAIT.v * q for q in (t, t + dt)]
        if s.on:
            C.ahead([q for q, _ in s.R] + [q.crew for q in s.B] + [q for q, _ in s.run], k); [q.to(k) for q, _ in s.R]; [q.to(k) for q in s.B]; [q.to(k) for q, _ in s.run]
            for o, x, y in s.inst: o.location = (x - 4 + 3.5 * k / 24, y, 0); OF.rail(o, [move((x - 4 + 3.5 * (k + i) / 24, y, 0)) for i in (0, 1)])
        s.gr.go(k / 24, [(X[0], 0.)] + [(r.gait.x0 + r.gait.v * (k / 24 - r.gait.t0), r.gait.y0) for _, r in s.R])
        if s.hero:
            A = s.h.to(t, k); s.man and s.man.to(pic); c = [s.cords(B, Cn, t + i * dt) for i, (B, Cn) in enumerate(zip(A, s.h.C))]
            for j in (0, 1): s.rn[j].to(c[0][0][j], c[1][0][j]); s.sl[j].to(c[0][1][j], c[1][1][j])
            for sd, m in s.h.iron: q = [B['loin'] @ move((.10, .300 * sd, .853)) @ rot('z', 10 * sd) @ rot('y', -9) for B in A]; r = [v.co[:] for v in m.o.data.vertices] if not hasattr(m, 'r') else m.r; m.r = np.asarray(r, float); m.to(*(m.r @ M_[:3, :3].T + M_[:3, 3] for M_ in q))
            W = []
            for i, B in enumerate(A): D = ST.seat(t + i * dt, B); g, d = ST.right(t + i * dt); z = D[:3, :3] @ d; z /= np.linalg.norm(z); x = D[:3, 0] * ST.sword(t) * -0 + D[:3, 0]; y = np.cross(z, x); y /= np.linalg.norm(y); M_ = np.eye(4); M_[:3, 0], M_[:3, 1], M_[:3, 2], M_[:3, 3] = -np.cross(y, z), -y, z, (D @ np.append(g, 1))[:3]; W.append(M_)
            for o in s.sw: OF.rail(o, W)
            OF.rail(s.hero, [move((x, 0, 0)) for x in X])
        e = []
        for q, x in zip((t, t + dt), X): a, b = view(q); a, b = a + [x, 0, 0], b + [x, 0, 0]; e.append(OF.look(a + OF.by_hand(q, 13, .012), b + OF.by_hand(q, 14, .016)))
        OF.rail(s.cam, e); a, b = view(t); f = (b - a) / np.linalg.norm(b - a); s.cam.data.dof.focus_distance = float((V3(.35, -.05, 2.05) - a) @ f)

    def draw(s, pic, out):
        bpy = s.bpy; t0 = time.time(); s.to(pic); t1 = time.time(); r = s.s.render
        if os.environ.get('PART'): r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, os.environ['PART'].split(','))
        C.stats(bpy); s.s.frame_set(1); s.s.cycles.seed = pic; r.filepath = out + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(out + '.part.png', out); print('PICTURE', pic, 'moved', round(t1 - t0, 1), 'drawn', round(time.time() - t1, 1), 's; Cycles holds', C.PEAK[0], 'MB', flush=True)
unit_ = lambda a: a / np.linalg.norm(a, axis=-1, keepdims=True)


if __name__ == '__main__':
    if len(sys.argv) < 6: sys.exit(__doc__)
    a, b, w, spp, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(d, exist_ok=True); L = [i for i in range(a, b + 1, st) if not os.path.exists(os.path.join(d, '%04d.png' % (i + 1000)))]
    if L:
        S = Scene(w, spp)
        for i in L: S.draw(i, os.path.join(d, '%04d.png' % (i + 1000)))
