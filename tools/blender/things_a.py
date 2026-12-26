"""Things for the campaign map, first half (see objects.py): porus, chandragupta, pulakeshin, naiki, prithviraj, hammir, krishnadevaraya."""
from objects import *


def buti(x, y):
    """A small flower on its stem with two leaves, in a cell from -1 to 1; 1 where it is, 2 for the heart."""
    r, a = np.hypot(x, y - .28), np.arctan2(y - .28, x); m = (r < .40 * (.72 + .28 * np.cos(5 * (a - math.pi / 2)))) * 1.; m = np.maximum(m, (np.abs(x) < .055) & (y < 0) & (y > -.82))
    for f in (-1, 1): p, q = (x * f - .26) * .7 + (y + .42) * .7, -(x * f - .26) * .7 + (y + .42) * .7; m = np.maximum(m, (p / .33) ** 2 + (q / .12) ** 2 < 1)
    return np.where(r < .12, 2., m)
def cells(x, y, wx, wy, brick=True):
    j = np.floor(y / wy); xx = x / wx + (.5 * (j % 2) if brick else 0); return (xx % 1) * 2 - 1, (y / wy % 1) * 2 - 1
def box(t, lo, hi, stuff, M=None, bevel=.015, wear=.6):
    (a, b, c), (d, e, f) = lo, hi; return t.slab([(a, b), (d, b), (d, e), (a, e)], f - c, stuff, (np.eye(4) if M is None else M) @ move(0, 0, (c + f) / 2), wear, bevel, soft=False)
def ring(t, c, r, w, stuff, M=None, n=40, flat=1.): M = np.eye(4) if M is None else M; t.tube([np.array(c) + V(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, TAU, n, endpoint=False)], w, stuff, n=12, sub=2, closed=True, M=M, flat=flat)
def bell(t, top, s, stuff=BRASS):
    x, y, z = top; M = move(x, y, z) @ scale(s); t.lathe([(.02, .0), (.16, -.02), (.30, -.10), (.36, -.30), (.40, -.62), (.50, -.86), (.62, -.98), (.60, -1.02), (.50, -.97), (.42, -.80)], stuff, n=60, M=M); [ring(t, (0, 0, h), r, .022, GOLD, M) for h, r in ((-.36, .375), (-.42, .382), (-.80, .475))]; t.ball((0, 0, -1.03), .12, IRON, M); t.tube([(0, 0, -.2), (0, 0, -1)], .03, IRON, M=M, sub=2); t.tube([(.10 * math.cos(a), 0, .09 + .10 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)], .035, stuff, sub=2, closed=True, M=M)
def chain(t, a, b, n, r, stuff, sag=0.):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L
    for i in range(n): f = (i + .5) / n; c = a + (b - a) * f - V(0, 0, sag * 4 * f * (1 - f)); u = np.cross(d, V(0, 1, 0) if i % 2 else V(1, 0, 0)); u /= np.linalg.norm(u) + 1e-9; h = L / n * .72; t.tube([c + d * h * math.cos(q) + u * h * .58 * math.sin(q) for q in np.linspace(0, TAU, 16, endpoint=False)], r, stuff, n=8, sub=2, closed=True)


def porus(t):
    """Brow armour of a war elephant: beaten bronze, two swellings for the forehead, plates that lie over each other down the trunk, red edging and a bell."""
    nv, nu = 620, 420; v = np.linspace(0, 1, nv)[:, None]; u = np.linspace(-1, 1, nu)[None]; w = np.interp(v, *zip(*even(spline([(0, .78), (.06, .98), (.16, 1.08), (.28, 1.02), (.37, .84), (.45, .58), (.58, .42), (.75, .34), (.90, .27), (.97, .20), (1., .10)], 12), 300))); top = .10 * np.cos(u * math.pi * 2) * np.clip(1 - v / .14, 0, 1) - .07 * np.abs(u) ** 3 * np.clip(1 - v / .2, 0, 1); x = u * w; z = 1.7 - 3.5 * v + top
    y = .52 * np.abs(x) ** 2.1 / 1.0 - .26 * (np.exp(-((x - .46) / .34) ** 2) + np.exp(-((x + .46) / .34) ** 2)) * np.exp(-((v - .15) / .13) ** 2) - .30 * np.exp(-((v - .40) / .16) ** 2) + .50 * np.clip(v - .55, 0, 1) ** 1.6 - .34 * np.exp(-((v - 1.02) / .10) ** 2) * 0
    P = np.stack([x, np.broadcast_to(y, x.shape), np.broadcast_to(z, x.shape)], -1); edge = np.minimum((1 - np.abs(u)) * w, np.minimum(v * 3.5 + .0, (1 - v) * 3.5)); rim = np.exp(-((edge - .035) / .020) ** 2); beads = (np.abs(edge - .095) < .022) * (.5 + .5 * np.cos((v * 3.5 + np.abs(u) * (v < .03) * 2) * 90)); k = np.clip((v - .42) / .56, 0, 1); lam = (k * 11) % 1; plates = (v > .42) * (v < .985) * (lam ** 1.5); cutl = (v > .42) * np.exp(-(np.minimum(lam, 1 - lam) / .045) ** 2)
    G = np.maximum(rim > .4, beads > .55) * 1.; H = .030 * rim + .018 * (beads > .5) + .035 * plates - .02 * cutl
    for cx, cy, r0 in ((-.46, .15, .27), (.46, .15, .27)):          # round embossed leaves on both swellings
        dx, dy = x - cx, (v - cy) * 3.5; r = np.hypot(dx, dy); a = np.arctan2(dy, dx); L = r0 * (.70 + .30 * np.abs(np.cos(a * 5))); H = H + .045 * sm((L - r) / .035) + .05 * sm((.075 - r) / .03) - .02 * (np.abs(r - .10) < .012) - .018 * (np.abs(np.sin(a * 5)) < .10) * (r > .11) * (r < L); G = np.maximum(G, (r < .078) | (np.abs(r - L) < .014))
    mid = np.abs(x) < .085; dm = (v > .03) & (v < .40) & mid; q = ((v * 3.5 / .19) % 1) * 2 - 1; dia = dm & (np.abs(x) / .078 + np.abs(q) < 1); H = H + .035 * dia; G = np.maximum(G, dia); H = H + .02 * ((v < .41) & (np.abs(np.abs(x) - .105) < .010)); s2 = (v < .41) & (v > .05) & (np.abs(edge - .20) < .055); H = H + .014 * s2 * leafwork(v * 3.5 * 6, (edge - .145) / .11); G = np.maximum(G, s2 * leafwork(v * 3.5 * 6, (edge - .145) / .11)); hm = noise((nv, nu), 7, 4); H = H + (.0032 * hm + .010 * noise((nv, nu), 30, 6)) * np.clip((.45 - v) / .06, .12, 1)
    for f in (-1, 1): ed_ = np.hypot((x - f * .57) / .150, ((v - .355) * 3.5 + f * (x - f * .57) * .45) / .105); H = H + .035 * np.exp(-((ed_ - 1.12) / .13) ** 2) - .16 * (ed_ < .98); G = np.where((ed_ > 1.0) & (ed_ < 1.24), 1, np.where(ed_ < .98, 0, G)); eye = ed_ < 1.0 if f < 0 else eye | (ed_ < 1.0)
    P2 = raised(P, H * 1.0 if normals(P)[300, 210, 1] < 0 else -H); cc, cm, cr = blend(('#8d5a22', 1, .40), ('#e3ac44', 1, .27), nd.gaussian_filter(G * 1., .7)); cc = np.where(eye[..., None], .002, cc); t.grid(P2, (cc, np.where(eye, 0, cm), np.where(eye, .95, cr)), .8, thick=.03 if normals(P)[300, 210, 1] < 0 else -.03)
    for i in range(12):          # rivets on the trunk plates
        for sd in (-1, 1): vv = .42 + .56 * (i + .45) / 11; r = min(int(vv * nv), nv - 1); c = int((.5 + sd * .36) * nu); t.ball(P2[r, c] + (0, -.012, 0), .022, GOLD, n=12) if vv < .97 else 0
    # red padded edging, a fringe of threads along the brow and below the cheeks
    iu = [(i, 0) for i in range(0, nv, 8)] + [(nv - 1, j) for j in range(0, nu, 14)] + [(i, nu - 1) for i in range(nv - 1, -1, -8)] + [(0, j) for j in range(nu - 1, -1, -8)]; q = np.array([P[i, j] for i, j in iu]) + (0, .035, 0); t.tube(q, .046, ('#a0150d', 0, .85), n=10, sub=2, closed=True)
    for i in range(34, 250, 9):
        for j, sd in ((0, -1), (nu - 1, 1)): p = P[i, j] + (sd * .02, .04, 0); t.tube([p, p + (sd * .045, .0, -.10), p + (sd * .05, .01, -.235)], lambda s: .021 + .012 * s, ('#b01a10', 0, .85) if (i // 9) % 2 else ('#e8dcc0', 0, .85), n=7, sub=4)
    # chain and bell
    a, b = P2[150, 6], P2[150, nu - 7]; e = P2[nv - 1, nu // 2]; bell(t, (e[0], e[1] - .02, e[2] - .10), .46); ring(t, (0, 0, 0), .07, .02, GOLD, move(e[0], e[1] - .02, e[2] - .02) @ turn('x', 90)); return dict(yaw=24, pitch=12)


def feather(t, a, b, w, side, seed=0, bend=.12):
    """A tail feather of the peacock: shaft, loose barbs, the eye."""
    a, b, side = (np.array(q, float) for q in (a, b, side)); d = b - a; L = np.linalg.norm(d); d /= L; side = side - d * (side @ d); side /= np.linalg.norm(side); f = np.cross(d, side); g = np.random.default_rng(seed); path = lambda s: a + d * L * s + side * bend * L * s * s; t.tube([path(s) for s in np.linspace(0, .97, 9)], lambda s: .016 * (1 - .7 * s), ('#cdb98a', 0, .5), n=7, sub=4)
    for i in range(int(L * 60)):
        s = (i + .5) / int(L * 60); l = w * (.42 + .5 * s) * (1 if s < .8 else .95) * g.uniform(.85, 1.1)
        if s < .1: continue
        for sd in (-1, 1): p = path(s); q = p + d * l * .75 + side * sd * l * .8 + f * g.uniform(-.02, .02); t.tube([p, (p + q) / 2 + side * sd * l * .10, q], lambda x: .0085 * (1.1 - x), (['#2f6d3a', '#4c8a3a', '#7a7a2a'][g.integers(3)], .35, .42), n=5, sub=3, caps=False)
    e = path(.92); th = np.linspace(0, TAU, 60, endpoint=False)
    for r, c, h in ((1.0, '#8a6a22', .010), (.78, '#3f8a46', .016), (.58, '#a8742a', .022), (.42, '#1b7f8c', .028), (.24, '#16235e', .034)): P = np.stack([np.stack([e + d * (w * .82 * r * k * np.cos(x)) + side * (w * .62 * r * k * np.sin(x)) + f * h * (1.02 - .3 * k * k) for x in th]) for k in (.001, .5, 1)]); t.grid(P, (c, .55, .33), .2, cv=True); t.grid(np.stack([np.stack([2 * (e + d * (w * .82 * r * k * np.cos(x)) + side * (w * .62 * r * k * np.sin(x))) - (e + d * (w * .82 * r * k * np.cos(x)) + side * (w * .62 * r * k * np.sin(x)) + f * h * (1.02 - .3 * k * k)) for x in th]) for k in (.001, .5, 1)])[:, ::-1], (c, .55, .33), .2, cv=True)


def chandragupta(t):
    """The great bow of a Mauryan archer, as long as the man: one stave, bound with cord and bands, a hempen string, two peacock feathers at the grip."""
    q = even(spline([(-.10, 0, 2.02), (.045, 0, 1.93), (.20, 0, 1.68), (.44, 0, 1.12), (.56, 0, .52), (.585, 0, 0), (.56, 0, -.52), (.44, 0, -1.12), (.20, 0, -1.68), (.045, 0, -1.93), (-.10, 0, -2.02)], 30), 700); s = np.linspace(-1, 1, 700); r = .112 * np.clip(1.06 - np.abs(s) ** 2.4 * .72, .2, 1); T, N, B = frames(q, up=(0, 1, 0)); a = np.linspace(0, TAU, 36, endpoint=False); P = q[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * B[:, None] * .80 + np.sin(a)[None, :, None] * N[:, None] * 1.12); band = np.zeros(700); red = np.zeros(700)
    for c in (.17, .36, .55, .74, .885): band = np.maximum(band, np.abs(np.abs(s) - c) < .013); red = np.maximum(red, np.abs(np.abs(s) - c) < .032)
    band = np.maximum(band, np.abs(s) > .985); grain = noise((700, 36), (26, 1.3), 3, ('nearest', 'wrap')) * .20 + noise((700, 36), (60, 6), 4, ('nearest', 'wrap')) * .12; wood = mixc('#8a4d1e', '#3c1d0a', np.clip(.32 + grain, 0, 1)); b2 = band[:, None, None]; r2 = (red * (1 - band))[:, None, None]; c = wood * (1 - r2) * (1 - b2) + lin('#a3170e') * r2 + lin(GOLD[0]) * b2; H = .014 * band[:, None] + red[:, None] * (.008 + .006 * np.sin(s * 900)[:, None]); t.grid(raised(P, H * np.ones((1, 36)), cv=True), (c, band[:, None] * np.ones(36), (.36 + .4 * red - .45 * band * red)[:, None] * np.ones(36)), .5, cv=True, caps=True)
    for h in np.linspace(-.235, .235, 24): i = int((h / 2.32 + .5) * 699); t.tube([q[i] + (r[i] * 1.10 + .012) * (math.cos(x) * B[i] * .84 + math.sin(x) * N[i] * 1.12) + T[i] * .010 * x / 3 for x in np.linspace(0, TAU, 18, endpoint=False)], .0125, ('#8f160d', 0, .75), n=7, sub=2, closed=True)
    e0, e1 = q[14], q[-15]; t.tube([e0 + (-.02, 0, .0), (-.012, 0, 1.4), (-.012, 0, -1.4), e1 + (-.02, 0, .0)], .026, ('#e6d6ac', 0, .6), n=10, sub=8)
    for i in (14, 685): [t.tube([q[i] + T[i] * (k * .022) + (r[i] + .014) * (math.cos(x) * B[i] * .9 + math.sin(x) * N[i] * 1.1) for x in np.linspace(0, TAU, 14, endpoint=False)], .0135, ('#e6d6ac', 0, .6), n=7, sub=2, closed=True) for k in (-1, 0, 1)]
    for h in (-.16, 0, .16): t.tube([(-.012 + .022 * math.cos(x), .022 * math.sin(x), h * .6) for x in np.linspace(0, TAU, 12, endpoint=False)], .012, ('#a3170e', 0, .75), n=6, sub=2, closed=True)
    feather(t, (.60, -.09, -.20), (1.28, -.16, -1.40), .33, (1, 0, .2), 1, -.10); feather(t, (.58, -.12, -.22), (.80, -.20, -1.72), .33, (1, 0, .1), 2, -.06); tassel(t, (.60, -.12, -.14), .30, .055, ('#a3170e', 0, .75), GOLD, 4); return dict(yaw=0, pitch=10, roll=16)


def relief_of(form, n=300):
    """A height field of sealforms.py as something to lay on a round plate: heights 0..1 on n x n, inside the unit circle."""
    import sealforms as SF
    SF.K = 5; d = getattr(SF, form)(); q = np.argwhere(d.m)[::7].astype(float); c = q.mean(0)
    for i in range(300): e = q - c; j = np.argmax((e ** 2).sum(1)); c = c + e[j] / (i + 2)
    far = np.sqrt(((q - c) ** 2).sum(1).max()); y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j]; h = nd.map_coordinates(nd.gaussian_filter(np.where(d.m, d.h, 0), 1.2), [c[0] - y * far, c[1] + x * far], order=1); return np.clip(h / np.percentile(d.h[d.m], 98), 0, 1.2)


def pulakeshin(t):
    """A deed on copper: long plates threaded on a ring, the ring closed with a seal that bears a boar. The writing is only hinted at with lines."""
    W, D = 2.55, 1.18; nx, ny = 460, 230
    for k in range(4):
        ang = (-15, -4, 6, 15)[k]; M = move(-.98, 0, .10 * k) @ turn('z', ang) @ move(.98, 0, 0); x, y = np.meshgrid(np.linspace(-W / 2, W / 2, nx), np.linspace(-D / 2, D / 2, ny), indexing='ij'); q = lambda a, h: np.minimum(h - np.abs(a), 1); ex, ey = W / 2 - np.abs(x), D / 2 - np.abs(y); e = np.minimum(ex, ey); cor = np.hypot(np.maximum(.10 - ex, 0), np.maximum(.10 - ey, 0)); hole = np.hypot(x + .98, y); wob = .020 * noise((nx, ny), 60, k) + .004 * noise((nx, ny), 12, 9 + k); z = wob + .034 * sm((.075 - e) / .04) + .026 * sm((.125 - hole) / .03)
        rows = (np.abs(((y + .02) / .118) % 1 - .5) < .085) & (np.abs(y) < .47) & (x > -.78) & (x < 1.13); g = np.random.default_rng(20 + k); brk = nd.gaussian_filter1d(g.standard_normal((nx, 1)), 2.2, axis=0) * np.ones((1, ny)); jj = np.floor((y + .02) / .118).astype(int); brk = np.stack([nd.gaussian_filter1d(g.standard_normal(nx), 3.) for _ in range(20)], 1); brk /= brk.std(); on = brk[np.arange(nx)[:, None], (jj + 10) % 20] > -.9; z = z - .013 * (rows & on); xs = np.where(cor > .10, x - np.sign(x) * (cor - .10) * .7, x); ys = np.where(cor > .10, y - np.sign(y) * (cor - .10) * .7, y); pat = noise((nx, ny), 22, 30 + k) + .6 * noise((nx, ny), 5, 40 + k); green = sm((pat - 1.05) / .8) * .75 + .5 * sm((.05 - np.abs(e - .085)) / .05) * sm(pat); c, m, r = blend(('#b5603a', 1, .36), ('#4f8a72', 0, .75), np.clip(green, 0, 1)); c = c * (1 - .55 * (rows & on))[..., None]; keep = hole > .060
        t.grid(np.stack([xs, ys, np.where(keep, z, -.02)], -1), (np.where(keep[..., None], c, .003), m, r), .8, M=M, thick=.040)
    Mr = move(-1.02, 0, .17) @ turn('x', 90) @ turn('y', 0); rr = .46; t.tube([(-.98 - rr * .86 + rr * math.cos(a), 0 + .03 * math.sin(a), .17 + rr * .72 * math.sin(a)) for a in np.linspace(0, TAU, 60, endpoint=False)], .056, ('#9a5230', 1, .36), n=20, sub=2, closed=True)
    # the seal: a thick round cake on the ring, turned up to us
    n = 260; y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j]; rad = np.hypot(x, y); h = relief_of('boar', n); hh = np.zeros((n, n)); f = .72; hh = nd.map_coordinates(h, [(1 - y / f) / 2 * (n - 1), (x / f + 1) / 2 * (n - 1)], order=1, cval=0); r1 = np.linspace(0, 1, 170)[:, None]; a = np.linspace(0, TAU, 420, endpoint=False)[None]; X, Y = r1 * np.cos(a), r1 * np.sin(a); H = nd.map_coordinates(hh, [(1 - Y) / 2 * (n - 1), (X + 1) / 2 * (n - 1)], order=1); rim = np.exp(-((r1 - .90) / .045) ** 2) + .6 * np.exp(-((r1 - .78) / .015) ** 2); z = .09 * H + .10 * rim - .25 * sm((r1 - .955) / .045); G = np.clip(.75 * H + .8 * rim, 0, 1); S = .50; Ms = move(-2.02, -.06, .20) @ turn('z', -8) @ turn('x', 12) @ scale(S); t.grid(np.stack([X, Y, z], -1), blend(('#6d3820', 1, .42), ('#cf7a4c', 1, .32), G), .8, cv=True, M=Ms); t.lathe([(1.0, -.12), (1.02, -.20), (.98, -.32), (.4, -.36)], ('#8a4a2a', 1, .4), n=80, M=Ms, caps=True); return dict(yaw=14, pitch=52)


def arcway(L, curve, n):
    s = np.linspace(0, 1, n); return np.stack([L * s, np.zeros(n), curve * s ** 2.0], 1)


def naiki(t):
    """A curved sword drawn a third out of its sheath: red cloth, gilt mounts, a hilt with disc pommel and no crossbar."""
    L = 4.0; q = arcway(L, 1.05, 900); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.stack([-T[:, 2], np.zeros(900), T[:, 0]], 1); s = np.linspace(0, 1, 900); X = np.linspace(-1, 1, 61)
    # the blade, edge below
    i1 = 470; w = np.interp(s[:i1], [0, .3, 1], [.215, .205, .18])[:, None]; yy = .040 * (1 - np.clip((-X - .05) / .95, 0, 1) ** 1.5) * np.clip((1 - X) / .06, 0, 1) ** .5; ful = -.016 * np.exp(-((X - .52) / .16) ** 2); water = noise((i1, 61), (9, 2.2), 3); col = mixc('#aeb2b5', '#74787c', np.clip(.35 + .30 * np.sin(water * 3.4) + .1 * noise((i1, 61), (40, 6), 4), 0, 1))
    for sd in (-1, 1): P = q[:i1, None] + up[:i1, None] * (w * X)[..., None] + V(0, 1, 0) * (sd * (yy + ful))[None, :, None]; t.grid(P if sd > 0 else P[:, ::-1], (col if sd > 0 else col[:, ::-1], 1, .22), .7)
    # the sheath
    j0 = 330; m = 900 - j0; a = np.linspace(0, TAU, 72, endpoint=False); ss = np.linspace(0, 1, m)[:, None]; ww = np.interp(ss, [0, .85, .97, 1], [.265, .225, .165, .09]); th = np.interp(ss, [0, .9, 1], [.12, .10, .05]); sq = lambda c: np.sign(c) * np.abs(c) ** .8; P = q[j0:, None] + up[j0:, None] * (ww * sq(np.cos(a))[None])[..., None] + V(0, 1, 0) * (th * sq(np.sin(a))[None])[..., None]; metal = (ss < .085) | (ss > .80) | (np.abs(ss - .30) < .030) | (np.abs(ss - .52) < .030); u = ss * 15; v_ = .5 + .5 * np.cos(a)[None]; orn = np.zeros((m, 72)); orn = np.where(ss > .80, leafwork(ss * 26, np.clip(v_, 0, 1) * np.ones((m, 1)), 1.1), orn); ed = np.zeros((m, 1))
    for c, h in ((0, .085), (.27, .33), (.49, .55), (.80, 1)): ed = np.maximum(ed, np.exp(-((ss - c - .006) / .006) ** 2) + np.exp(-((ss - h + .006) / .006) ** 2))
    fx, fy = cells(ss * 9.2, np.cos(a)[None] * np.ones((m, 1)) * .5, .62, 1.0, False); fl = (buti(fy * .9, fx) > 0) & ~metal; velvet = lin('#9c0f12') * (1 + .18 * noise((m, 72), (5, 5), 8, ('nearest', 'wrap')))[..., None]; mt = (metal | fl) * 1.; c = np.where(mt[..., None] > 0, lin('#dba23c'), velvet); c = np.where((orn > 0)[..., None], lin('#7c5316'), c); H = .020 * metal + .028 * ed + .007 * fl - .008 * orn; t.grid(raised(P, H * np.ones((1, 72)), cv=True) if normals(P, cv=True)[10, 18, 1] > 0 else raised(P, -H * np.ones((1, 72)), cv=True), (c, mt, np.where(metal, .30, np.where(fl, .42, .9))), .5, cv=True, caps=True)
    mouth = P[2] * .999; t.grid(np.stack([P[0], q[j0] + (P[0] - q[j0]) * .82, q[j0 + 14] + (P[0] - q[j0]) * .80]), ('#1a0c06', 0, .8), .1, cv=True); t.ball(q[-1] + T[-1] * .055, .055, GOLD)
    for c in (.30, .52):          # carrying rings with a cord
        i = j0 + int(c * m); p = q[i] + up[i] * .29; t.tube([p + T[i] * .068 * math.cos(x) + up[i] * (.055 + .068 * math.sin(x)) for x in np.linspace(0, TAU, 24, endpoint=False)], .019, GOLD, sub=2, closed=True)
    i, j = j0 + int(.30 * m), j0 + int(.52 * m); p0, p1 = q[i] + up[i] * .40, q[j] + up[j] * .40; t.tube([p0, p0 + (.10, -.08, .16), (p0 + p1) / 2 + (0, -.10, .16), p1 + (-.10, -.08, .16), p1], .026, ('#c0901f', 0, .75), n=10, sub=16); tassel(t, p0 + (0, -.09, -.02), .34, .062, ('#9c0f12', 0, .75), GOLD, 5)
    # hilt
    Mh = move(0, 0, 0) @ turn('y', -90) @ scale(1.28, 1.28, 1.12); t.lathe([(.03, -.02), (.235, .0), (.245, .035), (.20, .075), (.11, .11), (.082, .18), (.115, .34), (.120, .42), (.090, .58), (.075, .66), (.10, .69), (.06, .72)], GOLD, n=64, M=Mh, sq=.72); t.lathe([(.01, .70), (.235, .715), (.255, .745), (.20, .785), (.09, .80), (.075, .845), (.03, .885), (.012, .93)], GOLD, n=64, M=Mh)
    for h in (.24, .29, .34, .39, .44, .49, .54): t.tube([(-h, .84 * r_ * .72 * math.sin(x), r_ * math.cos(x)) * V(1.12, 1.28, 1.28) for r_ in [float(np.interp(h, [.18, .34, .42, .58], [.082, .115, .12, .09])) + .010] for x in np.linspace(0, TAU, 24, endpoint=False)], .012, ('#7a1010', 0, .7), n=7, sub=2, closed=True)
    return dict(yaw=0, pitch=8, roll=-24)


def arrow(t, foot, top, r, cols, ang=0., head=None):
    foot, top = np.array(foot, float), np.array(top, float); d = top - foot; L = np.linalg.norm(d); d /= L; e = np.cross(d, V(0, 1, 0)); e /= np.linalg.norm(e); f = np.cross(d, e); t.tube([foot, top], r, ('#b98a4a', 0, .5), n=10, sub=6); t.tube([top - d * .02, top + d * .05], r * 1.3, ('#a3170e', 0, .5), n=10, sub=4); [t.tube([top - d * k, top - d * (k + .035)], r * 1.18, ('#a3170e', 0, .7), n=10, sub=3) for k in (.10, .56)]
    ln = np.linspace(0, 1, 60); w = np.interp(ln, [0, .10, .8, 1], [.0, .10, .085, .012])
    for i in range(3):
        a = ang + TAU * i / 3; n = math.cos(a) * e + math.sin(a) * f; X = np.linspace(0, 1, 9); P = (top - d * .54)[None, None] + d * (ln[:, None, None] * .42) + n * (r + w[:, None] * X[None])[..., None] - d * (X[None] * .05)[..., None]; bars = ((ln * 7 + .3) % 1 < .42)[:, None] & (X > .1)[None]; c = np.where(bars[..., None], lin(cols[1]), lin(cols[0])); notch = 1 + .12 * noise((60, 9), (1, 20), i)[..., None]; t.grid(P, (np.clip(c * notch, 0, 1), 0, .7), .2, thick=.006)


def prithviraj(t):
    """A quiver full of arrows: stitched leather with gilt mounts and a strap."""
    n, m = 460, 220; s = np.linspace(0, 1, n)[:, None]; a = np.linspace(0, TAU, m, endpoint=False)[None]; z = -1.5 + 2.75 * s; r = np.interp(s, [0, .03, .5, 1], [.20, .255, .325, .43]); P = np.stack([r * np.cos(a), r * .74 * np.sin(a), np.broadcast_to(z, (n, m))], -1); band = np.zeros((n, 1)); ed = np.zeros((n, 1))
    for c, h in ((0, .075), (.34, .40), (.64, .70), (.93, 1.)): band = np.maximum(band, (s >= c) & (s <= h)); ed = np.maximum(ed, np.exp(-((s - c - .006) / .0055) ** 2) + np.exp(-((s - h + .006) / .0055) ** 2))
    u = a / TAU * 10; orn = np.zeros((n, m))
    for c, h in ((.345, .395), (.645, .695), (.935, .995)): orn = np.maximum(orn, ((s > c) & (s < h)) * leafwork(a / TAU * 14, (s - c) / (h - c)))
    fx, fy = cells(a / TAU * 9 * np.ones((n, 1)), s * np.ones((1, m)) * 12.5, 1, 1.0); fl = (buti(fx, fy) > 0) & (band < .5); st = (np.abs(((s - .115) * 30) % 1 - .5) < .0) ; c = lin('#5a2413') * (1 + .20 * noise((n, m), (7, 7), 3, ('nearest', 'wrap')))[..., None]; g = (band > 0) * np.ones((1, m)); c = np.where(g[..., None] > 0, lin('#d59d3a'), c); c = np.where(orn[..., None] > 0, lin('#6e4814'), c); c = np.where(fl[..., None], lin('#d8a13e'), c); H = .020 * band + .030 * ed + .010 * fl - .010 * orn; t.grid(raised(P, H * np.ones((1, m)), cv=True) if normals(P, cv=True)[50, 0, 0] > 0 else raised(P, -H * np.ones((1, m)), cv=True), (c, np.maximum(g, fl), np.where(g > 0, .31, np.where(fl, .4, .56))), .6, cv=True, caps=True)
    top = P[-1]; t.grid(np.stack([top, top * (.90, .90, 1), top * (.88, .88, 1) - (0, 0, .5)]), ('#2a120a', 0, .8), .2, cv=True); t.lathe([(.24, -1.50), (.20, -1.56), (.09, -1.60), (.05, -1.66), (.01, -1.70)], GOLD, n=40, sq=.74)
    g = np.random.default_rng(7); spots = [(x, y) for y in (.17, .02, -.13) for x in ((-.24, -.08, .08, .24) if y != .02 else (-.30, -.15, 0, .15, .30))]
    for k, (x, y) in enumerate(spots): lean = V(x * .55 + g.uniform(-.05, .05), y * .7, 0); arrow(t, (x * .8, y, -.2), V(x, y, 0) + lean + (0, 0, 2.18 + g.uniform(-.14, .16)), .021, (('#efe6d2', '#a3170e'), ('#e9dfc8', '#2a241c'), ('#c0281a', '#efe6d2'))[k % 3], g.uniform(0, 2))
    # the strap: a flat band from the mouth to the lower mount, hanging in a bow
    q = even(spline([(.40, -.10, 1.02), (.62, -.16, .92), (.86, -.20, .45), (.90, -.20, -.20), (.74, -.18, -.74), (.48, -.12, -.98), (.26, -.10, -.92)], 24), 260); T, N, B = frames(q, up=(0, 1, 0)); X = np.linspace(-1, 1, 25); Ps = q[:, None] + V(0, 1, 0) * (.075 * X)[None, :, None] + B[:, None] * .0; l = np.linspace(0, 1, 260)[:, None]; st = (np.abs(np.abs(X) - .78) < .08)[None] & ((l * 70) % 1 < .6); stud = (np.abs((l * 13) % 1 - .5) * 2.75 / 13 * 2) ** 2 + (X[None] * .075) ** 2 < .0011; c = np.where(st[..., None], lin('#d8b27a'), lin('#4a1c0e') * (1 + .15 * noise((260, 25), 5, 3))[..., None]); c = np.where(stud[..., None], lin(GOLD[0]), c); t.grid(raised(Ps, .02 * stud), (c, stud * 1., np.where(stud, .3, .6)), .5, thick=.028); [ring(t, (0, 0, 0), .085, .020, GOLD, move(*p) @ turn('x', 90)) for p in (q[0], q[-1])]; tassel(t, q[-1] + (.03, -.08, -.08), .34, .06, ('#a3170e', 0, .75), GOLD, 9); return dict(yaw=-14, pitch=16, roll=-13)


def hammir(t):
    """One leaf of a fort gate: heavy planks under iron bands, with long spikes against elephants; the top follows the pointed arch."""
    top = lambda x: 2.05 + 1.02 * np.sin(np.clip((x + 1) / 2, 0, 1) ** .72 * math.pi / 2)          # the leaf hangs at the left, the arch rises to the right
    for k in range(5):
        x0, x1 = -1 + k * .4, -1 + (k + 1) * .4 - .012; n, m = 60, 420; X, S = np.meshgrid(np.linspace(x0, x1, n), np.linspace(0, 1, m), indexing='ij'); Z = -1.6 + (top(X) + 1.6 - .06) * S; b = np.minimum(X - x0, x1 - X); g = noise((n, m), (1.4, 40), k) * .17 + noise((n, m), (6, 80), 30 + k) * .12; Y = -.10 + .022 * np.exp(-(b / .012) ** 2) + .006 * g; c = mixc('#7b4a26', '#321a0b', np.clip(.40 + g * 1.3 + .3 * sm((-.9 - Z) / .7), 0, 1)); t.grid(np.stack([X, Y, Z], -1), (c, 0, .62), .5, thick=-.18 if False else .18)
    # a frame of iron along the edge
    out = [(-.985, -1.60)] + [(x, float(top(np.array(x))) - .02) for x in np.linspace(-.985, .985, 30)] + [(.985, -1.60)]; t.slab(out, .20, ('#4a2a14', 0, .7), move(0, 0, 0) @ turn('x', 90) @ move(0, 0, -.02), .5, .02, soft=False)
    edge = [(-1.0, -1.62)] + [(-1.0, float(top(np.array(-1.))) )] + [(x, float(top(np.array(x)))) for x in np.linspace(-.94, 1, 26)] + [(1.0, -1.62)]; q = even(np.array(edge + [edge[0]], float), 700); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([d[:, 1], -d[:, 0]], 1); X = np.linspace(-.02, .15, 12); P = np.stack([q[:, 0, None] + nn[:, 0, None] * X, np.full((700, 12), -.128) - .012 * np.sin(np.linspace(0, math.pi, 12)), q[:, 1, None] + nn[:, 1, None] * X], -1); rust = np.clip(.25 + .35 * noise((700, 12), (14, 4), 5), 0, 1); c, mm, r = blend(('#4a4a4b', 1, .44), ('#5e2f18', 0, .8), rust); N = normals(P)[5, 5, 1]; t.grid(P if N < 0 else P[:, ::-1], (c if N < 0 else c[:, ::-1], mm if N < 0 else mm[:, ::-1], r if N < 0 else r[:, ::-1]), .9, thick=.03)
    for i in range(12, 700, 21): p = q[i] + nn[i] * .065; t.ball((p[0], -.145, p[1]), (.030, .024, .030), DARKSTEEL, n=12)
    for h in (-1.12, -.42, .28, .98, 1.68):          # bands across, each with its row of spikes
        n, m = 300, 16; X, Z = np.meshgrid(np.linspace(-.98, .98, n), np.linspace(-.115, .115, m), indexing='ij'); rust = np.clip(.25 + .40 * noise((n, m), (12, 5), int(h * 10) + 40), 0, 1); c, mm, r = blend(('#515254', 1, .42), ('#5e2f18', 0, .8), rust); Y = -.150 - .012 * (np.abs(Z) > .092); P = np.stack([X, Y, Z + h], -1); N = normals(P)[5, 5, 1]; t.grid(P if N < 0 else P[:, ::-1], (c if N < 0 else c[:, ::-1], mm if N < 0 else mm[:, ::-1], r if N < 0 else r[:, ::-1]), .9, thick=.03)
        for i in range(5):
            x = -.78 + i * .39; M = move(x, -.155, h) @ turn('x', 90); t.lathe([(.105, 0), (.10, .022), (.062, .040), (.066, .10), (.048, .26), (.024, .44), (.003, .58)], ('#5a5c5f', 1, .33), n=20, M=M, wear=1.)
            if i < 4: [t.ball((x + .195, -.160, h + z), .026, DARKSTEEL, n=12) for z in (-.055, .055)]
    M = move(.60, -.18, -.08) @ turn('x', 90); t.lathe([(.16, 0), (.155, .03), (.08, .05), (.05, .09)], BRASS, n=48, M=M, caps=True); t.tube([(.60 + .19 * math.sin(a), -.27 - .02 * math.cos(a), -.27 + .19 * math.cos(a)) for a in np.linspace(0, TAU, 40, endpoint=False)], .034, BRASS, sub=2, closed=True)
    for z in (-1.72, 2.02): t.lathe([(.075, 0), (.085, .03), (.075, .20), (.05, .24)] if z < 0 else [(.085, 0), (.075, .16), (.06, .22), (.02, .24)], IRON, n=24, M=move(-.93, -.02, z), caps=True)
    return dict(yaw=-32, pitch=10)


def krishnadevaraya(t):
    """The tall cap of Vijayanagara: gold brocade over a stiff form, leaning a little back, a jewelled band and two ribbons behind."""
    n, m = 640, 560; s = np.linspace(0, 1, n)[:, None]; a = np.linspace(0, TAU, m, endpoint=False)[None]; pr = even(spline([(.585, 0), (.60, .10), (.585, .30), (.535, .70), (.47, 1.12), (.385, 1.52), (.27, 1.80), (.13, 1.95), (.004, 1.985)], 24), n); r, z = pr[:, 0][:, None], pr[:, 1][:, None]; bend = .20 * (z / 2) ** 2.0; P = np.stack([r * np.cos(a) * 1.05 + bend, r * np.sin(a) * .97, z - .10 * bend * np.cos(a)], -1)
    arc = z; w = TAU * .5 / 11; fx, fy = cells(a / TAU * 11 * np.ones((n, 1)), arc * np.ones((1, m)), 1, .205); bt = buti(fx, fy); taper = (arc > .36) & (arc < 1.72); fl = (bt > 0) & taper; heart = (bt > 1.5) & taper; lat = np.abs(np.abs(fx) + np.abs(fy) - 1.0) < .055; lat &= taper; band = arc < .285; bl = np.zeros_like(P[..., 0])
    for q in (.012, .052, .240, .278, .325): bl = np.maximum(bl, np.exp(-((arc - q) / .009) ** 2))
    vine = ((arc > .070) & (arc < .222)) * leafwork(a / TAU * 26, (arc - .07) / .152); crown = arc > 1.74; ray = crown & (np.abs(np.sin(a * 8)) < .30); ground = lin('#c8892a') * (1 + .10 * noise((n, m), (1.0, 14), 3, ('nearest', 'wrap')) + .10 * noise((n, m), (40, 40), 4, ('nearest', 'wrap')))[..., None]; c = np.where(fl[..., None], lin('#8e1410'), ground); c = np.where(heart[..., None], lin('#f2cf74'), c); c = np.where(lat[..., None], lin('#f0c55e'), c); c = np.where((band * np.ones((1, m)))[..., None] > 0, lin('#86100f'), c); c = np.where((vine > 0)[..., None], lin('#eabb50'), c); c = np.where((bl * np.ones((1, m)))[..., None] > .4, lin('#eabb50'), c); c = np.where(ray[..., None], lin('#8e1410'), c); gold = ~fl & ~((band * np.ones((1, m))) > 0) | (vine > 0) | (bl * np.ones((1, m)) > .4) | heart; mt = np.where(gold & ~ray, .72, 0); H = .010 * fl + .012 * lat + .014 * vine + .020 * bl + .010 * ray + .0022 * np.sin(a * 420) + .012 * noise((n, m), (60, 40), 9, ('nearest', 'wrap')); out = normals(P, cv=True)[100, 0, 0] > 0; t.grid(raised(P, H if out else -H, cv=True), (c, mt, np.where(mt > 0, .40, .82)), .3, cv=True); t.grid(np.stack([P[0], P[0] * (.95, .95, 1), P[0] * (.93, .93, 1) + (0, 0, .5), P[0] * (.4, .4, 1) + (0, 0, 1.2)]), ('#5a0c0a', 0, .9), .1, cv=True)
    at = lambda b, h, o=.0: (lambda i: V((pr[i, 0] + o) * math.cos(b) * 1.05 + .20 * (h / 2) ** 2, (pr[i, 0] + o) * math.sin(b) * .97, h))(int(np.argmin(abs(pr[:, 1] - h))))
    for h in (.030, .258): [t.ball(at(b, h, .022), .0235, ('#f3ead8', 0, .22), n=12) for b in np.linspace(0, TAU, 76, endpoint=False)]
    for i, b in enumerate(np.linspace(0, TAU, 13, endpoint=False)): p = at(b, .146, .016); M = move(*p) @ turn('z', math.degrees(b)) @ turn('y', 90); t.slab([(.062 * math.cos(x), .046 * math.sin(x)) for x in np.linspace(0, TAU, 12, endpoint=False)], .030, GOLD, M, bevel=.010); t.ball(p, .034, ('#9b0f1c', .1, .10) if i % 2 else ('#0f6a3c', .1, .10), n=18)
    p = at(math.pi * .0 + math.pi, .36, .02); T0 = np.array([.20, 0, 1.985]); t.ball(T0 + (0, 0, .03), .055, GOLD); t.ball(T0 + (0, 0, .105), .036, ('#9b0f1c', .1, .10)); t.ball(T0 + (0, 0, .155), .022, ('#f3ead8', 0, .22))
    for k, (dy, L) in enumerate(((-.12, 1.22), (.10, 1.02))):          # ribbons
        l = np.linspace(0, 1, 200); q = np.stack([.60 + .30 * np.sin(l * 2.0) + .10 * l + .05 * np.sin(l * 7 + k), dy + .10 * np.sin(l * 4 + k * 2) + dy * l * 1.6, .16 - L * l ** 1.25 * .62 + .05 * np.sin(l * math.pi) * 1.5], 1); X = np.linspace(-1, 1, 41); wd = .085 + .055 * l; tw = .5 * np.sin(l * 3 + k); P = q[:, None] + np.stack([np.sin(tw), np.cos(tw), np.zeros(200)], 1)[:, None] * (wd[:, None] * X[None])[..., None]; e = np.abs(X)[None] > .80; tip = (l > .84)[:, None]; bars = tip & ((l * 60 % 2) < 1)[:, None]; g = e | bars; t.grid(P, (np.where(g[..., None], lin('#e2b04a'), lin('#97120f')), g * .7, np.where(g, .4, .8)), .2, thick=.010); [t.tube([P[-1, j], P[-1, j] + (.01, 0, -.10)], .010, ('#e2b04a', .5, .5), n=5, sub=2) for j in range(1, 41, 4)]
    return dict(yaw=22, pitch=14)
