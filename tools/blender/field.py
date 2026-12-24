"""Marks on the battlefield and on the overview map: rings, ropes, flour marks, streamers, health bars, the selection cord.

    python3 tools/blender/field.py <outdir> sheet         every mark on one board, rendered at once
    python3 tools/blender/field.py <outdir> cloth         painted cotton under the overview map
    python3 tools/blender/field.py <outdir> pack          <outdir>/field_raw.png -> assets/ui/field.png and field.json

Grey things are dyed by the game (js/bits.js); magenta becomes the player's colour. 2 picture pixels per map or screen pixel.
"""
from relief import *
import json

GREY, TEAM = '#a9a49a', '#e010e0'
W, H = 700, 280
UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'ui')
CELLS = {}


class Shelf:
    """Places for the pictures, row by row, the same for drawing and for cutting them out."""
    def __init__(s): s.x = s.y = 4; s.row = 0
    def take(s, name, w, h, ax=None, ay=None):
        if s.x + w > W: s.x = 4; s.y += s.row + 6; s.row = 0
        x, y = s.x, s.y; s.x += w + 6; s.row = max(s.row, h); assert s.y + h < H, (name, s.y + h)
        CELLS.setdefault(name, []).append([x, y, w, h, w / 2 if ax is None else ax, h / 2 if ay is None else ay]); return x, y


def sheet(draw=True):
    p = Shelf(); s = Slab(W, H, seed=31, z=-14) if draw else None
    if draw: s.A[:] = False
    on = lambda M: s.A.__ior__(M)
    def put(M, h, r, z, col): s.lay(M, h, r, z, col); on(M)
    def ellipse(cx, cy, rx, ry): return ((s.x - cx) / rx) ** 2 + ((s.y - cy) / ry) ** 2

    # rings: a beaded bangle lying on the ground, round every kind of unit
    for r in (25, 31, 38, 49):
        w, h = 2 * r + 10, r + 12; x, y = p.take('ring', w, h)
        if not draw: continue
        c, d = x + w / 2, y + h / 2; rx, ry = r + 1.5, (r + 1.5) / 2 + .6
        band = (ellipse(c, d + 1.2, rx + 2.2, ry + 2) < 1) & (ellipse(c, d + 1.2, rx - 3.2, ry - 2.6) > 1); put(band, 2, 2, -10, '#120c07')
        band = (ellipse(c, d, rx + .8, ry + .7) < 1) & (ellipse(c, d, rx - 2.1, ry - 1.9) > 1); put(band, 4, 1.4, -7, GREY)
        n = int(r * .52) * 2
        for i in range(n): a = 2 * math.pi * i / n; put(s.disc(c + (rx - .6) * math.cos(a), d + (ry - .5) * math.sin(a), 2.5 if i % (n // 2) and i % (n // 4 or 1) else 3.4, 2.1), 5, 2.4, -5, '#cfcac0')

    # one tile of rope along either edge of a plot, and the peg at its corners
    for name, q in (('rope_x', 1), ('rope_y', -1)):
        x, y = p.take(name, 72, 42)
        if draw:
            a, b = ((x + 4, y + 5), (x + 68, y + 37)) if q > 0 else ((x + 68, y + 5), (x + 4, y + 37)); put(s.line([(a[0], a[1] + 1.6), (b[0], b[1] + 1.6)], 4.6, 0), 2, 2, -10, '#120c07'); put(s.line([a, b], 3.4, 0), 3.4, 1.7, -6, GREY)
            for i in range(16): t = (i + .5) / 16; u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; s.cut(s.line([(u - 1.6, v - 2), (u + 1.6, v + 2)], 1, 0), 1.6, .8)
    x, y = p.take('peg', 20, 26, 10, 20)
    if draw: put(s.disc(x + 10, y + 20, 7, 4), 2, 2, -11, '#120c07'); put(s.rect(x + 6.5, y + 6, x + 13.5, y + 21, 2.5), 6, 3.5, -5, '#7a4f28'); put(s.rect(x + 5.5, y + 9, x + 14.5, y + 13, 1.5), 7, 3, -2, GREY); put(s.disc(x + 10, y + 5.5, 4.4, 3.4), 6, 4, -2, '#cfcac0')

    # floor drawing in coloured flour, one tile: free, free but not yet allowed, blocked
    for name, col, bad in (('tile_ok', '#9fd06a', 0), ('tile_meh', '#dcb968', 0), ('tile_no', '#c2281a', 1)):
        x, y = p.take(name, 128, 64)
        if not draw: continue
        c, d = x + 64, y + 32; k = np.abs(s.x - c) / 62 + np.abs(s.y - d) / 31; here = k < 1; g = s.noise(1.6, seed=5) + .5 * s.noise(5, 3, seed=6)
        T = lambda u, v: (c + (u - v) * 31, d + (u + v) * 15.5)     # tile coordinates, -1 to 1
        M = here & (g > (1.5 if not bad else 1.1)) ; L = here & (k > .84) & (g > -1.3); M |= L
        if bad: M |= s.line([T(-.74, 0), T(.74, 0)], 8, 0) & (g > -1.2); M |= s.line([T(0, .74), T(0, -.74)], 8, 0) & (g > -1.2)
        else:
            for i in range(4):
                a = i * math.pi / 2; pts = [T(.62 * r_ * math.cos(a + o), .62 * r_ * math.sin(a + o)) for r_, o in ((.12, 0), (.7, .42), (1, 0), (.7, -.42), (.12, 0))]; M |= s.line(pts, 4.4, 6) & (g > -1.4)
                M |= s.disc(*T(.55 * math.cos(a + .785), .55 * math.sin(a + .785)), 4.2, 2.6)
            M |= s.disc(c, d, 5, 3)
        put(M, 2.2, 1.6, -8, col)

    # marigold on the way to the gathering flag
    x, y = p.take('marigold', 16, 14)
    if draw: put(s.disc(x + 8, y + 9, 7, 4), 1, 2, -11, '#120c07'); s.petals(x + 8, y + 6, 1, 7, 9, 5, -5); M = s.disc(x + 8, y + 6, 6.6, 5.4); on(M); s.lay(M, 3, 3, -5); s.paint(M, '#e8921c'); put(s.disc(x + 8, y + 5.6, 2.8, 2.4), 5, 2.4, 0, '#ffd45a')

    # the royal streamer over kings and princes, in the wind
    for f in range(8):
        x, y = p.take('streamer', 58, 62, 6, 58)
        if not draw: continue
        wave = lambda t: math.sin(t * 5.2 - f * math.pi / 4) * 5 * t; top = [(x + 7 + 46 * t, y + 11 + wave(t) + t * 3) for t in np.linspace(0, 1, 12)]; low = [(q[0], q[1] + 20 - 5 * i / 11) for i, q in enumerate(top)]
        notch = (x + 40, (top[8][1] + low[8][1]) / 2); shape = top + [notch] + low[::-1]
        put(s.poly([(a, b + 0) for a, b in shape]), 4, 2, -8, '#e0a83a'); inn = nd.binary_erosion(s.poly(shape), iterations=5); s.paint(inn, TEAM)
        t = np.clip((s.x - x - 7) / 46, 0, 1); s.H = np.where(s.poly(shape), s.H + 3.4 * np.cos(t * 5.2 - f * math.pi / 4) * t, s.H); m = s.disc(x + 22, (top[4][1] + low[4][1]) / 2, 4.2); s.lay(m, 3, 2, -2); s.paint(m, '#ffd873')
        put(s.rect(x + 4, y + 8, x + 8.6, y + 61, 1.5), 6, 2.4, -3, '#b07a34'); [s.cut(s.rect(x + 4, y + q, x + 8.6, y + q + 1.4), 2, 1) for q in (34, 44, 54)]
        put(s.poly([(x + 6.3, y), (x + 11, y + 6), (x + 6.3, y + 11), (x + 1.6, y + 6)]), 7, 4, -1, '#ffd873')

    # health bar, eight times too large: copper trough with ends, and three enamels
    for i, (w, x0, x1) in enumerate(((24, 0, 40), (16, -20, 40), (24, -16, 24))):
        x, y = p.take('bar', w, 56)
        if draw:
            box = s.rect(x, y, x + w, y + 56); rr = lambda g_: s.rect(x + x0 + g_ * (i == 0), y + g_, x + x1 - g_ * (i == 2), y + 56 - g_, max(1, 12 - g_)) & box
            put(rr(0), 1, 1, -8, '#140b06'); put(rr(6), 9, 7, -7, '#c98f45'); M = rr(16); s.flat(M, -9, '#20110a')
    for n, c in (('good', '#4fae35'), ('mid', '#e0a424'), ('low', '#cf3420')):
        x, y = p.take(n, 16, 24)
        if draw: M = s.rect(x, y, x + 16, y + 24); on(M); s.H = np.where(M, -6 + 9 * np.sqrt(np.clip(1 - ((s.y - y - 11) / 14) ** 2, 0, 1)), s.H); s.paint(M, c); s.paint(s.rect(x, y + 3, x + 16, y + 8), '#d9f0b0' if n == 'good' else '#ffe9a0' if n == 'mid' else '#ffb090')

    # cord drawn round a crowd: corner studs and one length of twisted cord each way; the thin one marks the view on the overview map
    def cord(name, l, w, col, other='#8e2416'):
        for way in 'hv':
            sw, sh = (l, w + 4) if way == 'h' else (w + 4, l); x, y = p.take(name + way, sw, sh)
            if not draw: continue
            u, v = (s.x - x, s.y - y - w / 2 - 1) if way == 'h' else (s.y - y, s.x - x - w / 2 - 1); box = s.rect(x, y, x + sw, y + sh)
            on(box & (np.abs(v - .8) < w / 2 + 1.2)); s.paint(box, '#120c07'); M = box & (np.abs(v) < w / 2); ph = ((u + v * 1.1) % (l / 4)) / (l / 4)
            s.H = np.where(M, -6 + 4 * np.sqrt(np.clip(1 - (v / (w / 2)) ** 2, 0, 1)) + 2.2 * np.sin(math.pi * ph), s.H); s.paint(M, col); s.paint(M & (((u + v * 1.1) // (l / 4)) % 2 < 1), other)
    cord('cord_', 24, 5, '#e2ad48'); x, y = p.take('stud', 20, 20)
    if draw: put(s.disc(x + 10, y + 11, 9.6), 1, 1, -9, '#120c07'); put(s.disc(x + 10, y + 10, 8.4), 5, 4, -4, '#c8892f'); s.petals(x + 10, y + 10, 2.4, 8, 8, 4, 0); put(s.disc(x + 10, y + 10, 2.8), 6, 2.6, 1, '#ffe08a')
    cord('wire_', 16, 4, '#ffe6a0', '#e8b65a')

    # overview map: hall, house, soldier, king, rock, ore, fruit, call for help
    x, y = p.take('m_hall', 26, 24)
    if draw: ink = s.poly([(x, y + 12), (x + 4, y + 6), (x + 13, y), (x + 22, y + 6), (x + 26, y + 12), (x + 24, y + 24), (x + 2, y + 24)]); put(ink, 1, 1, -10, '#120a05'); put(s.rect(x + 4, y + 13, x + 22, y + 22), 5, 2, -8, '#e9d3a0'); put(s.poly([(x + 2, y + 13), (x + 6, y + 7), (x + 13, y + 2.4), (x + 20, y + 7), (x + 24, y + 13)]), 7, 5, -4, TEAM); s.flat(s.rect(x + 11, y + 15.5, x + 15, y + 22), -9, '#2a1208')
    x, y = p.take('m_house', 16, 15)
    if draw: put(s.poly([(x, y + 7), (x + 8, y), (x + 16, y + 7), (x + 15, y + 15), (x + 1, y + 15)]), 1, 1, -10, '#120a05'); put(s.rect(x + 3, y + 7, x + 13, y + 13), 4, 2, -8, '#e0c793'); put(s.poly([(x + 1.6, y + 8), (x + 8, y + 1.8), (x + 14.4, y + 8)]), 5, 4, -4, TEAM)
    x, y = p.take('m_unit', 12, 12)
    if draw: put(s.disc(x + 6, y + 6, 5.8), 1, 1, -10, '#120a05'); put(s.disc(x + 6, y + 6, 4.3), 7, 4.3, -5, TEAM); s.paint(s.disc(x + 4.8, y + 4.6, 1.5), '#ffffff')
    x, y = p.take('m_king', 18, 22)
    if draw: put(s.poly([(x + 1, y + 8), (x + 9, y), (x + 17, y + 8), (x + 17, y + 13), (x + 11, y + 13), (x + 11, y + 22), (x + 7, y + 22), (x + 7, y + 13), (x + 1, y + 13)]), 1, 1, -10, '#120a05'); put(s.disc(x + 9, y + 9.5, 7, 7) & (s.y < y + 11), 7, 6, -5, '#fff4d8'); put(s.rect(x + 2, y + 9.5, x + 16, y + 11.6), 4, 1, -2, TEAM); put(s.rect(x + 8, y + 11, x + 10, y + 21), 4, 1, -5, '#d9a441')
    for n, c, l in (('m_stone', '#cfcabd', 3), ('m_iron', '#5d3f55', 3), ('m_berry', '#ee9a26', 3)):
        x, y = p.take(n, 14, 12)
        if draw:
            for q, (u, v, r) in enumerate(((4.4, 7.6, 3.6), (9.6, 7.8, 3.6), (7, 4.4, 3.6))): put(s.disc(x + u, y + v, r + .9), 1, 1, -10, '#1a100a'); put(s.disc(x + u, y + v, r - .3), 5, 3, -5, c)
    for r in (9, 15, 22, 29):
        x, y = p.take('m_ping', 2 * r + 4, 2 * r + 4)
        if draw: c, d = x + r + 2, y + r + 2; put(s.disc(c, d, r + 1.6) & ~s.disc(c, d, r - 5), 1, 1, -10, '#120a05'); put(s.disc(c, d, r) & ~s.disc(c, d, r - 3.4), 5, 1.7, -6, GREY); [put(s.disc(c + (r - 1.7) * math.cos(a), d + (r - 1.7) * math.sin(a), 2.6), 5, 2.4, -3, '#cfcac0') for a in np.arange(8) * math.pi / 4]
    if draw: s.expo = .92; s.H = nd.gaussian_filter(s.H, .7); s.C = np.clip(s.C * (1 + .06 * s.noise(2.4, seed=9))[..., None], 0, 1); s.render('field_raw', 250, .6)


def cloth():
    """Painted cotton, bare where nobody has been yet: weave, folds, a madder border and a few faded flowers. 2:1 diamond, 300 x 150 screen px."""
    w, h = 600, 300; s = Slab(w, h, seed=33); u = (s.x / w + s.y / h) - .5; v = (s.y / h - s.x / w) + .5; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * 268; s.A = e > .6
    s.H = .32 * np.sin(s.x * math.pi / 1.5) + .32 * np.sin(s.y * math.pi / 1.5) + .8 * s.noise(40, seed=1) + .5 * s.noise(9, seed=2)
    for f in (.333, .667): s.H -= 2.2 * np.exp(-((u - f) * 268 / 2) ** 2) + 2.2 * np.exp(-((v - f) * 268 / 2) ** 2)
    s.C[:] = np.array(lin('#6b5232')) * (1 + .10 * s.noise(50, seed=3) + .07 * s.noise(6, seed=4))[..., None]
    wear = s.noise(5, seed=6) + .5 * s.noise(1.6, seed=7)
    s.paint((e > 7) & (e < 19) & (wear > -1.5), '#5e1f14'); s.paint((e > 11.5) & (e < 14.5) & (wear > -1.2), '#a5823e'); s.paint((e > 21) & (e < 22.6) & (wear > -.9), '#2c2a3c')
    X, Y = u * 268, v * 268
    for i in range(1, 6):
        for j in range(1, 6):
            a, b = i * 268 / 6, j * 268 / 6; dx, dy = X - a, Y - b; r = np.hypot(dx, dy); t = np.arctan2(dy, dx); fl = r < 10.5 * (.62 + .38 * np.abs(np.cos(t * 3 + i + j))); s.paint(fl & (wear > -.5), '#55301d' if (i + j) % 2 else '#353446'); s.paint((r < 2.6) & (wear > -1), '#a5823e')
    s.expo = .62; s.render('cloth', 40, .95)


def pack():
    """Cut the sheet, make the health bar in five sizes, write picture and list. metal() in the game divides by 215 for these."""
    sheet(False); src = Image.open(os.path.join(OUT, 'field_raw.png')).convert('RGBA'); im = Image.new('RGBA', (W, H + 40)); out = {}; X = 4; Y = H
    for n, v in CELLS.items():
        if n in ('bar', 'good', 'mid', 'low'): continue
        out[n] = v
        for c in v: b = (c[0], c[1], c[0] + c[2], c[1] + c[3]); im.paste(src.crop(b), b[:2])
    for u in (1, 2, 3, 4, 5):
        for n in ('bar', 'good', 'mid', 'low'):
            for c in CELLS[n]:
                w, h = c[2] * u // 8, c[3] * u // 8; q = src.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])); a = np.array(q).astype(float); a[..., :3] *= a[..., 3:] / 255; k = 8 // math.gcd(8, u)
                q = Image.fromarray(np.clip(np.array(Image.fromarray(a.astype(np.uint8)).resize((w, h), Image.BOX)), 0, 255).astype(np.uint8)); d = np.array(q); rgb = d[..., :3] / np.maximum(d[..., 3:] / 255, .01); d[..., :3] = np.clip(rgb * (1.22 if u < 3 else 1.1), 0, 255); d[..., 3] = np.where(d[..., 3] > 110, 255, 0)
                im.paste(Image.fromarray(d), (X, Y)); out.setdefault(n + str(u), []).append([X, Y, w, h, 0, 0]); X += w + 2
    im = im.crop((0, 0, W, Y + 36)); a = np.array(im); a[a[..., 3] == 0] = 0; rgb = Image.fromarray(a[..., :3]).quantize(255, method=Image.MEDIANCUT, kmeans=1); save_png(Image.fromarray(np.dstack([np.array(rgb.convert('RGB')), a[..., 3]])), os.path.join(UI, 'field.png'))
    open(os.path.join(UI, 'field.json'), 'w').write('{\n' + ',\n'.join('"%s": %s' % (n, json.dumps(v, separators=(',', ':'))) for n, v in out.items()) + '\n}\n'); print(os.path.getsize(os.path.join(UI, 'field.png')))


if __name__ == '__main__': {'sheet': sheet, 'cloth': cloth, 'pack': pack}[WHAT]()
