"""The first picture of a new thing for the first account: beside three old ones, large and at the size of the game.
    python3 tools/blender/newlook.py <outdir> <unit> <SIZE> <out.jpg> old:dir:frame,old:dir:frame,...      takes every rendered <unit>_<dir>.npz in <outdir>; SHOW=dir:frame,... picks and orders them
"""
import sys, os, json; import numpy as np
from PIL import Image
D, WHO, SIZE_, OUT_, OLD = os.path.abspath(sys.argv[1]), sys.argv[2], float(sys.argv[3]), os.path.abspath(sys.argv[4]), sys.argv[5]; sys.argv = ['x', D, 'swordsman:0']
import pixel_art as X; from core import palette_of, sprite, unpink, SPR; from kit import colours
X.SIZE = SIZE_; M = json.load(open(os.path.join(SPR, 'manifest.json')))['units']; raw = {}
for d in range(8):
    p = os.path.join(D, '%s_%d.npz' % (WHO, d))
    if os.path.exists(p):
        z = np.load(p)
        for k in z.files: raw[d, int(k)] = X.settle(unpink(z[k][..., :3]), z[k][..., 3] > .5, z[k][..., 4], False)
if os.environ.get('SHOW'): raw = {q: raw[q] for q in (tuple(int(a) for a in s.split(':')) for s in os.environ['SHOW'].split(','))}
pal = palette_of([v[:2] for v in raw.values()], 72); new = []
for v in raw.values(): im = sprite(*v, pal); ys = np.where(v[1].any(1))[0]; b = im.getchannel('A').getbbox(); new.append((im.crop(b), int(ys[-1]) - b[1]))
old = []
for s in OLD.split(','):
    u, d, f = s.split(':'); e = M[u]
    if 'frames' not in e: e = json.load(open(os.path.join(SPR, u + '.json')))
    n = len(e['frames']) // len(e['dirs']); c = e['frames'][int(d) * n + int(f)]; im = Image.open(os.path.join(SPR, e['file'])).convert('RGBA').crop((c[0], c[1], c[0] + c[2], c[1] + c[3])); a = np.array(im)[..., 3] > 250; old.append((im, int(np.where(a.any(1))[0][-1])))
def line(ims):
    up = max(f for _, f in ims) + 8; dn = max(i.height - f for i, f in ims) + 8; L = Image.new('RGBA', (sum(i.width + 14 for i, _ in ims) + 14, up + dn), (122, 142, 72, 255)); x = 14
    for i, f in ims: L.alpha_composite(i, (x, up - f)); x += i.width + 14
    return colours(L)
rng = np.random.default_rng(3); mix = [old[0], new[0], old[1], new[1 % len(new)], old[2], new[2 % len(new)]]; a, b = line(mix), line(new); z = 3; W = max(a.width * z, b.width * (2 if len(new) > 8 else z), a.width + b.width); rows = [a.resize((a.width * z, a.height * z), 0)]
zb = min(z, max(1, W // b.width)); rows.append(b.resize((b.width * zb, b.height * zb), 0)); s = Image.new('RGBA', (a.width + 30 + b.width, max(a.height, b.height)), (122, 142, 72, 255)); s.paste(a, (0, 0)); s.paste(b, (a.width + 30, 0)); rows.append(s)
V = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 8 for r in rows)), (122, 142, 72)); y = 0
for r in rows: V.paste(r.convert('RGB'), (0, y)); y += r.height + 8
V.save(OUT_, quality=94); print(V.size)
