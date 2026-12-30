"""One soldier in brighter, clearer colours: only for a comparison (docs/next-work-17-laptop.md, part B). Same model, same poses; only light and grading differ.

    LEVEL=0|1|2 FR=0,10,18 python tools/blender/brighter.py <outdir> swordsman:<dir>      0: as today, 1: a little, 2: clearly brighter
    LEVEL=... python tools/blender/brighter.py <outdir> cells:swordsman <sheet.png>       puts the rendered pictures into a copy of today's sheet, each at its old place
"""
import sys, os; import numpy as np
LV = int(os.environ.get('LEVEL', 0)); CELLS = sys.argv[2].startswith('cells:'); KIND = sys.argv[2].split(':')[1 if CELLS else 0]
if CELLS: sys.argv[2] = KIND + ':0'
import core, pixel_art as px
#         sun, its colour,        sky,  shadow side, colour, coolness of shadows, hollows, edge to the sun, end: colour, tint, shoulder
P = [None, (1.12, (1, .935, .80), .48, 1.30, 1.36, .4, .37, 1.12, .96, (1.0, 1.015, 1.02), .13),
           (1.26, (1, .945, .84), .54, 1.70, 1.42, .1, .45, 1.24, 1.02, (1.0, 1.0, 1.0), .08)][LV]
LUM = np.array([.3, .59, .11])

def apart(o, k):
    """Each stuff keeps its own colour in the brighter light: steel cool, gold yellow, madder red, skin and leather brown and not orange."""
    mx, mn = o.max(-1), o.min(-1); c = mx - mn; sat = c / np.maximum(mx, 1); r, g, b = o[..., 0], o[..., 1], o[..., 2]; warm = (r >= g) & (g >= b); hue = np.where(warm, 60 * (g - b) / np.maximum(c, 1), 180); L = (o @ LUM)[..., None]; ramp = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
    steel = ((1 - ramp(sat, .18, .32)) * ramp(mx, 70, 120) * k)[..., None]; o = o + (L * np.array([.95, 1.01, 1.09]) - o) * steel * .8
    gold = (warm * ramp(hue, 37, 43) * ramp(sat, .35, .5) * k)[..., None]; o = o * (1 + gold * np.array([.02, .10, -.10]))
    skin = (warm * ramp(hue, 13, 18) * (1 - ramp(hue, 36, 41)) * ramp(sat, .3, .4) * k)[..., None]; o = o + (L * np.array([1.12, .97, .86]) - o) * skin * .34
    return o


if P:
    SUN, SUNCOL, SKY, FILL, SAT, COOL, FLOOR, EDGE, SAT2, TINT, SHOULDER = P; scene0, settle0 = px.scene, px.settle
    def scene(*a):
        g = scene0(*a); s = core.bpy.context.scene; next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = SKY
        for o in s.objects:
            if o.type == 'LIGHT':
                if abs(o.data.energy - 5.2) < .01: o.data.energy *= SUN; o.data.color = SUNCOL
                elif abs(o.data.energy - .55) < .01: o.data.energy *= FILL; o.data.color = (.85, .85, 1) if LV == 1 else (1, .92, .86)      # the far side gets warm light back from the ground, not grey
        return g
    def deepen(a, w, h):
        """core.deepen with purer colour and lighter hollows; the ink lines stay."""
        rgb = a[..., :3]; g, cov = core.relief(w, h); ao, z, face = g[..., 0], g[..., 1], np.abs(g[..., 2]); t = core.team_of(rgb); line = np.zeros(z.shape, np.float32)
        for k in range(1, core.SS + 1):
            for dy, dx in ((0, k), (0, -k), (k, 0), (-k, 0)): n = np.roll(z, (dy, dx), (0, 1)); line = np.maximum(line, np.clip((z - n - .035) / .05, 0, 1) * (n < 900) * (z < 900))
        crease = np.zeros(z.shape, np.float32)
        for dy, dx in ((0, 1), (1, 0)): crease = np.maximum(crease, np.clip((abs(np.roll(face, (dy, dx), (0, 1)) - face) - .12) / .3, 0, 1) * (cov > .5))
        light = (FLOOR + (1 - FLOOR) * np.clip(ao, 0, 1) ** 1.35) * (.74 + .26 * np.clip(face * 1.5, 0, 1)) * (1 - core.INK * line) * (1 - core.INK * .5 * crease)
        v = rgb @ LUM / 255; c = v + .55 * v * (1 - v) * (2 * v - .72); grade = rgb * (np.clip(c, 0, 1) / np.maximum(v, 1e-3))[..., None]; M = (grade @ LUM)[..., None]; grade = M + (grade - M) * SAT
        dark = np.clip(1 - v * light * 2.4, 0, 1)[..., None]; grade = grade * (1 - dark * np.array([.03, .05, -.05]) * COOL)
        return np.concatenate([np.clip(np.where(t[..., None], rgb, grade) * light[..., None] * 1.16, 0, 255), a[..., 3:]], -1)
    def crisp(rgb, cov):
        """core.crisp, and the edge that looks to the sun (left and above in the picture) is lit."""
        out, s = core.crisp(rgb, cov); sun = s & (~np.roll(s, 1, 1) | ~np.roll(s, 1, 0)) & np.roll(s, -1, 1) & np.roll(s, -1, 0); out[sun] = np.clip(out[sun] / np.where(~np.roll(s, 1, 1)[sun], .76, 1)[:, None] * EDGE, 0, 255); return out, s
    def settle(rgb, s, sh, lying, *a):
        """px.settle with another end: its calm (less colour, cooler, darker lights) is taken back as far as the level says."""
        out, solid, sh = settle0(rgb, s, sh, lying, *a); t = core.team_of(out); o = out / np.array([1.0, 1.04, 1.05]); k = (o @ LUM)[..., None] / 255
        for _ in range(3): k0 = k / (1 - .18 * np.clip((k - .35) / .5, 0, 1)); k = (k + k0) / 2      # how light it was before the shoulder
        o = o / (1 - .18 * np.clip((k0 - .35) / .5, 0, 1)); L = (o @ LUM)[..., None]; o = L + (o - L) * SAT2 / .90; o = o * np.array(TINT) * (1 - SHOULDER * np.clip((L / 255 - .35) / .5, 0, 1))
        o = apart(np.clip(o, 0, 255), LV / 2)
        return np.where(t[..., None], np.clip(out * (1 + .03 * LV), 0, 255), np.clip(o, 0, 255)), solid, sh
    px.scene, core.deepen, px.crisp, px.settle = scene, deepen, crisp, settle

if not CELLS: px.render_dir(KIND, int(sys.argv[2].split(':')[1]))
else:
    import json; from PIL import Image
    m = json.load(open(os.path.join(core.SPR, 'manifest.json')))['units'][KIND]; old = Image.open(os.path.join(core.SPR, m['file'])).convert('RGBA'); sheet = old.copy(); raw = {}; n = len(m['frames']) // 8
    for d in range(8):
        p = os.path.join(core.OUT, '%s_%d.npz' % (KIND, d))
        if os.path.exists(p): z = np.load(p); raw.update({(d, int(k)): px.settle(core.unpink(z[k][..., :3]), z[k][..., 3] > .5, z[k][..., 4], False) for k in z.files})
    pal = core.palette_of([v[:2] for v in raw.values()], 72); ox, oy = round(px.SAX * px.SIZE), round(px.SAY * px.SIZE); done = []
    for (d, f), v in raw.items():
        x, y, w, h, ax, ay = m['frames'][d * n + f][:6]; whole = core.sprite(*v, pal); im = whole.crop((ox - ax, oy - ay, ox - ax + w, oy - ay + h)); a, b = np.array(im).astype(int), np.array(old.crop((x, y, x + w, y + h))).astype(int); on = (a[..., 3] == 255) & (b[..., 3] == 255)
        done.append(((a[..., 3] == 255) != (b[..., 3] == 255)).mean() * 100); print(d, f, 'outline differs %.2f%%' % done[-1], 'mean colour today', b[on][:, :3].mean(0).round(), 'here', a[on][:, :3].mean(0).round(), 'box', whole.getchannel('A').getbbox() == (ox - ax, oy - ay, ox - ax + w, oy - ay + h)); sheet.paste(im, (x, y))
    sheet.save(sys.argv[3])
if os.path.exists(core.TMP): os.remove(core.TMP)
