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
SECONDS, FPS_ = 8.5, 24; PSI = -85.; MAN = move((.05, .10, .0)) @ rot('z', PSI); LENS = 24.5
HERO = (MAN @ np.array([.87, -.22, 1.05, 1]))[:3]            # the fire bowl
def e5(t, a, b): q = min(1, max(0, (t - a) / (b - a))); return q * q * q * (q * (6 * q - 15) + 10)
CEN = (MAN @ np.array([.28, 0, 1.45, 1]))[:3]
def eye(t):
    q = .035 * min(t, 6) / 1.2 * (1 - e5(t, .8, 4)) + e5(t, .50, 5.9); d = 1.14 * math.exp(q * math.log(17.0 / 1.14)); far = (d - 1.14) / 15.86; yaw = R(1. + 14. * far ** .8); p = CEN + V3(-math.cos(yaw) * d, -math.sin(yaw) * d, .07 + 4.35 * far ** .85); w = 1 - math.exp(-(d - 1.14) / 2.6)
    a0 = CEN - p; a0 /= np.linalg.norm(a0); pt = R(-1.6 + 3.8 * far); a1 = V3(math.cos(R(5.5)) * math.cos(pt), math.sin(R(5.5)) * math.cos(pt), math.sin(pt)); a = a0 * (1 - w) + a1 * w; return look(p, p + 30 * a), d
def fire_power(t): b = t - BO.BLOW - .06; shake = math.exp(-b / .9) * (.75 + .25 * math.sin(2 * math.pi * 2.2 * b)) * min(1, b / .25) if b > 0 else 0; return e5(t, -.12, .55) * (1 + .12 * math.exp(-((t - .50) / .25) ** 2)) * (1 + .035 * math.sin(8.3 * t) + .020 * math.sin(14.1 * t + 1)) * (1 - .22 * shake)
def stone(name, w=.78, h=.36, joints=True):
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); f, g = n.noise(p, 4.5, 8, .66), n.noise(p, 34., 5, .62); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .3, .7, .55, 1.22), n.map(g, .3, .7, .82, 1.14))); hh = n.f('ADD', n.f('MULTIPLY', f, .030), n.f('MULTIPLY', g, .0060))
    if joints:
        b = n.node('TexBrick', n.v('ADD', n.attr('at'), n.v('SCALE', n.noise(p, .9, 3, out=1), .045))); q = b.node; [n.put(v, q.inputs[k]) for k, v in dict(Color1=(.0, .0, .0), Color2=(1., 1., 1.), Mortar=(.5, .5, .5), Scale=1.).items()]; q.inputs['Brick Width'].default_value = w; q.inputs['Row Height'].default_value = h; q.inputs['Mortar Size'].default_value = .0065; q.inputs['Mortar Smooth'].default_value = .5; flat = n.map(n.f('ABSOLUTE', n.node('SeparateXYZ', n.node('NewGeometry', out=3), out=2)), .25, .6, 1., 0.); jt = n.f('MULTIPLY', q.outputs[1], flat); hh = n.f('SUBTRACT', hh, n.f('MULTIPLY', jt, .030)); base = n.mix(n.f('MULTIPLY', jt, n.map(f, .35, .65, .35, .75)), n.v('SCALE', base, n.map(n.node('RGBToBW', b), 0, 1, .70, 1.25)), '#2a2018')
    return n.set(Base_Color=base, Roughness=n.map(g, .3, .7, .62, .9), Specular_IOR_Level=.35, Normal=n.bump(hh, 1., 1.))
def clock(t):
    """The time goes into the colour of each object, not into the materials: then the shapes need not be built anew for every picture."""
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.location.z > -800: o.color = (t / 10., 0, 0, 1)
def lit(name, scale=.6, gain=1.5, course=None, bump=0., corner=0., streak=0.):
    """Far stone, cloth, men: their colour, and the light of the lamps as it was worked out for each point."""
    n = Mat(name); p = n.node('NewGeometry', out=0); c = n.col('c'); f = n.noise(p, scale, 6, .66); base = n.v('SCALE', c, n.map(f, .3, .7, .62, 1.2)); hh = f
    if streak: base = n.v('SCALE', base, n.map(n.noise(n.v('MULTIPLY', p, (1.6, 1.6, .16)), 1., 5, .6), .34, .62, 1. - streak, 1.10)); base = n.v('SCALE', base, n.map(n.noise(p, 3.1, 4, .6), .3, .7, .86, 1.12))
    if course:
        b = n.node('TexBrick', n.attr('at')); q = b.node; [n.put(v, q.inputs[k]) for k, v in dict(Color1=(.0, .0, .0), Color2=(1., 1., 1.), Mortar=(.5, .5, .5), Scale=1.).items()]; q.inputs['Brick Width'].default_value = course[0]; q.inputs['Row Height'].default_value = course[1]; q.inputs['Mortar Size'].default_value = course[2]; q.inputs['Mortar Smooth'].default_value = .6; jt = n.f('MULTIPLY', q.outputs[1], n.map(n.f('ABSOLUTE', n.node('SeparateXYZ', n.node('NewGeometry', out=3), out=2)), .3, .7, 1., 0.)); hh = n.f('SUBTRACT', hh, n.f('MULTIPLY', jt, .5)); base = n.mix(n.f('MULTIPLY', jt, .55), n.v('SCALE', base, n.map(n.node('RGBToBW', b), 0, 1, .74, 1.20)), '#2a2018')
    oi = n.N.new('ShaderNodeObjectInfo'); t = n.f('MULTIPLY', n.node('SeparateXYZ', oi.outputs['Color']), 10.); u = n.f('SUBTRACT', t, n.attr('T', False)); on = n.map(u, 0., .30, 0., 1., 'SMOOTHSTEP'); fl = n.f('ADD', 1., n.f('MULTIPLY', .45, n.map(n.f('ABSOLUTE', n.f('SUBTRACT', u, .22)), 0., .20, 1., 0.))); wob = n.f('ADD', 1., n.f('MULTIPLY', .045, n.f('SINE', n.f('ADD', n.f('MULTIPLY', t, 9.), n.f('MULTIPLY', n.attr('T', False), 400.)))))
    if corner: ao = n.N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = corner; ao.samples = 4; base = n.v('SCALE', base, n.map(ao.outputs[1], .15, .95, .22, 1.08))
    e = n.node('Emission', n.v('MULTIPLY', base, (1., .50, .19)), n.f('MULTIPLY', n.f('MULTIPLY', n.f('MULTIPLY', n.attr('E', False), on), n.f('MULTIPLY', fl, wob)), gain)); n.set(Base_Color=base, Roughness=.95, Specular_IOR_Level=.15, **(dict(Normal=n.bump(n.f('ADD', hh, n.f('MULTIPLY', n.noise(p, scale * 5, 5, .65), .35)), bump, 1.)) if bump else {})); a = n.node('AddShader', None, None); n.L.new(n.b.outputs[0], a.node.inputs[0]); n.L.new(e, a.node.inputs[1]); n.L.new(a, n.o.inputs[0]); return n.m
def card(s):
    """GPU=1 draws on the graphics card (one thread at a time: station/openings.md); without it the processor does it, THREADS of it."""
    if os.environ.get('GPU', '0') != '1': s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 12)); return
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'; s.cycles.denoising_use_gpu = True; print('card', [d.name for d in p.devices if d.use], flush=True)
def build():
    s, cam = scene(sun=(64., 10.), exposure=0., power=0.); card(s); c = s.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces, c.transmission_bounces = 3, 2, 2, 8, 2; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 0; c.adaptive_threshold = .03; s.render.film_transparent = True; s.render.motion_blur_shutter = .42; s.view_settings.use_white_balance = False
    bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND'); [s.world.node_tree.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value = (.22, .36, .80, 1)
    Z = np.load('world.npz'); st, fl = stone('blockwork', .56, .27), stone('slabs', joints=False); M = dict(bastion=st, drum=st, floor=fl, wallnear=lit('walln', 1.6, 4., (.58, .27, .008), .10), wallfar=lit('wallf', .8, 6., (.9, .40, .014)), faceL=lit('face', .7, 6., (.95, .42, .012), .2), land=lit('earth', .35, 6., bump=.9), cliff=lit('rock', .25, 9., bump=.9), fort=lit('fortstone', .30, 7.2, corner=2.6, streak=.34), stones=lit('boulder', 1.4, 8., bump=.3), leaves=lit('leaf', 1.5, 7.), trunks=lit('bark', 3., 7.), men=lit('menstuff', 4., 5.), tents=lit('canvas', 2., 6.5), guards=lit('guardstuff', 7., 4.), windows=lit('window', 3., 5.)); M['faceR'] = M['faceL']
    if os.environ.get('LEAN'): M = {k: m for k, m in M.items() if k in ('bastion', 'floor')}      # only the man, to look at him quickly
    for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'      # they only show the light worked out before; as true lamps they would be a tree of eight million lights, ten seconds a picture
    for k, m in M.items():
        at = {q: Z[k + '_' + q].astype(np.float32) for q in ('E', 'T', 'at') if k + '_' + q in Z.files}; flat_mesh(k, Z[k + '_V'], Z[k + '_F'], m, at, dict(c=Z[k + '_c'].astype(np.float32)), smooth=k in ('land', 'men', 'guards', 'tents', 'bastion', 'floor', 'cliff', 'drum', 'stones', 'trunks'))
    if not os.environ.get('NOTWIN'):      # a second, hidden copy of every still mesh: then Cycles keeps its tree of rays from picture to picture instead of growing it anew
        for o in [o for o in bpy.data.objects if o.type == 'MESH']: q = o.copy(); q.location = (0, 0, -900); q.scale = (.001,) * 3; s.collection.objects.link(q)
    w = Two(Watchman(MAN), Watchman(MAN, 'man_far.npz', .35)); Lp = Z['lamps']; V, F, k = [], [], 0
    def add(P, r, seg=8): nonlocal k; v, f = tube(np.array(P, float), r, seg); V.append(v); F.append(f + k); k += len(v)
    for x, y, z, q, _, _, kind in Lp:
        if kind == 0:
            for a in np.arange(5) * 1.2566: add([(x + .03 * math.cos(a), y + .03 * math.sin(a), z - .12), (x + .17 * math.cos(a), y + .17 * math.sin(a), z + .02), (x + .20 * math.cos(a), y + .20 * math.sin(a), z + .17)], .011, 5)
            add([(x + .195 * math.cos(a), y + .195 * math.sin(a), z + .13) for a in np.linspace(0, 6.2832, 13)], .012, 5); add([(x, y, z - .55), (x, y, z - .08)], .034, 8)
        elif kind == 1 and q > .5: add([(x, y, z - 1.2), (x, y, z - .02)], [.035, .05], 5); add([(x, y, z - .16), (x, y, z - .02), (x, y, z + .05)], [.05, .17, .20], 7)
        elif kind == 1: add([(x, y, z - .14), (x, y, z - .04), (x, y, z + .02)], [.03, .11, .13], 6)
        elif kind == 2: add([(x, y, z - 1.4), (x, y, z + .05)], [.018, .03], 5)
    x, y, z = HERO      # the bowl of the watchman: beaten iron on three legs
    v, f = tube([(x, y, z + h) for h in (-.075, -.070, -.045, -.005, .035, .040, .030, -.01, -.035)], [.002, .05, .098, .135, .150, .143, .138, .115, .002], 40); V.append(v); F.append(f + k); k += len(v); a = np.linspace(0, 6.2832, 41); add(np.stack([x + .148 * np.cos(a), y + .148 * np.sin(a), 0 * a + z + .037], 1), .0075, 8)
    for a in (.4, 2.5, 4.6): add([(x + .125 * math.cos(a), y + .125 * math.sin(a), z - .012), (x + .05 * math.cos(a), y + .05 * math.sin(a), z - .40), (x + .30 * math.cos(a), y + .30 * math.sin(a), .0)], .011, 8)
    n = Mat('iron'); p = n.node('NewGeometry', out=0); g = n.noise(p, 60., 5, .65); flat_mesh('ironwork', np.concatenate(V), np.concatenate(F), n.set(Base_Color=n.mix(g, '#15110f', '#3a2a20'), Roughness=n.map(g, .3, .7, .38, .7), Metallic=.6, Normal=n.bump(g, .002, 1.)))
    g = np.random.RandomState(3); V, F = [], []; k = 0      # coals
    for i in range(70): a, r = g.uniform(0, 6.28), .118 * g.uniform(0, 1) ** .5; c = V3(x + r * math.cos(a), y + r * math.sin(a), z + .012 + .03 * g.rand() * (1 - r / .13)); q = np.array([(a_, b_, c_) for a_ in (-1, 1) for b_ in (-1, 1) for c_ in (-1, 1)]) * g.uniform(.008, .019, 3); q = q @ np.linalg.qr(g.normal(size=(3, 3)))[0]; V.append(q + c); F.append(np.array(((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))) + k); k += 8
    n = Mat('coal'); p = n.node('NewGeometry', out=0); g_ = n.noise(p, 45., 4); em = n.map(g_, .42, .62); coal = n.set(Base_Color='#0c0908', Roughness=.9, Emission_Color=(1., .16, .02), Emission_Strength=n.f('MULTIPLY', em, 3.)); flat_mesh('coals', np.concatenate(V), np.concatenate(F), coal, smooth=False)
    def light(p, size): l = bpy.data.lights.new('fire', 'POINT'); l.color = (1., .56, .25); l.shadow_soft_size = size * 1.6; l.energy = 0; o = bpy.data.objects.new('fire', l); o.location = p; s.collection.objects.link(o); return l
    T = [(light(HERO + (MAN[:3, :3] @ V3(0, -.34, 0) if k_ else 0) + V3(0, 0, h), .09), k_) for h, k_ in ((.13, .5), (.30, .5), (1.25, 0.))]; NL = [(light((x, y, z + .28), .12), tt) for x, y, z, _, _, tt, kind in Lp if kind == 0][:6]
    m = bpy.data.lights.new('moon', 'SUN'); m.color = (.62, .76, 1.); m.angle = R(1.5); mo = bpy.data.objects.new('moon', m); s.collection.objects.link(mo); d = V3(-.35, .80, .62); mo.matrix_world = Matrix(look(d, (0, 0, 0)).tolist())
    m2 = bpy.data.lights.new('moon2', 'SUN'); m2.color = (.50, .68, 1.); m2.angle = R(25); m2.specular_factor = 0; mo = bpy.data.objects.new('moon2', m2); s.collection.objects.link(mo); mo.matrix_world = Matrix(look(V3(-.55, -.75, .45), (0, 0, 0)).tolist())      # a breath of sky light on the side that the moon does not reach
    cam.data.lens = LENS; cam.data.dof.use_dof = True; s.view_layers[0].use_pass_z = True; i = s.render.image_settings
    try: i.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_mode = 'RGBA'; i.color_depth = '32'; i.exr_codec = 'NONE'; return s, cam, w, T, NL, m, bg
class Column:
    """The men who climb to the gate: they walk, each with his own step, past the torches on the way."""
    def __init__(s, Z):
        s.q, s.P, s.z, s.W = Z['way_d'], Z['way_p'], Z['way_z'], Z['way_men']; s.f = [(Z['walk%d_V' % i].astype(float), Z['walk%d_F' % i], Z['walk%d_c' % i].astype(np.float32), float(Z['walk%d_l' % i])) for i in range(10)]; Lp = Z['lamps']; s.T = Lp[(Lp[:, 6] == 2)]; F, C, k = [], [], 0
        for w in s.W: v, f, c, _ = s.f[int(w[2])]; F.append(f + k); C.append(np.clip(c * w[5], 0, 1)); k += v.shape[1]
        s.V = [s.points(0.)]; E, T = s.shine(0.); s.o = flat_mesh('column', s.V[0], np.concatenate(F), lit('column', 4., 5.), dict(E=E, T=T), dict(c=np.concatenate(C)), smooth=True); s.m = Mover(s.o)
    def where(s, w, t): d = (w[0] + 1.15 * t) % s.q[-1]; p = np.array([np.interp(d, s.q, s.P[:, i]) for i in (0, 1)]); e = np.array([np.interp(min(d + 1, s.q[-1]), s.q, s.P[:, i]) - np.interp(max(d - 1, 0), s.q, s.P[:, i]) for i in (0, 1)]); e /= np.linalg.norm(e); return p + w[1] * np.array([-e[1], e[0]]), e, np.interp(d, s.q, s.z)
    def points(s, t):
        O = []; s.C = []
        for w in s.W: p, e, z = s.where(w, t); v, _, _, l = s.f[int(w[2])]; h = ((w[4] + 1.15 * t / (l * w[3])) % 1) * len(v); a = int(h) % len(v); u = h - int(h); X = (v[a] * (1 - u) + v[(a + 1) % len(v)] * u) * w[3]; O.append(np.stack([X[:, 0] * e[0] - X[:, 1] * e[1] + p[0], X[:, 0] * e[1] + X[:, 1] * e[0] + p[1], X[:, 2] + z], 1)); s.C.append((p[0], p[1], z + 1.1))
        return np.concatenate(O)
    def shine(s, t):
        """Light of the torches on each man: strong on the side that faces them."""
        E, T = [], []; V = s.points(t); k = 0
        for w, c in zip(s.W, s.C):
            n = s.f[int(w[2])][0].shape[1]; X = V[k:k + n]; k += n; dr = s.T[:, :3] - np.array(c); d = np.linalg.norm(dr, axis=1); i = np.argsort(d)[:4]; r = X - np.array(c); r[:, 2] *= .3; r /= np.linalg.norm(r, axis=1)[:, None] + .05; e = np.stack([s.T[j, 4] * np.clip((r @ (dr[j] / d[j]) + .45) / 1.45, 0, 1) / (d[j] ** 2 + 1.05) for j in i]); E.append(e.sum(0)); T.append((e * s.T[i, 5][:, None]).sum(0) / (e.sum(0) + 1e-9))
        return np.concatenate(E).astype(np.float32), np.concatenate(T).astype(np.float32)
    def to(s, t): E, T = s.shine(t); [s.o.data.attributes[n].data.foreach_set('value', v) for n, v in (('E', E), ('T', T))]; s.m.to(s.points(t), s.points(t + 1 / FPS_))
class Two:
    """The fine figure for the near view, the lighter one as soon as he is farther off."""
    def __init__(s, a, b): s.a, s.b = a, b
    def to(s, f, d):
        near = d < 4.2
        for q, on in ((s.a, near), (s.b, not near)):
            for o in [m.o for m, *_ in q.L] + [q.ho]: o.hide_render = not on
        (s.a if near else s.b).to(f)
def draw(out, frames):
    out = os.path.abspath(out); s, cam, w, T, NL, moon, bg = build(); col = None if os.environ.get('LEAN') else Column(np.load('world.npz')); [setattr(m_.cycles, 'emission_sampling', 'NONE') for m_ in bpy.data.materials]; os.makedirs(out, exist_ok=True); print('all built', flush=True)
    fcntl = __import__('fcntl') if os.environ.get('LOCK') else None; LOCK = os.environ.get('LOCK') and open(os.environ['LOCK'], 'w'); done = 0      # with LOCK the turn at the machine is given back after every few pictures, the scene stays ready
    LOCK and fcntl.flock(LOCK, fcntl.LOCK_EX)
    for f in frames:
        p = os.path.join(out, '%04d' % f)
        if os.path.exists(p + '.npy'): continue
        if LOCK and done and done % 8 == 0: fcntl.flock(LOCK, fcntl.LOCK_UN); time.sleep(3); fcntl.flock(LOCK, fcntl.LOCK_EX)
        done += 1
        t0 = time.time(); t = f / FPS_; (a, d), (b, _) = eye(t), eye(t + 1 / FPS_); rail(cam, (a, b)); w.to(f, d); col and col.to(t); cam.data.dof.focus_distance = max(.75, d - .10); cam.data.dof.aperture_fstop = 2.6 + 3. * (d - 1); up = e5(t, 1.0, 3.6)
        for l, k in T: l.energy = 66. * k * fire_power(t) * (1 - .45 * up) if k else 75. * up * fire_power(t)
        for l, tt in NL: u = t - tt; l.energy = 62 * min(1, max(0, u / .2)) * (1 + .5 * math.exp(-((u - .2) / .12) ** 2)) * (1 + .035 * math.sin(9 * t + tt * 99))
        moon.energy = .012 + .24 * up; bpy.data.lights['moon2'].energy = .085 * up; bg.inputs[1].default_value = .0035 + .058 * up
        clock(t)
        t1 = time.time(); s.frame_set(1); s.cycles.seed = f; s.render.filepath = p + '.part.exr'; bpy.ops.render.render(write_still=True); t2 = time.time(); E = {k: v for q in OpenEXR.File(p + '.part.exr', separate_channels=True).parts for k, v in q.channels.items()}; g = lambda q: next(E[k].pixels for k in E if k.endswith(q)); I = np.stack([g('Combined.' + q) for q in 'RGBA'], -1)
        try: Dp = next(E[k].pixels for k in E if 'Depth' in k or k.endswith('.V') or k == 'Z' or k.endswith('.Z'))
        except StopIteration: print(list(E)); raise
        OpenEXR.File({'compression': OpenEXR.DWAA_COMPRESSION, 'type': OpenEXR.scanlineimage, 'dwaCompressionLevel': 20.}, {'RGBA': I.astype(np.float16)}).write(p + '.exr'); np.save(p + '.npy', np.minimum(Dp, 9e3).astype(np.float16)); os.remove(p + '.part.exr'); print('picture', f, round(time.time() - t0, 1), 's (points', round(t1 - t0, 1), 'drawing', round(t2 - t1, 1), ')', flush=True)
if __name__ == '__main__':
    L = []
    for q in A[1].split(','): a, _, z = q.partition('-'); r = (z or a).split('/'); L += range(int(a), int(r[0]) + 1, int(r[1]) if len(r) > 1 else 1)
    draw(A[0], L)
