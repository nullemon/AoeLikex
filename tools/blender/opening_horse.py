"""The horses of the opening film: slim, high-necked Marwari horses with ears that turn inwards, 1.50 m at the withers, facing +X, metres.
Trunk and legs are drawn as sections along their length (front edge, back edge, thickness), so that the outline is a horse's outline: withers, dip of the back, loin,
sloping croup, point of the buttock, broad thigh, stifle, gaskin, the point of the hock. Muscles, the shoulder blade, the hollow of the flank, tendons and the windpipe
groove are then pressed into or raised from that shape. The gallop has four beats (hind, hind, fore, fore) and then a moment in the air with all legs gathered under the belly.

    Canter(period, stride, t0, x0, y0, lead)     .pose(t) -> dict of 4x4 for the bones J
"""
import os, math
import numpy as np
from opening_elephant import smin, cone, egg, nets, trilinear, speck, spline, frame, rot, move, about, smooth, Skin, V3, R

J = ['pelvis', 'loin', 'ribs', 'neck1', 'neck2', 'head'] + [b + s for s in 'LR' for b in ('arm', 'fore', 'cannon', 'hoof', 'thigh', 'gaskin', 'shank', 'foot', 'past', 'pasth', 'hamt', 'hamb')]
# x, top, bottom, half width, how pointed the top is
BARREL = [(-.80, 1.27, 1.13, .035, 1.9), (-.74, 1.362, 1.04, .11, 1.9), (-.62, 1.430, .98, .185, 1.9), (-.46, 1.468, .95, .232, 1.95), (-.34, 1.468, .935, .240, 1.9), (-.20, 1.445, .905, .246, 1.85), (-.04, 1.424, .862, .258, 1.8),
          (.10, 1.430, .815, .256, 1.7), (.20, 1.470, .792, .242, 1.5), (.31, 1.512, .795, .218, 1.32), (.42, 1.505, .820, .194, 1.36), (.56, 1.440, .88, .165, 1.6), (.66, 1.350, .96, .125, 1.8), (.73, 1.25, 1.05, .07, 1.9)]
# height, front edge, back edge, middle and half thickness across, squareness
FORE = [(1.40, .500, .360, .050, .030, 2.), (1.32, .560, .325, .080, .050, 2.), (1.22, .640, .300, .115, .068, 2.1), (1.12, .668, .300, .138, .078, 2.2), (1.02, .640, .335, .150, .074, 2.2), (.94, .614, .350, .158, .076, 2.1), (.87, .602, .374, .162, .071, 2), (.78, .588, .405, .162, .063, 2), (.68, .570, .444, .160, .050, 2), (.59, .558, .477, .158, .038, 2.1),
        (.53, .561, .478, .158, .040, 2.4), (.49, .565, .474, .158, .042, 2.6), (.455, .560, .474, .158, .038, 2.5), (.41, .549, .483, .158, .029, 2.2), (.32, .545, .484, .158, .0265, 2.2), (.25, .547, .478, .158, .029, 2.1), (.205, .553, .464, .158, .035, 2), (.17, .560, .474, .158, .032, 2), (.13, .577, .500, .158, .028, 2), (.092, .598, .508, .158, .037, 2), (.08, .604, .506, .158, .043, 2), (0, .642, .500, .158, .056, 2), (-.05, .660, .500, .158, .060, 2)]
HIND = [(1.40, -.42, -.58, .040, .025, 2.), (1.34, -.36, -.690, .080, .070, 2.), (1.26, -.290, -.775, .120, .112, 2.1), (1.17, -.240, -.800, .148, .118, 2.3), (1.07, -.222, -.790, .160, .108, 2.35), (.98, -.232, -.748, .168, .096, 2.3), (.91, -.242, -.735, .172, .092, 2.2), (.85, -.262, -.722, .171, .088, 2.1), (.78, -.312, -.712, .167, .080, 2), (.71, -.402, -.708, .160, .067, 2), (.655, -.505, -.722, .155, .050, 2),
        (.615, -.586, -.757, .152, .040, 2.2), (.585, -.614, -.768, .151, .039, 2.4), (.545, -.634, -.764, .150, .042, 2.4), (.50, -.650, -.752, .150, .036, 2.3), (.44, -.662, -.742, .149, .029, 2.2), (.33, -.669, -.738, .148, .0275, 2.2), (.25, -.667, -.743, .148, .030, 2.1), (.205, -.660, -.758, .148, .036, 2), (.17, -.652, -.746, .148, .032, 2), (.13, -.633, -.716, .148, .028, 2), (.092, -.612, -.704, .148, .037, 2), (.08, -.605, -.702, .148, .043, 2), (0, -.562, -.704, .148, .054, 2), (-.05, -.545, -.704, .148, .058, 2)]
# the head along its length: place, forehead side, jaw side, half width
SKULL = [(-.06, .035, -.040, .040), (-.02, .070, -.075, .066), (.05, .096, -.110, .082), (.12, .104, -.138, .086), (.19, .096, -.152, .078), (.26, .083, -.142, .064), (.33, .072, -.112, .054), (.41, .062, -.084, .047), (.49, .056, -.070, .045), (.56, .055, -.066, .049), (.60, .047, -.057, .048), (.625, .032, -.040, .040)]
BT, EL, KN, FE, HO = V3(.40, .10, 1.36), V3(.475, .160, .900), V3(.522, .158, .492), V3(.510, .158, .205), V3(.570, .158, 0)            # blade top, elbow, knee, fetlock, middle of the hoof sole
BU, HP = V3(-.765, .150, 1.20), V3(-.745, .151, .620)          # buttock and point of the hock: the hamstring runs from one to the other
HI, ST, HK, FT, HF = V3(-.525, .125, 1.180), V3(-.345, .170, .915), V3(-.690, .151, .570), V3(-.708, .148, .205), V3(-.635, .148, 0)     # hip, stifle, hock, fetlock, sole
N1, N2, PO = V3(.50, 0, 1.30), V3(.80, 0, 1.58), V3(1.00, 0, 1.845)            # neck root, middle, poll
# Muscles, seen from the side: (points x z, depth, width). Depth above 0 presses a furrow, below 0 raises a ridge. Only on the outer side.
LINES = [([(-.40, 1.43), (-.52, 1.33), (-.575, 1.20), (-.555, 1.06), (-.47, .95)], 0.0023, 0.030),          # between the croup and the long thigh muscle
         ([(-.665, 1.35), (-.715, 1.21), (-.700, 1.07), (-.655, .95), (-.605, .85)], 0.0031, 0.025),         # in front of the hindmost muscle, the "poverty line"
         ([(-.255, 1.33), (-.225, 1.22), (-.215, 1.10), (-.235, .99)], 0.0020, 0.037),                       # where the thigh meets the flank
         ([(.375, 1.43), (.47, 1.29), (.585, 1.13)], -0.0017, 0.025), ([(.335, 1.39), (.415, 1.27), (.515, 1.145)], 0.0013, 0.027), ([(.455, 1.42), (.545, 1.29), (.625, 1.17)], 0.0010, 0.025),      # ridge of the shoulder blade and the hollows beside it
         ([(.235, 1.36), (.255, 1.20), (.300, 1.06), (.375, .93)], 0.0032, 0.030),                           # back edge of the shoulder
         ([(.565, 1.075), (.500, 1.00), (.440, .935)], 0.0028, 0.022),                                       # under the three-headed muscle
         ([(.66, 1.27), (.76, 1.41), (.875, 1.55), (.985, 1.68)], 0.0099, 0.025), ([(.44, 1.44), (.60, 1.55), (.78, 1.69), (.93, 1.81)], 0.0037, 0.037),      # windpipe groove; under the crest
         ([(.535, .86), (.528, .72), (.523, .60)], 0.0037, 0.016), ([(-.40, .86), (-.52, .745), (-.62, .665)], 0.0050, 0.020),        # forearm, gaskin
         ([(-.660, .72), (-.715, .655)], 0.0099, 0.020),                                                      # the hollow in front of the great tendon
         ([(.512, .43), (.510, .25)], 0.0060, 0.007), ([(-.712, .49), (-.712, .26)], 0.0060, 0.007),           # between cannon bone and tendon
         ([(.20, .905), (.02, .955), (-.16, 1.03)], 0.0031, 0.037)]                                           # edge of the belly muscle
LUMPS = [((-.45, 1.375), (.11, .065), -20, .010), ((-.50, 1.11), (.085, .13), 12, .012), ((-.755, 1.13), (.040, .13), 0, .008), ((-.335, 1.09), (.060, .12), -8, .008), ((-.300, .905), (.050, .050), 0, .005),
         ((.405, 1.075), (.090, .085), -30, .016), ((.625, 1.125), (.045, .050), 0, .012), ((.545, .815), (.028, .075), 5, .007), ((-.435, .800), (.085, .045), 40, .010),
         ((-.215, 1.330), (.085, .070), 0, -.008), ((-.290, 1.365), (.060, .045), 0, .004), ((.300, 1.435), (.055, .050), 0, -.006)]        # last: hollow of the flank, point of the hip, behind the withers


def loft(P, ax, T):
    """A limb given by sections at heights: distance to its skin, near enough."""
    q = spline(T[::-1], 8); i = np.argsort(q[:, 0]); q = q[i]; g = lambda c: np.interp(ax[2], q[:, 0], q[:, c])[None, None, :].astype(np.float32); X, Y, Z = P; f, b, yc, h, E = (g(c) for c in range(1, 6)); m, a = (f + b) / 2, (f - b) / 2; cell = ax[0][1] - ax[0][0]
    F = ((abs(X - m) / a) ** E + (abs(Y - yc) / h) ** E + 1e-9) ** (1 / E) - 1; F = F * np.minimum(a, h); G = np.gradient(F, cell); F = F / np.sqrt(np.clip(sum(x * x for x in G), .25, 9.)); return np.maximum(F, Z - (T[0][0] + .02))
def line2(X, Z, pts):
    q = spline(np.array(pts, float), 6); d = np.full(np.broadcast(X, Z).shape, 9., np.float32); n = len(q)
    for i in range(n - 1): a, e = q[i], q[i + 1] - q[i]; t = np.clip(((X - a[0]) * e[0] + (Z - a[1]) * e[1]) / (e @ e), 0, 1); s = (i + t) / (n - 1); d = np.minimum(d, np.hypot(X - a[0] - t * e[0], Z - a[1] - t * e[1]) + .11 * (np.clip(.12 - s, 0, 1) + np.clip(s - .88, 0, 1)))
    return d
def relief(P):
    """What muscles and bones do to the skin, metres inward."""
    X, Y, Z = P; D = 0
    for p, h, w in LINES: D = D + h * np.exp(-(line2(X, Z, p) / w) ** 2)
    for c, r, t, h in LUMPS: k, s = math.cos(R(t)), math.sin(R(t)); x, z = X - c[0], Z - c[1]; x, z = x * k - z * s, x * s + z * k; D = D - h * np.exp(-((x / r[0]) ** 2 + (z / r[1]) ** 2))
    a = X + .30 * (Z - 1.1); D = D + .0004 * np.cos(a * 2 * math.pi / .058) * np.exp(-((a - .02) / .13) ** 4 - ((Z - 1.10) / .13) ** 4)          # the ribs, hardly to be seen
    return D * np.clip((abs(Y) - .05) / .05, 0, 1)


def fields(P, ax):
    X, Y, Z = P; D = {}; q = spline(BARREL, 8); g = lambda c: np.interp(ax[0], q[:, 0], q[:, c])[:, None, None].astype(np.float32); cell = ax[0][1] - ax[0][0]; top, bot, w = g(1), g(2), np.maximum(g(3), .02); mid = bot + (top - bot) * .44; h = np.where(Z > mid, top - mid, mid - bot); E = np.where(Z > mid, g(4), 2.0)
    f = ((abs(Y) / w) ** E + (abs(Z - mid) / np.maximum(h, .02)) ** E) ** (1 / E) - 1; over = np.maximum(np.maximum(BARREL[0][0] - X, X - BARREL[-1][0]), 0); G = np.gradient(f, cell); b = np.clip(f / np.sqrt(sum(x * x for x in G) + .8), -.3, .3); b = np.where(over > 0, np.hypot(np.maximum(b, 0), over), b); del G
    b = smin(b, egg(P, (.645, .080, 1.115), (.095, .085, .130), 10), .06); L1, L2 = loft(P, ax, FORE), loft(P, ax, HIND); rel = relief(P)
    D['ribs'] = smin(b, L2, .035) + rel; D['arm'] = L1 + rel
    D['neck1'] = smin(cone(P, (.50, 0, 1.24), (.82, 0, 1.56), .235, .160, .52), smin(cone(P, (.42, 0, 1.445), (.62, 0, 1.632), .046, .046, .75), cone(P, (.62, 0, 1.632), (.80, 0, 1.762), .046, .044, .75), .06), .11) + rel; D['neck2'] = smin(cone(P, (.80, 0, 1.56), (.99, 0, 1.79), .162, .108, .62), cone(P, (.79, 0, 1.755), (.965, 0, 1.898), .044, .040, .8), .08) + rel
    u, v = (X - 1.) * .6 - (Z - 1.86) * .8, (X - 1.) * .8 + (Z - 1.86) * .6; q = spline(SKULL, 6); g = lambda c: np.interp(u, q[:, 0], q[:, c]); m, a, h = (g(1) + g(2)) / 2, (g(1) - g(2)) / 2, g(3); E = 2.25; s = (((abs(v - m) / a) ** E + (abs(Y) / h) ** E + 1e-9) ** (1 / E) - 1) * np.minimum(a, h); s = np.hypot(np.maximum(s, 0), np.maximum(np.maximum(SKULL[0][0] - u, u - SKULL[-1][0]), 0)) + np.minimum(s, 0); at = lambda a, b, y: (1 + .6 * a + .8 * b, y, 1.86 - .8 * a + .6 * b)      # u along the head, v towards the forehead
    s = smin(s, egg(P, at(.180, -.062, .050), (.082, .040, .088), 30), .025); s = smin(s, egg(P, (1.115, .066, 1.805), (.034, .020, .020)), .018); s = smin(s, cone(P, at(.165, .030, .066), at(.345, .012, .044), .010, .007), .02); s = smin(s, egg(P, at(.545, -.052, 0), (.032, .031, .026)), .02); s = smin(s, egg(P, at(.560, .020, .030), (.030, .018, .034), 40), .015)      # cheek, brow, cheek bone, chin, wing of the nostril
    s = -smin(-s, egg(P, at(.572, .016, .049), (.015, .012, .024), 25), .010); s = -smin(-s, cone(P, at(.480, -.020, .052), at(.62, -.012, .034), .003, .004), .008); s = -smin(-s, cone(P, at(.30, -.030, .082), at(.42, -.022, .066), .018, .012), .02)      # nostril, mouth, hollow of the cheek
    e = cone(P, (1.000, .042, 1.885), (1.020, .046, 1.990), .027, .020); e = smin(e, cone(P, (1.020, .046, 1.990), (1.034, .014, 2.052), .019, .005), .02); D['head'] = smin(s, -smin(-e, egg(P, (1.040, .050, 1.955), (.020, .014, .055)), .006), .015)
    return {k: np.broadcast_to(v, [len(a) for a in ax]).astype(np.float32) for k, v in D.items()}


def shape(cell=.012, cache=None):
    f_ = cache and os.path.join(cache, 'horse2_%d.npz' % round(cell * 1e4))
    if f_ and os.path.exists(f_): return dict(np.load(f_))
    from scipy import sparse
    lo, hi = V3(-.94, cell / 2, -.05), V3(1.46, .40, 2.11); ax = [np.arange(l, h, cell, np.float32) for l, h in zip(lo, hi)]; P = np.meshgrid(*ax, indexing='ij', sparse=True); D = fields(P, ax); b = smin(smin(D['ribs'], D['neck1'], .07), D['neck2'], .05); b = smin(b, D['arm'], .040); F = smin(b, D['head'], .035); F = np.maximum(F, -P[2]); FF = np.concatenate([F[:, ::-1], F], 1); lo2 = lo.copy(); lo2[1] = -ax[1][-1]; V, faces = nets(FF, lo2, cell); N = np.stack([trilinear(g, lo2, cell, V) for g in np.gradient(FF, cell)], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-6
    # which bone moves which point
    A = np.abs(V) * [0, 1, 0] + V * [1, 0, 1]
    d = np.array([trilinear(D[k], lo, cell, A) for k in ('ribs', 'neck1', 'neck2', 'head')]); x, y, z = V.T; ya = np.abs(y); w = np.exp(-np.maximum(d, 0) / np.array([.055, .05, .045, .03])[:, None]); w[1:4] *= z > .8; w[w < .02] = 0; e = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); w[0] += 1e-6; w /= w.sum(0)
    W = np.zeros((len(J), len(V))); i = J.index; a, c = e((x + .62) / .45), e((x + .12) / .45); W[0] = w[0] * (1 - a); W[1] = w[0] * a * (1 - c); W[2] = w[0] * c; W[3], W[4], W[5] = w[1:4]
    # from body to leg: a wide passage over haunch and shoulder; from bone to bone across the plane that halves the joint
    over = lambda q, n, a, b: e((((A - q) @ (np.array(n) / np.linalg.norm(n))) + a) / (a + b)); hind = x < .06
    leg = np.where(hind, e((1.44 - z) / (.36 + .26 * e((x + .55) / .25))) * e((.02 - x) / .37), e((1.36 - z) / .36) * e((x - .22) / .16) * e((.80 - x) / .10 + 0)) * np.maximum(e((ya - .045) / .06), z < np.where(hind, .85, .77))
    ch = {True: (over(ST, (.10, 0, -1), .13, .13), over(HK, (-.41, 0, -.91), .035, .035), over(FT, (.15, 0, -.99), .022, .022), over(V3(-.655, .148, .095), (.3, 0, -.95), .012, .010)), False: (over(EL, (0, 0, -1), .07, .07), over(KN, (0, 0, -1), .028, .028), over(FE, (.17, 0, -.98), .022, .022), over(V3(.553, .158, .095), (.3, 0, -.95), .012, .010))}
    W *= 1 - leg; back = np.interp(z, [.60, .71, .85, 1.07, 1.26], [-.76, -.708, -.722, -.790, -.775]); ham = leg * hind * e(1.15 - (x - back) / .24) * e((z - .60) / .13); t_ = np.clip((BU[2] - z) / (BU[2] - HP[2]), 0, 1); leg = leg - ham
    for s in 'LR': sd = (y > 0) if s == 'L' else (y <= 0); W[i('hamt' + s)] = ham * (1 - t_) * sd; W[i('hamb' + s)] = ham * t_ * sd
    for h, names in ((True, ('thigh', 'gaskin', 'shank', 'pasth', 'foot')), (False, ('arm', 'fore', 'cannon', 'past', 'hoof'))):
        a, b, c, f = ch[h]; m = leg * (hind == h); w4 = (1 - a, a * (1 - b), a * b * (1 - c), a * b * c * (1 - f), a * b * c * f)
        for n, q in zip(names, w4):
            for s in 'LR': W[i(n + s)] = m * q * ((y > 0) if s == 'L' else (y <= 0))
    q = np.concatenate([faces[:, [k, (k + 1) % 4]] for k in range(4)]); M = sparse.coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), (len(V),) * 2).tocsr(); M = M + M.T; M = sparse.diags(1 / np.asarray(M.sum(1)).ravel()) @ M; m = np.clip((z - .25) / .4, .15, 1)[:, None]
    for _ in range(18): W = W + (.5 * m * (M @ W.T - W.T)).T
    m = (np.clip((z - .88) / .12, 0, 1) * np.clip((1.62 - z) / .15, 0, 1))[:, None]          # over haunch, flank and shoulder the skin glides, no fold is a cut
    for _ in range(60): W = W + (.6 * m * (M @ W.T - W.T)).T
    W[W < .008] = 0; W /= W.sum(0); f = dict(V=V.astype(np.float32), faces=faces.astype(np.int32), N=N.astype(np.float32), W=W.T.astype(np.float32))
    if f_: os.makedirs(cache, exist_ok=True); np.savez(f_ + '.tmp.npz', **f); os.replace(f_ + '.tmp.npz', f_)
    return f


class Body(Skin):
    """The horse's skin on its bones. Before the thigh, from flank to stifle, the skin is a web: whatever the bones fold there is drawn smooth again, and what was fine relief at rest is laid back on."""
    def __init__(s, S):
        from scipy import sparse
        super().__init__(S['V'], S['W']); V, F = S['V'], S['faces']; e = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); x, y, z = V.T; m = e((x + .50) / .12) * e((.10 - x) / .12) * e((z - .80) / .10) * e((1.47 - z) / .10) * e((np.abs(y) - .03) / .06); s.z = np.flatnonzero(m > .002); n = np.full(len(V), -1); n[s.z] = np.arange(len(s.z)); s.m = m[s.z, None]
        q = np.concatenate([F[:, [k, (k + 1) % 4]] for k in range(4)]); q = n[q[(n[q] >= 0).all(1)]]; M = sparse.coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), (len(s.z),) * 2).tocsr(); M = M + M.T; s.M = sparse.diags(1 / np.maximum(np.asarray(M.sum(1)).ravel(), 1)) @ M; s.n = 140; s.sides = [(sd, np.flatnonzero((V[s.z, 1] * sd > .05) & (z[s.z] < 1.36)), np.flatnonzero((y * sd > .12) & (x > -.52) & (x < .10) & (z > .72) & (z < 1.30))[::3]) for sd in (1, -1)]; s.web = e((x[s.z] + .42) / .14) * e((.08 - x[s.z]) / .10) * e((z[s.z] - .855) / .05) * e((1.36 - z[s.z]) / .16); s.loin = J.index('loin'); s.fine = V[s.z] - s.calm(V[s.z])
    def calm(s, P):
        for _ in range(s.n): P = P + .7 * s.m * (s.M @ P - P)
        return P
    def __call__(s, Ms):
        P = super().__call__(Ms); a = P[s.z]; L = Ms[s.loin].astype(np.float32); q = (a - L[:3, 3]) @ L[:3, :3]
        for sd, i, j in s.sides:          # no point lies deeper than a shallow slope that starts at the edge of the thigh
            b, o = q[i], (P[j] - L[:3, 3]) @ L[:3, :3]; far = np.sqrt((b[:, 0, None] - o[None, :, 0]) ** 2 + (b[:, 2, None] - o[None, :, 2]) ** 2 + 4e-4) - .02; q[i, 1] += sd * s.web[i] * np.maximum((o[None, :, 1] * sd - .42 * far).max(1) - b[:, 1] * sd, 0)
        s.d = np.zeros_like(P); s.d[s.z] = (s.calm(q) + s.fine) @ L[:3, :3].T + L[:3, 3] - a; return P + s.d          # .d: how far the web lies from where the bones alone would put it


def through(w, pts, s0, s1):
    """A smooth curve through points with given slopes at both ends."""
    p = np.array(pts, float); n = len(p); m = np.zeros(n); h = np.diff(p[:, 0]); d = np.diff(p[:, 1]) / h; m[1:-1] = (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[1:] + h[:-1]); m[0], m[-1] = s0, s1; i = min(max(int(np.searchsorted(p[:, 0], w, side='right')) - 1, 0), n - 2); t = (w - p[i, 0]) / h[i]
    return (2 * t ** 3 - 3 * t * t + 1) * p[i, 1] + (t ** 3 - 2 * t * t + t) * m[i] * h[i] + (3 * t * t - 2 * t ** 3) * p[i + 1, 1] + (t ** 3 - t * t) * m[i + 1] * h[i]


# The way of the hoof through the air, seen from the horse: share of the way, forward of the middle of its stand, height; and the turn of the hoof (heel up).
AIR = {'F': ([(.13, -.62, .22), (.28, -.52, .46), (.43, -.31, .53), (.57, .12, .41), (.71, .52, .26), (.86, .68, .15)], [(0, 52), (.12, 88), (.28, 122), (.43, 122), (.56, 80), (.70, 32), (.86, 2), (1, -7)]),
       'H': ([(.13, -.68, .17), (.28, -.46, .37), (.44, -.08, .41), (.59, .28, .34), (.74, .56, .23), (.88, .67, .10)], [(0, 52), (.12, 80), (.28, 92), (.45, 74), (.62, 44), (.78, 14), (.90, 0), (1, -7)])}
MID = {'F': .44, 'H': -.70}          # where the hoof stands under the horse, half way through its stand


class Canter:
    def __init__(s, period=.50, stride=4.00, t0=0., x0=0., y0=0., lead='L', ground=lambda x, y: 0., seed=1, own={}):      # own: what this horse does in its own way: nod (how much the neck works), high (neck carried higher, degrees), late (part of a stride), rock, side (degrees), rise
        s.T, s.L, s.t0, s.x0, s.y0, s.ground = period, stride, t0, x0, y0, ground; s.v = stride / period; o = {'L': 'R', 'R': 'L'}[lead]; s.land = {'H' + o: 0., 'H' + lead: .13, 'F' + o: .30, 'F' + lead: .475}; s.duty = {'H': .285, 'F': .280}; g = np.random.RandomState(seed); s.ph = g.uniform(0, 1, 6); s.reach = {}; s.own = {**dict(nod=1., high=0., late=0., rock=1., side=1., rise=1.), **own}

    def foot(s, leg, t):
        k = leg[0]; fore = k == 'F'; sd = 1 if leg[1] == 'L' else -1; c = HO if fore else HF; du = s.duty[k]; p = (t - s.t0) / s.T - s.land[leg]; n = math.floor(p); u = p - n; Y = s.y0 + sd * c[1] * .62; spot = s.x0 + (n + s.land[leg] + du / 2) * s.L + MID[k]
        if u < du:
            w = u / du; pitch = -7 * (1 - smooth(w / .12)) + 52 * smooth((w - .66) / .34) ** 1.2; carry = math.sin(math.pi * min(w / .94, 1)) ** .7; e = .055 if pitch > 0 else -.055; cc, ss = math.cos(R(pitch)), math.sin(R(pitch)); return V3(spot + e - e * cc, Y, s.ground(spot, Y) + e * ss), pitch, carry, -1
        w = (u - du) / (1 - du); h = du * s.L / 2; air, turn = AIR[k]; sl = -s.L * (1 - du); e0 = .055 * (1 - math.cos(R(52))); z0 = .055 * math.sin(R(52)); f = h / .50
        x = through(w, [(0, -h + e0)] + [(a, b * (.35 + .65 * f)) for a, b, z in air] + [(1, h)], sl * .7, sl); z = through(w, [(0, z0)] + [(a, z) for a, _, z in air] + [(1, 0)], .9, -.62); pitch = through(w, turn, 300, -40); x += s.x0 + s.v * (t - s.t0) + MID[k]; return V3(x, Y, s.ground(x, Y) + max(z, 0)), float(pitch), 0., w

    def pose(s, t):
        p = (t - s.t0) / s.T % 1; c = lambda ph, f=1: math.cos(2 * math.pi * f * (p - ph)); X = s.x0 + s.v * (t - s.t0); o = s.own; z = o['rise'] * .050 * c(.84) - .100 + .008 * c(.10, 2); g = [s.ground(X + e, s.y0) for e in (-.9, -.45, 0, .45, .9)]; slope = math.degrees(math.atan2(g[4] + g[3] - g[0] - g[1], 2.7)); base = move((X, s.y0 + .012 * c(.2), z + sum(g) / 5)); pitch = -3.4 * o['rock'] * c(.16) - slope; M = base @ about((0, 0, 1.2), rot('y', pitch), rot('x', 1.2 * o['side'] * c(.3)))
        B = {'loin': M, 'pelvis': M @ about((-.30, 0, 1.36), rot('y', -7.5 * c(.93) - 1), rot('z', 2 * c(.1))), 'ribs': M @ about((.02, 0, 1.32), rot('y', 3.2 * c(.93)), rot('z', -1.5 * c(.4)))}      # the back bends when the legs gather and stretches when they reach out
        nod = 6 * o['nod'] * c(.50 + o['late']) - o['high'] + 14 + 1.2 * math.sin(1.7 * t + 6 * s.ph[0]); B['neck1'] = B['ribs'] @ about(N1, rot('y', nod), rot('z', 2 * math.sin(1.1 * t + 6 * s.ph[1]))); B['neck2'] = B['neck1'] @ about(N2, rot('y', nod * .35)); B['head'] = B['neck2'] @ about(PO, rot('y', -nod * .90 - 6 + 2 * c(.2)), rot('z', 3 * math.sin(.9 * t + 6 * s.ph[2]))); to = lambda M_, q: (M_ @ np.append(q, 1))[:3]
        for leg in s.land:
            fore = leg[0] == 'F'; k = leg[1]; sd = 1 if k == 'L' else -1; m = lambda v: V3(v[0], v[1] * sd, v[2]); sole, pt, load, sw = s.foot(leg, t); f0, h0 = (FE, HO) if fore else (FT, HF); up = pt * (.62 if sw >= 0 else .55); sink = 0. if sw >= 0 else (14 * load - .90 * math.degrees(math.atan2((B['ribs' if fore else 'pelvis'] @ np.append(m(BT if fore else HI), 1))[0] - sole[0] + (.17 if fore else -.11), 1.15)))      # the pastern gives under the weight and follows the lean of the leg
            S = move(sole) @ rot('y', pt) @ move(-m(h0)); a = S @ about(m(h0) + V3(0, 0, .06), rot('y', -sink - (pt - up) * .5 * (sw < 0))); low = to(a, m(f0)); B[('hoof' if fore else 'foot') + k] = S; B[('past' if fore else 'pasth') + k] = a; car = B['ribs' if fore else 'pelvis']
            if fore:
                piv = to(car, m(BT)); r0, r1 = m(FE) - m(BT), low - piv; an = math.degrees(math.atan2(r1[0], -r1[2]) - math.atan2(r0[0], -r0[2])); B['arm' + k] = car @ move((0, 0, .015 * load)) @ about(m(BT), rot('y', float(np.clip(-.42 * an, -20, 16)))); h = to(B['arm' + k], m(EL)); l1, l2 = np.linalg.norm(KN - EL), np.linalg.norm(FE - KN); d = low - h; D = np.linalg.norm(d); s.reach.setdefault(leg, []).append(D / (l1 + l2)); mx = .998 * (l1 + l2); up = min(max(.985 * (l1 + l2) - D, 0), .085) * min(1, 1.6 * load); B['arm' + k] = move(-d / D * up) @ B['arm' + k]; h = to(B['arm' + k], m(EL)); d = low - h; D = np.linalg.norm(d)      # the carrying leg is straight, the shoulder blade glides up
                if D > mx: h = low - d / D * mx; d = low - h; D = mx
                u = d / D; q = (l1 * l1 - l2 * l2 + D * D) / (2 * D); b = math.sqrt(max(l1 * l1 - q * q, 0)); pole = car[:3, 0]; pole = pole - u * (pole @ u) + (V3(0, 0, .6) - u * (.6 * u[2])) * max(0, u[0]); pole /= np.linalg.norm(pole); kn = h + u * q + pole * b; B['fore' + k] = frame(h, kn, car[:3, 1]) @ np.linalg.inv(frame(m(EL), m(KN))); B['cannon' + k] = frame(kn, low, car[:3, 1]) @ np.linalg.inv(frame(m(KN), m(FE)))
            else:
                h = to(car, m(HI)); D = np.linalg.norm(low - h)
                def chain(f): th = m(ST) - m(HI); g = rot('y', f * 1.0)[:3, :3] @ (m(HK) - m(ST)); c_ = rot('y', f * -.12)[:3, :3] @ (m(FT) - m(HK)); return th, g, c_       # f > 0 folds stifle and hock together
                lo, hi = -48., 88.
                for _ in range(28):
                    f = (lo + hi) / 2; v = sum(chain(f))
                    if np.linalg.norm(v) > D: lo = f
                    else: hi = f
                th, g, c_ = chain(f); v = th + g + c_; s.reach.setdefault(leg, []).append(D / np.linalg.norm(v)); d = low - h; an = math.degrees(math.atan2(v[0], -v[2]) - math.atan2(d[0], -d[2])); Rm = rot('y', an)[:3, :3]; q1 = h + Rm @ th; q2 = q1 + Rm @ g; sh = low - (q2 + Rm @ c_); q1 = q1 + sh * .35; q2 = q2 + sh * .7; side = car[:3, 1]; B['thigh' + k] = frame(h, q1, side) @ np.linalg.inv(frame(m(HI), m(ST))); B['gaskin' + k] = frame(q1, q2, side) @ np.linalg.inv(frame(m(ST), m(HK))); ha = to(car, m(BU)) * .6 + to(B['thigh' + k], m(BU)) * .4; hb = to(B['gaskin' + k], m(HP)); fr = frame(ha, hb, side) @ np.linalg.inv(frame(m(BU), m(HP))); B['hamt' + k] = fr; B['hamb' + k] = move(hb - to(fr, m(HP))) @ fr; B['shank' + k] = frame(q2, low, side) @ np.linalg.inv(frame(m(HK), m(FT)))
        return B
