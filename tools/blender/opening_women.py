"""Women and people at work for the opening film: made and moved like opening_people.py, dressed in long skirt, bodice and head cloth.

    Woman(seed, cell, skirt, bodice, veil, stole)     the same parts, bones and movements as Man
    stand(man, t, ...), squat(man, t, ...)           two quiet poses for either
"""
from opening_people import *

DRESS = [('#9a2f24', '#5a1a22', '#d0962c'), ('#b8742a', '#6e2430', '#a8352a'), ('#2f4660', '#8c2a2a', '#c9b78e'), ('#7a2a3a', '#2f3f3a', '#c8772c')]


class Woman(Man):
    def __init__(s, seed=0, cell=.013, dress=None, veil=True):
        g = s.g = np.random.RandomState(3000 + seed); s.kind = 'woman'; s.seed = seed; s.size = g.uniform(.89, .95); s.ph = g.uniform(0, 1, 8); s.parts = []; s.beard, s.helm = 'none', False; k = g.normal(size=4) * .5; lo, hi = (-.48, -.66, -.02), (.48, .66, 1.52); ax, P = grid(lo, hi, cell); D = flesh(P, .05); X, Y, Z = P; lo = np.array([a[0] for a in ax]); skirt, bodice, over = [lin3(c) for c in (dress or DRESS[seed % len(DRESS)])]; skin = lin3(SK[g.randint(4)]) * 1.1
        full = lambda v: np.broadcast_to(v, [len(a) for a in ax]).astype(np.float32); M = [X, abs(Y), Z]; turn = np.arctan2(Y, X + 1e-6); D['chest'] = smin(D['chest'] + .014, egg(M, (.062, .064, 1.275), (.050, .056, .060)), .06); D['waist'] = D['waist'] + .012; D['pelvis'] = smin(D['pelvis'], egg(P, (-.015, 0, .93), (.125, .175, .12)), .05)
        for q in ('up', 'low'): D[q] = D[q] + .008
        dist = {q: full(v) for q, v in D.items()}
        def join(keys, r=.03):
            f = D[keys[0]]
            for q in keys[1:]: f = smin(f, D[q], r)
            return f
        def weigh(V, F, n, only):
            d = np.stack([trilinear(dist[q], lo, cell, V) for q in ('pelvis', 'waist', 'chest', 'neck')] + [np.full(len(V), 9.)] + [np.where(V[:, 1] * sd > 0, trilinear(dist[q], lo, cell, V), 9.) for sd in (1, -1) for q in ('up', 'low', 'hand', 'thigh', 'shin', 'foot')], 1)
            if only is not None: d[:, [i for i, q in enumerate(J) if q.rstrip('LR') not in only]] = 9
            w = np.exp(-(d - d.min(1, keepdims=True)) / .022); w[w < .02] = 0; return smooth_w(F, w / w.sum(1, keepdims=True), n)
        def add(name, f, mat, col, only=None, n=6, vary=.08, dirt=.25, W=None, edge=None):
            V, F = nets(closed(full(f)), lo, cell); c = np.repeat(np.asarray(col)[None], len(V), 0) * (1 + vary * 2 * (speck(V + seed, 9.) - .5) + vary * (speck(V + seed, 40.) - .5))[:, None]
            if edge is not None: q = edge(V)[:, None]; c = c * (1 - q) + lin3('#d6b05a') * q
            q = np.clip((.30 - V[:, 2]) / .30, 0, 1)[:, None] * dirt; c = c * (1 - q) + lin3('#9a7d58') * q; s.parts.append((name, V.astype(np.float32), F, weigh(V, F, n, only) if W is None else W(V, F), mat, c))
        add('body', smin(smin(join(('chest', 'waist', 'pelvis')), D['neck'], .035), smin(join(('up', 'low', 'hand'), .018), np.maximum(join(('shin', 'foot'), .02), Z - .22), .001), .03), 'skin', skin)
        # the skirt: gathered at the waist, wide at the hem, with a printed border; it hangs between both legs and follows them late
        wst, hem = 1.045, .085; u = np.clip((wst - Z) / (wst - hem), 0, 1); r = np.hypot(X * 1.04 + .012, Y); R_ = .118 + .058 * np.clip(u / .16, 0, 1) ** .7 + .150 * u ** 1.15 + (.004 + .017 * u) * np.sin(turn * 17 + 1.6 * np.sin(turn * 3 + k[0]) + 2.2 * u); f = np.maximum(smin(r - R_ - .004, D['pelvis'] - .012 - .004 * np.sin(turn * 17 + 3), .03), np.maximum(Z - wst, hem + .006 * np.sin(turn * 17) - Z))
        def hang(V, F):
            v = np.clip((.98 - V[:, 2]) / .75, 0, 1); a = np.clip(V[:, 1] / .22, -1, 1) * .5 + .5; a = a * a * (3 - 2 * a); w = np.zeros((len(V), len(J)), np.float32); t = .62 * v ** .8; low = np.clip((.55 - V[:, 2]) / .35, 0, 1)
            for b, q in (('L', a), ('R', 1 - a)): w[:, J.index('thigh' + b)] = t * q * (1 - .75 * low); w[:, J.index('shin' + b)] = t * q * .75 * low
            w[:, 0] = 1 - w.sum(1); return w
        add('skirt', f, 'cloth', skirt, vary=.06, W=hang, edge=lambda V: .85 * ((abs(V[:, 2] - .155) < .014) | (abs(V[:, 2] - .205) < .006) | ((abs(V[:, 2] - .30) < .02) & (np.sin(np.arctan2(V[:, 1], V[:, 0]) * 34) > .55))))
        v = np.maximum(smin(join(('chest', 'waist')), np.maximum(D['up'], abs(Y) - .275), .03) - .010, np.maximum(1.055 - Z, Z - 1.462 + .30 * np.clip(X - .01, 0, .1))); add('bodice', v, 'cloth', bodice, ('waist', 'chest', 'up'), 4, edge=lambda V: .8 * (abs(V[:, 2] - 1.068) < .010))
        for q in range(4): add('bangle%d' % q, np.maximum(D['low'] - .009, abs(Z + (abs(Y) - .45) * -.55 - (.985 + .016 * q)) - .0045), 'brass', lin3('#b8913c'), ('low',), 0) if q % 2 else None
        # head: hair parted and drawn back into a knot
        ch = .0062; ax2, P2 = grid(HEADC - .20, HEADC + V3(.19, .20, .19), ch); lo2 = np.array([a[0] for a in ax2]); X2, Y2, Z2 = P2; M2 = [X2, abs(Y2), Z2]; h = HEADC; hf = face(P2, k * .5, 0) + .003
        def head(name, f, mat, col, vary=.08):
            V, F = nets(closed(np.broadcast_to(f, [len(a) for a in ax2])), lo2, ch); c = np.repeat(np.asarray(col)[None], len(V), 0) * (1 + vary * 2 * (speck(V + seed, 30.) - .5))[:, None]; w = np.eye(len(J))[[J.index('head')] * len(V)]; w2 = np.clip((1.555 - V[:, 2]) / .05, 0, 1) * (mat == 'skin'); w = w * (1 - w2)[:, None]; w[:, J.index('neck')] = w2; s.parts.append((name, V.astype(np.float32), F, w, mat, c))
        head('head', smin(hf, cone(P2, (-.022, 0, 1.43), (.006, 0, 1.545), .054, .048), .03), 'skin', skin); head('eyes', egg(M2, h + V3(.0735, .031, .007), (.0100, .0098, .0078)), 'eye', lin3('#3a2a20'), .02)
        q = np.maximum(hf - .012 - .003 * np.sin(150 * Y2 + 40 * X2), np.maximum(X2 - h[0] - .040 - .5 * (Z2 - h[2] - .03), h[2] - .055 - Z2)); q = smin(q, egg(P2, h + V3(-.115, 0, -.02), (.042, .048, .044)), .015); head('hair', q, 'hair', lin3('#17110d'), .2)
        for sd in (1, -1): head('ring%d' % sd, egg(P2, h + V3(-.004, .087 * sd, -.052), (.010, .006, .014)), 'brass', lin3('#c39a44'))
        if veil:      # the head cloth: over the hair, down both sides of the neck and over the back
            c2 = cell; ax3, P3 = grid((-.30, -.36, .86), (.24, .36, 1.80), c2); lo3 = np.array([a[0] for a in ax3]); X3, Y3, Z3 = P3; D3 = flesh(P3, .05); sk = smin(egg(P3, h + V3(-.022, 0, .022), (.120, .100, .108)), egg(P3, h + V3(-.10, 0, -.03), (.06, .065, .07)), .05); back = smin(D3['chest'], np.maximum(D3['up'], abs(Y3) - .24), .05) - .020; neck = egg(P3, (-.055, 0, 1.47), (.095, .125, .13)); b = smin(smin(sk, neck, .06), back, .07); fold = .006 * np.sin(Y3 * 75 + 9 * np.sin(Z3 * 7)) * np.clip((1.58 - Z3) * 5, 0, 1)
            open_ = X3 - (h[0] + .032 - .55 * np.clip(h[2] - .02 - Z3, 0, .16) + .55 * np.clip(Z3 - h[2] - .02, 0, .1)) - .25 * np.clip(1.40 - Z3, 0, 1) * 0; tail = np.where(Z3 < 1.33, np.maximum(b, X3 + .02), b); f = np.maximum(tail + fold - .008, np.maximum(open_, .90 + .05 * np.sin(Y3 * 9 + k[2]) - Z3)); V, F = nets(closed(np.broadcast_to(f, [len(a) for a in ax3])), lo3, c2)
            w = np.zeros((len(V), len(J)), np.float32); a = np.clip((V[:, 2] - 1.42) / .10, 0, 1); a = a * a * (3 - 2 * a); e = np.clip((V[:, 2] - .98) / .16, 0, 1); w[:, J.index('head')] = a; w[:, J.index('chest')] = (1 - a) * e; w[:, J.index('waist')] = (1 - a) * (1 - e); c = np.repeat(over[None], len(V), 0) * (1 + .12 * (speck(V + seed, 12.) - .5))[:, None]; ed = (V[:, 0] > h[0] - .002 - .5 * np.clip(h[2] - V[:, 2], 0, .16)) & (V[:, 2] > 1.42) | (V[:, 2] < .93); c[ed] = c[ed] * .35 + bodice * .65; s.parts.append(('veil', V.astype(np.float32), F, w, 'cloth', c))
        s.parts = [p for p in s.parts if len(p[1])]; s.skins = [Skin(V * s.size, W) for _, V, F, W, _, _ in s.parts]


def legs(m, B, at, turn=8.):
    """Both feet flat on the ground at these places, the knees to the front."""
    z = m.size
    for k, sd in (('L', 1), ('R', -1)):
        q = lambda v: V3(v[0], v[1] * sd, v[2]); F = move(at[sd]) @ rot('z', sd * turn) @ move(-V3(0, A0[1] * sd * z, 0)); an = (F @ np.append(q(A0) * z, 1))[:3]; w = m.limb(B, B['pelvis'], q(H0), q(K0), q(A0), an, V3(1, .25 * sd, .1), ('thigh' + k, 'shin' + k)); F[:3, 3] += w - an; B['foot' + k] = F


def stand(m, t, lean=2., look=0., nod=4., hands=None, seed=0):
    """Upright and at ease: the weight goes from one leg to the other, the head turns."""
    z = m.size; a = math.sin(.62 * t + seed * 2.1); b = math.sin(.31 * t + seed); r = move((0, .022 * a, -.008 * z)) @ about((0, 0, .95 * z), rot('x', 2.2 * a), rot('z', 3 * b)); B = m.spine(r, lean, 3 * b, nod + 2 * b, look + 9 * math.sin(.45 * t + seed), -1.5 * a); legs(m, B, {sd: V3(.01 * sd, .10 * sd * z, 0) for sd in (1, -1)})
    for sd in (1, -1):
        p, h = (hands or {}).get(sd, ((.05, .24 * sd, .86), (-1, .25, -.1))); m.hand(B, sd, (B['chest'] @ np.append(np.array(p, float) * z, 1))[:3], h)
    return B


def squat(m, t, seed=0):
    """Down on the heels at work with both hands on the ground before the knees."""
    z = m.size; a = math.sin(1.7 * t + seed); r = move((-.12 * z + .01 * a, 0, -.70 * z)) @ about((0, 0, .95 * z), rot('y', 14)); B = m.spine(r, 34 + 3 * a, 6 * math.sin(.9 * t), 8, 10 * math.sin(.6 * t)); legs(m, B, {sd: V3(.02, .15 * sd * z, 0) for sd in (1, -1)}, 22.)
    for sd in (1, -1): q = 2 * math.pi * t / 1.5 + (0 if sd > 0 else 2.2); m.hand(B, sd, V3(.50 + .05 * math.cos(q), .10 * sd + .03 * math.sin(q), .22 + .09 * max(0, math.sin(q))) * z, (-.3, .9, -.2))
    return B
