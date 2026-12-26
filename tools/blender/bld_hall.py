"""Royal Hall, watchtower and building sites, in the pixel style. See kit.py for how to run."""
from kit import *

PI2 = 2 * math.pi
WOOD = lambda: mat('#7a4526', .8, noise=.32, scale=14, bump=.4, grain=(3, 3, .5))
WOOD2 = lambda: mat('#8f5a31', .8, noise=.28, scale=14, bump=.4, grain=(3, 3, .5))
DARK = lambda: mat('#1d120b', 1)
GOLD = lambda: mat('#e8ae34', .38, .55)
STONE = lambda: mat('#b99c68', .9, noise=.16, scale=9, bump=.3)
MUD = lambda: mat('#ffe3aa', .95, noise=.05, scale=4)
TIMB = lambda: mat('#bf844c', .8, noise=.22, scale=14, bump=.3, grain=(3, 3, .5))      # paler, planed timber for railings and arches
ROPE = lambda: mat('#c9a566', .95, noise=.3, scale=40)
RED = lambda: mat('#b0583a', .95, noise=.14, scale=9)
CLOTH = lambda: mat(TEAM, .8)


# ------------------------------------------------------------------ reusable helpers
class Blocks:
    """Many small coloured blocks joined in one mesh: bricks, planks, kerbs."""
    def __init__(self): self.v, self.f, self.c = [], [], []

    def add(self, x, y, z, sx, sy, sz, cols, rot=0., j=0.):
        c, s = math.cos(R(rot)), math.sin(R(rot)); i = len(self.v); g = rnd.uniform(.86, 1.1); col = [q * g for q in lin(rnd.choice(cols))]
        for a in (-.5, .5):
            for b in (-.5, .5):
                for d in (-.5, .5):
                    p, q = a * sx + rnd.uniform(-j, j), b * sy + rnd.uniform(-j, j); self.v.append((x + p * c - q * s, y + p * s + q * c, z + d * sz)); self.c.append(col)
        self.f += [(i + a, i + b, i + e, i + d) for a, b, e, d in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]

    def done(self, m=None): return mesh(self.v, self.f, m or mat('#ffffff', .95, vcol=True, noise=.12, scale=16), cols=self.c, smooth=False)


BRICK = ['#b98a58', '#a97c4c', '#c49762', '#9a6f42', '#b18452']     # sun-dried mud brick: fired brick was rare this early
KERB = ['#b99c68', '#ab8e5c', '#c6aa78', '#a08352']
GOLDEN, WORN = [lin(c) for c in ('#d8b263', '#cfa656', '#e0bf78', '#c59b4c')], [lin(c) for c in ('#a58a58', '#97794a', '#b0935c', '#8a6c40')]      # fresh straw and weathered straw


def bricks(B, x0, y0, x1, y1, z0, courses, bl=.17, bh=.075, bd=.10, cols=BRICK):
    """A course-laid wall along a line, joints staggered."""
    L = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(y1 - y0, x1 - x0)); n = max(1, round(L / bl)); w = L / n
    for c in range(courses):
        for k in range(n + c % 2):
            lo, hi = max(0, (k - .5 * (c % 2)) * w), min(L, (k + 1 - .5 * (c % 2)) * w); t = (lo + hi) / 2 / L
            B.add(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (c + .5) * bh, hi - lo - .018, bd, bh - .014, cols, a)


def kerb(B, X, Y, z=.05, w=.11, cx=0, cy=0, bl=.26, cols=KERB):
    X -= w / 2; Y -= w / 2
    for x0, y0, x1, y1 in ((-X, -Y, X, -Y), (X, -Y, X, Y), (X, Y, -X, Y), (-X, Y, -X, -Y)): dx, dy = w / 2 * ((x1 > x0) - (x1 < x0)), w / 2 * ((y1 > y0) - (y1 < y0)); bricks(B, cx + x0 - dx, cy + y0 - dy, cx + x1 - dx, cy + y1 - dy, 0, 1, bl, z, w, cols)


def curve(pts):
    """Smooth line through points, read by distance: f(0) is the start, f(1) the end."""
    q = spline(pts, 8); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); d /= d[-1]
    return lambda t: [float(np.interp(t, d, q[:, k])) for k in range(q.shape[1])]


def straw(at, courses, parent=None, thick=.052, step=.0125, skip=None, fringe=.075):
    """Thick layered thatch over any surface: at(q, t) is a point, q from eaves 0 to top 1, t along the course (anticlockwise from above).
    Each course is a dense comb of thin stalks with a ragged lower edge standing clear of the course below; colour drifts from fresh to weathered in streaks."""
    n = 44; ok = lambda p: not (skip and skip(p)); P = [at(i / 12, k / n) for i in range(13) for k in range(n + 1)]; w = n + 1
    mesh(P, [(i * w + k, i * w + k + 1, i * w + k + w + 1, i * w + k + w) for i in range(12) for k in range(n) if ok(P[i * w + k]) and ok(P[i * w + k + 1])], mat('#8a6733', 1), parent, smooth=False)
    V, F, C = [], [], []; a, b, c = (rnd.uniform(0, 6) for _ in range(3))
    for ci in range(-1, courses):      # the extra first one hangs below as a dark, thick eaves edge
        q0 = max(0, ci) / courses; q1 = min(1, q0 + 1.6 / courses); ln = sum((at(q0, (k + 1) / n) - at(q0, k / n)).length for k in range(n)); nb = max(6, int(ln / step))
        sg = nx = 0
        for k in range(nb + 1):
            t = min(1, max(0, (k + rnd.uniform(-.5, .5)) / nb)); u = t * ln
            wob = (.17 * math.sin(u * 3.1 + a + ci * 2.4) + .12 * math.sin(u * 7.7 + b + ci * 1.7) + rnd.uniform(-.10, .10)) / courses if ci > 0 else 0; qa = q0 + wob      # hand-laid courses never run quite level
            lo, mi, hi = at(qa, t), at((qa + q1) / 2, t), at(q1, t)
            if not ok(lo): continue
            side = (at(q0, min(1, t + .01)) - at(q0, max(0, t - .01))).normalized(); dn = (lo - mi).normalized(); nrm = side.cross(-dn).normalized()
            if k >= nx: sg = rnd.uniform(0, 1); nx = k + rnd.randint(2, 9)       # stalks clump in small tufts
            lo = lo + dn * ((.055 if ci < 0 else 0) + fringe * (.45 * sg + rnd.uniform(0, .55))); sv = side * rnd.uniform(.008, .014); th = thick * (.35 if ci < 0 else 1) + rnd.uniform(-.006, .008); j = len(V)
            V += [lo - sv + nrm * th, lo + sv + nrm * th, mi - sv + nrm * th * .72, mi + sv + nrm * th * .72, hi - sv + nrm * .006, hi + sv + nrm * .006, lo - sv, lo + sv]
            F += [(j, j + 1, j + 3, j + 2), (j + 2, j + 3, j + 5, j + 4), (j + 6, j + 7, j + 1, j)]
            m = .52 + .62 * math.sin(u * 2.1 + a + 1.3 * math.sin(q0 * 5 + b)) + .22 * math.sin(u * 5.3 + c + q0 * 4) + .10 * (sg - .5) + rnd.uniform(-.22, .22) + .25 * (.45 - q0)      # 0 fresh, 1 weathered: rain wears the lower part most
            m = min(1, max(0, m)); g = rnd.uniform(.92, 1.06) * (.97 + .05 * sg) * (.62 if ci < 0 else 1); col = [x * g for x in mixed(rnd.choice(GOLDEN), rnd.choice(WORN), m)]
            C += [[x * 1.06 for x in col]] * 2 + [[x * .92 for x in col]] * 2 + [[x * .70 for x in col]] * 2 + [[x * .62 for x in col]] * 2
    return mesh(V, F, mat('#ffffff', .95, vcol=True), parent, cols=C, smooth=False)


def canopy(cx, cy, ex, ey, z0, d, h, courses=3, skip=None):
    """Rounded straw awning right round a building: outer half sizes ex, ey at z0, curling in by d and up by h."""
    f = curve([(0, 0), (.10, .34), (.36, .70), (.72, .92), (1, 1)])
    P = lambda q, sx, sy: (lambda c: Vector((cx + sx * (ex - d * c[0]), cy + sy * (ey - d * c[0]), z0 + h * c[1])))(f(q))
    for a, b in (((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1)), ((1, -1), (1, 1))): straw(lambda q, t: P(q, *a).lerp(P(q, *b), t), courses, skip=skip)
    for a in ((1, 1), (1, -1), (-1, -1)): tube([P(i / 8, *a) + Vector((a[0] * .02, a[1] * .02, .035)) - Vector((0, 0, .05 * (i == 0))) for i in range(9)], [.05] * 8 + [.03], mat('#bf9a56', .95, noise=.3, scale=30))      # straw roll down each corner


ROOF = [(0, 1.05), (.30, .975), (.60, .83), (.85, .62), (.985, .38), (1.04, .17), (1.07, 0)]       # half section of a vault, top to eaves, for unit width and height
ARCH = [(0, 1.02), (.13, .945), (.36, .885), (.64, .74), (.85, .52), (.92, .30), (.86, .12), (.74, 0)]     # horseshoe arch with a small point


def hoop(half, W, H, n=40):
    """The whole arch as (across, height) points from one foot over the top to the other."""
    f = curve([(x * W, z * H) for x, z in half]); a = [f(1 - k / (n // 2)) for k in range(n // 2 + 1)]; return [(-x, z) for x, z in a] + [(x, z) for x, z in a[-2::-1]]


def band(p, x0, x1, t, m, parent):
    """Curved timber: the arch line p made t thick, from x0 to x1 along the vault."""
    n = len(p); V, F = [], []
    for k in range(n):
        a, b = p[max(k - 1, 0)], p[min(k + 1, n - 1)]; L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, nz = -(b[1] - a[1]) / L * t / 2, (b[0] - a[0]) / L * t / 2
        V += [(x0, p[k][0] - nx, p[k][1] - nz), (x1, p[k][0] - nx, p[k][1] - nz), (x1, p[k][0] + nx, p[k][1] + nz), (x0, p[k][0] + nx, p[k][1] + nz)]
    for k in range(n - 1): F += [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for i in range(4)]
    F += [(0, 1, 2, 3), (4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4)]; return mesh(V, F, m, parent, smooth=False)


def finial(x, y, z, s=.10, parent=None, m=None):
    """Round water-pot finial with a spike."""
    loft([(0, s * .7, s * .7), (.2 * s, s * .45, s * .45), (.55 * s, s * 1.0, s * 1.0), (1.05 * s, s * 1.12, s * 1.12), (1.55 * s, s * .6, s * .6), (1.8 * s, s * .36, s * .36), (2.05 * s, s * .62, s * .62), (2.25 * s, s * .3, s * .3), (3.1 * s, .006, .006)], m or GOLD(), parent, (x, y, z), seg=12, sub=2)


def vault(loc, rot, x0, L, W, H, courses, pots=0, detail=2, ps=.075):
    """Wagon-vault thatch from x0 to L along its own +X, with a horseshoe gable at L. rot turns it (-90 faces the entrance side). W, H: half width and height."""
    j = joint(None, loc); j.rotation_euler = (0, 0, R(rot)); wood, tim, dark, gold = WOOD2(), TIMB(), DARK(), GOLD(); f = curve([(x * W, z * H) for x, z in ROOF[::-1]])
    def at(sg):
        def g(q, t): w, z = f(q); return Vector((x0 + (L - x0) * (t if sg < 0 else 1 - t), sg * w, z))
        return g
    for sg in (-1, 1): straw(at(sg), courses, j, thick=.052 if detail > 1 else .04, step=.0125 if detail > 1 else .011, fringe=.05 if detail > 1 else .03)
    k = min(1., W / .8) if detail > 1 else .5; roof, arch = hoop(ROOF, W, H), hoop(ARCH, W, H)
    # straw edge combed over the end, then the timber arch, its ribs and purlin ends, then the dark hollow
    band([(a, b + .018) for a, b in hoop(ROOF, W + .012, H + .012)], L - .02, L + .045 * k, .10 * k, mat('#c39c55', .95, noise=.35, scale=26), j)
    ar = lambda s: [(a * s, b * s) for a, b in arch]
    band(ar(.985), L - .06, L + .10 * k, .075 * k, tim, j); band(ar(.985), L + .08 * k, L + .115 * k, .022, gold, j)
    in_ = L - .20 * k; mesh([(in_, 0, .02)] + [(in_, a, b) for a, b in ar(1.0)], [(0, i + 1, i + 2) for i in range(len(arch) - 1)], dark, j, smooth=False)
    for i, s in enumerate((.80, .60) if detail > 1 else (.72,)): band(ar(s), in_, L - .03 - .05 * i, .045 * k, wood if i else tim, j)
    m = 13 if detail > 1 else 7
    for i in range(1, m): a, b = ar(.89)[round(i * (len(arch) - 1) / m)]; rod((in_, a, b), (L + .035 * k, a, b), .024 * k + .004, tim, j, seg=6)
    bw = .80 * W; box(.10 * k, 2 * bw, .06 * k, (L - .02, 0, .035), tim, j)
    if detail > 1:
        zt = .30 * H; box(.07, 1.60 * W, .055, (L - .06, 0, zt), tim, j)
        for a in (-.52, -.26, 0, .26, .52): box(.05, .042, zt, (L - .06, a * W, zt / 2), wood, j)
        for a in (-.39, -.13, .13, .39): ball(.055 * k, RED(), j, (L - .07, a * W, zt * .55), (.35, 1, 1), seg=10); ball(.024 * k, mat('#f6ecd6', .9), j, (L - .05, a * W, zt * .55), (.4, 1, 1), seg=8)
        for a in (-.30, -.10, .10, .30): rod((L - .10, a * W, zt), (L - .10, a * W, zt + (.30 - abs(a) * .45) * H), .018, wood, j, seg=6)       # upright lattice in the opening
    # straw roll and timber beam on the ridge, lashed down, with a row of pots
    z = H * 1.05 + .035 * k; tube([(x0 + (L + .03 - x0) * i / 10, 0, z) for i in range(11)], .085 * k, mat('#b8924e', .95, noise=.3, scale=26, grain=(.4, 4, 4)), j)
    nb = max(2, round((L - x0) / .34)); o = ROPE()
    for i in range(nb + 1): x = x0 + .06 + (L - x0 - .08) * i / nb; tube([(x, (.095 * k) * math.cos(a), z + (.095 * k) * math.sin(a)) for a in (PI2 * q / 12 for q in range(12))], .016 * k + .003, o, j, closed=True, seg=6)
    for i in range(pots): finial(x0 + (L - x0) * (i + 1) / (pots + 1), 0, z + .055 * k, ps, j)
    return j, z


def ring(x, y, z, r, t, m, axis='z'):
    tube([(x, y + r * math.cos(a), z + r * math.sin(a)) if axis == 'x' else (x + r * math.cos(a), y + r * math.sin(a), z) for a in (PI2 * i / 14 for i in range(14))], t, m, closed=True)


def bud(x, y, z, s=.10, m=None):
    """Gilded lotus-bud finial."""
    m = m or GOLD(); loft([(0, s * .45, s * .45), (.25 * s, s * .5, s * .5), (.4 * s, s * .3, s * .3), (.7 * s, s * .85, s * .85), (1.3 * s, s * .95, s * .95), (1.9 * s, s * .45, s * .45), (2.4 * s, .01, .01)], m, None, (x, y, z), seg=12, sub=3)


def cloth(x, y, z, w, h, axis='x', tail=.22, wave=.025, trim=True):
    """Swallow-tailed team banner hanging from a gilded bar; axis is the way the bar runs. The face looks to -Y or +X."""
    n, m = 8, 10; V = []; g = GOLD()
    pt = lambda u, d, o=0: (x + u * w, y - wave * math.sin(d * 5 + u * 3) * d - o, z - d) if axis == 'x' else (x + wave * math.sin(d * 5 + u * 3) * d + o, y + u * w, z - d)
    for i in range(m + 1):
        for k in range(n + 1): u = k / n - .5; V.append(pt(u, (h - tail * (1 - abs(u) * 2)) * i / m))
    mesh(V, [(i * (n + 1) + k, i * (n + 1) + k + 1, i * (n + 1) + n + 2 + k, i * (n + 1) + n + 1 + k) for i in range(m) for k in range(n)], CLOTH())
    rod(pt(-.62, 0), pt(.62, 0), .028, g)
    for s in (-.64, .64): ball(.045, g, None, pt(s, 0), seg=10)
    if trim: tube([pt(-.5, h, .012), pt(-.25, h - tail / 2, .012), pt(0, h - tail, .012), pt(.25, h - tail / 2, .012), pt(.5, h, .012)], .018, g)


def pennant(x, y, z0, z1, L=.6, h=.34, dx=1, dy=0):
    rod((x, y, z0), (x, y, z1), .026, WOOD(), r2=.02); bud(x, y, z1, .045); V = []; nn = 10
    for i in range(nn + 1):
        t = i / nn; o = .05 * math.sin(i * .9)
        for s in (0, 1): V.append((x + dx * L * t - dy * o, y + dy * L * t + dx * o, z1 - .06 - s * h * (1 - t * .75) - h * .30 * t - .04 * t))
    mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(nn)], CLOTH())


def rail(x0, y0, x1, y1, z, h=.34, gap=.25, m=None, disc=True):
    """Post-and-crossbar railing: square uprights, three lens-shaped bars through them, a heavy rounded coping."""
    w, c = m or TIMB(), mat('#cf9a5e', .8, noise=.15, scale=14); L = math.hypot(x1 - x0, y1 - y0); ang = math.degrees(math.atan2(y1 - y0, x1 - x0)); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; n = max(1, round(L / gap)); ox, oy = (y1 - y0) / L, -(x1 - x0) / L
    for q in (.24, .48, .72): box(L, .030, h * .135, (mx, my, z + h * q), w, rot=(0, 0, ang))
    tube([(x0, y0, z + h * .98), (mx, my, z + h * .98), (x1, y1, z + h * .98)], .042, c, seg=8)
    for k in range(n + 1):
        t = k / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; box(.068, .068, h * .92, (x, y, z + h * .46), w, rot=(0, 0, ang))
        if disc: ball(.026, mat('#f1dcae', .9), None, (x + ox * .036, y + oy * .036, z + h * .50), seg=8)


def pillar(x, y, z0, z1, r=.075):
    """Round timber pillar: square foot, gilded bands, spreading bracket capital."""
    w, g = WOOD(), GOLD(); H = z1 - z0
    box(r * 3, r * 3, .07, (x, y, z0 + .035), w); loft([(.05, r * 1.25, r * 1.25), (.16, r, r), (H * .6, r * .95, r * .95), (H - .10, r * .85, r * .85)], w, None, (x, y, z0), seg=14, sub=2)
    for z in (.12, H * .72): loft([(z, r * 1.22, r * 1.22), (z + .035, r * 1.32, r * 1.32), (z + .07, r * 1.22, r * 1.22)], g, None, (x, y, z0), seg=14, sub=2)
    loft([(H - .20, r, r), (H - .13, r * 1.7, r * 1.7), (H - .10, r * 1.7, r * 1.7)], g, None, (x, y, z0), seg=14, sub=2)
    for s in ((.34, .10), (.10, .34)): box(*s, .08, (x, y, z1 - .05), w)


def ground(X, Y, m=None, z=.02):
    box(2 * X, 2 * Y, z, (0, 0, z / 2), m or mat('#b4703e', 1, noise=.24, scale=5))


# ------------------------------------------------------------------ Royal Hall
def hallsize(X0=1.70, g=1.93):
    """How wide the Royal Hall stands, in every age (26 December: the heart of a town must be clearly its greatest house, 'a bit wider').
    Gives the half width of the plinth and the half sizes of the paved plot. HALL=4 (usual): the plot stays 4 x 4 tiles and the plinth fills it
    from side to side; nothing that stands on the ground passes the edge of the tiles, only the eaves do. HALL=5: a plot of 5 x 5 tiles with a
    still wider house. HALL=old: as it was until 26 December."""
    k = os.environ.get('HALL', 'old')      # old: the hall as the game has it, the middle of the compound (hallcourt.py); 4: a wider house on the same plot, a trial that was not chosen      # HALLTILES below follows it
    return (X0, g, g) if k == 'old' else (X0 + .50, g + .50, g + .50) if k == '5' else (X0 + .26, g, g)


def elephant(x, y, z, k, m):
    """Carved elephant looking to -Y."""
    j = joint(None, (x, y, z)); j.rotation_euler = (0, 0, R(-90)); j.scale = (k,) * 3; b = lambda *a, **q: ball(*a, **q)
    sweep([(-.50, .50, .10, .12), (-.44, .56, .24, .24), (-.15, .62, .28, .27), (.15, .62, .27, .26), (.36, .66, .20, .22)], m, j, seg=16)
    for lx in (-.32, .24):
        for ly in (-.15, .15): loft([(0, .105, .105), (.05, .10, .10), (.35, .10, .10), (.55, .13, .13)], m, j, (lx, ly, 0), seg=12, sub=2)
    b(.22, m, j, (.48, 0, .82), (1, .95, 1.15)); b(.12, m, j, (.44, 0, 1.02), (1, 1.2, .8))
    tube([(.62, 0, .80), (.74, 0, .62), (.77, 0, .38), (.76, 0, .18), (.86, 0, .10), (.93, 0, .18)], [.115, .095, .07, .055, .045, .035], m, j)
    for s in (-1, 1):
        b(.20, m, j, (.36, s * .24, .78), (.85, .22, 1.15), (0, 0, s * 24)); tube([(.60, s * .11, .68), (.76, s * .14, .58), (.90, s * .13, .62)], [.032, .028, .014], mat('#fff3d8', .6), j)
        b(.028, DARK(), j, (.62, s * .155, .88), seg=8)
    tube([(-.52, 0, .66), (-.58, 0, .50), (-.57, 0, .25)], .025, m, j)
    o, rows = sweep([(-.30, .62, .275, .27), (-.05, .63, .285, .275), (.16, .63, .275, .265)], CLOTH(), j, sub=2, seg=16, arc=(-12, 192), grow=.018)
    tube(rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[1:-1]][::-1], .026, GOLD(), j, seg=6, closed=True)


def peacock(x, y, z, s, k=.5):
    """Gilded peafowl with its tail raised, looking out along the ridge."""
    g = mat('#f0b838', .42, .5); j = joint(None, (x, y, z)); j.scale = (s * k, k, k)
    ball(.24, g, j, (0, 0, .24), (1.35, .8, .85)); tube([(.18, 0, .28), (.34, 0, .46), (.36, 0, .70), (.44, 0, .86)], [.15, .10, .07, .06], g, j)
    ball(.10, g, j, (.47, 0, .90), (1.1, .8, .9)); rod((.54, 0, .90), (.70, 0, .84), .04, g, j, r2=.01)
    for i in range(3): rod((.45, 0, .97), (.36 + i * .08, 0, 1.16), .022, g, j)
    d = mat('#a5641c', .6, .3)
    for i in range(8):
        a = R(70 + i * 15); p = Vector((-.10 + .82 * math.cos(a), 0, .26 + .82 * math.sin(a))); rod((-.10, 0, .26), p, .05, g, j, r2=.10); ball(.115, g, j, p, (1, .7, 1), seg=10); ball(.06, d, j, p + Vector((0, -.07, 0)), seg=8)


HALLTILES = 5 if os.environ.get('HALL') == '5' else 4       # tiles along one side of the hall's plot


def town():
    """A two-storeyed timber palace after the carved ones at Bharhut and Sanchi: pillared hall, railed terrace, long wagon-vault roof."""
    wood, w2, dark, gold, stone, mud, red, tim = WOOD(), WOOD2(), DARK(), GOLD(), STONE(), MUD(), RED(), TIMB(); white = mat('#f6ecd6', .9)
    X, GX, GY = hallsize(); ground(GX, GY); B = Blocks(); kerb(B, GX + .06, GY + .06, .06, .12)
    Y0, Y1, F = -1.02, 1.74, .56; cy = (Y0 + Y1) / 2; Yh = (Y1 - Y0) / 2     # plinth and its floor height
    # mud-brick plinth with a plastered, painted band between timber posts
    box(2 * X, 2 * Yh, F - .04, (0, cy, (F - .04) / 2), mud)
    for a in ((-X - .03, Y0 - .03, X + .03, Y0 - .03), (X + .03, Y0 - .03, X + .03, Y1 + .03)): bricks(B, *a, 0, 3, .19, .085, .12)
    for x in (-X, -1.70, -1.18, 1.18, 1.70, X): box(.12, .10, F, (x, Y0 - .03, F / 2), w2)
    for k in range(5): box(.10, .12, F, (X + .03, Y0 + k * 2 * Yh / 4, F / 2), w2)
    box(2 * X + .16, 2 * Yh + .16, .07, (0, cy, F - .03), tim)
    nk = round(2 * X / .283)
    for k in range(nk): B.add(-X + (k + .5) * 2 * X / nk, Y0 + .27, F + .012, 2 * X / nk - .02, .60, .02, ['#a87044', '#9a6238', '#b57c4c'])
    for k in range(4):
        for i in (-1, 0, 1): y = Y0 + (k + .5) * Yh / 2 + i * .17; ball(.052, red, None, (X, y, .385), (.25, 1, 1), seg=10); ball(.02, white, None, (X + .012, y, .385), (.4, 1, 1), seg=8)
    # hall walls: white plaster, red dado with a dotted line, entrance block standing forward
    wx, wy = 1.26, -.52; H = 1.28; top = F + H; dy = -.84
    box(2 * wx, 1.86, H, (0, wy + .93, F + H / 2), mud); box(2 * wx + .03, 1.89, .26, (0, wy + .93, F + .13), red); box(2 * wx + .04, 1.90, .035, (0, wy + .93, F + .275), white)
    for k in range(9): ball(.026, white, None, (wx + .015, wy + .12 + k * .20, F + .15), (.4, 1, 1), seg=8)
    box(1.16, .40, H + .12, (0, dy + .20, F + H / 2 + .06), mud); box(1.18, .42, .26, (0, dy + .20, F + .13), red); box(1.19, .43, .035, (0, dy + .20, F + .275), white)
    box(.62, .05, 1.12, (0, dy - .01, F + .56), dark)
    for s in (-1, 1):      # carved door posts, leaves folded back, curtains in the owner's colour
        box(.10, .13, 1.18, (s * .35, dy - .04, F + .59), tim); box(.035, .14, 1.16, (s * .35, dy - .05, F + .58), gold)
        cloth(s * .20, dy - .06, F + 1.10, .20, .74, tail=.10, trim=True, wave=.01)
    box(.96, .15, .10, (0, dy - .04, F + 1.19), tim); box(1.0, .10, .03, (0, dy - .08, F + 1.255), gold)
    def window(x, y, z, side, w=.30, h=.42):
        s = lambda a, b, c: (a, b, c) if side == 'S' else (b, a, c)
        box(*s(w, .06, h), (x, y, z), tim); box(*s(w - .09, .07, h - .09), (x, y, z), dark)
        for d in (-.25, 0, .25): box(*s(.022, .09, h - .08), (x + d * w, y, z) if side == 'S' else (x, y + d * w, z), tim)
    for x in (-.88, .88): window(x, wy - .01, F + .68, 'S')
    for y in (-.12, .46, 1.04): window(wx + .01, y, F + .72, 'E')
    # pillars, beam, railings
    px, y0, y1 = X - .13, Y0 + .13, Y1 - .13; ys = [y0 + k * (y1 - y0) / 4 for k in range(5)]
    for x in sorted({-px, -1.56, -1.05, -.60, .60, 1.05, 1.56, px} if X > 1.9 else {-px, -1.05, -.60, .60, 1.05, px}): pillar(x, y0, F, top)
    pillar(px, y1, F, top)
    for y in ys[1:4]: pillar(px, y, F, top)
    for y in (y0, y1): box(2 * px + .3, .11, .11, (0, y, top + .05), w2)
    for x in (-px, px): box(.11, y1 - y0 + .3, .11, (x, (y0 + y1) / 2, top + .05), w2)
    for s in (-1, 1): rail(s * .70, Y0, s * X, Y0, F)
    rail(X, Y0, X, Y1, F); rail(-X, Y1, -X, Y0, F)
    for x, y in ((X, Y0), (-X, Y0), (X, Y1)): box(.12, .12, .42, (x, y, F + .21), tim); finial(x, y, F + .42, .055)
    # rounded straw awning over the verandah, then the railed terrace
    T = top + .30; canopy(0, cy, X + .20, Yh + .19, top - .06, .34, .36, skip=lambda p: abs(p.x) < .60 and p.y < -.5)
    for k in range(round(2 * X / .2) + 1): x = -X + k * .20; rod((x, Y0 + .05, top + .08), (x, Y0 - .15, top - .06), .022, w2, seg=6)
    for k in range(15): y = Y0 - .06 + k * .20; rod((X - .05, y, top + .08), (X + .15, y, top - .06), .022, w2, seg=6)
    tx, ty = X - .14, Yh - .15; box(2 * tx + .06, 2 * ty + .06, .10, (0, cy, T - .03), tim)
    for s in (-1, 1): rail(s * .72, cy - ty, s * tx, cy - ty, T, .32)
    rail(tx, cy - ty, tx, cy + ty, T, .32); rail(tx, cy + ty, -tx, cy + ty, T, .32); rail(-tx, cy + ty, -tx, cy - ty, T, .32)
    for x, y in ((tx, -ty), (-tx, -ty), (tx, ty)): box(.11, .11, .38, (x, cy + y, T + .19), tim); finial(x, cy + y, T + .38, .05)
    # upper storey
    rx, ry, UH = 1.24, .82, .78; box(2 * rx, 2 * ry, UH, (0, cy, T + UH / 2), mud); box(2 * rx + .03, 2 * ry + .03, .20, (0, cy, T + .10), red)
    for k in range(7):
        x = -rx + .05 + k * (2 * rx - .10) / 6; box(.085, .10, UH, (x, cy - ry, T + UH / 2), w2)
        if k < 6: window(x + .198, cy - ry - .005, T + .46, 'S', .20, .30)
    for k in range(5):
        y = cy - ry + .05 + k * (2 * ry - .10) / 4; box(.10, .085, UH, (rx, y, T + UH / 2), w2)
        if k < 4: window(rx + .005, y + .195, T + .46, 'E', .20, .30)
    for y in (cy - ry - .02, cy + ry + .02): box(3.0, .09, .09, (0, y, T + UH - .01), tim)
    for k in range(17): x = -1.52 + k * .19; rod((x, cy - ry, T + UH + .02), (x, cy - ry - .22, T + UH - .05), .020, w2, seg=6)
    for y in (-.82, -.41, 0, .41, .82): rod((rx, cy + y, T + UH - .22), (rx + .30, cy + y, T + UH + .02), .030, tim, seg=6)
    # the great vault, its dormers, the entrance vault
    E = T + UH - .02; WL, VW, VH = 1.60, 1.02, 1.16
    j, rz = vault((0, cy, E), 0, -WL, WL, VW, VH, 7, pots=5, ps=.078)
    for s in (-1, 1): box(.20, .20, .10, (s * (WL - .14), cy, E + rz + .08), gold); peacock(s * (WL - .14), cy, E + rz + .12, s, .46)
    for x in (-.98, 0, .98): _, z = vault((x, cy - .52, E + .30), -90, 0, .74, .27, .46, 4, detail=1); finial(x, cy - .52 - .71, E + .30 + z + .02, .042)
    _, z = vault((0, -.50, top + .04), -90, -.02, .70, .68, .90, 5, pots=1, ps=.06); finial(0, -1.17, top + .04 + z + .05, .085)
    for s in (-1, 1): rod((s * .60, y0, top - .25), (s * .60, -1.17, top + .05), .036, tim)
    if X > 1.9:      # the wings: on each end of the terrace a small vaulted room on posts, its gable to the street like the entrance
        wxc, ww = (rx + tx) / 2 + .02, min(.34, (tx - rx) / 2 - .05); wy0_, wy1_ = cy - ty + .16, cy + ty - .30; pz = T + .46
        for s in (-1, 1):
            for y in (wy0_ + .02, (wy0_ + wy1_) / 2, wy1_ - .02):
                for q in (-1, 1): pillar(s * wxc + q * (ww - .03), y, T, pz, .05)
            for q in (-1, 1): box(.08, wy1_ - wy0_ + .16, .08, (s * wxc + q * (ww - .03), (wy0_ + wy1_) / 2, pz + .02), w2)
            _, z = vault((s * wxc, wy1_, pz + .04), -90, 0, wy1_ - wy0_ + .10, ww + .05, .52, 4, pots=2, ps=.05, detail=1); finial(s * wxc, wy0_ - .12, pz + .04 + z + .02, .05)
            cloth(s * wxc, wy0_ - .05, pz - .02, .26, .40, tail=.10)
    # steps between cheek walls
    SW = 1.26 if X > 1.9 else 1.02; EX = 1.24 if X > 1.9 else .94; n = 6; yf = -1.88; run = (Y0 - .02 - yf) / n
    for k in range(n): h = F * (k + 1) / (n + .3); box(SW, Y0 - (yf + k * run), h, (0, (Y0 + yf + k * run) / 2, h / 2), mat('#8f7448', .9, noise=.12, scale=9)); box(SW, run + .05, .035, (0, yf + (k + .5) * run - .02, h), mat('#cdb27e', .9, noise=.12, scale=9))
    for s in (-1, 1):
        x0, x1 = s * SW / 2, s * (SW / 2 + .14); q = [(yf - .02, 0), (yf - .02, .14), (Y0, F + .08), (Y0, 0)]; V = [(x, y, z) for x in (x0, x1) for y, z in q]
        mesh(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], stone, smooth=False)
        # elephants on pedestals, banners on tall poles
        box(.44, .72, .20, (s * EX, -1.52, .12), stone); box(.50, .78, .05, (s * EX, -1.52, .045), stone); box(.50, .78, .05, (s * EX, -1.52, .235), stone)
        elephant(s * EX, -1.49, .26, .66, mat('#c0a474', .8, noise=.12, scale=7, bump=.2))
        bx, by = s * min(X + .12, GX - .11), .31 - GY; box(.20, .20, .12, (bx, by, .06), stone); rod((bx, by, 0), (bx, by, 2.18), .034, wood); bud(bx, by, 2.18, .085); cloth(bx, by - .05, 2.06, .40, 1.05, tail=.20)
    for y in (ys[1] + .3, ys[2] + .35): cloth(X + .085, y, F + .33, .30, .52, 'y', tail=.14)
    B.done()


# ------------------------------------------------------------------ watchtower
def lash(x, y, z, r, n=4, m=None):
    """Rope wound round a post."""
    for k in range(n): ring(x, y, z + k * .030, r, .019, m or ROPE())


def tower():
    wood, w2, dark, gold, stone, mud, tim = WOOD(), WOOD2(), DARK(), GOLD(), STONE(), MUD(), TIMB()
    ground(.90, .90); B = Blocks(); kerb(B, .97, .97, .05, .10, bl=.24)
    P0, P1, F = .60, .50, 2.50; at_ = lambda z: P0 + (P1 - P0) * z / F
    # low mud-brick base with a plastered rim
    b = .74; box(2 * b - .04, 2 * b - .04, .30, (0, 0, .15), mat('#a87046', 1, noise=.12, scale=6))
    for a in ((-b, -b, b, -b), (b, -b, b, b), (b, b, -b, b), (-b, b, -b, -b)): bricks(B, *a, 0, 4, .19, .085, .13)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sy in corners:
        rod((sx * P0, sy * P0, .30), (sx * P1, sy * P1, F), .090, w2, r2=.074, seg=12); box(.27, .27, .13, (sx * P0, sy * P0, .36), stone)
        for z in (.70, 1.44, 2.16): r = at_(z); lash(sx * r, sy * r, z, .098, 4)
        for d in ((1, 0), (0, 1)): rod((sx * at_(2.2), sy * at_(2.2), 2.10), (sx * (at_(2.2) + d[0] * .25), sy * (at_(2.2) + d[1] * .25), F), .036, tim)      # struts up to the platform edge
    for i in range(4):
        (ax, ay), (bx, by) = corners[i], corners[(i + 1) % 4]; p = lambda s, z: ((ax, bx)[s] * at_(z), (ay, by)[s] * at_(z), z)
        rod(p(0, 1.49), p(1, 1.49), .048, w2)
        for lo, hi in ((.50, 1.44), (1.54, 2.40)):      # one big cross in each bay, lashed where the poles meet
            rod(p(0, lo), p(1, hi), .036, tim); rod(p(1, lo), p(0, hi), .036, tim); q = Vector(p(0, (lo + hi) / 2)).lerp(Vector(p(1, (lo + hi) / 2)), .5)
            for e in (-1, 1): d = (Vector(p(1, hi)) - Vector(p(0, lo))).normalized() if e > 0 else (Vector(p(0, hi)) - Vector(p(1, lo))).normalized(); rod(q - d * .06, q + d * .06, .052, ROPE(), seg=8)
    # platform
    D = .82; box(2 * D, 2 * D, .10, (0, 0, F + .05), tim)
    for k in range(9): B.add(-D + (k + .5) * 2 * D / 9, 0, F + .11, 2 * D / 9 - .02, 2 * D, .02, ['#a87044', '#9a6238', '#b57c4c'])
    for k in range(6): t = -D + .1 + k * (2 * D - .2) / 5; rod((t, -D - .08, F - .03), (t, -D + .3, F - .03), .040, w2, seg=8); rod((D + .08, t, F - .03), (D - .3, t, F - .03), .040, w2, seg=8)
    fz = F + .12; lx = -.30
    rail(-D, -D, lx - .19, -D, fz, .38); rail(lx + .19, -D, D, -D, fz, .38); rail(D, -D, D, D, fz, .38); rail(D, D, -D, D, fz, .38); rail(-D, D, -D, -D, fz, .38)
    for sx, sy in corners: box(.12, .12, .46, (sx * D, sy * D, fz + .23), tim); finial(sx * D, sy * D, fz + .46, .05)
    # wagon-vault roof on four posts
    E = 3.98; r = .56
    for sx, sy in corners:
        rod((sx * r, sy * r, fz), (sx * r, sy * r, E + .04), .056, w2); lash(sx * r, sy * r, E - .16, .066, 4)
        for d in ((1, 0), (0, 1)): rod((sx * r, sy * r, E - .34), (sx * (r + d[0] * .26), sy * (r + d[1] * .20), E - .02), .028, tim)
    for s in (-1, 1): box(1.80, .08, .08, (0, s * r, E + .02), w2); box(.08, 2 * r + .3, .08, (s * r, 0, E + .02), w2)
    _, rz = vault((0, 0, E), 0, -.90, .90, .80, .92, 6, pots=0)
    for x in (-.78, 0, .78): finial(x, 0, E + rz + .06, .085 if x else .10)
    # alarm drum on a trestle by the rail, skins laced with cord
    dj = joint(None, (.44, -.40, fz + .36)); dj.rotation_euler = (R(90), 0, R(14)); hide = mat('#f0dfb8', .8)
    loft([(-.24, .15, .15), (-.12, .195, .195), (.12, .195, .195), (.24, .15, .15)], mat('#a4502a', .7), dj, seg=18, sub=3)
    for s in (-1, 1): loft([(s * .25 - .012, .158, .158), (s * .25 + .012, .158, .158)], hide, dj, seg=18, sub=1); tube([(.165 * math.cos(a), .165 * math.sin(a), s * .225) for a in (PI2 * i / 16 for i in range(16))], .018, ROPE(), dj, closed=True)
    for i in range(12): a = PI2 * i / 12; tube([(.165 * math.cos(a), .165 * math.sin(a), -.22), (.205 * math.cos(a + .26), .205 * math.sin(a + .26), 0), (.165 * math.cos(a), .165 * math.sin(a), .22)], .009, hide, dj, seg=5)
    # ladder on the left-hand face
    A, T = (-1.0, .03), (-D - .07, fz + .56)
    lp = lambda s, z: (lx + s * .14, A[0] + (T[0] - A[0]) * (z - A[1]) / (T[1] - A[1]) - .03, z)
    lm = mat('#c48c54', .8, noise=.2, scale=14)
    for s in (-1, 1): rod(lp(s, .03), lp(s, T[1]), .036, lm)
    for k in range(13): z = .20 + k * .22; rod(lp(-1.15, z), lp(1.15, z), .026, mat('#d6a064', .8), seg=6)
    # team banners hung from the platform
    cloth(D + .10, .10, fz + .32, .52, 1.20, 'y', tail=.26)
    cloth(.42, -D - .10, fz + .32, .42, .95, 'x', tail=.22)
    # spears against the brick
    for k in range(3): y = .28 + k * .11; rod((b + .16, y, .02), (b + .02, y + .02, 1.32), .02, mat('#c89a5c', .8), seg=6); rod((b + .02, y + .02, 1.32), (b, y + .02, 1.50), .035, mat('#c8ccd0', .4, .6), r2=.003, seg=6)
    B.done()


def jar(x, y, s=1., m=None):
    m = m or mat('#b5562c', .7, noise=.1); s *= 1.45
    loft([(0, .045 * s, .045 * s), (.05 * s, .085 * s, .085 * s), (.11 * s, .078 * s, .078 * s), (.145 * s, .040 * s, .040 * s), (.175 * s, .055 * s, .055 * s)], m, None, (x, y, .02), sub=4)
    ball(.040 * s, DARK(), None, (x, y, .02 + .172 * s), (1, 1, .2), seg=12); ring(x, y, .02 + .085 * s, .083 * s, .007 * s, mat('#f6ecd6', .9))


# ------------------------------------------------------------------ building sites
def foundation(n):
    def go():
        wood, tim = WOOD2(), TIMB(); h = n / 2; B = Blocks(); I = h - .30; end = mat('#e2bf86', .9)
        # levelled earth with a ragged edge and a clean raised floor inside it
        m = 26 * n; v = [(0, 0, .02)]
        for k in range(m):
            a = PI2 * k / m; q = 1 / max(abs(math.cos(a)), abs(math.sin(a))); r = min(q, 1.30) * (h - .06 - rnd.uniform(0, .09)); v.append((r * math.cos(a), r * math.sin(a), .008))
        mesh(v, [(0, 1 + k, 1 + (k + 1) % m) for k in range(m)], mat('#9a6b3e', 1, noise=.2, scale=5), smooth=False)
        box(2 * I + .26, 2 * I + .26, .03, (0, 0, .018), mat('#5e3c20', 1, noise=.2, scale=7)); box(2 * I - .10, 2 * I - .10, .07, (0, 0, .036), mat('#cb9a62', 1, noise=.12, scale=4))
        # mud-brick footing: finished at the back, stepping down to a single course at the near corner
        z = .095; bw = dict(bl=.21, bh=z, bd=.15); bk = 4 if n > 2 else 3
        bricks(B, -I, I, I, I, 0, bk, **bw); bricks(B, -I, I, -I, -I, 0, 2, **bw); bricks(B, I, -I, I, I, 0, 2, **bw)
        bricks(B, -I, I, -I, .1 * n, 2 * z, bk - 2, **bw); bricks(B, I, .22 * n, I, I, 2 * z, bk - 2, **bw)
        bricks(B, -I, -I, -.36, -I, 0, 2, **bw); bricks(B, .36, -I, I, -I, 0, 1 if n < 3 else 2, **bw)      # a gap where the door will be
        for c in (0, 1): B.add(I, -I, (c + .5) * z, .17, .17, z - .012, BRICK)
        # the first posts of the frame, two of them already joined by a beam
        def post(x, y, t, r=.062):
            rod((x, y, 0), (x, y, t), r, wood, r2=r * .9, seg=12); ball(r * .92, end, None, (x, y, t), (1, 1, .2), seg=12)
        top = .84 + .10 * n; post(-I, I, top); post(I, I, top * .80); post(-I, -I, top * .62)
        ks = {2: [0], 3: [-I / 3, I / 3], 4: [-I / 2, 0, I / 2]}[n]
        for k, x in enumerate(ks): post(x, I, top if k == 0 else top * .80)
        for y in ks[1:] if n > 2 else []: post(-I, y, top * .72)
        x1 = ks[0]; L = x1 + I; box(L + .34, .10, .10, (-I + L / 2, I, top + .04), tim)
        for x in (-I, x1): lash(x, I, top - .10, .070, 3)
        rod((-I + .04, I - .03, .25), (x1 - .04, I - .03, top - .06), .030, tim)
        # pegs and string round the plot
        S = h - .10; c4 = [(-S, -S), (S, -S), (S, S), (-S, S)]
        for i, (x, y) in enumerate(c4):
            rod((x, y, 0), (x, y, .26), .030, end, seg=8); a, b = Vector((x, y, .20)), Vector((*c4[(i + 1) % 4], .20))
            tube([a.lerp(b, t / 8) - Vector((0, 0, .05 * math.sin(math.pi * t / 8))) for t in range(9)], .013, mat('#f4e6c0', .9), seg=5)
        def stack(x, y, L, c, rot, rows=3):       # squared beams on bearers
            a = R(rot)
            for r in range(rows):
                for i in range(c - r):
                    d = (i - (c - r - 1) / 2) * .15; B.add(x - d * math.sin(a), y + d * math.cos(a), .165 + r * .128, L * rnd.uniform(.95, 1.03), .132, .118, ['#b57c4c', '#a06a3c', '#c48c54', '#96602f'], rot + rnd.uniform(-1, 1))
            for s in (-.32, .32): B.add(x + s * L * math.cos(a), y + s * L * math.sin(a), .085, .09, c * .16, .05, ['#6d4526'], rot)
        def pile(x, y, w, d, c):
            for q in range(c):
                for i in range(w - (q == c - 1) * (w // 2)):
                    for e in range(d): B.add(x + (i - w / 2 + .5) * .22, y + (e - d / 2 + .5) * .125, .07 + (q + .5) * .09, .20, .112, .078, BRICK, rnd.uniform(-3, 3))
        def mortar(x, y, s):       # a heap of wet mud, the hoe standing in it, a basket beside it
            ball(.24 * s, mat('#7e5530', .75, noise=.15, scale=6), None, (x, y, .06), (1.2, 1, .55)); bx, by = x + .36 * s, y - .10 * s
            loft([(0, .10 * s, .10 * s), (.14 * s, .15 * s, .15 * s), (.16 * s, .145 * s, .145 * s)], mat('#cfa45a', .9, noise=.35, scale=40), None, (bx, by, .07), seg=14, sub=2); ball(.128 * s, mat('#6e4826', 1), None, (bx, by, .07 + .15 * s), (1, 1, .35), seg=12)
            rod((x + .02, y - .02, .14), (x - .24, y + .12, .80), .024, mat('#cfa060', .8), seg=6)
        if n == 2: stack(.02, .22, .92, 3, 0, 2); mortar(-.32, -.32, .85); pile(.34, -.30, 2, 2, 2)
        if n == 3: stack(-.18, .46, 1.30, 4, 0, 3); mortar(-.62, -.52, 1.1); pile(.62, -.36, 3, 3, 3); jar(.12, -.62, 1.0)
        if n == 4:
            stack(-.45, .88, 1.55, 5, 0, 3); stack(1.02, .55, 1.15, 3, 90, 2); mortar(-1.0, -.72, 1.2); pile(.90, -.80, 4, 3, 3); jar(-.30, -.95, 1.1)
            bricks(B, -I + .1, .12, -.35, .12, .06, 2, **bw); bricks(B, .35, .12, .72, .12, .06, 1, **bw); post(-.35, .12, .74); post(.35, .12, .60)      # an inner wall begun, with its doorway
        # the owner's flag, clear of the work, on the right-hand corner
        pennant(I + .02, I + .13, 0, top + .42, L=.46 + .05 * n, h=.32 + .02 * n, dx=.72, dy=.69)
        B.done()
    return go


if __name__ == '__main__': run({'town': dict(fn=town, size=HALLTILES, up=260, side=300, colours=88), 'tower': dict(fn=tower, size=2, up=240, side=230, colours=72),
     **{'foundation%d' % n: dict(fn=foundation(n), size=n, up=84 + 24 * n) for n in (2, 3, 4)}})
