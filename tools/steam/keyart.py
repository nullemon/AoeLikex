"""The new key art for Steam: an armoured war elephant comes at us out of golden mist, the great fort on its rock behind, sun from the left.
    python keyart.py make                          once: the elephant -> HERO_TMP/charge.blend (MEN=0, STEP, NOD, EAR, TRUNK change it)
    python keyart.py <layout> <width> <samples> <out.png>
Layouts: see LAYOUTS. Switches: PART=x0,x1,y0,y1 a part only; LAND=0, FORT=0, MEN=0 leave things out; EXPO brightness; CLAY=1 plain grey light.
Needs (tools/film/drum/scene45/HOW.md): HERO_TMP with cmd4.blend, cmd4.npz, mah4.blend, mah4.npz; SCENE2; CAST; HERO_GPU=0 for the processor. Python 3.13, bpy 5.3.1, numpy, pillow, scipy.
Axes: the camera looks towards -Y, right in the picture is -X, the sun stands at the left (+X)."""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); DRUM = os.path.join(HERE, '..', 'film', 'drum'); sys.path[:0] = [HERE, DRUM, os.path.join(DRUM, 'scene45')]
import crowd as C; from crowd import OF, OA, LA, OD, OC, EL
sys.modules.setdefault('opening_film', OF)
import numpy as np, bpy
sys.path[:0] = [HERE, DRUM, os.environ.get('SCENE2') or os.path.join(DRUM, 'scene2', 'scripts')]
from mathutils import Matrix, Vector
import field, common, ground as earth, fort, armour
from scene4 import Seat
from opening_elephant import V3, R, rot, move
E = lambda k, d: float(os.environ.get(k, d)); ON = lambda k: os.environ.get(k, '1') != '0'
# The mist formula of field.Air leaves a dark line at the height of the eye, which a camera as low as this one sees; here the point is shifted together with the difference, and the seam is gone.
import inspect, textwrap
_q = textwrap.dedent(inspect.getsource(field.Air.through)); assert 'ex(zp),ex(zc)' in _q; _n = dict(field.__dict__); exec(_q.replace('ex(zp),ex(zc)', "ex(N.math('SUBTRACT',zp,sg)),ex(zc)"), _n); field.Air.through = _n['through']
LAYOUTS = {}      # name: size, eye, aim, lens, yaw of the elephant, fort (x, y, z, scale), sun
exec(open(os.path.join(HERE, 'layouts.py')).read())


class Charger(EL.Bull):
    """head up, ears spread, the trunk swung out to one side and curled at its end"""
    EAR = E('EAR', 72); 
    def __init__(s, *a): super().__init__(*a); q = np.linspace(0, 1, EL.NT + 1); s.trunk.hold(np.arange(EL.NT + 1), 170 * (1 - q) ** 2 + 120, 0); s.trunk.lag = 0 * q + 20; s.trunk.pin([0])
    def trunk_goal(s, H, t):
        """it hangs down before the breast and rolls in: the end turns up towards us and to his right; a little shorter than it could be stretched"""
        n = EL.NT; L = E('SHORT', .84) * np.linalg.norm(EL.TIP - EL.TB) / n; u = (np.arange(n) + .5) / n; ph = np.radians(np.interp(u, [0, .2, .45, .7, 1], TRUNK[0])); w = np.radians(TRUNK[1]); out = V3(math.cos(w), -math.sin(w), 0)      # ph: turn from straight down, out: the way it curls
        d = (np.outer(np.sin(ph), out) - np.outer(np.cos(ph), V3(0, 0, 1))) * L; P = np.r_[[EL.TB], EL.TB + np.cumsum(d, 0)]; return (P - EL.TB) @ H[:3, :3].T + (H @ np.append(EL.TB, 1))[:3]
    def bones(s, t, dt, n):
        B = s.walk.pose(t); H = B['head']; tr = s.trunk; P = tr.step(dt, n, None, s.trunk_goal(H, t)); side = H[:3, 1]
        for k in range(EL.NT):
            a, b = P[k], P[k + 1]; M1 = EL.frame(a, b, side); M0 = EL.frame(s.nodes[k], s.nodes[k + 1]); side = M1[:3, 1]; M1[:3, 3] = (a + b) / 2; M0[:3, 3] = (s.nodes[k] + s.nodes[k + 1]) / 2; B['t%d' % k] = M1 @ np.linalg.inv(M0)
        for c, rest, sd in s.ears:
            hp = EL.hp; r = R(sd * -(s.EAR + (4 if sd > 0 else -3))); A, Z = hp(1.55, .33 * sd, 2.70), hp(1.55, .30 * sd, 2.26); ax = (A - Z) / np.linalg.norm(A - Z); v = rest - Z; v = v * math.cos(r) + np.cross(ax, v) * math.sin(r) + np.outer(v @ ax, ax) * (1 - math.cos(r)) + Z; c.step(dt, n, s.wind, v @ H[:3, :3].T + H[:3, 3], 2)
        pv = B['pelvis']; s.tail.step(dt, n, None, EL.TAIL @ pv[:3, :3].T + pv[:3, 3]); return B
class March(C.Fast):
    """long steps, the lifted forefoot high and well bent; the brow towards us"""
    def foot(s, leg, t):
        c, pitch, load, sw = super().foot(leg, t)
        if sw >= 0 and leg[0] == 'F': h = math.sin(math.pi * sw); c = c + [.10 * h, 0, E('LIFT', .26) * h]; pitch += 16 * h
        return c, pitch, load, sw
    def pose(s, t): B = super().pose(t); u = E('NOD', 2); B['head'] = B['head'] @ EL.about(EL.HEAD, rot('y', u)); return B
TRUNK = (tuple(float(x) for x in os.environ.get('TRUNK', '16,14,58,135,225').split(',')), E('TURN', 18))


def talwar(gun):
    """the curved sword: a disc on the pommel, a small cross, a plain steel blade; the hand is at z=0, the edge looks to +y (from tools/film/drum/wall/soldier.py)"""
    I=gun.iron('swordsteel',.04,(.66,.66,.66)); B=gun.brass('hilt',True); a=np.linspace(0,2*np.pi,24,endpoint=False); c,q=np.cos(a),np.sin(a); O=[gun.tube('swgrip',[(0,0,-.055),(0,0,-.03),(0,0,0),(0,0,.03),(0,0,.052)],[.0105,.0125,.0138,.0125,.0105],B,20),gun.tube('disc',[(0,0,-.056),(0,0,-.059),(0,0,-.064),(0,0,-.067)],[.012,.031,.031,.010],B,32),gun.tube('pommel',[(0,0,-.066),(0,0,-.074),(0,0,-.082)],[.012,.010,.002],B,16),gun.tube('cross',[(0,-.052,.058),(0,-.046,.058),(0,-.02,.058),(0,0,.058),(0,.02,.058),(0,.046,.058),(0,.052,.058)],[.003,.0095,.0055,.009,.0055,.0095,.003],B,16)]
    t = np.linspace(0, 1, 60); L = .74; y = -.115 * t ** 2; an = np.arctan2(-.23 * t, L); w = .0175 * np.interp(t, [0, .7, .88, 1], [1, .95, .80, .03]); h = .0034 * np.interp(t, [0, .85, 1], [1, .7, .15]); c = np.stack([0 * t, y, .055 + t * L], 1); s = np.stack([0 * t, np.cos(an), -np.sin(an)], 1); x = np.array((1., 0, 0))      # a clean blade with a ridge along its middle
    V = np.stack([c + s * w[:, None], c + x * h[:, None], c - s * w[:, None], c - x * h[:, None]], 1).reshape(-1, 3); i, j = np.meshgrid(np.arange(59), np.arange(4), indexing='ij'); q = (j + 1) % 4; O.append(OF.flat_mesh('swblade', V, np.stack([i * 4 + j, i * 4 + q, (i + 1) * 4 + q, (i + 1) * 4 + j], -1).reshape(-1, 4), I, smooth=False)); return O
def one_brow(b):
    """one broad forehead instead of two domes with a cleft, laid into the resting hide before the steel; the same cure as in the opening film"""
    import opening_head; opening_head.forehead(b)
def bright_eye():
    """the elephant's eye a little larger, its front corner drawn down, so that it looks at us in anger; the iris catches the light"""
    q = textwrap.dedent(inspect.getsource(OF.Tusker.look_out))
    for a, b in (('R0 = .043', 'R0 = .053'), ('.029', '.0365'), ('.0385 * ca', '.0475 * ca'), ('.0225 if sa', '.0250 if sa'), ('else .0135', 'else .0190'), ('- .004 * ca', '- .0125 * ca'), ('.036 * math.cos(a)', '.046 * math.cos(a)')): assert a in q, a; q = q.replace(a, b)
    exec(q, OF.__dict__); OF.Tusker.look_out = OF.look_out; q = inspect.getsource(OF.eye_mat); q = q.replace("'#8a4a14', '#c07a28'", "'#b8641a', '#f0a63c'").replace("'#2a1408'", "'#4a2410'"); exec(q, OF.__dict__)
def broken(foot, way, z0, height):
    """stalks that bend and break where the lifted foot will come down, and seeds that fly up from them"""
    r = np.random.default_rng(9); S_, K = [], []; n = 0; way = np.array(way); side = np.array((-way[1], way[0])); land = foot[:2] + way * .62
    for i in range(170):
        a = r.uniform(0, 6.283); p = land + np.array((math.cos(a), math.sin(a))) * (.10 + .55 * r.random() ** .7); d = (p - land) / np.linalg.norm(p - land); l = r.uniform(.48, .86); k = r.uniform(.25, .6); up = r.uniform(.25, .9); g = float(height(*p)) - .01; b = np.array((*p, g)); m = b + np.array((*(d * (1 - up)), up)) * l * k; dn = r.uniform(-.35, .25); e = m + np.array((*(d + side * r.normal(0, .5)), dn)) * l * (1 - k) * .9; e[2] = max(e[2], g + .02); c = np.array([b, b * .5 + m * .5, m, m * .5 + e * .5 + [0, 0, .012], e]); V, F, _ = OF.pipe(c, np.array((.0052, .0050, .0046, .0038, .0014)), 5); S_.append(V); K.append(F + n); n += len(V)
        if r.random() < .5: V, F = OF.ball((0, 0, 0), 1., 8); t = (e - m) / np.linalg.norm(e - m); V = V * .010 + np.outer(V[:, 2] * .055, t) + e; S_.append(V); K.append(F + n); n += len(V)
    for i in range(150):      # seeds with a little awn, thrown outwards, higher ones fewer
        a = r.uniform(0, 6.283); q = r.random(); p = np.array((*(land + np.array((math.cos(a), math.sin(a))) * (.10 + .75 * r.random())), z0 + .12 + .95 * q ** 1.7)); t = r.normal(size=3); t /= np.linalg.norm(t); V, F = OF.ball((0, 0, 0), 1., 6); V = V * .0060 + np.outer(V[:, 2] * .017, t) + p; S_.append(V); K.append(F + n); n += len(V)
    o = OF.flat_mesh('broken', np.concatenate(S_), np.concatenate(K), OF.plain('straw', '#c9a862', .7, 0, 30.)); return o
def _cracks(s, p, scale, old=OF.Mat.cracks):
    """hide seen near: the creases run crooked and die out in places, instead of closing to tiles like dry mud"""
    q = s.v('ADD', p, s.v('SCALE', s.noise(p, scale * .45, 4, .6, out=1), 1.1 / scale)); return s.f('ADD', old(s, s.v('MULTIPLY', q, (1., 1., 1.7)), scale), s.map(s.noise(p, scale * .28, 4, .65), .33, .54, 0., .16, 'SMOOTHSTEP'))
def make(step=.795):
    """the elephant with armour, seat and men, once: HERO_TMP/charge.blend and charge_feet.npy"""
    common.reset(); OF.Mat.cracks = _cracks; bright_eye()
    w = March(period=1.5, stride=2.1, t0=0., seed=3, heavy=.6); key = 'charge_%s' % abs(hash((TRUNK, Charger.EAR, E('NOD', 2), E('LIFT', .26), E('SHORT', .84), step))); b = C.bull(key, w, 1, 3, (-1.4, .3, 0), step, Charger, 1.6); (one_brow(b) if E('BROW', 1) else None); M = OD.stuffs(LA.stuffs()); old = OA.Howdah; OA.Howdah = Seat; OF.Tusker.jewels = lambda s: setattr(s, 'bells', []); e = C.Shown(b, M, 0, fine=.0065); OA.Howdah = old; e.to(0); r = b.rec[0]; e.armour = armour.Armour(b).build(); e.armour.to(r); x = r['B'][b.J.index('ribs')][:3, 3]
    for o, _ in e.armour.done: o.parent = e.e
    if ON('MEN'):
        import hero, swordsman; swordsman.register(); had = set(bpy.data.objects); man, drv = hero.Man(OF, 'key1'), hero.Man(OF, 'mah4'); seat = e.crew.e; pic = 323; P = move((.10, 0, .150)) @ rot('z', E('FACING', 96)); man.to(pic, [seat.M[i] @ P for i in (0, 1)]); Q = [b.rec[i]['B'][b.J.index('neck')] @ move((1.02, 0, 2.69 - .90 + .20)) @ rot('z', 90) @ move((0, .02, 0)) for i in (0, 1)]; drv.to(pic, Q)
        import gun; ir, wo = gun.iron('goad', .3, (.22, .21, .20)), common.plain('goadwood', (.10, .045, .02), .5); G = [gun.tube('shaft4', [(0, 0, -.20), (0, 0, .30)], [.0125, .0115], wo, 16), gun.tube('point4', [(0, 0, .29), (0, 0, .32), (0, 0, .36), (0, 0, .44)], [.0135, .0135, .012, .0008], ir, 16), gun.tube('hook4', [(0, 0, .335), (.025, 0, .350), (.055, 0, .345), (.072, 0, .318), (.070, 0, .285)], [.0075, .0075, .0068, .005, .0008], ir, 12)]
        g, d = V3(-.13, -.36, 1.20), V3(-.12, -.30, 1); d /= np.linalg.norm(d); X = np.cross((1., 0, 0), d); X /= np.linalg.norm(X); K = np.eye(4); K[:3, 0], K[:3, 1], K[:3, 2], K[:3, 3] = X, np.cross(d, X), d, g; [OF.rail(o, [q @ K for q in Q]) for o in G]
        for o in set(bpy.data.objects) - had:
            if o.parent is None: o.parent = e.e
        # the sword in his fist
        g, d = V3(*swordsman.GRIP[0]), V3(*swordsman.GRIP[1]); d /= np.linalg.norm(d); Y = np.cross(d, (1., 0, 0)); Y /= np.linalg.norm(Y); Y = -Y if Y[1] > 0 else Y; K = np.eye(4); K[:3, 0], K[:3, 1], K[:3, 2], K[:3, 3] = np.cross(Y, d), Y, d, g; K = K @ rot('z', E('EDGE', 80)) @ np.diag((1.5, 1.85, 1.28, 1.)); T_ = talwar(gun); [OF.rail(o, [seat.M[i] @ P @ K for i in (0, 1)]) for o in T_]
        b_ = common.plain('bright blade', (.62, .63, .66), .75, 0.); T_[-1].data.materials.clear(); T_[-1].data.materials.append(b_); s_ = b_.node_tree.nodes['Principled BSDF']; s_.inputs['Emission Color'].default_value = (1, .96, .88, 1); s_.inputs['Emission Strength'].default_value = .85      # it must be seen against the sky
        for o in T_: o.parent = e.e
    B0 = r['B'][b.J.index('loin')]; mid = B0[:3, 3]; e.e.name = 'charge'; e.e.matrix_world = Matrix.Translation((-float(mid[0]) - .8, 0, 0)); bpy.context.view_layer.update()
    J = b.J.index; feet = np.array([(np.array(e.e.matrix_world) @ r['B'][J(n)] @ np.append((EL.FORE if n[0] == 'h' else EL.HIND)[3] * [1, 1 if n[-1] == 'L' else -1, 1], 1))[:3] for n in ('handL', 'handR', 'pesL', 'pesR')]); q = [(np.array(e.e.matrix_world) @ r['B'][J('head')] @ np.append(EL.hp(EL.EYE[0], EL.EYE[1] + .03, EL.EYE[2]), 1))[:3]]; W_ = np.linalg.inv(np.array(e.e.matrix_world)); np.save(common.TMP + 'charge_feet.npy', np.c_[np.r_[feet, q], np.ones(5)] @ W_.T);      # in the elephant's own measure
    print('feet', feet.round(2).tolist())
    e.b.rec = None; bpy.context.scene.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=common.TMP + NAME, compress=False); print('kept', NAME)
NAME = os.environ.get('CHARGE', 'charge.blend')
def elephant(yaw):
    with bpy.data.libraries.load(common.TMP + NAME) as (a, b): b.objects = [o for o in a.objects]
    [common.link(o) for o in b.objects if o]; e = next(o for o in b.objects if o and o.name.split('.')[0] == 'charge'); T = Matrix.Rotation(math.radians(yaw), 4, 'Z'); e.matrix_world = T; bpy.context.view_layer.update(); return e, (np.load(common.TMP + 'charge_feet.npy') @ np.array(e.matrix_world).T)[:, :3]


def build(name):
    L = LAYOUTS[name]; common.reset(); sun = V3(*L['sun']); sun /= np.linalg.norm(sun); air = field.Air(sun, **{**AIR, **L.get('air', {})}); air.t = 3.
    global GR; flat = lambda x, y: 0 * np.asarray(x, float); G0 = L['fort']; F = fort.Fort(tuple(G0[:3]), G0[3], G0[4], 0.) if G0 and ON('FORT') else None
    if ON('LAND'):
        bare = (lambda x, y: F.land(x, y)) if F else flat; GR = earth.Ground(lambda x, y: bare(x, y) * 1., seed=3, path=flat, relief=.55)
    e, feet = elephant(L['yaw']); seen = feet[4]; feet = feet[:4]; z = 0.; ON('BULL') or [setattr(o, 'hide_render', True) for o in e.children_recursive]
    if ON('LAND'): z = float(np.mean([GR.height(*f[:2]) for f in feet])); e.location.z += z + .01
    air.world(); eye, aim = V3(*L['eye']) + [0, 0, z], V3(*L['aim']) + [0, 0, z]
    if ON('LAND'):
        from scipy.spatial import cKDTree
        on = feet[feet[:, 2] < .12] if (feet[:, 2] < .12).any() else feet; GR.feet = cKDTree(np.concatenate([on[:, :2] + d for d in ((0, 0), (.15, .1), (-.15, .1), (.1, -.2))] + [(feet[:2].mean(0)[:2] + np.array((math.cos(math.radians(L['yaw'])), math.sin(math.radians(L['yaw'])))) * a)[None] + [(.35, .0), (-.35, .0)] for a in (.3, .8)] + [feet[int(np.argmax(feet[:2, 2]))][:2][None] + np.array((math.cos(math.radians(L['yaw'])), math.sin(math.radians(L['yaw'])))) * .62 + [(0, 0), (.28, .22), (-.1, .3)]])); GR.mesh(air, tuple(eye[:2]), -1.3, 1.3)
        clear = lambda x, y: (np.hypot(np.asarray(x) - eye[0], np.asarray(y) - eye[1]) > 1.6); f = (np.hypot if False else None); hill = (lambda x, y: np.hypot(np.asarray(x) - G0[0], np.asarray(y) - G0[1]) > 325 * G0[4] / 1.15) if F else (lambda x, y: np.asarray(x) > -1e9)
        area = lambda x, y: clear(x, y) & hill(x, y); GR.grass(air, 3., eye, area, rings=((0, 22, 8. * E('STRANDS', 1), 0), (22, 90, 2.4, 0), (90, 210, .75, 1), (210, 620, .085, 2)), tallness=L.get('grass', 1.)); GR.stones(air, eye, area)
        if L.get('groves'): GR.trees(air, L['groves'], avoid=lambda x, y, *_: np.hypot(x, y) < 9)
    if F: F.build(air, 3.); F.ranges(air)
    if L.get('army') and ON('ARMY'):      # companies with spears, half in the mist before the fort
        H = field.Host(air, 3.); r = np.random.default_rng(5); n = 0
        for x0, x1, y0, y1 in L['army']:
            for x, y in field.crowd(r, x0, x1, y0, y1, (1.0, 1.9), 2.1, .3, .10): w_ = int(r.integers(0, 12)); H.put('foot%d' % w_, 0, x, -y, float(GR.height(x, -y)) - .02, r.normal(180, 16), r.uniform(.96, 1.05)); n += 1
        print('army', n)
    field.wisps(air, L.get('wisps', []), 3.); (earth.rays(air, sun, L['rays'], 3., L.get('ray', .12)) if L.get('rays') else None)
    common.light('SUN', L.get('power', 8.6), L.get('suncol', (1, .70, .40)), tuple(sun * 50), (0, 0, 0), math.radians(.6))
    seen = seen + [0, 0, z]; to = eye - seen; to /= np.linalg.norm(to); g = to + sun * .55; g /= np.linalg.norm(g); o = common.light('AREA', 5., (1, .93, .80), tuple(seen + g * .85), tuple(seen), .13); o.data.spread = math.radians(40)      # the glint in its eye
    if ON('LAND') and ON('BULL'): i = int(np.argmax(feet[:2, 2])); broken(feet[i], (math.cos(math.radians(L['yaw'])), math.sin(math.radians(L['yaw']))), z, GR.height)
    for l in L.get('lamps', ()): o = common.light('AREA', l[0], l[1], tuple(V3(*l[2]) + [0, 0, z]), tuple(V3(*l[3]) + [0, 0, z]), l[4]); o.visible_glossy = l[5]
    return L, eye, aim


def draw(name, w, spp, out):
    t0 = time.time(); L, eye, aim = build(name); W, H = L['size']; h = round(w * H / W); print('built', round(time.time() - t0), flush=True)
    c = common.camera(tuple(eye), tuple(aim), L['lens'], fstop=L.get('stop', 5.6), focus=tuple(L.get('focus', (0, 1.6, 2.4)))); c.data.sensor_fit = 'HORIZONTAL'; c.data.shift_x, c.data.shift_y = L.get('shift', (0, 0)); sc = common.setup((w, h), spp, .015)
    if os.environ.get('PART'): r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, os.environ['PART'].split(','))
    k = sc.cycles; k.seed = 7; k.max_bounces = 6; k.transparent_max_bounces = 24; k.sample_clamp_indirect = 4; k.sample_clamp_direct = 14; k.denoising_prefilter = 'ACCURATE'; sc.view_settings.look = 'AgX - Medium High Contrast' if L.get('soft') else 'AgX - High Contrast'; sc.view_settings.exposure = E('EXPO', L.get('expo', 0.)); sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 2; sc.render.use_motion_blur = False; sc.frame_set(1); sc.render.filepath = os.path.abspath(out)
    if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'], compress=False)
    bpy.ops.render.render(write_still=True); print('PICTURE', name, w, h, 'seconds', round(time.time() - t0), 'memory', field.peak(), flush=True)
if __name__ == '__main__':
    if sys.argv[1:2] == ['make']: make(E('STEP', .795)); os._exit(0)
    if len(sys.argv) < 5: sys.exit(__doc__)
    draw(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]); os._exit(0)
