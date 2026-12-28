"""The night of lamps: renders stone, men and cloth of the shot (light of every lamp in it, but not the flames themselves: post3.py paints those, the sky, smoke and glow).
    W=960 SAMPLES=32 python3 film3.py <outdir> 0-159      -> <outdir>/0000.exr (light) and 0000.npy (distance)"""
import sys, os
A = sys.argv[1:]; sys.argv = sys.argv[:1]
from body import *
import body as BO
from opening_film import scene, by_hand, SAMPLES, W, H
import bpy, time, OpenEXR
from mathutils import Matrix
from opening_army import tube
SECONDS, FPS_ = 6.67, 24; PSI = -81.; MAN = move((.05, .10, .0)) @ rot('z', PSI); LENS = 28.
HERO = (MAN @ np.array([.40, -.37, 1.25, 1]))[:3]            # the fire bowl
def e5(t, a, b): q = min(1, max(0, (t - a) / (b - a))); return q * q * q * (q * (6 * q - 15) + 10)
CEN = (MAN @ np.array([.145, 0, 1.500, 1]))[:3]
def eye(t):
    q = .035 * min(t, 6) / 1.2 * (1 - e5(t, .8, 4)) + e5(t, .55, 6.1); d = .98 * math.exp(q * math.log(12.4 / .98)); far = (d - .98) / 11.4; yaw = R(1. + 14. * far ** .8); p = CEN + V3(-math.cos(yaw) * d, -math.sin(yaw) * d, .07 + 3.55 * far ** .85); w = 1 - math.exp(-(d - .98) / 2.6)
    a0 = CEN - p; a0 /= np.linalg.norm(a0); pt = R(-1.6 - 2.5 * far); a1 = V3(math.cos(R(5.5)) * math.cos(pt), math.sin(R(5.5)) * math.cos(pt), math.sin(pt)); a = a0 * (1 - w) + a1 * w; return look(p, p + 30 * a), d
def fire_power(t): b = t - BO.BLOW - .06; shake = math.exp(-b / .9) * (.55 + .45 * math.sin(2 * math.pi * 11 * b)) if b > 0 else 0; return min(1, t / .10) * (1 + 1.1 * math.exp(-((t - .20) / .15) ** 2)) * (1 + .07 * math.sin(31 * t) + .05 * math.sin(53 * t + 1)) * (1 - .45 * shake)
def stone(name, w=.78, h=.36, joints=True):
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); f, g = n.noise(p, 4.5, 8, .66), n.noise(p, 34., 5, .62); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .3, .7, .55, 1.22), n.map(g, .3, .7, .82, 1.14))); hh = n.f('ADD', n.f('MULTIPLY', f, .030), n.f('MULTIPLY', g, .0060))
    if joints:
        b = n.node('TexBrick', n.v('ADD', n.attr('at'), n.v('SCALE', n.noise(p, .9, 3, out=1), .045))); q = b.node; [n.put(v, q.inputs[k]) for k, v in dict(Color1=(.0, .0, .0), Color2=(1., 1., 1.), Mortar=(.5, .5, .5), Scale=1.).items()]; q.inputs['Brick Width'].default_value = w; q.inputs['Row Height'].default_value = h; q.inputs['Mortar Size'].default_value = .009; q.inputs['Mortar Smooth'].default_value = .5; hh = n.f('SUBTRACT', hh, n.f('MULTIPLY', q.outputs[1], .045)); base = n.mix(n.f('MULTIPLY', q.outputs[1], .85), n.v('SCALE', base, n.map(n.node('RGBToBW', b), 0, 1, .70, 1.25)), '#17110d')
    return n.set(Base_Color=base, Roughness=n.map(g, .3, .7, .62, .9), Specular_IOR_Level=.35, Normal=n.bump(hh, 1., 1.))
TIMES = []
def lit(name, scale=.6, gain=1.5):
    """Far stone, cloth, men: their colour, and the light of the lamps as it was worked out for each point."""
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); f = n.noise(p, scale, 6, .66); base = n.v('SCALE', c, n.map(f, .3, .7, .62, 1.2)); t = n.node('Value'); TIMES.append(t.node); u = n.f('SUBTRACT', t, n.attr('T', False)); on = n.map(u, 0., .30, 0., 1., 'SMOOTHSTEP'); fl = n.f('ADD', 1., n.f('MULTIPLY', .45, n.map(n.f('ABSOLUTE', n.f('SUBTRACT', u, .22)), 0., .20, 1., 0.))); wob = n.f('ADD', 1., n.f('MULTIPLY', .07, n.f('SINE', n.f('ADD', n.f('MULTIPLY', t, 23.), n.f('MULTIPLY', n.attr('T', False), 400.)))))
    e = n.node('Emission', n.v('MULTIPLY', base, (1., .50, .19)), n.f('MULTIPLY', n.f('MULTIPLY', n.f('MULTIPLY', n.attr('E', False), on), n.f('MULTIPLY', fl, wob)), gain)); n.set(Base_Color=base, Roughness=.95, Specular_IOR_Level=.15); a = n.node('AddShader', None, None); n.L.new(n.b.outputs[0], a.node.inputs[0]); n.L.new(e, a.node.inputs[1]); n.L.new(a, n.o.inputs[0]); return n.m
def build():
    s, cam = scene(sun=(64., 10.), exposure=0., power=0.); c = s.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces, c.transmission_bounces = 3, 2, 2, 8, 2; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 0; c.adaptive_threshold = .03; s.render.film_transparent = True; s.render.motion_blur_shutter = .42; s.view_settings.use_white_balance = False
    bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); [s.world.node_tree.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value = (.22, .36, .80, 1)
    Z = np.load('world.npz'); st, fl = stone('blockwork', .56, .27), stone('slabs', joints=False); M = dict(bastion=st, drum=st, floor=fl, wallnear=lit('walln', 1.6, 4.), wallfar=lit('wallf', .8, 6.), faceL=lit('face', .7, 6.), land=lit('earth', .35, 6.), cliff=lit('rock', .25, 9.), fort=lit('fortstone', .30, 4.2), men=lit('menstuff', 4., 5.), tents=lit('canvas', 2., 9.), guards=lit('guardstuff', 7., 4.), windows=lit('window', 3., 5.)); M['faceR'] = M['faceL']
    for k, m in M.items():
        at = {q: Z[k + '_' + q].astype(np.float32) for q in ('E', 'T', 'at') if k + '_' + q in Z.files}; flat_mesh(k, Z[k + '_V'], Z[k + '_F'], m, at, dict(c=Z[k + '_c'].astype(np.float32)), smooth=k in ('land', 'men', 'guards', 'tents', 'bastion', 'floor', 'cliff', 'drum'))
    if not os.environ.get('NOTWIN'):      # a second, hidden copy of every still mesh: then Cycles keeps its tree of rays from picture to picture instead of growing it anew
        for o in [o for o in bpy.data.objects if o.type == 'MESH']: q = o.copy(); q.location = (0, 0, -900); q.scale = (.001,) * 3; s.collection.objects.link(q)
    w = Two(Watchman(MAN), Watchman(MAN, 'man_far.npz', .35)); Lp = Z['lamps']; V, F, k = [], [], 0
    def add(P, r, seg=8): nonlocal k; v, f = tube(np.array(P, float), r, seg); V.append(v); F.append(f + k); k += len(v)
    for x, y, z, q, _, _, kind in Lp:
        if kind == 0:
            for a in np.arange(5) * 1.2566: add([(x + .03 * math.cos(a), y + .03 * math.sin(a), z - .12), (x + .17 * math.cos(a), y + .17 * math.sin(a), z + .02), (x + .20 * math.cos(a), y + .20 * math.sin(a), z + .17)], .011, 5)
            add([(x + .195 * math.cos(a), y + .195 * math.sin(a), z + .13) for a in np.linspace(0, 6.2832, 13)], .012, 5); add([(x, y, z - .55), (x, y, z - .08)], .022, 6)
        elif kind == 2: add([(x, y, z - 1.4), (x, y, z + .05)], [.018, .03], 5)
    x, y, z = HERO      # the bowl of the watchman: beaten iron on three legs
    v, f = tube([(x, y, z + h) for h in (-.075, -.070, -.045, -.005, .035, .040, .030, -.01, -.035)], [.002, .05, .098, .135, .150, .143, .138, .115, .002], 40); V.append(v); F.append(f + k); k += len(v); a = np.linspace(0, 6.2832, 41); add(np.stack([x + .148 * np.cos(a), y + .148 * np.sin(a), 0 * a + z + .037], 1), .0075, 8)
    for a in (.4, 2.5, 4.6): add([(x + .125 * math.cos(a), y + .125 * math.sin(a), z - .012), (x + .05 * math.cos(a), y + .05 * math.sin(a), z - .40), (x + .30 * math.cos(a), y + .30 * math.sin(a), .0)], .011, 8)
    n = Mat('iron'); p = n.node('NewGeometry', out=0); g = n.noise(p, 60., 5, .65); flat_mesh('ironwork', np.concatenate(V), np.concatenate(F), n.set(Base_Color=n.mix(g, '#15110f', '#3a2a20'), Roughness=n.map(g, .3, .7, .38, .7), Metallic=.6, Normal=n.bump(g, .002, 1.)))
    g = np.random.RandomState(3); V, F = [], []; k = 0      # coals
    for i in range(70): a, r = g.uniform(0, 6.28), .118 * g.uniform(0, 1) ** .5; c = V3(x + r * math.cos(a), y + r * math.sin(a), z + .012 + .03 * g.rand() * (1 - r / .13)); q = np.array([(a_, b_, c_) for a_ in (-1, 1) for b_ in (-1, 1) for c_ in (-1, 1)]) * g.uniform(.008, .019, 3); q = q @ np.linalg.qr(g.normal(size=(3, 3)))[0]; V.append(q + c); F.append(np.array(((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))) + k); k += 8
    n = Mat('coal'); p = n.node('NewGeometry', out=0); g_ = n.noise(p, 45., 4); em = n.map(g_, .42, .62); coal = n.set(Base_Color='#0c0908', Roughness=.9, Emission_Color=(1., .16, .02), Emission_Strength=n.f('MULTIPLY', em, 3.)); flat_mesh('coals', np.concatenate(V), np.concatenate(F), coal, smooth=False)
    def light(p, size): l = bpy.data.lights.new('fire', 'POINT'); l.color = (1., .56, .25); l.shadow_soft_size = size; l.energy = 0; o = bpy.data.objects.new('fire', l); o.location = p; s.collection.objects.link(o); return l
    T = [(light(HERO + V3(0, 0, h), .07), k_) for h, k_ in ((.13, .5), (.30, .5), (1.25, 0.))]; NL = [(light((x, y, z + .28), .12), tt) for x, y, z, _, _, tt, kind in Lp if kind == 0][:6]
    m = bpy.data.lights.new('moon', 'SUN'); m.color = (.62, .76, 1.); m.angle = R(1.5); mo = bpy.data.objects.new('moon', m); s.collection.objects.link(mo); d = V3(-.35, .80, .62); mo.matrix_world = Matrix(look(d, (0, 0, 0)).tolist())
    cam.data.lens = LENS; cam.data.dof.use_dof = True; s.view_layers[0].use_pass_z = True; i = s.render.image_settings
    try: i.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_mode = 'RGBA'; i.color_depth = '32'; i.exr_codec = 'NONE'; return s, cam, w, T, NL, m, bg
class Two:
    """The fine figure for the near view, the lighter one as soon as he is farther off."""
    def __init__(s, a, b): s.a, s.b = a, b
    def to(s, f, d):
        near = d < 4.2
        for q, on in ((s.a, near), (s.b, not near)):
            for o in [m.o for m, *_ in q.L] + [q.ho]: o.hide_render = not on
        (s.a if near else s.b).to(f)
def draw(out, frames):
    s, cam, w, T, NL, moon, bg = build(); os.makedirs(out, exist_ok=True); print('all built', flush=True)
    fcntl = __import__('fcntl') if os.environ.get('LOCK') else None; LOCK = os.environ.get('LOCK') and open(os.environ['LOCK'], 'w'); done = 0      # with LOCK the turn at the machine is given back after every few pictures, the scene stays ready
    LOCK and fcntl.flock(LOCK, fcntl.LOCK_EX)
    for f in frames:
        p = os.path.join(out, '%04d' % f)
        if os.path.exists(p + '.npy'): continue
        if LOCK and done and done % 8 == 0: fcntl.flock(LOCK, fcntl.LOCK_UN); time.sleep(3); fcntl.flock(LOCK, fcntl.LOCK_EX)
        done += 1
        t0 = time.time(); t = f / FPS_; (a, d), (b, _) = eye(t), eye(t + 1 / FPS_); rail(cam, (a, b)); w.to(f, d); cam.data.dof.focus_distance = max(.75, d - .10); cam.data.dof.aperture_fstop = 2.6 + 3. * (d - 1); up = e5(t, 1.0, 3.6)
        for l, k in T: l.energy = 17. * k * fire_power(t) * (1 - .45 * up) if k else 75. * up * fire_power(t)
        for l, tt in NL: u = t - tt; l.energy = 62 * min(1, max(0, u / .2)) * (1 + .5 * math.exp(-((u - .2) / .12) ** 2)) * (1 + .08 * math.sin(29 * t + tt * 99))
        moon.energy = .012 + .24 * up; bg.inputs[1].default_value = .0035 + .050 * up
        for q in TIMES: q.outputs[0].default_value = t
        s.frame_set(1); s.cycles.seed = f; s.render.filepath = p + '.part.exr'; bpy.ops.render.render(write_still=True); E = {k: v for q in OpenEXR.File(p + '.part.exr', separate_channels=True).parts for k, v in q.channels.items()}; g = lambda q: next(E[k].pixels for k in E if k.endswith(q)); I = np.stack([g('Combined.' + q) for q in 'RGBA'], -1)
        try: Dp = next(E[k].pixels for k in E if 'Depth' in k or k.endswith('.V') or k == 'Z' or k.endswith('.Z'))
        except StopIteration: print(list(E)); raise
        OpenEXR.File({'compression': OpenEXR.DWAA_COMPRESSION, 'type': OpenEXR.scanlineimage, 'dwaCompressionLevel': 20.}, {'RGBA': I.astype(np.float16)}).write(p + '.exr'); np.save(p + '.npy', np.minimum(Dp, 9e3).astype(np.float16)); os.remove(p + '.part.exr'); print('picture', f, round(time.time() - t0, 1), 's', flush=True)
if __name__ == '__main__':
    L = []
    for q in A[1].split(','): a, _, z = q.partition('-'); r = (z or a).split('/'); L += range(int(a), int(r[0]) + 1, int(r[1]) if len(r) > 1 else 1)
    draw(A[0], L)
