"""What the great moments of elephants, horses and machines leave on the ground (js/charge.js): deep prints, grass pressed flat, thrown earth.

    python3 tools/blender/charge_marks.py <outdir> <name>      one of MARKS (all its variants, a few seconds each)
    python3 tools/blender/charge_marks.py <outdir> pack        all of them -> assets/sprites/charge.png and charge.json

A mark is a piece of real ground: a surface that is dented and heaped up, with blades of grass that lie as the blow has laid them. Where the ground is only grey its light and shade are kept,
not its colour, as thin dark and thin bright points: so the same mark fits green, dry and bare land. Where the earth is torn open its own brown is kept.
charge.json: name -> list of [x, y, w, h, ax, ay] in sprite pixels, two to a pixel of the map, as bits.json.
"""
from core import *
from core import OUT, WHAT, SPR, TMP
import core as pa
GREY, EARTH, DARK_E = (.30, .30, .30), lin('#a88a5e')[:3], lin('#6e5538')[:3]
BARE = lin('#b2906a')[:3]      # the reddish earth of bare ground, damp where it is opened
mix3 = lambda a, b, t: np.asarray(a) * (1 - t)[..., None] + np.asarray(b) * t[..., None]
step = lambda x, a, b: (lambda v: v * v * (3 - 2 * v))(np.clip((x - a) / (b - a), 0, 1))


class Ground:
    """A square of land, `half` tiles to each side: Z how high, E how far the earth is torn open (0..1), blades: (x, y, z, way, length, rise)."""
    def __init__(self, half, seed, n=230):
        self.half, self.n, self.g = half, n, np.random.default_rng(seed); q = np.linspace(-half, half, n); self.X, self.Y = np.meshgrid(q, q, indexing='ij'); self.Z = self.g.normal(0, .0012, self.X.shape); self.E = np.zeros_like(self.X); self.D = np.zeros_like(self.X); self.blades = []; self.clods = []
        self.w = sum(self.wave(k) for k in range(5)) / 2.2
    def wave(self, k): f = 5 * 1.7 ** k; a, b, c = self.g.uniform(0, 6.28, 3); return np.sin(self.X * f * math.cos(a) + self.Y * f * math.sin(a) + b) * np.cos(self.Y * f * math.cos(c) - self.X * f * math.sin(c) + a) / 1.35 ** k
    def dent(self, x, y, r, deep=.5, rim=.22, seed=0, long=1., way=0., torn=1.):
        """The hollow of a foot, a hoof or a stone, with an uneven rim pushed up round it."""
        u, v = self.X - x, self.Y - y; c, s = math.cos(way), math.sin(way); u, v = (u * c + v * s) / long, -u * s + v * c; A = np.arctan2(v, u); D = np.hypot(u, v) / r * (1 + .05 * np.sin(3 * A + seed) + .04 * np.sin(5 * A + seed * 2) + .05 * self.w)
        self.Z = np.where(D < 1, np.minimum(self.Z, 0) - deep * r * (1 - np.clip(D, 0, 1) ** 4), self.Z) + rim * r * np.exp(-((D - 1.12) / .16) ** 2) * (.6 + .4 * np.sin(4 * A + seed) * np.sin(7 * A + 1)); self.E = np.maximum(self.E, torn * step(-D + .10 * self.w, -1.30, -1.02)); self.D = np.maximum(self.D, step(-D, -1, -.55))
    def press(self, x, y, r0, r1, count, long=.15, way=None, wide=.5, k=1.):
        """Blades laid flat from the middle outwards, or all one way."""
        for _ in range(count):
            a = self.g.uniform(0, 2 * math.pi); q = r0 + (r1 - r0) * self.g.random() ** .8; px, py = x + q * math.cos(a) * k, y + q * math.sin(a); w = (a if way is None else way) + self.g.normal(0, wide); self.blades.append((px, py, w, long * self.g.uniform(.6, 1.25), self.g.uniform(.10, .42)))
    def throw(self, x, y, r0, r1, count, size=.02, way=None, wide=.6):
        for _ in range(count): a = self.g.uniform(0, 2 * math.pi) if way is None else way + self.g.normal(0, wide); q = r0 + (r1 - r0) * self.g.random() ** 1.3; self.clods.append((x + q * math.cos(a), y + q * math.sin(a), size * self.g.uniform(.5, 1.5)))
    def height(self, x, y): i = lambda v: int(np.clip(round((v + self.half) / (2 * self.half) * (self.n - 1)), 0, self.n - 1)); return self.Z[i(x), i(y)]
    def build(self):
        n = self.n; col = mix3(mix3(np.full((*self.X.shape, 3), GREY[0]), EARTH, self.E), DARK_E, self.D * self.E * .75) * (1 + .10 * self.w * self.E)[..., None]; V = np.stack([self.X, -self.Y, self.Z], -1).reshape(-1, 3); idx = np.arange(n * n).reshape(n, n); f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
        m = mat('#ffffff', 1, vcol=True); mesh([tuple(v) for v in V], [tuple(int(i) for i in q) for q in f], m, None, cols=[tuple(c) for c in col.reshape(-1, 3)], smooth=False)
        V, F, C = [], [], []
        for x, y, w, l, rise in self.blades:      # a leaf in three pieces: it rises a little and falls back to the ground
            z = self.height(x, y) + .002; c, s = math.cos(w), math.sin(w); t = .0085; b = len(V); g = GREY[0] * self.g.uniform(.95, 1.95)
            for u, h, k in ((0, 0, 1.), (.4, rise * .32, 1.1), (.75, rise * .26, .8), (1, .02, .1)): V += [(x + c * l * u - s * t * k, -(y + s * l * u + c * t * k), z + l * h), (x + c * l * u + s * t * k, -(y + s * l * u - c * t * k), z + l * h)]; C += [(g * (.75 + .35 * u),) * 3] * 2
            F += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(3)]
        if V: mesh(V, F, m, None, cols=C, smooth=False)
        for x, y, r in self.clods: q = self.g.uniform(0, 6.28); ball(r, mat('#94754c' if self.g.random() < .6 else '#ab8c60', 1), None, (x, -y, self.height(x, y) + r * .3), (1.2, .9, .7), rot=(0, 0, math.degrees(q)), seg=6)


def picture(make, half, seed, v=0):
    w = 2 * math.ceil(half * 1.4142 * PPU * .98); h = 2 * math.ceil(w / 4); pa.INK = 0; g = scene(w, h, w // 2, h // 2); bpy.data.objects.remove(g); bpy.data.objects['rim'].hide_render = True; s = bpy.context.scene; s.cycles.samples = 14; s.render.threads_mode = 'FIXED'; s.render.threads = 1; s.view_settings.view_transform = 'Raw'
    G = Ground(half * 1.05, seed); G.v, G.bare = v, WHAT.endswith('_d'); make(G); G.build(); s.render.image_settings.color_depth = '16'; from PIL import Image as I; s.render.filepath = TMP; bpy.ops.render.render(write_still=True); px = bpy.data.images.load(TMP); a = np.array(px.pixels[:], np.float32).reshape(px.size[1], px.size[0], 4)[::-1]; bpy.data.images.remove(px)
    a = a.reshape(h, SS, w, SS, 4).mean((1, 3)); on = a[..., 3] > .97; a = a[..., :3]; yy, xx = np.indices((h, w)); far = np.abs(xx - w / 2) / (w / 2) + np.abs(yy - h / 2) / (h / 2); a = a / np.median(a[on & (far > .86)], 0) * .30; L = a.mean(-1); chroma = (a[..., 0] - a[..., 2]) / np.maximum(L, .01); e = step(chroma, .16, .40)      # how brown a point is
    r = L / .30; srgb = lambda x: np.where(x < .0031, x * 12.92, 1.055 * np.clip(x, 0, 4) ** (1 / 2.4) - .055); out = np.zeros((h, w, 4), np.float32); dark = np.clip(1 - srgb(L) / srgb(np.float32(.30)), 0, 1); lite = np.clip((srgb(L) / srgb(np.float32(.30)) - 1) * 1.05, 0, .62)
    dith = (np.array([[0, 2], [3, 1]])[np.indices((h, w))[0] % 2, np.indices((h, w))[1] % 2] / 4 - .375) * .9; q = lambda x, n: np.clip(np.round(x * n + dith), 0, n) / n      # few flat steps, as everything on the map
    rim = step(-far, -.94, -.80) * on; da, la, ea = q(dark * (1.35 if G.bare else .85) * rim, 6), q(lite * rim, 6), q(e * rim * .95, 5); tone = np.array(BARE if G.bare else EARTH); hue = tone / np.mean(tone); col = srgb(L[..., None] * hue * (.74 if G.bare else 1)) * 255; out[..., :3] = np.where((ea > 0)[..., None], col, np.where((la > da)[..., None], (255, 246, 190), (16, 20, 10))); out[..., 3] = np.maximum(ea, np.maximum(da * .95, la)) * 255
    out[..., :3] = np.round(out[..., :3] / 14) * 14; return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), w // 2, h // 2


def pad(grass):
    def f(G):
        k = int(G.g.integers(99)); G.dent(0, 0, .170, .62, .34, k, torn=1. if grass else .85)
        if grass: G.press(0, 0, .19, .30, 130, .10, wide=.35)
        else: G.throw(0, 0, .19, .30, 9, .012)
    return f
def blow(grass):
    """One for each of the four ways an animal can stand (0: along x of the map, then an eighth of a turn each). Where both forefeet come down with the whole weight: two deep hollows, the ground burst round them, grass laid down in a ring."""
    def f(G):
        k = int(G.g.integers(99)); a = G.v * math.pi / 4; x, y = -math.sin(a) * .20, math.cos(a) * .20; G.dent(x, y, .200, .62, .46, k, torn=1. if grass else .85); G.dent(-x * 1.08 + .05 * y, -y * 1.08 - .05 * x, .200, .62, .46, k + 3, torn=1. if grass else .85); G.throw(0, 0, .24, .80, 46, .017)
        if grass: G.press(0, 0, .26, .72, 620, .17, wide=.28); G.press(0, 0, .60, .88, 170, .12, wide=.5)
        else: A = np.arctan2(G.Y, G.X); D = np.hypot(G.X, G.Y); G.Z += .034 * np.exp(-((D - .52 - .07 * np.sin(5 * A + k)) / .10) ** 2) * (.6 + .5 * G.w)
    return f


def hoof(grass):
    """Two prints of a gallop, one for each of the four ways: a half-moon cut deep by the toe, the earth pushed up behind it."""
    def f(G):
        a = G.v * math.pi / 4; c, s = math.cos(a), math.sin(a); k = int(G.g.integers(99))
        for u, v in ((-.10, .075), (.13, -.065)): x, y = u * c - v * s, u * s + v * c; G.dent(x, y, .070, .60, .42, k, long=1.25, way=a, torn=1. if grass else .85); G.throw(x - .10 * c, y - .10 * s, .0, .10, 4, .010, a + math.pi, .5)
        if grass: G.press(0, 0, .08, .20, 26, .07, way=a, wide=.7)
    return f
def tear(grass):
    """The torn track of a charge: four hooves have ripped the ground open one behind the other and flung it back."""
    def f(G):
        a = G.v * math.pi / 4; c, s = math.cos(a), math.sin(a); k = int(G.g.integers(99)); at_ = lambda u, v: (u * c - v * s, u * s + v * c)
        for q, (u, v) in enumerate(((-.36, .10), (-.12, -.09), (.14, .08), (.37, -.07))): x, y = at_(u, v); G.dent(x, y, .085, .66, .50, k + q, long=1.9, way=a, torn=1. if grass else .9); x, y = at_(u - .17, v); G.throw(x, y, 0, .20, 9, .015, a + math.pi, .7)
        if grass: G.press(0, 0, .12, .46, 230, .13, way=a, wide=.45); G.press(0, 0, .10, .40, 60, .10, wide=.5)
        else: u = G.X * c + G.Y * s; v = -G.X * s + G.Y * c; G.Z += .016 * np.exp(-((np.abs(v) - .19) / .05) ** 2) * np.exp(-(u / .38) ** 4) * (.6 + .5 * G.w)
    return f


MARKS = {'hoof_g': (hoof(True), .36, 4), 'hoof_d': (hoof(False), .36, 4), 'tear_g': (tear(True), .76, 4), 'tear_d': (tear(False), .76, 4), 'pad_g': (pad(True), .44, 4), 'pad_d': (pad(False), .40, 4), 'blow_g': (blow(True), .98, 4), 'blow_d': (blow(False), .94, 4)}


def billow():
    """Dust that a great blow drives up: a high cloud with a lit and a shaded side, in eight steps from the first burst to the last haze; three kinds. Drawn by the same volumes as the dust of bits.py, only larger."""
    import bits
    old = pa.scene
    def sc2(*a): g = old(*a); s = bpy.context.scene; s.cycles.volume_bounces = 1; s.cycles.max_bounces = 3; s.cycles.volume_step_rate = 2; [setattr(o.data, 'energy', o.data.energy * k) for o in bpy.data.objects if o.type == 'LIGHT' for k in [1.35 if o.data.energy > 5 else .55]]; return g
    def one(p, v, i):
        t = i / 7; r = .24 + .36 * t ** .5; h = .20 + .30 * t ** .6
        bits.cloud(p, v * 5 + 3, t * .8, (r * 1.5, r * 1.5, h * 1.6), 26 / (r / .24) * (1 - .25 * t), lambda op, x, y, z: op('SQRT', op('ADD', op('ADD', op('MULTIPLY', x, x), op('MULTIPLY', y, y)), op('MULTIPLY', z, z))), .10 + h * .75, 3.0, -.78 - .10 * t, 2.9)
    bits.scene = sc2; bits.batch('billow', [('billow', lambda p, v=v, i=i: one(p, v, i)) for v in range(3) for i in range(8)], 196, 190, 8, shadow=False, ay=128, samples=20, plain='soft'); bits.scene = old


def pack():
    import glob; ims = []
    for n, (_, _, c) in MARKS.items():
        for v in range(c): im = Image.open(os.path.join(OUT, f'{n}_{v}.png')); ax, ay = json.load(open(os.path.join(OUT, f'{n}_{v}.json'))); b = im.getchannel('A').getbbox(); ims.append((n, v, im.crop(b), ax - b[0], ay - b[1]))
    if os.path.exists(b := os.path.join(OUT, 'billow.batch.png')):
        a = np.array(Image.open(b).convert('RGBA')).astype(float); L = a[..., :3].mean(-1) / 255; k = np.clip((L - .45) / .45, 0, 1)[..., None]; a[..., :3] = np.array([150, 118, 78]) * (1 - k) + np.array([240, 220, 178]) * k; im = Image.fromarray(a.round().astype(np.uint8))      # the colour of dry earth: brown in its own shade, pale where the sun meets it
        ims += [('billow', k, im.crop((x, y, x + w, y + h)), ax, ay) for k, (_, x, y, w, h, ax, ay) in enumerate(json.load(open(b[:-3] + 'json')))]
    W = 1024; x = y = row = 0; at = {}
    for i in sorted(range(len(ims)), key=lambda i: -ims[i][2].height):
        w, h = ims[i][2].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        at[i] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (W, y + row)); cells = {}
    for i, (n, v, im, ax, ay) in enumerate(ims): sheet.paste(im, at[i]); cells.setdefault(n, []).append([*at[i], *im.size, ax, ay])
    save_png(sheet, os.path.join(SPR, 'charge.png')); json.dump(cells, open(os.path.join(SPR, 'charge.json'), 'w'), separators=(',', ':')); print('packed', sheet.size, os.path.getsize(os.path.join(SPR, 'charge.png')))


if __name__ == '__main__':
    if WHAT == 'pack': pack()
    elif WHAT == 'billow': billow()
    else:
        f, half, c = MARKS[WHAT]
        for v in range(c): im, ax, ay = picture(f, half, 17 * v + sum(map(ord, WHAT)), v); im.save(os.path.join(OUT, f'{WHAT}_{v}.png')); json.dump([ax, ay], open(os.path.join(OUT, f'{WHAT}_{v}.json'), 'w'))
        os.path.exists(TMP) and os.remove(TMP)
