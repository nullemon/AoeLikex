"""The pana, the punch-marked silver coin that the market counts in: a clipped square bit of silver with small plain stamps (a sun, hills, a wheel of dots, waves), no two set straight.

    python3 tools/blender/coin.py assets/ui pana      writes i_pana.png
"""
from panel import *
import panel


def one(p, at, rot, seed):
    c = link(bpy.data.objects.new('c', None), p, at, (0, 0, rot)); g = random.Random(seed); m = mat('#cdd6dc', .28, .45, .22, 7, .3); d = mat('#6c7780', .5, .3)
    P = [(-.62, -.56), (.50, -.64), (.66, -.42), (.60, .58), (-.46, .64), (-.64, .44)]; V_ = [(x * k, y * k, z) for z, k in ((0, 1), (.13, 1), (.17, .95)) for x, y in P]; mesh(V_, [tuple(reversed(range(6)))] + [(r * 6 + i, r * 6 + (i + 1) % 6, r * 6 + 6 + (i + 1) % 6, r * 6 + 6 + i) for r in (0, 1) for i in range(6)] + [tuple(range(12, 18))], m, c, smooth=False)
    s = lambda x, y, r=.05: ball(r, d, c, (x, y, .17), (1, 1, .3), seg=8); t = lambda pts, r=.032: tube([V((x, y, .175)) for x, y in pts], r, d, c, 6)
    s(-.28, .27, .09); [s(-.28 + .19 * math.cos(a), .27 + .19 * math.sin(a), .035) for a in np.linspace(0, 5.5, 8)]
    for x in (.12, .34): t([(x + .11 * math.cos(a), .16 + .17 * math.sin(a)) for a in np.linspace(0, math.pi, 7)])
    t([(.23 + .11 * math.cos(a), .33 + .17 * math.sin(a)) for a in np.linspace(0, math.pi, 7)])
    for y in (-.18, -.34): t([(-.42 + .075 * i, y + .045 * (-1) ** i) for i in range(7)])
    [s(.32 + .15 * math.cos(a), -.27 + .15 * math.sin(a), .045) for a in np.linspace(0, 5.24, 6)]


def pana_i():
    p = flat((-20, 14, 0)); one(p, (-.30, .30, 0), 14, 1); one(p, (.30, -.24, .20), -12, 2)


panel.ICONS['pana'] = (pana_i, 2.05, .5)
if __name__ == '__main__': icon(WHAT)
