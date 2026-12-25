"""The country of the opening film: dry fields and thorn trees below the Aravalli hills, a hill fort in the evening haze, and the army on the road. Used by opening_film.py.

    haze(far, low, deep)     lays the evening air over every material: distant things take the colour of the sky behind them; low: a layer of dust over the ground
    hills(), fort(), Grove   ridges, walls on a crest, khejri, neem and wild date palms, all grown here
    Column                   marching men with spears and flags, in several sizes and steps, set down many times
"""
import math
import numpy as np
from opening_film import *
import opening_army as OA
from opening_people import lin3


# ------------------------------------------------------------------ air
def haze(sun, far=1500., low=190., deep=3.2, strength=.32, eye=1., glow=1., clear=0.):
    """Exact and free of noise: each surface is mixed with the light of the sky at the horizon in its direction, by the length of air before it."""
    import bpy
    for m in list(bpy.data.materials):
        if not m.node_tree or m.name.startswith('dust'): continue
        n = Mat.__new__(Mat); n.m, n.N, n.L = m, m.node_tree.nodes, m.node_tree.links; o = next((k for k in n.N if k.type == 'OUTPUT_MATERIAL'), None)
        if not o or not o.inputs[0].links: continue
        src = o.inputs[0].links[0].from_socket; g = n.node('NewGeometry').node; cd = n.node('CameraData').node; d = n.f('MAXIMUM', n.f('SUBTRACT', cd.outputs['View Distance'], clear), 0.); z = n.node('SeparateXYZ', g.outputs['Position']).node.outputs[2]; dz = n.f('SUBTRACT', z, eye); away = n.f('GREATER_THAN', n.f('ABSOLUTE', dz), .06); z = n.f('ADD', n.f('MULTIPLY', z, away), n.f('MULTIPLY', n.f('SUBTRACT', 1., away), eye + .06)); dz = n.f('SUBTRACT', n.f('MAXIMUM', z, -1.), eye); av = n.f('DIVIDE', n.f('MULTIPLY', n.f('SUBTRACT', math.exp(-eye / deep), n.f('EXPONENT', n.f('DIVIDE', n.f('MAXIMUM', z, -1.), -deep))), deep), dz)
        fac = n.f('SUBTRACT', 1., n.f('EXPONENT', n.f('MULTIPLY', n.f('ADD', n.f('DIVIDE', d, far), n.f('MULTIPLY', n.f('DIVIDE', d, low), av)), -1.))); fac = n.f('MULTIPLY', fac, n.node('LightPath'))
        w = n.v('SCALE', g.outputs['Incoming'], -1.); sx = n.node('SeparateXYZ', w).node.outputs; dr = n.node('CombineXYZ', sx[0], sx[1], n.f('MAXIMUM', sx[2], .035)); k = n.N.new('ShaderNodeTexSky'); sky_like(k, sun)
        for s in k.inputs:
            if s.name == 'Vector': s.enabled and n.L.new(dr, s)
        warm = n.mix(n.map(d, 15., 700., .55, .0), k.outputs[0], n.v('MULTIPLY', k.outputs[0], (1.10, .93, .74))); e = n.node('Emission', warm, strength * glow); x = n.N.new('ShaderNodeMixShader'); n.L.new(fac, x.inputs[0]); n.L.new(src, x.inputs[1]); n.L.new(e, x.inputs[2]); n.L.new(x.outputs[0], o.inputs[0])


# ------------------------------------------------------------------ hills
def ridge(y0, wide, peak, x0, x1, seed, n=(520, 90), base='#6f6546', rock='#8a7358', lift=0.):
    """One range of old worn hills: a long crest with saddles, spurs running down, gullies, thorn scrub."""
    X, V = np.meshgrid(np.linspace(x0, x1, n[0]), np.linspace(-1, 1, n[1]), indexing='ij'); Y = y0 + V * wide; p = np.stack([X, Y, 0 * X + seed * 13.7], -1); s = 1 / wide; Y = Y + (speck(p, .5 * s) - .5) * wide * .5
    crest = .30 + .95 * speck(p * [1, 0, 1], .45 * s) * (.55 + .8 * speck(p * [1, 0, 1], 1.3 * s)); prof = np.clip(1 - np.abs(V) ** 1.15, 0, 1); q, a, f = 0, .5, 1.6 * s
    for _ in range(6): r = 1 - np.abs(2 * speck(p + [0, 0, 9.1 * _], f) - 1); q = q + a * r * r; a *= .5; f *= 2.05
    Z = lift - 2 + peak * crest * prof * (.50 + .62 * q); n_ = Mat('hill'); P = n_.node('TexCoord', out=3); N = n_.node('SeparateXYZ', n_.node('NewGeometry', out=1)).node.outputs[2]; a = n_.noise(P, 7. * s, 8, .62); b = n_.noise(P, 60. * s, 5, .7); scr = n_.map(n_.noise(P, 170. * s, 3, .6), .47, .60); c = n_.mix(n_.map(a, .35, .65), base, '#857553'); c = n_.mix(n_.map(N, .62, .82, .85, .0), c, rock); c = n_.mix(n_.f('MULTIPLY', scr, .75), c, '#3d4028'); c = n_.mix(n_.map(b, .5, .75, 0, .35), c, '#a08c66'); n_.set(Base_Color=c, Roughness=1., Specular_IOR_Level=.1, Normal=n_.bump(n_.f('ADD', n_.f('MULTIPLY', a, 9.), n_.f('MULTIPLY', b, 2.2)), 1., .8)); flat_mesh('hill', np.stack([X, Y, Z], -1), OC.grid_faces(*n), n_.m); return X, Y, Z


def fort(X, Y, Z, x0, x1, seed=5, high=9.):
    """A hill fort along the crest: walls that climb with the ridge, round towers, a palace with kiosks at the highest point."""
    g = np.random.RandomState(seed); V, F = [], []; off = [0]
    def add(v, f): V.append(np.asarray(v, float)); F.append(np.asarray(f) + off[0]); off[0] += len(v)
    def merlon(x, y, z, w, h, turn):
        a = np.array([(-.5, 0), (.5, 0), (.5, .55), (.30, .86), (0, 1), (-.30, .86), (-.5, .55)]) * [w, h]; n = len(a); q = np.concatenate([np.c_[a[:, 0], np.full(n, e), a[:, 1]] for e in (-.4, .4)]); c, s = math.cos(turn), math.sin(turn); q = np.c_[q[:, 0] * c - q[:, 1] * s + x, q[:, 0] * s + q[:, 1] * c + y, q[:, 2] + z]; k = np.arange(1, n - 1); add(q, np.concatenate([np.stack([0 * k, k, k + 1, k + 1], 1), np.stack([0 * k + n, k + 1 + n, k + n, k + n], 1), np.stack([np.arange(n), (np.arange(n) + 1) % n, (np.arange(n) + 1) % n + n, np.arange(n) + n], 1)]))
    def tower(x, y, z, r, h):
        q = np.array((-16, 0, h * .7, h * .78, h * .8, h)); P, f = OA.tube(np.c_[0 * q + x, 0 * q + y, z + q], np.array((1.35, 1.10, 1.0, 1.08, 1.02, 1.0)) * r, 26); add(P, f); n = max(int(2 * math.pi * r / 1.9), 8); [merlon(x + r * .95 * math.cos(a), y + r * .95 * math.sin(a), z + h - .1, 1.3, 1.7, a + math.pi / 2) for a in np.arange(n) * 2 * math.pi / n]
    def box(x, y, z, a, b, h): c = np.array([(i, j, k) for k in (-14, h) for i, j in ((-a, -b), (a, -b), (a, b), (-a, b))], float) + [x, y, z]; add(c, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    def kiosk(x, y, z, r):
        for i in range(8): a = i * math.pi / 4; P, f = OA.tube([(x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), z + q) for q in (0, r * 1.5)], [r * .09] * 2, 5); add(P, f)
        q = np.array([(1.5, 1.25), (1.56, 1.28), (1.62, .98), (1.85, .96), (2.15, .84), (2.42, .58), (2.62, .24), (2.75, .07), (3.1, .01)]) * r; P, f = OA.tube([(x, y, z + k) for k, _ in q], q[:, 1], 18); add(P, f)
    i0 = np.where((X[:, 0] >= x0) & (X[:, 0] <= x1))[0]; m = Z.shape[1] // 2; line = []
    for i in i0[::3]: j = m - 6 + int(np.argmax(Z[i, m - 6:m + 6])); j -= 3; line.append((X[i, j], Y[i, j], Z[i, j]))
    line = np.array(line); from scipy.ndimage import gaussian_filter1d as gf; line = gf(line, 1.2, axis=0, mode='nearest'); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; at = lambda q: np.array([np.interp(q, d, line[:, k]) for k in range(3)]); q = 0.; ts = [0.]
    while q < d[-1] - 25: q += g.uniform(32, 60); ts.append(min(q, d[-1]))
    for a, b in zip(ts, ts[1:]):
        n = max(int((b - a) / 6), 1); K = [at(a + (b - a) * k / n) for k in range(n + 1)]
        for p, q_ in zip(K, K[1:]):
            e = V3(q_[1] - p[1], p[0] - q_[0], 0); e /= np.linalg.norm(e); h = high * .8; add([p - e + [0, 0, -14], p + e + [0, 0, -14], p + e + [0, 0, h], p - e + [0, 0, h], q_ - e + [0, 0, -14], q_ + e + [0, 0, -14], q_ + e + [0, 0, h], q_ - e + [0, 0, h]], [(0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2)]); l = np.linalg.norm(q_ - p)
            for u in np.arange(.9, l, 1.9):
                if g.rand() > .05: c = p + (q_ - p) * u / l; merlon(*(c + [0, 0, h - .1]), 1.35, 1.7, math.atan2(q_[1] - p[1], q_[0] - p[0]))
    for q in ts: tower(*at(q), g.uniform(4., 6.), high * g.uniform(1.05, 1.35))
    top = line[np.argmax(line[:, 2])]; bx = 0
    for a, b, h in ((13, 8, 15), (9, 9, 20), (15, 7, 13), (7, 7, 24), (12, 8, 16)): x, y = top[0] - 45 + bx + a, top[1] + 14; z = top[2] + 1; box(x, y, z, a, b, h); bx += 2 * a + g.uniform(-3, 4); box(x, y, z + h, a * 1.03, b * 1.04, .7); [kiosk(x + e * a * .8, y - b * .75, z + h + .6, g.uniform(1.7, 2.3)) for e in ((-1, 1) if a > 8 else (0,))]
    n = Mat('fort'); P = n.node('TexCoord', out=3); a = n.noise(P, .10, 6, .65); b = n.noise(n.v('MULTIPLY', P, (.5, .5, .05)), 1., 4); n.set(Base_Color=n.mix(n.map(b, .40, .68), n.mix(n.map(a, .35, .65), '#a5835a', '#bd9c70'), '#64533e'), Roughness=.95); return flat_mesh('fort', np.concatenate(V), np.concatenate(F), n.m, smooth=False)


# ------------------------------------------------------------------ trees
class Grove:
    """khejri: gnarled, open, lopped, with fine drooping leaves; neem: a full round crown; date: wild date palm. Several of each, no two placed alike."""
    def __init__(s, seed=5):
        bark, n = plain('bark', '#4f4033', .95, .03, 9), Mat('leaf'); c = n.col('c'); tr = n.node('BsdfTranslucent', n.mix(1., c, '#eef09a', 'MULTIPLY')); n.set(Base_Color=c, Roughness=.6, Specular_IOR_Level=.3); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .42; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(tr, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); s.k = {}; s.bark, s.leaf = bark, n.m; g = np.random.RandomState(seed)
        for kind, cnt in (('khejri', 4), ('neem', 3), ('date', 2), ('bush', 3)): s.k[kind] = [s.grow(kind, np.random.RandomState(seed * 100 + 17 * i + len(kind))) for i in range(cnt)]

    def grow(s, kind, g):
        import bpy
        P, F, off, tips = [], [], 0, []
        def pipe_(c, r, seg=7): nonlocal off; v, f = OA.tube(c, r, seg); P.append(v); F.append(f + off); off += len(v)
        def bough(a, d, l, r, deep, last, wild):
            m = 7; pts = [np.array(a, float)]; q = np.array(d, float); q /= np.linalg.norm(q)
            for _ in range(m): q = q + g.normal(size=3) * wild + [0, 0, .04]; q /= np.linalg.norm(q); pts.append(pts[-1] + q * l / m)
            pipe_(pts, np.linspace(r, r * .55, m + 1), 9 if deep == 0 else 5); [tips.append((pts[i], l)) for i in ((3, 5, 7) if deep >= last - 1 else (7,)) if deep >= last - 1]
            if deep < last:
                for _ in range(g.randint(3, 5)): i = g.randint(3, m + 1); u = g.normal(size=3); u -= q * (u @ q); u /= np.linalg.norm(u); bough(pts[i], q * .55 + u * g.uniform(.5, 1.0) + [0, 0, .18], l * g.uniform(.55, .78), r * .5, deep + 1, last, wild)
        if kind == 'date':
            h = g.uniform(5.5, 8.5); z = np.linspace(0, 1, 40); cv = np.stack([.35 * z * z * g.normal(), .35 * z * z * g.normal(), h * z], 1); pipe_(cv, .17 * (1 - .22 * z) * (1 + .10 * (np.arange(40) % 2)) + .10 * np.exp(-z * 12), 12); top = cv[-1]; L, C = [], []
            for i in range(46):
                a = i * 2.39996; el = math.radians(np.interp(i, [0, 12, 30, 45], [78, 45, 5, -42])) + g.normal() * .08; ln = g.uniform(1.9, 2.5) * (1 - .25 * (i < 6)); d = V3(math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)); u = np.linspace(0, 1, 26)[:, None]; r = top + d * ln * u + V3(0, 0, -1) * (.55 + .3 * g.rand()) * u ** 2 * ln * .55; pipe_(r[::4], np.linspace(.018, .005, len(r[::4])), 4); T = np.gradient(r, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S_ = np.cross(T, (0, 0, 1)); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-6; up = np.cross(S_, T); dry = i > 38
                for j in range(3, 26):
                    for sd in (1, -1): w = .34 * math.sin(math.pi * min(j / 26 + .12, 1)) ** .6 * g.uniform(.8, 1.1); e = S_[j] * sd * .78 + T[j] * .55 + up[j] * .28; e /= np.linalg.norm(e); o = T[j] * .013; L += [r[j] - o, r[j] + o, r[j] + e * w + o * .1, r[j] + e * w]; C += [lin('#6d5a38' if dry else ('#5a6638', '#66703f', '#4e5a34')[g.randint(3)]) * g.uniform(.7, 1.15)] * 4
            L, C = np.array(L), np.array(C)
        else:
            if kind == 'bush': [bough((0, 0, -.05), (g.normal(), g.normal(), 1.), g.uniform(.6, 1.0), .022, 1, 2, .22) for _ in range(9)]
            elif kind == 'khejri':
                h = g.uniform(1.5, 2.4); c = np.cumsum(np.r_[[[0, 0, -.2]], np.c_[g.normal(size=(6, 2)) * .10, np.full(6, (h + .2) / 6)]], 0); pipe_(c, np.linspace(.26, .19, 7) * g.uniform(.9, 1.2), 11); [bough(c[g.randint(4, 7)], (math.cos(a) * .85, math.sin(a) * .85, g.uniform(.5, 1.5)), g.uniform(1.5, 2.3), .115, 0, 2, .20) for a in np.arange(6) * 1.05 + g.uniform(0, 6)]
            else:
                h = g.uniform(2.4, 3.2); c = np.cumsum(np.r_[[[0, 0, -.2]], np.c_[g.normal(size=(6, 2)) * .06, np.full(6, (h + .2) / 6)]], 0); pipe_(c, np.linspace(.34, .25, 7), 12); [bough(c[-1 - (i % 2)], (math.cos(a) * w, math.sin(a) * w, 1.), g.uniform(2.6, 3.4), .15, 0, 2, .13) for i, (a, w) in enumerate(zip(np.arange(9) * 2.4 + g.uniform(0, 6), (.2, .5, .7, .9, 1.1, .6, .8, 1.0, .35)))]
            n = dict(bush=4200, khejri=17000, neem=24000)[kind]; Q = np.array([t[0] for t in tips]); i = g.randint(len(Q), size=n); sp = dict(bush=.15, khejri=.30, neem=.46)[kind]; c0 = Q[i] + g.normal(size=(n, 3)) * sp * [1, 1, .72]; c0[:, 2] -= .10 * (kind != 'bush'); u = g.normal(size=(n, 3)) + [0, 0, -.8]; u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(u, g.normal(size=(n, 3))); v /= np.linalg.norm(v, axis=1, keepdims=True); sz = g.uniform(.05, .115, n)[:, None] * dict(bush=.26, khejri=.50, neem=.80)[kind]; L = np.stack([c0 - u * sz, c0 - v * sz * .34, c0 + u * sz, c0 + v * sz * .34], 1).reshape(-1, 3); pal = [lin(q) for q in dict(bush=('#77704a', '#5f6038', '#8a7a50'), khejri=('#66703f', '#737a48', '#565f35'), neem=('#4f6330', '#5d7036', '#6f7a3c', '#435428'))[kind]]; C = np.repeat(np.array(pal)[g.randint(len(pal), size=n)] * g.uniform(.65, 1.2, (n, 1)), 4, 0)
        w = flat_mesh('wood', np.concatenate(P), np.concatenate(F), s.bark); l = flat_mesh('leaves', L, np.arange(len(L)).reshape(-1, 4), s.leaf, cols=dict(c=C), smooth=False); d = (w.data, l.data); [bpy.data.objects.remove(o) for o in (w, l)]; return d
    def put(s, kind, x, y, size=1., turn=0., i=0, z=None):
        import bpy
        for d in s.k[kind][i % len(s.k[kind])]: o = bpy.data.objects.new('tree', d); bpy.context.scene.collection.objects.link(o); o.location = (x, y, (float(height(np.array(x), np.array(y))) if z is None else z) - .06); o.rotation_euler = (0, 0, turn); o.scale = (size,) * 3


# ------------------------------------------------------------------ stuffs for people and their things
def stuffs():
    M = {}
    def m(name, rough, bump=(0, 0), **k): n = Mat(name); r = n.attr('rest'); c = n.col('c'); q = {}; h = n.noise(r, bump[1], 5, .62) if bump[0] else None; n.set(Base_Color=n.v('SCALE', c, n.map(h, .3, .7, .72, 1.18)) if h else c, Roughness=rough, **({'Normal': n.bump(h, bump[0], 1.)} if h else {}), **k); M[name] = n.m; return n
    m('skin', .55, (.004, 60.), Subsurface_Weight=.08, Subsurface_Radius=(.02, .008, .004)); m('cloth', .92, (.012, 26.), Sheen_Weight=.08); m('quilt', .95, (.02, 18.)); m('plates', .5, (.012, 70.), Metallic=.5); m('iron', .38, (.003, 40.), Metallic=.9); m('mail', .5, (.012, 150.), Metallic=.8); m('hair', .7, (.01, 120.)); m('eye', .1); m('wood', .7, (.004, 40.)); m('leather', .5, (.004, 50.)); m('brass', .32, (.002, 40.), Metallic=.95); m('rope', .95, (.006, 110.)); 
    # a horse's coat: short hair lying back, muscles and veins under thin skin, sweat dark on neck and flank, dust below
    n = Mat('coat'); r = n.attr('rest'); c = n.col('c'); w = n.v('ADD', r, n.v('SCALE', n.noise(r, 2.6, 2, out=1), .12)); hair = n.noise(n.v('MULTIPLY', w, (34., 150., 120.)), 1., 4, .6); mus = n.noise(n.v('MULTIPLY', w, (4.2, 5., 7.5)), 1., 2, .4); vein = n.map(n.f('ABSOLUTE', n.f('SUBTRACT', n.noise(n.v('MULTIPLY', w, (5., 7., 9.)), 1., 3, .5), .5)), 0, .020, 1., 0.); amt = n.map(n.noise(r, 2.1, 2), .48, .64); x = n.node('SeparateXYZ', r).node.outputs
    sweat = n.f('MULTIPLY', n.map(n.noise(r, 4., 4, .6), .46, .60), n.map(x[0], .25, .75)); tone = n.f('MULTIPLY', n.map(n.noise(r, 3., 5, .65), .3, .7, .70, 1.22), n.map(hair, .3, .7, .66, 1.30)); tone = n.f('MULTIPLY', tone, n.map(sweat, 0, 1, 1., .52)); h = n.f('ADD', n.f('MULTIPLY', mus, .030), n.f('ADD', n.f('MULTIPLY', hair, .0022), n.f('MULTIPLY', n.f('MULTIPLY', vein, amt), .0030)))
    dirt = n.f('MULTIPLY', n.map(x[2], .35, 1.25, 1., .12), n.map(n.noise(r, 7., 5, .7), .42, .66, 0, .6)); n.set(Base_Color=n.mix(dirt, n.v('SCALE', c, tone), '#957a5c'), Roughness=n.map(sweat, 0, 1, .56, .40), Specular_IOR_Level=.30, Sheen_Weight=.10, Sheen_Roughness=.4, Normal=n.bump(h, 1., .9)); M['coat'] = n.m
    # the saddle cloth: quilted in lozenges, block-printed with small flowers, rubbed and dusty
    n = Mat('housing'); r = n.attr('rest'); c = n.col('c'); x = n.node('SeparateXYZ', n.v('ADD', r, n.v('SCALE', n.noise(r, 5., 2, out=1), .012))).node.outputs; k = 2 * math.pi / .105; u, v_ = n.f('MULTIPLY', n.f('ADD', x[0], x[2]), k / 2), n.f('MULTIPLY', n.f('SUBTRACT', x[0], x[2]), k / 2); su, sv = n.f('ABSOLUTE', n.f('SINE', u)), n.f('ABSOLUTE', n.f('SINE', v_)); d = n.f('MULTIPLY', su, sv); seam = n.f('MINIMUM', su, sv)
    petal = n.f('MULTIPLY', n.map(d, .74, .80), n.map(d, .93, .96, 1., .15)); wear = n.map(n.noise(r, 9., 5, .7), .38, .62, .25, 1.); base = n.v('SCALE', c, n.map(n.noise(r, 5., 5, .65), .3, .7, .62, 1.2)); base = n.mix(n.f('MULTIPLY', petal, n.f('MULTIPLY', wear, .85)), base, '#d3bd8c'); base = n.mix(n.map(n.noise(r, 3.5, 5, .7), .48, .70, 0, .45), base, '#8d7456'); n.set(Base_Color=base, Roughness=.93, Sheen_Weight=.10, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', n.f('POWER', seam, .5), .010), n.f('MULTIPLY', n.noise(r, 70., 3), .0025)), 1., 1.)); M['housing'] = n.m; return M


class Troupe:
    """Members of opening_army.py shown in Blender: all parts of one material are one mesh, which keeps the scene light."""
    def __init__(s, member, M, name='man'):
        st = member.static(); s.e = member; s.g = []
        for mat in sorted({p['mat'] for p in st}):
            ids = [i for i, p in enumerate(st) if p['mat'] == mat]; off, F = 0, []
            for i in ids: F.append(np.asarray(st[i]['F']) + off); off += len(st[i]['rest'])
            R_ = np.concatenate([st[i]['rest'] for i in ids]); s.g.append((ids, Mover(flat_mesh(name + mat, R_, np.concatenate(F), M[mat], dict(rest=R_), dict(c=np.concatenate([st[i]['col'] for i in ids]))))))
        s.ob = [m.o for _, m in s.g]
    def to(s, k): a, b = s.e.at(k), s.e.at(k + 1); [m.to(np.concatenate([a[i] for i in ids]), np.concatenate([b[i] for i in ids])) for ids, m in s.g]


class FarBull:
    """Another elephant of the army, far off in the dust: the same animal and walk, at its own time, with mahout and drummers."""
    def __init__(s, walk, phase, x, y, M, seed):
        from opening_elephant import Walk, Bull, NT, TB, frame, move, rot
        w = Walk(walk.T * (1 + .055 * seed), walk.L * (1 + .02 * seed), t0=-phase * walk.T, x0=0., seed=seed + 5, heavy=walk.heavy); w.x0 = -w.v * phase * walk.T; s.x, s.y = x, y; b = s.b = Bull(w, .04, CAST, None, None, seed + 3); S = b.S; V, N = S['V'], S['N']; s.B = []
        for k in range(100):
            t = k / FPS; B = w.pose(t); H = B['head']; P = b.trunk_goal(H, t); side = H[:3, 1]
            for i in range(NT): M1 = frame(P[i], P[i + 1], side); M0 = frame(b.nodes[i], b.nodes[i + 1]); side = M1[:3, 1]; M1[:3, 3] = (P[i] + P[i + 1]) / 2; M0[:3, 3] = (b.nodes[i] + b.nodes[i + 1]) / 2; B['t%d' % i] = M1 @ np.linalg.inv(M0)
            s.B.append(np.array([B[j] for j in b.J]))
        X, Y, Z = V.T; cl = (abs(X + .16) < .84) & (Z > 1.30) & ((abs(Y) > .30) | (Z > 2.3)); edge = cl & ((abs(X + .16) > .74) | (Z < 1.42)); C = np.repeat(lin3('#6f6256')[None], len(V), 0) * (.8 + .5 * speck(V, 3.))[:, None]; C[cl] = lin3(('#7a1f18', '#2a3a5a')[seed % 2]); C[edge] = lin3('#b98a3a'); s.rest = (V + N * .03 * cl[:, None]).astype(np.float32); s.sk = Skin(s.rest, S['W']); s.hide = Mover(flat_mesh('farbull', s.rest, S['faces'], M['cloth'], dict(rest=V), dict(c=C))); s.stiff = []; J = b.J
        for sd in (1, -1):
            P = ear(sd); o = flat_mesh('farear', P, OC.grid_faces(EU, EV), M['cloth'], dict(rest=P), dict(c=np.repeat(lin3('#76695e')[None], len(P), 0))); s.stiff.append((o, J.index('head'))); c, r = tusk(sd); P, F = OA.tube(c, r, 10); s.stiff.append((flat_mesh('fartusk', P, F, M['skin'], dict(rest=P), dict(c=np.repeat(lin3('#cfb98f')[None], len(P), 0))), J.index('head')))
        P, F = OA.tube(TAIL, np.linspace(.07, .03, len(TAIL)), 8); s.stiff.append((flat_mesh('fartail', P, F, M['cloth'], dict(rest=P), dict(c=np.repeat(lin3('#5b524b')[None], len(P), 0))), J.index('pelvis'))); s.crew = Troupe(OA.Howdah(s.B, J, seed), M, 'farcrew'); s.off = np.array((x, y, 0.))
    def to(s, k):
        s.hide.to(s.sk(s.B[k]) + s.off, s.sk(s.B[k + 1]) + s.off); T_ = np.eye(4); T_[:3, 3] = s.off; [rail(o, (T_ @ s.B[k][j], T_ @ s.B[k + 1][j])) for o, j in s.stiff]; a, b = s.crew.e.at(k), s.crew.e.at(k + 1); [m.to(np.concatenate([a[i] for i in ids]) + s.off, np.concatenate([b[i] for i in ids]) + s.off) for ids, m in s.crew.g]


FLAGS = [(3.1, 1.9, 1.25, '#8f5a1c', 21), (3.4, 2.2, 1.3, '#7a1f18', 22), (2.9, 1.7, 1.1, '#b08a3c', 23), (3.3, 2.1, 1.2, '#5a2540', 24)]      # pole above the hand, length, height, colour, seed
def army_flags(v=1.): return [Flag(foot=(0, 0, 0), top=h + .12, long=l, high=a, end=.45, cut=.2, wind=OC.Wind((3.2 - v + .5 * k, 1.4 - .5 * k, 0), .4 + .1 * k, sd + 30 * k), seed=sd + 30 * k, nu=33, nv=21, live=1.1 + .15 * k) for k in (0, 1) for h, l, a, _, sd in FLAGS]      # every colour twice, each cloth in its own wind


class Column:
    """places: (variant, dx, dy); variants 0 to men-1 carry spears, the rest flags (every colour twice). No two variants walk at the same speed."""
    OWN = (1., .91, 1.07, .96, 1.12, .88, 1.03, .94, 1.09, 1.05, .93, .99, 1.10, .90, 1.02, .96, 1.07)
    def __init__(s, places, cloth, M, men=9, v=1., seed=0):
        import bpy
        s.v = v; F_ = (FLAGS + FLAGS)[:len(cloth)]; s.t = [Troupe(OA.Foot(20 + seed + i, 0, 0, v * s.OWN[i]), M) for i in range(men)] + [Troupe(OA.Foot(60 + seed + i, 0, 0, v * s.OWN[men + i], flag=f[0]), M) for i, f in enumerate(F_)]; s.men = men; s.cloth = cloth; s.f = []
        for i, f in enumerate(F_): q = cloth[i]; s.f.append(Mover(flat_mesh('armyflag', q[0], OC.grid_faces(33, 21), flag_plain('armyflag%d' % i, f[3])))); s.t[men + i].ob.append(s.f[-1].o)
        cs = []
        for t in s.t:
            c = bpy.data.collections.new('man'); cs.append(c)
            for o in t.ob: [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o)
        for i, x, y in places: o = bpy.data.objects.new('stand', None); o.instance_type = 'COLLECTION'; o.instance_collection = cs[i]; o.location = (x, y, float(height(np.array(x), np.array(y))) * .5); bpy.context.scene.collection.objects.link(o)
    def to(s, k):
        for t in s.t: t.to(k)
        for i, f in enumerate(s.f): m = s.t[s.men + i].e; h = FLAGS[i % 4][0]; a, b = (m.tip(q) - [0, 0, h] for q in (k, k + 1)); f.to(s.cloth[i][k] + a, s.cloth[i][k + 1] + b)


def flag_plain(name, col, hem=None):
    n = Mat(name); r = n.attr('at'); g = n.noise(r, 9., 4); c = n.mix(n.map(g, .3, .7, 0, .6), col, tuple(lin(col) * .55 + .03)); 
    if hem:      # seen from near: a sewn hem of another cloth, weave, years of sun and dust
        x = n.node('SeparateXYZ', r).node.outputs; e = n.f('MINIMUM', x[0], n.f('MINIMUM', x[1], n.f('SUBTRACT', 1., x[1]))); c = n.mix(n.map(e, .072, .076, 1., 0.), c, hem); c = n.mix(n.map(n.f('ABSOLUTE', n.f('SUBTRACT', e, .078)), 0, .004, .7, 0.), c, '#1c0d08'); c = n.mix(n.map(n.noise(r, 5., 6, .7), .42, .75, 0, .55), c, '#7c6248'); c = n.v('SCALE', c, n.map(n.noise(n.v('MULTIPLY', r, (260., 9., 1.)), 1., 2), .3, .7, .84, 1.1))
    n.set(Base_Color=c, Roughness=.9); t = n.node('BsdfTranslucent', n.v('SCALE', c, 1.5)); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .5; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); return n.m
