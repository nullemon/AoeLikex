"""Opening 2, "the stone comes alive": a chisel in red sandstone, a carved war elephant in a palace wall, its eye opens, its head turns out of the wall, and it walks out towards us.

    BL=<tools/blender> CAST=<folder of figures> python opening_stone.py draw <out> stone 0-167        W=1280 SAMPLES=64 BLUR=1 STEP=1
The stone elephant and the living one are the same animal (opening_elephant.py, opening_film.Tusker): in the wall its depth is pressed to a third and everything is of stone; the hide carries
a shell of stone plates that crack and fall. Everything that flies is worked out from its moment of birth, so that any picture can be made alone and in any order.
"""
import sys, os, math, time, tempfile
import numpy as np
if __name__ == '__main__' and len(sys.argv) < 5: sys.exit(__doc__)
sys.path.insert(0, os.environ.get('BL', os.path.dirname(os.path.abspath(__file__))))
import opening_film as FI
from opening_film import *
import opening_army as OA, opening_hands as OH

SHOTS = dict(cut=(0, 24), ear=(24, 35), tusk=(35, 43), eye=(43, 50), wide=(50, 81), wake=(81, 105), turn=(105, 133), walk=(133, 168))
BLOWS = dict(cut=(2, 15), ear=(27,), tusk=(37,), eye=(45,))
KY, YW, F0 = .40, .17, 20            # depth that is left in the wall, where the wall's face lies, the picture of the walk that was carved
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


# ------------------------------------------------------------------ stone
def stone_nodes(n, pos, relief=None, tone=1.):
    """Red sandstone of the Vindhya hills: beds, grains, marks of the tooth chisel, dust where it can lie. Gives a shader."""
    a, b, c = n.noise(pos, .9, 4, .6), n.noise(pos, 7., 6, .68), n.noise(pos, 160., 3, .7); beds = n.noise(n.v('MULTIPLY', n.v('ADD', pos, n.v('SCALE', n.noise(pos, 1.3, 2, out=1), .25)), (.5, .5, 9.)), 1., 5, .6)
    base = n.mix(n.map(a, .35, .65), '#84402f', '#9a5640'); base = n.mix(n.map(beds, .44, .66, 0, .34), base, '#b07656'); base = n.mix(n.map(b, .5, .74, 0, .55), base, '#6d2d20'); base = n.mix(n.map(c, .52, .72, 0, .55), base, '#cf9a78')
    ao = n.node('AmbientOcclusion', Distance=.07, samples=6, only_local=True, out=1); base = n.mix(n.map(ao, .25, .95, .72, 0.), base, '#2c120c')
    z = n.node('SeparateXYZ', n.node('NewGeometry', out=1)).node.outputs[2]; base = n.mix(n.f('MULTIPLY', n.map(z, .25, .9), n.map(b, .3, .6, .35, .85)), base, '#c99a7c')
    w = n.v('ADD', pos, n.v('SCALE', n.noise(pos, 5., 2, out=1), .05)); mark = n.noise(n.v('MULTIPLY', n.node('VectorRotate', w, None, None, .7, rotation_type='Y_AXIS'), (42., 42., 260.)), 1., 2, .5); h = n.f('ADD', n.f('MULTIPLY', c, .0011), n.f('ADD', n.f('MULTIPLY', n.map(mark, .35, .65), .0011), n.f('MULTIPLY', b, .0035)))
    pit = n.node('TexVoronoi', Vector=w, Scale=95.); h = n.f('ADD', h, n.f('MULTIPLY', n.f('MULTIPLY', n.map(pit, 0, .28), n.map(n.noise(pos, 11., 3), .5, .6)), .0016))
    if relief is not None: h = n.f('ADD', h, relief)
    s = n.N.new('ShaderNodeBsdfPrincipled'); [s_.__class__ and n.put(v, s.inputs[k]) for k, v, s_ in (('Base Color', n.v('SCALE', base, tone), s), ('Roughness', .9, s), ('Specular IOR Level', .25, s), ('Normal', n.bump(h, 1., 1.), s))]; return s.outputs[0]


def stone_mat(name='sandstone', pos=None, tone=1., relief=None):
    n = Mat(name); p = n.attr('rest') if pos is None else n.node('NewGeometry'); n.L.new(stone_nodes(n, p, relief, tone), n.o.inputs[0]); return n.m


TURN = []
def turning(mat, dust=True):
    """Any material of the living animal gets its stone: cell by cell it falls away as u goes from 0 to 1; points with the attribute 'still' stay stone."""
    if mat.name in [m.name for m, _ in TURN]: return
    n = Mat.__new__(Mat); n.m, n.t = mat, mat.node_tree; n.N, n.L = n.t.nodes, n.t.links; o = next(k for k in n.N if k.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket; names = {k.attribute_name for k in n.N if k.type == 'ATTRIBUTE'}; pos = n.attr('rest') if 'rest' in names else n.attr('metre') if 'metre' in names else n.node('NewGeometry'); rel = None
    if 'metre' in names:      # the pattern of the cloth is cut into the stone
        t = next((k for k in n.N if k.type == 'TEX_IMAGE'), None)
        if t: rel = n.f('MULTIPLY', n.map(n.node('RGBToBW', t.outputs[0]), .02, .30), .010)
    u = n.N.new('ShaderNodeValue'); w = n.v('ADD', pos, n.v('SCALE', n.noise(pos, 24., 4, .6, out=1), .035)); cell = n.node('TexVoronoi', Vector=w, Scale=13., out=1); r = n.node('SeparateColor', cell); fine = n.noise(pos, 60., 5, .7); r = n.f('ADD', n.f('MULTIPLY', r, .86), n.f('MULTIPLY', fine, .14)); lip = n.f('MULTIPLY', n.map(n.f('SUBTRACT', r, u.outputs[0]), 0, .10), .006); st = stone_nodes(n, pos, lip if rel is None else n.f('ADD', rel, lip)); fac = n.f('MAXIMUM', n.f('GREATER_THAN', r, u.outputs[0]), n.f('GREATER_THAN', n.attr('still', False), .5))
    if dust and not mat.name.startswith(('eye', 'brass', 'iron', 'skin')):      # what has come free is still grey-red with the dust of the stone
        d = n.N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*lin('#b07a5c'), 1); q = n.N.new('ShaderNodeMixShader'); n.put(n.map(n.noise(pos, 9., 6, .72), .42, .66, .04, .55), q.inputs[0]); n.L.new(src, q.inputs[1]); n.L.new(d.outputs[0], q.inputs[2]); src = q.outputs[0]
    x = n.N.new('ShaderNodeMixShader'); n.L.new(fac, x.inputs[0]); n.L.new(src, x.inputs[1]); n.L.new(st, x.inputs[2]); n.L.new(x.outputs[0], o.inputs[0]); TURN.append((mat, u))


# ------------------------------------------------------------------ everything is told where it stands, point by point, so that it can be pressed into the wall
PRESS = dict(r=(1., 1.), on=False)          # how far the head has come out of the wall, in this picture and in the next
FREE = {}                                    # object -> per point: does it belong to what comes free (1) or to what stays in the wall (0)
_to = Mover.to
def pressed(name, P, i):
    P = np.asarray(P, float).reshape(-1, 3)
    if not PRESS['on']: return P
    r = PRESS['r'][i] * FREE.get(name, 0.); return P * np.stack([1 + 0 * P[:, 0], np.broadcast_to(KY + (1 - KY) * r, len(P)), 1 + 0 * P[:, 0]], 1)
def to_(s, a, b): _to(s, pressed(s.o.name, a, 0), pressed(s.o.name, b, 1))
Mover.to = FI.Mover.to = to_


def cage(o): V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); return V.reshape(-1, 3).astype(float)
class Beast(Tusker):
    """The dressed elephant with lids that can close; its rigid parts are moved point by point."""
    def __init__(s, bull, rug, art): s.lids = {}; super().__init__(bull, rug, art); s.hard = [(Mover(o), cage(o), j) for o, j in s.stiff]; s.stiff = []; s.ring_ = [(Mover(o), cage(o), sk, k) for o, sk, k in s.bells]; s.bells = []; s.open = (1., 1.)
    def look_out(s, sd, art):
        """As in opening_film.py, and once more with closed lids: the upper lid comes down over the ball."""
        k0 = len(s.stiff); super().look_out(sd, art); o = next(o for o, _ in s.stiff[k0:] if o.name.startswith('lids')); P = cage(o); e = hp(EYE[0], EYE[1] * sd, EYE[2]); n, m = 26, 72; Q = P.reshape(n, m, 3).copy(); eye = next(o for o, _ in s.stiff[k0:] if o.name.startswith('eye')); c = cage(eye).mean(0); R0 = .043
        for j in range(m):
            a = 2 * math.pi * j / m; sa = math.sin(a)
            if sa <= 0: continue
            low = -.0135 * abs(sa) ** 1.25 - .0225 * abs(sa) ** 1.25 + .0012
            for k in range(n):
                u = k / (n - 1); w = 1 - float(sm(u, 0, .34)); q = P.reshape(n, m, 3)[k, j].copy(); q[2] += low * w; d = math.hypot(q[0] - c[0], q[2] - c[2]); on = c[1] * sd + math.sqrt(max((R0 + .005) ** 2 - min(d, R0) ** 2, 0)); q[1] = sd * max(q[1] * sd, on); Q[k, j] = q
        s.lids[o.name] = (P, Q.reshape(-1, 3))
    def objects(s): return [s.hide.o, s.tail.o, s.br.o, s.rug[0].o, s.pad.o, s.ts.o] + [m.o for m, _ in s.ears] + [m.o for m, _, _ in s.ropes] + [m.o for m, _, _ in s.hard] + [m.o for m, *_ in s.ring_]
    def to(s, a, b):
        super().to(a, b)
        for m, V, j in s.hard:
            W0, W1 = V, V
            if m.o.name in s.lids: P, Q = s.lids[m.o.name]; W0, W1 = (Q + (P - Q) * k for k in s.open)
            m.to(OA.put(a['B'][j], W0), OA.put(b['B'][j], W1))
        for m, V, sk, k in s.ring_: m.to(OA.put(s.ring(a, sk, k), V), OA.put(s.ring(b, sk, k), V))


# ------------------------------------------------------------------ what flies
ROCKS = []
def rocks():
    if not ROCKS:
        g = np.random.RandomState(3); B, F, _ = None, None, None; base = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); Q = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        for _ in range(12): ROCKS.append((base * g.uniform(.35, 1., 3) + g.normal(size=(8, 3)) * .28, Q))
    return ROCKS
def turns(ax, an):
    ax = ax / (np.linalg.norm(ax, axis=1, keepdims=True) + 1e-9); c, s = np.cos(an), np.sin(an); x, y, z = ax.T; C = 1 - c; return np.stack([np.stack([c + x * x * C, x * y * C - z * s, x * z * C + y * s], 1), np.stack([y * x * C + z * s, c + y * y * C, y * z * C - x * s], 1), np.stack([z * x * C - y * s, z * y * C + x * s, c + z * z * C], 1)], 1)
class Chips:
    """Splinters: t0, place, speed, size, spin. floor: where they come to lie."""
    def __init__(s, name, mat, t0, p, v, size, seed=1, floor=-99., drag=.35):
        g = np.random.RandomState(seed); n = len(t0); s.t0, s.p, s.v, s.z, s.floor, s.drag = map(np.asarray, (t0, p, v, size, floor, drag)); s.ax, s.w, s.a0 = g.normal(size=(n, 3)), g.uniform(-26, 26, n) , g.uniform(0, 6, n); R_ = rocks(); s.B = np.stack([R_[i][0] for i in g.randint(12, size=n)]); F = np.concatenate([R_[0][1] + 8 * i for i in range(n)]); P = s.at(-9.); s.m = Mover(flat_mesh(name, P, F, mat, dict(rest=(s.B * s.z[:, None, None] + s.p[:, None]).reshape(-1, 3)), smooth=False))
    def at(s, t):
        a = np.maximum(t - s.t0, 0); k = s.drag; q = (1 - np.exp(-k * a)) / k; c = s.p + s.v * q[:, None]; c[:, 2] -= 4.905 * a * a; low = c[:, 2] < s.floor
        if low.any(): fall = (s.v[:, 2] + np.sqrt(np.maximum(s.v[:, 2] ** 2 + 19.62 * (s.p[:, 2] - s.floor), 0))) / 9.81; q2 = (1 - np.exp(-k * fall)) / k; c[low] = (s.p + s.v * q2[:, None])[low]; c[low, 2] = s.floor + .3 * s.z[low]; a = np.where(low, fall, a)
        M = turns(s.ax, s.a0 + s.w * a); V = np.einsum('nij,nkj->nki', M, s.B) * (s.z * (t >= s.t0))[:, None, None] + c[:, None]; return V.reshape(-1, 3)
    def to(s, t): _to(s.m, s.at(t), s.at(t + 1 / FPS))


class Puffs(Dust):
    """Dust that is born anywhere: t0, place, speed, mass. It is braked by the air at once, sinks slowly and curls."""
    def __init__(s, t0, p, v, m, box, cell=.03, fall=.10, brake=3.2, wind=(.10, -.04, 0.), **k): s.t0, s.p, s.v, s.mm, s.fall, s.brake, s.air = np.asarray(t0), np.asarray(p, float), np.asarray(v, float), np.asarray(m, float), fall, brake, np.array(wind); super().__init__([], None, box, cell=cell, **k)
    def go(s, t):
        a = t - s.t0; on = (a > 0) & (a < 7); a = a[on][:, None]; P = s.p[on] + s.v[on] * (1 - np.exp(-s.brake * a)) / s.brake + s.air * a * a / (a + .8) - V3(0, 0, 1.) * s.fall * a * a / (a + .5); c = np.sin(P @ s.K.T * 1.3 + s.ph + .9 * a) @ s.A; s.P = P + c * .55 * (1 - np.exp(-1.6 * a)); s.b, s.m, s.t = s.t0[on], s.mm[on], t


class Shell:
    """The outermost finger's breadth of the relief: stone plates on the hide, each with its thickness; they follow the skin until their moment, then they break off and fall."""
    def __init__(s, bull, rec, where, n, when, mat, seed=5, thick=.020, away=1.1, free=None):
        from scipy.spatial import cKDTree
        g = np.random.RandomState(seed); S = bull.S; V, F, N = S['V'].astype(float), S['faces'], S['N'].astype(float); s.b, s.rec, s.N0 = bull, rec, N; c = V[F].mean(1); on = np.flatnonzero(where(c)); pick = [on[g.randint(len(on))]]; d = np.linalg.norm(c[on] - c[pick[0]], axis=1)
        for _ in range(n - 1): i = int(np.argmax(d * g.uniform(.45, 1., len(on)))); pick.append(on[i]); d = np.minimum(d, np.linalg.norm(c[on] - c[on[i]], axis=1))
        wob = np.stack([speck(c[on] + k * 3.7, 17.) + .5 * speck(c[on] + k * 5.1, 41.) for k in range(3)], 1) * .075; lab = cKDTree(c[pick] + .05).query(c[on] + wob)[1]; F = F[on]; key = lab[:, None] * len(V) + F; uq, inv = np.unique(key.ravel(), return_inverse=True); s.v = uq % len(V); s.pl = uq // len(V); f = inv.reshape(F.shape); m = len(uq); E = np.concatenate([f[:, [k, (k + 1) % 4]] for k in range(4)]); q = np.sort(E, 1); _, i, cnt = np.unique(q[:, 0] * m + q[:, 1], return_index=True, return_counts=True); rim = E[i[cnt == 1]]; edge = np.zeros(m, bool); edge[rim.ravel()] = True
        s.a, s.z_ = rim[:, 0], rim[:, 1]; s.deg = np.maximum(np.bincount(np.r_[s.a, s.z_], minlength=m), 1)[:, None]; s.edge = edge
        s.th = thick * (.75 + .5 * speck(V[s.v], 6.)) * np.where(edge, .72, 1.); FF = np.concatenate([f + m, f[:, ::-1], np.stack([rim[:, 0], rim[:, 1], rim[:, 1] + m, rim[:, 0] + m], 1)]); s.n = n; ctr = np.stack([np.bincount(s.pl, V[s.v][:, k], n) for k in range(3)], 1) / np.maximum(np.bincount(s.pl, minlength=n), 1)[:, None]; s.t = when(ctr, g); s.ctr = ctr; s.ax = g.normal(size=(n, 3)); s.w = g.uniform(1.5, 7.5, n) * g.choice([-1, 1], n); s.push = g.uniform(.35, 1., n) * away; s.jit = g.normal(size=(n, 3)) * .28; s.free = np.ones(len(V)) if free is None else free(V); s.mem = {}; s.F = bull.S['faces']; s.m = Mover(flat_mesh('shell', np.r_[V[s.v], V[s.v]], FF, mat, dict(rest=np.r_[V[s.v], V[s.v] + N[s.v] * .02]), smooth=False)); s.size = np.bincount(s.pl, minlength=n)
    def even(s, P, times=5):
        """The broken edge does not run in steps along the net: its points are drawn towards their neighbours."""
        P = P.copy()
        for _ in range(times): Q = np.stack([np.bincount(s.a, P[s.z_, k], len(P)) + np.bincount(s.z_, P[s.a, k], len(P)) for k in range(3)], 1) / s.deg; P[s.edge] = .4 * P[s.edge] + .6 * Q[s.edge]
        return P
    def skin(s, k):
        """Places and normals of the hide in the picture k, as it stands pressed or free."""
        k = int(np.clip(k, 0, len(s.rec) - 1))
        if k not in s.mem:
            V = s.b.body(s.rec[k]).astype(float); 
            if PRESS['on']: V = V * np.stack([1 + 0 * V[:, 0], KY + (1 - KY) * s.out(k) * s.free, 1 + 0 * V[:, 0]], 1)
            n = np.cross(V[s.F[:, 2]] - V[s.F[:, 0]], V[s.F[:, 3]] - V[s.F[:, 1]]); N = np.stack([sum(np.bincount(s.F[:, j], n[:, a], len(V)) for j in range(4)) for a in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; s.mem[k] = (V, N)
        return s.mem[k]
    out = staticmethod(lambda k: 1.)
    def at(s, k):
        V, N = s.skin(k); a, n = s.even(V[s.v]), N[s.v]; off = s.th[:, None]; lo, hi = a + n * .0015, a + n * off; rel = np.round(s.t * FPS).astype(int); gone = rel < k
        for r in np.unique(rel[gone]):
            V1, N1 = s.skin(max(r, 0)); V0, _ = s.skin(max(r, 0) - 1); pl = np.flatnonzero(rel == r); i = np.flatnonzero(np.isin(s.pl, pl)); p, q = s.even(V1[s.v])[i], N1[s.v[i]]; w = np.searchsorted(pl, s.pl[i]); c_ = np.maximum(np.bincount(w, minlength=len(pl)), 1)[:, None]; mean = lambda X: np.stack([np.bincount(w, X[:, j], len(pl)) for j in range(3)], 1) / c_; C, Q = mean(p), mean(q); sp = np.clip(mean(p - V0[s.v[i]]) * FPS, -1.5, 1.5) * .6 + Q * s.push[pl][:, None] + s.jit[pl]; tau = (k - r) / FPS; M = turns(s.ax[pl], s.w[pl] * tau); D = C + sp * tau; D[:, 2] -= 4.905 * tau * tau; f = lambda X: np.einsum('nij,nj->ni', M[w], X - C[w]) + D[w]; lo[i], hi[i] = f(p + q * .0015), f(p + q * off[i])
        return np.r_[lo, hi]
    def to(s, k): _to(s.m, s.at(k), s.at(k + 1))
    def births(s, t0, t1, g, per=26):
        """Chips and dust that each breaking plate throws off: moment, place, speed."""
        T_, P, V = [], [], []
        for i in np.flatnonzero((s.t >= t0) & (s.t < t1) & (s.size > 3)): v, n = s.skin(round(s.t[i] * FPS)); q = s.v[s.pl == i]; k = q[g.randint(len(q), size=per)]; T_.append(np.full(per, s.t[i]) + g.uniform(0, .05, per)); P.append(v[k] + n[k] * .01); V.append(n[k] * g.gamma(2., .45, per)[:, None] + g.normal(size=(per, 3)) * .35)
        return (np.concatenate(T_), np.concatenate(P), np.concatenate(V)) if T_ else (np.zeros(0), np.zeros((0, 3)), np.zeros((0, 3)))


# ------------------------------------------------------------------ the wall
def rough(x, z, y=0.):
    """What the point chisel has left: rows of small strokes, soft hollows, joints of the blocks."""
    p = np.stack([x, 0 * x + y, z], -1); h = .010 * (speck(p, 1.6) - .5) + .007 * (speck(p, 7.) - .5) + .0045 * (speck(p * [1, 1, .55] + [0, 0, 0], 38.) - .5); row = .74; r = np.floor(z / row); u = x / 1.31 + .5 * (r % 2) + .13 * np.sin(5.1 * r); jz = np.abs(z / row - np.round(z / row)) * row; jx = np.abs(u - np.round(u)) * 1.31; j = np.minimum(jz, jx); return h - .016 * np.exp(-(j / .012) ** 2)
def wall_side(mat):
    """The palace wall behind and round the elephant, the ledge it stands on, below it a carved march, above it mouldings and a row of lotus leaves."""
    x, z = np.arange(-6.5, 8., .016), np.arange(-.02, 6.2, .016); X, Z = np.meshgrid(x, z, indexing='ij'); flat_mesh('wall', np.stack([X, YW - rough(X, Z), Z], -1), OC.grid_faces(len(x), len(z)), mat, dict(rest=np.stack([X, 0 * X, Z], -1).reshape(-1, 3)))
    prof = [(YW, .012), (-.30, .012), (-.335, .0), (-.345, -.02), (-.335, -.045), (-.30, -.055), (-.30, -.075), (-.33, -.085), (-.33, -.10), (-.27, -.11), (-.27, -.13)]; bar('ledge', prof, mat); top = [(YW, 4.98), (YW - .05, 5.0), (YW - .05, 5.05), (YW - .11, 5.07), (YW - .13, 5.11), (YW - .11, 5.15), (YW - .06, 5.17), (YW - .06, 5.45), (YW - .16, 5.50), (YW - .22, 5.60), (YW - .22, 5.70), (YW, 5.72)]; bar('cornice', top[::-1], mat)
    P, F, off = [], [], 0
    for i, x0 in enumerate(np.arange(-6.3, 8., .235)):      # leaves
        u, v = np.meshgrid(np.linspace(0, 1, 12), np.linspace(-1, 1, 11), indexing='ij'); w = .108 * np.sqrt(np.clip(1 - (u * .98) ** 2.6, 0, 1)); q = np.stack([x0 + v * w, YW - .062 - .045 * (1 - v ** 2) * (.4 + .6 * u) - .02 * np.exp(-(v / .13) ** 2), 5.45 - .27 * u], -1); P.append(q.reshape(-1, 3)); F.append(OC.grid_faces(12, 11) + off); off += 132
    P = np.concatenate(P); flat_mesh('leaves', P, np.concatenate(F), mat, dict(rest=P)); q = tempfile.gettempdir(); f = os.path.join(CAST, 'march_h.npy')
    if not os.path.exists(f): os.environ['K'] = '4'; import frieze, carve; w = frieze.march(); np.save(f, np.clip(carve.weather(w.H), -14, 60).astype(np.float32))
    h = np.load(f); ny, nx = h.shape; u = 9.2 / nx; yy, xx = np.mgrid[0:ny, 0:nx]; V = np.stack([xx * u - 4.2, -.262 - h * u * 4 * 1.1, -.13 - yy * u], -1).reshape(-1, 3); flat_mesh('march', V, OC.grid_faces(ny, nx)[:, ::-1], mat, dict(rest=V))
def bar(name, prof, mat):
    p = np.array(prof, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, d[-1], max(int(d[-1] / .012), 12)); y, z = np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1]); x = np.arange(-6.5, 8., .03); X, Y = np.meshgrid(x, y, indexing='ij'); Z = np.broadcast_to(z, X.shape); r = np.stack([X, Y, Z], -1); h = .006 * (speck(r, 9.) - .5) + .004 * (speck(r, 31.) - .5); flat_mesh(name, np.stack([X, Y - h, Z + h], -1), OC.grid_faces(len(x), len(q)), mat, dict(rest=r.reshape(-1, 3)))


# ------------------------------------------------------------------ hammer, chisel and the hand
class Tool:
    """An iron chisel with a head beaten broad, an iron hammer on a bamboo handle, the fist round the chisel. The chisel's edge stands at the origin and points along -z."""
    def __init__(s, hand=True):
        T = s.T = OA.Things(); z = np.array((0, .004, .03, .05, .16, .185, .195, .20)); P, F = OA.tube([(0, 0, q) for q in z], (.0092, .0105, .0098, .0090, .0092, .0112, .0125, .0105), 8); P[:, 0] *= np.interp(P[:, 2], (0, .035), (.10, 1.)); T.add('chisel', P, F, 'iron', '#5d5650', 'chisel', dust=.25)
        P, F = OA.tube([(0, 0, q) for q in (.0, .004, .02, .045, .07, .086, .09)], (.017, .0195, .020, .0175, .020, .0195, .017), 12); T.add('hammer', P, F, 'iron', '#4c4641', 'hammer', dust=.2); T.add('stick', *OA.tube([(-.03, 0, .045), (.10, 0, .045), (.33, 0, .046)], (.0085, .0095, .0115), 12), 'wood', '#7a5732', 'hammer')
        if hand: OH.add(T, 'fist', '#5a3522', 1.0, dust=.35)
        s.hand = hand; import opening_land as LA; M = LA.stuffs(); s.g = [(p, Mover(flat_mesh('tool', p['rest'], p['F'], M[p['mat']], dict(rest=p['rest']), dict(c=p['col'])))) for p in T.static()]
        for p, m in s.g:
            if p['name'].startswith('fist'): q = m.o.modifiers.new('s', 'SUBSURF'); q.levels, q.render_levels = 0, 2
    def places(s, C, t, blows, side):
        """C: 4x4 of the chisel at rest; blows: moments in seconds. Between the blows the hammer swings back."""
        d = [t - b for b in blows]; near = min(d, key=abs); past = [q for q in d if q >= 0]; jolt = .0075 * math.exp(-min(past) * 13) if past else 0; back = max(0., -near) if near < 0 else near; lift = .30 * float(sm(back, 0, .30)) if near >= 0 else min(.30, 9.5 * back * (.35 + back * 2.2)); K = C @ move((0, 0, .006 - jolt)) @ np.diag((1., 1., 2.6, 1.)); Hm = C @ move((0, 0, .53 + lift)) @ rot('y', 0) @ about((.33, 0, .046), rot('y', lift * 95)); pl = dict(chisel=K, hammer=Hm)
        if s.hand: H = K @ move((-.030, side * .052, .128)) @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.]]); Q = np.eye(4); z_ = V3(0, -side, 0); x_ = V3(1, 0, 0); Q[:3, 2] = z_; Q[:3, 0] = x_; Q[:3, 1] = np.cross(z_, x_); Q[:3, 3] = (-.024, side * .088, .118); pl.update(OH.places('fist', K @ Q, 'grip'))
        return pl
    def to(s, C, t, blows, side=1): A, B = (s.T.at(s.places(C, q, blows, side)) for q in (t, t + 1 / FPS)); [_to(m, a, b) for (_, m), a, b in zip(s.g, A, B)]


def stand_at(p, away, up=(0, 0, 1)):
    """The chisel's place: edge at p, shaft along away."""
    z = np.asarray(away, float); z = z / np.linalg.norm(z); x = np.cross(up, z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M


def blow_chips(p, n_, blows, g, count=260, power=1.):
    T_, P, V, Z = [], [], [], []
    for b in blows: k = count; T_.append(np.full(k, b) + g.uniform(0, .018, k)); P.append(p + g.normal(size=(k, 3)) * .006); d = g.normal(size=(k, 3)) * .75 + np.asarray(n_) * 1.0 + V3(0, 0, .35); V.append(d * g.gamma(1.7, .85, k)[:, None] * power); Z.append(.0011 * g.gamma(1.3, 1., k) + .0004)
    return np.concatenate(T_), np.concatenate(P), np.concatenate(V), np.concatenate(Z)


# ------------------------------------------------------------------ the head that turns
class Still:
    """The step that was carved, held; the neck and the head turn out of it."""
    def __init__(s, rec, J, yaw, nod): s.B0, s.J, s.load0, s.yaw, s.nod = rec['B'], J, rec['load'], yaw, nod; s.T, s.t0, s.heavy, s.v, s.L = 2., rec['t'] + 50., 0., 0., 1.64; s.load = dict(rec['load'])
    def pose(s, t):
        B = {j: s.B0[i].copy() for i, j in enumerate(s.J)}; n0, h0 = B['neck'].copy(), B['head'].copy(); pn, ph = (n0 @ np.append(NECK, 1))[:3], (h0 @ np.append(HEAD, 1))[:3]; a, q = s.yaw(t), s.nod(t); N = move((.10 * a, -.42 * a, .02 * a)) @ about(pn, rot('z', -34 * a), rot('y', -4 * q)); B['neck'] = N @ n0; B['head'] = N @ about(ph, rot('z', -36 * a), rot('y', -9 * q), rot('x', 5 * a * (1 - a) * 4)) @ h0; s.load = dict(s.load0); return B


# ------------------------------------------------------------------ the shots
def gpu(s):
    import bpy
    if os.environ.get('CPU'): return
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'; s.cycles.denoising_use_gpu = True; s.render.threads_mode = 'FIXED'; s.render.threads = 18


def make(shot, frames):
    import bpy
    TURN.clear(); FREE.clear(); PRESS.update(on=False, r=(1., 1.)); side = shot != 'walk'; tmp = tempfile.mkdtemp(); f0, f1 = SHOTS[shot]; rec0 = unpack_bull('elephant'); rug, art = os.path.join(CAST, 'rug.png'), os.path.join(CAST, 'brow.png'); T0 = f0 / FPS
    sun = dict(cut=(-9., 24.), ear=(-8., 26.), tusk=(-10., 24.), eye=(-8., 30.), wide=(-13., 27.), wake=(-20., 28.), turn=(-22., 27.), walk=(80., 27.))[shot]; s, cam = scene(sun=sun, exposure=float(os.environ.get('EXPOSURE', -.75 if side else -.7)), power=21.); gpu(s); s.render.motion_blur_shutter = float(os.environ.get('SHUTTER', .5)); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces = 4, 2, 8; c_.volume_biased = True; c_.volume_step_rate = 1.6; cam.data.dof.use_dof = True; cam.data.clip_start = .02; next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = .13
    b = bull_for('elephant'); b.rec = rec0; b.dress.c = None; b.dress.state = lambda: rec0[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); T = Beast(b, rug, art); import opening_land as LA, opening_dress as OD; crew = None; g = np.random.RandomState(8); movers, clouds = [], []; rock = stone_mat()
    if shot in ('wide', 'turn', 'walk'): M = LA.stuffs(); crew = LA.Troupe(OA.Howdah([r['B'] for r in rec0], b.J, dress=.0075), OD.stuffs(dict(M)), 'crew')
    for o in T.objects() + (crew.ob if crew else []): [turning(m, dust=True) for m in o.data.materials]
    set_u = lambda f_: [setattr(u.outputs[0], 'default_value', f_(m.name)) for m, u in TURN]; still = rec0[F0]
    def chips(name, X, z, floor=-99., mat=None):
        if len(X[0]): c = Chips(name, mat or rock, *X[:3], z, seed=len(movers) + 3, floor=floor); movers.append(lambda f: c.to(f / FPS))
    def dust(X, m, box, cell, jitter, n=20, **k):
        t, p, v = (np.repeat(q, n, 0) for q in X[:3]); m = np.full(len(t), m / n); cl = Puffs(t + g.uniform(0, .10, len(t)), p + g.normal(size=p.shape) * jitter, v * g.uniform(.1, 1., (len(t), 1)) + g.normal(size=p.shape) * jitter * 4, m, box, cell=cell, tint='#ecd2bb', **k); clouds.append(cl)

    if side:
        PRESS['on'] = True; V0 = b.S['V']; dim = os.environ.get('LEAN')
        if shot in ('wide', 'turn') or not dim: wall_side(rock)
        if shot != 'turn': PRESS['r'] = (0., 0.); T.open = (0., 0.); T.to(still, still); crew and crew.to(F0); set_u(lambda n: -1.)
        for m_, _, _ in T.hard:
            if m_.o.name.startswith('lashes'): m_.o.hide_render = shot != 'turn'
        if shot not in ('wide', 'turn'): T.hide.o.modifiers[-1].render_levels = 2
        for m_, _, _ in T.hard:
            if shot == 'cut' and m_.o.name.startswith('band'): m_.o.hide_render = True      # the ring of the far tusk is too coarse for so near an eye
        co = lambda o: cage(o); H_ = b.J.index('head'); eye_o = [m.o for m, _, _ in T.hard if m.o.name.startswith('lids')][1]; E = co(eye_o).reshape(26, 72, 3)[0].mean(0)

    if shot in ('cut', 'ear', 'tusk', 'eye'):
        blows = [k / FPS for k in BLOWS[shot]]; from scipy.spatial import cKDTree; ears = co(T.ears[1][0].o); tk = [m.o for m, _, _ in T.hard if m.o.name.startswith('tusk')][1]; tk = co(tk)
        if shot == 'cut': hide = co(T.hide.o); i = np.flatnonzero((b.S['trunk'] > .9) & (abs(hide[:, 2] - 1.22) < .02)); p = V3(hide[i, 0].max() + .030, 0, 1.22); p[1] = YW - .004; away = V3(.55, -.80, .52); face = V3(.2, -1, .15); C0 = (V3(.10, -.36, .05), V3(.014, 0, .026)); lens, stop, sd = 60, 5.6, 1
        if shot == 'ear': q = ears[:len(ears) // 2]; q = q[(q[:, 2] < np.percentile(q[:, 2], 32)) & (q[:, 2] > np.percentile(q[:, 2], 24))]; p = q[np.argmin(q[:, 0])] + V3(-.004, -.004, 0); away = V3(-.62, -.72, .30); face = V3(-.3, -1, .1); C0 = (V3(.20, -.50, .05), V3(.050, .0, .035)); lens, stop, sd = 52, 5.6, -1
        if shot == 'tusk': q = tk[np.argsort(-tk[:, 0])[:60]]; r_ = tk[abs(tk[:, 0] - (tk[:, 0].max() - .22)) < .03]; p = r_[np.argmin(r_[:, 1])]; away = V3(.25, -.60, .85); face = V3(0, -1, .5); C0 = (V3(.30, -.46, -.08), V3(-.02, 0, .02)); lens, stop, sd = 50, 5.6, 1
        if shot == 'eye': p = E + V3(.050, -.012, -.012); away = V3(.75, -.62, .10); face = V3(.2, -1, .1); C0 = (V3(-.06, -.48, .03), V3(-.030, 0, .012)); lens, stop, sd = 62, 6.3, 1
        cam.data.lens = lens; cam.data.dof.aperture_fstop = stop; tool = Tool(False); C = stand_at(p, away); movers.append(lambda f: tool.to(C, f / FPS, blows, sd)); X = blow_chips(p, face, blows, g); chips('chips', X, X[3]); X2 = blow_chips(p, face, blows, g, 60, .45); dust(X2, .07, (p - [.45, .5, .4], p + [.45, .12, .45]), .011, .012, fall=.18, wind=(-.10, -.06, 0), dens=1., grow=.33)
        def eye(t): j = sum(math.exp(-(t - q) * 16) * math.sin((t - q) * 95) for q in blows if t >= q) * .0016; q = (t - T0) / ((f1 - f0) / FPS); return look(p + C0[0] * (1 - .07 * q) + V3(j, 0, -j) + by_hand(t, 3, .003), p + C0[1] + V3(0, 0, j) + by_hand(t, 4, .003))
        focus = lambda t: float(np.linalg.norm(C0[0] * .97))
    if shot == 'wide':
        for o in T.objects(): pass
        P = co(T.hide.o); f = P[:, 1] < YW - .05; P = P[f]; k = 1500; i = g.randint(len(P), size=k); t = np.sort(g.uniform(T0 - .9, f1 / FPS, k)); X = (t, P[i] + [0, -.02, 0], g.normal(size=(k, 3)) * [.10, .06, .05] + [0, -.10, -.1]); chips('grit', X, .0016 * g.gamma(1.6, 1., k) + .0008, floor=.02); k = 420; i = g.randint(len(P), size=k); X = (g.uniform(T0 - 1.6, f1 / FPS, k), P[i] + [0, -.03, 0], g.normal(size=(k, 3)) * [.12, .06, .06] + [0, -.10, -.25]); dust(X, 7., ((-3.2, -1.5, -1.0), (4.6, .3, 5.2)), 0.05, .10, n=16, fall=.55, wind=(-.12, -.05, 0), dens=1.6, grow=1.8)
        cam.data.lens = 40; cam.data.dof.aperture_fstop = 5.6; q = lambda t: float(sm(t, T0 - .5, f1 / FPS + .6)); C1 = V3(.95, 0, 2.25); eye = lambda t: look(V3(2.75 - .5 * q(t), -8.3 + 1.5 * q(t), 1.35) + by_hand(t, 3, .018), C1 + V3(.10 * q(t), 0, .02) + by_hand(t, 4, .02)); focus = lambda t: float(np.linalg.norm(eye(t)[:3, 3] - V3(1.6, -.2, 2.2)))
    if shot == 'wake':
        Tb = T0 + 8 / FPS; near = lambda c: (np.linalg.norm(c - hp(EYE[0], -EYE[1], EYE[2]), axis=1) < .36) & (c[:, 1] < -.05); e0 = hp(EYE[0], -EYE[1], EYE[2])
        lid = lambda t: float(sm(t, Tb, Tb + .30)); blink = lambda t: max(0., 1 - abs(t - (Tb + .60)) / .07); hv = co(T.hide.o); hv = hv[(np.linalg.norm(hv - E, axis=1) < .42) & (hv[:, 1] < E[1] + .08)]; k = 900; i = g.randint(len(hv), size=k); d_ = np.linalg.norm(hv[i] - E, axis=1); X = (Tb - .16 + d_ * 1.1 + g.exponential(.16, k), hv[i] + [0, -.006, 0], g.normal(size=(k, 3)) * .16 + [0, -.30, .05])
        def life(f): t = f / FPS; T.open = tuple(float(np.clip(1.08 * lid(q) - .9 * blink(q), 0, 1.08)) for q in (t, t + 1 / FPS)); T.to(still, still); u_ = float(sm(t, Tb - .12, Tb + .55)); set_u(lambda n: 2. if n.startswith(('eye', 'lash')) else -1. if n.startswith(('brass', 'band')) else u_ * 1.05)
        movers.append(life); chips('bits', X, .0011 * g.gamma(1.3, 1., len(X[0])) + .0005); dust(X, .07, (E - [.6, .55, .7], E + [.6, .12, .6]), .014, .010, n=8, fall=.35, wind=(-.12, -.03, 0), dens=1., grow=.36)
        a = T.hide.o.data.attributes.new('still', 'FLOAT', 'POINT'); a.data.foreach_set('value', (np.linalg.norm(co(T.hide.o) - E, axis=1) + .16 * (speck(b.S['V'], 9.) - .5) > .20).astype(np.float32))
        for m_ in {k for k in T.hide.o.data.materials} | {k for h_, _, _ in T.hard if h_.o.name.startswith('lids') for k in h_.o.data.materials}:
            for k in m_.node_tree.nodes:
                if k.type == 'BUMP' and 'hide' in m_.name and k.inputs['Strength'].default_value < .95: k.inputs['Strength'].default_value = .30
        cam.data.lens = 65; cam.data.dof.aperture_fstop = 5.; eye = lambda t: look(E + V3(.10, -.72 + .12 * float(sm(t, T0, f1 / FPS)), .015) + by_hand(t, 3, .003), E + V3(.012, 0, .004) + by_hand(t, 4, .002)); focus = lambda t: float(np.linalg.norm(eye(t)[:3, 3] - E)) - .02
    if shot == 'turn':
        n = f1 - f0; Ts = T0 + 2 / FPS; yaw = lambda t: float(sm(t, Ts, Ts + 1.05)) ** 1.15; nod = lambda t: math.sin(math.pi * float(sm(t, Ts, Ts + 1.3))); calm = bull_for('elephant'); calm.dress = None; calm.wind = None; calm.walk = Still(still, b.J, yaw, nod); rec = calm.run(T0, n + 3, FPS, warm=1.5); ears_clear(calm, rec)
        for r in rec: r['dress'] = still['dress']; r['tail'] = still['tail']
        rs = [min(1., float(sm(T0 + k / FPS, Ts - .04, Ts + .42))) for k in range(n + 4)]; w0 = lambda V: sm(V[:, 0], .72, 1.42); FREE[T.hide.o.name] = w0(b.S['V'].astype(float))
        for m, _ in T.ears: FREE[m.o.name] = 1.
        for m, V, j in T.hard: FREE[m.o.name] = 1. if j == H_ else 0.
        for m, sk, q in T.ropes: v = sk.V.astype(float); x = float(v[:, 0].mean()); FREE[m.o.name] = float(sm(x, .72, 1.42))
        a = T.hide.o.data.attributes.new('still', 'FLOAT', 'POINT'); a.data.foreach_set('value', (b.S['V'][:, 0] + .10 * (speck(b.S['V'], 5.) - .5) < .92).astype(np.float32)); e0 = hp(EYE[0], -EYE[1], EYE[2]); region = lambda c: c[:, 0] > .74
        when = lambda c, g_: np.where(c[:, 0] > .98, Ts + .02 + .42 * np.clip(np.linalg.norm(c - e0, axis=1) / 1.3, 0, 1.6) + g_.exponential(.13, len(c)) - .05, 99.); b.walk = calm.walk; sh = Shell(b, rec, region, 420, when, rock, away=1.5, thick=.026, free=w0); sh.t = sh.t - T0; sh.out = lambda k: rs[k]; live = lambda n_: not n_.startswith(('brass', 'cloth', 'pad', 'tassel', 'rope', 'nail'))
        def life(f): k = f - f0; t = f / FPS; PRESS['r'] = (rs[k], rs[k + 1]); T.open = (1., 1.); T.to(rec[k], rec[k + 1]); u_ = float(sm(t, Ts + .02, Ts + .75)); set_u(lambda n_: 2. if n_.startswith(('eye', 'lash')) else u_ * 1.05 if n_ == 'brass' or n_.startswith(('hide', 'ear', 'ivory', 'tusk', 'beads', 'wool', 'hair')) else -1.); sh.to(k)
        crew.to(F0); movers.append(life); X = sh.births(0, n / FPS, g, 30); X = (X[0] + T0, *X[1:]); chips('bits', X, .0030 * g.gamma(1.6, 1., len(X[0])) + .001, floor=.03); k = 900; hx = V3(1.3, 0, 2.3); y = g.uniform(0, 6.28, k); q = np.stack([1.45 + .95 * np.cos(y) * g.uniform(.7, 1.1, k), np.full(k, YW - .05), 2.1 + 1.05 * np.sin(y) * g.uniform(.7, 1.1, k)], 1); Xw = (g.uniform(Ts, Ts + .5, k), q, g.normal(size=(k, 3)) * .8 + [0, -1.4, .3]); chips('burst', Xw, np.minimum(.006 * g.gamma(1.5, 1., k) + .002, .016), floor=.03); j = g.choice(k, 260, False); dust(tuple(q[j] for q in Xw), 12., ((-1.6, -3., -.6), (4.4, .3, 4.4)), .045, .05, n=22, fall=.25, wind=(-.25, -.15, 0), dens=1.5, grow=.9); dust(X, .16, ((-1.0, -2.6, .0), (4.2, .3, 4.2)), .045, .02, n=5, fall=.5, wind=(-.25, -.10, 0), dens=1.5, grow=.8)
        # the wall is broken round the head
        cam.data.lens = 42; cam.data.dof.aperture_fstop = 4.; q = lambda t: float(sm(t, T0 - .2, f1 / FPS + .2)); eye = lambda t: look(V3(2.75 - .25 * q(t), -5.4 + .35 * q(t), 1.55) + by_hand(t, 3, .03), V3(1.78 + .08 * q(t), -.35 * q(t), 2.20) + by_hand(t, 4, .04)); focus = lambda t: float(np.linalg.norm(eye(t)[:3, 3] - (hx + V3(.75, -.25 - 1.0 * yaw(t), 0))))
    if shot == 'walk':
        k0 = 10; X0 = rec0[k0]['B'][b.J.index('pelvis')][:3] @ np.append(HIND[0], 1); x0 = float(X0[0]); wall_front(rock, x0 + 1.05, g); floor_front(x0, rock, g)
        when = lambda c, g_: T0 - .25 + g_.uniform(0, 1.55, len(c)) + .25 * np.clip(1.2 - c[:, 0], 0, 2); sh = Shell(b, rec0, lambda c: (speck(c, 1.7) > .47) & ~((abs(c[:, 0]) < 1.1) & (c[:, 2] > 1.4)), 560, when, rock, away=.8, thick=.022); sh.t = sh.t - T0 + k0 / FPS
        def life(f): k = f - f0 + k0; T.to(rec0[k], rec0[k + 1]); crew.to(k); sh.to(k); u_ = .62 + .40 * float(sm(f / FPS, T0, T0 + 1.1)); set_u(lambda n: 2. if n.startswith(('eye', 'lash', 'skin')) else u_)
        movers.append(life); X = sh.births(k0 / FPS - .2, 2.2, g, 22); X = (X[0] + T0 - k0 / FPS, *X[1:]); chips('bits', X, .0032 * g.gamma(1.6, 1., len(X[0])) + .001, floor=.01); k = 1500; y = g.uniform(-.2, math.pi + .2, k); q = np.stack([np.full(k, x0 + 1.05), 1.35 * np.cos(y) * g.uniform(.6, 1.45, k), np.maximum(.1, 1.8 + 2.7 * np.sin(y) * g.uniform(.9, 1.06, k))], 1); Xw = (T0 + g.uniform(-.55, 1.1, k) ** 1., q, g.normal(size=(k, 3)) * .6 + [1.5, 0, .1]); chips('burst', Xw, np.minimum(.010 * g.gamma(1.4, 1., k) + .002, .030), floor=.02); j = g.choice(k, 380, False); dust(tuple(q[j] for q in Xw), 27., ((x0 - .6, -3.4, -.05), (x0 + 6.2, 3.4, 5.4)), .075, .22, n=20, fall=.30, wind=(.35, -.25, 0), dens=.95, grow=2.6); dust(X, .22, ((x0 - .6, -2.2, -.05), (x0 + 6., 2.2, 4.8)), .06, .02, n=4, fall=.5, wind=(.2, -.2, 0), dens=1.5, grow=1.1)
        cam.data.lens = 40; cam.data.dof.aperture_fstop = 4.; q = lambda t: (t - T0) / ((f1 - f0) / FPS); hx = lambda t: x0 + 3.3 + .82 * (t - T0); eye = lambda t: look(V3(x0 + 7.25 - .85 * q(t), -.95 + .40 * q(t), .70) + by_hand(t, 3, .035) + V3(0, 0, .012 * math.sin(t * 12.6)), V3(hx(t) - .4, -.22 - .12 * q(t), 2.00 + .20 * q(t)) + by_hand(t, 4, .04)); focus = lambda t: float(np.linalg.norm(eye(t)[:3, 3] - V3(hx(t) - .1, 0, 2.3)))
    folder = os.path.join(OUT, 'stone'); os.makedirs(folder, exist_ok=True); print(shot, 'built', flush=True)
    for f in frames:      # names of its own: the cameras above still use p, q and t
        png = os.path.join(folder, '%04d.png' % f)
        if os.path.exists(png): continue
        began = time.time(); [m(f) for m in movers]; files = []
        if not os.environ.get('CLEAR'):
            for i_, cl in enumerate(clouds): vd = os.path.join(tmp, '%s%d_%d.vdb' % (shot, i_, f)); cl.to(f / FPS, vd); files.append(vd)
        rail(cam, (eye(f / FPS), eye((f + 1) / FPS))); cam.data.dof.focus_distance = max(focus(f / FPS), .05); s.frame_set(1); c_.seed = f; s.render.filepath = png + '.part.png'; shoot(png); [os.remove(v_) for v_ in files]; print('picture', f, round(time.time() - began, 1), 's', flush=True)


def wall_front(mat, xw, g):
    """The same wall seen from the front, with the hole the animal has left: ragged edge, thick broken stone, dark behind."""
    y, z = np.arange(-8, 8.01, .022), np.arange(-.02, 9., .022); Y, Z = np.meshgrid(y, z, indexing='ij'); p = np.stack([Y, 0 * Y, Z], -1); e = lambda Y, Z, p: np.where(Z < 2.4, np.abs(Y) - 1.12, np.hypot(np.abs(Y), (Z - 2.4) * .54) - 1.12) + .20 * (speck(p, 2.6) - .5) + .11 * (speck(p, 8.) - .5) + .04 * (speck(p, 24.) - .5); d = e(Y, Z, p); X = xw + rough(Y, Z, 3.) - .05 * np.exp(-np.maximum(d, 0) / .035); F = OC.grid_faces(len(y), len(z)); V = np.stack([X, Y, Z], -1).reshape(-1, 3); ok = (d.ravel()[F] > 0).all(1); flat_mesh('front', V, F[ok], mat, dict(rest=V[:, [1, 0, 2]]))
    # the thickness of the wall along the edge
    E = np.concatenate([F[ok][:, [k, (k + 1) % 4]] for k in range(4)]); q = np.sort(E, 1); _, i, c = np.unique(q[:, 0] * len(V) + q[:, 1], return_index=True, return_counts=True); rim = E[i[c == 1]]; m = V[rim].mean(1); rim = rim[(np.abs(m[:, 1]) < 2) & (m[:, 2] < 6) & (m[:, 2] > .01)]; uq, inv = np.unique(rim.ravel(), return_inverse=True); r = inv.reshape(-1, 2); L = [V[uq]]; n = 14
    for k in range(1, n + 1): q = V[uq].copy(); a = k / n; q[:, 0] -= .75 * a; w = .30 * (speck(q + 7, 3.2) - .35) + .10 * (speck(q + 3, 11.) - .5); cen = np.stack([0 * q[:, 1], np.minimum(q[:, 2], 2.4)], 1); o = q[:, 1:] - cen; o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-6; q[:, 1:] += o * (w * a)[:, None]; L.append(q)
    N = len(uq); P = np.concatenate(L); FF = np.concatenate([np.stack([r[:, 0] + k * N, r[:, 1] + k * N, r[:, 1] + (k + 1) * N, r[:, 0] + (k + 1) * N], 1) for k in range(n)]); flat_mesh('broken', P, FF, mat, dict(rest=P), smooth=False)
    a, b = 6., xw - 8.; dark = plain('dark', '#120b08', 1.); flat_mesh('room', [(xw - .7, -a, 0), (xw - .7, a, 0), (b, a, 0), (b, -a, 0), (xw - .7, -a, a), (xw - .7, a, a), (b, a, a), (b, -a, a)], [(0, 1, 2, 3), (4, 7, 6, 5), (2, 6, 7, 3), (1, 5, 6, 2), (0, 3, 7, 4)], dark, smooth=False)


def floor_front(x0, mat, g):
    """Paving before the wall, with the rubble that has already fallen."""
    x, y = np.arange(x0 - 6, x0 + 13, .03), np.arange(-7, 7, .03); X, Y = np.meshgrid(x, y, indexing='ij'); p = np.stack([X, Y, 0 * X], -1); Z = -.006 + .010 * (speck(p, 1.2) - .5) + .006 * (speck(p, 14.) - .5); u, v = X / .92, Y / .70 + .5 * (np.floor(X / .92) % 2); j = np.minimum(np.abs(u - np.round(u)) * .92, np.abs(v - np.round(v)) * .70); Z = Z - .012 * np.exp(-(j / .010) ** 2); flat_mesh('paving', np.stack([X, Y, Z], -1), OC.grid_faces(len(x), len(y)), stone_mat('paving', tone=.82), dict(rest=p.reshape(-1, 3)))
    k = 2600; c = np.stack([x0 + 1.2 + g.gamma(1.6, .75, k), g.normal(size=k) * 1.35, 0 * g.rand(k)], 1); z = np.minimum(.012 * g.gamma(1.1, 1.3, k) + .003, .12); R_ = rocks(); B = np.stack([R_[i][0] for i in g.randint(12, size=k)]); M = turns(g.normal(size=(k, 3)), g.uniform(0, 6, k)); V = (np.einsum('nij,nkj->nki', M, B) * z[:, None, None] + c[:, None] + [0, 0, 1] * (z * .45)[:, None, None]).reshape(-1, 3); flat_mesh('rubble', V, np.concatenate([R_[0][1] + 8 * i for i in range(k)]), mat, dict(rest=V), smooth=False)


if __name__ == '__main__':
    L = []
    for q in sys.argv[4].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1, int(os.environ.get('STEP', 1)))
    if os.environ.get('SHOT'): make(os.environ['SHOT'], L)
    else:
        for k, (a, z) in SHOTS.items():
            F_ = [f for f in L if a <= f < z and not os.path.exists(os.path.join(OUT, 'stone', '%04d.png' % f))]
            if F_: make(k, F_)
