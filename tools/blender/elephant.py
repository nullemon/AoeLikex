"""The war elephant, an Asian bull: hide, trappings, skeleton and gaits. Faces +X.

The hide is one skin: soft shapes are melted together in a distance field, turned into a mesh, wrinkled, coloured
by hand-written rules (dusty back, dark folds, pale freckles on the trunk) and bent over the joints for each pose."""
from core import *

SHOULDER, HIP = (.50, .235, 1.12), (-.58, .225, 1.14)       # where the legs swing from
FORE, HIND = (.66, .33), (.48, .53)                         # upper and lower length; the foot is the rest
REST = {'F': (1, -2), 'R': (5, -9)}
NECK, HEAD = (.60, 0, 1.44), (.88, 0, 1.53)
HS = 1.14        # size of the head
NOSE = (HEAD[0] + .205 * HS, 0, HEAD[2] - .13 * HS); NL = .200; NR = (.152, .122, .096, .081, .068, .057, .046)
# the barrel: x, top, bottom, half width
BARREL = [(-.94, 1.38, 1.20, .03), (-.90, 1.49, 1.06, .16), (-.80, 1.60, .93, .30), (-.60, 1.71, .89, .405), (-.35, 1.80, .85, .47), (-.08, 1.845, .825, .50),
          (.20, 1.815, .835, .485), (.45, 1.75, .87, .43), (.65, 1.70, .92, .34), (.80, 1.63, 1.05, .22), (.88, 1.50, 1.20, .05)]
CELL = .021
LEGS = (('FL', 1, 1), ('FR', 1, -1), ('RL', 0, 1), ('RR', 0, -1))
REST_NOSE = (-10, 2, 4, 8, 22, 34)


# ------------------------------------------------------------------ distance field to mesh
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def cone(P, a, b, ra, rb, sy=1.):
    """Rounded limb between two points; sy < 1 makes it narrower than deep."""
    a, b = np.array(a, np.float32), np.array(b, np.float32); d = b - a
    q = [P[k] - a[k] for k in range(3)]; t = np.clip((q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / (d @ d), 0, 1)
    return np.sqrt((q[0] - t * d[0]) ** 2 + ((q[1] - t * d[1]) / sy) ** 2 + (q[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)


def egg(P, c, r):
    q = [(P[k] - c[k]) for k in range(3)]; k0 = np.sqrt(sum((q[k] / r[k]) ** 2 for k in range(3))); k1 = np.sqrt(sum((q[k] / r[k] ** 2) ** 2 for k in range(3)))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-3)


def sample(F, lo, p):
    """Field value at points, linear between cells."""
    q = np.clip((np.asarray(p, float) - lo) / CELL, 0, np.array(F.shape) - 1.001); i = q.astype(int); f = q - i; out = 0
    for c in range(8):
        b = (c & 1, c >> 1 & 1, c >> 2 & 1); w = np.prod([f[..., k] if b[k] else 1 - f[..., k] for k in range(3)], 0); out = out + w * F[i[..., 0] + b[0], i[..., 1] + b[1], i[..., 2] + b[2]]
    return out


def cast(F, lo, p, d, far):
    """From points p inside the body along d: distance to the skin."""
    p, d = np.asarray(p, float), np.asarray(d, float); a, b = np.zeros(p.shape[:-1]), np.full(p.shape[:-1], far)
    s = np.linspace(0, far, 60); v = np.stack([sample(F, lo, p + d * x) for x in s]); out = v > 0
    k = np.where(out.any(0), out.argmax(0), 59); a = s[np.maximum(k - 1, 0)]; b = s[k]; va = np.take_along_axis(v, np.maximum(k - 1, 0)[None], 0)[0]; vb = np.take_along_axis(v, k[None], 0)[0]
    return a + (b - a) * np.clip(-va / np.where(abs(vb - va) < 1e-6, 1, vb - va), 0, 1)


def nets(F, lo):
    """Surface nets: one point per crossed cell, one quad per crossed edge."""
    S = F < 0; n = np.array(F.shape); c = np.zeros(n - 1); acc = np.zeros((*(n - 1), 3))
    cut = lambda x, ax: np.take(x, range(x.shape[ax] - 1), ax)
    base = np.stack(np.meshgrid(*[np.arange(k - 1) for k in n], indexing='ij'), -1).astype(float)
    for ax in range(3):
        o = [k for k in range(3) if k != ax]
        for u in (0, 1):
            for w in (0, 1):
                s0 = [slice(None, -1)] * 3; s0[o[0]] = slice(u, n[o[0]] - 1 + u); s0[o[1]] = slice(w, n[o[1]] - 1 + w); s1 = list(s0); s1[ax] = slice(1, None)
                a, b = F[tuple(s0)], F[tuple(s1)]; x = (a < 0) != (b < 0); t = np.where(x, a / np.where(x, a - b, 1), 0)
                q = np.zeros((*(n - 1), 3)); q[..., ax] = t; q[..., o[0]] = u; q[..., o[1]] = w; acc += q * x[..., None]; c += x
    on = c > 0; idx = np.full(n - 1, -1); idx[on] = np.arange(on.sum()); V = lo + CELL * (base[on] + acc[on] / c[on][:, None]); faces = []
    for ax in range(3):
        o = [(ax + 1) % 3, (ax + 2) % 3]; s1 = [slice(None)] * 3; s0 = list(s1); s0[ax] = slice(None, -1); s1[ax] = slice(1, None)
        a, b = S[tuple(s0)], S[tuple(s1)]; e = np.argwhere(a != b); e = e[(e[:, o[0]] > 0) & (e[:, o[1]] > 0)]
        def at(du, dv): q = e.copy(); q[:, o[0]] -= du; q[:, o[1]] -= dv; return idx[q[:, 0], q[:, 1], q[:, 2]]
        f = np.stack([at(1, 1), at(0, 1), at(0, 0), at(1, 0)], -1); flip = ~a[e[:, 0], e[:, 1], e[:, 2]]; f[flip] = f[flip][:, ::-1]; faces.append(f)
    return V, np.concatenate(faces)


_lat = np.random.RandomState(7).rand(32, 32, 32)
def speck(p, s):
    """Smooth random values 0..1 with patches 1/s wide."""
    q = np.asarray(p) * s + 40.; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); out = 0
    for c in range(8):
        b = (c & 1, c >> 1 & 1, c >> 2 & 1); w = np.prod([f[..., k] if b[k] else 1 - f[..., k] for k in range(3)], 0); out = out + w * _lat[(i[..., 0] + b[0]) % 32, (i[..., 1] + b[1]) % 32, (i[..., 2] + b[2]) % 32]
    return out


def hide_mat():
    """Vertex colours with a net of fine wrinkles, tied to the skin so they do not swim when it moves."""
    if 'hide' in MATS: return MATS['hide']
    m = MATS['hide'] = bpy.data.materials.new('hide'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .82
    c = N.new('ShaderNodeAttribute'); c.attribute_name = 'col'; r = N.new('ShaderNodeAttribute'); r.attribute_name = 'rest'
    v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 19; t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 17; t.inputs['Detail'].default_value = 3
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.75, .75, 1.6); wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 9; va = N.new('ShaderNodeVectorMath'); va.operation = 'MULTIPLY_ADD'; va.inputs[1].default_value = (.12,) * 3; L.new(r.outputs['Vector'], wn.inputs['Vector']); L.new(wn.outputs['Color'], va.inputs[0]); L.new(r.outputs['Vector'], va.inputs[2]); L.new(va.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], v.inputs['Vector']); L.new(r.outputs['Vector'], t.inputs['Vector'])
    e = N.new('ShaderNodeMapRange'); e.inputs[2].default_value = .12; L.new(v.outputs['Distance'], e.inputs[0]); a = N.new('ShaderNodeMath'); a.operation = 'ADD'; L.new(e.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .45; bp.inputs['Distance'].default_value = .014; L.new(a.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    k = N.new('ShaderNodeMapRange'); k.inputs[2].default_value = .16; k.inputs[3].default_value = .86; L.new(v.outputs['Distance'], k.inputs[0]); s = N.new('ShaderNodeVectorMath'); s.operation = 'SCALE'
    L.new(c.outputs['Color'], s.inputs[0]); L.new(k.outputs[0], s.inputs['Scale']); L.new(s.outputs[0], b.inputs['Base Color'])
    return m


def skin_mesh(v, f, col, parent):
    o = mesh(v, f, hide_mat(), parent, cols=col); a = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(v, np.float32).ravel()); return o


# ------------------------------------------------------------------ the shape
def build():
    """Field, mesh, joint weights and colours of the hide in its rest position; made once per run."""
    lo = np.array((-1.06, -.66, -.03)); hi = np.array((1.34, .66, 2.12)); ax = [np.arange(l, h, CELL, np.float32) for l, h in zip(lo, hi)]
    ax[1] = ax[1] - ax[1].mean(); lo[1] = ax[1][0]; P = np.meshgrid(*ax, indexing='ij', sparse=True); D = {}; H = Vector(HEAD); X, Y, Z = P; aY = abs(Y); M = [X, aY, Z]     # M: both sides at once
    # barrel
    q = spline(BARREL, 6); g = lambda c: np.interp(ax[0], q[:, 0], q[:, c])[:, None, None].astype(np.float32); top, bot, w = g(1), g(2), np.maximum(g(3), .02); mid = bot + (top - bot) * .47; h = np.where(Z > mid, top - mid, mid - bot)
    E = np.where(Z > mid, 1.72, 2.1); f = ((aY / w) ** E + (abs(Z - mid) / np.maximum(h, .02)) ** E) ** (1 / E) - 1; over = np.maximum(np.maximum(BARREL[0][0] - X, X - BARREL[-1][0]), 0); G = np.gradient(f, CELL); body = np.clip(f / np.sqrt(sum(x * x for x in G) + .5), -.3, .3); body = np.where(over > 0, np.hypot(np.maximum(body, 0), over), body)
    for p, k in ((egg(M, (-.60, .20, 1.50), (.22, .17, .15)), .10), (egg(M, (.42, .25, 1.36), (.20, .17, .26)), .12), (egg(P, (.70, 0, 1.09), (.20, .20, .24)), .10), (egg(P, (.78, 0, 1.22), (.17, .11, .20)), .08), (egg(P, (-.86, 0, 1.36), (.10, .10, .20)), .08),
                 (egg(M, (-.36, .30, .95), (.20, .13, .16)), .10)): body = smin(body, p, k)
    D['tr'] = body; D['neck'] = cone(P, (.52, 0, 1.42), (.80, 0, 1.52), .335, .27, .84)
    # head: twin domes, hollow temples, jowls, tusk sockets, pointed lip
    P0, M0 = P, M; P = [H.x + (X - H.x) / HS, Y / HS, H.z + (Z - H.z) / HS]; M = [P[0], abs(P[1]), P[2]]
    c = lambda x, y, z: (H.x + x, y, H.z + z); s = smin(egg(P, c(-.02, 0, .06), (.20, .205, .28)), egg(M, c(.040, .096, .245), (.150, .122, .165)), .06)
    s = smin(s, egg(M, c(-.12, .09, .13), (.16, .13, .17)), .06); s = smin(s, cone(P, c(.07, 0, .10), c(.165, 0, -.13), .130, .143, 1.0), .07); s = smin(s, egg(M, c(-.05, .13, -.11), (.15, .10, .18)), .06)
    s = -smin(-s, egg(M, c(.035, .245, .155), (.085, .075, .095)), .05); s = smin(s, egg(M, c(.085, .155, .045), (.085, .050, .045)), .04)
    s = smin(s, cone(M, c(.10, .105, -.07), c(.225, .135, -.275), .085, .062), .045); D['head'] = smin(s, cone(P, c(.0, 0, -.20), c(.135, 0, -.37), .115, .042, .85), .06) * HS; P, M = P0, M0
    n = Vector(NOSE)
    for k in range(6): D['n%d' % k] = cone(P, (n.x, 0, n.z - k * NL + (.05 if k == 0 else 0)), (n.x, 0, n.z - k * NL - NL), NR[k], NR[k + 1], 1.06)
    # legs
    x, y, _ = SHOULDER; u = smin(cone(M, (x - .05, y + .03, 1.36), (x - .01, y + .015, .92), .165, .165), cone(M, (x - .01, y + .015, .94), (x, y, .50), .158, .118), .05); u = smin(u, egg(M, (x - .13, y + .01, .93), (.10, .10, .12)), .06)
    lw = smin(cone(M, (x + .005, y, .455), (x - .005, y, .15), .123, .112), egg(M, (x + .035, y, .47), (.10, .11, .085)), .05); D['F0'], D['F1'] = u, lw; D['F2'] = cone(M, (x + .005, y, .15), (x + .025, y, .055), .112, .148)
    x, y, _ = HIP; u = smin(cone(M, (x, y - .01, 1.32), (x + .01, y + .01, .74), .225, .152), egg(M, (x - .10, y, 1.10), (.20, .16, .26)), .08); u = smin(u, egg(M, (x + .06, y + .01, .70), (.115, .125, .12)), .05)
    lw = cone(M, (x + .015, y + .005, .63), (x - .035, y, .17), .132, .104); D['R0'], D['R1'] = u, smin(lw, egg(M, (x - .08, y, .22), (.08, .08, .08)), .05); D['R2'] = cone(M, (x - .03, y, .15), (x - .01, y, .055), .108, .138)
    D = {k: np.broadcast_to(v, f.shape).astype(np.float32) for k, v in D.items()}
    trunkless = smin(D['tr'], D['neck'], .12)
    for k in 'RF': leg = smin(smin(D[k + '0'], D[k + '1'], .04), D[k + '2'], .03); trunkless = smin(trunkless, leg, .075)
    F = smin(trunkless, D['head'], .07); nose = D['n0']
    for k in range(1, 6): nose = smin(nose, D['n%d' % k], .02)
    face = smin(D['head'], nose, .06); F = np.minimum(F, face); F = np.maximum(F, -Z)
    V, faces = nets(F, lo)
    # weights: each joint pulls the skin nearest to its own shape
    J = ['tr', 'neck', 'head'] + ['n%d' % k for k in range(6)] + [n + str(k) for n, _, _ in LEGS for k in range(3)]; W = []
    for j in J:
        d = sample(D[j if j[0] in 'nth' else j[0] + j[2]], lo, V)
        if j[0] in 'FR': d = np.where(V[:, 1] * (1 if j[1] == 'L' else -1) > 0, d, 9)
        W.append(d)
    W = np.array(W); W = np.exp(-(W - W.min(0)) / np.where(np.isin(np.arange(len(J)), range(2, 9)), .028, .036)[:, None]); W /= W.sum(0); W[W < .01] = 0; W /= W.sum(0)
    # folds
    N = np.stack([sample(g_, lo, V) for g_ in np.gradient(F, CELL)], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-6
    x, y, z = V.T; ay = abs(y); ws = lambda *k: sum(W[J.index(i)] for i in k); wn = ws(*['n%d' % k for k in range(6)]); wob = speck(V, 5) - .5; bell = lambda t, m, s: np.exp(-((t - m) / s) ** 2); d = np.zeros(len(V))
    line = lambda ph: np.maximum(0, np.cos(ph)) ** 4         # narrow dark creases, round skin between
    s = (n.z - z + .10); d += -.010 * line(2 * math.pi * (s / .058 + .5 * wob + .15 * np.sin(6 * y))) * np.clip(wn * 1.4 - .2, 0, 1) * np.clip(.55 + 1.2 * N[:, 0], .35, 1)
    fr, re = ws('FL0', 'FL1', 'FL2', 'FR0', 'FR1', 'FR2'), ws('RL0', 'RL1', 'RL2', 'RR0', 'RR1', 'RR2')
    for wl, kn, sg in ((fr, .47, 1), (re, .66, -1)):
        d += -.014 * line(2 * math.pi * (z / .062 + .6 * wob)) * bell(z, kn, .10) * wl; d += -.010 * line(2 * math.pi * (z / .05 + .5 * wob)) * bell(z, .155, .045) * wl
        d += -.011 * line(2 * math.pi * ((z + sg * .35 * x) / .085 + 1.1 * wob)) * bell(z, kn + .24, .16) * wl
    d += -.016 * line(2 * math.pi * ((x - .55 * z) / .10 + .8 * wob)) * bell(x, -.30, .13) * bell(z, .98, .17) * (ay > .2)        # flank
    d += -.016 * line(2 * math.pi * ((x + .5 * z) / .095 + .8 * wob)) * bell(x, .28, .10) * bell(z, 1.02, .22) * (ay > .15)      # behind the elbow
    d += -.015 * line(2 * math.pi * ((.6 * z - ay) / .075 + .7 * wob)) * bell(x, .80, .16) * bell(z, 1.10, .20) * (N[:, 0] > 0)     # chest and throat
    d += -.012 * line(2 * math.pi * ((x + .3 * z) / .075 + .6 * wob)) * ws('neck') * np.clip(1.5 - 2 * N[:, 2], 0, 1)
    d += .020 * (speck(V, 3.2) - .5) * ws('tr'); d = np.where(d < 0, d * 1.35, d); V2 = V + N * d[:, None]; V2[:, 2] = np.where(z < .012, z, V2[:, 2])
    # colour
    L3 = lambda h_: np.array(lin(h_)); mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]; base = np.repeat(L3('#ffffff')[None], len(V), 0)
    n1, n2, n3 = speck(V, 2.6), speck(V, 7), speck(V, 21); dust = np.clip(N[:, 2] * 1.1 - .15, 0, 1) * np.clip((z - .9) * 1.6, 0, 1)
    up = np.clip((n1 - .25) * 1.1, 0, 1); info = dict(dust=dust * (.45 + .75 * up), mud=np.clip((.42 - z) / .42, 0, 1) * (.4 + .8 * n2) * (1 - wn), crease=np.clip(-d / .013, 0, 1), under=np.clip(-N[:, 2], 0, 1) * (z > .2),
        pale=np.clip((n3 * .65 + n2 * .35 - .47) * 7, 0, 1) * np.clip(wn * np.clip(1.15 - (n.z - z) * .55, .3, 1) + .8 * ws('head') * bell(x, H.x + .20, .13) * (z < H.z + .10), 0, 1), blotch=(n1 * .5 + n2 * .5 - .5))
    return dict(V=V2, faces=faces, W=W, J=J, F=trunkless, face=face, lo=lo, info=info, mix=mix)


SHAPE = {}


class Beast:
    """The elephant: hide, bones, joints. Angles are degrees, forward positive."""
    def __init__(self, kind, coat, root=None, scale=1.):
        before = set(bpy.data.objects); self.kind = kind; self.zc = 1.22
        if not SHAPE: SHAPE.update(build())
        S = self.S = SHAPE; self.root = joint(root); self.body = joint(self.root, (0, 0, self.zc)); tr = self.tr = joint(self.body, (0, 0, -self.zc)); self.scale = scale
        self.gear, self.keep, bonesT = [], [], []; dark = mat('#17120e', .5); bone = mat('#f1e6c8', .8); hollow = mat('#2a1d12', 1); ivory = mat('#f6ead0', .35)
        self.trunk = [(x, (a + b) / 2, w, (a - b) / 2) for x, a, b, w in BARREL]; H = Vector(HEAD)
        # joints
        nk = self.neck = joint(tr, NECK); hd = self.head = joint(nk, H - Vector(NECK)); hs = self.skull = joint(hd); hs.scale = (HS,) * 3; self.nose = []; par, at = hd, Vector(NOSE) - H
        for k in range(6): j = joint(par, at); self.nose.append(j); par, at = j, (0, 0, -NL)
        self.legs = {}
        for n, front, s in LEGS:
            x, y, z = SHOULDER if front else HIP; js, par, at = [], tr, (x, s * y, z)
            for L in (*(FORE if front else HIND), 0): j = joint(par, at); js.append(j); par, at = j, (0, 0, -L)
            self.legs[n] = (js, REST[n[0]])
        # hide
        I, mix = S['info'], S['mix']; c0 = np.array(lin(coat)); c = np.repeat(c0[None], len(S['V']), 0) * (1 + .55 * I['blotch'][:, None]); L3 = lambda h: np.array(lin(h))
        c = mix(c, L3('#a8957a'), I['dust'] * .62); c = mix(c, L3('#8d7458'), I['mud'] * .55); c = mix(c, L3('#b89a88'), I['pale'] * .62); c = mix(c, c0 * .55, I['under'] * .5); c = mix(c, c * .28, I['crease'] * .95)
        self.hide = skin_mesh(S['V'], S['faces'].tolist(), c, self.root)
        chain = {'tr': tr, 'neck': nk, 'head': hd, **{'n%d' % k: j for k, j in enumerate(self.nose)}, **{n + str(k): j for n, (js, _) in self.legs.items() for k, j in enumerate(js)}}; self.chain = [chain[j] for j in S['J']]
        self.home = [np.array(self.local(j).inverted()) for j in self.chain]
        # toenails, eyes, tusks
        for n, (js, _) in self.legs.items():
            r = .145 if n[0] == 'F' else .134
            for a in (-64, -32, 0, 32, 64)[(n[0] == 'R'):]: a += 16 * (n[0] == 'R'); ball(.034, mat('#d9c9ab', .6), js[2], ((.022 if n[0] == 'F' else .02) + r * math.cos(R(a)), r * math.sin(R(a)), -.092), (.55, .95, 1.05), (0, 0, a), seg=8)
        lid = mat('#4a423d', .9)
        for y in (1, -1):
            ball(.036, lid, hs, (.120, y * .176, .030), (1.15, .6, .9), seg=10); ball(.019, mat('#2b1608', .2), hs, (.128, y * .192, .028), seg=8); ball(.006, ivory, hs, (.140, y * .206, .035), seg=6)
            for a, b, z in ((.085, .165, .068), (.080, .16, -.012)): tube([(a, y * .176, z - .012), ((a + b) / 2, y * .186, z), (b, y * .162, z - .014)], .010, lid, hs, seg=6)
            self.keep.append(tube(spline([(.18, y * .122, -.20), (.245, y * .142, -.315), (.345, y * .168, -.425), (.48, y * .180, -.480), (.62, y * .165, -.465), (.735, y * .130, -.385)], 3), [.046 - .038 * (k / 15) ** 1.8 for k in range(16)], ivory, hs, seg=12))
        self.ears = [(joint(hs, (-.055, y * .205, .035)), y) for y in (1, -1)]
        for ej, y in self.ears: self.ear(ej, y, coat)
        tl = self.tail = joint(tr, (-.90, 0, 1.47)); ts = mat('#5f5a55', .9)
        tube(spline([(.05, 0, .03), (-.06, 0, -.06), (-.105, 0, -.28), (-.11, 0, -.55), (-.09, 0, -.80)], 3), [.046 - .033 * k / 12 for k in range(13)], ts, tl, seg=10)
        for k in range(7): rod((-.09, 0, -.76 - .01 * k), (-.09 + .035 * math.cos(k * 2.4), .030 * math.sin(k * 2.4), -.95 - .012 * (k % 3)), .010, dark, tl, .004, seg=6)
        self.skeleton(bonesT, bone, hollow); self.bones = {o.name for o in bonesT}; self.new(before)

    def ear(self, ej, y, coat):
        """Small Asian ear: folded over at the top, running down to a point, thin and rippled, pale at the edge."""
        rim = spline([(.0, .20), (-.12, .285), (-.27, .275), (-.40, .175), (-.445, .01), (-.41, -.17), (-.315, -.34), (-.195, -.46), (-.085, -.40), (-.02, -.20)], 4); hub = np.array((-.03, .02)); v, f, col = [], [], []; n = len(rim); m = 7
        a, b, dk = np.array(lin(coat)), np.array(lin('#c8a591')), np.array(lin('#4d4641'))
        for side in (1, -1):
            for r in range(m + 1):
                t = r / m
                for k, p in enumerate(rim):
                    q = hub + (p - hub) * (t if t else .001); g = 2 * math.pi * k / (n - 1); out = -.05 * math.sin(math.pi * min(1, -q[0] / .4)) + t * t * .020 * math.sin(5 * g + 1) - .045 * max(0, q[1] - .16) / .09 + .10 * max(0, -.12 - q[1]) / .3
                    v.append((q[0], y * (out + side * .009), q[1])); sp = speck(np.array((q[0] * 1.0, side * .3, q[1])), 24); e = max(0, (t - .55) / .45) * .55 + (.25 if side < 0 else 0)
                    c = a * (.92 + .25 * speck(np.array((q[0], 0, q[1])), 8)); c = c + (b - c) * min(1, max(0, (sp - .55 + e * .75) * 2.4)); col.append(c * (1 - .35 * max(0, math.sin(9 * g)) ** 6 * t) if t < .97 else dk)
        N = (m + 1) * n
        for r in range(m):
            for k in range(n - 1): i = r * n + k; q = (i, i + 1, i + n + 1, i + n); f += [q, tuple(N + z for z in q[::-1])]
        f += [(m * n + k, m * n + k + 1, N + m * n + k + 1, N + m * n + k) for k in range(n - 1)]; skin_mesh(v, f, col, ej)

    def skeleton(self, T, bone, hollow):
        tr, nk, hd = self.tr, self.neck, self.skull; A = np.array(self.trunk); at = lambda x: [np.interp(x, A[:, 0], A[:, c]) for c in (1, 2, 3)]; top = lambda x: at(x)[0] + at(x)[2]
        T.append(tube([(x, 0, top(x) - .13) for x in np.linspace(-.88, .66, 12)], .042, bone, tr))
        for x in np.linspace(-.80, .62, 13): T.append(rod((x, 0, top(x) - .13), (x - .03, 0, top(x) - .035), .022, bone, tr, .012, seg=6))
        T.append(sweep([(-.40, 1.38, .22, .24), (-.1, 1.38, .27, .27), (.25, 1.38, .26, .26), (.52, 1.40, .16, .20)], hollow, tr)[0])
        for x in np.linspace(-.40, .58, 9):
            z, w, h = at(x); w = min(w, .44)
            for y in (1, -1): T.append(tube([(x - .07 * (1 - math.sin(R(a))), y * w * .90 * math.cos(R(a)), z + h * .82 * math.sin(R(a))) for a in (90, 64, 38, 12, -14, -40, -62)], .023, bone, tr))
        for y in (1, -1):
            T.append(ball(.20, bone, tr, (-.62, y * .19, 1.46), (1.15, .30, .85), (y * 34, 0, 0), seg=12)); T.append(ball(.20, bone, tr, (.46, y * .345, 1.36), (.62, .16, 1.25), (0, 14, 0), seg=12))
        for n, (js, _) in self.legs.items():
            for k, L in enumerate(FORE if n[0] == 'F' else HIND):
                T.append(tube([(0, 0, 0), (0, 0, -L * .2), (0, 0, -L * .8), (0, 0, -L)], [.062, .040, .038, .058], bone, js[k])); T.append(ball(.070, bone, js[k], seg=10))
            T.append(ball(.095, bone, js[2], (.02, 0, -.05), (1.1, 1, .6), seg=10))
        T.append(tube([(-.10, 0, .10), (.14, 0, .09), (.26, 0, .10)], .070, bone, nk)); T.append(tube(spline([(.05, 0, .03), (-.08, 0, -.12), (-.11, 0, -.45)], 3), [.036 - .004 * k for k in range(7)], bone, self.tail))
        s = [ball(.20, bone, hd, (-.03, 0, .12), (.95, .95, 1.25), seg=18), *[ball(.13, bone, hd, (-.02, y * .085, .26), seg=12) for y in (1, -1)], sweep([(.0, .10, .15, .15), (.10, -.06, .13, .12), (.17, -.24, .12, .075), (.20, -.33, .11, .05)], bone, hd, seg=12)[0], sweep([(-.10, -.10, .13, .07), (-.02, -.27, .10, .06), (.13, -.36, .035, .035)], bone, hd, seg=10)[0]]
        for y in (1, -1): s += [ball(.056, hollow, hd, (.095, y * .150, .02), seg=10), tube([(.10, y * .10, -.05), (.20, y * .13, -.25)], [.055, .060], bone, hd)]
        s.append(ball(.065, hollow, hd, (.135, 0, .12), (.6, 1.4, .8), seg=10)); T += s

    def new(self, before):
        self.meshes = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']; self.co = {}
        for o in self.meshes:
            a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); self.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]

    # -------------------------------------------------------------- trappings
    def drape(self, x, low, grow, side, n):
        """Points from the spine down one side to height `low`: lying on the back, then hanging free from the widest part."""
        F, lo = self.S['F'], self.S['lo']; a = np.radians(np.linspace(90, -40, 40)); c = np.array((x, 0, 1.30)); d = np.stack([0 * a, side * np.cos(a), np.sin(a)], -1); r = cast(F, lo, np.repeat(c[None], 40, 0), d, .72) + grow
        p = c + d * r[:, None]; y, z = np.maximum.accumulate(p[:, 1] * side), p[:, 2]; z = np.minimum.accumulate(z); keep = z > low + .01; y, z = np.append(y[keep], y[keep][-1]), np.append(z[keep], low)
        s = np.r_[0, np.cumsum(np.hypot(np.diff(y), np.diff(z)))]; t = np.linspace(0, s[-1], n); return np.stack([np.full(n, x), side * np.interp(t, s, y), np.interp(t, s, z)], -1), t / s[-1]

    def cloth(self, x0, x1, low, mats, grow=.018, border=.085):
        """Caparison: hangs in soft folds, with a team border between gold lines and a spotted middle. mats: border, middle, gold, spots."""
        nx, ns = 44, 34; rows = []
        for i in range(nx + 1):
            u = i / nx; x = x0 + (x1 - x0) * u; row = []
            for side in (-1, 1):
                hem = low - .030 * math.sin(math.pi * u) + .012 * math.sin(u * 17 + side); p, t = self.drape(x, hem, grow, side, ns); hang = np.clip((1.36 - p[:, 2]) / .42, 0, 1.2)
                p[:, 1] += side * hang * (.018 + .022 * np.sin(u * 2 * math.pi * 4.6 + side * .7 + .6 * hang)); p[:, 0] += .020 * hang * np.sin(u * 2 * math.pi * 4.6 + 1.4); row.append(p)
            rows.append(np.concatenate([row[0][::-1], row[1][1:]]))
        v = np.concatenate(rows); m = 2 * ns - 1; f, idx = [], []; W = x1 - x0
        for i in range(nx):
            for k in range(m - 1):
                f.append((i * m + k, i * m + k + 1, i * m + m + k + 1, i * m + m + k)); q = v[list(f[-1])].mean(0); e = min((i + .5) / nx * W, (1 - (i + .5) / nx) * W, (min(k + .5, m - 1.5 - k)) * .0245 * 34 / ns * 1.02)
                idx.append(2 if border * .92 < e < border * 1.30 else 0 if e < border else 3 if (i % 6 in (2, 3)) and (min(k, m - 2 - k) % 6 in (2, 3)) and e > border * 1.8 else 1)
        o = mesh(v, f, mats[0], self.tr)
        for x in mats[1:]: o.data.materials.append(x)
        o.data.polygons.foreach_set('material_index', idx); edge = [*rows[0], *[r[-1] for r in rows[1:-1]], *rows[-1][::-1], *[r[0] for r in rows[1:-1]][::-1]]
        self.gear += [o, tube(edge, .017, mats[2], self.tr, seg=6, closed=True)]; return [r[0] for r in rows], [r[-1] for r in rows]

    def bell(self, at, r, parent, m):
        self.gear.append(loft([(-r * 1.9, r * 1.15, r * 1.15), (-r * 1.5, r * .95, r * .95), (-r * .5, r * .70, r * .70), (0, r * .25, r * .25)], m, parent, loc=at, sub=2, seg=10)); self.gear.append(ball(r * .42, mat('#5b371d', .8), parent, Vector(at) + Vector((0, 0, -r * 2.0)), seg=6))

    def around(self, x, tilt, r, m, grow=.012, F='F', c=1.28, n=32, over=False):
        """Rope lying on the hide round the body at station x, leaning `tilt` per unit of height."""
        a = np.linspace(0, 2 * math.pi, n, endpoint=False); d = np.stack([np.sin(a) * tilt, np.cos(a), np.sin(a)], -1); p = np.repeat(np.array((x, 0, c))[None], n, 0); q = p + d * (cast(self.S[F], self.S['lo'], p, d, .85) + grow)[:, None]
        if over:      # on top of the cloth, tucked in below its hem
            for s in (1, -1):
                w, _ = self.drape(x, 1.0, .06, s, 40); k = (q[:, 1] * s >= -1e-6) & (q[:, 2] > 1.02); t = np.interp(-q[k, 2], -w[:, 2], w[:, 1] * s); q[k, 1] = s * np.maximum(abs(q[k, 1]), t); q[k, 2] += np.clip(d[k, 2], 0, 1) * .035
        self.gear.append(tube(q, r, m, self.tr, seg=8, closed=True)); return q

    def trappings(self):
        """War harness: caparison, girth and neck ropes with bells, forehead cloth, tusk rings."""
        gold, team, rope = mat('#e0a838', .3, .75), mat(TEAM, .85), mat('#8a6236', .9, noise=.3, scale=60); hd, tr = self.skull, self.tr; G = self.gear.append
        L, Rr = self.cloth(-.60, .30, 1.04, (team, mat('#dc9a22', .9, noise=.10, scale=14), gold, mat('#a8641a', .9)))
        for side in (L, Rr):
            for k in range(3, 44, 6): self.bell(side[k] + np.array((0, 0, -.012)), .024, tr, gold)
        for x in (-.21, -.10): self.around(x, 0, .020, rope, .010, over=True)
        q = self.around(.56, -.45, .024, rope, .014)
        self.bell(q[24] + np.array((.03, 0, -.02)), .058, tr, gold)
        for k in (15, 17, 19, 21, 27, 29, 31, 1): self.bell(q[k] + np.array((.02, .02 * np.sign(q[k][1]), -.01)), .034, tr, gold)
        # crupper round the root of the tail
        G(tube(spline([(-.58, .20, 1.70), (-.80, .15, 1.55), (-.945, .0, 1.33), (-.80, -.15, 1.55), (-.58, -.20, 1.70)], 5), .017, rope, tr, seg=6))
        # quilted seat
        G(sweep([(-.43, 1.60, .24, .24), (-.40, 1.61, .275, .268), (-.14, 1.62, .285, .280), (.12, 1.61, .275, .268), (.15, 1.60, .24, .24)], mat('#c9a870', .95, noise=.2, scale=18), tr, sub=3, seg=24)[0])
        for x in (-.31, -.14, .03): G(tube([(x, .284 * math.cos(R(a)), 1.617 + .280 * math.sin(R(a))) for a in range(36, 145, 12)], .014, mat('#8f6a3a', .95), tr, seg=6))
        # forehead cloth, laid on the domes and ending in a point on the trunk
        H = np.array(HEAD); v = []; nn, nr = 13, 12
        for r in range(nr + 1):
            t = r / nr; z = .365 - .53 * t; w = .150 * (1 - .10 * t) if t < .55 else .150 * .945 * (1 - (t - .55) / .45) ** .8 + .004
            for k in range(nn):
                y = w * (2 * k / (nn - 1) - 1); p = H + np.array((-.02, y, z)) * HS; v.append((-.02 + cast(self.S['face'], self.S['lo'], p, (1, 0, 0), .46) / HS + .014, y, z))
            row = v[-nn:]; pk = max(p[0] for p in row); v[-nn:] = [(max(p[0], pk - .045 - .10 * (p[1] / .15) ** 2) if t < .5 else p[0], p[1], p[2]) for p in row]      # stretched over the groove
        f = [(r * nn + k, r * nn + k + 1, r * nn + nn + k + 1, r * nn + nn + k) for r in range(nr) for k in range(nn - 1)]; o = mesh(v, f, team, hd); o.data.materials.append(gold); G(o)
        o.data.polygons.foreach_set('material_index', [int(r == 3 or (r, k) in ((6, 5), (6, 6), (7, 5), (7, 6))) for r in range(nr) for k in range(nn - 1)])
        G(tube([v[r * nn] for r in range(nr)] + [v[nr * nn + nn // 2]] + [v[r * nn + nn - 1] for r in range(nr)][::-1], .013, gold, hd, seg=6)); self.bell(Vector(v[nr * nn + 6]) + Vector((.012, 0, 0)), .022, hd, gold)
        for y in (1, -1):
            for p, d, r in (((.285, y * .152, -.365), (.10, 0, -.10), .050), ((.44, y * .178, -.468), (.13, 0, -.05), .043)): p, d = Vector(p), Vector(d).normalized(); G(rod(p - d * .016, p + d * .016, r, gold, hd, seg=14))
        for n, (js, _) in self.legs.items():
            if n[0] == 'F': G(tube(ringpts(.130, .126, -.215, n=18), .017, gold, js[1], seg=6, closed=True))

    # -------------------------------------------------------------- posing
    def local(self, o):
        m = o.matrix_basis.copy()
        while o.parent and o.parent != self.root: o = o.parent; m = o.matrix_basis @ m
        return m

    def pose(self, legs, pitch=0, roll=0, neck=0, head=0, tail=0, nose=None, ear=0, y=0, z=0, turn_=0, swing=0, sag=0):
        """legs: two or three angles each; without the third the sole stays level. turn_: head to the side; swing: trunk to the side; sag: the upper legs of a fallen animal sink."""
        turn = lambda o, a, s=0: setattr(o, 'rotation_euler', (R(s), R(-a), 0))
        for n, (js, rest) in self.legs.items():
            a = tuple(legs.get(n, (0, 0))); b = a[0] + rest[0], a[1] + rest[1]; b += (a[2],) if len(a) > 2 else (max(-34, min(34, pitch - b[0] - b[1])),)
            for j, q in zip(js, b): turn(j, q)
            js[0].rotation_euler[0] = R(-sag * (1 if n[1] == 'L' else .3))
        self.body.rotation_euler = (R(roll), R(pitch), 0); self.body.location = (0, y, self.zc + z); turn(self.neck, neck); turn(self.head, head); self.head.rotation_euler[2] = R(turn_); turn(self.tail, -tail, .6 * swing)
        for j, a in zip(self.nose, nose or REST_NOSE): turn(j, a, swing / 6)
        for j, y_ in self.ears: j.rotation_euler = (0, 0, R(-y_ * (42 + ear)))
        # bend the hide over the joints
        S = self.S; V = np.c_[S['V'], np.ones(len(S['V']))]; out = np.zeros((len(V), 3))
        for j, inv, w in zip(self.chain, self.home, S['W']): k = w > 0; out[k] += w[k, None] * (V[k] @ (np.array(self.local(j)) @ inv)[:3].T)
        self.hide.data.vertices.foreach_set('co', out.astype(np.float32).ravel()); self.hide.data.update(); self.co[self.hide.name] = np.c_[out, np.ones(len(out))]

    def show(self, rot):
        gear = {o.name for o in self.gear}; keep = {o.name for o in self.keep}
        for o in self.meshes: o.hide_render = False if o.name in keep else rot == 4 if o.name in gear else (o.name in self.bones) != (rot >= 3)

    def low(self): return min((self.co[o.name] @ np.array(o.matrix_world)[2]).min() for o in self.meshes if not o.hide_render)


# ------------------------------------------------------------------ movement
def stride(kind, q, amp):
    """Leg angles (fore, hind) at phase q: the foot travels back along the ground for two thirds of the step, then is lifted forward."""
    t = (q / (2 * math.pi)) % 1; duty = .68; out = []
    if t < duty: x, z = 1 - 2 * t / duty, 0.
    else: u = (t - duty) / (1 - duty); x, z = -math.cos(math.pi * u), math.sin(math.pi * u) ** 1.0
    for (a, b), rest, lift in ((FORE, REST['F'], .15), (HIND, REST['R'], .10)):
        X, Zv = amp * x, -(a + b) * .980 + lift * z; d = min(math.hypot(X, Zv), (a + b) * .9995); aim_ = math.degrees(math.atan2(X, -Zv)); A = math.degrees(math.acos((a * a + d * d - b * b) / (2 * a * d))); B = math.degrees(math.acos((a * a + b * b - d * d) / (2 * a * b)))
        h, k = aim_ + A, B - 180; out.append((h - rest[0], k - rest[1], -(h + k) * (1 - .6 * z) - 22 * z))
    return out


def gait(kind, t, amp, offs):
    out = {}
    for n, o in zip(('FL', 'FR', 'RL', 'RR'), offs): out[n] = stride(kind, 2 * math.pi * (t + o), amp)[n[0] == 'R']
    return out


def collapse(kind, t):
    """Knees give way, then the animal rolls on to its side. t runs 0..1."""
    a, b = min(1, t / .42), max(0, min(1, (t - .30) / .55)); b = b * b * (3 - 2 * b); k = 1 - .62 * b
    legs = {'FL': mixed((0, 0, 0), (62 * k, -104 * k, -20), a), 'FR': mixed((0, 0, 0), (44 * k, -84 * k, -20), a), 'RL': mixed((0, 0, 0), (38 * k, -58 * k, 10), a), 'RR': mixed((0, 0, 0), (20 * k, -40 * k, 10), a)}
    return dict(legs=legs, pitch=9 * a * (1 - b), roll=82 * b, neck=-12 * a, head=8 * a - 8 * b, y=.10 * b, sag=15 * b, nose=mixed(REST_NOSE, (24, 14, 8, 4, 10, 14), a), ear=24 * a)
