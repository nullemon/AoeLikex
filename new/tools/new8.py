"""Part 8, new buildings: weapon smithy (ages 2-4), house of healing (ages 3-4), bamboo fence with a small gate, rest house. See kit.py for how to run.

    python tools/blender/new8.py <outdir> smithy_a2        THREADS=4 SAMPLES=8 for a quick look

Each is known by its outline: the smithy by its tall clay furnace, the house of healing by the low white wings round a herb garden with a tree,
the fence by its open lattice, the rest house by its square walled yard with an arched gate. What is known and what is ours: docs/buildings/<name>.md."""
from kit import *
import bld_hall as H, bld_military as M, bld_animals as A, houses as D, age2 as T2, age3 as T3, age4 as T4, walls as W
from bld_hall import Blocks, bricks, bud, finial, PI2

if os.environ.get('THREADS'):
    _r = bpy.ops.render.render      # kit.py draws with one thread; more of them give the same picture sooner
    class _Quick:
        def __call__(s, **k): bpy.context.scene.render.threads = int(os.environ['THREADS']); return _r(**k)
    pa.threads_ = _Quick(); _shot, _relief = pa.shot, pa.relief
    def _with(f):
        def go(*a): bpy.context.scene.render.threads = int(os.environ['THREADS']); return f(*a)
        return go
    pa.shot, pa.relief = _with(_shot), _with(_relief)

# In the fall the forge is cold: no flame drops out of a burning house as if it were a brick.
COLD = bool(os.environ.get('FALL')) or any(getattr(sys.modules.get(m), 'FALLS', False) is True for m in ('__main__', 'hurt'))
IRON = lambda: mat('#59606a', .45, .45, noise=.2, scale=14)
CLAY = lambda: mat('#b5673f', .95, noise=.28, scale=7, bump=.6)
LIME = lambda: mat('#f3e7cd', .95, noise=.08, scale=5)
SOOT = lambda: mat('#4a3227', 1, noise=.3, scale=9)
WATER = A.WATER


def glow(col, k):
    """Coals and molten iron: they shine by themselves."""
    if COLD: return mat('#4a3a33', 1, noise=.3, scale=9)
    m = mat(col, .61 + k * .001); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*lin(col), 1); b.inputs['Emission Strength'].default_value = k; return m


def lit(make): make()


def coals(x, y, z, r, n=26, flat=.5):
    ball(r, glow('#d8420f', .7), None, (x, y, z), (1, 1, flat * .7), seg=12)
    for k in range(n):
        a, q = rnd.uniform(0, PI2), r * rnd.uniform(0, .95) ** .7; m = (glow('#ff9a24', .9), glow('#ffd95a', 1.0), glow('#e2490f', .7), mat('#3a2620', 1))[k % 4]
        ball(rnd.uniform(.026, .044), m, None, (x + q * math.cos(a), y + q * math.sin(a), z + r * flat * .7 * (1 - (q / r) ** 2) + .01), (1, 1, .8), seg=6)


def flame(x, y, z, h, r):
    if COLD: return
    for k, (c, s) in enumerate((('#f2600f', 1.), ('#ffae2a', .62), ('#fff0a0', .32))):
        loft([(0, r * s, r * s), (h * .25 * s, r * 1.1 * s, r * 1.1 * s), (h * .6 * s, r * .55 * s, r * .55 * s, r * .25), (h * s, .004, .004, -r * .1)], glow(c, .9), None, (x + .02 * k, y - .03 * k, z), seg=10, sub=3)


# ------------------------------------------------------------------ smithy
def furnace(x, y, base='clay', h=1.80):
    """Clay shaft furnace for iron, as smelters all over India built them: narrower to the top, hooped with bands of clay, the mouth glowing, slag before it."""
    rings = [(0, .48, .48), (.12, .47, .47), (.50, .43, .43), (.95, .37, .37), (1.35, .31, .31), (h - .10, .27, .27), (h, .28, .28)]
    loft(rings, CLAY(), None, (x, y, .03), seg=26, sub=4); rad = lambda z: float(np.interp(z, [q[0] for q in rings], [q[1] for q in rings]))
    for z in (.62, 1.18): tube(ringpts(rad(z) + .006, rad(z) + .006, z + .03, n=26, cx=x, cy=y), .034, mat('#8f4c2c', .95, noise=.2, scale=9), closed=True)
    tube(ringpts(rad(h) - .01, rad(h) - .01, h + .03, n=22, cx=x, cy=y), .045, SOOT(), closed=True); lit(lambda: ball(.20, glow('#ff7a18', .9), None, (x, y, h + .02), (1, 1, .22), seg=14)); [flame(x + .11 * math.cos(a), y + .11 * math.sin(a), h + .01, q, .055) for a, q in ((.4, .20), (1.7, .27), (2.9, .17), (4.1, .24), (5.3, .19), (0, .31))]
    for k in range(16): a, z = rnd.uniform(0, PI2), rnd.uniform(.15, h - .3); q = rad(z) * 1.0; tube([(x + q * math.cos(a + .05 * j) * (1.004), y + q * math.sin(a + .05 * j) * 1.004, z + .03 + .045 * j * (1 if k % 2 else -.6)) for j in range(4)], .007, mat('#6e3a22', 1), seg=4)
    for k in range(10): a = rnd.uniform(0, PI2); z = rnd.uniform(1.55, h - .04); ball(rnd.uniform(.04, .07), SOOT(), None, (x + rad(z) * .97 * math.cos(a), y + rad(z) * .97 * math.sin(a), z), (1, 1, 1.6), seg=7)
    a = R(-52); c, s = math.cos(a), math.sin(a); J = joint(None, (x + c * .40, y + s * .40, .03)); J.rotation_euler = (0, 0, a + math.pi / 2)      # local -Y looks out of the mouth
    P = [(.17 * math.cos(t), .16 + .20 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))]; P = [(.17, 0)] + P + [(-.17, 0)]
    def mouth():
        for off, m, k in ((-.075, glow('#ff8a1e', .95), 1.), (-.085, glow('#ffd95a', 1.), .60)): mesh([(u * k, off, v * k + .01) for u, v in P], [tuple(range(len(P)))], m, J, smooth=False)
    lit(mouth)
    tube([(u * 1.12, -.075, v * 1.08) for u, v in P], .045, mat('#7d4128', .95), J)
    lit(lambda: mesh([(-.10, -.10, .02), (.10, -.10, .02), (.16, -.36, .015), (.05, -.50, .012), (-.12, -.40, .015)], [(0, 1, 2, 3, 4)], glow('#ff9a24', .9), J, smooth=False))
    for k in range(9): ball(rnd.uniform(.03, .06), SOOT(), J, (rnd.choice((-1, 1)) * rnd.uniform(.16, .34), -rnd.uniform(.14, .50), .02), (1.2, 1, .7), seg=6)
    return rad


def bellows(x, y, tx, ty, r=.17):
    """A pair of drum bellows: clay bowls under goat-free leather, pressed by turns, with a pipe each to the fire."""
    for s, up in ((-1, .20), (1, .11)):
        d = Vector((tx - x, ty - y, 0)).normalized(); o = Vector((-d.y, d.x, 0)) * s * (r + .03); p = Vector((x, y, 0)) + o
        loft([(0, r * .8, r * .8), (.10, r, r), (.15, r, r)], mat('#7d4128', .9, noise=.2), None, (p.x, p.y, .03), seg=18, sub=2); loft([(.15, r * .98, r * .98), (.15 + up * .6, r * .72, r * .72), (.15 + up, r * .30, r * .30), (.17 + up, .02, .02)], mat('#c98d4e', .85, noise=.2), None, (p.x, p.y, .03), seg=18, sub=3, fold=.06, nfold=8)
        tube(ringpts(r, r, .17, n=18, cx=p.x, cy=p.y), .018, M.rope(), closed=True); rod((p.x, p.y, .18 + up), (p.x, p.y, 1.0 + up * .5), .012, M.rope(), seg=5); rod(p + d * r * .8 + Vector((0, 0, .09)), (tx, ty, .10), .032, mat('#8f4c2c', .9), seg=8)


def sword(J, x, z, L, y=0., curved=False, down=True):
    """Blade standing in a rack, hilt up."""
    b = .040; n = 8; P = [(x + (.10 * (i / n) ** 2 if curved else 0), z + L * (1 - i / n)) for i in range(n + 1)]; w = lambda i: b * (1 + (.25 if not curved and 4 < i < 8 else 0)) * (1 if i < n - 1 else .75 if i < n else .05)
    V = [(px + s * w(i), y + t, pz) for i, (px, pz) in enumerate(P) for s, t in ((-1, 0), (0, -.016), (1, 0))]; mesh(V, [(3 * i + k, 3 * i + 3 + k, 3 * i + 4 + k, 3 * i + 1 + k) for i in range(n) for k in (0, 1)], M.steel(), J, smooth=False)
    g = M.bronze(); rod((x - .075, y, z + L + .01), (x + .075, y, z + L + .01), .020, g, J, seg=6); rod((x, y, z + L), (x, y, z + L + .15), .018, mat('#6b2c1c', .8), J, seg=6); ball(.036, g, J, (x, y, z + L + .17), (1, 1, .7), seg=8)


def rack(x, y, rot, n=5, curved=False):
    J = M.turned((x, y, .03), (0, 0, rot)); w = n * .165 + .10; M.trestle(w, .80, J, (.16, .62))
    for k in range(n): sword(J, (k - (n - 1) / 2) * .165, .12, .66 + .05 * (k % 2), -.15, curved)


def shields(x, y, rot, n=3, r=.17):
    """Finished shields on a sloping stand."""
    J = M.turned((x, y, .03), (0, 0, rot)); w = n * (2 * r + .04)
    for s in (-1, 1): rod((s * w / 2, -.08, 0), (s * w / 2, .10, .62), .026, M.wood(), J); rod((s * w / 2, .30, 0), (s * w / 2, .10, .58), .022, M.wood(1), J)
    for z, o in ((.16, -.05), (.48, .05)): rod((-w / 2 - .05, o, z), (w / 2 + .05, o, z), .024, M.wood(3), J)
    for k in range(n): M.shield(((k - (n - 1) / 2) * (2 * r + .04), -.06, .33), r, (72, 0, 0), J)


def anvil(x, y, rot=0, k=1.):
    """Iron block with a beak on a stump, a glowing blade on it, hammer and tongs."""
    J = M.turned((x, y, .03), (0, 0, rot)); J.scale = (k,) * 3; loft([(0, .20, .20), (.05, .18, .18), (.30, .17, .17)], M.wood(1), J, seg=14, sub=1); tube(ringpts(.18, .18, .22, n=16), .016, IRON(), J, closed=True); ball(.165, mat('#c99b5e', .9), J, (0, 0, .30), (1, 1, .06), seg=14)
    box(.24, .20, .06, (0, 0, .33), IRON(), J); box(.17, .13, .08, (0, 0, .39), IRON(), J); box(.36, .19, .09, (-.02, 0, .47), mat('#747c88', .35, .5), J); rod((.15, 0, .48), (.36, 0, .50), .065, mat('#747c88', .35, .5), J, r2=.012, seg=10)
    box(.52, .055, .024, (-.12, -.02, .53), glow('#ff8a1e', .9), J, rot=(0, 0, 24)); box(.16, .05, .026, (-.38, -.14, .53), IRON(), J, rot=(0, 0, 24))
    rod((.10, -.02, .56), (.02, .34, .66), .018, M.wood(3), J, seg=6); box(.09, .15, .09, (.10, -.04, .57), IRON(), J, rot=(0, 0, -12))


def trough(S, x, y, X, Y, cols, h=.24):
    for a in ((x, y - Y, 2 * X + .1, .10), (x, y + Y, 2 * X + .1, .10), (x - X, y, .10, 2 * Y - .1), (x + X, y, .10, 2 * Y - .1)): S.add(a[0], a[1], .03 + h / 2, a[2], a[3], h, cols)
    box(2 * X - .06, 2 * Y - .06, .03, (x, y, h - .05), WATER())


def smithy(age):
    """Open forge under a tiled roof on posts, before it the anvil; at the side the tall smelting furnace; finished blades and shields out in front."""
    def go():
        S = T3.Stone(); T2.POSTS.clear()
        if age == 2: y_ = T2.yard(1.45, 1.45); y_.done()
        elif age == 3: T3.yard(1.45, 1.45).done()
        else: T4.yard(1.45, 1.45).done()
        box(2.8, 2.8, .035, (0, 0, .02), mat('#8f6c4a', 1, noise=.26, scale=5)); X0, X1, Y0, Y1, G, F = -.46, 1.34, .12, 1.34, 1.30, .10; cx, cy, X, Y = (X0 + X1) / 2, (Y0 + Y1) / 2, (X1 - X0) / 2, (Y1 - Y0) / 2
        floor = {2: T2.SAND, 3: T3.GRAN, 4: T4.GREY}[age]; box(2 * X + .10, 2 * Y + .10, F, (cx, cy, F / 2 + .01), T2.STONED() if age < 4 else mat('#bc907a', .9)); T3.flat(S, X0 - .04, X1 + .04, Y0 - .04, Y1 + .04, F + .01, floor, .28)
        # back wall and half of the right side
        if age == 2:
            B = Blocks(); T2.brick_wall(B, cx, Y1 - .06, X, .07, F, G, faces='S'); T2.brick_wall(B, X1 - .06, Y1 - .34, .07, .30, F, G, faces='SE'); B.done()
        else:
            cols = T3.SAND if age == 3 else T4.RED; S.wall(cx, Y1 - .06, X, .08, F, G, cols, faces='S'); S.wall(X1 - .06, Y1 - .34, .08, .30, F, G, cols, faces='SE')
        for px, py in ((X0 + .06, Y0 + .04), (.80, Y0 + .04), (X1 - .06, Y0 + .04), (X0 + .06, Y1 - .20)):
            if age == 2: box(.20, .20, .10, (px, py, F + .05), T2.STONED()); rod((px, py, F), (px, py, G), .062, T2.LACQ(), seg=10); box(.34, .10, .06, (px, py, G - .04), T2.LACQ())
            elif age == 3: T3.column(S, px, py, F, G, .068, 'xy')
            else: T4.post(S, px, py, F, G, .066)
        beam = T2.LACQ() if age < 4 else mat('#ae6a55', .9, noise=.1); box(2 * X + .24, .11, .10, (cx, Y0 + .04, G + .03), beam); box(.11, 2 * Y + .1, .10, (X1 - .06, cy, G + .03), beam); box(.11, 2 * Y + .1, .10, (X0 + .06, cy, G + .03), beam)
        if age == 2: T2.hip(cx, cy, X + .24, Y + .26, .42, G + .07, G + .62, 5); z = G + .56
        elif age == 3: z = T3.eave(S, cx, cy, X, Y, G + .08, .20, .13, kud=.42, r=.046); T3.slabs(S, cx, cy, X + .02, Y + .02, X - .42, Y - .38, z - .04, z + .22, 2, .22); z += .20
        else: z = T4.chhajja(S, cx, cy, X, Y, G + .16, .20, .08, br=.30, bh=.14); box(2 * X - .1, 2 * Y - .1, .12, (cx, cy, G + .10), mat('#5b2f24', 1)); T3.flat(S, cx - X, cx + X, cy - Y, cy + Y, z - .01, T4.ROSE, .28); T4.parapet(S, cx, cy, X - .04, Y - .04, z, h=.17); z += .10
        # the raised middle through which smoke and heat go out
        [rod((cx + a * .40, cy + b * .15, z - .1), (cx + a * .40, cy + b * .15, z + .24), .032, beam, seg=6) for a in (-1, 0, 1) for b in (-1, 1)]; box(.80, .24, .22, (cx, cy, z + .08), SOOT()); T2.hip(cx, cy, .62, .36, .34, z + .20, z + .50, 3, small=True)
        [finial(cx + u, cy, z + .52, .055) for u in (-.32, .32)]
        # hearth under the edge of the roof
        hx, hy = .32, .30; hc = {2: T2.FIRED, 3: T3.GRAN, 4: T4.RED}[age]
        for k in range(5): z_ = F + .04 + k * .078; S.add(hx, hy - .22, z_, .62, .10, .07, hc); S.add(hx + .30, hy, z_, .10, .52, .07, hc); S.add(hx - .30, hy, z_, .10, .52, .07, hc)
        box(.56, .44, .30, (hx, hy, F + .17), SOOT()); coals(hx, hy, F + .36, .24, 34); flame(hx + .03, hy + .06, F + .40, .30, .09)
        box(.70, .10, .52, (hx, hy + .28, F + .30), mat('#7a4a34', 1, noise=.3, scale=8))
        [rod((X0 + .36 + k * .13, Y1 - .16, F + .62), (X0 + .36 + k * .13, Y1 - .16, F + .98 + .05 * (k % 2)), .018, IRON(), seg=5) for k in range(5)]; rod((X0 + .28, Y1 - .16, F + 1.0), (X0 + .98, Y1 - .16, F + 1.0), .022, M.wood(), seg=6)
        # side of the furnace
        if age > 2: S.course(-.96, .84, .47, .47, [(.02, .02), (.02, .10), (-.03, .12)], floor, .24, .10)
        else: tube(ringpts(.50, .50, .05, n=26, cx=-.96, cy=.84), .045, mat('#96573f', .95, noise=.2), closed=True)
        furnace(-.96, .84); bellows(-1.18, .12, -1.04, .46, .145)
        # yard
        anvil(.04, -.52, 14, 1.25); trough(S, 1.04, -.56, .19, .34, hc if age != 2 else T2.SAND); rack(-.92, -.74, 0, 5, age == 4); shields(.54, -1.20, 0, 3, .165)
        def stock():      # charcoal and bars of iron
            for k in range(5): a = k * 1.3; ball(.055 + .012 * (k % 3), mat('#2d2826', 1), None, (1.18 + .09 * math.cos(a), .0 + .07 * math.sin(a), .06 + .05 * (k == 4)), (1.2, 1, .8), seg=7)
            for k in range(4): box(.42, .05, .035, (-.16 + .012 * k, -1.02 + .06 * (k % 2), .06 + .036 * (k // 2)), IRON(), rot=(0, 0, 6 - 4 * k))
        stock()
        if age == 4: [S.lathe(px, py, .04, [(0, .10), (.30, .085), (.31, .12), (.36, .12), (.38, .06), (.44, .08), (.52, .01)], T4.MARB, 8) for px, py in ((1.38, -1.38), (-1.38, -1.38))]
        elif age == 3: [S.lathe(px, py, .04, [(0, .10), (.30, .09), (.31, .12), (.37, .12), (.38, .06), (.44, .08), (.52, .01)], T3.PALE, 8) for px, py in ((1.38, -1.38), (-1.38, -1.38))]
        M.banner(-1.26, -1.12, 1.8, .42, .80); S.done()
    return go


# ------------------------------------------------------------------ house of healing
GREENS = ('#5c8a34', '#74a043', '#477329', '#8db257', '#3d6a3a')


def leaves(P, r, n, cols, size=.05):
    """A cloud of small leaves round the points P (x, y, z)."""
    V, F, C = [], [], []
    for x, y, z in P:
        for k in range(n):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); q = r * rnd.uniform(.55, 1.05); p = Vector((x, y, z)) + Vector((d.x, d.y, d.z * .8)) * q; u = d.cross(Vector((rnd.random(), rnd.random(), 1))).normalized() * size * rnd.uniform(.7, 1.2); v = (d.cross(u).normalized() * .6 + d * .35) * size * rnd.uniform(.7, 1.2)
            i = len(V); V += [p - u, p - v, p + u, p + v]; F.append((i, i + 1, i + 2, i + 3)); g = rnd.uniform(.78, 1.15) * (.78 + .30 * (d.z + 1) / 2); C += [[c * g for c in lin(rnd.choice(cols))]] * 4
    mesh(V, F, mat('#ffffff', .8, vcol=True), cols=C, smooth=False)


def game_tree(x, y, h=1.65, r=.52):
    """A shady neem of the courtyard."""
    m = mat('#6b4c33', .95, noise=.35, scale=10, bump=.6); tube([(x, y, 0), (x + .03, y, h * .35), (x - .02, y + .02, h * .7), (x, y, h)], [.115, .088, .075, .04], m, seg=10); P = [(x, y, h + .34)]
    for k in range(11):
        a = k * 2.4; q = r * (.42 + .42 * ((k * 5) % 11) / 11); z = h + .20 * math.sin(k * 1.9) + .10; p = (x + q * math.cos(a), y + q * math.sin(a), z); P.append(p); rod((x, y, h * .66), p, .026, m, r2=.012, seg=6); ball(r * .36, mat('#3d6630', 1), None, p, (1, 1, .8), seg=8)
    leaves(P, r * .46, 190, GREENS[:4], .036)


def cot(x, y, z, rot=0, L=.66, w=.34, ill=False):
    """String bed with a white sheet and a pillow."""
    J = M.turned((x, y, z), (0, 0, rot)); t = H.TIMB()
    for a in (-1, 1):
        for b in (-1, 1): rod((a * L / 2, b * w / 2, 0), (a * L / 2, b * w / 2, .22), .026, t, J, seg=7)
        rod((-L / 2, a * w / 2, .17), (L / 2, a * w / 2, .17), .020, t, J, seg=6); rod((a * L / 2, -w / 2, .17), (a * L / 2, w / 2, .17), .020, t, J, seg=6)
    box(L * .94, w * .92, .05, (0, 0, .20), mat('#f7f1e2', .95, noise=.05), J); box(L * .30, w * .98, .035, (L * .26, 0, .222), mat('#7ba08c', .95, noise=.1), J); ball(.085, mat('#fffaf0', .95), J, (-L * .36, 0, .255), (.8, 1.5, .5), seg=10)


def herbbed(S, x, y, X, Y, kind, cols):
    """A small raised bed; kind picks leaf and flower."""
    S.course(x, y, X, Y, [(.02, .03), (.02, .11), (-.01, .12)], cols, .22, .05); box(2 * X - .06, 2 * Y - .06, .06, (x, y, .07), mat('#5b3f2a', 1, noise=.3, scale=9)); g, f = ((GREENS[1], '#ffe27a'), (GREENS[3], '#b67fd0'), (GREENS[0], '#f6f2e6'), (GREENS[4], '#e2683a'))[kind % 4]; P = []
    for i in range(max(2, round(2 * X / .15))):
        for j in range(max(2, round(2 * Y / .15))): P.append((x - X + .09 + i * (2 * X - .18) / max(1, round(2 * X / .15) - 1), y - Y + .09 + j * (2 * Y - .18) / max(1, round(2 * Y / .15) - 1), .15 + .03 * (kind % 2)))
    leaves(P, .088, 26, (g, g, GREENS[3]), .034)
    for px, py, pz in P: [ball(.021, mat(f, .8), None, (px + rnd.uniform(-.05, .05), py + rnd.uniform(-.05, .05), pz + .105), seg=5) for _ in range(3)]


def drying(x, y, rot=0, w=.86, n=6):
    """Bunches of herbs hung on a frame to dry."""
    J = M.turned((x, y, .03), (0, 0, rot)); [rod((s * w / 2, q * .13, 0), (s * w / 2, 0, .82), .022, M.wood(1), J, seg=6) for s in (-1, 1) for q in (-1, 1)]; [rod((-w / 2 - .06, o, z), (w / 2 + .06, o, z), .020, M.wood(3), J, seg=6) for z, o in ((.80, 0), (.50, -.05))]
    for r_, (z, o) in enumerate(((.78, 0), (.48, -.05))):
        for k in range(n - r_):
            u = -w / 2 + (k + .5 + .0 * r_) * w / (n - r_); c = ('#7f9a45', '#a9a04a', '#8a6fa0', '#6b8a3a', '#c09a4a', '#9a5f3a')[(k + r_ * 2) % 6]; loft([(0, .012, .012), (-.05, .022, .022), (-.13, .055, .045), (-.21, .048, .04), (-.24, .01, .01)], mat(c, .95, noise=.35, scale=26, bump=.6), J, (u, o - .02, z), seg=9, sub=2, fold=.12, nfold=5)


def mortar(x, y, k=1.):
    loft([(0, .13, .13), (.05, .11, .11), (.10, .10, .10), (.24, .17, .17), (.30, .18, .18), (.30, .13, .13), (.22, .09, .09)], T3_STONE(), None, (x, y, .03), seg=18, sub=2).scale = (k, k, k); ball(.12 * k, mat('#7f9a45', 1), None, (x, y, .03 + .25 * k), (1, 1, .3), seg=10); rod((x, y, .03 + .25 * k), (x + .16 * k, y - .10 * k, .03 + .86 * k), .036 * k, M.wood(3), r2=.028 * k, seg=9)


def T3_STONE(): return mat('#a49a8c', .85, noise=.2, scale=12)


TREE = (.02, -.04, 1.62, .55)      # it stands there before the house and after it


def arogya(age):
    """Two low white wings under tiles with beds in the open veranda, round a garden of herbs with one shady tree; mortars, jars and drying herbs."""
    def go():
        S = (T3 if age == 3 else T4).yard(1.45, 1.45); gr = T3.GRAN if age == 3 else T4.GREY; T3.flat(S, -1.42, 1.42, -1.42, 1.42, .030, gr, .30); F, G, D_ = .17, 1.14, .74
        wings = ((0, 1.40 - D_ / 2, 1.40, D_ / 2, 'S'), (-1.40 + D_ / 2, -.34, D_ / 2, 1.00, 'E')); pc = T3.SAND if age == 3 else T4.RED
        for cx, cy, X, Y, s in wings:
            S.course(cx, cy, X, Y, [(.04, .02), (.04, F - .04), (.06, F - .03), (.06, F)], gr if age == 3 else T4.RED, .34, .14); box(2 * X, 2 * Y, F - .03, (cx, cy, F / 2), mat('#8a7a68', 1)); T3.flat(S, cx - X, cx + X, cy - Y, cy + Y, F, ['#dcc6a0', '#cfb78e', '#e6d3b0'], .26)
        # white walls behind the verandas, a green-blue foot, doors and niches with jars
        foot = mat('#6f9a86', .95, noise=.12, scale=8); box(2.80, .12, G - F, (0, 1.34, (F + G) / 2), LIME()); box(.12, 1.98, G - F, (-1.34, -.34, (F + G) / 2), LIME())
        if COLD: [box(.34, .15, .20, (-1.225 + .35 * q, 1.34, F + .10), foot) for q in range(8)]; [box(.15, .32, .20, (-1.34, -1.165 + .33 * q, F + .10), foot) for q in range(6)]      # in the fall it breaks into pieces
        else: box(2.80, .15, .20, (0, 1.34, F + .10), foot); box(.15, 1.98, .20, (-1.34, -.34, F + .10), foot)
        box(.10, D_ - .06, G - F, (1.35, 1.40 - D_ / 2, (F + G) / 2), LIME()); box(.13, D_ - .05, .20, (1.35, 1.40 - D_ / 2, F + .10), foot); T2.window(1.40, 1.06, F + .50, 'E', .24, .30); box(D_ - .06, .10, G - F, (-1.40 + D_ / 2, -1.30, (F + G) / 2), LIME()); box(D_ - .05, .13, .20, (-1.40 + D_ / 2, -1.30, F + .10), foot); T2.window(-1.40 + D_ / 2, -1.35, F + .50, 'S', .24, .30)
        for x in (-.10, .62): box(.30, .05, .22, (x, 1.27, F + .60), DARK_()); [loft([(0, .035, .035), (.05, .05, .05), (.09, .025, .025), (.11, .032, .032)], mat(c, .6), None, (x + u, 1.23, F + .50), seg=9, sub=2) for u, c in ((-.09, '#a9502b'), (0, '#f0e2c4'), (.09, '#3f7f86'))]
        # beds
        for x in (-.30, .34, .99): cot(x, .84, F, 0, .54, .32)
        for y in (-.95, -.30, .32): cot(-.84, y, F, 90, .54, .32)
        # pillars and roofs
        L1 = [(-.62, .70), (.02, .70), (.66, .70), (1.32, .70)]; L2 = [(-.70, .06), (-.70, -.62), (-.70, -1.28)]
        if age == 3:
            for a, b in L1 + L2: T3.column(S, a, b, F, G, .052, 'xy')
            S.add(.32, .70, G + .03, 2.10, .11, .09, pc); S.add(-.70, -.32, G + .03, .11, 2.02, .09, pc)
        else: T4.arcade(S, (-.70, .70), (1.34, .70), 3, F, G + .06, T4.RED, T4.MARB, .040, .08); T4.arcade(S, (-.70, -1.30), (-.70, .70), 3, F, G + .06, T4.RED, T4.MARB, .040, .08)
        z = G + .07; T2.hip(-1.02, -.30, .52, 1.22, .86, z, z + .42, 4, axis='y'); T2.hip(0, 1.06, 1.58, .52, 1.14, z + .005, z + .44, 4)
        if age == 4: [T4.chhatri(S, x, y, z + .36, .15, .30, .26) for x, y in ((-1.02, 1.06),)]
        else: finial(-1.02, 1.06, z + .45, .06)
        finial(1.10, 1.06, z + .45, .055); finial(-1.02, -1.10, z + .43, .055)
        # garden
        kc = T3.PALE if age == 3 else T4.MARB; box(1.86, 1.86, .02, (.42, -.42, .045), mat('#c9a870', 1, noise=.15, scale=6))
        for i, (x, y, X, Y) in enumerate(((.02, -.86, .26, .26), (.84, -.86, .26, .26), (.84, -.04, .26, .26))): herbbed(S, x, y, X, Y, i, kc)
        S.course(.02, -.04, .26, .26, [(.02, .03), (.02, .14), (-.02, .16)], kc, .22, .07); box(.44, .44, .08, (.02, -.04, .09), mat('#5b3f2a', 1)); seen = set(bpy.data.objects); game_tree(*TREE); [o.__setitem__('lives', 1) for o in set(bpy.data.objects) - seen]
        S.lathe(.43, -.45, .03, [(0, .17), (.13, .17), (.15, .19), (.17, .19), (.17, .14), (.12, .13)], kc, 8); ball(.135, WATER(), None, (.43, -.45, .165), (1, 1, .06), seg=14)
        # work of the physicians
        drying(1.30, -.42, 90, .84, 6); mortar(1.24, -1.22, 1.05); mortar(.94, -1.30, .72)
        for x, y, k, c in ((1.30, .42, .95, '#a9502b'), (1.32, .20, .72, '#e8dcc0'), (-.46, -1.02, .62, '#3f7f86')): M.jar(x, y, k, c)
        M.banner(-.40, -1.32, 1.5, .34, .60); S.done()
    return go


def DARK_(): return mat('#1d120b', 1)


# ------------------------------------------------------------------ bamboo fence and its gate
FH = .66      # height of the upper rail


def culm(a, b, r=.026, k=None, knots=True, tip=False): W.pole(a, b, r, rnd.choice(W.BAMBOO) if k is None else W.BAMBOO[k % 5], tip, knots)


def lattice(p, d, L, z0=.09, z1=FH, n=1):
    """Crossed split bamboo from p along d; ends meet the next piece at the same height."""
    o = Vector((d.y, -d.x, 0)) * .030; o = o if o.x - o.y > 0 else -o; Z = Vector((0, 0, 1)); w = L / n
    for k in range(n):
        a, b = p + d * w * k, p + d * w * (k + 1); culm(a + Z * z0, b + Z * z1, .021, k, False); culm(a + Z * z1 + o, b + Z * z0 + o, .021, k + 2, False); W.tie(*((a + b) / 2 + Z * (z0 + z1) / 2 + o * .5), .034, 2)
    for z in (z0 + .05, z1): culm(p + Z * z - o * .3, p + d * L + Z * z - o * .3, .027, 0 if z == z1 else 3)


def fence1(mask, cx=0, cy=0):
    """One tile of fence: a post in the middle, a lattice to every neighbour that is fence too."""
    p = Vector((cx, cy, 0)); culm(p, p + Vector((0, 0, FH + .20)), .046, 0, True, True); [W.tie(cx, cy, z, .054, 3) for z in (.15, FH)]; ball(.075, mat('#8f7050', 1, noise=.3), None, (cx, cy, .0), (1.2, 1.2, .5), seg=9)
    for a, b in W.ways(mask):
        d = Vector((a, b, 0)); lattice(p, d, .5, n=2); q = p + d * .25; culm(q, q + Vector((0, 0, FH + .07)), .030, 2, True, True)
    for k in range(5): a, r = rnd.uniform(0, PI2), rnd.uniform(.08, .2); g = (cx + r * math.cos(a), cy + r * math.sin(a)); rod((*g, 0), (g[0] + rnd.uniform(-.04, .04), g[1] + rnd.uniform(-.04, .04), rnd.uniform(.07, .14)), .010, mat(rnd.choice(('#6f8a35', '#8a9c42', '#56702a')), .9), r2=.002, seg=4)


def fence_rise(mask, k):
    """How a piece goes up: 1 the post and the lower rail, poles lying ready; 2 the uprights and one half of the lattice."""
    p = Vector((0, 0, 0)); Z = Vector((0, 0, 1)); culm(p, p + Z * (FH + .20), .046, 0, True, True); W.tie(0, 0, .15, .054, 3); ball(.09, mat('#7a5232', 1, noise=.3), None, (.10, -.08, .0), (1.3, 1.1, .6), seg=9)
    for a, b in W.ways(mask):
        d = Vector((a, b, 0)); culm(p + Z * .14, p + d * .5 + Z * .14, .027, 3)
        if k == 2:
            culm(p + d * .25, p + d * .25 + Z * (FH + .07), .030, 2, True, True); culm(p + Z * FH, p + d * .5 + Z * FH, .027, 0)
            for j in (0, 1): culm(p + d * .25 * j + Z * .09, p + d * .25 * (j + 1) + Z * FH, .021, j, False)
    if k == 1:
        for j in range(4): culm((-.30 + .02 * j, -.26 + .05 * j, .03 + .035 * (j % 2)), (.26 + .03 * j, -.24 + .05 * j, .03 + .035 * (j % 2)), .021, j, False)


def fencegate_rise(k):
    """The gate goes up in four steps: poles brought, posts set, fence and cross beams tied, the leaf hung and the little roof begun."""
    X, Z, T = 1.5, Vector((0, 0, 1)), 1.52
    if k == 1:
        for x, y in ((-X + .06, -.36), (X - .06, -.36), (X - .06, .36), (-X + .06, .36)): rod((x, y, 0), (x, y, .22), .022, mat('#e2bf86', .9), seg=7)
        for y in (-.36, .36): rod((-X + .06, y, .18), (X - .06, y, .18), .009, mat('#f4e6c0', .9), seg=5)
        for j in range(7): culm((-1.1 + .03 * j, -.18 + .055 * (j % 4), .05 + .08 * (j // 4)), (.35 + .04 * j, -.16 + .055 * (j % 4), .05 + .08 * (j // 4)), .040, j, True)
        for s in (-1, 1): ball(.13, mat('#8a5f38', 1, noise=.2), None, (s * .5, .14, .02), (1.3, 1, .6), seg=10); box(.16, .24, .012, (s * .5, 0, .012), mat('#4d3826', 1))
        for j in range(5): rod((.80 + .04 * j, -.22, .05 + .03 * (j % 2)), (1.12 + .03 * j, .16, .05 + .03 * (j % 2)), .022, mat('#d8b050', .95, noise=.3), seg=6)
        return
    for c in (-1, 1) if k < 4 else (): culm((c, 0, 0), (c, 0, FH + .20), .046, 0, True, True); W.tie(c, 0, .15, .054, 3)
    for s in (-1, 1):
        for y in (-.09, .09): culm((s * .5, y, 0), (s * .5, y, T), .050, 0 if y < 0 else 3)
        [W.tie(s * .5, y, .20, .060, 3) for y in (-.09, .09)]
        for q in (-.25, .25) if k < 4 else (): culm((s + q, 0, 0), (s + q, 0, FH + .07), .030, 2, True, True)
    if k == 2:
        for j in range(4): culm((-.42 + .02 * j, -.34 + .06 * j, .04), (.46 + .03 * j, -.30 + .06 * j, .04), .030, j, False)
        return
    for c in (-1, 1):
        if k == 3:
            for z in (.14, FH): culm((c - .5, 0, z), (c + .5, 0, z), .027, 0 if z == FH else 3)
            for j in range(4): culm((c - .5 + .25 * j, 0, .09), (c - .25 + .25 * j, 0, FH), .021, j, False)
        else: fence1(3, c)
    for s in (-1, 1): rod((s * .5, -.16, T - .10), (s * .5, .16, T - .10), .030, M.wood(1), seg=7); [W.tie(s * .5, y, T - .12, .060, 3) for y in (-.09, .09)]
    for y in (-.12, .12): culm((-.66, y, T - .02), (.66, y, T - .02), .040, 1)
    if k == 4:
        J = joint(None, (-.44, 0, 0)); w = .88
        for j in range(8): x = .04 + j * (w - .08) / 7; rod((x, 0, .06), (x, 0, 1.02 + .05 * math.sin(math.pi * j / 7)), .036, mat(W.BAMBOO[j * 3 % 5], .6, noise=.16, scale=9), J, seg=8)
        for z in (.20, .54, .90): rod((0, -.045, z), (w, -.045, z), .024, M.wood(3), J, seg=7)
        for j in range(7): x = -.66 + 1.32 * j / 6; tube([(x, -.27, T - .02), (x, -.19, T + .13), (x, 0, T + .22), (x, .19, T + .13), (x, .27, T - .02)], .018, mat('#d9b566', .8), seg=6)
        for y, z in ((-.19, .13), (0, .22), (.19, .13)): rod((-.70, y, T + z), (.70, y, T + z), .018, mat('#caa352', .8), seg=6)
    else: rod((.30, -.62, 0), (.36, -.12, T - .05), .022, M.wood(3), seg=6); rod((.52, -.62, 0), (.58, -.12, T - .05), .022, M.wood(3), seg=6); [rod((.30 + .06 * t, -.62 + .5 * t, T * t), (.52 + .06 * t, -.62 + .5 * t, T * t), .015, M.wood(1), seg=6) for t in (.18, .36, .54, .72, .88)]


BURNT = ('#3d2d20', '#4a3626', '#2f241b')


def stick(a, b, r=.021, burnt=False): W.pole(a, b, r, rnd.choice(BURNT) if burnt else rnd.choice(W.BAMBOO), False, not burnt)


def panel(p, d, k, seed):
    """Half a tile of lattice, from the post at p outward, after blows: 1 a strip snapped, one hanging; 2 the rail down, most strips gone."""
    g = random.Random(seed); Z = Vector((0, 0, 1)); o = Vector((d.y, -d.x, 0)) * .030; o = o if o.x - o.y > 0 else -o; q = p + d * .25; f = Vector((.6, -.6, 0))
    stick(p + Z * .14, p + d * .5 + Z * .14, .027)
    if k == 1:
        stick(p + Z * FH, p + d * .5 + Z * FH, .027); stick(q, q + Z * (FH + .07), .030); stick(p + Z * .09, q + Z * FH); stick(p + Z * FH + o, p + d * .10 + Z * (FH - .22) + o); stick(q + d * .13 + Z * .37 + o, p + d * .5 + Z * .09 + o)
        stick(q + Z * .09, p + d * .5 + Z * FH); W.tie(*(q + Z * FH), .045, 2); a = q + f * g.uniform(.25, .4) * .5; stick((a.x - .09, a.y - .03, .025), (a.x + .11, a.y + .05, .025))
    else:
        stick(q, q + Z * .33 + d * .04, .030, True); stick(p + Z * (FH - .05), q + d * .06 + Z * .16 + f * .06, .027, True); stick(q + d * .06 + Z * .09, p + d * .5 + Z * FH); stick(p + d * .5 + Z * .10, p + d * .5 + Z * FH, .024)
        for j in range(4): t = g.uniform(0, PI2); a = p + d * g.uniform(.10, .42) + f * g.uniform(.10, .34); L = g.uniform(.08, .16); stick((a.x - L * math.cos(t), a.y - L * math.sin(t), .025), (a.x + L * math.cos(t), a.y + L * math.sin(t), .03 + .05 * (j == 0)), .021, j < 2)


def fence_hurt(mask, k):
    """Battered and broken: what is light falls lightly. A few canes on the ground, no heap."""
    Z = Vector((0, 0, 1)); p = Vector((0, 0, 0)); top = Vector((.02, -.02, FH + .20)) if k == 1 else Vector((.09, -.06, FH - .02))
    W.pole(p, top, .046, W.BAMBOO[0], k == 1, True); [W.tie(top.x * z / top.z, top.y * z / top.z, z, .054, 3) for z in ((.15, FH) if k == 1 else (.15,))]; ball(.075, mat('#8f7050', 1, noise=.3), None, (0, 0, .0), (1.2, 1.2, .5), seg=9)
    if k == 2: stick((-.12, -.24, .03), (.16, -.20, .03), .040, True)
    for i, (a, b) in enumerate(W.ways(mask)): panel(p, Vector((a, b, 0)), k, mask * 8 + i)


def bite(objs, c, r):
    """Straws round a place are gone."""
    import bmesh; from ruin import islands
    for o in objs:
        if o.type != 'MESH' or len(o.data.vertices) < 40: continue
        v = np.array([tuple(o.matrix_world @ q.co) for q in o.data.vertices]); lab = islands(len(v), [tuple(f.vertices) for f in o.data.polygons]); n = np.bincount(lab)
        m = np.stack([np.bincount(lab, v[:, i]) for i in range(3)], 1) / n[:, None]; gone = (np.linalg.norm((m - np.array(c)) * (1, 1, .6), axis=1) < r * (.8 + .4 * np.random.RandomState(5).rand(len(n))))[lab]
        if gone.any(): b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.where(gone)[0]], context='VERTS'); b.to_mesh(o.data); b.free()


def fencegate_hurt(open_, k):
    """1: straw torn from the roof, a cloth in rags, canes of the leaf broken; 2: two posts snapped, the roof sunk on them, the leaf hanging."""
    X, Z, T = 1.5, Vector((0, 0, 1)), 1.52; low = T - .42
    for c in (-1, 1):
        kk = 1 if k == 1 and c > 0 else 2 if k == 2 else 0
        if not kk: fence1(3, c); continue
        p = Vector((c, 0, 0)); culm(p, p + Z * (FH + .20) + (Vector((.05, -.04, -.1)) if kk == 2 else p * 0), .046, 0, kk == 1, True); W.tie(c, 0, .15, .054, 3)
        for i, d in enumerate((Vector((-1, 0, 0)), Vector((1, 0, 0)))): panel(p, d, kk if (d.x * c > 0 or c > 0) else 1, 50 + i + 3 * c)
    for s in (-1, 1):
        for y in (-.09, .09):
            h = low + .02 * (y > 0) if k == 2 and s > 0 else T; W.pole((s * .5, y, 0), (s * .5 + (.03 if h < T else 0), y, h), .050, BURNT[1] if h < T and y < 0 else W.BAMBOO[0], False, True)
            [W.tie(s * .5, y, z, .060, 3) for z in (.20, FH, T - .12) if z < h]
    seen = set(bpy.data.objects); rod((-.5, -.16, T - .10), (-.5, .16, T - .10), .030, M.wood(1), seg=7); rod((.5, -.16, T - .10), (.5, .16, T - .10), .030, M.wood(1), seg=7)
    for y in (-.12, .12): culm((-.66, y, T - .02), (.66, y, T - .02), .040, 1)
    H.vault((0, 0, T), 0, -.70, .70, .27, .22, 3, pots=0, detail=1); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in seen]
    for o in new:      # the sheet under the straw: dark, with the bamboo ribs over it
        if o.type == 'MESH' and len(o.data.vertices) == 585: o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat('#33271c', 1, noise=.3, scale=20))
    bite(new, (.28, -.20, T + .14), .22 if k == 1 else .30); k == 2 and bite(new, (-.42, -.18, T + .15), .20)
    for x in np.linspace(-.56, .62, 7): tube([(x, -.290, T), (x, -.235, T + .143), (x, -.165, T + .192), (x, 0, T + .238), (x, .165, T + .192), (x, .235, T + .143), (x, .290, T)], .015, mat(BURNT[1] if k == 2 and x > 0 else '#c9a24e', .9), seg=6)
    for y, z in ((-.262, .09), (-.200, .172), (-.09, .222)): rod((-.66, y, T + z), (.66, y, T + z), .014, mat('#a88640', .9), seg=6)
    H.cloth(-.5, -.18, T - .16, .17, .42 if k == 1 else .24, tail=.09); k == 1 and H.cloth(.5, -.18, T - .16, .15, .20, tail=.12)
    if k == 2:
        bpy.context.view_layer.update(); Q = Matrix.Translation((-.5, 0, T - .1)) @ Matrix.Rotation(math.atan2(.36, 1.), 4, 'Y') @ Matrix.Translation((.5, 0, -(T - .1)))
        for o in [o for o in bpy.data.objects if o not in seen and o.type == 'MESH']: w = o.matrix_world.copy(); o.parent = None; o.matrix_parent_inverse = Matrix(); o.matrix_world = Q @ w
    J = joint(None, (-.44, 0, 0)); J.rotation_euler = (0, 0 if k == 1 else R(7), R(-68 if open_ else 0)); w = .88
    for i in range(8):
        x = .04 + i * (w - .08) / 7; h = 1.02 + .05 * math.sin(math.pi * i / 7); h = {1: {5: .56, 6: .34}, 2: {2: .60, 4: .30, 5: .0, 6: .42, 7: .22}}[k].get(i, h)
        if h: rod((x, 0, .06), (x, 0, h), .036, mat(BURNT[i % 3] if k == 2 and i > 3 else W.BAMBOO[i * 3 % 5], .6, noise=.16, scale=9), J, seg=8)
    for z in (.20, .54, .90): rod((0, -.045, z), (w if z < .5 or k == 1 else .50, -.045, z), .024, M.wood(3), J, seg=7)
    g = random.Random(4)
    for j in range(3 if k == 1 else 9): a, t, L = Vector((g.uniform(.0, .9), g.uniform(-.44, -.20), 0)), g.uniform(0, PI2), g.uniform(.08, .17); stick((a.x - L * math.cos(t), a.y - L * math.sin(t) * .5, .025), (a.x + L * math.cos(t), a.y + L * math.sin(t) * .5, .03), .024, j % 2 and k == 2)
    for j in range(14 if k == 1 else 40): x, y, t = g.uniform(-.1, .9), g.uniform(-.46, -.12), g.uniform(0, PI2); rod((x, y, .012), (x + .09 * math.cos(t), y + .09 * math.sin(t), .016), .008, mat(g.choice(('#d8b050', '#c39a42', '#4a3626')), .95), seg=4)


def struck(make, hurt):
    """A thing that knows how it looks when damaged (hurt.py asks for it)."""
    make.hurt = hurt; return make


def fencegate(open_):
    """Three tiles long, the middle one is the way: two tall posts under a little straw roof, one light leaf of bamboo."""
    def go():
        fence1(3, -1); fence1(3, 1); Z = Vector((0, 0, 1)); T = 1.52
        for s in (-1, 1):
            for y in (-.09, .09): culm((s * .5, y, 0), (s * .5, y, T), .050, 0 if y < 0 else 3)
            [W.tie(s * .5, y, z, .060, 3) for z in (.20, FH, T - .12) for y in (-.09, .09)]; rod((s * .5, -.16, T - .10), (s * .5, .16, T - .10), .030, M.wood(1), seg=7)
        for y in (-.12, .12): culm((-.66, y, T - .02), (.66, y, T - .02), .040, 1)
        H.vault((0, 0, T), 0, -.70, .70, .27, .22, 3, pots=0, detail=1)
        J = joint(None, (-.44, 0, 0)); J.rotation_euler = (0, 0, R(-68 if open_ else 0)); w = .88; m = lambda k: mat(W.BAMBOO[k % 5], .6, noise=.16, scale=9)
        for k in range(8): x = .04 + k * (w - .08) / 7; rod((x, 0, .06), (x, 0, 1.02 + .05 * math.sin(math.pi * k / 7)), .036, m(k * 3), J, seg=8); [rod((x, 0, z + .05 * (k % 2) - .008), (x, 0, z + .05 * (k % 2) + .008), .042, mat('#7d6430', .9), J, seg=8) for z in (.34, .70)]
        for z in (.20, .54, .90): rod((0, -.045, z), (w, -.045, z), .024, M.wood(3), J, seg=7)
        rod((.05, -.06, .22), (w - .05, -.06, .88), .022, M.wood(1), J, seg=7)
        for s in (-1, 1): H.cloth(s * .5, -.18, T - .16, .17, .42, tail=.09)
    return go


# ------------------------------------------------------------------ rest house
def wheel(J, x, y, r=.30):
    j = M.turned((x, y, r), (90, 0, 0), J); tube(ringpts(r - .03, r - .03, 0, n=26), .034, M.wood(1), j, closed=True); loft([(-.07, .05, .05), (.07, .05, .05)], M.wood(2), j, seg=10, sub=1); [rod((0, 0, 0), ((r - .04) * math.cos(PI2 * k / 8), (r - .04) * math.sin(PI2 * k / 8), 0), .018, M.wood(3), j, seg=6) for k in range(8)]


def cart(x, y, rot, load=True):
    """Traveller's cart, unyoked, its pole on the ground; the oxen are away at the grass."""
    J = M.turned((x, y, .03), (0, 6, rot)); [wheel(J, 0, s * .27) for s in (-1, 1)]; rod((0, -.30, .30), (0, .30, .30), .028, M.wood(2), J, seg=8); box(.84, .42, .045, (0, 0, .36), M.wood(3), J)
    for s in (-1, 1):
        rod((-.42, s * .20, .52), (.42, s * .20, .52), .018, W.CUT(), J, seg=6); [rod((a, s * .20, .37), (a, s * .20, .55), .016, M.wood(1), J, seg=6) for a in (-.40, -.13, .13, .40)]; rod((.36, s * .14, .35), (1.02, 0, .30), .024, M.wood(1), J, seg=7)
    rod((1.0, -.24, .31), (1.0, .24, .31), .024, M.wood(2), J, seg=7)
    if load: [box(.30, .34, .17, (-.22 + .33 * k, 0, .47), mat(c, .95, noise=.12, scale=9, bump=.3), J) for k, c in enumerate(('#e5d3a8', '#c9a46a'))]


def bale(x, y, z, rot=0, c='#e5d3a8', s=(.34, .24, .20)):
    J = M.turned((x, y, z), (0, 0, rot)); loft([(0, s[0] / 2 * .92, s[1] / 2 * .92), (s[2] * .2, s[0] / 2, s[1] / 2), (s[2] * .8, s[0] / 2, s[1] / 2), (s[2], s[0] / 2 * .9, s[1] / 2 * .9)], mat(c, .95, noise=.14, scale=9, bump=.4), J, sq=5, seg=20, sub=2)
    for u in (-.28, .28): tube([(u * s[0], b * s[1] * .53, s[2] * h) for b, h in ((-1, .02), (-1, .96), (1, .96), (1, .02))], .012, mat('#7a5230', .9), J, seg=5)


def sarai():
    """Rest house of the road: a square yard behind clay walls, one thatched gatehouse, rooms with a post veranda along two sides under flat roofs where people sleep on hot nights,
    a well, bales, a cart. It belongs to nobody: no banner, no colour of a side."""
    S = T3.Stone(); box(2.86, 2.86, .035, (0, 0, .018), mat('#b89262', 1, noise=.22, scale=5)); br = T2.FIRED; Q = 1.38; F, G, D_ = .10, 1.00, .56; wd = M.wood
    pl = lambda: mat('#e2c48e', .95, noise=.16, scale=5, bump=.4); red = lambda: mat('#a85a38', .95, noise=.14, scale=8)
    for cx, cy, X, Y in ((0, Q - D_ / 2, Q, D_ / 2), (-Q + D_ / 2, -D_ / 2, D_ / 2, Q - D_ / 2)):
        if COLD:      # in the fall the rooms are hollow, of clay bricks under their plaster, so that they crumble
            for (ax, ay), (bx, by) in (((cx - X, cy - Y + .07), (cx + X, cy - Y + .07)), ((cx - X, cy + Y - .07), (cx + X, cy + Y - .07)), ((cx - X + .07, cy - Y + .14), (cx - X + .07, cy + Y - .14)), ((cx + X - .07, cy - Y + .14), (cx + X - .07, cy + Y - .14))): bricks(S, ax, ay, bx, by, F, 9, .24, .10, .14, ['#e2c48e', '#d8b87f', '#cba972', '#e8cf9f'])
            [rod((cx - X + .1, cy + q, G - .03), (cx + X - .1, cy + q, G - .03), .035, wd(1), seg=7) for q in (-.15, .15)] if X > Y else [rod((cx - X + .1, cy + q * .3, G - .03), (cx + X - .1, cy + q * .3, G - .03), .035, wd(1), seg=7) for q in range(-3, 4)]
        else: box(2 * X, 2 * Y, G - F, (cx, cy, (F + G) / 2), pl()); box(2 * X + .03, 2 * Y + .03, .20, (cx, cy, .11), red())
        T3.flat(S, cx - X + .05, cx + X - .05, cy - Y + .05, cy + Y - .05, G + .03, ['#d3b683', '#c8a974', '#dcc292'], .30)
    # platform and veranda with timber posts, a narrow roof of bamboo and straw
    v = .30; box(2 * Q - D_, v, F, (D_ / 2, Q - D_ - v / 2, F / 2 + .02), mat('#c08c5c', .95, noise=.2)); box(v, 2 * Q - D_ - v, F, (-Q + D_ + v / 2, -(D_ + v) / 2, F / 2 + .02), mat('#c08c5c', .95, noise=.2))
    pn, pw = T3.P3('S', 0, Q - D_), T3.P3('E', -Q + D_, 0); yv, xv = Q - D_ - v + .03, -Q + D_ + v - .03
    for u in (-.22, .28, .78, 1.20): 
        if u < 1.1: box(.28, .05, .64, pn(u, .0, F + .33), DARK_()); [box(.05, .09, .68, pn(u + q * .16, .01, F + .34), wd(1)) for q in (-1, 1)]; box(.44, .10, .055, pn(u, .01, F + .69), wd(3))
        rod((u - .25 if u < 1.1 else 1.30, yv, F), (u - .25 if u < 1.1 else 1.30, yv, .82), .034, wd(1), seg=8)
    for u in (-1.02, -.54, -.06):
        box(.05, .28, .64, pw(u, .0, F + .33), DARK_()); [box(.09, .05, .68, pw(u + q * .16, .01, F + .34), wd(1)) for q in (-1, 1)]; box(.10, .44, .055, pw(u, .01, F + .69), wd(3)); rod((xv, u - .24, F), (xv, u - .24, .82), .034, wd(1), seg=8)
    rod((xv - .05, yv, .82), (Q, yv, .82), .034, wd(3), seg=8); rod((xv, -Q + .05, .82), (xv, yv, .82), .034, wd(3), seg=8)
    H.straw(lambda q, t: Vector((xv - .06 + (Q - xv + .06) * t, yv - .06 + (v + .06) * q, .82 + .17 * q)), 2, thick=.036, fringe=.03); H.straw(lambda q, t: Vector((xv + .06 - (v + .06) * q, -Q + (yv + .06 + Q) * t, .82 + .17 * q)), 2, thick=.036, fringe=.03)
    para = lambda a, b: bricks(S, *a, *b, G + .04, 2, .15, .065, .08, br)
    para((-Q + D_, Q - D_ + .04), (Q, Q - D_ + .04)); para((Q - .04, Q - D_), (Q - .04, Q)); para((Q, Q - .04), (-Q, Q - .04)); para((-Q + .04, Q), (-Q + .04, -Q)); para((-Q, -Q + .04), (-Q + D_, -Q + .04)); para((-Q + D_ - .04, -Q), (-Q + D_ - .04, Q - D_))
    # painted border of white rice paste on the outer wall
    wh = mat('#fbf4e2', .95); p = T3.P3('S', -Q + D_ / 2, -Q); [rod(p(-.24 + k * .12, .008, .27 + .09 * (k % 2)), p(-.24 + (k + 1) * .12, .008, .27 + .09 * ((k + 1) % 2)), .011, wh, seg=5) for k in range(4)]; pe = T3.P3('E', Q, Q - D_ / 2); [rod(pe(-.24 + k * .12, .008, .27 + .09 * (k % 2)), pe(-.24 + (k + 1) * .12, .008, .27 + .09 * ((k + 1) % 2)), .011, wh, seg=5) for k in range(4)]
    for q in (p, pe): box(.16, .16, .03, q(0, -.055, .66), DARK_()); [rod(q(-.07 + .07 * k, .03, .58), q(-.07 + .07 * k, .03, .74), .012, wd(3), seg=5) for k in range(3)]; rod(q(-.12, .03, .58), q(.12, .03, .58), .018, wd(3), seg=5); rod(q(-.12, .03, .74), q(.12, .03, .74), .018, wd(3), seg=5)
    # the low walls one looks over
    hw = .34; gx, gw = -.24, .98; y_ = -Q + .06
    for a, b in (((gx + gw / 2, y_), (Q, y_)), ((Q - .06, -Q), (Q - .06, Q - D_))):
        L = (abs(b[0] - a[0]) + .12 * (a[0] == b[0]), abs(b[1] - a[1]) + .12 * (a[1] == b[1])); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); box(*L, hw, (*m, hw / 2 + .02), pl()); box(L[0] + .02, L[1] + .02, .11, (*m, .07), red()); bricks(S, *a, *b, hw + .02, 1, .15, .055, .17, br)
    box(.26, .26, .50, (Q - .07, -Q + .07, .27), pl()); box(.32, .32, .06, (Q - .07, -Q + .07, .54), mat('#a4644a', .95)); M.jar(Q - .07, -Q + .07, .62); 
    # gatehouse: two clay piers, a great timber frame, a lookout room of woven bamboo, thatch
    T = 1.12; y0, y1 = -Q - .02, -Q + .34; ym = (y0 + y1) / 2
    for s in (-1, 1):
        bricks(S, gx + s * (gw / 2 - .10), y0, gx + s * (gw / 2 - .10), y1, .02, 11, .18, .10, .20, ['#e2c48e', '#d8b87f', '#cba972']) if COLD else box(.20, y1 - y0, T, (gx + s * (gw / 2 - .10), ym, T / 2 + .02), pl()); box(.23, y1 - y0 + .03, .20, (gx + s * (gw / 2 - .10), ym, .11), red()); [rod((gx + s * (gw / 2 - .22), y, .0), (gx + s * (gw / 2 - .22), y, T), .045, wd(1), seg=9) for y in (y0 + .03, y1 - .03)]
    for y in (y0 + .02, y1 - .02): rod((gx - gw / 2 - .08, y, T + .03), (gx + gw / 2 + .08, y, T + .03), .055, wd(), seg=9); rod((gx - gw / 2 + .2, y, T - .12), (gx + gw / 2 - .2, y, T - .12), .035, wd(3), seg=8)
    for k in range(9): rod((gx - gw / 2 + k * gw / 8, y0 - .08, T + .10), (gx - gw / 2 + k * gw / 8, y1 + .08, T + .10), .036, wd(k), seg=7)
    box(gw - .06, y1 - y0 - .04, .34, (gx, ym, T + .30), mat('#3a2a20', 1)); M.weave(gw - .02, .20, (gx, y0 - .01, T + .13), 0, .06); M.weave(y1 - y0, .20, (gx + gw / 2 - .02, ym, T + .13), 90, .06)
    for a in (-1, 1): [rod((gx + a * (gw / 2 - .03), y, T + .1), (gx + a * (gw / 2 - .03), y, T + .50), .030, wd(1), seg=7) for y in (y0 + .01, y1 - .01)]
    H.vault((gx, ym, T + .48), 0, -gw / 2 - .14, gw / 2 + .16, .34, .32, 3, pots=0, detail=1)
    for s in (-1, 1): J = M.turned((gx + s * .25, y1, .03), (0, 0, 74 if s < 0 else 106)); M.planks(.25, .92, J, 3)
    # well with its wheel
    x, y = .34, .02; [S.lathe(x, y, .03 + k * .085, [(0, .25), (.075, .25)], br if k % 2 else T2.SAND, 18) for k in range(3)]; tube(ringpts(.22, .22, .30, n=20, cx=x, cy=y), .040, mat('#c9b48a', .9), closed=True); ball(.19, WATER(), None, (x, y, .27), (1, 1, .05), seg=14)
    for s in (-1, 1): rod((x + s * .27, y, 0), (x + s * .27, y, .86), .032, wd(1), seg=8)
    rod((x - .34, y, .84), (x + .34, y, .84), .030, wd(), seg=8); j = M.turned((x, y, .74), (0, 90, 0)); tube(ringpts(.085, .085, 0, n=14), .022, wd(2), j, closed=True); rod((x, y - .085, .74), (x, y - .085, .36), .009, M.rope(), seg=5); loft([(0, .045, .045), (.07, .06, .06), (.10, .035, .035)], mat('#c98a3a', .4, .6), None, (x, y - .085, .30), seg=12, sub=2)
    # a place for carts, goods, beds under the sky
    cart(.92, -.70, 100); [bale(a, b, z, r, c) for a, b, z, r, c in ((1.10, .32, .03, 6, '#e5d3a8'), (1.10, .06, .03, -8, '#b98a58'), (1.10, .20, .23, 82, '#d8bf90'), (-.28, .12, .03, 80, '#7f9aa8'), (-.02, .16, .03, 88, '#a9502b'))]
    M.jar(.10, -1.10, .80); M.jar(.34, -1.16, .66, '#8f4526'); cot(.28, -.62, .03, 14, .56, .32); cot(.62, Q - D_ / 2, G + .05, 0, .54, .30); cot(-Q + D_ / 2, -.62, G + .05, 90, .54, .30); M.basket(-.30, Q - D_ / 2, G + .04, .13, .13, '#c23a22'); M.basket(-.62, Q - D_ / 2 + .02, G + .04, .13, .13, '#e8c45a')
    for a, b in ((.62, -.95), (1.05, -.28), (.02, -.30)): M.wisps(((a, b),), 7, .10)
    S.done()


THINGS = {**{'smithy_a%d' % a: dict(fn=smithy(a), size=3, up=215, side=150, colours=92) for a in (2, 3, 4)}, **{'arogya_a%d' % a: dict(fn=arogya(a), size=3, up=190, side=150, colours=96) for a in (3, 4)},
          'sarai': dict(fn=sarai, size=3, up=170, side=140, colours=84), 'fence': dict(fn=lambda: fence1(3), size=1, up=90, side=40, flat=True),
          'fencegate_x': dict(fn=struck(fencegate(False), lambda k: fencegate_hurt(False, k)), steps=fencegate_rise, size=3, up=140, side=30, flat=True), 'fencegate_x_open': dict(fn=struck(fencegate(True), lambda k: fencegate_hurt(True, k)), size=3, up=140, side=30, flat=True),
          'fencegate_y': dict(fn=struck(W.mirrored(fencegate(False)), lambda k: W.mirrored(lambda: fencegate_hurt(False, k))()), steps=lambda k: W.mirrored(lambda: fencegate_rise(k))(), size=3, up=140, side=30, flat=True), 'fencegate_y_open': dict(fn=struck(W.mirrored(fencegate(True)), lambda k: W.mirrored(lambda: fencegate_hurt(True, k))()), size=3, up=140, side=30, flat=True)}
if __name__ == '__main__':
    if WHAT == 'fence' and not os.environ.get('FALL'): W.sheet(fence1, 66, 48)
    else:
        if WHAT.endswith('_a4'): import kit, age4_war as T5; kit.crisp = T5.tidy(kit.crisp)      # red stone in the shade must not pass for the player's colour
        run(THINGS)
