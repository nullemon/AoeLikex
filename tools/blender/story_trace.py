"""What the story drawings take from our own models: the outline of a body seen exactly from the side, and the light on it. numpy only.
    see(V, F, on, sc, x0, y0, size)     mask and light of the faces whose points are all on; picture point = (x0 + sc X, y0 - sc Z), twice as fine
    outline(m)                          the largest piece of a mask as a smooth line of points
    shade(m, im)                        the light as bytes, one per point, 255 where nothing is"""
import numpy as np
from scipy import ndimage as nd
U = 2; SUN = np.array([-.45, -.62, .64]); SUN = SUN / np.linalg.norm(SUN)


def see(V, F, on, sc, x0, y0, size, dens=16):
    F = np.asarray(F); T = np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; V = np.asarray(V, float); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); vn = np.stack([sum(np.bincount(T[:, j], fn[:, k], len(V)) for j in range(3)) for k in range(3)], 1); vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    if (vn * (V - V.mean(0))).sum() < 0: vn = -vn
    T = T[np.asarray(on)[T].all(1)]; sh = vn @ SUN; X = np.stack([x0 + sc * V[:, 0], y0 - sc * V[:, 2]], 1) * U; w, h = size[0] * U, size[1] * U; z = np.full((h, w), 1e9, np.float32); im = np.zeros((h, w), np.float32); q = np.linspace(0, 1, dens)
    for a in q:
        for b in q:
            if a + b > 1.001: continue
            c = (1 - a - b, a, b); p = sum(X[T[:, i]] * c[i] for i in range(3)); d = sum(V[T[:, i], 1] * c[i] for i in range(3)); s = sum(sh[T[:, i]] * c[i] for i in range(3)); x, y = np.round(p).astype(int).T; ok = (x >= 0) & (x < w) & (y >= 0) & (y < h); x, y, d, s = x[ok], y[ok], d[ok], s[ok]; o = np.argsort(-d); n = np.full((h, w), 1e9, np.float32); si = np.zeros((h, w), np.float32); n[y[o], x[o]] = d[o]; si[y[o], x[o]] = s[o]; k = n < z; z[k] = n[k]; im[k] = si[k]
    m = nd.binary_fill_holes(nd.binary_closing(np.pad(z < 1e8, 6), iterations=4))[6:-6, 6:-6]; return m, nd.median_filter(im, 5)


def outline(m, soft=5., step=6.):
    l, n = nd.label(m); m = np.pad(l == 1 + np.argmax(nd.sum(m, l, range(1, n + 1))), 1); y = np.flatnonzero(m.any(1))[0]; x = np.flatnonzero(m[y])[0]; D = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]; p = (y, x); d = 6; out = []
    while len(out) < 90000:
        out.append(p)
        for k in range(8):
            q = D[(d + k) % 8]
            if m[p[0] + q[0], p[1] + q[1]]: p = (p[0] + q[0], p[1] + q[1]); d = (d + k + 5) % 8; break
        if p == (y, x) and len(out) > 4: break
    q = np.array(out, float)[:, ::-1] - 1; q = nd.gaussian_filter1d(q, soft, axis=0, mode='wrap'); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.arange(0, L[-1], step); return (np.stack([np.interp(t, L, q[:, i]) for i in (0, 1)], 1) / U).astype(np.float32)


def shade(m, im, soft=3., k=.88):
    g = nd.gaussian_filter((im * m).astype(float), soft) / (nd.gaussian_filter(m.astype(float), soft) + .02); a, b = np.percentile(g[m], (3, 97)); return (np.where(m, np.clip((g - a) / (b - a), 0, 1) * k + 1 - k, 1)[::U, ::U] * 255).astype(np.uint8)
