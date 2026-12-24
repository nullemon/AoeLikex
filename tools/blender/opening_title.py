"""The name of the game cut in stone: the end of the intro. The wall is one field of heights, worked out like a mason would cut it, then lit as a real mesh.

    python3 tools/blender/opening_title.py <castdir> march      the procession of hall.py as heights, kept in <castdir>/march.npz (once)
The picture itself: python3 tools/blender/opening.py <outdir> title
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import numpy as np, math
from scipy import ndimage as nd


def march(path):
    """Runs the carving of the great frieze, but keeps its heights instead of a picture."""
    import hall
    def keep(s, name, *a, **k): np.savez_compressed(os.path.join(path, 'march.npz'), H=s.H.astype(np.float16), C=s.C.astype(np.float16)); print('kept', s.H.shape); raise SystemExit
    hall.Slab.render = keep; hall.dress = lambda s, *a, **k: None; hall.procession(2)


def soft(g, shape, f): a = nd.gaussian_filter(g.standard_normal(shape), f, mode='wrap'); return a / a.std()


def wall(cast, w=2200, h=1238, words='Age of India', wide=1790, k=1.):
    """Heights (in units of the grid) and colours of the carved wall, w by h; k: samples per unit."""
    import letters
    from core import lin
    from shapely import affinity, contains_xy
    g = np.random.default_rng(8); W, H = int(w * k), int(h * k); yy, xx = np.mgrid[0:H, 0:W] / k; S = (H, W)
    n1, n2, n3, n4 = soft(g, S, 1.2 * k), soft(g, S, 5 * k), soft(g, S, 22 * k), soft(g, S, 90 * k); wob = 2.5 * n3
    Z = np.zeros(S); part = np.zeros(S, np.uint8)         # part: 1 letters, 2 frieze, 3 frame
    # sunk panel for the name, in a moulded frame
    def panel_(x0, y0, x1, y1): return np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy))
    p = panel_(70, 236, w - 70, 744); Z = np.where(p > 0, -34 * np.clip(p / 10, 0, 1) ** .6, Z); mould = (p < 0) & (p > -44); t = np.clip(-p / 44, 0, 1); Z = np.where(mould, 13 * np.sin(math.pi * np.clip(t * 1.6, 0, 1)) ** .7 + 7 * (np.abs(t - .82) < .13), Z); part[mould] = 3
    bead = mould & (np.abs(t - .82) < .13); u = np.where((yy > 236) & (yy < 744), yy, xx); Z = np.where(bead, 3 + 9 * np.sqrt(np.clip(1 - ((u % 18) / 9 - 1) ** 2 - ((t - .82) / .13) ** 2, 0, 1)), Z)
    # the letters: raised, their two faces meeting in a ridge
    L = letters.lay(words, 300, 16); b = [q.bounds for _, q in L]; x0, y0, x1, y1 = min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b); s = wide / (x1 - x0); base = 490 + (y1 - y0) * s / 2; M = np.zeros(S, bool)
    for i, (ch, q) in enumerate(L):
        q = affinity.translate(affinity.scale(q, s, -s, origin=(0, 0)), w / 2 - wide / 2 - x0 * s, base + y0 * s).buffer(4.0, join_style=2, mitre_limit=3); a = [int(max(0, v * k)) for v in (q.bounds[0] - 2, q.bounds[1] - 2, q.bounds[2] + 3, q.bounds[3] + 3)]; c = (slice(a[1], a[3]), slice(a[0], a[2])); M[c] |= contains_xy(q, xx[c], yy[c])
    d = nd.distance_transform_edt(M) / k; near = nd.distance_transform_edt(~M) / k; Z = np.where(M, -34 + 24 + 30 * np.clip(d / 26, 0, 1) ** .92, Z - 6 * np.exp(-(near / 7) ** 2) * (p > 0)); part[M] = 1
    # the frieze below, the rope of lotus above it is part of it
    f = np.load(os.path.join(cast, 'march.npz')); fh, fc = f['H'].astype(np.float32), f['C'].astype(np.float32); z = k / 2; fh = nd.zoom(fh, (z * 1.0, z), order=1); fc = nd.zoom(fc, (z, z, 1), order=1); y0 = int(838 * k); r = min(H - y0, fh.shape[0]); c = min(W, fh.shape[1]); Z[y0:y0 + r, :c] = fh[:r, :c] * 1.15 - 6; part[y0:y0 + r, :c] = 2; q = panel_(-50, 838, w + 50, 838 + 288); band = (yy > 800) & (yy < 838) | (yy > 1126) & (yy < 1160); v = np.where(yy < 1000, (yy - 800) / 38, (yy - 1126) / 34); Z = np.where(band, 14 * np.sin(math.pi * np.clip(v, 0, 1)) ** .6, Z); part[band] = 3
    # a row of lotus petals along the very top
    n = 25; py = (yy - 84) / 96; u = ((xx / w * n) % 1 - .5) * 2; pet = (py > 0) & (py < 1) & (np.abs(u) < .94 * np.sqrt(np.clip(1 - np.clip((py - .35) / .65, 0, 1) ** 2, 0, 1))); e = nd.distance_transform_edt(pet) / k; Z = np.where(pet, 16 * np.sqrt(1 - (1 - np.clip(e / 13, 0, 1)) ** 2) - 7 * np.exp(-((np.abs(u) - .52 * np.sqrt(np.clip(1 - np.clip((py - .2) / .6, 0, 1) ** 2, 0, 1))) / .05) ** 2) * (py < .82), Z); part[pet] = 3; Z = np.where((yy > 60) & (yy < 84), 12 * np.sin(math.pi * (yy - 60) / 24) ** .5, Z)
    # stones, cracks, centuries
    jx = np.minimum(np.abs(xx - 742 + wob * .6), np.abs(xx - 1486 + wob * .6)); jy = np.abs(yy - 786 + wob * .3); joint = np.minimum(np.where(yy < 786, jx, np.minimum(np.abs(xx - 380 + wob * .6), np.minimum(np.abs(xx - 1120 + wob * .5), np.abs(xx - 1850 + wob * .5)))), jy); Z -= 9 * np.exp(-(joint / 2.0) ** 2) + 3 * np.exp(-(joint / 7) ** 2)
    ridge = np.abs(soft(g, S, 60 * k) + .35 * soft(g, S, 14 * k) + .10 * n2); crack = np.exp(-(ridge / .016) ** 2) * np.clip(n4 * 1.2 - .2, 0, 1); Z -= 9 * crack
    hard = Z - nd.gaussian_filter(Z, 6 * k); worn = np.clip(hard / 9, 0, 1) * np.clip(.35 + .5 * n2 + .4 * n3, 0, 1.4); Z -= 3.2 * worn; pit = np.clip(n1 * .6 + n2 * .5 - 1.55, 0, 1); Z -= 3.0 * pit * np.where(part == 1, .5, 1); Z += .28 * n1 + .55 * n2 * np.where(part == 1, .5, 1) + 1.1 * n3
    lost = np.clip((soft(g, S, 34 * k) + .4 * n2 - 2.15) * 3, 0, 1) * (part != 1); Z = Z * (1 - lost) + (nd.gaussian_filter(Z, 12 * k) - 7 + 2.4 * n2) * lost      # pieces broken away, never out of a letter
    # colour: warm sandstone, dark in the hollows, pale on the edges, gold left on the letters, red in the ground behind them
    C = lambda c: np.array(lin(c)); hollow = np.clip((nd.gaussian_filter(Z, 7 * k) - Z) / 9, 0, 1)[..., None]; high = np.clip((Z - nd.gaussian_filter(Z, 4 * k)) / 5, 0, 1)[..., None]; mx = np.clip(.5 + .28 * n4 + .18 * n3, 0, 1)[..., None]; col = C('#cfa878') * mx + C('#a98058') * (1 - mx); col = col * (1 + .07 * n1 + .06 * n2)[..., None]
    ground = ((p > 6) & ~M)[..., None]; left = np.clip(.72 + .35 * n3 + .25 * n2, 0, 1)[..., None]; col = np.where(ground, col * (1 - .78 * left) + C('#5a1a14') * .78 * left, col); gold = np.clip((.95 + .30 * n3 + .22 * n2 - 1.1 * high[..., 0] * (n2 > .3)) * 1.6, 0, 1)[..., None] * M[..., None]; col = col * (1 - gold) + C('#eeb84a') * gold
    red = (part == 2)[..., None] * np.clip(fc_pad(fc, y0, S)[..., :1] * (.45 + .4 * n2[..., None]), 0, .7); col = col * (1 - red) + C('#7a2416') * red; col = col * (1 - .62 * hollow) + C('#2a180c') * .62 * hollow * .6; col = col * (1 + .45 * high); col = col * (1 - .8 * crack[..., None]); drip = np.clip(soft(g, (1, W), 6 * k)[0] * .6 + .1, 0, 1)[None, :] * np.exp(-np.clip(yy - 190, 0, None) / 160) * (yy > 180) * (part != 1); col = col * (1 - .35 * drip[..., None])
    moss = np.clip((nd.gaussian_filter(np.where(yy > 1126, 1., 0.), 10 * k) + .25 * n3 + .2 * n2 - .55) * 2, 0, 1)[..., None] * .7; col = col * (1 - moss) + C('#3f4a1e') * moss
    return Z, np.clip(col, .002, 1), gold[..., 0], M


def fc_pad(fc, y0, S):
    a = np.zeros((*S, fc.shape[2]), np.float32); r = min(S[0] - y0, fc.shape[0]); c = min(S[1], fc.shape[1]); a[y0:y0 + r, :c] = fc[:r, :c]; return a


if __name__ == '__main__' and sys.argv[2] == 'march': march(sys.argv[1])
