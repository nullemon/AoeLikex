"""Opening 6, "The city gate": two timber leaves with iron spikes open, and behind them lies a great city of about 300 BCE.

Sources: Megasthenes (in Arrian and Strabo) on Pataliputra: a wall of timber with loopholes, 570 towers, 64 gates; the beams dug up at
Bulandi Bagh; the city gates, galleries, railings, vaulted roofs with horseshoe gables and pots on the ridge as the reliefs of Bharhut
and Sanchi show towns (only their houses and gates, nothing sacred). Ours: this gate, this street, the colours, the hall at the end.

    python opening_pataliputra.py draw <out> 0-155        W, SAMPLES, NAME, GPU, LEAN (words: people, bulls, far, air, flags)
"""
import os, sys, math, time
ARG = sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if __name__ == '__main__':
    if len(ARG) < 3: sys.exit(__doc__)
    sys.argv = ['opening_film', 'draw', ARG[1], 'gate6', '0']
import numpy as np
import opening_film as OF, opening_land as LA, opening_army as OA, opening_cloth as OC
from opening_film import *
from opening_people import Man, lin3
V3 = lambda x, y, z: np.array((x, y, z), float); R = math.radians
FPS, N = 24, 156
SUN6 = (20., 16.)
WIDE, TALL, DEEP = 3.3, 8.2, 5.4          # half the way through the gate, its height, the depth of the gate house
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
def leaf(sy=1):
    """One leaf, 0..WIDE along x from its hinge, looking to -y: planks, iron straps, rows of spikes."""
    w = Works(3); g = w.g; x = 0.
    while x < WIDE - .04: d = min(g.uniform(.26, .40), WIDE - .02 - x); w.beam((x + d / 2, 0, .06), (x + d / 2, 0, TALL - .12 + g.uniform(-.02, .02)), d - .012, .15 + g.uniform(-.02, .02), TIMBER[g.randint(5)], 0, up=(0, 1, 0)); x += d
    for z in (.7, 2.3, 3.9, 5.5, 7.2):
        w.beam((0, -.10, z), (WIDE - .03, -.10, z), .05, .30, '#333333', 5); w.beam((.0, .14, z), (WIDE - .1, .14, z), .16, .30, TIMBER[0], 0)
        for q in np.linspace(.2, WIDE - .2, 8): w.post((q, -.12, z + .1), (q, -.155, z + .1), .035, .02, '#333333', 5, 7); w.post((q, -.12, z - .1), (q, -.155, z - .1), .035, .02, '#333333', 5, 7)
    for i, z in enumerate((1.5, 3.1, 4.7, 6.35)):
        for q in np.linspace(.32, WIDE - .32, 5): e = g.uniform(-.02, .02, 2); w.post((q, -.07, z), (q + e[0], -.50, z + e[1]), 1, 1, '#333333', 5, 10, [(0, .15), (.05, .145), (.07, .085), (.45, .055), (1., .003)])
    p = V3(WIDE - .34, -.14, 2.95); a = np.linspace(0, 2 * math.pi, 15); w2 = [p + [.0 + .15 * math.sin(q), -.05, -.17 + .17 * math.cos(q)] for q in a]; [w.post(u, v, .022, .022, '#333333', 5, 7) for u, v in zip(w2, w2[1:])]
    if sy < 0: w.V = [v * [-1, 1, 1] for v in w.V]; w.F = [f[:, ::-1] for f in w.F]      # the other leaf is its mirror picture
    return w


def gatehouse(mats):
    w = Works(5); g = w.g; W_, D = WIDE, DEEP
    for sy in (1, -1):          # great posts, walls of the passage, a tower on each side
        for x in (.0, D * .5, D): w.beam((x, sy * (W_ + .36), 0), (x, sy * (W_ + .36), TALL + .9), .66, .66, TIMBER[g.randint(3)], 0, up=(0, 1, 0))
        for k in range(22): z = .2 + k * .40; w.beam((-.0, sy * (W_ + .62), z), (D, sy * (W_ + .62), z), .20, .385, TIMBER[g.randint(5)])
        y = W_ + .75
        for k in range(46): r = g.uniform(.165, .215); y += r; h = TALL - 1.5 + g.uniform(-.14, .14) if y > W_ + 5.6 else TALL + 1.2; w.post((-.25 + g.uniform(-.05, .05), sy * y, -.3), (-.25 + g.uniform(-.05, .05), sy * y, h), r, r * .9, TIMBER[g.randint(5)], 0, 10, [(0, 1.02 * r), (.96, .92 * r), (1., .30 * r), (1.002, .001)]); y += r
        for z in (2.2, 5.2): w.beam((-.56, sy * (W_ + .5), z), (-.56, sy * (W_ + 18), z), .22, .34, TIMBER[2])
        for q in (1.7, 3.2, 4.7): w.block(-.50, -.44, sy * (W_ + q) - .10, sy * (W_ + q) + .10, 3.4, 4.3, '#120c08', 4)          # loopholes for the archers
        c = sy * (W_ + 2.9)
        for z0 in (TALL + 1.2, TALL + 4.4):
            w.block(-.9, D + .4, c - 2.6, c + 2.6, z0, z0 + .22, TIMBER[1], 0); [w.beam((x, c + e * 2.4, z0), (x, c + e * 2.4, z0 + 3.0), .24, .24, TIMBER[0], 0, up=(0, 1, 0)) for x in (-.7, 1.3, 3.3, D + .2) for e in (1, 0, -1)]; w.rail((-.8, c - 2.5, z0 + .2), (-.8, c + 2.5, z0 + .2)); w.rail((-.8, c - sy * 2.5, z0 + .2), (D + .3, c - sy * 2.5, z0 + .2)); w.rail((D + .3, c - 2.5, z0 + .2), (D + .3, c + 2.5, z0 + .2)); w.block(.6, D - .8, c - 1.7, c + 1.7, z0 + .2, z0 + 3.1, WALLS[1])
        w.vault((-.9, c, TALL + 7.6), (D + .4, c, TALL + 7.6), 2.6, 2.5, ROOFS[0])
    for x in (-.05, .75, D): w.beam((x, -W_ - .8, TALL + .32), (x, W_ + .8, TALL + .32), .62, .72, TIMBER[0])
    for y in np.linspace(-W_, W_, 13): w.beam((-1.0, y, TALL + .80), (D + .8, y, TALL + .80), .24, .28, TIMBER[g.randint(5)])
    for x in np.arange(-.9, D + .8, .34): w.beam((x, -W_ - .7, TALL + 1.0), (x, W_ + .7, TALL + 1.0), .32, .10, TIMBER[g.randint(5)])
    for x in (-.85, D + .65): w.rail((x, -W_ - .3, TALL + 1.05), (x, W_ + .3, TALL + 1.05)); [w.beam((x, y, TALL + 1.05), (x, y, TALL + 3.6), .2, .2, TIMBER[0], 0, up=(0, 1, 0)) for y in np.linspace(-W_, W_, 6)]
    w.vault((D / 2, -W_ - .2, TALL + 3.7), (D / 2, W_ + .2, TALL + 3.7), 3.1, 2.4, ROOFS[1]); w.mesh('gatehouse', mats); out = []
    for sy in (1, -1): o = leaf(sy).mesh('leaf', mats); out.append((sy, o))
    return out


def turn(sy, a):
    """Where a leaf stands, opened by a degrees into the town. Its spikes look out of the town, to -x."""
    q = R(a); d = V3(math.sin(q), -sy * math.cos(q), 0); n = V3(-math.cos(q), -sy * math.sin(q), 0); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d * sy, -n, (0, 0, 1), (.42, sy * WIDE, 0); return M
def angle(t):          # ajar from the first picture on, already moving; the weight is felt at the start and at the stop
    q = np.clip((t + .62) / 3.0, 0, 1); q = q * q * (3 - 2 * q); return 3.2 + 84.5 * q + .5 * math.exp(-max(t - 2.6, 0) * 4) * math.sin(14 * max(t - 2.6, 0))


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


def palace(seed=77):
    """The king's halls at the end of the street: pillared storeys, each smaller than the one below, vaulted halls and corner towers."""
    b = Works(seed); z = 0.; b.block(-75, 75, -6, 70, -10, 3.0, '#a8794f'); z = 3.
    for f, (hw, h) in enumerate(((62, 8.), (46, 7.), (31, 6.5), (17, 6.))):
        y = 4. * f; b.block(-hw + 3, hw - 3, y + 3.5, y + 34 - 3 * f, z, z + h, WALLS[2]); [b.post((x, y, z), (x, y, z + h), .5, .45, '#b98a45', 0, 10, [(0, .75), (.05, .75), (.07, .5), (.78, .42), (.80, .8), (.88, .55), (.90, .85), (1., .85)]) for x in np.linspace(-hw, hw, int(hw / 2.1))]
        b.block(-hw - 1, hw + 1, y - 1, y + 36 - 3 * f, z + h, z + h + .8, TIMBER[1], 0); b.rail((-hw - .5, y - .7, z + h + .8), (hw + .5, y - .7, z + h + .8), 1.5, TIMBER[1], 1.4)
        top = z + h + .8; mid = y + 17 - f; b.block(-hw + 6, hw - 6, mid - 5, mid + 5, top, top + 2.6, WALLS[2]); b.vault((-hw + 5, mid, top + 2.4), (hw - 5, mid, top + 2.4), 6.2, 5.2, ROOFS[3 if f % 2 else 4], thick=.4, pots=9 - f)
        for x in ((-hw * .62, hw * .62) if f < 3 else ()): b.block(x - 3, x + 3, y, mid, top, top + 1.8, WALLS[2]); b.vault((x, y - .4, top + 1.7), (x, mid, top + 1.7), 3.3, 2.9, ROOFS[4], thick=.3)
        z += h + .8
    b.block(-10, 10, 6, 24, z, z + 3.5, WALLS[2]); b.vault((-16, 15, z + 3.4), (16, 15, z + 3.4), 9., 7., ROOFS[4], over=1.4, thick=.6, pots=9)
    for x, k in ((-39, 1), (39, 1), (-24, 2), (24, 2)): q = 3. + (8.8 if k == 1 else 16.6); b.block(x - 4, x + 4, 4 * k - 2, 4 * k + 10, q, q + 6.5, WALLS[2]); b.vault((x, 4 * k - 3, q + 6.4), (x, 4 * k + 11, q + 6.4), 5., 5.4, ROOFS[3], over=.7, thick=.4)
    for sx in (1, -1):
        q = 3.
        for f in range(5): b.block(sx * 70 - 4.5 + .4 * f, sx * 70 + 4.5 - .4 * f, -4 + .4 * f, 5 - .4 * f, q, q + 5., WALLS[1]); b.block(sx * 70 - 5.6 + .4 * f, sx * 70 + 5.6 - .4 * f, -5.1 + .4 * f, 6.1 - .4 * f, q + 5, q + 5.4, TIMBER[0], 0); b.rail((sx * 70 - 5.2 + .4 * f, -4.8 + .4 * f, q + 5.4), (sx * 70 + 5.2 - .4 * f, -4.8 + .4 * f, q + 5.4), 1.1); q += 5.4
        b.vault((sx * 70 - 4.5, .5, q), (sx * 70 + 4.5, .5, q), 4., 3.4, ROOFS[0], over=.9)
    return b


def rise(x): q = np.clip((np.asarray(x, float) - 60) / 420, 0, 1); return 15. * q * q * (3 - 2 * q)
STREET = 6.2          # half the breadth between the plinths
def again(o, M):
    """The same mesh once more in another place."""
    import bpy
    from mathutils import Matrix
    q = o.copy(); q.data = o.data; bpy.context.scene.collection.objects.link(q); q.matrix_world = Matrix(np.asarray(M).tolist()); return q
def at(x, y, z=0., a=0., k=1.): c, s_ = math.cos(a) * k, math.sin(a) * k; return np.array([(c, -s_, 0, x), (s_, c, 0, y), (0, 0, k, z), (0, 0, 0, 1.)])


def town(mats):
    import bpy
    g = np.random.RandomState(4); kinds = []
    for i, (w, d, f, sd, rich) in enumerate(((7, 8, 2, 0, 0), (6, 8, 2, 0, 0), (8.5, 7, 2, 1, 0), (7, 8, 1, 0, 0), (8, 9, 3, 0, 0), (9, 9, 2, 0, 1), (6.4, 7, 1, 1, 0), (7.6, 8, 2, 1, 0), (10, 9, 3, 1, 0), (6, 7, 2, 0, 0), (9, 9, 2, 0, 1), (7.4, 8, 3, 0, 0))): o = house(100 + i, w, d, f, sd, rich).mesh('house%d' % i, mats); o.hide_render = True; kinds.append((o, w, d))
    def stand(i, x, y, a): o = again(kinds[i][0], at(x, y, float(rise(x)), a)); o.hide_render = False
    for sy in (1, -1):          # both sides of the great street
        x = 12.5 if sy > 0 else 11.
        for n in range(48):
            i = ((4, 5, 1, 8, 0, 11, 2) if sy > 0 else (5, 0, 8, 1, 4, 7, 10))[n % 7] if n < 14 else g.randint(12); w = kinds[i][1]
            stand(i, x if sy > 0 else x + w, sy * (STREET + 1.7 + g.uniform(0, .5)), 0. if sy > 0 else math.pi); x += w + (g.uniform(.5, 1.1) if n % 5 != 4 else 4.5)
            if x > 318: break
    n = 0
    if 'far' not in LEAN:
        for r in range(1, 34):          # lane behind lane, thousands of roofs
            for sy in (1, -1):
                x = 9. + g.uniform(0, 6); y = sy * (STREET + 1.7 + r * 13.5 + 3 * math.sin(r * 1.7))
                while x < 760:
                    i = g.randint(12); w = kinds[i][1]; yy = y + 5 * math.sin(x / 57 + r) + g.uniform(-1.4, 1.4); wide_ = x * .78 + 26
                    if abs(yy) < wide_ and not (abs(yy) < 88 and 305 < x < 440) and g.rand() > .07: stand(i, x, yy, g.choice((0, math.pi)) + g.uniform(-.10, .10)); n += 1
                    x += w + g.uniform(.6, 3.4) + (5 if g.rand() < .12 else 0)
        o = palace().mesh('palace', mats); o.matrix_world = __import__('mathutils').Matrix(at(335, 0, float(rise(335)) + 3., -math.pi / 2).tolist())
        G = LA.Grove(9)
        for k in range(130): x = g.uniform(40, 620); y = g.uniform(-1, 1) * (x * .7 + 20); (abs(y) > 15 and not (abs(y) < 90 and 300 < x < 440)) and G.put(('neem', 'date', 'neem')[k % 3], x, y, g.uniform(.9, 1.6), g.uniform(0, 6.3), k % 3, float(rise(x)))
    print(n, 'houses in the lanes', flush=True)


def earth():
    n = Mat('street'); p = n.node('NewGeometry', out=0); a, b, c = n.noise(p, .5, 5, .6), n.noise(p, 7., 5, .65), n.noise(n.v('MULTIPLY', p, (.35, 1.6, 1.)), 1., 5); n.set(Base_Color=n.mix(n.map(c, .46, .75), n.mix(n.map(a, .3, .7), '#8f6d48', '#b18d62'), '#7a5a3a'), Roughness=.95, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', b, .5), n.f('MULTIPLY', c, 1.2)), .07))
    xs = np.r_[np.arange(-40, 60, 1.), np.linspace(60, 1400, 90)]; ys = np.r_[-1200, -400, -100, np.arange(-20, 21, 1.), 100, 400, 1200]; X, Y = np.meshgrid(xs, ys, indexing='ij'); return flat_mesh('street', np.stack([X, Y, rise(X) + .02 * np.sin(1.3 * X + Y) * (abs(Y) < 20)], -1).reshape(-1, 3), OC.grid_faces(len(xs), len(ys)), n.m)


def market(mats):
    """Awnings on poles, heaps of grain and fruit, pots, bales of cloth along the houses."""
    b = Works(31); g = b.g
    for k in range(26):
        sy = 1 if k % 2 else -1; x = 10.5 + (k // 2) * 5.6 + g.uniform(-.6, .6) + (2.4 if sy > 0 else 0); y0 = sy * (STREET - .1); y1 = sy * (STREET - 2.5); w = g.uniform(2.6, 3.8); h = g.uniform(2.3, 2.8); col = ('#a8432a', '#c98a35', '#d8c7a0', '#5a6d4a', '#8a3a4a', '#d0a860')[g.randint(6)]
        for u in (0, w): b.post((x + u, y1, 0), (x + u, y1 + g.uniform(-.05, .05), h - .25), .05, .04, TIMBER[1], 0, 7); b.post((x + u, y0, 0), (x + u, y0, h + .35), .05, .04, TIMBER[1], 0, 7)
        m = 13; U, S = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, m), indexing='ij'); P = np.stack([x - .2 + U * (w + .4), y0 + (y1 - y0) * S * 1.12, h + .35 - .6 * S - .16 * np.sin(math.pi * U) * np.sin(math.pi * np.clip(S, 0, .9)) + .03 * np.sin(17 * U + 3 * S)], -1); b.add(P, OC.grid_faces(m, m), col, 6)
        for q in range(g.randint(4, 8)):
            px, py = x + g.uniform(.1, w - .1), sy * (STREET - g.uniform(.5, 2.2)); kind = g.randint(4)
            if kind == 0: b.pot(px, py, 0, g.uniform(.16, .30))
            elif kind == 1: r = g.uniform(.26, .42); b.post((px, py, 0), (px, py, 1), 1, 1, '#a5824e', 0, 12, [(0, r * .7), (.26, r), (.28, r * .96)]); b.post((px, py, .2), (px, py, 1.2), 1, 1, ('#c98a2a', '#a33a22', '#c9b27a', '#6f7d3a', '#8a5a2a')[g.randint(5)], 1, 12, [(0, r * .95), (.12, r * .8), (.22, r * .45), (.27, .01)])
            elif kind == 2: b.block(px - .35, px + .35, py - .25, py + .25, 0, g.uniform(.3, .7), ('#8a3a2a', '#c7b48a', '#b98f4a')[g.randint(3)], 1)
            else: b.block(px - .5, px + .5, py - .35, py + .35, 0, .42, TIMBER[g.randint(5)], 0)
    return b.mesh('market', mats)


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
        keep = [i for i, e in enumerate(s.m.parts) if e[0] != 'legs']; s.m.parts = [s.m.parts[i] for i in keep]; s.m.skins = [s.m.skins[i] for i in keep]; s.v = v; s.T_ = np.random.RandomState(seed).uniform(1.0, 1.15); s.th = OA.Things(); s.load = seed % 4 == 1; s.load and s.th.add('jar', *(lambda P: (P[0] + [0, 0, .02], P[1]))(OA.turned([(0, .08), (.05, .15), (.16, .19), (.27, .14), (.31, .07), (.36, .10), (.37, .02)], 16)), 'wood', '#8f5133', 'top')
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


def flags(mats):
    """Long banners on poles before the houses: four cloths, worked out once, hung many times."""
    F = LA.army_flags(0.)[:4]; out = []; g = np.random.RandomState(2)
    for i, f in enumerate(F): kept = os.path.join(CAST, 'townflag%d_%d.npy' % (i, N)); (os.path.exists(kept) or (f.run(N + 2, warm=2., sub=16), np.save(kept, np.asarray(f.rec, np.float32)))); f.rec = np.load(kept); o = flat_mesh('banner%d' % i, np.asarray(f.rec[0]).reshape(-1, 3), OC.grid_faces(33, 21), LA.flag_plain('town%d' % i, ('#a8321f', '#d09a35', '#c8602a', '#7a2438')[i]), dict(at=np.stack([*np.meshgrid(np.linspace(0, 1, 33), np.linspace(0, 1, 21), indexing='ij'), np.zeros((33, 21))], -1).reshape(-1, 3))); out.append((Mover(o), f))
    b = Works(8); k = 0
    for x in np.arange(13, 315, 7.5):
        for sy in (1, -1): h = 8.6 + g.uniform(-.8, 1.5); y = sy * (STREET - .15); z = float(rise(x)); m, f = out[k % 4]; top = float(np.asarray(f.rec[0]).reshape(-1, 3)[:, 2].max()); again(m.o, at(x, y, z + h - top, g.uniform(-.3, .3))); b.post((x, y, z), (x, y, z + h + .3), .07, .045, TIMBER[0], 0, 7); b.pot(x, y, z + h + .28, .07, '#b08a3c'); k += 1
    for m, _ in out: m.o.location = (0, 0, -60)
    b.mesh('poles', mats); return out


# ------------------------------------------------------------------ the picture
def eye(t):
    q = ease(t, -.9, 7.4); x = -11.4 + 44. * q ** 1.25; z = 1.75 + 21.5 * ease(t, 2.5, 8.2) ** .85; a = V3(x, -.55 * (1 - q), z); b = V3(x + 40, .5 * (1 - q), z + 6.2 * (1 - ease(t, .5, 4.6)) - 7.5 * ease(t, 3.4, 6.8)); return look(a + by_hand(t, 71, .02), b + by_hand(t, 72, .10))


def air():
    """Dust in the light under the gate, and thin smoke over the roofs."""
    L = []
    def box(name, a, b, dens, tint, g=.55, noise=0.):
        n = Mat(name); p = n.node('NewGeometry', out=0); d = n.map(n.noise(p, noise, 4, .6), .34, .72, .15, 1.) if noise else 1.; n.L.new(n.node('VolumeScatter', lin(tint).tolist(), n.f('MULTIPLY', d, dens), g), n.o.inputs['Volume']); [n.L.remove(q) for q in list(n.o.inputs[0].links)]
        o = flat_mesh(name, [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), n.m, smooth=False); o.visible_shadow = False
    g = np.random.RandomState(15)
    for k, (x, y) in enumerate(((95, 34), (120, -40), (165, 62), (185, -28), (240, 95), (250, -88), (330, 45), (340, -140), (70, -52))):      # smoke of the kitchens: thin over the roof, wider and paler above, bent by the wind
        n = Mat('smoke%d' % k); z0 = float(rise(x)) + 7.; H = g.uniform(24, 38); q = n.node('SeparateXYZ', n.node('NewGeometry', out=0)).node.outputs; u = n.map(q[2], z0, z0 + H); p = n.node('NewGeometry', out=0); w = n.noise(n.v('ADD', p, (k * 9., 0, 0)), .22, 4, .6); w2 = n.noise(n.v('ADD', p, (0, k * 7., 5.)), .16, 3, .6); uu = n.f('MULTIPLY', u, u)
        dx = n.f('SUBTRACT', n.f('SUBTRACT', q[0], x), n.f('ADD', n.f('MULTIPLY', uu, -4.), n.f('MULTIPLY', n.f('SUBTRACT', w, .5), n.f('MULTIPLY', u, 11.)))); dy = n.f('SUBTRACT', n.f('SUBTRACT', q[1], y), n.f('ADD', n.f('MULTIPLY', uu, 9.), n.f('MULTIPLY', n.f('SUBTRACT', w2, .5), n.f('MULTIPLY', u, 11.)))); rr = n.f('SQRT', n.f('ADD', n.f('MULTIPLY', dx, dx), n.f('MULTIPLY', dy, dy))); wide = n.f('ADD', .7, n.f('MULTIPLY', u, 4.2)); d = n.f('MULTIPLY', n.map(n.f('DIVIDE', rr, wide), .15, 1., 1., 0., 'SMOOTHSTEP'), n.f('MULTIPLY', n.f('DIVIDE', .34, wide), n.f('MULTIPLY', n.f('SUBTRACT', 1., u), n.map(n.noise(p, .8, 4, .65), .3, .65, .2, 1.3)))); n.L.new(n.node('VolumeScatter', (.80, .74, .68), d, .3), n.o.inputs['Volume']); [n.L.remove(e) for e in list(n.o.inputs[0].links)]
        a, b = (x - 13, y - 9, z0), (x + 11, y + 19, z0 + H); o = flat_mesh('smoke', [(i, j, l) for i in (a[0], b[0]) for j in (a[1], b[1]) for l in (a[2], b[2])], ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), n.m, smooth=False); o.visible_shadow = False
    box('gateair', (-14, -9, -.2), (12, 9, 13), float(os.environ.get('AIR', .012)), '#fff0d8', .6, .35)


def draw(frames):
    import bpy, tempfile
    from mathutils import Matrix
    t0 = time.time(); s, cam = scene(sun=SUN6, exposure=float(os.environ.get('EXPOSURE', -.55)), clouds=.7, cloudseed=5., power=float(os.environ.get('POWER', 46.))); c = s.cycles; c.max_bounces, c.diffuse_bounces, c.transparent_max_bounces = 5, 3, 10
    if hasattr(c, 'volume_biased'): c.volume_biased = True
    s.view_settings.look = 'AgX - High Contrast'; s.view_settings.white_balance_temperature = float(os.environ.get('WARM', 8000)); cam.data.lens = 24; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.; s.render.motion_blur_shutter = float(os.environ.get('SHUT', .4))
    import opening_mist as MI
    MI.card(s)
    l = bpy.data.lights.new('blade', 'SPOT'); blade = float(os.environ.get('BLADE', 260000)); l.color = (1., .74, .42); l.spot_size = R(62); l.spot_blend = .5; l.shadow_soft_size = .25; o = bpy.data.objects.new('blade', l); s.collection.objects.link(o); o.matrix_world = Matrix(look((26., 1.6, 11.5), (-4., -.2, 1.)).tolist()); o.visible_camera = False          # the morning sun once more, only for the gate: it cuts through the gap and the cracks into the dust
    mats = materials(); M = LA.stuffs(); leaves = gatehouse(mats); earth(); town(mats); market(mats); print('town', round(time.time() - t0, 1), flush=True); each = []
    if 'people' not in LEAN: each += people(M); print('people', round(time.time() - t0, 1), flush=True)
    if 'bulls' not in LEAN: each += bulls(M); print('elephants', round(time.time() - t0, 1), flush=True)
    F = flags(mats) if 'flags' not in LEAN else []; print('flags', round(time.time() - t0, 1), flush=True)
    LA.haze(SUN6, far=2600., low=700., deep=14., strength=.30, clear=30.); 'air' in LEAN or air(); d = os.path.join(os.path.abspath(ARG[1]), os.environ.get('NAME', 'gate6')); os.makedirs(d, exist_ok=True)
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t1 = time.time(); t = f / FPS; l.energy = blade * (1 - ease(t, .5, 2.7)) + 1.; [e.to(f) for e in each]; [m.to(np.asarray(q.rec[f]).reshape(-1, 3), np.asarray(q.rec[f + 1]).reshape(-1, 3)) for m, q in F]; [rail(o, (turn(sy, angle(t)), turn(sy, angle(t + 1 / FPS)))) for sy, o in leaves]
        a, b = eye(t), eye(t + 1 / FPS); rail(cam, (a, b)); cam.data.dof.focus_distance = max(11.4 + 14 * ease(t, .6, 2.6), 3.); s.view_settings.exposure = float(os.environ.get('EXPOSURE', -.55)) + .15 * (1 - ease(t, .5, 3.4)) + .55 * ease(t, 1.6, 2.9) * (1 - ease(t, 3.4, 5.)) - .15 * ease(t, 3.8, 6.); s.frame_set(1); c.seed = f; t2 = time.time(); s.render.filepath = p + '.part.png'; shoot(p); print('picture', f, 'set', round(t2 - t1, 1), 'all', round(time.time() - t1, 1), 's', flush=True)


if __name__ == '__main__' and ARG and ARG[0] == 'draw':
    L = []
    for q in ARG[2].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
    draw(L)
