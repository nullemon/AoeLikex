"""All pictures of the Steam shop from the great pictures (keyart.py, keyview.py) and the gilded title (letters.py at twice its size).

    python3 tools/shop/capsules.py <folder of head,main,vert,lib,hero .png> <folder of legends,india,line .png> <out>
"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
if len(sys.argv) < 4: sys.exit(__doc__)
A, L, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
say = []


def art(name): return Image.open(os.path.join(A, name + '.png')).convert('RGB')
def cover(im, w, h, x=.5, y=.5):
    k = max(w / im.width, h / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); a, b = round((im.width - w) * x), round((im.height - h) * y); return im.crop((a, b, a + w, b + h))
def grade(im, gain=1.10, warm=1.05, sat=1.14):
    """A little more light, contrast and colour than the film has: the picture is seen small, among many others."""
    a = np.asarray(im).astype(np.float32) / 255; a = np.clip(a * gain, 0, 1); a = a + .16 * (a * a * (3 - 2 * a) - a) * 2; g = a.mean(-1, keepdims=True); a = g + (a - g) * sat; a[..., 0] *= warm; a[..., 2] *= 2 - warm; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def letter(n):
    im = Image.open(os.path.join(L, n + '.png')).convert('RGBA'); a = np.asarray(im); s = (a[..., 3] > 200) & (a[..., :3].max(-1) > 60); ys, xs = np.nonzero(s); return im.crop((xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3))
def title(w, lines=2):
    if lines == 1: im = letter('line')
    else:
        a, b = letter('legends'), letter('india'); W = max(a.width, b.width); v = round(W * .855); a = a.resize((W, round(a.height * W / a.width)), Image.LANCZOS); b = b.resize((v, round(b.height * v / b.width)), Image.LANCZOS); gap = round(W * .035); im = Image.new('RGBA', (W, a.height + gap + b.height)); im.alpha_composite(a, (0, 0)); im.alpha_composite(b, ((W - v) // 2, a.height + gap))
    return im.resize((round(w), round(im.height * w / im.width)), Image.LANCZOS)
def lay(im, t, x, y, soft=1.):
    """The title on the picture: a tight dark edge, a shadow that falls down to the right, and dusk behind it, so that gold is read against a bright sky."""
    im = im.convert('RGBA'); al = Image.new('L', im.size, 0); al.paste(t.getchannel('A'), (round(x), round(y))); u = max(1., t.width / 260); a = np.asarray(al).astype(np.float32) / 255
    blur = lambda q, r: np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
    wide = np.clip(blur(a, t.width * .085) * 1.5, 0, 1) * .30 * soft; tight = np.clip(blur(a, 1.3 * u) * 2.4, 0, 1) * .80; fall = np.roll(blur(a, 1.6 * u), (round(2.6 * u), round(1.9 * u)), (0, 1)) * .75; d = 1 - (1 - wide) * (1 - tight) * (1 - fall)
    p = np.asarray(im.convert('RGB')).astype(np.float32); p = p * (1 - d[..., None]) + np.array([44, 20, 8]) * d[..., None]; im = Image.fromarray(p.astype(np.uint8)).convert('RGBA'); top = Image.new('RGBA', im.size); top.paste(t, (round(x), round(y)), t); return Image.alpha_composite(im, top).convert('RGB')
def save(im, name, size):
    assert im.size == size, (name, im.size); im.save(os.path.join(OUT, name + '.png'), optimize=True); say.append((name, size, os.path.getsize(os.path.join(OUT, name + '.png')) // 1024)); return im


head, main, vert, lib, hero = grade(art('head')), grade(art('main')), grade(art('vert')), grade(art('lib')), grade(art('hero'))
w, h = 920, 430; t = title(w * .35); q = save(lay(cover(head, w, h), t, w * .035, h * .035), 'header_capsule_920x430', (w, h)); save(q, 'library_header_920x430', (w, h))
w, h = 462, 174; t = title(w * .475); k = min(1, h * .90 / t.height); t = title(w * .475 * k); p = cover(head, w, h, .5, .42); m = Image.new('L', (w, h), 0); m.paste(255, (0, 0, round(w * .50), h)); p = Image.composite(p.filter(ImageFilter.GaussianBlur(5)), p, m.filter(ImageFilter.GaussianBlur(9))); save(lay(p, t, w * .02, (h - t.height) / 2), 'small_capsule_462x174', (w, h))
w, h = 1232, 706; t = title(w * .43); save(lay(cover(main, w, h), t, w * .04, h * .07), 'main_capsule_1232x706', (w, h))
w, h = 748, 896; t = title(w * .74); save(lay(cover(vert, w, h), t, w * .13, h * .028), 'vertical_capsule_748x896', (w, h))
w, h = 600, 900; t = title(w * .84); save(lay(cover(lib, w, h), t, w * .08, h * .035), 'library_capsule_600x900', (w, h))
save(cover(hero, 3840, 1240), 'library_hero_3840x1240', (3840, 1240))
t = title(1280 if title(1280).height <= 720 else 1280 * 720 / title(1280).height); pad = Image.new('RGBA', (t.width, t.height)); pad.alpha_composite(t); pad.save(os.path.join(OUT, 'library_logo_%dx%d.png' % pad.size), optimize=True); say.append(('library_logo', pad.size, 0))
p = cover(main, 1438, 810); a = np.asarray(p.filter(ImageFilter.GaussianBlur(3))).astype(np.float32); g = a.mean(-1, keepdims=True); a = (g + (a - g) * .55) * .36 + np.array([10, 6, 4]); save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'page_background_1438x810', (1438, 810))
for s in say: print(*s)
