"""Things of the campaign of Rana Sanga (js/missions/sanga.js): Babur's line of carts at Khanwa, tied together with chains. His own memoirs tell of the carts and the chains; the form is after what we know of ox carts in general and is our guess.

    python3 tools/blender/sanga.py <outdir> wagon wagon2 wagon3 wagon4 wagon_end      a cart without its oxen, 2 tiles square, standing along a line that runs down the screen; the chain goes on to the next cart. wagon_end: without the chain at the lower end. wagon2: with bales, wagon3: with water jars, wagon4: with wood and ropes
"""
import math
from kit import *
import core
R = math.radians


def wagon(end=False, load='sacks'):
    core.rnd.seed(71 + end + {'sacks': 0, 'bales': 20, 'jars': 30, 'wood': 40}[load]); rn = core.rnd
    # q: x runs along the line, down the screen; y points away from the enemy, who comes from the left of the screen
    q = joint(None, (0, 0, 0)); q.rotation_euler = (0, 0, R(-45))
    wood = [mat(c, .88, noise=.28, scale=14) for c in ('#7a5532', '#6b4a2b', '#86603a')]; dark = mat('#4c3420', .9, noise=.25, scale=14); iron = mat('#3c3d42', .5, .75, noise=.2, scale=18)
    L, B, H = .74, .36, .46
    for i in range(6): box(2 * L, .115, .05, (0, -B + .06 + i * .132, H + rn.uniform(-.006, .006)), wood[i % 3], q)
    for x in (-L + .12, 0, L - .12): box(.08, 2 * B + .10, .07, (x, 0, H - .06), dark, q)
    for y in (-B, B): rod((-L - .05, y, H + .02), (L + .05, y, H + .02), .035, dark, q, .035, 8)
    rod((0, -B - .30, H - .10), (0, B + .30, H - .10), .045, dark, q, .045, 9)      # the axle
    for y in (-B - .22, B + .22):      # two large wheels, twelve spokes, an iron tyre
        r = .40
        tube([(r * math.cos(t), y, r + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26)[:-1]], .042, wood[1], q, 8, True)
        tube([((r + .035) * math.cos(t), y, r + (r + .035) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 26)[:-1]], .018, iron, q, 6, True)
        for k in range(12): t = k * math.pi / 6; rod((.06 * math.cos(t), y, r + .06 * math.sin(t)), (.38 * math.cos(t), y, r + .38 * math.sin(t)), .020, wood[k % 3], q, .016, 6)
        rod((0, y - .07, r), (0, y + .07, r), .085, dark, q, .085, 10)
    # the tall board towards the enemy: planks with two loopholes, iron bands
    for i in range(9):
        x = -L + .09 + i * (2 * L - .18) / 8; h = .66 + rn.uniform(-.03, .03)
        if i in (2, 6): box(.155, .055, .28, (x, -B - .04, H + .14), wood[i % 3], q); box(.155, .055, .22, (x, -B - .04, H + .55), wood[i % 3], q)
        else: box(.155, .055, h, (x, -B - .04, H + h / 2), wood[(i * 2) % 3], q)
    for z in (.12, .54): box(2 * L + .02, .03, .045, (0, -B - .078, H + z), iron, q)
    for x in (-.5, .5): rod((x, B, H + .04), (x, -B - .01, H + .56), .026, dark, q, .022, 7)
    # what lies on it
    if load == 'sacks':      # sacks of earth and a heap of shot
        cloth = [mat(c, .95, noise=.2, scale=12) for c in ('#a08a64', '#8e7850', '#ab9670')]
        def bag(x, y, z, a):
            b = joint(q, (x, y, z)); b.rotation_euler = (R(rn.uniform(-6, 6)), R(rn.uniform(-6, 6)), R(a)); m = cloth[rn.randrange(3)]
            loft([(0, .19, .10), (.035, .24, .15), (.11, .24, .15), (.16, .16, .09)], m, b, sq=2.7, seg=14, sub=3); ball(.034, m, b, (.245, 0, .08), (1.1, .8, .8), seg=7)
        for x, y, a in ((-.52, -.14, 84), (-.52, .16, 95), (-.20, -.15, 88), (.14, -.14, 97), (.48, -.15, 83), (.48, .15, 92)): bag(x, y, H + .03, a + rn.uniform(-6, 6))
        for x, y, a in ((-.36, 0, 10), (.32, -.12, 80)): bag(x, y, H + .18, a)
        for i in range(6): ball(.045, iron, q, (-.05 + .09 * (i % 3), .20 + .08 * (i // 3), H + .07), seg=8)
    elif load == 'bales':      # cotton pressed into bales, sewn up in cloth and tied with cord; one has burst a little
        cloth = [mat(c, .95, noise=.2, scale=12) for c in ('#cbbd97', '#b7a47a', '#a98f66')]; cord = mat('#5d4526', .9); wool = mat('#efe9da', .95, noise=.12, scale=20)
        def bale(x, y, z, a, m, l=.21, w=.145, h=.20):
            b = joint(q, (x, y, z)); b.rotation_euler = (R(rn.uniform(-3, 3)), R(rn.uniform(-3, 3)), R(a))
            loft([(0, l * .93, w * .90), (.03, l, w), (h * .5, l * 1.05, w * 1.06), (h - .03, l, w), (h, l * .91, w * .88)], m, b, sq=5, seg=20, sub=2)
            for u in (-l * .55, 0, l * .55): tube([(u, w * 1.085 * c, h / 2 + (h / 2 + .008) * d) for c, d in ((-1, -.8), (-1, .8), (-.82, 1), (.82, 1), (1, .8), (1, -.8), (.82, -1), (-.82, -1))], .011, cord, b, 5, True)
            return b
        for k, (x, y, a) in enumerate(((-.48, -.15, 2), (-.48, .17, -3), (0, -.15, 0), (.02, .17, 3), (.47, -.14, -2))): bale(x, y, H + .03, a + rn.uniform(-3, 3), cloth[k % 3])
        bale(-.26, -.10, H + .24, 7, cloth[1]); b = bale(.28, -.02, H + .24, 82, cloth[0])
        c = bale(.50, .17, H + .03, 12, cloth[2], .18, .13, .16)
        for i in range(7): ball(.032 + .014 * rn.random(), wool, c, (.18 + rn.uniform(-.01, .03), rn.uniform(-.07, .07), .08 + rn.uniform(-.05, .06)), seg=7)
    elif load == 'jars':      # water for the gunners: round jars of clay in rings of straw, one with a dipper, a leather bag
        clay = [mat(c, .72, noise=.22, scale=10) for c in ('#b0562c', '#9c4826', '#bf6a3a')]; dark2 = mat('#1e1814', .6); straw = mat('#b99a55', .95, noise=.3, scale=24); lid = mat('#c9b88f', .95, noise=.2, scale=14); hide = mat('#5a3a22', .6, noise=.2, scale=9)
        def jar(x, y, s, m, top):
            b = joint(q, (x, y, H + .03)); b.rotation_euler = (R(rn.uniform(-3, 3)), R(rn.uniform(-3, 3)), 0)
            tube([(s * .115 * math.cos(t), s * .115 * math.sin(t), .02) for t in np.linspace(0, 2 * math.pi, 14)[:-1]], .028 * s, straw, b, 7, True)
            loft([(z * s, r * s, r * s) for z, r in ((.01, .06), (.05, .125), (.11, .165), (.17, .172), (.23, .145), (.275, .092), (.30, .074), (.325, .078), (.345, .102), (.36, .104))], m, b, seg=22, sub=2)
            if top == 'open': disc = loft([(.352 * s, .080 * s, .080 * s), (.362 * s, .078 * s, .078 * s)], dark2, b, seg=16)
            if top == 'cloth':
                loft([(.33 * s, .115 * s, .115 * s), (.362 * s, .110 * s, .110 * s), (.385 * s, .05 * s, .05 * s)], lid, b, seg=16, sub=2)
        for k, (x, y, s, top) in enumerate(((-.54, -.16, 1.06, 'cloth'), (-.50, .17, .92, 'open'), (-.17, -.14, 1.0, 'open'), (-.13, .18, 1.06, 'cloth'), (.20, -.16, 1.08, 'cloth'), (.23, .17, .86, 'open'), (.55, -.15, .92, 'open'))): jar(x, y, s, clay[k * 2 % 3], top)
        rod((-.17, -.14, H + .36), (-.06, -.05, H + .52), .013, wood[0], q, .011, 6)
        b = joint(q, (.53, .16, H + .03)); b.rotation_euler = (0, 0, R(70)); loft([(0, .16, .10), (.04, .20, .13), (.11, .19, .125), (.17, .12, .08), (.20, .04, .035)], hide, b, seg=16, sub=3); ball(.036, hide, b, (.19, 0, .12), (1.3, .8, .8), seg=8)
    else:      # wood for the fires and the works, and coils of rope to tie the carts together
        bark = [mat(c, .92, noise=.35, scale=9) for c in ('#9a7048', '#ad8052', '#875f3a')]; cut = mat('#e6c088', .85, noise=.2, scale=16); hemp = mat('#b8995c', .92, noise=.25, scale=30)
        for lay_, ys in ((0, (-.27, -.165, -.06, .045)), (1, (-.215, -.11, -.005)), (2, (-.16, -.055))):
            for j, y in enumerate(ys):
                l0, l1 = -.66 + rn.uniform(-.04, .05), .30 + rn.uniform(-.06, .08); r = .050 + rn.uniform(-.006, .006); z = H + .08 + lay_ * .092; m = bark[(j + lay_) % 3]
                rod((l0, y, z), (l1, y + rn.uniform(-.01, .01), z), r, m, q, r * .93, 10)
                for e, n in ((l0, -1), (l1, 1)): rod((e - .001 * n, y, z), (e + .008 * n, y, z), r * .86, cut, q, r * .84, 10)
        for x in (-.42, .08): tube([(x, y, z) for y, z in ((-.335, H + .04), (-.325, H + .13), (-.225, H + .32), (-.105, H + .335), (.03, H + .24), (.105, H + .10), (.10, H + .03))], .014, hemp, q, 6)
        def coil(x, y, z, a, b_, n):
            for k in range(n): tube([(x + a * (1 + .05 * (k % 2)) * math.cos(t), y + b_ * (1 + .05 * (k % 2)) * math.sin(t), z + k * .038 + .010 * math.sin(t * 2 + k)) for t in np.linspace(0, 2 * math.pi, 20)[:-1]], .024, hemp, q, 7, True)
        coil(.55, -.12, H + .055, .125, .125, 5); coil(.52, .19, H + .055, .11, .105, 3); coil(-.35, .23, H + .055, .15, .085, 3)
        tube([(.42, .16, H + .05), (.36, .08, H + .045), (.38, .28, H + .05), (.30, B + .02, H + .02), (.29, B + .03, H - .14)], .02, hemp, q, 6)
    for y in (-.20, .20): rod((L, y, H - .04), (L + .34, y * .8, .04), .034, wood[0], q, .026, 8)      # the shafts lie on the ground, a prop holds the cart level
    rod((-L + .06, 0, H - .06), (-L + .02, 0, 0), .04, dark, q, .03, 8)
    def chain(x0, x1, sag):
        n = 11
        for k in range(n):
            t = (k + .5) / n; x = x0 + (x1 - x0) * t; z = .50 - sag * 4 * t * (1 - t); up = k % 2; g = []
            for a in np.linspace(0, 2 * math.pi, 9)[:-1]: g.append((x + .075 * math.cos(a), -.10 + (0 if up else .042 * math.sin(a)), z + (.042 * math.sin(a) if up else 0)))
            tube(g, .020, iron, q, 6, True)
    chain(-1.42, -L, .10)
    if not end: chain(L, 1.42, .10)
    for x in (-L, L): tube([(x, -.10 + .05 * math.cos(t), .50 + .05 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10)[:-1]], .02, iron, q, 6, True)


if __name__ == '__main__':
    run({'wagon': dict(fn=wagon, size=2, up=110, side=40), 'wagon_end': dict(fn=lambda: wagon(True), size=2, up=110, side=40),
         'wagon2': dict(fn=lambda: wagon(load='bales'), size=2, up=110, side=40), 'wagon3': dict(fn=lambda: wagon(load='jars'), size=2, up=110, side=40), 'wagon4': dict(fn=lambda: wagon(load='wood'), size=2, up=110, side=40)}); print('done')
