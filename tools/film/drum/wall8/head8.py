"""The head alone, quickly: python head8.py <out.png> [f] [w h samples]"""
import sys, os, math, time
out = os.path.abspath(sys.argv[1]); f = int(sys.argv[2]); view = sys.argv[3]; sys.argv = ['film_wall.py', 'draw', 'x', 'x', '0']
from film_wall import *
import bpy, giant8
import opening_army as OA
s, cam = scene(sun=(float(os.environ.get('SUN',150.)), 24.), exposure=-.1, clouds=.3, cloudseed=4., power=30.); M = LA.stuffs(); OD.stuffs(M)
class No:      # no crew
    def __init__(s, *a, **k): s.men = []
LA.Troupe = lambda *a, **k: type('T', (), dict(to=lambda q, k: None, ob=[]))(); OA.Howdah = No
he = giant8.Shown(OS, M, 0.); he.to(f); H = he.b.rec[f + 12]['B'][he.b.J.index('head')]; c = (H @ np.array((1.95, 0, 2.45, 1)))[:3] * giant8.BIG + [he.x, 0, 0]; d = dict(front=(5.2, -.6, -.2), film=(4.6, -2.6, -1.6), high=(4.6, -1.2, 2.2), side=(1.5, -5., -.3))[view]
s.render.resolution_x, s.render.resolution_y = 800, 720; s.render.resolution_percentage = 100; q = s.cycles; q.device = 'CPU'; q.samples = 48; q.use_denoising = True; q.max_bounces = 4; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('CPU', 6)); s.render.use_motion_blur = False; cam.data.lens = 50; cam.data.dof.use_dof = False; E_ = look(c + V3(*d), c); rail(cam, (E_, E_)); s.frame_set(1); s.render.filepath = out; bpy.ops.render.render(write_still=True); os._exit(0)
