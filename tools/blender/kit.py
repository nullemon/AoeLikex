"""Shared kit for pixel-style buildings and scenery. A model file imports it, defines one function per thing and ends with run():

    from kit import *
    def barracks(): ...            # builds the model with the helpers below, centred on the origin
    run({'barracks': dict(fn=barracks, size=3), 'tree0': dict(fn=sal, node=True)})

    python3 tools/blender/<file>.py <outdir> <name>      writes <outdir>/<name>.png, <name>.json and a preview <name>_view.png
    python3 tools/blender/kit.py <outdir> install         copies every finished sprite in <outdir> into assets/sprites and its manifest

Units: 1 = one map tile side (45.25 px along the ground axis). Z is up. A man is 1.35 tall, so a door is 1.1-1.2 tall.
The camera looks from +X -Y, so the visible faces are +X (drawn on the right) and -Y (drawn on the left); the near corner is (+X, -Y).
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
from core import *
from core import OUT, WHAT, SPR, TMP
import core as pa, shutil, glob


def colours(im):
    """The player's red in place of magenta, for previews."""
    a = np.array(im).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]; t = team_of(a[..., :3]) & (a[..., 3] > 200); m = np.maximum(r, b)
    L = np.minimum(1, m / 255 * 1.12)[..., None]; q = (g / np.maximum(m, 1))[..., None]
    a[..., :3] = np.where(t[..., None], (np.array((200, 55, 45)) * (1 - q) + 255 * q) * L, a[..., :3]); return Image.fromarray(a.astype(np.uint8))


pa.INK = .34     # straw and leaves have edges enough of their own


def run(things):
    if WHAT not in things: sys.exit('unknown: %s (have %s)' % (WHAT, ', '.join(things)))
    t = things[WHAT]; pa.rnd.seed(t.get('seed', 4)); n = t.get('size', 1)
    W = int(n * 64 + t.get('side', 90)); W += W % 2; up, down = t.get('up', 150), n * 16 + 40; H = int(up + down); H += H % 2; AX, AY = W // 2 - 14, int(up)   # room on the right for the shadow
    W, H, AX, AY = fit(W, H, AX, AY)
    g = scene(W, H, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1
    t['fn']()
    if os.environ.get('FALL'): return fall(t, g, W, H, AX, AY)
    rgb, cov, sh = render_layers(g, W, H); rgb, s = crisp(rgb, cov)
    if t.get('flat'): sh = sh * 0      # stands in rows: a shadow would fall on the next one
    im = sprite(rgb, s, sh, palette_of([(rgb, s)], t.get('colours', 72))); b = im.getchannel('A').getbbox()
    if b[0] == 0 or b[1] == 0 or b[2] == W or b[3] == H: print('CLIPPED at the frame edge', b, 'of', (W, H), '- raise side= or up=')
    im = im.crop(b); save_png(im, os.path.join(OUT, WHAT + '.png'))
    json.dump({'group': t.get('group') or ('nodes' if t.get('node') else 'buildings'), 'entry': {'file': WHAT + '.png', 'pixel': DENS, 'w': im.width, 'h': im.height, 'ax': AX - b[0], 'ay': AY - b[1]}}, open(os.path.join(OUT, WHAT + '.json'), 'w'))
    # preview: on grass with the plot outlined and a soldier for scale, three times enlarged
    n *= DENS; pw, ph = im.width + 160, im.height + 60; v = Image.new('RGBA', (pw, ph), (98, 128, 58, 255)); ax, ay = 40 + AX - b[0], 20 + AY - b[1]
    from PIL import ImageDraw
    ImageDraw.Draw(v).polygon([(ax, ay - 16 * n), (ax + 32 * n, ay), (ax, ay + 16 * n), (ax - 32 * n, ay)], outline=(170, 190, 110, 255))
    v.alpha_composite(colours(im), (40, 20))
    man = Image.open(os.path.join(SPR, 'swordsman.png')).convert('RGBA'); f = json.load(open(os.path.join(SPR, 'manifest.json')))['units']['swordsman']; old = f['pixel']; f = f['frames'][30]
    man = colours(man.crop((f[0], f[1], f[0] + f[2], f[1] + f[3]))); f = [round(x * DENS / old) for x in f]; man = man.resize((f[2], f[3]), 0)
    v.alpha_composite(man, (min(pw - f[2], int(ax + 20 * n)), min(ph - f[3], int(ay + 12 * n + 14 - f[5]))))
    v.resize((pw * 2, ph * 2), 0).convert('RGB').save(os.path.join(OUT, WHAT + '_view.png')); print('done', WHAT, im.size)
    if os.path.exists(TMP): os.remove(TMP)


def fall(t, g, W, H, AX, AY):
    """FALL=1: the stages of collapse, packed in one strip-like sheet <name>_fall.png."""
    from ruin import falling
    fr = falling(g, W, H); pal = palette_of([f[:2] for f in fr], 90); x = y = row = 0; pos = []; ims = []
    for f in fr:
        im = sprite(*f, pal); b = im.getchannel('A').getbbox(); im = im.crop(b)
        if b[0] == 0 or b[1] == 0 or b[2] == W or b[3] == H: print('CLIPPED fall', b, 'of', (W, H))
        if x + im.width > 2048: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); ims.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row))
    for p, im in zip(pos, ims): a.paste(im, p[:2])
    n = WHAT + '_fall'; save_png(a, os.path.join(OUT, n + '.png')); json.dump({'group': 'falls', 'entry': {'file': n + '.png', 'pixel': DENS, 'frames': pos}}, open(os.path.join(OUT, n + '.json'), 'w'))
    v = Image.new('RGBA', a.size, (98, 128, 58, 255)); v.alpha_composite(colours(a)); v.convert('RGB').save(os.path.join(OUT, n + '_view.png')); print('done', n, a.size)
    if os.path.exists(TMP): os.remove(TMP)


def install():
    done = []
    def edit(m):
        for j in sorted(glob.glob(os.path.join(OUT, '*.json'))):
            d = json.load(open(j)); n = os.path.basename(j)[:-5]; shutil.copy(os.path.join(OUT, n + '.png'), SPR); m.setdefault(d['group'], {})[n[:-6] if d['group'] == 'fronts' else n[:-5] if d['group'] in ('falls', 'hurts', 'rises', 'grows', 'wilds') else n] = d['entry']; done.append(n)
    manifest(edit); print('installed', *done)


if __name__ == '__main__' and WHAT == 'install': install()
