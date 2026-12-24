"""The wonders. See kit.py for how to run.

wonder_a2: the great stupa, after the one at Sanchi as it stood about the end of the first century BCE: a dome of stone on a raised terrace, a square railing and
three stone parasols on top, a tall stone railing round it all and a carved gateway on each of the four sides.
wonder_a3: a great temple of the Chola country, after the Brihadisvara at Thanjavur (1010): a tower of thirteen shrinking storeys under a round cap stone, a
pillared hall before it, and a walled court with a gate. Buildings only: no image of a god or a person is drawn. foundation6: the site being laid out."""
from kit import *
import bld_hall as H, bld_military as M, houses as D, age2 as T2, age3 as T3
from bld_hall import Blocks, bricks, bud, finial, PI2

BUFF = ['#cda66e', '#c29a60', '#d8b57c', '#b68c56', '#c79f66']       # the sandstone of Sanchi, freshly cut
PLAS = ['#dfca9e', '#d5be8f', '#e6d4ad', '#c9b080']                   # with its coat of lime
TOW = ['#c9a37c', '#bd966f', '#d5b18a', '#b18a65', '#c49c74']         # granite warmed by the sun
CLOTH = lambda: mat(TEAM, .8)
cs = lambda a, r=1.: (r * math.cos(a), r * math.sin(a))


# ------------------------------------------------------------------ the great stupa
def lens_rail(S, pts, z, h, post=.085, bars=3, cope=True, cols=BUFF, last=True):
    """Railing of stone cut as if it were timber: square posts, lens-shaped bars through them, a heavy rounded coping. pts: where the posts stand."""
    for i, (x, y) in enumerate(pts if last else pts[:-1]):
        u = pts[min(i + 1, len(pts) - 1)]; w = pts[max(i - 1, 0)]; an = math.degrees(math.atan2(u[1] - w[1], u[0] - w[0])); S.add(x, y, z + h * .43, post, post, h * .86, cols, an)
        o = (math.sin(math.radians(an)), -math.cos(math.radians(an))); S.ball(x + o[0] * post * .5, y + o[1] * post * .5, z + h * .46, post * .36, post * .36, post * .36, PLAS, 1.05, 6)
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for k in range(bars): S.add(*m, z + h * (.20 + k * .56 / max(1, bars - 1)), L - post * .8, post * .38, h * .56 / bars * .72, cols, an)
        if cope: S.rod((*a, z + h * .93), (*b, z + h * .93), post * .72, PLAS, 8, 1.02)


def torana(S, s, x, y, W=.52, H1=1.10, back=False):
    """Gateway: two carved posts with a block of elephants on each, and three curved beams with rolled ends, one over the other."""
    p = T3.P3(s, x, y); sd = lambda a, b, c: T2.side(s, a, b, c); pt = .17
    for q in (-1, 1):
        S.add(*p(q * W, 0, .05), *sd(.27, .27, .10), BUFF); S.add(*p(q * W, 0, H1 / 2 + .05), *sd(pt, pt, H1 - .06), BUFF)
        for k in range(4):       # panels cut into the face
            z = .24 + k * .235; S.add(*p(q * W, pt / 2, z), *sd(pt * .74, .02, .19), ['#a98a5c']); [S.ball(*p(q * W + a * .038, pt / 2 + .012, z + b * .045), *sd(.024, .018, .028), PLAS, 1, 6) for a in (-1, 1) for b in (-1, 1)]
            S.add(*p(q * W, pt / 2 + .006, z + .118), *sd(pt * 1.04, .03, .028), PLAS)
        zc = H1 + .04; S.add(*p(q * W, 0, zc), *sd(.26, .26, .05), PLAS)
        for a in (-1, 1):        # elephants standing back to back under the beams
            S.ball(*p(q * W + a * .055, .02, zc + .13), *sd(.085, .10, .085), BUFF, 1.03); S.ball(*p(q * W + a * .115, .10, zc + .16), *sd(.05, .055, .058), BUFF, 1.08); S.rod(p(q * W + a * .125, .15, zc + .14), p(q * W + a * .125, .16, zc + .03), .018, BUFF, 6); [S.add(*p(q * W + a * .055 + b * .045, .06, zc + .05), *sd(.032, .05, .07), BUFF) for b in (-1, 1)]
        S.add(*p(q * W, 0, zc + .235), *sd(.24, .22, .04), PLAS)
    z = H1 + .30; E = W + .42
    for k in range(3):
        n = 14; f = lambda u: z + .075 + .05 * (1 - (u / E) ** 2)
        for i in range(n):
            u0, u1 = -E + 2 * E * i / n, -E + 2 * E * (i + 1) / n; m = (u0 + u1) / 2; S.add(*p(m, 0, f(m)), *sd(2 * E / n + .002, .13, .135), BUFF); S.add(*p(m, .0, f(m) + .075), *sd(2 * E / n + .002, .16, .028), PLAS)
            if abs(m) < W - .06 or abs(m) > W + .10:
                if k == 1: T3.walker(S, lambda u, o, v, m=m: p(m + u, .068 + o, v), s, 0, f(m), .085, PLAS) if i % 2 == 0 else S.ball(*p(m, .066, f(m)), *sd(.03, .02, .036), PLAS, 1.04, 6)
                else: S.ball(*p(m, .066, f(m)), *sd(.036, .022, .040), PLAS, 1.02, 8); S.ball(*p(m, .084, f(m)), *sd(.014, .012, .015), ['#9a7a4c'], 1, 6)
        for q in (-1, 1): S.rod(p(q * (E + .035), -.075, f(E) + .0), p(q * (E + .035), .085, f(E) + .0), .095, BUFF, 12, 1.05); S.rod(p(q * (E + .035), .07, f(E)), p(q * (E + .035), .10, f(E)), .055, PLAS, 10); S.rod(p(q * (E + .035), .09, f(E)), p(q * (E + .035), .112, f(E)), .022, ['#8a6a40'], 8)
        if k < 2:
            zt = z + .19
            for q in (-1, 1): S.add(*p(q * W, 0, zt + .075), *sd(.15, .13, .15), BUFF); S.add(*p(q * W, .07, zt + .075), *sd(.09, .02, .10), PLAS)
            for u in (-.26, -.13, 0, .13, .26): S.add(*p(u, 0, zt + .075), *sd(.034, .06, .13), PLAS)
            z = zt + .135
    z += .20
    for a in (PI2 * i / 12 for i in range(12)): S.rod(p(.115 * math.cos(a), 0, z + .17 + .115 * math.sin(a)), p(.115 * math.cos(a + PI2 / 12), 0, z + .17 + .115 * math.sin(a + PI2 / 12)), .024, PLAS, 6); S.rod(p(0, 0, z + .17), p(.11 * math.cos(a), 0, z + .17 + .11 * math.sin(a)), .010, BUFF, 5)
    S.ball(*p(0, 0, z + .17), .032, .032, .032, PLAS, 1.05, 8); S.add(*p(0, 0, z + .02), *sd(.16, .12, .07), BUFF)
    for q in (-1, 1): S.lathe(*p(q * W, 0, z - .02), [(0, .05), (.05, .06), (.09, .03), (.15, .055), (.22, .035), (.30, .004)], PLAS, 10)


def arc(r, a0, a1, n): return [cs(math.radians(a0 + (a1 - a0) * k / n), r) for k in range(n + 1)]


def small_stupa(S, x, y, r=.24):
    S.lathe(x, y, .04, [(0, r * 1.35), (.05, r * 1.35), (.06, r * 1.15), (.16, r * 1.15), (.17, r * 1.02), (.17 + r * .5, r * .95), (.17 + r * .86, r * .70), (.17 + r * 1.08, r * .36), (.17 + r * 1.12, .0)], PLAS, 18)
    z = .21 + r * 1.1; S.add(x, y, z + .04, r * .55, r * .55, .08, BUFF); S.rod((x, y, z), (x, y, z + .30), .012, BUFF); S.lathe(x, y, z + .17, [(0, .085), (.02, .075), (.04, .02)], PLAS, 12); S.lathe(x, y, z + .25, [(0, .055), (.02, .045), (.035, .01)], PLAS, 12)


def lion_pillar(S, x, y):
    T2.column(x, y, .05, 2.25, .085); S.lathe(x, y, 2.25, [(0, .15), (.09, .15)], PLAS, 18)
    for k in range(8): S.ball(x + .15 * math.cos(PI2 * k / 8), y + .15 * math.sin(PI2 * k / 8), 2.295, .028, .028, .028, BUFF, 1, 6)
    for k in range(4):
        a = PI2 * k / 4 - math.pi / 2; c, s = math.cos(a), math.sin(a); S.ball(x + .055 * c, y + .055 * s, 2.45, .075, .075, .13, BUFF, 1.02); S.ball(x + .10 * c, y + .10 * s, 2.58, .075, .075, .08, ['#c79f5e'], 1); S.ball(x + .155 * c, y + .155 * s, 2.575, .045, .045, .045, PLAS, 1.03); S.rod((x + .12 * c - .035 * s, y + .12 * s + .035 * c, 2.34), (x + .12 * c - .035 * s, y + .12 * s + .035 * c, 2.48), .022, BUFF); S.rod((x + .12 * c + .035 * s, y + .12 * s - .035 * c, 2.34), (x + .12 * c + .035 * s, y + .12 * s - .035 * c, 2.48), .022, BUFF)


def swags(r_at, n, z0, drop, a0=0, width=.05, gold=True):
    """Garlands of cloth in the owner's colour hung round a curved surface; r_at(z) is its radius."""
    for k in range(n):
        P = []
        for i in range(11): t = i / 10; a = a0 + PI2 * (k + t) / n; z = z0 - drop * math.sin(math.pi * t); r = r_at(z) + .03; P.append((*cs(a, r), z))
        tube(P, [width * (.55 + .45 * math.sin(math.pi * i / 10)) for i in range(11)], CLOTH(), seg=7)
        if gold: ball(width * 1.25, T2.GOLD(), None, P[0], seg=9); a = a0 + PI2 * k / n; tube([(*cs(a, r_at(z0 - q) + .03), z0 - q) for q in (0, drop * .5, drop * 1.0)], [width * .8, width * .7, width * .25], CLOTH(), seg=6)


def stupa():
    S = T3.Stone(); R1, RT, ZT, R, HD = 2.62, 2.12, .82, 1.92, 1.92
    # court of flagstones with an edge
    box(5.86, 5.86, .03, (0, 0, .015), mat('#b59a6c', 1, noise=.18, scale=4)); S.course(0, 0, 2.94, 2.94, [(0, 0), (0, .05), (-.02, .065)], BUFF, .42, .12)
    n = 17; g = 5.7 / n
    for i in range(n):
        for j in range(n):
            x, y = -2.85 + (i + .5) * g, -2.85 + (j + .5) * g; d = math.hypot(x, y)
            if d > RT - .1: S.add(x, y, .042, g - .014, g - .014, .02, ['#c9ae7e', '#bea272', '#d2b98b', '#b59a6a'] if d < R1 else ['#b79c6e', '#ab9063', '#c2a87a'])
    # drum: courses of stone, a moulded foot and a projecting edge
    rows = 7; h = (ZT - .14) / rows; loft([(0, RT - .07, RT - .07), (ZT - .02, RT - .10, RT - .10)], mat('#7d6643', 1), None, (0, 0, 0), seg=64, sub=1)
    S.lathe(0, 0, .03, [(0, RT + .09), (.07, RT + .09), (.10, RT + .04), (.14, RT + .02)], BUFF, 56)
    def ring(r, z, h, L, cols, deep=.10, k=1., a0=0.):
        m = max(6, round(PI2 * r / L))
        for i in range(m): a = a0 + PI2 * (i + .5) / m; S.add(*cs(a, r - deep / 2), z + h / 2, deep, PI2 * r / m - .010, h - .009, cols, math.degrees(a))
    for c in range(rows): ring(RT, .14 + c * h, h, .30, BUFF, a0=.07 * (c % 2))
    ring(RT + .055, ZT, .06, .34, PLAS, .30); ring(RT - .06, ZT + .005, .05, .30, BUFF, .32)
    # dome: a little flattened at the top, courses of cut stone under a worn coat of lime
    prof = lambda t: (R * math.cos(t) ** .92 if t < 1.55 else 0, ZT + .03 + HD * math.sin(t) ** 1.02); top = 1.18; N = 19
    core = [prof(top * i / 24) for i in range(25)]; loft([(z, r - .06, r - .06) for r, z in core], mat('#8f774e', 1), seg=64, sub=1)
    from mathutils import noise as mn
    for c in range(N):
        (r0, z0), (r1, z1) = prof(top * c / N), prof(top * (c + 1) / N); m = max(10, round(PI2 * r0 / (.27 - .05 * c / N))); off = .5 * (c % 2)
        for i in range(m):
            a0, a1 = PI2 * (i + off) / m + .004, PI2 * (i + 1 + off) / m - .004
            if math.cos((a0 + a1) / 2 + math.pi / 4) < -.35: continue       # the far side is never seen
            am = (a0 + a1) / 2; w = mn.noise(Vector((3 * math.cos(am) + 5, 3 * math.sin(am), c * .33))) + .28 * (c / N) - .02; b = S.col(PLAS if w > -.06 else BUFF, max(0, .10 - w * .2)); out = rnd.uniform(-.006, .006) + (.008 if w > -.06 else 0)
            i0 = len(S.v); d = .010 / HD
            for dr in (0, -.08):
                for a, r, z in ((a0, r0, z0 + d), (a1, r0, z0 + d), (a1, r1, z1 - d), (a0, r1, z1 - d)): S.v.append((*cs(a, r + out + dr), z)); S.c.append(b)
            S.f += [(i0, i0 + 1, i0 + 2, i0 + 3), (i0, i0 + 4, i0 + 5, i0 + 1), (i0 + 1, i0 + 5, i0 + 6, i0 + 2), (i0 + 2, i0 + 6, i0 + 7, i0 + 3), (i0 + 3, i0 + 7, i0 + 4, i0)]
    def rad(z):
        for i in range(24):
            if core[i][1] <= z <= core[i + 1][1]: t = (z - core[i][1]) / (core[i + 1][1] - core[i][1]); return core[i][0] + (core[i + 1][0] - core[i][0]) * t
        return core[-1][0] if z > core[-1][1] else core[0][0]
    for zz in (ZT + .98, ZT + 1.02): S.lathe(0, 0, zz, [(-.02, rad(zz) + .0), (-.01, rad(zz) + .035), (.02, rad(zz) + .03), (.03, rad(zz) - .01)], PLAS, 60)
    swags(rad, 14, ZT + .98, .27, .12)
    # terrace railing, then the double stair that climbs to it on the front
    lens_rail(S, arc(RT - .03, -84, 210, 74), ZT + .05, .30, .052, 2); lens_rail(S, arc(RT - .03, 210, 256, 12), ZT + .05, .30, .052, 2)
    steps = 9
    for q in (-1, 1):
        for k in range(steps):
            a = math.radians(-90 + q * (38 - 28 * k / steps)); hh = ZT * (k + 1) / steps; x, y = cs(a, RT + .19); S.add(x, y, hh / 2 + .02, .125, .34, hh, BUFF, math.degrees(a) + 90 - 90 + 90)
        P = [cs(math.radians(-90 + q * (40 - 30 * k / 7)), RT + .37) for k in range(8)]
        for k, (x, y) in enumerate(P): zz = ZT * k / 7; S.add(x, y, zz / 2 + .17, .055, .055, zz + .32, BUFF, math.degrees(math.atan2(y, x)))
        for k in range(7):
            for f in (.10, .22): S.rod((*P[k], ZT * k / 7 + f), (*P[k + 1], ZT * (k + 1) / 7 + f), .022, BUFF, 6)
            S.rod((*P[k], ZT * k / 7 + .33), (*P[k + 1], ZT * (k + 1) / 7 + .33), .036, PLAS, 7)
    Pm = [cs(math.radians(-90 - 10 + 20 * k / 6), RT + .19) for k in range(7)]
    for x, y in Pm[1:-1]: S.add(x, y, ZT / 2 + .02, .13, .36, ZT, BUFF, math.degrees(math.atan2(y, x)) + 90)
    lens_rail(S, [cs(math.radians(-90 - 10 + 20 * k / 6), RT + .37) for k in range(7)], ZT + .02, .30, .05, 2)
    # great railing round the walk, open at the four gateways
    for a in (-90, 0, 90, 180): lens_rail(S, arc(R1, a + 13.5, a + 76.5, 18), .05, .62, .10, 3)
    for s, x, y in (('S', 0, 2.80), ('E', -2.80, 0)): torana(S, s, x, y)
    for s, x, y in (('S', 0, -2.80), ('E', 2.80, 0)): torana(S, s, x, y)
    # the square railing, the shaft and its three parasols
    zt = prof(top)[1]; e = .46; S.lathe(0, 0, zt - .05, [(0, core[-1][0] + .02), (.07, core[-1][0] + .02)], PLAS, 40); S.add(0, 0, zt + .12, .50, .50, .22, BUFF); S.add(0, 0, zt + .25, .60, .60, .05, PLAS)
    for a, b in (((-e, -e), (e, -e)), ((e, -e), (e, e)), ((e, e), (-e, e)), ((-e, e), (-e, -e))): lens_rail(S, [(a[0] + (b[0] - a[0]) * k / 6, a[1] + (b[1] - a[1]) * k / 6) for k in range(7)], zt + .02, .38, .06, 3, last=False)
    S.rod((0, 0, zt + .2), (0, 0, zt + 1.42), .036, BUFF, 10)
    for z, r in ((zt + .58, .46), (zt + .88, .36), (zt + 1.16, .25)):
        S.lathe(0, 0, z, [(0, r), (.035, r * 1.02), (.06, r * .92), (.10, r * .62), (.13, r * .22), (.15, .04)], PLAS, 28, 1.04); S.lathe(0, 0, z - .05, [(0, r * .16), (.05, r * .92)], BUFF, 24, .8)
        for k in range(int(r * 48)): a = PI2 * k / int(r * 48); S.ball(*cs(a, r * .99), z - .018, .017, .017, .026, BUFF, 1.05, 6)
    finial(0, 0, zt + 1.36, .07)
    # what stands in the corners of the court
    lion_pillar(S, 2.42, -2.45); small_stupa(S, -2.45, -2.45, .26); small_stupa(S, 2.45, 2.42, .24); small_stupa(S, -2.45, 2.45, .24)
    for q in (-1, 1): M.banner(q * 1.10, -2.86, 1.75, .34, .78)
    for x, y in ((-.34, -2.44), (.34, -2.44), (2.44, -.36), (2.44, .36)): T3.lamp(x, y, .05, .40)
    for x, y, c in ((-1.9, -2.72, '#e59a22'), (1.72, -2.72, '#f0e6d0'), (2.74, -1.62, '#d9482e')): D.basket(x, y, .11, .12, c, .05)
    S.done()


# ------------------------------------------------------------------ the great temple
def aedicule(S, p, u, o, z, w, h, kind, cols):
    """One of the little shrines that stand in rows along each storey: a square one with a domed roof, or a long one with a wagon roof."""
    s = 'S' if abs(p(1, 0, 0)[0] - p(0, 0, 0)[0]) > .5 else 'E'; sd = lambda a, b, c: T2.side(s, a, b, c)
    S.add(*p(u, o, z + h * .20), *sd(w * .80, .09, h * .40), cols); S.add(*p(u, o + .040, z + h * .20), *sd(w * .28, .03, h * .30), ['#3a291c']); S.add(*p(u, o + .01, z + h * .44), *sd(w * 1.06, .15, h * .11), T3.PALE)
    if kind: S.rod(p(u - w * .48, o, z + h * .62), p(u + w * .48, o, z + h * .62), h * .26, cols, 10, 1.04); [S.rod(p(u + q * w * .26, o, z + h * .88), p(u + q * w * .26, o, z + h * 1.06), .012, T3.PALE, 5) for q in (-1, 0, 1)]
    else: S.lathe(*p(u, o - .01, z + h * .48), [(0, w * .30), (h * .10, w * .47), (h * .28, w * .42), (h * .42, w * .20), (h * .46, w * .10), (h * .60, .008)], cols, 8, 1.03)
    T3.kudu(S, p, u, o + (.05 if kind else w * .30), z + h * .66, h * .17)


def temple():
    S = T3.Stone(); GR, PA, SA = T3.GRAN, T3.PALE, TOW; dark = mat('#5b4636', 1)
    box(5.86, 5.86, .03, (0, 0, .015), mat('#a48a68', 1, noise=.18, scale=4)); S.course(0, 0, 2.94, 2.94, [(0, 0), (0, .05), (-.02, .065)], GR, .42, .12); T3.flat(S, -2.85, 2.85, -2.85, 2.85, .035, ['#b5a690', '#a89983', '#c0b29c', '#9d8e79'], .36)
    # court wall with a cover of rounded stones, and a line of small domes on it
    w = 2.80; hw = .46
    for s, x, y, L, holes in (('S', 0, -w, w, (-.74, .74)), ('E', w, 0, w, None), ('S', 0, w, w, None), ('E', -w, 0, w, None)):
        for a, b in (((-L, holes[0]), (holes[1], L)) if holes else ((-L, L),)):
            c, hl = (a + b) / 2, (b - a) / 2; at = T3.P3(s, x, y)(c, 0, 0); X, Y = (hl, .10) if s == 'S' else (.10, hl)
            S.wall(at[0], at[1], X, Y, .05, hw, GR, .10, .26); S.course(at[0], at[1], X, Y, [(.04, hw), (.05, hw + .03), (.03, hw + .06)], PA, .30, .1); S.course(at[0], at[1], X, Y, [(.01, hw + .06), (.0, hw + .10), (-.05, hw + .135)], GR, .24, .12); p = T3.P3(s, at[0], at[1]); m = max(1, round(2 * hl / .52))
            box(2 * X - .08, 2 * Y - .08, hw + .14, (at[0], at[1], (hw + .14) / 2 + .003), mat('#a89c88', 1, noise=.25, scale=8))
            for k in (range(m + 1) if s == 'S' else range(1, m)): S.lathe(*p(-hl + 2 * hl * k / m, 0, hw + .12), [(0, .07), (.03, .085), (.09, .07), (.13, .03), (.18, .005)], SA, 8)
            for k in range(m): S.add(*p(-hl + 2 * hl * (k + .5) / m, .11, .24), *T2.side(s, .07, .04, .38), GR)
    # gate in the front wall: low storeys under a wagon roof
    gy = -w + .02; T3.plinth(S, -.50, gy, .22, .26, .04, .18, GR, teeth=False); T3.plinth(S, .50, gy, .22, .26, .04, .18, GR, teeth=False)
    for q in (-1, 1): S.wall(q * .50, gy, .21, .24, .22, .92, SA, .11, .2, 'SEW'); [T3.pilaster(S, T3.P3('S', q * .50, gy - .24), 'S', u, .22, .90, .05, SA) for u in (-.14, .14)]
    for q in (-1, 1): S.add(q * .27, gy - .16, .48, .06, .14, .88, PA)
    S.add(0, gy, .86, .60, .44, .10, PA); T3.eave(S, 0, gy, .74, .27, .92, .12, .10, SA, kud=.26, r=.032); S.wall(0, gy, .62, .19, 1.0, 1.22, SA, .11, .2)
    for u in (-.46, 0, .46): aedicule(S, T3.P3('S', 0, gy - .24), u, .0, 1.03, .24, .24, 1, SA)
    aedicule(S, T3.P3('E', .62, gy), 0, .03, 1.03, .26, .24, 1, SA); T3.eave(S, 0, gy, .56, .16, 1.22, .10, .08, SA, kud=.26, r=.028); T3.barrel(S, 0, gy, 1.30, .54, .20, .30, 'x', SA, 3, .045, .16)
    for q in (-1, 1): H.cloth(q * .50, gy - .32, .90, .22, .54, tail=.10)
    # pillared hall before the tower
    hx, y0, y1, F, C = 1.12, -1.62, .10, .34, 1.02; cy, hy = (y0 + y1) / 2, (y1 - y0) / 2; T3.plinth(S, 0, cy, hx + .08, hy + .08, .04, F - .04, GR, frieze=True)
    box(2 * hx - .50, 2 * hy - .30, C - .04, (0, cy + .16, F + C / 2), dark); S.wall(0, cy + .18, hx - .24, hy - .20, F, F + C, SA, .12, .26)
    for u in (-.92, -.46, .46, .92): T3.column(S, u, y0 + .06, F, F + C, .052, 'xy', SA)
    for v in (.30, .72, 1.14, 1.52): T3.column(S, hx - .06, y0 + .06 + v - .05, F, F + C, .050, 'xy', SA)
    T3.column(S, hx - .06, y0 + .06, F, F + C, .052, 'xy', SA)
    T3.door(S, 0, cy + .18 - hy + .20, F, 'S', .40, .76, leaf=False, sill=False)
    for v in (-.2, .34): T3.screen(S, hx - .24, cy + .18 + v, F + .52, 'E', .28, .34, SA, top=False)
    z = F + C; S.course(0, cy, hx, hy, [(-.02, z), (-.02, z + .07)], PA, .4); box(2 * hx - .1, 2 * hy - .1, .16, (0, cy, z + .08), dark); z = T3.eave(S, 0, cy, hx, hy, z + .06, .20, .13, SA, kud=.36, r=.042); T3.flat(S, -hx + .05, hx - .05, y0 + .05, y1 + .05, z + .01, GR, .30)
    for s, x, y, L in (('S', 0, y0 + .10, hx), ('E', hx - .10, cy, hy)):
        p = T3.P3(s, x, y); n = round(2 * L / .37); S.course(0, cy, hx - .06, hy - .06, [(0, z), (0, z + .06)], PA, .3) if s == 'S' else None
        for k in range(n): aedicule(S, p, -L + (k + .5) * 2 * L / n, 0, z + .05, .26 if k % 2 else .19, .27, k % 2, SA)
    # a raised second roof over the middle of the hall, with a wagon roof between small domes
    ry = cy + .16; S.wall(0, ry, .66, .46, z, z + .20, SA, .10, .22); q0 = T3.eave(S, 0, ry, .68, .48, z + .20, .11, .10, SA, kud=.28, r=.034); T3.flat(S, -.6, .6, ry - .4, ry + .4, q0 - .01, GR, .26); T3.barrel(S, 0, ry, q0 + .02, .40, .26, .34, 'x', SA, 3, .05, .17)
    for a in (-.56, .56):
        for b in (-.34, .34): T3.dome(S, a, ry + b, q0, .10, .24, 8, SA, gold=False)
    n = 5
    for k in range(n): S.add(0, y0 - .06 - (n - k) * .105 + .04, .04 + F * (k + 1) / n / 2, .74, .115, F * (k + 1) / n, PA)
    for q in (-1, 1): S.add(q * .45, y0 - .28, .22, .13, .56, .30, GR); S.rod((q * .45, y0 - .55, .16), (q * .45 + .001, y0 - .02, .40), .06, PA, 8); S.rod((q * .45 - .07, y0 - .55, .16), (q * .45 + .07, y0 - .55, .16), .085, PA, 10)
    # the tower: a tall base of two storeys, then thirteen that shrink to the shoulders of the cap
    ty = 1.42; X = 1.30; T3.plinth(S, 0, ty, X, X, .04, .38, GR, frieze=True); z = .42
    for f, (hh, xx) in enumerate(((.66, X - .06), (.52, X - .10))):
        S.wall(0, ty, xx, xx, z, z + hh, SA, .13, .28)
        for s, a, b in (('S', 0, ty - xx), ('E', xx, ty)):
            p = T3.P3(s, a, b)
            for u in (-1.13, -.86, -.56, -.27, .27, .56, .86, 1.13): T3.pilaster(S, p, s, u, z, z + hh, .062, SA)
            for u in (-.71, 0, .71):       # empty niches, a small arch over each
                S.add(*p(u, .0, z + hh * .42), *T2.side(s, .17, .05, hh * .58), ['#33241a']); [S.add(*p(u + q * .105, .02, z + hh * .42), *T2.side(s, .045, .09, hh * .62), PA) for q in (-1, 1)]; S.add(*p(u, .03, z + hh * .76), *T2.side(s, .32, .12, .05), PA); T3.kudu(S, p, u, .05, z + hh * .88, .055)
        z = T3.eave(S, 0, ty, xx, xx, z + hh, .15, .12, SA, kud=.33, r=.042)
    lev, top = 13, .46; hs = [.262 - .0052 * k for k in range(lev)]
    for k in range(lev):
        t = k / (lev - 1); x = 1.14 + (top - 1.14) * t ** .93; h = hs[k]; box(2 * x - .16, 2 * x - .16, h + .02, (0, ty, z + h / 2), dark); S.wall(0, ty, x - .07, x - .07, z, z + h * .70, SA, .10, .22)
        for s, a, b in (('S', 0, ty - x + .035), ('E', x - .035, ty)):
            p = T3.P3(s, a, b); m = max(3, round(2 * x / .36)); m += 1 - m % 2; g = 2 * x / m
            for i in range(m): c = i in (0, m - 1); aedicule(S, p, -x + (i + .5) * g, -.02 if c else -.005, z, g * (.72 if c else .84), h * .98, not c, SA)
        S.course(0, ty, x - .06, x - .06, [(.0, z + h * .72), (.055, z + h * .80), (.05, z + h * .92), (-.03, z + h)], PA if k % 2 else SA, .22, .12); z += h
    # neck, and the round cap stone like a bell, ribbed, with four great horseshoe arches and a gilded pot
    S.add(0, ty, z + .04, 2 * top + .04, 2 * top + .04, .08, PA); S.lathe(0, ty, z + .08, [(0, .30), (.17, .30)], SA, 8, .85); z += .24
    S.lathe(0, ty, z, [(0, .33), (.02, .49), (.06, .52), (.11, .46), (.20, .465), (.31, .43), (.41, .34), (.49, .20), (.53, .10)], SA, 24, 1.06)
    for i in range(16):
        a = PI2 * i / 16; Q = [(.50, .05), (.47, .14), (.475, .22), (.44, .32), (.35, .42), (.21, .50)]
        for (r0, z0), (r1, z1) in zip(Q, Q[1:]): S.rod((r0 * math.cos(a), ty + r0 * math.sin(a), z + z0), (r1 * math.cos(a), ty + r1 * math.sin(a), z + z1), .018, PA, 5)
    for s, a, b in (('S', 0, ty - .46), ('E', .46, ty)): T3.kudu(S, T3.P3(s, a, b), 0, .03, z + .20, .13)
    S.lathe(0, ty, z + .50, [(0, .16), (.04, .19), (.07, .10)], PA, 16); finial(0, ty, z + .55, .15)
    # in the court: a gilded flag mast, lamps, two small shrines, cloths in the owner's colour
    gx, my = 0, -2.16
    M.banner(-1.72, -2.36, 2.0, .38, .88); M.banner(1.72, -2.36, 2.0, .38, .88)
    for q in (-1, 1): H.cloth(q * .69, y0 - .09, F + C - .08, .24, .56, tail=.11)
    for x, y in ((-.62, -2.06), (.62, -2.06), (2.2, -.2), (2.2, .9)): T3.lamp(x, y, .05, .50)
    for x, y in ((2.12, -1.72), (-2.12, -1.10), (-2.05, 1.9)):
        T3.plinth(S, x, y, .28, .28, .04, .16, GR, teeth=False); S.wall(x, y, .24, .24, .20, .62, SA, .10, .2); S.add(x, y - .245, .40, .16, .03, .32, ['#33241a']); S.add(x + .245, y, .40, .03, .16, .32, ['#33241a']); zz = T3.eave(S, x, y, .24, .24, .62, .09, .08, SA, kud=.24, r=.03); T3.dome(S, x, y, zz, .20, .42, 8, SA)
    S.done()


# ------------------------------------------------------------------ the site
def site():
    n = 6; h = n / 2; S = T3.Stone(); B = Blocks(); wood, tim, end = H.WOOD2(), H.TIMB(), mat('#e2bf86', .9)
    m = 160; v = [(0, 0, .02)]
    for k in range(m): a = PI2 * k / m; q = min(1 / max(abs(math.cos(a)), abs(math.sin(a))), 1.32) * (h - .05 - rnd.uniform(0, .08)); v.append((q * math.cos(a), q * math.sin(a), .008))
    mesh(v, [(0, 1 + k, 1 + (k + 1) % m) for k in range(m)], mat('#8a6b48', 1, noise=.25, scale=5), smooth=False); box(4.9, 4.9, .05, (0, 0, .03), mat('#a5825a', 1, noise=.16, scale=4))
    e = 2.36
    for r, (x, k) in enumerate(((e, 1.0), (e - .16, .72), (e - .32, .36))):       # courses of the platform, finished at the back
        z = .05 + r * .15; L = 2 * x
        for a, b, c in (((-x, x), (x, x), 1), ((-x, -x), (-x, x), 1), ((-x, -x), (-x + L * k, -x), k), ((x, x), (x, x - L * k), k)): bricks(S, *a, *b, z, 1, .34, .15, .20, BUFF)
    box(3.9, 2.2, .30, (-.3, 1.15, .20), mat('#b08a5c', 1, noise=.2, scale=4)); T3.flat(S, -2.2, 1.6, .1, 2.2, .36, BUFF, .36)
    tube([(*cs(PI2 * k / 60, 1.75), .07) for k in range(60)], .022, mat('#f4e6c0', .9), closed=True, seg=5)       # the circle struck out with a cord
    rod((0, 0, 0), (0, 0, 1.0), .05, wood, seg=10); ball(.05, end, None, (0, 0, 1.0), (1, 1, .2), seg=10)
    def stack(x, y, a, b, c, w=.34, d=.22, t=.17):
        for k in range(c):
            for i in range(a - (k == c - 1)):
                for j in range(b): S.add(x + (i - a / 2 + .5) * (w + .03) + rnd.uniform(-.02, .02), y + (j - b / 2 + .5) * (d + .03), .06 + (k + .5) * t, w, d, t - .012, BUFF, rnd.uniform(-4, 4))
    stack(-1.55, -1.25, 3, 2, 3); stack(1.35, -1.65, 3, 2, 2); stack(1.95, -.35, 1, 3, 2); stack(-.2, -1.9, 2, 1, 1)
    # bamboo scaffold with a lifting beam at the back corner
    bam = mat('#c9a95a', .6, noise=.2, scale=12)
    for i in range(5):
        for j in range(2): x, y = -1.95 + i * .62, 1.5 + j * .5; rod((x, y, .3), (x, y, 1.9 - .22 * (i % 3) + .2 * j), .030, bam, seg=7)
    for z in (.75, 1.25, 1.65):
        for j in range(2): rod((-2.15, 1.5 + j * .5, z), (.72 - (z > 1.5) * .7, 1.5 + j * .5, z), .024, bam, seg=7)
        for i in range(5 - (z > 1.5)): rod((-1.95 + i * .62, 1.4, z), (-1.95 + i * .62, 2.1, z), .022, bam, seg=7)
    for k in range(4): box(2.3, .11, .03, (-.85, 1.57 + k * .125, 1.28), tim)
    rod((1.7, 1.2, 0), (1.9, 1.5, 2.3), .06, wood, seg=9); rod((2.2, 1.6, 0), (1.92, 1.5, 2.3), .06, wood, seg=9); rod((1.9, 1.5, 2.25), (1.25, .55, 2.05), .045, tim, seg=8); rod((1.25, .55, 2.05), (1.25, .55, .72), .010, H.ROPE(), seg=5); S.add(1.25, .55, .62, .34, .24, .18, BUFF, 12)
    for k in range(5): rod((2.35, -2.35 + k * .10, .10 + .07 * (k % 2)), (.75, -2.32 + k * .10, .10 + .07 * (k % 2)), .045, wood, seg=9)
    for i, (x, y) in enumerate(((-2.85, -2.85), (2.85, -2.85), (2.85, 2.85), (-2.85, 2.85))):
        rod((x, y, 0), (x, y, .28), .03, end, seg=8); a, b = Vector((x, y, .22)), Vector((*((-2.85, -2.85), (2.85, -2.85), (2.85, 2.85), (-2.85, 2.85))[(i + 1) % 4], .22)); tube([a.lerp(b, t / 12) - Vector((0, 0, .06 * math.sin(math.pi * t / 12))) for t in range(13)], .012, mat('#f4e6c0', .9), seg=5)
    D.pot(-.9, -2.2, 1.2, '#a8502c'); D.basket(.1, -1.3, .14, .15, '#8a6b48'); M.banner(-2.55, -2.55, 1.7, .36, .74); S.done(); B.done()


THINGS = {'wonder_a2': dict(fn=stupa, size=6, up=250, side=190, colours=110), 'wonder_a3': dict(fn=temple, size=6, up=320, side=260, colours=110), 'foundation6': dict(fn=site, size=6, up=150, side=80, colours=70)}
if __name__ == '__main__': run(THINGS)
