"""Puts the layer of cloths over the picture of its building: python3 tools/blender/cloths_pack.py <folder> <out.png> name...     writes <folder>/<name>.png and shows old beside new, red and blue, and at half size"""
import sys, os, json, numpy as np
from PIL import Image
D, OUT_, L = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]; BLD = os.path.join(D, '..', 'bld'); M = json.load(open(os.path.join(BLD, 'manifest.json')))['buildings']; sys.argv = ['x', D, 'x']
from core import crisp, unpink, sprite, palette_of, team_of, save_png
def side(im, col):
    a = np.array(im.convert('RGBA')).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; t = team_of(a[..., :3]) & (a[..., 3] > 200); m = np.maximum(r, b); q = (g / np.maximum(m, 1))[..., None]; a[..., :3] = np.where(t[..., None], (np.array(col) * (1 - q) + 255 * q) * np.minimum(1, m / 255 * 1.12)[..., None], a[..., :3]); return Image.fromarray(a.astype(np.uint8))
share = lambda im: (lambda a: 100 * (team_of(a[..., :3].astype(float)) & (a[..., 3] > 200)).sum() / (a[..., 3] > 200).sum())(np.asarray(im))
def make(n, kind=''):
    e = M[n]; z = np.load(os.path.join(D, n + kind + '.npz')); rgb, s = crisp(z['rgb'].astype(np.float32), z['cov']); pic = Image.open(os.path.join(BLD, e['file'])).convert('RGBA'); b = np.asarray(pic)[..., 3] > 200
    X, Y = int(z['at'][0] - e['ax']), int(z['at'][1] - e['ay']); h, w = e['h'], e['w']; cut = lambda a: np.pad(a, [(60, 60), (60, 60)] + [(0, 0)] * (a.ndim - 2))[Y + 60:Y + 60 + h, X + 60:X + 60 + w]; body = cut(z['body'] > .5); pt = np.zeros(z['body'].shape, bool); q = z['part'] if 'part' in z else (0, 9999, 0, 9999); pt[q[2] + 3:q[3] - 3, q[0] + 3:q[1] - 3] = True; pt = cut(pt); fit_ = (body & b & pt).sum() / ((body | b) & pt).sum()
    lost = int(s.sum() - cut(s).sum()); rgb, s, sh = cut(unpink(rgb)), cut(s), cut(z['sh']); im = np.array(sprite(rgb, s, np.zeros(s.shape), palette_of([(rgb, s)], 32))); q = np.asarray(Image.fromarray((np.clip(sh, 0, 1) * 255).astype(np.uint8)).resize((w // 2, h // 2), Image.BOX).resize((w, h), Image.BILINEAR)) / 255.
    al = np.where((q > .10) & ~s & b, np.round(np.minimum(q * 1.15, .62) * 8) / 8 * 255, 0).astype(np.uint8); m = al > 0; im[m] = np.stack([np.full(al.shape, v, np.uint8) for v in (22, 14, 16)] + [al], -1)[m]; lay = Image.fromarray(im); save_png(lay, os.path.join(D, n + kind + '.png'))
    if not kind: v = im.copy(); c = im[..., 3] == 255; v[c, :3] = (im[c, :3] * np.array((.66, .66, .70))).astype(np.uint8); save_png(Image.fromarray(v), os.path.join(D, n + '_wet.png'))      # soaked: the cloth is darker
    new = pic.copy(); new.alpha_composite(lay); print('%-14s fits %.3f  colour %.1f -> %.1f %%  cloth outside the picture %d' % (n + kind, fit_, share(pic), share(new), lost), flush=True); return pic, new
if __name__ == '__main__':
    R = [(n, *make(n.replace('_torn', ''), '_torn' if '_torn' in n else '')) for n in L if n != '-']; RED, BLUE = (200, 55, 45), (52, 92, 190); rows = []
    for n, old, new in R:
        c = [side(old, RED), side(new, RED), side(old, BLUE), side(new, BLUE)]; c += [v.resize((v.width // 2, v.height // 2), Image.BOX) for v in c]; W = sum(v.width + 14 for v in c); r = Image.new('RGBA', (W, old.height + 12), (104, 132, 62, 255)); x = 8
        for v in c: r.alpha_composite(v, (x, r.height - v.height - 4)); x += v.width + 14
        rows.append(r)
    T = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), (104, 132, 62)); y = 0
    for r in rows: T.paste(r.convert('RGB'), (0, y)); y += r.height
    T.save(OUT_, quality=92); print(T.size)
