"""Button pictures of the studies of the Vidyapitha (js/vidya.js): each one thing, plain, lit and coloured like the pictures of the improvements (gains.py).

    python3 tools/blender/studies.py assets/ui all              every one, i_<key>.png
    python3 tools/blender/studies.py <outdir> reach1,ghati      some of them

No sacred sign, no figure of a god, no person. Animals only as a head in profile (horse, elephant), unharmed.
"""
from gains import *

green = lambda c='#5f8f3a': mat(c, .8, 0, .25, 9)
stone = lambda c='#a69c8a': mat(c, .9, 0, .25, 5, .8)
palm = lambda: mat('#e6d4a0', .85, 0, .12, 14)
rope = lambda: mat('#d8b878', .9, .2, 0, 30)
gold = lambda: bronze(BRONZE_L)
rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arrow(p, a, b, r=.026, head=.2, feathers=True):
    """An arrow from a (nock) to b (point)."""
    a, b = V(a), V(b); d = (b - a).normalized(); n = V((-d.y, d.x, 0)); rod(a, b - d * head * .8, r, ash(), p, seg=8); rod(b - d * head, b, r * 2.6, steel('#dfe8ee'), p, r2=.004, seg=8)
    if feathers:
        for s in (-1, 1): mesh([a + d * .04, a + d * .08 + n * s * .085, a + d * .30 + n * s * .085, a + d * .34], [(0, 1, 2, 3)], plain('#f4efe2'), p, smooth=False)


def bow(p, at=(0, 0, 0), rz=0, k=1., draw=0.):
    """A strung bow, its string along the left; draw pulls the string back."""
    q = child(p, at, rz, k); a = [V(c) for c in spline([(-.62 + draw * .3, 1.0 - draw * .1, 0), (-.24, .8, 0), (.16, .36, 0), (.26, 0, 0), (.16, -.36, 0), (-.24, -.8, 0), (-.62 + draw * .3, -1.0 + draw * .1, 0)], 5)]
    tube(a, .07, ash(), q, 10); rod((.25, -.16, 0), (.25, .16, 0), .105, lac('#8e2a1c'), q, seg=12); s = plain('#f2e6c8'); mid = (-.6 - draw, 0, .02)
    rod(tuple(a[0]), mid, .024, s, q, seg=6); rod(mid, tuple(a[-1]), .024, s, q, seg=6)
    for c in (a[0], a[-1]): ball(.07, lac('#8e2a1c'), q, tuple(c), seg=8)
    return q, mid


def reach1():
    """Long Draw: a bow drawn to the full, the arrow on the string."""
    p = flat((-10, 10, 0)); q, mid = bow(p, (.34, 0, 0), -14, 1., .5); arrow(q, (mid[0], 0, .05), (.86, 0, .05), .03, .26)


def reach2():
    """Master Bowmen: three arrows together in the very middle of a far mark."""
    p = flat((-10, 10, 0)); st, dk = mat('#ecd49a', .95, 0, .2, 16), mat('#7a4a22', .95, 0, .15, 16)
    for r, m, z in ((.92, mat('#d2a552', .95, 0, .3, 16), 0), (.82, st, .03), (.62, dk, .05), (.42, st, .07), (.22, lac('#b02c22'), .09)): rod((0, -.08, z - .03), (0, -.08, z), r, m, p, seg=36)
    for a, b in (((-.95, .78, .9), (-.04, -.04, .1)), ((-.5, 1.05, .9), (.06, -.02, .1)), ((-1.05, .3, .9), (.0, -.14, .1))): arrow(p, a, b, .028, .0)


def ranks():
    """Closed Ranks: three round shields edge over edge, the spear points above them."""
    p = flat((-8, 10, 0))
    for x in (-.62, 0, .62): rod((x + .22, -.2, -.12), (x + .22, 1.02, -.12), .035, ash(), p, seg=8); slab([(x + .14, .9), (x + .30, .9), (x + .22, 1.22)], -.15, -.09, steel('#dfe8ee'), p, .01)
    for k, x in enumerate((-.62, 0, .62)):
        z = k * .08; rod((x, -.22, z), (x, -.22, z + .06), .5, lac(['#8e2a1c', '#6e2417', '#8e2a1c'][k]), p, seg=36); tube(ringpts(.47, .47, z + .06, n=36, cx=x, cy=-.22), .04, gold(), p, 8, True); ball(.13, gold(), p, (x, -.22, z + .07), (1, 1, .6), seg=14)
        for a in range(4): c, s = math.cos(a * math.pi / 2 + .8), math.sin(a * math.pi / 2 + .8); ball(.045, gold(), p, (x + .28 * c, -.22 + .28 * s, z + .07), seg=8)


def volley():
    """Matchlock Drill: the long gun with its lock and the glowing match, and a powder flask."""
    p = flat((-10, 14, 0)); q = child(p, (0, .1, 0), 24); w = wood(TEAK_L)
    slab([(-1.1, -.2), (-.72, -.02), (-.3, -.03), (-.3, .11), (-.74, .13), (-1.02, .22), (-1.18, .12)], -.07, .07, w, q, .04); rod((-.34, .05, 0), (.62, .05, 0), .075, w, q, seg=10)
    rod((-.4, .1, 0), (1.12, .1, 0), .05, dark(), q, seg=12); rod((1.06, .1, 0), (1.14, .1, 0), .065, steel(), q, seg=12)
    for x in (-.1, .34, .74): rod((x - .03, .075, 0), (x + .03, .075, 0), .092, gold(), q, seg=12)
    tube([V(c) for c in spline([(-.36, .2, .08), (-.46, .38, .08), (-.3, .44, .08), (-.24, .26, .08)], 5)], .028, steel(), q, 6); ball(.045, mat('#ff7a2a', .4), q, (-.24, .24, .08), seg=8)
    tube([V(c) for c in spline([(-.46, .36, .08), (-.62, .2, .1), (-.5, -.02, .12), (-.66, -.2, .1)], 5)], .024, rope(), q, 6)
    f = child(p, (.62, -.62, .1), -20); ball(.26, lac('#7a3a1a'), f, (0, 0, 0), (1, 1.2, .6), seg=18); rod((0, .26, 0), (0, .46, 0), .07, gold(), f, r2=.045, seg=10); tube(ringpts(.2, .24, 0, n=20), .02, gold(), f, 6, True)


def leafy(p, at, rz=0, k=1., n=4, c='#5f8f3a'):
    """A sprig: a stem with pairs of pointed leaves."""
    q = child(p, at, rz, k); rod((0, 0, 0), (0, .9, 0), .026, green('#4a7030'), q, seg=6)
    for i in range(n):
        y = .14 + i * .2; s = 1 - i * .12
        for e in (-1, 1): slab([(0, y), (e * .2 * s, y + .06), (e * .34 * s, y + .22), (e * .12 * s, y + .17)][::e], -.02, .02, green(c), q, .01)
    slab([(0, .86), (.09, 1.0), (0, 1.16), (-.09, 1.0)], -.02, .02, green(c), q, .01); return q


def physician():
    """Village Physician: the stone mortar and pestle, healing leaves beside it."""
    p = flat((-12, 12, 0)); st = stone('#8d8478')
    slab([(-.62, .16), (.62, .16), (.5, -.52), (.34, -.74), (-.34, -.74), (-.5, -.52)], -.3, .3, st, p, .12); slab(rect(-.7, .7, .1, .26), -.34, .34, stone('#9c9488'), p, .05); slab(rect(-.44, .44, -.9, -.72), -.26, .26, st, p, .05)
    rod((.1, .2, .1), (.62, 1.02, .2), .1, stone('#6f675c'), p, r2=.07, seg=12); ball(.1, stone('#6f675c'), p, (.62, 1.02, .2), seg=10)
    leafy(p, (-.86, -.1, .36), 28, .78); leafy(p, (-.5, .26, -.1), -8, .6, 3, '#78a64e')


def surgeons():
    """Field Surgeons: a roll of clean cloth, a small knife and a curved needle with its thread."""
    p = flat((-12, 12, 0)); c = cloth('#f1e6cc')
    rod((-.7, -.5, 0), (.1, -.5, 0), .34, c, p, seg=24); tube(ringpts(.2, .2, 0, n=18), .02, cloth('#cdbb92'), child(p, (-.71, -.5, 0), 0, 1., 0, 90), 5, True)
    slab([(.08, -.84), (1.0, -.84), (1.0, -.72), (.9, -.2), (.08, -.2)], -.02, .02, c, p, .01); slab(rect(.08, 1.0, -.62, -.56), .0, .03, cloth('#8e2a1c'), p)
    q = child(p, (-.1, .52, .1), 28); slab([(-.2, -.07), (.62, -.07), (.86, .0), (.62, .09), (-.2, .07)], -.025, .025, steel('#dfe8ee'), q, .01); rod((-.78, 0, 0), (-.2, 0, 0), .07, gold(), q, seg=10); rod((-.24, 0, 0), (-.18, 0, 0), .09, dark(), q, seg=10)
    n = [V((.2 + .34 * math.cos(a), .2 + .34 * math.sin(a), .12)) for a in [math.radians(d) for d in range(-150, 31, 20)]]; tube(n, .022, steel(), p, 6)
    tube([V(c2) for c2 in spline([tuple(n[0]), (-.3, .1, .12), (-.5, -.1, .2), (-.3, -.2, .3)], 5)], .012, cloth('#8e2a1c'), p, 5)


def herbs():
    """Healing Herbs: a clay pot with a flowering plant, and a tied bundle of dried leaves."""
    p = flat((-10, 10, 0)); clay = mat('#a9502b', .8, 0, .2, 8)
    slab([(-.44, -.3), (.44, -.3), (.34, -.9), (-.34, -.9)], -.3, .3, clay, p, .1); slab(rect(-.5, .5, -.34, -.2), -.34, .34, mat('#8f4526', .8), p, .04)
    for x, rz, k, c in ((-.1, 14, .9, '#5f8f3a'), (.12, -16, .8, '#78a64e'), (0, 0, 1.05, '#4f7a2e')): leafy(p, (x, -.26, 0), rz, k, 4, c)
    for x, y in ((-.42, .56), (.44, .42), (.02, .98)):
        for a in range(5): ball(.07, plain('#f4efe2'), p, (x + .09 * math.cos(a * 1.257), y + .09 * math.sin(a * 1.257), .1), (1, 1, .5), seg=8)
        ball(.06, plain('#f2c230'), p, (x, y, .13), seg=8)


def horse_head(p, at=(0, 0, 0), k=1., col='#8a5a38'):
    """A horse's head and neck in profile, looking left, with a plain halter."""
    q = child(p, at, 0, k); m = mat(col, .8, 0, .2, 7); dk = mat('#2a1a12', .8)
    slab([(-.02, -.9), (.74, -.9), (.66, -.2), (.5, .3), (.3, .66), (.06, .78), (-.2, .3), (-.1, -.3)], -.16, .16, m, q, .14)                                  # the neck
    slab([(.1, .82), (-.06, .5), (-.42, .1), (-.84, -.28), (-.96, -.26), (-1.0, -.06), (-.86, .14), (-.5, .56), (-.22, .92), (.0, .98)], -.13, .2, m, q, .12)     # the head
    slab([(-.1, .9), (-.06, 1.24), (.08, 1.0)], .0, .12, m, q, .03); slab([(.06, .9), (.16, 1.2), (.24, .92)], -.12, .0, mat('#74482a', .8), q, .03)             # ears
    tube([V(c) for c in spline([(.12, .96, .1), (.46, .6, .14), (.66, .1, .14), (.78, -.5, .12), (.8, -.9, .1)], 5)], .11, dk, q, 8)                              # the mane
    ball(.055, dk, q, (-.34, .5, .2), seg=8); ball(.035, dk, q, (-.92, -.12, .2), seg=6)
    h = lac('#8e2a1c'); tube([V((-.7, -.14, .22)), V((-.62, .08, .24)), V((-.5, .3, .22))], .032, h, q, 6); tube([V((-.56, .2, .23)), V((-.2, .52, .24)), V((.04, .8, .2))], .032, h, q, 6); ball(.05, gold(), q, (-.57, .2, .25), seg=8)
    return q


def horsecare():
    """Horse Care: a horseshoe with its nail holes, and a sheaf of green fodder."""
    p = flat((-8, 8, 0)); st = steel(); pts = [V((.78 * math.cos(a) * (1 - .12 * max(0, -math.sin(a))), .1 + .86 * math.sin(a), 0)) for a in [math.radians(-62 + k * 304 / 22) for k in range(23)]]
    tube(pts, .15, st, p, 10)
    for k in (3, 6, 9, 13, 16, 19): ball(.045, plain('#1d1712'), p, (pts[k].x, pts[k].y, .14), (1, 1, .5), seg=8)
    for k in range(9): a = math.radians(50 + k * 10); rod((0, -.62, .1), (.52 * math.cos(a), -.62 + .62 * math.sin(a), .1 + .01 * k), .034, green(['#6d9c44', '#55853a', '#78a64e'][k % 3]), p, r2=.008, seg=6)
    rod((-.14, -.5, .14), (.14, -.5, .14), .06, rope(), p, seg=8)


def elephantcare():
    """Elephant Care: an elephant's head in profile, a leafy branch in the curl of its trunk."""
    p = flat((-8, 8, 0)); g = mat('#8f8a88', .85, 0, .25, 5, .5); d = mat('#777271', .85, 0, .25, 5, .5)
    slab([(.2, .5), (.62, .9), (1.02, .7), (1.1, .1), (.92, -.5), (.6, -.62), (.34, -.2)], -.18, -.04, d, p, .06)                                                # the ear
    ball(.62, g, p, (-.04, .34, 0), (1, 1.05, .5), seg=24); ball(.3, g, p, (-.2, .82, .02), (1.1, .8, .5), seg=16)
    t = spline([(-.44, .2, .1), (-.72, -.2, .12), (-.76, -.62, .12), (-.56, -.9, .12), (-.3, -.78, .14), (-.34, -.56, .14)], 5); n = len(t)
    for i in range(n - 1): rod(t[i], t[i + 1], .26 - .16 * i / n, g, p, r2=.26 - .16 * (i + 1) / n, seg=14)
    tube([V(c) for c in spline([(-.3, -.06, .2), (-.56, -.3, .3), (-.86, -.36, .34)], 5)], .06, plain('#f1e6cc', .4), p, 9); ball(.05, plain('#1c1410'), p, (-.2, .46, .3), seg=8)
    leafy(p, (-.36, -.74, .3), -50, .62, 3, '#6d9c44'); tube(ringpts(.14, .14, .26, n=14, cx=.2, cy=.82), .02, gold(), p, 5, True)


def drums():
    """Signal Drums: a great kettle drum, seen a little from above, with its two sticks."""
    p = flat((-10, 8, 0)); c = mat('#b8683a', .4, .6, .15, 8); q = child(p, (0, -.2, 0), 0, 1., 38)
    rod((0, -.8, 0), (0, -.5, 0), .34, c, q, r2=.74, seg=36); rod((0, -.5, 0), (0, .2, 0), .74, c, q, r2=.92, seg=36); rod((0, .2, 0), (0, .26, 0), .92, plain('#ead9b0'), q, seg=40)
    tube([V((.94 * math.cos(a), .22, .94 * math.sin(a))) for a in [k * math.pi / 20 for k in range(40)]], .05, rope(), q, 6, True)
    for k in range(16): a = k * math.pi / 8; rod((.93 * math.cos(a), .2, .93 * math.sin(a)), (.76 * math.cos(a + .2), -.46, .76 * math.sin(a + .2)), .018, rope(), q, seg=5)
    for s in (-1, 1): rod((s * .1, .3, .7), (s * 1.0, .95, .8), .05, ash(), p, seg=8); ball(.11, lac('#8e2a1c'), p, (s * .1, .3, .7), seg=10)


def scouts():
    """Scouts: the rider's lance with its long pennon, and the prints of his horse."""
    p = flat((-10, 12, 0)); q = child(p, (-.30, -.05, 0), -24); rod((0, -1.15, 0), (0, 1.0, 0), .06, ash(), q, seg=8); slab([(-.11, .96), (.11, .96), (0, 1.36)], -.04, .04, steel('#dfe8ee'), q, .01)
    slab([(.06, .94), (1.15, .78), (.74, .52), (1.15, .26), (.06, .20)], -.03, .03, cloth('#b02c22'), q, .005); slab([(.06, .64), (.80, .56), (.74, .52), (.80, .48), (.06, .50)], -.035, .035, cloth('#e8c040'), q, .003)
    for x, y, a in ((.42, -.86, 20), (.84, -.52, 30)):
        h = child(p, (x, y, 0), a, .34); tube([V((.78 * math.cos(t), .86 * math.sin(t), 0)) for t in [math.radians(-62 + k * 304 / 16) for k in range(17)]], .17, steel('#8f8a84'), h, 8)


def measures():
    """Weights and Measures: a balance with two pans, stone weights below."""
    p = flat((-10, 10, 0)); g = gold(); rod((0, -.86, 0), (0, .8, 0), .055, g, p, seg=10); slab(rect(-.4, .4, -1.0, -.84), -.2, .2, wood(TEAK_L), p, .04); q = child(p, (0, .78, 0), -6)
    rod((-.92, 0, 0), (.92, 0, 0), .04, g, q, seg=8); ball(.08, g, q, (0, 0, 0), seg=10)
    for s in (-1, 1):
        for e in (-.3, 0, .3): rod((s * .9, 0, 0), (s * .9 + e, -.72, .0), .012, rope(), q, seg=4)
        slab([(s * .9 - .36, -.72), (s * .9 + .36, -.72), (s * .9 + .2, -.86), (s * .9 - .2, -.86)], -.2, .2, g, q, .04)
    for x, r in ((-.92, .13), (-.74, .09), (.8, .1)): ball(r, stone('#6f675c'), q, (x, -.66, .1), (1, .8, 1), seg=10)


def book(p, at, rz=0, k=1., n=5, open_=False):
    """A palm-leaf book: long leaves between two boards with a cord."""
    q = child(p, at, rz, k)
    if open_:
        for s in (-1, 1):
            slab(rect(-.86, .86, s * .06 if s > 0 else -.5, .5 if s > 0 else -.06), -.03, .03, palm(), q, .01)
            for j in range(4): y = s * (.14 + j * .09); rod((-.74, y, .04), (.74 - (j % 2) * .3, y, .04), .012, plain('#3a2a1c'), q, seg=4)
        for x in (-.4, .4): ball(.035, plain('#3a2a1c'), q, (x, 0, .03), seg=6)
        return q
    slab(rect(-.86, .86, -.22, .22), -.05, 0, wood(TEAK_D), q, .01)
    for j in range(n): slab(rect(-.84, .84, -.2, .2), j * .04, j * .04 + .03, palm(), q)
    slab(rect(-.86, .86, -.22, .22), n * .04, n * .04 + .05, lac('#8e2a1c'), q, .01)
    for x in (-.4, .4): rod((x, -.24, n * .02), (x, .24, n * .02), n * .028 + .05, rope(), q, seg=8)
    return q


def muster():
    """War Office: the open list with its lines of writing, the iron pen, and a closed book of lists."""
    p = flat((-12, 10, 0)); book(p, (.02, -.5, 0), 8, 1.); book(p, (-.04, .44, .1), -6, 1.05, open_=True); q = child(p, (.5, .3, .3), 40); rod((-.5, 0, 0), (.3, 0, 0), .03, dark(), q, seg=6); rod((.3, 0, 0), (.5, 0, 0), .03, steel(), q, r2=.004, seg=6); ball(.06, gold(), q, (-.5, 0, 0), seg=8)


def roads():
    """Royal Roads: a cart wheel rolling on a paved road, a distance stone beside it."""
    p = flat((-10, 6, 0)); st = stone('#b5aa96'); w = wood(TEAK_D)
    for k in range(6): slab([(-1.0 + k * .34, -.98), (-.7 + k * .34, -.98), (-.7 + k * .34, -.72), (-1.0 + k * .34, -.72)], -.2, .2, stone(['#c9b78f', '#b5a47e'][k % 2]), p, .03)
    c = (-.28, .0, 0); ring = [V((c[0] + .68 * math.cos(a), c[1] + .68 * math.sin(a), 0)) for a in [k * math.pi / 16 for k in range(32)]]
    tube(ring, .085, w, p, 8, True); tube([q for q in [V((c[0] + .78 * math.cos(a), c[1] + .78 * math.sin(a), 0)) for a in [k * math.pi / 16 for k in range(32)]]], .03, steel(), p, 6, True)
    for k in range(8): a = k * math.pi / 4 + .2; rod((c[0], c[1], 0), (c[0] + .64 * math.cos(a), c[1] + .64 * math.sin(a), 0), .045, wood(TEAK), p, seg=6)
    rod((c[0], c[1], -.1), (c[0], c[1], .14), .16, gold(), p, seg=14)
    slab([(.66, -.72), (1.0, -.72), (.98, .3), (.83, .46), (.68, .3)], -.14, .14, st, p, .05); [rod((.72, y, .16), (.94, y, .16), .014, plain('#4a3a2c'), p, seg=4) for y in (.1, -.04, -.18)]


def ghati():
    """Water Clock: the basin of water, seen a little from above, with the small copper bowl floating in it, and the gong that is struck when it sinks."""
    p = flat((-10, 8, 0)); c = mat('#b8683a', .4, .6, .15, 8); blue = mat('#5fb4dc', .15, 0, .1, 6); q = child(p, (-.28, -.3, 0), 0, 1., 40)
    rod((0, -.62, 0), (0, -.46, 0), .36, c, q, r2=.42, seg=30); rod((0, -.46, 0), (0, .1, 0), .42, c, q, r2=.84, seg=36); rod((0, .08, 0), (0, .12, 0), .78, blue, q, seg=36)
    tube([V((.84 * math.cos(a), .1, .84 * math.sin(a))) for a in [k * math.pi / 20 for k in range(40)]], .05, c, q, 6, True)
    rod((.1, .1, .1), (.1, .26, .1), .2, gold(), q, r2=.3, seg=24); rod((.1, .25, .1), (.1, .27, .1), .25, plain('#3a2a1c'), q, seg=24); tube([V((.1 + .3 * math.cos(a), .26, .1 + .3 * math.sin(a))) for a in [k * math.pi / 12 for k in range(24)]], .03, gold(), q, 5, True)
    for x in (.72, 1.08): rod((x, -.9, 0), (x, .9, 0), .04, ash(), p, seg=8)
    rod((.64, .88, 0), (1.16, .88, 0), .04, ash(), p, seg=8); rod((.9, .88, 0), (.9, .62, 0), .012, rope(), p, seg=4); rod((.9, .34, -.03), (.9, .34, .03), .28, gold(), p, seg=28); ball(.07, gold(), p, (.9, .34, .04), seg=8)


def geometry():
    """Builders' Geometry: a knotted cord stretched round three pegs into a true corner, and a plumb line."""
    p = flat((-12, 10, 0)); pts = [(-.86, -.7), (.7, -.7), (-.86, .5)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        rod((a[0], a[1], .1), (b[0], b[1], .1), .028, rope(), p, seg=6); d = math.hypot(b[0] - a[0], b[1] - a[1]); n = round(d / .39)
        for k in range(1, n): ball(.05, plain('#b8935a'), p, (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, .1), seg=6)
    for x, y in pts: rod((x, y, -.2), (x, y, .3), .07, ash(), p, r2=.05, seg=8)
    slab([(-.82, -.66), (-.58, -.66), (-.58, -.42), (-.82, -.42)], .0, .03, lac('#8e2a1c'), p)
    rod((.56, 1.0, .1), (.56, .1, .1), .012, rope(), p, seg=4); slab([(.4, .1), (.72, .1), (.56, -.34)], -.08, .24, gold(), p, .05); rod((.3, 1.0, .1), (.84, 1.0, .1), .04, ash(), p, seg=6)


def calendar():
    """Calendar of the Seasons: the sun and the young moon over ripe ears of rice."""
    p = flat((-10, 10, 0)); g = gold(); rod((-.42, .42, -.04), (-.42, .42, .04), .34, mat('#ffcf4a', .35, .4), p, seg=30)
    for k in range(12): a = k * math.pi / 6; slab([(-.42 + .4 * math.cos(a - .12), .42 + .4 * math.sin(a - .12)), (-.42 + .62 * math.cos(a), .42 + .62 * math.sin(a)), (-.42 + .4 * math.cos(a + .12), .42 + .4 * math.sin(a + .12))], -.02, .02, g, p)
    moon = [(.62 + .34 * math.cos(a), .52 + .34 * math.sin(a)) for a in [math.radians(d) for d in range(-110, 111, 20)]] + [(.62 + .12 + .3 * math.cos(a), .52 + .3 * math.sin(a)) for a in [math.radians(d) for d in range(90, -91, -20)]]
    slab(moon, -.03, .03, mat('#e9eef2', .3, .3), p, .01)
    for k in range(7):
        x = -.84 + k * .28; top = (x + .12, -.2 + .08 * math.sin(k * 2), .1); rod((x, -1.0, .1), top, .02, green('#8f9a3a'), p, seg=5)
        for j in range(5): ball(.06, plain('#ffca45', .5), p, (top[0] + .05 * j, top[1] - .02 * j * j, .12), (1, 1.5, .8), seg=6)
    slab(rect(-1.0, 1.0, -1.06, -.94), -.1, .2, mat('#7a5a34', .9), p, .03)


def siege():
    """Siege Reckoning: a great stone in flight, its path marked, and the wall it will break."""
    p = flat((-10, 8, 0))
    for j in range(6):      # the wall, large, with a bite out of its top
        for k in range(3):
            if k == 0 and j > 3: continue
            x0 = .12 + k * .30 - (j % 2) * .10; slab(rect(x0, x0 + .28, -.98 + j * .30, -.70 + j * .30), -.2, .2, stone(['#b3a996', '#978d7c', '#a69c8a'][(j + k) % 3]), p, .03)
    ball(.44, stone('#6f675c'), p, (-.50, .50, .3), seg=18)
    for x, y, r in ((-.96, -.80, .10), (-.94, -.40, .11), (.10, .92, .11)): ball(r, lac('#b02c22'), p, (x, y, .1), seg=10)


def fort():
    """Fortification: a round bastion of dressed stone on a sloped foot, battlements above."""
    p = flat((-10, 10, 0)); st = stone('#b3a48a'); dk = stone('#978a72')
    slab([(-.9, -1.0), (.9, -1.0), (.7, -.4), (-.7, -.4)], -.3, .3, dk, p, .06); slab(rect(-.7, .7, -.4, .5), -.26, .26, st, p, .04); slab(rect(-.8, .8, .46, .62), -.3, .3, dk, p, .03)
    for k in range(5): x = -.68 + k * .34; slab([(x - .12, .62), (x + .12, .62), (x + .12, .86), (x, .98), (x - .12, .86)], -.28, .28, st, p, .03)
    for j in range(4):
        for k in range(5): x = -.7 + (k + (j % 2) * .5) * .3; rod((x, -.38 + j * .22, .27), (x, -.18 + j * .22, .27), .012, plain('#6f6552'), p, seg=4)
        rod((-.7, -.18 + j * .22, .27), (.7, -.18 + j * .22, .27), .012, plain('#6f6552'), p, seg=4)
    slab(rect(-.05, .05, -.1, .3), .26, .3, plain('#2a1c14'), p)


def slits():
    """Arrow Slits: a narrow opening in the stone, and an arrow flying out of it."""
    p = flat((-10, 10, 0))
    for j in range(5):
        for k in range(3): x0 = -1.0 + (k - (j % 2) * .5) * .7; slab(rect(max(-1.0, x0 + .02), min(.5, x0 + .68), -1.0 + j * .4 + .02, -1.0 + j * .4 + .38), -.14, .14, stone(['#b3a48a', '#a3957c', '#bdb096'][(j * 2 + k) % 3]), p, .03)
    slab([(-.34, -.6), (-.16, -.6), (-.16, .5), (-.25, .62), (-.34, .5)], .13, .17, plain('#1c1410'), p); slab(rect(-.42, -.08, -.66, -.58), .14, .2, stone('#8f8468'), p, .01)
    arrow(p, (-.2, .0, .3), (1.05, .42, .5), .03, .24)


def mail():
    """Mail and Plate: a coat of iron rings with plates of steel over the breast."""
    p = flat((-10, 10, 0)); ring = mat('#7d8894', .45, .5, .5, 60, .6); half = [(0, .62), (.2, .7), (.44, .62), (.96, .3), (.84, -.04), (.5, .2), (.46, -.3), (.56, -.92), (0, -.98)]
    out = half + [(-x, y) for x, y in half[::-1][1:-1]]; slab(out[::-1], -.12, .12, ring, p, .08)
    for j in range(9):
        y = -.86 + j * .17; w = .5 + (.4 if .1 < y < .5 else 0); tube([V((x, y + .02 * math.sin(x * 40), .13)) for x in np.linspace(-w, w, 15)], .016, mat('#5d6874', .5, .5), p, 4)
    for x, y, w, h in ((-.2, .2, .16, .2), (.2, .2, .16, .2), (-.2, -.26, .16, .2), (.2, -.26, .16, .2)): slab(rect(x - w, x + w, y - h, y + h), .12, .2, steel('#c9d4dd'), p, .03); [ball(.03, gold(), p, (x + e * (w - .05), y + f * (h - .05), .2), seg=6) for e in (-1, 1) for f in (-1, 1)]
    tube([V((x, .64 - .1 * (1 - (x / .22) ** 2), .1)) for x in np.linspace(-.22, .22, 9)], .05, lac('#8e2a1c'), p, 7); slab([(-.6, -.98), (.6, -.98), (.56, -.88), (-.56, -.88)], .1, .16, gold(), p, .02)


def founding():
    """Gun Founding: a new barrel of bronze, still glowing at the mouth, and the melting pot that filled its mould."""
    p = flat((-12, 10, 0)); hot = mat('#ffb030', .3, .2); dk = mat('#4a4038', .8, 0, .3, 8); br = mat('#c9953a', .35, .7, .15, 10)
    g = child(p, (.08, -.38, 0), 18); rod((-1.0, 0, 0), (.95, 0, 0), .27, br, g, r2=.20, seg=22); rod((-1.08, 0, 0), (-1.0, 0, 0), .17, br, g, seg=16); ball(.13, br, g, (-1.14, 0, 0), seg=10)
    for x, r in ((-.86, .30), (-.30, .28), (.30, .26), (.88, .24)): rod((x - .05, 0, 0), (x + .05, 0, 0), r, mat('#a87428', .4, .7), g, seg=22)
    rod((.95, 0, 0), (.97, 0, 0), .15, hot, g, seg=16)
    q = child(p, (-.44, .62, 0), -32); slab([(-.36, .30), (.36, .30), (.26, -.30), (-.26, -.30)], -.28, .28, dk, q, .1); rod((0, .27, 0), (0, .33, 0), .31, hot, q, seg=24); rod((-.95, .0, 0), (-.36, .0, 0), .04, steel(), q, seg=6)
    tube([V(c) for c in spline([(-.16, .66, .1), (.06, .52, .1), (.18, .30, .1), (.20, .08, .1)], 5)], .06, hot, p, 8)


STUDIES = {'reach1': (reach1, 2.5, .5), 'reach2': (reach2, 2.3, .5), 'ranks': (ranks, 2.5, .44), 'volley': (volley, 2.6, .5), 'physician': (physician, 2.4, .47), 'surgeons': (surgeons, 2.4, .5), 'herbs': (herbs, 2.4, .47), 'horsecare': (horsecare, 2.5, .47),
           'elephantcare': (elephantcare, 2.5, .5), 'drums': (drums, 2.5, .44), 'scouts': (scouts, 2.6, .5), 'measures': (measures, 2.5, .5), 'muster': (muster, 2.4, .5), 'roads': (roads, 2.4, .5), 'ghati': (ghati, 2.6, .5), 'geometry': (geometry, 2.4, .46),
           'calendar': (calendar, 2.5, .5), 'siege': (siege, 2.6, .5), 'fort': (fort, 2.4, .5), 'slits': (slits, 2.6, .5), 'mail': (mail, 2.3, .52), 'founding': (founding, 2.5, .52)}

if __name__ == '__main__':
    ICONS.update(STUDIES)
    for n in (list(STUDIES) if WHAT == 'all' else WHAT.split(',')): icon(n)
