"""Opening 5, "Riders out of the mist": white morning mist, one flag, the grass trembles; horsemen break out of the white, the first horse leaps over the lens, then the whole charge.

    CAST=<dir> python tools/blender/opening_mist.py move <out>              works out hair, flags and movement once (<out>/mist_move/*.npz)
    CAST=<dir> W=1280 SAMPLES=96 python tools/blender/opening_mist.py draw <out> 0-143      pictures <out>/mist/0000.png ...
        MIST=0 leaves the mist out, ONLY=3 builds the first three riders, GPU=0 draws on the processor

Riders come along +X, the camera lies in the grass at x = 0 and looks towards -X, into the sun. Horses, men and cloth are those of opening_army.py.
The bodies are worked out by several helpers side by side (HELP=6), the picture is drawn by the graphics card.
"""
import sys, os, math, time
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARG = sys.argv[1:]
if __name__ == '__main__': sys.argv = ['opening_film', 'draw', ARG[1], 'mist', '0']
from opening_film import *
import opening_horse as HO

SECONDS, N = 6., 144              # so long the riders are worked out
PICTURES = 158                    # so long is the film: the leap is slowed down
V0, TJ = 8.0, 2.45                 # speed of the charge; the moment at which the first horse is over the lens
HALF, HIGH = 4.05, 1.18            # the leap: half its length, its height
SUN5 = (205., 25.)
SLOW, T_A, T_B = .30, TJ - .58, TJ - .10      # the leap is seen slowed down: how much, from and to (seconds of the riders)
def clock():
    """The moment of the riders for every picture; the pace glides between full and slow."""
    t, out = 0., [0.]
    while len(out) < 400: w = float(smooth((t - T_A + .10) / .20)) * (1 - float(smooth((t - T_B + .10) / .24))); t += (1 - (1 - SLOW) * w) / FPS; out.append(t)
    return out
CLOCK = clock()
EYE_ = V3(0., 1.5, .40)               # beside the way of the first horse


def land(x, y): return float(height(np.array(float(x)), np.array(float(y))))
def arc(x): return HIGH * math.cos(math.pi * x / (2 * HALF)) ** 2 if abs(x) < HALF else 0.


class Leap(HO.Canter):
    """A gallop with one great leap in it. The body follows a hill that only it knows of; the legs fold, stretch and reach as those of a horse over a ditch do."""
    # share of the leap, forward, height (seen from the horse, level), turn of the hoof
    FO = [(.06, .72, .34, 70), (.20, .60, .60, 112), (.44, .62, .70, 124), (.64, .86, .58, 80), (.82, 1.14, .30, 22), (.98, 1.12, .04, -4)]
    HI = [(.04, -1.28, .04, 58), (.20, -1.50, .24, 88), (.42, -1.34, .52, 98), (.62, -1.02, .64, 98), (.84, -.66, .48, 66), (1.06, -.30, .10, 4)]
    def __init__(s, *a, **k): super().__init__(*a, **k); s.true = land
    def pose(s, t):
        w = s.share(t); on = float(smooth((w + .02) / .24) * smooth((1.10 - w) / .30)); o = s.own; s.own = {**o, 'high': o['high'] * (1 - on) - 27. * on, 'nod': o['nod'] * (1 - .7 * on)}          # the neck goes forward and down as he rises: a horse stretches over a jump
        try: return super().pose(t)
        finally: s.own = o
    def share(s, t): return (s.x0 + s.v * (t - s.t0) + HALF) / (2 * HALF)
    def foot(s, leg, t):
        g, s.ground = s.ground, s.true; a, pt, load, sw = super().foot(leg, t); s.ground = g; fore = leg[0] == 'F'; w = s.share(t) + (.018 if leg[1] == 'L' else -.018); K = np.array(s.FO if fore else s.HI); on = float(smooth((w - (K[0, 0] - .07)) / .11) * smooth(((K[-1, 0] + .05) - w) / .09))
        if on <= 0: return a, pt, load, sw
        q = [through_(w, K[:, 0], K[:, i]) for i in (1, 2, 3)]; X = s.x0 + s.v * (t - s.t0); e = .45; up = math.degrees(math.atan2(arc(X + e) - arc(X - e), 2 * e)); c, n = math.cos(R(up)), math.sin(R(up)); x, z = q[0], q[1] - 1.2; b = V3(X + x * c - z * n, a[1], 1.13 + s.true(X, a[1]) + arc(X) + x * n + z * c); b[2] = max(b[2], s.true(b[0], b[1])); return a * (1 - on) + b * on, pt * (1 - on) + (q[2] - up) * on, load * (1 - on), (sw if on < .5 else .5)
def through_(w, x, y):
    from scipy.interpolate import PchipInterpolator
    return float(PchipInterpolator(x, y)(min(max(w, x[0]), x[-1])))


# behind the first one (m), beside the lens (m), coat, flag (LA.FLAGS) or None, lance, own way of horse and man
G_ = np.random.RandomState(12)
RIDE = [(0., 0., 4, None, True), (2.0, -1.75, 0, None, True), (2.9, -3.5, 1, 1, True), (3.6, 3.9, 3, None, False), (4.4, -5.3, 6, None, True), (5.6, -1.2, 2, 0, True), (6.6, -2.9, 5, None, True), (6.9, 5.7, 7, None, True),
        (7.8, 4.0, 10, 3, True), (8.2, -4.7, 9, None, True), (8.8, -6.9, 8, None, False), (9.4, .05, 12, None, True), (10.6, -2.2, 13, 1, True), (11.6, 5.4, 16, None, True), (12.4, -3.9, 11, 2, True), (13.6, -.9, 15, None, True),
        (16.0, -2.6, 17, None, True), (17.4, 3.9, 18, None, True), (18.6, -4.6, 19, 3, True), (20.2, -1.3, 20, None, True), (21.6, 5.5, 21, None, True), (23.2, -3.2, 22, None, True), (24.8, -.2, 23, 0, True)]
RIDE = RIDE[:int(os.environ.get('ONLY', len(RIDE)))]
def ways(i):
    g = np.random.RandomState(300 + i); return dict(period=g.uniform(.465, .53), phase=g.rand(), lead='LR'[g.randint(2)], horse=dict(nod=g.uniform(.75, 1.35), high=g.uniform(-6, 7), late=g.uniform(-.05, .06), rock=g.uniform(.85, 1.15), side=g.uniform(.8, 1.4), rise=g.uniform(.85, 1.15)), man=dict(lean=g.uniform(-6, 9), twist=g.uniform(-11, 11), rise=g.uniform(.7, 1.4), late=g.uniform(-.06, .08), fore=g.uniform(-.25, .38), side=g.uniform(.04, .22)))
def first(i): return max(0, int((TJ + RIDE[i][0] / V0 - 3.6) * FPS))      # before that he is nothing but white


def sabre(T, where):
    """A curved sword in its scabbard, whole from pommel to tip: grip, guard, throat, leather, a brass shoe at the end."""
    from opening_army import tube
    t = np.linspace(0, 1, 18); L = np.stack([-.78 * t, 0 * t, -.02 - .05 * t - .19 * t * t], 1); r_ = .029 * (1 - .32 * t); P, F = tube(L, r_, 12); P[:, 1] *= .42; T.add('scabbard', P, F, 'leather', '#3b1a14', where)
    P, F = tube(L[:3] + [0, 0, 0], r_[:3] * 1.14, 12); P[:, 1] *= .50; T.add('throat', P, F, 'brass', '#9a7534', where); P, F = tube(L[-4:], r_[-4:] * 1.16, 12); P[:, 1] *= .52; T.add('shoe', P, F, 'brass', '#9a7534', where)
    T.add('guard', *tube([(-.004, 0, -.095), (.010, 0, -.078), (.016, 0, -.02), (.012, 0, .040), (-.002, 0, .056)], [.007, .009, .015, .009, .007], 9), 'brass', '#9a7534', where); T.add('hilt', *tube([(-.01, 0, -.021), (.03, 0, -.018), (.07, 0, -.010), (.11, 0, .002), (.125, 0, .006), (.130, 0, .007), (.142, 0, .010), (.150, 0, .012)], [.017, .012, .016, .012, .014, .032, .030, .006], 11), 'brass', '#9a7534', where)


def rider(i, kept=None):
    """The rider i, at home on his own way; the first one leaps."""
    import opening_army as OA, opening_land as LA
    back, y, sd, f, lance = RIDE[i]; w = ways(i); x = -V0 * TJ - back; real = HO.Canter
    if i == 0:
        T = .50; w = dict(period=T, lead='L', horse=dict(nod=.8, high=3, rock=.9, rise=.9), man=dict(lean=9, twist=5, rise=.8, fore=.34, side=.16)); t_up = TJ - HALF / V0 + .055 * 2 * HALF / V0; t0 = t_up - .40 * T; HO.Canter = Leap; gr = lambda a, b: land(a, b) + arc(a)
    else: t0 = -w['phase'] * w['period']; gr = land
    OA.sword = sabre
    try: r = OA.Rider(sd, x + V0 * t0, y, w['period'], V0 * w['period'], t0=t0, cache=CAST, n=N + 2, wind=OC.Wind((-.4, .9, 0), .3, 40 + i), flag=None if f is None else LA.FLAGS[f][0] - .5, lance=lance, kept=kept, ground=gr, lead=w['lead'], horse=w['horse'], man=w['man'], dress=(i % 8, .0065 if i < 3 else .011))
    finally: HO.Canter = real
    return r


def flag_of(i):
    import opening_land as LA
    f = RIDE[i][3]; return Flag(foot=(0, 0, 0), top=LA.FLAGS[f][0] - .38, long=LA.FLAGS[f][1], high=LA.FLAGS[f][2], end=.45, cut=.2, wind=OC.Wind((-8.6, 1.6, 0), .30, 150 + i), seed=150 + i, nu=33, nv=21, live=1.2)
def lone(): return Flag(foot=(-8.2, 2.55, -.2), top=4.6, long=2.5, high=1.55, wind=OC.Wind((.7, -4.3, 0), .38, 6), seed=6, nu=73, nv=45)


def work(job):
    kind, i, d = job; p = os.path.join(d, '%s%d.npz' % (kind, i))
    if os.path.exists(p): return p
    t = time.time()
    if kind == 'hair': r = rider(i); Z = dict(h=np.array([np.concatenate(h) for h in r.hair], np.float32))
    elif kind == 'flag': f = flag_of(i); f.run(N + 2, 3., sub=20); Z = dict(h=np.array(f.rec, np.float32))
    else: f = lone(); f.run(N + 2, 3., sub=30); Z = dict(h=np.array(f.rec, np.float32))
    np.savez(p + '.t.npz', **Z); os.replace(p + '.t.npz', p); print(kind, i, round(time.time() - t), 's', flush=True); return p


# ------------------------------------------------------------------ helpers: each has a few riders at home and gives their points for any picture
def helper(ids, d, pipe):
    R_ = {i: rider(i, np.load(os.path.join(d, 'hair%d.npz' % i))['h'].astype(float)) for i in ids}; [setattr(r, 'hair', Between(r.hair)) for r in R_.values()]; pipe.send({i: ([dict(name=p['name'], F=np.asarray(p['F'], np.int32), mat=p['mat'], rest=np.asarray(p['rest'], np.float32), col=np.asarray(p['col'], np.float32)) for p in r.static()], r.pole) for i, r in R_.items()})
    while True:
        q = pipe.recv()
        if q is None: return
        i, k = q; r = R_[i]; e = CLOCK[k] * FPS; pipe.send((i, k, [np.asarray(a, np.float32) for a in r.at(e)], r.tip(e) if r.pole else None))
class Between(list):
    """A row of pictures that also answers between two of them."""
    def __getitem__(s, k):
        i = min(int(k), len(s) - 2); w = k - i; a, b = list.__getitem__(s, i), list.__getitem__(s, i + 1)
        return [x * (1 - w) + y * w for x, y in zip(a, b)] if isinstance(a, list) else a * (1 - w) + b * w
class Far:
    """A rider who lives in another process."""
    def __init__(s, st, pole): s.st, s.pole, s.k = st, pole, {}
    def static(s): return s.st
    def at(s, k): return s.k[k][0]
    def tip(s, k): return s.k[k][1]
class Stable:
    def __init__(s, d, n):
        import multiprocessing as mp
        c = mp.get_context('spawn'); ids = list(range(len(RIDE))); n = min(n, len(ids)); s.p = []; s.R = {}
        for h in range(n): a, b = c.Pipe(); q = c.Process(target=helper, args=(ids[h::n], d, b), daemon=True); q.start(); s.p.append((a, ids[h::n]))
        for a, _ in s.p: s.R.update({i: Far(*v) for i, v in a.recv().items()})
    def need(s, k, who):
        for a, ids in s.p:
            for i in ids:
                if i not in who: continue
                for q in [q for q in s.R[i].k if q < k]: del s.R[i].k[q]
        jobs = [[(i, q) for i in ids if i in who for q in (k, k + 1) if q not in s.R[i].k] for _, ids in s.p]
        for (a, _), J in zip(s.p, jobs): [a.send(j) for j in J]
        for (a, _), J in zip(s.p, jobs):
            for _ in J: i, q, P, tip = a.recv(); s.R[i].k[q] = (P, tip)
    def close(s): [a.send(None) for a, _ in s.p]


# ------------------------------------------------------------------ the place
def card(s):
    import bpy
    if os.environ.get('GPU', '1') == '0': s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 12)); return
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'; s.cycles.denoiser = 'OPTIX' if os.environ.get('DENOISE') == 'OPTIX' else 'OPENIMAGEDENOISE'; s.cycles.denoising_use_gpu = True


def shake(t):
    """How hard the ground trembles at the lens: every hoof counts, the near ones most."""
    return sum(1 / (1 + ((-V0 * (TJ - t) - b) / 5.) ** 2) for b, *_ in RIDE) / 3.


class Tremble:
    """A breath of wind, and the ground that shakes under the grass."""
    def __init__(s): s.w = OC.Wind((.25, -1.3, 0), .5, 8)
    def __call__(s, P, t):
        a = 0. ;  # the owner: no trembling grass, only a breath of wind
        q = P @ np.array([[3.1, 5.3], [4.7, -2.2], [0, 0]]); near = np.exp(-np.maximum(0, np.abs(P[:, 0]) - 4) / 9)
        return s.w(P, t) + np.stack([np.sin(61 * t + q[:, 0] * 2) * a * near, np.sin(74 * t + q[:, 1] * 2) * a * near, 0 * q[:, 0]], 1)


def mist(dens=1.):
    """Air full of water, thick over the ground, with slow banks in it; the sun stands in it as a white disc."""
    import bpy
    n = Mat('dustmist'); [n.L.remove(l) for l in list(n.o.inputs[0].links)]; p = n.node('NewGeometry'); z = n.node('SeparateXYZ', p).node.outputs; s_ = n.noise(n.v('ADD', n.v('MULTIPLY', p, (1, 1, 1.9)), (0., 0., 0.)), .13, 3, .55); mv = s_.node.inputs['Vector'].links[0].from_node
    low = n.f('EXPONENT', n.f('DIVIDE', n.f('MAXIMUM', z[2], 0.), -9.)); far = n.map(n.f('MULTIPLY', z[0], -1.), 1., 17., .30, 1.65); d = n.f('MULTIPLY', n.f('MULTIPLY', low, far), n.map(s_, .30, .70, .45, 1.55)); v = n.node('VolumeScatter', '#ffe3b8', n.f('MULTIPLY', d, .150 * dens), .74); n.L.new(v, n.o.inputs['Volume'])
    c = np.array([(x, y, z_) for x in (-60, 7) for y in (-30, 30) for z_ in (-.6, 34)], float); o = flat_mesh('air', c, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], n.m, smooth=False); return o, mv


def disc():
    """The sun itself, seen through the mist."""
    import bpy
    e, b = R(SUN5[1]), R(SUN5[0]); d = V3(math.cos(b) * math.cos(e), math.sin(b) * math.cos(e), math.sin(e)); n = Mat('dustsun'); em = n.node('Emission', (1., .80, .50), 60000.); n.L.new(em, n.o.inputs[0]); a = np.linspace(0, 2 * math.pi, 49)[:-1]; r = 900 * math.tan(R(1.05)); M = look(EYE_ + d * 900, EYE_); P = np.c_[r * np.cos(a), r * np.sin(a), 0 * a] @ M[:3, :3].T + M[:3, 3]; me = bpy.data.meshes.new('disc'); me.from_pydata(P.tolist(), [], [tuple(range(48))]); me.materials.append(n.m); o = bpy.data.objects.new('disc', me); bpy.context.scene.collection.objects.link(o)
    for q in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'): setattr(o, q, False)


class Clods:
    """Earth and torn grass that the hooves throw up."""
    def __init__(s, falls, seed=4):
        g = np.random.RandomState(seed); s.b = []
        for t, x, y in falls:
            for _ in range(g.randint(5, 12)): a = g.uniform(-.9, .9); q = g.gamma(3., .8); s.b.append((t, x, y, -q * math.cos(a) * g.uniform(-.25, 1.), q * math.sin(a) * .8, g.uniform(1.0, 4.2), g.uniform(.006, .026) * (1.5 if g.rand() < .1 else 1), g.uniform(0, 6.28), g.uniform(-14, 14)))
        s.b = np.array(s.b); P, F = ball((0, 0, 0), 1., 6); s.P = P * (1 + .5 * (speck(P * 2.1, 1.3) - .5))[:, None] * [1, .8, .6]; n = len(s.b); s.o = Mover(flat_mesh('clods', np.zeros((n * len(P), 3)), np.concatenate([F + len(P) * i for i in range(n)]), plain('clod', '#5b432d', .95, .003, 60)))
    def at(s, t):
        b = s.b; a = np.clip(t - b[:, 0], 0, None); live = (t > b[:, 0]) & (a < 2.); z = .02 + b[:, 5] * a - 4.9 * a * a; hit = z < .01; tl = (b[:, 5] + np.sqrt(b[:, 5] ** 2 + .4)) / 9.8; a2 = np.minimum(a, tl); C = np.stack([b[:, 1] + b[:, 3] * a2, b[:, 2] + b[:, 4] * a2, np.where(hit, .015, z)], 1); w = b[:, 7] + b[:, 8] * a2; c, n = np.cos(w), np.sin(w); r = np.where(live | (a >= 2.), b[:, 6], 0) * (t > b[:, 0]); p = s.P[None] * r[:, None, None]; q = np.stack([p[..., 0] * c[:, None] - p[..., 2] * n[:, None], p[..., 1], p[..., 0] * n[:, None] + p[..., 2] * c[:, None]], -1); return (q + C[:, None]).reshape(-1, 3)
    def to(s, t, tn): s.o.to(s.at(t), s.at(tn))


def wave(B, a, b):
    r, c = Between(B.f.rec), Between(B.crec); u, v = a / FPS, b / FPS; B.o.to(B.cloth(r[a]), B.cloth(r[b])); B.p.to(B.stick(u)[0], B.stick(v)[0]); B.q.to(B.knob(u)[0], B.knob(v)[0]); p, q = c[a], c[b]; [m.to(B.cordmesh(p[i])[0], B.cordmesh(q[i])[0]) for i, m in enumerate(B.cm)]


def gaits():
    out = []
    for i, (back, y, *_ ) in enumerate(RIDE):
        w = ways(i); x = -V0 * TJ - back
        if i == 0: T = .50; t0 = TJ - HALF / V0 + .055 * 2 * HALF / V0 - .40 * T; out.append(Leap(T, V0 * T, t0, x + V0 * t0, y, 'L', lambda a, b: land(a, b) + arc(a)))
        else: t0 = -w['phase'] * w['period']; out.append(HO.Canter(w['period'], V0 * w['period'], t0, x + V0 * t0, y, w['lead'], land))
    return out


def eye(t):
    """The lens lies in the grass; it looks up as the horse goes over it and stays quiet: the owner wants no shake at all."""
    hold = float(smooth((t - (TJ - 1.05)) / .80)) * (1 - float(smooth((t - (TJ - .02)) / 1.35))); up = 10. + 24 * hold - 2.5 * float(smooth((t - TJ - .5) / 1.5)); q = 0.; g = lambda k, f: q * (math.sin(f * t + k) + .6 * math.sin(1.7 * f * t + 2.1 * k)); a = R(up) + g(1, 47) * .5; b = R(-12. - 25 * hold + 5 * float(smooth((t - TJ) / 1.5))) + g(2, 39) * .5 + .012 * math.sin(.7 * t); at = EYE_ + V3(0, g(3, 43) * .25, abs(g(4, 53)) * .35); return look(at, at + V3(-math.cos(a) * math.cos(b), math.sin(b), math.sin(a)), roll=1.2 * math.sin(.9 * t) + g(5, 41) * 25)


def draw_mist(frames, d):
    import bpy, tempfile, opening_land as LA, opening_dress as OD
    tmp = tempfile.mkdtemp(); st = Stable(d, int(os.environ.get('HELP', 6))); s, cam = scene(sun=SUN5, exposure=float(os.environ.get('EXPOSURE', -1.75)), clouds=.0, power=float(os.environ.get('POWER', 80.))); card(s); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces, c_.volume_bounces = 5, 2, 12, int(os.environ.get('VB', 1)); c_.adaptive_threshold = .03
    for a, v in (('volume_biased', True), ('volume_step_rate', 2.5), ('volume_max_steps', 128)): hasattr(c_, a) and setattr(c_, a, v)
    s.view_settings.white_balance_temperature = float(os.environ.get('WARM', 8200)); s.render.motion_blur_shutter = float(os.environ.get('SHUT', .34)); s.view_settings.look = 'AgX - Very High Contrast'; next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = .11; bpy.data.objects['sun'].data.color = (1., .74, .42); cam.data.lens = float(os.environ.get('LENS', 26)); cam.data.clip_start = .02; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.5; M = OD.stuffs(LA.stuffs()); T = {i: LA.Troupe(r, M, 'rider%d' % i) for i, r in st.R.items()}; fl = []; uv = None
    for i, r in st.R.items():
        f = RIDE[i][3]
        if f is not None: q = np.load(os.path.join(d, 'flag%d.npz' % i))['h'].astype(float); q = Between(q); uv = flag_of(i).uv if uv is None else uv; m = Mover(flat_mesh('riderflag', q[0], OC.grid_faces(33, 21), LA.flag_plain('riderflag%d' % i, LA.FLAGS[f][3], '#b98a3a'), dict(at=np.c_[uv, 0 * uv[:, :1]]))); fl.append((i, r, m, q)); T[i].ob.append(m.o)
    F = lone(); F.rec = np.load(os.path.join(d, 'lone0.npz'))['h'].astype(float); art = os.path.join(CAST, 'sunflag.png'); os.path.exists(art) or sun_flag(art, (2.7, 1.7)); B = Banner(F, art); ground(-34, 6, -14, 14, .06, far=True); g = np.random.RandomState(6); spots = []
    while len(spots) < 9000:
        x, y = 3 - 30 * g.rand() ** 1.6, g.uniform(-13, 13); r_ = math.hypot(x - EYE_[0], y - EYE_[1]); p = speck(np.array([[x, y, 3.]]), .55)[0]
        if p > .34 + .10 * math.exp(-(y / 1.2) ** 2) and r_ > .42 and not (r_ < 2.8 and -.95 * abs(x) < y - EYE_[1] < .30 * abs(x) and x < 0 and g.rand() < .75): spots.append((x, y, g.uniform(.6, 1.25) * (1. if r_ > 1.5 else .7)))
    gr = Grass(spots, Tremble(), tall=.36, blades=60); stones(420, -20, 2, -9, 9); falls = []
    for q in gaits():
        for leg, u in q.land.items():
            for m in range(-14, 20):
                t = q.t0 + (m + u + q.duty[leg[0]]) * q.T
                if -1 < t < SECONDS + .2: a = q.foot(leg, t - .02)[0]; (a[2] < .18 and -26 < a[0] < 6) and falls.append((t, a[0], a[1]))
    cl = Clods(falls); W_ = Grove2(LA); (disc(), mist(float(os.environ.get('MIST', 1)))) if os.environ.get('MIST') != '0' else None; vec = next((n for n in bpy.data.materials['dustmist'].node_tree.nodes if n.type == 'VECT_MATH' and n.operation == 'ADD'), None) if 'dustmist' in bpy.data.materials else None; o_ = os.path.join(OUT, os.environ.get('NAME', 'mist')); os.makedirs(o_, exist_ok=True)
    for k in frames:
        p = os.path.join(o_, '%04d.png' % k)
        if os.path.exists(p): continue
        t0 = time.time(); t, tn = CLOCK[k], CLOCK[k + 1]; e, en = t * FPS, tn * FPS; X = {i: -V0 * (TJ - t) - RIDE[i][0] for i in st.R}; who = {i for i in st.R if -34 < X[i] < 3.2}; st.need(k, who); ta = time.time()
        for i in T:
            for o in T[i].ob: o.hide_render = i not in who
        [T[i].to(k) for i in who]; [m.to(q[e] + r.tip(k) - [0, 0, r.pole], q[en] + r.tip(k + 1) - [0, 0, r.pole]) for i, r, m, q in fl if i in who]; wave(B, e, en); gr.to(t); cl.to(t, tn); t1 = time.time()
        if vec: vec.inputs[1].default_value = (-.35 * t, .55 * t, -.1 * t)
        rail(cam, (eye(t), eye(tn))); near = max(1.9, min([math.hypot(X[i] + .6, RIDE[i][1] - EYE_[1]) for i in who if -X[i] > .8] or [7.])); cam.data.dof.focus_distance = float(np.clip(near, 1.9, 9.)) if t > .5 else 8.4; s.frame_set(1); c_.seed = k; s.render.filepath = p + '.part.png'; shoot(p); print('picture', k, 'helpers', round(ta - t0, 1), 'meshes', round(t1 - ta, 1), 's, all', round(time.time() - t0, 1), 's', flush=True)
    st.close()


def Grove2(LA):
    """A few thorn trees, hardly more than shadows."""
    G = LA.Grove(); [G.put(k, x, y, q, a, i) for k, x, y, q, a, i in (('khejri', -17, 9.5, 1.15, .3, 0), ('khejri', -23, -9.8, 1.2, 2., 1), ('neem', -29, 15, 1., 1., 0), ('khejri', -27, -17, 1.1, 4., 2), ('bush', -10, 7.4, 1.1, 1., 0), ('bush', -8.6, -8.2, 1.2, 2., 1))]; return G


if __name__ == '__main__':
    d = os.path.join(OUT, 'mist_ride'); os.makedirs(d, exist_ok=True); os.makedirs(CAST, exist_ok=True)
    if ARG[0] == 'move':
        import multiprocessing as mp
        HO.shape(.010, CAST); J = [('hair', i, d) for i in range(len(RIDE))] + [('flag', i, d) for i, r in enumerate(RIDE) if r[3] is not None] + [('lone', 0, d)]
        with mp.get_context('spawn').Pool(int(os.environ.get('HELP', 8))) as p: list(p.imap_unordered(work, J))
    else:
        L = []
        for q in ARG[2].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1, int(os.environ.get('STEP', 1)))
        draw_mist(L, d)
