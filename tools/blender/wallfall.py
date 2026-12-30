"""How a wall of brick or stone comes down: with weight, course by course. (Houses fall by the rules of ruin.py; a wall is solid and heavy, so here every stone is a body of its own in Blender's physics.)

    python3 tools/blender/wallfall.py <outdir> wall_a2 | wall_a3 | wall_a4      writes <name>_fall.png and .json (manifest group "falls"); wall_a5 is wall_a3 in basalt: tools/basalt.py
    python3 tools/blender/kit.py <outdir> install

The model is the wall itself, with its neighbours on both sides, the same stones as in the standing picture. Its dark inner block is replaced by a filling of rubble in the wall's own colours.
First cracks open and the crest jumps (the stones are led by hand), then the face bulges out and the crest sags, then the stones are let go, the middle of the crest first, the foot last:
from then on only weight moves them. A part of the filling comes to lie as low rubble round the heap, so that it stays low enough to climb over. Neighbours stand there as bodies nobody sees.
Two rows of pictures: a wall that runs along x, then one along y. "times": when each picture is due, in seconds after the wall was lost (js/marks.js, wallFalls)."""
from kit import *
import core as pa, walls as W, age2 as T2, age3 as T3, age4_war as W4
from ruin import islands
from stages import trim
SEE = os.environ.get('SEE')          # only some pictures, for a look
TIMES = [.05, .14, .25, .36, .45, .53, .60, .66, .72, .78, .84, .90, .97, 1.04, 1.12, 1.22, 1.34, 1.50, 1.80]
HZ, K, END = 60, 10., 200         # physics at 60 steps a second, ten times as large (small bodies trouble it)
STYLE = dict(   # model, up, height of the walk, half its width, filling
    wall_a2=(lambda m: T2.wall(), 94, T2.WALK, .5, ('#8d5a42', '#7d4c38', '#a08062', '#96684c', '#8a7358')),
    wall_a3=(W.wall3, 88, W.G3, .43, ('#8f887c', '#a0978a', '#7f786d', '#968c7c', '#8a7f70')),
    wall_a4=(W4.wall4, 94, W4.G4, .43, ('#9a5240', '#8a4836', '#a8604a', '#94644e', '#a87a60')))
ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))


def rubble(x, y, z, sx, sy, sz, cols, g):
    """A rough stone of the filling, about that large."""
    import bmesh
    b = bmesh.new()
    for a in (-1, 1):
        for c in (-1, 1):
            for d in (-1, 1): b.verts.new((a * sx / 2 * g.uniform(.66, 1), c * sy / 2 * g.uniform(.66, 1), d * sz / 2 * g.uniform(.7, 1)))
    for _ in range(5): v = g.normal(size=3); v /= np.linalg.norm(v); b.verts.new((v[0] * sx * .52, v[1] * sy * .52, v[2] * sz * .52))
    r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('r'); b.to_mesh(me); b.free()
    c = [q * g.uniform(.86, 1.1) for q in lin(cols[g.integers(len(cols))])]; a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [*c, 1] * len(me.vertices)); me.materials.append(mat('#ffffff', .95, vcol=True, noise=.22, scale=14))
    o = bpy.data.objects.new('fill', me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = [R(g.uniform(-12, 12)) for _ in range(3)]; return o


def bodies(ground, G, half, cols, along, g):
    """The model taken to pieces: a list of objects, each round its own middle, and what each is."""
    bpy.context.view_layer.update(); out = []; obs = [o for o in bpy.data.objects if o.type == 'MESH' and o != ground]
    for o in obs:
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; F = [tuple(f.vertices) for f in me.polygons]
        col = None
        if me.color_attributes: col = np.empty(len(v) * 4, np.float32); me.color_attributes[0].data.foreach_get('color', col); col = col.reshape(-1, 4)
        lab = islands(len(v), F); fl = lab[[f[0] for f in F]]; sm = [f.use_smooth for f in me.polygons]
        for k in range(lab.max() + 1):
            i = np.where(lab == k)[0]; lo, hi = v[i].min(0), v[i].max(0); e = hi - lo
            if min(e[0], e[1]) > .6 and e[2] > .3: continue          # the dark block inside
            thin = min(e[0], e[1]) > .6                               # a slab as wide as the wall: laid in pieces below
            new = np.full(len(v), -1); new[i] = np.arange(len(i)); c = (lo + hi) / 2; q = bpy.data.meshes.new('s'); q.from_pydata([tuple(p) for p in v[i] - c], [], [tuple(new[list(F[f])].tolist()) for f in np.where(fl == k)[0]]); [q.materials.append(m) for m in me.materials]
            q.polygons.foreach_set('use_smooth', [sm[f] for f in np.where(fl == k)[0]])
            if col is not None: q.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', col[i].ravel())
            w = bpy.data.objects.new('stone', q); bpy.context.scene.collection.objects.link(w); w.location = c
            if thin or max(e[0], e[1]) > .8: out += broken(w, lo, hi)
            else: out.append((w, 'wood' if len(i) > 40 and e[2] > .4 else 'face', c, e))
        bpy.data.objects.remove(o)
    # the filling, in courses, a little looser than the face
    a, b, c = 6, max(3, round((2 * half - .24) / .17)), max(4, round((G - .10) / .155)); X, Y = 1. / a, (2 * half - .24) / b; H = (G - .07) / c
    for k in range(c):
        for i in range(a):
            for j in range(b):
                x, y = -.5 + (i + .5) * X + (k % 2 - .5) * .05, -half + .12 + (j + .5) * Y; s = min(.99, 1 - .02); x = max(-.5 + X * .45, min(.5 - X * .45, x)); p = (x, y) if along == 0 else (-y, -x); q = (X, Y) if along == 0 else (Y, X)
                o = rubble(*p, .02 + (k + .5) * H, q[0] * 1.06, q[1] * 1.06, H * 1.04, cols, g); out.append((o, 'fill', np.array([*p, .02 + (k + .5) * H]), np.array([q[0], q[1], H])))
    return out


def broken(o, lo, hi):
    """A long or wide slab in pieces no longer than a stone."""
    from stages import clipped
    e = hi - lo; n = [max(1, round(e[k] / .27)) for k in (0, 1)]; out = []; bpy.context.view_layer.update()
    for i in range(n[0]):
        for j in range(n[1]):
            x0, x1, y0, y1 = lo[0] + e[0] * i / n[0], lo[0] + e[0] * (i + 1) / n[0], lo[1] + e[1] * j / n[1], lo[1] + e[1] * (j + 1) / n[1]
            P = [((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, -1, 0)), ((0, y1, 0), (0, 1, 0))]; q = clipped(o, [p for p, k in zip(P, (i > 0, i < n[0] - 1, j > 0, j < n[1] - 1)) if k], o.data.materials[0])
            if not q: continue
            v = np.array([p.co[:] for p in q.data.vertices]); a, b = v.min(0), v.max(0); c = (a + b) / 2; q.data.transform(Matrix.Translation(-Vector(c))); q.location = c; out.append((q, 'wood' if e[2] < .12 and max(e[:2]) > .9 and min(e[:2]) < .1 else 'slab', c, b - a))
    bpy.data.objects.remove(o); return out


def simulate(B, G, half, along, g):
    """Every body at every step: (step, body, 4, 4)."""
    sc = bpy.context.scene; sc.render.fps = HZ; sc.frame_start, sc.frame_end = 1, END; bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; col = w.collection = bpy.data.collections.new('rb'); w.substeps_per_frame = 12; w.solver_iterations = 24; w.point_cache.frame_end = END; sc.gravity = (0, 0, -9.5 * K)
    U, V = (0, 1) if along == 0 else (1, 0); front = -1 if along == 0 else 1           # the face one sees: -y, or +x
    def passive(sx, sy, sz, x, y, z):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x * K, y * K, z * K)); o = bpy.context.object; o.scale = (sx * K, sy * K, sz * K); col.objects.link(o); r = o.rigid_body; r.type = 'PASSIVE'; r.collision_shape = 'BOX'; r.friction = 1.4; r.use_margin = True; r.collision_margin = .02; r.collision_collections = [True] + [False] * 19; return o
    P = [passive(12, 12, 1, 0, 0, -.5)]
    for s in (-1, 1):       # the neighbours, torn in steps
        for a, b, h in ((.53, .72, .34), (.72, .95, .80), (.95, 1.6, G)): c = s * (a + b) / 2; P.append(passive(*((b - a, 2 * half, h) if along == 0 else (2 * half, b - a, h)), *((c, 0) if along == 0 else (0, c)), h / 2))
    n = len(B); R0 = [o.matrix_world.copy() for o, *_ in B]; bpy.context.view_layer.update(); R0 = [o.matrix_world.copy() for o, *_ in B]; free = np.zeros(n); path = []
    kink = g.uniform(-1, 1, 12)
    for i, (o, kind, c, e) in enumerate(B):
        u, v, z = c[U], c[V] * front, c[2]; zz = z / G; q = g.random(8)      # v > 0: towards the one who looks
        mid = np.exp(-(u / .42) ** 2)
        t0 = .40 + .20 * (1 - min(1, zz)) ** 1.0 + .10 * abs(u) + .05 * q[0]
        if zz < .16: t0 += .12 + .14 * q[1]
        if kind == 'wood': t0 += .03
        if v < 0 and abs(v) > half - .16: t0 += .05          # the far face leans after the rest and is drawn down with it
        jump = zz > .93 and kind != 'fill'            # merlons and crest: shaken loose by the blow
        # the cracks: from the middle of the face upwards and to both sides; what lies on either side of one moves apart
        crack = np.sin(u * 5.1 + 2.3 * np.sin(z * 4.2 + 1.) + .6) ; side = np.sign(crack); near = np.exp(-(crack / .8) ** 2)
        pts = []
        for f in range(1, int(t0 * HZ) + 3):
            t = f / HZ; k1 = ss(t / .16); k2 = np.clip((t - .20) / (t0 - .20 + .02), 0, 1.2) ** 1.8; vib = np.sin(t * 95 + q[2] * 6) * np.exp(-t / .12)
            du = side * .020 * k1 * near + .05 * k2 * (q[3] - .5); face = np.sign(v) * (abs(v) > half - .16)
            dv = face * (.012 * k1 * q[4] + (.26 if v > 0 else 0) * k2 * np.exp(-((zz - .62) / .38) ** 2) * (.35 + .65 * mid)) + (v > 0) * .05 * k2 * mid * (kind == 'fill') + (v < 0) * (abs(v) > half - .16) * .15 * k2 * max(0, zz - .1) ** 1.3
            dz = -.09 * k2 * mid * zz - .008 * k1 * q[5] * (zz > .5) + jump * (.030 * np.sin(np.pi * min(1, t / .20)) * (.4 + q[6]) * mid + .006 * vib * (t < .3))
            tilt = face * .16 * k2 * (zz - .60) * mid * 1.6 + jump * (.10 * (q[7] - .5) * k1 + .02 * vib * (t < .3)); roll = (q[6] - .5) * .10 * k1 * near + (q[1] - .5) * .16 * k2
            d = [0, 0, 0]; d[U], d[V], d[2] = du, dv * front, dz; ax = Vector((0, 0, 0)); ax[U] = 1; af = Vector((0, 0, 0)); af[V] = 1; sg = 1 if along == 0 else -1
            pts.append(((R0[i].translation + Vector(d)) * K, (Matrix.Rotation(tilt * sg * -front * (1 if along == 0 else 1), 4, ax) @ Matrix.Rotation(roll, 4, af) @ R0[i].to_3x3().to_4x4()).to_quaternion()))
        path.append(pts); free[i] = t0
    small = [.62 if c[2] > .93 * G and k == 'face' and np.sort(e)[1] < .12 else .72 if c[2] > .93 * G and k in ('face', 'slab') else .90 for _, k, c, e in B]
    dust = np.array([k == 'fill' and g.random() < .45 for _, k, *_ in B])
    for i, (o, kind, c, e) in enumerate(B):
        o.data.transform(Matrix.Scale(K * small[i], 4)); col.objects.link(o); r = o.rigid_body; r.type = 'ACTIVE'; r.collision_shape = 'CONVEX_HULL'; r.mass = max(.05, float(np.prod(np.maximum(e, .03))) * 900 * (.35 if kind == 'wood' else 1)); r.friction = 1.6; r.restitution = .02; r.use_margin = True; r.collision_margin = .015; r.linear_damping = .10; r.angular_damping = .72
        r.collision_collections = [not dust[i], bool(dust[i])] + [False] * 18; o.rotation_mode = 'QUATERNION'; last = None
        for f, (p, q) in enumerate(path[i], 1):
            o.location = p; o.rotation_quaternion = q; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
        r.kinematic = True; r.keyframe_insert('kinematic', frame=1); m = len(path[i]) - 1; r.keyframe_insert('kinematic', frame=m); r.kinematic = False; r.keyframe_insert('kinematic', frame=m + 1)
    # what goes to dust falls with the others and then through the ground: it only meets its own kind
    A = np.zeros((END + 1, n, 4, 4)); dg = bpy.context.evaluated_depsgraph_get()
    for f in range(1, END + 1):
        sc.frame_set(f); A[f] = [np.array(o.evaluated_get(dg).matrix_world) for o, *_ in B]
    A[..., :3, 3] /= K
    f = -1 if along == 0 else 1; v = A[..., V, 3] * f; A[..., U, 3] *= 1 + .5 * ss((v - half) / .40)      # what comes out in front fans out along the foot of the wall: a heap wider than the gap
    for k, a, b in ((U, .75, .35), (V, .85, .35)):      # nothing rolls far away: the picture stays small, and in the game loose stones fly besides (js/marks.js)
        x = A[..., k, 3]; A[..., k, 3] = np.where(np.abs(x) > a, np.sign(x) * (a + b * np.tanh((np.abs(x) - a) / b)), x)
    f = -1 if along == 0 else 1; x = A[..., V, 3] * f; A[..., V, 3] = f * np.where(x < -.62, -.62 - .22 * np.tanh((-x - .62) / .22), x)      # behind the wall they lie close
    z0 = np.array([c[2] for _, _, c, _ in B])[None] + .05; z = A[..., 2, 3]; A[..., 2, 3] = np.where(z > z0, z0 + .10 * np.tanh((z - z0) / .30), z)          # and nothing is thrown high: this is weight, not powder
    # the filling that would sink away comes to rest as low rubble, broad under the heap and before it: about as wide as the gap and half a piece on each side
    h = np.random.default_rng(9); twin = np.where(dust)[0]; twin = np.concatenate([twin, twin[h.random(len(twin)) < .5]])      # each has a twin or two, which lie within it until it strikes the ground
    for i in twin: o = B[i][0].copy(); o.data = o.data.copy(); o.data.transform(Matrix.Scale(.9, 4)); o.animation_data_clear(); sc.collection.objects.link(o); B.append((o, *B[i][1:])); small.append(small[i])
    A = np.concatenate([A, A[:, twin]], 1); dust = np.concatenate([dust, dust[twin]])
    for i in np.where(dust)[0]:
        low = np.where(A[1:, i, 2, 3] < .10)[0]
        if not len(low): continue
        f0 = max(low[0] + 1, int(.60 * HZ) + int(h.integers(0, 12))); p = A[f0, i].copy(); u = float(np.clip(h.normal(0, .52), -1.08, 1.08)); v = half + abs(h.normal(0, .30)) + .04 if abs(u) > .45 or h.random() < .6 else h.uniform(-half, half); e = max(B[i][3]) * .5; v = min(v, half + .72 - .3 * abs(u))
        for f in range(f0, END + 1): k = 1 - (1 - min(1, (f - f0) / 26)) ** 2; A[f, i] = p; A[f, i, U, 3] = p[U, 3] + (u - p[U, 3]) * k; A[f, i, V, 3] = p[V, 3] + (v * (-1 if along == 0 else 1) - p[V, 3]) * k; A[f, i, 2, 3] = p[2, 3] + (.045 - p[2, 3]) * k; A[f, i, :3, :3] = (Matrix.Rotation(2.2 * k * (i % 2 - .5), 3, 'Z') @ Matrix.Rotation(1.3 * k, 3, 'XY'[int(i) % 2])) @ Matrix(p[:3, :3].tolist())
    # (while they fall they are a little smaller than they are drawn: laid close they would burst apart)
    for o, *_ in B: o.animation_data_clear()
    bpy.ops.rigidbody.world_remove(); [bpy.data.objects.remove(o) for o in P]
    for i, (o, *_) in enumerate(B): o.data.transform(Matrix.Scale(1 / K / small[i], 4)); o.rotation_mode = 'QUATERNION'
    return A, dust


FRESH = dict(wall_a2=('#ffc27e', '#1c0a06'), wall_a3=('#fffaf0', '#1d1915'), wall_a4=('#ffb488', '#1e0806'))      # stone freshly split, and the dark of the crack


def cracks(name, G, half, along, t, s):
    """What the blow has torn into the face: from where it struck they run out to all sides, fresh stone on both lips. They ride on the stones as the face bulges, and end when it bursts."""
    if t > .55: return []
    g = np.random.default_rng(3); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); far = min(1, t / .20) ** .6; out = []; light, dark = (mat(c, .95) for c in FRESH[name]); to = Vector((0, 1, 0) if along == 0 else (-1, 0, 0))
    def deep(u, z):
        ok, p, *_ = s.ray_cast(dg, Vector((u, -3, z) if along == 0 else (3, u, z)), to); d = (-p[1] if along == 0 else p[0]) if ok else -9; return d if d > half - .22 else -9
    def at(u, z):          # over the joints, not down into them: the crack is one line
        d = max(deep(u + a, z + b) for a, b in ((0, 0), (.035, 0), (-.035, 0), (0, .03), (0, -.03))); return None if d < 0 else Vector((u, -d, z) if along == 0 else (d, u, z))
    lines = []
    for k in range(7):
        a = k * .898 + g.uniform(-.3, .3); u, z = 0, .52 * G; L = [(u, z)]
        for i in range(7):
            b = a + g.uniform(-.75, .75); d = g.uniform(.07, .12); u += math.cos(b) * d; z += math.sin(b) * d; L.append((u, z))
            if i == 3: lines.append((.55, [(u, z)] + [(u + math.cos(a + .9) * .08 * j, z + math.sin(a + .9) * .08 * j + g.uniform(-.02, .02)) for j in (1, 2, 3)]))
        lines.append((0, L))
    for late, L in lines:
        m = (far - late) / (1 - late) * (len(L) - 1)
        for i in range(len(L) - 1):
            if i >= m or not (abs(L[i + 1][0]) < .49 and .06 < L[i + 1][1] < .92 * G): break
            w = (1 - .55 * i / len(L)) * (.6 + .4 * far); p, q = at(*L[i]), at(*L[i + 1])
            if p is None or q is None or (p - q).length > .24: continue
            lip = Vector((0, 0, -.020 * w)) + to * .002; v = w * (1 - .4 / len(L)); out += [rod(p, q, .016 * w, dark, r2=.016 * v, seg=6), rod(p + lip, q + lip, .018 * w, light, r2=.018 * v, seg=6)]
    for o in out: o.visible_shadow = False
    return out


def pictures(name, along):
    fn, up, G, half, cols = STYLE[name]; frame = fit(262, up + 84, 128 if along == 0 else 134, up); W_, H_, AX, AY = frame; pa.rnd.seed(4 if name == 'wall_a2' else 40 + (3, 12)[along]); g = np.random.default_rng(5 + along)
    gr = scene(*frame); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 20)); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 2)); fn((3, 12)[along])
    B = bodies(gr, G, half, cols, along, g); A, dust = simulate(B, G, half, along, g); out = []
    z = A[END, ~dust, 2, 3]; lowest = A[END, :, 2, 3]; print(name, along, len(B), 'bodies, heap', round(float(np.quantile(z, .97)), 2), 'high; still moving', int((np.abs(A[END, :, :3, 3] - A[END - 20, :, :3, 3]).max(-1)[~dust] > .01).sum()))
    pick = [int(x) for x in SEE.split(',')] if SEE else range(len(TIMES))
    def take():
        trim(gr); rgb, cov, sh = W4.calm(render_layers)(gr, W_, H_); rgb, so = crisp(rgb, cov); rgb = np.clip(rgb, 0, 255)
        no = team_of(rgb); m = np.maximum(rgb[..., 0], rgb[..., 2])[no]; rgb[no] = np.stack([m, np.maximum(rgb[..., 1][no], m * .46), m * .42], -1)      # dark red stone in the blue shade is not the player's cloth
        return rgb, so, sh
    for i in pick:
        t = TIMES[i]; f = END if i == len(TIMES) - 1 else max(1, round(t * HZ))
        for k, (o, *_) in enumerate(B): o.matrix_world = Matrix(A[f, k].tolist()); o.hide_render = bool(A[f, k, 2, 3] < -.12)
        rods = cracks(name, G, half, along, t, s); out.append(take()); [bpy.data.objects.remove(o) for o in rods]
    wild = []
    if not SEE:          # nobody clears it away: grass takes the heap back, in two steps (manifest group "wilds", js/weathering.js)
        grass = [mat(c, .9) for c in ('#6d7c34', '#83903f', '#596a2c', '#a09a50')]
        for o in [o for o, *_ in B if o.hide_render]: bpy.data.objects.remove(o)
        for many in (26, 60):
            bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
            for _ in range(many):
                u, v = g.normal(0, .34), g.normal(.12, .42); p = (u, -v) if along == 0 else (v, u); ok, q, n, *_ = s.ray_cast(dg, Vector((*p, 5)), Vector((0, 0, -1)))
                if ok:
                    for _ in range(8): a, l = g.uniform(0, 6.28), g.uniform(.07, .16); b = q + Vector((g.uniform(-.05, .05), g.uniform(-.05, .05), -.01)); rod(b, b + Vector((math.cos(a) * l * .5, math.sin(a) * l * .5, l)), .011, grass[g.integers(4)], r2=.001, seg=4)
            wild.append(take())
    return out, frame, wild


def pack(fr, at, name, group, more, view=True):
    """All pictures on one sheet, and its entry for the manifest."""
    pal = palette_of([f[:2] for f in fr], 88); x = y = row = 0; pos, ims = [], []
    for f, (W_, H_, AX, AY) in zip(fr, at):
        im = sprite(*f, pal); b = im.getchannel('A').getbbox(); im = im.crop(b)
        if b[0] == 0 or b[1] == 0 or b[2] == W_ or b[3] == H_: print('CLIPPED', b, 'of', (W_, H_))
        if x + im.width > 2000: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); ims.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row)); [a.paste(im, p[:2]) for p, im in zip(pos, ims)]; save_png(a, os.path.join(OUT, name + '.png'))
    if not SEE: json.dump({'group': group, 'entry': {'file': name + '.png', 'pixel': DENS, 'frames': pos, **more}}, open(os.path.join(OUT, name + '.json'), 'w'))
    v = Image.new('RGBA', a.size, (98, 128, 58, 255)); v.alpha_composite(a); v.convert('RGB').save(os.path.join(OUT, name + '_view.png')); print('done', name, a.size, os.path.getsize(os.path.join(OUT, name + '.png')) >> 10, 'KB'); return pos


def main():
    fr = []; at = []; wl = []; wat = []
    for along in ([int(os.environ['WAY'])] if os.environ.get('WAY') else (0, 1)): f, frame, w = pictures(WHAT, along); fr += f; at += [frame] * len(f); wl += w; wat += [frame] * len(w)
    pos = pack(fr, at, WHAT + '_fall', 'falls', {'times': TIMES})
    if wl: pack(wl, wat, WHAT + '_wild', 'wilds', {'per': 2, 'of': pos[-1][2:]})
    os.path.exists(TMP) and os.remove(TMP)


if __name__ == '__main__': main()
