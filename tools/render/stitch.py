"""Joins the tiles of large pictures (name@WxH_CxR-i.png, see snap() in tools/blender/scenery.py) into name.png; neighbours melt into each other where they overlap.

    python3 tools/render/stitch.py <folder> [<outfolder>]      every picture whose tiles are all there; says which tiles are still missing
"""
import sys, os, re, collections
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
import numpy as np
from PIL import Image


def box(w, h, c, r, i, lap=24):      # the same as tile_box() in scenery.py
    x, y = i % c, i // c; return max(0, w * x // c - lap), max(0, h * y // r - lap), min(w, w * (x + 1) // c + lap), min(h, h * (y + 1) // r + lap)


def join(files, w, h, c, r):
    out = wt = None
    for i, f in files.items():
        a = np.asarray(Image.open(f)).astype(np.float32); x0, y0, x1, y1 = box(w, h, c, r, i)
        if a.shape[:2] != (y1 - y0, x1 - x0): sys.exit('%s is %s, expected %s' % (f, a.shape[:2], (y1 - y0, x1 - x0)))
        if out is None: out = np.zeros((h, w, a.shape[2]), np.float32); wt = np.zeros((h, w, 1), np.float32)
        ramp = lambda n, lo, hi: np.minimum(np.minimum((np.arange(n) + .5) / 48 if lo else 1, (n - np.arange(n) - .5) / 48 if hi else 1), 1) * np.ones(n)
        k = (ramp(y1 - y0, y0 > 0, y1 < h)[:, None] * ramp(x1 - x0, x0 > 0, x1 < w))[..., None].astype(np.float32)
        if a.shape[2] == 4: a[..., :3] *= a[..., 3:] / 255
        out[y0:y1, x0:x1] += a * k; wt[y0:y1, x0:x1] += k
    out /= wt
    if out.shape[2] == 4: out[..., :3] *= 255 / np.maximum(out[..., 3:], 1e-3)
    return Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    d = sys.argv[1]; to = sys.argv[2] if len(sys.argv) > 2 else d; G = collections.defaultdict(dict)
    for f in sorted(os.listdir(d)):
        m = re.fullmatch(r'(.+)@(\d+)x(\d+)_(\d+)x(\d+)-(\d+)\.png', f)
        if m: G[m[1], *(int(v) for v in m.groups()[1:5])][int(m[6])] = os.path.join(d, f)
    for (n, w, h, c, r), F in G.items():
        gone = [i for i in range(c * r) if i not in F]
        if gone: print(n, 'waits for tiles', gone); continue
        join(F, w, h, c, r).save(os.path.join(to, n + '.png')); print(n, w, h, 'joined')
