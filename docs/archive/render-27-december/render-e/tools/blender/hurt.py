"""How a building suffers. From the finished model itself, by general rules, two states before it falls (ruin.py tells the fall):
battered (under two thirds of its health): a corner of the eaves bitten off, a patch of roof stripped to the battens, a merlon or two
gone, cracks, soot above a window, a torn banner, what fell lying at the foot; broken (under a third): the corner of the wall down
in a heap, a real hole in the roof with charred rafters across it, more soot, more rags. The second is always the first grown worse.

    python3 tools/blender/hurt.py <outdir> <name>       writes <name>_hurt.png, .json and an enlarged <name>_hurt_view.png  (STATE=2: only that one)
    python3 tools/blender/hurt.py <outdir> <name>_fall  the fall, beginning where "broken" left off (manifest group "falls")
    python3 tools/blender/kit.py <outdir> install       copies them into the game: manifest group "hurts"

Names: every building of every age; wall, wall_a2 ... give both states for each way the neighbours can stand; gate_x ... has shut and open
leaves on one sheet; farm has trampled, burnt and ruined. Frames: battered, broken (then the same with open gates).
To store little, a pixel that is the same as in the whole picture is not stored: its place is marked (alpha 2) and js/sprites.js fills it in.
"fires" in the manifest: for each frame, where flames belong, in map pixels from the foot of the building.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
FALLS = sys.argv[2].endswith('_fall')
if FALLS: sys.argv[2] = sys.argv[2][:-5]
import importlib
from kit import *
from core import OUT, WHAT, SPR, TMP
import core as pa, rise as Q, ruin
from ruin import islands
import bld_hall as H
from scipy.spatial import cKDTree

THINGS = dict(Q.THINGS); SHEETS = {**{k: (v[0], v[1]) for k, v in Q.W.SHEETS.items()}, 'wall_a2': (lambda m: Q.T2.wall(), 94)}
AGEN = 4 if WHAT.startswith('malik') else int(WHAT[-1]) if WHAT[-3:-1] == '_a' else 1
for n_ in ('age4', 'age4_war') if AGEN == 4 else ('basalt_gate',) if AGEN == 5 else ():      # the fourth age and the basalt forts (_a5) are made elsewhere
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n_ + '.py')):
        m_ = importlib.import_module(n_); THINGS.update(m_.THINGS); SHEETS.update(getattr(m_, 'SHEETS', {}))
        if hasattr(m_, 'wall4'): SHEETS['wall_a4'] = (m_.wall4, 94)
        if n_ != 'age4' and WHAT in m_.THINGS:          render_layers = m_.calm(render_layers)          # age4.calm works on a finished file; the shadow is calmed below for those
        if hasattr(m_, 'beside') and WHAT.startswith('gate_y'): render_layers = m_.beside(render_layers)
if WHAT == 'lookout_a4': render_layers = importlib.import_module('age4_war').calm(render_layers)      # the watchtower of red stone (lookout.py)
if WHAT.startswith('malik'): THINGS.update(importlib.import_module('fortworks').THINGS)      # the great gun on its bastion
Q.AGEN = min(AGEN, 3)
RAWS = {1: Q.MUDB, 2: Q.FIREDB, 3: Q.STONEB, 4: ['#a9573f', '#b5644a', '#9c4c38', '#c07355', '#d9cfc0'], 5: ['#4d4a47', '#45423f', '#55514c', '#3b3937']}
WOOD = WHAT.split('_a')[0] in ('gate_x', 'gate_y', 'tower', 'wall', 'elephantpen', 'siegeyard', 'storehouse', 'range', 'stable') and AGEN == 1      # built of poles and planks: no bricks to fall
DUST = {1: '#8a6a45', 2: '#84503a', 3: '#8d7c66', 4: '#935943', 5: '#6b6258'}
N = 24
LAT = np.random.default_rng(11).random((N, N, N))


def noise(p, f=1.):
    """Smooth noise in space, 0 to 1."""
    p = np.asarray(p, float) * f; i = np.floor(p).astype(int); t = p - i; t = t * t * (3 - 2 * t); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out + LAT[(i[:, 0] + a) % N, (i[:, 1] + b) % N, (i[:, 2] + c) % N] * np.where(a, t[:, 0], 1 - t[:, 0]) * np.where(b, t[:, 1], 1 - t[:, 1]) * np.where(c, t[:, 2], 1 - t[:, 2])
    return out


# ------------------------------------------------------------------ the model as pieces
def refine(v, T, cols, s):
    """Triangles cut smaller until no side is longer than s; neighbours stay joined. Returns also which old triangle each new one comes from."""
    org = np.arange(len(T))
    for _ in range(9):
        e = np.sort(np.stack([T, np.roll(T, -1, 1)], -1), -1).reshape(-1, 2); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(-1); far = np.linalg.norm(v[u[:, 0]] - v[u[:, 1]], axis=1) > s
        if not far.any(): break
        mid = np.full(len(u), -1); mid[far] = len(v) + np.arange(far.sum()); w = u[far]; v = np.concatenate([v, (v[w[:, 0]] + v[w[:, 1]]) / 2])
        if cols is not None: cols = np.concatenate([cols, (cols[w[:, 0]] + cols[w[:, 1]]) / 2])
        m = mid[inv].reshape(-1, 3); k = (m >= 0).sum(1); a, b, c = T.T; ab, bc, ca = m.T; out, src = [], []
        def put(sel, *tri):
            for t in tri: out.append(np.stack([x[sel] for x in t], 1)); src.append(org[sel])
        put(k == 0, (a, b, c)); put(k == 3, (a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))
        for (p, q, r), (pq, qr, rp) in (((a, b, c), (ab, bc, ca)), ((b, c, a), (bc, ca, ab)), ((c, a, b), (ca, ab, bc))):
            put((k == 1) & (pq >= 0), (p, pq, r), (pq, q, r)); put((k == 2) & (rp < 0), (pq, q, qr), (p, pq, qr), (p, qr, r))
        T, org = np.concatenate(out), np.concatenate(src)
    return v, T, cols, org


class Thing:
    """One object of the scene with its loose pieces."""
    def __init__(s, o, col):
        me = o.data; s.o = o; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); s.M = np.array(o.matrix_world); s.v = v.reshape(-1, 3) @ s.M[:3, :3].T + s.M[:3, 3]; s.F = [tuple(f.vertices) for f in me.polygons]
        s.mi = np.array([f.material_index for f in me.polygons], int); s.sm = np.array([f.use_smooth for f in me.polygons], bool); s.cols = None; s.col = col; s.mats = [m for m in me.materials]
        if me.color_attributes: c = np.empty(len(s.v) * 4, np.float32); me.color_attributes[0].data.foreach_get('color', c); s.cols = c.reshape(-1, 4)
        s.lab = islands(len(s.v), s.F); s.box(); w = Q.TAG.get(o.name, ''); k = len(s.lo); first = np.zeros(k, int); first[s.lab[::-1]] = np.arange(len(s.v))[::-1]; s.tag = [w[first[i]] if isinstance(w, list) else w for i in range(k)]; n = np.bincount(s.lab, minlength=k)
        s.cl = np.array([kind(set(t.split()), s.lo[i], s.hi[i], col, n[i]) for i, t in enumerate(s.tag)]); s.soot = np.zeros(len(s.v)); s.touched = False; s.seen = (s.F, s.lab); s.gone = np.zeros(k, bool); s.team = col[:1] == '#' and bool(team_of(np.array([[int(col[i:i + 2], 16) for i in (1, 3, 5)]], float))[0])

    def box(s):
        k = s.lab.max() + 1; s.lo, s.hi = np.full((k, 3), 9e9), np.full((k, 3), -9e9); np.minimum.at(s.lo, s.lab, s.v); np.maximum.at(s.hi, s.lab, s.v)

    def cut_small(s, isl, step):
        """Cut the faces of these pieces smaller."""
        f0 = s.lab[[f[0] for f in s.F]]; pick = isl[f0]
        if not pick.any() or 'rest' in s.o.data.attributes: return          # an animal's hide would lose its wrinkles
        T, src = [], []
        for i in np.where(pick)[0]:
            f = s.F[i]
            for q in range(1, len(f) - 1): T.append((f[0], f[q], f[q + 1])); src.append(i)
        n0 = len(s.v); v, T, cols, org = refine(s.v, np.array(T), s.cols, step); src = np.array(src)[org]; keep = np.where(~pick)[0]
        s.F = [s.F[i] for i in keep] + [tuple(t) for t in T.tolist()]; s.mi = np.concatenate([s.mi[keep], s.mi[src]]); s.sm = np.concatenate([s.sm[keep], s.sm[src]]); lab = np.empty(len(v), int); lab[:n0] = s.lab; lab[T.ravel()] = np.repeat(f0[src], 3)
        s.v, s.cols, s.lab = v, cols, lab; s.soot = np.concatenate([s.soot, np.zeros(len(v) - n0)]); s.touched = True

    def centres(s): return np.array([s.v[list(f)].mean(0) for f in s.F]).reshape(-1, 3), s.lab[[f[0] for f in s.F]] if s.F else np.zeros(0, int)
    def keep_faces(s, k):
        if not k.all(): i = np.where(k)[0]; s.F = [s.F[a] for a in i]; s.mi, s.sm = s.mi[i], s.sm[i]; s.touched = True

    def write(s):
        """Back into the scene, with the soot as a colour layer the materials know."""
        s.seen = (s.F, s.lab)
        if not s.F: s.o.hide_render = True; s.o.data = bpy.data.meshes.new('h'); return
        if s.touched:
            u = np.unique(np.concatenate([np.array(f) for f in s.F])); new = np.full(len(s.v), -1); new[u] = np.arange(len(u)); me = bpy.data.meshes.new('h'); im = np.linalg.inv(s.M); lv = s.v[u] @ im[:3, :3].T + im[:3, 3]
            me.from_pydata([tuple(p) for p in lv], [], [tuple(new[list(f)].tolist()) for f in s.F]); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set('use_smooth', s.sm.tolist()); me.polygons.foreach_set('material_index', s.mi.tolist())
            if s.cols is not None: ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', s.cols[u].astype(np.float32).ravel())
        elif s.soot.any(): me, u = s.o.data.copy(), slice(None)
        else: return
        if s.soot.any(): a = me.attributes.new('soot', 'FLOAT', 'POINT'); a.data.foreach_set('value', s.soot[u].astype(np.float32))
        me.update(); s.o.data = me


def kind(t, lo, hi, col, n):
    """Sort of piece: roof, core (the dark block inside a wall), body, late (household things) and so on."""
    return Q.Parts.kind(None, t, lo, hi, col, n)


def sooty(age=1):
    """Teach every material to turn black where the layer "soot" says so. Team cloth stays the player's colour."""
    for key, m in pa.MATS.items():
        if key[0][:1] != '#': continue           # animals
        nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); i = b.inputs['Base Color']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'soot'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        A, B = [q for q in mx.inputs if q.type == 'RGBA'][:2]; c = key[0]; rgb = np.array([[int(c[k:k + 2], 16) for k in (1, 3, 5)]], float); B.default_value = (*lin('#4d024d' if team_of(rgb)[0] else '#17110d'), 1)
        if i.links: nt.links.new(i.links[0].from_socket, A)
        else: A.default_value = i.default_value
        nt.links.new(a.outputs['Fac'], mx.inputs[0]); nt.links.new([q for q in mx.outputs if q.type == 'RGBA'][0], i)
        ro = b.inputs['Roughness']          # burnt stone is dull: polished, it would mirror the sun as a white patch
        if not ro.links and ro.default_value < .9: v = nt.nodes.new('ShaderNodeMapRange'); v.inputs[3].default_value = ro.default_value; v.inputs[4].default_value = .95; nt.links.new(a.outputs['Fac'], v.inputs[0]); nt.links.new(v.outputs[0], ro)


# ------------------------------------------------------------------ where the damage is
RIGHT, UP, VIEW = np.array([.70711, .70711, 0]), np.array([-.35355, .35355, .86603]), np.array([-.61237, .61237, -.5])
WALLY, ROOFY = {'body', 'skin', 'core', 'dark'}, {'roof'}
# what the rules get wrong: box (x0, x1, y0, y1) the roofed part of the plot, corner (sign of x, sign of y), base (height the wall keeps there), r (reach), hole (x, y, z), size of the hole
SPEC = {'tower_a2': dict(r=.36), 'mill': dict(box=(-.3, .95, 0., .95)), 'mill_a2': dict(box=(-.95, .95, 0., .95)), 'mill_a3': dict(box=(-.95, .95, .1, .95)), 'mill_a4': dict(box=(-.95, .95, .1, .95)), 'vidya': dict(box=(-.3, 1.42, .5, 1.38)), 'vidya_a2': dict(box=(-1.42, 1.42, .5, 1.42)), 'vidya_a3': dict(box=(-1.4, 1.4, .5, 1.42)), 'vidya_a4': dict(box=(-1.4, 1.4, .5, 1.42)), 'market': dict(box=(-1.4, 1.2, .5, 1.35)), 'market_a2': dict(box=(-1.42, 1.42, .5, 1.42)), 'market_a3': dict(box=(-1.4, 1.4, .5, 1.42)), 'market_a4': dict(box=(-1.4, 1.4, .5, 1.42)), 'elephantpen': dict(box=(-1.3, 1.52, .35, 1.7)), 'elephantpen_a2': dict(box=(-1.2, 1.66, .23, 1.73)), 'elephantpen_a3': dict(box=(-1.2, 1.66, .25, 1.75)), 'elephantpen_a4': dict(box=(-1.2, 1.66, .25, 1.75)), 'range': dict(r=.28, box=(-1.45, .02, -.95, 1.15)), 'range_a3': dict(box=(-1.2, .55, .15, 1.2))}


def spec(k): return SPEC.get(WHAT.replace('_open', '').replace('gate_y', 'gate_x'), {}).get(k)


class Eye:
    """Looks at the whole model through the game's camera, before anything is broken."""
    def __init__(s, ts, W, H_, AX, AY, step=6):
        s.dg = bpy.context.evaluated_depsgraph_get(); s.sc = bpy.context.scene; s.by = {t.o.name: t for t in ts}; s.face = {}; P = []
        for j in range(0, H_, step):
            for i in range(0, W, step):
                h = s.look(RIGHT * ((i - AX) / PPU) + UP * ((AY - j) / PPU) - VIEW * 40, VIEW)
                if h: P.append(h)
        s.p = np.array([h[0] for h in P]); s.n = np.array([h[1] for h in P]); s.cl = np.array([h[2] for h in P]); s.name = np.array([h[3] for h in P]); s.isl = np.array([h[4] for h in P]); s.area = (step / PPU) ** 2; s.tops()

    def look(s, a, d):
        ok, p, n, f, o, _ = s.sc.ray_cast(s.dg, Vector(a), Vector(d))
        if not ok or o.name not in s.by: return None
        t = s.by[o.name]; i = t.seen[1][t.seen[0][f][0]]; n = np.array(n); return np.array(p), n if n @ np.asarray(d) < 0 else -n, t.cl[i], o.name, i

    def tops(s):
        """Height of the whole model over the plot, seen from above."""
        a = np.linspace(-3, 3, 61); s.high = np.zeros((61, 61))
        for i, x in enumerate(a):
            for j, y in enumerate(a): e = s.look((x, y, 9.), (0, 0, -1)); s.high[i, j] = e[0][2] if e else 0
    def top(s, x, y): return s.high[int(round((x + 3) * 10)), int(round((y + 3) * 10))]

    def near(s, p, off=.35):
        """The surface seen at the place where p appears."""
        return s.look(np.asarray(p) - VIEW * off, VIEW)


class Hole:
    """A ragged round piece missing from a surface, some way deep."""
    def __init__(s, p, n, r, squash=.8, seed=1., deep=.55):
        s.p, s.n, s.r, s.k, s.deep, s.seed = p, n / np.linalg.norm(n), r, squash, deep, seed; s.u = np.cross([0, 0, 1], s.n); s.u = s.u / max(1e-6, np.linalg.norm(s.u)) if abs(s.n[2]) < .98 else np.array([1., 0, 0]); s.w = np.cross(s.n, s.u)
    def dist(s, q):
        """Below 1: inside."""
        d = np.asarray(q) - s.p; a, b, c = d @ s.u, d @ s.w, d @ s.n; g = np.arctan2(b, a); rag = .82 + .5 * noise(np.stack([np.cos(g) * 1.6 + 5, np.sin(g) * 1.6 + 5, 0 * g + s.seed * 3.3], 1)) + .16 * np.sin(g * 9 + s.seed)
        return np.where((c < .45) & (c > -s.deep), np.hypot(a, b / s.k) / (s.r * rag * .95), 9)


class Breach:
    """A corner that has come down: nothing stands higher than H(x, y). In a town wall it is a gap in the middle."""
    def __init__(s, c, sg, base, r, steep=1.25, seed=1.): s.c, s.sg, s.base, s.r, s.steep, s.seed = np.array(c, float), sg, base, r, steep, seed
    def d(s, x, y): return np.maximum(0, np.hypot(s.c[0] - x, s.c[1] - y) - .10) if WHAT in SHEETS else np.hypot(np.maximum(0, (s.c[0] - x) * s.sg[0]), np.maximum(0, (s.c[1] - y) * s.sg[1]))
    def H(s, x, y):
        d = s.d(x, y); q = np.stack([x, y, 0 * x + s.seed], 1); cell = np.floor(np.stack([x / .15, y / .15, 0 * x], 1) + 40) * 1.; step = noise(cell * .71 + s.seed) * .30 - .12; edge = s.r * (.78 + .44 * noise(q, 3.1))
        return np.where(d < edge, s.base + d * s.steep * (.7 + .6 * noise(q, 2.3)) + step, 99)


def plan(ts, eye, h):
    """Where it is hit: the corner that gives way and the middle of the hole in the roof."""
    cores = [(t.lo[i], t.hi[i]) for t in ts for i in np.where(t.cl == 'core')[0] if not set(t.tag[i].split()) & (Q.ROOFT | Q.FRAMET)]; big = [c for c in cores if c[1][2] > .75 and c[0][2] < 1.5 and min((c[1] - c[0])[:2]) > .5]
    if big:
        base = big[int(np.argmax([np.prod((c[1] - c[0])[:2]) for c in big]))]; X0, X1, Y0, Y1 = base[0][0], base[1][0], base[0][1], base[1][1]; skins = [t.hi[i, 2] for t in ts for i in np.where((t.cl == 'skin') & (np.minimum(*(t.hi - t.lo)[:, :2].T) > .5))[0]]; zt = max([c[1][2] for c in big] + skins); z0 = min(c[0][2] for c in big)
        if WHAT.startswith('gate'): X0, X1, Y0, Y1 = min(c[0][0] for c in big), max(c[1][0] for c in big), min(c[0][1] for c in big), max(c[1][1] for c in big)
    else:
        r = [t for t in ts if (t.cl == 'roof').any()]; v = np.concatenate([t.v[(t.cl == 'roof')[t.lab]] for t in r]) if r else np.concatenate([t.v for t in ts])
        if spec('box'): b = spec('box'); v = v[(v[:, 0] > b[0]) & (v[:, 0] < b[1]) & (v[:, 1] > b[2]) & (v[:, 1] < b[3])]
        X0, Y0 = np.percentile(v[:, :2], 3, 0) + .16; X1, Y1 = np.percentile(v[:, :2], 97, 0) - .16; zt = np.percentile(v[:, 2], 4 if spec('box') else 8); z0 = 0.
    if spec('box'): X0, X1, Y0, Y1 = spec('box')
    sg = spec('corner') or (1, -1); at = spec('at') or (X1 if sg[0] > 0 else X0, Y1 if sg[1] > 0 else Y0); base = spec('base') or z0 + .42 * (zt - z0); reach = spec('r') or float(np.clip(.36 * min(X1 - X0, Y1 - Y0) + .12, .3, .8))
    if WHAT in SHEETS: g = random.Random(int(abs(ts[0].v[:9].sum()) * 1e3)); top = max(t.hi[:, 2].max() for t in ts); return dict(at=(g.uniform(-.08, .08), g.uniform(-.08, .08)), sg=sg, base=.24 * top, r=.40, zt=top * .74, z0=0., box=(-.5, .5, -.5, .5), hole=None, h=.40)
    roof = np.isin(eye.cl, list(ROOFY)) & (eye.n[:, 2] > .2); A = roof.sum() * eye.area; size = spec('size') or float(np.clip(.27 * math.sqrt(A), .2, .62)); hole = None
    if roof.sum() > 12:
        p = eye.p[roof]; tree = cKDTree(p); score = np.array([len(q) for q in tree.query_ball_point(p, size * 1.5)], float); d = np.hypot(np.maximum(0, (at[0] - p[:, 0]) * sg[0]), np.maximum(0, (at[1] - p[:, 1]) * sg[1])); score -= 1e3 * np.clip(reach + size * .8 - d, 0, 1) * (p[:, 2] > base)
        if spec('hole'): score = -np.linalg.norm(p - np.array(spec('hole')), axis=1)
        k = int(np.argmax(score)); n = eye.n[roof][np.linalg.norm(p - p[k], axis=1) < size * .8].mean(0); hole = (p[k], n / np.linalg.norm(n), size)
    print('PLAN', WHAT, 'corner', np.round(at, 2), 'base %.2f top %.2f reach %.2f' % (base, zt, reach), 'hole', None if hole is None else (hole[0].round(2), round(size, 2)))
    return dict(at=at, sg=sg, base=base, r=reach, zt=zt, z0=z0, box=(X0, X1, Y0, Y1), hole=hole, h=h)


# ------------------------------------------------------------------ the damage
def suffer(ts, eye, pl, k, rg):
    """k = 1 battered, 2 broken. Changes the scene; returns where it burns."""
    h = pl['h']; pieces = []; cols = []; lost = []; at, sg, box = np.array(pl['at']), pl['sg'], pl['box']; out = np.array(sg, float) / math.sqrt(2); hole = scar = br = None
    if pl['hole']:
        p, n, r = pl['hole']
        if k == 2: hole = Hole(p, n, r, seed=2); scar = Hole(p, n, r * 1.45, seed=3)
        else: scar = Hole(p, n, r * 1.2, seed=2)
    if not spec('whole'): br = Breach(at, sg, pl['base'], pl['r'], seed=2) if k == 2 else Breach(at, sg, max(pl['base'], pl['zt'] - .07), pl['r'] * .38, 1.6, seed=2)
    zi = max(pl['z0'] + .06, .1)           # the floor seen through hole and breach
    rafters = beams(eye, hole or scar, k) if pl['hole'] else []
    if br and k == 2 and pl['hole']:          # stumps of rafters round the gap over the corner
        e = eye.look((*(at - out * pl['r'] * .45), 9.), (0, 0, -1))
        if e and e[2] == 'roof' and e[1][2] > .25: beams(eye, Hole(e[0], e[1], pl['r'] * .75, 1., seed=4), 3, br)
    flown = set('peacock elephant horse nag'.split())
    for t in ts:
        ext = t.hi - t.lo; c = (t.hi + t.lo) / 2; big = ext.max(1) > .34; late = t.cl == 'late'; roof = np.isin(t.cl, ['roof', 'gable']); drop = np.zeros(len(c), bool); Hc = br.H(c[:, 0], c[:, 1]) if br else np.full(len(c), 99.); X0, X1, Y0, Y1 = box
        yard = np.maximum(np.maximum(X0 - c[:, 0], c[:, 0] - X1), np.maximum(Y0 - c[:, 1], c[:, 1] - Y1)) > .27; yard &= ~roof & (t.cl != 'skin') & (ext.max(1) < 1.4); Hc[yard] = 99.           # what stands before the house is not under the falling corner
        if k == 2 and WHAT.startswith(('stable', 'elephantpen')) and flown & set(' '.join(t.tag[:1]).split()): drop[:] = True         # the animals have been let go
        if not drop.any() and WHAT.startswith(('stable', 'elephantpen')) and flown & set(' '.join(t.tag[:1]).split()): continue          # a living animal is not cut like a wall
        drop |= ~big & (c[:, 2] > Hc)
        drop |= np.array(['creeper' in q for q in t.tag])         # burnt or torn off with what it held to
        if br: # hanging things whose wall is gone
            for i in np.where(late & big & ~yard & (t.lo[:, 2] > .3))[0]:
                v = t.v[t.lab == i]; drop[i] |= (v[:, 2] > br.H(v[:, 0], v[:, 1])).mean() > .3
        for q, deep in ((hole, 1), (scar, 0)):
            if q is None: continue
            ins = (q.dist(c) < 1) & (roof | late & (t.lo[:, 2] > .8)) & ~big
            if not deep: ins &= noise(c, 9.) < (.88 if k == 1 else .55)        # stripped, but not all of it
            drop |= ins
        if drop.any():
            for i in np.where(drop & ~t.gone & (ext.max(1) < .6))[0][:4000]: lost.append((t, i))
            t.gone |= drop
        # big pieces: walls, posts, shells of roofs
        cut = np.zeros(len(c), bool)
        for i in np.where(big & ~t.gone)[0]:
            v = t.v[t.lab == i]; g = np.stack(np.meshgrid(*[np.linspace(t.lo[i, a], t.hi[i, a], max(2, int(ext[i, a] / .15))) for a in (0, 1)]), -1).reshape(-1, 2)
            if br and not yard[i] and (br.H(g[:, 0], g[:, 1]) < t.hi[i, 2] - .02).any(): cut[i] = True
            if hole and (roof[i] or t.cl[i] == 'core' or t.lo[i, 2] > .8):
                lo, hi = t.lo[i] - hole.r, t.hi[i] + hole.r
                if (hole.p > lo).all() and (hole.p < hi).all(): cut[i] = True
        if cut.any():
            t.cut_small(cut, .055); lab = t.lab; ic = cut[lab]; core = (t.cl == 'core')[lab] & ic; x, y, z = t.v.T; H_ = np.where(yard[lab], 99, br.H(x, y)) if br else np.full(len(x), 99.)
            if core.any():          # a solid block becomes four walls round a dark room
                lo, hi = t.lo[lab], t.hi[lab]; T = .13; inner = np.minimum(np.minimum(x - lo[:, 0], hi[:, 0] - x), np.minimum(y - lo[:, 1], hi[:, 1] - y)) > T; opened = np.zeros(len(x), bool)
                for i in np.where(cut & (t.cl == 'core'))[0]:          # under a roof all of it is a room; under the sky only what is broken
                    a, b, d = t.lo[i], t.hi[i], (t.hi[i] - t.lo[i]) * .22; seen = [eye.top((a[0] + b[0]) / 2 + q * d[0], (a[1] + b[1]) / 2 + w * d[1]) > b[2] + .25 for q in (-1, 1) for w in (-1, 1)]
                    if k == 2 and sum(seen) > 2: opened |= lab == i
                if br: opened |= br.d(x, y) < br.r * 1.5
                if hole: opened |= np.hypot(x - hole.p[0] + .25 * hole.n[0], y - hole.p[1] + .25 * hole.n[1]) < hole.r * 1.25
                sel = core & inner & opened & (z > lo[:, 2] + .02) & (hi[:, 2] > .7); t.v[sel, 2] = np.maximum(lo[sel, 2] + .03, zi) + .10 * noise(t.v[sel], 5); t.soot[sel] = .85
                x, y, z = t.v.T
            fc, fl = t.centres(); fcut = cut[fl]; lying = (ext[:, 2] < .22) & (np.sort(ext, 1)[:, 1] < .24) & (t.lo[:, 2] > .25); sheet = t.cl == 'skin'; high = (t.lo[:, 2] > max(pl['base'] - .15, .6)) & (t.cl != 'core'); solid = ~(roof | late | lying | sheet | high); roofy = ~solid[fl]; Hf = np.where(yard[fl], 99, br.H(fc[:, 0], fc[:, 1])) if br else np.full(len(fc), 99.); dead = fcut & roofy & (fc[:, 2] > Hf); dead |= fcut & ~roofy & (t.lo[fl, 2] > Hf - .04) & (fc[:, 2] > Hf)
            if hole: dead |= fcut & (t.cl[fl] != 'core') & (hole.dist(fc) < 1) & (roofy | (t.lo[fl, 2] > .8))
            clamp = ic & solid[lab] & (z > H_); t.v[clamp, 2] = np.maximum(H_[clamp], t.lo[lab][clamp, 2]); t.keep_faces(~dead)
        if t.gone.any(): t.keep_faces(~t.gone[t.lab[[f[0] for f in t.F]]] if t.F else np.zeros(0, bool))
    banners = [(t.lo[i], t.hi[i]) for t in ts if t.team for i in np.where((np.sort(t.hi - t.lo, 1)[:, 1] > .16) & ~t.gone & ((t.hi - t.lo)[:, 2] > .3))[0]]
    for t in ts:
        if t.team: rags(t, k); continue
        c = (t.lo + t.hi) / 2; off = np.zeros(len(c), bool)          # the gold hem goes with the torn end
        for lo, hi in banners: off |= (c > lo - .06).all(1) & (c < hi + .06).all(1) & (c[:, 2] < lo[2] + .4 * (hi - lo)[2]) & (t.cl == 'late') & ((t.hi - t.lo)[:, 2] < .7 * (hi - lo)[2])
        if (off & ~t.gone).any(): t.gone |= off; t.F and t.keep_faces(~t.gone[t.lab[[f[0] for f in t.F]]])
    merlons(ts, eye, k, rg, lost, br)
    settle(ts, br, hole, lost)
    soot(ts, eye, pl, k, hole, scar, br)
    for t in ts: t.write()
    bpy.context.view_layer.update()
    fallen(ts, pl, k, rg, lost, br, hole or scar)
    if k: cracks(eye, k, rg, br, hole)
    return fires(pl, k, br)


def rags(t, k):
    """Torn and singed cloth: ragged from the free end, with a few burnt holes; most of it stays, it is the player's colour."""
    e = t.hi - t.lo; big = (np.sort(e, 1)[:, 1] > .16) & (e.min(1) < .13) & ~t.gone          # not what is laid over an elephant's back
    if not big.any(): return
    t.cut_small(big, .035); fc, fl = t.centres(); e = (t.hi - t.lo)[fl]; tall = e[:, 2] > .9 * np.hypot(e[:, 0], e[:, 1]); hor = np.where(e[:, 0] > e[:, 1], (fc[:, 0] - t.lo[fl, 0]) / np.maximum(e[:, 0], .01), (fc[:, 1] - t.lo[fl, 1]) / np.maximum(e[:, 1], .01)); down = (t.hi[fl, 2] - fc[:, 2]) / np.maximum(e[:, 2], .01)
    u, w = np.where(tall, hor * np.hypot(e[:, 0], e[:, 1]), down * e[:, 2]), np.where(tall, down, hor); tooth = noise(np.stack([u, 0 * u + fl, 0 * u + 2.5], 1), 13.); q = np.stack([u, w, fl * 1.7], 1); bite = .16 + .34 * tooth if k == 1 else .20 + .50 * tooth
    dead = big[fl] & ((w > 1 - bite * (tooth > .38)) | (noise(q, 9.) > (.86 if k == 1 else .80))); t.keep_faces(~dead)


def settle(ts, br, hole, lost):
    """Nothing hangs in the air: a piece near the damage that no longer touches anything that stands comes down too."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    P, I, own, base = [], [], [], 1; seeds = []
    for t in ts:
        if not t.F: continue
        n = len(t.lo); used = np.zeros(len(t.v), bool); used[np.concatenate([np.array(f) for f in t.F])] = True; v = t.v
        near = (br.d(v[:, 0], v[:, 1]) < br.r * 1.5 + .15) if br else np.zeros(len(v), bool)
        if hole is not None: near |= np.linalg.norm(v - hole.p, axis=1) < hole.r * 1.7
        i = np.where(used & near)[0]
        if len(i):
            P.append(v[i]); I.append(base + t.lab[i]); firm = np.zeros(n, bool); firm[t.lab[used & (~near | (v[:, 2] < .16))]] = True; firm |= (t.cl != 'roof') & (t.lo[:, 2] < .34) & (t.hi[:, 2] < .5);          # low things, such as water in a basin, lie on something
            seeds.append(base + np.where(firm)[0]); own += [(t, base, n)]
        base += n
    if not P: return
    P, I = np.concatenate(P), np.concatenate(I); q = np.unique(np.concatenate([np.floor(P / .025).astype(int), I[:, None]], 1), axis=0, return_index=True)[1]; P, I = P[q], I[q]          # one point of a piece in each small cell: all pairs would fill the memory
    pr = cKDTree(P).query_pairs(.085, output_type='ndarray'); a, b = I[pr[:, 0]], I[pr[:, 1]]; sd = np.concatenate(seeds); a, b = np.concatenate([a, 0 * sd]), np.concatenate([b, sd])
    lab = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(base, base)), directed=False)[1]; here = np.zeros(base, bool); here[I] = True; n_ = 0
    for t, b0, n in own:
        loose = here[b0:b0 + n] & (lab[b0:b0 + n] != lab[0])
        if loose.any(): n_ += int(loose.sum()); lost += [(t, i) for i in np.where(loose & ~t.gone & ((t.hi - t.lo).max(1) < .6))[0]]; t.gone |= loose; t.keep_faces(~t.gone[t.lab[[f[0] for f in t.F]]])
    print('settled', n_)


def merlons(ts, eye, k, rg, lost, br):
    """A few small things along the skyline are shot away."""
    for t in ts:
        for i in range(len(t.tag)):
            if t.gone[i] or not set(t.tag[i].split()) & {'merlons', 'finial', 'kudu', 'bud'}: continue
            c = (t.lo[i] + t.hi[i]) / 2
            if noise(np.array([np.round(c / .16) * .37 + 7]))[0] < (.30 if k == 1 else .44) and c[2] > 1.: t.gone[i] = True; lost.append((t, i))
        if t.gone.any() and t.F: t.keep_faces(~t.gone[t.lab[[f[0] for f in t.F]]])


def soot(ts, eye, pl, k, hole, scar, br):
    """Black where it burnt: round the holes and up the wall over windows and doors."""
    S = []
    if scar: S.append((scar.p, scar.r * (1.5 if k == 2 else 1.25), .95 if k == 2 else .85))
    if br: S.append((np.array([*br.c, br.base + .3]), br.r * (1.5 if k == 2 else 1.3), .85 if k == 2 else .6))
    if br and k == 2 and WHAT not in SHEETS and not WHAT.startswith('gate'): X0, X1, Y0, Y1 = pl['box']; S.append((np.array([(X0 + X1) / 2 * .5 + br.c[0] * .5, (Y0 + Y1) / 2 * .5 + br.c[1] * .5, br.base + (.75 if pl['hole'] is None else .5 * (pl['hole'][0][2] - br.base))]), 1.15 * max(X1 - X0, Y1 - Y0) * .6, 1.05))        # the rooms inside are burnt out
    dark = [(t.hi[i] + t.lo[i]) / 2 + np.array([0, 0, (t.hi[i] - t.lo[i])[2] / 2]) for t in ts for i in np.where(t.cl == 'dark')[0] if (t.hi[i] - t.lo[i]).max() < 1.4]; dark = [p for p in dark if (lambda e: e and np.linalg.norm(e[0] - p) < .3)(eye.near(p + np.array([.02, -.02, -.08])))]
    rs = np.random.default_rng(5); rs.shuffle(dark); S += [(p, .42 if k == 1 else .6, .75 if k == 1 else .95) for p in dark[:2 if k == 1 else 4]]
    p = eye.p[np.isin(eye.cl, list(WALLY | ROOFY))]; S += [(q, .34 + .3 * rs.random(), .6 if k == 1 else .8) for q in p[rs.integers(0, len(p), 2 if k == 1 else 5)]]
    for t in ts:
        near = np.zeros(len(t.lo), bool)
        for q, r, a in S: near |= ((q > t.lo - r * 1.3) & (q < t.hi + r * 1.3)).all(1)
        near &= ~t.gone
        if not near.any(): continue
        wide = near & ((t.hi - t.lo).max(1) > .4)
        if wide.any(): t.cut_small(wide, .11)
        i = near[t.lab]; v = t.v[i]; m = np.zeros(len(v))
        for q, r, a in S: d = v - q; dz = np.where(d[:, 2] > 0, d[:, 2] * .55, d[:, 2] * 1.25); m = np.maximum(m, a * np.clip(1.3 - np.sqrt(d[:, 0] ** 2 + d[:, 1] ** 2 + dz ** 2) / r, 0, 1))
        m = np.clip(1.25 * m * (.35 + 1.1 * noise(v, 4.5)) + .25 * m * (noise(v, 14.) - .5), 0, .93); t.soot[i] = np.maximum(t.soot[i], m * (.55 if t.team else 1))


def beams(eye, hole, k, br=None):
    """Rafters and battens across the hole, following the old line of the roof; some burnt through."""
    out = []; rg = np.random.default_rng(9)
    def surface(a, b):
        p = hole.p + hole.u * a + hole.w * b; e = eye.look(p + hole.n * .5, -hole.n); return None if e is None or abs((e[0] - p) @ hole.n) > .42 else e[0] - hole.n * (.055 if k > 1 else .035)
    R_ = hole.r * 1.3; gap = max(.12, hole.r * .42); bam = AGEN == 1
    for way, g, r in ((0, gap, .026 if bam else .030), (1, gap * 1.15, .015 if bam else .017)):
        n = int(R_ / g)
        for i in range(-n, n + 1):
            half = math.sqrt(max(0, 1 - (i * g / R_) ** 2)) * R_; P = []
            for s in np.linspace(-half, half, max(4, int(half / .05))):
                q = surface(i * g, s * hole.k) if way == 0 else surface(s, i * g * hole.k)
                if q is None: P and out.append((way, P, r)); P = []
                else: P.append(q - (0 if way == 0 else hole.n * -.02))
            P and out.append((way, P, r))
    col = {0: '#4b2f1c', 1: '#6b4526'} if k > 1 else {0: '#7d5230', 1: '#a87c48'}
    for way, P, r in out:
        if len(P) < 3: continue
        if k == 3 or k == 2 and rg.random() < (.35 if way == 0 else .5):       # burnt through: a stump at either end
            a = rg.uniform(.2, .55) * (.6 if k == 3 else 1); b = a + rg.uniform(.15, .4) if k == 2 else 1 - rg.uniform(.05, .3); m = len(P); parts = [P[:int(a * m)], P[int(b * m):]]
        else: parts = [P]
        for q in parts:
            if len(q) < 2: continue
            e = q[0] if q is parts[0] else q[-1]
            if br and q and br.H(np.array([e[0]]), np.array([e[1]]))[0] < 99: continue       # nothing left there to hold it
            if len(q) > 1: tube([tuple(x) for x in q], [r] * len(q) if len(parts) < 2 else list(np.linspace(r, r * .5, len(q)) if q is parts[0] else np.linspace(r * .5, r, len(q))), mat(col[way] if rg.random() < .6 else '#241811', .95, noise=.3, scale=14), seg=6)
    return out


def turn(rg):
    q = rg.normal(size=4); q /= np.linalg.norm(q); w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def fallen(ts, pl, k, rg, lost, br, hole):
    """What came down lies at the foot: a heap before the broken corner, scattered pieces under the eaves."""
    h = pl['h'] + .10; at, sg = np.array(pl['at']), np.array(pl['sg'], float); heaps = []
    if br: q = np.clip(at + sg * (.10 if k == 2 else .16), -h + .15, h - .15); heaps.append((q, (.42 if WHAT.startswith('gate') else .62 if h > 1.3 else .48) if k == 2 else .30, float(np.clip(pl['base'] * .55, .2, .55)) * (.55 if WOOD or WHAT.startswith('gate') else 1) if k == 2 else .06, 1.))
    if hole is not None and not WHAT.startswith('gate'):          # the way through a gate stays clear
        p = hole.p.copy(); side = 1 if abs(hole.n[1]) >= abs(hole.n[0]) else 0; X0, X1, Y0, Y1 = pl['box']; q = np.array([X1 + .22, p[1]]) if side == 0 and hole.n[0] > 0 else np.array([p[0], Y0 - .22]); heaps.append((np.clip(q, -h + .12, h - .12), .34 if k == 2 else .26, .10 if k == 2 else .04, .6))
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    def floor(x, y):
        ok, p, *_ = sc.ray_cast(dg, Vector((x, y, .8)), Vector((0, 0, -1))); return p.z if ok and p.z > .0 else 0.
    raw = [lin(c) for c in RAWS[AGEN]]; own = [t.cols[t.lab == i][0][:3] for t, i in lost if t.cols is not None and t.cl[i] in ('body', 'skin')]
    if len(own) > 8: raw = [own[i] for i in rg.integers(0, len(own), 24)]
    if WOOD: raw = [lin(c) for c in ('#7d5230', '#8f6238', '#5e3d22', '#a57a45')]
    straw = [(t, i) for t, i in lost if t.cl[i] == 'roof' and t.cols is not None]; small = [(t, i) for t, i in lost if .05 < (t.hi[i] - t.lo[i]).max() < .5 and t.cl[i] != 'floor']; V, F, C, A = [], [], [], []
    def piece(v, f, c, soot): b = sum(map(len, V)); V.append(v); F.extend(tuple(a + b for a in q) for q in f); C.extend([c] * len(v)); A.extend([soot] * len(v))
    CUBE = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); CF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; inside = lambda x, y: abs(x) < h and abs(y) < h
    for (q, R_, top, much) in heaps:
        if top > .08 and WHAT not in SHEETS:       # the heap itself: earth and dust
            n, rows = 22, 7; v = [(q[0], q[1], top)]; f = []
            for i in range(1, rows + 1):
                for s in range(n):
                    a = 2 * math.pi * s / n; rr = R_ * i / rows * (.85 + .3 * noise(np.array([[math.cos(a) + 3, math.sin(a) + 3, q[0] + 9]]), 1.3)[0]); x, y = np.clip([q[0] + rr * math.cos(a), q[1] + rr * math.sin(a)], -h, h); v.append((x, y, max(.004 if i == rows else .02, top * (1 - (i / rows) ** 1.3) * (.7 + .6 * noise(np.array([[x, y, 1.]]), 6)[0]))))
            f = [(0, 1 + s, 1 + (s + 1) % n) for s in range(n)] + [(1 + i * n + s, 1 + (i + 1) * n + s, 1 + (i + 1) * n + (s + 1) % n, 1 + i * n + (s + 1) % n) for i in range(rows - 1) for s in range(n)]
            mesh(v, f, mat(DUST[AGEN] if much == 1 else '#57442e' if AGEN == 1 else DUST[AGEN], 1, noise=.3, scale=14))
        def spot(spread=1.):
            if WHAT in SHEETS:          # a town wall fills its tile: in the gap, or at the foot of a side where no wall joins it
                free = [w for b, w in ((2, 0), (8, 1)) if not MASK[0] & b]
                if free and rg.random() < .45: a, d = rg.uniform(-.46, .46), rg.uniform(.54, .64); return np.array([d, a, 0]) if free[rg.integers(len(free))] == 0 else np.array([a, -d, 0])
                x, y = at + rg.uniform(-.26, .26, 2); ok, p, *_ = sc.ray_cast(dg, Vector((x, y, 9)), Vector((0, 0, -1))); return np.array([x, y, p.z if ok else 0])
            for _ in range(20):
                a, r = rg.uniform(0, 2 * math.pi), R_ * spread * math.sqrt(rg.random()); x, y = q[0] + r * math.cos(a), q[1] + r * math.sin(a)
                if inside(x, y): break
            z = max(top * max(0, 1 - (r / R_) ** 1.3), floor(x, y) if top < .08 or r > R_ * .8 else 0); return np.array([x, y, z])
        m = int((46 if k == 2 else 7) * much * (R_ / .5) ** 1.5) if much == 1 or AGEN > 2 else 4
        for i in range(m):           # blocks and bricks of the wall
            s = {1: (.15, .10, .075), 2: (.15, .085, .06), 3: (.18, .13, .10), 4: (.17, .12, .09)}[min(AGEN, 4)] if not WOOD else (rg.uniform(.18, .42), .05, .045); g = rg.uniform(.5, 1.15) * (.75 if k == 1 else 1); p = spot(1.12); d = (CUBE + (rg.random((8, 3)) - .5) * .22) * np.array(s) * g @ turn(rg).T; d[:, 2] -= d[:, 2].min() * .8; piece(d + p, CF, np.array(raw[rg.integers(len(raw))]) * rg.uniform(.75, 1.1), rg.random() ** 2 * (.8 if k == 2 else .4))
        pool = straw if much < 1 and straw else small
        if pool:
            for t, i in [pool[a] for a in rg.integers(0, len(pool), min(len(pool), int((110 if k == 2 else 60) * (1 if AGEN == 1 else .42) * R_ / .45)))]:
                sel = np.where(t.lab == i)[0]; v0 = t.v[sel]
                if len(v0) > 90 or len(v0) < 3: continue
                c = v0.mean(0); L = np.abs(v0 - c).max(); d = v0 - c; a = rg.uniform(0, 2 * math.pi); ax = np.linalg.svd(d, full_matrices=False)[2][0]; tgt = np.array([math.cos(a), math.sin(a), rg.uniform(-.25, .35)]); tgt /= np.linalg.norm(tgt)          # lie it down flat
                M = np.array(Vector(ax).rotation_difference(Vector(tgt)).to_matrix()); d = d @ M.T; p = spot(1.25); d[:, 2] -= d[:, 2].min(); pos = {b: a_ for a_, b in enumerate(sel)}; ff = [tuple(pos[b] for b in f) for f in FACES(t)[i]]; col = t.cols[sel[0]][:3] if t.cols is not None else lin(t.col or '#7d5230')
                piece(d + p + (0, 0, .004), ff, np.array(col), rg.random() ** 1.5 * (.95 if k == 2 else .6))
    if k == 2 and br:            # charred timbers lean in the gap
        for i in range(3 if AGEN < 3 else 2):
            a = rg.uniform(-.5, .5); o = sg / math.sqrt(2); u = np.array([-o[1], o[0]]); foot = np.clip(at + o * rg.uniform(.12, .3) + u * a * .9, -h, h); head = at - o * rg.uniform(.25, .5) + u * (a * .5 + rg.uniform(-.2, .2)); z = br.base + rg.uniform(.05, .45); rod((*foot, floor(*foot) + .03), (*head, z), rg.uniform(.028, .042), mat('#2b1d14' if i else '#4a3020', .95, noise=.35, scale=12, grain=(3, 3, .5)), r2=.022, seg=7)
    if V: soften(V, C, A); mesh(np.concatenate(V).tolist(), F, mat('#ffffff', .95, vcol=True, noise=.12, scale=16), cols=C, smooth=False)


def soften(V, C, A):
    for i, a in enumerate(A): c = np.array(C[i]); C[i] = c * (1 - a * .88) + np.array([.008, .006, .005]) * a


_F = {}
def FACES(t):
    """Faces of every piece as it was, before anything was cut away."""
    if id(t) not in _F: _F[id(t)] = {}
    return _F[id(t)] or _F[id(t)].update(t.faces0) or _F[id(t)]


def cracks(eye, k, rg, br, hole):
    """Thin dark lines that run down the walls."""
    w = np.isin(eye.cl, ['body', 'skin', 'core']) & (np.abs(eye.n[:, 2]) < .5) & (eye.p[:, 2] > .45)
    if w.sum() < 15: return
    P = eye.p[w]; X, Y = P @ RIGHT, P @ UP; m = mat('#170f0a', 1.)
    for i in range((2 if WHAT.startswith('wall') else 3) if k == 1 else 6):
        s = rg.integers(len(P)); x, y = X[s], Y[s]; e = eye.near(P[s]); last = None; pts = []; dx = 0
        for j in range(rg.integers(9, 18)):
            q = RIGHT * x + UP * y; q = q + VIEW * ((P[s] - q) @ VIEW); e = eye.look(q - VIEW * .5, VIEW)
            if e is None or (last is not None and np.linalg.norm(e[0] - last) > .16) or abs(e[1][2]) > .6 or e[2] in ('roof', 'late') or (br and k == 2 and e[0][2] > br.H(e[0][None, 0], e[0][None, 1])[0] - .05): break
            last = e[0]; pts.append(tuple(last + e[1] * .004)); dx = .55 * dx + rg.uniform(-.045, .045); x += dx; y -= rg.uniform(.022, .05)
        if len(pts) > 3: tube(pts, [.0135 * (1 - .7 * a / len(pts)) for a in range(len(pts))], m, seg=5)


def fires(pl, k, br):
    out = []
    if pl['hole']: out.append(pl['hole'][0])
    if br: out.append(np.array([*(br.c - np.array(br.sg) * .1), br.base + (.25 if k == 2 else .1)]))
    return [[round(float(p @ RIGHT) * 45.2548), round(-float(p @ UP) * 45.2548)] for p in out]


# ------------------------------------------------------------------ pictures
def setup(W_, H0, AX, AY):
    g = scene(W_, H0, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 8)); s.render.threads_mode = 'FIXED'; s.render.threads = 1; return g


def model(fn, g, seed):
    Q.TAG.clear(); Q.ROOFS.clear(); _F.clear(); pa.rnd.seed(seed); fn(); bpy.context.view_layer.update(); col = {m.name: k[0] for k, m in pa.MATS.items()}; ts = []
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o != g and len(o.data.vertices) and len(o.data.polygons)]:
        t = Thing(o, col.get(o.data.materials[0].name, '') if o.data.materials else ''); t.faces0 = {}; ts.append(t)
        for f in t.F: t.faces0.setdefault(t.lab[f[0]], []).append(f)
    return ts


MASK = [0]
PL = {}      # one plan for all pictures of a building


def draw(fn, seed, frame, k, h, flat, after=None):
    g = setup(*frame); ts = model(fn, g, seed); eye = Eye(ts, *frame); pl = PL.get(seed) or PL.setdefault(seed, plan(ts, eye, h)); sooty(); fl = suffer(ts, eye, pl, k, np.random.default_rng(seed + 31)); bpy.context.view_layer.update()
    if after: return after(g, frame[0], frame[1])
    from stages import trim
    trim(g); rgb, cov, sh = render_layers(g, *frame[:2]); rgb, s = crisp(rgb, cov); return (unpink(np.clip(rgb, 0, 255)), s, sh * 0 if flat else np.where(Q.calm(np.where(cov >= .5, 1, sh)) > 0, sh, 0)), fl          # no loose specks round the shadow


def usual(name):
    """The whole picture as the game has it: list of (image, anchor)."""
    p = os.path.join(SPR, 'manifest.json'); m = json.load(open(p))['buildings'].get(name)
    if not m or DENS != 2: return None
    im = Image.open(os.path.join(SPR, m['file'])).convert('RGBA'); return [(im.crop((x, y, x + w, y + h)), ax, ay) for x, y, w, h, ax, ay in m.get('frames') or [[0, 0, m['w'], m['h'], m['ax'], m['ay']]]]


def inner_dark(f, w, AX, AY):
    """No grass to be seen through a hole in the roof: what is shut in on all sides is a dark room."""
    from scipy import ndimage as nd
    rgb, s, sh = f; c = np.array(w[0]); o = np.zeros(s.shape, bool); y, x = AY - w[2], AX - w[1]; o[y:y + c.shape[0], x:x + c.shape[1]] = c[..., 3] == 255; lab, n = nd.label(o & ~s); out = np.unique(lab[nd.binary_dilation(~o & ~s, np.ones((3, 3)))])
    k = (lab > 0) & ~np.isin(lab, out); g = np.random.default_rng(3).random(s.shape); rgb[k] = (np.array([30, 21, 15]) * (.8 + .5 * g[..., None]))[k]; s |= k


def pack(name, fr, frame, group='hurts', suffix='_hurt', whole=(), more=None, colours_=56, wide=2048):
    """fr: (rgb, solid, shadow); whole: for each frame the whole picture it is compared with, or None."""
    W_, H0, AX, AY = frame; old = [np.array(w[0]) for w in whole if w]; pal = palette_of([f[:2] for f in fr], colours_)
    if old: q = np.concatenate([a[a[..., 3] == 255][:, :3] for a in old]); q = np.unique(q[~team_of(q.astype(float))], axis=0).astype(np.float32); pal = np.concatenate([pal, q])[:226]
    x = y = row = 0; pos, ims, full = [], [], []
    for i, f in enumerate(fr): i < len(whole) and whole[i] and inner_dark(f, whole[i], AX, AY)
    for i, f in enumerate(fr):
        im = sprite(*f, pal); w = whole[i] if i < len(whole) else None; b = im.getchannel('A').getbbox()
        if b[0] == 0 or b[1] == 0 or b[2] == W_ or b[3] == H0: print('CLIPPED', b, 'of', (W_, H0))
        a = np.array(im); full.append(im.crop(b))
        if w:
            o = np.zeros_like(a); c, ax, ay = np.array(w[0]), w[1], w[2]; o[AY - ay:AY - ay + c.shape[0], AX - ax:AX - ax + c.shape[1]] = c; d = np.abs(a.astype(int) - o).max(-1); same = (d < 26) & (o[..., 3] == a[..., 3]) & (o[..., 3] > 0)
            near = np.array(Image.fromarray((same * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(2))) > 95; same &= near; a[same] = (0, 0, 0, 2)
        im = Image.fromarray(a).crop(b)
        if x + im.width > wide: x, y, row = 0, y + row + 1, 0
        pos.append([x, y, im.width, im.height, AX - b[0], AY - b[1]]); ims.append(im); x += im.width + 1; row = max(row, im.height)
    a = Image.new('RGBA', (max(p[0] + p[2] for p in pos), y + row)); v = Image.new('RGBA', a.size, (98, 128, 58, 255))
    for p, im, f in zip(pos, ims, full): a.paste(im, p[:2]); v.alpha_composite(colours(f), tuple(p[:2]))
    nm = name + suffix; save_png(a, os.path.join(OUT, nm + '.png')); json.dump({'group': group, 'entry': {'file': nm + '.png', 'pixel': DENS, 'frames': pos, **(more or {})}}, open(os.path.join(OUT, nm + '.json'), 'w'))
    if whole and whole[0] and len(fr) < 5:
        w = colours(whole[0][0]); q = Image.new('RGBA', (w.width + v.width + 10, max(w.height, v.height)), (98, 128, 58, 255)); q.alpha_composite(w, (0, 0)); q.paste(v, (w.width + 10, 0)); v = q
    v.convert('RGB').save(os.path.join(OUT, nm + '_view.png')); print('done', nm, a.size, os.path.getsize(os.path.join(OUT, nm + '.png')), 'bytes'); [os.path.exists(q) and os.remove(q) for q in (TMP, TMP[:-3] + 'exr')]


def ditch(rgb):
    """The still water of a burnt field mirrors the sky and turns out white: ash and mud lie on it instead."""
    x = rgb.astype(np.float32); L = x.mean(-1); k = (L > 118) & (x.max(-1) - x.min(-1) < L * .24) & (x[..., 0] < x[..., 1] * 1.13); k = ndi_open(k); x[k] = np.array([70, 62, 48]) + (L[k][:, None] - 150) * np.array([.22, .21, .18]); return x


def ndi_open(k):      # single pale ashes stay: only what is broad is water
    from scipy import ndimage as nd
    l, n = nd.label(k, np.ones((3, 3))); c = np.bincount(l.ravel()); c[0] = 0; return (c > 60)[l]


def run_farm():
    """Trampled and burnt patches that lie over the crop, whatever its season; and the field when all is lost."""
    import bld_animals as A
    from scipy import ndimage as nd
    frame = fit(276, 198, 126, 110); W_, H0, AX, AY = frame; pics = []; j, i = np.mgrid[0:H0, 0:W_]; a, b = (i - AX) / PPU / .70711, ((AY - j) / PPU - .06) / .35355; X, Y = (a - b) / 2, (a + b) / 2; q = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel() + 4], 1)
    n = (.7 * noise(q, 1.7) + .3 * noise(q + 3, 4.6) + .10 * noise(q, 13.) - .05).reshape(X.shape); field = (X > -1.36) & (X < 1.15) & (Y > -1.31) & (Y < 1.36)
    for burnt in (0, 1):
        g = setup(*frame); pa.rnd.seed(4); Q.TAG.clear(); r_ = random.Random(8); u = r_.uniform; A.farm((1, 1, 1) if burnt else (0, 0, 0)); B = H.Blocks()
        for _ in range(1500 if not burnt else 500):         # stalks pressed into the mud, or what is left of them
            x, y = u(-1.34, 1.13), u(-1.34, 1.34); B.add(x, y, .06 + u(0, .05) + .065 * (x < -.12 and y > .08), u(.10, .20), .011, .008, ['#2a211a', '#463a2e', '#75695c'] if burnt else ['#c9a044', '#8f9a3c', '#b08a3a', '#6f8a34', '#dab866'], u(0, 180))
        for _ in range(170): x, y = u(-1.3, 1.1), u(-1.3, 1.3); ball(.045 if not burnt else .06, mat('#2e1f14' if not burnt else '#5a534b' if u(0, 1) < .5 else '#15100c', 1), None, (x, y, .07 + .065 * (x < -.12 and y > .08)), (1.3, u(.6, 1), .35 if not burnt else .12), (0, 0, u(0, 180)), seg=8)        # footprints; ash
        B.done()
        if burnt:
            for _ in range(7): x, y, t = u(-1.2, 1.2), u(-1.3, 1.2), u(0, 6.28); rod((x, y, .10), (x + .5 * math.cos(t), y + .5 * math.sin(t), .12 + u(0, .1)), .025, mat('#2b1d14', .95, noise=.3), r2=.015, seg=7)
        rgb, cov, sh = render_layers(g, W_, H0); rgb, s = crisp(rgb, cov)
        if burnt: k = ~team_of(rgb); L = rgb.mean(-1, keepdims=True); rgb[k] = (rgb * .45 + L * np.array([.38, .33, .28]))[k]; rgb = ditch(rgb) if burnt else rgb
        pics.append((rgb, s, sh))
    (tr, ts_, _), (bu, bs, bsh) = pics; no = np.zeros(X.shape); one = lambda lo, hi: (np.where((n > hi)[..., None], bu, tr), field & ts_ & bs & (n > lo), no)
    fr = [one(np.quantile(n[field], .62), np.quantile(n[field], .86)), one(np.quantile(n[field], .24), np.quantile(n[field], .36))]
    pack('farm', fr, frame, whole=[]); pack('farm', [(bu, bs, bsh)], frame, 'falls', '_fall')


def cast(k):
    """The fall of the great gun: the lower stones of the bastion stay, its core sinks between them, and the gun, which neither burns nor breaks, comes down on the heap in one piece."""
    ruin.KEEP[WHAT] = [(-1.5, 1.5, -1.5, 1.5, .55), (-1.4, .1, .2, 1.4, .92)]; usual_ = ruin.Ruin.pose; a = math.radians(-45 - 45 * (k - 1)); X = np.array([math.cos(a), math.sin(a), 0]); Y = np.array([-math.sin(a), math.cos(a), 0]); C = np.array([.1 * X[0], .1 * X[1], 1.83])
    turn = lambda v, u, w: v * math.cos(w) + np.cross(u, v) * math.sin(w) + u * (v @ u)[:, None] * (1 - math.cos(w))

    def pose(self, t):
        usual_(self, t); p = min(1, max(0, (t - .3) / .62)) ** 1.8; q = min(1, max(0, (t - .1) / .7)) ** 1.5
        for o, v, lab, cnt, c, lo, hi, *_ in self.parts:
            if o.get('gun'): w = turn(turn(v - C, X, .5 * p), Y, .20 * p) + C + np.array([0, 0, -1.03 * p]) + X * .10 * p
            elif o.data.materials and len(c) == 1 and lo[0, 2] < .12 and hi[0, 2] > .8 and hi[0, 0] - lo[0, 0] > 1.8: w = v * np.array([1 - .06 * q, 1 - .06 * q, 1 - .66 * q])
            else: continue
            o.data.vertices.foreach_set('co', w.astype(np.float32).ravel()); o.data.update()
        bpy.context.view_layer.update()
    ruin.Ruin.pose = pose


def run_hurt():
    if WHAT == 'farm': return run_farm()
    Q.spy(); states = [int(os.environ['STATE'])] if os.environ.get('STATE') else [1, 2]; fr, fl, whole = [], [], []
    if WHAT in SHEETS:
        f, up = SHEETS[WHAT]; frame = fit(84, up + 26, 42, up); u = usual(WHAT); masks = range(len(u) if u else 16)
        if os.environ.get('MASKS'): masks = [int(x) for x in os.environ['MASKS'].split(',')]
        for m in masks:
            MASK[0] = m
            for k in states: a, _ = draw(lambda: f(m), 40 + m, frame, k, .5, True); fr.append(a); whole.append(u[m] if u else None)
        return pack(WHAT, fr, frame, whole=whole, more={'per': 2}, wide=1100)
    t = THINGS[WHAT]; n = t.get('size', 1); W_ = int(n * 64 + t.get('side', 90)); W_ += W_ % 2; up, down = t.get('up', 150), n * 16 + 40; H0 = int(up + down); H0 += H0 % 2; frame = fit(W_, H0, W_ // 2 - 14, int(up))
    if FALLS:
        def after(g, w, h): return ruin.falling(g, w, h)
        if WHAT.startswith('malik'): cast(int(WHAT[5]))
        ruin.TIMES = (.30, .48, .64, .82, 1.); return pack(WHAT, draw(t['fn'], t.get('seed', 4), frame, 2, n / 2, t.get('flat'), after), frame, 'falls', '_fall', colours_=90)
    for name in [WHAT] + ([WHAT.replace('gate_x', 'gate_x_open').replace('gate_y', 'gate_y_open')] if WHAT.startswith('gate') else []):
        u = usual(name)
        for k in states: a, b = draw(THINGS[name]['fn'], t.get('seed', 4), frame, k, n / 2, t.get('flat')); fr.append(a); fl.append(b); whole.append(u and u[0])
    pack(WHAT, fr, frame, whole=whole, more={'fires': fl})


if __name__ == '__main__': run_hurt()
