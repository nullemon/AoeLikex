"""The small moving things: arrows, chips, sparks, hoof dust, blood, the rally flag, order markers, selection rings and carried loads.

    python3 tools/blender/bits.py <outdir> <batch>      one of BATCHES (a few seconds to a minute each)
    python3 tools/blender/bits.py <outdir> pack         all batches in <outdir> -> assets/sprites/bits.png and bits.json

A batch is one picture with many small models side by side. The camera has no perspective, so each looks exactly as if it stood alone.
bits.json: name -> list of [x, y, w, h, ax, ay] in sprite pixels. js/bits.js draws them.
"""
from core import *
from core import OUT, WHAT, SPR, TMP
import core as pa

G = Vector((-.7071, .7071, 0)); RIGHT = Vector((.7071, .7071, 0))
heading = lambda a: Vector((math.cos(a), -math.sin(a), 0))       # a: direction on the game map (x right-down, y left-down)


def batch(name, items, cw, ch, cols, shadow=True, ax=None, ay=None, samples=16, colours=48, cut=.5, plain=False, ink=.4, before=None):
    """items: list of (sprite name, function(parent)). Each gets a cell of cw x ch sprite pixels with its foot at (ax, ay)."""
    ax, ay = cw // 2 if ax is None else ax, ch // 2 if ay is None else ay; rows = -(-len(items) // cols); w, h = cw * cols, ch * rows; w += w % 2; h += h % 2
    pa.INK = ink; g = scene(w, h, ax, ay); s = bpy.context.scene; s.cycles.samples = samples; s.render.threads_mode = 'FIXED'; s.render.threads = 2
    if before: before()      # materials that several models share belong to this scene
    for k, (_, fn) in enumerate(items): fn(joint(None, RIGHT * (k % cols * cw / PPU) + G * (-(k // cols) * ch / PPU * 2)))
    if shadow: rgb, cov, sh = render_layers(g, w, h)
    else:
        g.hide_render = True; a = shot(w, h) if plain else deepen(shot(w, h), w, h); so = a[..., 3:] / 255; red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3))
        cov = red(so); rgb = red(a[..., :3] * so) / np.maximum(cov, 1e-4); cov = cov[..., 0]; sh = 0 * cov
    if plain == 'soft': im = soft(rgb, cov)
    else:
        keep = cov >= cut
        if not plain: rgb, keep = crisp(rgb, np.where(keep, 1., 0.))
        im = sprite(np.clip(rgb, 0, 255), keep, sh, palette_of([(rgb, keep)], colours))
    save(name, items, im, cw, ch, cols, ax, ay)


def soft(rgb, cov, steps=6):
    """Dust: few colours, and a few flat steps of transparency instead of a smooth blur."""
    s = cov > .06; pal = palette_of([(rgb, s)], 14); d = ((rgb[:, :, None] - pal[None, None]) ** 2).sum(-1); out = np.zeros((*s.shape, 4), np.uint8)
    n = np.array([[0, 2], [3, 1]])[np.indices(s.shape)[0] % 2, np.indices(s.shape)[1] % 2] / 4 - .375; al = np.clip(np.round(cov * 1.25 * steps + n * .7), 0, steps) / steps
    out[..., :3] = pal[d.argmin(-1)]; out[..., 3] = al * 215; return Image.fromarray(out)


def save(name, items, im, cw, ch, cols, ax, ay):
    cells = []
    for k, (n, _) in enumerate(items):
        x, y = k % cols * cw, k // cols * ch; c = im.crop((x, y, x + cw, y + ch)); b = c.getchannel('A').getbbox()
        if not b: print('EMPTY', n, k); b = (0, 0, 1, 1)
        if b[0] == 0 or b[1] == 0 or b[2] == cw or b[3] == ch: print('CLIPPED', n, k, b)
        cells.append([n, x + b[0], y + b[1], b[2] - b[0], b[3] - b[1], ax - b[0], ay - b[1]])
    im.save(os.path.join(OUT, name + '.batch.png')); json.dump(cells, open(os.path.join(OUT, name + '.batch.json'), 'w'))
    v = Image.new('RGBA', im.size, (98, 128, 58, 255)); v.alpha_composite(im); k = 2 if im.width < 900 else 1; v.resize((im.width * k, im.height * k), 0).convert('RGB').save(os.path.join(OUT, name + '_view.png')); print('done', name, im.size)


# ------------------------------------------------------------------ arrows
MAN = .86          # people were drawn smaller later on; what they carry, shoot and shed follows them
LEN = .56 * MAN
def arrow(par, a, pitch, tip=0., head=True, spin=.5, bury=0., pale=False):
    """Bamboo shaft, leaf-shaped iron point, three barred feathers. tip: where along the arrow the parent's origin lies, measured from the point.
    pale: for the arrow in flight, lighter and a little thicker, so that one can follow it with the eye."""
    d = heading(a) * math.cos(pitch) + Vector((0, 0, math.sin(pitch))); up = Vector((0, 0, 1)); sd = d.cross(up).normalized() if abs(d.z) < .99 else Vector((0, 1, 0)); up = sd.cross(d)
    P = lambda t, u=0., v=0.: d * (tip - t) + sd * u + up * v          # t: distance back from the point
    f = 1.25 if pale else 1.; sh = mat('#ffe0a0' if pale else '#c89a58', .7); dark = mat('#a86a34' if pale else '#4a2c18', .8); iron = mat('#a9b0ba', .35, .55); top = .11 if head else bury
    rod(P(top), P(LEN), .0122 * f, sh, par, seg=8)
    for t in (top + .025, LEN - .205, LEN - .02): rod(P(t), P(t + .022), .0150 * f, dark, par, seg=8)
    if head:
        w = .030; v = [P(0), P(.060, w), P(.060, -w), P(.115, .010), P(.115, -.010), P(.055, 0, .014), P(.055, 0, -.014)]
        mesh(v, [(0, 1, 5), (1, 3, 5), (3, 4, 5), (4, 2, 5), (2, 0, 5), (1, 0, 6), (3, 1, 6), (4, 3, 6), (2, 4, 6), (0, 2, 6)], iron, par, smooth=False); rod(P(.10), P(.14), .013, iron, par, seg=8)
    for k in range(3):
        b = spin + k * 2.094; V = []; C = []; n = 6
        for i in range(n + 1):
            t = LEN - .185 + .165 * i / n; h = .013 + .036 * math.sin(math.pi * min(1, .12 + i / n * .80)) ** .8; V += [P(t, .008 * math.cos(b), .008 * math.sin(b)), P(t + .012, h * math.cos(b), h * math.sin(b))]; c = lin('#c9a98a' if pale else '#5a4030') if i % 3 == 1 else lin('#fffaf0' if pale else '#f1e8d2'); C += [tuple(x * .8 for x in c), c]
        mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat('#ffffff', .8, vcol=True), par, cols=C, smooth=False)


NH, PITCH = 32, (-60, -35, -12, 12, 35, 60)
# the arrow's middle is its anchor
def arrows(): batch('arrows', [('arrow', lambda p, h=h, q=q: arrow(p, 2 * math.pi * h / NH, R(q), tip=LEN / 2, pale=True)) for q in PITCH for h in range(NH)], 58, 58, 16, shadow=False, samples=8, cut=.36)


def stuck():
    def one(p, k):
        a = 2 * math.pi * k / 16; q = R(-58 - 9 * math.sin(k * 2.7)); arrow(p, a, q, tip=.10, head=False, bury=.09, spin=k)
        for j in range(7): b = j * .9 + k; r = rnd.uniform(.010, .022); ball(r, mat(rnd.choice(['#7a5a38', '#5f452b', '#8d6b45']), 1), p, (.036 * math.cos(b), .036 * math.sin(b), .003), (1.2, 1, .7), seg=6)
    batch('stuck', [('stuck', lambda p, k=k: one(p, k)) for k in range(16)], 120, 96, 8, ax=50, ay=62, cut=.36)


def wall(): batch('wall', [('wall', lambda p, h=h: arrow(p, 2 * math.pi * h / 16, R(-14 - 6 * math.sin(h * 2.1)), tip=.10, head=False, bury=.10, spin=h)) for h in range(16)], 100, 100, 8, shadow=False, samples=8, cut=.36)


# ------------------------------------------------------------------ chips
def chunk(p, r, m, sc=(1, 1, 1), rot=(0, 0, 0), seed=0):
    q = random.Random(seed); v = []; f = []; S, N = 6, 3
    for i in range(N + 1):
        for s in range(S): t, a = math.pi * i / N, 2 * math.pi * s / S + i * .5; k = r * q.uniform(.75, 1.15); v.append((k * sc[0] * math.sin(t) * math.cos(a), k * sc[1] * math.sin(t) * math.sin(a), k * sc[2] * math.cos(t)))
    for i in range(N):
        for s in range(S): f.append((i * S + s, (i + 1) * S + s, (i + 1) * S + (s + 1) % S, i * S + (s + 1) % S))
    return mesh(v, f, m, p, rot=rot, smooth=False)


def curl(p, w, r, m, turns=.42, thick=.007, rot=(0, 0, 0), wave=0.):
    """A thin plate bent round: bark peeled from the trunk, a shaving from the adze."""
    n = 9; V = []; q = joint(p); q.rotation_euler = [R(x) for x in rot]
    for i in range(n):
        a = 2 * math.pi * turns * (i / (n - 1) - .5); k = 1 + .10 * math.sin(i * 2.3 + wave)
        for rr in (r, r - thick):
            for s in (-1, 1): V.append((s * w / 2 * k, rr * math.sin(a), rr * math.cos(a) - r * .8))
    F = []
    for i in range(n - 1): a, b = i * 4, i * 4 + 4; F += [(a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3), (a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1)]
    F += [(0, 2, 3, 1), (n * 4 - 4, n * 4 - 3, n * 4 - 1, n * 4 - 2)]; mesh(V, F, m, q, smooth=False)


def wedge(p, l, w, t, m, m2, r):
    """The chip an axe throws: thick where the blade went in, thin where it broke off, pale inside, brown on the bark side."""
    q = joint(p); q.rotation_euler = [R(x) for x in r]; v = [(-l / 2, -w / 2, 0), (-l / 2, w / 2, 0), (l * .30, w * .42, 0), (l / 2, 0, .001), (l * .24, -w * .50, 0), (-l / 2, -w / 2, t), (-l / 2, w / 2, t * .9), (l * .12, w * .40, t * .45), (l * .05, -w * .44, t * .5)]
    mesh(v, [(5, 8, 7, 6), (7, 8, 4, 3, 2), (0, 5, 6, 1), (1, 6, 7, 2), (0, 4, 8, 5)], m, q, smooth=False); mesh(v[:5], [(0, 1, 2, 3, 4)], m2, q, smooth=False)


KINDS = {}
def chips():
    pale = warm = brown = dark = None
    def paints(): nonlocal pale, warm, brown, dark; pale, warm, brown, dark = mat('#ecc98c', .8), mat('#d9a864', .8), mat('#7a5233', .9), mat('#573821', .95)
    def wood(p, r, k): wedge(p, .098, .056, .026, pale, brown, r)
    def splint(p, r, k): q = joint(p); q.rotation_euler = [R(x) for x in r]; rod((-.066, 0, 0), (.02, .004, 0), .0085, pale, q, r2=.010, seg=5); rod((.02, .004, 0), (.074, -.004, .004), .010, warm, q, r2=.002, seg=5)
    def bark(p, r, k): curl(p, .082, .036, brown, .36, .011, r); curl(p, .070, .0245, mat('#c98f58', .9), .32, .004, r)
    def shaving(p, r, k): curl(p, .030, .030, pale, .80, .005, r, 1.)
    def stone(p, r, k): chunk(p, .030, mat('#c3beb2', .9), (1.25, .9, .75), r, 3)
    def flake(p, r, k): chunk(p, .036, mat('#d8d4c8', .85), (1.35, .75, .26), r, 21)
    def pebble(p, r, k): chunk(p, .019, mat('#9b8f7c', .95), (1.1, .9, .8), r, 4)
    def ore(p, r, k): chunk(p, .030, mat('#6b6668', .5, .3), (1.2, .9, .8), r, 5); chunk(p, .021, mat('#b4562c', .9), (1.2, .8, .9), r, 6)
    def rust(p, r, k): chunk(p, .027, mat('#a4502c', .95), (1.3, .8, .4), r, 27)
    def clod(p, r, k): chunk(p, .031, mat('#7c5a38', 1), (1.1, 1, .8), r, 8); chunk(joint(p, (.018, .012, .006)), .017, mat('#8f6c46', 1), (1, 1, .8), r, 9)
    def turf(p, r, k):
        q = joint(p); q.rotation_euler = [R(x) for x in r]; chunk(q, .034, mat('#6e4e30', 1), (1.15, 1, .6), (0, 0, 0), 12)
        for j in range(7): a = j * 2.4; x, y = .019 * math.cos(a) * (j % 3) / 1.6, .019 * math.sin(a) * (j % 3) / 1.6; rod((x, y, .010), (x * 1.9, y * 1.9, .052 + .012 * (j % 2)), .0075, mat('#7fa03e' if j % 2 else '#5f8432', .8), q, r2=.002, seg=4)
    def leaf(p, r, k): mesh([(-.05, 0, 0), (0, -.024, .010), (0, .024, .010), (.05, 0, 0)], [(0, 1, 2), (1, 3, 2)], mat('#6f9c3c', .7), p, rot=r, smooth=False)
    def dry(p, r, k): mesh([(-.046, 0, 0), (0, -.022, .014), (0, .022, .014), (.046, 0, 0)], [(0, 1, 2), (1, 3, 2)], mat('#a98c3c', .8), p, rot=r, smooth=False)
    def straw(p, r, k): box(.115, .013, .010, (0, 0, 0), mat('#dcb65a', .8), p, r)
    def ear(p, r, k):
        q = joint(p); q.rotation_euler = [R(x) for x in r]; g = mat('#e8b440', .7); rod((-.075, 0, 0), (.0, 0, 0), .0065, mat('#cfae5c', .8), q, seg=4)
        for j in range(6): ball(.0135, g, q, (.004 + j * .0125, .009 * (-1) ** j, 0), (1.5, .8, .8), seg=6)
    def seed(p, r, k):
        for j in range(3): a = j * 2.1 + k * .8; ball(.0105, mat('#f0c860', .6), p, (.020 * math.cos(a), .020 * math.sin(a), .008 * j), (1.4, 1, .9), seg=6)
    def brick(p, r, k): chunk(p, .034, mat('#b8693f', .95), (1.2, .9, .7), r, 11)
    def hide(p, r, k): curl(p, .062, .050, mat('#b98a56', .85), .20, .010, r); curl(p, .062, .052, mat('#8c2f1e', .8), .10, .004, r)
    def shaft(p, r, k):
        q = joint(p); q.rotation_euler = [R(x) for x in r]; rod((-.085, 0, 0), (.055, 0, 0), .0115, mat('#c89a58', .7), q, seg=6); rod((.055, 0, 0), (.085, .008, 0), .0095, mat('#efd9a4', .8), q, r2=.002, seg=5)
        for j in (0, 1, 2): a = j * 2.09; mesh([(-.085, 0, 0), (-.020, 0, 0), (-.035, .034 * math.cos(a), .034 * math.sin(a)), (-.085, .034 * math.cos(a), .034 * math.sin(a))], [(0, 1, 2, 3)], mat('#f1e8d2', .8), q, smooth=False)
    KINDS.update((f.__name__, f) for f in (wood, splint, bark, shaving, stone, flake, pebble, ore, rust, clod, turf, leaf, dry, straw, ear, seed, brick, hide, shaft))
    it = [(n, lambda p, f=f, k=k: f(p, (k * 45 + 20, k * 67, k * 45), k)) for n, f in KINDS.items() for k in range(8)]
    batch('chips', it, 24, 24, 16, shadow=False, samples=16, cut=.34, ink=.2, colours=64, before=paints)


# ------------------------------------------------------------------ sparks
def sparks():
    def glow(c, e): m = mat(c, .8); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = e; b.inputs['Base Color'].default_value = (0, 0, 0, 1); return m
    def one(p, v, i, n, size, core, fall, up, N):
        """Glowing splinters of iron: each flies its own arc, cools from white over yellow to red and is gone. No star, no ball of light."""
        q = random.Random(v * 9 + n); hot, warm, red = glow('#fff3c4', 1), glow('#ffbe48', 1), glow('#d9571c', .9); t = (i + .6) / N
        for k in range(n):
            a, z = q.uniform(0, 6.28), q.uniform(*up); sp = q.uniform(.25, 1) ** 1.3 * size; life = q.uniform(.35, 1.05); d = Vector((math.cos(a) * (1 - .5 * abs(z)), math.sin(a) * (1 - .5 * abs(z)), z)) * sp
            if t > life or i == 0: continue
            pos = lambda u: d * (u ** .62) - Vector((0, 0, fall)) * u * u; u0 = max(0, t - .17 * (1.15 - t)); m = hot if t < life * .4 else warm if t < life * .75 else red; rod(pos(u0), pos(t), .003, m, p, r2=.0105 * (1.2 - .6 * t / life), seg=5)
        if i == 0: w = Vector((math.cos(1.9 * v + .4), math.sin(1.9 * v + .4), .5 - .4 * v)) * core * 1.9; rod(-w, w * .1, .003, hot, p, r2=.0125, seg=5); rod(w * .1, w, .0125, hot, p, r2=.003, seg=5)      # the glint along the edges, not a flash
    # spark: the pick on a hard stone. clash: iron on iron
    batch('sparks', [('spark', lambda p, v=v, i=i: one(p, v, i, 8, .27, .020, .16, (0, 1), 4)) for v in range(2) for i in range(4)] + [('clash', lambda p, v=v, i=i: one(p, v, i, 17, .43, .034, .30, (-.5, .9), 5)) for v in range(3) for i in range(5)], 100, 100, 8, shadow=False, samples=8, cut=.28, plain=True)


def knock():
    """A blow caught on a shield: a dull, dry burst of hide dust and wood fibre. Nothing glows."""
    def one(p, v, i):
        q = random.Random(v * 5 + 3); t = (.22, .55, .95)[i]; m = [mat(c, .95) for c in ('#eee0bc', '#d2b684', '#a98456')]
        for k in range(20):
            a = k / 20 * 6.28 + q.uniform(-.15, .15); sp = q.uniform(.12, .27); life = q.uniform(.5, 1.1)
            if t > life: continue
            d = Vector((math.cos(a) * .72, math.sin(a) * .72, math.sin(a * 1.7 + v) * .8)).normalized() * sp; x = d * t ** .6 - Vector((0, 0, .05)) * t * t; rod(x * .72, x, .004, m[k % 3], p, r2=.0125 * (1.25 - .7 * t), seg=5)
    batch('knock', [('knock', lambda p, v=v, i=i: one(p, v, i)) for v in range(3) for i in range(3)], 72, 72, 9, shadow=False, samples=8, cut=.33, colours=10, ink=.15)


# ------------------------------------------------------------------ dust kicked up by hooves and wheels
def puffs():
    def one(p, v, i):
        t = i / 6; r = .085 + .20 * t ** .6; m = bpy.data.materials.new('v'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
        o, sc, tc, no, ln, ma = [N.new('ShaderNode' + x) for x in ('OutputMaterial', 'VolumeScatter', 'TexCoord', 'TexNoise', 'VectorMath', 'Math')]
        sc.inputs['Color'].default_value = (*lin('#ecd3a6'), 1); sc.inputs['Anisotropy'].default_value = 0; ln.operation = 'LENGTH'; no.noise_dimensions = '4D'; no.inputs['W'].default_value = v * 7 + t * .7; no.inputs['Scale'].default_value = 1.9; no.inputs['Detail'].default_value = 3; no.inputs['Roughness'].default_value = .62
        L.new(tc.outputs['Object'], no.inputs['Vector']); L.new(tc.outputs['Object'], ln.inputs[0])
        # thick where the noise beats the distance from the middle; the edge eats inwards as the cloud thins out
        ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 2.6; ma.inputs[2].default_value = -.72 - .42 * t; L.new(no.outputs[0], ma.inputs[0]); s1 = N.new('ShaderNodeMath'); s1.operation = 'SUBTRACT'; L.new(ma.outputs[0], s1.inputs[0]); L.new(ln.outputs['Value'], s1.inputs[1])
        s2 = N.new('ShaderNodeMath'); s2.operation = 'MULTIPLY'; s2.use_clamp = False; s2.inputs[1].default_value = (62 / (r / .085)) * (1 - .72 * t); L.new(s1.outputs[0], s2.inputs[0]); s3 = N.new('ShaderNodeMath'); s3.operation = 'MAXIMUM'; s3.inputs[1].default_value = 0; L.new(s2.outputs[0], s3.inputs[0]); L.new(s3.outputs[0], sc.inputs['Density']); L.new(sc.outputs[0], o.inputs['Volume'])
        b = box(2, 2, 2, (0, 0, .05 + .17 * t), m, p); b.scale = (r * 1.25, r * 1.25, r * .95)
    items = [('puff', lambda p, v=v, i=i: one(p, v, i)) for v in range(3) for i in range(7)]
    old = pa.scene
    def sc2(*a): g = old(*a); s = bpy.context.scene; s.cycles.volume_bounces = 1; s.cycles.max_bounces = 3; s.cycles.volume_step_rate = 2; return g
    globals()['scene'] = sc2; batch('puffs', items, 76, 76, 7, shadow=False, ay=48, samples=24, plain='soft'); globals()['scene'] = old


def cloud(p, seed, t, size, dens, shape, high, rough=2.6, bias=-.72, scale=2.6):
    """A box of dust. shape(nodes, links, coords) gives the distance from the heart of the cloud, 1 at its edge."""
    m = bpy.data.materials.new('v'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    o, sc, tc, no = [N.new('ShaderNode' + x) for x in ('OutputMaterial', 'VolumeScatter', 'TexCoord', 'TexNoise')]; sc.inputs['Color'].default_value = (*lin('#ecd3a6'), 1); sc.inputs['Anisotropy'].default_value = 0
    no.noise_dimensions = '4D'; no.inputs['W'].default_value = seed * 7 + t * .8; no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 3; no.inputs['Roughness'].default_value = .62; L.new(tc.outputs['Object'], no.inputs['Vector'])
    def op(kind, a, b=None, c=None):
        n = N.new('ShaderNodeMath'); n.operation = kind
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    xyz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], xyz.inputs[0]); far = shape(op, *xyz.outputs)
    thick = op('MAXIMUM', op('MULTIPLY', op('SUBTRACT', op('MULTIPLY_ADD', no.outputs[0], rough, bias - .42 * t), far), dens * (1 - .74 * t)), 0); L.new(thick, sc.inputs['Density']); L.new(sc.outputs[0], o.inputs['Volume'])
    b = box(2, 2, 2, (0, 0, 0), m, p); b.scale = size; b.location = (0, 0, high); return b


def dust():
    """gust: a big cloud, for a charge that strikes home, a falling tree, a broken wall. stamp: the ring an elephant's foot drives out."""
    old = pa.scene
    def sc2(*a): g = old(*a); s = bpy.context.scene; s.cycles.volume_bounces = 1; s.cycles.max_bounces = 3; s.cycles.volume_step_rate = 2; return g
    def gust(p, v, i):
        t = i / 6; r = .17 + .25 * t ** .55
        cloud(p, v + 11, t, (r * 1.45, r * 1.45, r * .85), 30 / (r / .17), lambda op, x, y, z: op('SQRT', op('ADD', op('ADD', op('MULTIPLY', x, x), op('MULTIPLY', y, y)), op('MULTIPLY', z, z))), .08 + .15 * t)
    def ring(p, i):
        t = i / 6; S = .92; r = (.30 + .46 * t ** .6) / S; w = (.17 + .15 * t) / S; hz = .30
        def far(op, x, y, z): d = op('SUBTRACT', op('SQRT', op('ADD', op('MULTIPLY', x, x), op('MULTIPLY', y, y))), r); h = op('MULTIPLY', op('ADD', z, .72), hz / S * .8); return op('DIVIDE', op('SQRT', op('ADD', op('MULTIPLY', d, d), op('MULTIPLY', h, h))), w * .95)
        cloud(p, 31, t * .5, (S, S, hz), 26 * (1 - .5 * t), far, hz * .72, 6.0, -2.55 - .5 * t, 3.4)
    globals()['scene'] = sc2
    if WHAT == 'gusts': batch('gusts', [('gust', lambda p, v=v, i=i: gust(p, v, i)) for v in range(2) for i in range(7)], 132, 124, 7, shadow=False, ay=80, samples=24, plain='soft')
    if WHAT == 'stamps': batch('stamps', [('stamp', lambda p, i=i: ring(p, i)) for i in range(7)], 190, 120, 4, shadow=False, ay=66, samples=24, plain='soft')
    globals()['scene'] = old


# ------------------------------------------------------------------ marks pressed into bare ground: hooves, feet, wheels, an elephant's stamp
FIVE = (0, 1, 3, 4, 5)          # the ways that have to be drawn; 2, 7 and 6 are 0, 3 and 4 seen in a mirror
def prints():
    dark = rim = None
    def paints(): nonlocal dark, rim; dark, rim = mat('#4b3620', 1), mat('#b08d5c', 1)
    def patch(p, pts, m, z=.002): mesh([(x, y, z) for x, y in pts], [tuple(range(len(pts)))], m, p, smooth=False)
    def at(a, f, s): d = heading(a); return d.x * f - d.y * s, d.y * f + d.x * s
    def oval(a, f, s, l, w, n=12): return [at(a, f + l * math.cos(k * 6.283 / n), s + w * math.sin(k * 6.283 / n)) for k in range(n)]
    def hoof(p, d):
        a = d * math.pi / 4
        for f, s in ((.088, .048), (-.088, -.048)): patch(p, oval(a, f - .012, s, .058, .046), rim); patch(p, oval(a, f, s, .050, .040), dark, .004); patch(p, oval(a, f - .030, s, .026, .013), rim, .006)
    def foot(p, d):
        a = d * math.pi / 4
        for f, s in ((.085, .050), (-.085, -.050)):
            patch(p, oval(a, f + .020, s, .026, .020), dark); patch(p, oval(a, f - .025, s, .022, .015), dark); patch(p, oval(a, f, s * 1.06, .030, .010), dark)
    def pad(p, d):
        dish(p, .096, d, d * math.pi / 4)
    def dish(p, r, seed, a=None, cracks=0):
        """The hollow a heavy foot leaves: a real dent with a low broken rim, so that the sun models it. a: where the toes point."""
        n = 44; e = r * 1.75; xs = np.linspace(-e, e, n); X, Y = np.meshgrid(xs, xs, indexing='ij'); g = np.random.default_rng(seed + 3); A = np.arctan2(Y, X); D = np.hypot(X, Y) / r; D = D * (1 + .05 * np.sin(3 * A + seed) + .04 * np.sin(7 * A + seed * 2)); dead = np.zeros_like(D)
        Z = np.where(D < 1, -.42 * r * (1 - D ** 4), .16 * r * np.exp(-((D - 1.10) / .13) ** 2) * (.55 + .45 * np.sin(5 * A + seed) * np.sin(9 * A + 1))) + g.normal(0, .010 * r, D.shape)
        if a is not None:
            for k in range(4): x = -a + (k - 1.5) * .46; Z += .22 * r * np.exp(-((X - r * .84 * math.cos(x)) ** 2 + (Y - r * .84 * math.sin(x)) ** 2) / (.17 * r) ** 2)
        for k in range(cracks):
            b = k * 6.28 / cracks + g.uniform(-.4, .4); far = g.uniform(1.35, 1.7); off = np.abs(np.angle(np.exp(1j * (A - b - .25 * np.sin(D * 5 + k))))) * D; on = (off < .075) & (D > 1) & (D < far); Z[on] -= .28 * r; dead[on] = 1
        keep = (D < 1.18 + .07 * np.sin(6 * A + seed)) | (dead > 0); idx = -np.ones(D.shape, int); idx[keep] = np.arange(keep.sum()); at_ = np.argwhere(keep)
        f = [(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) for i in range(n - 1) for j in range(n - 1) if min(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) >= 0]
        mesh([(X[i, j], Y[i, j], Z[i, j]) for i, j in at_], f, mat('#8d6d46', 1), p)
    def rut(p, d):
        a = d * math.pi / 4; L = .21
        for s in (-.30, .30):
            for w, m, z in ((.040, rim, .002), (.022, dark, .004)): patch(p, [at(a, -L, s - w), at(a, L, s - w), at(a, L, s + w), at(a, -L, s + w)], m, z)
    batch('prints', [(n, lambda p, f=f, d=d: f(p, d)) for n, f, D in (('hoof', hoof, FIVE), ('foot', foot, FIVE), ('pad', pad, FIVE), ('rut', rut, (0, 1, 3))) for d in D], 116, 72, 6, shadow=False, samples=8, colours=8, cut=.45, plain=True, ink=0, before=paints)
    def crack(p, v): dish(p, .14, v + 7, cracks=5)
    batch('cracks', [('crack', lambda p, v=v: crack(p, v)) for v in range(2)], 110, 66, 2, shadow=False, samples=8, colours=8, cut=.4, plain=True, ink=0, before=paints)


# ------------------------------------------------------------------ blood
def blood_mat():
    m = mat('#7c0d09', 1); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Specular IOR Level'].default_value = 0; return m


def splat(p, q, size, drops, way=None):
    """A wet patch from many merging drops. Thrown drops lie further out and are drawn out along their way."""
    n = 110; ext = size * 2.3; xs = np.linspace(-ext, ext, n); X, Y = np.meshgrid(xs, xs, indexing='ij'); F = np.zeros((n, n))
    def add(x, y, r, a=0., k=1.): u, v = X - x, Y - y; c, s = math.cos(a), math.sin(a); F[:] += np.exp(-(((u * c + v * s) / k) ** 2 + (-u * s + v * c) ** 2) / (r * r) * 1.0)
    for k in range(5): a, d = q.uniform(0, 6.28), q.uniform(0, .5) * size; add(d * math.cos(a), d * math.sin(a), size * q.uniform(.24, .40))
    for k in range(drops):
        a = q.gauss(way, .55) if way is not None else q.uniform(0, 6.28); d = size * q.uniform(.65, 1.9); add(d * math.cos(a), d * math.sin(a), max(.0105, size * q.uniform(.05, .16) * (1.2 - .35 * d / size)), a, q.uniform(1.1, 2.6))
    H = np.clip(F - .42, 0, None); Z = .030 * size / .2 * np.sqrt(np.clip(H, 0, .6)); idx = -np.ones((n, n), int); v = []; f = []; on = F > .42
    for i in range(n - 1):
        for j in range(n - 1):
            if on[i, j] and on[i + 1, j] and on[i, j + 1] and on[i + 1, j + 1]:
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    if idx[a, b] < 0: idx[a, b] = len(v); v.append((X[a, b], Y[a, b], .002 + Z[a, b]))
                f.append((idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
    # thin at the rim, where it stains the soil; dark and full in the middle, with a wet gleam on the side of the light
    thick = np.clip(H / max(H.max(), .3), 0, 1); gx, gy = np.gradient(Z); wet = np.clip((-.3 * gx - .75 * gy) / (abs(gx).max() + abs(gy).max() + 1e-6) * 1.6, 0, 1); at = np.argwhere(idx >= 0); C = [None] * len(v)
    for i, j in at: t = thick[i, j]; C[idx[i, j]] = mixed(mixed((.17, .012, .006), (.075, .004, .003), t ** .5), (.42, .07, .05), wet[i, j] * (t < .8) * .55)
    mesh(v, f, mat('#ffffff', 1, noise=.35, scale=26, vcol=True), p, cols=C)


def splats():
    spec = [(s * MAN, d) for s, d in [(.055, 9), (.065, 12), (.075, 12), (.070, 15), (.085, 14), (.060, 10), (.095, 16), (.080, 17), (.13, 20), (.15, 22), (.14, 24), (.16, 20)]]
    batch('splats', [('splat', lambda p, k=k, s=s, d=d: splat(p, random.Random(k + 3), s, d, k * 1.9 if k % 3 else None)) for k, (s, d) in enumerate(spec)], 108, 64, 4, shadow=False, samples=32, colours=16, cut=.42, ink=0)


def wounds():
    """Three kinds of blow, told apart by their blood. stab: a thin hard jet along the thrust. slash: a sheet flung out sideways along the
    path of the blade. prick: the short spit of an arrow. The wound is at the middle of the cell; the ground lies .62 below it."""
    m = None
    def paints(): nonlocal m; m = blood_mat(); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin('#a5140d'), 1)
    def drops(p, L, t):
        for t0, x0, v, r in L:
            u = t - t0
            if u < 0: continue
            pos = lambda w: Vector(x0) * MAN + Vector(v) * MAN * w - Vector((0, 0, 1.6)) * w * w; e = pos(u)
            if e.z < -.60: continue
            s = pos(max(0, u - .045)); rod(s, e, r * .35, m, p, r2=r, seg=6); ball(r * 1.08, m, p, e, seg=6)
    def stab(p, d, i):
        q = random.Random(4); f = heading(d * math.pi / 4); n = Vector((-f.y, f.x, 0)); up = Vector((0, 0, 1)); L = []
        for k in range(17): u = k / 16; sp = 2.35 - 1.6 * u; L.append((u * .13 + q.uniform(0, .02), f * .03, f * sp * q.uniform(.85, 1.12) + n * q.gauss(0, .13) + up * q.uniform(.15, .75), q.choice((.0085, .0095, .012, .016))))
        drops(p, L, .035 + i * .072)
        if i < 2: rod(f * .02, f * (.13 + .07 * i) + up * .02, .016 - .005 * i, m, p, r2=.006, seg=6)
    def slash(p, d, i):
        q = random.Random(9); a = d * math.pi / 4; L = []
        for k in range(26):
            u = k / 25; b = a - 1.15 + 2.3 * u; o = heading(b); g = heading(b + math.pi / 2); up = Vector((0, 0, 1)); L.append((u * .08 + q.uniform(0, .05), o * .10 + up * (.10 - .20 * u), o * q.uniform(.1, 1.35) + g * q.uniform(.3, 1.25) + up * q.uniform(-.05, .95), q.choice((.0085, .009, .011, .013, .018))))
        drops(p, L, .045 + i * .072)
        if i == 0: tube([heading(a - 1.0 + 1.5 * k / 9) * .135 + Vector((0, 0, .09 - .14 * k / 9)) for k in range(10)], .0115, m, p, 5)
    def prick(p, d, i):
        q = random.Random(2); f = heading(d * math.pi / 4); L = [(q.uniform(0, .03), (0, 0, 0), f * q.uniform(-.5, .9) + Vector((-f.y, f.x, 0)) * q.gauss(0, .3) + Vector((0, 0, q.uniform(.1, .6))), q.uniform(.0085, .0125)) for k in range(7)]; drops(p, L, .04 + i * .085)
    it = [('stab', lambda p, d=d, i=i: stab(p, d, i)) for d in FIVE for i in range(5)] + [('slash', lambda p, d=d, i=i: slash(p, d, i)) for d in range(8) for i in range(5)] + [('prick', lambda p, d=d, i=i: prick(p, d, i)) for d in FIVE for i in range(3)]
    batch('wounds', it, 156, 124, 10, shadow=False, ay=60, samples=8, colours=12, cut=.33, ink=0, before=paints)


def streaks():
    """What the blood of a thrust or a cut leaves on the ground: drops in a line, the furthest the longest."""
    def one(p, d, v):
        q = random.Random(d + v * 9); a = d * math.pi / 4; f = heading(a); size = .075
        c = joint(p); splat(c, random.Random(d + 40 + v), .045, 4, math.atan2(f.y, f.x))
        for k in range(4): u = .10 + k * .075; w = q.gauss(0, .025); splat(joint(p, (f.x * u - f.y * w, f.y * u + f.x * w, 0)), random.Random(k + d * 7 + v), .020 + .006 * (k % 2), 3, math.atan2(f.y, f.x))
    batch('streaks', [('streak', lambda p, d=d: one(p, d, 0)) for d in FIVE], 124, 72, 5, shadow=False, samples=32, colours=16, cut=.42, ink=0)


# ------------------------------------------------------------------ rally flag
def flag():
    def one(p, i):
        ph = i / 8 * 2 * math.pi; pole = mat('#b98a4c', .7, noise=.3, scale=14, grain=(1, 1, .2)); band = mat('#5a3a20', .8); brass = mat('#e0b04a', .35, .6)
        rod((0, 0, 0), (0, 0, 1.16), .021, pole, p, r2=.017)
        for z in (.10, .36, .62, 1.10): rod((0, 0, z), (0, 0, z + .022), .0255, band, p)
        ball(.036, brass, p, (0, 0, 1.18), (1, 1, .8)); rod((0, 0, 1.19), (0, 0, 1.31), .024, brass, p, r2=.002)
        for k in range(7): a = k * .9; ball(rnd.uniform(.034, .056), mat(rnd.choice(['#9a9284', '#857c6e', '#aba394']), .95, noise=.3), p, (.066 * math.cos(a), .066 * math.sin(a), .015), (1.15, 1, .8), seg=8)
        n, k = 22, 8; V, C = [], []; W, Hh = .58, .30; cloth = mat('#d400d4', .9); gold = mat('#e6b64a', .8); FT, FG = [], []
        for a in range(n + 1):
            u = a / n; notch = 0
            for b in range(k + 1):
                v = b / k; uu = u * (1 - .28 * (1 - abs(2 * v - 1)) * u ** 3); sw = .125 * u ** .7 * math.sin(uu * 7.5 - ph + v * .7); z = 1.08 - Hh * v * (1 - .22 * u) - .06 * u - .05 * u * u - .022 * u * math.sin(uu * 7.5 - ph + 1.1)
                q = RIGHT * (.020 + W * uu) + G * sw; V.append((q.x, q.y, z))
        for a in range(n):
            for b in range(k): fa = (a * (k + 1) + b, a * (k + 1) + b + 1, (a + 1) * (k + 1) + b + 1, (a + 1) * (k + 1) + b); (FG if b in (0, k - 1) else FT).append(fa)
        mesh(V, FT, cloth, p); mesh(V, FG, gold, p)
        for z in (1.05, .93, .81): rod((-.012, -.012, z), (.03, .03, z), .008, band, p, seg=5)
    batch('flag', [('flag', lambda p, i=i: one(p, i)) for i in range(8)], 200, 148, 4, ax=60, ay=122, colours=48)


# ------------------------------------------------------------------ order markers, rings and rails: pale metal, tinted by the game
metal = lambda: mat('#8d8d8d', .75, .1)
def spear(p, at, a, s):
    """A small carved arrow head lying on the ground, pointing along a."""
    c, n = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); o = Vector(at); P = lambda x, y, z: o + (c * x + n * y) * s + Vector((0, 0, z * s))
    v = [P(.5, 0, .02), P(-.42, .40, .02), P(-.16, 0, .02), P(-.42, -.40, .02), P(-.06, 0, .20)]; mesh(v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], metal(), p, smooth=False)


def marks():
    def one(p, i):
        t = i / 7; r = .46 - .30 * (1 - (1 - t) ** 2.2); s = .26 - .05 * t
        for k in range(4): a = k * math.pi / 2; spear(p, (r * math.cos(a), r * math.sin(a), 0), a + math.pi, s)
        rr = .085; tube(ringpts(rr, rr, .02), .011, metal(), p, 6, True); ball(.026, metal(), p, (0, 0, .02), seg=8)
    batch('marks', [('mark', lambda p, i=i: one(p, i)) for i in range(8)], 124, 72, 4, colours=20, ink=.2)


def rail(n):
    def one(p):
        h = n / 2 - .015; c = [(h, h), (-h, h), (-h, -h), (h, -h)]
        for k in range(4):
            a, b = Vector((*c[k], .012)), Vector((*c[(k + 1) % 4], .012)); rod(a, b, .0135, metal(), p, seg=8); d = (b - a).normalized()
            for o, s in ((a, 1), (b, -1)): rod(o, o + d * s * .20, .022, metal(), p, r2=.016, seg=8); e = o + d * s * .22; ball(.026, metal(), p, e, seg=8)
            q = a; w = .062; mesh([(q.x + w, q.y, .01), (q.x, q.y + w, .01), (q.x - w, q.y, .01), (q.x, q.y - w, .01), (q.x, q.y, .075)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], metal(), p, smooth=False)
    batch('rail%d' % n, [('rail%d' % n, one)], int(128 * n) + 24, int(64 * n) + 20, 1, colours=20, ink=.2)


# ------------------------------------------------------------------ what a villager carries home on his head
def loads():
    def small(fn):
        def f(p): p.scale = (MAN,) * 3; fn(p)
        return f
    def basket(p, fill):
        m = mat('#b98544', .85); d = mat('#8a5c2c', .9)
        for k in range(5): z = .022 + k * .026; r = .105 + .040 * math.sqrt(k / 4); tube(ringpts(r, r, z, n=26), .0155, m if k % 2 else d, p, 6, True)
        ball(.10, d, p, (0, 0, .03), (1, 1, .35)); tube(ringpts(.150, .150, .145, n=26), .018, mat('#d6a45c', .8), p, 6, True); q = random.Random(4)
        for k in range(22): a, r = k * 2.4, .118 * math.sqrt((k + .5) / 22); fill((r * math.cos(a), r * math.sin(a), .150 + .055 * (1 - (r / .118) ** 2)), q, k)
    fruit = lambda p: basket(p, lambda at, q, k: ball(q.uniform(.027, .035), mat(q.choice(['#e8902a', '#d8701e', '#efae3a', '#7f9a3a']), .5), p, at, seg=8))
    def lumps(p, cols): basket(p, lambda at, q, k: k % 2 or chunk(joint(p, at), q.uniform(.042, .058), mat(q.choice(cols), .85), rot=(k * 40, k * 70, 0), seed=k))
    def wood(p):
        bk, en = mat('#7d5636', .9, noise=.4, scale=16), mat('#e3b878', .8); rope = mat('#d9c48e', .9)
        for x, y, z, r in ((0, -.09, .045, .044), (0, 0, .043, .043), (0, .09, .045, .045), (.02, -.045, .118, .042), (-.02, .045, .120, .044), (.01, 0, .190, .040)): L = .26 + x; rod((-L, y, z), (L, y, z), r, bk, p, seg=9); rod((L, y, z), (L + .004, y, z), r * .80, en, p, seg=9); rod((-L - .004, y, z), (-L, y, z), r * .8, en, p, seg=9)
        for x in (-.13, .13): tube([(x, .145 * math.cos(a), .110 + .125 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], .011, rope, p, 5, True)
    batch('loads', [('food', small(fruit)), ('wood_load', small(wood)), ('stone_load', small(lambda p: lumps(p, ['#c4bfb2', '#a9a397', '#d2cdc0']))), ('iron_load', small(lambda p: lumps(p, ['#5b5a60', '#77706e', '#a8522c', '#494a52'])))], 72, 60, 4, shadow=False, colours=64, samples=24, ay=40)


BATCHES = dict(arrows=arrows, stuck=stuck, wall=wall, chips=chips, sparks=sparks, knock=knock, puffs=puffs, gusts=dust, stamps=dust, prints=prints, cracks=prints, splats=splats, streaks=streaks, wounds=wounds, flag=flag, marks=marks, loads=loads, **{'rail%d' % n: (lambda n=n: rail(n)) for n in (1, 2, 3, 4)})


def grade(mul, fill=1):
    def f(im): a = np.array(im).astype(float); a[..., :3] *= mul; a[..., 3] = np.minimum(a[..., 3] * fill, np.maximum(a[..., 3], 225)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return f
GRADE = dict(puff=grade((.97, .87, .73), 2.1), gust=grade((.97, .87, .73), 1.6), stamp=grade((.90, .77, .60), 1.0), splat=grade((.80, .42, .40)), streak=grade((.80, .42, .40)))      # last touch of colour


def pack():
    cells = []
    for b in BATCHES:
        im = Image.open(os.path.join(OUT, b + '.batch.png'))
        for k, (n, x, y, w, h, ax, ay) in enumerate(json.load(open(os.path.join(OUT, b + '.batch.json')))): cells.append((n, len(cells), GRADE.get(n, lambda i: i)(im.crop((x, y, x + w, y + h))), ax, ay))
    W = 1024; x = y = row = 0; pos = {}; out = {}
    for n, k, im, _, _ in sorted(cells, key=lambda c: -c[2].height):
        if x + im.width > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (W, y + row))
    for n, k, im, ax, ay in cells: a.paste(im, pos[k]); out.setdefault(n, []).append([*pos[k], *im.size, ax, ay])
    save_png(a, os.path.join(SPR, 'bits.png')); open(os.path.join(SPR, 'bits.json'), 'w').write('{\n' + ',\n'.join('"%s": %s' % (n, json.dumps(v, separators=(',', ':'))) for n, v in out.items()) + '\n}\n'); print(a.size, os.path.getsize(os.path.join(SPR, 'bits.png')))


if __name__ == '__main__':
    if WHAT == 'pack': pack()
    else: BATCHES[WHAT]()
    for q in (TMP, TMP[:-3] + "exr"):
        if os.path.exists(q): os.remove(q)
