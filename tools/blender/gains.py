"""Button pictures of the improvements that can be bought (js/improve.js): each one thing, plain, lit and coloured like the other icons.

    python3 tools/blender/gains.py assets/ui all          every one, i_<name>.png
    python3 tools/blender/gains.py <outdir> plough,cart   some of them
"""
from panel import *

steel = lambda c='#b9c5cf': mat(c, .28, .3, .1, 6)
dark = lambda: mat('#5d6b78', .32, .3, .2, 7, .25)
cloth = lambda c: mat(c, .85, 0, .15, 6)
ash = lambda: plain('#c08a4c')


def child(p, at=(0, 0, 0), rz=0, k=1., rx=0, ry=0):
    q = link(bpy.data.objects.new('c', None), p, at, (rx, ry, rz)); q.scale = (k,) * 3; return q


def round_edges(o, w=.03, n=2):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = n; return o


def slab(pts, z0, z1, m, p, bevel=0.):
    """A flat piece with this outline (counter-clockwise), from z0 to z1."""
    n = len(pts); o = mesh([(x, y, z) for z in (z0, z1) for x, y in pts], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, p, smooth=False)
    return round_edges(o, bevel) if bevel else o


def plough():
    """The wooden plough of the fields, with a share of iron."""
    p = flat((-10, 14, 0)); w = wood(TEAK_L); body = [V(q) for q in spline([(-.42, -.5, 0), (-.02, -.44, 0), (.3, -.1, 0), (.52, .4, 0), (.86, .8, 0)], 5)]
    for a, b, t in zip(body, body[1:], range(99)): rod(a, b, .15 - t * .004, w, p, seg=12)
    ball(.12, w, p, tuple(body[-1])); rod((.72, .74, -.3), (.86, .7, .34), .07, ash(), p)                          # the handle one holds
    beam = [V(q) for q in spline([(.12, -.3, 0), (-.2, .16, 0), (-.7, .42, 0), (-1.06, .5, 0)], 5)]; tube(beam, .075, ash(), p, 10)
    slab([(-1.0, -.82), (-.2, -.72), (.1, -.42), (-.02, -.3), (-.34, -.42)], -.13, .13, steel(), p, .05)              # the share
    for x, y in ((-.2, -.52), (-.02, -.44)): ball(.05, dark(), p, (x, y, .15), seg=8)


def axe():
    p = flat((-10, 12, 0)); q = child(p, (.06, -.04, .1), -36); rod((0, -1.06, 0), (0, .92, 0), .075, ash(), q, seg=12); ball(.09, ash(), q, (0, -1.06, 0), (1.1, .8, 1.1))
    slab([(-.13, .34), (.12, .34), (.34, .22), (.62, .07), (.72, .32), (.72, .7), (.6, .92), (.34, .78), (.12, .74), (-.13, .74)], -.09, .09, dark(), q, .04)
    slab([(.56, .1), (.74, -.02), (.92, .3), (.92, .72), (.74, 1.02), (.54, .9), (.66, .7), (.66, .32)], -.07, .07, steel('#dfe8ee'), q, .02)  # the edge


def wheel(p, at, r, spokes=0, m=None, z=.1):
    q = child(p, at); w = m or wood(TEAK_L)
    if spokes:
        tube(ringpts(r * .86, r * .86, 0, n=30), r * .13, w, q, 8, True)
        for k in range(spokes): a = k * 2 * math.pi / spokes; rod((0, 0, 0), (r * .84 * math.cos(a), r * .84 * math.sin(a), 0), r * .065, w, q, seg=8)
    else:
        rod((0, 0, -z), (0, 0, z), r, w, q, seg=30)
        for x in (-.36, .36): box(.03, 1.86 * r * .92, .02, (x * r, 0, z), wood(TEAK_D), q)
        box(1.5 * r, .16 * r, .05, (0, .0, z), wood(TEAK_D), q)
    rod((0, 0, -z * 1.5), (0, 0, z * 1.9), r * .2, bronze(), q, seg=14)


def cart():
    """The two-ox cart without its oxen: one big wheel, sacks, and the pole with the yoke for two."""
    p = flat((-12, 16, 0)); w = wood(TEAK_L); box(1.36, .13, .7, (.22, -.12, 0), w, p); rod((-.4, -.14, 0), (-1.12, -.02, 0), .055, ash(), p); rod((-1.06, .0, -.6), (-1.06, .0, .7), .085, ash(), p)
    for z in (-.46, -.16, .24, .54): rod((-1.06, .02, z), (-1.0, -.36, z), .04, ash(), p)
    for x, y, r, c in ((-.12, .14, .27, '#d9c08a'), (.36, .16, .29, '#cdb078'), (.74, .12, .24, '#dcc792'), (.14, .44, .25, '#e2cd9a'), (.52, .46, .24, '#d2b680')):
        ball(r, cloth(c), p, (x, y, .02), (1.12, .84, .9), seg=14); tube(ringpts(r * .3, r * .3, 0, n=10), .03, plain('#8a5a2c'), child(p, (x, y + r * .8, .02), 0, 1., 90), 6, True)
    for x in (-.4, .84): rod((x, -.1, .3), (x + (.05 if x > 0 else -.05), .52, .3), .045, ash(), p)
    rod((-.46, .3, .32), (.9, .3, .32), .035, ash(), p); wheel(p, (.24, -.36, .46), .52)


def chisels():
    p = flat((-14, 14, 0)); c = mat('#a69c8a', .9, 0, .25, 5, .8)
    for x, y, w, h, rz in ((-.42, -.44, .74, .72, 4), (.42, -.46, .72, .68, -5)): round_edges(box(w, h, .6, (x, y, -.1), c, p, (0, 0, rz), .04), .06)      # a block, split
    def chisel(at, rz, k=1.):
        q = child(p, at, rz, k); rod((0, -.12, 0), (0, .66, 0), .1, dark(), q, seg=8); slab([(-.1, -.1), (-.15, -.5), (.15, -.5), (.1, -.1)], -.06, .06, steel('#dfe8ee'), q, .02); rod((0, .6, 0), (0, .7, 0), .15, steel(), q, seg=12)
    chisel((-.0, .1, .14), 4, 1.12); chisel((.62, .34, .2), -38, .98)


def wootz():
    """A broad blade of watered steel over the round cake of steel it is forged from."""
    p = flat((-10, 12, 0)); ball(.4, dark(), p, (-.56, -.56, -.1), (1, 1, .55), seg=22); tube(ringpts(.26, .26, 0, n=20), .03, steel('#8d9aa6'), child(p, (-.56, -.56, .1)), 6, True)
    q = child(p, (.1, .06, .16), -40); w = .2; prof = [(-w, -.36), (-w * .95, .3), (-w * 1.35, .72), (0, 1.12), (w * 1.35, .72), (w * .95, .3), (w, -.36)][::-1]; slab(prof, -.05, .05, steel('#c4d0da'), q, .03)
    for k in range(9):      # the grain of the steel, like water
        y = -.26 + k * .13; tube([V((x, y + .035 * math.sin(x * 22 + k * 2.1), .055)) for x in np.linspace(-.16, .16, 7)], .011, mat('#8b9aa7', .4, .2), q, 5)
    slab([(-.36, -.46), (.36, -.46), (.36, -.34), (-.36, -.34)], -.09, .09, bronze(BRONZE_L), q, .03); rod((0, -.46, 0), (0, -.86, 0), .085, lac('#6e2417'), q, seg=12); ball(.14, bronze(BRONZE_L), q, (0, -.94, 0), (1, .8, 1))


def coat():
    """A quilted coat on its hanger: thick cotton, stitched through."""
    p = flat((-10, 10, 0)); c, hem = cloth('#d8cbaa'), cloth('#8e2a1c'); half = [(0, .62), (.2, .7), (.44, .62), (1.0, .2), (.82, -.1), (.46, .2), (.42, -.2), (.6, -.9), (0, -.98)]
    out = half + [(-x, y) for x, y in half[::-1][1:-1]]; slab(out[::-1], -.15, .15, c, p, .1)
    line = lambda pts: tube([V((x, y, .16)) for x, y in pts], .014, cloth('#a8946a'), p, 5)
    for x in (-.32, -.16, .16, .32): line([(x, .56), (x * 1.02, 0), (x * 1.4, -.86)])
    for y in (.3, .02, -.26, -.54): line([(-.42 - max(0, -y) * .16, y), (.42 + max(0, -y) * .16, y)])
    for s in (-1, 1): line([(s * .5, .5), (s * .7, .06)]); line([(s * .68, .4), (s * .84, .02)])
    slab([(-.06, -.93), (.06, -.93), (.06, .6), (-.06, .6)], .13, .19, hem, p, .015); slab([(-.62, -.98), (.62, -.98), (.58, -.84), (-.58, -.84)], .1, .18, hem, p, .02)
    tube([V((x, .64 - .1 * (1 - (x / .22) ** 2), .12)) for x in np.linspace(-.22, .22, 9)], .055, hem, p, 7)
    for y in (.4, .12, -.16): ball(.055, bronze(BRONZE_L), p, (0, y, .22), seg=8)


def strings():
    """A strung bow, and a hank of bowstring."""
    p = flat((-10, 12, 0)); a = [V(q) for q in spline([(-.62, 1.0, 0), (-.24, .8, 0), (.16, .36, 0), (.26, 0, 0), (.16, -.36, 0), (-.24, -.8, 0), (-.62, -1.0, 0)], 5)]; q = child(p, (.4, .06, 0), -14)
    tube(a, .07, ash(), q, 10); rod((.25, -.16, 0), (.25, .16, 0), .105, lac('#8e2a1c'), q, seg=12); rod((-.6, .98, .02), (-.6, -.98, .02), .028, plain('#f2e6c8'), q, seg=7)
    for y in (.98, -.98): ball(.07, lac('#8e2a1c'), q, (-.6, y, 0), seg=8)
    h = child(p, (-.62, -.42, .16), 24); cord = plain('#ecdcb4')
    for k in range(5): tube([V((x * (.24 + k * .035), y * (.42 + k * .03), .05 * math.sin(k * 2))) for x, y, _ in ringpts(1, 1, 0, n=22)], .036, cord if k % 2 else plain('#d8c294'), h, 6, True)
    rod((-.36, .0, .03), (.36, .0, .03), .1, plain('#c9b07a'), h, seg=10)


def stirrups():
    p = flat((-8, 14, 0)); st = steel('#aab7c2')
    for x, y, rz, z in ((-.4, .06, 5, 0), (.46, -.14, -5, .12)):
        q = child(p, (x, y, z), rz); slab([(-.09, .36), (.09, .36), (.09, 1.06), (-.09, 1.06)], -.03, .03, lac('#7a3a1a'), q, .015); slab([(-.14, .8), (.14, .8), (.14, .96), (-.14, .96)], -.05, .05, bronze(BRONZE_L), q, .02)
        pts = spline([(0, .34, 0), (.24, .2, 0), (.4, -.2, 0), (.38, -.58, 0)], 5)
        for s in (-1, 1): tube([V((s * a, b, 0)) for a, b, _ in pts], .065, st, q, 9)
        rod((-.1, .36, 0), (.1, .36, 0), .08, st, q, seg=10); round_edges(box(.92, .13, .42, (0, -.62, 0), st, q), .04)


def armour():
    """An elephant's head with plates on brow and trunk: it goes better guarded into battle."""
    p = flat((-8, 0, 0)); g = mat('#8f8a88', .85, 0, .25, 5, .5); d = mat('#777271', .85, 0, .25, 5, .5); gold = bronze(BRONZE_L); st = steel('#c2ced8')
    for s in (-1, 1): slab([(s * x, y) for x, y in ([(.3, .56), (.62, .7), (1.0, .46), (1.04, .06), (.84, -.3), (.6, -.38), (.38, -.08)][::s])][::-1], -.16, -.04, d, p, .06)
    ball(.58, g, p, (0, .28, 0), (.94, 1.06, .8), seg=24); ball(.3, g, p, (-.22, .66, .02), (1, 1, 1), seg=16); ball(.3, g, p, (.22, .66, .02), (1, 1, 1), seg=16)
    t = spline([(0, .1, .36), (0, -.3, .4), (.02, -.7, .3), (.16, -.98, .26), (.36, -.96, .3)], 5); n = len(t)
    for i in range(n - 1): rod(t[i], t[i + 1], .25 - .14 * i / n, g, p, r2=.25 - .14 * (i + 1) / n, seg=14)
    for s in (-1, 1): tube([V(q) for q in spline([(s * .26, -.14, .3), (s * .42, -.46, .46), (s * .44, -.74, .62)], 5)], .065, plain('#f1e6cc', .4), p, 9); ball(.055, plain('#1c1410'), p, (s * .36, .16, .42), seg=8)
    slab([(-.3, .7), (-.38, .4), (-.24, .14), (0, -.04), (.24, .14), (.38, .4), (.3, .7), (0, .84)], .5, .58, st, p, .03)                                       # the brow
    for x, y in ((-.24, .62), (.24, .62), (-.28, .38), (.28, .38), (0, .74), (0, .08)): ball(.045, gold, p, (x, y, .6), seg=8)
    ball(.14, gold, p, (0, .42, .58), (1, 1, .5), seg=14)
    for k, y in enumerate((-.14, -.32, -.5)): round_edges(box(.42 - k * .05, .15, .1, (0, y, .64 - k * .03), st, p), .03)


def carriage():
    """A bronze gun on its two-wheeled carriage."""
    p = flat((-12, 18, 0)); w = wood(TEAK_L); tube([V((-.3, -.12, 0)), V((.3, -.42, 0)), V((1.0, -.74, 0))], .13, w, p, 10); q = child(p, (-.16, .16, 0), 12)
    gold = bronze(BRONZE_L); rod((-.98, 0, 0), (.62, 0, 0), .17, gold, q, r2=.25, seg=20); ball(.25, gold, q, (.62, 0, 0), (.6, 1, 1), seg=16); ball(.1, gold, q, (.86, 0, 0), seg=10); rod((-1.0, 0, 0), (-.88, 0, 0), .23, gold, q, seg=20); rod((-1.015, 0, 0), (-1.0, 0, 0), .11, plain('#17100a'), q, seg=16)
    for x in (-.5, -.02, .4): rod((x - .03, 0, 0), (x + .03, 0, 0), .2 + (x + .98) * .05, bronze(), q, seg=20)
    wheel(p, (-.08, -.28, .42), .6, 8)


def waterengine():
    """The vat with its pump, and the jet that puts out a fire."""
    p = flat((-14, 14, 0)); w = wood(TEAK_L); dk = wood(TEAK_D); gold = bronze(BRONZE_L); blue = mat('#5fb4dc', .15, 0, .1, 6); pale = mat('#d8f0fa', .2, 0, .1, 6)
    rod((-.3, -.98, 0), (-.3, -.1, 0), .56, w, p, r2=.64, seg=26)
    for k in range(9): a = math.pi * (k + .5) / 9; rod((-.3 - .57 * math.cos(a), -.98, .57 * math.sin(a)), (-.3 - .65 * math.cos(a), -.1, .65 * math.sin(a)), .018, dk, p, seg=6)
    for y, r in ((-.82, .60), (-.3, .65)): rod((-.3, y - .05, 0), (-.3, y + .05, 0), r, dark(), p, seg=26)
    rod((-.3, -.12, 0), (-.3, -.06, 0), .57, blue, p, seg=26); rod((-.3, -.1, .1), (-.3, .5, .1), .13, gold, p, seg=16); ball(.16, gold, p, (-.3, .52, .1), seg=14)
    rod((-.98, .3, .26), (.2, .78, .26), .055, ash(), p, seg=10); rod((-.98, .3, 0), (-.98, .3, .5), .05, ash(), p, seg=8)       # the lever two men work
    sp = [V(q) for q in spline([(-.3, .46, .12), (-.02, .62, .14), (.26, .56, .14)], 5)]; tube(sp, .085, gold, p, 12); rod((.22, .575, .14), (.34, .53, .14), .12, gold, p, seg=14)
    jet = [V(q) for q in spline([(.34, .53, .14), (.66, .36, .14), (.86, -.1, .14), (.94, -.6, .14)], 5)]; tube(jet, .085, pale, p, 10)
    for x, y, r in ((.94, -.74, .13), (.76, -.82, .09), (1.08, -.8, .1), (.66, -.62, .06), (1.12, -.56, .06), (.94, -.94, .08), (1.02, -.2, .05)): ball(r, blue if r < .1 else pale, p, (x, y, .16), seg=12)


def beam():
    """The heavy beam with its iron spikes, falling from its ropes."""
    p = flat((-14, 14, -20)); w = wood(TEAK_L); ir = dark()
    rod((-1.0, 0, 0), (1.0, 0, 0), .27, w, p, r2=.25, seg=22); rod((1.0, 0, 0), (1.015, 0, 0), .2, wood(TEAK_D), p, seg=22)
    for x in (-.88, -.32, .32, .88): rod((x - .055, 0, 0), (x + .055, 0, 0), .295, ir, p, seg=22)
    for x in (-.6, 0, .6):
        for a in (-90, -38, -142): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); rod((x, .24 * s, .24 * c), (x, .62 * s, .62 * c), .075, bronze(BRONZE_L), p, r2=.008, seg=10)
    rope = mat('#d8b878', .9, .2, 0, 30)
    for x in (-.55, .55): [rod((x + e - .03, 0, 0), (x + e + .03, 0, 0), .30, rope, p, seg=18) for e in (-.05, .03)]; tube([V(q) for q in spline([(x, .26, .1), (x + .07, .55, .1), (x - .06, .8, .1), (x + .02, 1.05, .1)], 5)], .045, rope, p, 10)


def capital():
    """A great walled city of the Shahi Age: a red wall with pointed battlements, a high gate between two towers with roof kiosks, flat-roofed houses rising behind."""
    p = flat((-12, 12, 0)); red = mat('#b96a52', .7, 0, .16, 7); rose = mat('#d29a80', .7, 0, .12, 6); marb = mat('#efe6d6', .6, 0, .08, 6); pale = mat('#ecd3a4', .7, 0, .1, 6); dk = mat('#33221a', .9); gold = bronze(BRONZE_L)
    rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; leaf = lambda x, y, w, h: [(x - w, y), (x + w, y), (x + w, y + h * .5), (x, y + h), (x - w, y + h * .5)]
    for x0, x1, top in ((-.90, -.50, .42), (-.52, -.12, .64), (.10, .50, .74), (.50, .90, .48)):      # the town behind the wall: flat roofs with a low parapet, a dark window each
        slab(rect(x0, x1, -.2, top), -.18, -.06, pale, p, .02); slab(rect(x0 - .03, x1 + .03, top - .02, top + .05), -.19, -.05, rose, p, .01); slab(rect((x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, top - .30, top - .14), -.06, -.04, dk, p)
    slab(rect(-1.0, 1.0, -.95, -.04), 0, .16, red, p, .03); slab(rect(-1.0, 1.0, -.10, -.04), .15, .19, marb, p)
    for k in range(10): slab(leaf(-.90 + k * .20, -.04, .075, .17), 0, .16, red, p, .015)
    for s in (-1, 1):       # the towers of the gate, each with a small kiosk: four posts, an eave, a dome
        x = s * .47; slab(rect(x - .19, x + .19, -.95, .30), .04, .27, red, p, .03); slab(rect(x - .21, x + .21, .26, .33), .03, .29, marb, p, .01); slab(rect(x - .21, x + .21, -.62, -.57), .26, .29, marb, p)
        slab(rect(x - .04, x + .04, -.30, -.06), .26, .29, dk, p)
        for e in (-1, 1): slab(rect(x + e * .12 - .022, x + e * .12 + .022, .33, .53), .08, .22, marb, p)
        slab(rect(x - .22, x + .22, .52, .57), .05, .26, rose, p, .01); ball(.15, marb, p, (x, .57, .15), (1, .95, .8), seg=16); ball(.035, gold, p, (x, .75, .15), seg=8)
    arch = [(-.20, -.95), (.20, -.95), (.20, -.50), (.13, -.34), (0, -.22), (-.13, -.34), (-.20, -.50)]; frame = [(-.27, -.95), (.27, -.95), (.27, -.12), (-.27, -.12)]
    slab(frame, .14, .2, marb, p, .01); slab(arch, .19, .22, dk, p); slab(rect(-.27, .27, -.99, -.95), .1, .3, rose, p, .01)


GAINS = {'capital': (capital, 2.45, .5), 'plough': (plough, 2.35, .52), 'axe': (axe, 2.35, .52), 'cart': (cart, 2.4, .47), 'chisels': (chisels, 2.3, .5), 'wootz': (wootz, 2.35, .5), 'coat': (coat, 2.25, .52), 'strings': (strings, 2.35, .5), 'stirrups': (stirrups, 2.15, .47), 'armour': (armour, 2.4, .5), 'carriage': (carriage, 2.45, .5), 'waterengine': (waterengine, 2.35, .5), 'beam': (beam, 2.45, .5)}

if __name__ == '__main__':
    ICONS.update(GAINS)
    for n in (list(GAINS) if WHAT == 'all' else WHAT.split(',')): icon(n)
