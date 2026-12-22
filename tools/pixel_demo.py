"""Builds art/pixel/demo.gif and art/pixel/sheet.png from the pixel sprites (needs pillow, numpy)."""
import os
import numpy as np
from PIL import Image, ImageFilter
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art', 'pixel')
FW, FH, AX, AY = 128, 112, 64, 76
red = Image.open(os.path.join(D, 'soldier.png')); house = Image.open(os.path.join(D, 'house.png'))
a = np.array(red); r, g, b = (a[..., i].astype(int) for i in range(3))
k = (r > 2.1 * g) & (r > 1.9 * b) & (r > 70) & (a[..., 3] == 255)
n = a.copy(); n[k, 0], n[k, 1], n[k, 2] = b[k] * .7, np.minimum(255, g[k] * 1.5 + 14), np.minimum(255, r[k] * .95)
blue = Image.fromarray(n)
W, H = 400, 230
rng = np.random.default_rng(3)
def cloud(s): return np.array(Image.fromarray((rng.random((H // s + 2, W // s + 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(float) / 255
t = .5 * cloud(28) + .3 * cloud(9) + .2 * rng.random((H, W))
pal = np.array([[78, 104, 44], [86, 114, 48], [94, 124, 52], [102, 132, 56], [112, 140, 62]])
grass = Image.fromarray(pal[np.clip(((t - .3) / .4 * 5).astype(int), 0, 4)].astype(np.uint8)).convert('RGBA')
def put(bg, sheet, f, d, x, y, flip=False):
    c = sheet.crop((f * FW, (d - 1) * FH, (f + 1) * FW, d * FH)); ax = AX
    if flip: c = c.transpose(Image.FLIP_LEFT_RIGHT); ax = FW - AX
    bg.alpha_composite(c, (int(x) - ax, int(y) - AY))
WALK, ATK, DIE = 1, 9, 17
frames = []
for i in range(78):
    bg = grass.copy(); bg.alpha_composite(house, (200 - 92, 104 - 122 + 16))
    w = min(i, 17); xa, xb = 52 + w * 7, 352 - w * 7; y = 184
    fa = WALK + i % 8 if i < 17 else 0; fb = fa
    j = i - 18
    if 0 <= j < 32: fa = ATK + j % 8
    if 4 <= j < 28: fb = ATK + (j - 4) % 8
    if j >= 28: fb = DIE + min(7, j - 28)
    elif j < 4 and j >= 0: fb = 0
    put(bg, blue, fb, 3, xb, y - 2); put(bg, red, fa, 3, xa, y, True)
    frames.append(bg.convert('RGB').resize((W * 2, H * 2), 0))
P = frames[40].quantize(200)
q = [f.quantize(palette=P, dither=0) for f in frames]
q[0].save(os.path.join(D, 'demo.gif'), save_all=True, append_images=q[1:], duration=90, loop=0, optimize=False)
cols = [0, 1, 3, 5, 7, 10, 12, 14, 18, 20, 22, 24]
s = Image.new('RGBA', (len(cols) * 96, 5 * 104), (98, 128, 58, 255))
for y in range(5):
    for x, f in enumerate(cols): s.alpha_composite(red.crop((f * FW + 12, y * FH + 4, f * FW + 108, y * FH + 108)), (x * 96, y * 104))
s.resize((s.width * 2, s.height * 2), 0).convert('RGB').save(os.path.join(D, 'sheet.png'))
frames[41].save(os.path.join(D, 'scene.png')); frames[77].save(os.path.join(D, 'scene_end.png'))
