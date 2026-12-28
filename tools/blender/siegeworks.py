"""What besiegers and besieged make round a fort: ladders, a dry ditch, a bank of earth. See kit.py for how to run: python3 tools/blender/siegeworks.py <outdir> <name>.

ladder_e, ladder_n             the long bamboo ladder against the red wall of age 4; 1 tile, the one directly outside the wall. _e: the wall lies towards smaller x, _n: towards larger y (seen from inside: only the
                               top shows above the parapet). ladder_e_fall, ladder_n_fall: thrown down and broken. ladder_burnt: charred, on the ground.
ditch_e, ditch_n (+ _full)     2 x 2 tiles, dry, in red laterite; _full: filled with bundles of branches and earth. ditch_e lies along y, ditch_n along x.
bank_e1, bank_e2, bank_e       2 x 2 tiles, a breastwork of earth, knee high, waist high, 1.1 tiles; steep and held by stakes and branches towards the wall. bank_n...: the other way.
bank_..._c: the middle piece without baskets and tools. Each of the rows also has _a and _b: closed at the end of the smaller and of the larger tile. A row is _a, middle pieces, _b. A row is rendered with its neighbours, and then every piece keeps only what is its own,
so that the pieces join without a line. The shapes are ours; that such things were made at sieges is known, for Ponda see docs/campaigns.md."""
from kit import *
from scenery import mixed
from decor import tufts, DRY
import bld_military
import mathutils.noise as mn
EARTH = [lin(c) for c in ('#6b4a38', '#7f5a43', '#947459', '#523a2d')]; TAN = lin('#7d7449')
BAMBOO = ('#9c8a5e', '#8a7850', '#a8966c', '#7b6b48'); BRUSH = ('#6d5437', '#7d6243', '#5a452e', '#85704d')
NAME, SIDE = '', 'e'


def Q(o, s, z=0.):
    """o: away from the wall; s: along it (towards the larger tile number); z: up."""
    return Vector((o, -s, z)) if SIDE == 'e' else Vector((s, o, z))


def smooth(t): t = min(1., max(0., t)); return t * t * (3 - 2 * t)
def noise(o, s, f, k=0.):      # comes round again after two tiles, so that every piece fits every other
    a = math.pi * s; r = f / math.pi; return mn.fractal(Vector((r * math.cos(a) + k * 7.3, r * math.sin(a) - k * 3.1, o * f + k)), .9, 2, 4)


def culm(a, b, r, col, burnt=0.):
    a, b = Vector(a), Vector(b); m = mat(col, .75, noise=.35, scale=10, grain=(4, 4, .6)); L = (b - a).length; d = (b - a) / L; n = 6
    P = [a.lerp(b, i / n) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.6, .6))) * .006 * (0 < i < n) for i in range(n + 1)]; tube(P, [r * (1 - .18 * i / n) for i in range(n + 1)], m, seg=8); z = rnd.uniform(.06, .16)
    while z < L - .03: p = a + d * z; rod(p - d * .007, p + d * .007, r * 1.18, mat('#6b5630' if not burnt else '#2a2622', .9), seg=8); z += rnd.uniform(.17, .24)
    ball(r * .8, mat('#c9b483' if not burnt else '#8c8780', .9), None, b, (1, 1, .5), seg=8)


def splinters(p, d, r, cols=('#c9b483', '#b09660')):
    d = Vector(d).normalized()
    for _ in range(7): q = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * r * .8; rod(p + q * .6 - d * .02, p + q * 1.3 + d * rnd.uniform(.05, .13), r * .30, mat(rnd.choice(cols), .9), r2=.002, seg=4)


def lash(p, axis, r, m, n=3):
    """Rope wound round a pole where the rung is tied."""
    d = Vector(axis).normalized(); u = d.cross(Vector((.3, .2, 1))).normalized(); w = d.cross(u)
    for k in range(n): tube([p + d * ((k - (n - 1) / 2) * .020) + (u * math.cos(a) + w * math.sin(a)) * r for a in (math.tau * i / 10 for i in range(10))], .011, m, closed=True, seg=5)


def ladder(a, b, wide, n, cols=BAMBOO, gone=(), r=.038, up=None, burnt=0., tip=(0, 0)):
    """a, b: the middle of the foot and of the head; wide: half the distance of the two poles there; up: the way from one pole to the other."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); R_ = mat('#b9a273' if not burnt else '#3a342e', .95, noise=.3, scale=40); E = []
    for k, e in enumerate((-1, 1)): p, q = a + up * e * wide, b + up * e * wide * .82 + d * tip[k]; culm(p, q, r, cols[k], burnt); E.append((p, q))
    for i in range(n):
        if i in gone: continue
        t = (i + .55) / n; p, q = (E[k][0].lerp(E[k][1], t + rnd.uniform(-.010, .010)) for k in (0, 1)); o = d.cross(up).normalized() * r * .9; o = o if o.z > -.01 else -o; x = (q - p).normalized() * rnd.uniform(.05, .09); culm(p - x + o, q + x + o, r * .62, cols[2 + i % 2], burnt)
        lash(p + o * .4, d, r * 1.16, R_, 2); lash(q + o * .4, d, r * 1.16, R_, 2)
    return E


# the red wall is .26 higher since 26 December (age4_war.py: G4): so is the ladder
def standing(): U = Q(0, 1); f, h, z, w = (.34, 1.62, 2.12, .18) if SIDE == 'e' else (.06, 1.62, 2.28, .22); k = (f + .53) / h; ladder(Q(f, .02, -.02), Q(f - k * z, -.02, z), w, 10, up=U, tip=(0, .07)); [ball(rnd.uniform(.03, .05), mat('#77533f', 1, noise=.3), None, Q(f + rnd.uniform(-.06, .10), e * w + rnd.uniform(-.06, .06), .0), (1.3, 1, .7), seg=8) for e in (-1, 1) for _ in range(4)]


def loose(n, cols, r1=.62):
    for _ in range(n): a, q = rnd.uniform(0, 6.28), rnd.uniform(.15, r1); p = Vector((q * math.cos(a), q * math.sin(a), .02)); b = a + rnd.uniform(1, 5); rod(p, p + Vector((math.cos(b), math.sin(b), 0)) * rnd.uniform(.08, .2) + Vector((0, 0, rnd.uniform(0, .03))), rnd.uniform(.010, .018), mat(rnd.choice(cols), .9), r2=.006, seg=5)


def fallen():
    """Thrown off the wall: it struck the ground and broke across the middle; one part lies upon the other."""
    a, b = Q(.22, -.92, .06), Q(-.02, .10, .10); E = ladder(a, b, .17, 5, up=(b - a).cross(Vector((0, 0, 1))).normalized(), gone=(4,), tip=(0, -.10)); [splinters(q, q - p, .034) for p, q in E]
    a, b = Q(.30, .98, .05), Q(-.16, .06, .26); E = ladder(a, b, .17, 5, up=((b - a).cross(Vector((0, 0, 1))).normalized() + Vector((0, 0, .10))).normalized(), gone=(1, 4), tip=(.05, -.06)); [splinters(q, q - p, .034) for p, q in E]
    culm(Q(.42, -.10, .03), Q(.52, .26, .03), .022, BAMBOO[1]); loose(9, BAMBOO)


def burnt():
    COAL = ('#241f1c', '#2d2622', '#1d1a18', '#3a302a'); K = 150; V, C = [(0, 0, .012)], [lin('#1d1916')]
    for q, z, c in ((.45, .012, '#2a2420'), (.72, .010, '#4a3a2e'), (.84, .004, '#4f4236')):
        for i in range(K): a = math.tau * i / K; k = q * (1 + .28 * mn.noise(Vector((2.4 * math.cos(a), 2.4 * math.sin(a), q))) + .22 * mn.noise(Vector((8 * math.cos(a), 8 * math.sin(a), q)))); V.append((k * .62 * math.cos(a) + .16 * k * math.sin(a), k * .92 * math.sin(a), z)); C.append(lin(c))
    F = [(0, 1 + i, 1 + (i + 1) % K) for i in range(K)] + [(1 + j * K + i, 1 + (j + 1) * K + i, 1 + (j + 1) * K + (i + 1) % K, 1 + j * K + (i + 1) % K) for j in range(2) for i in range(K)]; mesh(V, F, mat('#ffffff', 1, vcol=True, noise=.5, scale=14, bump=.6), cols=C)
    a, b = Vector((.10, -.98, .05)), Vector((-.10, .22, .07)); E = ladder(a, b, .17, 6, COAL, (3, 5), up=(b - a).cross(Vector((0, 0, 1))).normalized(), burnt=1., tip=(-.12, .10)); [splinters(q, q - p, .030, ('#1d1a18', '#6a625a')) for p, q in E]
    a, b = Vector((-.02, .98, .04)), Vector((.16, .36, .05)); E = ladder(a, b, .16, 3, COAL, (2,), up=(b - a).cross(Vector((0, 0, 1))).normalized(), burnt=1., tip=(.10, -.03)); [splinters(q, q - p, .030, ('#1d1a18', '#6a625a')) for p, q in E]
    for _ in range(90): a, q = rnd.uniform(0, 6.28), rnd.random() ** .6; ball(rnd.uniform(.010, .026), mat(rnd.choice(('#8d8780', '#b5afa6', '#2a2522', '#1a1716', '#5f564e')), 1), None, (q * .55 * math.cos(a), q * .85 * math.sin(a), .015), (1.4, 1, .6), seg=6)
    loose(8, COAL)


# ------------------------------------------------------------------ rows
FAR = 2.2      # so far along the row the neighbours are built, too


def HOLE():
    m = bpy.data.materials.get('hole')
    if not m: m = bpy.data.materials.new('hole'); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); m.node_tree.links.new(N.new('ShaderNodeHoldout').outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
    return m


def ends(s):      # 1 in the middle of the row, 0 beyond a closed end
    return (smooth((s + .92) / .62) if NAME.endswith('_a') else 1.) * (smooth((.92 - s) / .62) if NAME.endswith('_b') else 1.)


def field(high, colour, o0=-1., o1=1., n=60):
    m = int(n * FAR); X = [o0 + (o1 - o0) * i / n for i in range(n + 1)]; Y = [-FAR + 2 * FAR * j / (2 * m) for j in range(2 * m + 1)]; V, C = [], []
    for s in Y:
        for o in X: h = high(o, s); V.append(Q(o, s, h)); C.append(colour(o, s, h))
    w = n + 1; F = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(2 * m) for i in range(n)]; there = lambda f: max(abs(V[k][2]) for k in f) > .012
    if 'ditch' in NAME: mesh([(v[0], v[1], -.004) for v in V], [f for f in F if not there(f)], HOLE(), smooth=False).visible_shadow = False      # flat ground hides the slopes under it
    F = [f for f in F if there(f)]
    return mesh(V, F, mat('#ffffff', 1, vcol=True, noise=.30, scale=11, bump=.7), cols=C)


def soil(o, s, k, h=0.):
    q = noise(o, s, 3.2, 2) * .5 + .5; c = mixed(EARTH[1], EARTH[2] if q > .5 else EARTH[0], min(1, abs(q - .5) * 2.2)); z = noise(o, s, 13, 5); c = mixed(c, EARTH[3] if z < 0 else EARTH[2], min(.55, abs(z) * .7)); return [v * k for v in c]


def edge(o, s, k): return .86 + .11 * noise(o, s, 2.6, k) + .05 * noise(o, s, 9, k)


def copies(s, r=0.):      # the places of a thing in this piece and in its neighbours, where the row has not ended
    return [s + 2 * k for k in (-1, 0, 1) if abs(s + 2 * k) < FAR and not (NAME.endswith('_a') and s + 2 * k < -.62 + r) and not (NAME.endswith('_b') and s + 2 * k > .62 - r)]


def ditch(full):
    def high(o, s):
        e, a = ends(s), abs(o); w = .07 * noise(0, s, 2.2, 1 if o > 0 else 8); lip = .60 + w; g = edge(o, s, 3 if o > 0 else 6) * (.55 + .45 * smooth(e * 1.6)) + .0
        spoil = (.075 if o > 0 else .045) * smooth((g - a) / .16) * smooth((a - lip + .12) / .12) * (1 + .7 * noise(o, s, 7, 4)) * (e > 0); cut = smooth((lip * (.25 + .75 * smooth(e * 1.5)) - a) / .30) * min(1, e * 1.25); deep = .52 + .05 * noise(o, s, 4, 5)
        if full: return spoil - cut * (.10 + .10 * noise(o, s, 5, 11))
        return spoil - cut * deep * (1 + .06 * noise(o, s, 12, 9))
    def colour(o, s, h):
        c = soil(o, s, 1.02 if h > -.03 else .92 + .5 * max(h, -.5) * .6)
        if h > 0 and abs(o) > .74: c = mixed(c, TAN, min(1, max(0, (abs(o) - .74) / .22) * (.6 + noise(o, s, 8, 12)))) if noise(o, s, 8, 12) > -.6 else c
        return c
    field(high, colour); g = random.Random(12)
    if full:      # bundles of branches, thrown in crosswise, and earth upon them
        for k in range(15):
            o, s0, a = g.uniform(-.34, .34), -1 + 2 * (k + .5) / 15, g.uniform(-.7, .7) + (1.57 if k % 4 == 0 else 0); L, r, z, m = g.uniform(.30, .42), g.uniform(.055, .085), g.uniform(-.06, .05), [(g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(.8, 1.15), g.uniform(-.05, .05), g.choice(BRUSH)) for _ in range(15)]
            for s in copies(s0, .15):
                d = Q(math.cos(a), math.sin(a)); u = Vector((-d.y, d.x, 0)); c = Q(o, s, z)
                for x, y, l, t, col in m:
                    if x * x + y * y < 1.1: p = c + u * x * r + Vector((0, 0, y * r * .8)); rod(p - d * L * l + u * t, p + d * L * (2 - l) + Vector((0, 0, t)) * .6, .014, mat(col, .9, noise=.3, scale=14), r2=.007, seg=5)
                for e in (-.4, .4): tube([c + d * L * e + u * r * 1.05 * math.cos(b) + Vector((0, 0, r * .95 * math.sin(b))) for b in (math.tau * i / 12 for i in range(12))], .010, mat('#a8925f', .95), closed=True, seg=5)
        for k in range(130):
            o, s0, r = g.gauss(0, .22), g.uniform(-1, 1), g.uniform(.02, .055); c = g.choice(('#77533f', '#8c6a50', '#5f4334', '#9c8064'))
            for s in copies(s0, .1): ball(r, mat(c, 1, noise=.3, scale=20), None, Q(o, s, g.uniform(-.05, .07) * (1 - abs(o))), (1.3, 1, .75), (0, 0, k * 37), seg=7)
    else:
        for k in range(46):      # stones and clods that have rolled down
            o, s0, r = g.gauss(0, .16), g.uniform(-1, 1), g.uniform(.018, .05); c = g.choice(('#77533f', '#5a4032', '#9b8a76', '#7e7264'))
            for s in copies(s0, .1): ball(r, mat(c, 1, noise=.3, scale=20), None, Q(o, s, high(o, s) + r * .3), (1.3, 1, .7), (0, 0, k * 37), seg=7)
    for k in range(16):
        o, s0 = g.choice((-1, 1)) * g.uniform(.72, .88), g.uniform(-.95, .95); s = s0
        if ends(s) > .3: tufts(DRY, (9, .13, .09, tuple(Q(o, s)[:2])))


HEIGHT = {'1': .30, '2': .66, '': 1.10}


def cane(p, r, h, fill):
    J = joint(None, p); loft([(0, r * .70, r * .70), (h * .5, r * .92, r * .92), (h, r, r)], mat('#7d6238', .95, noise=.45, scale=22, bump=.6), J, sub=3)
    for q in range(6): k = r * (.72 + .29 * (q + .5) / 6); tube([(k * math.cos(a), k * math.sin(a), h * (q + .5) / 6) for a in (math.tau * i / 20 for i in range(20))], .011, mat(('#8f7346', '#5f4826')[q % 2], .95), J, closed=True, seg=5)
    tube([(r * math.cos(a), r * math.sin(a), h) for a in (math.tau * i / 20 for i in range(20))], .020, mat('#93784a', .95, noise=.3, scale=30), J, closed=True, seg=6); fill and ball(r * .93, mat(fill, 1, noise=.3, scale=26, bump=.8), J, (0, 0, h), (1, 1, .75), seg=16)


def tools(H, W, z):
    side = W[1] + .02 if H < .5 else W[1] * .62; full = '#77533f'; M = {'a': .30, 'b': -.25}.get(NAME[-1], 0.)
    for o, s, r, fill in ((side + .06, M - .34, .165, full), (side + .16 if H < .5 else side + .05, M + .08, .150, None)):
        p = Q(o, s, z(o, s)); cane(p, r, .17, fill)
        if not fill: ball(r * .86, mat('#4a3018', 1), None, p + Vector((0, 0, .155)), (1, 1, .12), seg=14)
    o, s = side - .06, M + .44; p = Q(o, s, z(o, s)); q = p + Q(.16, .10, .60); culm(p + Vector((0, 0, .03)), q, .020, '#8a6a3e'); d = (q - p).normalized(); u = Q(0, 1); w = d.cross(u); iron = mat('#5d5a58', .5, .5, noise=.2)      # the spade, stuck into the earth
    mesh([p + u * a * .075 + w * b * .010 + d * c for c in (.0, .17) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], iron, smooth=False); rod(q - u * .06, q + u * .06, .018, mat('#8a6a3e', .8), seg=8)
    if NAME[-1:] not in 'ab' or H > 1: o, s = side + .02, M - .62; p = Q(o, s, z(o, s) + .05); q = p + Q(-.12, -.02, .10 if H < .5 else .16) * 1.0 + Q(0, .42, 0); culm(p, q, .018, '#8a6a3e'); mesh([p + Q(*v) for v in ((0, -.02, .02), (.0, .05, .02), (.16, .07, -.04), (.16, -.05, -.04))], [(0, 1, 2, 3)], iron, smooth=False)


def bank(kind):
    H = HEIGHT[kind]; W = {'1': (.34, .30), '2': (.40, .62), '': (.52, .92)}[kind]      # where the foot lies towards the wall and on the other side
    def high(o, s):
        e = ends(s); top = H * (1 + .13 * noise(o * .5, s, 2.4, 1)) * smooth(e * 1.05); q = .30 + .70 * smooth(e * 1.4); a0 = (-W[0] + .035 * noise(o, s, 4, 3)) * q; a1 = (W[1] + .07 * noise(o, s, 3, 4)) * q
        if o < a0 - .16 or o > a1: return 0.
        c0, c1 = a0 + .10 + .06 * H, a0 + .26 + .10 * H; h = top * (smooth((o - a0 + .02) / (c0 - a0 + .02)) if o < c0 else 1. if o < c1 else max(0., 1 - ((o - c1) / max(.05, a1 - c1)) ** 1.15)); foot = .05 * smooth((o - a0 + .16) / .10) * (e > .1)
        return max(0., max(h, foot) + (.060 * noise(o, s, 4.5, 6) * min(1, H * 1.6) + .034 * noise(o, s, 11, 5)) * smooth(h / .12))
    def colour(o, s, h):
        c = soil(o, s, .84 + .24 * min(1, h / max(H, .3))); q = noise(o, s, 8, 12); y = noise(o, s, 2.6, 15) + .5 * noise(o, s, 12, 16); c = mixed(c, TAN, .55 * smooth((y - .30) / .25)) if o > 0 else c; return mixed(c, TAN, .7 * max(0, 1 - h / .07) * (q > -.3))
    field(high, colour, n=72); g = random.Random(21); e0 = -W[0] - .05; T = H * .93
    n = 5      # stakes, and branches woven between them, hold the steep side
    for k in range(n):
        s0 = -1 + 2 * (k + .5) / n; j = g.uniform(-.03, .03); t = g.uniform(.04, .16); c = g.choice(BRUSH)
        for s in copies(s0, .12): f = smooth(ends(s) * 1.05); rod(Q(e0 - .05, s, -.02), Q(e0 + .07 + j * .4, s + j, T * f + t), .034, mat(c, .9, noise=.4, scale=14, bump=.5), r2=.026, seg=8); ball(.028, mat('#b08d5a', .9), None, Q(e0 + .07 + j * .4, s + j, T * f + t), (1, 1, .4), seg=8)
    rows = max(2, int(T / .052))
    for r in range(rows):
        z = .03 + r * .052; c = g.choice(BRUSH); ph = r % 2 * math.pi; w = [g.uniform(-.010, .010) for _ in range(41)]; P = []
        for i in range(-44, 45):
            s = i / 20
            if z < T * smooth(ends(s) * 1.05) + .02 and abs(s) < FAR: P.append(Q(e0 + .015 + .11 * z / T + .026 * math.cos(math.pi * s * n / 2 + ph + math.pi / 2 * 0), s, z + w[(i + 20) % 40]))
        if len(P) > 3: tube(P, .021, mat(c, .9, noise=.4, scale=14, grain=(1, 1, 1)), seg=6)
    for k in range(60):      # clods and stones on the slope
        o, s0, r = g.uniform(-W[0] + .15, W[1]), g.uniform(-1, 1), g.uniform(.016, .042); c = g.choice(('#77533f', '#8c6a50', '#5f4334', '#95826c'))
        for s in copies(s0, .1): ball(r, mat(c, 1, noise=.3, scale=20), None, Q(o, s, high(o, s) + r * .25), (1.3, 1, .7), (0, 0, k * 37), seg=7)
    # what the diggers have left: baskets for carrying earth, a spade and a hoe
    if not NAME.endswith('_c'): tools(H, W, z=lambda o, s: max(0., high(o, s)) - .02)
    for k in range(12):      # weeds that have taken root on the older earth
        o, s = g.uniform(.05, W[1] * .8), g.uniform(-.9, .9); p = Q(o, s, high(o, s)); H > .5 and ends(s) > .5 and [rod(p, p + Vector((g.uniform(-.05, .05), g.uniform(-.05, .05), g.uniform(.06, .13))), .009, mat(g.choice(DRY), .9), r2=.002, seg=4) for _ in range(7)]
    for k in range(14):
        s = g.uniform(-.95, .95); o = g.choice((-W[0] - .16, W[1] + .02)) + g.uniform(-.03, .05)
        if ends(s) > .4: tufts(DRY, (9, .13, .09, tuple(Q(o, s)[:2])))


def along(w, h, AX, AY):
    """How far along the row the thing lies that is seen in each pixel; the ground where nothing stands."""
    s = bpy.context.scene; m = bpy.data.materials.new('along'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    o, e, geo = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeEmission'), N.new('ShaderNodeNewGeometry'); L.new(geo.outputs['Position'], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
    vl, c, f = s.view_layers[0], s.cycles, s.render.image_settings; n = c.samples; p = pa.TMP[:-3] + 'exr'; g = [q for q in bpy.data.objects if q.is_shadow_catcher][0]; g.hide_render = True
    vl.material_override = m; c.samples = 1; f.file_format = 'OPEN_EXR'; f.color_depth = '32'; s.render.filepath = p; bpy.ops.render.render(write_still=True); vl.material_override = None; c.samples = n; f.file_format = 'PNG'; f.color_depth = '8'; g.hide_render = False
    im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(h * pa.SS, w * pa.SS, 4)[::-1]; k = pa.SS // 2; a = a[k::pa.SS, k::pa.SS]; k = np.maximum(a[..., 3], 1e-3)
    there = -a[..., 1] / k if SIDE == 'e' else a[..., 0] / k; y, x = np.mgrid[0:h, 0:w]; x = (x + .5 - AX) / (32 * DENS); y = (y + .5 - AY) / (16 * DENS); flat = (y - x) / 2 if SIDE == 'e' else (x + y) / 2; os.path.exists(p) and os.remove(p)
    return flat if 'ditch' in NAME else np.where(a[..., 3] > .5, there, flat)      # of a ditch each piece keeps what is seen through its own ground, so that open and filled pieces fit, too


def row(t):
    pa.rnd.seed(4); W, H, AX, AY = fit(420, 330, 210, 190); g = scene(W, H, AX, AY); s = bpy.context.scene; s.cycles.samples = int(os.environ.get('SAMPLES', 24)); s.render.threads_mode = 'FIXED'; s.render.threads = 1
    if 'ditch' in NAME:      # nothing below the ground is seen but through the opening
        B = 9
        for o0, o1, s0, s1 in ((1., B, -B, B), (-B, -1., -B, B), (-1., 1., FAR, B), (-1., 1., -B, -FAR)): mesh([Q(o0, s0, -.004), Q(o1, s0, -.004), Q(o1, s1, -.004), Q(o0, s1, -.004)], [(0, 1, 2, 3)], HOLE(), smooth=False).visible_shadow = False
    t['fn'](); rgb, cov, sh = render_layers(g, W, H); rgb, solid = crisp(rgb, cov); q = along(W, H, AX, AY); mine = np.abs(q) <= 1.02; sh = sh * (not NAME.startswith('bank_n')); sh = np.where(sum(np.roll(sh > .09, (a, b), (0, 1)) for a in range(-2, 3) for b in range(-2, 3)) > 11, sh, 0); pal = palette_of([(rgb, solid)], 72); im = sprite(rgb, solid & mine, np.where(mine & ~solid, sh, 0), pal)
    b = im.getchannel('A').getbbox(); (b[0] == 0 or b[1] == 0 or b[2] == W or b[3] == H) and print('CLIPPED', b, (W, H)); im = im.crop(b); save_png(im, os.path.join(OUT, NAME + '.png'))
    json.dump({'group': 'decor', 'entry': {'file': NAME + '.png', 'pixel': DENS, 'w': im.width, 'h': im.height, 'ax': AX - b[0], 'ay': AY - b[1]}}, open(os.path.join(OUT, NAME + '.json'), 'w')); print('done', NAME, im.size); os.path.exists(pa.TMP) and os.remove(pa.TMP)


ONE = dict(group='decor', side=150, up=230, colours=56, seed=6); THINGS = {}
for e_ in 'en': THINGS['ladder_' + e_] = dict(ONE, fn=standing); THINGS['ladder_%s_fall' % e_] = dict(ONE, fn=fallen)
THINGS['ladder_burnt'] = dict(ONE, fn=burnt); ROWS = {}
for e_ in 'en':
    for z_ in ('', '_a', '_b'):
        ROWS['ditch_%s%s' % (e_, z_)] = dict(fn=lambda: ditch(False)); ROWS['ditch_%s_full%s' % (e_, z_)] = dict(fn=lambda: ditch(True))
        for k_ in HEIGHT: ROWS['bank_%s%s%s' % (e_, k_, z_)] = dict(fn=lambda k_=k_: bank(k_)); ROWS['bank_%s%s_c' % (e_, k_)] = dict(fn=lambda k_=k_: bank(k_))
if __name__ == '__main__':
    NAME = WHAT; SIDE = 'n' if WHAT.split('_')[1][0] == 'n' else 'e'
    if WHAT in ROWS: row(ROWS[WHAT])
    else: run(THINGS)
