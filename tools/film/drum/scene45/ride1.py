"""Stage 1 of the young rider in the saddle: body, pose, and his clothes simulated through the whole gallop of scene 5.
    python ride1.py            -> HERO_TMP/ride5_1.blend and ride5.npz (every picture 395..541: body, coat, skirt, trousers, bones)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seat as ST; from seat import *
sys.path.insert(0, ST.S2); sys.path.insert(1, os.path.join(ROOT, 'tools', 'film', 'drum', 'figure'))
import bpy, json, time, inspect
from mathutils import Vector, Matrix, Quaternion
import mh, skin, body, men, pose, common, cloth, importlib.util
sp = importlib.util.spec_from_file_location('grip', os.path.join(ROOT, 'tools', 'film', 'drum', 'figure', 'grip.py')); grip = importlib.util.module_from_spec(sp); sp.loader.exec_module(grip)
men.MEN['ride5'] = men.like('rider', stance='stand', shape=men.MEN['rider']['shape'], coat=dict(crumple=.9, long=(.07, .34)), skirt=dict(hem=.45, seed=6, flutes=20, fullness=2.5, flare=1.2))
TQ, TA = (0, .19, .38, .6, .8, 1), (0, -20, -42, -55, -62, -62)      # share of the raise, turn of the palm about the grip in degrees
FIRST, LAST, PRE = 395, 541, 62      # pictures kept; frames before the first one
def slit(o, n=360, top=9):
    """a riding coat is open before and behind: each half lies over its own thigh"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index % n in (0, 180) and f.index // n >= top], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free(); return o
def main():
    t0 = time.time(); C = men.MEN['ride5']; common.reset(); sc = bpy.context.scene; v = mh.shape(**C['shape']); clay = common.plain('clay', (.45, .3, .22)); b, L = body.make(v, clay); arm, W = body.armature(v); body.bind(b, arm, W); bv = v[:13380]
    low = bv[(np.abs(bv[:, 0]) < .012) & (bv[:, 2] > .5) & (np.abs(bv[:, 1]) < .12)]; crotch = V3(0, low[:, 1].mean() * .3, low[:, 2].min()); G = g0(crotch); Gi = np.linalg.inv(G); P = pose.Poser(arm); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); pt = lambda p: Vector((Gi @ np.append(p, 1))[:3]); dr = lambda d: Vector(Gi[:3, :3] @ np.asarray(d, float)); mat = lambda M: Matrix(M.tolist()); print('crotch', crotch.round(3), flush=True)
    foot0 = {s: (P.head('toe3-1.' + s) - P.head('foot.' + s)).normalized() for s in 'LR'}
    twist = []; hand0 = P.hand
    def hand1(*a, **b): r = hand0(*a, **b); twist.append(r[0]); return r
    P.hand = hand1
    def palm(q, d, th=None):
        """the palm looks inwards; it is turned about the grip as the arm goes up, so that the forearm never has to twist past its limit"""
        n = V3(.10, 1, .05); d = d / np.linalg.norm(d); n = n - d * (n @ d); n /= np.linalg.norm(n); a = R(np.interp(q, TQ, TA) if th is None else th); return n * math.cos(a) + np.cross(d, n) * math.sin(a)
    def take(t, k, probe=None):
        """k: 0 standing on the spot of the seat, 1 the gallop"""
        B = horse(t); I = np.eye(4); D = seat(t, B); D = D if k >= 1 else I + (D - I) * k; H = B['loin'] if k >= 1 else I + (B['loin'] - I) * k; p = lambda f: math.cos(2 * math.pi * (t / .5 - f)); q = sword(t)
        for o in P.p: o.matrix_basis.identity()
        pose.up(); r = P.p['root']; r.matrix = mat(Gi @ D @ G) @ r.matrix; pose.up()
        for n, f in (('spine05', .10), ('spine04', .22), ('spine03', .26), ('spine02', .24), ('spine01', .18)): P.axis(n, X, (13 + 1.8 * k * p(.50) + 3 * q) * f); P.axis(n, Z, (-5 + 11 * q) * f); P.axis(n, Y, 2.0 * q * f)
        nod, turn = -17 - 1.6 * k * p(.55) - 3 * q, -7 - 9 * q + 2.5 * math.sin(.9 * t + 1)
        for n, f in (('neck01', .25), ('neck02', .25), ('head', .5)): P.axis(n, X, nod * f); P.axis(n, Z, turn * f); P.axis(n, Y, -2.5 * f)
        for s, sd in (('L', 1), ('R', -1)):
            a = (H @ np.array((-.012, .292 * sd, .905, 1)))[:3]; kn = (H @ np.array((.95, .60 * sd, 1.10, 1)))[:3]; e = P.limb('upperleg01.' + s, 'lowerleg01.' + s, 'foot.' + s, pt(a), pt(kn))
            f = P.head('toe3-1.' + s) - P.head('foot.' + s); w = dr(H[:3, :3] @ V3(math.cos(R(14)), math.sin(R(14)) * sd, 0)); u = dr(H[:3, :3] @ V3(0, 0, 1)); sl = math.asin(max(-1, min(1, -foot0[s].z))) - R(9); w = w * math.cos(sl) - u * math.sin(sl); P.rot('foot.' + s, f.rotation_difference(w)); f = (P.head('toe3-1.' + s) - P.head('foot.' + s)).normalized(); sdv = P.head('toe1-1.' + s) - P.head('toe5-1.' + s); sdv -= f * sdv.dot(f); fl = f.cross(u); fl = fl if fl.dot(sdv) > 0 else -fl; P.rot('foot.' + s, sdv.rotation_difference(fl))
        g = (H @ np.array((.475, .015, 1.715, 1)))[:3]; mL = grip.fist(P, 'L', pt(g), dr((.30, .10, 1)), dr((.12, -1, 0)), pt((D @ np.array((-.35, .75, 1.35, 1)))[:3]))[3]
        P.axis('clavicle.R', Y, 22 * q); P.axis('shoulder01.R', Y, 14 * q); P.axis('clavicle.R', Z, 6 * q); g, d = right(t); g = (D @ np.append(g, 1))[:3]; el = V3(-.35, -.75, 1.45) * (1 - q) + V3(-.05, -1.10, 1.95) * q; mR = grip.fist(P, 'R', pt(g), dr(D[:3, :3] @ d), dr(palm(q, d, probe)), pt((D @ np.append(el, 1))[:3]))[3]
        pose.up(); return dict(H=H, D=D, miss=(mL, mR, e))
    if os.environ.get('PROBE'):
        for t in np.linspace(1.3, 2.05, 9): print(round(t, 2), 'q', round(sword(t), 2), [(take(t, 1, th) and None) or round(twist[-1]) for th in range(-120, 121, 20)], flush=True)
        return
    F0, F1, F2 = 1, 24, PRE + LAST - FIRST + 1; sc.frame_start, sc.frame_end = F0, F2; film = lambda f: (FIRST + f - 1 - PRE) / 24 - T0
    bar = common.link(bpy.data.objects.new('barrel', bpy.data.meshes.new('barrel'))); xs = np.linspace(-.52, .44, 26); an = np.linspace(0, 2 * np.pi, 48, endpoint=False); E = np.clip(1 - np.abs((xs + .04) / .485) ** 6, 0, 1) ** .5; top = np.interp(xs, [-.52, -.24, -.12, .06, .20, .26, .44], [1.44, 1.545, 1.51, 1.505, 1.555, 1.49, 1.46]); V = np.concatenate([np.c_[np.full(48, x), .285 * e * np.sign(np.cos(an)) * np.abs(np.cos(an)) ** .9, 1.12 + np.where(np.sin(an) > 0, (z - 1.12) * np.sin(an), .22 * np.sin(an)) * e] for x, e, z in zip(xs, E, top)]); Q = [(i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j) for i in range(25) for j in range(48)]; bar.data.from_pydata(V.tolist(), [], Q); bar.rotation_mode = 'QUATERNION'
    key = Keys(); stat = []
    for f in range(F0, F2 + 1):
        if 1 < f < F1: continue
        k = 0. if f == 1 else ease(f, F1, PRE - 12); I_ = take(film(f), k)
        if f == 1:
            for p in arm.pose.bones:
                if p.name.startswith(('upperleg', 'lowerleg', 'foot', 'toe')): p.rotation_quaternion = Quaternion()
        key(arm, f); M = Gi @ I_['H'] @ (move((0, 0, 1.2)) @ np.diag([.35, .02, .02, 1]) @ move((0, 0, -1.2)) if f == 1 else np.eye(4)); bar.matrix_world = mat(M); [bar.keyframe_insert(q, frame=f) for q in ('location', 'rotation_quaternion', 'scale')]; stat.append(I_['miss'])
    print('poses', round(time.time() - t0), 'miss mm', (np.array(stat).max(0) * 1000).round(1), 'largest turns', key.most(), flush=True)
    if os.environ.get('POSES'): return
    top_, zw = cloth.coat_top(v, arm, W, C['coat']); sk = slit(cloth.skirt(v, arm, zw, C['skirt'])); ns = {k: getattr(cloth, k) for k in dir(cloth)}; exec(inspect.getsource(cloth.trousers).replace("[2]+.16", "[2]+.33"), ns); tr = ns['trousers'](v, arm, W, dict(crumple=.6, long=.12)); sc.frame_set(1)
    b.modifiers.new('hit', 'COLLISION'); b.collision.thickness_outer = .004; b.collision.cloth_friction = 6; lc = cloth.legs(v, arm, W, .030); lc.modifiers.new('hit', 'COLLISION'); lc.collision.thickness_outer = .003; bar.modifiers.new('hit', 'COLLISION'); bar.collision.thickness_outer = .006; bar.collision.cloth_friction = 12
    cb, cl = bpy.data.collections.new('hit_body'), bpy.data.collections.new('hit_legs'); cb.objects.link(b); cl.objects.link(lc); cl.objects.link(bar); s = cloth.cloth_mod; mods = [(top_, s(top_, rest='rest')), (tr, s(tr, rest='rest')), (sk, s(sk, air=1.6, bend=.04, mass=.30))]
    wd = common.link(bpy.data.objects.new('wind', None)); wd.rotation_euler = (math.radians(-90 + 8), 0, 0); bpy.context.view_layer.objects.active = wd; wd.select_set(True); bpy.ops.object.forcefield_toggle(); wd.field.type = 'WIND'; wd.field.noise = 1.6; wd.field.seed = 5; wd.field.flow = .3
    for f, q in ((1, 0.), (F1 + 6, 0.), (PRE - 6, float(os.environ.get('WIND', 5.)))): wd.field.strength = q; wd.field.keyframe_insert('strength', frame=f)
    for o, m in mods: m.point_cache.frame_start, m.point_cache.frame_end = F0, F2; m.collision_settings.collection = cl if o is sk else cb
    print('verts', [len(o.data.vertices) for o, _ in mods], flush=True); names = [p.name for p in arm.pose.bones]; co = lambda o, dg: (lambda e: (lambda a: (e.data.vertices.foreach_get('co', a), a.reshape(-1, 3))[1])(np.zeros(len(e.data.vertices) * 3, 'f')))(o.evaluated_get(dg)); K = {k: [] for k in ('body', 'coat', 'skirt', 'trousers', 'bones')}; end = int(os.environ.get('END', F2)); keep = min(int(os.environ.get('KEEP', PRE + 1)), end)
    for f in range(F0, end + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        if f >= keep:
            for k, o in (('body', b), ('coat', top_), ('skirt', sk), ('trousers', tr)): K[k].append(co(o, dg))
            K['bones'].append(np.array([p.matrix @ p.bone.matrix_local.inverted() for p in arm.pose.bones], 'f'))
        if f == keep:
            out = []
            for o in (b, top_, sk, tr):
                m = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); q = common.link(bpy.data.objects.new('fin_' + o.name, m)); out.append(q)
                if o is not b: r = np.zeros(len(o.data.vertices) * 3, 'f'); (o.data.shape_keys.key_blocks['rest'].data if o.data.shape_keys else o.data.vertices).foreach_get('co', r); m.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', r)
            hd = arm.pose.bones['head']; M = hd.matrix @ hd.bone.matrix_local.inverted(); at = lambda k_: pose.follow(arm, 'head', L[k_]); e_ = (at('leye') + at('reye')) / 2; fw = (M.to_3x3() @ Vector((0, -1, 0))).normalized(); Gm = dict(eye=list(e_), face=list(fw), x=e_.x, z=e_.z, yb=0, gaze=list(e_ + Vector(dr((40, -9, -2.2))))); sc['info'] = json.dumps(dict(G=Gm, zw=zw, who='ride5', head=[list(r) for r in M], L={k_: (x.tolist() if hasattr(x, 'tolist') else float(x)) for k_, x in L.items()})); sc['bones'] = json.dumps({p.name: [list(p.head), list(p.tail)] for p in arm.pose.bones})
        if f % 10 == 0: print('frame', f, round(time.time() - t0), 's', flush=True)
    np.savez(common.TMP + 'ride5.npz', first=FIRST + keep - PRE - 1, names=np.array(names), G=G, **{k: np.array(x, 'f') for k, x in K.items()}, faces_body=np.array([list(p.vertices) for p in b.data.polygons]))
    b.animation_data_clear()
    for o in (b, top_, sk, tr, arm, lc, bar): o.hide_render = o.hide_viewport = True
    sc.frame_set(keep); arm.animation_data_clear(); bpy.data.objects.remove(bar); bpy.data.objects.remove(wd); bpy.ops.wm.save_as_mainfile(filepath=common.TMP + 'ride5_1.blend', compress=False); print('done', round(time.time() - t0))
if __name__ == '__main__': main()
