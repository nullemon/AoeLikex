"""The Fishing Boat of the rivers with its two men, and the shoal of fish it goes to.

    python3 tools/blender/fisher.py <outdir> <kind>:<dir>[:test]     fisher | fisher_laden | fisher_hurt, dir 0-7
    COARSE=2 python3 tools/blender/fisher.py <outdir> sheet:<kind>   all eight directions into the game's sheet
    python3 tools/blender/fisher.py <outdir> shoal | shoal_low       the fish under the water, eight pictures that go round, to <outdir>/<name>.png and .json (kit.py installs them)

fisher         idle 4 (he mends the net), walk 8 (both paddle), cast 8 (the net flies and falls), haul 6 (it comes in with fish), die 8 (she fills and goes down, the men are gone: the game lets them swim)
fisher_laden   idle, walk: silver fish heaped amidships
fisher_hurt    idle, walk: planks stove in, water in the boat, one man bales

The boat goes with its bow towards the fish: the net is thrown ahead, over the bow, and falls CAST tiles before the middle of the boat.

Known: small boats of planks or of one hollowed trunk are the old fishing boats of India's lakes and rivers (Wikipedia, Dugout canoe); the round net with weights along its rim
that is thrown by hand is used on them to this day. Ours: this boat, its gear and its men. No eye and no sign is painted on it."""
import sys, os
if len(sys.argv) < 3: sys.exit(__doc__)
WANT = sys.argv[2].split(':'); sys.argv[2] = 'savar:0'
import boats as bo
from boats import *
OUT = bo.OUT; CAST = 2.75
pe.GEAR['fisherman'] = {**pe.GEAR['paddler'], 'skin': '#8f5630', 'hip': E_(W('stripe', 9, .1, '#d9cba4', '#3f6a78', '#d9cba4'), (.014, '#3f6a78')), 'dhoti': E_('#c9bb92', (.014, '#3f6a78')), 'pleat': ('#c9bb92', '#93855f'), 'tache': 'thin'}
pe.GEAR['fisherold'] = {**pe.GEAR['paddler'], 'skin': '#7d4828', 'hip': E_('#b58a4a', (.014, '#7a3a1c')), 'dhoti': E_('#e2d8b8', (.012, '#7a3a1c')), 'pleat': ('#e2d8b8', '#a89a74'), 'grey': True, 'tache': 'droop'}
for k in ('fisherman', 'fisherold'): pe.OWN = (*pe.OWN, k); pe.KIN[k] = 'villager'
CORD, LEAD = C('#d9cda4'), C('#4a4440')


def fish(K, p, way, L=.24, tone=1., roll=0., back='#4f6a74', side='#c3d0d2'):
    """One silver fish: p its middle, way where its head points."""
    x = Vector(way).normalized(); y = Vector((0, 0, 1)).cross(x); y = y.normalized() if y.length > .01 else Vector((0, 1, 0)); z = x.cross(y); q = Matrix.Rotation(R(roll), 3, x); y, z = q @ y, q @ z; p = Vector(p); rows, cols = [], []
    for t, w in ((.5, .02), (.40, .55), (.22, .95), (.0, 1.), (-.22, .66), (-.38, .26), (-.42, .20)):
        rows.append([p + x * t * L + y * (w * L * .13 * math.cos(a)) + z * (w * L * .19 * math.sin(a)) for a in np.linspace(0, PI2, 9)[:-1]]); cols.append([(C(back) if math.sin(a) > .5 else C(side) * (1.12 if math.sin(a) < -.3 else 1)) * tone for a in np.linspace(0, PI2, 9)[:-1]])
    K.rows(rows, cols); i = len(K.v); K.v += [p - x * .40 * L, p - x * .60 * L + z * .15 * L, p - x * .52 * L, p - x * .60 * L - z * .15 * L]; K.c += [C(back) * tone] * 4; K.f += [(i, i + 1, i + 2, i + 3)]


def web(par, apex, mid, r, z, turn=0., r1=0., slack=.05, n=20, m=7, th=.0125, rim=True, seed=1, ends=1.):
    """A round net: apex where the line is tied, rim of radius r (r1 across, if it is not round) at height z round mid. Threads and knots, weights along the rim."""
    K = Kit(); g = random.Random(seed); A = Vector(apex); M = Vector(mid); r1 = r1 or r; W_ = [g.uniform(-1, 1) for _ in range(n)]
    def f(a, v):
        k = W_[int(a) % n]; w = PI2 * a / n + turn; e = Vector((M.x + r * (1 + .10 * k) * math.cos(w), M.y + r1 * (1 + .10 * k) * math.sin(w), z + slack * k)); q = A.lerp(e, v ** .85); q.z = A.z + (e.z - A.z) * v ** 1.7; return q
    for a in range(n): K.tube([f(a, v) for v in np.linspace(.04, ends, 7)], th, CORD * (.86 if a % 2 else 1.05), 4)
    for v in np.linspace(.22, ends, m): K.tube([f(a, v) for a in range(n)], th, CORD * .92, 4, closed=True)
    if rim: [K.ball(f(a, ends), .024, LEAD, 6) for a in range(n)]
    return K.make(CLOTH, par)


def bunch(par, a, b, r=.10, fishes=0, seed=2, wet=False):
    """The net gathered up: hangs from a to b."""
    K = Kit(); a, b = Vector(a), Vector(b); g = random.Random(seed); d = b - a; s = Vector((0, 1, 0)); u = d.normalized().cross(s)
    if u.length < .1: u = Vector((1, 0, 0))
    u.normalize(); k_ = .8 if wet else 1.
    for i in range(18):
        w = PI2 * i / 18; K.tube([a + d * t + (u * math.cos(w + t) + s * math.sin(w + t)) * r * (.18 + 1.0 * t ** .7 * (1 - .30 * t ** 6)) * (1 + .12 * math.sin(i * 2.4 + t * 9)) for t in np.linspace(0, 1, 9)], .014, CORD * g.uniform(.70, 1.1) * k_, 4)
    for t in (.3, .5, .7, .88): K.tube([a + d * t + (u * math.cos(w) + s * math.sin(w)) * r * (.20 + 1.0 * t ** .7) for w in np.linspace(0, PI2, 13)[:-1]], .010, CORD * .8 * k_, 4, closed=True)
    [K.ball(b + (u * math.cos(w) + s * math.sin(w)) * r * .8 + Vector((0, 0, g.uniform(-.06, .02))), .024, LEAD, 6) for w in np.linspace(0, PI2, 11)[:-1]]
    for i in range(fishes): w = g.uniform(0, PI2); t = g.uniform(.5, .98); fish(K, a + d * t + (u * math.cos(w) + s * math.sin(w)) * r * (.5 + .5 * g.random()), (g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-.8, .8)), g.uniform(.20, .27), g.uniform(.95, 1.15), g.uniform(0, 180))
    return K.make(CLOTH, par)


def stove(par, L, beam, sheer, u, q, w=.17, keel=-.34, flat=0., seed=0, e0=.56, e1=.96, n=6, thick=.0):
    """Planks stove in at u on side q: each of the broken strakes gone for a different length, dark behind, the broken ends pale and splintered, one plank hanging. For every hull of boats.hull (n strakes)."""
    g = random.Random(seed); K = Kit()
    def at_(uu, e, o): a = min(e, 1) * math.pi / 2; b = beam(uu); k = keel * (1 - abs(uu) ** 6); return Vector((uu * L / 2, q * (b * math.sin(a) ** (.75 - .35 * flat) + o), k + (sheer(uu) - k) * (1 - math.cos(a)) ** (1 - .25 * flat)))
    m = 3; h = (e1 - e0) / m; f = 2 / L
    for k in range(m):
        a, b = u - w * f * g.uniform(.55, 1.15) * (1.15 if k == 1 else .8), u + w * f * g.uniform(.55, 1.15) * (1.15 if k == 1 else .8); lo, hi = e0 + h * k, e0 + h * (k + 1); jag = [[g.uniform(-.045, .045) * f for _ in range(5)] for _ in range(2)]
        rows = [[at_(a + (b - a) * t + (jag[0][i] * (1 - t) + jag[1][i] * t), lo + (hi - lo) * i / 4, .040) for t in np.linspace(0, 1, 7)] for i in range(5)]; K.rows(rows if q < 0 else [r[::-1] for r in rows], [[C('#0e0906')] * 7] * 5, closed=False)
        for x, way in ((a, -1), (b, 1)):      # the broken ends
            for i in range(4): p = at_(x + jag[way > 0][i], lo + h * (i + .5) / 4, .046); K.tube([p, p + Vector((-way * g.uniform(.03, .10), q * g.uniform(-.01, .03), g.uniform(-.015, .015)))], [.016, .003], C(g.choice(('#a87a48', '#8a5e36', '#c39560'))), 4)
    p = at_(u - w * f * .5, e0 + h * 1.6, .05); d = Vector((w * .9, q * .10, -.13)); s_ = Vector((0, 0, .032)); K.rows([[p + d * t + s_ * z + Vector((0, q * .012 * y, 0)) for z, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for t in (0, .5, .93, 1)], [[C(c)] * 4 for c in ('#6b4327', '#7a4e2d', '#84583a', '#c39560')])
    return K.make(TIMBER, par)


class Fisher(Boat):
    L = 3.5; LOAD = False; HURT = False
    def beam(s, u): return .47 * max(0., 1 - abs(u) ** 2.5) ** .72 + .03
    def sheer(s, u): return .30 + (.34 * max(0, u) ** 2.8 if u > 0 else .24 * max(0, -u) ** 2.6)
    def build(s):
        J = s.hullj; hull(J, s.L, s.beam, s.sheer, n=5, seed=23, tone=1.22, floor=.07, paint=('#3f6f70',)); X = s.L / 2; g = random.Random(8); s.crews = [Crew('fisherman'), Crew('fisherold')]
        for x in (.74, -.98): plank(J, (x, -s.beam(2 * x / s.L) + .02, .25), (x, s.beam(2 * x / s.L) - .02, .25), .18, .045, '#9a6a3c', int(x * 9))
        plank(J, (X - .52, 0, s.sheer(.75) + .02), (X + .10, 0, s.sheer(1) + .05), .20, .05, '#7a5030', 1); plank(J, (-X + .44, 0, s.sheer(-.78) + .02), (-X - .06, 0, s.sheer(-1) + .04), .20, .05, '#7a5030', 2)
        K = Kit()      # the fish basket amidships, plaited; a trap of split cane forward of the old man; a jar of water
        prof = [(0, .16), (.08, .205), (.17, .225), (.25, .215)]; N_ = 26
        for cx, cy, k in (((-.10, .0, 1.12),) if not s.LOAD else ((-.10, .0, 1.18),)):
            rows = [[Vector((cx + r * k * math.cos(PI2 * i / N_), cy + r * k * math.sin(PI2 * i / N_), .09 + z)) for i in range(N_)] for z, r in [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(prof, prof[1:]) for t in (0, .34, .67)] + [prof[-1]]]
            K.rows(rows, [[C('#b98a44') * (.58 if (i // 2 + j) % 2 else 1.1) for i in range(N_)] for j in range(len(rows))]); K.tube([v + Vector((0, 0, .008)) for v in rows[-1]], .020, C('#8a6230'), 6, closed=True); K.rows([[v - Vector((0, 0, .03)) for v in rows[-1]], [Vector((cx, cy, .28))] * N_], [[C('#3a2816')] * N_] * 2)
        for i in range(14): w = PI2 * i / 14; K.tube([(-.56 + .02 * math.cos(w), -.17 + .02 * math.sin(w), .60), (-.56 + .10 * math.cos(w), -.17 + .10 * math.sin(w), .40), (-.56 + .125 * math.cos(w), -.17 + .125 * math.sin(w), .10)], .011, C('#c79c55') * g.uniform(.8, 1.1), 4)
        for z, r in ((.52, .055), (.38, .105), (.22, .120), (.12, .125)): K.tube([(-.56 + r * math.cos(w), -.17 + r * math.sin(w), z) for w in np.linspace(0, PI2, 15)[:-1]], .012, C('#7a5426'), 4, closed=True)
        K.make(CLOTH, J); loft([(0, .05, .05), (.07, .10, .10), (.15, .08, .08), (.18, .045, .045), (.21, .06, .06)], mat('#8a452a', .8, noise=.25, scale=18), J, loc=(-.55, .16, .08), seg=14)
        if s.LOAD: s.heap(J, g)
        rod((-1.52, .10, .25), (-1.58, .10, 1.62), .020, mat('#8a6236', .8), J, r2=.013); s.flag = pennant(J, (-1.575, .10, 1.48), .62, .26)      # whose boat it is
        rod((-1.35, .27, .36), (1.15, .30, .40), .020, mat('#b98d4c', .7), J, seg=7)      # the pole for shallow water lies along the side
        s.pads = [paddle(J, 1.30), paddle(J, 1.45)]; s.bowl = joint(J); loft([(0, .03, .03), (.04, .075, .075), (.08, .09, .09)], mat('#5a3a22', .7), s.bowl, seg=12)
        if s.HURT:
            for u, q, w, sd in ((.26, -1, .20, 1), (-.40, -1, .15, 2), (-.20, 1, .20, 3), (.46, 1, .14, 4)): stove(J, s.L, s.beam, s.sheer, u, q, w, seed=sd)
            K = Kit(); F = np.linspace(-.80, .80, 23); K.rows([[Vector((u * s.L / 2, t * max(0, s.beam(u) - .055), .150 + .008 * math.sin(u * 23 + t * 5))) for u in F] for t in np.linspace(-1, 1, 7)], [[C('#4f7680') * (1.25 if (i * 3 + j * 5) % 7 == 0 else 1 - .1 * (i % 2)) for i in range(23)] for j in range(7)], closed=False); K.make(CLOTH, J)      # she has taken in water

    def heap(s, J, g):
        K = Kit()
        for k in range(74):      # the heap: thick in the middle, spilling fore and aft between the thwarts
            x = max(-.80, min(.58, g.gauss(-.08, .30))); b = max(.05, s.beam(2 * x / s.L) - .13); y = g.uniform(-b, b); top = .13 + .34 * math.exp(-((x + .08) / .30) ** 2) * (1 - (y / .5) ** 2); a = g.uniform(0, PI2); fish(K, (x, y, .10 + (top - .06) * (k / 74) ** .5), (math.cos(a), math.sin(a), g.uniform(-.25, .25)), g.uniform(.22, .31), g.uniform(.80, 1.18), g.uniform(-80, 80))
        K.make(CLOTH, J)

    def pose(s, anim, i, n, d):
        s.tidy(); t = i / n; z = tip = heel = 0.; go = 0
        if anim == 'walk': go = .8
        if s.HURT: heel = -3.5; z = -.05; tip = 1.2
        if anim == 'cast': tip = (.3, -.4, 0, 1.4, .8, .3, 0, 0)[i]
        if anim == 'haul': heel, tip = (0, 0, 0, 0, 0, 0)[i], (.6, 1.0, 1.4, 1.6, .8, .2)[i]
        if anim == 'die': k = i / (n - 1); z = -.52 * ease(k * 1.05); tip = -(3 * ease(k * 2) + 9 * k * k); heel = 14 * ease(k * 1.4)
        loop = anim in ('idle', 'walk'); M = s.rock(d, t if loop else 0, 1.8 if anim == 'idle' else 1.1, .7, z, tip, heel); s.bowl.location = (0, 0, -9)
        wind = Matrix.Rotation(R(45 * d), 3, 'Z') @ Vector((.80, .60, 0)); s.flag(t * (1 if anim == 'idle' else 2) if loop else i / 6, wind + Vector((-.5 if anim == 'walk' else 0, 0, 0)))
        lost = anim == 'die' and i > 1; [setattr(o, 'hide_render', lost) for p in s.pads for o in p.children]
        if not lost: s.old(anim, i, n, t, M); s.young(anim, i, n, t, M)
        s.foam(t if loop else 0, go, .6 if anim != 'die' else 1.3); bpy.context.view_layer.update()

    def sit(s, c, pad, x, q, t, M, row, amp=1.):
        """Seated on the thwart at x, paddling on side q."""
        w = math.sin(PI2 * t); g_, e_, lean, wet = Bachari.stroke(s, t, q, amp) if row else (Vector((.24, q * .12, .74 + .010 * w)), Vector((.50, q * .68, .06)), 8 + 1.5 * w, False)
        c.seat(pe.P(hL=(82, 16), hR=(82, 16), kL=74, kR=74, sp=lean, sy=-q * (14 if row else 6), head=-lean * .5, hy=0), 0); ax = (e_ - g_).normalized(); A, B = ('L', 'R') if q < 0 else ('R', 'L')
        pe.reach(c.J, A, g_, Vector((-.5, q * -.6, .1))); pe.reach(c.J, B, g_ + ax * .52, Vector((-.6, q, -.3))); at = Vector((x, q * .10, .275)); c.set([M @ Matrix.Translation(at)]); pad.matrix_basis = Matrix.Translation(at + g_) @ ax.to_track_quat('X', 'Z').to_matrix().to_4x4()
        if wet: p = s.root.matrix_world.inverted() @ (M @ (at + e_)); r = random.Random(int(t * 80)); s.loose += blobs(s.root, [((p.x + r.uniform(-.09, .05), p.y + r.uniform(-.05, .05), .01), r.uniform(.022, .042), .4) for _ in range(5)])

    def old(s, anim, i, n, t, M):      # the old man aft: paddles, and holds her still while the other fishes
        s.sit(s.crews[1], s.pads[1], -.98, -1, t if anim == 'walk' else (0. if anim == 'die' else .10 * math.sin(PI2 * t)), M, anim == 'walk')

    def young(s, anim, i, n, t, M):
        c, pad = s.crews[0], s.pads[0]; J = c.J; w = math.sin(PI2 * t)
        if anim in ('walk', 'die') and not s.HURT: return s.sit(c, pad, .74, 1, (t + .5) % 1 if anim == 'walk' else 0, M, anim == 'walk')
        pad.matrix_basis = Matrix.Translation((.38, .34, .33)) @ Matrix.Rotation(R(183), 4, 'Z')      # his paddle lies in the boat
        if s.HURT:      # he bales: down with the bowl, up and over the side
            k = .5 - .5 * math.cos(PI2 * t); over = max(0, math.sin(PI2 * t)); low = Vector((.42, -.10 + .02, .02)); high = Vector((.34, -.56, .24)); h = low.lerp(high, k)
            c.seat(pe.P(hL=(86, 20), hR=(86, 20), kL=84, kR=84, sp=40 - 24 * k, sy=-22 * k, head=-10, hy=-14 * k), 0); pe.reach(J, 'R', h + Vector((0, -.05, .05)), Vector((-.5, -.6, 0))); pe.reach(J, 'L', h + Vector((0, .07, .05)), Vector((-.3, .8, 0))); at = Vector((.40, 0, .26)); c.set([M @ Matrix.Translation(at)])
            s.bowl.matrix_basis = Matrix.Translation(at + h) @ Matrix.Rotation(R(100 * max(0, k - .7) / .3), 4, 'X')
            if k > .7: g = random.Random(i); s.loose += blobs(s.hullj, [((.72 + g.uniform(-.06, .06), -.70 - .16 * g.random(), .46 - .42 * g.random()), g.uniform(.016, .032), 1.5) for _ in range(16)], '#c9dfe2')
            return
        if anim == 'idle':      # he sits with the net over his knees and mends it: one hand draws the thread
            c.seat(pe.P(hL=(80, 18), hR=(80, 18), kL=80, kR=80, sp=20, sy=0, head=16, hy=4 * w), 0); at = Vector((.74, 0, .275)); a, b = Vector((.34, .10, .24)), Vector((.33 + .05 * max(0, w), -.09 - .09 * max(0, w), .27 + .12 * max(0, w))); pe.reach(J, 'L', a, Vector((-.3, .8, -.2))); pe.reach(J, 'R', b, Vector((-.4, -.8, -.1))); c.set([M @ Matrix.Translation(at)])
            s.loose.append(web(s.hullj, at + Vector((.32, .02, .23)), at + Vector((.36, .0, 0)), .40, .13, r1=.33, slack=.02, n=16, m=6, th=.013, seed=4)); return
        at = Vector((.86, 0, .10)); ci = s.root.matrix_world.inverted()
        def stand(yaw, a, b, **k): c.stand(pe.P(foot=1, y=0, **k)); pe.reach(J, 'L', a, Vector((-.2, .8, -.3))); pe.reach(J, 'R', b, Vector((-.3, -.8, -.3))); c.set([M @ Matrix.Translation(at) @ Matrix.Rotation(R(yaw), 4, 'Z')])
        FT = dict(gL=(.17, .11, 0), gR=(-.15, -.12, 0), tL=10, tR=40); X0 = CAST; line = lambda a, b, sag=.0: s.loose.append(ropes(s.root, [(a, (Vector(a) + Vector(b)) / 2 - Vector((0, 0, sag))), ((Vector(a) + Vector(b)) / 2 - Vector((0, 0, sag)), b)], .011, '#d9cda4')); hand = lambda p: ci @ (M @ (at + p)); g = random.Random(40 + i)
        ringfoam = lambda r, k, m=26, x=X0: s.loose.extend(blobs(s.root, [((x + r * math.cos(a) * g.uniform(.94, 1.06), r * math.sin(a) * g.uniform(.94, 1.06), .006), g.uniform(.020, .040) * k, .35) for a in np.linspace(0, PI2, m)[:-1] if g.random() < .85]))
        if anim == 'cast':
            if i == 0: a, b = Vector((.30, .06, .92)), Vector((.22, -.20, .78)); stand(0, a, b, sp=8, sy=-14, dz=.03, **FT); s.loose.append(bunch(s.hullj, at + (a + b) / 2, at + Vector((.24, -.10, .20)), .13))
            if i == 1: a, b = Vector((.10, -.22, .92)), Vector((-.16, -.40, .88)); stand(-26, Vector((.14, -.20, .95)), Vector((-.10, -.36, .90)), sp=10, sy=-38, dz=.07, hy=30, **FT); s.loose.append(bunch(s.hullj, at + Vector((-.06, -.34, .92)), at + Vector((-.46, -.56, .48)), .16))
            if i == 2: stand(-4, Vector((.42, .10, 1.10)), Vector((.40, -.16, 1.06)), sp=2, sy=10, dz=.03, **FT); s.loose.append(bunch(s.hullj, at + Vector((.42, -.04, 1.08)), at + Vector((.92, -.16, .86)), .20))
            if i == 3: a, b = Vector((.46, .20, 1.22)), Vector((.50, -.16, 1.24)); stand(6, a, b, sp=14, sy=22, x=.05, dz=.04, **{**FT, 'fR': 22}); p = hand(b); s.loose.append(web(s.root, (1.86, 0, 1.50), (2.12, 0, 0), .40, 1.12, .2, slack=.10)); line(p, (1.86, 0, 1.50))
            if i == 4: a, b = Vector((.40, .24, 1.12)), Vector((.50, -.12, 1.20)); stand(6, a, b, sp=18, sy=24, x=.07, dz=.05, **{**FT, 'fR': 26}); s.loose.append(web(s.root, (2.40, 0, 1.24), (2.62, 0, 0), .76, .74, .4, slack=.08)); line(hand(b), (2.40, 0, 1.24), .06)
            if i == 5: a, b = Vector((.32, .20, .92)), Vector((.48, -.10, 1.02)); stand(4, a, b, sp=16, sy=14, x=.05, dz=.05, **FT); s.loose.append(web(s.root, (X0 - .06, 0, .42), (X0, 0, 0), .88, .035, .5, slack=.02)); line(hand(b), (X0 - .06, 0, .42), .12); ringfoam(.90, 1.3, 34)
            if i == 6: a, b = Vector((.30, .10, .90)), Vector((.42, -.10, .94)); stand(2, a, b, sp=12, sy=6, dz=.04, **FT); s.loose.append(web(s.root, (X0 - .10, 0, .14), (X0, 0, 0), .84, -.10, .5, slack=.0, rim=False)); line(hand(b), (X0 - .10, 0, .14), .16); ringfoam(1.02, 1., 30)
            if i == 7: a, b = Vector((.30, .08, .86)), Vector((.40, -.08, .90)); stand(0, a, b, sp=12, sy=2, dz=.04, **FT); line(hand(b), (X0 - .30, 0, .0), .10); ringfoam(.98, .6, 24); ringfoam(.12, .8, 7, X0 - .30)
        if anim == 'haul':      # hand over hand; the net closes, comes to the bow, is lifted full of fish and shaken out
            far, r = (X0 - .30, 2.45, 2.12, 2.0, 1.72, .5)[i], (0, .52, .34, 0, 0, 0)[i]
            if i < 3:
                s_ = (1, -1, 1)[i]; near_, far_ = Vector((.16, .10 * s_, .72)), Vector((.50, -.06 * s_, .78)); A, B = (near_, far_) if s_ > 0 else (far_, near_); stand(0, A, B, sp=(20, 12, 26)[i], sy=-10 * s_, dz=.07, x=.0, **{**FT, 'gL': (.24, .11, 0), 'tR': 34}); h = hand(far_)
                if r: s.loose.append(web(s.root, (far - .22, 0, .30 + .10 * i), (far, 0, 0), r, .0, .3, slack=.0, n=18, m=5, rim=False)); line(h, (far - .22, 0, .30 + .10 * i), .03); ringfoam(r + .06, 1.1, 22, far)
                else: line(h, (far, 0, 0), .03); ringfoam(.70, .5, 18); ringfoam(.14, 1.0, 8, far)
                near = near_; line(hand(near), h, .02)
            if i == 3: a, b = Vector((.62, .06, .74)), Vector((.60, -.08, .84)); stand(0, a, b, sp=32, sy=0, dz=.10, x=.06, **{**FT, 'gL': (.28, .11, 0)}); s.loose.append(bunch(s.hullj, at + Vector((.62, 0, .80)), at + Vector((1.16, 0, .02)), .30, 16, wet=True)); ringfoam(.34, 1.4, 16, 2.05)
            if i == 4: a, b = Vector((.44, .07, 1.06)), Vector((.42, -.07, 1.14)); stand(0, a, b, sp=2, sy=0, dz=.03, **FT); s.loose.append(bunch(s.hullj, at + Vector((.44, 0, 1.12)), at + Vector((.56, 0, .34)), .27, 18, wet=True)); s.loose.extend(blobs(s.hullj, [((1.44 + g.uniform(-.16, .16), g.uniform(-.16, .16), .20 + .3 * g.random()), g.uniform(.014, .026), 1.6) for _ in range(12)], '#c9dfe2'))
            if i == 5:
                a, b = Vector((.10, .22, .98)), Vector((.14, -.20, .98)); stand(180, Vector((.42, .18, .98)), Vector((.42, -.18, .98)), sp=16, sy=0, dz=.05, **FT); K = Kit(); s.loose.append(bunch(s.hullj, at + Vector((-.42, 0, .98)), at + Vector((-.62, 0, .48)), .20, 3, wet=True)); [fish(K, (-.02 + g.uniform(-.24, .30), g.uniform(-.2, .2), .28 + .30 * g.random()), (g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-.5, .5)), .25, 1.1, g.uniform(0, 180)) for _ in range(13)]; s.loose.append(K.make(CLOTH, s.hullj))


class Laden(Fisher): LOAD = True
class Hurt(Fisher): HURT = True


class Shoal(Boat):
    """Fish just under the surface, circling: the place where the boat fishes. shoal: many; shoal_low: nearly fished out. Eight pictures that go round."""
    L = 2.; MANY = True
    def beam(s, u): return .5
    def build(s): s.crews = []
    def pose(s, anim, i, n, d):
        s.tidy(); t = i / n; K = Kit(); s.root.matrix_basis = Matrix.Identity(4); P = []
        rings_ = ((.30, 5, 1, .0), (.62, 9, 1, .4), (.93, 12, 1, .1)) if s.MANY else ((.55, 4, 1, .2),)
        for r, m, way, ph in rings_:      # each fish swims on to the place of the one before it, so the eight pictures close
            for k in range(m):
                a = PI2 * (k + t) / m + ph; w = 1 + .14 * math.sin(3 * a + ph * 9); p = Vector((r * w * 1.12 * math.cos(a), r * w * .92 * math.sin(a), .03)); wag = .22 * math.sin(PI2 * (2 * t + k * .37 * 0)); h = a + math.pi / 2 + wag; fish(K, p, (math.cos(h), math.sin(h), 0), .30 + .05 * math.sin(a * 2 + r * 5), 1.0 + .16 * math.sin(a * 2 + 1.), 38, back='#3a5862', side='#93aab2')
        o = K.make(CLOTH, s.root); s.loose.append(o); o['earth'] = 1; g = random.Random(5)
        for x, y, born in ((.42, -.34, .0), (-.50, .28, .45), (.05, .66, .7)) if s.MANY else ((.2, -.2, .1),):      # rings on the surface where one has touched it
            a = (t - born) % 1; r = .06 + .26 * a
            if a < .8: P += [((x + r * math.cos(w) * 1.05, y + r * math.sin(w), .05), .030 * (1 - .8 * a), .3) for w in np.linspace(0, PI2, 17)[:-1] if g.random() < .9]
        if s.MANY and 1 <= i <= 4:      # one leaps
            q = (i - 1) / 3; K = Kit(); fish(K, (-.34 + .62 * q, -.52, .08 + .42 * math.sin(math.pi * q)), (1, 0, 1.3 - 2.6 * q), .34, 1.25, 20); s.loose.append(K.make(CLOTH, s.root)); P += [((-.34 + .62 * e + random.Random(i * 7 + k).uniform(-.08, .08), -.52 + random.Random(i * 9 + k).uniform(-.05, .05), .05), .032, .8) for e in ((0,) if q < .5 else (1,)) for k in range(6)]
        s.loose += blobs(s.root, P); bpy.context.view_layer.update()


class Few(Shoal): MANY = False


def under(name):
    """The pictures of the shoal: what is under water is seen through it, foam and the leaping fish are clear."""
    z = np.load(os.path.join(OUT, name + '_0.npz')); fr = [z[k] for k in sorted(z.files, key=int)]; pal = core.palette_of([(a[..., :3], a[..., 3] >= .5) for a in fr], 32); ims = []
    for a in fr:
        v = np.array(core.sprite(a[..., :3].copy(), a[..., 3] >= .5, a[..., 4] * 0, pal)); L = v[..., :3].astype(float) @ np.array([.3, .59, .11]); on = v[..., 3] > 0; v[..., 3] = np.where(on, np.where(L > 196, 220, np.where(L > 120, 165, 125)), 0); ims.append(v)
    al = np.max([v[..., 3] for v in ims], 0); ys, xs = np.nonzero(al); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; w, h = x1 - x0, y1 - y0; o = Image.new('RGBA', (int(w) * len(ims), int(h))); [o.paste(Image.fromarray(v[y0:y1, x0:x1]), (int(k * w), 0)) for k, v in enumerate(ims)]
    save_png(o, os.path.join(OUT, name + '.png')); json.dump({'group': 'effects', 'entry': dict(file=name + '.png', pixel=DENS, cols=len(ims), n=len(ims), w=int(w), h=int(h), ax=int(px.SAX - x0), ay=int(px.SAY - y0))}, open(os.path.join(OUT, name + '.json'), 'w')); print(name, o.size)


KINDS = dict(fisher=Fisher, fisher_laden=Laden, fisher_hurt=Hurt, shoal=Shoal, shoal_low=Few); GO = [('idle', 4, '', None), ('walk', 8, '', None)]
px.SETS['fisher'] = GO + [('cast', 8, '', None), ('haul', 6, '', None), ('die', 8, '', None)]; px.SETS['fisher_laden'] = px.SETS['fisher_hurt'] = GO; px.SETS['shoal'] = px.SETS['shoal_low'] = [('walk', 8, '', None)]
FRAMES = dict(fisher=(480, 400, 240, 235), fisher_laden=(300, 270, 150, 165), fisher_hurt=(300, 270, 150, 165), shoal=(240, 180, 120, 100), shoal_low=(240, 180, 120, 100)); TRY = dict(fisher='0,6,13,15,16,17,20,21,22,23,29', fisher_laden='6', fisher_hurt='0,2', shoal='0,2', shoal_low='0')
if __name__ == '__main__':
    kind = WANT[1] if WANT[0] == 'sheet' else WANT[0]; px.MOUNTED = (*px.MOUNTED, kind); px.Mounted = KINDS[kind]; px.SIZE = .75; px.SW, px.SH, px.SAX, px.SAY = core.fit(*FRAMES[kind])
    if WANT[0] == 'sheet': light(kind, float(os.environ.get('COARSE', 1)), {})
    elif kind.startswith('shoal'): px.SIZE = 1.; px.render_dir(kind, 0); under(kind)
    else:
        if len(WANT) > 2: os.environ.setdefault('FR', TRY[kind])
        px.render_dir(kind, int(WANT[1]))
    print('done', ':'.join(WANT))
    if os.path.exists(px.TMP): os.remove(px.TMP)
