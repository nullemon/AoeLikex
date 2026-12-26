"""The north arrow beside the small map: a golden lotus bud on a short stalk, lying on a dark round dial with a silver rim. The bud points north.

    python3 tools/blender/north.py <outdir> north      writes north.png: 24 pictures in a row, turned by 15 degrees clockwise each, so that the light always comes from the same side

No letters, and nothing that reaches out sideways: only one line with a point. 2 picture pixels per screen pixel, 33 screen pixels across.
"""
from panel import *
import panel
N, SIDE = 24, 66


def dial(turn):
    p = flat(); sil = mat('#8f8d86', .5, .3, .25, 8, .3); dark = mat('#14161c', .7, 0, .2, 8, .3); gold = mat('#b9a468', .4, .35); deep = mat('#7e6a3a', .45, .35)
    ring = lambda r, z, n=64: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    rod((0, 0, -.12), (0, 0, 0), .93, dark, p, seg=64)
    tube([V(q) for q in ring(.895, .0)], .085, sil, p, 10, closed=True); tube([V(q) for q in ring(.755, .0)], .028, mat('#6d6f76', .5, .3), p, 6, closed=True)
    a = link(bpy.data.objects.new('n', None), p, (0, 0, 0), (0, 0, -turn))
    for ang, l, w, z, m in ((90 + 24, .50, .24, .03, deep), (90 - 24, .50, .24, .03, deep), (90, 1.02, .36, .07, gold)): leaf(a, (0, -.32), ang, l, w, m, h=.15, z=z, rib=.25)      # two outer petals close to the bud
    tube([V((0, y, .05)) for y in (-.64, -.48, -.3)], .050, sil, a, 8); ball(.085, sil, a, (0, -.33, .08), (1, .8, .8), seg=12); ball(.062, sil, a, (0, -.64, .05), seg=10)


if __name__ == '__main__':
    todo = [int(k) for k in os.environ['ONLY'].split(',')] if os.environ.get('ONLY') else range(N); out = Image.new('RGBA', (SIDE * len(todo), SIDE)); pa.INK = .4
    for i, k in enumerate(todo): stage(SIDE, SIDE, SIDE / 2.0, SIDE / 2); dial(k * 360 / N); out.paste(picture('_n', SIDE, SIDE, 40), (i * SIDE, 0))
    save_png(out, os.path.join(OUT, 'north.png')); os.remove(os.path.join(OUT, '_n.png')); print('north', out.size, os.path.getsize(os.path.join(OUT, 'north.png')))
