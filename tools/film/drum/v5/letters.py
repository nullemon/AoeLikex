"""Version 5: the new letters (names of the rulers, Coming Soon) in the weathered bronze of version 2, drawn in Blender. python letters.py font.ttf sunflag.png out_folder [name ...]"""
import bpy, sys, os, math, numpy as np
FONT, FLAG, OUT = sys.argv[1:4]; only = sys.argv[4:]
T = dict(soon=('Coming Soon', 1.), porus=('Porus', 1.), ashoka=('Ashoka', 1.), naiki=('Naiki Devi', 1.), pratap=('Pratap', 1.), shivaji=('Shivaji', 1.), bajirao=('Bajirao', 1.), king=('King', .5), samrat=('Samrat', .5), rani=('Rani', .5), maharana=('Maharana', .5), peshwa=('Peshwa', .5), maharaj=('Maharaj', .5), y326=('326 BCE', .5), y261=('261 BCE', .5), y1178=('1178 CE', .5), y1576=('1576 CE', .5), y1659=('1659 CE', .5), y1737=('1737 CE', .5), made=('Kang Way Games', .5))
def bronze(small):
    m = bpy.data.materials.new('bronze'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Metallic'].default_value = 1.
    geo = n.new('ShaderNodeNewGeometry'); tc = n.new('ShaderNodeTexCoord')
    def noise(sc, det, lo, hi):
        a = n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = sc; a.inputs['Detail'].default_value = det; l.new(tc.outputs['Object'], a.inputs['Vector']); r = n.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi; l.new(a.outputs['Fac'], r.inputs['Value']); return r.outputs['Result']
    big, fine = noise(2.2, 8, .40, .66), noise(16, 8, .35, .7)
    def mix(a, c, f):
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.clamp_factor = True
        for s, v in ((6, a), (7, c)):
            if isinstance(v, tuple): x.inputs[s].default_value = (*v, 1)
            else: l.new(v, x.inputs[s])
        l.new(f, x.inputs[0]); return x.outputs[2]
    col = mix((.52, .27, .10), (.30, .14, .06), big); col = mix(col, (.70, .42, .18), fine)      # bronze, older bronze, worn bright
    if not small:
        ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .10; r = n.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .95; r.inputs['From Max'].default_value = .45; l.new(ao.outputs['AO'], r.inputs['Value']); mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(r.outputs['Result'], mu.inputs[0]); l.new(big, mu.inputs[1]); col = mix(col, (.16, .30, .24), mu.outputs[0])      # green age in the corners
    l.new(col, b.inputs['Base Color']); r = n.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .27; r.inputs['To Max'].default_value = .5; l.new(fine, r.inputs['Value']); l.new(r.outputs['Result'], b.inputs['Roughness'])
    bu = n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .06 if small else .13; bu.inputs['Distance'].default_value = .02; l.new(fine, bu.inputs['Height']); l.new(bu.outputs['Normal'], b.inputs['Normal']); return m
for k, (text, size) in T.items():
    if only and k not in only: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    if text:
        c = bpy.data.curves.new('t', 'FONT'); c.font = bpy.data.fonts.load(os.path.abspath(FONT)); c.body = text; c.align_x = 'CENTER'; c.extrude = .035; c.bevel_depth = .034; c.offset = -.012; c.bevel_resolution = 3; c.resolution_u = 12; c.space_character = 1.07 if size == 1 else 1.12; c.space_word = .92
    else:
        import cv2; im = cv2.imread(FLAG, cv2.IMREAD_UNCHANGED).astype(float); y0, x0, R = 594, 694, 400; q = im[y0 - R:y0 + R, x0 - R:x0 + R]; yy, xx = np.mgrid[-R:R, -R:R]; rr = np.hypot(xx, yy)
        gold = ((q[..., 3] > 60) & (q[..., 1] > .62 * q[..., 2]) & (rr < 392)).astype('u1'); gold = cv2.morphologyEx(cv2.morphologyEx(cv2.resize(gold * 255, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), cv2.MORPH_OPEN, np.ones((9, 9))), cv2.MORPH_CLOSE, np.ones((9, 9))); gold = (cv2.GaussianBlur(gold, (0, 0), 3) > 127).astype('u1')
        cs, h = cv2.findContours(gold, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = .03; c.bevel_depth = .012; c.bevel_resolution = 2
        for p in cs:
            if cv2.contourArea(p) < 260: continue
            p = p[::5, 0]; s = c.splines.new('POLY'); s.points.add(len(p) - 1); s.use_cyclic_u = True; s.points.foreach_set('co', np.c_[(p[:, 0] - 800) / 800, -(p[:, 1] - 800) / 800, 0 * p[:, 0], 0 * p[:, 0] + 1].astype('f4').ravel())
    o = bpy.data.objects.new('t', c); S.collection.objects.link(o); c.materials.append(bronze(size < 1)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bb = np.array([v[:] for v in o.evaluated_get(dg).bound_box]); lo, hi = bb.min(0), bb.max(0); w, h_ = hi[0] - lo[0] + .3, hi[1] - lo[1] + .3
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.location = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 20); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(w, h_)
    def lamp(x, y, z, e, s, col):
        a = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); S.collection.objects.link(a); a.location = (x, y, z); a.data.energy = e; a.data.size = s; a.data.color = col; a.rotation_euler = (-__import__('mathutils').Vector((x, y, z - .0))).to_track_quat('-Z', 'Y').to_euler()
    lamp(-4, 7, 3.2, 1500, 2, (1, .86, .66)); lamp(6, 2, 2.5, 420, 3, (1, .72, .45)); lamp(0, -5, 3, 130, 4, (.55, .68, 1))
    W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; nt = W.node_tree; g = nt.nodes.new('ShaderNodeTexGradient'); mp = nt.nodes.new('ShaderNodeMapping'); tx = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value = (0, 0, math.pi / 2); nt.links.new(tx.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], g.inputs['Vector']); rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (.9, .74, .52, 1); rp.color_ramp.elements[1].color = (.10, .075, .06, 1); nt.links.new(g.outputs['Color'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value = .9
    px = dict(name=1560, sub=1100, wish=1100, sun=520).get(k, 1560); S.render.resolution_x = px; S.render.resolution_y = int(px * h_ / w); S.render.film_transparent = True; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 64; S.render.threads_mode = 'FIXED'; S.render.threads = 1; S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = f'{os.path.abspath(OUT)}/{k}.png'; bpy.ops.render.render(write_still=True); print(k, px, S.render.resolution_y, flush=True)
