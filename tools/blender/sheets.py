"""Splits a unit's sheet that has grown too large for phones into parts of at most 2048 x 4096 pixels. Pixels and palette stay as they are.

    python3 tools/blender/sheets.py [unit ...]        without names: every sheet that is too large

A frame in manifest.json then has a seventh number, the part it is in: part 0 is <unit>.png, part 1 is <unit>_2.png and so on.
"""
import json, os, sys
from PIL import Image

SPR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites')
W, H = 2048, 4096


def split(kind, m):
    """m: the unit's entry in the manifest; changed in place. True when there was something to do."""
    names = m.get('files') or [m['file']]; sheets = [Image.open(os.path.join(SPR, n)) for n in names]
    if all(s.width <= W and s.height <= H for s in sheets): return False
    for s in sheets: s.load()
    twin = {}; [twin.setdefault(tuple(f), i) for i, f in enumerate(m['frames'])]      # frames that share one picture go on sharing it
    parts, x, y, row = [[]], 0, 0, 0; n = len(m['frames']) // len(m['dirs'])
    for d in range(len(m['dirs'])):                       # a direction at a time: what is seen together lies together
        for i in sorted(range(d * n, d * n + n), key=lambda i: -m['frames'][i][3]):
            if twin[tuple(m['frames'][i])] != i: continue
            w, h = m['frames'][i][2:4]
            if x + w > W: x, y, row = 0, y + row + 1, 0
            if y + h > H: parts.append([]); x = y = row = 0
            parts[-1].append((i, x, y)); x += w + 1; row = max(row, h)
    out, frames = [], [list(f) for f in m['frames']]
    for p, cells in enumerate(parts):
        im = Image.new(sheets[0].mode, (W, max(y + m['frames'][i][3] for i, _, y in cells)), sheets[0].info.get('transparency', 0) if sheets[0].mode == 'P' and isinstance(sheets[0].info.get('transparency'), int) else 0)
        if im.mode == 'P': im.putpalette(sheets[0].getpalette())
        for i, x, y in cells:
            f = m['frames'][i]; im.paste(sheets[f[6] if len(f) > 6 else 0].crop((f[0], f[1], f[0] + f[2], f[1] + f[3])), (x, y)); frames[i][:2] = [x, y]; frames[i][6:] = [p]
        out.append(im)
    for i, f in enumerate(m['frames']): frames[i] = list(frames[twin[tuple(f)]])
    m['file'] = kind + '.png'; m['files'] = [kind + ('_%d' % (p + 1) if p else '') + '.png' for p in range(len(out))]; m['frames'] = frames
    for name, im in zip(m['files'], out): im.save(os.path.join(SPR, name), optimize=True, **({'transparency': sheets[0].info['transparency']} if 'transparency' in sheets[0].info else {}))
    print(kind, [i.size for i in out]); return True


if __name__ == '__main__':
    p = os.path.join(SPR, 'manifest.json'); raw = open(p).read(); man = json.loads(raw)
    for k in sys.argv[1:] or sorted(man['units']): split(k, man['units'][k])
    open(p, 'w').write(json.dumps(man, separators=(',', ':')) if '\n' not in raw.strip() else json.dumps(man, indent=1, sort_keys=True))
