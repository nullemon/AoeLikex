"""Sets the trees on the ground: a dark touch under every root and the shadow of the trunk itself, which the small rendered shadow loses.
Works on finished sprites (whole trees and the sheets of tree felling), in the three shades that core.sprite() uses; running it twice changes nothing more.

    python3 tools/blender/rooted.py <outdir> [tree0 tree1 ...]      writes <name>.png, <name>_s.png and their .json; then kit.py <outdir> install
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites')
SOFT, SHADE, TOUCH = (12, 16, 10, 60), (12, 16, 10, 112), (10, 12, 8, 165)
PAD = 6
RUN, RISE = .72, .18      # shadow of an upright pole: its length for each pixel of height, and how much it climbs on the way


def big(on, least):
    """Only what hangs together in pieces of at least so many pixels: no fallen petals."""
    from scipy.ndimage import label
    q, n = label(on, np.ones((3, 3))); k = np.bincount(q.ravel()) >= least; k[0] = False; return k[q]


def root(a, ax, ay, far=None):
    """a: one picture (h, w, 4) with its foot at ax, ay. Returns it with room round it, the new foot and how far the trunk's shadow reaches (far: as reckoned from the whole tree)."""
    a = np.pad(a, ((PAD, PAD), (PAD, PAD), (0, 0))); ax += PAD; ay += PAD; H, W = a.shape[:2]; s = a[..., 3] > 200; body = big(s, 60); yy, xx = np.indices(s.shape)
    low = body & ~np.roll(body, -1, 0) & (yy > ay - 16) & (yy < ay + 40)      # the under edge of roots, stump or fallen trunk
    f = Image.fromarray((low * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur((2.0, .9))); near = np.array(f, np.float32) / 255; near = np.maximum(near, np.roll(near, 2, 1)) * 1.5
    # the trunk: how wide it is a little above the roots, and how high before the crown
    line = lambda y: body[y] if 0 <= y < H else np.zeros(W, bool)
    def span(y):      # the run of wood at this height that stands over the foot
        r = line(y); x = ax if r[ax] else next((ax + d for q in range(1, 9) for d in (-q, q) if 0 <= ax + d < W and r[ax + d]), None)
        if x is None: return None
        l = r_ = x
        while l > 0 and r[l - 1]: l -= 1
        while r_ < W - 1 and r[r_ + 1]: r_ += 1
        return l, r_
    band = np.zeros(s.shape, bool); at = [span(ay - k) for k in range(14, 200)]
    if at[0]:
        w = at[0][1] - at[0][0] + 1; n = 0
        while n < len(at) and at[n] and at[n][1] - at[n][0] + 1 < w * 1.5 + 2: n += 1
        if w < 60 and n > 4:
            mid = (at[0][0] + at[0][1]) / 2; far = far or (n + 14) * RUN; t = xx - mid; c = ay - 5 - t * RISE; half = np.maximum(1.5, w * .27)
            band = (t > 0) & (t < far) & (abs(yy - c) < half)
    out = a.copy(); free = ~s; al = a[..., 3]
    out[free & (al < 60) & (near > .16)] = SOFT; out[free & (al < 112) & (near > .42)] = SHADE; out[free & (al < 112) & band] = SHADE; out[free & (al < 165) & (near > .85)] = TOUCH
    return out, ax, ay, far


def crop(a, ax, ay, far=None):
    ys, xs = np.where(a[..., 3] > 0); y, x = ys.min(), xs.min(); return a[y:ys.max() + 1, x:xs.max() + 1], ax - int(x), ay - int(y), far


def main(out, names):
    os.makedirs(out, exist_ok=True); man = json.load(open(os.path.join(A, 'manifest.json'))); sys.argv = ['x', out, 'x']
    from core import save_png
    load = lambda f: np.array(Image.open(os.path.join(A, f)).convert('RGBA'))
    for n in names or sorted(k for k in man['nodes'] if k.startswith('tree')):
        m = man['nodes'][n]; p, ax, ay, far = crop(*root(load(m['file']), m['ax'], m['ay'])); save_png(Image.fromarray(p), os.path.join(out, n + '.png'))
        json.dump({'group': 'nodes', 'entry': {**m, 'w': p.shape[1], 'h': p.shape[0], 'ax': ax, 'ay': ay}}, open(os.path.join(out, n + '.json'), 'w'))
        m = man['stages'].get(n + '_s')
        if m:
            sheet = load(m['file']); fr = [crop(*root(sheet[y:y + h, x:x + w], ax_, ay_, far if i < 2 else None)) for i, (x, y, w, h, ax_, ay_) in enumerate(m['frames'])]; W = max(sheet.shape[1], max(f[0].shape[1] for f in fr)); pos = [0] * len(fr); x = y = row = 0
            for i in sorted(range(len(fr)), key=lambda i: -fr[i][0].shape[0]):
                h, w = fr[i][0].shape[:2]
                if x + w > W: x, y, row = 0, y + row + 1, 0
                pos[i] = [x, y, w, h, fr[i][1], fr[i][2]]; x += w + 1; row = max(row, h)
            t = np.zeros((y + row, W, 4), np.uint8)
            for q, f in zip(pos, fr): t[q[1]:q[1] + q[3], q[0]:q[0] + q[2]] = f[0]
            save_png(Image.fromarray(t), os.path.join(out, n + '_s.png')); json.dump({'group': 'stages', 'entry': {**m, 'frames': pos}}, open(os.path.join(out, n + '_s.json'), 'w'))
        print('rooted', n, flush=True)


if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
