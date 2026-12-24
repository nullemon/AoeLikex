"""Moving pictures of a unit's movements straight from its rendered directions, before or after its sheet is made.

    python3 tools/blender/preview.py <outdir> <unit>:<dir> [zoom]     writes <outdir>/<unit>_<dir>.gif and a strip of every frame, .png
"""
import sys, os
OUTDIR, W = sys.argv[1], sys.argv[2]; Z = int(sys.argv[3]) if len(sys.argv) > 3 else 3
sys.argv = [sys.argv[0], OUTDIR, W]
from pixel_art import *

kind, d = W.split(':'); fr = frames_of(kind); z = np.load(os.path.join(OUTDIR, '%s_%s.npz' % (kind, d))); tw = TWIN.get(kind, {}); T = TIMES.get(kind, {})
raw = {int(k): settle(unpink(z[k][..., :3]), z[k][..., 3] > .5, z[k][..., 4], fr[int(k)][0] in ('die', 'rot')) for k in z.files}
pal = palette_of([v[:2] for v in raw.values()], 72); cut = {}
for k, v in raw.items():
    a = np.array(sprite(*v, pal).convert('RGBA')); m = (a[..., 0] > a[..., 1] * 1.6) & (a[..., 2] > a[..., 1] * 1.6) & (a[..., 0] > 60); a[m, 0], a[m, 1], a[m, 2] = a[m, 0] * .25, a[m, 0] * .38, a[m, 0] * .85
    im = Image.fromarray(a); bg = Image.new('RGBA', im.size, (128, 124, 74, 255)); bg.alpha_composite(im); cut[k] = bg.convert('RGB').resize((im.width * Z, im.height * Z), Image.NEAREST)
at = lambda f: cut[tw.get(f, f)]; names = {}
for f, x in enumerate(fr): names.setdefault(x[0], []).append(f)
w, h = at(0).size; cols = max(len(v) for v in names.values()); strip = Image.new('RGB', (w * cols, h * len(names)))
for r, v in enumerate(names.values()):
    for c, f in enumerate(v): strip.paste(at(f), (c * w, r * h))
strip.save(os.path.join(OUTDIR, '%s_%s.png' % (kind, d)))
seq, t = [], []
for n in ('walk', 'walk', 'guard', 'attack', 'guard', 'attack2', 'guard', 'hurt', 'guard', 'chop', 'chop', 'mine', 'mine', 'forage', 'build', 'build', 'hoe', 'hoe', 'fight', 'die'):
    if n not in names: continue
    s = T.get(n, {'walk': .8, 'guard': 1.2, 'hurt': .35, 'die': .9, 'attack': .8, 'attack2': .8}.get(n, 1.1))
    for f in names[n]: seq.append(at(f)); t.append(max(20, round(1000 * s / len(names[n]) / 10) * 10))
t[-1] = 900; seq[0].save(os.path.join(OUTDIR, '%s_%s.gif' % (kind, d)), save_all=True, append_images=seq[1:], duration=t, loop=0)
print({n: len(v) for n, v in names.items()}, strip.size)
