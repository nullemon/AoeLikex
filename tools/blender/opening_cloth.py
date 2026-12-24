"""Cloth, cords and flesh that swing by their own weight, for the opening film. Plain numpy, no Blender: positions in metres, seconds, kilograms.

    c = Cloth(P, kg)                    points, mass of each
    c.sheet(nu, nv)                     threads of a woven sheet whose points stand in nu rows of nv: along, across, slanting, and stiffness against bending
    c.cord(ids, bend)                   a chain of points
    c.pin(ids); c.hold(ids, k, d)       points that follow c.goal exactly / are drawn towards it by a spring (k: 1/s2, d: 1/s)
    c.hits.append(f)                    f(P, V) moves points out of a body, returns P
    c.step(dt, n, wind)                 one picture forward in n small steps (extended position based dynamics, small steps)

Wind: an even stream with eddies of many sizes which drift along with it, so that waves run through a flag from the pole to the loose end;
the pressure on each patch comes from its own movement against the air.
"""
import numpy as np


class Wind:
    def __init__(s, mean, gust=.25, seed=1, sizes=(6., 3., 1.6, .9, .5, .3)):
        g = np.random.RandomState(seed); s.mean = np.array(mean, float); v = np.linalg.norm(s.mean); s.K, s.A, s.p, s.w = [], [], [], []
        for L in sizes:
            for _ in range(5):
                k = g.normal(size=3) * [1, 1, .7]; k *= 2 * np.pi / L / np.linalg.norm(k); a = np.cross(k, g.normal(size=3)); a *= gust * v * (L / sizes[0]) ** .28 / np.linalg.norm(a) / 1.9; s.K.append(k); s.A.append(a); s.p.append(g.uniform(0, 6.28)); s.w.append(g.normal() * .5 * v / L)
        s.K, s.A, s.p, s.w = map(np.array, (s.K, s.A, s.p, s.w)); s.swell = lambda t: 1 + .22 * np.sin(1.1 * t + seed) + .12 * np.sin(2.7 * t + 2 * seed)
    def __call__(s, P, t): return s.mean * s.swell(t) + np.sin((P - s.mean * t) @ s.K.T + s.p + s.w * t) @ s.A


class Cloth:
    def __init__(s, P, kg, seed=0):
        s.P = np.array(P, float); s.V = np.zeros_like(s.P); s.n = len(s.P); s.im = np.full(s.n, 1. / kg) if np.isscalar(kg) else 1. / np.asarray(kg, float); s.kg = 1 / s.im; s.goal = s.P.copy(); s.pull = np.zeros(s.n); s.lag = np.zeros(s.n); s.L = []; s.hits = []; s.quads = None; s.t = 0.; s.drag = .6; s.cd = 1.3; s.cf = .10; s.g = np.array((0, 0, -9.81)); s.reach = None

    def link(s, a, b, soft=0., rest=None):
        """Threads that share no point; soft: compliance in m/N (0: does not stretch)."""
        a, b = np.asarray(a).ravel(), np.asarray(b).ravel(); s.L.append((a, b, np.linalg.norm(s.P[a] - s.P[b], axis=1) if rest is None else np.broadcast_to(np.asarray(rest, float).ravel(), a.shape).copy(), soft))

    def sheet(s, nu, nv, warp=0., slant=2e-3, bend=.25, first=0):
        I = first + np.arange(nu * nv).reshape(nu, nv)
        for step, soft in ((1, warp), (2, bend)):
            for k in range(2 * step):
                q = [i for i in range(nu - step) if i % (2 * step) == k]
                if q: s.link(I[q], I[np.array(q) + step], soft)
                q = [i for i in range(nv - step) if i % (2 * step) == k]
                if q: s.link(I[:, q], I[:, np.array(q) + step], soft)
        for k in range(2):
            q = np.arange(k, nu - 1, 2)
            if len(q): s.link(I[q][:, :-1], I[q + 1][:, 1:], slant); s.link(I[q][:, 1:], I[q + 1][:, :-1], slant)
        a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); q = np.stack([a, b, c, d], 1); s.quads = q if s.quads is None else np.concatenate([s.quads, q]); s.w = np.maximum(np.bincount(s.quads.ravel(), minlength=s.n), 1); return I

    def cord(s, ids, bend=.01, soft=0.):
        ids = np.asarray(ids)
        for step, c in ((1, soft), (2, bend)):
            for k in range(2 * step):
                q = np.arange(len(ids) - step); q = q[q % (2 * step) == k]
                if len(q): s.link(ids[q], ids[q + step], c)

    def pin(s, ids): s.im[ids] = 0
    def hold(s, ids, k, d=0.): s.pull[ids] = k; s.lag[ids] = d
    def leash(s, ids, anchors, slack=1.004): """No point gets farther from its anchor than it was: keeps long sheets from stretching."""; s.reach = (np.asarray(ids), np.asarray(anchors), np.linalg.norm(s.P[ids] - s.P[anchors], axis=1) * slack)

    def air(s, wind):
        """Pressure and rubbing of the air on every patch, as acceleration of the points."""
        q = s.quads; p = s.P[q]; c = p.mean(1); n = np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 1]) * .5; A = np.linalg.norm(n, axis=1) + 1e-12; n /= A[:, None]; r = wind(c, s.t) - s.V[q].mean(1); vn = (r * n).sum(1); sp = np.linalg.norm(r, axis=1); f = .6 * A[:, None] * (s.cd * (np.abs(vn) * .45 + sp * .55)[:, None] * vn[:, None] * n + s.cf * sp[:, None] * (r - vn[:, None] * n)); out = np.zeros_like(s.P)
        for j in range(3): out[:, j] = np.bincount(q.ravel(), np.repeat(f[:, j] / 4, 4), s.n)
        return out * s.im[:, None]

    def step(s, dt, n=20, wind=None, goal=None, iters=1):
        h = dt / n; g0 = s.goal.copy(); g1 = g0 if goal is None else np.asarray(goal, float); vg = (g1 - g0) / dt; free = s.im > 0; push = s.pull > 0
        for k in range(n):
            a = np.where(free[:, None], s.g, 0.)
            if wind is not None and s.quads is not None:
                if k % 2 == 0: aero = s.air(wind)
                a = a + aero
            s.V += a * h; s.V *= 1 - min(s.drag * h, .5); g = g0 + (g1 - g0) * ((k + 1) / n)
            if push.any(): kk = s.pull[push][:, None]; d = s.lag[push][:, None]; s.V[push] = (s.V[push] + h * (kk * (g[push] - s.P[push]) + d * vg[push])) / (1 + h * d + h * h * kk)
            old = s.P.copy(); s.P += s.V * h; s.P[~free] = g[~free]
            for _ in range(iters):
                for a_, b, L, soft in s.L:
                    d = s.P[a_] - s.P[b]; l = np.sqrt((d * d).sum(1)) + 1e-12; w1, w2 = s.im[a_], s.im[b]; m = w1 + w2 + soft / (h * h); q = ((l - L) / l / np.maximum(m, 1e-12))[:, None] * d; s.P[a_] -= w1[:, None] * q; s.P[b] += w2[:, None] * q
                if s.reach is not None: i, an, L = s.reach; d = s.P[i] - s.P[an]; l = np.linalg.norm(d, axis=1) + 1e-12; o = (l > L) & free[i]; s.P[i[o]] = s.P[an[o]] + d[o] * (L[o] / l[o])[:, None]
                for f in s.hits: s.P = np.where(free[:, None], f(s.P, old), s.P)
            s.V = (s.P - old) / h; s.t += h
        s.goal = g1.copy(); return s.P


def finer(P, nu, nv, k):
    """The points of a sheet with k times finer mesh, through smooth curves."""
    from scipy.interpolate import CubicSpline
    A = P.reshape(nu, nv, 3); A = CubicSpline(np.arange(nu), A, axis=0)(np.linspace(0, nu - 1, (nu - 1) * k + 1)); A = CubicSpline(np.arange(nv), A, axis=1)(np.linspace(0, nv - 1, (nv - 1) * k + 1)); return A


def grid_faces(nu, nv): I = np.arange(nu * nv).reshape(nu, nv); return np.stack([I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()], 1)
