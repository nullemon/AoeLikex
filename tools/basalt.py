"""The walls of the Maratha hill forts: the stone wall of the third age in the dark grey-brown basalt of the Deccan (style 5, js/missions/shivaji_land.js, hillstone).

    python3 tools/basalt.py            writes wall_a5.png, wall_a5_hurt.png, wall_a5_fall.png and wall_a5_wild.png into assets/sprites and names them in manifest.json
"""
import json, os
from PIL import Image
SPR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sprites')


def dark(r, g, b):
    if r > 1.6 * g and b > 1.6 * g: return r, g, b      # the colour of the side
    l = ((.3 * r + .59 * g + .11 * b) / 255) ** 1.12 * 153; k = .25      # a little of the old warmth stays in it
    return tuple(min(255, int(l * t + (c * .6 - l) * k)) for t, c in ((1.03, r), (1., g), (.97, b)))


def main():
    p = os.path.join(SPR, 'manifest.json'); text = open(p).read(); m = json.loads(text)
    for group, tail in (('buildings', ''), ('hurts', '_hurt'), ('falls', '_fall'), ('wilds', '_wild')):
        im = Image.open(os.path.join(SPR, 'wall_a3%s.png' % tail)); pal = im.getpalette('RGB')      # pictures with a palette: only the palette changes
        im.putpalette([v for i in range(0, len(pal), 3) for v in (pal[i:i + 3] if tail == '_wild' and pal[i + 1] > .97 * pal[i] and pal[i + 1] > 1.25 * pal[i + 2] else dark(*pal[i:i + 3]))], 'RGB'); name = 'wall_a5%s.png' % tail
        t = im.info.get('transparency'); im.save(os.path.join(SPR, name), optimize=True, **({} if t is None else {'transparency': t})); m[group]['wall_a5'] = {**m[group]['wall_a3'], 'file': name}
    open(p + '.t', 'w').write(json.dumps(m, indent=1, sort_keys=True) + ('\n' if text.endswith('\n') else '')); os.replace(p + '.t', p); print('done')


if __name__ == '__main__': main()
