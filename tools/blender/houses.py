"""Pixel-style dwellings. See kit.py for how to run."""
from kit import *


def house():
    mud = mat('#ecd09a', .95, noise=.16, scale=7, bump=.5); plinth = mat('#8d6b49', .95, noise=.25, scale=9, bump=.8)
    wood = mat('#6d4526', .85, noise=.35, scale=14, bump=.5, grain=(3, 3, .5)); dark = mat('#1d120b', 1)
    clay = mat('#b5562c', .7, noise=.1); X, Y, Z0, H = .60, .52, .12, .90
    # trodden earth with an uneven edge
    n = 44; v = [(0, 0, .012)]
    for k in range(n):
        a = 2 * math.pi * k / n; q = 1 / max(abs(math.cos(a)), abs(math.sin(a)))
        r = min(q, 1.16) * (.86 + .06 * math.sin(a * 5) + rnd.uniform(-.03, .03)); v.append((r * math.cos(a), r * math.sin(a), .006))
    mesh(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat('#a37a4c', 1, noise=.22, scale=9), smooth=False)
    # plinth, walls
    loft([(0, X + .10, Y + .10), (.09, X + .08, Y + .08), (Z0, X + .06, Y + .06)], plinth, sq=9, seg=48, sub=2)
    loft([(Z0 - .01, X, Y), (Z0 + H * .5, X - .012, Y - .012), (Z0 + H, X - .02, Y - .02)], mud, sq=14, seg=64, sub=3)
    loft([(Z0, X + .008, Y + .008), (Z0 + .13, X + .002, Y + .002)], mat('#b0603a', .95, noise=.12, scale=9), sq=14, seg=64, sub=1)   # red earth dado
    # posts and beams
    for x in (-1, -.33, .33, 1):
        for y in (-1, 1):
            rod((x * X * 1.03, y * Y * 1.05, Z0 - .03), (x * X * 1.0, y * Y * 1.02, Z0 + H + .03), .034, wood, r2=.028)
    for y in (0,):
        rod((X * 1.05, y, Z0 - .03), (X * 1.0, y, Z0 + H + .03), .034, wood, r2=.028)
    for y in (-1, 1): rod((-X - .10, y * Y * 1.03, Z0 + H), (X + .10, y * Y * 1.03, Z0 + H), .03, wood)
    for x in (-1, 1): rod((x * X * 1.02, -Y - .10, Z0 + H + .02), (x * X * 1.02, Y + .10, Z0 + H + .02), .03, wood)
    for k in range(9):   # rafter ends under the eaves
        x = -X - .05 + k * (2 * X + .1) / 8
        rod((x, -Y, Z0 + H + .05), (x, -Y - .20, Z0 + H - .03), .016, wood)
    for k in range(8):
        y = -Y - .05 + k * (2 * Y + .1) / 7
        rod((X, y, Z0 + H + .05), (X + .20, y, Z0 + H - .03), .016, wood)
    # door in the left-hand wall (-Y): dark opening, planks standing ajar, frame, step
    fy = -Y - .005
    box(.27, .03, .68, (0, fy, Z0 + .34), dark)
    for x in (-.155, .155): box(.045, .07, .72, (x, fy - .01, Z0 + .36), wood)
    box(.40, .08, .05, (0, fy - .01, Z0 + .72), wood)
    dj = joint(None, (-.13, fy - .02, Z0 + .01)); dj.rotation_euler = (0, 0, R(-38))
    for k in range(5): box(.046, .02, .66, (.026 + k * .049, 0, .33), mat(['#8a5a30', '#7a4d28', '#936236'][k % 3], .8, noise=.2, scale=18, grain=(3, 3, .4)), dj)
    for z in (.12, .54): box(.24, .03, .03, (.125, -.008, z), wood, dj)
    box(.42, .16, .06, (0, fy - .15, .05), mat('#a99a80', .9, noise=.2, scale=12)); box(.36, .10, .05, (0, fy - .08, .10), mat('#b8a98e', .9, noise=.2, scale=12))
    # window in the right-hand wall (+X) with lattice and a propped mat
    fx = X + .002
    box(.03, .22, .19, (fx - .008, -.25, Z0 + .48), dark)
    for y in (-.36, -.14): box(.05, .03, .24, (fx, y, Z0 + .48), wood)
    for z in (.37, .59): box(.05, .26, .03, (fx, -.25, Z0 + z), wood)
    for y in (-.30, -.25, -.20): rod((fx + .012, y, Z0 + .38), (fx + .012, y, Z0 + .58), .008, wood)
    # rows of white dots painted on the wall
    white = mat('#f6ecd6', .9)
    for k in range(9): ball(.012, white, None, (fx - .006, .06 + k * .048, Z0 + .20 + .02 * math.sin(k * 1.6)), (.4, 1, 1), seg=8)
    for k in range(4):
        for s in (-1, 1): ball(.012, white, None, (s * (.25 + k * .055), fy + .006, Z0 + .20 + .02 * math.sin(k * 1.6)), (1, .4, 1), seg=8)
    # thatch: straw bundles in overlapping courses over a hipped frame
    ez, rz, ex, ey, rl = Z0 + H - .03, Z0 + H + .64, X + .20, Y + .20, .30     # eaves, ridge, half sizes, half ridge length
    core = [(-ex + .05, -ey + .05, ez), (ex - .05, -ey + .05, ez), (ex - .05, ey - .05, ez), (-ex + .05, ey - .05, ez), (-rl, 0, rz - .05), (rl, 0, rz - .05)]
    mesh(core, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)], mat('#5b431f', 1), smooth=False)
    V, F, C = [], [], []
    tones = ['#d9b25a', '#c99c45', '#e6c673', '#b98a3a', '#cfa650', '#a87a34']
    def edge(q, side):   # two ends of a horizontal course at height fraction q on each roof face
        x, y = ex + (rl - ex) * q, ey * (1 - q); z = ez + (rz - ez) * (q + .16 * math.sin(math.pi * q) * -.55)
        return {'S': ((-x, -y, z), (x, -y, z)), 'E': ((x, -y, z), (x, y, z)), 'N': ((x, y, z), (-x, y, z)), 'W': ((-x, y, z), (-x, -y, z))}[side]
    courses = 11
    for side in 'NWSE':
        for ci in range(courses):
            q0, q1 = ci / courses, min(1, (ci + 1.9) / courses)
            a0, b0 = map(Vector, edge(q0, side)); a1, b1 = map(Vector, edge(q1, side))
            nb = max(3, int((b0 - a0).length / .020))
            layer = .035 + .012 * (ci % 2)
            nrm = (b0 - a0).cross(a1 - a0).normalized()
            for k in range(nb + 1):
                t = min(1, max(0, (k + rnd.uniform(-.4, .4)) / nb)); lo, hi = a0.lerp(b0, t), a1.lerp(b1, t)
                dn = (lo - hi).normalized(); lo = lo + dn * rnd.uniform(0, .045); w = rnd.uniform(.010, .019)
                sidev = (b0 - a0).normalized() * w; up = nrm * (layer + rnd.uniform(-.006, .012)); i0 = len(V)
                V += [lo - sidev + up * .75, lo + up * 1.35, lo + sidev + up * .75, hi - sidev * .8 + up * .1, hi + up * .5, hi + sidev * .8 + up * .1]
                F += [(i0, i0 + 1, i0 + 4, i0 + 3), (i0 + 1, i0 + 2, i0 + 5, i0 + 4), (i0, i0 + 2, i0 + 1)]
                g = rnd.uniform(.8, 1.12); base = [x * g for x in lin(rnd.choice(tones))]
                C += [[x * .62 for x in base]] * 3 + [base] * 3 if False else [base] * 6
    mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)
    # ridge roll bound with rope, crossed poles at each end
    tube([(-rl - .10 + k * (2 * rl + .2) / 14, 0, rz + .015 + .012 * abs(k - 7) / 7) for k in range(15)], .062, mat('#b88a3c', .95, noise=.35, scale=30, grain=(.4, 4, 4)))
    for k in range(6):
        x = -rl - .04 + k * (2 * rl + .08) / 5
        tube([(x, .068 * math.cos(a), rz + .018 + .068 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], .011, mat('#5e3b1d', .9), closed=True)
    for x in (-rl - .09, rl + .09):
        for s in (-1, 1): rod((x, -s * .11, rz - .10), (x, s * .12, rz + .17), .015, wood, r2=.010)
    # team pennant on a pole by the door
    team = mat(TEAM, .8)
    rod((-.42, -Y - .24, 0), (-.42, -Y - .24, .98), .014, wood); ball(.026, mat('#e0a838', .3, .75), None, (-.42, -Y - .24, 1.0))
    V = []; nn = 8
    for i in range(nn + 1):
        for z in (.94, .70): V.append((-.42 + .30 * i / nn, -Y - .24 + .03 * math.sin(i * 1.1), z - (z - .82) * (i / nn) * .8))
    mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(nn)], team)
    # water pots, firewood, basket of grain
    def pot(x, y, s, m=clay):
        loft([(0, .045 * s, .045 * s), (.05 * s, .085 * s, .085 * s), (.11 * s, .078 * s, .078 * s), (.145 * s, .040 * s, .040 * s), (.175 * s, .055 * s, .055 * s)], m, None, (x, y, .01), sub=4)
        ball(.040 * s, dark, None, (x, y, .01 + .172 * s), (1, 1, .2), seg=12)
        tube([(x + .083 * s * math.cos(a), y + .083 * s * math.sin(a), .01 + .085 * s) for a in (2 * math.pi * i / 18 for i in range(18))], .006 * s, white, closed=True)
    pot(.72, -.70, 1.15); pot(.88, -.58, .85, mat('#9a4524', .7)); pot(.56, -.80, .8)
    for r, cnt in ((0, 5), (1, 4), (2, 3)):
        for k in range(cnt):
            y = .12 + (k + r * .5) * .088; z = .055 + r * .075
            rod((.70, y, z), (.92 + rnd.uniform(-.03, .03), y, z), .042, mat(['#7a4d28', '#6a4122', '#8a5a32'][(k + r) % 3], .9, noise=.3, scale=14))
            ball(.036, mat('#d8b27a', .9), None, (.925, y, z), (.25, 1, 1), seg=10)




def grow(fn, k):
    """A model drawn in smaller units, enlarged k times."""
    def go():
        before = set(bpy.data.objects); fn(); j = joint()
        for o in set(bpy.data.objects) - before - {j}:
            if o.parent is None: o.parent = j
        j.scale = (k,) * 3; bpy.context.view_layer.update()
    return go


STRAW = ['#d9b25a', '#c99c45', '#e6c673', '#b98a3a', '#cfa650', '#a87a34']
CLAY, RUST = '#b5562c', '#9a4524'


def thatch(at, courses, core=True, layer=.05, step=.030, tones=STRAW, closed=False):
    """Straw bundles in overlapping courses over any roof surface: at(q, t) gives a point, q from eaves 0 to top 1, t from 0 to 1 along the course, anticlockwise from above."""
    V, F, C = [], [], []; pal = [lin(c) for c in tones]; n = 40
    if core:
        P = [at(i / 10, k / n) - UPZ * .03 for i in range(11) for k in range(n + 1)]
        mesh(P, [(i * (n + 1) + k, i * (n + 1) + k + 1, i * (n + 1) + k + n + 2, i * (n + 1) + k + n + 1) for i in range(10) for k in range(n)], mat('#5b431f', 1), smooth=False)
    for ci in range(courses):
        q0, q1 = ci / courses, min(1, (ci + 1.9) / courses); ln = sum((at(q0, (k + 1) / n) - at(q0, k / n)).length for k in range(n)); nb = max(5, int(ln / step))
        for k in range(nb + (not closed)):
            t = min(1, max(0, (k + rnd.uniform(-.4, .4)) / nb)); lo, hi = at(q0, t), at(q1, t); side = (at(q0, min(1, t + .01)) - at(q0, max(0, t - .01))).normalized()
            dn = (lo - hi).normalized(); nrm = side.cross(-dn).normalized(); lo = lo + dn * rnd.uniform(0, .065); sv = side * rnd.uniform(.014, .027); up = nrm * (layer + .017 * (ci % 2) + rnd.uniform(-.008, .017)); i0 = len(V)
            V += [lo - sv + up * .75, lo + up * 1.35, lo + sv + up * .75, hi - sv * .7 + up * .1, hi + up * .5, hi + sv * .7 + up * .1]
            F += [(i0, i0 + 1, i0 + 4, i0 + 3), (i0 + 1, i0 + 2, i0 + 5, i0 + 4), (i0, i0 + 2, i0 + 1)]
            g = rnd.uniform(.8, 1.12); C += [[x * g for x in rnd.choice(pal)]] * 6
    return mesh(V, F, mat('#ffffff', .95, vcol=True), cols=C, smooth=False)


UPZ = Vector((0, 0, 1))


def cone(c, r, z0, z1, sag=.10):
    """Surface of a conical roof with a slight hollow in its slope."""
    def at(q, t):
        a = 6.28318 * t; k = r * (1 - q) + .012; return Vector((c[0] + k * math.cos(a), c[1] + k * math.sin(a), z0 + (z1 - z0) * (q - sag * math.sin(math.pi * q))))
    return at


def pot(x, y, s, col=CLAY, z=.01):
    white = mat('#f6ecd6', .9)
    loft([(0, .07 * s, .07 * s), (.07 * s, .125 * s, .125 * s), (.16 * s, .115 * s, .115 * s), (.21 * s, .058 * s, .058 * s), (.255 * s, .08 * s, .08 * s)], mat(col, .7, noise=.1), None, (x, y, z), sub=4)
    ball(.058 * s, mat('#1d120b', 1), None, (x, y, z + .25 * s), (1, 1, .2), seg=12)
    tube([(x + .122 * s * math.cos(a), y + .122 * s * math.sin(a), z + .12 * s) for a in (.349 * i for i in range(18))], .010, white, closed=True)


def ground(rx, ry, cx=0., cy=0., wob=.05):
    n = 48; v = [(cx, cy, .012)]
    for k in range(n):
        a = 6.28318 * k / n; q = 1 / max(abs(math.cos(a)), abs(math.sin(a))); r = min(q, 1.2) * (.92 + wob * math.sin(a * 5) + rnd.uniform(-.025, .025)); v.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a), .006))
    mesh(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat('#a37a4c', 1, noise=.22, scale=9), smooth=False)


def cloth(a, b, drop, wave=.03, n=12, rows=6):
    """Team cloth hung over a line from a to b."""
    a, b = Vector(a), Vector(b); s = (b - a).normalized().cross(UPZ); V = []
    for i in range(n + 1):
        for j in range(rows + 1): t = i / n; V.append(a.lerp(b, t) - UPZ * (.05 * math.sin(math.pi * t) + drop * j / rows) + s * (wave * math.sin(i * 1.5) * j / rows + .02))
    w = rows + 1; mesh(V, [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(n) for j in range(rows)], mat(TEAM, .8))


def house2():
    """Round wattle-and-daub hut, conical thatch, a small raised grain store and a woven fence."""
    mud = mat('#e6c68c', .95, noise=.18, scale=5, bump=.5); wood = mat('#6d4526', .85, noise=.35, scale=10, bump=.5, grain=(3, 3, .5)); dark = mat('#1d120b', 1); twig = mat('#8a6238', .9, noise=.3, scale=16); white = mat('#f6ecd6', .9)
    cx, cy, r, z0, h = -.20, .04, .70, .12, 1.24; O = lambda a, q, z: (cx + q * math.cos(R(a)), cy + q * math.sin(R(a)), z)
    ground(1.0, 1.0); loft([(0, r + .15, r + .15), (.09, r + .13, r + .13), (z0, r + .10, r + .10)], mat('#8d6b49', .95, noise=.25, scale=6, bump=.8), None, (cx, cy, 0), seg=40, sub=2)
    loft([(z0 - .01, r, r), (z0 + h * .5, r - .012, r - .012), (z0 + h, r - .03, r - .03)], mud, None, (cx, cy, 0), seg=48, sub=3)
    loft([(z0, r + .012, r + .012), (z0 + .20, r + .004, r + .004)], mat('#b0603a', .95, noise=.12, scale=6), None, (cx, cy, 0), seg=48, sub=1)
    D = -72        # the door looks a little towards the viewer
    for a in range(-110 + 0, 250, 36):
        if abs(a - D) > 20: rod(O(a, r + .015, z0 - .03), O(a, r - .01, z0 + h + .03), .038, wood, r2=.032)
    j = joint(None, O(D, r - .02, z0)); j.rotation_euler = (0, 0, R(D + 90))     # in here -Y is outwards
    box(.42, .10, 1.08, (0, 0, .54), dark, j)
    for x in (-.235, .235): box(.07, .15, 1.12, (x, -.02, .56), wood, j)
    box(.62, .17, .075, (0, -.02, 1.11), wood, j); box(.62, .26, .09, (0, -.20, -.07), mat('#a99a80', .9, noise=.2, scale=8), j); box(.50, .16, .08, (0, -.12, -.01), mat('#b8a98e', .9, noise=.2, scale=8), j)
    for k in range(4): box(.052, .03, 1.0, (-.17 + k * .056, -.05, .52), mat(['#8a5a30', '#7a4d28', '#936236'][k % 3], .8, noise=.2, scale=14, grain=(3, 3, .4)), j)   # half shut
    for z in (.2, .8): box(.24, .035, .05, (-.085, -.07, z), wood, j)
    # daub fallen away, showing the woven sticks
    P = -22; pz = .74
    loft([(-.17, .02, .02), (-.10, .15, .02), (.02, .19, .02), (.12, .13, .02), (.17, .02, .02)], mat('#4a3018', 1), None, O(P, r - .012, pz), (0, 0, P + 90), seg=14, sub=3)
    for k in range(5):
        z = pz - .12 + k * .06; w = (.10, .16, .18, .16, .10)[k] / r * 57.3; tube([O(P - w + 2 * w * i / 8, r + .012 + .012 * (-1) ** (i + k), z) for i in range(9)], .018, twig, seg=6)
    for a in (-10, 0, 10): rod(O(P + a, r + .012, pz - .13), O(P + a, r + .008, pz + .13), .014, wood)
    for k in range(15):      # painted dots round the wall
        a = -165 + k * 12.5
        if abs(a - D) > 26: ball(.021, white, None, O(a, r + .004, z0 + .29 + .03 * (k % 2)), seg=8)
    # roof
    ez, tz = z0 + h - .06, 2.60; tube([O(a, r + .10, z0 + h + .03) for a in range(0, 360, 15)], .032, wood, closed=True)
    for a in range(0, 360, 15): rod(O(a, r - .02, z0 + h + .12), O(a, r + .19, ez + .01), .022, wood)
    thatch(cone((cx, cy), r + .21, ez, tz), 13, closed=True)
    rope = mat('#5e3b1d', .9); loft([(0, .13, .13), (.10, .095, .095), (.19, .06, .06), (.30, .085, .085), (.34, .02, .02)], mat('#b88a3c', .95, noise=.35, scale=20, grain=(4, 4, .4)), None, (cx, cy, tz - .12), seg=16)
    for z, q in ((tz - .03, .105), (tz + .065, .068)): tube([(cx + q * math.cos(a), cy + q * math.sin(a), z) for a in (.449 * i for i in range(14))], .018, rope, closed=True)
    # grain store on legs
    sx, sy = .70, .62; q = .26
    for a in (45, 135, 225, 315): rod((sx + .2 * math.cos(R(a)), sy + .2 * math.sin(R(a)), 0), (sx + .2 * math.cos(R(a)), sy + .2 * math.sin(R(a)), .30), .034, wood)
    loft([(.27, q + .05, q + .05), (.32, q + .05, q + .05)], wood, None, (sx, sy, 0), sub=1); loft([(.30, q - .04, q - .04), (.45, q, q), (.80, q, q), (.92, q - .03, q - .03)], twig, None, (sx, sy, 0), seg=28)
    for k in range(6): tube([(sx + (q + .012 + .01 * (-1) ** (i + k)) * math.cos(.2618 * i), sy + (q + .012 + .01 * (-1) ** (i + k)) * math.sin(.2618 * i), .38 + k * .085) for i in range(24)], .024, mat(['#a87c48', '#8f6538'][k % 2], .9), closed=True, seg=6)
    thatch(cone((sx, sy), q + .15, .84, 1.38), 6, closed=True); ball(.05, rope, None, (sx, sy, 1.42))
    # woven fence round the front corner with cloth thrown over it
    F = [(.92, .14), (.92, -.18), (.92, -.50), (.89, -.80), (.78, -.90), (.50, -.93), (.22, -.93)]; pts = [Vector((x, y, 0)) for x, y in F]
    for p in pts: rod(p, p + UPZ * .42, .028, wood, r2=.02)
    for k in range(5):
        V = []
        for i in range(len(pts) - 1):
            d = pts[i + 1] - pts[i]; s = d.normalized().cross(UPZ) * .032 * (-1) ** k
            V += [pts[i] + s * (-1) ** i + UPZ * (.08 + k * .07), pts[i].lerp(pts[i + 1], .5) + UPZ * (.08 + k * .07)]
        tube([tuple(v) for v in V + [pts[-1] + UPZ * (.08 + k * .07)]], .03, mat(['#a87c48', '#8f6538', '#9a7040'][k % 3], .9, noise=.2, scale=14), seg=6)
    cloth((.985, -.50, .46), (.985, -.08, .46), .32, .008)
    pot(.62, -.60, 1.25); pot(.76, -.36, .95, RUST); pot(.44, -.74, .85)
    # pennant by the door
    px, py = -.58, -.95; rod((px, py, 0), (px, py, 1.12), .022, wood); ball(.04, mat('#e0a838', .3, .75), None, (px, py, 1.15)); V = []
    for i in range(9):
        for z in (1.07, .75): V.append((px + .42 * i / 8, py + .04 * math.sin(i * 1.1), z - (z - .91) * (i / 8) * .8))
    mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], mat(TEAM, .8))


def house3():
    """Oblong mud-brick house under a barrel-vaulted thatch, with a walled yard."""
    brick = [lin(c) for c in ('#c9925a', '#bd8450', '#d29e66', '#b57a48')]; wood = mat('#6d4526', .85, noise=.35, scale=10, bump=.5, grain=(3, 3, .5)); dark = mat('#1d120b', 1); white = mat('#f6ecd6', .9); rope = mat('#5e3b1d', .9); lime = mat('#ecd3a0', .95, noise=.16, scale=5, bump=.5)
    X, Y, cy, z0, h = .84, .52, .34, .10, 1.06; fy, fx = cy - Y, X
    ground(1.0, 1.0); box(2 * X + .16, 2 * Y + .16, z0, (0, cy, z0 / 2), mat('#8d6b49', .95, noise=.25, scale=6, bump=.8))
    V, F, C = [], [], []
    def bricks(a, b, z, top, out, bw=.17, bh=.085, depth=.05):      # courses of mud bricks with recessed joints
        a, b = Vector(a), Vector(b); L = (b - a).length; d = (b - a) / L; o = Vector(out); row = 0
        while z < (top if not callable(top) else 9):
            x = -(row % 2) * bw / 2; any_ = False
            while x < L:
                p, q = max(0, x) + .009, min(L, x + bw) - .009
                if q - p > .02 and (not callable(top) or top((p + q) / 2, z + bh)):
                    any_ = True; g = rnd.choice(brick); k = rnd.uniform(.88, 1.1); e = o * rnd.uniform(-.006, .008); i0 = len(V); lo, hi = UPZ * (z + .008), UPZ * (z + bh - .008)
                    V.extend([a + d * p + lo + e, a + d * q + lo + e, a + d * q + hi + e, a + d * p + hi + e] + [a + d * p + lo - o * depth, a + d * q + lo - o * depth, a + d * q + hi - o * depth, a + d * p + hi - o * depth]); F.extend([(i0, i0 + 1, i0 + 2, i0 + 3), (i0 + 3, i0 + 2, i0 + 6, i0 + 7), (i0 + 1, i0 + 5, i0 + 6, i0 + 2), (i0, i0 + 3, i0 + 7, i0 + 4), (i0, i0 + 4, i0 + 5, i0 + 1)]); C.extend([[c * k for c in g]] * 8)
                x += bw
            z += bh; row += 1
            if callable(top) and not any_: break
    mortar = mat('#7d5a38', 1); box(2 * X - .03, 2 * Y - .03, h, (0, cy, z0 + h / 2), mortar)
    # the roof: a pointed barrel along X, its ridge dipping in the middle
    ez, rz, ry = z0 + h - .06, 2.16, Y + .15
    def arch(u, x, w=ry, grow=0.):      # u from -1 (front eave) to 1 (back eave)
        s = (x / (X + .16)) ** 2; k = 1 - abs(u); prof = math.sin(math.pi / 2 * min(1, k * 1.0)) ** .80 * .93 + .07 * k
        yy = math.sin(math.pi / 2 * abs(u)) ** 1.0; return Vector((x, cy + math.copysign(w * yy, u), ez + (rz - ez - grow + .15 * s) * prof))
    xe = X + .16
    bricks((-X, fy, 0), (X, fy, 0), z0, z0 + h, (0, -1, 0))
    inside = lambda y, z: z < arch(math.asin(min(1, abs(y - Y) / ry)) / (math.pi / 2), X).z - .07
    bricks((X, fy, 0), (X, cy + Y, 0), z0, inside, (1, 0, 0)); mesh(V, F, mat('#ffffff', .95, noise=.14, scale=8, bump=.4, vcol=True), cols=C, smooth=False)
    gable = [arch(-1 + 2 * k / 24, X - .03) - UPZ * .06 for k in range(25)]; mesh([(X - .03, cy, z0)] + gable, [(0, k + 1, k + 2) for k in range(24)], mortar, smooth=False)
    thatch(lambda q, t: arch(-1 + q, -xe + 2 * xe * t), 14); thatch(lambda q, t: arch(1 - q, xe - 2 * xe * t), 10)
    for x, m, g in ((xe + .03, mat('#b88a3c', .95, noise=.35, scale=18), .055), (xe - .07, wood, .036)):       # rolled straw edge, timber arch below
        tube([tuple(arch(-1 + 2 * k / 28, x) + UPZ * (.015 if g > .05 else -.09)) for k in range(29)], g, m)
    for k in range(9): p = arch(-1 + 2 * (k + .5) / 9, xe + .03); tube([tuple(p + Vector((.0, .066 * math.cos(a), .015 + .066 * math.sin(a)))) for a in (.6283 * i for i in range(10))], .016, rope, closed=True, seg=6)
    for k in range(1, 8): p = arch(-1 + 2 * k / 8, X); rod(p - UPZ * .10 - Vector((.05, 0, 0)), p + Vector((.17, 0, -.10)), .024, wood)        # purlin ends
    n = 18; tube([tuple(arch(0, -xe - .05 + (2 * xe + .1) * k / n) + UPZ * .05) for k in range(n + 1)], .085, mat('#b88a3c', .95, noise=.35, scale=20, grain=(.4, 4, 4)))
    for k in range(8): p = arch(0, -xe + 2 * xe * k / 7); tube([(p.x, p.y + .095 * math.cos(a), p.z + .05 + .095 * math.sin(a)) for a in (.449 * i for i in range(14))], .017, rope, closed=True)
    for x in (-xe - .02, xe + .02): p = arch(0, x) + UPZ * .12; loft([(0, .05, .05), (.06, .065, .065), (.12, .03, .03), (.17, .045, .045), (.26, .008, .008)], mat(CLAY, .7), None, p, seg=12)
    # door in the gable end
    dy = cy - .04; box(.06, .42, 1.06, (fx, dy, z0 + .53), dark)
    for y in (-.25, .25): box(.12, .075, 1.12, (fx + .02, dy + y, z0 + .56), wood)
    box(.14, .68, .08, (fx + .02, dy, z0 + 1.13), wood); box(.20, .60, .09, (fx + .16, dy, .055), mat('#b8a98e', .9, noise=.2, scale=8))
    dj = joint(None, (fx + .05, dy + .21, z0 + .02)); dj.rotation_euler = (0, 0, R(-62))
    for k in range(5): box(.03, .070, 1.0, (0, -.036 - k * .072, .51), mat(['#8a5a30', '#7a4d28', '#936236'][k % 3], .8, noise=.2, scale=14, grain=(3, 3, .4)), dj)
    for z in (.2, .8): box(.05, .35, .05, (.02, -.18, z), wood, dj)
    box(.04, .20, .16, (fx + .0, dy, 1.56), dark)       # smoke hole
    for y in (-.05, .05): rod((fx + .025, dy + y, 1.47), (fx + .025, dy + y, 1.65), .014, wood)
    for z in (1.47, 1.65): box(.06, .28, .04, (fx + .01, dy, z), wood)
    # barred window in the long wall, limewashed surround
    for wx in (-.42, .36):
        box(.44, .03, .42, (wx, fy - .008, z0 + .56), lime); box(.28, .04, .26, (wx, fy - .014, z0 + .56), dark)
        for x in (-.15, .15): box(.045, .07, .33, (wx + x, fy - .02, z0 + .56), wood)
        for z in (.42, .70): box(.36, .07, .045, (wx, fy - .02, z0 + z), wood)
        for x in (-.07, 0, .07): rod((wx + x, fy - .035, z0 + .43), (wx + x, fy - .035, z0 + .69), .014, wood)
    # yard wall with a rounded, limewashed top
    def wall(a, b, hh, w=.11):
        a, b = Vector(a), Vector(b); d = b - a; an = math.degrees(math.atan2(d.y, d.x)); c = (a + b) / 2
        box(d.length + w, w, hh, (c.x, c.y, hh / 2), mat('#c08a56', .95, noise=.25, scale=8, bump=.8), None, (0, 0, an)); u = d.normalized() * .06
        tube([tuple(a - u + UPZ * hh), tuple(a.lerp(b, .33) + UPZ * (hh + .012)), tuple(a.lerp(b, .66) + UPZ * (hh - .008)), tuple(b + u + UPZ * hh)], .072, lime, seg=10)
        ball(.072, lime, None, a - u + UPZ * hh); ball(.072, lime, None, b + u + UPZ * hh)
    wall((-.92, -.26, 0), (-.92, -.92, 0), .335, .10); wall((-.92, -.92, 0), (.18, -.92, 0), .34); wall((.92, -.92, 0), (.92, -.50, 0), .335, .10); wall((.92, -.92, 0), (.66, -.92, 0), .34)
    # washing line
    for x in (-.84, .10): rod((x, -.62, 0), (x, -.62, 1.02), .026, wood, r2=.02)
    tube([(-.84 + .94 * k / 8, -.62, .98 - .05 * math.sin(math.pi * k / 8)) for k in range(9)], .012, rope); cloth((-.72, -.62, .98), (-.18, -.62, .98), .46, .035)
    # grain jar as high as a man's waist, pots, quern
    loft([(0, .12, .12), (.12, .21, .21), (.34, .24, .24), (.54, .17, .17), (.60, .12, .12), (.66, .15, .15)], mat('#a8602f', .7, noise=.12), None, (.62, -.44, .01)); loft([(0, .15, .15), (.03, .16, .16), (.06, .03, .03), (.10, .035, .035)], wood, None, (.62, -.44, .67))
    for z, q in ((.28, .238), (.40, .232)): tube([(.62 + q * math.cos(a), -.44 + q * math.sin(a), z) for a in (.349 * i for i in range(18))], .013, white, closed=True)
    pot(.36, -.58, 1.0, RUST); pot(.80, -.70, .85)


run({'house': dict(fn=grow(house, 1.45), size=2, up=170), 'house2': dict(fn=house2, size=2, up=170), 'house3': dict(fn=house3, size=2, up=170)})
