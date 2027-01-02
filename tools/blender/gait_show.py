"""Old steps beside the new ones, for the owner to look at (run from the top folder of the game, after the new sheet is in the game).

    python3 tools/blender/gait_show.py <kind> <folder>        <folder>/<kind>.png and <kind>.gif
The pictures come from the sheets of the game, enlarged without smoothing; the owner's colour is put in as vermilion. In the moving picture the marks on the ground go by exactly as fast as he rides.
"""
import sys, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
if len(sys.argv) != 3: sys.exit(__doc__)
K, OUT = sys.argv[1:]; P = 'assets/sprites/'; U = json.load(open(P + 'manifest.json'))['units'][K]; N = len(U['frames']) // 8; GRASS, SHEETS = (112, 128, 72), []
for f in U['files']:
    a = np.array(Image.open(P + f).convert('RGBA')).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; own = (np.minimum(r, b) > g + 24) & (abs(r - b) < .25 * np.maximum(r, b)); k = ((r + b) / 2 - g)[own][:, None]
    a[own, :3] = np.minimum(255, k / 255 * np.array((200, 55, 45)) * 1.1 + g[own][:, None]); SHEETS.append(Image.fromarray(a.astype(np.uint8)))
font = lambda s: ImageFont.load_default(s)
def put(W, d, anim, i, x, y):
    s, n = U['anims'][anim]; q = U['frames'][d * N + s + i % n]; c = SHEETS[q[6] if len(q) > 6 else 0].crop((q[0], q[1], q[0] + q[2], q[1] + q[3])); W.paste(c, (x - q[4], y - q[5]), c)

# the still picture: old on the left, new on the right
w, h, z = 290, 210, 2; WALKS = 'amble' in U['anims']; rows = [(d, m, n, a, 0) for d in (7, 1) for m, n, a in ((('amble', 'Walk', 2),) if WALKS else ()) + (('march', 'Trot', 2), ('run', 'Gallop', 4))]; W = Image.new('RGB', (w * 4, h * len(rows)), GRASS)
for r, (d, anim, _, a, _b) in enumerate(rows):
    for c, i in enumerate((a // 2, a // 2 + 4)): put(W, d, 'walk', i, c * w + 120, r * h + 170)
    for c, i in enumerate((a, a + 8)): put(W, d, anim, i, (c + 2) * w + 120, r * h + 170)
W = W.resize((W.width * z, W.height * z), 0); D = ImageDraw.Draw(W); D.line((2 * w * z, 0, 2 * w * z, W.height), fill=(235, 230, 210), width=4)
for r, row in enumerate(rows):
    for x, t in ((0, 'Old walk'), (2 * w * z, 'New: ' + row[2].lower())): D.text((x + 14, r * h * z + 8), t, font=font(24), fill=(250, 246, 230), stroke_width=2, stroke_fill=(40, 44, 24))
os.makedirs(OUT, exist_ok=True); W.save(os.path.join(OUT, K + '.png'), optimize=True)

# the moving picture: 2.88 seconds that close without a jump
T, FPS = 2.88, 25; F = round(T * FPS); pace = U['pace']; pics = []; w, h, L = 270, 210, 90.51      # L: points of a tile along the picture
cols = [('walk', 5, 'Old walk', 8 / 4.5), *([('amble', 3, 'New: walk', 16 / pace['amble'])] if WALKS else []), ('march', 4, 'New: trot', 16 / pace['march']), ('run', 5, 'New: gallop', 16 / pace['run'])]
for f in range(F):
    W = Image.new('RGB', (w * len(cols), h * 2), GRASS); D = ImageDraw.Draw(W)
    for c, (anim, rounds, _, long) in enumerate(cols):
        G = Image.new('RGB', (w, h), GRASS); g = ImageDraw.Draw(G); way = f / F * rounds * long * L; m = round(rounds * long * L / 90); step = rounds * long * L / m
        for k in range(-1, 6):      # marks on the ground, in two rows
            x = k * step - way % step + 20; g.line((x, 172, x + 12, 172), fill=(86, 100, 54), width=3); g.line((x + step / 2, 196, x + step / 2 + 12, 196), fill=(86, 100, 54), width=3)
        n = U['anims'][anim][1]; i = int((f + .01) / F * rounds * n); put(G, 7, anim, i, 120, 165); W.paste(G, (c * w, 0)); G = Image.new('RGB', (w, h), GRASS); put(G, 1, anim, i, 130, 150); W.paste(G, (c * w, h))
    W = W.resize((W.width * 2, W.height * 2), 0); D = ImageDraw.Draw(W)
    for c, q in enumerate(cols): D.text((c * w * 2 + 14, 8), q[2], font=font(24), fill=(250, 246, 230), stroke_width=2, stroke_fill=(40, 44, 24)); c and D.line((c * w * 2, 0, c * w * 2, W.height), fill=(235, 230, 210), width=3)
    pics.append(W)
pal = pics[0].quantize(255, dither=0); Q = [p.quantize(palette=pal, dither=0) for p in pics]; Q[0].save(os.path.join(OUT, K + '.gif'), save_all=True, append_images=Q[1:], duration=40, loop=0, optimize=False)
print(K, [os.path.getsize(os.path.join(OUT, K + e)) // 1024 for e in ('.png', '.gif')], 'KB')
