"""The army that marches down to the ferry on the start screen: called by pavilion.py when MARCH is set, and the maker of the figures it needs.

    python3 tools/blender/start_march.py tools/film cloth                                  the two flags as cloth in the wind, 40 s that come round: tools/film/startflags.npz
    python3 tools/blender/start_march.py <castdir> spearman | guardsman | swordsman | rajput | warelephant | elephant | flag:mewar ...      every phase of one walk, <kind>_march_<n>.blend
    MARCH=0-23/1920@24 W=1920 H=1080 SAMPLES=32 python3 tools/blender/pavilion.py <outdir> march:land,city,road                            pictures 0 to 23 of a round of 960, march-0000.png and on

The whole picture section behind the balustrade is drawn with everything that moves in it: men, horses, elephants, flags, dust, and the river with the boat of GLIDE at the same moment, so that it lies over the
river and boat windows without a border (tools/pack_start.py). The round of 80 seconds has no seam: the column is made of equal lengths of road (two companies each); in one round each length walks exactly to the place of the
one before it, and everyone takes a whole number of strides. Each has a pace of his own and falls a little back or comes up. Nobody's feet slide: the step follows the way each has gone.
"""
import sys, os, math, random
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
import bpy, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import opening_cast as cast
R = math.radians; TAU = 2 * math.pi
PHASES = dict(spearman=16, guardsman=16, swordsman=16, rajput=20, warelephant=28, elephant=28, flag=20); FACES = dict(spearman=9000, guardsman=9000, swordsman=9000, rajput=22000, warelephant=34000, elephant=30000, flag=2500)
STEP = .235                                                                    # half of what a foot covers on the ground, for a man of people.py: longer than in the game, where everybody trips along
DUTY_H, STRIDE_H = .64, 1.04                                                   # the walk of the horse


# ------------------------------------------------------------------ making the figures
def keep(path, name, faces):
    """As opening_cast.freeze, but with only so many faces as can be seen from the pavilion."""
    s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); new = []
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.hide_render or o.is_shadow_catcher or (o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('hole')): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); me.shape_keys
        if o.matrix_world.determinant() < 0: me.flip_normals()
        if len(me.polygons): n = bpy.data.objects.new('p', me); s.collection.objects.link(n); new.append(n)
        else: bpy.data.meshes.remove(me)
    bpy.ops.object.select_all(action='DESELECT'); [n.select_set(True) for n in new]; bpy.context.view_layer.objects.active = new[0]; bpy.ops.object.join(); n = new[0]; n.name = name; tri = sum(len(p.vertices) - 2 for p in n.data.polygons)
    if tri > faces * 1.15: q = n.modifiers.new('d', 'DECIMATE'); q.ratio = faces / tri; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(n.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); n.modifiers.clear(); old = n.data; n.data = me; bpy.data.meshes.remove(old)
    n.data.name = name; [cast.livery(m) for m in n.data.materials if m]; bpy.data.libraries.write(os.path.join(path, name + '.blend'), {n}, fake_user=True, compress=True); me = n.data; k = len(me.polygons); bpy.data.objects.remove(n); bpy.data.meshes.remove(me); return tri, k


def horse_walk(t):
    """Four beats, left hind, left fore, right hind, right fore; two or three hooves always on the ground. The head nods with every fore step, the back rolls from side to side."""
    from moves_horse import HG; c = lambda a, n=1: math.cos(TAU * n * (t - a)); legs = {}
    for n, o, mid in (('RL', 0, .055), ('FL', .24, .0), ('RR', .5, .055), ('FR', .74, .0)):
        q = (t - o) % 1; A = STRIDE_H * DUTY_H / 2
        if q < DUTY_H: u = q / DUTY_H; legs[n] = (mid + A - 2 * A * u, 0, 30 * max(0, (u - .74) / .26) ** 1.4)
        else: u = (q - DUTY_H) / (1 - DUTY_H); e = u * u * (3 - 2 * u); legs[n] = (mid - A + 2 * A * e, (.125 if n[0] == 'F' else .10) * math.sin(math.pi * u) ** .9, 30 * (1 - u) + 6)
    return HG(z=-.045 + .010 * c(.12, 2), y=.012 * c(.2), pitch=.7 * c(.03, 2), roll=1.7 * c(.2), neck=5 + 4 * c(.10, 2), head=-12 - 2 * c(.14, 2), side=2 * c(.3), tail=12 + 3 * c(.3, 2), swish=9 * c(.35), ears=(14 + 6 * c(.1), 14 + 6 * c(.4)), **legs)


def make(path, what):
    from core import scene; os.makedirs(path, exist_ok=True); kind, _, name = what.partition(':'); N = PHASES[kind]; label = lambda i: '%s_march_%d' % (what.replace(':', '_'), i); g = scene(100, 100, 50, 50); bpy.data.objects.remove(g)
    if kind == 'flag':
        import flags as F; from mathutils import Matrix
        for i in range(N):
            g = scene(100, 100, 50, 50); bpy.data.objects.remove(g); spec = F.FLAGS[name]; s, A, H, C, out, w = F.cloth(spec, False); F.sheet(s, A, H, C, w, i / N, spec.get('wind', 1) * 1.15, .01, 0); F.finial(spec.get('head', 'pot'), .03, .026, None)
            for o in bpy.data.objects:
                if o.type == 'MESH': o.matrix_world = Matrix.Rotation(-math.pi / 4, 4, 'Z') @ o.matrix_world
            bpy.context.view_layer.update(); print(label(i), *keep(path, label(i), FACES[kind]), flush=True)
        return
    import people as pe; from mounted import Mounted
    old = pe.step
    def step(q):                                                              # people.step with a longer stride
        x, z, f = old(q); return x * STEP / .185, z * 1.15, f
    pe.step = step; pe.NW = N; _, _, item, keys = next(q for q in pe.SETS[kind] if q[0] == 'walk')
    if kind in ('warelephant', 'elephant'): import moves_elephant as E; J = Mounted(kind); E.SCORE[kind] = dict(E.SCORE[kind], walk=[8 * i / N for i in range(N)]); do = lambda i: J.pose('walk', i, N, 0)
    elif kind == 'rajput':
        import moves_horse as MH; J = Mounted(kind); rest, *_, how, _h = MH.UNIT[kind]; was = MH.moment
        def moment(who, anim, i, n):
            t = i / n; c = lambda a, k=1: math.cos(TAU * k * (t - a)); r = rest(); r['sp'] += 2 * c(.1, 2); r['sr'] = r.get('sr', 0) + 2 * c(.2); r['sz'] += .005 * c(.12, 2); r['hy'] = 5 * c(.6); r['pull'] = (.02 * c(.1, 2), 0, -.006 * c(.1, 2)); return horse_walk(t), r
        MH.moment = moment; do = lambda i: J.pose('step', i, N, 0)
    else: J = pe.soldier(kind); do = lambda i: pe.apply(J, pe.frame_pose(kind, 'walk', i, N, keys), 0, 'walk', i, item)
    for i in range(N): do(i); bpy.context.view_layer.update(); print(label(i), *keep(path, label(i), FACES[kind]), flush=True)


# ------------------------------------------------------------------ the column on the road (pavilion.py runs as __main__ then)
SPEED, SECS = 1.2, 80.; LONG = SPEED * SECS; FPS = 24                          # metres a second; the round; the length of road that repeats: two companies, each unlike the other
BIG = 1.35; ELE = BIG * 1.32; MAN_ = BIG * 1.12; HORSE_ = BIG * 1.05
GROUND = dict(foot=2 * STEP / .60 * 1.10 * MAN_, rajput=STRIDE_H * HORSE_, warelephant=1.27 * ELE, elephant=1.27 * ELE)      # metres in one stride
RED = ('#a81f16', '#a81f16', '#97261a', '#b23a1c', '#8f2016')
WALKERS = []; FLAGS_ = []; ROADWAY = {}


KINDS = ('spearman', 'guardsman', 'swordsman', 'rajput', 'warelephant', 'elephant'); ALL = 'march_all.blend'
def pack(c):
    """python3 tools/blender/start_march.py <castdir> pack: every phase of every figure into one file, all phases of a figure wearing the same materials. Fetching them one by one into the full scene takes a quarter of an hour."""
    keep = set(); base = lambda m: m.name.split('.')[0] if m else ''
    for kind in KINDS:
        first = names = None; A = []
        for i in range(PHASES[kind]):
            o = cast.load(c, '%s_march_%d' % (kind, i)); A.append(o); me = o.data; was = [m for m in me.materials if m]; own = [base(m) for m in me.materials]
            if not i: first = list(me.materials); names = own; continue
            for i, n in enumerate(own):
                if i < len(names) and names[i] == n: me.materials[i] = first[i]
                elif names.count(n) == 1: me.materials[i] = first[names.index(n)]
            gone = [m for m in set(was) if not m.users]; gone and bpy.data.batch_remove(gone)              # or every further file loads more slowly
        for i, o in enumerate(A): o.name = o.data.name = '%s_march_%d' % (kind, i); keep.add(o)
    tmp = os.path.join(c, 'all%d.blend' % os.getpid()); bpy.data.libraries.write(tmp, keep, fake_user=True, compress=True); os.replace(tmp, os.path.join(c, ALL)); print('packed', len(keep), flush=True)


def figures():
    """All phases of all figures, {kind: [objects]}: made first if this computer has not got them yet."""
    import __main__ as P, subprocess, shutil, fcntl; c = P.CASTS[0]; os.makedirs(c, exist_ok=True); f = os.path.join(c, ALL); run = lambda *a: subprocess.run([sys.executable, os.path.abspath(__file__), *a], check=True, stdout=subprocess.DEVNULL)
    with open(os.path.join(c, 'march.lock'), 'w') as wait:
        fcntl.flock(wait, fcntl.LOCK_EX)                                      # another process may be making them just now
        if not os.path.exists(f):
            for kind in KINDS:
                if all(os.path.exists(os.path.join(c, '%s_march_%d.blend' % (kind, i))) for i in range(PHASES[kind])): continue
                aside = os.path.join(c, 'm%d' % os.getpid()); os.makedirs(aside, exist_ok=True); run(aside, kind)
                for q in os.listdir(aside): os.replace(os.path.join(aside, q), os.path.join(c, q))
                shutil.rmtree(aside)
            run(c, 'pack')
    with bpy.data.libraries.load(f) as (a, b): b.objects = list(a.objects)
    got = {k: [None] * PHASES[k] for k in KINDS}
    for o in b.objects: k, _, i = o.name.split('.')[0].rpartition('_march_'); got[k][int(i)] = o
    assert all(all(v) for v in got.values()), 'figures missing in ' + f; return got


def road():
    import __main__ as P; pts = P.ROAD; D = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); ROADWAY.update(D=D, P=pts); g = random.Random(5); col = bpy.context.scene.collection; F = figures(); C = cloths()
    plan = [('warelephant', 3.5, .25, '#a81f16', 1), ('elephant', 36.5, -.3, '#c8791c', 1), ('warelephant', 81.5, -.2, '#97261a', .97)] + [('rajput', a, s, c, k) for a, s, c, k in ((26.8, 1.2, '#a81f16', 1), (27.6, -1.15, '#a81f16', 1), (30.6, 1.05, '#a81f16', 1), (31.1, -1.25, '#a81f16', 1.02), (50.4, .0, '#b23a1c', 1.03), (52.9, 1.3, '#8f2016', 1), (53.5, -1.2, '#a81f16', .98), (56.0, 1.15, '#97261a', 1), (56.9, -1.3, '#a81f16', 1.02), (59.4, .1, '#a81f16', 1))]
    flags = [('mewar', 9.0, 0), ('chauhan', 40.7, 0), ('mewar', 62.2, 431), ('chauhan', 88.3, 517)]
    for a, wide in [(q, 2) for q in (11.3, 13.05, 14.8, 16.5, 18.3, 20., 21.75, 23.5, 42.8, 44.5, 46.2, 47.9)] + [(64.0 + 1.62 * i, 3) for i in range(9)] + [(q, 2) for q in (86.4, 90.3, 92.0, 93.8)]:
        for sd in ((-1.7, 1.7) if wide == 2 else (-1.9, 0., 1.9)): plan.append((g.choice(('spearman', 'spearman', 'spearman', 'guardsman', 'guardsman', 'swordsman')), a + g.uniform(-.28, .28), sd + g.uniform(-.35, .35), g.choice(RED), g.uniform(.96, 1.04)))
    plan += [('spearman', a, 1.2, '#a81f16', 1.03) for _, a, _ in flags]
    kinds = []
    for kind, a, side, colour, size in plan:                                   # what is told here holds for every length of the column, or the round would show a seam
        near = GROUND.get(kind, GROUND['foot']) * size * g.uniform(.97, 1.03); kinds.append(dict(kind=kind, at=-a, side=side, colour=colour, k=size * (HORSE_ if kind == 'rajput' else ELE if 'eleph' in kind else MAN_), stride=LONG / round(LONG / near), phase=g.random(), slow=(g.choice((3, 4, 5, 7, 8, 9)), g.uniform(0, TAU), .10 if 'eleph' in kind else .22), sway=(g.choice((2, 3, 5, 6)), g.uniform(0, TAU), .06 if 'eleph' in kind else .12)))
    first, last = float(np.interp(12, np.arange(len(D)), D)), float(np.interp(150, np.arange(len(D)), D))
    for m in range(-1, int(last / LONG) + 3):
        for w in kinds:
            o = F[w['kind']][0].copy(); col.objects.link(o); o.rotation_mode = 'XYZ'; o.color = (*P.lin(w['colour']), 1); o.scale = (w['k'],) * 3; WALKERS.append((o, F[w['kind']], w, m * LONG, first, last))
        for f, a, late in flags:
            w = next(q for q in kinds if q['at'] == -a and q['side'] == 1.2); c = C[(f, late)] if late else C[f]; o = bpy.data.objects.new('flag', c['mesh']); col.objects.link(o); r = P.rod((0, 0, .95), (0, 0, TOP), .045, C['pole']); P.ball(.075, C['knob'], r, (0, 0, TOP + .05)); FLAGS_.append((o, r, c, w, m * LONG, late, first, last))
    dust = P.veil('dust', '#e8b27a', .42, 5., 1.15)
    for s in range(24, 128, 5): i = int(s); p = pts[i]; P.card(p[0] + 2, p[1] + 3.5, p[2] - .6, 15, 5.5 + 2.4 * math.sin(s), dust)
    stand(0.)


def spot(w, base, u):
    """Place, heading and the way gone of a walker at share u of the round."""
    n, p, a = w['slow']; way = LONG * u + a * math.sin(TAU * n * u + p); s = base + w['at'] + way; D, P = ROADWAY['D'], ROADWAY['P']; q = np.array([np.interp(s, D, P[:, j]) for j in range(3)]); t = np.array([np.interp(s + .8, D, P[:, j]) - np.interp(s - .8, D, P[:, j]) for j in range(3)]); t /= np.linalg.norm(t) + 1e-9; n, p, a = w['sway']; side = w['side'] + a * math.sin(TAU * n * u + p)
    return s, q + np.array((-t[1], t[0], 0)) * side + (0, 0, -.05), math.atan2(t[1], t[0]), way


def stand(u):
    """Puts everybody where he is at share u of the round."""
    from mathutils import Matrix, Euler
    for o, A, w, base, first, last in WALKERS:
        s, p, a, way = spot(w, base, u); o.hide_render = not first < s < last
        if o.hide_render: continue
        me = A[int((way / w['stride'] + w['phase']) % 1 * len(A))].data
        if o.data is not me: o.data = me
        o.location = p; o.rotation_euler = (0, 0, a)
    k = round(u * SECS * FPS); done = set()
    for o, r, c, w, base, late, first, last in FLAGS_:
        s, p, a, way = spot(w, base, u); o.hide_render = r.hide_render = not first < s < last; t = (way / w['stride'] + w['phase']) * TAU; q = w['phase'] * 9 + late
        lean = Euler((R(1.2 * math.sin(t + .6) + 1.2 * math.sin(TAU * 6 * u + q)), R(3 + 1.0 * math.sin(2 * t)), 0)).to_matrix().to_4x4(); M = Matrix.Translation(p + np.array((math.cos(a), math.sin(a), 0)) * .32) @ Matrix.Rotation(a, 4, 'Z') @ lean; r.matrix_world = M; o.matrix_world = M @ Matrix.Rotation(-a, 4, 'Z')      # the pole goes with the man, the cloth with the wind
        if (id(c), late) not in done and late == c['late']: done.add((id(c), late)); c['mesh'].vertices.foreach_set('co', wave(c, k + late).ravel()); c['mesh'].update()


# ------------------------------------------------------------------ the flags: real cloth in a real wind, worked out once (tools/film/startflags.npz) so that every computer draws the same
TOP = 6.4; WIND = (4.6, -1.6, 0.); LOOP, MELT = 960, 72; SHAPE = dict(mewar=dict(end=.05, cut=0., long=2.55, high=1.6, seed=5), chauhan=dict(end=.92, cut=.34, long=2.5, high=1.5, seed=23)); NPZ = os.path.join(HERE, '..', 'film', 'startflags.npz')
def weave(out):
    """python3 tools/blender/start_march.py tools/film cloth: lets both flags fly for 40 seconds and a little more, and melts the end into the beginning, so that the round has no seam."""
    import opening_cloth as OC, opening_film as OF, flags as F, scipy.ndimage as nd; got = {}
    for name, h in SHAPE.items():
        f = OF.Flag(top=TOP, long=h['long'], high=h['high'], end=h['end'], cut=h['cut'], wind=OC.Wind(WIND, .36, h['seed']), seed=h['seed'], nu=31, nv=19, live=1.1); A = np.array(f.run(LOOP + MELT - 2, warm=5.))[:LOOP + MELT]; w = (np.arange(MELT) / MELT)[:, None, None]; w = w * w * (3 - 2 * w); A[:MELT] = A[:MELT] * w + A[LOOP:] * (1 - w); A = A[:LOOP] - (0, 0, TOP)
        spec = F.FLAGS[name]; s, ok, H, C, outl, wd = F.cloth(spec, False); fill = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); C = C[fill[0], fill[1]]; R_ = OC.finer(f.rest, 31, 19, FINE).reshape(-1, 3); X = 2 + R_[:, 0] / h['long'] * wd * .93; Y = 50 + (-R_[:, 2] / h['high'] * 100 - 50) * .90      # a little inside the outline: at this distance the pale fringe would swallow the colour
        i = np.abs(s.y[:, :1] - Y[None]).argmin(0); j = np.abs(s.x[:1].T - X[None]).argmin(0); got[name + '_q'] = np.round(A * 8000).astype(np.int16); got[name + '_col'] = np.round(np.clip(C[i, j], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8); print(name, A.shape, np.abs(A).max(0).max(0), flush=True)
    np.savez_compressed(os.path.join(out, 'startflags.npz'), **got)


FINE = 3
def cloths():
    """The two flags as meshes whose points wave() moves, the pole and its knob."""
    import __main__ as P, opening_cloth as OC; D = np.load(NPZ); got = {}; a, b = 30 * FINE + 1, 18 * FINE + 1
    m = bpy.data.materials.new('flagcloth'); m.use_nodes = True; t = m.node_tree; L = t.links; bs = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'; L.new(at.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .85
    th = t.nodes.new('ShaderNodeBsdfTranslucent'); L.new(at.outputs[0], th.inputs[0]); x = t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .38; o = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); L.new(bs.outputs[0], x.inputs[1]); L.new(th.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])      # thin cotton: the low sun shines through it
    for name in SHAPE:
        q = D[name + '_q']; me = bpy.data.meshes.new('flag_' + name); me.from_pydata([(0, 0, 0)] * (a * b), [], [tuple(int(v) for v in f) for f in OC.grid_faces(a, b)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); ca = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
        ca.data.foreach_set('color', np.c_[(D[name + '_col'] / 255.) ** 2.2, np.ones(a * b)].astype(np.float32).ravel()); me.update(); got[name] = dict(mesh=me, q=q, late=0, fine=OC.finer)
    for name, late in (('mewar', 431), ('chauhan', 517)): c = dict(got[name], mesh=got[name]['mesh'].copy(), late=late); got[(name, late)] = c
    got.update(pole=P.simple('pole', '#4a2e1c'), knob=P.brass()); return got


def wave(c, k):
    """The points of a flag at picture k of its round, in metres from the top of its pole."""
    return c['fine'](c['q'][int(k) % LOOP].astype(float) / 8000, 31, 19, FINE).reshape(-1, 3) + (0, 0, TOP)


def ferry(pos, t):
    """The ferry of the opening film (opening_river.Ferry with LIVE: the boatman who really poles, the woman on the thwart, their hands) set on this river: it crosses at the place t of the course, .9 m a second, at picture 1344 it is in mid-stream."""
    import __main__ as P; from mathutils import Matrix; keep_ = list(sys.argv); os.environ.setdefault('LIVE', '1'); sys.argv = [keep_[0], 'draw', keep_[1] if len(keep_) > 1 else '.', 'river', '0']
    import opening_river as OR, opening_land as LA; sys.argv = keep_; before = set(bpy.data.objects); f = OR.Ferry(LA.stuffs()); p, d = pos(t), pos(t + 6) - pos(t - 6); a = math.atan2(-d[0], d[1]); x0, y0, h, _ = f.course(1344 / 24)
    root = P.joint(None, (0, 0, 0)); o_ = float(os.environ.get('FERRY_SIDE', -16.)) * np.array((d[1], -d[0])) / np.hypot(*d); root.matrix_world = Matrix.Translation((p[0] + o_[0], p[1] + o_[1], P.RIVER + .02)) @ Matrix.Rotation(a - h, 4, 'Z') @ Matrix.Translation((-x0, -y0, 0)); [setattr(o, 'parent', root) for o in bpy.data.objects if o not in before and o.parent is None and o is not root]; return f


def layer(path, name, which, n, fps, fer, root, pos, t0, t1, J, V):
    """One boat under way as a layer of its own for the page (as the birds are): each picture is rendered twice in a small window that goes with the boat, with it and without it, and what differs is kept:
    the boat, its people, its reflection and its wake, see-through elsewhere; where a tree or a moored boat stands before it nothing differs, so it passes behind them by itself.
    LAYER=ferry MARCH=0-1919/1920@24 EVERY=2 ... pavilion.py out march:land,city   writes out/<name>_wide-NNNN.png (NNNN counts the pictures drawn) and out/<name>_wide.json for tools/pack_flock.py."""
    import __main__ as P, json, time; from PIL import Image; from scipy import ndimage as ND; from bpy_extras.object_utils import world_to_camera_view as seen; from mathutils import Matrix, Euler, Vector
    s = bpy.context.scene; r = s.render; W, H = r.resolution_x, r.resolution_y; ev = int(os.environ.get('EVERY', 2)); ks = [k for k in which if k % ev == 0]; out = os.path.dirname(path); view = 'tall' if P.TALL else 'wide'; cw, ch = (112, 88) if name == 'ferry' else (112, 168)
    kids = lambda o: [o] + [q for c in o.children for q in kids(c)]; isf = name == 'ferry'; mine, other = (kids(fer.J.parent), kids(root)) if isf else (kids(root), kids(fer.J.parent) if fer else []); at = []; tmp = os.path.join(out, '_%s%d' % (name, os.getpid())); r.image_settings.file_format = 'PNG'
    for o in other: o.hide_render = True      # the other boat is never in these pictures
    for i, k in enumerate(range(0, n, ev)):
        us = P.sail(k); v = (k / fps / P.ROUND) % 1; w = TAU * v; t = t0 + (t1 - t0) * us; p, d = pos(t), pos(t + 6) - pos(t - 6); side = np.array((d[1], -d[0])) / np.hypot(*d) * (14 + 9 * math.sin(us * 5)); w2 = TAU * k / fps
        ke = int(os.environ.get('FERRY_END', 3280)); kf = k if k <= ke else ke + 72 * (1 - math.exp(-(k - ke) / 72))      # at picture FERRY_END the ferry is across: it runs out and lies among the boats at the water stairs
        if isf: x, y, h, _ = fer.course(kf / 24); c = fer.J.parent.matrix_world @ Vector((x, y, .6))
        else: c = Vector((p[0] + side[0], p[1] + side[1], P.RIVER + 2.2))
        q = seen(s, s.camera, c); x0, y0 = round(q.x * W - cw / 2), round((1 - q.y) * H - ch * .42); at.append((x0, y0)); f = os.path.join(out, '%s_%s-%04d.png' % (name, view, i))
        if k not in ks or os.path.exists(f) or x0 < 0 or y0 < 0 or x0 + cw > W or y0 + ch > H: continue
        z = time.time(); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, (x0 + cw) / W, 1 - (y0 + ch) / H, 1 - y0 / H
        for q_ in V: q_.outputs[0].default_value = v
        for b, e, h0, hh in J: b.rotation_euler = (e[0] + R(2.8) * math.sin(3 * w + hh), e[1] + R(1.2) * math.sin(2 * w + hh * 2), e[2] + R(.8) * math.sin(w + hh)); b.location.z = h0 + .06 * math.sin(2 * w + hh * 1.7)
        if isf: fer.to(kf)
        else: root.matrix_world = Matrix.Translation((p[0] + side[0], p[1] + side[1], .03 * math.sin(w2 / 2.6))) @ Euler((R(1.4) * math.sin(w2 / 3.7), R(.7) * math.sin(w2 / 2.9), math.atan2(d[1], d[0]))).to_matrix().to_4x4()
        pic = []
        for on in (1, 0):
            for o in mine: o.hide_render = not on
            P.wake_at(p[0] + side[0], p[1] + side[1], math.atan2(d[1], d[0]), float(on and not isf)); bpy.context.view_layer.update(); r.filepath = tmp + '%d.png' % on; bpy.ops.render.render(write_still=True); pic.append(np.asarray(Image.open(r.filepath).convert('RGB'), float) / 255)
        df = np.abs(pic[0] - pic[1]).max(2); a = np.clip((ND.gaussian_filter(df, .7) - .012) / .05, 0, 1); a = np.maximum(a, np.clip((ND.gaussian_filter(a, 1.6) - .25) * 2, 0, 1) * (df > .004)); Image.fromarray((np.dstack([pic[0], a]) * 255 + .5).astype(np.uint8)).save(f); print(name, i, k, round(time.time() - z), 's', flush=True)
    for o in mine: o.hide_render = False
    [os.path.exists(tmp + '%d.png' % q) and os.remove(tmp + '%d.png' % q) for q in (0, 1)]; json.dump(dict(view=view, picture=(W, H), cell=(cw, ch), fps=fps / ev, count=len(at), at=at), open(os.path.join(out, '%s_%s.json' % (name, view)), 'w'))


def front(path, which, n):
    """What stands before the river, white on black, for every picture of the round: men, horses, elephants, flags, bushes, the slope. The page takes it out of the boats under way, so that they pass behind the army.
    LAYER=front ARMY_ONLY=1 SAMPLES=16 BOX=x0,x1,y0,y1 MARCH=0-1919/1920@24 ... pavilion.py out front:land,road   NEAR: how far from the eye the front ends (metres); NEAR=0 writes the distance itself, 1 = 1000 m."""
    import time; s = bpy.context.scene; far = float(os.environ.get('NEAR', 0)); m = bpy.data.materials.new('front'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); c = N.new('ShaderNodeCameraData'); q = N.new('ShaderNodeMath'); e = N.new('ShaderNodeEmission'); o = N.new('ShaderNodeOutputMaterial')
    q.operation = 'LESS_THAN' if far else 'DIVIDE'; q.inputs[1].default_value = far or 1000.; L.new(c.outputs['View Distance'], q.inputs[0]); L.new(q.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
    for x in list(bpy.data.objects):
        if x.type == 'LIGHT' or x.type == 'MESH' and any(k.material and k.material.name.startswith(('dust', 'smoke', 'mist')) for k in x.material_slots): x.hide_render = True
    v = bpy.context.view_layer; v.material_override = m; s.world = None; s.use_nodes = False; s.render.use_compositing = False; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.use_adaptive_sampling = False; s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; s.view_settings.exposure = 0; s.view_settings.gamma = 1; r = s.render.image_settings; r.file_format = 'PNG'; r.color_mode = 'BW'; r.color_depth = '8' if far else '16'
    for k in which:
        f = '%s-%04d.png' % (path, k)
        if os.path.exists(f): continue
        z = time.time(); stand(k / n % 1); s.render.filepath = f; v.update(); bpy.ops.render.render(write_still=True); print('front', k, round(time.time() - z, 1), 's', flush=True)


def march(path):
    """Pictures a to b of the round, MARCH=a-b/n@fps, inside BOX. The river with its moored boats is that of moments(), the boat under sail that of glide() at moment k of SAIL pictures (1920), so k may run past the round of the army."""
    import __main__ as P, time; from mathutils import Matrix, Euler, Vector; q, fps = os.environ['MARCH'].split('@'); q, n = q.split('/'); which = [int(v) for v in q.split(',')] if ',' in q or '-' not in q else range(int(q.split('-')[0]), int(q.split('-')[1]) + 1); n, fps = int(n), float(fps); s = bpy.context.scene; B = [float(v) for v in os.environ.get('BOX', '.13,.89,.46,.59' if P.TALL else '.285,.86,.30,.515').split(',')]
    s.render.use_persistent_data = s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = B; s.cycles.seed = 3; J = [(j, tuple(j.rotation_euler), j.location.z, i * 2.4) for i, j in enumerate(P.BOATS)]
    C = P.COURSE; T = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]); pos = lambda t: np.array([np.interp(t, T, C[:, 0]), np.interp(t, T, C[:, 1])]); near = lambda y: T[np.argmin(np.abs(C[:, 1] - y) + 1e3 * (C[:, 0] > 120))]; t0, t1 = near(660), near(304)
    alone = os.environ.get('ARMY_ONLY')      # ARMY_ONLY=1: no boat under way in these pictures (for the round of 80 s, which must close on itself: the boats under way are layers of their own)
    before = set(bpy.data.objects); root = P.joint(None, (0, 0, 0))
    if not alone: P.boat(0, 0, 14, 0, 77, True, False, 3); new = [o for o in bpy.data.objects if o not in before]; j = P.BOATS.pop(); j.location = (0, 0, j.location.z); [setattr(o, 'parent', root) for o in new if o.parent is None and o is not root]
    if 1: P.haze(4600., '#9fabbb', '#f0cda2', 220., P.RIVER, 16., .30, .66, focus=6.); V = [q for m in bpy.data.materials if m.use_nodes for q in m.node_tree.nodes if q.name.startswith('moment')]
    fer = ferry(pos, t0 + float(os.environ.get('FERRY_AT', .75)) * (t1 - t0)) if os.environ.get('FERRY', '1') != '0' and not alone else None; s.frame_set(1)
    if os.environ.get('LAYER') == 'front': return front(path, which, n)
    lay = os.environ.get('LAYER')      # LAYER=ferry or sail: not the window, but that boat alone as see-through pictures (see layer below)
    if lay: return layer(path, lay, which, n, fps, fer, root, pos, t0, t1, J, V)
    for k in which:
        f = '%s-%04d.png' % (path, k)
        if os.path.exists(f): continue
        z = time.time(); u = k / n % 1; us = P.sail(k); v = (k / fps / P.ROUND) % 1; w = TAU * v
        for q in V: q.outputs[0].default_value = v
        for b, e, h0, h in J: b.rotation_euler = (e[0] + R(2.8) * math.sin(3 * w + h), e[1] + R(1.2) * math.sin(2 * w + h * 2), e[2] + R(.8) * math.sin(w + h)); b.location.z = h0 + .06 * math.sin(2 * w + h * 1.7)      # the moored boats rock so that it shows from the balcony
        fer and fer.to(k)
        t = t0 + (t1 - t0) * us; p, d = pos(t), pos(t + 6) - pos(t - 6); side = np.array((d[1], -d[0])) / np.hypot(*d) * (14 + 9 * math.sin(us * 5)); w = TAU * k / fps; P.wake_at(p[0] + side[0], p[1] + side[1], math.atan2(d[1], d[0]), 0. if alone else 1.); root.matrix_world = Matrix.Translation((p[0] + side[0], p[1] + side[1], .03 * math.sin(w / 2.6))) @ Euler((R(1.4) * math.sin(w / 3.7), R(.7) * math.sin(w / 2.9), math.atan2(d[1], d[0]))).to_matrix().to_4x4()
        stand(u); s.render.filepath = f; s.render.image_settings.file_format = 'PNG'; bpy.context.view_layer.update()
        if not os.environ.get('DRYRUN'): bpy.ops.render.render(write_still=True)
        print('march', k, round(time.time() - z), 's', flush=True)


if __name__ == '__main__': weave(sys.argv[1]) if sys.argv[2] == 'cloth' else pack(sys.argv[1]) if sys.argv[2] == 'pack' else [make(sys.argv[1], q) for q in sys.argv[2:]]
