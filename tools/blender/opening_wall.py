"""The name of the game as a carved wall: the end of the intro. Cut on the bench of carve.py, in the red sandstone and cream of the friezes.

    K=4 python3 tools/blender/opening_wall.py <out.png>        a quick look without Blender
The film: opening_film.py draw <out> title 0-119

From both sides a march comes to the gate of a town: elephants, riders, drummers, bearers of fruit and water. No gods, no signs of worship.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
from frieze import *
import carve as CV

W, H = 800, 450           # px of the bench; the picture shows a little less than all of it
FOOT = 269                # the frieze begins here


def letters_(w, words='Age of India', wide=582, mid=156.):
    """The large letters: raised, two faces meeting in a ridge along the middle of every stroke, a groove all round, a thin red line inside the edge."""
    keep = sys.argv; sys.argv = ['', '/tmp', '-']; import letters; sys.argv = keep          # letters.py looks at the command line
    from shapely import affinity, contains_xy
    K = CV.K; L = letters.lay(words, 300, 16); b = [q.bounds for _, q in L]; x0, y0, x1, y1 = min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b); s = wide / (x1 - x0); base = mid + (y1 - y0) * s / 2
    for ch, q in L:
        q = affinity.translate(affinity.scale(q, s, -s, origin=(0, 0)), W / 2 - wide / 2 - x0 * s, base + y0 * s).buffer(1.1, join_style=2, mitre_limit=3); a = [int(v * K) for v in (q.bounds[0] - 9, q.bounds[1] - 9, q.bounds[2] + 9, q.bounds[3] + 9)]; c = (slice(max(a[1], 0), a[3]), slice(max(a[0], 0), a[2])); yy, xx = np.mgrid[c] / K
        m = contains_xy(q, xx, yy); d = nd.distance_transform_edt(m).astype(np.float32) / K; e, g = ring(m, 3.4, .5, 1.3); sub = w.H[c]; w.P[c][g] = INK; sub[g] = np.minimum(sub[g], -12 - 3 * np.clip(1 - e[g] / 3.4, 0, 1))
        z = 5.5 + 4.2 * np.clip(d / 1.5, 0, 1) ** .6 + .82 * np.clip(d - 3.4, 0, 9); z = z - 1.2 * np.exp(-((d - 3.0) / .55) ** 2); sub[m] = z[m]; w.P[c][m] = PALE; w.P[c][m & (np.abs(d - 3.0) < .62)] = COL; w.M[c] |= m
    return x0, base


def band(w, y, h, up=1):
    """A bar of red stone with lozenges and beads, between two thin cream mouldings."""
    c = Cut(W, H, 0, 0, 1.); c.A = np.array([[1, 0, 0], [0, 1, 0.]]); r = lambda a, b: c.shape(('raw', [(-10, a), (W + 20, a), (W + 20, b), (-10, b)])); c.z = 2; b = c.lay(r(y, y + h), COL, 2.4, 1.8, ink=1); c.z = 4; c.lay(r(y - 3.2, y - .4), PALE, 2.2, 1.6); c.lay(r(y + h + .4, y + h + 3.2), PALE, 2.2, 1.6); n = int(W / 14); u = W / n; m = y + h / 2; q = h * .34
    for i in range(n + 1): x = (i + .5) * u; c.on(c.shape(('raw', [(x - q * 1.5, m), (x, m - q), (x + q * 1.5, m), (x, m + q)])), PALE, b, 1.8, 1.5, .8); c.on(c.shape(('disc', x + u / 2, m, 1.7)), PALE, b, 1.6, 1.5, .6)
    put(w, c, 0, 0, 0, 1.8, 3)


def frieze_():
    f = bare(W, 144); mid = W / 2; o = mid - 360; B = lambda n, x, dy=-3, k=.98, **kw: stand(f, n, x, dy, -7, k, 1.8, back=True, **kw); T = lambda n, x, k=1., **kw: stand(f, n, x, -4, -6, k, 2., **kw)
    for n, x, k in (('tree1', 268, .92), ('palm', 222, 1.), ('tree0', 128, 1.), ('tree1', 30, .96), ('tree0', 455, .92), ('palm', 502, 1.), ('tree1', 594, 1.), ('tree0', 694, .96)): T(n, o + x, k)
    ground(f, W, 144, GY); garland(f, W); B('spear', o + 236, seed=1); B('archer', o + 172, seed=2); B('swords', o + 72, 0, .78, seed=1); B('spear', o + 486, seed=2, flip=True); B('swords', o + 552, 0, .78, seed=0, flip=True); B('archer', o + 648, seed=1, flip=True)
    stand(f, 'gate', mid, -1, -2); L = lambda n, x, dy=0, z=0, k=1., **kw: stand(f, n, o + x, dy, z, k, **kw); R_ = lambda n, x, dy=0, z=0, k=1., **kw: stand(f, n, W - o - x, dy, z, k, flip=True, **kw)
    L('bearer', 276, 1, seed=0); L('drummer', 238, 1); L('lance', 172, 1); L('war', 78, 0); L('horn', 30, 2, 0, 1.02, seed=0); L('standard', -16, 0)
    R_('bearer', 276, 2, 0, .97, seed=1); R_('cymbals', 238, 2); R_('banner', 172, -1, -1); R_('royal', 78, 0); R_('shield', 28, 2, seed=0); R_('flute', -14, 2); return f


def wall():
    w = bare(W, H); K = CV.K; xx = np.arange(w.nx)[None] / K; yy = np.arange(w.ny)[:, None] / K; w.H[:] = -9 + .5 * np.sin(xx / 47) + .4 * np.sin(yy / 31 + xx / 83)
    band(w, 30, 13); g = bare(W, 60); garland(g, W, 60.); q = slice(int(48 * K), int(108 * K)); m = g.M[:int(60 * K)] | (g.P[:int(60 * K)] == INK); w.H[q][m] = g.H[:int(60 * K)][m]; w.P[q][m] = g.P[:int(60 * K)][m]; w.M[q] |= g.M[:int(60 * K)]
    letters_(w)
    for sx in (-1, 1):          # a lotus at each end of the name
        c = Cut(80, 80, 40, 40, 1.); c.lay(c.shape(('disc', 0, 0, 23)), COL, 3, 3); c.dots([(20.2 * math.cos(a), 20.2 * math.sin(a)) for a in np.linspace(0, 6.283, 24, endpoint=False)], 1.25, 3.4, PALE, closed=True, ink=.6); c.flower(0, 0, 17.5, 8, PALE, COL, ink=.9); put(w, c, W / 2 + sx * 328, 159, -2)
    band(w, FOOT - 19, 13); f = frieze_(); y = int(FOOT * K); w.H[y:y + f.ny], w.P[y:y + f.ny], w.M[y:y + f.ny] = f.H, f.P, f.M; r = w.ny - y - f.ny
    if r > 0: w.H[-r:], w.P[-r:] = -4, GROUND_
    band(w, FOOT + 149, 13); return w


def heights():
    """Metres (the wall is 8 m wide) and linear colours, ready for the light."""
    CV.STONE[4] = ('#7d2c1a', '#33120b') + CV.STONE[4][2:]          # the ground a livelier red than on the panels, so that the name stands out on a small screen
    w = wall(); g = CV.weather(w.H); c = CV.colours(np.clip(w.H, -22, 60), w.P, 4).astype(np.float32); return g.astype(np.float32) / 100, c


if __name__ == '__main__': w = wall(); Image.fromarray(CV.preview(w.H, w.P, 4)).resize((1920, 1080), Image.LANCZOS).save(sys.argv[1])
