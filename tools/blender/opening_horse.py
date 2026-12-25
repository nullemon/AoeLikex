"""The horses of the opening film: slim, high-necked Marwari-like horses with ears that turn inwards, 1.50 m at the withers, facing +X, metres.
The skin is grown and bound like the elephant's (opening_elephant.py). The gaits are the true ones: the canter has three beats (one hind foot,
the other hind foot with the opposite forefoot, the leading forefoot) and then a moment in the air; hoofs stand still while they carry;
stifle and hock of the hind leg fold together, as the tendons force them to.

    Canter(period, stride, t0, x0, y0, lead)     .pose(t) -> dict of 4x4 for the bones J
    Horse(gait, coat, cache)                     .run(t0, n) -> per picture bones, tail, mane, rein
"""
import os, math
import numpy as np
from opening_elephant import smin, cone, egg, nets, trilinear, speck, spline, frame, rot, move, about, smooth, Skin, V3, R

J = ['pelvis', 'loin', 'ribs', 'neck1', 'neck2', 'head'] + [b + s for s in 'LR' for b in ('arm', 'fore', 'cannon', 'hoof', 'thigh', 'gaskin', 'shank', 'foot')]
BARREL = [(-.80, 1.33, 1.16, .04), (-.74, 1.42, 1.03, .13), (-.58, 1.495, .93, .225), (-.34, 1.48, .88, .255), (-.08, 1.435, .83, .275), (.18, 1.435, .80, .275), (.40, 1.485, .80, .245), (.56, 1.50, .86, .20), (.68, 1.42, .95, .165), (.76, 1.32, 1.05, .10)]
BT, EL, KN, FE, HO = V3(.44, .10, 1.40), V3(.49, .165, .895), V3(.535, .160, .490), V3(.525, .160, .195), V3(.575, .160, 0)            # blade top, elbow, knee, fetlock, middle of the hoof sole
HI, ST, HK, FT, HF = V3(-.50, .125, 1.195), V3(-.345, .175, .895), V3(-.665, .155, .565), V3(-.620, .155, .200), V3(-.565, .155, 0)     # hip, stifle, hock, fetlock, sole
N1, N2, PO = V3(.52, 0, 1.28), V3(.82, 0, 1.58), V3(1.00, 0, 1.845)            # neck root, middle, poll


def fields(P, ax):
    X, Y, Z = P; D = {}; q = spline(BARREL, 8); g = lambda c: np.interp(ax[0], q[:, 0], q[:, c])[:, None, None].astype(np.float32); cell = ax[0][1] - ax[0][0]; top, bot, w = g(1), g(2), np.maximum(g(3), .02); mid = bot + (top - bot) * .46; h = np.where(Z > mid, top - mid, mid - bot); E = np.where(Z > mid, 1.72, 2.05)
    f = ((abs(Y) / w) ** E + (abs(Z - mid) / np.maximum(h, .02)) ** E) ** (1 / E) - 1; over = np.maximum(np.maximum(BARREL[0][0] - X, X - BARREL[-1][0]), 0); G = np.gradient(f, cell); b = np.clip(f / np.sqrt(sum(x * x for x in G) + .8), -.3, .3); b = np.where(over > 0, np.hypot(np.maximum(b, 0), over), b); del G
    for c, r, t, k in (((-.56, .125, 1.33), (.20, .13, .15), -8, .05), ((.50, .085, 1.33), (.13, .10, .20), 25, .06), ((.66, .075, 1.10), (.12, .10, .17), 15, .07), ((-.45, .20, 1.30), (.05, .045, .05), 0, .05)): b = smin(b, egg(P, c, r, t), k)
    b = -smin(-b, egg(P, (-.30, .285, 1.20), (.12, .035, .13), -20), .05); b = -smin(-b, cone(P, (-.20, .30, .985), (.22, .285, .96), .020, .016), .03)      # the hollow of the flank, the line under the ribs
    D['ribs'] = b
    D['neck1'] = smin(cone(P, (.50, 0, 1.22), (.82, 0, 1.56), .250, .172, .56), cone(P, (.40, 0, 1.475), (.80, 0, 1.735), .065, .050, .8), .12); D['neck2'] = smin(cone(P, (.80, 0, 1.56), (.99, 0, 1.79), .172, .112, .64), cone(P, (.78, 0, 1.715), (.965, 0, 1.895), .052, .042, .8), .08)
    s = smin(egg(P, (1.045, 0, 1.800), (.115, .080, .098), 35), cone(P, (1.07, 0, 1.775), (1.310, 0, 1.470), .088, .050, .80), .05); s = smin(s, egg(P, (1.050, .046, 1.690), (.098, .044, .104), 25), .016); s = smin(s, egg(P, (1.318, 0, 1.450), (.058, .050, .050), 35), .035); s = smin(s, egg(P, (1.115, .066, 1.805), (.034, .018, .020)), .018); s = smin(s, cone(P, (1.14, .052, 1.755), (1.235, .036, 1.625), .009, .007), .02); s = -smin(-s, egg(P, (1.335, .036, 1.482), (.018, .010, .013)), .010); s = smin(s, egg(P, (1.275, 0, 1.415), (.035, .030, .020), 20), .02)
    e = cone(P, (1.000, .040, 1.885), (1.022, .040, 1.985), .027, .019); e = smin(e, cone(P, (1.022, .040, 1.985), (1.032, .018, 2.030), .018, .005), .02); s = -smin(-s, egg(P, (1.215, .056, 1.705), (.060, .012, .020), 55), .015); D['head'] = smin(s, -smin(-e, egg(P, (1.038, .046, 1.950), (.020, .014, .050)), .006), .015)
    ar = smin(smin(cone(P, (.44, .115, 1.38), (.650, .140, 1.090), .075, .100, .85), cone(P, (.650, .140, 1.08), EL, .100, .080), .05), egg(P, (.41, .150, 1.05), (.115, .085, .135), -25), .022); D['arm'] = -smin(-ar, cone(P, (.585, .255, 1.29), (.545, .262, 1.05), .020, .014), .02)
    D['fore'] = smin(smin(cone(P, EL, KN, .080, .043), egg(P, (.525, .165, .80), (.066, .056, .12)), .03), egg(P, KN + V3(.004, 0, .005), (.043, .040, .052)), .02)
    D['cannon'] = smin(smin(cone(P, KN, FE, .033, .027), cone(P, KN + V3(-.026, 0, -.03), FE + V3(-.022, 0, .02), .012, .013), .008), egg(P, FE + V3(-.004, 0, 0), (.037, .034, .038)), .015)
    hoof = lambda f, h: smin(cone(P, f + V3(.004, 0, -.01), h + V3(-.018, 0, .080), .027, .031), np.maximum(cone(P, h + V3(-.020, 0, .085), h + V3(.0, 0, -.02), .036, .062), -Z), .008); D['hoof'] = hoof(FE, HO)
    D['thigh'] = smin(smin(cone(P, HI + V3(-.03, 0, .02), ST, .185, .098, .72), cone(P, (-.68, .10, 1.20), (-.53, .16, .84), .115, .060), .08), egg(P, ST + V3(.01, 0, -.01), (.070, .066, .080)), .04); D['gaskin'] = smin(smin(cone(P, ST + V3(-.02, 0, -.02), HK + V3(.012, 0, .03), .090, .036), egg(P, (-.44, .165, .80), (.085, .055, .11), -30), .03), cone(P, HK + V3(.03, 0, .13), HK + V3(-.045, 0, .035), .014, .020), .02)
    D['shank'] = smin(smin(smin(egg(P, HK + V3(.0, 0, .0), (.046, .038, .062)), cone(P, HK + V3(-.045, 0, .035), HK + V3(-.030, 0, -.05), .019, .018), .015), cone(P, HK, FT, .034, .0265), .02), egg(P, FT + V3(-.004, 0, 0), (.038, .034, .039)), .015); D['foot'] = hoof(FT, HF); return {k: np.broadcast_to(v, [len(a) for a in ax]).astype(np.float32) for k, v in D.items()}


def shape(cell=.012, cache=None):
    f_ = cache and os.path.join(cache, 'horse_%d.npz' % round(cell * 1e4))
    if f_ and os.path.exists(f_): return dict(np.load(f_))
    from scipy import sparse
    lo, hi = V3(-.94, cell / 2, -.05), V3(1.46, .40, 2.09); ax = [np.arange(l, h, cell, np.float32) for l, h in zip(lo, hi)]; P = np.meshgrid(*ax, indexing='ij', sparse=True); D = fields(P, ax); leg = lambda *k: smin(smin(D[k[0]], D[k[1]], .03), smin(D[k[2]], D[k[3]], .008), .012); b = smin(smin(D['ribs'], D['neck1'], .07), D['neck2'], .05); b = smin(b, D['arm'], .045); b = smin(b, leg('arm', 'fore', 'cannon', 'hoof'), .03); b = smin(b, leg('thigh', 'gaskin', 'shank', 'foot'), .05); F = smin(b, D['head'], .035); F = np.maximum(F, -P[2]); FF = np.concatenate([F[:, ::-1], F], 1); lo2 = lo.copy(); lo2[1] = -ax[1][-1]; V, faces = nets(FF, lo2, cell); N = np.stack([trilinear(g, lo2, cell, V) for g in np.gradient(FF, cell)], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-6
    A = np.abs(V) * [0, 1, 0] + V * [1, 0, 1]; names = ['ribs', 'neck1', 'neck2', 'head', 'arm', 'fore', 'cannon', 'hoof', 'thigh', 'gaskin', 'shank', 'foot']; d = np.array([trilinear(D[k], lo, cell, A) for k in names]); soft = np.array([.05, .05, .045, .03, .045, .03, .016, .012, .045, .03, .016, .012]); w = np.exp(-(d - d.min(0)) / soft[:, None]); w[w < .02] = 0; w /= w.sum(0); W = np.zeros((len(J), len(V))); i = J.index; x, y, z = V.T; e = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); a, c = e((x + .62) / .45), e((x + .12) / .45); W[0] = w[0] * (1 - a); W[1] = w[0] * a * (1 - c); W[2] = w[0] * c; W[3], W[4], W[5] = w[1:4]
    for k, n in enumerate(names[4:]):
        for s in 'LR': W[i(n + s)] = w[4 + k] * ((y > 0) if s == 'L' else (y <= 0))
    q = np.concatenate([faces[:, [k, (k + 1) % 4]] for k in range(4)]); M = sparse.coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), (len(V),) * 2).tocsr(); M = M + M.T; M = sparse.diags(1 / np.asarray(M.sum(1)).ravel()) @ M; m = np.clip((z - .25) / .4, .15, 1)[:, None]
    for _ in range(12): W = W + (.5 * m * (M @ W.T - W.T)).T
    W[W < .008] = 0; W /= W.sum(0); f = dict(V=V.astype(np.float32), faces=faces.astype(np.int32), N=N.astype(np.float32), W=W.T.astype(np.float32))
    if f_: os.makedirs(cache, exist_ok=True); np.savez(f_ + '.tmp.npz', **f); os.replace(f_ + '.tmp.npz', f_)
    return f


def curve(u, pts):
    """A closed smooth curve through (phase, value) pairs."""
    p = np.array(pts, float); n = len(p); i = int(np.searchsorted(p[:, 0], u, side='right') - 1) % n; a, b = p[i], p[(i + 1) % n]; pa, pb = p[(i - 1) % n], p[(i + 2) % n]; d = (b[0] - a[0]) % 1; t = ((u - a[0]) % 1) / d; d0, d1 = (b[0] - pa[0]) % 1, (pb[0] - a[0]) % 1; m0, m1 = (b[1] - pa[1]) / d0 * d, (pb[1] - a[1]) / d1 * d; return (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * b[1] + (t ** 3 - t * t) * m1


class Canter:
    def __init__(s, period=.5, stride=2.30, t0=0., x0=0., y0=0., lead='L', ground=lambda x, y: 0., seed=1, own={}):      # own: what this horse does in its own way: nod (how much the neck works), high (neck carried higher, degrees), late (part of a stride), rock, side (degrees), rise
        s.T, s.L, s.t0, s.x0, s.y0, s.ground = period, stride, t0, x0, y0, ground; s.v = stride / period; o = {'L': 'R', 'R': 'L'}[lead]; s.land = {'H' + o: 0., 'H' + lead: .24, 'F' + o: .30, 'F' + lead: .55}; s.duty = {'H': .335, 'F': .315}; g = np.random.RandomState(seed); s.ph = g.uniform(0, 1, 6); s.reach = {}; s.own = {**dict(nod=1., high=0., late=0., rock=1., side=1., rise=1.), **own}

    def foot(s, leg, t):
        fore = leg[0] == 'F'; sd = 1 if leg[1] == 'L' else -1; c = HO if fore else HF; du = s.duty[leg[0]]; p = (t - s.t0) / s.T - s.land[leg]; n = math.floor(p); u = p - n; spot = lambda m: s.x0 + c[0] + (m + s.land[leg]) * s.L + (.50 if fore else .66) * du * s.L; Y = s.y0 + sd * c[1] * .72
        if u < du:
            w = u / du; x = spot(n); pitch = -6 * (1 - smooth(w / .12)) + 48 * smooth((w - .74) / .26) ** 1.2; lift = 0.; carry = math.sin(math.pi * min(w / .92, 1)) ** .7; e = .055 if pitch > 0 else -.055; cc, ss = math.cos(R(pitch)), math.sin(R(pitch)); return V3(x + e - e * cc, Y, s.ground(x, Y) + e * ss), pitch, carry, -1
        w = (u - du) / (1 - du); q = smooth(w ** .94); x = spot(n) + (spot(n + 1) - spot(n)) * q; h = curve(w * .999, [(0, 0.03), (.18, .20), (.42, .34 if fore else .27), (.70, .22 if fore else .15), (.90, .06), (.999, .0)]); pitch = np.interp(w, [0, .15, .35, .60, .82, 1], [48, 92, 108 if fore else 84, 60, 8, -6]); return V3(x, Y, s.ground(x, Y) + max(h, 0)), float(pitch), 0., w

    def pose(s, t):
        p = (t - s.t0) / s.T % 1; c = lambda ph, f=1: math.cos(2 * math.pi * f * (p - ph)); X = s.x0 + s.v * (t - s.t0); o = s.own; z = o['rise'] * .055 * c(.95) - .040 + .010 * c(.5, 2); g = [s.ground(X + e, s.y0) for e in (-.9, -.45, 0, .45, .9)]; slope = math.degrees(math.atan2(g[4] + g[3] - g[0] - g[1], 2.7)); base = move((X, s.y0 + .012 * c(.2), z + sum(g) / 5)); pitch = -4.6 * o['rock'] * c(.12) - slope; M = base @ about((0, 0, 1.2), rot('y', pitch), rot('x', 1.2 * o['side'] * c(.3))); B = {'loin': M, 'pelvis': M @ about((-.35, 0, 1.35), rot('y', 7.5 * c(.88)), rot('z', 2 * c(.1))), 'ribs': M @ about((.05, 0, 1.3), rot('y', 1.6 * c(.62)), rot('z', -1.5 * c(.4)))}      # the loins bend when the hind legs reach forward
        nod = 5.5 * o['nod'] * c(.70 + o['late']) - o['high'] + 1.2 * math.sin(1.7 * t + 6 * s.ph[0]); B['neck1'] = B['ribs'] @ about(N1, rot('y', nod - 3), rot('z', 2 * math.sin(1.1 * t + 6 * s.ph[1]))); B['neck2'] = B['neck1'] @ about(N2, rot('y', nod * .5)); B['head'] = B['neck2'] @ about(PO, rot('y', -nod * .9 - 5 + 2 * c(.2)), rot('z', 3 * math.sin(.9 * t + 6 * s.ph[2]))); to = lambda M_, q: (M_ @ np.append(q, 1))[:3]
        for leg in s.land:
            fore = leg[0] == 'F'; k = leg[1]; sd = 1 if k == 'L' else -1; m = lambda v: V3(v[0], v[1] * sd, v[2]); sole, pt, load, sw = s.foot(leg, t); f0, h0 = (FE, HO) if fore else (FT, HF); up = pt * (.62 if sw >= 0 else .55); sink = 0. if sw >= 0 else 24 * load      # the pastern gives under the weight
            S = move(sole) @ rot('y', pt) @ move(-m(h0)); a = S @ about(m(h0) + V3(0, 0, .06), rot('y', -sink - (pt - up) * .5 * (sw < 0))); low = to(a, m(f0)); B[('hoof' if fore else 'foot') + k] = S @ about(m(h0) + V3(0, 0, .06), rot('y', -sink * .5)); car = B['ribs' if fore else 'pelvis']
            if fore:
                piv = to(car, m(BT)); r0, r1 = m(FE) - m(BT), low - piv; an = math.degrees(math.atan2(r1[0], -r1[2]) - math.atan2(r0[0], -r0[2])); B['arm' + k] = car @ move((0, 0, .015 * load)) @ about(m(BT), rot('y', -.60 * an + (-8 * math.sin(math.pi * sw) if sw >= 0 else 0))); h = to(B['arm' + k], m(EL)); l1, l2 = np.linalg.norm(KN - EL), np.linalg.norm(FE - KN); d = low - h; D = np.linalg.norm(d); s.reach.setdefault(leg, []).append(D / (l1 + l2)); mx = .998 * (l1 + l2)
                if D > mx: h = low - d / D * mx; d = low - h; D = mx
                u = d / D; q = (l1 * l1 - l2 * l2 + D * D) / (2 * D); b = math.sqrt(max(l1 * l1 - q * q, 0)); pole = car[:3, 0]; pole = pole - u * (pole @ u); pole /= np.linalg.norm(pole); kn = h + u * q + pole * b; B['fore' + k] = frame(h, kn, car[:3, 1]) @ np.linalg.inv(frame(m(EL), m(KN))); B['cannon' + k] = frame(kn, low, car[:3, 1]) @ np.linalg.inv(frame(m(KN), m(FE)))
            else:
                h = to(car, m(HI)); D = np.linalg.norm(low - h)
                def chain(f): a = rot('y', 0)[:3, :3]; th = ST - HI; g = rot('y', f * 1.0)[:3, :3] @ (HK - ST); c_ = rot('y', f * -.12)[:3, :3] @ (FT - HK); return th, g, c_       # f > 0 folds stifle and hock together
                lo, hi = -34., 88.
                for _ in range(28):
                    f = (lo + hi) / 2; v = sum(chain(f))
                    if np.linalg.norm(v) > D: lo = f
                    else: hi = f
                th, g, c_ = chain(f); v = th + g + c_; s.reach.setdefault(leg, []).append(f); d = low - h; fw = car[:3, 0]; an = math.degrees(math.atan2(v[0], -v[2]) - math.atan2(d @ np.array((1, 0, 0)), -d[2])); Rm = rot('y', an)[:3, :3]; q1 = h + Rm @ th; q2 = q1 + Rm @ g; sh = low - (q2 + Rm @ c_); q1 = q1 + sh * .35; q2 = q2 + sh * .7; side = car[:3, 1]; B['thigh' + k] = frame(h, q1, side) @ np.linalg.inv(frame(m(HI), m(ST))); B['gaskin' + k] = frame(q1, q2, side) @ np.linalg.inv(frame(m(ST), m(HK))); B['shank' + k] = frame(q2, low, side) @ np.linalg.inv(frame(m(HK), m(FT)))
        return B
