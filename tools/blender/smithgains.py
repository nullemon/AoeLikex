"""Button pictures of the later steps of the Weapon Smithy (js/improve.js): each one thing, plain, lit and coloured like the other icons.

    python3 tools/blender/smithgains.py assets/ui all              every one, i_<name>.png
    python3 tools/blender/smithgains.py <outdir> helmets,scales    some of them
"""
from gains import *
from gains import steel, dark, cloth, ash, child, round_edges, slab
RED, brass = '#a3301f', lambda: bronze(BRONZE_L)
rect = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
both = lambda half: (half + [(-x, y) for x, y in half[::-1] if abs(x) > 1e-6])[::-1]


def glow(c, e): m = mat(c, .5); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = e; return m


def blade(q, w, y0, y1, m, bend=0., z=.05, edge=None, n=20, tip=0.):
    """A curved blade: its middle line bends to the right by bend; edge: another colour along the cutting side."""
    L, Q, E = [], [], []
    for i in range(n + 1):
        t = i / n; y = y0 + (y1 - y0) * t; x = bend * t * t; k = w * (1 if t < .72 else max(0., 1 - ((t - .72) / .28) ** 2)); L.append((x - w + (w - k) * 1.3, y)); Q.append((x + w - (w - k) * .7 * tip, y)); E.append((x + w * .45, y))
    slab(Q + L[::-1], -z, z, m, q, .02)
    if edge: slab(Q + [(x, y) for x, y in E[::-1]], -z * 1.35, z * 1.35, edge, q, .01)


def hilt(q, y, w=.34, grip=RED):
    slab(rect(-w, w, y - .12, y), -.1, .1, brass(), q, .03); rod((0, y - .1, 0), (0, y - .5, 0), .085, lac(grip), q, seg=12); ball(.15, brass(), q, (0, y - .56, 0), (1.15, .6, 1), seg=14)


def temper():
    """Hardened edges: the blade goes hot into the water; the edge is dark and cool, the back still glows."""
    p = flat((-12, 12, 0)); q = child(p, (.16, .30, .0), 148); blade(q, .19, -.42, 1.10, glow('#f0561a', .5), .10, .06, glow('#ffb42a', .7)); hilt(q, -.40, .30)
    w = wood(TEAK_L); t = child(p, (-.16, -.66, .12)); slab(both([(0, -.34), (.66, -.34), (.80, .30), (0, .30)]), -.02, .42, w, t, .03)
    for y in (-.20, .16): slab(rect(-.80, .80, y - .05, y + .05), .0, .46, dark(), t, .02)
    slab(rect(-.74, .74, .26, .36), -.02, .40, mat('#58b6cf', .15, 0, .1, 6), t, .02)
    for x, y, k in ((-.70, -.16, 1.), (-.42, -.10, 1.25), (-.14, -.14, .8)): tube([V((x + .07 * math.sin(a * 5.2), y + a * .72 * k, .3)) for a in np.linspace(0, 1, 12)], .042, mat('#e6eef0', .9), p, 7)      # steam


def watered():
    """Watered blades: a curved sword of the best steel, with a pattern like running water."""
    p = flat((-10, 12, 0)); q = child(p, (-.42, -.34, 0), -42); blade(q, .23, -.30, 1.66, steel('#cbd7e0'), .34, tip=.9)
    for k in range(13):
        y = -.20 + k * .125; c = .30 * ((y + .30) / 1.92) ** 2; tube([V((c + x, y + .05 * math.sin(x * 17 + k * 1.3) + .02 * math.sin(x * 40), .062)) for x in np.linspace(-.18, .18, 9)], .017, mat('#4f6474', .4, .2), q, 5)
    hilt(q, -.28, .40, '#1f5f6b'); tube([V(a) for a in spline([(.34, -.36, 0), (.44, -.60, 0), (.16, -.86, 0)], 5)], .045, brass(), q, 8)


def shaft(q, y0, y1, red=True):
    rod((0, y0, 0), (0, y1, 0), .055, ash(), q, seg=10); rod((0, y1 - .16, 0), (0, y1, 0), .075, lac(RED), q, seg=10)


def heads():
    """Steel arrow heads: one that cuts, one that tears, one that pierces."""
    p = flat((-10, 10, 0)); s = steel('#c3d0da')
    H = [[(0, .0), (.10, .04), (.13, .22), (.40, .34), (.44, .66), (.24, .46), (0, .42)], [(0, .0), (.08, .05), (.30, -.10), (.24, .16), (0, .82)], [(0, .0), (.09, .06), (.23, .28), (.17, .56), (0, .86)]]
    for (x, rz), h in zip(((-.66, 14), (0, 0), (.66, -14)), H): q = child(p, (x, -.02, 0), rz); shaft(q, -.94, .02); slab(both(h), -.06, .06, s, q, .025); rod((0, .02, .04), (0, .36, .04), .035, dark(), q, seg=8)


def rings(p, x0, x1, y0, y1, r=.115, z=0, holes=()):
    for j, y in enumerate(np.arange(y0, y1, r * 1.45)):
        for x in np.arange(x0 + (j % 2) * r * .85, x1, r * 1.7):
            if all((x - a) ** 2 + (y - b) ** 2 > c * c for a, b, c in holes): tube([V((x + a * .98, y + b, z + .03 * a / r)) for a, b, _ in ringpts(r, r, 0, n=12)], .030, steel('#aab6c0'), p, 5, True)


def narrow():
    """Narrow arrow heads: a long thin point goes through between the rings of mail."""
    p = flat((-8, 12, 0)); rings(p, -.36, .98, -.90, .95, .135); slab(rect(-.46, 1.06, -.98, .98), -.2, -.12, mat('#4a525b', .8), p, .02)
    q = child(p, (.08, .02, .34), -62, ry=0); rod((0, -1.12, 0), (0, -.18, 0), .07, ash(), q, seg=10); rod((0, -.34, 0), (0, -.14, 0), .10, lac(RED), q, seg=10); rod((0, -.16, 0), (0, .10, 0), .085, dark(), q, seg=4); rod((0, .08, 0), (0, .98, 0), .115, steel('#dfe8ee'), q, r2=.008, seg=4)


def helmets():
    """An iron helmet with a rim of brass and a curtain of rings for the neck."""
    p = flat((-12, 14, 0)); s = steel('#b7c4ce'); ball(.66, s, p, (0, .12, 0), (1, 1.12, .9), seg=30); slab([(.34, -.92), (.76, -.90), (.72, .02), (.34, .02)], -.10, .20, mat('#3b434b', .8), p, .04); slab([(-x, y) for x, y in [(.34, -.92), (.76, -.90), (.72, .02), (.34, .02)]][::-1], -.10, .20, mat('#3b434b', .8), p, .04)
    for j in range(5):
        for x in np.linspace(-.66, .66, 9) + (j % 2) * .07: 
            if abs(x) < .72 and not (abs(x) < .34): tube([V((x + a, -.16 - j * .165 + b, .24 + .06 * (1 - abs(x)))) for a, b, _ in ringpts(.095, .095, 0, n=10)], .028, steel('#a7b3bd'), p, 5, True)
    slab(rect(-.36, .36, -.42, -.02), -.2, .02, mat('#2a1c16', .9), p, .02)
    slab(both([(0, -.12), (.70, -.12), (.70, .10), (0, .16)]), .16, .56, brass(), p, .05); slab(both([(0, -.56), (.07, -.5), (.055, .3), (0, .34)]), .5, .62, s, p, .02)
    for x in (-.52, -.26, .26, .52): ball(.05, s, p, (x, .0, .58), seg=8)
    for a in (-38, 0, 38): tube([V((.68 * math.sin(R(a)) * math.cos(t), .12 + .75 * math.sin(t), .62 * math.cos(R(a)) * math.cos(t))) for t in np.linspace(.12, 1.5, 9)], .035, brass(), p, 6)
    rod((0, .82, 0), (0, 1.02, 0), .07, brass(), p, seg=10); ball(.09, lac(RED), p, (0, 1.06, 0), seg=10)


COAT = [(0, .62), (.2, .7), (.44, .62), (.98, .26), (.82, -.06), (.48, .2), (.44, -.2), (.58, -.92), (0, -.98)]


def in_coat(x, y, k=.05):
    x = abs(x); return (y < .62 - (x < .24) * .12 and ((x < .44 + max(0, -.2 - y) * .19 - k and y > -.88) or (.2 < y < .60 and x < .95 - abs(y - .3) * 1.0 and x > .3 and y > .30 - (x - .5) * .7 + .02 and y < .60 - (x - .44) * .62)))


def neck(p, c=RED): tube([V((x, .64 - .1 * (1 - (x / .22) ** 2), .12)) for x in np.linspace(-.22, .22, 9)], .05, lac(c), p, 7)


def footmail():
    """A long coat of iron rings."""
    p = flat((-10, 10, 0)); slab(both(COAT), -.12, .10, mat('#4b545d', .7), p, .06)
    for j, y in enumerate(np.arange(-.86, .62, .125)):
        for x in np.arange(-.98 + (j % 2) * .075, .99, .15):
            if in_coat(x, y): tube([V((x + a, y + b, .12)) for a, b, _ in ringpts(.075, .075, 0, n=10)], .024, steel('#b9c5ce'), p, 5, True)
    neck(p); slab(rect(-.57, .57, -1.0, -.90), .06, .17, brass(), p, .02); slab(rect(-.47, .47, -.30, -.18), .08, .19, lac('#6e2417'), p, .02); slab(rect(-.10, .10, -.34, -.14), .16, .24, brass(), p, .02)


def scales():
    """A light coat of small scales sewn on red cloth, with short sleeves."""
    p = flat((-10, 10, 0)); slab(both(COAT[:7] + [(.54, -.70), (0, -.74)]), -.12, .10, cloth(RED), p, .07); s, t = steel('#c6d1da'), steel('#8d9aa6')
    for j, y in enumerate(np.arange(.44, -.62, -.135)):
        for x in np.arange(-.42 + (j % 2) * .085, .43, .17):
            if abs(x) < .40: slab(both([(0, -.13), (.06, -.09), (.08, .0), (.08, .10), (0, .10)]), 0, .045, s if (j + round(x * 10)) % 3 else t, child(p, (x, y, .10 + .0 * j), rx=7), .012)
    neck(p, '#d9a23a'); slab(rect(-.54, .54, -.76, -.66), .06, .18, brass(), p, .02)
    for k in (-1, 1): slab([(k * x, y) for x, y in [(.80, -.06), (.98, .26), (.90, .30), (.72, .0)][::k]], .06, .16, brass(), p, .02)


def plates():
    """A short coat with a round plate on the breast and plates beside it."""
    p = flat((-10, 10, 0)); slab(both(COAT[:7] + [(.54, -.72), (0, -.76)]), -.12, .10, cloth('#235a72'), p, .07); s = steel('#cdd8e0')
    for y in (-.62, -.52): tube([V((x, y, .13)) for x in np.linspace(-.48, .48, 9)], .018, brass(), p, 5)
    for k in (-1, 1): slab([(k * x, y) for x, y in [(.34, -.36), (.52, -.34), (.50, .12), (.34, .22)][::k]], .06, .20, s, p, .03); slab([(k * x, y) for x, y in [(.80, -.06), (.98, .26), (.70, .44), (.56, .16)][::k]], .06, .17, s, p, .03)
    d = child(p, (0, -.06, .10)); rod((0, 0, 0), (0, 0, .12), .40, brass(), d, seg=30); rod((0, 0, .10), (0, 0, .17), .34, s, d, seg=30); ball(.13, brass(), d, (0, 0, .17), (1, 1, .6), seg=14)
    for a in range(0, 360, 45): ball(.035, brass(), d, (.27 * math.cos(R(a)), .27 * math.sin(R(a)), .18), seg=7)
    neck(p); 


def horse(p, coat='#8a4a24'):
    """Head and neck of a horse that looks to the left."""
    h, d = mat(coat, .7, 0, .2, 6), mat('#2a1812', .8); body = [(.86, -.98), (.98, -.30), (.82, .36), (.50, .74), (.22, .84), (-.02, .66), (-.34, .30), (-.74, -.06), (-.84, -.26), (-.72, -.42), (-.50, -.40), (-.18, -.20), (.08, -.10), (.16, -.42), (.06, -.98)]
    slab([(x, y) for x, y in body][::-1], -.20, .20, h, p, .12)
    for x in (.16, .32): slab([(x - .09, .70), (x + .09, .72), (x + .02, 1.06)], -.05 + x * .2, .06 + x * .2, h, p, .03)
    ball(.055, plain('#120c0a'), p, (-.10, .34, .23), seg=10); ball(.04, d, p, (-.70, -.17, .20), seg=8); tube([V((x, y, .16)) for x, y in ((-.72, -.33), (-.54, -.29), (-.44, -.27))], .018, d, p, 5)
    for k in range(9): t = k / 8; a = V((.36 + .52 * t + .08 * math.sin(t * 3), .86 - 1.5 * t, .10)); tube([a, a + V((.13, -.05, .02)), a + V((.17, -.25, .04))], .07, d, p, 7)


def bridle(p):
    r = lac(RED)
    for L in (((-.50, .16, .22), (-.42, -.10, .25), (-.40, -.38, .22)), ((.02, .68, .22), (.10, .30, .25), (.06, -.12, .22)), ((-.44, -.14, .25), (-.2, .02, .25), (.08, .10, .25))): tube([V(q) for q in L], .035, r, p, 6)
    for q in ((-.43, -.13, .27), (.09, .12, .27)): ball(.06, brass(), p, q, seg=8)


NECK = [(.02, -1.0), (.12, -.44), (.12, -.10), (.24, .30), (.46, .62), (.74, .34), (.92, -.30), (.84, -1.0)]


def horsecloth():
    """A quilt for the horse, thick and stitched, over neck and breast."""
    p = flat((-8, 12, 0)); horse(p); q = cloth('#e3d3a6'); slab(NECK, .12, .32, q, p, .07); st = plain('#a3834a')
    I = lambda x, y: x > (.06 if y < -.44 else .15 if y < -.1 else .15 + (y + .1) * .36) and x < (.88 if y < -.3 else .90 - (y + .3) * .42)
    for s in (-1, 1):
        for c in np.arange(-1.9, 2.4, .27):
            P = [(x, s * x + c) for x in np.linspace(0, .95, 40)]; P = [a for a in P if -.92 < a[1] < .54 and I(*a)]
            if len(P) > 3: tube([V((x, y, .335)) for x, y in P], .020, st, p, 5)
    rim = NECK[1:-1]; tube([V((x, y, .30)) for x, y in [NECK[0]] + rim + [NECK[-1]]], .055, lac(RED), p, 7); bridle(p)


def horsemail():
    """Mail over the neck of the horse, and a plate of steel for its face."""
    p = flat((-8, 12, 0)); horse(p, '#d9d2c4'); slab(NECK, .12, .28, mat('#454e57', .7), p, .06)
    I = lambda x, y: x > (.10 if y < -.44 else .19 if y < -.1 else .19 + (y + .1) * .36) and x < (.84 if y < -.3 else .86 - (y + .3) * .42)
    for j, y in enumerate(np.arange(-.92, .54, .13)):
        for x in np.arange((j % 2) * .078, .95, .156):
            if I(x, y): tube([V((x + a, y + b, .30)) for a, b, _ in ringpts(.078, .078, 0, n=10)], .025, steel('#bcc8d1'), p, 5, True)
    tube([V((x, y, .27)) for x, y in NECK], .05, brass(), p, 7)
    s = steel('#ced9e1'); slab([(.20, .82), (-.02, .64), (-.34, .29), (-.72, -.05), (-.76, -.18), (-.60, -.20), (-.30, .06), (-.16, .17), (-.22, .36), (-.02, .47), (.16, .52)], .10, .30, s, p, .03)
    for x, y in ((.10, .66), (-.14, .47), (-.40, .16), (-.64, -.10)): ball(.045, brass(), p, (x, y, .32), seg=8)
    slab([(-.02, .72), (.16, .84), (.02, 1.08)], .1, .2, lac(RED), p, .03); tube([V(q) for q in ((.02, -.12, .22), (.09, .2, .25), (.14, .56, .25))], .035, lac(RED), p, 6)


def armguards():
    """A pair of stiff guards for the lower arm, bound with straps."""
    p = flat((-10, 12, 0))
    for x, y, rz, z in ((-.40, .10, 16, 0), (.42, -.10, -10, .16)):
        q = child(p, (x, y, z), rz); lea = mat('#9a5a2c', .6, 0, .25, 8); slab(both([(0, -.86), (.24, -.82), (.30, -.3), (.40, .62), (.30, .84), (0, .92)]), -.16, .16, lea, q, .10)
        for e in (-1, 0, 1): slab([(e * .19 - .06, -.70), (e * .19 + .06, -.70), (e * .24 + .07, .66), (e * .24 - .07, .66)], .13, .22, steel('#c3cfd8'), q, .02)
        for y_, w in ((-.62, .30), (.02, .36), (.58, .42)): slab(rect(-w, w, y_ - .055, y_ + .055), .06, .26, lac(RED), q, .02); ball(.055, brass(), q, (0, y_, .27), seg=8)


SMITH = {'temper': (temper, 2.55, .53), 'watered': (watered, 2.35, .5), 'heads': (heads, 2.55, .52), 'narrow': (narrow, 2.4, .5), 'helmets': (helmets, 2.35, .53), 'footmail': (footmail, 2.25, .52), 'horsecloth': (horsecloth, 2.4, .53), 'horsemail': (horsemail, 2.4, .53), 'armguards': (armguards, 2.35, .52), 'scales': (scales, 2.2, .46), 'plates': (plates, 2.2, .46)}

if __name__ == '__main__':
    ICONS.update(SMITH)
    for n in (list(SMITH) if WHAT == 'all' else WHAT.split(',')): icon(n)
