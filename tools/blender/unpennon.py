"""Takes the small pennon off the lance in pictures that are finished, without drawing them anew. (The owner's order: nobody carries a flag.)

    python3 tools/blender/unpennon.py find  <folder> <unit>:<dirs>     every picture is posed once more, not rendered: rays say which points are pennon, what stands behind it and where the ground is still in shadow;
                                                                        only where horse or rider stand behind it a small piece is rendered
    python3 tools/blender/unpennon.py twin  <folder> <unit>             the few places that show a picture from further back in the row (TWIN): always after find
    python3 tools/blender/unpennon.py gait  <folder> <unit>:<dirs>     the same for the movements in <unit>_gait.png
    WAY=a python3 tools/blender/unpennon.py fall <folder> <unit>:<dirs>     the same for the ways to fall in <unit>_fallen.png (a and b)
    python3 tools/blender/unpennon.py cut   <folder> <unit>             changes the sheets in place, only points of the pennon and its shadow; says how well both agree

Pictures made from now on have none: lance() in gunpowder.py, spear() in people.py.
"""
import sys, os, json, glob
import numpy as np
os.environ['PENNON'] = '1'      # here the models still need it, to know where it was
JOB, FOLDER, WHO = sys.argv[1:4]; KIND, _, DIRS_ = WHO.partition(':'); HERE = os.environ.get('TOOLS') or os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); SPRITES = os.path.join(HERE, '../../assets/sprites')
near = lambda m, r=1: np.any([np.roll(m, (y, x), (0, 1)) for y in range(-r, r + 1) for x in range(-r, r + 1)], 0)


def model():
    import importlib, re, runpy
    if JOB == 'gait': sys.argv = ['gaits_mounted.py', FOLDER, 'prove:' + KIND]; import gaits_mounted as gm; gm.add(); return gm.X
    if JOB == 'fall': os.environ.pop('FR', None); import fallen
    early = JOB == 'fall' and KIND == 'marathahorse'
    if early: sys.argv = ['x', FOLDER, 'savar:0']; import people, moves_horse; sys.argv[2] = KIND + ':0'; fallen.patch(os.environ['WAY'])      # before maratha.py puts its own horse in the place of the old one
    if KIND == 'marathahorse': sys.argv = ['x', FOLDER, KIND + ':0']; import maratha, pixel_art as pa; sys.argv[2] = KIND + ':0'
    else: sys.argv = ['moment_pics.py', FOLDER, KIND + ':0']; import moment_pics as mp; pa = mp.model(FOLDER, KIND); mp.add(KIND)
    if JOB == 'fall' and not early: fallen.patch(os.environ['WAY'])
    return pa


def find():
    pa = model(); import bpy, core, gunpowder as gu; from mathutils import Vector; from PIL import Image, ImageDraw
    getattr(gu, 'PLAIN', set()).clear(); man = json.load(open(os.path.join(SPRITES, 'manifest.json')))['units'][KIND]; n0 = len(man['frames']) // 8; A = man['anims']; way = '_' + os.environ['WAY'] if JOB == 'fall' else ''
    todo = [(a, i, 16) for a in ('march', 'run') if a in A for i in range(16)] if JOB == 'gait' else [f[:3] for f in pa.frames_of(KIND) if f[0] + way in A and (not way or f[0] == 'rot' or f[0] == 'die' and f[1] > 2)]
    if JOB == 'twin':      # places that show a later picture: that one's pose is the right one
        todo = [todo[t] for t in sorted({t for n, t in pa.TWIN.get(KIND, {}).items() if t > n})]
    SW, SH, S, SS = pa.SW, pa.SH, pa.SIZE, core.SS; g = pa.scene(SW, SH, pa.SAX, pa.SAY); J = pa.Mounted(KIND); sc = bpy.context.scene; r = sc.render; r.threads_mode = 'FIXED'; r.threads = 1; cam = np.array(sc.camera.matrix_world); inv = np.linalg.inv(cam); k = max(SW, SH) / sc.camera.data.ortho_scale
    W, H = round(SW * S), round(SH * S); ax, ay = round(pa.SAX * S), round(pa.SAY * S); ground = g.location.z; to = Vector(-cam[:3, 2]); sun = Vector((-.28, -.60, 1)).normalized()
    flat = lambda p: (lambda u: np.stack([(u[:, 0] * k + SW / 2) * S, (SH / 2 - u[:, 1] * k) * S], 1))(p @ inv[:3, :3].T + inv[:3, 3]); SUB = (.25, .75)
    def start(x, y): return Vector(cam[:3, :3] @ np.array([(x / S - SW / 2) / k, (SH / 2 - y / S) / k, 0.]) + cam[:3, 3])
    from mathutils.bvhtree import BVHTree; faces = {}
    def trees(pen, win):      # one tree for the pennon, one for all else that is drawn near it or near its shadow
        V, T, who = [], [], []; n = 0; x0, x1, y0, y1 = win
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.hide_render or o == g or not o.data.polygons or o.data.materials and o.data.materials[0].name == 'hole': continue
            me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; key = me.name, len(me.vertices), len(me.polygons)
            if key not in faces: me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); faces[key] = t.reshape(-1, 3)
            t = faces[key]
            if o == pen: own = BVHTree.FromPolygons(v.tolist(), t.tolist(), all_triangles=True); continue
            keep = None
            for q in (flat(v), flat(v + np.maximum(v[:, 2:] - g.location.z, 0) * np.array([.28, .60, -1.]))):
                side = (q[:, 0] < x0 - 2) | (q[:, 0] > x1 + 2) * 2 | (q[:, 1] < y0 - 2) * 4 | (q[:, 1] > y1 + 2) * 8
                if np.bitwise_and.reduce(side): continue      # all of it lies off one side
                k_ = (side[t[:, 0]] & side[t[:, 1]] & side[t[:, 2]]) == 0; keep = k_ if keep is None else keep | k_
            if keep is not None and keep.any(): t = t[keep]; u, inv_ = np.unique(t, return_inverse=True); V.append(v[u]); T.append(inv_.reshape(-1, 3) + n); n += len(u); who += [o.name] * len(t)
        return own, BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist(), all_triangles=True) if V else None, who
    for d in map(int, DIRS_ or '01234567'):
        out, done, pieces = {}, set(), 0
        for anim, i, n in todo:
            slot = A[anim + way][0] + i; cell = tuple(man['frames'][d * n0 + slot])
            if cell in done: continue
            done.add(cell); J.pose(anim, i, n, d); undo = pa.bury(KIND, i - 3, g) if anim == 'rot' and i >= 3 else None; bpy.context.view_layer.update()
            pen = [o for o in bpy.data.objects if o.type == 'MESH' and (len(o.data.vertices), len(o.data.polygons)) in ((153, 128), (135, 112)) and o.parent and o.parent.type == 'EMPTY' and not o.hide_render]
            if len(pen) != 1: print('no pennon', KIND, d, anim, i, len(pen), flush=True); undo and undo(); continue
            pen = pen[0]; M = np.array(pen.matrix_world); P = np.array([q.co[:] for q in pen.data.vertices]) @ M[:3, :3].T + M[:3, 3]; shaft = {o.name for o in pen.parent.children if o != pen}
            q = flat(P); z = np.maximum(P[:, 2:] - g.location.z, 0); t = flat(P + z * np.array([.28, .60, -1.])); box = lambda q, e: (int(q[:, 0].min()) - e, int(q[:, 0].max()) + e + 1, int(q[:, 1].min()) - e, int(q[:, 1].max()) + e + 1)
            a, b = box(q, 3), box(t, 3); x0, x1, y0, y1 = max(0, min(a[0], b[0])), min(W, max(a[1], b[1])), max(0, min(a[2], b[2])), min(H, max(a[3], b[3])); m = np.zeros((6, y1 - y0, x1 - x0), np.float32)      # pennon, figure behind, only the lance behind, shadow without, shadow of the pennon alone, looked at
            def spot(q, e):
                im = Image.new('L', (x1 - x0, y1 - y0)); dr = ImageDraw.Draw(im); [dr.polygon([(u - x0, v - y0) for u, v in q[list(f.vertices)]], fill=255, outline=255) for f in pen.data.polygons]; return near(np.asarray(im) > 0, e)
            on, shade = spot(q, 2), spot(t, 3)
            own, low = trees(pen, (x0, x1, y0, y1)), g.location.z + 1e-4
            def through(p, way_):      # what a ray meets: (was the pennon the first thing, what comes first when it is gone)
                a, _n, _i, far = own[0].ray_cast(p, way_); b, _n, i, deep = own[1].ray_cast(p, way_) if own[1] else (None,) * 4
                if way_ == to:
                    if a is not None and a.z < low: a = None
                    if b is not None and b.z < low: b = None
                return 'pennon' if a is not None and (b is None or far < deep) else None, None if b is None else own[2][i], b
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if on[y - y0, x - x0] or shade[y - y0, x - x0]:
                        m[5, y - y0, x - x0] = 1
                        p = start(x + .5, y + .5); f2, w2, _ = through(p + to * ((g.location.z - p.z) / to.z) + sun * .002, sun); m[3, y - y0, x - x0], m[4, y - y0, x - x0] = w2 is not None, f2 == 'pennon' and w2 is None
                        for sx in SUB if on[y - y0, x - x0] else ():
                            for sy in SUB:
                                first, what, _at = through(start(x + sx, y + sy), to); c = m[:, y - y0, x - x0]; c[0] += .25 * (first == 'pennon'); c[1] += .25 * (what is not None); c[2] += .25 * (what in shaft)
            new = near(m[0] > 0) & (m[1] >= .5) & (m[1] > m[2]); rgb = np.zeros((*new.shape, 3), np.float32)
            if (new & (m[0] >= .25)).any():      # something of the figure comes to light: a small piece is rendered
                ys, xs = np.where(new); e = 7; X0, X1, Y0, Y1 = max(0, int((xs.min() + x0) / S) - e), min(SW, int((xs.max() + x0 + 1) / S) + e), max(0, int((ys.min() + y0) / S) - e), min(SH, int((ys.max() + y0 + 1) / S) + e)
                r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (X0 + .1) / SW, (X1 + .1) / SW, 1 - (Y1 - .1) / SH, 1 - (Y0 - .1) / SH; hid = g.hide_render; g.hide_render = pen.hide_render = True
                w, h = X1 - X0, Y1 - Y0; raw = core.deepen(core.shot(w, h), w, h); g.hide_render, pen.hide_render = hid, False; solid = raw[..., 3:] / 255; red = lambda x: x.reshape(h, SS, w, SS, -1).mean((1, 3)); cov = red(solid); c, s = core.crisp(red(raw[..., :3] * solid) / np.maximum(cov, 1e-4), cov[..., 0])
                F, G = np.zeros((SH, SW, 3), np.float32), np.zeros((SH, SW), bool); F[Y0:Y1, X0:X1] = c; G[Y0:Y1, X0:X1] = s; lie = anim == 'rot' or anim == 'die' and i > 3; down = lie or anim == 'die' and i == 3; calm = 0 if KIND not in pa.BAY else {1: .62, 2: .75, 3: .88}.get(i, .5) if anim == 'die' else .5
                v = pa.settle(pa.unpink(F), G, np.zeros((SH, SW), np.float32), lie and 'horse', calm, (KIND in pa.GREY and down) * 1, KIND in pa.DARK and down and (anim, i) not in (('rot', 3), ('rot', 4))); rgb = v[0][y0:y1, x0:x1].astype(np.float32); known = v[1][y0:y1, x0:x1]; pieces += 1
                x = np.arange(x0, x1); y = np.arange(y0, y1); inside = (x[None] >= (X0 + 2) * S) & (x[None] < (X1 - 2) * S) & (y[:, None] >= (Y0 + 2) * S) & (y[:, None] < (Y1 - 2) * S)
                out[f'{slot}_rgb'] = np.dstack([rgb, known & inside]).astype(np.float32)
            undo and undo(); out[f'{slot}'] = np.round(m * 4).astype(np.uint8); out[f'{slot}_at'] = np.array([x0 - ax, y0 - ay])
        np.savez_compressed(os.path.join(FOLDER, f'{KIND}_{JOB}{way}_{d}.npz'), **out); print('done', KIND, JOB + way, d, len(done), 'pictures', pieces, 'pieces', flush=True)


if __name__ == '__main__' and JOB in ('find', 'twin', 'gait', 'fall'): os.makedirs(FOLDER, exist_ok=True); find()


def cut():
    from PIL import Image; from scipy import ndimage as nd
    man = json.load(open(os.path.join(SPRITES, 'manifest.json')))['units'][KIND]; names = man.get('files') or [man['file']]; old = [np.array(Image.open(os.path.join(SPRITES, n)).convert('RGBA')) for n in names]; new = [o.copy() for o in old]
    n0 = len(man['frames']) // 8; px = np.unique(np.concatenate([o[o[..., 3] == 255][:, :3] for o in old]), axis=0).astype(np.float32); pink = lambda c: (np.minimum(c[..., 0], c[..., 2]) > 2.5 * c[..., 1]) & (abs(c[..., 0].astype(int) - c[..., 2]) < 30); pal = px[~pink(px)]; agree = []; bad = []; tone = []; done = set()
    for path in sorted(glob.glob(os.path.join(FOLDER, KIND + '_*_?.npz')), key=lambda p: '_twin_' not in p):
        if not any(j in path for j in ('_twin_', '_find_', '_gait_', '_fall_')): continue
        d = int(path[-5]); z = np.load(path)
        for q in (q for q in z.files if '_' not in q):
            x, y, w, h, a, b, *p = man['frames'][d * n0 + int(q)]; f = p[0] if p else 0
            if (x, y, f) in done: continue
            done.add((x, y, f)); m = np.pad(z[q] / 4., ((0, 0), (4, 4), (4, 4))); ox, oy = z[q + '_at']; ox += a - 4; oy += b - 4; c0, c1, r0, r1 = max(0, -ox), min(m.shape[2], w - ox), max(0, -oy), min(m.shape[1], h - oy)
            if c0 >= c1 or r0 >= r1: bad.append((d, q, 'outside')); continue
            cut_ = lambda v: v[r0:r1, c0:c1]; was = old[f][y + oy + r0:y + oy + r1, x + ox + c0:x + ox + c1]; now = new[f][y + oy + r0:y + oy + r1, x + ox + c0:x + ox + c1]; pen, fig, shaft, shade, alone, seen = m; solid = was[..., 3] == 255
            soft = np.mean([np.roll(shade, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)], 0); pen, fig, shaft, soft, seen, alone = map(cut_, (pen, fig, shaft, soft, seen, alone)); ring = near(pen > 0); sure = pen > .9; sure.sum() > 12 and agree.append((was[sure][:, 3] == 255).mean()); sure.sum() > 12 and agree[-1] < .85 and bad.append((d, int(q), 'another pose? %.2f' % agree[-1]))
            gone = solid & (fig < .5) & ((pen > 0) | ring & (fig == 0)); body = ring & (fig >= .5) & (fig > shaft) & (pen >= .25) | near(pen >= .5) & (fig >= .5) & (fig > shaft); wood = (pen >= .5) & (shaft >= .5) & (fig == shaft)
            rest = solid & ~gone & ~ring; touch = (was[..., 3] == 165) & (near(pen > 0, 5) | near(alone > 0, 3)) & ~near(rest, 2); touch |= near(touch, 2) & ~solid & ~near(rest, 2)      # the dark line where a fallen pennon lay on the earth
            ground = (gone | touch | ~solid & (near(alone > 0, 3) | ring)) & ((was[..., 3] != 165) | touch); level = np.where(soft > .5, 112, np.where(soft > .2, 60, 0)); level = np.where(gone, level, np.minimum(level, was[..., 3])); now[ground] = np.array([12, 16, 10, 0], np.uint8); now[..., 3][ground] = level[ground]; now[ground & (level == 0)] = 0
            for _ in range(2):      # no thread of shade and no pinhole stays where the shadow was
                e = np.pad(now[..., 3], 1, mode='edge'); mid = np.median([e[i:e.shape[0] - 2 + i, j:e.shape[1] - 2 + j] for i in range(3) for j in range(3)], 0); k = ground & (now[..., 3] < 255) & np.isin(mid, (0, 60, 112)); now[k] = np.where(mid[k][:, None] > 0, np.array([12, 16, 10, 0]), 0); now[..., 3][k] = mid[k]
            if q + '_rgb' in z.files:
                v = cut_(np.pad(z[q + '_rgb'], ((4, 4), (4, 4), (0, 0)))); ok = v[..., 3] > .5; rgb = v[..., :3]; same = ok & solid & (pen == 0) & ~near(pen > 0) & (fig == 1) & ~pink(was)
                if same.sum() > 12: gain = was[same][:, :3].mean(0) / np.maximum(rgb[same].mean(0), 1); tone.append(gain); rgb = rgb * np.clip(gain, .8, 1.25)
                take = body & ok; t = pink(rgb); col = pal[(((rgb[:, :, None] - pal[None, None]) ** 2) * np.array([.9, 1.3, .8])).sum(-1).argmin(-1)]; mx = np.maximum(rgb[..., 0], rgb[..., 2]); lv = np.round(np.clip(mx / 255, .2, 1) * 12) / 12 * 255; col[t] = np.stack([lv, np.where(rgb[..., 1] > mx * .3, .28, 0) * lv, lv], -1)[t]; now[take, :3] = col[take]; now[take, 3] = 255
            elif (body & (pen >= .5)).any(): bad.append((d, q, 'no piece'))
            for i, j in zip(*np.where(wood)):      # the shaft under the seam: its own nearest point that was seen
                I, K = np.where(solid & (shaft >= .5) & (pen < .25) & ~pink(was))
                if len(I): n = ((I - i) ** 2 + (K - j) ** 2).argmin(); now[i, j] = was[I[n], K[n]]
            C = new[f][y:y + h, x:x + w]; near_ = np.zeros((h, w), bool); near_[oy + r0:oy + r1, ox + c0:ox + c1] = near(pen > 0, 2) | near(alone > 0, 3); L, n_ = nd.label(C[..., 3] > 0, np.ones((3, 3)))      # no loose speck stays
            for i, sl in enumerate(nd.find_objects(L), 1):
                part = L[sl] == i
                if part.sum() < 15 and (near_[sl] & part).any(): C[sl][part] = 0
    got = {(tuple(c[:2]), c[6] if len(c) > 6 else 0) for c in man['frames']}; print(KIND, 'pictures', len(done), 'of', len(got), '| pennon found where reckoned %.3f, worst %.2f' % (np.mean(agree), min(agree)), '| tone', np.round(np.median(tone, 0), 2) if tone else '', '| to look at', len(bad), bad[:4])
    import shutil; to = os.environ.get('TO', SPRITES)
    for n, o, v in zip(names, old, new):
        if (o != v).any(): save(Image.fromarray(v), os.path.join(to, n))


def save(im, path):      # as save_png in core.py, which needs Blender
    import importlib.util; import core; core.save_png(im, path)


if __name__ == '__main__' and JOB == 'cut': cut()
