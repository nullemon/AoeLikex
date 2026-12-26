"""Buildings for the wars of the Cholas, about 1020 to 1025: the coast of Vengi and the crossing to Srivijaya. Made as coast2.py makes its houses.

    python3 tools/blender/chola2.py <outdir> <name>          writes <name>.png, .json and a preview <name>_view.png
    python3 tools/blender/chola2.py <outdir> <name>_hurt     the two damaged states (tools/blender/hurt.py does it; manifest group "hurts")
    python3 tools/blender/chola2.py <outdir> <name>_fall     burning down to what is left (manifest group "falls")
    python3 tools/blender/chola2.py <outdir> <name>_rise     the stages of building, <name>_grow the moss of the years (rise.py, grow.py): hall and house only
    python3 tools/blender/kit.py <outdir> install            copies them into the game
    python3 tools/blender/chola2.py <outdir> burns           where the hurt ones burn (as tools/fireplaces.py finds it), written through the lock
    python3 tools/blender/chola2.py <outdir> proofs          docs/figures/<name>.png from the installed pictures

vengihall          the hall of the kings of Vengi, 4 by 4: a high plinth of stone, a walk of eight-sided stone pillars along the two sides we see
                   under a flat roof of slabs with a sloping eave, behind it a hall of stone with a storey of timber and one long hipped roof of
                   tiles. No tower, no image, no figure, no sign: a king's house, not a temple
cholacamp          a camp of the army, 3 by 3: a cloth over a pole, pegged out; a lean-to of plaited palm leaves over the grain; a fire with its
                   pots; spears standing in a log, shields
roadend            scenery, one tile: a heap of stones and a plain post where the road leaves the field. No colour of a side
wargate            the jewelled war gate of the kings of Srivijaya, 4 by 1 as gate_x (the two tiles in the middle are the way through, no floor is
wargate_open       drawn there): piers of brick, posts and beams of red timber, roofs of tiles; gilded bands set with red, green and blue stones,
wargate_y(_open)   upright leaves on the ridge. It is taken down, not broken: NO damaged, fallen, rising or mossy picture
stilthouse         a house of Sumatra on stilts, 2 by 2: posts on stones, walls of upright planks, a thatched saddle roof whose ridge rises to both
                   ends over gables that lean out, steps between two cheeks
islandpalace       the hall of King Sangrama, 4 by 4: a brick terrace, a hall of red planks on posts under two saddle roofs of black palm fibre, an open porch, gilded ridges. Ours: all of it
monastery_sumatra  a monastery of Srivijaya, 6 by 6: a paved court of brick inside a low wall, monks' cells in two rows under tiles with a walk on
                   posts before them, a hall at the corner, a tank of water with steps down to it, and one coconut palm in the paved court.
                   Scenery only: no damaged, fallen or rising picture, and no colour of a side. NO IMAGE, NO SIGN, NO WHEEL, NO FIGURE

Known and guessed: see the report of the session that made them and docs/figures/NOTES.md. In short: nothing of any of these very buildings is known
but that they stood (and of the camp and the road's end not even that). The kinds are taken from what stands or is carved elsewhere: stone pillared
halls of the eastern Deccan, saddle-roofed houses on posts as carved at Borobudur, brick monasteries as dug at Muara Jambi.
Nothing is made of crossed bars: windows have upright bars only, door leaves no battens, steps lie between two cheeks, posts end under their beams,
spears stand upright side by side. No sign of any faith on anything.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
ASK = sys.argv[2]; PART = next((k for k in ('_hurt', '_fall', '_rise', '_grow') if ASK.endswith(k)), ''); NAME = ASK[:len(ASK) - len(PART)] if PART else ASK; sys.argv[2] = NAME
from kit import *
import core as pa
import houses as D, bld_hall as H, age2 as T2, bld_military as M, walls as W, coast2 as C

tau = 2 * math.pi
UPZ = Vector((0, 0, 1))
STONE = ['#9c9078', '#8e826a', '#a89c84', '#80745e']
BRICK = ['#a4644a', '#96573f', '#b07358', '#884c37', '#9e5e44']
OLDBR = ['#9a6048', '#8a5440', '#a66e55', '#7c4a38', '#94705c', '#86604c']      # brick that has stood in the rain of the islands
REDW = ['#7a2c1e', '#6c2519', '#883524']                                         # timber rubbed with red
def U(a, b): return rnd.uniform(a, b)
def stone(k=0): return mat(STONE[k % 4], .9, noise=.2, scale=9, bump=.4)
def redwood(k=0): return mat(REDW[k % 3], .6, noise=.25, scale=14, grain=(3, 3, .5))
def gilt(): return mat('#e9b13a', .32, .6)
timber, bamboo, gloom = C.timber, C.bamboo, C.gloom


# ------------------------------------------------------------------ parts
def stonepost(x, y, z0, z1, r=.07, ax='x'):
    """A pillar of stone: a square foot, an eight-sided shaft, a square block, and a plain bracket under the beam, along the way the beam runs."""
    h = z1 - z0; box(r * 3.4, r * 3.4, .07, (x, y, z0 + .035), stone(3)); box(r * 2.4, r * 2.4, h * .27, (x, y, z0 + .07 + h * .135), stone())
    rod((x, y, z0 + .07 + h * .27), (x, y, z1 - .30), r * 1.04, stone(2), seg=8); box(r * 2.4, r * 2.4, .13, (x, y, z1 - .245), stone()); box(r * 3.1, r * 3.1, .045, (x, y, z1 - .16), stone(2))
    for a in ax:
        for w, z, k in ((6.0, .105, 0), (8.6, .035, 1)): box(*((r * w, r * 2.5, .07) if a == 'x' else (r * 2.5, r * w, .07)), (x, y, z1 - z), stone(k))


def eave(a, b, out, w=.24, drop=.11, t=.05, m=None):
    """A sloping eave of stone slabs along the edge a-b, thrown out by w and falling by drop."""
    a, b, o = Vector(a), Vector(b), Vector(out); d = o * w - UPZ * drop; P = [a, b, b + d, a + d]; P += [p - UPZ * t for p in P]
    return mesh(P, [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2), (0, 4, 5, 1)], m or stone(1), smooth=False)


def ladder(top, d, run, w=.40, n=4):
    """Steps between two cheeks, down from top the way d points. No tread reaches past a cheek."""
    top = Vector(top); d = Vector((d[0], d[1], 0)); s = Vector((-d.y, d.x, 0)); an = math.degrees(math.atan2(d.y, d.x)); foot = Vector((top.x, top.y, 0)) + d * run
    for e in (-1, 1): rod(foot + s * e * w / 2, top + s * e * w / 2 + UPZ * .02 - d * .02, .032, timber(1), seg=8)
    for k in range(n): f = (k + .6) / (n + .3); box(.13, w - .075, .035, foot - d * run * f + UPZ * (top.z * f + .01), mat(['#8d6035', '#7b5230'][k % 2], .8, noise=.2, scale=10), None, (0, 0, an))


def boards(B, a, b, z0, z1, w=.075, skip=None, cols=('#7d5632', '#6f4a2a', '#8a6038', '#74502e'), t=.035):
    """A wall of upright planks from a to b."""
    a, b = Vector(a), Vector(b); L = (b - a).length; d = (b - a) / L; n = max(2, round(L / w)); an = math.degrees(math.atan2(d.y, d.x))
    for i in range(n):
        u = L * (i + .5) / n
        if skip and skip(u): continue
        p = a + d * u; B.add(p.x, p.y, (z0 + z1) / 2 - .008 * (i % 2), L / n - .008, t, z1 - z0 - .016 * (i % 2), cols, an)


def sheet(f, c, nu, nv):
    """Cloth over (u, v) in 0..1: f gives the place, c the colour. Every small square is a piece of its own, so that fire eats the cloth
    square by square and it comes down (ruin.py leaves one large piece standing like a wall)."""
    V, F, Cc = [], [], []
    for j in range(nv):
        for i in range(nu):
            k = len(V); q = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]; V += [Vector(f(*e)) for e in q]; Cc += [c(*e) for e in q]; F.append((k, k + 1, k + 2, k + 3))
    return mesh(V, F, mat('#ffffff', .95, vcol=True), cols=Cc, smooth=False)


def gem(p, r, k, out=(0, -1, 0)):
    """A coloured stone in a gilded setting: red, green, blue by turns."""
    p, o = Vector(p), Vector(out); ball(r * 1.45, gilt(), None, tuple(p), tuple(1 - .72 * abs(x) for x in o), seg=10); ball(r, mat(('#c8202e', '#18a060', '#2a56c8')[k % 3], .12), None, tuple(p + o * r * .55), seg=10)


def gemband(a, b, out, n, h=.07, r=.026, k0=0, t=.03):
    """A gilded band from a to b on a face that looks the way out points, set with n stones."""
    a, b, o = Vector(a), Vector(b), Vector(out); d = b - a; mid = (a + b) / 2 + o * t / 2
    box(*((d.length, t, h) if abs(d.x) > abs(d.y) else (t, d.length, h)), tuple(mid), gilt())
    for k in range(n): gem(a + d * (k + .5) / n + o * t, r, k0 + k, out)


def leafcrest(x, y, z, h, w, ax='x'):
    """An upright leaf of gilded metal: a pointed oval on a short stalk. Seen flat from the front."""
    P = [(0, 0), (.38, .16), (.50, .40), (.34, .72), (0, 1), (-.34, .72), (-.50, .40), (-.38, .16)]; s = (lambda a, b: (x + a * w, y, z + .04 + b * h)) if ax == 'x' else (lambda a, b: (x, y + a * w, z + .04 + b * h)); e = (0, .014, 0) if ax == 'x' else (.014, 0, 0)
    V = [Vector(s(a, b)) + Vector(e) * q for q in (-1, 1) for a, b in P]; n = len(P)
    mesh(V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], gilt(), smooth=False); rod((x, y, z - .02), (x, y, z + .06), .016, gilt(), seg=6)
    rod(s(0, .10), s(0, .86), .009, mat('#b07f22', .4, .6), seg=5)      # the one rib of the leaf


def knob(x, y, z, s=.06):
    """A plain turned knob on a roof: a ball on a short neck. No pot, no bud."""
    rod((x, y, z - .02), (x, y, z + s * .9), s * .32, gilt(), seg=8); ball(s, gilt(), None, (x, y, z + s * 1.5), seg=12)


def pent(a, b, top, courses, thick=.045):
    """One slope of tiles: the eaves run from a to b, the ridge lies top (a vector) away from them."""
    a, b, t = Vector(a), Vector(b), Vector(top); T2.tiles(lambda q, u: a.lerp(b, u) + t * q - UPZ * .03 * math.sin(math.pi * q), courses, thick=thick)


def ringbricks(B, x, y, z, r, bh, cols, bd=.09, bl=.16, turn=0.):
    """One course of bricks laid in a ring."""
    n = max(5, round(tau * r / bl))
    for k in range(n): a = tau * (k + turn) / n; B.add(x + (r - bd / 2) * math.cos(a), y + (r - bd / 2) * math.sin(a), z + bh / 2, bd, tau * r / n - .014, bh - .012, cols, math.degrees(a))


# ------------------------------------------------------------------ the hall of the kings of Vengi
def vengihall():
    """Stone below, timber above: a pillared walk along the two sides we see, the hall behind it, a storey of upright slats and one long roof of tiles."""
    zp = .42; X0, X1, Y0, Y1 = -1.66, 1.60, -1.36, 1.52; cx0, cx1, cy0, cy1 = -1.38, .64, -.36, 1.38; zb = zp + 1.18; zs = zb + .16; ys, xe = -1.16, 1.40
    D.ground(2.08, 2.04, .0, .0, .035)
    C.plinth(X0 - .12, X1 + .12, Y0 - .12, Y1 + .12, .17, STONE, .32); C.plinth(X0, X1, Y0, Y1, zp, STONE, .32)
    box(X1 - X0 - .1, Y1 - Y0 - .1, .012, ((X0 + X1) / 2, (Y0 + Y1) / 2, zp + .004), mat('#8f8674', .85, noise=.15, scale=7))      # the floor of the walk, worn smooth
    # the hall itself: stone in level courses, a door to each walk, windows with upright bars
    box(cx1 - cx0 - .04, cy1 - cy0 - .04, zs - zp, ((cx0 + cx1) / 2, (cy0 + cy1) / 2, (zp + zs) / 2), mat('#8d8472', 1, noise=.2, scale=8))
    B = H.Blocks(); n = 9; bh = (zs - zp) / n
    H.bricks(B, cx0, cy0 + .03, cx1 - .08, cy0 + .03, zp, n, .30, bh, .10, STONE); H.bricks(B, cx1 - .03, cy0, cx1 - .03, cy1, zp, n, .30, bh, .10, STONE); B.done()
    xd, yd = -.02, .385
    C.doorway((xd, cy0 - .02, zp), 'x', -1, .46, 1.02, 30); C.doorway((cx1 + .02, yd, zp), 'y', 1, .46, 1.02, 0)
    for x in (-.98, .42): C.opening((x, cy0 - .02, zp + .62), 'x', -1, .26, .36, 3)
    for y in (-.02, 1.02): C.opening((cx1 + .02, y, zp + .62), 'y', 1, .22, .36, 3)
    # the walk: pillars, timber beams from pillar to pillar and from each pillar to the wall, slabs over them
    PX = list(np.linspace(-1.44, xe, 6)); PY = list(np.linspace(ys, 1.30, 5))
    for i, x in enumerate(PX): stonepost(x, ys, zp, zb, .07, 'xy' if i == 5 else 'x')
    for y in PY[1:]: stonepost(xe, y, zp, zb, .07, 'y')
    box(xe + 1.44 + .22, .15, .15, ((xe - 1.44) / 2, ys, zb + .075), timber()); box(.15, 1.30 - ys + .22, .15, (xe, (ys + 1.30) / 2, zb + .075), timber())
    for x in PX[:-1]: box(.10, cy0 - ys, .11, (x, (ys + cy0) / 2, zb + .085), timber(1))
    for y in PY[1:]: box(xe - cx1, .10, .11, ((xe + cx1) / 2, y, zb + .085), timber(1))
    box(X1 - X0 - .14, cy0 - Y0 - .06, .07, ((X0 + X1) / 2, (Y0 + cy0) / 2 + .03, zs + .035), stone(3)); box(X1 - cx1 - .08, Y1 - cy0 - .09, .07, ((X1 + cx1) / 2 - .03, (Y1 + cy0) / 2 - .03, zs + .035), stone(3))
    B = H.Blocks(); nx, ny = 9, 3; sx, sy = (X1 - X0 - .10) / nx, (cy0 - Y0 - .02) / ny      # the slabs of the flat roof, each a little its own colour
    for i in range(nx):
        for j in range(ny): B.add(X0 + .05 + sx * (i + .5), Y0 + .04 + sy * (j + .5), zs + .05, sx - .012, sy - .012, .09, STONE)
    nx, ny = 3, 7; sx, sy = (X1 - cx1 - .06) / nx, (Y1 - cy0 - .07) / ny
    for i in range(nx):
        for j in range(ny): B.add(cx1 + .01 + sx * (i + .5), cy0 + .02 + sy * (j + .5), zs + .05, sx - .012, sy - .012, .09, STONE)
    B.done()
    eave((X0 + .02, Y0 + .08, zs + .09), (X1 - .02, Y0 + .08, zs + .09), (0, -1, 0)); eave((X1 - .08, Y0 + .02, zs + .09), (X1 - .08, Y1 - .02, zs + .09), (1, 0, 0), m=stone(0))
    B = H.Blocks()      # a low kerb round the flat roof, block by block
    H.bricks(B, X0 + .06, Y0 + .13, X1 - .19, Y0 + .13, zs + .09, 1, .26, .11, .09, STONE); H.bricks(B, X1 - .13, Y0 + .08, X1 - .13, Y1 - .06, zs + .09, 1, .26, .11, .09, STONE); B.done()
    # the storey of timber over the hall: posts, upright slats, a plate; then the roof
    z1 = zs + .09; z2 = z1 + .60; ux0, ux1, uy0, uy1 = cx0 + .05, cx1 - .05, cy0 + .05, cy1 - .05
    box(ux1 - ux0 - .05, uy1 - uy0 - .05, z2 - z1, ((ux0 + ux1) / 2, (uy0 + uy1) / 2, (z1 + z2) / 2), gloom())
    box(ux1 - ux0 + .04, .07, .08, ((ux0 + ux1) / 2, uy0, z1 + .04), timber()); box(.07, uy1 - uy0 + .04, .08, (ux1, (uy0 + uy1) / 2, z1 + .04), timber())
    B = H.Blocks(); sl = ('#8a5a34', '#7a4e2c', '#96663c')
    for x in np.arange(ux0 + .04, ux1 - .02, .074): B.add(x, uy0 + .005, (z1 + z2) / 2 + .04, .034, .03, z2 - z1 - .08, sl)
    for y in np.arange(uy0 + .04, uy1 - .02, .074): B.add(ux1 - .005, y, (z1 + z2) / 2 + .04, .03, .034, z2 - z1 - .08, sl)
    B.done()
    for x in np.linspace(ux0, ux1, 6): box(.085, .085, z2 - z1, (x, uy0, (z1 + z2) / 2), timber(1))
    for y in np.linspace(uy0, uy1, 5)[1:]: box(.085, .085, z2 - z1, (ux1, y, (z1 + z2) / 2), timber(1))
    box(.05, uy1 - uy0, z2 - z1, (ux0, (uy0 + uy1) / 2, (z1 + z2) / 2), timber(2)); box(ux1 - ux0, .05, z2 - z1, ((ux0 + ux1) / 2, uy1, (z1 + z2) / 2), timber(2))
    box(ux1 - ux0 + .16, uy1 - uy0 + .16, .09, ((ux0 + ux1) / 2, (uy0 + uy1) / 2, z2 + .045), timber())
    rx, ry = (ux0 + ux1) / 2, (uy0 + uy1) / 2; T2.hip(rx, ry, (ux1 - ux0) / 2 + .36, (uy1 - uy0) / 2 + .36, .52, z2 + .02, z2 + 1.04, 7)
    for s in (-1, 1): knob(rx + s * .52, ry, z2 + 1.10, .055)
    # steps to both doors, the banners of the king between the pillars, things of a household that is also a court
    C.steps(xd, Y0, 'x', -1, .62, 3, zp, .13, (STONE[0], STONE[2])); C.steps(X1, yd, 'y', 1, .62, 3, zp, .12, (STONE[0], STONE[2]))
    for x in ((PX[1] + PX[2]) / 2, (PX[3] + PX[4]) / 2): H.cloth(x, ys - .10, zb - .03, .30, .66, tail=.14)
    H.cloth(xe + .10, (PY[1] + PY[2]) / 2, zb - .03, .30, .66, axis='y', tail=.14)
    C.pot(1.84, -.62, 1.3, '#8a452a'); C.pot(1.90, -.92, 1.0, '#7a3c26'); C.pot(-1.30, -1.78, 1.2, '#96502e'); C.pot(-1.02, -1.86, .9, '#8a452a')
    box(.78, .20, .05, (.92, -1.80, .25), stone(2)); box(.12, .18, .22, (.62, -1.80, .11), stone()); box(.12, .18, .22, (1.22, -1.80, .11), stone())      # a stone seat for those who wait
    C.flag(1.84, 1.66, 2.7, .60, .40)


# ------------------------------------------------------------------ the camp of the army
def clothtent(cx, cy, L, Wd, top, seed=0):
    """A cloth thrown over a pole that lies on two posts, its hems drawn out to pegs. Both ends are open."""
    x0, x1 = cx - L / 2, cx + L / 2; hem = .09; wd = mat('#74502f', .85, noise=.3, scale=14); cot = np.array(lin('#84714e')); g = np.random.RandomState(seed + 3)
    for x in (x0, x1): rod((x, cy, 0), (x, cy, top - .02), .030, wd, r2=.026, seg=8)
    rod((x0 - .02, cy, top), (x1 + .02, cy, top), .024, bamboo(1), seg=8)
    def f(u, v):
        w = 2 * v - 1; a = abs(w); k = (1 - a) ** .92; return (x0 - .07 + (L + .14) * u, cy + w * Wd / 2 * (1 + .03 * math.sin(u * 11 + seed)), hem + (top + .035 - hem) * k - .07 * math.sin(math.pi * a) * (.6 + .4 * math.sin(math.pi * u)) - .03 * math.sin(math.pi * u) * k + .012 * math.sin(u * 23 + w * 5))
    big = D.fbm(*np.meshgrid(np.linspace(0, 3, 64), np.linspace(0, 3, 40)), 2.2, seed)
    def c(u, v):
        a = abs(2 * v - 1); q = cot * (1 + .26 * big[int(v * 39), int(u * 63)]) * (1 - .30 * max(0, (a - .72) / .28))      # dust and damp along the hems
        if a > .90: return np.array(lin(TEAM))
        if (u * (L + .14) / .34 + .02) % 1 < .11: q = q * .62      # the seams between the widths of cloth
        for pu, pv, w, h, k in ((.22, .30, .07, .10, .74), (.63, .22, .06, .08, 1.16), (.80, .36, .05, .12, .80), (.40, .74, .07, .09, .76)):      # patches, sewn on
            if abs(u - pu) < w and abs(v - pv) < h: q = cot * k * (.62 if abs(u - pu) > w - .012 or abs(v - pv) > h - .02 else 1)
        return q
    sheet(f, c, 40, 26)
    for s in (-1, 1):      # the dark inside, a little way in from each end; the cords and their pegs
        mesh([(x0 + .05 if s < 0 else x1 - .05, cy + e * Wd / 2 * .93, z) for e, z in ((-1, hem), (1, hem), (0, top - .01))], [(0, 1, 2)], gloom(), smooth=False)
        for u in (0, .5, 1): p = Vector(f(u, 0 if s < 0 else 1)); q = Vector((p.x, p.y + s * .17, 0)); rod(p, q, .007, mat('#cdb27a', .95), seg=5); rod(q - Vector((0, s * .03, 0)), q + Vector((0, s * .03, .09)), .017, wd, r2=.012, seg=6)


def hearth(x, y):
    """Three stones, charred wood, a pot of rice on them; a second pot and a ladle beside. The game sets the flame."""
    st = [mat(c, .95, noise=.2, scale=10) for c in ('#8d8172', '#a09482', '#766b5e')]
    ball(.24, mat('#2a211d', 1, noise=.5, scale=20), None, (x, y, .0), (1, 1, .10), seg=14)
    for k in range(3): a = tau * k / 3 + .5; ball(.085, st[k], None, (x + .15 * math.cos(a), y + .15 * math.sin(a), .05), (1.1, .9, .8), (0, 0, k * 40), seg=9)
    for k in range(5): a = tau * k / 5 + .2; rod((x + .30 * math.cos(a), y + .30 * math.sin(a), .02), (x + .04 * math.cos(a), y + .04 * math.sin(a), .07), .022, mat(('#2c1e17', '#4a3222')[k % 2], .95), r2=.015, seg=7)
    loft([(0, .06, .06), (.05, .135, .135), (.13, .15, .15), (.19, .10, .10), (.215, .125, .125)], mat('#3a3230', .7, noise=.2, scale=12), None, (x, y, .11), seg=16, sub=3); ball(.095, mat('#e8dcc0', .9), None, (x, y, .315), (1, 1, .22), seg=12)
    C.pot(x + .42, y - .10, .9, '#7a3c26'); rod((x + .30, y - .30, .03), (x + .52, y - .34, .05), .012, timber(1), seg=6); ball(.04, timber(2), None, (x + .29, y - .30, .035), (1, 1, .5), seg=8)


def spearlog(x, y, an, n, L=.9, tall=1.38):
    """Spears standing upright side by side, their butts set in a log that lies on the ground; round shields lean on it."""
    j = joint(None, (x, y, 0)); j.rotation_euler = (0, 0, R(an)); rod((-L / 2, 0, .055), (L / 2, 0, .055), .060, timber(2), j, seg=10)
    for e in (-1, 1): ball(.058, mat('#c9a06a', .9), j, (e * L / 2, 0, .055), (.18, 1, 1), seg=10)
    for k in range(n): u = -L / 2 + .09 + (L - .18) * k / (n - 1); M.spear(u, 0, .08, tall + .07 * math.sin(k * 2.3) - .24, j, (U(-.012, .012), U(-.012, .012)))
    for k, u in enumerate((-.24, .16)[:max(1, n // 4)]):
        r = (.17, .155)[k]; s = joint(j, (u, -.10, r * .96)); s.rotation_euler = (R(68), 0, R(k * 14 - 6)); ball(r, mat(('#5a3422', '#4a2a1a')[k], .8, noise=.2, scale=14), s, (0, 0, 0), (1, 1, .24), seg=20)
        tube(ringpts(r, r, 0, n=20), .020, mat(TEAM, .8), s, closed=True); ball(r * .26, mat('#e0a838', .3, .75), s, (0, 0, r * .22), (1, 1, .7), seg=10)


def cholacamp():
    """Two shelters, the fire between them and the arms at hand: a camp for some days, not a town."""
    D.ground(1.56, 1.52, .0, .0, .05)
    clothtent(-.52, .62, 1.50, 1.30, .98, 1)
    # the lean-to over the grain: three posts high in front, three low behind, plaited palm leaves; open towards us
    x0, x1, yf, yb, zf, zb = .50, 1.36, .30, 1.18, 1.00, .66
    for x in np.linspace(x0, x1, 3): rod((x, yf, 0), (x, yf, zf - .03), .034, timber(int(x * 9)), r2=.028, seg=8); rod((x, yb, 0), (x, yb, zb - .03), .034, timber(1), r2=.028, seg=8); rod((x, yb + .10, zb - .035), (x, yf - .10, zf + .005), .020, bamboo(1), seg=6)
    for y, z in ((yf, zf), (yb, zb)): rod((x0 - .03, y, z - .012), (x1 + .03, y, z - .012), .026, bamboo(), seg=7)
    C.cadjan(lambda q, t: Vector((x1 + .12 - (x1 - x0 + .24) * t, yb + .16 + (yf - yb - .30) * q, zb - .035 + (zf - zb + .10) * q)), 5, seed=3)
    for i, (x, y, z, a) in enumerate(((.66, .72, .02, 8), (.98, .74, .02, -6), (1.26, .70, .02, 14), (.82, .74, .145, 20), (1.12, .72, .145, -12), (.96, .74, .27, 4), (.72, .46, .02, 80))): C.sack(x, y, z, a, 1.05, i)
    C.basket(1.22, .40, .14, .15, '#d9b866'); C.pot(.78, -.10, 1.2, '#8a452a'); C.pot(1.02, -.22, .95, '#7a3c26'); C.pot(1.24, -.04, 1.05, '#96502e')
    hearth(-.02, -.62)
    spearlog(-.92, -.82, 8, 7); spearlog(1.02, -1.02, -12, 5, .66, 1.30)
    D.logs(-.42, -1.22, .46, [4, 3], 12, .04); D.mat_on_ground(-1.12, -.30, .50, .34, 6)
    C.flag(-1.30, 1.34, 2.15, .50, .32)


# ------------------------------------------------------------------ where the road leaves the field
def roadend():
    """A heap of field stones and a plain squared post in it. Nothing is written or cut on the post."""
    g = random.Random(7); st = [mat(c, .95, noise=.25, scale=11, bump=.6) for c in ('#857e72', '#968f81', '#726c60', '#a09886', '#676258')]
    ball(1, mat('#8a7650', 1, noise=.3, scale=8), None, (0, 0, 0), (.40, .34, .03), seg=18)
    for k in range(34):
        lvl = 0 if k < 17 else 1 if k < 28 else 2; a = g.uniform(0, tau); q = (.31, .18, .07)[lvl] * g.uniform(.45, 1) ** .6; r = g.uniform(.055, .095) * (1.0, .9, .8)[lvl]
        ball(r, st[k % 5], None, (q * math.cos(a) * 1.1, q * math.sin(a) * .9, .04 + lvl * .085 + g.uniform(0, .02)), (g.uniform(.9, 1.3), g.uniform(.8, 1.1), g.uniform(.6, .8)), (g.uniform(-15, 15), g.uniform(-15, 15), g.uniform(0, 180)), seg=9)
    j = joint(None, (.02, .02, 0)); j.rotation_euler = (R(2), R(-3), R(12)); wd = mat('#6f4c2c', .9, noise=.35, scale=13, bump=.5, grain=(4, 4, .5))
    loft([(0, .058, .058), (.94, .052, .052), (1.0, .050, .050), (1.07, .012, .012)], wd, j, seg=4, sub=1, sq=2.0).rotation_euler = (0, 0, R(45))
    box(.094, .094, .10, (0, 0, .86), mat('#e6dcc4', .95, noise=.15, scale=20), j)      # a band of lime, so that it is seen at dusk
    for k in range(3): ball(.03, st[k], None, (.36 + .05 * k, -.26 + .08 * k, .015), (1.2, 1, .6), seg=7)


# ------------------------------------------------------------------ the jewelled war gate of Srivijaya
def jewel_leaf(J, w, h, s):
    """A leaf of the gate: upright planks rubbed red, gilded nails set lozenge-wise, a gilded edge. No strap lies across it."""
    n = 5
    for k in range(n): box(w / n * .95, .07, h - .02 * (k % 2), ((k + .5) * w / n, 0, h / 2), redwood(k), J)
    for f in (-1, 1):
        for i in range(8):
            for k in range(n):
                if (i + k) % 2: ball(.024, gilt(), J, ((k + .5) * w / n, f * .04, .14 + i * (h - .28) / 7), seg=7)
    box(.035, .09, h, (w - .012, 0, h / 2), gilt(), J)


def pier(B, x, G):
    """A pier of brick on a stone foot: a gilded band of stones half way up, a lozenge of gold with one great stone, courses stepping out to carry a small roof."""
    box(1.0, .92, .14, (x, 0, .07), stone(1)); T2.brick_wall(B, x, 0, .46, .42, .14, G, BRICK)
    for k in range(3): T2.brick_wall(B, x, 0, .46 + .045 * (k + 1), .42 + .045 * (k + 1), G + .075 * k, G + .075 * (k + 1), BRICK)
    z = G + .225; box(1.26, 1.18, .05, (x, 0, z + .025), gilt())
    gemband((x - .46, -.42, .92), (x + .46, -.42, .92), (0, -1, 0), 5, k0=int(x > 0)); gemband((x + .46, -.42, .92), (x + .46, .42, .92), (1, 0, 0), 5, k0=1)
    gemband((x - .46, -.42, G - .05), (x + .46, -.42, G - .05), (0, -1, 0), 7, .05, .02, 2); gemband((x + .46, -.42, G - .05), (x + .46, .42, G - .05), (1, 0, 0), 7, .05, .02, 0)
    a = lambda u, v: (x + .472, u, 1.27 + v)      # a lozenge of gold with one great stone on the end of the pier; the face towards the road carries the banner
    mesh([a(-.19, 0), a(0, -.25), a(.19, 0), a(0, .25)], [(0, 1, 2, 3)], gilt(), smooth=False); gem(a(0, 0), .062, 2, (1, 0, 0))
    T2.hip(x, 0, .70, .66, 0, z + .04, z + .56, 4, small=True); knob(x, 0, z + .56, .05)


def wargate(open_=False):
    """Two piers of brick, between them a frame of red timber under a longer, higher roof; gold and coloured stones wherever the eye rests."""
    B = H.Blocks(); G = 1.62
    for s in (-1, 1): pier(B, s * 1.5, G)
    B.done()
    for s in (-1, 1):      # the posts of the way through, banded with gold
        box(.17, .56, 1.84, (s * .955, 0, .92), redwood()); box(.21, .60, .10, (s * .955, 0, .05), stone(2))
        for z, k in ((.52, 0), (1.14, 1)): gemband((s * .955 - .085, -.28, z), (s * .955 + .085, -.28, z), (0, -1, 0), 1, .08, .028, k + (s > 0))
    T = 1.84; box(2.20, .62, .17, (0, 0, T + .085), redwood(1)); gemband((-1.04, -.31, T + .085), (1.04, -.31, T + .085), (0, -1, 0), 11, .11, .034, 0, .035)
    box(2.06, .52, .40, (0, 0, T + .37), redwood(2))      # the board over the beam: a row of gilded leaves, a great stone between each two
    for k in range(7): x = -.90 + .30 * k; leafcrest(x, -.275, T + .18, .27, .17)
    for k in range(6): gem((-.75 + .30 * k, -.27, T + .30), .045, k + 1)
    box(2.28, .70, .06, (0, 0, T + .60), gilt())
    z = T + .63; T2.hip(0, 0, 1.30, .54, .86, z, z + .62, 5)
    for k in range(5): leafcrest(-.72 + .36 * k, 0, z + .66, (.20, .26, .34, .26, .20)[k], (.13, .16, .20, .16, .13)[k])
    for s in (-1, 1): H.cloth(s * 1.5, -.50, G - .16, .34, .62, tail=.14)
    for s in (-1, 1): W.leaf(.84, 1.79, jewel_leaf, open_, s, -.06, .86)


# ------------------------------------------------------------------ the house on stilts
def saddle(cx, cy, ex, ey, rl, ze, zr, lift=.28, sag=.05):
    """A saddle roof: the ridge longer than the eaves and rising to both ends. Gives the two slopes (s = -1 looks to -Y)."""
    def slope(s):
        def at(q, t): u = (2 * t - 1) * -s; return Vector((cx + u * (ex + (rl - ex) * q), cy + s * ey * (1 - q), ze + (zr - ze) * q - sag * math.sin(math.pi * q) + lift * u * u * (.22 + .78 * q)))
        return at
    return slope


def stilthouse():
    """Posts on stones, a floor above the damp and the beasts, walls of upright planks, a thatched saddle roof over gables that lean out."""
    zf, zt = .56, 1.46; x0, x1, y0, y1, xv = -.84, .22, -.44, .46, .58; cy = (y0 + y1) / 2
    D.ground(1.08, 1.04, .0, -.02, .04)
    for x in (x0 + .05, -.31, x1 - .03, xv - .05):
        for y in (y0 + .05, cy, y1 - .05): box(.17, .17, .05, (x, y, .025), mat('#8f887c', .9, noise=.2, scale=9)); rod((x, y, .05), (x, y, zf - .09), .052, timber(int(x * 7 + y * 3)), r2=.046, seg=9)
    for y in (y0 + .05, cy, y1 - .05): box(xv - x0, .08, .07, ((x0 + xv) / 2, y, zf - .075), timber())
    B = H.Blocks(); n = 22
    for k in range(n): w = (xv - x0) / n; B.add(x0 + w * (k + .5), cy, zf - .02, w - .008, y1 - y0 + .04, .04, ['#9a7446', '#8a663c', '#a88252'])
    box(x1 - x0 - .04, y1 - y0 - .04, zt - zf, ((x0 + x1) / 2, cy, (zf + zt) / 2), mat('#2a1d12', 1))
    boards(B, (x0, y0, 0), (x1, y0, 0), zf, zt); boards(B, (x1, y0, 0), (x1, y1, 0), zf, zt, skip=lambda u: abs(u - (cy - y0)) < .19); B.done()
    box(.035, y1 - y0, zt - zf, (x0, cy, (zf + zt) / 2), timber(2)); box(x1 - x0, .035, zt - zf, ((x0 + x1) / 2, y1, (zf + zt) / 2), timber(2))
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (-.31, y0)): box(.075, .075, zt - zf, (x, y - .005 if y < 0 else y, (zf + zt) / 2), timber(1))
    box(x1 - x0 + .10, .08, .07, ((x0 + x1) / 2, y0, zt), timber()); box(.08, y1 - y0 + .10, .07, (x1, cy, zt), timber())
    box(.03, .36, .86, (x1 + .012, cy, zf + .43), gloom())
    for s in (-1, 1): box(.07, .055, .90, (x1 + .02, cy + s * .205, zf + .45), timber(1))
    box(.07, .47, .06, (x1 + .02, cy, zf + .91), timber(1))
    C.opening((-.58, y0, zf + .50), 'x', -1, .22, .26, 2); C.opening((-.05, y0, zf + .50), 'x', -1, .16, .26, 2)
    ladder((xv + .01, cy, zf), (1, 0), .44, .40, 4)
    # the roof, its two gables of dark boards with upright slats, set a little way in under the thatch
    rcx, ex, ey, rl, ze, zr, lift = (x0 + xv) / 2, (xv - x0) / 2 + .10, (y1 - y0) / 2 + .25, (xv - x0) / 2 + .40, zt - .17, 2.26, .30; S = saddle(rcx, cy, ex, ey, rl, ze, zr, lift)
    for y in (y0 + .05, y1 - .05): rod((xv - .05, y, zf), (xv - .05, y, zt + .12), .040, timber(1), seg=8)
    for s in (-1, 1):
        a = Vector((rcx + s * (ex - .06), cy - ey + .13, ze + lift * .22 + .03)); b = Vector((a.x, cy + ey - .13, a.z)); top = Vector((rcx + s * (rl - .09), cy, zr + lift - .06)); m = (a + b) / 2
        mesh([a, b, top], [(0, 1, 2)], mat('#4a3020', .9, noise=.3, scale=16), smooth=False); box(.05, (b - a).length + .04, .05, tuple(m), timber(1))
        for f in (-.62, -.31, 0, .31, .62): p = a.lerp(b, (f + 1) / 2) + Vector((s * .015, 0, 0)); rod(p, p + (top - m) * (1 - abs(f) - .06), .014, mat('#a5733f', .8), seg=6)
    D.thatch(S(-1), 5, .10, seed=3, grey=.55, rows=5, eave=.08); D.thatch(S(1), 5, .10, seed=7, grey=.55, rows=5, eave=.08)
    D.ridge([Vector((rcx + rl * u, cy, zr + lift * u * u + .06)) for u in np.linspace(-1.02, 1.02, 11)], .062, 6)
    # below and beside: firewood out of the rain, a fish trap, jars, the banner of the side
    D.logs(-.52, -.10, .40, [4, 3], 90, .04); C.basket(-.02, .16, .13, .14, '#6b4a2c'); C.pot(.80, -.66, 1.05, '#8a452a'); C.pot(.62, -.84, .8, '#7a3c26'); C.basket(-.80, -.84, .14, .13, '#c9a650')
    loft([(0, .085, .085), (.10, .07, .07), (.22, .10, .10), (.26, .095, .095)], timber(2), None, (-.40, -.86, .01), seg=12, sub=2); rod((-.34, -.86, .24), (-.20, -.80, .84), .020, timber(1), seg=6)
    C.flag(.90, .86, 1.95, .44, .28)


# ------------------------------------------------------------------ the palace of the island king
def ijuk(at, tiers, seed, k=(.30, .27, .27), **o):
    """A thatch of black palm fibre: the coat of straw from houses.py, dark and a little cold."""
    t = D.thatch(at, tiers, .09, seed=seed, grey=.75, rows=5, **o); a = t.data.color_attributes['col'].data; v = np.empty(len(a) * 4, np.float32); a.foreach_get('color', v); v = v.reshape(-1, 4); v[:, :3] = v[:, :3] * np.array(k) + .004; a.foreach_set('color', v.ravel()); return t


def turned(at, cx, cy):
    """The same roof with its ridge along Y; the end that was at +X looks to -Y."""
    def go(q, t): p = at(q, t); return Vector((cx + p.y, cy - p.x, p.z))
    return go


def greatroof(cx, cy, ex, ey, rl, ze, zr, lift, seed, along='x', tiers=5, slats=7):
    """A saddle roof of black fibre: gables of red boards with pale slats, a gilded board up each gable edge, a gilded ridge that ends in a plain curl."""
    y_ = along == 'y'; S = saddle(0, 0, ex, ey, rl, ze, zr, lift) if y_ else saddle(cx, cy, ex, ey, rl, ze, zr, lift); W_ = (lambda x, y, z: Vector((cx + y, cy - x, z))) if y_ else (lambda x, y, z: Vector((cx + x, cy + y, z)))
    for q in (-1, 1): ijuk(turned(S(q), cx, cy) if y_ else S(q), tiers, seed + q)
    for q in (-1, 1):
        x = q * (ex - .05); a, b, top = W_(x, -ey + .16, ze + lift * .22 + .05), W_(x, ey - .16, ze + lift * .22 + .05), W_(q * (rl - .10), 0, zr + lift - .05); m = (a + b) / 2; mesh([a, b, top], [(0, 1, 2)], redwood(1), smooth=False); o = W_(q * .02, 0, 0) - W_(0, 0, 0)
        for f in np.linspace(-.86, .86, slats): p = a.lerp(b, (f + 1) / 2) + o; rod(p, p + (top - m) * (1 - abs(f) - .04), .017, mat('#c08a4a', .7), seg=6)
        box(*((abs((b - a).x) + .06, .06, .075) if y_ else (.06, abs((b - a).y) + .06, .075)), tuple(m + o), gilt())
        for e in (-1, 1): tube([W_(q * (ex + (rl - ex) * t + .015), e * ey * (1 - t), ze + (zr - ze) * t - .05 * math.sin(math.pi * t) + lift * (.22 + .78 * t) + .035) for t in np.linspace(.03, 1, 9)], .034, gilt(), seg=7)
    P = [W_(rl * u, 0, zr + lift * u * u + .07) for u in np.linspace(-1, 1, 15)]; tube(P, .062, mat('#2a2320', .95), seg=9); tube([p + UPZ * .055 for p in P], .026, gilt(), seg=7)
    for q in (-1, 1): e = W_(q * rl, 0, zr + lift + .09); d = (W_(q, 0, 0) - W_(0, 0, 0)); tube([e - d * .05, e + d * .09 + UPZ * .05, e + d * .15 + UPZ * .15, e + d * .12 + UPZ * .24], [.050, .042, .030, .014], gilt(), seg=8)


def bandpost(x, y, z0, z1, r=.062):
    """A red post on a stone, with two gilded rings."""
    box(r * 3.2, r * 3.2, .05, (x, y, z0 + .025), stone(1)); rod((x, y, z0 + .05), (x, y, z1), r, redwood(int(x * 9 + y * 5) % 3), r2=r * .92, seg=12); h = z1 - z0
    for f in (.14, .86): tube([(x + r * 1.06 * math.cos(a), y + r * 1.06 * math.sin(a), z0 + h * f) for a in (tau * k / 14 for k in range(14))], .015, gilt(), closed=True, seg=6)


def palace_steps(x, y, z0, z1, n=4, w=.78, run=.095):
    """Broad steps of thick planks between two cheeks, down towards -Y."""
    for k in range(n): h = (z1 - z0) * (n - k) / (n + 1); box(w, run + .02, h, (x, y - run * (k + .5), z0 + h / 2), mat(('#a5774a', '#946840')[k % 2], .8, noise=.25, scale=12))
    for e in (-1, 1): P = [Vector((x + e * (w / 2 + .035) + q * .035, a, b)) for q in (-1, 1) for a, b in ((y, z0), (y - run * (n + .5), z0), (y - run * (n + .5), z0 + .10), (y, z1 + .04))]; mesh(P, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], redwood(1), smooth=False)


def islandpalace():
    """The hall of King Sangrama: a terrace of brick, on it a hall of red timber on short posts under two saddle roofs one above the other, and an open porch under a roof of its own before it."""
    tz, zf, zt = .26, .74, 1.74; X0, X1, Y0, Y1 = -1.62, 1.42, -.42, 1.34; T = 1.90; px0, px1, py = -.66, .62, -1.50; cy = (Y0 + Y1) / 2
    B = H.Blocks(); box(2 * T - .1, 2 * T - .1, tz - .02, (0, 0, (tz - .02) / 2), mat(OLDBR[3], .95, noise=.2, scale=8))      # the terrace
    H.bricks(B, -T, -T + .055, T - .11, -T + .055, 0, 3, .20, tz / 3, .11, BRICK); H.bricks(B, T - .055, -T, T - .055, T, 0, 3, .20, tz / 3, .11, BRICK); H.bricks(B, -T + .055, -T + .11, -T + .055, T - .11, 0, 1, .4, tz, .11, OLDBR); H.bricks(B, -T, T - .055, T - .11, T - .055, 0, 1, .4, tz, .11, OLDBR)
    T2.pave(B, -T + .11, T - .11, -T + .11, T - .11, tz + .002, .21, .105, ('#a87258', '#9a6349', '#b48066', '#8f5a44', '#a56c50')); B.done()
    for x in (-T, T):
        for a, b in ((-T, T),): box(.05, .05, .05, (x * .985, a * .985, tz + .03), stone(2))
    C.steps((px0 + px1) / 2, -T - .02, 'x', -1, 1.02, 3, tz, .10, ('#b3a78f', '#a4977e'))
    # the floor on its posts
    for x in np.linspace(X0 + .08, X1 - .08, 6):
        for y in (Y0 + .08, cy, Y1 - .08): rod((x, y, tz), (x, y, zf - .08), .062, timber(int(x * 7)), seg=9)
    box(X1 - X0 + .12, Y1 - Y0 + .12, .09, ((X0 + X1) / 2, cy, zf - .06), redwood(1)); box(px1 - px0 + .16, Y0 - py + .02, .09, ((px0 + px1) / 2, (py + Y0) / 2, zf - .06), redwood(1))
    B = H.Blocks(); n = 34
    for k in range(n): w = (X1 - X0 + .16) / n; B.add(X0 - .08 + w * (k + .5), cy, zf, w - .007, Y1 - Y0 + .16, .035, ['#a5774a', '#946840', '#b18656'])
    for k in range(15): w = (px1 - px0 + .20) / 15; B.add(px0 - .10 + w * (k + .5), (py + Y0) / 2 - .04, zf, w - .007, Y0 - py + .08, .035, ['#a5774a', '#946840', '#b18656'])
    B.done(); gemband((px0 - .09, py - .085, zf - .06), (px1 + .09, py - .085, zf - .06), (0, -1, 0), 9); gemband((X1 + .07, Y0 - .06, zf - .06), (X1 + .07, Y1 + .06, zf - .06), (1, 0, 0), 11)
    # walls of red planks with a gilded rail, windows with upright bars, the wide door behind the porch
    box(X1 - X0 - .06, Y1 - Y0 - .06, zt - zf, ((X0 + X1) / 2, cy, (zf + zt) / 2), mat('#2a1610', 1)); B = H.Blocks(); red = ('#8a3322', '#7a2a1c', '#963c28', '#82301f'); door = (px0 + px1) / 2
    boards(B, (X0, Y0, 0), (X1, Y0, 0), zf, zt, .08, skip=lambda u: abs(X0 + u - door) < .30, cols=red); boards(B, (X1, Y0, 0), (X1, Y1, 0), zf, zt, .08, cols=red); boards(B, (X0, Y1, 0), (X1, Y1, 0), zf, zt, .16, cols=red); boards(B, (X0, Y0, 0), (X0, Y1, 0), zf, zt, .16, cols=red); B.done()
    for x in (X0, -1.05, px0 + .02, px1 - .02, 1.0, X1): bandpost(x, Y0 - .03, zf, zt + .06, .055)
    for y in (.17, .75, Y1): bandpost(X1 + .03, y, zf, zt + .06, .055)
    for z in (zf + .24, zt - .08): box(px0 - X0, .03, .035, ((px0 + X0) / 2, Y0 - .03, z), gilt()); box(X1 - px1, .03, .035, ((px1 + X1) / 2, Y0 - .03, z), gilt()); box(.03, Y1 - Y0, .035, (X1 + .03, cy, z), gilt())
    for x in (-1.34, -.80, .82, 1.21): C.opening((x, Y0 - .012, zf + .56), 'x', -1, .22, .34, 3)
    for y in (-.13, .46, 1.05): C.opening((X1 + .012, y, zf + .56), 'y', 1, .26, .34, 3)
    box(.60, .04, .90, (door, Y0 - .01, zf + .45), gloom())
    for e in (-1, 1): box(.07, .07, .96, (door + e * .32, Y0 - .03, zf + .48), gilt()); box(.05, .24, .84, (door + e * .27, Y0 - .16, zf + .44), redwood(2)); 
    gemband((door - .36, Y0 - .05, zf + .98), (door + .36, Y0 - .05, zf + .98), (0, -1, 0), 5, h=.09, r=.03)
    # the porch: four posts, a rail, steps down to the terrace, two cloths of the side
    for x in (px0, px1):
        for y in (py, (py + Y0) / 2 - .02): bandpost(x, y, zf, zt - .02, .066)
        rod((x, py, zf + .30), (x, Y0, zf + .30), .024, redwood(2), seg=8); [rod((x, y, zf), (x, y, zf + .30), .016, mat('#c08a4a', .7), seg=6) for y in np.linspace(py + .13, Y0 - .10, 8)]
    box(px1 - px0 + .22, .09, .09, (door, py, zt), redwood()); box(.09, Y0 - py + .1, .09, (px0, (py + Y0) / 2, zt), redwood()); box(.09, Y0 - py + .1, .09, (px1, (py + Y0) / 2, zt), redwood()); gemband((px0 - .10, py - .045, zt), (px1 + .10, py - .045, zt), (0, -1, 0), 7, h=.075)
    palace_steps(door, py - .08, tz, zf)
    for x in (px0 + .02, px1 - .02):
        g = lambda u, v, x=x: (x + (u - .5) * .17, py - .085 - .012 * math.sin(v * 7), zt - .10 - .62 * v + (.05 * abs(2 * u - 1) if v > .9 else 0)); sheet(g, lambda u, v: C_(TEAM) if .12 < u < .88 and v < .93 else C_('#e9b13a'), 9, 14)
    # the roofs: the hall, the lantern storey that lets the smoke out, the small roof on it, the porch
    greatroof((X0 + X1) / 2, cy, 1.70, 1.22, 2.02, zt - .06, 2.80, .34, 3, tiers=6, slats=9)
    box(1.72, .62, .48, ((X0 + X1) / 2, cy, 2.86), redwood(2))
    for x in np.linspace(-.80, .80, 9): rod(((X0 + X1) / 2 + x, cy - .325, 2.64), ((X0 + X1) / 2 + x, cy - .325, 3.10), .022, mat('#c08a4a', .7), seg=6)
    greatroof((X0 + X1) / 2, cy, 1.05, .62, 1.36, 2.98, 3.62, .32, 11, tiers=4, slats=5)
    greatroof(door, (py + Y0) / 2 + .10, .82, .92, 1.02, zt + .02, 2.56, .26, 21, along='y', tiers=5, slats=7)
    # on the terrace: jars, banners
    for x, y, k in ((-1.55, -1.02, 1.5), (-1.28, -1.16, 1.2), (-1.60, -1.36, 1.05), (1.50, -.92, 1.6), (1.20, -1.02, 1.25), (1.56, -1.24, 1.1)): D.pot(x, y, k, '#8a452a' if k > 1.1 else '#7a3c26', tz, False)
    C.flag(-T + .14, -T + .16, 2.35, .56, .36); C.flag(T - .12, T - .30, 2.75, .56, .36)


C_ = lambda h: np.array(lin(h))


# ------------------------------------------------------------------ the monastery
def cellrow(B, a, b, depth, front, zf, zt, n, zr):
    """A row of cells from a to b (the line of their doors), depth deep behind it; before the doors a walk on posts; one roof of tiles over both.
    front: the way the doors look, (0, -1) or (1, 0)."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); f = Vector((*front, 0)); L = (b - a).length; d = (b - a) / L; mid = (a + b) / 2 - f * depth / 2; alongx = abs(d.x) > .5; walk = .40
    T2.brick_wall(B, mid.x, mid.y, (L if alongx else depth) / 2, (depth if alongx else L) / 2, zf, zt, OLDBR)
    for k in range(n):
        p = a + d * L * (k + .5) / n + f * .012; s = (.30, .03, .80) if alongx else (.03, .30, .80); box(*s, (p.x, p.y, zf + .40), gloom())
        for e in (-1, 1): q = p + d * e * .175; box(*((.055, .05, .84) if alongx else (.05, .055, .84)), (q.x, q.y, zf + .42), timber(1))
        box(*((.42, .06, .06) if alongx else (.06, .42, .06)), (p.x, p.y, zf + .85), timber())
    for k in range(n + 1): p = a + d * (.03 + (L - .06) * k / n) + f * walk; C.upright(p.x, p.y, zf, zt - .02, .036)
    p = mid + f * (depth / 2 + walk); box(*((L, .07, .07) if alongx else (.07, L, .07)), (p.x, p.y, zt + .01), timber())
    back = a - f * (depth + .08); eav = a + f * (walk + .16); rid = a - f * depth * .5; zb = zt + (zr - zt) * .45
    e0, e1 = eav - d * .08 + UPZ * (zt - .06), eav + d * (L + .08) + UPZ * (zt - .06)
    pent(e0, e1, (rid - eav) + UPZ * (zr - zt + .06), 7); pent(back + d * (L + .08) + UPZ * zb, back - d * .08 + UPZ * zb, (rid - back) + UPZ * (zr - zb), 3)
    at = (lambda u, z, e: np.array(a)[None] + np.outer(u, d) + np.outer(e + .012, f) + np.outer(z + zf, (0, 0, 1)))      # the front of the cells: old whitewash over the brick, a red foot
    doors = [L * (k + .5) / n for k in range(n)]; C.limewash(at, L, zt - zf, lambda u, z: any(abs(u - c) < .15 for c in doors) and z < .80, 3 + n + int(alongx), .20, '#e9e2d0')
    C.ridge([rid - d * .09 + UPZ * (zr + .02), rid + d * (L + .09) + UPZ * (zr + .02)], .038, mat('#8f4f3a', .85, noise=.2, scale=20))
    for q in (a, b):      # the gable of each end
        mesh([q + UPZ * zt, q - f * depth + UPZ * zt, q - f * depth + UPZ * zb, q - f * depth * .5 + UPZ * zr, q + UPZ * (zt + (zr - zt) * (1 - .5 * depth / (.5 * depth + walk + .16)))], [(0, 1, 2, 3, 4)], mat('#8f5a44', .95, noise=.2, scale=14), smooth=False)


def round_(x0, x1, y0, y1, a0, a1, b0, b1):
    """The four pieces of the field x0..x1, y0..y1 that lie round the hole a0..a1, b0..b1."""
    return [(x0, a0, y0, y1), (a1, x1, y0, y1), (a0, a1, y0, b0), (a0, a1, b1, y1)]


def tank(x0, x1, y0, y1, zf):
    """Water kept for washing and for the garden: a stone kerb, and three steps going down to it on every side."""
    for k, (c, z) in enumerate((('#b3a892', zf + .07), ('#a59a84', zf - .005), ('#8c8a72', zf - .075))):
        i = .10 * k; o = .10 * (k + 1); m = mat(c, .9, noise=.3, scale=9, bump=.4)
        for a0, a1, b0, b1 in round_(x0 + i, x1 - i, y0 + i, y1 - i, x0 + o, x1 - o, y0 + o, y1 - o): box(a1 - a0, b1 - b0, z, ((a0 + a1) / 2, (b0 + b1) / 2, z / 2), m, jitter=.004)
    box(x1 - x0 - .58, y1 - y0 - .58, .024, ((x0 + x1) / 2, (y0 + y1) / 2, .012), mat('#2f4a46', .5, noise=.2, scale=3))


def courtpalm(x, y, z):
    """One coconut palm, as stands in every yard of the islands. It grows out of the paving: nothing is built round it and nothing hangs on it."""
    import palms as P
    old = set(o.name for o in bpy.data.objects); P.coconut1((0, 0), 3.05, (.30, -.16), .10, 19, 1.12, 7, 2, 25, 0, 20, 0, .4); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name not in old and not o.parent: o.matrix_world = Matrix.Translation((x, y, z)) @ o.matrix_world
    bpy.context.view_layer.update()
    loft([(0, .23, .23), (.012, .20, .20)], mat('#7c6448', 1, noise=.5, scale=14), None, (x, y, z), seg=12, sub=1)      # bare earth where no stone was laid


def monastery_sumatra():
    """The roofs of the monastery are old: tiles gone brown and grey, lichen on them. The tiles of age2 are put back afterwards."""
    keep = T2.TILE, T2.OLD; T2.TILE = [lin(c) for c in ('#8c5a46', '#80523e', '#966650', '#784c3a')]; T2.OLD = [lin(c) for c in ('#6f6658', '#7a705c', '#666250', '#807460', '#6c6c4c')]
    try: monastery_()
    finally: T2.TILE, T2.OLD = keep


def monastery_():
    """A court: the cells of the monks along two sides, a hall where they meet, a tank of water with steps, one palm. Nothing else."""
    zf = .11; Hh = 2.80; zt = zf + 1.06; zr = zt + .56; tx0, tx1, ty0, ty1 = -1.02, .62, -2.42, -1.06
    B = H.Blocks(); n = 1; x0 = y0 = -Hh - .06; x1 = y1 = Hh + .06; fill = mat(OLDBR[3], .95, noise=.2, scale=8)      # coast2.plinth, with a hole for the tank
    for a0, a1, b0, b1 in round_(x0 + .06, x1 - .06, y0 + .06, y1 - .06, tx0, tx1, ty0, ty1): box(a1 - a0, b1 - b0, zf - .01, ((a0 + a1) / 2, (b0 + b1) / 2, (zf - .01) / 2), fill)
    H.bricks(B, x0, y0 + .055, x1 - .11, y0 + .055, 0, n, .20, zf / n, .11, OLDBR); H.bricks(B, x1 - .055, y0, x1 - .055, y1, 0, n, .20, zf / n, .11, OLDBR)
    H.bricks(B, x0 + .055, y0 + .11, x0 + .055, y1 - .11, 0, 1, .40, zf, .11, OLDBR); H.bricks(B, x0, y1 - .055, x1 - .11, y1 - .055, 0, 1, .40, zf, .11, OLDBR); B.done()
    B = H.Blocks(); under = mat('#6e6452', 1, noise=.2, scale=6); FLAGST = ('#a39a84', '#978d78', '#ada38c', '#9c917a', '#8e8570', '#a08672')      # the court is laid with grey stone, a brick here and there
    for a0, a1, b0, b1 in round_(-1.40, Hh - .16, -Hh + .16, 1.42, tx0, tx1, ty0, ty1): T2.pave(B, a0, a1, b0, b1, zf + .002, .21, .105, FLAGST)
    for a0, a1, b0, b1 in round_(-Hh + .1, Hh - .1, -Hh + .1, Hh - .1, tx0, tx1, ty0, ty1): box(a1 - a0, b1 - b0, .012, ((a0 + a1) / 2, (b0 + b1) / 2, zf - .003), under)
    B.done()
    # the low wall towards us, with the way in through it on the right: two piers, a beam, a small roof
    B = H.Blocks(); wz = zf + .50; gy = -.62
    T2.brick_wall(B, 0, -Hh + .07, Hh, .08, zf, wz, OLDBR); T2.brick_wall(B, Hh - .07, (-Hh + gy - .42) / 2, .08, (gy - .42 + Hh) / 2, zf, wz, OLDBR); T2.brick_wall(B, Hh - .07, (Hh + gy + .42) / 2, .08, (Hh - gy - .42) / 2, zf, wz, OLDBR)
    for y in (gy - .42, gy + .42): T2.brick_wall(B, Hh - .07, y, .13, .13, zf, zf + 1.22, OLDBR)
    cop = mat('#a39a88', .9, noise=.25, scale=10); box(2 * Hh + .04, .21, .045, (0, -Hh + .07, wz + .02), cop); box(.21, gy - .55 + Hh - .18, .045, (Hh - .07, (-Hh + gy - .55) / 2 + .09, wz + .02), cop); box(.21, Hh - gy - .55, .045, (Hh - .07, (Hh + gy + .55) / 2, wz + .02), cop)
    box(.24, 1.14, .09, (Hh - .07, gy, zf + 1.26), timber()); T2.hip(Hh - .07, gy, .36, .74, .46, zf + 1.30, zf + 1.66, 3, small=True, axis='y')
    C.steps(Hh + .06, gy, 'y', 1, .52, 1, zf, .12, ('#b9ad98', '#a89c88'))
    # the hall at the corner, higher than the cells; then the two rows
    hx0, hx1, hy0, hy1, hz = -2.66, -.82, .82, 2.66, zf + 1.42
    T2.brick_wall(B, (hx0 + hx1) / 2, (hy0 + hy1) / 2, (hx1 - hx0) / 2, (hy1 - hy0) / 2, zf, hz, OLDBR)
    cellrow(B, (hx1, 1.84), (2.62, 1.84), .80, (0, -1), zf, zt, 5, zr); cellrow(B, (-1.84, -2.62), (-1.84, hy0), .80, (1, 0), zf, zt, 5, zr)
    B.done()
    C.limewash(D.flat((hx0, hy0 - .012, zf), (1, 0, 0), (0, -1, 0)), hx1 - hx0, hz - zf, None, 21, .22, '#e9e2d0'); C.limewash(D.flat((hx1 + .012, hy0, zf), (0, 1, 0), (1, 0, 0)), hy1 - hy0, hz - zf, None, 22, .22, '#e9e2d0')
    box(.07, .07, hz - zf, (hx1 - .01, hy0 + .01, (zf + hz) / 2), mat('#d9d2c0', .95, noise=.1, scale=6))
    C.doorway((-1.12, hy0 - .02, zf), 'x', -1, .34, .92, 0); C.opening((hx1 + .02, 1.14, zf + .66), 'y', 1, .22, .34, 3)
    box(hx1 - hx0 + .12, hy1 - hy0 + .12, .06, ((hx0 + hx1) / 2, (hy0 + hy1) / 2, hz + .03), cop)
    T2.hip((hx0 + hx1) / 2, (hy0 + hy1) / 2, (hx1 - hx0) / 2 + .26, (hy1 - hy0) / 2 + .26, .42, hz + .04, hz + .86, 6)
    # the outer wall was whitewashed once; the rain has had most of it
    lw = '#d9cfb6'; C.limewash(D.flat((-Hh, -Hh - .034, zf), (1, 0, 0), (0, -1, 0)), 2 * Hh, wz - zf, None, 31, .2, lw)
    C.limewash(D.flat((Hh + .034, -Hh, zf), (0, 1, 0), (1, 0, 0)), gy - .55 + Hh, wz - zf, None, 32, .2, lw); C.limewash(D.flat((Hh + .034, gy + .55, zf), (0, 1, 0), (1, 0, 0)), Hh - gy - .55, wz - zf, None, 33, .2, lw)
    box(.062, .062, wz - zf, (Hh + .005, -Hh - .005, (zf + wz) / 2), mat('#d2c8b0', .95, noise=.1, scale=6))      # the corner where the two washed faces meet
    # in the court
    tank(tx0, tx1, ty0, ty1, zf); courtpalm(1.42, -.30, zf)
    for i, (x, y, s) in enumerate(((-.62, .58, 1.2), (-.40, .52, .95), (2.40, 1.22, 1.1), (1.90, .96, 1.15), (2.14, .84, .9))): D.pot(x, y, s, ('#8a452a', '#7a3c26', '#96502e')[i % 3], zf + .005, False)
    box(.70, .18, .04, (1.86, -2.36, zf + .22), timber(1)); box(.07, .16, .20, (1.58, -2.36, zf + .10), timber()); box(.07, .16, .20, (2.14, -2.36, zf + .10), timber())      # a bench in the shade of the wall


SCN = dict(group='decor', size=1, side=80, colours=40)
GATE = dict(size=4, side=40, up=184, colours=96)
THINGS = {'vengihall': dict(fn=vengihall, size=4, up=240, side=220, colours=88), 'cholacamp': dict(fn=cholacamp, size=3, up=150, side=120, colours=80),
          'roadend': dict(SCN, fn=roadend, up=80), 'stilthouse': dict(fn=stilthouse, size=2, up=190, side=140),
          'islandpalace': dict(fn=islandpalace, size=4, up=270, side=230, colours=110),
          'wargate': dict(GATE, fn=wargate), 'wargate_open': dict(GATE, fn=lambda: wargate(True)), 'wargate_y': dict(GATE, fn=W.mirrored(wargate)), 'wargate_y_open': dict(GATE, fn=W.mirrored(lambda: wargate(True))),
          'monastery_sumatra': dict(fn=monastery_sumatra, size=6, up=300, side=200, colours=110)}
SUFFER = ('vengihall', 'cholacamp', 'stilthouse', 'islandpalace')        # the monastery is never harmed; the gate is taken down, not broken; the road's end is a heap of stones already
# what outlives the fire (ruin.KEEP): boxes x0, x1, y0, y1, top
KEEP = {'vengihall': [(-2.1, 2.1, -2.1, 2.1, .46), (.5, 1.3, -1.95, -1.65, .32), (-1.5, -.8, -2, -1.6, .4)], 'cholacamp': [(-.4, .7, -1.0, -.3, .36), (.4, 1.45, -.5, .6, .34), (-1.4, -.3, -1.4, -.6, .14)],
        'islandpalace': [(-2, 2, -2.3, 2, .30)],
        'stilthouse': [(-1, 1, -1, 1, .12), (.45, 1.0, -1.0, -.5, .40), (-1, -.2, -1.05, -.7, .40)]}
PLAIN = ('monastery_sumatra', 'roadend')        # no colour of a side anywhere on them
FLAGS = {'islandpalace': (1.76, -1.74), 'vengihall': (1.84, 1.66), 'cholacamp': (-1.30, 1.34), 'stilthouse': (.90, .86)}


def calmed(f):
    """The shadow without loose specks (as rise.calm): a pixel keeps to what most of its neighbours are."""
    def go(ground, w, h): rgb, cov, sh = f(ground, w, h); return rgb, cov, (np.array(Image.fromarray(((sh > .25) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127).astype(np.float32)
    return go


def unteam(path):
    """For a picture that must carry no colour of a side: dark red-brown brick in shadow can fall inside what the game takes for magenta
    (js/sprites.js: red and blue near each other, little green). Such pixels get less blue, which nobody sees, and the game leaves them alone."""
    a = np.array(Image.open(path).convert('RGBA')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; m = np.maximum(r, b); t = (m >= 20) & (g <= m * .64) & (abs(r - b) <= m * .47) & (a[..., 3] > 0)
    a[..., 2] = np.where(t & (r >= b), np.minimum(b, (r * .5).astype(int)), b); a[..., 0] = np.where(t & (r < b), np.minimum(r, (b * .5).astype(int)), r); save_png(Image.fromarray(a.astype(np.uint8)), path); print('no colour of a side:', int(t.sum()), 'pixels moved')


def burns(names):
    """As tools/fireplaces.py does it, for these alone and through the lock."""
    sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(pa.ROOT, 'tools')); import fireplaces as FP
    got = {k: FP.places(k) for k in names if k in FP.M['hurts']}
    def edit(m):
        for k, v in got.items(): m['hurts'][k]['burns'] = v
    pa.manifest(edit); print(got)


NEAR = {'islandpalace': ('stilthouse', 'town_a2'), 'vengihall': ('house_a2', 'town_a2'), 'cholacamp': ('camp_a6', 'barracks'), 'roadend': ('stoneheap', 'house'), 'stilthouse': ('house', 'keralahouse2'), 'monastery_sumatra': ('town_a2', 'wonder_a2'),
        'wargate': ('gate_x', 'gate_x_a2'), 'wargate_open': ('gate_x_open', 'gate_x_open_a2'), 'wargate_y': ('gate_y', 'gate_y_a2'), 'wargate_y_open': ('gate_y_open', 'gate_y_open_a2')}


def proofs():
    """docs/figures/<name>.png: the picture as packed (two sprite pixels to one of the map) on its plot, its damaged states and what is left; below, at the size of the game, between two buildings the game has already, each on its plot, and a swordsman."""
    from PIL import ImageDraw
    sys.argv = sys.argv[:1]; sys.path.insert(0, os.path.join(pa.ROOT, 'tools')); import fireplaces as FP
    Mf = FP.M; G = (98, 128, 58, 255); out = os.path.join(pa.ROOT, 'docs', 'figures'); cut = lambda f, r: (Image.open(os.path.join(SPR, f)).convert('RGBA').crop((r[0], r[1], r[0] + r[2], r[1] + r[3])), r[4], r[5])
    def whole(k): e = Mf['buildings'].get(k) or Mf['decor'][k]; return cut(e['file'], [0, 0, e['w'], e['h'], e['ax'], e['ay']])
    def plot(k):      # tiles along x and along y
        if 'gate' in k: return (1, 4) if '_y' in k else (4, 1)
        n = THINGS[k]['size'] if k in THINGS else {'house': 2, 'town': 4, 'wonder': 6, 'barracks': 3, 'camp': 3, 'keralahouse2': 2, 'stoneheap': 1}[k.split('_a')[0]]; return (n, n)
    u = Mf['units']['swordsman']; man = cut(u['file'], u['frames'][30])
    def row(items, k, gap=14):
        """items: (image, ax, ay, plot or None, label); k: enlargement. All stand on one line."""
        up = max(ay for _, _, ay, _, _ in items); down = max(im.height - ay for im, _, ay, _, _ in items); Wd = sum(im.width for im, *_ in items) + gap * (len(items) + 1); v = Image.new('RGBA', (Wd, up + down + 30), G); d = ImageDraw.Draw(v); x = gap
        for im, ax, ay, n, label in items:
            if n: a, b = n[0] * 2, n[1] * 2; cx, cy = x + ax, up + 14; d.polygon([(cx + (a - b) * 16, cy - (a + b) * 8), (cx + (a + b) * 16, cy + (a - b) * 8), (cx - (a - b) * 16, cy + (a + b) * 8), (cx - (a + b) * 16, cy - (a - b) * 8)], outline=(170, 190, 110, 255))
            v.alpha_composite(colours(im), (x, up + 14 - ay)); x += im.width + gap
        v = v.resize((int(v.width * k), int(v.height * k)), Image.NEAREST if k >= 1 else Image.BOX); d = ImageDraw.Draw(v); x = gap
        for im, ax, ay, n, label in items: d.text((int(x * k) + 2, 2), label, fill=(240, 240, 220, 255)); x += im.width + gap
        return v
    for k, t in THINGS.items():
        if k not in Mf['buildings'] and k not in Mf.get('decor', {}): continue
        top = [(*whole(k), plot(k), k)]
        if k in Mf.get('hurts', {}):
            for i, lab in enumerate(('battered', 'broken')): a, ax, ay, _ = FP.whole(k, i); top.append((Image.fromarray(a.astype(np.uint8)), ax, ay, None, lab))
        if k in Mf.get('falls', {}): e = Mf['falls'][k]; top.append((*cut(e['file'], e['frames'][-1]), None, 'what is left'))
        if k in Mf.get('rises', {}): e = Mf['rises'][k]; top += [(*cut(e['file'], f), None, 'rising %d' % (i + 1)) for i, f in enumerate(e['frames'])][1::2]
        near = NEAR[k]; low = [(*whole(near[0]), plot(near[0]), near[0]), (*whole(k), plot(k), k + ', as in the game'), (*man, None, ''), (*whole(near[1]), plot(near[1]), near[1])]
        a, b = row(top, 2 if t.get('group') == 'decor' else 1), row(low, .5); v = Image.new('RGBA', (max(a.width, b.width), a.height + b.height + 6), G); v.alpha_composite(a); v.alpha_composite(b, (0, a.height + 6)); v.convert('RGB').save(os.path.join(out, k + '.png')); print('proof', k, v.size)


if __name__ == '__main__':
    if NAME == 'burns': burns(SUFFER)
    elif NAME == 'proofs': proofs()
    elif PART:
        if NAME not in SUFFER: sys.exit(NAME + ' has no damaged, fallen or rising picture: ' + ('it is never a target' if NAME.startswith('monastery') else 'it is taken down, not broken' if NAME.startswith('wargate') else 'it is a heap of stones'))
        if PART in ('_rise', '_grow') and NAME == 'cholacamp': sys.exit('a camp is pitched in an hour and gone in a week: it has no rising and no mossy picture (rise.py would put a scaffold round the tent)')
        import rise as Q
        Q.THINGS.update(THINGS); Q.LATE |= set('hearth spearlog ladder steps knob gem gemband leafcrest'.split()); Q.ROOFT |= {'cadjan', 'eave', 'pent'}; sys.argv[2] = ASK if PART == '_fall' else NAME
        if PART == '_rise':      # the flag stands where the finished building has it; stone for the raw walls of the hall, poles and wattle for the others
            Q.SPEC[NAME] = dict(flag=FLAGS[NAME], **({} if NAME == 'vengihall' else dict(wall='wattle')))
            if NAME == 'vengihall': Q.RAW[1] = STONE
            Q.run_rise(); sys.exit()
        import hurt as HU, ruin
        ruin.KEEP.update(KEEP)
        if NAME == 'vengihall': HU.RAWS[1] = STONE; HU.DUST[1] = '#8d8270'
        else: HU.WOOD = True      # posts, planks, cloth and leaves: no bricks to fall
        HU.render_layers = calmed(HU.render_layers)
        if PART == '_grow': import grow; grow.render_layers = calmed(grow.render_layers); grow.run_grow()
        else: HU.run_hurt()
    else:
        import kit; kit.render_layers = calmed(kit.render_layers); plain = NAME in PLAIN
        if plain: pa.team_of = lambda rgb: np.zeros(rgb.shape[:-1], bool)      # nothing on it is the cloth of a side
        run(THINGS)
        if plain: unteam(os.path.join(pa.OUT, NAME + '.png'))
