"""The elephant of the opening film: an Asian bull, 2.75 m at the shoulder, in metres, facing +X. Everything that moves is worked out here in numpy,
frame by frame, and only the finished skin goes to Blender (see opening_film.py).

    shape(cell)            the skin at rest (melted distance fields, meshed once and kept in a cache), its folds, bone weights and colours
    Gait(period, stride)   the walk: every foot stands still on the ground while it carries, the legs are solved from the feet up
    pose(t)                the place of every bone at time t; skin(bones) the points of the hide

The walk is that of real elephants (Hutchinson et al. 2006, Ren et al. 2008): lateral sequence, four beats, hind foot first and the forefoot of the
same side a quarter of a stride later; each foot carries for about 0.73 of the stride; no moment off the ground; the legs swing as columns,
the wrist folds strongly in the swing, the hind foot comes down beside the print of the forefoot.
"""
import os, math
import numpy as np

R = math.radians
V3 = lambda *a: np.array(a, float)


# ------------------------------------------------------------------ distance fields
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def cone(P, a, b, ra, rb, sy=1.):
    a, b = np.array(a, np.float32), np.array(b, np.float32); d = b - a; q = [P[k] - a[k] for k in range(3)]; t = np.clip((q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / (d @ d), 0, 1)
    return np.sqrt((q[0] - t * d[0]) ** 2 + ((q[1] - t * d[1]) / sy) ** 2 + (q[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)


def egg(P, c, r, tilt=0.):
    """Ellipsoid; tilt turns it about the y axis (degrees, top forward)."""
    x, y, z = P[0] - c[0], P[1] - c[1], P[2] - c[2]
    if tilt: s, k = math.sin(R(tilt)), math.cos(R(tilt)); x, z = x * k - z * s, x * s + z * k
    k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-3)


def spline(A, sub):
    A = np.array(A, float); n = len(A); out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = A[max(i - 1, 0)], A[i], A[i + 1], A[min(i + 2, n - 1)]
        for k in range(sub): t = k / sub; out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return np.array(out + [A[-1]])


def trilinear(F, lo, cell, p):
    q = np.clip((np.asarray(p) - lo) / cell, 0, np.array(F.shape) - 1.001); i = q.astype(int); f = q - i; out = 0
    for c in range(8):
        b = (c & 1, c >> 1 & 1, c >> 2 & 1); w = np.prod([f[..., k] if b[k] else 1 - f[..., k] for k in range(3)], 0); out = out + w * F[i[..., 0] + b[0], i[..., 1] + b[1], i[..., 2] + b[2]]
    return out


def nets(F, lo, cell):
    """Surface nets: one point per crossed cell, one quad per crossed edge."""
    S = F < 0; n = np.array(F.shape); c = np.zeros(n - 1, np.int8); acc = np.zeros((*(n - 1), 3), np.float32)
    for ax in range(3):
        o = [k for k in range(3) if k != ax]
        for u in (0, 1):
            for w in (0, 1):
                s0 = [slice(None, -1)] * 3; s0[o[0]] = slice(u, n[o[0]] - 1 + u); s0[o[1]] = slice(w, n[o[1]] - 1 + w); s1 = list(s0); s1[ax] = slice(1, None)
                a, b = F[tuple(s0)], F[tuple(s1)]; x = (a < 0) != (b < 0); t = np.where(x, a / np.where(x, a - b, 1), 0); acc[..., ax] += t * x; acc[..., o[0]] += u * x; acc[..., o[1]] += w * x; c += x
    on = c > 0; idx = np.full(n - 1, -1); idx[on] = np.arange(on.sum()); V = lo + cell * (np.argwhere(on) + acc[on] / c[on][:, None]); faces = []
    for ax in range(3):
        o = [(ax + 1) % 3, (ax + 2) % 3]; s1 = [slice(None)] * 3; s0 = list(s1); s0[ax] = slice(None, -1); s1[ax] = slice(1, None)
        a, b = S[tuple(s0)], S[tuple(s1)]; e = np.argwhere(a != b); e = e[(e[:, o[0]] > 0) & (e[:, o[1]] > 0)]
        def at(du, dv): q = e.copy(); q[:, o[0]] -= du; q[:, o[1]] -= dv; return idx[q[:, 0], q[:, 1], q[:, 2]]
        f = np.stack([at(1, 1), at(0, 1), at(0, 0), at(1, 0)], -1); flip = ~a[e[:, 0], e[:, 1], e[:, 2]]; f[flip] = f[flip][:, ::-1]; faces.append(f)
    return V, np.concatenate(faces)


_lat = np.random.RandomState(7).rand(32, 32, 32)
def speck(p, s):
    """Smooth random values 0..1 with patches 1/s wide."""
    q = np.asarray(p) * s + 40.; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); out = 0
    for c in range(8):
        b = (c & 1, c >> 1 & 1, c >> 2 & 1); w = np.prod([f[..., k] if b[k] else 1 - f[..., k] for k in range(3)], 0); out = out + w * _lat[(i[..., 0] + b[0]) % 32, (i[..., 1] + b[1]) % 32, (i[..., 2] + b[2]) % 32]
    return out


# ------------------------------------------------------------------ the bones at rest (left side; y > 0 is left)
NT = 16                                                  # pieces of the trunk
TB, TIP = V3(2.19, 0, 1.95), V3(2.37, 0, .30)            # trunk: base and tip at rest
TR = lambda t: .220 * (1 - t) ** 1.25 + .058 + .012 * t  # its radius
PIV = {'F': V3(.78, .30, 2.42), 'H': V3(-.93, .33, 1.92)}                   # top of the shoulder blade, hip
FORE = [V3(1.04, .41, 1.84), V3(.80, .44, 1.33), V3(.90, .44, .58), V3(.93, .44, 0)]      # shoulder, elbow, wrist, sole
HIND = [PIV['H'], V3(-.79, .41, .97), V3(-.90, .42, .30), V3(-.86, .42, 0)]              # hip, knee, ankle, sole: a pillar, the knee low and a little forward, the shin short
NECK, HEAD = V3(1.02, 0, 2.18), V3(1.52, 0, 2.34)
EYE = V3(1.905, .246, 2.418)      # middle of the eyeball, in the measure of the head
# the barrel: x, top, bottom, half width
BARREL = [(-1.56, 2.16, 1.84, .07), (-1.50, 2.32, 1.62, .27), (-1.32, 2.53, 1.42, .47), (-1.04, 2.70, 1.28, .60), (-.64, 2.83, 1.20, .69), (-.20, 2.88, 1.21, .73), (.20, 2.86, 1.24, .73),
          (.55, 2.78, 1.28, .67), (.86, 2.68, 1.32, .56), (1.12, 2.58, 1.40, .44), (1.30, 2.46, 1.56, .29), (1.38, 2.32, 1.82, .10)]


def fields(P, ax):
    """Distance to every part, for y >= 0; the names are those of the bones that carry them."""
    X, Y, Z = P; D = {}; q = spline(BARREL, 8); g = lambda c: np.interp(ax[0], q[:, 0], q[:, c])[:, None, None].astype(np.float32); cell = ax[0][1] - ax[0][0]
    top, bot, w = g(1), g(2), np.maximum(g(3), .03); mid = bot + (top - bot) * .44; h = np.where(Z > mid, top - mid, mid - bot); E = np.where(Z > mid, 1.80, 2.15)
    f = ((abs(Y) / w) ** E + (abs(Z - mid) / np.maximum(h, .03)) ** E) ** (1 / E) - 1; over = np.maximum(np.maximum(BARREL[0][0] - X, X - BARREL[-1][0]), 0); G = np.gradient(f, cell); b = np.clip(f / np.sqrt(sum(x * x for x in G) + .3), -.4, .4); b = np.where(over > 0, np.hypot(np.maximum(b, 0), over), b); del G
    for c, r, t, k in (((-1.08, .27, 2.14), (.36, .27, .34), 6, .14), ((-.82, .40, 2.34), (.18, .12, .11), 0, .16), ((.70, .27, 2.30), (.20, .15, .34), 14, .14), ((.92, .34, 1.86), (.27, .16, .40), 10, .12), ((1.12, 0, 1.62), (.26, .26, .32), 20, .12), ((-1.49, 0, 2.06), (.13, .11, .24), 0, .08), ((-.46, .44, 1.42), (.34, .20, .22), 0, .16)): b = smin(b, egg(P, c, r, t), k)
    D['ribs'] = b; D['neck'] = smin(cone(P, (.98, 0, 2.08), (1.50, 0, 2.24), .46, .37, .80), egg(P, (1.34, 0, 1.86), (.24, .15, .24)), .12); D['neck'] = smin(D['neck'], cone(P, (1.10, .13, 1.98), (1.60, .140, 2.04), .25, .195, 1.), .14)      # the cheek runs back into the throat
    # head: twin domes with a groove between, hollow temples, cheek bones, tusk sockets, jaw, pointed lip
    P0 = P; k_ = 1.10; P = [HEAD[0] + (P[0] - HEAD[0]) / k_, P[1] / k_, HEAD[2] + (P[2] - HEAD[2]) / k_]
    M_ = [P[0], abs(P[1]), P[2]]
    s = egg(P, (1.67, 0, 2.47), (.30, .300, .36)); s = smin(s, egg(M_, (1.64, .138, 2.735), (.240, .168, .215), -8), .085); s = smin(s, egg(M_, (1.49, .15, 2.54), (.21, .185, .26)), .10); s = smin(s, cone(P, (1.86, 0, 2.47), (2.10, 0, 2.05), .195, .222, 1.04), .11); s = smin(s, egg(P, (2.035, 0, 2.235), (.125, .185, .20), -20), .09)      # the root of the trunk swells under the hollow brow
    s = -smin(-s, egg(P, (2.130, 0, 2.600), (.130, .17, .24), 26), .12); s = -smin(-s, egg(M_, (1.785, .372, 2.575), (.150, .108, .165)), .075)
    s = smin(s, cone(M_, (1.82, .235, 2.495), (1.96, .185, 2.470), .046, .040), .085); s = smin(s, egg(M_, (1.885, .222, 2.350), (.115, .050, .042)), .06); s = smin(s, cone(M_, (1.62, .275, 2.27), (1.88, .205, 2.235), .080, .072), .08)      # brow ridge, pouch under the eye, cheek bone
    s = smin(s, cone(M_, (1.93, .150, 2.17), (2.15, .208, 1.80), .120, .092), .06); s = smin(s, egg(M_, (1.64, .135, 2.06), (.24, .140, .23), -20), .17); D['head'] = smin(s, smin(cone(P, (1.66, 0, 1.86), (1.93, 0, 1.655), .130, .062, .85), cone(P, (1.93, 0, 1.655), (2.05, 0, 1.60), .060, .026, .8), .04), .08); s = smin(s, egg(P, (1.985, 0, 1.845), (.135, .155, .17), -20), .07); D['head'] = s * k_; P = P0
    # trunk: round in front, flat behind
    d = TIP - TB; L = np.linalg.norm(d); u = d / L; a = X - TB[0]; c = Z - TB[2]; t = np.clip((a * u[0] + c * u[2]) / L, 0, 1); fr = a * -u[2] + c * u[0]; al = a * u[0] + c * u[2] - t * L; r = TR(t); fr = np.where(fr < 0, fr * 1.22, fr); D['trunk'] = np.sqrt(fr * fr + (Y / 1.04) ** 2 + al * al) - r
    # fore leg
    D['blade'] = cone(P, (.74, .30, 2.36), (1.00, .38, 1.90), .17, .23, .80)
    m = smin(cone(P, (1.03, .41, 1.84), (.85, .44, 1.40), .235, .205), cone(P, (.72, .40, 1.86), (.72, .44, 1.40), .19, .13), .10); D['arm'] = smin(m, egg(P, (.665, .45, 1.34), (.085, .085, .12)), .06)
    D['fore'] = smin(cone(P, (.83, .44, 1.34), (.890, .44, .68), .200, .134), egg(P, (.905, .45, 1.12), (.165, .145, .25)), .09); D['fore'] = smin(D['fore'], egg(P, (.690, .45, 1.375), (.075, .080, .115), -14), .05)
    D['hand'] = smin(smin(smin(egg(P, (.945, .44, .605), (.128, .142, .120)), egg(P, (.795, .44, .565), (.060, .075, .075)), .05), cone(P, (.890, .44, .54), (.900, .44, .22), .130, .140), .045), smin(cone(P, (.905, .44, .20), (.925, .44, .095), .140, .152), egg(P, (.928, .44, .056), (.172, .164, .078)), .05), .08)
    # hind leg
    D['thigh'] = smin(cone(P, (-.95, .34, 1.84), (-.80, .41, 1.02), .390, .222), smin(cone(P, (-1.20, .32, 1.78), (-.93, .40, 1.00), .25, .150), egg(P, (-.730, .41, .98), (.110, .160, .210)), .10), .12)
    D['shank'] = smin(cone(P, (-.80, .41, 1.02), (-.88, .42, .40), .222, .148), egg(P, (-.91, .42, .78), (.140, .150, .28), 8), .10)
    D['pes'] = smin(smin(egg(P, (-1.000, .42, .270), (.080, .095, .11)), cone(P, (-.885, .42, .40), (-.880, .42, .20), .148, .147), .05), smin(cone(P, (-.880, .42, .19), (-.862, .42, .09), .147, .156), egg(P, (-.862, .42, .056), (.174, .166, .078)), .05), .08)
    return {k: np.broadcast_to(v, (len(ax[0]), len(ax[1]), len(ax[2]))).astype(np.float32) for k, v in D.items()}


def shape(cell=.02, cache=None):
    """Everything that does not change with time. Kept in <cache>/elephant_<cell>.npz."""
    f_ = cache and os.path.join(cache, 'elephant2_%d.npz' % round(cell * 1e4))
    if f_ and os.path.exists(f_): return dict(np.load(f_))
    from scipy import sparse
    lo, hi = V3(-1.72, 0, -.06), V3(2.70, .92, 3.16); ax = [np.arange(l, h, cell, np.float32) for l, h in zip(lo, hi)]; ax[1] = ax[1] + cell / 2; lo[1] = cell / 2; P = np.meshgrid(*ax, indexing='ij', sparse=True); D = fields(P, ax)
    leg = lambda *k: smin(smin(D[k[0]], D[k[1]], .06), D[k[2]], .05); body = smin(D['ribs'], D['neck'], .16); torso = body.copy(); body = smin(body, D['blade'], .10); body = smin(body, leg('arm', 'fore', 'hand'), .10); body = smin(body, leg('thigh', 'shank', 'pes'), .11); body = smin(body, D['head'], .16)
    F = smin(body, smin(D['head'], D['trunk'], .08), .03); F = np.minimum(F, smin(D['head'], D['trunk'], .08)); F = np.maximum(F, -P[2]); torso = smin(torso, D['blade'], .1); torso = smin(torso, D['thigh'], .10); torso = smin(torso, D['arm'], .10)
    both = lambda A: np.concatenate([A[:, ::-1], A], 1); FF = both(F); lo2 = lo.copy(); lo2[1] = -ax[1][-1]; V, faces = nets(FF, lo2, cell)
    if len(V) < 1000: raise SystemExit('no skin')
    # normals and weights
    Gn = np.gradient(FF, cell); N = np.stack([trilinear(g, lo2, cell, V) for g in Gn], -1); del Gn; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-6
    A = V * [1, 0, 1] + np.abs(V) * [0, 1, 0]; dist = {k: trilinear(v, lo, cell, A) for k, v in D.items()}; J = ['pelvis', 'loin', 'ribs', 'neck', 'head'] + ['t%d' % k for k in range(NT)] + [b + s for s in 'LR' for b in ('blade', 'arm', 'fore', 'hand', 'thigh', 'shank', 'pes')]
    names = ['ribs', 'neck', 'head', 'trunk', 'blade', 'arm', 'fore', 'hand', 'thigh', 'shank', 'pes']; soft = np.array([.07, .07, .05, .035, .06, .05, .045, .035, .06, .045, .035]); dd = np.array([dist[k] for k in names]); w = np.exp(-np.clip(dd - dd.min(0), 0, 2) / soft[:, None]); w[w < .02] = 0; w /= w.sum(0)
    x, y, z = V.T; W = np.zeros((len(J), len(V))); i = J.index; r = w[0]; ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); a = ease((x + .95) / .75); b = ease((x + .15) / .85); W[0] = r * (1 - a); W[1] = r * a * (1 - b); W[2] = r * b; W[3], W[4] = w[1], w[2]
    d = TIP - TB; L = np.linalg.norm(d); tt = np.clip((V - TB) @ d / L / L, 0, 1) * NT - .5
    for k in range(NT): W[i('t%d' % k)] = w[3] * np.clip(1 - abs(np.clip(tt, 0, NT - 1) - k), 0, 1)
    for k, n in enumerate(names[4:]):
        for s in 'LR': W[i(n + s)] = w[4 + k] * ((y > 0) if s == 'L' else (y <= 0))
    tr_ = w[3]; e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 3]], faces[:, [3, 0]]]); M = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V),) * 2).tocsr(); M = M + M.T; M = sparse.diags(1 / np.asarray(M.sum(1)).ravel()) @ M
    soft_ = np.where((z < 1.45) & (tr_ < .5) & ((x > 0) | (z < .60)), .26, .5)      # sharp joints in the legs, soft ones in the flesh above
    for _ in range(int(8 * (.02 / cell) ** 2)): W = W + soft_ * ((M @ W.T).T - W)
    W[W < .008] = 0; W /= W.sum(0); ws = lambda *k: sum(W[J.index(q)] for q in k); ay = abs(y)
    # folds that the mesh itself can carry
    wob, wob2 = speck(V, 3.) - .5, speck(V, 7.) - .5; bell = lambda t, m, s: np.exp(-((t - m) / s) ** 2); crease = lambda ph, p=3: ((.5 + .5 * np.cos(2 * math.pi * ph)) ** p); D_ = np.zeros(len(V))
    trunk = ws(*['t%d' % k for k in range(NT)]); s_ = np.clip((V - TB) @ d / L / L, -.12, 1); step = np.interp(s_, [-.12, .3, .7, 1], [0, 5.6, 14.5, 25]); front = np.clip(.55 + .75 * N[:, 0], .10, 1); tw = np.clip(trunk + .75 * W[i('head')] * (x > 2.0) * (z > 1.9), 0, 1); D_ -= .012 * crease(step + .55 * wob + .18 * wob2) * tw * front * np.interp(s_, [-.1, .1, 1], [.45, 1, .55])
    fl, hl = ws('foreL', 'handL', 'armL', 'foreR', 'handR', 'armR'), ws('shankL', 'pesL', 'thighL', 'shankR', 'pesR', 'thighR')
    for wl, kn, an, sg in ((fl, .62, .20, 1), (hl, .92, .27, -1)):
        D_ -= (.0070 if sg > 0 else .0040) * crease(z / .070 + 2.2 * wob + .6 * wob2 + sg * .8 * x) * bell(z, kn, .13) * np.clip(speck(V, 4.) * 2.4 - .5, 0, 1) * wl; D_ -= .0042 * crease((z + .25 * x * sg) / .062 + 2.6 * wob + .9 * wob2, 4) * bell(z, an, .10) * np.clip(speck(V, 5.) * 2.6 - .75, 0, 1) * wl; D_ -= .008 * crease((z + sg * .5 * x) / .10 + 1.9 * wob, 4) * bell(z, kn + .36, .22) * wl
    up = np.clip(N[:, 2], 0, 1)
    D_ -= .013 * crease((x - .60 * z) / .135 + 1.9 * wob, 4) * bell(x, -.42, .20) * bell(z, 1.55, .28) * (ay > .2); D_ -= .018 * crease((x + .55 * z) / .12 + 1.2 * wob, 4) * bell(x, .52, .13) * bell(z, 1.50, .30) * (ay > .2)      # flank, behind the elbow
    D_ -= .020 * crease((.7 * z - ay) / .10 + 1.0 * wob, 4) * bell(x, 1.26, .20) * bell(z, 1.75, .30) * (N[:, 0] > -.2); D_ -= .010 * crease((x + .25 * z) / .105 + 1.6 * wob, 4) * W[i('neck')] * np.clip(1.3 - 1.6 * up, 0, 1)
    D_ -= .0045 * crease((x + .1 * z) / .17 + 2.6 * wob, 5) * ws('ribs', 'loin', 'pelvis') * np.clip(1 - up * 1.3, 0, 1) * np.clip((z - 1.2) * 3, 0, 1); D_ -= .008 * crease((z - .35 * x) / .16 + 2.2 * wob, 4) * bell(x, -1.15, .22) * bell(z, 1.75, .45) * (ay > .1)
    D_ += .030 * wob * ws('ribs', 'loin', 'pelvis') + .010 * wob2; D_ -= .010 * crease((z + .3 * x) / .09 + 1.1 * wob) * W[i('head')] * bell(x, 1.60, .18) * bell(z, 2.05, .22)
    hx, hz = (x - HEAD[0]) / 1.1 + HEAD[0], (z - HEAD[2]) / 1.1 + HEAD[2]; de = np.hypot(hx - EYE[0], (hz - EYE[2]) * 1.25); D_ -= .0075 * crease(de / .042 + .7 * wob + .3 * wob2, 3) * np.exp(-((de - .13) / .055) ** 2) * W[i('head')] * (ay > .18); D_ -= .006 * crease((hz + .35 * hx) / .075 + 1.5 * wob, 4) * W[i('head')] * bell(hz, 2.42, .16) * (hx > 1.9)
    ribs_ = np.clip(1 - abs(z - 2.0) / .55, 0, 1) * bell(x, .05, .55) * (ay > .35); D_ += .005 * np.cos(2 * math.pi * (x + .28 * z) / .155) * ribs_ * (.4 + speck(V, 1.5))
    V2 = V + N * D_[:, None]; V2[:, 2] = np.where(z < .02, z, np.maximum(V2[:, 2], .004))
    flat = {'V': V2.astype(np.float32), 'faces': faces.astype(np.int32), 'N': N.astype(np.float32), 'W': W.T.astype(np.float32), 'J': np.array(J), 'fold': np.clip(-D_ / .014, 0, 1).astype(np.float32), 'torso': both(torso)[::2, ::2, ::2], 'tlo': lo2, 'tcell': np.array(cell * 2), 'trunk': trunk.astype(np.float32), 'head': W[i('head')].astype(np.float32)}
    if f_: os.makedirs(cache, exist_ok=True); np.savez(f_ + '.tmp.npz', **flat); os.replace(f_ + '.tmp.npz', f_)
    return flat


# ------------------------------------------------------------------ the walk
def rot(axis, deg):
    a = R(deg); c, s = math.cos(a), math.sin(a); M = np.eye(4); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[axis]; M[i, i] = M[j, j] = c; M[i, j], M[j, i] = -s, s; return M


def move(v): M = np.eye(4); M[:3, 3] = v; return M
def about(p, *rs):
    """Turns about the point p, the first named last applied."""
    M = move(p)
    for r in rs: M = M @ r
    return M @ move(-np.asarray(p))


def smooth(t): t = min(max(t, 0), 1); return t * t * t * (t * (6 * t - 15) + 10)
def hump(p, m, w): d = (p - m + .5) % 1 - .5; return math.exp(-(d / w) ** 2)
def frame(a, b, side=(0, 1, 0)):
    """A place at a, its -z axis towards b, y as near as possible to side."""
    z = (a - b) / np.linalg.norm(a - b); x = np.cross(side, z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, a; return M


LAND = {'HL': 0., 'FL': .25, 'HR': .5, 'FR': .75}


class Walk:
    """period: seconds for one whole stride; stride: metres; t0: moment at which the left hind foot comes down; ground(x, y): height of the land."""
    def __init__(s, period=2., stride=1.88, t0=0., x0=0., ground=lambda x, y: 0., seed=1, heavy=0.):      # heavy: 1 lets the body sink and sway more over the standing foot
        s.heavy = heavy; s.T, s.L, s.t0, s.x0, s.ground = period, stride, t0, x0, ground; s.g = np.random.RandomState(seed); s.jit = s.g.uniform(-1, 1, (64, 4)); s.reach = {}; s.v = stride / period

    def foot(s, leg, t):
        """Where the sole is: middle of the sole, pitch in degrees (positive: heel up), how much it carries, 0 to 1, and how far through the swing (-1 if on the ground)."""
        fore = leg[0] == 'F'; sd = 1 if leg[1] == 'L' else -1; rest = (FORE if fore else HIND)[3]; duty = .745 if fore else .715; p = (t - s.t0) / s.T - LAND[leg]; n = math.floor(p); u = p - n; ahead = .46 if fore else .48; k = {'HL': 0, 'FL': 1, 'HR': 2, 'FR': 3}[leg]
        def spot(m): j = s.jit[m % 64, k]; X = s.x0 + rest[0] + (m + LAND[leg]) * s.L + ahead * duty * s.L + .035 * j; Y = sd * (rest[1] - .055) + .02 * s.jit[(m * 7 + 3) % 64, k]; return V3(X, Y, s.ground(X, Y))
        toe, heel = (.165, -.145) if fore else (.165, -.145); a = spot(n)
        if u < duty:
            w = u / duty; pitch = -7 * (1 - smooth(w / .07)) + (26 if fore else 17) * smooth((w - .80) / .20) ** 1.3; load = smooth(w / .12) * (1 - smooth((w - .84) / .16)); base, lift, sw = a, 0., -1
        else:
            w = (u - duty) / (1 - duty); b = spot(n + 1); q = smooth(w ** .92 * .97 + .03 * w); base = a + (b - a) * q; lift = (.065 if fore else .050) * math.sin(math.pi * w ** .85) ** 1.3; load = 0.; sw = w; top = 38 if fore else 24; e = 26 if fore else 17
            pitch = e + (top - e) * smooth(w / .38) if w < .38 else top + (-7 - top) * smooth((w - .38) / .58)
        c, d = math.cos(R(pitch)), math.sin(R(pitch)); low = toe if pitch > 0 else heel; g = lambda e_: V3(e_ * c, 0, -e_ * d)        # the lowest edge stays where it is on the ground
        c_ = base + V3(low, 0, 0) - g(low) + V3(0, 0, lift)
        if u >= duty:      # in the swing it is the wrist (the ankle) that travels evenly; the foot hangs from it
            h = .58 if fore else .30; off = lambda ang, lo_: lo_ - lo_ * math.cos(R(ang)) + h * math.sin(R(ang)); x0, x1 = a[0] + off(e, toe), b[0] + off(-7, heel); c_[0] = x0 + (x1 - x0) * q - h * math.sin(R(pitch))
        return c_, pitch, load, sw

    def pose(s, t):
        """Every bone's movement from its place at rest: a dict of 4x4, without trunk, ears and tail, which swing by themselves."""
        p = (t - s.t0) / s.T; c = lambda f, ph: math.cos(2 * math.pi * f * (p - ph)); slow = lambda f, k: math.sin(2 * math.pi * (f * t + k)) ; X = s.x0 + s.v * (t - s.t0) + .012 * c(2, .16); B = {}
        h = s.heavy; z = -.040 - .006 * h + (.016 + .011 * h) * c(2, .13) + .005 * h * c(4, .10) + s.ground(X, 0); y = (.045 + .030 * h) * c(1, .47); base = move((X, y, z))
        mid = V3(-.2, 0, 2.0); M = B['loin'] = base @ about(mid, rot('x', (1.0 + 1.0 * h) * c(1, .47)), rot('y', (.5 + .4 * h) * c(2, .05)))
        B['pelvis'] = M @ about((-.6, 0, 2.2), rot('z', -3.2 * c(1, .02)), rot('x', (2.3 + .8 * h) * c(1, .40)), rot('y', 1.0 * c(2, .10)))
        B['ribs'] = M @ about((.2, 0, 2.2), rot('z', -2.4 * c(1, .27)), rot('x', (2.0 + .8 * h) * c(1, .64)), rot('y', .9 * c(2, .38)))
        B['neck'] = B['ribs'] @ about(NECK, rot('z', 1.8 * c(1, .33) + 2.5 * slow(.11, .3)), rot('y', 2.4 * c(2, .39) + 1.2 * slow(.17, .1)), rot('x', -1.2 * c(1, .64)))
        B['head'] = B['neck'] @ about(HEAD, rot('z', 1.6 * c(1, .40) + 2.0 * slow(.13, .55)), rot('y', 2.2 * c(2, .45) + 1.6 * slow(.19, .4)), rot('x', 1.8 * c(1, .70)))
        for leg in LAND:
            fore = leg[0] == 'F'; sd = 1 if leg[1] == 'L' else -1; m = lambda v: V3(v[0], v[1] * sd, v[2]); sole, pitch, load, sw = s.foot(leg, t); J = [m(q) for q in (FORE if fore else HIND)]; carry = B['ribs' if fore else 'pelvis']; to = lambda M_, q: (M_ @ np.append(q, 1))[:3]
            twist = math.degrees(math.atan2(carry[1, 0], carry[0, 0])) * .35; S = move(sole) @ rot('z', twist) @ rot('y', pitch) @ move(-J[3]); B[('hand' if fore else 'pes') + leg[1]] = S; low = to(S, J[2])
            if fore:
                pv = m(PIV['F']); P_ = to(carry, pv); r0, r1 = J[2] - pv, low - P_; ang = math.degrees(math.atan2(r1[0], -r1[2]) - math.atan2(r0[0], -r0[2])); a = -.74 * ang - (0 if sw < 0 else 5 * math.sin(math.pi * sw)); sl = V3(0, 0, .020 * load - .012); bl = carry @ move(sl) @ about(pv, rot('y', a)); B['blade' + leg[1]] = bl; h = to(bl, J[0])
                B['blade' + leg[1]] = bl
            else: h = to(carry, J[0])
            l1, l2 = np.linalg.norm(J[1] - J[0]), np.linalg.norm(J[2] - J[1]); d = low - h; D_ = np.linalg.norm(d); s.reach.setdefault(leg, []).append(D_ / (l1 + l2)); over = D_ - .994 * (l1 + l2)
            if over > 0: h = h + d / D_ * over; D_ -= over
            u = d / np.linalg.norm(d); a = (l1 * l1 - l2 * l2 + D_ * D_) / (2 * D_); k = math.sqrt(max(l1 * l1 - a * a, 0)); pole = V3(-1, .10 * sd, 0) if fore else V3(1, .16 * sd, 0); pole = carry[:3, :3] @ pole; q = pole - u * (pole @ u); q /= np.linalg.norm(q); kn = h + u * a + q * k
            for n, (a0, a1, b0, b1) in zip(('arm', 'fore') if fore else ('thigh', 'shank'), ((J[0], J[1], h, kn), (J[1], J[2], kn, low))): B[n + leg[1]] = frame(b0, b1, carry[:3, 1]) @ np.linalg.inv(frame(a0, a1))
        s.load = {leg: s.foot(leg, t)[2] for leg in LAND}; return B


# ------------------------------------------------------------------ skin on bones: dual quaternions, so that bent joints keep their volume
def quat(M):
    m = M[:3, :3]; t = np.trace(m)
    if t > 0: r = math.sqrt(1 + t) * 2; q = [.25 * r, (m[2, 1] - m[1, 2]) / r, (m[0, 2] - m[2, 0]) / r, (m[1, 0] - m[0, 1]) / r]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; r = math.sqrt(max(1 + m[i, i] - m[j, j] - m[k, k], 1e-9)) * 2; q = [0] * 4; q[0] = (m[k, j] - m[j, k]) / r; q[i + 1] = .25 * r; q[j + 1] = (m[j, i] + m[i, j]) / r; q[k + 1] = (m[k, i] + m[i, k]) / r
    return np.array(q)


def qmul(a, b):
    w, x, y, z = np.moveaxis(a, -1, 0); W, X, Y, Z = np.moveaxis(b, -1, 0); return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)


class Skin:
    """Points that follow the bones. W: points by bones."""
    def __init__(s, V, W): s.V = np.asarray(V, np.float32); k = min(6, W.shape[1]); s.i = np.argsort(-W, 1)[:, :k]; w = np.take_along_axis(W, s.i, 1); s.w = (w / w.sum(1, keepdims=True)).astype(np.float32)
    def __call__(s, Ms):
        """Ms: bones by 4x4."""
        q = np.array([quat(M) for M in Ms]); q[(q @ q[2]) < 0] *= -1; t = np.array([M[:3, 3] for M in Ms]); e = .5 * qmul(np.concatenate([np.zeros((len(t), 1)), t], 1), q); a = q[s.i]; f = np.sign((a * a[:, :1]).sum(-1, keepdims=True)); f[f == 0] = 1
        w = s.w[..., None] * f; r = (w * a).sum(1); d = (w * e[s.i]).sum(1); n = np.linalg.norm(r, axis=1, keepdims=True); r /= n; d /= n; v = s.V; u = r[:, 1:]; c = 2 * np.cross(u, v); out = v + r[:, :1] * c + np.cross(u, c); tr = 2 * (r[:, :1] * d[:, 1:] - d[:, :1] * u + np.cross(u, d[:, 1:])); return (out + tr).astype(np.float32)


# ------------------------------------------------------------------ ears, tusks, nails, tail
HK = 1.10
def hp(x, y, z): return V3(HEAD[0] + (x - HEAD[0]) * HK, y * HK, HEAD[2] + (z - HEAD[2]) * HK)        # a place on the head, in its own measure before it was enlarged


EU, EV = 41, 19
def ear(sd):
    """An Asian ear as a sheet of EU by EV points, along the edge and from the root outwards: a drawn-out triangle, its upper edge folded forward and hanging over, its rim thin, wavy and torn."""
    rim = spline([(.00, .235), (-.10, .335), (-.27, .375), (-.44, .320), (-.555, .170), (-.580, -.03), (-.525, -.23), (-.415, -.41), (-.285, -.560), (-.175, -.600), (-.085, -.50), (-.02, -.29)], 8); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rim, axis=0), axis=1))]; q = np.linspace(0, d[-1], EU); rim = np.stack([np.interp(q, d, rim[:, k]) for k in (0, 1)], 1); P = np.zeros((EU, EV, 3)); g = np.random.RandomState(3 + (sd > 0)); torn = 1 - .028 * g.rand(EU) - .06 * np.exp(-((np.arange(EU) - (22 if sd < 0 else 26)) / .8) ** 2) - .04 * np.exp(-((np.arange(EU) - 30) / .7) ** 2)
    for i in range(EU):
        a = i / (EU - 1); root = np.array((-.012 - .02 * math.sin(math.pi * a), .200 - .44 * a)); e = (rim[i] - root) * torn[i]; L = np.linalg.norm(e); u = e / L; f = smooth((.60 - a) / .34); r0 = 1 - .20 * f      # how much of the edge hangs over
        for j in range(EV):
            r = (j / (EV - 1)) ** .9; s = min(r, r0) * L; o = .045 + .16 * min(r, r0) ** .8 * (1 - .3 * a) - .05 * r * r + .012 * math.sin(19 * a + 2.4 * r) * r + .008 * math.sin(41 * a + 1) * r ** 3
            if r > r0: w = (r - r0) * L; k = .034; b = min(w / k, 2.5); s += k * math.sin(b); o += k * (1 - math.cos(b)); w = max(0, w - 2.5 * k); s += w * math.cos(2.5); o += w * math.sin(2.5) * .5
            x, z = root + u * s; P[i, j] = hp(1.56 + x * 1.16, 0, 2.50 + z * 1.14) + V3(0, sd * (.335 + o), 0)
    return P.reshape(-1, 3)


def tusk(sd):
    c = spline([hp(2.02, .165 * sd, 1.98), hp(2.15, .232 * sd, 1.74), hp(2.31, .292 * sd, 1.50), hp(2.54, .312 * sd, 1.365), hp(2.79, .275 * sd, 1.37), hp(2.99, .205 * sd, 1.475)], 7); n = len(c); r = .053 * (1 - (np.arange(n) / (n - 1)) ** 2.6 * .86); return c, r


TAIL = np.array([(-1.42, 0, 2.18), (-1.50, 0, 2.10), (-1.545, 0, 1.98), (-1.56, 0, 1.84), (-1.565, 0, 1.70), (-1.565, 0, 1.56), (-1.56, 0, 1.42), (-1.555, 0, 1.28), (-1.55, 0, 1.14), (-1.55, 0, 1.00), (-1.55, 0, .86)]) - [.10, 0, 0]


class Bull:
    """The living animal: walk, and all that swings after it. run(t0, n, fps) goes through the time and keeps for each picture the bones, ears, tail and dress."""
    def __init__(s, walk, cell=.02, cache=None, dress=None, wind=None, seed=1):
        from opening_cloth import Cloth
        s.walk = walk; s.S = shape(cell, cache); s.J = [str(j) for j in s.S['J']]; s.skin = Skin(s.S['V'], s.S['W']); s.wind = wind; g = s.g = np.random.RandomState(seed); s.dress = dress; s.ph = g.uniform(0, 1, 12)
        s.nodes = TB + (TIP - TB) * np.linspace(0, 1, NT + 1)[:, None]; tr = s.trunk = Cloth(s.nodes, 6.); tr.cord(range(NT + 1), 2e-5); tr.g = V3(0, 0, -1.5); tr.drag = .8; q = np.linspace(0, 1, NT + 1); tr.hold(np.arange(NT + 1), 70 * (1 - q) ** 2 + 11, 0); tr.lag = 5.5 * (1 - q) + 1.6; tr.pin([0])
        s.ears = []
        for sd in (1, -1): P = ear(sd); c = Cloth(P, .005); c.sheet(EU, EV, 2e-4, 3e-3, .12); j = np.tile(np.linspace(0, 1, EV), EU); c.hold(np.arange(len(P)), 34 + 900 * (1 - j) ** 3, 0); c.lag = 3.5 + 22 * (1 - j); c.pin(np.arange(0, len(P), EV)); c.g = V3(0, 0, -2.); c.drag = 1.5; s.ears.append((c, P, sd))
        t = s.tail = Cloth(TAIL, .5); t.cord(range(len(TAIL)), 4e-3); t.pin([0, 1]); t.drag = .5; t.hold(np.arange(len(TAIL)), 7 * (1 - np.linspace(0, 1, len(TAIL))) + 1.5, 0); t.lag = .8 + 2 * (1 - np.linspace(0, 1, len(TAIL)))
        s.rec = []

    def trunk_goal(s, H, t):
        """The trunk is carried: it hangs in a slow S, its tip turned in, never quite the same."""
        w = lambda f, k: math.sin(2 * math.pi * (f * t + s.ph[k])); a = np.zeros(NT); q = (np.arange(NT) + .5) / NT; a += 6 - 9 * q + 58 * np.clip(q - .52, 0, 1) ** 1.35 + (5 * w(.23, 0) + 3 * w(.41, 1)) * q + 14 * np.clip(q - .6, 0, 1) * (1 + w(.31, 2)); b = (5 + 6 * s.walk.heavy) * w(.27, 3) * q; L = np.linalg.norm(TIP - TB) / NT
        P = [TB]; base = math.degrees(math.atan2(TIP[0] - TB[0], TB[2] - TIP[2]))
        for k in range(NT): A, B_ = R(base - a[k]), R(b[k]); P.append(P[-1] + L * V3(math.sin(A) * math.cos(B_), math.sin(B_), -math.cos(A) * math.cos(B_)))
        P = np.array(P); fall = H[:3, :3] * .55 + np.eye(3) * .45; return (P - TB) @ fall.T + (H @ np.append(TB, 1))[:3]

    def bones(s, t, dt, n):
        B = s.walk.pose(t); H = B['head']; tr = s.trunk; P = tr.step(dt, n, None, s.trunk_goal(H, t)); d0 = TIP - TB; d0 /= np.linalg.norm(d0); side = H[:3, 1]
        for k in range(NT):
            a, b = P[k], P[k + 1]; M1 = frame(a, b, side); M0 = frame(s.nodes[k], s.nodes[k + 1]); side = M1[:3, 1]; M1[:3, 3] = (a + b) / 2; M0[:3, 3] = (s.nodes[k] + s.nodes[k + 1]) / 2; B['t%d' % k] = M1 @ np.linalg.inv(M0)
        for c, rest, sd in s.ears:
            k = s.ph[4] if sd > 0 else s.ph[4] + .06 + .11 * s.walk.heavy; u = (t * (.42 - .05 * s.walk.heavy) + k + s.walk.heavy * (.13 * math.sin(1.13 * t + 2) + .06 * math.sin(2.3 * t + sd))) % 1; beat = math.sin(math.pi * min(u / .62, 1)) ** 2; calm = .55 + .45 * math.sin(2 * math.pi * (.09 * t + s.ph[5])); ang = sd * -(4 + 32 * beat * calm); A, Z = hp(1.55, .33 * sd, 2.70), hp(1.55, .30 * sd, 2.26); ax = (A - Z) / np.linalg.norm(A - Z); r = R(ang); v = rest - Z; v = v * math.cos(r) + np.cross(ax, v) * math.sin(r) + np.outer(v @ ax, ax) * (1 - math.cos(r)) + Z; c.step(dt, n, s.wind, v @ H[:3, :3].T + H[:3, 3], 2)
        pv = B['pelvis']; s.tail.step(dt, n, None, TAIL @ pv[:3, :3].T + pv[:3, 3] + np.linspace(0, 1, len(TAIL))[:, None] ** 1.5 * V3(.07 * math.sin(2 * math.pi * (.31 * t + s.ph[7])), .42 * math.sin(2 * math.pi * (.5 * t + s.ph[6])) + .15 * math.sin(2 * math.pi * (.83 * t + s.ph[8])), .06)); return B

    def run(s, t0, n, fps=24, warm=5., sub=16):
        dt = 1 / fps; k0 = -int(warm * fps); first = True
        for k in range(k0, n + 1):
            t = t0 + k * dt
            if first:      # everything begins at its place
                H = s.walk.pose(t); M = H['head']; s.trunk.P = s.trunk_goal(M, t); s.trunk.goal = s.trunk.P.copy(); first = False
                for c, rest, sd in s.ears: c.P = rest @ M[:3, :3].T + M[:3, 3]; c.goal = c.P.copy()
                pv = H['pelvis']; s.tail.P = TAIL @ pv[:3, :3].T + pv[:3, 3]; s.tail.goal = s.tail.P.copy()
            B = s.bones(t, dt, sub)
            if s.dress: s.dress.step(s, B, t, dt) if k > k0 else s.dress.begin(s, B, t, sub)
            if k >= 0: s.rec.append(dict(t=t, B=np.array([B[j] for j in s.J]), load=dict(s.walk.load), ears=[c.P.copy() for c, _, _ in s.ears], tail=s.tail.P.copy(), dress=s.dress.state() if s.dress else None))
        return s.rec

    def body(s, r):
        """The hide in the picture r: feet spread under the load, flesh trembles when a foot comes down."""
        V = s.S['V']; out = V.copy(); x, y, z = V.T
        for leg, l in r['load'].items():
            c = (FORE if leg[0] == 'F' else HIND)[3]; sd = 1 if leg[1] == 'L' else -1; near = np.clip(1 - z / .24, 0, 1) * (((x > 0) == (leg[0] == 'F')) & ((y > 0) == (sd > 0)) & (x < 1.6)); q = .13 * l * near; out[:, 0] += (x - c[0]) * q; out[:, 1] += (y - sd * c[1]) * q; out[:, 2] -= .020 * l * np.clip(1 - abs(z - .22) / .2, 0, 1) * near
            w = s.walk; p = (r['t'] - w.t0) / w.T - LAND[leg]; age = (p - math.floor(p)) * w.T; h = V3(.75, .42 * sd, 1.75) if leg[0] == 'F' else V3(-.85, .42 * sd, 1.70); d = np.linalg.norm((V - h) * [1, 1, .8], axis=1); tau = age - d / 4.5; soft = np.exp(-(d / .55) ** 2) * (z > .9) * (s.S['trunk'] < .2); out[:, 2] += -.013 * soft * np.where(tau > 0, np.exp(-5.5 * np.maximum(tau, 0)) * np.sin(2 * math.pi * 3.4 * np.maximum(tau, 0)), 0)
        return s._follow(out, r['B'])

    def _follow(s, V, Ms): s.skin.V = V.astype(np.float32); return s.skin(Ms)


class Dress:
    """The great cloth over the back: it is laid on the animal, falls as it likes, is held under the saddle pad and swings against the walking legs."""
    def __init__(s, x0=-.98, x1=.62, wide=3.75, nu=37, nv=85, kg=1.1): s.x0, s.x1, s.wide, s.nu, s.nv, s.kg = x0, x1, wide, nu, nv, kg

    def touch(s, bull, B, load, t):
        """The hide as it is now, ready to be asked for the nearest place on it."""
        from scipy.spatial import cKDTree
        V = bull.body(dict(B=np.array([B[j] for j in bull.J]), load=load, t=t)); F = bull.S['faces']; S0 = bull.S['V']; near = (S0[:, 0] > -1.6) & (S0[:, 0] < 1.15) & (S0[:, 2] > .85); ids = np.flatnonzero(near)[::2]
        if not hasattr(s, 'fan'): from scipy import sparse; s.fan = [sparse.coo_matrix((np.ones(len(F)), (F[:, k], np.arange(len(F)))), (len(V), len(F))).tocsr() for k in range(4)]
        n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); N = sum(m[ids] @ n for m in s.fan); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; s.skin, s.nor, s.tree, s.all = V[ids], N, cKDTree(V[ids]), V

    def begin(s, bull, B, t, sub):
        from opening_cloth import Cloth
        u, v = np.meshgrid(np.linspace(0, 1, s.nu), np.linspace(-.5, .5, s.nv), indexing='ij'); P = np.stack([s.x0 + (s.x1 - s.x0) * u, v * s.wide, 0 * u], -1).reshape(-1, 3); c = s.c = Cloth(P, s.kg * (s.x1 - s.x0) * s.wide / len(P)); c.sheet(s.nu, s.nv, 2e-6, 6e-4, .035); s.uv = np.stack([u.ravel(), v.ravel() + .5], 1); top = (B['loin'] @ V4(0, 0, 0))[:3]
        s.touch(bull, B, bull.walk.load, t); c.P = P + [top[0], top[1], top[2] + 3.00]; c.goal = c.P.copy(); c.drag = 2.2; s.shift = np.zeros(3); s.vel = np.zeros(3); c.hits = [s.hit]; mid = np.flatnonzero(abs(P[:, 1]) < .30); c.hold(mid, 60, 12); g = c.P.copy(); g[:, 2] -= .1; c.step(2.2, 1100, None, None)
        c.pull[:] = 0; d, i = s.tree.query(c.P[mid]); s.mid = mid; full = np.flatnonzero((bull.S['V'][:, 0] > -1.6) & (bull.S['V'][:, 0] < 1.15) & (bull.S['V'][:, 2] > .85))[::2]; s.at = full[i]; s.off = c.P[mid] - s.all[s.at]; c.hold(mid, 1500, 60); s.last = s.all.mean(0); c.V[:] = [bull.walk.v, 0, 0]

    def hit(s, P, old):
        q = P + s.shift * (1 - s.done); d, i = s.tree.query(q, workers=1); n = s.nor[i]; a = ((q - s.skin[i]) * n).sum(1); m = .022; o = (a < m) & (d < .30); P = P.copy(); P[o] += (m - a[o])[:, None] * n[o]
        mv = P[o] - old[o] - s.vel * s.h; mv -= (mv * n[o]).sum(1)[:, None] * n[o]; P[o] -= .22 * mv; return P
    done = 1.; h = .002

    def step(s, bull, B, t, dt, n=20):
        load = dict(bull.walk.load); s.touch(bull, B, load, t); mv = s.all.mean(0) - s.last; s.last = s.all.mean(0); s.shift = mv; s.vel = mv / dt; s.h = dt / n; c = s.c; g0 = c.goal.copy(); g1 = g0.copy(); g1[s.mid] = s.all[s.at] + s.off
        for k in range(n): s.done = (k + 1) / n; c.goal = g0 + (g1 - g0) * (k / n); c.step(dt / n, 1, bull.wind, g0 + (g1 - g0) * ((k + 1) / n), 2)
    def state(s): return s.c.P.copy()


def V4(x, y, z): return np.array((x, y, z, 1.))
