"""Things that move or lie on the ground, each as one sheet of equal cells: the living water, stones in the fords with the
current breaking on them, and loose bits (grass, leaves, pebbles) that ragged the edges between two kinds of ground.

    DENS=1.5 python3 tools/blender/river.py <workdir> <what> [first] [last]      water | rapids | bits, a range of cells at a time
    DENS=1.5 python3 tools/blender/river.py <workdir> pack                       joins the finished cells into assets/ground/*.png
The number and size of the cells are also written in js/water.js and js/ground.js. The current runs to the right on the screen.
"""
from ground_tex import *
from ground_tex import OUT, WHAT, SS
import ground_tex as gt
from scenery import rock, paint_stone

FRAMES = 16                      # the water repeats after this many pictures
WW, WH = fit(512, 128)           # one picture of water
RW, RH, RN, RF = *fit(108, 64), 4, 8        # stones: cell size, kinds, pictures of each
BW, BH, BN = *fit(64, 36), 8                # bits: cell size, how many of each kind
BITS = 'grass dry leaf pebble'.split()


def begin(w, h, samples):
    g = scene(w, h, 0, h); g.hide_render = True; s = bpy.context.scene; s.cycles.samples = samples; s.render.threads_mode = 'FIXED'; s.render.threads = 2
    gt.W, gt.H, gt.LU, gt.LV = w, h, w / PPU, h / (PPU * .5)


def reduced(w, h):
    a = shot(w, h); k = a[..., 3:] / 255; red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3)); cov = red(k)
    rgb = red(a[..., :3] * k) / np.maximum(cov, 1e-4)
    if os.path.exists(TMP): os.remove(TMP)
    return rgb, cov


def sharpen(rgb, m):
    blur = sum(np.roll(rgb, (y, x), (0, 1)) for y in (-1, 0, 1) for x in (-1, 0, 1)) / 9; return np.clip(rgb + m * (rgb - blur), 0, 255)


# ------------------------------------------------------------------ water
def water_frame(f):
    """Many small waves of all directions, most of them running with the current. Each makes whole turns in the loop, so it closes."""
    begin(WW, WH, 6); r = np.random.default_rng(5); g = np.arange(N) / N; U, V = np.meshgrid(g, g); h = np.zeros((N, N)); su, sv = np.zeros((N, N)), np.zeros((N, N)); LU, LV = gt.LU, gt.LV
    calm = .35 + 1.0 * smooth(N, 60, 90); warp = smooth(N, 70, 91) * 3
    for i in range(64):
        k = .8 * (6.0 / .8) ** r.random(); a = r.normal(0, .95) + (math.pi if r.random() < .2 else 0); fu, fv = round(k * math.cos(a) * LU), round(k * math.sin(a) * LV); q = math.hypot(fu / LU, fv / LV)
        if q < .5: continue
        amp = .0125 * q ** -1.15; turns = max(1, round(1.35 * math.sqrt(q))); ph = 2 * math.pi * (U * fu + V * fv - turns * f / FRAMES + r.random()) + warp * (1 if i % 2 else -1)
        h += amp * np.sin(ph); su += amp * fu / LU * 6.28 * np.cos(ph); sv += amp * fv / LV * 6.28 * np.cos(ph)
    su *= calm; sv *= calm; h *= calm
    # what a slope mirrors: the far side of a wave shows the deep, the near side the sky, and a few facets the sun
    sky = .5 + .5 * np.tanh((sv * 1.0 + su * .4) * 1.7 - .25); col = mix(['#0c2c30', '#113a40', '#184b52', '#22606c', '#3f7f8a'], sky)
    d = (su - .34) ** 2 / .006 + (sv - .42) ** 2 / .009; glint = np.exp(-d)
    col = col * (1 - glint[..., None]) + np.array(lin('#f4fbf2')) * .75 * glint[..., None]
    soil(h * .4, col, .9); rgb, _ = reduced(WW, WH); hot = np.clip((rgb[..., :1] - 120) / 90, 0, 1); return sharpen(rgb * (np.array([.56, .86, .90]) * (1 - hot) + hot), .6)


# ------------------------------------------------------------------ stones in the fords
def wet(p, n):
    c = paint_stone(p, n); k = .20 if p[2] < .05 else .44; return (c[0] * k * 1.02, c[1] * k * .98, c[2] * k * .90)


# per kind: stones as (across, away, size)
KINDS = [[(.62, .72, .21), (.95, 1.02, .11), (.80, .34, .09)], [(.55, 1.0, .13), (.86, .56, .17), (1.12, .95, .07)], [(.50, .42, .10), (.62, .78, .12), (.74, 1.14, .09), (1.0, .60, .06)], [(.45, .80, .24), (.74, 1.08, .08)]]


def rapid(kind, f):
    begin(RW, RH, 12); pa_rnd = np.random.default_rng(30 + kind); t = f / RF; P = []
    import core; core.rnd.seed(8 + kind)
    for i, (u, v, s) in enumerate(KINDS[kind]):
        x, y, _ = world(u, v); rock((s, s * .8, s * .95), (x, y), wet, 9, i * 1.3 + kind)
        n = int(1150 * s ** .75)
        for turn in (0, 1):                          # each fleck of foam lives for two rounds of the loop
            q = pa_rnd if turn == 0 else np.random.default_rng(int(1e4 * (u + v)) + kind)
            q = np.random.default_rng(int(1e4 * (u + v)) + kind)
            side = np.sign(q.random(n) - .5); age = (q.random(n) + t + turn) % 2 / 2; off = q.beta(2.2, 1.6, n)
            turn_in = np.clip(age * 5, 0, 1)         # round the shoulder of the stone first, then away down the stream
            uu = u - s * 1.10 * np.cos(turn_in * 1.7) + np.clip(age - .12, 0, 1) * (2.6 * s + .55) * q.uniform(.6, 1.1, n)
            vv = v + side * (s * 1.02 * np.sin(np.clip(turn_in * 1.7, .12, 1.57)) * (.80 + .3 * off) + np.clip(age - .15, 0, 1) * .42 * (off - .35) * (s * 3 + .5)) + .02 * np.sin(uu * 17 + i)
            r = (.023 * (1 - age) ** 1.1 + .006) * q.uniform(.5, 1.25, n) * (.7 + 1.6 * s); P.append(np.c_[uu, vv, r, .02 + .035 * (1 - age) * q.random(n)][q.random(n) < 1.05 - age])
    P = np.concatenate(P); a = np.linspace(0, 2 * math.pi, 7)[:-1]; n = len(P); q = np.random.default_rng(3)
    ring = np.stack([np.cos(a), np.sin(a)], -1); w = q.uniform(.7, 1.3, (n, 6)); uv = P[:, None, :2] + ring[None] * P[:, None, 2:3] * w[..., None] * (1.5, .9)
    rim = world(uv[..., 0], uv[..., 1], .006 + P[:, None, 3] * .3); top = world(P[:, 0], P[:, 1], .006 + P[:, 3] + P[:, 2] * .5)
    Vv = np.concatenate([rim, top[:, None]], 1).reshape(-1, 3); o = np.arange(n)[:, None] * 7; F = np.concatenate([np.concatenate([o + k, o + (k + 1) % 6, o + 6], 1) for k in range(6)])
    c = mix(['#5f7f7c', '#8fa8a2', '#c3cfc6'], q.random(n)); big_mesh(Vv, F, np.repeat(c, 7, 0), mat('#ffffff', .8, vcol=True), flat=False)
    rgb, cov = reduced(RW, RH); return np.concatenate([sharpen(rgb, .5) * 1.04, np.round(cov * 5) / 5 * 255], -1).clip(0, 255)


# ------------------------------------------------------------------ loose bits along the edges
def bits(kind):
    w = BW * BN; begin(w, BH, 24); n = np.random.default_rng(40 + kind); g = (np.arange(N) + .5) / N; U, V = np.meshgrid(g * BN, g); x = (U % 1 - .5) * 2; y = (V - .5) * 2
    cell = np.floor(U).astype(int); sq = np.array([.62, .5, .7, .42, .55, .72, .46, .6])[cell]; tall = np.array([.5, .42, .5, .4, .56, .44, .5, .36])[cell]
    blob = 1 - np.hypot((x + .1 * np.sin(y * 4 + cell)) / sq, (y + .12) / tall); m = np.clip(blob * 1.9 + (smooth(N, 7, 44 + kind) - .5) * 2.2, 0, 1)
    c = smooth(N, 30, 1)
    if BITS[kind] == 'grass': blades(26000, .125, .017, ['#4c7a26', '#5c8f2c', '#6fa135', '#86b342', '#a3c258'], c, .6, m, 7)
    elif BITS[kind] == 'dry': blades(20000, .125, .016, ['#6d7a36', '#828a42', '#978f4c', '#a89c5c', '#b5a872'], c, .7, m, 8)
    elif BITS[kind] == 'leaf': leaves(2600, .030, .058, ['#7a5426', '#94682e', '#6a4a22', '#a97c3a', '#b5762f', '#86602c', '#6d7a34'], 9, .05, m * .8)
    else: stones(1100, .014, .060, ['#968970', '#6f6858', '#80604a', '#a3967c', '#565249'], 10, .4, .62, m * .8, apart=.7)
    rgb, cov = reduced(w, BH); return np.concatenate([sharpen(rgb, .55), np.where(cov > .42, 255, 0)], -1)


def flat(im, n):
    """n colours for the whole sheet, so nothing flickers between two pictures."""
    a = np.array(im); vis = a[a[..., 3] > 0] if a.shape[-1] == 4 else a.reshape(-1, 3); step = max(1, len(vis) // 400000)
    pal = Image.fromarray(vis[::step, :3][None].copy()).quantize(n, method=Image.MEDIANCUT, kmeans=2); q = Image.fromarray(a[..., :3].copy()).quantize(palette=pal, dither=0)
    if a.shape[-1] == 3: return q
    return Image.fromarray(np.dstack([np.array(q.convert('RGB')), a[..., 3]]))


def pack():
    def seam(a):         # the very edge of the patch catches a stray light: blend it away where the water repeats
        if a.shape[-1] == 3: a[0] = (a[1] + a[-2]) / 2; a[-1] = (a[0] + a[-2]) / 2
        return a
    cell = lambda n: seam(np.load(os.path.join(OUT, n + '.npy'))).astype(np.uint8); to = os.path.join(ROOT, 'assets', 'ground')
    have = lambda n: os.path.exists(os.path.join(OUT, n + '.npy'))
    if have('water_%d' % (FRAMES - 1)): flat(Image.fromarray(np.concatenate([cell('water_%d' % f) for f in range(FRAMES)])), 40).save(os.path.join(to, 'water.png'), optimize=True)
    if have('rapids_%d' % (RN * RF - 1)): save_png(flat(Image.fromarray(np.concatenate([np.concatenate([cell('rapids_%d' % (k * RF + f)) for f in range(RF)], 1) for k in range(RN)])), 48), os.path.join(to, 'rapids.png'))
    if have('bits_%d' % (len(BITS) - 1)): save_png(flat(Image.fromarray(np.concatenate([cell('bits_%d' % k) for k in range(len(BITS))])), 90), os.path.join(to, 'bits.png'))


if __name__ == '__main__':
    if WHAT == 'pack': pack()
    else:
        make = dict(water=(water_frame, FRAMES), rapids=(lambda k: rapid(k // RF, k % RF), RN * RF), bits=(bits, len(BITS)))[WHAT]; a, b = (int(x) for x in (sys.argv[3:] + ['0', str(make[1] - 1)][len(sys.argv) - 3:])[:2])
        for k in range(a, b + 1): im = make[0](k); np.save(os.path.join(OUT, '%s_%d.npy' % (WHAT, k)), im.astype(np.float32)); print('done', WHAT, k, im.shape)
