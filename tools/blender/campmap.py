"""The great map of the campaigns (js/campmap.js): the paper with its table, the ink of the whole map, the ink of a closer sheet for each campaign, the ways from battle to battle.
The hand is that of the old map on the waiting page (oldmap.py): the same strokes, hills, trees and letters. The closer sheets are drawn from measured heights (tools/geo/india.py), so that hills stand where hills are.

    python3 tools/blender/campmap.py <folder> whole            ink of the whole map            <folder>/map_whole.webp
    python3 tools/blender/campmap.py <folder> <view> ...       ink of closer sheets, and ways  <folder>/map_<view>.webp, way_<view>.webp       (views: tools/blender/campplan.py; `all` for every one)
    python3 tools/blender/campmap.py <folder> marks            the small drawn forts and standards
    python3 tools/blender/campmap.py <folder> paper            the empty sheet on the table, modelled and lit in Blender: map_paper.webp      W=2560 SAMPLES=24
INDIA=<folder of tools/geo/india.py>. The ink is laid over the paper by the page (mix-blend-mode: multiply), so it is saved on white.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import math, random
import numpy as np
from PIL import Image, ImageDraw
import scipy.ndimage as nd
import oldmap as M, campplan as C
from oldmap import W, H, K, FINE, curve, Layer, hill, tree
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else '.'; INK = np.array((.17, .085, .032), np.float32); RED = np.array((.50, .10, .045), np.float32)
sm = lambda a, b, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - a) / (b - a), 0, 1))


def seed(n): M.rnd.seed(n); M.rng = np.random.default_rng(n)


def look(mid, deg, stretch=1.): M.MID, M.DEG = mid, deg; M.P = lambda q: np.array([C.place(mid, deg, stretch, a, b) for a, b in q], float)      # oldmap.py now lays longitude and latitude on this sheet


def words(names, L, taken=()):
    """Names on the sheet in the game's own letters. t: a town, h: hills, r: a river (these two stand wider and paler). A name that would lie under a battle's (taken) moves aside, or is left out."""
    import glyphs_title; from shapely import affinity
    global FONT; FONT = globals().get('FONT') or glyphs_title.design(); _, chars, sh, kern = FONT; boxes = []
    for name, lon, lat, kind in names:
        size, gap, dark = dict(t=(18., 34, .92), h=(19., 210, .62), r=(15.5, 90, .66), s=(27., 330, .55))[kind]; X, Y = M.P([(lon, lat)])[0]; x, last, got = 0., None, []; k = size / 1000
        for ch in name:
            if ch == ' ': x += 330; last = None; continue
            n = chars[ch]; q, d, adv = sh[n]; x += kern.get((last, n), 0); got.append(affinity.rotate(affinity.translate(q, x + d, M.rnd.uniform(-9, 9)), M.rnd.uniform(-1.2, 1.2))); x += adv + gap; last = n
        w = x * k; x0 = X + 9 if kind == 't' else X - w / 2; y0 = Y + size * .33
        lies = lambda a, b: any(a + x0 - 7 < t[2] and a + x0 + w + 7 > t[0] and b + Y - size * .75 < t[3] and b + Y + size * .6 > t[1] for t in taken)
        go = next(((a, b) for a, b in ([(0, 0)] if kind == 't' else [(0, 0)] + [(a, b) for r_ in (30, 60, 100) for a, b in ((0, -r_), (0, r_), (-r_, 0), (r_, 0))]) if not lies(a, b)), None)
        if go is None and kind == 't' and not lies(-w - 18, 0): go = (-w - 18, 0)
        if go is None: continue
        x0 += go[0]; y0 += go[1]; Yn = Y + go[1]
        for q in got:
            q = affinity.translate(affinity.scale(q, k, -k, origin=(0, 0)), x0, y0)
            for p in (q.geoms if hasattr(q, 'geoms') else [q]): L.d.polygon([(a * L.k, b * L.k) for a, b in p.exterior.coords], fill=int(255 * dark)); [L.d.polygon([(a * L.k, b * L.k) for a, b in i.coords], fill=0) for i in p.interiors]
        if kind == 't': [L.stroke([(X + r * math.cos(a), Y + r * math.sin(a)) for a in np.linspace(0, 6.4, 16)], .9, .9) for r in (3.,)]
        boxes.append((x0 - 5, Yn - size * .7, x0 + w + 5, Yn + size * .6))
    return boxes


def finish(lay, text, clear=()):
    """All the lots of ink laid together; where a name, a mark or an object will stand the lines are left out, as map makers do. 0 paper, 1 full ink, 2560 x 1440."""
    base = 1 - np.prod([1 - lay[n].get() for n in lay if n != 'marks'], axis=0); m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
    for x0, y0, x1, y1, g in clear: (d.ellipse if g > 1 else d.rectangle)((x0, y0, x1, y1), fill=255)
    free = nd.gaussian_filter(np.asarray(m.resize((W * K, H * K), Image.BILINEAR), np.float32) / 255, 6); N = text.get(); room = np.clip(nd.gaussian_filter(nd.maximum_filter(N, 9), 3.5) * 1.5, 0, 1)
    base *= (1 - .93 * np.clip(free, 0, 1)) * (1 - .90 * room); a = 1 - (1 - base) * (1 - lay['marks'].get() * (1 - .8 * room) * (1 - .95 * free)) * (1 - N)
    fine, mid, big = M.cloud(.9, 3), M.cloud(9, 4), M.cloud(90, 5); a = nd.gaussian_filter(a, .35 * K); a = np.clip(a * (1.42 + .08 * mid + .12 * fine) - .05, 0, 1) * np.clip(.90 + .07 * mid + .07 * big, .55, 1)
    return a


def save(name, a, colour=INK, q=80):
    """On white, with the faint brown stain that iron ink leaves in the paper round it; it fades out before the burnt rim of the sheet."""
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32) / K; e = np.minimum(np.minimum(x - 34, W - 34 - x), np.minimum(y - 26, H - 26 - y)); a = a * sm(8, 62, e)
    im = 1 - (1 - colour) * (.93 * a)[..., None]; im *= 1 - (1 - np.array((.86, .74, .55), np.float32)) * (.5 * nd.gaussian_filter(a, 2.5 * K))[..., None]
    f = os.path.join(OUT, name + '.webp'); im = Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).resize((2560, 1440), Image.LANCZOS); im.save(f, quality=q, method=6); print(name, os.path.getsize(f) // 1024, 'KB', flush=True)


# ------------------------------------------------------------------ the whole map: the drawing of oldmap.py with India in the middle, without its forts and names
def wide(name):
    """Letters in the longer line, when a long name stands on two."""
    q = name.replace(' II', '_II').split(); return len(name) if len(name) < 12 or len(q) < 2 else min(max(len(' '.join(q[:i])), len(' '.join(q[i:]))) for i in range(1, len(q)))


def whole():
    seed(7); look(*C.WHOLE); import campplan
    marks = {i: (v[0], v[1]) for i, v in {**C.LEGENDS, **{i: q[1:] for i, q in C.SOON.items()}}.items()}
    got = {}; put = M.town; M.PLACES = {k: (*v, 'r', 0, 0) for k, v in marks.items()}
    def small(L, x, y): L.dot(x, y, 4.6, 0); L.stroke([(x + 3.6 * math.cos(a), y + 3.6 * math.sin(a)) for a in np.linspace(0, 6.4, 18)], 1.25, 1.); L.dot(x, y, 1.5, 1.)
    M.town = small
    def star(L, thin, x, y, r): got['star'] = 1; keep_star(L, thin, *M.P([(66.2, 10.4)])[0], r)
    def ship(L, veil, x, y, z, side=1): n = got['n'] = got.get('n', 0) + 1; keep_ship(L, veil, *M.P([(91.0, 12.6) if n == 1 else (64.6, 16.2)])[0], z, side)
    keep_star, keep_ship = M.star, M.ship; M.star, M.ship = star, ship; M.LEVEL = 5; M.FOLDS = ()
    # ink left out: under the objects, under the names beside them; and thin lines lead from the object to the place
    lead = Layer(); room = []
    for i, v in {**C.LEGENDS, **{i: q[1:] for i, q in C.SOON.items()}}.items():
        (lon, lat, (sx, sy), side) = v; x, y = M.P([(lon, lat)])[0]; d = math.hypot(sx - x, sy - y); ux, uy = (sx - x) / d, (sy - y) / d; w = 10.6 * (wide(C.name(i)) if side != 'b' else len(C.name(i))) + 4
        if d > 60: lead.stroke(curve([(x + ux * 5, y + uy * 5), ((x + sx) / 2 + uy * 2.5, (y + sy) / 2 - ux * 2.5), (sx - ux * 40, sy - uy * 40)], step=2.), .95, .92, press=.18)
        room.append((sx - 36, sy - 36, sx + 36, sy + 38, 2)); room.append(dict(r=(sx + 48, sy - 24, sx + 48 + w, sy + 24, 1), l=(sx - 48 - w, sy - 24, sx - 48, sy + 24, 1), b=(sx - w / 2, sy + 50, sx + w / 2, sy + 84, 1))[side])
    keep_layer = M.Layer; made = []
    class Kept(keep_layer):
        def __init__(s): super().__init__(); made.append(s)
    M.Layer = Kept
    class Stop(Exception): pass
    def halt(*a): raise Stop
    M.cloud, keep_cloud = halt, M.cloud
    try: M.draw()
    except Stop: pass
    M.Layer, M.cloud, M.town = keep_layer, keep_cloud, put; rays, water, coast, rivers, relief, marks_, sand = made[:7]; T = Layer(); seed(11)
    a = finish(dict(rays=rays, water=water, coast=coast, rivers=rivers, relief=relief, sand=sand, marks=marks_), T, room); l = nd.gaussian_filter(lead.get(), .5); save('map_whole', 1 - (1 - a) * (1 - l))


# ------------------------------------------------------------------ the closer sheets
class India:
    """Heights, sea and flowing water on the net of tools/geo/india.py."""
    def __init__(s):
        q = np.load(os.path.join(os.environ.get('INDIA', '.'), 'india.npz')); s.z, s.sea, s.acc, s.org = q['z'], q['sea'], q['acc'].reshape(q['z'].shape), q['org']; s.to = q['to']; s.n = 2 ** int(s.org[2])
    def cell(s, lon, lat): la = np.radians(lat); return (np.asarray(lon) + 180) / 360 * s.n * 256 - s.org[0] * 256 - .5, (1 - np.arcsinh(np.tan(la)) / math.pi) / 2 * s.n * 256 - s.org[1] * 256 - .5
    def lonlat(s, x, y): return (np.asarray(x) + .5 + s.org[0] * 256) / (s.n * 256) * 360 - 180, np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (np.asarray(y) + .5 + s.org[1] * 256) / (s.n * 256)))))


def desert(lon, lat): return ((lon - 71.4) / 2.2) ** 2 + ((lat - 27.3) / 2.2) ** 2 < 1


def sheet(v, I):
    mid, deg = C.frame(v); look(mid, deg); seed(sum(map(ord, v['id']))); rnd = M.rnd; c0 = math.cos(math.radians(mid[1])); PAD = 60; far = deg < 130
    yy, xx = np.mgrid[-PAD:H + PAD, -PAD:W + PAD].astype(np.float64); lon, lat = mid[0] + (xx - W / 2) / c0 / deg, mid[1] - (yy - H / 2) / deg; cx, cy = I.cell(lon, lat); per = abs(cx[0, 1] - cx[0, 0])      # net cells to one point
    i0, i1, j0, j1 = int(max(0, cy.min() - 30)), int(cy.max() + 30), int(max(0, cx.min() - 30)), int(cx.max() + 30); zz = I.z[i0:i1, j0:j1].astype(np.float32); ss = I.sea[i0:i1, j0:j1].astype(np.float32); zz = np.where(ss > 0, 0, zz)
    take = lambda A, s: nd.map_coordinates(nd.gaussian_filter(A, max(.3, s * per)), [cy - i0, cx - j0], order=1, mode='nearest')
    z, sea = take(zz, 2.), take(ss, 1.6); wet_sea = sea > .5
    lay = {n: Layer() for n in ('water', 'coast', 'rivers', 'relief', 'sand', 'marks')}; T = Layer(); at = lambda A, x, y: A[min(A.shape[0] - 1, max(0, int(y + PAD))), min(A.shape[1] - 1, max(0, int(x + PAD)))]
    inner, outer = nd.distance_transform_edt(~wet_sea), nd.distance_transform_edt(wet_sea)
    # the shore and the lines that follow it over the water
    if wet_sea.any():
        from contourpy import contour_generator
        def lines(A, level, least): return [q - PAD for q in contour_generator(z=A).lines(level) if len(q) > least]
        for q in lines(sea, .5, 60): q = np.array(nd.gaussian_filter1d(q, 1.1, axis=0, mode='nearest')); lay['coast'].stroke(q[::2], 2.1, 1., .30)
        D = nd.gaussian_filter(outer.astype(np.float32), 1.2)
        for off, w, dark in ((4.2, .8, .62), (9., .7, .50), (15.5, .62, .40), (24.5, .56, .30), (36., .5, .22)):
            for q in lines(nd.gaussian_filter(D, off * .22), off, 30):
                i = 0
                while i < len(q) - 6: n = int(rnd.uniform(60, 260)); lay['water'].stroke(q[i:i + n:3], w, dark, ends=(.06, .10)); i += n + int(rnd.uniform(2, 9 + off * .5))
        for _ in range(420):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H)
            if at(outer, x, y) > 50 and rnd.random() < .4:
                for e in range(rnd.choice((1, 2, 2))): l = rnd.uniform(6, 11); lay['water'].stroke(curve([(x + e * 5 - l, y + e * 4), (x + e * 5 - l * .4, y + e * 4 - 2.2), (x + e * 5, y + e * 4), (x + e * 5 + l * .6, y + e * 4 - 1.8), (x + e * 5 + l, y + e * 4)], step=1.2), .65, .42, ends=(.3, .4))
    # rivers: where the water of so much land comes together
    km = 111.2 / deg; least = v.get('rivers', 1.) * (78 * km) ** 2; acc = I.acc[i0:i1, j0:j1]; w_ = I.z.shape[1]; on = (acc > least) & (ss == 0); ys, xs = np.nonzero(on); idx = (ys + i0) * w_ + xs + j0; to = I.to[idx]; inside = set(idx.tolist()); fed = set(to.tolist()); ac = I.acc.ravel(); used = set(); streams = []
    for s_ in sorted((i for i in idx.tolist() if i not in fed), key=lambda i: ac[i]) + sorted((i for i in idx.tolist() if i in fed), key=lambda i: ac[i]):
        if s_ in used: continue
        q, i = [], s_
        while i >= 0 and i in inside:
            q.append(i)
            if i in used: break
            used.add(i); i = int(I.to[i])
        if i >= 0 and i not in inside: q.append(i)
        if len(q) * 1. / per > 34: streams.append(q)
    wet = np.ones(z.shape, bool); rivers = []
    for q in streams:
        q = np.array(q); a = ac[q]; lo, la = I.lonlat(q % w_, q // w_)
        if desert(lo[0], la[0]) and a[0] < 3e5: continue
        p = np.column_stack([W / 2 + (lo - mid[0]) * c0 * deg, H / 2 - (la - mid[1]) * deg]); k = max(1., 3.4 * per); e = p[-1].copy(); p = nd.gaussian_filter1d(p, k, axis=0, mode='nearest'); p[-1] = e; step = max(1, int(2.2 * per)); a = a[::step]; p = p[::step]
        if len(p) < 6: continue
        rivers.append([p, a])
    tall = sorted(rivers, key=lambda r: -r[1].max()); rivers = []; from scipy.spatial import cKDTree
    for p, a in tall:
        if rivers:                                                     # two that run side by side (on flat ground, in the lakes of our days) are one
            t = cKDTree(np.vstack([r[0] for r in rivers])); d, _ = t.query(p); k = np.nonzero(d < 11)[0]
            if len(k) and k[0] < len(p) - 3: j = t.query(p[k[0]])[1]; p, a = np.vstack([p[:k[0]], t.data[j]]), a[:k[0] + 1]
            if len(p) < 8 or np.hypot(*np.diff(p, axis=0).T).sum() < 30: continue
        n = min(26, len(p) // 2); c_ = np.pad(p, ((n, n), (0, 0)), 'edge'); mid_ = (c_[:-2 * n] + c_[2 * n:]) / 2; flat = nd.gaussian_filter1d((np.hypot(*(p - mid_[:len(p)]).T) < 2.2).astype(float), 8, mode='nearest'); fr = flat[:, None]; p = p + (M.shaky(p, 1., 7) - p) * .5 + (M.shaky(p, 8., 24) - p) * fr      # nor does a river run by the ruler
        rivers.append((p, a)); m = Image.new('L', (W + 2 * PAD, H + 2 * PAD)); ImageDraw.Draw(m).line([(x + PAD, y + PAD) for x, y in p], fill=1); wet &= np.asarray(m) == 0
    wetd = nd.distance_transform_edt(wet) if rivers else np.full(z.shape, 999.)
    for p, a in rivers:
        b = np.clip(.8 + 1.15 * np.log10(np.maximum(a, 1) / least), .8, 7.) * (1 if not far else .9); L = lay['rivers']; big = b > 2.3
        L.stroke(p, b + .3 * big, .85, .14, ends=(.12, 0)); i = int(np.argmax(big)) if big.any() else len(b)
        if i < len(b) - 5: L.stroke(p[i:], np.maximum(b[i:] - 1.05, .5) * np.clip(np.arange(len(b) - i) / 12, 0, 1) + .01, 0., .06)      # broad ones: two banks
    # names, marks of the battles
    fights = [M.P([C.at(b)])[0] for b in v['fights'].split()]; told = C.write_beside(v, fights)[1]; boxes = words(v['names'], T, told + [(x - 26, y - 44, x + 26, y + 14) for x, y in fights]); clear = [(x - 15, y - 15, x + 15, y + 13, 2) for x, y in fights]
    boxes += [(x - 22, y - 22, x + 22, y + 12) for x, y in fights] + told; clear += [(a, b + 3, c_, d_ - 2, 1) for a, b, c_, d_ in told] + [(100, 76, 205 + 17.5 * len(C.name(v['of'])), 156, 1)]      # and the name of the campaign at the head
    # hills stand where the land rises over what lies round it; how high they are drawn goes by how high they are
    floor = nd.gaussian_filter(nd.minimum_filter(z[::4, ::4], int(74 / 4)), 6); floor = np.kron(floor, np.ones((4, 4)))[:z.shape[0], :z.shape[1]]; rel = np.maximum(z - floor, 0); crest = z - nd.gaussian_filter(z, 9)
    unit = np.clip(np.percentile(rel[~wet_sea], 88), v.get('low', 90 if not far else 220), 900); score = rel / unit + 1.7 * crest / unit; cand = []; gaps = nd.zoom(nd.gaussian_filter(np.random.default_rng(3).standard_normal((44, 72)), 1.6), 30, order=1); gaps /= gaps.std()
    for y in range(-10, H + 24, 9):
        for x in range(-10, W + 10, 9):
            a, b = x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4); s = at(score, a, b); r = at(rel, a, b) / unit
            if r > .5 and s > .62 + .30 * at(gaps, a, b) and at(inner, a, b) > 6: cand.append((s, a, b, 16 + 14 * min(r, 1.6) + 5 * min(1, at(rel, a, b) / 2600)))
    kept = []; hit = lambda x, y, z_: any(x + z_ * .8 > q[0] and x - z_ * .8 < q[2] and y > q[1] and y - z_ < q[3] for q in boxes)
    for s, x, y, z_ in sorted(cand, reverse=True):
        z_ *= rnd.uniform(.78, 1.26); big = z_ > 19
        if min(at(wetd, x, y), at(wetd, x, y - z_ * .5), at(wetd, x - z_ * .5, y), at(wetd, x + z_ * .5, y)) < 4 or hit(x, y, z_): continue
        if any(abs(x - a) < (z_ + c_) * (.74 if big else .82) and abs(y - b) < (z_ + c_) * (.41 if big else .47) for a, b, c_ in kept): continue
        kept.append((x, y, z_))
    for x, y, z_ in sorted(kept, key=lambda p: p[1]):
        lo_, la_ = lon_of(x, mid, deg, c0), lat_of(y, mid, deg); trap = 15.8 < la_ < 22.6 and 73.2 < lo_ < 78.5; high = la_ > 28.5 and lo_ > 73.5 and at(z, x, y) > 1200; u = rnd.random(); kind = 'peak' if high else ('table' if u < .55 else 'round' if u < .66 else 'peak') if trap else ('round' if u < .13 else 'peak')
        rise(lay['relief'], (lay['rivers'],), x, y, z_ * (.86 if kind == 'round' else 1), kind)
    # woods in loose groves on and below the hills; the sands of the Thar
    HH = np.array(kept or [(-99, -99, 1)]); g = nd.gaussian_filter(np.random.default_rng(5 + len(v['id'])).standard_normal((H // 8 + 1, W // 8 + 1)), 5); g /= g.std(); got = []; cost = []
    for _ in range(5200):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); r = at(rel, x, y) / unit; n = g[int(y) // 8, int(x) // 8] + (.55 if .12 < r < .8 else 0) - (1.2 if lat_of(y, mid, deg) > 24.5 and lon_of(x, mid, deg, c0) < 75.2 else 0)
        if n < 1.05 or at(inner, x, y) < 6 or at(wetd, x, y) < 7 or hit(x, y, 5) or ((np.abs(HH[:, 0] - x) < HH[:, 2] + 3) & (y > HH[:, 1] - HH[:, 2] - 2) & (y < HH[:, 1] + 9)).any() or any(abs(x - a) < 8.4 and abs(y - b) < 7. for a, b in got): continue
        if desert(lon_of(x, mid, deg, c0), lat_of(y, mid, deg)): continue
        got.append((x, y))
    for x, y in sorted(got, key=lambda p: p[1]): tree(lay['relief'], x, y, rnd.uniform(3.1, 4.3))
    dry = desert(lon, lat) & ~wet_sea
    if dry.any():
        for _ in range(5200):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); u = math.sin(x / 17 + 2.2 * math.sin(y / 31)) * math.sin(y / 9 + 1.7 * math.sin(x / 43))
            if at(dry, x, y) and rnd.random() < .10 + .6 * max(0, u) and at(wetd, x, y) > 6 and not hit(x, y, 2) and not ((np.abs(HH[:, 0] - x) < HH[:, 2]) & (y > HH[:, 1] - HH[:, 2]) & (y < HH[:, 1] + 3)).any(): lay['sand'].dot(x, y, rnd.uniform(.4, .62), .62)
    a = finish(lay, T, clear); a *= 1 - sm(1262, 1345, np.arange(W * K) / K)[None]      # the right third of the sheet is left free: the story is written there
    save('map_' + v['id'], a); ways(v, fights)


def rise(L, veil, x, y, z, kind):
    """Hills are not all alike: peaks (oldmap.hill), worn round backs, and in the Deccan tables of dark rock with a cliff below the edge."""
    r = M.rnd
    if kind == 'peak': return hill(L, veil, x, y, z)
    j = lambda a: r.uniform(-a, a) * z; top = z * (r.uniform(.62, .8) if kind == 'round' else r.uniform(.74, .95)); w = z * r.uniform(1.0, 1.35)
    if kind == 'round': q = [(x - w, y), (x - w * .72, y - top * .52), (x - w * .3 + j(.06), y - top * .95), (x + w * .14, y - top + j(.05)), (x + w * .55, y - top * .66), (x + w * .85, y - top * .22), (x + w * 1.02, y + .5)]; e = curve(q, step=1.2)
    else: a, b = x - w * r.uniform(.30, .46), x + w * r.uniform(.34, .52); q = [(x - w, y), (x - w * .74, y - top * .34), (a - z * .10, y - top * .70), (a, y - top), ((a + b) / 2, y - top * r.uniform(.96, 1.03)), (b, y - top * .97), (b + z * .06, y - top * .64), (x + w * .78, y - top * .30), (x + w * 1.05, y + .5)]; e = np.vstack([np.linspace(u, v, 7, endpoint=False) for u, v in zip(q, q[1:])] + [[q[-1]]]); e = e + np.column_stack([nd.gaussian_filter1d(M.rng.standard_normal(len(e)), 2.) * z * .035 for _ in 'xy'])
    [v.fill([*map(tuple, e)]) for v in (L, *veil)]; n = len(e); L.stroke(e, np.interp(np.linspace(0, 1, n), [0, .4, .6, 1], [.6, 1.1, 1.75, .95]), .9, ends=(.12, .16)); m = int(z / 2.6)
    for i in range(1, m + 1):
        u = .52 + .44 * (i + r.uniform(-.3, .3)) / (m + 1); a = e[int(u * (n - 1))]; deep = (y - a[1]) * r.uniform(.45, .9)
        if deep > 1.5: L.stroke(curve([(a[0] - .4, a[1] + .3), (a[0] - deep * .16, a[1] + deep * .5), (a[0] - deep * .24, a[1] + deep)], step=1.6), .75, .66, ends=(0, .6))
    if kind == 'table':
        k = (e[:, 0] > q[3][0] - .5) & (e[:, 0] < q[5][0] + .5); c = e[k]; L.stroke(c + (0, z * .17), .7, .6, ends=(.1, .1))      # the edge of the cliff
        for i in range(2, len(c) - 1, 2): L.stroke([(c[i][0], c[i][1] + z * .03), (c[i][0] - .3, c[i][1] + z * r.uniform(.10, .16))], .6, .6)


lat_of = lambda y, mid, deg: mid[1] - (y - H / 2) / deg
lon_of = lambda x, mid, deg, c0: mid[0] + (x - W / 2) / c0 / deg


def route(p, q, side):
    """The way from one battle to the next, as a pen would lead it: a slight bow, a little unsteady."""
    return curve(C.bow(p, q, side), step=1.5)


def ways(v, fights):
    """The way in red ochre, dash by dash, each piece a picture of its own, so that it can be shown when the battle is won. The page finds its place by campplan.py `bow` and `strip`."""
    for i, (p, q) in enumerate(zip(fights, fights[1:])):
        if math.hypot(*(q - p)) < 34: continue
        L = Layer(); r = route(p, q, 1 if i % 2 == 0 else -1); run = np.r_[0, np.cumsum(np.hypot(*np.diff(r, axis=0).T))]; s = 19.
        while s < run[-1] - 21:
            e = min(run[-1] - 17, s + M.rnd.uniform(9.5, 12)); k = (run >= s) & (run <= e)
            if k.sum() > 2: L.stroke(r[k], 2.5, .95, press=.22, ends=(.2, .3))
            s = e + M.rnd.uniform(5.5, 7)
        x0, y0, x1, y1 = C.strip(p, q, 1 if i % 2 == 0 else -1); a = nd.gaussian_filter(np.asarray(L.im.crop((x0 * L.k, y0 * L.k, x1 * L.k, y1 * L.k)).resize(((x1 - x0) * K, (y1 - y0) * K), Image.BOX), np.float32) / 255, .3 * K); a = np.clip(a * 1.25 - .04, 0, 1)
        im = 1 - (1 - RED) * (.93 * a)[..., None]; f = os.path.join(OUT, f'way_{v["id"]}_{i + 1}.webp'); Image.fromarray((im * 255 + .5).astype(np.uint8)).resize((round((x1 - x0) * 4 / 3), round((y1 - y0) * 4 / 3)), Image.LANCZOS).save(f, quality=70, method=6)


def brush():
    """Strokes of a wide brush for what is chosen in the panel: a ring in red ochre round the level, and a line to stand under words."""
    def pull(path, wide, size, name, ink, seed_, dry=.55):
        g = np.random.default_rng(seed_); s = 4; im = np.zeros((size[1] * s, size[0] * s), np.float32); path = np.asarray(path, float); d = np.gradient(path, axis=0); nrm = np.column_stack([-d[:, 1], d[:, 0]]); nrm /= np.hypot(*nrm.T)[:, None]; t = np.linspace(0, 1, len(path)); hairs = int(wide * 3.2)
        for u in np.linspace(-1, 1, hairs):
            q = path + nrm * (u * wide / 2 * (np.clip(t / .05, .45, 1) * np.clip((1 - t) / .30, .30, 1)) + nd.gaussian_filter1d(g.standard_normal(len(t)), 40) * 2.2)[:, None]; full = g.uniform(.45, 1.) * (1 - dry * np.clip((t - g.uniform(.45, .85)) / .2, 0, 1)); run_ = nd.gaussian_filter1d(g.standard_normal(len(t)), 9) * 3; full = full * np.where((t > .55) & (run_ > .55), .12, 1) * (t < g.uniform(.94, 1.)); l = Image.new('L', im.shape[::-1]); dr = ImageDraw.Draw(l); w = max(1, round(wide / hairs * s * 1.7))
            for i in range(len(q) - 1): dr.line([tuple(q[i] * s), tuple(q[i + 1] * s)], fill=int(255 * full[i]), width=w)
            im = 1 - (1 - im) * (1 - np.asarray(l, np.float32) / 255 * .8)
        a = np.asarray(Image.fromarray((nd.gaussian_filter(im, 1.4) * 255).astype(np.uint8)).resize(size, Image.LANCZOS), np.float32) / 255; Image.fromarray((np.dstack([np.ones_like(a)[..., None] * ink, a]) * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name + '.webp'), quality=88, method=6)
    a = np.linspace(-2.55, 4.05, 500); r = 1 + .035 * np.sin(a * 1.3 + 1) + .035 * (a - .7) / 3.3; pull(np.column_stack([210 + 186 * r * np.cos(a), 84 + 63 * r * np.sin(a)]), 9, (420, 168), 'ink_ring', RED, 5)
    x = np.linspace(0, 1, 300); pull(np.column_stack([12 + 376 * x, 15 + 3.5 * np.sin(x * 5 + .6) - 3 * x]), 7, (400, 30), 'ink_line', RED, 8)


def objects():
    """Small copies of the legends' objects (assets/ui/obj_<name>.png, 768 points): on the map they are never shown larger than 320."""
    for f in sorted(os.listdir(os.path.join(C.ROOT, 'assets/ui'))):
        if f.startswith('obj_') and f.endswith('.png'): im = Image.open(os.path.join(C.ROOT, 'assets/ui', f)).convert('RGBa').resize((320, 320), Image.LANCZOS).convert('RGBA'); to = os.path.join(OUT, f[:-4] + '.webp'); im.save(to, quality=86, method=6); print(f, os.path.getsize(to) // 1024, 'KB')


def ring():
    """A battle still to come: a faint ring of broken strokes."""
    s = 12; seed(9); L = Layer(); L.k = s; L.im = Image.new('L', (64 * s, 64 * s)); L.d = ImageDraw.Draw(L.im)
    for a in np.arange(0, 2 * math.pi, math.pi / 5): L.stroke([(32 + 9.5 * math.cos(t), 32 + 9 * math.sin(t)) for t in np.linspace(a, a + .44, 8)], 1.9, .85, ends=(.3, .3))
    L.dot(32, 32, 1.8, .7); a = np.asarray(L.im.resize((128, 128), Image.LANCZOS), np.float32) / 255; Image.fromarray((np.dstack([np.ones_like(a)[..., None] * INK, a]) * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'mark_ring.webp'), lossless=True, method=6)


def marks():
    """The fort and the standard that stand for a battle on the closer sheets: open (still to be won) and won (its pennant dyed). Larger than on the old map, on clear ground."""
    s = 12
    for name in ('fort', 'field'):
        for won in (0, 1):
            seed(5); im = {c: Image.new('L', (64 * s, 64 * s)) for c in ('ink', 'red', 'veil')}
            class One(Layer):
                def __init__(q, i): q.k = s; q.im = i; q.d = ImageDraw.Draw(i)
            L, R_, V = One(im['ink']), One(im['red']), One(im['veil']); X, Y, z = 32., 44., 2.
            class Big:                                                 # the drawing of oldmap.town, twice as large
                k = s
                def stroke(q, p, w, *a, **b): L.stroke([(X + (x) * z, Y + (y) * z) for x, y in p], w * 1.5, *a, **b)
                def fill(q, p, v=0): p = [(X + x * z, Y + y * z) for x, y in p]; L.fill(p, v); V.fill(p, 255)
            if name == 'fort': M.town(Big(), 0, 0); pen = [(5.4, -14.2), (12.5, -11.9), (5.4, -9.6)]
            else:
                B = Big(); B.stroke([(-7, 4.2), (-3, 2.2), (0, 1.8), (4, 2.4), (8, 4.4)], .9, .9); B.stroke([(-.1, 2.), (.1, -8), (0, -17)], 1.2, 1.); B.stroke([(-1.3, -17.2), (0, -18.6), (1.3, -17.2)], .9, 1.)
                pen = [(0, -16.4), (4, -16.9), (8, -15.8), (12.6, -16.6), (10.2, -12.9), (12.8, -9.4), (8, -9.), (4, -9.8), (0, -9.2)]; B.fill(pen, 0); B.stroke(pen + pen[:1], .85, 1.)
                for x in (2.5, 5.): B.stroke([(-x - .5, 4.), (-x - 1.4, 1.8)], .5, .7); B.stroke([(x + .8, 4.4), (x + 1.8, 2.4)], .5, .7)
            p = [(X + x * z, Y + y * z) for x, y in pen]
            if won: R_.fill(p, 235); L.fill(p, 0); L.stroke(p + p[:1], 1.3, 1.)
            get = lambda i: np.asarray(i.resize((128, 128), Image.LANCZOS), np.float32) / 255; ink, red = get(im['ink']), get(im['red']); a = np.clip(1 - (1 - ink) * (1 - red), 0, 1); col = (INK * ink[..., None] + RED * (red * (1 - ink))[..., None]) / np.maximum(1 - (1 - ink) * (1 - red), 1e-3)[..., None]
            f = os.path.join(OUT, f'mark_{name}{"_won" if won else ""}.webp'); Image.fromarray((np.dstack([np.clip(col, 0, 1), a]) * 255).astype(np.uint8), 'RGBA').save(f, lossless=True, method=6); print(f, os.path.getsize(f))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); want = sys.argv[2:]
    if 'whole' in want: whole()
    if 'marks' in want: marks(); ring(); brush()
    if 'objects' in want: objects()
    if 'paper' in want: import campsheet; campsheet.render(OUT)
    vs = [v for v in C.VIEWS if v['id'] in want or 'all' in want]
    if vs:
        I = India()
        for v in vs: sheet(v, I)
