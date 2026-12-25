"""Small repairs on finished sprites whose models would only give the same fault again. Frames keep their places and sizes, so the manifest stays as it is.

    python3 tools/blender/retouch.py <outdir>      writes the repaired copies; look at them, then copy them into assets/sprites

water   farm*: the ditch reflected the sky so strongly that it looked like snow; its three whites become the light of shallow water
fringe  camp, umbrella, markets, shops: where cloth of the player's colour meets cream the mixed pixels stay pink whatever the colour; each goes over to one side or the other
"""
import sys, os
import numpy as np
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites')


def water(a):
    r, g, b = [a[..., i].astype(int) for i in range(3)]; k = (a[..., 3] > 200) & (b >= r) & (b - r < 24) & (abs(g - r) < 20) & (r > 150)
    L = np.clip((r - 150) / 95, 0, 1)[..., None]; a[k, :3] = ((1 - L) * np.array([74, 130, 140]) + L * np.array([142, 186, 190]))[k]; return int(k.sum())


def fringe(a):
    c = a[..., :3].astype(float); r, g, b = c[..., 0], c[..., 1], c[..., 2]; m = np.maximum(r, b); solid = a[..., 3] > 200
    team = solid & (m >= 24) & (g <= m * .62) & (abs(r - b) <= m * .45); pink = solid & ~team & (np.minimum(r, b) - g > 14); H, W = r.shape; out = c.copy()
    for y, x in zip(*np.where(pink)):
        q = (slice(max(0, y - 2), y + 3), slice(max(0, x - 2), x + 3)); t, n = team[q], solid[q] & ~team[q] & ~pink[q]
        if t.any() and ((min(r[y, x], b[y, x]) - g[y, x]) / m[y, x] > .24 or not n.any()): lv = np.median(m[q][t]); out[y, x] = (lv, 0, lv)
        elif n.any(): p = c[q][n]; out[y, x] = p[abs(p.max(1) - m[y, x]).argmin()]
        else: v = g[y, x]; out[y, x] = (m[y, x] * .95, (v + m[y, x]) / 2, v)
    a[..., :3] = out.clip(0, 255); return int(pink.sum())


JOBS = {'farm': water, 'farm_s': water, 'farm_hurt': water, 'farm_fall': water, 'camp': fringe, 'umbrella': fringe, 'market': fringe, 'market_a2': fringe, 'market_a3': fringe, 'market_a4': fringe, 'house3_a2': fringe, 'house3_a4': fringe}
if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
    for n, fn in JOBS.items():
        if sys.argv[2:] and n not in sys.argv[2:]: continue
        a = np.array(Image.open(os.path.join(A, n + '.png')).convert('RGBA')); k = fn(a); a[a[..., 3] == 0] = 0
        c, i = np.unique(a.reshape(-1, 4), axis=0, return_inverse=True)      # an indexed file, as core.save_png makes them
        if len(c) > 256: im = Image.fromarray(a); im.save(os.path.join(out, n + '.png'), optimize=True)
        else: p = Image.fromarray(i.reshape(a.shape[:2]).astype(np.uint8), 'P'); p.putpalette(c[:, :3].tobytes()); p.save(os.path.join(out, n + '.png'), optimize=True, transparency=c[:, 3].tobytes())
        print(n, k, 'pixels,', len(c), 'colours')
