"""Step 1 of the fall of the great hall (shot 8): takes the hall's own model (tools/blender/hallcourt.py, sabha_a4) apart into pieces for fall.cpp.

    python pieces.py <tools/blender of the game> <work folder>        writes pieces.txt (for fall.cpp) and pieces.npz (for draw.py)

The model is laid stone by stone, so every stone is a piece. The solid cores behind the facing become walls with a real thickness and are cut into cells, smaller
ones near the corner that gives way; where they break one sees brick. Pieces that belong together (a dome, a pillar) know it: they come off whole and break when they strike.
Units: 1 = a tile side. x right-down, -y left-down on the screen; the near corner of the hall is (+x, -y)."""
import sys, os
GAME, WORK = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); sys.path.insert(0, GAME); sys.argv = ['x', WORK, 'sabha_a4']
import bpy, bmesh, numpy as np
import hallcourt as HC, core, age4 as A4, age3 as A3
from core import *
from ruin import islands
RG = np.random.default_rng(5); CORNER = np.array([1.5, .35, 1.2])      # where it begins
TAGS = []; DEPTH = [0]


def tagged(mod, name, kind):
    """Remembers which vertices a call has laid, and where the thing stands."""
    f = getattr(mod, name)
    def g(S, *a, **k):
        i = len(S.v); old = set(bpy.data.objects); r = f(S, *a, **k); new = [o.name for o in bpy.data.objects if o not in old]; TAGS.append([kind, id(S), i, len(S.v), new, a[:2], S]); return r
    setattr(mod, name, g)


for m, n, k in ((A4, 'dome', 'dome'), (A4, 'chhatri', 'kiosk'), (A4, 'post', 'post'), (A3, 'column', 'post'), (A4, 'bangla', 'bangla'), (A4, 'cypress', 'plant'), (A4, 'basin', 'still'), (A4, 'garden', 'still'), (A4, 'steps', 'still')): tagged(m, n, k)
DONE = {}; _done = HC.H.Blocks.done
def done(self, m=None): o = _done(self, m); DONE[id(self)] = o.name; return o
HC.H.Blocks.done = done; A3.Stone.done = done
LIN = lambda h: np.array(lin(h)); BRICKS = [LIN(c) for c in ('#a8553d', '#9a4a35', '#b56349', '#8d4331', '#b87050')]; MORTAR = [LIN(c) for c in ('#c9a287', '#bb9279', '#d3b095')]


def box_mesh(lo, hi):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); lo, hi = np.array(lo), np.array(hi)
    for v in bm.verts: v.co = Vector(np.array(v.co) * (hi - lo) + (lo + hi) / 2)
    for f in bm.faces: f.material_index = 0
    return bm


def cells(lo, hi, size, fine):
    """A block cut into the cells of scattered points: the outside keeps its colour (0), the broken faces show brick (1)."""
    lo, hi = np.array(lo, float), np.array(hi, float); e = hi - lo; d0 = np.linalg.norm((lo + hi) / 2 - CORNER); P = []; n = 0
    while n < 9000:      # denser near the break
        n += 1; p = lo + RG.random(3) * e; d = np.linalg.norm(p - CORNER); s = fine + (size - fine) * min(1, d / 2.4)
        if all(np.linalg.norm(p - q) > s * .82 for q in P): P.append(p); n = max(0, n - 250)
        if len(P) > 400: break
    out = []; P = np.array(P)
    for i, p in enumerate(P):
        bm = box_mesh(lo, hi); q = P[np.argsort(np.linalg.norm(P - p, axis=1))[1:28]]
        for o in q:
            if not bm.verts: break
            nrm = Vector(o - p); c = Vector((o + p) / 2); g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=c, plane_no=nrm, clear_outer=True); cut = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
            if cut:
                for f in bmesh.ops.contextual_create(bm, geom=cut)['faces']: f.material_index = 1
        if len(bm.verts) >= 4:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.verts.index_update(); out.append((np.array([tuple(v.co) for v in bm.verts]), [tuple(v.index for v in f.verts) for f in bm.faces], [f.material_index for f in bm.faces]))
        bm.free()
    return out


def hollow(lo, hi, t=.17, roof=.14):
    """A solid core becomes four walls and a ceiling."""
    (a, b, c), (d, e, f) = lo, hi
    return [((a, b, c), (d, b + t, f - roof)), ((a, e - t, c), (d, e, f - roof)), ((a, b + t, c), (a + t, e - t, f - roof)), ((d - t, b + t, c), (d, e - t, f - roof)), ((a, b, f - roof), (d, e, f))]


# ------------------------------------------------------------------ the model
core.rnd.seed(4); g = scene(1000, 800, 400, 500); HC.THINGS['sabha_a4']['fn'](); bpy.context.view_layer.update()
mats = {}; PV, PF, PC, PM, PFM, TAG, ISL = [], [], [], [], [], [], []      # of every piece: points, faces, colour of each point, material, which faces are broken ones, tag
KNOWN = {'mat': []}
def mat_key(m):
    for k, v in MATS.items():
        if v == m: return k
    return None
shift = {}      # the hall is moved one tile back after it is built: tags hold places in its own frame, only ranges are used
tagof = {}
for n, (kind, s, i0, i1, new, at, _) in enumerate(TAGS):
    o = DONE.get(s)
    if o: tagof.setdefault(o, []).append((i0, i1, n))
    for q in new: tagof.setdefault(q, []).append((0, 10 ** 9, n))
parent = {}      # a dome inside a kiosk: the kiosk is its parent
for n, t in enumerate(TAGS):
    for k, u in enumerate(TAGS):
        if k != n and u[1] == t[1] and u[2] <= t[2] and u[3] >= t[3] and (u[2], u[3]) != (t[2], t[3]): parent[n] = k
CUT = 0
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o == g or not len(o.data.vertices): continue
    me = o.data; v = np.array([tuple(o.matrix_world @ x.co) for x in me.vertices]); F = [tuple(f.vertices) for f in me.polygons]; lab = islands(len(v), F); key = mat_key(me.materials[0]); K = lab.max() + 1; order = [[] for _ in range(K)]
    for i, f in enumerate(F): order[lab[f[0]]].append(f)
    col = None
    if 'col' in me.color_attributes: col = np.empty(len(v) * 4, np.float32); me.color_attributes['col'].data.foreach_get('color', col); col = col.reshape(-1, 4)[:, :3]
    idx = [[] for _ in range(K)]
    for i, l in enumerate(lab): idx[l].append(i)
    ranges = sorted(tagof.get(o.name, []), key=lambda r: r[1] - r[0]); smooth = bool(me.polygons[0].use_smooth)
    for k in range(K):
        I = np.array(idx[k]); vv = v[I]; lo, hi = vv.min(0), vv.max(0); e = hi - lo; tg = next((n for a, b, n in ranges if a <= I[0] < b), -1); back = {j: q for q, j in enumerate(I)}
        solid = len(I) == 8 and e.min() > .2 and hi[2] > .9 and e.max() > .3      # a core behind the facing
        if key and key[0] == '#5b4a3a' and not solid and e[2] > .5: solid = True; f_ = np.maximum(0, .07 - e) / 2; lo, hi = lo - f_, hi + f_      # the core of a thin wall has no thickness in the model
        if solid:
            big = e[:2].min() > .5; parts = hollow(lo, hi) if big else [(lo, hi)]; CUT += 1
            for a, b in parts:
                for cv, cf, cm in cells(a, b, .42, .22): PV.append(cv); PF.append(cf); PC.append(None); PM.append((key, False)); PFM.append(cm); TAG.append(tg); ISL.append(1)
        else: PV.append(vv); PF.append([tuple(back[j] for j in f) for f in order[k]]); PC.append(col[I] if col is not None else None); PM.append((key, smooth)); PFM.append(None); TAG.append(tg); ISL.append(0)
N = len(PV); lo = np.array([v.min(0) for v in PV]); hi = np.array([v.max(0) for v in PV]); mid = (lo + hi) / 2; ext = hi - lo; print('pieces', N, 'cores cut', CUT, 'tags', len(TAGS))

# ------------------------------------------------------------------ what belongs together
# still: the ground, the plinths, the steps, the beds: they stay. Everything else has a chunk (breaks off as one), a lump within it, and a name for what it is.
kinds = np.array([TAGS[t][0] if t >= 0 else '' for t in TAG]); top = np.where((mid[:, 1] > .0) & (abs(mid[:, 0]) < 1.85), .66, .33)       # top of the plinths: hall, wings
still = (hi[:, 2] < top) | (kinds == 'still') | ((kinds == 'plant'))
cloth = np.array([len(v) == 99 for v in PV])
side = mid[:, 1] > .0
chunk = np.full(N, -1); what = np.zeros(N, int); roots = np.array([t if t < 0 else parent.get(t, t) for t in TAG]); nxt = 0; WHATS = {'dome': 1, 'post': 2, 'kiosk': 3, 'bangla': 4}
for t in sorted(set(roots[roots >= 0])):
    s = (roots == t) & ~still
    if not s.any() or TAGS[t][0] not in WHATS: continue
    if TAGS[t][0] == 'post':      # a pillar buckles in the middle
        z = mid[s, 2]; h = (lo[s, 2].min() + hi[s, 2].max()) / 2; chunk[np.where(s)[0][z < h]] = nxt; chunk[np.where(s)[0][z >= h]] = nxt + 1; nxt += 2
    else: chunk[s] = nxt; nxt += 1
    what[s] = WHATS[TAGS[t][0]]
for n in range(N):      # the dome of a kiosk is a thing of its own within it
    if TAG[n] >= 0 and kinds[n] == 'dome' and what[n] == 3: what[n] = 5
rest = np.where((chunk < 0) & ~still)[0]; P = []; tries = 0      # the walls, eaves and floors: cells of scattered points
W = mid[rest].copy()
while tries < 6000:
    p = W[RG.integers(len(W))] + RG.normal(0, .05, 3); d = np.linalg.norm(p - CORNER); s = .30 + .32 * min(1, d / 2.6); tries += 1
    if all(np.linalg.norm(p - q) > s for q in P): P.append(p); tries = max(0, tries - 60)
P = np.array(P); lab = np.array([np.argmin(((P - w) ** 2).sum(1)) for w in W]); chunk[rest] = nxt + lab; nxt += len(P)
u = np.unique(chunk[~still], return_inverse=True)[1]; chunk[~still] = u; nC = u.max() + 1
# lumps: a few stones that still hold together after the first blow
lump = np.full(N, -1); nl = 0
for c in range(nC):
    I = np.where(chunk == c)[0]; m = max(1, int(round(ext[I].prod(1).sum() / .010))); m = min(m, max(1, len(I) // 5), 14)
    if what[I[0]] in (1, 3): m = max(3, min(6, len(I) // 14))      # a dome breaks like a shell, in a few large pieces
    S = mid[I][RG.choice(len(I), m, replace=False)]; q = np.array([np.argmin(((S - w) ** 2).sum(1)) for w in mid[I]])
    if (what[I] == 5).any(): q = np.where(what[I] == 5, q + m, q)
    q = np.unique(q, return_inverse=True)[1]; lump[I] = nl + q; nl += q.max() + 1
print('still', still.sum(), 'chunks', nC, 'lumps', nl)


def hull(v, n=18):
    """The outermost points in many directions: enough for the blow."""
    if len(v) <= n: return v
    k = np.arange(n * 2) + .5; ph = np.arccos(1 - 2 * k / (2 * n)); th = np.pi * (1 + 5 ** .5) * k; d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); return v[np.unique((v @ d.T).argmax(0))]


with open(os.path.join(WORK, 'pieces.txt'), 'w') as f:
    print(N, nC, nl, file=f)
    for n in range(N):
        h = hull(PV[n]); print(int(still[n]), chunk[n], lump[n], what[n], int(cloth[n]), len(h), ' '.join('%.4f %.4f %.4f' % tuple(p) for p in h), file=f)
import pickle
pickle.dump(dict(V=PV, F=PF, C=PC, M=PM, FM=PFM, still=still, chunk=chunk, lump=lump, what=what, cloth=cloth, mid=mid, lo=lo, hi=hi), open(os.path.join(WORK, 'pieces.pkl'), 'wb'))
