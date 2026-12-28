"""The roofs of the town for opening 6 (Pataliputra, about 300 BCE), courts behind the street, washing, wells, pigeons that fly up once. No people.

Guide: the town scenes of Bharhut and Sanchi and the doorway of the Lomas Rishi cave (150 to 300 years younger than Chandragupta, or cut in stone after timber; still the best picture we
have, no house of the city survives): vaulted roofs, horseshoe gables with a small point, bent ribs, ends of the purlins, pots on the ridge; wells of clay rings are dug up all over the
Ganges plain. Ours: which house has thatch, planks or tiles, all colours, the washing, the pigeons.

    import roofs6 as RO;  mats = RO.more(materials());  Works.vault = RO.vault          same arguments as before; the kind is chosen by the works' own chance, KIND can force it
    RO.yards(mats, Works, free, rise)                                                  courts, trees, wells, washing between the lanes
    P = RO.Pigeons(); each.append(P)                                                    P.to(f) moves them (they rise at 5.1 s)
Houses are built once and set up many times, so the fine roofs cost the card nothing more far away.
"""
import math, os
import numpy as np
from opening_film import Mat, flat_mesh, Mover
from opening_elephant import speck
import opening_cloth as OC
V3 = lambda x, y, z: np.array((x, y, z), float); R = math.radians
THATCH, TILE = 7, 8          # places in the list of materials
STRAW, CLAY, PLANK = ('#b48a5c', '#a07850', '#8f7058', '#bf9764', '#85695a'), ('#80493a', '#8a5444', '#744036', '#8f5f4c'), ('#7b6650', '#6b5743', '#8a7560')


def more(mats):
    global THATCH, TILE; THATCH, TILE = len(mats), len(mats) + 1          # the list may grow
    n = Mat('straw6'); c, g = n.col('c'), n.attr('g'); q = n.v('MULTIPLY', g, (1.6, 34., 34.)); a, b, p = n.noise(q, 1., 4, .7), n.noise(g, .55, 5, .65), n.noise(g, 3.1, 4); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .28, .72, .45, 1.40), n.map(b, .3, .7, .66, 1.18))); base = n.mix(n.map(p, .56, .74, 0., .45), base, '#5c4a3a'); n.set(Base_Color=base, Roughness=.93, Specular_IOR_Level=.2, Normal=n.bump(n.f('ADD', a, n.f('MULTIPLY', p, .7)), .045)); straw = n.m
    n = Mat('burnt6'); c, g = n.col('c'), n.attr('g'); a, b = n.noise(g, 1.1, 5, .65), n.noise(g, 18., 4, .65); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .74, 1.16), n.map(b, .3, .7, .82, 1.14))); base = n.mix(n.map(n.noise(g, 2.3, 5, .7), .60, .74, 0., .5), base, '#4b4a30'); n.set(Base_Color=base, Roughness=.9, Specular_IOR_Level=.25, Normal=n.bump(b, .006)); return list(mats) + [straw, n.m]


def curve(half, rise, q, e): a = np.asarray(e) * R(108.); return np.sin(a) * (half + q), (np.cos(a) + .31) / 1.31 * (rise + q) + .09 * rise * np.exp(-np.abs(np.asarray(e) / .11) ** 1.6)


def vault(s, a, b, half, rise, col, over=.35, thick=.22, gable=True, mat=2, pots=3, wall='#c9a77c', lattice=True, kind=None):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = float(np.linalg.norm(d)); d = d / L; sd = np.cross((0, 0, 1), d); up = V3(0, 0, 1); g = s.g; kind = kind or os.environ.get('KIND') or ('thatch', 'thatch', 'plank', 'thatch', 'thatch', 'thatch', 'plank', 'thatch', 'thatch', 'thatch', 'tile', 'thatch', 'thatch')[g.randint(13)]; sag = lambda u: -.09 * np.sin(np.pi * np.clip((np.asarray(u) + over) / (L + 2 * over), 0, 1)) * min(1., L / 6); lum = g.uniform(0, 50)
    P3 = lambda u, x, z: a + np.asarray(u)[..., None] * d + np.asarray(x)[..., None] * sd + (np.asarray(z) + sag(u))[..., None] * up; e0 = np.linspace(-1, 1, 1601); cx, cz = curve(half, rise, 0., e0); arc = np.r_[0, np.cumsum(np.hypot(np.diff(cx), np.diff(cz)))]; T = arc[-1]; nx, nz = np.gradient(cz), -np.gradient(cx); ln = np.hypot(nx, nz); nx, nz = -nx / ln, -nz / ln          # outward
    at = lambda t, h: (np.interp(t, arc, cx) + h * np.interp(t, arc, nx), np.interp(t, arc, cz) + h * np.interp(t, arc, nz))
    G4 = lambda n, m: OC.grid_faces(n, m)
    if kind == 'tile':
        mid = T / 2; row, wide = .235, .205; tone = CLAY[g.randint(4)]; patch = g.uniform(.2, .8, (3, 2)) * [L, T]
        us = np.arange(-over, L + over, wide); k = 0; V, C, F = [], [], []; base = np.array(_lin(tone))
        for side in (1, -1):
            for r in range(int(mid / row) + 1):          # from the eaves up; each row lies on the one below
                t0, t1 = r * row - .04, r * row + row * 1.28
                if t1 > mid: t1 = mid
                n = len(us); j = g.normal(size=(n, 4)); q0 = us + j[:, 0] * .008 + (r % 2) * wide / 2; pr = np.array((-1., -.5, 0., .5, 1.)); hump = .030 * (1 - pr ** 2)
                lo = np.stack([np.repeat((t0 + j[:, 1] * .012)[:, None], 5, 1), q0[:, None] + pr * wide * .53, .055 + hump + j[:, 2:3] * .010], -1); hi = np.stack([np.full((n, 5), t1), q0[:, None] + pr * wide * .46, .012 + hump * .8 + 0 * j[:, 2:3]], -1); fr = lo - [0, 0, .028]
                M = np.stack([fr, lo, hi], 1).reshape(-1, 3); tt = M[:, 0] if side > 0 else T - M[:, 0]; x, z = at(tt, M[:, 2]); V.append(P3(M[:, 1], x, z)); f = np.array([(i * 5 + c, i * 5 + c + 1, (i + 1) * 5 + c + 1, (i + 1) * 5 + c) for i in range(2) for c in range(4)]); f = f if side > 0 else f[:, ::-1]; F.append((f[None] + 15 * np.arange(n)[:, None, None] + k).reshape(-1, 4)); k += 15 * n
                w = np.exp(.17 * g.normal(size=n)); newer = np.min(np.hypot(q0[:, None] - patch[:, 0], (t0 if side > 0 else T - t0) - patch[:, 1]) - .8, 1) < 0; w = np.where(newer, w * 1.35, w); c = base * w[:, None]; damp = speck(np.stack([q0, np.full(n, r * row * side), np.full(n, lum)], -1), .8); c = np.where((damp > (.55 if side * sd[1] < 0 else .66))[:, None], c * .55 + np.array(_lin('#4d4a2c')) * .45, c); C.append(np.repeat(c, 15, 0))
        _put(s, np.concatenate(V), np.concatenate(F), np.concatenate(C), TILE, 1.); under, edge = .0, .10
        for u in np.arange(-over + .1, L + over, .34): x, z = at(np.array([mid - .16, mid, mid + .16]), np.array([.07, .13, .07])); p = P3(np.full(3, u), x, z); s.post(p[1] - d * .21 - [0, 0, .07], p[1] + d * .20 - [0, 0, .05], .135, .115, tone, TILE, 8)          # ridge tiles
    else:
        th = .40 if kind == 'thatch' else .10; n = max(12, int((L + 2 * over) / .22)); us = np.linspace(-over, L + over, n); m = 86 if kind == 'thatch' else 61; t = np.linspace(-.14 if kind == 'thatch' else 0, T + (.14 if kind == 'thatch' else 0), m); U, S_ = np.meshgrid(us, t, indexing='ij'); base = np.array(_lin((STRAW if kind == 'thatch' else PLANK)[g.randint(3 if kind != 'thatch' else 5)]))
        if kind == 'thatch':
            q = np.minimum(S_, T - S_); lay = np.mod(q + .16 * (speck(np.stack([U, S_, 0 * U + lum], -1), 1.3) - .5), .85) / .85; h = th + .045 * (1 - lay) ** 2 + .07 * (speck(np.stack([U, S_, 0 * U + lum], -1), .55) - .5) + .025 * (speck(np.stack([U * 5, S_, 0 * U + lum], -1), 1.6) - .5); h = h + .13 * np.exp(-((S_ - T / 2) / .5) ** 2); tone = 1 + .5 * (speck(np.stack([U, S_, 0 * U + lum], -1), .8) - .5); jag = np.where((np.arange(m) == 0) | (np.arange(m) == m - 1), 1., 0.); S2 = S_ + jag * np.where(S_ < T / 2, -1, 1) * .14 * g.rand(n, m)
        else: brd = np.floor(U / .27); wn = np.random.RandomState(int(lum * 9)).rand(400); h = .05 + .055 * (brd.astype(int) % 2) + .02 * wn[(brd.astype(int) + 50) % 400]; tone = .72 + .55 * wn[(brd.astype(int) + 90) % 400]; S2 = S_
        x, z = at(np.clip(S2, 0, T), h); below = np.minimum(S2, 0) + np.minimum(T - S2, 0); z = z + below * .9; P = P3(U, x, z); sc = np.stack([S_, U, 0 * U], -1) if kind == 'thatch' else np.stack([U, 0 * U, S_], -1); col_ = base * tone[..., None]; s.V.append(P.reshape(-1, 3)); s.F.append(G4(n, m) + s.n); s.C.append(col_.reshape(-1, 3)); s.G.append(sc.reshape(-1, 3) + lum); s.M.append(np.full((n - 1) * (m - 1), THATCH if kind == 'thatch' else 0)); s.n += n * m
        x, z = at(np.clip(t, 0, T), 0 * t - .02)
        for u, i in ((-over, 0), (L + over, n - 1)):          # the cut edge, a hand's breadth and more
            I = P3(np.full(m, u), x, z); O = P[i]; _put(s, np.concatenate([I, O]), np.stack([np.arange(m - 1), np.arange(m - 1) + m, np.arange(m - 1) + m + 1, np.arange(m - 1) + 1], 1), np.repeat((base * .78)[None], 2 * m, 0), THATCH if kind == 'thatch' else 0, 1.)
        for sg in (0, -1): I = P3(us, *[np.full(n, q[sg]) for q in (x, z)]); O = P[:, sg]; _put(s, np.concatenate([I, O]), np.stack([np.arange(n - 1), np.arange(n - 1) + n, np.arange(n - 1) + n + 1, np.arange(n - 1) + 1], 1), np.repeat((base * .6)[None], 2 * n, 0), THATCH if kind == 'thatch' else 0, 1.)
        for sg in (1, -1):          # poles of bamboo tied over it
            for t_ in ((.42, 1.9) if kind == 'thatch' else (.5, T * .27)): xx, zz = at(np.array([T / 2 + sg * t_]) if t_ < 1.5 and kind == 'thatch' else np.array([T / 2 + sg * (T / 2 - t_)]), np.array([th + .11 if kind == 'thatch' else .16])); p, q = P3(np.array([-over - .12]), xx, zz)[0], P3(np.array([L + over + .12]), xx, zz)[0]; m_ = (p + q) / 2 - [0, 0, .05]; s.post(p, m_, .045, .045, '#9a8458', 0, 6); s.post(m_, q, .045, .04, '#9a8458', 0, 6)
        if kind == 'thatch':
            for u in np.arange(0, L + .1, 1.15): tt = np.linspace(T / 2 - .85, T / 2 + .85, 7); xx, zz = at(tt, np.full(7, th + .15)); p = P3(np.full(7, u), xx, zz); [s.post(p[i], p[i + 1], .035, .035, '#8a744c', 0, 5) for i in range(6)]          # crossed sticks that hold the ridge
        else:
            for _ in range(5): u, t_ = g.uniform(.4, L - .4), T / 2 + g.uniform(-.8, .8); xx, zz = at(np.array([t_]), np.array([.17])); p = P3(np.array([u]), xx, zz)[0]; s.post(p - [0, 0, .06], p + [0, 0, .10], 1, 1, '#8d8375', 1, 7, [(0, .16), (.5, .19), (1., .08)])
        edge = th
    x, z = at(np.linspace(0, T, 49), np.full(49, -.03)); un = [P3(np.full(49, u), x, z) for u in (-over, L + over)]; s.add(np.concatenate(un), np.stack([np.arange(48), np.arange(48) + 49, np.arange(48) + 50, np.arange(48) + 1], 1), '#3a2a1c', 0)
    for u, f in ((-over, -1), (L + over, 1)):          # bent ribs, one behind the other, and the ends of the purlins
        for q0, q1, o, c in ((-.13, .02, -.03, '#6a482e'), (-.33, -.17, -.24, '#50361f')):
            k = 41; tt = np.linspace(0, T, k); (xa, za), (xb, zb) = at(tt, np.full(k, q0)), at(tt, np.full(k, q1)); uu = np.full(k, u + f * o); A, B, D = P3(uu, xa, za), P3(uu, xb, zb), P3(uu - f * .14, xa, za); i = np.arange(k - 1); s.add(np.concatenate([A, B]), np.stack([i, i + 1, i + k + 1, i + k], 1), c, 0); s.add(np.concatenate([A, D]), np.stack([i, i + 1, i + k + 1, i + k], 1), c, 0)
        for w in np.linspace(.07, .93, 9): xx, zz = at(np.array([w * T]), np.array([-.10])); p = P3(np.array([u]), xx, zz)[0]; s.post(p - d * f * .5, p + d * f * .16, .065, .06, '#7a5a3a', 0, 7)
    if gable:
        for u, f in ((.05, -1), (L - .05, 1)):
            k = 49; tt = np.linspace(0, T, k); xx, zz = at(tt, np.full(k, -.03)); hx, hz = xx * .60, .10 * rise + (zz - 0) * .72; uu = np.full(k, u); O = P3(uu, xx, zz); H = P3(uu, hx, hz); i = np.arange(k - 1); s.add(np.concatenate([H, O]), np.stack([i, i + 1, i + k + 1, i + k], 1), wall, 1); base_ = P3(uu, xx, 0 * zz); lowr = P3(uu, hx, 0 * hz + .10 * rise); s.add(P3(np.full(4, u), np.array([-half * .95, half * .95, half * .95, -half * .95]), np.array([-.12, -.12, .13 * rise, .13 * rise])), [(0, 1, 2, 3)], wall, 1)
            B0 = P3(uu - f * .35, hx, hz); B1 = P3(uu - f * .35, hx, 0 * hz + .10 * rise); s.add(np.concatenate([B1, B0]), np.stack([i, i + 1, i + k + 1, i + k], 1), '#160e08', 4); s.add(np.concatenate([H, B0]), np.stack([i, i + 1, i + k + 1, i + k], 1), '#4a3220', 0)
            K0, K1 = P3(uu + f * .07, hx, hz), P3(uu + f * .07, hx * 1.09, .10 * rise + (hz - .10 * rise) * 1.07); s.add(np.concatenate([K0, K1]), np.stack([i, i + 1, i + k + 1, i + k], 1), '#6a482e', 0)          # the frame of the opening
            hw = float(np.abs(hx).max()); hh = float(hz.max()); inside = lambda X, Z: np.interp(Z, hz[:k // 2 + 1], np.abs(hx[:k // 2 + 1])) > np.abs(X)
            if lattice:          # laths of bamboo, slanting both ways, never a straight grid; below them a low old railing
                for sg in (1, -1):
                    for c in np.arange(-hw - hh, hw + hh, .34):
                        Z = np.linspace(.10 * rise + .02, hh, 40); X = c + sg * (Z - .10 * rise); ok = inside(X, Z)
                        if ok.sum() > 2: j = np.flatnonzero(ok); p, q = P3(np.full(2, u + f * (.01 + .02 * sg)), X[j[[0, -1]]], Z[j[[0, -1]]]); s.post(p, q, .020, .020, '#9a8052', 0, 4)
                z0 = .10 * rise; W_ = float(np.interp(z0 + .5, hz[:k // 2 + 1], np.abs(hx[:k // 2 + 1]))); n = max(2, int(W_ / .32)); [s.post(*P3(np.full(2, u + f * .12), np.full(2, w), np.array([z0 - .05, z0 + .62])), .055, .055, '#7a5636', 0, 6) for w in np.linspace(-W_, W_, 2 * n + 1)]; [s.post(*P3(np.full(2, u + f * .12), np.array([-W_, W_]), np.full(2, z0 + h_)), .04, .04, '#7a5636', 0, 6) for h_ in (.14, .30, .46, .64)]
    for u in np.linspace(.10, .90, pots) * L if pots else (): x, z = at(np.array([T / 2]), np.array([edge + .12])); p = P3(np.array([u]), x, z)[0]; s.pot(p[0], p[1], p[2] - .05, .17, ('#8f4a30', '#7d3f2b', '#2a2420')[g.randint(3)])


def _lin(h): from opening_people import lin3; return lin3(h)
def _put(s, V, F, C, mat, k): s.V.append(V); s.F.append(F + s.n); s.C.append(C); s.G.append(V + s.g.uniform(0, 40, 3)); s.M.append(np.full(len(F), mat)); s.n += len(V)


def kitchen(b, x, y, z, k):
    """The small house of a fire: walls of clay, a steep roof of old grey straw in thick courses, the ridge across the street's line so that its slope and wall are seen, a raised cap in the ridge where the smoke comes out. No two are alike; k may be any number, so there can be more than three fires."""
    g = np.random.RandomState(80 + k); L, w, hw, hr = ((5.6, 3.8, 2.3, 2.4), (4.8, 3.4, 2.1, 2.2), (6.6, 4.2, 2.4, 2.6))[k % 3]; clay, straw = ('#a88a68', '#b7a68a', '#9a7656', '#c0ac8c', '#8f7a60')[k % 5], ('#77684a', '#8a7a58', '#6c6049', '#7f7150')[k % 4]; q = g.uniform(.84, 1.16, 4) if k > 2 else np.ones(4); L, w, hw, hr = L * q[0], w * q[1], hw * (1 + (q[2] - 1) * .5), hr * q[3]; X0, X1, Y0, Y1 = x - w / 2, x + w / 2, y - L / 2, y + L / 2
    b.block(X0, X1, Y0, Y1, z - .4, z + hw, clay, 1); b.block(X0 - .12, X1 + .12, Y0 - .12, Y1 + .12, z - .4, z + .35, '#7d6148', 1); dy = y + (.9, -.8, 1.2)[k % 3]; b.block(X0 - .03, X0 + .1, dy - .42, dy + .42, z + .35, z + 1.85, '#1a120b', 4); b.beam((X0 - .05, dy - .62, z + 1.92), (X0 - .05, dy + .62, z + 1.92), .14, .14, '#5a4028', 0); [b.beam((X0 - .05, dy + e * .5, z + .35), (X0 - .05, dy + e * .5, z + 1.9), .11, .11, '#5a4028', 0, up=(1, 0, 0)) for e in (1, -1)]
    for Y in (Y0 + .02, Y1 - .02): b.add([(X0, Y, z + hw), (X1, Y, z + hw), (x, Y, z + hw + hr)], [(0, 1, 2, 2)], clay, 1)
    base = np.array(_lin(straw)); eave = .55; run = w / 2 + eave; low = z + hw - eave * hr / (w / 2); high = z + hw + hr + .12; rows = 6; ys = np.arange(Y0 - .5, Y1 + .51, .09); n = len(ys); sag = -.10 * np.sin(np.pi * (ys - ys[0]) / (ys[-1] - ys[0]))
    for sd in (1, -1):
        for r in range(rows):          # from the eaves up, each course lies on the one below and ends ragged
            t0, t1 = r / rows - .02, min(1., (r + 1.35) / rows); rag = .035 * g.rand(n) + .03 * np.sin(ys * g.uniform(1.5, 3.) + g.uniform(0, 6)); T = np.stack([t0 - rag, t0 - rag, np.full(n, (t0 + t1) / 2), np.full(n, t1)], 1); lift = np.stack([np.full(n, .02), .20 + .03 * g.rand(n), .17 + .03 * g.rand(n), np.full(n, .06)], 1)
            P = np.stack([x + sd * (run * (1 - T) + lift * .72), np.repeat(ys[:, None], 4, 1), low + (high - low) * T + lift * .55 + sag[:, None]], -1); c = base * (1 + .35 * (speck(np.stack([np.repeat(ys[:, None], 4, 1), T * 6 + r, 0 * T + sd + k * 9], -1), 1.1) - .5))[..., None] * np.array((.55, .9, 1., .9))[None, :, None] * g.uniform(.86, 1.1); F = OC.grid_faces(n, 4); b.V.append(P.reshape(-1, 3)); b.F.append(F + b.n); b.C.append(c.reshape(-1, 3)); b.G.append(np.stack([T * 4 + r * 3.1, np.repeat(ys[:, None], 4, 1), 0 * T], -1).reshape(-1, 3) + k * 17); b.M.append(np.full(len(F), THATCH)); b.n += n * 4
        for e in (Y0 - .42, Y1 + .42): b.post((x + sd * (run + .1), e, low - .05), (x - sd * .22, e + g.uniform(-.04, .04), high + .42), .055, .05, '#6e5636', 0, 7)          # bamboo along the edge, crossed over the ridge
        t_ = .52; q = x + sd * (run * (1 - t_) + .17), low + (high - low) * t_ + .15; b.post((q[0], Y0 - .55, q[1]), (q[0], Y1 + .55, q[1]), .04, .035, '#7d6845', 0, 6)
    yc = y; b.post((x, Y0 - .5, high + .05), (x, yc - .62, high + .0), .17, .16, straw, THATCH, 9); b.post((x, yc + .62, high + .0), (x, Y1 + .5, high + .05), .16, .17, straw, THATCH, 9)
    for e in (1, -1): b.post((x + e * .34, yc - .5, high - .15), (x + e * .34, yc - .5, high + .42), .04, .04, '#5a4028', 0, 6); b.post((x + e * .34, yc + .5, high - .15), (x + e * .34, yc + .5, high + .42), .04, .04, '#5a4028', 0, 6); b.beam((x + e * .30, yc - .75, high + .50), (x + e * .30, yc + .75, high + .50), .75, .10, straw, THATCH, up=(e * .6, 0, .8))
    [b.pot(X0 - .5 - .4 * i, dy - e * 1.1 - .3 * i, z, g.uniform(.17, .27), ('#8f4a30', '#2a2420', '#7d3f2b')[(i + k) % 3]) for i, e in ((0, 1), (1, 1), (0, -1))]; [b.beam((X0 - .3, y - L * .36 + g.uniform(-.1, .1) + .0, z + .1 + .13 * i), (X0 - .3, y - L * .36 + 1.3 + g.uniform(-.1, .1), z + .1 + .13 * i), .24, .12, ('#6a4a2e', '#7c5a3a')[i % 2], 0) for i in range(6)]          # jars and a stack of firewood


def yards(mats, Works, free, rise, seed=14):
    """Small courts in the lanes: a wall of mud, a well of clay rings, a tree, a line with washing, stacks of wood and jars. Set only where the fourth and fifth second see them."""
    import opening_land as LA
    b = Works(seed); g = b.g; G = LA.Grove(33); out = []
    for k in range(900):
        x = g.uniform(26, 480); sy = g.choice((-1, 1)); y = sy * g.uniform(17.5, 20 + x * .50)
        if len(out) > 130: break
        if free(x, y): continue
        z = float(rise(x)); out.append((x, y)); w = g.uniform(1.8, 3.2)
        for i in range(5): b.post((x, y, z + .16 * i), (x, y, z + .16 * i + .15), 1, 1, '#a0603e', 3, 16, [(0, .62), (.2, .66), (.8, .66), (1., .62), (1., .52), (.0, .52)])
        [b.post((x + e * .85, y, z), (x + e * .85, y, z + 2.0), .06, .05, '#6b4a30', 0, 6) for e in (1, -1)]; b.post((x - 1., y, z + 1.95), (x + 1., y, z + 1.95), .05, .05, '#6b4a30', 0, 6)
        p, q = V3(x - w, y + 1.8, z + 4.6), V3(x + w, y + 1.8 + g.uniform(-.8, .8), z + 4.8); [b.post((*e[:2], z), e, .06, .045, '#7c6a48', 0, 6) for e in (p, q)]; t = np.linspace(0, 1, 13); rope = p + (q - p) * t[:, None] - np.stack([0 * t, 0 * t, .22 * np.sin(np.pi * t)], 1); [b.post(i, j, .012, .012, '#b8a67c', 0, 4) for i, j in zip(rope, rope[1:])]
        u = .08
        while u < .82:
            du = g.uniform(.12, .24); n = 9; U, S_ = np.meshgrid(np.linspace(u, u + du, n), np.linspace(0, 1, 9), indexing='ij'); L = g.uniform(.9, 2.); P = p + (q - p) * U[..., None] - np.stack([0 * U, .07 * np.sin(U * 90) * S_ + .10 * S_ ** 2, .22 * np.sin(np.pi * U) + L * S_], -1); b.add(P, OC.grid_faces(n, 9), ('#d9ccb0', '#c87a34', '#a83c2c', '#e6dcc4', '#5a6d86', '#c9a24a')[g.randint(6)], 6); u += du + g.uniform(.01, .07)
        for _ in range(5): b.pot(x + g.uniform(-2.6, 2.6), y - 1.2 + g.uniform(-.6, .6), z, g.uniform(.16, .28), ('#8f4a30', '#2a2420')[g.randint(2)])
        G.put(('neem', 'neem', 'date')[k % 3], x + g.uniform(-3, 3), y - sy * 2.2, g.uniform(.55, .85), g.uniform(0, 6.3), k % 2, z)
    for k, (x, y, *_) in enumerate(Smokes.FIRES): kitchen(b, x, y, float(rise(x)), k)          # every smoke has its kitchen
    b.mesh('yards', mats); return out


class Pigeons:
    """A flock that sits on a ridge and flies up once: from second T0 on, in a wide bow across the street and away."""
    T0 = 5.1
    def __init__(s, n=15, start=(66., 14.5, 11.5), seed=6):
        s.g = g = np.random.RandomState(seed); s.p = np.asarray(start) + g.normal(size=(n, 3)) * [3.2, 1.5, .25]; s.d = np.sort(g.gamma(2., .16, n)); s.w = g.uniform(5.6, 7.2, n); s.ph = g.uniform(0, 6.28, n); s.j = g.normal(size=(n, 3)); m = Mat('pigeon'); m.set(Base_Color=m.col('c'), Roughness=.7); c = np.array([_lin(q) for q in ('#5d6470', '#6e7480', '#484d57', '#8d8f94')])[g.randint(4, size=n)]
        X = np.array([.180, .158, .138, .112, .080, .025, -.050, -.120, -.175]); ry = np.array([.002, .008, .023, .028, .024, .046, .051, .034, .012]); rz = np.array([.002, .008, .022, .027, .025, .044, .046, .029, .008]); zc = np.array([.040, .043, .048, .045, .034, .012, .004, .008, .014]); th = np.arange(8) * math.pi / 4          # beak, round head, full breast, narrow back
        B = np.stack([np.repeat(X[:, None], 8, 1), ry[:, None] * np.cos(th), zc[:, None] + rz[:, None] * np.sin(th)], -1).reshape(-1, 3); r = np.linspace(-1, 1, 7); tail = np.concatenate([np.stack([np.full(7, -.13), r * .020, .016 + 0 * r], 1), np.stack([-.225 + .004 * r ** 2, r * .058, .014 + 0 * r], 1), np.stack([-.300 + .020 * r ** 2, r * .088, .010 + 0 * r], 1)]); s.body = np.concatenate([B, tail]); nb = len(s.body)
        ring = np.array([(a * 8 + b, a * 8 + (b + 1) % 8, (a + 1) * 8 + (b + 1) % 8, (a + 1) * 8 + b) for a in range(8) for b in range(8)]); fan = np.array([(72 + a * 7 + b, 72 + a * 7 + b + 1, 72 + (a + 1) * 7 + b + 1, 72 + (a + 1) * 7 + b) for a in range(2) for b in range(6)]); m_ = 7; wing = np.array([(a * 3 + b, a * 3 + b + 1, (a + 1) * 3 + b + 1, (a + 1) * 3 + b) for a in range(m_ - 1) for b in range(2)]); quad = np.concatenate([ring, fan, wing + nb, wing + nb + 3 * m_]); s.k = nb + 6 * m_
        up = np.sin(th) > .3; col = np.zeros((s.k, 3)) + _lin('#8b8d90'); col[:72] = _lin('#85878a'); col[:8] = _lin('#4a4540'); col[8:40] = _lin('#6a6e70'); col[32:40] = _lin('#68736c'); col[72:86] = _lin('#a9aaaa'); col[86:93] = _lin('#4e4f52')          # soft grey, neck a little green, dark band at the end of the tail
        for w in (0, 1): W = col[nb + w * 3 * m_:nb + (w + 1) * 3 * m_].reshape(m_, 3, 3); W[:, 0] = _lin('#9a9b9c'); W[:, 1] = _lin('#a6a6a5'); W[:, 2] = _lin('#6d6e70'); W[-2:] = _lin('#5c5d60')
        tone = np.array([(1., 1., 1.), (.72, .72, .74), (1.35, 1.33, 1.28), (.9, .86, .80), (1.1, 1.1, 1.1), (2.0, 1.95, 1.85), (.55, .55, .57)])[g.choice(7, n, p=(.26, .20, .14, .12, .14, .06, .08))]; c = np.clip(col[None] * tone[:, None] * g.uniform(.9, 1.1, (n, 1, 1)), 0, .9)          # blue-grey, dark, pale, brownish, a white one now and then
        m.set(Transmission_Weight=0.); s.n = n; s.o = Mover(flat_mesh('pigeons', s.at(0).reshape(-1, 3), np.concatenate([quad + s.k * i for i in range(n)]), m.m, {}, dict(c=c.reshape(-1, 3)), smooth=True))
    def way(s, t):
        q = np.clip(t - s.T0 - s.d, 0, None); v = q * q / (q + .5); return s.p + np.stack([(7.5 + s.j[:, 0] * 1.3) * v, 1.9 * v + .5 * v * v * .5 + s.j[:, 1] * 1.1 * v, 5.0 * v - .35 * v * v + s.j[:, 2] * .45 * v], 1), q
    def at(s, f):
        t = f / 24; p, q = s.way(t); p2, _ = s.way(t + .05); d = p2 - p; d = np.where(np.linalg.norm(d, axis=1)[:, None] > 1e-4, d, s.j * [1, 1, 0] + 1e-3); d /= np.linalg.norm(d, axis=1)[:, None]; sd = np.cross((0, 0, 1.), d); sd /= np.linalg.norm(sd, axis=1)[:, None]; up = np.cross(d, sd); open_ = np.clip(q / .16, 0, 1)[:, None, None]; w_ = 2 * np.pi * s.w * t + s.ph; L = [np.repeat(s.body[None], s.n, 0)]; span = np.linspace(0, 1, 7); lead, trail = np.interp(span, (0, .2, .42, .7, 1), (.062, .078, .098, .050, -.050)), np.interp(span, (0, .2, .42, .7, .9, 1), (-.080, -.092, -.070, -.075, -.085, -.075)); glide = (np.sin(1.7 * t + s.ph * 3) > .80) & (q > 1.2); beat = np.where(glide, .25, 1.)          # some glide for a moment, wings held up a little
        for e in (1, -1):
            a = np.where(glide, .22, .18) + .88 * beat * np.sin(w_); o = np.where(glide, .10, .10) + 1.12 * beat * np.sin(w_ - .75); fold = 1 - .22 * np.clip(np.cos(w_), 0, 1) * beat          # the hand follows the arm, on the way up the wing is drawn in
            y, z = np.zeros((s.n, 7)), np.zeros((s.n, 7))
            for i in range(1, 7): ang = np.where(span[i] <= .45, a, o); y[:, i] = y[:, i - 1] + .345 / 6 * np.cos(ang) * fold; z[:, i] = z[:, i - 1] + .345 / 6 * np.sin(ang)
            chord = np.stack([lead, lead * .55 + trail * .45, trail], 1); camber = np.array((0, .012, -.004)); W = np.stack([np.repeat(chord[None], s.n, 0), np.repeat((e * (.035 + y))[..., None], 3, 2), .030 + z[..., None] + camber], -1); rest = np.stack([.055 - .30 * span[:, None] - np.array((0., .012, .03)), e * (.046 - .030 * span[:, None] + 0 * camber), .045 - np.array((0., .022, .045)) * (1 - .6 * span[:, None])], -1); L.append((W * open_[..., None] + rest[None] * (1 - open_[..., None])).reshape(s.n, -1, 3))
        B = np.concatenate(L, 1) * (1.12 * (1 + .08 * s.j[:, 0]))[:, None, None]; return p[:, None] + B[..., :1] * d[:, None] + B[..., 1:2] * sd[:, None] + B[..., 2:] * up[:, None]
    def to(s, f): s.o.to(s.at(f).reshape(-1, 3), s.at(f + 1).reshape(-1, 3))


class Smokes:
    """Three threads of morning smoke, no two alike (the owner: "each smoke has to be unique"). One wind bends all of them; each has its own fire: height, thickness, colour, curl, age and speed.
    A thread is a body of air whose density follows a line that the wind bends more and more; two layers of noise curl it, a third tears it to shreds higher up. to(f) lets it rise."""
    WIND = (.42, .91)
    #        x, y (a court or a roof opening), foot above the ground, height, breadth below and above, colour, density, curl, tearing, speed (m/s), noise size, seed
    FIRES = ((103., 28.5, 4.7, 26., .16, 2.1, (.62, .70, .82), .85, 7.5, .62, 1.1, .30, 3.), (97., -26., 4.7, 15., .30, 1.5, (.86, .84, .80), .5, 4.2, .56, .7, .55, 41.), (236., -86., 4.7, 44., .35, 5.0, (.72, .74, .80), .65, 13.0, .60, 2.2, .17, 77.))
    def __init__(s, rise):
        s.t = []
        for k, (x, y, foot, H, r0, r1, tint, dens, curl, tear, speed, size, seed) in enumerate(s.FIRES):
            z0 = float(rise(x)) + foot; n = Mat('smoke_%d' % k); P = n.node('NewGeometry', out=0); q = n.node('SeparateXYZ', P).node.outputs; u = n.map(q[2], z0, z0 + H); drift = n.N.new('ShaderNodeCombineXYZ'); s.t.append((drift, speed)); up = n.v('SUBTRACT', P, drift.outputs[0]); sd = n.v('ADD', up, (seed, seed * 1.7, seed * .3))
            lean = n.f('MULTIPLY', n.f('POWER', u, 1.9), H * .42); a = n.node('SeparateXYZ', n.noise(sd, size * .45, 3, .5, out=1)).node.outputs; c = n.node('SeparateXYZ', n.noise(sd, size * 1.9, 4, .6, out=1)).node.outputs; amp, amp2 = n.f('MULTIPLY', u, curl), n.f('MULTIPLY', n.f('SQRT', u), curl * .30)
            off = lambda i, w: n.f('ADD', n.f('MULTIPLY', lean, w), n.f('ADD', n.f('MULTIPLY', n.f('SUBTRACT', a[i], .5), n.f('MULTIPLY', amp, 2.)), n.f('MULTIPLY', n.f('SUBTRACT', c[i], .5), n.f('MULTIPLY', amp2, 2.)))); dx, dy = n.f('SUBTRACT', n.f('SUBTRACT', q[0], x), off(0, s.WIND[0])), n.f('SUBTRACT', n.f('SUBTRACT', q[1], y), off(1, s.WIND[1])); rr = n.f('SQRT', n.f('ADD', n.f('MULTIPLY', dx, dx), n.f('MULTIPLY', dy, dy))); wide = n.f('ADD', r0, n.f('MULTIPLY', n.f('POWER', u, 1.25), r1))
            body = n.map(n.f('DIVIDE', rr, wide), 0., 1., 1., 0., 'SMOOTHSTEP'); f = n.noise(sd, size * 3.1, 5, .68); shred = n.map(f, n.f('SUBTRACT', n.f('MULTIPLY', u, tear + .10), .02), n.f('ADD', n.f('MULTIPLY', u, tear + .04), .22), 0., 1., 'SMOOTHSTEP'); d = n.f('MULTIPLY', n.f('MULTIPLY', body, shred), n.f('MULTIPLY', n.f('DIVIDE', dens * r0, wide), n.f('POWER', n.f('SUBTRACT', 1., u), .8))); n.L.new(n.node('VolumeScatter', n.mix(n.map(body, .10, .60), (1., .66, .36), tint), d, .35), n.o.inputs['Volume']); [n.L.remove(e) for e in list(n.o.inputs[0].links)]
            m = curl * 1.3 + r1; wx, wy = H * .42 * s.WIND[0], H * .42 * s.WIND[1]; A, B = (x - m, y - m, z0), (x + wx + m, y + wy + m, z0 + H); o = flat_mesh('smoke_%d' % k, [(i, j, l) for i in (A[0], B[0]) for j in (A[1], B[1]) for l in (A[2], B[2])], ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), n.m, smooth=False); o.visible_shadow = False
        s.to(0)
    def to(s, f):
        for d, v in s.t: d.inputs[2].default_value = v * f / 24; d.inputs[0].default_value = .22 * v * f / 24
