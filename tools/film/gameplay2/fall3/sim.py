"""The fall itself: every piece a rigid body (Bullet in Blender), true gravity measured by the height of a man. Writes the place and turn of every piece in every picture: sim.npz.
    FALL3=folder python sim.py [frames]      film time of picture 0: 1.4 s, the head of the ram meets the gate"""
import time; from parts import *
N = int(os.environ['FRAMES']) if os.environ.get('FRAMES') else 156; K = 5.; GRAV = 7.8; F0 = 3      # the sum is made five times larger: Bullet likes stones of a hand's size better than crumbs


def falls(b):
    """When this piece lets go (seconds after the blow), its push, its spin."""
    p = b[0]; x, y, z = p.mid() if p.kind != 'door' else b[-1].mid(); r = RN.random; g = lambda s: RN.gauss(0, s); k = p.kind
    if any(q.kind == 'door' for q in b): d = math.hypot(x + .7, z - .95); return .10 + .035 * d + .02 * r(), (g(.35) + .25, RN.uniform(1.9, 3.3) * (1.15 - .25 * d), g(.3) + .4 * (1 - d * .4)), (-RN.uniform(1.5, 4.5), g(2.5), g(2.5))
    if k == 'splinter': return .03 + .12 * r(), (g(1.1) + .5, RN.choice((-1, -1, 1)) * RN.uniform(.6, 3.2), RN.uniform(.2, 2.4)), (g(9), g(9), g(9))
    if k == 'chip':
        if x < -.7: return .02 + .1 * r(), (g(.9), -RN.uniform(.5, 2.6), RN.uniform(.1, 1.8)), (g(8), g(8), g(8))
        return (.36 if x < 1 else .62) + .35 * r(), (g(.6), -RN.uniform(.1, 1.5), RN.uniform(-.2, .8)), (g(8), g(8), g(8))
    if z < stump(x, y) - (.10 if k == 'fill' else 0): return STATIC, (0, 0, 0), (0, 0, 0)
    if x > 1.0: return None, (g(.10), g(.10) - .05, g(.05)), (g(.5), g(.5), g(.4))      # leans as one body first
    if x < -1.0:
        a = (-x - 1.0) / .95; return .50 + .30 * a + .22 * max(0, (2.5 - z)) + .10 * r(), (.60 + g(.18), -.10 + g(.22) + .10 * (y > .1), .05 + g(.06)), (g(1.1), 1.0 + g(.8), g(.5))
    d = math.hypot(x, (z - 2.08) * .8); return (.31 + .27 * d if x < .55 else .30 + .05 * (2.6 - z)) + .05 * r() + (.05 if k == 'fill' else 0) + (.06 if z > 2.3 else 0), (g(.10), g(.16) + (.10 if y > .1 else -.12), -.1), (g(.7), g(.5), g(.4))


LEAN = np.array((-.93, -.3676, 0)); HINGE = np.array((1.46, -.10, .66)) + LEAN * .30; AXIS = np.cross((0, 0, 1), LEAN); T_LEAN = .36
_a, _w, ANG = .0, .42, []
for _ in range(1000): ANG.append(_a); _w += (5.4 * math.sin(_a) + .25) * .002; _a += _w * .002
lean = lambda t: ANG[min(999, max(0, int((t - T_LEAN) / .002)))] if t > T_LEAN else 0.
def rot(ax, a):
    c, s = math.cos(a), math.sin(a); x, y, z = ax; C = 1 - c; return np.array([[x * x * C + c, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, y * y * C + c, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, z * z * C + c]])


if __name__ == '__main__':
    T0 = time.time(); core.scene(64, 64, 32, 32); bodies, loose = build(); sc = bpy.context.scene; print(len(bodies), 'bodies', flush=True)
    for o in list(bpy.data.objects):
        if o.type == 'MESH': bpy.data.objects.remove(o)
    bpy.ops.rigidbody.world_add(); W = sc.rigidbody_world; W.substeps_per_frame, W.solver_iterations = 14, 20; col = bpy.data.collections.new('rb'); W.collection = col; sc.gravity = (0, 0, -GRAV * K); sc.render.fps = 60; W.point_cache.frame_start, W.point_cache.frame_end = 1, N + F0 + 2; sc.frame_start, sc.frame_end = 1, N + F0 + 2
    def solid(name, v, f, kind, shape='CONVEX_HULL'):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); col.objects.link(o); r = o.rigid_body; r.type = kind; r.collision_shape = shape; r.use_margin = True; r.collision_margin = .004; r.friction = .75; r.restitution = .12; return o
    bx = lambda x0, x1, y0, y1, z0, z1: ([(x * K, y * K, z * K) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    for n, q in (('ground', (-9, 9, -9, 9, -1, 0)), ('ram', (-2.0, -.95, -4.4, -.95, 0, 1.45)), ('wallL', (-7, -2.02, -.42, .42, 0, 1.8)), ('wallR', (2.02, 7, -.42, .42, 0, 1.8))): o = solid(n, *bx(*q), 'PASSIVE'); o.rigid_body.restitution = .18; o.rigid_body.collision_collections = [True, True] + [False] * 18
    seeds = [np.array((RN.uniform(-2, 2), RN.uniform(-.6, .5), RN.uniform(0, 2.8))) for _ in range(75)]; move = []
    for s in seeds: d = s - IMPACT; L = np.linalg.norm(d); move.append((.02 + L / 14, d / L * RN.uniform(.014, .052) * max(.35, 1.25 - L * .28) + np.array((RN.gauss(0, .006), RN.gauss(0, .010) - .008, 0))))
    rel = []; O = []; cracks = []; bodies, SIZE = settle(bodies); print('fitted', round(time.time() - T0), flush=True)
    for n, b in enumerate(bodies):
        P = np.concatenate([p.v for p in b]); c = P.mean(0); big = np.ptp(P, 0).max(); sh = SIZE[n]; v = (P - c) * sh * K; L = {}
        T, vel, spin = falls(b); led = T is None
        if led: z = c[2]; T = T_LEAN + .50 + .16 * (2.6 - z) / 2 + .05 * RN.random() + (.03 if b[0].kind == 'fill' else 0); vel = np.array(vel)
        me = bpy.data.meshes.new('b'); me.from_pydata([tuple(p) for p in v], [], [tuple(f) for f in []]); me.update()
        o = bpy.data.objects.new('b%04d' % n, me); sc.collection.objects.link(o); o.location = c * K; o.rotation_mode = 'QUATERNION'; col.objects.link(o); r = o.rigid_body
        r.type = 'ACTIVE' if T < STATIC else 'PASSIVE'; r.collision_shape = 'CONVEX_HULL'; r.use_margin = True; r.collision_margin = .002; r.friction = .72 if b[0].kind != 'door' else .6; r.restitution = .16; r.linear_damping = .02; r.angular_damping = .12
        small = b[0].kind in ('chip', 'splinter'); r.collision_collections = [not small, small] + [False] * 18
        r.mass = max(.02, float(np.prod(np.ptp(P, 0))) * 125 * 2.4)
        k = int(np.argmin([np.abs((s - c) * (1, .5, 1)).sum() for s in seeds])); tc, dv = move[k]
        if b[0].kind in ('chip', 'splinter') or any(q.kind == 'door' for q in b): dv = dv * 0
        if T < STATIC and not led and b[0].kind == 'stone': dv = dv * 1.25
        R_, f1 = max(1, round(T * 60)) if T < STATIC else 10 ** 6, min(N, round(T * 60) if T < STATIC else N)
        cracks.append((*dv, tc))      # the joints open along the cracks: only draw.py shows it, in the sum of the weights it would wedge stones
        def pose(t):
            p = c; A = np.eye(3)
            if led: a = lean(t); A = rot(AXIS, a); p = HINGE + A @ (p - HINGE)
            e = t - (T - 2.01 / 60)      # the last two pictures before it goes give it its speed
            if e > 0 and T < STATIC: p = p + np.array(vel) * e; w = np.array(spin); q = np.linalg.norm(w); A = (rot(w / q, q * e) if q > 1e-6 else np.eye(3)) @ A
            return p, A
        from mathutils import Matrix
        fr = sorted({0, 1, *[max(0, round(tc * 60) + i) for i in range(5)], *(range(round(T_LEAN * 60), R_ + 1) if led else ()), *((R_ - 3, R_ - 2, R_ - 1, R_) if T < STATIC else ())}); fr = [f for f in fr if 0 <= f <= (R_ if T < STATIC else N)]
        for f in fr: p, A = pose(f / 60); o.location = p * K; o.rotation_quaternion = Matrix(A.tolist()).to_quaternion(); o.keyframe_insert('location', frame=f + F0); o.keyframe_insert('rotation_quaternion', frame=f + F0)
        r.kinematic = True; r.keyframe_insert('kinematic', frame=1)
        if T < STATIC: r.kinematic = False; r.keyframe_insert('kinematic', frame=R_ + F0)
        rel.append((T, led)); O.append((o, c))
        for u in ([fc for l in o.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]):
            for kp in u.keyframe_points: kp.interpolation = 'CONSTANT' if 'kinematic' in u.data_path else 'LINEAR'
    print('laid', round(time.time() - T0), flush=True); pos, qs = np.zeros((N, len(O), 3), np.float32), np.zeros((N, len(O), 4), np.float32); dgs = bpy.context.evaluated_depsgraph_get()
    for f in range(1, N + F0):
        sc.frame_set(f)
        if f >= F0:
            for n, (o, c) in enumerate(O): m = o.matrix_world; pos[f - F0, n] = m.translation; q = m.to_quaternion(); qs[f - F0, n] = tuple(q)
        if f % 20 == 0: print(f, round(time.time() - T0), flush=True)
    np.savez_compressed(OUTDIR + '/sim.npz', pos=pos / K, q=qs, c=np.array([c for _, c in O]), T=np.array([r[0] for r in rel]), led=np.array([r[1] for r in rel]), crack=np.array(cracks), size=np.array([np.ptp(np.concatenate([q.v for q in b]), 0).min() for b in bodies])); h = pos[-1, :, 2] / K; print('moving at the end', (np.abs(pos[-1] - pos[-6]).max(1) > .05).sum(), 'below', (h < -.02).sum(), 'spread', np.abs(pos[-1] / K).max(0))
