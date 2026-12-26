"""Where kings meet and rivers are crossed. See kit.py for how to run. What is known and what is ours: docs/boats.md.

treatytent    5 tiles: the great white tent of the meeting of Samrat Chandragupta Maurya and King Seleucus, about 303 BCE; open in front (-Y), the near half of the open side shows the inside.
              Left the cloth of Seleucus: white and sea blue with a running wave, bronze lamp stands, a couch with turned legs, a mixing bowl.
              Right the cloth of Magadha: white and madder with rows of flowers, a low seat with bolsters, tall jars, a parasol. Between them one white cloth on the floor and two seats of the same height.
ferrylanding  3 tiles, for the bank: a landing of planks on stakes, a mat shelter, a rope post, jars and a net.
No tent of that time survives: the shape is ours. No sign of any faith, no emblem: only waves, stripes and flowers."""
from camp import *
from camp import sheet, worn, peg, carpet, jar, sack, bale
WHITE, SEA, SEAL, MADDER, SAF, BRONZE = C('#d9d2bf'), C('#1f5570'), C('#5f93a3'), C('#8a2f22'), C('#c98a2c'), C('#9a6b32')
BRZ = lambda: mat('#b07a36', .35, .5); PALE = lambda: mat('#c9a26a', .55, noise=.2, scale=14); PURE = lambda: mat('#e6decb', .9, noise=.12, scale=10)


def wave_band(s, t):
    """The running wave, s along the band, t across it (0..1)."""
    m = .50 + .20 * math.sin(PI2 * s / .34); return SEA if t < .10 or t > .92 or abs(t - m) < .13 else SEAL if t < m else WHITE


def flower_band(s, t):
    q = (s / .20) % 1 - .5; y = (t - .5) * .9; k = math.hypot(q, y); a = math.atan2(y, q); return SAF if t < .12 or t > .88 or k < .09 else WHITE if k < .24 + .10 * abs(math.cos(a * 3)) else MADDER


def treatytent():
    cx, cy, X, Y, H, T = -.05, .28, 2.05, 1.18, 1.72, 2.95; J = joint(None, (cx, cy, 0)); o = .16; tops = (-.98, .98); JN = None
    dye = lambda x, s, t: wave_band(s, t) if x < 0 else flower_band(s, t); half = lambda x: SEA if x < 0 else MADDER
    # two peaks with a hanging saddle between them
    def high(x, y):
        p = min(abs(x - q) for q in tops); fx = max(0., (abs(x) - .98) / (X + o - .98)) if abs(x) > .98 else 0; r = max(abs(y) / (Y + o), fx); r = (abs(y / (Y + o)) ** 3 + fx ** 3) ** (1 / 3); sad = .42 * (1 - (abs(x) / .98) ** 1.5) if abs(x) < .98 else 0
        return H + (T - sad - H) * max(0., 1 - r) ** 1.35
    def edge(u):
        A, B = X + o, Y + o; s = u * 4 * (A + B)
        for L, f in ((2 * A, lambda s: (-A + s, -B)), (2 * B, lambda s: (A, -B + s)), (2 * A, lambda s: (A - s, B)), (2 * B, lambda s: (-A, B - s))):
            if s <= L: return (*f(s), s)
            s -= L
        return -A, -B, 0
    def roof(u, v):
        x, y, _ = edge(u); a = max(-.98, min(.98, x)); X_, Y_ = a + (x - a) * v, y * v; z = high(X_, Y_); return X_, Y_, z - .030 * abs(math.sin(u * 4 * (X + Y + 2 * o) * math.pi / .82)) * math.sin(math.pi * v)
    def rc(u, v):
        x, y, s = edge(u); w = (1 - v) * 1.6; c = worn(WHITE, u * 14, v * 4, 0, 2) * (.50 + .07 * math.sin(u * 4 * (X + Y + 2 * o) * PI2 / .41 + 1.1)); q = (u * 4 * (X + Y + 2 * o) / .41) % 1
        if v > .985: return GOLD
        if .87 < v < .975: return dye(x, u * 4 * (X + Y + 2 * o), (v - .87) / .105)
        if .835 < v < .855: return half(x)
        if v < .05: return half(x if abs(x) < X else x) if v > .02 else GOLD
        return c * (.66 if q < .05 or q > .95 else 1.) * (1 - .10 * abs(q - .5))
    sheet(roof, rc, 900, 90, J, closed=True)
    def val(u, v): x, y, s = edge(u); return x * 1.004, y * 1.004, H - v * (.10 + .13 * abs(math.sin(s * math.pi / .27)) ** .6)
    sheet(val, lambda u, v: (lambda e: GOLD if v > .84 else half(e[0]) if v > .10 else GOLD)(edge(u)), 900, 10, J, closed=True)
    # the walls: back and left closed, white widths with a border; the right one drawn aside
    def width(a, b, n, side, drop=0., hem=True, lit=1.):
        L = Vector(b) - Vector(a); l = L.length; q = Vector((-L.y, L.x)).normalized()
        def f(u, v): w = .030 * math.sin(u * n * PI2) * (1 - .5 * v); return a[0] + L.x * u + q.x * w, a[1] + L.y * u + q.y * w, H * v
        def c(u, v):
            s = u * l; x = side if side else (a[0] + L.x * u)
            if v < .03 or v > .97: return GOLD * .9
            if .03 < v < .13: return half(x) * (.8 + .2 * math.sin(u * n * PI2))
            if .76 < v < .94: return dye(x, s, (v - .76) / .18) * lit
            if .15 < v < .17 or .73 < v < .75: return half(x)
            c_ = worn(WHITE, s * 1.3, v * 2, max(0, .3 - v) * 1.5, 7) * (.84 + .16 * math.sin(u * n * PI2)) * lit
            if x > 0 and .2 < v < .7: z = (v - .2) / .167; k = abs((s / .20) % 1 - .5); return MADDER if abs((z % 1) - .30 - .8 * k) < .10 else SAF if abs((z % 1) - .52 - .8 * k) < .045 else c_
            if x < 0 and .2 < v < .7: return SEAL * lit if (s / .34) % 1 < .16 else c_
            return c_
        sheet(f, c, int(l * 130), 70, J)
    width((-X, Y), (0, Y), 7, -1); width((0, Y), (X, Y), 7, 1); width((-X, -Y), (-X, Y), 8, -1); width((X, .42), (X, Y), 3, 1)
    for x0, sgn in ((-X, 1), (X, -1)):      # the front: cloth gathered at both posts
        sheet(lambda u, v: (x0 + sgn * u * (.12 + .40 * (max(0., (v - .42) / .58) ** 1.5 if v > .42 else (.42 - v) * .35)), -Y - .03 * math.sin(u * 30), H * v), lambda u, v: GOLD if .40 < v < .45 or u > .95 else (half(x0) if u > .82 else WHITE * (.78 + .22 * math.sin(u * 30))), 40, 40, J)
    sheet(lambda u, v: (X + .03 * math.sin(u * 26), -Y + u * (.10 + .34 * (max(0., (v - .42) / .58) ** 1.5 if v > .42 else (.42 - v) * .35)), H * v), lambda u, v: GOLD if .40 < v < .45 else (MADDER if u > .82 else WHITE * (.78 + .22 * math.sin(u * 26))), 40, 40, J)
    # posts, gilded; the two high masts
    P = [(-X, -Y), (X, -Y), (X, Y), (-X, Y), (-.72, -Y), (.72, -Y), (X, .42)]
    for x, y in P: rod((cx + x, cy + y, 0), (cx + x, cy + y, H + .02), .040, GILT(), r2=.032, seg=12); ball(.075, WOOD(), None, (cx + x, cy + y, .03), (1, 1, .55), seg=12); [ball(.056, GILT(), None, (cx + x, cy + y, z), (1, 1, .5), seg=12) for z in (.42, H - .22)]
    for i, x in enumerate(tops):
        rod((cx + x, cy, 0), (cx + x, cy, T + .30), .046, GILT(), r2=.022, seg=12); ball(.095, GILT(), None, (cx + x, cy, T + .10), (1, 1, .8), seg=16); ball(.055, GILT(), None, (cx + x, cy, T + .26), seg=12)
        K = Kit(); rows = [[Vector((x + .02 + .78 * u, .10 * math.sin(u * 7 + i) * u, T + .62 + v * .13 * (1 - .75 * u) - .16 * u * u + .03 * math.sin(u * 9 + i * 2))) for u in np.linspace(0, 1, 26)] for v in np.linspace(-1, 1, 7)]; K.rows(rows, [[TEAMC if abs(v) < .8 else GOLD for u in range(26)] for v in np.linspace(-1, 1, 7)], closed=False); K.make(CLOTH, J); rod((cx + x, cy, T + .28), (cx + x, cy, T + .80), .015, GILT(), seg=8)
    # ropes
    for a in ((-X - o, -Y - o, -.55, -.45), (X + o, -Y - o, .55, -.45), (X + o, Y + o, .6, .4), (-X - o, 0, -.7, 0), (X + o, 0, .7, 0)): rod((cx + a[0], cy + a[1], H), (cx + a[0] + a[2], cy + a[1] + a[3], .02), .012, ROPE(), seg=6); rod((cx + a[0] + a[2] * .96, cy + a[1] + a[3] * .96, 0), (cx + a[0] + a[2] * 1.04, cy + a[1] + a[3] * 1.04, .16), .026, WOOD(), seg=6)
    # the floor: dark woven mats, on it the two carpets and between them the white cloth
    sheet(lambda u, v: (-X - .05 + 2 * (X + .05) * u, -Y - .75 + (2 * Y + .82) * v, .014), lambda u, v: C('#7c6238') * (.8 if (int(u * 82) + int(v * 62)) % 2 else 1.) * (1 + .2 * fbm(u * 20, v * 16)), 240, 180, J)
    def rug(x0, x1, col, band, sea):
        w, h = x1 - x0, 2 * Y + .30
        def c(u, v):
            x, y = (u - .5) * w, (v - .5) * h; ex, ey = w / 2 - abs(x), h / 2 - abs(y); e = min(ex, ey); s = x if ey < ex else y
            if e < .03: return WHITE
            if e < .19: return band(s, (e - .03) / .16)
            if e < .22: return WHITE
            if sea: return SEAL if (abs(x) / .16 + abs(y) / .16) % 1 < .16 else col * (1 + .2 * fbm(x * 8, y * 8))
            p, q = (x / .2) % 1 - .5, (y / .2) % 1 - .5; return SAF if p * p + q * q < .03 else col * (1 + .2 * fbm(x * 8, y * 8))
        sheet(lambda u, v: (x0 + w * u, -Y - .42 + h * v, .022), c, 200, 260, J)
    rug(-1.86, -.34, SEA * .8, wave_band, True); rug(.34, 1.86, MADDER * .8, flower_band, False); sheet(lambda u, v: (-.30 + .60 * u, -Y - .72 + (2 * Y + .50) * v, .024), lambda u, v: GOLD if min(u, 1 - u) < .05 else WHITE * (1 + .1 * fbm(u * 9, v * 20)), 60, 160, J)
    # the seats, of the same height: a couch with turned legs; a low broad seat with bolsters
    y0 = cy + .10; x = cx - 1.08; seat = .36
    for a in (-.42, .42):
        for b in (-.22, .22): loft([(0, .035, .035), (.04, .05, .05), (.08, .028, .028), (.16, .055, .055), (.22, .03, .03), (.28, .05, .05), (seat - .02, .05, .05)], BRZ(), None, (x + a, y0 + b, .02), seg=12)
    box(1.0, .56, .07, (x, y0, seat), PALE(), jitter=.004); box(.94, .52, .09, (x, y0, seat + .08), mat('#2a617c', .9, noise=.15)); box(.95, .14, .095, (x, y0 - .10, seat + .082), PURE()); rod((x - .40, y0 - .20, seat + .20), (x - .40, y0 + .22, seat + .20), .085, PURE(), seg=16); tube([(x - .50, y0 + .26, seat), (x - .56, y0 + .27, seat + .20), (x - .50, y0 + .27, seat + .34), (x - .43, y0 + .27, seat + .30)], .026, BRZ()); box(.44, .26, .12, (x + .05, y0 - .48, .08), PALE())
    x = cx + 1.08; box(1.0, .60, .10, (x, y0, seat - .02), mat('#8a5427', .55, noise=.25, scale=12)); [loft([(0, .07, .07), (.05, .085, .085), (.12, .045, .045), (.20, .075, .075), (seat - .06, .065, .065)], GILT(), None, (x + a, y0 + b, .02), seg=12) for a in (-.42, .42) for b in (-.24, .24)]; box(.94, .54, .08, (x, y0, seat + .07), PURE()); box(.95, .15, .085, (x, y0 - .10, seat + .072), mat('#9a3324', .9))
    rod((x - .30, y0 + .22, seat + .22), (x + .30, y0 + .22, seat + .22), .115, mat('#9a3324', .85, noise=.1), seg=18); [ball(.115, GILT(), None, (x + e * .30, y0 + .22, seat + .22), (.3, 1, 1), seg=14) for e in (-1, 1)]; [rod((x + e * .40, y0 - .16, seat + .18), (x + e * .40, y0 + .10, seat + .18), .075, mat('#d8a03c', .85), seg=14) for e in (-1, 1)]; box(.44, .26, .12, (x - .05, y0 - .50, .08), mat('#8a5427', .55, noise=.2))
    # between them a small table with two cups; lamp stands; mixing bowl; jars; a parasol
    loft([(0, .12, .12), (.05, .10, .10), (.10, .04, .04), (.32, .035, .035), (.36, .20, .20), (.39, .21, .21)], BRZ(), None, (cx, cy + .16, .02), seg=18); [loft([(0, .03, .03), (.03, .015, .015), (.06, .045, .045), (.10, .05, .05)], mat('#e8c25a', .3, .5), None, (cx + e * .09, cy + .14, .41), seg=12) for e in (-1, 1)]
    for px_, py in ((-1.78, .72), (-1.78, -.62)): [rod((cx + px_, cy + py, .10), (cx + px_ + .12 * math.cos(a), cy + py + .12 * math.sin(a), .01), .014, BRZ(), seg=6) for a in (0, 2.1, 4.2)]; rod((cx + px_, cy + py, .08), (cx + px_, cy + py, 1.12), .018, BRZ(), seg=8); loft([(0, .03, .03), (.02, .10, .10), (.05, .11, .11)], BRZ(), None, (cx + px_, cy + py, 1.10), seg=14)
    loft([(0, .10, .10), (.04, .06, .06), (.09, .05, .05), (.14, .15, .15), (.26, .20, .20), (.36, .19, .19), (.42, .23, .23)], mat('#a4522e', .6, noise=.1), None, (cx - 1.62, cy + .92, .02), seg=20); loft([(.20, .203, .203), (.33, .200, .200)], mat('#241712', .7), None, (cx - 1.62, cy + .92, .02), seg=20)
    for a, b, k in ((1.72, .90, 1.5), (1.46, 1.0, 1.2)): jar(cx + a, cy + b, k, 0, True)
    x, y = cx + 1.74, cy - .10; rod((x, y, 0), (x, y, 1.42), .020, GILT(), seg=8); K = Kit(); K.lathe((x, y, 1.42), (0, 0, -1), [(-.10, .01, GOLD), (-.06, .05, GOLD), (-.02, .20, WHITE), (.04, .34, WHITE), (.05, .35, MADDER), (.09, .41, MADDER), (.10, .42, GOLD), (.16, .425, GOLD)], 28); K.make(CLOTH, None)


def pot(x, y, s):
    loft([(0, .06 * s, .06 * s), (.08 * s, .135 * s, .135 * s), (.17 * s, .14 * s, .14 * s), (.25 * s, .065 * s, .065 * s), (.285 * s, .088 * s, .088 * s)], mat(rnd.choice(('#6e3a26', '#7a4630', '#5d3324')), .85, noise=.35, scale=16), None, (x, y, 0), seg=18)


def ferrylanding():
    dark = mat('#5d3d22', .85, noise=.35, scale=14, bump=.4); pale = [mat(c, .85, noise=.35, scale=14, bump=.3) for c in ('#75624a', '#665340', '#80705a', '#6c583f')]; X0, X1, Y0, Y1 = -.38, .42, -1.75, .45
    for y in np.arange(Y0 + .06, Y1, .115): box(X1 - X0 + rnd.uniform(-.04, .08), .100, .045, ((X0 + X1) / 2 + rnd.uniform(-.02, .02), y, .30 + rnd.uniform(-.006, .006)), rnd.choice(pale), None, (rnd.uniform(-1.5, 1.5), 0, rnd.uniform(-1.6, 1.6)), .008)
    for x in (X0 + .06, X1 - .06): rod((x, Y0, .25), (x, Y1, .25), .045, dark, seg=8)
    for y in (Y0 + .10, -1.0, -.30, .36):
        for x in (X0 - .02, X1 + .02): h = .74 if y == Y0 + .10 else .36; rod((x, y, 0), (x, y, h), .050, dark, r2=.044, seg=9); h > .5 and [tube([(x + .056 * math.cos(a), y + .056 * math.sin(a), .52 + .010 * a / 1.0) for a in np.linspace(0, 12.6, 40)], .013, ROPE(), seg=5)]
    for i in range(3): box(.62, .17, .07, (.02, Y1 + .06 + i * .17, .23 - .08 * i), pale[i], None, (0, 0, rnd.uniform(-2, 2)), .008)
    # the shelter: four posts, a low roof of thatch, a bench
    cx, cy = 1.02, .55; H, T = 1.12, 1.66
    for a in (-.46, .46):
        for b in (-.42, .42): rod((cx + a, cy + b, 0), (cx + a + .02, cy + b, H + .10), .038, dark, r2=.030, seg=8)
    for s in (1, -1):
        for lay in range(9):      # tufts of grass laid one over the other, every stalk of its own length and age
            v0 = lay / 9; K = Kit(); n = 230; rows, cols = [], []; tone = [C(rnd.choice(('#5b4b2c', '#6c5a35', '#7a683f', '#4d4128', '#6a6148'))) * rnd.uniform(.6, 1.15) * (.8 if lay % 2 else 1) for _ in range(n + 1)]; ln = [rnd.uniform(-.035, .035) + .02 * fbm(i * .09, lay) for i in range(n + 1)]
            for w in (0, .5, 1):
                r = []
                for i in range(n + 1): q = min(1.10, v0 + .17 * w) + ln[i] * w; x = -.72 + 1.44 * i / n; r.append(Vector((cx + x, cy + s * (.02 + .70 * q), T - (T - H + .06) * q ** .92 + .040 * (1 - w) + .030 * fbm(x * 2, q * 3, s) + .012 * ((i * 7 % 5) / 5 - .5))))
                rows.append(r); cols.append([c * (.62 + .45 * (1 - w)) for c in tone])
            K.rows(rows if s > 0 else rows[::-1], cols, closed=False); K.make(CLOTH, None)
    rod((cx - .74, cy, T + .05), (cx + .74, cy, T + .05), .055, mat('#5f4f30', .95, noise=.3), seg=10); [tube([(cx + x, cy - .18, T - .06), (cx + x, cy, T + .115), (cx + x, cy + .18, T - .06)], .012, ROPE()) for x in (-.5, 0, .5)]
    box(.80, .22, .05, (cx, cy + .20, .34), pale[0]); [box(.06, .20, .32, (cx + a, cy + .20, .16), dark) for a in (-.32, .32)]
    # a net hung to dry, jars, a coil of rope, two paddles, a basket
    K = Kit(); [K.tube([(-1.25 + .72 * u, .62 + .02 * math.sin(u * 5), .92 - .30 * v - .16 * math.sin(math.pi * u) * (1 + .4 * v)) for u in np.linspace(0, 1, 14)], .007, C('#b9a878'), 4) for v in np.linspace(0, 1.7, 9)]; [K.tube([(-1.25 + .72 * u, .62 + .02 * math.sin(u * 5), .92 - .30 * v - .16 * math.sin(math.pi * u) * (1 + .4 * v)) for v in np.linspace(0, 1.7, 9)], .007, C('#a8966a'), 4) for u in np.linspace(0, 1, 13)]; K.make(CLOTH, None); [rod((x, .62, 0), (x, .62, 1.02), .032, dark, seg=7) for x in (-1.26, -.52)]
    pot(.66, -.34, 1.0); pot(.88, -.50, .8); pot(-.62, -.10, 1.1); [tube([((.10 + .02 * k) * math.cos(a) - .70, (.10 + .02 * k) * math.sin(a) - .62, .03 + .02 * (k % 2)) for a in np.linspace(0, PI2, 24)], .020, ROPE(), closed=False) for k in range(4)]
    for e in (0, 1): rod((-.44 - .10 * e, .56, .06), (-.50 - .02 * e, .62, .80), .020, pale[1], seg=7); ball(.080, pale[2], None, (-.50 - .02 * e, .625, .90), (.9, .25, 1.7), seg=12)
    loft([(0, .12, .12), (.10, .17, .17), (.16, .18, .18)], mat('#a4854c', .95, noise=.4, scale=40, bump=.4), None, (cx - .30, cy - .28, 0), seg=16)
    K = Kit(); sheet(lambda u, v: (X1 + .02 + .02 * math.sin(v * 8), Y0 + .10 + (.34 + .02 * math.sin(v * 6)) * u, .72 - .34 * v - .05 * u), lambda u, v: TEAMC if u < .9 else CREAM, 14, 12)


if __name__ == '__main__': run(dict(treatytent=dict(size=5, side=160, up=215, colours=120, fn=treatytent), ferrylanding=dict(size=3, side=120, up=130, colours=96, fn=ferrylanding)))
