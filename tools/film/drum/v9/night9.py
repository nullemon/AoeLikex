"""Trailer 9 and 10: the night drummer of version 6 with a dark fort: no floodlight, only single flames and a little moon on the stone; the skin of the drum dull as worn hide, less gold.
python night9.py <work folder> look out.jpg n n ...  |  <work folder> out.mp4 first last        (LAND6 = folder of nightland.py)"""
import os, sys, re; H_ = os.path.dirname(os.path.abspath(__file__)); V6 = os.path.join(H_, '..', 'v6'); sys.path.insert(0, V6); s = open(V6 + '/night6.py').read()
def put(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
put("fi * .62 + hal * .22", "fi * .05 + core * .95 + hal9 * .050")
put("    M_ = np.float32([[scale", "    l9 = f[..., :3].max(-1, keepdims=True); core = fi * ss(l9, 2.2, 6.0); hal9 = cv2.GaussianBlur(core, (0, 0), 5) * 5 + cv2.GaussianBlur(core, (0, 0), 20) * 5\n    M_ = np.float32([[scale")
put("np.array([.92, .98, 1.10], 'f4') * 1.5", "np.array([.84, .98, 1.22], 'f4') * 1.55")
put("o = np.maximum(x + (1 - a) * (n - b), 0); return", "o = hide(np.maximum(x + (1 - a) * (n - b), 0)); return")
put("def pic(k, full=False):", """def hide(x):      # worn hide instead of gold: the bright warm places lose their gloss and half of their orange
    x = x * (1 - np.array([.34, .10, .0], 'f4') * np.clip(1 - ss(x[..., 0] - x[..., 2] * 1.02, 0, .006), 0, 1)[..., None] * ss(np.arange(H, dtype='f4'), 400, 470)[:, None, None])      # the plain loses the red of the camp fires
    l = x @ np.array([.30, .59, .11], 'f4'); w = ss(x[..., 0] - x[..., 2] * 1.15, .004, .05); lo = cv2.GaussianBlur(l, (0, 0), 24); g = (.50 / (1 + np.maximum(lo - .06, 0) * 2.3) * (np.maximum(l, 1e-4) / np.maximum(lo, 1e-4)) ** .22)[..., None]; y = x * g; m = (y @ np.array([.30, .59, .11], 'f4'))[..., None]; y = m + (y - m) * .86; return x * (1 - w[..., None]) + y * w[..., None]
def pic(k, full=False):""")
s = s.replace("os.path.dirname(os.path.abspath(__file__))", repr(V6)).replace("__import__('os').path.dirname(__import__('os').path.abspath(__file__))", repr(V6)); exec(compile(s, 'night9', 'exec'))
