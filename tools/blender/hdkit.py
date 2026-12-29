"""Symbols of the panel in HD: smooth, one thing in each picture, one dark outline. Modelled in Blender, seen straight from the front (x right, y up, z to us), light from the upper left.
Every part belongs to a group (g); between groups runs a thin dark line, round the whole shape a thick one."""
import bpy, math, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
IVORY, GOLD, RED, STEEL, BLUE, DARK, GREEN, WOOD, SKIN, STONE = '#f8ecd0', '#f8a812', '#d01c10', '#9fc0dc', '#1f68b4', '#23140c', '#2fae2c', '#94501c', '#bd6f38', '#e8cf98'
INK = (30, 17, 10); S = 768
lin = lambda h: tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 24; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 3)); s.cycles.use_denoising = False; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = S; s.view_settings.view_transform = 'Standard'; s.render.image_settings.color_mode = 'RGBA'
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.data.type = 'ORTHO'; c.data.ortho_scale = 2.7; c.location = (0, 0, 10); s.collection.objects.link(c); s.camera = c
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .97, .92, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
    for loc, e, size in (((-4, 5, 6), 330, 2.5), ((5, -3, 6), 40, 5)):
        l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.energy = e; l.data.size = size; l.location = loc; s.collection.objects.link(l); import mathutils; l.rotation_euler = (mathutils.Vector((0, 0, 0)) - l.location).to_track_quat('-Z', 'Y').to_euler()
M = {}
def mat(c, rough=.42, metal=0.):
    k = (c, rough, metal)
    if k not in M or M[k].name not in bpy.data.materials:
        m = bpy.data.materials.new('m%d' % len(M)); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; M[k] = m
    return M[k]
def put(me, c, g, rough=.42):
    o = bpy.data.objects.new('o', me); me.materials.append(mat(c, rough)); o['g'] = g; bpy.context.scene.collection.objects.link(o); return o
def T(a=0, dx=0, dy=0, s=1.): c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); return lambda P: [(dx + s * (c * x - n * y), dy + s * (n * x + c * y)) for x, y in P]
def smooth(P, n=10, closed=True):
    P = np.array(P, float); N = len(P); o = []
    for i in range(N if closed else N - 1):
        a, b, c, d = (P[(i + k) % N] if closed else P[min(max(i + k, 0), N - 1)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False): o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o if closed else o + [tuple(P[-1])]
def slab(P, c, g=0, z=0., h=.14, bev=.045, rough=.42, holes=()):
    """A flat piece with round edges."""
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    for Q in (P, *holes): sp = cu.splines.new('POLY'); sp.points.add(len(Q) - 1); sp.use_cyclic_u = True; [setattr(p, 'co', (*q, 0, 1)) for p, q in zip(sp.points, Q)]
    cu.extrude = max(h / 2 - bev, .001); cu.bevel_depth = bev; cu.bevel_resolution = 4; cu.offset = -bev; o = bpy.data.objects.new('o', cu); cu.materials.append(mat(c, rough)); o.location.z = z; o['g'] = g; bpy.context.scene.collection.objects.link(o); return o
def ring(c, r, n=64, a0=0, a1=360): return [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in (np.linspace(a0, a1, n, endpoint=a1 - a0 < 360))]
def disc(c, r, col, g=0, z=0., h=.14, bev=.045, **k): return slab(ring(c, r), col, g, z, h, bev, **k)
def box(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def ball(c, r, col, g=0, k=(1, 1, 1), rough=.42, rot=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=c, rotation=(0, 0, math.radians(rot))); o = bpy.context.object; o.scale = k; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.data.materials.append(mat(col, rough)); o['g'] = g; return o
def tube(P, r, col, g=0, z=0., closed=False, rough=.42):
    """A round rod along points; r: one radius or one for each point."""
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1); R = [r] * len(P) if np.isscalar(r) else r; m = max(R)
    for p, q, w in zip(sp.points, P, R): p.co = (q[0], q[1], z + (q[2] if len(q) > 2 else 0), 1); p.radius = w / m
    sp.use_cyclic_u = closed; cu.bevel_depth = m; cu.bevel_resolution = 8; cu.use_fill_caps = True; o = bpy.data.objects.new('t', cu); cu.materials.append(mat(col, rough)); o['g'] = g; bpy.context.scene.collection.objects.link(o)
    if not closed: [ball((q[0], q[1], z + (q[2] if len(q) > 2 else 0)), w * .999, col, g, rough=rough) for q, w in ((P[0], R[0]), (P[-1], R[-1]))]
    return o
def lathe(prof, col, g=0, at=(0, 0, 0), rough=.35, n=72):
    """Turned round the upright axis: (radius, height) from below to above."""
    V, F = [], []
    for r, y in prof: V += [(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + y, at[2] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for j in range(len(prof) - 1): F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    me = bpy.data.meshes.new('l'); me.from_pydata(V, [], F); me.update(); [setattr(p, 'use_smooth', True) for p in me.polygons]; return put(me, col, g, rough)
def arrow(a, b, w=.17, head=.38, long=.42):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array((-d[1], d[0])); k = b - d * long; return [tuple(q) for q in (a + n * w, k + n * w, k + n * head, b, k - n * head, k - n * w, a - n * w)]
def arcarrow(r, w, a0, a1, head=.30, long=34, c=(0, 0)):
    """A thick arrow along a circle, from a0 to a1 degrees (clockwise when a1 < a0)."""
    s = 1 if a1 > a0 else -1; e = a1 - s * long; f = lambda q, a: (c[0] + q * math.cos(math.radians(a)), c[1] + q * math.sin(math.radians(a))); A = np.linspace(a0, e, 40); return [f(r + w, a) for a in A] + [f(r + head, e), f(r, a1 + s * 4), f(r - head, e)] + [f(r - w, a) for a in A[::-1]]
def shot(path, fit=True, fill=.905, size=192, line=5., thin=2.6):
    s = bpy.context.scene; s.camera.data.ortho_scale = 3.5 if fit else 2.7; tmp = os.path.abspath(path + '_t.png'); s.render.filepath = tmp; bpy.ops.render.render(write_still=True); a = np.asarray(Image.open(tmp).convert('RGBA')).astype(np.float32)
    obs = [o for o in s.objects if 'g' in o]; ids = {}; keep = []
    for o in obs:
        g = o['g']
        if g not in ids: m = bpy.data.materials.new('id'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); k = len(ids); e.inputs[0].default_value = ((k % 5) / 4, (k // 5 % 5) / 4, 1, 1); q = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], q.inputs[0]); ids[g] = m
        o.data.materials.clear(); o.data.materials.append(ids[g])
    n = s.cycles.samples; s.cycles.samples = 1; f = s.cycles.pixel_filter_type; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; s.view_settings.view_transform = 'Raw'; bpy.ops.render.render(write_still=True); d = np.asarray(Image.open(tmp).convert('RGBA')).astype(int); os.remove(tmp)
    on = a[..., 3] > 127; ys, xs = np.nonzero(on); assert min(xs.min(), ys.min()) > 0 and max(xs.max(), ys.max()) < S - 1, 'cut off: ' + path; w = max(xs.max() - xs.min(), ys.max() - ys.min()) + 1; want = size * fill - 2 * line; z = want / w if fit else size / S; u = 1 / z       # u: points of the big picture for one point of the finished one
    e = np.zeros(on.shape, bool); sure = nd.binary_erosion(on & (d[..., 3] > 127), iterations=4)
    for ax in (0, 1): q = (np.abs(np.diff(d[..., :2], axis=ax)).max(-1) > 40); q &= np.take(sure, range(S - 1), ax) & np.take(sure, range(1, S), ax); np.logical_or.at(e, (np.nonzero(q)[0], np.nonzero(q)[1]), True)
    pad = int(line * u + 6 + (0 if not fit else size * u * .6)); P = lambda q: np.pad(q, [(pad, pad)] * 2 + [(0, 0)] * (q.ndim - 2)); a, on, e = P(a), P(on), P(e); al = a[..., 3:] / 255
    out = np.clip(line * u + .5 - nd.distance_transform_edt(~on), 0, 1)[..., None]; inn = np.clip(thin * u / 2 + .5 - nd.distance_transform_edt(~e), 0, 1)[..., None] if e.any() else 0 * al
    rgb = a[..., :3] * al * (1 - inn * .9) + np.array(INK) * (1 - al * (1 - inn * .9)); A = np.maximum(al, out); c = np.concatenate([rgb * A, A * 255], -1)
    ys, xs = np.nonzero(on); cx, cy = ((xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2) if fit else (c.shape[1] / 2, c.shape[0] / 2); h = size * u / 2; im = [Image.fromarray(c[..., k].astype(np.float32)).resize((size, size), Image.LANCZOS, box=(cx - h, cy - h, cx + h, cy + h)) for k in range(4)]
    q = np.stack([np.asarray(i) for i in im], -1); al = np.clip(q[..., 3:], 0, 255); rgb = np.where(al > 1, q[..., :3] / np.maximum(al / 255, 1e-3), 0); Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), al], -1).round().astype(np.uint8)).save(path, optimize=True)
