"""The small pixelated picture of a hero in the panel at the bottom left: head and shoulders from portrait.py, drawn small and turned into true pixels.

    python3 tools/blender/busts.py <out> <who> [raw]      raw: only turn the drawn picture into pixels again
W x H true pixels, shown twice as large in the panel (86 x 104 there), without smoothing. Light from the upper left, as on the figures of the game."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
W, H, SS = 43, 52, 6
COLS = dict(gold='#d79a34', dark='#1b1410')
R = np.radians


# ------------------------------------------------------------------ what they wear: each part is added to the figure from portrait.py (f: figure, m: its paints), in the head's own measure (cm) unless said
def lathe(f, name, mat, prof, cx=-1., rx=1., ry=.82, n=96, wave=None, a0=-180, a1=180, tilt=0., **at):
    """A shell round the head: prof = (radius in front, height) from bottom to top; tilt: how much lower it sits behind."""
    import portrait as P
    q = np.array(prof, float); u = np.linspace(0, len(q) - 1, 8 * len(q)); r, z = [np.interp(u, np.arange(len(q)), q[:, k]) for k in (0, 1)]; ring = a1 - a0 == 360; a = np.linspace(R(a0), R(a1), n, endpoint=not ring); A, U = np.meshgrid(a, np.arange(len(u)), indexing='ij'); k = 1 if wave is None else wave(A, U / (len(u) - 1)); V = np.stack([cx + r[U] * rx * np.cos(A) * k, r[U] * ry * np.sin(A) * k, z[U] - tilt * (1 - np.cos(A)) / 2], -1).reshape(-1, 3)
    f.solid[name] = (f.carry(V), P.quads(n, len(u), ring), mat, dict(at=V)); return V


def beads(f, name, mat, pts, r, body=False):
    import portrait as P
    v, g = P.join([P.ball(q, r, 9) for q in pts]); f.solid[name] = (v if body else f.carry(v), g, mat, {})


def tubes(f, name, mat, paths, r, body=False):
    import portrait as P
    v, g = P.join([P.sweep(P.curve(p, 10), (.3, .2, 1), lambda s, b: (r * np.cos(b), r * np.sin(b)), 12)[:2] for p in paths]); f.solid[name] = (v if body else f.carry(v), g, mat, {})


def bare_head(f):
    for k in ('cloth_turban', 'gold_leaf', 'pearl_leaf', 'steel_helm', 'gold_spike', 'cloth_hang'): f.solid.pop(k, None)
    f.strands.pop('plume', None); f.hang = None


def plain_neck(f):
    for k in ('pearl_collar', 'gold_cords', 'pearl_string'): f.solid.pop(k, None)


def tresses(f, front=6.4, ear=1.5, nape=-7., top=13.4):
    """Hair combed back over the skull, down to the nape."""
    import portrait as P
    a = np.linspace(-np.pi, np.pi, 240, endpoint=False); lo = np.interp(np.abs(np.degrees(a)), (0, 40, 70, 88, 112, 180), (front, front - .5, ear + 1.6, ear, nape + 1, nape)); A, U = np.meshgrid(a, np.linspace(0, 1, 60), indexing='ij'); Z = top + (lo[:, None] - top) * U; t = np.sqrt(np.clip(1 - ((Z - 3) / (top - 2.8)) ** 2, 0, 1)); t = np.where(Z < 3, 1 - .012 * (3 - Z), t); k = 1 + .018 * np.sin(46 * A + 5 * U) + .012 * np.sin(23 * A - 4 * U); V = np.stack([-1.2 + 9.75 * t * np.cos(A) * k, 7.75 * t * np.sin(A) * k, Z], -1).reshape(-1, 3); f.solid['hair_cap'] = (f.carry(V), P.quads(240, 60, True), 'locks', dict(at=V))


def curls(f, low=-15.5, seed=4):
    """Long curls that fall on the shoulders."""
    import portrait as P
    g = np.random.default_rng(seed); L = []
    for w in range(3):
        for a in np.linspace(R(84 + 5 * w), R(276 - 5 * w), 26 - 4 * w): z = np.arange(2.5 - w, low + g.uniform(-1.4, 1.4), -.28); r = np.interp(z, (-16, -9, -3, 3), (11.2, 9.6, 8.6, 8.6)) + .5 - .9 * w; t = 2.3 * z + g.uniform(0, 6); L.append(P.sweep(np.stack([-1.2 + (r + .5 * np.cos(t)) * np.cos(a), (.86 * r + .5 * np.cos(t)) * np.sin(a) + .5 * np.sin(t) * np.cos(a), z], 1), (.3, .2, 1), lambda s, b: (.62 * np.cos(b), .62 * np.sin(b)), 8)[:2])
    v, h = P.join(L); f.solid['hair_curls'] = (f.carry(v), h, 'locks', dict(at=v))


def torque(f, r=.55, drop=3.6, stones=None, mat='gold', wide=1., rows=1):
    """Gold round the neck, lying on the collar bones (body measure)."""
    a = np.linspace(R(-165), R(165), 90)
    for i in range(rows): w = wide + .24 * i; tubes(f, 'gold_torque%d' % i, mat, [np.stack([1. + 8.4 * w * np.cos(a), 8.6 * w * np.sin(a), 151.0 - (drop + 1.4 * i) * np.clip(np.cos(a), -.2, 1) ** 1.0 - .8 * i], 1)[::6]], r, True)
    if stones: b = np.linspace(R(-60), R(60), 7); beads(f, 'gem_torque', stones, np.stack([1.6 + 8.6 * wide * np.cos(b), 8.8 * wide * np.sin(b), 151.0 - drop * np.cos(b)], 1), .85, True)


def pearls(f, rows=2, r=.80, step=2.0, drop=3.4):
    """Few large pearls: at this size small ones would run together into a white scarf."""
    import portrait as P
    a = np.linspace(R(-150), R(150), 200); L = []
    for i in range(rows): k = 8.0 + 1.0 * i; q = P.even(np.stack([.2 + k * np.cos(a), k * np.sin(a), 152.3 - 2.1 * i - drop * np.maximum(np.cos(a), 0) ** 1.6], 1), step, False); L += list(q)
    beads(f, 'pearl_big', 'pearl', L, r, True); tubes(f, 'under_pearls', 'under', [np.stack([.0 + (7.6 + 1.0 * i) * np.cos(a), (7.6 + 1.0 * i) * np.sin(a), 152.3 - 2.1 * i - drop * np.maximum(np.cos(a), 0) ** 1.6], 1)[::10] for i in range(rows)], .75, True)


def rings(f, r=1.5, w=.24, drop=1.6):
    for k in ('gold_ear', 'pearl_ear'): f.solid.pop(k, None)
    a = np.linspace(0, 2 * np.pi, 26); W = f.p['wide']; tubes(f, 'gold_rings', 'gold', [np.stack([-.6 + r * np.sin(a), sd * (7.3 * W + 0 * a), -4.0 - drop * .5 + r * np.cos(a)], 1) for sd in (1, -1)], w)


def cloak(f, mat='robe', sides=(1, -1), start=9.5, out=1.5):
    """Cloth over the shoulders, with folds."""
    V, F, N = f.shell; ok = np.zeros(len(V), bool)
    for sd in sides: ok |= (V[:, 1] * sd > start + .35 * np.clip(V[:, 0], -9, 9) + .5 * (152 - V[:, 2]) * (V[:, 0] > 2) * .3) & (V[:, 2] > 118) & (np.hypot(V[:, 0], V[:, 1]) > np.interp(V[:, 2], (145, 149), (9., 12.5)))
    q = V + N * (out + .95 * np.sin(1.15 * V[:, 1] + .35 * V[:, 0]) + .3 * np.sin(2.7 * V[:, 1] - .8 * V[:, 0]))[:, None]; f.solid['cloth_cloak'] = (q, F[ok[F].all(1)], mat, dict(at=V))


def leaves(f, base=5.4, high=5.6, n=15, r=11.4, gems=('ruby', 'jade'), tilt=2.6):
    """A broad gold band with upright leaves and stones."""
    import portrait as P
    for k in ('gold_leaf', 'pearl_leaf'): f.solid.pop(k, None)
    f.strands.pop('plume', None); lathe(f, 'gold_band', 'gold', [(r - .3, base), (r + .35, base + .2), (r + .1, base + .8), (r + .1, base + 2.2), (r + .4, base + 2.8), (r, base + 3.)], tilt=tilt); L, G, H = [], [], []
    for i, a in enumerate(np.linspace(-np.pi, np.pi, n, endpoint=False)):
        o = np.array([-1 + r * np.cos(a), .82 * r * np.sin(a), base + 2.6 - tilt * (1 - np.cos(a)) / 2]); d = np.array([np.cos(a), .9 * np.sin(a), 0]); t = np.array([-np.sin(a), .82 * np.cos(a), 0]); h = high * (1 + .28 * np.cos(a) ** 3 * (np.cos(a) > 0)); u, w = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-1, 1, 9), indexing='ij'); wd = 2.2 * np.sqrt(np.clip(np.sin(np.pi * np.clip(u * .86 + .14, 0, 1)), 0, 1)) * (1 - .3 * u); L.append(((o + np.array([0, 0, 1.]) * (u * h)[..., None] + d * (.9 * u + .5 * (1 - w ** 2))[..., None] + t * (wd * w)[..., None]).reshape(-1, 3), P.quads(14, 9)))
        (G if i % 2 else H).append(P.ball(o + d * .75 + np.array([0, 0, h * .40]), .72, 9)); (H if i % 2 else G).append(P.ball(o + d * .35 - np.array([0, 0, 1.15]), .62, 9))
    for k, Q, mt in (('gold_leaves', L, 'gold'), ('gem_a', G, gems[0]), ('gem_b', H, gems[1])): v, g = P.join(Q); f.solid[k] = (f.carry(v), g, mt, {})


def plumes(f, mat='white', at=((2., 0, 12.),), high=9., wide=1.5, lean=-.5):
    import portrait as P
    L = []
    for i, o in enumerate(at):
        s = (i - (len(at) - 1) / 2); c = P.curve([np.array(o), np.array(o) + (.2, s * .3, high * .45), np.array(o) + (lean * 3, s * .9, high * .85), np.array(o) + (lean * 8, s * 1.4, high * .84)], 16); T = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); L.append(P.sweep(c, (0, 1, 0), lambda q, b: (wide * np.sin(np.pi * np.clip(q / T, .04, .97)) ** .6 * np.cos(b) * .5, wide * np.sin(np.pi * np.clip(q / T, .04, .97)) ** .6 * np.sin(b)), 16)[:2])
    v, g = P.join(L); f.solid['feathers'] = (f.carry(v), g, mat, dict(at=v))


def fabric(m, name, kind, a, b='#d79a34', c='#1b1410', size=3.):
    """Cloth and armour whose pattern can still be seen at this size (at = place in the body: y, z, x)."""
    import portrait as P
    n = P.Mat(name + kind); q = n.node('SeparateXYZ', n.attr('at')).node.outputs; F = n.f; y, z, x = q[0], q[1], q[2]; z = F('SUBTRACT', z, F('MULTIPLY', F('ABSOLUTE', x), .55)); col, mt, ro = a, 0., .75; tone = lambda t, d: n.mix(n.map(t, .2, .8), d, tuple(np.minimum(P.lin(d) * .72, 1)))
    if kind == 'scale':
        v = F('DIVIDE', z, size * .8); u = F('ADD', F('DIVIDE', y, size), F('MULTIPLY', F('MODULO', F('FLOOR', v), 2.), .5)); fu = F('SUBTRACT', F('FRACT', u), .5); h = F('SUBTRACT', F('FRACT', v), F('MULTIPLY', F('MULTIPLY', fu, fu), 2.2)); col = n.mix(n.map(h, -.12, .22), c, n.mix(n.map(h, .25, .95), b, a)); mt, ro = .55, .42
    elif kind == 'plates':
        v = F('FRACT', F('DIVIDE', z, size * 1.2)); u = F('FRACT', F('DIVIDE', y, size * .7)); col = n.mix(n.map(v, 0., .30), c, n.mix(n.map(u, .0, .35), b, a)); mt, ro = .55, .42
    elif kind == 'quilt': u = F('ABSOLUTE', F('SUBTRACT', F('FRACT', F('DIVIDE', y, size)), .5)); col = n.mix(n.map(u, .05, .22), b, a)
    elif kind == 'dots':
        v = F('DIVIDE', z, size); u = F('ADD', F('DIVIDE', y, size), F('MULTIPLY', F('MODULO', F('FLOOR', v), 2.), .5)); d = F('SQRT', F('ADD', F('POWER', F('SUBTRACT', F('FRACT', u), .5), 2.), F('POWER', F('SUBTRACT', F('FRACT', v), .5), 2.))); col = n.mix(n.map(d, .20, .27), b, a)
    n.set(Base_Color=col, Metallic=mt, Roughness=ro); m[name] = n.m


def dress(body, sleeve=None, robe=None, *parts):
    """The hook that portrait.py calls before it makes the objects."""
    def go(f, m):
        import portrait as P
        for k, c, mt, ro in (('ruby', '#c3161c', .0, .22), ('jade', '#12805a', .0, .22), ('white', '#f3efe4', .0, .8), ('ink', '#17181d', .0, .7), ('locks', '#17100d', .0, .42), ('robe', robe or '#86121f', .0, .8), ('iris', '#6d3b22', .0, .7), ('gauze', '#cfc7b6', .0, .85), ('gold', '#e8b04a', .55, .40)): n = P.Mat(k); n.set(Base_Color=c, Metallic=mt, Roughness=ro); m[k] = n.m
        if body: fabric(m, 'grey', *body)
        plain_neck(f)
        for q in parts: q(f)
    return go


does = lambda fn, *a, **k: lambda f: fn(f, *a, **k)


def soft_steel(f, m, col='#5a6068'):
    """A quieter light on the helmet."""
    import portrait as P
    n = P.Mat('steel_soft'); n.set(Base_Color=col, Metallic=.6, Roughness=.60, Specular_IOR_Level=.3); m['steel'] = n.m


def wider(f, k=1.085):
    V, *q = f.solid['steel_helm']; o = V.mean(0) * (1, 1, 0); f.solid['steel_helm'] = (o + (V - o) * (k, k, 1), *q)


def knot(f):
    """The hair in a high knot, bound with red cloth and a gold thread."""
    import portrait as P
    v, g = P.ball(np.zeros(3), 1., 26); v = v * (3.5, 3.1, 3.4) * (1 + .05 * np.sin(9 * np.arctan2(v[:, 1], v[:, 0])))[:, None] + (-2.2, 0, 17.4); f.solid['hair_knot'] = (f.carry(v), g, 'locks', dict(at=v)); lathe(f, 'cloth_knot', 'robe', [(2.6, 12.2), (3.3, 12.9), (3.2, 14.2), (2.7, 14.9)], cx=-2., ry=.95); lathe(f, 'gold_knot', 'gold', [(3.1, 13.2), (3.6, 13.5), (3.1, 13.9)], cx=-2., ry=.95); lathe(f, 'cloth_brow', 'robe', [(9.6, 5.2), (10.2, 5.6), (10.2, 7.2), (9.6, 7.7)], tilt=2.4); lathe(f, 'gold_brow', 'gold', [(10.1, 6.1), (10.6, 6.4), (10.1, 6.8)], tilt=2.4)


def pearl_cap(f):
    """The close cap of the kings on the Gupta coins, set with pearls."""
    lathe(f, 'gold_cap', 'gold', [(10.2, 4.7), (10.5, 7.2), (9.6, 10.3), (7.0, 12.8), (3.4, 14.2), (.1, 14.6)], tilt=2.6); a = np.linspace(-np.pi, np.pi, 26, endpoint=False)
    beads(f, 'pearl_cap', 'pearl', [(-1 + r * np.cos(t), .82 * r * np.sin(t), z - 1.3 * (1 - np.cos(t))) for r, z in ((10.7, 5.2),) for t in a] + [(-1 + 9.8 * np.cos(t), .82 * 9.8 * np.sin(t), 10.2 - 1.3 * (1 - np.cos(t))) for t in a[::2]], .82); beads(f, 'gem_cap', 'ruby', [(9.9, 0, 8.4)], 1.15); beads(f, 'gold_top', 'gold', [(-1, 0, 15.4)], 1.2)


def tiers(f):
    """A tall pointed crown in four tiers."""
    p, z, r = [], 4.6, 10.1
    for k in range(4): p += [(r, z), (r + .5, z + .5), (r - .1, z + 1.0), (r - .7, z + 3.3), (r - 1.7, z + 3.8)]; z += 3.9; r -= 2.15
    lathe(f, 'gold_crown', 'gold', p + [(.9, z + .6), (1.3, z + 1.3), (.05, z + 2.6)], tilt=2.2); a = np.linspace(-np.pi, np.pi, 14, endpoint=False)
    for i, (r, h, mt) in enumerate(((10.2, 6.9, 'ruby'), (8.0, 10.8, 'jade'), (5.9, 14.7, 'ruby'))): beads(f, 'gem_%d' % i, mt, [(-1 + r * np.cos(t), .82 * r * np.sin(t), h - 1.1 * (1 - np.cos(t))) for t in a[i % 2::1 + (i > 1)]], .85 - .08 * i)


def circlet(f, z=5.2, r=11.7, gem='ruby', tilt=4.):
    lathe(f, 'gold_circlet', 'gold', [(r - .5, z), (r + .3, z + .3), (r + .3, z + 1.9), (r - .5, z + 2.2)], tilt=tilt); beads(f, 'gem_front', gem, [(r - .5, 0, z + 1.3)], 1.1)


def tikka(f, gem='ruby'):
    """A jewel on the forehead that hangs from the parting."""
    tubes(f, 'gold_tikka', 'gold', [[(9.3, 0, 8.6), (9.9, 0, 7.4), (10.0, 0, 6.2)]], .32); beads(f, 'gem_tikka', gem, [(10.0, 0, 5.3)], 1.0)


def front_knot(f):
    """The big round knot of cloth in front, as on the turbans of the reliefs of old India."""
    import portrait as P
    [f.solid.pop(k, None) for k in ('gold_leaf', 'pearl_leaf')]; f.strands.pop('plume', None); v, g = P.ball(np.zeros(3), 1., 40); t = np.arctan2(v[:, 1], v[:, 2]); v = v * (3.1, 3.7, 3.5) * (1 - .09 * np.abs(np.sin(4 * t + 3 * v[:, 0])))[:, None] + (6.6, 0, 11.6); f.solid['cloth_front'] = (f.carry(v), g, 'turban', dict(at=v, gold=(np.abs(np.sin(4 * t + 3 * v[:, 0])) < .22).astype(float)))


def shut_eye(f, sd=1):
    """One eye closed for ever, a scar over brow and cheek."""
    import portrait as P
    E = P.side(P.EYE, sd); v, g = P.ball(np.zeros(3), P.BALL + .16, 40); f.solid['skin_lid'] = (f.carry(v + E), g, 'skin', dict(at=v + E, zone=v * 0)); f.marks.pop(sd, None); f.shut = f.carry(np.array([E + (1.2, -1.1 * sd, -.35), E + (1.35, 0, -.62), E + (.9, 1.2 * sd, -.30)])) * .01; tubes(f, 'scar', 'iris', [[E + (2.05, -.5 * sd, 3.0), E + (1.75, 0 * sd, 1.7)], [E + (1.15, .4 * sd, -1.9), E + (1.3, .9 * sd, -3.6), E + (.7, 1.3 * sd, -4.9)]], .16)


def veil(f, face=True, mat='gauze', trim='gold'):
    """A veil over head and shoulders; face: a second cloth below the eyes, of another colour, or it would look like a white beard at this size."""
    import portrait as P
    a = np.linspace(R(-180), R(180), 260, endpoint=False); A, U = np.meshgrid(a, np.linspace(0, 1, 90), indexing='ij'); open_ = np.interp(np.abs(np.degrees(a)), (0, 48, 62, 70, 180), (7.6, 6.2, 1., -18., -18.)); Z = 14.6 + (open_[:, None] - 14.6) * U; t = np.sqrt(np.clip(1 - ((Z - 3) / 11.7) ** 2, 0, 1)); t = np.where(Z < 3, 1 + .028 * np.maximum(-4 - Z, 0) ** 1.15, t); k = 1 + .020 * np.sin(17 * A + 2 * U) * U + .012 * np.sin(31 * A) * U; V = np.stack([-1.5 + 10.9 * t * np.cos(A) * k, 8.9 * t * np.sin(A) * k, Z], -1); f.solid['cloth_veil'] = (f.carry(V.reshape(-1, 3)), P.quads(260, 90, True), mat, dict(at=V.reshape(-1, 3)))
    e = V[np.abs(np.degrees(a)) < 69][:, -1]; tubes(f, 'gold_veil', trim, [e[::4]], .42)
    if face: b = np.linspace(R(-88), R(88), 120); A, U = np.meshgrid(b, np.linspace(0, 1, 50), indexing='ij'); Z = -1.9 - .5 * np.abs(np.sin(A)) + U * -18.; r = np.interp(np.abs(np.degrees(b)), (0, 12, 30, 60, 88), (12.6, 11.9, 10.4, 9.4, 9.2))[:, None] * (1 - .02 * U) - 2.2 * U * np.exp(-(A / .5) ** 2); V = np.stack([-.8 + r * np.cos(A) + .22 * np.sin(20 * A) * U, .84 * r * np.sin(A), Z], -1); f.solid['cloth_face'] = (f.carry(V.reshape(-1, 3)), P.quads(120, 50), 'robe', dict(at=V.reshape(-1, 3))); tubes(f, 'gold_face', trim, [V[::8, 0]], .3)


# ------------------------------------------------------------------ headgear by court and time, so that no two men share one hat. All forms are ours, after the general manner of the time
def headgear(f, kind, h=1., w=1., roll=0., lean=0., cap='cap', trim='gold', leaf=False, seed=3):
    """kind: deccan (small, tight, a gold band across), kulah (cloth round a pointed quilted cap), afghan (loose cloth, a cone, an end that hangs on the shoulder), timur (fluted cap over a low white roll), maratha (wide and flat, a knot at the side),
    pagh (high, of slanting rolls), ring (a twisted roll, the hair seen above it), ball (very large and round), kullayi (the tall cap of Vijayanagara), sallet (a steel hat of 1520), cone / fluted / pot / coif (helmets, the mail stays). h, w: height and width; roll: degrees it sits aslant; lean: how far it falls back."""
    import portrait as P
    steel = kind in ('cone', 'fluted', 'pot', 'coif', 'sallet'); [f.solid.pop(k, None) for k in ('steel_helm', 'gold_spike', 'cloth_turban', 'gold_circlet', 'gem_front', 'gold_wrap')]
    if not leaf: [f.solid.pop(k, None) for k in ('gold_leaf', 'pearl_leaf')]; f.strands.pop('plume', None)
    if not steel: f.solid.pop('cloth_hang', None); f.hang = None
    c, s_ = np.cos(R(roll)), np.sin(R(roll)); out = {}
    def T(V): V = V.copy(); z = V[:, 2] - 5.; y = V[:, 1] * w; down = 1.7 if steel else 2.3; x = -1 + (V[:, 0] + 1) * w - lean * np.maximum(z, 0) ** 1.15; z = z * h; return np.stack([x, y * c - z * s_, 5. - down + z * c + y * s_], 1)
    def put(mt, V, F, gold=None): out.setdefault(mt, []).append((T(V), F, np.zeros(len(V)) if gold is None else gold))
    def roll_(z, dz, turn, rx, ry, t, hw, mt='turban', twist=5, cx=-1.):      # one roll of twisted cloth round the head
        a = np.linspace(0, 2 * np.pi, 220, endpoint=False); q = np.stack([cx + rx * np.cos(a), ry * np.sin(a), z + dz * np.cos(a - R(turn)) + .12 * np.sin(5 * a + z)], 1); n = np.stack([np.cos(a), np.sin(a), 0 * a], 1); L = np.linalg.norm(np.roll(q, -1, 0) - q, axis=1).sum(); g = lambda s, b: 1 - .16 * P.crease((3 * b + 2 * np.pi * twist * s / L) / 2 * 2, 1.5); V, F, at = P.sweep(q, n, lambda s, b: (np.cos(b) * t * g(s, b), np.sin(b) * hw * g(s, b)), 30, True); put(mt, V, F)
    def dome(prof, mt='turban', wave=None, tilt=0., ry=.82, cx=-1.):
        q = np.array(prof, float); u = np.linspace(0, len(q) - 1, 9 * len(q)); r, z = [np.interp(u, np.arange(len(q)), q[:, k]) for k in (0, 1)]; k = np.ones(5) / 5; r = np.r_[r[:2], np.convolve(r, k, 'valid'), r[-2:]]; z = np.r_[z[:2], np.convolve(z, k, 'valid'), z[-2:]]; a = np.linspace(-np.pi, np.pi, 260, endpoint=False); U, A = np.meshgrid(np.arange(len(u)), a, indexing='ij'); k = 1 if wave is None else wave(A, U / (len(u) - 1)); V = np.stack([cx + r[U] * np.cos(A) * k, r[U] * ry * np.sin(A) * k, z[U] - tilt * (1 - np.cos(A)) / 2], -1).reshape(-1, 3); put(mt, V, P.quads(len(u), 260, True))
    def lump(mt, c_, r, n=22): v, g = P.ball(np.zeros(3), 1., n); put(mt, v * r * (1 - .10 * np.abs(np.sin(3 * np.arctan2(v[:, 1], v[:, 2]) + 2 * v[:, 0])))[:, None] + c_, g)
    def cord(mt, pts, r, flat=1.): v, g, _ = P.sweep(P.curve(pts, 12), (.3, .9, .2), lambda s, b: (r * np.cos(b) * (1 - .2 * P.crease(2 * b)), r * flat * np.sin(b)), 18); put(mt, v, g)
    slant = lambda n, k=3., d=.045: lambda A, U: 1 - d * P.crease((n * A + 2 * np.pi * k * U) / 2, 1.5)
    if kind == 'deccan':
        dome([(9.9, 4.6), (10.9, 5.6), (11.2, 8.), (10.9, 10.6), (9.2, 13.2), (5.4, 15.0), (.1, 15.5)], wave=slant(16, 1.2, .06), tilt=3.6); roll_(5.4, 1.9, 0, 10.6, 8.7, .9, 1.25); roll_(9.6, 2.4, 50, 10.35, 8.45, .95, 1.35, trim, 2); lump('turban', (-7.2, 1.5, 14.0), (2.6, 2.4, 2.9)); lump(trim, (-7.4, 1.6, 16.6), (1.0, 1.0, 1.5))
    if kind == 'kulah':
        dome([(9.4, 5.), (9.5, 8.), (8.4, 11.6), (6.2, 15.), (3.4, 17.8), (1.1, 19.4), (.1, 19.8)], cap, lambda A, U: 1 - .05 * P.crease(4 * A, 1.4), 1.6); lump(trim, (-1, 0, 19.9), (.9, .9, 1.1)); roll_(5.2, 1.7, 0, 10.4, 8.6, 1.4, 1.35); roll_(7.0, 1.6, 40, 10.5, 8.7, 1.3, 1.2)
    if kind == 'afghan':
        dome([(9.2, 6.), (8.4, 11.), (6.2, 15.2), (3.4, 18.2), (.1, 19.2)], cap, slant(10, 0, .04), 1.); roll_(5.0, 1.9, -20, 10.9, 9.0, 1.7, 1.6); roll_(7.2, 2.4, 45, 11.4, 9.7, 1.9, 1.7); roll_(9.2, 2.2, -50, 10.2, 8.9, 1.8, 1.6); cord('turban', [(-6., 7.4, 5.), (-5., 9.6, 1.), (-3.4, 10.0, -5.), (-1., 9.8, -11.), (2.4, 9.4, -16.)], .8, 2.1)
    if kind == 'timur':
        dome([(9.0, 5.), (9.2, 9.), (8.6, 12.5), (6.6, 15.2), (3.0, 16.8), (.1, 17.1)], cap, lambda A, U: 1 - .09 * P.crease(6 * A, 1.3) * np.minimum(1, 3 * (1 - U)), 1.2); lump(trim, (-1, 0, 17.4), (1.1, 1.1, .9)); roll_(5.0, 1.6, 0, 10.6, 8.7, 1.5, 1.2); roll_(6.7, 1.8, 30, 11.0, 9.1, 1.7, 1.2); roll_(8.2, 1.5, -40, 10.3, 8.6, 1.3, 1.1)
    if kind == 'maratha':
        dome([(9.4, 5.), (11.6, 7.), (11.9, 9.), (9.8, 10.8), (5., 11.7), (.1, 12.)], wave=slant(22, .8, .05), tilt=2.); roll_(5.2, 2.0, 15, 10.9, 9.2, 1.4, 1.25); roll_(7.2, 2.3, -25, 12.0, 10.4, 1.4, 1.2); roll_(8.7, 2.2, 50, 11.7, 10.2, 1.2, 1.05); roll_(6.3, 2.2, -5, 12.0, 10.3, .75, .5, trim, 2); lump('turban', (4.6, -8.2, 10.6), (2.5, 2.3, 2.1))
    if kind == 'pagh':
        for i, (z, dz, tn, rx, ry) in enumerate(((5.3, 2.0, 0, 10.5, 8.7), (7.0, 2.7, 35, 11.0, 9.1), (8.9, 3.0, -30, 10.8, 9.0), (10.8, 2.9, 40, 9.9, 8.3), (12.6, 2.5, -35, 8.6, 7.2), (14.2, 1.9, 45, 6.6, 5.6), (15.5, 1.0, -30, 4.2, 3.6))): roll_(z, dz, tn, rx, ry, 1.45, 1.25, trim if i == 3 and trim != 'gold' else 'turban', 7)
        dome([(9.4, 5.), (9.6, 11.), (6., 15.4), (.1, 16.6)], tilt=2.); roll_(9.9, 3.0, 5, 11.1, 9.3, .55, .42, trim, 2)
    if kind == 'ring':
        a = np.linspace(-np.pi, np.pi, 6, endpoint=False); tresses(f, 6.6, 1.5, -6.6, 13.6); roll_(5.6, 1.9, 10, 10.7, 8.9, 1.8, 1.55, twist=11); roll_(7.4, 2.2, -30, 10.7, 8.9, 1.5, 1.3, twist=11); lump('turban', (-9.8, 3.6, 6.0), (2.0, 2.2, 2.2)); cord('turban', [(-10., 4.4, 5.), (-11., 6.4, 2.), (-10.4, 7.4, -3.)], .7, 1.7)
    if kind == 'ball':
        dome([(9.8, 5.), (12.4, 6.6), (13.6, 9.6), (13.0, 13.), (9.8, 15.8), (5., 17.2), (.1, 17.5)], wave=slant(18, 2.2, .06), tilt=2.8, ry=.86); roll_(5.5, 2.0, 20, 11.2, 9.4, 1.5, 1.35); roll_(8.3, 2.6, -35, 12.9, 11.0, .9, 1.4)
    if kind == 'cone':
        dome([(9.9, 4.2), (10.1, 6.), (8.8, 10.), (6.0, 14.4), (2.6, 18.), (.5, 20.), (.1, 20.4)], 'steel', lambda A, U: 1 - .05 * P.crease(5 * A, 1.4), 1.2); dome([(10.2, 4.), (10.7, 4.5), (10.7, 6.1), (10.1, 6.5)], trim, tilt=1.2)
    if kind == 'fluted':
        dome([(9.8, 4.2), (10.6, 5.8), (12.0, 8.2), (11.8, 11.4), (8.4, 14.6), (3.4, 16.8), (.9, 18.6), (.1, 19.4)], 'steel', lambda A, U: 1 - .10 * P.crease(8 * A + 5 * U, 1.3) * np.sin(np.pi * np.clip(U, 0, 1)), 1.4); dome([(10.1, 3.9), (10.6, 4.4), (10.7, 6.0), (10.2, 6.5)], trim, tilt=1.4)
    if kind == 'pot':
        dome([(9.9, 4.2), (10.1, 7.), (9.4, 10.), (6.6, 12.6), (3., 13.8), (.1, 14.1)], 'steel', None, 1.2); dome([(10.0, 4.1), (10.6, 4.5), (10.6, 6.3), (10.1, 6.7)], trim, tilt=1.4); lump(trim, (-1, 0, 14.8), (1.1, 1.1, 1.6)); plumes(f, cap, T(np.array([(-1.6, y, 15.6) for y in (-1.3, 0., 1.3)])), high=5.2, wide=2.4, lean=-.45)
    if kind == 'kullayi':      # the tall stiff cap of the court of Vijayanagara; trim gold: brocade with roses of gold and a jewelled band
        prof = [(9.7, 4.6), (10.0, 6.), (9.8, 10.), (9.0, 14.), (7.8, 17.6), (6.2, 20.4), (3.4, 22.2), (.1, 22.7)]; prof = prof if trim == 'gold' else [(r + .5 * (z > 8), z) for r, z in prof]; dome(prof, cap, None, 1.8)
        if trim != 'gold': dome([(9.9, 4.2), (10.35, 4.6), (10.45, 6.4), (10.2, 7.2)], cap, None, 1.8)
        if trim == 'gold':
            q = np.array(prof)
            for i, z in enumerate((10.6, 14.0, 17.4, 20.0)):
                n = (11, 10, 8, 6)[i]; r = np.interp(z, q[:, 1], q[:, 0])
                for j in range(n): a = 2 * np.pi * (j + .5 * (i % 2)) / n; lump('gold', (-1 + (r - .55) * np.cos(a), .82 * (r - .55) * np.sin(a), z - 1.8 * (1 - np.cos(a)) / 2), (1., 1., 1.), 9)
            for z, t_ in ((5.4, .55), (8.6, .45)): roll_(z, .9, 0, 10.4, 8.6, t_, .5, 'gold', 2)
            for a in np.linspace(R(-80), R(80), 11): lump('pearl', (-1 + 10.6 * np.cos(a), 8.8 * np.sin(a), 7.0 - .9 * (1 - np.cos(a))), (.62, .62, .62), 9)
            lump('gold', (9.7, 0, 7.4), (.7, 1.5, 2.0)); lump('ruby', (10.3, 0, 7.4), (.6, .9, 1.3)); lump('gold', (-1, 0, 23.0), (1., 1., 1.))
    if kind == 'taj':      # Bijapur: a large turban wound high round a slim ribbed cap, whose end alone stands out above it; trim: the thread in the cloth, thick if it is gold
        dome([(9.6, 5.), (10.6, 9.), (9.6, 13.5), (5.4, 17.0), (.1, 17.6)], tilt=1.); dome([(2.1, 16.), (2.0, 19.6), (1.6, 21.6), (.8, 22.8), (.1, 23.0)], cap, lambda A, U: 1 - .16 * P.crease(3 * A, 1.4), 0., ry=.96, cx=-2.2); e = 1.35 if trim == 'gold' else 1.2; w_ = .40 if trim == 'gold' else .24
        for z, dz, tn, rx, ry in ((5.3, 1.8, 10, 10.6, 8.8), (7.3, 2.4, 40, 11.5, 9.7), (9.4, 2.7, -35, 11.8, 10.1), (11.5, 2.6, 40, 11.3, 9.7), (13.4, 2.3, -40, 10.0, 8.6), (15.1, 1.8, 35, 7.9, 6.9), (16.5, 1.1, -30, 5.2, 4.7)): c0 = -1. - .07 * (z - 5); roll_(z, dz, tn, rx, ry, 1.55, 1.35, twist=8, cx=c0); roll_(z + .8, dz, tn, rx + e, ry + e, w_, w_, trim, 0, cx=c0)
        lump('gold', (11.8, 0, 9.6), (.9, 1.7, 2.3)); lump('jade', (12.6, 0, 9.6), (.7, 1.0, 1.4))
    if kind == 'sallet':      # a plain steel hat of about 1520: a comb, a narrow brim that turns down
        f.hang = None; f.solid.pop('cloth_hang', None)
        dome([(9.8, 5.), (10.1, 7.), (9.4, 10.6), (7.0, 13.4), (3.2, 14.9), (.1, 15.2)], 'steel', None, 1.2)
        a = np.linspace(0, 2 * np.pi, 160, endpoint=False); up = 5.0 + 2.0 * np.abs(np.cos(a)) ** 3; q = [np.stack([-1 + (r + w * np.abs(np.cos(a)) ** 2) * np.cos(a), .82 * r * np.sin(a), 5.2 * (1 - g) + up * g + dz], 1) for r, w, g, dz in ((9.9, 0, 0, .9), (12.0, 1.6, 1, .0), (12.2, 1.8, 1, -.35), (9.9, 0, 0, -.2))]
        put('steel', np.concatenate(q), P.quads(4, 160, True))      # its brim rises in front and behind
        e = np.linspace(R(4), R(176), 40); I = np.stack([-1 + 9.0 * np.cos(e), 0 * e, 5.4 + 9.0 * np.sin(e)], 1); O = np.stack([-1 + 10.6 * np.cos(e), 0 * e, 5.4 + 12.6 * np.sin(e) ** .8], 1); V = np.concatenate([X + (0, y, 0) for X, y in ((I, .55), (O, .20), (O, -.20), (I, -.55))])      # a flat blade from brow to nape
        put('steel', V, np.array([(40 * r + k, 40 * r + k + 1, 40 * r + 41 + k, 40 * r + 40 + k) for r in range(3) for k in range(39)]))
    if kind == 'coif':
        dome([(9.8, 5.2), (10., 8.), (8.4, 11.6), (4.6, 13.8), (.1, 14.4)], 'steel', lambda A, U: 1 - .025 * np.abs(np.sin(30 * A)) * (np.sin(70 * U) > 0), 2.); roll_(6.0, 1.6, 0, 10.4, 8.6, 1.2, 1.25, twist=9)
    no_crown(f)
    for mt, L in out.items(): v, g = P.join([q[:2] for q in L]); f.solid['wear_' + mt] = (f.carry(v), g, mt, dict(at=v, gold=np.concatenate([q[2] for q in L])))


def no_crown(f):
    """The crown of the skull is covered: nothing of it may come through the cloth."""
    V, F, mt, at = f.solid['skin_head']; f.solid['skin_head'] = (V, F[(at['at'][F][..., 2] < 4.9).all(1)], mt, at)


def smooth_cheeks(f, k):
    """A child's cheek: the furrows of the clay (nose to mouth, under the eyes, hollow of the cheek) are evened out and the cheek filled a little. k: how much, 0 to 1."""
    import portrait as P
    from scipy.sparse import coo_matrix, diags
    V, F, mt, at = f.solid['skin_head']; Q = at['at']; x, y, z = Q[:, 0], np.abs(Q[:, 1]), Q[:, 2]; n = len(V)
    e = np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); d = np.maximum(np.asarray(A.sum(1)).ravel(), 1); A = diags(1 / d) @ A
    g = lambda c, r: np.exp(-(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2)); w = np.clip(1.6 * g((6.4, 4.2, -4.6), (4.2, 2.5, 3.6)), 0, 1) * P.sm(1.9, 2.8, y) * P.sm(-1.1, -2.0, z) * k; U = V.copy()
    for _ in range(140): U = U + (A @ U - U) * w[:, None]
    N = P.normals(U, F); N = N * np.sign((N * (U - U.mean(0))).sum(1).mean()); U = U + N * (.38 * k * g((6.2, 4.3, -4.8), (2.6, 1.8, 2.4)))[:, None]; f.solid['skin_head'] = (U, F, mt, at)


def stretched(carry, tall, thick, eyes=0.):
    """Longer or shorter, wider or narrower faces than the clay alone gives: at this size one pixel is 7 mm."""
    def go(V):
        import portrait as P
        V = np.array(V, float); V = V + sum((V - P.side(P.EYE, sd)) * (eyes * np.exp(-(((V - P.side(P.EYE, sd)) / (2.8, 2.5, 2.1)) ** 2).sum(-1)))[..., None] for sd in (1, -1)); z = V[..., 2]; fall = P.sm(-19., -11., z); low = np.minimum(z + .6, 0); V[..., 1] = V[..., 1] * (1 + (thick - 1) * fall); V[..., 2] = z + np.maximum(low, -10.6) * (tall - 1) * fall; return carry(V)
    return go


# who: how the head is made (portrait.py), how it is held, what is worn. Colours a little stronger than in the great pictures, because they are so small.
MAN = dict(turn=14, nod=2, az=40, z=1.632, high=.368, x=.035); gold = ('scale', '#f0c25c', '#a86a22', '#3a1f10', 3.2)
CAST = dict(
    pratap=dict(MAN, skin='#b57a50', dark=1.6, white='#f0e6d6', extra=lambda f, m: (f.solid.pop('pearl_collar', None), soft_steel(f, m), pearls(f))),      # after Raja Ravi Varma
    ashoka=dict(MAN, curl=0.35, skin='#a4683c', age=36, wide=1.07, jaw=1.16, nose=.98, hook=.05, nosew=1.18, lip=1.35, lean=.15, brow=1.2, cheek=1.1, full=1., beard=1., long=1.0, tache=1., over='coat', red='#a01a22', extra=dress(gold, None, '#8e1526', front_knot, circlet, does(torque, .7, stones='ruby'), cloak, rings)),      # no likeness of his time is known for certain; turban after reliefs
    porus=dict(MAN, curl=0.0, skin='#8f5835', age=50, wide=1.02, jaw=1.05, nose=1.08, hook=.35, lip=1.05, lean=.5, brow=1.3, full=1., beard=1., long=1.5, tache=1., over='coat', red='#f1e8d4', z=1.652, high=.405, extra=dress(gold, None, '#8e1526', leaves, does(plumes, at=((1.4, 0, 11.2),), high=8.3, wide=3.7, lean=-.95), does(torque, .8, stones='jade', rows=2), rings)),      # no likeness known; very tall, as the Greek writers say
    samudragupta=dict(MAN, curl=0.3, skin='#ad7044', age=38, wide=.98, jaw=.95, nose=1., hook=.4, lip=1.15, lean=.3, brow=1.1, full=0., beard=.12, tache=.75, over='coat', x=.02, extra=dress(('dots', '#22387c', '#f0c25c', '#1b1410', 3.1), None, None, bare_head, does(tresses, 5., top=11.6), curls, pearl_cap, does(torque, .6, stones='ruby'), does(rings, 1.9, .3))),      # dress after his gold coins with the battle-axe; the face on them is only a type
    pulakeshin=dict(MAN, curl=0.6, skin='#7f4c2d', age=42, wide=1.03, jaw=1.08, nose=1.02, hook=.2, lip=1.25, lean=.25, brow=1.25, full=0., beard=.4, tache=1., over='coat', z=1.668, high=.425, extra=dress(gold, None, '#6d1f46', bare_head, does(tresses, 4.8, 1., top=11.), tiers, does(torque, .8, stones='ruby', rows=2), cloak, does(rings, 1.7, .32))),      # no likeness known for certain
    prithviraj=dict(MAN, skin='#b0734a', age=23, wide=.95, jaw=.86, nose=.95, hook=.3, nosew=.92, lip=1.2, lean=.05, brow=.9, full=0., beard=.3, tache=.65, over='mail', red='#ea8a1e', sleeve='#f3e6c8', z=1.664, high=.425, extra=dress(None, None, None, does(leaves, 4.6, 3.8, 13, 11.6, tilt=4.), does(plumes, at=((-3, 0, 12.),), high=8.5, wide=2.9), does(torque, .7, stones='ruby'), does(cloak, 'robe', (-1, 1), 11.5), rings)),      # no likeness known
    hammira=dict(MAN, curl=0.8, skin='#aa7045', age=36, wide=.91, jaw=.98, chin=1.15, nose=1.08, hook=.85, nosew=.9, lip=.85, lean=1.05, brow=1.4, full=0., beard=.8, tache=1., over='coat', cloth='#d8cdb6', z=1.655, high=.41, extra=dress(None, None, '#8e1a16', bare_head, tresses, knot, does(torque, .5), does(cloak, 'robe', (1,), 6.), rings)),      # no likeness known
    sanga=dict(MAN, curl=0.7, skin='#bd8456', age=52, wide=1.09, jaw=1.2, chin=1.1, nose=1.0, hook=.15, nosew=1.18, lip=.95, lean=.55, brow=1.55, cheek=1.15, full=1., beard=.9, long=.6, tache=1.1, over='coat', red='#ea8a1e', extra=dress(('quilt', '#d6c8a4', '#9a5522', '#1b1410', 3.0), None, None, shut_eye, pearls, rings)),      # strong, fair, large eyes, one eye lost: Sarda 1918 and Tod; no likeness of his time
    durgavati=dict(MAN, skin='#bd8354', age=25, wide=.91, jaw=.63, chin=.75, cheek=.95, nose=.83, hook=.12, nosew=.82, lip=1.25, lips='#ab2a30', lipred=1., woman=1., lean=.05, brow=.8, beard=0., tache=0., hat='helm', over='mail', sleeve='#9c1c24', red='#9c1c24', extra=lambda f, m: (dress(None, None, '#86121f', does(tresses, 4.4, 1., top=9.5), does(circlet, 4.4, 10.2, 'ruby', 2.6), does(torque, .55, stones='ruby'), does(cloak, 'robe', (1,), 6.), does(rings, 1.5, .28))(f, m), f.solid.pop('cloth_turban', None), soft_steel(f, m), wider(f))),      # helmet and mail: Akbarnama; face ours
    chandbibi=dict(MAN, turn=20, skin='#cc986c', age=22, wide=.89, jaw=.60, chin=.72, cheek=.96, nose=.80, hook=.08, nosew=.80, lip=1.25, lips='#b52a38', lipred=1., woman=1., lean=.03, brow=.68, beard=0., tache=0., over='mail', sleeve='#4f7f5c',
                   extra=dress(None, None, '#86b38a', bare_head, does(tresses, 5., 1.), does(tikka, 'jade'), does(veil, False, 'robe'), does(cloak, 'robe', (1,), 6.5), does(torque, .55, stones='jade'), does(pearls, 1), does(rings, 1.5, .28))),      # face open and a veil over the hair, as later Deccan paintings show her riding; mail because she fought in armour: Ferishta. Face and colours ours
    shivaji=dict(MAN, curl=.55, skin='#b8804f', age=36, wide=.92, jaw=.86, chin=1.05, nose=1.08, hook=.95, nosew=.88, lip=.95, lean=.75, brow=1.15, full=1., beard=1.15, long=.85, point=1.9, tache=1., over='coat', cloth='#d9cfba', red='#d69a2e', extra=lambda f, m: (dress(('dots', '#d9cfba', '#b0452a', '#1b1410', 3.6), None, '#b9651f', does(pearls, 1, drop=5.), does(cloak, 'robe', (1,), 7.), rings)(f, m))),      # after the portraits of the 17th century: long curved nose, large eyes, side whiskers, pointed beard
)


# ------------------------------------------------------------------ companions and opponents: a face, a hat, a coat. Of nearly all of them no likeness of their time is known; dress as their figures in the game
FACE = dict(
    broad=dict(wide=1.09, jaw=1.20, nose=.98, hook=.05, nosew=1.20, lip=1.2, lean=.2, brow=1.25), lean=dict(wide=.90, jaw=.90, chin=1.08, nose=1.08, hook=.85, nosew=.90, lip=.85, lean=1.05, brow=1.15), young=dict(wide=.95, jaw=.85, nose=.93, hook=.2, nosew=.93, lip=1.15, lean=.05, brow=.88),
    proud=dict(wide=.98, jaw=1.0, nose=1.08, hook=.75, nosew=.96, lip=.95, lean=.55, brow=1.3), soft=dict(wide=1.02, jaw=1.0, nose=.95, hook=.1, nosew=1.05, lip=1.2, lean=.05, brow=.95, cheek=1.1), hard=dict(wide=1.02, jaw=1.18, chin=1.2, nose=1.02, hook=.4, nosew=1.05, lip=.8, lean=.7, brow=1.4), steppe=dict(wide=1.06, jaw=1.02, cheek=1.35, nose=.88, hook=0., nosew=1.0, lip=.95, lean=.35, brow=.85))
BEARD = dict(none=dict(full=0., beard=.35), short=dict(full=1., beard=.85, long=.5), full=dict(full=1., beard=1.05, long=1.1), long=dict(full=1., beard=1.1, long=2.0), point=dict(full=1., beard=.9, long=.7, point=2.0))
GREY = dict(dark=.11, redness=.02); OLD = dict(dark=.07, redness=.0)
TALLER = dict(z=1.660, high=.42)


def low_wrap(f, col='gold'):
    """A gold band round the flat turban of the court."""
    lathe(f, 'gold_wrap', col, [(11.0, 5.6), (12.0, 6.0), (12.0, 7.2), (11.0, 7.6)], tilt=5.)


def fur_cap(f):
    """A felt cap with a broad brim of fur."""
    wave = lambda A, U: 1 + .025 * np.sin(37 * A + 9 * U) * np.sin(11 * A) + .015 * np.sin(61 * A - 7 * U); lathe(f, 'cap_felt', 'robe', [(9.8, 5.0), (9.7, 9.), (7.8, 13.), (4.4, 16.2), (1.2, 18.), (.1, 18.4)], tilt=2.2); lathe(f, 'cap_fur', 'fur', [(9.4, 3.9), (11.4, 4.2), (12.2, 5.6), (12.1, 7.4), (11.1, 8.7), (9.4, 8.9)], tilt=2.4, wave=wave, n=220); beads(f, 'cap_top', 'gold', [(-1, 0, 18.7)], .9)


def brow_band(f, col='robe', z=5.0):
    lathe(f, 'cloth_brow', col, [(9.7, z), (10.4, z + .4), (10.4, z + 2.0), (9.7, z + 2.4)], tilt=2.6)


def side_knot(f):
    """Hair wound to a knot on the crown, a gold ring round it: the south."""
    import portrait as P
    v, g = P.ball(np.zeros(3), 1., 26); v = v * (4.1, 3.9, 3.3) * (1 + .05 * np.sin(9 * np.arctan2(v[:, 1], v[:, 0])))[:, None] + (-1.5, 0, 15.2); f.solid['hair_knot'] = (f.carry(v), g, 'locks', dict(at=v)); lathe(f, 'gold_knot', 'gold', [(3.6, 12.3), (4.4, 12.7), (4.3, 13.6), (3.6, 13.9)], cx=-1.5, ry=.95)


def wound_knot(f):
    """King Nilaraja, as his figure in the game (heroes.py, knot_crown): the hair drawn up into a great knot high at the left front, a white and blue cloth wound round the head, a jewel over the brow, heavy earrings."""
    import portrait as P
    tresses(f, 6.0, 2.2, -3.6)
    for k, (mt, p) in enumerate((('linen', [(9.7, 4.6), (10.9, 5.0), (11.1, 6.2), (10.3, 7.2)]), ('blue', [(10.0, 6.8), (10.9, 7.3), (10.6, 8.7), (9.6, 9.4)]), ('linen', [(9.0, 8.8), (9.5, 9.3), (8.6, 10.8), (6.6, 12.0), (3.6, 12.8), (.1, 13.0)]))): lathe(f, 'cloth_wound%d' % k, mt, p, tilt=3.4)
    n = np.array([.40, .46, .79]); n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.)); u /= np.linalg.norm(u); w = np.cross(n, u); c = np.array([.8, 2.2, 10.4]); b = np.linspace(0, 2 * np.pi, 30)
    ring = lambda r, h: [c + n * h + r * (np.cos(t) * u + np.sin(t) * w) for t in b]; v, g = P.ball(np.zeros(3), 1., 34); t = np.arctan2(v[:, 1], v[:, 0]) + 1.1 * v[:, 2]; k = 1 + .085 * np.sin(7 * t); v = c + n * 6.2 + (v[:, :1] * u + v[:, 1:2] * w) * 5.7 * k[:, None] + v[:, 2:] * n * 5.4
    f.solid['hair_knot'] = (f.carry(v), g, 'locks', dict(at=v)); tubes(f, 'cloth_base', 'linen', [ring(4.3, 1.4)], 1.35); tubes(f, 'cloth_knot', 'blue', [ring(5.1, 3.4)], .95); tubes(f, 'gold_knot', 'gold', [ring(5.65, 5.0)], .55); beads(f, 'gold_top', 'gold', [c + n * 12.0], 1.05)
    lathe(f, 'gold_brow', 'gold', [(10.2, 3.9), (11.0, 4.2), (11.0, 4.9), (10.2, 5.2)], tilt=3.4); beads(f, 'gold_jewel', 'gold', [(10.3, 0, 7.6), (10.4, 0, 6.2), (9.9, 0, 9.0)], 1.35); beads(f, 'gem_jewel', 'ruby', [(11.6, 0, 6.9)], 1.0); rings(f, 1.3, .3)
    W = f.p['wide']; beads(f, 'gold_drops', 'gold', [(-.6, sd * 7.5 * W, -6.6) for sd in (1, -1)], 1.25)


def three_strings(f):
    """His three separate strings of beads, the skin showing between them, and the white cloth with a blue and gold edge over the left shoulder."""
    f.solid.pop('gold_edge', None); V = f.shell[0]
    def lie(y, z): d = np.hypot(V[:, 1] - y, V[:, 2] - z); q = np.where(d < 1.3)[0]; q = q if len(q) else d.argsort()[:4]; return np.array([V[q, 0].max() + .5, y, z])
    for i, (w, top, low, cols) in enumerate(((6.4, 151.6, 149.6, ('pearl',)), (8.4, 151.0, 146.2, ('gold', 'gold', 'gold', 'ruby')), (10.6, 150.6, 142.0, ('blue', 'pearl')))):
        y = np.linspace(-w, w, 60); q = np.stack([y, low + (top - low) * np.abs(y / w) ** 1.9], 1); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; at = np.arange(0, s[-1], 1.75); pts = [lie(np.interp(a, s, q[:, 0]), np.interp(a, s, q[:, 1])) for a in at]
        for c in sorted(set(cols)): beads(f, 'string%d_%s' % (i, c), c, [p for j, p in enumerate(pts) if cols[j % len(cols)] == c], .82, True)
    for name, mt, start, out in (('edge', 'blue', 7.4, 1.0), ('line', 'gold', 9.6, 1.7), ('cloth', 'linen', 11.2, 2.4)): cloak(f, mt, (1,), start, out); f.solid['cloth_' + name + '_over'] = f.solid.pop('cloth_cloak')


def short_curls(f, seed=6):
    """Short thick locks in the manner of the heads on the coins of Alexander's generals: single tufts over brow and ears, two that rise from the parting, and the royal band lying in the hair."""
    import portrait as P
    g = np.random.default_rng(seed); q_ = lambda z: np.sqrt(np.clip(1 - (np.maximum(np.asarray(z, float) - 3, 0) / 11.2) ** 2, .015, 1)); at = lambda a, z, r: np.stack([-1.2 + (9.4 * q_(z) + r) * np.cos(a), (7.6 * q_(z) + r) * np.sin(a), z + 0 * a], -1)
    low = lambda a: np.interp(np.abs(np.degrees(a)), (0, 45, 66, 80, 100, 180), (7.4, 6.6, 3.6, 2.6, -5., -6.8)); A, U = np.meshgrid(np.linspace(-np.pi, np.pi, 200, endpoint=False), np.linspace(0, 1, 50), indexing='ij'); Z = 14. + (low(A) - 14.) * U; V = at(A, Z, .35 + .12 * np.sin(23 * A + 2 * Z)).swapaxes(0, 1); f.solid['hair_under'] = (f.carry(V.reshape(-1, 3)), P.quads(50, 200, True), 'mane', dict(at=V.reshape(-1, 3))); L = ([], [])
    def lock(a, z, da, dz, w, up=.8, tip=0.):
        u = np.linspace(0, 1, 16); zz = z + dz * u + tip * u ** 3; c = at(a + da * np.sin(u * 1.7) / 1.0, np.minimum(zz, 14.0), .35 + up * np.sin(np.pi * np.minimum(u * 1.12, 1)) + .30 * u); T = np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
        L[int(g.random() < .42)].append(P.sweep(c, (np.cos(a), np.sin(a), .4), lambda s_, b: (w * .62 * np.clip(1.06 - s_ / T, .04, 1) ** .55 * np.cos(b), w * np.clip(1.06 - s_ / T, .04, 1) ** .55 * np.sin(b)), 9)[:2])
    for z, n, dz in ((13.7, 7, -1.9), (12.9, 12, -1.9), (11.6, 17, -1.7)):      # over the crown, down to the band
        for k in range(n): lock(2 * np.pi * (k + g.uniform(-.25, .25)) / n, z, g.choice((-1, 1)) * g.uniform(.16, .34), dz * g.uniform(.85, 1.1), g.uniform(.95, 1.25))
    for d in (-50, -37, -25, -13, 12, 24, 36, 49): lock(R(d + g.uniform(-3, 3)), 8.7, g.choice((-1, 1)) * g.uniform(.10, .24), -g.uniform(1.7, 2.9), g.uniform(.85, 1.1), .9)      # over the brow
    for s_ in (-1, 1): lock(R(4 * s_), 8.2, .30 * s_, 2.4, 1.0, 2.1, -2.3)      # the two that rise and fall aside
    for z in (8.6, 6.2, 3.8, 1.4, -1., -3.4):      # over the ears and down the neck
        for k in range(15):
            a = R(62) + (2 * np.pi - R(124)) * (k + g.uniform(.2, .8)) / 15
            if z - 2.4 > low((a + np.pi) % (2 * np.pi) - np.pi) - 1.2: lock(a, z, g.choice((-1, 1)) * g.uniform(.14, .30), -g.uniform(2.2, 3.1), g.uniform(.95, 1.25), .9)
    for k, m in enumerate(('mane', 'mane2')): v, h = P.join(L[k]); f.solid['hair_waves%d' % k] = (f.carry(v), h, m, dict(at=v))
    b = np.linspace(-np.pi, np.pi, 120, endpoint=False); V = np.stack([at(b, z + .5 * np.cos(b), r) for z, r in ((8.7, .5), (8.75, 1.15), (9.65, 1.15), (9.7, .5))], 0); f.solid['band_white'] = (f.carry(V.reshape(-1, 3)), P.quads(4, 120, True), 'white', dict(at=V.reshape(-1, 3)))


def one_lock(f, n=26, seed=3):
    """Chanakya: shaved but for one long lock at the back of the crown, that he leaves untied: single thin strands that lie close to the skull and end in a point beside the neck. No gold on him."""
    import portrait as P
    f.solid.pop('gold_edge', None); g = np.random.default_rng(seed); L = ([], [])
    way = np.array([(-4.4, 1.0, 10.8), (-5.4, 3.4, 11.1), (-6.4, 5.7, 9.2), (-6.6, 7.3, 5.6), (-6.0, 8.0, 1.4), (-5.2, 8.2, -3.2), (-4.6, 8.0, -7.6)]); wide = np.array([.35, .9, 1.15, 1.2, 1.1, .8, .35])
    for k in range(n):
        o = g.normal(0, .55, 3).clip(-1, 1); o[1] = abs(o[1]) * .8; c = P.curve(way + o * wide[:, None] + g.normal(0, .10, way.shape), 10); T = np.linalg.norm(np.diff(c, axis=0), axis=1).sum() * g.uniform(.82, 1.02)
        L[int(g.random() < .4)].append(P.sweep(c, (0, 1, .3), lambda s_, b: (.42 * np.clip(1.03 - s_ / T, .03, 1) ** .5 * np.cos(b), .42 * np.clip(1.03 - s_ / T, .03, 1) ** .5 * np.sin(b)), 8)[:2])
    for k, m in enumerate(('locks', 'ash')): v, h = P.join(L[k]); f.solid['hair_lock%d' % k] = (f.carry(v), h, m, dict(at=v))


def clay_beads(f):
    """Young Chandragupta: one string of clay and ivory beads."""
    f.solid.pop('gold_edge', None); V = f.shell[0]; y = np.linspace(-7.6, 7.6, 15); z = 147.0 + 4.4 * np.abs(y / 7.6) ** 1.9; pts = []
    for a, b in zip(y, z): d = np.hypot(V[:, 1] - a, V[:, 2] - b); q = np.where(d < 1.3)[0]; q = q if len(q) else d.argsort()[:4]; pts.append(np.array([V[q, 0].max() + .5, a, b]))
    beads(f, 'string_clay', 'clay', pts[::2], .85, True); beads(f, 'string_ivory', 'pearl', pts[1::2], .85, True)


def who(hat, face, beard_, skin, age, cloth, body='plain', two=None, robe=None, red='#a01a22', curl=.7, grey=None, parts=(), mail=False, **k):
    """One person. hat: turban, flat, helm (cloth round the steel), steel (gilt rim), hair, bare; body: plain, scale, plates, quilt, dots; robe: a shawl over the left shoulder or, with cloak in parts, over both."""
    P_ = list(parts); D = dict(MAN, skin=skin, age=age, curl=curl, red=red, tache=.9, over='mail' if mail else 'coat', **FACE[face], **BEARD[beard_]); D.update({None: {}, 'grey': GREY, 'old': OLD}[grey]); D['sleeve' if mail else 'cloth'] = cloth
    if hat == 'flat': D['low'] = True; P_.append(low_wrap)
    if hat in ('helm', 'steel'): D['hat'] = 'helm'
    if hat == 'steel': P_.append(does(circlet, 4.6, 10.4, 'ruby', 2.6))
    if hat == 'hair': P_ = [bare_head, tresses] + P_
    if robe and cloak not in P_: P_.append(does(cloak, 'robe', (1,), 6.5))
    b = None if body == 'plain' or mail else (body, cloth, two or '#d79a34', '#1b1410', 3.2); base = dress(b, None, robe, *P_)
    def go(f, m):
        import portrait as P
        for q, c in (('fur', '#5a3c24'), ('mane', '#6b3d18'), ('mane2', '#a56c30')): n = P.Mat(q); n.set(Base_Color=c, Roughness=.7); m[q] = n.m
        for q, c in k.get('paints', {}).items(): n = P.Mat(q); n.set(Base_Color=c, Roughness=.8); m[q] = n.m
        base(f, m)
        if hat in ('helm', 'steel'): soft_steel(f, m, k.get('metal', '#5a6068'))
        if hat == 'steel': f.solid.pop('cloth_turban', None); wider(f)
    D.update({q: v for q, v in k.items() if q not in ('metal', 'paints')}, extra=go); return D


GOLDS, STEELS = ('#f0c25c', '#a86a22'), ('#a9b4bb', '#5b6871'); tq = does(torque, .6); tr = does(torque, .7, stones='ruby'); one = does(pearls, 1)
CAST.update(
    alexander=who('bare', 'proud', 'none', '#cf9468', 30, '#c9a24a', 'plates', '#8a5a24', '#5a2a6a', parts=(bare_head, short_curls, cloak), beard=0., tache=0., full=0., dark=.5, redness=.6),      # clean shaven, hair rising over the brow, royal band: coins of his generals, from memory
    prince=who('turban', 'young', 'none', '#91582f', 24, GOLDS[0], 'scale', GOLDS[1], '#1f5a5e', red='#1f6a6e', curl=.2, parts=(front_knot, tr, rings)),
    kalingaking=who('turban', 'broad', 'full', '#84502e', 48, STEELS[0], 'plates', STEELS[1], '#1f5a4a', red='#1f6a4a', curl=.3, parts=(does(leaves, 5.4, 4.6, 13, 11.6), tr, rings, cloak), z=1.643, high=.388),
    muizz=who('helm', 'lean', 'point', '#c08c62', 38, '#c99a3a', 'plates', '#7a5a24', '#1c2630', red='#e4d8bc', metal='#c9962e', parts=(cloak, does(plumes, 'ink', ((-3, -1., 10.), (-4, 1., 10.)), high=8.))),
    govindrai=who('turban', 'broad', 'full', '#a86a40', 45, GOLDS[0], 'scale', GOLDS[1], '#86121f', red='#e8dcc0', parts=(does(leaves, 5.0, 3.6, 13, 11.6), tr, rings)),
    kadambavasa=who('turban', 'lean', 'full', '#a86538', 60, '#6b2a5a', 'quilt', '#d8a84a', red='#e8dcc0', grey='grey', curl=.2, parts=(tq, rings)),
    skanda=who('turban', 'hard', 'short', '#a86538', 40, '#e6d6b0', red='#c8501a', mail=True, parts=(tq, rings)),
    bhuvanaika=who('turban', 'soft', 'long', '#a87048', 66, GOLDS[0], 'scale', GOLDS[1], '#22387c', red='#d8a02c', grey='old', curl=.0, parts=(tr, rings)),
    nagarjuna=who('turban', 'proud', 'none', '#b0734a', 26, '#7a1a3a', red='#7a1a3a', mail=True, robe='#c8982c', parts=(tr, rings)),
    devabhata=who('turban', 'hard', 'short', '#a06238', 38, '#5a4630', red='#7d8a90', mail=True, curl=.0, parts=(rings,)),
    alha=who('turban', 'broad', 'full', '#a06238', 42, GOLDS[0], 'scale', GOLDS[1], '#1f5a4a', red='#1f6a5a', parts=(tr, rings)),
    udal=who('turban', 'young', 'none', '#b0703f', 27, '#b3241c', red='#d8981f', mail=True, curl=1., parts=(tr, rings)),
    achyuta=who('hair', 'young', 'none', '#a86a42', 28, '#c8742a', 'dots', '#f3e2b0', None, curl=.3, parts=(does(circlet, 4.8, 10.3), curls, tr, rings)),
    nagasena=who('hair', 'lean', 'none', '#96592f', 35, '#1f5a4a', 'dots', '#e0b85a', None, curl=.4, parts=(does(leaves, 4.6, 4.4, 13, 10.4), curls, tr, rings), z=1.643, high=.388),
    ganapati=who('turban', 'broad', 'full', '#84502e', 50, STEELS[0], 'scale', STEELS[1], '#5a2a6a', red='#5a2a6a', curl=.2, parts=(does(leaves, 5.4, 4.6, 13, 11.6, ('jade', 'pearl')), tr, rings), z=1.643, high=.388),
    harsha=who('hair', 'soft', 'none', '#b57a4a', 32, '#ddd0ae', 'dots', '#b9822a', '#7a2a6a', curl=.2, tache=.5, parts=(does(leaves, 4.6, 5.4, 13, 10.4), curls, one, rings), z=1.643, high=.388),      # a poet; tall crown and pearls are ours
    mangalesha=who('hair', 'hard', 'none', '#7d4a2b', 55, STEELS[0], 'scale', STEELS[1], '#22387c', grey='grey', curl=.4, parts=(tiers, tr, cloak, does(rings, 1.7, .32)), z=1.668, high=.425),
    chandragupta=who('turban', 'young', 'none', '#a5683c', 20, '#a5683c', robe='#e9e0c8', red='#ded3b6', curl=.0, tache=.0, beard=0., parts=(front_knot, clay_beads, rings), paints=dict(clay='#8a3a1c'), **TALLER),      # no likeness is known; turban after the oldest reliefs
    chandraguptaking=who('turban', 'proud', 'none', '#a5683c', 40, '#a5683c', robe='#e9e0c8', red='#e6dcc2', curl=.5, tache=1., parts=(front_knot, circlet, does(torque, .8, stones='ruby', rows=2), does(rings, 1.7, .32)), **TALLER),
    bhaddasala=who('turban', 'broad', 'none', '#7c4a2b', 50, '#5a3c26', 'scale', '#2c1c12', None, red='#3f5a2a', curl=.9, tache=1.2, parts=(front_knot, tq, does(rings, 1.6, .32))),
    chanakya=who('bare', 'lean', 'none', '#a5693f', 68, '#a5693f', robe='#e9e0c8', curl=.0, tache=0., beard=0., full=0., grey='grey', parts=(bare_head, one_lock, cloak), paints=dict(ash='#6f665e'), jaw=.90, cheek=1.25, hook=.8, lean=1.5),      # thin and not handsome, as the books say; face ours
    seleucus=who('bare', 'broad', 'none', '#d39c70', 53, '#c98a3a', 'plates', '#8a5a24', '#5a1430', parts=(bare_head, does(short_curls, 11), plain_neck, cloak), paints=dict(mane='#3b2a20', mane2='#5b4637'), beard=0., tache=0., full=0., dark=.45, jaw=1.2, nosew=1.1, hook=.45, brow=1.25, redness=.5),      # after his coins and the bronze head from Herculaneum said to be his, from descriptions
    nilaraja=who('hair', 'proud', 'none', '#8a5230', 34, '#8a5230', curl=.9, hair_='#3a2a22', parts=(wound_knot, three_strings), paints=dict(blue='#2f5cc4', linen='#f2e8d2'), **{**TALLER, 'z': 1.648, 'high': .43}),
    paranjothi=who('hair', 'broad', 'none', '#7d4a2a', 40, '#7d4a2a', robe='#a3201f', curl=.8, parts=(side_knot, does(torque, .8, stones='ruby', rows=2), does(rings, 1.7, .32)), **TALLER),
    bajirao=who('turban', 'lean', 'none', '#bb8052', 29, '#d9d0bc', robe='#d8661a', red='#e8721a', curl=.5, beard=.7, parts=(one, rings)),      # later pictures: a print after a painting of the 18th century, described only
    malharrao=who('turban', 'hard', 'none', '#8f5630', 38, '#c9b48a', 'quilt', '#8a4a1a', None, red='#a01a22', curl=.9, parts=(rings,)),
    ranojishinde=who('turban', 'proud', 'none', '#a06238', 34, '#c9b48a', 'quilt', '#2b3f6b', None, red='#2b4f8b', curl=.7, parts=(rings,)),
    nizam=who('turban', 'lean', 'full', '#c08c62', 57, '#2f6a44', robe=None, red='#6a1420', grey='old', curl=.0, parts=(one,)),      # portrait of about 1745, British Library, described only
    bazbahadur=who('flat', 'young', 'short', '#bd8558', 25, '#2f7a4a', 'dots', '#e0b85a', None, red='#e4d8bc', curl=.2, tache=.6, parts=(one, rings)),
    birnarayan=who('turban', 'young', 'none', '#b57a4e', 19, '#e8c040', red='#e0a820', mail=True, curl=.2, tache=.3, beard=.12, parts=(tq, rings)),
    khanofkara=who('helm', 'proud', 'full', '#c08a5e', 46, STEELS[0], 'plates', STEELS[1], '#22406b', red='#3a62a0', curl=.2, parts=(cloak,)),
    kelhana=who('turban', 'hard', 'short', '#a86a42', 44, '#8a2a1c', red='#d9a520', mail=True, parts=(tq, rings)),
    kirtipala=who('turban', 'young', 'none', '#b0734a', 30, '#1f5a4a', red='#2f7a5a', mail=True, curl=1., parts=(tq, rings)),
    dharavarsha=who('turban', 'proud', 'short', '#b57c4c', 38, '#7a1a1e', red='#d8641a', mail=True, parts=(tr, rings)),
    hakimkhan=who('helm', 'proud', 'full', '#b88155', 38, '#1f5c5e', red='#1f7a7e', mail=True, curl=.2),
    ramshah=who('turban', 'lean', 'long', '#b57c4c', 68, '#d9cfba', red='#d98a1e', mail=True, grey='old', curl=.4, parts=(one, rings)),
    jhala=who('turban', 'hard', 'full', '#a66b41', 50, '#e8a02c', 'quilt', '#a3461a', None, red='#e4d8bc', grey='grey', parts=(tq, rings)),
    ranapunja=who('hair', 'lean', 'none', '#7a4526', 40, '#7a4526', robe='#a5281a', curl=.6, parts=(brow_band, does(torque, .6, stones='pearl'), rings)),
    amarsingh=who('turban', 'young', 'none', '#b57a50', 24, '#d9cfba', robe='#c8501a', red='#d2561b', curl=.7, tache=.6, parts=(one, rings)),
    bhamashah=who('turban', 'soft', 'none', '#b57c50', 52, '#ddd0ae', 'dots', '#b9822a', None, red='#d98a1e', grey='grey', curl=.0, parts=(one,)),
    mansingh=who('flat', 'young', 'none', '#b97f52', 25, '#2f6b4a', red='#e4d8bc', mail=True, curl=.7, parts=(one, does(plumes, 'ink', ((4., 0, 9.),), high=8., wide=1.6), rings)),
    mujahidbeg=who('helm', 'steppe', 'point', '#c89668', 36, STEELS[0], 'plates', STEELS[1], None, red='#22406b', curl=.0),
    surjanhada=who('turban', 'soft', 'none', '#b07a4c', 44, '#1c6470', red='#8a1f3a', curl=1.0, tache=1.0, parts=(does(torque, .7), pearls, rings)),      # Bundi, holder of Ranthambore until 1569; no likeness of his time known to us
    jaimal=who('turban', 'proud', 'full', '#b57c4c', 60, '#e4d8bc', red='#f0a020', mail=True, grey='grey', parts=(tr, rings)),
    patta=who('helm', 'young', 'none', '#bd8152', 18, '#e8861c', red='#e8861c', mail=True, curl=.1, tache=.18, beard=.1, parts=(tr, rings)),
    jagannath=who('flat', 'hard', 'none', '#b57c4c', 34, '#7a1a1e', red='#a5281a', mail=True, curl=.9, parts=(one, rings)),
    # the later battles of Chhatrapati Shivaji Maharaj, 1670 to 1674: no likeness of any of the six is known to us
    prataprao=who('turban', 'proud', 'none', '#94582f', 40, '#d9731c', 'quilt', '#8a2f12', None, red='#efe8d8', curl=1.0, parts=(tq, rings)),
    ikhlaskhan=who('helm', 'young', 'none', '#c8956a', 24, '#8fb7ae', red='#8a2430', mail=True, curl=.0),
    daudkhan=who('turban', 'hard', 'full', '#b07c50', 60, '#6a2a1c', red='#e0cfa2', mail=True, robe='#6a2a1c', grey='grey', curl=.0, parts=(tr,)),
    suryajikakde=who('turban', 'broad', 'short', '#8f5630', 46, '#9a3f22', 'quilt', '#d8b27a', None, red='#ece0c4', curl=.6, parts=(tq,)),
    kondaji=who('turban', 'lean', 'none', '#8a5230', 34, '#263a52', red='#7a2f1c', curl=.7, parts=(rings,)),
    annajidatto=who('turban', 'soft', 'none', '#b07a4c', 52, '#b07f28', robe='#8a1f22', red='#f1ead8', grey='grey', curl=.0, parts=(pearls, one)),
    # Umrani, Nesari and Ponda, 1673 to 1675: no likeness of these four is known to us
    bahlolkhan=who('turban', 'hard', 'full', '#bd8a5c', 46, '#4a2a52', red='#e2cfa0', mail=True, curl=.0, parts=(tr,)),
    hambirrao=who('turban', 'broad', 'none', '#9a6036', 42, '#e6d8b8', red='#e07a1c', mail=True, curl=1.0, parts=(tq, rings)),
    anandrao=who('turban', 'young', 'short', '#a5683e', 30, '#2f5078', 'quilt', '#a9c0d6', None, red='#d9a02c', curl=.6, parts=(rings,)),
    muhammadkhan=who('turban', 'proud', 'full', '#b98256', 56, '#35543c', 'quilt', '#c9b26a', None, red='#e8dcc0', grey='grey', curl=.0, parts=(tr,)),
    kanhoji=who('turban', 'broad', 'none', '#94582f', 58, '#ddd2ba', robe='#8a1f22', red='#8a1f22', grey='grey', curl=.5, parts=(tq, rings)),
    moropant=who('turban', 'soft', 'none', '#a86c40', 40, '#86a9c6', robe='#d8ccb0', red='#c8301f', curl=.3, tache=.5, parts=(rings,)),
    netaji=who('turban', 'lean', 'short', '#a06238', 36, '#d6c8a4', 'quilt', '#9a5522', None, red='#c8501a', curl=.9, parts=(rings,)),
    fazlkhan=who('turban', 'young', 'short', '#b98052', 28, '#1f3a70', red='#e4d8bc', mail=True, curl=.3),
    bajiprabhu=who('turban', 'broad', 'none', '#94582f', 45, '#c98a2e', 'quilt', '#7a3a16', None, red='#a5281a', grey='grey', curl=.2, parts=(tq, rings)),
    firangoji=who('turban', 'hard', 'short', '#8a5230', 58, '#9a5f30', 'quilt', '#e0b878', None, red='#2b3f6b', grey='grey', parts=(rings,)),
    murarbaji=who('turban', 'lean', 'none', '#9a6238', 40, '#d9cfba', red='#7a1a1e', curl=.8, parts=(rings,)),
    dilerkhan=who('helm', 'hard', 'full', '#c08a5e', 45, STEELS[0], 'plates', STEELS[1], None, red='#4c6b34', curl=.2),
    shaistakhan=who('turban', 'soft', 'full', '#c08a5e', 57, '#a7c79a', red='#efe6d2', low=True, grey='grey', curl=.0, parts=(one,)),
    tanaji=who('turban', 'hard', 'none', '#94582f', 42, '#c07c28', red='#7a1a1e', mail=True, curl=1., tache=1.15, parts=(tq, rings)),
    suryaji=who('turban', 'broad', 'none', '#94582f', 36, '#4c6b34', red='#e0d2b0', curl=.1, parts=(rings,)),
    udaybhan=who('helm', 'proud', 'full', '#b57c4c', 44, '#d9a520', 'quilt', '#8a4a1a', None, red='#d9a520', parts=(rings,)),
    kartalabkhan=who('helm', 'steppe', 'point', '#cf9e6e', 42, '#3d6da0', red='#c9b48a', mail=True, curl=.0),
    rustamzaman=who('turban', 'broad', 'full', '#b57c4c', 48, '#1f5a4a', mail=True, curl=.4),
    muhammadshah=who('bare', 'steppe', 'none', '#cf9e6e', 34, '#3d6da0', 'dots', '#e8c46a', '#8a1f22', curl=.0, tache=.6, beard=.1, parts=(bare_head, does(tresses, 5., .5, top=11.), fur_cap), **TALLER),
    virama=who('hair', 'young', 'none', '#a86a40', 25, '#d9cfba', robe='#2f5a3a', mail=True, curl=.8, parts=(knot, tq, rings), z=1.655, high=.41),
    nusratkhan=who('helm', 'soft', 'full', '#bf8d60', 45, '#b98a3a', 'plates', '#7a4a1a', None, red='#6e1f2c', metal='#8a6a2e', curl=.0),
    jaja=who('turban', 'lean', 'short', '#a86c40', 60, '#34496b', 'quilt', '#93a7c4', None, red='#dccfae', grey='grey', curl=.0, parts=(rings,)),
    ratipala=who('turban', 'proud', 'point', '#b57c4c', 42, '#1f5a4a', 'quilt', '#d8c48a', None, red='#d9a520', parts=(tq, rings)),
    ranamalla=who('turban', 'broad', 'short', '#a06238', 52, '#7a4a26', 'quilt', '#d8b27a', None, red='#8a1f22', grey='grey', curl=.0, parts=(rings,)),
    alauddin=who('turban', 'hard', 'full', '#c08a5e', 35, '#3a2230', 'quilt', '#d8ae48', None, red='#e4d8bc', curl=.0, parts=(tq,)),
    ulughkhan=who('helm', 'lean', 'full', '#bd8a5c', 38, '#8d9aa3', 'plates', '#4c5a66', '#7a1c1e', curl=.3, parts=(cloak,)),
    ibrahimlodi=who('helm', 'young', 'short', '#b98052', 33, '#31517a', red='#e4d8bc', mail=True, curl=.0, parts=(tr,)),
    medini=who('turban', 'hard', 'none', '#a86a42', 48, '#6e1f2c', red='#6e1f2c', mail=True, grey='grey', curl=1., parts=(tq, rings)),
    mahmudkhalji=who('turban', 'soft', 'short', '#b57c4c', 32, '#6e1f2c', 'dots', '#e0b85a', None, red='#d8a02c', curl=.3, parts=(one,)),
    hasankhan=who('turban', 'broad', 'full', '#a8703f', 48, '#2d2b38', red='#d8c498', curl=.4),
    ajja=who('turban', 'proud', 'none', '#b07646', 50, '#e4d8bc', red='#a5281a', mail=True, grey='grey', parts=(tr, rings)),
    babur=who('turban', 'steppe', 'point', '#c89668', 44, '#2c5a4c', robe=None, red='#efe6d2', curl=.0, tache=.6, low=True, parts=(does(plumes, 'ink', ((3., 0, 10.),), high=7., wide=1.4),)),      # slim, short dark beard: paintings for the Baburnama, about 1590, from memory
    humayun=who('helm', 'young', 'none', '#c89668', 19, STEELS[0], 'plates', STEELS[1], '#6a2a5a', red='#d8a02c', curl=.0, tache=.3, beard=.1, parts=(cloak,)),
    murad=who('flat', 'young', 'none', '#c08a5e', 25, '#8a3a6a', 'dots', '#e8c46a', None, red='#c8501a', curl=.0, tache=.45, parts=(one,)),
    suhail=who('turban', 'broad', 'none', '#5a3524', 45, '#e6dcc6', mail=True, robe='#8a5a1e', curl=.1, parts=(tq,)),
    rahim=who('flat', 'lean', 'short', '#bd8558', 41, '#e0cfa2', 'dots', '#9a3a2a', None, red='#2f6a7a', curl=.0, tache=.6, parts=(one,)),
    # the campaign of Padshah Akbar; dress and colours as his people's figures in the game. Akbar: round face, thin moustache, small flat turban, plain white coat, as the paintings of the Akbarnama show him, from memory; the others: faces ours
    akbar=who('flat', 'soft', 'none', '#c4925f', 28, '#f4eee0', red='#f3ecdc', curl=.15, parts=(does(pearls, 2), does(torque, .5, stones='ruby'), lambda f: f.strands.pop('plume', None), does(plumes, 'ink', ((8.2, 0, 7.6),), high=9., wide=2.2, lean=-.9))),
    akbarboy=who('flat', 'young', 'none', '#cf9e6e', 25, '#b3241c', 'quilt', '#7a1420', red='#f3ecdc', curl=0., parts=(one, lambda f: f.strands.pop('plume', None), does(plumes, 'ink', ((8.2, 0, 7.6),), high=6.5, wide=1.7, lean=-.9))),
    bairamkhan=who('turban', 'proud', 'short', '#c9976a', 55, '#5a2434', red='#f1e9d6', mail=True, robe='#5a2434', grey='grey', curl=0., parts=(tq,)),
    duda=who('turban', 'lean', 'none', '#a86e40', 25, '#e8c868', 'quilt', '#b3241c', None, red='#b3241c', curl=.6, parts=(tq, one, rings)),
    bhoj=who('turban', 'soft', 'none', '#bd8654', 25, '#a9c9b0', 'dots', '#e07a1c', None, red='#e8862a', curl=0., parts=(one, rings)),
    aliquli=who('helm', 'steppe', 'point', '#cf9e6e', 36, '#2f5f56', 'quilt', '#c9a452', None, red='#2f5f56', curl=0.),
    samrathemu=who('helm', 'proud', 'short', '#a86c42', 50, '#e0901c', red='#e8862a', mail=True, robe='#8e1f2c', curl=.9, parts=(does(torque, .7, stones='ruby', rows=2), does(pearls, 1), rings)),
    # the nobles of Sultan Ibrahim Lodi, Gujarat's general and two of Babur's own: no likeness known of any of them
    makhan=who('helm', 'broad', 'full', '#b57c4e', 46, '#5a2430', red='#e4d8bc', mail=True, curl=.1, parts=(tr,)),
    farmuli=who('turban', 'soft', 'full', '#b98456', 52, '#7a4a1c', 'dots', '#e8d4a0', None, red='#e8dcc0', grey='grey', curl=.2, parts=(one,)),
    maruf=who('turban', 'lean', 'long', '#b07a4e', 68, '#41506a', robe='#6a5a48', red='#efe8d8', grey='old', curl=.0),
    husain=who('turban', 'proud', 'short', '#b98456', 66, '#24345c', robe='#24345c', grey='old', curl=.0),
    asafkhan=who('flat', 'lean', 'point', '#b98254', 50, '#efe4cc', 'dots', '#2f6a5a', None, red='#8a2430', grey='grey', curl=.0, parts=(one,)),
    abdulaziz=who('helm', 'steppe', 'none', '#cb9a6c', 31, STEELS[0], 'plates', STEELS[1], '#2a4a7a', red='#9a2a20', curl=.0, tache=.55, parts=(cloak,)),
    mahdi=who('turban', 'steppe', 'full', '#c99a6e', 43, '#6a3a20', 'quilt', '#d8a848', None, red='#e6dcc4', curl=.0, low=True),
    # Rani Naiki Devi of Gujarat: no likeness known; dress in the manner of her time, ours
    naiki=dict(MAN, turn=8, skin='#bd8558', age=28, wide=.93, jaw=.68, chin=.78, cheek=1.0, nose=.86, hook=.22, nosew=.84, lip=1.3, lips='#ab2430', lipred=1., woman=1., beard=0., tache=0., over='coat', lean=.08, brow=.9, cloth='#e0a93a',
               extra=dress(('dots', '#e0a93a', '#a5262a', '#1b1410', 3.2), None, '#a5262a', bare_head, does(tresses, 5., 1.), tikka, does(veil, False, 'robe'), does(torque, .6, stones='ruby'), does(rings, 1.7, .32))),
    # Rai Bagan, who commanded for the Mughals: no likeness known; helmet and mail under a blue shawl, ours
    raibagan=dict(MAN, skin='#b67c4e', turn=20, age=44, wide=.96, jaw=.76, chin=.86, cheek=1.05, nose=.94, hook=.45, nosew=.88, lip=1.1, lips='#a33238', lipred=.85, woman=1., beard=0., tache=0., hat='helm', over='mail', sleeve='#2c4670', red='#e2d3ae', lean=.5, brow=1.05, dark=.6,
                  extra=lambda f, m: (dress(None, None, '#2c4670', does(tresses, 4.4, 1., top=9.5), does(torque, .5), does(cloak, 'robe', (1,), 6.5), does(rings, 1.5, .28))(f, m), soft_steel(f, m), wider(f))))
# the campaign of Emperor Krishnadevaraya: dress as tools/blender/vijaya.py; the emperor's cap after the bronze at Tirumala, his build after Paes, both at second hand; every face is ours
CAST.update(
    krishnadevaraya=who('turban', 'broad', 'none', '#b5794a', 42, '#efe6d2', 'dots', '#c98f28', None, curl=1.0, tache=1.05, parts=(does(torque, .7, stones='ruby', rows=2), does(pearls, 1), does(rings, 1.6, .32))),
    timmarasu=who('turban', 'lean', 'none', '#a5693f', 68, '#a5693f', robe='#e6ddc8', grey='old', curl=.0, tache=1.2, parts=(lambda f: f.solid.pop('gold_edge', None), does(rings, 1.2, .24))),
    mahmudbahmani=who('turban', 'soft', 'short', '#c9976a', 39, '#e0aa2c', 'dots', '#fff0c0', '#1c8f8a', red='#f3ecdc', curl=.0, tache=.6, parts=(does(leaves, 4.2, 4.6, 15, 12.7, ('jade', 'pearl')), does(plumes, 'white', ((6., -1.6, 16.), (6., 0., 16.6), (6., 1.6, 16.)), high=7.5, wide=2.4, lean=-.5), does(torque, .7, stones='jade'), pearls)),
    yusufadil=who('turban', 'proud', 'long', '#c89468', 59, STEELS[0], 'plates', STEELS[1], '#1d2747', red='#dcc48e', grey='grey', curl=.0, parts=(cloak,), paints=dict(thread='#a8894e')),
    ismailadil=who('turban', 'young', 'short', '#c58f62', 22, '#c99a3a', red='#e2cc98', mail=True, robe='#1f6f7a', curl=.0, tache=.5, parts=(tr, does(plumes, 'white', ((11.2, 0., 12.0),), high=9.5, wide=2.2, lean=-.55))),
    virabhadra=who('hair', 'young', 'none', '#a86c42', 24, '#1f6a72', 'quilt', '#7fb7b4', None, curl=.4, tache=.5, parts=(wound_knot, does(circlet, 4.8, 10.3, 'jade'), tq, does(rings, 1.7, .32)), paints=dict(blue='#8e1f16', linen='#e6b02a'), **{**TALLER, 'z': 1.648, 'high': .43}),
    rautaraya=who('turban', 'hard', 'full', '#8a5230', 62, '#a5835a', 'plates', '#4a3826', '#c98a24', red='#7a2a1c', grey='grey', curl=.2, parts=(does(torque, .8, stones='ruby'), rings)),
    figueiredo=who('helm', 'lean', 'full', '#d9a27a', 38, '#6a1f22', 'quilt', '#d8a24a', None, curl=.3, redness=.5, metal='#7d878d'))
# So that a row of them is not one man with many turbans: what sets each of these apart, over his kind of face. turn: how far the head looks aside.
for k_, v_ in dict(
        birnarayan=dict(age=19, wide=.94, jaw=.78, chin=.86, nose=.90, lip=1.25, beard=0., tache=.12, full=0., turn=20, brow=.8, skin='#b97f52', dark=1.),
        udal=dict(age=22, wide=.98, jaw=.92, nose=.92, nosew=1.15, lip=1.3, beard=.05, tache=.55, turn=5, skin='#96592f'), alha=dict(wide=1.12, jaw=1.28, nosew=1.35, nose=.94, lip=1.3, long=1.8, turn=20, skin='#94562f'),
        kelhana=dict(wide=.99, jaw=1.10, nose=1.14, hook=1.0, beard=1.1, long=.5, tache=.8, turn=6), kirtipala=dict(age=24, wide=.90, jaw=.86, nose=1.06, hook=.7, nosew=.84, beard=.1, tache=.5, turn=22, skin='#c08a5e'), dharavarsha=dict(age=46, wide=1.05, jaw=1.05, cheek=1.2, nose=.96, hook=.2, beard=1.2, long=1.4, tache=1.1, turn=9, skin='#a66c42'),
        kadambavasa=dict(wide=.88, nose=1.14, hook=.9, long=2.2, turn=21), jhala=dict(wide=1.06, cheek=1.2, nose=.96, hook=.1, nosew=1.2, long=.9, turn=7), bhamashah=dict(wide=1.12, jaw=1.12, cheek=1.35, chin=.9, nosew=1.25, tache=0., beard=0., turn=20, brow=.8), jaimal=dict(wide=.95, nose=1.12, hook=1.0, long=1.9, tache=1.1, turn=5),
        kanhoji=dict(wide=1.10, jaw=1.25, nosew=1.3, tache=1.2, turn=21, skin='#855026'), bajiprabhu=dict(wide=1.12, jaw=1.32, chin=1.15, nose=.92, nosew=1.35, tache=1.1, curl=1., turn=6, grey=None, skin='#8b5029'), firangoji=dict(wide=.93, cheek=.9, nose=1.12, hook=.9, beard=1.2, long=1.3, turn=20),
        fazlkhan=dict(age=24, wide=.93, jaw=.86, nose=1.05, hook=.6, beard=.5, tache=.4, turn=6, skin='#c69469'), dilerkhan=dict(wide=1.10, jaw=1.2, cheek=1.15, nose=1.10, hook=.8, nosew=1.1, long=1.6, turn=21), shaistakhan=dict(wide=1.08, cheek=1.3, chin=.9, nose=1.02, long=1.6, tache=.7, turn=8, skin='#c08a5e', dark=.03, redness=0.),
        udaybhan=dict(wide=1.0, jaw=1.12, nose=1.0, hook=.3, beard=.3, full=0., tache=1.35, curl=1., turn=4), kartalabkhan=dict(age=37, cheek=1.45, nose=.86, tache=.45, turn=22), rustamzaman=dict(wide=1.05, jaw=1.25, nosew=1.2, long=1.9, turn=8, skin='#a86e42'), nusratkhan=dict(wide=1.12, cheek=1.35, nose=.92, tache=.5, long=.7, turn=21),
        jaja=dict(wide=.89, jaw=.88, nose=1.14, hook=.6, beard=1.1, long=.9, turn=6), ranamalla=dict(wide=1.03, jaw=1.10, nose=.94, nosew=1.3, beard=0., full=0., tache=1.1, turn=22, grey=None), alauddin=dict(wide=.98, jaw=1.02, nose=1.10, hook=.95, nosew=.92, beard=1.2, long=1.0, tache=.8, turn=21), ulughkhan=dict(wide=.94, nose=.98, hook=.3, beard=.9, long=.5, turn=5, skin='#cb9a6c'),
        ibrahimlodi=dict(age=30, wide=1.04, cheek=1.2, nose=1.0, beard=.7, long=.4, tache=.5, turn=21), medini=dict(wide=1.05, jaw=1.22, nose=1.04, hook=.1, tache=1.25, turn=7, grey=None), ajja=dict(age=58, wide=.92, jaw=.95, nose=1.16, hook=1.0, tache=1.2, curl=0., turn=21), makhan=dict(wide=1.13, cheek=1.25, nose=.94, nosew=1.3, long=1.7, turn=7),
        farmuli=dict(wide=1.14, jaw=1.15, cheek=1.4, chin=.88, nosew=1.25, long=.8, turn=22), maruf=dict(wide=.90, nose=1.12, long=2.4, turn=5), asafkhan=dict(wide=.90, nose=1.04, hook=.5, turn=22, point=2.6), mangalesha=dict(wide=1.04, nosew=1.35, nose=.94, lip=1.3, turn=20)).items():
    if v_.pop('grey', 1) is None: CAST[k_].pop('dark', None); CAST[k_].pop('redness', None)
    CAST[k_].update(v_)
# What each man of a group that looked alike wears and how his face differs. hat_: kind and measures of the headgear; cap: colour of the cap inside; tall, thick: length and width of the whole face; look: how the eyes are painted (open, narrow, heavy, deep); brows: their colour at this size
hg = lambda kind, **k: (kind, k); BLACK, WHITE_, GREY_ = (26, 17, 14), (206, 196, 182), (128, 112, 100)
for k_, v_ in dict(
        krishnadevaraya=dict(hat_=hg('kullayi'), cap='#e8861c', wide=1.08, jaw=1.1, cheek=1.05, beard=0., full=0., tall=.98, thick=1.09, turn=12, look='open', brows=BLACK), timmarasu=dict(hat_=hg('kullayi', h=.62, trim='white'), cap='#efe8d8', beard=0., full=0., tache=1.2, tall=1.06, thick=.90, turn=17, look='heavy', brows=WHITE_),
        mahmudbahmani=dict(hat_=hg('ball', h=1.05, w=1.04, leaf=True), tall=.97, thick=1.05, turn=8, look='heavy', brows=BLACK), yusufadil=dict(hat_=hg('taj', trim='thread'), cap='#6e171c', nose=1.12, hook=.9, tall=1.08, thick=.94, turn=19, look='deep', brows=GREY_),
        ismailadil=dict(hat_=hg('taj', h=.96, roll=-5), cap='#7a1a20', wide=.92, jaw=.85, beard=.6, long=.35, tall=1.0, thick=.92, turn=6, look='open', brows=BLACK), rautaraya=dict(hat_=hg('pagh', h=.90, w=1.06, roll=7), wide=1.05, jaw=1.2, nosew=1.15, tall=1.02, thick=1.06, turn=9, look='narrow', brows=GREY_),
        figueiredo=dict(hat_=hg('sallet'), hat='helm', metal_='#8e999f', drop_=('cloth_hang',), nose=1.1, hook=.4, tall=1.05, thick=.94, turn=16, look='open', brows=(58, 36, 20)),
        # the campaign of Padshah Akbar
        akbar=dict(eyes=.10, short=4.7, fine=.7, woman=.45, wide=1.06, jaw=.92, chin=.88, cheek=1.05, nose=.92, hook=.2, nosew=.95, lip=1.2, lean=0., brow=.8, beard=0., full=0., tache=.55, curl=.5, tall=.93, thick=1.05, turn=19, look='open'),
        akbarboy=dict(child=1., eyes=.24, fine=.4, woman=1., wide=.92, jaw=.58, chin=.68, cheek=.92, nose=.72, hook=0., nosew=.80, lip=1.2, lean=0., brow=.55, beard=0., full=0., tache=0., tall=.88, thick=1.0, turn=21, look='open', high=.392, z=1.644),
        bairamkhan=dict(hat_=hg('ball', w=.90, h=.96), wide=.96, jaw=1.0, nose=1.12, hook=.7, beard=1.2, long=.8, tache=1., tall=1.05, thick=.97, turn=17, look='heavy', brows=GREY_), aliquli=dict(hat_=hg('fluted', h=1.0, w=.97), cheek=1.45, jaw=1.1, beard=.9, long=.8, tache=.9, tall=1.0, thick=1.02, turn=8, look='narrow', brows=BLACK),
        samrathemu=dict(hat_=hg('cone', h=.92, trim='turban'), metal_='#c9922e', wide=1.06, jaw=1.15, nose=1.04, hook=.5, beard=.9, long=.4, tache=1.3, dark=.9, tall=1.02, thick=1.05, turn=15, look='open', brows=BLACK),
        duda=dict(hat_=hg('pagh', h=.90, w=.95, roll=10), wide=.90, jaw=.88, nose=1.10, hook=.9, beard=0., full=0., tache=.6, tall=1.07, thick=.92, turn=7, look='deep', brows=BLACK), bhoj=dict(hat_=hg('ball', h=.80, w=.86), child=.7, eyes=.12, woman=.5, fine=.7, wide=1.02, jaw=.82, chin=.85, cheek=1.05, nose=.88, hook=.05, beard=0., full=0., tache=0., tall=.93, thick=1.0, turn=21, look='open'),
        # Bijapur and the Deccan
        suhail=dict(hat_=hg('deccan', h=1.04), red='#ece4d2', skin='#5a3524', age=45, wide=1.0, jaw=.96, cheek=1.3, chin=1.05, nose=.90, hook=0., nosew=1.42, lip=1.5, lips='#6b3830', lean=.1, brow=1.0, beard=0., tache=0., full=0., tall=1.05, thick=1.0, turn=16, look='open', brows=BLACK),
        rustamzaman=dict(hat_=hg('deccan', h=.90, w=1.08, roll=-7), red='#2f6a4a', skin='#a86e42', wide=1.10, jaw=1.3, nose=1.0, hook=.5, nosew=1.3, long=2.1, turn=8, tall=.95, thick=1.08, look='heavy', brows=BLACK),
        fazlkhan=dict(hat_=hg('deccan', h=1.18, w=.94, lean=.12), red='#5f86b8', age=24, wide=.90, jaw=.82, nose=1.06, hook=.6, full=0., beard=.35, tache=.5, turn=20, tall=1.03, thick=.92, look='open'),
        nizam=dict(hat_=hg('deccan', h=1.26, lean=.16), wide=.88, jaw=.86, nose=1.14, hook=.9, long=1.7, tall=1.10, thick=.91, turn=19, look='heavy', brows=WHITE_),
        # the Khaljis and their time
        alauddin=dict(hat_=hg('kulah', h=.86), cap='#b98a2e', tall=1.02, thick=1.0, look='heavy', brows=BLACK),
        ulughkhan=dict(hat_=hg('cone'), age=35, skin='#c08c60', wide=.92, jaw=.9, nose=1.14, hook=1.0, nosew=.9, beard=1.1, long=.8, tall=1.06, thick=.93, turn=20, look='deep', brows=BLACK),
        nusratkhan=dict(hat_=hg('fluted'), tall=.93, thick=1.10, beard=.9, long=.4, tache=.5, look='narrow'),
        mahmudkhalji=dict(hat_=hg('kulah', h=.90, w=.97, roll=6), cap='#2f6a4a', red='#ece4d2', wide=.92, jaw=.88, nose=1.06, hook=.55, beard=1.1, long=.9, tache=.7, curl=0., tall=1.05, thick=.94, turn=8, look='open'),
        bazbahadur=dict(hat_=hg('kulah', h=.80, w=1.0, roll=-8), cap='#c9983a', red='#2f7a4a', beard=.8, long=.35, tall=1.0, thick=.95, turn=21, look='open'),
        # the Lodi court and the Afghans
        husain=dict(hat_=hg('afghan'), cap='#7a1f26', red='#ece4d2', wide=1.0, jaw=1.0, nose=1.10, hook=.8, long=.95, beard=1.5, dark=.02, tall=1.04, thick=1.0, turn=11, look='heavy', brows=WHITE_, redness=0.),
        maruf=dict(hat_=hg('afghan', h=1.10, w=.95), cap='#41506a', red='#cfc3a8', tall=1.11, thick=.90, look='deep', brows=WHITE_),
        hasankhan=dict(hat_=hg('afghan', h=.86, w=.98, roll=-6), cap='#7a4a1c', red='#4a4250', skin='#c48f5e', wide=1.10, jaw=1.3, nosew=1.2, tache=0., beard=1.2, long=1.3, tall=.97, thick=1.07, turn=6, look='narrow', brows=BLACK),
        farmuli=dict(hat_=hg('ball', w=.88), tall=.94, thick=1.12, look='heavy', brows=GREY_), makhan=dict(hat_=hg('coif'), tall=.98, thick=1.08, look='deep', brows=BLACK),
        dilerkhan=dict(hat_=hg('pot'), cap='white', tache=1.3, curl=.8, tall=1.04, thick=1.06, look='deep', brows=BLACK),
        # from beyond the passes
        babur=dict(hat_=hg('timur', h=.92), cap='#26406b', wide=.96, cheek=1.2, nose=.98, beard=.9, tall=1.04, thick=.95, turn=20, look='narrow'), mahdi=dict(hat_=hg('timur', h=1.10, w=1.05), cap='#7a2a1c', wide=1.12, cheek=1.4, jaw=1.15, long=1.9, tall=.96, thick=1.10, turn=6, look='narrow', brows=BLACK),
        mujahidbeg=dict(hat_=hg('fluted', h=.92, w=.96), cheek=1.4, wide=1.0, beard=.5, full=0., tache=.7, tall=1.0, thick=.98, turn=7, look='narrow'), kartalabkhan=dict(hat_=hg('timur', h=.8), cap='#3d6da0', tall=.95, thick=1.04, look='narrow'),
        abdulaziz=dict(hat_=hg('pot', h=.95), cap='ink', tall=1.03, thick=1.05, turn=8, beard=0., look='narrow', brows=BLACK), khanofkara=dict(hat_=hg('cone', h=.86, w=1.05), wide=1.08, jaw=1.1, nose=1.08, hook=.8, long=1.9, tall=1.0, thick=1.05, turn=8, look='heavy', brows=BLACK),
        hakimkhan=dict(hat_=hg('coif'), wide=.94, jaw=.92, nose=1.12, hook=.9, beard=1.1, long=.7, tall=1.06, thick=.94, turn=20, look='open'),
        # the Rajputs of the older time
        skanda=dict(hat_=hg('cone', h=.95), hat='helm', trim_=1, wide=1.02, beard=0., full=0., tache=1.2, curl=.8, tall=1.05, thick=1.0, turn=7, look='deep', brows=BLACK), devabhata=dict(hat_=hg('coif'), hat='helm', wide=1.08, jaw=1.3, nosew=1.25, tall=.95, thick=1.08, turn=19, look='narrow', brows=BLACK),
        kelhana=dict(hat_=hg('ring'), tall=1.06, thick=.98, look='deep'), udal=dict(hat_=hg('ring', w=.96, roll=8), tall=.96, thick=1.0, look='open'), nagarjuna=dict(hat_=hg('pagh', h=.86, w=.95), wide=.88, jaw=.78, nose=.96, beard=0., tache=.3, tall=1.0, thick=.91, turn=20, look='open'),
        kirtipala=dict(hat_=hg('pagh', roll=8), tall=1.05, thick=.92, look='open'), dharavarsha=dict(hat_=hg('ball', h=.9, w=.91), tall=.97, thick=1.06, look='deep', brows=BLACK), kadambavasa=dict(hat_=hg('ball', w=.92), tall=1.11, thick=.89, look='deep', brows=WHITE_),
        jaja=dict(hat_=hg('ring', w=1.03, roll=-5), hair_='#a89a8a', tall=1.08, thick=.92, look='heavy', brows=GREY_), ratipala=dict(hat_=hg('pagh', h=.80, w=1.06, roll=-9), wide=1.02, cheek=1.2, nose=1.10, hook=.8, turn=19, tall=.98, thick=1.02, look='narrow', brows=BLACK),
        ranamalla=dict(hat_=hg('pagh', h=1.06), tall=.97, thick=1.09, look='heavy', brows=BLACK), govindrai=dict(hat_=hg('cone', h=1.0), hat='helm', wide=1.02, jaw=1.1, beard=.9, long=.4, tache=1.2, curl=.9, tall=1.03, thick=1.02, turn=20, look='open', brows=BLACK, drop_=('gold_leaves', 'gold_band', 'gem_a', 'gem_b')),
        # Mewar and its friends
        surjanhada=dict(hat_=hg('pagh', h=.98, w=1.0, roll=5), wide=1.0, jaw=1.04, chin=1.05, cheek=1.05, nose=1.06, hook=.45, brow=1.05, beard=0., full=0., tache=1.05, tall=1.03, thick=1.0, turn=13, look='heavy', brows=BLACK),
        ajja=dict(hat_=hg('fluted', h=.9), hat='helm', tall=1.09, thick=.91, look='heavy', brows=GREY_), medini=dict(hat_=hg('pagh', h=.92, w=1.05, roll=9), tall=1.0, thick=1.08, look='deep', brows=BLACK), amarsingh=dict(hat_=hg('pagh', h=1.05, roll=-8), wide=.92, jaw=.80, nose=1.02, hook=.5, beard=0., tache=.45, tall=1.03, thick=.92, turn=20, look='open'),
        bhamashah=dict(hat_=hg('maratha', h=1.05, w=.92), tall=.94, thick=1.12, look='heavy', brows=GREY_), ramshah=dict(hat_=hg('pagh', h=.9, w=1.02), tall=1.10, thick=.92, turn=6, look='heavy', brows=WHITE_), jhala=dict(hat_=hg('pagh', h=.94, w=.98, roll=-6), tall=.98, thick=1.06, look='deep', brows=GREY_),
        # the Marathas
        malharrao=dict(hat_=hg('maratha', roll=8), wide=1.08, jaw=1.3, nosew=1.25, tall=.95, thick=1.09, turn=20, look='deep', brows=BLACK), ranojishinde=dict(hat_=hg('maratha', h=1.18, w=.95, roll=-8), wide=.90, jaw=.88, nose=1.12, hook=.9, tache=.7, tall=1.08, thick=.92, turn=7, look='open'),
        netaji=dict(hat_=hg('maratha', h=1.0, roll=11), wide=.95, beard=1.1, long=1.0, tall=1.05, thick=.95, turn=19, look='narrow', brows=BLACK), tanaji=dict(hat_=hg('maratha', h=.9, w=.95, roll=-12), wide=1.08, jaw=1.35, chin=1.2, tache=1.5, beard=.9, tall=1.0, thick=1.10, turn=5, look='deep', brows=BLACK),
        prataprao=dict(hat_=hg('maratha', h=1.08, w=1.0, roll=-6), wide=1.0, jaw=1.12, chin=1.1, nose=1.08, hook=.7, beard=0., full=0., tache=1.35, tall=1.06, thick=1.0, turn=16, look='deep', brows=BLACK),
        ikhlaskhan=dict(hat_=hg('fluted', h=.95, w=.95), hat='helm', wide=.92, jaw=.84, nose=1.0, hook=.3, beard=0., full=0., tache=.4, tall=1.02, thick=.94, turn=20, look='open', brows=BLACK),
        daudkhan=dict(hat_=hg('ball', h=.92, w=1.0, roll=4), wide=1.06, jaw=1.15, cheek=1.1, nose=1.12, hook=.8, beard=1.2, long=1.2, tall=1.03, thick=1.07, turn=8, look='heavy', brows=GREY_),
        bahlolkhan=dict(hat_=hg('afghan', h=.95, w=1.04, roll=6), wide=1.10, jaw=1.2, cheek=1.15, nose=1.14, hook=.6, beard=1.3, long=1.1, tache=1.0, tall=1.0, thick=1.10, turn=17, look='heavy', brows=BLACK),
        hambirrao=dict(hat_=hg('maratha', h=1.12, w=1.06, roll=5), wide=1.10, jaw=1.25, chin=1.15, nosew=1.1, beard=0., full=0., tache=1.5, tall=1.0, thick=1.10, turn=8, look='open', brows=BLACK),
        anandrao=dict(hat_=hg('maratha', h=.96, w=.94, roll=-9), wide=.92, jaw=.86, nose=1.04, hook=.5, beard=.7, long=.4, tache=.7, tall=1.06, thick=.92, turn=19, look='heavy', brows=BLACK),
        muhammadkhan=dict(hat_=hg('kulah', h=.96, w=1.0), cap='#8a2430', wide=.98, jaw=1.0, cheek=1.1, nose=1.10, hook=.9, beard=1.2, long=1.3, tall=1.07, thick=.98, turn=6, look='deep', brows=GREY_),
        suryajikakde=dict(hat_=hg('ring', w=1.05, roll=-7), wide=1.12, jaw=1.3, nosew=1.25, beard=.8, long=.4, tache=1.2, tall=.95, thick=1.12, turn=18, look='heavy', brows=BLACK),
        kondaji=dict(hat_=hg('ring', w=.94, roll=9), wide=.90, jaw=.92, nose=1.05, hook=.4, beard=0., full=0., tache=.9, tall=1.07, thick=.92, turn=6, look='narrow', brows=BLACK),
        annajidatto=dict(hat_=hg('ball', h=.95, w=.95), wide=1.0, jaw=.9, cheek=1.25, nose=1.02, hook=.5, beard=0., full=0., tache=.45, tall=1.0, thick=1.03, turn=20, look='open', brows=GREY_),
        murarbaji=dict(hat_=hg('ring', roll=-8), wide=.92, nose=1.14, hook=1.0, tache=1.1, curl=0., tall=1.09, thick=.92, turn=20, look='deep', brows=BLACK), suryaji=dict(hat_=hg('ring', w=1.04, roll=5), wide=1.05, jaw=1.15, nose=.94, tall=.95, thick=1.04, turn=8, look='open'), bajiprabhu=dict(hat_=hg('pagh', h=.82, w=1.0, roll=6), tall=.97, thick=1.13, turn=14, look='narrow', brows=BLACK),
        kanhoji=dict(hat_=hg('maratha', h=.88, w=.97), tall=1.02, thick=1.07, look='heavy', brows=GREY_), firangoji=dict(hat_=hg('maratha', h=1.12, w=.98, roll=7), tall=1.09, thick=.92, look='deep', brows=GREY_), moropant=dict(hat_=hg('ball', h=.82, w=.90), wide=1.0, jaw=.92, cheek=1.2, beard=0., tache=.35, tall=.97, thick=1.0, turn=19, look='open'),
        # the Mughal court
        jagannath=dict(hat_=hg('pot'), hat='helm', low=False, cap='robe', wide=1.0, jaw=1.1, tache=1.3, tall=1.04, thick=1.0, turn=8, look='deep', brows=BLACK), mansingh=dict(wide=1.12, jaw=1.2, cheek=1.2, nose=.98, tache=1.1, tall=.94, thick=1.10, turn=7, look='heavy', brows=BLACK), murad=dict(short=4.7, fine=.7, wide=.88, jaw=.78, nose=1.04, hook=.5, beard=0., tache=.55, curl=.5, tall=1.07, thick=.89, turn=21, look='open'),
        rahim=dict(tall=1.07, thick=.95, turn=6, beard=1., long=.6, look='heavy'), asafkhan=dict(tall=1.03, thick=.92, look='narrow', brows=GREY_), shaistakhan=dict(hat_=hg('ball', h=.74, w=.95), low=False, tall=.98, thick=1.10, look='heavy', brows=WHITE_), udaybhan=dict(hat_=hg('fluted', h=1.05), tall=1.02, thick=1.03, look='open', brows=BLACK)).items():
    CAST[k_].update(v_)
    if not CAST[k_].get('beard', 1) and CAST[k_].get('tache', 0) > .2: CAST[k_]['beard'] = .02      # portrait.py draws no moustache where there is no beard at all
    if 'hat_' in v_: q_, m_ = v_['hat_']; h_ = max(.368, (1.05 * (5 + (dict(deccan=18.1, kulah=20.8, afghan=19.2, timur=18.3, maratha=14.6, pagh=17.5, ring=14., ball=17.5, cone=20.4, fluted=19.4, pot=23., coif=14.4, kullayi=24., taj=24., sallet=16.6)[q_] - 5) * m_.get('h', 1.)) + (17.6 if q_ in ('cone', 'fluted', 'pot', 'coif', 'sallet') else 16.2)) / 100); CAST[k_].update(high=h_, z=1.448 + h_ / 2)      # high hats need a little more room; the lower edge stays
CAST['mahmudbahmani'].update(high=.455, z=1.675)      # room for his plumes
CAST['ismailadil'].update(high=.445, z=1.670)      # room for his plume
CAST['shivajiraja'] = dict(CAST['shivaji'], extra=lambda f, m: (dress(('dots', '#ecd596', '#b9701f', '#1b1410', 3.6), None, '#7a1a24', does(torque, .9), does(pearls, 1, drop=6.), does(cloak, 'robe', (1,), 7.), rings)(f, m)))      # after the coronation: the same face, cloth of gold, a wine-red shawl
FAMILIAR = dict(shivajirides='shivaji', krishnadevarayafoot='krishnadevaraya')      # other units that are the same person
COLOURS, EYEWHITE = 56, (208, 184, 156)


def own(P, who):
    """His own headgear and the length and width of his face, put on after everything else."""
    p = P.PEOPLE[who]; k = p.get('hat_'); worn = p['extra'] if 'extra' in p else (lambda f, m: 0)
    def old(f, m):
        worn(f, m)
        if 'tall' in p and p['beard'] == .02 and 'hair_beard' in f.strands:      # only a moustache: no stubble on cheek and chin (portrait.py adds moustache, jaw and stubble in turn, for each side)
            q, w, mt = f.strands['hair_beard']; e = np.cumsum([0] + [len(x) for x in q]); keep = range(0, len(q), 3); f.strands['hair_beard'] = ([q[i] for i in keep], np.concatenate([w[e[i]:e[i + 1]] for i in keep]), mt)
        if 'tall' in p and p['dark'] < .2: n = P.Mat('hair_grey'); n.set(Base_Color='#e6e2da' if p['dark'] < .09 else '#aaa59e', Roughness=.75); m['hair'] = n.m      # the hair shader makes pale hair sandy; an old man's is grey or white
        if 'short' in p:      # a moustache that ends at the corners of the mouth: hairs whose tip lies further out (cm from its middle) are left out
            q, w, mt = f.strands['hair_beard']; o = np.concatenate([x[:, 0] for x in q]).mean(0); e = np.cumsum([0] + [len(x) for x in q]); ok = [np.linalg.norm(x[:, -1] - o, axis=1) < p['short'] for x in q]; f.strands['hair_beard'] = ([x[k] for x, k in zip(q, ok)], np.concatenate([w[e[i]:e[i + 1]][k] for i, k in enumerate(ok)]), mt)
        if 'child' in p: smooth_cheeks(f, p['child'])
        if 'fine' in p: q, w, mt = f.strands['hair_brow']; f.strands['hair_brow'] = (q, w * p['fine'], mt)
        if 'tall' in p and p['dark'] < .2 and 'hair_beard' in f.strands: q, w, mt = f.strands['hair_beard']; f.strands['hair_beard'] = (q, w * 2.4, mt)      # a white beard has to stand out from the skin
    if 'tall' in p:
        carry = P.Figure.carry; P.Figure.carry = lambda s, V: stretched(lambda q: carry(s, q), s.p.get('tall', 1.), s.p.get('thick', 1.), s.p.get('eyes', 0.))(V)
    if not k:
        if 'tall' in p: p['extra'] = lambda f, m: (old(f, m), no_crown(f))
        return
    def extra(f, m):
        old(f, m); col = p.get('cap', '#7a1f26'); names = dict(robe='robe', white='white', ink='ink')
        n = P.Mat('cap'); n.set(Base_Color=col if col[0] == '#' else '#7a1f26', Roughness=.8); m['cap'] = n.m
        if 'hair_' in p: n = P.Mat('locks'); n.set(Base_Color=p['hair_'], Roughness=.6); m['locks'] = n.m
        if p['hat'] == 'helm': soft_steel(f, m, p.get('metal_', '#6a7078'))
        [f.solid.pop(q, None) for q in p.get('drop_', ())]; headgear(f, k[0], cap=names.get(col, 'cap'), **k[1])
    p['extra'] = extra


CAST.update(      # nine who had only their small picture; made again after it, December 2026. Faces ours, after the small pictures
    dewaircommander=who('helm', 'young', 'none', '#b87c4e', 34, '#9a948c', red='#e8941c', mail=True, curl=.5, metal='#5f6f8c', parts=(tr, rings)),
    husainmirza=who('helm', 'steppe', 'none', '#c99a6c', 36, '#d9a92c', 'plates', '#8a5a1c', None, red='#efe8d8', metal='#d9a53a', curl=.0, tache=.7, parts=(tr,)),
    shadikhan=who('turban', 'hard', 'full', '#a8703f', 40, '#33453f', 'plates', '#22302b', None, red='#d8cba0', curl=.0, parts=(does(torque, .5),)),
    ikhtiyar=who('turban', 'soft', 'short', '#b57c50', 58, '#d99a1e', 'quilt', '#a86a12', None, red='#f0e8d4', grey='old', curl=.0),
    ramya=who('turban', 'young', 'none', '#8f5630', 38, '#8f8a84', red='#e0851c', mail=True, curl=.5, parts=(tq, rings)),
    shahbazkhan=who('flat', 'proud', 'full', '#b98254', 45, '#2f7a4a', 'dots', '#e0c85a', None, red='#f0e8d4', curl=.0, parts=(tq,)),
    chhatrasal=who('flat', 'proud', 'full', '#b57c4c', 75, '#f0eadc', red='#e8782a', grey='old', curl=.0, parts=(one, tq)),
    jalaluddin=who('flat', 'lean', 'full', '#c08c62', 62, '#2f4670', robe='#8a4f22', red='#efeaf0', grey='old', curl=.0, parts=(one,)),
    azizkoka=who('flat', 'soft', 'none', '#c4925f', 42, '#7fc4a4', red='#eef0ea', curl=.0, tache=.9, parts=(one,)))
CAST['shivajirides'], CAST['krishnadevarayafoot'] = [dict(CAST[k]) for k in ('shivaji', 'krishnadevaraya')]


def draw(out, who):
    import bpy, portrait as P
    from mathutils import Vector
    c = CAST[who]; P.PEOPLE[who] = {**P.PEOPLE['pratap'], **(dict(strap=False, hat='turban') if who != 'pratap' else {}), 'dark': 1.6, 'white': '#f0e6d6', **{k: v for k, v in c.items() if k not in ('turn', 'nod', 'az', 'z', 'high', 'x', 'y', 'gaze')}}; R = P.R; az = c['az']; own(P, who)
    s = P.studio(dict(suns=[(az - 34, 40, 4.2, '#ffecd0', 4), (az + 150, 34, 2.2, '#dfe9ff', 6), (az + 60, 8, .9, '#c8d2ff', 20)], low='#8a8a96', high='#c8ccdc', fill=.55), W * SS, H * SS, 48, az)
    s.cycles.use_denoising = False; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; a, e = R(az), R(4); k = s.camera; k.data.type = 'ORTHO'; k.data.dof.use_dof = False; k.data.sensor_fit = 'VERTICAL'; k.data.ortho_scale = c['high']; t = Vector((c.get('x', .03), c.get('y', .0), c['z'])); d = Vector((np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e))); k.location = t + d * 3; k.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    b = P.Bust(who, turn=c['turn'], nod=c['nod'], gaze=c.get('gaze', (1, .30, 0)), detail=1); r = np.array([-np.sin(a), np.cos(a), 0]); u = np.cross(np.array(d), r); json.dump({str(q): [[float(W / 2 + (m - np.array(t)) @ r / c['high'] * H), float(H / 2 - (m - np.array(t)) @ u / c['high'] * H)] for m in v] for q, v in [*b.figure.marks.items(), *([('shut', b.figure.shut)] if hasattr(b.figure, 'shut') else [])]}, open(os.path.join(out, who + '.json'), 'w')); s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = os.path.join(os.path.abspath(out), who + '_raw.png'); bpy.ops.render.render(write_still=True)


def pixels(out, who):
    """From the drawn picture to true pixels: means of whole squares, more contrast, few colours, a dark edge, a plain dark ground."""
    from PIL import Image
    a = np.array(Image.open(os.path.join(out, who + '_raw.png')).convert('RGBA')).astype(np.float32); q = a.reshape(H, SS, W, SS, 4).transpose(0, 2, 1, 3, 4).reshape(H, W, SS * SS, 4); al = q[..., 3:] / 255; cov = al.mean(2)[..., 0]; rgb = (q[..., :3] * al).sum(2) / np.maximum(al.sum(2), 1e-3); on = cov >= .45
    v = rgb @ np.array([.3, .59, .11]) / 255; soft = CAST.get(who, {}).get('child', 0); c = np.clip(v + (.45 - .25 * soft) * v * (1 - v) * (2 * v - .55), 0, 1); rgb = rgb * (c / np.maximum(v, 1e-3))[..., None]; m = rgb @ np.array([.3, .59, .11]); rgb = m[..., None] + (rgb - m[..., None]) * 1.12
    w = on.astype(np.float32); bl, n = np.zeros_like(rgb), np.zeros_like(w)
    for y in (-1, 0, 1):
        for x in (-1, 0, 1): bl += np.roll(rgb * w[..., None], (y, x), (0, 1)); n += np.roll(w, (y, x), (0, 1))
    rgb = np.clip(rgb + (.42 - .27 * soft) * (rgb - bl / np.maximum(n, 1)[..., None]), 0, 255); yy, xx = np.mgrid[0:H, 0:W]; g = np.hypot((xx - W * .42) / W, (yy - H * .40) / H) + ((xx + yy) % 2) * .05; dark = np.array([(58, 46, 38), (44, 34, 30), (32, 25, 24), (23, 18, 19)], float)[np.clip((g / .19).astype(int), 0, 3)]
    pal = np.array(Image.fromarray(rgb[on].astype(np.uint8).reshape(1, -1, 3)).quantize(COLOURS, method=Image.MEDIANCUT, kmeans=3).getpalette()[:COLOURS * 3], float).reshape(-1, 3); i = ((rgb[:, :, None] - pal) ** 2 * (.9, 1.3, .8)).sum(-1).argmin(-1); im = np.where(on[..., None], pal[i], dark)
    p = np.pad(on, 1, 'edge'); rim = ~on & (p[2:, 1:-1] | p[:-2, 1:-1] | p[1:-1, 2:] | p[1:-1, :-2]); im[rim] = (14, 9, 10)
    eyes = json.load(open(os.path.join(out, who + '.json')))
    if 'shut' in eyes:      # a closed eye: one dark line
        L = np.array(eyes.pop('shut')); y = int(L[1, 1])
        for x in range(int(L[:, 0].min()), int(L[:, 0].max()) + 1): im[y - (x in (int(L[:, 0].min()), int(L[:, 0].max()))), x] = (52, 26, 18)
    for pu, inn, ot in eyes.values():      # the eyes by hand, as the old masters of small pictures did: white, dark, white
        y = int(round(pu[1] - .5)); x0, x1 = sorted((inn[0], ot[0])); xs = range(int(round(x0)), int(round(x1 - .4)) + 1); px = min(max(int(pu[0]), min(xs)), max(xs)); xs = [x for x in xs if abs(x - px) < 2]; sk = im[y, list(xs)].mean(0)
        look = CAST.get(who, {}).get('look'); white = np.array(EYEWHITE) * (1. if sk.mean() > 60 else .75) * dict(narrow=.72, heavy=.86, deep=.80).get(look, 1.)
        for x in xs:
            im[y, x] = (24, 14, 12) if x == px else white; im[y - 1, x] = im[y - 1, x] * dict(heavy=.62, deep=.34).get(look, .45)
            if look == 'open': im[y + 1, x] = im[y + 1, x] * .45 + (np.array((40, 26, 20)) if x == px else white) * .55
            if look in ('heavy', 'deep'): im[y + 1, x] = im[y + 1, x] * .78
        b = CAST.get(who, {}).get('brows')
        if b:
            for x in range(min(xs) - 1, max(xs) + 2):
                if on[y - 3, x]: im[y - 3 + (look in ('narrow', 'deep') and abs(x - W * .4) < abs(px - W * .4)), x] = np.array(b) * .8 + im[y - 3, x] * .2
    im = Image.fromarray(im.clip(0, 255).astype(np.uint8)); im.save(os.path.join(out, who + '.png')); return im


if __name__ == '__main__':
    out, who = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    if 'raw' not in sys.argv: draw(out, who)
    pixels(out, who); print('END', who)
