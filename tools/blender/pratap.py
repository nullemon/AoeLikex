"""Things of the campaign of Maharana Pratap (js/missions/pratap.js): a beacon on its stone platform, unlit and burning, the royal umbrella that goes from one
rider to another, and the supply cart with its two oxen.

    python3 tools/blender/pratap.py <outdir> beacon | beacon_lit | umbrella      as every model of kit.py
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
            c = self.car = joint(self.root, (-.52, 0, .40)); W, K = Kit(), Kit(); wood = D['wood']; self.wheels = []
            for y in (1, -1):      # tall spoked wheels, half of the spokes in the owner's colour so that they are seen to turn
                w = joint(c, (0, y * .40, 0)); self.wheels.append(w); G = Kit(); N, r = 48, .37; ang = [PI2 * k / N for k in range(N + 1)]; sec = ((-.04, -.03), (-.04, .03), (.04, .03), (.04, -.03), (-.04, -.03))
                G.rows([[((r + a) * math.cos(q), b, (r + a) * math.sin(q)) for a, b in sec] for q in ang], [[wood * (1.1 if k % 12 else .5)] * 5 for k in range(N + 1)])
                for k in range(8): q = PI2 * k / 8; G.lathe((0, 0, 0), (math.cos(q), 0, math.sin(q)), [(.05, .026, D['team'] if k % 2 == 0 else wood * 1.2), (r - .02, .022, D['team'] if k % 2 == 0 else wood * 1.2)], 7)
                G.lathe((0, -y * .06, 0), (0, y, 0), [(0, .001, wood), (0, .07, wood), (.13, .06, wood), (.16, .03, D['bronze']), (.16, .001, D['bronze'])], 12); G.make(TIMBER, w)
            W.lathe((0, -.36, 0), (0, 1, 0), [(0, .035, wood), (.72, .035, wood)], 8)
            plank = [np.array(core.lin(h)[:3]) if not isinstance(wood, Vector) else Vector(core.lin(h)[:3]) for h in ('#a87242', '#95613a', '#b37d4a')]
            for k in range(6): self.slab(W, (-.62, .62), -.29 + .116 * k, .108, .07, .035, plank[k % 3])
            for y in (1, -1):
                W.tube([(-.60, y * .20, .06), (.45, y * .17, .06), (.98, 0, .10)], .030, wood, 7)      # the two poles meet at the yoke
                for x in (-.56, -.20, .20, .56): W.tube([(x, y * .33, .06), (x, y * .38, .36)], .020, wood, 6)
                for z in (.20, .33): W.tube([(-.60, y * (.33 + .05 * (z - .06) / .3), z), (.60, y * (.33 + .05 * (z - .06) / .3), z)], .018, plank[2], 6)
            W.make(TIMBER, c)
            cloth = ('#cdaa74', '#bd975f', '#d9ba86', '#b48c55')      # sacks of grain, tied at the neck; one is open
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
            self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); left = anim == 'left'; walk = anim == 'walk'; stride = .827 * .81 / .64      # what the oxen cover in one round of steps
            self.car.rotation_euler = (0, R(13 if left else (1.0 * math.sin(PI2 * 2 * i / 8) if walk else 0)), 0)      # left behind it rests on its pole
            for w in self.wheels: w.rotation_euler = (0, R(90 * i / 8) if walk else R(8), 0)      # a quarter turn a round looks steady: every second spoke is in the owner's colour
            for o in self.oxen.children_recursive: o.hide_render = left
            if not left:
                for b, (j, own) in enumerate(self.beasts):
                    for k, objs in enumerate(own):
                        for o in objs: o.hide_render = k != ((i + 3 * b) % 8 if walk else 2 + 4 * b)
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


THINGS = {'beacon': dict(fn=beacon, size=1, up=150, side=70, colours=64), 'beacon_lit': dict(fn=lambda: beacon(True), size=1, up=150, side=70, colours=64), 'umbrella': dict(fn=umbrella, size=1, up=150, side=80, group='decor', flat=True, colours=40)}
if __name__ == '__main__':
    if 'supplycart' in WHAT: cart_job()
    else: run(THINGS)
    print('done', WHAT)
