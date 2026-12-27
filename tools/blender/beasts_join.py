"""Puts newly rendered movements of an animal into its finished sheet, without rendering the rest again.

    python3 tools/blender/beasts_join.py <outdir> <name> <sheet folder>...

Each folder holds <name>.png and .json from beasts.py (ANIM=run ... <name>:pack). A movement in them replaces the old one of that name (a run also takes the
place of the high bounds); a walk with half the pictures is put between the old ones. New pictures take the colours of the old sheet, so that nothing flickers.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SPR = os.path.join(HERE, 'assets', 'sprites')
out, name, folders = sys.argv[1], sys.argv[2], sys.argv[3:]


def cells(m, im):
    per = len(m['frames']) // m['dirs']
    return {a: [[(im.crop((f[0], f[1], f[0] + f[2], f[1] + f[3])), f[4], f[5]) for f in m['frames'][per * d + s:per * d + s + n]] for d in range(m['dirs'])] for a, (s, n) in m['anims'].items()}


old = json.load(open(os.path.join(SPR, 'life.json')))[name]; sheet = Image.open(os.path.join(SPR, 'life_%s.png' % name)).convert('RGBA'); have = cells(old, sheet)
px = np.array(sheet).reshape(-1, 4); full = np.unique(px[px[:, 3] == 255][:, :3], axis=0); near = cKDTree(full.astype(float))
def tinted(im):
    a = np.array(im); on = a[..., 3] == 255; a[on, :3] = full[near.query(a[on][:, :3].astype(float))[1]]; return Image.fromarray(a)


info = {k: v for k, v in old.items() if k not in ('frames', 'anims')}
for folder in folders:
    m = json.load(open(os.path.join(folder, name + '.json'))); assert m['dirs'] == 8 and m['pixel'] == old['pixel'], name
    for a, dirs in cells(m, Image.open(os.path.join(folder, name + '.png')).convert('RGBA')).items():
        dirs = [[(tinted(i), x, y) for i, x, y in d] for d in dirs]
        if a == 'walk' and len(dirs[0]) == len(have['walk'][0]): dirs = [[q for pair in zip(o, n) for q in pair] for o, n in zip(have['walk'], dirs)]
        if a == 'run':
            for gone in ('bound', 'leap'): have.pop(gone, None); info.pop(gone, None)
        have[a] = dirs
        if a in m: info[a] = m[a]
anims, n = {}, 0
for a, dirs in have.items(): anims[a] = [n, len(dirs[0])]; n += len(dirs[0])
flat = {(d, anims[a][0] + k): q for a, dirs in have.items() for d, row in enumerate(dirs) for k, q in enumerate(row)}
W, x, y, row, pos = 2048, 0, 0, 0, {}
for k in sorted(flat, key=lambda k: -flat[k][0].height):
    w, h = flat[k][0].size
    if x + w > W: x, y, row = 0, y + row + 1, 0
    pos[k] = (x, y); x += w + 1; row = max(row, h)
big = Image.new('RGBA', (W, y + row))
for k, p in pos.items(): big.paste(flat[k][0], p)
info.update(anims=anims, frames=[[*pos[d, f], *flat[d, f][0].size, *flat[d, f][1:]] for d in range(8) for f in range(n)])
json.dump(info, open(os.path.join(out, name + '.json'), 'w'), separators=(',', ':'))
colours = np.unique(np.array(big).reshape(-1, 4), axis=0); a = np.array(big)
if len(colours) <= 256:      # few colours: a small file with a table, as the old sheets are
    tree = {tuple(c): i for i, c in enumerate(colours.tolist())}; code = (a.astype(np.uint32) * np.array([1 << 24, 1 << 16, 1 << 8, 1], np.uint32)).sum(-1); key = (colours.astype(np.uint32) * np.array([1 << 24, 1 << 16, 1 << 8, 1], np.uint32)).sum(-1); o = np.argsort(key)
    q = Image.fromarray(o[np.searchsorted(key[o], code)].astype(np.uint8), 'P'); q.putpalette(colours[:, :3].tobytes()); q.info['transparency'] = bytes(colours[:, 3].tolist()); q.save(os.path.join(out, name + '.png'), optimize=True, transparency=bytes(colours[:, 3].tolist()))
else: big.save(os.path.join(out, name + '.png'), optimize=True)
print(name, big.size, len(colours), 'colours', os.path.getsize(os.path.join(out, name + '.png')) // 1024, 'KB', {k: v[1] for k, v in anims.items()})
