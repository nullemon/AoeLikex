"""Makes the great carvings of the interface crisp. They are kept at twice their size; on an ordinary screen the browser halves them and softens every chisel edge.
Works from a folder of originals, so that nothing is sharpened twice:  python3 tools/blender/crisp.py <folder with originals> <assets/ui>"""
import os, sys
from PIL import Image, ImageFilter

GREAT = ('lintel', 'arch', 'mapbay', 'march', 'gate', 'beam', 'post', 'capital', 'cornice', 'pil', 'joint', 'ring')


def crisp(im):
    im = im.convert('RGBA'); a = im.getchannel('A'); c = im.convert('RGB')
    c = c.filter(ImageFilter.UnsharpMask(radius=2, percent=85, threshold=2)).filter(ImageFilter.UnsharpMask(radius=.8, percent=70, threshold=2))
    c.putalpha(a); return c


if __name__ == '__main__':
    src, dst = sys.argv[1:3]; n = 0
    for f in sorted(os.listdir(src)):
        if f.endswith('.webp') and f.startswith(GREAT):
            o = os.path.join(dst, f); crisp(Image.open(os.path.join(src, f))).save(o, quality=88, alpha_quality=100, method=6); n += os.path.getsize(o)
    print('crisp', n)
