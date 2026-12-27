"""The pictures of the stories: stills for the whole screen, one or more for every page, in the light and with the people, horses, cloth and air of the opening film.

    W=2560 SAMPLES=160 python3 tools/blender/story_photo.py <outdir> haldighati_1 [a|b|c]      <outdir>/haldighati_1_a.png
        DRY=1  builds everything and leaves the picture out;  SKETCH=<file.png> draws a quick grey sketch without Blender's renderer (needs sketch.py)
        TILE=2x2:1  only tile 1 of 2 columns and 2 rows, for the free computers; join them with  story_photo.py <outdir> join <name>

Metres. The hero stands at the origin and looks along +X. The top of the rock is TOP metres above the plain, the plain is z = 0, so that the ground haze of opening_land.haze() lies where it should.
Sources, and what is ours: docs/story-scenes.md."""
import sys, os, math, tempfile
import numpy as np
A_ = sys.argv[1:]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if len(A_) < 2: sys.exit(__doc__)
OUTDIR = os.path.abspath(A_[0]); os.makedirs(OUTDIR, exist_ok=True); os.environ.setdefault('CAST', os.path.join(OUTDIR, 'cast')); os.environ.setdefault('BLUR', '0'); sys.argv = [sys.argv[0]]
import opening_film as OF, opening_army as OA, opening_land as LA, opening_horse as HO, opening_cloth as OC
from opening_film import *
from opening_people import Man, lin3

TOP = 62.
def soft(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ people on standing horses
class Still:
    """A horse that stands: weight on three legs, neck high. Same bones as opening_horse.Canter."""
    v = 0.; T = 1.; t0 = 0.; land = {}
    def __init__(s, seed=0, neck=0., head=0., turn=0., x=0., y=0.): s.x0, s.y0 = x, y; g = np.random.RandomState(seed + 70); s.n, s.h, s.t = neck + g.normal() * 2.5, head + g.normal() * 3, turn + g.normal() * 5
    def pose(s, t):
        M = np.eye(4); B = {j: M for j in HO.J}; B['neck1'] = M @ about(HO.N1, rot('y', -s.n), rot('z', s.t * .5)); B['neck2'] = B['neck1'] @ about(HO.N2, rot('y', -s.n * .5), rot('z', s.t * .5)); B['head'] = B['neck2'] @ about(HO.PO, rot('y', s.n + s.h), rot('z', s.t * .3)); return B


class Waiting(OA.Rider):
    """Horse and man at rest: the man sits upright, lance or flag upright, reins low."""
    def __init__(s, seed, coat=None, wind=(-2.2, .7, 0), neck=0., head=0., turn=0., look=0., lance=True, flag=None, cell=.016, fine=.012, bare=False, hold=None, **k):
        if coat: s.COATS = [coat] * 6
        keep = HO.shape; HO.shape = lambda c, cache=None: keep(fine, cache)
        try: super().__init__(seed, cache=CAST, lance=lance, wind=OC.Wind(wind, .35, 40 + seed), flag=flag, cell=cell, kept=[])
        finally: HO.shape = keep
        s.gait = Still(seed, neck, head, turn); s.look = look; s.bare = bare; s.hold = hold; s.run(1)
    def places(s, k):
        B = s.gait.pose(0); m = s.man; z = m.size; rb = B['loin']; w = s.w; seat = move((-.02, 0, 1.545 - .905 * z)); C = lambda v_: put(seat, V3(*v_) * z); bit = lambda sd: put(B['head'], V3(1.285, .045 * sd, 1.475)); lh = V3(.36, .05, 1.66); rh = C((.33 + .03 * math.sin(w[1]), -.31, 1.10 + .04 * math.sin(w[2])))
        M = m.sit(seat @ about((0, 0, .95 * z), rot('y', -1 + 2 * math.sin(w[0]))), 56, 62, 4, -2, 0, s.look + 12 * math.sin(w[3]), {1: lh, -1: rh}, feet=-14, back=8); up = V3(.03 * math.sin(w[1]), .03 * math.sin(w[0]), 1); s.seat = seat
        return B, M, {'spear': m.grip(M, -1, up), 'shield': M['chest'] @ move(V3(-.165, .03, 1.27) * z) @ rot('y', -86) @ rot('z', 20), 'sword': M['pelvis'] @ move(V3(.02, .29, 1.00) * z) @ rot('y', -40) @ rot('x', 12)}, bit, lh
put = OA.put


def dapple(p, seed=5):
    """The coat of a grey: rings of pale hair on quarters, flank and shoulder, dark knees and muzzle, a pale face."""
    from scipy.spatial import cKDTree
    V, c = p['rest'].astype(float), p['col']; g = np.random.RandomState(seed); D = V[g.permutation(len(V))]; keep = []; t = None
    for q in D[:6000]:
        if not keep or np.linalg.norm(np.array(keep) - q, axis=1).min() > .062 + .02 * g.rand(): keep.append(q)
    d = cKDTree(np.array(keep)).query(V + .012 * (np.stack([speck(V + k, 14.) for k in (0, 5, 9)], 1) - .5))[0]; x, y, z = V.T; m = np.clip((z - .72) / .25, 0, 1) * np.clip((1.02 - x) / .25, .15, 1) * (.45 + .75 * speck(V, 2.2)); ring = np.exp(-(d / .024) ** 2); p['col'] = c * (1 + .42 * (m * (ring - .42))[:, None])


class Party:
    """Some riders built once and set down many times."""
    def __init__(s, M): s.M, s.k = M, []
    def add(s, r, name='rider'): t = LA.Troupe(r, s.M, name); t.to(0); s.k.append(t.ob); return len(s.k) - 1
    def set(s, i, x, y, z, turn=0., size=1., first=False):
        import bpy
        from mathutils import Matrix
        for o in s.k[i]:
            q = o if first else o.copy(); first or bpy.context.scene.collection.objects.link(q); q.matrix_world = Matrix((move((x, y, z)) @ rot('z', turn) @ np.diag([size, size, size, 1])).tolist())


# ------------------------------------------------------------------ the rock above the pass
def fbm(x, y, f, n=5, z=0., gain=.5):
    q, a, t = 0, .5, 0; p = np.stack([x, y, 0 * x + z], -1)
    for i in range(n): q = q + a * speck(p + 7.3 * i, f); t += a; a *= gain; f *= 2.03
    return q / t
def inside(x, y):
    """Metres from the edge of the rock, positive on top."""
    a = 3.4 + 1.5 * (fbm(x, y, .16, 3, 4.) - .5) * 2 - x; b = 4.2 + .42 * np.maximum(-x - 4.5, 0) + 2.6 * (fbm(x, y, .13, 3, 9.) - .5) - y; return smin(a, b, 1.5)
HILLS = [(-105, -58, 46, 20), (-128, 62, 52, 25), (-215, -8, 80, 19), (-330, 150, 120, 60), (-360, -170, 130, 66), (-560, 30, 190, 66), (-900, -330, 260, 170), (-980, 330, 280, 190), (-1350, 20, 380, 185)]      # x, y, radius, height over the rock
def hills(x, y):
    """The hills on both sides of the pass: steep, rounded, close together. Their form after the photographs, their places are ours."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); wx, wy = x + 40 * (fbm(x, y, .011, 4, 1.) - .5), y + 40 * (fbm(x, y, .011, 4, 6.) - .5); z = 0 * x
    for cx, cy, rad, h in HILLS: d2 = ((wx - cx) / rad) ** 2 + ((wy - cy) / rad) ** 2; z = -smin(-z, -(h * (1.10 * np.exp(-.95 * d2) - .10)), 6.)
    q = 1 - np.abs(2 * fbm(x, y, .020, 5, 3.) - 1); return z + np.clip(z, 0, 30) / 30 * (9 * (q - .75) + 3 * (fbm(x, y, .08, 4, 2.) - .5))
def land(x, y, fine=True):
    x, y = np.asarray(x, float), np.asarray(y, float); s = inside(x, y); top = TOP + hills(x, y) * soft((-x - 9) / 26) + .5 * (fbm(x, y, .10, 3) - .5) * np.clip(np.hypot(x, y) / 5, 0, 1)
    d = np.maximum(-s, 0); fall = 9. * soft(d / 4.5) + np.maximum(d - 4., 0) * .52 + 6 * (fbm(x, y, .035, 5, 5.) - .5) * np.clip(d / 14, 0, 1); z = top - fall; low = 1.6 * fbm(x, y, .012, 3) ; z = -smin(-z, -low, 6.)
    if fine: z = z + blocks(x, y, s)
    return z


def blocks(x, y, s):
    """Old quartzite: beds that lie aslant, broken into blocks by two sets of cracks; every block tilted and sunk a little by itself. s: metres from the edge."""
    from scipy.spatial import cKDTree
    sh = x.shape; X, Y = x.ravel(), y.ravel(); out = 0; calm = np.clip(1 - np.hypot(X, Y + .1) / 2.3, 0, 1) ** .5; edge = np.clip((2.6 - s.ravel()) / 2.6, 0, 1); wild = np.clip(soft((fbm(X, Y, .22, 4, 3.) - .44) / .16) + edge, 0, 1); wx, wy = X + .5 * (fbm(X, Y, .9, 3, 1.) - .5), Y + .5 * (fbm(X, Y, .9, 3, 5.) - .5)
    for cell, high, tilt, seed in ((1.5, .55, .20, 1), (.55, .20, .22, 2), (.20, .055, .20, 3)):
        g = np.random.RandomState(seed); a = .5; c, k = math.cos(a), math.sin(a); n0, n1 = int(46 / cell), int(40 / cell); i, j = np.meshgrid(np.arange(n0), np.arange(n1), indexing='ij'); P = np.stack([(i + g.uniform(-.36, .36, i.shape)) * cell * 1.25 - 28, (j + g.uniform(-.36, .36, i.shape)) * cell * .8 - 12], -1).reshape(-1, 2); U = np.stack([wx * c + wy * k, wy * c - wx * k], 1) * [1, 1] + [2., 0]; d, q = cKDTree(P).query(U, k=2); gap = (d[:, 1] - d[:, 0]) / cell; h = g.rand(len(P)) ** 1.5; t = g.normal(size=(len(P), 2)) * tilt; e = np.clip(U - P[q[:, 0]], -cell, cell); lift = h[q[:, 0]] * high + (e * t[q[:, 0]]).sum(1) - .5 * high * np.exp(-(gap / .07) ** 2) - .12 * high * np.exp(-(gap / .2) ** 2); out = out + lift * (wild if seed < 3 else .35 + .65 * wild) * (1 - .93 * calm)
    out = out + .05 * (fbm(X, Y, 2.2, 5, 6.) - .5) * (1 - .5 * calm); return out.reshape(sh)


def rock_mat():
    """The rock of the pass: bright yellow where it breaks, brown and grey where it has lain in the sun, yellow sand in every hollow."""
    n = Mat('rock'); p = n.node('NewGeometry', out=0); g = n.node('NewGeometry').node; nz = n.node('SeparateXYZ', g.outputs['True Normal']).node.outputs[2]; a, b, c = n.noise(p, .55, 6, .62), n.noise(p, 4.5, 7, .66), n.noise(p, 42., 5, .65); s = n.noise(n.v('MULTIPLY', p, (.6, .6, 9.)), 1.3, 5, .6, .4)
    base = n.mix(n.map(s, .36, .64), '#6f5c42', '#927b56'); base = n.mix(n.map(b, .44, .66, 0, .85), base, '#5a4c3a'); base = n.mix(n.f('MULTIPLY', n.map(a, .46, .62), n.map(c, .35, .6, .3, .9)), base, '#7c7364'); base = n.mix(n.map(n.f('ABSOLUTE', n.f('SUBTRACT', b, .5)), 0, .018, .75, 0), base, '#3d2c1a')
    sand = n.f('MULTIPLY', n.map(nz, .90, .985), n.map(n.f('ADD', n.f('MULTIPLY', a, .6), n.f('MULTIPLY', b, .4)), .40, .54)); base = n.mix(n.map(n.noise(p, 1.7, 5, .7), .60, .70, 0, .7), base, '#b58a38'); base = n.mix(n.f('MULTIPLY', sand, .85), base, n.mix(n.map(c, .4, .7), '#b8913f', '#8f7138')); k = n.node('TexVoronoi', Vector=p, Scale=30.); h = n.f('ADD', n.f('MULTIPLY', b, .10), n.f('ADD', n.f('MULTIPLY', s, .035), n.f('ADD', n.f('MULTIPLY', c, .014), n.f('MULTIPLY', n.map(k, 0, .45, 1, 0), n.f('MULTIPLY', sand, .006)))))
    return n.set(Base_Color=base, Roughness=.94, Specular_IOR_Level=.18, Normal=n.bump(h, 1., 1.))


def rocks(m, fine=.05):
    x, y = np.arange(-24, 9, fine), np.arange(-9, 19, fine); X, Y = np.meshgrid(x, y, indexing='ij'); flat_mesh('rock', np.stack([X, Y, land(X, Y)], -1), OC.grid_faces(len(x), len(y)), m)
    # the hill side and the plain: rings round the rock, each wider than the last
    a = np.linspace(0, 2 * math.pi, 721); r = 6 * (9000 / 6) ** np.linspace(0, 1, 420); R_, T_ = np.meshgrid(r, a, indexing='ij'); X, Y = R_ * np.cos(T_) - 7, R_ * np.sin(T_) + 4; Z = land(X, Y, False); near = (X > -23.8) & (X < 8.6) & (Y > -8.8) & (Y < 18.6); Z = Z - .9 * near - .02; flat_mesh('country', np.stack([X, Y, Z], -1), OC.grid_faces(420, 721), plain_mat())


def plain_mat():
    """Hill side above, fields before the rain below: stubble, ploughed earth, dry grass, banks between them."""
    n = Mat('plain'); p = n.node('NewGeometry', out=0); z = n.node('SeparateXYZ', p).node.outputs[2]; a, b, c = n.noise(p, .004, 5, .6), n.noise(p, .05, 6, .65), n.noise(p, .9, 5, .65); w = n.v('ADD', p, n.v('SCALE', n.noise(p, .006, 2, out=1), 60.)); v = n.N.new('ShaderNodeTexVoronoi'); n.put(n.v('MULTIPLY', w, (1., 1.7, 0.)), v.inputs['Vector']); v.inputs['Scale'].default_value = .011; e = n.N.new('ShaderNodeTexVoronoi'); e.feature = 'DISTANCE_TO_EDGE'; n.put(n.v('MULTIPLY', w, (1., 1.7, 0.)), e.inputs['Vector']); e.inputs['Scale'].default_value = .011; q = n.node('SeparateXYZ', v.outputs['Color']).node.outputs
    f = n.mix(n.map(q[0], .2, .8), '#94804f', '#6f6540'); f = n.mix(n.map(q[1], .70, .74), f, '#6f7440'); f = n.mix(n.map(q[2], .76, .80), f, '#a8935c'); f = n.mix(n.map(b, .4, .7, 0, .6), f, '#66603c'); f = n.mix(n.map(e.outputs[0], .0, .05, .9, 0), f, '#43482a'); hill = n.mix(n.map(b, .38, .62), '#84704a', '#5c5338'); hill = n.mix(n.map(c, .50, .66, 0, .85), hill, '#4b4a2a'); return n.set(Base_Color=n.mix(n.map(z, 4., 14.), f, hill), Roughness=1., Specular_IOR_Level=.1, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', b, 1.2), n.f('MULTIPLY', c, .25)), 1., .8))


def boulders(m, spots, seed=4):
    g = np.random.RandomState(seed)
    for x, y, r in spots:
        u = g.normal(size=(1, 3)); a, b = 60, 40; th, ph = np.meshgrid(np.linspace(0, 2 * math.pi, a), np.linspace(0, math.pi, b), indexing='ij'); d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], -1); q = d.reshape(-1, 3); f = 1.; o = g.uniform(0, 50)
        for _ in range(9): k = g.normal(size=3) * [1, 1, .8]; k /= np.linalg.norm(k); f = np.minimum(f, g.uniform(.62, .9) / np.maximum(q @ k, .05))      # cut off by flat breaks
        f = np.minimum(f, 1.) * (1 + .16 * (speck(q + o, 3.) - .5) + .07 * (speck(q + o, 9.) - .5)); P = q * f[:, None] * r * [1.25, 1., .8]; flat_mesh('boulder', P + [x, y, float(land(x, y)) + .12 * r], OC.grid_faces(a, b), m)


# ------------------------------------------------------------------ far things
class Crowd:
    """Small people, horses and tents of a far camp, all in one mesh: each some dozen faces, coloured by the piece."""
    def __init__(s, seed=1): s.V, s.F, s.C, s.o, s.g = [], [], [], 0, np.random.RandomState(seed)
    def add(s, P, F, c): P = np.asarray(P, float); s.V.append(P); s.F.append(np.asarray(F) + s.o); s.C.append(np.repeat(lin3(c)[None] * s.g.uniform(.8, 1.15), len(P), 0)); s.o += len(P)
    def tube(s, c, r, col, seg=5): s.add(*OA.tube(c, r, seg), col)
    def man(s, x, y, z, a, spear=True, up=0.):
        g = s.g; c = g.choice(['#d8cdb2', '#c9b88f', '#a8402a', '#b98a3a', '#5f6e52', '#8a7a5a', '#e2dac6']); s.tube([(x, y, z + up + q) for q in (.05, .6, 1.05, 1.42, 1.5)], [.17, .20, .15, .20, .08], c); s.tube([(x, y, z + up + q) for q in (1.5, 1.58, 1.70, 1.80)], [.07, .12, .13, .03], g.choice(['#b23a22', '#d9cfb4', '#c98a2c', '#7d7a74', '#3e5a48']))
        if spear: h = g.uniform(2.3, 3.2); s.tube([(x + .3 * math.sin(a), y - .3 * math.cos(a), z + up * .6), (x + .3 * math.sin(a) + .1, y - .3 * math.cos(a), z + up + h)], [.022, .016], '#4a3420', 4)
    def horse(s, x, y, z, a):
        c = s.g.choice(['#5a3018', '#3a2113', '#7a4a26', '#a49c90', '#241812']); C, S = math.cos(a), math.sin(a); q = lambda L: [(x + u * C - v * S, y + u * S + v * C, z + w) for u, v, w in L]; s.tube(q([(-.8, 0, 1.3), (-.6, 0, 1.2), (0, 0, 1.15), (.5, 0, 1.2), (.7, 0, 1.3)]), [.10, .28, .28, .26, .12], c, 6); s.tube(q([(.55, 0, 1.3), (.85, 0, 1.7), (1.0, 0, 1.9), (1.25, 0, 1.55)]), [.20, .12, .10, .05], c); [s.tube(q([(u, v, 1.1), (u, v, .5), (u, v, 0)]), [.09, .045, .05], c, 4) for u in (-.6, .5) for v in (-.14, .14)]; s.tube(q([(-.8, 0, 1.35), (-1.0, 0, .9), (-.98, 0, .4)]), [.04, .07, .02], '#1a100b', 4); s.man(x, y, z, a, s.g.rand() < .7, .62)
    def flag(s, x, y, z, h, c, a=0.): u = np.linspace(0, 1, 7); s.tube([(x, y, z), (x, y, z + h)], [.05, .03], '#4a3420', 4); P = np.concatenate([np.stack([x + (2.4 * u) * math.cos(a), y + 2.4 * u * math.sin(a) + .15 * np.sin(u * 7), z + h - .1 - (.0 if k else 1.5) * (1 - .4 * u) - .5 * u ** 2 * .6], 1) for k in (0, 1)]); s.add(P, [(i, i + 1, i + 8, i + 7) for i in range(6)], c)
    def tent(s, x, y, z, w, l, h, a, c):
        C, S = math.cos(a), math.sin(a); wall = h * .5; q = lambda L: [(x + u * C - v * S, y + u * S + v * C, z + k) for u, v, k in L]; s.add(q([(-l, -w, 0), (l, -w, 0), (l, w, 0), (-l, w, 0), (-l, -w, wall), (l, -w, wall), (l, w, wall), (-l, w, wall)]), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c); e = 1.12; s.add(q([(-l * e, -w * e, wall), (l * e, -w * e, wall), (l * e, w * e, wall), (-l * e, w * e, wall), (-l * .45, 0, h * 1.25), (l * .45, 0, h * 1.25)]), [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5, 5), (3, 0, 4, 4)], c)
    def done(s):
        n = Mat('crowd'); n.set(Base_Color=n.col('c'), Roughness=.9); F = np.concatenate([np.c_[f, f[:, -1:]] if f.shape[1] == 3 else f for f in s.F]); t = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; return flat_mesh('crowd', np.concatenate(s.V), t, n.m, cols=dict(c=np.concatenate(s.C)), smooth=False)


def dust_cards(eye, spots, tint=(.93, .78, .58), glow=.55):
    """Dust that hangs over the marching army: soft banks of it, each a sheet turned to the eye, thin at every edge."""
    for i, (x, y, w, h, much) in enumerate(spots):
        d = np.array([x - eye[0], y - eye[1]]); d /= np.linalg.norm(d); t = np.array([d[1], -d[0]]); n = Mat('dust%d' % i); u = n.attr('at'); q = n.node('SeparateXYZ', u).node.outputs; e = n.f('MULTIPLY', n.f('MULTIPLY', n.map(q[0], 0, .3, kind='SMOOTHSTEP'), n.map(q[0], .7, 1., 1, 0, 'SMOOTHSTEP')), n.map(q[1], .10, 1., 1, 0, 'SMOOTHSTEP')); c = n.noise(n.v('ADD', n.v('MULTIPLY', u, (w / 40., h / 26., 1.)), (i * 3.7, i * 1.9, 0)), 1., 7, .6, .5); a = n.f('MULTIPLY', n.f('MULTIPLY', e, n.map(c, .34, .70, .1, 1.)), much); tr, em = n.node('BsdfTransparent'), n.node('Emission', tint, glow); m = n.N.new('ShaderNodeMixShader'); n.L.new(a, m.inputs[0]); n.L.new(tr, m.inputs[1]); n.L.new(em, m.inputs[2]); n.L.new(m.outputs[0], n.o.inputs[0])
        P = [(x + t[0] * w * (a_ - .5), y + t[1] * w * (a_ - .5), h * b_ - 1) for a_, b_ in ((0, 0), (1, 0), (1, 1), (0, 1))]; o = flat_mesh('dust', P, [(0, 1, 2, 3)], n.m, dict(at=[(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)])); o.visible_shadow = False


class Forest:
    """Many small trees at once: dhok and thorn trees as they stand on the hills before the rain, half bare, olive and brown. Each tree is one small face of a hidden sheet, on which Blender sets the tree."""
    def __init__(s, seed=3, kinds=7):
        s.g = np.random.RandomState(seed); s.P = [[] for _ in range(kinds)]; n = Mat('dhok'); c = n.col('c'); t = n.node('BsdfTranslucent', n.v('SCALE', c, 1.3)); n.set(Base_Color=c, Roughness=.8, Specular_IOR_Level=.15); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .3; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); s.m = n.m; s.k = [s.tree(np.random.RandomState(seed * 10 + k), k) for k in range(kinds)]
    def tree(s, g, k):      # one unit high
        P, F, C, o = [], [], [], 0; pal = [('#5f6638', '#6f7040', '#555a34'), ('#7a6f45', '#6b6640', '#857650'), ('#4d5a30', '#5e6a3a', '#69703e')][k % 3]
        def tube(c, r): nonlocal o; v, f = OA.tube(c, r, 5); P.append(v); F.append(f + o); C.append(np.repeat(lin3('#4a3d30')[None], len(v), 0)); o += len(v)
        tips = []
        for i in range(g.randint(2, 5)):
            a, w = g.uniform(0, 6.28), g.uniform(.10, .32); e = V3(math.cos(a) * w, math.sin(a) * w, g.uniform(.55, .85)); tube([(0, 0, -.05), e * [.35, .35, .45], e], [.030, .020, .008]); tips.append(e)
            for _ in range(4): q = e + g.normal(size=3) * [.16, .16, .10]; tube([e * .8, q], [.010, .004]); tips.append(q)
        n = 1500; T = np.array(tips); c0 = T[g.randint(len(T), size=n)] + g.normal(size=(n, 3)) * [.09, .09, .065]; u = g.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(u, g.normal(size=(n, 3))); v /= np.linalg.norm(v, axis=1, keepdims=True); z = g.uniform(.011, .026, n)[:, None]; L = np.stack([c0 - u * z, c0 - v * z * .6, c0 + u * z, c0 + v * z * .6], 1).reshape(-1, 3); P.append(L); F.append(np.arange(4 * n).reshape(-1, 4) + o); C.append(np.repeat(np.array([lin3(q) for q in pal])[g.randint(3, size=n)] * g.uniform(.6, 1.25, (n, 1)), 4, 0)); return flat_mesh('dhok%d' % k, np.concatenate(P), np.concatenate(F), s.m, cols=dict(c=np.concatenate(C)), smooth=False)
    def add(s, x, y, z, h):
        for i in range(len(x)): s.P[s.g.randint(len(s.P))].append((x[i], y[i], z[i], h[i], s.g.uniform(0, 6.28)))
    def done(s):
        for o, L in zip(s.k, s.P):
            if not L: continue
            x, y, z, h, a = np.array(L).T; V = np.stack([np.stack([x + .5 * h * (c * np.cos(a) - d * np.sin(a)), y + .5 * h * (c * np.sin(a) + d * np.cos(a)), z], 1) for c, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1).reshape(-1, 3); p = flat_mesh('grove', V, np.arange(len(V)).reshape(-1, 4), s.m); o.parent = p; p.instance_type = 'FACES'; p.use_instance_faces_scale = True; p.instance_faces_scale = 1.; p.show_instancer_for_render = p.show_instancer_for_viewport = False


def river(P, wide=34.):
    c = spline(P, 14); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); k = np.stack([-d[:, 1], d[:, 0]], 1); w = wide * (.7 + .5 * speck(np.c_[c, 0 * c[:, :1]], .006))[:, None]; V = np.concatenate([np.c_[c - k * w / 2, 0 * c[:, :1] + 3.0], np.c_[c + k * w / 2, 0 * c[:, :1] + 3.0]]); m = len(c); n = Mat('water'); p = n.node('NewGeometry', out=0); n.set(Base_Color='#4f5a48', Roughness=.12, Normal=n.bump(n.noise(n.v('MULTIPLY', p, (.3, 1., 1.)), .5, 4), .08, 1.)); flat_mesh('river', V, [(i, i + 1, i + m + 1, i + m) for i in range(m - 1)], n.m)


# ------------------------------------------------------------------ Haldighati, first picture
SUN = (40., 13.)      # early morning. He looks east-south-east here (ours; nobody tells which way he stood), so the sun of June stands to his left
CAMS = dict(a=((4.6, -6.7, 1.70), (.75, .3, 2.05), 46, 8.0), b=((-6.2, -5.4, 3.1), (2.3, 2.0, 1.95), 38, 8.2), c=((7.4, -3.5, 1.05), (-.2, .55, 1.72), 50, 7.9))      # eye, aim, lens, focus: heights over the rock at the origin


HERO = 4
HANDS = {-1: ((.46, -.33, 1.06), (.05, -.02, 1)), 1: ((.38, .05, 1.02), (.2, .55, .8))}
def hero_body(h, z0, M):
    """Head, arms and armour of portrait.py on the seat of rider h; of his own body only skirt, legs and feet stay. The lance goes through his fist."""
    import portrait
    m = h.man; keep = []
    for (n, V_, F, W_, q, c), k in zip(m.parts, m.skins):
        top = {'body': .60, 'coat_': .995, 'legs': .99}.get(n)
        if top: keep.append(((n, V_, F[V_[F][:, :, 2].max(1) < top], W_, q, c), k))
    m.parts, m.skins = [a for a, _ in keep], [b for _, b in keep]; b = portrait.Bust('pratap', M=move((-.02, 0, 1.545 - .905 * m.size + z0)) @ about((0, 0, .95), rot('y', -1)), turn=-14, nod=1, tilt=0, gaze=(1, -.10, -.05), hands=HANDS, detail=int(os.environ.get('FINE', 1))); T = OA.Things(); OA.spear(T, 'l', 3.05, None, 1.35)
    for q, V_ in zip(T.static(), T.at({'l': b.fist[-1]})): flat_mesh('lance', V_, q['F'], M[q['mat']], dict(rest=q['rest']), dict(c=q['col']))
def haldighati_1(v='c'):
    """Early morning on the rock above the pass. Maharana Pratap looks over the plain at the camp of Man Singh; behind him wait his riders and the Afghans of Hakim Khan Sur."""
    import bpy
    z0 = float(land(0., 0.)); OF.H = W * 36 // 41 if v == 'c' else W * 9 // 16; eye, aim, lens, foc = CAMS[v]; eye, aim = V3(*eye) + [0, 0, z0], V3(*aim) + [0, 0, z0]; s, cam = scene(sun=SUN, exposure=float(os.environ.get('EXPOSURE', -.55)), clouds=1.4, cloudseed=9., power=26.); cam.data.lens = lens; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.; cam.data.dof.focus_distance = foc; from mathutils import Matrix; cam.matrix_world = Matrix(look(eye, aim).tolist())
    OF.height = LA.height = lambda x, y: land(x, y); M = LA.stuffs(); m = rock_mat(); rocks(m, float(os.environ.get('STEP', .06))); boulders(m, [(2.6, 2.6, .55), (-1.9, -3.2, .40), (3.0, -2.6, .34), (-6.5, -2.8, .7), (-3.2, 5.3, .75), (1.2, 3.9, .35), (-9.5, 7., 1.1), (-12, -3.5, 1.3)])
    # the Maharana (his head, coat and armour come from portrait.py when it is there)
    P = Party(M); h = Waiting(HERO, coat=('#8d929b', '#33353b'), neck=5, head=-6, turn=-5, look=-8, cell=.011, fine=.008, lance=False); white, red = lin3('#d9d2c2'), lin3('#9c2318'); h.man.parts = [(n, V_, F, W_, q, c * (red if n in ('turban', 'tail', 'sash0', 'sash1') else white) / c.mean(0) if n in ('turban', 'tail', 'sash0', 'sash1', 'coat_', 'tunic', 'legs') else c) for n, V_, F, W_, q, c in h.man.parts]; hero_body(h, z0, M); dapple(h.p[0]); i = P.add(h, 'hero'); P.set(i, 0, 0, z0, first=True)
    g = np.random.RandomState(12); ids = [P.add(Waiting(sd, neck=g.uniform(-4, 5), turn=g.uniform(-12, 12), look=g.uniform(-15, 15), lance=sd % 4 != 1, cell=.018), 'rider%d' % sd) for sd in (0, 1, 2, 5, 6, 7)]; used = set()
    for x, y, k in ((-3.3, 1.5, 0), (-4.4, -1.6, 1), (-5.6, 3.2, 2), (-6.6, .4, 3), (-7.4, -2.2, 4), (-8.0, 5.2, 5), (-8.9, 2.3, 1), (-9.6, -.4, 2), (-10.8, 4.2, 0), (-11.6, 1.2, 4), (-12.4, 6.9, 3), (-13.0, -2.2, 5), (-14.2, 3.6, 2), (-15.6, .8, 0), (-16.4, 5.8, 1), (-17.9, 2.6, 5)): P.set(ids[k], x, y, float(land(x, y)) - .02, g.uniform(-14, 14), g.uniform(.96, 1.04), first=k not in used); used.add(k)
    # the sun flag of Mewar behind him
    art = sun_flag(os.path.join(tempfile.mkdtemp(), 'sun.png'), (2.3, 1.5)); f = Flag(foot=(-3.75, 2.35, float(land(-3.75, 2.35))), top=4.5, long=2.3, high=1.5, wind=OC.Wind((-4.6, 1.6, 0), .4, 2), seed=4, nu=61, nv=39); f.run(1, 3.); b = Banner(f, art); b.to(0); b.o.o.data.materials[0] = LA.flag_plain('mewarflag', '#8e2a20', '#b98328')
    # dry grass in the cracks, thorn trees on the slopes
    spots = []
    while len(spots) < 520:
        x, y = g.uniform(-16, 5), g.uniform(-6, 9)
        if math.hypot(x, y) > 1. and inside(x, y) > -1.5 and speck(np.array([[x, y, 3.]]), .8)[0] > .52: spots.append((x, y, g.uniform(.6, 1.2)))
    Grass(spots, OF.WIND, tall=.30).to(0); G = LA.Grove(); [G.put('khejri' if g.rand() < .7 else 'neem', x, y, g.uniform(.7, 1.2), g.uniform(0, 6), g.randint(9)) for x, y in [(-19, 9), (-24, 3), (-27, 12), (-22, -6), (-31, 6), (-17, 15)] + [(x, y) for x, y in zip(g.uniform(-110, -26, 70), g.uniform(-60, 70, 70)) if abs(y - 2) > 5 + .06 * abs(x)]]; [G.put('bush', *(lambda q: (q[0], q[1]))((g.uniform(-80, -20), g.uniform(-40, 46))), g.uniform(1, 2.2), g.uniform(0, 6), g.randint(9)) for _ in range(90)]
    T = Forest(); n_ = 26000; u, w_ = -g.uniform(100, 1500, n_), g.uniform(-1, 1, n_); w_ = w_ * (70 - .55 * u); z = land(u, w_, False); ok = g.rand(n_) < soft((fbm(u, w_, .03, 4, 8.) - .34) / .22) * .9 * np.clip(-u / 500 + .35, 0, 1); T.add(u[ok], w_[ok], z[ok] - .3, g.uniform(3.5, 8., ok.sum())); T.done(); print('far trees', ok.sum())
    if v == 'c': LA.haze(SUN, far=1500., low=150., deep=9., strength=.34, eye=float(eye[2]), clear=9.); return s      # the plain lies behind the eye
    for _ in range(300): r, a = g.uniform(260, 1700), g.uniform(-.7, 2.6); G.put(('neem', 'khejri')[g.randint(2)], r * math.cos(a), r * math.sin(a), g.uniform(.9, 1.5), g.uniform(0, 6), g.randint(9))
    # the plain: the Banas, the camp of Man Singh, his army drawn up in blocks
    river([(1500, -300), (1050, 180), (760, 520), (420, 760), (60, 860), (-320, 1040), (-900, 1180), (-1700, 1500)]); C = Crowd(3)
    for _ in range(190):
        r, a = g.uniform(560, 760), g.uniform(.35, 2.1); x, y = r * math.cos(a), r * math.sin(a); big = g.rand() < .1; C.tent(x, y, float(land(x, y, False)), *((4.5, 8, 6) if big else (2.2, 3.2, 3.4)), g.uniform(0, 3), g.choice(['#e4dcc8', '#d9cda9', '#cfc4a8'] if not big else ['#a8402a', '#e8e0cc', '#c9973f']))
        if big: C.flag(x + 6, y, 0, 13, '#3f6b45')
    for bx, by, n, m_, kind in ((-190, 400, 30, 5, 'm'), (-130, 480, 26, 4, 'h'), (330, 250, 26, 5, 'h'), (240, 340, 34, 6, 'm'), (150, 400, 26, 5, 'h'), (50, 430, 34, 6, 'm'), (-60, 440, 24, 5, 'h'), (290, 400, 30, 5, 'm'), (110, 480, 30, 5, 'm')):
        a = math.atan2(by, bx); t = np.array((-math.sin(a), math.cos(a))); o = np.array((math.cos(a), math.sin(a)))
        for i in range(n):
            for j in range(m_): p = np.array((bx, by)) + t * (i - n / 2) * (2.6 if kind == 'h' else 1.7) + o * j * (4.5 if kind == 'h' else 2.4) + g.normal(size=2) * .35; z = float(land(*p, False)); (C.horse if kind == 'h' else C.man)(p[0], p[1], z, a + math.pi)
        for i in (-.3, .1, .4): p = np.array((bx, by)) + t * i * n * 2; C.flag(p[0], p[1], 0, 7.5, g.choice(['#3f6b45', '#4f7a4a', '#c9a24a']))
    C.done(); dust_cards(eye, [(330, 300, 260, 30, .75), (180, 420, 300, 34, .7), (0, 470, 300, 30, .65), (420, 420, 380, 46, .6), (60, 620, 520, 50, .5)])
    LA.ridge(2300., 620., 150., -3400, 2600, 8, n=(620, 90)); LA.ridge(3900., 900., 330., -5200, 3600, 5, n=(520, 80)); LA.ridge(6400., 1300., 620., -7000, 6000, 11, n=(420, 70)); LA.haze(SUN, far=2600., low=700., deep=16., strength=.32, eye=float(eye[2]), clear=20.)
    return s


# ------------------------------------------------------------------
def shot(name, v):
    import bpy
    s = globals()[name](v); f = os.path.join(OUTDIR, '%s_%s' % (name, v)); t = os.environ.get('TILE'); r = s.render; r.use_persistent_data = False
    if os.environ.get('SKETCH'):
        import sketch
        bpy.context.view_layer.update(); D = sketch.gather(); z0 = float(land(0., 0.)); up = V3(0, 0, z0)
        for q in A_[3:] or [v]: e, a, l, _ = CAMS[q]; sketch.scene(os.environ['SKETCH'].replace('@', q), cam=look(V3(*e) + up, V3(*a) + up), lens=l, sun=SUN, W=W, H=OF.H, far=1500., data=D, aim=(0, 0, z0 + 1.5))
        return
    if t: g_, i = t.split(':'); a, b = map(int, g_.split('x')); i = int(i); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (i % a) / a, (i % a + 1) / a, (i // a) / b, (i // a + 1) / b; f += '_%s-%d' % (g_, i)
    f += '.png'; r.filepath = f + '.part.png'; shoot(f); import resource; print('picture', f, 'memory, MB:', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)


if __name__ == '__main__': shot(A_[1], A_[2] if len(A_) > 2 else 'a')
