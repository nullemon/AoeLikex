"""A finished man has 650,000 points of skin, most of them under his coat: only head, neck and hands stay (two men took 7 GB while drawing).     python thin.py cmd4 mah4 ride5      HERO_TMP/<name>.blend; the whole one is kept as <name>_full.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seat as ST; from seat import *
sys.path.insert(0, ST.S2); import bpy, bmesh, common
for who in sys.argv[1:]:
    f, g = common.TMP + who + '.blend', common.TMP + who + '_full.blend'
    if not os.path.exists(g): os.replace(f, g)
    bpy.ops.wm.open_mainfile(filepath=common.TMP + who + '_1.blend'); D = np.load(common.TMP + who + '.npz'); names = [str(q) for q in D['names']]; B = D['bones'][0].astype(float); rig = bpy.data.objects['rig']; at = lambda n: (B[names.index(n)] @ np.append(np.array(rig.data.bones[n].head_local), 1))[:3]; W = [at('wrist.L'), at('wrist.R')]; neck = at('neck01')
    bpy.ops.wm.open_mainfile(filepath=g); o = bpy.data.objects['fin_body']; X = np.array(o.matrix_basis); n = len(o.data.vertices); P = np.zeros(n * 3, 'f'); o.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3) @ X[:3, :3].T + X[:3, 3]; keep = np.min([np.linalg.norm(P - w, axis=1) for w in W], 0) < .25; keep |= (P[:, 2] > neck[2] - .14) & (np.hypot(P[:, 0] - neck[0], P[:, 1] - neck[1]) < .26)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.flatnonzero(~keep)], context='VERTS'); bm.to_mesh(o.data); bm.free(); print(who, 'skin', n, '->', len(o.data.vertices), flush=True); bpy.ops.wm.save_as_mainfile(filepath=f, compress=False)
