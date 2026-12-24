"""The opening of the game: five scenes, from the village on the river to the line of war, and the name of the game cut in stone. Full-resolution pictures, not sprites.

    python3 tools/blender/opening.py <outdir> <scene>[:<layer>,...]       scene: gram, nagar, kila, shahi, war, title
    W=640 SAMPLES=24        width of the picture (16:9) and light samples; LAYERS=1 also writes every layer by itself; TALL=1 the upright framing for phones

Each scene is a function that builds the land, then calls picture() with its layers from the farthest to the nearest. The figures and houses
are the game's own, baked by opening_cast.py into <outdir>/../cast. Light, haze and colour: the "wide pictures" part of scenery.py.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
from scenery import *
from scenery import Net, Sk, paint_of
import opening_cast as cast
import numpy as np, math, time

W = int(os.environ.get('W', 640)); H = W * 9 // 16; TALL = bool(os.environ.get('TALL'))
if TALL: W, H = H, W
SAMPLES = int(os.environ.get('SAMPLES', 24)); CAST = os.environ.get('CAST', os.path.join(os.path.dirname(OUT), 'cast'))
L3 = lambda h, k=1.: np.array(lin(h)) * k
P2 = 2 * math.pi


# ------------------------------------------------------------------ layers
class Layer:
    """Things that move together. kind: solid (models), dust (cards of light), sky."""
    def __init__(s, name, kind='solid', **k): s.name, s.kind, s.k, s.o = name, kind, k, []
    def add(s, *o):
        for q in o: s.o += q if isinstance(q, list) else [q]
        return o[0] if o else None
    def grab(s, before): s.o += [o for o in bpy.data.objects if o not in before and o.type == 'MESH']; return s


def here(): return set(bpy.data.objects)


def put(layer, name, x, y, z=0., turn=0., size=1., colour='#a01c18', tilt=(0, 0)):
    """One of the cast, set down on the land."""
    a = cast.load(CAST, name)
    if name.startswith('flag_') and not a.get('thin'): a['thin'] = 1; [sheer(m) for m in a.data.materials if m]
    o = a.copy(); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (R(tilt[0]), R(tilt[1]), R(turn)); o.scale = (size,) * 3 if not isinstance(size, tuple) else size; o.color = (*lin(colour), 1); layer.o.append(o); return o


def sheer(m, k=.6):
    """Thin cloth: light from behind shines through."""
    nt = m.node_tree; b = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None); o = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL')
    if not b or b.inputs['Metallic'].default_value > .1: return
    t = nt.nodes.new('ShaderNodeBsdfTranslucent'); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = k; c = b.inputs['Base Color']
    if c.links: nt.links.new(c.links[0].from_socket, t.inputs[0])
    else: t.inputs[0].default_value = c.default_value
    nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0])


def picture(name, layers, sun, haze, finish_kw, pick=None):
    """Renders the layers one by one and lays them over each other. haze: arguments of air()."""
    t0 = time.time(); back = None; keep = []
    for l in layers:
        if pick and l.name not in pick: continue
        for q in layers:      # the grounds of the layers overlap: only one of them is there at a time, or they would darken each other
            for o in q.o:
                if o.get('land'): o.hide_render = q is not l
        f = os.path.join(OUT, name + '_' + l.name); a, d = shoot(f + '.exr', l.o, sky=l.kind == 'sky', samples=l.k.get('samples', 8 if l.kind != 'solid' else None))
        if l.kind == 'solid': a = air(a, d, sun, **{**haze, **l.k.get('haze', {})})
        if l.k.get('blur'):
            from scipy.ndimage import gaussian_filter as G
            a = np.dstack([G(a[..., i], l.k['blur'] * W / 1280) for i in range(4)])
        np.save(f + '.npy', a.astype(np.float16)); os.remove(f + '.exr'); keep.append(l.name); print(name, l.name, len(l.o), 'things', round(time.time() - t0, 1), 's', flush=True)
    for l in layers:
        f = os.path.join(OUT, name + '_' + l.name + '.npy')
        if not os.path.exists(f): continue
        a = np.load(f).astype(np.float32)
        if a.shape[1] != W: continue
        back = a if back is None else over(back, a)
    im = finish(back[..., :3], **finish_kw); Image.fromarray(im.astype(np.uint8)).save(os.path.join(OUT, name + '.png')); print('picture', name, round(time.time() - t0, 1), 's', flush=True)


# ------------------------------------------------------------------ sky and dust
def cloud_sky(sun, zenith, middle, low, glow, lit, dark, amount=.5, scale=1.6, glow_pow=9., disc=30., disc_size=.9985, stretch=(1, 2.2), seed=0., strength=1., haze_line=.05, power=1.):
    """The sky as light and as picture. Clouds are sheets above the land, seen in perspective, bright on the edge that looks to the sun."""
    w = bpy.context.scene.world; nt = w.node_tree; n = Net(nt); bg = next(q for q in nt.nodes if q.type == 'BACKGROUND'); d = n.pos('Generated'); x, y, z = n.split(d); s = Vector(sun).normalized()
    c = n.m('MAXIMUM', n.v('DOT_PRODUCT', d, tuple(s)), 0.); e = n.m('MAXIMUM', z, 0.)
    base = n.mix(n.step(e, 0, .22), low, n.mix(n.step(e, .12, .62), middle, zenith)); g = c ** glow_pow; base = n.mix(g * .85, base, glow)
    def sheet(high, sc, lo, hi, k, warp):
        q = n.vec(x / (e + high) + seed, y / (e + high), seed * 1.7); p = n.v('MULTIPLY', q, (sc * stretch[0], sc * stretch[1], sc)); a = n.noise(p, 1, 9, .56, warp); of = Vector((s.x * stretch[0], s.y * stretch[1], 0)).normalized() * .14
        b = n.noise(n.v('ADD', p, tuple(of)), 1, 7, .56, warp); cov = n.step(a, lo, hi); thin = n.step(a, lo, lo + .10); edge = n.step((a - b) * 5 + .45 - (a - lo) * k, 0, 1); return cov, edge
    cov, edge = sheet(.13, scale, .60 - .2 * amount, .78 - .2 * amount, 1.2, .35); near = c ** 3.; litc = n.mix(near, n.mix(.55, lit, middle), lit); body = n.mix(edge, n.mix(near * .5, dark, lit), litc)
    fade = n.step(e, haze_line, haze_line + .16); col = n.mix(cov * fade * .92, base, body)
    cov2, e2 = sheet(.05, scale * .42, .52 - .1 * amount, .70 - .1 * amount, 1.0, .6); col = n.mix(cov2 * n.step(e, .015, .07) * (1 - n.step(e, .14, .30)) * .7, col, n.mix(e2, n.mix(near * .7, dark, glow), litc))
    if disc_size > 1: n.put(n.v('SCALE', col, power), bg.inputs[0]); bg.inputs[1].default_value = strength; return       # no sun in sight
    sunny = n.step(c, disc_size, disc_size + (1 - disc_size) * .25); lp = nt.nodes.new('ShaderNodeLightPath'); col = n.mix(sunny * Sk(n, lp.outputs[0]), col, tuple(q * disc for q in lin(glow)))
    n.put(n.v('SCALE', col, power), bg.inputs[0]); bg.inputs[1].default_value = strength


def dust_card(layer, x, y, w, h, colour, shade_, thick=.8, scale=1.4, seed=0., z=0., soft=.5, power=1., sun_at=(.4, .3), ragged=.45):
    """A curtain of dust or smoke that faces the camera: billows of noise, bright towards the sun, gone at its edges. sun_at: where the sun stands behind it (0 to 1, 0 to 1)."""
    m = bpy.data.materials.new('dust'); nt = m.node_tree; nt.nodes.clear(); n = Net(nt); p = n.pos('Generated'); u, _, v = n.split(p); asp = w / h; q = n.vec(u * asp * scale + seed, v * scale, seed * 3.1)
    a = n.noise(q, 1.6, 8, .58, .5); b = n.noise(n.v('ADD', q, ((sun_at[0] - .5) * .12, .09, 0)), 1.6, 6, .58, .5); side = n.step(u, 0, .22) * (1 - n.step(u, .78, 1)); top = 1 - n.step(v + (a - .5) * 2 * ragged, 1 - soft, 1.); foot = n.step(v, 0, .10)
    al = n.m('MINIMUM', n.step(a, .30, .74) * side * top * foot * thick * 1.5, thick); lit = n.step((a - b) * 6 + .5, 0, 1); far = n.v('DISTANCE', n.vec(u * asp, v, 0), (sun_at[0] * asp, sun_at[1], 0)); near = 1 - n.step(far, 0, .9 * max(1, asp * .5))
    c = n.mix(lit * .75 + .0, shade_, colour); c = n.mix(near * .6, c, colour); em = n.node('Emission', Color=c, Strength=near * power * .9 + power * .55); tr = n.node('BsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); n.put(al, mx.inputs[0]); nt.links.new(tr.o, mx.inputs[1]); nt.links.new(em.o, mx.inputs[2]); out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs[0])
    o = mesh([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, None, (x, y, z)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; layer.o.append(o); return o


def birds(layer, at, spread, n, size, seed=1, colour='#1a1210'):
    """A loose flock far off, each bird caught at its own moment of the wing beat."""
    g = random.Random(seed); m = mat(colour, .9)
    for k in range(n):
        s = size * g.uniform(.7, 1.2); f = g.uniform(-.35, .75); c = Vector(at) + Vector((g.gauss(0, spread[0]), g.gauss(0, spread[1]), g.gauss(0, spread[2]))); t = g.uniform(-.25, .25); V = [(0, .30, 0), (-.05, 0, .02), (.05, 0, .02), (0, -.34, 0)]
        for e in (-1, 1): V += [(e * .5, .06, .32 * f + .05), (e * .48, -.12, .30 * f + .05), (e * 1.05, -.16, .12 * f + .02)]
        layer.o.append(mesh([(v[0] * s, v[1] * s, v[2] * s) for v in V], [(0, 1, 3), (0, 3, 2), (1, 0, 4, 5), (4, 6, 5), (2, 8, 7, 0), (7, 8, 9)], m, None, c, (g.uniform(-20, 20), g.uniform(-25, 25), g.uniform(50, 130)), smooth=False))


# ------------------------------------------------------------------ land
def land(layer, x0, x1, y0, y1, height, m, nx=160, ny=160, near=2., dry=None):
    """A stretch of ground, finer towards the camera. height(x, y) -> z, for whole arrays. dry: leave out what lies deeper than this, under water."""
    t = np.linspace(0, 1, ny); ys = y0 + (y1 - y0) * (np.exp(near * t) - 1) / (math.exp(near) - 1); k = np.linspace(0, 1, nx); X = x0 + (x1 - x0) * k; X, Y = np.meshgrid(X, ys); Z = height(X, Y); i = np.arange(nx * ny).reshape(ny, nx)
    F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = F if dry is None else F[Z.ravel()[F].max(1) > dry]; o = mesh(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), F.tolist(), m); o['land'] = 1; layer.o.append(o); return o


def fbm(x, y, f=1., oct=4, seed=0):
    """Soft hills of noise for whole arrays, about -1 to 1."""
    g = np.random.default_rng(seed); s = np.zeros(np.broadcast(x, y).shape)
    for k in range(oct):
        for _ in range(3): a = g.uniform(0, P2); s = s + .5 ** k / 2.2 * np.sin((np.cos(a) * x + np.sin(a) * y) * f * 2 ** k * g.uniform(.7, 1.3) + g.uniform(0, P2) + 1.3 * np.sin((np.cos(a + 1.3) * x + np.sin(a + 1.3) * y) * f * 2 ** k * .6))
    return s


def tuft(n=60, tall=.34, wide_=.20, lean_=.5, seed=0, colours=('#4a4a22', '#5d5628', '#3c451e', '#6e6030'), heads=False):
    """A clump of grass, one mesh to be copied."""
    g = random.Random(seed); V, F, C = [], [], []
    for k in range(n):
        a, r = g.uniform(0, P2), wide_ * g.random() ** .6; x, y = r * math.cos(a), r * math.sin(a); h = tall * g.uniform(.5, 1.15); b = a + g.uniform(-.8, .8); l = lean_ * g.uniform(.2, 1) * h; t = g.uniform(.004, .009); s = Vector((-math.sin(b), math.cos(b), 0)) * t; c = lin(g.choice(colours)); i = len(V)
        for q in range(4): u = q / 3; p = Vector((x + math.cos(b) * l * u * u, y + math.sin(b) * l * u * u, h * (u - .18 * u * u * lean_))); w_ = 1 - u * .95; V += [p - s * w_, p + s * w_]; C += [[e * (.45 + .75 * u) for e in c]] * 2
        F += [(i + 2 * q, i + 2 * q + 1, i + 2 * q + 3, i + 2 * q + 2) for q in range(3)]
        if heads and g.random() < .5:
            for q in range(5): p = Vector(V[-1]) + Vector((g.uniform(-.012, .012), g.uniform(-.012, .012), .02 * q)); j = len(V); V += [p, p + Vector((.012, 0, .02)), p + Vector((0, .006, .045)), p + Vector((-.012, 0, .02))]; C += [lin('#c9ae72')] * 4; F.append((j, j + 1, j + 2, j + 3))
    m = bpy.data.materials.get('blades')
    if not m:
        def f(n): return {'Base Color': n.node('Attribute', 0, {'attribute_name': 'col'}), 'Transmission Weight': 0., 'Subsurface Weight': 0.}
        m = paint_of('blades', f, .7)
    o = mesh(V, F, m, cols=C); bpy.context.scene.collection.objects.unlink(o); return o


def sow(layer, kinds, n, place, z, size=(.7, 1.4), seed=1):
    """Copies of small things over the ground. place(rng) -> (x, y) or None."""
    g = random.Random(seed)
    for k in range(n):
        p = place(g)
        if p is None: continue
        o = g.choice(kinds).copy(); bpy.context.scene.collection.objects.link(o); o.location = (*p, float(z(np.array(p[0]), np.array(p[1])))); o.rotation_euler = (0, 0, g.uniform(0, P2)); s = g.uniform(*size); o.scale = (s, s, s * g.uniform(.8, 1.2)); layer.o.append(o)


# ------------------------------------------------------------------ e. the line of war at sunrise
HOUSES = [('mewar', '#a81c1a'), ('chola', '#a01818'), ('chauhan', '#d8641a'), ('maurya', '#1b3768'), ('maratha', '#e06a14'), ('magadha', '#6e1814'), ('pandya', '#b02018'), ('kalinga', '#177a74'), ('gupta', '#dca51c'), ('sikh', '#e0ac1c'), ('hoysala', '#1c5430'), ('ahom', '#20201e'), ('rashtrakuta', '#2c7030')]


def pole(layer, x, y, z, tall, name, size=1., lean_=(0, 0), turn=0.):
    m = mat('#5a3a22', .7, 0, .3, 14); a = Vector((x, y, z)); b = Vector((x + lean_[0], y + lean_[1], z + tall)); layer.o.append(rod(a, b, .028 * size ** .5, m, None, .02 * size ** .5, 8)); return put(layer, 'flag_' + name, b.x, b.y, b.z - .05, turn, size)


def war(pick):
    s = wide(W, H, SAMPLES); g = random.Random(11); sun = Vector((-.30, 1, .080)).normalized()
    camera((0, 0, 2.35), (0, 10, 3.35), 30)
    sunlight(sun, '#ffb060', 21, .8)
    cloud_sky(sun, zenith='#2c4478', middle='#b87f95', low='#f3a070', glow='#ffb052', lit='#ffb084', dark='#6a567e', amount=.62, scale=1.3, disc=30, glow_pow=12, strength=1.0, seed=3.3)
    hgt = lambda x, y: .16 * fbm(x, y, .22, 3, 2) + .05 * fbm(x, y, 1.4, 3, 5) + .012 * np.maximum(y - 30, 0)
    def soil(n): p = n.world(); a = n.noise(p, .5, 8, .62); b = n.noise(p, 5, 6, .6); c = n.mix(n.step(a, .4, .62), '#5b4327', '#8a6a3e'); return {'Base Color': n.mix(n.step(b, .45, .7) * .6, c, '#3f3a1e'), 'Normal': n.bump(b, .10, .8)}
    ground = paint_of('soil', soil, .95)
    sky, hills, far, mid, line, front = Layer('sky', 'sky'), Layer('hills', haze=dict(most=.80)), Layer('far'), Layer('mid'), Layer('line'), Layer('front'); d1, d2, d3 = Layer('dust1', 'dust'), Layer('dust2', 'dust'), Layer('dust3', 'dust')
    hero, d4 = Layer('hero'), Layer('dust4', 'dust')
    # far land and hills
    land(hills, -900, 900, 120, 1000, lambda x, y: 1 + np.clip((y - 300) / 300, 0, 1) * (22 + 26 * fbm(x, y, .006, 5, 9)) + np.clip((y - 650) / 250, 0, 1) * (25 + 40 * fbm(x, y, .004, 5, 21)), ground, 240, 90).visible_shadow = False      # they would hide the sun from everybody
    land(far, -160, 160, 34, 200, hgt, ground, 120, 60); land(mid, -60, 60, 15, 48, hgt, ground, 120, 60); land(line, -30, 30, 6, 20, hgt, ground, 140, 80); land(hero, -20, 20, 5, 10.6, hgt, ground, 120, 60); land(front, -12, 12, 1.0, 5.6, hgt, ground, 160, 90)
    Z = lambda x, y: float(hgt(np.array(float(x)), np.array(float(y)))); LX = lambda y: 2.3 - .27 * (y - 9) + .0004 * (y - 9) ** 2          # the front of the line: it runs back towards the sun
    lay = lambda y: hero if y < 9.7 else line if y < 17 else mid if y < 40 else far; turn = 176
    # elephants stand in the front of the line
    row = [(9.2, 0)] + [(y, 0) for y in (16.5, 25, 35, 47, 62, 80, 100, 124)]
    for i, (y, off) in enumerate(row):
        x = LX(y) + off + (.7 if i % 2 else 0); f, c = HOUSES[(i * 5 + 1) % len(HOUSES)]; e = put(lay(y), ('warelephant_guard_0', 'warelephant_walk_2', 'warelephant_walk_6', 'elephant_walk_2')[i % 4], x, y, Z(x, y), turn + g.uniform(-6, 6), 1.12, c); pole(lay(y), x + 1.05, y + .35, Z(x, y) + 1.6, 3.5 + .5 * g.random(), f, 1.25, (.12, 0))
    # foot soldiers and horse in blocks, each with its banner
    foot = {'spear': ['spearman_walk_%d' % k for k in (0, 2, 4, 6)] + ['spearman_guard_0'], 'chola': ['cholaguard_walk_1', 'cholaguard_walk_5', 'cholaguard_guard_0'], 'bow': ['archer_walk_1', 'archer_walk_5'], 'guard': ['guardsman_walk_2', 'guardsman_walk_6'], 'horse': ['rajput_idle_0', 'rajput_guard_0', 'rajput_walk_2'], 'savar': ['savar_guard_0', 'savar_walk_3']}
    y = 8.2; b = 0
    while y < 150:
        dy = .95 + y * .012; near_e = min(abs(y - q[0]) for q in row); kind = list(foot)[(b * 7 + int(y / 6)) % 6]; f, c = HOUSES[(b * 3) % len(HOUSES)]; b += 1; step_ = 1.9 if kind in ('horse', 'savar') else .82; x = LX(y) + (3.6 if near_e < 1.7 else .2) + g.uniform(0, .4); end = .62 * y + 6; k = 0
        if y < 11.4: x = LX(y) + 4.6
        while x < end and k < 40:
            put(lay(y), g.choice(foot[kind]), x, y + g.uniform(-.22, .22), Z(x, y), turn + g.uniform(-9, 9), g.uniform(.95, 1.05), c)
            if k % 9 == 4: pole(lay(y), x + .2, y + .3, Z(x, y), g.uniform(3.2, 4.6), HOUSES[(b * 3 + k // 9) % len(HOUSES)][0], g.uniform(.9, 1.25), (g.uniform(-.1, .2), 0))
            x += step_ * g.uniform(.85, 1.2); k += 1
        y += dy * (1.5 if kind in ('horse', 'savar') else 1)
    # the one who rides before the line, against the sun
    put(line, 'rajput_guard_0', -4.4, 14.4, Z(-4.4, 14.4), 170, 1.1, '#d8641a'); put(line, 'rajput_idle_0', -2.9, 15.6, Z(-2.9, 15.6), 176, 1.0, '#a81c1a'); pole(line, -2.6, 15.7, Z(-2.6, 15.7) + .7, 3.0, 'mewar', 1.2)
    for q, (x, y) in enumerate(((-2.75, 4.3), (-1.95, 4.6), (-3.4, 4.9), (-2.45, 3.7))): put(front, foot['spear'][q], x, y, Z(x, y) + .42, 172 + 6 * q, 1.05, '#a01818')
    birds(far, (-16, 90, 21), (7, 8, 2.6), 13, .75, 3)
    # grass before us
    ks = [tuft(70, .34, .2, .6, q) for q in range(4)] + [tuft(40, .55, .12, .4, 9, heads=True)]
    sow(front, ks, 420, lambda r: (lambda y: (r.uniform(-.7, .7) * (y + 1.5), y))(1.6 + 3.6 * r.random() ** 1.3), hgt, (.5, 1.1)); sow(hero, ks, 170, lambda r: (r.uniform(-8, 8), r.uniform(5.4, 9.5)), hgt, (.6, 1.2), 15); [put(line, foot['horse'][q % 3], x, y, Z(x, y), 174 + 4 * q, 1.02, '#a81c1a') for q, (x, y) in enumerate(((-7.2, 16.2), (-6.3, 16.9)))]; sow(line, ks, 300, lambda r: (r.uniform(-13, 13), r.uniform(10.5, 17)), hgt, (.6, 1.2), 5); sow(mid, ks[:3], 500, lambda r: (r.uniform(-22, 8), r.uniform(17, 34)), hgt, (.8, 1.6), 6)
    # dust
    warm, cool = L3('#ffc98a', 1.5), L3('#a2768a', .75); A = lambda l, x, y, w, h, t, sd, sc=1.4, **k: dust_card(l, x, y, w, h, tuple(warm), tuple(cool), t, sc, sd, Z(x, y) - .6, **k)
    A(d1, -10, 62, 150, 13, .70, 1.2, 1.2, sun_at=(.45, .3)); A(d2, 3, 18.5, 52, 3.2, .42, 4.7, 1.3, sun_at=(.32, .4)); A(d4, 2.4, 10.3, 24, 2.1, .42, 2.9, 1.1, sun_at=(.22, .5), soft=.7); A(d3, 1, 6.0, 16, .8, .16, 7.9, 1.0, sun_at=(.25, .5), soft=.8)
    haze = dict(near=L3('#ffb768', 1.7), away=L3('#8d7ba4', .55), thick=.006, low=.010, fall=5, glow=7, most=.93)
    picture('war', [sky, hills, d1, far, mid, d2, line, d4, hero, d3, front], sun, haze, dict(expose=1.12, bloom=.16, warm=.2, vivid=1.2), pick)


# ------------------------------------------------------------------ d. Shahi: the palace over the water garden, golden evening
def water(name, deep='#0c2a30', shallow='#2f5a58', ripple=.05, scale=6., rough=.04, stretch=(1, 1, 1)):
    """Still or slowly moving water: dark in itself, it lives from what it mirrors."""
    def f(n):
        p = n.v('MULTIPLY', n.world(), stretch); a = n.noise(p, scale, 4, .55); b = n.noise(p, scale * .13, 3, .5); lw = n.node('LayerWeight', 1, _0=.35)
        return {'Base Color': n.mix(lw, deep, shallow), 'Normal': n.bump(a * .6 + b, ripple, 1.), 'IOR': 1.33, 'Specular IOR Level': .9}
    return paint_of(name, f, rough)


def shahi(pick):
    s = wide(W, H, SAMPLES); g = random.Random(5); sun = Vector((-.88, -.34, .21)).normalized(); T = 3.6
    camera((1.6, -9.2, T + 2.75), (3.2, 50, 3.2), 29); sunlight(sun, '#ffb060', 13, .7)
    cloud_sky(sun, zenith='#2c5f9e', middle='#8fa6bc', low='#ffc083', glow='#ffba70', lit='#ffd4a4', dark='#a07a90', amount=.80, scale=.85, disc_size=2, disc=1, glow_pow=7, strength=1.0, seed=6.4, stretch=(1, 1.3))
    sky, hills, far, palace, garden, near = Layer('sky', 'sky'), Layer('hills'), Layer('far'), Layer('palace'), Layer('garden'), Layer('near'); d1 = Layer('dust1', 'dust')
    def lawn(n): p = n.world(); a = n.noise(p, .8, 7, .6); return {'Base Color': n.mix(n.step(a, .38, .62), '#6f7434', '#a08a4c'), 'Normal': n.bump(n.noise(p, 9, 4, .6), .05)}
    earth = paint_of('lawn', lawn, .95); flat0 = lambda x, y: 0 * x
    land(hills, -900, 900, 330, 1100, lambda x, y: np.clip((y - 420) / 300, 0, 1) * (22 + 30 * fbm(x, y, .006, 5, 4)) + np.clip((y - 760) / 250, 0, 1) * (30 + 46 * fbm(x, y, .004, 5, 12)), earth, 240, 90)
    land(far, -500, 500, 70, 420, lambda x, y: -.6 + .3 * fbm(x, y, .05, 3, 3), earth, 80, 40); far.o.append(mesh([(-600, 150, -.35), (600, 175, -.35), (600, 250, -.35), (-600, 235, -.35)], [(0, 1, 2, 3)], water('river', ripple=.12, scale=.8)))
    for k in range(150):
        y = g.uniform(78, 330); x = g.uniform(-.75, .75) * y
        if 142 < y < 258: continue
        put(far, g.choice(['scenery_neem', 'scenery_mango', 'scenery_palmyra', 'scenery_datepalm', 'scenery_mango']), x, y, -.5, g.uniform(0, 360), g.uniform(2.2, 3.4))
    for k in range(70):
        y = g.uniform(255, 330); x = g.uniform(-.2, .75) * y; put(far, g.choice(['age4_house', 'age4_house2', 'age4_house2']), x, y, -.4 + g.uniform(0, 2), g.choice((0, 0, 90, 20)), g.uniform(1.8, 3.0), g.choice([c for _, c in HOUSES]))
    put(palace, 'opening_places_palace', 0, 56, 0, 0, 1., '#a81c1a')
    for k in range(26): x = g.choice((-1, 1)) * g.uniform(24, 60); put(palace, g.choice(['scenery_neem', 'scenery_mango', 'scenery_coconut', 'scenery_datepalm']), x, g.uniform(52, 72), 0, g.uniform(0, 360), g.uniform(2.0, 3.0))
    for x, n_ in ((-21.2, 'mewar'), (21.2, 'mewar'), (-9, 'mewar'), (9, 'mewar')): pole(palace, x, 56 + (0 if abs(x) > 20 else 3), 8, 9.5 if abs(x) < 20 else 6.5, n_, 2.0)
    land(garden, -90, 90, -1, 80, flat0, earth, 40, 40); put(garden, 'opening_places_pool', 0, 2.5); garden.o.append(mesh([(-2.45, 2.5, .13), (2.45, 2.5, .13), (2.45, 50.5, .13), (-2.45, 50.5, .13)], [(0, 1, 2, 3)], water('poolw', ripple=.012, scale=2.2, rough=.02)))
    for e in (-1, 1):
        for j in (0, 1):
            for i in (0, 1): put(garden, 'opening_places_beds', e * (3.1 + i * 12.6) + (0 if e > 0 else -12), 3.0 + j * 23.2)
    for k in range(34):
        a = g.choice(((3.5, 1), (-3.5, 1), (0, 0))); y = g.uniform(6, 50) if a[1] else g.uniform(47.5, 50.5); x = a[0] + g.uniform(-.35, .35) if a[1] else g.uniform(-9, 9); put(garden, g.choice(['villagerw_walk_2', 'villagerw_walk_6', 'villagerw_idle_0', 'matchlockman_idle_0', 'villager_idle_0']), x, y, .05, g.uniform(0, 360) if a[1] else g.choice((80, 270)), 1, g.choice([c for _, c in HOUSES]))
    for k in range(46): put(garden, g.choice(['villagerw_walk_2', 'villagerw_walk_6', 'matchlockman_idle_0', 'villager_walk_1', 'savar_guard_0'] if k % 5 else ['savar_walk_3', 'savar_guard_0']), g.uniform(-19, 19), g.uniform(49, 52.6), .05, g.choice((0, 180)) + g.uniform(-30, 30), 1.05, g.choice([c for _, c in HOUSES]))
    for x, a in ((-12.5, 12), (12.8, 172)): put(garden, 'elephant_walk_2', x, 50.8, .05, a, 1.15, '#a81c1a')
    # the terrace before us
    near.o.append(box(30, 8, T, (0, -4.02, T / 2 - .02), mat('#8f4432', .9, 0, .2, 4))); put(near, 'opening_places_terrace', 0, 0, T)
    put(near, 'cannon_idle_0', 3.9, -3.5, T, 96, 1.0, '#a81c1a'); put(near, 'matchlockman_guard_0', -3.2, -1.3, T, 82, 1.04, '#a81c1a'); put(near, 'matchlockman_idle_0', -2.2, -1.6, T, 60, 1.04, '#a81c1a'); put(near, 'matchlockman_idle_0', 6.3, -1.4, T, 100, 1.04, '#a81c1a')
    pole(near, -2.75, -1.3, T, 4.7, 'mewar', 1.35); pole(near, 6.9, -.9, T, 4.2, 'mewar', 1.1)
    for k in range(6): near.o.append(rod((-34 + k * 4.2, -12.5 - k * .6, T), (-34 + k * 4.2, -12.5 - k * .6, T + 9), .55, mat('#8f4432', .9)))
    warm, cool = L3('#ffcfa0', .9), L3('#b79ab0', .7); dust_card(d1, 0, 52, 120, 9, tuple(warm), tuple(cool), .28, 1.0, 3.3, -.5, sun_at=(.1, .8))
    picture('shahi', [sky, hills, far, palace, d1, garden, near], sun, dict(near=L3('#ffd09a', 1.1), away=L3('#c9a0a8', .62), thick=.0016, low=.0022, fall=8, glow=3, most=.9), dict(expose=1.05, bloom=.10, warm=.2, vivid=1.12), pick)


# ------------------------------------------------------------------ c. Kila: the granite fort in the monsoon storm
def to_path(X, Y, P):
    """Distance of every place to a line of (x, y, z) points, and the height of the line there."""
    best = np.full(np.broadcast(X, Y).shape, 1e9); Zp = np.zeros_like(best)
    for (x0, y0, z0), (x1, y1, z1) in zip(P, P[1:]):
        dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot(X - x0 - t * dx, Y - y0 - t * dy); m = d < best; best = np.where(m, d, best); Zp = np.where(m, z0 + t * (z1 - z0), Zp)
    return best, Zp


def boulders(m, n=5):
    """Rounded granite boulders, meshes to be copied; radius about 1."""
    out = []
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); s = Vector((k * 7.3, 1.7 * k, 3.1)); q = Vector((1, .72 + .1 * (k % 3), .62 + .12 * (k % 2)))
        for v in bm.verts:
            p = v.co.copy(); f = 1 + .34 * pn.noise(p * .9 + s) + .12 * pn.noise(p * 2.3 + s) - .10 * max(0, 1 - abs(pn.noise(p * 1.4 + s * 2)) / .05) + .018 * pn.fractal(p * 7 + s, 1, 2, 4); v.co = Vector((p.x * q.x, p.y * q.y, p.z * q.z)) * f
        me = bpy.data.meshes.new('boulder'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); out.append(bpy.data.objects.new('boulder', me))
    return out


def torch(layer, x, y, z, size=1., power=60., light=True):
    """A flame: a bright core in a softer tongue, and the light it throws."""
    fl = bpy.data.materials.get('flame')
    if not fl:
        fl = bpy.data.materials.new('flame'); n = Net(fl.node_tree); b = next(q for q in fl.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); _, _, v = n.split(n.pos('Generated')); n.put(n.ramp(v, (0, '#ffe9a8'), (.45, '#ffb040'), (1, '#ff5a10')), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 26; n.put('#000000', b.inputs['Base Color'])
    g = random.Random(int(x * 91 + y * 17)); layer.o.append(loft([(0, .03, .03), (.06, .075, .075), (.15, .085, .085, .01, 0), (.27, .055, .055, .035 * g.uniform(-1, 1.4), 0), (.40, .02, .02, .08 * g.uniform(-.5, 1.5), 0), (.50, .002, .002, .11 * g.uniform(-.5, 1.5), 0)], fl, None, (x, y, z), seg=10)); f = layer.o[-1]; f.scale = (size,) * 3; f.visible_shadow = False
    if light: l = bpy.data.lights.new('torch', 'POINT'); l.energy = power * size; l.color = lin('#ff9a48'); l.shadow_soft_size = .15 * size; o = bpy.data.objects.new('torch', l); bpy.context.scene.collection.objects.link(o); o.location = (x, y - .05, z + .3 * size)
    return f


def rain_card(layer, y, w, h, z, n=60., amount=.5, colour='#a8bcd8', seed=0., slant=.12):
    """A sheet of falling rain: thin slanting threads of noise."""
    m = bpy.data.materials.new('rain'); nt = m.node_tree; nt.nodes.clear(); N_ = Net(nt); u, _, v = N_.split(N_.pos('Generated')); q = N_.vec((u + v * slant * h / w) * n * w / h * 2.4 + seed, v * 7 + seed, seed); a = N_.noise(q, 1, 2, .5); gust = N_.noise(N_.vec(u * 3 + seed, v * 1.2, seed), 1, 3, .5)
    al = N_.step(a, .56, .74) * N_.step(gust, .30, .70, .25, 1) * amount; em = N_.node('Emission', Color=colour, Strength=.55); tr = N_.node('BsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); N_.put(al, mx.inputs[0]); nt.links.new(tr.o, mx.inputs[1]); nt.links.new(em.o, mx.inputs[2]); out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs[0])
    o = mesh([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, None, (0, y, z)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; layer.o.append(o)


def lightning(layer, a, b, seed=1, r=.35, power=60, colour='#d8e6ff'):
    """A forked bolt from a to b, far away."""
    g = random.Random(seed); m = bpy.data.materials.new('bolt'); e = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); e.inputs['Emission Color'].default_value = (*lin(colour), 1); e.inputs['Emission Strength'].default_value = power; e.inputs['Base Color'].default_value = (0, 0, 0, 1)
    def fork(a, b, r, deep):
        P = [Vector(a), Vector(b)]; amp = (P[1] - P[0]).length * .16
        for _ in range(5):
            Q = [P[0]]
            for p, q in zip(P, P[1:]): Q += [(p + q) / 2 + Vector((g.uniform(-1, 1), 0, g.uniform(-.5, .5))) * amp, q]
            P = Q; amp *= .52
        o = tube(P, [r * (1 - .7 * i / len(P)) for i in range(len(P))], m, None, 5); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; layer.o.append(o)
        if deep:
            for _ in range(3 if deep > 1 else 2): i = g.randrange(4, len(P) - 8); d = (P[-1] - P[0]) * g.uniform(.22, .45) * (1 - i / len(P) * .6); fork(P[i], P[i] + d + Vector((g.uniform(-1, 1) * d.length * .8, 0, 0)), r * .45, deep - 1)
    fork(a, b, r, 2)


def kila(pick):
    s = wide(W, H, SAMPLES); g = random.Random(9); key = Vector((-.62, .42, .58)).normalized()
    camera((0, 0, 2.6), (3.2, 40, 13.6), 27); sunlight(key, '#b4c6e4', 5.0, 5)
    cloud_sky((-.34, 1, .30), zenith='#2b3a54', middle='#42566e', low='#8399a8', glow='#d6e6f2', lit='#b4c8d8', dark='#141d2b', amount=1.0, scale=1.25, disc=0, disc_size=2, glow_pow=13, strength=.52, seed=5.2, stretch=(1, 1.7), haze_line=-.1)
    sky, bolt, hills, fort, mid, road, near = Layer('sky', 'sky'), Layer('bolt', haze=dict(most=0)), Layer('hills'), Layer('fort'), Layer('mid'), Layer('road'), Layer('near'); fog1, fog2, rain1, rain2 = Layer('fog1', 'dust'), Layer('fog2', 'dust'), Layer('rain1', 'dust'), Layer('rain2', 'dust')
    lightning(bolt, (-215, 620, 430), (-168, 640, 60), 7, .62, 34)
    PATH = [(-3.5, -4, .2), (-2.6, 5, .5), (-.4, 13, 1.3), (5.5, 21, 3.2), (13, 28, 6.0), (17, 35, 9.0), (13.5, 42, 12.5), (8.4, 47.5, 16.6), (7.2, 53, 19.4)]; q = spline(PATH, 6); PATH = [tuple(p) for p in q]
    cx, cy, top = 9.0, 68.0, 18.0
    def hgt(X, Y):
        X, Y = np.asarray(X, float), np.asarray(Y, float); r = np.hypot((X - cx) / 1.55, Y - cy) + 1.6 * fbm(X, Y, .10, 3, 8); t = np.clip((r - 13.5) / 26, 0, 1); Z = top * (1 - t) ** 1.55 * (1 + .10 * fbm(X, Y, .16, 3, 3)) ; cliff = 2.6 * np.clip((r - 13) / 3, 0, 1) * np.clip(1 - (r - 16) / 14, 0, 1) * (.5 + .5 * np.tanh(3 * fbm(X, Y, .30, 3, 14)))
        Z = Z - cliff + .35 * fbm(X, Y, .45, 4, 6) * np.clip(t * 3, 0, 1) + .10 * fbm(X, Y, 1.6, 3, 7); d, zp = to_path(X, Y, PATH); k = np.clip((d - 1.5) / 3.2, 0, 1); k = k * k * (3 - 2 * k); return Z * k + zp * (1 - k) - .10 * np.clip(1 - d / 1.5, 0, 1) + .03 * fbm(X, Y, 2.6, 2, 4) * (1 - k)
    def granite(n):
        p = n.world(); a = n.noise(p, .35, 8, .62); b = n.noise(p, 3.2, 8, .66); st = n.noise(n.v('MULTIPLY', p, (1.4, 1.4, .10)), 1.2, 5, .6); c = n.mix(n.step(a, .36, .64), '#2f2f2e', '#5f5a50'); c = n.mix(n.step(st, .50, .68) * .75, c, '#1c1e20'); nz = n.split(n.normal())[2]; moss = n.step(nz, .72, .93) * n.step(n.noise(p, .8, 6, .6), .42, .58); c = n.mix(moss * .9, c, '#2a3d14')
        return {'Base Color': c, 'Normal': n.bump(b * .7 + n.cells(p, 1.1, 'DISTANCE_TO_EDGE') ** .5 * .25, .22, 1.), 'Roughness': n.mix(n.step(b, .4, .6), (.28,) * 3, (.62,) * 3), 'Specular IOR Level': .55}
    def mud(n):
        p = n.world(); a = n.noise(p, .9, 7, .6); wet = n.step(a, .50, .60); return {'Base Color': n.mix(wet, '#4c3a28', '#1f1812'), 'Roughness': n.mix(wet, (.75,) * 3, (.06,) * 3), 'Normal': n.bump(n.noise(p, 5, 6, .6) * (1.05 - wet), .16, 1.), 'Specular IOR Level': .7}
    rockm = paint_of('granite', granite, .5); mudm = paint_of('mud', mud, .6); Z = lambda x, y: float(hgt(x, y))
    land(hills, -900, 900, 200, 1100, lambda x, y: -4 + np.clip((y - 260) / 300, 0, 1) * (24 + 40 * fbm(x, y, .006, 5, 31)) + np.clip((y - 700) / 300, 0, 1) * (50 + 60 * fbm(x, y, .004, 5, 17)), rockm, 220, 90)
    def ground(layer, x0, x1, y0, y1, nx, ny, near_=.6):
        o = land(layer, x0, x1, y0, y1, hgt, rockm, nx, ny, near_); o.data.materials.append(mudm); c = np.empty(len(o.data.polygons) * 3); o.data.polygons.foreach_get('center', c); c = c.reshape(-1, 3); d, _ = to_path(c[:, 0], c[:, 1], PATH); o.data.polygons.foreach_set('material_index', (d < 1.55 + .25 * np.sin(c[:, 1] * 2.1 + c[:, 0])).astype(np.int32)); return o
    ground(fort, -45, 75, 33, 100, 300, 240); ground(mid, -30, 45, 13, 38, 240, 160); ground(road, -16, 16, 4.5, 15, 200, 160); ground(near, -8, 8, .5, 6, 150, 120)
    B = boulders(rockm)
    def strew(layer, n, x0, x1, y0, y1, s0, s1, seed):
        r = random.Random(seed)
        for _ in range(n):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1); d = float(to_path(np.array(x), np.array(y), PATH)[0]); s = s0 + (s1 - s0) * r.random() ** 2.4; e = math.hypot((x - cx) / 1.55, y - cy)
            if d < 1.9 + s or e < 15 + s: continue
            o = r.choice(B).copy(); bpy.context.scene.collection.objects.link(o); o.location = (x, y, Z(x, y) + .12 * s); o.rotation_euler = (r.uniform(-.3, .3), r.uniform(-.3, .3), r.uniform(0, P2)); o.scale = (s, s, s * r.uniform(.8, 1.15)); layer.o.append(o)
    strew(fort, 170, -34, 62, 38, 62, .5, 3.0, 2); strew(mid, 110, -22, 34, 15, 37, .4, 2.2, 3); strew(road, 34, -9, 10, 6.5, 14, .2, 1.1, 4); strew(near, 14, -5, 5, 2.2, 5, .15, .55, 5)
    # the fort along the edge of the plateau, its gate where the road arrives
    N = 17; ring_ = []
    for k in range(N + 1):
        a = R(196 + 148 * k / N); x, y = cx + 14.6 * 1.55 * math.cos(a), cy + 14.6 * math.sin(a); ring_.append((x, y))
    gx, gy = 7.2, 55.2; gz = 19.4; put(fort, 'opening_places_fortgate', gx, gy, gz, 0, 1.0)
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(ring_, ring_[1:])):
        L = math.hypot(x1 - x0, y1 - y0); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        if abs(mx - gx) < 5.2: continue
        put(fort, 'opening_places_rampart', mx, my, 18.6 + .5 * math.sin(i * 1.7), math.degrees(math.atan2(y1 - y0, x1 - x0)), (L / 8 * 1.03, 1, 1.05))
    for i in range(0, N + 1, 3):
        if abs(ring_[i][0] - gx) > 6.5: put(fort, 'opening_places_bastion', *ring_[i], 18.8 + .4 * math.sin(i), 20 * i, 1.12); i in (0, 3, 9, 12, 15) and put(fort, 'opening_places_kiosk', *ring_[i], 23.5 + .4 * math.sin(i), 20 * i, 1.12)
    put(fort, 'opening_places_keep', 13.5, 72, 25.5, -8, 1.55)
    for n_, x, y, a, k in (('age3_house2', -2, 66, 8, 1.7), ('age3_house', 3.5, 68, -10, 1.7), ('age3_tower', 22.5, 67, 0, 1.8), ('age3_house', 25, 70, 5, 1.6), ('age3_house2', -7, 68, 0, 1.6)): put(fort, n_, x, y, 22.4, a, k * 1.25, '#a81c1a')
    pole(fort, 13.5, 72, 40.6, 5.4, 'chola', 2.8)      # one house holds this fort: the Cholas
    pole(fort, gx, gy + 2, gz + 8.2, 4.2, 'chola', 2.2); pole(fort, *ring_[3], 23, 4.2, 'chola', 2.0)
    for x, y, z in ((gx - 1.9, gy + .3, gz + 2.6), (gx + 1.9, gy + .3, gz + 2.6)): torch(fort, x, y - 1.6, z, 1.9, 1500)
    for i in (1, 4, 7, 12, 14, 16): torch(fort, ring_[i][0], ring_[i][1] - .4, 22.7, 1.5, 200)
    for x in (9.5, 13.5, 17.5): torch(fort, x, 65.4, 30.0, 1.5, 420)
    # horsemen climb to the gate with torches
    qp = np.array(PATH); seg_ = np.r_[0, np.cumsum(np.hypot(*np.diff(qp[:, :2], axis=0).T))]
    def on_path(d): return [float(np.interp(d, seg_, qp[:, i])) for i in range(3)]
    for i, (d, off, lay_) in enumerate(((13.2, .45, road), (15.4, -.55, road), (18.3, .35, mid), (21.5, -.4, mid), (24.5, .4, mid), (28, -.3, mid), (31.5, .3, mid), (36, -.3, mid), (41, .3, mid), (46, -.2, fort), (51, .3, fort), (57, 0, fort))):
        x, y, z = on_path(d); x2, y2, _ = on_path(d + .6); a = math.degrees(math.atan2(y2 - y, x2 - x)); nx, ny = -math.sin(R(a)), math.cos(R(a)); x += nx * off; y += ny * off; z = Z(x, y); put(lay_, ('rajput_walk_0', 'rajput_walk_2', 'horseman_walk_2', 'rajput_walk_6', 'rajput_walk_3', 'horseman_walk_5')[i % 6], x, y, z, a, 1.05, ('#8a1a16', '#1b3768', '#c8641a')[i % 3], (0, -math.degrees(math.atan2(on_path(d + 1)[2] - on_path(d)[2], 1)) * .8))
        if i % 2 == 0 or i > 7: h = 2.55; m = mat('#3a2414', .9); lay_.o.append(rod((x - nx * .45, y - ny * .45, z + 1.2), (x - nx * .6, y - ny * .6, z + h), .035, m, None, .05)); torch(lay_, x - nx * .6, y - ny * .6, z + h, .95, 95)
        elif i in (1, 5): pole(lay_, x, y, z + .8, 3.0, 'chola', 1.0)
    ks = [tuft(60, .5, .22, .8, q, colours=('#26331a', '#334022', '#1e2a16', '#4a4a28')) for q in range(4)]; far_ = lambda x, y: float(to_path(np.array(x), np.array(y), PATH)[0]) > 1.7
    def grass(x0, x1, y0, y1): return lambda r: (lambda p: p if far_(*p) else None)((r.uniform(x0, x1), r.uniform(y0, y1)))
    sow(near, ks, 260, grass(-4.5, 4.5, 1.6, 5.6), hgt, (.6, 1.3), 3); sow(road, ks, 330, grass(-9, 10, 5.5, 14), hgt, (.7, 1.5), 4); sow(mid, ks, 380, grass(-16, 26, 14, 34), hgt, (1., 2.2), 5)
    for x, y, k in ((-13, 27, 2.4), (-17, 31, 3.0), (24, 30, 2.6), (-9.5, 33, 2.2), (31, 36, 3.0)): put(mid, 'scenery_neem', x, y, Z(x, y) - .2, 40 * k, k, '#ffffff', (4, 9))
    A = lambda l, x, y, w, h, z, t, sd, sc=1., **k: dust_card(l, x, y, w, h, tuple(L3('#9db4c8', .42)), tuple(L3('#3a4a5c', .40)), t, sc, sd, z, sun_at=(.2, .8), **k)
    A(fog1, 6, 36, 90, 15, 3, .62, 2.2, 1.3, soft=.6); A(fog2, 0, 14.6, 34, 4.2, .6, .34, 6.4, 1.1, soft=.7); rain_card(rain1, 12.4, 26, 15, -1, 60, .30, seed=1.7); rain_card(rain2, 3.4, 8, 5, .2, 24, .24, seed=6.3)
    picture('kila', [sky, bolt, hills, fort, fog1, mid, fog2, rain1, road, near, rain2], (-.34, 1, .30), dict(near=L3('#a2bfd6', .75), away=L3('#4a6078', .50), thick=.0036, low=.0045, fall=9, glow=6, most=.95), dict(expose=1.45, bloom=.18, warm=0, vivid=1.12, edge=.35), pick)


# ------------------------------------------------------------------ b. Nagar: the city of timber and brick at noon
def nagar(pick):
    s = wide(W, H, SAMPLES); g = random.Random(21); sun = Vector((-.52, -.50, .78)).normalized(); camera((.6, -3.0, 4.6), (1.6, 40, 5.6), 29); sunlight(sun, '#fff4e2', 8.5, .6)
    cloud_sky(sun, zenith='#1a5fb4', middle='#4a93d6', low='#b4d8ec', glow='#fff2d8', lit='#ffffff', dark='#9fb4cc', amount=.78, scale=.80, disc=1, disc_size=2, glow_pow=20, strength=.95, seed=12.4, stretch=(1, 1.25))
    sky, hills, city, wallL, crowd, near, front = Layer('sky', 'sky'), Layer('hills'), Layer('city'), Layer('wall'), Layer('crowd'), Layer('near'), Layer('front'); smoke, dust = Layer('smoke', 'dust'), Layer('dust', 'dust')
    road = lambda x, y: np.exp(-((x - 3.4 - 3.0 * np.sin(np.clip((40 - y) / 40, 0, 1.2) * 1.5) * -1.0) / 3.4) ** 2)
    def soil(n): p = n.world(); a = n.noise(p, .22, 8, .62); b = n.noise(p, 2.2, 6, .6); return {'Base Color': n.mix(n.step(b, .45, .72) * .4, n.mix(n.step(a, .36, .62), '#b98d5a', '#8d7440'), '#6f6a34'), 'Normal': n.bump(b + n.noise(p, 9, 4, .6) * .3, .07, 1.)}
    earth = paint_of('street', soil, .95); hgt = lambda x, y: .05 * fbm(x, y, .5, 3, 2); up = lambda x, y: np.clip((y - 48) / 60, 0, 1) ** .8 * 17 + .3 * fbm(x, y, .1, 3, 6); Z = lambda x, y: float(hgt(np.array(float(x)), np.array(float(y))))
    land(hills, -900, 900, 240, 1100, lambda x, y: -2 + np.clip((y - 420) / 300, 0, 1) * (20 + 30 * fbm(x, y, .006, 5, 14)) + np.clip((y - 760) / 250, 0, 1) * (30 + 44 * fbm(x, y, .004, 5, 6)), earth, 220, 80)
    land(city, -160, 160, 46, 260, up, earth, 80, 60); land(wallL, -80, 80, 30, 48, hgt, earth, 60, 30); land(crowd, -50, 50, 9, 36, hgt, earth, 160, 100); land(near, -20, 20, 2, 14, hgt, earth, 120, 80)
    gx, gy = 4.2, 41; put(wallL, 'opening_places_citygate', gx, gy, 0, 0, 1.12, '#a81c1a')
    for e in (-1, 1):
        for k in range(8): put(wallL, 'opening_places_citywall', gx + e * (7.4 + 4 + 8 * k), gy + .4 + .02 * k * k, 0, e * .6 * k, 1.)
        for k in (1, 3): put(wallL, 'age2_tower', gx + e * (7.4 + 16 * k), gy + .6, 0, 0, 1.9, '#a81c1a')
    kinds = ['age2_house', 'age2_house2', 'age2_house3', 'age2_house', 'age2_house2']
    for r_ in range(12):
        y = 50 + r_ * 6.0
        for k in range(-13, 14): x = gx + k * 5.0 + g.uniform(-1.4, 1.4) + (3 if r_ % 2 else 0); abs(x) < .8 * y and put(city, g.choice(kinds) if g.random() < .74 else g.choice(('scenery_mango', 'scenery_neem', 'scenery_palmyra')), x, y + g.uniform(-1.5, 1.5), float(up(np.array(x), np.array(y))) - .1, g.choice((0, 0, 90, 180, 270)) + g.uniform(-6, 6), g.uniform(1.35, 1.75), g.choice([c for _, c in HOUSES]))
    put(city, 'age2_town', gx + 12, 78, 10.0, 8, 3.2, '#a81c1a'); put(city, 'age2_town', gx - 22, 92, 12.6, -10, 3.0, '#1b3768')
    put(crowd, 'opening_places_tall_pillar', -8.6, 23.5, 0, 24, .93)
    # the way to the gate: elephants in file, soldiers, townsfolk on both sides
    way = lambda t: (-1.6 + (gx + 1.6) * (3 * t * t - 2 * t ** 3) + 2.6 * math.sin(math.pi * t), 6 + (gy - 7) * t)
    def step_on(t): a, b = way(t), way(t + .01); return (*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    for i, (t, nme) in enumerate(((.17, 'warelephant_walk_2'), (.42, 'elephant_walk_6'), (.62, 'warelephant_walk_6'), (.80, 'elephant_walk_2'), (.965, 'warelephant_walk_2'))): x, y, a = step_on(t); l = near if y < 12.5 else crowd if y < 34 else wallL; put(l, nme, x, y, Z(x, y), a, 1.05, ('#a81c1a', '#d8641a', '#1b3768')[i % 3]); i in (0, 2, 4) and pole(l, x - .6 * math.cos(R(a)), y - .6 * math.sin(R(a)), 1.7, 2.6, ('maurya', 'magadha', 'kalinga')[i // 2], 1.1)
    for k in range(64):
        t = .12 + .86 * k / 64; x, y, a = step_on(t)
        for e in (-1, 1):
            if any(abs(t - q) < .035 for q in (.17, .42, .62, .80, .965)) and g.random() < .5: continue
            o = e * (1.5 + .1 * g.random()); X_, Y_ = x - math.sin(R(a)) * o, y + math.cos(R(a)) * o; put(near if Y_ < 12.5 else crowd if Y_ < 34 else wallL, g.choice(['spearman_walk_0', 'spearman_walk_2', 'spearman_walk_4', 'spearman_walk_6']), X_, Y_, Z(X_, Y_), a + g.uniform(-5, 5), 1., '#a81c1a')
    folk = ['villagerw_walk_2', 'villagerw_walk_6', 'villagerw_idle_0', 'villager_walk_1', 'villager_walk_5', 'villager_idle_0']
    for k in range(330):
        t = g.uniform(.05, .97); x, y, a = step_on(t); o = g.choice((-1, 1)) * (2.4 + abs(g.gauss(0, 2.6))); X_, Y_ = x + o, y + g.uniform(-1, 1)
        if math.hypot(X_ + 8.6, Y_ - 23.5) < 2.2 or (Y_ < 9 and abs(X_) < 1.2): continue
        put(near if Y_ < 12.5 else crowd if Y_ < 34 else wallL, g.choice(folk), X_, Y_, Z(X_, Y_), math.degrees(math.atan2(y - Y_, x - X_)) + g.uniform(-50, 50), g.uniform(.94, 1.04), g.choice([c for _, c in HOUSES]))
    # stalls and trees by the road
    for x, y, a, c in ((13.5, 24, -10, '#c8641a'), (16.5, 30, -6, '#177a74'), (12.2, 18, -16, '#a81c1a'), (-14.5, 28, 8, '#dca51c'), (-16.5, 33, 5, '#a81c1a')): stall(crowd, x, y, a, c, g)
    for n_, x, y, k in (('scenery_mango', -14.5, 22, 2.6), ('scenery_neem', 19.5, 27, 3.0), ('scenery_palmyra', -19, 30, 3.0), ('scenery_palmyra', 23, 33, 3.2), ('scenery_mango', 25, 22, 2.8), ('scenery_banyan', -23, 25, 3.0)): put(crowd, n_, x, y, 0, 60 * k, k)
    for x, y, n_, a in ((6.6, 8.4, 'villagerw_walk_2', 120), (7.5, 9.2, 'villager_idle_0', 170), (5.8, 7.0, 'villagerw_idle_0', 150), (-5.2, 8.2, 'villager_walk_1', 40), (-6.0, 9.6, 'villagerw_walk_6', 60)): put(near, n_, x, y, Z(x, y), a, 1.02, '#177a74')
    # a festoon of marigolds and mango leaves hung across the street before us
    for a, b, sag in (((-5.4, 3.0, 7.15), (-.6, 3.2, 7.2), .62), ((-.6, 3.2, 7.2), (5.6, 3.0, 7.05), .80)): garland(front, a, b, sag, g)
    dust_card(smoke, -14, 60, 26, 26, tuple(L3('#fff4e4', .8)), tuple(L3('#a8b4c4', .6)), .30, 1.6, 3.1, 7, sun_at=(.2, .9), soft=.7); dust_card(dust, 4, 35.5, 40, 4.5, tuple(L3('#ffe6c0', .95)), tuple(L3('#d8b890', .7)), .38, 1.2, 9.1, -.3, sun_at=(.3, .8), soft=.6)
    picture('nagar', [sky, hills, city, smoke, wallL, dust, crowd, near, front], sun, dict(near=L3('#fff0d8', .85), away=L3('#b4d2ea', .80), thick=.0020, low=.002, fall=9, glow=3, most=.9), dict(expose=1.05, bloom=.08, warm=.1, vivid=1.22, edge=.25), pick)


def garland(layer, a, b, sag, g):
    a, b = Vector(a), Vector(b); n = int((b - a).length / .062); L = [mat(c, .7, 0, .3, 40, .5) for c in ('#f0941a', '#e8b41e', '#d9601a')]; V, F, C = [], [], []; b4 = here()
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))); ball(.05 * g.uniform(.85, 1.15), L[i // 5 % 3], None, p + Vector((g.uniform(-.008, .008),) * 3), (1, 1, .82), seg=8)
        if i % 4 == 0:
            for q in (-1, 0, 1): d = Vector((q * .25 + g.uniform(-.1, .1), g.uniform(-.3, .3), -1)).normalized(); l = g.uniform(.24, .34); w = Vector((.038, 0, 0)); k = len(V); V += [p, p + d * l * .4 - w, p + d * l, p + d * l * .4 + w]; F.append((k, k + 1, k + 2, k + 3)); C += [[e * g.uniform(.7, 1.2) for e in lin('#3f6a22')]] * 4
        if i % 15 == 7:
            for q in range(1, 7): ball(.044, L[q // 2 % 3], None, p - Vector((0, 0, .075 * q)), (1, 1, .85), seg=8)
    mesh(V, F, mat('#ffffff', .6, vcol=True), cols=C); layer.grab(b4)


def stall(layer, x, y, turn, colour, g):
    """A market stall: four poles, a sagging awning, a table with heaps and pots."""
    b4 = here(); J = joint(None, (x, y, 0)); J.rotation_euler = (0, 0, R(turn)); w = mat('#6d4526', .9, 0, .4, 8)
    for a in (-1, 1):
        for b in (-1, 1): rod((a * 1.5, b * 1.0, 0), (a * 1.5, b * 1.0, 2.25 + .35 * (b > 0)), .05, w, J)
    n = 12; c0, c1 = lin(colour), lin('#efe0bc'); V = [(-1.75 + 3.5 * i / n, -1.35 + 2.6 * j / n, 2.2 + .42 * j / n - .22 * math.sin(math.pi * i / n) - .08 * math.sin(math.pi * j / n)) for i in range(n + 1) for j in range(n + 1)]
    for i in range(n): mesh([V[(i + d) * (n + 1) + j] for d in (0, 1) for j in range(n + 1)], [(j, j + 1, n + 2 + j, n + 1 + j) for j in range(n)], mat(colour if i % 2 else '#efe0bc', .85), J)
    box(2.8, 1.0, .10, (0, -.4, .80), w, J); box(2.7, .9, .72, (0, -.4, .40), mat('#7d5230', .9, 0, .4, 6), J)
    for k in range(7): ball(g.uniform(.13, .19), mat(g.choice(('#d9942a', '#b8371f', '#8aa03a', '#e2c04a', '#7a2f4a', '#d9c49a')), .8, 0, .3, 30, .6), J, (-1.2 + .4 * k, -.45 + g.uniform(-.1, .1), .88), (1, 1, .7), seg=14)
    for k in range(4): loft([(0, .10, .10), (.08, .20, .20), (.22, .24, .24), (.34, .13, .13), (.40, .16, .16)], mat('#a4532f', .8, 0, .2, 9), J, (-1.5 + .55 * k, -1.25 - .15 * (k % 2), 0), seg=16)
    bpy.context.view_layer.update(); layer.grab(b4)


# ------------------------------------------------------------------ a. Gram: dawn on the great river
def gram(pick):
    s = wide(W, H, SAMPLES); g = random.Random(31); sun = Vector((-.27, 1, .078)).normalized(); camera((-.6, -2.0, 2.9), (4.2, 40, 3.9), 29); sunlight(sun, '#ffbe84', 9, 1.0)
    cloud_sky(sun, zenith='#2f7090', middle='#86b8bc', low='#ffc4a0', glow='#ffdf9c', lit='#ffc8a8', dark='#7f94ae', amount=.62, scale=1.1, disc=22, disc_size=.9995, glow_pow=22, strength=1.0, seed=21.7)
    sky, hills, shore, village, ferry_, bank, near = Layer('sky', 'sky'), Layer('hills'), Layer('shore'), Layer('village'), Layer('ferry'), Layer('bank'), Layer('near'); m1, m2, smoke = Layer('mist1', 'dust'), Layer('mist2', 'dust'), Layer('smoke', 'dust'); riverL = Layer('river')
    def soil(n): p = n.world(); a = n.noise(p, .5, 8, .62); nz = n.split(p)[2]; b = n.noise(p, 4, 6, .6); return {'Base Color': n.mix(1 - n.step(nz, .0, .35), n.mix(n.step(a, .40, .60), '#7a6238', '#4f5a2a'), '#4a3a24'), 'Normal': n.bump(b, .08, 1.)}
    earth = paint_of('bankside', soil, .9); wat = water('ganga', deep='#123c40', shallow='#4c7f7c', ripple=.05, scale=1.5, rough=.05, stretch=(.6, 1.2, 1))
    edge_ = lambda y: 3.0 + .20 * y + 2.4 * np.sin(y * .10 + .6) - 26 * np.clip((y - 62) / 40, 0, 1) ** 2      # where the right bank begins; far away it bends across
    hgt = lambda x, y: np.clip((x - edge_(y)) * .34, -1.2, 1.5 + np.clip((x - edge_(y) - 6) * .06, 0, 2.0)) + .10 * fbm(x, y, .5, 4, 4) + .03 * fbm(x, y, 2., 2, 5); Z = lambda x, y: float(hgt(np.array(float(x)), np.array(float(y))))
    riverL.o.append(mesh([(-700, -3, 0), (700, -3, 0), (700, 460, 0), (-700, 460, 0)], [(0, 1, 2, 3)], wat))
    land(hills, -900, 900, 430, 1100, lambda x, y: -1 + np.clip((y - 520) / 300, 0, 1) * (16 + 26 * fbm(x, y, .006, 5, 19)) + np.clip((y - 800) / 250, 0, 1) * (22 + 40 * fbm(x, y, .004, 5, 3)), earth, 220, 80)
    land(shore, -500, 500, 210, 460, lambda x, y: np.clip((y - 222 - 10 * np.sin(x * .02)) * .06, -1, 2.2) + .3 * fbm(x, y, .08, 3, 2), earth, 100, 40)
    for k in range(210): y = g.uniform(236, 330); x = g.uniform(-.75, .75) * y; put(shore, g.choice(['scenery_neem', 'scenery_mango', 'scenery_palmyra', 'scenery_coconut', 'scenery_banyan']), x, y, 1.2, g.uniform(0, 360), g.uniform(3, 5.2))
    land(village, -30, 110, 15, 120, hgt, earth, 240, 170, dry=-.06); land(bank, -2, 30, 3.5, 17, hgt, earth, 180, 110, dry=-.06)
    homes = [('houses_house', 11.5, 21, -35, 1.75), ('houses_house2', 16.4, 25.5, -20, 1.8), ('houses_house3', 11.6, 28.5, -50, 1.7), ('houses_house', 11.2, 35.5, -40, 1.7), ('houses_house2', 12.8, 44, -40, 1.7), ('houses_house', 9.5, 52, -30, 1.7), ('houses_house', 20.5, 33, 10, 1.8), ('houses_house2', 16.6, 37.5, -30, 1.8), ('houses_house', 21, 43, -60, 1.8), ('houses_house3', 26.5, 39, 0, 1.8), ('houses_house', 18.6, 50, -20, 1.8), ('houses_house2', 25.5, 54, 0, 1.8), ('houses_house', 16.5, 60, 0, 1.8), ('houses_house3', 24, 66, 0, 1.8)]
    for n_, x, y, a, k in homes: put(village, n_, x, y, Z(x, y) - .08, a, k, '#c8641a')
    for n_, x, y, k in (('scenery_palmyra', 8.4, 40, 3.3), ('scenery_palmyra', 9.8, 41.5, 2.8), ('scenery_coconut', 14.2, 20.5, 2.8), ('scenery_mango', 20.5, 27.5, 3.2), ('scenery_banyan', 26, 32, 3.8), ('scenery_palmyra', 15.6, 42.5, 3.2), ('scenery_palmyra', 17.2, 45.5, 2.8), ('scenery_neem', 24, 48, 3.4), ('scenery_mango', 29, 45, 3.4), ('scenery_bamboo', 19, 21.5, 2.4), ('scenery_coconut', 14.4, 54, 3.2), ('scenery_mango', 22, 60, 3.6), ('scenery_neem', 13, 68, 3.4), ('scenery_palmyra', 8, 74, 3.2), ('scenery_mango', 2, 84, 3.8), ('scenery_neem', -6, 92, 3.8), ('scenery_palmyra', -1, 90, 3.2), ('landmarks_banana', 13.2, 24.2, 2.0), ('landmarks_banana', 17.5, 30.2, 2.0), ('landmarks_haystack', 18.8, 23.5, 1.8)): put(village, n_, x, y, Z(x, y) - .05, 70 * k, k)
    put(village, 'opening_places_jetty', float(edge_(np.array(19.))) + 1.0, 19.0, .15, 184, 1.35)
    for n_, x, y, a in (('villagerw_walk_2', 8.9, 19.6, 200), ('villagerw_idle_0', 9.8, 21.2, 170), ('villager_idle_0', 6.6, 19.2, 180), ('villagerw_walk_6', 11.8, 24.3, 210), ('villager_walk_1', 13.4, 26.8, 180), ('villager_walk_5', 10.7, 29.5, 160), ('villagerw_walk_2', 12.2, 33.5, 190)): put(village, n_, x, y, max(.72 if x < 7.5 else 0, Z(x, y)), a, 1.05, '#a81c1a')
    put(ferry_, 'opening_places_ferry', -3.9, 14.2, .02, 14, 1.12)
    for n_, x, y, a in (('villager_idle_0', -6.4, 13.6, 14), ('villagerw_idle_0', -2.6, 14.55, 20), ('villager_idle_0', -1.9, 14.7, 30), ('villagerw_idle_0', -1.3, 14.9, 200)): put(ferry_, n_, x, y, .36, a, 1.02, '#a81c1a')
    for x, y, a, k in ((-13, 38, 20, 1.2), (-4, 60, 170, 1.25), (6.6, 27.5, 75, 1.0), (-26, 74, 10, 1.3)): put(village, 'opening_places_ferry', x, y, .02, a, k); y > 30 and put(village, 'villager_idle_0', x + .4, y, .36, a, 1.05)
    for x, y in ((9.2, 24.6), (10.3, 32.2)): torch(village, x, y, Z(x, y) + .02, 1.5, 60)
    ks = [tuft(70, 1.25, .30, .45, q, colours=('#3f4d22', '#566028', '#2f3c1a', '#7a7038'), heads=True) for q in range(4)]; short = [tuft(60, .4, .22, .6, 10 + q, colours=('#4a5a26', '#5f6a2c', '#38481e')) for q in range(3)]
    sow(bank, short, 420, lambda r: (lambda y: (float(edge_(np.array(y))) + r.uniform(.8, 9), y))(r.uniform(5, 16)), hgt, (.7, 1.5), 3); sow(bank, ks, 80, lambda r: (lambda y: (float(edge_(np.array(y))) + r.uniform(-.2, .7), y))(r.uniform(6, 16)), hgt, (.6, 1.1), 4); sow(village, short, 420, lambda r: (lambda y: (float(edge_(np.array(y))) + r.uniform(.8, 16), y))(r.uniform(17, 48)), hgt, (1, 2.2), 6)
    sow(near, ks, 46, lambda r: (r.choice((r.uniform(-4.6, -2.6), r.uniform(2.6, 5.0), r.uniform(-4.4, -3.0))), r.uniform(1.6, 3.8)), lambda x, y: -.25 + 0 * x, (.9, 1.45), 8)
    put(bank, 'landmarks_banana', 10.4, 13.2, Z(10.4, 13.2), 30, 2.1); put(bank, 'scenery_mango', 13.6, 12.6, Z(13.6, 12.6), 200, 3.1)
    birds(shore, (-26, 210, 44), (17, 10, 6), 11, 1.9, 5, '#3a3a40'); birds(village, (-1.5, 55, 11.5), (3.4, 4, .9), 6, .55, 8, '#e8e2d4')
    white, blue = tuple(L3('#ffe6c4', 1.05)), tuple(L3('#a4bcbc', .62)); D = lambda l, x, y, w, h, z, t, sd, sc, **k: dust_card(l, x, y, w, h, white, blue, t, sc, sd, z, sun_at=(.3, .7), **k)
    D(m1, 0, 100, 260, 13, -.6, .78, 1.3, .9, soft=.7, ragged=.3); D(m2, -8, 24, 60, 2.0, -.1, .34, 5.5, .6, soft=.9, ragged=.2)
    for x, y, h, sd in ((13.2, 28, 11, 2.2), (18.6, 41, 13, 7.4), (18, 57, 14, 4.8)): plume(smoke, x, y, 4.0, h, tuple(L3('#ffe9d0', .95)), tuple(L3('#8fa4ae', .6)), sd)
    picture('gram', [sky, hills, shore, m1, riverL, village, smoke, m2, ferry_, bank, near], sun, dict(near=L3('#ffe3b4', 1.25), away=L3('#9fc4c8', .60), thick=.0036, low=.0060, fall=4, glow=6, most=.95), dict(expose=1.0, bloom=.14, warm=.1, vivid=1.28), pick)


def plume(layer, x, y, w, h, colour, shade_, seed):
    """Smoke that rises thin, drifts to the right and spreads."""
    m = bpy.data.materials.new('plume'); nt = m.node_tree; nt.nodes.clear(); n = Net(nt); u, _, v = n.split(n.pos('Generated')); mid = n.noise(n.vec(seed, v * 2.2, 0.), 1, 2, .5) * .5 - .12 + v * .34 + .06; wd = v * .17 + .035; a = n.noise(n.vec(u * 3 + seed, v * 5 - seed, seed), 1.4, 7, .6, .6); d = n.m('ABSOLUTE', u - mid + (a - .5) * .22 * v) / wd
    al = (1 - n.step(d, .1, 1.)) * n.step(a, .22, .60) * (1 - n.step(v, .55, 1.)) * n.step(v, 0, .03) * .62; c = n.mix(n.step(a, .4, .65), shade_, colour); em = n.node('Emission', Color=c, Strength=.9); tr = n.node('BsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); n.put(al, mx.inputs[0]); nt.links.new(tr.o, mx.inputs[1]); nt.links.new(em.o, mx.inputs[2]); out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs[0])
    o = mesh([(-w / 2, 0, 0), (w, 0, 0), (w, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, None, (x, y, 2.6)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; layer.o.append(o)


# ------------------------------------------------------------------ the name in stone
def relief_mesh(Z, C, size, m, extra=None):
    """A field of heights (rows from the top) as an upright wall facing -Y, `size` wide; heights are in cells of the field."""
    h, w = Z.shape; u = size / w; x = (np.arange(w) - w / 2) * u; z = (h / 2 - np.arange(h)) * u; X, Zz = np.meshgrid(x, z); v = np.stack([X, -Z * u, Zz], -1).reshape(-1, 3).astype(np.float32); i = np.arange(w * h, dtype=np.int32).reshape(h, w)
    F = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('wall'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([C, (np.ones(C.shape[:2]) if extra is None else extra)[..., None]], -1).astype(np.float32).ravel()); me.materials.append(m); o = bpy.data.objects.new('wall', me); bpy.context.scene.collection.objects.link(o); return o


def title(pick):
    """Two pictures of the same wall: 'dim', before the light comes, and 'lit'. The game lets a slanting band of `lit` run over `dim`, then lets all of it shine."""
    import opening_title as OT
    f = os.path.join(CAST, 'wall%d.npz' % W)
    if not os.path.exists(f) or os.environ.get('CUT'): Z_, C_, G_, _ = OT.wall(CAST, k=min(2., W / 1100)); np.savez(f, Z=Z_.astype(np.float32), C=C_.astype(np.float32), G=G_.astype(np.float32))
    q = np.load(f); s = wide(W, H, SAMPLES); k = q['Z'].shape[1] / 2200
    def stone_(n):
        at = n.N.new('ShaderNodeAttribute'); at.attribute_name = 'col'; c, a = Sk(n, at.outputs['Color']), Sk(n, at.outputs['Alpha']); p = n.pos(); b = n.noise(p, 60, 6, .7); return {'Base Color': n.mix(n.step(n.noise(p, 24, 6, .65), .3, .7) * .3, c, n.mix(.5, c, '#3a2416')), 'Metallic': a * .35, 'Roughness': n.mix(a, (.86,) * 3, (.38,) * 3), 'Normal': n.bump(b, .006, .7)}
    o = relief_mesh(q['Z'], q['C'], 22., paint_of('stone', stone_), q['G']); camera((0, -30, 0), (0, 0, 0), 36 * 30 / 21.4)
    bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (*lin('#6d6f9a'), 1); bg.inputs[1].default_value = .30
    warm = sunlight((-1.0, -.62, .66), '#ffe2ba', 9.0, 1.2); low = sunlight((.8, -.8, .2), '#8f8ac8', .25, 20); lamp_ = bpy.data.lights.new('sky', 'AREA'); lamp_.energy = 240; lamp_.size = 10; lamp_.color = lin('#ffe8cc'); l = bpy.data.objects.new('sky', lamp_); s.collection.objects.link(l); l.location = (-9, -5, 9); l.rotation_euler = Vector((-9, -5, 7)).to_track_quat('Z', 'Y').to_euler()
    for name, e1, e2, wd in (('dim', .9, 70, .75), ('lit', 15.0, 420, .75)):
        if pick and name not in pick: continue
        warm.data.energy, lamp_.energy, bg.inputs[1].default_value = e1, e2, wd; a, d = shoot(os.path.join(OUT, 'title_%s.exr' % name), [o]); np.save(os.path.join(OUT, 'title_%s.npy' % name), a.astype(np.float16)); im = finish(a, expose=1.0, bloom=.10, warm=.2, vivid=1.0, edge=.45); Image.fromarray(im.astype(np.uint8)).save(os.path.join(OUT, 'title_%s.png' % name)); print('picture title', name, flush=True)


SCENES = {k: v for k, v in globals().items() if k in ('gram', 'nagar', 'kila', 'shahi', 'war', 'title')}
if __name__ == '__main__':
    n, _, l = WHAT.partition(':'); SCENES[n](l.split(',') if l else None)
