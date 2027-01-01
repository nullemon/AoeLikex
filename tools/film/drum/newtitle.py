"""python newtitle.py in.mp4 out.mp4 <steam logo png> <title font ttf> [only,n,...]   scene 11 of The Drum: the old thin name is taken out of the sky, the name of the Steam pictures comes in, large, with a dark edge; the second line bigger and bright."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, binary_dilation, median_filter, affine_transform, maximum_filter
W, H = 1920, 1080; src, dst, logo, font = sys.argv[1:5]; only = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
Y0, Y1 = 0, 420                       # the strip of sky that is worked on
def frames():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
# 1. where the old letters stand: always at the same place, so the mean of the last second shows them
last = [f[Y0:Y1].astype(np.float32) for n, f in enumerate(frames()) if n >= 130]; m = np.mean(last, 0)
s = m[::4, ::4]; med = np.stack([median_filter(s[..., k], 45) for k in range(3)], -1); med = np.stack([np.asarray(Image.fromarray(med[..., k]).resize((W, Y1 - Y0), Image.BICUBIC)) for k in range(3)], -1)
old = np.abs(m - med).max(-1) > 7; old[:60] = old[292:] = False; old[:, :200] = old[:, 1720:] = False; old = binary_dilation(old, iterations=9); weight = (~old).astype(np.float32)
# the real clouds of picture 28, before the old name came, carried along with the camera (shift and size found in the free sky), put behind the letters
from scipy.optimize import minimize
from scipy.ndimage import map_coordinates
REF = None; WAY = {}
def warp(r, p, st=1):      # p: shift x, shift y, size
    yy, xx = np.mgrid[0:Y1:st, 0:W:st].astype(np.float32); return [960 + (xx - 960) * p[2] + p[0], 200 + (yy - 200) * p[2] + p[1]]
def track():      # found once (dy of the sky against picture 28); the camera only rises, it does not turn or zoom
    global REF
    for n, f in enumerate(frames()):
        if n == 28: REF = f[Y0:Y1].astype(np.float32).copy(); break
    from scipy.interpolate import PchipInterpolator as PI
    u = PI([28, 38, 48, 58, 68, 78, 88, 98, 108, 118, 128, 138, 148, 158, 167], [0, 10.12, 20.86, 32.12, 42.81, 51.8, 60.3, 67.3, 73.9, 79.6, 84.0, 86.1, 87.3, 87.6, 87.9]); return lambda n: (0., float(u(n)), 1.)
WAYF = track(); soft = np.clip(G(binary_dilation(old, iterations=5).astype(np.float32), 3.), 0, 1); soft[old] = 1; soft = soft[..., None]
def clean(a, n):
    x, y = warp(None, WAYF(n)); pl = np.stack([map_coordinates(REF[..., k], (y, x), order=1, mode='nearest') for k in range(3)], -1); d = a - pl; w = G(weight, 34); d = np.stack([G(d[..., k] * weight, 34) for k in range(3)], -1) / np.maximum(w, 1e-4)[..., None]      # same light as round about
    return a * (1 - soft) + (pl + d) * soft
# 2. the new name, one line, from the logo of the Steam pictures
L = Image.open(logo).convert('RGBA'); A = np.asarray(L)[..., 3]; rows = np.flatnonzero(A.max(1) > 20); gap = np.flatnonzero(np.diff(rows) > 4)[0]; r0, r1, r2, r3 = rows[0], rows[gap], rows[gap + 1], rows[-1]
def cut(a, b): c = np.flatnonzero(A[a:b + 1].max(0) > 20); return L.crop((c[0], a, c[-1] + 1, b + 1))
one, two = cut(r0, r1), cut(r2, r3); CAP = 158; one = one.resize((round(one.width * CAP / one.height), CAP), Image.LANCZOS); two = two.resize((round(two.width * CAP / two.height), CAP), Image.LANCZOS); sp = 74; w_ = one.width + sp + two.width; TOP = 54
name = Image.new('RGBA', (W, Y1)); x = (W - w_) // 2; name.paste(one, (x, TOP)); name.paste(two, (x + one.width + sp, TOP)); X0, X1 = x, x + w_
F = ImageFont.truetype(font, 68); by = Image.new('L', (W, Y1)); d = ImageDraw.Draw(by); t_ = 'A Game by Kang Way'; tr = 5; ws = [F.getlength(c) + tr for c in t_]; x = (W - sum(ws) + tr) / 2; BX0, BX1 = x, x + sum(ws); base = TOP + CAP + 76
for c, q in zip(t_, ws): d.text((x, base), c, 255, F, anchor='ls', stroke_width=1); x += q
def layer(rgb, al, edge, soft):
    al = al.astype(np.float32) / 255; ed = np.clip(G(maximum_filter(al, size=2 * edge + 1), .9), 0, 1); sh = np.clip(G(maximum_filter(al, size=2 * edge + 5), soft) * 1.25, 0, 1); sh = np.roll(sh, 5, 0); return rgb.astype(np.float32), al, ed, sh
nm = np.asarray(name); lum = nm[..., :3].astype(np.float32); lum = np.clip((lum - 128) * 1.16 + 142, 0, 255); N_ = layer(lum, nm[..., 3], 2, 14)
yy = np.clip((np.arange(Y1) - (base - 56)) / 60, 0, 1)[:, None, None]; cream = np.array((255, 247, 226.)) * (1 - yy) + np.array((250, 222, 168.)) * yy; B_ = layer(np.broadcast_to(cream, (Y1, W, 3)), np.asarray(by), 2, 10)
xs = np.arange(W, dtype=np.float32)[None]; ys = np.arange(Y1, dtype=np.float32)[:, None]; ease = lambda a, b, n: float(np.clip((n - a) / (b - a), 0, 1)) ** 2 * (3 - 2 * float(np.clip((n - a) / (b - a), 0, 1)))
def put(a, lay, n, a0, a1, x0, x1, glint2=None):
    rgb, al, ed, sh = lay; 
    if n < a0: return a
    u = (xs - x0) / (x1 - x0) + .04 * (ys - 140) / 168; g = (n - a0) / (a1 - a0) * 1.25 - .08; show = np.clip((g - u) / .14, 0, 1); show = show * show * (3 - 2 * show); fl = np.exp(-((u - g + .07) / .05) ** 2)
    if glint2 is not None: fl = fl + .55 * np.exp(-((u - (n - glint2) / 30.) / .045) ** 2)
    a = a * (1 - (sh * show * .62)[..., None]); e = (ed * show)[..., None]; a = a * (1 - e) + np.array((30, 15, 8.)) * e; c = rgb + (255 - rgb) * np.clip(fl, 0, 1)[..., None] * .75; k = (al * show)[..., None]; return a * (1 - k) + c * k
deep = np.clip(1 - ys / 395, 0, 1); deep = (deep * deep * (3 - 2 * deep))[..., None] * (1 - np.array((.40, .60, .84)))      # the sky grows deeper towards the top, as on the Steam pictures
out = None if only else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'fast', '-crf', '11', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', dst], stdin=subprocess.PIPE)
rn = np.random.RandomState(1)
for n, f in enumerate(frames()):
    if only and n not in only: continue
    a = f[Y0:Y1].astype(np.float32)
    if n >= 29: a = clean(a, n)
    a = a * (1 - deep * ease(20, 75, n)); a = put(a, N_, n, 31, 66, X0, X1, 112); a = put(a, B_, n, 62, 86, BX0, BX1); a += rn.uniform(-.5, .5, a.shape[:2] + (1,))
    o = f.copy(); o[Y0:Y1] = np.clip(a + .5, 0, 255).astype(np.uint8)
    if only: Image.fromarray(o).save('%s_%03d.png' % (dst, n))
    else: out.stdin.write(o.tobytes())
if out: out.stdin.close(); out.wait()
