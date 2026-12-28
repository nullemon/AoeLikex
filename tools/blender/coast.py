"""The shore of Kerala at Kandalur, about 988: what lies on the sand.

    python3 tools/blender/coast.py <outdir> <name>          writes <name>.png, .json and a preview <name>_view.png
    python3 tools/blender/coast.py <outdir> <name>_hurt     the two damaged states (tools/blender/hurt.py does it; manifest group "hurts")
    python3 tools/blender/coast.py <outdir> <name>_fall     burning down to the ruin (manifest group "falls")
    python3 tools/blender/kit.py <outdir> install           copies them into the game

beachedship   a warship of the Cheras drawn up on the sand, 2 by 2 tiles in the middle (bow and stern reach over them): the very hull of the sailing
              ship of that time (class Chola in boats.py: planks sewn with coir, both ends high, a stage at each end), on rollers, shored up with
              poles, the mast standing with its sail rolled on the yard, a ladder at the side, coir and planks for mending
fisherhut     a fisherman's hut, 2 by 2: posts, walls of plaited palm leaf, a steep roof of palm thatch that comes down low, a net drying on poles,
              fish drying on a rack, a paddle
fishingboat   a dugout drawn up on the sand, its net over the side (scenery; nobody harms it)

Known: nothing of the Chera ships at Kandalur is described; "Kandalur Salai kalam-arutta", the words of Rajaraja's inscriptions, are read by most as
the destroying of ships there (docs/boats.md). The hull is ours, after what is known of the coast: see class Chola. Huts and dugouts: as on that coast
until our days. No sign of any faith on anything.
"""
import sys, os, runpy
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
ASK = sys.argv[2]; PART = next((k for k in ('_hurt', '_fall') if ASK.endswith(k)), ''); sys.argv[2] = ASK[:len(ASK) - len(PART)] if PART else ASK
from kit import *
import houses as D
import boats as B
from mathutils import Matrix
import core as pa

K = .575      # the hull beside the sailing one: a tile of land is longer than a tile of water is drawn


class Beached(B.Chola):
    def __init__(s, par, mast=True):
        s.root = par; s.hullj = joint(par); s.loose = []; s.crews = []; s.lee, s.run = 1, 0.; s.fit(flag=False)
        if mast: s.sail(s.mastj, .95, 4.7, 1.25, .3, 0, True, 3)


HOLES = {0: (), 1: ((1.30, .58, .62, .24),), 2: ((1.25, .56, 1.0, .30), (-1.55, .60, .66, .26))}      # stove in on the side we see: along the hull, height, half length, half height


def stave(s, k):
    """Planks broken out of the near side, the wood round the holes burnt black; the ribs stay."""
    import bmesh
    from mathutils import noise as pn
    near = lambda p: min(((p.x - x) / rx) ** 2 + ((p.z - z) / rz) ** 2 for x, z, rx, rz in HOLES[k]) + .35 * pn.noise(Vector((p.x * 4, p.z * 6, 2.)))
    for o, cut in ((s.shell, True), (s.lining, True), (s.seams, True)):
        me = o.data; ca = me.color_attributes[0] if me.color_attributes else None
        if ca:      # soot first, while the points are all there
            n = len(ca.data); c = np.empty(n * 4, np.float32); ca.data.foreach_get('color', c); c = c.reshape(-1, 4); P = [me.vertices[i].co for i in range(len(me.vertices))] if n == len(me.vertices) else [me.vertices[l.vertex_index].co for l in me.loops]
            f = np.array([1. if p.y > 0 else min(1., max(.16, (near(p) - .7) / 2.2)) for p in P], np.float32) * (.80 if k == 2 else 1.); c[:, :3] *= f[:, None]; ca.data.foreach_set('color', c.ravel())
        bm = bmesh.new(); bm.from_mesh(me); gone = [f for f in bm.faces if (lambda p: p.y < -.02 and near(p) < 1.)(f.calc_center_median())]; bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(me); bm.free()
    g = random.Random(k); pale = mat('#8a6a44', .85, noise=.3, scale=14); black = mat('#1c1512', 1)
    for x, z, rx, rz in HOLES[k]:      # splintered ends that still hang at the edge of the hole
        for i in range(7): u = x + rx * g.uniform(-1, 1); b = s.beam(2 * u / s.L); e = g.uniform(.5, 1.); B.plank(s.hullj, (u, -b * .93, z + rz * e), (u + g.uniform(-.12, .12), -b * .93 - g.uniform(.02, .10), z + rz * e - g.uniform(.12, .30)), .07, .03, '#3a2a1e' if i % 2 else '#7a5636', i)


def beachedship(k=0):
    wood = mat('#6b4a2e', .8, noise=.3, scale=12); pale = mat('#a98a5c', .85, noise=.3, scale=14); g = joint(); g.rotation_euler = (0, 0, R(38)); g.scale = (K,) * 3; g.location = (0, 0, K * .60); s = Beached(g, k < 2); X = s.L / 2; k and stave(s, k); bpy.context.view_layer.update(); M = g.matrix_world
    W = lambda x, y, z: M @ Vector((x, y, z))
    for x in (-2.6, -.9, .9, 2.6): rod(W(x, -.62, -.52), W(x, .62, -.52), .050, pale, seg=10)      # rollers under the keel
    for q in (1, -1):      # shores
        for x in (-2.4, -.8, .8, 2.4) if k < 2 else ((-2.4, .8) if q < 0 else (-.8, 2.4)): b = s.beam(2 * x / s.L); rod(W(x + .1, q * (b + 1.05), -.60), W(x, q * (b * .96), .30), .034, wood, r2=.028, seg=8); box(.16, .16, .03, tuple(W(x + .1, q * (b + 1.05), -.60) + Vector((0, 0, .012))), pale)
    a = W(.3, -(s.beam(.08) + .75), -.60); Q_ladder(a, W(.3, -(s.beam(.08) + .02), s.sheer(.08) + .02))
    # what the shipwrights left: planks, a coil of coir, a pot of fish oil, chips
    for j_, (x, y, an) in enumerate(((1.15, -1.25, 20), (1.22, -1.10, 26), (1.05, -1.38, 16))): box(.95, .11, .028, (x, y, .02 + .03 * j_), pale, None, (0, 0, an), .004)
    hemp = mat('#c4ae78', .95); [tube([(-.55 + (.13 - .004 * i) * math.cos(a_), -1.30 + (.13 - .004 * i) * math.sin(a_), .02 + .022 * i) for a_ in np.linspace(0, math.tau, 18)], .017, hemp, closed=True, seg=5) for i in range(4)]
    D.pot(-.90, -1.12, .9, '#8a452a'); D.pot(-1.12, -1.28, .7, '#6e3a26')
    for i in range(16): a_ = rnd.uniform(0, math.tau); r_ = rnd.uniform(.3, 1.3); box(rnd.uniform(.04, .09), .02, .008, (.4 + r_ * math.cos(a_), -1.0 + .35 * r_ * math.sin(a_), .008), pale, None, (0, 0, rnd.uniform(0, 180)))
    D.flag(1.25, .95, 1.5, .52, .34)
    if k:      # what was broken out lies on the sand
        for i in range(5 * k): x, z, rx, rz = HOLES[k][i % len(HOLES[k])]; p = W(x + rnd.uniform(-rx, rx), -(s.beam(2 * x / s.L) + rnd.uniform(.3, 1.1)), -.6); box(rnd.uniform(.25, .55), .07, .02, (p.x, p.y, .012 + .01 * (i % 3)), mat('#3a2a1e' if i % 3 == 0 else '#8a6a44', .9, noise=.3, scale=14), None, (0, 0, rnd.uniform(0, 180)))
    if k == 2:      # the mast is down: a stump stands, the rest lies across the hull with the yard and the burnt sail
        wood = mat('#4a3424', .85, noise=.3, scale=12); rod(W(.95, 0, .3), W(1.0, .05, 1.7), .085 * K, wood, seg=10); rod(W(1.0, -.9, 1.25), W(-2.3, 1.7, .95), .070 * K, wood, r2=.045 * K, seg=10); rod(W(-1.9, .6, 1.02), W(-2.5, 2.6, .2), .040 * K, wood, seg=8)
        tube([W(-2.0 - .05 * i, .9 + .16 * i, .98 - .07 * i + .03 * math.sin(i * 2.2)) for i in range(10)], [.06 * K * (1 + .5 * math.sin(i * 1.7) ** 2) + .03 for i in range(10)], mat('#5a4c36', .95, noise=.4, scale=20), seg=8)


def Q_ladder(a, b, w=.17):
    bam = mat('#b9924e', .6, noise=.2, scale=6); a, b = Vector(a), Vector(b); s = Vector((b.y - a.y, a.x - b.x, 0)).normalized() * w / 2; n = max(3, int((b - a).length / .17))
    for q in (-1, 1): rod(a + s * q, b + s * q + (b - a).normalized() * .12, .022, bam, seg=8)
    for i in range(1, n + 1): p = a.lerp(b, (i - .3) / n); rod(p - s * 1.3, p + s * 1.3, .016, bam, seg=6)


def net(pts, sag, n=26, m=9, col='#6a5a3c'):
    """A fishing net hung over a line of points: knotted cord, floats of wood along the top."""
    c = mat(col, .95); P = [Vector(p) for p in pts]; L = lambda t: (lambda k, f: P[k].lerp(P[min(len(P) - 1, k + 1)], f))(min(len(P) - 2, int(t * (len(P) - 1))), t * (len(P) - 1) - min(len(P) - 2, int(t * (len(P) - 1))))
    f = lambda t, v: L(t) - Vector((0, 0, sag * v + .04 * math.sin(math.pi * (t * (len(P) - 1) % 1)) * (1 - v))) + Vector((.012 * math.sin(t * 40 + v * 9), .012 * math.cos(t * 31), 0)) * v
    for i in range(n + 1): tube([f(i / n, j / m) for j in range(m + 1)], .0055, c, seg=4)
    for j in range(1, m + 1): tube([f(i / n, j / m) for i in range(n + 1)], .0055, c, seg=4)
    for i in range(0, n + 1, 3): ball(.020, mat('#b99a66', .8), None, tuple(f(i / n, 0)), seg=6)


def fisherhut():
    wood, dark = D.woods(); bam = mat('#b9924e', .6, noise=.2, scale=6); leaf = [mat(c, .95, noise=.25, scale=20) for c in ('#9c8a5a', '#8a7648', '#a8966a', '#7c6a40')]
    x0, x1, y0, y1, zt, ridge = -.78, .50, -.36, .70, 1.12, 1.84; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box(x1 - x0 - .04, y1 - y0 - .04, zt, (cx, cy, zt / 2), mat('#2a1d12', 1))      # the dark inside
    for x in (x0, cx, x1):
        for y in (y0, y1): rod((x, y, 0), (x, y, zt + .05), .040, wood, r2=.034)
    for y in (y0, y1): rod((x0 - .1, y, zt), (x1 + .1, y, zt), .030, wood)
    for x in (x0, x1): rod((x, cy, 0), (x, cy, ridge), .040, wood, r2=.030)
    rod((x0 - .22, cy, ridge), (x1 + .22, cy, ridge), .034, wood)
    # walls: mats of plaited palm leaf tied to the posts, a door in the long side that looks to the sea
    def mat_wall(a, b, gap=None):
        a, b = Vector(a), Vector(b); L = (b - a).length; d = (b - a) / L; n = max(2, round(L / .075)); o = Vector((d.y, -d.x, 0))
        for i in range(n):
            u0, u1 = L * i / n, L * (i + 1) / n
            if gap and gap[0] < (u0 + u1) / 2 < gap[1]: continue
            for j in range(13): z = .03 + j * .086; p = a + d * (u0 + u1) / 2 + o * (.012 if (i + j) % 2 else .0) + Vector((0, 0, z + .043)); box(u1 - u0 + .004, .014, .090, tuple(p), leaf[(i * 3 + j * 5 + (i + j) % 2) % 4], None, (0, 0, math.degrees(math.atan2(d.y, d.x))))
        for z in (.30, .66): (gap is None) and rod(a + Vector((0, 0, z)) + o * .02, b + Vector((0, 0, z)) + o * .02, .012, bam, seg=5)
    mat_wall((x0, y0, 0), (x1, y0, 0), (.38, .80)); mat_wall((x1, y0, 0), (x1, y1, 0)); mat_wall((x1, y1, 0), (x0, y1, 0)); mat_wall((x0, y1, 0), (x0, y0, 0))
    for x in (x0 + .38, x0 + .80): rod((x, y0 - .01, 0), (x, y0 - .01, zt), .030, wood)
    # the roof: palm thatch, steep, down to the height of a man's breast, grey from sun and salt
    ex, ey, ez = .26, .30, 1.00
    def slope(q, t, sgn): return Vector((x0 - ex + (x1 - x0 + 2 * ex) * (t if sgn < 0 else 1 - t), cy + sgn * (y1 - cy + ey) * (1 - q), ez + (ridge + .06 - ez) * q ** .92))
    D.thatch(lambda q, t: slope(q, t, -1), 5, .11, seed=3, grey=.85, patches=[(.45, .30, .12, .10)]); D.thatch(lambda q, t: slope(q, t, 1), 4, seed=9, grey=.9, rows=5)
    for x in np.linspace(x0 - ex + .08, x1 + ex - .08, 9): rod((x, cy - .16, ridge + .07), (x, cy + .16, ridge + .07), .016, bam, seg=5)
    rod((x0 - ex, cy, ridge + .12), (x1 + ex, cy, ridge + .12), .026, bam)
    # the net on its poles, fish on a rack, a paddle, a basket, a pot
    for x in (-1.05, -.15): rod((x, -1.10, 0), (x, -1.10, 1.15), .026, bam, r2=.020)
    rod((-1.12, -1.10, 1.10), (-.08, -1.10, 1.10), .018, bam); net([(-1.08, -1.10, 1.10), (-.60, -1.10, 1.10), (-.12, -1.10, 1.10)], .84, 22, 9)
    for x in (.42, 1.02): [rod((x, y, 0), (x, y, .62), .020, bam, seg=6) for y in (-1.15, -.88)]; rod((x, -1.20, .60), (x, -.83, .60), .014, bam, seg=5)
    for y in (-1.15, -1.02, -.88): rod((.36, y, .61), (1.08, y, .61), .010, bam, seg=5)
    fish = [mat(c, .5, .2) for c in ('#b9b4a4', '#9a9a90', '#c9c2ac')]
    for i in range(7):
        for k, y in enumerate((-1.15, -1.02, -.88)): ball(.030, fish[(i + k) % 3], None, (.42 + .095 * i + .03 * k, y, .56), (1.9, .5, .9), (0, rnd.uniform(60, 90), 0), seg=8)
    g = joint(None, (x1 + .05, y0 + .30, 0)); g.rotation_euler = (R(-8), R(-78), R(90)); rod((0, 0, 0), (1.25, 0, 0), .020, wood, g); box(.30, .13, .018, (1.38, 0, 0), wood, g)
    D.basket(.02, -.66, .15, .17, '#b9b4a4'); D.pot(.30, -.56, .8); D.flag(1.02, .30, 1.5, .46, .30)


def fishingboat():
    """A dugout of one tree, drawn up on the sand and leaning a little; the net thrown over the side, a paddle, a stone for an anchor."""
    g = joint(); g.rotation_euler = (R(9), 0, R(28)); g.location = (0, 0, .15); L = 2.7; beam = lambda u: .21 * max(0., 1 - abs(u) ** 3.2) ** .6 + .035; sheer = lambda u: .20 + .10 * abs(u) ** 2.6
    B.hull(g, L, beam, sheer, keel=-.12, n=3, seed=71, floor=-.02, tone=.80, full=2.6, flat=.3, thick=.05)
    for x in (-.8, .1, .9): B.plank(g, (x, -beam(2 * x / L) + .02, .15), (x, beam(2 * x / L) - .02, .15), .10, .03, '#7a5636', int(x * 9 + 20))
    bpy.context.view_layer.update(); M = g.matrix_world; W = lambda x, y, z: tuple(M @ Vector((x, y, z)))
    net([W(-.9, -.20, .26), W(-.2, -.30, .22), W(.5, -.22, .25)], .42, 20, 6); net([W(-.7, .0, .20), W(.3, .05, .20)], .0, 12, 3)
    p = joint(g, (.2, .08, .19)); p.rotation_euler = (0, R(-3), R(6)); rod((0, 0, 0), (1.05, 0, 0), .016, mat('#8d6440', .8), p); box(.26, .11, .016, (1.17, 0, 0), mat('#8d6440', .8), p)
    ball(.085, mat('#6f6a60', .95, noise=.3, scale=9, bump=.6), None, (1.25, -.62, .04), (1.2, 1, .7), seg=12); tube([(1.25, -.62, .10), (1.05, -.45, .02), (.9, -.30, .03), W(1.2, -.1, .1)], .010, mat('#c4ae78', .95), seg=5)
    for x in (-1.0, .9): rod(W(x, -.5, -.16), W(x, .5, -.14), .035, mat('#a98a5c', .85, noise=.3, scale=14), seg=8)


THINGS = {'beachedship': dict(fn=beachedship, size=2, up=250, side=260, colours=80), 'fisherhut': dict(fn=fisherhut, size=2, up=170, side=130), 'fishingboat': dict(fn=fishingboat, size=1, up=70, side=150, group='decor')}
if __name__ == '__main__':
    pa.INK = .5
    if ASK == 'beachedship_hurt':      # a hull is no house: its own two states, packed as hurt.py packs
        import rise as Q
        Q.THINGS.update(THINGS); import hurt as HU
        from stages import trim
        t = THINGS['beachedship']; n = t['size']; W_ = int(n * 64 + t['side']); W_ += W_ % 2; up, down = t['up'], n * 16 + 40; H0 = int(up + down); H0 += H0 % 2; frame = fit(W_, H0, W_ // 2 - 14, int(up)); fr, fl = [], []
        for k in (1, 2):
            g = HU.setup(*frame); bpy.context.scene.cycles.samples = int(os.environ.get('SAMPLES', 24)); pa.rnd.seed(4); beachedship(k); bpy.context.view_layer.update(); trim(g); rgb, cov, sh = render_layers(g, *frame[:2]); rgb, s_ = crisp(rgb, cov); fr.append((unpink(np.clip(rgb, 0, 255)), s_, sh))
            M_ = Matrix.Rotation(R(38), 4, 'Z'); pts = [M_ @ Vector((x * K, -.45 * K, (z + .75) * K)) for x, z, *_ in HOLES[k]]; fl.append([[round(float(np.array(p) @ HU.RIGHT) * 45.2548), round(-float(np.array(p) @ HU.UP) * 45.2548)] for p in pts])
        u = HU.usual('beachedship'); HU.pack('beachedship', fr, frame, whole=[u and u[0]] * 2, more={'fires': fl})
    elif PART:
        import rise as Q
        Q.THINGS.update(THINGS); sys.argv[2] = ASK if PART == '_fall' else ASK[:-5]; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hurt.py'), run_name='__main__')
    else: run(THINGS)
