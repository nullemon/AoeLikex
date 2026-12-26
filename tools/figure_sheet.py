"""A small picture sheet of a finished figure for docs/figures: every direction standing, one direction walking and striking, and the figure at the size of the game beside units that are in it already.

    python3 tools/figure_sheet.py <unit> [unit beside it ...]        writes docs/figures/<unit>.png
"""
import json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); SPR = os.path.join(HERE, '..', 'assets', 'sprites'); GRASS = (98, 128, 58, 255)


def red(im):
    """The owner's colour (magenta in the sheet) shown as red."""
    a = np.array(im.convert('RGBA')).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = np.maximum(r, b); t = (np.minimum(r, b) > 1.9 * g + 12) & (abs(r - b) < .35 * m) & (a[..., 3] > 200)
    L = np.minimum(1, m / 255 * 1.12)[..., None]; q = (g / np.maximum(m, 1))[..., None]; a[..., :3] = np.where(t[..., None], (np.array((200, 55, 45)) * (1 - q) + 255 * q) * L, a[..., :3]); return Image.fromarray(a.astype(np.uint8))


class Unit:
    def __init__(self, man, kind): self.m = man['units'][kind]; self.im = {}; self.n = len(self.m['frames']) // len(self.m['dirs'])
    def frame(self, d, f):
        x, y, w, h, ax, ay, *part = self.m['frames'][d * self.n + f]; name = (self.m.get('files') or [self.m['file']])[part[0] if part else 0]
        if name not in self.im: self.im[name] = Image.open(os.path.join(SPR, name)).convert('RGBA')
        return red(self.im[name].crop((x, y, x + w, y + h))), ax, ay
    def strip(self, cells, k=1.):
        """Frames side by side on grass, feet on one line; k: enlargement."""
        fr = [self.frame(d, f) for d, f in cells]; up = max(ay for _, _, ay in fr); down = max(i.height - ay for i, _, ay in fr); left = max(ax for _, ax, _ in fr); right = max(i.width - ax for i, ax, _ in fr); w = left + right + 8
        out = Image.new('RGBA', (w * len(fr), up + down + 8), GRASS)
        for n, (i, ax, ay) in enumerate(fr): out.alpha_composite(i, (n * w + 4 + left - ax, 4 + up - ay))
        return out.resize((round(out.width * k), round(out.height * k)), Image.NEAREST if k >= 1 else Image.LANCZOS)


def sheet(kind, beside):
    man = json.load(open(os.path.join(SPR, 'manifest.json'))); u = Unit(man, kind); A = u.m['anims']; one = lambda a: A[a][0]; many = lambda a: range(A[a][0], A[a][0] + A[a][1])
    rows = [u.strip([(d, one('guard' if 'guard' in A else 'idle')) for d in range(8)]), u.strip([(3, f) for f in many('walk')]), u.strip([(3, f) for f in many('attack' if A.get('attack', [0, 1])[1] > 1 else 'hurt' if 'hurt' in A else 'idle')])]
    small = [u.strip([(d, one('idle')) for d in (1, 3, 5, 7)], .5)] + [Unit(man, b).strip([(3, man['units'][b]['anims']['idle'][0])], .5) for b in beside if b in man['units']]
    h = max(i.height for i in small); line = Image.new('RGBA', (sum(i.width for i in small), h), GRASS); x = 0
    for i in small: line.alpha_composite(i, (x, h - i.height)); x += i.width
    rows.append(line); out = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), GRASS[:3]); y = 0
    for r in rows: out.paste(r.convert('RGB'), (0, y)); y += r.height
    os.makedirs(os.path.join(HERE, '..', 'docs', 'figures'), exist_ok=True); out.save(os.path.join(HERE, '..', 'docs', 'figures', kind + '.png'), optimize=True); print(kind, out.size)


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    sheet(sys.argv[1], sys.argv[2:] or ['rajput', 'swordsman', 'spearman'])
