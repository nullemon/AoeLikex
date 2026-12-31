"""The Siege Yard, where engines and guns are made: an open work yard under a deep roof, a half-built stone thrower with its long arm
raised high above the roof, a wheel, round stones, rope, beams on trestles and a small forge. From the fourth age a bronze gun lies on a
cradle beside the thrower. Four ages: siegeyard, siegeyard_a2, _a3, _a4. No animals: that is how it is told from the stable and the
elephant yard. The shapes are ours. See kit.py for how to run."""
from kit import *
import kit, bld_hall as H, bld_military as M, bld_animals as A, houses as D, age2 as T2, age3 as T3, age4 as T4, age4_war as T5
from bld_hall import PI2

AGE = 4 if WHAT.endswith('_a4') else 3 if WHAT.endswith('_a3') else 2 if WHAT.endswith('_a2') else 1
IRON = lambda: mat('#4b4a50', .45, .55)
ROPE = lambda: mat('#c9a466', .95, noise=.25, scale=30)
BAMBOO = ['#b89a58', '#a8894a', '#c6aa68']
TIMBER = ['#7d5230', '#6d4526', '#8a5a32']
BALL = ['#9d9484', '#8b8275', '#aca393']


def timber(k=0):
    return mat((BAMBOO if AGE == 1 else TIMBER)[k % 3], .85, noise=.3, scale=14, bump=.5, grain=(3, 3, .5))


def beam(a, b, r, J=None, k=0, r2=None):
    """A squared or round timber; in the first age bamboo with its knots and rope at both ends."""
    a, b = Vector(a), Vector(b); rod(a, b, r, timber(k), J, r2=r2, seg=10 if AGE == 1 else 8)
    if AGE == 1:
        n = max(2, round((b - a).length / .28))
        for i in range(1, n): p = a.lerp(b, i / n); d = (b - a).normalized() * .012; rod(p - d, p + d, r * 1.12, mat('#8b6e38', .9), J, seg=10)


def bind(p, r, J=None, d=(0, 1, 0)):
    """A lashing of rope (first age) or an iron band (later) round a joint."""
    p = Vector(p); d = Vector(d).normalized()
    for i in (-1, 0, 1): q = p + d * i * .028; rod(q - d * .011, q + d * .011, r, ROPE() if AGE == 1 else IRON(), J, seg=10)


def stones(x, y, n=4, r=.105, J=None):
    """Round throwing stones piled in courses."""
    for c in range(n):
        m = n - c; z = r * .85 + c * r * 1.45
        for i in range(m):
            for j in range(m):
                if m > 2 and (i, j) == (m - 1, 0) and c == 0: continue
                ball(r * rnd.uniform(.93, 1.04), mat(rnd.choice(BALL), .92, noise=.25, scale=18, bump=.6), J, (x + (i - (m - 1) / 2) * r * 1.9, y + (j - (m - 1) / 2) * r * 1.9, z), seg=12)
    ball(r, mat(BALL[0], .92, noise=.25, scale=18, bump=.6), J, (x + n * r * 1.25, y - n * r * .55, r * .85), seg=12)


def coil(x, y, z, r=.19, n=4):
    """A coil of thick rope with its end running off."""
    for k in range(n): tube(ringpts(r - (k % 2) * .012, r - (k % 2) * .012, z + .026 + k * .046, n=26, cx=x, cy=y), .027, ROPE(), closed=True)
    tube(ringpts(r * .55, r * .55, z + .03, n=20, cx=x, cy=y), .024, ROPE(), closed=True)
    tube([(x + r, y, z + n * .045), (x + r + .14, y - .09, z + .05), (x + r + .32, y - .05, z + .028)], .022, ROPE())


def wheel(x, y, z, r, turn, lean):
    """A great wheel: felloes, hub and spokes; iron tyre after the first age."""
    J = M.turned((x, y, z), (lean, 0, turn)); tube(ringpts(r, r, 0, n=32), .055, timber(1), J, closed=True)
    if AGE > 1: tube(ringpts(r + .045, r + .045, 0, n=32), .022, IRON(), J, closed=True)
    for k in range(10): a = PI2 * k / 10; rod((0, 0, 0), (r * math.cos(a), r * math.sin(a), 0), .026, timber(k), J, seg=6)
    rod((0, 0, -.10), (0, 0, .10), .085, timber(2), J, seg=12); rod((0, 0, .10), (0, 0, .13), .04, IRON(), J, seg=10)


def trestles(x, y, turn, z=.02):
    """Two trestles with squared beams laid across them, shavings below."""
    J = M.turned((x, y, z), (0, 0, turn))
    for u in (-.42, .42):
        for s in (-1, 1):
            for q in (-1, 1): beam((u + q * .07, s * .24, 0), (u, s * .20, .40), .026, J, 1)
        beam((u, -.30, .42), (u, .30, .42), .038, J, 2)
    for k, v in enumerate((-.15, .03, .20)):
        if AGE == 1: beam((-.66 - .05 * k, v, .51), (.68 + .04 * k, v, .51), .055, J, k)
        else: box(1.34 + .07 * k, .13, .10, (.01 * k, v, .51), timber(k), J)
    box(.16, .09, .07, (.20, .03, .60), timber(2), J); rod((.20, .03, .60), (.34, -.12, .66), .014, IRON(), J, seg=6)
    A.litter(x - .55, x + .55, y - .40, y + .30, 90, .02, ['#e2c58c', '#d3b274', '#c49f62'])


def forge(x, y, z=.02):
    """A clay hearth with glowing embers, its hood stone, bellows of skin and an anvil on a block."""
    clay = mat({1: '#9a6238', 2: '#8e4a2e', 3: '#8a7d6c', 4: '#8a4638'}[AGE], .95, noise=.2, scale=12, bump=.6)
    loft([(0, .30, .26), (.28, .27, .23), (.34, .28, .24)], clay, None, (x, y, z), sq=3.5, sub=2)
    box(.40, .10, .36, (x - .02, y + .25, z + .50), clay); box(.30, .12, .06, (x - .02, y + .24, z + .71), clay)
    box(.34, .28, .02, (x, y - .01, z + .345), mat('#2a1a14', 1))
    for i in range(34):
        a, q = rnd.uniform(0, PI2), rnd.random() ** .5; ball(rnd.uniform(.022, .042), mat(rnd.choice(['#ffb02a', '#ff7a18', '#ffd45a', '#c4380c', '#3a2420']), 1), None, (x + .14 * q * math.cos(a), y - .02 + .11 * q * math.sin(a), z + .37), seg=8)
    for k in range(3): loft([(0, .012, .012), (.07, .040, .030), (.15 - .02 * k, .006, .006)], mat(['#ffb22c', '#ffdc6a', '#ff8a1c'][k], 1), None, (x - .07 + .07 * k, y - .02 + .03 * (k % 2), z + .37), seg=8, sub=3)
    J = M.turned((x + .42, y - .02, z + .12), (0, -8, 0)); loft([(0, .11, .15), (.06, .13, .17), (.14, .09, .12)], mat('#8a5c38', .7, noise=.2, scale=14, bump=.5), J, sq=2.6, sub=3); box(.24, .30, .025, (0, 0, .15), timber(1), J); rod((-.10, 0, .02), (-.26, 0, .14), .022, IRON(), J, seg=8)
    rod((x - .02, y - .50, z), (x - .02, y - .50, z + .22), .10, timber(2), seg=12); box(.26, .11, .08, (x - .02, y - .50, z + .26), IRON()); rod((x + .11, y - .50, z + .27), (x + .21, y - .50, z + .27), .03, IRON(), r2=.008, seg=8)
    rod((x + .03, y - .54, z + .32), (x + .22, y - .66, z + .06), .017, timber(0), seg=6); box(.10, .06, .06, (x + .02, y - .53, z + .33), IRON(), rot=(0, 0, -32))


def thrower(x, y, turn, z=.02):
    """The stone thrower, not yet finished: sledge, two braced frames, axle and the long arm raised; one brace is still to be fitted."""
    J = M.turned((x, y, z), (0, 0, turn)); top = 1.46; a = R(54); d = Vector((math.cos(a), 0, math.sin(a))); P = Vector((0, 0, top))
    for s in (-1, 1):
        beam((-1.02, s * .44, .09), (1.02, s * .44, .09), .085, J, 0); beam((-.68, s * .44, .12), (0, s * .36, top + .05), .068, J, 1); beam((.68, s * .44, .12), (0, s * .36, top + .05), .068, J, 2)
        bind((0, s * .365, top - .03), .085, J, (0, 0, 1)); [bind((u, s * .44, .11), .098, J, (1, 0, 0)) for u in (-.68, .68)]
    for u in (-.92, -.22, .92): beam((u, -.54, .17), (u, .54, .17), .055, J, 1)
    beam((-.40, -.42, .72), (.40, -.42, .72), .042, J, 2); beam((-.40, .42, .72), (.40, .42, .72), .042, J, 2); beam((.36, -.42, .76), (.36, .42, .76), .036, J, 0)     # the other cross piece is not yet in
    rod((0, -.52, top), (0, .52, top), .062, timber(2), J, seg=12); [bind((0, s * .48, top), .082, J) for s in (-1, 1)]
    A_, B_ = P - d * .82, P + d * 2.62; beam(A_, P, .105, J, 0, r2=.100); beam(P, B_, .100, J, 0, r2=.045)
    for t in (.14, .5, .95, 1.5, 2.05): bind(P + d * t, .112 - t * .028, J, d)
    for s in (-1, 1): rod(P + d * .95 + Vector((0, s * .06, 0)), P + Vector((.03, s * .02, 0)) - d * .55, .016, ROPE(), J, seg=6)
    if AGE < 3:      # pulled by men: a bar at the short end with ropes hanging from it
        beam(A_ + Vector((0, -.46, 0)), A_ + Vector((0, .46, 0)), .045, J, 1)
        for i, v in enumerate((-.42, -.21, .0, .21, .42)):
            q = A_ + Vector((0, v, 0)); tube([q, q + Vector((-.05 - .02 * (i % 2), 0, -.34)), Vector((q.x - .12 - .03 * (i % 3), v * 1.15, .06)), Vector((q.x - .34, v * 1.3 + .05 * (i % 2), .025))], .017, ROPE(), J)
    else:            # a weight box of planks, half filled
        for s in (-1, 1): rod(A_ + Vector((0, s * .22, 0)), A_ + Vector((0, s * .27, -.34)), .028, IRON() , J, seg=8)
        c = A_ + Vector((0, 0, -.56))
        box(.50, .56, .05, (c.x, c.y, c.z - .20), timber(1), J)
        for s in (-1, 1):
            for k in range(3): box(.50, .045, .115, (c.x, c.y + s * .29, c.z - .12 + .125 * k), timber(k), J); box(.045, .54, .115, (c.x + s * .25, c.y, c.z - .12 + .125 * k), timber(k + 1), J) if k < 2 or s < 0 else None
            for q in (-1, 1): box(.055, .055, .46, (c.x + s * .25, c.y + q * .29, c.z), IRON(), J)
        rnd2 = [(-.13, -.14), (.10, -.12), (-.10, .12), (.13, .13), (0, 0)]
        for u, v in rnd2: ball(.10, mat(rnd.choice(BALL), .92, noise=.25, scale=18, bump=.6), J, (c.x + u, c.y + v, c.z - .07 + .05 * rnd.random()), seg=10)
    for s in (-1, 1): tube([B_, B_ + Vector((.10, s * .03, -.45)), B_ + Vector((.15, s * .10, -1.02))], .015, ROPE(), J)     # the sling
    q = B_ + Vector((.15, 0, -1.08)); loft([(0, .04, .06), (.05, .09, .13), (.10, .12, .16)], mat('#8a5c38', .8, noise=.2, scale=12), J, q, sub=3, seg=12)
    for u in (.62, .86):      # a ladder left against the frame
        rod((u + .22, -.70, .02), (u - .50, -.47, 1.28), .024, timber(1), J, seg=6)
    for k in range(5): t = (k + 1) / 6; rod((.84 - .72 * t, -.70 + .23 * t, .02 + 1.26 * t), (1.08 - .72 * t, -.70 + .23 * t, .02 + 1.26 * t), .016, timber(2), J, seg=6)


def gun(x, y, turn, z=.02):
    """A bronze barrel on a timber cradle, waiting for its carriage."""
    J = M.turned((x, y, z), (0, 0, turn)); br = M.bronze()
    for u in (-.44, .36):
        box(.20, .50, .16, (u, 0, .09), timber(1), J)
        for s in (-1, 1): box(.20, .13, .12, (u, s * .17, .22), timber(2), J)
    prof = [(-.82, .045), (-.76, .13), (-.68, .075), (-.62, .195), (-.50, .21), (-.44, .18), (-.02, .165), (.04, .19), (.11, .155), (.62, .125), (.70, .16), (.80, .16), (.82, .09)]
    for (u0, r0), (u1, r1) in zip(prof, prof[1:]): rod((u0, 0, .34), (u1, 0, .34), r0, br, J, r2=r1, seg=18)
    rod((.80, 0, .34), (.835, 0, .34), .078, mat('#1a120c', 1), J, seg=14); rod((-.02, -.23, .32), (-.02, .23, .32), .045, br, J, seg=10)
    for k, u in enumerate((-.1, .12)): ball(.085, IRON(), J, (u, -.36 - .02 * k, .085), seg=12)
    ball(.085, IRON(), J, (.02, -.37, .215), seg=12)


def water(x, y, z=.02):
    D.pot(x, y, 1.15, '#a8502c'); D.pot(x + .22, y - .12, .85, '#8f4526')


def work(z, gun_=False):
    """What lies in the yard, the same work in every age."""
    thrower(-.22, -.42, 40, z); trestles(.18, 1.02, 6, z); forge(-1.02, -1.08, z); coil(1.02, .92, z, .21, 4); coil(1.30, .56, z, .15, 3); coil(-.66, 1.30, z, .14, 5)
    stones(-1.40, -.02, 4, .112); stones(1.10, .10, 3, .10); wheel(1.66, .34, z + .50, .48, 92, 78)
    if gun_: gun(.98, -1.14, 14, z)
    else:
        for k in range(4): beam((.45 + .03 * k, -1.30 + .13 * k, z + .06), (1.55 - .02 * k, -1.18 + .13 * k, z + .06), .055, None, k)
        beam((.62, -1.14, z + .16), (1.42, -1.04, z + .16), .05, None, 1); wheel(1.42, -.66, z + .055, .30, 0, 0)
    A.litter(-1.3, 1.3, -1.2, .4, 120, .02, ['#d8bd86', '#c2a066', '#a98a52'])


# ------------------------------------------------------------------ the four ages
def age1():
    A.earth(1.96, 1.96, .035)
    A.rails([(-1.84, -.55), (-1.84, .25), (-1.84, 1.05), (-1.84, 1.82), (-.9, 1.84), (0, 1.84), (.9, 1.84), (1.84, 1.82)], .62, .05, (.22, .46), .032)
    X0, X1, Y0, Y1, G = -1.56, 1.50, .56, 1.66, 1.50; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    for y in (Y0, Y1):
        for k, x in enumerate((X0, -.52, .50, X1)):
            beam((x, y, 0), (x, y, G), .072, None, k); box(.20, .20, .10, (x, y, .08), mat('#a99a80', .9, noise=.2, scale=12))
            for z in (.30, 1.20): A.lash((x, y, z), .072, turns=4, t=.016)
            for s in (-1, 1):
                if X0 <= x + s * .25 <= X1: beam((x, y, G - .36), (x + s * .30, y, G - .03), .030, None, 1)
    for y in (Y0, Y1): beam((X0 - .24, y, G), (X1 + .24, y, G), .058, None, 0)
    for x in (X0, X1): beam((x, Y0 - .22, G + .05), (x, Y1 + .2, G + .05), .050, None, 2)
    A.thatch(cx, cy, G + .05, 1.80, .84, G + .80, 1.14, bands=(.40,)); A.ridge(cx, cy, G + .78, 1.14)
    work(.02); water(-1.66, -.05); A.banner(-1.62, -1.58, 1.85, .38, .80); A.pebbles([(-.6, -1.55, .05), (.2, -1.68, .035), (-1.6, -1.0, .04), (1.7, -.3, .05), (1.5, 1.1, .04)])


def age2():
    B = T2.yard(1.95, 1.95); box(3.8, 3.8, .035, (0, 0, .02), mat('#a88457', 1, noise=.18, scale=5))
    for a in ((-1.86, 1.86, 1.86, 1.86), (-1.86, -.50, -1.86, 1.86)): H.bricks(B, *a, .04, 8, .19, .078, .14, T2.FIRED) if hasattr(H, 'bricks') else T2.bricks(B, *a, .04, 8, .19, .078, .14, T2.FIRED)
    X0, X1, Y0, Y1, G = -1.56, 1.52, .56, 1.68, 1.54; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; lacq = T2.LACQ()
    for y in (Y0, Y1):
        for x in (X0, -.52, .50, X1):
            box(.24, .24, .16, (x, y, .10), T2.STONED()); rod((x, y, .16), (x, y, G), .070, lacq, seg=8); box(.22, .22, .07, (x, y, G - .04), timber(0))
            for s in (-1, 1):
                if X0 <= x + s * .25 <= X1: rod((x, y, G - .34), (x + s * .28, y, G - .06), .032, lacq, seg=6)
    for y in (Y0, Y1): box(X1 - X0 + .4, .13, .11, (cx, y, G + .03), lacq)
    for x in (X0, X1): box(.13, Y1 - Y0 + .36, .11, (x, cy, G + .03), lacq)
    T2.hip(cx, cy, 1.80, .84, 1.06, G + .08, G + .84, 6); [T2.finial(cx + u, cy, G + .90, .065) for u in (-1.02, 1.02)]
    work(.04); water(-1.66, -.05); M.banner(-1.62, -1.55, 1.95, .42, .80); B.done()


def age3():
    S = T3.yard(1.95, 1.95, .06); box(3.8, 3.8, .035, (0, 0, .02), mat('#b08a5c', 1, noise=.18, scale=5))
    S.wall(0, 1.86, 1.90, .07, .04, .72, T3.GRAN, .15, .34, 'S'); S.wall(-1.86, .68, .07, 1.20, .04, .72, T3.GRAN, .15, .34, 'SE'); T3.merlons(S, (-1.86, 1.86), (1.90, 1.86), .72, w=.22, h=.22); T3.merlons(S, (-1.86, 1.86), (-1.86, -.46), .72, w=.22, h=.22)
    X0, X1, Y0, Y1, G, F = -1.52, 1.48, .58, 1.66, 1.62, .22; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2
    S.course(cx, cy, X + .16, Y + .14, [(.05, .02), (.05, .09), (0, .11), (0, F - .05), (.03, F - .03), (.03, F)], T3.GRAN, .40, .14); T3.flat(S, X0 - .16, X1 + .16, Y0 - .14, Y1 + .14, F - .01, T3.GRAN, .30)
    for x in (X0, -.50, .48, X1):
        for y in (Y0, Y1): T3.column(S, x, y, F, G - .06, .078, 'x', T3.SAND)
    for y in (Y0, Y1): S.add(cx, y, G, 2 * X + .4, .17, .12, T3.SAND)
    for x in (X0, X1): S.add(x, cy, G, .17, 2 * Y + .34, .12, T3.SAND)
    z = T3.eave(S, cx, cy, X, Y, G + .06, .24, .15, kud=.42, r=.05); T3.slabs(S, cx, cy, X + .04, Y + .04, X - .34, .12, z - .05, z + .44, 3, .24)
    work(.04); water(-1.66, -.66); M.banner(-1.62, -1.55, 2.0, .42, .80); S.done()


def age4():
    S = T4.yard(1.95, 1.95)
    S.wall(0, 1.87, 1.90, .07, .04, .80, T5.RED, .16, .32, 'S'); S.wall(-1.87, .68, .07, 1.20, .04, .80, T5.RED, .16, .32, 'SE'); T5.kangura(S, (-1.86, 1.87), (1.90, 1.87), .80, .21, .26); T5.kangura(S, (-1.87, 1.82), (-1.87, -.46), .80, .21, .26)
    X0, X1, Y0, Y1, G, F = -1.54, 1.50, .58, 1.68, 1.68, .20; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2
    S.course(cx, cy, X + .08, Y + .08, [(.05, .02), (.05, F - .02), (0, F)], T5.GREY, .36, .12); T3.flat(S, X0 - .08, X1 + .08, Y0 - .08, Y1 + .08, F - .01, T5.ROSE, .28)
    T4.arcade(S, (X0, Y1 - .05), (X1, Y1 - .05), 4, F, G, r=.06, d=.10, spring=.56)
    T4.arcade(S, (X0, Y0 + .06), (X1, Y0 + .06), 3, F, G, r=.072, d=.14, spring=.62); T4.arcade(S, (X1 - .06, Y0 + .06), (X1 - .06, Y1 - .05), 1, F, G, r=.06, d=.10, ends=(False, False))
    z = T4.chhajja(S, cx, cy, X, Y, G + .12, .22, .09, br=.30, bh=.14); box(2 * X - .1, 2 * Y - .1, .08, (cx, cy, G + .08), mat('#5b2f24', 1)); T3.flat(S, X0, X1, Y0, Y1, z - .01, T5.ROSE, .28); T4.parapet(S, cx, cy, X - .04, Y - .04, z, h=.20)
    work(.04, True); water(-1.66, -.66); M.banner(-1.62, -1.55, 2.05, .42, .80); S.done()


SPEC = dict(size=4, up=360, side=190)
THINGS = {'siegeyard': dict(fn=age1, colours=88, **SPEC), 'siegeyard_a2': dict(fn=age2, colours=96, **SPEC), 'siegeyard_a3': dict(fn=age3, colours=96, **SPEC), 'siegeyard_a4': dict(fn=age4, colours=112, **SPEC)}
if __name__ == '__main__':
    if AGE == 4:
        import ruin; kit.render_layers = T5.calm(kit.render_layers); ruin.render_layers = T5.calm(ruin.render_layers); kit.crisp, ruin.crisp = T5.tidy(kit.crisp), T5.tidy(ruin.crisp); ruin.char = T5.sooty(ruin.char)
    run(THINGS)
