"""The houses of the city behind the gate (opening 6), Pataliputra about 300 BCE.

    house(kind, seed, far=False)    a Works like house() of opening_pataliputra.py: front along x at y = 0, looking to -y;
                                    .w and .d are its breadth and depth; .mesh(name, mats) takes the list of materials().
    fill(mats, free, end)           the whole town in one call, in place of the loops in town()
    KINDS                           name -> (breadth, depth), 17 kinds;  LANES: those that stand well in the lanes
    python houses6.py sheet|street|close|count <out> [names]      pictures to look at (W, SAMPLES, GPU, THREADS)

WHAT IS KNOWN. No house of the city survives. The best pictures of towns of this land are the reliefs of Bharhut and Sanchi, 150 to 300
years younger: storeyed timber houses with pillared galleries, railings, barrel roofs with horseshoe gables and pots on the ridge, flat
terraces, small windows with a lattice or a flap. Looked at: the siege of Kushinagara on the southern gateway of Sanchi, stupa 1, and
Percy Brown's drawing after it (both on Wikimedia Commons); described in CITY.md: the doorway of the Lomas Rishi cave (ribs, purlin
ends and lattice of a timber hall cut into rock). The old railing: thick uprights, three crossbars of lens shape let into them, a
rounded coping. Rings of burnt clay for wells, big flat bricks and pottery red and shining black are known from digs of the age.
WHAT IS OURS. Every plan, height and colour, the painted bands and lotus rounds, which roof has thatch, planks or tiles, the flaps and
doors, the granary, the stable, the watchman's house. Nothing is copied from one picture. Nothing sacred, no letters, no people.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
if __name__ == '__main__':
    ARG = sys.argv[1:]
    if len(ARG) < 2: sys.exit(__doc__)
    sys.argv = ['opening_film', 'draw', ARG[1], 'houses', '0']
import opening_pataliputra as OP
from opening_pataliputra import Works, Mat, flat_mesh, lin3, V3, R

TIM = ('#4c3423', '#59402c', '#3f2d20', '#604632', '#51412f', '#6a5641')
LIME = ('#cfc6b2', '#c4b79c', '#b8925f', '#a98257', '#985f45', '#87503d', '#a88f6e', '#c2ab84')
STRAW = ('#ab8d5a', '#987b50', '#8b7755', '#b3945c', '#80704f')
TILE = ('#7a4532', '#6b3d2c', '#845038')
RED, OCHRE, WHITE, BLACK = '#7c3526', '#a97b3c', '#ddd3bd', '#2c211b'
BAMBOO = '#a58a55'
T_, WALL_, DARK_, THATCH, LIMEW, BRICK, CANE, PAINT, TILES, CLOTH, CLAY_ = 0, 1, 4, 7, 8, 9, 10, 11, 12, 6, 3

KINDS = dict(merchant=(10.5, 11.), gable2=(7., 9.), side2=(9.5, 8.), clay1=(7.5, 6.5), clay2=(5.6, 7.), workshop=(8.5, 7.), granary=(5.2, 6.), stable=(11., 6.),
             guest=(12., 9.), corner=(8.5, 8.5), gardenwall=(7., 1.2), wellcourt=(8.5, 8.), watch=(4.2, 4.4), back1=(8., 7.), back2=(6.4, 6.), terrace=(7.4, 8.), planks3=(6.8, 8.5))
LANES = ('gable2', 'side2', 'clay1', 'clay2', 'back1', 'back2', 'terrace', 'planks3', 'granary', 'corner', 'clay1', 'clay2', 'workshop', 'wellcourt')


# ------------------------------------------------------------------ stuffs
_own = {}
def own_materials():
    """Seven stuffs more, after the seven of materials(). Heights come from the object itself, so a house may stand on a hill."""
    import bpy
    if _own and _own['scene'] == bpy.context.scene.as_pointer():
        try: [m.name for m in _own['m']]; return _own['m']
        except ReferenceError: pass
    L = []
    def height(n): return n.node('SeparateXYZ', n.node('TexCoord', out=3)).node.outputs[2]
    # thatch: straws run down the slope (g.x along the roof, g.y down it)
    n = Mat('thatch7'); c, g = n.col('c'), n.attr('g'); fine = n.noise(n.v('MULTIPLY', g, (85., 5., 1.)), 1., 4, .7); mid = n.noise(n.v('MULTIPLY', g, (16., 1.6, 1.)), 1., 4, .6); big = n.noise(g, .55, 4, .6)
    base = n.v('SCALE', c, n.f('MULTIPLY', n.map(fine, .3, .7, .45, 1.4), n.map(mid, .3, .7, .72, 1.2))); base = n.mix(n.map(big, .42, .70, .05, .60), base, n.v('SCALE', lin3('#837863').tolist(), n.map(fine, .3, .7, .55, 1.35))); base = n.mix(n.map(n.noise(g, 1.3, 5, .7), .60, .74, 0., .4), base, '#4f4a30')
    L.append(n.set(Base_Color=base, Roughness=.93, Specular_IOR_Level=.2, Normal=n.bump(n.f('ADD', fine, n.f('MULTIPLY', mid, .8)), .03)))
    # clay and lime laid on by hand: arcs of the palm, stains that ran down, splashed earth at the foot
    n = Mat('lime7'); c, g = n.col('c'), n.attr('g'); z = height(n); hand = n.noise(n.v('ADD', n.v('MULTIPLY', g, (2.6, 2.6, 5.5)), n.v('SCALE', n.noise(g, 1.6, 2, out=1), 2.2)), 1., 3, .5); a = n.noise(g, .7, 5, .62); grain = n.noise(g, 30., 4, .7); run = n.noise(n.v('MULTIPLY', g, (5., 5., .35)), 1., 4, .6)
    base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .74, 1.12), n.map(hand, .3, .7, .88, 1.08))); base = n.mix(n.map(run, .54, .74, 0., .42), base, '#6d563d'); base = n.mix(n.map(n.noise(g, 1.9, 6, .72), .60, .66, 0., .7), base, '#8d6a48'); base = n.mix(n.f('MULTIPLY', n.map(z, .3, 1.7, .85, 0.), n.map(grain, .25, .6)), base, '#74553a')
    L.append(n.set(Base_Color=base, Roughness=.95, Specular_IOR_Level=.15, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', hand, 1.), n.f('MULTIPLY', grain, .22)), .035)))
    # old timber: grain, checks, grey where rain and sun reach it, dark where hands and smoke do
    n = Mat('timber7'); c, g = n.col('c'), n.attr('g'); up = n.node('SeparateXYZ', n.node('NewGeometry', out=1)).node.outputs[2]; w = n.v('ADD', g, n.v('SCALE', n.noise(g, .9, 2, out=1), .10)); a = n.noise(n.v('MULTIPLY', w, (13., 13., .8)), 1., 5, .62); f = n.noise(n.v('MULTIPLY', w, (75., 75., 1.8)), 1., 4, .6); chk = n.map(n.noise(n.v('MULTIPLY', w, (34., 34., .55)), 1., 2, .4), .30, .37, 1., 0.); big = n.noise(g, .8, 4, .6)
    base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .72, .46, 1.16), n.map(f, .3, .7, .78, 1.18))); base = n.mix(n.f('MULTIPLY', n.map(big, .40, .66, .10, .62), n.map(up, -.2, .9, .55, 1.)), base, '#7f776a'); base = n.mix(n.f('MULTIPLY', chk, .75), base, '#1d140d')
    timber = n.set(Base_Color=base, Roughness=n.map(a, .3, .7, .68, .9), Specular_IOR_Level=.3, Normal=n.bump(n.f('SUBTRACT', n.f('ADD', a, n.f('MULTIPLY', f, .5)), n.f('MULTIPLY', chk, 1.2)), .014))
    # big flat bricks
    n = Mat('brick7'); q = n.node('SeparateXYZ', n.node('TexCoord', out=3)).node.outputs; g = n.node('CombineXYZ', n.f('ADD', q[0], q[1]), q[2], 0.); b = n.node('TexBrick', Vector=n.v('ADD', g, n.v('SCALE', n.noise(g, 3., 2, out=1), .02)), Color1='#6d4130', Color2='#87563f', Mortar='#6b5743', Scale=1., Mortar_Size=.009, Mortar_Smooth=.3, Bias=0., Brick_Width=.46, Row_Height=.085).node; a = n.noise(g, 1.1, 5, .65); e = n.noise(g, 25., 4, .7)
    base = n.v('SCALE', b.outputs[0], n.f('MULTIPLY', n.map(a, .3, .7, .6, 1.15), n.map(e, .3, .7, .8, 1.15))); base = n.mix(n.map(q[2], -.1, .5, .6, 0.), base, '#75583c')
    L.append(n.set(Base_Color=base, Roughness=.93, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', b.outputs[1], -1.), n.f('MULTIPLY', e, .4)), .012)))
    n = Mat('cane7'); c, g = n.col('c'), n.attr('g'); a = n.noise(n.v('MULTIPLY', g, (40., 40., 2.)), 1., 3); L.append(n.set(Base_Color=n.v('SCALE', c, n.map(a, .3, .7, .65, 1.2)), Roughness=.65))
    n = Mat('paint7'); c, g = n.col('c'), n.attr('g'); a = n.noise(g, 9., 6, .72); L.append(n.set(Base_Color=n.mix(n.map(a, .53, .66, 0., .75), n.v('SCALE', c, n.map(n.noise(g, 1.5, 3), .3, .7, .8, 1.1)), '#a5845c'), Roughness=.9))
    n = Mat('tile7'); c, g = n.col('c'), n.attr('g'); a = n.noise(g, .6, 5, .65); e = n.noise(g, 26., 4, .7); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .62, 1.15), n.map(e, .3, .7, .8, 1.12))); base = n.mix(n.map(n.noise(g, 2.3, 5, .7), .58, .72, 0., .55), base, '#57503c'); L.append(n.set(Base_Color=base, Roughness=.93, Specular_IOR_Level=.2, Normal=n.bump(e, .006))); L.append(timber)
    _own.update(scene=bpy.context.scene.as_pointer(), m=L); return L


# ------------------------------------------------------------------ the builder
def wob(P, k=0.):
    """A soft unevenness, -1..1, the same for the same place."""
    x, y, z = np.moveaxis(np.asarray(P, float), -1, 0); return (np.sin(1.7 * x + 2.3 * z + k) + np.sin(2.9 * y - 1.3 * z + 1.9 * k) + .7 * np.sin(4.1 * x + 3.7 * y + 5.3 * z + k) + .4 * np.sin(9.1 * x - 7. * z + 8. * y)) / 3.1
def grid(a, b, wrap=False): i, j = np.meshgrid(np.arange(a if wrap else a - 1), np.arange(b - 1), indexing='ij'); q = (i + 1) % a; return np.stack([i * b + j, q * b + j, q * b + j + 1, i * b + j + 1], -1).reshape(-1, 4)
def horseshoe(half, rise, n=41, tip=.17, deg=116.):
    """The old gable line: more than half a circle, drawn in at the foot, a small point at the top."""
    t = np.linspace(-1, 1, n); t = np.sign(t) * np.abs(t) ** 1.12; a = t * R(deg); c = math.cos(R(deg)); z = (np.cos(a) - c) / (1 - c) * rise; return np.stack([np.sin(a) * half, z + tip * rise * np.clip(1 - np.abs(t) / .26, 0, 1) ** 2.2], 1)


class Fine(Works):
    def __init__(s, seed=0, far=False):
        super().__init__(seed); s.far, s.T, s.w, s.d = far, np.eye(4), 0, 0; s.tim = TIM[s.g.randint(6)]; s.wall_ = LIME[s.g.randint(8)]; s.straw = STRAW[s.g.randint(5)]; q = s.q = np.random.RandomState(seed + 9001)
        s.roof = 'plank' if q.rand() < .16 else 'thatch'; s.open_ = ('rail', 'bamboo', 'rings', 'slats')[q.randint(4)]; s.fat = q.uniform(.88, 1.14); s.sag = q.uniform(.02, .10); s.ridge = q.randint(3); s.paint = q.randint(5); s.course = q.uniform(.48, .82); s.pots_ = q.randint(-1, 2); s.beam_ = q.randint(3); s.cane = q.uniform(.7, 1.1); s.old = q.uniform(0, 1)
    def tone(s, light=None): L = LIME if light is None else (LIME[:2] + LIME[6:]) if light else LIME[2:6]; return L[s.q.randint(len(L))]
    def add(s, V, F, col, mat=0, grain=None, vary=.13, place=None):
        """As in Works, but through the place s.T, and col may be a colour for every point."""
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F).reshape(-1, 4); c = np.asarray(lin3(col) if isinstance(col, str) else col, float); c = np.broadcast_to(c, (len(V), 3)) * (1 + s.g.uniform(-vary, vary)); G = np.asarray(place, float).reshape(-1, 3) if place is not None else V if grain is None else V @ grain
        s.V.append(V @ s.T[:3, :3].T + s.T[:3, 3]); s.F.append(F + s.n); s.C.append(c); s.G.append(G + s.g.uniform(0, 40, 3)); s.M.append(np.full(len(F), mat)); s.n += len(V)
    def put(s, x, y, z=0., deg=0.):
        """with b.put(...): everything inside stands there, turned."""
        class Q:
            def __enter__(q): q.old = s.T; M = np.eye(4); a = R(deg); M[:2, :2] = ((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))); M[:3, 3] = x, y, z; s.T = s.T @ M
            def __exit__(q, *e): s.T = q.old
        return Q()
    def mesh(s, name, mats):
        mats = list(mats); own = own_materials(); mats = [own[-1]] + mats[1:7] + own[:-1]; V, F = np.concatenate(s.V), np.concatenate(s.F); o = flat_mesh(name, V, F, mats[0], dict(g=np.concatenate(s.G)), dict(c=np.concatenate(s.C)), smooth=True); [o.data.materials.append(m) for m in mats[1:]]; o.data.polygons.foreach_set('material_index', np.concatenate(s.M).astype(np.int32)); o.data.set_sharp_from_angle(angle=R(38)); o.data.update(); return o
    def faces(s): return sum(len(f) for f in s.F)

    # ---- timber
    def bar(s, a, b, r, col, mat=0, seg=6, flat=1., caps=True): 
        """A round or lens-shaped bar; flat < 1 makes it thinner to the street than it is high."""
        seg += seg % 2; a, b = np.asarray(a, float), np.asarray(b, float); z = b - a; z /= np.linalg.norm(z); x = np.cross((0, 0, 1), z); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else V3(1, 0, 0); y = np.cross(z, x); an = np.arange(seg) * 2 * math.pi / seg + math.pi / seg * (seg == 4); ring = np.outer(np.cos(an) * flat, x) * r + np.outer(np.sin(an), y) * r
        j = np.arange(seg); s.add(np.concatenate([a + ring, b + ring]), np.stack([j, (j + 1) % seg, (j + 1) % seg + seg, j + seg], 1), col, mat, np.stack([x, y, z], 1))
        if r > .03 and caps: k = seg // 2 - 1; s.add(np.concatenate([a + ring, b + ring]), [(e + q, e + q + 1, e + seg - 2 - q, e + seg - 1 - q) for e in (0, seg) for q in range(seg // 2 - 1)], (lin3(col) if isinstance(col, str) else np.asarray(col)) * .8, mat, np.stack([z, y, x], 1))
    def rod(s, P, r, col, mat=0, seg=6, flat=1.): [s.bar(p, q, r, col, mat, seg, flat, False) for p, q in zip(P, P[1:])]
    def bent(s, P, w, h, side, col, mat=0):
        """A squared timber along the bent line P; side: the direction of its breadth w."""
        P = np.asarray(P, float); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; x = np.asarray(side, float); y = np.cross(D, x); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; n = len(P); j = np.arange(n - 1)
        for (a, b), (e, f) in zip(c, c[1:] + c[:1]): A, B = P + x * a * w / 2 + y * b * h / 2, P + x * e * w / 2 + y * f * h / 2; s.add(np.concatenate([A, B]), np.stack([j, j + 1, j + 1 + n, j + n], 1), col, mat, place=np.concatenate([np.stack([0 * L, 0 * L, L], 1), np.stack([0 * L + .1, 0 * L, L], 1)]), vary=.03)
        s.add([P[i] + x * a * w / 2 + y[i] * b * h / 2 for i in (0, -1) for a, b in c], [(0, 1, 2, 3), (4, 5, 6, 7)], col, mat)
    def bell(s, x, y, z, h, r, col, n=48):
        """The bell of the old pillars: an opened lotus hanging down, its long petals standing out as ribs."""
        a = np.linspace(0, 2 * math.pi, n, endpoint=False); L = ((0, .80, 0), (.0, 1.34, .4), (.06, 1.56, .9), (.16, 1.66, 1.), (.32, 1.60, 1.), (.50, 1.40, .9), (.68, 1.14, .6), (.84, .98, .3), (.90, .94, 0), (.91, 1.14, 0), (.97, 1.16, 0), (1., .95, 0)); s.add(np.stack([np.stack([x + np.cos(a) * r * k * (1 - .085 * e * np.abs(np.cos(8 * a)) ** 6), y + np.sin(a) * r * k * (1 - .085 * e * np.abs(np.cos(8 * a)) ** 6), 0 * a + z + h * q], 1) for q, k, e in L], 1), grid(n, len(L), True), lin3(col) * .95, CANE, vary=.04)
    def ball(s, c, r, col, mat=0, n=9, tilt=0.):
        u, v = np.meshgrid(np.linspace(0, 2 * math.pi, n, endpoint=False), np.linspace(.02, math.pi - .02, n - 2), indexing='ij'); P = np.stack([np.cos(u) * np.sin(v) * r[0], np.sin(u) * np.sin(v) * r[1], np.cos(v) * r[2]], -1).reshape(-1, 3); a = R(tilt); P = np.stack([P[:, 0] * math.cos(a) + P[:, 2] * math.sin(a), P[:, 1], -P[:, 0] * math.sin(a) + P[:, 2] * math.cos(a)], 1); s.add(P + c, grid(n, n - 2, True), col, mat, vary=.02)
    def rail(s, a, b, h=.92, col=None, step=.46, rounds=True):
        """The old railing: thick uprights, three lens-shaped crossbars let into them, a rounded coping; lotus rounds on some uprights."""
        a, b = np.asarray(a, float), np.asarray(b, float); col = col or s.tim; L = np.linalg.norm(b - a); d = (b - a) / L; nrm = np.cross(d, (0, 0, 1)); n = max(1, int(round(L / (step if not s.far else 1.3)))); up = V3(0, 0, 1)
        for i in range(n + 1): p = a + (b - a) * i / n; s.beam(p, p + up * h, .15, .13, col, 0, up=d)
        for q in ((.22, .50, .78) if not s.far else (.3, .7)): s.bar(a + up * q * h, b + up * q * h, .088 if not s.far else .12, col, 0, 8 if not s.far else 4, .45)
        s.beam(a - d * .1 + up * (h + .04), b + d * .1 + up * (h + .04), .23, .10, col, 0)
        if s.far: return
        s.bar(a - d * .1 + up * (h + .09), b + d * .1 + up * (h + .09), .112, col, 0, 10)
        if rounds:
            for i in range(0, n + 1, 2): s.lotus(a + (b - a) * i / n + nrm * .072 + up * h * .5, nrm, .085, col, 0, 8)
    def lotus(s, c, nrm, r, col, mat=PAINT, petals=8, heart=None, lift=.02):
        """An open lotus seen from above, a little raised: carved in wood or painted on the wall."""
        if s.far: return
        nrm = np.asarray(nrm, float); x = np.cross((0, 0, 1), nrm); x /= np.linalg.norm(x); y = np.cross(nrm, x); V, F = [], []
        for k in range(petals):
            a = 2 * math.pi * k / petals; e = x * math.cos(a) + y * math.sin(a); f = -x * math.sin(a) + y * math.cos(a); w = r * 2.5 / petals; m = len(V); V += [c + e * r * .28 + nrm * lift * .4, c + e * r * .68 + f * w + nrm * lift * .4, c + e * r + nrm * lift * .3, c + e * r * .68 - f * w + nrm * lift * .4, c + e * r * .62 + nrm * lift]; F += [(m, m + 1, m + 4, m + 4), (m + 1, m + 2, m + 4, m + 4), (m + 2, m + 3, m + 4, m + 4), (m + 3, m, m + 4, m + 4)]
        F = [(a_, b_, c_, a_) if c_ == d_ else (a_, b_, c_, d_) for a_, b_, c_, d_ in F]; V = np.array(V); Q = []
        for a_, b_, c_, _ in F: Q += [V[a_], V[b_], V[c_], (V[a_] + V[c_]) / 2]
        s.add(Q, np.arange(len(Q)).reshape(-1, 4), col, mat, vary=.03); s.post(c, c + nrm * lift * 1.3, 1, 1, heart or col, mat, 9, [(0, r * .27), (.8, r * .24), (1., .001)])
    def bracket(s, y0, y1, x, z, drop=.55, col=None):
        """A strut of bent wood from the wall at y0 up to the beam at y1."""
        n = 7 if not s.far else 2; q = np.linspace(0, 1, n); P = np.stack([0 * q + x, y0 + (y1 - y0) * np.sin(q * math.pi / 2), z - drop * np.cos(q * math.pi / 2)], 1); s.bent(P, .13, .15, (1, 0, 0), col or s.tim)
    def pillar(s, x, y, z, h, r=.13, bell=False, beasts=None, col=None):
        """A carved post with bracket arms, or the short thick pillar with a bell-shaped head, some with two seated animals back to back."""
        col = col or s.tim; seg = 6 if s.far else 14
        if bell:
            r *= 1.35; k = h - (.72 if beasts else .22); p = [(0, r * 1.5), (.03, r * 1.55), (.06, r * 1.75), (.10, r * 1.6), (.13, r * 1.05), (.15, r), (.62, r * .86), (.63, r * 1.02), (.65, r * 1.02), (.66, r * .84), (.90, r * .80), (.925, .001)] if not s.far else [(0, r * 1.5), (.13, r), (.66, r * .9), (.76, r * 1.7), (.9, r)]
            s.post((x, y, z), (x, y, z + k), 1, 1, col, 0, seg, p); q = z + k * .92; s.far or s.bell(x, y, z + k * .70, k * .22, r, col)
            for e in range(3): f = r * (1.35 + .22 * e); s.beam((x, y, q + e * k * .026), (x, y, q + (e + 1) * k * .026), 2 * f, 2 * f, col, 0, up=(1, 0, 0))
            q = z + k
            if beasts and not s.far:
                for e in (1, -1): s.beast(x, y, q, e, col)
                s.beam((x, y, q), (x, y, z + h), .16, .20, col, 0, up=(1, 0, 0))
        else:
            s.beam((x, y, z), (x, y, z + .30), r * 2.6, r * 2.6, col, 0, up=(1, 0, 0)); p = [(0, r * 1.25), (.04, r * 1.3), (.07, r * 1.0), (.42, r * .95), (.44, r * 1.15), (.47, r * 1.2), (.50, r * 1.15), (.52, r * .9), (.80, r * .82), (.82, r * 1.1), (.86, r * 1.25), (.90, r * .9), (1., r * .9)] if not s.far else [(0, r * 1.1), (1, r * .85)]
            s.post((x, y, z + .28), (x, y, z + h), 1, 1, col, 0, seg if not s.far else 5, p)
        for e in ((1, -1) if not s.far else ()):          # the arms under the beam, rolled up at the end
            q = np.linspace(0, 1, 6); P = np.stack([x + e * (.06 + .48 * q), 0 * q + y, z + h - .30 + .24 * np.sin(q * math.pi / 2)], 1); s.bent(P, .15, .15, (0, 1, 0), col); s.bar((x + e * .54, y - .092, z + h - .10), (x + e * .54, y + .092, z + h - .10), .085, col, 0, 9)
    def tube(s, P, rad, col, mat=0, seg=14, flat=1.):
        """A smooth body along the points P with the radii rad, closed at both ends."""
        P, rad = np.asarray(P, float), np.asarray(rad, float); q = np.linspace(0, len(P) - 1, (len(P) - 1) * 4 + 1); i = np.arange(len(P)); m = lambda v: np.interp(q, i, v); sm = lambda v: np.convolve(np.pad(v, 2, 'edge'), (.1, .2, .4, .2, .1), 'valid'); P = np.stack([sm(m(P[:, j])) for j in range(3)], 1); rad = sm(m(rad)); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; x = np.cross((0, 1., 0), D); x /= np.linalg.norm(x, axis=1)[:, None] + 1e-9; y = np.cross(D, x)
        P = np.concatenate([P[:1], P, P[-1:]]); rad = np.r_[1e-4, rad, 1e-4]; x, y = (np.concatenate([v[:1], v, v[-1:]]) for v in (x, y)); an = np.linspace(0, 2 * math.pi, seg, endpoint=False)[:, None, None]; s.add(P + np.cos(an) * x * rad[:, None] + np.sin(an) * y * rad[:, None] * flat, grid(seg, len(P), True), col, mat, vary=.01)
    def beast(s, x, y, z, e, col):
        """One elephant lying with folded legs, looking along e x; carved, about 55 cm long."""
        c = lin3(col) * 1.05; m = CANE; g = s.g; up, bow_, big = g.choice((0., 0., .16, .26)), g.uniform(-.05, .05), g.uniform(.9, 1.12); y += g.uniform(-.02, .02)
        with s.put(x, y, z, 0 if e > 0 else 180):
            for k in (1, -1): s.tube([(.40, k * .115, .15), (.42, k * .125, .06), (.52, k * .12, .035), (.60, k * .115, .03)], (.055, .055, .042, .040), c, m, 10); s.tube([(.06, k * .13, .13), (.13, k * .16, .10), (.20, k * .165, .045), (.28, k * .16, .03)], (.09, .085, .05, .032), c, m, 10)
            s.tube([(-.02, 0, .10), (.03, 0, .19), (.16, 0, .235), (.30, 0, .24), (.40, 0, .26), (.47, 0, .33)], (.07, .145, .175, .165, .14, .10), c, m, 18, .92)
            s.tube([(.40, 0, .40), (.47, 0, .41), (.54, 0, .36), (.595 + .2 * up, bow_ * .4, .28 + .1 * up), (.61 + .4 * up, bow_, .20 + .7 * up), (.60 + .5 * up, bow_, .12 + 1.4 * up), (.63 + .3 * up, bow_, .06 + 2.1 * up), (.68 - .1 * up, bow_ * .8, .07 + 2.4 * up)], (.08, .118, .108, .070, .052, .042, .034, .024), c, m, 14)
            for k in (1, -1):
                s.ball((.475, k * .055, .475), (.055, .05, .045), c, m, 9); a = np.linspace(0, 2 * math.pi, 26, endpoint=False); o = V3(.40, k * .125, .345); E = [o + V3(-.10 * math.cos(q) * big * (1. - .2 * math.sin(q)) - .02, k * (.028 + .022 * math.cos(q)), .125 * big * math.sin(q)) for q in a]; n = len(E); E += [o + V3(-.03, k * .045, -.01)]; E = np.array(E); s.add(np.concatenate([E, E + [0, -k * .018, 0]]), [(i, (i + 1) % n, n, n) for i in range(0)] + [(i, (i + 1) % n, (i + 1) % n + n + 1, i + n + 1) for i in range(n)] + [(i, i + 1, (i + 2) % n, n) for i in range(0, n, 2)], c, m, vary=.01)
                s.tube([(.56, k * .06, .27), (.62, k * .075, .235), (.67, k * .075, .25)], (.017, .014, .006), '#c9ba96', m, 8)

    # ---- walls
    def wall(s, x0, x1, z0, z1, holes=(), y=0., col=None, thick=.26, mat=LIMEW, bump=.022):
        """A wall of clay in the plane y, looking to -y, uneven as hands leave it, with real openings (x0, x1, z0, z1)."""
        col = col or s.wall_
        cut = lambda a, b, E: np.unique(np.round(np.concatenate([np.linspace(a, b, max(2, int((b - a) / (.22 if not s.far else 9)) + 2)), [e for e in E if a < e < b]]), 4)); X = cut(x0, x1, [q for h in holes for q in h[:2]]); Z = cut(z0, z1, [q for h in holes for q in h[2:]])
        x, z = np.meshgrid(X, Z, indexing='ij'); P = np.stack([x, 0 * x + y, z], -1); e = np.minimum(np.minimum(x - x0, x1 - x), .3) / .3; P[..., 1] += bump * wob(P @ s.T[:3, :3].T + s.T[:3, 3], 3.) * e if not s.far else 0; F = grid(len(X), len(Z)); c = P.reshape(-1, 3)[F].mean(1); keep = np.ones(len(F), bool)
        for h in holes: keep &= ~((c[:, 0] > h[0]) & (c[:, 0] < h[1]) & (c[:, 2] > h[2]) & (c[:, 2] < h[3]))
        s.add(P, F[keep], col, mat, vary=.05)
        for a, b, c_, d in holes: q = y + thick; s.add([(a, y, c_), (a, q, c_), (a, q, d), (a, y, d), (b, y, c_), (b, q, c_), (b, q, d), (b, y, d), (a, y, d), (a, q, d), (b, q, d), (b, y, d), (a, y, c_), (a, q, c_), (b, q, c_), (b, y, c_)], np.arange(16).reshape(4, 4), col, mat, vary=.05); s.add([(a - .5, y + 1.0, c_ - .3), (b + .5, y + 1.0, c_ - .3), (b + .5, y + 1.0, d + .3), (a - .5, y + 1.0, d + .3)], [(0, 1, 2, 3)], '#2a1c12', LIMEW)
    def box(s, x0, x1, y0, y1, z0, z1, front=(), left=(), right=(), back=(), col=None, posts=True, **k):
        """Four walls with openings; the places of the openings count from the left end of each wall as one stands before it."""
        w, d = x1 - x0, y1 - y0
        with s.put(x0, y0): s.wall(0, w, z0, z1, front, col=col, **k)
        with s.put(x1, y0, 0, 90): s.wall(0, d, z0, z1, right, col=col, **k)
        with s.put(x1, y1, 0, 180): s.wall(0, w, z0, z1, back, col=col, **k)
        with s.put(x0, y1, 0, 270): s.wall(0, d, z0, z1, left, col=col, **k)
        s.add([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, 1, 2, 3)], '#7a5d40', LIMEW)
        if posts: [s.beam((x, y, z0), (x, y, z1), .2, .2, s.tim, 0, up=(1, 0, 0)) for x in (x0, x1) for y in (y0, y1)]
    def band(s, x0, x1, z, h, y=0., col=RED, holes=()):
        """A painted stripe on the front wall, broken at doors."""
        E = [x0] + [q for a, b, c, d in sorted(holes) if c < z + h and d > z for q in (a - .14, b + .14)] + [x1]
        for a, b in zip(E[::2], E[1::2]):
            if b - a > .1: n = max(2, int((b - a) / .22) + 1) if not s.far else 2; x = np.linspace(a, b, n); lo = np.stack([x, 0 * x + y - .028, 0 * x + z + .012 * np.sin(5 * x)], 1); hi = lo + [0, 0, h]; s.add(np.concatenate([lo, hi]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], col, PAINT, vary=.04)
    def door(s, x, z, w=.95, h=2.0, y=0., col=None, ajar=None, rich=False):
        """Frame with ears, carved lintel, threshold, two leaves of planks; ajar in degrees. Returns the opening for wall()."""
        col = col or s.tim; q = w / 2
        for e in (1, -1): s.beam((x + e * (q + .08), y - .05, z), (x + e * (q + .08), y - .05, z + h), .18, .17, col, 0, up=(0, 1, 0))
        s.beam((x - q - .42, y - .06, z + h + .09), (x + q + .42, y - .06, z + h + .09), .20, .20, col); s.beam((x - q - .2, y - .08, z + .04), (x + q + .2, y - .08, z + .04), .26, .10, col)
        if not s.far:
            s.beam((x - q - .30, y - .10, z + h + .25), (x + q + .30, y - .10, z + h + .25), .26, .11, col); [s.lotus(V3(x + e * w * .36, y - .16, z + h + .09), (0, -1, 0), .075, col, 0, 8) for e in (-1.55, -.8, 0, .8, 1.55)]
            for e in (1, -1): s.beam((x + e * (q + .23), y - .025, z), (x + e * (q + .23), y - .025, z + h), .09, .10, RED if rich else col, PAINT if rich else 0, up=(0, 1, 0)); [s.lotus(V3(x + e * (q + .08), y - .135, z + k * h), (0, -1, 0), .06, col, 0, 6) for k in (.22, .5, .78)]
            for e in (1, -1):
                a = (s.g.uniform(8, 65) if ajar is None else ajar) * s.g.uniform(.7, 1.1)
                with s.put(x + e * q, y + .10, z, a if e < 0 else 180 - a):
                    for k in range(3): m = (k + .5) * q / 3; s.beam((m, 0, .07), (m, 0, h - .02), q / 3 - .008, .05, col, 0, up=(0, 1, 0))
                    [s.beam((.02, sd * .04, v), (q - .02, sd * .04, v), .04, .12, col) for v in (.35, h - .35) for sd in (1, -1)]
        return (x - q, x + q, z, z + h)
    def window(s, x, z, w=.75, h=.85, y=0., style=None, col=None):
        """A small window: lattice of bamboo, thick bars, or a flap of planks held open by a stick. Returns the opening."""
        col = col or s.tim; q = w / 2; style = style or ('lattice', 'bars', 'flap')[s.g.randint(3)]
        for e in (1, -1): s.beam((x + e * (q + .055), y - .04, z - .1), (x + e * (q + .055), y - .04, z + h + .1), .12, .14, col, 0, up=(0, 1, 0))
        s.beam((x - q - .24, y - .06, z - .06), (x + q + .24, y - .06, z - .06), .20, .11, col); s.beam((x - q - .20, y - .05, z + h + .06), (x + q + .20, y - .05, z + h + .06), .17, .12, col)
        if s.far: return (x - q, x + q, z, z + h)
        if style == 'bars': [s.beam((x + e, y + .05, z), (x + e, y + .05, z + h), .055, .055, col, 0, up=(1, 1, 0)) for e in np.linspace(-q, q, 7)[1:-1]]
        elif style == 'lattice':
            n = 6
            for k in range(-3 * n, n + 1):
                for e in (1, -1):
                    a = V3(x + e * (k * w / n), y + .04 + .012 * e, z); t0, t1 = 0., h; X = lambda t: e * k * w / n + e * t; lo = max(t0, -q - k * w / n); hi = min(t1, q - k * w / n)
                    if hi - lo > .04: s.bar((x + X(lo), a[1], z + lo), (x + X(hi), a[1], z + hi), .014, BAMBOO, CANE, 5)
        else:
            c, d = V3(x, y - .10, z + h + .04), V3(x, y - .10 - h * .62, z + h * .42); [s.beam(c + [e, 0, 0], d + [e, 0, 0], w / 4 + .02, .035, col, 0, up=(0, -.6, 1)) for e in (np.arange(4) - 1.5) * (w / 4 + .03)]; s.bar((x + q * .6, y - .06, z + .02), d + [q * .6, .04, 0], .016, BAMBOO, CANE, 5); [s.beam((x + e, y + .06, z), (x + e, y + .06, z + h), .04, .04, col, 0, up=(1, 1, 0)) for e in (-q * .4, q * .4)]
        return (x - q, x + q, z, z + h)
    def plinth(s, x0, x1, y0, y1, h=.45, steps=(), col=None):
        """Burnt brick below, a course of coping; steps at the doors, a drain through it."""
        s.block(x0, x1, y0, y1, -.6, h - .07, '#9a5f45', BRICK); s.block(x0 - .05, x1 + .05, y0 - .05, y1 + .05, h - .07, h, '#8d7455', LIMEW)
        for x in steps: [s.block(x - .85 + .14 * k, x + .85 - .14 * k, y0 - .30 * (2 - k), y0 + .05, -.3, h * (k + 1) / 3, '#9a5f45', BRICK) for k in range(2)]
    def floor(s, x0, x1, y0, y1, z, ends=True):
        """Beams whose ends look out, planks over them."""
        s.block(x0, x1, y0, y1, z, z + .16, s.tim, 0)
        for x in np.arange(x0 + .12, x1, .52 if not s.far else 1.9): s.bar((x, y0 - .24, z - .09), (x, y0 + .6, z - .09), .085, s.tim, 0, 12 if not s.far else 4)
    def gallery(s, x0, x1, y, z, h, n, bell=False, rail=True, back=0., arms=True, beasts=None, sides=True, skip=()):
        """Posts along the front, a beam over them, the railing between, bent struts."""
        n = n if skip else max(2, n + s.q.randint(-1, 2)); X = np.linspace(x0, x1, n + 1)
        for i, x in enumerate(X): s.pillar(x, y, z, h - .2, bell=bell, beasts=beasts if beasts and i % 2 == 0 else None); s.beam((x, y, z + h - .1), (x, back, z + h - .1), .15, .18, s.tim)
        s.beam((x0 - .3, y, z + h - .1), (x1 + .3, y, z + h - .1), .20, .22, s.tim)
        if rail:
            for i, (a, b) in enumerate(zip(X, X[1:])): i in skip or s.rail((a + .12, y - .02, z), (b - .12, y - .02, z))
            if sides: [s.rail((x, y + .12, z), (x, back - .05, z)) for x in (x0, x1)]
    def hang(s, x, y, z, w, drop, col, border=None):
        k = s.q.randint(9); x += s.q.uniform(-.7, .7); w *= s.q.uniform(.7, 1.3); drop *= s.q.uniform(.7, 1.15); col = ('#8f2f22', '#c9a03f', '#375a63', '#7a2438', '#cbb98a', '#a35f22', '#4f5f3a', '#3f3f63', '#b5533a')[k]; border = (OCHRE, RED, '#d6c7a0', '#2f3f55')[(k + s.q.randint(1, 4)) % 4]
        if s.q.rand() < .22: return
        """A cloth over the railing, in soft folds, longer in front."""
        n, m = (25, 30) if not s.far else (4, 3); u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'); k = s.g.uniform(0, 9); d = v * (drop + .38) - .38; f = .028 * np.sin(u * 21 + k) * np.clip(np.abs(d) * 3, 0, 1) + .015 * np.sin(u * 47 + 2 * k) * np.clip(np.abs(d) * 2, 0, 1); yy = np.where(d < -.09, .15 - f, np.where(d > .09, -.15 + f, -.13 * d / .09)); P = np.stack([x + (u - .5) * w * (1 - .05 * np.clip(d, 0, 1)), y + yy, z + .02 + np.where(np.abs(d) < .09, .11 - 5 * d * d, .09 - np.abs(d) + .02 * np.sin(u * 6 + k) * v)], -1)
        c = np.broadcast_to(lin3(col), (n, m, 3)).copy(); c[:, (v[0] > .84) & (v[0] < .95)] = lin3(border or OCHRE); s.add(P, grid(n, m), c.reshape(-1, 3), CLOTH, vary=.05)

    # ---- roofs
    def straws(s, P, D, N, n, long=(.10, .30), col=None):
        """Loose straws at the places P, along D, a little away along N: they make the cut edges rough."""
        if s.far or not len(P): return
        i = s.g.randint(len(P), size=n); g = s.g; p = P[i] + g.normal(0, .03, (n, 3)); d = D[i] + g.normal(0, .16, (n, 3)) + N[i] * g.uniform(-.05, .22, (n, 1)); d /= np.linalg.norm(d, axis=1)[:, None]; L = g.uniform(*long, (n, 1)); w = np.cross(d, N[i]); w /= np.linalg.norm(w, axis=1)[:, None] + 1e-9; w *= g.uniform(.004, .009, (n, 1)); a, b = p - d * .10, p + d * L
        c = lin3(col or s.straw) * g.uniform(.55, 1.6, (n, 1)); s.add(np.stack([a - w, a + w, b + w * .5, b - w * .5], 1), np.arange(4 * n).reshape(-1, 4), np.repeat(c, 4, 0), CANE, vary=.01)
    def thatch(s, Q, wrap=False, thick=.30, course=.62, ends=True, poles=True):
        """Thick thatch over the lines Q[i] (each runs from the ridge down to the eaves): laid in courses, cut at the edge, tied with bamboo."""
        far = s.far; Q = np.asarray(Q, float); seg = np.linalg.norm(np.diff(Q, axis=1), axis=2); arc = np.concatenate([np.zeros((len(Q), 1)), np.cumsum(seg, 1)], 1); L = arc[:, -1].mean(); k = max(1, int(round(L / (s.course if course == .62 else course))))
        t = np.unique(np.concatenate([(i + np.array((0., .06, .35, .7, .985) if not far else (0.,))) / k for i in range(k)] + [[1.]])); m = len(t); way = Q[:, len(Q[0]) // 2]; dr = (.16 * wob(way * 1.1, 2.) + .07 * wob(way * 4.3, 5.)) / k * (0 if far else 1); P = np.stack([np.stack([np.interp((t + e * np.sin(math.pi * np.clip(t * 1.06, 0, 1))) * a[-1], a, q[:, j]) for j in range(3)], 1) for a, q, e in zip(arc, Q, dr)])
        du = np.gradient(P, axis=0) if not wrap else (np.roll(P, -1, 0) - np.roll(P, 1, 0)); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; N *= np.sign((N[:, m // 2, 2]).mean() + 1e-9); f = (t * k) % 1.; f[-1] = 1.
        lift = thick + .058 * f * (1 + .55 * wob(P * .9, 4.)) + (.05 * wob(P * 1.3, 1.) + .02 * s.g.uniform(-1, 1, P.shape[:2]) * (f > .9) if not far else 0); O = P + N * np.asarray(lift)[..., None]; D = dv / (np.linalg.norm(dv, axis=2, keepdims=True) + 1e-9); run = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P[:, m // 2], axis=0), axis=1)]); place = np.stack([np.broadcast_to(run[:, None], P.shape[:2]), np.broadcast_to(t * L, P.shape[:2]), 0 * P[..., 0]], -1)
        pt = s.q.uniform(0, 1, (3, 4)); uu, vv = np.linspace(0, 1, len(P))[:, None], t[None]; new = sum(np.clip(6 * (1 - np.maximum(np.abs(uu - a_) / (.05 + .13 * c_), np.abs(vv - b_) / (.08 + .20 * e_))), 0, 1) * (c_ > .35) for a_, b_, c_, e_ in pt); shade = lin3(s.straw) * ((.86 + .22 * f)[None, :, None] * (1 + np.clip(new, 0, 1) * (.55 if s.old > .5 else -.34))[..., None]); s.add(O, grid(len(P), m, wrap), shade.reshape(-1, 3), THATCH, place=place, vary=.05)
        cut_ = np.stack([O[:, -1], P[:, -1] + D[:, -1] * .06, P[:, -1] - D[:, -1] * .5], 1); s.add(cut_, grid(len(P), 3, wrap), lin3(s.straw) * .62, THATCH, place=np.stack([np.broadcast_to(run[:, None] * 1., (len(P), 3)), np.broadcast_to(np.array((0, .3, .9)) * .1, (len(P), 3)), np.zeros((len(P), 3))], -1), vary=.03)
        if ends and not wrap: [s.add(np.stack([O[i], P[i]], 1), grid(m, 2), lin3(s.straw) * .75, THATCH, place=np.stack([np.stack([t * L, 0 * t, 0 * t], 1), np.stack([t * L, 0 * t + .06, 0 * t], 1)], 1), vary=.03) for i in (0, -1)]
        if far: return O, N
        e = np.where(f > .95)[0]; n = int(run[-1] * k * 34); s.straws(O[:, e].reshape(-1, 3), D[:, e].reshape(-1, 3), N[:, e].reshape(-1, 3), n, (.04, .16)); lo = P[:, -1] + (O[:, -1] - P[:, -1]) * s.g.uniform(0, 1, (len(P), 1)); s.straws(lo, D[:, -1] + [0, 0, -.35], N[:, -1], int(run[-1] * 75), (.06, .26))
        if poles:          # split bamboo that holds the straw down, tied every metre
            for q in ((.12, .5, .86), (.3, .8), (.08, .34, .62, .9))[s.beam_]:
                j = int(np.argmin(np.abs(t - (np.floor(q * k) + .35) / k))); A = O[:, j] + N[:, j] * .02; A = np.concatenate([A, A[:1]]) if wrap else A; s.rod(A[::2] if len(A) % 2 else np.concatenate([A[::2], A[-1:]]), .022, BAMBOO, CANE, 5)
        return O, N
    def bow(s, x, y0, y1, z, half, rise, kind='thatch', front='rail', back='plain', pots=3, over=.45, board=None, thick=.28):
        """A roof bent like a bow, its ridge along y over x, eaves at z, with a horseshoe gable at the ends."""
        kind = s.roof if kind == 'thatch' else kind; front = s.open_ if front in ('rail', 'bamboo', 'rings') else front; back = s.open_ if back == 'bamboo' else back; rise = rise * s.fat; pots = max(pots + s.pots_, 1) if pots else 0; far = s.far; n = 41 if not far else 13; A = horseshoe(half, rise, n, .06, 106.); m = max(3, int((y1 - y0 + 2 * over) / (.30 if not far else 4.)) + 1); Y = np.linspace(y0 - over, y1 + over, m); sag = lambda y: -s.sag * rise * np.sin(math.pi * (y - Y[0]) / (Y[-1] - Y[0])); line = lambda q, y: np.stack([x + q[:, 0], 0 * q[:, 0] + y, z + q[:, 1] + sag(y)], 1); h = n // 2
        if kind == 'thatch':
            for sd in (A[h::-1], A[h:]): s.thatch([line(sd * [1., 1.], y) for y in Y], thick=thick)
            C = np.stack([0 * Y + x, Y, z + A[h, 1] + sag(Y) + thick + .06], 1); s.rod(C, .17, s.straw, THATCH, 9 if not far else 5)
            if not far and s.ridge == 1:          # crossed sticks that ride on the ridge
                for y in np.arange(Y[0] + .4, Y[-1], .8): c = z + A[h, 1] + sag(y) + thick; [s.bar((x + e * .62, y + e * .05, c - .22), (x - e * .22, y - e * .05, c + .42), .03, BAMBOO, CANE, 6) for e in (1, -1)]
            if not far and s.ridge == 0:
                for y in np.arange(Y[0] + .3, Y[-1], .55): q = np.linspace(-1, 1, 7); c = z + A[h, 1] + sag(y) + thick; s.rod(np.stack([x + .55 * q, 0 * q + y + .10 * q, c + .25 - .42 * q * q], 1), .022, BAMBOO, CANE, 5)
        else:
            U = line; s.add(np.concatenate([line(A, y) for y in Y]), grid(m, n), '#4a3423', 0); ar = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; at = lambda u: np.stack([np.interp(u, ar, A[:, 0]), np.interp(u, ar, A[:, 1])], -1); nor = lambda u: (lambda d: np.stack([-d[..., 1], d[..., 0]], -1) / (np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9))(at(np.clip(u + .05, 0, ar[-1])) - at(np.clip(u - .05, 0, ar[-1]))); half_ = ar[-1] / 2
            if kind == 'tile':
                a, b = (.27, .21) if not far else (1.0, 2.6); g = s.g; V, C_ = [], []
                for sd in (1, -1):
                    for r in range(int(half_ / a) + 1):
                        u0 = max(half_ - (r + 1.35) * a, 0.) ; u1 = half_ - r * a; k = int((Y[-1] - Y[0]) / b); yy = Y[0] + (np.arange(k + 1) - .5 * (r % 2) + .25) * b; yy = yy[(yy > Y[0] - .1) & (yy < Y[-1] - .05)]; k = len(yy)
                        jit = g.normal(0, .010 if not far else 0, (k, 3)); lo_, hi_ = max(u0 - .04, 0.) if r * a + a > half_ - .05 else half_ - (r + 1) * a - .05, u1; lo_ = max(lo_, 0.)
                        f = lambda u, up: (lambda p, q: np.stack([sd * -1 * (p[..., 0] + q[..., 0] * up), p[..., 1] + q[..., 1] * up], -1))(at(u), -nor(u) * np.where((-nor(u))[..., 1:2] * 1. + (-nor(u))[..., :1] * np.sign(at(u)[..., :1]) < 0, -1, 1)); top, bot = f(np.full(k, hi_), .015), f(np.full(k, lo_), .015); up = f(np.full(k, lo_), .075) - bot
                        cols = (0., .5, 1.); W_ = []
                        for c, e in ((0., 0.), (.25, .028), (.5, .04), (.75, .028), (1., 0.)) if not far else ((0., 0.), (1., 0.)):
                            Yc = yy + c * b * .97 + jit[:, 0]; no = f(np.full(k, lo_), 1.) - f(np.full(k, lo_), 0.); tt, bb = top + no * (e + .0), bot + no * (e + .055 + jit[:, 1:2]); W_.append(np.stack([np.stack([x + tt[:, 0], Yc, z + tt[:, 1] + sag(Yc)], 1), np.stack([x + bb[:, 0], Yc + jit[:, 2], z + bb[:, 1] + sag(Yc)], 1), np.stack([x + bot[:, 0], Yc + jit[:, 2], z + bot[:, 1] + sag(Yc)], 1)], 1))
                        W_ = np.stack(W_, 1); q = W_.shape[1]; col = lin3(TILE[g.randint(3)]) * g.uniform(.62, 1.35, (k, 1)) * (1 + g.normal(0, .06, (k, 3))); F = grid(q, 3); s.add(W_.reshape(-1, 3), (F[None] + (np.arange(k) * q * 3)[:, None, None]).reshape(-1, 4), np.repeat(col, q * 3, 0), TILES, vary=.02)
            else:          # planks, each lower one under the one above
                b = .30 if not far else 1.3
                for sd in (1, -1):
                    for r in range(int(half_ / b) + 1):
                        u1, u0 = half_ - r * b, max(half_ - (r + 1) * b - .05, 0.); p, q = at(np.array(u0)), at(np.array(u1)); cuts = [Y[0], s.g.uniform(Y[0] + 1, Y[-1] - 1), Y[-1]] if not far else [Y[0], Y[-1]]; col = s.g.uniform(.8, 1.15); o = V3(p[0] - q[0], 0, p[1] - q[1]); wd = np.linalg.norm(o); c = (p + q) / 2; nn = V3(-o[2], 0, o[0]) / (wd + 1e-9); nn *= np.sign(nn[2] + nn[0] * np.sign(c[0]) + 1e-9)
                        for a_, b_ in zip(cuts, cuts[1:]): C = lambda y: V3(x - 0 + sd * 1. * -c[0] * -1 if 0 else x + sd * abs(c[0]), y, z + c[1] + sag(y)) + V3(sd * abs(nn[0]), 0, nn[2]) * .035; s.beam(C(a_ + .01), C(b_ - .01), wd, .045, s.tim if s.g.rand() < .7 else TIM[5], 0, up=V3(sd * abs(nn[0]), 0, nn[2]))
            C = np.stack([0 * Y + x, Y, z + A[h, 1] + sag(Y) + .10], 1); s.rod(C, .13, TILE[0] if kind == 'tile' else s.tim, TILES if kind == 'tile' else 0, 8 if not far else 5); thick = .08
        for e in np.linspace(.13, .87, pots): y = y0 + (y1 - y0) * e; s.ridgepot(x, y, z + A[h, 1] + float(sag(y)) + thick + (.18 if kind == 'thatch' else .16))
        for style, y, dg in ((front, y0 - over, 0), (back, y1 + over, 180)):
            with s.put(x, y, z, dg): s.gable(half, rise, style, over, thick, board)
    def ridgepot(s, x, y, z):
        r = .15
        if s.far: s.post((x, y, z), (x, y, z + .5), 1, 1, '#7a4430', CLAY_, 5, [(0, .07), (.4, .16), (1, .01)])
        else: s.post((x, y, z - .05), (x, y, z + .62), 1, 1, '#7a4430', CLAY_, 14, [(0, .10), (.08, .10), (.12, .06), (.20, .11), (.33, .165), (.46, .15), (.56, .07), (.60, .055), (.63, .095), (.67, .09), (.70, .04), (.80, .05), (.88, .03), (1., .002)])
    def gable(s, half, rise, style='rail', deep=.45, thick=.28, board=None):
        """The gable, looking to -y in the plane y = 0: board of bent wood, purlin ends, ribs behind ribs, and lattice, railing or clay in the opening."""
        far = s.far; n = 41 if not far else 15; col = board or s.tim; mat = PAINT if board else 0; I, O = horseshoe(half - .16, rise - .14, n, .10), horseshoe(half + thick * .55 + .10, rise + thick * .9 + .10, n, .20); I[:, 1] += .0; O[:, 1] -= .06; w = lambda q, y: np.stack([q[:, 0], 0 * q[:, 0] + y, q[:, 1]], 1); st = lambda a, b, c, m=mat: s.add(np.concatenate([a, b]), np.stack([np.arange(n - 1), np.arange(1, n), np.arange(1, n) + n, np.arange(n - 1) + n], 1), c, m, place=None if m == LIMEW else np.concatenate([np.stack([0 * a[:, 0] + e, 0 * a[:, 0], np.cumsum(np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1)])], 1) for e in (0, .3)]), vary=.04)
        M1, M2 = I + (O - I) * .30, I + (O - I) * .74; st(w(I, -.10), w(M1, -.10), col); st(w(M1, -.10), w(M1, -.17), col); st(w(M1, -.17), w(M2, -.17), col); st(w(M2, -.17), w(M2, -.12), col); st(w(M2, -.12), w(O, -.12), col); st(w(O, -.12), w(O, .16), col); st(w(I, -.10), w(I, .16), col)
        if not far:
            for k in np.r_[2:n // 2 - 2:3, n // 2 + 3:n - 2:3]: c = (M1[k] + M2[k]) / 2; s.lotus(V3(c[0], -.172, c[1]), (0, -1, 0), .075, OCHRE if board else col, mat, 7, lift=.03)
            for e in (1, -1): f = O[-1 if e > 0 else 0]; q = np.linspace(0, 1, 7); s.rod(np.stack([f[0] + e * (-.10 + .34 * q), 0 * q - .02, f[1] + .10 - .10 * np.sin(q * math.pi) + .10 * q * q], 1), .10, col, mat, 7)          # the feet roll outwards
            t = O[n // 2]; s.post((0, .0, t[1] - .12), (0, .0, t[1] + .55), 1, 1, col, mat, 10, [(0, .13), (.2, .10), (.35, .06), (.5, .11), (.66, .12), (.8, .07), (1., .003)])
        P = horseshoe(half - .30, rise - .28, 16 if not far else 6, .05, 104.)
        for p in P[1:-1]: s.beam((p[0], -.06, p[1]), (p[0], deep + .3, p[1]), .11, .11, s.tim)
        for k in range(3 if not far else 1):          # ribs one behind the other
            y = .22 + k * .34; a, b = horseshoe(half - .20 - .10 * k, rise - .18 - .10 * k, n, .05), horseshoe(half - .34 - .12 * k, rise - .32 - .12 * k, n, .05); st(w(a, y), w(b, y), s.tim, 0); st(w(b, y), w(b, y + .13), s.tim, 0)
        y = deep + (.62 if style != 'plain' else .1); B = horseshoe(half - .22, rise - .20, n, .05); foot = B.copy(); foot[:, 1] = B[0, 1]; dark = style != 'plain'
        c = s.wall_ if not dark else '#2b1d13'; st(w(foot, y + (.5 if dark else 0)), w(B, y + (.5 if dark else 0)), c, 0 if dark else LIMEW); fl = half * .93; s.add([(-fl, -.1, .02), (fl, -.1, .02), (fl, y + .5, .02), (-fl, y + .5, .02)], [(0, 1, 2, 3)], s.tim, 0)
        s.beam((-half * .93, -.02, .06), (half * .93, -.02, .06), .22, .16, s.tim)
        inside = horseshoe(half - .5, rise - .46, 61, .04)
        def bars(d, step, r, y, colr, m, top=1.):
            """Parallel bars at d degrees, cut off at the horseshoe."""
            e, f = V3(math.cos(R(d)), 0, math.sin(R(d))), V3(-math.sin(R(d)), 0, math.cos(R(d))); u = np.linspace(-2.2 * half, 2.2 * half, 180); ct = V3(0, y, rise * .45); order = np.argsort(inside[:, 1])
            for q in np.arange(-2 * half, 2 * half, step):
                p = ct + f * q + u[:, None] * e; zz = p[:, 2]; wd = np.interp(zz, inside[30:, 1][::-1], inside[30:, 0][::-1], left=0, right=0); k = np.where((np.abs(p[:, 0]) < wd) & (zz > .1) & (zz < rise * top))[0]
                if len(k) > 2: s.bar(p[k[0]], p[k[-1]], r, colr, m, 5 if not far else 4)
        if style == 'rail': s.rail((-half * .86, .30, .10), (half * .86, .30, .10), min(.8, rise * .3)); [s.beam((e * half, y, .1), (e * half, y, .1 + rise * .74), .13, .13, s.tim, 0, up=(0, 1, 0)) for e in (-.42, .42)]; s.beam((-half * .75, y, rise * .66), (half * .75, y, rise * .66), .14, .14, s.tim)
        elif style == 'slats': bars(90, .19 if not far else .8, .034 if not far else .05, .40, s.tim, 0); s.beam((-half * .80, .36, rise * .42), (half * .80, .36, rise * .42), .12, .12, s.tim); s.rail((-half * .86, .22, .10), (half * .86, .22, .10), min(.55, rise * .2))
        elif style == 'bamboo': [bars(d, .24 if not far else .9, .019 if not far else .035, .34 + .03 * (d > 90), BAMBOO, CANE) for d in (45, 135)]
        elif style == 'rings':          # ring in ring of bent cane on upright bars, over a low railing
            for k in ((.36, .58, .80) if not far else (.6,)): q = horseshoe((half - .4) * k, (rise - .30) * k, 25 if not far else 9, 0., 108.); s.rod(w(q + [0, .06], .44), .038, s.tim, 0, 6)
            bars(90, .26 if not far else .9, .024, .47, s.tim, 0); s.rail((-half * .86, .28, .10), (half * .86, .28, .10), min(.7, rise * .22))
        elif not far and half > 1.4: h_ = s.window(0, rise * .30, .6, .6, y - .02, 'lattice'); s.add([(h_[0], y - .02, h_[2]), (h_[1], y - .02, h_[2]), (h_[1], y - .02, h_[3]), (h_[0], y - .02, h_[3])], [(0, 1, 2, 3)], '#1b120c', DARK_)
    def hip(s, x0, x1, y0, y1, z, rise, over=.75, thick=.34, ridge=.42):
        """A thatched roof that falls to all four sides, round at the corners, its ridge a little bowed."""
        rise *= s.fat; cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + over, (y1 - y0) / 2 + over; rl = max(hx - hy * .8, hx * .12); nu = 88 if not s.far else 20; a = np.linspace(0, 2 * math.pi, nu, endpoint=False); q = np.linspace(0, 1, 24)[None, :, None]; e = 2 / 4.6; C = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * hx, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e * hy], 1); top = np.stack([np.clip(C[:, 0], -rl, rl), .10 * C[:, 1] / hy], 1)
        XY = top[:, None] * (1 - q) + C[:, None] * q; k = q[0, :, 0]; Z = rise * (1 - k ** 1.45) - .10 * rise * np.exp(-((1 - k) / .1) ** 2) + 0.; bow_ = -.16 * (1 - (XY[..., 0] / hx) ** 2) * (1 - k); Q = np.concatenate([XY + [cx, cy], (z - over * .32 + Z + bow_)[..., None]], -1); s.thatch(Q, True, thick)
        x = np.linspace(-rl - .15, rl + .15, 9); C = np.stack([cx + x, 0 * x + cy, z - over * .32 + rise + thick + .02 - .16 * (1 - (x / hx) ** 2)], 1); s.rod(C, .20, s.straw, THATCH, 10 if not s.far else 5)
        if not s.far: [s.rod(np.stack([cx + x_ + .06 * u, cy + .52 * u, C[4, 2] + .22 - .36 * u * u], 1), .022, BAMBOO, CANE, 5) for x_ in np.arange(-rl, rl + .01, .45 + .3 * s.ridge) for u in [np.linspace(-1, 1, 7)]]
        for e in (1, -1): s.bar((cx + e * (rl + .1), cy, C[0, 2]), (cx + e * (rl + .55), cy, C[0, 2] + .3), .05, BAMBOO, CANE, 6)
    def leanto(s, x0, x1, y0, y1, z0, z1):
        """A small roof of thatch that falls from the wall at y1, z1 to the street at y0, z0."""
        t = np.linspace(0, 1, 8); s.thatch([np.stack([0 * t + x, y1 + (y0 - y1) * t, z1 + (z0 - z1) * t - .06 * np.sin(math.pi * t)], 1) for x in np.linspace(x0, x1, max(3, int((x1 - x0) / (.3 if not s.far else 3))))], thick=.20, course=.5)
    def deck(s, x0, x1, y0, y1, z, rail=True, front=True):
        """A flat roof of beams, bamboo and beaten earth, with a railing round it."""
        s.floor(x0, x1, y0, y1, z); s.block(x0 + .05, x1 - .05, y0 + .05, y1 - .05, z + .16, z + .28, '#a98a62', LIMEW)
        q = s.q; spots = [(x0 + .9 + q.uniform(0, .5) + 2.3 * i, y0 + 1.1 + q.uniform(0, max(.3, (y1 - y0) * .22))) for i in range(int((x1 - x0 - 2.) / 2.3))]
        for k, (x, y) in enumerate(spots):          # what a roof is used for: grain and herbs drying on mats, jars
            c = q.randint(4); w_, d_, tone, dg = q.uniform(.5, .8), q.uniform(.7, 1.1), ('#b8934a', '#8c7a3e', '#a8582c', '#c2b184')[q.randint(4)], q.uniform(-20, 20)
            if c < 2:
                with s.put(x, y, z + .285, dg):
                    s.block(-w_, w_, -d_, d_, 0, .02, '#a08a5e' if not s.far else tone, CANE)
                    if s.far: continue
                    n, m = (15, 15) if not s.far else (4, 4); u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing='ij'); e = np.clip(1 - np.abs(u) ** 4, 0, 1) * np.clip(1 - np.abs(v) ** 4, 0, 1); s.add(np.stack([u * w_ * .84, v * d_ * .86, .012 + e * (.05 + .018 * wob(np.stack([u * 6, v * 6 + k, 0 * u], -1)))], -1), grid(n, m), tone, LIMEW)
            elif c == 2 and not s.far: [s.jar(x + .42 * j, y + q.uniform(-.2, .2), z + .28, q.uniform(.13, .23), q.rand() < .3) for j in range(q.randint(1, 4))]
        if rail: z += .26; [s.rail(a, b) for a, b in (((x0 + .1, y0 + .1, z), (x1 - .1, y0 + .1, z)), ((x1 - .1, y0 + .1, z), (x1 - .1, y1 - .1, z)), ((x1 - .1, y1 - .1, z), (x0 + .1, y1 - .1, z)), ((x0 + .1, y1 - .1, z), (x0 + .1, y0 + .1, z)))]
    def jar(s, x, y, z, r=.2, black=False): s.post((x, y, z), (x, y, z + 1.9 * r), 1, 1, BLACK if black else '#8f5133', CLAY_, 16 if not s.far else 6, [(0, r * .4), (.08, r * .62), (.25, r * .95), (.45, r * 1.02), (.62, r * .86), (.76, r * .5), (.82, r * .42), (.92, r * .56), (1., r * .6), (.97, r * .46), (.80, r * .34), (.79, .001)])


def dress(b, x0, x1, z, holes, y=0., h=2.7):
    """The painted front: five ways, by the chance of the house."""
    g, kind = b.q, b.paint; pale = lin3(b.wall_).mean() > .35; c = (RED, '#6f3a2a', '#8c6a35', '#4b5a57')[g.randint(4)] if pale else (WHITE, WHITE, '#c4a468')[g.randint(3)]; c2 = OCHRE if g.rand() < .5 else (WHITE if not pale else '#5b2d22'); H = [q for q in holes if q[2] < z + .9]; hi = g.uniform(.22, .62)
    if kind == 4: b.band(x0 + .12, x1 - .12, z + .02, .16, y, c, H); return
    if kind != 3: b.band(x0 + .12, x1 - .12, z + .02, hi, y, c, H); b.band(x0 + .12, x1 - .12, z + hi + .07, .045, y, c, H)
    if b.far: return
    clear = lambda q, r: x0 + .2 + r < q < x1 - .2 - r and not any(a - .22 - r < q < e + .22 + r for a, e, *_ in holes)
    if kind in (0, 3):          # lotus rounds beside the door
        for a, e, c0, d in holes:
            if c0 < z + .3: [b.lotus(V3(q, y - .03, z + g.uniform(1.2, 1.5)), (0, -1, 0), g.uniform(.13, .22), c, PAINT, g.randint(7, 13), c2) for q in (a - .62, e + .62) if clear(q, .1)]
    stops = sorted([x0 + .2] + [q for a, e, *_ in holes for q in (a - .22, e + .22)] + [x1 - .2]); runs = [(a, e) for a, e in zip(stops[::2], stops[1::2]) if e - a > 1.7]; long_ = lambda q: any(a + .05 < q < e - .05 for a, e in runs)          # a vine only where it can run: short bits look like letters
    if kind == 1:          # a row of points over the band
        for q in np.arange(x0 + .3, x1 - .3, .21):
            if clear(q, 0): v = z + hi + .15; b.add([(q - .085, y - .03, v), (q + .085, y - .03, v), (q, y - .03, v + .16), (q - .0425, y - .03, v + .08)], [(0, 1, 2, 3)], c2, PAINT, vary=.1)
    if kind in (2, 3):          # a vine that runs in waves, a leaf in every bend
        v = z + (hi + .30 if kind == 2 else .45); X = np.arange(x0 + .25, x1 - .25, .05); f = lambda q: v + .075 * np.sin(q * 7.5)
        for q in X:
            if long_(q): b.add([(q, y - .03, f(q) - .013), (q + .05, y - .03, f(q + .05) - .013), (q + .05, y - .03, f(q + .05) + .013), (q, y - .03, f(q) + .013)], [(0, 1, 2, 3)], c, PAINT, vary=.02)
        for i, q in enumerate(np.arange(math.ceil((x0 + .3) * 7.5 / math.pi) * math.pi / 7.5, x1 - .3, math.pi / 7.5)):
            if long_(q - .06) and long_(q + .06): e = 1 if math.cos(q * 7.5) < 0 else -1; b.add([(q, y - .031, f(q)), (q + .06, y - .031, f(q) + e * .05), (q + .03, y - .031, f(q) + e * .14), (q - .03, y - .031, f(q) + e * .07)], [(0, 1, 2, 3)], c2, PAINT, vary=.1)


# ------------------------------------------------------------------ the houses
def merchant(b, w, d):
    """Three storeys, a hall of bell-headed pillars below, galleries, a great gable with tiles."""
    b.wall_ = b.tone(True); b.plinth(-.2, w + .2, -2.1, d, .75, (w / 2,)); z = .75; H = [b.door(w / 2, z, 1.4, 2.3, rich=True)] + [b.window(x, z + .9, .8, .95) for x in (1.7, w - 1.7)]; b.box(0, w, 0, d, z, z + 3.1, H, right=[b_side(b, w, d, 0, q, z + 1.) for q in (2.5, 6.)], left=[b_side(b, w, d, 1, q, z + 1.) for q in (3., 7.)]); dress(b, 0, w, z, H); b.gallery(.1, w - .1, -1.75, z, 3.1, 4, bell=True, rail=False, beasts='elephant')
    z += 3.1; b.floor(-.3, w + .3, -2.1, d + .1, z); z += .16; H = [b.door(x, z, .9, 1.95, -.0) for x in (w * .3, w * .7)] + [b.window(w / 2, z + .8, .8, .85, style='lattice')]; b.box(0, w, 0, d, z, z + 2.75, H, col=b.tone(False), right=[b_side(b, w, d, 0, q, z + .8) for q in (2.5, 6.)], left=[b_side(b, w, d, 1, q, z + .8) for q in (3., 7.)]); b.gallery(0., w, -1.8, z, 2.75, 6); b.hang(w * .25, -1.82, z + 1.02, 1.3, .75, '#8f2f22'); b.hang(w * .74, -1.82, z + 1.02, 1.0, .6, '#c9a03f', RED)
    z += 2.75; b.floor(-.25, w + .25, -2.0, d + .1, z); z += .16; q = 1.35; [b.rail(a, c) for a, c in (((0, -1.8, z), (w, -1.8, z)), ((0, -1.8, z), (0, d, z)), ((w, -1.8, z), (w, d, z)))]
    H = [b.door(w / 2 - q, z, .9, 1.9, .2)]; b.box(q, w - q, .2, d - .4, z, z + 2.35, [H[0], b.window(w / 2 + 1.1 - q, z + .7, .8, .8)] if 0 else [(w / 2 - q - .45, w / 2 - q + .45, z, z + 1.9)], col='#cfc6b2')
    b.V, b.F = b.V, b.F; b.gallery(q, w - q, -.9, z, 2.35, 4, rail=False, back=.2); z += 2.35; b.floor(q - .3, w - q + .3, -1.1, d - .2, z); b.bow(w / 2, -.7, d - .5, z + .16, w / 2 - q + .35, 4.3, 'tile', 'rings', 'plain', 4, board=RED)
    for sx in (1, -1): b.jar(w / 2 + sx * 1.6, -1.2, .75, .24, sx > 0)
def b_side(b, w, d, left, q, z, ww=.7, h=.75):
    """A window in a side wall, q from the left end of that wall; returns its opening."""
    with (b.put(0, d, 0, 270) if left else b.put(w, 0, 0, 90)): return b.window(q, z, ww, h)
def b_back(b, w, d, q, z, ww=.6, h=.6, door=False):
    with b.put(w, d, 0, 180): return b.door(q, z, .85, 1.85) if door else b.window(q, z, ww, h)
def gable2(b, w, d):
    """Two storeys, thatch, the horseshoe gable to the street over an open gallery."""
    b.plinth(-.2, w + .2, -1.7, d, .5, (w * .36,)); z = .5; H = [b.door(w * .36, z), b.window(w * .78, z + .85)]; b.box(0, w, 0, d, z, z + 2.75, H, right=[b_side(b, w, d, 0, 4., z + 1.)]); dress(b, 0, w, z, H); b.gallery(.1, w - .1, -1.4, z, 2.75, 3, rail=False); z += 2.75; b.floor(-.25, w + .25, -1.75, d + .1, z); z += .16
    H = [b.door(w * .64, z, .85, 1.85), b.window(w * .26, z + .7)]; b.box(0, w, 0, d, z, z + 2.3, H, right=[b_side(b, w, d, 0, 3., z + .8)], left=[b_side(b, w, d, 1, 5., z + .8)]); b.gallery(0, w, -1.5, z, 2.3, 4); b.g.rand() < .7 and b.hang(w * .3, -1.52, z + 1.02, 1.2, .7, ('#8f2f22', '#375a63', '#b9822e')[b.g.randint(3)]); b.floor(-.3, w + .3, -1.7, d + .1, z + 2.3); b.bow(w / 2, -1.2, d - .2, z + 2.46, w / 2 + .15, w * .53, 'thatch', 'rail', 'plain', 3); b.jar(w * .12, -1.0, .5, .22)
def side2(b, w, d):
    """Two storeys, broad, the roof along the street with a small gable over the middle, as on the relief of Sanchi."""
    b.plinth(-.2, w + .2, -1.5, d, .45, (w * .5,)); z = .45; H = [b.door(w * .5, z, 1.05, 2.1), b.window(w * .2, z + .85), b.window(w * .8, z + .85)]; b.box(0, w, 0, d, z, z + 3.0, H, left=[b_side(b, w, d, 1, 3., z + 1.)]); dress(b, 0, w, z, H); [b.bracket(0, -1.35, x, z + 2.95, .8) for x in np.linspace(.2, w - .2, 6)]; z += 3.; b.floor(-.2, w + .2, -1.6, d + .1, z); z += .16
    H = [b.door(w * x, z, .85, 1.85) for x in (.2, .8)] + [b.window(w * .5, z + .7, .9, .8, style='lattice')]; b.box(0, w, 0, d, z, z + 2.3, H); b.gallery(.0, w, -1.4, z, 2.3, 6); b.hang(w * .6, -1.42, z + 1.02, 1.5, .8, '#a35f22'); b.floor(-.3, w + .3, -1.6, d + .1, z + 2.3); z += 2.46
    with b.put(w / 2, d / 2 - .7, 0, 90): b.bow(0, -w / 2 + .1, w / 2 - .1, z, d / 2 + .75, 3.7, 'thatch', 'bamboo', 'bamboo', 4)
    b.bow(w / 2, -1.45, 1.4, z, 1.45, 2.3, 'thatch', 'rings', None or 'plain', 0, over=.3, thick=.20)
def clay1(b, w, d):
    """One storey of clay under a deep hip of thatch, an open place with posts before the door."""
    b.plinth(-.4, w + .4, -1.9, d + .2, .4, (w * .42,)); z = .4; H = [b.door(w * .42, z, .9, 1.85), b.window(w * .80, z + .8, .6, .6)]; b.box(0, w, 0, d, z, z + 2.35, H, right=[b_side(b, w, d, 0, 3.2, z + 1., .6, .55)], posts=False); dress(b, 0, w, z, H); X = np.linspace(.1, w - .1, 5); [b.pillar(x, -1.5, z, 2.0, .09) for x in X]; b.beam((-.2, -1.5, z + 2.05), (w + .2, -1.5, z + 2.05), .15, .16, b.tim); b.hip(0, w, -1.5, d, z + 2.35, 2.9, .65)
    b.block(.15, w * .42 - .9, -.55, -.05, z, z + .42, b.wall_, LIMEW); b.jar(w * .62, -.4, z, .24); b.jar(w * .62 + .5, -.35, z, .18, True)
def clay2(b, w, d):
    """Small, one storey, a bent roof of thatch, a round window of bamboo in the gable."""
    b.plinth(-.25, w + .25, -.9, d + .1, .35, (w * .5,)); z = .35; H = [b.door(w * .5, z, .9, 1.85)]; b.box(0, w, 0, d, z, z + 2.2, H, left=[b_side(b, w, d, 1, 3., z + .9, .6, .55)], right=[b_side(b, w, d, 0, 3., z + .9, .6, .55)], posts=False); dress(b, 0, w, z, H); [b.beam((x, -.1, z + 2.2), (x, d + .1, z + 2.2), .16, .16, b.tim) for x in (0, w)]; [b.pillar(x, -.7, z, 2.05, .08) for x in (.15, w - .15)]; b.beam((-.2, -.7, z + 2.12), (w + .2, -.7, z + 2.12), .15, .16, b.tim); b.bow(w / 2, -.45, d - .1, z + 2.25, w / 2 + .35, w * .54, 'thatch', 'bamboo', 'plain', 2, over=.4); b.block(.1, w * .5 - .8, -.5, -.03, z, z + .4, b.wall_, LIMEW)
def workshop(b, w, d):
    """Open in front, a deep dark room behind posts, a loft with a flap, planks and thatch."""
    b.plinth(-.2, w + .2, -1.2, d, .3, ()); z = .3; b.box(0, w, 2.6, d, z, z + 2.9, [b.door(0, 0, 0, 0) if 0 else (w * .7, w * .7 + 1., z, z + 2.)], posts=False)
    for x in (0, w):
        with b.put(x, 2.6, 0, 270) if x == 0 else b.put(x, 0, 0, 90): b.wall(0, 2.6, z, z + 2.9)
    [b.pillar(x, .0, z, 2.75, .13) for x in np.linspace(.1, w - .1, 4)]; b.beam((-.3, 0, z + 2.8), (w + .3, 0, z + 2.8), .24, .26, b.tim); b.floor(-.2, w + .2, -.35, d, z + 2.9); z += 3.06; H = [b.window(w * x, z + .35, 1., .75, -.0, 'flap') for x in (.25, .75)]; b.box(0, w, 0, d, z, z + 1.45, H, col=b.tone())
    with b.put(w / 2, d / 2, 0, 90): b.bow(0, -w / 2, w / 2, z + 1.45, d / 2 + .35, 3.3, 'thatch', 'bamboo', 'plain', 3)
    b.leanto(-.2, w * .55, -2.0, -.05, 2.15, 3.0); [b.bar((x, -1.85, 0), (x, -1.85, 2.15), .06, BAMBOO, CANE, 8) for x in (0., w * .27, w * .52)]
    b.block(w * .1, w * .45, 1.2, 1.9, .3, 1.05, b.tim, 0); [b.bar((w * .55 + .16 * k, 2.45, .3), (w * .55 + .16 * k + .1, 2.55, 2.4), .04, TIM[k % 6], 0, 7) for k in range(6)]; b.jar(w * .9, 1.6, .3, .3)
def granary(b, w, d):
    """A store on posts, walls of woven cane daubed with clay, round stones against rats, a ladder."""
    z = 1.35; b.block(-.1, w + .1, -.2, d + .1, -.5, .12, '#9a5f45', BRICK); b.block(-.08, w + .08, -.18, d + .08, .12, .135, '#8d7455', LIMEW)
    for x in np.linspace(.4, w - .4, 3):
        for y in np.linspace(.4, d - .4, 3): b.post((x, y, .1), (x, y, z), 1, 1, b.tim, 0, 10 if not b.far else 5, [(0, .17), (.72, .13), (.73, .30), (.80, .30), (.81, .13), (1., .13)])
    [b.beam((x, -.35, z + .1), (x, d + .2, z + .1), .2, .22, b.tim) for x in np.linspace(.4, w - .4, 3)]; b.block(-.15, w + .15, -.75, d + .1, z + .2, z + .32, b.tim, 0); z += .32; H = [b.door(w / 2, z + .25, .8, 1.35, ajar=4)]; b.box(0, w, 0, d, z, z + 2.3, H, col='#b08a5a')
    if not b.far:          # the weave shows below the daub
        for k, zz in enumerate(np.arange(z + .05, z + 2.25, .085)):
            x = np.linspace(.12, w - .12, 25); [b.rod(np.stack([q, -.035 - .022 * (-1) ** (np.arange(len(q)) + k), 0 * q + zz], 1), .034, BAMBOO, CANE, 5) for q in (x[x < w / 2 - .62], x[x > w / 2 + .62])]
    b.bow(w / 2, -.35, d, z + 2.3, w / 2 + .45, 3., 'thatch', 'plain', 'plain', 2, thick=.34); a, c = V3(w / 2 - .25, -1.6, 0), V3(w / 2 - .25, -.72, z); [b.bar(a + [e, 0, 0], c + [e, 0, .3], .04, BAMBOO, CANE, 7) for e in (0, .5)]; [b.bar(a + (c - a) * q + [-.05, 0, 0], a + (c - a) * q + [.55, 0, 0], .025, BAMBOO, CANE, 6) for q in np.linspace(.15, .92, 6)]
def stable(b, w, d):
    """Long and low, open in front, bays with mangers, straw on the floor. Empty now."""
    b.block(-.2, w + .2, -.6, d, -.5, .15, '#9a5f45', BRICK); b.block(-.18, w + .18, -.58, d, .15, .165, '#8d7455', LIMEW); z = .15; b.box(0, w, d - .3, d, z, z + 2.6, posts=False, col='#b79a74')
    for x in (0, w):
        with b.put(x, d, 0, 270) if x == 0 else b.put(x, 0, 0, 90): b.wall(0, d, z, z + 2.6, col='#b79a74')
    X = np.linspace(.1, w - .1, 6); [b.pillar(x, 0, z, 2.4, .12) for x in X]; b.beam((-.3, 0, z + 2.5), (w + .3, 0, z + 2.5), .22, .24, b.tim); [b.rail((x, .4, z), (x, d - 1.4, z), 1.05, step=1.1, rounds=False) for x in X[1:-1]]
    for a, c in zip(X, X[1:]): b.block(a + .3, c - .3, d - 1.3, d - .7, z, z + .75, '#a98a62', LIMEW); b.block(a + .36, c - .36, d - 1.24, d - .76, z + .7, z + .86, '#b0935c', THATCH)
    b.straws(np.stack([b.g.uniform(.3, w - .3, 900), b.g.uniform(-.4, d - 1.4, 900), np.full(900, z + .03)], 1), np.tile(V3(.5, .8, 0), (900, 1)) * b.g.choice((1, -1), (900, 1)), np.tile(V3(0, 0, 1.), (900, 1)), 1800, (.1, .35)); b.hip(0, w, 0, d, z + 2.75, 2.6, .85)
def guest(b, w, d):
    """The guest house: two storeys round, long galleries, a flat roof with a railing and a small pavilion on it."""
    b.wall_ = b.tone(True); b.plinth(-.2, w + .2, -1.9, d, .6, (w * .5,)); z = .6; H = [b.door(w * .5, z, 1.3, 2.2, rich=True)] + [b.window(w * x, z + .85) for x in (.14, .31, .69, .86)]; b.box(0, w, 0, d, z, z + 2.9, H, right=[b_side(b, w, d, 0, q, z + 1.) for q in (2.5, 6.)], left=[b_side(b, w, d, 1, q, z + 1.) for q in (2.5, 6.)]); dress(b, 0, w, z, H); b.gallery(.1, w - .1, -1.55, z, 2.9, 7, bell=True, skip=(3,), sides=False, beasts='elephant'); z += 2.9; b.floor(-.3, w + .3, -1.9, d + .1, z); z += .16
    H = [b.door(w * x, z, .85, 1.9) for x in (.12, .37, .63, .88)]; b.box(0, w, 0, d, z, z + 2.5, H, col=b.tone(False), left=[b_side(b, w, d, 1, 5., z + .8)]); b.gallery(0, w, -1.6, z, 2.5, 7); [b.hang(w * x, -1.62, z + 1.02, q, .7, c, e) for x, q, c, e in ((.2, 1.2, '#cbb98a', RED), (.78, 1.5, '#7a2438', OCHRE))]; b.deck(-.3, w + .3, -1.9, d + .1, z + 2.5); z += 2.78; px = w * .66
    b.box(px - 1.7, px + 1.7, 3., 6.4, z, z + 2.1, [(1.2, 2.2, z, z + 1.8)], col='#cfc6b2'); b.gallery(px - 1.7, px + 1.7, 1.7, z, 2.1, 3, rail=False, back=3.); b.bow(px, 1.9, 6.3, z + 2.1, 2.0, 2.4, 'plank', 'rail', 'plain', 2, board='#7d4a30'); [b.jar(w * .1 + .5 * k, -1.2, z, .17, k == 1) for k in range(3)]
def corner(b, w, d):
    """On a crossing: galleries and a gable to both streets, a bay hung out over the corner post."""
    b.plinth(-.2, w + 1.7, -1.7, d, .5, (w * .3,)); z = .5; H = [b.door(w * .3, z, 1., 2.05), b.window(w * .68, z + .85)]; b.box(0, w, 0, d, z, z + 2.85, H, right=[b_side_door(b, w, d, 4.4, z), b_side(b, w, d, 0, 1.8, z + .9)]); dress(b, 0, w, z, H); b.gallery(.1, w + 1.4, -1.4, z, 2.85, 4, rail=False)
    with b.put(w, 0, 0, 90): b.gallery(1.0, d - .1, -1.4, z, 2.85, 3, rail=False)
    z += 2.85; b.floor(-.25, w + 1.75, -1.75, d + .1, z); z += .16; H = [b.door(w * .25, z, .85, 1.85), b.window(w * .6, z + .7)]; b.box(0, w, 0, d, z, z + 2.3, H, right=[b_side_door(b, w, d, 5.2, z), b_side(b, w, d, 0, 2.4, z + .8)], col=b.tone()); b.gallery(0, w + 1.5, -1.5, z, 2.3, 5, sides=False)
    with b.put(w, 0, 0, 90): b.gallery(0., d, -1.5, z, 2.3, 4, sides=False)
    b.hang(w + 1.52 - 1.9, -1.52, z + 1.02, 1.1, .7, '#2f5560'); b.floor(-.3, w + 1.8, -1.8, d + .1, z + 2.3); z += 2.46; b.bow(w * .46, -1.35, d - .1, z, w * .46 + .1, 4.2, 'tile', 'rings', 'plain', 3, board='#7b3a26')
    with b.put(w * .5, d * .56, 0, 90): b.bow(0, -w * .5 - 1.0, 0, z, 2.3, 2.9, 'tile', 'rail', None or 'plain', 1, board='#7b3a26')
def b_side_door(b, w, d, q, z):
    with b.put(w, 0, 0, 90): return b.door(q, z, .85, 1.9)
def gardenwall(b, w, d):
    """A clay wall under a little roof of thatch, a gate of planks between two posts."""
    h = 2.3; x0, x1 = w * .5 - .8, w * .5 + .8
    for a, c in ((0, x0 - .2), (x1 + .2, w)): b.block(a, c, .05, .65, -.5, .35, '#9a5f45', BRICK); b.box(a, c, .1, .6, .35, h, posts=False); [b.thatch([np.stack([0 * t + x, .35 + e * .55 * t, h + .42 - .45 * t ** 1.3], 1) for x in np.linspace(a - .1, c + .1, max(3, int((c - a) / .28) if not b.far else 3))], thick=.10, course=.3, poles=False) for e in (1, -1) for t in [np.linspace(0, 1, 6)]]; b.band(a + .1, c - .1, .5, .35, .1, RED if b.g.rand() < .5 else WHITE); b.lotus(V3((a + c) / 2, .07, 1.5), (0, -1, 0), .22, WHITE if lin3(b.wall_).mean() < .35 else RED, PAINT, 12, OCHRE)
    for x in (x0 - .1, x1 + .1): b.pillar(x, .35, 0, 2.95, .15)
    b.beam((x0 - .7, .35, 3.0), (x1 + .7, .35, 3.0), .26, .24, b.tim); b.door(w * .5, .05, 1.55, 2.25, .3, ajar=38); [b.beam((x, -.35, 3.18), (x, 1.05, 3.18), .1, .12, b.tim) for x in np.linspace(x0 - .5, x1 + .5, 6)]; [b.thatch([np.stack([0 * t + x, .35 + e * 1.0 * t, 3.75 - .5 * t ** 1.4], 1) for x in np.linspace(x0 - .75, x1 + .75, 9 if not b.far else 3)], thick=.16, course=.4, poles=False) for e in (1, -1) for t in [np.linspace(0, 1, 7)]]
def wellcourt(b, w, d):
    """A court open to the street: a well of clay rings with a post and a roller, a stone to wash on, a shed at the back."""
    b.block(-.1, w + .1, -.3, d, -.5, .12, '#9a5f45', BRICK); b.block(-.08, w + .08, -.28, d, .12, .135, '#8d7455', LIMEW); [b.block(x0, x0 + .34, -.03, .10, .12, 1.72, b.wall_, LIMEW) for x0 in (-.02, w - .32)]
    for x, dg, y in ((0, 270, d), (w, 90, 0)):
        with b.put(x, y, 0, dg): b.wall(0, d, .12, 1.7); 
        with b.put(x + (.3 if x == 0 else -.3), d - y, 0, dg + 180): b.wall(0, d, .12, 1.7)
        c = x + (.15 if x == 0 else -.15); [b.thatch([np.stack([c + e * .42 * t, 0 * t + yy, 2.0 - .3 * t], 1) for yy in np.linspace(-.1, d, int(d / .3) if not b.far else 3)], thick=.09, course=.3, poles=False) for e in (1, -1) for t in [np.linspace(0, 1, 5)]]
    cx, cy = w * .42, 2.6; sg = 28 if not b.far else 9
    for k in range(3): b.post((cx, cy, .1 + .26 * k), (cx, cy, .355 + .26 * k), 1, 1, '#9a5a3f', CLAY_, sg, [(0, .74), (.1, .78), (.3, .75), (.7, .75), (.9, .79), (1., .77), (1., .62), (0., .62)])
    b.post((cx, cy, .1), (cx, cy, .12), 1, 1, '#0d1212', DARK_, sg, [(0, .62), (1, .001)]); [b.pillar(cx + e * 1.05, cy, .12, 2.15, .10) for e in (1, -1)]; b.beam((cx - 1.4, cy, 2.35), (cx + 1.4, cy, 2.35), .16, .18, b.tim); b.post((cx - .32, cy, 2.05), (cx + .32, cy, 2.05), 1, 1, b.tim, 0, 14 if not b.far else 5, [(0, .16), (.2, .10), (.8, .10), (1., .16)]); [b.beam((cx + e * .4, cy, 1.95), (cx + e * .4, cy, 2.3), .06, .10, b.tim, 0, up=(0, 1, 0)) for e in (1, -1)]
    b.bar((cx, cy - .11, 2.05), (cx, cy - .11, 1.15), .014, '#a08a5e', CANE, 5); b.jar(cx, cy - .11, .80, .19); b.block(cx + 1.6, cx + 2.6, 1.5, 2.2, .1, .42, '#a59a84', LIMEW); [b.jar(cx + 1.9 + .45 * k, 3.1 - .2 * k, .12, .22 - .03 * k, k == 1) for k in range(3)]
    b.box(.3, w - .3, d - 1.8, d, .12, 2.5, [(w * .5, w * .5 + .9, .12, 1.95)], posts=False); b.leanto(.0, w, d - 3.3, d - .2, 2.15, 3.3); [b.pillar(x, d - 3.0, .12, 2.05, .08) for x in np.linspace(.6, w - .6, 4)]
def watch(b, w, d):
    """The watchman's house: a narrow clay tower, an open lookout with a railing under a small bent roof."""
    b.plinth(-.2, w + .2, -.35, d + .1, .5, (w * .5,)); z = .5; H = [b.door(w * .5, z, .85, 1.85, ajar=20), (0, 0, 0, 0)][:1] + [b.window(w * .5, z + 3.4, .55, .7, style='bars')]; b.box(0, w, 0, d, z, z + 5., H, right=[b_side(b, w, d, 0, 2.2, z + 3.4, .5, .7)], left=[b_side(b, w, d, 1, 2.2, z + 3.4, .5, .7)]); b.band(.12, w - .12, z + 2.7, .22, 0, RED); b.band(.12, w - .12, z + 3.0, .05, 0, RED); z += 5.
    for dg, x, y, L in ((0, 0, 0, w), (90, w, 0, d), (180, w, d, w), (270, 0, d, d)):
        with b.put(x, y, 0, dg): [b.bracket(0, -.75, q, z - .02, .7) for q in np.linspace(.25, L - .25, 4)]
    b.floor(-.8, w + .8, -.8, d + .8, z); z += .16; P = ((-.65, -.65), (w + .65, -.65), (w + .65, d + .65), (-.65, d + .65)); [b.rail((*p, z), (*q, z)) for p, q in zip(P, P[1:] + P[:1])]; [b.pillar(x, y, z, 2.2, .11) for x in (-.6, w / 2, w + .6) for y in (-.6, d + .6)]; [b.beam((-.9, y, z + 2.25), (w + .9, y, z + 2.25), .2, .2, b.tim) for y in (-.6, d + .6)]; b.bow(w / 2, -.7, d + .7, z + 2.35, w / 2 + .85, 2.9, 'thatch', 'rings', 'rings', 2)
def back1(b, w, d):
    """The back of a house, for the lanes: plain clay, few windows, a lean-to, a drain, wood stacked under it."""
    b.plinth(-.1, w + .1, -.15, d, .4, (w * .72,)); z = .4; H = [b.door(w * .72, z, .85, 1.85), b.window(w * .22, z + 1.3, .5, .5, style='bars'), b.window(w * .3, z + 3.5, .65, .6), b.window(w * .7, z + 3.5, .65, .6, style='flap')]; b.box(0, w, 0, d, z, z + 5., H, left=[b_side(b, w, d, 1, 3., z + 3.4)], right=[b_side(b, w, d, 0, 3., z + 3.4)]); [b.bar((x, -.22, z + 2.75), (x, .1, z + 2.75), .08, b.tim, 0, 8) for x in np.arange(.4, w, .8)]; b.bar((w * .5, .1, z + 2.95), (w * .5, -.45, z + 2.85), .07, '#9a5a3f', CLAY_, 9)
    b.leanto(-.1, w * .5, -1.6, 0, 2.05, 2.9); [b.bar((x, -1.4, 0), (x, -1.4, 2.0), .06, BAMBOO, CANE, 8) for x in (.1, w * .24, w * .47)]
    if not b.far: [b.bar((.35 + .16 * i + .08 * (k % 2), -1.1, .1 + .13 * k), (.35 + .16 * i + .08 * (k % 2), -.2, .1 + .13 * k), .066, TIM[(i * 3 + k) % 6], 0, 7) for k in range(6) for i in range(14)]
    b.bow(w / 2, .2, d - .2, z + 5., w / 2 + .3, w * .48, 'thatch', 'plain', 'plain', 2)
def back2(b, w, d):
    """A low back house with a flat roof: a ladder up to it, jars and a mat drying."""
    b.plinth(-.1, w + .1, -.12, d, .3, (w * .3,)); z = .3; H = [b.door(w * .3, z, .85, 1.85), b.window(w * .75, z + 1.1, .55, .5)]; b.box(0, w, 0, d, z, z + 2.7, H, right=[b_side(b, w, d, 0, 3., z + 1.1, .5, .5)]); b.floor(-.15, w + .15, -.15, d + .1, z + 2.7); q = z + 2.86; [b.box(*c, q, q + .55, posts=False) for c in ((-.1, w + .1, -.1, .12), (-.1, w + .1, d - .1, d + .1), (-.1, .12, .12, d - .1), (w - .12, w + .1, .12, d - .1))]; b.add([(0, 0, q + .02), (w, 0, q + .02), (w, d, q + .02), (0, d, q + .02)], [(0, 1, 2, 3)], '#a98a62', LIMEW)
    a, c = V3(w * .55, -1.0, 0), V3(w * .55, -.15, q + .5); [b.bar(a + [e, 0, 0], c + [e, .1, .35], .04, BAMBOO, CANE, 7) for e in (0, .5)]; [b.bar(a + (c - a) * k + [-.05, 0, 0], a + (c - a) * k + [.55, 0, 0], .025, BAMBOO, CANE, 6) for k in np.linspace(.1, .95, 10)]; [b.jar(w * .2 + .5 * k, .6, q + .02, .2, k == 2) for k in range(3)]; b.box(w * .5, w - .3, d * .5, d - .3, q, q + 1.9, [(.4, 1.2, q, q + 1.6)], posts=False); b.hip(w * .5, w - .3, d * .5, d - .3, q + 1.95, 1.3, .45, .22)
def terrace(b, w, d):
    """Two storeys and a flat roof with a railing, a half-open upper room set back: the roofs between the vaults on the relief."""
    b.plinth(-.2, w + .2, -1.3, d, .45, (w * .7,)); z = .45; H = [b.door(w * .7, z), b.window(w * .28, z + .85, .8, .8)]; b.box(0, w, 0, d, z, z + 2.8, H, left=[b_side(b, w, d, 1, 4., z + 1.)]); dress(b, 0, w, z, H); [b.bracket(0, -1.05, x, z + 2.75, .75) for x in np.linspace(.2, w - .2, 5)]; z += 2.8; b.floor(-.15, w + .15, -1.25, d + .1, z); z += .16
    H = [b.door(w * .3, z, .85, 1.85), b.window(w * .7, z + .7, 1., .85, style='lattice')]; b.box(0, w, 0, d, z, z + 2.4, H, col=b.tone()); b.gallery(.05, w - .05, -1.1, z, 2.4, 4); b.deck(-.2, w + .2, -1.3, d + .1, z + 2.4); z += 2.68; [b.pillar(x, y, z, 2., .09) for x in (.6, w * .5, w - .6) for y in (3., d - .5)]; [b.beam((.2, y, z + 2.05), (w - .2, y, z + 2.05), .16, .16, b.tim) for y in (3., d - .5)]; b.hip(.5, w - .5, 3., d - .5, z + 2.2, 1.7, .5, .24)
def planks3(b, w, d):
    """Three narrow storeys, much timber, a roof of planks, every gallery a little further out."""
    b.plinth(-.2, w + .2, -1.4, d, .5, (w * .5,)); z = .5
    for f, (h, o, c) in enumerate(((2.7, 1.1, None), (2.4, 1.3, b.tone()), (2.2, 1.5, None))):
        H = [b.door(w * (.5, .28, .7)[f], z, .9, 1.85), b.window(w * (.84, .7, .28)[f], z + .75, .7, .75)]; b.box(0, w, 0, d, z, z + h, H, col=c, right=[b_side(b, w, d, 0, 4., z + .9)] if f else (), left=[b_side(b, w, d, 1, 3.5, z + .9)] if f else ()); f == 0 and dress(b, 0, w, z, H); b.gallery(.0, w, -o, z, h, 4 if f else 3, rail=f > 0); z += h; b.floor(-.25, w + .25, -o - .35, d + .1, z); z += .16
    b.hang(w * .4, -1.52, z - .16 - 2.2 + 1.02, 1.1, .7, '#c9a03f', RED); b.bow(w / 2, -1.2, d - .2, z, w / 2 + .1, 3.7, 'plank', 'bamboo', 'plain', 3)


def size(kind, seed):
    """Breadth and depth of this one: no two seeds the same."""
    q = np.random.RandomState(seed * 31 + 5 + list(KINDS).index(kind)); w, d = KINDS[kind]; return round(w * q.uniform(.87, 1.15), 2), round(d * q.uniform(.9, 1.1) if d > 2 else d, 2)
def house(kind, seed=0, far=False):
    """One house. Every seed is another one: size, height, plan or its mirror picture, roof, gable, posts, paint, cloth, wear. far: light, under 3000 faces, same outline and colours."""
    b = Fine(seed * 101 + list(KINDS).index(kind), far); b.kind = kind; b.w, b.d = size(kind, seed); globals()[kind](b, b.w, b.d); q = np.random.RandomState(seed * 57 + 3); tall, turned = q.uniform(.92, 1.10), q.rand() < .5
    if turned: b.V = [v * [-1, 1, 1] + [b.w, 0, 0] for v in b.V]; b.F = [f[:, ::-1] for f in b.F]
    b.V = [v * [1, 1, tall] for v in b.V]; return b


# ------------------------------------------------------------------ the whole town at once
ROWS = {1: ('gable2', 'clay1', 'merchant', 'gardenwall', 'terrace', 'side2', 'clay2', 'planks3', 'workshop', 'wellcourt', 'corner', 'granary'), -1: ('side2', 'gardenwall', 'planks3', 'clay2', 'guest', 'workshop', 'gable2', 'clay1', 'watch', 'corner', 'stable', 'terrace')}
def fill(mats, free=lambda x, y: False, end=318., deep=26, long=620., near=6, wide=9):
    """In place of the loops in town(): both sides of the great street, then lane behind lane. free(x, y): keep this place empty (P6.free); end: where the street stops.
    In the street every house is there once only. In the lanes a kind never stands beside its like, and the same house comes again as far away as can be.
    near, wide: how many different ones of each kind are built for the lanes, fine and light."""
    g = np.random.RandomState(4); made = {}; old = []; n = 0; taken = []          # taken: the ground each house needs, with eaves and gallery (x0, x1, y0, y1)
    def room(x0, x1, y0, y1): return not any(a < x1 and x0 < c and e < y1 and y0 < f for a, c, e, f in taken)
    def stand(k, v, far, x, y, a):
        q = (k, v, far)
        if q not in made: made[q] = house(k, v, far).mesh('%s_%d%s' % (k, v, '_far' if far else ''), mats); made[q].hide_render = True
        o = OP.again(made[q], OP.at(x, y, float(OP.rise(x)), a)); o.hide_render = False
    for sy, row in ROWS.items():
        x = 12.
        for i in range(60):
            k = row[i % 12]; v = 1 + 2 * (i // 12) + (sy < 0); w, d = size(k, v)
            if x + w > end: break
            y = OP.STREET + 1.9 + g.uniform(0, 1.5); stand(k, v, x > 130, x if sy > 0 else x + w, sy * y, 0 if sy > 0 else math.pi); taken.append((x - .75, x + w + .75, *sorted((sy * (y - 2.4), sy * (y + d + .8))))); old.append((x + w / 2, sy * 12., k, v)); x += w + g.uniform(1.7, 3.2); n += 1
    for r in range(1, deep):
        for sy in (1, -1):
            x = 9. + g.uniform(0, 6)
            while x < long:
                y = sy * (OP.STREET + 4. + r * 13.9) + 4 * math.sin(x / 57 + r) + g.uniform(-1.5, 1.5); fine = r < 4 and x < 110; O = np.array([o[:2] for o in old]); D = np.hypot(O[:, 0] - x - 4, O[:, 1] - y); by = {old[i][2] for i in np.where(D < 22)[0]}; best = None
                for _ in range(14):
                    k, v = LANES[g.randint(len(LANES))], 11 + g.randint(near if fine else wide)
                    if k in by: continue
                    s_ = min((D[i] for i in np.where(D < 150)[0] if old[i][2:] == (k, v)), default=150.)
                    if best is None or s_ > best[0]: best = (s_, k, v)
                    if s_ >= 150.: break
                if best is None: x += 3.; continue
                k, v = best[1:]; w, d = size(k, v); a = g.choice((0, math.pi)); c, e = x + w / 2, y + sy * d / 2; q0, q1 = (2.4, .9) if a == 0 else (.9, 2.4); spot = (c - w / 2 - .8, c + w / 2 + .8, e - d / 2 - q0, e + d / 2 + q1)
                if abs(y) < x * .78 + 30 and not any(free(q, z) for q in spot[:2] for z in spot[2:]) and room(*spot) and g.rand() > .05: taken.append(spot); a += g.uniform(-.09, .09); m = OP.at(c, e, 0, a) @ np.array((-w / 2, -d / 2, 0, 1.)); stand(k, v, not fine, m[0], m[1], a); old.append((c, y, k, v)); n += 1
                elif not room(*spot): x += 1.5; continue
                x += w + g.uniform(1.7, 4.2)
    print(n, 'houses,', len(made), 'different ones', flush=True); return n


# ------------------------------------------------------------------ pictures to look at
def stage(sun, W_, H_, exposure=None, lens=50):
    import bpy, opening_film as OF
    OF.W, OF.H, OF.SAMPLES = W_, H_, int(os.environ.get('SAMPLES', 48)); s, cam = OF.scene(sun=sun, exposure=float(os.environ.get('EXPOSURE', -.35)) if exposure is None else exposure, clouds=.7, cloudseed=5., power=46.); s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.white_balance_temperature = 8000; s.render.use_motion_blur = False; cam.data.lens = lens; s.cycles.max_bounces, s.cycles.diffuse_bounces = 6, 4
    if os.environ.get('GPU'): import opening_mist as MI; MI.card(s)
    else: s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 8))
    return s, cam
def take(s, cam, eye, to, p):
    import opening_film as OF
    OF.rail(cam, [OF.look(eye, to)]); cam.animation_data_clear(); s.render.filepath = p; s.render.image_settings.file_format = 'JPEG' if p.endswith('.jpg') else 'PNG'; s.render.image_settings.quality = 92; import bpy; bpy.ops.render.render(write_still=True); print('picture', p, flush=True)
def place(o, x, y, deg=0, z=0.): from mathutils import Matrix; o.matrix_world = Matrix(OP.at(x, y, z, R(deg)).tolist())


def main():
    what, out, names = ARG[0], os.path.abspath(ARG[1]), ARG[2].split(',') if len(ARG) > 2 else list(KINDS); os.makedirs(out, exist_ok=True); import time
    if what == 'count':
        for k in names: t = time.time(); a, c = house(k, 1), house(k, 1, True); V = np.concatenate(a.V); print('%-11s near %7d far %5d  %s .. %s  %.1fs %s' % (k, a.faces(), c.faces(), V.min(0).round(1), V.max(0).round(1), time.time() - t, '' if c.faces() < 3000 else 'TOO MANY'), flush=True)
        return
    W_ = int(os.environ.get('W', 1200)); far = bool(os.environ.get('FAR')); 
    if what == 'sheet':          # rows of houses as on the sunny side of the great street
        s, cam = stage((205., 16.), W_, int(W_ * float(os.environ.get('TALL', .30))), lens=85); mats = OP.materials(); OP.earth_ = None; x = 0.
        for i, k in enumerate(names): b = house(k, int(os.environ.get('SEED', 1)) + i, far); o = b.mesh(k, mats); place(o, x, 0); x += b.w + 2.6
        ground(mats); L = x - 2.6; D = (L + 3) * 85 / 36; take(s, cam, (L / 2 - D * .10, -D, 9. + D * .10), (L / 2, 0, 4.6), os.path.join(out, os.environ.get('NAME', 'sheet') + '.png'))
    if what == 'close':
        e = [float(q) for q in os.environ['EYE'].split(',')]; t = [float(q) for q in os.environ['TO'].split(',')]; s, cam = stage((205., 16.), W_, W_ * 9 // 16, lens=float(os.environ.get('LENS', 35))); mats = OP.materials(); x = 0.
        for i, k in enumerate(names): b = house(k, int(os.environ.get('SEED', 1)) + i, far); place(b.mesh(k, mats), x, 0); x += b.w + 1.6
        ground(mats); take(s, cam, e, t, os.path.join(out, os.environ.get('NAME', 'close') + '.png'))
    if what == 'street': street(out, W_)
def ground(mats):
    n = Mat('ground7'); p = n.node('NewGeometry', out=0); a, b = n.noise(p, .5, 5, .6), n.noise(p, 9., 5, .7); n.set(Base_Color=n.mix(n.map(a, .3, .7), '#8f6d48', '#ab8860'), Roughness=.96, Normal=n.bump(b, .03)); q = 900.; flat_mesh('ground', [(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [(0, 1, 2, 3)], n.m)
def street(out, W_):
    """The great street from the place of the film's camera, with these houses on both sides."""
    import opening_land as LA
    s, cam = stage((20., 16.), W_, W_ * 9 // 16, lens=24); mats = OP.materials(); fill(mats); OP.earth(); LA.haze((20., 16.), far=2600., low=3300., deep=14., strength=.30, clear=210.)
    from mathutils import Matrix
    import bpy
    for name, t in (('street_low', 3.0), ('street_mid', 4.4), ('street_high', 6.4)):
        if name in os.environ.get('VIEWS', 'street_low,street_mid,street_high'): cam.matrix_world = Matrix(OP.eye(t).tolist()); s.render.filepath = os.path.join(out, name + '.png'); bpy.ops.render.render(write_still=True); print('picture', name, flush=True)
if __name__ == '__main__': main()
