"""Before packing: joins the parts of a siege weapon, and cuts the shadow of a raised arm or beam where it runs far out over the ground, along the shadow which the machine throws at rest.

    python3 tools/blender/siege_cut.py <folder> <unit> [the pictures to take, in order: 0-18,19,21,...]
"""
import sys, os, glob, numpy as np
from PIL import Image, ImageFilter
O, U = sys.argv[1:3]; take = [k for s in sys.argv[3].split(',') for k in range(int(s.split('-')[0]), int(s.split('-')[-1]) + 1)] if len(sys.argv) > 3 else None
def grow(m, r): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(5))) / 255.
for d in range(8):
    a = {}
    for p in sorted(glob.glob('%s/part_%s/*/%s_%d.npz' % (O, U, U, d))): z = np.load(p); a.update({int(k): z[k] for k in z.files})
    ks = take or sorted(a); assert ks[0] == 0 and all(k in a for k in ks) and (take or ks == list(range(len(ks)))), 'pictures missing'
    rest = (a[0][..., 3] > .5) | (a[0][..., 4] > .09); out, w0, w1 = {}, 0, 0; wide = lambda m: int(np.ptp(np.where(m.any(0))[0])) + 1
    for n, k in enumerate(ks):
        v = a[k].copy(); s = v[..., 3] > .5; w0 = max(w0, wide(s | (v[..., 4] > .09))); near = np.maximum(grow(rest, 8), grow(s, 10)); v[..., 4] *= np.clip(near * 1.4 - .2, 0, 1); w1 = max(w1, wide(s | (v[..., 4] > .09))); out[str(n)] = v
    np.savez_compressed('%s/%s_%d.npz' % (O, U, d), **out); print('direction', d, len(out), 'pictures, widest', w0, '->', w1, 'at rest', wide(rest), flush=True)
