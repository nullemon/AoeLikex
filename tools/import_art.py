"""Turns the hand-supplied building and scenery art (art/source) into game sprites.

    python tools/import_art.py            # writes assets/sprites/*.png and updates manifest.json
Needs pillow and numpy.
"""
import os, json
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, 'art', 'source'), os.path.join(ROOT, 'assets', 'sprites')
TILE = 128  # sprite pixels per tile width (the game draws sprites at half size)
STRETCH = 1.1  # the art is drawn from a slightly lower camera than the game's 2:1 grid

# game id: (file, footprint in tiles, plot width as a share of the footprint)
BUILDINGS = {
    'town': ('Royal_Hall', 4, 1.0), 'house': ('House', 2, 1.0), 'storehouse': ('Storehouse', 2, 1.04),
    'farm': ('Farm', 3, 1.0), 'barracks': ('Barracks', 3, 1.04), 'range': ('Archery_Yard', 3, 1.04),
    'stable': ('Stable', 3, 1.04), 'elephantpen': ('Elephant_Stockade', 4, 1.0), 'tower': ('Watchtower', 2, 0.8),
}
# game id: (file, sprite width, how far up from the bottom the ground contact point is, shadow width)
NODES = {
    'tree0': ('Sal', 120, 0.03, 0.8), 'tree1': ('Banyan', 250, 0.04, 0.9), 'tree2': ('Palm', 150, 0.03, 0.6),
    'tree3': ('Mango', 170, 0.04, 0.8), 'berry': ('Fruit_Grove', 190, 0.12, 0.9),
    'stone': ('Stone_Outcrop', 170, 0.2, 0.0), 'iron': ('Iron_Outcrop', 170, 0.2, 0.0),
}


def cut(path):
    im = Image.open(path).convert('RGBA')
    return im, im.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox()


def team_shade(im, name):
    """Keep the cloth shading in the magenta team areas so recoloured banners are not flat."""
    mp, sp = os.path.join(SRC, 'Masks', 'Buildings', name + '.png'), os.path.join(SRC, 'Shaded', name + '.png')
    if not (os.path.exists(mp) and os.path.exists(sp)):
        return im
    a = np.array(im)
    m = np.array(Image.open(mp).convert('L')) > 128
    lum = np.array(Image.open(sp).convert('RGB')).max(axis=2).astype(np.float32) / 255
    lum = np.clip(lum * 1.02, 0.35, 1)
    a[m, 0] = (255 * lum[m]).astype(np.uint8)
    a[m, 1] = 0
    a[m, 2] = (255 * lum[m]).astype(np.uint8)
    return Image.fromarray(a)


def shadow(canvas, cx, cy, rx, ry):
    s = Image.new('L', canvas.size, 0)
    px = s.load()
    for y in range(max(0, int(cy - ry)), min(canvas.size[1], int(cy + ry) + 1)):
        for x in range(max(0, int(cx - rx)), min(canvas.size[0], int(cx + rx) + 1)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d < 1:
                px[x, y] = int(70 * (1 - d) ** 0.8)
    s = s.filter(ImageFilter.GaussianBlur(4))
    canvas.paste(Image.new('RGBA', canvas.size, (10, 20, 8, 255)), (0, 0), s)


def main():
    mp = os.path.join(OUT, 'manifest.json')
    man = json.load(open(mp))
    for key, (name, size, share) in BUILDINGS.items():
        im, bb = cut(os.path.join(SRC, 'Buildings', name + '.png'))
        im = team_shade(im, name).crop(bb)
        al = np.array(im)[..., 3] > 128
        w, h = im.size
        side = (np.where(al[:, 3])[0].mean() + np.where(al[:, w - 4])[0].mean()) / 2  # height of the plot's side corners
        k = TILE * size * share / w
        W, H = round(w * k), round(h * k * STRETCH)
        im = im.resize((W, H), Image.LANCZOS)
        im.save(os.path.join(OUT, key + '.png'), optimize=True)
        man['buildings'][key] = {'file': key + '.png', 'w': W, 'h': H, 'ax': W // 2, 'ay': round(side * k * STRETCH)}
        print(key, W, H)
    for key, (name, width, lift, sh) in NODES.items():
        im, bb = cut(os.path.join(SRC, 'Scenery', name + '.png'))
        im = im.crop(bb)
        w, h = im.size
        k = width / w
        W, H = round(w * k), round(h * k)
        im = im.resize((W, H), Image.LANCZOS)
        al = np.array(im)[..., 3] > 128
        base = np.where(al[int(H * 0.93):].any(axis=0))[0]
        cx = (base.min() + base.max()) / 2 if sh else W / 2
        pad = 24
        canvas = Image.new('RGBA', (W + pad * 2, H + pad), (0, 0, 0, 0))
        ay = H - round(H * lift)
        if sh:
            shadow(canvas, cx + pad + 10, ay + 2, width * sh * 0.42, width * sh * 0.2)
        canvas.alpha_composite(im, (pad, 0))
        canvas.save(os.path.join(OUT, key + '.png'), optimize=True)
        man['nodes'][key] = {'file': key + '.png', 'w': canvas.size[0], 'h': canvas.size[1], 'ax': round(cx) + pad, 'ay': ay}
        print(key, canvas.size)
    json.dump(man, open(mp, 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    main()
