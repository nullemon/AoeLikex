"""The flame of the watchman: burning gas on a grid, from the first flare to the moment when the breath of the conch shakes it. fire.npz: one picture of its light for every picture of the film."""
import numpy as np, math, time, sys
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy import fft
n = (96, 60, 184); FR, SUB = 104, 3; BLOW = .92
r = np.random.default_rng(3); X = np.stack(np.meshgrid(*[np.arange(k, dtype=np.float32) for k in n], indexing='ij')); U = np.zeros((3, *n), np.float32); Q = np.zeros((2, *n), np.float32)
k = np.stack(np.meshgrid(fft.fftfreq(n[0]), fft.fftfreq(n[1]), fft.rfftfreq(n[2]), indexing='ij')).astype(np.float32) * 2 * np.pi; k2 = (k ** 2).sum(0); k2[0, 0, 0] = 1; edge = np.ones(n, np.float32)
for a in range(3): d = np.minimum(X[a], n[a] - 1 - X[a]) if a < 2 else n[2] - 1 - X[a]; edge *= np.clip(d / 7, 0, 1)
W_ = 4; ff = lambda a: fft.rfftn(a, workers=W_); fi = lambda a: fft.irfftn(a, n, workers=W_).astype(np.float32)
eddy = []
for s in (10, 30): g = np.stack([fi(ff(r.normal(size=n).astype(np.float32)) * np.exp(-k2 * s)) for _ in range(3)]); eddy.append(g / g.std())
def adv(F, P):
    i = [np.clip(P[a], 0, n[a] - 1.001) for a in range(3)]; b = [q.astype(np.int32) for q in i]; w = [(q - c).astype(np.float32) for q, c in zip(i, b)]; base = (b[0] * n[1] + b[1]) * n[2] + b[2]; G = F.reshape(F.shape[0], -1); o = 0
    for dx in (0, 1):
        for dy in (0, 1):
            wxy = (w[0] if dx else 1 - w[0]) * (w[1] if dy else 1 - w[1])
            for dz in (0, 1): o = o + np.take(G, base + (dx * n[1] + dy) * n[2] + dz, axis=1) * (wxy * (w[2] if dz else 1 - w[2]))
    return o
SRC = [(0, 0, 11), (-13, 4, 8.5), (13, -3, 9), (5, 9, 7), (-6, -9, 7.5), (-22, 0, 5.5), (22, 3, 5.5)]; out = []; t0 = time.time()
for st in range(FR * SUB):
    t = st / SUB / 24; back = X - U; both = adv(np.concatenate([U, Q]), X - .5 * (U + adv(U, back))); U, Q = both[:3], both[3:]
    surge = 1 + .30 * math.exp(-((t - .35) / .22) ** 2); on_ = min(1, .25 + st / 26); b = t - BLOW - .06; blow = (0 if b < 0 else math.exp(-b / .9)); shake = blow * min(1, b / .2) * (.75 + .25 * math.sin(2 * math.pi * 2.2 * b)) * .6 if b > 0 else 0.
    for s, (x, y, rad) in enumerate(SRC):
        a = st * .16 + s * 2.1; q = rad * on_ * surge ** .6 * (1 + .25 * math.sin(a * 1.7 + s) + .15 * math.sin(a * 3.1)) * (1 - .35 * shake); d = np.sqrt((X[0, :, :, :26] - n[0] / 2 - x - 2 * math.sin(a)) ** 2 + (X[1, :, :, :26] - n[1] / 2 - y - 2 * math.cos(a * 1.3)) ** 2 + ((X[2, :, :, :26] - 4) * 1.5) ** 2) / max(q, .1); on = np.clip((1 - d) * 3, 0, 1); Q[:, :, :, :26] = np.maximum(Q[:, :, :, :26], on[None])
    e = np.roll(eddy[0], (st * 5) % n[2], 3); burn = Q[0] > .02; Q[0] = np.maximum(0, Q[0] - (.047 / surge ** .55 + .030 * shake) * (.8 + .35 * np.clip(eddy[1][0], -1, 1) + .25 * np.clip(e[1], -1, 1))); Q[1] = np.where(burn, np.maximum(Q[1], .55 + .45 * Q[0]), Q[1] * .93)
    U[2] += (.42 + .22 * (surge - 1)) * Q[1]; U += .20 * e * np.clip(Q[1], 0, 1); U[0] += (.030 * math.sin(2.3 * t + 1) + .42 * shake) * Q[1]; U[1] += .16 * shake * Q[1]
    C = np.stack([np.gradient(U[2], axis=1) - np.gradient(U[1], axis=2), np.gradient(U[0], axis=2) - np.gradient(U[2], axis=0), np.gradient(U[1], axis=0) - np.gradient(U[0], axis=1)]); m = np.sqrt((C ** 2).sum(0)); g = np.stack(np.gradient(m)); g /= np.sqrt((g ** 2).sum(0)) + 1e-4; U += .40 * np.stack([g[1] * C[2] - g[2] * C[1], g[2] * C[0] - g[0] * C[2], g[0] * C[1] - g[1] * C[0]])
    U *= edge * .99; U[2, :, :, :2] = np.maximum(0, U[2, :, :, :2]); f = [ff(u) for u in U]; p = sum(k[a] * f[a] for a in range(3)) / k2; U = np.stack([fi(f[a] - k[a] * p) for a in range(3)]); U = np.clip(U, -9, 9); Q *= np.clip(edge * 1.5, 0, 1)
    q = Q[0].copy(); q[:, :, :5] *= np.linspace(0, 1, 5); glow = np.where(q > .02, .18 + q ** 1.4, 0).sum(1); peak = q.max(1); sheet = (np.abs(np.gradient(q, axis=0)) + np.abs(np.gradient(q, axis=2))).sum(1); out.append(np.stack([glow, peak, sheet]).astype(np.float16))      # every third of a picture is kept, for the shutter
    if st % 30 == 0: print(st, round(time.time() - t0), 's', round(float(U[2].max()), 1), round(float(glow.sum())), flush=True); np.savez_compressed('fire.npz', f=np.array(out))
np.savez_compressed('fire.npz', f=np.array(out)); print('done')
