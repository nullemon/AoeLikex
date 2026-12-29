# The foot of a bridge in the water, made out of the finished pictures of the bridge (docs/buildings/bridge.md): each piece gets a wet, dark foot, and a second picture
# (<piece>_water) that lies on the river below the boats: the side mirrored, the shade under the arches, foam round the piers.
#   python3 tools/bridge_water.py <folder with entries.json and the pictures> <folder for the new ones>
import json, sys
import numpy as np
from PIL import Image
src, out = sys.argv[1] + '/', sys.argv[2] + '/'
E = json.load(open(src + 'entries.json'))['entries']; new = {}; rnd = np.random.default_rng(7)
for kind in ('stone', 'wood'):
    for d in 'xy':
        s = 0.5 if d == 'x' else -0.5
        load = lambda n: np.pad(np.array(Image.open(src + E[n]['file']).convert('RGBA')).astype(float), ((0, 0), (8, 8), (0, 0)))  # a margin, so that the last column of each piece has its water too
        for part in ('far', 'mid', 'near'): E[f'{kind}_{d}_{part}']['ax'] += 8; E[f'{kind}_{d}_{part}']['w'] += 16
        def low(a, e):  # the lowest pixel of each column, in the measure of the anchor
            m = a[..., 3] > 40; h = a.shape[0]; b = np.where(m.any(0), h - 1 - np.argmax(m[::-1], 0), -1); return b
        mid = f'{kind}_{d}_mid'; a = load(mid); e = E[mid]; b = low(a, e); x = np.arange(a.shape[1])
        off = (x - e['ax']) * (-1 if d == 'x' else 1); side = (off >= 97) & (off < 225)
        c = np.max(np.where((b >= 0) & side, (b - e['ay']) - s * (x - e['ax']), -1e9)) - 2  # the line of the water along the side: y = c + s x
        for part in ('far', 'mid', 'near'):
            n = f'{kind}_{d}_{part}'; e = E[n]; a = load(n); h, w = a.shape[:2]; b = low(a, e); x = np.arange(w)
            off = (x - e['ax']) * (-1 if d == 'x' else 1); side = (off >= 97) & (off < 225); line = c + s * (x - e['ax']) + e['ay']  # water line in this picture
            H = int(h + 110); W = np.zeros((H, w, 4)); y = np.arange(H)[:, None]
            edge = line - (76 if kind == 'stone' else 66)  # where the planks end and the side begins
            span = np.where(side)[0]
            # shade under the bridge and a little before it
            t = (y - edge[None]) / (line - edge)[None]; sh = np.where(t < 0.2, 0, np.where(t <= 1, 0.62, np.clip(0.62 * (1.25 - (y - line[None]) / 88), 0, 0.62))) * side[None]
            W[..., :3] = (9, 38, 52); W[..., 3] = sh * 255
            for i in span:  # the side mirrored, broken by small waves
                L = int(round(line[i]))
                for k in range(1, 74):
                    yy = L + k
                    if yy >= H: break
                    j = i + int(round(1.8 * np.sin(yy * 0.55 + i * 0.03))); yo = L - k
                    if not (0 <= j < w and 0 <= yo < h) or yo < edge[i] + 3 or a[yo, j, 3] < 60 or not side[j]: continue
                    if (yy * 7 + i // 9) % 11 == 0: continue
                    f = 0.88 * (1 - k / 110); col = a[yo, j, :3] * np.array([0.50, 0.60, 0.56]) + np.array([4, 24, 32]); al = W[yy, i, 3] / 255; na = f + al * (1 - f)
                    W[yy, i, :3] = (col * f + W[yy, i, :3] * al * (1 - f)) / max(na, 1e-6); W[yy, i, 3] = na * 255
            foot = [i for i in span if b[i] >= 0 and b[i] > line[i] - (15 if kind == 'stone' else 7)]  # the columns in which a pier stands in the water
            wet = 13 if kind == 'stone' else 9
            for i in foot:
                B = b[i]
                for k in range(wet):
                    yy = B - k
                    if yy < 0 or a[yy, i, 3] < 40: continue
                    f = (1 - k / wet); a[yy, i, :3] = a[yy, i, :3] * (1 - 0.62 * f) + np.array([14, 40, 38]) * 0.62 * f
                a[B, i, 3] *= 0.55
                for q in range(-5, 6):  # foam and a ripple round it
                    ii = i + q
                    if 0 <= ii < w:
                        v = B + 2 + int(abs(q) * 0.4)
                        for yy, f in ((v, 0.8), (v + 1, 0.5), (v + 7, 0.28)):
                            if yy < H and rnd.random() < 0.42: W[yy, ii] = (206, 232, 232, max(W[yy, ii, 3], f * 255))
            Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(out + e['file']); E[n]['ay'] = e['ay']
            k = np.where(W[..., 3] > 4); x0, x1, y0, y1 = k[1].min(), k[1].max() + 1, k[0].min(), k[0].max() + 1; name = e['file'].replace('.png', '_water.png')
            Image.fromarray(np.clip(W[y0:y1, x0:x1], 0, 255).astype('uint8')).save(out + name); new[n + '_water'] = {'file': name, 'w': int(x1 - x0), 'h': int(y1 - y0), 'ax': int(e['ax'] - x0), 'ay': int(e['ay'] - y0), 'pixel': 2}
        print(kind, d, 'line', round(c, 1), len(foot))
E.update(new); json.dump({'group': 'bridges', 'entries': E}, open(out + 'entries.json', 'w'), indent=1)
