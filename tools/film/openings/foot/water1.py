"""Opening 1, step 2: puddle, trembling water, the burst, hopping pebbles. All worked out in numpy, nothing drawn.   python3 water1.py  makes water.npz"""
import sys, os, math
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender'); D = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
if B not in sys.path: sys.path.insert(0, B)
import numpy as np
from opening_elephant import speck, V3, nets
FPS, N = 24, 146
STEPS = [(-1., .30), (-.5, .60), (-.12, 1.), (.5, .60), (1., 1.), (1.5, .75), (2., 2.2), (2.5, .5), (3., .7), (3.5, .4), (4., .6), (5., .5)]      # moment, how hard the ground jumps at the puddle
C0, LEVEL, FOOT = V3(.36, .50, 0), -.009, V3(.03, .395, 0)
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def shore(x, y):
    """Distance to the bank, negative over the water."""
    dx, dy = x - C0[0], (y - C0[1]) * 1.42; r = np.hypot(dx, dy) + 1e-6; a = np.stack([dx / r * .9, dy / r * .9, 0 * r + 2.3], -1); p = np.stack([x, y, 0 * x], -1)
    return r - (.80 + .30 * (speck(a, 1.3) - .5) + .20 * (speck(a, 3.1) - .5)) + .10 * (speck(p, 5.) - .5) + .035 * (speck(p, 17.) - .5)


def basin(x, y, base):
    """The land with the puddle in it."""
    s = shore(x, y); p = np.stack([x, y, 0 * x], -1); near = 1 - sm((s - .10) / .55); z = base * (1 - near) + near * .004
    z = z + near * (.010 * sm((s + .02) / .12) - .034 * sm(-(s - .015) / .24)) + (1 - sm((s - .7) / .5)) * (.007 * (speck(p, 14.) - .5) + .0055 * (speck(p, 37.) - .5) + .0028 * (speck(p, 90.) - .5) + .014 * np.clip(speck(p + 9, 10.) - .62, 0, 1) * sm(s / .1))
    d = np.hypot(x - FOOT[0], y - FOOT[1]); return np.where(d < .24, np.minimum(z, -.031 + .05 * sm((d - .17) / .07)), z)


GX, GY = np.arange(-.72, 1.42, .007), np.arange(-.32, 1.32, .007)
def waves():
    X, Y = np.meshgrid(GX, GY, indexing='ij'); s = shore(X, Y); bed = basin(X, Y, 0 * X); wet = (bed < LEVEL) & (s < .06); h = np.clip(LEVEL - bed, 0, 1); c2 = np.clip(9.8 * h, .03, .34); g = np.random.RandomState(5); dx = .007; dt = 1 / 480; P = np.stack([X, Y, 0 * X], -1); n1, n2 = speck(P, 16.) - .5, speck(P + 3, 27.) - .5; bank = np.exp(-((s + .035) / .030) ** 2); foot = np.hypot(X - FOOT[0], Y - FOOT[1]); k = lambda a, b: (wet & b)
    e, v = np.zeros_like(X), np.zeros_like(X); out = []; T0 = -1.2; drops = []
    for ts, A in STEPS:      # grains that hop fall back into the water a moment later: each makes a ring
        for _ in range(int(9 * A)): drops.append((ts + g.uniform(.07, .26), g.uniform(.0, 1.05), g.uniform(.15, .95), .5 * min(A, 1)))
    for _ in range(420): u = g.rand(); drops.append((2.16 + .62 * u ** .7, FOOT[0] + g.normal() * .55, FOOT[1] + g.normal() * .45, g.uniform(.3, 1.1)))
    big = [(ts + .03 + d, x + .02 * g.normal(), y + .02 * g.normal(), w * min(A, 1.1)) for ts, A in STEPS if ts < 1.9 for d, x, y, w in ((0., .60, .33, 1.), (.06, .42, .90, .8), (.12, .15, .12, .7))]      # clear rings
    drops.sort(); q = 0; m = wet.astype(float); inner = [np.roll(m, a, ax) * m for a, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
    for i in range(int((N / FPS - T0) / dt)):
        t = T0 + i * dt
        if abs(((t * FPS) + 1e-6) % 1) < dt * FPS and t > -1e-3 and len(out) < N: out.append((e * m).astype(np.float16))
        L = sum(w * (np.roll(e, a, ax) - e) for w, (a, ax) in zip(inner, ((1, 0), (-1, 0), (1, 1), (-1, 1)))) / dx ** 2; Lv = sum(w * (np.roll(v, a, ax) - v) for w, (a, ax) in zip(inner, ((1, 0), (-1, 0), (1, 1), (-1, 1)))) / dx ** 2; f = c2 * L + .00016 * Lv - .9 * v - 2. * e
        for ts, A in STEPS:
            u = t - ts
            if 0 <= u < .5: A = min(A, 1.2); f = f + A * (11. * bank * math.sin(2 * math.pi * 5.5 * u) * math.exp(-u * 7) + (19. * n1 * math.cos(2 * math.pi * 6.5 * u) + 13. * n2 * math.cos(2 * math.pi * 11 * u + 1)) * math.exp(-u * 6) * min(u / .02, 1))
        u = t - 1.985
        if 0 <= u < .10: f = f + 11 * np.exp(-((foot - .23) / .045) ** 2) * (1 - u / .10) + 12 * n1 * np.exp(-(foot / .5) ** 2)
        while q < len(drops) and drops[q][0] <= t: _, x, y, a = drops[q]; v += -.60 * a * (np.exp(-((X - x) ** 2 + (Y - y) ** 2) / .011 ** 2) - .25 * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / .022 ** 2)); q += 1
        for ts, x, y, a in big:
            u = t - ts
            if 0 <= u < .55: r2 = ((X - x) ** 2 + (Y - y) ** 2) / .052 ** 2; f = f + 150 * a * (r2 - .25) * np.exp(-r2) * math.sin(2 * math.pi * 5. * u) * math.exp(-u * 2.6)
        v = (v + dt * f) * m; e = e + dt * v; e = .022 * np.tanh(e / .022)
    return np.array(out), wet


class Burst:
    """The water thrown out by the foot: a crown that is a real sheet, tears into threads and drops, and falls back."""
    def __init__(s):
        g = np.random.RandomState(11); n = 170000; a = g.uniform(0, 2 * math.pi, n); u = g.rand(n); ring = lambda a, sd: np.interp(a % (2 * math.pi), np.linspace(0, 2 * math.pi, 97), np.r_[(q := (np.random.RandomState(sd).rand(96))), q[0]])
        fing = .45 * ring(a * .5, 1) + .30 * ring(a + .5 * u, 2) + .25 * ring(a * 2 + 1.1 * u, 4); fwd = .5 + .5 * np.cos(a - .25)      # more water lies in front of him
        amt = .62 + .55 * fwd; up = (2.95 * (1 - u) ** .8 + .3) * (.50 + .85 * fing) * (.70 + .30 * fwd); out = (1.35 + 1.45 * u * (1 - .35 * u)) * (.75 + .5 * ring(a, 3)) * (.75 + .4 * fwd); r = .185 + .03 * g.rand(n)
        s.p0 = np.stack([FOOT[0] + r * np.cos(a), FOOT[1] + r * np.sin(a), 0 * a + LEVEL], 1); s.v0 = np.stack([out * np.cos(a), out * np.sin(a), up], 1) + g.normal(size=(n, 3)) * .06; s.t0 = 1.985 + .075 * u + .006 * g.rand(n); lens = np.exp(-((a - .36) / .55) ** 2) + np.exp(-((a - .36 - 2 * math.pi) / .55) ** 2); s.w = amt * (1 - .45 * (1 - u)) * (1 - .45 * lens) * .62; s.v0[:, 2] *= 1 - .48 * lens; s.v0[:, :2] *= (1 - .15 * lens)[:, None]      # lower towards the lens, so that the foot is seen
        m = 5200; a = g.uniform(0, 2 * math.pi, m); f2 = .5 + .5 * np.cos(a - .25); sp = g.gamma(3., .33, m); el = np.radians(g.uniform(18, 74, m)); k = g.uniform(1.3, 3.9, m) * (.7 + .4 * f2); k = k * (1 - .35 * np.exp(-(((a - .36 + math.pi) % (2 * math.pi) - math.pi) / .5) ** 2)); s.dp = np.stack([FOOT[0] + .2 * np.cos(a), FOOT[1] + .2 * np.sin(a), 0 * a], 1); s.dv = np.stack([k * np.cos(el) * np.cos(a), k * np.cos(el) * np.sin(a), k * np.sin(el)], 1); s.dt = 1.99 + g.uniform(0, .09, m); s.dr = np.clip(.0016 * sp ** 1.6, .0007, .0085)
        s.mud = g.rand(m) < .13; k = 9000; j = g.randint(m, size=k); s.dp = np.r_[s.dp, s.dp[j] + g.normal(size=(k, 3)) * .03]; s.dv = np.r_[s.dv, s.dv[j] * g.uniform(.55, 1.15, (k, 1)) + g.normal(size=(k, 3)) * .28]; s.dt = np.r_[s.dt, s.dt[j] + g.uniform(0, .05, k)]; s.dr = np.r_[s.dr, g.uniform(.0006, .0016, k)]; s.mud = np.r_[s.mud, np.zeros(k, bool)]      # and the spray
    def fly(s, p, v, t0, t, drag): tau = np.maximum(t - t0, 0)[:, None]; k = drag; e = (1 - np.exp(-k * tau)) / k; vt = V3(0, 0, -9.81 / k); return p + vt * tau + (v - vt) * e, (v - vt) * np.exp(-k * tau) + vt
    def sheet(s, t, cell=.0085):
        """Surface of the thrown water: points, faces, speed."""
        from scipy.ndimage import gaussian_filter
        from scipy.spatial import cKDTree
        on = s.t0 < t; P, V = s.fly(s.p0[on], s.v0[on], s.t0[on], t, .55); w = s.w[on]; k = P[:, 2] > LEVEL - .012; P, V, w = P[k], V[k], w[k]
        if len(P) < 300: return None
        lo = P.min(0) - 6 * cell; n = np.ceil((P.max(0) - lo) / cell).astype(int) + 7; q = (P - lo) / cell; i = q.astype(int); f = q - i; G = np.zeros(n, np.float32)
        for c in range(8): d = np.array((c & 1, c >> 1 & 1, c >> 2 & 1)); np.add.at(G, tuple((i + d).T), (w * np.prod(np.where(d, f, 1 - f), 1)).astype(np.float32))
        G = gaussian_filter(G, 1.05); thr = .115; F = np.clip((thr - G) / thr, -1.5, 1).astype(np.float32); X, Q = nets(F, lo, cell)
        if len(X) < 10: return None
        i = cKDTree(P).query(X, k=3)[1]; return X, Q, V[i].mean(1)
    def drops(s, t):
        on = s.dt < t; P, V = s.fly(s.dp, s.dv, s.dt, t, .75); on &= P[:, 2] > LEVEL; on &= np.linalg.norm(P - V3(1.12, .77, .10), axis=1) > .10 + 26 * s.dr; return P[on], V[on], s.dr[on], s.mud[on]


class Hops:
    """Stones and grains on the shaken ground: every step throws them up a little, they fall, hop once more and lie elsewhere."""
    def __init__(s, n, seed, x0, x1, y0, y1, size, light=1., away=.015, near=9.):
        g = np.random.RandomState(seed); P = []
        while len(P) < n:
            x, y = g.uniform(x0, x1), g.uniform(y0, y1); q = shore(np.array([x]), np.array([y]))[0]
            if near > q > away and math.hypot(x - FOOT[0], y - FOOT[1]) > .30: P.append((x, y))
        s.p = np.array(P); s.r = size[0] * (size[1] / size[0]) ** (g.rand(n) ** 1.7); s.turn = g.uniform(0, 6.28, (n, 3)); d = np.hypot(*(s.p - FOOT[:2]).T); s.k = [(ts, A * light * g.gamma(2.2, .36, n) * (.012 / np.maximum(s.r, .005)) ** .30 * (1 / (.6 + .7 * d) if ts == 2. else 1), g.normal(size=(n, 2)) * .10, g.normal(size=(n, 3)) * 7) for ts, A in STEPS]
    def at(s, t):
        """Place, height over the ground, turn."""
        p, z, a = s.p.copy(), np.zeros(len(s.p)), s.turn.copy()
        for ts, v, side, spin in s.k:
            v = np.clip(v * .62, 0, 1.9)
            if t <= ts: continue
            tau = t - ts; T1 = 2 * v / 9.81; T2 = T1 * .42; z = np.maximum(z, np.where(tau < T1, v * tau - 4.905 * tau ** 2, np.where(tau < T1 + T2, .42 * v * (tau - T1) - 4.905 * (tau - T1) ** 2, 0))); u = np.minimum(tau, T1 + T2); p += side * (v * u)[:, None] * 2.2; a += spin * u[:, None]
        return p, np.maximum(z, 0), a


if __name__ == '__main__':
    import time
    t0 = time.time(); e, wet = waves(); np.savez_compressed(os.path.join(D, 'water.npz'), e=e, wet=wet); print('waves', e.shape, time.time() - t0, 's', wet.mean(), [round(float(np.abs(q).max()) * 1000, 1) for q in e[::6]], 'mm', [round(float(np.degrees(np.abs(np.gradient(q.astype(float), .007)[0]).max()))) for q in e[::6]], 'deg')
    b = Burst(); [print(t, [len(q) for q in (b.sheet(t) or [()])], len(b.drops(t)[0]), round(time.time() - t0), flush=True) for t in (2.04, 2.1, 2.2, 2.4, 2.6)]
