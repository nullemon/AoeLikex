"""The cast of the opening: our own soldiers, animals, houses and flags, each frozen in one pose and kept as a single mesh, ready to be set into a wide picture by the hundred.

    python3 tools/blender/opening_cast.py <castdir> <kind>:<movement>:<frame>[,<movement>:<frame>...]      elephant:walk:3,idle:0   (figures face +X)
    python3 tools/blender/opening_cast.py <castdir> flag:<name>[,<name>...]                                  a waving flag, pole foot at the origin, cloth towards +X
    python3 tools/blender/opening_cast.py <castdir> build:<module>.<function>[,...]                          a building of the game, e.g. build:age4.town
Each writes <castdir>/<name>.blend holding one object. What wears the player's colour takes the colour of the object instead (obj.color),
so one mesh can serve many houses. Used by opening.py through load().
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import bpy


def livery(m):
    """Whatever is magenta in this material shows the colour of the object that wears it."""
    if not m.use_nodes: return
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    if not b or N.get('livery'): return
    c = b.inputs['Base Color']; src = c.links[0].from_socket if c.links else None; v = tuple(c.default_value)
    if not src and not (max(v[0], v[2]) > .02 and v[1] < max(v[0], v[2]) * .45 and abs(v[0] - v[2]) < max(v[0], v[2]) * .3): return
    if src is None: r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = v; src = r.outputs[0]
    s = N.new('ShaderNodeSeparateColor'); L.new(src, s.inputs[0]); mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(s.outputs[0], mx.inputs[0]); L.new(s.outputs[2], mx.inputs[1])
    def M(op, a, b_):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, q in enumerate((a, b_)):
            if hasattr(q, 'links'): L.new(q, n.inputs[i])
            else: n.inputs[i].default_value = q
        return n.outputs[0]
    m0 = mx.outputs[0]; on = M('MULTIPLY', M('LESS_THAN', s.outputs[1], M('MULTIPLY', m0, .45)), M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', s.outputs[0], s.outputs[2]), 0), M('MULTIPLY', m0, .3))); on = M('MULTIPLY', on, M('GREATER_THAN', m0, .02))
    o = N.new('ShaderNodeObjectInfo'); k = N.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; L.new(o.outputs['Color'], k.inputs[0]); L.new(m0, k.inputs['Scale'])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.name = 'livery'; col = [i for i in x.inputs if i.type == 'RGBA']; L.new(on, x.inputs[0]); L.new(src, col[0]); L.new(k.outputs[0], col[1]); L.new(next(q for q in x.outputs if q.type == 'RGBA'), c)


def freeze(name, path, objs=None):
    """Joins everything that shows into one mesh with its materials and writes it to path/name.blend; the scene stays as it was."""
    s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); new = []
    for o in list(objs or bpy.data.objects):
        if o.type != 'MESH' or o.hide_render or o.is_shadow_catcher or (o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('hole')): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        if len(me.polygons): n = bpy.data.objects.new('p', me); s.collection.objects.link(n); new.append(n)
        else: bpy.data.meshes.remove(me)
    bpy.ops.object.select_all(action='DESELECT')
    for n in new: n.select_set(True)
    bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); n = new[0]; n.name = name; n.data.name = name
    for m in n.data.materials:
        if m: livery(m)
    bpy.data.libraries.write(os.path.join(path, name + '.blend'), {n}, fake_user=True, compress=True); k = len(n.data.polygons); bpy.data.objects.remove(n); print('cast', name, k, 'faces', flush=True)


_seen = {}
def load(path, name):
    """The mesh object of that name, linked nowhere yet: use obj.copy() for every place where it stands."""
    if name not in _seen or name not in bpy.data.objects:
        with bpy.data.libraries.load(os.path.join(path, name + '.blend')) as (a, b): b.objects = [a.objects[0]]
        _seen[name] = b.objects[0]
    return _seen[name]


def people(kind, frames):
    from core import scene
    import people as pe
    from mounted import Mounted
    MOUNTED = ('horseman', 'chariot', 'elephant', 'companion', 'alexander', 'ashoka', 'warelephant', 'cannon', *pe.RIDERS3)
    g = scene(100, 100, 50, 50); bpy.data.objects.remove(g); fr = pe.frames_of(kind); J = __import__('gunpowder').Cannon() if kind == 'cannon' else Mounted(kind) if kind in MOUNTED else pe.soldier(kind)
    for f in frames:
        a, i = f.split(':'); a_, i_, n, item, keys = next(q for q in fr if q[0] == a and q[1] == int(i))
        if kind in MOUNTED: J.pose(a_, i_, n, 0)
        else: pe.apply(J, pe.frame_pose(kind, a_, i_, n, keys), 0, a_, i_, item)
        bpy.context.view_layer.update(); freeze('%s_%s_%s' % (kind, a, i), sys.argv[1])


def flag(names):
    import flags as F, math
    from core import scene
    from mathutils import Matrix
    for q in names:
        g = scene(100, 100, 50, 50); bpy.data.objects.remove(g); n, _, ph = q.partition('@'); spec = F.FLAGS[n]; s, A, H, C, out, w = F.cloth(spec, False)
        F.sheet(s, A, H, C, w, float(ph or .12), spec.get('wind', 1) * 1.15, .01, 0); top = 0
        if spec.get('tassels'):
            for x, y in F.tips(out, w): a, d, o = F.wind(F.np.array(float(x)), F.np.array(float(y)), w, float(ph or .12), spec.get('wind', 1) * 1.15); F.tassel((F.RIGHT * float(a) + F.OUTW * float(o) + F.Vector((0, 0, -float(d)))) * .01, .03, spec['tassels'])
        F.finial(spec.get('head', 'pot'), .03, .026, None)
        for o in bpy.data.objects:
            if o.type == 'MESH': o.matrix_world = Matrix.Rotation(-math.pi / 4, 4, 'Z') @ o.matrix_world
        bpy.context.view_layer.update(); freeze('flag_' + n, sys.argv[1])


def build(names):
    import importlib, kit
    from core import scene
    for q in names:
        mod, fn = q.split('.'); M = importlib.import_module(mod); g = scene(100, 100, 50, 50); bpy.data.objects.remove(g); kit.pa.rnd.seed(4); getattr(M, fn)(); bpy.context.view_layer.update(); freeze(mod + '_' + fn, sys.argv[1])


if __name__ == '__main__':
    k, _, r = sys.argv[2].partition(':')
    {'flag': flag, 'build': build}.get(k, lambda a: people(k, a))(r.split(','))
