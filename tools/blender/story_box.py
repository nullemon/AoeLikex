"""The story screen: a painted box of carved wood whose doors open on small stages (js/story.js, docs/story-scenes.md).

    python3 tools/blender/story_box.py <outdir> <scene> whole            one picture of the scene as the eye sees it at the start, to judge it (W=1280, SAMPLES=24)
    python3 tools/blender/story_box.py <outdir> <scene> boards 0,1,2     the boards of the stage one by one with clear ground: <outdir>/<scene>/raw_<k>.png
    python3 tools/blender/story_box.py <outdir> <scene> actor:<name>:<frames>   phases of a moving figure, e.g. actor:pratap:0-7 (only the shadows of the other figures of the first phase fall on it)
    python3 tools/blender/story_box.py <outdir> <scene> pack             webp files, small ones, and scene.json
    python3 tools/blender/story_box.py <outdir> box frame|left|right|inner|pack
Scenes are in story_<chapter>.py. RES=samples of the carving per unit (default 60 for drafts, 110 for finals).
"""
import sys, os, json, importlib, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from story_carve import *

OUTDIR, SCENE = os.path.abspath(sys.argv[1]), sys.argv[2]
JOB = sys.argv[3] if len(sys.argv) > 3 else 'whole'
W, SAMPLES, RES = int(os.environ.get('W', 1280)), int(os.environ.get('SAMPLES', 24)), int(os.environ.get('RES', 60))
D = 18.                                  # from the eye to the front of the box
OPEN = (-7.2, -3.9, 7.2, 3.9)            # the opening of the box: x0, y0, x1, y1, y down
sys.argv = [sys.argv[0], OUTDIR, 'rajput']      # what the modules of the figures expect
from story_figures import *
from mathutils import Vector


def studio(w, h, view, key=1., fill=1., foot=1., look='AgX - Medium High Contrast', exposure=.5, tint=(1, .84, .64), sky=(.55, .62, .95)):
    """view: the piece of the front plane that the picture shows."""
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); horse.SHAPE.clear(); s = bpy.context.scene; r, c = s.render, s.cycles; r.engine = 'CYCLES'; c.samples = SAMPLES; c.use_denoising = True; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 3; r.resolution_x, r.resolution_y = w, h; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'
    r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', 2)); s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure
    wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (*sky, 1); b.inputs[1].default_value = .30 * fill
    cam = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cam); s.collection.objects.link(o); s.camera = o; o.location = (0, -D, 0); o.rotation_euler = (math.pi / 2, 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36
    x0, y0, x1, y1 = view; vw = x1 - x0; cam.lens = 36 * D / vw; cam.shift_x = (x0 + x1) / 2 / vw; cam.shift_y = -(y0 + y1) / 2 / vw; cam.clip_end = 100
    def lamp(at, to, power, size, col):
        l = bpy.data.lights.new('l', 'AREA'); l.energy, l.size, l.color = power, size, col; q = bpy.data.objects.new('l', l); s.collection.objects.link(q); q.location = at; q.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return q
    lamp((-9.5, -7.5, 9.), (1., 6., -1.), 2600 * key, 1.6, tint).visible_glossy = False            # the window at the upper left; it lights, but leaves no white patch on the varnish
    lamp((9, -6, 2), (0, 6, 0), 420 * fill, 5., (.62, .72, 1.))             # cool light of the room
    if foot: lamp((0, -1.6, -5.2), (0, 6, 1.5), 260 * foot, 6., (1, .55, .24))      # oil lamps at the foot of the stage
    return s


def aim(s, w, h, view):
    """Points the eye at another piece of the front plane, with the same number of pixels for a unit."""
    x0, y0, x1, y1 = view; cam = s.camera.data; vw = x1 - x0; cam.lens = 36 * D / vw; cam.shift_x = (x0 + x1) / 2 / vw; cam.shift_y = -(y0 + y1) / 2 / vw; s.render.resolution_x = int(round(w * vw / (WIDE[2] - WIDE[0]))); s.render.resolution_y = h


def board_mesh(b, z, name='board', wear=.35, half=None):
    """A Board in wood, its back at depth z + .22. The colours lie on it as a picture, so the painted lines stay sharp."""
    st = max(1, int(round(b.res / (half or min(b.res, 62))))); H, M = b.H[::st, ::st], b.M[::st, ::st]; ny, nx = H.shape; xs, ys = b.x0 + np.arange(nx) * st / b.res, b.y0 + np.arange(ny) * st / b.res
    inside, outside = nd.distance_transform_edt(M), nd.distance_transform_edt(~M); sd = nd.gaussian_filter(np.where(M, -inside + .5, outside - .5), .8); gy, gx = np.gradient(sd); near = nd.binary_dilation(M, iterations=1) & ~M
    X, Y = np.meshgrid(xs, ys); px = st / b.res; X = np.where(near, X - sd * gx * px, X); Y = np.where(near, Y - sd * gy * px, Y); idx = nd.distance_transform_edt(~M, return_indices=True)[1]; HH = H[idx[0], idx[1]]; HH = np.where(near, HH * .75, HH); use = M | near
    q = use[:-1, :-1] & use[1:, :-1] & use[1:, 1:] & use[:-1, 1:] & (M[:-1, :-1] | M[1:, :-1] | M[1:, 1:] | M[:-1, 1:]); n = ny * nx; ids = np.arange(n).reshape(ny, nx); keep = np.zeros(n, bool)
    F = np.stack([ids[:-1, :-1][q], ids[1:, :-1][q], ids[1:, 1:][q], ids[:-1, 1:][q]], 1); keep[F.ravel()] = True; new = np.cumsum(keep) - 1; V = np.stack([X.ravel(), z - HH.ravel(), -Y.ravel()], 1)[keep]; F = new[F]
    e = np.concatenate([F[:, [k, (k + 1) % 4]] for k in range(4)]); key = np.minimum(e[:, 0], e[:, 1]).astype(np.int64) * len(V) + np.maximum(e[:, 0], e[:, 1]); _, first, cnt = np.unique(key, return_index=True, return_counts=True); rim = e[first[cnt == 1]]      # the edge of the board: walls to the back
    bv = np.unique(rim); back = V[bv].copy(); back[:, 1] = z + .22; m2 = np.full(len(V), -1); m2[bv] = np.arange(len(bv)) + len(V); wall = np.stack([rim[:, 1], rim[:, 0], m2[rim[:, 0]], m2[rim[:, 1]]], 1); UV = np.stack([(V[:, 0] - b.x0) / (b.x1 - b.x0), 1 - (-V[:, 2] - b.y0) / (b.y1 - b.y0)], 1); V = np.concatenate([V, back]); UV = np.concatenate([UV, UV[bv]]); F = np.concatenate([F, wall])
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', UV[F.ravel()].astype(np.float32).ravel()); me.update(calc_edges=True); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    idx = nd.distance_transform_edt(~b.M, return_indices=True)[1]; C = b.C[idx[0], idx[1]]; im = bpy.data.images.new(name, b.nx, b.ny, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; a = np.ones((b.ny, b.nx, 4), np.float32); a[..., :3] = C; a[..., 3] = 1; im.pixels.foreach_set(a[::-1].ravel()); im.update()
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; p = next(k for k in N if k.type == 'BSDF_PRINCIPLED'); L.new(t.outputs[0], p.inputs['Base Color']); wood_nodes(m, wear, .8, .50)
    if b.G.any():      # gold leaf
        g = bpy.data.images.new(name + 'g', b.nx, b.ny, float_buffer=True); g.colorspace_settings.name = 'Non-Color'; a = np.ones((b.ny, b.nx, 4), np.float32); a[..., :3] = b.G[..., None]; g.pixels.foreach_set(a[::-1].ravel()); g.update(); t = N.new('ShaderNodeTexImage'); t.image = g; L.new(t.outputs[0], p.inputs['Metallic'])
    me.materials.append(m); return o


def place(o, x, y, z, k=1., flip=False, turn=0., press=1.):
    """Sets a figure with its feet at x, y on the plane z, k times as large."""
    o.scale = (-k if flip else k, k * press, k); o.location = (x, z, -y); o.rotation_euler = (0, math.radians(turn), 0); return o


def shoot(path, only_=None):
    """only_: objects; just the piece of the picture that they fill is worked out."""
    s = bpy.context.scene; r = s.render; r.filepath = path; r.use_border = bool(only_)
    if only_:
        from bpy_extras.object_utils import world_to_camera_view as see
        bpy.context.view_layer.update(); q = np.array([see(s, s.camera, o.matrix_world @ Vector(c))[:2] for o in only_ for c in o.bound_box]); (r.border_min_x, r.border_min_y), (r.border_max_x, r.border_max_y) = np.clip(q.min(0) - .004, 0, 1).tolist(), np.clip(q.max(0) + .004, 0, 1).tolist()
    bpy.ops.render.render(write_still=True)


def even(im):
    """A board on rollers: its two ends must meet, so the light, which falls from the left, is made equal at both."""
    a = np.array(im).astype(np.float32); w = a.shape[1]; n = w // 40; m = (a[..., 3] > 200) & np.roll(a[..., 3] > 200, 0, 1); lum = lambda c: a[:, c, :3][m[:, c]].reshape(-1, 3).mean(0) if m[:, c].any() else None; l, r = lum(slice(0, n)), lum(slice(w - n, w))
    if l is not None and r is not None: t = np.linspace(-.5, .5, w)[:, None]; a[..., :3] = np.clip(a[..., :3] * (np.maximum(l, 1) / np.maximum(r, 1)) ** t, 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def edged(im):
    """Eight steps of clearness are enough for the edge of a figure and save a quarter of the file. Soft things such as dust keep all of theirs."""
    a = np.array(im); v = a[..., 3]
    if ((v > 0) & (v < 255)).sum() > .25 * max(1, (v > 0).sum()): return im
    a[..., 3] = np.round(np.clip((v.astype(float) - 12) / 231, 0, 1) * 7) / 7 * 255; return Image.fromarray(a, 'RGBA')


def crop_save(im, view, z, path, name, big, small=.5, quality=80, whole=False):
    """Cuts the clear margin away, writes the webp and its small brother, and gives back the place of the picture on the board at depth z."""
    a = np.array(im); al = a[..., 3] > 6; ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]; x0, x1, y0, y1 = max(xs[0] - 2, 0), min(xs[-1] + 3, a.shape[1]), max(ys[0] - 2, 0), min(ys[-1] + 3, a.shape[0])
    if whole: x0, x1 = 0, a.shape[1]
    q = im.crop((x0, y0, x1, y1)); os.makedirs(path + '/s', exist_ok=True); s = 1 + z / D; k = (view[2] - view[0]) / a.shape[1]; edged(q).save(f'{path}/{name}.webp', quality=quality, method=6, alpha_quality=90); edged(q.resize((max(1, int(q.width * small)), max(1, int(q.height * small))), Image.LANCZOS)).save(f'{path}/s/{name}.webp', quality=quality - 2, method=6, alpha_quality=85)
    return [round(v * s, 4) for v in (view[0] + x0 * k, view[1] + y0 * k, view[0] + x1 * k, view[1] + y1 * k)]


OVER = .8      # how much more than the opening every board shows on each side, for the way of the eye
ROLL = 8.6      # half the length of a board on rollers, seen at the front
WIDE = (OPEN[0] - OVER, OPEN[1] - OVER * .6, OPEN[2] + OVER, OPEN[3] + OVER * .6)


STEPS = [(72, 1.), (64, 1.), (58, .85), (52, .8)]; MOST = 450      # quality of the pictures and size of the moving figures; KB that a scene may weigh


def pack(T):
    """The finest step whose files stay under MOST, else the smallest one."""
    for q, cut in STEPS:
        kb = pack_as(T, q, cut)
        if kb <= MOST: break


def pack_as(T, quality, cut):
    """raw_<board>.png and act_<name>_<frame>.png become the files of the game."""
    from PIL import ImageFilter
    src, out = f'{OUTDIR}/{SCENE}', os.path.join(ROOT_, 'assets', 'story', SCENE); os.makedirs(out + '/s', exist_ok=True); d = {k: T[k] for k in ('cam', 'dust', 'lamps') if k in T}; d['boards'], d['actors'] = [], []; mv = T.get('move', {})
    for name, z, _ in T['boards']:
        im = Image.open(f'{src}/raw_{name}.png').convert('RGBA'); roll = 'tile' in mv.get(name, {}); im = even(im) if roll else im
        d['boards'].append(dict(src=name + '.webp', z=z, at=crop_save(im, (-ROLL, WIDE[1], ROLL, WIDE[3]) if roll else WIDE, z, out, name, 1, quality=quality, whole=roll), **mv.get(name, {})))
    for name, z, _ in T.get('actors', []):
        if not os.path.exists(f'{src}/act_{name}_0.png'): print('missing', name); continue
        n = T.get('frames', {}).get(name, 1); ims = [Image.open(f'{src}/act_{name}_{k}.png').convert('RGBA') for k in range(n)]; al = np.max([np.array(i)[..., 3] for i in ims], 0) > 6; ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]; box_ = (max(xs[0] - 2, 0), max(ys[0] - 2, 0), min(xs[-1] + 3, al.shape[1]), min(ys[-1] + 3, al.shape[0])); w, h = box_[2] - box_[0], box_[3] - box_[1]
        cols = int(max(1, min(n, 3800 // w))); sheet = Image.new('RGBA', (cols * w, -(-n // cols) * h)); [sheet.paste(i.crop(box_), ((k % cols) * w, (k // cols) * h)) for k, i in enumerate(ims)]; s = 1 + z / D; k = (WIDE[2] - WIDE[0]) / al.shape[1]
        if n > 1 and cut < 1: w_, h_ = round(w * cut), round(h * cut); sheet = join([c.resize((w_, h_), Image.LANCZOS) for c in cells(sheet, cols, n, w, h)], cols); w, h = w_, h_
        edged(sheet).save(f'{out}/{name}.webp', quality=quality, method=6, alpha_quality=90); edged(sheet.resize((cols * (w // 2), sheet.height // h * (h // 2)), Image.LANCZOS)).save(f'{out}/s/{name}.webp', quality=quality - 2, method=6, alpha_quality=85)
        d['actors'].append(dict(src=name + '.webp', z=z, at=[round(v * s, 4) for v in (WIDE[0] + box_[0] * k, WIDE[1] + box_[1] * k, WIDE[0] + box_[2] * k, WIDE[1] + box_[3] * k)], **({'cols': cols, 'frames': n} if n > 1 else {}), **mv.get(name, {})))
    json.dump(d, open(out + '/scene.json', 'w'), separators=(',', ':')); kb = sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out) if f.endswith('webp')) // 1024; print(SCENE, 'quality', quality, 'figures', cut, kb, 'KB; small', sum(os.path.getsize(f'{out}/s/{f}') for f in os.listdir(out + '/s')) // 1024, 'KB'); return kb


def cells(sheet, cols, n, w, h): return [sheet.crop((k % cols * w, k // cols * h, k % cols * w + w, k // cols * h + h)) for k in range(n)]


def join(ims, cols):
    w, h = ims[0].size; o = Image.new('RGBA', (cols * w, -(-len(ims) // cols) * h)); [o.paste(i, (k % cols * w, k // cols * h)) for k, i in enumerate(ims)]; return o


def only(objs, name):
    """The eye sees this board alone; the others go on throwing their shadows and their light."""
    for n, l in objs.items():
        for o in l: o.visible_camera = n == name


def clear(objs, names, front):
    """Moves the figures before a surface so far towards the eye that they only throw their shadow on it and do not stand in it: where a back is sunk into the surface, a black shape would stay behind when the figure walks on."""
    bpy.context.view_layer.update()
    for n in names:
        for o in objs.get(n, []):
            y = max((o.matrix_world @ Vector(c)).y for c in o.bound_box)
            if y > front: o.location.y -= min(1.2, y - front)
    bpy.context.view_layer.update()


ROOT_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    os.makedirs(os.path.join(OUTDIR, SCENE), exist_ok=True)
    if SCENE == 'box': import story_case; return story_case.build(sys.modules[__name__])
    import story_figures; story_figures.CLEAN = SCENE.split('_')[0] not in ('haldighati', 'chittor', 'kumbhalgarh', 'dewair')
    mod = importlib.import_module('story_' + SCENE.split('_')[0]); T = mod.SCENES[SCENE]; src = f'{OUTDIR}/{SCENE}'
    if JOB == 'pack': return pack(T)
    view = OPEN if JOB in ('whole', 'carve') else WIDE; w = W; h = int(round(W * (view[3] - view[1]) / (view[2] - view[0])))
    if JOB in ('carve', 'fake'):      # the drawing alone, without Blender: all boards one behind the other; or each as a stand-in for its render
        cw = w; ch = h; out = Image.new('RGB', (cw, ch)); u = cw / (view[2] - view[0])
        for k, (name, z, fn) in enumerate(T['boards']):
            b = fn(RES); im = b.look(); q = u / (1 + z / D); size = (int((b.x1 - b.x0) * q), int((b.y1 - b.y0) * q)); at = (int((b.x0 / (1 + z / D) - view[0]) * u), int((b.y0 / (1 + z / D) - view[1]) * u)); a = Image.fromarray((b.M * 255).astype(np.uint8)).resize(size, Image.LANCZOS); im = im.resize(size, Image.LANCZOS)
            if JOB == 'fake': r = Image.new('RGBA', (cw, ch)); im.putalpha(a); r.paste(im, at); r.save(f'{src}/raw_{name}.png')
            else: out.paste(im, at, a)
        if JOB == 'carve': out.save(f'{src}/look.png')
        return
    s = studio(w, h, view, **T.get('light', {})); objs = {}; what, *arg = JOB.split(':')
    for x, y, z, power in T.get('torches', []):      # fire that lights the scene: place on the picture, depth, watts
        l = bpy.data.lights.new('t', 'POINT'); l.energy, l.shadow_soft_size, l.color = power, .16, (1, .50, .16); q = bpy.data.objects.new('t', l); s.collection.objects.link(q); q.location = (x * (1 + z / D), z, -y * (1 + z / D)); q.visible_glossy = False
    order = [n for n, *_ in T['boards']]; want = [n for n in order if n in (os.environ.get('ONLY') or ','.join(order)).split(',')] if what in ('boards', 'whole') else []; low = min(RES, int(os.environ.get('LOW', 34)))
    depth = {n: z for n, z, _ in [*T['boards'], *T.get('actors', [])]}; far = 99. if what == 'whole' else depth[arg[0]] if what == 'actor' else depth[want[0]]
    # The light comes from the front, so nothing behind a board or a figure can throw a shadow on it. It is left out: it costs memory, and where its carving bulges out through the board in front, that place would be black.
    for name, z, fn in T['boards']:
        if z > far: continue
        b = fn(RES if name in want or what == 'whole' else low if far - z < 4.2 else min(low, 18)); objs[name] = [board_mesh(b, z, name, wear=.06 if name == 'sky' else .35, half=min(b.res, 42) if name == 'sky' else None)]; del b      # finely only where the eye will see it; worn spots in a sky look like dirt
    acts = {name: (z, fn) for name, z, fn in T.get('actors', [])}; as_list = lambda q: q if isinstance(q, list) else [q]
    for name, (z, fn) in acts.items():
        if (z <= far or what == 'whole') and (what == 'whole' or far - z < 5.2) and (what != 'actor' or name != arg[0]): objs[name] = as_list(fn(0, z))      # a figure far in front of a board throws no shadow there that one would see
    if what == 'whole': return shoot(f'{src}/whole.png')
    if what == 'boards':
        for name in want:
            for n in [n for n in objs if depth[n] > depth[name]]: [bpy.data.objects.remove(o) for o in objs.pop(n)]
            clear(objs, acts, depth[name] - .40); only(objs, name); roll = 'tile' in T.get('move', {}).get(name, {}); aim(s, w, h, (-ROLL, WIDE[1], ROLL, WIDE[3]) if roll else WIDE)
            for n in objs:      # what rolls by carries no shadow of what stays, and throws none on it
                for o in objs[n]: o.visible_shadow = not roll or n == name
            shoot(f'{src}/raw_{name}.png', objs[name])
    if what == 'actor':      # actor:<name>:<from>-<to>
        name = arg[0]; z, fn = acts[name]; a, b = (int(v) for v in (arg[1].split('-') if len(arg) > 1 else (0, 0)))
        for k in range(a, b + 1):
            objs[name] = as_list(fn(k, z)); bpy.context.view_layer.update(); clear(objs, [n for n in acts if n != name], min((o.matrix_world @ Vector(c)).y for o in objs[name] for c in o.bound_box) - .02); only(objs, name); shoot(f'{src}/act_{name}_{k}.png', objs[name])
            for o in objs[name]: bpy.data.objects.remove(o)


if __name__ == '__main__': main()
