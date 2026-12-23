"""Contact sheet of test frames made by pixel_art.py, in the player's red, with the current game sprite for comparison.

    FR=0,3,12 python3 tools/blender/pixel_art.py <outdir> horseman:1        renders frames 0, 3 and 12 facing direction 1
    python3 tools/blender/look.py <outdir> horseman:1 horseman:7            writes <outdir>/look.png, one row per direction
"""
import sys, os
import numpy as np
from PIL import Image
D = sys.argv[1]; Z = int(os.environ.get('ZOOM', 3)); rows = []
for n in sys.argv[2:]:
    z = np.load(os.path.join(D, n.replace(':', '_') + '.npz')); row = []
    for k in sorted(z.files, key=int):
        v = z[k]; r = v[..., :3].copy(); s = v[..., 3] > .5; sh = (v[..., 4] > .25) & ~s; m = np.maximum(r[..., 0], r[..., 2])
        t = (m > 20) & (r[..., 1] < m * .62) & (abs(r[..., 0] - r[..., 2]) < m * .45); q = np.where(r[..., 1] > m * .3, .28, 0)[..., None]; L = np.minimum(1, m / 255 * 1.12)[..., None]
        r = np.where(t[..., None], (np.array((200, 55, 45)) * (1 - q) + 255 * q) * L, r); o = np.full(r.shape, (98, 128, 58), float); o[sh] *= .62; o[s] = r[s]; row.append((o, s))
    rows.append(row)
ys, xs = np.where(np.any([s for w in rows for _, s in w if s.shape == rows[0][0][1].shape], 0)); a, b, c, d = max(0, ys.min() - 4), ys.max() + 14, max(0, xs.min() - 4), xs.max() + 24
im = np.vstack([np.hstack([o[a:b, c:d] for o, _ in w] + [np.zeros((b - a, d - c, 3))] * (max(map(len, rows)) - len(w))) for w in rows])
i = Image.fromarray(im.clip(0, 255).astype(np.uint8)); i.resize((i.width * Z, i.height * Z), 0).save(os.path.join(D, 'look.png')); print(i.size, 'x', Z)
