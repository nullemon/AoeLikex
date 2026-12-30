"""Packs the new movements of the great gun with the old standing and walking pictures (docs/next-work-17-laptop.md, part A).

    python tools/blender/siege_moments.py <folder with p*/siegegun_<dir>.npz> <out> <sprites of today: folder with greatgun*.png> <today's manifest.json>

idle and walk are cut out of today's sheets and stay the same to the pixel; attack and wind are new and take their colours from today's sheets, so that nothing changes its tone. At most 2048 x 4096 a sheet.
"""
import sys, os, json, glob; import numpy as np; from PIL import Image
SRC, OUT_, OLD, MAN = [os.path.abspath(a) for a in sys.argv[1:5]]; sys.argv = ['x', OUT_, 'supplycart:0']
import core, pixel_art as px; SIZE = px.SIZE = .76; SAX, SAY = core.fit(700, 520, 340, 330)[2:]; W, H = 2048, 4096
e = json.load(open(MAN))['units']['siegegun']; S = [Image.open(os.path.join(OLD, f)).convert('RGBA') for f in e['files']]; N = len(e['frames']) // 8
c = np.unique(np.concatenate([np.array(s).reshape(-1, 4) for s in S]), axis=0); c = c[c[:, 3] == 255][:, :3].astype(np.float32); pal = c[~core.team_of(c[None])[0]]; print('colours of today', len(pal))
cells = {}; ox, oy = round(SAX * SIZE), round(SAY * SIZE)
def one(d):
    got = {}
    for f in range(9): x, y, w, h, ax, ay, *p = e['frames'][d * N + f]; got[d, f] = (S[p[0] if p else 0].crop((x, y, x + w, y + h)), ax, ay)
    new = {}; [new.update({int(k): z[k] for k in z.files}) for p in glob.glob(f'{SRC}/p*/siegegun_{d}.npz') for z in [np.load(p)]]; assert sorted(new) == list(range(9, 25)), (d, sorted(new))
    for f, v in sorted(new.items()):
        s = v[..., 3] > .5; assert not (s[0].any() or s[-1].any() or s[:, 0].any() or s[:, -1].any()), ('touches the edge', d, f)
        r, s, sh = px.settle(core.unpink(v[..., :3]), s, v[..., 4], False); ys, xs = np.where(s | (sh > .09)); y, x = ys.min(), xs.min(); q = (slice(y, ys.max() + 1), slice(x, xs.max() + 1))      # only what is covered: finding the colours takes much room
        im = core.sprite(r[q], s[q], sh[q], pal); b = im.getchannel('A').getbbox(); got[d, f] = (im.crop(b), int(ox - b[0] - x), int(oy - b[1] - y))
    return got
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(8) as T8: [cells.update(q) for q in T8.map(one, range(8))]
parts, x, y, row, pos = [[]], 0, 0, 0, {}
for d in range(8):
    for f in sorted(range(N), key=lambda f: -cells[d, f][0].height):
        w, h = cells[d, f][0].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        if y + h > H: parts.append([]); x = y = row = 0
        parts[-1].append((d, f)); pos[d, f] = (x, y, len(parts) - 1); x += w + 1; row = max(row, h)
names = ['greatgun' + ('_%d' % (n + 1) if n else '') + '.png' for n in range(len(parts))]
for n, q in enumerate(parts):
    sheet = Image.new('RGBA', (W, max(pos[k][1] + cells[k][0].height for k in q))); [sheet.paste(cells[k][0], pos[k][:2]) for k in q]; core.save_png(sheet, os.path.join(OUT_, names[n])); print(names[n], sheet.size, Image.open(os.path.join(OUT_, names[n])).mode)
entry = {**e, 'file': names[0], 'files': names, 'frames': [[*pos[d, f][:2], *cells[d, f][0].size, *cells[d, f][1:], pos[d, f][2]] for d in range(8) for f in range(N)]}; json.dump({'group': 'units', 'name': 'siegegun', 'entry': entry}, open(os.path.join(OUT_, 'siegegun.json'), 'w'), separators=(',', ':'))
# looked at again from the files: idle and walk are today's, point for point
T = [Image.open(os.path.join(OUT_, f)).convert('RGBA') for f in names]; cut = lambda S, r: np.array(S[r[6]].crop((r[0], r[1], r[0] + r[2], r[1] + r[3])))
same = sum(e['frames'][d * N + f][2:6] == entry['frames'][d * N + f][2:6] and (cut(S, e['frames'][d * N + f]) == cut(T, entry['frames'][d * N + f])).all() for d in range(8) for f in range(9))
print('idle and walk: %d of 72 the same to the pixel;' % same, 'anims, times, dirs, pixel, top kept:', all(entry[k] == e[k] for k in ('anims', 'times', 'dirs', 'pixel', 'top')), '; unpacked MB', sum(t.width * t.height * 4 for t in T) >> 20, 'before', sum(t.width * t.height * 4 for t in S) >> 20); assert same == 72
