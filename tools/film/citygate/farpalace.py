"""The palace of palace6.py far off, much bigger and higher above a wide town (the owner, 29 December: "The palace should be very big compared to the commoner's house, and palace should be far off").
palace6.py stays as it is; everything it has built is carried to its new place here: K times as big, the garden before it shorter, the town climbing towards it.

    import farpalace as FAR          FAR.build(mats, Works) in place of P6.build; FAR.rise, FAR.free, FAR.X_TOWN, FAR.FX, FAR.SUN_AT, FAR.place(x, y, z) for things that stood in the old place
"""
import numpy as np
import palace6 as P6
K, KC, XS, XP, Z0 = 3.2, 2.1, 240., 800., 28.          # how much bigger; the same for the length of the garden; where the old palace begins, and where that comes to lie; height of the foot of the terrace
def fx(x): x = np.asarray(x, float); return XP + np.where(x < XS, KC, K) * (x - XS)
def bx(x): x = np.asarray(x, float); return XS + (x - XP) / np.where(x < XP, KC, K)
def fz(z): return Z0 + K * (np.asarray(z, float) - P6.LOW)
def place(x, y, z): return float(fx(x)), K * y, float(fz(z))
X_TOWN, FX, SUN_AT = float(fx(P6.X_TOWN)), float(fx(P6.FX)), float(fz(P6.SUN_AT))
def rise(x):
    """The town climbs slowly towards the palace."""
    x = np.asarray(x, float); a, b = P6.sm(x, 60, X_TOWN + 20), P6.sm(x, X_TOWN, XP + 80.); q = float(fz(P6.park(118.))); return q * a + (Z0 - q) * b
SMOKE = ((285., -46.), (330., 120.), (395., -118.), (430., 172.), (250., 64.), (452., -222.), (505., 262.))          # the small houses with a morning fire: the town leaves them room
SQUARE = 72.          # an open place before the water, so that the eye finds the canal over the roofs
_g = np.random.RandomState(12); TREES = []
while len(TREES) < 40:          # single trees among the houses, more at the sides than in the middle; the town leaves them room
    _x = _g.uniform(150., X_TOWN - SQUARE - 6); _y = _g.choice((-1, 1)) * (22. + (.46 * _x - 16.) * _g.rand() ** .75)
    if min([abs(_x - a) + abs(_y - b) for a, b in [*TREES, *SMOKE]]) > 20.: TREES.append((_x, _y))
_old = P6.free
def free(x, y): x0, y0 = float(bx(x)), y / K; return (X_TOWN - SQUARE < x < X_TOWN and abs(y) < 95 + 12 * np.sin(x / 9.)) or (X_TOWN - 6 < x < fx(440) and abs(y0) < P6.side(x0) + 2) or (x0 > 318 and abs(y0) < .33 * x0) or x > 1900 or any(abs(x - a) < 5. and abs(y - b) < 6. for a, b in SMOKE) or any(abs(x - a) < 3.2 and abs(y - b) < 3.2 for a, b in TREES)
def own(x, y): return (1 - P6.sm(x, 330, 400)) * (1 - P6.sm(np.abs(y) - np.interp(x, (250, 262), (74., 104.)), 0, 5))


def carry(new, mats):
    import bpy
    from mathutils import Matrix
    bpy.context.view_layer.update(); done = set(); n = [0, 0, 0]
    for o in new:
        M = np.array(o.matrix_world)
        if o.type == 'LIGHT':
            if o.data.type != 'SUN':
                o.matrix_world = Matrix.Translation(place(*M[:3, 3])) @ Matrix(M.tolist()).to_3x3().to_4x4(); o.data.energy *= K * K
                if o.data.type == 'AREA': o.data.size *= K
                else: o.data.shadow_soft_size *= K
                n[2] += 1
        elif o.type == 'MESH' and np.allclose(M, np.eye(4)) and o.data.name not in done:
            done.add(o.data.name); me = o.data; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float); x, y, z = V.T; w = fz(z)
            if o.name.startswith('park'): k = own(x, y); w = np.where((x > 640) & (x < 1290), 8., w * k + rise(fx(x)) * (1 - k))
            me.vertices.foreach_set('co', np.stack([fx(x), K * y, w], 1).astype(np.float32).ravel()); me.update(); n[0] += 1
        elif o.type == 'MESH':
            x, y, z = M[:3, 3]; k = float(own(x, y)); s = K if x >= XS and abs(y) < 98 else 1.7; o.matrix_world = Matrix.Translation((float(fx(x)), K * y, float(fz(z)) * k + float(rise(fx(x))) * (1 - k))) @ Matrix(M.tolist()).to_3x3().to_4x4() @ Matrix.Scale(s, 4); n[1] += 1
    for m in mats:          # patterns that follow the place in the world keep to the old measures
        N, L = m.node_tree.nodes, m.node_tree.links
        for q in list(N):
            if q.type == 'BUMP' and not q.inputs['Distance'].links: q.inputs['Distance'].default_value *= K
            if q.type != 'NEW_GEOMETRY' or not q.outputs['Position'].links: continue
            to = [l.to_socket for l in q.outputs['Position'].links]
            def f(op, a, b, c=None):
                e = N.new('ShaderNodeMath'); e.operation = op
                for i, v in enumerate((a, b, c)):
                    if v is None: continue
                    if hasattr(v, 'links'): L.new(v, e.inputs[i])
                    else: e.inputs[i].default_value = v
                return e.outputs[0]
            s = N.new('ShaderNodeSeparateXYZ'); L.new(q.outputs['Position'], s.inputs[0]); d = f('SUBTRACT', s.outputs[0], XP); c = N.new('ShaderNodeCombineXYZ')
            L.new(f('ADD', f('ADD', f('DIVIDE', f('MAXIMUM', d, 0.), K), f('DIVIDE', f('MINIMUM', d, 0.), KC)), XS), c.inputs[0]); L.new(f('DIVIDE', s.outputs[1], K), c.inputs[1]); L.new(f('ADD', f('DIVIDE', f('SUBTRACT', s.outputs[2], Z0), K), P6.LOW), c.inputs[2]); [L.new(c.outputs[0], t) for t in to]
    print('palace carried:', n[0], 'meshes', n[1], 'plants', n[2], 'lamps', flush=True)


def build(mats, Works):
    import bpy
    a, b = set(bpy.data.objects), set(bpy.data.materials); P6.build(mats, Works); carry([o for o in bpy.data.objects if o not in a], [m for m in bpy.data.materials if m not in b and m.node_tree])
