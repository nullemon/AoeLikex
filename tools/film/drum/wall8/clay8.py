"""Grey, small, fast clip of scene 8 to judge blows, stones and steps (no dust, no grass): python clay8.py <out> <first> <last> [step]"""
import sys, os, time, math
out, a, b = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; sys.argv = ['film_wall.py', 'draw', out, 'x', '0']
from film_wall import *
import bpy, newmen, watch, giant8
os.makedirs(out, exist_ok=True); xw = 0.; FR = [f for f in range(a, b + 1, st) if not os.path.exists(os.path.join(out, '%04d.png' % (f + 12)))]
if not FR: sys.exit()
s, cam = scene(sun=(172., 15.), exposure=-.2, clouds=.3, cloudseed=4., power=30.); M = LA.stuffs(); OD.stuffs(M); t0 = time.time()
gm = lambda n, c, met=0., ro=.8: plain(n, c, ro); stone = gm('cl stone', '#b39a78'); dark = gm('cl back', '#7a6650'); man = gm('cl man', '#5f6a80'); floor = gm('cl floor', '#8f8468')
def paint(o, m): o.data.materials.clear(); o.data.materials.append(m)
flat_mesh('floor', np.array([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], float), np.array([(0, 1, 2, 3)]), floor, smooth=False)
n1, n2, nn = int(ST['nfr']), int(ST['ncore']), TT.shape[1]; heap('skin', 'in', stone, xw); od = np.hypot(ST['orig_c'][:, 1] - .1, ST['orig_c'][:, 2] - HZ); brk = np.where(od < 1.9, BLOW[0], np.where(od < 4.2, BLOW[1], BLOW[2])); whole = [(heap('whole%d' % q, 'orig', stone, xw + .008, np.flatnonzero(brk == q))[0], q) for q in BLOW if (brk == q).any()]; fpid = ST['fr_pid']; heap('outer', 'out', dark, xw); heap('cst', 'stc', dark, xw); mv = []
for kk, x, y in (('fr', 0, n1), ('core', n1, n1 + n2), ('spl', n1 + n2, nn)): o, V = heap('m' + kk, kk, stone if kk == 'fr' else dark, 0.); mv.append((o, V, x, y))
mort = gm('cl mortar', '#5c4d38'); y_m, z_m = np.meshgrid(np.arange(-11, 11.01, .10), np.arange(0, 9.3, .10), indexing='ij'); q_m = np.stack([0 * y_m - .09, y_m, z_m], -1); F_m = __import__('opening_cloth').grid_faces(*y_m.shape); mid = q_m.reshape(-1, 3)[F_m].mean(1); gone = np.abs(mid[:, 1] - .1) - 2.55 - .055 * mid[:, 2] < .25; hl = (mid[:, 2] > HZ - 2.75) & (mid[:, 2] < HZ + 1.0) & (np.abs(mid[:, 1] - .1) < 1.15)
fill = [(flat_mesh('mort%d' % i, q_m, F_m[k], mort), a_, b_) for i, (k, a_, b_) in enumerate(((~gone, -99, 999), (gone & ~hl, -99, BLOW[2] + 3), (hl, -99, BLOW[1] + 1)))]      # old mortar closes the joints: no light comes through them
he = giant8.Shown(OS, M, xw, fine=.016)
for o in bpy.data.objects:
    for m in list(getattr(o, 'modifiers', [])):
        if m.type == 'SUBSURF': o.modifiers.remove(m)
men = {}
for w_, C in watch.MEN.items():
    A_ = C['act']; x_, y_, phi = A_['place'][:3]
    if w_ in ('a1', 'a3'): continue
    if A_['kind'] == 'come': x_ -= A_['v'] * 57 / FPS; y_ += .32 if y_ > 0 else -.32; y_ += .16 * (y_ > 0) - .3; x_ -= 3.2
    try: men[w_] = (A_['kind'], newmen.Moving(w_, np.array(move((xw + x_, y_, .012)) @ rot('z', phi + 90))))
    except Exception as e: print('man', w_, e)
    else: __import__('men8').mend(men[w_][1], w_)
for k_, mn in men.values():
    for o in [o for o in mn.c.all_objects if o]:
        if o.type == 'CURVES': o.hide_render = True
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 640, 360, 100; c = s.cycles; c.device = 'CPU'; c.samples = 10; c.use_denoising = True; c.max_bounces = 2; c.diffuse_bounces = 1; s.render.use_persistent_data = False; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('CPU', 5)); s.render.use_motion_blur = False; cam.data.lens = 28; cam.data.dof.use_dof = False; s.view_settings.look = 'None'; print('built', round(time.time() - t0), 's', flush=True)
for f in FR:
    t1 = time.time(); q = track(f)
    q = q.copy(); q[__import__('builtins').__dict__.get('ODD8', ODD), 2] -= 60.      # those that the film leaves out
    for o, q_ in whole: o.hide_render = f >= q_
    for o, a_, b_ in fill: o.hide_render = not a_ <= f < b_
    for o, V, x, y in mv: P = (np.einsum('nij,nmj->nmi', quat(q[x:y, 3:]), V) + q[x:y, None, :3] + [xw, 0, 0]); o.data.vertices.foreach_set('co', P.reshape(-1).astype(np.float32)); o.data.update()
    he.to(f); show = f >= 31
    for o in list(he.e.children_recursive) + [o for m in (he.crew,) for o in m.ob]: o.hide_render = not show
    for w_, (kd, mn) in men.items():
        on = f < 67 if kd == 'watch' else f >= 53
        if on: mn.to(f)
        for o in [o for o in mn.c.all_objects if o]:
            if o.type != 'CURVES': o.hide_render = not on
    at, to = eye_way(f, xw); rail(cam, (look(at, to),) * 2); s.frame_set(1); s.render.filepath = os.path.join(out, '%04d.png' % (f + 12)); bpy.ops.render.render(write_still=True); print('grey', f, round(time.time() - t1, 1), 's', flush=True)
os._exit(0)
