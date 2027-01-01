"""does a stone touch a guard or a rider? python hits8.py stones8X.npz -> lists; the splinters among them go to odd8.json and are not drawn"""
import sys, os, json, math; fn = sys.argv[1]
import numpy as np, giant8, watch
from scipy.spatial import cKDTree
from opening_elephant import rot, move
S = np.load(fn); T = S['T'].astype(float); rel = S['rel']; nf, nc = int(S['nfr']), int(S['ncore']); BIG = giant8.BIG
half = np.concatenate([np.abs(S[k + '_V']).max(1) for k in ('fr', 'core', 'spl')]); size = half.mean(1) * .9; big = half.max(1); tmp = os.environ['HERO_TMP'].rstrip('/') + '/'; bad = {}
def note(i, who, f, d): bad.setdefault((int(i), who), []).append((f + 12, round(float(d), 2)))
mid = np.concatenate([(S[k + '_V'].max(1) + S[k + '_V'].min(1)) / 2 for k in ('fr', 'core', 'spl')]); hb = np.concatenate([np.ptp(S[k + '_V'], axis=1) / 2 for k in ('fr', 'core', 'spl')]) * .92
def qr(q): w, x, y, z = q.T; return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], 1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], 1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], 1)], 1)
def gap(f, P, r):
    """stones x: nearest distance of the points P (each with radius r) to every stone's box"""
    k = np.flatnonzero(rel <= f + 1); k = k[np.linalg.norm(T[f, k, :3] - P.mean(0), axis=1) < 4]; R = qr(T[f, k, 3:]); L = np.einsum('nji,nmj->nmi', R, P[None] - T[f, k, None, :3]) - mid[k][:, None]; d = np.linalg.norm(np.maximum(np.abs(L) - hb[k][:, None], 0), axis=2) - np.asarray(r)[None]; return k, d.min(1)
for w in ('w1', 'w2', 'w3', 'w4', 'w5', 'w6'):
    a = watch.MEN[w]['act']; x, y, phi = a['place'][:3]; P = np.array(move((x, y, .012)) @ rot('z', phi + 90)); D = np.load(tmp + w + '.npz'); f0 = int(D['f'][0]); B = D['body'][:, ::12].astype(float)
    for f in range(0, 67):
        X = B[f - f0] @ P[:3, :3].T + P[:3, 3]; k = np.flatnonzero((rel <= f + 1)); d = cKDTree(X).query(T[f, k, :3])[0] - size[k]
        for i, q in zip(k[d < .06], d[d < .06]): note(i, w, f, q)
b = giant8.load(); J = b.J.index; sh = giant8.shift(b)
for f in range(44, 109):
    B = b.rec[f + 12]['B']
    for j, p, up, nm in (('loin', (-.17, 0, 2.93), .30, 'rear rider'), ('neck', (1.10, 0, 2.69), .36, 'driver')):
        m = B[J(j)].copy(); m[:3, 3] *= BIG; m = m @ move((p[0] * (BIG - 1), 0, p[2] * (BIG - 1) + up)); q = (m @ np.array((*p, 1.)))[:3] + [sh, 0, 0]; f == 60 and print(nm, 'seat at', q.round(2))
        k, d = gap(f, q + np.stack([0 * np.arange(6), 0 * np.arange(6), np.linspace(.1, .95, 6)], 1), np.full(6, .24))
        for i, e in zip(k[d < .03], d[d < .03]): note(i, nm, f, e)
W = np.load('giant_way.npz')
for f in range(31, 109):
    n = W['trunk'].shape[1]
    for nm, P, r in (('trunk', W['trunk'][f + 12], np.linspace(.36, .12, n)), ('tusks', W['tusk'][f + 12], np.full(8, .07)), ('brow', W['brow'][f + 12][None] - [[.35, 0, .1]], [.33])):
        k, d = gap(f, P, r)
        for i, e in zip(k[d < -.03], d[d < -.03]): note(i, nm, f, e)
spl = sorted({i for (i, w) in bad if i >= nf + nc}); rest = {k: v for k, v in bad.items() if k[0] < nf + nc}
print('small ones taken out', len(spl)); print('stones that touch:', len(rest))
for (i, w), v in sorted(rest.items()): print(i, 'core' if i >= nf else 'stone', 'size %.2f' % big[i], w, 'pictures', v[0][0], '-', v[-1][0], 'deepest', min(q for _, q in v))
json.dump(spl, open('odd8.json', 'w'))
