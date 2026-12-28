"""Puts the pieces of the bridges together as js/bridgeview.js does, over water, with men and machines on them: python3 tools/blender/bridgelook.py <folder with the pieces> <out.png> [enlarge]"""
import sys, os, json, numpy as np
from PIL import Image
D, OUT_ = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); Z = int(sys.argv[3]) if len(sys.argv) > 3 else 1; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); S = os.path.join(ROOT, 'assets', 'sprites'); M = json.load(open(os.path.join(S, 'manifest.json')))
E = {}; [E.update(json.load(open(os.path.join(D, 'entries_%s.json' % k)))) for k in ('stone', 'wood') if os.path.exists(os.path.join(D, 'entries_%s.json' % k))]
at = lambda x, y: ((x - y) * 64, (x + y) * 32)
def red(im):
    a = np.asarray(im).astype(float).copy(); m = (a[..., 0] > 1.6 * a[..., 1]) & (a[..., 2] > 1.6 * a[..., 1]) & (abs(a[..., 0] - a[..., 2]) < 40); v = a[..., 0] / 255
    for c, t in enumerate((214, 48, 40)): a[..., c] = np.where(m, v * t, a[..., c])
    return Image.fromarray(a.astype(np.uint8), 'RGBA')
def unit(u, d, f=0):
    e = M['units'][u]; e = e if 'frames' in e else json.load(open(os.path.join(S, u + '.json'))); n = len(e['frames']) // 8; x, y, w, h, ax, ay, *p = e['frames'][d * n + f]; return red(Image.open(os.path.join(S, (e.get('files') or [e['file']])[p[0] if p else 0])).convert('RGBA').crop((x, y, x + w, y + h))), ax, ay
def scene_(kind, way, long=10):
    W, H = 1240, 860; yy, xx = np.indices((H, W)); ox, oy = (300, 210) if way == 'x' else (W - 300, 210); gx, gy = ((xx - ox) / 64 + (yy - oy) / 32) / 2, ((yy - oy) / 32 - (xx - ox) / 64) / 2; along = gx if way == 'x' else gy; r = np.random.RandomState(1)
    wob = .16 * np.sin((gy if way == 'x' else gx) * 2.1) + .1 * np.sin((gy if way == 'x' else gx) * 5.3); wet = (along > 1.15 + wob) & (along < long - 1.15 + wob); shore = (along > .85 + wob) & (along < long - .85 + wob); n = np.repeat(np.repeat(r.uniform(-1, 1, (H // 4 + 1, W // 8 + 1)), 4, 0), 8, 1)[:H, :W, None]
    b = np.where(wet[..., None], np.array([58, 104, 112]) + 5 * n, np.where(shore[..., None], np.array([168, 146, 96]) + 5 * n, np.array([122, 140, 70]) + 5 * n)); o = Image.fromarray(b.clip(0, 255).astype(np.uint8)).convert('RGBA'); LIFT = 28 if kind == 'stone' else 16
    def blit(q, x, y, z=0): im, ax, ay = q; sx, sy = at(x, y); o.alpha_composite(im.crop((max(0, -int(ox + sx - ax)), 0, im.width, im.height)), (max(0, int(ox + sx - ax)), int(oy + sy - ay - z)))
    pic = lambda n: (Image.open(os.path.join(D, E[n]['file'])).convert('RGBA'), E[n]['ax'], E[n]['ay']); foot = (1, 2.5) if way == 'x' else (2.5, 1); names = [('far' if not k else 'near' if k == long // 2 - 1 else 'mid', 2 * k) for k in range(long // 2)]
    for n, k in names: blit(pic('%s_%s_%s' % (kind, way, n)), *((k + foot[0], foot[1]) if way == 'x' else (foot[0], k + foot[1])))
    folk = [('swordsman', 1.2, 4.3), ('warelephant', 4.6, 1.5), ('spearman', 5.2, 4.55), ('swordsman', 6.1, 4.2), ('horseman', 7.4, 3.2), ('villager', 9.0, 4.5)]
    for u, l, c in folk:
        if u not in M['units']: continue
        up = LIFT * max(0, min(1, l / 2, (long - l) / 2)); blit(unit(u, 0 if way == 'x' else 2), *((l, c) if way == 'x' else (c, l)), up)
    for n, k in names: blit(pic('%s_%s_%s_front' % (kind, way, n)), *((k + foot[0], foot[1]) if way == 'x' else (foot[0], k + foot[1])))
    return o.convert('RGB')
L = [scene_(k, w) for k in ('stone', 'wood') if k + '_x_mid' in E for w in 'xy']; w, h = L[0].size; T = Image.new('RGB', (2 * w, h * (len(L) // 2)))
for i, im in enumerate(L): T.paste(im, (i % 2 * w, i // 2 * h))
T.resize((T.width * Z, T.height * Z), 0).save(OUT_, quality=92); print(T.size)
