"""Icons of the interface, modelled and lit like the soldiers and buildings, and the drawing board that ui_kit.py carves on.

    python3 tools/blender/panel.py assets/ui all          every icon
    python3 tools/blender/panel.py <outdir> food          one of them (see ICONS at the end)

Everything is drawn at 2 picture pixels per screen pixel.
"""
from core import *
from core import OUT, WHAT, TMP
import core as pa

PP = 90.                         # picture pixels per model unit on the carved boards
FACE = (60, 0, 45)               # turned to the camera
pa.INK = .5
V = Vector

TEAK, TEAK_D, TEAK_L = '#6e4022', '#4c2a15', '#94602f'
BRONZE, BRONZE_L, BRONZE_D = '#93632a', '#c08a3a', '#4a3014'
IVORY, LAC, JADE = '#d8c594', '#7c1e14', '#2f5c4a'
# On the boards one unit is one pixel, on the icons it is the size of the thing itself, so the grain differs.
wood = lambda c=TEAK: mat(c, .65, 0, .5, .12, 0, (.25, 2.2, 1))
bronze = lambda c=BRONZE: mat(c, .36, .4, .22, .16)
lac = lambda c=LAC: mat(c, .3, 0, .15, .1)
plain = lambda c, r=.7: mat(c, r, 0, .2, 12, .2)


def stage(w, h, ppu=PP, ay=None):
    g = scene(w, h, w / 2, h / 2 if ay is None else ay, ppu); g.hide_render = True; bpy.data.objects.remove(g)
    s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1


def board(w=0, h=0, rot=(0, 0, 0)):
    """A drawing board facing the camera. Children use picture pixels: x right, y up, z towards the viewer, from the lower left corner."""
    a = joint(); a.rotation_euler = [R(x) for x in FACE]
    b = link(bpy.data.objects.new('b', None), a, (-w / 2 / PP, -h / 2 / PP, 0), rot); b.scale = (1 / PP,) * 3
    return b


def picture(name, w, h, colours=72, crop=None, shadow=False, solid=False):
    a = deepen(shot(w, h), w, h); c = a[..., 3:] / 255
    red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3)); cov = red(c); rgb = red(a[..., :3] * c) / np.maximum(cov, 1e-4); cov = cov[..., 0]
    if solid: s = np.ones(cov.shape, bool); f = rgb; b = sum(np.roll(rgb, d, (0, 1)) for d in ((0, 1), (1, 0), (0, -1), (-1, 0))) / 4; rgb = np.clip(f + .5 * (f - b), 0, 255)
    else: rgb, s = crisp(rgb, cov)
    if crop: x, y, cw, ch = crop; rgb, s = rgb[y:y + ch, x:x + cw], s[y:y + ch, x:x + cw]
    q = Image.fromarray(rgb.astype(np.uint8)); px = Image.fromarray(rgb[s].astype(np.uint8).reshape(1, -1, 3)).quantize(colours, method=Image.MEDIANCUT, kmeans=2)
    q = np.array(q.quantize(palette=px, dither=0).convert('RGB')); out = np.zeros((*s.shape, 4), np.uint8)
    if shadow:
        for dy, dx, al in ((3, 3, 70), (2, 2, 120), (1, 1, 150)): out[np.pad(s, ((dy, 0), (dx, 0)))[:s.shape[0], :s.shape[1]], 3] = al
    out[s, :3] = q[s]; out[s, 3] = 255; im = Image.fromarray(out); save_png(im, os.path.join(OUT, name + '.png')); print(name, im.size, os.path.getsize(os.path.join(OUT, name + '.png')))
    if os.path.exists(TMP): os.remove(TMP)
    if os.path.exists(TMP[:-3] + 'exr'): os.remove(TMP[:-3] + 'exr')
    return im


def leaf(p, at, ang, l, w, m, h=2.5, z=0., rib=.35, tip=1.5, lift=0.):
    """A pointed, domed leaf or lotus petal lying on the board, its base at `at`."""
    n, k = 9, 6; v, f = [], []; c, s = math.cos(R(ang)), math.sin(R(ang))
    for i in range(n + 1):
        t = i / n; hw = w / 2 * (math.sin(math.pi * t ** .8) ** .75 if t < 1 else 0) + (.12 * w * (1 - t) if t < .3 else 0)
        for j in range(-k, k + 1):
            u = j / k; x, y = t * l, u * hw; q = h * (1 - u * u) ** .6 * math.sin(math.pi * min(1, t * .9 + .12)) ** .5 * (1 - rib * math.exp(-(u * 5) ** 2)) + lift * t
            v.append((at[0] + x * c - y * s, at[1] + x * s + y * c, z + q))
    r = 2 * k + 1
    for i in range(n):
        for j in range(2 * k): f.append((i * r + j, (i + 1) * r + j, (i + 1) * r + j + 1, i * r + j + 1))
    return mesh(v, f, m, p)


# ------------------------------------------------------------------ icons
def flat(tilt=(0, 0, 0)):
    b = joint(); b.rotation_euler = [R(x) for x in FACE]; return joint(b) if tilt == (0, 0, 0) else link(bpy.data.objects.new('t', None), b, (0, 0, 0), tilt)


def food():
    p = flat((-12, 10, 0)); g = random.Random(3); st, ear, leafm = plain('#b8902f'), plain('#ffca45', .5), plain('#8f9a3a')
    for i in range(26):
        t = (i / 25 - .5) * 2; z = g.uniform(-.12, .16); top = (t * .62, .42 - abs(t) * .16 + g.uniform(-.05, .05), z); bot = (t * -.26, -.78, z * .7); mid = (t * .07, -.22, z * .5)
        s = spline([bot, mid, (t * .36, .15, z), top, (top[0] + t * .22 + .02, top[1] + .02 - abs(t) * .16, z)], 4); tube([V(q) for q in s], .024, st if i % 4 else leafm, p, 5)
        for k in range(9):
            q = s[-1 - k]; ball(.075, ear, p, (q[0] + g.uniform(-.04, .04), q[1] + g.uniform(-.03, .03), q[2] + g.uniform(-.02, .05)), (.8, 1.2, .8), seg=6)
    for k in (-.05, .03): tube(ringpts(.17, .17, 0, n=14), .05, lac('#b03a24'), link(bpy.data.objects.new('r', None), p, (0, -.24 + k, 0), (90, 0, 0)), 6, True)


def wood_i():
    bark, end, core_ = mat('#7a4b2a', .85, 0, .45, 12, .9, (4, .6, 4)), plain('#e0ae6c'), plain('#a86e38')
    for x, z, y0, y1, r in ((-.42, .3, -.86, .8, .3), (.24, .3, -.95, .7, .31), (-.09, .84, -.88, .76, .29)):
        rod((x, y0, z), (x, y1, z), r, bark, seg=14); rod((x, y0 - .012, z), (x, y0, z), r * .88, end, seg=14)
        for q in (.62, .34): tube([V((x + r * q * math.cos(a), y0 - .018, z + r * q * math.sin(a))) for a in np.linspace(0, 6.283, 13)[:-1]], .016, core_, None, 5, True)


def stone_i():
    for w, d, h, loc, rz, c in ((.86, .7, .5, (-.1, .28, .25), 6, '#8c8578'), (.72, .66, .46, (.36, -.52, .23), -8, '#9e9686'), (.6, .56, .42, (.0, -.06, .71), 14, '#aea692'), (.4, .36, .28, (-.5, -.6, .14), 25, '#7f786c')):
        o = box(w, d, h, loc, mat(c, .9, 0, .25, 5, .8), rot=(0, 0, rz), jitter=.05); m = o.modifiers.new('b', 'BEVEL'); m.width = .06; m.segments = 2


def iron_i():
    st = [mat(c, .3, .3, .2, 7, .25) for c in ('#4e5c6a', '#6b7b8b', '#3c4853')]
    def bar(loc, rz, m, L=1.25):
        a, b, h = .25, .16, .28; v = [(s * L / 2 * k, t * w, z) for z, w, k in ((0, a, 1), (h, b, .9)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o = mesh(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, None, loc, (0, 0, rz), smooth=False); q = o.modifiers.new('b', 'BEVEL'); q.width = .03
    bar((0, -.42, 0), 4, st[0]); bar((.02, .24, 0), -3, st[2]); bar((.0, -.1, .285), 84, st[1], 1.15)


def head(p, x, y, s, skin='#9a5f38', cloth='#b02c22', turban='#d9caa2'):
    q = link(bpy.data.objects.new('h', None), p, (x, y, 0)); q.scale = (s,) * 3; sk, cl, tu = plain(skin, .6), mat(cloth, .8, 0, .2, 6, .3, (3, 1, 1)), mat(turban, .8, 0, .15, 8, .3)
    loft([(-.95, .62, .34), (-.6, .64, .36), (-.4, .5, .3), (-.3, .2, .2)], cl, q, rot=(-90, 0, 0), seg=24); ball(.17, sk, q, (0, -.3, .06), (1, 1.4, 1)); ball(.29, sk, q, (0, .02, .14), (.9, 1.1, .9))
    tube([V((.42 * math.cos(a), -.42 + .16 * math.sin(a) - .1, .34)) for a in np.linspace(3.4, 6.1, 10)], .05, bronze(BRONZE_L), q, 6)
    for k, (r, yy) in enumerate(((.33, .16), (.34, .27), (.27, .38))): tube([V((r * math.cos(a), yy + .05 * math.sin(a + k), .12 + r * .8 * math.sin(a))) for a in np.linspace(0, 6.283, 17)[:-1]], .085, tu, q, 7, True)
    ball(.26, tu, q, (0, .34, .1), (1, .75, 1)); ball(.09, tu, q, (.16, .5, .2))
    for e in (-.1, .1): ball(.035, plain('#1c0f08'), q, (e, .04, .4), seg=6)
    ball(.05, sk, q, (0, -.05, .42), (.8, 1.3, 1), seg=8); tube([V((-.09, -.13, .39)), V((0, -.105, .42)), V((.09, -.13, .39))], .022, plain('#24140b'), q, 5)


def people_i():
    p = flat((-8, 8, 0)); a = link(bpy.data.objects.new('k', None), p, (0, 0, -.6)); head(a, .42, .22, .74, '#84502e', '#c9a253', '#b02c22'); head(p, -.16, -.02, 1.06)


def sword(p, s=1., rz=0, at=(0, 0, 0)):
    q = link(bpy.data.objects.new('s', None), p, at, (0, 0, rz)); q.scale = (s,) * 3; st = mat('#c9d3dc', .25, .3, .08, 6); w = .12
    v = [(-w, -.3, 0), (0, -.3, .06), (w, -.3, 0), (-w * 1.2, .7, 0), (0, .7, .06), (w * 1.2, .7, 0), (0, 1.0, 0), (0, -.3, -.05), (0, .7, -.05)]
    mesh(v, [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 6), (4, 5, 6), (2, 0, 7), (0, 3, 8, 7), (3, 6, 8), (5, 2, 7, 8), (6, 5, 8)], st, q, smooth=False)
    rod((-.26, -.32, 0), (.26, -.32, 0), .06, bronze(BRONZE_L), q); rod((0, -.34, 0), (0, -.66, 0), .06, lac('#6e2417'), q); ball(.1, bronze(BRONZE_L), q, (0, -.72, 0)); return q


def amove_i():
    """A sword over the red pennant that leads the march."""
    p = flat((-10, 14, 0)); rod((-.66, -.95, -.2), (-.5, .95, -.2), .05, plain('#a06a36'), p); ball(.1, bronze(BRONZE_L), p, (-.49, .98, -.2)); v, f = [], []
    for i in range(15):
        for j in range(7): t = i / 14; y = .82 - t * .34 - j / 6 * (1.02 * (1 - t) + .02); v.append((-.52 + t * 1.42, y, -.2 + .1 * math.sin(t * 8) * t ** .5))
    for i in range(14):
        for j in range(6): f.append((i * 7 + j, i * 7 + 1 + j, i * 7 + 8 + j, i * 7 + 7 + j))
    mesh(v, f, mat('#b02414', .8, 0, .15, 6), p); mesh([(a, b, c + .012) for a, b, c in v[:]], [q for k, q in enumerate(f) if k % 6 in (0,)], bronze(BRONZE_L), p); sword(p, 1.06, -45, (.0, -.12, .14))


def build_i():
    p = flat((-12, 12, 0)); h = link(bpy.data.objects.new('m', None), p, (.05, .0, .2), (0, 0, 38)); rod((0, -.95, 0), (0, .5, 0), .075, plain('#c08a4c'), h)
    rod((-.42, .5, 0), (.42, .5, 0), .25, mat('#8a5229', .8, 0, .4, 9, .5, (.6, 4, 4)), h, seg=14)
    for x in (-.36, .36): rod((x - .05, .5, 0), (x + .05, .5, 0), .268, bronze(), h, seg=14)
    c = link(bpy.data.objects.new('c', None), p, (0, -.02, -.02), (0, 0, -40)); box(.2, .62, .06, (0, .6, 0), mat('#b9c5cf', .3, .3), c); box(.26, .12, .08, (0, .88, 0), mat('#e4ecf2', .25, .3), c); rod((0, .32, 0), (0, -.72, 0), .09, wood(TEAK_L), c); rod((0, .22, 0), (0, .36, 0), .115, bronze(), c); ball(.12, wood(TEAK_L), c, (0, -.74, 0))


def gather_i():
    g = plain('#8a6a3c'); loft([(0, .74, .74), (.08, .7, .7), (.2, .34, .34), (.24, .1, .1)], mat('#7f8a42', .9, 0, .4, 6, .5), None, seg=20)
    for k in range(9): a = k * 2 * math.pi / 9; ball(.12, mat('#b9b0a0', .9, 0, .3, 6), None, (.68 * math.cos(a), .68 * math.sin(a), .08), (1, 1, .7), seg=8)
    rod((0, 0, .1), (0, 0, 2.05), .05, plain('#a06a36')); ball(.09, bronze(BRONZE_L), None, (0, 0, 2.1)); v, f = [], []
    for i in range(13):
        for j in range(7): t = i / 12; x = t * 1.02; w = .1 * math.sin(t * 7) * t; v.append((.7071 * x + .7071 * w, .7071 * x - .7071 * w, 1.98 - j / 6 * .78 * (1 - .12 * t) - t * .1))
    for i in range(12):
        for j in range(6): f.append((i * 7 + j, i * 7 + 7 + j, i * 7 + 8 + j, i * 7 + 1 + j))
    mesh(v, f, mat('#b02c22', .8, 0, .15, 6))


def cross(p, s=1., m=None):
    """Two bamboo sticks lashed across each other: no way through."""
    for a, z in ((45, .04), (-45, .2)):
        q = link(bpy.data.objects.new('s', None), p, (0, 0, z * s), (0, 0, a)); q.scale = (s,) * 3; c = m or plain('#a03418', .5); rod((0, -.92, 0), (0, .92, 0), .125, c, q, seg=12)
        for y in (-.62, -.2, .3, .7): rod((0, y - .03, 0), (0, y + .03, 0), .15, plain('#6e1c0e', .5), q, seg=12)
        for y in (-.925, .925): rod((0, y - .01, 0), (0, y + .01, 0), .1, plain('#e2b878'), q, seg=12)
    for k in range(4): a = 45 + 90 * (k % 2); d = V((math.cos(R(a)), math.sin(R(a)), 0)) * .17 * s; n = V((-d.y, d.x, 0)) * (.35 if k < 2 else -.35); tube([-d + n + V((0, 0, .12 * s)), n + V((0, 0, .4 * s)), d + n + V((0, 0, .12 * s))], .045 * s, plain('#d8bd84'), p, 7)


def cancel_i(): cross(flat((-14, 12, 0)))


def turn_i():
    """A gate leaf between two arrows that run round it."""
    p = flat((-34, 0, 0)); w = plain('#8a5229')
    for x in (-.3, -.1, .1, .3): box(.18, .14, .9, (x, 0, .3), w, p)
    for z in (0, .6): box(.84, .2, .12, (0, 0, z), bronze(), p)
    for k in (0, 1):
        q = [(.86 * math.cos(a), .86 * math.sin(a), -.1) for a in np.linspace(.35 + k * math.pi, 2.55 + k * math.pi, 12)]; m = lac('#b8301a'); tube([V(a) for a in q], .085, m, p, 8); d = (V(q[-1]) - V(q[-2])).normalized(); rod(V(q[-1]) - d * .06, V(q[-1]) + d * .36, .24, m, p, r2=.01, seg=12)


def foe_i(n):
    """One, two or three warriors' shields with their spears: how strong the enemy is."""
    p = flat((-10, 10, 0)); st = mat('#c9d3dc', .25, .3, .08, 6); at = {1: ((0, 0, 1.),), 2: ((-.36, .1, .82), (.36, -.12, .82)), 3: ((0, .3, .72), (-.46, -.26, .72), (.46, -.26, .72))}[n]
    for i, (x, y, k) in enumerate(at):
        q = link(bpy.data.objects.new('f', None), p, (x, y, i * .22)); q.scale = (k,) * 3
        for a in (28, -28)[:2 if n == 1 else 1 + (i == 0)]:
            w = link(bpy.data.objects.new('w', None), q, (0, 0, -.2), (0, 0, a)); rod((0, -1.0, 0), (0, .86, 0), .05, plain('#b07a42'), w); mesh([(-.13, .86, 0), (0, .86, .06), (.13, .86, 0), (0, 1.26, 0), (0, .86, -.05)], [(0, 1, 3), (1, 2, 3), (2, 4, 3), (4, 0, 3)], st, w, smooth=False)
        c = ('#9c2014', '#b06a1c', '#7c1a12')[i]; loft([(-.08, .66, .66), (.04, .62, .62), (.16, .4, .4), (.2, .12, .12)], lac(c), q, seg=32); tube(ringpts(.65, .65, 0, n=32), .07, bronze(BRONZE_L), q, 8, True); ball(.15, bronze(BRONZE_L), q, (0, 0, .2), (1, 1, .8))
        for j in range(8): a = j * math.pi / 4; ball(.05, bronze(BRONZE_L), q, (.4 * math.cos(a), .4 * math.sin(a), .17), seg=8)


def dismiss_i():
    p = flat((-8, 8, 0)); head(p, -.12, .06, 1.02, '#8a6a52', '#8d8371', '#c9bfa8'); cross(link(bpy.data.objects.new('x', None), p, (.42, -.42, .6)), .56)


def demolish_i():
    g = random.Random(2); br = [mat(c, .9, 0, .3, 8, .5) for c in ('#b4623a', '#a2522f', '#c4744a')]
    for r in range(5):
        for i in range(5):
            x = -.72 + i * .36 + (r % 2) * .18
            if x > .62 - r * .26 + (.1 if r % 2 else 0): continue
            box(.33, .32, .2, (x, .15, .11 + r * .22), g.choice(br), rot=(0, 0, g.uniform(-3, 3)))
    for loc, rot in (((.5, -.4, .1), (10, 0, 30)), ((.1, -.62, .1), (0, 8, -25)), ((.78, .05, .1), (0, 0, 70)), ((.42, -.1, .48), (35, 40, 20)), ((-.4, -.5, .1), (0, 0, 12))): box(.33, .3, .2, loc, g.choice(br), rot=rot)
    q = link(bpy.data.objects.new('m', None), flat((0, 0, 0)), (.36, .52, .9), (0, 0, -52)); rod((0, -.75, 0), (0, .45, 0), .06, plain('#c99a58'), q); rod((-.3, .48, 0), (.3, .48, 0), .19, mat('#8b98a6', .35, .3, .1), q, seg=12)


def box_i():
    p = flat((-8, 8, 0)); m = bronze(BRONZE_L)
    for x in (-1, 1):
        for y in (-1, 1): tube([V((x * .4, y * .86, 0)), V((x * .84, y * .86, 0)), V((x * .86, y * .84, 0)), V((x * .86, y * .4, 0))], .075, m, p, 8)
        ball(.06, m, p, (x * .86, .0, 0), seg=8); ball(.06, m, p, (0, x * .86, 0), seg=8)
    head(p, 0, .0, .8)


def bell_i():
    """The town's bell on its beam: everybody inside."""
    p = flat((-10, 14, 0)); w = plain('#8a5229'); rod((-.86, .86, -.1), (.86, .86, -.1), .1, w, p, seg=12)
    for x in (-.8, .8): rod((x - .03, .86, -.1), (x + .03, .86, -.1), .135, bronze(), p, seg=12)
    tube([V((-.13, .8, 0)), V((-.12, .62, .02)), V((.12, .62, .02)), V((.13, .8, 0))], .05, plain('#b02414'), p, 8)
    b = link(bpy.data.objects.new('b', None), p, (0, 0, 0), (0, 0, 9)); q = link(bpy.data.objects.new('q', None), b, (0, 0, 0), (-90, 0, 0))
    loft([(-.56, .66, .66), (-.48, .62, .62), (-.3, .48, .48), (.0, .41, .41), (.26, .37, .37), (.42, .27, .27), (.52, .1, .1)], bronze('#c8913a'), q, seg=36)
    for z, k in ((-.4, .575), (-.28, .5), (.24, .39)): tube(ringpts(k, k, z, n=32), .035, bronze('#e2b456'), q, 7, True)
    ball(.14, bronze('#8a5a22'), b, (0, -.68, .1)); ball(.07, bronze(BRONZE_L), b, (0, .56, 0))


def door_i(way):
    """The gate of the hall with an arrow: into it, or out of it."""
    p = flat((-10, -14 if way > 0 else 14, 0)); st = mat('#c9ad7c', .85, 0, .3, 7, .4); x0 = .34 * way
    box(.86, 1.34, .05, (x0, -.12, -.14), plain('#1b0f09'), p)
    for x in (-.46, .46): box(.2, 1.42, .3, (x0 + x, -.14, 0), st, p); box(.28, .16, .38, (x0 + x, -.82, .02), st, p); box(.28, .14, .38, (x0 + x, .56, .02), bronze(), p)
    box(1.26, .2, .36, (x0, .72, .02), wood(TEAK_L), p); box(1.0, .16, .3, (x0, .89, .0), mat('#9c2f1c', .8, 0, .3, 6), p); ball(.1, bronze(BRONZE_L), p, (x0, 1.03, .05))
    for x in (-.3, 0, .3): ball(.055, bronze(BRONZE_L), p, (x0 + x, .72, .22), seg=8)
    m = lac('#3f8a3a' if way > 0 else '#d08a1e'); a, b = (-.98, .2) if way > 0 else (-.02, -.72); d = 1 if way > 0 else -1
    rod((a, -.2, .3), (b, -.2, .3), .13, m, p, seg=14); rod((b, -.2, .3), (b + d * .4, -.2, .3), .3, m, p, r2=.01, seg=18)


def hold_i():
    """A shield set on the ground and a spear upright beside it: here we stand."""
    p = flat((-14, 12, 0)); st = mat('#c9d3dc', .25, .3, .08, 6)
    for k in range(5): ball(.2, mat(('#8f8a7c', '#a69e8c', '#7e796c')[k % 3], .9, 0, .4, 6), p, (-.74 + k * .37, -.86, .0), (1.1, .62, .9), seg=10)
    rod((.52, -.8, -.12), (.52, .7, -.12), .055, plain('#b07a42'), p); mesh([(.38, .7, -.12), (.52, .7, -.05), (.66, .7, -.12), (.52, 1.12, -.12), (.52, .7, -.18)], [(0, 1, 3), (1, 2, 3), (2, 4, 3), (4, 0, 3)], st, p, smooth=False); ball(.075, bronze(BRONZE_L), p, (.52, .68, -.12), (1, 1.3, 1))
    q = link(bpy.data.objects.new('f', None), p, (-.16, -.12, .1)); loft([(-.08, .66, .66), (.04, .62, .62), (.16, .4, .4), (.2, .12, .12)], lac('#2c5a86'), q, seg=32); tube(ringpts(.65, .65, 0, n=32), .07, bronze(BRONZE_L), q, 8, True); ball(.15, bronze(BRONZE_L), q, (0, 0, .2), (1, 1, .8))
    for j in range(8): a = j * math.pi / 4; ball(.05, bronze(BRONZE_L), q, (.4 * math.cos(a), .4 * math.sin(a), .17), seg=8)


def pursue_i():
    """A spear at the run, and the dust of the feet behind it: after them."""
    p = flat((-10, 12, 0)); st = mat('#c9d3dc', .25, .3, .08, 6); q = link(bpy.data.objects.new('s', None), p, (.06, .12, .16), (0, 0, -52))
    rod((0, -1.02, 0), (0, .52, 0), .06, plain('#b07a42'), q); mesh([(-.19, .5, 0), (0, .5, .09), (.19, .5, 0), (0, 1.08, 0), (0, .5, -.07)], [(0, 1, 3), (1, 2, 3), (2, 4, 3), (4, 0, 3)], st, q, smooth=False); ball(.09, bronze(BRONZE_L), q, (0, .48, 0), (1, 1.4, 1))
    v, f = [], []
    for i in range(12):
        for j in range(5): t = i / 11; v.append((-.02 - t * .62, .42 - (j - 2) * .1 * (1 - t * .5) - .05 * math.sin(t * 7), .05 + .07 * math.sin(t * 8)))
    for i in range(11):
        for j in range(4): f.append((i * 5 + j, i * 5 + 1 + j, i * 5 + 6 + j, i * 5 + 5 + j))
    mesh(v, f, mat('#b02414', .8, 0, .15, 6), q)
    for x, y, k in ((-.72, -.66, 1.), (-.18, -.82, .9), (.34, -.62, 1.)): # footprints
        c = plain('#d9b98a', .9); z = link(bpy.data.objects.new('z', None), p, (x, y, -.05), (0, 0, -62)); z.scale = (k,) * 3; ball(.15, c, z, (0, .12, 0), (.8, 1.25, .4), seg=12); ball(.11, c, z, (0, -.17, 0), (.85, 1.1, .4), seg=10)
        for t in range(4): ball(.045, c, z, (-.1 + t * .065, .33 - abs(t - 1.2) * .025, 0), (1, 1, .6), seg=7)


# ---- the orders of an army (js/orders.js): small shields for the men, seen as they stand on the field, the front towards the top
OCHRE, MADDER = '#a66f28', '#9c2a1c'   # hide shields, plain and reddened: the colours of the bar


def buckler(p, x, y, s=1., col=OCHRE, boss=BRONZE_L):
    q = link(bpy.data.objects.new('k', None), p, (x, y, 0)); q.scale = (s,) * 3
    loft([(-.04, .3, .3), (.02, .29, .29), (.09, .2, .2), (.12, .07, .07)], lac(col), q, seg=20); tube(ringpts(.3, .3, .0, n=20), .045, bronze(BRONZE_L), q, 6, True); ball(.085, bronze(boss), q, (0, 0, .13), (1, 1, .8), seg=10); return q


def tip(p, y, s=1.):
    """The spear point before a formation: this way they face."""
    st = mat('#c9d3dc', .25, .3, .08, 6); mesh([(-.16 * s, y, 0), (0, y, .08 * s), (.16 * s, y, 0), (0, y + .42 * s, 0), (0, y, -.06 * s)], [(0, 1, 3), (1, 2, 3), (2, 4, 3), (4, 0, 3)], st, p, smooth=False); ball(.07 * s, bronze(BRONZE_L), p, (0, y - .02, 0), (1, 1.3, 1), seg=8)


def form_i(kind):
    p = flat((-12, 10, 0)); red = MADDER
    if kind == 'line':
        for k in range(5): buckler(p, -1.04 + k * .52, .12, .8)
        for k in range(4): buckler(p, -.78 + k * .52, -.44, .8, red)
        tip(p, .52)
    elif kind == 'column':
        for r in range(4):
            for c in (-.28, .28): buckler(p, c, .42 - r * .5, .8, red if r > 1 else OCHRE)
        tip(p, .8, .9)
    elif kind == 'wedge':
        for r in range(4):
            for c in range(r + 1): buckler(p, (c - r / 2) * .56, .5 - r * .47, .8, red if r == 3 else OCHRE)
        tip(p, .86, .9)
    elif kind == 'ring':
        for k in range(8): a = k * math.pi / 4 + math.pi / 8; buckler(p, .82 * math.cos(a), -.06 + .82 * math.sin(a), .78)
        parasol(p, 0, -.34, .62)
    elif kind == 'loose':
        for x, y in ((-.86, .5), (0, .5), (.86, .5), (-.43, -.4), (.43, -.4)): buckler(p, x, y - .12, .74, red if y < 0 else OCHRE)
        tip(p, .72, .8)
    elif kind == 'front':  # the front that is drawn: a cord between two stakes, the men behind it
        for x in (-.95, .95): rod((x, -.2, 0), (x, .5, 0), .055, plain('#a06a36'), p); ball(.09, bronze(BRONZE_L), p, (x, .54, 0))
        tube([(-.95, .3, 0), (-.4, .24, .04), (0, .22, .05), (.4, .24, .04), (.95, .3, 0)], .04, plain(IVORY, .8), p, 6)
        for k in range(3): buckler(p, -.56 + k * .56, -.5, .8, red if k == 1 else OCHRE)
        tip(p, .5, .95)
    else:  # as they stand
        for x, y, c in ((-.7, .34, 0), (-.06, .56, 1), (.62, .2, 0), (-.4, -.42, 1), (.3, -.5, 0), (.84, -.36, 1)): buckler(p, x, y, .78, red if c else OCHRE)


def parasol(p, x, y, s=1.):
    """A parasol of state, as the bar's own carvings show it: the one who is guarded."""
    q = link(bpy.data.objects.new('u', None), p, (x, y, 0)); q.scale = (s,) * 3
    rod((0, -.75, -.05), (0, .62, -.05), .05, plain('#a06a36'), q); c = link(bpy.data.objects.new('c', None), q, (0, .52, 0))
    loft([(0, .74, .5), (.1, .7, .47), (.24, .52, .35), (.36, .26, .18), (.42, .06, .05)], lac(MADDER), c, rot=(-90, 0, 0), seg=28)
    tube(ringpts(.74, .5, 0, n=28), .05, bronze(BRONZE_L), link(bpy.data.objects.new('r', None), c, (0, 0, 0), (90, 0, 0)), 7, True)
    for k in range(7): ball(.055, bronze(BRONZE_L), c, (-.66 + k * .22, -.09, .5 * math.sqrt(max(0, 1 - ((-.66 + k * .22) / .74) ** 2))), seg=8)
    ball(.1, bronze(BRONZE_L), c, (0, .5, 0), (1, 1.3, 1), seg=10); return q


def guard_i():
    """Shields before a parasol: the one under it we guard."""
    p = flat((-12, 12, 0)); parasol(p, .05, .1, 1.25)
    for x, y, c in ((-.72, -.62, OCHRE), (0, -.84, MADDER), (.74, -.62, OCHRE)): buckler(p, x, y, 1.15, c)


def stop_i():
    """A spear planted point down among stones, its pennon hanging still: halt."""
    p = flat((-14, 12, 0)); st = mat('#c9d3dc', .25, .3, .08, 6)
    for k in range(5): ball(.22, mat(('#8f8a7c', '#a69e8c', '#7e796c')[k % 3], .9, 0, .4, 6), p, (-.74 + k * .37, -.9, .0), (1.1, .62, .9), seg=10)
    rod((0, -.7, -.1), (0, .98, -.1), .07, plain('#b07a42'), p); mesh([(-.17, -.58, -.1), (0, -.58, -.02), (.17, -.58, -.1), (0, -1.0, -.1), (0, -.58, -.17)], [(0, 1, 3), (1, 2, 3), (2, 4, 3), (4, 0, 3)], st, p, smooth=False)
    ball(.1, bronze(BRONZE_L), p, (0, 1.02, -.1), (1, 1.2, 1)); ball(.085, bronze(BRONZE_L), p, (0, -.55, -.1), (1, 1.3, 1)); v, f = [], []
    for i in range(7):
        for j in range(9): t = j / 8; v.append((.06 + i / 6 * (.5 - .2 * t) + .05 * math.sin(t * 6 + i * .5) * t, .92 - t * .95 - i / 6 * .1 * t, -.06 + .05 * math.sin(t * 7 + i)))
    for i in range(6):
        for j in range(8): f.append((i * 9 + j, i * 9 + 1 + j, i * 9 + 10 + j, i * 9 + 9 + j))
    mesh(v, f, mat('#b02414', .8, 0, .15, 6), p)


def pennon(p, x, y, h=1.2, col='#b02414'):
    rod((x, y, 0), (x, y + h, 0), .05, plain('#a06a36'), p); ball(.085, bronze(BRONZE_L), p, (x, y + h + .04, 0)); v, f = [], []
    for i in range(9):
        for j in range(5): t = i / 8; v.append((x + .03 + t * .62, y + h - .04 - t * .16 - j / 4 * (.46 * (1 - t) + .02), .08 * math.sin(t * 7) * t ** .5))
    for i in range(8):
        for j in range(4): f.append((i * 5 + j, i * 5 + 1 + j, i * 5 + 6 + j, i * 5 + 5 + j))
    mesh(v, f, mat(col, .8, 0, .15, 6), p)


def patrol_i():
    """Two pennons and the footprints between them, there and back."""
    p = flat((-10, 12, 0)); pennon(p, -.95, -.3, 1.3); pennon(p, .45, -.3, 1.3); c = plain('#d9b98a', .9)
    for k, (x, y, rz) in enumerate(((-.52, -.36, -80), (-.14, -.2, -80), (.22, -.38, -80), (.16, -.86, 100), (-.2, -.7, 100), (-.56, -.88, 100))):
        z = link(bpy.data.objects.new('z', None), p, (x, y, -.05), (0, 0, rz)); z.scale = (.7,) * 3; ball(.15, c, z, (0, .12, 0), (.8, 1.25, .4), seg=12); ball(.11, c, z, (0, -.17, 0), (.85, 1.1, .4), seg=10)
    for x in (-.95, .45): ball(.16, mat('#8f8a7c', .9, 0, .4, 6), p, (x, -.36, .0), (1.2, .6, .9), seg=10)


def wait_i():
    """A shield and a spear point behind tall dry grass: they lie in wait."""
    p = flat((-12, 10, 0)); q = buckler(p, .1, .12, 2.0); st = mat('#c9d3dc', .25, .3, .08, 6)
    rod((-.52, -.3, -.2), (-.52, .7, -.2), .05, plain('#b07a42'), p); mesh([(-.66, .7, -.2), (-.52, .7, -.13), (-.38, .7, -.2), (-.52, 1.1, -.2), (-.52, .7, -.26)], [(0, 1, 3), (1, 2, 3), (2, 4, 3), (4, 0, 3)], st, p, smooth=False)
    grass = [mat(c, .75, 0, .3, 8, .2) for c in ('#4f7a34', '#7d8a3c', '#a8923f')]
    for k in range(19): # tall dry grass, thin uneven blades: no flower, no bud
        x = -.86 + k * .095 + .03 * math.sin(k * 5.1); leaf(p, (x, -1.04), 90 - x * 13 + 17 * math.sin(k * 2.3), 1.12 + .34 * math.sin(k * 3.7), .17, grass[(k * 2 + k // 3) % 3], h=.05, z=.3 + .03 * (k % 4), lift=.05)


def arrow(p, x, y0, y1, col='#b02414'):
    st = mat('#c9d3dc', .25, .3, .08, 6); rod((x, y0, 0), (x, y1, 0), .055, plain('#b07a42'), p); mesh([(x - .15, y1, 0), (x, y1, .08), (x + .15, y1, 0), (x, y1 + .4, 0), (x, y1, -.06)], [(0, 1, 3), (1, 2, 3), (2, 4, 3), (4, 0, 3)], st, p, smooth=False)
    for s in (-1, 1): mesh([(x, y0 + .34, 0), (x + s * .19, y0 + .18, .02), (x + s * .19, y0 - .08, .02), (x, y0 + .04, 0)], [(0, 1, 2, 3)], mat(col, .8, 0, .15, 6), p, smooth=False)


def pace_i(rush):
    """Three arrows: bound together side by side, they march as one; each flying as far as it can, everybody at his own speed."""
    p = flat((-10, 12, 0))
    if rush:
        for x, y0, y1 in ((-.6, -.92, -.16), (0, -.5, .56), (.6, -.78, .14)): arrow(p, x, y0, y1)
        for x, y in ((-.6, -1.02), (.6, -.9), (0, -.64)): ball(.11, plain('#d9c9a8', .95), p, (x, y - .08, 0), (1.6, .7, .5), seg=8)
    else:
        for x in (-.3, 0, .3): arrow(p, x, -.9, .5)
        for y in (-.36, -.24): tube([(-.44, y, .0), (-.3, y, .1), (0, y, .12), (.3, y, .1), (.44, y, .0)], .06, lac('#c9a253'), p, 7)
        ball(.1, bronze(BRONZE_L), p, (0, -.3, .16), (1, 1.2, .7), seg=10)


def scout_i():
    """A horse's head and a dotted road that goes out three ways from under it: the scout looks about by himself."""
    p = flat((-8, 8, 0))
    def slab(pts, m, z, d):      # a shape cut out in side view, with thickness and softened edges
        n = len(pts); o = mesh([(x, y, z) for x, y in pts] + [(x, y, z + d) for x, y in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, p, smooth=False)
        b = o.modifiers.new('b', 'BEVEL'); b.width = d * .3; b.segments = 3; return o
    dun, mane = plain('#c9a263', .75), plain('#241813', .7)
    slab([(.02, -.10), (.50, -.14), (.48, .30), (.40, .62), (.24, .88), (.02, .94), (-.16, .80), (-.44, .50), (-.68, .24), (-.70, .06), (-.56, -.02), (-.38, .10), (-.14, .26), (.02, .22)], dun, 0, .24)      # neck and head
    slab([(.50, -.14), (.66, -.06), (.66, .34), (.56, .70), (.36, .96), (.12, 1.04), (.02, .94), (.24, .88), (.40, .62), (.48, .30)], mane, .02, .2)
    for x, y in ((.02, .90), (.19, .90)): slab([(x - .08, y), (x + .08, y - .02), (x - .02, y + .30)], dun, .08, .12)      # ears
    ball(.052, mane, p, (-.14, .60, .26), seg=10); ball(.034, mane, p, (-.60, .11, .25), (1.3, 1, 1), seg=8)
    red = lac(MADDER)
    for a, b in (((-.53, .40), (-.38, .12)), ((-.38, .13), (.01, .76))): rod((*a, .27), (*b, .27), .034, red, p, seg=8)      # bridle
    ball(.07, bronze(BRONZE_L), p, (-.40, .15, .28), seg=10)
    c = plain('#e6c890', .9)
    for way in (((-.20, -.34), (-.50, -.52), (-.78, -.68), (-1.02, -.80)), ((.14, -.42), (.14, -.66), (.14, -.90)), ((.48, -.34), (.72, -.52), (.94, -.68), (1.10, -.80))):
        for k, (x, y) in enumerate(way): ball(.095 + .008 * k, c, p, (x, y, 0), (1, .85, .6), seg=12)


# name: (model, units across the cell, height of the ground in the cell)
ICONS = {'food': (food, 1.8, .5), 'wood': (wood_i, 2.15, .68), 'stone': (stone_i, 1.95, .68), 'iron': (iron_i, 1.75, .6), 'people': (people_i, 1.9, .54), 'stop': (stop_i, 2.05, .5), 'amove': (amove_i, 2.35, .5), 'build': (build_i, 2.0, .5),
         'gather': (gather_i, 2.75, .86), 'cancel': (cancel_i, 1.9, .5), 'turn': (turn_i, 2.3, .5), 'foe1': (lambda: foe_i(1), 2.7, .5), 'foe2': (lambda: foe_i(2), 2.5, .5), 'foe3': (lambda: foe_i(3), 2.4, .5), 'dismiss': (dismiss_i, 1.95, .56), 'demolish': (demolish_i, 2.2, .7), 'box': (box_i, 2.05, .5),
         'bell': (bell_i, 2.15, .52), 'inside': (lambda: door_i(1), 2.35, .5), 'out': (lambda: door_i(-1), 2.35, .5), 'hold': (hold_i, 2.4, .48), 'pursue': (pursue_i, 2.3, .5),
         'front': (lambda: form_i('front'), 2.5, .5), 'f_free': (lambda: form_i('free'), 2.25, .5), 'f_line': (lambda: form_i('line'), 2.5, .52), 'f_column': (lambda: form_i('column'), 2.62, .5), 'f_wedge': (lambda: form_i('wedge'), 2.5, .5), 'f_ring': (lambda: form_i('ring'), 2.3, .5), 'f_loose': (lambda: form_i('loose'), 2.3, .5),
         'guard': (guard_i, 2.3, .5), 'patrol': (patrol_i, 2.35, .5), 'scout': (scout_i, 2.4, .52), 'wait': (wait_i, 2.45, .5), 'together': (lambda: pace_i(0), 2.05, .5), 'rush': (lambda: pace_i(1), 2.1, .5)}


def icon(n):
    fn, across, gy = ICONS[n]; pa.INK = .4
    for size, tag in ((88, ''), (48, '_s')) if n in ('food', 'wood', 'stone', 'iron') else ((88, ''),):
        stage(size, size, size / across, size * gy); fn(); picture('i_' + n + tag, size, size, 56, shadow=True)


if __name__ == '__main__':
    for n in (list(ICONS) if WHAT == 'all' else WHAT.split(',')): icon(n)
