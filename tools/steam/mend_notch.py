"""The three leaders before an elephant (valleyking, hastivarman, vishnugopa): the small notch between the two bumps of the elephant's head, three pixels deep, is closed in the finished picture.
The way these pictures were framed is not kept in faces.py, so they cannot be drawn anew alike; here only the hide between the bumps is drawn up to one curve, all other pixels stay.
    python mend_notch.py <in folder> <out folder>        <name>.webp, 192 x 192"""
import sys, os, numpy as np
from PIL import Image
X0, X1, FOOT = 57, 80, 55      # from crest to crest; the row above the forehead cloth that stays where it is
for n in ('valleyking', 'hastivarman', 'vishnugopa'):
    a = np.asarray(Image.open(os.path.join(sys.argv[1], n + '.webp')).convert('RGBA')).astype(float); a[..., :3] *= a[..., 3:] / 255; out = a.copy(); tops = []
    for x in range(X0, X1 + 1):
        l = a[:, x, :3].mean(1); t = next(y for y in range(46, 54) if l[y] > 55 and l[y + 1] > 90 and l[y - 1] < l[y]); tops.append(t + 1 - min(1, max(0, (l[t] - 20) / 130)))      # where the hide begins, between two pixels
    top = np.array(tops); u = np.linspace(0, 1, len(top)); line = top[0] * (1 - u) + top[-1] * u - .7 * np.sin(np.pi * u); new = np.minimum(top, line); new[[0, -1]] = top[[0, -1]]
    for x, t, m in zip(range(X0, X1 + 1), top, new):
        d = t - m
        if d < .05: continue
        for y in range(42, FOOT + 1):
            s = y + d * np.clip((FOOT - y) / (FOOT - m), 0, 1) if y >= m else y + d * np.clip((y - 41.5) / 2.5, 0, 1); i = int(s); f = s - i; out[y, x] = a[i, x] * (1 - f) + a[i + 1, x] * f
    out[..., :3] = np.where(out[..., 3:] > 0, out[..., :3] * 255 / np.maximum(out[..., 3:], 1), 0); Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8)).save(os.path.join(sys.argv[2], n + '.webp'), quality=92, method=6); print(n, 'deepest', round(float((top - new).max()), 1))
