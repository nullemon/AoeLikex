# The measured ground beside a picture of the whole land in the game (1920 x 1120, the land filling it): python3 tools/geo/beside.py <name> <game picture> <out.png>
# Both show the same box; the measured one is squeezed from top to bottom as the slanting view of the game does it.
import json, sys
from PIL import Image, ImageDraw
from land import HERE, Land
from draw import arrow, font, nice, relief_picture, streams_of
from heights import sample
import numpy as np
from scipy.ndimage import gaussian_filter
name, shot, out = sys.argv[1:4]
with open(f'{HERE}/places/{name}.json') as f: R = json.load(f)
R['name'] = name; L = Land(R); w, h = 1300, round(1300 * L.H / L.W / 2)
D, Q = np.meshgrid(np.linspace(-L.W, L.W, w), np.linspace(-L.H, L.H, 2 * h)); U, V = L.right.back(D), L.down.back(Q); st = 2000 * L.hu / w
Z = gaussian_filter(sample(L.plan, U, V, st), 1); left = relief_picture(Z, st, streams_of(Z, st, 4 * L.hu * L.hv / 100)).resize((w, h), Image.LANCZOS)
right = Image.open(shot).convert('RGB').resize((w, h), Image.LANCZOS); im = Image.new('RGB', (2 * w + 20, h + 44), '#f4efe2'); im.paste(left, (0, 44)); im.paste(right, (w + 20, 44)); d = ImageDraw.Draw(im)
d.text((8, 12), f"Measured heights ({Z.min():.0f} to {Z.max():.0f} m), {R['title']}", fill='#111', font=font(20)); d.text((w + 28, 12), 'The same land in the game', fill='#111', font=font(20))
for x0 in (0, w + 20):
    for k, (x, y) in L.marks.items():
        a, b = x0 + ((x - y) / L.W + 1) * w / 2, 44 + ((x + y - 2 * L.mid) / L.H + 1) * h / 2
        if not (x0 + 6 < a < x0 + w - 6 and 50 < b < h + 40): continue
        d.ellipse([a - 5, b - 5, a + 5, b + 5], fill='#c01818', outline='#fff'); d.text((a + 9, b), k, fill='#200', font=font(17), anchor='lm', stroke_width=3, stroke_fill='#fff')
    arrow(d, x0 + w - 44, 118, R.get('north', 0))
km = nice(L.hu / 3); d.rectangle([20, 60, 20 + km / (2 * L.hu) * w, 66], fill='#111', outline='#fff'); d.text((20, 72), f'{km:g} km', fill='#111', font=font(17), stroke_width=2, stroke_fill='#fff'); im.save(out)
