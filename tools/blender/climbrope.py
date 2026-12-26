"""The climbing rope at Sinhagad (night of 4 February 1670): a knotted rope from a stake at the edge of the plateau down three steps of rock to the men below.

    python3 tools/blender/climbrope.py <outdir> climbrope          whole
    python3 tools/blender/climbrope.py <outdir> climbrope_broken   torn off below the first edge; the rest has slid down and lies at the foot
    python3 tools/blender/kit.py <outdir> install

It is made for that one place: it hangs over the faces of the rock and lies slack on the steps between them, as js/ground.js paints them there. Origin: the foot of the stake.
PATH holds map pixels from the stake (right, down); the hanging stretches are straight, the others sag to and fro.
"""
from kit import *
import random
COIR = ('#a89878', '#94846a', '#7d6e57')
PATH = [(-1, -9), (-17, 2), (-36, 6), (-58, 9), (-80, 12), (-98, 14), (-115, 20), (-126.5, 37.5), (-134.5, 56), (-142, 66), (-160, 75), (-175, 82.5), (-181.5, 95), (-187.5, 106), (-195, 113), (-201.5, 120), (-206.5, 132.5), (-210, 146), (-217, 155), (-229, 160)]
CUT = 8      # the broken one ends at this point of PATH


def at(dx, dy, z=0.): return Vector(((dx / 32 + dy / 16) / 2, -(dy / 16 - dx / 32) / 2, z))


def line(pts, n=14):
    """A soft curve through the points, even steps."""
    P = [pts[0], *pts, pts[-1]]; o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(P[-2]); L = [0.]
    for a, b in zip(o, o[1:]): L.append(L[-1] + (b - a).length)
    m = max(4, int(L[-1] / .035)); q = []; j = 0
    for k in range(m + 1):
        s = L[-1] * k / m
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        q.append(o[j].lerp(o[j + 1], (s - L[j]) / max(1e-6, L[j + 1] - L[j])))
    return q


def laid(pts, r=.031, pitch=.20, fray=(False, False), knots=.42, first=.30):
    """Rope laid from three strands along pts, with a knot every `knots` tiles; fray: that end has come apart."""
    q = line(pts); ms = [mat(c, .95, noise=.35, scale=40) for c in COIR]; n = len(q); step = (q[-1] - q[0]).length and sum((b - a).length for a, b in zip(q, q[1:])) / (n - 1); rows = [[], [], []]
    for i, p in enumerate(q):
        d = (q[min(n - 1, i + 1)] - q[max(0, i - 1)]).normalized(); u = d.cross(Vector((0, 0, 1))); u = u.normalized() if u.length > .05 else Vector((1, 0, 0)); v = u.cross(d); w = i * step / pitch * 2 * math.pi
        for k in range(3): a = w + k * 2 * math.pi / 3; rows[k].append(p + (u * math.cos(a) + v * math.sin(a)) * r * .52)
    [tube(rows[k], r * .60, ms[k], seg=7) for k in range(3)]; s = first
    while s < step * (n - 1) - .12:
        i = int(s / step); p, d = q[i], (q[i + 1] - q[i - 1]).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); v = u.cross(d)      # the knot: two turns round the rope
        for t in (-.030, .030): tube([p + d * (t + .018 * math.cos(a)) + (u * math.cos(a) + v * math.sin(a)) * r * 1.35 for a in np.linspace(0, 2 * math.pi, 17)], r * .82, ms[0], seg=8)
        s += knots * random.uniform(.93, 1.07)
    for e, on in zip((0, -1), fray):
        if on:
            d = (q[0] - q[5] if e == 0 else q[-1] - q[-6]).normalized()
            for k in range(9): a = q[e] + Vector((random.uniform(-.02, .02), random.uniform(-.02, .02), .01)); g = Vector([random.uniform(-.55, .55) for _ in 'xyz']); tube([a, a + d * .10 + g * .05, a + d * random.uniform(.14, .24) + g * .16], [.013, .010, .005], ms[k % 3], seg=5)
    return q


def stake():
    """A trunk of hard wood driven in slantwise, away from the pull, wedged with stones; the rope is wound three times round it and made fast to a peg behind."""
    wood, cut = mat('#6b4426', .9, noise=.5, scale=9, bump=.6, grain=(3, 3, .5)), mat('#a87a48', .9, noise=.3, scale=16); a, b = at(-1, 1, -.08), at(9, -5, .62); d = (b - a).normalized(); rod(a, b, .088, wood, r2=.074, seg=10); rod(b - d * .005, b + d * .028, .073, cut, r2=.052, seg=10)
    m = [mat(c, .95, noise=.35, scale=40) for c in COIR]; u = d.cross(Vector((0, 1, 0))).normalized(); v = u.cross(d)
    for k in range(4): c = a + d * (.25 + .058 * k); tube([c + d * .058 * w / (2 * math.pi) + (u * math.cos(w) + v * math.sin(w)) * .104 for w in np.linspace(0, 2 * math.pi, 22)], .030, m[k % 2], seg=8)
    p, q = at(38, -13, -.05), at(43, -16, .25); rod(p, q, .046, wood, r2=.040, seg=8); rod(q, q + (q - p).normalized() * .02, .040, cut, r2=.03, seg=8); laid([a + d * .44 + Vector((.05, 0, 0)), at(22, -9, .16), p.lerp(q, .62)], r=.024, knots=9)
    for k in range(2): c = p.lerp(q, .55 + .14 * k); tube([c + Vector((math.cos(w), math.sin(w), 0)) * .060 for w in np.linspace(0, 2 * math.pi, 16)], .022, m[k], seg=6)
    for x, y, r in ((-11, 2, .11), (-6, 7, .13), (7, 6, .12), (-9, -5, .08), (12, 1, .09)): ball(r, mat(random.choice(('#4a4540', '#565048', '#3f3b37')), .95, noise=.4, scale=9, bump=.6), None, at(x, y, r * .35), (1.15, .9, .62), (0, 0, random.uniform(0, 180)))
    return a + d * .27


def points(a, b):
    o = []
    for i in range(a, b): x, y = PATH[i]; o.append(at(x, y, .045 + (.05 if i in (6, 11, 15) else 0)))      # over an edge it stands off a little
    return o


def whole():
    s = stake(); laid([s + Vector((-.06, .04, 0)), at(-9, -2, .20), *points(1, len(PATH))], fray=(False, False)); heap(-232, 158, 2)


def heap(x, y, n):
    """Loose turns on the ground."""
    c = [at(x + (6.5 + 1.8 * k) * math.cos(w) * 1.25, y + (6.5 + 1.8 * k) * math.sin(w) * .62, .045 + .05 * k) for k in range(n) for w in np.linspace(.3 + k, .3 + k + 5.6, 11)]; laid([*c, at(x - 18, y + 5, .04), at(x - 27, y + 1, .035)], knots=.75, fray=(False, False))


def broken():
    s = stake(); laid([s + Vector((-.06, .04, 0)), at(-9, -2, .20), *points(1, CUT)], fray=(False, True)); laid([at(-187, 104, .05), at(-191, 111, .05), at(-198, 114, .05), at(-203, 121, .09), at(-207, 133, .05), at(-213, 146, .05), at(-205, 156, .05), at(-219, 161, .06), at(-231, 153, .06), at(-241, 158, .05), at(-229, 167, .06), at(-214, 163, .10), at(-222, 152, .10), at(-238, 164, .09), at(-250, 163, .04)], fray=(True, False))


run({'climbrope': dict(fn=whole, size=10, side=0, up=60, group='decor', seed=3), 'climbrope_broken': dict(fn=broken, size=10, side=0, up=60, group='decor', seed=3)}) if __name__ == '__main__' else None
