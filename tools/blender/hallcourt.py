"""The Royal Hall as a compound, the "sabha with court" (the owner's choice of 26 December): the hall the game has had stays as the middle,
one tile further back; an open wing comes forward on each side of a paved forecourt, and a gateway stands before it between two banner stands.
Sources in docs/buildings/royalhall.md.

    python3 tools/blender/hallcourt.py <outdir> sabha | sabha_a2 | sabha_a3 | sabha_a4      the picture (FALL=1: the fall)
    FRONT=1 python3 tools/blender/hallcourt.py <outdir> sabha_a3                              <name>_front.png: which pixels stand before somebody in the court
    rise.py, hurt.py, grow.py and soak.py know these names too.

The plot is 6 x 6 tiles. Built on: the hall (4 x 4 at the back, in the middle), the two wings (1 x 4 at each side, forward), a banner stand at each
front corner of the court. Open ground to walk on: the court, 4 x 1 before the stairs and 2 x 1 under the gateway. The two back corners are not ours.
Every part is made with the pieces of its own age (bld_hall, age2, age3, age4). No shrine, no image, no animal.
Units as in kit.py; the front is -Y, the right side +X.

The front picture: red the right wing, green the banner stands with the gate piers, blue the beam and roof of the gateway. js draws these parts of
whatever picture the hall shows once more after the people in the court, each at its own depth.
"""
import os
from kit import *
import bld_hall as H, bld_military as M
from core import WHAT, OUT, TMP
import core
core.SS = int(os.environ.get('SS', core.SS))      # SS=2: a draft that needs less memory

JAR = lambda: mat('#b9764a', .8, noise=.2, scale=12)


def moved(fn, dx, dy):
    """Builds fn and moves all of it."""
    old = set(bpy.data.objects); fn()
    for o in bpy.data.objects:
        if o not in old and o.parent is None: o.location.x += dx; o.location.y += dy


# ------------------------------------------------------------------ the pieces of each age
class Gram:
    """Mud, timber posts and thatch."""
    def __init__(s): s.B = H.Blocks(); s.town = H.town; s.steps = H.STONE
    def done(s): s.B.done()
    def pave(s, x0, x1, y0, y1): box(x1 - x0, y1 - y0, .016, ((x0 + x1) / 2, (y0 + y1) / 2, .008), mat('#b4703e', 1, noise=.24, scale=5)); H.kerb(s.B, (x1 - x0) / 2 + .06, (y1 - y0) / 2 + .06, .06, .12, (x0 + x1) / 2, (y0 + y1) / 2)
    def plinth(s, x0, x1, y0, y1, h):
        box(x1 - x0, y1 - y0, h, ((x0 + x1) / 2, (y0 + y1) / 2, h / 2), H.MUD()); n = max(1, round(h / .085))
        H.bricks(s.B, x0 - .03, y0 - .03, x1 + .03, y0 - .03, 0, n, .19, h / n, .12); H.bricks(s.B, x1 + .03, y0 - .03, x1 + .03, y1 + .03, 0, n, .19, h / n, .12); box(x1 - x0 + .14, y1 - y0 + .14, .06, ((x0 + x1) / 2, (y0 + y1) / 2, h - .03), H.TIMB())
    def block(s, x0, x1, y0, y1, z0, z1):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; box(x1 - x0, y1 - y0, z1 - z0, (cx, cy, (z0 + z1) / 2), H.MUD()); box(x1 - x0 + .03, y1 - y0 + .03, .22, (cx, cy, z0 + .11), H.RED()); box(x1 - x0 + .04, y1 - y0 + .04, .03, (cx, cy, z0 + .235), mat('#f6ecd6', .9))
        for x in (x0, x1):
            for y in (y0, y1): box(.10, .10, z1 - z0, (x, y, (z0 + z1) / 2), H.WOOD2())
        box(x1 - x0 + .14, y1 - y0 + .14, .08, (cx, cy, z1), H.TIMB())
    def pillar(s, x, y, z0, z1): H.pillar(x, y, z0, z1, .06)
    def beam(s, x0, y0, x1, y1, z, t=.10): box(abs(x1 - x0) + t, abs(y1 - y0) + t, t, ((x0 + x1) / 2, (y0 + y1) / 2, z), H.WOOD2())
    vault = staticmethod(H.vault); canopy = staticmethod(H.canopy)
    def deck(s, x0, x1, y0, y1, z):
        """A floor to stand on over a range, with the awning of the age round it. Returns its top."""
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; s.canopy(cx, cy, (x1 - x0) / 2 + .20, (y1 - y0) / 2 + .20, z - .08, .30, .30); box(x1 - x0 - .12, y1 - y0 - .12, .08, (cx, cy, z + .24), H.TIMB()); return z + .28
    def kiosk(s, x, y, r, z, h=.62):
        """The open room on top: four posts, beams, a small roof."""
        for a in (-r, r):
            for b in (-r, r): s.pillar(x + a, y + b, z, z + h)
        for q in (-r, r): s.beam(x - r, y + q, x + r, y + q, z + h + .04, .08); s.beam(x + q, y - r, x + q, y + r, z + h + .04, .08)
        s.cap(x, y, r + .04, z + h + .10, .58)
    def roof(s, x0, x1, y0, y1, z, axis='y', h=None):
        if axis == 'y': W = (x1 - x0) / 2 + .16; s.vault(((x0 + x1) / 2, y1 + .06, z), -90, 0, y1 - y0 + .22, W, h or W * .95, 4, pots=2, ps=.05, detail=1)
        else: W = (y1 - y0) / 2 + .16; s.vault((x0 - .06, (y0 + y1) / 2, z), 0, 0, x1 - x0 + .22, W, h or W * .95, 4, pots=2, ps=.05, detail=1)
    def cap(s, x, y, r, z, h):
        H.straw(lambda q, t: Vector((x + (r + .16) * (1 - q * .96) * math.cos(H.PI2 * t), y + (r + .16) * (1 - q * .96) * math.sin(H.PI2 * t), z - .08 + (h + .08) * q)), 5); H.finial(x, y, z + h - .03, .07)
    def rail(s, x0, y0, x1, y1, z, h=.30): H.rail(x0, y0, x1, y1, z, h)
    def hole(s, x, y, z, side, w, h):
        f = (lambda a, b, c: (a, b, c)) if side == 'S' else (lambda a, b, c: (b, a, c)); box(*f(w + .09, .07, h + .09), (x, y, z + h / 2), H.TIMB()); box(*f(w, .08, h), (x, y, z + h / 2), H.DARK())
    def door(s, x, y, z, side): s.hole(x, y, z, side, .40, .98)
    def window(s, x, y, z, side): s.hole(x, y, z - .18, side, .26, .36)
    def stone(s): return H.STONE()


class Nagar(Gram):
    """Burnt brick, polished stone pillars, lacquered timber and tiles."""
    def __init__(s):
        import age2 as T; s.T = T; s.B = H.Blocks(); s.town = T.town; s.vault = T.vault; s.canopy = T.canopy
    def pave(s, x0, x1, y0, y1): box(x1 - x0, y1 - y0, .016, ((x0 + x1) / 2, (y0 + y1) / 2, .008), mat('#a87a56', 1, noise=.16, scale=5)); H.kerb(s.B, (x1 - x0) / 2 + .04, (y1 - y0) / 2 + .04, .06, .09, (x0 + x1) / 2, (y0 + y1) / 2, cols=s.T.SAND); s.T.pave(s.B, x0 + .04, x1 - .04, y0 + .04, y1 - .04)
    def plinth(s, x0, x1, y0, y1, h): T = s.T; T.brick_wall(s.B, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + .03, (y1 - y0) / 2 + .03, .02, h - .05); box(x1 - x0 + .14, y1 - y0 + .14, .07, ((x0 + x1) / 2, (y0 + y1) / 2, h - .03), T.STONEW())
    def block(s, x0, x1, y0, y1, z0, z1):
        T = s.T; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; m = z0 + (z1 - z0) * .42; T.brick_wall(s.B, cx, cy, (x1 - x0) / 2, (y1 - y0) / 2, z0, m); box(x1 - x0 - .02, y1 - y0 - .02, z1 - m, (cx, cy, (m + z1) / 2), T.WHITEW()); box(x1 - x0 + .04, y1 - y0 + .04, .04, (cx, cy, m), T.STONEW()); box(x1 - x0 + .12, y1 - y0 + .12, .09, (cx, cy, z1), T.LACQ())
    def pillar(s, x, y, z0, z1): s.T.column(x, y, z0, z1, .06)
    def beam(s, x0, y0, x1, y1, z, t=.11): box(abs(x1 - x0) + t, abs(y1 - y0) + t, t, ((x0 + x1) / 2, (y0 + y1) / 2, z), s.T.LACQ())
    def cap(s, x, y, r, z, h): s.T.hip(x, y, r + .16, r + .16, 0, z, z + h, 4, small=True); H.finial(x, y, z + h - .02, .065)
    def rail(s, x0, y0, x1, y1, z, h=.28): s.T.balcony(x0, y0, x1, y1, z, h)
    def door(s, x, y, z, side): s.T.door(x, y, z, side, .40, .98)
    def window(s, x, y, z, side): s.T.window(x, y, z, side, .24, .34)
    def stone(s): return s.T.STONED()


class Kila(Gram):
    """Cut granite and sandstone."""
    def __init__(s):
        import age3 as T; s.T = T; s.S = T.Stone(); s.town = T.town; s.base, s.body, s.top, s.pale = T.GRAN, T.SAND, T.SLAB, T.PALE
    def done(s): s.S.done()
    def pave(s, x0, x1, y0, y1): box(x1 - x0, y1 - y0, .016, ((x0 + x1) / 2, (y0 + y1) / 2, .008), mat('#b08a5c', 1, noise=.18, scale=5)); s.S.course((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + .02, (y1 - y0) / 2 + .02, [(0, 0), (0, .05), (-.02, .065)], s.base, .36, .10); s.T.flat(s.S, x0, x1, y0, y1, .035, s.base, .32)
    def plinth(s, x0, x1, y0, y1, h): s.T.plinth(s.S, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + .05, (y1 - y0) / 2 + .05, .03, h - .03, s.base, teeth=False)
    def block(s, x0, x1, y0, y1, z0, z1): s.S.wall((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, z0, z1, s.body)
    def pillar(s, x, y, z0, z1): s.T.column(s.S, x, y, z0, z1, .058)
    def beam(s, x0, y0, x1, y1, z, t=.11): s.S.add((x0 + x1) / 2, (y0 + y1) / 2, z, abs(x1 - x0) + t, abs(y1 - y0) + t, t, s.body)
    def roof(s, *a, **k): return s.wingroof(*a, **k)
    def wingroof(s, x0, x1, y0, y1, z, axis='y', h=None):      # under this name rise.py knows it for a roof, which comes last
        T = s.T; cx, cy, X, Y = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; t = T.eave(s.S, cx, cy, X, Y, z, .18, .13, kud=.40, r=.045); T.flat(s.S, x0, x1, y0, y1, t, s.top, .30)
        if h != 0: L, W = (Y, X) if axis == 'y' else (X, Y); T.barrel(s.S, cx, cy, t + .02, L - .16, W * .62, h or W * .62, axis, s.top, 2, .05)
        return t
    def deck(s, x0, x1, y0, y1, z): return s.roof(x0, x1, y0, y1, z, 'x', 0)
    def kiosk(s, x, y, r, z, h=.62): s.T.pavilion(s.S, x, y, z, r, h, h * .85, s.body)
    def rail(s, x0, y0, x1, y1, z, h=.28): s.T.seat(s.S, x0, y0, x1, y1, z, h)
    def door(s, x, y, z, side): s.T.door(s.S, x, y, z, side, .40, .94, leaf=False)
    def window(s, x, y, z, side): s.T.screen(s.S, x, y, z, side, .26, .34)
    def stone(s): return mat(s.base[0], .9, noise=.14, scale=9)


class Shahi(Kila):
    """Red sandstone lined with white marble; flat roofs with deep eaves, merlons and kiosks."""
    def __init__(s):
        import age4 as T; s.T4 = T; s.T = T.T3; s.S = T.Stone(); s.town = T.town; s.base, s.body, s.top, s.pale = T.ROSE, T.RED, T.ROSE, T.MARB
    def plinth(s, x0, x1, y0, y1, h): s.T4.mplinth(s.S, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + .05, (y1 - y0) / 2 + .05, .03, h - .03, niche=.30)
    def block(s, x0, x1, y0, y1, z0, z1): cx, cy, X, Y = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; s.S.wall(cx, cy, X, Y, z0, z1, s.body); s.T4.inlay(s.S, cx, cy, X, Y, z1 - .11, .09)
    def pillar(s, x, y, z0, z1): s.T.column(s.S, x, y, z0, z1, .05, 'xy', s.body)
    def wingroof(s, x0, x1, y0, y1, z, axis='y', h=None):
        T = s.T4; cx, cy, X, Y = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; t = T.chhajja(s.S, cx, cy, X, Y, z + .08, .20, .09, br=.28, bh=.18); s.S.course(cx, cy, X, Y, [(0, z), (0, z + .09)], s.body, .3); s.T.flat(s.S, x0, x1, y0, y1, t, s.top, .28)
        T.parapet(s.S, cx, cy, X - .04, Y - .04, t + .01, w=.16, h=.17, t=.07)
        if h != 0: r = min(X, Y) * .46; e = (0, -(Y - r - .10)) if axis == 'y' else (X - r - .10, 0); T.chhatri(s.S, cx + e[0], cy + e[1], t + .02, r, r * 2.0, r * 1.4, pr=.024)
        return t
    def kiosk(s, x, y, r, z, h=.62): s.T4.chhatri(s.S, x, y, z, r, h, r * 1.5, rail=.12, pr=.026)
    def rail(s, x0, y0, x1, y1, z, h=.24): s.T4.merlons(s.S, (x0, y0), (x1, y1), z, w=.17, h=.18, t=.07)
    def door(s, x, y, z, side): s.T4.arch(s.S, s.T4.P4(side, x, y), 0, z, .40, .92, .58, 1.06, .05, 'dark')
    def window(s, x, y, z, side): s.T4.arch(s.S, s.T4.P4(side, x, y), 0, z - .30, .28, .58, .40, .70, .05, 'jali')
    def stone(s): return mat(s.T4.MARB[0], .5, noise=.08, scale=7)


KITS = {1: Gram, 2: Nagar, 3: Kila, 4: Shahi}



def spread(a, b, step=.56): n = max(1, round((b - a) / step)); return [a + (b - a) * i / n for i in range(n + 1)]


def colonnade(k, x0, x1, y0, y1, F, h, q, inset=.10, rail=True):
    """The pillars of an open wing with their beams: all round, but not along the side that nobody sees. q: -1 the left wing, 1 the right. Returns the height of the beams."""
    a, b, c, d = x0 + inset, x1 - inset, y0 + inset, y1 - inset; top = F + h; ys = spread(c, d)
    for y in ys: k.pillar(b, y, F, top); k.pillar(a, y, F, top)
    for y in (c, d): k.beam(a, y, b, y, top + .05)
    for x in (a, b): k.beam(x, c, x, d, top + .05)
    if rail and q > 0: k.rail(b, c, b, d, F)        # towards the town; the court side stays open
    return top


def cloths(k, x, y0, y1, z, n=2, w=.30, h=.52):
    """The owner's cloths along a face that looks to +X."""
    for i in range(n): H.cloth(x, y0 + (y1 - y0) * (i + .5) / n, z, w, h, 'y', tail=.13)


# each age builds its wing in its own way: (x0, x1, y0, y1) the tile strip, q the side
def wing1(k, x0, x1, y0, y1, q):
    """Gram: an open veranda of timber posts under thatch, with benches, grain jars and baskets."""
    F = .26; k.plinth(x0, x1, y0, y1, F); top = colonnade(k, x0, x1, y0, y1, F, 1.0, q); k.roof(x0, x1, y0, y1, top + .10, 'y')
    xo = x0 + .30 if q < 0 else x1 - .34      # along the outer side
    for n, y in enumerate(spread(y0 + .45, y1 - .45, .62)):
        if n % 3 == 1: box(.20, .50, .05, (xo, y, F + .22), H.WOOD()); box(.05, .05, .20, (xo, y - .2, F + .10), H.WOOD2()); box(.05, .05, .20, (xo, y + .2, F + .10), H.WOOD2())
        else: r = .12 + .03 * (n % 2); ball(r, JAR(), None, (xo, y, F + r * 1.1), (1, 1, 1.18), seg=12); ball(r * .55, H.DARK(), None, (xo, y, F + r * 2.1), (1, 1, .25), seg=10)
    H.cloth((x0 + x1) / 2, y0 - .04, top + .02, .34, .50, tail=.14)
    if q > 0: cloths(k, x1 + .03, y0, y1, top + .02, 2)


def wing2(k, x0, x1, y0, y1, q):
    """Nagar: a range of burnt brick along the outer side, a pillared walk along the court, one tiled roof over both."""
    F = .28; k.plinth(x0, x1, y0, y1, F); h = 1.08; top = F + h; w = .40
    a, b = (x0 + .06, x0 + .06 + w) if q < 0 else (x1 - .06 - w, x1 - .06); k.block(a, b, y0 + .08, y1 - .08, F, top); k.window((a + b) / 2, y0 + .08, F + .70, 'S')
    if q > 0:
        for y in spread(y0 + .50, y1 - .50, .95): k.window(b, y, F + .70, 'E')
        cloths(k, b + .05, y0 + .5, y1 - .5, top - .06, 3, .26, .46)
    xp = x1 - .12 if q < 0 else x0 + .12
    for y in spread(y0 + .12, y1 - .12): k.pillar(xp, y, F, top)
    k.beam(xp, y0 + .12, xp, y1 - .12, top + .05); k.beam(x0 + .10, y0 + .12, x1 - .10, y0 + .12, top + .05); k.roof(x0, x1, y0, y1, top + .10, 'y'); H.cloth(xp, y0 - .03, top, .26, .46, tail=.12)


def wing3(k, x0, x1, y0, y1, q):
    """Kila: an open colonnade of cut stone under a rolled eave, with a seat wall; at the front end a small pavilion on the roof over a balcony slab."""
    T, S = k.T, k.S; F = .32; k.plinth(x0, x1, y0, y1, F); top = colonnade(k, x0, x1, y0, y1, F, 1.02, q, rail=False); cx = (x0 + x1) / 2
    if q > 0: T.seat(S, x1 - .10, y0 + .10, x1 - .10, y1 - .10, F, .26)
    t = k.roof(x0, x1, y0, y1, top + .10, 'y', 0); T.merlons(S, (x0 + .06, y0 + .04), (x1 - .06, y0 + .04), t)
    if q > 0: T.merlons(S, (x1 - .04, y0 + .06), (x1 - .04, y1 - .06), t)
    S.add(cx, y0 - .10, F + .62, x1 - x0 - .24, .22, .06, k.body); T.seat(S, x0 + .16, y0 - .18, x1 - .16, y0 - .18, F + .65, .22)       # the balcony at the wing end
    T.pavilion(S, cx, y0 + .46, t + .02, .26, .50, .44, k.body); T.barrel(S, cx, (y0 + y1) / 2 + .5, t + .02, (y1 - y0) / 2 - .9, .24, .22, 'y', k.top, 2, .05)
    H.cloth(cx, y0 - .22, F + .60, .30, .44, tail=.12)
    if q > 0: cloths(k, x1 + .04, y0 + .3, y1 - .3, top + .04, 3, .26, .44)


def wing4(k, x0, x1, y0, y1, q):
    """Shahi: an arcade of cusped arches in red stone lined with marble, a deep eave, merlons, and a small domed kiosk at the end."""
    T, S = k.T4, k.S; F = .30; k.plinth(x0, x1, y0, y1, F); top = F + 1.10; a, b, c, d = x0 + .10, x1 - .10, y0 + .10, y1 - .10
    T.arcade(S, (a, c), (b, c), 1, F, top, rail=0); T.arcade(S, (b, c), (b, d), 5, F, top, rail=.20 if q > 0 else 0)
    if q > 0: T.arcade(S, (a, d), (a, c), 5, F, top)
    for y in (c, d): k.beam(a, y, b, y, top + .03, .10)
    k.roof(x0, x1, y0, y1, top + .04, 'y')
    if q > 0: cloths(k, x1 + .06, y0 + .4, y1 - .4, top - .02, 2, .28, .46)
    H.cloth((x0 + x1) / 2, y0 - .05, top - .04, .26, .40, tail=.12)


def stand(k, age, q, y0=-2.92, y1=-2.08):
    """The banner stand at a front corner of the court: a low platform with a rail, and the owner's banner on a mast."""
    x0, x1 = sorted((q * 1.40, q * 1.95)); h = .20; k.plinth(x0, x1, y0, y1, h); x = (x0 + x1) / 2
    k.rail(x0, y0, x1, y0, h, .24); M.banner(x, (y0 + y1) / 2 + .10, 2.25, .44, .90, foot=False)
    if age == 1:
        for n, (dx, dy) in enumerate(((-.12, -.22), (.13, -.16))): r = .10 + .02 * n; ball(r, JAR(), None, (x + dx, (y0 + y1) / 2 + dy, h + r * 1.1), (1, 1, 1.15), seg=10)
    elif age == 2: H.bud(x, y0 + .12, h + .26, .06)
    else: k.T.lamp(x + .02, y0 + .22, h, .50)


GATE = (1.86, 1.80, 2.46, 1.90)       # how high the piers are in each age. Kila: tall, so that the head passes above the stone elephant beside the stairs
PX, PY, PR = 1.18, -2.72, .17       # the gate piers: where, and half their thickness. Between them two tiles stay open


def pier(k, age, q):
    """One side of the gateway."""
    x = q * PX; h = GATE[age - 1]
    if age == 1:
        box(.26, .26, .12, (x, PY, .06), k.stone()); k.pillar(x, PY, .10, h + .34); box(.07, .07, h * .9, (x + q * .16, PY, h * .45), H.WOOD2())
    else:
        k.plinth(x - PR - .03, x + PR + .03, PY - PR - .03, PY + PR + .03, .14); k.block(x - PR, x + PR, PY - PR, PY + PR, .12, h)
        if age == 3: k.S.add(x, PY, h + .04, 2 * PR + .12, 2 * PR + .12, .08, k.pale)
    H.cloth(x, PY - PR - .03, h - .16, .24, .62, tail=.14)
    return h


def wingroof(fn): return fn()       # what is built under this name, rise.py takes for a roof: it comes last


def lintel(k, age): return wingroof(lambda: head(k, age)) if age > 2 else head(k, age)


def head(k, age):
    """What the gateway carries across: in the Gram Age three timber beams under a ridge of thatch; later a heavier head."""
    h = GATE[age - 1]; x0, x1 = -PX - PR - .16, PX + PR + .16
    if age == 1:
        for n, z in enumerate((h - .20, h + .06, h + .30)): k.beam(x0 + n * .05 - .10, PY, x1 - n * .05 + .10, PY, z, .09)
        for x in (-.55, 0, .55): box(.06, .06, .50, (x, PY, h + .05), H.WOOD2())
        k.roof(x0 - .06, x1 + .06, PY - .24, PY + .24, h + .36, 'x', .42); H.cloth(0, PY - .07, h - .26, .50, .40, tail=.14)      # a broad ridge of thatch, to be seen from afar
    elif age == 2:
        k.beam(x0, PY - .10, x1, PY - .10, h + .05, .12); k.beam(x0, PY + .10, x1, PY + .10, h + .05, .12); k.beam(x0 - .08, PY, x1 + .08, PY, h + .17, .10)
        k.roof(x0 + .02, x1 - .02, PY - .20, PY + .20, h + .25, 'x', .30); H.cloth(0, PY - .12, h - .02, .50, .40, tail=.14)
    elif age == 3:
        T, S = k.T, k.S; S.add(0, PY, h + .10, x1 - x0 - .10, 2 * PR - .04, .12, k.body); t = T.eave(S, 0, PY, (x1 - x0) / 2 - .06, PR, h + .16, .12, .09, kud=.34, r=.035); T.flat(S, x0 + .06, x1 - .06, PY - PR + .03, PY + PR - .03, t, k.top, .30)
        for q in (-1, 1): T.dome(S, q * PX, PY, t + .01, .15, .22)
        H.cloth(0, PY - PR - .02, h + .04, .50, .36, tail=.12)
    else:
        T, S = k.T4, k.S; T.arcade(S, (-PX + PR, PY), (PX - PR, PY), 1, 1.05, h + .16, d=.26, ends=(False, False), spring=.02); t = T.chhajja(S, 0, PY, (x1 - x0) / 2 - .08, PR + .02, h + .18, .16, .08, br=.26, bh=.14)
        k.T.flat(S, x0 + .08, x1 - .08, PY - PR, PY + PR, t, k.top, .28); T.merlons(S, (x0 + .12, PY - PR + .02), (x1 - .12, PY - PR + .02), t + .01, w=.16, h=.17, t=.07)
        for q in (-1, 1): T.chhatri(S, q * PX, PY, t + .02, .15, .30, .22, pr=.022)


WING = {1: wing1, 2: wing2, 3: wing3, 4: wing4}
PARTS = {'wing': (1, 0, 0), 'stand': (0, 1, 0), 'head': (0, 0, 1)}


def part(age, tag, fn):
    """Builds one part with pieces of its own, and marks every object of it."""
    old = set(bpy.data.objects); k = KITS[age](); fn(k); k.done()
    for o in bpy.data.objects:
        if o not in old: o['part'] = tag


def sabha(age):
    W = WING[age]
    def back(k):
        moved(k.town, 0, 1); k.pave(-1.97, 1.97, -2.95, -.99); W(k, -2.95, -2.05, -2.92, .92, -1)
    def stands(k):
        for q in (-1, 1): stand(k, age, q); pier(k, age, q)
    part(age, 'back', back); part(age, 'wing', lambda k: W(k, 2.05, 2.95, -2.92, .92, 1)); part(age, 'stand', stands); part(age, 'head', lambda k: lintel(k, age))


# The tiles of the plot, for the game and the tests: rows from the back to the front, '#' built on, '.' open court, ' ' not ours.
PLAN = (' #### ', ' #### ', '######', '######', '#....#', '##..##')
NAMES = {'sabha': 1, 'sabha_a2': 2, 'sabha_a3': 3, 'sabha_a4': 4}
THINGS = {n: dict(fn=(lambda a=a: sabha(a)), size=6, up=300 + (0, 50, 50, 90)[a - 1], side=340, colours=110) for n, a in NAMES.items()}


def front():
    """FRONT=1: the parts that stand before the court, as a picture of the same frame: <name>_front.png."""
    t = THINGS[WHAT]; core.rnd.seed(t.get('seed', 4)); n = t['size']; W = int(n * 64 + t['side']); W += W % 2; up = t['up']; Hh = int(up + n * 16 + 40); Hh += Hh % 2; W, Hh, AX, AY = fit(W, Hh, W // 2 - 14, int(up))
    g = scene(W, Hh, AX, AY); s = bpy.context.scene; s.render.threads_mode = 'FIXED'; s.render.threads = 1; t['fn'](); g.hide_render = True; s.cycles.samples = 1; mats = {}
    for tag, c in PARTS.items():
        m = bpy.data.materials.new('part_' + tag); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); o, e = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); m.node_tree.links.new(e.outputs[0], o.inputs[0]); mats[tag] = m
    for o in bpy.data.objects:
        if o.type in ('LIGHT', 'CAMERA') or o == g: continue
        m = mats.get(o.get('part'))
        if m is None or not hasattr(o.data, 'materials'): o.is_holdout = True; continue
        if o.data.users > 1: o.data = o.data.copy()
        o.data.materials.clear(); o.data.materials.append(m)
        if hasattr(o.data, 'polygons'):
            for p in o.data.polygons: p.material_index = 0
    a = shot(W, Hh); SS = core.SS; a = a.reshape(Hh, SS, W, SS, 4).mean((1, 3)); on = a[..., 3] > 127; k = a[..., :3].argmax(-1); out = np.zeros((Hh, W, 4), np.uint8)
    for i in range(3): out[on & (k == i), i] = 255; out[on & (k == i), 3] = 255
    b = Image.fromarray(out).getchannel('A').getbbox(); im = Image.fromarray(out).crop(b); save_png(im, os.path.join(OUT, WHAT + '_front.png'))
    json.dump({'group': 'fronts', 'entry': {'file': WHAT + '_front.png', 'pixel': DENS, 'w': im.width, 'h': im.height, 'ax': AX - b[0], 'ay': AY - b[1]}}, open(os.path.join(OUT, WHAT + '_front.json'), 'w')); print('done', WHAT + '_front', im.size)
    if os.path.exists(TMP): os.remove(TMP)


if __name__ == '__main__':
    if WHAT not in THINGS: sys.exit(__doc__)
    if os.environ.get('FRONT'): front()
    else:
        run(THINGS)       # then the loose specks of shadow go, as age4.py does it: on so large a plot they reach the edge of the frame ("CLIPPED")
        import age4; f = os.path.join(OUT, WHAT + ('_fall' if os.environ.get('FALL') else '')); age4.calm(f + '.png')
        if not os.environ.get('FALL'):      # the frame is cut to what is left
            im = Image.open(f + '.png').convert('RGBA'); b = im.getchannel('A').getbbox(); j = json.load(open(f + '.json')); e = j['entry']
            if b != (0, 0, im.width, im.height): im = im.crop(b); save_png(im, f + '.png'); e.update(w=im.width, h=im.height, ax=e['ax'] - b[0], ay=e['ay'] - b[1]); json.dump(j, open(f + '.json', 'w'))
