"""The place: a round outwork where the watchman stands, the long wall over the ridge, the hill with the great fort, the host in the valley, and every lamp with the moment at which it is lit.
    python3 world.py   -> world.npz
The light of the far lamps is worked out here once for every point of stone (how much, and when); so hundreds of lamps cost nothing and make no grain."""
import numpy as np, math, sys, os
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline, PchipInterpolator
from opening_elephant import nets, speck, smin, cone, egg, V3, R, move, rot
from opening_people import lin3, closed
F32 = np.float32; OUT = {}
def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def noisy(x, y, s, seed=0, oct=4):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); p = np.stack([x.ravel() / s + 17.3 * seed, y.ravel() / s - 9.1 * seed, np.full(x.size, seed * 3.7)], 1); o = np.zeros(x.size); a = .5
    for _ in range(oct): o += a * (speck(p, 1.) * 2 - 1); p = p * 2.03 + 5.1; a *= .55
    return o.reshape(x.shape)
STONE = [lin3(c) for c in ('#8a7060', '#96785f', '#7c6658', '#a08468', '#84705f')]
FLOOR = -30.                                                   # the valley
HILL, TURN = V3(304., 30., FLOOR), R(-78.)
# ------------------------------------------------------------------ the way of the wall
WAY = np.array([(4.1, -1.2), (16, -7), (36, -20), (66, -35), (100, -45), (136, -43), (170, -31), (198, -13), (216, 3)], float); _q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(WAY, axis=0), axis=1))]; _c = CubicSpline(_q, WAY); _s = np.linspace(0, _q[-1], 1200); _p = _c(_s); ARC = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_p, axis=0), axis=1))]; LONG = ARC[-1]
way = lambda s: np.stack([np.interp(s, ARC, _p[:, k]) for k in (0, 1)], -1)
def across(s): d = way(np.asarray(s) + .5) - way(np.asarray(s) - .5); d = d / np.linalg.norm(d, axis=-1, keepdims=True); return np.stack([-d[..., 1], d[..., 0]], -1)
TOPZ = PchipInterpolator(np.array([0, 12, 45, 90, 135, 185, 230, 270, 330, 400]) * LONG / 330, [-.9, -1.6, -5.2, -8.5, -9.2, -6.0, 1.5, 11., 24., 26.])      # the walk on top of the wall
def native(x, y): c, s = math.cos(TURN), math.sin(TURN); X, Y = np.asarray(x) - HILL[0], np.asarray(y) - HILL[1]; return X * c + Y * s, -X * s + Y * c
def mount(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.hypot(x / 1.12, y / .95) / 175.; a = np.arctan2(y, x); c = .47 + .030 * np.sin(3 * a + 1.) + .022 * np.sin(7 * a + 2.) + .012 * np.sin(17 * a); return (39 + 5 * noisy(x, y, 48, 8)) * sm(1.25, .52, q) ** 1.15 + 25 * sm(c + .045, c, q) + 1.4 * noisy(x, y, 17, 23) * sm(1.1, .9, q) * sm(c, c + .08, q)
_t = cKDTree(_p[::4]); _ts = ARC[::4]
def land(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d, i = _t.query(np.stack([x.ravel(), y.ravel()], 1)); d, s = d.reshape(x.shape), _ts[i].reshape(x.shape); rz = TOPZ(s) - 5.5 - 1.2 * np.maximum(d - 2.5, 0) ** .92 * .62 + 1.6 * noisy(x, y, 9, 4) * sm(3, 12, d); v = FLOOR + 1.6 * noisy(x, y, 60, 2, 3) + .25 * noisy(x, y, 7, 3); o = np.hypot(x, y); b = -5.5 - .75 * np.maximum(o - 5.5, 0) + 1.6 * noisy(x, y, 9, 4) * sm(6, 14, o)
    h = FLOOR + mount(*native(x, y)); m = lambda a, b, k=3.: -smin(-a, -b, k); return m(m(m(v, rz), b), h, 4.) + 80 * sm(700, 2600, np.hypot(x, y)) * (.35 + .9 * np.abs(noisy(x, y, 600, 12, 5)))

L = []                                                          # lamps: x, y, z, size (m), strength, moment, kind (0 basket on the wall, 1 lamp of the fort, 2 torch of the host, 3 camp fire)
def lamp(p, size, power, t, kind): L.append((*p, size, power, t, kind))
def mesh(name, V, F, c, **k): n = len(V); OUT.update({name + '_V': np.asarray(V, F32), name + '_F': np.asarray(F, np.int32), name + '_c': np.clip(np.broadcast_to(np.asarray(c, F32), (n, 3)), 0, 1).astype(np.float16), **{name + '_' + q: v for q, v in k.items()}}); print(name, n, flush=True)
def quads(ny, nx, k=0): i = np.arange(ny * nx).reshape(ny, nx) + k; return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
def tone(n, seed): g = np.random.RandomState(seed); return np.array(STONE)[g.randint(5, size=n)] * g.uniform(.75, 1.2, (n, 1))

def wall():
    """One battlement as a distance field, laid along the way again and again, bent with it; below it the plain face."""
    PER, HALF = 1.62, 2.1
    def unit_(cell):
        ns = max(int(round(PER / cell)), 8); cs = PER / ns; ax = [np.arange(-3, ns + 4) * cs, np.arange(-HALF - .5, HALF + .5, cell), np.arange(-1.6, 2.4, cell)]; S, Yv, Z = np.meshgrid(*ax, indexing='ij', sparse=True); u = np.abs((S / PER) % 1 - .5) * PER; a = np.abs(Yv)
        body = np.maximum(a - HALF, Z); par = np.maximum(np.abs(a - HALF + .30) - .30, np.maximum(-Z - .3, Z - .72)); band = np.maximum(np.abs(a - HALF - .02) - .10, np.abs(Z + .15) - .09); w = .56 * (1 - np.clip((Z - 1.16) / .72, 0, 1) ** 1.7); mer = np.maximum(np.maximum(np.abs(a - HALF + .30) - .27, u - w), np.maximum(.6 - Z, Z - 1.88)); slot = np.maximum(u - .07, np.abs(Z - 1.05) - .28); mer = np.maximum(mer, -slot)
        f = np.minimum(np.minimum(body, par), np.minimum(band, mer)); f = np.broadcast_to(f, [len(q) for q in ax]).astype(F32).copy(); V, F = nets(closed(f), np.array([q[0] for q in ax]), 1.); lo = np.array([q[0] for q in ax]); V = lo + (V - lo) * [cs, cell, cell]; return V, F
    for name, s0, s1, cell in (('wallnear', 0., 46., .055), ('wallfar', 46., LONG, .16)):
        V, F = unit_(cell); n = int(round((s1 - s0) / PER)); per = (s1 - s0) / n; g = np.random.RandomState(4); VV, FF = [], []; k = 0
        for j in range(n):
            if g.rand() < .05: q = V * 1; hi = (q[:, 2] > .9); q[hi, 2] = .9 + (q[hi, 2] - .9) * g.uniform(.1, .5)      # broken merlon
            else: q = V
            s = s0 + (j + q[:, 0] / PER) * per; p, a = way(s), across(s); v = q[:, 1:2]; w = np.c_[p + a * v, TOPZ(s) + q[:, 2]]; VV.append(w + .02 * (np.stack([speck(w + 9 * i, 1.7) for i in range(3)], 1) - .5)); FF.append(F + k); k += len(V)
        VV = np.concatenate(VV); mesh(name, VV, np.concatenate(FF), np.array(STONE)[3] * (.62 + .62 * speck(VV, .9) * (.6 + .8 * speck(VV, .13)))[:, None])
    s = np.r_[np.arange(0, 60, .45), np.arange(60, LONG, 1.2)]; z = np.linspace(0, 1, 13)
    for nm, sd in (('faceL', 1), ('faceR', -1)): S, Z = np.meshgrid(s, z, indexing='ij'); p, a = way(S), across(S); w = np.concatenate([p + sd * a * (2.1 + .9 * Z ** 1.3)[..., None], (TOPZ(S) - 1.45 - 9.5 * Z)[..., None]], -1); V = w.reshape(-1, 3); F = quads(*S.shape); mesh(nm, V, F[:, ::-1] if sd > 0 else F, np.array(STONE)[3] * (.55 + .75 * speck(V, .8) * (.6 + .8 * speck(V, .1)))[:, None])
    g = np.random.RandomState(3); s = 9.; i = 0; lamp((5.02, 2.0, 2.25), .62, 1., 1.24, 0)
    while s < LONG - 3: sd = 1 if i % 2 == 0 else -1; a = across(s); p = way(s) + sd * a * 1.98; lamp((*p, float(TOPZ(s)) + 2.35), .62, 1., 1.06 + 2.0 * (s / LONG) ** .48, 0); s += (7.2 if s < 60 else 5.6) * g.uniform(.93, 1.07); i += 1

def bastion():
    """The outwork: a round floor of worn slabs, a parapet with battlements, open towards the wall."""
    c = .042; ax = [np.arange(-6.2, 6.2, c, F32), np.arange(-6.2, 6.2, c, F32), np.arange(-1.9, 2.0, c, F32)]; X, Y, Z = np.meshgrid(*ax, indexing='ij', sparse=True); r = np.hypot(X, Y); a = np.arctan2(Y, X); m = lambda *q: np.maximum.reduce(np.broadcast_arrays(*q)); n = 20; u = np.abs((a / (2 * math.pi) * n) % 1 - .5) * 2 * math.pi * 5.1 / n; gate = np.abs((a - math.atan2(-1.3, 4.1) + math.pi) % (2 * math.pi) - math.pi) * 5.
    f = m(np.abs(r - 5.15) - .30, Z - .74, -Z - .2); w = .58 * (1 - np.clip((Z - 1.18) / .74, 0, 1) ** 1.7); mer = np.maximum(m(np.abs(r - 5.15) - .27, u - w, .6 - Z, Z - 1.92), -m(u - .07, np.abs(Z - 1.06) - .28)); low = np.maximum(-(a - R(-6)) * 5., (a - R(118)) * 5.); f = np.maximum(np.minimum(f, mer), -np.maximum(low, .34 + .05 * np.sin(a * 9) - Z)); f = np.maximum(f, 1.5 - gate); f = np.minimum(f, m(r - 5.5, -Z - 1.9, Z + .10)); f = np.minimum(f, m(np.abs(r - 5.5) - .12, np.abs(Z + .15) - .10)); V, F = nets(closed(f), np.array([q[0] for q in ax]), c); V = V + .022 * (np.stack([speck(V + 9 * i, 2.1) for i in range(3)], 1) - .5) + .008 * (np.stack([speck(V + 9 * i, 9.) for i in range(3)], 1) - .5); mesh('bastion', V, F, np.array(STONE)[3] * (.70 + .5 * speck(V, 1.1))[:, None], at=np.stack([np.arctan2(V[:, 1], V[:, 0]) * 5.2, V[:, 2], np.hypot(V[:, 0], V[:, 1])], 1).astype(F32))
    a = np.linspace(0, 2 * math.pi, 145); z = np.linspace(0, 1, 9); A, Q = np.meshgrid(a, z, indexing='ij'); rr = 5.5 + 1.3 * Q; mesh('drum', np.stack([rr * np.cos(A), rr * np.sin(A), -1.7 - 8 * Q], -1).reshape(-1, 3), quads(*A.shape), np.array(STONE)[3] * .8, at=np.stack([A * 5.6, -1.7 - 8 * Q, 0 * A], -1).reshape(-1, 3).astype(F32))
    # the floor, slab by slab
    x = np.arange(-5.0, 5.0, .019); X, Y = np.meshgrid(x, x, indexing='ij'); g = np.random.RandomState(8); row = Y / .74 + .07 * noisy(X, Y, 1.6, 3); k = np.floor(row).astype(int); wd = g.uniform(.55, 1.0, 64)[k & 63]; col = (X + 30) / wd + g.rand(64)[k & 63] + .06 * noisy(X, Y, 1.2, 5); j = np.floor(col).astype(int); d = np.minimum(np.minimum(row - k, k + 1 - row) * .74, np.minimum(col - j, j + 1 - col) * wd); H = g.rand(64, 256, 3); q = H[k & 63, j & 255]; top = 1 - np.exp(-np.maximum(d - .008, 0) / .013); mid, big = noisy(X, Y, .30, 6, 4), noisy(X, Y, 1.8, 5, 3); z = -.045 + .040 * top + .014 * (q[..., 2] - .5) + .012 * mid + .016 * big + .02 * ((q[..., 0] - .5) * (row - k - .5) + (q[..., 1] - .5) * (col - j - .5)); cc = np.array(STONE)[(q[..., 0] * 4.999).astype(int)] * (.70 + .45 * q[..., 1:2]) * (.42 + .58 * top[..., None]) * (1 + .45 * mid[..., None]) * (.8 + .5 * sm(-.3, .5, big))[..., None]
    keep = X ** 2 + Y ** 2 < 5.05 ** 2; V = np.stack([X, Y, z], -1).reshape(-1, 3); F = quads(*X.shape); F = F[keep.ravel()[F].all(1)][:, ::-1]; u, F = np.unique(F, return_inverse=True); mesh('floor', V[u], F.reshape(-1, 4), cc.reshape(-1, 3)[u])

def ground():
    r = np.geomspace(5., 5200., 420); a = np.linspace(R(-62), R(62), 760); A, R_ = np.meshgrid(a, r, indexing='ij'); X, Y = -14 + R_ * np.cos(A), R_ * np.sin(A); Z = land(X, Y); g = noisy(X, Y, 14, 21); g2 = noisy(X, Y, 3., 22); c = lin3('#6b5a42') * (1 - sm(-.1, .3, g))[..., None] + lin3('#4c4a2c') * sm(-.1, .3, g)[..., None]; mesh('land', np.stack([X, Y, Z], -1).reshape(-1, 3), quads(*X.shape), (c * (.8 + .7 * g2[..., None])).reshape(-1, 3))

def fort():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', '..', 'greatfort.blend')) as (a, b): b.objects = a.objects
    c, s = math.cos(TURN), math.sin(TURN); Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    for o in b.objects:
        me = o.data; n = len(me.vertices); V = np.empty(3 * n, F32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float); q = np.empty(4 * n, F32); me.attributes['col'].data.foreach_get('color', q); col = q.reshape(-1, 4)[:, :3]; V = V @ Rz.T + HILL
        if o.name.startswith('surface'):
            k = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', k); st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', st); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); F = []
            for m in range(3, st.max() + 1): p = ls[st == m]; F += [np.stack([k[p], k[p + i], k[p + i + 1], k[p + i + 1]], 1) for i in range(1, m - 1)]
            mesh('cliff', V, np.concatenate(F)[:, :3], col); continue
        mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); V = V.reshape(-1, 4, 3); C = col.reshape(-1, 4, 3); e = lambda i, j: np.linalg.norm(V[:, i] - V[:, j], axis=1); nu = np.clip(np.ceil(np.maximum(e(0, 1), e(2, 3)) / 1.1), 1, 24).astype(int); nv = np.clip(np.ceil(np.maximum(e(1, 2), e(3, 0)) / 1.1), 1, 24).astype(int); VV, FF, CC, MM = [], [], [], []; k = 0
        for key in np.unique(nu * 100 + nv):
            i = np.nonzero(nu * 100 + nv == key)[0]; a_, b_ = divmod(int(key), 100); u, v = np.meshgrid(np.linspace(0, 1, a_ + 1), np.linspace(0, 1, b_ + 1), indexing='ij'); w = np.stack([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v], -1).reshape(-1, 4); P = np.einsum('pk,nkc->npc', w, V[i]); q = np.einsum('pk,nkc->npc', w, C[i]); f = quads(a_ + 1, b_ + 1)[:, ::-1]; VV.append(P.reshape(-1, 3)); CC.append(q.reshape(-1, 3)); FF.append((f[None] + (np.arange(len(i)) * len(w))[:, None, None]).reshape(-1, 4) + k); MM.append(np.repeat(mi[i], len(w))); k += P.shape[0] * P.shape[1]
        VV, FF, CC, MM = map(np.concatenate, (VV, FF, CC, MM)); wf = (MM == 4)[FF[:, 0]]
        for nm, on in (('fort', ~wf), ('windows', wf)): u, f = np.unique(FF[on], return_inverse=True); mesh(nm, VV[u], f.reshape(-1, 4), CC[u])
        # lamps of the fort: baskets along the crown of the walls and towers, small lamps on the terraces and stairs of the palace
        ctr = V.mean(1); N = np.cross(V[:, 1] - V[:, 0], V[:, 3] - V[:, 0]); area = np.linalg.norm(N, axis=1); N /= area[:, None] + 1e-9; g = np.random.RandomState(6); X_, Y_ = native(ctr[:, 0], ctr[:, 1]); cell = 1.; H = {}
        q = (mi == 1); kx, ky = np.floor(ctr[q, 0]).astype(int), np.floor(ctr[q, 1]).astype(int)
        top = V[q][:, :, 2].max(1); P = V[q].reshape(-1, 3); an = np.arctan2(*native(P[:, 0], P[:, 1])[::-1]); rad = np.hypot(*native(P[:, 0], P[:, 1])); jx, jy = native(*way(LONG)); ja = math.atan2(jy, jx)
        for a0 in np.arange(-math.pi, math.pi, .048):
            on = np.abs((an - a0 + math.pi) % (2 * math.pi) - math.pi) < .020
            if on.sum() < 8: continue
            r0 = np.quantile(rad[on], .97); z1 = P[on & (rad > r0 - 3.5), 2].max(); a1 = a0 + HILL[2] * 0; x, y = r0 * math.cos(a0), r0 * math.sin(a0); w = np.array([x, y]) @ Rz[:2, :2].T + HILL[:2]; da = abs((a0 - ja + math.pi) % (2 * math.pi) - math.pi); lamp((w[0], w[1], z1 + .35), .85, 1.9, 3.05 + 1.25 * da / 1.6, 1)
        q = np.nonzero((np.abs(N[:, 2]) < .3) & (area > 1.2) & (N @ V3(-1, 0, 0) > .35) & (mi != 4) & (mi != 1))[0]; g.shuffle(q); P = []
        for i in q:
            p = ctr[i] + N[i] * .55
            if all(np.linalg.norm((p - r) * [1, 1, 1.3]) > 5.4 for r in P): P.append(p)
        z0 = min(p[2] for p in P); jp = np.r_[way(LONG), 30.]
        for p in P[:330]: lamp(p, .42, .75, 3.25 + .020 * np.hypot(*(p[:2] - jp[:2])) * .35 + .034 * (p[2] - z0) + .12 * g.rand(), 1)
        print('fort lamps', sum(l[6] == 1 for l in L))

def fewer(V, F, C, c):
    """The same figure with fewer points: all points of one small cube become one."""
    k = np.floor(V / c).astype(int); _, i = np.unique(k, axis=0, return_inverse=True); i = i.ravel(); n = np.bincount(i)[:, None]; m = lambda A: np.stack([np.bincount(i, A[:, j]) for j in range(3)], 1) / n; F = i[F]; F = np.concatenate([F[:, :3], F[:, [0, 2, 3]]]); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return m(V), F, m(C)
def host():
    """The host below: tents in lanes, men in ranks with torches, fires."""
    from opening_people import Man
    import opening_army as OA
    g = np.random.RandomState(12); D = []
    for i in range(9):
        f = OA.Foot(40 + i, 0., 0., 0.02, cell=.040); st, at = f.static(), f.at(3); V, F, C, k = [], [], [], 0
        for a, v in zip(st, at): F.append(np.asarray(a['F']) + k); V.append(v); C.append(a['col']); k += len(v)
        V = np.concatenate(V); V[:, :2] -= np.median(V[:, :2], 0); V[:, 2] -= V[:, 2].min(); D.append(fewer(V, np.concatenate(F), np.concatenate(C), .060)); V = D[-1][0]; print('man', i, len(V), flush=True)
    VV, FF, CC, k = [], [], [], 0
    def put(V, F, C, x, y, yaw, s=1.): nonlocal k; c, q = math.cos(yaw), math.sin(yaw); W = V * s; z = float(land(np.array([x]), np.array([y]))[0]); W = np.stack([W[:, 0] * c - W[:, 1] * q + x, W[:, 0] * q + W[:, 1] * c + y, W[:, 2] + z], 1); VV.append(W); FF.append(F + k); CC.append(C); k += len(V); return z
    n = 0; when = lambda x, y: 2.15 + .0165 * math.hypot(x - 40, (y - 5) * .8) + .10 * g.rand()
    for bx, by, rows, cols, yaw in ((52, 13, 5, 13, .35), (60, 36, 5, 14, .30), (70, 8, 5, 14, .25), (78, 32, 5, 14, .2), (74, 58, 5, 13, .28), (90, 6, 5, 14, .15), (97, 30, 5, 14, .2), (95, 56, 5, 13, .12)):
        c, s = math.cos(yaw), math.sin(yaw)
        for a in range(rows):
            for b in range(cols):
                u, v = (a - rows / 2) * 1.9 + g.normal() * .10, (b - cols / 2) * 1.35 + g.normal() * .10; x, y = bx + u * c - v * s, by + u * s + v * c; V, F, C = D[g.randint(9)]; z = put(V, F, C * g.uniform(.7, 1.3), x, y, yaw + g.normal() * .06, g.uniform(.96, 1.05)); n += 1
                if (a in (0, rows - 1) and b % 3 == 1) or (b in (0, cols - 1) and a % 2 == 0): lamp((x + .3, y + .2, z + 2.35), .42, .55, when(x, y), 2)
    P = CubicSpline(np.arange(8), np.array([(92, 74), (112, 58), (124, 34), (136, 12), (156, 20), (172, 44), (192, 52), (214, 38)], float))(np.linspace(0, 7, 400)); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]      # a column climbs to the gate
    for j, d in enumerate(np.arange(0, q[-1], 1.15)):
        x, y = np.interp(d, q, P[:, 0]) + g.normal() * .3, np.interp(d, q, P[:, 1]) + g.normal() * .5; e = np.interp(d + 1, q, P[:, 0]) - np.interp(d, q, P[:, 0]), np.interp(d + 1, q, P[:, 1]) - np.interp(d, q, P[:, 1]); V, F, C = D[g.randint(9)]; z = put(V, F, C, x, y, math.atan2(e[1], e[0])); n += 1
        if j % 4 == 0: lamp((x + .3, y, z + 2.4), .55, .8, 3.0 + 1.75 * (d / q[-1]) ** .8, 2)
    mesh('men', np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)); print(n, 'men'); VV, FF, CC, k = [], [], [], 0
    def tent(w, d, h, col, seed):
        u, v = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(-1, 1, 17), indexing='ij'); r = np.maximum(np.abs(u), np.abs(v)); a = np.arctan2(v, u); z = h * (1 - r) ** 1.0 * (1 + .10 * np.sin(4 * a)) + .25 * h * (1 - r) ** 4; z = np.where(r > .82, z.max() * 0 + h * .18 * (1 - (r - .82) / .18) , h * .18 + (z - h * .18) * 1.); z = np.maximum(z, 0); z += .05 * np.sin(a * 24) * (r > .3); st = (np.sin(a * 16) > 0)[..., None]; return np.stack([u * w / 2, v * d / 2, z], -1).reshape(-1, 3), quads(25, 17), (np.where(st, lin3(col[0]), lin3(col[1])) * (.8 + .3 * r[..., None])).reshape(-1, 3)
    cols = (('#b8a582', '#a08c68'), ('#c6b592', '#8a3a24'), ('#b09a74', '#b09a74'), ('#8a5a30', '#c0a878'), ('#bdb08e', '#45556a'))
    for i in range(700):
        x, y = g.uniform(48, 215), g.uniform(-30, 135)
        if land(np.array([x]), np.array([y]))[0] > FLOOR + 15. or any(math.hypot(x - a, y - b) < 11.5 for a, b in ((52, 13), (60, 36), (70, 8), (78, 32), (74, 58), (90, 6), (97, 30), (95, 56))) or any(math.hypot(x - a, y - b) < 8. for a, b in TENTS): continue
        TENTS.append((x, y)); w = g.uniform(4.5, 7.5); V, F, C = tent(w, w * g.uniform(.8, 1.2), g.uniform(3., 4.6), cols[g.randint(5)], i); z = put(V, F, C, x, y, .2 + g.normal() * .12)
        if g.rand() < .85: lamp((x - w * .62, y - 1.2, z + 1.9), .40, .6, when(x, y), 2)
        if g.rand() < .20: lamp((x - w * .9, y + w * .75, z + .5), .9, 1.5, when(x, y), 3)
    mesh('tents', np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)); print(len(TENTS), 'tents')
TENTS = []

def guards():
    """Men on the wall walk; the nearest are seen well enough to need finer figures."""
    import opening_army as OA
    g = np.random.RandomState(2); VV, FF, CC, k = [], [], [], 0; D = []
    for i in range(5):
        f = OA.Foot(70 + i, 0., 0., 0.02, cell=.024); st, at = f.static(), f.at(5); V, F, C, j = [], [], [], 0
        for a, v in zip(st, at): F.append(np.asarray(a['F']) + j); V.append(v); C.append(a['col']); j += len(v)
        V = np.concatenate(V); V[:, :2] -= np.median(V[:, :2], 0); V[:, 2] -= V[:, 2].min(); D.append(fewer(V, np.concatenate(F), np.concatenate(C), .017))
    s = 12.6; i = 0
    while s < LONG - 10: V, F, C = D[i % 5]; p, a = way(s) + across(s) * (1.0 if i % 2 else -.95), across(s); yaw = math.atan2(a[1], a[0]) + (0 if i % 2 else math.pi) + g.normal() * .3; c, q = math.cos(yaw), math.sin(yaw); VV.append(np.stack([V[:, 0] * c - V[:, 1] * q + p[0], V[:, 0] * q + V[:, 1] * c + p[1], V[:, 2] + float(TOPZ(s))], 1)); FF.append(F + k); CC.append(C); k += len(V); s += g.uniform(9, 17) * (1 + s / 120); i += 1
    mesh('guards', np.concatenate(VV), np.concatenate(FF), np.concatenate(CC)); print(i, 'guards')

NEAR_LAMPS = 6                                                  # these are true lights in the picture, not worked out here
def shine():
    """For every point: how much light the lamps give it, and the mean moment at which it comes."""
    A = np.array(L); on = np.ones(len(A), bool); w0 = np.nonzero(A[:, 6] == 0)[0][:NEAR_LAMPS]; on[w0] = False; B = A[on]; T = cKDTree(B[:, :3])
    for nm in ('wallnear', 'wallfar', 'faceL', 'faceR', 'land', 'cliff', 'fort', 'men', 'tents', 'guards', 'windows'):
        V, F = OUT[nm + '_V'].astype(float), OUT[nm + '_F']; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, -1]] - V[F[:, 0]]) if F.shape[1] == 3 else np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); N = np.zeros_like(V)
        for j in range(F.shape[1]): np.add.at(N, F[:, j], n)
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; E, W = np.zeros(len(V)), np.zeros(len(V))
        for a in range(0, len(V), 200000):
            v, m = V[a:a + 200000], N[a:a + 200000]; d, i = T.query(v, k=10, distance_upper_bound=26.); ok = np.isfinite(d); i = np.where(ok, i, 0); q = B[i]; dr = (q[..., :3] - v[:, None]) / np.maximum(d, .01)[..., None]; dr = np.where(ok[..., None], dr, 0); cs = (dr * m[:, None]).sum(-1); wrap = .38 if nm in ('men', 'guards') else .10; cs = np.clip((cs + wrap) / (1 + wrap), 0, 1); size = q[..., 3]; big = q[..., 6] == 1; e = np.where(ok, np.where(big, 4.2, 1.) * q[..., 4] * cs / (d * d + np.where(big, 7., .5) + size) * np.clip(1 - (d / 26) ** 2, 0, 1), 0); E[a:a + 200000] = e.sum(1); W[a:a + 200000] = (e * q[..., 5]).sum(1) / (e.sum(1) + 1e-9)
        if nm == 'windows': d, i = T.query(V); W = B[i, 5] + .15; E = np.ones(len(V))
        OUT[nm + '_E'] = E.astype(np.float16); OUT[nm + '_T'] = W.astype(np.float16); print(nm, 'light', round(float(E.mean()), 4), flush=True)
    OUT['lamps'] = A

if __name__ == '__main__': bastion(); wall(); ground(); fort(); host(); guards(); shine(); np.savez(sys.argv[1] if len(sys.argv) > 1 else 'world.npz', **OUT); print(len(L), 'lamps')
