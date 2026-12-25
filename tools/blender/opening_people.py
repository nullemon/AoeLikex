"""The people of the opening film: grown in distance fields like the elephant (opening_elephant.py), in metres, facing +X, no two alike.

    man = Man(kind, seed, cache)      kind: spear, archer, bearer, rider, mahout; seed: build, height, cloth, beard, wear
    man.parts                         [(name, V, F, W, material name, colours per point)], all bound to the same bones J
    man.pose(...) -> dict of 4x4      march(t), sit(t), ride(t)
Faces hold at middle distance; near the camera people are seen from behind or in shade.
"""
import os, math
import numpy as np
from opening_elephant import smin, cone, egg, nets, trilinear, speck, spline, frame, rot, move, about, smooth, Skin, V3, R

J = ['pelvis', 'waist', 'chest', 'neck', 'head'] + [b + s for s in 'LR' for b in ('up', 'low', 'hand', 'thigh', 'shin', 'foot')]
S0, E0, W0 = V3(-.01, .178, 1.405), V3(-.015, .345, 1.165), V3(.015, .488, .955)            # shoulder, elbow, wrist
H0, K0, A0 = V3(0, .092, .905), V3(.012, .098, .485), V3(-.012, .100, .080)                 # hip, knee, ankle
HEADC = V3(.022, 0, 1.600)
SK = ('#754730', '#855539', '#946344', '#663f2a')
CLOTH = dict(tunic=('#8a3a24', '#b7a27c', '#6e2a1c', '#9a7a45', '#3f4a56', '#a5512c', '#c2b48f', '#5c4a30', '#7a6a4a'), legs=('#b6a680', '#8f7f5c', '#a3946e', '#6a5a42'), turban=('#a3401f', '#c4822c', '#8c2a1c', '#c7b48a', '#7a2030', '#b8652a', '#4f5a3c'), sash=('#7a1f18', '#a8791f', '#2f3d50', '#c0a468'))


def closed(f):
    """Nothing goes through the walls of the grid."""
    f = np.array(f, np.float32)
    for ax in range(3):
        for e in (0, 1, -1, -2): q = [slice(None)] * 3; q[ax] = e; f[tuple(q)] = np.maximum(f[tuple(q)], .004)
    return f


def grid(lo, hi, cell): ax = [np.arange(l, h, cell, np.float32) for l, h in zip(lo, hi)]; return ax, np.meshgrid(*ax, indexing='ij', sparse=True)


def flesh(P, b):
    """Distances to the parts of the body, both sides at once. b: build, 0 lean to 1 heavy."""
    X, Y, Z = P; M = [X, abs(Y), Z]; f = .90 + .24 * b; D = {}
    D['pelvis'] = smin(egg(P, (-.012, 0, .955), (.112 * f, .158, .120)), egg(M, (-.060, .075, .905), (.088, .086, .10)), .05); D['waist'] = egg(P, (.004 + .02 * b, 0, 1.085), (.098 * f + .03 * b, .137 * f, .135))
    c = smin(egg(P, (-.008, 0, 1.285), (.122, .163, .185)), egg(M, (.055, .072, 1.325), (.062, .085, .068)), .05); c = smin(c, egg(M, (-.070, .085, 1.345), (.055, .085, .11)), .05); c = smin(c, cone(M, (-.02, .02, 1.455), (-.015, .150, 1.425), .052, .050), .06); D['chest'] = c
    D['neck'] = cone(P, (-.022, 0, 1.43), (.006, 0, 1.545), .060, .054)
    u = smin(egg(M, (-.008, .192, 1.375), (.062, .060, .082)), cone(M, S0, E0, .050 * f, .040 * f), .04); D['up'] = smin(u, egg(M, (.012, .262, 1.288), (.047, .044, .078)), .03); D['low'] = smin(cone(M, E0, W0, .041 * f, .026), egg(M, (-.004, .385, 1.105), (.044, .043, .075)), .03)
    h = W0 + V3(.012, .030, -.055); D['hand'] = smin(egg(M, h, (.040, .022, .050)), cone(M, h + V3(.018, .008, -.030), h + V3(.020, -.008, -.078), .017, .012), .02)
    t = smin(cone(M, H0 + V3(-.004, .006, -.01), K0 + V3(0, 0, .03), .088 * f, .055), egg(M, (.026, .104, .70), (.070, .068, .16)), .05); D['thigh'] = t
    s = smin(cone(M, K0, A0, .053, .034), egg(M, (-.030, .103, .360), (.050, .049, .110)), .035); D['shin'] = smin(s, egg(M, K0 + V3(.030, 0, 0), (.034, .040, .048)), .025); D['foot'] = smin(cone(M, (-.036, .100, .042), (.110, .112, .024), .040, .026), egg(M, (.060, .110, .030), (.085, .044, .030)), .025); return D


def face(P, k, beard):
    """A head: skull, brow, cheekbones, nose, lips, jaw, ears; k: small personal shifts."""
    X, Y, Z = P; M = [X, abs(Y), Z]; h = HEADC; c = lambda x, y, z: h + V3(x, y, z)
    f = smin(egg(P, c(-.012, 0, .030), (.098, .076, .092)), cone(P, c(.030, 0, -.035), c(.055, 0, -.082), .058, .030 + .004 * k[0], .95), .05); f = smin(f, egg(M, c(.058, .043, -.012), (.024, .020, .018)), .025); f = smin(f, cone(M, c(.082, .008, .026), c(.066, .048, .024), .0105, .009), .014); f = -smin(-f, egg(M, c(.092, .031, .006), (.022, .020, .013)), .010)
    f = smin(f, cone(P, c(.088, 0, .016), c(.112 + .003 * k[1], 0, -.020), .0075, .0125), .012); f = smin(f, egg(M, c(.100, .012, -.022), (.012, .009, .009)), .007); f = smin(f, egg(P, c(.090, 0, -.047), (.012, .023, .0065)), .006); f = smin(f, egg(P, c(.087, 0, -.058), (.012, .019, .0070)), .005); f = smin(f, egg(M, c(-.010, .079, -.004), (.020, .008, .032)), .006); return f


def smooth_w(F, W, n):
    from scipy import sparse
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); M = sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(W),) * 2).tocsr(); M = M + M.T; M = sparse.diags(1 / np.maximum(np.asarray(M.sum(1)).ravel(), 1)) @ M
    for _ in range(n): W = .5 * W + .5 * (M @ W)
    W[W < .01] = 0; return W / W.sum(1, keepdims=True)


def lin3(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return np.array([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c])


class Man:
    def __init__(s, kind='spear', seed=0, cell=.013, coat=None, warm=False):
        g = s.g = np.random.RandomState(1000 + seed); s.kind = kind; s.seed = seed; s.size = g.uniform(.935, 1.055); b = g.uniform(0, 1) ** 1.3; k = g.normal(size=4) * .6; s.parts = []; lo, hi = (-.42, -.66, -.02), (.42, .66, 1.52); ax, P = grid(lo, hi, cell); D = flesh(P, b); X, Y, Z = P; lo = np.array([a[0] for a in ax]); s.ph = g.uniform(0, 1, 8); pick = lambda n: CLOTH[n][g.randint(len(CLOTH[n]))]; skin = lin3(SK[g.randint(4)]) * g.uniform(1.0, 1.25) * (V3(1.42, 1.22, 1.08) if warm else 1); sleeve = g.uniform(.10, .27) if kind != 'mahout' else 0.; riding = kind in ('rider', 'mahout')
        full = lambda v: np.broadcast_to(v, [len(a) for a in ax]).astype(np.float32); A = np.concatenate
        def join(keys, r=.03):
            f = D[keys[0]]
            for q in keys[1:]: f = smin(f, D[q], r)
            return f
        dist = {q: full(v) for q, v in D.items()}
        def weigh(V, F, n=6, only=None):
            d = np.stack([trilinear(dist[q], lo, cell, V) for q in ('pelvis', 'waist', 'chest', 'neck')] + [np.full(len(V), 9.)] + [np.where(V[:, 1] * sd > (0 if q in ('thigh', 'shin', 'foot') else .0), trilinear(dist[q], lo, cell, V), 9.) for sd in (1, -1) for q in ('up', 'low', 'hand', 'thigh', 'shin', 'foot')], 1)
            if only is not None: d[:, [i for i, q in enumerate(J) if q.rstrip('LR') not in only]] = 9
            w = np.exp(-(d - d.min(1, keepdims=True)) / .022); w[w < .02] = 0; return smooth_w(F, w / w.sum(1, keepdims=True), n)
        def add(name, f, mat, col, only=None, n=6, vary=.12, dirt=.5, z_dust=.55, fold=None):
            V, F = nets(closed(full(f)), lo, cell)
            if fold is not None: V = V + fold(V)
            c = np.repeat(np.asarray(col)[None], len(V), 0) * (1 + vary * 2 * (speck(V + seed, 9.) - .5) + vary * 2 * (speck(V + seed, 40.) - .5))[:, None]; q = np.clip((z_dust - V[:, 2]) / z_dust, 0, 1) ** 1.1 * dirt * (.5 + speck(V + seed, 6.)); q = np.clip(q + .10, 0, .85)[:, None]; c = c * (1 - q) + lin3('#9a7d58') * q; s.parts.append((name, V.astype(np.float32), F, weigh(V, F, n, only), mat, c))
        add('body', smin(smin(join(('chest', 'waist', 'pelvis')), D['neck'], .035), smin(join(('up', 'low', 'hand'), .018), join(('thigh', 'shin', 'foot'), .02), .001), .03), 'skin', skin, vary=.07, dirt=.55, z_dust=.35)
        # a tunic with skirts, or a wrapped lower cloth and a bare or shawled chest
        torso = join(('chest', 'waist', 'pelvis')); r = np.hypot(X, Y * .82); turn = np.arctan2(Y, X + 1e-6); hem = g.uniform(.50, .66) if not riding else .72; wst = 1.03; nf = g.randint(9, 15); flare = np.clip((wst - Z) / (wst - hem), 0, 1); sk = r - (.128 + .03 * b + (.115 if not riding else .06) * flare ** .9 + .012 * flare * np.sin(turn * nf + 3 * flare + k[0])); sk = np.maximum(sk, np.maximum(Z - wst - .03, hem + .012 * np.sin(turn * 5 + k[1]) - Z))
        top = smin(torso, np.maximum(D['up'], abs(Y) - S0[1] - sleeve * .68), .03) - .011; top = np.maximum(top, np.maximum(wst - .03 - Z, Z - 1.462 + .10 * np.clip(X + .02, 0, .1) * (kind != 'x'))); wr = lambda V: np.stack([0 * V[:, 0], 0 * V[:, 0], 0 * V[:, 0]], 1) + (V * [1, 1, 0] / (np.linalg.norm(V[:, :2], axis=1, keepdims=True) + .02)) * (.007 * np.sin(38 * V[:, 2] + 9 * speck(V + seed, 5.) + 3 * V[:, 1] * 9) * np.clip(1.5 - abs(V[:, 2] - 1.08) * 5, .25, 1))[:, None]
        if coat:      # a straight coat of plain cotton: flat in front, tied at the side, long narrow sleeves, a skirt to the knee
            zz = [.60, 1.00, 1.10, 1.25, 1.38, 1.47]; ry, rx = np.interp(Z, zz, [.205, .162, .158, .178, .186, .120]), np.interp(Z, zz, [.165, .118, .116, .124, .116, .080]); q = (abs(X) / rx) ** 2.7 + (abs(Y) / ry) ** 2.7; body = (q ** (1 / 2.7) - 1) * np.minimum(rx, ry) + .0035 * np.sin(turn * 13 + 5 * Z) * np.clip((1.02 - Z) * 4, 0, 1); body = np.maximum(body, np.maximum(Z - 1.462, .60 + .008 * np.sin(turn * 4) - Z)); body = smin(body, np.maximum(smin(torso, np.where(Z < .98, join(('thigh', 'shin'), .02) - .030, join(('thigh',)) - .015) + 0, .04) - .003, np.maximum(Z - 1.462, .62 - Z)), .02); arm_ = np.maximum(smin(D['up'], D['low'], .03) - .016, abs(Y) - 1.); arm_ = np.maximum(arm_, .02 - D['hand']) 
            add('coat_', smin(body, arm_, .025), 'cloth', lin3(coat), ('pelvis', 'waist', 'chest', 'up', 'low', 'thigh'), 7, vary=.05, fold=lambda V: wr(V) * .35)
            shell = body
            e_ = np.maximum(abs(body - .002) - .006, np.maximum(abs(Y - .060 - .10 * np.clip(Z - 1.05, 0, 1)) - .006, np.maximum(-X, 1.05 - Z))); add('edge_', e_, 'cloth', lin3('#7a1f18'), ('waist', 'chest'), 3)
        elif kind != 'mahout' or g.rand() < .3: add('tunic', smin(top, sk, .03), 'cloth', lin3(pick('tunic')), ('pelvis', 'waist', 'chest', 'up', 'thigh'), 9, fold=wr)
        else: add('lower', smin(sk, D['pelvis'] - .02, .03), 'cloth', lin3(pick('legs')), ('pelvis', 'waist', 'thigh'), 9, fold=wr)
        trou = np.maximum(join(('thigh', 'shin'), .02) - .016 - .012 * np.clip((Z - .12) * 3, 0, 1) + .004 * np.sin(50 * Z + 6 * turn), np.maximum(.13 - Z, Z - .90)); add('legs', trou, 'cloth', lin3(pick('legs')), ('pelvis', 'thigh', 'shin'), 6)
        for q in range(2): z_ = 1.035 + .024 * q; add('sash%d' % q, np.maximum(smin(torso, D['waist'], .03) - .030 + .004 * q, abs(Z - z_ - .25 * X * (q - .5)) - .021), 'cloth', lin3(pick('sash')), ('pelvis', 'waist'), 3)
        if kind in ('spear', 'rider', 'bearer') and g.rand() < .75:      # quilted coat or a coat of small plates over the chest
            v = np.maximum((smin(shell, torso - .012, .03) - .009) if coat else smin(torso, D['up'] + .05 * np.clip(abs(Y) - .19, 0, 1) * 20, .03) - .022, np.maximum(1.02 - Z, np.maximum(Z - 1.450, abs(Y) - .205))); add('coat', v, 'plates' if g.rand() < .5 else 'quilt', lin3(('#6a5a44', '#7a6646', '#5b2a1c', '#4a4a48')[g.randint(4)]), ('waist', 'chest', 'up'), 6)
        # head
        ch = .0062; ax2, P2 = grid((HEADC - .17), (HEADC + V3(.19, .17, .19)), ch); lo2 = np.array([a[0] for a in ax2]); hf = face(P2, k, 0); one = lambda n: np.eye(len(J))[[J.index('head')] * n]; s.beard = g.choice(['full', 'short', 'moustache', 'none'], p=[.35, .25, .33, .07])
        def head(name, f, mat, col, vary=.08):
            V, F = nets(closed(np.broadcast_to(f, [len(a) for a in ax2])), lo2, ch); c = np.repeat(np.asarray(col)[None], len(V), 0) * (1 + vary * 2 * (speck(V + seed, 30.) - .5) + vary * (speck(V + seed, 120.) - .5))[:, None]; w = one(len(V)); w2 = np.clip((1.555 - V[:, 2]) / .05, 0, 1) * (mat == 'skin'); w = w * (1 - w2)[:, None]; w[:, J.index('neck')] = w2; s.parts.append((name, V.astype(np.float32), F, w, mat, c)); return V
        nk = cone(P2, (-.022, 0, 1.43), (.006, 0, 1.545), .060, .054); head('head', smin(hf, nk, .03), 'skin', skin); X2, Y2, Z2 = P2; h = HEADC; M2 = [X2, abs(Y2), Z2]
        head('eyes', egg(M2, h + V3(.0735, .031, .007), (.0100, .0098, .0078)), 'eye', lin3('#5a4334'), .02); hair = lin3(('#14100d', '#2a1a10')[warm] if g.rand() < .8 else ('#5b554e', '#94795c')[warm])
        if s.beard != 'none':
            m = np.maximum(cone(M2, h + V3(.104, .004, -.036), h + V3(.076, .036, -.048), .0085, .006), -1) ; head('moustache', m, 'hair', hair, .2)
        if s.beard in ('full', 'short'): t = .016 if s.beard == 'full' else .007; q = smin(hf - t, egg(P2, h + V3(.060, 0, -.098), (.040, .038, .045 if s.beard == 'full' else .02)), .03); q = np.maximum(q, Z2 - (h[2] - .058 + np.clip(abs(Y2) - .035, 0, 1) * 1.15 + np.clip(.055 - X2 + h[0], 0, 1) * .25)); q = np.maximum(q, h[0] - .008 - X2); head('beard', np.maximum(q, -(hf + .004)), 'hair', hair, .25)
        # turban, wound in rolls, or a helmet with neck cloth
        s.helm = kind in ('rider', 'spear') and g.rand() < .45
        if s.helm: d = egg(P2, h + V3(-.010, 0, .045), (.110, .089, .098)); q = smin(np.maximum(d, h[2] + .030 - Z2), cone(P2, h + V3(-.01, 0, .13), h + V3(-.01, 0, .175), .012, .004), .02); head('helmet', q, 'iron', lin3('#75706a'), .15); q = np.maximum(np.maximum(abs(egg(P2, h + V3(-.018, 0, -.01), (.108, .090, .13))) - .006, X2 - h[0] - .02), np.maximum(Z2 - h[2] - .05, h[2] - .115 - Z2)); head('mail', q, 'mail', lin3('#5a5650'), .3)
        else:
            sg = g.choice((-1, 1)); wide = g.uniform(.98, 1.08); fat = g.uniform(.024, .030); q = egg(P2, h + V3(-.012, 0, .062), (.098 * wide, .084 * wide, .080))      # a long cloth wound round and round: every turn is a roll, slantwise over the last
            for n_, (up, r_, tl, yaw) in enumerate(((.030, .092, 15, 0), (.046, .098, -15, 0), (.070, .092, 12, 50), (.088, .078, -16, -40), (.108, .056, 10, 90))):
                c0 = h + V3(-.012, 0, up); x_, y_, z_ = X2 - c0[0], Y2 - c0[1], Z2 - c0[2]; ya = R(yaw * sg); u_ = x_ * math.cos(ya) + y_ * math.sin(ya); v_ = y_ * math.cos(ya) - x_ * math.sin(ya); tr = R(tl * sg + g.uniform(-3, 3)); w_ = v_ * math.cos(tr) + z_ * math.sin(tr); z_ = z_ * math.cos(tr) - v_ * math.sin(tr); an = np.arctan2(w_, u_); rr = np.hypot(u_, w_ * 1.16)
                tw = .0028 * np.sin(z_ * 420 + 2.5 * np.sin(an * 2 + n_) + an * 3 * sg); q = smin(q, np.hypot(rr - r_ * wide, z_ * .92) - fat * (1 + .10 * np.sin(2 * an + n_ + 6 * k[2])) + tw, .005)
            q = np.maximum(q, h[2] + .010 - Z2 - .10 * np.clip(-(X2 - h[0]) - .02, 0, .3))
            head('turban', q, 'cloth', lin3(pick('turban')), .16)
            if g.rand() < .6: q = cone(P2, h + V3(-.10, .02, .04), h + V3(-.125, .03, -.09), .014, .024, .8); head('tail', q, 'cloth', s.parts[-1][5].mean(0), .16)
        s.skins = [Skin(V * s.size, W) for _, V, F, W, _, _ in s.parts]

    # ---------------------------------------------------------------- holding and moving
    def limb(s, B, root, a, b, c, low, hint, names):
        """Two bones from a to c by way of b; the end goes to low, the joint bends towards hint."""
        z = s.size; a, b, c = a * z, b * z, c * z; h = (root @ np.append(a, 1))[:3]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(c - b); d = low - h; D = np.linalg.norm(d); m = .995 * (l1 + l2)
        if D > m: low = h + d / D * m; d = low - h; D = m
        u = d / D; q = (l1 * l1 - l2 * l2 + D * D) / (2 * D); k = math.sqrt(max(l1 * l1 - q * q, 0)); p = hint - u * (hint @ u); p /= np.linalg.norm(p) + 1e-9; kn = h + u * q + p * k; side = root[:3, 1]
        for n, a0, a1, b0, b1 in ((names[0], a, b, h, kn), (names[1], b, c, kn, low)): B[n] = frame(b0, b1, side) @ np.linalg.inv(frame(a0, a1))
        return low

    def spine(s, root, lean=0., twist=0., nod=0., look=0., side=0.):
        z = s.size; B = {'pelvis': root}; B['waist'] = root @ about((0, 0, 1.0 * z), rot('y', lean * .4), rot('z', twist * .4), rot('x', side * .5)); B['chest'] = B['waist'] @ about((0, 0, 1.15 * z), rot('y', lean * .6), rot('z', twist * .6), rot('x', side * .5)); B['neck'] = B['chest'] @ about((-.02 * z, 0, 1.45 * z), rot('y', nod * .4 - lean * .5), rot('z', look * .4 - twist * .4)); B['head'] = B['neck'] @ about((0, 0, 1.54 * z), rot('y', nod * .6 - lean * .3), rot('z', look * .6 - twist * .3)); return B

    def hand(s, B, sd, at, hint=(-.6, .5, -.4), turn=(0, 0, 0)):
        k = 'L' if sd > 0 else 'R'; m = lambda v: V3(v[0], v[1] * sd, v[2]); C = B['chest']; hint = C[:3, :3] @ m(hint); w = s.limb(B, C, m(S0), m(E0), m(W0), np.asarray(at, float), hint, ('up' + k, 'low' + k)); L = B['low' + k]; B['hand' + k] = L @ about(m(W0) * s.size, rot('y', turn[1]), rot('x', turn[0]), rot('z', turn[2])); return w

    def march(s, t, x0=0., y0=0., v=1.0, T=1.06, ground=lambda x, y: 0., carry=None, sway=1.):
        """Walking under arms: heel, flat, toe; the hips turn against the shoulders; every one with his own time."""
        z = s.size; p = t / T + s.ph[0]; X = x0 + v * t; L = v * T; c = lambda f, q: math.cos(2 * math.pi * f * (p - q)); root = move((X, y0 + .016 * c(1, .30), ground(X, y0) - .030 * z + .017 * c(2, .13))) @ about((0, 0, .95 * z), rot('z', -4.5 * c(1, .0)), rot('x', 2.5 * c(1, .32)), rot('y', 3)); B = s.spine(root, 3 + s.ph[1] * 5, 9 * c(1, .0) * sway, -3 + 5 * s.ph[2] + 1.2 * c(2, .2), 14 * math.sin(.7 * t + 6 * s.ph[3]) * s.ph[4]); s.kick = c(1, 0)
        for k, sd, q in (('L', 1, 0.), ('R', -1, .5)):
            u = (p - q); n = math.floor(u); u -= n; duty = .62; xs = lambda m: x0 + v * ((m + q - s.ph[0]) * T) + .56 * duty * L; yy = y0 + sd * .075 * z; pt = 0
            if u < duty: w = u / duty; x = xs(n); lift = 0; pitch = -18 * (1 - smooth(w / .14)) + 42 * smooth((w - .62) / .38) ** 1.4
            else: w = (u - duty) / (1 - duty); a = smooth(w ** .9); x = xs(n) + (xs(n + 1) - xs(n)) * a; lift = .055 * math.sin(math.pi * w) ; pitch = 42 + 14 * math.sin(min(w * 4, 1) * math.pi) - 60 * smooth(w / .85)
            e = .115 * z if pitch > 0 else -.062 * z; cc, ss = math.cos(R(pitch)), math.sin(R(pitch)); sole = V3(x, yy, ground(x, yy) + lift) + V3(e - e * cc, 0, e * ss); f = move(sole) @ rot('z', sd * 6) @ rot('y', pitch); an = V3(A0[0], A0[1] * sd, A0[2]) * z; F0 = f @ move(-V3(0, an[1], 0)); an_w = (F0 @ np.append(an, 1))[:3]; m = lambda v_: V3(v_[0], v_[1] * sd, v_[2])
            if u >= duty: q0 = 0
            lw = s.limb(B, B['pelvis'], m(H0), m(K0), m(A0), an_w, V3(1, .10 * sd, 0), ('thigh' + k, 'shin' + k)); F0[:3, 3] += lw - an_w; B['foot' + k] = F0
        C = B['chest']; at = lambda v_: (C @ np.append(np.array(v_) * z, 1))[:3]
        for sd in (1, -1):
            if carry and sd in carry: s.hand(B, sd, at(carry[sd][0]), *carry[sd][1:]); continue
            sw = -sd * c(1, .04); s.hand(B, sd, at((.02 + .19 * sw, sd * .27, .86 + .05 * abs(sw))), (-1, .25, -.1))
        return B

    def sit(s, seat, spread=62., knee=70., lean=6., twist=0., nod=0., look=0., hands=None, feet=None, side=0., back=0.):
        """Astride: seat is a 4x4 at the place of the pelvis bone; hands: {1: point, -1: point} in the world."""
        z = s.size; B = s.spine(seat, lean, twist, nod, look, side); B['head'] = B['head'] @ about((0, 0, 1.54 * z), rot('x', -.7 * side))      # the head keeps upright when the body gives way
        for k, sd in (('L', 1), ('R', -1)):
            m = lambda v_: V3(v_[0], v_[1] * sd, v_[2]); B['thigh' + k] = seat @ about(m(H0) * z, rot('z', sd * 12), rot('x', sd * 26), rot('y', back - spread)); B['shin' + k] = B['thigh' + k] @ about(m(K0) * z, rot('y', knee)); B['foot' + k] = B['shin' + k] @ about(m(A0) * z, rot('y', (feet or -8)))
        for sd in (1, -1): s.hand(B, sd, hands[sd])
        return B

    def mesh(s, B):
        """The points of every part in the pose B."""
        Ms = [B[j] for j in J]; return [k(Ms) for k in s.skins]

    def grip(s, B, sd, up=(0, 0, 1)):
        """A place in the closed hand: 4x4 with z along up."""
        k = 'L' if sd > 0 else 'R'; h = W0 + V3(.030, .030, -.060); p = (B['hand' + k] @ np.append(V3(h[0], h[1] * sd, h[2]) * s.size, 1))[:3]; z = np.array(up, float); z /= np.linalg.norm(z); x = np.cross((0, 1, 0), z); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, p; return M
