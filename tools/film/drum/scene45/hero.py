"""The young rider finished (stage 2) and moved. `python hero.py ride5` once after ride1.py, `python hero.py cmd4` after cmd1.py: HERO_TMP/<name>.blend. In the scene everything he wears is carried by the cloth that was simulated."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seat as ST; from seat import *
sys.path.insert(0, ST.S2)
import scipy.spatial as sp, common
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
EX = 'expression/units/caucasian/'
LOOK = dict(ride5={'eyebrows-left-down': .62, 'eyebrows-right-down': .55, 'eye-left-slit': .16, 'eye-right-slit': .16, 'mouth-compression': .35, 'nose-left-dilatation': .5, 'nose-right-dilatation': .5}, mah4={'eyebrows-left-down': .25, 'eyebrows-right-down': .25, 'eye-left-slit': .2, 'eye-right-slit': .2}, cmd4={'eyebrows-left-down': .55, 'eyebrows-right-down': .60, 'eye-left-slit': .26, 'eye-right-slit': .22})      # resolve; the mouth stays shut
BLINK = dict(ride5=(422, 487, 531), cmd4=(349, 398), mah4=(341, 377, 415))      # pictures in which the lids are down
def lids(x):
    """0 open, 1 shut; x: pictures since the lid is down: quickly shut, slower open"""
    return max(0., 1 - abs(x) / (2.2 if x < 0 else 4.)) ** .8 if -2.2 < x < 4 else 0.
def finish(who='ride5'):
    import runpy, bpy; from mathutils import Matrix
    f = common.TMP + who + '_1.blend'; D = np.load(common.TMP + who + '.npz'); bpy.ops.wm.open_mainfile(filepath=f); a = bpy.data.objects['rig']; a.hide_viewport = False; a.animation_data_clear(); B = dict(zip([str(q) for q in D['names']], D['bones'][0].astype(float)))      # the bones stand as in the first picture kept, like the clothes
    P = {b.name: Matrix(B[b.name].tolist()) @ b.bone.matrix_local for b in a.pose.bones}
    for b in a.pose.bones: p = b.parent; b.matrix_basis = (b.bone.convert_local_to_pose(P[b.name], b.bone.matrix_local, parent_matrix=P[p.name], parent_matrix_local=p.bone.matrix_local, invert=True) if p else b.bone.convert_local_to_pose(P[b.name], b.bone.matrix_local, invert=True))
    bpy.context.view_layer.update(); print('bones set back, off by', max((b.matrix.translation - P[b.name].translation).length for b in a.pose.bones), flush=True); a.hide_viewport = True; bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
    import men; __import__('ride1' if who == 'ride5' else 'cmd1'); T = men.MEN[who]['shape'] = dict(men.MEN[who]['shape']); T['targets'] = {**T['targets'], **{EX + k: v for k, v in LOOK[who].items()}}; sys.argv = ['stage2.py', who]; os.environ['OUTB'] = common.TMP + who + '.blend'; runpy.run_path(os.path.join(ST.S2, 'stage2.py'), run_name='__main__')


class Wrap:
    """points that keep their place beside the nearest triangle of a moving surface; a few triangles share each point, so that nothing tears"""
    def __init__(s, V, T, P, n=3):
        c = V[T].mean(1); d, i = sp.cKDTree(c).query(P, k=12); best = np.zeros(d.shape)
        A, B, C = V[T[i, 0]], V[T[i, 1]], V[T[i, 2]]; b = s.bary(A, B, C, P[:, None]); q = np.clip(b, 0, None); q /= q.sum(-1, keepdims=True); foot = A * q[..., :1] + B * q[..., 1:2] + C * q[..., 2:]; dd = np.linalg.norm(P[:, None] - foot, axis=-1); o = np.argsort(dd, 1)[:, :n]; s.T = T[np.take_along_axis(i, o, 1)]; dd = np.take_along_axis(dd, o, 1); w = np.exp(-((dd - dd[:, :1]) / .002)) + 1e-9; s.w = (w / w.sum(1, keepdims=True)).astype('f'); s.b = np.take_along_axis(q, o[..., None], 1).astype('f'); F, f = s.fr(V); s.o = np.einsum('nkji,nkj->nki', F, P[:, None] - f).astype('f')
    @staticmethod
    def bary(A, B, C, P):
        a, b, p = B - A, C - A, P - A; d00, d01, d11 = (a * a).sum(-1), (a * b).sum(-1), (b * b).sum(-1); d20, d21 = (p * a).sum(-1), (p * b).sum(-1); m = d00 * d11 - d01 * d01 + 1e-18; v, w = (d11 * d20 - d01 * d21) / m, (d00 * d21 - d01 * d20) / m; return np.stack([1 - v - w, v, w], -1)
    def fr(s, V):
        A, B, C = V[s.T[..., 0]], V[s.T[..., 1]], V[s.T[..., 2]]; n = unit(np.cross(B - A, C - A)); x = unit(B - A); return np.stack([x, np.cross(n, x), n], -1), A * s.b[..., :1] + B * s.b[..., 1:2] + C * s.b[..., 2:]
    def __call__(s, V): F, f = s.fr(V); return ((f + np.einsum('nkij,nkj->nki', F, s.o)) * s.w[..., None]).sum(1)


def calm(P0, P, m, w=5.):
    """a hanging band of m rows: every row keeps its own form and only turns and shifts, softly from row to row"""
    A, B = P0.reshape(m, -1, 3), P.reshape(m, -1, 3); a, b = A.mean(1), B.mean(1); u, _, v = np.linalg.svd(np.einsum('mki,mkj->mij', A - a[:, None], B - b[:, None])); d = np.sign(np.linalg.det(u @ v)); u[:, :, 2] *= d[:, None]; Rm = u @ v; i = np.arange(m); K = np.exp(-((i[:, None] - i[None]) / w) ** 2); K /= K.sum(1, keepdims=True); sh = b - a; sh = K @ sh; u, _, v = np.linalg.svd(np.einsum('mn,nij->mij', K, Rm)); return ((A - a[:, None]) @ (u @ v) + (a + sh)[:, None]).reshape(-1, 3)


class Man:
    def __init__(s, OF, who='ride5'):
        import bpy; from mathutils import Matrix
        s.OF = OF; s.who = who; import mh; d = np.zeros((13380, 3)); s.lid_i = None
        for sd in ('left', 'right'): i, x = mh.target(EX + 'eye-%s-closure' % sd); m = i < 13380; d[i[m]] += x[m]
        s.lid_i = np.flatnonzero(np.abs(d).sum(1) > 0); s.lid_d = d[s.lid_i]; D = np.load(common.TMP + who + '.npz'); s.D = {k: D[k] for k in D.files}; s.first = int(D['first']); s.G = D['G'].astype(float); s.names = [str(q) for q in D['names']]; s.objs = []; ref = {k: s.D[k][0].astype(float) for k in ('body', 'coat', 'skirt', 'trousers')}
        with bpy.data.libraries.load(common.TMP + who + '.blend') as (a, b): b.objects = [n for n in a.objects]
        O = [o for o in b.objects if o and o.type in ('MESH', 'CURVES')]
        if who == 'mah4':      # his legs are behind the ears; what would stick out of the elephant's neck stays away
            for o in O[:]:
                if o.name.startswith(('shoe', 'sole', 'hem', 'hs', 'fin_trousers', 'tail', 'pouch', 'flap')): O.remove(o)
        [bpy.context.scene.collection.objects.link(o) for o in O]; bpy.context.view_layer.update()
        tri = {}
        for k in ('coat', 'skirt', 'trousers'): f = np.array([list(p.vertices) for p in bpy.data.objects['fin_' + k].data.polygons]); tri[k] = np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]] if f.ndim == 2 else None
        f = s.D['faces_body']; tri['body'] = np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]]; s.src = {}; off = 0; al = []
        for k in ('coat', 'skirt', 'trousers'): al.append(tri[k] + off); off += len(ref[k])
        tri['dress'] = np.concatenate(al); ref['dress'] = np.concatenate([ref[k] for k in ('coat', 'skirt', 'trousers')]); s.tri = tri; hb = s.D['bones'][0][s.names.index('head')].astype(float); rep = {}
        for o in O:
            nm = o.name.split('.')[0]; me = o.data; W = np.array(o.matrix_basis); cur = o.type == 'CURVES'; n = len(me.points) if cur else len(me.vertices)
            P = np.zeros(n * 3, 'f'); (me.attributes['position'].data.foreach_get('vector', P) if cur else me.vertices.foreach_get('co', P)); P = P.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; o.matrix_world = Matrix(np.eye(4).tolist()); how = None
            if who == 'ride5' and nm.startswith(('hem', 'hs')): me.vertices.foreach_set('co', P.astype('f').ravel()); s.open_hem(o, P)
            if nm.startswith(('shoe', 'sole')): how = 'foot.' + ('L' if P[:, 0].mean() > 0 else 'R')
            elif nm.startswith(('fin_body', 'arm', 'nail')) or nm in ('fur', 'hands'): how = Wrap(ref['body'], tri['body'], P); src = 'body'
            else:
                if cur or nm.startswith(('turban', 'eye', 'crown', 'wind', 'drops', 'sweat')): how = 'head'
                else: how = Wrap(ref['dress'], tri['dress'], P); src = 'dress'
            rep.setdefault(how if isinstance(how, str) else src, []).append(nm)
            if isinstance(how, str): A = np.array(W); s.objs.append((o, how, A))
            else:
                me.vertices.foreach_set('co', P.astype('f').ravel()); s.objs.append((o, how, (src, s.OF.Mover(o), (P.copy(), next((m for m in (70, 60, 50, 46, 40) if n % m == 0), 1)) if nm in ('tail3', 'tail4') else None)))
        for m in bpy.data.materials:      # the bright sky in the wet eye lies on it like milk (figure/day.py)
            if m.name.startswith('cornea'):
                for n in m.node_tree.nodes:
                    if n.type == 'MATH' and n.operation == 'MULTIPLY' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type == 'FRESNEL': n.inputs[1].default_value = .05
        print('hero parts', {k: sorted(set(v)) for k, v in rep.items()}, flush=True)
    def open_hem(s, o, P):
        """where the coat is slit, border and stitches are open as well"""
        import bmesh
        V = s.D['skirt'][0]; n = 360; last = V[-n:]; gaps = [(last[i], last[i + 1]) for i in (0, 180)]; bm = bmesh.new(); bm.from_mesh(o.data); bad = []
        for a, b in gaps:
            m, r = (a + b) / 2, np.linalg.norm(a - b) / 2; u = (b - a) / (2 * r + 1e-9); bad += [f for f in bm.faces if abs((np.array(f.calc_center_median()) - m) @ u) < r * .97 and np.linalg.norm(np.array(f.calc_center_median()) - m) < r + .05]
        bmesh.ops.delete(bm, geom=list(set(bad)), context='FACES'); bm.to_mesh(o.data); bm.free()
    def to(s, pic, place=None):
        """place: where he stands in this picture and in the next (4x4); else in the saddle"""
        from mathutils import Matrix
        G = place or (s.G, s.G); k = min(pic - s.first, len(s.D['body']) - 2); q = [{x: s.D[x][k + i].astype(float) for x in ('body', 'coat', 'skirt', 'trousers')} for i in (0, 1)]
        for i, a in enumerate(q):
            w = max(lids(pic + i - b) for b in BLINK[s.who]); j = s.names.index('head')
            if w: a['body'][s.lid_i] += w * s.lid_d @ s.D['bones'][k + i][j][:3, :3].T.astype(float)
        for a in q: a['dress'] = np.concatenate([a['coat'], a['skirt'], a['trousers']])
        s.now = q; B = [s.D['bones'][k + i].astype(float) for i in (0, 1)]; B0 = s.D['bones'][0].astype(float)
        for o, how, x in s.objs:
            if isinstance(how, str): j = s.names.index(how); r0 = np.eye(4) if how.startswith('foot') else np.linalg.inv(B0[j]); s.OF.rail(o, [g @ b[j] @ r0 @ x for g, b in zip(G, B)])
            else:
                src, mv, band = x; w = [how(z[src]) for z in q]; w = [calm(band[0], v, band[1]) for v in w] if band else w; a, b = (v @ g[:3, :3].T + g[:3, 3] for g, v in zip(G, w)); mv.to(a, b)
if __name__ == '__main__': finish(*sys.argv[1:2])
