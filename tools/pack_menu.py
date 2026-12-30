"""Packs the menu piece of the start screen from its renders.   python3 tools/pack_menu.py <renders> <outdir> [assets/ui/title.png]
<renders>: stand.png, boards.png (2560 wide, from the left upper corner), shield0/1.png, shadow0/1.png (start_shields.py), shade.png (what the piece darkens, black on clear)"""
import sys, os; import numpy as np; from PIL import Image
I, O, T = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'assets/ui/title.png'; P = lambda n: Image.open(os.path.join(I, n + '.png')).convert('RGBA'); k = 2560 / 1920
def save(im, n, q=86): f = os.path.join(O, 'menu_%s.webp' % n); im.save(f, quality=q, alpha_quality=95, method=6); print(n, im.size, os.path.getsize(f) // 1000, 'kB')
stand = P('stand').crop((0, 0, round(640 * k), 1440)); a = np.asarray(stand.getchannel('A')).copy(); big = Image.new('L', (stand.width * 4, 5760)); from PIL import ImageDraw
ImageDraw.Draw(big).polygon([(462 * k * 4, 815 * k * 4), (3600, 815 * k * 4), (3600, 5760), (123 * k * 4, 5760)], fill=255); table = np.asarray(big.resize(stand.size, Image.BOX)) / 255.      # the table stands nearer than the pillars
stand.putalpha(Image.fromarray((a * (1 - table)).astype('uint8'))); base = P('shade').resize((round(1920 * k), 1440), Image.LANCZOS).crop((0, 0, *stand.size)); base.alpha_composite(stand); save(base, 'stand', 88)
b = P('boards')
for n, q in (('board', (122, 522, 394, 557)), ('half', (122, 580, 252, 613)), ('name', (264, 580, 402, 613))): save(b.crop(tuple(round(v * k) for v in q)), n, 92)
for i in (0, 1):
    s = P('shield%d' % i); w = round((187, 191)[i] * 8 / 3); save(s.resize((w, round(212 * 8 / 3)), Image.LANCZOS), 'shield%d' % i, 90); h = np.asarray(P('shadow%d' % i).getchannel('A')).astype(float); e = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 26, 0, 1); h = np.clip(h - 10, 0, 255) * e(h.shape[0])[:, None] * e(h.shape[1])[None] * .8      # the shadow dies away before its window ends
    q = np.zeros((*h.shape, 4), 'uint8'); q[..., 3] = h; save(Image.fromarray(q).resize((w // 2, round(212 * 4 / 3)), Image.LANCZOS), 'shade%d' % i, 70)
# the name in two lines: "Legends of" over "India", in the middle of its hanging
t = Image.open(T).convert('RGBA'); o = Image.new('RGBA', (690, 450)); rows = []
for x0, x1, w in ((24, 1500, 690), (1520, 2236, 590)): w_ = t.crop((x0, 0, x1, t.height)); w_ = w_.crop(w_.getchannel('A').point(lambda v: 255 * (v > 90)).getbbox()); rows.append(w_.resize((w, round(w_.height * w / w_.width)), Image.LANCZOS))
gap = 26; y = (450 - sum(r.height for r in rows) - gap) // 2
for r in rows: o.alpha_composite(r, ((690 - r.width) // 2, y)); y += r.height + gap
save(o, 'title', 90)
