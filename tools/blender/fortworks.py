"""What a fort gains from the book of statecraft, and the great gun of Bijapur. See kit.py for how to run.

beamup_x, beammid_x, beamdown_x (and _y): the falling beam (vishvasaghati), a spiked log on two ropes before the way through a gate; laid over the picture of the gate,
same anchor, so it serves every age. waterengine: the machine against fire (parjanyaka), a vat with a pump and a long bronze spout; waterjet0 to 3: its jet, laid over it
with the same anchor (all of them also with _y, looking the other way). malik<k>: Malik-i-Maidan,
cast in 1549, on its bastion, looking in one of eight directions (k as for the figures).
No machine of the book survives and it gives no drawing: the first two shapes are ours. The great gun still stands; its lion head is made freely after descriptions,
and the elephant between the jaws is left out."""
from kit import *
import bpy
import bld_hall as H, bld_military as M, houses as D, age3 as T3, age4 as T4, age4_war as W4
from bld_hall import PI2
R = math.radians
IRON = lambda: mat('#4d4a4c', .5, .5, noise=.15, scale=12)
OAK = lambda: mat('#7a4a2b', .75, noise=.28, scale=11, grain=(.4, 4, 4), bump=.3)
BRZ = lambda: mat('#a9793a', .38, .55, noise=.12, scale=9)
OLDB = lambda: mat('#7c6440', .42, .5, noise=.22, scale=7)           # bronze that has stood in the rain
ROPE = lambda: mat('#d8b878', .9, noise=.2, scale=40)


def turned(prof, m, parent=None, seg=28, wob=None, smooth=True):
    """A turned body along X: prof lists (x, radius)."""
    V = [(x, r * math.cos(PI2 * s / seg), r * math.sin(PI2 * s / seg)) for x, r in prof for s in range(seg)]
    F = [(i * seg + s, (i + 1) * seg + s, (i + 1) * seg + (s + 1) % seg, i * seg + (s + 1) % seg) for i in range(len(prof) - 1) for s in range(seg)]
    return mesh(V, F, m, parent, smooth=smooth)


def beam(at):
    """at: 0 raised, 1 half way down, 2 on the ground."""
    down = at == 2; U = .60; J = joint(None, (0, -.50, (1.12 + U, .90, .13)[at]));      # U: the gates are higher since 26 December (walls.py: E1 ... E3), and the beam hangs higher with them J.rotation_euler = (0, R((0, -5, 2)[at]), R(3.5) if down else 0)
    turned([(-.84, .0), (-.84, .105), (-.80, .125), (.80, .118), (.84, .10), (.84, .0)], OAK(), J, 12, smooth=False)
    for x in (-.70, -.30, .30, .70): turned([(x - .035, .124), (x - .035, .138), (x + .035, .138), (x + .035, .124)], IRON(), J, 14)
    n = 0
    for x in (-.58, -.44, -.14, 0, .14, .44, .58):      # spikes below and before
        for a in (-90, -150, -30) if not down else (-150, 150, 90, 30):
            a += 9 * (n % 3 - 1); n += 1; c, s = math.cos(R(a)), math.sin(R(a)); rod((x, .11 * c, .11 * s), (x, .24 * c, .24 * s), .024, IRON(), J, r2=.003, seg=6)
    for x in (-.50, .50):
        for k in range(3): tube([(x - .03 + k * .03, .135 * math.cos(g), .135 * math.sin(g)) for g in (PI2 * i / 12 for i in range(12))], .015, ROPE(), J, closed=True, seg=5)
        # a bracket with a wheel holds the rope
        rod((x, -.20, 1.66 + U), (x, -.60, 1.66 + U), .045, OAK(), seg=8); rod((x, -.26, 1.44 + U), (x, -.52, 1.64 + U), .032, OAK(), seg=8)
        W_ = joint(None, (x, -.50, 1.60 + U)); turned([(-.025, .0), (-.025, .075), (0, .055), (.025, .075), (.025, .0)], BRZ(), W_, 16)
        if at == 1:      # the ropes run out and whip
            for e in (-1, 1): tube([(x + e * .012, -.50 + e * .07, 1.60 + U), (x + .05 * e, -.52 + e * .07, 1.80), (x - .04 * e, -.50 + e * .05, 1.40), (x + e * .012, -.50 + e * .05, 1.00)], .014, ROPE(), seg=6)
        elif not down:
            for e in (-1, 1): rod((x + e * .012, -.50 + e * .07, 1.60 + U), (x + e * .012, -.50 + e * .05, 1.22 + U), .014, ROPE(), seg=6)
        else: tube([(x, -.57, 1.60 + U), (x + .01, -.58, 1.75), (x + .03, -.56, 1.30), (x + .01, -.57, .98)], .014, ROPE(), seg=6); tube([(x, -.63, .24), (x + .07, -.74, .10), (x + .18, -.80, .02), (x + .10, -.92, .02), (x - .04, -.86, .02)], .014, ROPE(), seg=6)
    if down:      # dust-dry earth thrown up where it struck
        for _ in range(34): g = rnd.uniform(-1, 1); ball(rnd.uniform(.015, .045), mat(rnd.choice(('#9a6c42', '#b98a58', '#7a5232')), 1), None, (g * .85, -.50 + rnd.choice((-1, 1)) * rnd.uniform(.17, .34), .01), (1.3, 1, .6), seg=7)
        bpy.context.view_layer.update()      # the brackets hang on the gate: their shadow would lie alone on the ground
        for o in bpy.data.objects:
            if o.type == 'MESH' and min((o.matrix_world @ __import__('mathutils').Vector(q)).z for q in o.bound_box) > .8: o.visible_shadow = False


def waterengine():
    S = T3.Stone(); S.lathe(0, 0, 0, [(0, .46), (.05, .47), (.10, .45), (.12, .43)], T3.GRAN, 16); T = .72
    for k in range(18):      # staves of the vat
        a, b = PI2 * k / 18, PI2 * (k + .94) / 18; m = mat(('#8a5a34', '#7a4d2c', '#96653c')[k % 3], .75, noise=.25, scale=12, grain=(4, 4, .5)); q = lambda g, r, z: (r * math.cos(g), r * math.sin(g), z)
        mesh([q(g, r, z) for z, r1, r0 in ((.12, .37, .33), (T, .42, .375)) for g, r in ((a, r1), (b, r1), (b, r0), (a, r0))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], m, smooth=False)
    for z, r in ((.20, .379), (.42, .397), (.64, .416)): tube([(r * math.cos(g), r * math.sin(g), z) for g in (PI2 * i / 32 for i in range(32))], .020, mat('#ff00ff', .7) if z == .42 else IRON(), closed=True, seg=6)
    mesh([(0, 0, T - .10)] + [(.385 * math.cos(PI2 * k / 28), .385 * math.sin(PI2 * k / 28), T - .10) for k in range(28)], [(0, 1 + k, 1 + (k + 1) % 28) for k in range(28)], mat('#4e8fa0', .12), smooth=False)
    for y in (-.15, .15): rod((0, y, .3), (0, y, T + .12), .072, BRZ(), seg=16); rod((0, y, T + .10), (0, y, T + .14), .088, BRZ(), seg=16); rod((0, y, T + .12), (0, y, T + (.40 if y > 0 else .26)), .017, IRON(), seg=8)
    for x in (-.10, .10): rod((x, 0, T - .1), (x, 0, T + .40), .034, OAK(), seg=8)
    rod((-.15, 0, T + .33), (.15, 0, T + .33), .022, IRON(), seg=8); s = .23; L = .66
    rod((0, -L, T + .33 - s * L * 1.3), (0, L, T + .33 + s * L * 1.3), .036, OAK(), seg=8)      # the rocking beam, a cross bar for two men at either end
    for e in (-1, 1): rod((-.24, e * L, T + .33 + e * s * L * 1.3), (.24, e * L, T + .33 + e * s * L * 1.3), .026, mat('#d9bd72', .6), seg=8)
    # the spout, on a swivel, with a mouth like an opening bud
    rod((.24, 0, T - .1), (.24, 0, T + .50), .046, BRZ(), seg=14); ball(.075, BRZ(), None, (.24, 0, T + .52), seg=14); P = [(.24 + .72 * u, -.10 * u, T + .52 + .62 * u - .16 * u * u) for u in (0, .25, .5, .75, 1.)]
    for k in range(4): rod(P[k], P[k + 1], .050 - .006 * k, BRZ(), r2=.044 - .006 * k, seg=14); ball(.052 - .006 * k, mat('#d9a83e', .35, .5), None, P[k + 1], (1, 1, 1), seg=12)
    d = (Vector(P[4]) - Vector(P[3])).normalized(); rod(P[4], Vector(P[4]) + d * .09, .028, BRZ(), r2=.060, seg=14); rod(Vector(P[4]) + d * .088, Vector(P[4]) + d * .092, .046, mat('#1c1a18', 1), seg=14)
    D.pot(-.40, -.44, .8, '#a8502c'); D.pot(-.16, -.54, .62, '#b75e36')
    for x, y in ((.26, -.50), (.46, -.36)):      # leather buckets
        rod((x, y, .0), (x, y, .17), .066, mat('#6a4228', .7, noise=.2), r2=.088, seg=12); rod((x, y, .165), (x, y, .172), .076, mat('#4e8fa0', .15), seg=12); tube([(x + .085 * math.cos(g), y, .17 + .10 * math.sin(g)) for g in (math.pi * i / 8 for i in range(9))], .009, ROPE(), seg=5)
    S.done()


def waterjet(k):
    """The jet in one of four moments: a rope of water that breaks into drops, and where it strikes it splashes. Solid drops, nothing half seen."""
    C = [mat(c, .25) for c in ('#5f9fbc', '#9fd0e2', '#e9f7fb')]; a = Vector((1.05, -.115, 1.77)); q = k / 4; end = 1.50; g = np.random.RandomState(20 + k)
    P = lambda u: a + Vector((end * u, -.16 * u, .62 * u - 1.55 * u * u))
    n = 46
    for i in range(n):
        u = i / n; lump = .5 + .5 * math.sin(PI2 * (u * 5 - q)); s = (.030 + .022 * u) * (.72 + .55 * lump); v = P(u)
        if u < .72 or lump > .35: rod(v, P(u + 1.15 / n), s, C[1 if lump < .7 else 2], seg=8); i % 2 or rod(v + Vector((0, 0, -s * .6)), P(u + 1.1 / n) + Vector((0, 0, -s * .6)), s * .72, C[0], seg=7)
        if u > .35 and g.rand() < .8: d = P(u) + Vector((g.normal() * .02, g.normal() * .05 * u, -abs(g.normal()) * .10 * u - .03)); ball(g.uniform(.012, .026), C[g.randint(3)], None, d, (1.3, 1, 1), seg=7)
    e = P(1.); T = q
    for i in range(30):      # the splash: two waves of drops, one rising while the other falls
        t = (T + (i % 2) * .5) % 1; w = PI2 * i / 30 * 2.4; v = .34 * (.6 + .5 * g.rand()); ball(.030 * (1 - .55 * t) * g.uniform(.7, 1.2), C[i % 3], None, e + Vector((v * t * math.cos(w), v * t * math.sin(w), .55 * t * (.6 + .6 * g.rand()) - .72 * t * t)), seg=7)


def lion(J, x):
    """The muzzle: a lion's head with wide jaws, the bore between them; x is where the neck begins."""
    G, B, D_ = BRZ(), OLDB(), mat('#171310', 1); gold = mat('#dca744', .32, .6)
    for row, (n, r, l, lean) in enumerate(((22, .42, .26, .16), (20, .435, .24, .10), (18, .43, .20, .05))):      # locks of the mane, three rows laid backwards
        for k in range(n):
            a = PI2 * (k + .5 * (row % 2)) / n; c, s = math.cos(a), math.sin(a); q = x + .06 + row * .10; h = Vector((q, r * c, r * s)); t = Vector((q - l, (r + lean * .55) * c, (r + lean * .55) * s)); m = Vector((q - l * .5, (r + .075) * c, (r + .075) * s))
            rod(h, m, .058, (B, G)[(k + row) % 2], J, r2=.060, seg=8); rod(m, t, .060, (B, G)[(k + row) % 2], J, r2=.010, seg=8)
    turned([(x - .05, .40), (x + .10, .43), (x + .28, .42), (x + .40, .375), (x + .42, .34)], G, J)
    turned([(x + .419, .345), (x + .421, .20)], D_, J); turned([(x + .40, .215), (x + .47, .215), (x + .47, .175), (x + .40, .175)], gold, J)      # the bore in its ring
    for u in range(9):      # upper jaw and lower jaw, arches of bronze that stand out before the bore
        for up, reach, th in ((1, .30, .105), (-1, .20, .085)):
            g = R(90 + (u - 4) * 15) * up; w = math.cos((u - 4) / 4 * 1.15); o = (.325 * math.cos(g), .325 * math.sin(g)); e = (.30 * math.cos(g), .30 * math.sin(g) + up * (.05 if up > 0 else .02)); rod((x + .32, *o), (x + .40 + reach * w, *e), th, G, J, r2=th * .74, seg=10)
    for up, reach, th in ((1, .30, .080), (-1, .20, .064)):      # the lips in one line
        L = []
        for i in range(21): q = -4 + .4 * i; g = R(90 + q * 15) * up; w = math.cos(q / 4 * 1.15); L.append((x + .40 + reach * w, .30 * math.cos(g), .30 * math.sin(g) + up * (.05 if up > 0 else .02)))
        tube(L, th, G, J, seg=10); [ball(th, G, J, L[k], seg=10) for k in (0, -1)]
    I = mat('#f2e6cc', .5)
    for up, reach in ((1, .28), (-1, .19)):      # teeth
        for g in (-52, -34, -17, 0, 17, 34, 52):
            a = R(90 + g) * up; big = abs(g) == 34; w = math.cos(g / 60 * 1.15); p = Vector((x + .40 + reach * w, .245 * math.cos(a), .245 * math.sin(a) + up * .03)); rod(p, p + Vector((.015, -.02 * math.cos(a), -up * (.15 if big else .07))), .034 if big else .026, I, J, r2=.004, seg=7)
    ball(.105, G, J, (x + .70, 0, .425), (.8, 1.35, .75), seg=14); ball(.05, B, J, (x + .765, 0, .45), (.7, 1.5, .8), seg=10)       # nose
    rod((x + .30, 0, .47), (x + .68, 0, .45), .10, G, J, r2=.075, seg=12)
    for e in (-1, 1):
        ball(.088, G, J, (x + .42, e * .20, .44), (1, 1, .9), seg=12); ball(.060, I, J, (x + .475, e * .215, .455), seg=12); ball(.034, D_, J, (x + .520, e * .228, .462), seg=10)
        tube([(x + .34, e * .33, .47), (x + .44, e * .24, .545), (x + .53, e * .13, .52)], .034, B, J, seg=8)       # brow
        ball(.11, G, J, (x + .22, e * .30, .50), (.55, .9, 1.1), rot=(R(-e * 28), 0, 0), seg=12); ball(.065, D_, J, (x + .262, e * .305, .51), (.4, .8, 1.), rot=(R(-e * 28), 0, 0), seg=10)      # ears
        for k in range(3): tube([(x + .66, e * .10, .40 - k * .03), (x + .62, e * .24, .40 - k * .055), (x + .52, e * .36, .37 - k * .08)], .013, gold, J, seg=5)      # whiskers


def malik(k):
    """The great gun on its round bastion. The bastion is one tall drum with a stair at its back; the gun lies on a turning bed of timber."""
    def go():
        S = T4.yard(1.40, 1.40); T = 1.02; r = lambda z: 1.10 + .16 * max(0, 1 - z / .9) ** 1.4; W4.drum(S, 0, 0, r, .05, T, .165, foot=2, bl=.30); W4.hoop(S, 0, 0, .04, 1.25, .10, W4.GREY, 40); W4.hoop(S, 0, 0, .60, r(.6), .05, W4.MARB, 40, .025)
        for q in range(34): a = PI2 * q / 34; [S.add((1.10 + j * .055) * math.cos(a), (1.10 + j * .055) * math.sin(a), T - .20 + j * .08, .14, .07, .075, W4.RED, math.degrees(a)) for j in range(2)]
        W4.slab(S, 0, 0, [(T, 1.17), (T + .03, 1.21), (T + .09, 1.19)], W4.MARB, 28); W4.slab(S, 0, 0, [(T + .06, 1.14), (T + .10, 1.14)], W4.ROSE, 24); z = T + .10
        for q in range(26): a = PI2 * q / 26; S.lathe(1.12 * math.cos(a), 1.12 * math.sin(a), z, [(0, .105), (.13, .105), (.20, .07), (.24, .015)], W4.RED, 8)      # low merlons: the gun looks over them
        H.cloth(-.03, -1.27, T - .04, .40, .80, tail=.16); H.cloth(1.27, .03, T - .04, .40, .80, 'y', tail=.16); p = T4.P4('S', 0, -.86)
        a = -45 - 45 * (k - 1); B = joint(None, (0, 0, z)); B.rotation_euler = (0, 0, R(a)); o = OAK()
        W4.slab(S, 0, 0, [(z - .01, .30), (z + .06, .30)], W4.GREY, 18)
        for e in (-1, 1): box(1.70, .17, .20, (-.25, e * .29, .16), o, B); box(.42, .15, .22, (.18, e * .30, .35), o, B); box(.40, .15, .15, (-.72, e * .29, .32), o, B); [box(.06, .19, .22, (x, e * .29, .16), IRON(), B) for x in (-.95, -.45, .10, .48)]
        for x in (-.90, -.30, .42): box(.13, .56, .12, (x, 0, .12), o, B)
        J = joint(B, (.16, 0, .71)); J.rotation_euler = (0, R(-3), 0); J.scale = (1.17, 1.10, 1.10); m = OLDB(); g = BRZ()
        turned([(-1.24, .0), (-1.24, .11), (-1.17, .15), (-1.13, .10), (-1.10, .24), (-1.06, .38), (-.98, .42), (.10, .385), (.62, .37)], m, J, 36)
        for x, q in ((-1.0, .42), (-.62, .41), (-.22, .398), (.18, .385), (.50, .374)): turned([(x - .05, q), (x - .04, q + .035), (x - .015, q + .02), (x + .015, q + .02), (x + .04, q + .035), (x + .05, q)], g, J, 36)
        for s in range(20): b = PI2 * s / 20; ball(.030, g, J, (-.42, .418 * math.cos(b), .418 * math.sin(b)), (1.3, 1, 1), seg=8); ball(.028, g, J, (.34, .392 * math.cos(b), .392 * math.sin(b)), (1.3, 1, 1), seg=8)
        for x in (-.72, .02):      # rings to lift it by
            for e in (-1, 1): tube([(x + .10 * math.cos(b), e * .16, .42 + .085 * abs(math.sin(b))) for b in (math.pi * i / 8 for i in range(9))], .026, g, J, seg=7)
        box(.16, .13, .02, (-.92, 0, .43), g, J); ball(.022, mat('#171310', 1), J, (-.92, 0, .445), seg=8); lion(J, .60)
        for q in J.children_recursive: q['gun'] = 1      # hurt.py: it falls in one piece
        for b, d in ((R(a + 145), .80), (R(a + 215), .80)):      # stone balls and powder at hand
            x, y = d * math.cos(b), d * math.sin(b); [S.ball(x + u, y + v, z + .10 + w, .10, .10, .10, W4.GREY, 1., 12) for u, v, w in ((0, 0, 0), (.19, .03, 0), (.08, .17, 0), (.09, .07, .15))]
        W4.keg(1.24, -1.24); W4.keg(1.06, -1.33, .85); S.done()
    return go


THINGS = dict(waterengine=dict(fn=waterengine, size=1, up=150, side=150, colours=80), **{'malik%d' % k: dict(fn=malik(k), size=3, up=230, side=200, colours=90) for k in range(8)})
MIRROR = __import__('walls').mirrored
for at, n in enumerate(('beamup', 'beammid', 'beamdown')): b = dict(size=2, up=214, side=150, colours=60, flat=at < 2); THINGS[n + '_x'] = dict(b, fn=lambda at=at: beam(at)); THINGS[n + '_y'] = dict(b, fn=MIRROR(lambda at=at: beam(at)))
THINGS['waterengine_y'] = dict(THINGS['waterengine'], fn=MIRROR(waterengine))
for k in range(4): b = dict(size=2, up=230, side=200, colours=24, flat=True); THINGS['waterjet%d' % k] = dict(b, fn=lambda k=k: waterjet(k)); THINGS['waterjet%d_y' % k] = dict(b, fn=MIRROR(lambda k=k: waterjet(k)))
if __name__ == '__main__': run(THINGS)
