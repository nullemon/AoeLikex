"""The Boat Yard (dock.py) while it is built, hurt, falling and burnt out: rise.py, hurt.py and ruin.py with what a yard on the water needs.

    python3 tools/blender/dockstate.py <outdir> rise:<name>     <name>_rise.png, .json
    python3 tools/blender/dockstate.py <outdir> hurt:<name>     battered and broken (needs the finished picture in the game's sprites, to store only what differs)
    python3 tools/blender/dockstate.py <outdir> fall:<name>     the fall and the burnt ruin
    python3 tools/blender/dockstate.py <outdir> wet:<name>      as soak.py (needs the finished picture, too)
<name>: dock, dock_a2, dock_a3, dock_a4, each also with _l, _u, _r (which side the water lies on). Try-outs: STAGE=3 or STATE=2, SAMPLES=4.

A yard is always built and broken as the plain dock, water to the lower right; the whole site is turned just before it is drawn. Only half of the plot is land: earth, cords and heaps stay there,
in the water stand the first posts. What falls into the water is gone, wood excepted: some of it floats."""
import sys, os
if len(sys.argv) < 3: sys.exit(__doc__)
JOB, NAME = sys.argv[2].split(':'); SIDE = NAME[-1] if NAME[-2:] in ('_l', '_u', '_r') else ''; BASE = NAME[:-2] if SIDE else NAME
AGE = int(BASE[-1]) if '_a' in BASE else 1; sys.argv[2] = BASE + ('_fall' if JOB == 'fall' else ''); sys.argv[3:] = []
import numpy as np
from kit import *
import core as pa, dock as DK
DK.BACK = SIDE in ('u', 'r')
from mathutils import Matrix
TURN = {'': np.eye(3), '_l': np.array([[0, -1, 0], [-1, 0, 0], [0, 0, 1.]]), '_u': np.diag([-1., 1, 1]), '_r': np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])}['_' + SIDE if SIDE else '']
SHED = {1: (-1.90, -.10, .62, 1.90), 2: (-1.86, -.18, .66, 1.82), 3: (-1.88, -.16, .74, 1.82), 4: (-1.94, -.64, .70, 1.82)}[AGE]      # the roofed part, plain dock
LAND = {1: .10, 2: .06, 3: .06, 4: .06}[AGE]      # so far to the right the bank goes
PIER = {1: (.05, 1.95, .95, 1.75), 2: (.0, 1.52, 1.10, 1.94), 3: (.0, 1.75, 1.05, 1.80), 4: (.0, 1.64, 1.14, 1.96)}[AGE]
FOOT = (-.1, 1.05, DK.SLIP - .60, DK.SLIP + .60)      # the foot of the slip


def turned(b):
    """A box (x0, x1, y0, y1, ...) of the plain dock where it lies when the site is turned."""
    c = np.array([(x, y, 0) for x in b[:2] for y in b[2:4]]) @ TURN.T; return (c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), *b[4:])


def swing(M=None):
    """Turns everything that stands on the plot."""
    M = Matrix([[*r, 0] for r in (TURN if M is None else M)] + [[0, 0, 0, 1]]); bpy.context.view_layer.update(); obs = [o for o in bpy.data.objects if o.type == 'MESH' and not o.is_shadow_catcher]; W = [o.matrix_world.copy() for o in obs]
    for o, w in zip(obs, W): o.parent = None; o.matrix_parent_inverse = Matrix(); o.matrix_world = M @ w
    bpy.context.view_layer.update()


def rise():
    import rise as Q
    Q.THINGS.update(DK.THINGS); Q.LATE |= set('coil net chips adze lantern heap banner bale rolls'.split()) | {'hanging'}; Q.FLOOR |= {'bed', 'slip', 'pave'}; HULL = {'hullframe'}; LAY = {1: 'landing', 3: 'landing'}.get(AGE, '')
    def keep(k, p, s, lo, hi, cl):
        w = [set(t.split()) for t in p['tag']]; hull = np.array([bool(q & HULL) for q in w]); e = hi - lo; mid = (lo + hi) / 2; X = (mid[:, 0] + 2) / 4
        if hull.any():      # the keel and its posts are laid when the walls begin, the ribs stand while the roof is made; the planks come last
            long = e[:, 0] > .30; keel = (e[:, 0] > 2.2) & (e[:, 1] < .14) & (hi[:, 2] < .62) | (e[:, 1] < .12) & (e[:, 0] < .60) & (e[:, 2] > .40); rib = ~long & (e[:, 1] > .15) & (e[:, 2] > .25)
            s = np.where(hull, (keel if k > 2 else False) | (rib if k > 3 else False), s)
        for name, first in (('dugout', 3), ('crane', 3), ('planks_pile', 3), ('trestle', 3), ('landing', 4)):
            m = np.array([name in q for q in w])
            if name == 'landing' and m.any(): s = np.where(m, (k > 3) | (k > 1) & (e[:, 2] > 2.2 * np.maximum(e[:, 0], e[:, 1])) | (k > 2) & (mid[:, 0] < .8), s)      # first the posts, then the boards from the bank outward
            elif m.any(): s = np.where(m, k >= first, s)
        moor = np.array(['moor' in q for q in w]); s = np.where(moor, lo[:, 2] < .1, s)      # the posts in the water are driven first
        if k == 2: s &= ~np.array([bool(q & {'brick_wall'}) and h > .6 for q, h in zip(w, e[:, 2])])
        if AGE == 4: fine = np.array([bool(q & {'jali', 'arch', 'chhatri', 'bangla'}) for q in w]); s = np.where(fine & (k < 4), False, s)
        return s
    def put(k, c):
        x0, y0 = -1.45, -1.30; Q.flagpole(-1.98, 1.98 if SIDE in 'ur' and SIDE else -1.98, 1.95)      # never before the slip
        big = {1: lambda: (Q.poles_heap(-1.35, -1.20, 1.2, 5, 3, 0), Q.straw_heap(-.55, -1.55, 5, 10), Q.mortar(-.45, -.70, 1.)), 2: lambda: (Q.bricks_heap(-1.45, -1.15, 4, 3, 4, Q.FIREDB), Q.bricks_heap(-.60, -1.50, 3, 3, 3, Q.FIREDB, rot=8), Q.mortar(-.50, -.80, 1.05, '#d8ccb2', '#b8a98c'))}.get(AGE, lambda: (Q.block_heap(-1.40, -1.20, 3, 2, 3), Q.block_heap(-.55, -1.55, 2, 2, 2), Q.tripod(-.55, -.55, 1.1, .34)))
        z = {1: .02, 2: .22, 3: .26, 4: .30}[AGE]
        if k == 1: big(); [Q.rod((x, y, 0), (x + .02, y, .44), .045, Q.mat('#5e4128', .85, noise=.3, scale=14), seg=9) for x, y in ((.55, PIER[2] + .10), (.55, PIER[3] - .10), (1.25, PIER[2] + .10))]; return
        before = set(bpy.data.objects)
        if AGE == 1: k == 2 and Q.poles_heap(-1.30, -1.25, 1.1, 5, 2, 0); k == 3 and (Q.mortar(-.45, -1.45, .95), Q.poles_heap(-1.30, -1.20, .9, 4, 1, 0)); k == 4 and Q.straw_heap(-.9, -1.35, 5, 6)
        elif AGE == 2: Q.bricks_heap(-1.35, -1.25, max(1, 5 - k), 2, 5 - k, Q.FIREDB); k < 4 and Q.mortar(-.55, -1.45, .9, '#d8ccb2', '#b8a98c'); k == 4 and Q.tile_heap(-.70, -1.35, 3)
        else: Q.block_heap(-1.35, -1.30, max(1, 5 - k), 1 + (k == 2), 4 - k // 2, *(([Q.STONEB] if False else []))); Q.basket(-.55, -1.45, .02, None)
        bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - before:
            if o.type == 'MESH' and o.parent is None: o.location.z += z      # on the new quay
    def soil(h, X0, X1, Y0, Y1, dug=True):
        g = pa.rnd; P = [(-1.97, -1.97)] + [(-1.97 + (LAND + 1.97) * i / 9 + g.uniform(-.04, .04), -1.95 + g.uniform(-.03, .04)) for i in range(1, 9)] + [(LAND + .10 * math.sin(i * 1.3) - .06 + g.uniform(-.03, .03), -1.95 + 3.9 * i / 18) for i in range(19)] + [(-1.97 + (LAND + 1.97) * i / 9, 1.95 + g.uniform(-.04, .03)) for i in range(8, 0, -1)] + [(-1.97, 1.97)] + [(-1.95 + g.uniform(-.03, .04), 1.95 - 3.9 * i / 16) for i in range(1, 16)]
        mesh([(-1., 0, .012)] + [(x, y, .004) for x, y in P], [(0, 1 + i, 1 + (i + 1) % len(P)) for i in range(len(P))], mat('#98764c', 1, noise=.24, scale=5))
        if dug: box(X1 - X0 + .16, Y1 - Y0 + .16, .012, ((X0 + X1) / 2, (Y0 + Y1) / 2, .014), mat('#4d3019', 1, noise=.3, scale=9)); box(X1 - X0 - .12, Y1 - Y0 - .12, .016, ((X0 + X1) / 2, (Y0 + Y1) / 2, .016), mat('#a98a62', 1, noise=.2, scale=5)); [box(1.9, .12, .03, (-.95, DK.SLIP + e, .02), mat('#6e4a2c', .9, noise=.3, scale=10)) for e in (-.45, .45)]
    def pegs(h, inner=None):
        C4 = [(-1.90, -1.90), (LAND - .16, -1.90), (LAND - .16, 1.90), (-1.90, 1.90)]
        for i, (x, y) in enumerate(C4): Q.rod((x, y, 0), (x, y, .24), .028, Q.cutw(), seg=8); a, b = Vector((x, y, .18)), Vector((*C4[(i + 1) % 4], .18)); Q.tube([a.lerp(b, t / 8) - Vector((0, 0, .035 * math.sin(math.pi * t / 8))) for t in range(9)], .013, Q.cord(), seg=5)
    Q.soil, Q.pegs = soil, pegs; scaf = Q.scaffold
    def scaffold(X0, X1, Y0, Y1, top, sides='SE', **k):      # the side towards -X, for the two directions in which that one is seen
        for sd in sides:
            if sd != 'W': scaf(X0, X1, Y0, Y1, top, sd, climb=sd == sides[-1], **{q: v for q, v in k.items() if q != 'climb'}); continue
            old = set(bpy.data.objects); scaf(-X1, -X0, Y0, Y1, top, 'E', **{q: v for q, v in k.items() if q != 'climb'}); bpy.context.view_layer.update()
            for o in set(bpy.data.objects) - old: w = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Diagonal((-1, 1, 1, 1)) @ w
    Q.scaffold = scaffold; Q.SPEC[BASE] = dict(room=SHED, sides='W' if SIDE in 'ur' and SIDE else 'S', keep=keep, put=put, late=())
    Q.L3['dock_a3'] = (.52, .92, 1.36, 0)
    draw, pack = Q.render_layers, Q.pack_sheet
    def layers(g, w, h): SIDE and swing(); return draw(g, w, h)
    def packed(*a, **k): Q.WHAT = NAME; pack(*a, **k)
    Q.render_layers, Q.pack_sheet = layers, packed; Q.THINGS[BASE] = {**DK.THINGS[NAME], 'fn': DK.THINGS[BASE]['fn']}; Q.run_rise()


KEEP = {     # what stays of a burnt yard: the quays, the slip, feet of walls and posts, the posts in the water
    1: [(-2, .3, -2, 2, .16), (-1.95, -.05, .55, 1.95, .44), (.9, 2., -.95, 2., .60), (-.3, .3, -2., -1.6, .6), (.0, 1.1, .9, 1.8, .22)],
    2: [(-2, .1, .40, 2, .29), (-2, .1, -2, -.6, .29), (0, 1.55, 1.05, 1.98, .29), (-2, 1.2, -.75, .5, .20), (-1.90, -.10, 1.5, 1.95, .62), (-1.95, -1.65, .6, 1.95, .50), (1., 1.4, -1.2, 1.4, .60), (-.3, .1, -2, -1.7, .6)],
    3: [(-2, .1, .40, 2, .42), (-2, .1, -2, -.6, .28), (-2, 1.3, -.75, .5, .24), (-.5, .1, -2, -.7, .28), (-1.95, -.10, 1.5, 1.95, .75), (-1.95, -1.6, .6, 1.95, .62), (.9, 1.9, -1.4, 1.9, .30), (.9, 1.5, -1.3, -.6, .6)],
    4: [(-2, .1, .40, 2, .44), (-2, .1, -2, -.7, .32), (-2, 1.3, -.75, .5, .26), (0, 1.66, 1.1, 1.98, .32), (-.70, .05, 1.0, 1.95, .92), (-1.95, -.62, 1.5, 1.95, .76), (-1.95, -1.6, .6, 1.95, .62), (1., 1.6, -1.3, 1.4, .62)]}[AGE]


def harm():
    import hurt as H, ruin
    H.WHAT = ruin.WHAT = NAME; H.THINGS.update(DK.THINGS); H.SPEC[NAME] = dict(box=turned(SHED)); ruin.KEEP[NAME] = [turned((b[0] - .06, b[1] + .06, b[2] - .06, b[3] + .06, b[4] + .02)) for b in KEEP]; H.Q.LATE |= {'coil', 'net', 'lantern', 'banner', 'bale', 'rolls'}; H.WOOD = AGE == 1
    back = TURN.T; usual = ruin.Ruin.pose
    def pose(self, t):
        usual(self, t); r = np.random.default_rng(4)
        for o, v, lab, cnt, c, lo, hi, q, jit in self.parts:
            k = len(c); w = np.empty(len(v) * 3, np.float32); o.data.vertices.foreach_get('co', w); w = w.reshape(-1, 3); m = np.stack([np.bincount(lab, w[:, i], k) for i in range(3)], 1) / cnt; b = m @ back.T; x, y = b[:, 0], b[:, 1]
            quay = lambda a, e=.0: (x > a[0] - e) & (x < a[1] + e) & (y > a[2] - e) & (y < a[3] + e)
            dry = (x < LAND + .02) | quay(FOOT) | quay(PIER) & (AGE in (2, 4)); ext = np.sort(hi - lo, 1); wood = (ext[:, 2] > .30) & (ext[:, 1] < .5 * ext[:, 2]); stays = np.zeros(k, bool)
            for x0, x1, y0, y1, z in ruin.KEEP[NAME]: stays |= (lo[:, 0] > x0) & (hi[:, 0] < x1) & (lo[:, 1] > y0) & (hi[:, 1] < y1) & (hi[:, 2] < z)
            sunk = ~dry & ~stays & (m[:, 2] < .30) & (t > .4) & ~(wood & (q[:, 5] < .30)); w[sunk[lab]] = (0, 0, -.5); o.data.vertices.foreach_set('co', w.ravel()); o.data.update()
        bpy.context.view_layer.update()
    ruin.Ruin.pose = pose; H.run_hurt()


def wet():
    import soak
    soak.WHAT = NAME; make = soak.make; imp = soak.importlib.import_module
    class I:      # the list of modules in soak.py ends with vidya and mill: the yard comes before them
        import_module = staticmethod(lambda n: DK if n == 'hallcourt' else imp(n))
    soak.importlib = I; soak.AGE = AGE; make()


if __name__ == '__main__': {'rise': rise, 'hurt': harm, 'fall': harm, 'wet': wet}[JOB]()
