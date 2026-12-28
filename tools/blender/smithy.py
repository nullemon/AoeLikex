"""The Weapon Smithy in the three ages in which it stands (smithy_a2, smithy_a3, smithy_a4). See kit.py for how to run.

What marks it in every age: the tall clay furnace with its glowing mouth, in which the steel is made in small sealed crucibles; the open forge with its two skin bellows;
an anvil in the court with the smith sitting beside it, as smiths of the country do, and a striker with the long hammer; a rack of finished blades, a stand with a coat of
mail, a trough to quench the steel, and charcoal. A raised roof lets the smoke out. What it rests on: docs/buildings/smithy.md.
The smiths are part of the picture and never harmed: in the pictures of fire and of the fall they are simply not there (PEOPLE in vidya.py)."""
from kit import *
import bld_hall as H, bld_military as M, houses as D, age2 as T2, age3 as T3, age4 as T4, bazaar as BZ, vidya as VD
from vidya import scholar, SKINS, COTTON

rnd = T3.rnd
IRON = lambda: mat('#4a4f57', .45, .35, .15, 10, .2)
STEEL = lambda: mat('#cfd9e2', .28, .35)
CLAY = lambda: mat('#b5764a', .95, noise=.25, scale=9, bump=.6)
SOOTY = lambda: mat('#3a2a20', 1, noise=.3, scale=9)
HIDE = lambda: mat('#8a5c38', .8, noise=.2, scale=10)
COAL = lambda k=0: mat(['#26221f', '#34302c', '#1b1816'][k % 3], .85, noise=.3, scale=30)


def glow(c='#ff8a1e', k=1.6):
    """What is red-hot shines by itself, in the shade of a roof too."""
    import bpy
    n = 'glow' + c + str(k); m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree; b = N.nodes.get('Principled BSDF'); q = (*lin(c), 1); b.inputs['Base Color'].default_value = q; b.inputs['Emission Color'].default_value = q; b.inputs['Emission Strength'].default_value = k
    return m


# ------------------------------------------------------------------ the things of a smith
def embers(x, y, z, r, n=26):
    """A bed of charcoal, black outside and glowing in the middle."""
    ball(r, glow('#e8560f', 1.2), None, (x, y, z), (1, 1, .30), seg=14)
    for k in range(n):
        a, q = rnd.uniform(0, 6.28), r * math.sqrt(rnd.random()); hot = q < r * .62; ball(rnd.uniform(.022, .036), glow(rnd.choice(['#ffb03a', '#ff8a1e', '#ffd868']), 1.5) if hot and k % 4 else COAL(k), None, (x + q * math.cos(a), y + q * math.sin(a), z + .30 * r * (1 - (q / r) ** 2) + .012), (1, .8, .7), seg=6)


def shaft(x, y, r=.36, h=1.5, z=.0, m=None, bands=3, face=-60, mouth=True):
    """The steel furnace: a tapering shaft of clay with hoops, black at the rim, and at its foot the mouth where the fire is seen."""
    m = m or CLAY(); loft([(0, r * 1.12, r * 1.12), (.10, r * 1.06, r * 1.06), (h * .35, r * .92, r * .92), (h * .75, r * .66, r * .66), (h * .94, r * .58, r * .58), (h, r * .66, r * .66)], m, None, (x, y, z), seg=28, sub=3)
    for k in range(bands): q = .28 + k * .24; rr = r * (1.0 - .46 * q) + .02; tube(ringpts(rr, rr, z + h * q, n=26, cx=x, cy=y), .026, mat('#96603a', .95, noise=.2, scale=12), None, 6, True)
    loft([(0, r * .57, r * .57), (.02, r * .52, r * .52)], SOOTY(), None, (x, y, z + h), seg=20, sub=1); ball(r * .40, glow('#f0640f', 1.3), None, (x, y, z + h + .005), (1, 1, .16), seg=14)
    for k in range(9): a = k * .7; ball(r * .16, SOOTY(), None, (x + r * .60 * math.cos(a), y + r * .60 * math.sin(a), z + h * .985), (1, 1, .5), seg=6)
    if mouth:
        J = M.turned((x, y, z), (0, 0, face + 90)); w = r * .52; o = -r * 1.0                       # the mouth faces the court
        ball(1, mat('#7c4c30', 1, noise=.2), J, (0, o + .05, .24), (w + .07, .14, .25), seg=16); ball(1, glow('#d8480c', 1.1), J, (0, o + .01, .22), (w, .135, .19), seg=16); ball(1, glow('#ffb63c', 2.0), J, (0, o - .02, .17), (w * .62, .13, .10), seg=12)
        for k in range(7): ball(.035, COAL(k) if k % 2 else glow(), J, (-.15 + .05 * k, o - .15 - .02 * (k % 2), .025), (1, .8, .7), seg=6)


def bellows(x, y, z, rot=0, s=1.):
    """Two round skin bellows side by side, worked by turns, their clay pipes running into the fire (local +Y)."""
    J = M.turned((x, y, z), (0, 0, rot)); J.scale = (s,) * 3
    for e, h in ((-1, .24), (1, .15)):
        loft([(0, .13, .13), (h * .3, .145, .145), (h * .55, .12, .12), (h * .8, .13, .13), (h, .06, .06)], HIDE(), J, (e * .15, 0, 0), seg=16, sub=2, fold=.06, nfold=9); tube(ringpts(.135, .135, .03, n=16, cx=e * .15), .016, M.rope(), J, 5, True)
        rod((e * .15, 0, h), (e * .15, 0, h + .10), .018, M.wood(2), J, seg=6); rod((e * .13, .12, .05), (e * .04, .36, .06), .034, CLAY(), J, seg=8)


def anvil(x, y, z=.0, s=1., hot=True, rot=35):
    """A square iron anvil sunk in a block of wood, a red-hot blade on it."""
    J = M.turned((x, y, z), (0, 0, rot)); J.scale = (s,) * 3; rod((0, 0, 0), (0, 0, .20), .17, M.wood(1), J, seg=14); rod((0, 0, .20), (0, 0, .204), .155, mat('#c39a62', .9), J, seg=14); tube(ringpts(.172, .172, .15, n=18), .014, IRON(), J, 5, True)
    loft([(0, .075, .06), (.10, .10, .075), (.13, .13, .085)], IRON(), J, (0, 0, .20), sq=6, seg=16, sub=1)
    if hot: box(.46, .052, .022, (.10, 0, .345), glow('#ff9426', 1.8), J); box(.12, .056, .023, (.29, 0, .345), glow('#ffd66a', 2.2), J); box(.24, .04, .02, (-.22, 0, .345), IRON(), J)


def hammer(x, y, z, rot=0, L=.42, parent=None, up=0):
    J = M.turned((x, y, z), (0, up, rot), parent); rod((0, 0, 0), (L, 0, 0), .017, M.wood(3), J, seg=6); box(.075, .17, .075, (L, 0, 0), IRON(), J)


def talwar(J, x, y, z, L=.62, lean=8, curve=0., k=0):
    """A blade standing on its point in a rack, hilt up."""
    n = 7; P = [((x + math.sin(R(lean)) * L * t + curve * math.sin(math.pi * t)), y, z + L * t) for t in (i / n for i in range(n + 1))]; w = .030
    V, F = [], []
    for i, p in enumerate(P): b = w * (.25 + .75 * min(1, i / 2.)); V += [(p[0] - b, p[1], p[2]), (p[0], p[1] - .010, p[2]), (p[0] + b, p[1], p[2]), (p[0], p[1] + .010, p[2])]
    for i in range(n): F += [(4 * i + a, 4 * i + (a + 1) % 4, 4 * i + 4 + (a + 1) % 4, 4 * i + 4 + a) for a in range(4)]
    mesh(V, F, STEEL(), J, smooth=False); q = P[-1]; br = VD.BRASS(); box(.13, .035, .022, (q[0], y, q[2] + .01), br, J); rod((q[0], y, q[2] + .01), (q[0] + .012, y, q[2] + .12), .017, mat(['#7d1f1a', '#3b2a1c', '#2f5a3a'][k % 3], .7), J, seg=6); ball(.030, br, J, (q[0] + .014, y, q[2] + .135), (1, 1, .55), seg=8)


def bladerack(x, y, rot=0, n=6, curve=0., L=.62):
    """Finished blades on a trestle in the yard, and spear heads below."""
    J = M.turned((x, y, 0), (0, 0, rot)); w = n * .15 + .08; M.trestle(w, .60, J, (.18, .54))
    for k in range(n): talwar(J, (k - (n - 1) / 2) * .15 - .04, -.12, .05, L + rnd.uniform(-.03, .03), 6, curve, k)


def mailcoat(x, y, z=.0, rot=0, plates=False, s=1.):
    """A coat of mail on a cross of wood, a round helmet above it."""
    J = M.turned((x, y, z), (0, 0, rot)); J.scale = (s,) * 3; rod((0, 0, 0), (0, 0, .95), .028, M.wood(), J, seg=8); rod((-.27, 0, .80), (.27, 0, .80), .028, M.wood(1), J, seg=8)
    for a in (45, 135, 225, 315): rod((.17 * math.cos(R(a)), .17 * math.sin(R(a)), 0), (0, 0, .15), .02, M.wood(2), J, seg=6)
    ml = mat('#9aa5b0', .42, .35, .35, 46, .9); loft([(.26, .20, .13), (.34, .185, .12), (.52, .15, .105), (.70, .175, .11), (.82, .15, .09), (.87, .06, .05)], ml, J, seg=22, sub=3, fold=.05, nfold=8)
    for e in (-1, 1): rod((e * .12, 0, .80), (e * .29, 0, .66), .068, ml, J, r2=.058, seg=10)
    tube([(.20 * math.cos(a), .13 * math.sin(a), .27) for a in (k * math.pi / 10 for k in range(20))], .013, VD.BRASS(), J, 5, True); tube([(.155 * math.cos(a), .112 * math.sin(a), .53) for a in (k * math.pi / 10 for k in range(20))], .020, mat(TEAM, .8), J, 6, True)
    if plates: box(.17, .02, .22, (0, -.125, .66), STEEL(), J); tube([(-.085, -.137, .55), (.085, -.137, .55), (.085, -.137, .77), (-.085, -.137, .77)], .010, VD.BRASS(), J, 5, True); ball(.03, VD.BRASS(), J, (0, -.137, .66), (1, .4, 1), seg=8)
    loft([(0, .088, .088), (.07, .085, .085), (.13, .055, .055), (.17, .015, .015), (.23, .006, .006)], STEEL(), J, (0, 0, .95), seg=18, sub=3); tube(ringpts(.09, .09, .955, n=18), .013, VD.BRASS(), J, 5, True)


def horsemail(x, y, z=.0, rot=0):
    """Padded armour for a horse, laid over a beam to dry: quilted cloth of the owner's colour with a face plate beside it."""
    J = M.turned((x, y, z), (0, 0, rot)); M.trestle(.62, .44, J, (.42,), .13); H_ = [(-.27, -.20, .16), (-.27, -.13, .34), (-.27, -.03, .46), (-.27, .06, .46), (-.27, .16, .32), (-.27, .22, .16)]
    V = [(q[0] + .54 * i / 8, q[1] - .008 * (i % 2), q[2] - .012 * (i % 2)) for q in H_ for i in range(9)]; mesh(V, [(9 * j + i, 9 * j + i + 1, 9 * j + i + 10, 9 * j + i + 9) for j in range(5) for i in range(8)], mat(TEAM, .9), J, smooth=False)
    for i in range(0, 9, 2): tube([(q[0] + .54 * i / 8, q[1] - .014, q[2] + .012) for q in H_], .009, mat('#e9d9b0', .9), J, 5)
    tube([(-.27, -.205, .16), (.27, -.205, .16)], .017, VD.BRASS(), J, 5)


def charcoal(x, y, r=.24, h=.16, n=70):
    ball(1, COAL(2), None, (x, y, .02), (r * .9, r * .9, h * .85), seg=14)
    for k in range(n): a, q = rnd.uniform(0, 6.28), r * math.sqrt(rnd.random()); ball(rnd.uniform(.025, .045), COAL(k), None, (x + q * math.cos(a), y + q * math.sin(a), .02 + h * (1 - (q / r) ** 2) + .01), (1.5, .7, .7), (0, 0, rnd.uniform(0, 180)), seg=6)


def crucibles(x, y, z=.0, n=5, rot=0):
    """Small sealed clay crucibles, one broken open to show the cake of steel."""
    J = M.turned((x, y, z), (0, 0, rot))
    for k in range(n): loft([(0, .035, .035), (.06, .055, .055), (.12, .050, .050), (.15, .02, .02)], mat(['#8a4a30', '#6d3a28', '#9c5a3a'][k % 3], .9, noise=.2, scale=14), J, ((k - n / 2) * .125, .02 * (k % 2), 0), seg=12, sub=2)
    ball(.055, IRON(), J, ((n / 2) * .125 + .03, -.02, .02), (1, 1, .55), seg=10)


def quench(x, y, z=.0, rot=0, L=.52, m=None):
    """The trough in which the hot steel is cooled."""
    J = M.turned((x, y, z), (0, 0, rot)); m = m or T2.STONED()
    for a, b, c, d in ((0, -.13, L, .05), (0, .13, L, .05), (-L / 2 + .025, 0, .05, .22), (L / 2 - .025, 0, .05, .22)): box(c, d, .22, (a, b, .11), m, J)
    box(L - .08, .22, .02, (0, 0, .175), mat('#4f9fc4', .15, 0, .1, 6), J)


def grindstone(x, y, z=.0, rot=0, r=.19):
    """A round stone turned on its axle, to give a blade its edge."""
    J = M.turned((x, y, z), (0, 0, rot))
    for e in (-1, 1): rod((e * .13, -.12, 0), (e * .13, 0, .27), .024, M.wood(1), J, seg=6); rod((e * .13, .12, 0), (e * .13, 0, .27), .024, M.wood(1), J, seg=6)
    rod((-.045, 0, .27), (.045, 0, .27), r, mat('#a49a8a', .9, noise=.2, scale=14), J, seg=24); rod((-.24, 0, .27), (.22, 0, .27), .020, M.wood(3), J, seg=6); rod((.22, 0, .27), (.22, 0, .37), .016, M.wood(3), J, seg=6)


def tools(x, y, z, n=5, step=.17):
    """Hammers, tongs and a round shield hung on the wall behind the forge."""
    for k in range(n):
        u = x + k * step
        if k % 2: [rod((u + e * .016, y, z + .17), (u - e * .05, y - .005, z - .16), .012, STEEL(), seg=5) for e in (-1, 1)]
        else: rod((u, y, z + .16), (u, y, z - .14), .016, M.wood(3), seg=6); box(.13, .06, .06, (u, y, z + .14), IRON())


def smith(x, y, rot=0, z=.0, k=0, s=1., what='strike'):
    """A smith on his feet, facing +X before he is turned: bare chest, leather apron, short dhoti. strike: the long hammer is raised over his shoulder; carry: a basket of charcoal on his arm."""
    if not VD.PEOPLE: return None
    j = M.turned((x, y, z), (0, 0, rot)); j.scale = (s,) * 3; sk, dh, ap = mat(SKINS[k % 4], .7), mat(COTTON[k % 5], .9), mat('#6b4226', .85)
    for e, f in ((-1, .13), (1, -.10)): rod((0, e * .07, .50), (f * .6, e * .10, .26), .066, dh, j, r2=.052, seg=8); rod((f * .6, e * .10, .28), (f, e * .11, .04), .042, sk, j, r2=.030, seg=8); ball(.044, sk, j, (f + .04, e * .11, .025), (1.6, .9, .6), seg=8)
    loft([(.36, .105, .135), (.46, .105, .13), (.54, .095, .12)], dh, j, seg=14, sub=2, fold=.05, nfold=8); loft([(.50, .088, .115), (.60, .085, .12), (.76, .095, .150), (.84, .07, .12), (.87, .04, .05)], sk, j, (.01, 0, 0), seg=14, sub=3)
    box(.022, .19, .34, (.112, 0, .52), ap, j, (0, -4, 0)); tube(ringpts(.098, .125, .55, n=16), .016, mat('#8e2f24', .9), j, 5, True)
    rod((.02, 0, .84), (.035, 0, .93), .042, sk, j, seg=8); ball(.082, sk, j, (.045, 0, .975), (1, .92, 1.08), seg=14); ball(.086, mat('#1c1512', .8), j, (.03, 0, 1.0), (1, 1, .85), seg=12); tube(ringpts(.080, .080, 1.0, tilt=.0, n=16, cx=.034), .020, mat(['#e8dcc0', '#b9722a', '#d9c59a'][k % 3], .9), j, 6, True)
    if what == 'strike':
        a, b = (-.02, -.10, 1.13), (.02, .02, 1.22)
        for e, ha in ((-1, a), (1, b)): el = (.08, e * .20, .98); rod((.02, e * .145, .80), el, .038, sk, j, r2=.034, seg=8); rod(el, ha, .034, sk, j, r2=.028, seg=8); ball(.035, sk, j, ha, seg=8)
        rod((.16, .10, 1.10), (-.22, -.22, 1.27), .018, M.wood(3), j, seg=6); J = M.turned((-.22, -.22, 1.27), (0, 0, 40), j); box(.10, .20, .10, (0, 0, 0), IRON(), J)
    else:
        for e in (-1, 1): el = (.06, e * .20, .64); ha = (.22, e * .13, .60); rod((.02, e * .145, .80), el, .038, sk, j, r2=.034, seg=8); rod(el, ha, .034, sk, j, r2=.028, seg=8); ball(.034, sk, j, ha, seg=8)
        loft([(0, .10, .10), (.10, .15, .15)], mat('#b98543', .9, noise=.3, scale=18), j, (.27, 0, .52), seg=14, sub=1); ball(.135, COAL(), j, (.27, 0, .62), (1, 1, .4), seg=10)


def court(z=.03, curve=0., plates=False, stone=None):
    """The work in the open: anvil, the sitting smith and his striker, blades, mail, trough, charcoal."""
    anvil(.22, -.42, z, 1.05); scholar(-.12, -.56, 28, z, 1, s=.98, hand='write'); smith(.50, -.02, -118, z, 3, 1.0)
    if VD.PEOPLE: hammer(.02, -.50, z + .28, 8, .20)
    bladerack(-.84, -.78, 0, 6, curve); mailcoat(1.12, -.62, z, 18, plates); horsemail(.98, -1.16, z, 8); quench(.40, -1.04, z, 0, .46, stone); charcoal(-.18, -1.22, .21, .15); crucibles(1.16, .02, z, 4, 90)


# ------------------------------------------------------------------ II: the brick forge of the city
def smithy_a2():
    """Nagar Age: a pillared forge hall of brick under tiles, with a raised roof through which the smoke leaves, and beside it the tall clay furnace."""
    T2.TILE, T2.OLD, T2.mat = [lin(c) for c in ('#b26643', '#a65c3a', '#bd764f', '#9a5233')], [lin(c) for c in ('#7f5242', '#70503f', '#8b6150', '#665044')], mat
    B = T2.yard(1.45, 1.45); T2.pave(B, -1.43, 1.43, -1.43, .30); lacq = T2.LACQ(); X0, X1, Y0, Y1, F, G = -1.38, .36, .26, 1.38, .13, 1.22; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2
    box(2 * X + .08, 2 * Y + .08, F, (cx, cy, F / 2), T2.STONED()); T2.pave(B, X0, X1, Y0, Y1, F + .01); T2.brick_wall(B, cx, Y1 - .05, X, .09, F, G, faces='S'); T2.brick_wall(B, X1 - .07, cy + .26, .07, Y - .26, F, G); T2.window(X1, cy + .26, .78, 'E', .26, .34)
    for u in (X0 + .07, cx, X1 - .07): T2.column(u, Y0 + .06, F, G - .02, .056)
    box(2 * X + .26, .12, .10, (cx, Y0 + .06, G + .02), lacq); box(.12, 2 * Y + .2, .10, (X1 - .07, cy, G + .02), lacq)
    T2.hip(cx, cy, X + .24, Y + .24, .46, G + .05, G + .58, 5); zl = G + .44
    for a in (-1, 1):
        for b in (-1, 1): rod((cx + a * .42, cy + b * .22, zl), (cx + a * .42, cy + b * .22, zl + .34), .032, lacq, seg=8)
    box(.92, .52, .16, (cx, cy, zl + .08), SOOTY()); T2.hip(cx, cy, .62, .42, .30, zl + .30, zl + .66, 3, small=True); [T2.finial(cx + u, cy, zl + .70, .055) for u in (-.30, .30)]
    # the forge under the roof
    B.done(); B = H.Blocks(); T2.brick_wall(B, cx - .20, cy + .06, .30, .24, F, F + .40); embers(cx - .20, cy + .04, F + .43, .20); bellows(cx - .20, Y0 + .20, F, 0, .95); tools(X0 + .30, Y1 - .17, F + .78, 8); scholar(cx + .34, cy - .20, 172, F, 5, s=.92, hand='write')
    # the furnace on its brick foot
    fx, fy = .96, .90; T2.brick_wall(B, fx, fy, .44, .44, .02, .20); box(.92, .92, .04, (fx, fy, .21), T2.STONED()); shaft(fx, fy, .37, 1.46, .22, face=-68); court()
    M.banner(-1.24, -1.10, 1.8, .42, .80); [M.sack(.52 + .02 * k, .62 + .22 * k, .03, 80, .8, True, k) for k in range(2)]; D.pot(-1.30, .02, .8, '#a8502c'); B.done()


# ------------------------------------------------------------------ III: the stone forge
def smithy_a3():
    """Kila Age: a forge hall of carved stone pillars under slabs, a stone kiosk over the smoke hole, and a furnace of clay in a jacket of granite."""
    S = T3.yard(1.45, 1.45); T3.flat(S, -1.43, 1.43, -1.43, .22, .035, T3.GRAN, .30); X0, X1, Y0, Y1, F, G = -1.36, .34, .30, 1.36, .22, 1.24; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2
    T3.plinth(S, cx, cy, X, Y, .02, F, T3.GRAN); S.wall(cx, Y1 - .05, X, .08, F, G, T3.SAND); S.wall(X1 - .07, cy + .26, .07, Y - .26, F, G, T3.SAND); T3.screen(S, X1, cy + .26, .80, 'E', .28, .36)
    for u in (X0 + .08, cx - .02, X1 - .08): T3.column(S, u, Y0 + .07, F, G - .05, .058, 'x')
    S.add(cx, Y0 + .07, G, 2 * X, .13, .10, T3.SAND); S.add(X1 - .07, cy, G, .13, 2 * Y, .10, T3.SAND)
    z = T3.eave(S, cx, cy, X, Y, G + .05, .20, .13, kud=.42, r=.045); T3.slabs(S, cx, cy, X + .02, Y + .02, .50, .30, z - .05, z + .22, 2, .24); a, b = .48, .28; zl = z + .20
    S.add(cx, cy, zl + .03, 2 * a + .1, 2 * b + .1, .06, T3.SAND); box(2 * a - .06, 2 * b - .06, .26, (cx, cy, zl + .16), SOOTY())
    for u in (-a + .05, 0, a - .05):
        for v in (-b + .05, b - .05): S.add(cx + u, cy + v, zl + .20, .08, .08, .30, T3.SAND)
    q = T3.eave(S, cx, cy, a, b, zl + .36, .13, .09, kud=.40, r=.036); T3.slabs(S, cx, cy, a + .06, b + .06, a - .20, .05, q - .03, q + .22, 2, .20); [T3.finial(cx + u, cy, q + .24, .058) for u in (-.24, 0, .24)]
    S.done(); S = T3.Stone(); S.wall(cx - .20, cy + .08, .30, .24, F, F + .38, T3.GRAN); embers(cx - .20, cy + .06, F + .41, .20); bellows(cx - .20, Y0 + .24, F, 0, .95); tools(X0 + .30, Y1 - .15, F + .76, 8); scholar(cx + .34, cy - .16, 172, F, 5, s=.92, hand='write')
    fx, fy = .96, .92; T3.plinth(S, fx, fy, .43, .43, .02, .22, T3.GRAN, teeth=False)
    shaft(fx, fy, .37, 1.44, .24, mat('#a87850', .95, noise=.25, scale=9, bump=.6), 0, -68); [S.lathe(fx, fy, .24 + h, [(0, r), (.02, r + .025), (.06, r + .025), (.08, r)], T3.GRAN, 20) for h, r in ((.50, .345), (.94, .268))]
    court(.05, 0., False, mat('#a59c90', .9, noise=.15, scale=12)); M.banner(-1.24, -1.12, 1.9, .42, .80); [M.sack(.52 + .02 * k, .60 + .22 * k, .05, 80, .8, True, k) for k in range(2)]; S.lathe(1.38, -1.38, .04, [(0, .09), (.32, .08), (.33, .11), (.39, .11), (.40, .055), (.46, .075), (.53, .01)], T3.PALE, 8); S.done()


# ------------------------------------------------------------------ IV: the armoury of the court
def smithy_a4():
    """Shahi Age: the workshop of the royal armoury: an arcade of red sandstone, a kiosk with open sides over the smoke hole, a domed furnace with a tall throat; curved blades and coats with plates."""
    RED, MARB, ROSE = T4.RED, T4.MARB, T4.ROSE; S = T4.yard(1.45, 1.45); T3.flat(S, -1.43, 1.43, -1.43, .22, .035, T4.GREY, .30); X0, X1, Y0, Y1, F, G = -1.36, .36, .30, 1.36, .24, 1.28; cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X, Y = (X1 - X0) / 2, (Y1 - Y0) / 2
    T4.mplinth(S, cx, cy, X, Y, .02, F, niche=0); S.wall(cx, Y1 - .06, X, .08, F, G, RED, .15, .30, 'S'); S.wall(X1 - .07, cy + .28, .07, Y - .28, F, G, RED, .15, .30, 'SE'); T4.jali(S, T4.P4('E', X1, cy + .28), 0, .82, .32, .42)
    T4.arcade(S, (X0 + .06, Y0 + .06), (X1 - .06, Y0 + .06), 2, F, G, r=.048, d=.10); z = T4.chhajja(S, cx, cy, X, Y, G + .10, .19, .08, br=.27); box(2 * X - .1, 2 * Y - .1, .08, (cx, cy, G + .06), mat('#5b2f24', 1)); T3.flat(S, X0, X1, Y0, Y1, z - .01, ROSE, .28); T4.parapet(S, cx, cy, X - .04, Y - .04, z, h=.18)
    S.add(cx, cy, z + .05, .96, .60, .10, RED); box(.60, .30, .30, (cx, cy, z + .24), SOOTY()); [T4.post(S, cx + a * .40, cy + b * .23, z + .10, z + .50, .032) for a in (-1, 0, 1) for b in (-1, 1)]; q = T4.chhajja(S, cx, cy, .44, .27, z + .56, .13, .06, br=0); S.add(cx, cy, q - .02, .88, .54, .05, ROSE); T4.bangla(S, cx, cy, q, .54, .34, .30, pots=3, ps=.05)
    S.done(); S = T3.Stone(); S.wall(cx - .20, cy + .08, .30, .24, F, F + .38, RED); embers(cx - .20, cy + .06, F + .41, .20); bellows(cx - .20, Y0 + .24, F, 0, .95); tools(X0 + .30, Y1 - .16, F + .74, 8); scholar(cx + .36, cy - .16, 172, F, 5, s=.92, hand='write')
    fx, fy = .96, .92; T4.mplinth(S, fx, fy, .43, .43, .02, .22, niche=0); shaft(fx, fy, .38, 1.40, .24, mat('#b8694a', .9, noise=.2, scale=9, bump=.4), 0, -68); [S.lathe(fx, fy, .24 + h, [(0, r), (.02, r + .025), (.06, r + .025), (.08, r)], MARB, 20) for h, r in ((.48, .355), (.92, .275), (1.33, .235))]
    court(.05, .09, True, mat('#e6dfd3', .6, noise=.06, scale=12)); M.banner(-1.24, -1.12, 1.95, .42, .80); [M.sack(.52 + .02 * k, .60 + .22 * k, .05, 80, .8, True, k) for k in range(2)]
    for px, py in ((1.38, -1.38), (-1.38, -1.38)): S.add(px, py, .20, .13, .13, .34, RED); S.add(px, py, .39, .17, .17, .04, MARB); S.ball(px, py, .45, .07, .07, .06, MARB)
    S.done()


THINGS = {'smithy_a2': dict(fn=smithy_a2, size=3, up=200, side=140, colours=112), 'smithy_a3': dict(fn=smithy_a3, size=3, up=210, side=150, colours=112), 'smithy_a4': dict(fn=smithy_a4, size=3, up=230, side=150, colours=112)}
if __name__ == '__main__':
    run(THINGS); T4.calm(os.path.join(OUT, WHAT + ('_fall.png' if os.environ.get('FALL') else '.png')))
