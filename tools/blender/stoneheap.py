"""The heap of stones above a mountain path (Purandar, js/missions/shivaji_hills.js): boulders held back by two logs, and the same place after they have been
rolled down. See kit.py for how to run: python3 tools/blender/stoneheap.py <outdir> stoneheap | stoneheap_rolled. How it looks is ours; that stones were rolled
down on besiegers is reported."""
from kit import *
from scenery import rock, bark, limb, paint_stone, pebbles, shade
from decor import tufts, DRY

U_, D_ = Vector((.7071, .7071, 0)), Vector((.7071, -.7071, 0))      # to the right in the picture; downhill, towards the viewer
at = lambda u, d, z=0.: U_ * u + D_ * d + Vector((0, 0, z))
WOODEN = lambda: bark('#8a6238', .5)


def boulder(u, d, z, s, turn, seed_cuts=11):
    """One roundish block, lifted to z. Paler than the rocks of the ground, so that it can be told from them."""
    p = at(u, d); o = rock((s, s * .92, s * 1.55), (p.x, p.y), lambda q, n: shade(paint_stone(q + Vector((0, 0, .25 + z)), n), 1.18), seed_cuts, turn, (0, 0)); o.location.z += z


def beam(a, b, r):      # a felled trunk with sawn ends
    m = WOODEN(); limb([a, a.lerp(b, .5) + Vector((0, 0, .006)), b], r, r * .9, m, 5, 12); d = (b - a).normalized(); cut = mat('#d2a468', .9, noise=.3, scale=30)
    for p, s in ((a, -1), (b, 1)): rod(p, p + d * s * .008, r * .88, cut, seg=12); rod(p + d * s * .008, p + d * s * .011, r * .35, mat('#a87642', .9), seg=10)


def stake(u, d, h, lean=.06): a, b = at(u, d, -.02), at(u, d - lean, h); limb([a, a.lerp(b, .5), b], .036, .030, WOODEN(), 3, 9); ball(.031, mat('#d2a468', .9), None, b, (1, 1, .35), seg=9)


def rope(u, d, z, r):
    m = mat('#c8a868', .9, noise=.4, scale=60)
    for k in (-1, 0, 1): c = at(u + k * .017, d, z); tube([c + D_ * r * math.cos(a) + Vector((0, 0, r * 1.15 * math.sin(a))) for a in (2 * math.pi * i / 14 for i in range(14))], .009, m, closed=True, seg=5)


def stoneheap():
    for k, (u, d, z, s) in enumerate(((-.34, .10, 0, .20), (0, .14, 0, .22), (.35, .09, 0, .20), (-.22, -.22, 0, .20), (.18, -.24, 0, .21), (-.17, .03, .29, .18), (.19, .02, .30, .185), (-.01, -.20, .28, .19), (.01, -.05, .54, .165))): boulder(u, d, z, s, k * 1.3 + .3)
    for u in (-.40, .40): stake(u, .475, .56)
    beam(at(-.60, .39, .085), at(.60, .39, .085), .075); beam(at(-.58, .37, .255), at(.58, .37, .245), .068)      # the two logs that hold them
    for u in (-.40, .40): rope(u, .415, .25, .098)
    a = at(-.40, .415, .54); rod(a, a + Vector((0, 0, .34)), .012, mat('#a8743a', .8), seg=7)      # a strip of the owner's cloth, so that it is found on the hillside
    V = [a + Vector((0, 0, .33 - .13 * j)) + U_ * (.26 * i / 8) * (1 - .25 * j) + D_ * .025 * math.sin(i * .9) + Vector((0, 0, -.05 * (i / 8) ** 2)) for j in (0, 1) for i in range(9)]; mesh(V, [(i, i + 1, i + 10, i + 9) for i in range(8)], mat(TEAM, .85))
    pebbles(12, paint_stone, .46, .60, (.018, .045)); tufts(DRY, (16, .15, .13, tuple(at(.50, -.12)[:2])), (14, .14, .12, tuple(at(-.52, -.08)[:2])))


def stoneheap_rolled():
    beam(at(-.56, .16, .075), at(.50, .47, .080), .075); beam(at(-.10, .50, .068), at(.62, -.02, .150), .068)      # thrown over one another
    stake(-.40, .30, .34, -.16)
    for k, (u, d, s) in enumerate(((-.38, -.12, .115), (.12, -.20, .13), (-.05, .02, .07), (.36, -.24, .08), (-.18, -.30, .06))): boulder(u, d, 0, s, k * 1.7)
    pebbles(26, paint_stone, .10, .58, (.018, .050)); tufts(DRY, (14, .14, .12, tuple(at(.52, -.22)[:2])), (14, .14, .12, tuple(at(-.54, -.10)[:2])))


T = dict(group='decor', side=110, up=130, colours=56)
if __name__ == '__main__': run(dict(stoneheap=dict(T, fn=stoneheap), stoneheap_rolled=dict(T, fn=stoneheap_rolled)))
