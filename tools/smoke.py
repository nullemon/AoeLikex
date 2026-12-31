"""Powder smoke and dust for the game (assets/moments/smoke.png, js/marks.js): thick billows, lit by the sun from the upper left, that roll out, thin and tear.
    python tools/smoke.py <out folder> [variant]     draws smoke<variant>_<picture>.npy
    python tools/smoke.py <out folder> pack          joins them: smoke.png and the cells in assets/moments/marks.json
    python tools/smoke.py <out folder> billow <variant> [pictures], then  <out folder> packbillow: the same for billow.png, the loose clouds of the great guns: lumps of very unequal size, feathered, warm in the sun and cool in the shade
A cloud is a block of density (balls of smoke, eaten away by moving noise); the light is weighed through it, then it is seen from the side. Needs numpy, scipy, pillow."""
import sys, os, json
import numpy as np
from scipy.ndimage import zoom, gaussian_filter, map_coordinates
OUT = sys.argv[1]; N = 16; W, H, D = 176, 144, 112; PIXEL = 2.7
SEED = [3, 11, 29]; BW, BH, BD = 168, 132, 96

def noise(rng, cells):
    n = zoom(rng.random((cells, cells, cells)).astype(np.float32), 4, order=3, mode='grid-wrap', grid_mode=True); return (n - n.min()) / (n.max() - n.min())  # round, no edges of a grid
def field(n, scale, shift, G):
    z, y, x = G; c = n.shape[0]
    return map_coordinates(n, [((q * scale + s) * 4) % c for q, s in zip((z, y, x), shift)], order=1, mode='grid-wrap')

def draw(v):
    rng = np.random.default_rng(SEED[v]); G = np.meshgrid(np.linspace(-.7, .7, D), np.linspace(-.9, .9, H), np.linspace(-1.1, 1.1, W), indexing='ij'); G = [g.astype(np.float32) for g in G]
    big, mid, fine = noise(rng, 16), noise(rng, 24), noise(rng, 32)
    B = 15; at = rng.normal(0, 1, (B, 3)); at /= np.linalg.norm(at, axis=1)[:, None]; at *= rng.uniform(.1, 1, B)[:, None] ** .6; at[:, 1] *= .72; r0 = rng.uniform(.55, 1, B); drift = rng.normal(0, .1, (B, 3))
    for i in (range(N) if len(sys.argv) < 4 else map(int, sys.argv[3].split(','))):
        u = i / (N - 1); grow = .3 + .7 * (1 - (1 - u) ** 2.2)  # it bursts out, then only drifts
        q = [g + (.10 + .10 * u) * (field(big, 2.6, (5 + u * .8, 3 - u * 1.1, 9 + k * 5), G) - .5) * 2 for k, g in enumerate(G)]
        d = np.full(G[0].shape, 9., np.float32)
        for b in range(B):
            c = (at[b] * .66 + drift[b] * u) * grow; r = r0[b] * .40 * grow ** .85
            e = np.sqrt((q[0] - c[2] * .7) ** 2 + (q[1] - c[1] + .05 * u) ** 2 + (q[2] - c[0]) ** 2) / r - 1; d = -np.log(np.exp(-7 * d) + np.exp(-7 * e)) / 7
        lump = np.abs(field(mid, 5.5 / grow ** .5, (u * 1.6, -u * 2.2, 4), G) - .5) * 2; small = np.abs(field(fine, 13 / grow ** .5, (3, -u * 3.4, u * 1.5), G) - .5) * 2  # billows: round outside, sharp folds between
        d = d + 1.15 * (.30 - lump) + .50 * (.30 - small) + .75 * u ** 1.5 * (field(big, 4.2, (1 + u, 7 - u * 1.4, 2), G) * 1.5 - .3)
        rho = np.clip(-d * 2.4, 0, 1) * (26 * (1 - u) ** 1.35 + 1.3 * (1 - u)) / (1 + 1.2 * u)
        # light from the upper left and a little from the front: down the block, each layer shifted by what the ray wanders
        step = 1.8 / H; T = np.zeros_like(rho); acc = np.zeros((D, W), np.float32); sx, sz = .75, .45
        for y in range(H):
            if y: acc = shift(acc, sz * D / W * 1.0, sx)
            T[:, y] = acc; acc = acc + rho[:, y] * step * 1.35
        sun = .72 * np.exp(-T * 1.7) + .28 * np.exp(-T * .4)
        sky = np.exp(-gaussian_filter(rho, 7) * .055)
        a = 1 - np.exp(-rho * (1.4 / D)); through = np.cumprod(np.concatenate([np.ones((1, H, W), np.float32), 1 - a[:-1]]), 0); w = a * through; A = w.sum(0)
        L = (w * sun).sum(0) / np.maximum(A, 1e-4); K = (w * sky).sum(0) / np.maximum(A, 1e-4)
        col = np.stack([.60 + .42 * L ** .7, .60 + .40 * L ** .7, .615 + .345 * L ** .7], -1) * (.80 + .20 * K[..., None])
        yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; edge = np.clip((1 - np.maximum(np.abs(xx), np.abs(yy))) * 9, 0, 1)  # never cut at the rim
        np.save(f'{OUT}/smoke{v}_{i}.npy', np.dstack([col, A * edge]).astype(np.float32))
def shift(a, dz, dx):
    a = (1 - dx) * a + dx * np.concatenate([np.zeros((a.shape[0], 1), a.dtype), a[:, :-1]], 1)
    return (1 - dz) * a + dz * np.concatenate([np.zeros((1, a.shape[1]), a.dtype), a[:-1]], 0)

def fbm(ns, scale, shift, G):  # broad shapes, and ever finer ones that weigh less
    out = 0
    for k, n in enumerate(ns): out = out + (field(n, scale * 1.93 ** k, [a * (k + 1) + 3.7 * k for a in shift], G) - .5) * .56 ** k
    return out
def billow(v):
    rng = np.random.default_rng([5, 17, 41, 73][v]); w, h, dd = BW, BH, BD; G = [g.astype(np.float32) for g in np.meshgrid(np.linspace(-.75, .75, dd), np.linspace(-.95, .95, h), np.linspace(-1.2, 1.2, w), indexing='ij')]
    ns = [noise(rng, 24) for _ in range(5)]; big = noise(rng, 16); B = 18
    at = rng.normal(0, 1, (B, 3)); at /= np.linalg.norm(at, axis=1)[:, None]; at *= rng.uniform(0, 1, B)[:, None] ** .5 * [.80, .46, .42]; r0 = .13 + .34 * rng.random(B) ** 2.4; at[0] *= .3; r0[0] = .38; r0[1] = .30; go = rng.normal(0, .16, (B, 3))
    for i in (range(N) if len(sys.argv) < 5 else map(int, sys.argv[4].split(','))):
        u = i / (N - 1); grow = .42 + .58 * (1 - (1 - u) ** 2); warp = .16 + .30 * u
        q = [g + warp * (field(big, 1.7, (5 + u * .7, 3 - u * .9, 9 + k * 5), G) - .5) * 2 for k, g in enumerate(G)]; d = np.full(G[0].shape, 9., np.float32)
        for b in range(B):
            c = (at[b] + go[b] * u) * grow; r = r0[b] * grow; e = np.sqrt((q[0] - c[2]) ** 2 + ((q[1] - c[1] + .06 * u) * 1.12) ** 2 + (q[2] - c[0]) ** 2) - r; d = -np.log(np.exp(-9 * d) + np.exp(-9 * e)) / 9
        f = fbm(ns, 2.5, (u * .9, -u * 1.2, 4 + u * .5), G); d = d / grow - f * (.72 + .45 * u) + .02 + .16 * u ** 1.3  # torn deeper and deeper
        soft = .26 + .20 * u; rho = np.clip(-d / soft + .25, 0, 1); rho = rho * rho * (3 - 2 * rho) * (11 * (1 - u) ** 1.2 + 2)
        step = 1.9 / h; T = np.zeros_like(rho); acc = np.zeros((dd, w), np.float32)
        for y in range(h):
            if y: acc = shift(acc, .45, .75)
            T[:, y] = acc; acc = acc + rho[:, y] * step * .9
        sun = .62 * np.exp(-T * 1.3) + .38 * np.exp(-T * .33); a = 1 - np.exp(-rho * (1.5 / dd)); through = np.cumprod(np.concatenate([np.ones((1, h, w), np.float32), 1 - a[:-1]]), 0); W_ = a * through; A = W_.sum(0)
        L = np.clip((W_ * sun).sum(0) / np.maximum(A, 1e-4), 0, 1); L = gaussian_filter(L * A, .6) / np.maximum(gaussian_filter(A, .6), 1e-4); k = np.clip((L - .12) / .74, 0, 1)[..., None]; k = k * k * (3 - 2 * k) * .5 + k * .5
        col = np.array([.62, .645, .685]) * (1 - k) + np.array([1., .982, .945]) * k  # cool in the shade, warm in the sun
        yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; edge = np.clip((1 - np.maximum(np.abs(xx), np.abs(yy))) * 6, 0, 1); np.save(f'{OUT}/billow{v}_{i}.npy', np.dstack([col, A * edge]).astype(np.float32))

def pack(name='smoke', n=3, W=W, H=H, pixel=PIXEL):
    from PIL import Image
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'moments'); J = os.path.join(root, 'marks.json'); cells = json.load(open(J)); cut = []
    for v in range(n):
        for i in range(N):
            p = np.load(f'{OUT}/{name}{v}_{i}.npy'); im = Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); b = Image.fromarray(((p[..., 3] > .012) * 255).astype(np.uint8)).getbbox() or (W // 2, H // 2, W // 2 + 2, H // 2 + 2); cut.append((v, i, im.crop(b), b))
    wide = 1536; x = y = row = 0; put = {}
    for v, i, im, b in sorted(cut, key=lambda c: -c[2].height):
        if x + im.width + 2 > wide: x = 0; y += row + 2; row = 0
        put[v, i] = (x, y, im, b); x += im.width + 2; row = max(row, im.height)
    sheet = Image.new('RGBA', (wide, y + row)); [sheet.paste(im, (x, y)) for x, y, im, b in put.values()]; sheet.save(os.path.join(root, name + '.png'), optimize=True)
    for v in range(n): cells[f'{name}{v}'] = [[put[v, i][0], put[v, i][1], put[v, i][2].width, put[v, i][2].height, W // 2 - put[v, i][3][0], H // 2 - put[v, i][3][1]] for i in range(N)]
    cells[name + 'Pixel'] = pixel; json.dump(cells, open(J, 'w'), separators=(',', ':')); print(sheet.size, os.path.getsize(os.path.join(root, name + '.png')))
if sys.argv[2] == 'pack': pack()
elif sys.argv[2] == 'packbillow': pack('billow', 3, BW, BH, 2.4)
elif sys.argv[2] == 'billow': billow(int(sys.argv[3]))
else: draw(int(sys.argv[2]))
