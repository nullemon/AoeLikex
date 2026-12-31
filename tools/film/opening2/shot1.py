"""New cut of the opening film, first picture: the skin of the one great drum from very near, one stroke, the dust jumps.
    python shot1.py first last width samples folder [step]
The stroke falls on picture 48 (2.0 s of swing.py). Man, fists, sticks and drum are those of tools/film/drum/figure; camera, light, dust and the side of the army are our own."""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(_h, '..', 'drum', 'figure'); sys.path[:0] = [F, os.path.join(_h, '..', 'men', 'scripts')]
import bpy, math, time, copy, numpy as np
from mathutils import Vector, Matrix
import scene1 as S1, common, men, d_pose, drummer, swing, day, greatdrum, strong, backdrop
V = lambda k, d: np.array([float(x) for x in os.environ.get(k, d).split(',')]); E = lambda k, d: float(os.environ.get(k, d))
MID = np.array(d_pose.skinpt('R', 0, 0)); TILT = math.radians(swing.TILT); UP = np.array(d_pose.DR['n']); FW = np.array([0, math.cos(TILT), -math.sin(TILT)])      # the skin's own axes: x to his left, FW towards him, UP
on = lambda x, y, z: MID + np.array([x, 0, 0]) + FW * y + UP * z
def camera(t):
    q = S1.ease((t - .8) / 3.4); a, b = V('CA', '.63,-.205,.135') * (1 - q) + V('CZ', '.58,-.19,.12') * q, V('CB', '-.03,.045,.075'); return on(*a), on(*b), E('LENS', 34), on(*V('FOC', '.10,.0,.02')), E('STOP', 5.6)
def ring(t, a): d = t - 2.; return a * math.exp(-6.5 * d) * math.cos(2 * math.pi * 7.3 * d) if d >= 0 else 0.
def specks(t, c, n, seed, wide=.30, up=.30):
    """what lay on the skin flies up: a crown round the stick's head, some high, and all of it falls again"""
    d = t - 2.
    if d <= 0 or d > 2.6: return
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); q = .028 + r.exponential(.42, n) * wide * .5; v = r.exponential(.55, n) * up * 5.2 * np.exp(-q / wide * 1.4) + .10; drag = r.uniform(2.2, 5.5, n); u = 1 - np.exp(-drag * d); out = q + r.uniform(.02, .32, n) * u * .30; h = v * u / drag * 1.6 - 1.1 * r.uniform(.25, 1., n) * d * d; k = (h > .0005) & (out < .47)
    P = np.array([on(c[0] + x, c[1] + y, z) for x, y, z in zip((np.cos(a) * out)[k], (np.sin(a) * out)[k], h[k])]) if k.any() else np.zeros((0, 3)); s = r.lognormal(math.log(E('GRAIN', .00031)), .55, n)[k]; o = r.normal(size=(len(P), 6, 3)); o /= np.linalg.norm(o, axis=2)[..., None]
    base = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]); W = (P[:, None] + s[:, None, None] * (base + .35 * o)).reshape(-1, 3); T = np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]); me = bpy.data.meshes.new('dust'); me.from_pydata(W.tolist(), [], (np.arange(len(P))[:, None, None] * 6 + T).reshape(-1, 3).tolist()); m = shine(); me.materials.append(m); common.link(bpy.data.objects.new('dust', me)).visible_shadow = False
def shine():
    """dust lets the light behind it through: it glitters instead of standing dark before the bright skin"""
    m = bpy.data.materials.new('dust'); m.use_nodes = True; T = m.node_tree; n = T.nodes; n.clear(); a, b, x, e, y, o = [n.new('ShaderNode' + k) for k in ('BsdfDiffuse', 'BsdfTranslucent', 'MixShader', 'Emission', 'AddShader', 'OutputMaterial')]; a.inputs[0].default_value = b.inputs[0].default_value = (.95, .82, .64, 1); x.inputs[0].default_value = .7; e.inputs[0].default_value = (1, .60, .30, 1); e.inputs[1].default_value = E('GLIT', .07); L = T.links; L.new(a.outputs[0], x.inputs[1]); L.new(b.outputs[0], x.inputs[2]); L.new(x.outputs[0], y.inputs[0]); L.new(e.outputs[0], y.inputs[1]); L.new(y.outputs[0], o.inputs[0]); return m
def clock(t):
    """the stick stays in the skin for two pictures: a dead, heavy stroke; after it he rests and does not wind up again"""
    if t < 2.: return t
    if t < 2.09: return 2. + .006 * (t - 2.) / .09
    u = t - .084; return u if u < 2.66 else 2.66 + .16 * (1 - math.exp(-(u - 2.66) / .16))
HIGH = E('HIGH', -1.0)      # how the other hand holds its stick meanwhile: its place this many seconds before a stroke, half raised
def other(t):
    a = 1.02; q = S1.ease((t - 2.15) / .8); u = t if t < a else a + (2. + HIGH - a) * S1.ease((t - a) / .5); return u - .20 * q      # it goes up with the first one, waits, and sinks a little after the stroke
def stance(t): s = dict(swing.stance(clock(t))); s['L'] = swing.arm(other(t), 'L'); return s
def tip(t, S): return np.array(stance(t)[S]['tip'])
def draw(t, w, spp, out, seed, sh=.5):
    common.reset(); strong.on(); day.flanks(); C = copy.deepcopy(men.MEN['drummer']); day.beard(C); C['waist'] = os.path.join(F, 'waist1one.npz')
    tc = clock(t); hit = dict(R=max(swing.press(tc, 'R') - .0012 * (2. <= t < 2.09), ring(t - .084, .011)), L=0.); drummer.build(C, stance(t), strands=float(os.environ.get('STRANDS', .3)), hit=hit); common_night(); old = set(bpy.data.objects); cam = camera(t); turn = E('ARMY', 80.); R = Matrix.Translation(Vector(MID)) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Translation(-Vector(MID)); back = np.array(R.inverted() @ Vector(cam[0]))
    backdrop.army(t, (back,)); [bpy.data.objects.remove(o) for o in set(bpy.data.objects) - old if o.name.startswith(('bd_drum', 'bd_sk', 'bd_cord', 'bd_leg', 'bd_beam', 'bd_touch', 'bd_lace', 'bd_hoop', 'bd_pot'))]; [setattr(o, 'matrix_world', R @ o.matrix_world) for o in (bpy.context.view_layer.update(), list(set(bpy.data.objects) - old))[1]]
    specks(t, greatdrum.SPOT['R'], int(E('DUST', 17000)), 12)
    fl = sum(math.sin(t * k + p) * a for k, p, a in ((7.1, 0, .5), (12.3, 1, .3), (23.7, 2, .2)))
    common.light('AREA', E('KEY', 17.) * (1 + .04 * fl), (1, .56, .27), tuple(on(*V('KEYAT', '-.90,.02,.20'))), tuple(on(-.0, 0, 0)), .10)      # a torch beyond the drum: it grazes the skin and shines through the dust
    common.light('AREA', E('SKY', 9.), (.38, .56, 1), tuple(on(.2, -1.3, 1.1)), tuple(on(0, 0, 0)), 1.2); common.light('AREA', E('NEAR', 2.), (1, .66, .40), tuple(on(.8, -.75, .45)), tuple(on(.1, 0, 0)), .3)
    a, b, ln, f, fs = cam; c_ = common.camera(tuple(a), tuple(b), ln, fstop=fs, focus=tuple(f)); c_.data.clip_start = .005; sc = common.setup((w, round(w * 9 / 16 / 2) * 2), spp, .012)
    if os.environ.get('PART'): r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, os.environ['PART'].split(','))
    sc.cycles.seed = seed; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 64; sc.cycles.sample_clamp_indirect = 4; sc.cycles.denoising_prefilter = 'ACCURATE'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = E('EXPO', .6); sc.cycles_curves.shape = 'RIBBONS'; sc.render.filepath = os.path.abspath(out); common.render()
def common_night(): drummer.night()
if __name__ == '__main__':
    a, b, w, spp, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(d, exist_ok=True)
    for i in range(a, b + 1, st):
        o = os.path.join(d, '%04d.png' % (i + 1000)); t0 = time.time()
        if os.path.exists(o): continue
        v = max(np.linalg.norm(tip(i / 24 + .25 / 24, S) - tip(i / 24 - .25 / 24, S)) for S in 'RL') / (.5 / 24) * (i < 66); n = int(min(E('BLUR', 6), max(3, math.ceil(v * .5 / 24 / .03)))) if v > 1.1 and E('BLUR', 6) > 1 else 1
        if n == 1: draw(i / 24, w, spp, o + '.part.png', i + 500); os.replace(o + '.part.png', o)
        else:      # where the stick is fast, several moments become one picture (moments.py of scene 1)
            import moments; md = os.path.join(d, 'moments', '%04d' % (i + 1000)); os.makedirs(md, exist_ok=True)
            for k in range(n):
                p = os.path.join(md, '%03d.png' % k)
                if not os.path.exists(p): draw((i + (k / (n - 1) - .5) * .8 * .5) / 24, w, max(6, spp * 2 // n), p + '.part.png', i * 10 + k); os.replace(p + '.part.png', p)
            moments.join(md, o)
        print('PICTURE', i, 'speed', round(v, 1), 'moments', n, 'seconds', round(time.time() - t0), flush=True)
