"""Tall grass that people and horses walk through (js/tallgrass.js): clumps of kans, green meadow grass and dry straw grass.
Every clump is modelled blade by blade and rendered in all its states, so that nothing of it is drawn by code:
  8 pictures of swaying in a light wind, 3 bent away to the left and 3 to the right (a body passes), half down to the left and to the right,
  trodden flat four times (lying the way the feet went: to the right, to the left, away, towards us) with some stalks still up,
  the near half of every standing picture once more on its own (drawn over the legs of whoever wades through the clump),
  and the shadows of the standing, the half fallen and the flat clump.

    python3 tools/blender/tallgrass.py <workdir> <kind> [variant]     kans | meadow | straw; all variants or one (0..4): writes <workdir>/<kind>_<variant>.npz
    python3 tools/blender/tallgrass.py <workdir> pack                 joins what is there into <workdir>/grassland_<kind>.png and grassland.json (the name tallgrass_1.png and so on belongs to the small undergrowth of palms.py)
    TO=assets/sprites python3 tools/blender/tallgrass.py <workdir> pack     the same, into the game

SAMPLES (default 24) and DENS (default 2) as everywhere. The camera, the light and the step to sprite pixels are those of core.py.
Sources for the plants: Saccharum spontaneum (kans, kash), the silver-plumed grass of Indian river banks and sandbanks, and the tall
grasslands of the Terai (https://en.wikipedia.org/wiki/Saccharum_spontaneum, https://en.wikipedia.org/wiki/Terai-Duar_savanna_and_grasslands).
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
from core import *
from core import OUT, WHAT, TMP
import core as pa

pa.INK = .22                                   # thin blades: a strong line would turn the clump into a dark lump
KINDS = 'kans meadow straw'.split(); VARIANTS = int(os.environ.get('VARIANTS', 5))
SWAY, PART, HALF, DOWN = 8, 3, 2, 4
FULL = SWAY + 2 * PART + HALF + DOWN           # sway, left, right, half (left, right), down (right, left, away, near)
NEAR = SWAY + 2 * PART + HALF                  # then the near halves of all that stands
CELLS = FULL + NEAR + 3                        # then the three shadows
LIFT = 3                                       # the near half is drawn as if it stood so many map pixels nearer
CW, CH, AX, AY = 168, 114, 84, 86              # one cell in map pixels, and where the foot of the clump lies in it
RIGHT, BACK, UP, VIEW = Vector((.7071, .7071, 0)), Vector((-.7071, .7071, 0)), Vector((0, 0, 1)), Vector((-.61237, .61237, -.5))


def scale_(cols, k): return [[x * k for x in lin(c)] for c in cols]
LOOKS = dict(   # blades, height, half width, droop, colours, share of dry blades, plumes (colours, share, length)
    kans=dict(n=125, tall=1.18, wide=.0115, droop=.62, cols=scale_(['#586e30', '#6c7f3a', '#7f8c44', '#93904c'], 1.22), dry=.12, heads=(scale_(['#d9cfb2', '#efe6cf', '#fbf5e6'], 1.), .16, .30), rad=(.34, .27)),
    meadow=dict(n=160, tall=.86, wide=.0120, droop=.72, cols=scale_(['#5d7230', '#70853a', '#839647', '#9aa658'], 1.18), dry=.06, heads=(scale_(['#8c8a4c', '#a39a58'], 1.), .05, .09), rad=(.35, .28)),
    straw=dict(n=140, tall=.86, wide=.0108, droop=.74, cols=scale_(['#857e52', '#9c9666', '#b2aa7c', '#868a58'], 1.16), dry=.30, heads=(scale_(['#b9ab78', '#cdbf8c'], 1.), .07, .11), rad=(.34, .27)),
)
STRAW = scale_(['#a89c62', '#b8aa70', '#978c58'], 1.12)


def clump(kind, variant):
    """The blades of one clump, always the same for the same kind and variant: where each stands, how long it is, which way it hangs."""
    L = LOOKS[kind]; r = np.random.default_rng(7000 + KINDS.index(kind) * 100 + variant); n = L['n'] + 9 * variant
    a = r.uniform(0, 2 * math.pi, n); q = np.sqrt(r.random(n)) * (1 + .18 * np.sin(a * 3 + variant * 2.1))          # not a clean oval
    root = np.stack([np.cos(a) * q * L['rad'][0], np.sin(a) * q * L['rad'][1], np.zeros(n)], 1); root = root[:, :1] * RIGHT + root[:, 1:2] * BACK
    plume = r.random(n) < L['heads'][1]; tall = L['tall'] * (.88 + .06 * variant) * (r.uniform(.50, 1.08, n) * (1.10 - .38 * q)); tall = np.where(plume, L['tall'] * r.uniform(1.00, 1.24, n), tall)
    short = r.random(n) < .22; tall = np.where(short & ~plume, tall * .42, tall)                                       # young blades at the foot
    az = a + r.normal(0, .9, n); hang = L['droop'] * r.uniform(.45, 1.4, n) * (.5 + .8 * q) * np.where(r.random(n) < .25, 1.6, 1.); hang = np.where(plume, hang * .30, hang)      # some blades arch right over; the stalks that carry a plume stand straight
    col = np.array(L['cols'])[r.integers(0, len(L['cols']), n)] * r.uniform(.80, 1.15, (n, 1)); dry = r.random(n) < L['dry']; col[dry] = (np.array(STRAW)[r.integers(0, 3, n)] * r.uniform(.85, 1.1, (n, 1)))[dry]
    return dict(n=n, root=root, tall=tall, az=az, hang=hang, col=col, plume=plume, wide=L['wide'] * r.uniform(.7, 1.3, n), ph=r.uniform(0, 6.283, n), soft=r.uniform(.6, 1.25, n), lay=r.normal(0, 1, n), up=r.random(n), heads=L['heads'], seed=int(r.integers(1 << 30)))


def build(c, pose, amount=0., only=None):
    """The clump as a mesh in one pose: 'sway' (amount: the phase, 0..1), 'left' and 'right' (how far, 0..1), 'half' (-1 to the left, 1 to the right),
    'down' (0 lying to the right, 1 to the left, 2 away, 3 towards us). only: the blades to make, for the near half alone."""
    for o in [o for o in bpy.data.objects if o.name.startswith('blade')]: bpy.data.meshes.remove(o.data)
    n, S = c['n'], 7; r = np.random.default_rng(c['seed']); t = (np.arange(S) + .5) / S
    out = np.stack([np.cos(c['az']), np.sin(c['az']), np.zeros(n)], 1)
    ang = c['hang'][:, None] * t[None] ** 1.6; d = np.cos(ang)[..., None] * np.array(UP)[None, None] + np.sin(ang)[..., None] * out[:, None]        # how each piece of each blade points, standing in still air
    th = (0 if amount > 0 else math.pi) if pose == 'half' else (0, math.pi, math.pi / 2, -math.pi / 2)[int(amount)] if pose == 'down' else .5
    flat = (math.cos(th), math.sin(th)); lie = c['lay'] * .38;      # the way the feet went, and each blade a little off it
    fall = np.stack([np.cos(lie) * flat[0] - np.sin(lie) * flat[1], np.cos(lie) * flat[1] + np.sin(lie) * flat[0], np.zeros(n)], 1)
    fall = fall[:, :1] * np.array(RIGHT)[None] + fall[:, 1:2] * np.array(BACK)[None]
    tall, col = c['tall'].copy(), c['col'].copy()
    if pose == 'sway':
        w = np.sin(amount * 2 * math.pi + c['ph'] * .35 + (c['root'] @ np.array(RIGHT)) * 5.)[:, None]; v = np.cos(amount * 2 * math.pi + c['ph'])[:, None]
        d = d + (np.array(RIGHT)[None, None] * (w * .17 + .05)[..., None] + np.array(BACK)[None, None] * (v * .035)[..., None]) * (c['soft'][:, None] * t[None] ** 1.3)[..., None]
    elif pose in ('left', 'right'):
        s = -1 if pose == 'left' else 1; g = np.minimum(1, t * 2.6) ** .8; k = (amount * (1.35 + .35 * c['lay']) * c['soft'])[:, None] * g[None]
        d = d + (np.array(RIGHT) * s + np.array(BACK) * .18)[None, None] * k[..., None] - np.array(UP)[None, None] * (k * .22 * t[None])[..., None]
    elif pose in ('half', 'down'):
        stand = c['up'] < (.22 if pose == 'half' else .10); low = np.where(stand, .95, (.24 + .22 * c['up']) if pose == 'half' else (.03 + .13 * c['up'])); g = np.minimum(1, t * (4 if pose == 'half' else 9)) ** .7
        turn = (lie[:, None] + c['lay'][::-1][:, None] * (.55 if pose == 'down' else .35) * t[None]); fx, fy = np.cos(turn) * flat[0] - np.sin(turn) * flat[1], np.cos(turn) * flat[1] + np.sin(turn) * flat[0]
        bent = fx[..., None] * np.array(RIGHT)[None, None] + fy[..., None] * np.array(BACK)[None, None] + np.array(UP)[None, None] * low[:, None, None]; bent = np.where(stand[:, None, None], fall[:, None] * .45 + out[:, None] * .25 + np.array(UP)[None, None] * .95, bent)
        d = d * (1 - g)[None, :, None] + bent * g[None, :, None]
        if pose == 'half': col = col * 1.08
        if pose == 'down': col = col * 1.22 + np.array(STRAW[1])[None] * .10; tall = np.where(c['plume'] | stand, tall * .7, tall * .66)      # bruised, a little paler than what stands, never a mat of straw; crushed stalks buckle and lie shorter
    d = d / np.linalg.norm(d, axis=-1, keepdims=True)
    P = np.concatenate([c['root'][:, None], c['root'][:, None] + np.cumsum(d * (tall / S)[:, None, None], 1)], 1)          # n blades, S + 1 points each
    if pose in ('half', 'down'): P[..., 2] = np.maximum(P[..., 2], .006 + .03 * c['up'][:, None] * (pose == 'down')) * 1.; P[:, 0, 2] = 0
    T = np.concatenate([d[:, :1], d], 1); side = np.cross(T, np.array(VIEW)[None, None]); side /= np.maximum(np.linalg.norm(side, axis=-1, keepdims=True), 1e-6)
    tt = np.linspace(0, 1, S + 1); wd = c['wide'][:, None] * (1 - tt[None] ** 2 * .86) * np.where(c['plume'], .8, 1.)[:, None]
    V = np.stack([P - side * wd[..., None], P + side * wd[..., None]], 2).reshape(-1, 3); shade_ = (.40 + .82 * tt)[None, :, None] * col[:, None]
    keep = np.ones(n, bool) if only is None else only
    C = np.repeat(shade_, 2, 1).reshape(-1, 3); o = (np.where(keep)[0] * (S + 1) * 2)[:, None, None] + (np.arange(S) * 2)[None, :, None]
    F = (o + np.array([0, 1, 3, 2])[None, None]).reshape(-1, 4)
    mesh(V, [tuple(f) for f in F], mat('#ffffff', .85, vcol=True), cols=C, smooth=False).name = 'blade'
    k = np.where(c['plume'])[0]
    if len(k):                                   # the silky plumes: short hairs round the end of the stalk, hanging with it
        m = 24; u = r.random((len(k), m)); Lh = c['heads'][2]; tip = P[k, -1][:, None]; dd = T[k, -1][:, None]
        cen = tip + dd * (u[..., None] - .3) * Lh; e = r.normal(0, 1, (len(k), m, 3)) * (.034 * np.sin(np.clip(u + .1, 0, 1) * math.pi) + .006)[..., None] + dd * .035
        if pose in ('half', 'down'): cen[..., 2] = np.maximum(cen[..., 2], .012); e[..., 2] = np.abs(e[..., 2]) * (.3 if pose == 'down' else .7)
        cen, e = cen.reshape(-1, 3), e.reshape(-1, 3); s = r.normal(0, .0075, cen.shape); Q = np.stack([cen - s, cen + s, cen + e], 1).reshape(-1, 3)
        hc = np.array(c['heads'][0])[r.integers(0, len(c['heads'][0]), len(cen))] * (.90 if pose == 'down' else 1.); kk = np.repeat(keep[k], m); Q = Q.reshape(-1, 3, 3)[kk].reshape(-1, 3); hc = hc[kk]
        if len(Q): mesh(Q, [tuple(f) for f in np.arange(len(Q)).reshape(-1, 3)], mat('#ffffff', .9, vcol=True), cols=np.repeat(hc, 3, 0), smooth=False).name = 'blade_plume'


def layers(ground, w, h):
    """The clump alone, and its whole shadow alone (also where the clump stands before it), both reduced to sprite pixels."""
    grass = [o for o in bpy.data.objects if o.name.startswith('blade')]
    ground.hide_render = True; a = deepen(shot(w, h), w, h); red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3)); solid = a[..., 3:] / 255; cov = red(solid); rgb = red(a[..., :3] * solid) / np.maximum(cov, 1e-4)
    ground.hide_render = False; rim = bpy.data.objects['rim']; rim.hide_render = True
    for o in grass: o.visible_camera = False
    c = bpy.context.scene.cycles; n = c.samples; c.samples = 4; r_ = bpy.context.scene.render; r_.resolution_percentage = 50
    b = shot(w, h); c.samples = n; r_.resolution_percentage = 100; rim.hide_render = False
    return rgb, cov[..., 0], red((b[..., 3:] / 255).repeat(2, 0).repeat(2, 1))[..., 0]


def near(ground, w, h):
    """Where the blades that are in the scene now cover the picture: quick, only their outline is wanted."""
    ground.hide_render = True; c = bpy.context.scene.cycles; n = c.samples; c.samples = 1; b = shot(w, h); c.samples = n; ground.hide_render = False
    return (b[..., 3:] / 255).reshape(h, SS, w, SS, -1).mean((1, 3))[..., 0]


def render(kind, variant):
    W, H, ax, ay = fit(CW, CH, AX, AY); g = scene(W, H, ax, ay); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 1))
    c = clump(kind, variant); poses = [('sway', k / SWAY) for k in range(SWAY)] + [('left', (k + 1) / PART) for k in range(PART)] + [('right', (k + 1) / PART) for k in range(PART)] + [('half', -1), ('half', 1)] + [('down', k) for k in range(DOWN)]
    front = (c['root'] @ np.array(BACK)) < 0; rgb, cov, nr, sh = [], [], [], {}
    for pose, amount in poses:
        build(c, pose, amount); a, b, d = layers(g, W, H); rgb.append(a); cov.append(b)
        if (pose, amount) in (('sway', 0), ('half', 1), ('down', 0)): sh[pose] = d
        if pose != 'down': build(c, pose, amount, front); nr.append(near(g, W, H))
        print(kind, variant, pose, round(amount, 2), flush=True)
    np.savez_compressed(os.path.join(OUT, '%s_%d.npz' % (kind, variant)), rgb=np.array(rgb, np.float32), cov=np.array(cov, np.float32), near=np.array(nr, np.float32), sh=np.array([sh['sway'], sh['half'], sh['down']], np.float32))
    if os.path.exists(TMP): os.remove(TMP)
    for e in ('exr',):
        if os.path.exists(TMP[:-3] + e): os.remove(TMP[:-3] + e)


def pack():
    """One sheet for each kind, every picture cut to its filled part and set close to the others. All pictures of a kind share their colours, so that nothing
    flickers when a clump moves. grassland.json: for each kind `cells`, six numbers for every picture (x, y, w, h in the sheet, then how far its upper left
    corner lies left of and above the foot of the clump), variant after variant, each in the order sway, left, right, half, down, near halves, three shadows."""
    to = os.environ.get('TO') or OUT; to = to if os.path.isabs(to) else os.path.join(ROOT, to); W, H, ax, ay = fit(CW, CH, AX, AY); info = {}; WIDE = 2040
    for kind in KINDS:
        got = [np.load(os.path.join(OUT, '%s_%d.npz' % (kind, v))) for v in range(VARIANTS) if os.path.exists(os.path.join(OUT, '%s_%d.npz' % (kind, v)))]
        if not got: continue
        cells = [[crisp(rgb, cov) for rgb, cov in zip(g['rgb'], g['cov'])] for g in got]; pal = palette_of([c for row in cells for c in row], 56); ims = []
        for row, g in zip(cells, got):
            for rgb, s in row: ims.append(sprite(rgb, s, np.zeros(s.shape), pal))
            for (rgb, s), f in zip(row, g['near']): ims.append(sprite(rgb, s & (f > .3), np.zeros(s.shape), pal))      # the same picture, only where its near blades are
            for d in g['sh']:
                o = np.zeros((H, W, 4), np.uint8); d = sum(np.roll(d, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)) / 9; o[d > .05] = (12, 16, 10, 50); o[d > .16] = (12, 16, 10, 96); o[:3] = o[-3:] = 0; o[:, :3] = o[:, -3:] = 0; ims.append(Image.fromarray(o))      # a stray speck at the rim is no shadow
        box = [im.getchannel('A').getbbox() or (0, 0, 1, 1) for im in ims]
        for n, b in enumerate(box):
            if b[0] == 0 or b[1] == 0 or b[2] == W or b[3] == H: print('CLIPPED at the edge of its cell:', kind, 'variant', n // CELLS, 'picture', n % CELLS, b)
        x = y = tall = 0; pos = [None] * len(ims)
        for n in sorted(range(len(ims)), key=lambda n: -(box[n][3] - box[n][1])):      # the tallest first, row after row
            w, h = box[n][2] - box[n][0], box[n][3] - box[n][1]
            if x + w > WIDE: x, y, tall = 0, y + tall + 1, 0
            pos[n] = (x, y); x += w + 1; tall = max(tall, h)
        sheet = Image.new('RGBA', (WIDE, y + tall)); flat = []
        for n, (im, b, q) in enumerate(zip(ims, box, pos)): sheet.paste(im.crop(b), q); flat += [q[0], q[1], b[2] - b[0], b[3] - b[1], ax - b[0], ay - b[1]]
        save_png(sheet, os.path.join(to, 'grassland_%s.png' % kind)); info[kind] = {'file': 'grassland_%s.png' % kind, 'variants': len(got), 'cells': flat}
        show = [0, 4, 10, 13, 14, 15, 16, 17, 18, 19, FULL, FULL + 13, CELLS - 3, CELLS - 1]; v = Image.new('RGBA', (W * len(show), H * len(got)), (98, 128, 58, 255))      # to look at: some of each clump
        for r_ in range(len(got)):
            for k, n in enumerate(show): v.alpha_composite(ims[r_ * CELLS + n], (k * W, r_ * H))
        v.convert('RGB').save(os.path.join(OUT, 'grassland_%s_view.png' % kind)); print('packed', kind, sheet.size, len(got), 'variants')
    json.dump({'pixel': DENS, 'sway': SWAY, 'part': PART, 'half': HALF, 'down': DOWN, 'near': FULL, 'shade': CELLS - 3, 'lift': LIFT, 'each': CELLS, 'reach': [ax, ay, W - ax, H - ay], 'kinds': info}, open(os.path.join(to, 'grassland.json'), 'w'))


if __name__ == '__main__':
    if WHAT == 'pack': pack()
    elif WHAT in KINDS:
        for v in ([int(sys.argv[3])] if len(sys.argv) > 3 else range(VARIANTS)): render(WHAT, v)
    else: sys.exit('unknown: %s (have %s, pack)' % (WHAT, ', '.join(KINDS)))
