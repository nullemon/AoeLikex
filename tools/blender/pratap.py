"""Things of the campaign of Maharana Pratap (js/missions/pratap.js): a beacon on its stone platform, unlit and burning, the royal umbrella that goes from one
rider to another, the supply cart with its two oxen, a camp of tents, the covered trench of a siege, the cistern of a fort, and a siege gun that stands still.

    python3 tools/blender/pratap.py <outdir> beacon | beacon_lit | umbrella | camp | trench_x | trench_y | cistern | cistern_dry | siegegun      as every model of kit.py
    python3 tools/blender/pratap.py <outdir> supplycart:<dir>                    one direction (0-7) of the cart: standing, walking, and left behind without its oxen
    python3 tools/blender/pratap.py <outdir> sheet:supplycart                    packs the eight directions into <outdir>; 'install' copies them into the game
FR=0,1,9 renders only some pictures of the cart. The oxen are those of the gun (gunpowder.py). They are never harmed: when a cart is taken they run off (js/life.js).
"""
import sys, os
from kit import *
from core import OUT, WHAT
import bld_military as M, core
R = math.radians; PI2 = 2 * math.pi


# ------------------------------------------------------------------ the beacon
def beacon(lit=False):
    core.rnd.seed(11); rn = core.rnd
    ring = lambda r, z, h, n, off, cols: [box(PI2 * r / n * .94, .13, h * .93, (r * math.cos(a), r * math.sin(a), z + h / 2), mat(cols[k * 7 % len(cols)], .9, noise=.25, scale=12), None, (0, 0, math.degrees(a) + 90), .012) for k in range(n) for a in (PI2 * (k + off) / n,)]
    grey = ('#a99a82', '#968873', '#b8a98e', '#8a7d6a', '#a08c6e')
    rod((0, 0, 0), (0, 0, .50), .40, mat('#7d705e', .95, noise=.2, scale=10), None, .33, 24)
    for k in range(4): ring(.40 - .022 * k, .125 * k, .125, 13 - k % 2, .5 * (k % 2), grey)
    rod((0, 0, .50), (0, 0, .545), .405, mat('#c0b196', .9, noise=.2, scale=9), None, .395, 24)      # the slab on top
    for k in range(3): box(.26, .15, .13 * (3 - k), (.10, -.44 - .13 * k, .065 * (3 - k)), mat(grey[k], .9, noise=.25, scale=12), None, (0, 0, 4), .01)      # steps for the man with the torch
    wood = ('#2c211a', '#1f1713', '#3a2a20') if lit else ('#7a5232', '#8f6540', '#69452b', '#a0764c'); glow = mat('#ff9a2e', .6)
    for lay in range(4):      # logs laid crosswise, narrower towards the top
        L, z = .56 - .07 * lay, .58 + .075 * lay
        for k in range(4 - lay // 2):
            v = (k - (3 - lay // 2) / 2) * (.135 - .01 * lay); d = rn.uniform(-.02, .02); a, b = ((-L / 2 + d, v, z), (L / 2 + d, v + d, z)) if lay % 2 else ((v, -L / 2 + d, z), (v + d, L / 2 + d, z))
            rod(a, b, .040, mat(wood[(k + lay) % len(wood)], .9, noise=.3, scale=16), None, .034, 9)
            if not lit: [ball(.036, mat('#d8b27a', .8), None, p, (1, .25, 1) if lay % 2 == 0 else (.25, 1, 1), seg=8) for p in (a, b)]
    for k in range(9):      # split wood set up on end round the top
        a = PI2 * k / 9 + .2; rod((.24 * math.cos(a), .24 * math.sin(a), .56), (.045 * math.cos(a + .3), .045 * math.sin(a + .3), .98 + .05 * (k % 3)), .026, mat(wood[k % len(wood)], .9, noise=.3, scale=16), None, .016, 7)
    if lit:
        for k in range(46): a, u = rn.uniform(0, PI2), rn.uniform(0, 1); r = .33 - .27 * u; ball(rn.uniform(.022, .044), glow if k % 3 else mat('#ffd76a', .6), None, (r * math.cos(a), r * math.sin(a), .57 + .36 * u), seg=7)
    else:
        for k in range(30): a, r = rn.uniform(0, PI2), rn.uniform(.05, .27); p = (r * math.cos(a), r * math.sin(a), .60 + rn.uniform(0, .22)); rod(p, (p[0] * 1.2 + .03, p[1] * 1.2, p[2] + rn.uniform(.06, .16)), .008, mat(('#d9b75a', '#c49e42', '#e6cb78')[k % 3], .9), None, .003, 4)      # dry grass
    clay = mat('#a8562f', .8, noise=.2, scale=14)      # two jars of oil at the foot
    for x, y, s in ((.50, .06, 1), (.56, -.14, .8)): loft([(0, .05 * s, .05 * s), (.06 * s, .092 * s, .092 * s), (.13 * s, .085 * s, .085 * s), (.17 * s, .045 * s, .045 * s), (.19 * s, .058 * s, .058 * s)], clay, None, (x, y, 0), seg=14, sub=3); ball(.05 * s, mat(TEAM, .8), None, (x, y, .19 * s), (1, 1, .5), seg=10)


# ------------------------------------------------------------------ the umbrella
def umbrella():
    """Cloth in the colour of the house over gilded ribs, with a deep valance and tassels, so that it is seen at once above a crowd."""
    from horse import DYE as D, Kit, CLOTH, METAL
    j = joint(); K, B, T = Kit(), Kit(), Kit(); H, r, n = 1.02, .40, 48; rows, cols = [], []
    for q in np.linspace(0, 1, 13):
        rows.append([Vector((r * q * math.cos(a), r * q * math.sin(a), H - .22 * q ** 1.8)) for a in (PI2 * k / n for k in range(n))])
        cols.append([D['gold'] if q < .12 or .62 < q < .70 or q > .95 else D['team'] * (1 if (k // 6) % 2 else .80) for k in range(n)])
    rows.append([p + Vector((0, 0, -.060)) for p in rows[-1]]); cols.append([D['team']] * n); rows.append([p + Vector((0, 0, -.055 if k % 6 in (1, 2, 3, 4) else -.015)) for k, p in enumerate(rows[-1])]); cols.append([D['gold']] * n)
    K.rows(rows, cols); B.tube([(0, 0, 0), (0, 0, H * .5), (0, 0, H + .06)], .019, D['gold'], 8); B.ball((0, 0, H + .07), .045, D['gold']); B.ball((0, 0, H + .14), .026, D['gold'])
    for k in range(8): a = PI2 * k / 8; T.tassel((r * math.cos(a), r * math.sin(a), H - .29), .075, .016, D['gold'], D['team']); B.tube([(0, 0, H - .30), (r * .5 * math.cos(a), r * .5 * math.sin(a), H - .16)], .008, D['gold'], 5)
    K.make(CLOTH, j); B.make(METAL, j); T.make(CLOTH, j); j.scale = (1.15,) * 3


# ------------------------------------------------------------------ the supply cart
def cartmaker():
    import gunpowder as gp
    from horse import DYE as D, Kit, TIMBER, METAL, CLOTH
    class Cart(gp.Cannon):
        def __init__(self): self.root = joint(); self.oxen = None; self.build(); self.herd()
        def build(self):
            c = self.car = joint(self.root, (-.52, 0, .49)); W, K = Kit(), Kit(); wood = D['wood']; self.wheels = []
            for y in (1, -1):      # tall spoked wheels, a third of the spokes in the owner's colour so that they are seen to turn
                w = joint(c, (0, y * .40, 0)); self.wheels.append(w); G = Kit(); N, r = 48, .46; ang = [PI2 * k / N for k in range(N + 1)]; sec = ((-.04, -.03), (-.04, .03), (.04, .03), (.04, -.03), (-.04, -.03))
                G.rows([[((r + a) * math.cos(q), b, (r + a) * math.sin(q)) for a, b in sec] for q in ang], [[wood * (1.1 if k % 12 else .5)] * 5 for k in range(N + 1)])
                for k in range(9): q = PI2 * k / 9; G.lathe((0, 0, 0), (math.cos(q), 0, math.sin(q)), [(.05, .026, D['team'] if k % 3 == 0 else wood * 1.2), (r - .02, .022, D['team'] if k % 3 == 0 else wood * 1.2)], 7)
                G.lathe((0, -y * .06, 0), (0, y, 0), [(0, .001, wood), (0, .07, wood), (.13, .06, wood), (.16, .03, D['bronze']), (.16, .001, D['bronze'])], 12); G.make(TIMBER, w)
            W.lathe((0, -.36, 0), (0, 1, 0), [(0, .035, wood), (.72, .035, wood)], 8)
            plank = [np.array(core.lin(h)[:3]) if not isinstance(wood, Vector) else Vector(core.lin(h)[:3]) for h in ('#a87242', '#95613a', '#b37d4a')]
            for k in range(6): self.slab(W, (-.62, .62), -.29 + .116 * k, .108, .07, .035, plank[k % 3])
            for y in (1, -1):
                W.tube([(-.60, y * .20, .06), (.45, y * .17, .06), (.90, 0, -.01)], .030, wood, 7)      # the two poles meet where the beam of the yoke begins
                for x in (-.56, -.20, .20, .56): W.tube([(x, y * .33, .06), (x, y * .38, .36)], .020, wood, 6)
                for z in (.20, .33): W.tube([(-.60, y * (.33 + .05 * (z - .06) / .3), z), (.60, y * (.33 + .05 * (z - .06) / .3), z)], .018, plank[2], 6)
            W.make(TIMBER, c); self.prop = joint(self.root); Q = Kit()      # without the oxen the pole rests on a forked prop
            for y in (1, -1): Q.tube([(.30 + .02, y * .16, 0), (.30, y * .01, .40), (.30, -y * .06, .52)], .018, wood, 6)
            Q.make(TIMBER, self.prop); cloth = ('#cdaa74', '#bd975f', '#d9ba86', '#b48c55')      # sacks of grain, tied at the neck; one is open
            for k, (x, y, z, a) in enumerate([(-.40, .15, .10, 10), (-.40, -.15, .10, -8), (.0, .15, .10, 5), (.0, -.15, .10, -12), (.40, .15, .10, -6), (.40, -.15, .10, 9), (-.20, .10, .29, 60), (-.18, -.14, .29, 100), (.20, -.10, .29, 80), (.22, .14, .29, 95), (.0, .0, .46, 12)]):
                q = joint(c, (x, y, z)); q.rotation_euler = (0, 0, R(a)); m = mat(cloth[k % 4], .95, noise=.18, scale=11)
                loft([(0, .15, .10), (.05, .20, .135), (.12, .20, .135), (.18, .13, .085)], m, q, sq=2.8, seg=16, sub=3); ball(.045, m, q, (.20, 0, .10), (1, .8, .8), seg=8); tube([(.165, .035 * math.cos(t), .10 + .035 * math.sin(t)) for t in np.linspace(0, PI2, 8)], .010, mat('#7a2a1c', .8), q, seg=5)
            rows, cols = [], []      # a cloth in the owner's colour thrown over the middle of the load
            for i in range(9):
                x = -.17 + .34 * i / 8; rows.append([Vector((x, y, .655 - 1.55 * y * y - .008 * math.cos(y * 60))) for y in np.linspace(-.37, .37, 17)]); cols.append([D['gold'] if i in (0, 8) or b in (0, 16) else D['team'] for b in range(17)])
            K.rows(rows, cols, closed=False); K.make(CLOTH, c)
        def slab(self, W, xs, y, wy, z, h, col):
            s = ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)); W.rows([[Vector((x, y + a * wy / 2, z + b * h / 2)) for a, b in s] for x in xs], [[col] * 5] * 2)
        def pose(self, anim, i, n, d):
            self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); left = anim == 'left'; walk = anim == 'walk'
            self.car.rotation_euler = (0, R(2 if left else (1.0 * math.sin(PI2 * 2 * i / 8) if walk else 0)), 0)      # left behind it rests on its pole
            for w in self.wheels: w.rotation_euler = (0, R(120 * i / 8) if walk else R(8), 0)      # a third of a turn a round looks steady: every third spoke is in the owner's colour
            for o in self.oxen.children_recursive: o.hide_render = left
            for o in self.prop.children_recursive: o.hide_render = not left
            if not left: self.pull(i if walk else None)      # the steps of the team and its yoke: gunpowder.py; one round covers moves_gun.OX['stride'], as much as the third of a turn of the wheels
            bpy.context.view_layer.update()
    return Cart


def cart_job():
    """The cart goes through the works of the units (pixel_art.py), but writes into <outdir>, so that nothing unfinished reaches the game."""
    import pixel_art as px
    px.SETS['supplycart'] = [('idle', 1, '', None), ('walk', 8, '', None), ('left', 1, '', None)]; px.TIMES['supplycart'] = {}; px.TWIN['supplycart'] = {}
    px.MOUNTED = (*px.MOUNTED, 'supplycart'); px.Mounted = lambda kind: cartmaker()(); px.SIZE = .78; px.SW, px.SH, px.SAX, px.SAY = core.fit(330, 280, 158, 176)
    if WHAT.startswith('sheet:'):
        entry = {}; px.SPR = OUT; px.manifest = lambda edit: edit({'units': entry}); import sheets; keep, sheets.SPR = sheets.SPR, OUT
        px.assemble('supplycart'); json.dump({'group': 'units', 'entry': entry['supplycart']}, open(os.path.join(OUT, 'supplycart.json'), 'w'))
    else: px.render_dir('supplycart', int(WHAT.split(':')[1]))


# ------------------------------------------------------------------ the camp: tents that can be struck and set up elsewhere
def camp():
    from horse import DYE as D, Kit, CLOTH, METAL
    rn = core.rnd; rn.seed(5); wood = mat('#6b452a', .85, noise=.2, scale=14); team, gold, cream = D['team'], Vector(core.lin('#b98428')[:3]), Vector(core.lin('#a99d86')[:3]); dark = Vector(core.lin('#2a1713')[:3])
    def tent(cx, cy, X, Y, H, T, stripes=8):
        """A ridge tent along x: walls to H, ridge at T, bands of the owner's colour and cream, scallops at the eaves, one side drawn open."""
        j = joint(None, (cx, cy, 0)); K, G = Kit(), Kit(); n = stripes * 4; over = .10
        band = lambda k: team if (k // 4) % 2 == 0 else cream
        for y in (-1, 1):      # the two slopes sag a little between the poles
            rows, cols = [], []
            for q in np.linspace(0, 1, 9):
                z = T - (T - H) * q - .07 * math.sin(math.pi * q); rows.append([Vector((-X - over + (2 * X + 2 * over) * k / n, y * (Y + over) * q, z - .02 * math.sin(k * math.pi / 4) ** 2)) for k in range(n + 1)]); cols.append([gold if q < .06 or q > .95 else band(min(k, n - 1)) for k in range(n + 1)])
            rows.append([p + Vector((0, 0, -.05 - .05 * abs(math.sin(k * math.pi / 4)))) for k, p in enumerate(rows[-1])]); cols.append([team if (k // 4) % 2 else gold for k in range(n + 1)]); K.rows(rows, cols, closed=False)
        for x in (-1, 1):      # gables
            pts = [(-Y, 0), (Y, 0), (Y, H), (0, T - .02), (-Y, H)]; b = len(K.v); m = 12; rows, cols = [], []
            for q in np.linspace(0, 1, 9):
                w = 1 if q * T < H else max(.02, (T - q * T) / (T - H)); rows.append([Vector((x * (X + .012 * math.cos(k * 1.9)), Y * w * (2 * k / m - 1), q * (T - .03))) for k in range(m + 1)]); cols.append([gold if q in (0,) else (team if (k // 2) % 2 == 0 else cream) for k in range(m + 1)])
            K.rows(rows, cols, closed=False)
        for y, gap in ((-1, .34), (1, 0)):      # long walls hang in folds; the near one is open in the middle
            for a, b in (((-X, -gap), (gap, X)) if gap else ((-X, X),)):
                m = int((b - a) * 26) + 2; rows, cols = [], []
                for q in np.linspace(0, 1, 5): rows.append([Vector((a + (b - a) * k / m, y * (Y + .018 * math.cos(k * 1.7)), H * q)) for k in range(m + 1)]); cols.append([gold if q in (0, 1) else (cream if (k // 5) % 2 else team) for k in range(m + 1)])
                K.rows(rows, cols, closed=False)
        K.rows([[Vector((-.40, -Y + .06, 0)), Vector((.40, -Y + .06, 0))], [Vector((-.40, -Y + .06, H)), Vector((.40, -Y + .06, H))]], [[dark] * 2] * 2, closed=False)
        for x in (-X, X): G.tube([(x, 0, T - .06), (x, 0, T + .12)], .020, gold, 7); G.ball((x, 0, T + .15), .045, gold)
        K.make(CLOTH, j); G.make(METAL, j)
        for x in (-X * .92, X * .92):
            for y in (-1, 1): rod((cx + x, cy + y * (Y + .08), H - .02), (cx + x * 1.12, cy + y * (Y + .40), .01), .007, mat('#d8c79a', .9), None, .007, 4); rod((cx + x * 1.12, cy + y * (Y + .40), 0), (cx + x * 1.12, cy + y * (Y + .42), .08), .016, wood, None, .012, 5)
        return j
    tent(-.30, .45, .92, .58, .62, 1.42)
    j = joint(None, (-.30, -.30, 0)); K = Kit(); rows, cols = [], []      # the awning before the door, on two poles
    for q in np.linspace(0, 1, 7): rows.append([Vector((-.46 + .92 * k / 16, -.62 * q + .20, .66 + .06 * q - .06 * math.sin(math.pi * q) - .012 * (k % 4 == 2))) for k in range(17)]); cols.append([gold if q in (0, 1) or k in (0, 16) else (cream if (k // 2) % 2 else team) for k in range(17)])
    rows.append([p + Vector((0, 0, -.05 - .045 * abs(math.sin(k * math.pi / 4)))) for k, p in enumerate(rows[-1])]); cols.append([team] * 17); K.rows(rows, cols, closed=False); K.make(CLOTH, j)
    for x in (-.45, .45): rod((-.30 + x, -.72, 0), (-.30 + x, -.72, .78), .020, wood, None, .016, 8); ball(.034, mat('#e0ab3e', .4, .4), None, (-.30 + x, -.72, .80), seg=8)
    j = joint(None, (1.02, .62, 0)); K = Kit(); G = Kit(); n = 36; rows, cols = [], []      # a small round tent
    for r, z in ((.40, 0), (.41, .20), (.42, .40), (.47, .39), (.30, .64), (.15, .88), (.03, 1.08)): rows.append([Vector(((r + .010 * math.cos(k * 2.1)) * math.cos(PI2 * k / n), (r + .010 * math.cos(k * 2.1)) * math.sin(PI2 * k / n), z)) for k in range(n)]); cols.append([gold if z in (.39, 0) else (cream if (k // 3) % 2 else team) if z > .39 else cream * (.95 if k % 4 else .7) for k in range(n)])
    K.rows(rows, cols); K.make(CLOTH, j); G.tube([(0, 0, 1.04), (0, 0, 1.17)], .015, gold, 7); G.ball((0, 0, 1.19), .036, gold); G.make(METAL, j)
    K = Kit(); K.rows([[Vector((-.10, -.425, 0)), Vector((.10, -.425, 0))], [Vector((-.015, -.43, .36)), Vector((.015, -.43, .36))]], [[dark] * 2] * 2, closed=False); K.make(CLOTH, j)
    for k in range(9): a = PI2 * k / 9; ball(.055, mat(('#8d8172', '#a09482', '#766b5e')[k % 3], .95), None, (.72 + .17 * math.cos(a), -.72 + .17 * math.sin(a), .025), (1, 1, .7), seg=8)      # the hearth and its pot
    for k in range(5): a = PI2 * k / 5; rod((.72 + .15 * math.cos(a), -.72 + .15 * math.sin(a), .02), (.72, -.72, .07), .020, mat('#2c1e17', .95), None, .016, 6)
    for k in range(3): a = PI2 * k / 3 + .4; rod((.72 + .20 * math.cos(a), -.72 + .20 * math.sin(a), 0), (.72, -.72, .52), .013, wood, None, .011, 6)
    loft([(0, .04, .04), (.03, .09, .09), (.09, .105, .105), (.14, .075, .075), (.155, .09, .09)], mat('#4b423d', .5, .4), None, (.72, -.72, .16), seg=16, sub=3); rod((.72, -.72, .30), (.72, -.72, .50), .006, wood, None, .006, 4)
    for k, (x, y, z, a) in enumerate(((1.15, -.25, 0, 20), (1.18, -.02, 0, -10), (1.10, -.14, .15, 70), (.92, -.12, 0, 95))):      # grain in sacks
        q = joint(None, (x, y, z)); q.rotation_euler = (0, 0, R(a)); m = mat(('#cdaa74', '#bd975f', '#d9ba86')[k % 3], .95, noise=.18, scale=11); loft([(0, .15, .10), (.05, .20, .135), (.12, .20, .135), (.18, .13, .085)], m, q, sq=2.8, seg=16, sub=3); ball(.045, m, q, (.20, 0, .10), (1, .8, .8), seg=8)
    for x, y, s in ((-1.18, -.42, 1.), (-1.02, -.60, .85), (-1.26, -.64, .75)): loft([(0, .06 * s, .06 * s), (.08 * s, .125 * s, .125 * s), (.18 * s, .115 * s, .115 * s), (.24 * s, .055 * s, .055 * s), (.27 * s, .075 * s, .075 * s)], mat('#a8562f', .8, noise=.2, scale=14), None, (x, y, 0), seg=16, sub=3)
    rod((-1.32, -1.0, .40), (-.72, -1.0, .40), .016, wood, None, .016, 6)      # spears against a rail, a shield before them
    for x in (-1.30, -.74): rod((x, -1.0, 0), (x, -1.0, .44), .018, wood, None, .015, 6)
    for k in range(5): x = -1.24 + .115 * k; rod((x, -1.12, 0), (x + .02, -.94, .98), .011, mat('#8f6540', .8), None, .010, 6); rod((x + .02, -.94, .98), (x + .022, -.92, 1.12), .024, mat('#c3cdd2', .3, .6), None, .002, 6)
    K = Kit(); K.disc((-1.0, -1.10, .20), Vector((.25, -1, .35)).normalized(), .15, rim=gold, face=team); K.make(CLOTH, joint())


# ------------------------------------------------------------------ the covered trench (sabat): banks of earth and a roof of planks strewn with soil, under which the miners go forward
def trench(turn=0):
    core.rnd.seed(8 + turn); rn = core.rnd; j = joint(); j.rotation_euler = (0, 0, R(90 * turn)); earth = ('#85593a', '#7a5134', '#8f6340')
    for y in (-1, 1):
        nx, ny = 40, 14; H = [[rn.uniform(-1, 1) for _ in range(12)] for _ in range(6)]; soft = lambda u, v: sum(H[int(v) + j][int(u) + i] * (1 - abs(u - int(u) - i)) * (1 - abs(v - int(v) - j)) for i in (0, 1) for j in (0, 1)); V = []      # the bank of soil thrown up on either side
        for i in range(nx + 1):
            for k in range(ny + 1):
                x, w = -1 + 2 * i / nx, k / ny; end = min(1, (1 - abs(x)) / .16) ** .5; h = .34 * math.sin(math.pi * w) ** .8 * end * (1 + .28 * soft(10 * i / nx, 4 * w)); V.append((x, y * (.42 + .62 * w + .05 * soft(9.9 * i / nx, 3.9 * w) * math.sin(math.pi * w)), h - .01))
        F = [(i * (ny + 1) + k, (i + 1) * (ny + 1) + k, (i + 1) * (ny + 1) + k + 1, i * (ny + 1) + k + 1) for i in range(nx) for k in range(ny)]; mesh(V, F if y < 0 else [f[::-1] for f in F], mat(earth[0], .98, noise=.45, scale=9, bump=.3), j)
        for k in range(22): r = rn.uniform(.025, .055); ball(r, mat(('#7d5636', '#94683f', '#6d4a2e')[k % 3], .98, noise=.3, scale=9), j, (rn.uniform(-.95, .95), y * (.98 + rn.uniform(-.04, .08)), rn.uniform(.0, .03)), (1, 1, .7), seg=7)
        for k in range(5):      # gabions: baskets filled with earth
            x = -.80 + .40 * k; rod((x, y * .44, 0), (x, y * .44, .44), .155, mat('#a98a52', .95, noise=.4, scale=26), j, .165, 14); [tube([(x + .168 * math.cos(a), y * .44 + .168 * math.sin(a), z) for a in np.linspace(0, PI2, 15)], .012, mat('#7d6236', .95), j, seg=5) for z in (.10, .22, .34)]; ball(.145, mat(earth[k % 3], .98, noise=.3, scale=9), j, (x, y * .44, .44), (1, 1, .4), seg=10)
    plank = ('#8f6540', '#7a5232', '#a0764c', '#69452b')
    for k in range(13):
        x = -.93 + .155 * k; z = .60 + rn.uniform(-.012, .012); box(.140, 1.14 + rn.uniform(-.07, .07), .045, (x, rn.uniform(-.02, .02), z), mat(plank[k * 5 % 4], .9, noise=.25, scale=12), j, (rn.uniform(-1.5, 1.5), 0, rn.uniform(-2, 2)), .008)
    for y in (-.50, .50): rod((-1, y, .55), (1, y, .55), .035, mat('#5d3c25', .9), j, .035, 8)
    for x in (-.98, 0, .98):
        for y in (-.50, .50): rod((x, y, 0), (x, y, .56), .036, mat('#5d3c25', .9), j, .032, 8)
    for k in range(60): r = rn.uniform(.05, .13); ball(r, mat(('#8a6040', '#7b5437', '#966a45')[k % 3], .98, noise=.35, scale=9), j, (rn.uniform(-.90, .90), rn.gauss(0, .17), .612), (1.5, 1.2, .20), seg=9)      # soil on the roof against fire


# ------------------------------------------------------------------ the cistern of a fort: a square tank of dressed stone with steps
def cistern(dry=False):
    core.rnd.seed(3); rn = core.rnd; stone = ('#c9a877', '#bb986a', '#d5b788', '#b08d60'); H, X = .46, 1.12
    box(2 * X + .34, 2 * X + .34, .05, (0, 0, .025), mat('#b99a6d', .95, noise=.2, scale=8))
    for n, t in enumerate((0, 90, 180, 270)):
        g = joint(); g.rotation_euler = (0, 0, R(t))
        for row in range(3):
            x = -X - .10 + (.0 if row % 2 else -.0)
            while x < X + .08: w = min(rn.uniform(.24, .40), X + .10 - x); box(w - .012, .20, H / 3 - .010, (x + w / 2, -X, H / 3 * (row + .5)), mat(stone[rn.randrange(4)], .92, noise=.2, scale=10), g, (0, 0, 0), .006); x += w
        box(2 * X - .30, .28, .06, (0, -X, H + .03), mat('#bfa274', .9, noise=.2, scale=9), g, (0, 0, 0), .004); box(.30, .30, .09, (-X, -X, H + .045), mat('#a98c60', .9, noise=.2, scale=9), g, (0, 0, 0), .004)
        for k in range(3): box(.60, .13, H * (3 - k) / 3.4, (-.35, -X - .17 - .12 * k, H * (3 - k) / 6.8), mat(stone[k], .92, noise=.2, scale=10), g, (0, 0, 0), .005)
    box(2 * X, 2 * X, .02, (0, 0, .06), mat('#8c7350' if dry else '#1e5a5c', .95, noise=.3, scale=5))
    if dry:
        for k in range(26): x, y, r = rn.uniform(-.9, .9), rn.uniform(-.9, .9), rn.uniform(.06, .16); ball(r, mat(('#7b6446', '#9a8059', '#6c573c')[k % 3], .98, noise=.3, scale=9), None, (x, y, .07), (1.5, 1, .12), seg=9)      # cracked mud
        ball(.30, mat('#143f43', .7), None, (.25, .30, .08), (1.4, 1, .03), seg=20)
    else:
        box(2 * X - .16, 2 * X - .16, .02, (0, 0, H - .11), mat('#124b52', .75, noise=.18, scale=4))
        for k in range(9): x, y = rn.uniform(-.8, .8), rn.uniform(-.8, .8); box(rn.uniform(.18, .42), .022, .006, (x, y, H - .095), mat('#2f7a7c', .8), None, (0, 0, 28))
    for x, y in ((X + .22, -.55), (X + .20, -.80)): loft([(0, .05, .05), (.07, .105, .105), (.15, .095, .095), (.20, .045, .045), (.225, .062, .062)], mat('#b8863c', .35, .6), None, (x, y, .05), seg=16, sub=3)      # brass jars by the steps


# ------------------------------------------------------------------ a heavy gun in its place, with its crew: stands in until the sheet of the cannon is in the game
def siegegun():
    import people, gunpowder as gp
    top = joint(); before = set(bpy.data.objects); c = gp.Cannon(); c.pose('idle', 0, 1, 4)
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not top: m = o.matrix_world.copy(); o.parent = top; o.matrix_parent_inverse = Matrix(); o.matrix_basis = m
    top.scale = (float(os.environ.get('K', .80)),) * 3



THINGS = {'beacon': dict(fn=beacon, size=1, up=150, side=70, colours=64), 'beacon_lit': dict(fn=lambda: beacon(True), size=1, up=150, side=70, colours=64), 'umbrella': dict(fn=umbrella, size=1, up=150, side=80, group='decor', flat=True, colours=40),
          'camp': dict(fn=camp, size=3, up=130), 'trench_x': dict(fn=trench, size=2, up=80), 'trench_y': dict(fn=lambda: trench(1), size=2, up=80),
          'cistern': dict(fn=cistern, size=3, up=80), 'cistern_dry': dict(fn=lambda: cistern(True), size=3, up=80), 'siegegun': dict(fn=siegegun, size=2, up=90, group='decor')}
if __name__ == '__main__':
    if 'supplycart' in WHAT: cart_job()
    else: run(THINGS)
    print('done', WHAT)
