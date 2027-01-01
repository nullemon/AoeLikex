"""The running watchmen mended: the trousers stay at the legs (the cloth had fallen together in the fast run) and no coat turns over like an umbrella.
python men8.py -> men8.npz ; film: men8.mend(Moving, who)"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'men8.npz'); _D = {}
def mend(mn, who):
    if not os.path.exists(FILE): return
    if not _D: _D.update(np.load(FILE))
    for k in ('trousers', 'skirt'):
        if who + k in _D: mn.D[k] = _D[who + k]
    if who + 'thigh' in _D:      # the trousers ended in the middle of the thigh, under the coat: the upper part, of the same cloth
        import bpy, newmen
        X = _D[who + 'thigh']; me = bpy.data.meshes.new('thigh'); me.from_pydata(X[0].tolist(), [], _D['thighF'].tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update(); o = bpy.data.objects.new(who + 'thigh', me); mn.c.objects.link(o)
        t = next(q for q in mn.c.objects if q.name.startswith('fin_trousers')); [me.materials.append(m) for m in t.data.materials]
        for at in t.data.attributes:      # what the cloth's material asks for, in an even tone
            if at.domain == 'POINT' and at.data_type == 'FLOAT' and at.name not in me.attributes: v = np.zeros(len(t.data.vertices), 'f'); at.data.foreach_get('value', v); b = me.attributes.new(at.name, 'FLOAT', 'POINT'); b.data.foreach_set('value', np.full(len(me.vertices), float(np.median(v)), 'f'))
        m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; mn.items.append((newmen.Mesh(o), lambda i, ctx: X[i])); newmen.rail(o, mn.P, mn.P)
def frames(X, T, nb):
    n = np.zeros_like(X); a, b, c = (X[T[:, i]] for i in range(3)); g = np.cross(b - a, c - a); [np.add.at(n, T[:, i], g) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; t = X[nb] - X; t -= n * (t * n).sum(1)[:, None]; t /= np.maximum(np.linalg.norm(t, axis=1), 1e-12)[:, None]; return np.stack([n, t, np.cross(n, t)], 2)
def main():
    from scipy.spatial import cKDTree
    sys.path.insert(0, os.environ['MEN8']); import mh
    T = os.environ['HERO_TMP'].rstrip('/') + '/'; _, _, F_, _, G_ = mh.load_obj(); q = np.array([f for f, g in zip(F_, G_) if g == 'body' and len(f) == 4]); F = np.vstack([q[:, :3], q[:, [0, 2, 3]]]); out = {}
    for w in ('w1', 'w2', 'w3', 'w4', 'w5', 'w6'):
        D = np.load(T + w + '.npz'); B, P, K = D['body'].astype(float), D['trousers'].astype(float), D['skirt'].astype(float); e = np.vstack([F[:, :2], F[:, 1:], F[:, ::2]]); e = np.vstack([e, e[:, ::-1]]); nb = np.zeros(B.shape[1], int); nb[e[:, 0]] = e[:, 1]; A0 = frames(B[0], F, nb)
        used = np.unique(F); d, j = cKDTree(B[0][used]).query(P[0], k=10); j = used[j]; wt = 1 / (d + .006) ** 2; wt /= wt.sum(1)[:, None]; dv = P[0][:, None] - B[0][j]; lim = .030; n1 = n2 = 0
        top = K[0][:, 2] > K[0][:, 2].max() - .03; ring = np.flatnonzero(top); c0 = K[0][top].mean(0); az = lambda X: np.stack([X[:, 0] - c0[0], X[:, 1] - c0[1]], 1) / np.linalg.norm(X[:, :2] - c0[:2], axis=1)[:, None]; rj = ring[cKDTree(az(K[0][ring])).query(az(K[0]), k=6)[1]]
        for i in range(len(P)):
            R = np.einsum('nij,nkj->nik', frames(B[i], F, nb), A0); W = (wt[..., None] * (B[i][j] + np.einsum('nkij,nkj->nki', R[j], dv))).sum(1); q_ = P[i] - W; m = np.linalg.norm(q_, axis=1); s = np.where(m > lim * .5, (lim * .5 + lim * .5 * np.tanh((m - lim * .5) / (lim * .5))) / np.maximum(m, 1e-9), 1.); n1 += int((m > lim).sum()); P[i] = W + q_ * s[:, None]
            r = K[i][rj].mean(1); v = K[i] - r; L = np.linalg.norm(v, axis=1); h = np.linalg.norm(v[:, :2], axis=1); a = np.arctan2(h, -v[:, 2]); go = B[min(i + 2, len(B) - 1)].mean(0)[:2] - B[max(i - 2, 0)].mean(0)[:2]; sp = np.linalg.norm(go) * 6; cs = (v[:, :2] @ go) / np.maximum(h * np.linalg.norm(go), 1e-9) * min(1., sp / 2.5); A, C = np.radians(40 - 12 * cs), np.radians(15 - 5 * cs);      # in the run it trails behind and lies close in front
            a2 = np.where(a > A, A + C * np.tanh((a - A) / C), a); n2 += int((a > A + C).sum()); k = (L > .04) & (h > 1e-5); K[i][k] = r[k] + np.c_[v[k, :2] / h[k][:, None] * (L[k] * np.sin(a2[k]))[:, None], -L[k] * np.cos(a2[k])]
        out[w + 'trousers'] = P.astype('f'); out[w + 'skirt'] = K.astype('f'); print(w, 'trouser points brought back', n1, 'coat points brought down', n2, flush=True)
    V0 = np.asarray(mh.load_obj()[0], float)[:13380]; u = int(np.argmax(np.ptp(V0[np.unique(F)], 0))); lo = V0[np.unique(F)].min(0); H = np.ptp(V0[np.unique(F)][:, u]); x = abs(V0[:, 0]) / H; z = (V0[:, u] - lo[u]) / H; print('up axis', u, 'height', H)
    pick = (z > .29) & (z < .525) & (x < .125); fq = q[pick[q].all(1)]; ids, k = np.unique(fq, return_inverse=True); out['thighF'] = k.reshape(fq.shape).astype('i'); print('thigh points', len(ids))
    for w in ('w1', 'w2', 'w3', 'w4', 'w5', 'w6'):
        B = np.load(T + w + '.npz')['body'].astype(float); X = []
        for b in B: n = np.zeros_like(b); g = np.cross(b[F[:, 1]] - b[F[:, 0]], b[F[:, 2]] - b[F[:, 0]]); [np.add.at(n, F[:, i], g) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; X.append((b + (.017 - .011 * np.clip((z[:len(b)] - .46) / .05, 0, 1))[:, None] * n)[ids])
        out[w + 'thigh'] = np.array(X, 'f')
    np.savez(FILE, **out)
if __name__ == '__main__': main()
