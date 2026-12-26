"""The small lamp that burns while a match is laid out (js/main.js cover, #screen-wait): the lamp of the start screen's table (desk.py) alone, on nothing, without its flame; the page adds that.

    python3 tools/blender/wait_lamp.py <out.webp>        W=360, SAMPLES=192 (assets/ui/lamp.webp was made with 48)
"""
import sys, os
if len(sys.argv) < 2: sys.exit(__doc__)
import bpy
from mathutils import Vector
from PIL import Image
W, OUT = int(os.environ.get('W', 360)), os.path.abspath(sys.argv[1]); H = W * 5 // 6
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
sys.argv = [sys.argv[0], os.path.dirname(OUT), "lamp"]      # what core.py asks for
import desk
desk.lamp((0, 0, 0))
def light(kind, at, power, col, size):
    l = bpy.data.lights.new('l', kind); l.energy = power; l.color = desk.lin(col); setattr(l, 'size' if kind == 'AREA' else 'shadow_soft_size', size); o = bpy.data.objects.new('l', l); s.collection.objects.link(o); o.location = at; o.rotation_euler = (Vector((0, 0, .06)) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
light('POINT', (-.006, -.09, .20), .6, '#ffb870', .02); light('AREA', (-.5, -.35, .75), 22., '#ffe6c4', .7); light('AREA', (.55, -.2, .35), 8., '#ffdcb4', .6)
s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.62, .50, .36, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location = (0, -1.3, .52); c.rotation_euler = (Vector((0, 0, .072)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.type = 'ORTHO'; c.data.ortho_scale = .21; s.camera = c
r = s.render; r.engine = 'CYCLES'; s.cycles.samples = int(os.environ.get('SAMPLES', 192)); s.cycles.use_denoising = True; r.film_transparent = True; r.resolution_x, r.resolution_y = W, H; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.threads_mode = 'FIXED'; r.threads = 3
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; r.filepath = OUT + '.png'; bpy.ops.render.render(write_still=True)
im = Image.open(OUT + '.png'); print(im.size, im.getbbox()); im.save(OUT, quality=88, method=6); os.remove(OUT + '.png')
