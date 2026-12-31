"""Pixel sprites pre-rendered from Blender models: all seven Age 1 units and the house.

    python tools/blender/pixel_art.py <outdir> <unit>:<dir>     render one direction (0-7) of a unit named in SETS
    python tools/blender/pixel_art.py <outdir> sheet:<unit>     pack all rendered directions into the game's sprite atlas
    python tools/blender/pixel_art.py <outdir> cotton:villager  bleach the turbans in the sheet as it is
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

MOUNTED = ('horseman', 'chariot', 'elephant', 'companion', 'alexander', 'ashoka', 'warelephant', 'naiki', 'cannon', *RIDERS3)
SW, SH, SAX, SAY = fit(*((330, 300, 158, 196) if 'cannon' in WHAT else (330, 340, 158, 244) if any(k in WHAT for k in ('warelephant', 'naiki', 'ashoka', 'prithviraj')) else (320, 280, 154, 184) if any(k in WHAT for k in (*MOUNTED, 'phalangite')) else (232, 168, 112, 108) if any(k in WHAT for k in ('cholaguard', 'matchlockman')) else (192, 168, 92, 108)))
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


def touch(ground):
    """What ties a figure to the land. First 1 where some part of it rests on the ground, fading within a pixel or two: feet, hooves, wheels, a fallen body.
    Then the shadow of its legs, worked out point by point, because so thin a shadow is lost in the small rendered one."""
    from PIL import ImageFilter
    sc = bpy.context.scene; m = np.array(sc.camera.matrix_world.inverted()); z0 = ground.location.z; k = max(SW, SH) / sc.camera.data.ortho_scale; near, legs = np.zeros((2, SH, SW), np.uint8)
    def dot(on, p):
        u = p @ m[:3, :3].T + m[:3, 3]; on[np.clip((SH / 2 - u[:, 1] * k).astype(int), 0, SH - 1), np.clip((u[:, 0] * k + SW / 2).astype(int), 0, SW - 1)] = 255
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render or o == ground or o.get('earth'): continue
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); w = np.array(o.matrix_world); p = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
        z = p[:, 2:] - z0; q = p[(z < .045)[:, 0]].copy(); q[:, 2] = z0; dot(near, q)
        i = ((z > -.01) & (z < .36))[:, 0]; dot(legs, p[i] + np.maximum(z[i], 0) * np.array([.28, .60, -1.]))
    a = np.array(Image.fromarray(near).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur((2.0, .9))), np.float32) / 255
    b = np.array(Image.fromarray(legs).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.9)), np.float32) / 255
    return np.clip(np.maximum(a, np.roll(a, 2, 1)) * 1.5, 0, 1), b


def render_dir(kind, d):
    g = scene(SW, SH, SAX, SAY); bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = 1
    J = gunpowder.Cannon() if kind == 'cannon' else Mounted(kind) if kind in MOUNTED else soldier(kind); out = {}; fr = frames_of(kind)
    import people as pe; pe.CANT = {1: .55, 5: .55}.get(d, 0.) if kind == 'archer' else 0.
    pick = [int(x) for x in os.environ['FR'].split(',')] if os.environ.get('FR') else range(len(fr))
    for f in pick:
        if TWIN.get(kind, {}).get(f) in pick: continue
        anim, i, n, item, keys = fr[f]
        if kind in MOUNTED: J.pose(anim, i, n, d)
        else: apply(J, frame_pose(kind, anim, i, n, keys), d, anim, i, item)
        undo = bury(kind, i - 3, g) if anim == 'rot' and i >= 3 else None
        trim(g); rgb, cov, sh = render_layers(g, SW, SH); rgb, s = crisp(rgb, cov); near, legs = touch(g); sh = np.maximum(sh, legs); sh = np.where(near > .15, np.maximum(sh, near * 2), sh)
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


SIZE = {'elephant': .80, 'warelephant': .82, 'naiki': .82, 'horseman': .75, 'chariot': .75, 'companion': .75, 'alexander': .78, 'ashoka': .78, 'rajput': .75, 'ghuridarcher': .75, 'ghuridlancer': .75, 'prithviraj': .78, 'guardsman': .74, 'cholaguard': .74, 'matchlockman': .74, 'savar': .76, 'cannon': .76}.get(next(p for p in reversed(WHAT.split(':')) if not p.isdigit()).split('_')[0], .72)      # the figures are rendered larger than they appear, then brought down so that a man fits through the doors of the houses and an elephant with its riders stays below their roofs and an elephant with its riders stays below their roofs


def settle(rgb, s, sh, lying, bay=0, grey=0, dark=0):
    """Bring a frame to its final size and into the light of the map: calmer highlights, less orange, a little darker towards the feet."""
    H, W = s.shape; w, h = round(W * SIZE), round(H * SIZE); a = s.astype(np.float32); t = team_of(rgb) & s
    f = lambda x: np.array(Image.fromarray(x.astype(np.float32)).resize((w, h), Image.LANCZOS)); g = lambda x: np.array(Image.fromarray(x.astype(np.float32)).resize((w, h), Image.BOX))
    al = f(a); tm = g(t) > .5 * np.maximum(g(a), .01); own = np.where(t, 0, a); wt = f(own); out = np.stack([f(rgb[..., i] * own) / np.maximum(wt, .15) for i in range(3)], -1); tw = f(t.astype(np.float32))
    cloth = np.stack([f(rgb[..., i] * t) / np.maximum(tw, .15) for i in range(3)], -1); solid = al > .5; out = np.clip(out, 0, 255)
    L = (out @ np.array([.3, .59, .11]))[..., None]; out = L + (out - L) * .90; out = out * np.array([1.0, 1.04, 1.05]); k = L / 255; out *= 1.0 - .18 * np.clip((k - .35) / .5, 0, 1)      # soft shoulder instead of glare
    bay = 1 if lying == 'horse' else bay
    if bay:      # a bay horse turns orange where its flank faces the sun: half of this while it stands, all of it when it lies flat
        r, gr, b = [out[..., i] for i in range(3)]; q = np.clip((r - b - 45) / 60, 0, 1) * np.clip((r - gr - 12) / 25, 0, 1) * np.clip((r - 95) / 90, 0, 1) * bay; q = q[..., None]; L = (out @ np.array([.3, .59, .11]))[..., None]
        out = out * (1 - .30 * q); out = out + (L * (1 - .30 * q) - out) * .22 * q
    if grey:     # and a grey horse turns white when its flank lies under the sun
        L = out @ np.array([.3, .59, .11]); q = np.clip(1.4 - np.ptp(out, axis=-1) / 32, 0, 1) * np.clip((L - 105) / 60, 0, 1) * grey; out = out * (1 - .32 * q)[..., None]
    if dark:     # a dark brown horse stays dark
        r, gr, b = [out[..., i] for i in range(3)]; L = out @ np.array([.3, .59, .11]); q = np.clip((r - b - 12) / 15, 0, 1) * np.clip((95 - r + b) / 25, 0, 1) * np.clip((gr - .55 * r) / 12, 0, 1) * np.clip((L - 60) / 60, 0, 1) * dark; out = out * (1 - .36 * q)[..., None]
    if lying: wet = (out[..., 0] > 110) & (out[..., 1:].max(-1) < .12 * out[..., 0]); out[wet] = out[wet] * .58 + np.array([0, 7, 6])      # blood is dark, not signal red
    out = np.where(tm[..., None], np.clip(cloth, 0, 255) * .94, out); ys = np.where(solid.any(1))[0]
    if len(ys) and not lying: y = np.arange(h); u = np.clip((ys[-1] - y) / max(1, .45 * (ys[-1] - ys[0])), 0, 1); out *= (.86 + .14 * u)[:, None, None]
    from PIL import ImageFilter; soft = np.array(Image.fromarray((np.clip(sh, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))) / 255.; near = g(np.maximum(sh - 1, 0)); sh = f(soft)      # smooth, not ragged
    return np.clip(out, 0, 255), solid, np.where(near > .3, 1 + near, np.maximum(sh, near))


RIDERS = 'horseman chariot companion alexander ashoka prince rajput ghuridarcher ghuridlancer prithviraj savar'.split(); GREY = ('rajput', 'chariot', 'ashoka'); DARK = ('ghuridlancer', 'savar', 'alexander', 'prithviraj'); BAY = ('horseman', 'savar', 'ghuridarcher', 'ghuridlancer', 'companion')


COTTON = ('villager',)      # whose turban is of undyed cotton, so that nobody takes them for soldiers; sash and shoulder cloth keep the owner's colour


class Cotton:
    """Bleaches the turban in finished pictures. The figure is put into the same pose again, without rendering, to see which of the dyed points belong to the head."""
    def __init__(self, kind):
        self.kind = kind; self.ground = scene(SW, SH, SAX, SAY); self.J = soldier(kind); self.fr = frames_of(kind); self.parts = []; pink = np.array(lin(TEAM)[:3]); blue = np.array(lin(GEAR[kind]['trim'])[:3]); head = set(self.J['head'].children_recursive)
        for o in self.J['meshes']:
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); a = o.data.attributes.get('col'); m = o.data.materials[0]
            if a and any(n.type == 'ATTRIBUTE' for n in m.node_tree.nodes): c = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3]
            else: c = np.tile(np.array(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value)[:3], (len(v), 1))
            dyed_ = (np.minimum(c[:, 0], c[:, 2]) > 3 * c[:, 1]) & (c.max(1) > .02)
            if dyed_.any() or (o in head and np.allclose(c[0], blue, atol=.02)): self.parts.append((o, v, 1 if o in head else 2))      # hair and face carry no dye: left out, they would show through between the points
        assert any(q == 1 for *_, q in self.parts) and any(q == 2 for *_, q in self.parts)

    def __call__(self, im, d, f, ax, ay):
        """im: the cut-out of frame f in direction d, its foot at (ax, ay). Returns how many points were changed."""
        anim, i, n, item, keys = self.fr[f]; a = np.array(im)
        if anim in ('load', 'bundle'): return im, 0
        dyed_ = team_of(a[..., :3].astype(np.float32)) & (a[..., 3] == 255)
        if not dyed_.any(): return im, 0
        apply(self.J, frame_pose(self.kind, anim, i, n, keys), d, anim, i, item); undo = bury(self.kind, i - 3, self.ground) if anim == 'rot' and i >= 3 else None; bpy.context.view_layer.update()
        sc = bpy.context.scene; m = np.array(sc.camera.matrix_world.inverted()); k = max(SW, SH) / sc.camera.data.ortho_scale; H, W = dyed_.shape; near, who = np.full(H * W, -1e9), np.zeros(H * W, int); ox, oy = round(SAX * SIZE) - ax, round(SAY * SIZE) - ay
        for o, v, q in self.parts:
            if o.hide_render: continue
            w = np.array(o.matrix_world); u = (v @ w[:3, :3].T + w[:3, 3]) @ m[:3, :3].T + m[:3, 3]; x = ((u[:, 0] * k + SW / 2) * SIZE - ox).astype(int); y = ((SH / 2 - u[:, 1] * k) * SIZE - oy).astype(int); on = (x >= 0) & (y >= 0) & (x < W) & (y < H); at_ = y[on] * W + x[on]; z = u[on, 2]
            top = np.full(H * W, -1e9); np.maximum.at(top, at_, z); win = top > near; near[win] = top[win]; who[win] = q
        if undo: undo()
        if not (who == 1).any(): return im, 0
        from scipy import ndimage as nd; who = who.reshape(H, W); far, (iy, ix) = nd.distance_transform_edt(who == 0, return_indices=True); own = who[iy, ix]; turban = dyed_ & (own == 1)
        r, g, b = [a[..., q].astype(int) for q in range(3)]; cord = (a[..., 3] == 255) & ~dyed_ & (own == 1) & (far < 2) & (b > r + 14) & (b > g + 8) & nd.binary_dilation(turban, np.ones((3, 3)))      # the blue cord between its folds
        v = np.where(turban, a[..., 0], np.minimum(255, b * .8 + 60)).astype(np.float32)[turban | cord]; v = np.round(v / 21.25) * 21.25; a[turban | cord, :3] = np.clip(np.stack([v * .90 + 16, v * .845 + 12, v * .70 + 7], -1), 0, 235); return Image.fromarray(a), int((turban | cord).sum())


FELT = ('ghuridarcher',)      # whose saddle cloth stays plain: at this size the cream flowers of the appliqued felt fell apart into hooks, which nobody shall take for a cross


def plain(im, gone=None):
    """Takes the small cream figures out of the madder field of the saddle cloth; the cream line and the dyed edge round it stay. Returns the picture and which points were changed; gone: take these, for in the darkened picture of a dead horse the cloth has the colour of blood."""
    from scipy import ndimage as nd; a = np.array(im); c = a[..., :3].astype(np.float32); r, g, b = c[..., 0], c[..., 1], c[..., 2]; on = a[..., 3] == 255; dyed_ = team_of(c) & on
    field = on & ~dyed_ & (r > 48) & (g > .22 * r) & (g < .46 * r) & (b < .44 * r); field &= nd.uniform_filter(field.astype(np.float32), 9) > .15      # brick red, and enough of it: single points of that red lie in bridle and blood too
    if gone is None and field.sum() >= 20: gone = figures(on, field, dyed_, r, g, b)
    elif gone is not None: field = on & ~dyed_ & ~gone & (r > 48) & (g < .46 * r)
    if gone is None or not gone.any() or not field.any(): return im, np.zeros_like(on)
    iy, ix = nd.distance_transform_edt(~field, return_distances=False, return_indices=True); a[gone] = a[iy[gone], ix[gone]]; return Image.fromarray(a), gone


def figures(on, field, dyed_, r, g, b):
    from scipy import ndimage as nd; eight = np.ones((3, 3))
    y, x = np.mgrid[-4:5, -4:5]; near = nd.binary_dilation(dyed_, eight); wide = nd.binary_erosion(nd.binary_dilation(np.pad(field, 6), x * x + y * y <= 18), x * x + y * y <= 18)[6:-6, 6:-6]
    other = on & ~dyed_ & ~field & (r + g + b > 95) & (r > b - 12); gone = other & wide & ~near      # whatever small thing has red on both its sides: a cream figure and its brownish rim
    lab, n = nd.label(other & ~near & (r + g + b > 330) | gone, eight)      # and the petals that reach out of it, but no more than one figure is large
    for i, box in enumerate(nd.find_objects(lab)):
        one = lab[box] == i + 1; k = (one & gone[box]).sum()
        if k and one.sum() <= 1.6 * k + 4: gone[box] |= one
    return gone


def bleach(kind):
    """The sheet as it is, with the turbans bleached; nothing else changes. Does no harm a second time."""
    m = json.load(open(os.path.join(SPR, 'manifest.json')))['units'][kind]; p = os.path.join(SPR, m['file']); im = Image.open(p).convert('RGBA'); c = Cotton(kind); n = len(m['frames']) // 8; seen, sum_ = set(), 0
    for d in DIRS:
        for f in range(n):
            x, y, w, h, ax, ay = m['frames'][d * n + f][:6]
            if (x, y) in seen: continue
            seen.add((x, y)); q, k = c(im.crop((x, y, x + w, y + h)), d, f, ax, ay); sum_ += k
            if k: im.paste(q, (x, y))
            elif c.fr[f][0] not in ('load', 'bundle'): print('no turban seen', d, c.fr[f][:2])
    save_png(im, p); print('bleached', kind, sum_, 'points in', len(seen), 'pictures')


def kept(kind):
    """The colours of the sheet that is in the game (KEEP=1): a unit whose model was changed in one place is packed again and nothing else on it looks different."""
    m = json.load(open(os.path.join(SPR, 'manifest.json')))['units'][kind]; px = np.concatenate([np.array(Image.open(os.path.join(SPR, f)).convert('RGBA')).reshape(-1, 4) for f in m.get('files') or [m['file']]])
    px = np.unique(px[px[:, 3] == 255][:, :3], axis=0).astype(np.float32); return px[~team_of(px)]


def assemble(kind):
    """Packs every frame, trimmed to its own size, into one atlas. All directions share one palette, so colours never flicker."""
    fr = frames_of(kind); raw, off = {}, {}; lie = {n for n, (a, i, *_) in enumerate(fr) if a in ('die', 'rot') and (a == 'rot' or i > 3)}
    down = lambda n: n in lie or fr[n][:2] == ('die', 3)
    calm = lambda n: 0 if kind not in BAY else {1: .62, 2: .75, 3: .88}.get(fr[n][1], .5) if fr[n][0] == 'die' else .5      # grows as it falls, so that the colour does not jump
    for d in DIRS:      # brought to size and trimmed as they are read: whole, all of them would not fit in memory
        z = np.load(os.path.join(OUT, '%s_%d.npz' % (kind, d)))
        for k in z.files:
            v = z[k]; v = settle(unpink(v[..., :3]), v[..., 3] > .5, v[..., 4], (int(k) in lie) and (kind in RIDERS and 'horse' or True), calm(int(k)), (kind in GREY and down(int(k))) * (.5 if kind == 'ashoka' else 1), kind in DARK and down(int(k)) and fr[int(k)][:2] not in (('rot', 3), ('rot', 4))); ys, xs = np.where(v[1] | (v[2] > .09)); y, x = ys.min(), xs.min()
            raw[d, int(k)] = [c[y:ys.max() + 1, x:xs.max() + 1].copy() for c in v]; off[d, int(k)] = (int(x), int(y))
    same = lambda k: (k[0], TWIN.get(kind, {}).get(k[1], k[1]))
    ax, ay, w_, h_ = round(SAX * SIZE), round(SAY * SIZE), round(SW * SIZE), round(SH * SIZE)
    pal = kept(kind) if os.environ.get('KEEP') else palette_of([v[:2] for v in raw.values()], 72); cut = {}; cotton = Cotton(kind) if kind in COTTON else None
    for k, v in raw.items():
        im = sprite(*v, pal); b = im.getchannel('A').getbbox(); x, y = off[k]; im = im.crop(b); b = (b[0] + x, b[1] + y, b[2] + x, b[3] + y); cut[k] = (cotton(im, *k, ax - b[0], ay - b[1])[0] if cotton else im, ax - b[0], ay - b[1])
        if b[0] == 0 or b[1] == 0 or b[2] == w_ or b[3] == h_: print('CLIPPED', kind, k, b)
    for k in sorted(cut) if kind in FELT else ():
        im, x, y = cut[k]; m = None
        if fr[k[1]][:2] == ('rot', 2):      # the pose of the picture before, only darker
            q, u, v = cut[k[0], k[1] - 1]; m = np.zeros((im.height + 80, im.width + 80), bool); h, w = found.shape; m[40 + y - v:40 + y - v + h, 40 + x - u:40 + x - u + w] = found; m = m[40:-40, 40:-40]
        im, found = plain(im, m); cut[k] = (im, x, y)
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
    cells = [[*pos[q], *cut[q][0].size, *cut[q][1:]] for d in DIRS for f in range(len(fr)) for q in [same((d, f))]]
    manifest(lambda m: m['units'].__setitem__(kind, {'file': kind + '.png', 'pixel': DENS, 'dirs': DIRS, 'anims': anims, 'top': top, 'frames': cells, **({'times': TIMES[kind]} if TIMES.get(kind) else {})}))
    print(kind, sheet.size); from sheets import split; manifest(lambda m: split(kind, m['units'][kind]))


if __name__ == '__main__':
    if WHAT.startswith('sheet:'): assemble(WHAT[6:])
    elif WHAT.startswith('cotton:'): bleach(WHAT[7:])
    else: render_dir(WHAT.split(':')[0], int(WHAT.split(':')[1]))
    if os.path.exists(TMP): os.remove(TMP)
    print('done', WHAT)
