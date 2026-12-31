"""Powder smoke and dust for the game (assets/moments/smoke.png, js/marks.js): thick billows, lit by the sun from the upper left, that roll out, thin and tear.
    python tools/smoke.py <out folder> [variant]     draws smoke<variant>_<picture>.npy
    python tools/smoke.py <out folder> pack          joins them: smoke.png and the cells in assets/moments/marks.json
A cloud is a block of density (balls of smoke, eaten away by moving noise); the light is weighed through it, then it is seen from the side. Needs numpy, scipy, pillow."""
import sys, os, json
import numpy as np
from scipy.ndimage import zoom, gaussian_filter, map_coordinates
OUT = sys.argv[1]; N = 16; W, H, D = 176, 144, 112; PIXEL = 2.7
SEED = [3, 11, 29]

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

def pack():
    from PIL import Image
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'moments'); J = os.path.join(root, 'marks.json'); cells = json.load(open(J)); cut = []
    for v in range(3):
        for i in range(N):
            p = np.load(f'{OUT}/smoke{v}_{i}.npy'); im = Image.fromarray((np.clip(p, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'); b = Image.fromarray(((p[..., 3] > .012) * 255).astype(np.uint8)).getbbox() or (W // 2, H // 2, W // 2 + 2, H // 2 + 2); cut.append((v, i, im.crop(b), b))
    wide = 1536; x = y = row = 0; put = {}
    for v, i, im, b in sorted(cut, key=lambda c: -c[2].height):
        if x + im.width + 2 > wide: x = 0; y += row + 2; row = 0
        put[v, i] = (x, y, im, b); x += im.width + 2; row = max(row, im.height)
    sheet = Image.new('RGBA', (wide, y + row)); [sheet.paste(im, (x, y)) for x, y, im, b in put.values()]; sheet.save(os.path.join(root, 'smoke.png'), optimize=True)
    for v in range(3): cells[f'smoke{v}'] = [[put[v, i][0], put[v, i][1], put[v, i][2].width, put[v, i][2].height, W // 2 - put[v, i][3][0], H // 2 - put[v, i][3][1]] for i in range(N)]
    cells['smokePixel'] = PIXEL; json.dump(cells, open(J, 'w'), separators=(',', ':')); print(sheet.size, os.path.getsize(os.path.join(root, 'smoke.png')))
if sys.argv[2] == 'pack': pack()
else: draw(int(sys.argv[2]))
