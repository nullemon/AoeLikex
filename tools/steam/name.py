"""The name in the game's own carved golden letters (tools/blender/letters.py, glyphs_title.py), large and with a clean soft edge: name_legends.png, name_india.png.
    python name.py <folder>"""
import sys, os
OUTDIR = os.path.abspath(sys.argv[1]); os.makedirs(OUTDIR, exist_ok=True); sys.argv = ['letters.py', OUTDIR, 'none']; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
import letters as L, math, random, bpy
from shapely import affinity
def word(name, text, size, seed):
    P = L.lay(text, size, 16 * size / 300); b = [q.bounds for _, q in P]; M = 16; x0, y0, x1, y1 = min(q[0] for q in b) - M, min(q[1] for q in b) - M, max(q[2] for q in b) + M, max(q[3] for q in b) + M; W, H = int(math.ceil(x1 - x0)), int(math.ceil(y1 - y0)); L.stage(W, H); p = L.board(W, H); k = size / 300
    for i, (ch, q) in enumerate(P): L.carve(p, affinity.translate(q, -x0, -y0), i * 7 + seed, paint=None, **{**L.GILT, 'spread': 4.5 * k, 'deep': 17 * k, 'bev': 24 * k, 'wear': .32})
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100; s.render.film_transparent = True; s.cycles.samples = 48; s.cycles.use_denoising = True; s.render.threads_mode = 'AUTO'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'; s.render.filepath = os.path.join(OUTDIR, name + '.png'); s.use_nodes = False; bpy.ops.render.render(write_still=True); print('LETTERS', name, W, H, flush=True)
word('name_legends', 'Legends of', 420, 5); word('name_india', 'India', 640, 11)
