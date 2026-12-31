#!/usr/bin/env python3
"""Water that is struck: torn sheets thrown up from the waterline (fan), the crown and jet of a ball (jet), and the foam that lies on the water afterwards (lather).
    python3 tools/blender/surge.py <outdir>            renders everything and writes <outdir>/surge.png and surge.json; then tools/blender/kit.py <outdir> install
    python3 tools/blender/surge.py <outdir> look       the same, and look.png: every picture on the sea's green, three times as large
Each sheet is water as it flies: every point of it leaves the waterline at once with its own speed, the foot slower than the lip, and falls back in a parabola; it grows thin
where it is stretched and tears where it was thinnest from the start, so the holes travel with the water. A few drops leave the lip. Rendered in Cycles, light from the left, true alpha.
Coordinates: X to the right of the picture, Y away from the eye, Z up, in tiles. Manifest: effects.surge = {pixel, frames: [x, y, w, h, ax, ay], sets: {fan: [first, pictures, variants], ...}}."""
import json, math, os, sys
import bpy, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
OUT = sys.argv[1]; LOOK = 'look' in sys.argv; os.makedirs(OUT, exist_ok=True)
DENS = 2; PX = 45.2548 * DENS; W, H, AX, AY = 330, 270, 165, 190; G = 15.5

def noise(seed, u, v, fu, fv, oct=4):
    g = np.random.default_rng(seed); r = 0; a = 1; tot = 0
    for o in range(oct):
        t = g.random((64, 64)); r = r + a * map_coordinates(t, [np.asarray(u) * fu * 2 ** o + 7 * o, np.asarray(v) * fv * 2 ** o + 3 * o], order=3, mode='grid-wrap'); tot += a; a *= .55
    return np.clip((r / tot - .5) * 1.7 + .5, 0, 1)
step = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 80; s.cycles.use_denoising = False; s.cycles.transparent_max_bounces = 24
    s.render.film_transparent = True; s.render.resolution_x = W; s.render.resolution_y = H; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4))
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(W, H) / PX; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; e = math.radians(30); o.rotation_euler = (math.pi / 2 - e, 0, 0); up = (H / 2 - (H - AY)) / PX      # the place it stands on comes to AX, AY
    o.location = (0, -20 * math.cos(e) - up * math.sin(e) * -1 * -1, 20 * math.sin(e) + up * math.cos(e))
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.4; l.angle = .15; l.color = (1, .96, .88); q = bpy.data.objects.new('s', l); s.collection.objects.link(q); q.rotation_euler = (math.radians(38), math.radians(-48), 0)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.52, .74, .80, 1); b.inputs[1].default_value = .62
    m = bpy.data.materials.new('water'); m.use_nodes = True; n = m.node_tree.nodes; k = m.node_tree.links; n.clear(); A = n.new('ShaderNodeAttribute'); A.attribute_name = 'a'; D = n.new('ShaderNodeBsdfDiffuse'); T = n.new('ShaderNodeBsdfTranslucent'); X = n.new('ShaderNodeMixShader'); X.inputs[0].default_value = .35; Z = n.new('ShaderNodeBsdfTransparent'); M = n.new('ShaderNodeMixShader'); O = n.new('ShaderNodeOutputMaterial'); C = n.new('ShaderNodeMix'); C.data_type = 'RGBA'; C.inputs[6].default_value = (.50, .78, .76, 1); C.inputs[7].default_value = (.93, .97, .96, 1)
    P = n.new('ShaderNodeSeparateColor'); k.new(A.outputs['Color'], P.inputs[0]); k.new(P.outputs[1], C.inputs[0]); [k.new(C.outputs[2], q.inputs[0]) for q in (D, T)]; k.new(D.outputs[0], X.inputs[1]); k.new(T.outputs[0], X.inputs[2]); k.new(P.outputs[0], M.inputs[0]); k.new(Z.outputs[0], M.inputs[1]); k.new(X.outputs[0], M.inputs[2]); k.new(M.outputs[0], O.inputs[0]); return m

def sheet(m, P, a, white):      # P (n, m, 3), a: how much of it is seen, white: froth or clear water
    n, k = a.shape; me = bpy.data.meshes.new('f'); i = np.arange(n * k).reshape(n, k); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); al = a.reshape(-1); F = F[al[F].max(1) > .004]
    if not len(F): return
    me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist()); c = me.color_attributes.new('a', 'FLOAT_COLOR', 'POINT'); v = np.zeros((n * k, 4)); v[:, 0] = al; v[:, 1] = white.reshape(-1); v[:, 3] = 1; c.data.foreach_set('color', v.astype('f4').ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('f', me))

def drops(m, L):      # (place, way, radius, seen): each drawn out a little the way it flies
    for p, v, r, a in L:
        u = np.linspace(0, 2 * math.pi, 9); q = np.linspace(-1, 1, 7); d = np.array(v) / (np.linalg.norm(v) + 1e-6); e = np.cross(d, (0, 1, .3)); e /= np.linalg.norm(e) + 1e-6; f = np.cross(d, e); s = np.sqrt(np.maximum(0, 1 - q ** 2))
        P = np.array(p) + r * (np.outer(q * 1.9, d)[:, None, :] + s[:, None, None] * (np.cos(u)[None, :, None] * e + np.sin(u)[None, :, None] * f)); sheet(m, P, np.full((7, 9), a), np.ones((7, 9)))

def fan(m, seed, t, lean, wide, tall, layers=3, cup=.5):
    """A torn sheet thrown up from a waterline `wide` tiles long. lean: how it is thrown to the side; cup: how far out it opens."""
    vm = math.sqrt(2 * G * tall); g = np.random.default_rng(seed); L = []
    for j in range(layers):
        n, k = 260, 150; s = np.linspace(0, 1, n)[:, None] * np.ones(k); q = np.linspace(0, 1, k) ** .8 * np.ones((n, 1)); sd = seed * 10 + j; off = g.uniform(-.12, .12); size = (1, .78, .6)[j % 3]
        lip = (.60 + .52 * noise(sd, s, 0 * s, 9, 1, 4)) * np.sin(math.pi * np.clip(s, .001, .999)) ** .40 * size      # fingers along the lip
        v = q * lip * vm; x0 = (s - .5) * wide; out = (s - .5) * 1.9 * cup + lean * (.7 + .5 * g.random()); far = (-.12, .22, -.30)[j % 3]
        rough = (noise(sd + 5, s, q, 9, 5) - .5) * (.10 * step(0, .25, t) + .30 * t * t) * (.5 + q); X = x0 + off + out * v * .52 * t * 1.6 + rough; Y = far * v * t * .9 + (noise(sd + 6, s, q, 7, 4) - .5) * .16 * step(0, .2, t); Z = v * t - G * t * t / 2 + rough * .8
        body = noise(sd + 1, s, q, 15, 2.3, 5); tear = .10 + .90 * (t / .66) ** 1.25 + .24 * q ** 3      # streaks along the flight; the holes open where it was thin
        a = step(tear - .20, tear + .30, body + .16) * step(0, .035, Z + .03) * step(0, .05, s) * step(0, .05, 1 - s) * (1 - step(.86, 1., q) * .8) * (.92 - .30 * (j > 0)); a *= 1 - step(.52, .74, t)
        sheet(m, np.stack([X, Y, np.maximum(Z, -.02)], -1), a, np.clip(.25 + .75 * body + .5 * q * step(.05, .3, t), 0, 1))
        for _ in range((8, 4, 2)[j % 3]):
            i = int(g.integers(20, n - 20)); v1 = float(lip[i, -1] * vm * g.uniform(.86, 1.12)); d = (float(out[i, -1]) * v1 * .83 + g.uniform(-.25, .25), far * v1 * .9, v1); z = v1 * t - G * t * t / 2
            if t > .10 and z > 0: L.append(((float(x0[i, 0]) + off + d[0] * t, d[1] * t, z), (d[0], d[1], v1 - G * t), g.uniform(.006, .013), .7))
    drops(m, L)

def jet(m, seed, t):
    """A ball falls in: a low crown all round, then a torn column that rises out of the middle and falls back."""
    g = np.random.default_rng(seed); L = []; n, k = 360, 90; s = np.linspace(0, 1, n)[:, None] * np.ones(k); q = np.linspace(0, 1, k) * np.ones((n, 1)); ang = s * 2 * math.pi; ring = lambda sd, f, h, o=4: noise(sd, np.cos(ang) * .5 + .5, np.sin(ang) * .5 + .5 + q * h, f, f, o)
    lip = (.45 + .70 * ring(seed, 9, 0, 4)); v = q * lip * math.sqrt(2 * G * .52); r = .10 + v * t * .42; Z = v * t - G * t * t / 2; body = ring(seed + 1, 13, .25); tear = .16 + 1.10 * (t / .46); a = step(tear - .2, tear + .3, body + .16) * step(0, .035, Z + .03) * .85 * (1 - step(.45, .6, t))
    sheet(m, np.stack([r * np.cos(ang), r * np.sin(ang), np.maximum(Z, -.02)], -1), a, np.clip(.3 + .8 * body, 0, 1))
    for j, (h, w) in enumerate(((1.25, .13), (1.0, .20), (.7, .28))):
        T = t - .04; 
        if T <= 0: break
        lip = .55 + .6 * ring(seed + 10 + j, 6, 0, 4); v = q * lip * math.sqrt(2 * G * h); Z = v * T - G * T * T / 2; r = w * (.55 + .5 * ring(seed + 30 + j, 3, .5)) * (1 - .45 * q) * (1 + 1.5 * T) ; X = r * np.cos(ang) + (.10 - .06 * j) * v * T * .4
        body = ring(seed + 20 + j, 9, .6, 5); tear = -.02 + 1.05 * (T / .66) ** 1.1 + .3 * q ** 3; a = step(tear - .2, tear + .3, body + .16) * step(0, .035, Z + .03) * (.8 - .15 * j) * (1 - step(.55, .74, T)); sheet(m, np.stack([X, r * np.sin(ang), np.maximum(Z, -.02)], -1), a, np.clip(.35 + .7 * body + .3 * q, 0, 1))
    for _ in range(12):
        b = g.uniform(0, 6.28); v1 = g.uniform(3.2, 5.9); o = g.uniform(.25, .95); z = v1 * t - G * t * t / 2
        if t > .10 and z > 0: L.append(((o * math.cos(b) * t, o * math.sin(b) * t, z), (o * math.cos(b), o * math.sin(b), v1 - G * t), g.uniform(.006, .013), .7))
    drops(m, L)

def lather(m, seed, u):
    """Foam on the water: a broken ring that runs outward, streaks inside it, and it thins out. u 0 to 1 is two seconds."""
    n = 420; R = 1.72; x = np.linspace(-R, R, n)[:, None] * np.ones(n); y = x.T; r = np.hypot(x, y); b = np.arctan2(y, x); grow = .34 + 1.06 * (1 - (1 - u) ** 2.2); wob = 1 + .30 * (noise(seed, np.cos(b) * .5 + .5, np.sin(b) * .5 + .5, 2.2, 2.2, 3) - .5); rr = r / (grow * wob)
    X, Y = x / (.55 + .45 * grow) / 3.4 + .5, y / (.55 + .45 * grow) / 3.4 + .5; warp = noise(seed + 3, X, Y, 4, 4, 3) - .5; cell = noise(seed + 1, X + warp * .16, Y - warp * .16, 9, 9, 4); lace = 1 - np.abs(cell - .5) * 2      # threads of foam, as they stand on water that has been stirred
    streak = noise(seed + 2, X * .5 + Y * .5 + warp * .1, Y - X, 5, 17, 3); band = np.exp(-((rr - .90) / (.10 + .05 * u)) ** 2); inner = 1 - step(.55, 1.0, rr)
    a = band * step(.60 + .30 * u, .92 + .10 * u, lace * .75 + streak * .35) * .95 + inner * step(.72 + .26 * u, .98 + .12 * u, lace * .82 + streak * .28) * .85; a += (1 - step(.0, .8, rr)) * (1 - step(0, .30, u)) * step(.35, .8, cell + .25 * (1 - u)) * .8
    a = np.clip(a, 0, 1) * step(0, .05, u + .03) * (1 - step(.55, 1., u) * .9) * (1 - step(1.55, 1.70, r)); sheet(m, np.stack([x, y, .012 * cell], -1), a, .45 + .55 * lace)

SETS = [('fan', 14, [lambda m, t, v=v: fan(m, 21 + 7 * v[0], t, *v[1:]) for v in ((0, -.42, 1.05, .95), (1, .0, 1.15, 1.15), (2, .42, 1.05, .95), (3, -.20, .85, .72), (4, .22, .90, .78))], .74), ('jet', 14, [lambda m, t, s=s: jet(m, s, t) for s in (101, 211)], .78), ('lather', 12, [lambda m, t, s=s: lather(m, s, t) for s in (301, 401)], 1.)]
cut, pos, sets, x, y, row = [], [], {}, 0, 0, 0
for name, n, kinds, long in SETS:
    sets[name] = [len(cut), n, len(kinds)]
    for f in kinds:
        for i in range(n):
            m = reset(); f(m, (i + .45) / n * long); p = os.path.join(OUT, 'one.png'); bpy.context.scene.render.filepath = p; bpy.ops.render.render(write_still=True); im = np.array(Image.open(p).convert('RGBA')); im[im[..., 3] < 7] = 0; im = Image.fromarray(im); b = im.getchannel('A').getbbox() or (0, 0, 1, 1); cut.append((im.crop(b), AX - b[0], AY - b[1]))
        print(name, len(cut), flush=True)
for q, ax, ay in cut:
    if x + q.width > 2048: x, y, row = 0, y + row + 1, 0
    pos.append([x, y, q.width, q.height, ax, ay]); x += q.width + 1; row = max(row, q.height)
o = Image.new('RGBA', (2048, y + row)); [o.paste(q[0], p[:2]) for q, p in zip(cut, pos)]
o.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(os.path.join(OUT, 'surge.png'), optimize=True); json.dump({'group': 'effects', 'entry': dict(file='surge.png', pixel=DENS, frames=pos, sets=sets)}, open(os.path.join(OUT, 'surge.json'), 'w')); os.remove(os.path.join(OUT, 'one.png'))
print(o.size, os.path.getsize(os.path.join(OUT, 'surge.png')))
if LOOK: g = Image.new('RGBA', o.size, (44, 128, 122, 255)); g.alpha_composite(Image.open(os.path.join(OUT, 'surge.png')).convert('RGBA')); g.convert('RGB').save(os.path.join(OUT, 'look.png'))
