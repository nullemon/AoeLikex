"""Checks the finished sheet of a new unit, cuts its button picture as js/sprites.js icon() does, and files it all for the game.

    python3 tools/blender/newfile.py <folder with the sheet> <new/unit> <unit> <pace> <dir,cx,top,size>
"""
import sys, os, json, shutil
import numpy as np
from PIL import Image, ImageDraw
src, dst, unit, pace, crop = sys.argv[1:6]; pace = float(pace); crop = [int(v) for v in crop.split(',')]; os.makedirs(dst, exist_ok=True)
J = json.load(open(os.path.join(src, unit + '.json'))); E = J['entry']; names = E.get('files') or [E['file']]; sheets = [Image.open(os.path.join(src, n)).convert('RGBA') for n in names]
n = len(E['frames']) // 8; bad = []
if len(E['frames']) != 8 * n or sum(c for _, c in E['anims'].values()) != n: bad.append('number of frames')
for s in sheets:
    if s.width > 2048 or s.height > 4096: bad.append('sheet too large %s' % (s.size,))
def cell(d, f):
    x, y, w, h, ax, ay, *p = E['frames'][d * n + f]; return sheets[p[0] if p else 0].crop((x, y, x + w, y + h)), ax, ay, (x, y, w, h, p[0] if p else 0)
team = lambda a: (a[..., 0] > 150) & (a[..., 2] > 150) & (a[..., 1] < 110) & (a[..., 3] > 0)
least = 9e9
for d in range(8):
    for f in range(n):
        im, ax, ay, (x, y, w, h, p) = cell(d, f); a = np.asarray(im).astype(int)
        if x + w > sheets[p].width or y + h > sheets[p].height: bad.append('outside the sheet %d %d' % (d, f))
        if (a[..., 3] > 200).sum() < 400: bad.append('empty %d %d' % (d, f))
        least = min(least, team(a).sum())
def red(im):      # the player's magenta seen as red, only for looking
    a = np.asarray(im).astype(float).copy(); m = (a[..., 0] > 1.6 * a[..., 1]) & (a[..., 2] > 1.6 * a[..., 1]) & (abs(a[..., 0] - a[..., 2]) < 40); v = a[..., 0] / 255
    for c, t in enumerate((214, 48, 40)): a[..., c] = np.where(m, np.minimum(255, v * t + a[..., 1] * .5), a[..., c])
    return Image.fromarray(a.astype(np.uint8), 'RGBA')
# the button: the ground's light behind, the figure enlarged by whole pixels and then reduced
S = 120; w = crop[3] * E['pixel']; im, ax, ay, _ = cell(crop[0], E['anims']['idle'][0]); im = red(im); yy, xx = np.indices((S, S)); r = np.clip((np.hypot(xx - S * .46, yy - S * .45) - S * .1) / (S * .68), 0, 1)[..., None]
A, B, C = (np.array(v, float) for v in ((206, 188, 128), (120, 112, 62), (38, 34, 18))); g = np.where(r < .55, A + (B - A) * r / .55, B + (C - B) * (r - .55) / .45); but = Image.fromarray(g.astype(np.uint8)).convert('RGBA')
k = int(np.ceil(S / w)); big = Image.new('RGBA', (round(w), round(w))); big.paste(im, (round(w / 2 - ax - crop[1] * E['pixel']), round(crop[2] * E['pixel'] - ay))); big = big.resize((big.width * k,) * 2, 0).resize((S, S), Image.LANCZOS); but.alpha_composite(big); but.convert('RGB').save(os.path.join(dst, 'button.png'))
# a table to look at: every movement in one direction, and every direction once
rows = [(a, [(d, s + i) for i in range(c)]) for a, (s, c) in E['anims'].items() for d in ((0,) if c > 1 else ())] + [('eight directions', [(d, 0) for d in range(8)])] + [(a + ', eight directions', [(d, s) for d in range(8)]) for a, (s, c) in E['anims'].items() if c == 1 and s]
def line(q):
    c = [cell(*v) for v in q]; up = max(v[2] for v in c); dn = max(v[0].height - v[2] for v in c); W = sum(v[0].width + 8 for v in c); o = Image.new('RGBA', (W + 8, up + dn + 22), (124, 143, 72, 255)); x = 8
    for im, ax, ay, _ in c: o.alpha_composite(red(im), (x, 18 + up - ay)); x += im.width + 8
    return o
L = [(t, line(q)) for t, q in rows]; T = Image.new('RGB', (max(l.width for _, l in L), sum(l.height for _, l in L)), (124, 143, 72)); y = 0
for t, l in L: T.paste(l.convert('RGB'), (0, y)); ImageDraw.Draw(T).text((8, y + 3), t, fill=(20, 24, 10)); y += l.height
T.save(os.path.join(dst, 'table.jpg'), quality=90)
for q in names: shutil.copy(os.path.join(src, q), dst)
json.dump({'group': 'units', 'name': unit, 'entry': E, 'pace': pace, 'crop': crop}, open(os.path.join(dst, unit + '.json'), 'w'), separators=(',', ':'))
print(unit, 'sheets', [s.size for s in sheets], 'frames', n, 'x 8', {a: v for a, v in E['anims'].items()}, 'least player colour', least, 'BAD ' + '; '.join(bad[:8]) if bad else 'all in order')
