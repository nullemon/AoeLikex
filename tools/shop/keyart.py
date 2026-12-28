"""The great picture for the shops: the war elephant and the riders of the opening film, together in one land, with the host behind them.

    python3 tools/shop/keyart.py <out.png>
        RES=3840x1240 SAMPLES=64   size and light samples
        EYE=9,-9,1.1 TO=1,0,2.2 LENS=50 FOCUS=12      the camera
        SUN=-40,12 EXPOSURE=-.4   bearing (0 is where they ride to, -90 is behind the camera) and height of the sun
        BULL=20 HORSE=30          picture of the film the elephant and the riders are taken from
        RIDE=x,y                  where the first rider is; ONLY=0,1,2 which riders; LEAN=1 without the host and the country (drafts)
Needs <CAST> as the opening film does.
"""
import sys, os
if len(sys.argv) < 2: sys.exit(__doc__)
out = os.path.abspath(sys.argv[1]); E = os.environ; num = lambda k, d: tuple(float(v) for v in E.get(k, d).split(','))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender')); BULL = int(E.get('BULL', 20)); tmp = out + '.work'; sys.argv = ['opening_film', 'draw', tmp, 'elephant', str(BULL)]
import opening_film as FM, numpy as np, bpy
from opening_elephant import V3
SUN = num('SUN', '-40,12'); w, h = (int(v) for v in E.get('RES', '960x310').split('x'))
real_scene, real_shoot, real_country = FM.scene, FM.shoot, FM.country


def scene(**k):
    k['sun'] = SUN; s, cam = real_scene(**k); s.render.resolution_x, s.render.resolution_y = w, h; s.render.use_motion_blur = False; s.cycles.use_adaptive_sampling = True; return s, cam


def riders():
    import opening_army as OA, opening_land as LA, opening_dress as OD, opening_cloth as OC, tempfile
    f = int(E.get('HORSE', 30)); K = FM.unpack('horses'); old = set(bpy.data.objects); M = OD.stuffs(LA.stuffs()); R_ = FM.riders(K); only = [int(v) for v in E.get('ONLY', ','.join(map(str, range(len(R_))))).split(',')]
    uv = FM.rider_uv(); P = []; t = f / FM.FPS
    for i, (_, _, _, _, fl) in enumerate(FM.HORSES):
        if i not in only: continue
        FM_ = LA.Troupe(R_[i], M, 'rider'); FM_.to(f); r = R_[i]
        if fl is not None:
            q = K['flag%d' % i].astype(float); m = FM.Mover(FM.flat_mesh('riderflag', q[0], OC.grid_faces(33, 21), LA.flag_plain('keyflag%d' % i, LA.FLAGS[fl][3], '#b98a3a'), dict(at=np.c_[uv, 0 * uv[:, :1]]))); m.to(q[f] + r.tip(f) - [0, 0, r.pole], q[f + 1] + r.tip(f + 1) - [0, 0, r.pole])
        for leg, u in r.gait.land.items():
            for n in range(-8, 10):
                s = r.gait.t0 + (n + u) * r.gait.T
                if t - 3 < s < t + .1: a = r.gait.foot(leg, s + .03)[0]; P.append((s, a[0], a[1], .42, .8)); P.append((s + .15, a[0] - .1, a[1], .30, -1.4))
    lead = R_[only[0]]; x0 = FM.gait_of(only[0]).x0 + FM.gait_of(only[0]).v * t; X = min(p[1] for p in P), max(p[1] for p in P)
    du = FM.Dust(P, FM.WIND, ((X[0] - 1, -2.5, -.2), (X[1] + 3, 14, 4.)), cell=.16, seed=8, grains=330, dens=.55, grow=1.5, tint='#cfbda2'); du.to(t, out + '.ride.vdb')
    rx, ry = num('RIDE', '-6,-3'); y0 = FM.HORSES[only[0]][2]; print('first rider at', x0, y0, flush=True)
    for o in set(bpy.data.objects) - old: o.location.x += rx - x0; o.location.y += ry - y0


def shoot(p):
    s = bpy.context.scene; cam = s.camera; print('elephant stands', flush=True); riders() if E.get('ONLY') != '-' else None; cam.animation_data_clear(); eye, to = V3(*num('EYE', '9,-9,1.1')), V3(*num('TO', '1,0,2.2'))
    from mathutils import Matrix
    cam.matrix_world = Matrix(FM.look(eye, to).tolist()); cam.rotation_mode = 'XYZ'; cam.data.lens = num('LENS', '50')[0]; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.dof.focus_distance = num('FOCUS', '12')[0]; cam.data.dof.aperture_fstop = num('STOP', '6')[0]
    s.render.resolution_x, s.render.resolution_y = w, h; bpy.context.view_layer.update(); s.render.filepath = out + '.part.png'
    if E.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=E['SAVE'], compress=False); print('saved', flush=True); os._exit(0)
    bpy.ops.render.render(write_still=True); os.replace(out + '.part.png', out); open(p, 'wb').close()


FM.scene, FM.shoot = scene, shoot; FM.country = lambda LA, sun, C0, **k: real_country(LA, SUN, V3(*num('EYE', '9,-9,1.1'))[:2], wide=20., **k)
os.makedirs(FM.CAST, exist_ok=True); FM.draw('elephant', [BULL])
for q in (out + '.ride.vdb', os.path.join(tmp, 'elephant', '%04d.png' % BULL)):
    if os.path.exists(q): os.remove(q)
