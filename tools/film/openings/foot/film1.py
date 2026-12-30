"""Opening 1, "The elephant's foot": step 3, the pictures.   W=960 SAMPLES=32 nice python3 film1.py <out folder> 0-143
    PARTS=host,crew,land,dust,grass   what is built (default: all)     EXPOSURE, SUN=az,el   RES=1920x1080"""
import sys, os, math, time, tempfile
B_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender'); D = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [D, B_]; E = os.environ; E.setdefault('WARM', '8600'); E.setdefault('CAST', os.path.join(D, '..', 'opening', 'cast')); OUTD, WHAT = os.path.abspath(sys.argv[1]), sys.argv[2]; sys.argv = ['x', 'draw', D, 'elephant']
import numpy as np, bpy
import opening_film as FM, opening_land as LA, opening_army as OA, opening_cloth as OC, opening_elephant as EL
from opening_film import *
import water1 as WA, move1 as MV
from scipy.interpolate import PchipInterpolator, CubicSpline, LinearNDInterpolator
FPS = 24; SUN = tuple(float(v) for v in E.get('SUN', '164,7').split(',')); PARTS = E.get('PARTS', 'host,crew,land,dust,grass').split(','); V = 1.64 / 2
s, cam = FM.scene(sun=SUN, exposure=float(E.get('EXPOSURE', .12)), clouds=.85, cloudseed=float(E.get('CLOUD', 8.)), power=float(E.get('POWER', 46))); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.glossy_bounces, c_.transmission_bounces, c_.transparent_max_bounces, c_.volume_biased, c_.volume_step_rate = 10, 2, 3, 9, 8, True, 3.; c_.adaptive_threshold = float(E.get('NOISE', .04)); s.render.motion_blur_shutter = .38
if E.get('RES'): s.render.resolution_x, s.render.resolution_y = (int(v) for v in E['RES'].split('x'))
T0 = time.time(); say = lambda *a: print(round(time.time() - T0), 's', *a, flush=True)

# the sky with its clouds is reckoned once and then only looked up
SKY = os.path.join(D, 'sky_%g_%g_%s.exr' % (*SUN, E.get('CLOUD', 8.)))
if not os.path.exists(SKY):
    r_ = s.render; keep = r_.resolution_x, r_.resolution_y, c_.samples; r_.resolution_x, r_.resolution_y = 3072, 1536; c_.samples, c_.use_denoising = 4, False; cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; sun_ = bpy.data.objects['sun']; sun_.hide_render = True; from mathutils import Matrix; cam.matrix_world = Matrix(FM.look((0, 0, 0), (1, 0, 0)).tolist()); im = r_.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; r_.filepath = SKY; bpy.ops.render.render(write_still=True); im.file_format = 'PNG'; im.color_depth = '8'; im.color_mode = 'RGB'; cam.data.type = 'PERSP'; r_.resolution_x, r_.resolution_y, c_.samples = keep; c_.use_denoising = True; sun_.hide_render = False
wt = s.world.node_tree; bg = next(n for n in wt.nodes if n.type == 'BACKGROUND'); en = wt.nodes.new('ShaderNodeTexEnvironment'); en.image = bpy.data.images.load(SKY); wt.links.new(en.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.; say('sky')

# ------------------------------------------------------------------ the ground, dry and wet
def earth():
    n = Mat('earth'); p = n.node('NewGeometry'); wet, near = n.attr('wet', False), n.attr('near', False); a, b, c, f = n.noise(p, .35, 5, .6), n.noise(p, 3., 6, .65), n.noise(p, 38., 4, .6), n.noise(p, 170., 4, .65); k = n.node('TexVoronoi', Vector=p, Scale=26.)
    base = n.mix(n.map(a, .34, .66), '#8d6d4b', '#6f5338'); base = n.mix(n.map(b, .42, .68, 0, .8), base, '#a88a64'); base = n.mix(n.map(c, .52, .72, 0, .5), base, '#4b3826'); grit = n.node('TexVoronoi', out=1, Vector=p, Scale=210.); base = n.mix(n.f('MULTIPLY', near, .45), base, n.mix(n.map(n.node('RGBToBW', grit), .25, .75), '#5a4430', '#b99b74')); base = n.mix(n.f('MULTIPLY', wet, .93), base, n.mix(n.map(b, .35, .65), '#2a1c11', '#3d2a1a'))
    cr = n.cracks(n.v('ADD', p, n.v('SCALE', n.noise(p, 9., 3, out=1), .06)), 13.); h = n.f('ADD', n.f('MULTIPLY', b, .05), n.f('ADD', n.f('MULTIPLY', c, .012), n.f('MULTIPLY', n.map(k, 0, .5, 1, 0), .010))); fineh = n.f('ADD', n.f('MULTIPLY', f, .0045), n.f('ADD', n.f('MULTIPLY', n.map(n.node('TexVoronoi', Vector=p, Scale=210.), 0, .6, 1, 0), .0022), n.f('MULTIPLY', c, .008))); h = n.f('ADD', n.f('MULTIPLY', h, n.f('SUBTRACT', 1., near)), n.f('MULTIPLY', fineh, near)); dry = n.f('MULTIPLY', near, n.f('SUBTRACT', 1., wet)); h = n.f('ADD', h, n.f('MULTIPLY', n.f('MULTIPLY', n.map(cr, 0, .05), dry), .004))
    return n.set(Base_Color=base, Roughness=n.map(wet, .2, 1., .95, .46), Coat_Weight=n.map(wet, .55, 1., 0, .06), Coat_Roughness=.28, Normal=n.bump(h, 1., n.map(wet, 0, 1, 1., .55)), Specular_IOR_Level=.25)


EARTH = earth(); X0, X1, Y0, Y1 = -1.7, 2.3, -1.5, 2.5
def land(x, y): return WA.basin(x, y, FM.height(x, y))
def ground_(x0, x1, y0, y1, step=.07):
    x, y = np.arange(x0, x1, step), np.arange(y0, y1, step); X, Y = np.meshgrid(x, y, indexing='ij'); Z = FM.height(X, Y); m = np.minimum(np.minimum(X - X0, X1 - X), np.minimum(Y - Y0, Y1 - Y)); flat_mesh('ground', np.stack([X, Y, Z - .07 * np.clip(m / .12 - .5, 0, 1)], -1), OC.grid_faces(len(x), len(y)), EARTH)
    q = lambda a, b, n, f: np.unique(np.r_[np.linspace(a, b, n), f]); st = float(E.get('FINE', .0075)); x, y = np.arange(X0, X1, st), np.arange(Y0, Y1, st); X, Y = np.meshgrid(x, y, indexing='ij'); Z = land(X, Y); sh = WA.shore(X, Y); p = np.stack([X, Y, 0 * X], -1); wet = np.clip(1 - WA.sm((sh - .035 - .10 * (speck(p, 6.) - .3)) / .085), 0, 1); m = np.minimum(np.minimum(X - X0, X1 - X), np.minimum(Y - Y0, Y1 - Y)); near = WA.sm(m / .7); flat_mesh('near', np.stack([X, Y, Z - .004 * (1 - near)], -1), OC.grid_faces(len(x), len(y)), EARTH, dict(wet=wet.ravel(), near=near.ravel()))
    q = np.sign(np.linspace(-1, 1, 161)) * np.abs(np.linspace(-1, 1, 161)) ** 3 * 5200; X, Y = np.meshgrid(q, q, indexing='ij'); nr = (X > x0 - 1) & (X < x1 + 1) & (Y > y0 - 1) & (Y < y1 + 1); p = np.stack([X, Y, 0 * X], -1); d = np.hypot(X, Y); flat_mesh('plain', np.stack([X, Y, -.30 * nr - .02 + 14 * np.clip((d - 300) / 1200, 0, 1) * (speck(p, .004) - .6)], -1), OC.grid_faces(161, 161), EARTH)
ground_(-34, 16, -15, 15); say('ground')

# ------------------------------------------------------------------ the puddle
class Puddle:
    def __init__(s):
        Z = np.load(os.path.join(D, 'water.npz')); s.e = Z['e'].astype(np.float32); X, Y = np.meshgrid(WA.GX, WA.GY, indexing='ij'); from scipy.ndimage import gaussian_filter, distance_transform_edt as edt; s.e *= gaussian_filter(np.clip(edt(Z['wet']) / 6., 0, 1), 1.5).astype(np.float32); s.xy = np.stack([X, Y], -1).reshape(-1, 2); F = OC.grid_faces(*X.shape); keep = (WA.shore(X, Y) < .10).ravel(); F = F[keep[F].all(1)]
        n = Mat('water'); p = n.node('NewGeometry'); g = n.noise(p, 7., 4, .6); sc = n.noise(p, 60., 3); n.set(Base_Color=n.mix(n.map(g, .3, .7), '#2b1f13', '#41301d'), Roughness=.015, IOR=1.36, Specular_IOR_Level=.62, Coat_Weight=.0); s.m = Mover(flat_mesh('water', s.at(0), F, n.m))
    def at(s, k): k = min(k, len(s.e) - 1); return np.c_[s.xy, WA.LEVEL + s.e[k].ravel() - .030 * float(WA.sm((k / FPS - 2.45) / 1.2))]      # much of it is thrown out
    def to(s, k): s.m.to(s.at(k), s.at(k + 1))


def lump(V, seed): return V * (1 + .5 * (speck(V * 1. + 3 * seed, 1.3) - .5) + .28 * (speck(V + 3 * seed, 3.1) - .5))[:, None]
class Pebbles:
    """Many stones in one mesh, thrown up by the steps."""
    def __init__(s, hops, seg, mat, cols, seed):
        g = np.random.RandomState(seed); s.h = hops; P, F = ball((0, 0, 0), 1., seg); n = len(hops.p); K = [lump(P, i) * [1, g.uniform(.65, .95), g.uniform(.42, .72)] for i in range(12)]; s.P = np.array([K[g.randint(12)] for _ in range(n)]) * hops.r[:, None, None]; s.low = np.abs(s.P[:, :, 2]).max(1); C = np.array([lin(c) for c in cols])[g.randint(len(cols), size=n)] * g.uniform(.7, 1.15, (n, 1)); s.flat = g.uniform(0, 6.28, n)
        s.z = None; s.m = Mover(flat_mesh('pebbles', s.at(0), np.concatenate([F + i * len(P) for i in range(n)]), mat, dict(rest=(s.P + s.h.turn[:, None]).reshape(-1, 3)), dict(c=np.repeat(C, len(P), 0))))
    def at(s, t):
        p, z, a = s.h.at(t); a = a - s.h.turn; c, k = np.cos(a), np.sin(a); y = s.flat; q = s.P; q = np.stack([q[..., 0] * np.cos(y)[:, None] - q[..., 1] * np.sin(y)[:, None], q[..., 0] * np.sin(y)[:, None] + q[..., 1] * np.cos(y)[:, None], q[..., 2]], -1); air = np.clip(z / .004, 0, 1); ax, ay = a[:, 0] * air, a[:, 1] * air; q = np.stack([q[..., 0], q[..., 1] * np.cos(ax)[:, None] - q[..., 2] * np.sin(ax)[:, None], q[..., 1] * np.sin(ax)[:, None] + q[..., 2] * np.cos(ax)[:, None]], -1); q = np.stack([q[..., 0] * np.cos(ay)[:, None] + q[..., 2] * np.sin(ay)[:, None], q[..., 1], -q[..., 0] * np.sin(ay)[:, None] + q[..., 2] * np.cos(ay)[:, None]], -1)
        return (q + np.c_[p, land(p[:, 0], p[:, 1]) + z + s.low * .55][:, None]).reshape(-1, 3)
    def to(s, k): s.m.to(s.at(k / FPS), s.at((k + 1) / FPS))


def grit_mat(name, rough=.85):
    n = Mat(name); r = n.attr('rest'); g = n.noise(r, 55., 4, .65); return n.set(Base_Color=n.v('SCALE', n.col('c'), n.map(g, .3, .7, .6, 1.3)), Roughness=rough, Normal=n.bump(g, .004, .8))
GR = grit_mat('pebble'); PC = ('#8a7458', '#a08a6c', '#6b5540', '#94765a', '#b7a486', '#5c4c3e')
fine = [Pebbles(WA.Hops(64, 9, -.5, 1.05, -.4, 1.4, (.006, .017), 2.3, .0, .15), 14, GR, PC, 7), Pebbles(WA.Hops(120, 3, -.6, 1.75, -.7, 1.7, (.006, .026), 1.), 14, GR, PC, 1), Pebbles(WA.Hops(2600, 4, -.7, 1.75, -.7, 1.6, (.0012, .0052), 1.15, .01), 6, GR, PC, 2)]; pud = Puddle(); say('water and stones')


class Splash:
    """Crown, drops and mud of the foot's blow; the meshes are new for every picture and carry their own speed for the blur."""
    def __init__(s):
        s.b = WA.Burst(); s.ob = []; n = Mat('thrown'); p = n.node('NewGeometry'); n.set(Base_Color=(.97, .92, .84, 1), Roughness=.09, IOR=1.33, Transmission_Weight=1.); d = n.node('BsdfTranslucent', '#f3e2c6'); q = n.node('BsdfDiffuse', '#cfb089'); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .25; n.L.new(d, x.inputs[1]); n.L.new(q, x.inputs[2]); y = n.N.new('ShaderNodeMixShader'); y.inputs[0].default_value = .13; n.L.new(n.b.outputs[0], y.inputs[1]); n.L.new(x.outputs[0], y.inputs[2]); n.L.new(y.outputs[0], n.o.inputs[0]); s.water = n.m
        m = Mat('mud'); s.mud = m.set(Base_Color='#33231a', Roughness=.35, Coat_Weight=.6, Coat_Roughness=.1); s.K = {}
        for q in (8, 14): s.K[q] = ball((0, 0, 0), 1., q)
    def mesh(s, name, X, F, V, mat):
        o = flat_mesh(name, X, F, mat); o.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(V, np.float32).ravel()); s.ob.append(o)
    def to(s, k):
        t = (k + .0) / FPS; [(lambda d: (bpy.data.objects.remove(o), bpy.data.meshes.remove(d)))(o.data) for o in s.ob]; s.ob = []
        if not 1.98 < t < 3.2: return
        q = s.b.sheet(t, float(E.get('SPLASH', .006)))
        if q: s.mesh('crown', q[0], q[1], q[2], s.water)
        P, V_, r, mud = s.b.drops(t); g = np.random.RandomState(1)
        for sel, mat, big in ((~mud, s.water, 1.), (mud, s.mud, 1.7)):
            for seg, on in ((8, r < .0035), (14, r >= .0035)):
                j = sel & on
                if not j.any(): continue
                X, F = s.K[seg]; n = j.sum(); rr = r[j] * big; wob = 1 + .22 * np.sin(np.arange(n) * 2.4 + 38 * t)[:, None] * [1, 1, -1.4]; Q = X[None] * (rr[:, None] * wob)[:, None]
                if mat is s.mud: Q = Q * (1 + .8 * (speck((X[None] + np.arange(n)[:, None, None] * 1.7).reshape(-1, 3), 1.3).reshape(n, -1, 1) - .5))
                s.mesh('drops', (Q + P[j][:, None]).reshape(-1, 3), np.concatenate([F + i * len(X) for i in range(n)]), np.repeat(V_[j], len(X), 0), mat)
splash = Splash()

# ------------------------------------------------------------------ the bull
Z = np.load(os.path.join(D, 'bull.npz')); rec = [dict(t=float(Z['t'][k]), B=Z['B'][k].astype(float), load=dict(zip(EL.LAND, Z['load'][k])), ears=list(Z['ears'][k].astype(float)), tail=Z['tail'][k].astype(float), dress=Z['dress'][k].astype(float)) for k in range(len(Z['t']))]
b = EL.Bull(MV.walk(), float(E.get('SKIN', .01)), D if E.get('SKIN', '.01') == '.01' else FM.CAST, EL.Dress(), OC.Wind((-1.3, .25, 0), .35, 2)); b.rec = rec; b.dress.c = None; b.dress.state = lambda: rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); T = FM.Tusker(b, os.path.join(FM.CAST, 'rug.png'), os.path.join(FM.CAST, 'brow.png'))
if E.get('SKIN', '.01') == '.01': T.hide.o.modifiers.clear()
for q in T.hide.o.data.materials[0].node_tree.nodes:      # so near, the plates of the skin are flatter and broken by finer lines
    if q.type == 'BUMP': q.inputs['Strength'].default_value = .60
    if q.type == 'TEX_VORONOI' and abs(q.inputs['Scale'].default_value - 15) < .1: q.inputs['Scale'].default_value = 21.
    if q.type == 'TEX_VORONOI' and abs(q.inputs['Scale'].default_value - 39) < .1: q.inputs['Scale'].default_value = 58.
say('bull')


class Feet:
    """What the near view of the fore feet asks for: true nails set in folds of skin, a strap with bells round the ankle."""
    def __init__(s, T):
        s.T, bull = T, T.bull; s.b = bull; S = bull.S['V']; N = bull.S['N']; s.m = []; ax = lambda z: (.905 if z > .1 else .925, .44); hand = {1: 'handL', -1: 'handR'}
        for o, j in [q for q in T.stiff if q[0].name.startswith('nail') and bull.J[q[1]].startswith('hand')]: T.stiff.remove((o, j)); bpy.data.objects.remove(o)
        near = (S[:, 0] > .6) & (S[:, 0] < 1.25) & (S[:, 1] > .2) & (S[:, 2] < .55); P = S[near]; a = np.arctan2(P[:, 1] - .44, P[:, 0] - .915); r = np.hypot(P[:, 1] - .44, P[:, 0] - .915); z = P[:, 2]; ok = z > .004; Q = np.concatenate([np.c_[a[ok] + k * 2 * math.pi, z[ok]] for k in (-1, 0, 1)]); f = LinearNDInterpolator(Q, np.tile(r[ok], 3)); s.r = lambda a, z: np.nan_to_num(f(a, np.maximum(z, .008)), nan=.15); g = np.random.RandomState(3)
        n = Mat('claw'); q = n.attr('rest'); u = n.attr('nail'); x = n.node('SeparateXYZ', u).node.outputs; gr = n.noise(n.v('MULTIPLY', u, (1.2, 9., 1.)), 1.6, 5, .6); st = n.noise(q, 90., 4, .7); c = n.mix(n.map(gr, .35, .65), '#b39c78', '#8f7857'); c = n.mix(n.map(x[1], .55, 1., 0, .55), c, '#cdb793'); c = n.mix(n.map(n.f('ADD', x[1], n.f('MULTIPLY', st, .5)), .20, .62, .85, 0), c, '#4a3724'); c = n.mix(n.map(n.noise(q, 40., 5, .7), .52, .7, 0, .7), c, '#5d4833'); s.nail = n.set(Base_Color=c, Roughness=n.map(gr, .3, .7, .38, .62), Specular_IOR_Level=.45, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', gr, .006), n.f('MULTIPLY', st, .0022)), 1., .8))
        art = T.hide.o.data.materials[0]
        for sd in (1, -1):
            V_, F_, A_, off = [], [], [], 0; W_, G_, wo = [], [], 0
            for i, a0 in enumerate((-70, -36, 0, 35, 69)):
                nu, nv = 25, 21; hw = math.radians((12.5, 14.5, 15.5, 14.5, 12.5)[i] + g.normal() * .4); top = (.050, .060, .066, .060, .050)[i] + g.normal() * .002; U, Vv = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij'); dome = np.maximum(1 - np.abs(U) ** 2.7, 0) ** (1 / 2.7); zz = .009 + (.012 + (top - .012) * dome) * Vv; aa = math.radians(a0) + hw * U * (1 - .06 * Vv); edge = np.minimum(1 - np.abs(U) ** 5, 1 - Vv ** 7 * .95); th = .0085 * edge * (1.25 - .55 * Vv) + .0012 * np.sin(Vv * 23 + 2 * U ** 2 + i) * edge - .004; rr = s.r(aa, zz) + th; P = np.stack([.915 + rr * np.cos(aa), .44 + rr * np.sin(aa), zz], -1).reshape(-1, 3); V_.append(P); F_.append(OC.grid_faces(nu, nv) + off); A_.append(np.stack([U, Vv, 0 * U + i], -1).reshape(-1, 3)); off += len(P)
                t = np.linspace(-1, 1, 41); e = np.sign(t) * np.abs(t) ** .7; c = np.maximum(1 - np.abs(e) ** 2.7, 0) ** (1 / 2.7); zc = .010 + (top - .002) * c; ac = math.radians(a0) + hw * 1.03 * e; rc = s.r(ac, zc) + .0015; C = np.stack([.915 + rc * np.cos(ac), .44 + rc * np.sin(ac), zc], -1); P, F, _ = pipe(C, .0078 * (.55 + .45 * c) * (1 + .10 * np.sin(np.arange(41) * 1.9 + i)), 10); W_.append(P); G_.append(F + wo); wo += len(P)      # the skin stands up round the nail
            for V0, F0, mat, at in ((np.concatenate(V_), np.concatenate(F_), s.nail, dict(nail=np.concatenate(A_))), (np.concatenate(W_), np.concatenate(G_), art, dict(fold=np.full(wo, .15), dust=np.full(wo, .35), pale=np.full(wo, .3), mud=np.full(wo, .55), head=np.zeros(wo), wet=np.zeros(wo)))): P = V0 * [1, sd, 1]; s.m.append((Mover(flat_mesh('claw', P, F0 if sd > 0 else F0[:, ::-1], mat, dict(rest=P, **at))), P, 'FL' if sd > 0 else 'FR', bull.J.index(hand[sd])))
            # strap: red cotton rope, three strands, with a row of cast bells
            j = bull.J.index(hand[sd]); a = np.linspace(0, 2 * math.pi, 97); zs = .285 + .006 * np.sin(2 * a + 1); H = []
            for dz, rad in ((.022, .0105), (.0, .0115), (-.022, .0105)): z_ = zs + dz; r_ = s.r((a + math.pi) % (2 * math.pi) - math.pi, z_) + rad * .75; H.append(pipe(np.stack([.915 + r_ * np.cos(a), .44 + r_ * np.sin(a), z_], 1), np.full(97, rad), 12)[:2])
            P = np.concatenate([h for h, _ in H]) * [1, sd, 1]; F = np.concatenate([f + i * 97 * 12 for i, (_, f) in enumerate(H)]); L = np.c_[np.tile(np.repeat(a * .15, 12), 3), np.tile(np.arange(12) / 12, 97 * 3), np.zeros(len(P))]; s.m.append((Mover(flat_mesh('strap', P, F, s.cord(), dict(rest=L))), P, None, j)); s.ring(sd, j, zs.mean() - .030, g)
    def cord(s):
        if not hasattr(s, 'c_'): n = Mat('cord'); r = n.attr('rest'); x = n.node('SeparateXYZ', r); y = x.node.outputs[1]; t = n.f('ABSOLUTE', n.f('SINE', n.f('ADD', n.f('MULTIPLY', x, 210.), n.f('MULTIPLY', y, 2 * math.pi)))); g = n.noise(r, 60., 4, .65); s.c_ = n.set(Base_Color=n.mix(n.map(t, 0, .6), '#2a0c08', n.mix(n.map(g, .35, .7), '#7e2018', '#93583a')), Roughness=.93, Sheen_Weight=.2, Normal=n.bump(t, .005, 1.))
        return s.c_
    def ring(s, sd, j, z, g):
        """Bells: two cast half shells with a rim, a slit and a loop. Each swings on the strap by itself; the swing is worked out from the way of the foot."""
        X, F = ball((0, 0, 0), 1., 28); th = np.arccos(np.clip(X[:, 2], -1, 1)); X = X * (1 + .10 * np.exp(-((X[:, 2] + .05) / .07) ** 2))[:, None] * [1, 1, 1.08]; slit = np.exp(-(X[:, 1] / .13) ** 2) * (X[:, 2] < -.25); X = X * (1 - .30 * slit)[:, None]; dark = slit; Lp, G = pipe([(.0, .22 * math.cos(t), 1.16 + .22 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)], np.full(17, .075), 8)[:2]; V0 = np.r_[X, Lp] - [0, 0, 1.34]; F0 = np.r_[F, G + len(X)]
        dt = 1 / FPS; nb = 15; s.bell = getattr(s, 'bell', [])
        n = Mat('bellbrass'); r = n.attr('rest'); q = n.noise(r, 26., 5, .65); q2 = n.noise(r, 120., 3); s.bm = getattr(s, 'bm', None) or n.set(Base_Color=n.mix(n.attr('slit', False), n.mix(n.map(q, .42, .68), '#d2a64c', '#7d5722'), '#120b06'), Metallic=.95, Roughness=n.map(q, .35, .7, .20, .50), Normal=n.bump(n.f('ADD', q, n.f('MULTIPLY', q2, .4)), .0016, .6))
        for i in range(nb):
            a = 2 * math.pi * (i + .5) / nb + g.normal() * .03; R0 = .0205 * g.uniform(.94, 1.07); rr = float(s.r(np.array([(a + math.pi) % (2 * math.pi) - math.pi]), np.array([z]))[0]) + .016; c = V3(.915 + rr * math.cos(a), sd * (.44 + rr * math.sin(a)), z); o = flat_mesh('footbell', V0 * R0, F0, s.bm, dict(rest=V0 * R0 + i, slit=np.r_[dark, 0 * Lp[:, 0]])); H = np.array([(r_['B'][j] @ np.append(c, 1))[:3] for r_ in s.b.rec]); out = np.array([r_['B'][j][:3, :3] @ V3(math.cos(a), sd * math.sin(a), 0) for r_ in s.b.rec]); A = np.gradient(np.gradient(H, dt, axis=0), dt, axis=0); A = np.clip(A, -60, 60); d = V3(0, 0, -1.); w_ = np.zeros(3); L = []; h = dt / 12; ln = R0 * 1.4
            for k in range(len(H)):
                for q_ in range(12):
                    f = V3(0, 0, -9.81) - A[k]; acc = (f - d * (f @ d)) / ln * .55 - 9. * w_; w_ = w_ + h * acc; d = d + h * w_; d /= np.linalg.norm(d); w_ -= d * (w_ @ d); e = out[k]; q3 = d @ e
                    if q3 < .10: d = d + e * (.10 - q3); d /= np.linalg.norm(d); w_ = w_ - e * min(w_ @ e, 0) * 1.4      # it knocks against the leg
                zz = -d; yy = np.cross(zz, e); yy /= np.linalg.norm(yy); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(yy, zz), yy, zz, H[k]; L.append(M)
            s.bell.append((o, L))
    def spread(s, P, leg, l):
        if not leg: return P
        c = EL.FORE[3]; sd = 1 if leg == 'FL' else -1; near = np.clip(1 - P[:, 2] / .24, 0, 1); q = .13 * l * near; O = P.copy(); O[:, 0] += (P[:, 0] - c[0]) * q; O[:, 1] += (P[:, 1] - sd * c[1]) * q; O[:, 2] -= .020 * l * np.clip(1 - abs(P[:, 2] - .22) / .2, 0, 1) * near; return O
    def to(s, k):
        r = [s.b.rec[k], s.b.rec[k + 1]]
        for m, P, leg, j in s.m: m.to(*((s.spread(P, leg, q['load'][leg]) if leg else P) @ q['B'][j][:3, :3].T + q['B'][j][:3, 3] for q in r))
        for o, L in s.bell: rail(o, (L[k], L[k + 1]))
feet = Feet(T); say('feet')

# ------------------------------------------------------------------ host, land and air
import inspect; exec(inspect.getsource(LA.FarBull).replace('range(100)', 'range(150)'), LA.__dict__)
M = LA.stuffs(); movers = []
if 'crew' in PARTS: import opening_dress as OD; crew = LA.Troupe(OA.Howdah([r['B'] for r in rec], b.J, dress=.010), OD.stuffs(dict(M)), 'crew'); movers.append(crew); say('crew')
if 'host' in PARTS:
    A = np.load(os.path.join(D, 'flags.npz')); g = np.random.RandomState(12); pl = []; bulls = [(-13., 7.6), (-17., -7.4)]
    for row in range(34):
        x = -9.5 - row * 1.35 - .012 * row ** 2
        for f in range(int(20 + 1.7 * row)):
            y = (f - (19 + 1.7 * row) / 2) * 1.02 + g.normal() * .14
            if abs(y) < 1.0 and row < 3 or g.rand() < .06: continue
            pl.append((g.randint(9) if g.rand() > .085 else 9 + g.randint(8), x + g.normal() * .16 + .10 * abs(y), y))
    pl = [p for p in pl if not any(abs(p[2] - y) < 1.5 and abs(p[1] - x) < 3.8 for x, y in bulls)]; col = LA.Column(pl, [A['f%d' % i].astype(float) for i in range(8)], M); movers.append(col); movers += [LA.FarBull(b.walk, .37 * i + .3, x, y, M, i + 1) for i, (x, y) in enumerate(bulls)]; say('host', len(pl))
if 'land' in PARTS:
    old = set(bpy.data.objects); X, Y, Z_ = LA.ridge(820., 270., 165., -1000, 900, 3); LA.fort(X, Y, Z_, -330., -30.); LA.ridge(2000., 620., 430., -2300, 2100, 8, n=(420, 80)); LA.ridge(3700., 900., 720., -4300, 3600, 5, n=(380, 70)); Rz = rot('z', 90)
    from mathutils import Matrix
    for o in set(bpy.data.objects) - old: o.matrix_world = Matrix(Rz.tolist())
    G_ = LA.Grove(); g = np.random.RandomState(31)
    for kind, n, a, c, lo, hi in (('khejri', 26, 60, 380, .8, 1.2), ('neem', 14, 90, 420, .8, 1.2), ('date', 16, 55, 260, .85, 1.15), ('bush', 120, 26, 300, .5, 1.6)):
        for _ in range(n):
            x = -(a + (c - a) * g.rand() ** 1.3); y = g.uniform(-.8, .8) * (abs(x) + 12)
            if abs(y) < 17 + .5 * max(-x - 10, 0) * .4 and -x < 75: continue
            G_.put(kind, x, y, g.uniform(lo, hi), g.uniform(0, 6.28), g.randint(9), None if x > -300 else -1)
    say('land')
if 'grass' in PARTS:
    g = np.random.RandomState(6); spots = []
    while len(spots) < 1700:
        x, y = g.uniform(-24, 9), g.choice((-1, 1)) * g.uniform(1.3, 10)
        if speck(np.array([[x, y, 3.]]), .55)[0] > .45 + .35 * math.exp(-((abs(y) - 1.3) / 1.2) ** 2) and not (x > -.6 and -1.2 < y < 3.4): spots.append((x, y, .8))
    gr = FM.Grass(spots, FM.WIND, tall=.30)
g = np.random.RandomState(4); stK = Pebbles.__new__(Pebbles); H_ = WA.Hops.__new__(WA.Hops); H_.p = np.array([(x, y) for x, y in zip(g.uniform(-12, 7, 900), g.uniform(-7, 7, 900)) if not (-.8 < x < 1.8 and -.8 < y < 1.8)]); H_.r = np.minimum(.008 * (1 / g.uniform(.03, 1, len(H_.p))) ** .75, .09); H_.turn = g.uniform(0, 6, (len(H_.p), 3)); H_.k = []; stK.__init__(H_, 12, GR, PC, 5)
if 'dust' in PARTS:
    P = [(t, x, y, p * (.12 if math.hypot(x - .03, y - .4) < .4 else 1.), f) for t, x, y, p, f in FM.footfalls(b.walk, -4., 6., 1.)]; g = np.random.RandomState(2); P += [(2.0 + .01 * i, .35 * math.cos(a) * 2.2, .4 + .35 * math.sin(a) * 2.2,   .32, -.3) for i, a in enumerate(np.linspace(1.9, 4.4, 6))]; du = FM.Dust(P, OC.Wind((-1.0, -.5, 0), .42, 2), ((-5., -3., -.2), (6., 3.2, 2.0)), cell=.06, dens=float(E.get('DUST', .34)), tint='#d8c3a4'); tmp = tempfile.mkdtemp(dir=D)
LA.haze(SUN, far=2200., low=float(E.get('LOW', 175.)), deep=2.6, clear=9.); say('air')

# ------------------------------------------------------------------ the eye
KEYS = [  # seconds, eye, what it looks at, lens, sharp at
    (-1., (1.25, .84, .30), (.27, .48, .035), 25, None), (0.0, (1.24, .83, .285), (.27, .48, .035), 25, None), (.7, (1.22, .81, .245), (.23, .47, .045), 25.3, None), (1.6, (1.14, .78, .108), (.05, .41, .130), 26, None), (2.0, (1.11, .77, .100), (.03, .40, .150), 26, None), (2.45, (1.16, .82, .13), (.03, .40, .25), 26, None),
    (3.0, (2.05, 1.36, .62), (.15, .38, .98), 25, None), (3.6, (3.45, 1.80, 1.16), (1.05, .30, 1.78), 25, None), (4.3, (5.55, 1.98, 1.46), (2.0, .34, 2.15), 25.5, None), (5.0, (7.25, 1.84, 1.60), (2.55, .42, 2.36), 26.5, None), (6.0, (8.85, 1.62, 1.66), (3.10, .46, 2.32), 26.5, None), (6.4, (9.25, 1.58, 1.67), (3.4, .46, 2.32), 26.5, None)]
K = np.array([k[0] for k in KEYS]); eye_, aim_, len_ = (PchipInterpolator(K, np.array([k[i] for k in KEYS], float)) for i in (1, 2, 3))
from scipy.ndimage import gaussian_filter1d
_t = np.arange(-1, 8, 1 / 96); _s = {id(f): gaussian_filter1d(f(np.clip(_t, -1, 6.4)), 14, axis=0) for f in (eye_, aim_, len_)}; soft = lambda f, t: np.array([np.interp(t, _t, _s[id(f)][:, i]) for i in range(_s[id(f)].shape[1])]) if _s[id(f)].ndim > 1 else np.interp(t, _t, _s[id(f)])
def shake(t):
    """The ground jumps under the camera."""
    a, r = V3(0, 0, 0), 0.
    for ts, A in WA.STEPS:
        u = t - ts
        if ts == 2. and 0 <= u < .5: a = a + V3(.0007 * math.sin(40 * u), .0007 * math.sin(34 * u), .0048 * math.sin(2 * math.pi * 3.5 * u)) * math.exp(-u * 9) * min(u / .02, 1)      # one short soft jolt; the water shows the weight, not the lens
        if ts >= 3.5 and 0 <= u < 1.2: q = A * math.exp(-u * 8.5) * min(u / .015, 1) * .6; a = a + q * V3(.0022 * math.sin(61 * u), .0030 * math.sin(47 * u + 1), .0062 * math.sin(2 * math.pi * 8.5 * u)); r += q * .55 * math.sin(2 * math.pi * 7 * u + .6)      # under one picture point
    return a, r
def hand(k): return lambda t: .002 + (.006 + .001 * k * min(max(t - 2.4, 0), 1) - .002) * float(WA.sm((t - 2.4) / .9))      # still over the water, a little life when it rises
def eye(t): a, r = shake(t); return FM.look(soft(eye_, t) + a + FM.by_hand(t, 13, hand(20)(t)), soft(aim_, t) - a * .8 + FM.by_hand(t, 14, hand(30)(t)), r)
def sharp(t):      # the shore of the water first, then the foot, then the head
    e = soft(eye_, t); B = rec[min(int(t * FPS), len(rec) - 1)]['B']; head = (B[b.J.index('head')] @ np.append(V3(1.9, .2, 2.3), 1))[:3]; P = PchipInterpolator((0, 1.30, 1.75, 2.7, 3.7, 7), np.array([(.55, .55, 0), (.45, .52, 0), (.17, .42, .1), (.10, .40, .5), head, head])); return float(np.linalg.norm(P(t) - e))
cam.data.dof.use_dof = True; cam.data.sensor_fit = 'HORIZONTAL'
fr = []
for q in WHAT.split(','): a, _, z = q.partition('-'); fr += range(int(a), int(z or a) + 1, int(E.get('STEP', 1)))
os.makedirs(OUTD, exist_ok=True)
if E.get('EYE'): _e, _a, _l = (eval(v) for v in E['EYE'].split(';')); eye = lambda t: FM.look(V3(*_e), V3(*_a))
import fcntl; LOCK = E.get('LOCK') and open(E['LOCK'], 'w'); done = 0      # with LOCK the turn at the machine is given back after every few pictures, the scene stays ready
if E.get('ORDER'): fr = fr if 'dust' in PARTS else sorted(fr, key=lambda k: (0 if k % 8 == 0 else 1 if k % 4 == 0 else 2 if k % 2 == 0 else 3, k))
for f in fr:
    p = os.path.join(OUTD, '%04d.png' % f)
    if os.path.exists(p) and os.path.getsize(p) > 20000: continue
    t0 = time.time(); t = f / FPS; pud.to(f); [q.to(f) for q in fine]; splash.to(f); T.to(rec[f], rec[f + 1]); feet.to(f); [m.to(f) for m in movers if not ('crew' in PARTS and m is crew and f < 54)]
    if 'grass' in PARTS: gr.to(t)
    if 'dust' in PARTS: assert du.t is None or t >= du.t - 1e-6, 'the dust only goes forward in time: draw the pictures in order'; vd = os.path.join(tmp, '%d.vdb' % f); du.to(t, vd)
    if 'crew' in PARTS:
        for o in crew.ob: o.hide_render = f < 54
    rail(cam, (eye(t), eye(t + 1 / FPS))); cam.data.lens = float(soft(len_, t)) if not E.get('EYE') else _l; cam.data.dof.focus_distance = sharp(t) if not E.get('EYE') else float(np.linalg.norm(np.array(_e) - np.array(_a))); cam.data.dof.aperture_fstop = float(np.interp(t, [0, 2.2, 3.4, 5], [1.0, 1.1, 1.6, 2.0])); s.frame_set(1); c_.seed = f; s.render.filepath = p + '.part.png'; 
    if LOCK and done % 6 == 0:
        fcntl.flock(LOCK, fcntl.LOCK_UN); time.sleep(3); fcntl.flock(LOCK, fcntl.LOCK_EX)
        if int([l for l in open('/proc/meminfo') if 'MemAvailable' in l][0].split()[1]) < 900000: print('too little memory', flush=True); os.remove(vd); os._exit(3)
    done += 1
    if E.get('TEST'):
        def go(name): u = time.process_time(); bpy.ops.render.render(); print('TEST', f, name, round(time.process_time() - u), flush=True)
        c_.samples = 8; go('8'); vl = s.view_layers[0]; vl.material_override = Mat('one').m; go('8 all plain'); wd = s.world; s.world = bpy.data.worlds.new('w'); go('8 all plain, plain sky'); vl.material_override = None; go('8 plain sky'); s.world = wd; c_.use_denoising = False; go('8 no denoise'); c_.use_denoising = True
        for o in T.hide.o, : o.hide_render = True
        go('no hide'); T.hide.o.hide_render = False
        for o in bpy.data.objects:
            if o.name.startswith('stand'): o.hide_render = True
        go('no host'); os.remove(vd); continue
    t1 = time.time(); u1 = time.process_time(); bpy.ops.render.render(write_still=True); os.path.getsize(p + '.part.png') > 20000 or sys.exit('disk full'); os.replace(p + '.part.png', p)
    if 'dust' in PARTS: os.remove(vd)
    print('picture', f, 'made ready %.1f, drawn %.1f s (work of one core: %.0f s)' % (t1 - t0, time.time() - t1, time.process_time() - u1), flush=True)
if 'dust' in PARTS: os.rmdir(tmp)
os._exit(0)
