"""Where a hurt building burns. Looks at the battered and the broken picture of each building and finds up to five places that stay
solid in both and are charred in the broken one: so a fire that has caught can stay where it is and always has roof or wall under it.
Writes "burns": [[x, y, size], ...] beside "fires" in assets/sprites/manifest.json (map pixels from the foot of the building, size 0..1),
in the order in which they catch.   python3 tools/fireplaces.py [only these ...]
"""
import json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sprites', '')
M = json.load(open(D + 'manifest.json')); SEEN = {}
def sheet(f):
    if f not in SEEN: SEEN[f] = np.array(Image.open(D + f).convert('RGBA'))
    return SEEN[f]
def whole(key, n):
    """the n-th hurt picture, filled up from the sound one where its sheet only holds a mark (opacity 2)"""
    m = M['hurts'][key]; sx, sy, w, h, ax, ay = m['frames'][n]; a = sheet(m['file'])[sy:sy + h, sx:sx + w].copy(); b = M['buildings'].get(key)
    if b:
        f = b['frames'][(n // m.get('per', 1)) % len(b['frames'])] if 'frames' in b else [0, 0, b['w'], b['h'], b['ax'], b['ay']]; B = sheet(b['file'])
        y, x = np.nonzero(a[..., 3] == 2); X, Y = x - (ax - f[4]), y - (ay - f[5]); ok = (X >= 0) & (Y >= 0) & (X < f[2]) & (Y < f[3]); a[y, x] = 0; a[y[ok], x[ok]] = B[Y[ok] + f[1], X[ok] + f[0]]
    return a, ax, ay, m['pixel']
def places(key):
    A, B = whole(key, 0), whole(key, 1); px = A[3]; L, R, T, U = max(A[1], B[1]), max(A[0].shape[1] - A[1], B[0].shape[1] - B[1]), max(A[2], B[2]), max(A[0].shape[0] - A[2], B[0].shape[0] - B[2])
    def lay(P): o = np.zeros((T + U, L + R, 4)); a, ax, ay, _ = P; o[T - ay:T - ay + a.shape[0], L - ax:L - ax + a.shape[1]] = a; return o
    a, b = lay(A), lay(B); solid = (a[..., 3] > 200) & (b[..., 3] > 200); cloth = lambda q: (q[..., 0] > 90) & (q[..., 2] > 90) & (q[..., 1] < q[..., 0] * .35)
    solid = nd.binary_closing(np.pad(solid, 6), iterations=2)[6:-6, 6:-6]; bright = lambda q: q[..., :3].mean(2)
    burnt = np.clip(bright(a) - bright(b), 0, 120) * solid + np.clip(70 - bright(b), 0, 70) * .7 * solid; burnt[cloth(a)] = -160
    Y, X = np.mgrid[:T + U, :L + R]; top = np.nonzero(solid.any(1))[0][0]; tall = T - top
    score = nd.gaussian_filter(burnt, 5 * px) + 22 * np.clip((T - Y) / tall, 0, 1)  # the higher the better: roofs burn, not steps
    out = []
    for size in (1., .8, .62, .48):
        rx, up, dn = int(18 * size * px), int(8 * size * px), int(10 * size * px); e = np.zeros((2 * dn + 1, 2 * rx + 1), bool); yy, xx = np.mgrid[-dn:dn + 1, -rx:rx + 1]; e[(xx / rx) ** 2 + (yy / np.where(yy < 0, up, dn)) ** 2 <= 1] = True
        fits = nd.binary_erosion(solid, e) & (T - Y > tall * .34); s = np.where(fits, score, -1e9)
        for x, y, z in out: s[((X - L - x * px) / (33 * px)) ** 2 + ((Y - T - y * px) / (23 * px)) ** 2 < 1] = -1e9
        while len(out) < 5:
            j = int(np.argmax(s)); y, x = divmod(j, s.shape[1])
            if s[y, x] < (34 if len(out) else 8): break
            out.append([round((x - L) / px), round((y - T) / px), size]); s[((X - x) / (33 * px)) ** 2 + ((Y - y) / (23 * px)) ** 2 < 1] = -1e9
    # the first fires catch where the battered building already has its holes
    old = (M['hurts'][key].get('fires') or [[]])[0]
    if old: out[:] = sorted(out, key=lambda p: min(np.hypot(p[0] - q[0], p[1] - q[1]) for q in old) - 14 * p[2])
    return out
if __name__ == '__main__':
    n = 0
    for key in sys.argv[1:] or list(M['hurts']):
        if key == 'farm' or len(M['hurts'][key]['frames']) < 2: continue
        M['hurts'][key]['burns'] = places(key); n += len(M['hurts'][key]['burns']); print(key, M['hurts'][key]['burns'])
    now = json.load(open(D + 'manifest.json'))  # others may have written meanwhile
    for k, v in M['hurts'].items():
        if 'burns' in v and k in now['hurts']: now['hurts'][k]['burns'] = v['burns']
    open(D + 'manifest.json', 'w').write(json.dumps(now, indent=1, sort_keys=True) + ''); print(n, 'places')
