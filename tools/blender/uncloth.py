"""Takes the banner's glow off the masonry. Light thrown back from the cloth makes shaded bricks beside it purple, and the game would
paint them in the player's colour. Keeps the cloth itself and what lies within a few pixels of it; other purple becomes brick or stone of the
same brightness.   python3 tools/blender/uncloth.py malik0 malik1 ...   (whole pictures, damage and falls of these)"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sprites', '')


def clean(a):
    c = a[..., :3].astype(float); r, g, b = c[..., 0], c[..., 1], c[..., 2]; m = np.maximum(r, b); solid = a[..., 3] > 200
    team = solid & (m > 20) & (g < m * .62) & (abs(r - b) < m * .45); pure = solid & (m > 95) & (g < m * .2) & (abs(r - b) < m * .3)
    lab, n = nd.label(pure, np.ones((3, 3))); big = np.bincount(lab.ravel()) >= 40; big[0] = False; cloth = nd.binary_dilation(big[lab], np.ones((3, 3)), iterations=2)
    return team & ~cloth, team & cloth


if __name__ == '__main__':
    M = json.load(open(D + 'manifest.json'))
    for k in sys.argv[1:]:
        for g in ('buildings', 'hurts', 'falls'):
            if k not in M[g]: continue
            f = D + M[g][k]['file']; im = Image.open(f); assert im.mode == 'P', f; a = np.array(im.convert('RGBA')); q = np.array(im); bad, cloth = clean(a)
            # the picture keeps its colours: each purple pixel takes the nearest one that is in it already and is not purple itself
            u, at = np.unique(q[a[..., 3] > 200], return_index=True); pal = a[a[..., 3] > 200][at][:, :3].astype(float); r, gr, b = pal.T; m = np.maximum(r, b); ok = ~((m > 20) & (gr < m * .62) & (abs(r - b) < m * .45)); u, pal = u[ok], pal[ok]
            for i in np.unique(q[bad]):
                w = bad & (q == i); v = a[w][0, :3].astype(float).max(); q[w] = u[np.argmin(np.abs(pal - v * np.array([.98, .56, .45])).sum(1))]
            o = Image.fromarray(q, 'P'); o.putpalette(im.getpalette('RGB')); t = im.info.get('transparency'); o.save(f, optimize=True, **({'transparency': t} if t is not None else {})); print(g, k, 'taken off', int(bad.sum()), 'cloth', int(cloth.sum()))
