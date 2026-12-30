"""What a finished building and a new age leave: trodden earth with chips and shavings, bamboo poles that come down, fresh sand, petals.  python3 town.py <outdir> <trod|sand|strewn|pole|petal>
Everything is modelled at the size of the game: one unit is one tile. Packed by packtown.py into assets/moments/town.png."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from bits import *
import bits, core as pa
from core import OUT, WHAT, TMP


def soft_(rgb, cov, steps=10, top=235):
    s = cov > .04; pal = palette_of([(rgb, s)], 22); d = ((rgb[:, :, None] - pal[None, None]) ** 2).sum(-1); out = np.zeros((*s.shape, 4), np.uint8); n = np.array([[0, 2], [3, 1]])[np.indices(s.shape)[0] % 2, np.indices(s.shape)[1] % 2] / 4 - .375
    al = np.clip(np.round(cov * 1.08 * steps + n * .6), 0, steps) / steps; out[..., :3] = pal[d.argmin(-1)]; out[..., 3] = al * top; return Image.fromarray(out)


_L2 = np.random.default_rng(8).random((64, 64))
def noise2(x, y): i, j = int(math.floor(x)), int(math.floor(y)); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); q = lambda a, b: _L2[a % 64, b % 64]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v

def hot(col, power):
    key = ('hot', col, power)
    if key not in MATS: m = MATS[key] = bpy.data.materials.new('h'); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(col), 1); e.inputs[1].default_value = power; m.node_tree.links.new(e.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
    return MATS[key]



def earth_mat(name, a, b):
    """Earth in two tones: the red of the colour is how much of it covers the ground, the green which tone."""
    if name in MATS: return MATS[name]
    m = MATS[name] = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o, mx, tr, em, at_, sp, cm = [N.new('ShaderNode' + x) for x in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'BsdfDiffuse', 'Attribute', 'SeparateColor', 'Mix')]
    cm.data_type = 'RGBA'; cm.inputs[6].default_value = (*lin(a), 1); cm.inputs[7].default_value = (*lin(b), 1); at_.attribute_name = 'col'
    L.new(at_.outputs['Color'], sp.inputs[0]); L.new(sp.outputs[1], cm.inputs[0]); L.new(cm.outputs[2], em.inputs[0]); L.new(sp.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m


def sheet_of_earth(p, sz, v, far, m, seed, thick=.9, fade=.30):
    n = 84; Rm = sz * .5 + far + .45; V, C = [], []; lim = np.linspace(-Rm, Rm, n)
    for i in range(n):
        for j in range(n):
            x, y = lim[i], lim[j]; a = math.atan2(y, x); box_ = max(abs(x), abs(y)) * .62 + math.hypot(x, y) * .38; s = seed + v * 9
            q = noise2(x * 2.4 + 11 + s, y * 2.4 + 7) * .6 + noise2(x * 6.5 + 3, y * 6.5 + s + 9) * .4; reach = sz * .5 + far * (.45 + .75 * noise2(math.cos(a) * 2.2 + 20 + s, math.sin(a) * 2.2 + 30))
            k = max(0, min(1, (reach - box_) / fade + (q - .5) * .9)) * min(1, .62 + .55 * q) * thick; t = noise2(x * 9 + s, y * 9 + 40) * .6 + noise2(x * 19 + 5, y * 19 + s) * .4; V.append((x, y, .003)); C.append((k, max(0, min(1, (t - .5) * 2.4 + .5)), 0))
    mesh(V, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)], m, p, cols=C, smooth=False)

def beside(sz, g, near=.16, wide=.20):
    """A place just outside the walls of a house of sz tiles."""
    q = sz * .5 + abs(g.normal(near, wide)); u = g.uniform(-1, 1) * (sz * .5 + .25); return [(q, u), (u, q), (-q, u), (u, -q)][int(g.choice(4, p=[.36, .36, .14, .14]))]

def shred(p, x, y, l, w, col, g, z=.008):
    a = g.uniform(0, 6.28); e = Vector((math.cos(a), math.sin(a), g.uniform(-.1, .25))) * l; m = Vector((-e.y, e.x, 0)).normalized() * w; c = Vector((x, -y, z)); mesh([c - e - m, c + e - m * .6, c + e + m * .7, c - e + m], [(0, 1, 2, 3)], mat(col, .9), p, smooth=False)


def trod():
    def one(p, sz, v):
        g = np.random.default_rng(sz * 4 + v); sheet_of_earth(p, sz, v, .62, earth_mat('trod', '#75563a', '#94724a'), 2, .92)
        for k in range(46 * sz): x, y = beside(sz, g); shred(p, x, y, g.uniform(.018, .045), g.uniform(.008, .016), str(g.choice(['#efd3a0', '#e2b97a', '#f6e2b8', '#c99a5c'])), g)
        for k in range(9 * sz): x, y = beside(sz, g, .20, .16); curl(joint(p, (x, -y, .03)), g.uniform(.03, .05), g.uniform(.018, .028), mat(str(g.choice(['#f3dcae', '#e8c78c'])), .8), .80, .006, (90, 0, g.uniform(0, 360)), 1.)
        for k in range(6 * sz): x, y = beside(sz, g, .22, .18); chunk(joint(p, (x, -y, .015)), g.uniform(.018, .034), mat(str(g.choice(['#b8693f', '#a89a84', '#c3beb2'])), .95), (1.2, .9, .6), (0, 0, g.uniform(0, 360)), seed=k)
        for k in range(1 + sz): x, y = beside(sz, g, .22, .12); a = g.uniform(0, 3.1); d = Vector((math.cos(a), math.sin(a), 0)) * g.uniform(.07, .14); c = Vector((x, -y, .022)); rod(c - d, c + d, .018, mat('#c9a052', .8), p, seg=7)      # ends sawn from the poles
    for sz in (1, 2, 3, 4): bits.soft = lambda r, c: soft_(r, c, 8, 240); w = int((sz + 2.1) * 128); batch('trod%d' % sz, [('trod%d' % sz, lambda p, v=v: one(p, sz, v)) for v in range(2)], w, w // 2 + 12, 2, shadow=False, samples=8, plain='soft')


def sand():
    def one(p, sz, v):
        g = np.random.default_rng(sz * 6 + v); sheet_of_earth(p, sz, v, .58, earth_mat('sand', '#a8824c', '#c39c60'), 5, .95, .22)
        for k in range(26 * sz): x, y = beside(sz, g, .22, .16); ball(g.uniform(.008, .016), mat(str(g.choice(['#f7e6c0', '#c9a468', '#b98f58'])), 1), p, (x, -y, .005), (1.4, 1, .4), seg=5)
    for sz in (1, 2, 3, 4): bits.soft = lambda r, c: soft_(r, c, 8, 225); w = int((sz + 2.1) * 128); batch('sand%d' % sz, [('sand%d' % sz, lambda p, v=v: one(p, sz, v)) for v in range(2)], w, w // 2 + 12, 2, shadow=False, samples=8, plain='soft')


PET = ('#f39a14', '#ffbf2e', '#e8641c', '#d23a26', '#ee7f5a')
def leaf(p, c, r, col, rot):
    """One petal: a small hollow leaf."""
    n = 5; V, F = [], []
    for i in range(n + 1):
        u = i / n; w = math.sin(min(1, u * 1.12 + .06) * math.pi) ** .7 * .62
        for j in (-1, 0, 1): V.append(((u - .5) * 2 * r, j * w * r, r * (.42 * (u - .5) ** 2 * 2 + (.22 if j else 0))))
    for i in range(n):
        for j in range(2): F.append((i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1))
    q = joint(p, c); q.rotation_euler = [R(a) for a in rot]; mesh(V, F, mat(col, .7), q)

def strewn():
    def one(p, sz, v):
        g = np.random.default_rng(sz * 3 + v + 60)
        for k in range(105 * sz): x, y = beside(sz, g, .26, .26); leaf(p, (x, -y, .012), g.uniform(.026, .040), PET[int(g.choice(5, p=[.34, .28, .16, .12, .10]))], (g.uniform(-25, 25), g.uniform(-25, 25), g.uniform(0, 360)))
    for sz in (1, 2, 3, 4): w = int((sz + 2.4) * 128); batch('strewn%d' % sz, [('strewn%d' % sz, lambda p, v=v: one(p, sz, v)) for v in range(2)], w, w // 2 + 12, 2, shadow=False, samples=8, ink=0, cut=.34)

def petal():
    batch('petal', [('petal', lambda p, k=k, c=c: leaf(p, (0, 0, 0), .040, PET[c], (k * 45 + 10, 30 * math.sin(k * 1.3), k * 28 + c * 70))) for c in (0, 1, 3) for k in range(8)], 20, 20, 8, shadow=False, samples=8, ink=0, cut=.4)


NP = 9
def pole():
    """A bamboo of the scaffold is let go: it stands, leans, falls and lies. Four ways out (screen: down left and down right, each a little to one side), nine pictures each; the last stays."""
    import random
    def one(p, w, i):
        u = i / (NP - 1); a = R(90) * (u ** 1.7); way = (R(62), R(118), R(-28), R(28))[w]; d = Vector((math.cos(way), -math.sin(way), 0)); L = 1.28; r = .026; e = d * math.sin(a) + Vector((0, 0, math.cos(a))); o = Vector((0, 0, r * 1.1)); c = mat(('#c9a04c', '#b98d3e', '#d4b060', '#c2983f')[w], .7)
        rod(o, o + e * L, r, c, p, r2=r * .8, seg=8)
        for k in range(1, 5): q = o + e * (k * .26); rod(q - e * .010, q + e * .010, r * 1.25, mat('#8c6d33', .8), p, seg=8)
        for z in (.52, 1.02): q = o + e * z; ball(r * 1.55, mat('#a98a58', .95), p, q, (1, 1, .8), seg=8); rod(q, q + Vector((d.y * .05, -d.x * .05, -.07 * math.cos(a) - .02)), .008, mat('#a98a58', .95), p, seg=5)      # the cord it was tied with
    batch('pole', [('pole', lambda p, w=w, i=i: one(p, w, i)) for w in range(4) for i in range(NP)], 290, 210, NP, ay=122, samples=12, colours=32)


globals()[WHAT]()
for q in (TMP, TMP[:-3] + 'exr'):
    if os.path.exists(q): os.remove(q)
