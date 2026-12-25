"""Puts the finished pictures of the story page into the game.

    python3 tools/pack_story.py <folder with the pictures of storypage.py> [<out: assets/story>]

Needs page@2560x1440_3x2-0..5.png (or page.png), flame-00..35.png, glow.png and page.json. Writes page.webp (2560), page_s.webp (1280), flame.webp (all flames on black, 6 x 6, to be added with "screen"), glow.webp (the lamp's light alone, for its flicker, "screen" too) and page.json with the places.
"""
import sys, os, json, glob
if len(sys.argv) < 2: sys.exit(__doc__)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render'))
from PIL import Image
from stitch import join


def even(page, free, want=(238., 224., 203.), much=.80):
    """The lamp stands on the left, so the right half of the sheet is dimmer. For ink and saffron the paper is brought to nearly one light, warm white; stains, folds and grain stay, the rim stays darker."""
    import numpy as np; from scipy.ndimage import gaussian_filter as blur
    a = np.asarray(page).astype(np.float32); h, w = a.shape[:2]; x0, y0, x1, y1 = free[0] * w, free[1] * h, free[2] * w, free[3] * h; y, x = np.mgrid[0:h, 0:w].astype(np.float32); inn = ((x > x0) & (x < x1) & (y > y0) & (y < y1)).astype(np.float32); r = .045 * w; n = blur(inn, r) + 1e-4
    low = np.stack([blur(a[..., k] * inn, r) / n for k in range(3)], -1); f = .012 * w; m = np.clip(np.minimum(np.minimum(x - x0, x1 - x), np.minimum(y - y0, y1 - y)) / f + 1., 0, 1); m = m * m * (3 - 2 * m); g = (np.array(want) / np.maximum(low, 30)) ** much; g = 1 + (np.clip(g, .9, 1.7) - 1) * m[..., None]; v = a * g; v = np.where(v > 225, 225 + 30 * np.tanh((v - 225) / 30), v); return Image.fromarray(np.clip(v + .5, 0, 255).astype(np.uint8))


d = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'story'); os.makedirs(out, exist_ok=True)
T = {i: os.path.join(d, 'page@2560x1440_3x2-%d.png' % i) for i in range(6)}; gone = [i for i, f in T.items() if not os.path.exists(f)]
if not gone: page = join(T, 2560, 1440, 3, 2)
elif os.path.exists(os.path.join(d, 'page.png')): page = Image.open(os.path.join(d, 'page.png'))
else: sys.exit('page waits for pieces %s' % gone)
page = even(page.convert('RGB'), json.load(open(os.path.join(d, 'page.json')))['free']); page.save(os.path.join(out, 'page.webp'), quality=90, method=6); page.resize((1280, 720), Image.LANCZOS).save(os.path.join(out, 'page_s.webp'), quality=88, method=6)
info = json.load(open(os.path.join(d, 'page.json'))); info['size'] = list(page.size); F = sorted(glob.glob(os.path.join(d, 'flame-*.png'))); small = lambda im: im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
if len(F) == 36:
    I = [Image.open(f).convert('RGB') for f in F]; I = [small(i) if i.width > 400 else i for i in I]; w, h = I[0].size; s = Image.new('RGB', (w * 6, h * 6)); [s.paste(i, (k % 6 * w, k // 6 * h)) for k, i in enumerate(I)]; s.save(os.path.join(out, 'flame.webp'), quality=84, method=6); info['flame'] = dict(box=[.0, .235, .235, .475], columns=6, rows=6, frames=36, fps=12)
else: print('flames: %d of 36' % len(F))
if os.path.exists(os.path.join(d, 'glow.png')): Image.open(os.path.join(d, 'glow.png')).convert('RGB').resize((640, 360), Image.LANCZOS).save(os.path.join(out, 'glow.webp'), quality=80, method=6); info['glow'] = True
json.dump(info, open(os.path.join(out, 'page.json'), 'w'), indent=1); print({f: os.path.getsize(os.path.join(out, f)) // 1024 for f in ('page.webp', 'page_s.webp', 'flame.webp', 'glow.webp', 'page.json') if os.path.exists(os.path.join(out, f))}, 'KB')
