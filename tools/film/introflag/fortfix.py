"""Shot 4 of the opening film: a hill fort in the night rain. Riders climb the paved ramp, torches fight the wind, and a flash of lightning shows the whole hill.

    CAST=<dir> python3 tools/blender/opening_fort.py move                    works out manes and flag once (tools/film/fort.npz)
    CAST=<dir> W=1280 SAMPLES=28 python3 tools/blender/opening_fort.py draw <out> 0-5      pictures <out>/fort/0000.png ... (144 in all)

Built like the ramps and gates of Rajasthan and the Deccan: slabs of granite, a low wall towards the hill, a gate between two round towers. The great fort above is the one of city.py.
"""
import sys, os, math
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../blender')); HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
ARG = sys.argv[1:]; sys.argv = ['opening_film', 'draw', ARG[1] if len(ARG) > 1 else '.', 'fort', ARG[2] if len(ARG) > 2 else '0']
from opening_film import *
from opening_people import grid, closed
SECONDS, SLOPE = 6., R(6.5); TAN = math.tan(SLOPE); TILT = rot('y', -math.degrees(SLOPE)); STRIKE = 4.0
GATE = 45.                                                     # where the gate stands on the ramp
RIDERS = [(2, -9.3, .9, 0., 'torch'), (0, -13.2, 2.3, .13, None), (4, -17.2, -.1, .31, 'torch'), (1, -22.5, 1.7, .22, 'flag'), (3, 8.5, 1.2, .05, 'torch'), (5, 14., -.7, .4, None)]      # seed, start, side, moment of the stride, what they carry
HILL, TURN = V3(232., 94., 9.), math.radians(-68.)             # the great fort: its middle, and how it is turned towards the eye


def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def noisy(x, y, s, seed=0, oct=4):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); p = np.stack([x.ravel() / s + 17.3 * seed, y.ravel() / s - 9.1 * seed, np.full(x.size, seed * 3.7)], 1); o = np.zeros(x.size); a = .5
    for _ in range(oct): o += a * (speck(p, 1.) * 2 - 1); p = p * 2.03 + 5.1; a *= .55
    return o.reshape(x.shape)


def blocks(u, v, w, h, seed, gap=.02, ragged=.35):
    """A wall of squared stones, no two alike: for every point (u along, v up) how far it lies from the nearest joint, and three chance numbers of its stone."""
    g = np.random.RandomState(seed); r0 = np.cumsum(h * g.uniform(.72, 1.3, 400)); r0 -= r0[150]; v = v + .012 * np.sin(u * 1.7 + seed); r = np.clip(np.searchsorted(r0, v) - 1, 0, 398); off = g.rand(400); J = g.uniform(-ragged, ragged, (400, 512)) * w; k = np.floor(u / w + off[r]).astype(int); at = lambda k: (k - off[r]) * w + J[r, k & 511]
    k = np.where(u < at(k), k - 1, k); k = np.where(u >= at(k + 1), k + 1, k); d = np.minimum(np.minimum(u - at(k), at(k + 1) - u), np.minimum(v - r0[r], r0[r + 1] - v)) - gap / 2; A = g.rand(400, 512, 3); return d, A[r, k & 511]


GRANITE = [lin(c) for c in ('#6e6660', '#7d7268', '#5f5a58', '#86776a', '#74695f')]
def stone_col(A): return np.array(GRANITE)[(A[..., 0] * 4.999).astype(int)] * (.72 + .5 * A[..., 1:2])


def wet_stone(name, joints=False):
    """Granite in the rain: dark, with water running down in threads; where water stands it is a mirror pocked by drops."""
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); w = n.attr('water', False); dry = n.f('SUBTRACT', 1., w); f = n.noise(p, 5., 7, .66); g = n.noise(p, 38., 4, .6); run = n.noise(n.v('MULTIPLY', p, (5.5, 5.5, .35)), 1., 4, .6); t = n.node('Value'); t.node.name = 'time'; drops = n.noise(n.v('ADD', n.v('SCALE', p, 26.), n.node('CombineXYZ', t, n.f('MULTIPLY', t, 1.7), n.f('MULTIPLY', t, 2.3))), 1., 2, .5)
    h = n.f('ADD', n.f('MULTIPLY', f, .018), n.f('MULTIPLY', g, .0045)); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .3, .7, .55, 1.15), n.map(g, .3, .7, .82, 1.12)))
    if joints:
        b = n.node('TexBrick', n.v('ADD', n.attr('at'), n.v('SCALE', n.noise(p, .8, 3, out=1), .10))); q = b.node; [n.put(v, q.inputs[k]) for k, v in dict(Color1=(.0, .0, .0), Color2=(1., 1., 1.), Mortar=(.5, .5, .5), Scale=1.).items()]; q.inputs['Brick Width'].default_value = .82; q.inputs['Row Height'].default_value = .40; q.inputs['Mortar Size'].default_value = .016; q.inputs['Mortar Smooth'].default_value = .5
        h = n.f('SUBTRACT', h, n.f('MULTIPLY', q.outputs[1], .05)); base = n.mix(n.f('MULTIPLY', q.outputs[1], .75), n.v('SCALE', base, n.map(n.node('RGBToBW', b), 0, 1, .72, 1.22)), '#0d0b0a')
    base = n.mix(n.map(run, .50, .68, 0, .55), base, '#15120f'); base = n.mix(w, base, '#0c0b0a'); rough = n.f('ADD', n.f('MULTIPLY', dry, n.map(n.f('ADD', f, n.f('MULTIPLY', run, .6)), .6, 1.0, .20, .52)), .03)
    h = n.f('ADD', n.f('MULTIPLY', h, dry), n.f('MULTIPLY', n.f('MULTIPLY', drops, w), .0016)); return n.set(Base_Color=base, Roughness=rough, Specular_IOR_Level=.6, Normal=n.bump(h, 1., 1.))


def sheet(name, P, C, m, water=None, flip=False):
    ny, nx = P.shape[:2]; i = np.arange(ny * nx).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); return flat_mesh(name, P, F[:, ::-1] if flip else F, m, dict(water=np.zeros(ny * nx) if water is None else water.ravel()), dict(c=C.reshape(-1, 3)))


def far_steps(x0, x1, eye=-3., fine=.02, grow=.0035):
    x = [x0]
    while x[-1] < x1: x.append(x[-1] + fine + grow * abs(x[-1] - eye))
    return np.array(x)


def paving(m):
    x = far_steps(-9., GATE + 5, fine=.016, grow=.0028); y = np.arange(-4.3, 4.31, .021); X, Y = np.meshgrid(x, y); d, A = blocks(Y + 50, X + 20 + .05 * np.sin(Y * 1.1), .62, .42, 3, .018); top = 1 - np.exp(-np.maximum(d, 0) / .016); big, mid = noisy(X, Y, 3.2, 5, 3), noisy(X, Y, .35, 6, 3); z = -.045 + .045 * top + .022 * (A[..., 2] - .5) + .014 * mid + .030 * big - .030 * np.exp(-((np.abs(Y - .4) - .9) / .38) ** 2)
    level = -.030 + .030 * noisy(X, Y, 2.1, 9, 2) + .012 * sm(2.6, 4.2, np.abs(Y)); wet = sm(-.002, .004, level - z); c = stone_col(A) * (.30 + .70 * top[..., None]) * (1 + .5 * mid[..., None]); return sheet('paving', np.stack([X, Y, X * TAN + np.maximum(z, level)], -1), np.clip(c, 0, 1), m, water=wet)


def low_wall(m, y0, side, high, thick, seed, x1=GATE - 3.):
    """A wall along the ramp: near face and worn coping. side: +1 left, -1 right."""
    x = far_steps(-9., x1, fine=.018, grow=.0035); v = np.arange(0, high, .022); X, Z = np.meshgrid(x, v); d, A = blocks(X, Z + .03 * np.sin(X * .9), .66, .33, seed, .02); q = 1 - np.exp(-np.maximum(d, 0) / .022); m_ = noisy(X, Z, .3, seed, 3); out = .055 * q + .045 * (A[..., 2] - .5) + .03 * m_; c = stone_col(A) * (.25 + .75 * q[..., None]) * (1 + .5 * m_[..., None]) * (.72 + .28 * sm(0, .5, Z))[..., None]
    sheet('wall', np.stack([X, y0 - side * out, X * TAN + Z - .04], -1), np.clip(c, 0, 1), m, flip=side < 0); w = np.linspace(0, 1, 26); X, U = np.meshgrid(x, w); d, A = blocks(X, U * thick, .95, 5., seed + 1, .025); q = 1 - np.exp(-np.maximum(d, 0) / .03); a = np.sin(math.pi * U).clip(0); zt = high + (.02 + .13 * a ** .55) * (.55 + .45 * q) + .05 * (A[..., 2] - .5) * a + .02 * noisy(X, U * thick, .25, seed + 2, 3)
    sheet('coping', np.stack([X, y0 - side * .10 + side * U * (thick + .16), X * TAN + zt - .06], -1), np.clip(stone_col(A) * (.35 + .65 * q[..., None]), 0, 1), m, flip=side > 0)


def gate(m):
    """Two round towers that lean back, the arch between them, two hanging balconies, battlements with pointed merlons."""
    cell = .085; z0 = GATE * TAN - 1.; ax, P = grid((GATE - 6.5, -15.5, 0.), (GATE + 6., 15.5, 19.), cell); X, Y, Z = P[0] - GATE, P[1], P[2]; Hw, Ht = 13.2, 15.0; f = 9.; lean = 4.9 - .055 * Z
    for sy in (1, -1):
        r = np.hypot(X, Y - sy * 9.2); t = np.maximum(np.maximum(r - lean, Z - Ht), -np.maximum(r - lean + .7, Ht - 1.6 - Z)); t = np.minimum(t, np.maximum(np.abs(r - lean) - .16, np.abs(Z - (Ht - 1.9)) - .14)); u = (np.arctan2(Y - sy * 9.2, X) / (2 * math.pi) * 18) % 1 - .5
        mer = np.maximum(np.maximum(np.abs(r - (4.9 - .055 * Ht) + .35) - .34, np.abs(u) * 2 * math.pi * 4. / 18 - .50 * np.clip((Ht + 1.35 - Z) / .75, 0, 1)), np.maximum(Ht - .2 - Z, Z - Ht - 1.35)); f = np.minimum(f, np.minimum(t, mer))
    box = lambda x, y, z, a, b, c: np.maximum(np.maximum(np.abs(x) - a, np.abs(y) - b), np.abs(z) - c); hw, spring = 2.35, 5.3; arch = lambda w: np.where(Z < spring, np.abs(Y) - w, np.hypot(np.abs(Y) + w * .62, Z - spring) - w * 1.62)      # a pointed arch drawn from two circles
    body = np.maximum(box(X - .6, Y, Z - Hw / 2, 2.6, 6., Hw / 2), -box(X - 1.1, Y, Z - Hw, 2.4, 9, 1.4)); frame = np.maximum(box(X + 2.25, Y, Z - 5., .35, 4., 5.6), -np.maximum(arch(hw + .45), X + 1.95)); body = np.maximum(np.minimum(body, frame), -arch(hw)); u = ((Y + 40) / 1.55) % 1 - .5
    mer = np.maximum(np.maximum(np.abs(X + 1.65) - .33, np.abs(u) * 1.55 - .52 * np.clip((Hw + 1.4 - Z) / .8, 0, 1)), np.maximum(np.maximum(Hw - .2 - Z, Z - Hw - 1.4), np.abs(Y) - 5.)); f = np.minimum(f, np.minimum(body, mer))
    for sy in (1, -1): b = np.abs(Y - sy * 3.1); bal = np.maximum(np.maximum(np.maximum(np.abs(X + 3.1) - .75, b - 1.0), np.abs(Z - 9.6) - 1.5), -np.maximum(np.maximum(np.abs(X + 3.2) - .6, b - .82), np.abs(Z - 9.9) - .75)); f = np.minimum(f, np.minimum(bal, np.hypot(np.hypot(X + 3.1, Y - sy * 3.1) * .8, (Z - 11.1) * 1.1) - .85))
    V, F = nets(closed(np.array(np.broadcast_to(f, [len(a) for a in ax]), np.float32)), np.array([a[0] for a in ax]), cell); x, y, z = V.T; r = np.arctan2(y - np.sign(y) * 9.2, -(x - GATE)); u = np.where(np.abs(y) > 5.6, r * 4.6 + 40, np.where(np.abs(x - GATE + 2.) > 1.2, x, y)); c = np.array(GRANITE)[3] * np.array((1.10, .92, .78)) * (.75 + .5 * speck(V, .35))[:, None]
    return flat_mesh('gate', V + [0, 0, z0], F, m, dict(at=np.stack([u, z, 0 * u], 1), water=0 * u), dict(c=c))


def doors(m):
    """The leaves of the gate stand open: iron bands and spikes against elephants."""
    n = Mat('leaf'); p = n.node('NewGeometry', out=0); g = n.noise(n.v('MULTIPLY', p, (9., 9., .8)), 1., 5); n.set(Base_Color=n.mix(g, '#1f130b', '#4a3220'), Roughness=.45, Normal=n.bump(g, .02)); V, F = [], []; z0 = GATE * TAN
    def bx(c, h): k = len(V) * 8; V.append(np.array([(a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]) * h + c); F.extend([[q + k for q in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))])
    for sy in (1, -1): bx(V3(GATE + 1.6, sy * 2.22, z0 + 3.), V3(1.15, .07, 3.2)); [bx(V3(GATE + 1.6, sy * 2.12, z0 + q), V3(1.15, .05, .10)) for q in (.6, 1.9, 3.2, 4.5, 5.7)]; [bx(V3(GATE + .7 + .45 * a, sy * 2.05, z0 + 1.2 + 1.3 * b), V3(.035, .10, .035)) for a in range(5) for b in range(4)]
    bx(V3(GATE + 21, 0, z0 + 5.), V3(1., 11., 7.)); bx(V3(GATE + 12, 11., z0 + 5.), V3(9., 1., 7.)); bx(V3(GATE + 12, -11., z0 + 5.), V3(9., 1., 7.)); return flat_mesh('doors', np.concatenate(V[:-3]), F[:-18], n.m, smooth=False), flat_mesh('yard', np.concatenate(V[-3:]), np.array(F[:18]), m, dict(at=np.concatenate(V[-3:])[:, [1, 2, 0]], water=np.zeros(24)), dict(c=np.repeat(np.array(GRANITE)[3][None], 24, 0)), smooth=False)      # and the walls of the yard behind


def native(x, y): c, s = math.cos(TURN), math.sin(TURN); X, Y = np.asarray(x) - HILL[0], np.asarray(y) - HILL[1]; return X * c + Y * s, -X * s + Y * c
def edge(a): a = np.asarray(a, float); return .47 + .030 * np.sin(3 * a + 1.) + .022 * np.sin(7 * a + 2.) + .012 * np.sin(17 * a)
def mount(x, y, detail=False):
    """The hill of the great fort in its own directions, metres above its foot."""
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.hypot(x / 1.12, y / .95) / 175.; c = edge(np.arctan2(y, x)); return (39 + 5 * noisy(x, y, 48, 8)) * sm(1.25, .52, q) ** 1.15 + 25 * sm(c + .045, c, q) + 1.4 * noisy(x, y, 17, 23) * sm(1.1, .9, q) * sm(c, c + .08, q)


def land():
    """The slope beside the ramp, the drop on the other side, the hill behind."""
    r = np.geomspace(3., 900., 330); a = np.linspace(R(-75), R(100), 520); A, R_ = np.meshgrid(a, r); X, Y = -3 + R_ * np.cos(A), -2.4 + R_ * np.sin(A); z = np.where(X < GATE, X * TAN, GATE * TAN + (X - GATE) * .035) + sm(4.6, 12, Y) * (1.25 + .26 * np.clip(Y - 4.6, 0, 26)) * sm(170, 40, X) - .55 * np.clip(-Y - 5.2 - 13. * sm(26, 38, X), 0, 70) - .6 * sm(5.2, 4.4, np.abs(Y))
    z = z + mount(*native(X, Y)) * sm(30, 110, X) + (1.5 * noisy(X, Y, 11, 31) + .5 * noisy(X, Y, 2.6, 32)) * sm(5., 9., np.abs(Y)); n = Mat('scrub'); p = n.node('NewGeometry', out=0); f, g = n.noise(p, .5, 7, .65), n.noise(p, 6., 5, .65); up = n.node('SeparateXYZ', n.node('NewGeometry', out=1), out=2); c = n.mix(n.map(up, .62, .86), '#5c5148', n.mix(n.map(f, .40, .60), '#3c3a22', '#54452f'))
    return sheet('land', np.stack([X, Y, z], -1), np.ones(X.shape + (3,)), n.set(Base_Color=n.v('SCALE', c, n.map(g, .3, .7, .6, 1.2)), Roughness=n.map(g, .3, .7, .35, .75), Normal=n.bump(g, .12, 1.)))


FROZEN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'film', 'greatfort.blend')      # the great fort as city.py built it on 25 Dec, kept so that later changes there never touch the film
def freeze():
    """Builds the great fort with city.py and lays it away as finished shapes."""
    import bpy, city as TOWN
    bpy.ops.wm.read_factory_settings(use_empty=True); real = TOWN.dwelling; TOWN.dwelling = lambda *a, **k: real(*a, **{**k, 'crown': 0})      # palace roofs without halls: nothing that could be taken for a temple
    pile = TOWN.Pile(); TOWN.fort(pile, mount, (0., 0.), 175., edge, 3, .9); TOWN.dwelling = real; pile.done('fort', TOWN.materials(True)); TOWN.rock(mount, (0., 0.), 175., edge, noisy, sm, 1.); L = set(bpy.data.objects)
    for o in L:
        if len(o.data.polygons) > 150000: m = o.modifiers.new('fewer', 'DECIMATE'); m.ratio = .17; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='fewer')      # seen from 240 m
    print(len(L), 'shapes', sum(len(o.data.polygons) for o in L if o.type == 'MESH'), 'faces', {o.type for o in L}); bpy.data.libraries.write(FROZEN, L, compress=True); print(os.path.getsize(FROZEN) // 1000, 'kB')
def great_fort():
    import bpy
    from mathutils import Matrix
    M = Matrix.Translation(HILL) @ Matrix.Rotation(TURN, 4, 'Z')
    with bpy.data.libraries.load(FROZEN) as (a, b): b.objects = a.objects
    for o in b.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in b.objects: o.matrix_world = M @ o.matrix_world


# ------------------------------------------------------------------ fire, rain, lightning
def gust(t, k=0): return .75 + .38 * math.sin(1.9 * t + k) + .27 * math.sin(4.3 * t + 2.1 * k + 1) + .16 * math.sin(9.1 * t + 3.3 * k)
class Flame:
    """Burning oil in the wind: hot gas leaves the head of the torch, rises, is torn away by the gusts and cools. Every picture follows from the time alone."""
    RATE, LIFE = 1500., .46
    def __init__(s, place, seed, k=1.):
        import bpy
        s.place, s.seed, s.k, s.ob = place, seed, k, None; g = np.random.RandomState(600 + seed); s.G = g.normal(size=(4096, 3)); s.K = g.normal(size=(10, 3)); s.K *= (2 * math.pi / np.repeat((.42, .21, .10), (3, 4, 3)) / np.linalg.norm(s.K, axis=1))[:, None]; s.A = np.cross(s.K, g.normal(size=(10, 3))); s.A *= (np.repeat((.5, .42, .30), (3, 4, 3)) / np.linalg.norm(s.A, axis=1))[:, None]; s.ph = g.uniform(0, 6.28, 10)
        l = bpy.data.lights.new('fire', 'POINT'); l.energy = 100; l.color = (1., .50, .19); l.shadow_soft_size = .07 * k; s.l = bpy.data.objects.new('fire', l); bpy.context.scene.collection.objects.link(s.l)
        if 'flame' not in bpy.data.materials:
            n = Mat('flame'); a = n.node('Attribute', attribute_name='density', out=2); e = n.node('Emission', n.mix(n.map(a, .30, 1.4), n.mix(n.map(a, .03, .35), (.80, .13, .006), (1., .30, .022)), (1., .52, .10)), n.f('MULTIPLY', n.f('POWER', n.map(a, 0, 1.6), 1.7), 150.)); n.L.new(e, n.o.inputs['Volume']); [n.L.remove(q) for q in list(n.o.inputs[0].links)]
        s.m = bpy.data.materials['flame']
    def to(s, t, path, power=1.):
        import bpy
        from scipy.ndimage import gaussian_filter
        bpy.utils.expose_bundled_modules(); import openvdb as vdb
        i = math.floor(t * s.RATE) - np.arange(int(s.LIFE * s.RATE)); age = t - i / s.RATE; G = s.G[i & 4095]; q = np.linspace(0, 1, 9); B = np.array([s.place(t - s.LIFE * a) for a in q]); b = np.stack([np.interp(age / s.LIFE, q, B[:, c]) for c in range(3)], 1); b = B[0] + (b - B[0]) * .30; w = np.interp(t - age, *(lambda q: (q, [gust(x, s.seed) for x in q]))(np.linspace(t - s.LIFE - .01, t + .01, 60)))
        blow = np.stack([-1.5 * w, -1.9 * w, 0 * w], 1) * (age - .11 * (1 - np.exp(-age / .11)))[:, None]; p = b + G * [.035, .035, .03] * s.k + blow + np.stack([0 * age, 0 * age, 1.15 * age * s.k - .5 * age ** 2], 1); c = np.sin((p - B[0]) @ s.K.T / s.k + s.ph - 7. * age[:, None] + 5. * t) @ s.A; p = p + c * (age * .75)[:, None]; heat = (1 - age / s.LIFE) ** 1.5 * np.minimum(age / .02, 1) * (.75 + .25 * w)
        cell = .013 * s.k; lo = p.min(0) - .15 * s.k; m = np.minimum(np.ceil((p.max(0) + .15 * s.k - lo) / cell).astype(int), 160); D = np.zeros(m, np.float32)
        for a, z in ((0, .06), (.06, .16), (.16, .30), (.30, 9)): k = (age >= a) & (age < z); j = np.clip(((p[k] - lo) / cell).astype(int), 0, m - 1); H_ = np.zeros(m, np.float32); np.add.at(H_, tuple(j.T), heat[k]); D += gaussian_filter(H_, (.018 + .040 * age[k].mean() / s.LIFE) * s.k / cell)
        D *= (1.35 + .25 * w[:180].mean()) / np.quantile(D[D > .02 * D.max()], .97); D[D < .012] = 0; v = vdb.FloatGrid(); v.copyFromArray(D); v.name = 'density'; v.gridClass = vdb.GridClass.FOG_VOLUME; v.transform = vdb.createLinearTransform(cell); v.transform.postTranslate(tuple(float(x) for x in lo + cell / 2)); vdb.write(path, grids=[v])
        if s.ob: q = s.ob.data; bpy.data.objects.remove(s.ob); bpy.data.volumes.remove(q)
        q = bpy.data.volumes.new('flame'); q.filepath = path; q.materials.append(s.m); s.ob = bpy.data.objects.new('flame', q); bpy.context.scene.collection.objects.link(s.ob); s.ob.visible_diffuse = s.ob.visible_shadow = s.ob.visible_volume_scatter = False
        s.l.location = (p * heat[:, None]).sum(0) / heat.sum(); s.l.data.energy = 210 * s.k ** 2 * power * (.62 + .30 * w[:180].mean() + .10 * math.sin(31 * t + s.seed) + .06 * math.sin(53 * t + 2 * s.seed))


class Rain:
    """Drops as the shutter sees them: short threads, slanting in the wind. And where they strike the stones, small crowns."""
    BOX, FALL = ((-4.5, -9., -.5), (30., 11., 13.)), V3(-1.9, -2.5, -8.8)
    def __init__(s, n=30000, hits=2600):
        g = np.random.RandomState(8); s.P = g.rand(n, 3) ** [1.35, 1, 1]; s.v = s.FALL * g.uniform(.86, 1.12, (n, 1)) + g.normal(size=(n, 3)) * [.14, .14, 0]; s.w = .0011 * g.gamma(5., .2, n); m = Mat('rain'); a = m.node('BsdfTransparent'); q = m.node('MixShader', .5, m.node('BsdfTranslucent', (.85, .92, 1.)), m.node('BsdfDiffuse', (.85, .92, 1.))); mx = m.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .42; m.L.new(a, mx.inputs[1]); m.L.new(q, mx.inputs[2]); m.L.new(mx.outputs[0], m.o.inputs[0])
        s.o = flat_mesh('rain', np.zeros((4 * n, 3)), np.arange(4 * n).reshape(n, 4), m.m); s.o.visible_shadow = False; s.hits = hits; s.ph = g.rand(hits); s.T = g.uniform(.11, .19, hits); s.d = 5; s.o2 = flat_mesh('crowns', np.zeros((hits * s.d * 4, 3)), np.arange(hits * s.d * 4).reshape(-1, 4), m.m); s.o2.visible_shadow = False
    def to(s, t, eye):
        lo, hi = np.array(s.BOX[0]), np.array(s.BOX[1]); p = lo + (s.P * (hi - lo) + s.v * (t + 20)) % (hi - lo); e = eye - p; far = np.linalg.norm(e, axis=1); L = s.v * (.5 / FPS) * .9; x = np.cross(L, e); x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-9; w = (s.w * (1 + .055 * far) * (far > 1.1))[:, None]; s.put(s.o, np.stack([p - x * w, p + x * w, p + L + x * w, p + L - x * w], 1))
        q = t / s.T + s.ph; k = np.floor(q).astype(np.int64); A = ((q - k) * s.T)[:, None]; r = lambda j: (np.sin((np.arange(s.hits) * 12.9898 + k * 78.233 + j * 37.719) * .5) * 43758.5453) % 1; x_, y_ = (-2.2 + 15 * r(1) ** 1.5)[:, None], (-4.1 + 8.2 * r(2))[:, None]; an = 2 * math.pi * (np.arange(s.d)[None] / s.d + r(3)[:, None]); sp = .32 + .4 * r(4)[:, None]; up = .55 + .55 * r(5)[:, None]
        c = np.stack([x_ + np.cos(an) * sp * A * .6, y_ + np.sin(an) * sp * A * .6, x_ * TAN + .008 + up * A - 4.9 * A * A + 0 * an], -1); f = .0016 * (c[..., 2:] > x_[..., None] * TAN) * (1 + .05 * x_[..., None]); X_, Z_ = V3(.45, -.9, 0) * f, V3(0, 0, 1.7) * f; s.put(s.o2, np.stack([c - X_ - Z_, c + X_ - Z_, c + X_ + Z_, c - X_ + Z_], 2))
    def put(s, o, V): o.data.vertices.foreach_set('co', V.astype(np.float32).ravel()); o.data.update()


def flash(t):
    """How bright the lightning is: one stroke at 4.0 s, a second one through the same channel, then the glow in the clouds dies away."""
    a = t - STRIKE; return 0. if a < -.001 else (math.exp(-a / .055) + .62 * math.exp(-(a - .125) / .16) * (a >= .124) + .10 * math.exp(-a / .5))
def bolt():
    """The channel of the stroke behind the fort: broken again and again at random places, with side arms."""
    g = np.random.RandomState(21)
    def crack(a, b, w, k=7):
        P = np.array([a, b], float)
        for _ in range(k): m = (P[:-1] + P[1:]) / 2; l = np.linalg.norm(P[1:] - P[:-1], axis=1); m += g.normal(size=m.shape) * [1, 1, .35] * l[:, None] * .13; Q = np.empty((2 * len(P) - 1, 3)); Q[::2], Q[1::2] = P, m; P = Q
        return P, w
    main, w = crack((560., -40., 330.), (500., -120., -10.), .16); arms = [(main, w)]
    for _ in range(7): i = g.randint(18, 96); d = V3(g.normal() * .4, g.choice((-1, 1)) * g.uniform(.6, 1.5), -1.); arms.append(crack(main[i], main[i] + d * g.uniform(25, 80), .08, 6))
    V, F, B, k = [], [], [], 0
    for j, (P, w) in enumerate(arms):      # thinner and fainter towards every end, uneven along the way
        q = np.linspace(0, 1, len(P)); wide = w * (1 - .45 * q if j == 0 else (1 - q) ** .7 + .06); v, f, _ = pipe(P, wide, 5); V.append(v); F.append(np.asarray(f) + k); k += len(v); b = (1 - .55 * q if j == 0 else .34 * (1 - q) ** 1.6) * np.interp(q, np.linspace(0, 1, 18), g.uniform(.45, 1.25, 18)); B.append(np.repeat(b, 5))
    n = Mat('bolt'); g_ = n.node('Value'); e = n.node('Emission', (.72, .82, 1.), n.f('MULTIPLY', n.attr('b', False), g_)); n.L.new(e, n.o.inputs[0]); return flat_mesh('bolt', np.concatenate(V), np.concatenate(F), n.m, dict(b=np.concatenate(B))), g_.node


def storm(s):
    """A sky of low torn cloud; it carries a little of the night's light and, when the lightning comes, lights up from inside round the stroke."""
    t = s.world.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); m = Mat.__new__(Mat); m.N, m.L = t.nodes, t.links; d = m.node('TexCoord', out=0); x = m.node('SeparateXYZ', d).node.outputs; h = m.f('ADD', m.f('MAXIMUM', x[2], 0.), .16); p = m.node('CombineXYZ', m.f('DIVIDE', x[0], h), m.f('DIVIDE', x[1], h), 3.); w = m.v('ADD', p, m.v('SCALE', m.node('TexNoise', out=1, Vector=p, Scale=.9, Detail=4), .8))
    k = m.map(m.f('ADD', m.f('MULTIPLY', m.noise(w, .8, 8, .62), .7), m.f('MULTIPLY', m.noise(w, 3.1, 7, .65), .3)), .36, .64, .12, 1., 'SMOOTHSTEP'); g = m.node('Value'); hot = m.node('VectorMath', d, tuple(V3(.93, -.16, .33) / np.linalg.norm((.93, -.16, .33))), operation='DOT_PRODUCT', out=1); hot = m.f('ADD', m.f('POWER', m.f('MAXIMUM', hot, 0.), 22.), .045); side = m.f('DIVIDE', m.f('ADD', m.f('DIVIDE', x[1], m.f('MAXIMUM', x[0], .05)), .140), .075); hot = m.f('ADD', hot, m.f('MULTIPLY', m.f('MULTIPLY', m.f('EXPONENT', m.f('MULTIPLY', m.f('MULTIPLY', side, side), -1.)), m.map(x[2], .02, .30)), .75))      # the cloud glows along the channel
    fl = m.v('SCALE', (.62, .74, 1.), m.f('MULTIPLY', m.f('MULTIPLY', m.f('POWER', k, 2.4), hot), g)); m.L.new(m.v('ADD', m.v('SCALE', (.0130, .0200, .0360), k), fl), bg.inputs[0]); bg.inputs[1].default_value = 1.; return g


def lamp_sun(name, az, el, col, ang):
    import bpy
    from mathutils import Matrix
    l = bpy.data.lights.new(name, 'SUN'); l.angle = R(ang); l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); d = V3(math.cos(R(az)) * math.cos(R(el)), math.sin(R(az)) * math.cos(R(el)), math.sin(R(el))); o.matrix_world = Matrix(look(d, (0, 0, 0)).tolist()); return l


# ------------------------------------------------------------------ the riders
def troop(kept=None):
    import opening_army as OA, opening_land as LA
    L = []
    for i, (sd, x, y, t0, what) in enumerate(RIDERS):
        r = OA.Rider(sd, x, y, *((lambda T: (T, 5.95 * T))(.52 * (1 + .022 * ((i * 5) % 4)))), t0=-t0, cache=CAST, n=int(SECONDS * FPS), wind=OC.Wind((-2.2, -2.2, -.4), .4, 60 + i), flag=LA.FLAGS[1][0] - .5 if what == 'flag' else None, lance=what is None, kept=None if kept is None else kept['hair%d' % i].astype(float))
        if what == 'torch': r.th.add('shaft', *OA.tube(np.array([(0, 0, -.35), (0, 0, .1), (.005, 0, .5)]), [.017, .016, .018], 8), 'wood', '#3a2413', 'spear'); r.th.add('head', *OA.tube(np.array([(0, 0, .44), (0, 0, .47), (0, 0, .58), (0, 0, .62)]), [.02, .045, .05, .02], 10), 'cloth', '#15100c', 'spear')
        L.append(r)
    return L
def put_(M, v): return np.asarray(v) @ M[:3, :3].T + M[:3, 3]
def torch_at(r, t): k = t * FPS; a = math.floor(k); f = k - a; g = lambda j: put_(r.places(j)[2]['spear'], V3(0, 0, .60)); return put_(TILT, g(a) * (1 - f) + g(a + 1) * f)
def banner(): import opening_land as LA; return Flag(foot=(0, 0, 0), top=LA.FLAGS[1][0] - .38, long=LA.FLAGS[1][1], high=LA.FLAGS[1][2], end=.45, cut=.2, wind=OC.Wind((-7.5, -3.2, -.5), .45, 71), seed=71, nu=33, nv=21, live=1.3)
def move():
    Z = {'hair%d' % i: np.array([np.concatenate(h) for h in r.hair], np.float32) for i, r in enumerate(troop())}; f = banner(); f.run(int(SECONDS * FPS), 3., sub=20); Z['flag'] = f.rec; pack('fort', Z)


def eye_at(t): q = ease(t, -1., 7.); return look(V3(-3.4 + 1.5 * q, -2.75 + .25 * q, 1.02 + 1.15 * q) + by_hand(t * 1.3, 31, .035), V3(30., 5.6 + 1.6 * q, 6.6 + 3.2 * q) + by_hand(t * 1.3, 32, .25))


def draw_fort(frames):
    import bpy, time, tempfile, opening_land as LA
    from mathutils import Matrix
    tmp = tempfile.mkdtemp(); s, cam = scene(sun=(64., 10.), exposure=float(os.environ.get('EXPOSURE', .35)), power=0.); s.view_settings.white_balance_temperature = 5600; c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces, c_.volume_biased, c_.volume_step_rate = 3, 2, 14, True, 2.; c_.sample_clamp_indirect = 3; s.render.motion_blur_shutter = .30; cam.data.lens = 27; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6; cam.data.dof.focus_distance = 11.
    glow = storm(s); m, mj = wet_stone('wet'), wet_stone('wetgate', True); lean = bool(os.environ.get('LEAN')); paving(m); low_wall(m, 4.25, 1, 1.55, .7, 40); low_wall(m, -4.25, -1, .98, .55, 60); gate(mj); doors(mj); land(); lean or great_fort(); print('stones laid', flush=True)
    fill = lamp_sun('cloudlight', 215, 48, (.66, .78, 1.), 25); rim = lamp_sun('stroke', -14, 33, (.72, .82, 1.), 1.); lo, bn = bolt(); T_ = Matrix(TILT.tolist())
    # the air is full of water: light hangs round every fire
    n = Mat('wetair'); n.L.new(n.node('VolumeScatter', (.80, .88, 1.), .0021, .35), n.o.inputs['Volume']); [n.L.remove(q) for q in list(n.o.inputs[0].links)]; a, b = V3(-6, -60, -30), V3(420, 160, 120); air = flat_mesh('air', [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), n.m, smooth=False); air.visible_shadow = False
    M = LA.stuffs(); K = None if lean else unpack('fort'); R_ = troop(K) if K else []; T = [LA.Troupe(r, M, 'rider') for r in R_]
    for q in M.values():                                       # everything is soaked
        for b in (k for k in q.node_tree.nodes if k.type == 'BSDF_PRINCIPLED'): b.inputs['Coat Weight'].default_value = .45; b.inputs['Coat Roughness'].default_value = .22
    for o in [o for q in T for o in q.ob]: o.matrix_world = T_
    fl = None
    if R_: i = next(i for i, r in enumerate(RIDERS) if r[4] == 'flag'); q = K['flag'].astype(float); uv = banner().uv; fo = flat_mesh('riderflag', q[0], OC.grid_faces(33, 21), LA.flag_plain('fortflag', LA.FLAGS[1][3], '#b98a3a'), dict(at=np.c_[uv, 0 * uv[:, :1]])); fo.matrix_world = T_; fl = Mover(fo), q, R_[i]
    if os.environ.get('NEW','1')=='1': import fortflag; fl=None; nf=fortflag.Show(T_)
    else: nf=None
    at = lambda x, y, z: (lambda t: V3(x, y, x * TAN + z)); fires = [(at(GATE - 3.1, sy * 3.35, 4.5), 1.9, 2.2) for sy in (1, -1)] + [(at(x, y, z), 1.25, 1.) for x, y, z in ((7.5, -4.5, 1.75), (20., -4.5, 1.75), (33., -4.5, 1.75), (14., 4.7, 2.35), (27., 4.7, 2.35))] + [(at(GATE + 6., 0, 3.), 1.6, 3.)] + [((lambda r: lambda t: torch_at(r, t))(r), 1., 1.9) for r, q in zip(R_, RIDERS) if q[4] == 'torch']
    F_ = [(Flame(p, i, k), w) for i, (p, k, w) in enumerate(fires)]; V, F, k = [], [], 0
    for p, q, _ in fires[:7]:      # iron baskets on posts
        x, y, z = p(0); ring = lambda r, a, h: (x + r * q * math.cos(a), y + r * q * math.sin(a), z + h * q)
        for P, r in [([(x, y, z - 1.0 * q), (x, y, z - .10)], .022)] + [([ring(0, 0, -.2), ring(.11, a, -.06), ring(.13, a, .07)], .010) for a in np.arange(6) * math.pi / 3] + [([ring(.13, a, .05) for a in np.linspace(0, 2 * math.pi, 15)], .010)]: v_, f_, _ = pipe(np.array(P, float), np.full(len(P), r * q), 8); V.append(v_); F.append(np.asarray(f_) + k); k += len(v_)
    q = bpy.data.lights.new('next', 'POINT'); q.color = (1., .50, .19); q.shadow_soft_size = .25; nxt = bpy.data.objects.new('next', q); s.collection.objects.link(nxt)      # the torch of the next rider, still behind the eye: it lights the backs of those who pass
    flat_mesh('baskets', np.concatenate(V), np.concatenate(F), plain('ironwork', '#1d1714', .4)); rain = Rain(); d = os.path.join(OUT, 'fort'); os.makedirs(d, exist_ok=True); print('all built', flush=True)
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t0 = time.time(); t = f / FPS; [o.to(f) for o in T]; a, b = eye_at(t), eye_at(t + 1 / FPS); rail(cam, (a, b)); rain.to(t, a[:3, 3]); [o.to(t, os.path.join(tmp, 'f%d_%d.vdb' % (i, f)), w) for i, (o, w) in enumerate(F_)]
        if R_: e = torch_at(R_[2], t); nxt.location = e + V3(-2.9, -1.3, .1); nxt.data.energy = 170 * (.85 + .15 * gust(t, 5)) * float(sm(-7., -2., e[0]) * sm(17., 7., e[0]))
        if fl: r = fl[2]; fl[0].to(fl[1][f] + r.tip(f) - [0, 0, r.pole], fl[1][f + 1] + r.tip(f + 1) - [0, 0, r.pole])
        if nf: nf.to(f)
        import json; B_=json.load(open(os.path.join(HERE,'fortbox.json'))).get(str(f))
        if B_: s.render.use_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=B_
        s.render.image_settings.color_depth='16'; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('THREADS',2))
        z = float(np.mean([flash(t + e / FPS) for e in (0, .10, .20, .30)])); glow.node.outputs[0].default_value = 2.8 * z; fill.energy = .30 * z; rim.energy = 4.2 * z; bn.outputs[0].default_value = 620. * z; lo.hide_render = z < .12
        for q in bpy.data.materials:
            if q.node_tree and 'time' in q.node_tree.nodes: q.node_tree.nodes['time'].outputs[0].default_value = t * 31.
        s.frame_set(1); s.cycles.seed = f; s.render.filepath = p + '.part.png'; shoot(p); [os.remove(os.path.join(tmp, q)) for q in os.listdir(tmp)]; print('picture', f, round(time.time() - t0, 1), 's', flush=True)


if __name__ == '__main__':
    os.makedirs(CAST, exist_ok=True)
    if ARG[0] == 'move': move()
    elif ARG[0] == 'freeze': freeze()
    else:
        L = []
        for q in ARG[2].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
        draw_fort(L)
