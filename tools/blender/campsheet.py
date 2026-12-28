"""The empty sheet of the map of the campaigns on the boards of the start screen's table, held by brass weights, seen from straight above. Called by campmap.py `paper`.
The picture is SPAN times as wide and as high as the sheet, so that the table goes on beyond it on every shape of screen."""
import os, sys, math
import numpy as np
from PIL import Image
import oldmap as M
from oldmap import W, H, K
SPAN = 1.2


def render(folder):
    sys.argv = [sys.argv[0], folder, 'campmap']; import bpy, desk; from core import loft; from scenery import Nodes, surface, grand; from pavilion import noisy; from mathutils import Vector
    M.FOLDS, M.LEVEL = (.262, .505, .752), .505; w = int(os.environ.get('W', 1280)); s = grand(w, w * 9 // 16, int(os.environ.get('SAMPLES', 12)), 'None'); s.view_settings.view_transform = 'Standard'
    M.rnd.seed(7); M.rng = np.random.default_rng(7); col, fib, fine, al = M.sheet(np.zeros((H * K, W * K), np.float32)); wd, hg = 1.6, .9
    def image(n, q, data=False): h_, w_ = q.shape[:2]; b = np.ones((h_, w_, 4), np.float32); b[..., :3] = q; i = bpy.data.images.new(n, w_, h_, float_buffer=True, alpha=True); i.colorspace_settings.name = 'Non-Color' if data else 'Linear Rec.709'; i.pixels.foreach_set(b[::-1].ravel()); i.update(); i.pack(); return i
    m = bpy.data.materials.new('sheet'); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); at = n.node('Attribute', 1, dict(attribute_name='at'))
    def tex(i): t = n.N.new('ShaderNodeTexImage'); t.image = i; n.L.new(at, t.inputs[0]); return t.outputs[0]
    v = n.xyz(tex(image('more', np.stack([np.clip(.5 + .10 * fib + .06 * fine, 0, 1), al, al], -1), True))); n.put(b.inputs['Base Color'], tex(image('colour', col))); n.put(b.inputs['Alpha'], v[1]); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .12; desk.bump(n, b, v[0], .0006)
    U, V = np.meshgrid(np.linspace(0, 1, 800), np.linspace(0, 1, 450)); X, Y = (U - .5) * wd, (V - .5) * hg; Z = .0040 + .0042 * noisy(X * 3 + 9, Y * 3 + 9, 1., 21, 3) + .0009 * noisy(X * 16 + 9, Y * 16 + 9, 1., 23, 3); wob = .0016 * noisy(X * 9 + 9, Y * 9 + 9, 1., 5, 2)
    for f, up in zip(M.FOLDS, (1, -1, 1)): Z += up * .0042 * np.exp(-np.abs((U - f) * wd + wob) / .020)
    Z += .0034 * np.exp(-np.abs((V - 1 + M.LEVEL) * hg + wob) / .018); ed = np.minimum(np.minimum(U, 1 - U) * wd, np.minimum(V, 1 - V) * hg); curl = np.exp(-ed / .022) * (.5 + .5 * noisy(X * 7 + 9, Y * 7 + 9, 1., 31, 2)); held = 1 - np.maximum.reduce([np.exp(-((X - a) ** 2 + (Y - c) ** 2) / .012) for a in (-.76, .76) for c in (-.41, .41)]); Z = np.maximum(Z, .0012) * (.3 + .7 * held) + .016 * curl * held
    o = surface(X, Y, Z, m); o.data.attributes.new('at', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.stack([U, V, 0 * U], -1).astype(np.float32).ravel())
    dark = bpy.data.materials.new('dark'); dark.use_nodes = True; next(q for q in dark.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.006, .003, .002, 1); surface((U * 1.2 - .6) * 2.4, (V * 1.2 - .6) * 1.5, 0 * U - .06, dark)      # what is seen through the joints
    desk.board(-1.25, 1.25, -.72, .72, -.001, seed=4); br = desk.metal('brass_weight', '#c79a4c', '#5a4526', .26, 60.)
    for x, y, k in ((-.765, .405, .92), (.770, .410, 1.), (-.772, -.408, 1.02), (.762, -.412, .9)): loft([(h * k, a * k, a * k) for h, a in ((0, .038), (.003, .041), (.010, .041), (.014, .036), (.022, .026), (.030, .031), (.036, .031), (.044, .017), (.056, .013), (.062, .019), (.070, .019), (.078, .008), (.086, .001))], br, loc=(x, y, .004), seg=56)
    def light(kind, at_, power, c, size): l = bpy.data.lights.new('l', kind); l.energy = power; l.color = desk.lin(c); setattr(l, 'size' if kind == 'AREA' else 'shadow_soft_size', size); q = bpy.data.objects.new('l', l); s.collection.objects.link(q); q.location = at_; q.rotation_euler = (-Vector(at_)).to_track_quat('-Z', 'Y').to_euler()
    light('AREA', (-1.5, 1.25, 1.0), 26., '#ffdcae', .5); light('POINT', (.0, .02, .62), 6.6, '#ffe6c2', .08)      # the evening sun over the balustrade, as on the start screen, and the lamp above the table
    q = bpy.data.worlds.new('w'); s.world = q; q.use_nodes = True; k = next(i for i in q.node_tree.nodes if i.type == 'BACKGROUND'); k.inputs[0].default_value = (1, .94, .87, 1); k.inputs[1].default_value = .30
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location = (0, 0, 2); c.data.type = 'ORTHO'; c.data.ortho_scale = wd * SPAN; s.camera = c; f = os.path.join(folder, '_paper.png'); s.render.filepath = f; s.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
    im = Image.open(f).convert('RGB'); out = os.path.join(folder, 'map_paper.webp')
    for q in range(84, 40, -4):
        im.save(out, quality=q, method=6)
        if os.path.getsize(out) < 620_000: break
    print(out, im.size, 'quality', q, os.path.getsize(out), 'mean', np.asarray(im).reshape(-1, 3).mean(0).round())
