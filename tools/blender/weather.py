"""Rain and what it leaves: drops, splashes, rings, water that falls from eaves and spouts, the sky in puddles, the shadows of clouds.

    python3 tools/blender/weather.py <outdir> <batch>      drops, splashes, falls, mirror, clouds or damp (half a minute each)
    python3 tools/blender/weather.py <outdir> pack         all batches -> assets/sprites/weather.png and weather.json, weather_cloud.png, weather_damp.png

weather.json: name -> list of [x, y, w, h, ax, ay] in sprite pixels (2 to a map pixel). js/weather.js draws them. The wet film on buildings: soak.py.
"""
from core import *
from core import OUT, WHAT, SPR, TMP
import core as pa
from bits import batch, RIGHT, G
from PIL import ImageDraw
Z = PPU * .86603                         # sprite pixels for one tile of height
UP = Vector((0, 0, 1))
water = lambda: mat('#e6f0f6', .25)
dim = lambda: mat('#9db4c4', .25)


def spindle(p, at, d, long, r, m):
    """A drop drawn long by its fall: round below, thin above."""
    at = Vector(at); n = 6; P = [at + d * (long * i / n) for i in range(n + 1)]; tube(P, [r * (.55 + .45 * min(1, i / 1.5)) * (1 - i / n) ** .7 + .0015 for i in range(n + 1)], m, p, 6)


def drops():
    def one(p, s, l): d = (UP - RIGHT * math.tan(R(s))).normalized(); spindle(p, (0, 0, 0), d, l, .0105, water())
    batch('drops', [('drop%d' % k, lambda p, s=s, l=l: one(p, s, l)) for k, s in enumerate((3, 12, 24)) for l in (.20, .32, .46)], 56, 64, 9, ax=14, ay=54, shadow=False, samples=24, plain='soft')


def splashes():
    def crown(p, k, i, big):
        q = random.Random(k * 31 + 5); t = (i + .6) / 5; r = big * (.030 + .075 * t); w, d = water(), dim()
        if i < 4: tube(ringpts(r, r, .006 + .03 * big * math.sin(math.pi * t), n=18), .0075 * (1.15 - t) * big ** .5, w, p, 6, True)
        if i > 0: tube(ringpts(r * 1.7, r * 1.7, .004, n=20), .0055 * (1.15 - t), d, p, 5, True)
        for j in range(5 + (big > 1.2) * 4):
            a = q.uniform(0, 6.28); v = q.uniform(.09, .20) * big; h = q.uniform(.55, 1.25) * big * .20; z = h * 4 * t * (1 - t)
            if t < .95 and z > .01: ball(.0125 * (1.2 - .6 * t) * big ** .3, w, p, (v * t * math.cos(a), v * t * math.sin(a), z), (1, 1, 1.3), seg=6)
    batch('splashes', [('splash', lambda p, k=k, i=i: crown(p, k, i, 1.)) for k in range(3) for i in range(5)] + [('foot', lambda p, k=k, i=i: crown(p, k + 7, i, 1.7)) for k in range(2) for i in range(5)] + [('tick', lambda p, k=k, i=i: crown(p, k + 3, i, .6)) for k in range(2) for i in (0, 1, 3)], 72, 60, 8, ay=42, shadow=False, samples=24, plain='soft')


def rings():
    def one(p, i):
        t = (i + .5) / 7; r = .035 + .21 * t; tube(ringpts(r, r, .004, n=34), .0125 * (1.1 - t), water(), p, 6, True); tube(ringpts(r * .82, r * .82, .001, n=30), .010 * (1.1 - t), mat('#33505e', .5), p, 5, True)
        if 1 < i < 6: tube(ringpts(r * .5, r * .5, .003, n=24), .009 * (1 - t), water(), p, 5, True)
        if i < 2: rod((0, 0, 0), (0, 0, .07 - .04 * i), .012, water(), p, r2=.004)
    batch('rings', [('ring', lambda p, i=i: one(p, i)) for i in range(7)], 64, 40, 7, shadow=False, samples=24, plain='soft')


TILE, NF = 64, 8         # water that falls: pictures as high as they repeat, so that they can be set one below the other
def falls():
    per = TILE / Z
    def one(p, kind, i):
        off = -i / NF * per; w, d = water(), dim()
        for turn in range(-2, 3):
            z = off + turn * per; q = random.Random({'drip': 1, 'broken': 2, 'thread': 3, 'spout': 4}[kind]); wob = lambda u: .010 * math.sin(2 * math.pi * u / per) + .006 * math.sin(4 * math.pi * u / per + 1)
            if kind == 'drip': spindle(p, (0, 0, z + .1), UP, .13, .0145, w); spindle(p, (.004, .004, z + .52), UP, .09, .011, w)
            elif kind == 'broken':
                for k in range(5): u = (k + q.uniform(-.32, .32)) / 5 * per; spindle(p, RIGHT * wob(u) + UP * (z + u), UP, q.uniform(.05, .19), q.uniform(.008, .015), w)
            elif turn == 0:
                b = .0125 if kind == 'thread' else .026; n = 14; J = range(-2 * n, 3 * n); tube([RIGHT * wob(per * j / n) * (1 if kind == 'thread' else 1.6) + UP * (z + per * j / n) for j in J], [b * (.8 + .35 * math.sin(2 * math.pi * j / n * 2) + .15 * math.sin(2 * math.pi * j / n * 3 + 2)) for j in J], d if kind == 'spout' else w, p, 7)
            if kind == 'spout':
                    for k in range(6): u = k / 6 * per; s = RIGHT * (wob(u) * 1.6 + q.uniform(-.030, .030)); spindle(p, s + UP * (z + u) - G * .05, UP, q.uniform(.08, .2), q.uniform(.009, .015), w)
                    for k in range(3): spindle(p, RIGHT * q.choice((-.055, .05, .062)) + UP * (z + k / 3 * per), UP, .05, .010, w)
    batch('falls', [(k, lambda p, k=k, i=i: one(p, k, i)) for k in ('drip', 'broken', 'thread', 'spout') for i in range(NF)], 20, TILE, NF * 4, ax=10, ay=40, shadow=False, samples=24, plain='soft')


# ------------------------------------------------------------------ noise that repeats
def swirl(w, h, cells, seed):
    """Smooth hills of chance, 0..1, that join at the edges. cells: across and down, for the largest hills."""
    out = np.zeros((h, w)); tot = 0; q = np.random.default_rng(seed)
    for o in range(4):
        cx, cy = cells[0] << o, cells[1] << o; g = q.random((cy, cx)); x, y = np.arange(w) / w * cx, np.arange(h) / h * cy; i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), (v * v * (3 - 2 * v))[:, None]
        a = g[j][:, i] * (1 - u) + g[j][:, (i + 1) % cx] * u; b = g[(j + 1) % cy][:, i] * (1 - u) + g[(j + 1) % cy][:, (i + 1) % cx] * u; out += (a * (1 - v) + b * v) * .5 ** o; tot += .5 ** o
    return out / tot


# ------------------------------------------------------------------ the sky in standing water
def still_water(W, H):
    """A still water surface under a broken sky: only what it mirrors, 0..1."""
    for o in list(bpy.data.objects):
        if o.type != 'CAMERA': o.hide_render = True
    s = bpy.context.scene; wd = s.world.node_tree; N, L = wd.nodes, wd.links; bg = next(n for n in N if n.type == 'BACKGROUND'); bg.inputs[1].default_value = 1; bpy.ops.mesh.primitive_plane_add(size=80); p = bpy.context.active_object
    m = bpy.data.materials.new('sheet'); m.use_nodes = True; n_, l_ = m.node_tree.nodes, m.node_tree.links; n_.clear(); o = n_.new('ShaderNodeOutputMaterial'); gl = n_.new('ShaderNodeBsdfAnisotropic'); gl.inputs['Roughness'].default_value = .02; gl.inputs['Color'].default_value = (1, 1, 1, 1); l_.new(gl.outputs[0], o.inputs[0])
    # the camera has no perspective: without waves the whole sheet would mirror one single point of the sky
    g = n_.new('ShaderNodeNewGeometry'); t = n_.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = .62; t.inputs['Detail'].default_value = 1; b = n_.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 1; b.inputs['Distance'].default_value = .085; l_.new(g.outputs['Position'], t.inputs['Vector']); l_.new(t.outputs[0], b.inputs['Height']); l_.new(b.outputs[0], gl.inputs['Normal'])
    tc = N.new('ShaderNodeTexCoord'); t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 2.6; r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .30, .70, .22, .74
    L.new(tc.outputs['Generated'], t.inputs['Vector']); L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); p.data.materials.append(m); return shot(W, H)[..., 0] / 255


def mirror():
    """What standing water shows of a broken monsoon sky, 256 x 256 map pixels, joined at the edges. js/puddles.js lays it into the hollows."""
    n, o = 256, 64; g = scene(n + o, n + o, 0, 0); g.hide_render = True; s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 16)); s.render.threads_mode = 'FIXED'; s.render.threads = 1; s.render.resolution_x = s.render.resolution_y = n + o; m = still_water(n + o, n + o).astype(np.float32)
    for ax, k in ((0, 1), (1, 3), (0, 1), (1, 2)): m = sum(np.roll(m, d, ax) for d in range(-k, k + 1)) / (2 * k + 1)      # few samples leave grain; water lies smooth
    u = np.linspace(0, 1, o)[None]; m[:, :o] = m[:, :o] * u + m[:, n:] * (1 - u); m[:o] = m[:o] * u.T + m[n:] * (1 - u.T); m = m[:n, :n]
    lo, hi = np.percentile(m, (4, 96)); m = np.clip((m - lo) / (hi - lo), 0, 1); Image.fromarray((np.round(m * 31) * 8).astype(np.uint8)).save(os.path.join(OUT, 'mirror.png'), optimize=True); print('done mirror')


def clouds():
    """Heaps of cloud seen from the sun, joined at the edges: what they keep from the land. One picture pixel is 8 map pixels."""
    W, H = 256, 128; pa.INK = 0; g = scene(W, H, W // 2, H // 2, 16); g.hide_render = True; s = bpy.context.scene; s.cycles.samples = 8; c = s.camera; c.rotation_euler = (0, 0, 0); c.location = (0, 0, 60); q = random.Random(8); m = mat('#ffffff', 1.)
    for _ in range(9):
        x, y = q.uniform(-8, 8), q.uniform(-4, 4); n = q.randint(5, 13)
        for k in range(n):
            a, r = q.uniform(0, 6.28), q.uniform(0, 1.6); X, Y, r_ = x + 1.5 * r * math.cos(a), y + .75 * r * math.sin(a), q.uniform(.35, .85) * (1.2 - r * .35)
            for i in (-16, 0, 16):
                for j in (-8, 0, 8):
                    if abs(X + i) < 10 and abs(Y + j) < 6: ball(r_, m, None, (X + i, Y + j, 0), seg=14)
    a = shot(W, H)[..., 3]; a = a.reshape(H, SS, W, SS).mean((1, 3)) / 255
    for k in (3, 2, 1):
        for ax in (0, 1): a = sum(np.roll(a, d, ax) for d in range(-k, k + 1)) / (2 * k + 1)
    a = a * (.72 + .56 * swirl(W, H, (8, 4), 3)); out = np.zeros((H, W, 4), np.uint8); out[..., :3] = (12, 20, 38); out[..., 3] = np.clip(np.round(a * 20) / 20, 0, 1) * 255; Image.fromarray(out).save(os.path.join(OUT, 'cloud.png')); print('done clouds', a.mean())


def damp():
    """Where the ground soaks first and dries last: heights only, 512 x 256 map pixels, joined at the edges."""
    a = swirl(512, 256, (6, 5), 21) * .62 + swirl(512, 256, (40, 32), 22) * .38; a = (a - a.min()) / (a.max() - a.min()); Image.fromarray((np.round(a * 31) * 8).astype(np.uint8)).save(os.path.join(OUT, 'damp.png'), optimize=True); print('done damp')


BATCHES = dict(drops=drops, splashes=splashes, rings=rings, falls=falls, mirror=mirror, clouds=clouds, damp=damp)
def pack():
    cells = []
    for b in ('drops', 'splashes', 'rings', 'falls'):
        im = Image.open(os.path.join(OUT, b + '.batch.png'))
        for k, (n, x, y, w, h, ax, ay) in enumerate(json.load(open(os.path.join(OUT, b + '.batch.json')))):
            if b == 'falls': x, y, w, h, ax, ay = k * 20, 0, 20, TILE, 10, 0
            cells.append((n, len(cells), im.crop((x, y, x + w, y + h)), ax, ay))
    W = 1024; x = y = row = 0; pos = {}; out = {}
    for n, k, im, _, _ in sorted(cells, key=lambda c: -c[2].height):
        if x + im.width > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (W, y + row))
    for n, k, im, ax, ay in cells: a.paste(im, pos[k]); out.setdefault(n, []).append([*pos[k], *im.size, ax, ay])
    save_png(a, os.path.join(SPR, 'weather.png')); open(os.path.join(SPR, 'weather.json'), 'w').write('{\n' + ',\n'.join('"%s": %s' % (n, json.dumps(v, separators=(',', ':'))) for n, v in out.items()) + '\n}\n')
    for n in ('cloud', 'damp', 'mirror'): Image.open(os.path.join(OUT, n + '.png')).save(os.path.join(SPR, 'weather_%s.png' % n), optimize=True)
    print(a.size, *(os.path.getsize(os.path.join(SPR, f)) for f in ('weather.png', 'weather_cloud.png', 'weather_damp.png', 'weather_mirror.png')))


if __name__ == '__main__':
    pack() if WHAT == 'pack' else BATCHES[WHAT]()
    for q in (TMP, TMP[:-3] + 'exr'):
        if os.path.exists(q): os.remove(q)
