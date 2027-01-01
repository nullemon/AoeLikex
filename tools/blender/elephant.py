"""The war elephant, an Asian bull: hide, trappings, skeleton and gaits. Faces +X.

The hide is one skin: soft shapes are melted together in a distance field, turned into a mesh, wrinkled, coloured
by hand-written rules (dusty back, dark folds, pale freckles on the trunk) and bent over the joints for each pose."""
from core import *
from PIL import ImageDraw

SHOULDER, HIP = (.50, .235, 1.12), (-.58, .225, 1.14)       # where the legs swing from
FORE, HIND = (.66, .33), (.48, .53)                         # upper and lower length; the foot is the rest
REST = {'F': (1, -2), 'R': (5, -9)}
NECK, HEAD = (.60, 0, 1.44), (.88, 0, 1.53)
BROAD = False    # True: one broad forehead instead of twin domes (the portraits, faces.py); the walking sheets of the game are drawn without it and stay as they are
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


def hide_mat(name='hide'):
    """Vertex colours with a net of fine wrinkles, tied to the skin so they do not swim when it moves."""
    if name in MATS: return MATS[name]
    m = MATS[name] = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .82
    c = N.new('ShaderNodeAttribute'); c.attribute_name = 'col'; r = N.new('ShaderNodeAttribute'); r.attribute_name = 'rest'
    v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 19; t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 17; t.inputs['Detail'].default_value = 3
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.75, .75, 1.6); wn = N.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 9; va = N.new('ShaderNodeVectorMath'); va.operation = 'MULTIPLY_ADD'; va.inputs[1].default_value = (.12,) * 3; L.new(r.outputs['Vector'], wn.inputs['Vector']); L.new(wn.outputs['Color'], va.inputs[0]); L.new(r.outputs['Vector'], va.inputs[2]); L.new(va.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], v.inputs['Vector']); L.new(r.outputs['Vector'], t.inputs['Vector'])
    e = N.new('ShaderNodeMapRange'); e.inputs[2].default_value = .12; L.new(v.outputs['Distance'], e.inputs[0]); a = N.new('ShaderNodeMath'); a.operation = 'ADD'; L.new(e.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .45; bp.inputs['Distance'].default_value = .014; L.new(a.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    k = N.new('ShaderNodeMapRange'); k.inputs[2].default_value = .16; k.inputs[3].default_value = .86; L.new(v.outputs['Distance'], k.inputs[0]); s = N.new('ShaderNodeVectorMath'); s.operation = 'SCALE'
    L.new(c.outputs['Color'], s.inputs[0]); L.new(k.outputs[0], s.inputs['Scale']); s.name = 'tint'; L.new(s.outputs[0], b.inputs['Base Color'])
    return m


def skin_mesh(v, f, col, parent, name='hide'):
    o = mesh(v, f, hide_mat(name), parent, cols=col); a = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(v, np.float32).ravel()); return o


# ------------------------------------------------------------------ painted cloth and skin
TEAL, MADDER, TURMERIC, SAFFRON, CREAM, INDIGO, LEAF, GOLD, BROWN, OCHRE = '#0d5f58', '#96301a', '#eeb02a', '#e2701a', '#f6e7bf', '#1d3478', '#3f7a2c', '#f0b83c', '#4a2412', '#dd9a35'


class Art:
    """A picture w by h units, y up, painted with simple block-print shapes and then used as cloth or body paint."""
    D = 300        # dots per unit
    def __init__(self, w, h, col=None):
        self.w, self.h = w, h; self.im = Image.new('RGBA', (int(w * self.D * 2), int(h * self.D * 2)), col or (0, 0, 0, 0)); self.g = ImageDraw.Draw(self.im)
    def q(self, x, y): return x * self.D * 2, (self.h - y) * self.D * 2
    def poly(self, pts, c): self.g.polygon([self.q(*p) for p in pts], fill=c)
    def rect(self, x0, y0, x1, y1, c): self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
    def disc(self, x, y, r, c): self.poly([(x + r * math.cos(a), y + r * math.sin(a)) for a in (k * math.pi / 14 for k in range(28))], c)
    def line(self, pts, t, c):
        self.g.line([self.q(*p) for p in pts], fill=c, width=int(t * self.D * 2), joint='curve')
        for p in (pts[0], pts[-1]): self.disc(*p, t * .5, c)
    def petals(self, x, y, r0, r1, n, w, c, turn=0.):
        for k in range(n):
            a = 2 * math.pi * k / n + turn; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); L = r1 - r0
            self.poly([(x + u[0] * (r0 + L * t) + v[0] * w * e, y + u[1] * (r0 + L * t) + v[1] * w * e) for t, e in ((0, -.3), (.35, -.9), (.6, -1), (.85, -.55), (1, 0), (.85, .55), (.6, 1), (.35, .9), (0, .3))], c)
    def lotus(self, x, y, r, a, b, mid, ring=None):
        if ring: self.disc(x, y, r, ring); self.disc(x, y, r * .86, BROWN)
        k = .80 if ring else 1.; self.petals(x, y, r * .1, r * k, 8, r * .25, b, math.pi / 8); self.petals(x, y, r * .1, r * k * .92, 8, r * .20, a); self.disc(x, y, r * .27, BROWN); self.disc(x, y, r * .20, mid)
    def band(self, y, h, L, kind, a, b, c=None, step=None, vertical=False, x=0.):
        """A border strip from x along L: lozenges, zigzag, dots, teeth or petals in `b` on `a`."""
        T = (lambda u, v: (y + v, x + u)) if vertical else (lambda u, v: (x + u, y + v)); P = lambda pts, col: self.poly([T(*q) for q in pts], col); P([(0, 0), (L, 0), (L, h), (0, h)], a)
        step = L / max(1, round(L / (step or h))); n = round(L / step)
        for k in range(n):
            u = k * step; m = u + step / 2
            if kind == 'lozenge': P([(m - step * .42, h / 2), (m, h * .08), (m + step * .42, h / 2), (m, h * .92)], b); P([(m - step * .18, h / 2), (m, h * .30), (m + step * .18, h / 2), (m, h * .70)], c or a)
            elif kind == 'zigzag': P([(u, h * .1), (m, h * .62), (u + step, h * .1), (u + step, h * .42), (m, h * .95), (u, h * .42)], b)
            elif kind == 'teeth': P([(u, 0), (u + step, 0), (m, h * .9)], b)
            elif kind == 'dots': self.disc(*T(m, h / 2), min(h, step) * .33, b)
            elif kind == 'lotus': self.petals(*T(m, h / 2), 0, h * .46, 6, h * .13, b, math.pi / 6); self.disc(*T(m, h / 2), h * .13, c or a)
    def array(self): return np.array(self.im.resize((self.im.width // 2, self.im.height // 2), Image.BOX)).astype(np.float32) / 255
    def image(self):
        a = self.array(); i = bpy.data.images.new('art', a.shape[1], a.shape[0], alpha=True); i.alpha_mode = 'CHANNEL_PACKED'; i.pixels.foreach_set(a[::-1].ravel()); i.update(); i.pack(); return i


def art_mat(art, rough=.88):
    m = bpy.data.materials.new('art'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'at'; t = N.new('ShaderNodeTexImage'); t.image = art.image(); t.extension = 'EXTEND'; L.new(a.outputs['Vector'], t.inputs[0]); L.new(t.outputs[0], b.inputs['Base Color']); return m


def painted(v, f, at, art, parent, m=None):
    """A mesh wearing a picture: `at` gives the place on the picture, in units, for every point."""
    o = mesh(v, f, m or art_mat(art), parent); a = o.data.attributes.new('at', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([(x / art.w, y / art.h, 0) for x, y in at], np.float32).ravel()); return o


def caparison(W, H):
    """Teal field with one bold row of lotus medallions showing below the rug; a team band all round between gold lines."""
    a = Art(W, H, TEAL); x0, x1 = .140, W - .140; st = (x1 - x0) / 3; y = .345
    while y < H:
        for k in range(3): a.lotus(x0 + st * (k + .5), y, .112, CREAM, SAFFRON, TURMERIC, GOLD)
        for k in range(4):
            for e in (.0, .14): X, Y = x0 + st * k, y - .02 + e; a.petals(X, Y, .0, .040, 4, .015, TURMERIC if e else CREAM, math.pi / 4 if e else 0); a.disc(X, Y, .011, MADDER)
        y += .28
    for x, s in ((0, 1), (W, -1)):      # side borders, mirrored
        R_ = lambda d, e, c: a.rect(min(x + s * d, x + s * e), 0, max(x + s * d, x + s * e), H, c); R_(0, .105, TEAM); R_(0, .016, GOLD); a.band(x + s * .058 - .035, .070, H, 'lozenge', TEAM, CREAM, TEAM, step=.115, vertical=True); R_(.100, .114, GOLD); R_(.114, .132, MADDER); R_(.132, .140, CREAM)
    a.rect(.10, .160, W - .10, .176, GOLD); a.rect(0, 0, W, .160, TEAM); a.rect(0, 0, W, .020, GOLD); a.band(.028, .118, W, 'lotus', TEAM, CREAM, GOLD, step=.142); a.rect(0, .148, W, .162, GOLD); a.band(.176, .040, W - .28, 'teeth', MADDER, CREAM, step=.05, x=.14); return a


def saddle_rug(W, H):
    a = Art(W, H, INDIGO); y = .016; a.rect(0, 0, W, y, GOLD)
    for h, kind, c, d, e, st in ((.060, 'zigzag', MADDER, TURMERIC, None, .075), (.013, None, CREAM, None, None, 1), (.125, 'lotus', TEAM, CREAM, GOLD, .165), (.013, None, CREAM, None, None, 1), (.110, 'lozenge', INDIGO, TURMERIC, MADDER, .11), (.013, None, CREAM, None, None, 1), (.09, 'zigzag', MADDER, TURMERIC, None, .075)):
        a.rect(0, y, W, y + h, c)
        if kind: a.band(y, h, W, kind, c, d, e, step=st)
        y += h
    for x in (0, W - .018): a.rect(x, 0, x + .018, H, GOLD)
    return a


def quilt(W, H, n, m):
    a = Art(W, H, '#d9a94e'); u, v = W / n, H / m
    for i in range(n):
        for k in range(m): x, y = i * u, k * v; a.poly([(x, y + v / 2), (x + u / 2, y), (x + u, y + v / 2), (x + u / 2, y + v)], ('#8a2f16', '#b8702a')[(i + k) % 2]); a.disc(x + u / 2, y + v / 2, min(u, v) * .09, CREAM)
    for i in range(-m, n + m):
        for s in (1, -1): a.line([(i * u, 0 if s > 0 else H), (i * u + m * u, H if s > 0 else 0)], .007, '#5a1e0e')
    return a


def forehead(W, H):
    a = Art(W, H, TEAM); a.rect(0, H - .030, W, H, GOLD); a.band(H - .085, .055, W, 'zigzag', MADDER, CREAM, step=.05); a.rect(0, H - .098, W, H - .085, GOLD)
    a.lotus(W / 2, H * .53, .060, CREAM, TURMERIC, MADDER, GOLD)
    for s in (-1, 1): a.petals(W / 2 + s * .105, H * .62, 0, .036, 6, .011, CREAM); a.petals(W / 2 + s * .075, H * .40, 0, .028, 6, .009, CREAM)
    a.petals(W / 2, H * .27, .0, .045, 4, .014, CREAM, math.pi / 4); a.disc(W / 2, H * .27, .012, GOLD); return a


WHITE_, OCH, RED = '#fbf1d6', '#eda033', '#b5401c'
def vine(a, pts, side=1, c=OCH, leaf=WHITE_, t=.012, step=2):
    """Wavy stem with leaves and dots, drawn through points."""
    q = spline(pts, 8); a.line([tuple(p) for p in q], t, c)
    for k in range(2, len(q) - 1, 3 * step):
        d = q[k + 1] - q[k - 1]; d = d / np.linalg.norm(d); n = np.array((-d[1], d[0])) * (1 if (k // (3 * step)) % 2 else -1) * side; a.petals(*(q[k] + n * .004), 0, .040, 1, .013, leaf, math.atan2(n[1], n[0]) - .5)
        a.disc(*(q[k] - n * .028), .009, c)


def side_paint():
    """Seen from the side: x forward, z up, in body units."""
    a = Art(1.3, 2.2); X = lambda x: HEAD[0] + x * HS; Z = lambda z: HEAD[2] + z * HS
    a.lotus(X(.012), Z(.165), .072, WHITE_, OCH, RED)
    for k in range(14): t = 2 * math.pi * k / 14; a.disc(X(.012) + .098 * math.cos(t), Z(.165) + .098 * math.sin(t), .0095, WHITE_)
    a.line([(X(.055 + .075 * math.cos(t)), Z(.030 + .055 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 24)], .010, OCH)
    for t in np.linspace(.2, 2 * math.pi, 13): a.disc(X(.055 + .108 * math.cos(t)), Z(.030 + .085 * math.sin(t)), .008, WHITE_)
    vine(a, [(X(-.08), Z(-.30)), (X(-.05), Z(-.20)), (X(.03), Z(-.14)), (X(.10), Z(-.12)), (X(.15), Z(-.20))])
    n = NOSE; vine(a, [(n[0] - .02, n[2] + .06), (n[0] + .035, n[2] - .08), (n[0] - .035, n[2] - .22), (n[0] + .025, n[2] - .36), (n[0] - .025, n[2] - .50), (n[0] + .012, n[2] - .62), (n[0], n[2] - .74)])
    return a


def front_paint():
    """Seen from the front: y across (shifted), z up. Rows of petals and dots down the trunk."""
    a = Art(1., 2.2); n = NOSE
    for k in range(9):
        z = n[2] - .02 - .088 * k; w = .070 - .0045 * k
        a.poly([(.5 - w, z + .034), (.5, z - .012), (.5 + w, z + .034), (.5 + w, z + .017), (.5, z - .032), (.5 - w, z + .017)], (OCH, WHITE_, RED)[k % 3]); a.disc(.5, z + .030, .011, WHITE_ if k % 3 != 1 else OCH)
    return a


def ear_paint(rim, hub):
    a = Art(.6, .9); T = lambda p: (p[0] + .5, p[1] + .5); q = [np.array(p) for p in rim]
    for t, r, c in ((.80, .0105, WHITE_), (.68, .0, OCH)):
        pts = [T(hub + (p - hub) * t) for p in q[3:-3]]
        if r: [a.disc(*p, r, c) for p in pts[::1]]
        else: a.line(pts, .011, c)
    c = hub + np.array((-.205, .02)); a.lotus(*T(c), .062, WHITE_, OCH, RED); vine(a, [T(c + d) for d in ((-.01, -.085), (.03, -.15), (.01, -.22), (.05, -.29))]); return a


def paint_over(m, src, arts):
    """Lay pictures over the colour `src` of a skin material. arts: (picture, place attribute, strength attribute)."""
    N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    for art, at, k in arts:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = at; t = N.new('ShaderNodeTexImage'); t.image = art.image(); t.extension = 'CLIP'; L.new(a.outputs['Vector'], t.inputs[0]); w = N.new('ShaderNodeAttribute'); w.attribute_name = k; u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; L.new(w.outputs['Fac'], u.inputs[0]); L.new(t.outputs['Alpha'], u.inputs[1])
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(u.outputs[0], x.inputs[0]); L.new(src, x.inputs[6]); L.new(t.outputs[0], x.inputs[7]); src = x.outputs[2]
    L.new(src, b.inputs['Base Color'])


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
    c = lambda x, y, z: (H.x + x, y, H.z + z); s = smin(egg(P, c(-.02, 0, .06), (.20, .205, .28)), smin(egg(P, c(.035, 0, .250), (.155, .215, .150)), egg(M, c(.030, .110, .232), (.140, .100, .142)), .10) if BROAD else egg(M, c(.040, .096, .245), (.150, .122, .165)), .06)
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
    s = (n.z - z + .10); d += -.013 * line(2 * math.pi * (s / .058 + .5 * wob + .15 * np.sin(6 * y))) * np.clip(wn * 1.4 - .2, 0, 1) * np.clip(.55 + 1.2 * N[:, 0], .35, 1)
    fr, re = ws('FL0', 'FL1', 'FL2', 'FR0', 'FR1', 'FR2'), ws('RL0', 'RL1', 'RL2', 'RR0', 'RR1', 'RR2')
    for wl, kn, sg in ((fr, .47, 1), (re, .66, -1)):
        d += -.014 * line(2 * math.pi * (z / .062 + .6 * wob)) * bell(z, kn, .10) * wl; d += -.010 * line(2 * math.pi * (z / .05 + .5 * wob)) * bell(z, .155, .045) * wl
        d += -.011 * line(2 * math.pi * ((z + sg * .35 * x) / .085 + 1.1 * wob)) * bell(z, kn + .24, .16) * wl
    d += -.016 * line(2 * math.pi * ((x - .55 * z) / .10 + .8 * wob)) * bell(x, -.30, .13) * bell(z, .98, .17) * (ay > .2)        # flank
    d += -.016 * line(2 * math.pi * ((x + .5 * z) / .095 + .8 * wob)) * bell(x, .28, .10) * bell(z, 1.02, .22) * (ay > .15)      # behind the elbow
    d += -.015 * line(2 * math.pi * ((.6 * z - ay) / .075 + .7 * wob)) * bell(x, .80, .16) * bell(z, 1.10, .20) * (N[:, 0] > 0)     # chest and throat
    d += -.012 * line(2 * math.pi * ((x + .3 * z) / .075 + .6 * wob)) * ws('neck') * np.clip(1.5 - 2 * N[:, 2], 0, 1)
    d += .020 * (speck(V, 3.2) - .5) * ws('tr'); d += -.022 * line(2 * math.pi * ((x - .75 * z) / .17 + 1.0 * wob + .3)) * bell(x, -.42, .16) * bell(z, 1.12, .20) * (ay > .2)      # big loose folds of the flank
    d += -.018 * line(2 * math.pi * ((z + .25 * x) / .12 + 1.2 * wob)) * (bell(x, -.72, .12) + bell(x, .50, .10)) * bell(z, 1.12, .20) * (ay > .12)
    d = np.where(d < 0, d * 1.6, d); V2 = V + N * d[:, None]; V2[:, 2] = np.where(z < .012, z, V2[:, 2])
    # colour
    L3 = lambda h_: np.array(lin(h_)); mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]; base = np.repeat(L3('#ffffff')[None], len(V), 0)
    n1, n2, n3 = speck(V, 2.6), speck(V, 7), speck(V, 21); dust = np.clip(N[:, 2] * 1.1 - .15, 0, 1) * np.clip((z - .9) * 1.6, 0, 1)
    up = np.clip((n1 - .25) * 1.1, 0, 1); info = dict(dust=dust * (.45 + .75 * up), mud=np.clip((.42 - z) / .42, 0, 1) * (.4 + .8 * n2) * (1 - wn), crease=np.clip(-d / .013, 0, 1), under=np.clip(-N[:, 2], 0, 1) * (z > .2),
        pale=np.clip((n3 * .65 + n2 * .35 - .47) * 7, 0, 1) * np.clip(wn * np.clip(1.15 - (n.z - z) * .55, .3, 1) + .8 * ws('head') * bell(x, H.x + .20, .13) * (z < H.z + .10), 0, 1), blotch=(n1 * .5 + n2 * .5 - .5))
    return dict(V=V2, faces=faces, N=N, W=W, J=J, F=trunkless, face=face, lo=lo, info=info, mix=mix)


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
        c = mix(c, L3('#b79c74'), I['dust'] * .72); c = mix(c, L3('#8d7458'), I['mud'] * .55); c = mix(c, L3('#b89a88'), I['pale'] * .62); c = mix(c, c0 * .55, I['under'] * .5); c = mix(c, c * .20, I['crease'] * 1.0)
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
        at = []; a, b, dk = np.array(lin(coat)), np.array(lin('#d6ab90')), np.array(lin('#4d4641'))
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
        f += [(m * n + k, m * n + k + 1, N + m * n + k + 1, N + m * n + k) for k in range(n - 1)]; o = skin_mesh(v, f, col, ej, 'ear'); self.earart = (rim, hub)
        for nm, val in (('at', [((p[0] + .5) / .6, (p[2] + .5) / .9, 0) for p in v]),): q = o.data.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', np.array(val, np.float32).ravel())
        q = o.data.attributes.new('on', 'FLOAT', 'POINT'); q.data.foreach_set('value', np.ones(len(v), np.float32) * .92)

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
        # skull: high airy dome, hollow temples, deep eye sockets, one nose hole between them, long tusk sockets
        lo = np.array((-.34, -.30, -.52)); G_ = np.meshgrid(*[np.arange(a, b, CELL, np.float32) for a, b in zip(lo, (.36, .30, .48))], indexing='ij', sparse=True); M_ = [G_[0], abs(G_[1]), G_[2]]
        q = smin(egg(G_, (-.05, 0, .10), (.17, .19, .24)), egg(M_, (-.01, .080, .235), (.135, .115, .145)), .05); q = smin(q, cone(M_, (.06, .045, .02), (.155, .085, -.33), .105, .055), .05); q = smin(q, egg(M_, (.05, .155, .015), (.10, .040, .045)), .04)
        q = -smin(-q, egg(M_, (.01, .225, .13), (.10, .075, .10)), .04); q = -smin(-q, egg(M_, (.120, .150, .025), (.055, .060, .050)), .02); q = -smin(-q, egg(G_, (.15, 0, .10), (.07, .085, .040)), .02); q = -smin(-q, egg(G_, (.20, 0, -.25), (.10, .022, .22)), .03)
        jaw = smin(cone(M_, (-.09, .115, -.06), (-.05, .105, -.27), .040, .055), cone(M_, (-.05, .10, -.27), (.13, .015, -.40), .052, .030), .03); v, f = nets(np.minimum(q, jaw), lo); T.append(mesh(v, f.tolist(), bone, hd))
        T += [ball(.050, hollow, hd, (.080, y * .128, .025), seg=10) for y in (1, -1)] + [ball(.060, hollow, hd, (.095, 0, .10), (.6, 1.2, .6), seg=10)]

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

    def hang(self, x0, x1, low, art, grow, scallop=0, deep=.03, nx=72, ns=30, folds=4.6, tag=None):
        """A cloth over the back, wearing `art` with its lower edge along the hem on both sides. Returns the two hems, front to back order rising in x."""
        rows, at = [], []
        for i in range(nx + 1):
            u = i / nx; x = x0 + (x1 - x0) * u; row, pl = [], []
            for side in (-1, 1):
                hem = low - .030 * math.sin(math.pi * u) - (scallop * abs(math.sin(math.pi * u * 8)) ** .7 if scallop else 0); p, t = self.drape(x, hem, grow, side, ns); hang = np.clip((1.42 - p[:, 2]) / .42, 0, 1.15)
                w = 2 * math.pi * folds * (u + .02 * np.sin(5 * hang + side)) + side * .7; p[:, 1] += side * hang * deep * (1.0 + 1.0 * np.sin(w) + .35 * np.sin(2.3 * w + 1)); p[:, 0] += .024 * hang * np.sin(w + 1.2)
                L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); row.append(p); pl.append(np.stack([np.full(ns, x - x0), (1 - t) * L], -1))
            rows.append(np.concatenate([row[0][::-1], row[1][1:]])); at.append(np.concatenate([pl[0][::-1], pl[1][1:]]))
        m = 2 * ns - 1; f = [(i * m + k, i * m + k + 1, i * m + m + k + 1, i * m + m + k) for i in range(nx) for k in range(m - 1)]; o = painted(np.concatenate(rows), f, np.concatenate(at), art, self.tr); self.gear.append(o)
        for r in (rows[0], rows[-1]): self.gear.append(tube(r, .012, mat(GOLD, .35, .6), self.tr, seg=5))
        return [r[0] for r in rows], [r[-1] for r in rows]

    def fringe(self, line, L, parent, cols, n=None, w=.013, up=(0, 0, 1)):
        """Loose threads hanging from a line of points, in turning colours."""
        q = np.array([tuple(p) for p in line]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = n or int(s[-1] / .020); v, f, c = [], [], []; U = np.array(up, float)
        for k in range(n):
            t = s[-1] * (k + .5) / n; p, a = (np.array([np.interp(x, s, q[:, j]) for j in range(3)]) for x in (t, t + .01)); d = a - p; d = d / (np.linalg.norm(d) + 1e-6); d = d if d.any() else np.array((1, 0, 0.)); o = np.cross(d, U); l = L * rnd.uniform(.82, 1.1); i = len(v); h = lin(cols[k % len(cols)])
            for z, r in ((0, w * .8), (-l * .55, w), (-l, w * .55)): v += [p + U * z + d * r * e + o * r * g for e, g in ((-.7, -.5), (.7, -.5), (0, .8))]; c += [[x * (1. if z else .6) for x in h]] * 3
            f += [(i + a * 3 + b, i + a * 3 + (b + 1) % 3, i + a * 3 + 3 + (b + 1) % 3, i + a * 3 + 3 + b) for a in (0, 1) for b in range(3)]
        self.gear.append(mesh(v, f, mat('#ffffff', .85, vcol=True), parent, cols=c, smooth=False))

    def tassel(self, at, L, parent, col, cap=GOLD):
        at = Vector(at); g = mat(cap, .35, .7); self.gear += [ball(L * .20, g, parent, at, seg=8), loft([(-L, L * .23, L * .23), (-L * .6, L * .20, L * .20), (-L * .26, L * .13, L * .13), (-L * .1, L * .10, L * .10)], mat(col, .9, noise=.5, scale=60, grain=(1, 1, .1)), parent, loc=at, sub=2, seg=9), tube([at + Vector((L * .16 * math.cos(a), L * .16 * math.sin(a), -L * .30)) for a in (k * math.pi / 4 for k in range(8))], L * .05, g, parent, seg=5, closed=True)]

    def twist(self, path, r, cols, parent=None, closed=True, turns=16.):
        """Thick rope of two strands wound round each other along a path."""
        q = np.array([tuple(p) for p in path]); q = np.vstack([q, q[:1]]) if closed else q; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(s[-1] / (r * 1.1)); t = np.linspace(0, s[-1], n, endpoint=not closed); P = np.stack([np.interp(t, s, q[:, k]) for k in range(3)], -1)
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
        if not closed: T[0], T[-1] = P[1] - P[0], P[-1] - P[-2]
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; A = np.cross(T, (.31, .17, .93)); A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-9; B = np.cross(T, A); w = 2 * math.pi * np.round(s[-1] / (r * 7)) * t / s[-1]
        for k, c in enumerate(cols): g = w + 2 * math.pi * k / len(cols); self.gear.append(tube((P + (A * np.cos(g)[:, None] + B * np.sin(g)[:, None]) * r * .52).tolist(), r * .62, mat(c, .9), parent or self.tr, seg=6, closed=closed))

    def knot(self, at, r, cols, parent=None):
        at = Vector(at); p = parent or self.tr; self.gear += [ball(r, mat(cols[0], .9), p, at, (1.3, .8, .9), seg=8), ball(r * .8, mat(cols[1], .9), p, at + Vector((r * .5, 0, -r * .7)), (.9, .9, 1.2), seg=8)]
        for s in (-1, 1): self.twist([at + Vector((0, 0, -r * .5)), at + Vector((s * r * .9, 0, -r * 2.6)), at + Vector((s * r * 1.3, 0, -r * 5))], r * .42, cols, p, closed=False); self.tassel(at + Vector((s * r * 1.3, 0, -r * 5)), r * 2.6, p, MADDER)

    def bell(self, at, r, parent, m):
        self.gear.append(loft([(-r * 1.9, r * 1.15, r * 1.15), (-r * 1.5, r * .95, r * .95), (-r * .5, r * .70, r * .70), (0, r * .25, r * .25)], m, parent, loc=at, sub=2, seg=10)); self.gear.append(ball(r * .42, mat('#5b371d', .8), parent, Vector(at) + Vector((0, 0, -r * 2.0)), seg=6))

    def around(self, x, tilt, r, m, grow=.012, F='F', c=1.28, n=32, over=False):
        """Rope lying on the hide round the body at station x, leaning `tilt` per unit of height."""
        a = np.linspace(0, 2 * math.pi, n, endpoint=False); d = np.stack([np.sin(a) * tilt, np.cos(a), np.sin(a)], -1); p = np.repeat(np.array((x, 0, c))[None], n, 0); q = p + d * (cast(self.S[F], self.S['lo'], p, d, .85) + grow)[:, None]
        if over:      # on top of the cloth, tucked in below its hem
            for s in (1, -1):
                w, _ = self.drape(x, 1.0, .06, s, 40); k = (q[:, 1] * s >= -1e-6) & (q[:, 2] > 1.02); t = np.interp(-q[k, 2], -w[:, 2], w[:, 1] * s); q[k, 1] = s * np.maximum(abs(q[k, 1]), t); q[k, 2] += np.clip(d[k, 2], 0, 1) * .035
        if m: self.gear.append(tube(q, r, m, self.tr, seg=8, closed=True))
        return q

    def trappings(self):
        """War harness: caparison, saddle rug, quilted seat, ropes, bells, forehead cloth, body paint, spare weapons."""
        gold, bronze, team = mat(GOLD, .3, .75), mat('#b87428', .35, .7), mat(TEAM, .85); hs, tr = self.skull, self.tr; G = self.gear.append; ropes = ('#c99a55', '#8a5a2c'); H = np.array(HEAD)
        # body paint
        S = self.S; V, N = S['V'], S['N']; W = lambda *k: sum(S['W'][S['J'].index(i)] for i in k); face = W('head', *['n%d' % k for k in range(6)])
        side, front = np.clip(abs(N[:, 1]) * 2.4 - 1.0, 0, 1) * np.clip(face * 1.6 - .5, 0, 1), np.clip(N[:, 0] * 3 - 1.7, 0, 1) * np.clip(W(*['n%d' % k for k in range(6)]) * 2 - .6, 0, 1)
        for nm, val in (('aside', np.c_[V[:, 0] / 1.3, V[:, 2] / 2.2, 0 * V[:, 0]]), ('afront', np.c_[V[:, 1] + .5, V[:, 2] / 2.2, 0 * V[:, 0]])): q = self.hide.data.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', val.astype(np.float32).ravel())
        for nm, val in (('kside', side), ('kfront', front)): q = self.hide.data.attributes.new(nm, 'FLOAT', 'POINT'); q.data.foreach_set('value', (val * .9).astype(np.float32))
        m = hide_mat(); paint_over(m, m.node_tree.nodes['tint'].outputs[0], [(side_paint(), 'aside', 'kside'), (front_paint(), 'afront', 'kfront')]); m = hide_mat('ear'); paint_over(m, m.node_tree.nodes['tint'].outputs[0], [(ear_paint(*self.earart), 'at', 'on')])
        # caparison: scalloped, fringed, a tassel in every notch
        x0, x1 = -.70, .30; hems = self.hang(x0, x1, 1.05, caparison(x1 - x0, 1.6), .018, scallop=.045)
        for h in hems:
            h = [Vector(p) for p in h]; self.fringe(h, .050, tr, (GOLD, GOLD, SAFFRON, GOLD, GOLD, CREAM))
            for k in range(0, 9): p = h[k * 9]; self.tassel(p + Vector((0, 0, -.005)), .095, tr, (MADDER, TEAM)[k % 2])
        # saddle rug and seat
        for h in self.hang(-.48, .18, 1.52, saddle_rug(.66, 1.), .046, deep=.012, nx=30, ns=18, folds=3): self.fringe(h, .050, tr, (CREAM, SAFFRON, CREAM, INDIGO))
        o, rows = sweep([(-.43, 1.60, .24, .24), (-.40, 1.61, .275, .275), (-.14, 1.62, .285, .290), (.12, 1.61, .275, .275), (.15, 1.60, .24, .24)], mat(CREAM), tr, sub=9, seg=72); bpy.data.objects.remove(o); n = len(rows[0]); L = len(rows); a = quilt(.60, 1.80, 4, 11); v, at = [], []
        for i, r in enumerate(rows):
            for k, p in enumerate(r): u, w = i / (L - 1), k / n; c = Vector((p.x, 0, 1.61)); e = abs(math.sin(math.pi * (4 * u + 11 * w)) * math.sin(math.pi * (4 * u - 11 * w))) ** .5; v.append(c + (p - c) * (.985 + .055 * e)); at.append((u * .60, min(w, 1 - w) * 1.80))
        G(painted(v, [(i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k) for i in range(L - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(len(v) - n, len(v)))], at, a, tr))
        for x in (-.415, .135): self.twist([(x, .272 * math.cos(R(a_)), 1.61 + .272 * math.sin(R(a_))) for a_ in range(20, 161, 10)], .018, (MADDER, TURMERIC), closed=False)
        # girths over the cloth, knotted at the side
        for x in (-.235, -.105): q = self.around(x, 0, .020, None, .010, over=True); self.twist(q, .024, ropes)
        for s in (1, -1): w, _ = self.drape(-.17, 1.0, .10, s, 30); k = int(np.argmin(abs(w[:, 2] - 1.30))); self.knot(w[k] + np.array((0, s * .012, 0)), .034, ropes)
        # breast rope, and a studded collar with big bells
        q = self.around(.56, -.45, .024, None, .016); self.twist(q, .022, ropes)
        q = self.around(.70, -.30, .03, None, .006, c=1.34, n=48); G(tube(q[27:46].tolist(), .026, mat(MADDER, .8), tr, seg=8))
        for k, p in enumerate(q):
            if not 27 <= k < 46: continue      # hidden behind the ears
            o = Vector((0, math.cos(2 * math.pi * k / 48), math.sin(2 * math.pi * k / 48)))
            if k % 2 == 0: G(ball(.018, gold, tr, p + o * .022, seg=8))
            if 24 < k < 48 and k % 3 == 0: self.bell(Vector(p) + o * .02 + Vector((.02, 0, -.02)), .062 if k == 36 else .044 if k % 2 else .034, tr, gold)
        # crupper
        c = spline([(-.66, .22, 1.66), (-.82, .15, 1.53), (-.955, .0, 1.32), (-.82, -.15, 1.53), (-.66, -.22, 1.66)], 6); o = np.array((-.55, 0, 1.30)); u = (c - o) / np.linalg.norm(c - o, axis=1, keepdims=True); c = o + u * (cast(S['F'], S['lo'], np.repeat(o[None], len(c), 0), u, .7) + .012)[:, None]; self.twist(c, .019, ropes, closed=False)
        for k in range(2, len(c) - 2, 3): self.tassel(Vector(c[k]) + Vector((-.012, 0, 0)), .070, tr, (TURMERIC, MADDER)[k % 2])
        # forehead cloth, laid on the domes and ending in a point on the trunk
        v, at = [], []; nn, nr = 17, 18; A = forehead(.34, .53 * HS)
        for r in range(nr + 1):
            t = r / nr; z = .365 - .53 * t; w = .158 * (1 - .10 * t) if t < .55 else .158 * .945 * (1 - (t - .55) / .45) ** .8 + .004
            for k in range(nn):
                y = w * (2 * k / (nn - 1) - 1); p = H + np.array((-.02, y, z)) * HS; v.append((-.02 + cast(S['face'], S['lo'], p, (1, 0, 0), .46) / HS + .014, y, z)); at.append((.17 + y, (z + .165) * HS))
            row = v[-nn:]; pk = max(p[0] for p in row); v[-nn:] = [(max(p[0], pk - .045 - .10 * (p[1] / .15) ** 2) if t < .5 else p[0], p[1], p[2]) for p in row]      # stretched over the groove
        G(painted(v, [(r * nn + k, r * nn + k + 1, r * nn + nn + k + 1, r * nn + nn + k) for r in range(nr) for k in range(nn - 1)], at, A, hs)); L_, R_ = [v[r * nn] for r in range(nr)], [v[r * nn + nn - 1] for r in range(nr)]; tip = v[nr * nn + nn // 2]
        self.twist([*L_, tip, *R_[::-1]], .013, (GOLD, '#b87428'), hs, closed=False); self.fringe([*[Vector(p) + Vector((.004, 0, -.004)) for p in L_[nr // 2:]], tip, *[Vector(p) + Vector((.004, 0, -.004)) for p in R_[:nr // 2 - 1:-1]]], .042, hs, (GOLD, CREAM, GOLD, SAFFRON)); self.tassel(Vector(tip) + Vector((.012, 0, -.004)), .085, hs, MADDER)
        for r, k, q in ((4, 8, .030), (5, 3, .022), (5, 13, .022), (14, 8, .024)): p = Vector(v[r * nn + k]); G(ball(q, bronze, hs, p, (.35, 1, 1), seg=12)); G(ball(q * .45, gold, hs, p + Vector((q * .32, 0, 0)), seg=8))
        # tusks: bronze sockets with bands and a ring further out
        T = [Vector(p) for p in ((.205, 0, -.250), (.245, 0, -.315), (.300, 0, -.378), (.36, 0, -.430), (.44, 0, -.468), (.52, 0, -.482))]
        for s in (1, -1):
            Y = lambda x: s * np.interp(x, [.18, .245, .345, .48, .62], [.122, .142, .168, .180, .165]); q = [Vector((p.x, Y(p.x), p.z)) for p in T]; G(tube(q[:4], [.057, .055, .053, .051], bronze, hs, seg=14))
            for a, b, r, m_ in ((q[0], q[1], .063, gold), (q[1], q[2], .061, gold), (q[3], q[4], .060, gold), (q[4], q[5], .050, gold), (q[5], q[4], .046, bronze)): d = (b - a).normalized(); G(rod(a - d * .011, a + d * .011, r, m_, hs, seg=14))
        # ear tassels
        for ej, s in self.ears:
            for x, z, l in ((-.34, -.300, .10), (-.205, -.452, .12)): self.tassel((x, s * .11 * (1 if z < -.4 else .5), z), l, ej, SAFFRON if z < -.4 else MADDER)
        # anklets with bells
        for n_, (js, _) in self.legs.items():
            z, r = (-.205, .134) if n_[0] == 'F' else (-.375, .122); j = js[1]
            for dz, w, m_ in ((.030, .015, gold), (0, .017, mat(MADDER, .8)), (-.030, .015, gold)): G(tube(ringpts(r, r * .98, z + dz, n=20), w, m_, j, seg=6, closed=True))
            for k in range(10): a = 2 * math.pi * k / 10; self.bell((r * 1.06 * math.cos(a), r * 1.04 * math.sin(a), z - .038), .017, j, gold)
        # javelins in a quiver behind the seat, a hide shield below it, long spares lashed along the left side
        steel, cane = mat('#dfe7ee', .3, .4), mat('#c88a3a', .7)
        for s in (1, -1):
            a, b = Vector((-.40, s * .50, 1.40)), Vector((-.62, s * .37, 1.86)); d = (b - a).normalized(); G(rod(a, b, .060, mat('#7a3e1c', .75, noise=.3, scale=25), tr, .078, seg=14)); G(ball(.060, bronze, tr, a, seg=10))
            for t, r, m_ in ((.10, .068, gold), (.50, .075, mat(TURMERIC, .8)), (.58, .076, mat(INDIGO, .8)), (.96, .086, gold)): p = a.lerp(b, t); G(rod(p - d * .014, p + d * .014, r, m_, tr, seg=14))
            for k in range(5):
                o = Vector((.038 * math.cos(k * 2.51), .038 * math.sin(k * 2.51), 0)) if k else Vector(); e = b + o * 1.5 + d * (.22 + .05 * ((k * 3) % 4)); G(rod(b + o - d * .1, e, .010, cane, tr, seg=6)); G(rod(e, e + d * .035, .020, steel, tr, .022, seg=6)); G(rod(e + d * .035, e + d * .13, .022, steel, tr, .002, seg=6)); G(rod(e - d * .045, e - d * .01, .018, mat(MADDER, .9), tr, .022, seg=6))
            self.shield((-.545, s * .575, 1.30), .155, s)
        for k, (dy, dz) in enumerate(((0, 0), (.028, .020), (.0, .042))):
            a, b = Vector((-1.02, .49 + dy, 1.16 + dz)), Vector((.13, .56 + dy, 1.50 + dz)); d = (b - a).normalized(); G(rod(a, b, .013, cane, tr, seg=6)); G(rod(b, b + d * .05, .024, bronze, tr, .024, seg=6)); G(rod(b + d * .05, b + d * .19, .028, steel, tr, .003, seg=6))
        self.remains()

    def shield(self, at, r, s, parent=None, flat=False):
        """Round hide shield with rays, rim and studs, facing sideways."""
        a = Art(2 * r, 2 * r, GOLD); a.disc(r, r, r * .93, TEAM); a.petals(r, r, r * .25, r * .84, 12, r * .11, CREAM); a.disc(r, r, r * .36, BROWN); a.disc(r, r, r * .31, SAFFRON); v, f, at_ = [], [], []; n = 24; m = 6
        j = joint(parent or self.tr, at); j.rotation_euler = (R(24), R(-14), 0) if flat else (R(-s * 78), 0, 0); before = len(self.gear)
        for i in range(m + 1):
            for k in range(n): t = i / m; x, y = r * t * math.cos(2 * math.pi * k / n), r * t * math.sin(2 * math.pi * k / n); v.append((x, y, .055 * (1 - t * t))); at_.append((r + x, r + y))
        f = [(i * n + k, i * n + (k + 1) % n, i * n + n + (k + 1) % n, i * n + n + k) for i in range(m) for k in range(n)]; o = [painted(v, f, at_, a, j), tube(ringpts(r, r, 0), .012, mat(GOLD, .3, .75), j, seg=6, closed=True), ball(.036, mat('#b87428', .35, .7), j, (0, 0, .055), (1, 1, .7), seg=10)]
        o += [ball(.013, mat(GOLD, .3, .75), j, (r * .92 * math.cos(q), r * .92 * math.sin(q), .012), seg=6) for q in (k * math.pi / 5 for k in range(10))]
        if not flat: self.gear += o
        return o

    def remains(self):
        """What is left of the harness on the bones: a torn cloth fallen over the ribs, later a few scraps."""
        self.pose(**collapse('elephant', 1.)); P = []
        for o in bpy.data.objects:
            if o.name in self.bones: M = np.array(self.world(o)); c = np.array([v.co[:] for v in o.data.vertices]); P.append(np.c_[c, np.ones(len(c))] @ M[:3].T)
        Q = np.concatenate(P); g0 = Q[:, 2].min(); self.floor = joint(self.root); d = .022; x0, x1, y0, y1 = -1.05, .75, -1.55, .55; nx, ny = int((x1 - x0) / d), int((y1 - y0) / d); Hf = np.zeros((nx + 1, ny + 1)); i, k = np.round((Q[:, 0] - x0) / d).astype(int), np.round((Q[:, 1] - y0) / d).astype(int); ok = (i >= 0) & (i <= nx) & (k >= 0) & (k <= ny)
        np.maximum.at(Hf, (i[ok], k[ok]), Q[ok, 2] - g0)
        for _ in range(5): Hf = np.maximum.reduce([Hf, *[np.roll(Hf, q, a) - .016 for q in (1, -1) for a in (0, 1)]])      # cloth sinks a little between the ribs
        for _ in range(3): Hf = np.maximum(Hf - .02, (Hf + sum(np.roll(Hf, q, a) for q in (1, -1) for a in (0, 1))) / 5)
        self.rags = {3: [], 4: []}; art = caparison(1., 1.6); im = np.array(art.im).astype(float); h_, w_ = im.shape[:2]; dirt = np.array(Image.fromarray((np.random.RandomState(3).rand(40, 26) * 255).astype(np.uint8)).resize((w_, h_), Image.BICUBIC))[..., None] / 255.
        im[..., :3] = im[..., :3] * (.42 + .38 * dirt) + np.array((70, 50, 30)) * .22 * (im[..., 1:2] > 8); art.im = Image.fromarray(im.clip(0, 255).astype(np.uint8), 'RGBA'); m = art_mat(art, .95); X, Y = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1), indexing='ij'); sag = .020 * np.sin(X * 19 + 3 * np.sin(Y * 7)) + .014 * np.sin(Y * 23 + X * 9); Z = Hf + .022 + np.maximum(sag, -.012)
        sm = sum(np.roll(Z, k, 0) for k in range(-4, 5)) / 9; run = np.cumsum(np.hypot(np.diff(Y, axis=1, prepend=Y[:, :1]), np.diff(sm, axis=1, prepend=sm[:, :1])), 1); run = (run - run[:, [int((-1.15 - y0) / d)]] + .02).ravel()      # length along the cloth, so the print is not stretched
        tear = speck(np.stack([X, Y, 0 * X], -1), 5.5) * .65 + speck(np.stack([X, Y, 0 * X + 3], -1), 14) * .35
        for rot, cx, cy, rx, ry, a_, lim in ((3, -.30, -.62, .40, .52, .80, .60), (4, -.26, -.42, .46, .40, .50, .43)):
            e = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2; keep = (e * .45 + tear * .75 < a_) & (tear < lim); idx = np.arange(X.size).reshape(X.shape)
            f = [(idx[a, b], idx[a + 1, b], idx[a + 1, b + 1], idx[a, b + 1]) for a in range(nx) for b in range(ny) if keep[a, b] and keep[a + 1, b + 1]]
            if f: used = sorted({q for w in f for q in w}); new = {q: n for n, q in enumerate(used)}; v = np.stack([X, Y, Z], -1).reshape(-1, 3)[used]; self.rags[rot].append(painted(v, [tuple(new[q] for q in w) for w in f], [(p[0] + .82, run[q]) for p, q in zip(v, used)], art, self.floor, m))
        self.rags[3] += self.shield((-.92, -.98, .17), .165, 1, self.floor, True); cane, steel = mat('#8f6a3a', .8), mat('#a9a49a', .5, .3)
        for a, b in (((.05, -1.02, .10), (.66, -.90, .15)), ((.10, -1.06, .09), (.74, -1.04, .12)), ((-.75, -.98, .02), (-1.2, -.80, .02))): o = [rod(a, b, .011, cane, self.floor, seg=6), rod(b, Vector(b) + (Vector(b) - Vector(a)).normalized() * .12, .022, steel, self.floor, .003, seg=6)]; self.rags[3] += o; self.rags[4] += o[:1]
        for r in ((.30, -.98), (.52, -.86), (.40, .42)): o = ball(.040, mat('#9a6a2a', .5, .6), self.floor, (*r, .03), (1, 1, 1.2), seg=8); self.rags[3].append(o); self.rags[4].append(o)

    def world(self, o):
        """Matrix relative to the root, worked out without waiting for the scene to update."""
        return self.local(o)

    # -------------------------------------------------------------- posing
    def local(self, o):
        m = o.matrix_basis.copy()
        while o.parent and o.parent != self.root: o = o.parent; m = o.matrix_basis @ m
        return m

    def pose(self, legs, pitch=0, roll=0, neck=0, head=0, tail=0, nose=None, ear=0, x=0, y=0, z=0, turn_=0, swing=0, sag=0):
        """legs: two to four angles each; without the third the sole stays level, the fourth is a tilt to the side (see plant). turn_: head to the side; swing: trunk to the side; sag: the upper legs of a fallen animal sink."""
        turn = lambda o, a, s=0: setattr(o, 'rotation_euler', (R(s), R(-a), 0))
        for n, (js, rest) in self.legs.items():
            a = tuple(legs.get(n, (0, 0))); b = a[0] + rest[0], a[1] + rest[1]; b += a[2:] if len(a) > 2 else (max(-34, min(34, pitch - b[0] - b[1])),)
            for j, q in zip(js, b): turn(j, q)
            js[0].rotation_mode = 'YXZ' if len(b) > 3 else 'XYZ'; js[0].rotation_euler[0] = R(b[3] if len(b) > 3 else -sag * (1 if n[1] == 'L' else .3))
        self.body.rotation_euler = (R(roll), R(pitch), 0); self.body.location = (x, y, self.zc + z); turn(self.neck, neck); turn(self.head, head); self.head.rotation_euler[2] = R(turn_); turn(self.tail, -tail, .6 * swing)
        for j, a in zip(self.nose, nose or REST_NOSE): turn(j, a, swing / 6)
        for j, y_ in self.ears: j.rotation_euler = (0, 0, R(-y_ * (47 + ear)))
        # bend the hide over the joints
        S = self.S; V = np.c_[S['V'], np.ones(len(S['V']))]; out = np.zeros((len(V), 3))
        for j, inv, w in zip(self.chain, self.home, S['W']): k = w > 0; out[k] += w[k, None] * (V[k] @ (np.array(self.local(j)) @ inv)[:3].T)
        self.hide.data.vertices.foreach_set('co', out.astype(np.float32).ravel()); self.hide.data.update(); self.co[self.hide.name] = np.c_[out, np.ones(len(out))]

    def show(self, rot):
        gear = {o.name for o in self.gear}; keep = {o.name for o in self.keep}
        rags = getattr(self, 'rags', {}); self.rot = rot
        for k in rags:
            for o in rags[k]: o.hide_render = True
        for o in rags.get(rot, ()): o.hide_render = False
        for o in self.meshes: o.hide_render = False if o.name in keep else rot >= 3 if o.name in gear else (o.name in self.bones) != (rot >= 3)

    def low(self):
        z = min((self.co[o.name] @ np.array(o.matrix_world)[2]).min() for o in self.meshes if not o.hide_render)
        if hasattr(self, 'floor'): self.floor.location.z = (z - self.root.matrix_world.translation.z) / self.scale       # rags lie on the ground, wherever that is
        return z


# ------------------------------------------------------------------ movement
ANKLE = {'F': .130, 'R': .134}      # height of the last joint above the ground when the sole is flat


def plant(x=0, y=0, roll=0, pitch=0, crouch=.004, feet=None, up=()):
    """Legs that reach their feet however the body leans: {leg: angles} and the height of the body.
    feet: {leg: (ahead, left, lift, toes down)} measured from where it stands at rest; up: legs that carry no weight; crouch: how far the body sinks into bent knees."""
    feet = feet or {}; M = Euler((R(roll), R(pitch), 0)).to_matrix(); zc = 1.22; hip, aim = {}, {}; tall = []
    for n, f, s in LEGS:
        J = Vector(SHOULDER if f else HIP); J.y *= s; k = 'F' if f else 'R'; L = sum(FORE if f else HIND); dx, dy, dz, toe = feet.get(n, (0, 0, 0, 0)); t = R(toe)
        px, pz = (.140, -ANKLE[k]) if toe > 0 else (-.120, -ANKLE[k])      # the foot rolls over its toes, or lands on its heel
        A = Vector((J.x + dx + px - px * math.cos(t) - pz * math.sin(t), J.y + dy, dz + ANKLE[k] + pz + px * math.sin(t) - pz * math.cos(t)))
        h = M @ (J - Vector((0, 0, zc))) + Vector((x, y, zc)); hip[n], aim[n] = h, A
        if n not in up: tall.append(A.z + math.sqrt(max(.01, (.9985 * L) ** 2 - (A - h).xy.length_squared)) - h.z)
    z = min(tall) - crouch; legs = {}
    for n, f, s in LEGS:
        a, b = FORE if f else HIND; rest = REST['F' if f else 'R']; v = M.inverted() @ (aim[n] - hip[n] - Vector((0, 0, z))); d = max(abs(a - b) + .02, min(v.length, (a + b) * .9995))
        A = math.degrees(math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))); B = math.degrees(math.acos(max(-1, min(1, (a * a + b * b - d * d) / (2 * a * b)))))
        h, k = math.degrees(math.atan2(v.x, math.hypot(v.y, v.z))) + A, B - 180; toe = feet.get(n, (0,) * 4)[3]; legs[n] = (h - rest[0], k - rest[1], pitch - h - k - toe, math.degrees(math.atan2(v.y, -v.z)))
    return legs, z


DUTY, CYCLE = .70, 8 / 6.3      # part of a step that a foot is on the ground; ground covered in one round (PACE in js/sprites.js)


def tread(front, t):
    """One foot through a round of the walk, t = 0 as it lands: (ahead, left, lift, toes down). It lands on the heel, stands still on the ground and rolls off over the toes."""
    t %= 1; A, B = DUTY * CYCLE / 2 - .065, -DUTY * CYCLE / 2 - .065
    if t < DUTY: return A + (B - A) * t / DUTY, 0, 0, -12 * max(0, 1 - t / .10) + 30 * max(0, (t - .46) / (DUTY - .46)) ** 1.5
    u = (t - DUTY) / (1 - DUTY); e = u * u * (3 - 2 * u); return B + (A - B) * e, 0, (.150 if front else .085) * math.sin(math.pi * u) ** 1.1, 30 + (30 if front else 14) * math.sin(math.pi * min(1, u * 1.5)) - 42 * e


def walk(t):
    """The four-beat walk that elephants keep at every speed: left hind, left fore, right hind, right fore. Never fewer than two feet on the ground."""
    side = math.sin(2 * math.pi * (t - .12)); nod = math.sin(4 * math.pi * (t - .05)); feet = {n: tread(n[0] == 'F', t - o) for n, o in (('RL', 0), ('FL', .23), ('RR', .5), ('FR', .73))}
    up = [n for n, f in feet.items() if f[2] > 0]; b = dict(y=.040 * side, roll=2.4 * side, pitch=1.0 * nod); legs, z = plant(feet=feet, up=up, **b); lag = math.sin(2 * math.pi * (t - .30))
    return dict(legs=legs, z=z, **b, neck=-3 + 3.0 * nod, head=1 - 1.5 * nod, turn_=-3.5 * side, swing=26 * lag, tail=5 + 6 * nod, ear=9 + 11 * math.sin(4 * math.pi * (t - .20)), nose=tuple(a + 5 * math.sin(4 * math.pi * t - 1.2 - q * .7) for q, a in enumerate(REST_NOSE)))


def collapse(kind, t):
    """Knees give way, then the animal rolls on to its side. t runs 0..1."""
    a, b = min(1, t / .42), max(0, min(1, (t - .30) / .55)); b = b * b * (3 - 2 * b); k = 1 - .62 * b
    legs = {'FL': mixed((0, 0, 0), (62 * k, -104 * k, -20), a), 'FR': mixed((0, 0, 0), (44 * k, -84 * k, -20), a), 'RL': mixed((0, 0, 0), (38 * k, -58 * k, 10), a), 'RR': mixed((0, 0, 0), (20 * k, -40 * k, 10), a)}
    return dict(legs=legs, pitch=9 * a * (1 - b), roll=82 * b, neck=-12 * a, head=8 * a - 8 * b, y=.10 * b, sag=15 * b, nose=mixed(REST_NOSE, (24, 14, 8, 4, 10, 14), a), ear=24 * a)
