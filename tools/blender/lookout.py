"""The watchtower that only sees (type `lookout`), one tile, in the four ages. Slim and tall, open on top, nothing to shoot from:
it must never be taken for the Archer Tower (`tower`), which is a broad bastion of two tiles.

    Gram    a machan: four bamboo poles, a platform of split bamboo with a mat screen, a small cone of thatch, a ladder
    Nagar   a brick foot, an open frame of squared timber, a railed stand under a pyramid of tiles
    Kila    a slim square shaft of granite, a stone stand on brackets, a four-pillared turret under a stepped roof of slabs
    Shahi   a slim square shaft of red sandstone with marble bands, a stand on brackets with a pierced rail, a small chhatri

    python3 tools/blender/lookout.py <outdir> lookout | lookout_a2 | lookout_a3 | lookout_a4      (kit.py tells the rest)

The watchman is not part of the model: js/towermen.js sets one of the archers' figures on the stand and lets him look round. He stands in
the middle; so the posts of every roof stand in the middle of the sides, where they do not cross him, and every stand has a screen or
parapet that hides his legs. STAND says for each age where the floor is and how high and wide the screen: js/towermen.js (WATCH) must agree.
The player's colour: a long pennant on a staff. No sign of any faith on it.
Sources (Wikipedia): "Machan" (a raised platform of bamboo to watch fields and game), "Watchtower", "Chhatri", "Fatehpur Sikri", "Gingee Fort".
"""
from kit import *
import kit, bld_hall as H, houses as D, age2 as T2, age3 as T3, age4 as T4, age4_war as T5
from bld_hall import PI2, finial

# age: height of the floor, top of the screen above the floor, half width of the stand (tiles)
STAND = {1: (2.30, .40, .40), 2: (2.30, .36, .42), 3: (2.40, .38, .42), 4: (2.46, .38, .42)}
MID = [(1, 0), (0, -1), (-1, 0), (0, 1)]      # the middle of each side: where roof posts stand


def staff(x, y, z0, z1, L=.58, h=.30):
    """The side's pennant on a thin staff, flying to the right in the picture."""
    H.pennant(x, y, z0, z1, L=L, h=h, dx=.71, dy=.70)


# ------------------------------------------------------------------ Gram: bamboo and thatch
def cane(a, b, r=.034, cols=('#c2a85e', '#b59a52', '#cdb46c')):
    """A bamboo pole with its knots."""
    a, b = Vector(a), Vector(b); L = (b - a).length; m = mat(rnd.choice(cols), .7, noise=.18, scale=24); rod(a, b, r, m, r2=r * .86, seg=8); n = max(2, round(L / .30))
    for k in range(1, n): p = a.lerp(b, (k + rnd.uniform(-.15, .15)) / n); q = a.lerp(b, min(1, (k + .06) / n)); rod(p, p + (q - p).normalized() * .022, r * 1.16, mat('#8f7a3e', .8), seg=8)


def machan():
    F, P, Dd = STAND[1]; rope = H.ROPE()
    D.ground(.52, .52, wob=.04)
    f0, f1 = .37, .27; at_ = lambda z: f0 + (f1 - f0) * z / F; corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sy in corners:
        cane((sx * f0, sy * f0, 0), (sx * f1, sy * f1, F + .02), .040); ball(.075, mat('#8d8478', .95, noise=.2, scale=12), None, (sx * f0, sy * f0, .02), (1.3, 1.3, .5), seg=10)
        for z in (F * .33 - .04, F * .66 - .04, F - .10): r = at_(z); H.lash(sx * r, sy * r, z, .046, 3)
    for i in range(4):
        (ax, ay), (bx, by) = corners[i], corners[(i + 1) % 4]; p = lambda s, z: ((ax, bx)[s] * at_(z), (ay, by)[s] * at_(z), z)
        for z in (F * .33, F * .66): cane(p(0, z), p(1, z), .024)
        for lo, hi in ((.10, F * .33 - .04), (F * .33 + .04, F * .66 - .04), (F * .66 + .04, F - .14)): cane(p(i % 2, lo), p(1 - i % 2, hi), .019)      # one slanting cane in each bay, turn and turn about
    # the stand: bearers, split bamboo, and a screen of woven mat between four short posts
    for s in (-1, 1): cane((-Dd - .06, s * .26, F + .02), (Dd + .06, s * .26, F + .02), .030); cane((s * .26, -Dd - .06, F + .05), (s * .26, Dd + .06, F + .05), .030)
    B = H.Blocks()
    for k in range(10): B.add(-Dd + (k + .5) * 2 * Dd / 10, 0, F + .085, 2 * Dd / 10 - .012, 2 * Dd + .04, .022, ['#c9ad62', '#b99c54', '#d3b972'])
    weave = ['#b89a5a', '#a88a4c', '#c6aa6a', '#9c7f44']
    for s, (x0, y0, x1, y1) in (('S', (-Dd, -Dd, Dd, -Dd)), ('E', (Dd, -Dd, Dd, Dd)), ('N', (Dd, Dd, -Dd, Dd)), ('W', (-Dd, Dd, -Dd, -Dd))):
        gap = s == 'S'      # the ladder comes up through the left-hand side
        for row in range(5):
            for k in range(8):
                if gap and k in (1, 2): continue
                t = (k + .5) / 8; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; B.add(x, y, F + .13 + row * .062, *((2 * Dd / 8 - .006, .020) if s in 'SN' else (.020, 2 * Dd / 8 - .006)), .056, weave, j=.004)
        cane((x0, y0, F + P), (x1, y1, F + P), .024)
    for sx, sy in corners: cane((sx * Dd, sy * Dd, F + .02), (sx * Dd, sy * Dd, F + P + .06), .030)
    B.done()
    # a cone of thatch on four thin canes that stand in the middle of the sides
    E = F + 1.42; r = Dd - .02
    for mx, my in MID: cane((mx * r, my * r, F + .08), (mx * r * .93, my * r * .93, E + .05), .024); H.lash(mx * r, my * r, F + P, .034, 2)
    for k in range(4): a, b = MID[k], MID[(k + 1) % 4]; cane((a[0] * r * .93, a[1] * r * .93, E), (b[0] * r * .93, b[1] * r * .93, E), .020)
    for k in range(8): a = PI2 * (k + .5) / 8; cane((0, 0, E + .62), (.60 * math.cos(a), .60 * math.sin(a), E - .04), .016)
    D.thatch(D.cone((0, 0), .66, E - .10, E + .70, sag=.08), 3, lip=.07, closed=True, seed=5, eave=.07, rows=5)
    ball(.05, mat('#a8864a', .9), None, (0, 0, E + .70), (1, 1, 1.5), seg=8); H.lash(0, 0, E + .60, .05, 2)
    # the ladder, on the left-hand face
    A, T = (-.66, .02), (-Dd - .03, F + .16); lx = -Dd + 2 * Dd * 1.5 / 8 + .02
    lp = lambda s, z: (lx + s * .105, A[0] + (T[0] - A[0]) * (z - A[1]) / (T[1] - A[1]), z)
    for s in (-1, 1): cane(lp(s, .02), lp(s, T[1] + .30), .024)
    for k in range(11): z = .22 + k * .205; rod(lp(-1.2, z), lp(1.2, z), .017, mat('#d2b06a', .8), seg=6);
    # a water pot and a bundle of spare cane at the foot, the pennant on a long cane
    D.pot(.42, -.44, .62, '#a8502c')
    for k in range(4): cane((-.46 + k * .035, .30, .03 + (k % 2) * .03), (-.40 + k * .035, -.34, .04 + (k % 2) * .03), .020)
    cane((Dd, Dd, F + P), (Dd + .02, Dd + .02, F + 1.95), .020); staff(Dd + .02, Dd + .02, F + 1.9, F + 2.46)


# ------------------------------------------------------------------ Nagar: brick, timber and tile
def frame():
    F, P, Dd = STAND[2]; B = T2.yard(.46, .46, .05); G = .78; X = .34; lacq, w = T2.LACQ(), H.WOOD2()
    T2.brick_wall(B, 0, 0, X, X, .05, G); box(2 * X + .10, 2 * X + .10, .10, (0, 0, .08), T2.STONED()); box(2 * X + .08, 2 * X + .08, .08, (0, 0, G + .02), T2.STONEW())
    x = .27; corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; top = F - .06
    for sx, sy in corners: box(.085, .085, top - G, (sx * x, sy * x, (top + G) / 2), lacq)
    for z in (G + .12, (G + top) / 2, top - .05):
        for s in (-1, 1): box(2 * x + .10, .06, .075, (0, s * x, z), w); box(.06, 2 * x + .10, .075, (s * x, 0, z), w)
    tm = H.TIMB()
    for lo, hi in ((G + .16, (G + top) / 2 - .04), ((G + top) / 2 + .04, top - .09)):      # a cross of thin timbers in every bay of the two faces one sees
        rod((-x, -x - .01, lo), (x, -x - .01, hi), .024, tm, seg=6); rod((x, -x - .01, lo), (-x, -x - .01, hi), .024, tm, seg=6)
        rod((x + .01, -x, lo), (x + .01, x, hi), .024, tm, seg=6); rod((x + .01, x, lo), (x + .01, -x, hi), .024, tm, seg=6)
    T2.door(-.04, -X, .13, 'S', .28, .56)
    # the stand on brackets, with a rail and a screen of boards behind it
    box(2 * Dd + .04, 2 * Dd + .04, .07, (0, 0, F - .035), w)
    for k in range(4): u = -.30 + k * .20; rod((u, -x, F - .30), (u, -Dd, F - .06), .026, lacq, seg=6); rod((x, u, F - .30), (Dd, u, F - .06), .026, lacq, seg=6)
    for k in range(8): B.add(-Dd + (k + .5) * 2 * Dd / 8, 0, F + .012, 2 * Dd / 8 - .012, 2 * Dd, .024, ['#a87044', '#9a6238', '#b57c4c'])
    boards = ['#8a5c3a', '#7c5032', '#96684a']
    for k in range(7):
        t = -Dd + (k + .5) * 2 * Dd / 7
        for q in ((t, -Dd + .025, 2 * Dd / 7 - .01, .03), (Dd - .025, t, .03, 2 * Dd / 7 - .01), (t, Dd - .025, 2 * Dd / 7 - .01, .03), (-Dd + .025, t, .03, 2 * Dd / 7 - .01)): B.add(q[0], q[1], F + .02 + (P - .06) / 2, q[2], q[3], P - .06, boards)
    for a in ((-Dd, -Dd, Dd, -Dd), (Dd, -Dd, Dd, Dd), (Dd, Dd, -Dd, Dd), (-Dd, Dd, -Dd, -Dd)): box(abs(a[2] - a[0]) + .07, abs(a[3] - a[1]) + .07, .05, ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, F + P - .01), lacq)
    for sx, sy in corners: box(.075, .075, P + .06, (sx * Dd, sy * Dd, F + P / 2 + .02), lacq); ball(.042, H.GOLD(), None, (sx * Dd, sy * Dd, F + P + .08), seg=10)
    # the roof: a pyramid of tiles on four posts in the middle of the sides
    E = F + 1.38; r = Dd - .03
    for mx, my in MID: rod((mx * r, my * r, F + .02), (mx * r, my * r, E + .02), .034, lacq, seg=8)
    for s in (-1, 1): box(2 * r + .14, .06, .07, (0, s * r, E + .02), lacq); box(.06, 2 * r + .14, .07, (s * r, 0, E + .02), lacq)
    T2.hip(0, 0, .62, .62, 0, E + .02, E + .66, 4, small=True); finial(0, 0, E + .64, .075)
    rod((-Dd, Dd, F + P), (-Dd, Dd, F + 1.8), .022, lacq, seg=6); staff(-Dd, Dd, F + 1.8, F + 2.36)
    D.pot(-.36, -.40, .6, '#a8502c'); B.done()


# ------------------------------------------------------------------ Kila: slim granite
def shaft3():
    F, P, Dd = STAND[3]; S = T3.yard(.46, .46); GR, SA, PA = T3.GRAN, T3.SAND, T3.PALE
    S.course(0, 0, .40, .40, [(0, .05), (.03, .05), (.03, .13), (0, .16)], GR, .30, .12)
    z1, z2 = .16 + (F - .42) * .36, .16 + (F - .42) * .70; steps = [(.16, z1, .36), (z1, z2, .325), (z2, F - .26, .29)]      # the shaft draws in twice, with a plain band at each step
    for z0, z1, X in steps: S.wall(0, 0, X, X, z0, z1, GR, .135, .27, 'SENW')
    for z, X in ((z1, .36), (z2, .325)): S.course(0, 0, X - .01, X - .01, [(.0, z - .03), (.035, z - .015), (.035, z + .02), (0, z + .04)], PA, .28, .08)
    T3.door(S, 0, -.36, .16, 'S', .26, .56, cols=PA, bands=1)
    for z, X in (((z1 + z2) / 2, .325), ((z2 + F - .26) / 2, .29)): box(.055, .06, .22, (0, -X, z), T3.DARK()); box(.06, .055, .22, (X, 0, z), T3.DARK())      # a narrow light for the stair on each face
    # brackets and the stand
    for k in range(5):
        u = -.24 + k * .12
        for j, q in enumerate((.31, .355, .40)): S.add(u, -q, F - .25 + j * .075, .07, .12, .07, SA); S.add(q, u, F - .25 + j * .075, .12, .07, .07, SA); S.add(u, q, F - .25 + j * .075, .07, .12, .07, SA); S.add(-q, u, F - .25 + j * .075, .12, .07, .07, SA)
    S.course(0, 0, Dd, Dd, [(0, F - .04), (.025, F - .03), (.025, F), (-.02, F + .01)], PA, .28, .30); S.add(0, 0, F - .02, 2 * Dd - .1, 2 * Dd - .1, .04, T3.SLAB)
    # a low parapet of upright slabs with a rounded coping
    for s, (a, b) in (('S', ((-Dd, -Dd), (Dd, -Dd))), ('E', ((Dd, -Dd), (Dd, Dd))), ('N', ((Dd, Dd), (-Dd, Dd))), ('W', ((-Dd, Dd), (-Dd, -Dd)))):
        for k in range(4):
            t = (k + .5) / 4; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; S.add(x - (.035 if s == 'E' else -.035 if s == 'W' else 0), y - (.035 if s == 'N' else -.035 if s == 'S' else 0), F + (P - .05) / 2, *((2 * Dd / 4 - .012, .07) if s in 'SN' else (.07, 2 * Dd / 4 - .012)), P - .05, GR)
    S.course(0, 0, Dd - .07, Dd - .07, [(.0, F + P - .05), (.085, F + P - .05), (.085, F + P - .02), (.04, F + P)], PA, .24, .09)
    # the turret: four pillars in the middle of the sides, a deep eave and a low stone cap
    E = F + 1.30; r = Dd - .09
    for mx, my in MID: S.lathe(mx * r, my * r, F, [(0, .055), (.06, .055), (.07, .036), (E - F - .09, .034), (E - F - .07, .058), (E - F, .064)], SA, 8)
    S.course(0, 0, r + .02, r + .02, [(0, E), (.10, E + .015), (.19, E - .035), (.19, E - .012), (.08, E + .06), (-.03, E + .09)], SA, .26, .22); S.add(0, 0, E + .06, 2 * r, 2 * r, .05, SA)
    finial(0, 0, T3.tiers(S, 0, 0, r + .06, r + .06, E + .08, 3, .13, .12, T3.SLAB, kud=False), .07)
    # the pennant on a staff at the back corner
    rod((-Dd + .02, Dd - .02, F + P), (-Dd + .02, Dd - .02, F + 1.86), .022, T3.TEAK(), seg=6); staff(-Dd + .02, Dd - .02, F + 1.86, F + 2.42)
    S.done()


# ------------------------------------------------------------------ Shahi: red sandstone and marble
def shaft4():
    F, P, Dd = STAND[4]; S = T4.yard(.46, .46); RED, MARB, ROSE = T4.RED, T4.MARB, T4.ROSE
    S.course(0, 0, .40, .40, [(0, .05), (.03, .05), (.03, .14), (0, .17)], ROSE, .30, .12)
    X = .32; S.wall(0, 0, X + .03, X + .03, .17, .62, RED, .15, .28, 'SENW'); S.course(0, 0, X + .02, X + .02, [(0, .62), (.03, .63), (.03, .67), (0, .69)], MARB, .28, .08)
    h0, h1 = .69, F - .30; b1, b2 = h0 + (h1 - h0) * .40, h0 + (h1 - h0) * .76; S.wall(0, 0, X, X, h0, h1, RED, .15, .28, 'SENW')
    for z in (b1, b2): S.course(0, 0, X - .01, X - .01, [(0, z), (.022, z + .008), (.022, z + .04), (0, z + .048)], MARB, .28, .08)
    # a pointed doorway and blind panels of marble line on the two faces one sees
    p = T4.P4('S', 0, -(X + .03)); T4.arch(S, p, 0, .17, .24, .40, cols=RED, edge=MARB, lobes=3, d=.05)
    for s, c in (('S', (0, -X)), ('E', (X, 0))):
        q = T4.P4(s, *c)
        for z0, z1 in ((h0 + .10, b1 - .08), (b1 + .13, b2 - .08)): T4.panel(S, q, 0, (z0 + z1) / 2, .36, z1 - z0, MARB, .018, .0, mid=False)
        T4.jali(S, q, 0, (b2 + h1) / 2 + .03, .20, min(.22, h1 - b2 - .12), MARB, .07, .022, .012)
    # the stand: a deep eave on brackets, a floor of rose stone, a rail of pierced marble
    T4.chhajja(S, 0, 0, X, X, F - .06, out=.17, drop=.10, br=.16, bh=.20); S.add(0, 0, F - .02, 2 * Dd - .06, 2 * Dd - .06, .04, ROSE)
    for s, c in (('S', (0, -Dd + .03)), ('E', (Dd - .03, 0)), ('N', (0, Dd - .03)), ('W', (-Dd + .03, 0))):
        q = T4.P4(s, *c); T4.jali(S, q, 0, F + (P - .04) / 2, 2 * Dd - .10, P - .04, MARB, .075, .024, .0, False); T4.bar(S, q, -Dd + .02, Dd - .02, F + P - .04, F + P, -.035, .035, MARB)
    for sx in (-1, 1):
        for sy in (-1, 1): S.lathe(sx * (Dd - .03), sy * (Dd - .03), F, [(0, .05), (P + .02, .05), (P + .05, .035), (P + .09, .05), (P + .13, .012)], RED, 4)
    # a small chhatri: four pillars in the middle of the sides, eaves, a ribbed dome of marble
    E = F + 1.10; r = Dd - .10
    for mx, my in MID: T4.post(S, mx * r, my * r, F, E, .036, RED, 8)
    S.add(0, 0, E + .03, 2 * r + .10, 2 * r + .10, .06, RED); top = T4.chhajja(S, 0, 0, r + .05, r + .05, E + .10, out=.15, drop=.09, br=0); S.add(0, 0, top + .015, 2 * r + .06, 2 * r + .06, .03, ROSE)
    T4.dome(S, 0, 0, top + .03, .27, .34, MARB, 12, .06)
    rod((-Dd + .03, Dd - .03, F + P), (-Dd + .03, Dd - .03, F + 1.84), .020, T4.TEAK(), seg=6); staff(-Dd + .03, Dd - .03, F + 1.84, F + 2.40)
    S.done()


THINGS = {'lookout': dict(fn=machan, size=1, up=240, side=300, colours=64), 'lookout_a2': dict(fn=frame, size=1, up=240, side=300, colours=64),
          'lookout_a3': dict(fn=shaft3, size=1, up=240, side=300, colours=64), 'lookout_a4': dict(fn=shaft4, size=1, up=240, side=300, colours=72)}
if __name__ == '__main__':
    if WHAT.endswith('_a4'):      # as age4_war.py does: no loose specks of shadow, no red stone taken for the side's colour
        import ruin; kit.render_layers = T5.calm(kit.render_layers); ruin.render_layers = T5.calm(ruin.render_layers); kit.crisp, ruin.crisp = T5.tidy(kit.crisp), T5.tidy(ruin.crisp); ruin.char = T5.sooty(ruin.char)
    run(THINGS)
