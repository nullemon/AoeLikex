"""The pictures of fire3.py on one sheet: embers.png with embers.json.  pack3.py <batch dir> <out>"""
import sys, os, json, glob, numpy as np; from PIL import Image
B, O = sys.argv[1:3]; C, J = [], {}
for f in sorted(glob.glob(B + '/*.batch.json')):
    im = Image.open(f[:-4] + 'png').convert('RGBA'); C += [(n, im.crop((x, y, x + w, y + h)), ax, ay) for n, x, y, w, h, ax, ay in json.load(open(f))]
W = 2048; pos = {}; x = y = row = 0
for k in sorted(range(len(C)), key=lambda k: -C[k][1].height):
    im = C[k][1]
    if x + im.width > W: x, y, row = 0, y + row + 1, 0
    pos[k] = (x, y); x += im.width + 1; row = max(row, im.height)
a = Image.new('RGBA', (W, y + row))
for k, (n, im, ax, ay) in enumerate(C): a.paste(im, pos[k]); J.setdefault(n, []).append([*pos[k], im.width, im.height, ax, ay])
v = np.array(a); v[v[..., 3] == 0] = 0; Image.fromarray(v).save(O + '/embers.png', optimize=True); json.dump(J, open(O + '/embers.json', 'w'), separators=(',', ':')); print(a.size, os.path.getsize(O + '/embers.png'), {k: len(q) for k, q in J.items()})
# The rings of boatlost.py come as one long row; for the game they lie in rows of five (no side over 4096), entry 'rings' of the manifest's effects with cols 5.
