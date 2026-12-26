"""The camps of armies beside the striped tent of pratap.py, and the stepped tanks (kund) of forts. See kit.py for how to run.

Buildings of three tiles, looks of `camp` (js/sprites.js, looks):
camp2: long low tent of the soldiers; camp3: round tent with a scalloped rim; camp4: the long tent lying the other way.
camp_a6, camp2_a6, camp3_a6: the plain shapes for battles before 1200: a shelter of mats on bent hoops, a cone of cloth on one pole, the shelter the other way.
camp_a7: the red audience tent of a commander, Mughal and Deccan, 16th to 18th century.
Small sights of one tile (decor): campfire, campspears, campbales.
Tanks (decor, flat, they lie in the ground): kund_<sand|basalt> 3 x 3 tiles, kundx_<..> 4 along x by 2, kundy_<..> 2 by 4 along y.
The shapes are ours, after what paintings of Akbar's and later camps have in common; for the time before 1200 no tent survives, those two are plain guesses.
No people, no flames (the game adds them), no signs of any faith."""
from kit import *
import bpy
from mathutils import noise as N3
from horse import Kit, CLOTH, METAL
PI2 = 2 * math.pi; R = math.radians
C = lambda h: Vector(lin(h)); TEAMC = C('#ff00ff')
CANVAS, LINEN, MATT, DARK, RED, GOLD, BLUE, CREAM = C('#957f5c'), C('#a29377'), C('#80663c'), C('#22150f'), C('#74201a'), C('#a87a30'), C('#1e3357'), C('#b9a883')
WOOD = lambda: mat('#74502f', .85, noise=.3, scale=14); ROPE = lambda: mat('#cdb27a', .95, noise=.2, scale=40); IRON = lambda: mat('#4a4648', .5, .5, noise=.15, scale=12)
CLAY = lambda k=0: mat(('#a8562f', '#8f4526', '#b9683c')[k % 3], .8, noise=.2, scale=14); GILT = lambda: mat('#e0ab3e', .4, .4)
fbm = lambda x, y, z=0.: N3.noise(Vector((x, y, z))) + .5 * N3.noise(Vector((x * 2.3, y * 2.3, z + 9)))
soft = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., x)))


def sheet(f, c, nu, nv, parent=None, closed=False, look=CLOTH):
    """Cloth over (u, v) in 0..1: f gives the place, c the colour."""
    K = Kit(); us = [k / nu for k in range(nu if closed else nu + 1)]
    K.rows([[Vector(f(u, j / nv)) for u in us] for j in range(nv + 1)], [[c(u, j / nv) for u in us] for j in range(nv + 1)], closed=closed); return K.make(look, parent)


def worn(base, x, z, low=0., seed=0.):
    """Weathered cloth: faded and stained in clouds, muddy near the ground (low: 0 clean, 1 at the hem)."""
    k = 1 + .42 * fbm(x * 2.1, z * 2.6, seed) + .16 * fbm(x * 9, z * 9, seed + 4); return base * max(.45, k) * (1 - .45 * low) + C('#5a3d22') * (.35 * low)


def peg(a, b): rod(a, b, .008, ROPE(), r2=.008, seg=5); d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized() * .03; rod((b[0] - d.x, b[1] - d.y, 0), (b[0] + d.x, b[1] + d.y, .10), .018, WOOD(), r2=.013, seg=6)


def hearth(x, y, pots=True):
    """Stones, charred wood and two pots on a bar. The game sets the flame on it."""
    for k in range(10): a = PI2 * k / 10 + rnd.uniform(-.1, .1); ball(rnd.uniform(.045, .062), mat(('#8d8172', '#a09482', '#766b5e')[k % 3], .95, noise=.2), None, (x + .19 * math.cos(a), y + .19 * math.sin(a), .025), (1.1, .9, .75), seg=9)
    ball(.17, mat('#2a211d', 1, noise=.5, scale=20), None, (x, y, .0), (1, 1, .16), seg=14)
    for k in range(6): a = PI2 * k / 6 + .3; rod((x + .20 * math.cos(a), y + .20 * math.sin(a), .02), (x + .02 * math.cos(a), y + .02 * math.sin(a), .085), .021, mat(('#2c1e17', '#4a3222')[k % 2], .95), r2=.015, seg=7)
    for k in range(5): a = k * 1.3; ball(.017, mat('#d8561c', .6), None, (x + .05 * math.cos(a), y + .05 * math.sin(a), .05), seg=6)
    if pots:
        for e in (-1, 1): p = Vector((x + e * .34, y, 0)); rod(p, p + Vector((0, 0, .50)), .018, WOOD(), r2=.015, seg=7); [rod(p + Vector((0, 0, .46)), p + Vector((0, q * .05, .56)), .012, WOOD(), r2=.009, seg=6) for q in (-1, 1)]
        rod((x - .40, y, .51), (x + .40, y, .50), .014, WOOD(), seg=7)
        for dx, s, m in ((-.13, .92, IRON()), (.14, .72, mat('#a0662e', .4, .5, noise=.15))): loft([(0, .04 * s, .04 * s), (.035 * s, .10 * s, .10 * s), (.10 * s, .118 * s, .118 * s), (.155 * s, .082 * s, .082 * s), (.175 * s, .10 * s, .10 * s)], m, None, (x + dx, y, .19), seg=16, sub=3); tube([(x + dx + .09 * s * math.cos(g), y, .19 + .165 * s + .13 * s * math.sin(g)) for g in (math.pi * i / 8 for i in range(9))], .006, IRON(), seg=5); rod((x + dx, y, .19 + .29 * s), (x + dx, y, .51), .006, IRON(), seg=5)


def jar(x, y, s, k=0, lid=False):
    loft([(0, .055 * s, .055 * s), (.07 * s, .125 * s, .125 * s), (.16 * s, .128 * s, .128 * s), (.23 * s, .06 * s, .06 * s), (.265 * s, .08 * s, .08 * s)], CLAY(k), None, (x, y, 0), seg=18, sub=3)
    if lid: ball(.085 * s, mat('#ff00ff', .85), None, (x, y, .262 * s), (1, 1, .35), seg=12); tube([(x + .072 * s * math.cos(g), y + .072 * s * math.sin(g), .235 * s) for g in (PI2 * i / 14 for i in range(14))], .009, ROPE(), closed=True, seg=5)
    else: ball(.06 * s, mat('#1d2a2c', .3), None, (x, y, .255 * s), (1, 1, .15), seg=10)


def bale(x, y, z, a, w=.36, col='#8f7648', edge=False):
    """A corded bale of cloth or fodder."""
    j = joint(None, (x, y, z)); j.rotation_euler = (0, 0, R(a)); loft([(0, w * .46, .115), (.03, w * .52, .14), (.15, w * .52, .14), (.20, w * .44, .11)], mat(col, .95, noise=.25, scale=13, bump=.2), j, sq=4.5, seg=24, sub=3)
    for u in (-.30, .30): tube([(u * w, .150 * math.cos(g) * (1 if abs(math.sin(g)) < .8 else .95), .10 + .124 * math.sin(g)) for g in (PI2 * i / 16 for i in range(16))], .011, ROPE() if not edge else mat('#ff00ff', .8), j, closed=True, seg=5)


def sack(x, y, z, a, k=0):
    j = joint(None, (x, y, z)); j.rotation_euler = (0, 0, R(a)); m = mat(('#9c7f52', '#8c6e44', '#a68b62')[k % 3], .95, noise=.2, scale=11); loft([(0, .14, .09), (.05, .19, .13), (.11, .19, .13), (.17, .12, .08)], m, j, sq=2.8, seg=16, sub=3); ball(.04, m, j, (.19, 0, .09), (1, .8, .8), seg=8)


def spears(x, y, a=0, n=7, shields=3):
    """Spears leaning on a rail between two forked posts, shields before them, a bow and a quiver."""
    j = joint(None, (x, y, 0)); j.rotation_euler = (0, 0, R(a)); L = .52
    for e in (-1, 1): rod((e * L, 0, 0), (e * L, 0, .58), .024, WOOD(), j, r2=.019, seg=7); rod((e * L, .16, 0), (e * L, 0, .40), .015, WOOD(), j, seg=6)
    rod((-L - .06, 0, .54), (L + .06, 0, .54), .019, WOOD(), j, seg=7); G = Kit(); T = Kit()
    for k in range(n):
        u = -L + .10 + (2 * L - .20) * k / (n - 1); h = 1.16 + .07 * math.sin(k * 2.3); t = u + .03 * math.sin(k * 1.7); m = mat(('#8f6540', '#7a5230', '#a27548')[k % 3], .8); a_, b_ = Vector((u, -.13, 0)), Vector((t, .10, h)); rod(a_, b_, .0125, m, j, r2=.011, seg=6); d = (b_ - a_).normalized()
        G.lathe(b_, d, [(-.02, .016, GOLD), (.02, .018, C('#aab4b8')), (.055, .032, C('#c6d0d4')), (.16, .001, C('#e4ecee'))], 6)
        if k % 3 == 1: T.tassel(b_ - d * .01, .10, .022, TEAMC, down=(0, 0, -1))
    for k in range(shields):
        u = (k - (shields - 1) / 2) * .36; r = (.165, .145, .16)[k % 3]; o = Vector((.12 * (k - 1), -1, .42)).normalized(); p = Vector((u, -.19, r * .95)); f = (C('#4a2a1a'), C('#5e3722'), C('#38241c'))[k % 3]
        T.lathe(p, o, [(-.01, r, f), (.006, r, TEAMC), (.018, r * .86, TEAMC), (.022, r * .83, f), (.045, r * .45, f * 1.2), (.052, .0005, f * 1.2)], 26); q = o.to_track_quat('Z', 'Y').to_matrix(); [G.ball(p + q @ Vector((r * .42 * math.cos(g), r * .42 * math.sin(g), .052)), .017, GOLD, 7) for g in (PI2 * i / 4 + .78 for i in range(4))]
    G.make(METAL, j); T.make(CLOTH, j)


def flap(p, m=9): return p


# ------------------------------------------------------------------ the long low tent
def longtent(cx=0., cy=.42, seed=0., doors=(-.52, .50)):
    """Ridge with rounded ends, low walls, one opening propped up on sticks for every mess of men."""
    L, Y, H, T, o = .86, .56, .25, .98, .10; J = joint(None, (cx, cy, 0)); per = 4 * L + PI2 * Y
    def ring(s, r):      # the outline, a rectangle with round ends; s: way along it, from the middle of the near side towards +X
        s = s % per
        if s < L: return s, -r, 0., -1.
        s -= L
        if s < math.pi * Y: a = -math.pi / 2 + s / Y; return L + r * math.cos(a), r * math.sin(a), math.cos(a), math.sin(a)
        s -= math.pi * Y
        if s < 2 * L: return L - s, r, 0., 1.
        s -= 2 * L
        if s < math.pi * Y: a = math.pi / 2 + s / Y; return -L + r * math.cos(a), r * math.sin(a), math.cos(a), math.sin(a)
        s -= math.pi * Y; return -L + s, -r, 0., -1.
    def door(s):
        x, y, nx, ny = ring(s, Y); return max((soft((.25 - abs(x - d)) / .10) for d in doors), default=0) if ny < -.99 else 0.
    def roof(u, v):
        s = u * per; x, y, nx, ny = ring(s, (Y + o) * v); rx = max(-L, min(L, x)); g = door(s); sag = .075 * math.sin(math.pi * v) + .055 * math.sin(math.pi * min(1, abs(rx) / L)) ** 2 * (1 - v)
        z = T - (T - H) * v ** .92 - sag + .018 * fbm(x * 3, y * 3, seed) * v; w = soft((v - .55) / .45) * g; return x, y - w * .30, z + w * .17 - .010 * abs(math.sin(s * 7)) * v
    def rc(u, v):
        s = u * per; c = worn(CANVAS, s * 1.1, v, .10 * v, seed); q = (s / .235) % 1
        if v > .945: return TEAMC * .95
        if v < .035: return C('#8a7048')
        if q < .055 or .955 < v: c = c * .62      # seams between the widths of cloth
        for a, b, w, h, k in ((.16, .45, .15, .16, .72), (1.02, .62, .13, .13, 1.22), (-.62 % per, .33, .13, .15, 1.18), (2.0, .5, .17, .2, .8)):      # patches, sewn on
            if abs(s - a) < w / 2 and abs(v - b) < h / 2: c = (CANVAS * k if k < 1 else LINEN) * (.62 if abs(s - a) > w / 2 - .022 or abs(v - b) > h / 2 - .035 else 1)
        return c
    sheet(roof, rc, 300, 30, J, closed=True)
    def wall(u, v): s = u * per; x, y, nx, ny = ring(s, Y + .012 * math.sin(s * 23) - .02); return x, y, (H + .02 + .055 * door(s)) * (1 - v)
    def wc(u, v): s = u * per; g = door(s); return DARK * (1.0 + .5 * v) if g > .35 else worn(CANVAS, s, v * .3 + 7, .85 * v, seed) * (.72 if math.sin(s * 23) < -.5 else .95)
    sheet(wall, wc, 260, 6, J, closed=True)
    for d in doors:      # sticks, a mat on the ground, a roll of bedding
        for e in (-1, 1): rod((cx + d + e * .20, cy - Y - .39, 0), (cx + d + e * .20, cy - Y - .36, H + .16), .016, WOOD(), r2=.013, seg=7)
        sheet(lambda u, v, d=d: (cx + d - .21 + .42 * u, cy - Y - .26 + .34 * v, .012 + .006 * math.sin(u * 40)), lambda u, v: MATT * (.75 if (int(u * 14) + int(v * 10)) % 2 else 1.1) if .06 < u < .94 else C('#8a3a24'), 28, 20)
        rod((cx + d - .13, cy - Y - .02, .07), (cx + d + .13, cy - Y - .02, .07), .055, mat('#8a4a30' if d < 0 else '#4c5a66', .95, noise=.3, scale=16), seg=12)
    for x in (-L, 0, L): rod((cx + x, cy, T - .12), (cx + x, cy, T + (.12 if x else .04)), .020, WOOD(), J if 0 else None, r2=.016, seg=8)
    for x, a in ((-L - .30, 180 - 38), (-L - .2, 180 + 38), (L + .25, -35), (L + .28, 38), (0, -90)): p = Vector((cx + max(-L, min(L, x)) + (Y + o) * math.cos(R(a)), cy + (Y + o) * math.sin(R(a)), H + .0)); q = Vector((math.cos(R(a)), math.sin(R(a)), 0)) * .26; peg(p, (p.x + q.x, p.y + q.y, 0))
    return J


def camp2(other=False):
    longtent(-.10, .42, 3. if other else 0., (-.45, .52) if not other else (-.62, .30)); hearth(.62, -.95)
    if not other: jar(-1.05, -.72, 1.0); jar(-.84, -.88, .8, 1); bale(-.30, -1.0, 0, 12); bale(-.06, -.86, 0, -20, .32, '#7f6742'); bale(-.20, -.93, .20, 60, .32, '#9a8256', True)
    else:
        for x in (-1.15, -.25): rod((x, -.98, 0), (x, -.98, .62), .018, WOOD(), r2=.014, seg=7)      # cloth hung out to dry
        P = lambda t: (-1.15 + .90 * t, -.98, .60 - .05 * math.sin(math.pi * t)); tube([P(k / 10) for k in range(11)], .007, ROPE(), seg=5)
        for a, b, h, c in ((.10, .42, .34, C('#a8492c')), (.50, .90, .40, LINEN)): sheet(lambda u, v: (P(a + (b - a) * u)[0], -.985 + .014 * math.sin(u * 19) * v, P(a + (b - a) * u)[2] - h * v), lambda u, v: TEAMC if v > .84 else worn(c, u * 2, v * 2, .1 * v, 5) * (.8 if math.sin(u * 19) < 0 else 1), 34, 12)
        sack(1.18, -.42, 0, 60); sack(1.05, -.22, 0, 20, 1); jar(.10, -.95, .85, 1)


# ------------------------------------------------------------------ the round tent
def camp3():
    cx, cy, r, H, T = -.12, .30, .76, .62, 1.62; n = 18; J = joint(None, (cx, cy, 0)); D = R(-62); mid = lambda a: abs((a - D + math.pi) % PI2 - math.pi)      # where the door is
    wall = lambda u, v: (lambda a, q: ((q) * math.cos(a), q * math.sin(a), (H + .02) * (1 - v)))(PI2 * u, r + .016 * math.sin(PI2 * u * 34) + .05 * v)
    def wc(u, v):
        a = PI2 * u; m = mid(a)
        if m < .10 + .20 * v ** .7: return DARK * (1 + v)
        if v > .92 or m < .17 + .22 * v ** .7: return TEAMC if m < .17 + .22 * v ** .7 else C('#6a4c2c')
        c = worn(LINEN, a * 1.2, v + 3, .7 * v ** 2, 2); return (C('#8a3524') if .16 < v < .24 else c) * (.78 if math.sin(a * 34) < -.4 else 1)
    sheet(wall, wc, 340, 16, J, closed=True); E = r + .15
    def roof(u, v): a = PI2 * u; q = .03 + (E - .03) * v; k = abs(math.sin(a * n / 2)); return q * math.cos(a), q * math.sin(a), T - (T - H) * v ** .74 - .03 * (1 - k) * v * (1 - v) * 2 + .012 * fbm(math.cos(a) * 3, math.sin(a) * 3, v * 3)
    def rc(u, v):
        a = PI2 * u; seam = abs(math.sin(a * n / 2)) < .07
        if v < .10: return TEAMC if v > .03 else GOLD
        if v > .95: return GOLD
        if .80 < v < .90: return C('#8a3524') if abs(((a * n / PI2 * 2) % 1) - .5) < 1.2 * abs(v - .85) / .1 else LINEN * 1.05      # a row of printed lozenges
        c = worn(LINEN, math.cos(a) * 2 * v, math.sin(a) * 2 * v, .06, 1); return c * .58 if seam else c
    sheet(roof, rc, 360, 40, J, closed=True)
    val = lambda u, v: (lambda a: ((E + .012 * math.sin(a * n) + .02 * v) * math.cos(a), (E + .012 * math.sin(a * n) + .02 * v) * math.sin(a), H - v * (.07 + .13 * abs(math.sin(a * n / 2)) ** .55)))(PI2 * u)      # the scalloped rim
    sheet(val, lambda u, v: GOLD if v > .84 or v < .06 else TEAMC, 360, 10, J, closed=True)
    rod((cx, cy, T - .05), (cx, cy, T + .22), .020, WOOD(), r2=.014, seg=8); ball(.045, GILT(), None, (cx, cy, T + .05), (1, 1, .8), seg=12); ball(.030, GILT(), None, (cx, cy, T + .22), seg=10)
    for k in range(n // 2):
        a = PI2 * k / (n // 2) + .2
        if mid(a) > .3: peg((cx + E * math.cos(a), cy + E * math.sin(a), H - .02), (cx + (E + .30) * math.cos(a), cy + (E + .30) * math.sin(a), 0))
    sheet(lambda u, v: (cx + math.cos(D) * (r - .02 + .50 * v) - math.sin(D) * (u - .5) * .42, cy + math.sin(D) * (r - .02 + .50 * v) + math.cos(D) * (u - .5) * .42, .014), lambda u, v: CREAM * .8 if min(u, 1 - u, v, 1 - v) < .07 else (C('#7a2a20') if (int(u * 8) + int(v * 9)) % 2 else BLUE), 32, 32)
    spears(-1.02, -.80, 0, 6, 2); hearth(1.06, -.62, False); jar(1.02, .10, 1.05, 0, True); jar(1.22, -.08, .85, 1); bale(.22, -1.16, 0, -12, .36)


# ------------------------------------------------------------------ before 1200: mats on hoops, and a cone of cloth
def hoops(cx=-.05, cy=.42, seed=0.):
    X, Y, H = 1.10, .60, .92; J = joint(None, (cx, cy, 0)); n = 8; arch = lambda a, k=1.: (Y * k * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), H * k * math.sin(a) ** .85 if math.sin(a) > 0 else 0)
    for i, x in enumerate(np.linspace(-X - .06, X + .06, n + 1)): tube([(cx + x, cy + p[0], p[1]) for p in (arch(math.pi * k / 18, 1.02 if i in (0, n) else .97) for k in range(19))], .020, mat('#a5853f', .8, noise=.3, scale=18), seg=7)
    for k in range(4):      # four mats, each over the edge of the next
        x0, x1 = -X + 2 * X * k / 4 - .05, -X + 2 * X * (k + 1) / 4 + .05
        def f(u, v): p = arch(math.pi * v, 1.0 + .022 * (k % 2) + .010 * fbm(u * 3 + k, v * 6, seed)); return x0 + (x1 - x0) * u, p[0], p[1] - .02 * math.sin(math.pi * u) * math.sin(math.pi * v)
        def c(u, v): i, j = int(u * 15), int(v * 44); e = u < .04 or u > .96; return worn(MATT * (1.14 if (i + 2 * j) % 4 < 2 else .80) * (.86 + .28 * rnd.random()) if not e else C('#6e5228'), u * 2 + k * 3, v * 4, .8 * soft(1 - min(v, 1 - v) * 6), seed)
        sheet(f, c, 60, 176, J)
    def g(u, v): p = arch(math.pi * (.10 + .66 * v), 1.034 + .008 * math.sin(u * 30) + .015 * fbm(u * 3, v * 5)); return -.62 + .86 * u, p[0], p[1] + .004      # a cloth thrown over against the rain
    sheet(g, lambda u, v: TEAMC if min(u, 1 - u) < .055 or v < .05 or v > .95 else worn(CANVAS, u * 2, v * 3, .1, 8) * (.65 if u * 4 % 1 < .06 else 1), 60, 60, J)
    for v in (.25, .5, .75):      # poles tied along it
        p = arch(math.pi * v, 1.07); rod((cx - X - .1, cy + p[0], p[1]), (cx + X + .1, cy + p[0], p[1] + .01), .014, mat('#8d6d34', .85), seg=7)
    for e in (-1, 1): K = Kit(); m = [Vector((e * (X - .10), arch(math.pi * k / 16, .95)[0], arch(math.pi * k / 16, .95)[1])) for k in range(17)]; K.rows([m, [Vector((e * (X - .10), q.y, 0)) for q in m]], [[DARK] * 17] * 2, closed=False); K.make(CLOTH, J)
    K = sheet(lambda u, v: (X + .05 + .014 * math.sin(u * 34), -.52 + .34 * u * (1 - .25 * v), .80 * math.sin(math.pi * (.13 + .30 * u)) * (1 - v)), lambda u, v: TEAMC if u > .86 else worn(CANVAS, u, v, .6 * v, 3) * (.72 if math.sin(u * 34) < -.2 else 1), 44, 16, J)      # a curtain drawn aside
    sheet(lambda u, v: (cx + X + .02 + .40 * u, cy - .22 + .46 * v, .013), lambda u, v: MATT * (.7 if (int(u * 12) + int(v * 12)) % 2 else 1.15), 30, 30)


def camp_a6(other=False):
    hoops(-.12, .45, 5. if other else 0.); hearth(.35, -.80, not other)
    if other: spears(-.75, -.72, 0, 6, 2); jar(1.10, -.62, 1.); sack(1.0, -.90, 0, 30)
    else: jar(-1.05, -.55, 1.05); jar(-.80, -.70, .85, 1); jar(-1.06, -.84, .72, 2); sack(-.38, -.62, 0, 15); sack(-.36, -.62, .15, 75, 1); sack(-.15, -.45, 0, -20, 2)


def camp2_a6():
    cx, cy, r, T = -.10, .32, .98, 1.55; J = joint(None, (cx, cy, 0)); D = R(-60); mid = lambda a: (a - D + math.pi) % PI2 - math.pi; n = 12
    def f(u, v):
        a = PI2 * u; q = .02 + (r + .035 * math.cos(a * n)) * v ** 1.12; return q * math.cos(a), q * math.sin(a), T * (1 - v) + .0
    def c(u, v):
        a = PI2 * u; m = mid(a); w = .34 * soft((v - .34) / .66)
        if abs(m) < w: return DARK * (1 + .4 * v)
        if abs(m) < w + .035 / max(v, .3) and v > .34: return TEAMC
        if v > .955: return TEAMC * .9
        if v < .05: return C('#7a5a34')
        s = worn(CANVAS * 1.02, math.cos(a) * 2.2 * v, math.sin(a) * 2.2 * v, .8 * soft((v - .75) / .25), 6); return s * (.6 if abs(math.sin(a * n / 2)) < .05 or abs(v - .52) < .008 else 1)
    sheet(f, c, 380, 44, J, closed=True)
    for e in (-1, 1):      # the two edges of the door turned back
        a0 = D + e * .36; sheet(lambda u, v: ((.35 + .66 * v) * math.cos(a0 + e * .24 * u * v) * (1.012 + .02 * math.sin(u * math.pi)), (.35 + .66 * v) * math.sin(a0 + e * .24 * u * v) * (1.012 + .02 * math.sin(u * math.pi)), (T * (1 - (.35 + .63 * v) ** .9)) + .012), lambda u, v: TEAMC if u > .86 else worn(CANVAS * .88, u, v * 2, .5 * v, 4), 12, 20, J)
    rod((cx, cy, T - .15), (cx + .02, cy, T + .24), .022, WOOD(), r2=.016, seg=8); tube([(cx + .035 * math.cos(g), cy + .035 * math.sin(g), T - .02 + .012 * k_) for k_, g in enumerate(PI2 * i / 8 for i in range(24)) if k_ < 9], .010, ROPE(), seg=5)
    for k in range(10):
        a = PI2 * k / 10
        if abs(mid(a)) > .45: p = .70; peg((cx + r * p * math.cos(a) * 1.0, cy + r * p * math.sin(a), T * (1 - p ** (1 / 1.12)) + .01), (cx + (r + .30) * math.cos(a), cy + (r + .30) * math.sin(a), 0))
    hearth(1.0, -.78); jar(-1.0, -.62, 1.); jar(-1.18, -.44, .8, 1); bale(-.42, -1.02, 0, 8, .36, '#836b40'); sack(1.22, .02, 0, 80)


# ------------------------------------------------------------------ the red audience tent
def arches(u, v, n, base=RED):
    """Painted cloth of a screen wall: a row of pointed arches with a flowering plant in each."""
    q = (u * n) % 1 - .5; top = .80 - .55 * abs(q) ** 1.35 * 2.0
    if v > .93 or v < .05: return GOLD
    if .86 < v < .93: return CREAM if (u * n * 6) % 1 < .5 else BLUE
    if abs(q) > .44: return GOLD * .9
    if v < top and v > top - .055: return GOLD
    if v < top:
        s = v / .62; leaf = abs(abs(q) - .16 * math.sin(max(0, s) * 9) ** 2 * (1 - s)) < .035 and .12 < v < .55
        if leaf or (abs(q) < .012 and .08 < v < .60): return C('#4f6a34') * 1.1
        if (q * q + (v - .60) ** 2 * .35) < .0042: return CREAM
        return base * .62
    return base


def carpet(u, v, w, h):
    x, y = (u - .5) * w, (v - .5) * h; e = min(w / 2 - abs(x), h / 2 - abs(y))
    if e < .022: return CREAM * .9
    if e < .045: return BLUE
    if e < .13: s = x if h / 2 - abs(y) < w / 2 - abs(x) else y; return GOLD if ((s / .085) % 1 - .5) ** 2 + ((e - .088) / .085) ** 2 < .05 else C('#4f1716')
    if e < .15: return CREAM
    k = abs(x) / .30 + abs(y) / .22
    if k < 1: return CREAM if .78 < k < .9 else (GOLD if k < .3 else BLUE)
    a, b = (x / .16 + y / .16) % 1, (x / .16 - y / .16) % 1; return GOLD * .9 if (a - .5) ** 2 + (b - .5) ** 2 < .03 else C('#6a1e1a') * (1 + .25 * fbm(x * 9, y * 9))


def camp_a7():
    cx, cy, X, Y, H, T = -.12, .55, 1.10, .66, .84, 1.62; J = joint(None, (cx, cy, 0)); o = .13; per = 4 * (X + Y)
    def edge(u, dx, dy):      # round a rectangle, starting at (-X, -Y) along the near side
        s = u * per
        if s < 2 * X: return -dx + 2 * dx * s / (2 * X), -dy, s
        s -= 2 * X
        if s < 2 * Y: return dx, -dy + 2 * dy * s / (2 * Y), s
        s -= 2 * Y
        if s < 2 * X: return dx - 2 * dx * s / (2 * X), dy, s
        s -= 2 * X; return -dx, dy - 2 * dy * s / (2 * Y), s
    rl = .52      # half the ridge
    def roof(u, v): x, y, _ = edge(u, X + o, Y + o); a, b = max(-rl, min(rl, x)) if v < 1 else x, 0; a = x / (X + o) * rl; return a + (x - a) * v, y * v, T - (T - H) * v ** .72 + .010 * fbm(x * 3 * v, y * 3 * v)
    def rc(u, v):
        x, y, s = edge(u, X, Y); side = s / (2 * X) if abs(abs(y) - Y) < 1e-6 else s / (2 * Y); n = 8 if abs(abs(y) - Y) < 1e-6 else 5; q = (side * n) % 1 - .5
        if v < .05 or v > .955 or min(side, 1 - side) < .016: return GOLD
        if .885 < v < .955: return TEAMC
        if .865 < v < .885: return CREAM
        if .70 < v < .865: return (lambda d: GOLD if d < .010 or .045 < d < .075 or (abs(abs(q) - .5) < .06 and abs(v - .782) < .022) else worn(RED, side * 6, v * 3, 0, 5) * .55)((q * 1.3) ** 2 + ((v - .782) / .13) ** 2 * .5)      # a border of rosettes
        if .68 < v < .70: return GOLD
        k = abs(q); c = worn(RED, side * 5, v * 3, 0, 3)
        if abs(k - .5) < .035: return GOLD * .85      # braid on the seams
        t = (.62 - v) / .30; wide = .17 * math.sin(math.pi * max(0, min(1, t)) ** .62) ** .8 if 0 < t < 1 else 0      # a cypress on every width, its stem and a small star between
        if wide > k: return GOLD if k > wide - .035 or k < .018 else (C('#7d3a22') if (int(v * 90) + int(q * 40)) % 3 else GOLD * .8)
        if k < .02 and .62 <= v < .66: return GOLD
        return GOLD * .9 if (k - .27) ** 2 * 9 + ((v - .56) / .10) ** 2 < .035 else c * (.86 if int(v * 60) % 6 == 0 else 1)
    sheet(roof, rc, 520, 60, J, closed=True)
    def val(n, dx, dy, z, d): return lambda u, v: (lambda e: (e[0] * (1 + .008 * v), e[1] * (1 + .008 * v), z - v * d * (.45 + .55 * abs(math.sin(u * per * n)) ** .6)))(edge(u, dx, dy))
    sheet(val(10, X + o, Y + o, H, .17), lambda u, v: GOLD if v > .80 or v < .08 else TEAMC, 560, 10, J, closed=True)
    # the walls: painted screens, the near side open in the middle
    def wall(a, b, n): L = (Vector(b) - Vector(a)); sheet(lambda u, v: (a[0] + L.x * u, a[1] + L.y * u, .02 + (H - .02) * v), lambda u, v: arches(u, v, n), int(46 * n), 60, J)
    wall((X, -Y), (X, Y), 4); wall((-X, Y), (X, Y), 6); wall((-X, -Y), (-X, Y), 4); wall((-X, -Y), (-.66, -Y), 1); wall((.66, -Y), (X, -Y), 1)
    sheet(lambda u, v: (-.64 + 1.28 * u, -Y + .12, (H) * v), lambda u, v: DARK * (1.1 + 1.6 * (1 - v)), 8, 8, J)
    for e in (-1, 1):      # curtains gathered to the sides
        sheet(lambda u, v: (e * (.66 - (.34 * (1 - v) ** 1.5 * 1. if v < .55 else .34 * .05 + .34 * ((v - .55) / .45) ** 1.6) * (1 - u) * 1.0 - .02), -Y - .01 - .02 * math.sin(u * 22), H * v), lambda u, v: GOLD if u < .10 or .50 < v < .55 else CREAM * (.8 if math.sin(u * 22) < 0 else 1.), 22, 26, J)
    # the awning on four gilded poles
    x1, y0, y1, za = .80, -Y + .02, -1.62, .98
    def aw(u, v): x = -x1 + 2 * x1 * u; return x, y0 + (y1 - y0) * v, H + .10 + (za - H - .10) * v - .10 * math.sin(math.pi * v) * (.6 + .4 * math.sin(math.pi * u)) - .03 * math.sin(math.pi * u) * v
    def ac(u, v):
        e = min(u, 1 - u) * 2 * x1, min(v, 1 - v) * (y0 - y1); m = min(e)
        if m < .030: return GOLD
        if m < .10: return TEAMC
        if m < .12: return CREAM
        x, y = (u - .5) * 2 * x1, (v - .5) * (y0 - y1); k = math.hypot(x, y); a = math.atan2(y, x)
        if k < .20 + .03 * abs(math.cos(a * 6)): return GOLD if k > .17 or k < .06 else (CREAM if math.cos(a * 12) > 0 else BLUE)
        p, q = (x / .20 + .5) % 1 - .5, (y / .20 + .5) % 1 - .5; return GOLD * .95 if p * p + q * q < .022 and k > .27 else worn(RED, u * 3, v * 3, 0, 6)
    sheet(aw, ac, 130, 80, J)
    for f, n, L in ((lambda u: aw(u, 1), 9, 2 * x1), (lambda u: aw(1, u), 5, y0 - y1), (lambda u: aw(0, u), 5, y0 - y1)): sheet(lambda u, v, f=f, n=n: (lambda p: (p[0], p[1] - .004, p[2] - v * (.06 + .10 * abs(math.sin(u * math.pi * n)) ** .6)))(f(u)), lambda u, v: GOLD if v > .78 else TEAMC, 20 * n, 8, J)
    for x in (-x1, x1): rod((cx + x, cy + y1, 0), (cx + x, cy + y1, za + .12), .024, GILT(), r2=.018, seg=10); ball(.042, GILT(), None, (cx + x, cy + y1, za + .12), seg=12); ball(.045, WOOD(), None, (cx + x, cy + y1, .02), (1, 1, .5), seg=10); peg((cx + x, cy + y1, za + .03), (cx + x * 1.32, cy + y1 + .02 - .16, 0))
    # carpet, a low seat with bolster and cushions, two standing lamps
    sheet(lambda u, v: (-.60 + 1.20 * u, -Y - 1.20 + 1.26 * v, .016), lambda u, v: carpet(u, v, 1.20, 1.26), 150, 150, J)
    box(.62, .34, .10, (cx, cy - Y - .02, .07), mat('#7a4a24', .6, noise=.2, scale=12)); box(.58, .30, .05, (cx, cy - Y - .02, .145), mat('#e0cfa8', .9, noise=.1)); rod((cx - .22, cy - Y + .09, .235), (cx + .22, cy - Y + .09, .235), .066, mat('#b0301e', .8, noise=.1), seg=16)
    for e in (-1, 1): ball(.066, GILT(), None, (cx + e * .22, cy - Y + .09, .235), (.35, 1, 1), seg=12)
    for x in (-rl, rl): rod((cx + x, cy, T - .06), (cx + x, cy, T + .10), .018, GILT(), seg=8); ball(.056, GILT(), None, (cx + x, cy, T + .06), (1, 1, .85), seg=14); ball(.034, GILT(), None, (cx + x, cy, T + .15), seg=12); rod((cx + x, cy, T + .16), (cx + x, cy, T + .27), .013, GILT(), r2=.001, seg=8)
    for a in ((X + o, -Y - o, 1, -.6), (X + o, Y + o, 1, .3), (-X - o, -Y - o, -.8, -.9)): d = Vector((a[2], a[3], 0)).normalized() * .30; peg((cx + a[0], cy + a[1], H - .02), (cx + a[0] + d.x, cy + a[1] + d.y, 0))
    hearth(1.20, -1.02, False); jar(1.24, -.55, .9, 2, True)


# ------------------------------------------------------------------ the small things
def campfire():
    hearth(0, 0); rod((-.34, -.42, .06), (.20, -.50, .06), .058, mat('#6e4b2c', .9, noise=.4, scale=9, bump=.4), r2=.050, seg=12); ball(.05, mat('#c69b62', .9), None, (.20, -.50, .06), (.2, 1, 1), seg=10)
    for k in range(7): rod((.40 + .02 * (k % 3), .16 + .055 * (k % 4), .03 + .05 * (k // 4)), (.62, .34 + .055 * (k % 4), .03 + .05 * (k // 4)), .024, mat(('#7a5232', '#8f6540', '#69452b')[k % 3], .9, noise=.3), seg=7)
    loft([(0, .10, .10), (.015, .135, .135), (.03, .14, .14)], mat('#b07a36', .4, .5), None, (-.46, .20, 0), seg=16, sub=2); ball(.10, mat('#e6dcc0', .9, noise=.3, scale=60), None, (-.46, .20, .03), (1, 1, .4), seg=12); jar(-.40, -.12, .62, 1)


def campspears(): spears(0, .05, 0, 8, 3)


def campbales():
    bale(-.22, .18, 0, 10, .40); bale(.20, .22, 0, -6, .38, '#7f6742'); bale(-.02, .20, .20, 25, .36, '#9a8256', True); sack(.38, -.14, 0, 70); jar(-.42, -.22, 1.05); jar(-.14, -.32, .9, 1, True); jar(.12, -.20, .78, 2); bpy.context.view_layer.update()


# ------------------------------------------------------------------ the stepped tank
STONES = dict(sand=(('#94795a', '#836a4e', '#a08666', '#75604a', '#8b745c', '#977d58', '#7c6a56'), '#5f6b36'), basalt=(('#56524d', '#4a4744', '#605b55', '#413f3d', '#59534b', '#655d51'), '#5c6a38'))
def kund(kind, A, B, n):
    """A sunk tank: n worn steps on every side, on the two far sides a broad stair that stands out into the water. The land has no hole, so only what is seen through the
    opening is built: every stone is cut along the lines of sight over the near edges."""
    cols, moss = STONES[kind]; q = 1.2247; run_, dr = .098, .072; V, F, K = [], [], []; dep = n * dr; mos = C(moss)
    def cut(P, f):
        out = []
        for i, a in enumerate(P):
            b = P[(i + 1) % len(P)]; fa, fb = f(a), f(b)
            if fa >= 0: out.append(a)
            if fa * fb < 0: t = fa / (fa - fb); out.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(3)))
        return out
    def put(P, col, k, wet=0.):
        for f in (lambda p: A - p[0] + q * p[2], lambda p: p[1] + B + q * p[2], lambda p: p[0] + A, lambda p: B - p[1]):
            P = cut(P, f)
            if len(P) < 3: return
        i = len(V); V.extend(P); F.append(tuple(range(i, i + len(P)))); c = C(col) * k; c = c * (1 - .45 * wet) + mos * (.28 * wet)
        K.extend([c * max(.5, 1 + .20 * fbm(p[0] * 5, p[1] * 5, p[2] * 5) - .30 * soft(fbm(p[0] * 1.7, p[1] * 1.7, 5) * 1.6)) for p in P])
    def slab(x0, y0, x1, y1, z0, z1, wet, lit=(1., .56, .74)):
        """One stone: its tread, and its fronts towards -Y and +X, with a rounded, chipped edge."""
        col = rnd.choice(cols); k = rnd.uniform(.80, 1.14); e = .016 if rnd.random() < .8 else .034; g = .0045; x0 += g; x1 -= g; y0 += g; y1 -= g
        ex, ey = (e if FX else 0), (e if FY else 0)
        put([(x0, y0 + ey, z1), (x1 - ex, y0 + ey, z1), (x1 - ex, y1, z1), (x0, y1, z1)], col, k * lit[0], wet)
        if FY: put([(x0, y0 + ey, z1), (x0, y0, z1 - e * .7), (x1, y0, z1 - e * .7), (x1 - ex, y0 + ey, z1)], col, k * 1.22, wet); put([(x0, y0, z1 - e * .7), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1 - e * .7)], col, k * lit[1], wet)
        if FX: put([(x1 - ex, y0 + ey, z1), (x1, y0, z1 - e * .7), (x1, y1, z1 - e * .7), (x1 - ex, y1, z1)], col, k * 1.18, wet); put([(x1, y0, z1 - e * .7), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1 - e * .7)], col, k * lit[2], wet)
    def courses(a, b):
        u = a
        while u < b - .01: w = rnd.uniform(.15, .30); w = b - u if b - u - w < .09 else w; yield u, u + w; u += w
    BED = -dep - .05; put([(-A, -B, BED), (A, -B, BED), (A, B, BED), (-A, B, BED)], '#1c2a26', 1)
    j0, j1, m1 = -dr - .03, -(n + 1) * dr - .03, n * run_; shade = '#2e261e' if kind == 'sand' else '#1f1e1c'      # earth behind the joints
    for P in ([(-A, -B, 0), (-A, -B, j0), (-A, B, j0), (-A, B, 0)], [(-A, B, 0), (-A, B, j0), (A, B, j0), (A, B, 0)], [(-A, -B, j0), (-A + m1, -B, j1), (-A + m1, B, j1), (-A, B, j0)], [(-A, B, j0), (-A, B - m1, j1), (A, B - m1, j1), (A, B, j0)]): put(P, shade, .8)
    for s in range(n - 1, -1, -1):
        z1, z0, e0, e1 = -(s + 1) * dr, -(s + 2) * dr - .02, s * run_, (s + 1) * run_; wet = soft((s - n + 3.2) / 2.2)
        FX, FY = True, False
        for a, b in courses(-B, B): slab(-A + e0, a, -A + e1 + rnd.uniform(-.008, .006), b, z0, z1 - rnd.uniform(0, .010), wet)      # far left side
        FX, FY = False, True
        for a, b in courses(-A, A): slab(a, B - e1 + rnd.uniform(-.006, .008), b, B - e0, z0, z1 - rnd.uniform(0, .010), wet)      # far right side
        FX, FY = False, False
        for a, b in courses(-B, B): slab(A - e1, a, A - e0, b, z0, z1, wet, (.62,) * 3)
        for a, b in courses(-A, A): slab(a, -B + e0, b, -B + e1, z0, z1, wet, (.62,) * 3)
    FX = FY = False      # the wall under the rim
    for a, b in courses(-B, B): put([(-A + .003, a + .004, -.0), (-A + .003, b - .004, -.0), (-A + .003, b - .004, -dr), (-A + .003, a + .004, -dr)], rnd.choice(cols), .74)
    for a, b in courses(-A, A): put([(a + .004, B - .003, 0), (a + .004, B - .003, -dr), (b - .004, B - .003, -dr), (b - .004, B - .003, 0)], rnd.choice(cols), .56)
    # the broad stair: a block that comes forward in the middle of a far side, with flights down both its flanks
    FX = FY = True; m = n - 1; w = .16
    def stair(side, at):
        for s in range(m):      # from the lowest upwards: every stage is shorter and stands on the last
            z1 = -(m - s) * dr + .0; h = w + (m - s) * run_ * .95; out = min(B, A) * .0 + (n - .4) * run_ * .92 + .10
            for a, b in courses(at - h, at + h): (slab(-A, a, -A + out, b, z1 - dr - .01, z1, soft((m - s - n + 3.2) / 2.2)) if side == 0 else slab(a, B - out, b, B, z1 - dr - .01, z1, soft((m - s - n + 3.2) / 2.2)))
    stair(1, -A + (2 * A) * .53) if A >= B else None
    if B >= A: stair(0, .06 if A == B else B * .05)
    mesh(V, F, mat('#ffffff', .92, noise=.38, scale=16, vcol=True), cols=K, smooth=False)
    # the water: deep green in the middle, lighter over the first drowned step, a few ripples and leaves
    zw = -dep + .030; nx, ny = 110, 110; x0, x1, y0, y1 = -A, A - q * -zw, -B + q * -zw, B; W, G, H = [], [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; e = min(x + A, B - y) - (n - 1) * run_; r = fbm(x * 2.2, y * 2.2, 3); W.append((x, y, zw)); c = C('#14342f').lerp(C('#48603f'), soft(1 - e / .22) * .8); rip = N3.noise(Vector((x * 2 + y * 9, y * 26 - x * 26, 1))); c = c * (1 + .22 * r) + (C('#86a89c') * .17 if rip > .50 else Vector((0, 0, 0)))
            if fbm(x * 3.1 + 7, y * 3.1, 8) > .34 and e < .6: c = C('#56682e') * (1 + .3 * N3.noise(Vector((x * 30, y * 30, 0))))      # duckweed by the edge
            H.append(c)
    G = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]; mesh(W, G, mat('#ffffff', .8, vcol=True), cols=H, smooth=False)
    # the rim: two rows of slabs, some sunk, some gone, grass in the joints and before them
    for side, L in ((0, A), (1, B), (2, A), (3, B)):
        for row, (d, t) in enumerate(((.105, .055), (.285, .030))):
            for a, b in courses(-L - (.20 if row == 0 else .36), L + (.20 if row == 0 else .36)):
                if row and rnd.random() < .16: continue
                c, w_ = (a + b) / 2, b - a - .010; p, s = {0: ((c, -B - d), (w_, .185)), 1: ((A + d, c), (.185, w_)), 2: ((c, B + d), (w_, .185)), 3: ((-A - d, c), (.185, w_))}[side]; h = t * rnd.uniform(.7, 1.15)
                box(s[0], s[1], h, (*p, h / 2), mat(rnd.choice(cols), .92, noise=.42, scale=11, bump=.6), None, (rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6), rnd.uniform(-1.5, 1.5)), .010)
    def tuft(x, y, z=0., k=9, h=.10):
        for _ in range(k): a = rnd.uniform(0, PI2); l = rnd.uniform(.5, 1) * h; p = Vector((x + rnd.uniform(-.04, .04), y + rnd.uniform(-.04, .04), z)); rod(p, p + Vector((math.cos(a) * l * .5, math.sin(a) * l * .5, l)), .0085, mat(rnd.choice(('#6d7c34', '#83903f', '#596a2c', '#a09a50')), .9), r2=.001, seg=4)
    for _ in range(int(9 * (A + B))):
        t = rnd.uniform(-1, 1); s = rnd.randrange(4); d = rnd.choice((.20, .385, .40)); x, y = ((t * A, -B - d), (A + d, t * B), (t * A, B + d), (-A - d, t * B))[s]; tuft(x, y, .01, rnd.randint(5, 11), rnd.uniform(.06, .12))
    if B >= .8:      # two jars and a coiled rope on the rim, left by those who fetch water
        for x, y, s, k in ((A + .13, -B * .45, .80, 0), (A + .17, -B * .45 + .22, .62, 1)): j0 = len(bpy.data.objects); loft([(0, .055 * s, .055 * s), (.07 * s, .125 * s, .125 * s), (.16 * s, .128 * s, .128 * s), (.23 * s, .06 * s, .06 * s), (.265 * s, .08 * s, .08 * s)], CLAY(k), None, (x, y, .05), seg=18, sub=3)


MIRROR = __import__('walls').mirrored
TENT = dict(size=3, side=130, up=150, colours=96); SMALL = dict(group='decor', size=1, side=110, up=90, colours=64); TANK = dict(group='decor', colours=80, up=40)
THINGS = dict(camp2=dict(TENT, fn=camp2), camp3=dict(TENT, fn=camp3), camp4=dict(TENT, seed=9, fn=MIRROR(lambda: camp2(True))), camp_a6=dict(TENT, fn=camp_a6), camp2_a6=dict(TENT, fn=camp2_a6), camp3_a6=dict(TENT, seed=9, fn=MIRROR(lambda: camp_a6(True))), camp_a7=dict(TENT, up=170, colours=110, fn=camp_a7),
              campfire=dict(SMALL, fn=campfire), campspears=dict(SMALL, fn=campspears), campbales=dict(SMALL, fn=campbales))
for k in STONES:
    THINGS['kund_' + k] = dict(TANK, size=3, side=70, up=70, fn=lambda k=k: kund(k, 1.14, 1.14, 6)); THINGS['kundx_' + k] = dict(TANK, size=4, side=30, up=60, seed=6, fn=lambda k=k: kund(k, 1.66, .70, 4)); THINGS['kundy_' + k] = dict(TANK, size=4, side=30, up=60, seed=7, fn=lambda k=k: kund(k, .70, 1.66, 4))
HEARTH = dict(camp2=(.62, -.95), camp3=(1.06, -.62), camp4=(.95, -.62), camp_a6=(.35, -.80), camp2_a6=(1.0, -.78), camp3_a6=(.80, -.35), camp_a7=(1.20, -1.02), campfire=(0, 0))      # where the flame belongs, in tiles; on the picture from the anchor: 64 (x + y), 32 (x - y)
if __name__ == '__main__': run(THINGS)
