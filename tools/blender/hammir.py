"""Things of the campaign of Hammira (js/missions/hammir.js): the ramp of bags that the besiegers of Ranthambore laid against the wall. Amir Khusrau and Barani tell of bags filled with sand.

    python3 tools/blender/hammir.py <outdir> bags1 | bags2 | bags3      three pieces, each 3 tiles square; they rise towards the north-east (-y of the grid) and fit behind one another
"""
import math
from kit import *
import core
R = math.radians


def bags(k):
    core.rnd.seed(40 + k); rn = core.rnd; H0, H1 = .50 * (k - 1), .50 * k; X, Y = 1.12, 1.5
    # in the kit +y points up the screen to the right, away from the near corner: the ramp climbs that way
    top = lambda y: H0 + (H1 - H0) * (y + Y) / (2 * Y)
    earth = ('#84664a', '#775b3f', '#8f7151'); cloth = ('#a08a64', '#8e7850', '#ab9670', '#806a48', '#978058')
    # the body: earth poured between the bags, a little lower than they are
    n = 9
    for j in range(n):
        y0 = -Y + 2 * Y * j / n; h = max(.05, top(y0 + Y / n) - .07); box(2 * X - .3, 2 * Y / n + .01, h, (0, y0 + Y / n, h / 2), mat(earth[j % 3], .98, noise=.35, scale=9, bump=.5), None, (0, 0, rn.uniform(-.6, .6)))
    def bag(x, y, z, a, s=1.):
        q = joint(None, (x, y, z)); q.rotation_euler = (R(rn.uniform(-5, 5)), R(rn.uniform(-5, 5)), R(a)); m = mat(cloth[rn.randrange(5)], .95, noise=.2, scale=12)
        loft([(0, .155 * s, .085 * s), (.035, .205 * s, .125 * s), (.10, .205 * s, .125 * s), (.145, .14 * s, .08 * s)], m, q, sq=2.7, seg=14, sub=3); ball(.032 * s, m, q, (.205 * s, 0, .075), (1.1, .8, .8), seg=7)
        if rn.random() < .5: tube([(.18 * s, .03 * math.cos(t), .075 + .03 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 7)], .008, mat('#6d4a2c', .9), q, seg=5)
    # the two long sides are walls of bags in courses, the front of the first piece as well; the top is paved with them
    step = .125
    for side in (-1, 1):
        for j in range(8):
            y = -Y + .19 + j * (2 * Y - .38) / 7; c = 0
            while c * step < top(y) - .04: bag(side * (X - .08 - .008 * c), y + (.10 if c % 2 else -.06), c * step, 90 + rn.uniform(-9, 9)); c += 1
    for j in range(9):
        y = -Y + .17 + j * (2 * Y - .34) / 8
        for i in range(5): bag(-.80 + .40 * i + (.10 if j % 2 else -.10), y, max(0, top(y) - .13), rn.uniform(-12, 12), .98)
    if k == 3:      # the end by the wall stands up straight
        for c in range(int(H1 / step)):
            for i in range(5): bag(-.80 + .40 * i, Y - .14, c * step, rn.uniform(-8, 8))
    wood = mat('#6b4a2e', .88, noise=.25, scale=14)
    for side in (-1, 1):      # stakes hold the sides, a beam lies along them
        for y in (-1.15, -.4, .4, 1.15): rod((side * (X + .03), y, 0), (side * (X - .06), y, top(y) + .20), .034, wood, None, .026, 7)
        rod((side * (X + .02), -1.4, top(-1.4) * .62 + .02), (side * (X + .02), 1.4, top(1.4) * .62 + .02), .028, wood, None, .026, 7)
    for i in range(9): x, y = rn.uniform(-1.3, 1.3), rn.uniform(-1.4, 1.4); s = rn.choice((-1, 1)); ball(rn.uniform(.03, .07), mat(earth[i % 3], .98), None, (s * (X + rn.uniform(.10, .26)), y, .02), (1.2, 1, .6), seg=7)
    if k == 1:      # what they work with: loose bags, a basket of sand, a shovel
        for x, y, a in ((.55, -1.62, 20), (.20, -1.70, -30), (-.35, -1.66, 75)): bag(x, y, 0, a)


if __name__ == '__main__':
    run({f'bags{k}': dict(fn=lambda k=k: bags(k), size=3, up=130, side=60) for k in (1, 2, 3)}); print('done')
