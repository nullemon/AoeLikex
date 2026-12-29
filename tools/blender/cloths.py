"""Cloths in the players' colours for the buildings, as a layer of their own: the building itself stays as it is and is only opened to hold the cloths, to hide what lies behind it, and to take their shadow.

    python3 tools/blender/cloths.py <outdir> <building> [whole|torn] [map]      map: prints how high the model is, for placing cloths
Out come <building>.npz (the layer in the frame of the building's picture) and, with cloths_pack.py, the pictures. What hangs where: cloths_plan.py.
"""
import sys, os, runpy
OUT_, NAME = os.path.abspath(sys.argv[1]), sys.argv[2]; TORN = 'torn' in sys.argv[3:]; MAP = 'map' in sys.argv[3:]
MODEL = {'siegeyard': 'siegeworks', 'mill': 'mill', 'market': 'bazaar', 'vidya': 'vidya', 'dock': 'dock', 'lookout': 'lookout', 'gate': 'walls', 'house': 'houses', 'house2': 'houses', 'house3': 'houses', 'stable': 'bld_animals', 'elephantpen': 'bld_animals', 'town': 'bld_hall', 'barracks': 'bld_military', 'range': 'bld_military', 'storehouse': 'bld_military', 'sabha': 'hallcourt', 'smithy': 'new8', 'arogya': 'new8', 'sarai': 'new8'}
base = NAME.split('_')[0]; age = next((a for a in ('a2', 'a3', 'a4') if a in NAME.split('_')), ''); own = ('siegeworks', 'mill', 'bazaar', 'vidya', 'dock', 'lookout', 'walls', 'hallcourt', 'new8'); file = MODEL[base] if MODEL[base] in own or not age else {'a2': 'age2', 'a3': 'age3', 'a4': 'age4'}[age]
if base == 'gate' and 'a5' in NAME: file, age = 'basalt_gate', 'a5'
if base in ('gate', 'barracks', 'range', 'stable', 'elephantpen') and age == 'a4': file = 'age4_war'
sys.argv = [file + '.py', OUT_, NAME]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import *
import core as pa
MAG, GOLD, DARKGOLD = np.array(lin(TEAM)), np.array(lin('#c98a2a')), np.array(lin('#8f5c18')); rng = np.random.RandomState(sum(map(ord, NAME)))
if not age: GOLD, DARKGOLD = np.array(lin('#cfb98a')), np.array(lin('#94794a'))      # the first age: plain woven cloth with an undyed border
smooth = lambda t: t * t * (3 - 2 * t)


class Cloths:
    def __init__(s): s.dg = bpy.context.evaluated_depsgraph_get(); s.sc = bpy.context.scene; s.objs = []; s.cloth = mat('#ffffff', .95, vcol=True); s.gold = mat('#d9a23a', .45, .3)
    def ray(s, p, d):
        ok, q, n, *_ = s.sc.ray_cast(s.dg, Vector(p), Vector(d)); return (q, n) if ok else (None, None)
    def H(s, x, y): q, _ = s.ray((x, y, 30), (0, 0, -1)); return q.z if q else 0.
    def sheet(s, P, col, holes=True):
        """P: rows of points; col: their colours. Torn: holes, a frayed lower edge (the last rows) and hanging threads."""
        n, m = len(P), len(P[0]); keep = np.ones((n - 1, m - 1), bool)
        if TORN and holes:
            I, J = np.indices(keep.shape); r = rng
            for _ in range(max(3, int(n * m / 420))):
                a, b, ra, rb = r.uniform(.15, 1) * n, r.uniform(0, 1) * m, r.uniform(.05, .13) * n, r.uniform(.09, .20) * m; w = r.uniform(-.8, .8); keep &= ((I - a) / ra) ** 2 + ((J - b + w * (I - a) * m / n) / rb) ** 2 > 1 + .35 * np.sin(I * 1.7 + J * 2.3)
            edge = np.interp(np.arange(m - 1), np.linspace(0, m - 1, 13), r.uniform(.02, .62, 13) ** 1.3) + r.uniform(0, .03, m - 1); keep &= I < n * (1 - edge)[None]
        v = [tuple(p) for row in P for p in row]; f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1) if keep[i, j]]
        o = mesh(v, f, s.cloth, None, cols=[c for row in col for c in row]); s.objs.append(o)
        if TORN and holes:
            for j in range(1, m - 2, max(2, m // 9)):
                i = np.where(keep[:, j])[0]
                if len(i) and i[-1] < n - 3: a = Vector(P[i[-1] + 1][j]); s.objs.append(rod(a, a + Vector((rng.uniform(-.03, .03), rng.uniform(-.03, .03), -rng.uniform(.08, .22))), .007, mat(TEAM, .95), None))
        return o
    def dye(s, n, m, rim=(.05, .05, .10, 0.), wid=1., long=1., band=None):
        """Magenta with a golden border: left, right, lower end, upper end, in tiles; band: a thin golden line further in."""
        c = np.empty((n, m, 3)); c[:] = MAG; u, v = np.meshgrid(np.linspace(0, wid, m), np.linspace(0, long, n)); g = (u < rim[0]) | (u > wid - rim[1]) | (v > long - rim[2]) | (v < rim[3]); c[g] = GOLD
        if band: k = rim[0] + band; l = (abs(u - k) < .012) | (abs(u - wid + k) < .012) | (abs(v - long + rim[2] + band) < .012); c[l & ~g] = GOLD
        return c
    def rod_(s, a, b, r=.022, knob=True):
        s.objs.append(rod(a, b, r, s.gold, None))
        if knob: s.objs += [ball(r * 1.9, s.gold, None, tuple(p), seg=8) for p in (a, b)]
    def runner(s, a, b, w, hang=.3, lift=.03, rim=.055, folds=5, end='straight', spike=.22):
        """A long cloth over a roof from a to b (in plan), w broad; it lies on what is below and hangs down at the end, where the roof breaks off."""
        a, b = Vector((*a, 0)), Vector((*b, 0)); d = (b - a).normalized(); q = Vector((-d.y, d.x, 0)); L = (b - a).length; m = max(12, int(w / .022)); n = max(10, int(L / .022)); Z = np.array([[s.H(*(a + d * (L * i / (n - 1)) + q * (w * (j / (m - 1) - .5))).xy) for j in range(m)] for i in range(n)])
        med = np.median(Z, 1); Z = np.where(Z > med[:, None] + spike, med[:, None], Z); cut = n      # the eave: where the middle falls by more than a third of a tile at once
        for i in range(3, n):
            if med[i] < med[i - 3] - .33 and i > n * .25: cut = i - 2; break
        Z = Z[:cut]; k = 4; pad = np.pad(Z, k, mode='edge'); Z = np.array([[np.percentile(pad[i:i + 2 * k + 1, j:j + 2 * k + 1], 85) for j in range(m)] for i in range(len(Z))]); ker = np.ones(5) / 5
        Z = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 2, mode='edge'), ker, 'valid'), 0, Z); Z = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 2, mode='edge'), ker, 'valid'), 1, Z); P = []; n = len(Z); ph = rng.uniform(0, 6)
        for i in range(n):
            t = L * i / (max(2, int(L / .022)) - 1); f = .010 + .012 * i / n; P.append([a + d * t + q * (w * (j / (m - 1) - .5)) + Vector((0, 0, Z[i, j] + lift + f * math.sin(j / m * folds * 2 * math.pi + ph))) for j in range(m)])
        h = max(4, int(hang / .022))
        for i in range(1, h + 1):      # the part that hangs
            v = i / h; row = []
            for j in range(m): u = j / (m - 1); w_ = math.sin(u * folds * 2 * math.pi + ph); low = hang * v * ({'straight': 1, 'swallow': 1 - .38 * (1 - abs(2 * u - 1)), 'point': .55 + .45 * (1 - abs(2 * u - 1)), 'scallop': 1 - .16 * abs(math.cos(u * 4 * math.pi))}[end]); row.append(P[n - 1][j] + d * (.035 * min(1, v * 4) + .028 * w_ * v) + Vector((0, 0, -low)))
            P.append(row)
        s.sheet(P, s.dye(len(P), m, (rim, rim, rim * 1.6, 0), w, L * n / max(1, int(L / .022)) + hang, .05 if w > .35 else None))
        if hang > .15 and not TORN: s.fringe([p + Vector((0, 0, -.004)) for p in P[-1]])
    def fringe(s, edge, l=.05):
        v, f, c = [], [], []
        for k in range(0, len(edge) - 1, 2): a, b = edge[k], edge[k + 1]; i = len(v); v += [tuple(a), tuple(b), tuple((a + b) / 2 + Vector((0, 0, -l)))]; f.append((i, i + 1, i + 2)); c += [GOLD, GOLD, DARKGOLD]
        s.objs.append(mesh(v, f, s.cloth, None, cols=c))
    def banner(s, p, face, w, h, end='swallow', out=.05, folds=2.5, pole=True, sway=.05):
        """A long banner that hangs from a rod before a wall. face: 'y' looks to the left (-Y), 'x' to the right (+X). p: the middle of its rod."""
        d, q = (Vector((0, -1, 0)), Vector((1, 0, 0))) if face == 'y' else (Vector((1, 0, 0)), Vector((0, 1, 0))); p = Vector(p) + d * out; m, n = max(8, int(w / .02)), max(10, int(h / .022)); ph = rng.uniform(0, 6); P = []
        for i in range(n):
            v = i / (n - 1); row = []
            for j in range(m): u = j / (m - 1); low = h * v * (1 - .22 * (1 - abs(2 * u - 1)) if end == 'swallow' else .80 + .20 * (1 - abs(2 * u - 1)) if end == 'point' else 1); row.append(p + q * (w * (u - .5) * (1 - .05 * math.sin(v * 3))) + d * (.020 * math.sin(u * folds * 2 * math.pi + ph) * (.3 + v) + sway * math.sin(v * 2.4) * .6) + Vector((0, 0, -low)))
            P.append(row)
        s.sheet(P, s.dye(n, m, (.035, .035, .07, .02), w, h))
        if pole: s.rod_(p - q * (w / 2 + .05), p + q * (w / 2 + .05), .018)
    def awning(s, c, face, w, depth, z, drop=.35, poles=True, val=.16, bays=4, stripes=0, foot=None):
        """A deep awning: fastened at the wall at height z, its front edge on poles. c: the middle of the wall side in plan."""
        d, q = (Vector((0, -1, 0)), Vector((1, 0, 0))) if face == 'y' else (Vector((1, 0, 0)), Vector((0, 1, 0))); c = Vector((*c, z)); m, n = max(20, int(w / .025)), max(10, int(depth / .025)); P = []; C = []
        for i in range(n):
            v = i / (n - 1); P.append([c + q * (w * (j / (m - 1) - .5)) + d * (depth * v) + Vector((0, 0, -drop * v - .07 * math.sin(math.pi * v) - .055 * v * abs(math.sin(j / (m - 1) * bays * math.pi)))) for j in range(m)])
        k = max(4, int(val / .02))
        for i in range(1, k + 1): P.append([P[n - 1][j] + d * .012 + Vector((0, 0, -val * i / k * (.45 + .55 * abs(math.sin(j / (m - 1) * bays * 2 * math.pi))))) for j in range(m)])
        C = s.dye(len(P), m, (.05, .05, .045, .03), w, depth + val); C[n - 2:n + 1] = GOLD
        if stripes: u = np.linspace(0, stripes, m); C[:, (u % 1 < .16)] = np.array(lin('#f3e3bd'))
        s.sheet(P, C)
        if poles:
            for t in np.linspace(-.5, .5, bays // 2 + 1 if bays > 2 else 2):
                e = c + q * (w - .06) * t + d * depth + Vector((0, 0, -drop)); g = foot if foot is not None else s.H(*(e + d * .0).xy); g = min(g, e.z - .3); s.objs.append(rod(Vector((e.x, e.y, g)), e + Vector((0, 0, .05)), .026, mat('#7a4a28', .8), None)); s.objs.append(ball(.045, s.gold, None, (e.x, e.y, e.z + .08), seg=8))
    def garland(s, a, b, n, size=.15, sag=.18):
        """Small pennants on a cord."""
        a, b = Vector(a), Vector(b); at = lambda t: a.lerp(b, t) + Vector((0, 0, -4 * sag * t * (1 - t))); pts = [at(t / 24) for t in range(25)]; s.objs.append(tube(pts, .010, mat('#c99a3c', .8), None, seg=5)); L = b - a; L.z = 0; q = L.normalized()
        for k in range(n):
            if TORN and rng.rand() < .4: continue
            p = at((k + .5) / n); w = size * .42; tip = p + Vector((0, 0, -size)) + Vector((q.y, -q.x, 0)) * (.03 * math.sin(k * 2.1)); g = GOLD if k % 3 == 2 else MAG; s.objs.append(mesh([tuple(p - q * w), tuple(p + q * w), tuple(tip)], [(0, 1, 2)], s.cloth, None, cols=[g] * 3))


def layer(things):
    t = things[NAME]; pa.rnd.seed(t.get('seed', 4)); n = t.get('size', 1); W = int(n * 64 + t.get('side', 90)); W += W % 2; up, down = t.get('up', 150), n * 16 + 40; H = int(up + down); H += H % 2; AX, AY = W // 2 - 14, int(up); W, H, AX, AY = fit(W, H, AX, AY)
    g = scene(W, H, AX, AY); s = bpy.context.scene; s.cycles.samples = 12; s.render.threads_mode = 'FIXED'; s.render.threads = 1; t['fn'](); bpy.context.view_layer.update(); was = [o for o in s.objects if o.type == 'MESH' and o is not g]; ground = g
    ground.hide_render = True; ground.hide_viewport = True; C = Cloths()
    if MAP:
        h = n / 2; print('heights of', NAME, 'x to the right, y upwards'); xs = np.arange(-h, h + .01, .25); print('       ' + ' '.join('%5.2f' % x for x in xs))
        for y in np.arange(h, -h - .01, -.25): print('%5.2f  ' % y + ' '.join('%5.2f' % C.H(x, y) for x in xs))
        sys.stdout.flush(); os._exit(0)
    import cloths_plan; cloths_plan.PLAN[NAME](C); new = C.objs; bpy.context.view_layer.update(); red = lambda x: x.reshape(H, SS, W, SS, -1).mean((1, 3))
    P = np.array([tuple(o.matrix_world @ Vector(c)) for o in new for c in o.bound_box]); px, py = AX + (P[:, 0] + P[:, 1]) * 64, AY + (P[:, 0] - P[:, 1]) * 32 - P[:, 2] * 78.4      # only the part of the frame with cloths and their shadow
    x0, x1, y0, y1 = max(0, int(px.min()) - 14), min(W, int(px.max()) + 50), max(0, int(py.min()) - 14), min(H, int(py.max()) + 50); s.render.use_border, s.render.use_crop_to_border = True, False; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H
    for o in new: o.hide_render = True
    a0 = shot(W, H)
    for o in new: o.hide_render = False; o.visible_camera = False
    a1 = shot(W, H); lum = lambda a: red(a[..., :3] * (a[..., 3:] / 255)).mean(-1); L0, L1 = lum(a0), lum(a1); body = red(a0[..., 3:] / 255)[..., 0]; sh = np.clip(1 - (L1 + 3) / (L0 + 3), 0, 1) * (body > .5)
    for o in new: o.visible_camera = True
    for o in was: o.is_holdout = True
    a = deepen(shot(W, H), W, H); so = a[..., 3:] / 255; cov = red(so); rgb = red(a[..., :3] * so) / np.maximum(cov, 1e-4)
    np.savez_compressed(os.path.join(OUT_, NAME + ('_torn' if TORN else '') + '.npz'), rgb=rgb, cov=cov[..., 0], sh=sh, body=body, base=red(a0[..., :3]), at=np.array([AX, AY]), part=np.array([x0, x1, y0, y1])); print('done', NAME); sys.stdout.flush()
    if os.path.exists(TMP): os.remove(TMP)
    os._exit(0)


def slab(x0, x1, y0, y1, z0, z1, m):
    mesh([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, None)
def yard():
    """The siege yard's own model was not kept: only its roof, measured from the picture, to lay the cloths on. The great beam stands before it at x < -.2; keep the cloths clear of it."""
    m = mat('#cdbb9c', .9); a = age or 'a1'
    if a == 'a4':
        X0, X1, Y0, Y1 = -1.7, 1.8, .30, 1.82; i = .28; o = [(X0, Y0, 1.73), (X1, Y0, 1.73), (X1, Y1, 1.73), (X0, Y1, 1.73), (X0 + i, Y0 + i, 1.79), (X1 - i, Y0 + i, 1.79), (X1 - i, Y1 - .05, 1.79), (X0 + i, Y1 - .05, 1.79)]
        mesh(o, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], m, None, smooth=False); slab(X0 + i, X1 - i, Y0 + i, Y0 + i + .08, 1.78, 1.89, m); slab(X1 - i - .08, X1 - i, Y0 + i, Y1 - .1, 1.78, 1.89, m)
        for x in (-1.45, -.45, .55, 1.5): slab(x - .07, x + .07, .52, .66, 0, 1.74, m)
        slab(1.43, 1.57, 1.55, 1.69, 0, 1.74, m)
    else:      # hipped roofs: left, right, front, back and height of the eave; left and right end and height of the ridge
        X0, X1, Y0, Y1, z, r0, r1, h = {'a1': (-1.88, 2.08, .35, 1.8, 1.66, -1.29, 1.23, 2.42), 'a2': (-1.89, 1.86, .30, 1.92, 1.64, -1.03, 1.0, 2.48), 'a3': (-1.69, 1.78, .30, 1.81, 1.74, -1.02, 1.16, 2.49)}[a]; yr = (Y0 + Y1) / 2; o = [(X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z), (r0, yr, h), (r1, yr, h)]
        mesh(o, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)], m, None, smooth=False)
        for x in (-1.45, -.45, .55, 1.5): slab(x - .07, x + .07, .52, .66, 0, z, m)
    slab(-2, 2, -2, 2, -.02, .04, m)


kit.run = layer
if __name__ == '__main__' and base == 'siegeyard': layer({NAME: dict(fn=yard, size=4, up=300, side=190)})
if __name__ == '__main__': runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), file + '.py'), run_name='__main__')
