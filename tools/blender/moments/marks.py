"""What a great shot leaves behind: smoke, light, burnt grass, embers, wheel marks, broken stones.  python3 marks.py <outdir> <smoke0|smoke1|smoke2|light|burn|ember|recoil|stones|grit>"""
import sys, os
REPO = os.environ.get('REPO', '/home/user/AoeLikex'); sys.path.insert(0, os.path.join(REPO, 'tools', 'blender'))
from bits import *
import bits, core as pa
from core import OUT, WHAT, TMP
FIVE = (0, 1, 3, 4, 5)


# ------------------------------------------------------------------ powder smoke: a ball that swells, rolls over and thins out
NS = 10
def smoke(v):
    old = pa.scene
    def sc2(*a): g = old(*a); s = bpy.context.scene; s.cycles.volume_bounces = 2; s.cycles.max_bounces = 4; s.cycles.volume_step_rate = 1.4; return g
    def one(p, i):
        t = i / (NS - 1); r = .20 + .40 * t ** .6; m = bpy.data.materials.new('v'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
        def op(kind, a, b=None, c=None):
            n = N.new('ShaderNodeMath'); n.operation = kind
            for k, x in enumerate((a, b, c)):
                if x is None: continue
                if isinstance(x, (int, float)): n.inputs[k].default_value = x
                else: L.new(x, n.inputs[k])
            return n.outputs[0]
        o, sc, tc, no, mp = [N.new('ShaderNode' + x) for x in ('OutputMaterial', 'VolumeScatter', 'TexCoord', 'TexNoise', 'Mapping')]; sc.inputs['Color'].default_value = (.985, .975, .955, 1); sc.inputs['Anisotropy'].default_value = 0
        mp.inputs['Rotation'].default_value = (R(18 * v), R(-95 * t ** .7), R(40 * v)); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs['Vector'])      # it rolls over
        no.noise_dimensions = '4D'; no.inputs['W'].default_value = v * 9 + 3 + t * .55; no.inputs['Scale'].default_value = 2.1; no.inputs['Detail'].default_value = 4; no.inputs['Roughness'].default_value = .60
        x, y, z = (lambda q: (L.new(tc.outputs['Object'], q.inputs[0]), q.outputs)[1])(N.new('ShaderNodeSeparateXYZ')); far = op('SQRT', op('ADD', op('ADD', op('MULTIPLY', x, x), op('MULTIPLY', y, y)), op('MULTIPLY', z, z)))
        th = op('SUBTRACT', op('MULTIPLY_ADD', no.outputs[0], 2.5, -.55 - .52 * t ** 1.6), far); den = op('MULTIPLY', op('MAXIMUM', th, 0), (34 / (r / .20)) * (1 - .80 * t ** 1.1)); L.new(den, sc.inputs['Density']); L.new(sc.outputs[0], o.inputs['Volume'])
        b = box(2, 2, 2, (0, 0, 0), m, p); b.scale = (r * 1.4, r * 1.4, r * 1.2)
    bits.scene = sc2; bits.soft = lambda rgb, cov: soft_(rgb, cov, 10); batch('smoke%d' % v, [('smoke%d' % v, lambda p, i=i: one(p, i)) for i in range(NS)], 150, 150, 5, shadow=False, samples=26, plain='soft'); bits.scene = old


def soft_(rgb, cov, steps=10, top=235):
    s = cov > .04; pal = palette_of([(rgb, s)], 22); d = ((rgb[:, :, None] - pal[None, None]) ** 2).sum(-1); out = np.zeros((*s.shape, 4), np.uint8); n = np.array([[0, 2], [3, 1]])[np.indices(s.shape)[0] % 2, np.indices(s.shape)[1] % 2] / 4 - .375
    al = np.clip(np.round(cov * 1.08 * steps + n * .6), 0, steps) / steps; out[..., :3] = pal[d.argmin(-1)]; out[..., 3] = al * top; return Image.fromarray(out)


# ------------------------------------------------------------------ light: what a fire over the ground, and before a wall, throws on them. Black where none falls
def light():
    for name, w, h, up in (('pool', 420, 210, False), ('round', 260, 260, True)):
        pa.INK = 0; gr = scene(w, h, w // 2, h // 2, PPU / 2); s = bpy.context.scene; s.cycles.samples = 40; bpy.data.objects.remove(gr); s.world.node_tree.nodes['Background'].inputs[1].default_value = 0
        for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
        m = mat('#cfc8b8', 1, noise=.25, scale=7, bump=.6); bpy.ops.mesh.primitive_plane_add(size=60); p = bpy.context.active_object; p.data.materials.append(m)
        l = bpy.data.lights.new('f', 'POINT'); l.color = (1, .50, .17); l.shadow_soft_size = .15; l.energy = 62 if not up else 38; o = bpy.data.objects.new('f', l); s.collection.objects.link(o)
        if up: p.rotation_euler = s.camera.rotation_euler; o.location = Vector((.61237, -.61237, .5)) * .80      # a wall that faces the eye
        else: o.location = (0, 0, .85)
        s.render.film_transparent = False; a = shot(w, h)[..., :3].reshape(h, SS, w, SS, 3).mean((1, 3)); yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot((xx - w / 2 + .5) / (w / 2), (yy - h / 2 + .5) / (h / 2)); a = a * np.clip((1 - d) / .35, 0, 1)[..., None] ** 1.2
        a = a + np.random.default_rng(1).uniform(-1, 1, a.shape[:2])[..., None] * (a.max(-1, keepdims=True) > 2); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.png')); print(name, a.max(), a[h // 2, w // 2])


# ------------------------------------------------------------------ the ground before the barrel: soot, burnt stubble, and grass laid over by the blast
def fan(p, d, grass, seed=3):
    a = d * math.pi / 4; g = np.random.default_rng(seed); X = heading(a); Y = Vector((-X.y, X.x, 0)); at = lambda f, s, z=0.: X * f + Y * s + Vector((0, 0, z))
    n = 60; f_ = np.linspace(-.25, 2.0, n); s_ = np.linspace(-.8, .8, 44); from_ = lambda f, s: noise2(f * 3.1 + 9, s * 3.1 + 5) * .6 + noise2(f * 8 + 2, s * 8 + 7) * .4
    V, C, F = [], [], []
    def soot(f, s): u = max(f, 0); wd = .13 + .30 * min(u, 1.3); return max(0, min(1, (1.45 * math.exp(-(s / wd) ** 2) * math.exp(-(max(0, u - .35) / .75) ** 2) * min(1, (f + .12) / .16 if f > -.12 else 0)) * (.45 + 1.0 * from_(f, s)) - .16))
    for i in range(n):
        for j in range(len(s_)): V.append(at(f_[i], s_[j], .003)); k = soot(f_[i], s_[j]); C.append((k, k, k))
    F = [(i * 44 + j, (i + 1) * 44 + j, (i + 1) * 44 + j + 1, i * 44 + j + 1) for i in range(n - 1) for j in range(43)]
    m = MATS.get('soot') or bpy.data.materials.new('soot')
    if 'soot' not in MATS:
        MATS['soot'] = m; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o, mx, tr, em, at_, sp = [N.new('ShaderNode' + x) for x in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'BsdfDiffuse', 'Attribute', 'SeparateColor')]; em.inputs[0].default_value = (*lin('#241c14'), 1); at_.attribute_name = 'col'
        L.new(at_.outputs['Color'], sp.inputs[0]); L.new(sp.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    mesh(V, F, m, p, cols=C, smooth=False)
    if not grass:
        for k in range(26): f, s = g.uniform(.0, 1.2), g.normal(0, .16); chunk(joint(p, at(f, s, .008)), g.uniform(.010, .022), mat(g.choice(['#1b1510', '#33281c', '#5b4a35']), 1), (1.3, .9, .6), seed=k)
        return
    for k in range(560):      # the blades: laid away from the muzzle, black near it
        f = g.uniform(-.06, 1.0) ** 1 * 1.65; s = g.normal(0, .15 + .24 * max(0, min(f, 1.4))); u = soot(f, s) + g.uniform(-.16, .16); edge = math.exp(-(s / (.24 + .33 * max(f, 0))) ** 2) * (1 if f < 1.2 else max(0, 1 - (f - 1.2) / .5))
        if g.random() > edge * 1.25: continue
        way = math.atan2(s, f + .35) + g.normal(0, .22); L_ = g.uniform(.09, .19) * (.55 if u > .4 else 1); d_ = X * math.cos(way) + Y * math.sin(way); c = g.choice(['#17120d', '#2b2118', '#3b2e1e']) if u > .34 else g.choice(['#45431f', '#524e24', '#383a1a']) if u > .14 else g.choice(['#4c5a24', '#59642c', '#3f4c1f', '#6a6c38'])
        b = at(f, s, .006); q = b + d_ * L_ + Vector((0, 0, g.uniform(.0, .035))); w = Vector((-d_.y, d_.x, 0)) * .0085; mesh([b - w, b + w, b + d_ * L_ * .6 + w * .8 + Vector((0, 0, .014)), b + d_ * L_ * .6 - w * .8 + Vector((0, 0, .014)), q], [(0, 1, 2, 3), (3, 2, 4)], mat(c, .9), p, smooth=False)


_L2 = np.random.default_rng(8).random((64, 64))
def noise2(x, y): i, j = int(math.floor(x)), int(math.floor(y)); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda a, b: _L2[a % 64, b % 64]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v
def burn(): bits.soft = lambda r, c: soft_(r, c, 8, 225); batch('burn', [('burn' if k else 'soot', lambda p, d=d, k=k: fan(p, d, k)) for k in (1, 0) for d in FIVE], 420, 300, 5, shadow=False, samples=10, plain='soft')


def hot(col, power):
    key = ('hot', col, power)
    if key not in MATS: m = MATS[key] = bpy.data.materials.new('h'); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(col), 1); e.inputs[1].default_value = power; m.node_tree.links.new(e.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
    return MATS[key]
def ember():
    def one(p, d, v):
        a = d * math.pi / 4; g = np.random.default_rng(20 + v); X = heading(a); Y = Vector((-X.y, X.x, 0))
        for k in range(80 if v else 64):
            f = abs(g.normal(.36, .34)) + .03; s = g.normal(0, .06 + .11 * f); q = X * f + Y * s; w = g.uniform(0, 6.28); L_ = g.uniform(.02, .065); e = Vector((math.cos(w), math.sin(w), 0)) * L_; n = Vector((-e.y, e.x, 0)).normalized() * g.uniform(.008, .017); z = Vector((0, 0, .01))
            mesh([q - e + z, q + n + z, q + e + z, q - n + z], [(0, 1, 2, 3)], hot(g.choice(['#ff7a1e', '#ff5510', '#ffa23c', '#e03a08']), 1.), p, smooth=False)
    bits.soft = lambda r, c: soft_(r, c, 6, 255); batch('ember', [('ember%d' % v, lambda p, d=d, v=v: one(p, d, v)) for v in (0, 1) for d in FIVE], 300, 220, 5, shadow=False, samples=8, plain='soft')


def recoil():
    """Two wheels and the trail driven back by the shot: earth turned out at the sides, grass torn."""
    def one(p, d):
        a = d * math.pi / 4; g = np.random.default_rng(4); X = heading(a); Y = Vector((-X.y, X.x, 0))
        for s0, wd, L0, L1 in ((-.29, .034, -.50, .22), (.29, .034, -.50, .22), (0, .045, -1.0, -.62)):
            for k in range(74):
                u = k / 73; f = L0 + (L1 - L0) * u; edge = min(1, u * 5, (1 - u) * 5)
                for t, c in ((0, '#6e5236'), (0, '#80623f')): q = X * (f + g.normal(0, .01)) + Y * (s0 + g.normal(0, .008)); w = wd * edge * g.uniform(.6, 1.05); mesh([q + (X * math.cos(j) * .022 + Y * math.sin(j) * w) + Vector((0, 0, .003)) for j in (0, 1.05, 2.1, 3.14, 4.19, 5.24)], [tuple(range(6))], mat(c, 1), p, smooth=False)
                for sd in (-1, 1):
                    if g.random() < .55 * edge + .1: q = X * f + Y * (s0 + sd * (wd + g.uniform(.008, .030))); chunk(joint(p, q + Vector((0, 0, .008))), g.uniform(.009, .019), mat(g.choice(['#8d6d46', '#a88659', '#75573a', '#6d7a36']), 1), (1.3, 1, .7), seed=int(g.integers(99)))
    bits.soft = lambda r, c: soft_(r, c, 6, 215); batch('recoil', [('recoil', lambda p, d=d: one(p, d)) for d in FIVE], 260, 190, 5, shadow=False, samples=10, plain='soft')


# ------------------------------------------------------------------ stones that fly out and stay lying
ROCK = {'brick': ['#9a5a40', '#a5664a', '#8b4f39'], 'gran': ['#a89c8c', '#998c7b', '#b9ae9c'], 'red': ['#a9573f', '#b5644a', '#9c4c38'], 'dark': ['#5c5a58', '#6a6764', '#4d4b49'], 'cane': ['#cfae5e', '#a5803e', '#7a5230']}
def rock(p, kind, k, rot, big):
    g = np.random.default_rng(k * 7 + 1); c = ROCK[kind][k % 3]; m = mat(c, .95, noise=.35, scale=16, bump=.5)
    if kind == 'cane':
        q = joint(p); q.rotation_euler = [R(x) for x in rot]; L_ = .11 * big; rod((-L_, 0, 0), (L_ * .5, 0, 0), .020, m, q, seg=7); [rod((L_ * .5, y, z), (L_ * 1.1, y * 1.6, z), .008, mat('#e6cf94', .9), q, r2=.002, seg=4) for y, z in ((-.010, .004), (.008, -.006), (.002, .010))]; return .02
    s = np.array(((.085, .060, .048), (.066, .056, .050), (.072, .046, .036))[k % 3]) * big; V = []; F = []
    pts = [(a * s[0] * g.uniform(.72, 1), b * s[1] * g.uniform(.72, 1), d * s[2] * g.uniform(.75, 1)) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)] + [(a * s[0] * g.uniform(.9, 1.08), g.uniform(-.4, .4) * s[1], g.uniform(-.4, .4) * s[2]) for a in (-1, 1)]
    import bmesh; b = bmesh.new(); [b.verts.new(q) for q in pts]; bmesh.ops.convex_hull(b, input=b.verts); me = bpy.data.meshes.new('r'); b.to_mesh(me); b.free(); me.materials.append(m); o = bpy.data.objects.new('r', me); link(o, p, (0, 0, 0), rot); return s[2]
def stones():
    kinds = list(ROCK); fly = [('fly_' + n, lambda p, n=n, k=k, i=i: rock(p, n, k, (i * 60 + 20, i * 47, i * 31), 1.)) for n in kinds for k in range(2) for i in range(6)]
    batch('fly', fly, 32, 32, 12, shadow=False, samples=16, ink=.5)
    def rest(p, n, k): j = joint(p); g = np.random.default_rng(k); h = rock(j, n, k, (g.uniform(-9, 9), g.uniform(-9, 9), g.uniform(0, 360)), 1. + .25 * (k % 2)); j.location = (*j.location[:2], h * .85); 
    batch('lie', [('lie_' + n, lambda p, n=n, k=k: rest(p, n, k)) for n in kinds for k in range(6)], 44, 40, 12, samples=16, ink=.5)
def grit():
    def one(p, n, v):
        g = np.random.default_rng(v + 60)
        for k in range(46):
            q = (g.normal(0, .26), g.normal(0, .26)); r = g.uniform(.010, .030) * (1.2 - .5 * min(1, math.hypot(*q) / .5)); chunk(joint(p, (*q, r * .5)), r, mat(ROCK[n][k % 3], 1), (1.25, .9, .7), (0, 0, g.uniform(0, 360)), seed=k)
    batch('grit', [('grit_' + n, lambda p, n=n, v=v: one(p, n, v)) for n in ROCK for v in range(2)], 170, 100, 5, samples=12, ink=.4)


if WHAT[:5] == 'smoke': smoke(int(WHAT[5]))
else: globals()[WHAT]()
for q in (TMP, TMP[:-3] + 'exr'):
    if os.path.exists(q): os.remove(q)
