"""N=400 python3 icon.py PLAIN out.png [SIZE]   the simplified sign, lit from the front for icons, on a clear ground"""
import sys, os, math, numpy as np, bpy
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import emblem as m
P = int(sys.argv[1]); m.field(P); C, W = m.cavity(); H, M = m.H, m.M; x, z = np.meshgrid(m.ax, m.ax); D = np.maximum(m.DB, 50 - np.hypot(x, z)); col, met, rough = m.colours(M, C, W, x, z)
k = {1: 1., 2: .8, 3: .6}[P]; col = np.where((np.isin(M, (1, 2, 3)))[..., None], col * k + (1 - k) * np.array([1., .62, .17]), col); red = np.isin(M, (4, 7, 8)); col[red] = {1: (.36, .010, .006), 2: (.30, .006, .006), 3: (.20, .003, .005)}[P] if P > 1 else col[red]; met = np.where(M == 0, 0, met); col[M == 0] = (.030, .008, .006)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; keep = D > 0; g = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]; n = H.shape[0]; idx = np.arange(n * n).reshape(n, n); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1)[g]; u = np.zeros(n * n, bool); u[q] = True; q = (np.cumsum(u) - 1)[q].astype(np.int32); V = np.c_[x.ravel(), -H.ravel() * 1.15, z.ravel()][u].astype(np.float32) / 100
me = bpy.data.meshes.new('s'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col.reshape(-1, 3)[u], np.ones(len(V))].astype(np.float32).ravel())
for nm, v in (('met', met), ('rough', np.where(met > .5, rough + .08, .45))): a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.ravel()[u].astype(np.float32))
ob = bpy.data.objects.new('s', me); sc.collection.objects.link(ob); mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .2
for nm, s, o in (('col', 'Base Color', 'Color'), ('met', 'Metallic', 'Fac'), ('rough', 'Roughness', 'Fac')): t = nt.nodes.new('ShaderNodeAttribute'); t.attribute_name = nm; nt.links.new(t.outputs[o], b.inputs[s])
me.materials.append(mt)
def lamp(kind, loc, e, size, c):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = c; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'SUN': l.angle = size
    else: l.shape = 'RECTANGLE'; l.size, l.size_y = size
lamp('SUN', (-.6, -1.3, 1.), 5., .12, (1, .90, .74)); lamp('AREA', (-1.2, -2.6, 2.2), 95, (2.4, 1.6), (1, .93, .80)); lamp('AREA', (2.2, -1.6, -.2), 26, (.6, 2.4), (1, .62, .35))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[0].default_value = (.60, .46, .32, 1); bg.inputs[1].default_value = .8
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; X0, X1, Z0, Z1 = V[:, 0].min(), V[:, 0].max(), V[:, 2].min(), V[:, 2].max(); cam.ortho_scale = max(X1 - X0, Z1 - Z0) * 1.012; o = bpy.data.objects.new('c', cam); o.location = ((X0 + X1) / 2, -3, (Z0 + Z1) / 2); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
S = int(sys.argv[3]) if len(sys.argv) > 3 else 768; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = S; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -.35; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = os.path.abspath(sys.argv[2]); bpy.ops.render.render(write_still=True)
