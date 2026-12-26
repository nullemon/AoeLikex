"""The boats when they are badly hurt (under half of their health): bachari_hurt, galbat_hurt, rivghurab_hurt. Lying and under way only; the Fishing Boat's own is in fisher.py.

    python3 tools/blender/boathurt.py <outdir> <boat>_hurt:<dir>[:test]
    COARSE=2 python3 tools/blender/boathurt.py <outdir> sheet:<boat>_hurt

Made from the whole boat: planks stove in on both sides, soot about the holes, splinters along the rail, she lies deeper and leans; the war boat has taken in water and two pairs of paddlers have left the
place where she was hit, the galbat has lost a pair of oars there; sails are torn and scorched. Nobody on board is hurt."""
import sys, os
if len(sys.argv) < 3: sys.exit(__doc__)
WANT = sys.argv[2].split(':'); sys.argv[1:] = [sys.argv[1], 'fisher:0']
import fisher as fi, boats as bo
from boats import *
whole = bo.cloth


def torn(par, f, nu, nv, tone='#cdbf9f', seams=6, edge='#8d7c5a', band=None, seed=0):
    """A sail that has been shot through: ragged holes with burnt rims, a strip gone from the loose edge, smoke stains."""
    o = whole(par, f, nu, nv, tone, seams, edge, band, seed)
    if nu < 30: return o
    g = random.Random(seed * 3 + 1); H_ = [(g.uniform(.30, .72), g.uniform(.22, .55), g.uniform(.055, .10)) for _ in range(4)] + [(.80, .74, .16), (.52, .82, .10)]; me = o.data; W_ = nu + 1
    def dist(u, v): a = min(math.hypot((u - x) * 1.1, v - y) / (r * (1 + .45 * pn.noise(Vector((u * 13, v * 13, seed + r * 40))))) for x, y, r in H_); return a
    D_ = [dist((i % W_) / nu, (i // W_) / nv) for i in range(len(me.vertices))]; keep = [p.vertices[:] for p in me.polygons if sum(D_[i] for i in p.vertices) / len(p.vertices) > 1]
    cols = np.empty(len(me.vertices) * 4, np.float32); me.color_attributes[0].data.foreach_get('color', cols); cols = cols.reshape(-1, 4)
    for i, q in enumerate(D_): k = max(0., 1 - (q - 1) / .55); s_ = max(0., pn.noise(Vector(((i % W_) / nu * 3, (i // W_) / nv * 3, seed + 5.)))) * .5; cols[i, :3] = cols[i, :3] * (1 - .88 * k ** 1.5) * (1 - s_)
    n = bpy.data.meshes.new('torn'); n.from_pydata([v.co[:] for v in me.vertices], [], keep); [n.materials.append(m) for m in me.materials]; n.polygons.foreach_set('use_smooth', [True] * len(keep)); c = n.color_attributes.new(me.color_attributes[0].name, 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', cols.ravel()); n.update(); o.data = n; return o


def hurt(base, holes, list_=4., deep=.06, n=6, keel=-.34, flat=0., e=(.58, .96), water=None, rows=None):
    """holes: (x along the boat, side, half width)."""
    class Hurt(base):
        ROWS = rows or getattr(base, 'ROWS', [])
        def build(s):
            base.build(s); J = s.hullj; g = random.Random(4)
            for k, (x, q, w) in enumerate(holes): fi.stove(J, s.L, s.beam, s.sheer, 2 * x / s.L, q, w, keel=keel, flat=flat, seed=k + 3, e0=e[0], e1=e[1])
            bpy.context.view_layer.update(); at = [Vector((x, q * s.beam(2 * x / s.L), s.sheer(2 * x / s.L) * .7)) for x, q, _ in holes]; inv = J.matrix_world.inverted()
            men = {o for c in s.crews for o in c.mine}
            for o in [o for o in J.children_recursive if o.type == 'MESH' and o not in men and o.data.color_attributes]:      # soot upward from every hole
                me = o.data; M = inv @ o.matrix_world; c = np.empty(len(me.vertices) * 4, np.float32); a = me.color_attributes[0].data; a.foreach_get('color', c); c = c.reshape(-1, 4); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); m = np.array(M); v = v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; k = np.zeros(len(v))
                if len(c) and (c[:, 0] > .5).all() and (c[:, 1] < .1).all(): continue
                for p in at: d = np.sqrt(((v[:, 0] - p.x) / .80) ** 2 + ((v[:, 1] - p.y) / .50) ** 2 + ((v[:, 2] - p.z - .10) / .55) ** 2); k = np.maximum(k, np.clip(1.35 - d, 0, 1))
                if k.max() > 0: r = np.array([.75 + .5 * pn.noise(Vector(p) * 7) for p in v.tolist()]); team = (c[:, 0] > 2.5 * c[:, 1]) & (c[:, 2] > 2.5 * c[:, 1]); c[:, :3] *= (1 - np.clip(1.05 * k * r, 0, .90) * ~team)[:, None]; a.foreach_set('color', c.ravel()); me.update()
            K = Kit()
            for x, q, w in holes:      # splinters along the rail above it
                for i in range(6): u = 2 * (x + g.uniform(-w, w)) / s.L; p = Vector((u * s.L / 2, q * s.beam(u), s.sheer(u))); K.tube([p, p + Vector((g.uniform(-.07, .07), q * g.uniform(-.03, .07), g.uniform(.08, .22)))], [.028, .004], C(g.choice(('#8a5e36', '#c39560', '#5a3a22'))), 4)
            K.make(TIMBER, J)
            if water: F = np.linspace(-.82, .82, 31); K = Kit(); K.rows([[Vector((u * s.L / 2, t * max(0, s.beam(u) - .055), water + .008 * math.sin(u * 31 + t * 5))) for u in F] for t in np.linspace(-1, 1, 7)], [[C('#4f7680') * (1.25 if (i * 3 + j * 5) % 7 == 0 else 1 - .1 * (i % 2)) for i in range(31)] for j in range(7)], closed=False); K.make(CLOTH, J)
        def rock(s, d, t, roll=1.2, pitch=.6, z=0., tip=0., heel=0.): return base.rock(s, d, t, roll, pitch, z - deep, tip + 1.0, heel - list_)
        if hasattr(base, 'oar'):
            def rowers(s, M, row, idle=0.):      # the splash where the oar really enters the water: she lies deeper and leans, so not at the blade
                n = len(s.loose); base.rowers(s, M, row, idle); new = s.loose[n:]; del s.loose[n:]; [bpy.data.objects.remove(o, do_unlink=True) for o in new]
                if row is None: return
                bpy.context.view_layer.update(); W_ = s.root.matrix_world.inverted(); g = random.Random(int(row * 9))
                for side in s.oars:
                    for o in side:
                        a, b = W_ @ (o.matrix_world @ Vector((-.5, 0, 0))), W_ @ (o.matrix_world @ Vector((1.9, 0, 0)))
                        if a.z > 0 > b.z: q = a.lerp(b, a.z / (a.z - b.z)); s.loose += blobs(s.root, [((q.x + g.uniform(-.10, .10), q.y + g.uniform(-.08, .08), .01), g.uniform(.03, .05), .4) for _ in range(5)])
    return Hurt


bo.cloth = torn
KINDS = dict(bachari_hurt=hurt(Bachari, ((.10, -1, .46), (.10, 1, .46), (-1.45, -1, .20), (-1.45, 1, .20)), 8., .09, e=(.50, 1.04), water=.23, rows=[1.62, 1.00, -.86, -1.48]),
             galbat_hurt=hurt(Galbat, ((.51, -1, .38), (.51, 1, .38), (-1.75, 1, .28), (-1.75, -1, .28)), 1.5, .05, water=.21, rows=[1.75, 1.13, -.11, -.73, -1.35]),
             rivghurab_hurt=hurt(Nawab, ((1.55, -1, .36), (1.55, 1, .36), (-.85, -1, .30), (-.85, 1, .30), (-2.7, -1, .24), (3.0, 1, .22)), 4., .08, keel=-.5, flat=.5, e=(.56, .90)))
for k_ in KINDS: b_ = k_[:-5]; px.SETS[k_] = [q for q in px.SETS[b_] if q[0] in ('idle', 'walk')]; LIGHT[k_] = {a: v for a, v in LIGHT.get(b_, {}).items() if a in ('idle', 'walk')}
if __name__ == '__main__':
    kind = WANT[1] if WANT[0] == 'sheet' else WANT[0]; px.MOUNTED = (*px.MOUNTED, kind); px.Mounted = KINDS[kind]; px.SIZE = .75; px.SW, px.SH, px.SAX, px.SAY = core.fit(*FRAME[kind[:-5]])
    if WANT[0] == 'sheet': light(kind, float(os.environ.get('COARSE', 1)), LIGHT.get(kind, {}))
    else:
        if len(WANT) > 2: os.environ.setdefault('FR', TEST[kind[:-5]].split(',')[0] + ',' + str(px.SETS[kind][0][1] + 2))
        px.render_dir(kind, int(WANT[1]))
    print('done', ':'.join(WANT))
    if os.path.exists(px.TMP): os.remove(px.TMP)
