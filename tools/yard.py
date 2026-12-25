"""What people keep beside a house: water pots, a pile of wood, a small bed of vegetables (js/render.js, sights). Cut out of pictures that are there already.

    python3 tools/yard.py            writes pots.png, woodpile.png, bed.png into assets/sprites and names them in manifest.json (decor)
"""
import json, os, sys
import numpy as np
from PIL import Image
SPR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sprites'); DARK = (10, 12, 8, 112)
pic = lambda f: np.array(Image.open(os.path.join(SPR, f)).convert('RGBA'))


def lay(size, parts, shadows):      # parts: (picture, x, y) from the back to the front; shadows: (x, y, rx, ry) under all of them
    w, h = size; out = Image.new('RGBA', size); a = np.array(out); Y, X = np.mgrid[:h, :w]
    for x, y, rx, ry in shadows: a[((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 <= 1] = DARK
    out = Image.fromarray(a)
    for p, x, y in parts: i = Image.fromarray(p); out.paste(i, (x, y), i.getchannel('A').point(lambda v: 255 if v > 200 else 0))
    return out


def pots():
    g = pic('ghat.png'); Y, X = np.mgrid[:g.shape[0], :g.shape[1]]; cut = []
    for x, y, rx, ry, rim, rw, rh in ((126.6, 94.3, 12.2, 10.8, 84.0, 7.6, 4.0), (247.4, 56.3, 13.4, 12.4, 44.0, 8.4, 4.4), (270.2, 60.6, 9.7, 9.8, 51.2, 6.6, 3.8)):      # belly, rim
        k = (((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 <= 1) | (((X - x) / rw) ** 2 + ((Y - rim) / rh) ** 2 <= 1) | ((abs(X - x) < rw * .82) & (Y > rim) & (Y < y))
        p = g.copy(); p[..., 3] = k * 255; ys, xs = np.nonzero(k); cut.append(p[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    one, tall, small = cut
    return lay((86, 52), [(tall, 24, 4), (small, 50, 12), (one, 6, 16)], [(40, 32, 20, 7), (66, 32, 16, 6), (26, 39, 18, 6)]), (36, 34)


def woodpile():
    x, y, w, h = json.load(open(os.path.join(SPR, 'bits.json')))['wood_load'][0][:4]; p = pic('bits.png')[y:y + h, x:x + w]; q = p[:, ::1].copy(); q[..., :3] = q[..., :3] * .82
    return lay((112, 74), [(q, 34, 14), (p, 8, 28), (p, 25, 4)], [(66, 50, 38, 11), (42, 60, 30, 8)]), (48, 48)


def bed(U=.62, V=.80):      # the hindmost of the four plots of a rice field with young plants, made smaller by leaving out its middle
    m = json.load(open(os.path.join(SPR, 'manifest.json')))['stages']['farm_s']['frames'][1]; f = pic('farm_s.png')[m[1]:m[1] + m[3], m[0]:m[0] + m[2]]
    back, left, right = np.array((187., 8.)), np.array((104., 50.)), np.array((272., 48.)); a, b = right - back, left - back      # its corners in the picture
    W, H = int((a[0] * U - b[0] * V)) + 16, int(a[1] * U + b[1] * V) + 18; ox, oy = -b[0] * V + 8, 9.; out = np.zeros((H, W, 4), np.uint8); inv = np.linalg.inv(np.array([a, b]).T)
    for y in range(H):
        for x in range(W):
            u, v = inv @ np.array((x + .5 - ox, y + .5 - oy))
            if W - x < 6: continue
            if not (-.055 < u < U + .055 and -.055 < v < V + .055): continue
            s = back + a * (u if u < U / 2 else u + 1 - U) + b * (v if v < V / 2 else v + 1 - V); sx, sy = int(s[0]), int(s[1])
            if 0 <= sx < f.shape[1] and 0 <= sy < f.shape[0] and f[sy, sx, 3] > 200: out[y, x] = f[sy, sx]
    return Image.fromarray(out), (int(ox), int(oy) + 4)


def main():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender')); new = {}
    for n, make in (('pots', pots), ('woodpile', woodpile), ('bed', bed)):
        im, (ax, ay) = make(); im.save(os.path.join(SPR, n + '.png'), optimize=True); new[n] = dict(ax=ax, ay=ay, file=n + '.png', h=im.height, pixel=2.0, w=im.width)
    p = os.path.join(SPR, 'manifest.json'); text = open(p).read(); m = json.loads(text); m['decor'].update(new)
    lead = 1 if text.startswith('{\n ') else None; open(p + '.t', 'w').write(json.dumps(m, indent=lead, sort_keys=True) + ('\n' if text.endswith('\n') else '')); os.replace(p + '.t', p); print(new)


if __name__ == '__main__': main()
