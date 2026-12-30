"""One cannon shot that leaves its mark on the wall, the light and the ground. scene.py <out> cannon <first> <last> <step>"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
OUTD, A0, A1, ST = sys.argv[1], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); sys.argv = [sys.argv[0], OUTD, 'cannon']
import core; core.TEAM = '#b8481c'; core.SS = 2
from core import *
from core import OUT, TMP
from people import *
import inspect; src = inspect.getsource(core.relief).replace('ao.samples = 6', 'ao.samples = 4').replace('c.samples = 5', 'c.samples = 3'); exec(src, core.__dict__)
import gunpowder, moves_gun as mg, walls as WL, age3 as T3
from mathutils import noise as mn
SS = 2; FPS = 24; W, H = 960, 540; K = 1 / .76; TF, TI = 1.75, 47 / 24
DW = 5.3 * K; ZH = .72 * K                 # how far the wall stands, how high it is struck
ground = scene(W, H, 292, 372, PPU * .76); bpy.data.objects.remove(ground); s = bpy.context.scene; s.cycles.samples = 8; s.cycles.use_denoising = False; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('TH', 1)); s.cycles.sample_clamp_direct = 0
for o in bpy.data.objects:
    if o.type == 'LIGHT': o.data.energy *= {'rim': .55}.get(o.name.split('.')[0], .80)
g = np.random.default_rng(5); sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))
# ---------------------------------------------------------------- the gun
C = gunpowder.Cannon(); S = mg.shots(2); S[4] = {**S[4], 'x': -.44, 'spun': math.degrees(-.88)}; S[5] = {**S[5], 'x': -.62, 'spun': math.degrees(-1.24)}
for o in C.fire.children_recursive + C.jet.children_recursive: o.visible_shadow = False
rest = lambda **k: mg.C_(**{**dict(armR=1, armL=1, oR=(.17, -.17, .70), oL=(.17, .17, .70), vR=(-.4, -1, -.3), vL=(-.4, 1, -.3), sp=4), **k})
def at(base, r, l, **k): return {**base, 'rammer': (*S[1]['rammer'][:3], r, 'rammer'), 'loader': (*S[1]['loader'][:3], l, ''), **k}
low = mg.touch(sp=4, sy=2, dz=.02, oR=(.24, -.18, .88), ax=(.75, .10, .55)); up_ = lambda **k: {**S[0], 'gunner': (*S[0]['gunner'][:3], mg.touch(sp=1, sy=-6, dz=.01, oR=(.20, -.20, .98), ax=(.45, .05, .9), hy=10, **k), 'linstock')}
KEYS = [(0, at(up_(), rest(), rest(hy=14))), (.45, at(up_(), rest(hy=20), rest(sp=7, hy=24))), (.95, S[0]), (1.30, S[1]), (1.42, S[2]), (1.72, S[2]), (1.79, S[3]), (1.92, S[4]), (2.20, S[5]), (2.9, S[5]),
        (3.5, at(S[5], rest(sp=8, hy=24, head=-6), rest(sp=6, hy=30, head=-8))), (4.3, at(S[5], rest(sp=2, hy=8), rest(sp=1, hy=20, head=-4))), (7, at(S[5], rest(hy=12), rest(hy=6)))]
def mix(a, b, u):
    if isinstance(a, dict): return {k: mix(a[k], b.get(k, a[k]), u) for k in a}
    if isinstance(a, (tuple, list)) and isinstance(b, (tuple, list)) and len(a) == len(b): return tuple(mix(x, y, u) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool): return a + (b - a) * u
    return a if u < .5 else b
def gunpose(t):
    k = max(i for i in range(len(KEYS)) if KEYS[i][0] <= t); a, b = KEYS[k], KEYS[min(k + 1, len(KEYS) - 1)]; u = 0 if a is b else (t - a[0]) / (b[0] - a[0]); f = mix(a[1], b[1], u if 1.7 < t < 1.93 else float(sm(u)))
    n = round((t - TF) * FPS); f['fl'] = 1 if 0 <= n < 3 else 2 if 1.42 < t < TF else 0; mg.GUN['test'] = [f]; C.pose('test', 0, 1, 6)
    if f['fl'] == 1: C.fire.scale = ((1.0, 1.35, .75)[n],) * 3
    if f['fl'] == 2: j = .5 + .5 * abs(math.sin(t * 61)); C.jet.scale = (j,) * 3
    return f, n
# ---------------------------------------------------------------- the wall, stone by stone
REC = []; BOX = []; _add, _box = T3.Stone.add, WL.box
class Rec(T3.Stone):
    def add(self, x, y, z, sx, sy, sz, cols, rot=0., j=0.):
        n = len(self.c); i = len(self.v)
        if y < -.30 and math.hypot(x / 1.12, z - ZH / K) * K < .80 and min(rot % 360, 1) == 0: REC.append((x, y, z, sx, sy, sz, self.col(cols)))
        else: super().add(x, y, z, sx, sy, sz, cols, rot, j)
WL.box = lambda *a, **k: BOX.append(_box(*a, **k)) or BOX[-1]
def under(before, x):
    e = bpy.data.objects.new('seg', None); s.collection.objects.link(e); e.location = (x * K, DW + .43 * K, 0); e.scale = (K,) * 3
    for o in [o for o in bpy.data.objects if o not in before and o is not e and o.parent is None]: o.parent = e
    return e
for x in range(-4, 8):
    before = set(bpy.data.objects); rnd.seed(40 + x); T3.Stone = Rec if x == 0 else _S if x != -4 else T3.Stone
    if x == -4: _S = T3.Stone
    WL.T3.Stone = T3.Stone; BOX.clear(); WL.wall3(3); e = under(before, x)
    if x == 0: SEG, CORE = e, list(BOX)
def block(w, col, sz, k=1.):
    """A stone with worn corners."""
    x, y, z = [v / 2 for v in sz]; b = min(x, y, z) * .05; v = [(a * (x - (b if i != 0 else 0)), c * (y - (b if i != 1 else 0)), d * (z - (b if i != 2 else 0))) for i in range(3) for a in (-1, 1) for c in (-1, 1) for d in (-1, 1)]
    import bmesh; bm = bmesh.new(); [bm.verts.new(q) for q in v]; bmesh.ops.convex_hull(bm, input=bm.verts); me = bpy.data.meshes.new('st'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('st', me); s.collection.objects.link(o)
    key = 'st%.2f%.2f%.2f' % tuple(c * k for c in col[:3]); m = MATS.get(key)
    if not m:
        m = MATS[key] = bpy.data.materials.new(key); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); p.inputs['Roughness'].default_value = .9; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; r = N.new('ShaderNodeMapRange'); r.inputs[3].default_value, r.inputs[4].default_value = .72, 1.25; L.new(n.outputs[0], r.inputs[0])
        x_ = N.new('ShaderNodeVectorMath'); x_.operation = 'SCALE'; x_.inputs[0].default_value = [c * k for c in col[:3]]; L.new(r.outputs[0], x_.inputs['Scale']); L.new(x_.outputs[0], p.inputs['Base Color'])
    me.materials.append(m); return o
HOLE = Vector((0, DW, ZH)); LOOSE, LEAN = [], []; org = Vector((0, DW + .43 * K, 0))
for (x, y, z, sx, sy, sz, col) in REC:
    o = block(0, col, (sx * K, sy * K, sz * K)); p = org + Vector((x, y, z)) * K; o.location = p; ang = math.atan2(p.z - ZH, p.x); d = math.hypot(p.x / 1.12, p.z - ZH) + .05 * math.sin(3 * ang + 1) ; o.rotation_mode = 'XYZ'
    if d < .43: LOOSE.append((o, p.copy(), d))
    elif d < .74: LEAN.append((o, p.copy(), d))
for b in CORE:      # the heart of the wall is hollowed out behind the hole
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.56, location=(0, DW + .16, ZH)); c = bpy.context.active_object; c.scale = (.95, 1.0, .85)
    for v in c.data.vertices: v.co *= 1 + .22 * mn.noise(v.co * 5)
    m = b.modifiers.new('h', 'BOOLEAN'); m.operation, m.object, m.solver = 'DIFFERENCE', c, 'EXACT'; c.hide_render = True; c.hide_viewport = True
GR = [c for *_, c in REC][:9]; INNER = []
for k in range(46):      # broken rubble inside, only seen when the face is gone
    a, r = g.uniform(0, 6.28), .56 * g.uniform(.25, 1) ** .6; q = g.uniform(.07, .17); o = block(0, GR[k % 9], (q, q * .8, q * .7), .55); o.location = (r * .88 * math.cos(a), DW + .16 + .42 * math.sqrt(max(0, 1 - (r / .58) ** 2)), ZH + r * .74 * math.sin(a)); o.rotation_euler = g.uniform(0, 6, 3); INNER.append(o)
BALL = ball(.075, mat('#2c3033', .5, .4), None, (0, 0, 0)); FLY = []
def throw(o, p, v, spin, size, t0):
    """Falls, bounces twice, lies still: the whole way worked out beforehand."""
    P, R_, p, v, a = [], [], np.array(p, float), np.array(v, float), np.array(o.rotation_euler, float); h = 1 / 96; b = 0
    for i in range(int(6 * 96)):
        if b < 4:
            v[2] -= 12.5 * h; p = p + v * h; a = a + spin * h
            if p[2] < size and v[2] < 0:
                p[2] = size; b += 1; v = v * np.array([.45, .45, -.30]); spin = spin * .4
                if b >= 4 or abs(v[2]) < .35: b = 4; a = np.round(a / 1.5708) * 1.5708 + g.uniform(-.16, .16, 3) * np.array([1, 1, 4])
        if i % 4 == 0: P.append(p.copy()); R_.append(a.copy())
    FLY.append((o, np.array(P), np.array(R_), t0))
for o, p, d in LOOSE: out = 1 - d / .5; throw(o, p, (3.2 * p.x + g.uniform(-.5, .5), -g.uniform(1.2, 3.0) * (.6 + out), 2.2 * (p.z - ZH) + g.uniform(.3, 1.6)), g.uniform(-9, 9, 3), .085, TI)
for k in range(70):
    q = g.uniform(.025, .075); o = block(0, GR[k % 9], (q * 1.3, q, q * .8), 1.05); p = HOLE + Vector((g.uniform(-.25, .25), -.05, g.uniform(-.22, .22))); throw(o, p, (g.normal(0, 1.5), -g.uniform(.8, 5.2), g.uniform(-.4, 3.6)), g.uniform(-16, 16, 3), q * .4, TI); o['chip'] = 1
# cracks run out from the hole along the joints
dark = mat('#17120d', 1); CR = []
for k in range(8):
    a = k * 2 * math.pi / 8 + g.uniform(-.2, .2); r = .46; pt = [Vector((r * 1.12 * math.cos(a), 0, r * math.sin(a)))]; 
    for i in range(g.integers(3, 6)): a += g.uniform(-.55, .55); pt.append(pt[-1] + Vector((math.cos(a), 0, math.sin(a) * .8)) * g.uniform(.10, .19))
    for i in range(len(pt) - 1): A, B = [HOLE + q + Vector((0, -.058 - .002 - .085 * max(0, 1 - (ZH + q.z) / .5), 0)) for q in pt[i:i + 2]]; o = rod(A, B, .0095 * (1 - i / len(pt)) + .0025, dark, None, seg=5); CR.append((o, i))
# ---------------------------------------------------------------- the ground: its marks lie in one picture (red: burnt, green: glowing, blue: cracks, larger = earlier)
RT, UP = np.array([.7071, .7071, 0]), np.array([-.35355, .35355, .86603]); N_ = 1400; X0, Y0, SZ = -4.5, -2.5, 11.5
yy, xx = np.mgrid[0:N_, 0:N_] / N_ * SZ; xx, yy = xx + X0, yy + Y0
from scipy import ndimage as nd
def fract(f, seed): r = np.random.default_rng(seed); return sum(nd.zoom(r.standard_normal((int(f * 2 ** i) + 3,) * 2), N_ / (int(f * 2 ** i)), order=3 if i < 3 else 1)[:N_, :N_] / 1.7 ** i for i in range(5)) / 1.6
n1, n2 = fract(9, 1), fract(26, 2); MY = .92      # where the muzzle is
u, v = yy - MY + .1, xx; far = u / 2.5; ang = np.abs(v) / (np.maximum(u, .01) * .36 + .16)
burnt = np.clip(1.5 * (1 - ang ** 2) - .9 * far + .42 * n1 + .22 * n2, 0, 1) * (u > 0) * np.clip(u / .2, 0, 1); burnt = burnt ** .8
glowm = np.clip((n2 * 1.0 + .35 * n1 - .75) * 2.4, 0, 1) * np.clip(burnt * 1.8 - .55, 0, 1)
cr = np.zeros((N_, N_)); from PIL import ImageDraw; im = Image.new('L', (N_ * 2,) * 2); dr = ImageDraw.Draw(im); px = lambda p: ((p[0] - X0) / SZ * N_ * 2, (p[1] - Y0) / SZ * N_ * 2)
def split(p, a, L, w, gone):
    if L < .08 or w < .6: return
    q = p + np.array([math.cos(a), math.sin(a)]) * min(L, g.uniform(.10, .20)); d = float(np.linalg.norm(q - p)); dr.line([px(p), px(q)], fill=int(255 - 160 * min(1, gone / 2.6)), width=max(1, round(w)))
    if g.random() < .30: split(q, a + g.choice([-1, 1]) * g.uniform(.5, 1.0), L * .45, w * .6, gone + d)
    split(q, a + g.uniform(-.42, .42), L - d, w * .91, gone + d)
FOOT = np.array([0, DW - .62])
for k in range(11): split(FOOT + g.uniform(-.06, .06, 2), -math.pi * (k + .5) / 11 + g.uniform(-.12, .12), g.uniform(1.0, 2.3), 13, 0)
for sx in (-.34, .34):
    for j in range(40): y = -.04 - .60 * j / 40; dr.ellipse([*px((sx + g.uniform(-.045, -.03), y - .02)), *px((sx + g.uniform(.03, .045), y + .02))], fill=250)
cr = np.array(im.resize((N_, N_), Image.LANCZOS)) / 255.
M = np.zeros((N_, N_, 4), np.float32); M[..., 0], M[..., 1], M[..., 2], M[..., 3] = burnt, glowm, cr, 1; mk = bpy.data.images.new('marks', N_, N_, float_buffer=True); mk.colorspace_settings.name = 'Non-Color'; mk.pixels.foreach_set(M.ravel())
gx, gy = np.meshgrid(np.linspace(-15, 19, 120), np.linspace(-15, 19, 120)); V = np.c_[gx.ravel(), gy.ravel(), np.zeros(gx.size)]; F = [(j * 120 + i, j * 120 + i + 1, (j + 1) * 120 + i + 1, (j + 1) * 120 + i) for j in range(119) for i in range(119)]
gm = bpy.data.materials.new('earth'); gm.use_nodes = True; Nn, L = gm.node_tree.nodes, gm.node_tree.links; pr = next(n for n in Nn if n.type == 'BSDF_PRINCIPLED'); pr.inputs['Roughness'].default_value = .95
me = bpy.data.meshes.new('earth'); me.from_pydata(V.tolist(), [], F); me.materials.append(gm); go = bpy.data.objects.new('earth', me); s.collection.objects.link(go)
def new(t, **k): n = Nn.new(t); [setattr(n, a, b) for a, b in k.items()]; return n
geo = new('ShaderNodeNewGeometry'); sep = new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); sep2 = new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); sep.inputs[1].default_value = RT * PPU * .76 / 1024; sep2.inputs[1].default_value = UP * PPU * .76 / 512; L.new(geo.outputs['Position'], sep.inputs[0]); L.new(geo.outputs['Position'], sep2.inputs[0]); cb = new('ShaderNodeCombineXYZ'); L.new(sep.outputs['Value'], cb.inputs[0]); L.new(sep2.outputs['Value'], cb.inputs[1])
def tex(f): t = new('ShaderNodeTexImage', image=bpy.data.images.load(f)); L.new(cb.outputs[0], t.inputs[0]); return t.outputs[0]
def blend(a, b, f, op='MIX'):
    m = new('ShaderNodeMix', data_type='RGBA', blend_type=op); L.new(a, m.inputs[6]) if not isinstance(a, tuple) else setattr(m.inputs[6], 'default_value', a); L.new(b, m.inputs[7]) if not isinstance(b, tuple) else setattr(m.inputs[7], 'default_value', b); L.new(f, m.inputs[0]); return m.outputs[2]
def math_(op, a, b, clamp=False):
    m = new('ShaderNodeMath', operation=op, use_clamp=clamp)
    for i, q in enumerate((a, b)): L.new(q, m.inputs[i]) if not isinstance(q, (int, float)) else setattr(m.inputs[i], 'default_value', q)
    return m.outputs[0]
GND = os.path.join(HERE, '..', '..', '..', 'assets', 'ground', ''); no = new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .55; no.inputs['Detail'].default_value = 5; L.new(geo.outputs['Position'], no.inputs['Vector']); bare = math_('MULTIPLY', math_('SUBTRACT', no.outputs[0], .50), 9., True); col = blend(tex(GND + 'grass.png'), tex(GND + 'dirt.png'), bare)
mp = new('ShaderNodeMapping'); L.new(geo.outputs['Position'], mp.inputs[0]); mp.inputs['Location'].default_value = (-X0 / SZ, -Y0 / SZ, 0); mp.inputs['Scale'].default_value = (1 / SZ,) * 3; mt = new('ShaderNodeTexImage', image=mk, extension='CLIP'); L.new(mp.outputs[0], mt.inputs[0]); rgb_ = new('ShaderNodeSeparateColor'); L.new(mt.outputs[0], rgb_.inputs[0])
BURN, EMBER, CRACK = [new('ShaderNodeValue') for _ in range(3)]; soot = math_('MULTIPLY', rgb_.outputs[0], BURN.outputs[0]); col = blend(col, (.018, .013, .010, 1), soot); gone = math_('MULTIPLY', math_('SUBTRACT', rgb_.outputs[2], CRACK.outputs[0]), 12., True); col = blend(col, (.012, .008, .005, 1), gone); hs = new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value, hs.inputs['Value'].default_value = .70, .60; L.new(col, hs.inputs['Color']); L.new(hs.outputs[0], pr.inputs['Base Color'])
pr.inputs['Emission Color'].default_value = (1, .19, .025, 1); L.new(math_('MULTIPLY', rgb_.outputs[1], EMBER.outputs[0]), pr.inputs['Emission Strength'])
# ---------------------------------------------------------------- grass, blade by blade
def nz(p, f): return np.array([mn.noise(Vector((a * f, b * f, 3.1))) for a, b in p])
B = np.c_[g.uniform(-6.5, 9, 60000), g.uniform(-6, DW - .15, 60000)]; keep = -nz(B, .55) * .2 + nz(B, .8) * .9 + nz(B, 2.1) * .5 + g.uniform(-.25, .25, len(B)) > .10; B = B[keep]; q = B @ RT[:2], B @ UP[:2]; B = B[(q[0] * PPU * .76 > -320) & (q[0] * PPU * .76 < 700)]; nB = len(B); print('blades', nB)
hh = g.uniform(.10, .26, nB) * (1 + .5 * nz(B, .9)); th = g.uniform(0, 6.283, nB); lean0 = g.uniform(.05, .45, nB); base = np.array([lin(c)[:3] for c in ('#6f7d2e', '#5b6f28', '#8a8a3c', '#4c6324', '#9b9448')])[g.integers(0, 5, nB)] * g.uniform(1.25, 1.95, (nB, 1))
gr = bpy.data.meshes.new('grass'); idx = np.arange(nB)[:, None] * 5; gr.from_pydata(np.zeros((nB * 5, 3)).tolist(), [], np.vstack([idx + [0, 1, 3, 2], np.c_[idx + 2, idx + 3, idx + 4, idx + 4]]).tolist()) if False else gr.from_pydata(np.zeros((nB * 5, 3)).tolist(), [], (idx + [0, 1, 3, 2]).tolist() + (idx + [2, 3, 4]).tolist())
at_ = gr.attributes.new('col', 'FLOAT_COLOR', 'POINT'); gmat = bpy.data.materials.new('grass'); gmat.use_nodes = True; q = gmat.node_tree; pp = next(n for n in q.nodes if n.type == 'BSDF_PRINCIPLED'); pp.inputs['Roughness'].default_value = .8; a_ = q.nodes.new('ShaderNodeAttribute'); a_.attribute_name = 'col'; q.links.new(a_.outputs[0], pp.inputs['Base Color']); gr.materials.append(gmat); go2 = bpy.data.objects.new('grass', gr); s.collection.objects.link(go2)
u, v = B[:, 1] - MY, B[:, 0]; R1 = np.hypot(u, v) + 1e-6; a1 = np.arctan2(v, u); cone = np.exp(-(a1 / .75) ** 2) * np.exp(-(R1 / 3.3) ** 2) + .55 * np.exp(-(R1 / 1.1) ** 2); dir1 = np.c_[v / R1, u / R1]
f_ = B - FOOT; R2 = np.hypot(*f_.T) + 1e-6; ring = np.exp(-(R2 / 1.55) ** 2); dir2 = f_ / R2[:, None]; burn_at = burnt[np.clip(((B[:, 1] - Y0) / SZ * N_).astype(int), 0, N_ - 1), np.clip(((B[:, 0] - X0) / SZ * N_).astype(int), 0, N_ - 1)]; phase = g.uniform(0, 6.28, nB)
def grass(t):
    wind = .10 * np.sin(1.5 * t + B[:, 0] * .8 + phase * .3)
    def hit(R_, t0, sp, power):      # the wave comes, presses, and what was pressed hard stays down
        q = t - t0 - R_ / sp; return np.where(q > 0, np.clip(power * 1.9, 0, 1) * sm(q / .07) * (np.clip(power * 2.2 - .15, 0, .96) + (1 - np.clip(power * 2.2 - .15, 0, .96)) * np.exp(-np.maximum(q, 0) / .7) * np.cos(np.minimum(np.maximum(q, 0) * 5, 1.4))), 0)
    b1, b2 = hit(R1, TF, 15, cone), hit(R2, TI, 11, ring * .9); d0 = np.c_[np.cos(th), np.sin(th)] * (lean0 + wind)[:, None]; w = np.maximum(b1, b2); D = d0 * (1 - w)[:, None] + dir1 * (b1 * 1.0)[:, None] + dir2 * (b2 * np.where(b1 > b2, 0, 1))[:, None]; tilt = np.clip(np.linalg.norm(D, axis=1) * 1.35, 0, 1.50); D = D / (np.linalg.norm(D, axis=1, keepdims=True) + 1e-6)
    black = np.clip(burn_at * 1.6, 0, 1) * sm((t - TF) / .35); L_ = hh * (1 - .55 * black); side = np.c_[-np.sin(th), np.cos(th)] * .012; side = np.where((w > .5)[:, None], np.c_[-D[:, 1], D[:, 0]] * .013, side); V = np.zeros((nB, 5, 3))
    for i, (h, wd) in enumerate(((0, 1), (0, -1), (.55, .8), (.55, -.8), (1, 0))): a = tilt * (.65 if h < 1 else 1); V[:, i, :2] = B + D * (np.sin(a) * h * L_)[:, None] + side * wd; V[:, i, 2] = np.cos(a) * h * L_ + .004 + .010 * (h > 0)
    c = base * (1 - .93 * black[:, None]) * (1 - .22 * w * (1 - black))[:, None]; c = np.repeat(np.c_[c, np.ones(nB)][:, None], 5, 1); c[:, :2, :3] *= .62; c[:, 4, :3] *= 1.15
    gr.vertices.foreach_set('co', V.ravel()); at_.data.foreach_set('color', c.ravel().astype(np.float32)); gr.update()
# ---------------------------------------------------------------- light
def lamp(loc, col, size): l = bpy.data.lights.new('fl', 'POINT'); l.color, l.shadow_soft_size = col, size; o = bpy.data.objects.new('fl', l); o.location = loc; s.collection.objects.link(o); return l, o
L1, L2, L3, L4 = lamp((0, MY + .55, .95), (1, .47, .15), .2), lamp((0, DW - .85, ZH + .1), (1, .56, .25), .15), lamp((0, -.3, 1.25), (1, .55, .2), .05), lamp((0, MY + .8, .22), (1, .28, .06), .3)
def fr(t, t0, seq): n = round((t - t0) * FPS); return seq[n] if 0 <= n < len(seq) else 0.
def frame(n):
    t = n / FPS; f, k = gunpose(t); grass(t); L1[0].energy = 1500 * fr(t, TF, (1, .85, .42, .16, .06, .02)); L2[0].energy = 330 * fr(t, TI, (1, .55, .22, .08)); L3[0].energy = 45 * (f['fl'] == 2) * (.5 + .5 * abs(math.sin(t * 61))); L4[0].energy = 26 * float(sm((t - TF) / .1)) * math.exp(-max(0, t - TF) / 1.1)
    BURN.outputs[0].default_value = float(sm((t - TF) / .12)) * .93; EMBER.outputs[0].default_value = 3.6 * float(sm((t - TF) / .06)) * math.exp(-max(0, t - TF - .1) / 1.35) * (.85 + .15 * math.sin(t * 5)); CRACK.outputs[0].default_value = 1.05 - .85 * float(sm((t - TI) / .30))
    hit = t >= TI; sh = float(sm((t - TI) / .08))
    for o, P, R_, t0 in FLY: i = min(len(P) - 1, max(0, int(round((t - t0) * FPS)))); o.hide_render = 'chip' in o and not hit; o.location, o.rotation_euler = (P[i], R_[i]) if hit else (P[0], R_[0])
    if not hit:
        for o, p, d in LOOSE: o.location, o.rotation_euler = p, (0, 0, 0)
    for i, (o, p, d) in enumerate(LEAN): q = sh * (.76 - d) / .4; r = random.Random(i); o.location = p + Vector((0, -.045 * q * r.random(), -.012 * q)); o.rotation_euler = [q * r.uniform(-.11, .11) for _ in range(3)]
    for o in INNER: o.hide_render = not hit
    for c in CORE: c.modifiers[0].show_render = hit
    for o, i in CR: o.hide_render = t < TI + .03 * i
    u = (t - TF) / (TI - TF); y0 = MY + .3; BALL.hide_render = not (0.12 < u) ; BALL.scale = (1, 5.5, 1) if u < 1 else (1, 1, 1); BALL.location = (0, y0 + (DW - y0) * min(u, 1), .74 + (ZH - .74) * min(u, 1)) if u < 1 else (.03, DW + .30, ZH - .30)
    bpy.context.view_layer.update(); a = shot(W, H); lit = a.copy(); a = deepen(a, W, H); a[..., :3] = .55 * a[..., :3] + .45 * lit[..., :3]; red = a[..., :3].reshape(H, SS, W, SS, 3).mean((1, 3)); bl = nd.gaussian_filter(red, (.8, .8, 0)); np.save(os.path.join(OUT, 'f%03d.npy' % n), np.clip(np.where((q_ := red + .45 * (red - bl)) > 200, 200 + 55 * (1 - np.exp(-(q_ - 200) / 55)), q_), 0, 255).astype(np.uint8))
import time
LIST = [*range(0, 30, 2), *range(30, 78), *range(78, 148, 2)] if ST == 0 else range(A0, A1, ST)
for n in LIST[A0::A1] if ST == 0 else LIST: q = time.time(); frame(n); print('frame', n, round(time.time() - q, 1), flush=True)
