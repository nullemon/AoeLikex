"""The drawings of the stories in pen and ink. One figure after the other is modelled in Blender (opening_*.py, portrait.py) and kept as plain meshes and strands; ink.py draws them.
    python3 tools/blender/story_ink.py model <folder> hero          build one figure, keep it in <folder>/hero.npz
    python3 tools/blender/story_ink.py paint <folder> haldighati_1  paint it with brush and ink (brush.py): <folder>/haldighati_1_brush.png;  pen ... = with the pen (ink.py)"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
V3 = lambda *a: np.array(a, float)


def keep(path):
    """All meshes and strands of the present scene, in the world, with their names."""
    import bpy
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, T, N, C, G, names, H, R, HG, rings, off = [], [], [], [], [], [], [], [], [], None, 0
    for i in dg.object_instances:
        o = i.object; M = np.array(i.matrix_world)
        if o.name.startswith(('dust', 'mail_ring')) or o.type not in ('MESH', 'CURVES'): continue
        me = o.data; m = me.materials[0] if me.materials else None; nm = '%s|%s' % (o.name.split('.')[0], m.name.split('.')[0] if m else '')
        if o.type == 'CURVES':
            n = len(me.points); p = np.zeros(3 * n, np.float32); me.points.foreach_get('position', p); r = np.zeros(n, np.float32); me.points.foreach_get('radius', r); k = [c.points_length for c in me.curves]; H.append(p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); R += k; HG += [nm + ('|%.1f' % (r[0] * 1000) if nm.startswith('mark') else '')] * len(k); print('strands', nm, len(k), n, 'radius', r.mean()); continue
        n = len(me.vertices); v = np.zeros(3 * n, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
        if not len(t): continue
        if o.name.startswith('mail_places'): rings = v.reshape(-1, 4, 3) if rings is None else np.concatenate([rings, v.reshape(-1, 4, 3)]); print('rings', len(rings)); continue
        fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); nn = np.stack([sum(np.bincount(t[:, j], fn[:, k], n) for j in range(3)) for k in range(3)], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-20
        c = np.full((n, 3), .4, np.float32); a = me.color_attributes.get('c')
        if a and a.domain == 'POINT': q = np.zeros(4 * n, np.float32); a.data.foreach_get('color', q); c = q.reshape(-1, 4)[:, :3]
        V.append(v); T.append(t + off); N.append(nn); C.append(c.mean(1)); G.append(np.full(len(t), len(names))); names.append(nm); off += n; print('mesh', len(names) - 1, nm, n, 'height %.2f..%.2f' % (v[:, 2].min(), v[:, 2].max()), 'tone %.2f' % c.mean())
    f = np.float32; np.savez_compressed(path, V=np.concatenate(V).astype(f), T=np.concatenate(T).astype(np.int32), N=np.concatenate(N).astype(np.float16), C=np.concatenate(C).astype(np.float16), G=np.concatenate(G).astype(np.int16), names=np.array(names), H=np.concatenate(H).astype(f) if H else np.zeros((0, 3), f), R=np.array(R, np.int32), HG=np.array(HG), rings=(rings if rings is not None else np.zeros((0, 4, 3))).astype(f)); print('kept', path, os.path.getsize(path) >> 20, 'MB')


def lathe(prof, n=40):
    """A turned body: prof = (radius, height)."""
    p = np.array(prof, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.stack([p[:, :1] * np.cos(a), p[:, :1] * np.sin(a), np.repeat(p[:, 1:], n, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(n), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j + 1) % n; return V, np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], 1)


def drape(waist, long, body, seconds=2.4, nu=280, nv=26, pleats=36, wide=1., lay=.012, front=8., wind=(-.5, -.25, 0)):
    """The wide skirt of a riding coat: a sheet hung from the waist (centre, half length, half width) that falls over thighs, saddle and horse. body: (points, normals)."""
    from scipy.spatial import cKDTree; import opening_cloth as OC
    c, rx, ry = waist; a = np.radians(np.linspace(front, 360 - front, nu)); t = np.linspace(0, 1, nv); A, T = np.meshgrid(a, t, indexing='ij'); q = T * long; R_ = q * .93 * wide; wave = .030 * np.sin(pleats * A + 2 * np.sin(3 * A)) * np.clip(T * 3, .15, 1); P = np.stack([c[0] + (rx + R_) * np.cos(A), c[1] + (ry + R_) * np.sin(A), c[2] + .05 - q * .36 + wave], -1).reshape(-1, 3); C = OC.Cloth(P, .0006, 3); C.sheet(nu, nv, 0., 1e-3, .02); C.pin(np.arange(nu) * nv); C.drag = 2.5; V, N = body; K = cKDTree(V)
    def hit(P, old): d, i = K.query(P, workers=2); h = ((P - V[i]) * N[i]).sum(1); m = (h < lay) & (d < .16); P = P.copy(); P[m] += N[i[m]] * (lay - h[m])[:, None]; s = P[m] - old[m]; P[m] -= .45 * (s - (s * N[i[m]]).sum(1, keepdims=True) * N[i[m]]); return P
    C.hits = [hit]; w = OC.Wind(wind, .3, 5)
    for k in range(int(seconds * 24)): C.step(1 / 24, 8, w, None, 2)
    Q = OC.finer(C.P, nu, nv, 3); return Q.reshape(-1, 3), OC.grid_faces(*Q.shape[:2]), Q


def hero():
    """Maharana Pratap on Chetak. Dress after the picture by Raja Ravi Varma (died 1906): helmet with a turban wound round it, mail to the shoulders, long coat with a wide pleated skirt, sash with daggers, belt across the chest, shield on the back, tall spear."""
    import story_photo as P, portrait, opening_horse as HO, opening_army as OA, bpy
    import opening_land as LA
    from opening_film import flat_mesh
    from opening_elephant import rot, move, about
    g = np.random.RandomState(3)
    kept = []; Bust = portrait.Bust
    class Kept(Bust):
        def __init__(s, *a, **k): kept.append(s); s.M = k['M']; super().__init__(*a, **k)
    portrait.Bust = Kept; P.HANDS = {-1: ((.44, -.50, 1.12), (.16, -.08, 1)), 1: P.HANDS[1]}; sh = OA.shield; lance = OA.spear; OA.spear = lambda T, w, *a: lance(T, w, 2.42, None, .98); OA.shield = lambda T, w, r=.29, col='#2a1a12': sh(T, w, .36, col); stand = P.Still.pose
    def pose(s, t):      # the left foreleg lifted, the neck arched
        B = stand(s, t); B['armL'] = about(HO.BT, rot('y', -9)); B['foreL'] = B['armL'] @ about(HO.EL, rot('y', -44)); B['cannonL'] = B['foreL'] @ about(HO.KN, rot('y', 96)); B['hoofL'] = B['cannonL'] @ about(HO.FE, rot('y', 34)); return B
    P.Still.pose = pose; M = LA.stuffs(); p = P.Party(M); h = P.Waiting(P.HERO, coat=('#8d929b', '#33353b'), neck=7, head=12, turn=-4, look=-8, cell=.011, fine=.008, lance=False, wind=(-5.5, 2.2, .4)); P.hero_body(h, 0., M); e = h.sk[0].V; m = (e[:, 0] > .95) & (e[:, 0] < 1.07) & (e[:, 2] > 1.90); e[m, 1] += np.sign(e[m, 1]) * .26 * (e[m, 2] - 1.90)
    h.man.parts = [(n, V, F[:1] if n == 'coat_' else F, W, q, c) for n, V, F, W, q, c in h.man.parts]      # the skirt is hung anew below
    p.set(p.add(h, 'hero'), 0, 0, 0, first=True); b = kept[0]; f = b.figure; B = b.M; world = lambda V: np.asarray(V, float).reshape(-1, 3) * .01 @ B[:3, :3].T + B[:3, 3]; mat = lambda m: bpy.data.materials.get(m) or bpy.data.materials.new(m); new = lambda n, V, F, m='coat': flat_mesh(n, V, F, mat(m))
    # what the skirt falls upon
    VV, NN = [], []
    for st, V in zip(h.static(), h.at(0)):
        if st['mat'] == 'hair' or len(V) < 60 or st['name'] in ('rein', 'shield', 'rim', 'boss', 'coat_') or not len(st['F']): continue
        F = np.asarray(st['F']); V = np.asarray(V, float); T = np.vstack([F[:, :3], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.stack([sum(np.bincount(T[:, j], fn[:, k], len(V)) for j in range(3)) for k in range(3)], 1); u = np.linalg.norm(N, axis=1); g = u > 0; N = N[g] / u[g, None]; Q = V[g]; N = N if (N * (Q - Q.mean(0))).sum() > 0 else -N; VV.append(Q); NN.append(N); print('skirt lies on', st['name'], len(Q))
    c = world([[0, 0, 95.]])[0]; V, F, Q = drape((c, .135, .165), .66, (np.concatenate(VV), np.concatenate(NN)), wind=(-2.4, .3, 0)); new('jama', V, F)
    marks = [(Q[:, -4], .8), (Q[:, -8], .5)]
    # daggers in the sash, knobs and tassels of the spear (helmet, mail, belt and coat come from portrait.py)
    for o, d in ((V3(12.5, -6.5, 100), V3(.42, -.30, 1)), (V3(13, -2.5, 101), V3(.45, -.12, 1))): d = d / np.linalg.norm(d); at = (0, 1, 2, 6, 8.5, 9.5, 11); V, F, _ = portrait.sweep(o + d * np.linspace(0, 11, 24)[:, None], (0, 1, 0), lambda s_, a: (np.cos(a) * np.interp(s_, at, (2.2, 2.2, .8, 1.05, .8, 1.5, .3)), np.sin(a) * np.interp(s_, at, (.9, .9, .7, .9, .7, 1.4, .3))), 20); new('gold_hilt', world(V), F, 'gold')
    g = np.random.RandomState(3); fist = b.fist[-1]; put = lambda V: np.asarray(V) @ fist[:3, :3].T + fist[:3, 3]
    for z0, k in ((.30, .75), (.36, .6), (1.08, .8)): V, F = lathe([(.0155, -.02), (.024 * k, -.010), (.030 * k, 0), (.024 * k, .010), (.0155, .02)], 24); new('gold_knob', put(V + V3(0, 0, z0)), F, 'gold')
    for q, l in ((1.07, .17),): cu = bpy.data.hair_curves.new('tassel'); n = 90; t = np.linspace(0, 1, 7); L = np.array([put([[.016, 0, q]])[0] + np.stack([np.cos(k) * .035 * np.sin(1.4 * t) * u, np.sin(k) * .035 * np.sin(1.4 * t) * u, -l * t * (.8 + .4 * u)], 1) for k, u in zip(g.uniform(0, 6.28, n), g.uniform(.2, 1, n))]); cu.add_curves([7] * n); cu.points.foreach_set('position', L.astype(np.float32).ravel()); cu.points.foreach_set('radius', np.full(7 * n, .0006, np.float32)); cu.materials.append(mat('hair')); o = bpy.data.objects.new('tassel', cu); bpy.context.scene.collection.objects.link(o)
    # what a painter adds with a few strokes on Chetak: eye, nostril, mouth, cheek, the muscles of neck and shoulder; laid on the skin of the model
    st, V, R = h.static()[0], np.asarray(h.at(0)[0], float), h.sk[0].V.astype(float); fc = np.asarray(st['F']); fn = np.cross(V[fc[:, 1]] - V[fc[:, 0]], V[fc[:, 2]] - V[fc[:, 0]]); N = np.stack([sum(np.bincount(fc[:, j], fn[:, k], len(V)) for j in range(fc.shape[1])) for k in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; N = N if (N * (V - V.mean(0))).sum() > 0 else -N; from opening_elephant import spline; from scipy.spatial import cKDTree; K = cKDTree(R)
    for w, L in ((2.2, [(1.318, .040, 1.494), (1.340, .036, 1.490), (1.347, .034, 1.470), (1.333, .040, 1.458)]), (1.1, [(1.350, .012, 1.424), (1.318, .035, 1.430), (1.285, .042, 1.446), (1.258, .044, 1.458)]), (1.5, [(1.150, .05, 1.660), (1.122, .07, 1.603), (1.065, .075, 1.585), (1.008, .07, 1.615)]), (2.0, [(1.088, .06, 1.796), (1.098, .07, 1.816), (1.118, .07, 1.824), (1.138, .06, 1.812), (1.152, .06, 1.792)]), (.8, [(1.082, .06, 1.828), (1.112, .07, 1.840), (1.142, .06, 1.828)]), (.9, [(1.100, .06, 1.788), (1.120, .07, 1.783), (1.140, .06, 1.790)]), (.9, [(1.150, .06, 1.755), (1.195, .05, 1.690), (1.235, .045, 1.630)]), (.7, [(1.205, .05, 1.600), (1.245, .045, 1.548), (1.270, .042, 1.510)]),
                 (2.2, [(.98, .06, 1.66), (.88, .09, 1.51), (.77, .12, 1.36), (.70, .13, 1.24)]), (2.6, [(.50, .16, 1.40), (.60, .17, 1.25), (.655, .17, 1.12), (.62, .19, 1.00)]), (2.0, [(.40, .18, 1.02), (.46, .19, .93), (.53, .19, .90)]), (1.4, [(.50, .18, .86), (.515, .19, .74), (.525, .18, .62)]), (1.2, [(.530, .19, .520), (.555, .18, .485), (.545, .19, .455)]), (2.0, [(.757, .03, 1.22), (.765, .03, 1.10), (.735, .04, .98)]), (2.4, [(-.30, .25, 1.36), (-.24, .26, 1.20), (-.30, .24, 1.04), (-.36, .22, .93)]), (1.6, [(-.62, .22, 1.30), (-.52, .24, 1.14), (-.44, .23, .98)])):
        for sd in (1, -1): q = spline(np.array(L) * [1, sd, 1], 7)[:, :3]; i = K.query(q)[1]; marks.append((V[i] + N[i] * .006, w))
    for q, w in marks: cu = bpy.data.hair_curves.new('mark'); cu.add_curves([len(q)]); cu.points.foreach_set('position', np.asarray(q, np.float32).ravel()); cu.points.foreach_set('radius', np.full(len(q), w * .001, np.float32)); cu.materials.append(mat('hair')); o = bpy.data.objects.new('mark', cu); bpy.context.scene.collection.objects.link(o)


def riders():
    """His riders who wait behind him, for the pale distance."""
    import story_photo as P, opening_land as LA
    M = LA.stuffs(); p = P.Party(M); g = np.random.RandomState(12)
    for sd, x, y, t in ((0, -2.6, 3.2, 4), (1, -5.0, 1.2, -6), (5, -4.2, 6.6, 8), (6, -8.2, 3.0, -4)): i = p.add(P.Waiting(sd, neck=g.uniform(-2, 6), head=8, turn=g.uniform(-12, 12), look=g.uniform(-15, 15), lance=sd != 1, cell=.018), 'hero'); p.set(i, x, y, 0, t, first=True)


if __name__ == '__main__':
    A = sys.argv[1:]; os.makedirs(A[1], exist_ok=True)
    if A[0] == 'model': sys.argv = [sys.argv[0], A[1], 'ink']; import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); globals()[A[2]](); keep(os.path.join(A[1], A[2] + '.npz'))
    elif A[0] == 'pen': import ink; ink.PICTURES[A[2]](A[1])
    else: import brush; brush.PICTURES[A[2]](A[1])
