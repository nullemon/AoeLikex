"""The land of scenes 4 and 5: no bare plain. Relief, close turf, tufts with dry golden tips (tall in patches, trampled where men and horses go), rocks, bushes, groups of neem, khejri and date palms.
    m = Meadow(level=(y0, y1), box=(x0, x1, y0, y1), tracks=[y ...], n=tufts, eye=y of the camera's way)      m.high(x, y) height of the ground, level between y0 and y1 where hooves must meet it; m.go(t, ways) moves the grass
"""
from crowd import *
speck = EL.speck; ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
GREEN = [OF.lin(c) for c in ('#46642a', '#567233', '#3b5628', '#6a7a3c', '#4a5f36')]; GOLD = [OF.lin(c) for c in ('#cbb27c', '#b89c68', '#d8c698', '#a88c5c', '#bfae84')]


def grass_mat():
    n = OF.Mat('meadow'); c = n.col('c'); o = n.node('ObjectInfo', out=5); at = n.node('ObjectInfo', out=0); wet = n.map(n.noise(at, .085, 3, .55), .40, .60, kind='SMOOTHSTEP'); c = n.mix(wet, n.v('MULTIPLY', c, (.62, .98, .62)), n.v('MULTIPLY', c, (1.05, .97, .88))); c = n.v('SCALE', c, n.map(o, 0, 1, .72, 1.22)); t = n.node('BsdfTranslucent', n.mix(1., c, '#f2e2a0', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.62, Specular_IOR_Level=.25); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .45; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); return n.m


def blades(g, P, L, bend, wide, gold, seg=5, plume=0.):
    """many blades at once: roots P, lengths L; green at the foot, golden at the tip; plume: share with a feathery ear"""
    n = len(P); a = g.uniform(0, 6.283, n); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); s = np.stack([-d[:, 1], d[:, 0], 0 * a], 1); an = g.uniform(.04, .34, n); p = P.copy(); V, C = [], []; gr = np.array(GREEN)[g.randint(5, size=n)] * g.uniform(.6, 1.1, (n, 1)); go = np.array(GOLD)[g.randint(5, size=n)] * g.uniform(.75, 1.15, (n, 1)); dry = np.clip(gold + g.normal(size=n) * .25, 0, 1)[:, None]; way = []
    for h in range(seg):
        u = h / (seg - 1); w = wide * (1 - u * .9); V += [p - s * w[:, None], p + s * w[:, None]]; q = np.clip(dry * .30 + (u ** 1.7) * (.25 + .75 * dry), 0, 1); c = (gr * (1 - q) + go * q) * (.42 + .66 * u); C += [c, c]; way.append(p.copy()); an = an + bend / (seg - 1); p = p + (d * np.sin(an)[:, None] + [0, 0, 1] * np.cos(an)[:, None]) * (L / (seg - 1))[:, None]
    V, C = np.stack(V, 1).reshape(-1, 3), np.stack(C, 1).reshape(-1, 3); b = np.arange(n)[:, None, None] * 2 * seg; q = np.arange(seg - 1)[None, :, None] * 2; F = (b + q + np.array([0, 1, 3, 2])[None, None]).reshape(-1, 4)
    k = np.flatnonzero(g.rand(n) < plume)
    if len(k):      # the ear: small tilted leaves along the last fifth
        a0, a1 = way[-2][k], way[-1][k]; E, G = [], []
        for j in range(11): u = j / 10; c = a0 + (a1 - a0) * (.45 + .85 * u); r = g.normal(size=(len(k), 3)) * .55 + [0, 0, .9]; r /= np.linalg.norm(r, axis=1, keepdims=True); o = np.cross(r, g.normal(size=(len(k), 3))); o /= np.linalg.norm(o, axis=1, keepdims=True); l = (.050 * (1 - .6 * u) + .012); E.append(np.stack([c - o * .0022, c + o * .0022, c + r * l + o * .0008, c + r * l - o * .0008], 1)); G.append(np.repeat((np.array(GOLD[2]) * g.uniform(.95, 1.35, (len(k), 1)))[:, None], 4, 1))
        E, G = np.concatenate(E).reshape(-1, 3), np.concatenate(G).reshape(-1, 3); F = np.r_[F, np.arange(len(E)).reshape(-1, 4) + len(V)]; V, C = np.r_[V, E], np.r_[C, G]
    return V, F, C


class Meadow:
    def __init__(s, level, box, tracks, n, eye=None, sun=(180., 8.), wind=(-2.4, .8, 0), seed=6, turf=True, groves=(), bushes=(), fore=.20):
        import bpy; s.bpy = bpy; s.level, s.fore, s.wind = level, fore, OC.Wind(wind, .42, 2); g = np.random.RandomState(seed); x0, x1, y0, y1 = box; mat = grass_mat(); link = bpy.context.scene.collection.objects.link
        def data(V, F, C): o = OF.flat_mesh('blades', V, F, mat, cols=dict(c=C)); d = o.data; bpy.data.objects.remove(o); return d
        # the ground itself: fine near, wide beyond
        e = OF.earth_mat(); xs, ys = np.arange(x0 - 6, x1 + 6, .22), np.arange(y0 - 3, y1 + 25, .22); X, Y = np.meshgrid(xs, ys, indexing='ij'); OF.flat_mesh('ground', np.stack([X, Y, s.high(X, Y)], -1), OC.grid_faces(len(xs), len(ys)), e); q = np.sign(np.linspace(-1, 1, 221)) * np.abs(np.linspace(-1, 1, 221)) ** 3 * 4200; X, Y = np.meshgrid(q + (x0 + x1) / 2, q + (y0 + y1) / 2, indexing='ij'); near = (X > x0 - 5) & (X < x1 + 5) & (Y > y0 - 2) & (Y < y1 + 24); OF.flat_mesh('plain', np.stack([X, Y, s.high(X, Y) - 1.2 * near - .03], -1), OC.grid_faces(221, 221), e)
        worn = lambda x, y: np.max([np.exp(-((y - q) / .42) ** 2) for q in tracks], 0) if len(tracks) else 0 * y
        # turf: squares of short grass, close, laid side by side and turned
        if turf:
            K = []
            for k in range(5): m = 2300; P = np.c_[g.uniform(-1.12, 1.12, (m, 2)), np.full(m, -.015)]; K.append(data(*blades(g, P, .05 + .16 * g.rand(m) ** 1.6, g.uniform(.2, 1.3, m), g.uniform(.0016, .0032, m), .35 + .1 * k, 4)))
            for x in np.arange(x0, x1, 2.):
                for y in np.arange(y0, min(y1, 34), 2.): o = bpy.data.objects.new('turf', K[g.randint(5)]); link(o); X_, Y_ = x + g.uniform(-.2, .2), y + g.uniform(-.2, .2); hx, hy = float(s.high(X_ + .5, Y_) - s.high(X_ - .5, Y_)), float(s.high(X_, Y_ + .5) - s.high(X_, Y_ - .5)); o.location = (X_, Y_, float(s.high(X_, Y_))); a = g.randint(4) * math.pi / 2; from_ = __import__('mathutils').Matrix; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = __import__('mathutils').Vector((-hx, -hy, 1)).to_track_quat('Z', 'Y') @ __import__('mathutils').Quaternion((0, 0, 1), a); o.scale = (1, 1, g.uniform(.8, 1.25))
        # tufts that move: low, middle, tall with ears
        kinds = []
        for tall, cnt, r, w, gold, pl in ((.30, 60, .10, .0022, .45, 0.), (.52, 70, .11, .0024, .55, .06), (.95, 85, .13, .0026, .62, .42)):
            V_ = []
            for _ in range(5): m = int(cnt * g.uniform(.75, 1.3)); a, q = g.uniform(0, 6.283, m), r * g.rand(m) ** .6; V_.append(data(*blades(g, np.c_[q * np.cos(a), q * np.sin(a), np.full(m, -.02)], tall * g.uniform(.45, 1.12, m), g.uniform(.15, 1.05, m), g.uniform(.7, 1.3, m) * w, gold, 6, pl)))
            kinds.append(V_)
        m = n * 4; x = g.uniform(x0, x1, m); y = y0 + (y1 - y0) * g.rand(m) ** 1.75; p = np.stack([x, y, 0 * x + 3], -1); a = speck(p, .16); b = speck(p, .5); wn = worn(x, y); keep = g.rand(m) < (.35 + 1.1 * np.clip(b - .25, 0, 1)) * (1 - .55 * wn); x, y, a, b, wn = (q[keep][:n] for q in (x, y, a, b, wn)); k = np.where((a > .55) & (wn < .35), 2, np.where(a > .38, 1, 0)); k[wn > .5] = 0
        if eye is not None: d = np.abs(y - eye); k[d < 1.0] = 0; k[(y < -.75) & (k == 2)] = 1
        s.o, s.at = [], []
        for x_, y_, k_, w_ in zip(x, y, k, wn): o = bpy.data.objects.new('tuft', kinds[k_][g.randint(5)]); link(o); s.o.append(o); s.at.append((x_, y_, float(s.high(x_, y_)), g.uniform(0, 6.283), g.uniform(.72, 1.25) * (1 - .35 * w_)))
        s.at = np.array(s.at)
        # stones: gravel, and grey-brown rocks half sunk, never on a way
        r = OF.Mat('rock'); c = r.node('TexCoord', out=3); f = r.noise(c, 5., 8, .65); r.set(Base_Color=r.mix(r.map(f, .32, .68), '#6e5f4e', '#a08c70'), Roughness=.92, Normal=r.bump(r.f('ADD', f, r.f('MULTIPLY', r.noise(c, 22., 6, .7), .3)), .05, .9)); R_ = []
        for i in range(6):
            P, F = OF.ball((0, 0, 0), 1., 22); P = np.asarray(P); d = 1 + .55 * (speck(P + i * 7.3, 1.1) - .5) + .22 * (speck(P + i * 3.1, 2.9) - .5); P = P * d[:, None] * [1., g.uniform(.65, .9), g.uniform(.45, .7)]
            for _ in range(5): u = g.normal(size=3); u /= np.linalg.norm(u); h = g.uniform(.55, .8); P = P - np.maximum(P @ u - h, 0)[:, None] * u * .85      # broken faces
            o = OF.flat_mesh('rock', P, F, r.m); R_.append(o.data); bpy.data.objects.remove(o)
        for i in range(420):
            x_, y_ = g.uniform(x0, x1), y0 + (y1 - y0) * g.rand() ** 1.5; big = g.rand() ** 5; z = .035 + .42 * big
            if any(abs(y_ - q) < .55 + z for q in tracks) or (eye is not None and abs(y_ - eye) < .5 + z): continue
            o = bpy.data.objects.new('rock', R_[g.randint(6)]); link(o); o.location = (x_, y_, float(s.high(x_, y_)) - .12 * z); o.rotation_euler = (g.normal() * .2, g.normal() * .2, g.uniform(0, 6.28)); o.scale = (z,) * 3
        # bushes and trees in groups
        G = LA.Grove(9 + seed); s.grove = G; [s.prune(d[1]) for q in G.k.values() for d in q]
        for x_, y_, z in bushes: G.put('bush', x_, y_, z * g.uniform(.8, 1.2), g.uniform(0, 6.28), g.randint(9), float(s.high(x_, y_)))
        for x_, y_, what in groves:
            for i, q in enumerate(what): a = i * 2.4 + g.uniform(0, 1); d = 0 if i == 0 else 3.2 + 1.5 * i ** .7; u, v = x_ + d * math.cos(a), y_ + .7 * d * math.sin(a); G.put(dict(n='neem', k='khejri', d='date', b='bush')[q], u, v, g.uniform(.8, 1.2) * (1.3 if q == 'b' else 1), g.uniform(0, 6.28), g.randint(9), float(s.high(u, v)))

    def prune(s, me, k=9):
        """leaves that hang alone in the air beside the crown fall away"""
        import bmesh; from scipy.spatial import cKDTree
        V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); c = V.reshape(-1, 4, 3).mean(1); d = cKDTree(c).query(c, k=k)[0][:, -1]; bad = d > 2.1 * np.median(d)
        if bad.any(): bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(bad)], context='FACES'); bm.to_mesh(me); bm.free()
    def high(s, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); p = np.stack([x, y, 0 * x], -1); a, b = s.level; far = ss(y, b, b + 9); fore = ss(-y, -a, -a + 1.5); d = np.hypot(x, y); wide = 1 + 5 * ss(d, 120, 900)
        return -.030 * speck(p, 1.3) + far * (2.3 * (speck(p, .030) - .36) * wide + .45 * (speck(p, .13) - .5)) + fore * s.fore * (.25 + 1.5 * np.clip(speck(p, .33) - .3, 0, 1))
    def settle(s, objs):
        """trees that were planted by others stand on this ground"""
        s.bpy.context.view_layer.update()
        for o in objs:
            if o.name.startswith('tree'): w = o.matrix_world.translation; o.location.z += float(s.high(w.x, w.y)) - .06 - w.z
    def go(s, t, tracks=()):
        """wind over the grass; it gives way where a horse has just gone. tracks: (x, y) of every horse now"""
        from mathutils import Matrix
        P = s.at[:, :3]; w = .5 * s.wind(P + [0, 0, .3], t) + .5 * s.wind(P + [0, 0, .3], t - .25); l = np.linalg.norm(w[:, :2], axis=1); an = np.minimum(.016 * l ** 1.5, .6)[:, None] * w[:, :2] / (l[:, None] + 1e-6)
        for x, y in tracks: d = x + .7 - P[:, 0]; sd = P[:, 1] - y; k = np.exp(-(sd / .42) ** 2) * np.clip(d / .5, 0, 1) * np.exp(-np.maximum(d - .8, 0) / 5.); an = an + np.c_[.55 * k, .75 * k * np.sign(sd) * np.exp(-np.abs(sd) / .5)]
        m = np.linalg.norm(an, axis=1); m2 = np.minimum(m, 1.25); ax = np.c_[-an[:, 1], an[:, 0]] / (m[:, None] + 1e-9); c, q = np.cos(m2), np.sin(m2); ca, sa = np.cos(s.at[:, 3]), np.sin(s.at[:, 3]); k = s.at[:, 4]; x, y = ax.T; z = 0 * x
        Rm = np.stack([np.stack([c + x * x * (1 - c), x * y * (1 - c), y * q], -1), np.stack([x * y * (1 - c), c + y * y * (1 - c), -x * q], -1), np.stack([-y * q, x * q, c], -1)], 1); Rz = np.stack([np.stack([ca, -sa, z], -1), np.stack([sa, ca, z], -1), np.stack([z, z, z + 1], -1)], 1); M = np.zeros((len(k), 4, 4)); M[:, :3, :3] = (Rm @ Rz) * k[:, None, None]; M[:, :3, 3] = P; M[:, 3, 3] = 1
        for o, m_ in zip(s.o, M): o.matrix_world = Matrix(m_.tolist())
