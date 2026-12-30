"""What a burnt house leaves, a matchlock's singed grass, sparks, and the glitter of a shot on the water.  python3 fire3.py <outdir> <ribs1|ribs2|ribs3|ribs4|scorch|singe|spark|glint>
Everything is modelled at the size of the game: one unit is one tile. Packed by pack3.py into assets/moments/embers.png."""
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


def soot_mat():
    m = MATS.get('soot') or bpy.data.materials.new('soot')
    if 'soot' not in MATS:
        MATS['soot'] = m; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o, mx, tr, em, at_, sp = [N.new('ShaderNode' + x) for x in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'BsdfDiffuse', 'Attribute', 'SeparateColor')]; em.inputs[0].default_value = (*lin('#140f0b'), 1); at_.attribute_name = 'col'
        L.new(at_.outputs['Color'], sp.inputs[0]); L.new(sp.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    return m


# ------------------------------------------------------------------ black ribs: what the fire leaves of posts, beams and rafters
COAL = ['#1c1714', '#241d18', '#15110f', '#2c241e']; ASH = ['#8b837a', '#a39b90', '#6e675f']
def beam(p, a, b, r, g, glow, snapped=True):
    """A burnt beam: thinner where the fire ate, cracked across, ash on top, its end a black point. glow: only the embers in its cracks."""
    a, b = Vector(a), Vector(b); n = 7; d = b - a; L_ = d.length; side = Vector((.6, -.6, .3)).normalized()
    pts = [a.lerp(b, i / n) + Vector([g.normal(0, r * .22) for _ in range(3)]) for i in range(n + 1)]; rad = [r * g.uniform(.72, 1.08) for _ in range(n)] + [r * (.18 if snapped else .8)]
    if not glow:
        tube(pts, rad, mat(COAL[int(g.integers(4))], .95, noise=.5, scale=22, bump=.5), p, seg=7)
        for i in range(n): q = pts[i].lerp(pts[i + 1], .5); ball(rad[i] * .75, mat(ASH[int(g.integers(3))], 1), p, q + Vector((0, 0, rad[i] * .55)), (1, 1, .35), seg=6) if g.random() < .33 else None
    else:
        [g.random() for _ in range(3)]
        for k in range(int(5 + 9 * L_)):
            u = g.uniform(0, .75) ** 1.5; q = a.lerp(b, u) + side * r * .98 + Vector((0, 0, g.uniform(-.4, .5) * r)); w = g.uniform(.008, .020); l = g.uniform(.012, .035); e = d.normalized() * l; s_ = RIGHT * w if abs(d.normalized().z) > .5 else Vector((0, 0, w))
            mesh([q - e, q + s_, q + e, q - s_], [(0, 1, 2, 3)], hot(['#ff7a1e', '#ff5510', '#ffa23c', '#d23606'][int(g.integers(4))], 1.), p, smooth=False)


def ribs(sz):
    def one(p, v, glow):
        g = np.random.default_rng(sz * 10 + v); h = sz * .5 - .16; H = .42 + .17 * sz; r = .026 + .006 * sz; G_ = lambda x, y, z: (x, -y, z)
        posts = [(-h, -h), (h, -h), (-h, h), (h, h)] + ([(0, -h), (-h, 0), (h, 0), (0, h)] if sz > 1 else []) + ([(-h * .4, -h * .3), (h * .4, h * .2)] if sz > 2 else [])
        for k, (x, y) in enumerate(posts):
            back = (x + y) < 0; tall = H * (g.uniform(.75, 1.15) if back else g.uniform(.25, .62)); lx, ly = g.normal(0, .09), g.normal(0, .09)
            if g.random() < .16 and k > 3: continue
            beam(p, G_(x + g.normal(0, .03), y + g.normal(0, .03), -.03), G_(x + lx, y + ly, tall), r, np.random.default_rng(sz * 100 + k + v * 50), glow)
        for k in range(1 + sz):      # rafters come down, one end on the heap, the other against what still stands
            q = g.uniform(0, 6.28); x0, y0 = h * .95 * math.cos(q), h * .95 * math.sin(q); x1, y1 = -x0 * g.uniform(-.1, .5) + g.normal(0, .1), -y0 * g.uniform(-.1, .5) + g.normal(0, .1); beam(p, G_(x0, y0, .03), G_(x1, y1, g.uniform(.22, .30 + .13 * sz)), r * .72, np.random.default_rng(sz * 100 + k + 20 + v * 50), glow)
        if sz > 1: beam(p, G_(-h, -h, H * .72), G_(h * .55, -h * .98, H * .52), r * .8, np.random.default_rng(sz * 7 + v), glow)      # a wall plate still hangs at the back
        for k in range(7 * sz):      # charred lumps, some with fire in them
            x, y = g.uniform(-h, h), g.uniform(-h, h); s = g.uniform(.03, .065)
            if not glow: chunk(joint(p, G_(x, y, s * .5)), s, mat(COAL[k % 4], 1, noise=.3, scale=16), (1.4, 1, .6), (0, 0, g.uniform(0, 360)), seed=k)
            else:
                for j in range(4): q = Vector(G_(x, y, s * .9)) + Vector((g.normal(0, .035), g.normal(0, .035), 0)); w = g.uniform(.009, .022); mesh([q - RIGHT * w * 1.5, q + Vector((0, 0, w)), q + RIGHT * w * 1.5, q - Vector((0, 0, w))], [(0, 1, 2, 3)], hot(['#ff7a1e', '#ff5510', '#ffa23c', '#d23606'][int(g.integers(4))], 1.), p, smooth=False)
    w, hh = int(sz * 128 + 70), int(sz * 64 + 90 + 40 * sz)
    batch('ribs%d' % sz, [('ribs%d' % sz, lambda p, v=v: one(p, v, False)) for v in range(2)], w, hh, 2, ay=hh - int(sz * 32) - 24, samples=14, colours=40, ink=.5)
    bits.soft = lambda r, c: soft_(r, c, 6, 255); batch('ribglow%d' % sz, [('ribglow%d' % sz, lambda p, v=v: one(p, v, True)) for v in range(2)], w, hh, 2, ay=hh - int(sz * 32) - 24, shadow=False, samples=8, plain='soft')


# ------------------------------------------------------------------ scorched ground round the house: soot that thins outward in tongues, ash, burnt straw
def scorch():
    def one(p, sz, v):
        n = 84; Rm = sz * .5 + .95; g = np.random.default_rng(sz * 4 + v); V, C, F = [], [], []; lim = np.linspace(-Rm, Rm, n)
        for i in range(n):
            for j in range(n):
                x, y = lim[i], lim[j]; a = math.atan2(y, x); box_ = max(abs(x), abs(y)) * .55 + math.hypot(x, y) * .45; q = noise2(x * 2.6 + 11 + v * 9, y * 2.6 + 7) * .6 + noise2(x * 7 + 3, y * 7 + v * 5 + 9) * .4; reach = sz * .5 + .26 + .62 * noise2(math.cos(a) * 2.2 + 20 + v * 3, math.sin(a) * 2.2 + 30)
                k = max(0, min(1, (reach - box_) / .30 + (q - .5) * .9)) * min(1, .72 + .45 * q); V.append((x, y, .003)); C.append((k, k, k))
        F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(n - 1) for j in range(n - 1)]; mesh(V, F, soot_mat(), p, cols=C, smooth=False)
        for k in range(90 * sz):
            a = g.uniform(0, 6.28); q = (sz * .5 + g.normal(.14, .20)); x, y = max(-q, min(q, q * 1.3 * math.cos(a))), max(-q, min(q, q * 1.3 * math.sin(a)))
            if g.random() < .55: l = g.uniform(.03, .08); w = g.uniform(0, 6.28); e = Vector((math.cos(w), math.sin(w), 0)) * l; m = Vector((-e.y, e.x, 0)).normalized() * .007; c = Vector((x, y, .008)); mesh([c - e - m, c + e - m, c + e + m, c - e + m], [(0, 1, 2, 3)], mat(str(g.choice(['#17120d', '#2b2118', '#4a3a24', '#6b5530'])), .9), p, smooth=False)
            else: ball(g.uniform(.010, .026), mat(ASH[k % 3], 1), p, (x, y, .006), (1.5, 1, .25), seg=6)
    for sz in (1, 2, 3, 4): bits.soft = lambda r, c: soft_(r, c, 8, 215); w = int((sz + 1.9) * 128); batch('scorch%d' % sz, [('scorch%d' % sz, lambda p, v=v: one(p, sz, v)) for v in range(2)], w, w // 2 + 8, 2, shadow=False, samples=8, plain='soft')


# ------------------------------------------------------------------ before a matchlock: a lick of soot, singed blades, the burnt wad with a spark left in it
def singe():
    def one(p, v, glow):
        g = np.random.default_rng(v + 5)
        if not glow:
            for k in range(64):
                a = g.uniform(0, 6.28); q = abs(g.normal(0, .12)); c = Vector((q * math.cos(a) * 1.3, q * math.sin(a), .006)); w = g.uniform(0, 6.28); l = g.uniform(.025, .065); e = Vector((math.cos(w), math.sin(w), .15)) * l; m = Vector((-e.y, e.x, 0)).normalized() * .0085; mesh([c - m, c + m, c + e], [(0, 1, 2)], mat(str(g.choice(['#17120d', '#2b2118', '#3b2e1e', '#4d4222'])), .9), p, smooth=False)
        for k in range(3):
            c = Vector((g.normal(.05, .10), g.normal(0, .09), .016)); s = g.uniform(.016, .026)
            if not glow: chunk(joint(p, c), s, mat(str(g.choice(['#8a7a5c', '#3a3026', '#a59372'])), 1), (1.3, 1, .7), (0, 0, g.uniform(0, 360)), seed=k)
            else: q = c + Vector((0, 0, s)); w = s * .7; mesh([q - RIGHT * w, q + Vector((0, 0, w)), q + RIGHT * w, q - Vector((0, 0, w))], [(0, 1, 2, 3)], hot('#ff7a1e', 1.), p, smooth=False)
    batch('singe', [('singe', lambda p, v=v: one(p, v, False)) for v in range(3)], 90, 60, 3, shadow=False, samples=8, ink=0, cut=.4)
    bits.soft = lambda r, c: soft_(r, c, 6, 255); batch('singeglow', [('singeglow', lambda p, v=v: one(p, v, True)) for v in range(3)], 90, 60, 3, shadow=False, samples=8, plain='soft')


def spark():
    def one(p, k): r = (.012, .016, .020, .026)[k % 4]; q = joint(p); q.rotation_euler = (R(30 * k), R(25 * k), R(50 * k)); ball(r, hot(('#ffd27a', '#ffae3c', '#ff8a24', '#ff6a14')[k // 4], 1.), q, (0, 0, 0), (1.5, .8, .8), seg=6)
    bits.soft = lambda r, c: soft_(r, c, 5, 255); batch('spark', [('spark', lambda p, k=k: one(p, k)) for k in range(16)], 16, 16, 8, shadow=False, samples=8, plain='soft')


def glint():
    """Light on moving water: bright lenses, long across the view, close together below the fire and thin farther toward the eye. Three pictures."""
    def one(p, v):
        g = np.random.default_rng(v + 40); near = Vector((.7071, -.7071, 0))
        for k in range(210):
            f = g.random() ** 1.25 * 2.3 - .25; s = g.normal(0, .10 + .13 * max(0, f)); u = max(0, 1 - f / 2.2); l = g.uniform(.03, .11) * (.6 + .7 * u); w = g.uniform(.012, .030); c = near * f + RIGHT * s + Vector((0, 0, .004)); e, m = RIGHT * l, near * w
            if g.random() > .25 + .9 * u: continue
            mesh([c - e, c - e * .4 + m, c + e * .5 + m, c + e, c + e * .4 - m, c - e * .5 - m], [tuple(range(6))], hot(('#fff0b8', '#ffd070', '#ffa23c', '#ff7a1e')[min(3, int((1 - u) * 3 + g.random() * 1.4))], 1.), p, smooth=False)
    bits.soft = lambda r, c: soft_(r, c, 6, 255); batch('glint', [('glint', lambda p, v=v: one(p, v)) for v in range(3)], 170, 220, 3, ay=30, shadow=False, samples=8, plain='soft')


NC = 13
def column():
    """A great ball falls into the water. Thin jets shoot up out of a white foot, tear into drops and come down as spray. Thirteen pictures."""
    W_ = ('#ffffff', '#eef8f7', '#d8ecec', '#bfdde2')
    def one(p, i):
        T = i / (NC - 1) * 1.10 + .03; g = np.random.default_rng(3)
        for k in range(30):      # the jets
            h = g.random() ** .8; v = 1.7 + 3.3 * h; a = g.uniform(0, 6.28); out = .05 + .26 * (1 - h); t1 = T - g.uniform(0, .05); t0 = t1 - (.24 - .06 * h); pts, rad = [], []; r0 = g.uniform(.030, .062)
            for j in range(7):
                t = t0 + (t1 - t0) * j / 6; z = v * t - 4.6 * t * t; q = .03 + out * max(t, 0) * 1.5
                if t > 0 and z > 0: pts.append((q * math.cos(a), q * math.sin(a), z)); rad.append(max(.003, r0 * (1 - .82 * j / 6) * max(.12, 1 - T * 1.05)))
            if len(pts) > 2 and T < .74: tube(pts, rad, mat(W_[k % 4], .5), p, seg=6)
        for k in range(620):      # the drops
            h = g.random() ** 1.15; v = 1.1 + 4.0 * h; a = g.uniform(0, 6.28); out = g.uniform(.03, .15) + .34 * (1 - h) * g.random(); t = T - g.uniform(0, .12); z = v * t - 4.6 * t * t; q = .04 + out * t * 1.7 + g.uniform(0, .05); r = g.uniform(.006, .017) * (1.15 - .3 * T); vz = v - 9.2 * t
            if t > 0 and z > 0: ball(r, mat(W_[int(g.integers(4))], .5), p, (q * math.cos(a), q * math.sin(a), z), (.8, .8, 1 + min(2.2, abs(vz) * .7)), seg=5)
        for k in range(150):      # the crown and the broken water at its foot
            a = g.uniform(0, 6.28); v = g.uniform(.5, 1.3); t = T - g.uniform(0, .05); z = v * t - 3.4 * t * t; q = .13 + 1.0 * t * g.uniform(.5, 1.1)
            if t > 0 and z > 0: ball(g.uniform(.008, .018), mat(W_[k % 4], .5), p, (q * math.cos(a), q * math.sin(a), z), (1, 1, 1.4), seg=5)
            elif T < .8: q = (.10 + .5 * min(1, T * 1.8)) * g.random() ** .5; ball(g.uniform(.012, .034) * (1 - T), mat(W_[k % 4], .6), p, (q * math.cos(a), q * math.sin(a), .004), (1.9, 1.2, .25), seg=6)
    bits.soft = lambda r, c: soft_(r, c, 6, 245); batch('column', [('column', lambda p, i=i: one(p, i)) for i in range(NC)], 110, 190, 7, ay=160, shadow=False, samples=12, plain='soft')


ribs(int(WHAT[4])) if WHAT[:4] == 'ribs' else globals()[WHAT]()
for q in (TMP, TMP[:-3] + 'exr'):
    if os.path.exists(q): os.remove(q)
