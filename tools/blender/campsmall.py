"""The sheets of the campaigns (campmap.py) once more for small screens: the names of rivers, hills and towns larger, all else point for point as it is.

    python3 tools/blender/campsmall.py [view ...]        reads assets/map/map_<view>.webp, writes assets/map/map_<view>_s.webp

Below 1500 points of width a painted name of 15 to 19 points shrinks to ten and less. Each is lifted from the finished sheet, the paper under it left white, and laid down again larger on the same spot
(a town keeps its ring), a little aside where a battle's name or another name stands. js/campmap.js takes these sheets on a small screen. Needs numpy, scipy, Pillow, shapely.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); want = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np
from PIL import Image, ImageDraw
import scipy.ndimage as nd
import campmap as P, campplan as C
K = 4 / 3; AT = os.path.join(C.ROOT, 'assets/map'); GROW = dict(t=1.22, r=1.36, h=1.2, s=1.); WORDS = 17 / (21 * .65)      # points of the picture to one of the sheet; the battles' names at 1280 x 720 (css/campmap.css)


class Ink:                                                             # takes the letters words() draws, in points of the picture
    def __init__(s): s.k = K; s.im = Image.new('L', (2560, 1440)); s.d = ImageDraw.Draw(s.im)
    def stroke(s, *a): pass


def over(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def sheet(v):
    mid, deg = C.frame(v); P.seed(1); P.look(mid, deg); fights = [P.M.P([C.at(b)])[0] for b in v['fights'].split()]; beside, told = C.write_beside(v, fights)
    marks = [(x - 26, y - 44, x + 26, y + 14) for x, y in fights]; f = os.path.join(AT, 'map_' + v['id']); im = np.asarray(Image.open(f + '.webp').convert('RGB'), np.float32) / 255; names = []
    wide = []                                                          # the battles' names as broad as they are on a small screen
    for (x0, y0, x1, y1), q in zip(told, beside):
        w, h = (x1 - x0) * (WORDS - 1), (y1 - y0) * (WORDS - 1) / 2; s = q['side']; wide.append((x0 - (w if s == 'l' else 0 if s == 'r' else w / 2), y0 - h, x1 + (w if s == 'r' else 0 if s == 'l' else w / 2), y1 + h))
    for n in v['names']:
        L = Ink(); b = P.words([n], L, told + marks)
        if b and b[0][2] > 30 and b[0][0] < 1890 and b[0][3] > 30 and b[0][1] < 1050: names.append((n, b[0], np.asarray(L.im, np.float32) / 255))
    out = im.copy(); laid = []; patches = []
    for n, b, ink in names:                                            # lift them all first
        m = np.clip(nd.gaussian_filter(nd.maximum_filter(ink, 9), 3) * 1.6, 0, 1)[..., None]; x0, y0, x1, y1 = [round(t * K) for t in (b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6)]; x0, y0 = max(0, x0), max(0, y0)
        patches.append((1 - (1 - im[y0:y1, x0:x1]) * m[y0:y1, x0:x1], m[y0:y1, x0:x1])); out = 1 - (1 - out) * (1 - m)
    for (n, b, ink), (p, m) in zip(names, patches):
        kind = n[3]; w, h = b[2] - b[0], b[3] - b[1]; X = P.M.P([n[1:3]])[0][0]; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; best = None
        for g in (GROW[kind], (GROW[kind] + 1) / 2, 1.):
            for dx, dy in [(0, 0)] + [(a * r, c * r) for r in (8, 16, 26, 40) for a, c in ((0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, 1), (1, -1), (-1, 1))]:
                if kind == 't' and abs(dx) > 8 or kind == 't' and abs(dy) > 16: continue
                q = (cx - w * g / 2, cy - h * g / 2, cx + w * g / 2, cy + h * g / 2); a = (q[0] + w * (g - 1) / 2 if cx > X else q[0] - w * (g - 1) / 2) - q[0] if kind == 't' else 0; q = (q[0] + a + dx, q[1] + dy, q[2] + a + dx, q[3] + dy)
                bad = sum(over(q, o) for o in wide + marks + laid) + sum(over(q, o[1]) for o in names if o[1] is not b and not any(o[1] is z for z in done(laid, names))) + 40 * (max(0, min(60, b[0]) - q[0]) + max(0, q[2] - max(1290, b[2])) + max(0, min(60, b[1]) - q[1]) + max(0, q[3] - max(1030, b[3])))
                c = bad * 10 + (abs(dx) + abs(dy)) * .6 + (GROW[kind] - g) * 400
                if best is None or c < best[0]: best = (c, g, q, bad)
        _, g, q, bad = best; laid.append(q); print(f"  {v['id']} {n[0]}: {g:.2f} times{'' if bad < 1 else ', lies on something ' + str(round(bad))}", flush=True)
        H, W = p.shape[:2]; size = (round(W * g), round(H * g)); big = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize(size, Image.LANCZOS), np.float32) / 255
        pb, mb = big(p), big(m[..., 0])[..., None]; x0, y0 = round((q[0] + q[2]) / 2 * K - size[0] / 2), round((q[1] + q[3]) / 2 * K - size[1] / 2); cut = (slice(max(0, y0), y0 + size[1]), slice(max(0, x0), x0 + size[0])); pb, mb = pb[max(0, -y0):, max(0, -x0):], mb[max(0, -y0):, max(0, -x0):]; n_, m_ = out[cut].shape[:2]; pb, mb = pb[:n_, :m_], mb[:n_, :m_]
        out[cut] = (1 - (1 - out[cut]) * (1 - .93 * mb)) * pb
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(f + '_s.webp', quality=80, method=6)


def done(laid, names): return [n[1] for n in names[:len(laid)]]


if __name__ == '__main__':
    for v in C.VIEWS:
        if not want or v['id'] in want: sheet(v)
