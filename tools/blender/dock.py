"""The Boat Yard in the four ages (dock, dock_a2, dock_a3, dock_a4). See kit.py for how to run.

An Indian boat yard on the bank, 4 by 4 tiles: two rows of tiles on land, two over the water. On land a shed for planks, ropes and nets and the slip with a half built boat on
the stocks; over the water the foot of the slip and a landing with mooring posts and a lamp. Water is never drawn: where it lies the picture is clear, posts and steps simply end
at its level (z = 0), the game draws water and reflections.

Four directions, by turning the model over, never the light:
    dock      the water lies to the lower right of the screen (+X)        dock_l    to the lower left (-Y)
    dock_u    to the upper left (-X)                                      dock_r    to the upper right (+Y)
and so dock_a2_l and the rest.

Known: Lothal in Gujarat had a great basin of baked brick, thought by many to have been a dock; boats of these coasts had their planks sewn together with coir cord until our own
time; the ships painted at Ajanta stand high at both ends; the Beypore yards of Kerala still build by eye, the hull on props under a roof of leaves; the galbat of the western coast
was long and low with a raking prow. Ours: the yards themselves. No picture of an Indian boat yard of these times is known to us. No figure of any being, no sign of any faith, no eyes on the prow."""
from kit import *
import bld_hall as H, bld_military as M, houses as D, age2 as T2, age3 as T3, age4 as T4, bazaar as BZ
from core import OUT, WHAT
import core as pa
from mathutils import Matrix, noise as mn

rnd = T3.rnd; tau = 2 * math.pi
BAMB = lambda: mat('#c09a52', .6, noise=.2, scale=6)
WOODC = ['#8a5e36', '#7a5230', '#96683e', '#6e4a2c', '#a0724a']; FRESH = ['#c08a52', '#b47e48', '#cc985e', '#a87442']      # seasoned timber, new-cut timber
HEMP = lambda: mat('#cdb27c', .95, noise=.3, scale=40)
C_ = lambda h: np.array(lin(h))
LAST, BACK = [], False      # BACK: the water lies behind, so the land side is seen
SLIP = -.12      # where the middle of the slip lies


# ------------------------------------------------------------------ the boat on the stocks
def strip(rows, cols, th, out):
    """A plank bent over rows of points (one row for each edge), th thick on the side away from out."""
    a, b = rows; n = len(a); V = [p for r in (a, b) for p in r] + [p - o * th for r in (a, b) for p, o in zip(r, out)]; C = [c for c in cols] * 4; F = []
    for i in range(n - 1): F += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
    F += [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]; return mesh(V, F, mat('#ffffff', .8, vcol=True), cols=C, smooth=False)


def hullframe(x, z, L, beam, sheer, depth, n=7, near=4, far=6, ribs=13, sewn=True, bow=None, stern=None, flat=False, tilt=0., paint=None, upto=.86, prow=None):
    """A boat being built, its keel along X: keel, two end posts, ribs that stand up bare above the planking, planks laid from the keel up (near: strakes on our side, far: on the other), ribbands that hold the
    ribs, props. sewn: the seams are laced with coir, else the planks are nailed. flat: the stern (-X) is cut square."""
    y0 = SLIP; X = L / 2; tl = math.tan(math.radians(tilt)); P = lambda u, y, h: Vector((x + u * X, y0 + y, z + h - tl * u * X))
    kz = lambda u: 0.; sh = sheer; prof = lambda u, e: (beam(u) * math.sin(e * math.pi / 2) ** .72, kz(u) + (sh(u) - kz(u)) * (1 - math.cos(e * math.pi / 2)))
    def at(u, e, s, o=0.): y, h = prof(u, max(e, .001)); return P(u, s * (y + o), h)
    ulo, uhi = (-1. if flat else -.985), .985
    for s in (1, -1):
        m = near if s < 0 else far
        for k in range(m):
            top = k == m - 1; cuts = [ulo, rnd.uniform(-.45, -.1), rnd.uniform(.2, .5), uhi]
            if top: cuts = cuts[:-1] if s < 0 else cuts[1:]      # the topmost plank does not yet reach from end to end
            for a, b in zip(cuts, cuts[1:]):
                c = C_(rnd.choice(FRESH if top or k % 3 == 2 else WOODC)) * rnd.uniform(.9, 1.12); U = np.linspace(a + .004, b - .004, 14)
                if paint and k in paint: c = C_(paint[k])
                rows = [[at(u, e, s, o) for u in U] for e, o in ((k / n, .028), ((k + 1) / n + .012, .014))]; strip(rows, [c * (1 + .12 * math.sin(i * 1.7 + k)) for i in range(14)], .022, [Vector((0, s, 0))] * 14)
                if sewn and s < 0 and k:
                    for u in np.arange(a + .02, b - .01, .040 / X * 1.0): p, q = at(u, k / n - .022, s, .031), at(u, k / n + .030, s, .034); rod(p, q, .0065, HEMP(), seg=4)
                elif s < 0 and k:
                    for u in np.arange(a + .03, b - .01, .10 / X): ball(.010, mat('#3a2f2a', .5, .4), None, tuple(at(u, k / n + .035, s, .030)), seg=6)
    rw = lambda k: mat((WOODC + FRESH)[k % 9], .8, noise=.25, scale=14)
    for i, u in enumerate(np.linspace(-upto, upto, ribs)):
        for s in (-1, 1): tube([at(u, e, s, -.024) for e in (.02, .2, .4, .6, .8, 1.)] + [at(u, 1., s, -.010) + Vector((0, 0, .05 + .02 * (i % 2)))], .024, rw(i), seg=6)
    for e in (.80, .97): tube([at(u, e, -1, .012) for u in np.linspace(-.92, .92, 22)], .013, BAMB(), seg=6)      # ribbands on our side
    for s in (1,): tube([at(u, 1., s, 0) for u in np.linspace(-.97, .97, 22)], .026, rw(2), seg=6)
    for u in np.linspace(-.55, .55, 4): rod(at(u, .93, -1, -.02), at(u, .93, 1, -.02), .022, rw(5), seg=8)      # beams across
    k_ = [P(u, 0, -.02) for u in np.linspace(-1, 1, 9)]; tube(k_, .042, mat('#6b4528', .8, noise=.3, scale=14), seg=8)
    for q, f in ((1, bow), (-1, stern)):
        if f: f = [(.80, -.024, .040), (.90, -.026, .044)] + list(f); f[2] = (f[2][0] - .012, .012, f[2][2]); tube([P(q * u, 0, h) for u, h, _ in f], [r for _, _, r in f], mat('#74492a', .75, noise=.3, scale=14), seg=9)
    if prow: u0, h0, u1, h1 = prow; rod(P(u0, 0, h0), P(u1, 0, h1), .046, mat('#74492a', .75, noise=.3, scale=14), r2=.032, seg=9); rod(P(u1 - .02, 0, h1 - .004), P(u1 + .05, 0, h1 + .016), .050, mat('#c79a3a', .5, .4), r2=.044, seg=9)      # the long raking beak, its end shod with brass
    if flat:
        for k in range(5):
            y, h = prof(-1, (k + .5) / 5); box(.03, 2 * y + .02, sh(-1) / 5 * .98, tuple(P(-1, 0, sh(-1) * (k + .5) / 5)), rw(k))
    for i, u in enumerate((-.66, -.24, .20, .62)):      # props on both sides, each on a flat stone; blocks under the keel
        for s in (-1, 1):
            p = at(u, .72, s, .02); g = Vector((p.x + .05 * (-1) ** i, p.y + s * .30, ground_at(p.x))); rod(g, p, .024, mat('#8a6238', .85, noise=.3, scale=12), r2=.020, seg=7); box(.10, .10, .03, (g.x, g.y, g.z + .012), M.stone(i))
    for u in (-.75, -.35, .05, .45): p = P(u, 0, -.05); h = p.z - ground_at(p.x); box(.12, .24, h, (p.x, p.y, p.z - h / 2), rw(i + int(u * 9)))
    return at


RAMP = [(-2., .0), (2., .0)]
def ground_at(x): return float(np.interp(x, [a for a, _ in RAMP], [b for _, b in RAMP]))


def slip(x0, x1, z0, half=.46, m=None, rails=True, skids=9, run=None):
    """The slip: a slope from z0 on land down into the water at x1, two greased beams on it, and rollers across."""
    global RAMP
    RAMP = [(-2., z0), (x0, z0), (x1, 0.)]; m = m or mat('#a77c50', 1, noise=.25, scale=5); y = SLIP; a, b = y - half, y + half
    if z0 > .02: mesh([(-1.98, a, 0), (x0, a, 0), (x1, a, 0), (-1.98, a, z0), (x0, a, z0), (-1.98, b, 0), (x0, b, 0), (x1, b, 0), (-1.98, b, z0), (x0, b, z0)], [(3, 4, 9, 8), (4, 2, 7, 9), (0, 1, 4, 3), (1, 2, 4), (6, 5, 8, 9), (7, 6, 9), (5, 0, 3, 8)], m, smooth=False)
    if rails:
        for e in (-1, 1): tube([Vector((x, y + e * .20, ground_at(x) + .035)) for x in np.linspace(-1.92, x1 - .02, 12)], .034, mat('#6e4a2c', .7, noise=.3, scale=12), seg=8)
    for k in range(skids): x = -1.85 + (x1 + 1.75) * k / (skids - 1); rod((x, y - half * .80, ground_at(x) + .025), (x, y + half * .80, ground_at(x) + .025), .026, mat(WOODC[k % 5], .85, noise=.3, scale=12), seg=7)


# ------------------------------------------------------------------ what lies about
def coil(x, y, z, r=.15, n=4, th=.020):
    for i in range(n): q = r - .006 * i; tube([(x + q * math.cos(a), y + q * math.sin(a), z + th + th * 1.75 * i) for a in np.linspace(0, tau, 18)[:-1]], th, HEMP(), closed=True, seg=6)
    tube([(x + r, y, z + th), (x + r + .09, y - .05, z + th), (x + r + .15, y - .14, z + th)], th * .9, HEMP(), seg=6)


def planks_pile(x, y, z, L=1.0, n=3, w=.12, rot=0, up=3):
    for k in range(up):
        for i in range(n - (k == up - 1)): a = math.radians(rot); o = (i - (n - 1) / 2) * (w + .012); box(L * rnd.uniform(.88, 1.02), w, .030, (x - o * math.sin(a), y + o * math.cos(a), z + .02 + .036 * k), mat(rnd.choice(FRESH), .85, noise=.25, scale=14), None, (0, 0, rot + rnd.uniform(-1.5, 1.5)))


def moor(x, y, h=.42, z=0., r=.055, m=None):
    """A mooring post with a rope belayed round it."""
    rod((x, y, z), (x, y, z + h), r, m or mat('#6b4528', .8, noise=.3, scale=12), r2=r * .92, seg=10); ball(r * 1.12, m or mat('#6b4528', .8, noise=.3, scale=12), None, (x, y, z + h), (1, 1, .55), seg=10)
    for k in range(3): tube([(x + r * 1.18 * math.cos(a), y + r * 1.18 * math.sin(a), z + h * .60 + .024 * k) for a in np.linspace(0, tau, 14)[:-1]], .014, HEMP(), closed=True, seg=5)


def lantern(x, y, z, h=.92, m=None, brass=False, arm=.20, to=1):
    """A post with an arm, from it hangs a small oil lamp; the flame is the same yellow the houses have."""
    m = m or mat('#7a5230', .8, noise=.3, scale=12); rod((x, y, z), (x, y, z + h), .024, m, seg=8); rod((x - .03 * to, y, z + h - .04), (x + arm * to, y, z + h), .016, m, seg=7); u, v = x + arm * to, z + h - .20
    rod((u, y, v + .10), (u, y, z + h), .006, mat('#3a2f2a', .6), seg=4); c = mat('#edb53c', .32, .5) if brass else mat('#a8502c', .8); loft([(0, .025, .025), (.03, .058, .058), (.055, .064, .064)], c, None, (u, y, v), seg=12, sub=2)
    ball(.024, mat('#ffe27a', .5), None, (u, y, v + .080), (1, 1, 1.7), seg=8); [rod((u + .058 * math.cos(a), y + .058 * math.sin(a), v + .05), (u, y, v + .16), .005, mat('#3a2f2a', .6), seg=4) for a in (0, 2.1, 4.2)]


def net(p, q, drop, n=20, m=7, sag=.10):
    """A fishing net hung from p to q, with floats of light wood."""
    p, q = Vector(p), Vector(q); c = mat('#7d6a45', .95)
    f = lambda t, v: p.lerp(q, t) - Vector((0, 0, drop * v * (1 + .10 * math.sin(t * 9)) + sag * math.sin(math.pi * t) * (1 - .4 * v))) + Vector((0, -.02 * math.sin(t * 14 + v * 5) * v, 0))
    for i in range(n + 1): tube([f(i / n, j / m) for j in range(m + 1)], .0060, c, seg=4)
    for j in range(m + 1): tube([f(i / n, j / m) for i in range(n + 1)], .0060 if j else .011, c, seg=4)
    for i in range(0, n + 1, 3): ball(.022, mat('#c9a566', .8), None, tuple(f(i / n, 0)), seg=6)


def chips(x0, x1, y0, y1, n=24, z=.012):
    for _ in range(n): x = rnd.uniform(x0, x1); box(rnd.uniform(.04, .08), .020, .007, (x, rnd.uniform(y0, y1), z + ground_at(x) * 0), mat(rnd.choice(FRESH), .9), None, (0, 0, rnd.uniform(0, 180)))


def adze(x, y, z, rot=0):
    j = M.turned((x, y, z), (0, 0, rot)); rod((0, 0, .02), (.24, 0, .03), .012, M.wood(1), j, seg=6); box(.03, .05, .07, (.235, 0, .035), M.steel(), j, (0, 24, 0))


def landing(x0, x1, y0, y1, z, step=.42, m=None, deck=('#a87c4c', '#987044', '#b58a58', '#8c663c'), post=.045, along='y', w=.085):
    """A landing on posts that go straight down into the water; deck boards lie across."""
    B = H.Blocks(); n = round((x1 - x0) / w)
    for k in range(n): B.add(x0 + w * (k + .5), (y0 + y1) / 2 + rnd.uniform(-.012, .012), z, w - .010, y1 - y0 + rnd.uniform(-.02, .02), .035, deck)
    B.done(); m = m or mat('#6b4528', .85, noise=.3, scale=12)
    for y in (y0 + .06, y1 - .06): rod((x0, y, z - .045), (x1, y, z - .045), .032, m, seg=8)
    for x in np.arange(x0 + .12, x1 + .01, step):
        for y in (y0 + .05, y1 - .05): rod((x, y, 0), (x, y, z - .02), post, m, seg=9)


def bed(S, x0, x1, y0, y1, h, face, top, a=.28, faces='SENW', seg=.30, rows=1, brick=False):
    """A block of quay: courses of stone or brick round a core, paved on top."""
    cx, cy, X, Y = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; box(2 * X - .06, 2 * Y - .06, h - .02, (cx, cy, h / 2 - .01), mat('#6a5644', 1)); d = h / rows
    for r in range(rows): S.course(cx, cy, X, Y, [(0, r * d + .004), (0, (r + 1) * d - .004)], face, seg if r % 2 else seg * .92, .10, faces)
    if brick: T2.pave(S, x0 + .10, x1 - .10, y0 + .10, y1 - .10, h - .004, cols=top); S.course(cx, cy, X, Y, [(0, h - .03), (.02, h + .004)], T2.SAND, .30, .11, faces)
    else: T3.flat(S, x0 + .03, x1 - .03, y0 + .03, y1 - .03, h, top, a)


def gable_stones(S, x, cy, z, w0, h):
    """The end of a barrel roof towards the land, closed with stones that follow the curve."""
    for j in range(5):
        a, b = j * h / 5.4, (j + 1) * h / 5.4; w = w0 * math.sqrt(max(0., 1 - (b / h) ** 2)); n = max(1, round(2 * w / .26)); [S.add(x, cy - w + 2 * w * (e + .5) / n, z + (a + b) / 2, .05, 2 * w / n - .008, b - a - .008, T3.SAND) for e in range(n)]


def aside(fn):
    """What only the back views show is built last and with chances of its own, so that the front views stay the same picture."""
    LAST.append(fn)


def whole(fn):
    def go(): LAST.clear(); fn(); S = T3.Stone(); [f(S) for f in LAST if BACK]; S.v and S.done()
    return go


def sill(S, lo, hi, h, cols, rows=2, seg=.30, joint='#8f5a40'):
    """The back edge of the slip between the two quays, seen when the water lies behind: the same courses as theirs, and no open joint beside it."""
    d = h / rows; box(1.0, hi - lo + .05, h - .014, (-1.47, (lo + hi) / 2, h / 2 - .007), mat(joint, .95, noise=.3, scale=7))
    for r in range(rows): S.course(-1.95, (lo + hi) / 2, .04, (hi - lo) / 2, [(0, r * d + .004), (0, (r + 1) * d - .004)], cols, seg if r % 2 else seg * .92, .06, 'W')


# ------------------------------------------------------------------ I: the dugouts under the palms
def dugout(x, y, z, L=2.2, r=.26, cut=.35, rot=0):
    """A log that becomes a boat: hollowed and burnt out on one half, still round and full on the other."""
    j = M.turned((x, y, z), (0, 0, rot)); V, F, C = [], [], []; n, m = 34, 14; hw = lambda u: r * max(.04, 1 - abs(u) ** 5) ** .5; lift = lambda u: .10 * abs(u) ** 3
    out, inn, ch = C_('#8e6238'), C_('#b98450'), C_('#2e1d12')
    for i in range(n + 1):
        u = -1 + 2 * i / n; w = hw(u)
        for k in range(m + 1): a = math.pi * k / m; V.append((u * L / 2, -w * math.cos(a), r + lift(u) - (w if w < r else r) * math.sin(a) * .98)); C.append(out * (1 + .25 * mn.noise(Vector((u * 6, k * .8, 1.)))))
    for i in range(n): F += [(i * (m + 1) + k, (i + 1) * (m + 1) + k, (i + 1) * (m + 1) + k + 1, i * (m + 1) + k + 1) for k in range(m)]
    mesh(V, F, mat('#ffffff', .85, vcol=True), j, cols=C); V, F, C = [], [], []
    for i in range(n + 1):      # the inside: deep where the fire and the adze have been
        u = -1 + 2 * i / n; w = hw(u) - .030; d = (r * 1.45) * min(1, max(0, (.93 - abs(u)) / .18)) * (1 if u > cut - 1 else .0); d *= min(1, max(0, (u - (cut - 1)) / .12)) if u > cut - 1 else 0
        for k in range(m + 1): a = math.pi * k / m; V.append((u * L / 2, -max(w, .005) * math.cos(a), r + lift(u) + .004 - d * math.sin(a))); t = min(1, d * 4) * math.sin(a); C.append(inn * (1 - .85 * t) + ch * .85 * t)
    for i in range(n): F += [(i * (m + 1) + k, i * (m + 1) + k + 1, (i + 1) * (m + 1) + k + 1, (i + 1) * (m + 1) + k) for k in range(m)]
    mesh(V, F, mat('#ffffff', .9, vcol=True), j, cols=C)
    for s in (-1, 1): tube([(u * L / 2, s * (hw(u) - .012), r + lift(u) + .006) for u in np.linspace(-.97, .97, 20)], .018, mat('#a87444', .8), j, seg=6)


def dock():
    """Gram Age: a bank of trodden earth, a thatched roof on posts over planks, ropes and nets, a boat dug out of one trunk on rollers, and a landing of bamboo."""
    n = 60; V = [(-1.0, 0, .05)]; E = []      # the bank: straight at the back, washed out by the water in front
    for k in range(n):
        a = tau * k / n; q = min(1 / max(abs(math.cos(a)), abs(math.sin(a))), 1.34); ex = 1.10 if math.cos(a) > 0 else .98; x = -1.0 + ex * q * math.cos(a) * (1 + (.05 * math.sin(a * 9 + 1) if math.cos(a) > .3 else 0)); y = 1.96 * q * math.sin(a) * (.985 + .012 * math.sin(a * 11)); E.append((x, y)); V.append((x, y, .0))
    ring = [(-1.0 + (x + 1.0) * .93, y * .965, .05) for x, y in E]; V += ring; mesh(V, [(0, 1 + n + k, 1 + n + (k + 1) % n) for k in range(n)] + [(1 + k, 1 + (k + 1) % n, 1 + n + (k + 1) % n, 1 + n + k) for k in range(n)], mat('#b08452', 1, noise=.26, scale=4), smooth=False)
    for k in range(44): x, y = E[rnd.randrange(n)]; ball(rnd.uniform(.018, .040), M.stone(k), None, (-1 + (x + 1) * rnd.uniform(.93, 1.0), y * rnd.uniform(.95, 1.0), .02), (1, 1.1, .7), seg=7)
    global RAMP
    slip(-.4, .95, .064, skids=10, rails=False, half=.42); [tube([Vector((x, SLIP + e * .22, ground_at(x) + .055)) for x in np.linspace(-1.9, .93, 8)], .034, BAMB(), seg=8) for e in (-1, 1)]
    dugout(-.52, SLIP, .12, 2.55, .29, .34); dugout(-1.02, -1.22, .04, 1.62, .17, 1.9, 4)
    for x in (-1.30, -.10):      # forked props
        for s in (-1, 1): rod((x, SLIP + s * .56, .04), (x + .02, SLIP + s * .27, .36), .022, BAMB(), seg=7)
    # the roof: posts in the earth, thatch, open to all sides but a mat wall behind
    cx, cy, X, Y, Z = -1.02, 1.20, .80, .52, 1.10
    [M.pillar(cx + a * X, cy + b * Y, .04, Z, .046, 'x') for a in (-1, 0, 1) for b in (-1, 1)]; [rod((cx - X - .16, cy + b * Y, Z), (cx + X + .16, cy + b * Y, Z), .040, M.wood(2)) for b in (-1, 1)]; [rod((cx + a * X, cy - Y - .1, Z + .03), (cx + a * X, cy + Y + .1, Z + .03), .034, M.wood()) for a in (-1, 0, 1)]
    M.wall((cx - X + .04, cy + Y - .04), (cx + X - .04, cy + Y - .04), .05, Z - .06, .2, 3); box(.05, 2 * Y - .1, .55, (cx - X, cy, .32), M.mud())
    at = M.hip(cx, cy, X + .24, Y + .28, Z + .05, .54, .03, Z + .78, bulge=.07, droop=.10); M.straw(at, 6, seed=5); M.straw(lambda q, t: at(.82 + .18 * q, t), 1, .08, seed=8, eave=False, fresh=.25); M.batten(at, .34); M.batten(at, .82, .11)
    M.crest([Vector((cx + .60 * (k / 7 - 1), cy, Z + .82 + .05 * (1 - (k / 7 - 1) ** 2))) for k in range(15)], .055, 7)
    planks_pile(cx + .20, cy - .16, .05, 1.0, 3, .12, 3, 5); coil(cx - .50, cy - .30, .05, .15, 5); coil(cx - .52, cy + .06, .05, .13, 4); M.logs(cx + .52, cy + .22, [3, 2], .62, .055, 'x')
    # nets on poles on the left bank, jars, baskets, adze and chips, the fire that hollows the log
    [rod((x, 1.62 - 3.30, .03), (x, 1.62 - 3.30, .98), .026, BAMB(), r2=.020) for x in (-1.80, -1.06, -.32)]; rod((-1.88, -1.68, .94), (-.24, -1.68, .94), .018, BAMB()); net((-1.80, -1.68, .94), (-1.06, -1.68, .94), .58, 16, 7); net((-1.06, -1.68, .94), (-.32, -1.68, .94), .50, 16, 6)
    D.pot(-1.72, .46, 1.15, '#8f4526', .05); D.pot(-1.48, .48, .9, '#a8502c', .05); D.basket(-.12, .72, .13, .13, '#c9a650', .05); chips(-1.7, .1, -.85, -.62, 26, .058); adze(-.70, -.74, .055, 30); coil(-.22, -1.02, .05, .12, 3)
    M.banner(-1.84, -1.40, 1.80, .40, .74, foot=False); M.banner(-.06, 1.72, 2.05, .40, .74, foot=False)
    # the landing of split bamboo, its posts in the water, a lamp at its end, one dugout tied to it
    landing(-.22, 1.80, 1.00, 1.50, .24, .46, BAMB(), ('#c9a45a', '#b8924a', '#d6b46c', '#a9843f'), .034, w=.052); [rod((x, 1.46, .20), (x, 1.46, .74), .024, BAMB(), seg=7) for x in (.10, .72, 1.34)]; rod((.04, 1.46, .70), (1.42, 1.46, .70), .018, BAMB(), seg=7)
    moor(1.70, 1.05, .30, .24, .042); lantern(1.74, 1.44, .24, .92, BAMB(), arm=-.0 + .18, to=-1); moor(.98, -1.30, .52); moor(.98, .62, .46)
    D.basket(.62, 1.22, .13, .13, '#b9c2c4', .25); D.pot(.30, 1.16, .7, '#a8502c', .25)


# ------------------------------------------------------------------ II: the brick basin of the city
def dock_a2():
    """Nagar Age: a quay of baked brick as at Lothal, a tiled shed on wooden pillars, a boat high at both ends whose planks are sewn with coir, a landing of brick with steps."""
    T2.TILE, T2.OLD, T2.mat = [lin(c) for c in ('#b26643', '#a65c3a', '#bd764f', '#9a5233')], [lin(c) for c in ('#7f5242', '#70503f', '#8b6150', '#665044')], mat
    S = T3.Stone(); q = .20; BR = T2.FIRED; PV = ('#b9835c', '#a9714b', '#c5926a', '#b27a53')
    bed(S, -1.98, .06, .42, 1.98, q, BR, PV, rows=3, seg=.19, brick=True); bed(S, -1.98, .06, -1.98, -.66, q, BR, PV, rows=3, seg=.19, brick=True); slip(-1.0, 1.02, q - .03, .54, mat('#8f5a40', .95, noise=.35, scale=7), skids=10)
    B = H.Blocks(); [T2.pave(B, -1.96, -1.02, SLIP - .52, SLIP + .52, q - .03)]; aside(lambda S: sill(S, -.66, .42, q - .03, BR, 3, .19))
    # the pier of brick out into the water, with steps down on our side
    bed(S, .02, 1.50, 1.12, 1.92, q, BR, PV, rows=3, seg=.19, brick=True); [box(.60, .11, q - .062 * k, (.86, 1.12 - .055 - .11 * (k - 1), (q - .062 * k) / 2), T2.STONED()) for k in (1, 2, 3)]
    box(.30, .84, .03, (.02, 1.50, q + .001), mat('#b27a53', .95, noise=.3, scale=12))
    # the shed: a row of lacquered pillars, one tiled roof, brick wall behind
    cx, cy, X, Y, G = -1.02, 1.24, .82, .56, 1.16; T2.brick_wall(B, cx, cy + Y - .05, X, .07, q, G); T2.brick_wall(B, cx - X + .05, cy + .06, .07, Y - .10, q, G); box(2 * X - .1, .03, G - q - .1, (cx, cy + Y - .14, (q + G) / 2), T2.DARK())
    for u in (-X + .04, -.28, .28, X - .04): T2.column(cx + u, cy - Y + .02, q, G - .03, .048)
    T2.column(cx + X - .04, cy + .02, q, G - .03, .048); box(2 * X + .14, .10, .09, (cx, cy - Y + .02, G), T2.LACQ()); box(.10, 2 * Y, .09, (cx + X - .04, cy, G), T2.LACQ())
    T2.vault((cx, cy, G + .02), 0, -X - .16, X + .14, Y + .16, .74, 5, pots=3, ps=.06); H.cloth(cx, cy - Y - .08, G - .06, .34, .46, tail=.10)
    xb = cx - X - .035; n = 11; hz = (G - q) / n      # the land side, seen when the water lies behind: courses of brick, over them the gable closed with boards
    for k in range(n):
        for e in range(-1, 6): a, b = max(-Y, -Y + (e + .5 * (k % 2)) * .225), min(Y + .02, -Y + (e + 1 + .5 * (k % 2)) * .225); b - a > .03 and S.add(xb, cy + (a + b) / 2, q + hz * (k + .5), .04, b - a - .010, hz - .010, BR)
    for k in range(9): w = (Y + .10) * max(.05, 1 - ((k + .5) / 9.6) ** 2.2) ** .5; box(.05, 2 * w, .072, (cx - X + .02, cy, G + .05 + .075 * k), mat(('#6b4327', '#7a4e2d', '#5c3921')[k % 3], .85, noise=.35, scale=12))
    [box(.06, .05, .58 - .22 * abs(e), (cx - X - .01, cy + .30 * e, G + .32 - .10 * abs(e)), T2.LACQ()) for e in (-1, 0, 1)]
    planks_pile(cx + .22, cy + .06, q, 1.05, 3, .12, 0, 6); coil(cx - .54, cy - .22, q, .15, 5); coil(cx - .54, cy + .14, q, .15, 6); D.pot(cx + .60, cy - .30, .85, '#8f4526', q); B.done()
    # the boat: both ends high, planks sewn
    hullframe(-.56, .30 + .06, 2.70, lambda u: .43 * max(0, 1 - abs(u) ** 2.6) ** .72 + .012, lambda u: .46 + .34 * abs(u) ** 3, .5, 7, 5, 6, 13, True, bow=[(.97, -.02, .046), (1.01, .26, .046), (1.05, .52, .044), (1.08, .78, .042), (1.09, 1.0, .040), (1.08, 1.12, .042)], stern=[(.97, -.02, .046), (1.01, .26, .046), (1.05, .52, .044), (1.08, .78, .042), (1.09, .98, .040), (1.08, 1.08, .042)], tilt=2.2)
    # on the near quay: planks on trestles, jars of fish oil, cord, a net
    J = M.turned((-1.10, -1.30, q)); [M.trestle(.30, .30, M.turned((-1.10 + e * .44, -1.30, q), (0, 0, 90)), (.15,)) for e in (-1, 1)]; [box(1.30, .11, .030, (-1.10, -1.38 + .125 * k, q + .33), mat(FRESH[k], .85, noise=.25, scale=14), None, (0, 0, (-1) ** k * .8)) for k in range(3)]; adze(-1.0, -1.28, q + .345, 200)
    for x, y, s in ((-.18, -1.66, 1.2), (-.42, -1.76, .95), (-.14, -1.40, .85)): D.pot(x, y, s, ('#8f4526', '#a8502c', '#7d3d22')[int(s * 10) % 3], q)
    coil(-1.72, -1.02, q, .14, 4); chips(-1.7, -.3, -1.12, -.80, 22, q + .012); M.banner(-1.82, -1.80, 1.95, .40, .74); M.banner(1.12, 1.86, 1.80, .40, .74)
    [rod((x, 1.84, q), (x, 1.84, q + .72), .026, mat('#7a5230', .8), seg=7) for x in (.20, .92)]; rod((.12, 1.84, q + .69), (1.0, 1.84, q + .69), .018, mat('#7a5230', .8), seg=7); net((.20, 1.82, q + .69), (.92, 1.82, q + .69), .44, 16, 6)
    moor(1.14, 1.22, .34, q, .055); moor(-.10, -1.86, .30, q, .05); lantern(1.42, 1.18, q, .95, brass=True, to=-1); moor(1.20, -.92, .46); moor(1.20, .66, .44); BZ.bale(.42, 1.50, q, 6)
    S.done()


# ------------------------------------------------------------------ III: the stone steps of the kingdoms of the sea
def crane(x, y, z, h=1.85, reach=1.05, rot=0, S=None):
    """A mast with a long beam hung in its fork; from the long end a plank hangs in a sling, from the short end a net of stones holds the balance."""
    w = mat('#6b4528', .8, noise=.3, scale=12); j = M.turned((x, y, z), (0, 0, rot)); rod((0, 0, 0), (0, 0, h), .058, w, j, r2=.046, seg=10); [rod((.34 * math.cos(a), .34 * math.sin(a), 0), (0, 0, h * .46), .026, w, j, seg=7) for a in (.6, 2.7, 4.6)]
    a, b = Vector((-.55, 0, h - .12)), Vector((reach, 0, h + .26)); rod(a, b, .040, mat('#8a5e36', .8, noise=.3, scale=12), j, r2=.028, seg=9); [tube([(.052 * math.cos(t), .052 * math.sin(t), h - .02 + .02 * k) for t in np.linspace(0, tau, 12)[:-1]], .014, HEMP(), j, closed=True, seg=5) for k in range(4)]
    ball(.13, M.stone(1), j, (a.x + .02, 0, h - .52), (1, 1, .9), seg=10); ball(.09, M.stone(0), j, (a.x + .10, .04, h - .46), seg=9); [rod((a.x + .02 + .10 * math.cos(t), .10 * math.sin(t), h - .50), (a.x + .02, 0, h - .14), .008, HEMP(), j, seg=4) for t in (0, 1.6, 3.1, 4.7)]
    e = Vector((b.x - .05, 0, h - .56)); rod(e + Vector((0, 0, .18)), b - Vector((.05, 0, 0)), .010, HEMP(), j, seg=5); box(.12, 1.10, .034, tuple(e), mat(FRESH[0], .85, noise=.25, scale=14), j, (0, 4, 0)); [rod(e + Vector((0, s * .30, 0)), e + Vector((0, 0, .20)), .008, HEMP(), j, seg=4) for s in (-1, 1)]


def dock_a3():
    """Kila Age: a bank of dressed granite with broad steps down into the water, a pillared stone hall for timber and rope, a mast with a beam that lifts, a large sewn ship of the eastern sea on the stocks."""
    S = T3.Stone(); q = .24; GR, SL = T3.GRAN, T3.SLAB
    bed(S, -1.98, .16, .50, 1.98, q, GR, GR, rows=2); bed(S, -1.98, -.38, -1.98, -.78, q, GR, GR, rows=2); slip(-1.05, 1.24, q - .03, .60, mat('#8d8478', .95, noise=.3, scale=7), skids=10); T3.flat(S, -1.96, -1.08, SLIP - .58, SLIP + .58, q - .03, GR, .30); aside(lambda S: sill(S, -.776, .496, q - .03, GR, joint='#8d8478'))
    for k in range(4):      # the steps, four long stones to each
        h = q * (4 - k) / 5; [S.add(-.38 + .22 * (k + .5), -1.98 + 1.20 * (e + .5) / 4 , h / 2, .22 - .006, .30 - .008, h, GR) for e in range(4)]; [S.add(-.38 + .22 * (k + .5) + .008, -1.98 + 1.20 * (e + .5) / 3, h + .004, .235, .40 - .008, .022, SL) for e in range(3)]
    # the hall
    cx, cy, X, Y, F, G = -1.02, 1.28, .84, .52, q + .10, 1.30; T3.plinth(S, cx, cy, X + .02, Y + .02, q, F - q, GR, teeth=False); S.wall(cx, cy + Y - .10, X, .09, F, G, T3.SAND); S.wall(cx - X + .08, cy, .08, Y, F, G, T3.SAND, faces='SEW'); box(2 * X - .2, .03, G - F - .06, (cx, cy + Y - .21, (F + G) / 2), T3.DARK())
    for u in (-X + .30, -.02, .36, X - .06): T3.column(S, cx + u, cy - Y + .06, F, G - .04, .052, 'x')
    T3.column(S, cx + X - .06, cy + .02, F, G - .04, .052, 'y'); BZ.lintels(S, cx - X, cy - Y + .06, cx + X - .02, cy - Y + .06, G); BZ.lintels(S, cx + X - .06, cy - Y, cx + X - .06, cy + Y, G); T = T3.eave(S, cx, cy, X, Y, G + .04, .16, .11, kud=.40, r=.040)
    T3.barrel(S, cx, cy, T - .02, X - .02, Y - .02, .62, 'x', SL, 3, .06, .24); T3.curtain(cx + .17, cy - Y + .02, G - .06, .26, .46)
    aside(lambda S: gable_stones(S, cx - X + .005, cy, T - .02, Y - .05, .62))
    planks_pile(cx + .22, cy + .04, F, 1.0, 3, .12, 0, 6); coil(cx - .40, cy - .06, F, .15, 6); coil(cx - .40, cy + .22, F, .14, 4)
    # the ship: larger, deeper, both ends up, beams through the sides
    hullframe(-.50, .42, 3.00, lambda u: .52 * max(0, 1 - abs(u) ** 2.7) ** .70 + .014, lambda u: .62 + .30 * abs(u) ** 3, .6, 8, 6, 7, 15, True, bow=[(.97, -.02, .054), (1.01, .34, .054), (1.05, .66, .052), (1.08, .94, .048), (1.09, 1.18, .046), (1.08, 1.30, .048)], stern=[(.97, -.02, .054), (1.01, .34, .054), (1.05, .66, .052), (1.08, .94, .048), (1.09, 1.14, .046), (1.08, 1.26, .048)], tilt=2.2)
    crane(.0, .70, q, 1.78, .92, -122); box(.40, .40, .04, (.0, .72, q + .01), M.stone(1))
    planks_pile(-1.52, -1.10, q, .80, 3, .12, 2, 4); planks_pile(-1.12, -1.62, q, 1.2, 2, .14, -3, 2); coil(-.62, -1.12, q, .15, 5); D.pot(-1.70, -1.52, 1.15, '#8f4526', q); D.pot(-1.72, -1.78, .9, '#a8502c', q); chips(-1.0, -.45, -1.0, -.82, 14, q + .02); adze(-.95, -1.36, q + .01, 30)
    # the landing of timber on the far side, posts in the water
    landing(.14, 1.86, 1.12, 1.74, .26, .44, post=.050); moor(1.70, 1.20, .34, .26, .055); moor(.74, 1.20, .30, .26, .05); lantern(1.72, 1.64, .26, .98, brass=True, to=-1); BZ.bale(.46, 1.50, .28, 8); BZ.bale(.46, 1.50, .50, -6, '#e6cf9c'); D.pot(1.12, 1.56, .9, '#8f4526', .28)
    moor(1.30, -.98, .50); moor(-.50, -1.86, .30, q, .05); M.banner(-1.84, -1.88, 1.95, .40, .74); M.banner(-.08, 1.86, 2.35, .40, .74); S.done()


# ------------------------------------------------------------------ IV: the quay with the guard house
def dock_a4():
    """Shahi Age: a quay of dressed red stone with a guard house of two storeys under a small dome, a work hall with arches under a curved roof, and a galbat of the western coast on the slip, long and low with its raking prow."""
    RED, MARB, ROSE = T4.RED, T4.MARB, T4.ROSE; S = T3.Stone(); q = .28; GY = T4.GREY
    bed(S, -1.98, .06, .46, 1.98, q, GY, ROSE, rows=2, a=.26); bed(S, -1.98, .06, -1.98, -.74, q, GY, ROSE, rows=2, a=.26); slip(-1.05, 1.24, q - .03, .58, mat('#9a7c6a', .95, noise=.3, scale=7), skids=10); T3.flat(S, -1.96, -1.08, SLIP - .56, SLIP + .56, q - .03, ROSE, .28); aside(lambda S: sill(S, -.736, .456, q - .03, GY, joint='#9a7c6a'))
    bed(S, .02, 1.62, 1.16, 1.94, q, GY, ROSE, rows=2, a=.26); box(.20, .70, .03, (.05, 1.55, q + .001), mat('#c79a80', .9, noise=.2, scale=10))
    for r in ((-1.98, .06, .46, 1.98), (-1.98, .06, -1.98, -.74)): S.course((r[0] + r[1]) / 2, (r[2] + r[3]) / 2, (r[1] - r[0]) / 2, (r[3] - r[2]) / 2, [(0, q - .04), (.02, q + .012)], MARB, .34, .06)
    # the work hall
    cx, cy, X, Y, F, G = -1.30, 1.26, .62, .54, q + .08, 1.30; T4.mplinth(S, cx, cy, X + .02, Y + .02, q - .02, F - q + .02, niche=0); S.wall(cx, cy + Y - .10, X, .09, F, G, RED); S.wall(cx - X + .08, cy, .08, Y, F, G, RED, faces='SEW'); box(2 * X - .2, .03, G - F - .06, (cx, cy + Y - .21, (F + G) / 2), T4.DARK())
    T4.arcade(S, (cx - X + .04, cy - Y + .06), (cx + X - .04, cy - Y + .06), 2, F, G, RED, MARB, .044, .10, 5, spring=.58)
    t = T4.chhajja(S, cx, cy, X, Y, G + .08, .17, .08, br=.26, bh=.18); S.course(cx, cy, X, Y, [(0, G), (0, G + .08)], RED, .3); T4.bangla(S, cx, cy, t - .02, X + .04, Y + .04, .52, 'x', ['#c9b192', '#c4ab8b', '#cfb899', '#bfa584'], .18, 0, .055, RED, .20, RED, MARB)
    planks_pile(cx + .16, cy, F, .78, 3, .12, 0, 6); coil(cx - .30, cy - .16, F, .14, 6)
    # the guard house at the edge of the water
    gx, gy, a, g1 = -.34, 1.40, .32, 1.62; S.course(gx, gy, a + .04, a + .04, [(.06, q), (.04, q + .10), (0, q + .14)], RED, .28); S.wall(gx, gy, a, a, q + .10, g1, RED); s_, e_ = T4.P4('S', gx, gy - a), T4.P4('E', gx + a, gy)
    T4.arch(S, s_, 0, q + .10, .30, .72, .46, .84, .07, 'dark', RED, MARB, 5); T4.jali(S, e_, 0, q + .42, .26, .34); [T4.panel(S, p, 0, g1 - .26, .30, .16, fill=RED) for p in (s_, e_)]
    t = T4.chhajja(S, gx, gy, a, a, g1 + .02, .16, .07, br=.22, bh=.14); T4.merlons(S, (gx - a, gy - a), (gx + a, gy - a), t + .01, w=.15, h=.17, t=.07); T4.merlons(S, (gx + a, gy - a), (gx + a, gy + a), t + .01, w=.15, h=.17, t=.07); zt = T4.chhatri(S, gx, gy, t + .01, .20, .46, .30, gold=False); ball(.034, mat('#e9ddc8', .6), None, (gx, gy, (zt or t + .95) + .012), seg=10)      # roof tips plain: no pots, no spire
    T4.hanging(gx - .0, gy - a - .06, g1 - .10, .20, .34)
    # the galbat: square stern, long prow, nailed planks, a painted strake
    hullframe(-.50, .44, 3.05, lambda u: (.44 * (1 - abs(u) ** 2.8) ** .75 if u > -.9 else .44 * (1 - .9 ** 2.8) ** .75) + .02, lambda u: .44 + (.16 * max(0, u) ** 2 if u > 0 else .40 * max(0, -u) ** 2.4), .5, 7, 6, 7, 15, False, bow=[(.95, -.02, .048), (1.00, .22, .048), (1.04, .42, .048), (1.06, .56, .048)], prow=(.72, .60, 1.52, .84), flat=True, tilt=2.4, paint={5: '#7a2a1c'})
    crane(.0, .66, q, 1.55, .80, -118)
    # the near quay: sawn planks, a sail being sewn, water jars, rope
    planks_pile(-1.50, -1.08, q + .01, .85, 3, .12, 0, 5); coil(-.86, -1.04, q + .01, .15, 5); coil(-.52, -1.02, q + .01, .13, 4)
    box(.95, .52, .016, (-1.05, -1.60, q + .02), mat('#efe3c4', .95, noise=.08, scale=8), None, (0, 0, 4)); [box(.95, .02, .010, (-1.05, -1.60 + .13 * k, q + .032), mat('#c9b88e', .95), None, (0, 0, 4)) for k in (-1, 0, 1)]; BZ.rolls(-.46, -1.52, -.16, -1.52, q + .02, 3, 2, L=.34)
    D.pot(-1.74, -1.44, .9, '#2f8a90', q); D.pot(-1.76, -1.68, .75, '#a8502c', q); moor(-.06, -1.86, .32, q, .05, mat('#8d8074', .9, noise=.2)); chips(-1.7, -.3, -.90, -.80, 12, q + .02)
    st = mat('#a59a8e', .9, noise=.2); moor(1.24, 1.26, .32, q, .055, st); moor(.70, 1.28, .30, q, .055, st); lantern(1.52, 1.24, q, 1.0, brass=True, to=-1); BZ.bale(.42, 1.62, q + .01, 5); BZ.bale(.74, 1.66, q + .01, -8, '#e6cf9c'); BZ.bale(.58, 1.64, q + .22, 10, '#efe0bd')
    moor(1.34, -.98, .50); M.banner(-1.84, -1.84, 1.98, .40, .74); M.banner(1.02, 1.86, 1.80, .40, .74); S.done()


# ------------------------------------------------------------------ the four directions
def turned_over(fn, x=1, swap=False):
    """x -1: the water on the other side of the yard. swap: x and -y change places, so that the water lies along the other axis."""
    def go():
        global BACK
        import bpy
        BACK = BACK or x < 0; fn(); bpy.context.view_layer.update(); obs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.is_shadow_catcher]; W = [o.matrix_world.copy() for o in obs]; T = Matrix.Diagonal((x, 1, 1, 1))
        if swap: T = Matrix(((0, -1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ T
        for o, m in zip(obs, W): o.parent = None; o.matrix_parent_inverse = Matrix(); o.matrix_world = T @ m
        bpy.context.view_layer.update()
    return go


THINGS = {}; dock_a2, dock_a3, dock_a4 = whole(dock_a2), whole(dock_a3), whole(dock_a4)
for n_, f_, up_ in (('dock', dock, 190), ('dock_a2', dock_a2, 200), ('dock_a3', dock_a3, 210), ('dock_a4', dock_a4, 230)):
    for s_, a_ in (('', None), ('_l', (1, True)), ('_u', (-1, False)), ('_r', (-1, True))): THINGS[n_ + s_] = dict(fn=turned_over(f_, *a_) if a_ else f_, size=4, up=up_, side=170, colours=112)
if __name__ == '__main__':
    run(THINGS)
