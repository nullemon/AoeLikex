"""All Steam pictures from the renders of keyart.py and the letters of name.py.
    python cut.py <folder of wide,head,tall,vert,phone,hero .png> <folder of the letters> <out>
Only the name stands on a capsule; nothing at all on hero and page background."""
import sys, os, numpy as np
from PIL import Image, ImageFilter
A, L, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
f32 = lambda im: np.asarray(im).astype(np.float32) / 255
def blur(a, r):
    """soft, also for large r; a: one channel 0..1"""
    k = max(1, int(r / 6)); h, w = a.shape; im = Image.fromarray(a.astype(np.float32), 'F').resize((max(1, w // k), max(1, h // k)), Image.BOX); im = Image.fromarray(np.asarray(im)); n = max(1, int(r / k)); q = np.asarray(im)
    x = np.arange(-3 * n, 3 * n + 1); g = np.exp(-(x / n) ** 2 / 2); g /= g.sum(); q = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3 * n, 'edge'), g, 'valid'), 0, q); q = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3 * n, 'edge'), g, 'valid'), 1, q); return np.asarray(Image.fromarray(q.astype(np.float32), 'F').resize((w, h), Image.BICUBIC))
def art(n): return Image.open(os.path.join(A, n + '.png')).convert('RGB')
def cover(im, w, h, x=.5, y=.5, zoom=1.):
    k = max(w / im.width, h / im.height) * zoom; W, H = w / k, h / k; a, b = (im.width - W) * x, (im.height - H) * y; return im.resize((w, h), Image.LANCZOS, box=(a, b, a + W, b + H))
def grade(im, contrast=.22, sat=1.04, edge=.24, left=.12):
    """deeper shadows, warmer light, corners a little darker, the glow of the sun from the left; it is seen small among many others"""
    a = f32(im); h, w = a.shape[:2]; l = a @ np.array([.3, .59, .11], np.float32); s = l * l * (3 - 2 * l); k = (l + (s - l) * contrast * 2) / np.maximum(l, 1e-3); a = a * k[..., None]; g = (a @ np.array([.3, .59, .11], np.float32))[..., None]; a = g + (a - g) * sat
    a = a * (np.array([.93, .95, 1.05]) * (1 - g) + np.array([1.02, 1.0, .95]) * g); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X = X / w * 2 - 1; Y = Y / h * 2 - 1; v = 1 - edge * np.clip((X * .8) ** 2 + (Y * .9) ** 2 - .35, 0, 1.2); a = a * v[..., None]
    glow = left * np.exp(-((X + 1.1) / .75) ** 2 - ((Y + .15) / .9) ** 2); a = 1 - (1 - np.clip(a, 0, 1)) * (1 - glow[..., None] * np.array([1., .62, .25])); b = np.stack([blur(np.clip(a[..., i] - .80, 0, 1), max(2, w * .012)) for i in range(3)], -1); return np.clip(a + b * .7, 0, 1).astype(np.float32)
def letter(n):
    im = Image.open(os.path.join(L, n + '.png')).convert('RGBA'); a = np.asarray(im)[..., 3] > 40; ys, xs = np.nonzero(a); return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def title(w, india=.80, gap=.035, left=0.):      # left: how far the second line goes from the middle to the left, in parts of the width
    a, b = letter('name_legends'), letter('name_india'); W = 2000; v = round(W * india); a = a.resize((W, round(a.height * W / a.width)), Image.LANCZOS); b = b.resize((v, round(b.height * v / b.width)), Image.LANCZOS); g = round(W * gap); im = Image.new('RGBA', (W, a.height + g + b.height)); im.alpha_composite(a, (0, 0)); im.alpha_composite(b, ((W - v) // 2 - round(left * W), a.height + g)); p = np.asarray(im).astype(np.float32); p[..., :3] = np.clip(p[..., :3] * [1.10, 1.06, 1.0] + 4, 0, 255); im = Image.fromarray(p.astype(np.uint8)); return im.resize((round(w), round(im.height * w / W)), Image.LANCZOS)
def lay(a, t, x, y, dusk=.42):
    """the name: a tight dark edge, a shadow falling to the right, a broad soft dusk behind it"""
    h, w = a.shape[:2]; m = np.zeros((h, w), np.float32); T = f32(t); x, y = round(x), round(y); m[y:y + t.height, x:x + t.width] = T[..., 3]; u = max(.8, t.width / 300); wide = np.clip(blur(m, t.width * .10) * 1.5, 0, 1) * dusk; tight = np.clip(blur(m, 1.1 * u) * 2.4, 0, 1) * .85; fall = np.roll(blur(m, 1.6 * u), (round(2.4 * u), round(2. * u)), (0, 1)) * .7; d = 1 - (1 - wide) * (1 - tight) * (1 - fall); a = a * (1 - d[..., None]) + np.array([.115, .050, .020]) * d[..., None]; c = a[y:y + t.height, x:x + t.width]; c[:] = c * (1 - T[..., 3:]) + T[..., :3] * T[..., 3:]; return a
def save(a, name, size, ext='png'):
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); assert im.size == size, (name, im.size); p = os.path.join(OUT, '%s_%dx%d.%s' % (name, *size, ext)); im.save(p, **(dict(optimize=True) if ext == 'png' else dict(quality=94, subsampling=0))); print(name, size, os.path.getsize(p) // 1024, 'kB'); return a
has = lambda n: os.path.exists(os.path.join(A, n + '.png'))
if has('head'):
    w, h = 920, 430; a = grade(cover(art('head'), w, h)); t = title(w * .37); a = lay(a, t, w * .03, h * .09); save(a, 'header_capsule', (w, h)); save(a, 'library_header', (w, h))
if has('small'):
    w, h = 462, 174; a = grade(cover(art('small'), w, h), .28, 1.06); t = title(h * .93 * 1280 / 566 * .84, left=.066); X = np.linspace(0, 1, w)[None, :, None]; a = a * (1 - np.array([.52, .44, .30]) * np.clip(1.5 - X * 2.0, 0, 1)); save(lay(a, t, w * .015, (h - t.height) / 2, .5), 'small_capsule', (w, h))
if has('wide'):      # also news cover, page background, wallpaper
    p = art('wide'); w, h = 1232, 706; a = grade(cover(p, w, h)); save(lay(a, title(w * .37), w * .035, h * .085), 'main_capsule', (w, h))
    w, h = 800, 450; a = grade(cover(p, w, h)); save(lay(a, title(w * .37), w * .035, h * .085), 'news_cover', (w, h))
    w, h = 1438, 810; a = f32(cover(p, w, h)); a = np.stack([blur(a[..., i], 3) for i in range(3)], -1); g = a.mean(-1, keepdims=True); a = (g + (a - g) * .60) * .36 + np.array([.030, .020, .014]); save(a, 'page_background', (w, h))
    w, h = 3840, 2160; a = grade(cover(p, w, h)); save(lay(a, title(w * .20), w * .045, h * .075, .25), 'wallpaper', (w, h), 'jpg')
if has('vert'): w, h = 748, 896; a = grade(cover(art('vert'), w, h)); t = title(w * .55); save(lay(a, t, (w - t.width) / 2, h * .024), 'vertical_capsule', (w, h))
if has('tall'): w, h = 600, 900; a = grade(cover(art('tall'), w, h)); t = title(w * .71); save(lay(a, t, (w - t.width) / 2, h * .026), 'library_capsule', (w, h))
if has('phone'): w, h = 1440, 3200; a = grade(cover(art('phone'), w, h)); t = title(w * .52); save(lay(a, t, (w - t.width) / 2, h * .13, .25), 'wallpaper_phone', (w, h), 'jpg')
if has('hero'): save(grade(cover(art('hero'), 3840, 1240)), 'library_hero', (3840, 1240))
t = title(1280); t.save(os.path.join(OUT, 'library_logo_%dx%d.png' % t.size), optimize=True); print('library_logo', t.size)
# the sheet
names = [n for n in sorted(os.listdir(OUT)) if n.rsplit('.', 1)[0].split('_')[-1].count('x') == 1 and n[0] != '_']; from PIL import ImageOps
R = [['main_capsule', 'header_capsule'], ['library_capsule', 'vertical_capsule', 'wallpaper_phone', 'news_cover'], ['library_hero'], ['wallpaper', 'page_background'], ['library_header', 'small_capsule', 'library_logo']]; W = 2000; rows = []
for r in R:
    ims = [Image.open(os.path.join(OUT, next(q for q in names if q.startswith(n + '_') and q[len(n) + 1].isdigit()))).convert('RGBA') for n in r if any(q.startswith(n + '_') and q[len(n) + 1].isdigit() for q in names)]
    if not ims: continue
    h = (W - 20 * (len(ims) + 1)) / sum(i.width / i.height for i in ims); h = min(h, 620); row = Image.new('RGB', (W, round(h) + 20), '#1b1d22'); x = 20
    for i in ims: j = i.resize((round(i.width * h / i.height), round(h)), Image.LANCZOS); row.paste(j, (x, 0), j); x += j.width + 20
    rows.append(row)
hc = next((q for q in names if q.startswith('header_capsule')), None); sc = next((q for q in names if q.startswith('small')), None); row = Image.new('RGB', (W, 110), '#1b1d22'); x = 20
for n, s in ((sc, (120, 45)), (sc, (184, 69)), (hc, (120, 56)), (hc, (184, 86))):      # as small as Steam shows them
    if n: row.paste(Image.open(os.path.join(OUT, n)).convert('RGB').resize(s, Image.LANCZOS), (x, 0)); x += s[0] + 20
rows.append(row); S = Image.new('RGB', (W, 20 + sum(r.height for r in rows)), '#1b1d22'); y = 20
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(os.path.join(OUT, 'all.jpg'), quality=90)
