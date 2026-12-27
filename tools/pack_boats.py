#!/usr/bin/env python3
"""Puts the boats under way together for js/startview.js from the pictures of tools/blender/start_march.py (LAYER=sail, LAYER=ferry):
  python3 tools/pack_boats.py <folder of the sail> <folder of the ferry> <near.png,shore.png: what always stands before a boat> [<out, default assets/start>]
A boat glides: its hull has a place in fractions of a point for every moment, the page draws it there and melts one picture into the next. So each picture is laid here with its hull on the same spot of its cell.
Two things of the rendered sail are put right: it was turned about a point at the height of the balcony, 62 m above the water, so that its rocking of 1.4 degrees carried the whole hull to and fro by several
points (we know by how much, take it back, and choose the pictures in which it stands nearly upright); and its bow points up the river while it was led down, so its way is shown from the end to the beginning.
Writes wide_sail*.webp, wide_ferry*.webp, wide_shore.webp and "sail", "ferry", "water" for the wide view in start.json."""
import sys, os, json, math
if __name__ == '__main__' and len(sys.argv) < 4: sys.exit(__doc__)
import numpy as np
from PIL import Image
from scipy import ndimage as ND
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SAIL, FERRY, MASK = sys.argv[1:4]; OUT = sys.argv[4] if len(sys.argv) > 4 else os.path.join(HERE, 'assets', 'start')
W, H, Z, COLS, PER = 1920, 1080, 2, 10, 100      # Z: the cells are kept twice as fine, or a boat between two points would look now sharp, now soft
R, TAU = math.radians, 2 * math.pi; HALF, RISE, RIVER = .70, .40, -62.; SPEED = float(os.environ.get('SPEED', 2.)); STEP = 2.2      # SPEED of the sail in metres a second on the water, a light evening air: so it grows slower to the eye as it goes away. STEP: one picture for about so many points
read = lambda f, name: open(os.path.join(HERE, 'tools', 'blender', f)).read().split(name, 1)[1]


def spline(A, sub):      # as in tools/blender/core.py
    A = np.array(A, float); n = len(A); out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = A[max(i - 1, 0)], A[i], A[i + 1], A[min(i + 2, n - 1)]
        for k in range(sub): t = k / sub; out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return np.array(out + [A[-1]])


C = spline([(560, -60), (330, 110), (170, 235), (25, 315), (-105, 415), (-250, 550), (-440, 720), (-660, 960), (-900, 1330), (-900, 1900), (-700, 2600), (-1300, 3600), (-2500, 5200)], 40)      # COURSE of tools/blender/pavilion.py
T = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); pos = lambda t: np.array([np.interp(t, T, C[:, 0]), np.interp(t, T, C[:, 1])]); near = lambda y: T[np.argmin(np.abs(C[:, 1] - y) + 1e3 * (C[:, 0] > 120))]; T0, T1 = near(660), near(304)
WAY = (T0 - T1) / 8760 * 24      # metres a second at which it was rendered
seen = lambda q: np.array(((.5 + q[0] / q[1] / 2 / HALF) * W, (RISE - (q[2] - 1.75) / q[1] / 2 / HALF * W / H) * H))


def turned(rx, ry, rz):
    c, s = math.cos, math.sin; return np.array(((c(rz), -s(rz), 0), (s(rz), c(rz), 0), (0, 0, 1))) @ np.array(((c(ry), 0, s(ry)), (0, 1, 0), (-s(ry), 0, c(ry)))) @ np.array(((1, 0, 0), (0, c(rx), -s(rx)), (0, s(rx), c(rx))))


def hull(i):
    """Picture i of the sail (every 4th of 8760): where its hull ought to lie, where the wrong turning has put it, how far its mast leans in the picture (points aside for one point up), where the window was laid."""
    us = i * 4 / 8760; t = T0 + (T1 - T0) * us; p = pos(t); d = pos(t + 6) - pos(t - 6); p = p + np.array((d[1], -d[0])) / np.hypot(*d) * (14 + 9 * math.sin(us * 5)); w = TAU * i / 6; a, b = R(1.4) * math.sin(w / 3.7), R(.7) * math.sin(w / 2.9)
    M = turned(a, b, math.atan2(d[1], d[0])); at = lambda h: seen(np.array((*p, .03 * math.sin(w / 2.6))) + M @ np.array((0, 0, RIVER + h))); q, m = at(0), at(8.)
    return seen((*p, RIVER)), q, (m[0] - q[0]) / (q[1] - m[1]), seen((*p, RIVER + 2.2)) - (56, 168 * .42)


def cell(f, spot, box, lean=0.):
    """The picture f with the point spot of it at the middle of a cell of box = left, right, up, down points around that spot, Z times as fine. lean: made upright; what is mirrored in the water leans to the same side."""
    a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32); a[..., 3] *= 1 - ND.gaussian_filter(((a[..., 1] > .88 * a[..., 0]) & (a[..., 1] - a[..., 2] > 22)).astype(np.float32), .5).clip(0, .5) * 2      # leaves of the trees that stand before it do not sail along
    a[..., :3] *= a[..., 3:] / 255; l, r, u, d = box; y, x = np.mgrid[0:(u + d) * Z, 0:(l + r) * Z]; at = ((y + .5) / Z - u + spot[1] - .5, (x + .5) / Z - l + spot[0] - .5 + lean * np.abs((y + .5) / Z - u))
    q = np.clip(np.dstack([ND.map_coordinates(a[..., k], at, order=3, mode='constant') for k in range(4)]), 0, 255); q[..., 3] = np.where(q[..., 3] < 6, 0, q[..., 3]); q[..., :3] = np.where(q[..., 3:] > 0, q[..., :3] / np.maximum(q[..., 3:], 1) * 255, 0); return Image.fromarray(np.clip(q + .5, 0, 255).astype(np.uint8))


def sheets(name, cells, box):
    w, h = (box[0] + box[1]) * Z, (box[2] + box[3]) * Z; out = []
    for s in range(0, len(cells), PER):
        part = cells[s:s + PER]; im = Image.new('RGBA', (w * COLS, h * -(-len(part) // COLS))); [im.paste(c, (i % COLS * w, i // COLS * h)) for i, c in enumerate(part)]; f = 'wide_%s%d.webp' % (name, s // PER); im.save(os.path.join(OUT, f), quality=78, alpha_quality=88, method=6); out.append(f)
    for f in os.listdir(OUT):
        if f.startswith('wide_' + name) and f not in out: os.remove(os.path.join(OUT, f))
    print(name, len(cells), 'pictures', sum(os.path.getsize(os.path.join(OUT, f)) for f in out) // 1024, 'kB'); return dict(sheets=out, cols=COLS, per=PER, cell=[w, h], fine=Z, spot=[box[0], box[2]])


def sail():
    have = [i for i in range(2190) if os.path.exists(os.path.join(SAIL, 'sail_wide-%04d.png' % i))]; q = json.load(open(os.path.join(SAIL, 'sail_wide.json'))); G = {i: hull(i) for i in have}; bad = max(np.abs(G[i][3] - q['at'][i]).max() for i in have); assert bad < .51, ('the way does not fit the pictures', bad)
    a = G[have[-1]][0][0]; cost = lambda i: np.hypot(*(G[i][1] - G[i][0])) + 20 * abs(G[i][2]); K = have[::-1]; X = np.array([G[i][0][0] for i in K]); U = np.array([cost(i) for i in K]); best = np.full(len(K), 1e9); via = np.zeros(len(K), int); best[0] = 0      # from the end of the way to its beginning: bow first
    for n in range(1, len(K)):                             # the upright pictures, 1.4 to 6 points from one to the next: the way through them that costs least
        m = np.nonzero((X[:n] - X[n] >= 1.4) & (X[:n] - X[n] <= 6.))[0]
        if len(m): e = best[m] + (U[n] ** 2 + .3) + .25 * (X[m] - X[n] - STEP) ** 2; via[n] = m[e.argmin()]; best[n] = e.min()
    n = len(K) - 1 - int(np.argmin(best[::-1][:12])); pick = []
    while n: pick.append(K[n]); n = via[n]
    pick = [K[0]] + pick[::-1]
    off = np.array([np.hypot(*(G[i][1] - G[i][0])) for i in pick]); print('sail: hull taken back by %.2f points in the middle, %.2f at most; tenth worst %.2f; lean taken out, at most %.2f degrees' % (np.median(off), off.max(), np.sort(off)[-10], math.degrees(max(abs(G[i][2]) for i in pick))))
    box = (30, 56, 54, 60); cells = [cell(os.path.join(SAIL, 'sail_wide-%04d.png' % i), G[i][1] - q['at'][i], box, G[i][2]) for i in pick]; at = [G[i][0] for i in pick]
    g = lambda i: (lambda us: (lambda t: (lambda p, d: p + np.array((d[1], -d[0])) / np.hypot(*d) * (14 + 9 * math.sin(us * 5)))(pos(t), pos(t + 6) - pos(t - 6)))(T0 + (T1 - T0) * us))(i * 4 / 8760); slip = []
    for i in pick[1:-1]: v = g(i - 3) - g(i + 3); t = T0 + (T1 - T0) * i * 4 / 8760; d = pos(t + 6) - pos(t - 6); slip.append(math.degrees(math.atan2(v[1] * d[0] - v[0] * d[1], v @ d)))      # on the water: between where it goes and where the bow points
    print('sail: %.2f m a second when rendered, shown at %.2f; between bow and way %.1f degrees at most, %.1f in the middle' % (WAY, SPEED, np.abs(slip).max(), np.median(np.abs(slip))))
    return dict(sheets('sail', cells, box), at=[[round(float(v), 2) for v in p] for p in at], t=[round((pick[0] - i) / 6 * WAY / SPEED, 3) for i in pick], wait=[6, 30], first=1, skip=8, fade=7)      # skip: the first seconds lie in the soldiers' dust, which has the colour of the sail: only its rim would be seen


def ferry():
    a, b = 230, 1760; q = json.load(open(os.path.join(FERRY, 'ferry_wide.json'))); at = np.array(q['at'], float)[:b]; c = ND.gaussian_filter1d(at, 3, axis=0)      # the window follows the boat to a whole point: so the middle of the boat is known to a tenth
    even = ND.gaussian_filter1d(at, 48, axis=0, mode='nearest'); even[:, 0] = np.maximum.accumulate(even[:, 0]); ks = list(range(a, b, 2)); box = (26, 26, 16, 16)      # its way without the pushes of the pole
    m = np.array((56, 88 * .42)); ends = []
    for k in ks:                                           # what is left of the pushes is seen at the two ends of the hull, and taken out as well; not where a tree hides one of them
        v = np.asarray(cell(os.path.join(FERRY, 'ferry_wide-%04d.png' % k), c[k] - at[k] + m, box)).astype(float); v = (v[..., 3] / 255 * (v[..., :3].max(2) < 95))[28:46].max(0); g = np.nonzero(v >= .6)[0]
        ends.append(((g[0] - (v[g[0]] - .6) / (v[g[0]] - v[g[0] - 1]) + g[-1] + (v[g[-1]] - .6) / (v[g[-1]] - v[g[-1] + 1])) / 2 / Z) if len(g) > 20 and 0 < g[0] and g[-1] < len(v) - 1 else np.nan)
    ends = np.array(ends); known = ~np.isnan(ends); ends = np.interp(ks, np.array(ks)[known], ends[known]); way = ND.gaussian_filter1d(ND.median_filter(ends, 41, mode='nearest'), 12); e = ends - way; e[abs(e) > 1.2] = 0; c[ks, 0] += e
    cells = [cell(os.path.join(FERRY, 'ferry_wide-%04d.png' % k), c[k] - at[k] + m, box) for k in ks]
    return dict(sheets('ferry', cells, box), at=[[round(float(v), 2) for v in even[k] + m] for k in ks], t=[round((k - a) / 12, 3) for k in ks], wait=[40, 90], first=8, hold=True)


if __name__ == '__main__':
    f = os.path.join(OUT, 'start.json'); plan = json.load(open(f)); w = plan['wide']; w['sail'], w['ferry'] = sail(), ferry(); P = [(q['at'], q['spot'], q['cell']) for q in (w['sail'], w['ferry'])]
    x0 = int(min(p[0] - s[0] for A, s, c in P for p in A)) - 1; y0 = int(min(p[1] - s[1] for A, s, c in P for p in A)) - 1; x1 = int(max(p[0] - s[0] + c[0] / Z for A, s, c in P for p in A)) + 2; y1 = int(max(p[1] - s[1] + c[1] / Z for A, s, c in P for p in A)) + 2
    n = np.zeros((H * Z, W * Z), np.uint8)
    for g in MASK.split(','): g = Image.open(g); n = np.maximum(n, np.asarray((g.getchannel('A') if g.mode == 'RGBA' else g.convert('L')).resize((W * Z, H * Z), Image.LANCZOS)))
    n = 255 - n[y0 * Z:y1 * Z, x0 * Z:x1 * Z]; im = np.zeros((*n.shape, 4), np.uint8); im[..., 3] = n; Image.fromarray(im).save(os.path.join(OUT, 'wide_shore.webp'), quality=50, alpha_quality=90, method=6)
    w['water'] = dict(box=[x0, y0, x1 - x0, y1 - y0], fine=Z, picture=[W, H], shore='wide_shore.webp'); json.dump(plan, open(f, 'w'), separators=(',', ':')); print('water', w['water'], os.path.getsize(os.path.join(OUT, 'wide_shore.webp')) // 1024, 'kB')
    for q in ('sail', 'ferry'): A = np.array(w[q]['at']); d = np.diff(A[:, 0]) / np.diff(w[q]['t']); print(q, 'seconds', w[q]['t'][-1], 'points a second: least %.2f most %.2f' % (abs(d).min(), abs(d).max()), 'one way only:', bool((d > 0).all() or (d < 0).all()))
