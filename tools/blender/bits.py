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


def batch(name, items, cw, ch, cols, shadow=True, ax=None, ay=None, samples=16, colours=48, cut=.5, plain=False, ink=.4):
    """items: list of (sprite name, function(parent)). Each gets a cell of cw x ch sprite pixels with its foot at (ax, ay)."""
    ax, ay = cw // 2 if ax is None else ax, ch // 2 if ay is None else ay; rows = -(-len(items) // cols); w, h = cw * cols, ch * rows; w += w % 2; h += h % 2
    pa.INK = ink; g = scene(w, h, ax, ay); s = bpy.context.scene; s.cycles.samples = samples; s.render.threads_mode = 'FIXED'; s.render.threads = 2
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
LEN = .56
def arrow(par, a, pitch, tip=0., head=True, spin=.5, bury=0.):
    """Bamboo shaft, leaf-shaped iron point, three barred feathers. tip: where along the arrow the parent's origin lies, measured from the point."""
    d = heading(a) * math.cos(pitch) + Vector((0, 0, math.sin(pitch))); up = Vector((0, 0, 1)); sd = d.cross(up).normalized() if abs(d.z) < .99 else Vector((0, 1, 0)); up = sd.cross(d)
    P = lambda t, u=0., v=0.: d * (tip - t) + sd * u + up * v          # t: distance back from the point
    sh = mat('#c89a58', .7); dark = mat('#4a2c18', .8); iron = mat('#a9b0ba', .35, .55); top = .11 if head else bury
    rod(P(top), P(LEN), .0122, sh, par, seg=8)
    for t in (top + .025, LEN - .205, LEN - .02): rod(P(t), P(t + .022), .0150, dark, par, seg=8)
    if head:
        w = .030; v = [P(0), P(.060, w), P(.060, -w), P(.115, .010), P(.115, -.010), P(.055, 0, .014), P(.055, 0, -.014)]
        mesh(v, [(0, 1, 5), (1, 3, 5), (3, 4, 5), (4, 2, 5), (2, 0, 5), (1, 0, 6), (3, 1, 6), (4, 3, 6), (2, 4, 6), (0, 2, 6)], iron, par, smooth=False); rod(P(.10), P(.14), .013, iron, par, seg=8)
    for k in range(3):
        b = spin + k * 2.094; V = []; C = []; n = 6
        for i in range(n + 1):
            t = LEN - .185 + .165 * i / n; h = .013 + .036 * math.sin(math.pi * min(1, .12 + i / n * .80)) ** .8; V += [P(t, .008 * math.cos(b), .008 * math.sin(b)), P(t + .012, h * math.cos(b), h * math.sin(b))]; c = lin('#5a4030') if i % 3 == 1 else lin('#f1e8d2'); C += [tuple(x * .8 for x in c), c]
        mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat('#ffffff', .8, vcol=True), par, cols=C, smooth=False)


NH, PITCH = 32, (-60, -35, -12, 12, 35, 60)
# the arrow's middle is its anchor
def arrows(): batch('arrows', [('arrow', lambda p, h=h, q=q: arrow(p, 2 * math.pi * h / NH, R(q), tip=LEN / 2)) for q in PITCH for h in range(NH)], 58, 58, 16, shadow=False, samples=8, cut=.36)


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


def chips():
    def wood(p, r, k): box(.095, .026, .014, (0, 0, 0), mat('#e8bf80', .8), p, r, .008)
    def bark(p, r, k): box(.070, .036, .016, (0, 0, 0), mat('#7a5233', .9), p, r, .010)
    def stone(p, r, k): chunk(p, .031, mat('#bdb8ac', .9), (1.2, .9, .8), r, 3)
    def ore(p, r, k): chunk(p, .031, mat('#77706e', .6, .2), (1.2, .9, .8), r, 5); chunk(p, .016, mat('#b4562c', .9), (1, 1, 1), r, 6)
    def clod(p, r, k): chunk(p, .029, mat('#7c5a38', 1), (1.1, 1, .8), r, 8)
    def leaf(p, r, k): mesh([(-.05, 0, 0), (0, -.024, .010), (0, .024, .010), (.05, 0, 0)], [(0, 1, 2), (1, 3, 2)], mat('#6f9c3c', .7), p, rot=r, smooth=False)
    def straw(p, r, k): box(.115, .013, .010, (0, 0, 0), mat('#dcb65a', .8), p, r)
    def brick(p, r, k): chunk(p, .034, mat('#b8693f', .95), (1.2, .9, .7), r, 11)
    it = [(n.__name__, lambda p, n=n, k=k: n(p, (k * 45 + 20, k * 67, k * 45), k)) for n in (wood, bark, stone, ore, clod, leaf, straw, brick) for k in range(8)]
    batch('chips', it, 20, 20, 16, shadow=False, samples=16, cut=.34, ink=.2)


# ------------------------------------------------------------------ sparks
def sparks():
    def glow(c, e): m = mat(c, .8); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = e; b.inputs['Base Color'].default_value = (0, 0, 0, 1); return m
    def one(p, v, i):
        q = random.Random(v * 9 + 1); hot, warm, red = glow('#fff6d0', 1), glow('#ffc24a', 1), glow('#e0621c', .9); t = (i + .6) / 5
        for k in range(15):
            a, z = q.uniform(0, 6.28), q.uniform(-.15, 1); sp = q.uniform(.25, .75); life = q.uniform(.5, 1.05); d = Vector((math.cos(a) * (1 - .5 * abs(z)), math.sin(a) * (1 - .5 * abs(z)), z)) * sp
            if t > life: continue
            pos = lambda u: d * (u ** .7) * .8 - Vector((0, 0, .42)) * u * u; u0 = max(0, t - .16 * (1.2 - t)); m = hot if t < life * .4 else warm if t < life * .75 else red; rod(pos(u0), pos(t), .003, m, p, r2=.0115 * (1.25 - .6 * t / life), seg=5)
        if i == 0: ball(.045, hot, p, seg=8)
        if i == 1: ball(.026, warm, p, seg=8)
    batch('sparks', [('spark', lambda p, v=v, i=i: one(p, v, i)) for v in range(2) for i in range(5)], 100, 100, 5, shadow=False, samples=8, cut=.28, plain=True)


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
    spec = [(.055, 9), (.065, 12), (.075, 12), (.070, 15), (.085, 14), (.060, 10), (.095, 16), (.080, 17), (.13, 20), (.15, 22), (.14, 24), (.16, 20)]
    batch('splats', [('splat', lambda p, k=k, s=s, d=d: splat(p, random.Random(k + 3), s, d, k * 1.9 if k % 3 else None)) for k, (s, d) in enumerate(spec)], 108, 64, 4, shadow=False, samples=32, colours=16, cut=.42, ink=0)


def spurts():
    def one(p, v, i):
        q = random.Random(v * 5 + 2); way = (0, 1.57, 3.14, 4.71)[v]; t = (i + .5) / 6.5; m = blood_mat()
        for k in range(17):
            a = way + q.gauss(0, .8) + math.radians(45); sp = q.uniform(.15, .95); up = q.uniform(.2, 1.15); r = q.uniform(.006, .015) * (1 if k % 5 else 1.35); t0 = q.uniform(0, .2)
            if t < t0: continue
            pos = lambda u: Vector((math.cos(a) * sp * u, -math.sin(a) * sp * u, .62 + up * u - 1.75 * u * u)); u = t - t0
            if pos(u).z < .01: continue
            rod(pos(max(0, u - q.uniform(.012, .045))), pos(u), r * .4, m, p, r2=r, seg=6); ball(r * 1.15, m, p, pos(u), seg=6)
    batch('spurts', [('spurt', lambda p, v=v, i=i: one(p, v, i)) for v in range(4) for i in range(6)], 120, 120, 6, shadow=False, ay=92, samples=8, colours=12, cut=.33, ink=0)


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


def rings():
    def one(p, rad):
        r = rad * 44 / 45.2548; tube(ringpts(r, r, .012, n=72), .0135, metal(), p, 8, True)
        for k in range(8):
            a = k * math.pi / 4; big = k % 2 == 1; c = Vector((math.cos(a), math.sin(a), 0)); n = Vector((-c.y, c.x, 0)); L, W = (.066, .034) if big else (.036, .024); o = c * r
            v = [o + n * L, o + c * W, o - n * L, o - c * W, o + Vector((0, 0, .045))]; mesh([tuple(x) for x in v], [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], metal(), p, smooth=False)
    batch('rings', [('ring', lambda p, q=q: one(p, q)) for q in (.28, .34, .42, .55)], 128, 72, 4, colours=20, ink=.2)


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
    batch('loads', [('food', fruit), ('wood_load', wood), ('stone_load', lambda p: lumps(p, ['#c4bfb2', '#a9a397', '#d2cdc0'])), ('iron_load', lambda p: lumps(p, ['#5b5a60', '#77706e', '#a8522c', '#494a52']))], 72, 60, 4, shadow=False, colours=64, samples=24, ay=40)


BATCHES = dict(arrows=arrows, stuck=stuck, wall=wall, chips=chips, sparks=sparks, puffs=puffs, splats=splats, spurts=spurts, flag=flag, marks=marks, rings=rings, loads=loads, **{'rail%d' % n: (lambda n=n: rail(n)) for n in (1, 2, 3, 4)})


def grade(mul, fill=1):
    def f(im): a = np.array(im).astype(float); a[..., :3] *= mul; a[..., 3] = np.minimum(a[..., 3] * fill, np.maximum(a[..., 3], 225)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return f
GRADE = dict(puff=grade((.98, .86, .66), 2.1), splat=grade((.80, .42, .40)))      # last touch of colour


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
