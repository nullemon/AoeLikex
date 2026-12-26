"""The page at the end of a match as a piece of furniture of the pavilion: two turned pillars of rosewood with a carved beam, a hanging of crimson cloth, and on it, from brass chains, an unrolled sheet of the court's account book.

    W=960 H=620 SAMPLES=16 python3 tools/blender/account.py <outdir> won|lost       the hanging sheet, clear outside; 1920 x 1240 for the game (only the upper 1080 are seen on a common screen)
    SAMPLES=64 python3 tools/blender/account.py <outdir> tokens                     the small painted things before the rows, 144 x 144 each: token_<name>.png

won: morning light and a garland of marigolds; lost: the same place at dusk, one lamp, no garland. Letters and numbers are never in the picture: the page writes them (js/endpage.js, css/end.css).
After the pillars and the hanging of the start menu (start_menu.py), wider. Places in picture points of 1920 x 1240, laid at the distance Y0.
"""
import sys, os
if len(sys.argv) < 3: sys.exit(__doc__)
WHAT = sys.argv[2]; os.environ.setdefault('W', '1920'); os.environ.setdefault('H', '1240')
import math, random
import numpy as np, bpy
from mathutils import Vector
import pavilion as P
from core import mat, mesh, rod, tube, ball, loft, joint
from relief import Slab
from hall import drip
from scipy import ndimage as nd
R = math.radians; Y0 = 3.90; F = 1371.43; M_ = Y0 / F
X = lambda px, y=None: (px - 960) * (y or Y0) / F
Z = lambda row, y=None: 1.75 - (row - 432) * (y or Y0) / F
LEFT, RIGHT, TOP, LOW, FOOT = 100, 1820, 46, 1046, 1290          # the pillars, the top of the beam, the hem of the cloth, the floor (below the picture)
SHEET = (196, 226, 1724, 922)                                     # the paper between its two rods


def wood():
    m = bpy.data.materials.new('rosewood'); m.use_nodes = True; n = P.Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); p = n.node('NewGeometry', 0); g = n.noise(n.vec('MULTIPLY', p, (60., 60., 3.)), 1., 7, .65, .6); f = n.noise(p, 7., 4); geo = n.N.new('ShaderNodeNewGeometry')
    c = n.mix(n.step(.35, .70, g), '#24100a', '#6a3018'); c = n.mix(n.math('MULTIPLY', n.step(.50, .43, geo.outputs['Pointiness']), .8), c, '#0c0503'); c = n.mix(n.math('MULTIPLY', n.step(.53, .60, geo.outputs['Pointiness']), .45), c, '#a5633a'); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], n.math('ADD', .30, n.math('MULTIPLY', f, .28)))
    q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .0012; q.inputs['Strength'].default_value = .5; n.put(q.inputs['Height'], g); n.L.new(q.outputs[0], b.inputs['Normal']); return m


def pillar(px, w, br, r=.056):
    x = X(px); z0 = Z(FOOT); H = Z(TOP + 38) - z0; top = [(H - .56, .92), (H - .53, 1.2), (H - .50, .92), (H - .45, 1.0), (H - .38, 1.38), (H - .30, 1.12), (H - .26, .85), (H - .235, 1.2), (H - .21, .98), (H - .13, 1.25), (H - .07, 1.6), (H - .03, 1.75), (H, 1.75)]
    loft([(0, r, r), (H * .5, r, r), (H - .60, r * .93, r * .93)] + [(z, r * k, r * k) for z, k in top], w, None, (x, Y0, z0), seg=72, sub=4)
    for i in range(14): a = i * math.pi / 7; rod((x + r * .97 * math.cos(a), Y0 + r * .97 * math.sin(a), z0), (x + r * .92 * math.cos(a), Y0 + r * .92 * math.sin(a), z0 + H - .64), .0100, w, seg=8)
    for z, k in ((H - .58, 1.08), (H * .47, 1.24), (H * .47 + .07, 1.24), (H - .165, 1.3)): loft([(-.013, r * k, r * k), (-.007, r * k + .005, r * k + .005), (.007, r * k + .005, r * k + .005), (.013, r * k, r * k)], br, None, (x, Y0, z0 + z), seg=56)
    for i in range(18): a = i * math.pi / 9; ball(.0095, br, None, (x + r * 1.27 * math.cos(a), Y0 + r * 1.27 * math.sin(a), z0 + H * .47 + .034), seg=10)
    loft([(0, .036, .036), (.012, .040, .040), (.022, .018, .018), (.045, .034, .034), (.070, .029, .029), (.088, .007, .007), (.095, .009, .009), (.102, .001, .001)], br, None, (x, Y0, Z(TOP) + .01), seg=32)


def relief_on(s, x0, row0, k, y, m, keep): return P.surface(X(x0 + s.x * k, y), y - s.H * k * M_, Z(row0 + s.y * k, y), m, np.clip(s.C * s.expo * 1.5, 0, 1), keep=keep)


def lintel(w, gilt):
    a, b = LEFT - 44, RIGHT + 44; L = b - a; mid = (X(a) + X(b)) / 2; o = P.box(L * M_, .17, 50 * M_, (mid, Y0, Z(TOP + 25)), w); q = o.modifiers.new('b', 'BEVEL'); q.width = .006; q.segments = 3
    for row, h, d in ((TOP + 1, 10, .22), (TOP + 44, 9, .205)): o = P.box((L + 10) * M_, d, h * M_, (mid, Y0, Z(row + h / 2)), w); q = o.modifiers.new('b', 'BEVEL'); q.width = .008; q.segments = 4
    y = Y0 - .0865; half = L / 2; s = Slab(int(half * 2), 60, seed=8, z=0.); n = 22      # a creeper from the middle to both ends, cut into the wood and gilt; one half is cut and turned round for the other
    pts = [(14 + t * (half * 2 - 40), 30 + 12 * math.sin(t * n / 2 * math.pi)) for t in np.linspace(0, 1, 160)]; s.lay(s.line(pts, 4.5, 0), 4, 2.2, 0)
    for i in range(n): t = (i + .5) / n; x_, y_ = 14 + t * (half * 2 - 40), 30 + 12 * math.sin(t * n / 2 * math.pi); e = 1 if i % 2 else -1; s.leafy(x_, y_, 90 * e - e * 38, 24, 14, 6, 0, 2 * e); s.leafy(x_, y_, -90 * e + e * 50, 16, 9, 5, 0, -2 * e)
    G = nd.binary_dilation(s.H > .6, iterations=1); relief_on(s, a + half, TOP + 10, .5, y, gilt, G); s.x = half * 2 - s.x; relief_on(s, a, TOP + 10, .5, y, gilt, G)
    s = Slab(74, 74, seed=4, z=-4.); s.lay(s.disc(37, 37, 34), 6, 10, -2); s.lotus(37, 37, 31, 2, 12, 7); relief_on(s, 960 - 18.5, TOP + 6.5, .5, y - .004, gilt, s.H > -1)
    d = Slab(L * 2, 48, seed=9, z=-30.); drip(d, 2, 46, 28, 0); relief_on(d, a, TOP + 52, .5, Y0 - .070, w, d.H > -20)
    n = int(L / 10)
    for i in range(n + 1): ball(.0090, gilt, None, (X(a + 4 + i * (L - 8) / n), Y0 - .104, Z(TOP + 48.5)), seg=10)


def cloth(br):
    a, b, t = LEFT + 22, RIGHT - 22, TOP + 72; wide, tall = (b - a) * M_, (LOW - t) * M_; U, V = np.meshgrid(np.linspace(0, 1, 760), np.linspace(0, 1, 360)); ph = U * 2 * math.pi
    hang = .0150 * (np.sin(ph * 17 + .6 * np.sin(V * 2.2)) + .5 * np.sin(ph * 27 + 1.3 + V)) * (.45 + .55 * V) + .008 * np.sin(ph * 3.2 + 2.) * V; sag = .008 * np.abs(np.sin(ph * 14)) * np.exp(-V * 30); P.surface(X(a) + U * wide + .003 * np.sin(V * 9), Y0 + .030 + hang, Z(t) - V * tall - sag, brocade(wide, tall), np.stack([U, V, 0 * U], -1))
    rod((X(a - 4), Y0 + .022, Z(t - 6)), (X(b + 4), Y0 + .022, Z(t - 6)), .0100, br, seg=16); q = P.brass('cord_gold', '#c8963a', .55); r = random.Random(3)
    for i in range(30): x = X(a) + wide * (i + .5) / 30 * .99 + .01; tube([(x + .003 * math.sin(i), Y0 + .022 + .018 * math.cos(c), Z(t - 5) + .018 * math.sin(c)) for c in np.linspace(0, 6.283, 21)[:-1]], .0028, br, closed=True, seg=7)
    for i in range(720): x = X(a) + wide * (i + .5) / 720; y = float(np.interp((x - X(a)) / wide, U[0], hang[-1])) + Y0 + .028; z = Z(LOW); l = .046 + r.uniform(-.003, .003); tube([(x, y, z + .004), (x + r.uniform(-.002, .002), y - .002, z - l * .5), (x + r.uniform(-.004, .004), y, z - l)], [.0021, .0021, .0026], q, seg=5)
    rod((X(a), Y0 + .018, Z(LOW) + .001), (X(b), Y0 + .018, Z(LOW) + .001), .0042, q, seg=8)


def brocade(wide, tall):
    """Crimson silk and cotton: a small bud woven tone in tone, and round the edge a border of gold thread: two bands with a row of coins between them."""
    m = bpy.data.materials.new('hanging'); m.use_nodes = True; n = P.Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); M = n.math; u, v, _ = n.xyz(n.node('Attribute', 0, dict(attribute_name='col'))); x, y = M('MULTIPLY', u, wide), M('MULTIPLY', v, tall)
    e = M('MINIMUM', M('MINIMUM', x, M('SUBTRACT', wide, x)), M('SUBTRACT', tall, y)); band = lambda a, w: n.step(w + .0010, w - .0010, M('ABSOLUTE', M('SUBTRACT', e, a))); side = M('LESS_THAN', M('MINIMUM', x, M('SUBTRACT', wide, x)), M('SUBTRACT', tall, y)); along = M('ADD', M('MULTIPLY', y, side), M('MULTIPLY', x, M('SUBTRACT', 1., side)))
    D = .0235; w_ = M('MULTIPLY', M('SUBTRACT', M('FRACT', M('DIVIDE', along, D)), .5), D); r_ = M('SQRT', M('ADD', M('POWER', w_, 2.), M('POWER', M('SUBTRACT', e, .0330), 2.))); coin = M('MULTIPLY', n.step(.0088, .0078, r_), n.step(.0030, .0040, r_)); inb = n.step(.0590, .0580, e); gold = M('MAXIMUM', M('MAXIMUM', band(.010, .0055), band(.054, .0040)), M('MAXIMUM', coin, M('MAXIMUM', band(.0195, .0012), band(.0465, .0012))))
    G = .052; row = M('FLOOR', M('DIVIDE', y, G)); fx = M('SUBTRACT', M('FRACT', M('ADD', M('DIVIDE', x, G), M('MULTIPLY', M('MODULO', row, 2.), .5))), .5); fy = M('SUBTRACT', M('FRACT', M('DIVIDE', y, G)), .5); bud = n.step(.21, .17, M('SQRT', M('ADD', M('POWER', M('DIVIDE', fx, M('ADD', .62, M('MULTIPLY', fy, .9))), 2.), M('POWER', M('MULTIPLY', fy, .72), 2.)))); bud = M('MULTIPLY', bud, M('SUBTRACT', 1., inb))
    th = M('MAXIMUM', n.noise(n.comb(M('MULTIPLY', x, 60.), M('MULTIPLY', y, 700.), 0.), 1., 3, .65), n.noise(n.comb(M('MULTIPLY', x, 700.), M('MULTIPLY', y, 60.), 4.), 1., 3, .65)); cl = n.noise(n.comb(x, y, 0.), 3., 5, .6)
    c = n.mix(n.step(.35, .75, cl), '#5c0d15', '#701219'); c = n.mix(M('MULTIPLY', bud, .75), c, '#8f2527'); c = n.mix(inb, c, '#35070b'); c = n.mix(gold, c, '#cf9a3c'); c = n.vec('SCALE', c, k=M('ADD', .66, M('MULTIPLY', th, .5))); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], n.math('SUBTRACT', .74, M('MULTIPLY', gold, .34))); n.put(b.inputs['Metallic'], M('MULTIPLY', gold, .6)); b.inputs['Sheen Weight'].default_value = .25
    q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .0010; q.inputs['Strength'].default_value = .8; n.put(q.inputs['Height'], M('ADD', th, M('MAXIMUM', gold, bud))); n.L.new(q.outputs[0], b.inputs['Normal']); return m


def paper():
    """Handmade paper of rags: warm, uneven, long fibres in it, browner towards its edges; the two red margin lines of an account book. Calm in the middle, for letters stand on it."""
    x0, y0, x1, y1 = SHEET; m = bpy.data.materials.new('sheet'); m.use_nodes = True; n = P.Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); M = n.math; u, v, _ = n.xyz(n.node('Attribute', 0, dict(attribute_name='col'))); W_, H_ = x1 - x0, y1 - y0; x, y = M('MULTIPLY', u, W_), M('MULTIPLY', v, H_)
    p = n.comb(x, y, 0.); cloud = n.noise(p, .006, 6, .6); fine = n.noise(p, .35, 4, .7); e = M('MINIMUM', M('MINIMUM', x, M('SUBTRACT', W_, x)), M('MINIMUM', y, M('SUBTRACT', H_, y))); fib = n.noise(n.comb(M('MULTIPLY', x, .02), M('MULTIPLY', y, .5), 2.), 1., 5, .6, 1.5)
    c = n.mix(n.step(.32, .72, cloud), '#dfc797', '#e8d2a5'); c = n.mix(M('MULTIPLY', n.step(.56, .70, fib), .22), c, '#b48e58'); c = n.mix(M('MULTIPLY', n.step(.60, .75, fine), .25), c, '#c29f69'); c = n.mix(M('MULTIPLY', n.step(70., 0., M('ADD', e, M('MULTIPLY', cloud, 34.))), .62), c, '#a4763f'); c = n.mix(M('MULTIPLY', n.step(20., 4., M('ADD', e, M('MULTIPLY', fine, 10.))), .5), c, '#6d4420')
    side = M('MINIMUM', x, M('SUBTRACT', W_, x)); ln = lambda a, w: n.step(w + .5, w - .5, M('ABSOLUTE', M('SUBTRACT', M('ADD', side, M('MULTIPLY', fib, 1.2)), a))); c = n.mix(M('MULTIPLY', M('MAXIMUM', ln(33., 1.1), ln(39., .7)), .62), c, '#9b2a1c')
    n.put(b.inputs['Base Color'], c); b.inputs['Roughness'].default_value = .88; b.inputs['Sheen Weight'].default_value = .1; q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .0011; q.inputs['Strength'].default_value = .55; n.put(q.inputs['Height'], M('ADD', M('MULTIPLY', fine, .6), M('ADD', fib, cloud))); n.L.new(q.outputs[0], b.inputs['Normal']); return m


def scroll(w, br):
    x0, y0, x1, y1 = SHEET; y = Y0 - .055; g = np.random.default_rng(5); U, V = np.meshgrid(np.linspace(0, 1, 620), np.linspace(0, 1, 300)); wide, tall = X(x1, y) - X(x0, y), Z(y0, y) - Z(y1, y); m = paper()
    edge = lambda k: nd.gaussian_filter1d(g.normal(0, 1, 300), 1.2) * .0011 + nd.gaussian_filter1d(g.normal(0, 1, 300), 9) * .0050 * k; l, r = edge(1)[:, None], edge(1)[:, None]      # the edges as the mould left them
    wave = .0045 * np.sin(U * 9 + 1) * V * (1 - V) * 4 + .0060 * np.sin(V * 5.2 + U * 2.2) * np.sin(V * math.pi) + .010 * np.exp(-((V - .5) / .5) ** 2) * (np.exp(-U * 26) + np.exp(-(1 - U) * 26))
    P.surface(X(x0, y) + l * (1 - U) ** 8 + U * wide + r * U ** 8, y - .006 - wave, Z(y0, y) - V * tall, m, np.stack([U, V, 0 * U], -1), keep=None)
    for row, rad, roll in ((y0 - 4, .0135, .0175), (y1 + 9, .0150, .0330)):      # above it is nailed round a rod, below the rest of it is rolled up
        T, A = np.meshgrid(np.linspace(0, 1, 420), np.linspace(0, 2 * math.pi * (1 if roll < .02 else 2.3), 120)); q = roll * (1 - .05 * A / 6.28) + .0009 * np.sin(T * 14 + A); P.surface(X(x0, y) + T * wide, y + .004 - q * np.cos(A), Z(row, y) + q * np.sin(A), m, np.stack([T, .015 + 0 * T if roll < .02 else .97 + 0 * T, 0 * T], -1))
        a, b_ = X(x0, y) - .050, X(x1, y) + .050; rod((a, y + .004, Z(row, y)), (b_, y + .004, Z(row, y)), rad * .92, w, seg=20)
        for e, x in ((-1, a), (1, b_)):
            j = joint(None, (x, y + .004, Z(row, y))); j.rotation_euler = (0, R(90) * e, 0); k = rad / .0135
            loft([(-.012, .016 * k, .016 * k), (0, .019 * k, .019 * k), (.007, .012 * k, .012 * k), (.018, .021 * k, .021 * k), (.032, .022 * k, .022 * k), (.044, .012 * k, .012 * k), (.050, .006 * k, .006 * k), (.057, .0005, .0005)], br, j, seg=32)
    for px in (x0 + 74, x1 - 74):      # two chains from the beam carry it
        r0, r1 = TOP + 70, y0 - 12; k = max(2, round((r1 - r0) / 10.)); p = (r1 - r0) / k
        for i in range(k): c = Vector((X(px, y - .008), y - .008, Z(r0 + (i + .5) * p, y - .008))); tube([c + (Vector((math.cos(a) * .0085, 0, math.sin(a) * p * .72 * M_)) if i % 2 else Vector((math.cos(a) * .002, math.cos(a) * .0085, math.sin(a) * p * .72 * M_))) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], .0028, br, closed=True, seg=8)
        tube([(X(px, y - .008) + .002, y + .004 + .024 * math.cos(a), Z(y0 - 4, y) + .024 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .0042, br, closed=True, seg=8)


def marigolds():
    """Swags of marigolds with a mango leaf here and there, under the beam on both sides of the title."""
    r = random.Random(11); cols = [P.simple('mari%d' % i, c, .8) for i, c in enumerate(('#e07a10', '#d4590c', '#eda31c'))]; leaf = P.simple('mango', '#2f4a1c', .55); me = []
    for m in cols:      # one flower head of each colour: ruffled petals in four rings
        V, F_ = [], []
        for ring in range(5):
            n = 14 - ring * 2; rr = .0165 * (1 - ring * .19); h = .0035 * ring + .002
            for i in range(n): a = 2 * math.pi * (i + ring * .37 + r.uniform(-.15, .15)) / n; t = math.pi / n * 1.25; k = len(V); q = rr * r.uniform(.9, 1.1); V += [(0, 0, h * .6), (q * .75 * math.cos(a - t), q * .75 * math.sin(a - t), h + .003), (q * math.cos(a), q * math.sin(a), h + .0005), (q * .75 * math.cos(a + t), q * .75 * math.sin(a + t), h + .003)]; F_.append((k, k + 1, k + 2, k + 3))
        o = mesh(V, F_, m); o.location = (0, -50, 0); me.append(o.data)
    def head(x, y, z, s=1.):
        for turn in (0, 1): o = bpy.data.objects.new('mari', me[0 if r.random() < .5 else r.randrange(3)]); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.scale = [s * r.uniform(.92, 1.12)] * 3; o.rotation_euler = (R(90 + r.uniform(-35, 35)) + turn * math.pi, r.uniform(-.5, .5), r.uniform(0, 6.28))
    y = Y0 - .125
    for a, b in ((LEFT + 6, 266), (266, 432), (432, 598), (1322, 1488), (1488, 1654), (1654, RIGHT - 6)):
        n = 21; 
        for i in range(n): t = i / (n - 1); sag = 58 * (1 - (2 * t - 1) ** 2); head(X(a + (b - a) * t, y), y + r.uniform(-.006, .006), Z(TOP + 58 + sag, y))
    for px in (LEFT + 6, 266, 432, 598, 1322, 1488, 1654, RIGHT - 6):
        for i in range(6 if 200 < px < 1700 else 8): head(X(px, y), y - .012, Z(TOP + 56 + i * 10.5, y), .95)
        for e in (-1, 0, 1): z = Z(TOP + 56 + (6 if 200 < px < 1700 else 8) * 10.5, y); x = X(px, y); L = .075; d = Vector((e * .42, 0, -1)).normalized(); q = Vector((-d.z, 0, d.x)); mesh([Vector((x, y - .01, z)) + d * L * t + q * w_ * .013 + Vector((0, -.006 * abs(w_) , 0)) for t, w_ in ((0, 0), (.3, -1), (.3, 0), (.3, 1), (.65, -.8), (.65, 0), (.65, .8), (1, 0))], [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 5), (5, 7, 6)], leaf)


def lit(mood):
    s = bpy.context.scene; won = mood == 'won'
    q = bpy.data.worlds.new('q'); s.world = q; q.use_nodes = True; n = P.Nodes(q.node_tree); g = next(k for k in n.N if k.type == 'BACKGROUND'); v = n.node('TexCoord', 0); _, y, z = n.xyz(v); c = n.mix(n.step(-.35, .75, z), '#4a3322' if won else '#0f0d14', '#cfae8a' if won else '#39465f'); n.put(g.inputs[0], c); g.inputs[1].default_value = .55 if won else .8
    for at, to, size, e, col in (((-3.6, .2, 4.2), (.2, 3.9, 1.3), 1.0, 230, '#ffd29a'), ((3.4, .3, 2.6), (.4, 3.9, 1.4), 2.4, 60, '#c9cfe0'), ((0., .8, .2), (0, 3.9, 1.2), 3., 26, '#ffb877')) if won else (((3.8, .3, 4.0), (0, 3.9, 1.5), 2.6, 250, '#a3aecb'), ((-2.35, 2.2, 1.35), (-1.2, 3.9, 1.5), .9, 24, '#ffb070'), ((0., .5, 1.4), (0, 3.9, 1.3), 3.2, 90, '#a9a7b4')):
        l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = e, size, P.lin(col); o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False


def sheet(mood):
    P.grand(P.W, P.H, int(os.environ.get('SAMPLES', 24)), exposure=0, clear=True); s = bpy.context.scene; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; P.eye((0, 0, 1.75), 960 / F, 432 / 1240, P.W, P.H)
    w, br, gilt = wood(), P.brass('menu_brass', '#c8923e', .26), P.brass('menu_gilt', '#d9a441', .30); pillar(LEFT, w, br); pillar(RIGHT, w, br); lintel(w, gilt); cloth(br); scroll(w, br)
    if mood == 'won': marigolds()
    lit(mood); P.snap(os.path.join(P.OUT, 'account_%s.png' % mood))


# ---------------------------------------------------------------- tokens
GOLD, STEEL, RED, SKIN, CLAY, STONE, WOOD, LEAF, WHITE, FIRE, BLUE, DARK = '#f0b83c', '#c3ccd2', '#c8301e', '#b06a3a', '#d9743a', '#d8c8a4', '#9a5526', '#e9d49a', '#f2ead8', '#ffb01e', '#3f86b8', '#5a3018'
def draw(s, k):
    """Small painted things without a ground, light and in colours of their own like the four goods (assets/ui/g_*.webp)."""
    c = 75; pen = [GOLD]
    def lay(M, h, r, z=0.): s.lay(M, h, r, z, pen[0])
    def ink(col): pen[0] = col
    L = lambda pts, w, h=7, r=4, z=0., tp=0.: lay(s.line(pts, w, 0, tp), h, r, z); q = lambda a, b, d, e, h=7, r=4, z=0., rr=0.: lay(s.rect(a, b, d, e, rr), h, r, z); po = lambda pts, h=7, r=5, z=0., sub=0: lay(s.poly(pts, sub), h, r, z); disc = lambda x, y, r, ry=None, h=8, e=5, z=0.: lay(s.disc(x, y, r, ry), h, e, z)
    def man(x, y, k_=1., coat=RED, turban=GOLD, z=0.):      # a head in a turban above two shoulders
        ink(coat); po([(x - 25 * k_, y + 42 * k_), (x - 22 * k_, y + 19 * k_), (x - 9 * k_, y + 11 * k_), (x + 9 * k_, y + 11 * k_), (x + 22 * k_, y + 19 * k_), (x + 25 * k_, y + 42 * k_)], 8, 8, z); ink(SKIN); disc(x, y, 12 * k_, 14 * k_, 10, 9, z + 2); ink(turban); disc(x, y - 10 * k_, 18 * k_, 10 * k_, 11, 8, z + 5); disc(x + 9 * k_, y - 18 * k_, 7 * k_, None, 8, 5, z + 6)
    def house(x0, y0, w, h, whole=True):
        ink(STONE)
        if whole: q(x0, y0, x0 + w, y0 + h, 7, 5); [q(x0 + i * w / 5, y0 - 13, x0 + i * w / 5 + w / 5 - 6, y0 + 2, 7, 3) for i in range(5)]; ink(CLAY); q(x0 - 3, y0 + 8, x0 + w + 3, y0 + 17, 9, 4)
        else: po([(x0, y0 + h), (x0, y0 + 2), (x0 + w * .22, y0 - 4), (x0 + w * .30, y0 + 16), (x0 + w * .44, y0 + 12), (x0 + w * .55, y0 + 34), (x0 + w * .74, y0 + 30), (x0 + w * .86, y0 + 46), (x0 + w, y0 + h)], 7, 5)
        ink(DARK); lay(s.poly([(c - 14, y0 + h + 1), (c - 14, y0 + h - 25), (c - 8, y0 + h - 36), (c, y0 + h - 43), (c + 8, y0 + h - 36), (c + 14, y0 + h - 25), (c + 14, y0 + h + 1)]), 1, 2, 8)
    if k == 'people': man(42, 62, .95, '#4f9a4a', WHITE); man(108, 62, .95, BLUE, WHITE); man(75, 74, 1.25, '#e08a2a', RED, 12)
    elif k == 'army': ink(WOOD); L([(116, 34), (116, 142)], 7, 6, 3); ink(STEEL); po([(116, 4), (127, 24), (116, 40), (105, 24)], 9, 6, 4); ink(RED); disc(62, 82, 52, None, 12, 30, 2); ink(GOLD); lay(s.disc(62, 82, 52) & ~s.disc(62, 82, 45), 5, 3, 11); [disc(62 + 28 * math.cos(a), 82 + 28 * math.sin(a), 6.5, None, 7, 4, 13) for a in (.785, 2.356, 3.927, 5.498)]; disc(62, 82, 10, None, 9, 6, 14)
    elif k == 'trained': man(56, 62, 1.7); ink('#58a843'); L([(122, 128), (122, 66)], 15, 8, 5, 2); po([(122, 28), (146, 70), (98, 70)], 9, 6, 3)
    elif k == 'lost': ink('#8d7a55'); po([(4, 136), (32, 122), (76, 128), (118, 120), (146, 136)], 6, 6); ink(WOOD); L([(18, 130), (104, 48)], 8, 7, 4); ink(GOLD); disc(107, 45, 8, None, 9, 5, 5); ink(RED); po([(100, 52), (138, 62), (144, 92), (128, 116), (112, 104), (92, 116), (62, 90)], 8, 8, 3, 3)      # a banner that lies on the ground
    elif k == 'beat':      # two crossed swords
        for m in (1, -1): X = lambda x: c + m * (x - c); ink(STEEL); po([(X(38), 112), (X(28), 100), (X(80), 50), (X(112), 18), (X(134), 8), (X(126), 32), (X(94), 66)], 9, 6, 2 + 3 * (m > 0)); ink(GOLD); po([(X(18), 92), (X(27), 84), (X(56), 114), (X(47), 123)], 10, 5, 6); L([(X(33), 107), (X(12), 128)], 11, 9, 5, 5); disc(X(10), 131, 10, None, 11, 6, 7)
    elif k == 'raised': house(18, 40, 114, 96)
    elif k == 'gone': house(18, 40, 114, 96, False); ink('#a08a64'); [disc(x, y, r, None, 8, 6, 9) for x, y, r in ((22, 132, 13), (46, 138, 9), (112, 131, 14), (134, 137, 10), (98, 139, 8))]
    elif k == 'razed': house(14, 48, 104, 88, False); ink('#e8481c'); po([(92, 132), (66, 98), (80, 62), (74, 22), (104, 48), (112, 74), (128, 56), (140, 98), (122, 132)], 12, 10, 8, 5); ink(FIRE); po([(98, 130), (84, 106), (96, 74), (108, 92), (120, 86), (124, 110), (114, 130)], 9, 8, 15, 5)
    elif k == 'learned': [(ink(LEAF), q(8, 22 + i * 27, 142, 44 + i * 27, 8, 5, 0, 5), ink('#7a4a22'), q(24, 29 + i * 27, 62, 32 + i * 27, 1, 1, 8), q(24, 35 + i * 27, 56, 38 + i * 27, 1, 1, 8), q(88, 29 + i * 27, 128, 32 + i * 27, 1, 1, 8), q(88, 35 + i * 27, 120, 38 + i * 27, 1, 1, 8)) for i in range(4)]; ink(RED); L([(75, 10), (75, 138)], 9, 7, 6, 7)      # written palm leaves on a string
    elif k == 'age': [(ink((CLAY, STONE, CLAY, STONE)[i]), q(6 + i * 26, 114 - i * 26, 144, 139 - i * 26, 7 + i, 5, 0)) for i in range(4)]; ink(RED); po([(116, 4), (142, 12), (116, 22)], 7, 4, 4); ink(WOOD); L([(114, 2), (114, 38)], 5, 6, 4)
    elif k == 'time': ink(BLUE); po([(75, 4), (92, 34), (88, 50), (75, 56), (62, 50), (58, 34)], 9, 9, 0, 5); ink(GOLD); po([(18, 74), (132, 74), (124, 108), (100, 134), (50, 134), (26, 108)], 12, 16); q(8, 66, 142, 80, 12, 5, 2, 5)      # the bowl that sinks when the hour is full, and a drop
    elif k == 'leader': man(75, 72, 1.75); ink(STEEL); po([(75, 40), (64, 20), (77, 0), (90, 18)], 9, 5, 20)
TOKENS = ['people', 'army', 'trained', 'lost', 'beat', 'raised', 'gone', 'razed', 'learned', 'age', 'time', 'leader']


def tokens(names):
    for k in names:
        P.grand(144, 144, int(os.environ.get('SAMPLES', 48)), exposure=0, clear=True); s = bpy.context.scene; d = Slab(150, 150, seed=5, z=0.); d.H = np.zeros_like(d.H); draw(d, k); on = d.H > .7; d.H = nd.gaussian_filter(d.H, .6); U = .01
        P.surface((d.x - 75) * U, -(d.H * 1.1 + .4) * U, (75 - d.y) * U, mat('#ffffff', .42, vcol=True), d.C, keep=nd.binary_dilation(on, iterations=1))
        c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 1.5; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = (0, -5, 0); o.rotation_euler = (R(90), 0, 0)
        for rot, e, col, a in (((-1., -1.1, 1.5), 3.4, '#ffdcae', 8), ((1.4, -.8, .2), .7, '#b8c4e0', 30)): l = bpy.data.lights.new('key', 'SUN'); l.energy, l.color, l.angle = e, P.lin(col), R(a); o = bpy.data.objects.new('key', l); s.collection.objects.link(o); o.rotation_euler = Vector(rot).to_track_quat('Z', 'Y').to_euler()
        q = bpy.data.worlds.new('q'); s.world = q; q.use_nodes = True; n = P.Nodes(q.node_tree); b = next(g_ for g_ in n.N if g_.type == 'BACKGROUND'); _, y, z = n.xyz(n.node('TexCoord', 0)); n.put(b.inputs[0], n.mix(n.step(-.3, .6, z), '#3a2414', '#ffe2b8')); b.inputs[1].default_value = .8
        P.snap(os.path.join(P.OUT, 'token_%s.png' % k))


if __name__ == '__main__':
    n, _, p = WHAT.partition(':'); tokens(p.split(',') if p else TOKENS) if n == 'tokens' else sheet(n)
