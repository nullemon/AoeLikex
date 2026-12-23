"""Pixel-style stable, elephant stockade and rice field. See kit.py for how to run."""
from kit import *

STRAW = ['#d9b25a', '#c99c45', '#e6c673', '#b98a3a', '#cfa650', '#a87a34']
HAY = ['#e2c264', '#d2ac4c', '#eed27c', '#bd953c', '#c9a448']
U = rnd.uniform


# ------------------------------------------------------------------ helpers
class Strands:
    """Many small coloured slivers gathered into one mesh."""
    def __init__(self): self.v, self.f, self.c = [], [], []

    def add(self, lo, hi, w, up, col, w2=.8):
        """A ridged straw from lo (the free end, standing proud) to hi."""
        s = up.cross(hi - lo).normalized() * w; i = len(self.v)
        self.v += [lo - s + up * .75, lo + up * 1.35, lo + s + up * .75, hi - s * w2 + up * .1, hi + up * .5, hi + s * w2 + up * .1]
        self.f += [(i, i + 1, i + 4, i + 3), (i + 1, i + 2, i + 5, i + 4), (i, i + 2, i + 1)]; self.c += [col] * 6

    def blade(self, pts, ws, col, side):
        """A flat leaf along pts with half widths ws."""
        i = len(self.v)
        for p, w in zip(pts, ws): self.v += [p - side * w, p + side * w]
        self.f += [(i + 2 * k, i + 2 * k + 1, i + 2 * k + 3, i + 2 * k + 2) for k in range(len(pts) - 1)]; self.c += [col] * (2 * len(pts))

    def make(self, parent=None): return mesh(self.v, self.f, mat('#ffffff', .95, vcol=True), parent, cols=self.c, smooth=False)


def tint(cols, a=.8, b=1.12):
    g = U(a, b); return [x * g for x in lin(rnd.choice(cols))]


def wood(axis='z', tone=0):
    """Timber with the grain along an axis."""
    return mat(['#6d4526', '#7b5030', '#5f3b20', '#865a36'][tone % 4], .85, noise=.35, scale=14, bump=.5, grain=tuple(.5 if a == axis else 3 for a in 'xyz'))


def axis_of(a, b):
    d = [abs(q - p) for p, q in zip(a, b)]; return 'xyz'[d.index(max(d))]


def log(a, b, r, r2=None, tone=0, cut=True):
    """A round timber with pale sawn ends."""
    rod(a, b, r, wood(axis_of(a, b), tone), r2=r2, seg=12)
    if cut:
        d = (Vector(b) - Vector(a)).normalized() * .006; e = mat('#c89a62', .9, noise=.2, scale=18); p, q = Vector(a), Vector(b)
        rod(p - d, p + d * .2, r * .8, e); rod(q - d * .2, q + d, (r2 or r) * .8, e)


def lash(p, r, axis='z', turns=3, t=.016, col='#d0a75c'):
    """Rope wound round a log at p."""
    m = mat(col, .95)
    for k in range(turns):
        o = (k - (turns - 1) / 2) * t * 1.9; pts = []
        for i in range(14):
            a = 2 * math.pi * i / 14; c, s = (r + t * .4) * math.cos(a), (r + t * .4) * math.sin(a)
            pts.append((p[0] + c, p[1] + s, p[2] + o) if axis == 'z' else (p[0] + o, p[1] + c, p[2] + s) if axis == 'x' else (p[0] + c, p[1] + o, p[2] + s))
        tube(pts, t, m, seg=6, closed=True)


def earth(hx, hy, wob=.05, col='#a3743f', loc=(0, 0, 0), z=.012):
    """Trodden ground with an uneven edge and a scatter of pebbles."""
    n = 88; v = [(0, 0, z)]
    for k in range(n):
        a = 2 * math.pi * k / n; q = min(1 / max(abs(math.cos(a)), abs(math.sin(a))), 1.33)
        r = q * (1 - wob + wob * .5 * math.sin(a * 7 + 1) + U(-wob, wob) * .45); v.append((hx * r * math.cos(a), hy * r * math.sin(a), z * .5))
    mesh(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat(col, 1, noise=.24, scale=7), loc=loc, smooth=False)


def thatch(cx, cy, z0, ex, ey, z1, tx, ty=0., sag=.09, core='#5b431f', bands=()):
    """Straw roof from an eaves rectangle (half sizes ex, ey at z0) up to a top rectangle or ridge (tx, ty at z1), laid in overlapping courses."""
    i = .06; mesh([(cx + sx * x, cy + sy * y, z) for x, y, z in ((ex - i, ey - i, z0), (max(tx - i, .01), max(ty - i, .001), z1 - .06)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], mat(core, 1), smooth=False)
    def edge(q, side, up=0.):
        x, y = ex + (tx - ex) * q + up * .5, ey + (ty - ey) * q + up * .5; z = z0 + (z1 - z0) * (q - sag * math.sin(math.pi * q)) + up
        P = [Vector((cx + sx * x, cy + sy * y, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s = 'SENW'.index(side); return P[s], P[(s + 1) % 4]
    S = Strands(); slope = math.hypot(z1 - z0, max(ey - ty, .01)); n = max(3, round(slope / .125))
    for side in 'NWSE':
        for c in range(n):
            a0, b0 = edge(c / n, side); a1, b1 = edge(min(1, (c + 1.9) / n), side); L = (b0 - a0).length; nb = max(3, int(L / .029)); nrm = (b0 - a0).cross(a1 - a0).normalized(); lay = .045 + .018 * (c % 2)
            for k in range(nb + 1):
                t = min(1, max(0, (k + U(-.4, .4)) / nb)); lo, hi = a0.lerp(b0, t), a1.lerp(b1, t)
                S.add(lo + (lo - hi).normalized() * U(0, .065), hi, U(.015, .027), nrm * (lay + U(-.008, .016)), tint(STRAW))
    S.make()
    for q in bands:   # rope-bound battens holding the straw down
        pts = [p for s in 'SE' for p in edge(q, s, .075)]; m = mat('#8a5c2a', .9)
        for a, b in ((pts[0], pts[1]), (pts[2], pts[3])):
            rod(a, b, .020, m)
            for k in range(int((b - a).length / .16) + 1): p = a.lerp(b, min(1, .02 + k * .16 / (b - a).length)); ball(.030, mat('#5e3b1d', .9), None, p, seg=8)
        rod(pts[1], pts[2], .02, m)


def ridge(cx, cy, z, hl, r=.085):
    """A fat straw roll along the ridge, bound with rope, with crossed poles at its ends."""
    m = mat('#c0913f', .95, noise=.35, scale=30, grain=(.4, 4, 4)); tube([(cx - hl - .1 + k * (2 * hl + .2) / 14, cy, z + .02 + .02 * (abs(k - 7) / 7) ** 2) for k in range(15)], r, m); n = max(4, round(hl * 5))
    for x in (-hl - .1, hl + .1): ball(r * .98, mat('#d9b25a', .9), None, (cx + x, cy, z + .04), (.25, 1, 1), seg=12)
    for k in range(n): lash((cx - hl + k * 2 * hl / (n - 1), cy, z + .025), r, 'x', 2, .012, '#5e3b1d')
    for x in (-hl - .05, hl + .05):
        for s in (-1, 1): rod((cx + x, cy - s * .16, z - .15), (cx + x, cy + s * .17, z + .25), .023, wood(), r2=.015)


def hay(x, y, rx, ry, h, n=700, z=.01, cols=HAY, core='#8f6c2c'):
    """A heap of loose straw."""
    q = [(math.sin(a), math.cos(a)) for a in (math.pi * k / 16 for k in range(8, -1, -1))]
    loft([(h * .93 * s, max(rx * .93 * c, .002), max(ry * .93 * c, .002)) for c, s in q], mat(core, 1), None, (x, y, z), sub=1); S = Strands()
    for k in range(n):
        a, u = U(0, 2 * math.pi), U(0, 1) ** .7 * 1.5; p = Vector((math.cos(a) * math.sin(u), math.sin(a) * math.sin(u), math.cos(u))); q = Vector((p.x * rx, p.y * ry, p.z * h)); nr = Vector((p.x / rx, p.y / ry, p.z / h)).normalized()
        d = Vector((p.x, p.y, -math.sin(u) * 1.2)) + Vector((U(-.7, .7), U(-.7, .7), U(-.3, .3))); d = (d - nr * d.dot(nr)).normalized() * U(.06, .11); q += Vector((x, y, z))
        lo = q + d; lo.z = max(lo.z, .02); S.add(lo, q - d, U(.011, .019), nr * U(.012, .04), tint(cols, .75, 1.15))
    S.make()


def litter(x0, x1, y0, y1, n, z=.016, cols=HAY):
    """Straw strewn on the ground."""
    S = Strands()
    for k in range(n):
        a = U(0, 6.28); p = Vector((U(x0, x1), U(y0, y1), z)); d = Vector((math.cos(a), math.sin(a), 0)) * U(.04, .08); S.add(p + d, p - d, U(.010, .015), Vector((0, 0, .015)), tint(cols, .8, 1.1))
    S.make()


def banner(x, y, h, w=.30, drop=.62, top=.06):
    """A swallow-tailed team banner on a crossbar, facing -Y."""
    log((x, y, 0), (x, y, h), .026, .020, cut=False); br = mat('#d79c34', .35, .7); ball(.045, br, None, (x, y, h + .03), (1, 1, 1.25), seg=10); lash((x, y, .06), .03, turns=3)
    z = h - top; yy = y - .035; rod((x - w / 2 - .05, yy, z), (x + w / 2 + .05, yy, z), .020, wood('x'))
    for s in (-1, 1): ball(.030, br, None, (x + s * (w / 2 + .06), yy, z), seg=8)
    cloth(x, yy - .012, z - .01, w, drop)


def cloth(x, y, z, w, drop, tail=.17):
    v = []; n = 10; m = 6
    for j in range(m + 1):
        for i in range(n + 1):
            q = i / n; t = j / m; v.append((x + w * (q - .5), y - .02 * math.sin(q * 9 + t * 2) * (.3 + t), z - t * (drop - tail * (1 - abs(2 * q - 1)))))
    mesh(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mat(TEAM, .8))


def trough(x, y, sx, sy, h, fill, leg=False):
    """A hollowed timber trough; fill is a material for the surface."""
    t = .045; m = wood('x' if sx > sy else 'y', 3); z = h / 2 + (.10 if leg else 0)
    for s in (-1, 1): box(sx, t, h, (x, y + s * (sy - t) / 2, z), m); box(t, sy - t, h * .96, (x + s * (sx - t) / 2, y, z), wood('y', 1))
    box(sx - t, sy - t, .02, (x, y, z + h * .22), fill)
    if leg:
        for s in (-1, 1): box(.09, sy * .9, .12, (x + s * sx * .32, y, .06), wood('y', 2))


def pebbles(pts):
    for x, y, r in pts: ball(r, mat(['#9b8d78', '#83765f', '#b0a189'][int(r * 1000) % 3], .9), None, (x, y, r * .6), (1.2, 1, .6), seg=8)


def rails(pts, h, r, bars, rail, tie=True, sharp=False):
    """Posts at pts joined by horizontal rails at the given heights."""
    for k, p in enumerate(pts):
        log((*p, 0), (*p, h + U(-.02, .02)), r, r * .92, tone=k)
        for z in bars:
            if tie: lash((*p, z), r, turns=3 if r > .06 else 2, t=.017 if r > .06 else .013)
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        for i, z in enumerate(bars): log((*p, z + U(-.01, .01)), (*q, z + U(-.01, .01)), rail, tone=k + i, cut=False)


WATER = lambda: mat('#2f7486', .25, 0, noise=.35, scale=9)
MUD = lambda: mat('#ecd09a', .95, noise=.16, scale=5, bump=.5)


# ------------------------------------------------------------------ stable
def stable():
    earth(1.46, 1.46)
    X0, X1, Y0, Y1, H, N = -1.38, 1.06, .14, 1.28, 1.52, 4; cx, cy, hx, hy = (X0 + X1) / 2, (Y0 + Y1) / 2, (X1 - X0) / 2, (Y1 - Y0) / 2; dark = mat('#1d120b', 1); red = mat('#b0603a', .95, noise=.12, scale=9)
    # floor of beaten earth with a timber kerb, three walls
    box(X1 - X0 + .16, Y1 - Y0 + .16, .09, (cx, cy, .045), mat('#8d6b49', .95, noise=.25, scale=9, bump=.8)); log((X0 - .1, Y0 - .09, .06), (X1 + .1, Y0 - .09, .06), .055, tone=1)
    for x in (X0, X1): box(.09, Y1 - Y0, H, (x, cy, H / 2), MUD())
    box(X1 - X0, .09, H, (cx, Y1, H / 2), mat('#a98757', .95, noise=.2, scale=6)); box(.10, Y1 - Y0 - .02, .24, (X1 + .004, cy, .20), red)
    bays = [X0 + k * (X1 - X0) / N for k in range(N + 1)]; mid = [(p + q) / 2 for p, q in zip(bays, bays[1:])]
    for x in bays[1:-1]:   # plank partitions
        for k in range(4): box(.045, .95, .17, (x, Y0 + .52, .19 + k * .18), wood('y', k))
    # front posts with footing, rope bindings and bracket heads; the beam they carry
    for k, x in enumerate(bays):
        box(.18, .18, .12, (x, Y0, .13), mat('#a99a80', .9, noise=.2, scale=12)); log((x, Y0, .14), (x, Y0, H), .064, .056, tone=k, cut=False); lash((x, Y0, .30), .062, turns=3, col='#c9984c'); lash((x, Y0, 1.14), .060, turns=3, col='#c9984c')
        box(.32, .12, .07, (x, Y0, H - .10), wood('x', 1)); box(.19, .13, .06, (x, Y0, H - .16), wood('x', 2))
    log((X0 - .22, Y0, H), (X1 + .24, Y0, H), .062); log((X1, Y0 - .22, H + .02), (X1, Y1 + .2, H + .02), .055)
    # right-hand wall: posts, rail, small barred windows
    for y in (cy, Y1): log((X1 + .05, y, .05), (X1 + .05, y, H), .048, tone=int(y * 9), cut=False)
    log((X1 + .055, Y0, .42), (X1 + .055, Y1, .42), .032, tone=1, cut=False)
    for y in (cy - hy / 2, cy + hy / 2):
        box(.03, .22, .28, (X1 + .045, y, .92), dark)
        for z in (-.16, .16): box(.05, .30, .035, (X1 + .055, y, .92 + z), wood('y'))
        for s in (-1, 1): box(.05, .035, .31, (X1 + .055, y + s * .125, .92), wood()); rod((X1 + .06, y + s * .04, .77), (X1 + .06, y + s * .04, 1.07), .013, wood())
    # half doors with cross braces; the horse's stands open
    bw = (X1 - X0) / N - .13; y = Y0 - .02
    for b, x in enumerate(mid):
        if b == 2: continue
        for k in range(5): box(bw / 5 - .008, .035, .44, (x - bw / 2 + (k + .5) * bw / 5, y, .36), wood('z', [1, 3, 0, 3, 1][k]))
        for z in (.17, .56): box(bw, .035, .060, (x, y - .03, z), wood('x', 2))
        for s in (-1, 1): box(.050, .035, .44, (x + s * (bw / 2 - .025), y - .03, .36), wood('z', 2)); box(.045, .03, .50, (x, y - .028 - .004 * s, .365), wood('z', 2), rot=(0, s * 48, 0))
    hay(mid[1], Y0 + .55, .22, .34, .80, 460, .08); litter(X0 + .1, X1 - .1, Y0 + .1, Y1 - .3, 160, .095)
    b = Beast('horse', '#a4561f'); b.show(-1); b.pose({}, neck=2, head=-6); b.root.rotation_euler = (0, 0, R(-108)); b.root.location = (mid[2] + .06, Y0 + .16, .09)
    cloth(mid[0], Y0 - .085, .64, .32, .44, 0)   # saddle cloth airing on the left door
    thatch(cx, cy, H, hx + .24, hy + .28, H + .74, .86, bands=(.30, .64)); ridge(cx, cy, H + .76, .86)
    # yard: rail fence, hay heap, fork, bucket, trough, banner
    rails([(.22, -1.38), (.82, -1.38), (1.41, -1.38), (1.41, -.80), (1.41, -.22), (1.41, .36), (1.41, .94)], .50, .052, (.20, .39), .030)
    litter(.1, 1.36, -1.3, -.1, 260); hay(1.00, -.62, .36, .40, .50, 900)
    f = lambda t, s=0: (.66 + s * .06 + .10 * t, -.92 + .06 * s + .10 * t, .02 + .84 * t); rod(f(0.18), f(1), .021, wood('z', 3)); rod(f(.2, -1), f(.2, 1), .015, wood('y', 2))
    for s in (-1, 0, 1): rod(f(.2, s), f(0, s), .012, wood('z', 2))
    trough(-.38, -.62, .84, .32, .24, WATER()); banner(-1.0, -1.02, 1.5, .36, .74)
    loft([(0, .09, .09), (.10, .105, .105), (.21, .118, .118)], wood('z', 3), None, (.36, -.46, .01), sub=1); ball(.10, WATER(), None, (.36, -.46, .215), (1, 1, .06), seg=14)
    for z in (.05, .17): lash((.36, -.46, z), .098 + z * .09, turns=1, t=.013, col='#c98a35')
    tube([(.36 + .115 * math.cos(q), -.46, .21 + .13 * math.sin(q)) for q in (math.pi * k / 8 for k in range(9))], .011, mat('#5e3b1d', .9))
    litter(-1.2, .4, -.4, .0, 70); litter(-1.2, .1, -1.3, -.4, 40); pebbles([(-.5, -1.30, .035), (-.15, -1.33, .045), (-1.3, -.5, .04), (-1.28, -.42, .03)])


# ------------------------------------------------------------------ elephant stockade
def palisade(a, b, h, r=.085):
    """A wall of close-set sharpened logs."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); n = round((b - a).length / (r * 1.95)); d = (b - a).normalized(); e = mat('#c89a62', .9, noise=.2, scale=18)
    for k in range(n + 1):
        p = a.lerp(b, k / n); q = h + U(-.07, .07); s = r * U(.92, 1.04); rod(p, p + Vector((0, 0, q)), s, wood('z', rnd.randrange(4)), r2=s * .94); rod(p + Vector((0, 0, q)), p + Vector((0, 0, q + .15)), s * .94, e, r2=.012)
    return n


def elephantpen():
    earth(1.96, 1.96, .035)
    # sharpened log walls behind, heavy post-and-rail in front
    palisade((-1.84, -1.80), (-1.84, 1.84), 1.05); palisade((-1.68, 1.84), (1.84, 1.84), 1.05)
    for z in (.35, .85): log((-1.74, -1.80, z), (-1.74, 1.8, z), .045, tone=1); log((-1.7, 1.74, z), (1.84, 1.74, z), .045, tone=1)
    G0, G1, GY = -1.52, -.22, -1.82
    rails([(.0, GY), (.62, GY), (1.24, GY), (1.84, GY)], .74, .095, (.22, .52), .060)
    rails([(1.84, GY), (1.84, -1.1), (1.84, -.38), (1.84, .34), (1.84, 1.06), (1.84, 1.80)], .74, .095, (.22, .52), .060)
    # tall gate: twin posts, double beam, braces and a little thatched cap; the log leaf stands open inwards
    for x in (G0, G1):
        log((x, GY, 0), (x, GY, 2.22), .115, .10, tone=1); 
        for z in (.25, .95, 1.62): lash((x, GY, z), .11, turns=4, t=.018)
        s = 1 if x == G0 else -1; log((x + s * .05, GY, 1.60), (x + s * .36, GY, 1.98), .045, cut=False)
    log((G0 - .28, GY, 2.02), (G1 + .28, GY, 2.02), .085); log((G0 - .20, GY, 1.80), (G1 + .20, GY, 1.80), .05, tone=1)
    for k in range(5): log((G0 + .2 + k * .225, GY, 1.80), (G0 + .2 + k * .225, GY, 2.0), .03, tone=k, cut=False)
    thatch((G0 + G1) / 2, GY, 2.14, .92, .27, 2.46, .66); ridge((G0 + G1) / 2, GY, 2.47, .66, .06)
    for i in range(6): p = (G0 + .06, GY + .20 + i * .165); log((*p, .06), (*p, 1.25 + U(-.03, .03)), .068, tone=i + 1)
    for z in (.3, 1.0): log((G0 + .14, GY + .1, z), (G0 + .14, GY + 1.1, z), .04, tone=2)
    # shelter: great posts, braces, half-height back wall, long roof
    X0, X1, Y0, Y1, H = -1.18, 1.42, .46, 1.58, 2.02; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    box(X1 - X0, .07, 1.30, (cx, Y1, .65), MUD()); log((X0, Y1 - .02, 1.30), (X1, Y1 - .02, 1.30), .065, tone=3, cut=False); box(X1 - X0 + .02, .08, .26, (cx, Y1, .13), mat('#b0603a', .95, noise=.12, scale=9))
    for z in (.55, 1.25): log((X0, Y1 - .05, z), (X1, Y1 - .05, z), .045, tone=1)
    xs = [X0, cx + .10, X1]
    for y in (Y0, Y1):
        for k, x in enumerate(xs):
            log((x, y, 0), (x, y, H), .10, .09, tone=k + 1, cut=False)
            for z in (.22, 1.45): lash((x, y, z), .10, turns=4, t=.018)
            for s in (-1, 1):
                if X0 <= x + s * .3 <= X1: log((x, y, 1.62), (x + s * .34, y, H - .02), .042, cut=False)
    for x in (X0, X1): log((x, Y0 + .02, 1.62), (x, Y0 + .36, H - .02), .042, cut=False); log((x, Y1, 1.62), (x, Y1 - .34, H - .02), .042, cut=False)
    for z in (.45, .95): log((X1, Y0, z), (X1, Y1, z), .05, tone=1, cut=False)
    for y in (Y0, Y1): log((X0 - .26, y, H), (X1 + .26, y, H), .075)
    for x in (X0, X1): log((x, Y0 - .24, H + .05), (x, Y1 + .22, H + .05), .065)
    thatch(cx, cy, H + .06, 1.62, .88, H + .88, .98, bands=(.33, .66)); ridge(cx, cy, H + .90, .98)
    # the elephant, tethered
    b = Beast('elephant', '#77736f'); b.show(-1); b.pose({'FL': (8, -4), 'RR': (-6, 0)}, neck=-4, tail=6, ear=24); b.root.rotation_euler = (0, 0, R(-112)); b.root.location = (.30, -.08, .01)
    for j, _ in b.ears:   # broader, paler ears so the head reads at this size
        j.scale = (1.25,) * 3
        for o in list(j.children): o.data.materials[0] = mat('#b8988a', .9, noise=.12, scale=12)
        tube([(x, 0, z) for x, z in ((0, .10), (-.13, .15), (-.27, .10), (-.31, -.05), (-.26, -.22), (-.15, -.34), (-.05, -.26))], .016, mat('#3f3a39', .9), j)
    # cut cane and leaves, feeding trough, water jar, team banners
    S = Strands(); green = ['#6d8f34', '#829f42', '#557629', '#98ad50']
    for i in range(15):
        x = .98 + (i % 5) * .085 + U(-.02, .02); y = .34 - (i // 5) * .085; rod((x, y - .16, .02), (x + U(-.05, .05), y + .12, .80 + U(-.08, .08)), .036, mat(rnd.choice(['#7f8f3a', '#98994a', '#b09a4e', '#6b7a34']), .7, noise=.2, scale=20), seg=8)
        for k in range(4): p = Vector((x, y + .12, .80)); d = Vector((U(-.12, .12), U(-.15, .1), 0)); S.blade([p, p + d * .6 + Vector((0, 0, .14)), p + d * 1.6 + Vector((0, 0, .10))], [.022, .026, .004], tint(green), Vector((.7, .7, 0)))
    S.make()
    for z in (.28, .60): tube([(.93, .00 + z * .28, z), (1.15, -.06 + z * .28, z), (1.37, .00 + z * .28, z)], .022, mat('#d0a75c', .95))
    trough(1.02, -.92, .80, .42, .24, mat('#5e7d2b', 1), True); hay(1.02, -.92, .33, .15, .20, 260, .22, green, '#43581f')
    hay(1.45, -.30, .26, .30, .42, 420, .01, green + ['#c9b04e'], '#43581f')
    litter(.4, 1.6, -1.3, .2, 110, .016, green + HAY); litter(-1.0, 1.2, .5, 1.4, 160)
    banner(-1.80, -1.90, 1.75, .36, .80); banner(1.62, -1.93, 1.55, .36, .78)
    pebbles([(-.6, -1.2, .05), (.5, -1.3, .035), (-1.1, -.4, .04), (-.9, .3, .05), (.3, -1.55, .03), (-1.4, .9, .06)])


# ------------------------------------------------------------------ rice field
def bank(pts, w, h, m):
    """A low rounded earth bank through pts."""
    P = [Vector((*p, 0)) for p in pts]; V, F = [], []; rows = []
    for a, b in zip(P, P[1:]):
        n = max(2, int((b - a).length / .09)); rows += [(a.lerp(b, k / n), (b - a).normalized()) for k in range(n + 1)]
    for p, d in rows:
        s = Vector((-d.y, d.x, 0)); q = w * U(.88, 1.1); t = h * U(.85, 1.12)
        for c, z in ((-1, 0), (-.72, .62), (-.3, .96), (.3, 1), (.72, .62), (1, 0)): V.append(p + s * c * q + Vector((0, 0, t * z)))
    for i in range(len(rows) - 1): F += [(i * 6 + k, i * 6 + k + 1, i * 6 + k + 7, i * 6 + k + 6) for k in range(5)]
    mesh(V, F, m)


def farm():
    E = 1.42; soil = mat('#a06c38', 1, noise=.24, scale=9, bump=.6); wet = mat('#6b4a2a', .7, noise=.25, scale=8); water = WATER()
    earth(1.50, 1.50, .02, '#a3743f')
    CX = 1.16   # an irrigation ditch runs along the right-hand edge
    box(CX + E - .12, 2 * E - .1, .03, ((CX - E) / 2 - .02, 0, .02), wet); box(.17, 2 * E, .02, (1.285, 0, .035), water)
    for x0, x1, y0, y1 in ((-1.34, -.16, .06, 1.34), (-1.34, -.16, -1.34, -.06)): box(x1 - x0, y1 - y0, .02, ((x0 + x1) / 2, (y0 + y1) / 2, .036), mat('#46705c', .25, noise=.4, scale=6))
    S = Strands(); greens = ['#5f9a2c', '#74ad38', '#4c8226', '#86bb45']; young = ['#a9c84a', '#bfd45c', '#94b83e']; gold = ['#f0bf3c', '#e2a72c', '#f7d264', '#cf9226']; stem = ['#7d9a34', '#93a63c', '#6a872c']
    def plant(x, y, h, leaf, head, nb, nh):
        for k in range(nb + nh):
            a = U(0, 6.283); d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((x, y, .03)) + d * U(.0, .025); ear = k >= nb; q = h * (U(.9, 1.05) if ear else U(.6, .95)); o = U(.035, .075) if ear else U(.04, .09); side = Vector((.7071, .7071, 0))
            pts = [p, p + d * o * .35 + Vector((0, 0, q * .7)), p + d * o + Vector((0, 0, q)), p + d * (o * 1.75) + Vector((0, 0, q * .80))]
            if ear:
                S.blade(pts[:3], [.010, .010, .010], tint(leaf), side); c = tint(head, .85, 1.12); e = pts[3] + d * .015 - Vector((0, 0, .025)); S.blade([pts[2] - d * .02, pts[2] + d * .025, pts[3], e], [.015, .026, .024, .010], c, side)
                S.blade([pts[2] - d * .02 + Vector((0, 0, .008)), pts[2] + d * .025 + Vector((0, 0, .012)), pts[3]], [.008, .010, .006], [min(1, v * 1.35) for v in c], side)
            else: S.blade(pts, [.013, .017, .014, .003], tint(leaf, .75, 1.15), side)
    def plot(x0, x1, y0, y1, rows, step, *kind):
        for r in range(rows):
            x = x0 + (r + .5) * (x1 - x0) / rows
            bank([(x, y0), (x, y1)], .085, .05, wet)
            for k in range(round((y1 - y0) / step)): plant(x + U(-.015, .015), y0 + (k + .5) * step + U(-.015, .015), *kind)
    plot(-1.32, -.17, .08, 1.30, 3, .165, .20, greens, young, 10, 7); plot(-1.32, -.17, -1.30, -.08, 4, .165, .15, greens, young, 11, 0)
    plot(-.03, 1.06, -1.30, 1.30, 3, .165, .215, stem, gold, 8, 11)
    S.make()
    for p in ([(-E, -E), (-E, E)], [(-E, E), (E, E)], [(-E, -E), (E, -E)], [(E, -E), (E, E)], [(CX, -E), (CX, .20)], [(CX, .38), (CX, E)], [(-.10, -E), (-.10, E)], [(-E, 0), (-.10, 0)]): bank(p, .062, .10, soil)
    G = Strands()
    for k in range(150):   # weeds along the banks
        s = U(-E, E); x, y = rnd.choice([(-E, s), (s, E), (s, -E), (E, s), (-.10, s), (CX, s)]); x += U(-.05, .05); y += U(-.05, .05); c = tint(['#6f9a35', '#88ad45', '#557d2a'])
        for j in range(3): q = Vector((x + U(-.03, .03), y + U(-.03, .03), .07)); G.blade([q, q + Vector((U(-.03, .03), U(-.03, .03), U(.05, .09)))], [.016, .005], c, Vector((.7, .7, 0)))
    G.make()
    # sluice boards, stakes, a cloth marker, a sheaf left on the bank
    for y in (.17, .41): box(.10, .05, .19, (CX, y, .09), wood('z', 1))
    box(.03, .24, .10, (CX, .29, .07), wood('y', 3))
    for x, y in ((-E, -E), (-E, E), (E, E), (E, -E), (-.10, -E), (-.10, E), (E, 0), (-E, 0)): log((x, y, 0), (x, y, .24), .034, .028, tone=1)
    log((-.10, -E - .01, 0), (-.10, -E - .01, .44), .020, cut=False); n = 6; v = []
    for i in range(n + 1):
        for z in (.43, .20): v.append((-.10 + .34 * i / n, -E - .03 + .02 * math.sin(i * 1.3), z - (z - .315) * (i / n) * .5))
    mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mat(TEAM, .8))


run({'stable': dict(fn=stable, size=3, up=200), 'elephantpen': dict(fn=elephantpen, size=4, up=240, colours=72), 'farm': dict(fn=farm, size=3)})
