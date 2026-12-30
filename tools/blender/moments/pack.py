"""All pictures of the great moments on two sheets: marks.png (with marks.json) and smoke.png; the light pictures as they are. pack.py <holes dir> <batch dir> <out>"""
import sys, os, json, glob, numpy as np; from PIL import Image
H, B, O = sys.argv[1:4]; os.makedirs(O, exist_ok=True); J = {}
def save(im, p):
    a = np.array(im); a[a[..., 3] == 0] = 0; c, i = np.unique(a.reshape(-1, 4), axis=0, return_inverse=True)
    if len(c) > 256:      # a palette with its transparency, as the other sheets have
        im = Image.fromarray(a).quantize(256, method=Image.FASTOCTREE, dither=0); im.save(p, optimize=True); return
    q = Image.fromarray(i.reshape(a.shape[:2]).astype(np.uint8), 'P'); q.putpalette(c[:, :3].tobytes()); q.save(p, optimize=True, transparency=c[:, 3].tobytes())
def sheet(cells, name, W=1024, pal=True):
    pos = {}; x = y = row = 0
    for k in sorted(range(len(cells)), key=lambda k: -cells[k][1].height):
        im = cells[k][1]
        if x + im.width > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (W, y + row))
    for k, (n, im, ax, ay) in enumerate(cells): a.paste(im, pos[k]); J.setdefault(n, []).append([*pos[k], im.width, im.height, ax, ay])
    (save(a, os.path.join(O, name)) if pal else a.save(os.path.join(O, name), optimize=True)); print(name, a.size, os.path.getsize(os.path.join(O, name)))
def batch(b): im = Image.open(f'{B}/{b}.batch.png').convert('RGBA'); return [(n, im.crop((x, y, x + w, y + h)), ax, ay) for n, x, y, w, h, ax, ay in json.load(open(f'{B}/{b}.batch.json'))]
def soft(im): a = np.array(im).astype(float); a[..., :3] *= (.84, .84, .85); return Image.fromarray(a.round().astype(np.uint8))      # granite lies less white in the grass than Blender's light made it
C = []
for f in sorted(glob.glob(H + '/hole_*.json')):
    im = Image.open(f[:-4] + 'png').convert('RGBA')
    q = np.array(im).astype(int); r_, g_, b_ = q[..., 0], q[..., 1], q[..., 2]; q[(np.minimum(r_, b_) > g_ * 1.5 + 12) & (abs(r_ - b_) < .4 * np.maximum(r_, b_))] = 0; im = Image.fromarray(q.astype(np.uint8))      # the dye of a banner that hangs over the hole: the banner itself is there already
    for k, (x, y, w, h, ax, ay) in json.load(open(f)).items(): C.append((os.path.basename(f)[5:-5] + '|' + k, im.crop((x, y, x + w, y + h)), ax, ay))
for b in ('fly', 'lie', 'grit', 'burn', 'ember', 'recoil'): C += batch(b)
C = [(n, soft(im) if '_gran' in n and '|' not in n else im, x, y) for n, im, x, y in C]
sheet(C, 'marks.png', pal=False); S = [c for v in range(3) for c in batch('smoke%d' % v)]; sheet(S, 'smoke.png', pal=False)
for n in ('pool', 'round'): Image.open(f'{B}/{n}.png').save(f'{O}/{n}.png', optimize=True)
json.dump(J, open(O + '/marks.json', 'w'), separators=(',', ':')); print({k: len(v) for k, v in J.items() if '|' not in k}, len(J))
