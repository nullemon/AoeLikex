"""The game's name and headings, carved letter by letter: solid gilt letters whose two faces meet in a ridge along the middle of every stroke, as masons raise them.

    python3 tools/blender/letters.py assets/ui all            every picture
    python3 tools/blender/letters.py <outdir> title           one of them (see WORDS at the end)

The letters are those of glyphs_title.py. Each is modelled on its own: its outline is cut from the board, the edge is bevelled with
single chisel strokes, a channel is sunk along the middle of the strokes and painted, and the gilding is rubbed through on the high edges.
Pictures hold 2 pixels per screen pixel, like the rest of the panel.
"""
from panel import *
from panel import OUT, WHAT
from scipy import ndimage as nd
from shapely.geometry import Point
from shapely import affinity, contains_xy
import glyphs_title

GOLD, GOLD_D, BOLE, MADDER, INDIGO, WOODY = '#b57a2c', '#8a551c', '#6a2213', '#611a13', '#1b3355', '#432612'
C = lambda h: np.array(lin(h))
STEP = .5                                    # the carving is worked out on a grid this fine, in picture pixels


def smooth(g, shape, f):
    a = nd.gaussian_filter(g.standard_normal(shape), f, mode='wrap'); return a / a.std()


def carve(p, q, seed, deep=9., bev=5., rim=3.4, paint=None, sink=3., gold=GOLD, wear=1., tilt=(0, 0), spread=0., bead=0, nicks=.035, ridge=0):
    """One letter. q: its outline in picture pixels. bev: width of the chiselled edge, rim: flat gold beside the channel, paint: colour of the channel."""
    g = np.random.default_rng(seed); q = q.buffer(spread, join_style=2, mitre_limit=3); x0, y0, x1, y1 = q.bounds; x0 -= 2; y0 -= 2; w, h = int((x1 - x0 + 2) / STEP) + 1, int((y1 - y0 + 2) / STEP) + 1
    xx, yy = np.meshgrid(x0 + np.arange(w) * STEP, y0 + np.arange(h) * STEP); m = contains_xy(q, xx, yy); d = nd.gaussian_filter(nd.distance_transform_edt(m), 1.3) * STEP
    n1, n2, n3 = smooth(g, m.shape, 5), smooth(g, m.shape, 1.6), smooth(g, m.shape, 14)
    # chisel strokes: the edge is cut in short flats, each a little deeper or shallower than its neighbour
    pts = g.uniform((0, 0), (h, w), (max(6, int(w * h * STEP * STEP / 170)), 2)); grid = np.full(m.shape, 0); grid[pts[:, 0].astype(int), pts[:, 1].astype(int)] = np.arange(1, len(pts) + 1)
    near = nd.distance_transform_edt(grid == 0, return_distances=False, return_indices=True); cell = grid[near[0], near[1]]; cut = g.uniform(-1, 1, len(pts) + 1)[cell]; nick = g.uniform(0, 1, len(pts) + 1)[cell]
    cut = cut * (1 - .8 * ridge); b = bev * (1 + .16 * cut); z = deep * np.clip(d / b, 0, 1) ** (1 if ridge else .9); top = d >= b
    z += np.where(top, (.35 * np.clip((d - b) / 3, 0, 1) + .07 * n2 + .28 * n1 * (d < b + rim) + .10 * n1), .12 * n2 * np.clip(d / 2, 0, 1))
    col = np.ones((*m.shape, 3)) * C(gold); col *= (1 + .09 * n1 + .05 * n2)[..., None]; col = np.where((~top)[..., None], col * (.86 + .10 * cut)[..., None], col); kind = np.zeros(m.shape, int)
    if paint:
        e = d - b - rim; ch = e > 0; s = np.clip(e / 1.3, 0, 1); z -= sink * s * ch; z += .5 * ch * np.clip(e / 4, 0, 1)
        col = np.where((e > .5)[..., None], C(paint) * (1 + .09 * n1 + .03 * n2 - .10 * n3)[..., None], col); kind[e > .5] = 1
        chip = (e > .5) & (n1 + .3 * n2 > 2.75 / wear); col = np.where(chip[..., None], C('#8a5f3c'), col)
    # wear: gilding gone from the outer edge and in patches, the red clay under it showing, then the wood
    edge = np.exp(-((d - b) / 1.1) ** 2) + .55 * np.exp(-(d / 1.2) ** 2); rub = edge * (.9 + .5 * n3) + .5 * n2 * edge + np.where(top, .28 * n1 + .22 * n3, .15 * n1)
    a = np.clip((rub - 1.15 / wear) * 3, 0, 1) * (kind == 0); col = col * (1 - .75 * a[..., None]) + C(BOLE) * .75 * a[..., None]
    bare = (rub > 2.0 / wear) & (kind == 0); col = np.where(bare[..., None], C(WOODY), col)
    gone = (nick > 1 - nicks * wear) & (d < b * .8); z -= gone * 1.6; col = np.where(gone[..., None], C(WOODY) * 1.2, col)
    z += tilt[0] * (xx - (x0 + x1) / 2) + tilt[1] * (yy - (y0 + y1) / 2); idx = np.full(m.shape, -1); idx[m] = np.arange(m.sum())
    v = np.stack([xx[m], yy[m], z[m]], 1); c = np.clip(col[m], .002, 1); out = {0: [], 1: []}
    full = m[:-1, :-1] & m[1:, :-1] & m[1:, 1:] & m[:-1, 1:]; j, i = np.nonzero(full)
    F = np.stack([idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], idx[j + 1, i]], 1); K = kind[j, i]
    for k, mt in ((0, mat('#ffffff', .46, .4, vcol=True)), (1, mat('#ffffff', .42, 0, vcol=True))):
        if (K == k).any():
            f = F[K == k]; use, inv = np.unique(f, return_inverse=True); o = mesh(v[use].tolist(), inv.reshape(f.shape).tolist(), mt, p, cols=c[use].tolist())
    if bead:                                                             # a row of gilt beads along the middle of the channel
        t = nd.gaussian_filter(d, 2); mid = (t >= nd.maximum_filter(t, 11) - .03) & (d > b + rim + 1.6); js, is_ = np.nonzero(mid); order = np.lexsort((is_, -js)); done = []
        for o in order:
            X, Y = xx[js[o], is_[o]], yy[js[o], is_[o]]
            if all((X - a) ** 2 + (Y - c) ** 2 > bead ** 2 for a, c in done): done.append((X, Y)); ball(2.1, mat(GOLD, .3, .45), p, (X, Y, z[js[o], is_[o]] + .3), (1, 1, .9), seg=10)
    for r in [q] if q.geom_type == 'Polygon' else q.geoms:               # the sides, down to the board
        for ring in [r.exterior, *r.interiors]:
            c_ = np.array(ring.segmentize(3).coords); n = len(c_); V_ = [(x, y, zz) for zz in (-7, 1.2) for x, y in c_]; mesh(V_, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], mat('#5a3012', .7, 0, .3, .15), p, smooth=False)


def boss(p, x, y, r, seed, paint=MADDER):
    """The dot of the i: a lotus-headed nail, as on doors and chests."""
    g = random.Random(seed); m = mat(GOLD, .32, .45, .18, .3); dk = mat(GOLD_D, .4, .4, .2, .3)
    rod((x, y, -7), (x, y, 1.5), r * .94, dk, p, seg=22)
    for k in range(8): leaf(p, (x, y), 45 * k + 22.5, r * 1.04, r * .80, dk, r * .2, 1.5)
    for k in range(8): leaf(p, (x, y), 45 * k + g.uniform(-3, 3), r * .95, r * .62, m, r * .30, 2.6)
    ball(r * .34, mat(paint, .3), p, (x, y, 3.2 + r * .22), (1, 1, .75)); tube(ringpts(r * .36, r * .36, 3 + r * .22, n=18, cx=x, cy=y), r * .07, m, p, 6, True)


FONT = None


def lay(text, size, track=0.):
    """Places of the letters on a line: (character, outline in picture pixels)."""
    global FONT; FONT = FONT or glyphs_title.design(); _, chars, sh, kern = FONT; x, out, last = 0., [], None; k = size / 1000
    for ch in text:
        if ch == ' ': x += 220 + track; last = None; continue
        n = chars[ch]; q, dx, adv = sh[n]; x += kern.get((last, n), 0); out.append((ch, affinity.scale(affinity.translate(q, x + dx, 0), k, k, origin=(0, 0)))); x += adv + track; last = n
    return out


def word(name, text, size, paint=None, colours=96, two=None, lotus=True, track=6, spread=None, **kw):
    L = lay(text, size, track); b = [q.bounds for _, q in L]; M = 10; x0, y0, x1, y1 = min(q[0] for q in b) - M, min(q[1] for q in b) - M, max(q[2] for q in b) + M, max(q[3] for q in b) + M
    W, H = int(math.ceil((x1 - x0) / 2)) * 2, int(math.ceil((y1 - y0) / 2)) * 2; stage(W, H); p = board(W, H); g = random.Random(name); s = size / 1000
    for i, (ch, q) in enumerate(L):
        q = affinity.translate(q, -x0, -y0); q = affinity.rotate(q, g.uniform(-.5, .5)); pc = two[i % len(two)] if two else paint
        if ch == 'i' and lotus:
            parts = sorted(q.geoms, key=lambda r: r.centroid.y); d = parts[-1]; q = parts[0]; boss(p, d.centroid.x, d.centroid.y + 4 * s, (d.bounds[2] - d.bounds[0]) * .66, i, INDIGO if pc == MADDER else MADDER)
        carve(p, q, i * 7 + len(name), tilt=(g.uniform(-.012, .012), g.uniform(-.008, .008)), paint=pc, spread=size * .012 if spread is None else spread, **kw)
    return picture(name, W, H, colours, shadow=True)


GILT = dict(deep=13, bev=17, wear=.55, nicks=0, gold='#e2a53e', ridge=1)
WORDS = {
    'title': lambda: word('title', 'Legends of India', 300, None, 128, lotus=False, track=16, **{**GILT, 'spread': 4.5, 'deep': 17, 'bev': 24}),
    'maker': lambda: word('maker', 'Kang Way Games', 190, None, 128, lotus=False, track=14, **{**GILT, 'spread': 3}),   # who makes the game: stands on the hanging of the start screen
    'gameby': lambda: word('gameby', 'A Game by Kang Way', 150, None, 128, lotus=False, track=14, **{**GILT, 'spread': 2.4}),   # for the opening film
    't_victory': lambda: word('t_victory', 'Victory', 220, None, 96, lotus=False, track=10, **{**GILT, 'spread': 3}),
    't_defeat': lambda: word('t_defeat', 'Defeat', 220, None, 80, lotus=False, track=10, **{**GILT, 'spread': 3, 'gold': '#9c9486', 'wear': 1.0}),
    't_paused': lambda: word('t_paused', 'Paused', 150, None, 64, lotus=False, **GILT),
}
for i, t in enumerate(('Gram Age', 'Nagar Age', 'Kila Age', 'Shahi Age')): WORDS['t_age%d' % (i + 1)] = lambda i=i, t=t: word('t_age%d' % (i + 1), t, 120, None, 64, lotus=False, track=8, **GILT)


def stand(n, reach):
    """Lets a word stand off its slab: a long soft shadow down to the right and a tight one at the foot, with room round it so that the middle the eye sees is the picture's middle (small letters weigh low)."""
    from PIL import Image
    f = os.path.join(OUT, n + '.png'); a = np.array(Image.open(f).convert('RGBA')).astype(float); al = a[..., 3] / 255; solid = al * (a[..., :3].max(-1) > 60); ys, xs = np.nonzero(solid > .5); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    mid = .72 * (y0 + y1) / 2 + .28 * (solid.sum(1) * np.arange(len(solid))).sum() / solid.sum(); p = reach * 2; h, w = int(2 * (max(mid - y0, y1 - mid) + p)), int(x1 - x0 + 2 * p); ox, oy = int(p - x0), int(h / 2 - mid)
    big, base, far = np.zeros((h, w, 4)), np.zeros((h, w)), np.zeros((h, w)); sy, sx, Y, X = max(0, -oy), max(0, -ox), max(0, oy), max(0, ox); q = a[sy:sy + min(len(a) - sy, h - Y), sx:sx + min(a.shape[1] - sx, w - X)]
    here = (slice(Y, Y + q.shape[0]), slice(X, X + q.shape[1])); big[here] = q; base[here] = q[..., 3] / 255 * (q[..., :3].max(-1) > 60)
    for i in range(1, reach + 1): far = np.maximum(far, nd.shift(base, (i, i * .62), order=1) * (1 - .45 * i / reach))
    sh = np.maximum(nd.gaussian_filter(far, reach * .22) * .85, nd.gaussian_filter(nd.grey_dilation(base, 3), 1.2) * .8); A = big[..., 3] / 255; out = A + sh * (1 - A)
    rgb = (big[..., :3] * A[..., None] + np.array([14, 7, 4]) * (sh * (1 - A))[..., None]) / np.maximum(out, 1e-6)[..., None]
    Image.fromarray(np.dstack([rgb, out * 255]).clip(0, 255).astype(np.uint8)).quantize(192, method=Image.FASTOCTREE).save(f, optimize=True)


def digits():
    """Numbers for the counters: a strip of equal cells, 0 to 9, then / and :. A cell also holds the shadow, so step on by `step`, not by the cell. Shapes from the bold reading face, which hold at 14 px."""
    import glyphs_text as gt
    glyphs, chars = gt.make(gt.Text, gt.letters(), 1); cw, ch, k = 30, 40, 40 / 1000; order = '0123456789/:'; W, H = cw * len(order), ch; stage(W, H); p = board(W, H)
    for i, c in enumerate(order):
        q = glyphs[chars[c]].shape(); b = q.bounds; q = affinity.scale(affinity.translate(q, -(b[0] + b[2]) / 2, 0), k, k, origin=(0, 0)); carve(p, affinity.translate(q, cw * (i + .5) - 1.5, 7), i, deep=3, bev=2.6, gold='#e6b45c', wear=.4, spread=1.1)
    picture('digits', W, H, 40, shadow=True); json.dump({'order': order, 'w': cw, 'h': ch, 'scale': 2, 'step': 23, 'narrow': {'/': 17, ':': 12}}, open(os.path.join(OUT, 'digits.json'), 'w'))


WORDS['digits'] = digits

if __name__ == '__main__':
    for n in list(WORDS) if WHAT == 'all' else WHAT.split(','):
        WORDS[n]()
        if n in ('title', 't_victory', 't_defeat'): stand(n, 13 if n == 'title' else 10)
