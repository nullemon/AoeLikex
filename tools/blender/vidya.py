"""The Vidyapitha, the seat of learning, in the four ages (vidya, vidya_a2, vidya_a3, vidya_a4). See kit.py for how to run.

A worldly house of learning, as the old city of Takshashila is described: teachers who take pupils into their own houses and courts and teach them the bow and the art of war,
healing, statecraft, reckoning and the stars. It is NOT a monastery and not a temple school: no cells of monks, no shrine, no image, no sacred sign, no robe of an order.
What marks it in every age: an open court where a teacher sits before a half circle of pupils, palm-leaf books on low stands, a sand board for sums, an archery butt with a bow
rack, and a bed of healing plants. From the Kila Age on a platform with a gnomon (a staff whose shadow tells the hour) and a water clock; in the Shahi Age a library hall.
Models looked at: village schools under a tree; brick courts with pillared verandas of the early cities; the pillared stone halls (mandapa as a building form, here without any
shrine) of the regional kingdoms; the masonry instruments of the observatories (their form is older than the surviving ones at Jaipur and Delhi, which are of the 1720s and are
not copied); the red sandstone palace halls and the book house (kitabkhana) of the great courts.
The scholars are part of the picture, never soldiers and never harmed: in the pictures of fire and of the fall (FALL=1, hurt.py) they are simply not there."""
from kit import *
import bld_hall as H, bld_military as M, bld_animals as A, houses as D, age2 as T2, age3 as T3, age4 as T4, bazaar as BZ
from core import OUT, WHAT
import core as pa
import sys

rnd = T3.rnd
PEOPLE = not os.environ.get('FALL') and 'hurt' not in os.path.basename(sys.argv[0]) and not WHAT.endswith('_fall')      # nobody sits in a burning court
SKINS = ['#94674a', '#855a40', '#a07254', '#764c34']
COTTON = ['#f1e6cc', '#e6d6b0', '#d9c59a', '#c9d2c0', '#e8dcc0']
WRAPS = ['#33589c', '#5f8d3c', '#b9722a', '#2f7f86', '#8a5a34', '#c9a23a']      # indigo, leaf green, rust, teal, bark, turmeric: dyes of the country, none the robe of an order
PALM = lambda: mat('#e2cf9a', .9, noise=.15, scale=30)
INKW = lambda: mat('#2a1c14', .9)
POLE = lambda: mat('#8a5a34', .8, noise=.25, scale=12)
COPPER = lambda: mat('#c8743c', .35, .7)
BRASS = lambda: mat('#edb53c', .32, .5)


# ------------------------------------------------------------------ people and their things
def scholar(x, y, rot=0, z=.0, k=0, old=False, s=1., reads=True, hand=None):
    """A scholar sitting cross-legged, facing +X before he is turned by rot. k chooses skin and cloth. old: the teacher, with a grey beard and a white turban.
    hand: 'up' he raises a hand as he speaks, 'write' he bends over a board on the ground."""
    if not PEOPLE: return None
    j = M.turned((x, y, z), (0, 0, rot)); j.scale = (s, s, s); sk = mat(SKINS[k % 4], .7); dh = mat(COTTON[k % 5], .9); wr = mat(WRAPS[(k * 5 + 2) % 6] if not old else '#f4ecd8', .9)
    lean = .07 if hand == 'write' else .02
    ball(.19, dh, j, (.03, 0, .075), (1.0, 1.28, .42), seg=14)                                           # the crossed legs under the dhoti
    for e in (-1, 1): ball(.075, dh, j, (.13, e * .15, .07), (1.1, .9, .7), seg=10); ball(.035, sk, j, (.19, e * .05, .05), (1.4, .9, .6), seg=8)      # knees and feet
    loft([(.06, .115, .15), (.16, .105, .15), (.30, .10, .165), (.37, .07, .12)], sk, j, (lean * .5, 0, 0), seg=12, sub=3)       # the body
    tube([(-.02 + lean, .13, .12), (.04 + lean, .05, .26), (.03 + lean, -.10, .36), (-.06 + lean, -.13, .30), (-.08 + lean, -.04, .14)], .045, wr, j, 7)      # a cloth over one shoulder
    hx, hz = .03 + lean * 1.4, .475; rod((.02 + lean, 0, .36), (hx, 0, hz - .05), .042, sk, j, seg=8); ball(.085, sk, j, (hx, 0, hz), (1, .95, 1.05), seg=14)
    if old:
        ball(.092, mat('#f4ecd8', .9), j, (hx - .012, 0, hz + .04), (1.05, 1.08, .62), seg=14); ball(.05, mat('#f4ecd8', .9), j, (hx - .02, .03, hz + .095), (1, 1, .6), seg=10)      # a plain white turban
        ball(.06, mat('#d9d6cf', .9), j, (hx + .05, 0, hz - .065), (.8, .95, 1.1), seg=10)                # the grey beard
    else:
        ball(.088, mat('#1c1512', .8), j, (hx - .018, 0, hz + .022), (1.0, 1.0, .88), seg=14)             # black hair
        if k % 3 == 0: ball(.036, mat('#1c1512', .8), j, (hx - .05, 0, hz + .095), seg=8)                 # tied in a knot
        elif k % 3 == 1: ball(.09, mat(COTTON[(k + 2) % 5], .9), j, (hx - .014, 0, hz + .045), (1.04, 1.06, .55), seg=12)      # or under a small turban
    for e in (-1, 1):
        sh = Vector((.02 + lean, e * .16, .33))
        if hand == 'up' and e == -1: el = Vector((.16, e * .20, .30)); ha = Vector((.24, e * .15, .44))
        elif hand == 'write': el = Vector((.15, e * .17, .22)); ha = Vector((.27, e * .07, .10))
        else: el = Vector((.10, e * .19, .20)); ha = Vector((.20, e * .08, .17))
        rod(sh, el, .036, sk, j, r2=.032, seg=8); rod(el, ha, .032, sk, j, r2=.028, seg=8); ball(.034, sk, j, tuple(ha), seg=8)
    if reads and hand not in ('up', 'write'): box(.07, .20, .012, (.22, 0, .185), PALM(), j, rot=(0, -18, 0)); box(.004, .20, .013, (.22, 0, .187), INKW(), j, rot=(0, -18, 0))      # a palm leaf held in both hands
    return j


def leaves(x, y, z=.0, rot=0, n=5, w=.26, d=.07):
    """A palm-leaf book: long narrow leaves between two boards, a cord round it."""
    j = M.turned((x, y, z), (0, 0, rot)); box(w, d, .014, (0, 0, .007), POLE(), j)
    for k in range(n): box(w - .012, d - .008, .008, (rnd.uniform(-.006, .006), 0, .018 + k * .009), PALM(), j)
    box(w, d, .014, (0, 0, .024 + n * .009), mat('#8e2f24', .7), j); [box(.012, d + .006, .03 + n * .009, (e * w * .26, 0, .016 + n * .0045), mat('#e9d9b0', .9), j) for e in (-1, 1)]
    return .03 + n * .009


def bookstand(x, y, z=.0, rot=0, open_=True):
    """A low folding stand of two crossed boards, a book open on it."""
    j = M.turned((x, y, z), (0, 0, rot)); m = POLE()
    for e in (-1, 1): box(.30, .02, .24, (0, 0, .10), m, j, rot=(e * 38, 0, 0))
    if open_: box(.28, .09, .012, (0, -.075, .185), PALM(), j, rot=(-38, 0, 0)); box(.28, .09, .012, (0, .075, .185), PALM(), j, rot=(38, 0, 0)); [box(.22, .004, .013, (0, e * .075, .187), INKW(), j, rot=(e * 38, 0, 0)) for e in (-1, 1)]


def bookpile(x, y, z=.0, n=3, rot=0):
    h = z
    for k in range(n): h += leaves(x + rnd.uniform(-.02, .02), y + rnd.uniform(-.015, .015), h, rot + rnd.uniform(-14, 14), rnd.randint(3, 5)) + .002


def sandboard(x, y, z=.0, rot=0, w=.44, d=.34):
    """The board of fine sand on which sums and figures are drawn with a stick."""
    j = M.turned((x, y, z), (0, 0, rot)); box(w, d, .035, (0, 0, .018), POLE(), j); box(w - .05, d - .05, .012, (0, 0, .036), mat('#ead9ae', .95, noise=.2, scale=40), j); dk = mat('#9a8256', .95)
    tube([(-.13, -.08, .044), (.02, -.08, .044), (.02, .07, .044), (-.13, -.08, .044)], .007, dk, j, 4); tube(ringpts(.055, .055, .044, n=14, cx=.11, cy=.02), .007, dk, j, 4, True); rod((.20, -.15, .05), (.10, -.11, .045), .009, mat('#6d4526', .8), j, seg=5)


def herbs(x0, y0, x1, y1, z=.0, kerb=None, rows=3):
    """A bed of healing plants: low green tufts in rows, some in flower, a kerb round it."""
    cx, cy, X, Y = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) / 2, abs(y1 - y0) / 2; box(2 * X, 2 * Y, .05, (cx, cy, z + .025), mat('#6b4a2c', .95, noise=.3, scale=20))
    if kerb:
        for a, b, c, d in ((cx, cy - Y, 2 * X + .06, .05), (cx, cy + Y, 2 * X + .06, .05), (cx - X, cy, .05, 2 * Y), (cx + X, cy, .05, 2 * Y)): box(c, d, .075, (a, b, z + .037), kerb)
    greens = ['#4f7a2e', '#6d9942', '#3f6a2a', '#7fa64a', '#5b8a46']; n = max(2, int(X * 2 / .085))
    for r in range(rows):
        v = cy - Y + (r + .5) * 2 * Y / rows
        for k in range(n):
            u = cx - X + (k + .5) * 2 * X / n + rnd.uniform(-.012, .012); g = mat(greens[(r * 2 + k) % 5], .9, noise=.5, scale=40); hh = rnd.uniform(.05, .09) * (1.6 if r == rows - 1 else 1)
            for e in range(3): a = e * 2.1 + k; rod((u, v, z + .04), (u + .03 * math.cos(a), v + .03 * math.sin(a), z + .05 + hh), .016, g, r2=.004, seg=5)
            if (k + r) % 3 == 0: ball(.014, mat(['#f2c230', '#f4efe2', '#e8433a'][(k + r) % 3], .8), None, (u + .005, v - .005, z + .055 + hh), seg=6)


def mortar(x, y, z=.0, s=1.):
    """The healer's stone mortar with its pestle, and two small pots of salve."""
    st = mat('#8d8478', .9, noise=.2, scale=20); loft([(0, .06 * s, .06 * s), (.05 * s, .085 * s, .085 * s), (.11 * s, .09 * s, .09 * s)], st, None, (x, y, z), seg=12, sub=2); rod((x + .01, y, z + .06 * s), (x + .08 * s, y - .03 * s, z + .22 * s), .018 * s, st, seg=6)
    D.pot(x + .17 * s, y + .06 * s, .32 * s, '#8f4526', z); D.pot(x + .10 * s, y + .20 * s, .28 * s, '#a8502c', z)


def butt(x, y, rot=0, r=.30, h=.50):
    """The archery butt of coiled straw with two arrows in it, and a rack of bows beside it."""
    M.target(x, y, r, h, rot, ((.1, .05, -.10, .06), (-.35, .25, -.12, .02)))


def bowrack(x, y, rot=0, n=3, L=.98, z=.0):
    J = M.turned((x, y, z), (0, 0, rot))
    for q in (-1, 1): rod((q * .30, 0, 0), (q * .30, 0, .76), .036, M.wood(2), J, r2=.03, seg=8); rod((q * .30, .22, 0), (q * .30, .02, .5), .02, M.wood(), J)
    for zz in (.22, .68): rod((-.34, -.03, zz), (.34, -.03, zz), .026, M.wood(1), J)
    for k in range(n): M.bow(-.20 + k * .40 / max(1, n - 1), .08, L, J, -.08)


def gnomon(x, y, z=.0, r=.30, h=.62, m=None, dial=None):
    """The staff whose shadow tells the hour and the season: an upright pin on a round dial stone with the hours cut in."""
    st = m or mat('#b9ae9c', .85, noise=.15, scale=18); loft([(0, r + .03, r + .03), (.05, r, r), (.07, r - .01, r - .01)], dial or st, None, (x, y, z), seg=28, sub=2)
    for k in range(12): a = math.pi * 2 * k / 12; rod((x + r * .62 * math.cos(a), y + r * .62 * math.sin(a), z + .072), (x + r * .90 * math.cos(a), y + r * .90 * math.sin(a), z + .072), .008, mat('#4a3a2c', .9), seg=4)
    tube(ringpts(r * .58, r * .58, z + .072, n=24, cx=x, cy=y), .007, mat('#4a3a2c', .9), None, 4, True); rod((x, y, z + .06), (x, y, z + h), .020, BRASS(), r2=.008, seg=8); ball(.026, BRASS(), None, (x, y, z + .075), (1, 1, .6), seg=8)


def waterclock(x, y, z=.0, s=1.):
    """The water clock: a wide basin of water on a low stand, a small copper bowl with a hole floating in it, and beside it the gong that is struck when the bowl sinks."""
    c = COPPER(); loft([(0, .10 * s, .10 * s), (.03 * s, .07 * s, .07 * s), (.10 * s, .17 * s, .17 * s), (.16 * s, .20 * s, .20 * s)], c, None, (x, y, z), seg=20, sub=2)
    ball(.185 * s, mat('#4f9fc4', .15, 0, .1, 6), None, (x, y, z + .15 * s), (1, 1, .04), seg=20); ball(.07 * s, BRASS(), None, (x + .03 * s, y - .02 * s, z + .155 * s), (1, 1, .5), seg=12); ball(.055 * s, mat('#3a2a1c', .9), None, (x + .03 * s, y - .02 * s, z + .178 * s), (1, 1, .12), seg=10)
    gx, gy = x - .30 * s, y + .12 * s; [rod((gx + e * .13 * s, gy, z), (gx + e * .13 * s, gy, z + .50 * s), .018 * s, POLE(), seg=6) for e in (-1, 1)]; rod((gx - .16 * s, gy, z + .50 * s), (gx + .16 * s, gy, z + .50 * s), .018 * s, POLE(), seg=6)
    ball(.095 * s, BRASS(), None, (gx, gy, z + .32 * s), (1, .12, 1), seg=16); rod((gx, gy, z + .41 * s), (gx, gy, z + .50 * s), .006, mat('#d8b878', .9), seg=4)


def globe(x, y, z=.0, r=.15):
    """A ring sphere to show the paths of sun and stars: three brass rings on a stand."""
    b = BRASS(); rod((x, y, z), (x, y, z + .20), .022, POLE(), seg=6); box(.16, .16, .03, (x, y, z + .015), POLE()); c = (x, y, z + .20 + r)
    for rot in ((0, 0, 0), (90, 0, 0), (66, 0, 40)): J = M.turned(c, rot); tube(ringpts(r, r, 0, n=22), .012, b, J, 5, True)
    ball(r * .28, mat('#5b7fae', .5), None, c, seg=10)


def shade_tree(x, y, h=2.6, r=.95, seed=3, z=.0):
    """A broad old shade tree of the village, a neem: a trunk that forks, and a wide crown made of many small tufts of leaf, lighter above and darker below."""
    import random; rs = random.Random(seed); bark = mat('#6a4a34', .95, noise=.5, scale=24, bump=.8); forks = []; zc = z + h * .74
    tube([(x, y, z), (x + .02, y - .01, z + h * .22), (x - .02, y + .02, z + h * .44)], [.14, .11, .10], bark, None, 9); loft([(0, .24, .22), (.10, .14, .14)], bark, None, (x, y, z), seg=12, sub=2)
    for k in range(6):
        a = k * 2 * math.pi / 6 + rs.uniform(-.3, .3); L = r * rs.uniform(.45, .7); top = (x + L * math.cos(a), y + L * math.sin(a), zc + rs.uniform(-.12, .05))
        tube([(x - .02, y + .02, z + h * .42), (x + L * .45 * math.cos(a), y + L * .45 * math.sin(a), z + h * .58), top], [.08, .055, .03], bark, None, 7); forks.append(top)
    hi, lo = ['#5f8f3a', '#6d9c44', '#55853a', '#78a64e', '#84ad56'], ['#35591f', '#3f6626', '#2f5220', '#466f2a']; lobes = [(x, y, zc + .05, r * .62)]
    for k in range(13): a = rs.uniform(0, 2 * math.pi); q = r * rs.uniform(.35, .72); lobes.append((x + q * math.cos(a), y + q * math.sin(a), zc + rs.uniform(-.08, .30) * (1.3 - q / r), r * rs.uniform(.30, .42)))
    for lx, ly, lz, lr in lobes: ball(lr * .86, mat(lo[2], .95, noise=.4, scale=30), None, (lx, ly, lz), (1, 1, .72), seg=12)      # the dark inside
    for k in range(2600):
        lx, ly, lz, lr = lobes[k % len(lobes)]; a = rs.uniform(0, 2 * math.pi); el = math.asin(rs.uniform(-.55, 1)); t = (math.sin(el) + .55) / 1.55
        cols = hi if rs.random() < .12 + .8 * t else lo
        ball(rs.uniform(.05, .085), mat(cols[k % len(cols)], .9), None, (lx + lr * math.cos(el) * math.cos(a), ly + lr * math.cos(el) * math.sin(a), lz + lr * .72 * math.sin(el)), (1, rs.uniform(.4, .6), .16), (rs.uniform(-40, 40), rs.uniform(-40, 40), rs.uniform(0, 360)), seg=6)      # a leaf, not a berry


TREE = (-.78, .66, 2.65, .86, 15, .14)      # where the tree of the Gram Age stands, and its measures


def game_tree(x, y, h=3.0, wide=1.05, n=18, r0=.15):
    """The shade tree of the school, grown exactly as the neem trees of the map are (trees.py: a skeleton of trunk, limbs and twigs, covered with leaves), a little lower so that the hall is seen. It lives; nobody fells it."""
    import bpy, kit as K_
    keep = (K_.sprite, pa.team_of); import trees as TR; K_.sprite, pa.team_of = keep      # trees.py changes both for its own pictures
    state = rnd.getstate(); rnd.seed(31)      # always the same tree: on the building site, beside the finished hall and beside its ruin
    before = set(bpy.data.objects); m = TR.bark('#5d5146', .6); lb = TR.masses(n, h * .46, h * .96, wide, .33, TR.egg, flat=.80, vary=.32, gap=1.05, fill=.25)
    TR.branching(TR.bole(h, (0, 0), .06, .5), lb, r0, m, dict(greens=['#5d8a3a', '#6d9a44', '#4d7a34', '#80a84e'], L=.074, wide=.30, blades=10, n=2, pin=True, droop=.45, cover=.62, spread=.09, warm='#aab85a', cool='#24502c', dry=.012, young=.012, youngc='#b87a50', shadow=.36),
                 flare=(.5, .15, 6, 2), more=TR.forks(4, h * .32, wide * .6, h * .30), first=h * .32, step=.11, kill=.19, rough=.16, lift=.14)
    for o in set(bpy.data.objects) - before:
        o['lives'] = 1      # ruin.py leaves it standing when the house falls
        if o.parent is None: o.location.x += x; o.location.y += y
    rnd.setstate(state)


def takhti(x, y, z=.0, rot=0):
    """A pupil's writing board: a small wooden tablet with a handle, whitened, the letters in ink."""
    j = M.turned((x, y, z), (0, 0, rot)); box(.15, .11, .016, (0, 0, .012), POLE(), j); box(.13, .09, .006, (0, 0, .022), mat('#efe6cf', .9), j); box(.035, .035, .016, (-.09, 0, .012), POLE(), j)
    for k in range(3): box(.09, .008, .004, (.005, -.025 + .025 * k, .026), INKW(), j)


def circle_of(cx, cy, r, n, a0, a1, z=.0, k0=0, s=1., boards=False, **kw):
    """Pupils in a part of a circle round (cx, cy), all facing its middle."""
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i / max(1, n - 1))); scholar(cx + r * math.cos(a), cy + r * math.sin(a), math.degrees(a) + 180 + rnd.uniform(-10, 10), z, k0 + i, s=s, reads=i % 2 == 0, **kw)
        if boards and PEOPLE and i % 2: takhti(cx + (r - .21) * math.cos(a + .28), cy + (r - .21) * math.sin(a + .28), z, math.degrees(a) + 20)


# ------------------------------------------------------------------ I: the teacher's house in the village
def vidya():
    """Gram Age: an open thatched hall on a mud floor, and beside it a court in the shade of an old tree, where the teacher sits on the round mud seat among his pupils."""
    M.earth(1.5, 1.5, '#b88650')
    # the hall at the back on the right: open to the court, a mud wall behind, books and jars on a mud bench
    cx, cy, X, Y, Zw = .56, .94, .82, .42, 1.16
    loft([(0, X + .09, Y + .11), (.13, X + .03, Y + .05), (.16, X + .01, Y + .03)], mat('#b98a58', .95, noise=.2, scale=6, bump=.5), None, (cx, cy, 0), sq=8, seg=32, sub=2)
    [M.pillar(cx + a * X, cy + b * Y, .16, Zw, .046, 'x') for a in (-1, 0, 1) for b in (-1, 1)]
    [rod((cx - X - .16, cy + b * Y, Zw), (cx + X + .16, cy + b * Y, Zw), .040, M.wood(2)) for b in (-1, 1)]; [rod((cx + a * X, cy - Y - .1, Zw + .03), (cx + a * X, cy + Y + .1, Zw + .03), .034, M.wood()) for a in (-1, 0, 1)]
    box(2 * X - .08, .07, Zw - .22, (cx, cy + Y - .02, .16 + (Zw - .22) / 2), M.mud()); M.wall((cx - X + .04, cy + Y - .06), (cx + X - .04, cy + Y - .06), .16, Zw - .06, .2, 3)
    at = M.hip(cx, cy, X + .26, Y + .30, Zw + .05, .56, .03, Zw + .74, bulge=.07, droop=.10); M.straw(at, 6, seed=5); M.straw(lambda q, t: at(.82 + .18 * q, t), 1, .08, seed=8, eave=False, fresh=.25); M.batten(at, .34); M.batten(at, .82, .11)
    M.crest([Vector((cx + .62 * (k / 7 - 1), cy, Zw + .78 + .05 * (1 - (k / 7 - 1) ** 2))) for k in range(15)], .055, 7)
    box(1.0, .20, .24, (cx - .16, cy + .20, .28), mat('#a87848', .95, noise=.2, scale=6)); bookpile(cx - .50, cy + .20, .40, 3, 4); bookpile(cx - .16, cy + .20, .40, 2, -6); [D.pot(cx + .10 + .15 * k, cy + .20, .40 + .1 * (k % 2), ['#8f4526', '#a8502c'][k], .40) for k in range(2)]
    [H.cloth(cx + a * .5 * X, cy - Y - .05, Zw - .02, .30, .40, tail=.08) for a in (-1, 1)]
    D.mat_on_ground(cx + .30, cy - .12, .56, .42); scholar(cx + .42, cy - .08, 200, .19, 3, s=.70, hand='write'); sandboard(cx + .14, cy - .16, .17, 24, .32, .24)
    # the tree at the back on the left and the round seat under it
    tx, ty = TREE[:2]; game_tree(*TREE)
    loft([(0, .52, .52), (.14, .48, .48), (.17, .46, .46)], mat('#c39a66', .95, noise=.2, scale=6, bump=.5), None, (tx, ty, 0), seg=32, sub=2)
    sx, sy = tx + .26, ty - .26; scholar(sx, sy, -45, .17, 0, old=True, s=.74, hand='up'); bookstand(sx + .24, sy - .24, .0, 45)
    D.mat_on_ground(-.10, -.38, 1.0, .72, 45); circle_of(sx, sy, 1.02, 5, -100, 10, .03, 1, s=.70, boards=True)
    # the butt and the bows, the healing plants, a banner
    butt(1.20, .22, 0, .21, .36); M.bow(0, 0, .86, M.turned((1.32, -.16, 0), (0, -14, 90))); M.bow(0, 0, .86, M.turned((1.36, -.04, 0), (0, -14, 90)))
    herbs(-1.36, -1.38, -.56, -1.04, .0, None, 3); mortar(-.34, -1.26, .0, .8); M.basket(-1.22, -.84, 0, .12, .14, '#7fa64a', .5)
    M.fence((-1.42, -.10), (-1.42, -.80), gap=.36); M.banner(-1.36, -.94, 1.70, .40, .72, foot=False); M.banner(1.42, 1.38, 2.45, .40, .72, foot=False)
    BZ.shade([(cx + .16, cy - Y - .30, Zw - .06), (cx + X + .02, cy - Y - .30, Zw - .06)], [(cx + .16, cy - Y - .64, Zw - .20), (cx + X + .02, cy - Y - .64, Zw - .20)], 4, poles=(True, False)); M.wisps([(1.0, -.9), (.2, -1.1), (.7, -.2)])


# ------------------------------------------------------------------ II: the brick court of the city
def dais(S_or_B, x, y, X, Y, h, m):
    box(2 * X, 2 * Y, h, (x, y, h / 2 + .02), m); box(2 * X + .06, 2 * Y + .06, .03, (x, y, h + .02), m)


def vidya_a2():
    """Nagar Age: a court of fired brick with a pillared veranda under one tiled roof on two sides and a teacher's upper room on the corner; in the paved court the teacher on a brick seat, the pupils round him."""
    T2.TILE, T2.OLD, T2.mat = [lin(c) for c in ('#b26643', '#a65c3a', '#bd764f', '#9a5233')], [lin(c) for c in ('#7f5242', '#70503f', '#8b6150', '#665044')], mat      # age3 changes them when it is loaded
    B = T2.yard(1.45, 1.45); T2.pave(B, -1.43, 1.43, -1.43, .52); lacq, F, G = T2.LACQ(), .12, 1.10
    # back veranda: a brick block, open to the court between its pillars, books on shelves inside
    box(2.80, .86, F - .02, (0, .98, F / 2), T2.STONED()); T2.brick_wall(B, .02, 1.14, 1.34, .26, F, G); box(2.6, .05, .86, (.0, .87, F + .45), T2.DARK()); px = (-.60, .05, .70, 1.33)
    for u in px: T2.column(u, .60, F, G - .04, .048)
    box(2.02, .10, .09, (.37, .60, G - .02), lacq); [box(.05, .28, .86, (u, .74, F + .43), T2.WHITEW()) for u in px]
    BZ.lean(-.66, 1.46, .40, G - .02, 1.10, G + .42); T2.brick_wall(B, .40, 1.26, 1.00, .14, G, G + .34); BZ.lean(-.66, 1.46, 1.46, G + .10, 1.10, G + .42, courses=1)
    for u in (-.27, .38, 1.02):      # shelves with palm-leaf books
        box(.50, .06, .70, (u, .84, F + .37), T2.WOOD2()); [box(.50, .16, .025, (u, .78, F + .16 + .24 * k), T2.WOOD2()) for k in range(3)]
        for k in range(3): bookpile(u - .12, .78, F + .175 + .24 * k, 2, 0); bookpile(u + .13, .78, F + .175 + .24 * k, 1 + (k % 2), 0)
    scholar(.06, .70, -90, F + .02, 4, s=.70); scholar(.72, .70, -90, F + .02, 2, s=.70, hand='write'); sandboard(.72, .50, F + .02, 0, .30, .22)
    # left veranda, a row of pupils' rooms behind it
    box(.70, 1.36, F - .02, (-1.06, -.06, F / 2), T2.STONED()); T2.brick_wall(B, -1.22, -.08, .18, .66, F, G); box(.05, 1.2, .86, (-1.03, -.08, F + .45), T2.DARK())
    for v in (-.70, -.08, .56): T2.column(-.76, v, F, G - .04, .048)
    box(.10, 1.40, .09, (-.76, -.08, G - .02), lacq); [box(.28, .05, .86, (-.90, v, F + .43), T2.WHITEW()) for v in (-.70, -.08)]
    BZ.lean(-.80, .62, -.56, G - .02, -1.24, G + .42, 'E'); BZ.lean(-.80, .62, -1.46, G + .16, -1.24, G + .42, 'E', 1)
    V = [(-1.44, -.755, G - .1), (-.60, -.755, G - .1), (-.60, -.755, G), (-1.24, -.755, G + .40), (-1.44, -.755, G + .14)]; mesh(V, [(0, 1, 2, 3, 4)], T2.WHITEW(), smooth=False); T2.window(-1.20, -.74, .72, 'S', .22, .30)
    mortar(-.88, -.40, F + .02, .8); [D.pot(-.90, .12 + .17 * k, .36, ['#8f4526', '#a8502c', '#7d3d22'][k], F + .02) for k in range(3)]
    # the teacher's upper room on the corner
    ux, uy, a, b, zu, U = -1.00, 1.02, .40, .40, G - .02, 1.06; T2.brick_wall(B, ux, uy, a, b, F, zu); box(2 * a + .16, 2 * b + .16, .08, (ux, uy, zu + .40), T2.WOOD2()); box(2 * a - .04, 2 * b - .04, U, (ux, uy, zu + .4 + U / 2 - .4), T2.WHITEW()); zz = zu + .44; box(2 * a - .02, 2 * b - .02, .12, (ux, uy, zz + .06), T2.OCHRE())
    [T2.window(ux + u, uy - b + .02, zz + .36, 'S', .20, .30) for u in (-.17, .17)]; T2.window(ux + a - .02, uy, zz + .36, 'E', .24, .30); T2.balcony(ux - a - .06, uy - b - .06, ux + a + .06, uy - b - .06, zz - .02, .20); T2.balcony(ux + a + .06, uy - b - .06, ux + a + .06, uy + b, zz - .02, .20)
    T2.vault((ux, uy, zu + U - .02), -90, -.52, .60, .56, .50, 4, pots=2, ps=.055); H.cloth(ux, uy - b - .10, zz + .10, .30, .44, tail=.10)
    # the court: the teacher's brick seat under a cloth, the pupils in a half circle on mats
    tx, ty = .26, -.02; dais(B, tx, ty, .28, .28, .16, T2.STONED()); scholar(tx, ty, -45, .21, 0, old=True, s=.74, hand='up'); bookstand(tx + .26, ty - .26, .04, 45)
    D.mat_on_ground(.74, -.58, 1.10, .62, 45); circle_of(tx, ty, .86, 5, -98, 8, .04, 1, s=.70, boards=True)
    butt(-.42, -.30, 0, .21, .36); M.bow(0, 0, .86, M.turned((-.60, .30, .03), (0, -12, 0)))
    herbs(-.50, -1.36, .34, -1.08, .03, T2.STONED(), 3); leaves(-.74, -1.16, .04, 30)
    D.pot(1.33, -1.28, .75, '#a8502c'); D.pot(-1.30, -1.30, .7, '#8f4526'); M.banner(-.98, -1.34, 1.75, .40, .74); M.banner(1.42, 1.40, 2.55, .40, .74)
    BZ.shade([(.84, .42, G - .12), (1.36, .42, G - .12)], [(.84, .14, G - .24), (1.36, .14, G - .24)], 4, poles=(False, False)); B.done()


# ------------------------------------------------------------------ III: the stone hall with the platform of the star-watchers
def vidya_a3():
    """Kila Age: pillared halls of stone on a moulded plinth, two storeys behind and one at the side, and in the court a raised platform with the gnomon and the water clock of those who reckon the hours and the seasons."""
    S = T3.yard(1.45, 1.45); T3.flat(S, -1.43, 1.43, -1.43, .5, .04, T3.GRAN, .30); F = .26; G = 1.14; U = .74
    # back hall
    T3.plinth(S, 0, .96, 1.36, .44, .02, F, T3.GRAN); S.wall(0, 1.26, 1.34, .14, F, G + .1 + U, T3.SAND); box(2.6, .03, .84, (0, 1.105, F + .43), T3.DARK()); px = (-.62, .02, .66, 1.29)
    for u in (-1.29, *px): T3.column(S, u, .60, F, G - .04, .052, 'x')
    T3.column(S, 1.29, .96, F, G - .04, .052, 'y'); BZ.lintels(S, -1.29, .60, 1.29, .60, G); BZ.lintels(S, 1.29, .60, 1.29, 1.2, G); T = T3.eave(S, 0, .96, 1.36, .44, G + .04, .17, .11, kud=.36, r=.040); T3.flat(S, -1.36, 1.36, .52, 1.4, T, T3.SLAB, .28)
    z = T + .02
    for u in (-1.24, -.62, 0, .62, 1.24): T3.column(S, u, .66, z, z + U, .042, 'x')
    T3.column(S, 1.24, 1.0, z, z + U, .042, 'y'); BZ.lintels(S, -1.24, .66, 1.24, .66, z + U + .04, .10, .08); BZ.lintels(S, 1.24, .66, 1.24, 1.2, z + U + .04, .10, .08); box(2.3, .03, U - .1, (0, 1.11, z + U / 2), T3.DARK())
    for a, b in ((-1.20, -.66), (.66, 1.20)): T3.seat(S, a, .62, b, .62, z, .20)
    t = T3.eave(S, 0, .98, 1.30, .38, z + U + .08, .15, .10, kud=.36, r=.036); T3.flat(S, -1.30, 1.30, .60, 1.36, t, T3.SLAB, .28); T3.merlons(S, (-1.26, .64), (1.26, .64), t + .01, w=.17, h=.17, t=.07); T3.merlons(S, (1.26, .64), (1.26, 1.34), t + .01, w=.17, h=.17, t=.07); T3.pavilion(S, 0, .98, t, .19, .36, .34, T3.SAND)
    [T3.curtain(u, .62, z + U - .02, .34, .46) for u in (-.31, .31)]
    # books on stone shelves between the pillars, a reader and a writer on the plinth
    b = F + .24
    for u in (-.30, .97): S.add(u, .86, F + .30, .50, .14, .60, T3.SAND); [S.add(u, .80, F + .12 + .22 * k, .54, .20, .03, T3.PALE) for k in range(3)]; [bookpile(u - .13 + .26 * e, .79, F + .135 + .22 * k, 1 + ((k + e) % 2), 0) for k in range(3) for e in range(2)]
    scholar(.34, .74, -90, F, 4, s=.70); scholar(-.90, .74, -80, F, 2, s=.70, hand='write'); sandboard(-.90, .56, F, 0, .28, .20)
    # side hall, one storey: the healers' side
    T3.plinth(S, -1.06, -.32, .30, .82, .02, F, T3.GRAN); S.wall(-1.28, -.30, .08, .78, F, G, T3.SAND, faces='SE'); box(.03, 1.40, .84, (-1.19, -.30, F + .43), T3.DARK())
    for v in (-1.06, -.50, .06): T3.column(S, -.84, v, F, G - .04, .050, 'y')
    BZ.lintels(S, -.84, -1.06, -.84, .5, G); BZ.lintels(S, -1.28, -1.06, -.84, -1.06, G); q = T3.eave(S, -1.06, -.30, .30, .82, G + .04, .15, .11, kud=.36, r=.038); T3.flat(S, -1.36, -.76, -1.12, .52, q, T3.SLAB, .28); T3.merlons(S, (-1.34, -1.08), (-.80, -1.08), q + .01, w=.17, h=.17, t=.07); T3.merlons(S, (-.80, -1.08), (-.80, .42), q + .01, w=.17, h=.17, t=.07)
    mortar(-.98, -.84, F, .8); [D.pot(-1.0, -.30 + .17 * k, .36, ['#8f4526', '#a8502c', '#7d3d22'][k], F) for k in range(3)]; scholar(-.96, .22, 0, F, 5, s=.70)
    # the platform of the star-watchers: gnomon and water clock
    hx, hy = -.22, -1.04; T3.plinth(S, hx, hy, .46, .30, .03, .13, T3.GRAN, teeth=False); gnomon(hx - .16, hy - .02, .17, .24, .36); waterclock(hx + .28, hy + .06, .17, .56)
    # the teacher on a stone seat in the court, the pupils before him
    tx, ty = .28, -.02; T3.plinth(S, tx, ty, .26, .26, .03, .16, T3.SAND, teeth=False); scholar(tx, ty, -45, .19, 0, old=True, s=.74, hand='up'); bookstand(tx + .24, ty - .24, .05, 45)
    circle_of(tx, ty, .82, 5, -98, 8, .06, 1, s=.70)
    butt(-.42, -.28, 0, .21, .36); M.bow(0, 0, .86, M.turned((-.60, .32, .05), (0, -12, 0)))
    herbs(.46, -1.38, 1.30, -1.14, .04, mat('#a59c90', .9), 2)
    D.pot(-.98, -1.32, .7, '#a8502c'); M.banner(-1.33, -1.34, 1.78, .40, .74); S.done()


# ------------------------------------------------------------------ IV: the college of the court, with its book house
def vidya_a4():
    """Shahi Age: a college of red sandstone and white marble: arcades round two sides of a court, and in the middle of the back the high hall of the book house with a curved roof and kiosks; in the court a marble dial, a ring sphere, a small basin, and the teacher on a marble seat under a canopy."""
    RED, MARB, ROSE = T4.RED, T4.MARB, T4.ROSE; S = T4.yard(1.45, 1.45); T3.flat(S, -1.43, 1.43, -1.43, .5, .04, ROSE, .28); F, G = .24, 1.18
    # arcade at the back
    T4.mplinth(S, 0, .96, 1.36, .44, .02, F, niche=0); S.wall(0, 1.24, 1.34, .16, F, G, RED); box(2.6, .03, .84, (0, 1.065, F + .43), T4.DARK())
    T4.arcade(S, (-1.32, .60), (-.44, .60), 2, F, G, RED, MARB, .044, .10, 5, spring=.58); T4.arcade(S, (.44, .60), (1.32, .60), 2, F, G, RED, MARB, .044, .10, 5, spring=.58); T4.arcade(S, (1.32, .60), (1.32, 1.08), 1, F, G, RED, MARB, .040, .10, 5, (False, True), spring=.58)
    t = T4.chhajja(S, 0, .96, 1.36, .44, G + .08, .17, .08, br=.26, bh=.18); S.course(0, .96, 1.36, .44, [(0, G), (0, G + .08)], RED, .3); T3.flat(S, -1.36, 1.36, .52, 1.4, t, ROSE, .26)
    T4.merlons(S, (-1.30, .56), (-.46, .56), t + .01, w=.15, h=.18, t=.07); T4.merlons(S, (.46, .56), (.96, .56), t + .01, w=.15, h=.18, t=.07); T4.merlons(S, (1.32, .96), (1.32, 1.36), t + .01, w=.15, h=.18, t=.07); T4.chhatri(S, 1.13, .76, t + .01, .18, .46, .28)
    # the book house in the middle: two storeys, a great arch below, a window of pierced stone above, a curved roof between two small kiosks
    gx, gy, gt = .42, .50, G + .86; S.wall(0, gy + .44, gx, .44, F, gt, RED); g = T4.P4('S', 0, gy); T4.arch(S, g, 0, F, .50, 1.00, .70, 1.22, .08, 'dark', RED, MARB, 7)
    T4.jali(S, g, 0, F + 1.40, .44, .34); [T4.panel(S, g, u, F + 1.40, .12, .34, o=.005, fill=RED) for u in (-.31, .31)]; T4.panel(S, T4.P4('E', gx, gy + .30), 0, gt - .40, .20, .44, fill=RED)
    q = T4.chhajja(S, 0, gy + .44, gx, .44, gt + .04, .14, .06, br=.24, bh=.14); S.add(0, gy + .44, q - .03, 2 * gx, .88, .08, MARB); T4.bangla(S, 0, gy + .44, q, gx + .06, .48, .36, 'x', MARB, .26, 3, .055, RED, .15)
    T4.steps(S, T4.P4('S', 0, .52), 0, .0, .60, F, 3, .075, cheek=0); [T3.curtain(e * .15, gy - .03, F + .92, .18, .60) for e in (-1, 1)]
    # books on marble shelves under the arches, readers on the plinth
    b = F + .235
    for u in (-.86, .88): S.add(u, .92, F + .32, .40, .12, .64, RED); [S.add(u, .86, F + .12 + .22 * k, .44, .20, .03, MARB) for k in range(3)]; [bookpile(u - .10 + .21 * e, .85, F + .135 + .22 * k, 1 + ((k + e) % 2), 0) for k in range(3) for e in range(2)]
    scholar(-.52, .76, -90, F, 4, s=.70); scholar(.60, .76, -90, F, 2, s=.70, hand='write'); sandboard(.60, .58, F, 0, .26, .18)
    # arcade at the side: the healers
    T4.mplinth(S, -1.06, -.32, .30, .82, .02, F, niche=0); S.wall(-1.27, -.30, .09, .80, F, G, RED); box(.03, 1.40, .84, (-1.165, -.30, F + .43), T4.DARK()); T4.arcade(S, (-.82, -1.08), (-.82, .50), 3, F, G, RED, MARB, .042, .10, 5, spring=.58); T4.arcade(S, (-1.22, -1.08), (-.82, -1.08), 1, F, G, RED, MARB, .038, .10, 5, (True, False), spring=.58)
    k = T4.chhajja(S, -1.06, -.30, .30, .82, G + .08, .16, .08, br=.26, bh=.18); S.course(-1.06, -.30, .30, .82, [(0, G), (0, G + .08)], RED, .3); T3.flat(S, -1.36, -.76, -1.12, .52, k, ROSE, .26); T4.merlons(S, (-.80, -.70), (-.80, .40), k + .01, w=.15, h=.18, t=.07); T4.chhatri(S, -1.05, -.88, k + .01, .20, .46, .30)
    mortar(-.98, -.84, F, .8); [D.pot(-1.0, -.34 + .17 * u, .36, ['#2f8a90', '#a8502c', '#7d3d22'][u], F) for u in range(3)]; scholar(-.96, .20, 0, F, 5, s=.70)
    # the court: the dial, the ring sphere, the water clock, a small basin; the teacher on a marble seat under a canopy
    hx, hy = -.22, -1.04; S.add(hx, hy, .10, .96, .62, .12, MARB); S.add(hx, hy, .165, 1.0, .66, .02, RED); gnomon(hx - .20, hy - .02, .17, .24, .36, mat('#e6dfd3', .6, noise=.06, scale=12)); globe(hx + .14, hy + .14, .17, .13); waterclock(hx + .34, hy - .14, .17, .46)
    T4.basin(S, 1.08, -1.10, .20, 0, .045, .12, .24, seg=8)
    tx, ty = .28, -.02; S.add(tx, ty, .13, .56, .56, .16, MARB); S.add(tx, ty, .225, .62, .62, .03, RED); scholar(tx, ty, -45, .24, 0, old=True, s=.74, hand='up'); bookstand(tx + .26, ty - .26, .05, 45)
    BZ.rug(.86, -.10, .44, .50, 0, '#2a6a74'); BZ.rug(.36, -.66, .50, .40, 0, '#2a6a74'); circle_of(tx, ty, .82, 5, -98, 8, .06, 1, s=.70)
    butt(-.42, -.28, 0, .21, .36); M.bow(0, 0, .86, M.turned((-.60, .32, .05), (0, -12, 0))); herbs(.30, -1.38, .82, -1.20, .04, mat('#e6dfd3', .6), 2)
    T4.hanging(1.42, .84, G - .10, .18, .46, 'E'); M.banner(-1.33, -1.34, 1.78, .40, .74); S.done()


THINGS = {'vidya': dict(fn=vidya, size=3, up=270, side=140, colours=104), 'vidya_a2': dict(fn=vidya_a2, size=3, up=230, side=140, colours=104), 'vidya_a3': dict(fn=vidya_a3, size=3, up=240, side=150, colours=104), 'vidya_a4': dict(fn=vidya_a4, size=3, up=270, side=150, colours=112)}
if __name__ == '__main__':
    run(THINGS); T4.calm(os.path.join(OUT, WHAT + ('_fall.png' if os.environ.get('FALL') else '.png')))
