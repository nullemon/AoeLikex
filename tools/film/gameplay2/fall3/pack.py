"""From the drawn pictures to what the shot lays on the land: pics/000.webp (colour and outline, shadow in it), pics/n000.webp (how near each point lies) and fall.json.   FALL3=folder python pack.py"""
import numpy as np, os, glob, json, sys
from PIL import Image
D, H = os.environ['FALL3'], os.path.dirname(os.path.abspath(__file__)); O = os.path.join(os.environ.get('TO', H), 'pics'); os.makedirs(O, exist_ok=True); AX, AY = 600, 464
F = sorted(glob.glob(D + '/f*.npz')); G = np.array(Image.open(os.path.join(H, '../../../../assets/sprites/gate_x_a5.png')).convert('RGBA')); own = np.unique(G[G[..., 3] == 255][:, :3], axis=0).astype(np.float32)
Z = [np.load(f) for f in F]; px = np.concatenate([z['rgb'][z['s']][::29] for z in Z]); q = Image.fromarray(px.reshape(1, -1, 3)).quantize(150, method=Image.MEDIANCUT, kmeans=2); pal = np.concatenate([own, np.array(q.getpalette()[:450]).reshape(-1, 3).astype(np.float32)])
key = {}; out = {}; W = np.array([.9, 1.3, .8])
g = np.arange(0, 256, 4) + 2; cube = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3); near = np.concatenate([((c[:, None] - pal[None]) ** 2 * W).sum(-1).argmin(1) for c in np.array_split(cube, 64)])      # which of our colours is nearest to each colour
for f, z in zip(F, Z):
    n = int(f[-7:-4]); s, sh = z['s'], z['sh'] > 0; any_ = np.argwhere(s | sh); y0, x0 = any_.min(0); y1, x1 = any_.max(0) + 1; im = np.zeros((*s.shape, 4), np.uint8); im[sh] = (12, 16, 10, 112); c = z['rgb'][s].astype(int) // 4; im[s, :3] = pal[near[c[:, 0] * 4096 + c[:, 1] * 64 + c[:, 2]]]; im[s, 3] = 255
    Image.fromarray(im[y0:y1, x0:x1]).save(f'{O}/{n:03d}.webp', lossless=True, quality=70, method=4, exact=True); d = np.where(s, z['near'], 0)[y0:y1, x0:x1]; Image.fromarray(np.repeat(d[..., None], 3, 2)).save(f'{O}/n{n:03d}.webp', lossless=True, quality=70, method=4); out[n] = [int(AX - x0), int(AY - y0)]
S = np.load(D + '/sim.npz'); c, pos, Q = S['c'], S['pos'], S['q']; flat = lambda p: np.stack([(p[..., 0] + p[..., 1]) * 32, -((p[..., 1] - p[..., 0]) * 16 + p[..., 2] * 39.19)], -1)
def follow(at, x, front=True, above=None):
    """The way of the stone at this place of the picture: cloth and staff go with it."""
    d = c[:, 0] - c[:, 1]; ok = (np.abs(c[:, 0] - x) < .62) & (S['T'] < 1e6) & ((d > x + .36) if front else (c[:, 2] > above)); e = np.where(ok, np.hypot(*(flat(c) - at).T), 1e9); k = int(e.argmin()); p = flat(pos[:, k]) - flat(c[k]); w, i, j, l = Q[:, k].T; up = np.stack([2 * (i * l + w * j), 2 * (j * l - w * i), 1 - 2 * (i * i + j * j)], -1); v = flat(up); a = np.unwrap(np.arctan2(v[:, 0], -v[:, 1])); a = np.clip(a, -1.5, 1.5); a = np.convolve(np.pad(a, 4, 'edge'), np.ones(9) / 9, 'valid')
    print('follows', k, c[k].round(2), 'goes at', S['T'][k].round(2)); return [[round(float(q), 2) for q in (*p[n], a[n], pos[n, k, 0] - pos[n, k, 1], pos[n, k, 2])] for n in range(len(p))]
tr = dict(near=follow((37.5, -60), 1.46), far=follow((-50, -107), -1.46), flag=follow((-45, -122), -1.46, False, 2.3))
last = pos[-1]; hg = np.zeros((60, 60))      # how high the heap lies, for the feet of those who run over it
big = S['size'] if 'size' in S else np.full(len(c), .08)
for p, r in zip(last, big):
    if p[2] > 1.1: continue
    for i in range(60):
        x = -3 + i * .1
        if abs(x - p[0]) > .25: continue
        for j in range(60):
            y = -3 + j * .1; e = np.hypot(x - p[0], y - p[1])
            if e < .2: hg[i, j] = max(hg[i, j], p[2] + .05)
from scipy.ndimage import gaussian_filter
hg = gaussian_filter(hg, 1.6); json.dump(dict(off=out, tracks=tr, high=[[round(float(v), 2) for v in r] for r in hg]), open(O + '/fall.json', 'w'), separators=(',', ':')); print(len(F), 'pictures', sum(os.path.getsize(f) for f in glob.glob(O + '/*')) // 1000, 'kB', 'way over', hg[24:37:3, 20:42:3].round(2))
