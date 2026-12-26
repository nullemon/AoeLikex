"""The weapon signs on the buttons of the soldiers, and the eye on a message that can show its place: each one thing, plain and thick, so that it is read at the size of a thumbnail.

    python3 tools/blender/arms.py assets/ui all            every one: w_<name>.png, 88 picture pixels for at most 44 on the screen
    python3 tools/blender/arms.py <outdir> spear,bow       some of them

Which soldier wears which sign: WEAPON in js/ui.js.
"""
from gains import *
from gains import child, slab, round_edges
import panel

SHAFT = lambda: plain('#c99a5a', .6)
EDGE = lambda: steel('#e6eef4')


def spear():
    """The foot soldier's spear: a long shaft, a broad leaf of steel, a bronze shoe."""
    p = flat((-8, 10, 0)); q = child(p, (0, 0, .1), -42); rod((0, -1.16, 0), (0, .5, 0), .11, SHAFT(), q, seg=12); rod((0, -1.2, 0), (0, -.98, 0), .13, bronze(BRONZE_L), q, seg=12)
    slab([(0, 1.24), (-.33, .78), (-.24, .5), (0, .4), (.24, .5), (.33, .78)], -.08, .08, EDGE(), q, .03); rod((0, .3, 0), (0, .5, 0), .15, bronze(BRONZE_L), q, seg=12)
    tube([V((0, .5, .08)), V((0, 1.12, .08))], .028, steel('#9fb0be'), q, 5)


def sword():
    """A straight broad sword, the khanda: wide to the point, with a round guard and a spike on the pommel."""
    p = flat((-8, 10, 0)); q = child(p, (.02, -.02, .1), 42); w = .2
    slab([(-w, -.34), (-w * 1.12, .5), (-w * 1.5, .82), (0, 1.2), (w * 1.5, .82), (w * 1.12, .5), (w, -.34)][::-1], -.06, .06, EDGE(), q, .03)
    tube([V((0, -.3, .07)), V((0, .98, .07))], .028, steel('#9fb0be'), q, 5)
    slab([(-.44, -.5), (.44, -.5), (.44, -.34), (-.44, -.34)], -.1, .1, bronze(BRONZE_L), q, .04); rod((0, -.5, 0), (0, -.9, 0), .095, lac('#7a1f14'), q, seg=12)
    ball(.2, bronze(BRONZE_L), q, (0, -.96, 0), (1, .55, 1)); rod((0, -.96, 0), (0, -1.2, 0), .045, bronze(BRONZE_L), q, seg=8)


def bow():
    """A strung bow with one arrow on the string."""
    p = flat((-8, 10, 0)); q = child(p, (-.12, -.06, .1), -40); w = lac('#8a2a16')
    limb = [V(c) for c in spline([(-.2, -1.1, 0), (.06, -.98, 0), (.5, -.52, 0), (.36, 0, 0), (.5, .52, 0), (.06, .98, 0), (-.2, 1.1, 0)], 6)]; n = len(limb)
    tube(limb, [.05 + .07 * math.sin(math.pi * k / (n - 1)) for k in range(n)], w, q, 12)
    for y in (-.3, .3): tube(ringpts(.125, .125, 0, n=14), .03, bronze(BRONZE_L), child(q, (.4 if y else 0, y, 0), 0, 1., 90), 6, True)
    rod((.33, -.2, 0), (.33, .2, 0), .13, plain('#3a2416', .6), q, seg=12)
    tube([V((-.2, -1.1, 0)), V((-.5, 0, 0)), V((-.2, 1.1, 0))], .026, plain('#efe2c0', .5), q, 5)
    rod((-.5, 0, .04), (.94, 0, .04), .042, SHAFT(), q, seg=8); slab([(1.3, 0), (.9, .17), (.98, 0), (.9, -.17)], -.0, .08, EDGE(), q, .02)
    for s in (-1, 1): slab([(-.5, 0), (-.22, 0), (-.34, .16 * s), (-.6, .16 * s)][::s], .0, .06, plain('#f0ead8', .6), q)


def lance():
    """The horseman's lance: longer and slimmer than the spear, with a forked pennant below the head."""
    p = flat((-8, 10, 0)); q = child(p, (0, 0, .1), -42); rod((0, -1.22, 0), (0, .72, 0), .09, SHAFT(), q, seg=12); rod((0, -1.24, 0), (0, -1.06, 0), .11, bronze(BRONZE_L), q, seg=12)
    slab([(0, 1.28), (-.2, .92), (-.12, .72), (.12, .72), (.2, .92)], -.07, .07, EDGE(), q, .03); rod((0, .6, 0), (0, .74, 0), .12, bronze(BRONZE_L), q, seg=12)
    v, f = [], []
    for i in range(13):
        t = i / 12; fork = .5 * max(0, t - .45) / .55
        for j in range(7):
            u = j / 6; y = .56 - u * .54 - t * .06; gap = fork * .3 * (1 - abs(u - .5) * 2) if t > .45 else 0
            v.append((.07 + t * 1.0 - gap, y + .05 * math.sin(t * 9 + u * 2) * t, .02 + .09 * math.sin(t * 8) * t ** .5))
    for i in range(12):
        for j in range(6): f.append((i * 7 + j, i * 7 + 7 + j, i * 7 + 8 + j, i * 7 + 1 + j))
    mesh(v, f, mat('#c22a16', .8, 0, .15, 6), q)


def gun():
    """A matchlock: long iron barrel on a curved stock, bound with brass, the match glowing at the lock."""
    p = flat((-8, 10, 0)); q = child(p, (.04, .0, .1), 42); w = wood(TEAK_L)
    rod((0, -.1, .06), (0, 1.24, .06), .1, dark(), q, seg=12); rod((0, 1.16, .06), (0, 1.26, .06), .13, steel(), q, seg=12)
    stock = [V(c) for c in spline([(0, .9, -.04), (0, .1, -.06), (-.02, -.42, -.05), (-.16, -.84, -.02), (-.34, -1.14, 0)], 5)]; n = len(stock)
    tube(stock, [.11 + .13 * (k / (n - 1)) ** 2 for k in range(n)], w, q, 12)
    for y in (.82, .46, .1): rod((0, y - .04, .03), (0, y + .04, .03), .155, bronze(BRONZE_L), q, seg=12)
    tube([V((.1, -.2, .08)), V((.24, -.06, .14)), V((.2, .1, .16)), V((.1, .12, .14))], .035, bronze(BRONZE_L), q, 6); ball(.065, plain('#ff8a2a', .4), q, (.1, .14, .14), seg=8)
    tube([V((.1, -.3, -.1)), V((.16, -.52, -.14)), V((.06, -.7, -.12))], .022, plain('#e8dcc0'), q, 5)


def cannon():
    """A bronze gun on its block, and two balls beside it."""
    p = flat((-12, 22, 0)); b = bronze(BRONZE_L); q = child(p, (-.04, .1, .1), 0, 1., 0, 0)
    prof = [(-.95, .05), (-.9, .2), (-.78, .3), (-.7, .34), (-.6, .3), (.0, .26), (.06, .31), (.14, .26), (.7, .21), (.76, .29), (.9, .29), (.92, .14), (.92, .0)]
    v, f, seg = [], [], 22
    for x, r in prof:
        for k in range(seg): a = 2 * math.pi * k / seg; v.append((x, r * math.cos(a), r * math.sin(a)))
    for i in range(len(prof) - 1):
        for k in range(seg): f.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    g = child(q, (.0, .12, .12), 16); mesh(v, f, b, g); ball(.13, b, g, (-1.02, 0, 0), seg=12); rod((.9, 0, 0), (.93, 0, 0), .13, plain('#1a120c'), g, seg=14)
    round_edges(box(1.5, .26, .7, (-.16, -.44, 0), wood(TEAK), q, (0, 0, 4)), .04); round_edges(box(.5, .3, .6, (-.3, -.2, 0), wood(TEAK_L), q, (0, 0, 16)), .04)
    for x, z in ((.72, .34), (1.0, .1)): ball(.19, dark(), q, (x, -.66, z), seg=16)


def goad():
    """The ankusha of the elephant driver: a short thick staff, a spike at its end and a great hook beside it."""
    p = flat((-8, 10, 0)); q = child(p, (-.08, -.04, .1), -40); rod((0, -1.12, 0), (0, .46, 0), .12, SHAFT(), q, seg=12); ball(.17, bronze(BRONZE_L), q, (0, -1.14, 0))
    for y in (-.62, -.2): rod((0, y - .04, 0), (0, y + .04, 0), .15, bronze(BRONZE_L), q, seg=12)
    rod((0, .36, 0), (0, .62, 0), .16, bronze(BRONZE_L), q, seg=12); slab([(0, 1.26), (-.17, .62), (.17, .62)], -.08, .08, EDGE(), q, .02)
    hook = [V(c) for c in spline([(0, .56, 0), (.34, .74, 0), (.7, .62, 0), (.8, .26, 0), (.6, -.02, 0), (.36, .02, 0)], 5)]; m = len(hook); tube(hook, [.12 - .085 * (i / (m - 1)) for i in range(m)], EDGE(), q, 10)


def eye():
    """An open eye, drawn with a line of kohl as in the old paintings: look at this place."""
    p = flat((0, 0, 0)); lid = lambda s, h: [V((x, s * h * (1 - (x / 1.12) ** 2) ** .8, 0)) for x in np.linspace(-1.12, 1.12, 21)]
    up, low = lid(1, .62), lid(-1, .46); pts = [(c.x, c.y) for c in up] + [(c.x, c.y) for c in low[-2:0:-1]]
    slab(pts[::-1], -.04, .05, plain('#f4ead2', .4), p); ball(.4, mat('#6a3c14', .3, 0, .1, 4), p, (0, .04, .05), (1, 1, .3), seg=24); ball(.2, plain('#140c08', .3), p, (0, .04, .13), (1, 1, .3), seg=18); ball(.07, plain('#fff8e8', .2), p, (-.13, .17, .19), (1, 1, .3), seg=8)
    tube(up + [V((1.34, .1, 0))], [.05] * 4 + [.085] * 13 + [.06] * 4 + [.03], plain('#1a100a', .5), p, 8); tube(low, .045, bronze(BRONZE_L), p, 8)


# name: (model, units across the cell, height of the ground in the cell)
SIGNS = {'spear': (spear, 2.1, .5), 'sword': (sword, 2.15, .5), 'bow': (bow, 2.2, .5), 'lance': (lance, 2.2, .5), 'gun': (gun, 2.15, .5), 'cannon': (cannon, 2.25, .5), 'goad': (goad, 2.2, .5), 'eye': (eye, 2.75, .5)}


def sign(n):
    fn, across, gy = SIGNS[n]; pa.INK = .4; size = 88
    stage(size, size, size / across, size * gy); fn(); picture(('i_' if n == 'eye' else 'w_') + n, size, size, 56, shadow=True)


if __name__ == '__main__':
    for n in (list(SIGNS) if WHAT == 'all' else WHAT.split(',')): sign(n)
