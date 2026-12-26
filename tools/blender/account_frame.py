"""The account of a battle: a carved sandstone frame, an opened palm-leaf book on red cotton, and loose pieces for the page after the last fight.

    K=3 python3 tools/blender/account_frame.py <outdir> frame_victory,frame_defeat,book     pieces, see PARTS at the end
    K=3 python3 tools/blender/account_frame.py <outdir> look:frame                          the carving without Blender, to judge the drawing

In the manner of the railings and gateways of Bharhut and Sanchi (2nd to 1st century BCE), of our own invention: lotus rounds and half rounds, a creeper with
geese, elephants, two armies that march toward each other. The people and beasts are those of frieze.py, here with their full roundness. No god, no sign of worship,
no wheel, no tower of worship, no tree in a railing. All lengths are px of a page of 1920 x 1080; K samples to a px.
"""
import frieze as F
from frieze import *

W_, H_, SIDE, TOP, FOOT = 1920, 1080, 150, 130, 90
FLAT = np.array([[1, 0, 0], [0, 1, 0.]])


def board(w, h): c = Cut(w, h); c.A = FLAT.copy(); return c
def swell(c, v, r):
    """Gives a figure its roundness as a whole, over the roundness of its parts."""
    d = nd.distance_transform_edt(np.pad(c.M, 1))[1:-1, 1:-1] / K; t = np.clip(d / r, 0, 1); c.H = np.where(c.M, c.H + v * np.sqrt(1 - (1 - t) ** 2), c.H).astype(np.float32); return c
def place(wall, name, x, y, k=1., z=0., flip=False, back=False, vol=5., gap=1.8, **kw):
    f, w, h, ox, oy, k0 = F.FIG[name]; c = Cut(math.ceil(w * k) + 4, math.ceil(h * k) + 4, (w - ox) * k + 2 if flip else ox * k + 2, oy * k + 2, k0 * k, flip); c.line = .8; f(c, **kw); swell(c, vol, 9 * k)
    if back: c.H = np.where(c.M, c.H * .55 - 3, c.H)
    put(wall, c, x, y, z, gap, 5.)


def guard(c, seed=0):
    """The swordsman of the friezes with a shield of our own: a lotus with six petals."""
    F.swordsman(c, seed); c.z = 12; S = c.disc(-3, 50, 16.8, 16.8, COL, 4, 6, ink=1.2); q = lambda r: [(-3 + r * cos(t), 50 + r * sin(t)) for t in np.linspace(0, 2 * pi, 20, endpoint=False)]; c.rib(q(15) + q(15)[:1], 1.8, PALE, S, 1.3, .5); c.flower(-3, 50, 11.5, 6, PALE, COL, S, .6, 1., 90); c.z = 0
F.FIG['swords'] = (guard, *F.FIG['swords'][1:])


# ------------------------------------------------------------------ plants and birds
def petal(c, x, y, a, r0, r1, w, col=PALE, h=3., rim=True, fold=True):
    """One petal of a lotus seen from above: a pointed tongue with a raised rim and a fold down the middle. a in radians."""
    q = lambda r, v: (x + r * cos(a) - v * sin(a), y + r * sin(a) + v * cos(a)); L = r1 - r0
    o = c.poly([q(r0, -w * .30), q(r0 + L * .45, -w * .52), q(r0 + L * .78, -w * .40), q(r1, 0) + (1,), q(r0 + L * .78, w * .40), q(r0 + L * .45, w * .52), q(r0, w * .30)], col, h, w * .42, ink=.9)
    if rim and w > 7: c.cut([q(r0 + L * .1, -w * .22), q(r0 + L * .5, -w * .32), q(r0 + L * .84, 0), q(r0 + L * .5, w * .32), q(r0 + L * .1, w * .22)], .8, o, SHADE, 1.1)
    if fold: c.cut([q(r0 + L * .1, 0), q(r0 + L * .72, 0)], .7, o, SHADE, .9)


def lotus(c, x, y, r, n=16, z=0.):
    """A full lotus, as the round bosses of the railings carry it: a beaded ring, two or three rows of petals, the seed head."""
    c.z = z - 2; c.disc(x, y, r, r, COL, 2.5, 3); c.z = z
    m = int(r * 2 * pi / 5.6)
    for i in range(m): a = i * 2 * pi / m; c.disc(x + (r - 3) * cos(a), y + (r - 3) * sin(a), 2.1, 2.1, PALE, 2.6, ink=.5)
    R1 = r - 7; rows = [(R1, .52, n, .5, PALE), (R1, .42, n, 0, PALE), (R1 * .70, .26, n, .5, PALE)] if r > 34 else [(R1, .40, n, .5, PALE), (R1, .30, n, 0, PALE)]
    for k, (R_, q, m, o, col) in enumerate(rows):
        c.z = z + 1.6 * k
        for i in range(m): petal(c, x, y, (i + o) * 2 * pi / m, R1 * q, R_ if k else R_ * .985, 2 * pi * (R1 * q + (R_ - R1 * q) * .60) / m * 1.02, col, 3.2, rim=k != 0)
    s = R1 * .25; c.z = z + 6; c.disc(x, y, s * 1.12, None, COL, 2.6, s * .3); c.disc(x, y, s, None, PALE, 3.4, s * .7); ring_ = [(0, 0)] + [(s * .56 * cos(a), s * .56 * sin(a)) for a in np.arange(8) * pi / 4]
    for u, v in ring_: c.disc(x + u, y + v, max(1., s * .13), None, COL, 1.4, ink=.6)
    c.z = 0


def bloom(c, x, y, a, s, stage=1.):
    """A lotus from the side, growing toward a (radians): a bud at 0, wide open at 1."""
    q = lambda u, v: (x + s * (u * cos(a) - v * sin(a)), y + s * (u * sin(a) + v * cos(a)))
    def leaf_(b, L, w, col, h=2.6): e = lambda u, v: q(.12 + u * cos(b) - v * sin(b), u * sin(b) + v * cos(b)); o = c.poly([e(0, -w * .3), e(L * .5, -w * .5), e(L, 0) + (1,), e(L * .5, w * .5), e(0, w * .3)], col, h, s * w * .4, ink=.8); c.cut([e(L * .15, 0), e(L * .7, 0)], .7, o, SHADE, .9)
    sp = .35 + .95 * stage
    for b in (-.72, .72, -.42, .42): leaf_(b * sp * 1.35, 1.0, .44, PALE)
    for b in (-.95, .95): leaf_(b * sp * 1.45, .72, .34, COL)
    for b in (-.24, .24, 0): leaf_(b * sp * 1.2, 1.08, .46, PALE, 3.4)
    c.disc(*q(.06, 0), s * .20, s * .16, COL, 3, rot=math.degrees(a))


def padleaf(c, x, y, a, s):
    """A leaf of the lotus, seen half from the side: a round shield with a waved edge and ribs."""
    E = [(x + s * (1 + .07 * cos(6 * t)) * (cos(t) * cos(a) - .72 * sin(t) * sin(a)), y + s * (1 + .07 * cos(6 * t)) * (cos(t) * sin(a) + .72 * sin(t) * cos(a))) for t in np.linspace(0, 2 * pi, 24, endpoint=False)]; o = c.poly(E, BODY, 3., s * .8)
    for t in np.arange(9) * 2 * pi / 9 + .2: c.cut([(x + .18 * s * cos(t), y + .14 * s * sin(t)), (x + .84 * s * (cos(t) * cos(a) - .72 * sin(t) * sin(a)), y + .84 * s * (cos(t) * sin(a) + .72 * sin(t) * cos(a)))], .7, o, SHADE, .9)
    c.pit(x, y, s * .12, o, SHADE, 1.2)


def stem(c, P, w=6.5, col=BODY):
    """The creeper: a round stalk with a sheath at even distances."""
    c.limb(P, [w], col, 3.4); q = along(P, 15.)
    for x, y, a in q[1:-1]: c.cut([(x - w * .5 * sin(a), y + w * .5 * cos(a)), (x + 2.2 * cos(a), y + 2.2 * sin(a)), (x + w * .5 * sin(a), y - w * .5 * cos(a))], .7, None, SHADE, 1.)


def goose(c, x, y, s, flip=False, pose=0):
    """A bar-headed goose, walking; pose 1 looks back, pose 2 bends to the ground."""
    f = -1 if flip else 1; q = lambda u, v: (x + f * s * u, y - s * v); P = lambda pts: [q(*p[:2]) + tuple(p[2:]) for p in pts]
    for u, b in ((-.02, -.16), (.20, .12)): c.limb(P([(u, .34), (u + b * .4, .17), (u + b, .03)]), [s * .055, s * .045, s * .04], COL, 2, ink=.7); c.poly(P([(u + b - .06, .05), (u + b + .17, .0, 1), (u + b - .07, -.02, 1)]), COL, 1.8, 1, ink=.7)
    c.poly(P([(-.40, .52), (-.74, .66, 1), (-.72, .50), (-.44, .38)]), PALE, 2.5, 3); [c.cut(P([(-.42, .47 + d), (-.70, .60 + d * .7)]), .7, None, SHADE) for d in (-.04, .04)]
    c.poly(P([(-.48, .50), (-.22, .30), (.12, .27), (.36, .40), (.40, .58), (.20, .70), (-.16, .68)]), PALE, 4.5, s * .22)
    neck = {0: [(.27, .52), (.42, .74), (.34, .96), (.44, 1.12)], 1: [(.27, .52), (.46, .76), (.36, 1.0), (.20, 1.10)], 2: [(.28, .50), (.52, .56), (.62, .36), (.66, .22)]}[pose]; c.limb(P(neck), [s * .24, s * .16, s * .12, s * .13], PALE, 3.6, soft=(*q(.26, .50), s * .2))
    hx, hy = neck[-1]; bd = {0: (1, -.06), 1: (-1, -.10), 2: (.55, -.85)}[pose]; c.disc(*q(hx + bd[0] * .03, hy + .01), s * .105, s * .09, PALE, 3.4); n = (-bd[1], bd[0]); B = (hx + bd[0] * .10, hy + bd[1] * .10); c.poly(P([(B[0] + n[0] * .05, B[1] + n[1] * .05), (B[0] + bd[0] * .19, B[1] + bd[1] * .19, 1), (B[0] - n[0] * .05, B[1] - n[1] * .05)]), COL, 2.4, 2, ink=.7)
    c.pit(*q(hx + bd[0] * .045, hy + .035), max(.8, s * .022))
    w = c.poly(P([(-.60, .62, 1), (-.40, .42), (-.06, .36), (.22, .46), (.20, .62), (-.10, .66)]), BODY, 3.4, s * .12)
    for i in range(4): c.cut(P([(.12 - i * .03, .60 - i * .055), (-.18, .57 - i * .05), (-.50 + i * .07, .58 - i * .045)]), .8, w, SHADE, 1.2)
    for i in range(3): c.cut(P([(.17 - i * .09, .62), (.12 - i * .09, .52), (.15 - i * .09, .42)]), .7, w, SHADE, .9)


def creeper(c, x0, x1, y, amp, wave, seed=0, upright=False, what='bfgbfe', w=5.6):
    """A stalk that swings from side to side; in every bow a flower, a leaf, a goose or a young elephant. upright: it climbs instead (x and y change places)."""
    T = (lambda u, v: (y + v, u)) if upright else (lambda u, v: (u, y + v)); n = max(2, int(round((x1 - x0) / wave * 2))); st = (x1 - x0) / n; ph = lambda u: amp * cos((u - x0) / st * pi)
    stem(c, [T(u, ph(u)) for u in np.linspace(x0, x1, n * 5 + 1)], w)
    for i in range(n):
        u = x0 + (i + .5) * st; s = 1 if i % 2 else -1          # the bow opens to this side
        k = what[(i + seed) % len(what)]; cx, cy = T(x0 + i * st + st * .5, 0); d = ph(x0 + (i + 1) * st) / amp
        for j, (du, side) in enumerate(((-.30, 1), (.30, -1))):          # small shoots fill the corners
            uu = u + du * st; v = ph(uu); vv = -np.sign(v) * 1.; bx, by = T(uu, v); ex, ey = T(uu - du * st * .10, v + vv * -amp * .55); 
            if abs(v + vv * -amp * .55) < amp * 1.25: c.limb([(bx, by), ((bx + ex) / 2 + 1.5, (by + ey) / 2), (ex, ey)], [2.8, 2.2, 1.8], BODY, 2, ink=.7); bloom(c, ex, ey, math.atan2(ey - by, ex - bx), amp * .30, .1)
    for i in range(1, n):          # in the hollow of every bow
        u = x0 + i * st; v = ph(u); vv = -np.sign(v); k = what[(i + seed) % len(what)]; bx, by = T(u, v); mx, my = T(u, v + vv * amp * .95); a = math.atan2(my - by, mx - bx)
        if k in 'gGe': yield k, mx, my, (1 if v < 0 else -1), i; continue
        c.limb([(bx, by), T(u + 4, v + vv * amp * .4), (mx - (mx - bx) * .12, my - (my - by) * .12)], [4, 3.4, 3], BODY, 2.4)
        if k == 'b': padleaf(c, mx + (mx - bx) * .12, my + (my - by) * .12, a, amp * .62)
        else: bloom(c, mx - (mx - bx) * .10, my - (my - by) * .10, a, amp * (.92 if k == 'f' else .7), 1. if k == 'f' else .25)


# ------------------------------------------------------------------ mouldings
def petals(c, x0, x1, y, h, w, down=True, upright=False):
    T = (lambda u, v: (y + v, u)) if upright else (lambda u, v: (u, y + v)); n = int(round((x1 - x0) / w)); w = (x1 - x0) / n; f = 1 if down else -1
    for i in range(n + 1): u = x0 + i * w; c.poly([T(u - w * .3, 0), T(u, f * h * .86) + (1,), T(u + w * .3, 0)], COL, 1.8, 2, ink=.7, z=-1)
    for i in range(n): u = x0 + (i + .5) * w; o = c.poly([T(u - w * .46, 0) + (1,), T(u - w * .44, f * h * .55), T(u, f * h) + (1,), T(u + w * .44, f * h * .55), T(u + w * .46, 0) + (1,)], PALE, 3.2, w * .4, ink=.9); c.cut([T(u - w * .26, f * 1.), T(u - w * .24, f * h * .5), T(u, f * h * .78), T(u + w * .24, f * h * .5), T(u + w * .26, f * 1.)], .8, o, SHADE, 1.1)
def beads(c, x0, x1, y, r=2.6, upright=False):
    T = (lambda u, v: (y + v, u)) if upright else (lambda u, v: (u, y + v)); n = int(round((x1 - x0) / (r * 5.4))); w = (x1 - x0) / n
    for i in range(n): u = x0 + (i + .5) * w; c.disc(*T(u, 0), *((r, r * 1.45) if upright else (r * 1.45, r)), PALE, 3, ink=.6); c.disc(*T(u + w / 2, 0), r * .62, None, COL, 2, ink=.5)
def slab_(c, x0, y0, x1, y1, col=ROCK, h=4., r=2.5, z=0.): c.z = z; c.lay(c.shape(('raw', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])), col, h, r, ink=.8); c.z = 0


# ------------------------------------------------------------------ the frame
LEFT = [('spear', 24, 1), ('shield', 62, 0), ('lance', 88, 0), ('archer', 196, 0), ('war', 226, 0), ('swords', 360, 0), ('standard', 396, 0)]
RIGHT = [('swords', 22, 1), ('spear', 60, 0), ('royal', 88, 0), ('archer', 218, 0), ('sword', 244, 0), ('shield', 352, 1), ('spear', 392, 0)]


def march_of(w, x0, y, rows, k, flip, width):
    X = lambda x: x0 + (width - x * 1.14 if flip else x * 1.14); names = 'spear swords archer spear'.split()
    for i in range(int(width / 46)): place(w, names[i % 4], X(20 + i * 46 + (i * 37 % 11)), y - 4, k * (.97 + .03 * (i % 3)), -4, flip, True, 4, 1.5, seed=i % 2)
    for n, x, sd in rows: place(w, n, X(x), y + (x * 7 % 3), k * (.86 if n == 'royal' else .95 if n == 'war' else .92 if n in ('spear', 'standard') else 1), 2 if n in ('war', 'royal') else 0, flip, vol=9 if n in ('war', 'royal') else 6, **({} if n in ('war', 'royal', 'lance', 'banner', 'sword') else dict(seed=sd)))


def pillar(w, x, flip):
    """One post of the railing, 150 px wide: half a lotus at each end, a full one in the middle; between them two soldiers, geese, a young elephant in a lotus pond."""
    y0, y1 = TOP, H_ - FOOT; m = x + SIDE / 2; mid = 578; f = -1 if flip else 1; put_ = lambda c, z=0., g=1.6, d=5.: put(w, c, 0, 0, z, g, d); B = lambda: board(W_, H_)
    c = B(); [slab_(c, a - 6.5, y0 - 4, a + 6.5, y1 + 4, ROCK, 6, 4) for a in (x + 13, x + SIDE - 13)]; put_(c, 0, 1.2, 2); c = B(); [beads(c, y0 + 4, y1 - 4, a, 2.7, True) for a in (x + 13, x + SIDE - 13)]; put_(c, 1, 1, 2)
    def ledge(y, h=9): c = B(); slab_(c, x + 21, y, x + SIDE - 21, y + h, PALE, 6, 3); beads(c, x + 24, x + SIDE - 24, y + h / 2, 1.7) if h > 10 else None; put_(c, 1, 1.5, 4)
    def eave(y): c = B(); slab_(c, x + 21, y - 7, x + SIDE - 21, y, ROCK, 5, 3); petals(c, x + 22, x + SIDE - 22, y, 12, 13); put_(c, 1, 1.5, 4)
    clip = B().shape(('raw', [(x + 21, y0 + 2), (x + SIDE - 21, y0 + 2), (x + SIDE - 21, y1 - 2), (x + 21, y1 - 2)]))
    for yy in (y0, y1): c = B(); lotus(c, m, yy, 53); keep = np.zeros_like(c.M); keep[clip.s] = clip.m; c.M &= keep; put_(c, 1, 2.)
    c = B(); st = 126 / 3; way = lambda yy: m + 27 * cos((yy - y0 - 56) / st * pi)
    for yy, sx, g_ in ((203, 1, .2), (226, -1, .1), (292, 1, .15), (302, -1, .1), (252, -1 if flip else 1, .1)): c.limb([(way(yy + 9), yy + 9), ((way(yy + 9) + m + sx * 40) / 2, yy + 9), (m + sx * 40, yy)], [5.4, 4.6, 3.6], BODY, 2.4, ink=.8); bloom(c, m + sx * 39, yy, -pi / 2 - sx * .3, 21, g_ + .12)
    put_(c, -3, 1.6); c = B(); list(creeper(c, y0 + 56, y0 + 182, m, 27, 84, 1 if flip else 0, True, 'fb', 9.)); put_(c, 0, 1.8)
    # two men on their ledge
    eave(322); ledge(506, 12); k = 1.5
    place(w, 'swords' if flip else 'archer', m - 22 * f, 503, k * .94, -3, flip, True, 6, 2.2, seed=1); place(w, 'archer' if flip else 'spear', m + 13 * f, 507, k * (1.06 if flip else 1), 3, flip, vol=10, gap=2.8, seed=0)
    c = B(); lotus(c, m, mid, 55); put_(c, 2, 2.4)
    # geese at the water
    ledge(736); c = B()
    for dx, h, st in ((-42, 60, .35), (44, 70, .2)): c.limb([(m + dx, 734), (m + dx * .96, 734 - h * .5), (m + dx * .86, 736 - h)], [3.4, 3], BODY, 2.4); bloom(c, m + dx * .86, 736 - h, -pi / 2, 20, st)
    put_(c, -2, 1.6); c = B(); goose(c, m - 3 * f, 736, 62, flip, 1 if flip else 0); swell(c, 5, 9); put_(c, 2, 2.4)
    # the young elephant among the lotuses
    eave(754); ledge(921, 12); c = B()
    for dx, h, st, s_ in ((-35, 96, 1., 23), (-12, 124, .3, 20), (13, 104, 1., 23), (35, 122, .45, 20)): c.limb([(m + dx, 918), (m + dx * .9 + 4, 918 - h * .5), (m + dx, 920 - h)], [4, 3.2], BODY, 2.6); bloom(c, m + dx, 920 - h, -pi / 2 + dx * .006, s_, st)
    put_(c, -4, 1.8); place(w, 'calf', m - 53 * f, 922, 2.05, 3, flip, vol=12, gap=2.8)


def corner(w, x, y, h):
    c = board(W_, H_); slab_(c, x + 3, y + 3, x + SIDE - 3, y + h - 3, ROCK, 5, 4); slab_(c, x + 12, y + 11, x + SIDE - 12, y + h - 11, COL, 1, 2, -3); r = h / 2 - 15
    for sx in (-1, 1):
        for sy in (-1, 1): bloom(c, x + SIDE / 2 + sx * (r * .74 + 4), y + h / 2 + sy * r * .74, math.atan2(sy, sx * 1.25), 25 if h > 100 else 17, .5)
    if h < 100: [padleaf(c, x + SIDE / 2 + sx * 45, y + h / 2, 0, 12) for sx in (-1, 1)]
    put(w, c, 0, 0, 0, 1.4, 3); c = board(W_, H_); lotus(c, x + SIDE / 2, y + h / 2, r, 16 if h > 100 else 12); put(w, c, 0, 0, 3, 2.2, 5)


def swags(w, x0, x1, y, span, sag):
    """The festoons of a victory, cut in the same stone: strings of flowers and leaves hung along the edge."""
    c = board(W_, H_); n = int(round((x1 - x0) / span)); span = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * span; q = along([(a, y), (a + span * .2, y + sag * .66), (a + span * .5, y + sag), (a + span * .8, y + sag * .66), (a + span, y)], 6.6)
        for j, (x, v, t) in enumerate(q): c.z = 4 + (j % 2); (c.flower if 0 else c.disc)(x, v, 4.5, 4.1, PALE if j % 3 else COL, 4, ink=.8); [c.cut([(x, v), (x + 3.6 * cos(u), v + 3.6 * sin(u))], .6, None, SHADE, .8) for u in np.arange(5) * 2 * pi / 5 + j]
    for i in range(n + 1):
        a = x0 + i * span; c.z = 5
        for u in np.arange(8) * pi / 4: c.disc(a + 5.6 * cos(u), y + 5.6 * sin(u), 3.3, None, PALE, 3, ink=.7)
        c.disc(a, y, 3.4, None, COL, 4, ink=.7)
        if 0 < i < n: c.disc(a, y + 10, 2.8, None, PALE, 3, ink=.7)
    put(w, c, 0, 0, 3, 2, 3)


TX, TY, TW, TH = 650, 28, 620, 86          # the tablet for the word, in the middle of the beam
def tablet(w, x, y):
    c = board(w.w, w.h); slab_(c, x, y, x + TW, y + TH, ROCK, 6, 4, 1); put(w, c, 0, 0, 0, 1.4, 4); c = board(w.w, w.h); [beads(c, x + 8, x + TW - 8, y + q, 2.2) for q in (6, TH - 6)]; [beads(c, y + 9, y + TH - 9, x + q, 2.2, True) for q in (6, TW - 6)]; put(w, c, 0, 0, 5, .9, 1)
    q = w.shape(('raw', [(x + 12, y + 12), (x + TW - 12, y + 12), (x + TW - 12, y + TH - 12), (x + 12, y + TH - 12)])) if (w.A[0, 0], w.A[1, 1]) == (1, 1) else board(w.w, w.h).shape(('raw', [(x + 12, y + 12), (x + TW - 12, y + 12), (x + TW - 12, y + TH - 12), (x + 12, y + TH - 12)])); w.H[q.s][q.m] = -6; w.P[q.s][q.m] = GROUND_; return q


def title(out, px, name, text, light, kind):
    """A word on the tablet: the stone round the letters is cut away and painted red, the letters stand with a ridge. Our own letters, glyphs_title.py. kind: gold, dull (gold rubbed off), bare (stone)."""
    sys.argv[1:3] = [out, 'none']; import glyphs_title as gt; from shapely import affinity, contains_xy; _, chars, sh_, kern = gt.design(); x, last, q = 0., None, []
    for ch in text:
        if ch == ' ': x += 260; last = None; continue
        n = chars[ch]; g, dx, adv = sh_[n]; x += kern.get((last, n), 0); q.append(affinity.translate(g, x + dx, 0)); x += adv + 26; last = n
    b = np.array([g.bounds for g in q]); X0, X1, Y0, Y1 = b[:, 0].min(), b[:, 2].max(), 0, gt.CH; k = min(520 / (X1 - X0), 50 / (Y1 - Y0)); w = Cut(TW, TH); w.H[:] = 0; tablet(w, 0, 0); X, Y = np.meshgrid((np.arange(w.nx) + .5) / K, (np.arange(w.ny) + .5) / K); u, v = (X - TW / 2) / k + (X0 + X1) / 2, (TH / 2 - Y) / k + (Y0 + Y1) / 2; m = np.zeros(w.M.shape, bool)
    for g in q: m |= contains_xy(g.buffer(7 if k < .06 else 4), u, v)
    d = nd.distance_transform_edt(m) / K; e = nd.distance_transform_edt(~m) / K; w.H = np.where(m, -1 + 2.2 * np.clip(d / .8, 0, 1) + np.minimum(d, 7) * 1.05, w.H).astype(np.float32); C = stone(w.H, w.P); L = lambda h: np.array(lin(h), np.float32); mx = lambda C, a, to: C * (1 - a[..., None]) + to * a[..., None]; n1, n2 = noise(m.shape, 5, 81), noise(m.shape, 1.4, 82)
    field = (w.P == GROUND_) & ~m; C = mx(C, field * np.clip(.78 + .12 * n1, 0, .95), L('#6d1f12')); C = mx(C, field * .6 * np.exp(-e / 2.2), L('#1e0a06')); rub = np.clip(n1 * .5 + n2 * .35 - (.75 if kind == 'gold' else .35), 0, 1)
    if kind != 'bare': C = mx(C, m * (1 - .85 * rub), L('#f0b23c' if kind == 'gold' else '#edc887')); C = mx(C, m * np.clip(1 - d / .7, 0, 1) * .5, L('#7a3a12'))
    else: C = mx(C, m * .75, L('#f0d9b0'))
    o = np.minimum(np.minimum(X, TW - X), np.minimum(Y, TH - Y)) + .2; H = np.where(m, nd.gaussian_filter(w.H, .12 * K) + .06 * noise(m.shape, 1.2, 83), old(w.H, .7)); cast(H.astype(np.float32), np.clip(C, 0, 1).astype(np.float32), (o + 4.8).astype(np.float32), name, out, light, px, rough=.55 if kind != 'bare' else .88)


def frame(victory=True):
    w = Cut(W_, H_); w.H[:] = -13; a, b = SIDE, W_ - SIDE
    for x, f in ((0, False), (W_ - SIDE, True)): pillar(w, x, f)
    # the beam above
    c = board(W_, H_); slab_(c, a - 4, 4, b + 4, 15, ROCK, 7, 4); slab_(c, a - 4, 112, b + 4, 128, ROCK, 5, 4); put(w, c, 0, 0, 0, 1.2, 2); c = board(W_, H_); petals(c, a, b, 15, 10, 13); beads(c, a, b, 120, 2.8); put(w, c, 0, 0, 0, 1.4, 3)
    c = board(W_, H_); c.z = 0; e = [(x, 108 + 1.2 * sin(x * .05) + sin(x * .13)) for x in range(int(a) - 4, int(b) + 12, 8)]; c.lay(c.shape(('raw', e + [(b + 4, 113), (a - 4, 113)])), PALE, 4, 2); put(w, c, 0, 0, 0, 1, 2)
    half = TX - a - 4; march_of(w, a + 2, 109, LEFT, .91, False, half); march_of(w, TX + TW + 2, 109, RIGHT, .91, True, half); tablet(w, TX, TY)
    # the sill below
    y = H_ - FOOT; c = board(W_, H_); slab_(c, a - 4, y + 2, b + 4, y + 13, ROCK, 6, 4); slab_(c, a - 4, y + 72, b + 4, y + 86, ROCK, 7, 4); put(w, c, 0, 0, 0, 1.2, 2); c = board(W_, H_); beads(c, a, b, y + 7.5, 2.3); petals(c, a, b, y + 72, 9, 13, False); put(w, c, 0, 0, 0, 1.4, 3)
    for x0, x1, s in ((a + 6, W_ / 2 - 40, 0), (W_ / 2 + 40, b - 6, 1)):
        c = board(W_, H_); g_ = list(creeper(c, x0, x1, y + 40, 16, 70, s, False, 'fgbfeb')); put(w, c, 0, 0, 0, 1.6, 5)
        for k, gx, gy, sd, i in g_:
            fl = gx > W_ / 2
            if k == 'e': place(w, 'calf', gx + (22 if fl else -22), y + 63, .86, 2, fl, vol=6)
            else: c = board(W_, H_); goose(c, gx, y + 63, 36, fl, i % 3); swell(c, 3, 6); put(w, c, 0, 0, 1, 1.8, 5)
    c = board(W_, H_); lotus(c, W_ / 2, y + 40, 33, 12); put(w, c, 0, 0, 3, 2.2, 5)
    for x in (0, W_ - SIDE): corner(w, x, 0, TOP); corner(w, x, H_ - FOOT, FOOT)
    if victory: swags(w, a - 4, b + 4, 8, 68, 9)
    # its outline: old stone, not a ruler's edge; clear inside and out
    X, Y = np.meshgrid((np.arange(w.nx) + .5) / K, (np.arange(w.ny) + .5) / K); X, Y = X.astype(np.float32), Y.astype(np.float32); inner = np.minimum(np.minimum(X - a + 6, b + 6 - X), np.minimum(Y - TOP + 1, y + 1 - Y)); outer = np.minimum(np.minimum(X, W_ - X) - 5.6, np.minimum(Y, H_ - Y) - 3.6); d = np.minimum(outer - 1, -inner)
    d += .7 * noise(d.shape, 9, 41) + .5 * noise(d.shape, 28, 42) - 5.5 * np.clip(noise(d.shape, 17, 43) - 1.75, 0, 1.2) * np.clip(np.hypot(np.abs(X - W_ / 2) - (W_ / 2 - a), np.abs(Y - (TOP + y) / 2) - (y - TOP) / 2) / 30 - .8, 0, 1); return w, d


# ------------------------------------------------------------------ stone
SAND = dict(base='#c8915c', pale='#e8c294', deep='#6e3a20', red='#a02d1a', dark='#3a2418')
def stone(H, P, seed=0, paint=.8):
    """Warm sandstone: pale where hands and rain rubbed it, brown in the hollows, a breath of the old red paint, a dark skin of age from above."""
    L = {k: np.array(lin(v), np.float32) for k, v in SAND.items()}; sh = H.shape; n1, n2, n3, n4 = (noise(sh, f, s + seed) for f, s in ((60, 1), (13, 2), (3.4, 3), (1.1, 4))); mix_ = lambda C, w, to: C * (1 - w[..., None]) + L[to] * w[..., None]
    rel = H - nd.gaussian_filter(H, 2.6 * K); big = H - nd.gaussian_filter(H, 9 * K); hi, lo = np.clip((rel - .2) / 2.4, 0, 1), np.clip(-rel / 3., 0, 1); C = np.broadcast_to(L['base'], (*sh, 3)).copy()
    C = mix_(C, np.clip(.30 + .16 * n1 + .10 * n2 + .55 * hi + .03 * np.clip(big, -4, 6), 0, .92), 'pale'); C = mix_(C, np.clip(.55 * lo + .06 * n2 + .05 * np.clip(-big, 0, 8), 0, .8), 'deep')
    held = np.clip(.62 + .34 * n2 + .22 * n3 - .75 * hi, 0, 1) * paint; C = mix_(C, held * np.where(P == COL, .85, np.where((P == INK) | (P == GROUND_), .50, .06)), 'red')          # the paint holds in the ground and on what was red
    C = mix_(C, np.clip(.20 * (n1 + .5 * n2) - .26, 0, .3), 'dark'); return np.clip(C * (1 + .07 * n3 + .06 * n4)[..., None], 0, 1).astype(np.float32)


def old(H, wear=1.):
    """Two thousand years of rain: soft edges, chips, pitted grain."""
    H = nd.gaussian_filter(H, .22 * K); rel = H - nd.gaussian_filter(H, 1.6 * K); edge = np.clip((rel - .3) / 1.4, 0, 1); chip = np.clip(noise(H.shape, 5, 11) - 1.35, 0, 1) * edge * 3.4; pit = np.clip(noise(H.shape, 1.3, 12) - 1.9, 0, 1.2)
    return H + wear * (.10 * noise(H.shape, .8, 5) + .16 * noise(H.shape, 2.6, 6) + .5 * noise(H.shape, 14, 7) - chip - .9 * pit)


# ------------------------------------------------------------------ the lamp
LIGHTS = dict(day=dict(sun=5.2, col=(1., .90, .72), at=(.72, -.62, -.52), sky=.42, skyc=(.80, .88, 1.)), dusk=dict(sun=1.35, col=(.80, .72, .86), at=(-.86, -.30, -.42), sky=.50, skyc=(.42, .58, 1.)), still=dict(sun=2.3, col=(.98, .95, .92), at=(.60, -.60, -.80), sky=.78, skyc=(.80, .86, 1.)), eve=dict(sun=1.9, col=(.92, .80, .84), at=(-.70, -.42, -.60), sky=.52, skyc=(.52, .64, 1.)), room=dict(sun=3.3, col=(1., .94, .82), at=(.58, -.66, -.72), sky=.50, skyc=(.90, .94, 1.)))
def cast(H, C, d, name, out, light='day', px=1., samples=None, rough=.88, x0=0, y0=0):
    """The heights as one mesh under a low sun. d: signed distance to the outline, inside > 0 (px); no stone where it is below 0. px: picture pixels for one px of the page."""
    import bpy
    from mathutils import Vector
    q = LIGHTS[light]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; ny, nx = H.shape; r = np.clip(d / 5., 0, 1); H = np.where(d > -1.2, H - 16 * (1 - np.sqrt(1 - (1 - r) ** 2)), -60).astype(np.float32); on = d > -1.; i = np.full(ny * nx, -1, np.int32); use = on.copy(); use[:-1] |= on[1:]; use[:, :-1] |= on[:, 1:]; use[1:] |= on[:-1]; use[:, 1:] |= on[:, :-1]; i[use.ravel()] = np.arange(use.sum()); i = i.reshape(ny, nx)
    f = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4); f = f[(f >= 0).all(1)]; yy, xx = np.nonzero(use); v = np.stack([(xx + .5) / K, (ny - yy - .5) / K, H[use]], -1).astype(np.float32)
    me = bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([C[use], np.ones((len(v), 1), np.float32)], -1).astype(np.float32).ravel()); mt = bpy.data.materials.new('s'); mt.use_nodes = True; N, Lk = mt.node_tree.nodes, mt.node_tree.links; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'col'; bs = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); Lk.new(at.outputs['Color'], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = rough; me.materials.append(mt); o = bpy.data.objects.new('m', me); s.collection.objects.link(o)
    s.render.engine = 'CYCLES'; s.cycles.samples = samples or int(os.environ.get('SAMPLES', 48)); s.cycles.use_denoising = False; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 2; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 4)); s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; s.render.film_transparent = True; s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.2
    w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (*q['skyc'], 1); bg.inputs[1].default_value = q['sky']; s.world = w; ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = q['sun']; ld.angle = R_(4); ld.color = q['col']; lo = bpy.data.objects.new('sun', ld); lo.rotation_euler = Vector(q['at']).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(lo)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(nx, ny) / K; cd.clip_end = 900; co = bpy.data.objects.new('c', cd); co.location = (nx / K / 2, ny / K / 2, 400); s.collection.objects.link(co); s.camera = co; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = round(nx / K * px), round(ny / K * px), 100; tmp = os.path.join(out, '_%s_%d.exr' % (name, os.getpid())); s.render.filepath = tmp; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; p = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(im.size[1], im.size[0], 4)[::-1]; os.remove(tmp); A = np.clip(p[..., 3:], 0, 1); L = p[..., :3] / np.maximum(A, 1e-4); L = L / (1 + .18 * L)          # bright stone keeps its colour
    Image.fromarray(np.concatenate([to8(L), (A * 255 + .5).astype(np.uint8)], -1)).save(os.path.join(out, name + '.png')); print('piece', name, p.shape[1], p.shape[0], len(v), 'points', flush=True)
def R_(a): return math.radians(a)


def do_frame(out, name, light, victory, px): w, d = frame(victory); P = w.P; C = stone(w.H, P); cast(old(w.H), C, d, name, out, light, px)
def look(out): w, d = frame(True); C = stone(w.H, w.P); H = nd.gaussian_filter(old(w.H), .1 * K); gy, gx = np.gradient(H * K); n = np.stack([-gx, -gy, np.ones_like(H) * 1.4], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array([-.62, -.55, .5]); l /= np.linalg.norm(l); ao = np.clip(1 + (H - nd.gaussian_filter(H, 3 * K)) / 14, .3, 1.15); L = C * (.35 * ao + 1.2 * np.clip(n @ l, 0, 1) * ao)[..., None]; L[d < 0] = lin('#4a4238'); Image.fromarray(to8(L)).resize((W_, H_), Image.LANCZOS).save(os.path.join(out, 'look.png'))


# ------------------------------------------------------------------ the book: long leaves of the talipot palm on red cotton
BW, BH, ROWS = 1660, 884, 7          # it lies under the frame and reaches 20 px beyond the opening on every side
def fibre(sh, seed, a=.9, b=70):
    """Noise drawn out along the leaf."""
    g = np.random.default_rng(seed).standard_normal((sh[0], sh[1] // 6 + 2)).astype(np.float32); g = nd.gaussian_filter(g, (a * K / 2.2, b * K / 14)); g /= g.std(); return nd.zoom(g, (1, sh[1] / g.shape[1]), order=1)[:, :sh[1]]


def leaf_piece(L, B, seed, rules=(.22, .78)):
    """One leaf, L long and B broad (px): heights, colours, cover. Fibre along it, scratched lines, two holes, ends that no knife has trimmed."""
    m = 6; w, h = int(L * K), int(B * K); X, Y = np.meshgrid((np.arange(w) + .5) / K, (np.arange(h) + .5) / K); X, Y = X.astype(np.float32), Y.astype(np.float32); g = np.random.default_rng(seed); wob = lambda f, s, n: np.interp(np.arange(n), np.linspace(0, n, 40 * f), nd.gaussian_filter1d(g.standard_normal(40 * f), 1.2)).astype(np.float32) * s
    up, lo = m + wob(1, 1.6, w), B - m + wob(1, 1.8, w); bow = 1.6 * np.sin(X[0] / L * pi + g.uniform(-.5, .5)); up, lo = up - bow, lo - bow
    fray = np.interp(np.arange(h), np.linspace(0, h, 26), np.abs(g.standard_normal(26)) * 3.2) + np.repeat(np.abs(g.standard_normal(h // (2 * K) + 1)), 2 * K)[:h] * 1.3; l, r = m + g.uniform(0, 16) + fray * .8, L - m - g.uniform(0, 16) - fray[::-1] * .8
    d = np.minimum(np.minimum(Y - up, lo - Y), np.minimum(X - l[:, None], r[:, None] - X)); n = lambda f, s: noise((h, w), f, s + seed * 7)
    f1, f2, f3 = fibre((h, w), seed + 1, .7, 160), fibre((h, w), seed + 2, 2.2, 260), fibre((h, w), seed + 3, .45, 40)
    H = 3.2 + .055 * f1 + .13 * f2 + .03 * f3 + .5 * n(120, 1) + 2.2 * np.exp(-np.maximum(d, 0) / 5) * np.clip(n(46, 2), 0, 1.6)          # the edges lift a little
    base = np.array(lin('#cfa566'), np.float32); warm, dark, soot = [np.array(lin(q), np.float32) for q in ('#e3c48c', '#8a5a2c', '#2e1c10')]; C = np.broadcast_to(base, (h, w, 3)).copy(); mx = lambda C, a, to: C * (1 - a[..., None]) + to * a[..., None]
    C = mx(C, np.clip(.42 + g.uniform(-.16, .16) + .07 * f2 + .20 * n(110, 3), 0, .9), warm); C = mx(C, np.clip(.03 + .035 * f1 + .025 * f3 + .07 * np.clip(f2 - 1., 0, 2), 0, .4), dark); C = mx(C, np.clip(.75 * np.exp(-np.maximum(d, 0) / 6.5) + .40 * np.exp(-np.minimum(X, L - X) / 34) + .18 * np.clip(n(30, 4) - 1.1, 0, 1.4), 0, .85), dark)
    C = mx(C, np.clip(.5 * np.exp(-np.maximum(d, 0) / 1.6), 0, .6), soot)
    for q in rules:          # lines pressed in with a cord, before the scribe begins: thin, broken, never quite straight
        yy = up + (lo - up) * q + wob(2, .5, w); a = np.clip(1 - np.abs(Y - yy) / .9, 0, 1) * np.clip(.75 + .35 * fibre((h, w), seed + 9, 3, 90), .25, 1) * (X > HOLE + 44) * (X < L - HOLE - 44); H -= .7 * a; C = mx(C, .50 * a, dark)
    red = np.array(lin('#9c2c18'), np.float32)
    for hx in (HOLE, L - HOLE):          # the holes, and pairs of red lines that keep their place free of writing
        for q in (-38, -34, 34, 38): a = np.clip(1.1 - np.abs(X - hx - q - 1.2 * np.sin(Y / B * 3 + q)) / .9, 0, 1) * np.clip(.8 + .3 * f2, .2, 1) * (d > 5); C = mx(C, .72 * a, red)
        e = np.hypot(X - hx, Y - B / 2); d = np.minimum(d, e - 5.2 - .3 * n(6, 5)); C = mx(C, np.clip(.8 * np.exp(-np.maximum(e - 5, 0) / 3.4), 0, .8), soot); H += .7 * np.exp(-np.maximum(e - 5, 0) / 3); C = mx(C, .7 * np.clip(1 - np.abs(e - 13) / 1.1, 0, 1), red)
    return H.astype(np.float32), C, d.astype(np.float32)
HOLE = 118


def cloth(w, h, seed=3):
    """Red cotton, block printed with small flowers, that wraps such books."""
    sh = (h * K, w * K); X, Y = np.meshgrid((np.arange(sh[1]) + .5) / K, (np.arange(sh[0]) + .5) / K); X, Y = X.astype(np.float32), Y.astype(np.float32); n = lambda f, s: noise(sh, f, s + seed); fold = 2.4 * n(150, 1) + .9 * n(46, 2); wv = .22 * np.sin(X * 2 * pi / 2.6) + .22 * np.sin(Y * 2 * pi / 2.6); L = lambda q: np.array(lin(q), np.float32)
    C = L('#7c2013') * (1 + .10 * n(60, 3) + .10 * n(8, 4) + .22 * wv)[..., None]; s = 46.; j = np.floor(Y / s); u, v = (X + (j % 2) * s / 2) % s - s / 2, Y % s - s / 2; r = np.hypot(u, v); t = np.arctan2(v, u); fl = (r < 7.5 * (.62 + .38 * np.abs(np.cos(t * 2.5)))) & (r > 2.2) | (np.abs(r - 11.5) < .8) & (np.sin(t * 9) > 0); a = np.clip(fl * (.72 + .22 * n(3, 6)), 0, .9)[..., None]; C = C * (1 - a) + L('#d9a85a') * a
    return (fold + wv * .5).astype(np.float32), C


def rope(H, C, P, r=3.4, lift=3., cols=('#7d3a22', '#a9794a'), seed=0):
    """A cord of two colours laid along points P (px)."""
    q = along(P, .6); t0 = 0
    for i, (x, y, a) in enumerate(q):
        x0, x1, y0, y1 = int((x - r) * K), int((x + r) * K) + 2, int((y - r) * K), int((y + r) * K) + 2
        if x0 < 0 or y0 < 0 or x1 >= H.shape[1] or y1 >= H.shape[0]: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; u, v = (xx + .5) / K - x, (yy + .5) / K - y; al, ac = u * cos(a) + v * sin(a), -u * sin(a) + v * cos(a); m = (np.abs(al) < .8) & (np.abs(ac) < r); ph = (i * .6 + al + ac * 1.1) / (r * 1.25) * pi; b = lift + np.sqrt(np.clip(r * r - ac ** 2, 0, None)) * (.86 + .16 * np.abs(np.sin(ph / 2 * 1.))); W = (slice(y0, y1), slice(x0, x1)); base = nd.minimum(H[W]) if 0 else H[W]; H[W] = np.where(m, np.maximum(base, b + BASE[0]), base); c = np.where((np.floor(ph / pi) % 2 < 1)[..., None], np.array(lin(cols[0])), np.array(lin(cols[1]))); C[W] = np.where(m[..., None], c, C[W])
BASE = [0.]


def book(out, px, light='room'):
    H, C = cloth(BW, BH); LL, step = 1602, (BH - 44) / ROWS; B = step + 13; rows = []
    for i in range(ROWS):          # from the last to the first, every leaf lies over the head of the next
        i = ROWS - 1 - i; h, c, d = leaf_piece(LL, B, 10 + i); g = random.Random(i * 5 + 2); x, y = (BW - LL) / 2 + g.uniform(-15, 15), 20 + i * step - 2; X, Y = int(x * K), int(y * K); W = (slice(Y, Y + h.shape[0]), slice(X, X + h.shape[1])); h, c, d = [q[:BH * K - Y] for q in (h, c, d)]
        tilt = np.linspace(0, 1, h.shape[0], dtype=np.float32)[:, None] * 9; on = d > 0; low = H[W]; H[W] = np.where(on, 8 + h + tilt - 1.6 * (1 - np.clip(d / 1.6, 0, 1)) ** 2, low); C[W] = np.where(on[..., None], c, C[W]); rows.append((x, y, LL, B))
    rows.reverse()
    for s_ in (0, 1):          # the cord: down through the first hole, seen in every hole below, out of the last one with a knot and two loose ends
        f = -1 if s_ else 1; hs = [(x + (HOLE if not s_ else L - HOLE), y + b / 2) for x, y, L, b in rows]; BASE[0] = 14.; rope(H, C, [(hs[0][0] - 10 * f, 3), (hs[0][0] - 7 * f, 34), (hs[0][0], hs[0][1])], 3.6)
        for hx, hy in hs[1:-1]: BASE[0] = 9.; rope(H, C, [(hx - 2, hy - 5), (hx + 1, hy + 5)], 3.4)
        hx, hy = hs[-1]; BASE[0] = 17.; rope(H, C, [(hx, hy), (hx + 7 * f, hy + 20), (hx + 2 * f, hy + 44), (hx - 9 * f, BH - 6)], 3.6); rope(H, C, [(hx, hy), (hx + 15 * f, hy + 17), (hx + 24 * f, hy + 40), (hx + 19 * f, BH - 4)], 3.6); BASE[0] = 20.; rope(H, C, [(hx - 5, hy + 3), (hx + 6, hy + 7)], 4.4); rope(H, C, [(hx + 5, hy - 2), (hx - 4, hy + 9)], 4.)
    d = np.full(H.shape, 50, np.float32); d2 = np.minimum(np.minimum(*np.meshgrid(np.arange(H.shape[1]), np.arange(H.shape[0]))), 0) if 0 else d; cast(H, np.clip(C, 0, 1), d2, 'book' if light == 'room' else 'book_dusk', out, light, px, rough=.62); print('rows', [(round(x), round(y), L, round(b)) for x, y, L, b in rows])


def leaves(out, px):
    """Single leaves with clear ground, three of them, for a page that lays its own rows; and a length of the cord."""
    for k in range(3): h, c, d = leaf_piece(1602, 128, 30 + k); m = d > 0; h = h - 1.6 * (1 - np.clip(d / 1.6, 0, 1)) ** 2; cast(h, np.clip(c, 0, 1), np.where(d > 0, 50, -9).astype(np.float32), 'leaf%d' % (k + 1), out, 'room', px, rough=.62)


# ------------------------------------------------------------------ loose pieces
def gun(c):
    """A bronze field gun on its carriage, its gunner behind it with the match on a long staff. The barrel swells to rings; its muzzle is a plain lotus."""
    with c.at(-46, 0, 0, .92): man(c, far=((22, 66), (34, 72)), near=((-20, 62), (4, 62)), hat='turban', cloth=PALE, trim=COL, coat=COL, turns=(20, -40), **STEP[1])
    c.limb([(-52, 66), (-22, 68), (2, 71)], [2.4], BODY, 2.4); c.limb([(0, 71), (4, 75), (3, 80)], [2.6, 1.8, .8], COL, 2.6)
    c.limb([(-46, 5), (-20, 15), (18, 33), (44, 34)], [8, 10, 12, 9], BODY, 4.5); c.limb([(-43, 7), (-18, 17.4), (16, 34)], [1.5], COL, 1.4)
    c.z = 5; b = lambda t, v: (-16 + 98 * t - v * .17, 42 + 17 * t + v)
    c.disc(*b(-.055, 0), 4.2, 4.2, PALE, 4); T = c.poly([b(0, -10.5) + (1,), b(.35, -10), b(.7, -8), b(.97, -7.2), b(1.03, -9.6) + (1,), b(1.03, 9.6) + (1,), b(.97, 7.2), b(.7, 8), b(.35, 10), b(0, 10.5) + (1,)], PALE, 9, 10, ink=1.2)
    for t, v in ((.03, 11), (.20, 10.8), (.38, 10.4), (.64, 9), (.90, 8), (.985, 8.6)): c.rib([b(t, -v), b(t + .012, 0), b(t, v)], 2.4, COL, T, 1.6, .5)
    for k in range(5): t = .43 + k * .045; c.on(c.shape(('disc', *b(t, 0), 1.7)), COL, T, 1.4, 1.2, .5)
    c.z = 15; x, y, r = 14, 25, 24.5; sh = c.shape(('disc', x, y, r)); inner = c.shape(('disc', x, y, r * .78)); c.lay(sh, INK, 1, 1, ink=1.5); hole = c.within(sh, inner)
    for i in range(12): a = i * pi / 6 + .13; c.limb([(x + 4 * cos(a), y + 4 * sin(a)), (x + r * .84 * cos(a), y + r * .84 * sin(a))], [3.4, 2.2], PALE, 2.8, ink=0)
    c.lay(Shape(sh.s, sh.m & ~hole), PALE, 5, 2.6, ink=0); q = lambda k: [(x + r * k * cos(t), y + r * k * sin(t)) for t in np.linspace(0, 2 * pi, 24, endpoint=False)]; c.dots(q(.89), .9, 5, COL, sh, 0, closed=True); c.disc(x, y, 6, 6, PALE, 6, ink=1); c.disc(x, y, 2.8, 2.8, COL, 3, ink=.8); c.z = 0
F.FIG['gun'] = (gun, 190, 126, 84, 116, 1.)

RELIEF = dict(footman=('spear', 1.85, {'seed': 0}), archer=('archer', 2.1, {'seed': 0}), horseman=('lance', 1.72, {}), elephant=('war', 1.50, {}), gun=('gun', 1.12, {}))
TINT = dict(red=dict(hi='#d9764a', mid='#a8391f', low='#4c140b', trim='#e9c78d'), blue=dict(hi='#6f8fc0', mid='#24477f', low='#0e1a38', trim='#e2cb98'))
def tinted(H, P, t, seed=0):
    """Stone under one strong colour: worn to the stone on the heights, deep in the folds; what was pale trim stays cream."""
    q = {k: np.array(lin(v), np.float32) for k, v in TINT[t].items()}; sh = H.shape; n1, n2, n3 = (noise(sh, f, s + seed) for f, s in ((26, 1), (5, 2), (1.2, 3))); rel = H - nd.gaussian_filter(H, 2. * K); hi, lo = np.clip((rel - .3) / 2.4, 0, 1), np.clip(-rel / 3, 0, 1); mx = lambda C, w, to: C * (1 - w[..., None]) + q[to] * w[..., None]; C = np.broadcast_to(q['mid'], (*sh, 3)).copy()
    C = mx(C, np.clip(.22 + .10 * n1 + .55 * hi, 0, .8), 'hi'); C = mx(C, (P == COL) * .62, 'trim'); C = mx(C, np.clip(1.1 * hi + .35 * n2 - .85, 0, .8), 'trim'); C = mx(C, np.clip(.7 * lo + .75 * (P == INK), 0, .9), 'low'); return np.clip(C * (1 + .06 * n3 + .05 * n2)[..., None], 0, 1).astype(np.float32)


def outlined(c, rim=2.2): return np.where(c.M, nd.distance_transform_edt(c.M), -nd.distance_transform_edt(~c.M)).astype(np.float32) / K + rim
def reliefs(out, px):
    for n, (f, k, kw) in RELIEF.items():
        fn, w, h, ox, oy, k0 = F.FIG[f]; w, h = math.ceil(w * k) + 14, math.ceil(h * k) + 14; c = Cut(w, h, ox * k + 7, oy * k + 5, k0 * k); c.line = 1.1; fn(c, **kw); swell(c, 13, 13 * k); d = outlined(c); c.H = np.where(c.M, c.H, -3).astype(np.float32); ys, xs = np.nonzero(d > 0); a = (slice(max(0, ys.min() - 2 * K), ys.max() + 2 * K), slice(max(0, xs.min() - 2 * K), xs.max() + 2 * K))
        for t in TINT:
            hh, pp, dd = c.H[a], c.P[a], d[a]
            if t == 'blue': hh, pp, dd = hh[:, ::-1], pp[:, ::-1], dd[:, ::-1]          # the other side comes from the right
            pp = np.where(dd < 2.2, INK, pp); cast(old(hh, .7), tinted(hh, pp, t), dd, 'relief_%s_%s' % (n, t), out, 'room', px)


def musket(c):
    """A matchlock man, his long gun in a forked rest."""
    c.limb([(50, 1), (35, 66)], [2.8], BODY, 2.6); man(c, far=((22, 62), (32, 69)), near=((-23, 66), (-6, 64)), hat='turban', cloth=PALE, trim=COL, coat=COL, turns=(20, -20), **STEP[2]); c.z = 6
    c.poly([(-27, 57, 1), (-24, 51, 1), (-10, 60), (8, 65.4), (8, 69.6), (-10, 67), (-22, 65, 1)], BODY, 4, 3); c.limb([(4, 67.4), (74, 74)], [4.4, 3.4], PALE, 3.4); c.disc(74, 74, 2.8, 3.1, COL, 3); [c.limb([(x, 66.4 + (x - 4) * .094), (x - .4, 70.4 + (x - 4) * .094)], [2], COL, 2.4, ink=.6) for x in (18, 34, 50, 64)]; c.limb([(4, 70), (6, 75), (11, 76)], [2, 1.6, 1.4], COL, 2.4)
    c.limb([(29, 74), (31, 67.4), (34.4, 65), (38, 68), (39, 75)], [2.4], BODY, 3); hand(c, (-5, 63.6), 20); hand(c, (30, 67.4), 20); c.z = 0
F.FIG['musket'] = (musket, 130, 124, 44, 116, 1.)


def team(c):
    """The war car with its two horses, a driver and an archer."""
    with c.at(0, 0, 0, .92): F.chariot(c)
    c.z = -2
    with c.at(58, 3, 0, .84): F.horse(c, BODY, saddle=False, gait=1, reins=(-14, 74))
    c.z = 6
    with c.at(41, 0, 0, .84): F.horse(c, saddle=False, gait=0, reins=(6, 74))
    c.z = 0
F.FIG['team'] = (team, 210, 126, 48, 118, 1.)
FIGURES = dict(man=('spear', 186, {'seed': 0}), archer=('archer', 176, {'seed': 0}), horse=('lance', 192, {}), elephant=('war', 206, {}), gun=('gun', 140, {}), sword=('swords', 182, {'seed': 0}), musket=('musket', 158, {}), chariot=('team', 190, {}))


def figures(out, px):
    """The row of the armies: every figure cut close, its lowest point is the foot line; _a red ochre, looks right, _b lapis, looks left. The number is its height in px."""
    for n, (f, tall, kw) in FIGURES.items():
        fn, w, h, ox, oy, k0 = F.FIG[f]; k = 1.6
        for go in (0, 1):          # once to measure, once to cut at the true size
            c = Cut(math.ceil(w * k) + 30, math.ceil(h * k) + 30, ox * k + 14, oy * k + 12, k0 * k); c.line = 1.1; fn(c, **kw); ys, xs = np.nonzero(c.M); k *= tall / ((ys.max() - ys.min()) / K + 4.4) if not go else 1
        swell(c, 13, 13 * k); d = outlined(c); c.H = np.where(c.M, c.H, -3).astype(np.float32); ys, xs = np.nonzero(d > 0); a = (slice(max(0, ys.min() - K), ys.max() + 1), slice(max(0, xs.min() - K), xs.max() + K))
        for t, e in (('red', '_a'), ('blue', '_b')):
            hh, pp, dd = c.H[a], c.P[a], d[a]
            if e == '_b': hh, pp, dd = hh[:, ::-1], pp[:, ::-1], dd[:, ::-1]
            pp = np.where(dd < 2.2, INK, pp); cast(old(hh, .7), tinted(hh, pp, t), dd, n + e, out, 'room', px)


def niches(out, px):
    """A window in the stone for a soldier's picture: two short posts, a round head with lotus petals, dark red ground. Five, each with other flowers in the corners."""
    w_, h_ = 164, 236
    for i in range(5):
        c = board(w_, h_); c.z = 0; c.lay(c.shape(('raw', [(5, 5), (w_ - 5, 5), (w_ - 5, h_ - 5), (5, h_ - 5)])), ROCK, 4, 4); arch = lambda r, y1: [(82 + r * cos(t), 82 + r * sin(t)) for t in np.linspace(pi, 2 * pi, 40)] + [(82 + r, y1), (82 - r, y1)]
        inner = c.shape(('raw', arch(52, 206))); w = c
        for k in range(17): a = pi + (k + .5) * pi / 17; petal(c, 82, 82, a, 52, 70, 13, PALE, 3.2, True, False)
        for x in (16, 148): slab_(c, x - 8, 86, x + 8, 206, PALE, 5, 4, 1); [c.cut([(x + q, 98), (x + q, 194)], .9, None, SHADE) for q in (-3, 3)]; slab_(c, x - 10, 82, x + 10, 92, PALE, 6, 3, 2)
        for x in (22, 142): (bloom, padleaf, bloom, bloom, padleaf)[i](c, *((x + (9 if x < 99 else -9), 33, -pi / 2 + (.75 if x < 99 else -.75) * -1, 18, (.9, 0, .1, .5, 0)[i]) if i not in (1, 4) else (x + (3 if x < 99 else -3), 29, .3, 14)))
        slab_(c, 8, 208, w_ - 8, 228, PALE, 6, 4, 1); beads(c, 14, w_ - 14, 218, 2.8); m = inner.m; H = c.H[inner.s]; P = c.P[inner.s]; e = nd.distance_transform_edt(m) / K; H[m] = (-4 - 16 * np.clip(e / 5, 0, 1))[m]; P[m] = GROUND_; c.M[inner.s] |= m
        C = stone(c.H, c.P, i * 9); X, Y = np.meshgrid((np.arange(c.nx) + .5) / K, (np.arange(c.ny) + .5) / K); deep = np.zeros(c.M.shape, np.float32); deep[inner.s] = np.clip(e / 8, 0, 1) * m; C = C * (1 - .72 * deep[..., None]) + np.array(lin('#4a1a10'), np.float32) * .72 * deep[..., None]; d = np.minimum(np.minimum(X, w_ - X), np.minimum(Y, h_ - Y)) - 6.5 + .4 * noise(c.M.shape, 11, i + 60) - 4 * np.clip(noise(c.M.shape, 14, i + 70) - 1.7, 0, 1); cast(old(c.H), C.astype(np.float32), d.astype(np.float32), 'niche%d' % (i + 1), out, 'room', px)


# ------------------------------------------------------------------ painted signs: pieces of an old wall
PAINT = ('#5c2216', '#2a130c', '#efe0bd', '#b2422a', '#d9a043', '#6d8054', '#7a4526', '#2f5688', '#a8683c', '#a59a84')          # ground, line, lime white, red ochre, yellow ochre, green earth, brown line, lapis, skin, grey
LAPIS, SKIN, GREY = ROCK, WORD, FAR
def s_wood(c):
    for x, y, a in ((-1, 26, 0), (3, 47, 1), (0, 68, 2)):
        for sx in ((-1, 1) if y < 50 else (0,)):
            X = x + sx * 23 if y < 30 else x + sx * 12 if y < 50 else x; r = 13
            c.limb([(X + 26, y + 9), (X, y)], [23, 25], SKIN, 4); c.cut([(X + 27, y + 15), (X + 8, y + 10)], 1.2); c.cut([(X + 28, y + 4), (X + 13, y)], 1.); c.disc(X, y, r, r, BODY, 3); [c.cut([(X + q * cos(t), y + q * sin(t)) for t in np.linspace(.3, 6.2, 14)], 1.1, None, SHADE) for q in (8.6, 4.6)]
def s_stone(c):
    def block_(x, y, w, h, col): c.poly([(x, y + h, 1), (x + 9, y + h + 9, 1), (x + w + 9, y + h + 9, 1), (x + w, y + h, 1)], PALE, 2, 2); c.poly([(x + w, y, 1), (x + w + 9, y + 9, 1), (x + w + 9, y + h + 9, 1), (x + w, y + h, 1)], SHADE, 2, 2); o = c.poly([(x, y, 1), (x + w, y, 1), (x + w, y + h, 1), (x, y + h, 1)], col, 3, 2); [c.cut([(x + w * q, y + h * .78), (x + w * q - 5, y + h * .3)], 1.2, o, SHADE) for q in (.25, .45, .65, .85)]
    block_(-46, 14, 40, 25, GREY); block_(-2, 14, 38, 25, GREY); block_(-26, 40, 42, 26, GREY)
def s_gold(c):
    [c.disc(x, y, 9.4, 9.4, BODY, 3) and c.pit(x, y, 2.6, None, SHADE) for x, y in ((-12, 72), (13, 73), (0, 79), (-3, 70), (22, 67), (-22, 66))]
    P = c.poly([(-20, 58, 1), (-38, 44), (-37, 24), (-18, 12, 1), (18, 12, 1), (37, 24), (38, 44), (20, 58, 1)], COL, 6, 20); c.limb([(-24, 62), (24, 62)], [8], COL, 4); c.rib([(-37, 41), (0, 35), (37, 41)], 2.4, PALE, P, 1, .3); c.rib([(-37, 27), (0, 20.5), (37, 27)], 2.4, PALE, P, 1, .3); [c.flower(x, 31 - 3 * (1 - (x / 30) ** 2), 6, 6, PALE, BODY, P, .6) for x in (-24, -8, 8, 24)]
    [(c.disc(x, 11, 9.4, 9.4, BODY, 3), c.pit(x, 11, 2.6, None, SHADE)) for x in (-40, 41)]
def s_food(c):
    for a, x in ((112, -8), (99, -3), (82, 3), (69, 9)):          # ears of rice
        u = rad(a); L = 74; tip = (x + L * cos(u), 38 + L * sin(u) * .86); c.limb([(x, 38), ((x + tip[0]) / 2, (38 + tip[1]) / 2 + 3), tip], [2.4], SEC, 2); s_ = 1 if a < 90 else -1
        for k in range(6): t = .52 + k * .10; px_, py_ = x + (tip[0] - x) * t, 38 + (tip[1] - 38) * t + 2; [c.leaf(px_, py_, a + q, 11, 5.6, BODY, None, 2, ink=.9) for q in (34, -34)]
    [(c.poly([(x - 11, 48), (x - 4, 60), (x + 8, 58), (x + 12, 46), (x, 38)], col, 4, 8), c.leaf(x - 2, 58, 130 if x < 0 else 50, 15, 6, SEC, INK)) for x, col in ((-24, BODY), (24, BODY), (0, COL))]
    B = c.poly([(-44, 42, 1), (44, 42, 1), (33, 20), (17, 11, 1), (-17, 11, 1), (-33, 20)], LAPIS, 5, 14); c.rib([(-42, 37.5), (42, 37.5)], 2.6, PALE, B, 1, .3); c.dots([(-33, 27), (0, 25), (33, 27)], 2, 8, PALE, B)
def s_soldiers(c):
    with c.at(17, 12, 0, .74): c.z = -3; F.spearman(c, 1)
    with c.at(-19, 12, 0, .74): c.z = -3; F.spearman(c, 2)
    with c.at(-3, 7, 0, .82): c.z = 4; F.shieldman(c, 0)
def s_buildings(c):
    c.poly([(-50, 10, 1), (50, 10, 1), (50, 17, 1), (-50, 17, 1)], GREY, 3, 2); c.poly([(-42, 17, 1), (42, 17, 1), (42, 51, 1), (-42, 51, 1)], INK, 1, 1)
    c.poly([(-13, 17, 1), (13, 17, 1), (13, 46, 1), (-13, 46, 1)], COL, 1.6, 1.4); c.cut([(0, 18), (0, 45)], 1.2)
    for x in (-38, -18, 18, 38): c.limb([(x, 18), (x, 49)], [6.6, 5.4], PALE, 3); c.limb([(x - 5, 49), (x + 5, 49)], [5], BODY, 3); c.limb([(x - 5, 19.4), (x + 5, 19.4)], [5], BODY, 3)
    c.poly([(-54, 51, 1), (54, 51, 1), (45, 64, 1), (-45, 64, 1)], COL, 4, 4); [c.cut([(x, 52), (x * .84, 63)], 1.1, None, SHADE) for x in range(-46, 50, 9)]
    c.poly([(-27, 64, 1), (27, 64, 1), (27, 80, 1), (-27, 80, 1)], PALE, 2, 2); [c.poly([(x - 5, 64, 1), (x + 5, 64, 1), (x + 5, 72), (x, 77), (x - 5, 72)], INK, 1, 1, ink=.6) for x in (-16, 0, 16)]
    c.poly([(-37, 80, 1), (37, 80, 1), (28, 91), (0, 98), (-28, 91)], COL, 5, 8); [c.cut([(x, 81), (x * .72, 93)], 1.1, None, SHADE) for x in range(-27, 30, 9)]; c.limb([(-20, 96), (0, 99), (20, 96)], [4], BODY, 2.4)
def s_improvements(c):
    c.poly([(-26, 10, 1), (26, 10, 1), (18, 24), (15, 34, 1), (-15, 34, 1), (-18, 24)], SKIN, 4, 6); c.poly([(-50, 47, 1), (-30, 36), (-20, 33, 1), (31, 33, 1), (33, 51, 1), (-30, 51, 1)], GREY, 5, 5); c.poly([(-30, 53), (-26, 58), (22, 58), (25, 53), (20, 52), (-26, 52)], COL, 3, 2.4); c.cut([(-24, 55), (18, 55)], 1.4, None, BODY)
    c.limb([(51, 74), (6, 84)], [6.4, 5.6], BODY, 3); c.poly([(-7, 66, 1), (10, 63, 1), (15, 91, 1), (12, 97), (0, 99, 1), (-3, 93, 1)], GREY, 5, 6); c.cut([(-5, 71), (10, 68)], 1.2)
    for a, L in ((160, 21), (140, 25), (28, 20), (178, 16)): c.limb([(-2 + 26 * cos(rad(a)), 60 + 12 * sin(rad(a))), (-2 + (26 + L) * cos(rad(a)), 60 + (12 + L) * sin(rad(a)))], [3, 1.4], BODY, 1.6)
def s_ages(c):
    """The ages: one lotus, from the bud to the full flower."""
    def up(x, h, s, st):
        c.limb([(x * .5, 16), (x * .82, 16 + h * .5), (x, 14 + h)], [4.4, 3.8], SEC, 3)
        with c.at(x, 14 + h):
            sp = .22 + 1.0 * st
            for b, L, w_, col in ((-1.35, .74, .4, SEC), (1.35, .74, .4, SEC), (-1.0, .98, .46, COL), (1.0, .98, .46, COL), (-.62, 1.06, .48, PALE), (.62, 1.06, .48, PALE), (-.28, 1.1, .46, COL), (.28, 1.1, .46, COL), (0, 1.14, .5, PALE)): c.leaf(0, 0, 90 + math.degrees(b * sp), L * s, w_ * s * 1.5, col, None, 3, ink=1.1)
    up(-38, 24, 23, .06); up(-10, 46, 29, .5); up(25, 48, 35, .95)
    for x in (-46, -12, 24, 47): c.disc(x, 15 + (x % 3), 17, 6, SEC, 3); c.cut([(x - 10, 15 + (x % 3)), (x + 10, 15 + (x % 3))], 1.1)
SIGNS = dict(wood=s_wood, stone=s_stone, gold=s_gold, food=s_food, soldiers=s_soldiers, buildings=s_buildings, improvements=s_improvements, ages=s_ages)


def signs(out, px):
    """Paint on lime plaster over clay, as in the halls of Ajanta: a brown line round flat earth colours, light in the middle of a form, cracks, flakes gone at the edge."""
    g_ = {'soldiers': SEC, 'ages': LAPIS, 'stone': COL, 'gold': SEC, 'wood': LAPIS, 'food': COL, 'buildings': SEC, 'improvements': LAPIS}
    for i, (n, fn) in enumerate(SIGNS.items()):
        w_ = 136; c = Cut(w_, w_, 68, 122); c.line = 1.5; fn(c); g = random.Random(i); q = lambda f, s: noise((w_ * K, w_ * K), f, s + i * 11); X, Y = np.meshgrid((np.arange(c.nx) + .5) / K - 68, (np.arange(c.ny) + .5) / K - 68); rr = np.hypot(X, Y); on = c.M & (rr < 60); pal = np.array([lin(v) for v in PAINT], np.float32); C = pal[c.P]; hh = np.where(on, c.H, 0)
        lift = np.clip((hh - nd.gaussian_filter(hh, 5 * K)) / 5, -1, 1); L = lambda v: np.array(lin(v), np.float32); mx = lambda C, a, to: C * (1 - a[..., None]) + to * a[..., None]; C = mx(C, on * (c.P != INK) * np.clip(lift * .5 + .06, 0, .35), L('#fff0cc')); C = mx(C, on * (c.P != INK) * np.clip(-lift * .5, 0, .4), L('#5a2a18'))
        base = L({SEC: '#53633f', COL: '#8a3420', LAPIS: '#28466e'}[g_[n]]); G_ = np.broadcast_to(base, C.shape) * (1 + .10 * q(14, 1) + .06 * q(3, 2))[..., None]
        for _ in range(26):          # small flowers strewn on the ground, as the painters did
            x, y = g.uniform(-50, 50), g.uniform(-50, 50)
            if math.hypot(x, y) < 48: r_ = np.hypot(X - x, Y - y); t = np.arctan2(Y - y, X - x); G_ = mx(G_, .55 * ((r_ < 3.4 * (.6 + .4 * np.cos(t * 5))) & ~on), L('#d9b98a'))
        near = nd.distance_transform_edt(~on) / K; G_ = mx(G_, .55 * np.exp(-near / 2.) * ~on, L('#24100a')); C = np.where(on[..., None], C, G_)
        C = np.where(((rr > 57) & (rr < 59.4))[..., None], L('#e9d5a8'), C); C = np.where((rr >= 59.4)[..., None], L('#7c2c1a') * (1 + .1 * q(6, 3))[..., None], C)
        crack = np.clip(1 - np.abs(q(26, 5)) / .035, 0, 1) * np.clip(q(40, 6) + .2, 0, 1); gone = np.clip((q(9, 7) + .5 * q(3, 8) - 2.0 + 1.3 * np.clip((rr - 48) / 16, 0, 1)) * 6, 0, 1); C = C * (1 + .06 * q(1.2, 9) + .08 * q(9, 10))[..., None]; C = mx(C, .75 * crack, L('#2c1a10')); C = mx(C, gone * .92, L('#cbb288') * 1.)
        d = 65.2 - rr + .8 * q(12, 12) - 2.5 * np.clip(q(10, 13) - 1.2, 0, 1.4); H = 3 + hh * .13 + .10 * q(1.2, 9) + .3 * q(20, 14) - 1.1 * gone - 1. * crack; cast(H.astype(np.float32), np.clip(C, 0, 1).astype(np.float32), d.astype(np.float32), 'sign_' + n, out, 'room', px)


def pack(out, px):
    """<out> holds the renders at 2 picture pixels per px. Into assets/account: name.webp (2x) and name_1x.webp, and the shadow the frame throws on the book."""
    to = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'account'); os.makedirs(to, exist_ok=True); names = sorted(f[:-4] for f in os.listdir(out) if f.endswith('.png') and f[:-4].split('_')[0].rstrip('12345') in ('frame', 'book', 'leaf', 'relief', 'niche', 'sign'))
    def small(im):
        a = np.asarray(im.convert('RGBA')).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; f = [np.asarray(Image.fromarray(a[..., i], 'F').resize(((im.width + 1) // 2, (im.height + 1) // 2), Image.LANCZOS)) for i in range(4)]; al = np.clip(f[3], 0, 255); c = np.stack(f[:3], -1) / np.maximum(al, 1)[..., None] * 255; b = np.stack([nd.gaussian_filter(c[..., i], .7) for i in range(3)], -1)
        return Image.fromarray(np.clip(np.concatenate([c + .5 * (c - b), al[..., None]], -1), 0, 255).astype(np.uint8))
    for n in names:
        im = Image.open(os.path.join(out, n + '.png')).convert('RGBA'); im = im.convert('RGB') if n.startswith('book') else im; q = 88 if n.startswith(('frame', 'book')) else 92; im.save(os.path.join(to, n + '.webp'), quality=q, method=6, alpha_quality=95); k = small(im); (k.convert('RGB') if n.startswith('book') else k).save(os.path.join(to, n + '_1x.webp'), quality=q + 4, method=6, alpha_quality=95)
    a = np.asarray(Image.open(os.path.join(out, 'frame_victory.png')).convert('RGBA').resize((W_, H_)))[..., 3] / 255.; sh = np.maximum(.60 * nd.shift(nd.gaussian_filter(a, 9), (9, 9)), .40 * nd.shift(nd.gaussian_filter(a, 26), (14, 14))); o = np.zeros((H_, W_, 4), np.uint8); o[..., :3] = (26, 12, 8); o[..., 3] = np.clip(sh * 255, 0, 255); o[:112, :, 3] = 0; o[1000:, :, 3] = 0; o[:, :126, 3] = 0; o[:, 1794:, 3] = 0; Image.fromarray(o).save(os.path.join(to, 'shadow.webp'), quality=90)


def deliver(out, px):
    """The files the page loads, from the renders at 2 picture pixels per px: name.webp for a page of 1920 x 1080, name_2x.webp. The frames carry the book; in a defeat its leaves stay light enough for ink."""
    to = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'account'); O = lambda n, m='RGBA': Image.open(os.path.join(out, n + '.png')).convert(m); has = lambda n: os.path.exists(os.path.join(out, n + '.png'))
    def small(im): a = np.asarray(im).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; f = [np.asarray(Image.fromarray(a[..., i], 'F').resize(((im.width + 1) // 2, (im.height + 1) // 2), Image.LANCZOS)) for i in range(4)]; al = np.clip(f[3], 0, 255); c = np.stack(f[:3], -1) / np.maximum(al, 1)[..., None] * 255; b = np.stack([nd.gaussian_filter(c[..., i], .7) for i in range(3)], -1); return Image.fromarray(np.clip(np.concatenate([c + .5 * (c - b), al[..., None]], -1), 0, 255).astype(np.uint8))
    def save(n, im): im.save(os.path.join(to, n + '_2x.webp'), quality=84, method=6, alpha_quality=95); small(im).save(os.path.join(to, n + '.webp'), quality=90, method=6, alpha_quality=95); print('file', n, im.size, flush=True)
    for n in [k + e for k in FIGURES for e in ('_a', '_b')] + ['title_won', 'title_lost', 'title_quiet'] + ['niche%d' % i for i in range(1, 6)]:
        if has(n): save(n, O(n))
    for n, mixed_, tone in (('won', 0., (1, 1, 1)), ('lost', .42, (.95, .95, .97)), ('quiet', .12, (.97, .97, .97))):
        if not has('stone_' + n): continue
        st = O('stone_' + n); day, dusk = (np.asarray(O(b, 'RGB')).astype(np.float32) for b in ('book', 'book_dusk')); b = Image.fromarray(np.clip((day * (1 - mixed_) + dusk * mixed_) * tone, 0, 255).astype(np.uint8)).convert('RGBA'); pg = Image.new('RGBA', st.size, (0, 0, 0, 0)); pg.paste(b, (260, 220)); a = np.asarray(st)[..., 3] / 255.
        sh = np.maximum(.60 * nd.shift(nd.gaussian_filter(a[::2, ::2], 9), (9, 9)), .40 * nd.shift(nd.gaussian_filter(a[::2, ::2], 26), (14, 14))); sh = Image.fromarray(np.clip(sh * 255, 0, 255).astype(np.uint8)).resize(st.size, Image.BILINEAR); dark = Image.new('RGBA', st.size, (26, 12, 8, 255)); dark.putalpha(Image.fromarray(np.minimum(np.asarray(sh), np.asarray(pg)[..., 3]))); pg.alpha_composite(dark); pg.alpha_composite(st); save('frame_' + n, pg)


def draft(out, px):
    """How it may stand on the page: both versions at half size, and below them every loose piece. No words: those come from the game."""
    A_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'account'); I = lambda n: Image.open(os.path.join(A_, n + ('' if n == 'shadow' else '_1x') + '.webp')).convert('RGBA'); sheet = Image.new('RGBA', (1920, 1010), (38, 30, 26, 255)); names = list(RELIEF)
    def fit(i, h): return i.resize((round(i.width * h / i.height), h), Image.LANCZOS)
    for v in (0, 1):
        pg = Image.new('RGBA', (W_, H_), (24, 18, 16, 255)); b = I('book_dusk' if v else 'book')
        def lay_(i, x, y):
            if v and i.width < 400: i = Image.fromarray((np.asarray(i) * (.70, .70, .80, 1)).astype(np.uint8))
            pg.alpha_composite(i, (int(x), int(y)))
        lay_(b, 130, 110)
        for k in range(5): n = I('niche%d' % (k + 1)); lay_(n, 392 + k * 236, 143); m = fit(I('relief_%s_red' % names[k]), 124 if k < 2 else 100 if k < 4 else 80); lay_(m, 392 + k * 236 + 100 - m.width / 2, 143 + 200 - m.height)
        for k in range(5):
            a, c_ = (fit(I('relief_%s_%s' % (names[k], t)), 104 if k != 4 else 82) for t in ('red', 'blue')); y = 484 + (k // 2) * 120 if 0 else 484; x = 350 + k * 250
            lay_(a, x + 55 - a.width / 2, y - a.height); lay_(c_, x + 175 - c_.width / 2, y - c_.height)
        for k, n in enumerate(SIGNS): lay_(fit(I('sign_' + n), 104), 330 + (k % 4) * 340, 502 + 240 * (k // 4))
        pg.alpha_composite(I('shadow')); pg.alpha_composite(I('frame_defeat' if v else 'frame_victory')); pg.convert('RGB').save(os.path.join(out, 'page%d.png' % v)); sheet.alpha_composite(pg.resize((960, 540), Image.LANCZOS), (960 * v, 0))
    x = 16
    for k in range(5):
        for j, t in enumerate(('red', 'blue')): i = fit(I('relief_%s_%s' % (names[k], t)), 200 if k < 4 else 140); i = i.resize((round(i.width * .98), round(i.height * .98))); sheet.alpha_composite(i, (x + 95 - i.width // 2, 560 + j * 215 + 200 - i.height))
        x += 172
    for k, n in enumerate(SIGNS): sheet.alpha_composite(I('sign_' + n), (900 + k % 4 * 140 + 10, 560 + k // 4 * 145))
    for k in range(5): sheet.alpha_composite(fit(I('niche%d' % (k + 1)), 150), (900 + 10 + k * 134, 850))
    sheet.alpha_composite(I('book').crop((20, 0, 420, 270)), (1488, 560)); sheet.convert('RGB').save(os.path.join(out, 'account-draft.png'))


PARTS = {'draft': draft, 'won': lambda o, p: do_frame(o, 'stone_won', 'day', True, p), 'lost': lambda o, p: do_frame(o, 'stone_lost', 'dusk', False, p), 'quiet': lambda o, p: do_frame(o, 'stone_quiet', 'still', False, p),
         'titles': lambda o, p: [title(o, p, *q) for q in (('title_won', 'Victory', 'day', 'gold'), ('title_lost', 'Defeat', 'dusk', 'dull'), ('title_quiet', 'The battle is over', 'still', 'bare'))], 'figures': lambda o, p: figures(o, p), 'look': lambda o, p: look(o), 'book': lambda o, p: book(o, p), 'book_dusk': lambda o, p: book(o, p, 'eve'), 'pack': pack, 'deliver': deliver, 'leaves': lambda o, p: leaves(o, p), 'reliefs': lambda o, p: reliefs(o, p), 'niches': lambda o, p: niches(o, p), 'signs': lambda o, p: signs(o, p)}
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); PXS = float(os.environ.get('PX', 1)); import account_frame as me_
    [me_.PARTS[n](out, PXS) for n in sys.argv[2].split(',')]
