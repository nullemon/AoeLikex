"""A boat that is lost breaks: she leans, the hull cracks amidships, bow and stern rise and slide under, the mast falls to the lee side. And the rings a great ball leaves on the water.

    python3 tools/blender/boatlost.py <outdir> <boat>_lost:<dir>[:<picture>]          under sail; one direction (0-7), six pictures or one of them (0-5)
    python3 tools/blender/boatlost.py <outdir> <boat>_lost_furled:<dir>[:<picture>]   the same with her sails furled, as she lies at rest (only boats that have sails)
    python3 tools/blender/boatlost.py <outdir> join:<kind>                pictures made one by one (<kind>_<dir>_<picture>.npz) into one file for each direction
    COARSE=2 python3 tools/blender/boatlost.py <outdir> sheet:<kind>      all eight directions into the game's sheet
        boats: bachari, kosa, galbat, ghurab, rivghurab, englishship, dutchship, cholaship, fisher (she does not break: she fills, tips over and goes down)
        All eight directions are made: three used to be the others in a mirror, and their light came from the wrong side.
    python3 tools/blender/boatlost.py <outdir> rings:0      rings on the water; then fx:rings (the column of water: moments/fire3.py)

The hulls, masts and sails are those of boats.py. From the third picture on nobody is on board: they have jumped and swim (js/boatview.js). Nobody drowns.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB_ = sys.argv[2].split(':')
import core
sys.argv[2] = 'fisher:0'; core.SS = 2; import boats as bo, fisher as fi      # the sheet is packed at half sharpness: two samples a side are enough
from boats import *
import bmesh
HEEL_ = (4, 9, 13, 15, 17, 19, 21, 22); FOLD = (0, 0, 5, 13, 22, 31, 38, 42); DOWN = (0, .05, .14, .28, .46, .66, .86, 1.08); FALL = (0, 2, 8, 20, 38, 58, 72, 80)


def broken(base, crack, deep, furled=False, head=.70):
    """crack: where she breaks, along the hull; deep: how far she goes down; head: the foot of the mast that carries the long pennant."""
    class Lost(base):
        def build(s): s.gone_ = []; super().build()
        def tidy(s):
            for o in s.gone_: o.hide_render = False
            s.gone_ = []; super().tidy()
        def rock(s, d, *a, **k):
            q = s.i_; s.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); lee = getattr(s, 'lee', 1)
            s.hullj.matrix_basis = Matrix.Translation((0, 0, -deep * DOWN[q])) @ Matrix.Rotation(R(-lee * HEEL_[q]), 4, 'X') @ Matrix.Rotation(R(1.5 * q * .5), 4, 'Y'); bpy.context.view_layer.update(); return s.hullj.matrix_world
        def marked(s, make, J, x, at, *a, **k):      # a mast, its yards and sails remember where the mast stands; at: which argument says whether they are furled
            had = set(bpy.data.objects); a = list(a); a[at] = furled; r = make(J, x, *a, **k)
            for o in bpy.data.objects:
                if o not in had: o['mast'] = x
            return r
        def lateen(s, J, x, *a, **k): return s.marked(super().lateen, J, x, 2, *a, **k)
        def square(s, J, x, *a, **k): return s.marked(super().square, J, x, 4, *a, **k)
        def sail(s, J, x, *a, **k): return s.marked(super().sail, J, x, 4, *a, **k)
        def pose(s, anim, i, n, d):
            i += 2; bpy.context.scene.cycles.samples = 8; s.i_ = i; super().pose('die', i, 8, d)
            if FOLD[i]: s.split(i)
        def split(s, i):
            bpy.context.view_layer.update(); H = s.hullj.matrix_world.copy(); Hi = H.inverted(); lee = getattr(s, 'lee', 1); a = R(FOLD[i] / 2)
            pivot = Vector((crack, 0, -.10)); half = {q: Matrix.Translation(pivot + Vector((q * .02 * i, 0, 0))) @ Matrix.Rotation(-q * a * (1.15 if q > 0 else .9), 4, 'Y') @ Matrix.Rotation(R(-lee * q * 1.2 * i), 4, 'X') @ Matrix.Translation(-pivot) for q in (1, -1)}
            for o in list(bpy.data.objects):
                if o.type != 'MESH' or o.hide_render or o.get('earth') or s.hullj not in up(o) or not len(o.data.vertices): continue
                T = Hi @ o.matrix_world; v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); t = np.array(T); x = (v.reshape(-1, 3) @ t[:3, :3].T + t[:3, 3])[:, 0]
                m = o.get('mast')
                if m is None and getattr(s, 'mastj', None) in up(o): o.hide_render = True; s.gone_.append(o); continue      # the ropes part as soon as the mast goes
                if m is None and hasattr(s, 'top') and v.size and (v.reshape(-1, 3) @ t[:3, :3].T + t[:3, 3])[:, 2].min() > 5: m = head      # the pennant at the masthead goes with it
                if m is not None and i > 5 and (hasattr(s, 'top') or base is bo.Chola): o.hide_render = True; s.gone_.append(o); continue      # the great sails are under water by now
                if m is not None:      # mast, yard and sail fall to the lee side round the foot of the mast
                    q = 1 if m > crack else -1; foot = Vector((m, 0, .25)); F = Matrix.Translation(foot) @ Matrix.Rotation(R(-lee * FALL[i]), 4, 'X') @ Matrix.Rotation(R(FALL[i] * .16), 4, 'Y') @ Matrix.Translation(-foot); parts = [(q, F, None)]
                elif x.min() > crack - .02: parts = [(1, None, None)]
                elif x.max() < crack + .02: parts = [(-1, None, None)]
                else: parts = [(1, None, 1), (-1, None, -1)]
                for q, F, cut in parts:
                    me = o.data.copy(); c = bpy.data.objects.new('half', me); bpy.context.scene.collection.objects.link(c); c.matrix_world = H @ half[q] @ (F or Matrix()) @ T
                    for mod in o.modifiers:
                        w = c.modifiers.new(mod.name, mod.type)
                        for p in mod.bl_rna.properties:
                            if not p.is_readonly and p.identifier not in ('name', 'type'):
                                try: setattr(w, p.identifier, getattr(mod, p.identifier))
                                except Exception: pass
                    if cut:
                        b = bmesh.new(); b.from_mesh(me); Ti = T.inverted(); co = Ti @ Vector((crack, 0, .2)); no = (T.to_3x3().transposed() @ Vector((cut, .25, .35 * cut))).normalized()
                        bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=co, plane_no=no, clear_inner=True); b.to_mesh(me); b.free()
                    s.loose.append(c)
                o.hide_render = True; s.gone_.append(o)
            g = random.Random(7); u = 2 * crack / s.L; B, Z = s.beam(u), s.sheer(u)      # splintered planks along the break
            for q in (1, -1):
                J = joint(); s.loose.append(J); J.matrix_world = H @ half[q]
                for k in range(17):
                    w = PI2 * .5 * (k + .5) / 17; y = -math.cos(w) * B * .97; z = Z - .05 - math.sin(w) ** .7 * (Z + .22); l = g.uniform(.10, .42)
                    s.loose.append(plank(J, (crack + q * .10, y, z), (crack - q * l, y * g.uniform(.93, 1.04), z + g.uniform(-.05, .06)), g.uniform(.05, .10), .035, g.choice(('#c49a62', '#a87c48', '#7a5636', '#8a6238')), k + 40))
            r = random.Random(i); P = [((crack + r.uniform(-.7, .7), r.uniform(-1, 1) * (B + .15), .006), r.uniform(.03, .085), .5) for _ in range(46)]      # the water boils where she breaks
            for q in (1, -1): P += [((q * s.L * r.uniform(.05, .46), r.choice((1, -1)) * B * r.uniform(.8, 1.2), .005), r.uniform(.02, .05), .35) for _ in range(20)]
            s.loose += blobs(s.root, P); bpy.context.view_layer.update()
    return Lost


class Filled(fi.Fisher):
    """The fishing boat: nothing breaks. She lies full to the rim, tips over, shows her bottom and is gone; the two paddles and the pole drift beside her. Nobody is on board: they swim."""
    TIP = (9, 24, 50, 84, 116, 134); LOW = (-.13, -.18, -.20, -.20, -.36, -.72); BOW = (-2, -4, -7, -9, -12, -15)
    def build(s):
        super().build(); K = Kit(); F = np.linspace(-.84, .84, 23)
        K.rows([[Vector((u * s.L / 2, t * max(0, s.beam(u) - .05), .19 + .008 * math.sin(u * 23 + t * 5))) for u in F] for t in np.linspace(-1, 1, 7)], [[C('#4f7680') * (1.25 if (i * 3 + j * 5) % 7 == 0 else 1 - .1 * (i % 2)) for i in range(23)] for j in range(7)], closed=False); had = set(bpy.data.objects); K.make(CLOTH, s.hullj); s.water = [o for o in bpy.data.objects if o not in had]
    def pose(s, anim, i, n, d):
        s.tidy(); bpy.context.scene.cycles.samples = 8; w = Matrix.Rotation(R(45 * d), 3, 'Z') @ Vector((.80, .60, 0)); lee = 1 if w.y >= 0 else -1
        s.rock(d, 0, 0, 0, s.LOW[i], s.BOW[i], -lee * s.TIP[i]); s.flag(i / 6, w)
        for o in s.bowl.children: o.hide_render = True
        for o in s.water: o.hide_render = i > 1      # it has run out
        W_ = s.root.matrix_world @ Matrix(); inv = s.hullj.matrix_world.inverted()
        for k, p in enumerate(s.pads):      # they float, and drift apart
            p.matrix_basis = inv @ W_ @ Matrix.Translation(((.55, -.95)[k] - .55, (1, -1)[k] * (.62 + .07 * i), .012)) @ Matrix.Rotation(R((14, 196)[k] + i * (5, -4)[k]), 4, 'Z') @ Matrix.Rotation(R(90), 4, 'X')
            for o in p.children: o.hide_render = False
        r = random.Random(i + 3); P = [((s.L * r.uniform(-.46, .46), r.choice((1, -1)) * r.uniform(.30, .62), .005), r.uniform(.018, .045), .4) for _ in range(34 if 0 < i < 5 else 20)]
        s.loose += blobs(s.root, P); bpy.context.view_layer.update()


class Rings(Boat):
    """Rings that run out over the water, thin broken lines, one after the other. Sixteen pictures."""
    L = 1.
    def beam(s, u): return .3
    def build(s): s.crews = []
    def pose(s, anim, i, n, d):
        s.tidy(); s.root.matrix_basis = Matrix(); T = i / (n - 1); P = []
        for j, born in enumerate((0, .14, .30)):
            t = T - born
            if t < 0: continue
            rad = .16 + (1.95 - .35 * j) * t ** .8; g = random.Random(j * 9 + 2); m = 74 - 12 * j
            for k in range(m):
                a = PI2 * k / m + g.uniform(-.03, .03); keep = g.random() < 1.12 - 1.05 * t / (1 - born * .8); w = 1 + .02 * math.sin(a * 5 + j)
                if not keep: continue
                x, y = rad * w * math.cos(a), rad * w * math.sin(a); r = g.uniform(.016, .032) * (1.25 - .85 * t); o = ball(1, mat(g.choice(('#e8f0ea', '#c6d8d2', '#a9c3c0')), .6), s.root, (x, y, .004), (r * .55, r * g.uniform(2.0, 3.6), r * .2), (0, 0, math.degrees(a)), seg=6); o['earth'] = 1; o.visible_shadow = False; s.loose.append(o)
        bpy.context.view_layer.update()


bo.BOATS.update(rings=Rings); px.SETS['rings'] = [('attack', 16, '', None)]; FRAME.update(rings=(460, 260, 230, 130))
MADE = dict(bachari=(.10, 1.15), kosa=(.10, 1.15), galbat=(-.42, 2.0), ghurab=(-.60, 3.1), rivghurab=(-.60, 3.1), cholaship=(-.55, 2.3), englishship=(-1.0, 4.1, .1), dutchship=(-1.0, 4.1, .1)); SAILS = ('galbat', 'ghurab', 'rivghurab', 'cholaship', 'englishship', 'dutchship')
MORE = dict(galbat=(180, 90, 20, 10), ghurab=(260, 170, 20, 10), rivghurab=(260, 170, 20, 10), cholaship=(40, 90, 20, 10), englishship=(-80, 120, -40, -50), dutchship=(-80, 120, -40, -50))      # room in the picture for the falling masts
for k_, (at_, dp_, *hd_) in MADE.items():
    for f_ in (False, True)[:1 + (k_ in SAILS)]:
        q_ = k_ + '_lost' + '_furled' * f_; bo.BOATS[q_] = broken(bo.BOATS[k_], at_, dp_, f_, *hd_); px.SETS[q_] = [('die', 6, '', None)]; FRAME[q_] = tuple(a + b for a, b in zip(FRAME[k_], MORE.get(k_, (40, 30, 20, 10))))
bo.BOATS['fisher_lost'] = Filled; px.SETS['fisher_lost'] = [('die', 6, '', None)]; FRAME['fisher_lost'] = fi.FRAMES['fisher_hurt']
if __name__ == '__main__':
    kind = JOB_[1] if JOB_[0] in ('sheet', 'fx', 'join') else JOB_[0]; px.MOUNTED = (*px.MOUNTED, kind); px.Mounted = bo.BOATS[kind]; px.SIZE = .75 if '_lost' in kind else 1.; px.SW, px.SH, px.SAX, px.SAY = core.fit(*FRAME[kind])
    if JOB_[0] == 'fx': effects(OUT, kind)
    elif JOB_[0] == 'join':
        for d in range(8): np.savez_compressed(os.path.join(OUT, '%s_%d.npz' % (kind, d)), **{str(f): np.load(os.path.join(OUT, '%s_%d_%d.npz' % (kind, d, f)))[str(f)] for f in range(6)})
    elif JOB_[0] == 'sheet': light(kind, float(os.environ.get('COARSE', 2)), {})
    elif len(JOB_) > 2:
        os.environ['FR'] = JOB_[2]; px.OUT = os.path.join(OUT, 'one_%s_%s_%s' % (kind, JOB_[1], JOB_[2])); os.makedirs(px.OUT, exist_ok=True); px.render_dir(kind, int(JOB_[1])); os.replace(os.path.join(px.OUT, '%s_%s.npz' % (kind, JOB_[1])), os.path.join(OUT, '%s_%s_%s.npz' % (kind, JOB_[1], JOB_[2])))
    else: px.render_dir(kind, int(JOB_[1]))
    print('done', ':'.join(JOB_))
    if os.path.exists(px.TMP): os.remove(px.TMP)
