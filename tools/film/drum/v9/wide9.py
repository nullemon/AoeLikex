"""The night land of version 6 (film.py, wide) with a dark fort: fires only as single flames, more moon. wide(F, i, n) -> picture (linear light)"""
import re, inspect
def make(F):
    s = inspect.getsource(F.wide).replace('def wide(', 'def wide9(')
    def put(a, b):
        nonlocal s; assert s.count(a) == 1, a; s = s.replace(a, b)
    put("fire = fi[..., :3] * flick[..., None]; fire = fire / (1 + fire.max(-1, keepdims=True) * .9)", "core = once('core', lambda: fi[..., :3] * ss(fi[..., :3].max(-1, keepdims=True), 2.2, 6.0)); fire = core * flick[..., None]; fire = fire / (1 + fire.max(-1, keepdims=True) * .9) * .55 + .03 * fi[..., :3] / (1 + fi[..., :3].max(-1, keepdims=True) * .9)")
    put("x = mo[..., :3] * np.array([.92, .98, 1.10], 'f4')", "x = mo[..., :3] * np.array([.84, .98, 1.22], 'f4') * 1.15")
    put("once('hal', lambda: cv2.GaussianBlur(np.minimum(fi[..., :3], 4.), (0, 0), 16) * 1.5 + cv2.GaussianBlur(np.minimum(fi[..., :3], 4.), (0, 0), 50) * .9)", "once('hal', lambda: cv2.GaussianBlur(np.minimum(core, 4.), (0, 0), 3) * .45 + cv2.GaussianBlur(np.minimum(core, 4.), (0, 0), 16) * .55)")
    put('y = tone(x, 2.0); y = y * (y / (y + .035)) * 1.12', 'y = tone(x, 1.05); y = y * (y / (y + .022)) * 1.05 * np.array([.92, .98, 1.02], "f4")')
    put('[.30, .040, .022]', '[.13, .022, .016]')
    exec(compile(s, 'wide9', 'exec'), F.__dict__); return F.wide9
