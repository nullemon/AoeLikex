import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob, os
W0 = 2400; OLD = 330; w = (W0 - OLD) // 3; Hh = w + 400; im = Image.new('RGB', (W0, Hh), (24, 15, 11)); dr = ImageDraw.Draw(im)
f = [p for p in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Serif-Bold' in p or 'Bold' in p]; F = lambda s: ImageFont.truetype(f[0], s) if f else ImageFont.load_default(s)
def mid(x, y, t, s, c=(232, 200, 140)): b = dr.textbbox((0, 0), t, font=F(s)); dr.text((x - (b[2] - b[0]) / 2, y), t, font=F(s), fill=c)
EXT = 60.
def masks(k):
    d = np.load(k + '.npz'); M, B = d['M'], d['B']; n = M.shape[0]; ax = np.linspace(-EXT, EXT, n); X, Z = np.meshgrid(ax, ax); g = B | (M == 3); out = B | (np.hypot(X, Z) < 50); to = lambda a: Image.fromarray((a[::-1] * 255).astype(np.uint8)); return to(g), to(out)
def sil(m, s, paper=(236, 226, 206)): a = m.resize((s, s), Image.LANCZOS); i = Image.new('RGB', (s, s), paper); i.paste((0, 0, 0), (0, 0), a); return i
old = Image.open('/home/user/AoeLikex/assets/start/icon180.png').convert('RGBA'); o = old.resize((250, 250), Image.LANCZOS); im.paste(o, (OLD // 2 - 125, w // 2 - 125), o); mid(OLD / 2, w + 12, 'now', 34, (170, 145, 110))
o = np.asarray(old.convert('RGB')).astype(float); y0 = w + 90
for s, x in ((64, OLD // 2 - 32),): q = old.resize((s, s), Image.LANCZOS); im.paste(q, (x, y0 + 42), q); mid(OLD / 2, y0 + 146, '64', 18, (150, 125, 95))
for i, k in enumerate('ABC'):
    x = OLD + i * w; r = Image.open(f'r{k}.png').convert('RGB'); im.paste(r.resize((w, w), Image.LANCZOS), (x, 0)); mid(x + w / 2, w + 6, k, 60); g, out = masks(k); cx = x + w // 2
    for s, px in ((128, cx - 200), (32, cx + 10)): im.paste(sil(g, s), (px, y0 + (128 - s) // 2 + 10)); mid(px + s / 2, y0 + 146, f'{s}', 18, (150, 125, 95))
    # small gold one; the render sees 1.22 of the width in place of 1.20 and the relief is a little nearer
    c = r.crop([int(r.width * (.5 + sg * .5 * 1.2 / 1.22)) for sg in (-1, -1, 1, 1)]); a = out.resize(c.size, Image.LANCZOS); q = Image.new('RGBA', c.size); q.paste(c, (0, 0), a); q = q.resize((64, 64), Image.LANCZOS); al = q.split()[3]; q = Image.fromarray(np.clip((np.asarray(q.convert('RGB')) / 255.) ** .85 * 1.45 * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1, 60, 0)); q.putalpha(al); im.paste(q, (cx + 130, y0 + 42), q); mid(cx + 162, y0 + 146, '64', 18, (150, 125, 95))
    b = Image.new('RGB', (300, 90))
im = im.crop((0, 0, W0, y0 + 190)); im.save('choice.jpg', quality=93); print(im.size)
