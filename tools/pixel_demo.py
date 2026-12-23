"""Builds art/pixel/demo.gif and art/pixel/sheet.png from the sprites the game loads (needs pillow, numpy)."""
import json, os
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D, SPR = os.path.join(ROOT, 'art', 'pixel'), os.path.join(ROOT, 'assets', 'sprites')
MAN = json.load(open(os.path.join(SPR, 'manifest.json')))
RED, BLUE = (200, 55, 45), (47, 111, 181)     # same team colours as js/data.js


def tint(name, colour):
    """The same recolouring the game does: magenta becomes the player's colour, shading kept."""
    a = np.array(Image.open(os.path.join(SPR, name + '.png')).convert('RGBA')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = np.maximum(r, b)
    k = (a[..., 3] > 8) & (m >= 24) & (g <= m * .62) & (abs(r - b) <= m * .45)
    L = np.minimum(1, m / 255 * 1.12)[..., None]; q = (g / np.maximum(m, 1))[..., None]
    a[..., :3] = np.where(k[..., None], (np.array(colour) * (1 - q) + 255 * q) * L, a[..., :3])
    return Image.fromarray(a.astype(np.uint8))


SHEETS = {(u, c): tint(u, c) for u in ('swordsman', 'spearman', 'archer', 'villager', 'horseman', 'chariot', 'elephant') for c in (RED, BLUE)}
house = tint('house', RED)
rng = np.random.default_rng(3)


def ground(w, h):
    cloud = lambda s: np.array(Image.fromarray((rng.random((h // s + 2, w // s + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(float) / 255
    t = .5 * cloud(28) + .3 * cloud(9) + .2 * rng.random((h, w))
    pal = np.array([[78, 104, 44], [86, 114, 48], [94, 124, 52], [102, 132, 56], [112, 140, 62]])
    return Image.fromarray(pal[np.clip(((t - .3) / .4 * 5).astype(int), 0, 4)].astype(np.uint8)).convert('RGBA')


def put(bg, unit, colour, d, anim, i, x, y, fade=1.):
    m = MAN['units'][unit]; s, n = m['anims'][anim]
    sx, sy, w, h, ax, ay = m['frames'][m['dirs'].index(d) * (len(m['frames']) // len(m['dirs'])) + s + min(i, n - 1)]
    im = SHEETS[unit, colour].crop((sx, sy, sx + w, sy + h))
    if fade < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * fade)))
    bg.alpha_composite(im, (int(x * K) - ax, int(y * K) - ay))


K = MAN['units']['swordsman'].get('pixel', 1)      # sprite pixels per map pixel
W, H = int(440 * K), int(250 * K)
grass, frames, times = ground(W, H), [], []
h = MAN['buildings']['house']
for i in range(76):
    bg = grass.copy(); bg.alpha_composite(house, (int(220 * K) - h['ax'], int(112 * K) - h['ay']))
    # right is +x-y on the map, which is direction 7; left is 3
    j = i - 16; xa, xb = 70 + min(i, 16) * 7.5, 370 - min(i, 16) * 7.5; dead = j - 26
    if dead >= 0:      # the fall, then the stages of decay, then gone
        k = (dead - 8) // 4
        if dead < 8: put(bg, 'swordsman', BLUE, 3, 'die', dead, xb, 208)
        elif k < 5: put(bg, 'swordsman', BLUE, 3, 'rot', k, xb, 208)
        elif dead < 32: put(bg, 'swordsman', BLUE, 3, 'rot', 4, xb, 208, 1 - (dead - 27) / 5)
    put(bg, 'archer', RED, 7, *(('walk', i % 8) if i < 16 else ('attack', j % 8) if dead < 0 else ('idle', 0)), xa - 58, 196)
    if dead < 0: put(bg, 'swordsman', BLUE, 3, *(('walk', i % 8) if j < 0 else ('attack', (j + 4) % 8)), xb, 208)
    put(bg, 'spearman', RED, 7, *(('walk', i % 8) if i < 16 else ('attack', j % 8) if dead < 0 else ('idle', 0)), xa, 210)
    put(bg, 'villager', RED, 1, 'build', i % 6, 330, 118)
    frames.append(bg.convert('RGB').resize((W * 2, H * 2), 0)); times.append(90 if dead < 8 else 170)
P = frames[45].quantize(220)
q = [f.quantize(palette=P, dither=0) for f in frames]
q[0].save(os.path.join(D, 'demo.gif'), save_all=True, append_images=q[1:], duration=times, loop=0, optimize=False)
frames[24].save(os.path.join(D, 'scene.png')); frames[60].save(os.path.join(D, 'scene_end.png'))

cols = [('idle', 0), ('walk', 1), ('walk', 5), ('attack', 2), ('attack', 4), ('attack', 5), ('die', 2), ('die', 4), ('die', 7), ('rot', 2), ('rot', 3), ('rot', 4)]
units = ['swordsman', 'spearman', 'archer', 'villager']
s = Image.new('RGBA', (int(len(cols) * 110 * K), int(8 * 104 * K)), (98, 128, 58, 255))
for y in range(8):
    for x, (a, f) in enumerate(cols): put(s, units[y // 2], RED if y % 2 == 0 else BLUE, (0, 3)[y % 2], a, f, x * 110 + 52, y * 104 + 76)
s.resize((s.width * 2, s.height * 2), 0).convert('RGB').save(os.path.join(D, 'sheet.png'))

# mounted units have a sheet of their own
units = ['horseman', 'chariot', 'elephant']; cw, ch = 220, 190
s = Image.new('RGBA', (int(len(cols) * cw * K), int(6 * ch * K)), (98, 128, 58, 255))
for y in range(6):
    for x, (a, f) in enumerate(cols): put(s, units[y // 2], RED if y % 2 == 0 else BLUE, (0, 3)[y % 2], a, f, x * cw + 105, y * ch + 125)
s.convert('RGB').save(os.path.join(D, 'sheet_mounted.png'))
