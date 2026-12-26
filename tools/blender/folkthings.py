"""What the people of a town have with them (js/folk.js): the water pot on a head, goods spread on a cloth for sale.

    python3 tools/blender/folkthings.py <outdir> waterpot      (wares1: grain and spices; wares2: vegetables and mangoes; wares3: pots and lamps)
"""
from kit import *
import core
from bld_hall import PI2

pot = lambda x, y, s, col='#a8562f', z=0: loft([(0, .05 * s, .05 * s), (.06 * s, .115 * s, .115 * s), (.13 * s, .13 * s, .13 * s), (.20 * s, .095 * s, .095 * s), (.235 * s, .055 * s, .055 * s), (.27 * s, .080 * s, .080 * s)], mat(col, .75, noise=.2, scale=14), None, (x, y, z), seg=18, sub=3)
basket = lambda x, y, r: (loft([(0, r * .7, r * .7), (.07, r, r), (.075, r * .95, r * .95)], mat('#b07b3c', .9, noise=.35, scale=22), None, (x, y, 0), seg=18), tube([(x + r * math.cos(PI2 * k / 18), y + r * math.sin(PI2 * k / 18), .078) for k in range(18)], .011, mat('#7a4a1c', .8), None, closed=True, seg=6))
heap = lambda x, y, r, col, h=.8: loft([(0, r, r), (r * h * .5, r * .62, r * .62), (r * h, r * .08, r * .08)], mat(col, .95, noise=.25, scale=40), None, (x, y, .07), seg=16)


def cloth(w, h, a, b):
    """A piece of cotton on the ground, its corners not quite straight."""
    v = [(w * (i / 6 - .5) * 2 + .02 * math.sin(k * 2.1), h * (k / 4 - .5) * 2 + .02 * math.cos(i * 1.7), .012) for k in range(5) for i in range(7)]
    mesh(v, [(k * 7 + i, k * 7 + i + 1, k * 7 + i + 8, k * 7 + i + 7) for k in range(4) for i in range(6)], mat(a, .95, noise=.15, scale=18), smooth=False)
    tube([(-w, -h, .014), (w, -h, .014), (w, h, .014), (-w, h, .014)], .018, mat(b, .9), None, closed=True, seg=6)


def waterpot(): pot(0, 0, .95)


def wares1():
    cloth(.46, .30, '#cbb68c', '#7d3a24')
    for x, y, c in ((-.30, .13, '#d9b04a'), (0, .14, '#e6dcc0'), (.30, .12, '#b5482a')): basket(x, y, .125); heap(x, y, .105, c)
    for x, y, c in ((-.18, -.14, '#c9881f'), (.10, -.15, '#7c8a3a')): basket(x, y, .105); heap(x, y, .088, c)
    pot(.36, -.15, .55)


def wares2():
    cloth(.46, .30, '#8fa0a0', '#3c5868')
    for (x, y, r), c in zip(((-.28, .10, .15), (.06, .13, .13), (.33, .06, .12)), ('#e3a32a', '#4f7a2a', '#8c2f3a')):
        basket(x, y, r)
        for k in range(14): a = k * 2.4; q = r * .8 * math.sqrt((k + .3) / 14); ball(.034, mat(c, .5, noise=.2), None, (x + q * math.cos(a), y + q * math.sin(a), .085 + .04 * (1 - (q / r) ** 2)), (1.15, .9, .9), seg=8)
    for k in range(6): rod((-.12 + .05 * k, -.24, .03), (-.10 + .05 * k, -.06, .03), .019, mat('#dfe3cf', .7), None, .008, 7); rod((-.10 + .05 * k, -.06, .03), (-.09 + .05 * k, .0, .05), .016, mat('#4c8030', .8), None, .024, 6)      # white radishes


def wares3():
    cloth(.44, .28, '#b99b72', '#5a3a22')
    for x, y, s, c in ((-.28, .10, .9, '#a8562f'), (0, .12, 1., '#b5653a'), (.28, .08, .8, '#96492a'), (-.14, -.10, .6, '#b5653a'), (.12, -.12, .55, '#8a4226')): pot(x, y, s, c)
    for k in range(5): x = -.34 + .07 * k; loft([(0, .012, .012), (.02, .030, .030), (.024, .026, .026)], mat('#b5653a', .8), None, (x, -.21, .015), seg=10)


D = dict(group='decor', size=1, up=60, side=60)
if __name__ == '__main__': run({'waterpot': dict(D, fn=waterpot, flat=1, colours=16), **{k: dict(D, fn=f, colours=48) for k, f in (('wares1', wares1), ('wares2', wares2), ('wares3', wares3))}})
