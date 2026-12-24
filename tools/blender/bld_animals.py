"""Pixel-style stable, elephant stockade and rice field. See kit.py for how to run."""
from kit import *
import os
from mathutils import noise as mn
import horse, elephant

FRESH, WORN, OLD = lin('#dcb868'), lin('#b08a50'), lin('#7d6a4c')      # straw: new gold, sun-browned, rain-greyed
HAY = ['#dcbc66', '#cba750', '#e8cd80', '#b48f42', '#c2a04c']
U = rnd.uniform
blend = lambda a, b, t: [p + (q - p) * t for p, q in zip(a, b)]
clamp = lambda x: max(0., min(1., x))


def fbm(*p, f=1.):
    """Soft noise, about -1..1."""
    v = Vector((*p, 0)[:3]) * f; return mn.noise(v) + .5 * mn.noise(v * 2.1 + Vector((7, 3, 1))) + .25 * mn.noise(v * 4.3)


# ------------------------------------------------------------------ helpers
class Strands:
    """Many small coloured slivers gathered into one mesh."""
    def __init__(self): self.v, self.f, self.c = [], [], []

    def add(self, lo, hi, w, up, col, w2=.8, root=1.):
        """A ridged straw from lo (the free end, standing proud) to hi, darkening by `root` towards hi."""
        s = up.cross(hi - lo).normalized() * w; i = len(self.v)
        self.v += [lo - s + up * .75, lo + up * 1.35, lo + s + up * .75, hi - s * w2 + up * .1, hi + up * .5, hi + s * w2 + up * .1]
        self.f += [(i, i + 1, i + 4, i + 3), (i + 1, i + 2, i + 5, i + 4), (i, i + 2, i + 1)]; self.c += [col] * 3 + [[x * root for x in col]] * 3

    def blade(self, pts, ws, col, side, root=1.):
        """A flat leaf along pts with half widths ws, shaded by `root` at its foot."""
        i = len(self.v)
        for p, w in zip(pts, ws): self.v += [p - side * w, p + side * w]
        self.f += [(i + 2 * k, i + 2 * k + 1, i + 2 * k + 3, i + 2 * k + 2) for k in range(len(pts) - 1)]; n = len(pts) - 1
        for k in range(n + 1): self.c += [[x * (root + (1 - root) * min(1, 1.5 * k / n)) for x in col]] * 2

    def make(self, parent=None): return mesh(self.v, self.f, mat('#ffffff', .95, vcol=True), parent, cols=self.c, smooth=False)


def tint(cols, a=.8, b=1.12):
    g = U(a, b); return [x * g for x in lin(rnd.choice(cols))]


def wood(axis='z', tone=0):
    """Weathered timber with the grain along an axis."""
    return mat(['#74502f', '#86603c', '#64452a', '#917050'][tone % 4], .9, noise=.55, scale=11, bump=.9, grain=tuple(.35 if a == axis else 4 for a in 'xyz'))


def axis_of(a, b):
    d = [abs(q - p) for p, q in zip(a, b)]; return 'xyz'[d.index(max(d))]


def log(a, b, r, r2=None, tone=0, cut=True):
    """A round timber with pale sawn ends."""
    a, b = Vector(a), Vector(b); L = (b - a).length; n = max(2, min(8, int(L / .16))); r2 = r2 or r; m = wood(axis_of(a, b), tone); w = min(.07 * r + .006 * L, .014); d = (b - a).normalized(); o = d.orthogonal().normalized(); q = d.cross(o); h = U(0, 9)
    P = [a.lerp(b, k / n) + (o * math.sin(h + k * 1.9) + q * math.cos(h * 2 + k * 1.4)) * w * (0 < k < n) for k in range(n + 1)]     # hand-hewn: never quite straight or even
    V = [p + (o * math.cos(t) + q * math.sin(t)) * z for k, p in enumerate(P) for z in [(r + (r2 - r) * k / n) * (1 + U(-.05, .05) * (0 < k < n))] for t in (2 * math.pi * i / 11 for i in range(11))]
    mesh(V, [(k * 11 + i, k * 11 + (i + 1) % 11, k * 11 + 11 + (i + 1) % 11, k * 11 + 11 + i) for k in range(n) for i in range(11)], m)
    for e, z in ((a, -1), (b, 1)): rod(e - d * .001, e + d * .001 * z, (r if z < 0 else r2) * .99, m, seg=11)
    if cut:
        d = (Vector(b) - Vector(a)).normalized() * .006; e = mat('#bb9160', .9, noise=.35, scale=30); p, q = Vector(a), Vector(b)
        rod(p - d, p + d * .2, r * .8, e); rod(q - d * .2, q + d, (r2 or r) * .8, e)


def lash(p, r, axis='z', turns=3, t=.013, col='#b08d58'):
    """Rope wound round a log at p."""
    m = mat(col, .95)
    for k in range(turns):
        o = (k - (turns - 1) / 2) * t * 1.9; pts = []
        for i in range(14):
            a = 2 * math.pi * i / 14; c, s = (r + t * .4) * math.cos(a), (r + t * .4) * math.sin(a)
            pts.append((p[0] + c, p[1] + s, p[2] + o) if axis == 'z' else (p[0] + o, p[1] + c, p[2] + s) if axis == 'x' else (p[0] + c, p[1] + o, p[2] + s))
        tube(pts, t, m, seg=6, closed=True)


def earth(hx, hy, wob=.05, col='#a3743f', wet=(), z=.012):
    """Trodden ground: uneven edge breaking up into the grass, pale worn paths, damp and darker patches. wet lists (x, y, radius)."""
    base, pale, dark, n, m = lin(col), lin('#c39a63'), lin('#7a5630'), 128, 26; v, c = [], []
    for j in range(m + 1):
        for k in range(n):
            a = 2 * math.pi * k / n; q = min(1 / max(abs(math.cos(a)), abs(math.sin(a))), 1.33); e = 1 - wob + wob * (fbm(math.cos(a) * 5, math.sin(a) * 5, 3) + U(-.25, .25)) * .8
            x, y = hx * q * min(e, 1.0) * j / m * math.cos(a), hy * q * min(e, 1.0) * j / m * math.sin(a); h = fbm(x, y, f=2.6); t = fbm(x, y, 5, f=9)
            g = blend(blend(base, pale, clamp(h * .9)), dark, clamp(-h * .8 - .1)); w = max([clamp(1.4 - math.hypot(x - p, y - r) / s) for p, r, s in wet] or [0]); g = blend(g, dark, clamp(w) * .8)
            v.append((x, y, z * (1 if j < m else .4) + .006 * h * (j < m))); c.append([i * (1 + .22 * t) for i in g])
    mesh(v, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(m) for k in range(n)], mat('#ffffff', 1, noise=.14, scale=34, bump=.5, vcol=True), cols=c, smooth=False)


def plaster(a, b, h, out, z=0., col='#dba65c', foot='#9b6a44', band=.0, holes=()):
    """Hand-smoothed mud plaster on a wall from a to b: blotches, rain streaks, splash-back at the foot, lost patches showing the brown daub.
    out is the way it faces; band is the height of a red-earth dado; holes lists (u, z, r) of extra worn patches."""
    a, b = Vector((*a, z)), Vector((*b, z)); L = (b - a).length; o = Vector((*out, 0)); nx, nz = int(L / .026), int(h / .026); v, c = [], []; seed = a.x * 3 + a.y * 5
    base, light, foot_, daub, red = lin(col), lin('#eac68a'), lin(foot), lin('#8a5d38'), lin('#a65a38')
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, q = L * i / nx, h * j / nz; f = fbm(u + seed, q * 1.2, f=2.4); g = fbm(u * 6 + seed, q, 4, f=1.3); t = fbm(u + seed, q, 9, f=11)
            k = blend(base, light, clamp(.35 + f * .7)); k = blend(k, foot_, clamp(-g * .55) * .5); k = blend(k, foot_, clamp(1 - (q - .03) / (.20 + .10 * f)) * .75)
            if q < band + .012 * g: k = blend(red, foot_, clamp(.15 + .5 * f))
            lost = fbm(u + seed + 4, q, 2, f=3.6) > .62 or any(math.hypot((u - p) * .8, q - r) < s * (1 + .45 * t) for p, r, s in holes)
            if lost: k = blend(daub, foot_, .3 + .3 * t)
            p = a.lerp(b, i / nx) + o * ((-.014 if lost else 0) + .010 * f + .004 * t); v.append(p + Vector((0, 0, q))); c.append([x * (1 + .14 * t) for x in k])
    n = nx + 1; mesh(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nz) for i in range(nx)], mat('#ffffff', .95, noise=.10, scale=40, bump=.5, vcol=True), cols=c)


def straw(p, h=0.):
    """Weathered straw colour at a place on a roof: broad drifts of gold, brown and grey, h lifts it."""
    f = fbm(p.x + 3, p.y, p.z * 1.6, f=1.5) + .35 * fbm(p.x, p.y, p.z, f=7); c = blend(WORN, FRESH, clamp(.30 + f * 1.1 + h)); c = blend(c, OLD, clamp(-f * 1.5 + .05 - h) * .95); g = U(.86, 1.10); return [x * g for x in c]


def thatch(cx, cy, z0, ex, ey, z1, tx, ty=0., sag=.05, rad=.20, thick=.15, bands=()):
    """Thick combed straw: rounded-corner eaves (half sizes ex, ey at z0) rising to a ridge (tx, ty at z1), in ragged overlapping coats."""
    i = .07; mesh([(cx + sx * x, cy + sy * y, z) for x, y, z in ((ex - i, ey - i, z0), (max(tx - i, .01), max(ty - i, .001), z1 - .06)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], mat('#4a3519', 1), smooth=False)
    def at(sec, t, q, up=0.):
        X, Y, r = ex + (tx - ex) * q, ey + (ty - ey) * q, rad * (1 - q); k, corner = divmod(sec, 2); sx, sy = ((1, -1), (1, 1), (-1, 1), (-1, -1))[k]     # 0 south, 1 SE corner, 2 east ...
        if corner: a = R(-90 + 90 * k + 90 * t); x, y = sx * (X - r) + r * math.cos(a), sy * (Y - r) + r * math.sin(a)
        else: w = 2 * t - 1; x, y = (w * (X - r), -Y) if k == 0 else (X, w * (Y - r)) if k == 1 else (-w * (X - r), Y) if k == 2 else (-X, -w * (Y - r))
        z = z0 + (z1 - z0) * (q - sag * math.sin(math.pi * clamp(q))); return Vector((cx + x, cy + y, z + up + .028 * fbm(x, y, f=1.7) * (1 - q)))
    S = Strands(); slope = math.hypot(z1 - z0, max(ey - ty, .01)); n = max(3, round(slope / .20))
    for sec in range(8):
        far = sec > 3 and sec != 7; L = math.pi / 2 * rad if sec % 2 else 2 * (ex if sec % 4 == 0 else ey) - 2 * rad; nb = int(L / (.045 if far else .0135)); wd = 2.6 if far else 1
        for k in range(nb):     # the cut ends under the eaves: a deep ragged fringe, darker the lower it sits
            for j in range(1 if far else 5):
                t = clamp((k + U(0, 1)) / nb); d = thick * (j + U(0, .8)) / 5; p = at(sec, t, -.01 + .02 * U(0, 1) + d * .34) - Vector((0, 0, d)); q = at(sec, t, .16) - Vector((0, 0, d * .7)); nr = (at(sec, min(1, t + .01), .1) - at(sec, t - .01, .1)).cross(at(sec, t, .2) - p).normalized(); g = 1.0 - .70 * d / thick
                S.add(p, q, U(.007, .012) * wd, nr * .012, [x * g for x in straw(p)], root=.5)
        for c in range(n):
            for k in range(nb):
                t = clamp((k + U(-.3, 1.3)) / nb); a = at(sec, t, 0); w = (.42 * fbm(a.x, a.y, c * 3.7, f=2.2) + .20 * U(-1, 1) * U(.2, 1)) if c else U(-.16, .10); q0 = (c + w) / n; q1 = min(1.0, (c + 1.75) / n)
                lo, hi = at(sec, t, q0), at(sec, clamp(t + U(-.35, .35) / max(L, .3) * .12), q1); nr = (at(sec, min(1, t + .01), q0) - at(sec, max(0, t - .01), q0)).cross(hi - lo).normalized()
                S.add(lo, hi, U(.007, .0125) * wd, nr * (.036 + .012 * (c % 2) + U(-.006, .010)), straw(lo, .12), root=.55)
    for k in range(int(ex * 14)):     # stray straws
        sec = rnd.choice((0, 0, 1, 2, 7)); t, q = U(0, 1), U(0, .85); p = at(sec, t, q, .055); e = at(sec, clamp(t + U(-.05, .05)), q + .13, .05); S.add(p, e, .009, Vector((0, 0, .02)), blend(FRESH, [1, .9, .6], .1))
    S.make()
    for q in bands:   # split-bamboo battens, tied down
        m = mat('#94713f', .9, noise=.4, scale=20); P = [at(sec, k / (14 if sec % 2 == 0 else 5), q, .062 + U(-.006, .006)) for sec in (7, 0, 1, 2) for k in range(15 if sec % 2 == 0 else 6)][3:]; tube(P, .014, m, seg=7)
        for p in P[2::3]: ball(.026, mat('#5c4024', .9), None, p, seg=8)


def ridge(cx, cy, z, hl, r=.10, drop=.26, run=.30):
    """The ridge cap: a thick saddle of straw bent over the top, trimmed below, sewn down with rods and crossed cords."""
    S = Strands(); n = int((2 * hl + .24) / .013); top = lambda x: z + .045 + .05 * (abs(x) / (hl + .1)) ** 3
    prof = lambda x, u, up=0.: Vector((cx + x, cy + (r + up) * math.sin(u * 1.35) if u < 1 else cy + (r + up) * .976 + (u - 1) * run, top(x) - (r + up) * (1 - math.cos(u * 1.35)) + up if u < 1 else top(x) - r * .78 + up * .3 - (u - 1) * drop))     # u 0 at the crest, 1..2 down a flank
    for s in (-1, 1):
        fl = lambda v: Vector((v.x, 2 * cy - v.y, v.z)) if s < 0 else v
        for k in range(n):
            x = -hl - .12 + (2 * hl + .24) * (k + U(0, 1)) / n; e = 1.78 + .06 * math.sin(x * 19) + U(-.10, .06); b = prof(x, 1); nr = Vector((0, s * .75, .65)); c = straw(b, .22)
            S.add(fl(prof(x + U(-.012, .012), e)), fl(prof(x, .95)), U(.008, .013), nr * .035, c, root=.95); S.add(fl(prof(x, 1.0)), fl(prof(x, .5)), .012, nr * .022, c); S.add(fl(prof(x, .55)), fl(prof(x, -.05)), .012, Vector((0, 0, .022)), c)
        for i in range(2): tube([fl(prof(-hl - .08 + (2 * hl + .16) * k / 12, (1.12, 1.52)[i])) + Vector((0, s * .03, .035)) for k in range(13)], .012, mat('#94713f', .9), seg=7)
        m = max(3, round(hl * 7))
        for k in range(m):
            for a, b in ((0, 1), (1, 0)): x0, x1 = (-hl + 2 * hl * (k + q) / m for q in (a, b)); tube([fl(prof(x0, 1.12)) + Vector((0, s * .035, .042)), fl(prof(x1, 1.52)) + Vector((0, s * .035, .042))], .0085, mat('#5c4024', .9), seg=6)
    S.make(); m = mat('#c79f5c', .95, noise=.5, scale=60, grain=(4, 1, 1))
    for x in (-hl - .11, hl + .11):     # tied butt ends
        ball(r * .95, m, None, (cx + x, cy, top(x) - r * .55), (.35, 1, .9), seg=14)
        tube([(cx + x * .97, cy + (r + .02) * math.cos(a), top(x) - r * .55 + (r + .02) * math.sin(a)) for a in (2 * math.pi * k / 14 for k in range(14))], .012, mat("#5c4024", .9), seg=6, closed=True)


def hay(x, y, rx, ry, h, n=1100, z=.01, cols=HAY, core='#8f6c2c'):
    """A heap of loose straw."""
    q = [(math.sin(a), math.cos(a)) for a in (math.pi * k / 16 for k in range(8, -1, -1))]
    loft([(h * .93 * s, max(rx * .93 * c, .002), max(ry * .93 * c, .002)) for c, s in q], mat(core, 1), None, (x, y, z), sub=1); S = Strands()
    for k in range(n):
        a, u = U(0, 2 * math.pi), U(0, 1) ** .7 * 1.5; p = Vector((math.cos(a) * math.sin(u), math.sin(a) * math.sin(u), math.cos(u))); q = Vector((p.x * rx, p.y * ry, p.z * h)); nr = Vector((p.x / rx, p.y / ry, p.z / h)).normalized()
        d = Vector((p.x, p.y, -math.sin(u) * 1.2)) + Vector((U(-.7, .7), U(-.7, .7), U(-.3, .3))); d = (d - nr * d.dot(nr)).normalized() * U(.06, .11); q += Vector((x, y, z))
        lo = q + d; lo.z = max(lo.z, .02); S.add(lo, q - d, U(.007, .012), nr * U(.012, .035), [i * (.62 + .45 * math.cos(u)) for i in tint(cols, .8, 1.15)])
    S.make()


def litter(x0, x1, y0, y1, n, z=.016, cols=HAY):
    """Straw strewn on the ground."""
    S = Strands()
    for k in range(n):
        a = U(0, 6.28); p = Vector((U(x0, x1), U(y0, y1), z)); d = Vector((math.cos(a), math.sin(a), 0)) * U(.04, .08); S.add(p + d, p - d, U(.006, .010), Vector((0, 0, .010)), tint(cols, .8, 1.1))
    S.make()


def banner(x, y, h, w=.30, drop=.62, top=.06):
    """A swallow-tailed team banner on a crossbar, facing -Y."""
    log((x, y, 0), (x, y, h), .026, .020, cut=False); br = mat('#d79c34', .35, .7); ball(.045, br, None, (x, y, h + .03), (1, 1, 1.25), seg=10); lash((x, y, .06), .03, turns=3)
    z = h - top; yy = y - .035; rod((x - w / 2 - .05, yy, z), (x + w / 2 + .05, yy, z), .020, wood('x'))
    for s in (-1, 1): ball(.030, br, None, (x + s * (w / 2 + .06), yy, z), seg=8)
    cloth(x, yy - .012, z - .01, w, drop)


def folds(a):
    """Team colour for a fold of cloth at phase a: bright crest, darker valley."""
    g = .62 - .38 * math.sin(a); return [c * g for c in lin(TEAM)]


def cloth(x, y, z, w, drop, tail=.17):
    v, c = [], []; n = 18; m = 8
    for j in range(m + 1):
        for i in range(n + 1):
            q = i / n; t = j / m; a = q * 14 + 1.3 * math.sin(t * 2.6); c.append(folds(a)); v.append((x + w * (q - .5), y - .014 * math.sin(a), z - t * (drop - tail * (1 - abs(2 * q - 1)))))
    mesh(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mat('#ffffff', .8, vcol=True), cols=c)


def trough(x, y, sx, sy, h, fill, leg=False):
    """A hollowed timber trough; fill is a material for the surface."""
    t = .045; m = wood('x' if sx > sy else 'y', 3); z = h / 2 + (.10 if leg else 0)
    for s in (-1, 1): box(sx, t, h, (x, y + s * (sy - t) / 2, z), m); box(t, sy - t, h * .96, (x + s * (sx - t) / 2, y, z), wood('y', 1))
    if fill: box(sx - t, sy - t, .02, (x, y, z + h * .22), fill)
    else: paddy(x - (sx - t) / 2, x + (sx - t) / 2, y - (sy - t) / 2, y + (sy - t) / 2, z + h * .24, lambda a, b: True, lim=.12)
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
def flee(b):
    """When the building burns the animal is long gone."""
    if os.environ.get('FALL'):
        for o in b.root.children_recursive: o.hide_render = True


def stable():
    earth(1.46, 1.46, wet=((-.38, -.62, .46), (.36, -.46, .2)))
    X0, X1, Y0, Y1, H, N = -1.38, 1.06, .14, 1.28, 1.52, 4; cx, cy, hx, hy = (X0 + X1) / 2, (Y0 + Y1) / 2, (X1 - X0) / 2, (Y1 - Y0) / 2; dark = mat('#1d120b', 1)
    # floor of beaten earth with a timber kerb, three walls
    box(X1 - X0 + .16, Y1 - Y0 + .16, .09, (cx, cy, .045), mat('#8d6b49', .95, noise=.25, scale=9, bump=.8)); log((X0 - .1, Y0 - .09, .06), (X1 + .1, Y0 - .09, .06), .055, tone=1)
    for x in (X0, X1): box(.09, Y1 - Y0, H, (x, cy, H / 2), MUD())
    box(X1 - X0, .09, H, (cx, Y1, H / 2), mat('#a98757', .95, noise=.2, scale=6)); plaster((X1 + .05, Y0), (X1 + .05, Y1 + .045), H, (1, 0), band=.30, holes=((.62, .52, .09), (1.02, .33, .08), (.12, .38, .06)))
    plaster((X0, Y1 - .055), (X1, Y1 - .055), H, (0, -1)); plaster((X0 + .055, Y1), (X0 + .055, Y0), H, (1, 0))
    bays = [X0 + k * (X1 - X0) / N for k in range(N + 1)]; mid = [(p + q) / 2 for p, q in zip(bays, bays[1:])]
    for x in bays[1:-1]:   # plank partitions
        for k in range(4): box(.045, .95, .17, (x, Y0 + .52, .19 + k * .18), wood('y', k))
    # front posts with footing, rope bindings and bracket heads; the beam they carry
    for k, x in enumerate(bays):
        box(.18, .18, .12, (x, Y0, .13), mat('#a99a80', .9, noise=.2, scale=12)); log((x, Y0, .14), (x, Y0, H), .064, .056, tone=k, cut=False); lash((x, Y0, .30), .062, turns=3); lash((x, Y0, 1.14), .060, turns=3)
        box(.32, .12, .07, (x, Y0, H - .10), wood('x', 1)); box(.19, .13, .06, (x, Y0, H - .16), wood('x', 2))
    log((X0 - .22, Y0, H), (X1 + .24, Y0, H), .062); log((X1, Y0 - .22, H + .02), (X1, Y1 + .2, H + .02), .055)
    # right-hand wall: posts, rail, small barred windows
    for y in (cy, Y1): log((X1 + .07, y, .05), (X1 + .07, y, H), .048, tone=int(y * 9), cut=False)
    log((X1 + .075, Y0, .40), (X1 + .075, Y1, .40), .030, tone=1, cut=False)
    for y in (cy - hy / 2, cy + hy / 2):
        box(.03, .22, .28, (X1 + .02 + .045, y, .92), dark)
        for z in (-.16, .16): box(.05, .30, .035, (X1 + .02 + .055, y, .92 + z), wood('y'))
        for s in (-1, 1): box(.05, .035, .31, (X1 + .02 + .055, y + s * .125, .92), wood()); rod((X1 + .02 + .06, y + s * .04, .77), (X1 + .02 + .06, y + s * .04, 1.07), .013, wood())
    # half doors with cross braces; the horse's stands open
    bw = (X1 - X0) / N - .13; y = Y0 - .02
    for b, x in enumerate(mid):
        if b == 2: continue
        for k in range(5): box(bw / 5 - .008, .035, .44, (x - bw / 2 + (k + .5) * bw / 5, y, .36), wood('z', [1, 3, 0, 3, 1][k]))
        for z in (.17, .56): box(bw - .012, .035, .060, (x, y - .029, z), wood('x', 2))
        for s in (-1, 1): box(.050, .035, .44, (x + s * (bw / 2 - .022), y - .033, .362), wood('z', 2)); box(.045, .03, .50, (x, y - .028 - .004 * s, .365), wood('z', 2), rot=(0, s * 48, 0))
    hay(mid[1], Y0 + .55, .22, .34, .80, 460, .08); litter(X0 + .1, X1 - .1, Y0 + .1, Y1 - .3, 160, .095)
    b = horse.Beast('horse', '#7e3f1c'); b.show(-1); b.pose({}, neck=2, head=-6); b.root.rotation_euler = (0, 0, R(-108)); b.root.location = (mid[2] + .06, Y0 + .16, .09); b.root.scale = (.88,) * 3; flee(b)
    cloth(mid[0], Y0 - .10, .64, .32, .44, 0)   # saddle cloth airing on the left door
    thatch(cx, cy, H, hx + .24, hy + .28, H + .78, .86, bands=(.42,)); ridge(cx, cy, H + .76, .86)
    # yard: rail fence, hay heap, fork, bucket, trough, banner
    rails([(.22, -1.38), (.82, -1.38), (1.41, -1.38), (1.41, -.80), (1.41, -.22), (1.41, .36), (1.41, .94)], .50, .052, (.20, .39), .030)
    litter(.1, 1.36, -1.3, -.1, 260); hay(1.00, -.62, .36, .40, .50, 900)
    f = lambda t, s=0: (.66 + s * .06 + .10 * t, -.92 + .06 * s + .10 * t, .02 + .84 * t); rod(f(0.18), f(1), .021, wood('z', 3)); rod(f(.2, -1), f(.2, 1), .015, wood('y', 2))
    for s in (-1, 0, 1): rod(f(.2, s), f(0, s), .012, wood('z', 2))
    trough(-.38, -.62, .84, .32, .24, None); banner(-1.0, -1.02, 1.5, .36, .74)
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
    thatch((G0 + G1) / 2, GY, 2.14, .92, .27, 2.46, .66, rad=.12, thick=.10); ridge((G0 + G1) / 2, GY, 2.44, .66, .07, .13, .13)
    for i in range(6): p = (G0 + .06, GY + .20 + i * .165); log((*p, .06), (*p, 1.25 + U(-.03, .03)), .068, tone=i + 1)
    for z in (.3, 1.0): log((G0 + .14, GY + .1, z), (G0 + .14, GY + 1.1, z), .04, tone=2)
    # shelter: great posts, braces, half-height back wall, long roof
    X0, X1, Y0, Y1, H = -1.18, 1.42, .46, 1.58, 2.02; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    box(X1 - X0, .07, 1.30, (cx, Y1, .65), mat('#a98757', .95)); plaster((X0, Y1 - .05), (X1, Y1 - .05), 1.30, (0, -1), band=.30); log((X0, Y1 - .02, 1.30), (X1, Y1 - .02, 1.30), .065, tone=3, cut=False)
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
    thatch(cx, cy, H + .06, 1.62, .88, H + .92, .98, bands=(.38,)); ridge(cx, cy, H + .90, .98)
    # the elephant, tethered
    b = elephant.Beast('elephant', '#625a51'); b.show(-1); b.pose({'FL': (8, -4), 'RR': (-6, 0)}, neck=-4, tail=6, ear=10); b.root.rotation_euler = (0, 0, R(-112)); b.root.location = (.30, -.08, .01); flee(b)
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
def bund(pts, w, h, z0=0., z1=None, step=.05):
    """An earth bank between paddies, trodden pale on top, wet and dark at the foot, tufted with grass. z0/z1: water level on its left and right."""
    P = [Vector((*p, 0)) for p in pts]; z1 = z0 if z1 is None else z1; rows, V, F, C = [], [], [], []; top, side, wet = lin('#a87f50'), lin('#7d5733'), lin('#49331d')
    for a, b in zip(P, P[1:]):
        n = max(1, round((b - a).length / step)); rows += [(a.lerp(b, k / n), (b - a).normalized()) for k in range(n + (b is P[-1]))]
    prof = ((-1.15, 0, wet), (-.85, .45, side), (-.5, .92, side), (-.15, 1.02, top), (.2, 1.0, top), (.55, .90, side), (.9, .42, side), (1.15, 0, wet)); m = len(prof)
    for p, d in rows:
        s = Vector((-d.y, d.x, 0)) * -1; q = w * (1.05 + .42 * fbm(p.x, p.y, f=4.5)); t = h * (1 + .35 * fbm(p.x, p.y, 3, f=5)); p = p + s * .014 * fbm(p.x, p.y, 6, f=3)
        for c, z, k in prof: v = p + s * c * q; f = fbm(v.x, v.y, z, f=9); lo = z0 if c < 0 else z1; v.z = lo - .01 + (max(z0, z1) + t - lo) * z + .008 * f; V.append(v); C.append(blend([x * (1 + .3 * f) for x in k], lin('#64803a'), .75 * clamp(z * 2 - 1) * (fbm(v.x, v.y, 2, f=4) > .22)))
    for i in range(len(rows) - 1): F += [(i * m + k, i * m + m + k, i * m + m + k + 1, i * m + k + 1) for k in range(m - 1)]
    mesh(V, F, mat('#ffffff', 1, noise=.18, scale=30, bump=.6, vcol=True), cols=C)


WORKED = [0]      # 1: fields being worked: wet mud in ridges with a little water between; 2: burnt

def paddy(x0, x1, y0, y1, z, inside, muddy=0., lim=.56):
    """Standing water: deep green-blue with mud showing through and flat streaks of reflected sky."""
    st = .022; nx, ny = int((x1 - x0) / st), int((y1 - y0) / st); deep, mud, sky = lin('#2f6a70'), lin('#5d4a30'), lin('#a9d6da'); v, c, f = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; a, b = (x + y), (x - y); g = blend(deep, mud, clamp(muddy + .45 * fbm(x, y, f=3))); k = fbm(a * 1.5, b * 6.5, f=1) + .45 * fbm(x, y, 8, f=1.4)
            if WORKED[0]:
                ridge = .5 + .5 * math.sin((x + 1.31) / .173 * 6.2832 + 1.57); w = clamp((k - .25) * 2 - ridge * 1.2); mudc = blend(lin('#402c1a'), lin('#6c4e30'), clamp(ridge * .8 + .35 * fbm(x, y, 3, f=5))) if WORKED[0] == 1 else blend(lin('#1e1813'), lin('#4a3c30'), clamp(ridge * .6 + .4 * fbm(x, y, 3, f=6)))
                v.append((x, y, z - .012 + .022 * ridge)); c.append(blend(mudc, lin('#4f7f84'), w * .8 if WORKED[0] == 1 else 0))
            else: v.append((x, y, z)); c.append(blend(g, sky, .9 if k > lim else .32 if k > lim - .16 else 0))
            if i < nx and j < ny and inside(x, y): q = j * (nx + 1) + i; f.append((q, q + 1, q + nx + 2, q + nx + 1))
    mesh(v, f, mat('#ffffff', .92 if WORKED[0] else .35, vcol=True), cols=c, smooth=False)


def season(S, grow, cut, burnt, mx, my, E, CX, Z):
    """The whole farm at one time of the year. grow 0 to 1: bare mud, sprouts, green, turning, ripe; cut 0 to 1: how much has been reaped, from the front."""
    side = Vector((.7071, .7071, 0)); up = Vector((0, 0, 1)); young, green, gold, pale, straw = (lin(c) for c in ('#a6cf4a', '#4f9426', '#d99c2a', '#f3cd62', '#c9a95c')); r = random.Random(5); V = r.uniform; rows = []
    for i in range(15): rows += [(-1.31 + i * .173, -1.32 + k * .048) for k in range(55)]
    for x, y in rows:
        x += V(-.012, .012); y += V(-.013, .013); f = fbm(x, y, 4, f=1.7); w = fbm(x, y, 6, f=1.1); big = V(.86, 1.12); keys = [V(0, 1) for _ in range(40)]
        if x < mx(y) - .07: z = Z[0] if y > my(x) + .08 else Z[1] if y < my(x) - .09 else None
        else: z = Z[2] if mx(y) + .08 < x < CX - .07 else None
        if z is None or grow <= 0: continue
        gone = ((x - y) / 2.84 * -1 + .5) < cut * 1.12 - .06 + .02 * f if cut else False      # they begin at the back and work towards the viewer
        q = iter(keys * 4); U_ = lambda a, b: a + (b - a) * next(q)
        if burnt or gone:
            for n in range(5):
                a = U_(0, 6.283); p = Vector((x, y, z)); d = Vector((math.cos(a), math.sin(a), 0)) * .02; S.blade([p, p + d + up * U_(.025, .045) * big], [.007, .005], [c * U_(.8, 1.1) for c in (lin('#1c1712') if burnt else straw)], side, .5)
            continue
        h = (.035 + .125 * min(1, grow * 1.7)) * big * (1 + .12 * f); ripe = clamp((grow - .55) / .4 + .25 * f); col = blend(blend(young, green, clamp(grow * 2.4 - .2)), blend(lin('#8c9a38'), gold, .5), ripe)
        for n in range(4 + int(6 * min(1, grow * 1.8))):
            a = U_(0, 6.283); d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((x, y, z)) + d * .012; k = h * U_(.72, 1.05); o = k * U_(.12, .42); S.blade([p, p + d * o * .3 + up * k * .6, p + d * o * .8 + up * k, p + d * o * 1.45 + up * k * .9], [.0062, .0088, .0072, .002], [c * U_(.88, 1.1) for c in col], side, .38)
        if grow > .6:
            for n in range(6):      # ears, nodding more the riper they are
                a = U_(0, 6.283); d = Vector((math.cos(a), math.sin(a), 0)) * .6 + Vector((.15, -.8 + w * .6, 0)); p = Vector((x, y, z)); k = U_(.150, .200) * big; c = [i * U_(.86, 1.12) for i in blend(lin('#9db548'), blend(gold, pale, clamp(.45 + f * .8)), ripe)]; t = p + d * .030 + up * k; b = .4 + .6 * ripe
                S.blade([p, p + d * .012 + up * k * .7, t], [.004, .004, .005], blend(lin('#8c9a38'), c, .5), side, .4); S.blade([t - d * .008, t + d * .022 + up * .004, t + d * .048 - up * .020 * b, t + d * .058 - up * .050 * b], [.006, .0125, .0115, .004], c, side)
    if cut and not burnt:       # sheaves stand where the reapers have passed
        for i in range(16):
            x, y = V(-1.2, 1.05), V(-1.2, 1.25); z = Z[0] if x < mx(y) - .1 and y > my(x) + .12 else Z[1] if x < mx(y) - .1 and y < my(x) - .12 else Z[2] if x > mx(y) + .12 else None
            if z is None or ((x - y) / 2.84 * -1 + .5) > cut * 1.12 - .16: continue
            for n in range(46):
                a = V(0, 6.283); d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((x, y, z)) + d * V(.02, .055); m = Vector((x, y, z + .10)) + d * .018; t = Vector((x, y, z + V(.19, .24))) + d * V(.04, .085); S.blade([p, m, t], [.006, .006, .011], [c * V(.85, 1.1) for c in blend(straw, pale, .5)], side, .4)
            rod((x, y, z + .085), (x, y, z + .112), .030, mat('#8a6a30', .9), seg=9)


def farm(crop=None):
    """Three rice paddies stepping down towards the viewer: tillering green behind, fresh seedlings in front, ripe gold on the right.
    crop: (grow, cut, burnt) for a farm in use, all three fields alike (stages.py)."""
    E = 1.42; earth(1.50, 1.50, .02, '#94683a'); CX = 1.19; ZA, ZB, ZC = .115, .055, .035     # water levels
    mx = lambda y: -.12 + .055 * math.sin(y * 2.3 + .4); my = lambda x: .06 + .05 * math.sin(x * 3.1)     # winding banks between the fields
    WORKED[0] = 0 if not crop else 2 if crop[2] else 1
    paddy(-E, .0, -.1, E, ZA, lambda x, y: x < mx(y) and y > my(x)); paddy(-E, .0, -E, .2, ZB, lambda x, y: x < mx(y) and y < my(x) + .03); paddy(-.2, CX, -E, E, ZC, lambda x, y: x > mx(y), .55)
    WORKED[0] = 0
    paddy(CX, E, -E, E, .045, lambda x, y: True)     # the ditch that feeds them
    S = Strands(); side = Vector((.7071, .7071, 0)); up = Vector((0, 0, 1))
    def leaf(x, y, z, h, cols, wide, lean=0., n=1):
        for k in range(n):
            a = U(0, 6.283); d = Vector((math.cos(a), math.sin(a), 0)); d = (d + Vector((.5, -.5, 0)) * lean); p = Vector((x, y, z)) + d * U(0, .014); q = h * U(.70, 1.05); o = h * U(.12, .42); c = [i * U(.88, 1.1) for i in cols]
            S.blade([p, p + d * o * .3 + up * q * .6, p + d * o * .8 + up * q, p + d * o * 1.45 + up * q * .90], [.0062 * wide, .0085 * wide, .0070 * wide, .002], c, side, .38)
    if crop: season(S, *crop, mx, my, E, CX, (ZA, ZB, ZC))
    g0, g1, y0, y1, r0, r1, st = (lin(c) for c in ('#4f9426', '#8cc044', '#a6cf4a', '#cfe272', '#d99c2a', '#f3cd62', '#8c9a38'))
    if not crop:      # tillering rice: close rows that almost hide the water
        for i in range(7):
            for k in range(26):
                x, y = -1.29 + i * .178, .10 + k * .050; f = fbm(x, y, f=2.2)
                if x < mx(y) - .075 and y > my(x) + .085: leaf(x + U(-.012, .012), y + U(-.012, .012), ZA, .135 * (1 + .14 * f), blend(g0, g1, clamp(.45 + f * .8)), 1.05, .12, 9)
        # seedlings: small bright tufts standing in open water
        for i in range(8):
            for k in range(19):
                x, y = -1.30 + i * .155, -1.31 + k * .074; f = fbm(x, y, 2, f=2.2)
                if x < mx(y) - .075 and y < my(x) - .10: leaf(x + U(-.008, .008), y + U(-.008, .008), ZB, .080, blend(y0, y1, clamp(.4 + f)), 1.15, 0, 6)
        # ripe rice: straw-green below, heads of grain bowed over by the wind
        for i in range(7):
            for k in range(62):
                x, y = -.03 + i * .182, -1.32 + k * .0435; f = fbm(x, y, 4, f=1.7); w = fbm(x, y, 6, f=1.1)
                if not mx(y) + .085 < x < CX - .075: continue
                x += U(-.012, .012); y += U(-.014, .014); leaf(x, y, ZC, .150, blend(st, r0, clamp(.3 + f * .6)), 1.0, .2, 4)
                for n in range(7):
                    a = U(0, 6.283); d = Vector((math.cos(a), math.sin(a), 0)) * .6 + Vector((.15, -.8 + w * .6, 0)); p = Vector((x, y, ZC)); h = U(.165, .205) * (1 + .10 * f); c = [i_ * U(.86, 1.12) for i_ in blend(r0, r1, clamp(.45 + f * .8))]; t = p + d * .030 + up * h
                    S.blade([p, p + d * .012 + up * h * .7, t], [.004, .004, .005], blend(st, c, .5), side, .4); S.blade([t - d * .008, t + d * .022 + up * .004, t + d * .048 - up * .020, t + d * .058 - up * .050], [.006, .0125, .0115, .004], c, side)
    S.make()
    # banks: outer square, winding inner ones; the ditch bank is cut by the sluice
    q = lambda f, a, b, n=16: [f(a + (b - a) * k / n) for k in range(n + 1)]; SY = .30
    for a, b, z in (((-E, -E), (-E, .06), ZB), ((-E, .06), (-E, E), ZA), ((-E, E), (mx(E), E), ZA), ((mx(E), E), (E, E), ZC), ((-E, -E), (mx(-E), -E), ZB), ((mx(-E), -E), (E, -E), ZC), ((E, -E), (E, E), ZC)): bund([a, b], .052, .055, z)
    bund(q(lambda y: (mx(y), y), -E, .06), .050, .040, ZB, ZC); bund(q(lambda y: (mx(y), y), .06, E), .052, .040, ZA, ZC); bund(q(lambda x: (x, my(x)), -E, mx(.06)), .050, .040, ZA, ZB)
    bund([(CX, -E), (CX, SY - .13)], .042, .055, ZC); bund([(CX, SY + .13), (CX, E)], .042, .055, ZC)
    G = Strands(); grass = [lin(c) for c in ('#5f8c2e', '#7fa540', '#4c7526', '#9aa84c')]
    for k in range(400):   # grass creeping along the banks
        s = U(-E, E); n = rnd.randrange(8); x, y, z = [(-E, s, .13), (s, E, .13), (s, -E, .07), (E, s, .06), (mx(s), s, .12 if s > .06 else .08), (CX, s, .07), (min(s, mx(.06)), my(min(s, mx(.06))), .13), (E, s, .06)][n]
        if fbm(x, y, 9, f=2.5) < -.12 or (n == 5 and abs(s - SY) < .2): continue
        x += rnd.choice((-1, 1)) * U(.02, .055); y += rnd.choice((-1, 1)) * U(.02, .055); c = rnd.choice(grass)
        for j in range(5): p = Vector((x + U(-.02, .02), y + U(-.02, .02), z - .035)); G.blade([p, p + Vector((U(-.03, .03), U(-.03, .03), U(.045, .085)))], [.010, .003], [i * U(.85, 1.1) for i in c], side, .6)
    G.make()
    # sluice: two posts, a lifted board, water spilling through; low corner pegs; a team pennant
    paddy(CX - .09, CX + .07, SY - .08, SY + .08, .055, lambda x, y: True)
    for y in (SY - .11, SY + .11): log((CX, y, 0), (CX, y, .27), .026, .023, tone=3)
    log((CX, SY - .15, .235), (CX, SY + .15, .235), .017, cut=False); box(.025, .19, .10, (CX, SY, .155), wood('y', 1)); rod((CX, SY, .19), (CX, SY, .29), .012, wood())
    for y in (SY - .06, SY, SY + .06): rod((CX - .03, y, .075), (CX - .12, y + .01, .04), .012, mat('#cfe8ea', .4), r2=.007)
    for x, y in ((-E, -E), (-E, E), (E, E), (E, -E)): log((x, y, 0), (x, y, .22), .030, .026, tone=1)
    x0, y0 = mx(-E), -E - .01; log((x0, y0, 0), (x0, y0, .35), .017, cut=False); n = 14; v, c = [], []
    for i in range(n + 1):
        for e in (1, 0, -1): c.append(folds(i * 1.05 - e * .5)); v.append((x0 + (.42 - .07 * (e == 0)) * i / n, y0 - .03 + .008 * math.sin(i), .245 + e * .098 - .02 * i / n))
    mesh(v, [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(n) for k in (0, 1)], mat('#ffffff', .8, vcol=True), cols=c)


if __name__ == '__main__': run({'stable': dict(fn=stable, size=3, up=200), 'elephantpen': dict(fn=elephantpen, size=4, up=240, colours=72), 'farm': dict(fn=farm, size=3)})
