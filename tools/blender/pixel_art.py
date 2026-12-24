"""Pixel sprites pre-rendered from Blender models: all seven Age 1 units and the house.

    python tools/blender/pixel_art.py <outdir> <unit>:<dir>     render one direction (0-7) of a unit named in SETS
    python tools/blender/pixel_art.py <outdir> sheet:<unit>     pack all rendered directions into the game's sprite atlas
    (buildings and scenery: see kit.py)
    tools/blender/render_all.sh <outdir>                        everything, four jobs at a time
Set FR=0,9,24 to render only some frames while testing. Needs bpy, pillow, numpy.
Models are built at full detail, rendered several times larger than needed, then reduced to true sprite pixels
with a small shared palette and hard edges. Team parts stay magenta; the game recolours them.
"""
from core import *
from core import OUT, WHAT, SPR, TMP
from people import *
from mounted import Mounted
from bury import bury

MOUNTED = ('horseman', 'chariot', 'elephant', 'companion', 'alexander', 'ashoka', 'warelephant', *RIDERS3)
SW, SH, SAX, SAY = fit(*((330, 340, 158, 244) if any(k in WHAT for k in ('warelephant', 'ashoka', 'prithviraj')) else (320, 280, 154, 184) if any(k in WHAT for k in (*MOUNTED, 'phalangite')) else (232, 168, 112, 108) if 'cholaguard' in WHAT else (192, 168, 92, 108)))
DIRS = list(range(8))
AGE = {1: ((1, 1, 1), .0), 2: ((.62, .60, .48), .45), 3: ((.97, .91, .79), .12), 4: ((.90, .81, .65), .08)}   # rot frame: tint, greying


def trim(ground):
    """Render only the part of the picture that the figure and its shadow cover: the same pixels in a fraction of the time."""
    sc = bpy.context.scene; bpy.context.view_layer.update(); P = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.hide_render and o != ground and o.data.materials[0].name != 'hole':
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); m = np.array(o.matrix_world); P.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    P = np.concatenate(P); z = np.maximum(P[:, 2:] - ground.location.z, 0); Q = P + z * np.array([.28, .60, -1.]); m = np.array(sc.camera.matrix_world.inverted()); W, H = sc.render.resolution_x, sc.render.resolution_y; u = np.concatenate([P, Q]) @ m[:3, :3].T + m[:3, 3]
    k = max(W, H) / sc.camera.data.ortho_scale; x, y = u[:, 0] * k + W / 2, u[:, 1] * k + H / 2; r, pad = sc.render, 8 * SS
    r.use_border, r.use_crop_to_border = True, False; r.border_min_x, r.border_max_x = max(0, (x.min() - pad) / W), min(1, (x.max() + pad) / W); r.border_min_y, r.border_max_y = max(0, (y.min() - pad) / H), min(1, (y.max() + pad) / H)


def render_dir(kind, d):
    g = scene(SW, SH, SAX, SAY); bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = 1
    J = Mounted(kind) if kind in MOUNTED else soldier(kind); out = {}; fr = frames_of(kind)
    pick = [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else range(len(fr))
    for f in pick:
        anim, i, n, item, keys = fr[f]
        if kind in MOUNTED: J.pose(anim, i, n, d)
        else: apply(J, frame_pose(kind, anim, i, n, keys), d, anim, i, item)
        undo = bury(kind, i - 3, g) if anim == 'rot' and i >= 3 else None
        trim(g); rgb, cov, sh = render_layers(g, SW, SH); rgb, s = crisp(rgb, cov)
        if undo: undo()
        if anim == 'rot':
            t = team_of(rgb); blood = (rgb[..., 0] > 2.6 * rgb[..., 1]) & (rgb[..., 0] > 2.6 * rgb[..., 2])
            if i in AGE:
                tint, grey = AGE[i]; L = rgb.mean(-1, keepdims=True)
                k = ~blood; rgb[k] = (rgb * (1 - grey) + L * grey)[k] * np.array(tint) if not t.any() else np.where(t[k][:, None], rgb[k] * tint[0], (rgb * (1 - grey) + L * grey)[k] * np.array(tint))
            if i >= 2:   # blood dries brown and sinks into the ground
                dry = {2: ((.60, .09, .06), 1), 3: ((.42, .14, .08), 1), 4: ((.36, .20, .11), .5)}[i]
                L = np.minimum(1, rgb[..., :1] / 150) * 200; rgb[blood] = (L * np.array(dry[0]))[blood]
                yy, xx = np.indices(s.shape)
                if dry[1] < 1: s &= ~(blood & ((xx + yy) % 2 == 0))
        out[str(f)] = np.dstack([rgb, s, sh]).astype(np.float32)
    np.savez_compressed(os.path.join(OUT, '%s_%d.npz' % (kind, d)), **out)


SIZE = {'elephant': 1.0, 'horseman': .88, 'chariot': .88, 'companion': .88, 'alexander': .92, 'ashoka': .92, 'warelephant': 1.0, 'guardsman': .86, 'cholaguard': .86, 'rajput': .88, 'ghuridarcher': .88, 'ghuridlancer': .88, 'prithviraj': .92}.get(WHAT.split(':')[-1].split('_')[0], .84)      # the figures are rendered larger than they appear, then brought down so that a man fits through the doors of the houses


def settle(rgb, s, sh, lying):
    """Bring a frame to its final size and into the light of the map: calmer highlights, less orange, a little darker towards the feet."""
    H, W = s.shape; w, h = round(W * SIZE), round(H * SIZE); a = s.astype(np.float32); t = team_of(rgb) & s
    f = lambda x: np.array(Image.fromarray(x.astype(np.float32)).resize((w, h), Image.LANCZOS)); g = lambda x: np.array(Image.fromarray(x.astype(np.float32)).resize((w, h), Image.BOX))
    al = f(a); tm = g(t) > .5 * np.maximum(g(a), .01); own = np.where(t, 0, a); wt = f(own); out = np.stack([f(rgb[..., i] * own) / np.maximum(wt, .15) for i in range(3)], -1); tw = f(t.astype(np.float32))
    cloth = np.stack([f(rgb[..., i] * t) / np.maximum(tw, .15) for i in range(3)], -1); solid = al > .5; out = np.clip(out, 0, 255)
    L = (out @ np.array([.3, .59, .11]))[..., None]; out = L + (out - L) * .90; out = out * np.array([1.0, 1.04, 1.05]); k = L / 255; out *= 1.0 - .18 * np.clip((k - .35) / .5, 0, 1)      # soft shoulder instead of glare
    out = np.where(tm[..., None], np.clip(cloth, 0, 255) * .94, out); ys = np.where(solid.any(1))[0]
    if len(ys) and not lying: y = np.arange(h); u = np.clip((ys[-1] - y) / max(1, .45 * (ys[-1] - ys[0])), 0, 1); out *= (.86 + .14 * u)[:, None, None]
    return np.clip(out, 0, 255), solid, f(sh.astype(np.float32))


def assemble(kind):
    """Packs every frame, trimmed to its own size, into one atlas. All directions share one palette, so colours never flicker."""
    fr = frames_of(kind); raw = {}
    for d in DIRS:
        z = np.load(os.path.join(OUT, '%s_%d.npz' % (kind, d))); raw.update({(d, int(k)): z[k] for k in z.files})
    lie = {n for n, (a, i, *_) in enumerate(fr) if a in ('die', 'rot') and (a == 'rot' or i > 3)}; raw = {k: settle(unpink(v[..., :3]), v[..., 3] > .5, v[..., 4], k[1] in lie) for k, v in raw.items()}; ax, ay, w_, h_ = round(SAX * SIZE), round(SAY * SIZE), round(SW * SIZE), round(SH * SIZE)
    pal = palette_of([v[:2] for v in raw.values()], 72); cut = {}
    for k, v in raw.items():
        im = sprite(*v, pal); b = im.getchannel('A').getbbox(); cut[k] = (im.crop(b), ax - b[0], ay - b[1])
        if b[0] == 0 or b[1] == 0 or b[2] == w_ or b[3] == h_: print('CLIPPED', kind, k, b)
    W = 4096 if sum((v[0].width + 1) * (v[0].height + 1) for v in cut.values()) > 2048 * 3700 else 2048; x = y = row = 0; pos = {}      # no side longer than phones can hold
    top = max(cut[d, 0][2] for d in DIRS) / DENS + 4
    for k in sorted(cut, key=lambda k: -cut[k][0].height):
        w, h = cut[k][0].size
        if x + w > W: x, y, row = 0, y + row + 1, 0
        pos[k] = (x, y); x += w + 1; row = max(row, h)
    sheet = Image.new('RGBA', (W, y + row))
    for k, p in pos.items(): sheet.paste(cut[k][0], p)
    save_png(sheet, os.path.join(SPR, kind + '.png'))
    anims, n0 = {}, 0
    for n, c, _, _ in SETS[kind]: anims[n] = [n0, c]; n0 += c
    cells = [[*pos[d, f], *cut[d, f][0].size, *cut[d, f][1:]] for d in DIRS for f in range(len(fr))]
    manifest(lambda m: m['units'].__setitem__(kind, {'file': kind + '.png', 'pixel': DENS, 'dirs': DIRS, 'anims': anims, 'top': top, 'frames': cells, **({'times': TIMES[kind]} if TIMES.get(kind) else {})}))
    print(kind, sheet.size); from sheets import split; manifest(lambda m: split(kind, m['units'][kind]))


if __name__ == '__main__':
    if WHAT.startswith('sheet:'): assemble(WHAT[6:])
    else: render_dir(WHAT.split(':')[0], int(WHAT.split(':')[1]))
    if os.path.exists(TMP): os.remove(TMP)
    print('done', WHAT)
