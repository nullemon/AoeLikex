#!/usr/bin/env python3
"""Lays the pictures of tools/blender/start_flock.py side by side for js/startview.js:   python3 tools/pack_flock.py <folder with flock_wide-NNNN.png and flock_wide.json> <folder with start.json>

Writes <view>_flock0.webp, <view>_flock1.webp ... (six windows in a row, 192 on a sheet) and a "flock" for each view in start.json: where each window lies in the picture. A view without pictures stays without birds.
"""
import sys, os, json
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
from PIL import Image
D, OUT = sys.argv[1:3]; NAME = sys.argv[3] if len(sys.argv) > 3 else 'flock'      # a third word names another layer of the same make: ferry, sail (tools/blender/start_march.py, LAYER=)
plan = json.load(open(os.path.join(OUT, 'start.json'))); COLS, PER = 6, 192
for n in ('wide', 'tall'):
    if n not in plan or not os.path.exists(os.path.join(D, '%s_%s.json' % (NAME, n))): continue
    q = json.load(open(os.path.join(D, '%s_%s.json' % (NAME, n)))); w, h = q['cell']; f = [os.path.join(D, '%s_%s-%04d.png' % (NAME, n, k)) for k in range(q['count'])]; have = [k for k, p in enumerate(f) if os.path.exists(p)]; gone = [k for k in range(have[0], have[-1] + 1) if k not in have] if have else [0]
    if gone: print(n, 'flock left out, missing', len(gone), 'pictures from', gone[0]); continue
    if len(have) < len(f): print(n, 'flock: only pictures', have[0], 'to', have[-1], 'of', len(f))                  # a part of the flight, to show
    use = [k for k in have if Image.open(f[k]).getchannel('A').getbbox()]; a, b = max(use[0], int(os.environ.get('FROM', 0))), min(use[-1] + 1, int(os.environ.get('TO', 1e9))); sheets = []      # nothing is to be seen before a and from b on
    for s in range(a, b, PER):
        m = min(PER, b - s); im = Image.new('RGBA', (w * COLS, h * -(-m // COLS)))
        for i in range(m): im.paste(Image.open(f[s + i]), (i % COLS * w, i // COLS * h))
        name = '%s_%s%d.webp' % (n, NAME, len(sheets)); im.save(os.path.join(OUT, name), quality=82, alpha_quality=90, method=6); sheets.append(name); print(name, im.size, os.path.getsize(os.path.join(OUT, name)) // 1024, 'KB')
    plan[n][NAME] = dict(json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}, sheets=sheets, cols=COLS, per=PER, cell=[w, h], picture=q['picture'], fps=q['fps'], at=q['at'][a:b])
json.dump(plan, open(os.path.join(OUT, 'start.json'), 'w'), separators=(',', ':'))
