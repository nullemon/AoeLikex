"""The gate of shot 3, taken to pieces. Builds the very model of the game (tools/blender/basalt_gate.py, gate_x_a5) and gives a list of parts: the stones as they are laid
(some split in two or three), rubble within the towers, the planks of the door with their iron, splinters. At rest the parts show the same picture as the game's sheet."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); BL = os.path.join(HERE, '..', '..', '..', 'blender'); sys.path.insert(0, BL)
OUTDIR = os.environ.get('FALL3', '/tmp/fall3'); os.makedirs(OUTDIR, exist_ok=True); sys.argv = ['x', OUTDIR, 'gate_x_a5']
import numpy as np, math, random, bpy, bmesh
import basalt_gate as G, core
from mathutils import Vector
RN = random.Random(11); STATIC = 9e9
TE, TT = 2.36, 2.50      # top of the wall between the towers, top of the towers
IMPACT = np.array((-1.0, -.55, .95))


class Part:
    """v: corners in the world at rest, loc: the same in the colour grain's own space, f: faces, mat, smooth, col, kind, body"""
    def __init__(s, v, loc, f, mat, smooth, col, kind): s.v, s.loc, s.f, s.mat, s.smooth, s.col, s.kind, s.body = np.array(v, float), np.array(loc, float), [tuple(q) for q in f], mat, smooth, col, kind, None
    def mid(s): return (s.v.min(0) + s.v.max(0)) / 2


def islands(n, faces):
    p = list(range(n))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for q in faces:
        for a in q[1:]: p[f(a)] = f(q[0])
    out = {}
    for i in range(n): out.setdefault(f(i), []).append(i)
    return list(out.values()), f


def closed(part):
    """Open backs get a face, so that a stone is a stone from every side."""
    bm = bmesh.new(); V = [bm.verts.new(p) for p in part.v]
    for q in part.f:
        try: bm.faces.new([V[i] for i in q])
        except ValueError: pass
    bm.verts.index_update(); n = len(bm.faces); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.verts.index_update(); bm.faces.ensure_lookup_table()
    part.f += [tuple(v.index for v in f.verts) for f in list(bm.faces)[n:]]; bm.free()


def cut(part, co, no):
    """Two parts, cut by a plane."""
    out = []
    for s in (1, -1):
        bm = bmesh.new(); L = bm.verts.layers.float_vector.new('loc'); V = []
        for p, l in zip(part.v, part.loc): v = bm.verts.new(p); v[L] = l; V.append(v)
        for q in part.f:
            try: bm.faces.new([V[i] for i in q])
            except ValueError: pass
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=[s * x for x in no], clear_inner=True, dist=1e-6)
        ed = [e for e in bm.edges if e.is_boundary]
        if ed: bmesh.ops.holes_fill(bm, edges=ed, sides=0)
        bm.verts.index_update()
        if len(bm.verts) > 3: out.append(Part([tuple(v.co) for v in bm.verts], [tuple(v[L]) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], part.mat, part.smooth, None if part.col is None else np.repeat(part.col[:1], len(bm.verts), 0), part.kind))
        bm.free()
    return out


def noise(x, y, k=3.1): return .5 * math.sin(x * k + 1.3 * y) + .5 * math.sin(y * k * 1.7 - x * .9 + 2)
def stump(x, y):
    """How high the ruin stands at (x, y)."""
    n = noise(x * 2.3, y * 2.9)
    if x > 1.0: return .62 + .26 * (x - 1.46) / .5 + .16 * n      # the nearer tower breaks low
    if x < -1.0: return 1.50 + .58 * (-1.40 - x) / .5 + .16 * n      # the farther keeps a torn stump
    return .22 + .5 * max(0, abs(x) - .72) / .28 + .08 * n


def load():
    t = G.THINGS['gate_x_a5']; core.rnd.seed(t.get('seed', 4)); t['fn'](); bpy.context.view_layer.update(); P = []; cores = []; dg = []
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('x')]:
        me = o.data; lo = [tuple(v.co) for v in me.vertices]; wo = [tuple(o.matrix_world @ v.co) for v in me.vertices]; F = [tuple(q.vertices) for q in me.polygons]; sm = me.polygons[0].use_smooth; mt = me.materials[0]
        if 'col' in me.color_attributes:
            C = np.array([d.color[:3] for d in me.color_attributes['col'].data]); L, f = islands(len(lo), F); by = {}
            for q in F: by.setdefault(f(q[0]), []).append(q)
            for I in L:
                m = {v: k for k, v in enumerate(I)}; P.append(Part([wo[i] for i in I], [lo[i] for i in I], [[m[i] for i in q] for q in by.get(f(I[0]), [])], mt, sm, C[I], 'stone'))
        else:
            p = Part(wo, lo, F, mt, sm, None, 'core'); a, b = p.v.min(0), p.v.max(0); door = b[0] - a[0] < 1.41 and a[0] > -.705 and b[0] < .705 and b[1] - a[1] < .5 and not (len(F) == 16 and b[1] - a[1] > .4)
            (dg if door else cores).append(p); p.kind = 'door' if door else 'core'
        o.hide_render = True
    return P, cores, dg


def build():
    P, cores, door = load(); stone = P[0].mat; out = []; grey = [core.lin(c) for c in G.STONE]
    for p in P:
        closed(p); m = p.mid(); far = np.abs(m - np.array((0, -.2, 1.5))) @ np.array((1, .2, .6)); size = (p.v.max(0) - p.v.min(0)).max()
        if m[0] > 1 or m[0] < -1:      # the thin shell of a round tower becomes true stone: its back goes deeper
            c = np.array((1.46 * np.sign(m[0]), -.10)); d = p.v[:, :2] - c; r = np.hypot(*d.T); back = r < np.median(r) - .02
            if len(p.v) == 12 and back.sum() == 6 and m[1] < .1: p.v[back, :2] = c + d[back] * ((r[back] - .04) / r[back])[:, None]; p.loc = p.v.copy()
        if RN.random() < .62 * math.exp(-far * .55) + .10 and size > .17 and len(p.f) < 40:
            k = int(np.argmax(p.v.max(0) - p.v.min(0))); no = np.array([RN.gauss(0, .35) for _ in range(3)]); no[k] = 1; q = cut(p, p.v.mean(0) + [(RN.random() - .5) * .05 for _ in range(3)], no)
            if len(q) == 2: out += q; continue
        out.append(p)
    fill = []      # rubble within: it is not seen until the shell opens
    def rough(x, y, z, a, b, h):
        v = [(sx * a / 2 * RN.uniform(.72, 1), sy * b / 2 * RN.uniform(.72, 1), sz * h / 2 * RN.uniform(.72, 1)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; g = RN.uniform(-.5, .5); c, s = math.cos(g), math.sin(g)
        v = [(x + p * c - q * s, y + p * s + q * c, z + r) for p, q, r in v]; k = RN.uniform(.92, 1.16); col = np.array([[w * k for w in RN.choice(grey)]] * 8); col[:] = col[0]
        fill.append(Part(v, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], stone, False, col, 'fill'))
    for s in (-1, 1):
        for k in range(13):
            for i in range(3):
                for j in range(3):
                    x, y, z = (i - 1) * .185, (j - 1) * .18, .10 + k * .185
                    if z < TT - .12 and not (j == 0 and i != 1): rough(s * 1.46 + x, .02 + y, z, .175, .17, .17)
    for k in range(13):
        for i in range(9):
            for j in range(2):
                x, z = (i - 4) * .21, .09 + k * .18; hw = .70 + .13 if z < 1.24 else .83 * max(0, 1 - ((z - 1.24) / .96) ** 2) ** .62
                if abs(x) > hw + .09 and z < TE - .10: rough(x, -.02 + j * .18, z, .19, .165, .16)
    for p in cores:      # the dark hearts: the part below the break stays, the part above goes when its stones go
        m = p.mid(); z = .42 if m[0] > 1 else 1.08 if m[0] < -1 else .20
        if p.v[:, 2].min() > z: p.kind = 'heart'; out.append(p); continue
        for q in cut(p, (0, 0, z), (0, 0, 1)): q.kind = 'heart' if q.mid()[2] > z else 'foot'; out.append(q)
    # the door: each plank breaks in slanting pieces, iron and spikes stay on the piece they were nailed to
    planks, bits = [], []
    for p in door:
        d = p.v.max(0) - p.v.min(0)
        if d[2] > 1.2: L = [p]; [L.append(L.pop()) if False else None for _ in ()]; zs = sorted((RN.uniform(.55, .95), RN.uniform(1.25, 1.65))); rest = p
        else: bits.append(p); continue
        for z in zs:
            q = cut(rest, (rest.mid()[0], 0, z), (RN.choice((-1, 1)) * RN.uniform(.9, 2.2), RN.uniform(-.3, .3), 1)); q.sort(key=lambda a: a.mid()[2])
            if len(q) == 2: planks.append(q[0]); rest = q[1]
        planks.append(rest)
    iron = []
    for p in bits:
        if (p.v.max(0) - p.v.min(0))[0] > 1:      # a band of iron across the door: it tears where a plank ends
            rest = p
            for x in sorted(RN.sample([-.5, -.3, -.1, .1, .3, .5], 4)): q = sorted(cut(rest, (x, 0, 0), (1, 0, 0)), key=lambda a: a.mid()[0]); iron.append(q[0]); rest = q[-1]
            iron.append(rest)
        else: iron.append(p)
    bodies = [[p] for p in out + fill if p.kind != 'heart' and p.kind != 'foot']; nd = [[p] for p in planks]
    for p in iron: min(nd, key=lambda b: np.abs((b[0].mid() - p.mid()) * (2, .1, 1)).sum())[1:1] = [p]
    for b in nd: b[0].kind = 'door'
    wood = planks[0].mat; ws = [p.mat for p in planks]
    for k in range(120):      # splinters
        x, z = RN.uniform(-.68, .1), RN.uniform(.2, 1.9); L, w = RN.uniform(.06, .26), RN.uniform(.014, .036); v = [(a * w / 2 * (1 - .7 * (c > 0)), b * w * .7, c * L / 2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; g = RN.uniform(0, 3)
        v = [(x + p * math.cos(g) + r * math.sin(g), -.24 + q, z - p * math.sin(g) + r * math.cos(g)) for p, q, r in v]; bodies.append([Part(v, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], RN.choice(ws), False, None, 'splinter')])
    for k in range(130):      # chips of stone
        q = RN.random(); x, y, z = (RN.uniform(-1.9, -.75), -.64, RN.uniform(.4, 1.5)) if q < .35 else (RN.uniform(-.8, .8), -.36, RN.uniform(1.4, 2.3)) if q < .65 else (RN.uniform(1.1, 1.8), -.64, RN.uniform(.6, 2.3)); n = len(fill); a = RN.uniform(.035, .085); rough(x, y, z, a, a * RN.uniform(.6, 1), a * .8); c = fill.pop(); c.kind = 'chip'; bodies.append([c])
    bodies += nd
    for b in bodies:
        for p in b: p.body = b
    loose = [p for p in out if p.kind in ('heart', 'foot')]
    return bodies, loose


def axes(v, f):
    n = np.array([np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) for q in f]); l = np.linalg.norm(n, axis=1); return n[l > 1e-7] / l[l > 1e-7, None]


def fit(bodies, room=.004, least=.55):
    """The size (0..1) of the solid of each piece, so that no two are in each other at rest: otherwise they would burst apart."""
    from scipy.spatial import ConvexHull, cKDTree
    V = [np.concatenate([p.v for p in b]) for b in bodies]; C = np.array([v.mean(0) for v in V]); S = np.full(len(V), .97); H = []
    for v in V:
        try: h = ConvexHull(v, qhull_options='QJ'); e = np.unique(h.equations[:, :3].round(2), axis=0); H.append((v[h.vertices], e / np.linalg.norm(e, axis=1)[:, None]))
        except Exception: H.append((v, np.eye(3)))
    R = np.array([np.linalg.norm(v - c, axis=1).max() for v, c in zip(V, C)]); still = [b[0].kind in ('chip', 'splinter') for b in bodies]; pairs = [(i, j) for i, j in cKDTree(C).query_pairs(1.3) if np.linalg.norm(C[i] - C[j]) < R[i] + R[j] and not still[i] and not still[j]]; left = pairs
    for turn in range(14):
        hit = []
        for i, j in left:
            A = np.concatenate((H[i][1], H[j][1], [(C[j] - C[i]) / (np.linalg.norm(C[j] - C[i]) + 1e-9)])); a = ((H[i][0] - C[i]) * S[i] + C[i]) @ A.T; b = ((H[j][0] - C[j]) * S[j] + C[j]) @ A.T
            d = np.minimum(a.max(0) - b.min(0), b.max(0) - a.min(0)).min()
            if d > -room: hit.append((i, j, d))
        if not hit: break
        for i, j, d in hit:
            for q in ((i, j) if bodies[i][0].kind == bodies[j][0].kind else (i,) if bodies[i][0].kind == 'fill' else (j,) if bodies[j][0].kind == 'fill' else (i, j)): S[q] = max(least, S[q] - .035)
        left = pairs if turn % 3 == 2 else [(i, j) for i, j, d in hit]
    print('in each other', len(pairs), '->', len(hit), 'deepest', round(max([d for *_, d in hit] or [0]), 3), 'least size', S.min().round(2), 'mean', S.mean().round(2), flush=True); return S, hit


def settle(bodies):
    """Rubble that has no room goes; stones that truly lie in each other (ring and wall of the arch) hang together and fall as one."""
    S, hit = fit(bodies); gone = {i if bodies[i][0].kind == 'fill' else j for i, j, d in hit if d > .006 and 'fill' in (bodies[i][0].kind, bodies[j][0].kind)}; up = list(range(len(bodies)))
    def f(a):
        while up[a] != a: a = up[a]
        return a
    for i, j, d in sorted(hit, key=lambda h: -h[2]):
        if d > .012 and i not in gone and j not in gone and sum(1 for k in range(len(bodies)) if f(k) in (f(i), f(j))) < 6: up[f(j)] = f(i)
    new = {}
    for k, b in enumerate(bodies):
        if k not in gone: new.setdefault(f(k), []).extend(b)
    print('gone', len(gone), 'joined', len(bodies) - len(gone) - len(new)); bodies = list(new.values())
    for b in bodies:
        for p in b: p.body = b
    return bodies, fit(bodies)[0]
