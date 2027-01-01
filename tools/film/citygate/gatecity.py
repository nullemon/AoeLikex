"""Opening 6, "The city gate": a royal gate in a wall of stone opens, and behind it lies a great city of about 300 BCE.

Sources: Megasthenes (in Arrian and Strabo) on Pataliputra: a wall of timber with loopholes, 570 towers, 64 gates; the beams dug up at
Bulandi Bagh; the city gates, galleries, railings, vaulted roofs with horseshoe gables and pots on the ridge as the reliefs of Bharhut
and Sanchi show towns (only their houses and gates, nothing sacred). Ours: this gate, this street, the colours, the hall at the end.

    python opening_pataliputra.py draw <out> 0-155        W, SAMPLES, NAME, GPU, LEAN (words: far, palace, air, flags), PEOPLE=1 (the later version with people)
"""
import os, sys, math, time, json
ARG = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, q)) for q in ('../openings', '../../blender', '')]; PLAN = os.environ.get('PLAN', os.path.join(HERE, 'plan')); HEAVEN = os.environ.get('HEAVEN', os.path.join(HERE, 'heaven.exr')); CLIMB = os.environ.get('CLIMB', os.path.join(HERE, 'heaven_climb.exr'))
if __name__ == '__main__':
    if len(ARG) < 3: sys.exit(__doc__)
    sys.argv = ['opening_film', 'draw', ARG[1], 'gate6', '0']
sys.modules['opening_pataliputra'] = sys.modules[__name__]          # houses, roofs and things know this file by its old name
import numpy as np
import opening_film as OF, opening_land as LA, opening_army as OA, opening_cloth as OC
from opening_film import *
from opening_people import Man, lin3
import green as GR, gate6 as G6, palace6 as P6, roofs6 as RO, farpalace as FAR          # wall, gate and ground; palace, canal and park; roofs and yards
V3 = lambda x, y, z: np.array((x, y, z), float); R = math.radians
FPS, N = 24, 216          # 9 seconds: shut to 1.2, the leaves part to 3.0, the street, the climb, at 6.5 the sun, then rest
SUN6 = (0., 4.4)          # it rises exactly behind the great arch and the line between the leaves
WIDE, TALL, DEEP = G6.WIDE, G6.TALL, G6.DEEP          # half the way through the gate, its height, its depth
LEAN = os.environ.get('LEAN', '')
TIMBER, WALLS, ROOFS = ('#5d3f28', '#6b4a30', '#4d3524', '#735238', '#5a4632'), ('#c9a77c', '#b98f63', '#d3b990', '#a97b55', '#c4956c', '#dcc8a6'), ('#8a6a42', '#97764c', '#7d5c3a', '#9a5a3c', '#8c4f36', '#a1815a')


class Works:
    """Beams, posts and vaults gathered into one mesh. Every point keeps a place g whose z runs along the grain."""
    def __init__(s, seed=0): s.V, s.F, s.C, s.G, s.M, s.n = [], [], [], [], [], 0; s.g = np.random.RandomState(seed)
    def add(s, V, F, col, mat=0, grain=None, vary=.13, place=None):
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F).reshape(-1, 4); c = np.asarray(lin3(col) if isinstance(col, str) else col) * (1 + s.g.uniform(-vary, vary)); G = place if place is not None else V if grain is None else V @ grain
        s.V.append(V); s.F.append(F + s.n); s.C.append(np.repeat(c[None], len(V), 0)); s.G.append(G + s.g.uniform(0, 40, 3)); s.M.append(np.full(len(F), mat)); s.n += len(V)
    def beam(s, a, b, w, h, col, mat=0, up=(0, 0, 1), end=1.):
        """A squared timber from a to b; its corners are its own points, so that light stays sharp on them."""
        a, b = np.asarray(a, float), np.asarray(b, float); z = b - a; z = z / np.linalg.norm(z); x = np.cross(up, z); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-4 else V3(1, 0, 0); y = np.cross(z, x); Q = np.stack([x, y, z], 1); c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        P = np.array([a + x * u * w / 2 + y * v * h / 2 for u, v in c] + [b + (x * u * w / 2 + y * v * h / 2) * end for u, v in c]); f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]; s.add(P[np.array(f).ravel()], np.arange(24).reshape(6, 4), col, mat, Q)
    def block(s, x0, x1, y0, y1, z0, z1, col, mat=1): s.beam(((x0 + x1) / 2, (y0 + y1) / 2, z0), ((x0 + x1) / 2, (y0 + y1) / 2, z1), abs(x1 - x0) if 0 else abs(y1 - y0), abs(x1 - x0), col, mat, up=(1, 0, 0))
    def post(s, a, b, r0, r1, col, mat=0, seg=9, prof=None):
        a, b = np.asarray(a, float), np.asarray(b, float); z = b - a; L = np.linalg.norm(z); z = z / L; x = np.cross((0, 1, 0) if abs(z[1]) < .9 else (1, 0, 0), z); x /= np.linalg.norm(x); y = np.cross(z, x); prof = prof or [(0, r0), (1, r1), (1, .001)]; an = np.arange(seg) * 2 * math.pi / seg; ring = np.outer(np.cos(an), x) + np.outer(np.sin(an), y)
        P = np.concatenate([a + z * L * t + ring * r for t, r in prof]); i, j = np.meshgrid(np.arange(len(prof) - 1), np.arange(seg), indexing='ij'); q = (j + 1) % seg; s.add(P, np.stack([i * seg + j, i * seg + q, (i + 1) * seg + q, (i + 1) * seg + j], -1), col, mat, np.stack([x, y, z], 1))
    def pot(s, x, y, z, r, col='#8f5133'): s.post((x, y, z), (x, y, z + 2.6 * r), 1, 1, col, 3, 10, [(0, r * .45), (.12, r * .95), (.32, r * 1.05), (.52, r * .7), (.60, r * .34), (.68, r * .52), (.74, r * .2), (1., .004)])
    def vault(s, a, b, half, rise, col, over=.35, thick=.22, gable=True, mat=2, pots=3, wall='#c9a77c', lattice=True):
        """A roof bent like a bow from a to b (its middle line at the height of the eaves), a horseshoe gable at each end."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; sd = np.cross((0, 0, 1), d); up = V3(0, 0, 1); t = np.linspace(-1, 1, 25); ang = t * R(108.); k = np.sin(R(108.))
        prof = lambda q: np.stack([np.sin(ang) * (half + q), (np.cos(ang) + .31) / 1.31 * (rise + q) + .10 * rise * np.exp(-(t / .10) ** 2)], 1); I, O = prof(0.), prof(thick); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; at = lambda P, u: a + d * u + P[:, :1] * sd + P[:, 1:] * up; n = len(t); us = np.linspace(-over, L + over, max(3, int(L / 1.2) + 2)); c = np.arange(n - 1)
        P = np.concatenate([at(O - [0, .05 * math.sin(math.pi * (u + over) / (L + 2 * over))], u) for u in us]); i, j = np.meshgrid(np.arange(len(us) - 1), c, indexing='ij'); Q = np.stack([sd, d, up], 1); s.add(P, np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1), col, mat, place=np.concatenate([np.stack([arc, 0 * arc + u, 0 * arc], 1) for u in us]))
        s.add(np.concatenate([at(I, -over), at(I, L + over)]), np.stack([c, c + n, c + n + 1, c + 1], 1), '#3a2a1c', 0)
        for u, f in ((-over, -1), (L + over, 1)):
            J, K = prof(-.10), prof(thick + .07); s.add(np.concatenate([at(J, u + f * .05), at(K, u + f * .05)]), np.stack([c, c + 1, c + n + 1, c + n], 1), '#6b4a30', 0); s.add(np.concatenate([at(K, u + f * .05), at(K, u - f * .16)]), np.stack([c, c + 1, c + n + 1, c + n], 1), '#6b4a30', 0)
        if gable:
            for u, f in ((.05, -1), (L - .05, 1)):
                m = np.zeros((n, 2)); m[:, 0] = I[:, 0]; s.add(np.concatenate([at(m, u), at(I, u)]), np.stack([c, c + 1, c + n + 1, c + n], 1), wall, 1)
                h = I * [.56, .74]; m[:, 0] = h[:, 0]; s.add(np.concatenate([at(m, u + f * .03), at(h, u + f * .03)]), np.stack([c, c + 1, c + n + 1, c + n], 1), '#120c08', 4)
                for q in np.linspace(-.40, .40, 5): z_ = rise * .74 * (np.cos(np.arcsin(min(1, abs(q) / .56) * .95)) + .31) / 1.31; p = a + d * (u + f * .06) + sd * q * half; s.beam(p, p + up * z_ * .97, .06, .06, '#6b4a30', 0, up=d)
                for q in (.25, .5): p = a + d * (u + f * .08) + up * rise * .74 * q; s.beam(p - sd * half * .52, p + sd * half * .52, .05, .05, '#6b4a30', 0)
                for e in np.linspace(-.92, .92, 9): p = a + d * (u - f * 0.) + sd * math.sin(e * R(100)) * half * .93 + up * ((math.cos(e * R(100)) + .31) / 1.31 * rise * .93); s.beam(p, p + d * f * (over + .22), .09, .09, '#5d3f28', 0)
        for u in np.linspace(.12, .88, pots): p = a + d * L * u; s.pot(p[0], p[1], p[2] + rise * 1.10 + thick - .06, .17)
    def rail(s, a, b, h=.95, col='#6b4a30', step=.62):
        """The railing of the reliefs: uprights with three flat bars between them and a rounded coping."""
        a, b = np.asarray(a, float), np.asarray(b, float); n = max(1, int(np.linalg.norm(b - a) / step)); [s.beam(a + (b - a) * i / n, a + (b - a) * i / n + [0, 0, h], .11, .11, col, 0, up=b - a) for i in range(n + 1)]; [s.beam(a + [0, 0, q * h], b + [0, 0, q * h], .045, .16, col, 0) for q in (.24, .50, .76)]; s.beam(a + [0, 0, h + .05], b + [0, 0, h + .05], .17, .12, col, 0)
    def mesh(s, name, mats):
        V, F = np.concatenate(s.V), np.concatenate(s.F); o = flat_mesh(name, V, F, mats[0], dict(g=np.concatenate(s.G)), dict(c=np.concatenate(s.C)), smooth=False); [o.data.materials.append(m) for m in mats[1:]]; o.data.polygons.foreach_set('material_index', np.concatenate(s.M).astype(np.int32)); o.data.update(); return o


def materials():
    n = Mat('timber6'); c, g = n.col('c'), n.attr('g'); q = n.v('MULTIPLY', g, (11., 11., .7)); a, b = n.noise(q, 1., 5, .62), n.noise(g, 1.1, 3); f = n.noise(n.v('MULTIPLY', g, (60., 60., 1.6)), 1., 3); base = n.v('SCALE', c, n.map(a, .3, .72, .45, 1.35)); base = n.mix(n.map(b, .45, .72, 0., .45), base, '#8d7a66'); n.set(Base_Color=base, Roughness=.78, Specular_IOR_Level=.3, Normal=n.bump(n.f('ADD', a, n.f('MULTIPLY', f, .5)), .012)); timber = n.m
    n = Mat('plaster6'); c, g = n.col('c'), n.attr('g'); a, b = n.noise(g, .8, 5, .62), n.noise(g, 9., 5); z = n.node('SeparateXYZ', n.node('NewGeometry', out=0)).node.outputs[2]; base = n.v('SCALE', c, n.map(a, .3, .7, .68, 1.18)); base = n.mix(n.f('MULTIPLY', n.map(z, .1, 1.6, .75, 0.), n.map(b, .3, .6)), base, '#7a5a3c'); n.set(Base_Color=base, Roughness=.94, Normal=n.bump(b, .012)); plaster = n.m
    n = Mat('roof6'); c, g = n.col('c'), n.attr('g'); w = n.v('ADD', g, n.v('SCALE', n.noise(g, 1.7, 2, out=1), .05)); y = n.node('SeparateXYZ', w).node.outputs; row = n.f('DIVIDE', y[0], .27); k = n.f('FLOOR', row); u = n.f('ADD', n.f('DIVIDE', y[1], .19), n.f('MULTIPLY', k, .5)); one = n.node('TexWhiteNoise', n.node('CombineXYZ', k, n.f('FLOOR', u), 0.)); a, b = n.noise(g, .55, 5, .65), n.noise(g, 22., 3)          # burnt tiles, row over row, every one a little different
    hump = n.f('SINE', n.f('MULTIPLY', n.f('FRACT', u), math.pi)); q = n.node('SeparateXYZ', g).node.outputs[0]; side = n.f('ABSOLUTE', n.f('SUBTRACT', n.f('FRACT', row), .5)); gap = n.f('MULTIPLY', n.map(side, .40, .5, 1., .40), n.map(hump, 0., .45, .45, 1.)); base = n.v('SCALE', c, n.f('MULTIPLY', n.f('MULTIPLY', n.map(one, 0., 1., .68, 1.28), n.map(a, .3, .7, .60, 1.2)), gap)); base = n.mix(n.map(n.noise(g, .9, 4), .55, .72, 0., .5), base, '#4d4632'); n.set(Base_Color=base, Roughness=.92, Specular_IOR_Level=.25, Normal=n.bump(n.f('ADD', n.f('ADD', n.f('MULTIPLY', hump, .8), n.f('MULTIPLY', one, .35)), n.f('ADD', n.f('MULTIPLY', n.map(side, .38, .5, 1., 0.), .7), n.f('MULTIPLY', b, .15))), .035)); roof = n.m
    n = Mat('clay6'); n.set(Base_Color=n.col('c'), Roughness=.7); clay = n.m
    n = Mat('dark6'); n.set(Base_Color='#120c08', Roughness=1.); dark = n.m
    n = Mat('iron6'); g = n.attr('g'); a = n.noise(g, 14., 5, .65); n.set(Base_Color=n.mix(n.map(a, .42, .62), '#2a2724', '#5e3a22'), Roughness=n.map(a, .35, .65, .38, .8), Metallic=n.map(a, .45, .65, .9, .25), Normal=n.bump(a, .006)); iron = n.m
    n = Mat('awning6'); c, g = n.col('c'), n.attr('g'); n.set(Base_Color=n.v('SCALE', c, n.map(n.noise(g, 3., 4), .3, .7, .7, 1.15)), Roughness=.9); tr = n.node('BsdfTranslucent', c); q = n.N.new('ShaderNodeMixShader'); q.inputs[0].default_value = .5; n.L.new(n.b.outputs[0], q.inputs[1]); n.L.new(tr, q.inputs[2]); n.L.new(q.outputs[0], n.o.inputs[0])
    return [timber, plaster, roof, clay, dark, iron, n.m]


# ------------------------------------------------------------------ the gate
def gatehouse(mats):
    """Wall, towers and gateway of gate6.py; gives back the pieces of both leaves."""
    w = Works(5); G6.wall(mats, w); w.mesh('gallery', mats); return [(sy, o) for sy in (1, -1) for o in G6.leaf(sy, mats, Works)]


def turn(sy, a):
    """Where a leaf stands, opened by a degrees into the town. Its spikes look out of the town, to -x."""
    q = R(a); d = V3(math.sin(q), -sy * math.cos(q), 0); n = V3(-math.cos(q), -sy * math.sin(q), 0); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d * sy, -n, (0, 0, 1), (.42, sy * WIDE, 0); return M
def angle(t):          # shut for the first moment, the whole sign to be seen; then the weight gives way
    q = np.clip((t - 1.2) / 1.8, 0, 1); return 87. * float(q ** 1.7 * (1 + 1.7 * (1 - q)))


# ------------------------------------------------------------------ the town
def house(seed, w=7., d=8., floors=2, side=False, rich=0):
    """Front along x at y = 0 looking to -y. side: the vault runs along the street, else its gable looks at it."""
    b = Works(seed); g = b.g; wall, tim, rf = WALLS[g.randint(6)], TIMBER[g.randint(5)], ROOFS[g.randint(6)]; b.block(-.25, w + .25, -1.7, d, -.6, .45, '#8a5a40'); z = .45; n = max(3, int(w / 1.7))
    for f in range(floors):
        h = 2.9 - .2 * f; b.block(0, w, 0 if f == 0 else -.2, d, z, z + h, wall)
        X = np.linspace(.15, w - .15, n + 1)
        for x in X: b.post((x, -1.45, z), (x, -1.45, z + h), .12, .11, tim, 0, 8, [(0, .17), (.07, .17), (.09, .11), (.80, .095), (.83, .15), (.90, .17), (.92, .11), (1., .11)]); b.beam((x, -1.45, z + h - .12), (x, .0, z + h - .12), .13, .18, tim)
        b.beam((-.2, -1.45, z + h), (w + .2, -1.45, z + h), .22, .24, tim); front = -.0 if f == 0 else -.2
        for i in range(n):
            xm = (X[i] + X[i + 1]) / 2; k = g.rand()
            if f == 0 and k < .55 or f and k < .7: q, lo, hi = (.48, .02, 2.05) if f == 0 else (.40, .75, 2.0); b.block(xm - q, xm + q, front - .02, front + .02, z + lo, z + hi, '#120c08', 4); [b.beam((xm + e * (q + .06), front - .05, z + lo), (xm + e * (q + .06), front - .05, z + hi), .12, .12, tim, 0, up=(0, 1, 0)) for e in (1, -1)]; b.beam((xm - q - .2, front - .05, z + hi + .05), (xm + q + .2, front - .05, z + hi + .05), .14, .14, tim)
        if f: b.rail((-.1, -1.5, z + .02), (w + .1, -1.5, z + .02), .85, tim); b.rail((-.1, -1.5, z + .02), (-.1, 0, z + .02), .85, tim); b.rail((w + .1, -1.5, z + .02), (w + .1, 0, z + .02), .85, tim)
        z += h; b.block(-.3, w + .3, -1.75, d + .1, z, z + .2, tim, 0)
        for x in np.arange(-.1, w + .1, .55): b.beam((x, -2.0, z - .02), (x, -1.4, z - .02), .12, .14, tim)
        z += .2
    if rich: b.block(w * .2, w * .8, .5, d - .5, z, z + 2.2, wall); [b.beam((x, .4, z), (x, .4, z + 2.2), .15, .15, tim, 0, up=(0, 1, 0)) for x in np.linspace(w * .2, w * .8, 5)]; b.rail((0, -1.5, z), (w, -1.5, z), .8, tim); z += 2.2; b.vault((w / 2, .1, z), (w / 2, d - .3, z), w * .33, w * .30, rf, wall=wall)
    elif side: b.vault((-.1, d / 2 - .8, z), (w + .1, d / 2 - .8, z), d / 2 + .5, 2.5, rf, wall=wall, pots=4)
    else: b.vault((w / 2, -1.6, z), (w / 2, d, z), w / 2 + .1, w * .40, rf, wall=wall)
    return b


rise = FAR.rise          # the land climbs a little to the palace and falls to the river behind it
STREET = 6.2          # half the breadth between the plinths
def again(o, M):
    """The same mesh once more in another place."""
    import bpy
    from mathutils import Matrix
    q = o.copy(); q.data = o.data; bpy.context.scene.collection.objects.link(q); q.matrix_world = Matrix(np.asarray(M).tolist()); return q
def at(x, y, z=0., a=0., k=1.): c, s_ = math.cos(a) * k, math.sin(a) * k; return np.array([(c, -s_, 0, x), (s_, c, 0, y), (0, 0, k, z), (0, 0, 0, 1.)])


#   foot, height, breadth below and above, colour, density, curl, tearing, speed, noise size, seed: seven fires, each its own
RO.Smokes.FIRES = tuple((*p, *q[:2], q[2] * 1.7, q[3] * 1.5, *q[4:]) for p, q in zip(FAR.SMOKE, ((4.7, 30., .20, 2.3, (.62, .70, .82), .85, 7.5, .62, 1.1, .30, 3.), (4.7, 22., .34, 1.9, (.86, .84, .80), .5, 4.2, .56, .7, .55, 41.), (4.7, 48., .35, 4.6, (.72, .74, .80), .65, 12.0, .60, 2.0, .17, 77.),
    (4.7, 36., .24, 3.4, (.80, .76, .72), .55, 9.0, .70, 1.4, .24, 19.), (4.7, 17., .18, 1.3, (.70, .76, .86), .7, 3.4, .50, .9, .62, 58.), (4.7, 56., .40, 6.0, (.78, .78, .82), .5, 15.0, .58, 2.4, .14, 91.), (4.7, 40., .30, 3.0, (.88, .82, .76), .6, 6.5, .66, 1.7, .35, 113.))))
def town(mats):
    """Palace, and the houses of houses6.py on both sides of the great street and lane behind lane."""
    P6.boat = lambda *a, **k: None          # the royal boats of things6.py lie there instead (market)
    if 'palace' not in LEAN: FAR.build(mats, Works)
    import houses6 as H6
    H6.fill(mats, FAR.free, FAR.X_TOWN - FAR.SQUARE - 3, **(dict(deep=3, long=120.) if 'far' in LEAN else dict(deep=46, long=1250.)))
    if 'far' not in LEAN:
        G = LA.Grove(9); g = np.random.RandomState(4)
        [P6.crown(G, 'mango', 160 + i, *((8.6, 4.3, 6.6), (9.8, 3.8, 7.6), (8.0, 4.4, 6.2), (10.4, 4.6, 7.4))[i], ('#557534', '#64843a', '#48682c', '#7a9444'), .20, 21000) for i in range(4)]; [P6.palms(G, 180 + i) for i in range(4)]
        for k, (x, y) in enumerate(FAR.TREES): G.put(('mango', 'palm', 'mango', 'neem')[k % 4], x, y, g.uniform(.95, 1.35), g.uniform(0, 6.3), k, float(rise(x)))
        for k in range(520): x = g.uniform(40, 1250); y = g.uniform(-1, 1) * (x * .52 + 20); (abs(y) > 15 and not FAR.free(x, y) and not H6.built(x, y, 1.)) and G.put(('neem', 'date', 'neem')[k % 3], x, y, g.uniform(.9, 1.6), g.uniform(0, 6.3), k % 3, float(rise(x)))


def earth():
    n = Mat('street'); p = n.node('NewGeometry', out=0); a, b, c = n.noise(p, .5, 5, .6), n.noise(p, 7., 5, .65), n.noise(n.v('MULTIPLY', p, (.35, 1.6, 1.)), 1., 5); n.set(Base_Color=n.mix(n.map(c, .46, .75), n.mix(n.map(a, .3, .7), '#8f6d48', '#b18d62'), '#7a5a3a'), Roughness=.95, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', b, .5), n.f('MULTIPLY', c, 1.2)), .07))
    xs = np.r_[np.arange(-40, 60, 1.), np.linspace(60, FAR.X_TOWN - 5., 60)]; ys = np.r_[-1200, -400, -100, np.arange(-20, 21, 1.), 100, 400, 1200]; X, Y = np.meshgrid(xs, ys, indexing='ij'); return flat_mesh('street', np.stack([X, Y, rise(X) - .30 * (abs(Y) < 7.2)], -1).reshape(-1, 3), OC.grid_faces(len(xs), len(ys)), n.m)


def market(mats):
    """The market of things6.py: every stall is built by itself, so no two are alike. The middle of the street stays free."""
    import things6 as T
    from mathutils import Matrix
    M = T.materials(); g = np.random.RandomState(31); lying = T.sack; UP = np.array([(0, 0, -1.95, .20), (0, 1.62, 0, 0), (.66, 0, 0, .235), (0, 0, 0, 1.)])
    T.sack = lambda h, m, *a, **k: None if np.asarray(m)[2, 3] > 1.1 else lying(h, np.asarray(m) @ UP, *a, **k)          # sacks on the ground stand; lying ones looked like stones
    def put(kind, seed, x, y, a=0., k=1.): o = T.thing(kind, seed, x > 62).mesh(kind, M); o.matrix_world = Matrix(at(x, y, float(rise(x)), a, k).tolist()); return o
    ROW = {1: ('stall_garlands', 'stall_fruit', 'stall_cloth', 'stall_black', 'stall_grain', 'stall_spice', 'stall_pots', 'stall_veg'), -1: ('stall_fruit', 'stall_cloth', 'stall_spice', 'stall_garlands', 'stall_black', 'stall_grain', 'stall_veg', 'stall_pots')}
    SMALL = ('baskets', 'jars', 'bales', 'plants', 'scales', 'pots', 'heaps', 'wheel', 'silks', 'loom', 'lamps', 'anvil')
    for sy in (1, -1):
        x = 13.6 if sy > 0 else 16.2; a = 0. if sy > 0 else math.pi
        for n in range(110):
            if x > 110 and g.rand() < .38: x += g.uniform(3., 9.); continue
            if x > FAR.X_TOWN - FAR.SQUARE - 8: break
            if (sy, n) == (-1, 1): put('wheel', 5, x, sy * 3.7, a); put('pots', 6, x + 2.1, sy * 4.5, a); put('jars', 9, x - 1.9, sy * 5.0, a + .2); x += 5.2; continue          # a potter's wheel with fresh pots before the house
            if (sy, n) == (-1, 2): put('cart', 6, x + .4, sy * 3.9, .12); x += 6.6; continue
            if (sy, n) == (1, 5): put('well', 7, x, sy * 3.9, a); x += 4.4; continue
            put(ROW[sy][n % 8], 11 + n * 2 + (sy > 0), x, sy * (STREET - 1.45 + g.uniform(-.2, .15)), a + g.uniform(-.05, .05)); put(SMALL[(n * 5 + 3 * (sy > 0)) % 12], 40 + n * 2 + (sy > 0), x + 2.95, sy * (STREET - 1.3 - g.uniform(.2, .6)), a + g.uniform(-.25, .25)); x += 5.9 + g.uniform(-.2, 1.1)
    for kind, seed, x, y, a in (('heaps', 71, 12.2, 1.95, .12), ('baskets', 72, 17.6, -1.95, math.pi + .2), ('baskets', 75, 22.8, 1.9, -.15), ('heaps', 74, 31., -1.95, math.pi - .1), ('baskets', 77, 38., 1.8, .1)): put(kind, seed, x, y, a, .92)          # goods on the ground in the way of the eye
    b = Works(77); q = b.g
    for k in range(620):          # fallen petals
        x, y, a, l = q.uniform(7, 42), q.normal() * 2.2, q.uniform(0, 6.3), q.uniform(.018, .034); c, e = math.cos(a) * l, math.sin(a) * l; b.add([(x - c, y - e, .036), (x + e * .6, y - c * .6, .040 + q.uniform(0, .012)), (x + c, y + e, .038), (x - e * .6, y + c * .6, .042 + q.uniform(0, .012))], [(0, 1, 2, 3)], ('#e8dccb', '#d98a4a', '#c4506a', '#e0b04a')[q.randint(4)], 6)
    b.mesh('petals_', mats)
    for kind, x, y, a in (('boat_peacock', 206., 16.5, math.pi - .30), ('boat_lotus', 226., -17., math.pi + .22)): o = T.thing(kind, 3).mesh(kind, M); o.matrix_world = Matrix(at(*FAR.place(x, y, P6.WATER), a, 1.8).tolist())
    return T.Flock(12, (17.8, .1), M, k0=66, way=34., wide=2.3)


def long_cloth():
    """Man of opening_people.py with the lower cloth down to the calf."""
    import inspect, opening_people as OP
    src = inspect.getsource(OP.Man); assert src.count('g.uniform(.50, .66)') == 1; space = dict(OP.__dict__); exec(src.replace('g.uniform(.50, .66)', 'g.uniform(.27, .40)').replace('.115 if not riding', '.085 if not riding'), space); return space['Man']


class Walker:
    """Somebody in the street: wrapped lower cloth, bare chest or a shawl, turban; some carry a jar or a bale on the head."""
    def __init__(s, seed, v): 
        import opening_women as OW
        if seed % 3 == 2: s.m = OW.Woman(seed, .020, OW.DRESS[seed // 3 % 4], veil=True)          # women in a long wrapped cloth, a second one over head and shoulders
        for q in range(9 if seed % 3 != 2 else 0):          # nobody of that time wore trousers or a sewn coat: a wrapped cloth, bare legs; one in four a second cloth over the body
            s.m = long_cloth()('mahout', 40 + seed + 100 * q, .020)
            if any(e[0] == 'tunic' for e in s.m.parts) == (seed % 4 == 3): break
        keep = [i for i, e in enumerate(s.m.parts) if e[0] != 'legs']; s.m.parts = [s.m.parts[i] for i in keep]; s.m.skins = [s.m.skins[i] for i in keep]; s.v = v; s.T_ = np.random.RandomState(seed).uniform(1.0, 1.15); s.th = OA.Things(); s.load = seed % 4 == 1; s.load and s.th.add('jar', *(lambda P: (P[0] - [0, 0, .065], P[1]))(OA.turned([(0, .08), (.05, .15), (.16, .19), (.27, .14), (.31, .07), (.36, .10), (.37, .02)], 16)), 'wood', '#8f5133', 'top')
    def static(s): return [dict(name=n, F=F, mat=m, rest=V, col=c) for n, V, F, W, m, c in s.m.parts] + s.th.static()
    def at(s, k):
        t = k / FPS; z = s.m.size; B = s.m.march(t, 0., 0., s.v, s.T_, carry={-1: ((.10, -.22, 1.80), (.2, .9, .3))} if s.load else None); top = np.eye(4); top[:3, 3] = (B['head'] @ np.append(V3(-.01, 0, 1.755) * z, 1))[:3]; return s.m.mesh(B) + s.th.at(dict(top=top))


def people(M):
    """Eighteen people of their own; each is seen several times, far apart, turned and set off differently."""
    g = np.random.RandomState(6); out = []; T = [LA.Troupe(Walker(i, 1.0 + .12 * (i % 4)), M, 'folk%d' % i) for i in range(18)]; spots = []
    for k in range(150): x = 11 + 150 * (k / 150) ** 1.35 + g.uniform(-1, 1); y = g.uniform(-1, 1) * (STREET - 2.4); spots.append((x, y))
    for k, (x, y) in enumerate(spots):
        t = T[k % 18]; away = g.rand() < .5; a = g.uniform(-.12, .12) + (0 if away else math.pi); y = abs(y) * (1 if away else -1) if abs(y) > 1. and g.rand() < .8 else y; x = x + (3.5 if not away else 0)
        for o in t.ob:
            if k < 18: o.matrix_world = __import__('mathutils').Matrix(at(x, y, float(rise(x)), a).tolist())
            else: again(o, at(x, y, float(rise(x)), a))
    return T


def bulls(M):
    import inspect
    exec(inspect.getsource(LA.FarBull).replace('class FarBull', 'class TownBull').replace('range(100)', 'range(%d)' % (N + 2)), LA.__dict__); walk = bull_for('elephant').walk
    L = []
    for i, (x, y, ph) in enumerate(((21., 1.5, .1), (38., -1.6, .6), (62., 1.8, .3))): L.append(LA.TownBull(walk, ph, x, y, M, i))
    return L


def grey(me):
    """Pigeons: slate grey, not violet."""
    for n in ('c', 'd'):
        a = me.color_attributes.get(n)
        if a: v = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', v); v = v.reshape(-1, 4); l = v[:, :3] @ np.array((.3, .55, .15), np.float32); v[:, :3] = (.12 * v[:, :3] + .88 * l[:, None] * np.array((1.24, 1.06, .84), np.float32)) * .62; a.data.foreach_set('color', v.ravel())


def flags(mats):
    """Eight long banners before the houses, each with its own colour, height, size and its own moment of the wind."""
    F = LA.army_flags(0.)[:4]; out = []; g = np.random.RandomState(2); LONG = N + 72; b = Works(8); from mathutils import Matrix
    for i, f in enumerate(F):
        kept = os.path.join(CAST, 'townflag%d_%d.npy' % (i, LONG))
        if not os.path.exists(kept): f.run(LONG, warm=2., sub=16); np.save(kept, np.asarray(f.rec, np.float32))
    for k, (x, sy) in enumerate(((17.5, -1), (25., 1), (36., -1), (47., 1), (58., -1), (70., 1), (83., -1), (95., 1))):
        q = type('Cloth', (), {})(); q.rec = np.load(os.path.join(CAST, 'townflag%d_%d.npy' % (k % 4, LONG)))[(k // 4) * 66:]; first = np.asarray(q.rec[0]).reshape(-1, 3)
        o = flat_mesh('banner%d' % k, first, OC.grid_faces(33, 21), LA.flag_plain('town%d' % k, ('#a8321f', '#d09a35', '#6a7a4a', '#7a2438', '#d8cba6', '#c8602a', '#38506e', '#b8862c')[k]), dict(at=np.stack([*np.meshgrid(np.linspace(0, 1, 33), np.linspace(0, 1, 21), indexing='ij'), np.zeros((33, 21))], -1).reshape(-1, 3)))
        h = 8.2 + g.uniform(-.9, 2.); y = sy * (STREET - .15); z = float(rise(x)); size = g.uniform(.78, 1.12); o.matrix_world = Matrix(at(x, y, z + h - float(first[:, 2].max()) * size, g.uniform(-.25, .25), size).tolist()); b.post((x, y, z), (x, y, z + h + .3), .07, .045, TIMBER[k % 5], 0, 7); b.pot(x, y, z + h + .28, .07, '#b08a3c'); out.append((Mover(o), q))
    b.mesh('poles', mats); return out


# ------------------------------------------------------------------ the picture
def lens(t): return 24. + 16. * ease(t, 3.8, 7.3)
def way():
    """How far along the street, 0 to 1: gathers speed softly, goes evenly through the gate, comes to rest softly."""
    t = np.linspace(-.1, 12., 2421); v = np.array([ease(q, -.1, 2.7) * (1 - ease(q, 3.7, 7.7)) for q in t]); x = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; return t, x / x[-1]
WAY = way()
def eye(t):
    """One movement without a bend, always on the middle line: slowly to the shut gate, through it, up over the street, and to rest before the palace."""
    x = -13.9 + 35.7 * float(np.interp(t, *WAY)); z = 1.75 + 17.6 * ease(t, 3.0, 7.7) + 44. * ease(t, 3.9, 8.1); p = R(8.6 - 8.3 * ease(t, .9, 7.0)); a = V3(x, 0., z); return look(a, a + V3(math.cos(p), 0., math.sin(p)))
def sunplace(t):
    """Where the heart of the lattice stands in the picture (0 to 1 from the upper left)."""
    M = np.asarray(eye(t), float); v = M[:3, :3].T @ (V3(FAR.FX, 0, FAR.SUN_AT) - M[:3, 3]); k = lens(t) / 36.; return .5 + v[0] / -v[2] * k, .5 - v[1] / -v[2] * k * 16 / 9


def air():
    """Dust in the light under the gate, and thin smoke over the roofs."""
    L = []
    def box(name, a, b, dens, tint, g=.55, noise=0., low=0.):
        n = Mat(name); p = n.node('NewGeometry', out=0); d = n.map(n.noise(p, noise, 4, .6), .34, .72, .15, 1.) if noise else 1.; q = n.node('SeparateXYZ', p).node.outputs; d = n.f('MULTIPLY', d, n.f('MULTIPLY', n.map(q[2], 0., low, 1., 0., 'SMOOTHERSTEP'), n.f('MULTIPLY', n.map(n.f('ABSOLUTE', q[1]), 2., 6.5, 1., 0., 'SMOOTHERSTEP'), n.map(q[0], 8., 28., 1., 0., 'SMOOTHERSTEP')))) if low else d; n.L.new(n.node('VolumeScatter', lin(tint).tolist(), n.f('MULTIPLY', d, dens), g), n.o.inputs['Volume']); [n.L.remove(q) for q in list(n.o.inputs[0].links)]
        o = flat_mesh(name, [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), n.m, smooth=False); o.visible_shadow = False
    k = float(os.environ.get('AIR', .004)); box('gateair', (.7, -6.6, -.2), (28, 6.6, 2.2), k, '#fff0d8', .6, .5, 2.2)          # only dust close to the ground, where the light runs in; clear air before the leaves


def probe(s, cam, f):
    """What stands at each spot of picture f? Writes run/probe.npz: names and places on a grid of 240 x 135."""
    import bpy
    from mathutils import Vector
    M = np.array(eye(f / FPS)); w = 36. / lens(f / FPS); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); names, P = [], []
    for j in range(135):
        for i in range(240):
            q = M[:3, :3] @ np.array((((i + .5) / 240 - .5) * w, -((j + .5) / 135 - .5) * w * 9 / 16, -1.)); q /= np.linalg.norm(q); o = Vector(M[:3, 3]); hit = False
            for _ in range(6):
                hit, at_, n_, _i, ob, _m = s.ray_cast(dg, o, Vector(q))
                if not hit or not ob.name.startswith(('smoke', 'air', 'dust', 'pigeons')): break
                o = at_ + Vector(q) * .02
            names.append(ob.name if hit else ''); P.append(tuple(at_) if hit else (0, 0, 0))
    np.savez('run/probe.npz', n=np.array(names).reshape(135, 240), p=np.array(P).reshape(135, 240, 3)); print('probe done', flush=True)


FIRES=None
def sill_(G):
    import bpy, bmesh
    for o in list(G):
        if o.name.split('.')[0] not in ('wall','joints','jamb'): continue
        M=np.array(o.matrix_world); n=len(o.data.vertices); V=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; low=(V[:,2]<.16)&(np.abs(V[:,1])<WIDE+.05)&(V[:,0]>-2.5)&(V[:,0]<8.)
        if not low.any(): continue
        q=o.copy(); q.data=o.data.copy(); q.name='sill'; bpy.context.scene.collection.objects.link(q)
        for ob,kill in ((o,low),(q,~low)):
            b=bmesh.new(); b.from_mesh(ob.data); b.verts.ensure_lookup_table(); F=[f for f in b.faces if (all(kill[w.index] for w in f.verts) if ob is o else any(kill[w.index] for w in f.verts))]; bmesh.ops.delete(b,geom=F,context='FACES_ONLY'); b.to_mesh(ob.data); b.free()
        a=q.data.color_attributes.get('c'); C=np.empty(len(a.data)*4,np.float32); a.data.foreach_get('color',C); C=C.reshape(-1,4); C[:,:3]*=(.66,.60,.53); a.data.foreach_set('color',C.ravel()); q.data.update()
        print('sill from',o.name,int(low.sum()),flush=True)


def soft_blade(s,l0,P=(26.,1.6,11.5)):
    """The same lamp for ground and street. Its light is even on the floor, gets weaker over the first metres of street and breaks up raggedly, like sun between roofs: the cone's edge is never seen."""
    import bpy
    l=l0.copy(); l.name='blade2'; l.use_nodes=True; m=Mat.__new__(Mat); m.N,m.L=l.node_tree.nodes,l.node_tree.links; out=next(k for k in m.N if k.type=='OUTPUT_LIGHT'); q=m.node('SeparateXYZ',m.node('NewGeometry').node.outputs['Incoming']).node.outputs; iz=m.f('DIVIDE',-P[2],m.f('ADD',q[2],0.)); gx=m.f('ADD',m.f('MULTIPLY',q[0],iz),P[0]); gy=m.f('ADD',m.f('MULTIPLY',q[1],iz),P[1]); p=m.node('CombineXYZ',gx,gy,0.)
    w=m.noise(m.v('MULTIPLY',p,(.20,.42,1.)),1.,4,.55); gx2=m.f('ADD',gx,m.f('MULTIPLY',m.f('ADD',w,-.5),15.)); gx2=m.f('ADD',gx2,m.f('MULTIPLY',gy,-.35)); fall=m.map(gx2,-1.5,13.5,1.,0.,'SMOOTHERSTEP'); hard=m.map(gx,10.,15.,1.,0.,'SMOOTHERSTEP')
    dx,dy=m.f('ADD',gx,-P[0]),m.f('ADD',gy,-P[1]); r2=m.f('ADD',m.f('ADD',m.f('MULTIPLY',dx,dx),m.f('MULTIPLY',dy,dy)),P[2]**2); even=m.f('MINIMUM',m.f('POWER',m.f('DIVIDE',r2,808.),1.5),1.3); em=m.node('Emission',(1.,1.,1.),m.f('MULTIPLY',m.f('MULTIPLY',fall,hard),even)); m.L.new(em,out.inputs[0]); o=bpy.data.objects.new('blade2',l); s.collection.objects.link(o); o.matrix_world=bpy.data.objects['blade'].matrix_world.copy(); o.visible_camera=False; return l


def CR(p):
    import bpy
    s=bpy.context.scene; im=s.render.image_settings; im.media_type='MULTI_LAYER_IMAGE'; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'; e=p[:-4]+'.exr'; s.render.filepath=e+'.part.exr'; bpy.ops.render.render(write_still=True)
    im.media_type='IMAGE'; im.file_format='PNG'; im.color_mode='RGB'; im.color_depth='16'; bpy.data.images['Render Result'].save_render(p+'.part.png',scene=s); os.replace(e+'.part.exr',e); os.replace(p+'.part.png',p)


def haze():
    """Morning haze without a box: it grows slowly with the distance, lies low, and has soft banks. Its strength is one value for the whole picture."""
    import bpy
    v=bpy.data.node_groups.new('hz','ShaderNodeTree'); v.interface.new_socket('k',in_out='OUTPUT',socket_type='NodeSocketFloat'); o_=v.nodes.new('NodeGroupOutput'); val=v.nodes.new('ShaderNodeValue'); v.links.new(val.outputs[0],o_.inputs[0]); val.outputs[0].default_value=0.
    for m in list(bpy.data.materials):
        if not m.node_tree or m.name.startswith(('dust','smoke','gateair')): continue
        n=Mat.__new__(Mat); n.m,n.N,n.L=m,m.node_tree.nodes,m.node_tree.links; o=next((k for k in n.N if k.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links: continue
        src=o.inputs[0].links[0].from_socket; g=n.N.new('ShaderNodeGroup'); g.node_tree=v; p=n.node('NewGeometry',out=0); q=n.node('SeparateXYZ',p).node.outputs; d=n.f('MAXIMUM',n.f('ADD',q[0],-4.),0.); H=json.loads(os.environ.get('HAZE','{"h0":7,"T":0.5,"D":260,"col":[1,0.80,0.60],"E":0.75}')); D,T,h0,h1=H.get('D',170.),H.get('T',.62),H.get('h0',5.),H.get('h1',.055)
        far=n.f('SUBTRACT',1.,n.f('EXPONENT',n.f('DIVIDE',d,-D))); hh=n.f('ADD',h0,n.f('MULTIPLY',d,h1)); up=n.f('SUBTRACT',q[2],n.f('MULTIPLY',n.map(d,60.,800.,0.,1.),26.)); low=n.f('EXPONENT',n.f('DIVIDE',n.f('MAXIMUM',up,0.),n.f('MULTIPLY',hh,-1.))); bank=n.map(n.noise(n.v('MULTIPLY',p,(.018,.05,.09)),1.,3,.5),.3,.7,.78,1.18)
        fac=n.f('MULTIPLY',n.f('MULTIPLY',n.f('MULTIPLY',far,low),n.f('MULTIPLY',bank,T)),n.f('MULTIPLY',g.outputs[0],n.node('LightPath'))); e=n.node('Emission',tuple(H.get('col',(1.,.66,.42))),H.get('E',.62)); x=n.N.new('ShaderNodeMixShader'); n.L.new(fac,x.inputs[0]); n.L.new(src,x.inputs[1]); n.L.new(e,x.inputs[2]); n.L.new(x.outputs[0],o.inputs[0])
    return val.outputs[0]


def draw(frames):
    global FIRES
    def FIRES():
        import bpy; q=set(bpy.data.objects); f=G6.fires(MATS[0],Works); GATE_.extend([o for o in bpy.data.objects if o.type=='MESH' and o not in q]); return f
    MATS=[None]; GATE_=[]
    os.environ.setdefault('RIM', '16')
    import bpy, tempfile
    from mathutils import Matrix
    t0 = time.time(); s, cam = scene(sun=SUN6, exposure=float(os.environ.get('EXPOSURE', .05)), clouds=.7, cloudseed=5., power=float(os.environ.get('POWER', 100.))); c = s.cycles; c.max_bounces, c.diffuse_bounces, c.transparent_max_bounces = 5, 3, 10
    if hasattr(c, 'volume_biased'): c.volume_biased = True
    s.view_settings.look = 'AgX - High Contrast'; s.view_settings.white_balance_temperature = float(os.environ.get('WARM', 8000)); cam.data.lens = 24; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.; s.render.motion_blur_shutter = float(os.environ.get('SHUT', .2))
    import opening_mist as MI
    MI.card(s)
    l = bpy.data.lights.new('blade', 'SPOT'); blade = float(os.environ.get('BLADE', 260000)); l.color = (1., .74, .42); l.spot_size = R(62); l.spot_blend = .5; l.shadow_soft_size = .25; o = bpy.data.objects.new('blade', l); s.collection.objects.link(o); o.matrix_world = Matrix(look((26., 1.6, 11.5), (-4., -.2, 1.)).tolist()); o.visible_camera = False          # the morning sun once more, only for the gate: it cuts through the gap and the cracks into the dust
    def sheet(name, at_, to_, size, power, col): q = bpy.data.lights.new(name, 'AREA'); q.energy, q.color, q.size = power, col, size; o = bpy.data.objects.new(name, q); s.collection.objects.link(o); o.matrix_world = Matrix(look(at_, to_).tolist()); o.visible_camera = False; return q
    side = float(os.environ.get('SIDE', 1100)); sheet('skyleft', (-15., 13., 15.), (0., -1.5, 4.5), 9., side, (.62, .78, 1.))
    slant = bpy.data.lights.new('slant', 'SUN'); slant.color = (1., .66, .34); slant.angle = R(.9); so = bpy.data.objects.new('slant', slant); s.collection.objects.link(so); a_, e_ = R(33.), R(19.); so.matrix_world = Matrix(look((60 * math.cos(a_), 60 * math.sin(a_), 60 * math.tan(e_)), (0, 0, 0)).tolist())          # morning light between the houses: long shadows across the street, warm edges on ridges and thatch
    gold = sheet('goldlight', (-10., 6.5, 9.5), (.3, 0., 4.1), 3.4, 420., (1., .80, .52)); go_ = bpy.data.objects['goldlight']          # only for the elephant: something bright and warm for the gold to mirror
    lamps_ = G6.lamps(STREET); mats = G6.more(RO.more(materials())); Works.vault = RO.vault; M = LA.stuffs(); MATS[0]=mats; leaves = gatehouse(mats); GATE=[o for o in bpy.data.objects if o.type=='MESH']; sill_(GATE); stones = bpy.data.collections.new('stoneonly'); [stones.objects.link(o) for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in ('wall', 'joints', 'jamb', 'lintel', 'band')]
    for e in (1, -1): soft = sheet('reveal%d' % e, (-3.2, -e * 1.2, 4.6), (.1, e * 4.9, 4.4), 4.5, float(os.environ.get('REVEAL', 85.)), (1., .74, .48)); bpy.data.objects['reveal%d' % e].light_linking.receiver_collection = stones          # the side walls are no darker than the frame beside them
    front = sheet('frontlight', (-11., 0., 5.2), (0., 0., 4.6), 7., float(os.environ.get('FRONT', 330.)), (1., .70, .40)); bpy.data.objects['frontlight'].light_linking.receiver_collection = bpy.data.collections.new('frameonly'); [bpy.data.collections['frameonly'].objects.link(o) for o in stones.objects]          # the same warm light on every stone of the gate
    only = bpy.data.collections.new('goldonly'); [only.objects.link(o) for o in G6.HALVES.values()]; go_.light_linking.receiver_collection = only; os.environ.setdefault('DISC', '0,%.3f' % math.degrees(math.atan2(FAR.SUN_AT - eye(8.6)[2][3], FAR.FX - eye(8.6)[0][3]))); GATE+=[o for o in bpy.data.objects if o.type=='MESH' and o not in GATE]; earth(); GR.street(PLAN, rise); town(mats); GR.grow(PLAN, rise, *((3000, 1000) if 'green' in LEAN else ())); 'green' in LEAN or GR.trees(rise, __import__('houses6'), P6); flock = market(mats); print('town', round(time.time() - t0, 1), flush=True); doves = RO.Pigeons(); far_ = RO.Pigeons(34, (330., 34., 44.), 9); far_.T0 = 6.0; [grey(m) for m in {o.data for o in [flock.o, *flock.down, doves.o.o, far_.o.o]}]; each = [flock, doves, far_, (lambda q,f: (GATE.extend([o for o in bpy.data.objects if o.type=='MESH' and o not in q]), f)[1])(set(bpy.data.objects), G6.fires(mats, Works)) if False else FIRES(), G6.Swap(angle)]; RO.yards(mats, Works, lambda x, y: FAR.free(x, y) or __import__('houses6').built(x, y, 2.6), rise)
    if os.environ.get('PEOPLE', '0') == '1': import morning as MO; each += MO.people(sys.modules[__name__], rise, 'folk' in LEAN); print('people', round(time.time() - t0, 1), flush=True)
    print('elephants', round(time.time() - t0, 1), flush=True)
    GR.beams(); SKY2 = GR.heaven(HEAVEN, float(os.environ.get('SKYLIGHT', 1.)), json.loads(os.environ.get('SKYTINT', '[1,1,1]')), CLIMB if max(frames) > 119 and os.path.exists(CLIMB) else None); bpy.data.objects['sun'].data.energy *= float(os.environ.get('LOWSUN', .5)); F = flags(mats) if 'flags' not in LEAN else []; print('flags', round(time.time() - t0, 1), flush=True)
    P6.clear_air(560., 9000.); HZ=haze(); 'air' in LEAN or air(); each.append(RO.Smokes(rise)); d = os.path.join(os.path.abspath(ARG[1]), os.environ.get('NAME', 'gate6')); os.makedirs(d, exist_ok=True)
    if os.environ.get('PROBE'): return probe(s, cam, int(os.environ['PROBE']))
    GATE+=GATE_; gc=bpy.data.collections.new('gateonly'); [gc.objects.link(o) for o in GATE]; l2=None
    def setlinks(on): o_=bpy.data.objects['blade']; o_.light_linking.receiver_collection=gc if on else None
    setlinks(True); airm=next((m for m in bpy.data.materials if m.name.startswith('gateair')),None) or (air(),next(m for m in bpy.data.materials if m.name.startswith('gateair')))[1]; airk=next(n_ for n_ in airm.node_tree.nodes if n_.type=='VOLUME_SCATTER'); airl=airk.inputs['Density'].links[0].from_node; airv=[i for i in airl.inputs if not i.links][0]; AIR=airv.default_value
    l3=bpy.data.lights.new('morn','SUN'); l3.color=(1.,.72,.42); om=bpy.data.objects.new('morn',l3); s.collection.objects.link(om); VAR=json.loads(os.environ.get('VAR','[{"morn":8,"az":18,"blade":0.35}]')); rest=bpy.data.collections.new('townonly'); [rest.objects.link(o) for o in bpy.data.objects if o.type=='MESH' and o not in GATE]; om.light_linking.receiver_collection=rest; l5=slant.copy(); o5=bpy.data.objects.new('slant2',l5); s.collection.objects.link(o5); o5.matrix_world=so.matrix_world.copy(); o5.light_linking.receiver_collection=rest; l4=soft_blade(s,l); bpy.data.objects['blade2'].light_linking.receiver_collection=rest
    if os.environ.get('MASK'):
        [setattr(o,'hide_render',True) for o in bpy.data.objects if o.type=='MESH' and o not in GATE]; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; c.use_denoising=False; c.max_bounces=0; c.use_adaptive_sampling=False
    if os.environ.get('SKYMASK'):          # only how much sky shines through (1 - alpha), with the same rays as the picture: for the exchange of the sky (join/newsky.py)
        s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; s.render.image_settings.color_depth='16'; c.use_denoising=False; c.max_bounces=0; c.use_adaptive_sampling=False; [setattr(o,'hide_render',True) for o in bpy.data.objects if o.type=='LIGHT']
        if os.environ['SKYMASK']=='fast':          # outlines only: one plain surface for all, no air, no smoke; materials with holes keep their own
            vol=lambda m: m and m.node_tree and any(n_.type=='OUTPUT_MATERIAL' and n_.inputs['Volume'].links for n_ in m.node_tree.nodes); hole=lambda m: m and m.node_tree and any(n_.type in ('BSDF_TRANSPARENT','HOLDOUT') for n_ in m.node_tree.nodes)
            blk=bpy.data.materials.new('plain'); nt=blk.node_tree; nt.nodes.clear(); e_=nt.nodes.new('ShaderNodeEmission'); e_.inputs[1].default_value=0.; nt.links.new(e_.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); kept=set()
            for o in bpy.data.objects:
                if o.type=='VOLUME': o.hide_render=True
                for sl in getattr(o,'material_slots',[]):
                    if vol(sl.material): o.hide_render=True
                    elif hole(sl.material): kept.add(sl.material.name)
                    elif sl.material: sl.material=blk
            for o in bpy.data.objects:
                if o.name.split('.')[0]=='flames': o.hide_render=True
            print('materials with holes kept:',sorted(kept),flush=True)
    b_=os.environ.get('BORDER')
    if os.environ.get('CRYPTO'): vl=s.view_layers[0]; vl.use_pass_cryptomatte_object=True; vl.pass_cryptomatte_depth=6; open(os.path.join(d,'gate.json'),'w').write(json.dumps([o.name for o in GATE]))
    import opening_fort_flame as FL; fires_=[FL.Flame((lambda q: lambda t: V3(*q))((x, y, 1.52)), i, 3.6) for i, (x, y) in enumerate(G6.FIRE)]; tmp_=tempfile.mkdtemp(); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.split('.')[0]=='flames']
    for f,V_ in [(f,V_) for f in frames for V_ in VAR]:
        t=f/FPS; on=ease(t,1.15,1.35)*(1-ease(t,2.9,3.65)); HZ.default_value=V_.get('haze',1.)*(1-ease(t,2.9,3.75)); airv.default_value=AIR*ease(t,2.9,3.75); aa,ee=R(V_.get('az',12.)),R(V_.get('el',17.)); l3.angle=R(V_.get('soft',1.6)); l3.energy=V_.get('morn',6.)*on; om.matrix_world=Matrix(look((60*math.cos(aa),60*math.sin(aa),60*math.tan(ee)),(0,0,0)).tolist()); SL=V_.get('slant',1.)
        if b_=='auto':
            h_=float(np.interp(f,(28,36,41,47,54,60,63),(.07,.085,.11,.175,.29,.36,.5))); s.render.use_border=h_<.499; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=.5-h_,.5+h_,0,1
        elif b_: s.render.use_border=True; x0,x1,y0,y1=json.loads(b_); s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,y0,y1
        p = os.path.join(d, '%04d%s.png' % (f,V_.get('n','')))
        if os.path.exists(p): continue
        t1 = time.time(); t = f / FPS; l.energy = blade * (1 - ease(t, 1.6, 3.5)) + 1.; l4.energy=l.energy*V_.get('blade',.6); q = bpy.data.objects.get('skyfill')
        if q: q.data.energy = float(os.environ.get('SKY', 4.6)) * ease(t, 2.2, 3.7) * (1 - .72 * ease(t, 4.6, 6.4))
        if SKY2: SKY2.default_value = ease(t, 119 / 24, 6.5)          # the sky of the climb: not at all up to picture 119
        P6.dawn(.35 * ease(t, 5.7, 6.6)); P6.ripple(.5 * t); gold.energy = float(os.environ.get('GOLD', 620.)) * (.14 + 1.75 * math.exp(-((t - .98) / .34) ** 2) + .75 * ease(t, .9, 1.5)) * (1 - .6 * ease(t, 1.8, 3.2)); go_.matrix_world = Matrix(look((-10., 11.5 - 9. * ease(t, 0., 1.5), 9.5), (.3, 0., 4.)).tolist())          # the light creeps over the elephant and flashes once before the leaves part
        slant.energy = float(os.environ.get('SLANT', 9.)) * ease(t, 2.4, 3.6) * (1 + .55 * ease(t, 4.4, 5.8))
        l5.energy=float(os.environ.get('SLANT', 9.))*max(0.,SL*ease(t,1.1,1.6)-ease(t,2.4,3.6)); [e.to(f) for e in each]; near_ = t < 2.2; [(fl.to(t + 3., os.path.join(tmp_, 'f%d_%d.vdb' % (i, f)), .07 * (1 - .5 * ease(t, 1.4, 2.6))) if near_ else (fl.ob and setattr(fl.ob, 'hide_render', True), setattr(fl.l.data, 'energy', 60.))) for i, fl in enumerate(fires_)]; [setattr(q_, 'energy', q_.energy * .5) for q_ in bpy.data.lights if q_.name.startswith('fire') and q_ not in [fl.l.data for fl in fires_]]; [m.to(np.asarray(q.rec[f]).reshape(-1, 3), np.asarray(q.rec[f + 1]).reshape(-1, 3)) for m, q in F]; [rail(o, (turn(sy, angle(t)), turn(sy, angle(t + 1 / FPS)))) for sy, o in leaves]
        a, b = eye(t), eye(t + 1 / FPS); rail(cam, (a, b)); cam.data.lens = lens(t); cam.data.dof.focus_distance = 15. + 25. * ease(t, 1.4, 3.4) + 60. * ease(t, 4., 6.5); s.view_settings.exposure = float(os.environ.get('EXPOSURE', .05)) - float(os.environ.get('DAWN', .75)) * (1 - ease(t, 1.2, 2.9)); s.view_settings.white_balance_temperature = float(os.environ.get('WARM', 8000)) - 2100 * (1 - ease(t, 1.2, 2.9)); s.view_settings.exposure += .50 * ease(t, 1.9, 4.2) * (1 - ease(t, 4.2, 6.2)) + .05 * ease(t, 4.4, 6.0) + .05 * ease(t, 6.3, 7.0); s.view_settings.white_balance_temperature += -500 * ease(t, 4.4, 6.) + 600 * ease(t, 6.3, 7.0); s.frame_set(1); c.seed = 7; t2 = time.time(); CR(p) if os.environ.get('CRYPTO') else (setattr(s.render,'filepath',p + '.part.png'), shoot(p))
        print('picture', f, 'set', round(t2 - t1, 1), 'all', round(time.time() - t1, 1), 's', flush=True)


if __name__ == '__main__' and ARG and ARG[0] == 'draw':
    L = []
    for q in ARG[2].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
    draw(L)
