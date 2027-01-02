"""Gold letters of the title for both trailers.  gold(lines, cap=..) -> premultiplied-free RGBA float array (1080,1920,4) 0..1 (sRGB), drop shadow and dark edge included.
lines: list of (text, capital height in pixels); centred on x=.5, the block's middle at cy (0..1). logo() gives the real LEGENDS OF INDIA of the logo.
over(pic_uint8, layer, a=1.) lays it on. reveal(layer, k): light runs over the letters from left to right, k 0..1.   python gold.py test.png bg.png 'FIRST LINE|SECOND'"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, maximum_filter, distance_transform_edt as EDT
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.environ.get('GOLD_DIR', HERE); W, H = 1920, 1080
FONT = os.path.join(T, 'bharat-title.ttf'); LOGO = os.path.join(T, 'logo.png')
def _dress(rgb, al, edge=3, soft=16, dark=.7):
    ed = np.clip(G(maximum_filter(al, size=2 * edge + 1), .9), 0, 1); sh = np.roll(np.clip(G(maximum_filter(al, size=2 * edge + 9), soft) * 1.3, 0, 1), 5, 0) * dark
    A = 1 - (1 - sh) * (1 - ed); c = np.zeros((H, W, 3), 'f4') + np.array((.05, .025, .01), 'f4'); O = 1 - (1 - A) * (1 - al); c = (c * (A * (1 - al))[..., None] + rgb * al[..., None]) / np.maximum(O, 1e-4)[..., None]
    return np.concatenate([c, O[..., None]], -1).astype('f4')
def gold(lines, cy=.5, lead=1.55, track=.07, dark=.7):
    al = np.zeros((H, W), 'f4'); rgb = np.zeros((H, W, 3), 'f4'); tot = sum(c * lead for _, c in lines) - lines[-1][1] * (lead - 1); y = cy * H - tot / 2
    for text, cap in lines:
        f0 = ImageFont.truetype(FONT, 1000); bb = f0.getbbox('H', anchor='ls'); f = ImageFont.truetype(FONT, round(1000 * cap / -bb[1])); tr = track * cap; ws = [f.getlength(c) + tr for c in text]; w = sum(ws) - tr
        if w > W * .9: raise ValueError(f'too wide ({w:.0f}): {text}')
        im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); x = (W - w) / 2; base = y + cap
        for c, q in zip(text, ws): d.text((x, base), c, 255, f, anchor='ls'); x += q
        a = np.asarray(im).astype('f4') / 255; v = np.clip((np.arange(H)[:, None] - y) / cap, 0, 1); top, mid, low = (np.array(k, 'f4') / 255 for k in ((255, 236, 158), (246, 196, 72), (176, 112, 26)))
        g = np.where(v[..., None] < .5, top + (mid - top) * (v[..., None] * 2), mid + (low - mid) * (v[..., None] * 2 - 1)) * np.ones((1, W, 1), 'f4')
        h = G(np.minimum(EDT(a > .5), cap * .09), 1.); gy, gx = np.gradient(h); g = np.clip(g + ((-gx - gy) * -.17)[..., None] * np.array((1, .85, .5), 'f4') * -1 * 1., 0, 1)      # bevel, light from above left
        rgb = np.where(a[..., None] > 0, g, rgb); al = np.maximum(al, a); y += cap * lead
    return _dress(rgb, al, 3, max(8, lines[0][1] * .16), dark)
def logo(width=1500, cy=.45, dark=.7):
    """the real name, in one line, from the picture of the Steam logo"""
    L = Image.open(LOGO).convert('RGBA'); A = np.asarray(L)[..., 3]; rows = np.flatnonzero(A.max(1) > 20); g = np.flatnonzero(np.diff(rows) > 4)[0]; r = rows[0], rows[g], rows[g + 1], rows[-1]
    def cut(a, b): c = np.flatnonzero(A[a:b + 1].max(0) > 20); return L.crop((c[0], a, c[-1] + 1, b + 1))
    one, two = cut(*r[:2]), cut(*r[2:]); cap = 200; one, two = (q.resize((round(q.width * cap / q.height), cap), Image.LANCZOS) for q in (one, two)); sp = round(cap * .47); im = Image.new('RGBA', (one.width + sp + two.width, cap)); im.paste(one, (0, 0)); im.paste(two, (one.width + sp, 0))
    im = im.resize((width, round(cap * width / im.width)), Image.LANCZOS); N = Image.new('RGBA', (W, H)); N.paste(im, ((W - width) // 2, round(cy * H - im.height / 2))); n = np.asarray(N).astype('f4') / 255; return _dress(n[..., :3], n[..., 3], 2, 16, dark)
def reveal(layer, k):
    u = np.linspace(0, 1, W, dtype='f4')[None]; x = np.flatnonzero(layer[..., 3].max(0) > .05); u = (u * W - x[0]) / (x[-1] - x[0]); g = k * 1.3 - .1; s = np.clip((g - u) / .14, 0, 1); s = s * s * (3 - 2 * s); o = layer.copy(); fl = np.exp(-((u - g + .07) / .05) ** 2)[..., None] * (layer[..., :3].max(-1, keepdims=True) > .3)
    o[..., :3] += (1 - o[..., :3]) * fl * .7; o[..., 3] *= s; return o
def over(pic, layer, a=1.): k = layer[..., 3:] * a; return np.clip(pic.astype('f4') * (1 - k) + layer[..., :3] * 255 * k + .5, 0, 255).astype('u1')
if __name__ == '__main__':
    b = np.asarray(Image.open(sys.argv[2]).convert('RGB').resize((W, H))); l = logo() if sys.argv[3] == 'LOGO' else gold([(t, 104) for t in sys.argv[3].split('|')]); Image.fromarray(over(b, l)).save(sys.argv[1])
