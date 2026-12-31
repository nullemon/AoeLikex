"""The commander of scene 4, stage 1: he stands in the seat on the elephant, left hand at his sash, the right arm raised; on the stroke at 16.0 s it comes down. Coat and sleeve are simulated through the movement.
    python cmd1.py          -> HERO_TMP/cmd4_1.blend, cmd4.npz (pictures 323..421)
    python cmd1.py mah4     the driver behind the elephant's ears, who only sits: HERO_TMP/mah4_1.blend, mah4.npz (two minutes)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seat as ST; from seat import *
sys.path.insert(0, ST.S2)
import bpy, json, time
from mathutils import Vector, Quaternion
import mh, body, men, pose, common, cloth
E_ = 'expression/units/caucasian/'
men.MEN['cmd4'] = men.like('scarred', stance='stand', shape=dict(men.MEN['scarred']['shape'], targets={**men.MEN['scarred']['shape']['targets'], E_ + 'eye-left-slit': .22, E_ + 'eye-right-slit': .14, E_ + 'eyebrows-left-down': .40, E_ + 'eyebrows-right-down': .40}), hair=dict(grey=.16, beard=dict(n=17000, chin=.036, side=.014, cheekline=.004, curl=.6), moustache=dict(n=5200, len=.044, up=.55, twist=.7), brows=dict(n=1500)), turban=dict(seed=31, thick=1.08, n=14, fan=False), turban_col=(.60, .53, .40), coat_col=(.225, .026, .020), pattern=('flowers', dict(col=(.62, .40, .12), leaf=(.42, .27, .08))), trim_col=(.50, .33, .09), sash_col=(.58, .50, .34), coat=dict(crumple=.95), trousers=dict(crumple=.45, long=.18), skirt=dict(hem=.42, seed=21, flutes=25))
men.MEN['mah4'] = men.like('elder', stance='stand', shape=dict(men.MEN['elder']['shape'], age=.62, weight=.52, muscle=.6, targets={**{k: v for k, v in men.MEN['elder']['shape']['targets'].items() if 'neck-double' not in k}, 'nose/nose-volume-incr': .15, 'nose/nose-scale-horiz-incr': .25, '*cheek/cheek-bones-incr': .7, '*cheek/cheek-volume-incr': .05, 'head/head-round': .15}), hair=dict(grey=.55, beard=dict(n=15000, chin=.030, side=.012, curl=.6), moustache=dict(n=4600, len=.034, up=.15, twist=.3), brows=dict(n=1400)), turban=dict(seed=8, thick=1.0, n=13, fan=False), turban_col=(.62, .27, .05), coat_col=(.64, .59, .49), pattern=('plain', {}) if 'plain' in __import__('fabric').PATTERNS else ('dots', dict(col=(.52, .46, .36), period=.030, r=.0024)), trim_col=(.30, .05, .03), sash_col=(.30, .05, .03), coat=dict(crumple=1.1), trousers=dict(crumple=.45, long=.18), skirt=dict(hem=.42, seed=5, flutes=22))
HOOK = (Vector((-.13, -.36, 1.20)), Vector((-.12, -.30, 1)))      # his fist about the goad, and the way it points
def sit(P, L, t):
    import importlib.util; sp = importlib.util.spec_from_file_location('grip', os.path.join(ROOT, 'tools', 'film', 'drum', 'figure', 'grip.py')); grip = importlib.util.module_from_spec(sp); sp.loader.exec_module(grip); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    for o in P.p: o.matrix_basis.identity()
    for n, f in (('spine05', .1), ('spine04', .2), ('spine03', .25), ('spine02', .25), ('spine01', .2)): P.axis(n, X, 13 * f)
    for n, f in (('neck01', .25), ('neck02', .25), ('head', .5)): P.axis(n, X, -13 * f); P.axis(n, Z, -9 * f)
    m = grip.fist(P, 'R', HOOK[0], HOOK[1], (1, .1, .1), (-.62, .20, .95))[3]; P.limb('upperarm01.L', 'lowerarm01.L', 'wrist.L', (.20, -.30, 1.02), (.62, .20, .95)); P.hand('L', (-.10, -.95, -.25), (0, -.1, -1)); [P.curl('L', f, (12, 16, 9)) for f in (2, 3, 4, 5)]; pose.up(); return m
WHO = next((a for a in sys.argv[1:] if a == 'mah4'), 'cmd4')
PALM = float(os.environ.get('PALM', 125))      # raised hand: 0 the palm looks to his head, 90 forward
FIRST, LAST, PRE = 323, 421, 58
def down(t):
    """0 arm high, 1 arm down; t: seconds of the film. He draws it a little higher first; it stops on the stroke at 16.0 and gives a little."""
    lift = -.10 * ease(t, 15.30, 15.62) * (1 - ease(t, 15.62, 15.80)); q = min(1, max(0, (t - 15.64) / .38)); q = q ** 2.2 * (1.6 - .6 * q); return lift + q + (.05 * math.exp(-7 * (t - 16.02)) * math.sin(22 * (t - 16.02)) if t > 16.02 else 0)
def take(P, L, t):
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); q = down(t); br = math.sin(2 * math.pi * t / 3.4); b = ease(t, 15.6, 16.0)
    for o in P.p: o.matrix_basis.identity()
    for n, f in (('spine05', .1), ('spine04', .2), ('spine03', .25), ('spine02', .25), ('spine01', .2)): P.axis(n, X, (-2.5 + 7 * b + .7 * br) * f); P.axis(n, Z, (-6 + 14 * b) * f); P.axis(n, Y, (3.5 - 3.5 * b) * f)
    for n, f in (('neck01', .25), ('neck02', .25), ('head', .5)): P.axis(n, X, (1 - 3 * b - .4 * br) * f); P.axis(n, Z, (-15 - 8 * b + 1.5 * math.sin(.8 * t)) * f); P.axis(n, Y, -2 * f)
    up = 1 - min(max(q, 0), 1); P.axis('clavicle.R', Y, 5 + 22 * up); P.axis('shoulder01.R', Y, 14 * up); pose.up(); s = P.head('upperarm01.R'); a = 82 - 114 * q; d = Vector((-.24 - .06 * up, -math.cos(R(a)), math.sin(R(a)))).normalized(); r = .535 - .015 * up; w = s + d * r; n = d.cross(Vector((1, 0, 0))).normalized(); n = -n if n.z > 0 and q > .5 else n; pn = Vector((math.cos(R(PALM)) * up + .15 * (1 - up), -math.sin(R(PALM)) * up, -.95 * (1 - up) - .12)).normalized()
    miss = P.limb('upperarm01.R', 'lowerarm01.R', 'wrist.R', w, s + d * .3 + Vector((-.6, .25, -.35))); P.hand('R', d + Vector((.10, 0, .10 * (1 - up))), pn)
    for f, c in ((2, (4, 7, 4)), (3, (6, 9, 5)), (4, (9, 11, 6)), (5, (13, 14, 8))): P.curl('R', f, c, {2: -4, 3: -1, 4: 2, 5: 6}[f])
    t_ = Vector((.235, -.115, 1.025)); P.limb('upperarm01.L', 'lowerarm01.L', 'wrist.L', t_, (.75, .55, 1.15)); P.hand('L', (-.55, -.45, -.60), (-.35, .85, -.2)); [P.curl('L', f, (34, 40, 22)) for f in (2, 3, 4, 5)]; pose.up(); return miss
def main():
    t0 = time.time(); C = men.MEN[WHO]; global LAST, take; (LAST, take) = (FIRST + 1, sit) if WHO == 'mah4' else (LAST, take); common.reset(); sc = bpy.context.scene; v = mh.shape(**C['shape']); b, L = body.make(v, common.plain('clay', (.45, .3, .22))); arm, W = body.armature(v); body.bind(b, arm, W); P = pose.Poser(arm); F0, F2 = 1, PRE + LAST - FIRST + 1; sc.frame_start, sc.frame_end = F0, F2; film = lambda f: (FIRST + f - 1 - PRE) / 24; m = []; key = Keys(); tw = []; h0 = P.hand; P.hand = lambda S_, *a, **b_: (lambda r: (tw.append(r[0]) if S_ == 'R' else None, r)[1])(h0(S_, *a, **b_))
    for f in [1] + list(range(24, F2 + 1)): m.append(take(P, L, film(max(f, PRE - 20)))); key(arm, f)
    print('poses', round(time.time() - t0), 'miss', max(m), 'largest turns', key.most(), 'twist', [round(x) for x in tw[::6]], flush=True)
    if os.environ.get('POSES'): return
    top, zw = cloth.coat_top(v, arm, W, C['coat']); sk = cloth.skirt(v, arm, zw, C['skirt']); tr = cloth.trousers(v, arm, W, C['trousers']); sc.frame_set(1); b.modifiers.new('hit', 'COLLISION'); b.collision.thickness_outer = .004; b.collision.cloth_friction = 6; lc = cloth.legs(v, arm, W, .034); lc.modifiers.new('hit', 'COLLISION'); lc.collision.thickness_outer = .003; cb, cl = bpy.data.collections.new('hit_body'), bpy.data.collections.new('hit_legs'); cb.objects.link(b); cl.objects.link(lc); s = cloth.cloth_mod; mods = [(top, s(top, rest='rest')), (tr, s(tr, rest='rest')), (sk, s(sk, air=2.))]
    wd = common.link(bpy.data.objects.new('wind', None)); wd.rotation_euler = (math.radians(90), 0, math.radians(-25)); bpy.context.view_layer.objects.active = wd; wd.select_set(True); bpy.ops.object.forcefield_toggle(); wd.field.type = 'WIND'; wd.field.noise = 1.2; wd.field.strength = 1.3; wd.field.flow = .3
    for o, md in mods: md.point_cache.frame_start, md.point_cache.frame_end = F0, F2; md.collision_settings.collection = cl if o is sk else cb
    co = lambda o, dg: (lambda e: (lambda a: (e.data.vertices.foreach_get('co', a), a.reshape(-1, 3))[1])(np.zeros(len(e.data.vertices) * 3, 'f')))(o.evaluated_get(dg)); K = {k: [] for k in ('body', 'coat', 'skirt', 'trousers', 'bones')}; end = int(os.environ.get('END', F2)); keep = min(PRE + 1, end)
    for f in range(F0, end + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        if f >= keep: [K[k].append(co(o, dg)) for k, o in (('body', b), ('coat', top), ('skirt', sk), ('trousers', tr))]; K['bones'].append(np.array([p.matrix @ p.bone.matrix_local.inverted() for p in arm.pose.bones], 'f'))
        if f == keep:
            for o in (b, top, sk, tr):
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); common.link(bpy.data.objects.new('fin_' + o.name, me))
                if o is not b: r = np.zeros(len(o.data.vertices) * 3, 'f'); (o.data.shape_keys.key_blocks['rest'].data if o.data.shape_keys else o.data.vertices).foreach_get('co', r); me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', r)
            hd = arm.pose.bones['head']; M = hd.matrix @ hd.bone.matrix_local.inverted(); at = lambda k_: pose.follow(arm, 'head', L[k_]); e_ = (at('leye') + at('reye')) / 2; fw = (M.to_3x3() @ Vector((0, -1, 0))).normalized(); sc['info'] = json.dumps(dict(G=dict(eye=list(e_), face=list(fw), x=e_.x, z=e_.z, yb=0, gaze=list(e_ + fw * 40 + Vector((0, 0, -2.5)))), zw=zw, who=WHO, head=[list(r) for r in M], L={k_: (x.tolist() if hasattr(x, 'tolist') else float(x)) for k_, x in L.items()})); sc['bones'] = json.dumps({p.name: [list(p.head), list(p.tail)] for p in arm.pose.bones})
        if f % 10 == 0: print('frame', f, round(time.time() - t0), 's', flush=True)
    np.savez(common.TMP + WHO + '.npz', first=FIRST + keep - PRE - 1, names=np.array([p.name for p in arm.pose.bones]), G=np.eye(4), **{k: np.array(x, 'f') for k, x in K.items()}, faces_body=np.array([list(p.vertices) for p in b.data.polygons])); sc.frame_set(keep); arm.animation_data_clear(); b.animation_data_clear()
    for o in (b, top, sk, tr, arm, lc): o.hide_render = o.hide_viewport = True
    bpy.data.objects.remove(wd); bpy.ops.wm.save_as_mainfile(filepath=common.TMP + WHO + '_1.blend', compress=False); print('done', round(time.time() - t0))
if __name__ == '__main__': main()
