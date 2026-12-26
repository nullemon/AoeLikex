"""Shot 1 of the opening film: the river at first light. A ferryman poles his boat through the mist, a heron leaves its stake, the fort city wakes on the far bank.

    CAST=<dir> python3 tools/blender/opening_river.py freeze               draws the far bank once (tools/film/river_far.exr) and keeps the boat (river.blend)
    CAST=<dir> W=1280 SAMPLES=14 python3 tools/blender/opening_river.py draw <out> 0-5       pictures <out>/river/0000.png ... (144 in all)

The city is the one of the start screen (city.py, pavilion.py). It lies 160 m and more away and the eye moves two metres, so it is one picture on a card; everything nearer is real.
Metres, the eye looks along +X, the water lies at 0.
"""
import sys, os, math
if __name__ == '__main__' and len(sys.argv) < 2: sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARG = sys.argv[1:]; sys.argv = ['opening_film', 'draw', ARG[1] if len(ARG) > 1 else '.', 'river', ARG[2] if len(ARG) > 2 else '0']
from opening_film import *
FILM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'film')
SECONDS, SUN1 = 6., (17., 4.6)
SPOT, FACE = (330., 110.), 38.              # where on the river of the start screen the eye floats, and how far it looks to the left of north
FAR, WIDEST, TOP, LOW = 160., 32., 17., 1.6         # distance of the card; half its width, its upper and its lower edge in degrees
STAKE = V3(9.2, 2.9, .92); LIFT = 4.0
CLOSE = os.environ.get('CLOSE')
LIVE = float(os.environ.get('LIVE', 0))          # LIVE=1: the boat answers the pole (push, glide, slowing), rocks more, makes rings and a wake that show; the far herons glide between beats; a rim of light on her


def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mist_air(far=4200., low=430., deep=13.):
    import opening_land as LA
    LA.haze(SUN1, far=far, low=low, deep=deep, strength=.32, eye=.9, glow=1.05)


# ------------------------------------------------------------------ the far bank, once
def freeze():
    """BANK=<file.blend> keeps the built town there and takes it up again, to try the light; PLAIN=1 draws a small picture with the sky."""
    import bpy; from mathutils import Matrix, Vector
    draft, bank = bool(os.environ.get('PLAIN')), os.environ.get('BANK'); have = bank and os.path.exists(bank)
    s, cam = scene(sun=SUN1, exposure=0., power=26.); own = set(bpy.data.objects)
    if have:
        with bpy.data.libraries.load(bank) as (q, w): w.objects = list(q.objects)
        [s.collection.objects.link(o) for o in w.objects]
    else:
        a = sys.argv; sys.argv = ['pavilion', os.path.join(OUT, 'freeze'), 'x']; os.makedirs(sys.argv[1], exist_ok=True); import pavilion as PV; sys.argv = a; PV.HALF = 1.35
        E = Vector((*SPOT, PV.RIVER)); T = Matrix.Rotation(R(-90 - FACE), 4, 'Z') @ Matrix.Translation(-E)      # their north turned to our +X
        PV.CLEAR.append((SPOT[0], SPOT[1], 95.)) if isinstance(PV.CLEAR, list) else None
        PV.boat(0, 0, 8.2, 0, 77, False, False, 0); b = [o for o in bpy.data.objects if o not in own]; root = PV.BOATS.pop()
        bpy.context.view_layer.update(); keep = [o for o in b if o.type == 'MESH']
        for o in keep: m = o.matrix_world.copy(); o.parent = None; o.matrix_world = Matrix.Translation((0, 0, -PV.RIVER)) @ m
        bpy.context.view_layer.update(); bpy.data.libraries.write(os.path.join(os.environ.get('KEEPTO', FILM), 'river.blend'), set(keep), compress=True, fake_user=True); [bpy.data.objects.remove(o) for o in b]; print('boat kept', len(keep), flush=True)
        PV.land(); print('land', flush=True); PV.city(0.); print('city', flush=True)
        for o in bpy.data.objects:
            if o not in own and not o.parent: o.matrix_world = T @ o.matrix_world
        if bank: bpy.data.libraries.write(bank, {o for o in bpy.data.objects if o not in own}, fake_user=True)
    for m in bpy.data.materials:
        if m.name.startswith('smoke'): m.name = 'dust' + m.name; next(n for n in m.node_tree.nodes if n.type == 'EMISSION').inputs[1].default_value = .42
    for l in bpy.data.lights: l.specular_factor = 0.          # no mirror of the sun on wet sand: the water in front makes its own
    mist_air(); s.render.resolution_x, s.render.resolution_y = (800, 250) if draft else (2560, 800); s.render.film_transparent = not draft; s.render.use_motion_blur = False; s.cycles.samples = 10 if draft else 48; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2
    w = 2 * math.tan(R(WIDEST)); hgt = w * s.render.resolution_y / s.render.resolution_x; c = cam.data; c.angle = 2 * R(WIDEST); c.clip_start = 20.; c.clip_end = 20000; low = -math.tan(R(LOW)); c.shift_y = (low + hgt / 2) / w; rail(cam, (look((0, 0, .9), (100, 0, .9)),) * 2)
    if draft: s.view_settings.exposure = float(os.environ.get('EXPOSURE', -1.2)); s.render.filepath = os.path.join(OUT, 'bank.png'); bpy.ops.render.render(write_still=True); return
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.render.image_settings.exr_codec = 'DWAA'; f = os.path.join(os.environ.get('KEEPTO', FILM), 'river_far.exr'); s.render.filepath = f; bpy.ops.render.render(write_still=True); print(f, os.path.getsize(f) // 1024, 'kB', flush=True)


def far_bank():
    import bpy
    im = bpy.data.images.load(os.path.join(os.environ.get('KEEPTO', FILM), 'river_far.exr')); im.alpha_mode = 'STRAIGHT'; w, h = im.size; a = 2 * FAR * math.tan(R(WIDEST)); b = a * h / w; z = .9 - FAR * math.tan(R(LOW)); n = Mat('dustfar'); t = n.N.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; u = n.node('TexCoord', out='UV'); n.L.new(u, t.inputs[0]); e = n.node('Emission', t.outputs[0], 1.); x = n.N.new('ShaderNodeMixShader'); n.L.new(t.outputs[1], x.inputs[0]); n.L.new(n.node('BsdfTransparent'), x.inputs[1]); n.L.new(e, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0])
    o = flat_mesh('far', [(FAR, a / 2, z), (FAR, -a / 2, z), (FAR, -a / 2, z + b), (FAR, a / 2, z + b)], [(0, 1, 2, 3)], n.m); l = o.data.uv_layers.new(name='uv'); [setattr(l.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_shadow = o.visible_diffuse = False; return o


# ------------------------------------------------------------------ the water
class River:
    """Slow deep water: long low swells, small ripples, the wake of the boat, rings where something touches it."""
    def __init__(s, boat):
        s.boat = boat; r, a = np.geomspace(1.1, 190, 620), np.linspace(-R(39), R(39), 560); Q, A = np.meshgrid(r, a, indexing='ij'); s.X, s.Y = Q * np.cos(A) - 1.6, Q * np.sin(A); s.Q = Q; i = np.arange(Q.size).reshape(Q.shape); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); g = np.random.RandomState(5); s.w = []
        for l in np.geomspace(.16, 5.2, 34): s.w.append((2 * math.pi / l, g.normal() * .75 + math.pi, .00085 * l ** .92 * g.uniform(.5, 1.1), g.uniform(0, 6.28), l))
        n = Mat('water'); p = n.node('NewGeometry', out=0); t = n.node('Value'); s.t = t.node; q = n.v('ADD', n.v('MULTIPLY', p, (7., 11., 1.)), n.node('CombineXYZ', n.f('MULTIPLY', t, .8), n.f('MULTIPLY', t, .3), n.f('MULTIPLY', t, .9))); f = n.f('ADD', n.f('MULTIPLY', n.noise(q, 1., 3, .55), .75), n.f('MULTIPLY', n.noise(n.v('MULTIPLY', q, (.16, .22, .6)), 1., 3, .5), 2.2)); lane = n.map(n.noise(n.v('MULTIPLY', p, (.030, .10, 1.)), 1., 4, .5), .40, .60, .25, 1., kind='SMOOTHSTEP')
        n.set(Base_Color='#0e1a18', Roughness=.03, IOR=1.33, Normal=n.bump(n.f('MULTIPLY', f, lane), .0040, 1.)); s.o = Mover(flat_mesh('water', s.at(0), F, n.m))
    def at(s, t):
        X, Y = s.X, s.Y; z = np.zeros(X.shape); step = s.Q * .010
        for k, a, A, p, l in s.w: z += A * np.exp(-(step / l * 2.2) ** 2) * np.sin(k * (X * math.cos(a) + Y * math.sin(a)) - math.sqrt(9.81 * k) * t + p)
        # the wake: feathers of short waves along both arms of the V, and the smooth turned water behind the stern
        x, y, h, v = s.boat.course(t); c_, s_ = math.cos(h), math.sin(h); u = (X - x) * c_ + (Y - y) * s_; w = -(X - x) * s_ + (Y - y) * c_; b = s.boat.half; d = b - u; m = (d > 0) & (d < 26); arm = abs(w) - .30 - .30 * d; e = np.exp(-(arm / (.12 + .045 * d)) ** 2) * np.exp(-d / 9.) * sm(0, .7, d) * m; g = 1 + LIVE * (.3 + 1.1 * max(v - .5, 0)); z += .016 * g * e * np.sin(2 * math.pi * (arm * .85 + d * .42) / .46); q = np.exp(-(w / (.35 + .09 * d)) ** 2) * m * sm(2 * b, 2 * b + 1, d) * np.exp(-d / 13); z += .007 * (1 + .8 * LIVE) * q * np.sin(2 * math.pi * d / .62 + 2 * np.sin(3 * w)); z += LIVE * .020 * v * np.exp(-((u - b - .25) / .55) ** 2 - (w / (.55 + .5 * np.clip(b + .25 - u, 0, 3))) ** 2)      # LIVE: the soft swell the bow pushes ahead of it
        z -= .035 * np.exp(-(u / (b * .95)) ** 4 - (w / .62) ** 4)
        for (rx, ry), t0, big in s.boat.dips(t) + [((STAKE[0], STAKE[1]), LIFT - .05, .9), ((STAKE[0], STAKE[1]), LIFT + .22, .6)]:
            a = t - t0
            if a <= 0 or a > 5: continue
            r = np.hypot(X - rx, Y - ry); z += .013 * (1 + .9 * LIVE) * big * np.exp(-((r - .62 * a) / (.10 + .13 * a)) ** 2) * np.sin((r - .62 * a) * 2 * math.pi / (.13 + .05 * a)) * math.exp(-a * .55) * min(1, a * 6)
        r = np.hypot(X - STAKE[0], Y - STAKE[1]); z += .003 * np.exp(-r / .5) * np.sin(26 * r - 7 * t); return np.stack([X, Y, z], -1).reshape(-1, 3)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS)); s.t.outputs[0].default_value = t


SEAT, FLOOR, TURN = V3(.50, .75, .34), -.13, -30.          # in the boat: where she sits (top of the thwart, towards the side we see), and the boards under her feet
def seated(OW, w):
    """A woman of opening_women.py made to sit: her cloth goes with thighs and shins altogether, as wound cloth does, not as a skirt that hangs. Notes which part is the head cloth and how loose each of its points is."""
    J = OW.J
    for i, (n, V, F, W, mat, c) in enumerate(w.parts):
        if n == 'skirt':
            V = np.array(V); V[:, :2] *= (1 - .42 * sm(.62, .12, V[:, 2]))[:, None]                # wound close about the legs: a wide hem would stand out through the planks
            a = sm(-.20, .20, V[:, 1]); th = sm(1.0, .86, V[:, 2]); sh = sm(.56, .42, V[:, 2]); W = np.zeros((len(V), len(J)), np.float32)
            for b, q in (('L', a), ('R', 1 - a)): W[:, J.index('thigh' + b)] = th * (1 - sh) * q; W[:, J.index('shin' + b)] = th * sh * q
            W[:, 0] = 1 - W.sum(1); w.parts[i] = (n, V, F, W, mat, c); w.skins[i] = OW.Skin(V * w.size, W)
        if n == 'veil': w.veil = i; w.rest = np.asarray(V, float); w.loose = sm(1.38, 1.02, V[:, 2]) * sm(.0, -.09, V[:, 0])
    return w


def fingers(OW, q, th, name, k):
    """LIVE: the shapeless hands of a far figure are drawn in to the wrist and real hands of opening_hands.py are bound on, in the colour of the skin."""
    import opening_hands as OH, opening_people as OP; J = OW.J; q.hk = k * q.size
    for i, (n, V, F, W, mat, c) in enumerate(q.parts):
        if n != 'body': continue
        V = np.array(V, float); srgb = lambda v: '#' + ''.join('%02x' % int(255 * np.clip(1.055 * x ** (1 / 2.4) - .055 if x > .0031308 else 12.92 * x, 0, 1)) for x in v); col = srgb(np.asarray(c)[W[:, J.index('lowL')] > .5].mean(0))
        for b, sd in (('L', 1), ('R', -1)):
            w = sm(.25, .7, W[:, J.index('hand' + b)]); o = OP.W0 * (1, sd, 1) + V3(.004, .008 * sd, -.014); V = o + (V - o) * (1 - .86 * w)[:, None]
            e, w0 = OP.E0 * (1, sd, 1), OP.W0 * (1, sd, 1); ax = (w0 - e) / np.linalg.norm(w0 - e); u = (V - e) @ ax / np.linalg.norm(w0 - e); m_ = e + np.outer((V - e) @ ax, ax); lw = W[:, J.index('low' + b)]
            if name == 'her': V = m_ + (V - m_) * (1 + .26 * lw * np.clip(np.sin(np.clip(u, 0, 1) * math.pi * .95 + .25), 0, 1))[:, None]      # a forearm that is not a stick beside the upper arm: fuller below the elbow, fine at the wrist
            else: V = m_ + (V - m_) * (1 - .20 * lw * sm(.45, .08, u) * sm(-.25, .0, u))[:, None]      # his forearm without the ball that stood out at the elbow when the arm is bent
        if name == 'man': W = OP.smooth_w(F, np.array(W, float), 8)      # the elbow and shoulder bend as one arm, not as a lump
        q.parts[i] = (n, V.astype(np.float32), F, W, mat, c); q.skins[i] = OW.Skin(V * q.size, W)
    for b in 'LR': OH.add(th, name + b, col, q.hk)
    if name == 'her':      # her bangles: round rings of brass that go with the forearm, in place of the far figure's flakes
        for i, (n, V, F, W, mat, c) in enumerate(q.parts):
            if n.startswith('bangle'): V = np.array(V, float); V[:] = V.mean(0); q.parts[i] = (n, V.astype(np.float32), F, W, mat, c); q.skins[i] = OW.Skin(V * q.size, W)
        a = np.linspace(0, 2 * math.pi, 25)
        for b, sd in (('L', 1), ('R', -1)):
            e, w0 = OP.E0 * (1, sd, 1), OP.W0 * (1, sd, 1); ax = (w0 - e) / np.linalg.norm(w0 - e); x = np.cross(ax, (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(ax, x)
            for j, (f, r) in enumerate(((.13, .0300), (.16, .0308), (.20, .0318))): c0 = w0 - ax * f * .25; th.add('ring%s%d' % (b, j), *__import__('opening_army').tube(np.array([c0 + r * (math.cos(t) * x + math.sin(t) * y) for t in a]) * q.size, .0034, 7), 'brass', '#b8913c', 'her.low' + b, dust=.03)
def wrist(q, B, sd):
    """Where the wrist is, and the way the forearm points, in the frame of the pose B."""
    import opening_people as OP; k = 'L' if sd > 0 else 'R'; M = B['low' + k]; w = (M @ np.append(OP.W0 * (1, sd, 1) * q.size, 1))[:3]; e = (M @ np.append(OP.E0 * (1, sd, 1) * q.size, 1))[:3]; a = w - e; return w, a / np.linalg.norm(a)


class Ferry:
    """The boat with its ferryman. A push on the pole every four seconds: plant, walk the weight back, lift, swing forward."""
    half, T = 4.1, 4.0
    def __init__(s, M):
        import bpy, opening_land as LA, opening_women as OW, opening_army as OA; s.OW = OW
        with bpy.data.libraries.load(os.path.join(FILM, 'river.blend')) as (a, b): b.objects = list(a.objects)
        from mathutils import Matrix; s.J = bpy.data.objects.new('boat', None); bpy.context.scene.collection.objects.link(s.J)
        spars = [o for o in b.objects if len(o.data.vertices) == 20 and max((o.matrix_world @ v.co).x for v in o.data.vertices) > 2.5]; spars += [o for o in b.objects if len(o.data.vertices) == 8 and min((o.matrix_world @ v.co).x for v in o.data.vertices) < -3.1]; b.objects = [o for o in b.objects if o not in spars]      # loose oars and boards that stood out through the planks
        for o in b.objects: bpy.context.scene.collection.objects.link(o); m = o.matrix_world.copy(); o.parent = s.J; o.matrix_basis = m
        s.m, s.p = OW.Man('mahout', 5, .012), seated(OW, OW.Woman(2, dress=('#8a2b20', '#6a2226', '#8a2b20'))); L = 5.2; z = np.linspace(0, L, 40); g = np.random.RandomState(2); th = OA.Things(); r = .021 + .0035 * (np.abs(((z / .34) % 1) - .5) > .44); th.add('pole', *OA.tube(np.stack([.012 * np.sin(z * 1.3), .01 * np.sin(z * 2.1), z], 1), r, 10), 'wood', '#8a7444', 'pole', dust=.02); s.th = th
        # the thwart she sits on, the boards under her feet, and the brass pot on her lap
        slab = lambda x0, x1, y0, y1, z0, z1: (np.array([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], float), np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
        th.add('thwart', *slab(SEAT[0] - .13, SEAT[0] + .13, -1.07, 1.07, SEAT[2] - .045, SEAT[2]), 'wood', '#5a4630', 'boat', dust=.02); th.add('boards', *slab(SEAT[0] + .05, SEAT[0] + .85, -.58, .58, FLOOR - .03, FLOOR), 'wood', '#4e3d2a', 'boat', dust=.02)
        th.add('pot', *OA.tube([(0, 0, q * .66) for q in (0, .012, .05, .10, .15, .19, .215, .235, .255, .268)], [q * .66 for q in (.03, .085, .118, .128, .118, .088, .058, .05, .062, .072)], 18), 'brass', '#7d6230', 'pot', dust=.10)
        dv, df = OA.tube([(-3.05, 0, 0), (-1.6, 0, 0)], [.36, .66], 4); dv = np.asarray(dv, float); dv[:, 2] = .345 + .07 * np.clip(dv[:, 2], -.2, .2); th.add('deck', dv, df, 'wood', '#5a4630', 'boat', dust=.02)
        if LIVE: [fingers(OW, q, th, n, z_) for q, n, z_ in ((s.m, 'man', 1.), (s.p, 'her', .94))]
        s.T_ = LA.Troupe(s, M, 'ferry')
    def static(s): return [dict(name=n + str(i), F=F, mat=m, rest=V, col=c) for i, q in enumerate((s.m, s.p)) for n, V, F, W, m, c in q.parts] + s.th.static()
    def speed(s, t): return .92
    def course(s, t):
        """Middle of the boat, heading and speed: he crosses from the right towards the light; the pushes are felt."""
        w = 2 * math.pi * (t / s.T + .72); d = .90 * t + (.085 * math.sin(2 * math.pi * (t / s.T - .40)) if not LIVE else -.245 * math.cos(w - 2.2) - .05 * math.cos(2 * w - 3.3) - .17); h = R(131); v = .9 if not LIVE else .90 + 2 * math.pi / s.T * (.245 * math.sin(w - 2.2) + .10 * math.sin(2 * w - 3.3)); return 13.4 + math.cos(h) * (d - 1.5), -4.6 + math.sin(h) * (d - 1.5), h, v      # LIVE: fastest as the push ends (some 1.4 m/s), slowest as the pole is set again (some .55)
    def frame(s, t):
        x, y, h, v = s.course(t); w = 2 * math.pi * (t / s.T + .72); g = 1 + LIVE; return s.OW.move((x, y, .014 * g * math.sin(1.1 * t))) @ rot('z', math.degrees(h)) @ rot('x', 1.1 * math.sin(1.3 * t + .5) + .9 * math.sin(2 * math.pi * t / s.T) + LIVE * 1.5 * math.sin(w - .9)) @ rot('y', -.5 + .35 * math.sin(2 * math.pi * t / s.T + 1) - LIVE * (v - .9) * 1.7)      # LIVE: she heels to his side as he leans on the pole, and the bow lifts a little with the push
    def stroke(s, t):
        """In the boat's frame: foot of the pole, middle between the hands, how far the push has gone (0..1), whether the pole stands on the ground."""
        p = (t / s.T + .72) % 1; X = -2.55; push = .56; a, b = V3(X - .15, -1.22, -1.55), V3(X - .15 - .9 * push * s.T, -1.22, -1.55); h0, h1 = V3(X + .30, -.66, 1.72), V3(X + .02, -.64, 1.34)
        if p < push: q = smooth(p / push); return a + (b - a) * (p / push), h0 + (h1 - h0) * q, q, True
        q = (p - push) / (1 - push); e = smooth(q); f = b + (a - b) * e; f[2] += 1.05 * math.sin(math.pi * q) ** .8; h = h1 + (h0 - h1) * e; h[2] += .16 * math.sin(math.pi * q); return f, h, 1 - e, False
    def dips(s, t):
        L = []
        for n in range(-2, 4):
            for ph, big in ((-.72, 1.), (-.72 + .56 + .02, .8), (-.72 + .56 + .22, .45), (-.72 + .56 + .31, .35)):
                t0 = (n + ph) * s.T
                if 0 < t - t0 < 5: f, h, _, _ = s.stroke(t0 + 1e-4); k = (0 - f[2]) / (h[2] - f[2]) if f[2] < 0 else 0; p = f + (h - f) * k; w = s.frame(t0) @ np.append(p, 1); L.append(((w[0], w[1]), t0, big))
        return L
    def at(s, k):
        t = k / FPS; m, OW = s.m, s.OW; z = m.size; K = s.frame(t); f, h, q, down = s.stroke(t); d = h - f; d /= np.linalg.norm(d); foot = V3(-2.55, 0, .38)
        give = .5 - .5 * math.cos(2 * math.pi * (t / s.T + .72)); root = OW.move((-2.55 - .17 * q, -.19 - .05 * q, .38 - .055 * z - .085 * q - .012 * give)) @ about((0, 0, .95 * z), rot('z', -34 - 12 * q), rot('x', 4 + 2 * q), rot('y', 5 + 13 * q)); B = m.spine(root, 9 + 20 * q, -14 - 18 * q, -4 - 7 * q, 24 + 14 * q, 3 + 2 * q); OW.legs(m, B, {1: V3(-2.55 + .30, .05, .38), -1: V3(-2.55 - .30, -.30, .38)}, 16.); OL = h + d * .24, h - d * .20      # knees never locked: he sinks into the push and comes up as the pole swings forward
        HP = {}
        for sd, p, hint in ((-1, OL[0], (-.3, .9, -.5)), (1, OL[1], (-.3, .7, -.6))):
            m.hand(B, sd, p - .055 * B['chest'][:3, 0] + V3(0, 0, .05), hint)
            if LIVE:      # the hand closed round the pole: fingers across it, the thumb upward along it, the pole in the hollow of the palm
                import opening_hands as OH; nm = 'man' + ('L' if sd > 0 else 'R')
                for _ in range(2): w0, a = wrist(m, B, sd); u = a - d * (a @ d); u /= np.linalg.norm(u); n = np.cross(d, u) * sd; m.hand(B, sd, p - (u * .075 + n * .030) * m.hk, hint)
                w0, a = wrist(m, B, sd); HP.update({a_: K @ v for a_, v in OH.places(nm, OH.frame(p - (u * .075 + n * .030) * m.hk, u, n, sd), 'grip', m.hk, more=4 * q - 2).items()})
        x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); P = np.eye(4); P[:3, 0], P[:3, 1], P[:3, 2], P[:3, 3] = x, np.cross(d, x), d, f; w = s.p; zz = w.size; U = U0 = K @ OW.move(tuple(SEAT)) @ rot('z', TURN); lk = smooth((t - 2.0) / 1.3) * (1 - smooth((t - 4.5) / 1.2)); br = math.sin(2 * math.pi * t / 3.4)             # lk: she looks across to the fort once; br: her breath
        r2 = w.spine(OW.move((0, 0, .09 - .905 * zz)) @ about((0, 0, .95 * zz), rot('y', -5), rot('x', 2.5)), 7 + .8 * br - 2 * lk - LIVE * 7 * (s.course(t)[3] - .9), -9 * lk + 1.5 * math.sin(.7 * t), 5 - 3 * lk + .6 * br, 16 - 56 * lk + 3 * math.sin(.5 * t + 1), 2 + 1.2 * math.sin(.6 * t + 2) - LIVE * 1.8 * math.sin(2 * math.pi * (t / s.T + .72) - 1.3)); OW.legs(w, r2, {sd: V3(.40 + .03 * sd, (.085 * sd - .13) * zz, FLOOR - SEAT[2]) for sd in (1, -1)}, 9.)      # LIVE: she gives with the boat: back a little as it is pushed on, upright against its heel
        w.hand(r2, 1, rot('z', -TURN)[:3, :3] @ V3(-.12, 1.06 - SEAT[1], .45 - SEAT[2] + .035), (-.8, .6, .1)); w.hand(r2, -1, V3(.225, -.085, .335 + .003 * br), (-.2, .9, -.6)); pot = OW.move((.20, -.02, .140 + .003 * br)) @ rot('x', 4) @ rot('y', -3)
        if LIVE:      # her near hand lies over the gunwale, the fingers hanging down its outer side, and shifts a little as the boat moves; the other rests on the rim of the pot
            import opening_hands as OH; T_ = rot('z', -TURN)[:3, :3]; up = V3(0, 0, 1); sl = .014 * math.sin(2 * math.pi * t / 5.3 + 1) + .02 * (s.course(t)[3] - .9); u = T_ @ V3(.30, .95, -.12); u /= np.linalg.norm(u); g = T_ @ V3(-.12 + sl, 1.105 - SEAT[1], .45 - SEAT[2]) + up * .020 * w.hk - u * .070 * w.hk; w.hand(r2, 1, g, (-.8, .6, .1)); HP.update({a_: U0 @ v for a_, v in OH.places('herL', OH.frame(g, u, -up + u * .25, 1), 'drape', w.hk, more=3 * br + 2 * math.sin(.9 * t)).items()})
            c = V3(.20, -.02, .140 + .003 * br + .268 * .66); u = V3(.45, .89, -.10); u /= np.linalg.norm(u); g = c + up * .026 * w.hk - u * .062 * w.hk; w.hand(r2, -1, g, (-.2, .9, -.6)); HP.update({a_: U0 @ v for a_, v in OH.places('herR', OH.frame(g, u, -up + u * .12, -1), 'drape', w.hk, more=4 + 1.5 * br).items()})      # the palm over the mouth of the pot, the fingers down over its rim      # the pot stands on her lap, her hand on its rim
        W_ = [np.asarray(v, float) for v in w.mesh(r2)]; W_[w.veil] = W_[w.veil] + w.loose[:, None] * (.011 * np.sin(2 * math.pi * 1.3 * t - w.rest[:, 2] * 13 + w.rest[:, 1] * 8) + .006 * np.sin(2 * math.pi * 2.1 * t + w.rest[:, 1] * 21))[:, None] * V3(-1, .25, 0)      # the cloth on her back stirs in the morning air
        V = [np.asarray(v) @ K[:3, :3].T + K[:3, 3] for v in m.mesh(B)] + [v @ U[:3, :3].T + U[:3, 3] for v in W_]; s.spot = {a_[:4]: v[:3, 3] + v[:3, 2] * .06 for a_, v in HP.items() if a_.endswith('palm')}; HP.update({'her.low' + b: U0 @ r2['low' + b] for b in 'LR'} if LIVE else {}); return V + s.th.at(dict(HP, pole=K @ P, boat=K, pot=U @ pot))
    def to(s, k): s.T_.to(k); rail(s.J, (s.frame(k / FPS), s.frame((k + 1) / FPS)))


# ------------------------------------------------------------------ the heron
class Heron:
    """A grey heron: it stands drawn in on a stake, stretches, bends its legs and goes, slow deep beats, the neck folding back, the legs trailing."""
    def __init__(s, far=None):
        s.far = far; n = Mat('heron'); c = n.col('c'); t = n.node('BsdfTranslucent', c); n.set(Base_Color=c, Roughness=.75, Sheen_Weight=.1); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .22; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); s.C = None; V = s.at(0.); s.o = Mover(flat_mesh('heron', V, s.F, n.m, cols=dict(c=s.C)))
    def pose(s, t):
        if s.far:      # one of those that already fly over the river
            q, ph = s.far; d = V3(math.cos(R(118)), math.sin(R(118)), 0); beat = 2 * math.pi * 2.1 * t + ph if not LIVE else s.wing(t, ph); return 9., 1., 0., d, V3(*q) + d * 5.4 * t + V3(0, 0, .05 * math.sin(beat + 2.2) + .12 * math.sin(.7 * t + ph)), 3., beat
        a = t - LIFT; go = smooth(a / .55) if a > 0 else 0.; crouch = smooth((t - LIFT + .55) / .38) * (1 - smooth((a + .02) / .16)); d = V3(math.cos(R(-24)), math.sin(R(-24)), 0); u = max(a, 0); run = 1.15 * u ** 1.55 if u < 2 else 1.15 * 2 ** 1.55 + 2.63 * (u - 2); up = .92 * u ** .9 * (1 - math.exp(-u * 5)); beat = 2 * math.pi * 2.25 * a - .4; p = STAKE + V3(0, 0, .52 - .17 * crouch) + d * run + V3(0, 0, up + (.05 * math.sin(beat + 2.2) * go if a > 0 else 0)); pitch = 34 * (1 - go) + (20 * math.exp(-max(a - .5, 0)) + 3) * go; pitch -= 14 * crouch; return a, go, crouch, d, p, pitch, beat
    def wing(s, t, ph):
        """The far herons each at their own rate, and after some beats they hold the wings out and glide a moment."""
        i = ph / 1.3; f = 2.1 * (1 + .11 * math.sin(2.3 * ph + 1)); n = 4 + int(i) % 3; T = n / f + .65 + .12 * i; a = (t + 1.9 * i + .8) % T; b = min(a * f, n); return 2 * math.pi * b + math.pi      # held at pi the wings lie out level, a little raised
    def at(s, t):
        a, go, crouch, d, p, pitch, beat = s.pose(t); Vs, Fs, Cs = [], [], []; k = [0]; grey, dark, white, bill = lin('#8b939a'), lin('#2b2f36'), lin('#c9cbc8'), lin('#b9863a')
        side = np.cross((0, 0, 1), d); M = np.eye(3); th = R(pitch); f = d * math.cos(th) + V3(0, 0, math.sin(th)); up = np.cross(f, side); M = np.stack([f, side, up], 1)
        def put(V, F, c): V = np.asarray(V, float); Vs.append(V); Fs.append(np.asarray(F).reshape(-1, 4) + k[0]); k[0] += len(V); Cs.append(np.broadcast_to(c, (len(V), 3)) if np.ndim(c) == 1 else c)
        def tubes(P, r, c, seg=10): V, F, _ = pipe([p + M @ np.array(q, float) if len(q) == 3 else np.array(q[:3]) for q in P], r, seg); put(V, F, c)
        tubes([(-.34, 0, -.02), (-.28, 0, .0), (-.16, 0, .005), (0, 0, 0), (.12, 0, .005), (.20, 0, .03)], [.012, .045, .085, .10, .080, .045], grey, 14)
        # neck: an S that opens to look round, then folds against the breast in flight
        look_ = .5 + .5 * math.sin(.9 * t) if a < 0 else .5; st = (1 - go) * (.55 + .30 * sm(LIFT - 1.6, LIFT - .5, t) + .08 * look_); wpts = lambda q: M @ np.array(q); base = p + M @ V3(.19, 0, .03); stand_ = [base, base + V3(*(d * .075)) + V3(0, 0, .03), base + d * .085 + V3(0, 0, .13 * (.6 + st)), base + d * .03 + V3(0, 0, .25 * (.6 + st)), base + d * .02 + V3(0, 0, .36 * (.6 + st)), base + d * .06 + V3(0, 0, .43 * (.6 + st))]; fly = [base, base + wpts((.10, 0, -.045)), base + wpts((.17, 0, .0)), base + wpts((.13, 0, .065)), base + wpts((.10, 0, .10)), base + wpts((.15, 0, .125))]; q = smooth((a - .12) / .95) if a > 0 else 0; N = [(1 - q) * x + q * y for x, y in zip(stand_, fly)]; A = spline(np.array(N), 5); V, F, _ = pipe(A, np.interp(np.linspace(0, 1, len(A)), (0, .25, .8, 1), (.046, .030, .020, .022)), 10); put(V, F, white * .92)
        yaw = R(14 * math.sin(.8 * t) * (1 - go)); hd = d * math.cos(yaw) + side * math.sin(yaw); hd = hd * math.cos(R(6)) - V3(0, 0, math.sin(R(6))); h = N[-1]; V, F, _ = pipe([h - hd * .035 + V3(0, 0, .004), h - hd * .01 + V3(0, 0, .008), h + hd * .03 + V3(0, 0, .006), h + hd * .065], [.010, .027, .026, .013], 10); put(V, F, white); V, F, _ = pipe([h + hd * .06, h + hd * .12 - V3(0, 0, .002), h + hd * .195 - V3(0, 0, .006)], [.0125, .0085, .001], 8); put(V, F, bill); V, F, _ = pipe([h + hd * .01 + V3(0, 0, .030), h - hd * .05 + V3(0, 0, .026), h - hd * .15 - V3(0, 0, .012)], [.006, .008, .001], 6); put(V, F, dark)
        # legs
        for sd in (1, -1):
            hip = p + M @ V3(-.05, .032 * sd, -.075); g = STAKE + side * .022 * sd + d * .01 * sd; w = smooth(a / .10) if a > 0 else 0; l1, l2 = .21, .24; ex = d * -.10 + V3(0, 0, -.42); drop = smooth((a - .15) / .9) if a > 0 else 0; tr = hip + (ex * (1 - drop) + (M @ V3(-.43, 0, -.05)) * drop); foot = g * (1 - w) + tr * w; v = foot - hip; D = min(np.linalg.norm(v), .995 * (l1 + l2)); v = v / np.linalg.norm(v); foot = hip + v * D; e = (l1 * l1 - l2 * l2 + D * D) / (2 * D); hh = math.sqrt(max(l1 * l1 - e * e, 0)); b = -d - v * (-d @ v); b /= np.linalg.norm(b) + 1e-9; kn = hip + v * e + b * hh; V, F, _ = pipe([hip, hip * .5 + kn * .5, kn, kn * .4 + foot * .6, foot], [.022, .010, .0068, .0052, .006], 7); put(V, F, lin('#7d7048'))
            for an in (-.5, 0, .5, 3.14): t0 = d * math.cos(an) + side * math.sin(an); t1 = (t0 * (1 - drop * w) + (-f * .9 + t0 * .2) * drop * w); V, F, _ = pipe([foot, foot + t1 * .05 - V3(0, 0, .004), foot + t1 * .085 - V3(0, 0, .012)], [.0045, .0035, .001], 5); put(V, F, lin('#7d7048'))
        # wings: three bones and their feathers; folded they lie along the back
        o = smooth((a + .10) / .22) if a > -.10 else 0.; fl = math.sin(beat); down = max(0, math.cos(beat)); ang1 = o * (16 + 47 * fl); ang2 = ang1 + o * (-10 + 34 * math.sin(beat - .75)); bend = (1 - o) + o * .34 * max(0, math.sin(beat - 1.35) * -1 + .15); H, FA, HA = .15, .21, .15
        for sd in (1, -1):
            s0 = V3(.13, .055 * sd, .050); aa = R(ang1); ab = R(ang2); out1 = V3(0, sd * math.cos(aa), math.sin(aa)); out2 = V3(0, sd * math.cos(ab), math.sin(ab)); X_ = V3(1, 0, 0); di = lambda g_, o_: X_ * math.sin(R(g_)) + o_ * math.cos(R(g_))
            e1, e2, e3 = (1 - bend) * -22 + bend * -82, (1 - bend) * 24 + bend * 76, (1 - bend) * -8 + bend * -84; lay = o * 1.; o1 = out1 * lay + V3(0, sd * .30, -.12) * (1 - lay); o2 = out2 * lay + V3(0, sd * .22, -.18) * (1 - lay); el = s0 + di(e1, o1) * H; wr = el + di(e2, o1) * FA; ti = wr + di(e3, o2) * HA; J_ = [s0, el, wr, ti]; V, F, _ = pipe([p + M @ q for q in J_], [.020, .017, .013, .005], 7); put(V, F, grey)
            tw = R(o * (10 * math.cos(beat) - 4))
            def feather(root, dr, L, w, c, lift, o_):
                dr = dr / np.linalg.norm(dr); nrm = np.cross(X_, o_) * sd; nrm = nrm / (np.linalg.norm(nrm) + 1e-9); ac = np.cross(nrm, dr); ac /= np.linalg.norm(ac) + 1e-9; P = []
                for u, ww in ((0, .45), (.3, 1.), (.75, .95), (.93, .55), (1., .08)): c_ = root + dr * L * u + nrm * (lift - .10 * L * u * u * down * o + .05 * L * u * u * (1 - down) * o); P += [p + M @ (c_ + ac * w * ww), p + M @ (c_ - ac * w * ww)]
                put(P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], np.repeat(np.array([c * .8, c, c, c * .95, c * .9]), 2, 0))
            for lay_, (n1, n2, L1, L2, ca, cb, z_) in enumerate(((13, 10, .25, .37, dark, dark, 0.), (12, 8, .145, .19, grey * .85, grey * .7, .006), (11, 7, .075, .10, grey, grey, .011))):
                for i in range(n1):
                    u = i / (n1 - 1); q = s0 + (el - s0) * u * 2 if u < .5 else el + (wr - el) * (u * 2 - 1); g_ = -90 + (1 - bend) * 14 * u; feather(q, di(g_, o1), L1 * (.92 + .12 * u), .027, ca * (1 + .1 * math.sin(i * 2.3)), z_ + .0012 * i, o1)
                for i in range(n2): u = (i + .5) / n2; q = wr + (ti - wr) * u; g_ = -76 * (1 - u) ** 1.0 + 26 * u * (1 - bend) - 80 * bend * u; feather(q, di(g_, o2), L2 * (1 - .18 * abs(u - .55)) * (.86 + .1 * u), .0235, cb * (1 + .1 * math.sin(i * 1.7)), z_ + .0012 * i, o2)
        for i in range(7): u = i / 6 - .5; r_ = V3(-.30, .03 * u, -.005); q = V3(-1, u * .5 * (.4 + o), 0); feather_p = [p + M @ (r_ + q * L + V3(0, w, .002 * i)) for L, w in ((0, .012), (0, -.012), (.09, .016), (.09, -.016), (.145, .009), (.145, -.009))]; put(feather_p, [(0, 1, 3, 2), (2, 3, 5, 4)], grey * .8)
        s.F = np.concatenate(Fs); C = np.concatenate(Cs); s.C = C if s.C is None else s.C; return np.concatenate(Vs)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


# ------------------------------------------------------------------ mist, reeds, stakes
class Mist:
    """Mist standing on the water: sheets at many depths, their pattern taken from one body of drifting air, thicker towards the light."""
    def __init__(s):
        s.t = []
        for i, (x, h, d) in enumerate(((7.4, .7, .20), (10.5, 1.0, .26), (15.5, 1.5, .34), (19., 1.9, .38), (24., 2.4, .42), (31., 3.0, .46), (41., 3.8, .52), (55., 4.8, .58), (74., 6.4, .64), (100., 8.5, .70), (138., 11., .74))):
            n = Mat('dustmist%d' % i); p = n.node('NewGeometry', out=0); t = n.node('Value'); s.t.append(t.node); q = n.v('ADD', p, n.node('CombineXYZ', n.f('MULTIPLY', t, .16), n.f('MULTIPLY', t, .42), n.f('MULTIPLY', t, -.10))); k = 1 / (2.2 + x * .055); w = n.v('ADD', n.v('MULTIPLY', q, (k, k, k * 2.6)), n.v('SCALE', n.noise(n.v('SCALE', q, k * .8), 1., 2, out=1), .9)); f = n.map(n.noise(w, 1., 5, .55), .36, .70, kind='SMOOTHSTEP'); z = n.node('SeparateXYZ', p).node.outputs; top = n.f('MULTIPLY', n.f('EXPONENT', n.f('DIVIDE', z[2], -h * .42)), n.map(z[2], h * 1.9, h * 2.6, 1., 0.)); low = n.map(z[2], 0., .10 + x * .004, .25, 1.)
            a = n.f('MULTIPLY', n.f('MULTIPLY', n.f('ADD', n.f('MULTIPLY', f, .85), .15), top), n.f('MULTIPLY', low, d)); an = n.f('ARCTAN2', z[1], z[0]); g = n.f('EXPONENT', n.f('MULTIPLY', n.f('POWER', n.f('DIVIDE', n.f('SUBTRACT', an, R(SUN1[0])), .30), 2.), -1.)); c = n.mix(g, '#8f9db0', '#ffd2a0'); e = n.node('Emission', c, n.f('ADD', .30, n.f('MULTIPLY', g, .55))); m = n.N.new('ShaderNodeMixShader'); n.L.new(a, m.inputs[0]); n.L.new(n.node('BsdfTransparent'), m.inputs[1]); n.L.new(e, m.inputs[2]); n.L.new(m.outputs[0], n.o.inputs[0])
            b = x * .95; o = flat_mesh('mist', [(x, b, .004), (x, -b, .004), (x, -b, h * 2.6), (x, b, h * 2.6)], [(0, 1, 2, 3)], n.m); o.visible_shadow = o.visible_diffuse = False
    def to(s, t): [setattr(q.outputs[0], 'default_value', t) for q in s.t]


class Reeds:
    """Tall river grass at the edge of the picture, out of focus, moving in the first wind."""
    def __init__(s):
        g = np.random.RandomState(4); n = Mat('reed'); c = n.col('c'); t = n.node('BsdfTranslucent', c); n.set(Base_Color=c, Roughness=.6); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .45; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); L = []
        for cx, cy, N, sp, hh in ((4.6, 2.55, 90, .34, 1.25), (6.4, 3.75, 120, .55, 1.6), (5.4, -3.15, 60, .30, .85), (11.5, 6.6, 150, .9, 1.9)):
            for _ in range(N): L.append((cx + g.normal() * sp, cy + g.normal() * sp * .8, hh * g.uniform(.45, 1.15), g.uniform(0, 6.28), g.uniform(.05, .55), g.uniform(.004, .009), g.uniform(.6, 1.2), g.rand() < .16))
        s.L = np.array(L); s.K = 9; pal = np.array([lin('#6d7440'), lin('#8a8148'), lin('#55602f'), lin('#a08f58')])[g.randint(4, size=len(L))] * s.L[:, 6:7]; u = np.linspace(0, 1, s.K); C = np.repeat((pal[:, None] * (.45 + .6 * u)[None, :, None])[:, :, None], 2, 2).reshape(-1, 3); i = np.arange(len(L))[:, None, None] * 2 * s.K + 2 * np.arange(s.K - 1)[None, :, None]; F = (i + np.array([0, 1, 3, 2])).reshape(-1, 4); s.o = Mover(flat_mesh('reeds', s.at(0), F, n.m, cols=dict(c=C), smooth=False))
    def at(s, t):
        x, y, h, a, b, w, _, pl = s.L.T; u = np.linspace(0, 1, s.K)[None]; gust = .10 + .05 * np.sin(.9 * t + .5 * y + .3 * x) + .025 * np.sin(2.7 * t + a * 3); dx, dy = np.cos(a), np.sin(a); r = b[:, None] * h[:, None] * u ** 2.2; bx = x[:, None] + dx[:, None] * r * .8; by = y[:, None] + dy[:, None] * r * .8 - (gust * h)[:, None] * u ** 2; z = h[:, None] * (u - .28 * b[:, None] * u ** 3) - .05; ww = (w[:, None] * (1 - u ** 3 * .95)); ww = np.where((pl[:, None] > 0) & (u > .8), .016 * np.sin(np.pi * np.clip((u - .78) / .24, 0, 1)) + .002, ww); ex, ey = -np.sin(a * 1.7)[:, None] * ww, np.cos(a * 1.7)[:, None] * ww; A = np.stack([bx + ex, by + ey, z], -1); B = np.stack([bx - ex, by - ey, z], -1); return np.stack([A, B], 2).reshape(-1, 3)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


def stakes():
    """Old mooring stakes, bleached and split, dark where the water stands."""
    g = np.random.RandomState(3); n = Mat('stake'); p = n.node('NewGeometry', out=0); z = n.node('SeparateXYZ', p).node.outputs[2]; f = n.noise(n.v('MULTIPLY', p, (60., 60., 5.)), 1., 5, .6); n.set(Base_Color=n.mix(n.map(z, .05, .32), '#1d1914', n.mix(n.map(f, .3, .7), '#4b3e30', '#8a7a64')), Roughness=.8, Normal=n.bump(f, .006, 1.))
    for (x, y, h), r, le in ((tuple(STAKE), .062, 0.), ((10.1, 3.75, .62), .07, .10), ((8.6, 4.3, 1.15), .055, -.12), ((12.4, 4.6, .45), .06, .05)):
        z_ = np.linspace(-.8, h, 26); v, f_, _ = pipe(np.stack([x + le * (z_ - h), y + le * .6 * (z_ - h), z_], 1), r * (1 + .05 * np.sin(z_ * 9 + x) + .03 * g.normal(size=26)), 14); flat_mesh('stake', v, f_, n.m); a = np.linspace(0, 6.283, 15)[:-1]; flat_mesh('top', np.r_[np.c_[x + r * np.cos(a), y + r * np.sin(a), np.full(14, h) - .004 * np.arange(14) % .02]], [tuple(range(14))], n.m, smooth=False)


# ------------------------------------------------------------------ the picture
def eye_at(t): q = ease(t, -3., 8.5); return look(V3(-1.3 + 1.9 * q, -.75 + 1.0 * q, .74 + .10 * q) + by_hand(t, 51, .014), V3(60., 1.2 + 2.6 * q, 5.4 + .5 * q) + by_hand(t, 52, .16))
def rim_light():
    """A narrow warm light from beyond her, as the low sun would touch shoulder and veil, so that she stands out from the mist."""
    import bpy; l = bpy.data.lights.new('rim', 'SPOT'); l.energy = float(os.environ.get('RIM', 2600)); l.color = (1., .80, .55); l.spot_size = R(9); l.spot_blend = .9; l.shadow_soft_size = .3; o = bpy.data.objects.new('rim', l); bpy.context.scene.collection.objects.link(o); return o
def rim_to(o, boat, t):
    from mathutils import Vector; K = boat.frame(t); w = Vector((K @ np.append(SEAT + V3(0, 0, .42), 1))[:3]); e = w + Vector((2.0, 7.0, 3.4)); o.location = e; o.rotation_euler = (w - e).to_track_quat('-Z', 'Y').to_euler()


def draw_river(frames):
    import bpy, time, opening_land as LA
    s, cam = scene(sun=SUN1, exposure=float(os.environ.get('EXPOSURE', -1.2)), clouds=1.2, cloudseed=23., power=26.); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.glossy_bounces, c_.transmission_bounces, c_.transparent_max_bounces = 5, 2, 2, 1, 40; cam.data.lens = 34; cam.data.clip_start = .3; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.
    M = LA.stuffs(); far_bank(); boat = Ferry(M); water = River(boat); stakes(); reeds = Reeds(); birds = [Heron()] + [Heron(((58. + 2.2 * i, -11. - 1.9 * i + .5 * (i % 2), 10.2 + .8 * i - .5 * (i == 2)), 1.3 * i)) for i in range(4)]; mist_air(1500.); mist = Mist(); rim = rim_light() if LIVE else None; d = os.path.join(OUT, 'river'); os.makedirs(d, exist_ok=True); print('all built', flush=True)
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t0 = time.time(); t = f / FPS; rail(cam, (eye_at(t), eye_at(t + 1 / FPS))); cam.data.dof.focus_distance = 12.
        if CLOSE:      # CLOSE=herL,12: the film's eye turned on one hand (herL herR manL manR) and drawn in twelve times, to judge the hand
            n_, z_ = CLOSE.split(','); E = [eye_at(t + i / FPS)[:3, 3] for i in (0, 1)]; G = []
            for i in (0, 1): boat.at(f + i); G.append(np.array(boat.spot[n_]))
            rail(cam, tuple(look(V3(*e), V3(*g)) for e, g in zip(E, G))); cam.data.lens = 34 * float(z_); cam.data.dof.focus_distance = float(np.linalg.norm(G[0] - E[0])); cam.data.dof.aperture_fstop = 22
        water.to(t); boat.to(f); rim and rim_to(rim, boat, t); [q.to(t) for q in birds]; reeds.to(t); mist.to(t); s.frame_set(1); c_.seed = f; s.render.filepath = p + '.part.png'; shoot(p); print('picture', f, round(time.time() - t0, 1), 's', flush=True)


if __name__ == '__main__':
    if ARG[0] == 'freeze': freeze()
    else:
        L = []
        for q in ARG[2].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
        draw_river(L)
