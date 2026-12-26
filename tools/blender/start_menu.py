"""The menu of the start screen as one piece of furniture that stands in the pavilion: two slender turned pillars of dark wood with a carved lintel, a hanging of crimson cloth with a woven gold border between them,
two hide shields with a sabre behind each, and plain boards that hang from one another by short chains. Part 'menu' of pavilion.py. Places are given in picture points of 1920 x 1080 (px, row) and laid at the distance Y0.
"""
import math, random
import numpy as np, bpy
from mathutils import Vector, Matrix
import sys; P = sys.modules.get('pavilion') or sys.modules['__main__']
from core import mesh, rod, tube, ball, loft, joint
from relief import Slab
from hall import drip, dress, chisel
import ui_kit
R = math.radians; Y0 = 3.90; F = 1371.43; M_ = Y0 / F          # metres of one picture point at that distance
X = lambda px, y=None: (px - 960) * (y or Y0) / F          # y: for what hangs nearer to the eye than the cloth, so that it still falls on its place in the picture
Z = lambda row, y=None: 1.75 - (row - 432) * (y or Y0) / F
LEFT, RIGHT, TOP = 54, 462, 36                     # middle of the two pillars, top of the lintel
SHIELDS = ((167, 377, 'fort'), (349, 377, 'elephant')); RAD = 79
LABELS = [(98, 469, 236, 502), (280, 469, 418, 502)]
BOARDS = [(122, 522 + i * 49, 394, 562 + i * 49) for i in range(4)] + [(122, 718, 252, 756), (264, 718, 394, 756)]


SAMPLES = [(122, 522, 394, 557), (122, 580, 252, 613), (264, 580, 402, 613)]      # long board, half board, name board of a shield


def wood():
    """Rosewood, oiled for a hundred years: dark, the grain along the piece, a dull shine."""
    m = bpy.data.materials.new('rosewood'); m.use_nodes = True; n = P.Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); p = n.node('NewGeometry', 0); g = n.noise(n.vec('MULTIPLY', p, (60., 60., 3.)), 1., 7, .65, .6); f = n.noise(p, 7., 4); geo = n.N.new('ShaderNodeNewGeometry')
    c = n.mix(n.step(.35, .70, g), '#24100a', '#6a3018'); c = n.mix(n.math('MULTIPLY', n.step(.50, .43, geo.outputs['Pointiness']), .8), c, '#0c0503'); c = n.mix(n.math('MULTIPLY', n.step(.53, .60, geo.outputs['Pointiness']), .45), c, '#a5633a'); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], n.math('ADD', .30, n.math('MULTIPLY', f, .28)))
    q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .0012; q.inputs['Strength'].default_value = .5; n.put(q.inputs['Height'], g); n.L.new(q.outputs[0], b.inputs['Normal']); return m


def hide():
    """Rhinoceros-brown hide, scraped, pressed and varnished: nearly black, with a warm shine."""
    m = bpy.data.materials.new('dhal'); m.use_nodes = True; n = P.Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); p = n.node('TexCoord', 3); f, g = n.noise(p, 9., 6, .62), n.noise(p, 60., 4); v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=p, Scale=150.)
    n.put(b.inputs['Base Color'], n.mix(n.step(.40, .68, f), '#1c0f0b', '#4d2415')); n.put(b.inputs['Roughness'], n.math('ADD', .24, n.math('MULTIPLY', g, .28))); b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .18
    q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .0008; q.inputs['Strength'].default_value = .7; n.put(q.inputs['Height'], n.math('ADD', n.step(0., .12, v), n.math('MULTIPLY', g, .8))); n.L.new(q.outputs[0], b.inputs['Normal']); return m


def pillar(px, w, br):
    x = X(px); H = Z(TOP + 34); r = .040
    prof = [(0, 2.0), (.05, 2.0), (.06, 1.7), (.10, 1.75), (.13, 1.2), (.17, 1.55), (.27, 1.75), (.36, 1.35), (.41, .95), (.43, 1.25), (.455, .95)]
    top = [(H - .50, .92), (H - .47, 1.2), (H - .445, .92), (H - .40, 1.0), (H - .34, 1.38), (H - .27, 1.12), (H - .235, .85), (H - .21, 1.2), (H - .19, .98), (H - .12, 1.25), (H - .06, 1.7), (H - .03, 1.85), (H, 1.85)]
    loft([(z, r * k, r * k) for z, k in prof] + [(.50, r * .98, r * .98), (H * .5, r * 1.0, r * 1.0), (H - .54, r * .90, r * .90)] + [(z, r * k, r * k) for z, k in top], w, None, (x, Y0, 0), seg=64, sub=4)
    for i in range(12): a = i * math.pi / 6; rod((x + r * .97 * math.cos(a), Y0 + r * .97 * math.sin(a), .54), (x + r * .90 * math.cos(a), Y0 + r * .90 * math.sin(a), H - .58), .0085, w, seg=8)      # reeds of the shaft
    for z, k in ((.475, 1.12), (H - .52, 1.06), (H * .33, 1.24), (H * .335 + .055, 1.24), (H - .155, 1.3), (.115, 1.6)): loft([(-.011, r * k, r * k), (-.006, r * k + .004, r * k + .004), (.006, r * k + .004, r * k + .004), (.011, r * k, r * k)], br, None, (x, Y0, z), seg=48)
    for i in range(16): a = i * math.pi / 8; ball(.0075, br, None, (x + r * 1.27 * math.cos(a), Y0 + r * 1.27 * math.sin(a), H * .335 + .024), seg=10)
    loft([(0, .030, .030), (.012, .034, .034), (.022, .016, .016), (.045, .030, .030), (.070, .026, .026), (.090, .006, .006), (.098, .008, .008), (.106, .001, .001)], br, None, (x, Y0, Z(TOP) + .01), seg=32)


def relief_on(s, x0, row0, k, y, m, up=1., keep=None, col=None):
    """A slab from relief.py hung upright: k picture points for one of the slab; y: distance of its ground."""
    return P.surface(X(x0 + s.x * k, y), y - s.H * k * M_ * up, Z(row0 + s.y * k, y), m, np.clip(s.C * s.expo * 1.5, 0, 1) if col is None else np.broadcast_to(np.array(P.lin(col), float), s.C.shape), keep=s.A if keep is None else keep)


def lintel(w, gilt):
    a, b = LEFT - 34, RIGHT + 34; L = b - a; mid = (X(a) + X(b)) / 2; o = P.box(L * M_, .15, 46 * M_, (mid, Y0, Z(TOP + 23)), w); q = o.modifiers.new('b', 'BEVEL'); q.width = .006; q.segments = 3
    for row, h, d in ((TOP + 1, 9, .20), (TOP + 41, 8, .185)): o = P.box((L + 10) * M_, d, h * M_, (mid, Y0, Z(row + h / 2)), w); q = o.modifiers.new('b', 'BEVEL'); q.width = .008; q.segments = 4
    s = Slab(L * 2, 56, seed=8, z=0.); G = np.zeros(s.A.shape, bool); y = s.y      # a creeper that runs from both ends to the middle, cut into the wood and gilt
    for sd in (-1, 1):
        pts = [(L + sd * (12 + t * (L - 34)), 28 + 11 * math.sin(t * 6 * math.pi)) for t in np.linspace(0, 1, 60)]; v = s.line(pts, 4.5, 0); s.lay(v, 4, 2.2, 0)
        for i in range(12):
            t = (i + .5) / 12; x_ = L + sd * (12 + t * (L - 34)); y_ = 28 + 11 * math.sin(t * 6 * math.pi); e = 1 if i % 2 else -1; s.leafy(x_, y_, (90 if sd > 0 else 90) * e + -sd * e * 38, 23, 13, 6, 0, 2 * e); s.leafy(x_, y_, -90 * e + sd * e * 50, 15, 9, 5, 0, -2 * e)
    G = s.H > .6; relief_on(s, a, TOP + 10, .5, Y0 - .0765, gilt, 1., nd_grow(G))
    d = Slab(L * 2, 44, seed=9, z=-30.); drip(d, 2, 42, 26, 0); relief_on(d, a, TOP + 48, .5, Y0 - .062, w, 1., d.H > -20)
    n = int(L / 9)
    for i in range(n + 1): ball(.0085, gilt, None, (X(a + 4 + i * (L - 8) / n), Y0 - .094, Z(TOP + 45)), seg=12)


def nd_grow(M): from scipy import ndimage as nd; return nd.binary_dilation(M, iterations=1)


def cloth(br):
    a, b, t, u = LEFT + 15, RIGHT - 15, TOP + 66, 806; wide, tall = (b - a) * M_, (u - t) * M_; nu, nv = 260, 420; U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); g = np.random.default_rng(4)
    ph = U * 2 * math.pi; hang = .0150 * (np.sin(ph * 5.5 + .6 * np.sin(V * 2.2)) + .5 * np.sin(ph * 9 + 1.3 + V)) * (.45 + .55 * V) + .008 * np.sin(ph * 1.2 + 2.) * V; sag = .008 * np.abs(np.sin(ph * 4.5)) * np.exp(-V * 30)
    m = brocade(wide, tall); P.surface(X(a) + U * wide + .003 * np.sin(V * 9), Y0 + .012 + hang, Z(t) - V * tall - sag, m, np.stack([U, V, 0 * U], -1))
    rod((X(a - 4), Y0 + .004, Z(t - 6)), (X(b + 4), Y0 + .004, Z(t - 6)), .0095, br, seg=16); q = P.brass('cord_gold', '#c8963a', .55)
    for i in range(10): x = X(a) + wide * (i + .5) / 10 * .98 + .01; tube([(x + .003 * math.sin(i), Y0 + .004 + .017 * math.cos(c), Z(t - 5) + .017 * math.sin(c)) for c in np.linspace(0, 6.283, 21)[:-1]], .0028, br, closed=True, seg=7)
    r = random.Random(3); yb = lambda x: float(np.interp((x - X(a)) / wide, U[0], hang[-1])) + Y0 + .010      # fringe of twisted gold thread
    for i in range(190): x = X(a) + wide * (i + .5) / 190; y = yb(x); z = Z(u); l = .042 + r.uniform(-.003, .003); tube([(x, y, z + .004), (x + r.uniform(-.002, .002), y - .002, z - l * .5), (x + r.uniform(-.004, .004), y, z - l)], [.0021, .0021, .0026], q, seg=5)
    rod((X(a), Y0, Z(u) + .001), (X(b), Y0, Z(u) + .001), .0042, q, seg=8)


def brocade(wide, tall):
    """Crimson silk and cotton: a small bud woven tone in tone in staggered rows, and round the edge a border of gold thread: two bands with a row of coins between them."""
    m = bpy.data.materials.new('hanging'); m.use_nodes = True; n = P.Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); M = n.math; u, v, _ = n.xyz(n.node('Attribute', 0, dict(attribute_name='col'))); x, y = M('MULTIPLY', u, wide), M('MULTIPLY', v, tall)
    e = M('MINIMUM', M('MINIMUM', x, M('SUBTRACT', wide, x)), M('SUBTRACT', tall, y)); band = lambda a, w: n.step(w + .0010, w - .0010, M('ABSOLUTE', M('SUBTRACT', e, a))); side = M('LESS_THAN', M('MINIMUM', x, M('SUBTRACT', wide, x)), M('SUBTRACT', tall, y)); along = M('ADD', M('MULTIPLY', y, side), M('MULTIPLY', x, M('SUBTRACT', 1., side)))
    D = .0235; w_ = M('MULTIPLY', M('SUBTRACT', M('FRACT', M('DIVIDE', along, D)), .5), D); r_ = M('SQRT', M('ADD', M('POWER', w_, 2.), M('POWER', M('SUBTRACT', e, .0330), 2.))); coin = M('MULTIPLY', n.step(.0088, .0078, r_), n.step(.0030, .0040, r_)); inb = n.step(.0590, .0580, e); gold = M('MAXIMUM', M('MAXIMUM', band(.010, .0055), band(.054, .0040)), M('MAXIMUM', coin, M('MAXIMUM', band(.0195, .0012), band(.0465, .0012))))
    G = .052; row = M('FLOOR', M('DIVIDE', y, G)); fx = M('SUBTRACT', M('FRACT', M('ADD', M('DIVIDE', x, G), M('MULTIPLY', M('MODULO', row, 2.), .5))), .5); fy = M('SUBTRACT', M('FRACT', M('DIVIDE', y, G)), .5); bud = n.step(.21, .17, M('SQRT', M('ADD', M('POWER', M('DIVIDE', fx, M('ADD', .62, M('MULTIPLY', fy, .9))), 2.), M('POWER', M('MULTIPLY', fy, .72), 2.)))); bud = M('MULTIPLY', bud, M('SUBTRACT', 1., inb))
    th = M('MAXIMUM', n.noise(n.comb(M('MULTIPLY', x, 60.), M('MULTIPLY', y, 700.), 0.), 1., 3, .65), n.noise(n.comb(M('MULTIPLY', x, 700.), M('MULTIPLY', y, 60.), 4.), 1., 3, .65)); cl = n.noise(n.comb(x, y, 0.), 3., 5, .6)
    c = n.mix(n.step(.35, .75, cl), '#5c0d15', '#701219'); c = n.mix(M('MULTIPLY', bud, .75), c, '#8f2527'); c = n.mix(inb, c, '#35070b'); c = n.mix(gold, c, '#cf9a3c'); c = n.vec('SCALE', c, k=M('ADD', .66, M('MULTIPLY', th, .5))); n.put(b.inputs['Base Color'], c); n.put(b.inputs['Roughness'], n.math('SUBTRACT', .74, M('MULTIPLY', gold, .34))); n.put(b.inputs['Metallic'], M('MULTIPLY', gold, .6)); b.inputs['Sheen Weight'].default_value = .25
    q = n.N.new('ShaderNodeBump'); q.inputs['Distance'].default_value = .0010; q.inputs['Strength'].default_value = .8; n.put(q.inputs['Height'], M('ADD', th, M('MAXIMUM', gold, bud))); n.L.new(q.outputs[0], b.inputs['Normal']); return m


def fort_(s, c, k):
    """A hill fort of ours: a high gate with a cusped arch between two round bastions, on each an open kiosk with a low dome, battlements like leaves, the rock below."""
    P_ = lambda pts: [(c + a * k, c + b * k) for a, b in pts]; q = lambda *a: s.rect(c + a[0] * k, c + a[1] * k, c + a[2] * k, c + a[3] * k); leaf = lambda x, y, w, h: s.poly(P_([(x - w, y), (x - w, y - h * .5), (x - w * .5, y - h * .85), (x, y - h), (x + w * .5, y - h * .85), (x + w, y - h * .5), (x + w, y)]), 0)
    s.lay(q(-56, 6, 56, 38), 6, 4 * k, 0); [s.lay(leaf(-52 + i * 8.6, 7, 3.4, 9), 6, 2.4 * k, 0) for i in range(13)]
    s.lay(q(-20, -16, 20, 40), 10, 5 * k, 0); [s.lay(leaf(-16 + i * 8, -15, 3.3, 10), 10, 2.4 * k, 0) for i in range(5)]; s.lay(q(-21, -14, 21, -10), 12, 2 * k, 0)
    for e in (-1, 1):
        x = e * 33; s.lay(s.poly(P_([(x - 12, 40), (x - 10, -12), (x + 10, -12), (x + 12, 40)]), 0), 12, 11 * k, 0); s.lay(q(x - 13, -16, x + 13, -11), 13, 2.4 * k, 0)
        for u in (-8.5, -2.8, 2.8, 8.5): s.lay(q(x + u - 1.2, -29, x + u + 1.2, -15), 7, 1.2 * k, 0)
        s.lay(q(x - 14, -32, x + 14, -28), 11, 2 * k, 0); s.lay(s.poly(P_([(x - 10, -31), (x - 10.5, -37), (x - 7, -43), (x, -46.5), (x + 7, -43), (x + 10.5, -37), (x + 10, -31)]), 0), 10, 10 * k, 0); s.lay(s.disc(c + x * k, c - 48.5 * k, 2.2 * k), 7, 2 * k, 0); s.cut(q(x - 1.8, 2, x + 1.8, 14), 5, 1.6)
    s.cut(s.poly(P_([(-10, 41), (-10, 12), (-9, 8), (-6.5, 7), (-6, 3), (-3, 2), (0, -4), (3, 2), (6, 3), (6.5, 7), (9, 8), (10, 12), (10, 41)]), 0), 11, 1.6)
    s.lay(s.poly(P_([(-60, 38), (-40, 40), (0, 38), (38, 40), (60, 38), (52, 48), (30, 46), (12, 52), (-14, 47), (-34, 51), (-52, 46)]), 0), 8, 5 * k, 0)


def shield(px, row, what, m, gilt, side):
    x, z, r = X(px, Y0 - .06), Z(row, Y0 - .06), RAD * M_; j = joint(None, (x, Y0 - .040, z)); dome = lambda t: .060 * (1 - t * t) ** .75      # stands out towards the eye
    N, K = 40, 120; T = np.linspace(0, 1, N); V = [(r * t * math.cos(a), -dome(t), r * t * math.sin(a)) for t in T for a in np.linspace(0, 2 * math.pi, K + 1)[:-1]]; mesh(V, [(i * K + a, i * K + (a + 1) % K, i * K + K + (a + 1) % K, i * K + K + a) for i in range(N - 1) for a in range(K)], m, j)
    ring = lambda t, w, e=0.: tube([(r * t * math.cos(a), -dome(min(t, 1)) - e, r * t * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 121)[:-1]], w, gilt, j, closed=True, seg=10)
    ring(1.0, .0085); ring(.90, .0030); ring(.64, .0022, .0005)
    for i in range(40): a = i * math.pi / 20; ball(.0040, gilt, j, (r * .95 * math.cos(a), -dome(.95) - .001, r * .95 * math.sin(a)), seg=10)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; c = Vector((r * .775 * math.cos(a), -dome(.775) + .001, r * .775 * math.sin(a))); n = Vector((math.cos(a) * .42, -1, math.sin(a) * .42)).normalized(); q = joint(j, c); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = n.to_track_quat('Z', 'Y')
        loft([(0, .0225, .0225), (.003, .0235, .0235), (.006, .0185, .0185), (.010, .0165, .0165), (.017, .0105, .0105), (.021, .005, .005), (.025, .0045, .0045), (.029, .0005, .0005)], gilt, q, seg=32)
    s = Slab(150, 150, seed=3, z=-5.); fort_(s, 75, .92) if what == 'fort' else ui_kit.elephant(s, 73, 113, 1.16, 0, 12, trunk='curl'); k = r * 1.46 / 150; u, v = (s.x - 75) * k, (75 - s.y) * k; t = np.clip(np.hypot(u, v) / r, 0, 1); up = s.H > -2.; h = np.clip(s.H, 0, None) * k * 1.15 + .002
    o = P.surface(u, -.060 * (1 - t * t) ** .75 - h, v, gilt, np.ones(s.C.shape), keep=up); o.parent = j
    import desk; before = set(bpy.data.objects); q = desk.talwar((0, 0, 0), 0, .80); mine = [o for o in bpy.data.objects if o not in before]
    for o in mine:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('madder'): o.hide_render = True
    bands = [o for o in mine if o.type == 'MESH' and o.data.vertices and np.mean([v.co.y - .11 * max(0, (v.co.x - .09) / .8) ** 2 for v in o.data.vertices]) < -.05]      # the gilt bands of the scabbard go with it
    for o in bands: o.hide_render = True
    c, e = .68, side; a = -e * R(34); B = Matrix.Rotation(a, 4, 'Y') @ Matrix(((0, e, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))      # slanting behind the shield: hilt above on the inner side, point below on the outer side
    d = B.to_3x3() @ Vector((1, 0, 0)); at = Vector((x, Y0 - .016, z)) - d * .395 * c; at.y = Y0 - .016; q.matrix_world = Matrix.Translation(at) @ B @ Matrix.Scale(c, 4)


def hung(px, row, e, gilt):
    """The chain that carries a shield, from the beam to its rim; where it takes hold is the point round which the shield swings."""
    x, z, r = X(px, Y0 - .06), Z(row, Y0 - .06), RAD * M_; u = X(px + e * 56, Y0 - .046); rz = z + math.sqrt(max(0, r * r - (u - x) ** 2)); at = 432 - (rz - 1.75) / ((Y0 - .046) / F); print('swings round', px + e * 56, round(at, 1), flush=True); links(px + e * 56, TOP + 60, at, gilt, 11.)


def board(a, y0, b, y1, m):
    """A plain board of the present kind (pavilion.tablet): a round moulding, nothing on its face."""
    w, h = b - a, y1 - y0; d = Slab(w, h, seed=int(a + y0)); M = d.rect(1, 1, w - 1, h - 1, 3); e = np.minimum(np.minimum(d.x - 1, w - 1 - d.x), np.minimum(d.y - 1, h - 1 - d.y))
    d.H = 5 * np.sqrt(np.clip(1 - ((e - 3.) / 3.) ** 2, 0, 1)) * (e < 6) + np.where(e >= 7, 2.4 * np.clip((e - 7) / 1.2, 0, 1), 0) + .2 * d.noise(12, seed=3); chisel(d, .3); face = e >= 7; dress(d, 4, face=face, paint=0, gild=0, amp=.25, deep=(-24., 34.)); q = d.C[face]; d.C[face] = np.clip(q * 1.9 + np.array(P.lin('#3a1a12')) * .55, 0, 1); d.C[~face] = d.C[~face] * .8 + np.array(P.lin('#b98a5a')) * .2
    y = Y0 - .046; P.surface(X(a + d.x, y), y - d.H * M_ * 1.5, Z(y0 + d.y, y), m, np.clip(d.C * 1.4, 0, 1), keep=M); P.box((w - 3) * M_, .022, (h - 3) * M_, (X((a + b) / 2, y), y + .012, Z((y0 + y1) / 2, y)), bpy.data.materials['menu_back'])


def links(px, r0, r1, br, step=7.):
    """A short piece of chain between two boards."""
    n = max(2, round((r1 - r0) / step)); p = (r1 - r0) / n
    for i in range(n): c = Vector((X(px, Y0 - .046), Y0 - .046, Z(r0 + (i + .5) * p, Y0 - .046))); tube([c + (Vector((math.cos(a) * .0075, 0, math.sin(a) * p * .72 * M_)) if i % 2 else Vector((math.cos(a) * .002, math.cos(a) * .0075, math.sin(a) * p * .72 * M_))) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], .0024, br, closed=True, seg=8)


def build(what='all'):
    """what: 'rest' (all but the shields), '0' or '1' (one shield with its sabre, a layer of its own that can swing), 'all'."""
    w, br, gilt = wood(), P.brass('menu_brass', '#c8923e', .26), P.brass('menu_gilt', '#d9a441', .30)
    for i, ((px, row, w_), side) in enumerate(zip(SHIELDS, (-1, 1))):
        if what in ('all', str(i)): shield(px, row, w_, hide(), gilt, side)
        if what in ('all', 'rest', 'stand'): hung(px, row, side, gilt)
    if what in ('0', '1'): return
    m = P.weathered('menu_board', '#ffffff', '#1c0c08', '#e0a57e', 1.4, .7, .10, True, 0, .3); P.simple('menu_back', '#2a120c', .8)
    if what != 'boards': pillar(LEFT, w, br); pillar(RIGHT, w, br); lintel(w, gilt); cloth(br)
    if what == 'stand': return
    if what == 'boards': [board(*q, m) for q in SAMPLES]; links(258, 640, 654, br); return      # one of each kind, for the page
    for q in LABELS + BOARDS: board(*q, m)
    for (a, r0, b, r1), (c, r2, d, _) in zip(BOARDS[:3], BOARDS[1:4]): [links(p, r1 - 2, r2 + 2, br) for p in (a + 24, b - 24)]
    [links(p, BOARDS[3][3] - 2, BOARDS[4][1] + 2, br) for p in (146, 370)]; [links(p, LABELS[0][3] - 2, BOARDS[0][1] + 2, br) for p in (146, 370)]; [links(p[0], p[1] + RAD - 2, LABELS[0][1] + 2, br) for p in SHIELDS]
