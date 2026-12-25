"""The trees of India: every one grown as a real skeleton (trunk, limbs, twigs), then covered with leaves. See kit.py for how to run.

    python3 tools/blender/trees.py <outdir> teak_1        one finished picture; the names are at the end of this file
    python3 tools/blender/stages.py <outdir> teak_1       how it is felled
    python3 tools/blender/trees.py <outdir> install       freshens the leaves of all pictures in <outdir> and copies them into the game
Heights, crowns, bark and roots follow the living trees; what each was worked out from stands in docs/trees.md.

A crown is a set of leaf masses. grow() sends branches from the trunk towards points scattered in them (space colonisation), so limbs fork
where a real tree would fork, and the sky shows between the masses. Thickness: a branch is as thick as all that grows from it needs.
Nothing red, no thread, no lamp and no sign is ever put on a tree.
"""
from kit import *
import scenery as sc
from scenery import shade, bark, LEAVES, FRUIT, SUN, EYE, UP, fronds
from mathutils import noise as pn
import kit
from PIL import ImageFilter
_sprite = kit.sprite


def clean(rgb, s, sh, pal):
    """The sky leaves single dark specks in the shadow of a wide crown: they go."""
    a = np.clip(sh * 100, 0, 255).astype(np.uint8); a = np.asarray(Image.fromarray(a).filter(ImageFilter.MedianFilter(5))) / 100.; return _sprite(rgb, s, np.where(a > .17, .6, 0), pal)      # one clean edge


kit.sprite = clean
NP = np.array; U = rnd.uniform
SUNN, EYEN = NP(SUN), NP(EYE); SUNN = SUNN / np.linalg.norm(SUNN); EYEN = EYEN / np.linalg.norm(EYEN)


def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)
def at(deg, q, z=0.): return NP([q * math.cos(R(deg)), q * math.sin(R(deg)), z])
# directions on the screen: 45 is right, 225 left, 315 (-45) towards the viewer, 135 away


# ------------------------------------------------------------------ crown and skeleton
def masses(n, z0, z1, wide, r, profile, lean=(0, 0), flat=.75, vary=.3, gap=1.0, hole=None, at0=(0, 0), fill=.35, clump=.62):
    """n leaf masses in a crown from z0 to z1. profile(t): how wide it is at height t (0 to 1); hole=(degrees, width): a side the storm took."""
    out = []; tries = 0
    while len(out) < n and tries < 6000:
        tries += 1; t = rnd.random(); w = profile(t) * wide
        a = U(0, 6.283); q = w * (math.sqrt(rnd.random()) if rnd.random() < fill else U(.78, 1.0)); rr = r * U(1 - vary, 1 + vary) * (1.05 - .25 * t)
        if hole and abs((math.degrees(a) - hole[0] + 180) % 360 - 180) < hole[1] and q > .3 * wide: continue
        p = NP([q * math.cos(a) + lean[0] * t + at0[0], q * math.sin(a) + lean[1] * t + at0[1], z0 + (z1 - z0) * t]); need = gap * clump * (1 - tries / 9000)
        if any(np.linalg.norm((p - o[0]) * (1, 1, 1.25)) < need * (rr + o[1]) for o in out): continue
        out.append((p, rr, flat * U(.88, 1.12)))
    return out


dome = lambda t: math.sqrt(max(0, 1 - (max(0, t - .25) / .78) ** 2)) * min(1, .72 + t)
egg = lambda t: math.sin(math.pi * min(1, .16 + t * .82)) ** .75
cone = lambda t: 1.02 - .92 * t
table = lambda t: .45 + .55 * min(1, t * 1.6)


def grow(trunks, lobes, step=.11, kill=.20, per=62, stiff=.55, lift=.10, wander=.16, first=None, rounds=130):
    """Nodes and their parents. trunks: point lists, the first of them from the ground; lobes: the leaf masses the branches grow into."""
    P, par = [], []
    for k, t in enumerate(trunks):
        q = spline(t, 6); base = -1
        if k: base = min(range(len(P)), key=lambda i: np.linalg.norm(P[i] - q[0]))
        length = np.linalg.norm(np.diff(q, axis=0), axis=1).sum(); m = max(3, int(length / step)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); T = np.linspace(0, s[-1], m + 1)
        Q = np.stack([np.interp(T, s, q[:, c]) for c in range(3)], 1)
        for p in Q[1 if k else 0:]: P.append(p); par.append(base); base = len(P) - 1
    n0 = len(P); A = []
    for c, r, f in lobes:
        for _ in range(max(6, int(per * (r / .4) ** 2))): d = unit(NP([rnd.gauss(0, 1) for _ in range(3)])); A.append(c + d * r * U(.15, 1) ** .45 * (1, 1, f))
    A = NP(A); P = NP(P); par = list(par); dirs = np.zeros_like(P); dirs[1:] = P[1:] - P[NP(par[1:])]; dirs = unit(dirs)
    low = first if first is not None else P[:n0, 2].max() * .5; can = P[:, 2] >= low; near = np.full(len(A), 1e9); who = np.zeros(len(A), int)
    def look(i0):
        for i in range(i0, len(P)):
            if not can[i]: continue
            d = np.linalg.norm(A - P[i], axis=1); k = d < near; near[k] = d[k]; who[k] = i
    look(0); rs = np.random.RandomState(rnd.randrange(1 << 30)); tried = {}
    for _ in range(rounds):
        live = near > kill
        if not live.any(): break
        new = []; pw = []
        for i in np.unique(who[live]):
            k = live & (who == i); v = unit(A[k] - P[i]).mean(0); 
            if np.linalg.norm(v) < .12: v = unit(A[k][:1] - P[i])[0]
            d = unit(unit(v) + dirs[i] * stiff + NP([0, 0, lift]) + rs.normal(0, wander, 3)); p = P[i] + d * step; c = tried.get(i, 0)
            if c > 2: near[k] = 0; continue
            tried[i] = c + 1; new.append((p, d)); pw.append(i)
        if not new: break
        i0 = len(P); P = np.concatenate([P, NP([p for p, _ in new])]); dirs = np.concatenate([dirs, NP([d for _, d in new])]); par += [int(i) for i in pw]; can = np.concatenate([can, np.ones(len(new), bool)]); look(i0)
    return P, NP(par), n0


def thickness(P, par, r0, tip=.0075):
    n = len(P); kids = [[] for _ in range(n)]
    for i, p in enumerate(par):
        if p >= 0: kids[p].append(i)
    cnt = np.zeros(n)
    for i in range(n - 1, -1, -1): cnt[i] = 1 if not kids[i] else sum(cnt[k] for k in kids[i])
    e = max(1.5, math.log(max(cnt[0], 3)) / math.log(r0 / tip)); return tip * cnt ** (1 / e), kids


def skin(P, rad, m, seg=8, flare=None, flute=None, rough=0., cap=True):
    """The bark over a chain of points. flare=(how far, how high, lobes, sharpness): how the foot widens; flute=(lobes, depth, twist, up to where)."""
    n = len(P); D = unit(np.concatenate([P[1:2] - P[:1], P[2:] - P[:-2], P[-1:] - P[-2:-1]])) if n > 2 else unit(np.repeat(P[1:] - P[:1], 2, 0)); u = unit(np.cross(D[0], NP([.3, 1, .2]))); V = []; q1 = U(0, 6.28); q2 = U(0, 6.28); g = np.arange(seg) * 2 * math.pi / seg
    if flare: k = np.clip(1 - P[:, 2:] / .35, 0, 1); D = unit(D * (1 - k) + NP([0, 0, 1]) * k); u = unit(np.cross(D[0], NP([.3, 1, .2])))      # the foot stands level
    irregular = [U(.7, 1.3) for _ in range(12)]
    for i in range(n):
        u = unit(u - D[i] * (u @ D[i])); w = np.cross(D[i], u); r = np.full(seg, rad[i]); z = P[i, 2]
        if flute: r *= 1 + flute[1] * max(0, 1 - z / flute[3]) ** .6 * (np.abs(np.sin(g * flute[0] / 2 + q1 + z * flute[2])) ** .8 - .45)
        if flare:
            f = math.exp(-(max(0, z) / flare[1]) ** 1.15) * flare[0]; k = g * flare[2] / (2 * math.pi) + q2; own = NP([irregular[int(x) % flare[2] % 12] for x in k]); r *= 1 + f * own * (.16 + .84 * np.abs(np.cos(math.pi * k)) ** flare[3])
        if rough: r *= 1 + rough * NP([pn.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, z * 5 + q1))) for a in g])
        V.append(P[i] + np.outer(np.cos(g) * r, u) + np.outer(np.sin(g) * r, w))
    F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]
    if cap: F.append(tuple(range((n - 1) * seg, n * seg)))
    return np.concatenate(V), F, m


def join(parts, m):
    V, F, b = [], [], 0
    for v, f, _ in parts: V.append(v); F += [tuple(x + b for x in q) for q in f]; b += len(v)
    return mesh(np.concatenate(V), F, m)


def wood(P, par, n0, r0, m, tip=.0075, flare=(.8, .16, 6, 2), flute=None, rough=.10, taper=1., crook=.0):
    """Trunk, limbs and twigs as skin. Returns radius of every node and its children."""
    rad, kids = thickness(P, par, r0, tip); Q = P.copy()
    for _ in range(3):      # growth is jerky; wood is not
        S = Q.copy()
        for i in range(n0, len(P)):
            if kids[i]: k = max(kids[i], key=lambda c: rad[c]); S[i] = Q[i] * .5 + (Q[par[i]] + Q[k]) * .25
        Q = S
    if crook:
        for i in range(n0, len(P)): Q[i] += NP(pn.noise_vector(Vector(Q[i] * 3.1))) * crook * min(1, (i - n0) / 40)
    P[:] = Q; starts = [0]; twigs = []; seen = 0
    while starts:
        i = starts.pop(); ch = [par[i]] if par[i] >= 0 else []; j = i; own = i
        while True:
            ch.append(j)
            if not kids[j]: break
            k = max(kids[j], key=lambda c: rad[c] * (1.25 if c < n0 else 1)); starts += [c for c in kids[j] if c != k]; j = k
        r = rad[ch].copy()
        if par[i] >= 0: r[0] = min(r[0], r[1] * 1.25)
        r[1:-1] = (r[:-2] + r[1:-1] * 2 + r[2:]) / 4; r[-1] *= .6; C = P[ch]
        if i == 0:
            low = C[:, 2] < 1.0; k = max(2, low.sum()); T = np.linspace(0, 1, 26) ** 1.4 * (k - 1); X = np.arange(k); C = np.concatenate([np.stack([np.interp(T, X, C[:k, c]) for c in range(3)], 1), C[k:]]); r = np.concatenate([np.interp(T, X, r[:k]), r[k:]])
            v = skin(C, r, m, 48, flare, flute, rough); mesh(v[0], v[1], m)
        elif r.max() > .034: v = skin(C, r, m, 12, None, None, rough); mesh(v[0], v[1], m)
        else: twigs.append(skin(C, r, m, 5))
    if twigs: join(twigs, m)
    return rad, kids


# ------------------------------------------------------------------ leaves
def leaves(P, D, lobes, greens, L=.08, wide=.5, blades=6, n=3, droop=.35, spread=.09, tint=1., pin=False, heart=False, warm='#a8b83a', cool='#1f4a1c', dry=.02, dryc=('#b89a4a', '#9a7038'), young=0., youngc='#b5653c', up=0., shadow=.42, cover=1., reach=.24, fold=False):
    """n sprigs of blades at every twig P (pointing along D). Each leaf is lit as part of its mass and of the whole crown, and lies darker where another mass stands before the sun.
    cover: how thickly the outside of every mass is hung with sprigs; only where a twig is within reach, so holes stay holes.
    fold: large leaves, modelled as two halves along the midrib, one lighter than the other.
    pin: leaflets in two rows along a stalk; heart: drawn out to a point; up: how much the leaves stand upright."""
    rs = np.random.RandomState(rnd.randrange(1 << 30)); C = NP([l[0] for l in lobes]); Rr = NP([l[1] for l in lobes]); Fl = NP([l[2] for l in lobes]); S3 = np.stack([Rr, Rr, Rr * Fl], 1)
    X, Y = [], []
    for c, s in zip(C, S3):
        k = int(cover * 34 * (s[0] / L) ** 2 / blades * (max(wide, .2) / .5) ** -.5 * (2.2 if pin else 1)) + 6; d = unit(rs.normal(0, 1, (k, 3))); d = d[d[:, 2] > -.62]; a = np.arctan2(d[:, 1], d[:, 0]); q1, q2 = rs.uniform(0, 6.28, 2)
        q = c + d * s * (1 + .15 * np.sin(3 * a + q1 + 2 * d[:, 2]) + .11 * np.sin(5 * d[:, 2] + q2 + 2 * a) - .34 * rs.rand(len(d)) ** 2 + .22 * (rs.rand(len(d)) < .10))[:, None]; g = np.linalg.norm(q[:, None] - P[None], axis=2); i = g.argmin(1); ok = g.min(1) < reach * rs.uniform(.7, 1.15, len(q)); X.append(q[ok]); Y.append(unit(D[i[ok]] * .5 + d[ok]))
    P = np.repeat(P, n, 0); D = np.repeat(D, n, 0); P = np.concatenate([P + rs.normal(0, spread, P.shape) * (1, 1, .75), *X]); D = np.concatenate([D, *Y]); N = len(P)
    q = np.linalg.norm((P[:, None] - C[None]) / S3[None], axis=2); M = q.argmin(1); d = (P - C[M]) / S3[M]; near = np.minimum(1, q.min(1)); z0, z1 = P[:, 2].min(), P[:, 2].max(); mid = P.mean(0); mid[2] = z0 + (z1 - z0) * .42; ext = np.abs(P - mid)[:, :2].max()
    nr = unit(unit(d) * .62 + (P - mid) / ext * .6 + NP([0, 0, .14])); mass = rs.uniform(.84, 1.15, len(C))[M]; hue = rs.uniform(-1, 1, len(C))[M]; deep = np.clip(1 - near, 0, 1)
    occ = np.ones(N)
    for k in range(len(C)):       # what stands between this leaf and the sun
        v = C[k] - P; t = v @ SUNN; off = np.linalg.norm(v - np.outer(t, SUNN), axis=1) / Rr[k]; occ *= 1 - shadow * np.clip(1.15 - off, 0, 1) * np.clip(t / Rr[k] - .55, 0, 1) * (M != k)
    occ = np.maximum(occ, .5)
    lit = tint * mass * (.42 + .92 * np.maximum(0, .5 + .5 * nr @ SUNN) ** 1.7) * (1 - .40 * deep) * (.74 + .32 * (P[:, 2] - z0) / (z1 - z0)) * occ * rs.uniform(.88, 1.12, N); lit = .37 + .47 * lit      # the sun of the render adds its own light and dark
    T = NP([lin(g) for g in greens])[rs.randint(0, len(greens), N)]; w_, c_ = NP(lin(warm)), NP(lin(cool)); g = np.minimum(.45, np.maximum(0, hue) * .22 + np.maximum(0, lit - .80) * .4)[:, None]; T = T + (w_ - T) * g; g = np.minimum(.5, np.maximum(0, -hue) * .22 + np.maximum(0, .60 - lit) * .9)[:, None]; T = T + (c_ - T) * g
    g = (T @ NP([.3, .59, .11]))[:, None]; T = g + (T - g) * .86      # deepen() makes every colour stronger
    if young: k = (rs.rand(N) < young) & (near > .8); T[k] = lin(youngc)
    out = unit(D * .7 + unit(d) * .6 + rs.normal(0, .42, (N, 3)) + NP([0, 0, up])); t1 = unit(np.cross(out, rs.normal(0, 1, (N, 3)))); t2 = np.cross(out, t1); VV, NN, CC = [], [], []
    for k in range(blades):
        ln = L * rs.uniform(.72, 1.25, N)[:, None]
        if pin: s = 1 if k % 2 else -1; o = unit(out * .45 + t1 * s + rs.normal(0, .12, (N, 3)) - NP([0, 0, droop])); st = P + out * L * (.55 * (k // 2) - .3)
        else: b = 6.283 * k / blades + rs.uniform(-.45, .45, N)[:, None]; o = unit(out * rs.uniform(.15, .95, (N, 1)) + t1 * np.cos(b) + t2 * np.sin(b) - NP([0, 0, droop])); st = P + out * ln * rs.uniform(-.7, .5, (N, 1)) + o * ln * .1
        fc = nr * .7 + EYEN * .5 + SUNN * .7 + rs.uniform(-.55, .55, (N, 3)); sd = np.cross(o, fc); sd = unit(sd) * ln * wide * .5; h = .30 if heart else .46
        if fold:      # base, belly, shoulder, tip: one half to the left, one to the right, a little closed like a book
            up_ = unit(np.cross(sd, o)); up_ *= np.sign(up_ @ EYEN)[:, None]; bow = up_ * ln * .10; tip_ = st + o * ln * 1.08 - NP([0, 0, .16]) * ln; c = T.copy(); k_ = rs.rand(N) < dry; c[k_] = NP([lin(x) for x in dryc])[rs.randint(0, len(dryc), k_.sum())] * .62; c = c * (lit * rs.uniform(.84, 1.16, N))[:, None]
            for s_, g_ in ((1, 1.16), (-1, .84)):
                q = np.stack([st, st + o * ln * (.26 if heart else .40) + sd * s_ * 1.05 + bow, st + o * ln * (.62 if heart else .78) + sd * s_ * (.62 if heart else .80) + bow * .8, tip_ if s_ > 0 or not heart else tip_ + o * ln * .12], 1)
                if s_ < 0: q = q[:, ::-1]
                back = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]) @ EYEN < 0; q[back] = q[back][:, ::-1]; VV.append(q); NN.append(np.repeat(nr[:, None], 4, 1)); CC.append(np.repeat((c * g_)[:, None], 4, 1) * NP([.92, 1.04, 1.04, .98])[None, :, None])
            continue
        q = np.stack([st + o * ln * (.10 if heart else 0), st + o * ln * h + sd, st + o * ln * (1.28 if heart else 1), st + o * ln * h - sd], 1); back = np.cross(sd, o) @ EYEN < 0; q[back] = q[back][:, ::-1]
        c = T.copy()
        if dry: k_ = rs.rand(N) < dry; c[k_] = NP([lin(x) for x in dryc])[rs.randint(0, len(dryc), k_.sum())] * .62
        c = c * (lit * rs.uniform(.84, 1.16, N))[:, None]; VV.append(q); NN.append(np.repeat(nr[:, None], 4, 1)); CC.append(np.stack([c * .74, c, c * 1.16, c], 1))
    V, N_, C_ = (np.concatenate(x).reshape(-1, 3) for x in (VV, NN, CC)); keep = V.reshape(-1, 4, 3)[:, :, 2].min(1) > .02; keep = np.repeat(keep, 4); V, N_, C_ = V[keep], N_[keep], C_[keep]
    o = mesh(V, [(i, i + 1, i + 2, i + 3) for i in range(0, len(V), 4)], mat('#ffffff', .75, vcol=True), cols=C_); N_ = [tuple(x) for x in N_.tolist()]; o.data.normals_split_custom_set_from_vertices(N_); LEAVES[o.name] = N_; return o


def twigs(P, par, rad, lobes, thin=.013, near=1.12, n0=0, low=0.):
    """The ends of the branches that carry leaves: place and direction."""
    C = NP([l[0] for l in lobes]); S = NP([[l[1], l[1], l[1] * l[2]] for l in lobes]); i = np.arange(len(P)); q = np.linalg.norm((P[:, None] - C[None]) / S[None], axis=2).min(1); k = (rad < thin) & (q < near) & (i >= n0) & (P[:, 2] > low); return P[k], unit(P[k] - P[par[k]])


# ------------------------------------------------------------------ the foot of the tree
def grass(n, r0, r1, tones=('#6f8f3a', '#86a046', '#587a30', '#7a8a3c'), h=(.05, .13), front=.7, c=(0, 0)):
    """Loose tufts round the foot, most of them where the viewer sees them, so that the trunk stands in the ground and not on it."""
    ms = [mat(t, .85) for t in tones]
    for _ in range(n):
        a = R(-45 + rnd.gauss(0, 75)) if rnd.random() < front else U(0, 6.283); q = U(r0, r1); x, y = c[0] + q * math.cos(a), c[1] + q * math.sin(a)
        for _ in range(rnd.randint(3, 6)): rod((x + U(-.02, .02), y + U(-.02, .02), 0), (x + U(-.06, .06), y + U(-.06, .06), U(*h)), .009, rnd.choice(ms), r2=.002, seg=3)


def litter(n, reach, tones, s=.055, c=(0, 0), narrow=.5):
    """Dry leaves or flowers on the ground, thick near the trunk and thinner away from it."""
    V, F, C = [], [], []; T = [lin(t) for t in tones]
    for _ in range(n):
        a, q = U(0, 6.283), reach * abs(rnd.gauss(0, .5)); x, y = c[0] + q * math.cos(a), c[1] + q * math.sin(a); b = U(0, 6.283); l = s * U(.6, 1.2); u = NP([math.cos(b), math.sin(b), U(-.1, .25)]) * l * .5; w = NP([-math.sin(b), math.cos(b), U(-.2, .2)]) * l * .5 * narrow; p = NP([x, y, .016 + U(0, .01)]); i = len(V)
        V += [p - u, p + w, p + u, p - w]; F.append((i, i + 1, i + 2, i + 3)); t = shade(rnd.choice(T), U(.75, 1.15)); C += [t] * 4
    mesh(V, F, mat('#ffffff', .9, vcol=True), cols=C, smooth=False)


def snakes(m, n, r, reach, thick=.05, a0=None, sink=.55):
    """Roots that run over the soil, half sunk in it, wind and fork."""
    a0 = U(0, 6.28) if a0 is None else a0; parts = []
    for k in range(n):
        a = a0 + 6.283 * k / n + U(-.35, .35); q = reach * U(.55, 1.2); pts = []; x = NP([math.cos(a), math.sin(a)]) * r * .5; m_ = 9
        for i in range(m_ + 1):
            t = i / m_; pts.append((x[0], x[1], thick * (1 - t) ** .8 * (1.5 if i == 0 else 1 - sink) - thick * .75 * t)); a += U(-.38, .38); x = x + NP([math.cos(a), math.sin(a)]) * q / m_
            if i == 4: fork = (x.copy(), a + U(.5, .9) * rnd.choice((-1, 1)))
        parts.append(skin(NP(pts), NP([thick * (1.25 - 1.05 * i / m_) for i in range(m_ + 1)]), m, 8, rough=.15)); x, a = fork
        pts = [(*(x + NP([math.cos(a + U(-.2, .2)), math.sin(a + U(-.2, .2))]) * q * .11 * i), thick * .3 * (1 - i / 4) - .012 * i) for i in range(5)]; parts.append(skin(NP(pts), NP([thick * .6 * (1 - .8 * i / 4) for i in range(5)]), m, 6))
    join(parts, m)


def mound(r, m, h=.05):
    """A little raised earth."""
    ball(r, m, None, (0, 0, -.01), (1, 1, h / r), seg=24)


# ------------------------------------------------------------------ the kinds
def branching(trunk, lobes, r0, m, look, flare=(.8, .16, 6, 2), flute=None, more=(), tip=.0075, thin=.013, rough=.10, crook=0., near=1.12, bare=1., **g):
    P, par, n0 = grow([trunk, *more], lobes, **g); rad, kids = wood(P, par, n0, r0, m, tip, flare, flute, rough, crook=crook); p, d = twigs(P, par, rad, lobes, thin, near, n0)
    if bare < 1: k = NP([rnd.random() < bare for _ in p]); p, d = p[k], d[k]
    leaves(p, d, lobes, **look); return P, par, rad, kids, n0


def sal(h=4.9, seed_lean=(0, 0), n=22, wide=.94, z0=.53, hole=None, r0=.100, young=False):
    """Shorea robusta: a clean straight bole, a crown of storeys that starts high, large shining oval leaves; dead leaves lie thick below."""
    m = bark('#7a6857', .55); lx, ly = seed_lean; t = [(0, 0, -.03), (.03, -.02, h * .2), (lx * .3 - .03, ly * .3 + .02, h * .45), (lx * .7 + .03, ly * .7, h * .7), (lx, ly, h * .90)]
    lb = masses(n, h * z0, h * .97, wide, .32 if not young else .26, lambda t: (.50 + .62 * math.sin(math.pi * min(1, .1 + t * .95))) * (1 if t < .75 else 1 - (t - .75) * 1.6), lean=(lx * .6, ly * .6), flat=.62, vary=.32, gap=.92, hole=hole, at0=(lx * .4, ly * .4), fill=.2); lb.append((NP([lx, ly, h * .95]), .26, .9))
    branching(t, lb, r0, m, dict(greens=['#587f2c', '#638532', '#4b7228', '#70913c'], L=.074, wide=.60, blades=4, n=2, fold=True, cover=1.25, droop=.5, spread=.085, warm='#a3ac4c', cool='#1f4420', dry=.025, young=.02, youngc='#a8603a'), flare=(.55, .20, 5, 2), first=h * z0 * .85, lift=.0, stiff=.45, step=.10, kill=.18)
    litter(90, .85, ('#8a5a30', '#a0703c', '#6f4a2a', '#b08848'), .07); grass(12, .16, .42)


def teak(h=4.0, wide=.95, n=15, seed_=0, r0=.125, fork=True):
    """Tectona grandis: pale fluted bole with shallow grooves, few thick upright limbs, very large rough leaves, pale flower heads over the crown."""
    m = bark('#a0917a', .45); t = [(0, 0, -.03), (-.03, .02, .8), (.02, 0, h * .42), (.05, -.03, h * .62)]
    more = [[(.02, 0, h * .45), (-.18, .02, h * .58), (-.30, -.05, h * .78)]] if fork else [[(.05, -.03, h * .6), (.05, 0, h * .85)]]
    lb = masses(n, h * .50, h * .95, wide, .36, egg, flat=.70, vary=.28, gap=.95, fill=.25)
    P, *_ = branching(t, lb, r0, m, dict(greens=['#6d8c3a', '#7d9a44', '#5c7b32', '#8aa552'], L=.120, wide=.70, blades=4, n=2, fold=True, cover=1.5, droop=.80, spread=.10, warm='#bdb862', cool='#2c5228', dry=.04, dryc=('#a8854a', '#8a6236'), shadow=.5), flare=(.7, .22, 7, 1.6), flute=(9, .22, .5, 1.9), more=more, first=h * .40, step=.12, kill=.24, per=40, lift=.12)
    plume(lb, ('#d9d3b4', '#c9c49c', '#e6e0c6'), 24, .10)
    litter(26, .9, ('#a07c48', '#8a6236', '#b8965c', '#6f5030'), .10, narrow=.75); grass(14, .16, .45)


def plume(lb, tones, n, size, per=34):
    """Loose heads of tiny flowers standing on top of the crown."""
    ms = [mat(t, .8) for t in tones]; top = sorted(lb, key=lambda l: -(l[0][2] + l[1] * l[2]))[:max(4, len(lb) * 2 // 3)]
    V, F, C = [], [], []; T = [lin(t) for t in tones]
    for _ in range(n):
        c, r, f = rnd.choice(top); a = U(0, 6.283); s = U(.1, .75); p = c + NP([math.cos(a) * s, math.sin(a) * s, math.sqrt(1 - s * s) * f * 1.12]) * r; p[2] += size * .5
        for _ in range(per):
            q = p + NP([rnd.gauss(0, size * .42), rnd.gauss(0, size * .42), rnd.gauss(0, size * .45)]); w = .011; i = len(V); V += [q + NP([w, w, 0]), q + NP([0, 0, w * 1.5]), q - NP([w, w, 0]), q - NP([0, 0, w * 1.5])]; F.append((i, i + 1, i + 2, i + 3)); C += [shade(rnd.choice(T), U(.8, 1.15))] * 4
    o = mesh(V, F, mat('#ffffff', .8, vcol=True), cols=C, smooth=False); LEAVES[o.name] = None


def babul(h=2.5, wide=1.25, n=17, lean=.35, r0=.105, side=225):
    """Vachellia nilotica: short black cracked trunk that leans and forks low, a wide flat crown of feathery grey-green, long white thorns, yellow flower balls."""
    m = bark('#4a3c31', .6); e = at(side, lean); f = at(side + 170, .55)
    t = [(0, 0, -.03), (e[0] * .3, e[1] * .3, .30), (e[0] * .9, e[1] * .9, .75), (e[0] * 1.5, e[1] * 1.5, h * .62)]; more = [[(e[0] * .4, e[1] * .4, .42), (f[0] * .4, f[1] * .4, .85), (f[0], f[1], h * .66)]]
    lb = masses(n, h * .60, h * .94, wide, .30, table, flat=.42, vary=.3, gap=1.0, fill=.45, at0=(e[0] * .6, e[1] * .6))
    P, par, rad, kids, n0 = branching(t, lb, r0, m, dict(greens=['#7f8f48', '#909c52', '#6e7f3e', '#a0a65c'], L=.052, wide=.24, blades=10, n=3, droop=.05, spread=.075, pin=True, warm='#c4b868', cool='#43542c', dry=.01, shadow=.35), flare=(.5, .12, 5, 2), more=more, first=.55, lift=.05, stiff=.3, wander=.30, crook=.05, step=.10, kill=.17, rough=.22)
    bloom(lb, ('#e6b820', '#f0cc3a'), 3, .019); k = [i for i in range(n0, len(P)) if .010 < rad[i] < .03]; th = mat('#d8d0bc', .6)
    for i in rnd.sample(k, min(60, len(k))): d = NP([U(-1, 1), U(-1, 1), U(-.3, .8)]); rod(P[i], P[i] + unit(d) * .075, .005, th, r2=.001, seg=3)
    litter(18, .6, ('#6a5636', '#8a7448'), .05); grass(8, .14, .40, ('#a89a58', '#8f8a48', '#b8a868'))


def bloom(lb, tones, per, r, face=80, low=-.3, out=1.04, long=1.):
    """Flowers or small fruit on the outside of the masses, on the side one sees."""
    ms = [mat(t, .6) for t in tones]
    for c, q, f in lb:
        for _ in range(per):
            a = R(-45 + U(-face, face)); h = U(low, .95); s = math.sqrt(1 - h * h); o = ball(r * U(.85, 1.15), rnd.choice(ms), None, tuple(c + NP([math.cos(a) * s, math.sin(a) * s, h * f]) * q * out), (1, 1, long), seg=6); FRUIT.append(o.name)


def semal(h=4.9, wide=1.25, flower=True, r0=.145, tiers=4, n=3):
    """Bombax ceiba: a tall pale column on plank buttresses, thorny when young, limbs in level whorls; in spring leafless and full of big red cups."""
    m = bark('#a59c8e', .35); top = h * .93; t = [(0, 0, -.03), (.02, .01, h * .3), (-.03, 0, h * .6), (.02, .02, top)]; more = []; lb = [(NP([.02, .02, top]), .30, .8)]; a = U(0, 360)
    for k in range(tiers):
        z = h * (.44 + .44 * k / tiers); q = wide * (1.08 - .66 * k / tiers); a += 37
        for j in range(4 if k < tiers - 1 else 3):
            b = a + j * (90 if k < tiers - 1 else 120) + U(-16, 16); w = q * U(.72, 1.1); e = at(b, w, z + U(.18, .42)); more.append([(0, 0, z), tuple(at(b, w * .5, z + U(.0, .10))), tuple(e)])
            for i in range(n): lb.append((e + NP([U(-.26, .26), U(-.26, .26), U(-.02, .24)]) - at(b, U(0, .45) * w), .27 * U(.8, 1.2), .6))
    look = dict(greens=['#6f8f3c', '#7f9d48', '#5f7f34'], L=.088, wide=.36, blades=6, n=1 if flower else 3, cover=0. if flower else 1., droop=.6, spread=.08, warm='#b4b45a', cool='#2f5228')
    P, par, rad, kids, n0 = branching(t, lb, r0, m, look, flare=(2.3, .30, 6, 3.4), more=more, first=h * .40, lift=.18, stiff=.4, step=.10, kill=.13, per=95, bare=.02 if flower else 1., tip=.008, thin=.014)
    if flower:
        T = NP([lin(c) for c in ('#c22e1c', '#d4442c')]); V, F, C = [], [], []; ends = [i for i in range(n0, len(P)) if not kids[i]]; rnd.shuffle(ends); k = []
        for i in ends[:int(len(ends) * .55)]:       # in bunches at the ends of some twigs; the others are bare
            for _ in range(rnd.randint(2, 4)): k.append((P[i] + NP([rnd.gauss(0, .035) for _ in range(3)]), unit(P[i] - P[par[i]])))
        for q, dd in k:          # a cup of five thick petals round a tuft of stamens
            ax = unit(dd * .5 + NP([U(-.5, .5), U(-.5, .5), .7])); u = unit(np.cross(ax, NP([.3, .8, .1]))); w = np.cross(ax, u); s = U(.052, .072); tn = T[rnd.randrange(2)] * U(.85, 1.15) * (.72 + .4 * max(0, unit(q - NP([0, 0, h * .6])) @ SUNN))
            for g in range(5):
                b = 1.2566 * g; o = u * math.cos(b) + w * math.sin(b); x = np.cross(ax, o); j = len(V); V += [q, q + (o * .7 + ax * .5 + x * .62) * s, q + (o * 1.15 + ax * .8) * s, q + (o * .7 + ax * .5 - x * .62) * s]; F.append((j, j + 1, j + 2, j + 3)); C += [tn * .6, tn, tn * 1.25, tn]
        o = mesh(V, F, mat('#ffffff', .55, vcol=True), cols=[tuple(c) for c in C], smooth=False); LEAVES[o.name] = None
        litter(46, .95, ('#c03a22', '#a82c1a', '#d0563a'), .085, narrow=.8)
    th = mat('#8d8475', .8)
    for _ in range(46): z = U(.5, h * .45); a = R(-45 + U(-85, 85)); r = r0 * .93; rod((r * .9 * math.cos(a), r * .9 * math.sin(a), z), ((r + .04) * math.cos(a), (r + .04) * math.sin(a), z + .012), .018, th, r2=.002, seg=5)
    grass(16, .30, .60)


def coconut(h=4.1, lean=1.15, side=225, nuts=11, r0=.12):
    """Cocos nucifera at the shore: a boss of roots, a grey ringed stem that bends out and rises again, long hanging feathers."""
    e = at(side, lean); q = spline([(0, 0, -.02), tuple(e * .20 + NP([0, 0, h * .14])), tuple(e * .58 + NP([0, 0, h * .42])), tuple(e * .90 + NP([0, 0, h * .74])), tuple(e + NP([0, 0, h]))], 12); m = mat('#94866f', .95, noise=.35, scale=14, bump=.6, grain=(1, 1, 3)); d = mat('#6a5e4e', .95); n = len(q)
    r = [r0 * (.60 + .40 * math.exp(-i / n * 7) + .55 * math.exp(-i / n * 32)) + .003 * (i % 2) for i in range(n)]; tube([tuple(p) for p in q], r, m, seg=16)
    for i in range(3, n - 1, 1): D_ = Vector(q[min(i + 1, n - 1)] - q[i - 1]).normalized(); a_ = D_.orthogonal().normalized(); b_ = D_.cross(a_); tube([tuple(Vector(q[i]) + (a_ * math.cos(g) + b_ * math.sin(g)) * r[i] * 1.03) for g in (.5236 * j for j in range(12))], .0055, d, closed=True, seg=4)
    rt = mat('#86694c', .95, noise=.3)
    for k in range(46): a = U(0, 6.283); w = r0 * U(1.4, 2.3); rod((r0 * 1.05 * math.cos(a), r0 * 1.05 * math.sin(a), U(.06, .15)), (w * math.cos(a + U(-.2, .2)), w * math.sin(a + U(-.2, .2)), -.01), .013, rt, r2=.008, seg=5)
    top = Vector(e) + UP * (h + .02); fans = [(k * 2.39996, g + U(-5, 5)) for k, g in enumerate((86, 76, 72, 64, 58, 52, 46, 40, 35, 30, 25, 20, 15, 9, 4, -2, -8, -14, -20, -24, -50, -62))]
    fronds(top, fans, 1.42, .34, ('#5f8436', '#6d9240', '#50762e', '#7e9c4a'), ('#b8964e', '#a4803e'), sag=.66, n=34, wide=.018, vee=-.05, stalk='#a3a250')
    nut = [mat(c, .45) for c in ('#8a9a3a', '#b08c38', '#7a8c34')]
    for k in range(nuts): a = k * .62; ball(.075, nut[k % 3], None, top + Vector((.16 * math.cos(a), .16 * math.sin(a), -.10 - .10 * (k % 2))), (1, 1, 1.2), seg=10)
    grass(9, .22, .45, ('#8f9a4a', '#a8a458', '#76883c'))


def banyan(h=3.7, wide=2.3, n=40, pillars=13, r0=.36, strings=70, z0=.50, hole=None):
    """Ficus benghalensis, very old: a low hall of leaves carried by its own pillars. The first trunk is a bundle of grown-together roots."""
    m = bark('#8d7a5c', .5); hang = bark('#a08c66', .38); t = [(0, 0, -.03), (.03, -.02, .5), (-.02, .02, 1.05), (.02, 0, 1.55)]; more = []; a0 = U(0, 360); k_ = 7
    for k in range(k_): b = a0 + k * 360 / k_ + U(-15, 15); q = wide * U(.55, .85); more.append([(.02 * k - .06, 0, 1.0 + .06 * k), tuple(at(b, q * .32, 1.42 + U(-.05, .15))), tuple(at(b, q * .7, 1.62 + U(-.1, .2))), tuple(at(b + U(-14, 14), q, 1.80 + U(-.1, .3)))])
    lb = masses(n, h * z0, h * .93, wide, .46, lambda t: math.sqrt(max(0, 1 - t * t * .86)), flat=.60, vary=.32, gap=.95, hole=hole, fill=.45)
    P, par, rad, kids, n0 = branching(t, lb, r0, m, dict(greens=['#4e7a2a', '#59862e', '#416c26', '#68923a'], L=.084, wide=.62, blades=4, n=2, fold=True, cover=1.2, droop=.4, spread=.10, tint=.98, warm='#8ea642', cool='#173c1c', dry=.012, dryc=('#c0a83c', '#a89030'), shadow=.5), flare=(.9, .24, 9, 1.5), flute=(11, .42, .9, 2.4), more=more, first=1.0, lift=.05, step=.12, kill=.24, per=44, stiff=.5, rough=.12)
    from_ = [i for i in range(len(P)) if .030 < rad[i] < .17 and 1.25 < P[i, 2] < 2.6 and .55 < np.linalg.norm(P[i, :2]) < wide * .9]; used = []; rnd.shuffle(from_)
    for i in sorted(from_, key=lambda i: -rad[i] * U(.6, 1.4)):
        if len(used) >= pillars: break
        x, y, z = P[i]
        if any(math.hypot(x - u, y - v) < .42 for u, v in used) or math.hypot(x, y) < .62: continue
        used.append((x, y)); w = U(.05, .115) * (1 if len(used) % 3 else .6); bend = U(-.10, .10); pts = NP([(x, y, z), (x + bend, y + bend * .4, z * .68), (x - bend * .5, y + bend, z * .32), (x, y, -.02)]); q = spline(pts, 7); r = NP([w * (.62 + .38 * (j / 21) ** 2) for j in range(len(q))])
        v = skin(q[::-1], r[::-1], hang, 18, (.75, .10, 5, 1.8), (5, .35, 1.4, 3.), .12); mesh(v[0], v[1], hang)
        for _ in range(rnd.randint(1, 3)): g = U(0, 6.28); s = w * 1.15; rod((x + math.cos(g) * .10, y + math.sin(g) * .10, z - .05), (x + math.cos(g) * s, y + math.sin(g) * s, U(0, .4)), .014, hang, r2=.018, seg=5)
        grass(3, w * 1.3, w * 1.3 + .12, c=(x, y))
    free = [i for i in range(n0, len(P)) if .012 < rad[i] < .08 and P[i, 2] < 2.5]; parts = []
    for i in rnd.sample(free, min(strings, len(free))): x, y, z = P[i]; e = max(.35, z - U(.3, 1.2)); parts.append(skin(NP([(x, y, z), (x + U(-.03, .03), y + U(-.03, .03), (z + e) / 2), (x + U(-.04, .04), y, e)]), NP([.011, .009, .004]), hang, 4))
    join(parts, hang); bloom(lb[:n // 2], ('#b8442a', '#c4603a'), 4, .020, low=-.6)
    snakes(m, 7, r0, .45 + wide * .30, .055); litter(70, 1.5, ('#a89a48', '#8f7a38', '#b8a050', '#7a6434'), .075); grass(20, .45, .85)


def bole(h, lean=(0, 0), bend=.04, top=.6, z=0.):
    """The line of a trunk: never quite straight."""
    x, y = lean; q = [(0, 0, -.03 + z)]
    for t, k in ((.12, .2), (.3, .6), (.5, 1), (.75, 1), (1., 1)): q.append((x * t ** 1.4 + U(-bend, bend) * k, y * t ** 1.4 + U(-bend, bend) * k, z + h * top * t))
    return q


def forks(n, z, reach, rise, a0=None, w=(.8, 1.15), foot=(0, 0), mid=.42):
    """Main limbs from one height, each of another strength and direction."""
    a0 = U(0, 360) if a0 is None else a0; out = []
    for k in range(n): b = a0 + 360 * k / n + U(-24, 24); q = reach * U(*w); r = rise * U(.7, 1.25); f = NP([*foot, 0]); out.append([(foot[0], foot[1], z + U(-.08, .12)), tuple(at(b + U(-12, 12), q * .45, z + r * mid) + f), tuple(at(b, q, z + r) + f)])
    return out


def peepal(h=3.9, wide=1.45, n=24, seat=False, r0=.20, lean=(0, 0), hole=None, limbs=5):
    """Ficus religiosa: pale trunk, fluted as if several had grown into one, wide open crown, heart leaves with a drawn-out tip that hang and flutter."""
    m = bark('#a89c88', .38); z = .16 if seat else 0.
    if seat: sc.plinth(.62, .20)
    lb = masses(n, h * .47, h * .95, wide, .40, dome, lean=lean, flat=.72, vary=.34, gap=1.02, hole=hole, fill=.3)
    branching(bole(h, lean, .05, .55, z), lb, r0, m, dict(greens=['#66893a', '#749642', '#557632', '#84a24c'], L=.100, wide=.86, blades=4, n=2, fold=True, heart=True, droop=.9, cover=1.25, spread=.09, warm='#b0b65c', cool='#28502c', young=.025, youngc='#b5704a', dry=.01), flare=(.65, .22, 7, 1.5), flute=(8, .34, .7, 2.2), more=forks(limbs, h * .30, wide * .7, h * .28, foot=(lean[0] * .3, lean[1] * .3)), first=h * .32, step=.12, kill=.21, per=56)
    if not seat: snakes(m, 3, r0, .55, .034); grass(18, .28, .58); litter(26, .9, ('#b09a48', '#8f7a3a', '#c0a850'), .09, narrow=.8)


def mango(h=3.0, wide=1.25, n=22, fruit=True, r0=.17, lean=(0, 0), hole=None, base=.41, limbs=5):
    """Mangifera indica: short dark bole, heavy limbs from low down, a close dark dome of long leaves hanging in rosettes; fruit on long stalks."""
    m = bark('#5f5043', .5); lb = masses(n, h * base, h * .92, wide, .40, dome, lean=lean, flat=.82, vary=.25, gap=.88, hole=hole, fill=.2)
    branching(bole(h, lean, .04, .42), lb, r0, m, dict(greens=['#3f7a30', '#4a8634', '#346c2c', '#5a963c'], L=.110, wide=.26, blades=9, n=2, droop=.8, cover=1.0, spread=.08, warm='#93aa42', cool='#123820', young=.02, youngc='#a8764a', dry=.008), flare=(.75, .17, 6, 1.8), more=forks(limbs, h * .20, wide * .7, h * .30), first=h * .24, step=.12, kill=.22, per=50)
    if fruit: fruits([l for l in lb if l[0][1] - l[0][0] < .3], ('#e8a02c', '#dc8428', '#c9b03a', '#a9b04a'), .047, 4, 1.25)
    litter(34, .9, ('#8a6a38', '#a5824a', '#6f5230'), .10, narrow=.3); grass(12, .22, .55)


def fruits(lb, tones, r, n, long=1.2, low=-.75, high=.3):
    """Fruit hanging on stalks below the outer leaves, on the side one sees."""
    ms = [mat(c, .4) for c in tones]; st = mat('#7a7a3c', .9)
    for c, q, f in lb:
        for _ in range(n):
            a = R(-45 + U(-80, 80)); h = U(low, high); w = math.sqrt(1 - h * h); p = c + NP([math.cos(a) * w, math.sin(a) * w, h * f]) * q * 1.04; d = U(.03, .10); rod(tuple(p), tuple(p - NP([0, 0, d])), .006, st, seg=3); FRUIT.append(ball(r * U(.85, 1.15), rnd.choice(ms), None, tuple(p - NP([0, 0, d + r])), (1, 1, long), seg=8).name)


def neem(h=3.7, wide=1.15, n=24, r0=.135, lean=(0, 0), hole=None, low=.42):
    """Azadirachta indica: dark furrowed bole, a round airy crown of sickle leaflets in rows, fresh green, light falling through it."""
    m = bark('#5d5146', .6); lb = masses(n, h * low, h * .94, wide, .34, egg, lean=lean, flat=.80, vary=.32, gap=1.05, hole=hole, fill=.25)
    branching(bole(h, lean, .06, .5), lb, r0, m, dict(greens=['#5d8a3a', '#6d9a44', '#4d7a34', '#80a84e'], L=.074, wide=.30, blades=10, n=2, pin=True, droop=.45, cover=.62, spread=.09, warm='#aab85a', cool='#24502c', dry=.012, young=.012, youngc='#b87a50', shadow=.36), flare=(.5, .15, 6, 2), more=forks(4, h * .30, wide * .6, h * .30, foot=(lean[0] * .3, lean[1] * .3)), first=h * .30, step=.11, kill=.19, rough=.16, lift=.14)
    litter(40, .9, ('#b8a850', '#9a8a40', '#c4b464'), .045, narrow=.35); grass(10, .18, .45)


def tamarind(h=3.8, wide=1.60, n=34, r0=.24, lean=(0, 0), hole=None):
    """Tamarindus indica: a giant of roadsides; massive short bole, crown like a cloud down to a man's height above the ground, tiny leaflets, brown pods."""
    m = bark('#6a5a4c', .55); lb = masses(n, h * .37, h * .94, wide, .40, dome, lean=lean, flat=.74, vary=.30, gap=.90, hole=hole, fill=.22)
    branching(bole(h, lean, .06, .42), lb, r0, m, dict(greens=['#56783a', '#648644', '#48692f', '#73944e'], L=.055, wide=.36, blades=12, n=2, pin=True, droop=.25, cover=.42, spread=.09, warm='#a0aa58', cool='#1f4526', dry=.006), flare=(.85, .22, 8, 1.6), flute=(7, .18, .4, 1.2), more=forks(6, h * .22, wide * .72, h * .32), first=h * .26, step=.12, kill=.20, per=56, rough=.18)
    fruits([l for l in lb if l[0][1] - l[0][0] < .4], ('#8a5f3a', '#75492a', '#9a7048'), .024, 5, 3.0, -.8, .4); snakes(m, 4, r0, .62, .045); grass(24, .32, .65); litter(40, 1.0, ('#8a7440', '#a08a50'), .035)


def jackfruit(h=3.2, wide=.92, n=19, r0=.15, count=8, lean=(0, 0), hole=None):
    """Artocarpus heterophyllus: straight stem, close dark crown of stiff glossy leaves; the great warty fruits sit on the trunk and the thick limbs."""
    m = bark('#7d6b58', .45); lb = masses(n, h * .50, h * .95, wide, .32, egg, lean=lean, flat=.86, vary=.25, gap=.88, hole=hole, fill=.2)
    P, par, rad, kids, n0 = branching(bole(h, lean, .03, .66), lb, r0, m, dict(greens=['#2f6a2c', '#3a7832', '#275c28', '#4a883a'], L=.098, wide=.58, blades=5, n=2, fold=True, droop=.4, cover=1.4, spread=.08, warm='#86a03e', cool='#0f331c', dry=.02, dryc=('#d09030', '#b87428')), flare=(.55, .16, 5, 2), more=forks(4, h * .36, wide * .6, h * .28), first=h * .36, step=.11, kill=.20)
    jm = [mat(c, .75, noise=.5, scale=46, bump=1.) for c in ('#93a03c', '#a8a644', '#7f9038')]; st = mat('#6f6a34', .9)
    for k in range(count):
        z = h * U(.15, .52); a = R(-45 + U(-80, 80)); i = min(range(n0), key=lambda i: abs(P[i, 2] - z)); s = U(.070, .115); o = r0 * .85 + s * .8; p = P[i] + NP([math.cos(a) * o, math.sin(a) * o, -s * .9]); rod(tuple(P[i] + NP([0, 0, .06])), tuple(p + NP([0, 0, s * 1.2])), .016, st, seg=5); FRUIT.append(ball(s, rnd.choice(jm), None, tuple(p), (1, 1, 1.45), seg=14).name)
    grass(12, .20, .48); litter(24, .8, ('#c08a34', '#8a6030', '#a87838'), .10, narrow=.6)


def jamun(h=3.9, wide=1.05, n=24, r0=.15, lean=(0, 0), hole=None):
    """Syzygium cumini: pale grey bole that soon divides, tall close crown of smooth leaves drooping on thin twigs, purple-black berries."""
    m = bark('#a39888', .30); lb = masses(n, h * .38, h * .95, wide, .35, egg, lean=lean, flat=.92, vary=.30, gap=.92, hole=hole, fill=.2)
    branching(bole(h, lean, .07, .40), lb, r0, m, dict(greens=['#47782f', '#558838', '#3b6a2a', '#669842'], L=.088, wide=.40, blades=6, n=2, fold=True, droop=.95, cover=1.05, spread=.08, warm='#9cb04c', cool='#183f22', young=.02, youngc='#a86848'), flare=(.6, .18, 6, 1.7), more=forks(4, h * .24, wide * .55, h * .40), first=h * .30, step=.11, kill=.19, lift=.2)
    fruits([l for l in lb if l[0][1] - l[0][0] < .3], ('#2c1c34', '#3a2444', '#4a2a48'), .022, 7, 1.3, -.8, .3); litter(26, .7, ('#3a2440', '#8a7038', '#6f5a30'), .04); grass(16, .20, .52)


def kadamba(h=3.8, wide=1.15, n=20, r0=.14):
    """Neolamarckia cadamba: straight pole with limbs in level storeys, big shining leaves, flower balls like golden globes."""
    m = bark('#7f7262', .42); lb = []; top = h * .93; more = []; a = U(0, 360)
    for k in range(5):
        z = h * (.42 + .115 * k); q = wide * (1.05 - .17 * k); a += 52
        for j in range(4): b = a + 90 * j + U(-15, 15); w = q * U(.75, 1.05); e = at(b, w, z + .16); more.append([(0, 0, z), tuple(at(b, w * .5, z + .10)), tuple(e)]); lb += [(e * (1, 1, 1) - at(b, .12), .27 * U(.85, 1.2), .52), (at(b, w * .52, z + .20), .23, .5)]
    lb.append((NP([0, 0, top]), .30, .8))
    branching([(0, 0, -.03), (.02, -.02, h * .3), (-.02, .02, h * .6), (0, 0, top)], lb, r0, m, dict(greens=['#4f8230', '#5e9238', '#42722b', '#70a244'], L=.120, wide=.60, blades=4, n=2, fold=True, droop=.55, cover=1.3, spread=.08, warm='#a4b852', cool='#1c4824'), flare=(.55, .18, 5, 2), more=more, first=h * .38, step=.11, kill=.18)
    bloom(lb, ('#e8a030', '#f0b84a', '#dc8a24'), 3, .042, out=1.06); litter(22, .8, ('#d89434', '#8a7038'), .05, narrow=.9); grass(14, .18, .5)


def arjuna(h=4.3, wide=1.30, n=26, r0=.20, lean=(.12, -.08), hole=None):
    """Terminalia arjuna at the water: buttressed foot, smooth pale bark that comes off in thin flakes, crown wide at the top with branches hanging down."""
    m = mat('#b9b0a0', .9, noise=.34, scale=5.5, bump=.35, grain=(1, 1, .6)); lb = masses(n, h * .40, h * .95, wide, .37, lambda t: .66 + .44 * math.sin(math.pi * min(1, .1 + t * .85)), lean=lean, flat=.90, vary=.33, gap=1.0, hole=hole, fill=.25)
    P, par, rad, kids, n0 = branching(bole(h, lean, .05, .5), lb, r0, m, dict(greens=['#5a8036', '#688f40', '#4c702f', '#7a9e4a'], L=.098, wide=.36, blades=6, n=2, fold=True, droop=1.0, cover=.95, spread=.09, warm='#a8b058', cool='#234a26'), flare=(1.05, .20, 6, 2.2), more=forks(5, h * .32, wide * .65, h * .32), first=h * .34, step=.12, kill=.21, lift=.05)
    fl = [mat(c, .9) for c in ('#8f8474', '#a08f78', '#d0c8b8')]
    for _ in range(60): z = U(.35, h * .42); a = R(-45 + U(-90, 90)); i = min(range(n0), key=lambda i: abs(P[i, 2] - z)); r = rad[i] * .94; p = P[i] + NP([math.cos(a) * r, math.sin(a) * r, 0]); ball(U(.025, .055), rnd.choice(fl), None, tuple(p), (.35 + .65 * abs(math.sin(a)), .35 + .65 * abs(math.cos(a)), 1.5), seg=7)
    snakes(m, 4, r0 * 1.25, .34, .045, sink=.8); grass(46, .30, .66); litter(24, .9, ('#b8ac94', '#8a7848'), .07)


def shisham(h=3.4, wide=1.0, n=20, r0=.12, lean=(.32, .10), hole=None):
    """Dalbergia sissoo: a crooked leaning stem with bark in long strips, thin crown of small round leaves on zigzag twigs, pale fresh green."""
    m = bark('#75685a', .6); lb = masses(n, h * .44, h * .95, wide, .31, egg, lean=lean, flat=.78, vary=.36, gap=1.12, hole=hole, at0=(lean[0] * .5, lean[1] * .5), fill=.35)
    branching(bole(h, lean, .10, .62), lb, r0, m, dict(greens=['#7a9a44', '#8aa850', '#698a3a', '#9ab65c'], L=.072, wide=.88, blades=5, n=2, droop=.35, cover=.72, spread=.10, warm='#bec468', cool='#38622e', dry=.02, dryc=('#c8b04a', '#b09a40'), shadow=.36), flare=(.45, .13, 5, 2), more=forks(3, h * .36, wide * .6, h * .32, foot=(lean[0] * .4, lean[1] * .4)), first=h * .36, step=.10, kill=.17, wander=.28, crook=.05, rough=.18, stiff=.35)
    grass(10, .16, .42); litter(30, .8, ('#b89f4a', '#8f7a3a'), .04, narrow=.9)


def palash(h=2.8, wide=.95, n=18, r0=.12, flower=True, lean=(-.25, .15), side=None):
    """Butea monosperma: small, crooked and knotty; leafless in spring under orange claws of flowers on black stalks, otherwise three big blunt leaves on each stalk."""
    m = bark('#7a6e60', .5); lb = masses(n, h * .50, h * .95, wide, .24 if flower else .29, dome, lean=lean, flat=.72, vary=.35, gap=1.15 if flower else 1.0, at0=(lean[0] * .6, lean[1] * .6), fill=.35, hole=side)
    look = dict(greens=['#5f8238', '#6e9142', '#51722f'], L=.132, wide=.86, blades=3, n=2, fold=True, droop=.5, cover=1.5, spread=.08, warm='#a8b058', cool='#264c26', dry=.02) if not flower else dict(greens=['#d8662a', '#e27a34', '#c4501e', '#e89048'], L=.072, wide=.52, blades=6, n=4, droop=.05, cover=.55, spread=.055, up=.5, warm='#f0b060', cool='#8a3014', dry=0, shadow=.3, reach=.12)
    branching(bole(h, lean, .13, .55), lb, r0, m, look, flare=(.5, .14, 5, 2), more=forks(4, h * .32, wide * .6, h * .30, foot=(lean[0] * .4, lean[1] * .4)), first=h * .34, step=.095, kill=.14 if flower else .18, per=80, wander=.34, crook=.08, rough=.2, stiff=.3)
    litter(70 if flower else 16, .85, ('#d8662a', '#c4501e', '#e08a44') if flower else ('#a07c48', '#8a6236'), .055 if flower else .12, narrow=.6); grass(9, .16, .42)


def amaltas(h=3.1, wide=.95, n=18, r0=.095, lean=(.12, .08)):
    """Cassia fistula in early summer: slender smooth stem, thin bright foliage, and from every branch long loose chains of yellow flowers."""
    m = bark('#9a8f7c', .3); lb = masses(n, h * .50, h * .95, wide, .30, dome, lean=lean, flat=.72, vary=.3, gap=1.05, fill=.3)
    branching(bole(h, lean, .06, .55), lb, r0, m, dict(greens=['#6f9a3a', '#80aa46', '#5e8832', '#94b852'], L=.092, wide=.46, blades=5, n=1, fold=True, droop=.6, cover=.55, spread=.08, warm='#c0c860', cool='#2f5c2a'), flare=(.4, .12, 5, 2), more=forks(4, h * .34, wide * .6, h * .28), first=h * .36, step=.10, kill=.17, lift=.05)
    V, F, C = [], [], []; T = [lin(c) for c in ('#f0c820', '#f6d83c', '#e0ac18', '#f8e468')]
    for c, q, f in lb:
        for _ in range(9):
            a = R(-45 + U(-110, 110)); w = U(.45, 1.05); p = c + NP([math.cos(a) * w * q, math.sin(a) * w * q, -f * q * U(-.35, .7)]); L = U(.22, .42); g = .70 + .40 * max(0, float(unit(NP([math.cos(a), math.sin(a), .4])) @ SUNN))
            for i in range(26):
                t = i / 26; o = p + NP([rnd.gauss(0, .032) * (1.15 - t), rnd.gauss(0, .032) * (1.15 - t), -L * t]); s = .023 * (1.25 - .7 * t); u = unit(NP([U(-1, 1), U(-1, 1), U(-.6, .6)])); v = unit(np.cross(u, NP([.6, -.6, .5]) + NP([U(-.5, .5) for _ in range(3)]))); j = len(V); V += [o - u * s, o + v * s, o + u * s, o - v * s]; F.append((j, j + 1, j + 2, j + 3)); C += [shade(rnd.choice(T), g * U(.85, 1.12))] * 4
    o = mesh(V, F, mat('#ffffff', .7, vcol=True), cols=C, smooth=False); LEAVES[o.name] = None; litter(80, .85, ('#ecc428', '#f4d848', '#d8a820'), .035, narrow=.9); grass(10, .14, .40)


def ashoka(h=2.9, wide=.82, n=22, r0=.105, lean=(0, 0), hole=None):
    """Saraca asoca: small, close and dark, with leaves hanging in tiers and flat heads of orange flowers set along the branches."""
    m = bark('#5f5044', .45); lb = masses(n, h * .34, h * .95, wide, .30, egg, lean=lean, flat=.92, vary=.28, gap=.88, hole=hole, fill=.2)
    branching(bole(h, lean, .05, .5), lb, r0, m, dict(greens=['#35702f', '#407c36', '#2c602a', '#4f8a40'], L=.110, wide=.27, blades=7, n=2, droop=1.15, cover=1.05, spread=.07, warm='#84a040', cool='#123a22', young=.02, youngc='#b08a70'), flare=(.55, .13, 6, 2), more=forks(4, h * .24, wide * .6, h * .28), first=h * .28, step=.10, kill=.18)
    V, F, C = [], [], []; T = [lin(c) for c in ('#e08a34', '#d8662a', '#c84824', '#eaa648')]
    for c, q, f in lb:
        for _ in range(3):
            a = R(-45 + U(-95, 95)); e = U(-.3, .85); w = math.sqrt(1 - e * e); p = c + NP([math.cos(a) * w, math.sin(a) * w, e * f]) * q * 1.03; r = U(.055, .085)
            for _ in range(46): d = unit(NP([rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.3, .8)])); o = p + d * r * U(.5, 1) * (1, 1, .6); s = .013; u = unit(np.cross(d, NP([.2, .5, .7]))) * s; v = np.cross(d, u); j = len(V); V += [o - u, o + v, o + u, o - v]; F.append((j, j + 1, j + 2, j + 3)); C += [shade(rnd.choice(T), U(.8, 1.15))] * 4
    o = mesh(V, F, mat('#ffffff', .7, vcol=True), cols=C, smooth=False); LEAVES[o.name] = None; litter(22, .6, ('#d8762e', '#c05a28', '#7a6434'), .045); grass(14, .15, .42)


def khejri(h=2.5, wide=.80, n=13, r0=.10, lean=(-.30, .1), hole=None):
    """Prosopis cineraria, the tree of the desert: thin, twisted and often lopped, so that the crown stands in tufts on knotted arms; its roots go straight down, none is seen."""
    m = bark('#85796a', .6); lb = masses(n, h * .50, h * .95, wide, .25, table, lean=lean, flat=.66, vary=.38, gap=1.35, at0=(lean[0] * .7, lean[1] * .7), fill=.4, hole=hole)
    P, par, rad, kids, n0 = branching(bole(h, lean, .14, .60), lb, r0, m, dict(greens=['#7f9160', '#8e9f6c', '#6e8052', '#9eac78'], L=.050, wide=.30, blades=8, n=3, pin=True, droop=.35, cover=.50, spread=.07, warm='#bcb888', cool='#43583a', shadow=.3), flare=(.25, .10, 5, 2), more=forks(4, h * .36, wide * .65, h * .22, foot=(lean[0] * .5, lean[1] * .5)), first=h * .40, step=.095, kill=.16, wander=.36, crook=.09, rough=.28, stiff=.25)
    for _ in range(9): z = U(.3, h * .55); i = min(range(n0), key=lambda i: abs(P[i, 2] - z)); a = U(0, 6.28); ball(U(.04, .06), m, None, tuple(P[i] + NP([math.cos(a), math.sin(a), 0]) * rad[i] * .9), (1, 1, .8), seg=8)
    grass(8, .14, .36, ('#b0a060', '#98904e', '#c0b070')); litter(8, .5, ('#8a7a50',), .04)


# ------------------------------------------------------------------ all by name: fn, room above, room at the sides, seed
T = dict(node=True, colours=64)
def K(fn, up, side, seed, /, **k): return dict(T, fn=lambda: fn(**k), up=up, side=side + 24, seed=seed, seat=k.get('seat', False), flower=k.get('flower', True))


KINDS = {
    # grown, tall and storm-worn, young, old and broad
    'sal_1': K(sal, 262, 230, 9), 'sal_2': K(sal, 276, 250, 27, h=5.2, seed_lean=(.16, .10), n=20, wide=.88, z0=.58, hole=(20, 60)), 'sal_3': K(sal, 180, 170, 4, h=2.9, n=13, wide=.55, z0=.36, r0=.065, young=True), 'sal_4': K(sal, 246, 270, 31, h=4.5, seed_lean=(-.22, -.05), n=26, wide=1.18, z0=.42, r0=.15),
    'teak_1': K(teak, 226, 240, 5), 'teak_2': K(teak, 250, 250, 14, h=4.6, wide=.86, n=16, fork=False, r0=.13), 'teak_3': K(teak, 180, 190, 23, h=2.8, wide=.60, n=9, fork=False, r0=.07),
    'banyan_1': K(banyan, 236, 440, 11), 'banyan_2': K(banyan, 190, 270, 17, h=2.8, wide=1.15, n=20, pillars=2, r0=.21, strings=26, z0=.46), 'banyan_3': K(banyan, 236, 380, 29, h=3.7, wide=1.8, n=27, pillars=6, r0=.29, strings=46, hole=(35, 52)),
    'peepal_1': K(peepal, 236, 300, 7, h=4.0, seat=True), 'peepal_2': K(peepal, 236, 330, 19, h=4.2, wide=1.6, n=28, lean=(.25, .12), hole=(200, 38), r0=.23, limbs=6), 'peepal_3': K(peepal, 180, 220, 25, h=2.8, wide=.85, n=14, r0=.11, limbs=4),
    'mango_1': K(mango, 190, 270, 3), 'mango_2': K(mango, 190, 330, 12, h=3.1, wide=1.65, n=30, fruit=False, r0=.23, lean=(-.2, .1), hole=(95, 35), base=.43, limbs=6), 'mango_3': K(mango, 160, 200, 20, h=2.3, wide=.80, n=14, r0=.095, base=.42, limbs=4),
    'neem_1': K(neem, 222, 260, 6), 'neem_2': K(neem, 236, 290, 15, h=4.1, wide=1.35, n=30, r0=.17, lean=(.30, -.05), hole=(250, 40)), 'neem_3': K(neem, 180, 190, 22, h=2.7, wide=.68, n=13, r0=.075, low=.38),
    'tamarind_1': K(tamarind, 226, 350, 2), 'tamarind_2': K(tamarind, 210, 320, 13, h=3.4, wide=1.4, n=26, r0=.20, lean=(-.25, -.1), hole=(60, 42)),
    'jackfruit_1': K(jackfruit, 216, 240, 8, h=3.3, wide=1.05, n=16, lean=(-.42, .15), hole=(55, 45)), 'jackfruit_2': K(jackfruit, 220, 240, 21, h=3.8, wide=1.05, n=24, r0=.18, count=11, lean=(.15, .1)),
    'jamun_1': K(jamun, 230, 250, 10), 'jamun_2': K(jamun, 210, 260, 24, h=3.4, wide=1.15, n=22, r0=.17, lean=(-.35, .1), hole=(330, 30)), 'kadamba_1': K(kadamba, 226, 260, 16),
    'arjuna_1': K(arjuna, 250, 300, 1), 'arjuna_2': K(arjuna, 226, 300, 33, h=3.7, wide=1.25, n=22, r0=.22, lean=(-.40, -.15), hole=(120, 40)),
    'shisham_1': K(shisham, 210, 240, 5), 'shisham_2': K(shisham, 226, 230, 26, h=3.8, wide=.90, n=20, lean=(-.22, -.12), hole=(180, 35)),
    'semal_1': K(semal, 272, 310, 3), 'semal_2': K(semal, 262, 300, 14, h=4.6, wide=1.2, flower=False, tiers=5),
    'palash_1': K(palash, 180, 220, 4), 'palash_2': K(palash, 170, 230, 15, h=2.5, wide=1.05, n=16, lean=(.35, 0), side=(30, 50)), 'palash_3': K(palash, 190, 240, 28, h=2.7, wide=1.12, n=13, flower=False, lean=(-.45, .1), side=(60, 48)),
    'amaltas_1': K(amaltas, 200, 230, 9), 'ashoka_1': K(ashoka, 210, 230, 7, h=3.3, wide=.80, n=19, lean=(.42, .15), hole=(225, 42)), 'ashoka_2': K(ashoka, 170, 200, 18, h=2.4, wide=.75, n=16, r0=.09, lean=(.16, -.1)),
    'babul_1': K(babul, 170, 260, 8), 'babul_2': K(babul, 180, 280, 19, h=2.9, wide=1.4, n=18, lean=.22, side=60), 'babul_3': K(babul, 150, 230, 30, h=1.9, wide=.95, n=11, lean=.45, side=250, r0=.085),
    'khejri_1': K(khejri, 170, 200, 6), 'khejri_2': K(khejri, 160, 200, 13, h=2.2, wide=.9, n=12, lean=(.35, .05), hole=(200, 50), r0=.12),
}


def fresh(rgb, k_=1.):
    """Leaves: the hollows become deep green instead of black and the green gets its freshness back; bark and flowers keep their colours."""
    x = rgb.astype(np.float32); r, g, b = x[..., 0], x[..., 1], x[..., 2]; L = x @ NP([.3, .59, .11]); leaf = np.clip((g - r * .92) / (r * .10 + 3), 0, 1) * np.clip((g - b) / 8 + .5, 0, 1); dark = np.clip(1 - L / 78, 0, 1) ** 1.3
    k = np.maximum(leaf, dark * (r < g * 1.25) * .8)[..., None] * k_; y = x + dark[..., None] * NP([16, 34, 9]); m = (y @ NP([.3, .59, .11]))[..., None]; y = (m + (y - m) * 1.28) * NP([.93, 1.06, .92]); return np.clip(x * (1 - k) + y * k, 0, 255)


PALMS = ('coconut', 'palmyra', 'datepalm', 'areca', 'bananas', 'bamboo')      # bright enough already


def sunny(rgb):
    """The grey-green of dry land, warmed towards olive; only the leaves, not the bark."""
    x = rgb.astype(np.float32); k = np.clip((x[..., 1] - x[..., 0] * .97) / 6 + .5, 0, 1) * np.clip((x[..., 1] - x[..., 2]) / 8, 0, 1); return np.clip(x * (1 + k[..., None] * NP([.07, .05, -.17])), 0, 255)


# What the leaves of each kind look like from afar: the middle colour of its crown, judged in the game, whose ground and light are warm.
LEAF = dict(neem=(82, 106, 38), mango=(46, 62, 26), peepal=(80, 114, 42), banyan=(52, 72, 30), teak=(96, 104, 44), sal=(62, 86, 32), tamarind=(80, 92, 46), arjuna=(74, 92, 42), jackfruit=(52, 70, 26), jamun=(50, 76, 34),
            kadamba=(84, 104, 34), shisham=(108, 116, 50), semal=(78, 96, 42), palash=(98, 104, 42), amaltas=(96, 110, 34), ashoka=(56, 72, 30), babul=(90, 95, 44), khejri=(92, 97, 50))
YOUNG = dict(mango=((92, 72, 38), .14), jamun=((112, 86, 44), .16), ashoka=((126, 88, 52), .14), sal=((120, 104, 40), .12))      # new leaves come out red or bronze: colour, share of the crown
PALE = dict(banyan=.30, peepal=.12, jackfruit=.15)      # shining edges


def patches(h, w, r, cell=22):
    """Soft spots over a picture, 0 to 1, evenly spread."""
    q = r.random((h // cell + 3, w // cell + 3)).astype(np.float32); q = NP(Image.fromarray(q, 'F').resize((w, h), Image.BICUBIC)); o = np.argsort(np.argsort(q.ravel())); return (o / o.size).reshape(h, w).astype(np.float32)


def settled(rgb, n, solid):
    """The last colour step for one tree. Every kind gets its own green, the trees of one kind differ a little in light, and no two crowns are of one colour throughout; bark and flowers stay."""
    k, i = n.split('_')[0], int(n.split('_')[1]); x = rgb.astype(np.float32); r = np.random.default_rng(sum(map(ord, n)))
    if k == 'palash':      # the flowers glow orange, not brown-red
        w = (np.clip((x[..., 0] - x[..., 1] * 1.45) / 14, 0, 1) * np.clip((x[..., 0] - 60) / 40, 0, 1))[..., None]; x = np.clip(x * (1 + w * NP([.24, .40, .0])), 0, 255)
    L = x @ NP([.3, .59, .11]); leaf = np.clip((x[..., 1] - x[..., 0] * .98) / 7 + .35, 0, 1) * np.clip((x[..., 1] - x[..., 2]) / 8, 0, 1); full = solid & (leaf > .6)
    if full.sum() < 200: return x
    mid = x[full].mean(0); to = NP(LEAF[k]) * (1, .94, 1.07, .98)[i - 1] * NP([(1, 1, 1), (1.05, 1, .95), (.96, 1, 1.02), (1.03, .98, 1)][i - 1]); lit = np.clip((L - 40) / 110, 0, 1)
    y = x * (to / mid); spot = patches(*L.shape, r) - .5; y = y * (1 + spot[..., None] * NP([.24, .14, .02]))      # yellower here, cooler there
    y = y + (1 - lit[..., None]) * NP([7, 8, 2]) * (L[..., None] < 40)      # the hollows stay warm instead of black
    if k in PALE: y = y * (1 + PALE[k] * lit[..., None] ** 1.5 * NP([1, .9, .8]))
    if k in YOUNG:
        c, share = YOUNG[k]; new = np.clip((patches(*L.shape, r, 13) - (1 - share)) / .06, 0, 1) * np.clip(lit * 3, 0, 1); t = NP(c) * (L / 78)[..., None]; y = y + (t - y) * (new * .6)[..., None]
    return np.clip(x + (y - x) * leaf[..., None], 0, 255)


FIT = 5 / 6      # the crowns were drawn a little too wide: they hid riders who stood in sight before


def fitted(a, ax, ay, f=FIT):
    """One picture smaller, with its foot on a whole pixel, so that all frames of a tree still lie exactly over each other. Tree and shadow are scaled apart and keep hard edges."""
    h, w = a.shape[:2]; X, Y = round(ax * f), round(ay * f); W, H = X + math.ceil((w - ax) * f), Y + math.ceil((h - ay) * f); g = 8; a = np.pad(a, ((g, g), (g, g), (0, 0))).astype(np.float32); x0, y0 = ax + g - X / f, ay + g - Y / f; box = (x0, y0, x0 + W / f, y0 + H / f)
    def small(c): return NP(Image.fromarray(c.astype(np.float32), 'F').resize((W, H), Image.LANCZOS, box=box))
    s = (a[..., 3] == 255).astype(np.float32); d = ((a[..., 3] > 0) & (s == 0)).astype(np.float32); ms, md = small(s), small(np.maximum(s, d)); rgb = np.stack([small(a[..., i] * s) for i in range(3)], -1) / np.maximum(ms, .2)[..., None]
    out = np.zeros((H, W, 4), np.float32); sh = a[d > 0]; dark = np.median(sh, 0) if len(sh) else NP([0, 0, 0, 0]); out[(md > .5)] = dark; k = ms > .5; out[k, :3] = np.clip(rgb, 0, 255)[k]; out[k, 3] = 255; return np.round(out).astype(np.uint8), X, Y


def few(a, n=200):
    """At most n colours for the tree and one for its shadow, so that the file stays small."""
    s = a[..., 3] == 255
    if s.sum() < 2: return a
    q = Image.fromarray(a[s][None, :, :3].copy()).quantize(n, Image.MEDIANCUT, dither=Image.NONE); a = a.copy(); a[s, :3] = np.array(q.convert('RGB'))[0]; return a


def finish(j):
    """Name, picture and entry of a drawn tree or felling sheet as the game gets them. The felling sheets of palms.py get the colours and the size of their pictures; the pictures themselves are finished there."""
    d = json.load(open(j)); n = os.path.basename(j)[:-5]; e = dict(d['entry']); a = np.array(Image.open(j[:-4] + 'png').convert('RGBA')); base = n[:-2] if n.endswith('_s') else n
    tone, f_ = settled, FIT
    if base not in KINDS:
        import palms
        if base not in palms.KINDS or 'frames' not in e: return n, d['group'], e, Image.fromarray(a)
        tone, f_ = palms.settled, palms.fit(base)
    s = a[..., 3] == 255; a[s, :3] = np.round(tone(a[..., :3], base, s))[s]
    if 'frames' not in e: a, e['ax'], e['ay'] = fitted(a, e['ax'], e['ay']); e['h'], e['w'] = a.shape[:2]; return n, d['group'], e, Image.fromarray(few(a))
    fr = [fitted(a[y:y + h, x:x + w], ax, ay, f_) if w else None for x, y, w, h, ax, ay in e['frames']]; x = y = row = 0; at = []
    for f in fr:
        if f is None: at.append([0] * 6); continue
        h, w = f[0].shape[:2]
        if x + w > 2048: x = 0; y += row + 1; row = 0
        at.append([x, y, w, h, f[1], f[2]]); x += w + 1; row = max(row, h)
    out = np.zeros((y + row, max(q[0] + q[2] for q in at), 4), np.uint8)
    for f, q in zip(fr, at):
        if f: out[q[1]:q[1] + q[3], q[0]:q[0] + q[2]] = f[0]
    e['frames'] = at
    if 'foot' in e: e['foot'] = {k: round(v * f_) for k, v in e['foot'].items()}
    if 'tip' in e: e['tip'] = [round(v * f_) for v in e['tip']]
    return n, d['group'], e, Image.fromarray(few(out))


def install():
    done = []
    def edit(m):
        got = []
        for j in sorted(kit.glob.glob(os.path.join(OUT, '*.json'))):
            if os.path.basename(j)[:-5] not in KINDS and not j.endswith('_s.json'): continue      # whole plants of palms.py are installed there
            got.append(finish(j))
        names = [kit.plant_file(m, g, n) for n, g, _, _ in got]      # every name is looked at before the first file is written
        for (n, group, e, im), f in zip(got, names): e['file'] = f; save_png(im, os.path.join(SPR, f)); m.setdefault(group, {})[n] = e; done.append(n)
    manifest(edit); print('installed', len(done), *done)


if __name__ == '__main__': install() if WHAT == 'install' else run(KINDS)
