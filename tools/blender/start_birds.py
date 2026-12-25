"""The egrets that cross the sky of the start screen (js/startview.js): one round of wing beats of the bird in fowl.py, seen from the side and a little from below, in the evening sun of pavilion.py.

    python3 tools/blender/start_birds.py <outdir> egret       writes birds.webp: twelve square pictures in a row, the bird flies to the right
"""
import sys, os, math
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
from scenery import *
import fowl, numpy as np
from core import mesh
from PIL import Image
OUT, NAME = sys.argv[1], sys.argv[2]; N, PX, SPAN = 12, 72, 1.24                  # phases, pixels, metres across


def go():
    grand(PX * 3, PX * 3, 24, clear=True); s = bpy.context.scene; S = fowl.BIRDS[NAME]; M, _ = fowl.moves(NAME); beat = M['fly'][0][0]
    m = bpy.data.materials.new('b'); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; t.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; b.inputs['Transmission Weight'].default_value = 0
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = SPAN; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; d = Vector((.42, 1., .34)).normalized(); o.location = -d * 6 + Vector((0, 0, 0)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    for at, e, col in (((-.7, .8, .25), 5., '#ffcb98'), ((.2, -.6, .8), 1.1, '#a9bace')): l = bpy.data.lights.new('l', 'SUN'); l.energy, l.color, l.angle = e, lin(col), R(3); q = bpy.data.objects.new('l', l); s.collection.objects.link(q); q.rotation_euler = Vector(at).to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; g = next(g for g in w.node_tree.nodes if g.type == 'BACKGROUND'); g.inputs[0].default_value = lin4('#c9b6a4'); g.inputs[1].default_value = .7
    row = Image.new('RGBA', (N * PX, PX))
    for k in range(N):
        v, f, col = fowl.build(NAME, S, beat.frame(None, k / N)[0]).done(); new = [mesh(v[i], f[i], m, cols=col[i]) for i in range(len(v)) if len(f[i])]; p = os.path.join(OUT, '_b%d.png' % k); s.render.filepath = p; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
        row.paste(Image.open(p).convert('RGBA').resize((PX, PX), Image.LANCZOS), (k * PX, 0)); os.remove(p); [bpy.data.objects.remove(q) for q in new]
    row.save(os.path.join(OUT, 'birds.webp'), quality=88, method=6); print('birds', row.size, flush=True)


go()
