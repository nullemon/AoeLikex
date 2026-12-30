"""Holes that a cannon ball or a thrown stone leaves in a wall or a gate. Each is cut into the very model of that wall, so that its joints meet those of the picture in the game;
only what differs from the whole wall is kept.

    python3 holes.py <outdir> <wall|wall_a2|...|gate_x_a4|...>      writes <outdir>/hole_<name>.png/.json (frames: side, place, how large)

walls: side L (the face on the left, towards -Y) and R (towards +X), two places, two sizes. gates: left tower, right tower, the leaves in the middle; two sizes."""
import sys, os
REPO = os.environ.get('REPO', '/home/user/AoeLikex'); sys.path.insert(0, os.path.join(REPO, 'tools', 'blender'))
from kit import *
from core import OUT, WHAT, TMP
import core as pa, walls as WL, age2 as T2, age3 as T3, age4_war as T4, basalt_gate as T5
from ruin import islands
import bmesh
from mathutils import Matrix
from scipy import ndimage as nd
BAS = T5.STONE
def wall5(m): g, WL.GRAN = WL.GRAN, BAS; b = WL.mat; WL.mat = lambda c, *a, **k: b(T5.PIT if c == '#5e574e' else c, *a, **k); WL.wall3(m); WL.GRAN, WL.mat = g, b
W = {'wall': (WL.wall1, .62, .80), 'wall_a2': (lambda m: T2.wall(), .44, .52), 'wall_a3': (WL.wall3, .62, .80), 'wall_a4': (T4.wall4, .62, .74), 'wall_a5': (wall5, .62, .80)}
G = {'': WL.gate1, '_a2': WL.gate2, '_a3': WL.gate3, '_a4': T4.gate4, '_a5': T5.gate5}
# broken stone: outside and heart
STUFF = {'': ('#8a5f3a', '#5a3f28', '#a5803e'), '_a2': ('#9a5a40', '#6d3f2e', '#a5664a'), '_a3': ('#9d9080', '#6e6458', '#b3a794'), '_a4': ('#a9573f', '#6b3626', '#b86a50'), '_a5': ('#5c5a58', '#33312f', '#6a6764')}
age = '_a' + WHAT[-1] if WHAT[-3:-1] == '_a' else ''; GATE = WHAT.startswith('gate'); YY = WHAT.startswith('gate_y'); g = np.random.default_rng(5)


def objs(): return [o for o in bpy.data.objects if o.type == 'MESH' and not o.is_shadow_catcher and not o.hide_render and len(o.data.vertices)]


def model(side):
    if GATE:
        pa.rnd.seed(4); f = lambda: G[age](False); (WL.mirrored(f) if YY else f)(); return
    fn = W[WHAT][0]
    for k in (-1, 1, 0):
        old = set(bpy.data.objects); m = 3 if side == 'L' else 12; pa.rnd.seed(4 if WHAT == 'wall_a2' else 40 + m); fn(m); e = bpy.data.objects.new('t', None); bpy.context.scene.collection.objects.link(e)
        for o in [o for o in bpy.data.objects if o not in old and o is not e and o.parent is None]: o.parent = e
        e.location = (k, 0, 0) if side == 'L' else (0, -k, 0)


class Hole:
    def __init__(s, c, n, r, seed, flat=.86):
        s.c, s.n, s.r, s.k, s.seed = np.array(c, float), np.array(n, float), r, flat, seed; s.u = np.cross([0, 0, 1.], s.n); q = np.random.default_rng(seed); s.ph, s.am = q.uniform(0, 6.28, 4), q.uniform(.5, 1, 4)
    def rag(s, a): return 1 + .13 * s.am[0] * np.sin(2 * a + s.ph[0]) + .10 * s.am[1] * np.sin(3 * a + s.ph[1]) + .07 * s.am[2] * np.sin(5 * a + s.ph[2])
    def d(s, p): q = np.asarray(p) - s.c; a, b = q @ s.u, q[..., 2] / s.k; return np.hypot(a, b) / (s.r * s.rag(np.arctan2(b, a)))
    def at(s, a, q, o=0.): return s.c + s.u * math.cos(a) * q * s.r * s.rag(a) + np.array([0, 0, 1]) * math.sin(a) * q * s.r * s.rag(a) * s.k + s.n * o


def surface(p, n):
    ok, q, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector(np.asarray(p) + np.asarray(n) * .5), Vector(-np.asarray(n)), distance=1.); return np.array(q) if ok else None


def lump(p, size, col, k=1., rot=None):
    m = mat('#ffffff', .95, vcol=True, noise=.3, scale=14, bump=.4); c = [v * k for v in lin(col)]; x = [s / 2 for s in size]; v = [(a * x[0] * g.uniform(.7, 1), b * x[1] * g.uniform(.7, 1), d * x[2] * g.uniform(.7, 1)) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; return mesh(v, f, m, None, tuple(p), tuple(rot if rot is not None else g.uniform(0, 360, 3)), cols=[c] * 8, smooth=False)


def breach(h, wood):
    """Stones out, their neighbours loosened, the heart hollowed out, cracks along the face."""
    out, heart, pale = STUFF[age]; bpy.context.view_layer.update(); lines = []
    for k in range(0 if wood or age == '' else 5 if h.r > .3 else 4):
        a = k * 6.283 / (5 if h.r > .3 else 4) + .5 + g.uniform(-.4, .4)
        p = h.at(a, .95); pt = [p]
        for i in range(g.integers(2, 5)): a += g.uniform(-.6, .6); pt.append(pt[-1] + (h.u * math.cos(a) + np.array([0, 0, .8]) * math.sin(a)) * g.uniform(.06, .12))
        s = [surface(q, h.n) for q in pt]; lines.append([q for q in s if q is not None])
    bore = []
    for o in objs():
        M = np.array(o.matrix_world); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); w = v @ M[:3, :3].T + M[:3, 3]
        if (h.d(w.mean(0)[None])[0] > 9 and len(w) < 60) : continue
        F = [tuple(f.vertices) for f in o.data.polygons]; lab = islands(len(w), F); n = lab.max() + 1; lo, hi = np.full((n, 3), 9e9), np.full((n, 3), -9e9); np.minimum.at(lo, lab, w); np.maximum.at(hi, lab, w); c, sz = (lo + hi) / 2, hi - lo
        dep = (c - h.c) @ h.n; d = h.d(c); far = np.abs(dep) < .22; big = (sz.max(1) > .55) & far | (sz.min(1) > .3); touch = ((lo < h.c + h.r * 1.2) & (hi > h.c - h.r * 1.2)).all(1); gone = np.zeros(n, bool); shift = {}
        for i in np.where(touch | (d < 1.6))[0]:
            if big[i]: bore.append(o) if o not in bore else 0; continue
            if not far[i]: continue
            if wood and sz[i].max() > .3: bore.append(o) if o not in bore else 0; continue
            if d[i] < 1.0: gone[i] = True
            elif d[i] < 1.55 and not wood: shift[i] = (1.6 - d[i]) / .6
        for i in np.where(gone)[0]:      # some leave a broken half behind
            if d[i] > .62 and g.random() < .6 and not wood: q = c[i] + (c[i] - h.c) * .10 - h.n * g.uniform(.0, .05); lump(q, np.maximum(sz[i] * .62, .03), out, g.uniform(.7, 1.05), g.uniform(-14, 14, 3))
        if shift or gone.any():
            for i, q in shift.items():
                k = lab == i; R_ = np.array(Euler(g.uniform(-.13, .13, 3) * q).to_matrix()); w[k] = (w[k] - c[i]) @ R_.T + c[i] - h.n * g.uniform(0, .035) * q + np.array([0, 0, -.008 * q])
            me = o.data.copy(); o.data = me; im = np.linalg.inv(M); me.vertices.foreach_set('co', (w @ im[:3, :3].T + im[:3, 3]).astype(np.float32).ravel())
            if gone.any():
                b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.where(gone[lab])[0]], context='VERTS'); b.to_mesh(me); b.free()
            me.update()
    # the hollow behind
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); c = bpy.context.active_object; V = np.array([v.co for v in c.data.vertices]); a = np.arctan2(V @ [0, 0, 1], V @ h.u); q = np.sqrt((V @ h.u) ** 2 + V[:, 2] ** 2); r = np.random.default_rng(h.seed + 3)
    jag = 1 + (r.uniform(-.22, .22, len(V)) if wood else r.uniform(-.07, .07, len(V))); kk = (h.r * h.rag(a) * (1.02 if not wood else .92) * jag)[:, None]; P = h.c + (np.outer(V @ h.u, h.u) + np.outer(V[:, 2] * h.k, [0, 0, 1])) * kk + np.outer(V @ h.n, h.n) * (.30 if not wood else .22)
    c.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); c.data.update(); c.hide_render = True
    for o in bore:
        m = o.modifiers.new('h', 'BOOLEAN'); m.operation, m.object, m.solver = 'DIFFERENCE', c, 'EXACT'
        try: m.use_self = True
        except Exception: pass
    if wood or age == '':      # splinters round it, darkness behind
        for k in range(26):
            a = g.uniform(0, 6.283); vert = 1 if math.sin(a) > 0 else -1; p = h.at(a, 1.0, g.uniform(-.05, .02)); L = g.uniform(.05, .13) * (.4 + abs(math.sin(a))); rod(p + np.array([0, 0, .05 * vert]), p + np.array([g.uniform(-.02, .02), 0, -L * vert]) + h.n * g.uniform(-.02, .05), g.uniform(.012, .024), mat(g.choice(['#d9b27a', '#b98a55', '#e6c68c'] if age != '' else ['#d9bc7c', '#c2a05a', '#ecd59a']), .9), None, r2=.002, seg=5)
        b = lump(h.c - h.n * (.30 if wood else .42), (.02 + abs(h.n[0]) * .0 + h.r * (2.6 if wood else 2.1) * abs(h.u[0]), .02 + h.r * (2.6 if wood else 2.1) * abs(h.u[1]), h.r * (2.4 if wood else 1.7)), '#2a1d12', .6, (0, 0, 0))
    if not wood:
        for k in range(26):
            a, q = g.uniform(0, 6.283), g.uniform(.2, 1) ** .6; lump(h.at(a, q * .98, -.10 - .17 * math.sqrt(max(0, 1 - q * q)) - g.uniform(0, .03)), g.uniform(.05, .11, 3), heart, g.uniform(.45, 1.0))
        # its thickness: the stones cut through on the lower and the right side, where the sun reaches them, and a darker row behind those
        for dep, q, k0, z in ((-.13, .84, .62, .085), (-.045, .97, 1.22, .06)):
            a = -2.75
            while a < .75:
                t = g.uniform(.30, .46) * (.30 / h.r) ** .5; w = h.r * t * .92; p = h.at(a + t / 2, q * g.uniform(.96, 1.04), dep - g.uniform(0, .02)); lit = 1 if a + t / 2 < -.2 else .92
                m = np.array([h.u * -math.sin(a + t / 2) + np.array([0, 0, math.cos(a + t / 2)]), -h.n, h.u * -math.cos(a + t / 2) + np.array([0, 0, -math.sin(a + t / 2)])]).T; e = Matrix(m.tolist()).to_euler()
                lump(p, (w, g.uniform(.09, .12), z * g.uniform(.8, 1.25)), pale if dep > -.1 else out, k0 * (.74 if age == '_a5' else 1) * lit * g.uniform(.88, 1.1), [math.degrees(v) for v in e]); a += t
        for k in range(5): a = -g.uniform(.5, 2.64); lump(h.at(a, g.uniform(.72, .95), -.07), g.uniform(.05, .10, 3), pale, g.uniform(.7, 1.))      # what lies in its lower lip
    dark = mat('#5a4c40' if age != '_a5' else '#1f1c1a', 1)
    for L in lines:
        for i, (p, q) in enumerate(zip(L, L[1:])): rod(p + h.n * .001, q + h.n * .001, .0036 * (1 - i / len(L)) + .0016, dark, None, seg=5)


def places():
    """name -> (centre on the face, outward, wood)"""
    if GATE:
        T = lambda p: (-p[1], -p[0], p[2]) if YY else p; n = (1., 0, 0) if YY else (0, -1., 0); z = {'': .55, '_a2': .62, '_a3': .86, '_a4': .78, '_a5': .74}[age]; X = 1.46 if age == '_a5' else 1.5
        return {'0': (T((-X, -.5, z)), n, False), '1': (T((X, -.5, z + .06)), n, False), '2': (T((.10, -.2, .92)), n, True)}
    a, b = W[WHAT][1:]; return {**{'L%d' % i: ((u, -.45, z), (0, -1., 0), False) for i, (u, z) in enumerate(((-.17, a), (.17, b)))}, **{'R%d' % i: ((.45, u, z), (1., 0, 0), False) for i, (u, z) in enumerate(((-.17, a), (.17, b)))}}


def depth(b, k):
    """No ink in the hole: what the light hardly reaches is a dark warm brown-grey, never black."""
    L = b @ np.array([.3, .59, .11]); low = np.clip(1 - L / 95, 0, 1)[..., None]; warm = np.array([44., 36., 29.]) if age != '_a5' else np.array([38., 34., 31.])
    return np.where(k[..., None], b * (1 - low * .55) + warm * low ** .7, b)


def picture():
    """Only what the breach changes; colours as in the sprites."""
    if GATE: w, h, ax, ay = fit(236, 190, 118, 150)
    else: w, h, ax, ay = fit(100, 120, 50, 92)
    fr = {}
    for name, (c, n, wood) in places().items():
        if os.environ.get('ONLY') and name not in os.environ['ONLY'].split(','): continue
        for size, r in enumerate((.25, .37) if not GATE or not wood else (.24, .36)):
            global g; g = np.random.default_rng(hash(name) % 7 + 5 if False else sum(map(ord, name)) + size); gr = scene(w, h, ax, ay); s = bpy.context.scene; s.cycles.samples = 14; s.render.threads_mode = 'FIXED'; s.render.threads = 1; gr.hide_render = True; model(name[0]); bpy.context.view_layer.update()
            p = surface(c, n); c_ = p if p is not None else np.array(c); H = Hole(c_, n, r, sum(map(ord, name)), .80 if not wood else 1.1)
            x, y = ax + (np.array(c_) @ [.7071, .7071, 0]) * PPU, ay - (np.array(c_) @ [-.35355, .35355, .86603]) * PPU; bd = 62; X0, X1, Y0, Y1 = max(0, x - bd), min(w, x + bd), max(0, y - bd), min(h, y + bd)
            s.render.use_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = X0 / w, X1 / w, 1 - Y1 / h, 1 - Y0 / h
            shots = []
            for t in (0, 1):
                if t: breach(H, wood); bpy.context.view_layer.update()
                a = deepen(shot(w, h), w, h); so = a[..., 3:] / 255; red = lambda q: q.reshape(h, SS, w, SS, -1).mean((1, 3)); cov = red(so); rgb = red(a[..., :3] * so) / np.maximum(cov, 1e-4); rgb, k = crisp(rgb, cov[..., 0]); shots.append((rgb, k))
            (a, ka), (b, kb) = shots; df = np.abs(a - b).max(-1); yy, xx = np.mgrid[0:h, 0:w]; near = np.hypot(xx - x, yy - y) < bd - 4
            k = (df > 26) & near & kb & (ka | (not GATE)); k = nd.binary_closing(k, iterations=2) & kb & near & (ka | (not GATE)); k = nd.binary_fill_holes(k) & kb; lab, m = nd.label(k, np.ones((3, 3))); big = np.bincount(lab.ravel()); big[0] = 0; k = (big >= 14)[lab]
            b = depth(b, k)
            fr[f'{name}{size}'] = (b, k); print(WHAT, name, size, int(k.sum()), flush=True)
    pal = palette_of(list(fr.values()), 56); x = 0; pos = {}; ims = []
    for n_, (b, k) in fr.items(): im = sprite(b, k, 0 * k, pal); q = im.getchannel('A').getbbox() or (0, 0, 1, 1); im = im.crop(q); pos[n_] = [x, 0, im.width, im.height, ax - q[0], ay - q[1]]; ims.append(im); x += im.width + 1
    a = Image.new('RGBA', (x, max(i.height for i in ims))); [a.paste(i, (p[0], 0)) for i, p in zip(ims, pos.values())]; a.save(os.path.join(OUT, 'hole_%s.png' % WHAT)); json.dump(pos, open(os.path.join(OUT, 'hole_%s.json' % WHAT), 'w'))
    # on the wall as it stands in the game
    m = json.load(open(os.path.join(SPR, 'manifest.json')))['buildings'][WHAT]; S_ = Image.open(os.path.join(SPR, m['file'])).convert('RGBA'); v = Image.new('RGBA', (len(ims) * w, h), (98, 128, 58, 255))
    for i, (n_, p) in enumerate(pos.items()):
        f = m['frames'][3 if n_[0] == 'L' else 12] if 'frames' in m else [0, 0, m['w'], m['h'], m['ax'], m['ay']]; t = S_.crop((f[0], f[1], f[0] + f[2], f[1] + f[3]))
        for k in ((-1, 0, 1) if not GATE else (0,)): v.alpha_composite(t.crop((0, 0, t.width, min(t.height, h - 0))), (i * w + ax - f[4] + int(k * 64), max(0, ay - f[5] + int(k * 32 * (1 if n_[0] == 'L' else -1)))), (0, max(0, f[5] - ay - int(k * 32 * (1 if n_[0] == 'L' else -1))))) if 0 <= i * w + ax - f[4] + int(k * 64) else 0
        v.alpha_composite(ims[i], (i * w + ax - p[4], ay - p[5]))
    colours(v).resize((v.width * 2, v.height * 2), 0).convert('RGB').save(os.path.join(OUT, 'hole_%s_view.png' % WHAT)); [os.remove(q) for q in (TMP, TMP[:-3] + 'exr') if os.path.exists(q)]


picture()
