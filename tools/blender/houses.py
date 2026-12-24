"""Pixel-style dwellings: a hipped house with a veranda, a round hut with a grain store, a vaulted brick house with a yard. See kit.py for how to run."""
from kit import *
from mathutils import noise as mnoise

UPZ = Vector((0, 0, 1))
CLAY, RUST = '#b5562c', '#9a4524'
WHITE = '#f3e8cf'
tau = 2 * math.pi


# ------------------------------------------------------------------ surfaces
def fbm(u, v, scale, seed=0, octaves=3):
    """Soft random field about -1..1 over arrays u, v."""
    g = np.random.RandomState(seed); out = np.zeros(np.shape(u)); amp = 1.; tot = 0.
    for _ in range(octaves):
        t = g.rand(64, 64) * 2 - 1; x, y = np.asarray(u) * scale + 100.3, np.asarray(v) * scale + 100.7; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); T = lambda p, q: t[p % 64, q % 64]
        out += amp * ((T(i, j) * (1 - a) + T(i + 1, j) * a) * (1 - b) + (T(i, j + 1) * (1 - a) + T(i + 1, j + 1) * a) * b); tot += amp; amp *= .5; scale *= 2.1
    return out / tot * 1.6


def plaster(at, L, H, base, paint=(), cracks=(), foot=.30, dado=None, seed=1, holes=None, tex=1., shade=.32):
    """Hand-smeared mud wall as a fine grid coloured point by point. at(u, z, d) gives points d in front of the wall; paint: (polyline, half width, colour)."""
    nu, nz = int(L / .015), int(H / .015); u, z = np.meshgrid(np.linspace(0, L, nu + 1), np.linspace(0, H, nz + 1)); g = np.random.RandomState(seed)
    # fans of finger strokes round jittered centres
    c = np.array([(x + g.uniform(-.09, .09), y + g.uniform(-.08, .08)) for x in np.arange(0, L + .2, .26) for y in np.arange(-.1, H + .2, .22)])
    r = np.hypot(u[..., None] - c[:, 0], (z[..., None] - c[:, 1])); k = r.argmin(-1); r = r.min(-1); strokes = np.sin(r * 78 + k * 2.1)
    big, mid, fine = fbm(u, z, 1.7, seed), fbm(u, z, 5, seed + 1), fbm(u, z, 26, seed + 2, 2)
    C = np.ones((*u.shape, 3)) * lin(base); step = .013
    if dado:        # coloured foot band with a hand-drawn upper edge
        a = np.clip((dado[0] + .012 * fbm(u, z * 0, 6, seed + 5) - z) / step + .5, 0, 1)[..., None]; C = C * (1 - a) + np.array(lin(dado[1])) * a
    def dist(poly):
        d = np.full(u.shape, 9.)
        for (ax, ay), (bx, by) in zip(poly, poly[1:] if len(poly) > 1 else poly):
            ex, ey = bx - ax, by - ay; q = np.clip(((u - ax) * ex + (z - ay) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1); d = np.minimum(d, np.hypot(u - ax - q * ex, z - ay - q * ey))
        return d
    worn = np.clip(.95 + .5 * mid, .45, 1)
    for poly, w, col in paint:
        a = (np.clip((w - dist(poly)) / step + .5, 0, 1) * worn)[..., None]; C = C * (1 - a) + np.array(lin(col)) * a
    C *= (1 + tex * (.13 * big + .07 * mid + .045 * strokes + .05 * fine))[..., None]
    t = np.clip((foot * (1 + .45 * fbm(u, z, 4, seed + 7)) - z) / foot, 0, 1)[..., None]; C *= 1 - t * np.array((.42, .50, .55))        # damp foot
    t = np.clip((z - H + .16 + .10 * fbm(u * 4, z * .5, 3, seed + 8)) / .3, 0, 1)[..., None]; C *= 1 - shade * t                                 # smoke and drip stains under the eaves
    D = .004 * strokes + .007 * mid
    for poly in cracks:
        q = np.clip((.010 - dist(poly)) / .010 + .35, 0, 1); C *= (1 - .62 * q)[..., None]; D -= .006 * q
    P = at(u.ravel(), z.ravel(), D.ravel()); w = nu + 1
    F = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nz) for i in range(nu) if holes is None or not holes(u[j, i], z[j, i])]
    return mesh(P, F, mat('#ffffff', .95, vcol=True), cols=C.reshape(-1, 3))


def flat(o, d, n):
    """Wall plane from corner o along d, facing n."""
    o, d, n = map(np.array, (o, d, n)); return lambda u, z, e: o + np.outer(u, d) + np.outer(e, n) + np.outer(z, (0, 0, 1))


def crack(u, z, n=9, down=1, s=.035):
    p = [(u, z)]
    for _ in range(n): p.append((p[-1][0] + rnd.uniform(-1, 1) * s, p[-1][1] - down * s * rnd.uniform(.6, 1.3)))
    return p


# folk line drawings: plants and plain geometry only
LW = .010
def zigzag(u0, u1, z, h, n, col=WHITE): return [([(u0 + (u1 - u0) * k / (2 * n), z + h * (k % 2)) for k in range(2 * n + 1)], LW, col)]
def line(u0, u1, z, col=WHITE, w=LW): return [([(u0 + (u1 - u0) * k / 8, z + .006 * math.sin(k * 2.1)) for k in range(9)], w, col)]
def dots(u0, u1, z, n, col=WHITE): return [([(u0 + (u1 - u0) * k / max(1, n - 1), z)], .016, col) for k in range(n)]
def sprig(u, z, h, n=4, s=.09, col=WHITE):
    out = [([(u + .012 * math.sin(k), z + h * k / 6) for k in range(7)], LW, col)]
    for k in range(n):
        y = z + h * (.22 + .66 * k / n); w = s * (1 - .5 * k / n)
        for e in (-1, 1): out.append(([(u, y), (u + e * w * .6, y + w * .35), (u + e * w, y + w * .95)], LW, col))
    return out + dots(u, u, z + h + .035, 1, col)
def lozenge(u, z, r, col=WHITE): return [([(u - r, z), (u, z + r), (u + r, z), (u, z - r), (u - r, z)], LW, col)] + dots(u, u, z, 1, col)


# ------------------------------------------------------------------ thatch
GOLD, FRESH, GREY, BROWN = ([np.array(lin(c)) for c in cs] for cs in (('#cda04a', '#c29440', '#d8b05c'), ('#dfbb66', '#d8b056', '#e6c67a'), ('#a5936c', '#94825c', '#b3a27c'), ('#8a6633', '#7a5829', '#9a753d')))


def thatch(at, tiers, lip=.10, closed=False, patches=(), gap=.0135, seed=1, eave=.10, grey=.0, rows=6):
    """Thick straw coat in a few combed layers, each ending in a ragged lip over the one below. at(q, t): q from eaves 0 to top 1, t from 0 to 1 anticlockwise from above.
    patches: (q, t, half height, half width) of fresh straw."""
    V, F, C = [], [], []; n = 72; off = Vector((seed * 7.3, 0, 0))
    def frame(q, t):
        p = at(q, t); e = .004; s = (at(q, t + e if closed or t < .5 else t) - at(q, t if closed or t < .5 else t - e)).normalized(); d = (at(max(0, q - .02), t) - at(min(1, max(0, q - .02) + .04), t)).normalized(); return p, s, d, s.cross(-d).normalized()
    def tone(q, t, p, pick=True):
        k = mnoise.noise(p * 1.5 + off) * 1.5 + .5 * mnoise.noise(p * 4 + off); r = rnd.random() if pick else .5; ch = lambda A: A[int(r * 2.99)]
        c = ch(GOLD); w = min(1, max(0, k * 1.5 + grey)); c = c * (1 - w) + ch(GREY) * w; w = min(.8, max(0, -k * 1.3 - .15)); c = c * (1 - w) + ch(BROWN) * w
        for pq, pt, hq, ht in patches:
            m = ((q - pq) / hq) ** 4 + ((t - pt) / ht) ** 4 + 1.1 * mnoise.noise(p * 6) + rnd.uniform(-.3, .3)
            if m < 1: c = ch(FRESH)
        w = .55 * max(0, (q - .78) / .22) + .45 * max(0, 1 - q / .10); return c * (1 - w) + ch(BROWN) * w
    # solid stepped coat under the loose straw
    rings = []
    for i in range(tiers):
        for f in (0, .35, .7, 1): rings.append(((i + f) / tiers, lip * (.72 - .62 * f)))
    rings = [(0, -.05)] + rings
    for q, l in rings:
        for k in range(n + 1):
            p, s, d, u = frame(q, min(1, k / n)); V.append(p + u * l); C.append(tone(q, k / n, p, False) * .80)
    F += [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(len(rings) - 1) for k in range(n)]
    for i in range(tiers):
        for r in range(rows):
            f0 = 0 if r < 3 else (r - 2.) / (rows - 2); q0 = (i + f0) / tiers; ln = sum((at(q0, (k + 1) / n) - at(q0, k / n)).length for k in range(n)); nb = max(8, int(ln / gap / (1 if r < 3 else 1.25)))
            for k in range(nb):
                f = f0 if r < 3 else min(.93, max(.05, f0 + rnd.uniform(-.14, .14))); q = (i + f) / tiers; t = min(1, max(0, (k + rnd.random()) / nb)); p, s, d, u = frame(q, t); clump = mnoise.noise(p * 9 + off)
                over = rnd.uniform(0, .05) + .035 * clump if r < 3 else 0
                if r < 3 and i == 0: over += eave * (.35 + .5 * rnd.random() ** 2 + .35 * clump)
                h = lip * ((.98, .72, .42)[r] if r < 3 else 1.0 - .80 * f) + rnd.uniform(-.006, .010) + .012 * clump
                L = rnd.uniform(.20, .34); w = rnd.uniform(.0065, .0115); sk = rnd.uniform(-.11, .11); d2 = (d + s * sk - (UPZ * .35 if r < 3 and i == 0 else UPZ * 0)).normalized()
                a = p + d2 * over + u * h; b = p - d * min(L, .9 * (1 - q) * 3) - s * sk * L + u * (h - lip * .10); c = tone(q, t, p) * rnd.uniform(.86, 1.12) * (1 + .10 * clump)
                if r in (1, 2): c = c * (.80, .60)[r - 1]
                elif r > 2 and i < tiers - 1: c = c * (1 - .30 * max(0, (f - .55) / .45))
                i0 = len(V); V += [a - s * w, a + u * w * .5, a + s * w, b + s * w, b + u * w * .5, b - s * w]; F += [(i0, i0 + 1, i0 + 4, i0 + 5), (i0 + 1, i0 + 2, i0 + 3, i0 + 4)]; C += [c * 1.05] * 3 + [c * .93] * 3
    return mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)


def on(at, q, t, h):
    """Point h above a roof surface."""
    p = at(q, t); s = (at(q, t + .004) - at(q, t - .004)).normalized(); d = (at(q + .02, t) - at(q - .02, t)).normalized(); return p + s.cross(d).normalized() * h


def cone(c, r, z0, z1, sag=.10, wob=.02):
    """Surface of a conical roof with a slight hollow in its slope and a little unevenness."""
    def at(q, t):
        a = tau * t; k = (r + wob * math.sin(a * 3 + 1)) * (1 - q) + .012; return Vector((c[0] + k * math.cos(a), c[1] + k * math.sin(a), z0 + wob * math.sin(a * 2) * (1 - q) + (z1 - z0) * (q - sag * math.sin(math.pi * q))))
    return at


def hip(cx, cy, ex, ey, rl, z0, z1, sag=.07, sq=5):
    """Hipped roof with softly rounded corners, as thatch lies on it."""
    A = np.linspace(0, tau, 721); e = 2 / sq; X = ex * np.sign(np.cos(A)) * abs(np.cos(A)) ** e; Y = ey * np.sign(np.sin(A)) * abs(np.sin(A)) ** e; S = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]); S /= S[-1]
    def at(q, t):
        t %= 1; x, y = float(np.interp(t, S, X)), float(np.interp(t, S, Y)); droop = .035 * math.sin(tau * t * 2 + .6) * (1 - q); dip = -.05 * (1 - (x / ex) ** 2) * q
        return Vector((cx + x * (1 - q) + x * rl / ex * q, cy + y * (1 - q * .97), z0 + droop + dip + (z1 - z0) * (q - sag * math.sin(math.pi * q))))
    return at


def ridge(P, r, ties):
    """Straw roll with a bamboo pole on each side, bound with rope. P: list of points."""
    P = [Vector(p) for p in P]; n = len(P); V, F, C = [], [], []; d0 = (P[-1] - P[0]).normalized(); s0 = d0.cross(UPZ).normalized()
    tube(P, r * .92, mat('#8f6b34', .95))
    for _ in range(int(n * 34)):
        t = rnd.random() * (n - 1); i = min(n - 2, int(t)); p = P[i].lerp(P[i + 1], t - i); a = rnd.uniform(-.3, math.pi + .3); o = s0 * math.cos(a) + UPZ * math.sin(a); L = rnd.uniform(.05, .13); w = o.cross(d0) * .008; c = (GOLD if rnd.random() < .6 else BROWN)[rnd.randrange(3)] * rnd.uniform(.85, 1.15); i0 = len(V)
        a_, b_ = p + o * (r + rnd.uniform(0, .012)) - d0 * L, p + o * r + d0 * L; V += [a_ - w, a_ + w, b_ + w, b_ - w]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); C += [c] * 4
    mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)
    bam = mat('#b9924e', .6, noise=.2, scale=6)
    for e in (-1, 1): tube([p + s0 * e * r * .95 - UPZ * r * .45 for p in P], .020, bam)
    for k in range(ties):
        t = (k + .5) / ties * (n - 1); i = min(n - 2, int(t)); p = P[i].lerp(P[i + 1], t - i)
        for o in (-.014, .014): tube([p + d0 * (o + .03 * math.cos(a)) + s0 * (r + .022) * math.cos(a) + UPZ * (r + .022) * math.sin(a) for a in (tau * j / 14 for j in range(14))], .012, mat('#5e3b1d', .9), closed=True, seg=6)


# ------------------------------------------------------------------ parts
def woods(): return mat('#6f4728', .85, noise=.35, scale=10, bump=.5, grain=(3, 3, .5)), mat('#1d120b', 1)


def post(x, y, z0, z1, r=.05, arms=()):
    """Turned timber post on a square block, with a carved neck and bracket arms towards the given directions."""
    w = woods()[0]; h = z1 - z0; lit = mat('#8a5b35', .8, noise=.25, scale=12)
    box(r * 2.7, r * 2.7, .10, (x, y, z0 + .05), w); box(r * 2.5, r * 2.5, .07, (x, y, z1 - .055), lit)
    loft([(.10, r * .85, r * .85), (.16, r * 1.15, r * 1.15), (.22, r * .9, r * .9), (h * .55, r * .95, r * .95), (h - .30, r * .8, r * .8), (h - .24, r * 1.25, r * 1.25), (h - .19, r * .75, r * .75), (h - .08, r * 1.2, r * 1.2)], w, None, (x, y, z0), seg=12, sub=3)
    ringz = z0 + h * .55; tube([(x + r * math.cos(a), y + r * math.sin(a), ringz) for a in (tau * i / 12 for i in range(12))], .012, lit, closed=True, seg=6)
    for dx, dy in arms:
        tube([(x + dx * q, y + dy * q, z1 - .19 + .15 * (q / .24) ** .7) for q in (.03, .08, .13, .19, .25)], [.034, .038, .034, .030, .022], lit, seg=6)


def planks(j, w, h, n, out, th=.03):
    """Plank door hung from joint j, widening along +X, outer face towards out (-1 or 1 in Y)."""
    d = w / n
    for k in range(n): box(d - .008, th, h - rnd.uniform(0, .02), (d * (k + .5), 0, h / 2), mat(['#8d6035', '#7b5230', '#98693c', '#835833'][k % 4], .8, noise=.25, scale=12, grain=(3, 3, .4)), j)
    for z in (.18, .80): box(w * .96, .035, .055, (w / 2, out * th * .8, h * z), woods()[0], j)
    ball(.022, mat('#3a2a1c', .6), j, (w * .86, out * .03, h * .5), seg=8)


def lattice(c, ax, w, h, n, m, out):
    """Framed window with a crossed lattice. ax: 'x' or 'y', the wall's direction; out: outward sign."""
    wd, dark = woods(); c = Vector(c); d, o = (Vector((1, 0, 0)), Vector((0, out, 0))) if ax == 'x' else (Vector((0, 1, 0)), Vector((out, 0, 0)))
    B = lambda a, b, s, m_, e=0.: box(*((a, s, b) if ax == 'x' else (s, a, b)), c + o * e, m_)
    B(w, h, .03, dark, .004); keep = c.copy()
    for s in (-1, 1): c = keep + d * s * (w / 2 + .02); B(.055, h + .10, .09, wd, .01)
    for s, k in ((-1, .13), (1, .19)): c = keep + UPZ * s * (h / 2 + .02); B(w + k, .055, .10, wd, .02)
    bar = mat('#a5733f', .8, noise=.2)
    for k in range(-n, m + 1):      # slanting laths both ways, clipped to the opening
        for s in (-1, 1):
            pts = []
            for i in range(41):
                x = -w / 2 + w * i / 40; z = s * (x + w / 2) * h / w * (m / n) * 1. + (k * h / n * 1. - h / 2 if s > 0 else h / 2 - k * h / n)
                if abs(z) <= h / 2: pts.append(keep + d * x + UPZ * z + o * (.026 + .008 * s))
            if len(pts) > 3: rod(pts[0], pts[-1], .012, bar, seg=6)


def pot(x, y, s, col=CLAY, z=.01, band=True):
    loft([(0, .07 * s, .07 * s), (.07 * s, .125 * s, .125 * s), (.16 * s, .115 * s, .115 * s), (.21 * s, .058 * s, .058 * s), (.255 * s, .08 * s, .08 * s)], mat(col, .7, noise=.16, scale=9), None, (x, y, z), sub=4)
    ball(.058 * s, mat('#1d120b', 1), None, (x, y, z + .25 * s), (1, 1, .2), seg=12)
    if band: tube([(x + .122 * s * math.cos(a), y + .122 * s * math.sin(a), z + .12 * s) for a in (.349 * i for i in range(18))], .009, mat(WHITE, .9), closed=True)


def ground(rx, ry, cx=0., cy=0., wob=.05):
    """Swept, trodden earth, paler where people walk and ragged at the edge."""
    n, m = 96, 26; V, C = [], []; a0, a1, a2 = (np.array(lin(c)) for c in ('#b08a58', '#94703f', '#7b6a38'))
    for i in range(m + 1):
        for k in range(n):
            a = tau * k / n; q = 1 / max(abs(math.cos(a)), abs(math.sin(a))); r = min(q, 1.2) * (.92 + wob * math.sin(a * 5) + .045 * mnoise.noise((math.cos(a) * 7, math.sin(a) * 7, 3))); f = i / m; x, y = cx + rx * r * math.cos(a) * f, cy + ry * r * math.sin(a) * f
            e = mnoise.noise((x * 3, y * 3, 1)); g = mnoise.noise((x * 14, y * 14, 2)); t = min(1, max(0, .5 - e * .9)); c = a0 * t + a1 * (1 - t); w = max(0, (f - .86) / .14) * .7; V.append((x, y, .012 - .008 * f)); C.append((c * (1 - w) + a2 * w) * (1 + .14 * g))
    mesh(V, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)[::-1] for i in range(m) for k in range(n)], mat('#ffffff', 1, vcol=True), cols=C)


def cloth(a, b, drop, wave=.03, n=14, rows=7, out=1):
    """Team cloth hung over a line from a to b, with a pale border."""
    a, b = Vector(a), Vector(b); s = (b - a).normalized().cross(UPZ) * out; V = []; p = lambda t, f: a.lerp(b, t) - UPZ * (.05 * math.sin(math.pi * t) + drop * f) + s * (wave * math.sin(t * 19) * f + .02)
    for i in range(n + 1):
        for j in range(rows + 1): V.append(p(i / n, j / rows))
    w = rows + 1; mesh(V, [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n) for j in range(rows)], mat(TEAM, .8))
    tube([p(i / n, .90) + s * .006 for i in range(n + 1)], .012, mat('#f0dca8', .9), seg=6)


def flag(x, y, h, L=.50, w=.34, z=0.):
    """Swallow-tailed team pennant on a bamboo pole."""
    rod((x, y, z), (x, y, z + h), .024, mat('#a5793f', .7, noise=.2), r2=.018); ball(.036, mat('#d8a23a', .3, .75), None, (x, y, z + h + .02)); V = []; n, m = 14, 6
    for i in range(n + 1):
        for j in range(m + 1): t, f = i / n, j / m; V.append((x + L * t * (1 - .24 * (t > .55) * (t - .55) / .45 * (1 - abs(2 * f - 1))), y - .02 - .03 * math.sin(t * 6), z + h - .04 - w * f * (1 - .15 * t) + .10 * t + .02 * math.sin(t * 7)))
    mesh(V, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)], mat(TEAM, .8))


def heap(x, y, r, h, cols, n, s=.022, z=.02, flat_=1.):
    """Low heap of grain, chillies or the like."""
    m = [mat(c, .75) for c in cols]
    for k in range(n): a, q = rnd.uniform(0, tau), r * rnd.random() ** .55; ball(s * rnd.uniform(.8, 1.2), rnd.choice(m), None, (x + q * math.cos(a), y + q * math.sin(a), z + h * (1 - (q / r) ** 2)), (1.7 * flat_, .75, .7), (0, 0, rnd.uniform(0, 180)), seg=6)


def mat_on_ground(x, y, w, d, an=0.):
    """Woven reed mat in two tones."""
    V, F, C = [], [], []; nx, ny = int(w / .055), int(d / .055); a, b = lin('#d3b276'), lin('#b8935a')
    for i in range(nx):
        for j in range(ny):
            i0 = len(V); V += [(-w / 2 + w * (i + p) / nx, -d / 2 + d * (j + q) / ny, 0) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); C += [lin('#8a4a2a') if i in (0, nx - 1) else (a if (i + j) % 2 else b)] * 4
    mesh(V, F, mat('#ffffff', .95, vcol=True), None, (x, y, .022), (0, 0, an), cols=C, smooth=False)


def quern(x, y):
    st = mat('#8f887c', .9, noise=.22, scale=9, bump=.6); loft([(0, .17, .17), (.05, .18, .18), (.09, .16, .16)], st, None, (x, y, .01), sub=2); loft([(0, .125, .125), (.06, .13, .13), (.09, .10, .10)], mat('#a39c8e', .9, noise=.2, scale=9), None, (x, y, .10), sub=2)
    ball(.03, mat('#2a1d12', 1), None, (x, y, .195), (1, 1, .3), seg=8); rod((x + .08, y - .05, .17), (x + .08, y - .05, .30), .017, woods()[0])


def basket(x, y, r, h, fill, z=.01):
    tw = [mat(c, .9) for c in ('#b58a4e', '#95693a')]; n = 5; loft([(0, r * .72, r * .72), (h * .5, r * .95, r * .95), (h, r, r)], tw[1], None, (x, y, z), seg=20, sub=2)
    for k in range(n): q = r * (.75 + .28 * math.sin(1.5 * k / (n - 1))); tube([(x + (q + .010 * (-1) ** (i + k)) * math.cos(tau * i / 20), y + (q + .010 * (-1) ** (i + k)) * math.sin(tau * i / 20), z + .02 + (h - .02) * k / (n - 1)) for i in range(20)], .017, tw[k % 2], closed=True, seg=6)
    ball(r * .92, mat(fill, .9, noise=.3, scale=40), None, (x, y, z + h * .97), (1, 1, .38), seg=16)


def cot(x, y, w, L, h=.30):
    """Rope-strung cot lying along Y, with a folded team cloth at its head."""
    wd = woods()[0]; leg = mat('#93602f', .75, noise=.2)
    for sx in (-1, 1):
        for sy in (-1, 1): loft([(0, .024, .024), (.07, .034, .034), (.12, .022, .022), (h * .8, .036, .036), (h + .05, .034, .034), (h + .09, .018, .018)], leg, None, (x + sx * w / 2, y + sy * L / 2, 0), seg=8, sub=2)
        rod((x + sx * w / 2, y - L / 2, h), (x + sx * w / 2, y + L / 2, h), .026, wd)
    for sy in (-1, 1): rod((x - w / 2, y + sy * L / 2, h), (x + w / 2, y + sy * L / 2, h), .026, wd)
    V, F, C = [], [], []; nx, ny = 7, int(L / .058); a, b = lin('#e2cc98'), lin('#b3935c')
    for i in range(nx):
        for j in range(ny):
            i0 = len(V); g = lambda p, q: (x - w / 2 + w * (i + p) / nx, y - L / 2 + L * (j + q) / ny, h + .01 - .035 * math.sin(math.pi * (i + p) / nx) * math.sin(math.pi * (j + q) / ny)); V += [g(0, 0), g(1, 0), g(1, 1), g(0, 1)]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); C += [a if (i // 1 + j) % 2 else b] * 4
    mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)
    for k in range(2): box(w * .82, .24 - .02 * k, .045, (x, y + L * .30, h + .03 + .046 * k), mat(TEAM, .8), jitter=.008)


def logs(x, y, L, rows, an=0., r=.045):
    j = joint(None, (x, y, 0)); j.rotation_euler = (0, 0, R(an)); bark = [mat(c, .9, noise=.3, scale=14) for c in ('#7a4d28', '#64401f', '#8a5a32')]; cut = mat('#d8b27a', .9)
    for q, c in enumerate(rows):
        for k in range(c):
            yy = (k - (c - 1) / 2) * r * 2.05 + rnd.uniform(-.004, .004); z = r + .01 + q * r * 1.75; e = L / 2 + rnd.uniform(-.03, .03); rr = r * rnd.uniform(.85, 1.05); rod((-L / 2, yy, z), (e, yy, z), rr, bark[(k + q) % 3], j); ball(rr * .80, cut, j, (e + .002, yy, z), (.2, 1, 1), seg=10)


def creeper(at, paths, gourds, leaves, foot):
    """Gourd vine climbing from the ground at foot and trained over a roof: paths of (q, t), the first starting at the eaves."""
    vine = mat('#5d6a2c', .9); green = [mat(c, .85) for c in ('#4b6b2b', '#5a7d33', '#3b5a25', '#6f8f3e')]
    def leaf(p, s, N):
        a = N.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), .1))).normalized(); b = N.cross(a)
        mesh([p + a * s * 1.25, p + b * s * .95 + a * s * .1, p - a * s * .7, p - b * s * .95 + a * s * .1, p + N * .012], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], rnd.choice(green), smooth=False)
    for i, path in enumerate(paths):
        Q = [Vector(p) for p in spline([tuple(on(at, q, t, .125)) for q, t in path], 6)]; tube(Q, .013, vine, seg=6); n = len(Q)
        for k in range(leaves if i == 0 else leaves * 2 // 3):
            f = rnd.random() ** 1.3; p = Q[int(f * n)]; w = .13 * (1 - .6 * f); leaf(p + Vector((rnd.uniform(-w, w), rnd.uniform(-.7, .7) * w, rnd.uniform(-.6, .6) * w)) + Vector((-.01, -.02, .03)), rnd.uniform(.038, .06), Vector((rnd.uniform(-.1, .5), -.6 + rnd.uniform(-.3, .3), .9)).normalized())
        if i == 0:
            top = Q[0]; low = Vector((*foot, .02)); S = [low.lerp(top, k / 12) + Vector((.018 * math.sin(k * 1.9), -.018 * math.cos(k * 1.9), 0)) for k in range(13)]; tube(S, .014, vine, seg=6)
            for k in range(26): leaf(low.lerp(top, rnd.random() ** .7) + Vector((rnd.uniform(-.05, .06), rnd.uniform(-.06, .03), 0)), rnd.uniform(.03, .048), Vector((.5, -.7, .5 + rnd.uniform(-.2, .4))).normalized())
    for q, t, s in gourds: p = on(at, q, t, .15); loft([(-.11 * s, .03, .03), (-.06 * s, .085 * s, .085 * s), (.01 * s, .070 * s, .070 * s), (.07 * s, .040 * s, .040 * s), (.14 * s, .022, .022)], mat('#a9b765', .6, noise=.2, scale=8), None, p, (22, 14, 0), seg=14)


# ------------------------------------------------------------------ the houses
def house():
    """Hipped farmhouse with a deep front veranda."""
    wood, dark = woods(); x0, x1, y0, y1, zf, zt = -1.0, .72, -.54, .88, .14, 1.54; L, D = x1 - x0, y1 - y0; cx = (x0 + x1) / 2; yp = -.90       # wall planes, floor, wall top, post line
    ground(1.12, 1.08, .05, -.05); earth = mat('#94704a', .95, noise=.22, scale=6, bump=.6)
    loft([(0, L / 2 + .11, 1.03), (.07, L / 2 + .09, 1.01), (zf, L / 2 + .07, .99)], earth, None, (cx, -.03, 0), sq=12, seg=56, sub=2); box(L + .02, .34, .012, (cx, -.76, zf + .004), mat('#b99463', .95, noise=.16, scale=5))
    box(L - .03, D - .03, zt - zf, (cx, (y0 + y1) / 2, (zf + zt) / 2), mat('#6b4a2a', 1))
    band = '#a5502f'; du = .88       # the door's place along the front wall
    front = line(0, L, .27) + zigzag(.02, du - .32, .10, .10, 5) + zigzag(du + .32, L - .02, .10, .10, 4) + sprig(.27, .36, .40, col=band) + sprig(L - .27, .36, .40, col=band)
    plaster(flat((x0, y0, zf), (1, 0, 0), (0, -1, 0)), L, zt - zf, '#ecd2a0', front, [crack(.50, 1.0, 8)], dado=(.25, band), seed=3)
    side = line(0, D, .27) + zigzag(.04, D - .04, .10, .10, 9) + sprig(.20, .37, .44, col=band) + sprig(1.20, .37, .44, col=band) + dots(.40, 1.0, .40, 7, band)
    plaster(flat((x1, y0, zf), (0, 1, 0), (1, 0, 0)), D, zt - zf, '#ecd2a0', side, [crack(.93, 1.02, 7), crack(.34, .56, 5)], dado=(.25, band), seed=8, shade=.55)
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x1, .22)): rod((x, y, zf - .02), (x, y, zt + .04), .046, wood, r2=.038)
    # veranda
    for k, x in enumerate((x0 + .02, -.42, .20, x1)): post(x, yp, zf, 1.44, .048, [(1, 0)] * (k < 3) + [(-1, 0)] * (k > 0))
    box(L + .22, .085, .085, (cx, yp, 1.48), wood); box(.085, 1.96, .085, (x1 + .01, -.02, 1.50), wood)
    for k in range(12): x = x0 - .06 + k * (L + .12) / 11; rod((x, y0, 1.60), (x, yp - .17, 1.44), .020, wood, seg=6)
    for k in range(9): y = -.80 + k * 1.7 / 8; rod((x1, y, 1.58), (x1 + .24, y, 1.46), .020, wood, seg=6)
    # door ajar, frame with a carved lintel, steps
    dx = x0 + du; box(.42, .04, 1.14, (dx, y0 - .008, zf + .57), dark)
    for s in (-.24, .24): box(.075, .11, 1.18, (dx + s, y0 - .02, zf + .59), wood)
    box(.66, .13, .09, (dx, y0 - .03, zf + 1.20), wood)
    dj = joint(None, (dx - .20, y0 - .05, zf + .01)); dj.rotation_euler = (0, 0, R(-34)); planks(dj, .40, 1.10, 4, -1)
    st = mat('#a99a80', .9, noise=.2, scale=8, bump=.5); box(.58, .17, .07, (dx, -1.09, .035), st, jitter=.012); box(.50, .10, .11, (dx, -1.03, .055), mat('#b8a98e', .9, noise=.2, scale=8), jitter=.008)
    lattice((x1, .06 + .02, zf + .78), 'y', .30, .34, 3, 3, 1)
    # roof
    at = hip(cx, -.02, L / 2 + .33, 1.14, .42, 1.46, 2.66); ft = .74
    thatch(at, 4, closed=True, seed=2, patches=[(.42, .665, .13, .035), (.63, .97, .11, .05)])
    ridge([at(1, 0) + (at(1, .5) - at(1, 0)) * (k / 8 * 1.2 - .1) + UPZ * (.055 + .03 * abs(k - 4) / 4) for k in range(9)], .085, 5)
    tube([on(at, .80, k / 60, .10) for k in range(60)], .017, mat('#b9924e', .6), closed=True, seg=6)
    creeper(at, [[(0, .875), (.12, .862), (.26, .845), (.40, .820), (.55, .81)], [(.14, .862), (.22, .885), (.34, .90)], [(.22, .85), (.28, .815), (.30, .785)]], [(.17, .832, 1.15), (.37, .855, 1.0), (.23, .905, .9)], 60, (x1 + .07, yp - .04))
    cot(.98, .30, .30, .84); pot(.40, -1.08, 1.05); pot(.64, -1.08, .85, RUST); pot(.53, -1.22, .62, band=False)
    basket(-.66, -1.12, .135, .13, '#d9b866'); flag(-1.12, -1.24, 2.02, .56, .38)


def house2():
    """Round red-earth hut with a tall cone of thatch, a raised grain store and a woven fence."""
    wood, dark = woods(); twig = mat('#8a6238', .9, noise=.3, scale=16); rope = mat('#5e3b1d', .9); bam = mat('#b9924e', .6, noise=.2, scale=6)
    cx, cy, r, z0, h = -.22, .06, .72, .12, 1.28; O = lambda a, q, z: (cx + q * math.cos(R(a)), cy + q * math.sin(R(a)), z)
    ground(1.12, 1.10, -.02, -.06); loft([(0, r + .15, r + .15), (.09, r + .13, r + .13), (z0, r + .10, r + .10)], mat('#94704a', .95, noise=.25, scale=6, bump=.8), None, (cx, cy, 0), seg=40, sub=2)
    loft([(z0, r - .03, r - .03), (z0 + h, r - .05, r - .05)], mat('#6b4a2a', 1), None, (cx, cy, 0), seg=40, sub=1)
    D, P = -72, -14        # door and window directions
    A0, span = -165, 215; W = R(span) * r; U = lambda a: R(a - A0) * r
    def wall(u, z, e): a = R(A0) + u / r; q = r - .03 * z / h + e; return np.stack([cx + q * np.cos(a), cy + q * np.sin(a), z0 + z], -1)
    cream = '#ead0a0'; art = line(0, W, .24, cream) + line(0, W, .86, cream) + line(0, W, .94, cream) + zigzag(0, W, .10, .10, 22, cream)
    for a in (-128, -106, -44, 15, 34): art += sprig(U(a), .33, .36, col=cream)
    for a in (-117, -34, 25): art += lozenge(U(a), .46, .055, cream)
    plaster(wall, W, h, '#b4683c', art, [crack(U(-50), 1.12, 6), crack(U(8), .84, 6)], dado=(.225, '#7d3f24'), seed=5, tex=1.15)
    for a in (-128 + 11, -96, -48, -24 - 8, 5, 42):
        if a in (-96, -48, 5, 42): rod(O(a, r + .012, z0 - .03), O(a, r - .01, z0 + h + .03), .036, wood, r2=.030)
    j = joint(None, O(D, r - .02, z0)); j.rotation_euler = (0, 0, R(D + 90))     # in here -Y is outwards
    box(.44, .10, 1.13, (0, 0, .565), dark, j)
    for x in (-.25, .25): box(.075, .15, 1.17, (x, -.02, .585), wood, j)
    box(.68, .17, .085, (0, -.02, 1.17), wood, j); st = mat('#a99a80', .9, noise=.2, scale=8, bump=.5); box(.62, .24, .09, (0, -.22, -.07), st, j, jitter=.012); box(.50, .14, .08, (0, -.12, -.01), mat('#b8a98e', .9, noise=.2, scale=8), j)
    # woven bamboo door leaf, standing open
    k = joint(j, (-.21, -.07, .02)); k.rotation_euler = (0, 0, R(-28)); V, F, C = [], [], []; nx, nz, w, hh = 7, 18, .37, 1.06; a_, b_ = lin('#c79f5c'), lin('#94693a')
    for i in range(nx):
        for q in range(nz):
            i0 = len(V); e = -.022 - .008 * ((i + q) % 2); V += [(w * (i + p) / nx, e, hh * (q + s) / nz) for p, s in ((0, 0), (1, 0), (1, 1), (0, 1))]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); C += [a_ if (i + q) % 2 else b_] * 4
    mesh(V, F, mat('#ffffff', .9, vcol=True), k, cols=C, smooth=False); box(w, .03, hh, (w / 2, 0, hh / 2), wood, k)
    for x in (.015, w - .015): rod((x, -.03, 0), (x, -.03, hh + .02), .020, bam, k, seg=8)
    for z in (.02, hh / 2, hh): rod((0, -.038, z), (w, -.038, z), .018, bam, k, seg=8)
    # round window with laths
    c = Vector(O(P, r + .0, z0 + .62)); d = Vector((-math.sin(R(P)), math.cos(R(P)), 0)); o = Vector((math.cos(R(P)), math.sin(R(P)), 0)); q = .165
    mesh([c + o * .016] + [c + o * .010 + d * q * math.cos(tau * i / 24) + UPZ * q * math.sin(tau * i / 24) for i in range(24)], [(0, i + 1, (i + 1) % 24 + 1) for i in range(24)], dark, smooth=False)
    for g, rr, m in ((q + .015, .030, wood),): tube([c + o * .022 + d * g * math.cos(tau * i / 24) + UPZ * g * math.sin(tau * i / 24) for i in range(24)], rr, m, closed=True)
    for e in (-.085, 0, .085): s = math.sqrt(q * q - e * e); rod(c + o * .030 + d * e - UPZ * s, c + o * .030 + d * e + UPZ * s, .013, bam, seg=6); rod(c + o * .034 + UPZ * e - d * s, c + o * .034 + UPZ * e + d * s, .013, bam, seg=6)
    # roof
    ez, tz = z0 + h - .06, 2.66; tube([O(a, r + .10, z0 + h + .03) for a in range(0, 360, 15)], .032, wood, closed=True)
    for a in range(0, 360, 15): rod(O(a, r - .02, z0 + h + .12), O(a, r + .17, ez + .02), .022, wood, seg=6)
    at = cone((cx, cy), r + .23, ez, tz, .09); thatch(at, 5, closed=True, seed=4, patches=[(.30, .86, .13, .05)], grey=.12)
    for q_ in (.86, .72): tube([on(at, q_, i / 40, .105) for i in range(40)], .016, bam, closed=True, seg=6)
    # bound tuft
    V, F, C = [], [], []
    for i in range(220):
        a = rnd.uniform(0, tau); s = rnd.uniform(.35, 1); c0 = Vector((cx, cy, tz)); e = Vector((math.cos(a), math.sin(a), 0)); w = e.cross(UPZ) * .009; pts = [(.15 * s, -.16), (.075 * s, .04), (.12 * s, .20 + rnd.uniform(-.05, .05))]; c = (GOLD if rnd.random() < .5 else BROWN)[rnd.randrange(3)] * rnd.uniform(.8, 1.2)
        for (r0, h0), (r1, h1) in zip(pts, pts[1:]): i0 = len(V); p, q_ = c0 + e * r0 + UPZ * h0, c0 + e * r1 + UPZ * h1; V += [p - w, p + w, q_ + w, q_ - w]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); C += [c] * 4
    mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)
    for z in (tz + .02, tz + .055): tube([(cx + .088 * math.cos(a), cy + .088 * math.sin(a), z) for a in (.449 * i for i in range(14))], .018, rope, closed=True)
    # grain store on legs
    sx, sy = .70, .62; q = .27
    for a in (45, 135, 225, 315): rod((sx + .2 * math.cos(R(a)), sy + .2 * math.sin(R(a)), 0), (sx + .2 * math.cos(R(a)), sy + .2 * math.sin(R(a)), .30), .034, wood)
    loft([(.27, q + .05, q + .05), (.32, q + .05, q + .05)], wood, None, (sx, sy, 0), sub=1); loft([(.30, q - .04, q - .04), (.45, q, q), (.80, q, q), (.92, q - .03, q - .03)], twig, None, (sx, sy, 0), seg=28)
    for k in range(9): tube([(sx + (q + .010 + .010 * (-1) ** (i + k)) * math.cos(.2618 * i), sy + (q + .010 + .010 * (-1) ** (i + k)) * math.sin(.2618 * i), .36 + k * .058) for i in range(24)], .019, mat(['#b0834c', '#8f6538', '#a0743f'][k % 3], .9), closed=True, seg=6)
    sat = cone((sx, sy), q + .16, .86, 1.44, .06, .01); thatch(sat, 3, .07, closed=True, seed=6, eave=.06, grey=.2, rows=5); ball(.05, rope, None, (sx, sy, 1.47))
    # woven fence round the front corner, cloth over it
    F = [(.94, .16), (.94, -.14), (.94, -.44), (.92, -.74), (.80, -.90), (.52, -.94), (.24, -.94)]; pts = [Vector((x, y, 0)) for x, y in F]
    for i, p in enumerate(pts): rod(p, p + UPZ * (.44 + .03 * (i % 2)), .026, wood, r2=.02)
    for k in range(7):
        V = []
        for i in range(len(pts) - 1): s = (pts[i + 1] - pts[i]).normalized().cross(UPZ) * .030 * (-1) ** k; V += [pts[i] + s * (-1) ** i + UPZ * (.06 + k * .050 + rnd.uniform(-.008, .008)), pts[i].lerp(pts[i + 1], .5) + UPZ * (.06 + k * .050)]
        tube([tuple(v) for v in V + [pts[-1] + UPZ * (.06 + k * .05)]], .023, mat(['#a87c48', '#8f6538', '#9a7040', '#7d5830'][k % 4], .9, noise=.2, scale=14), seg=6)
    cloth((1.0, -.40, .45), (1.0, .06, .45), .33, .010)
    pot(.66, -.58, 1.15); pot(.42, -.72, .9, RUST)
    mat_on_ground(-.42, -1.03, .50, .30, 0); heap(-.42, -1.03, .16, .035, ('#8e2a14', '#74200f', '#a83c1a', '#b8742a'), 80); flag(-1.02, -.90, 2.02, .56, .38)


def house3():
    """Oblong mud-brick house under a barrel of thatch, its plaster half fallen, with a walled yard."""
    brick = [np.array(lin(c)) for c in ('#b9804c', '#ab7342', '#c48d58', '#a1693c')]; wood, dark = woods(); rope = mat('#5e3b1d', .9); lime = mat('#b98c5c', .95, noise=.25, scale=5, bump=.6)
    X, Y, cy, z0, h = .84, .52, .36, .10, 1.10; fy, fx = cy - Y, X
    ground(1.12, 1.10, .04, -.04); box(2 * X + .16, 2 * Y + .16, z0, (0, cy, z0 / 2), mat('#8d6b49', .95, noise=.25, scale=6, bump=.8)); V, F, C = [], [], []
    def bricks(a, b, z, top, out, bw=.17, bh=.085, depth=.05):      # courses of mud bricks with recessed joints
        a, b = Vector(a), Vector(b); L = (b - a).length; d = (b - a) / L; o = Vector(out); row = 0
        while z < (top if not callable(top) else 9):
            x = -(row % 2) * bw / 2; any_ = False
            while x < L:
                p, q = max(0, x) + .007, min(L, x + bw) - .007
                if q - p > .02 and (not callable(top) or top((p + q) / 2, z + bh)):
                    any_ = True; g = rnd.choice(brick); k = rnd.uniform(.85, 1.12) * (.62 + .38 * min(1, (z - z0) / .28)); e = o * rnd.uniform(-.008, .008); i0 = len(V); lo, hi = UPZ * (z + .006), UPZ * (z + bh - .006)
                    V.extend([a + d * p + lo + e, a + d * q + lo + e, a + d * q + hi + e, a + d * p + hi + e] + [a + d * p + lo - o * depth, a + d * q + lo - o * depth, a + d * q + hi - o * depth, a + d * p + hi - o * depth]); F.extend([(i0, i0 + 1, i0 + 2, i0 + 3), (i0 + 3, i0 + 2, i0 + 6, i0 + 7), (i0 + 1, i0 + 5, i0 + 6, i0 + 2), (i0, i0 + 3, i0 + 7, i0 + 4), (i0, i0 + 4, i0 + 5, i0 + 1)]); C.extend([g * k] * 8)
                x += bw
            z += bh; row += 1
            if callable(top) and not any_: break
    mortar = mat('#7d5a38', 1); box(2 * X - .03, 2 * Y - .03, h, (0, cy, z0 + h / 2), mortar)
    # the roof: a pointed barrel along X, its ridge dipping in the middle
    ez, rz, ry = z0 + h - .06, 2.22, Y + .16
    def arch(u, x, w=ry):      # u from -1 (front eave) to 1 (back eave)
        s = (x / (X + .16)) ** 2; k = 1 - abs(u); prof = math.sin(math.pi / 2 * k) ** .80 * .93 + .07 * k
        return Vector((x, cy + math.copysign(w * math.sin(math.pi / 2 * abs(u)), u), ez + (rz - ez + .13 * s) * prof + .02 * math.sin(x * 4) * k))
    xe = X + .16; inside = lambda y, z: z < arch(math.asin(min(1, abs(y - Y) / ry)) / (math.pi / 2), X).z - .07
    bricks((-X, fy, 0), (X, fy, 0), z0, z0 + h, (0, -1, 0)); bricks((X, fy, 0), (X, cy + Y, 0), z0, inside, (1, 0, 0)); mesh(V, F, mat('#ffffff', .95, noise=.14, scale=8, bump=.4, vcol=True), cols=C, smooth=False)
    gable = [arch(-1 + 2 * k / 24, X - .03) - UPZ * .06 for k in range(25)]; mesh([(X - .03, cy, z0)] + gable, [(0, k + 1, k + 2) for k in range(24)], mortar, smooth=False)
    # plaster still holding on the gable and part of the long wall
    G = 2 * Y; ragged = lambda u, z, s: .10 * mnoise.noise((u * 5, z * 5, s)) + .05 * mnoise.noise((u * 14, z * 14, s))
    gone = lambda u, z: not inside(u, z + z0 + .02) or (u - .02) ** 2 * 1.5 + (z - .30) ** 2 * 2.2 < .075 + .5 * ragged(u, z, 1) or z > .98 + 1.6 * ragged(u, z, 4) and u > .50
    art = line(0, G, .27) + zigzag(.0, .20, .10, .10, 2) + zigzag(.78, G, .10, .10, 3) + sprig(.90, .36, .42) + sprig(.12, .72, .22, 3, .07) + [([(Y - .04 + .40 * math.cos(a), 1.12 + .27 * math.sin(a)) for a in (math.pi * i / 16 for i in range(17))], LW, WHITE)] + dots(.20, .76, 1.20, 2)
    plaster(flat((X + .012, fy, z0), (0, 1, 0), (1, 0, 0)), G, 1.95, '#e6c896', art, [crack(.86, 1.06, 6)], dado=(.25, '#a5502f'), seed=4, holes=gone, shade=0.)
    gone = lambda u, z: (u - 1.30) ** 2 + (z - .35) ** 2 * 1.4 < .09 + .8 * ragged(u, z, 2) or (u - .3) ** 2 + (z - .2) ** 2 * 2 < .03 + .5 * ragged(u, z, 3)
    plaster(flat((-X, fy - .012, z0), (1, 0, 0), (0, -1, 0)), 2 * X, h, '#e6c896', line(0, 2 * X, .27), [crack(.75, .9, 6)], dado=(.25, '#a5502f'), seed=6, holes=gone)
    thatch(lambda q, t: arch(-1 + q, -xe + 2 * xe * t), 4, .125, seed=3, patches=[(.38, .30, .12, .13)], grey=.05); thatch(lambda q, t: arch(1 - q, xe - 2 * xe * t), 3, seed=9, rows=4, gap=.022)
    # rolled straw edge bound with rope, timber arch and purlin ends below
    V, F, C = [], [], []; edge = lambda f, dx=0., dz=0.: arch(-1 + 2 * f, xe + .02 + dx) + UPZ * dz; tube([edge(k / 28, 0, .03) for k in range(29)], .070, mat('#8f6b34', .95))
    for _ in range(900):
        f = rnd.uniform(.01, .95); p, q = edge(f, 0, .03), edge(f + .045, 0, .03); d = (q - p).normalized(); s = d.cross(Vector((1, 0, 0))); a = rnd.uniform(-1.3, 2.0); o = Vector((1, 0, 0)) * math.cos(a) - s * math.sin(a); w = d.cross(o) * .008; c = (GOLD if rnd.random() < .65 else BROWN)[rnd.randrange(3)] * rnd.uniform(.85, 1.15); i0 = len(V)
        A, B = p + o * rnd.uniform(.070, .084), q + o * .070; V += [A - w, A + w, B + w, B - w]; F.append((i0, i0 + 1, i0 + 2, i0 + 3)); C += [c] * 4
    mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)
    for k in range(9): p = edge((k + .5) / 9, 0, .03); q = edge((k + .5) / 9 + .01, 0, .03); s = (q - p).normalized().cross(Vector((1, 0, 0))); tube([p + Vector((.088 * math.cos(a), 0, 0)) + s * .088 * math.sin(a) for a in (.6283 * i for i in range(10))], .015, rope, closed=True, seg=6)
    tube([edge(k / 28, -.10, -.08) for k in range(29)], .036, wood)
    for k in range(1, 8): p = arch(-1 + 2 * k / 8, X); rod(p - UPZ * .10 - Vector((.05, 0, 0)), p + Vector((.15, 0, -.10)), .024, wood)
    ridge([arch(0, -xe - .06 + (2 * xe + .12) * k / 12) + UPZ * .11 for k in range(13)], .090, 7)
    # door in the gable end
    dy = cy - .04; box(.06, .42, 1.12, (fx + .01, dy, z0 + .56), dark)
    for y in (-.25, .25): box(.13, .08, 1.17, (fx + .03, dy + y, z0 + .585), wood)
    box(.16, .72, .09, (fx + .03, dy, z0 + 1.19), wood); box(.12, .78, .035, (fx + .05, dy, z0 + 1.25), mat('#8a5b35', .8, noise=.25)); box(.20, .60, .09, (fx + .16, dy, .055), mat('#b8a98e', .9, noise=.2, scale=8, bump=.5), jitter=.01)
    dj = joint(None, (fx + .07, dy + .20, z0 + .02)); dj.rotation_euler = (0, 0, R(-90 + 30)); planks(dj, .40, 1.08, 4, 1)
    lattice((fx + .012, dy, 1.62), 'y', .20, .16, 2, 2, 1); lattice((-.42, fy - .012, z0 + .60), 'x', .30, .34, 3, 3, -1); lattice((.36, fy - .012, z0 + .60), 'x', .30, .34, 3, 3, -1)
    # low yard wall with a rounded top, worn and patched
    def wall(a, b, hh, seed, w=.12):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length + w; e = d.normalized(); o = Vector((e.y, -e.x, 0)); s = a - e * w / 2; an = math.degrees(math.atan2(d.y, d.x)); c = (a + b) / 2
        box(L - .02, w - .02, hh, (c.x, c.y, hh / 2), mat('#a87848', .95), None, (0, 0, an))
        if o.x > .5 or o.y < -.5: plaster(flat(s + o * w / 2, e, o), L, hh, '#c08c58', line(0, L, .19, '#e8d3a4'), [crack(L * .6, hh, 4)], .16, seed=seed)
        n = 12; tube([tuple(s + e * L * k / n + UPZ * (hh + .008 * math.sin(k * 1.7 + seed))) for k in range(n + 1)], [.052] + [.074 + .005 * math.sin(k * 2.3) for k in range(1, n)] + [.052], lime, seg=10); ball(.052, lime, None, s + UPZ * hh); ball(.052, lime, None, s + e * L + UPZ * hh)
    wall((-.92, -.92, 0), (-.92, -.26, 0), .33, 1, .11); wall((-.92, -.92, 0), (.12, -.92, 0), .34, 2); wall((.93, -.92, 0), (.93, -.50, 0), .33, 3, .11); wall((.68, -.92, 0), (.93, -.92, 0), .34, 4)
    # washing line, grain jar with a wooden lid, pots, firewood
    for x in (-.84, .10): rod((x, -.62, 0), (x, -.62, 1.06), .026, wood, r2=.02)
    tube([(-.84 + .94 * k / 8, -.62, 1.02 - .05 * math.sin(math.pi * k / 8)) for k in range(9)], .012, rope); cloth((-.74, -.62, 1.02), (-.16, -.62, 1.02), .50, .035)
    jx, jy = .60, -.45; loft([(0, .12, .12), (.12, .21, .21), (.34, .24, .24), (.54, .17, .17), (.60, .12, .12), (.66, .15, .15)], mat('#a8602f', .7, noise=.2, scale=6), None, (jx, jy, .01)); loft([(0, .15, .15), (.03, .16, .16), (.06, .03, .03), (.10, .035, .035)], wood, None, (jx, jy, .67))
    for z, q in ((.26, .238), (.42, .226)): tube([(jx + q * math.cos(a), jy + q * math.sin(a), z) for a in (tau * i / 24 for i in range(24))], .010, mat(WHITE, .9), closed=True)
    tube([(jx + (.243 - .008 * (i % 2)) * math.cos(tau * i / 24), jy + (.243 - .008 * (i % 2)) * math.sin(tau * i / 24), .31 + .06 * (i % 2)) for i in range(24)], .009, mat(WHITE, .9), closed=True)
    pot(.34, -.62, .95, RUST); quern(-.34, -1.10); logs(1.0, .80 - .02, .26, (3, 2), 0)


if __name__ == '__main__': run({'house': dict(fn=house, size=2, up=170, side=120), 'house2': dict(fn=house2, size=2, up=170, side=110), 'house3': dict(fn=house3, size=2, up=170, side=130)})
