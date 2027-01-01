"""New cut of the opening film: the charge, close and low before the young rider. Scene 5 of The Drum from another place, with another gallop (lean.py).
    python shot6.py first last width samples folder [step]        pictures as in scene5.py (408..527). EYE=x,y,z:x,y,z  LENS"""
import sys, os, types; _h = os.path.dirname(os.path.abspath(__file__)); [os.environ.setdefault(k, v) for k, v in dict(LENS='24', EXPO='-.55', FILL='60').items()]; sys.path[:0] = [os.path.join(_h, '..', 'drum', 'scene45'), os.path.join(_h, '..', 'drum')]
import meadow, lean      # this meadow, not the one of scene 2, which has the same name
import numpy as np
E = lean.E; _f = os.path.join(_h, '..', 'drum', 'scene45', 'horse5.py'); _s = open(_f).read()
for _a, _b in (('c = .30 + .10 * math.sin(2 * math.pi * q / .5 + e) + .16 * math.sin(1.7 * q + 2 * e)', 'c = 1. + .05 * math.sin(2 * math.pi * q / .5 + e)'), ("rot('x', -22 * c) @ turn(ax, e * 46 * c)", "rot('x', %g * c) @ turn(ax, e * %g * c)" % (E('EARX', -62), E('EART', 10)))): assert _a in _s, _a; _s = _s.replace(_a, _b)      # ears laid back flat
horse5 = types.ModuleType('horse5'); horse5.__file__ = _f
import scene5 as S5
sys.modules['horse5'] = horse5; exec(compile(_s, _f, 'exec'), horse5.__dict__)
from scene5 import V3, OF
S5.RIDERS = [(0, -2.6, 1.55) + S5.RIDERS[0][3:], (1, .2, 3.1) + S5.RIDERS[1][3:], (2, -3.9, 3.6) + S5.RIDERS[2][3:], (3, -1.3, 5.0) + S5.RIDERS[3][3:], (4, -6.0, 2.6) + S5.RIDERS[4][3:], (5, 2.3, 5.9) + S5.RIDERS[5][3:], (6, -7.6, 5.0) + S5.RIDERS[6][3:], (7, -3.4, 7.2) + S5.RIDERS[7][3:]]      # closer together
S5.BULLS = [(4.6, 8.4, .76, 2.30), (10.5, 11.6, .80, 2.36), (19., 15.5, .72, 2.22)]
def eye(t): q = min(1, max(0, (t + .5) / 6)); return V3(3.35 - .55 * q, -1.62 - .12 * q, .62 + .14 * q), V3(.56, .12, 1.72 + .05 * q)
S5.eye = eye
_M = meadow.Meadow
def mown(a, b, tr, *r, **k):
    """the camera's own lane: only low grass beside it, so no blade sweeps across the lens"""
    m = _M(a, b, list(tr) + [-1.68], *r, **{**k, 'eye': -1.68}); top = lambda o: max(c[2] for c in o.bound_box); low = [o.data for o in m.o if top(o) < .40][:40]
    for n, o in enumerate(m.o):
        if abs(m.at[n, 1] + 1.68) < 1.35: o.data = low[n % len(low)] if top(o) >= .40 else o.data; m.at[n, 4] = min(m.at[n, 4], .9)
    return m
meadow.Meadow = mown
import inspect, textwrap; _c = textwrap.dedent(inspect.getsource(S5.Scene.cords)); assert '(.475, .015, 1.715, 1)' in _c; exec(_c.replace('(.475, .015, 1.715, 1)', '(*%r, 1)' % (lean.REIN,)), S5.__dict__); S5.Scene.cords = S5.cords      # the reins end in his fist
class Scene(S5.Scene):
    def __init__(s, w, spp):
        super().__init__(w, spp); import bpy; s.s.render.motion_blur_shutter = E('SHUTTER', .17); from mathutils import Matrix
        for nm, e, c, size, at, to in (('bounce', E('BOUNCE', 34.), (1, .78, .42), 1.4, (1.55, -1.15, .75), (.35, -.05, 2.1)), ('rim', E('RIM', 60.), (1, .66, .34), .7, (-.9, -1.9, 2.6), (.3, 0, 2.2))) if s.hero else ():      # the bright grass from below, the low sun along his cheek
            l = bpy.data.lights.new(nm, 'AREA'); l.energy, l.color, l.size = e, c, size; o = bpy.data.objects.new(nm, l); s.s.collection.objects.link(o); o.parent = s.hero; o.matrix_basis = Matrix(OF.look(at, to).tolist()); o.visible_glossy = o.visible_camera = False
if __name__ == '__main__':
    a, b, w, spp, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(d, exist_ok=True); L = [i for i in range(a, b + 1, st) if not os.path.exists(os.path.join(d, '%04d.png' % (i + 1000)))]
    if L:
        S = Scene(w, spp)
        for i in L: S.draw(i, os.path.join(d, '%04d.png' % (i + 1000)))
