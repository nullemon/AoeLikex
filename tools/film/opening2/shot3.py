"""New cut of the opening film, what lies behind the opening gate: the great fort in the first light. Mist in the hollows, the winding road, old trees, birds. No houses round it (the owner's word).
    python shot3.py first last width samples folder [step]        pictures 0..84 (3.5 s)
Fort, land, trees and haze are those of tools/film/drum (fort.py, ground.py, field.py); place, light, camera and birds are our own."""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_h, '..', 'drum'))
import field, bpy, common, math, time, numpy as np, fort, ground as earth
from mathutils import Matrix, Vector
E = lambda k, d: float(os.environ.get(k, d)); V = lambda k, d: np.array([float(x) for x in os.environ.get(k, d).split(',')])
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x))); sm = earth.sm if hasattr(earth, 'sm') else None
AT = (-34., E('AY', -480.), -20.); LOW = -5.; az, el = math.radians(E('SUNAZ', 118)), math.radians(E('SUNEL', 9.)); SUN = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el) * -1 if False else -math.cos(az) * math.cos(el), math.sin(el)])
AIR = dict(foot=-4., mist=E('MIST', .0006), far=3500, high=9., start=20.)
earth.TREES['mango']['young'] = (.085, .105, .026)      # its young copper leaves read as red dots from afar
HILL = None
def hill():
    global HILL
    if HILL is None: fort.GROVES = [g for g in fort.GROVES if g[:2] not in ((-150, -232), (-112, -214))]; HILL = fort.Fort(AT, E('YAW', 200.), 1.15, LOW); HILL.lake = True      # those two groves stand where our lake lies
    return HILL
def road(x, y):
    """the way from where we stand to the lowest gate, in soft bends"""
    x, y = np.asarray(x, float), np.asarray(y, float); g = END(); f = np.clip(-y / -g[1], 0, 1); m = 2 + (g[0] - 2) * f + 17 * np.sin(f * 6.0) * np.sin(math.pi * f) ** .8; w = 2.3 + .5 * np.sin(y * .11); return np.clip(1.35 - np.abs(x - m) / w, 0, 1) * (y > g[1] - 5) * (y < 12) * (lake(x, y) > 1.3)
_e = []
def END():
    if not _e: F = hill(); p = F.out(np.array([[*F.way[-1][:3]]]))[0]; _e.append(p); print('the road ends at', p.round(1))
    return _e[0]
def bare(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return LOW + E('KNOLL', 24) * np.exp(-(np.hypot(x - 3, y - 4) / 30.) ** 2) + hill().land(x, y) + 2.2 * (earth.rough(x, y, 90, 8, 2) - .5) * np.clip(-y / 60, 0, 1)
def lake(x, y):
    """below 1: in the water below the cliffs"""
    F = hill(); q = (np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)), -1) - F.at[:2]) @ F.R / F.k; return F.shore(q[..., 0], q[..., 1])
def camera(t): q = ease(t / 3.5 * .5 + .25) * 2 - .5; a = V('CA', '3,3,22') + np.array([0, -3.4, .35]) * q; b = np.array([AT[0] + E('BX', 18), AT[1], E('BZ', 20.)]); return a, b, E('LENS', 40)
def mirror(air, t):
    """calm morning water: it gives back castle and sky, broken a little by long flat ripples; here and there a breath of wind makes it dull"""
    from skin import NT
    o = next(o for o in bpy.data.objects if o.name.startswith('water')); N = NT(bpy.data.materials.new('mirror')); P = N.add('ShaderNodeVectorMath', {0: N.add('ShaderNodeNewGeometry').outputs[0], 1: (.32 * t, .10 * t, .22 * t)}, operation='ADD').outputs[0]; r = N.noise(N.scale(P, (.10, .55, 1)), 1., 3, .5); r2 = N.noise(N.scale(P, (.55, 2.6, 1)), 1., 3, .5); wind = N.rng(N.noise(N.scale(P, (.012, .05, 1)), 1., 3, .55), .50, .70, 0, 1, True)
    h = N.math('ADD', N.math('MULTIPLY', r, .7), N.math('MULTIPLY', r2, N.math('ADD', .10, N.math('MULTIPLY', wind, .5)))); no = N.bump(h, E('RIPPLE', .10), .5); g = N.add('ShaderNodeBsdfGlossy', {'Color': (.86, .88, .90), 'Roughness': N.math('ADD', .012, N.math('MULTIPLY', wind, .09)), 'Normal': no}); d = N.add('ShaderNodeBsdfDiffuse', {'Color': (.030, .045, .036)}); f = N.add('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; N.out(N.add('ShaderNodeMixShader', {0: N.rng(f, .55, .95, .35, .90), 1: d, 2: g})); air.veil([N.m]); o.data.materials.clear(); o.data.materials.append(N.m)
def banks(air, t):
    """mist that lies: many soft torn banks, each one fading out on every side, thick among the reeds and at the foot of the walls, rare over the open water. No bank has an edge and none touches the water, so nothing ends in a line"""
    from skin import NT
    N = NT(bpy.data.materials.new('banks')); u = N.add('ShaderNodeTexCoord').outputs[2]; I = N.add('ShaderNodeObjectInfo').outputs; c = N.add('ShaderNodeVectorMath', {0: u, 1: (-.5, -.5, 0)}, operation='ADD').outputs[0]
    w1 = N.add('ShaderNodeCombineXYZ', {0: N.math('MULTIPLY', I['Random'], 61.), 1: N.math('MULTIPLY', I['Random'], 23.), 2: .035 * t}).outputs[0]; big = N.noise(N.add('ShaderNodeVectorMath', {0: N.scale(u, (2.1, .8, 1)), 1: w1}, operation='ADD').outputs[0], 1., 2, .5); fine = N.noise(N.add('ShaderNodeVectorMath', {0: N.scale(u, (6.5, 2.4, 1)), 1: w1}, operation='ADD').outputs[0], 1., 5, .58)
    s = N.add('ShaderNodeSeparateXYZ', {0: c}).outputs; y = N.math('ADD', N.math('MULTIPLY', s[1], 2.), N.math('MULTIPLY', N.math('SUBTRACT', big, .5), .9)); x = N.math('MULTIPLY', s[0], 2.); r = N.math('ADD', N.math('MULTIPLY', x, x), N.math('MULTIPLY', y, y)); q = N.rng(r, 0, .95, 1, 0, True); edge = N.math('MULTIPLY', N.rng(N.math('ABSOLUTE', s[1], 0), .30, .5, 1, 0, True), N.rng(N.math('ABSOLUTE', s[0], 0), .30, .5, 1, 0, True)); a = N.math('MULTIPLY', N.math('MULTIPLY', N.math('MULTIPLY', q, edge), N.rng(fine, .30, .74, .10, 1, True)), I['Alpha'])
    D = N.add('ShaderNodeVectorMath', {0: N.add('ShaderNodeNewGeometry').outputs[4], 1: (-1, -1, 0)}, operation='MULTIPLY').outputs[0]; d = N.add('ShaderNodeVectorMath', {0: N.add('ShaderNodeVectorMath', {0: D}, operation='NORMALIZE').outputs[0], 1: (0, 0, .03)}, operation='ADD').outputs[0]; col = N.mix(1, air.colour(N, d), tuple(1.08 * k for k in air.mistcol), 'MULTIPLY'); N.out(N.add('ShaderNodeMixShader', {0: a, 1: N.add('ShaderNodeBsdfTransparent'), 2: N.add('ShaderNodeEmission', {0: col, 1: air.sky})}))
    me = field.mesh('bank', [(-.5, 0, 0), (.5, 0, 0), (.5, 0, 1), (-.5, 0, 1)], [(0, 1, 2, 3)], [N.m], False); me.uv_layers.new(name='UVMap').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); g = np.random.default_rng(int(E('BANKS', 5))); n = 0
    for _ in range(9000):
        if n >= E('MANY', 150): break
        y0 = -g.uniform(58, 330); x0 = 3 + g.uniform(-1, 1) * (-y0 * .52 + 20); k = float(lake(x0, y0)); shore = math.exp(-((k - 1.22) / .20) ** 2); foot = .75 * (y0 < -215) * (k > 1.1); water = .13 * (k < .95)
        if g.random() > max(shore * (1. if y0 < -110 else .55), foot, water): continue
        far = (-y0) / 200; h = g.uniform(2.2, 4.6) * (.55 + .5 * far) * (.7 if k < 1.05 else 1.); w = h * g.uniform(6, 12); z = max(LOW - .55, float(bare(x0, y0))) + .12 + g.uniform(0, .5) * (k > 1.1); o = common.link(bpy.data.objects.new('bank', me)); o.location = (x0 + (.35 + .3 * g.random()) * t, y0, z); o.scale = (w, 1, h); o.color = (1, 1, 1, g.uniform(.32, .66) * (.34 if k < .95 else 1.) * (.6 if y0 > -100 else 1.)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; n += 1
    print('banks of mist', n)
def bird(air, i, t, kind=0):
    """one bird as a thin shape: body, two wings of three bones that beat"""
    r = np.random.default_rng(90 + i); f, p = r.uniform(2.6, 3.4), r.uniform(0, 6.283); glide = max(0, math.sin(t * .8 + p * 3)) ** 2 * .75; w = 2 * math.pi * f * t + p; a = math.radians(34) * math.sin(w) * (1 - glide) + math.radians(8); b = a + math.radians(26) * math.sin(w - .9) * (1 - glide) - math.radians(8); P = [(0, .28, 0), (.045, .16, .0), (-.045, .16, 0), (.05, -.05, .02), (-.05, -.05, .02), (.07, -.34, 0), (-.07, -.34, 0), (0, .05, -.05)]; F = [(0, 1, 2), (1, 3, 4, 2), (3, 5, 6, 4), (0, 7, 1), (0, 2, 7), (1, 7, 3), (2, 4, 7), (3, 7, 5), (4, 6, 7), (5, 7, 6)]
    for s in (1, -1):
        k = len(P); c, z = math.cos(a), math.sin(a); c2, z2 = math.cos(b), math.sin(b); e = np.array([s * .30 * c, 0, .30 * z]); h = e + np.array([s * .38 * c2, 0, .38 * z2]); P += [(s * .04, .13, .01), tuple(e + [0, .17, 0]), tuple(h + [0, -.02, 0]), tuple(h * .86 + e * .14 + [0, -.13, 0]), tuple(e + [0, -.09, 0]), (s * .04, -.07, .01)]; F += [(k, k + 1, k + 4, k + 5), (k + 1, k + 2, k + 3, k + 4)]
    return np.array(P), [(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)], a
def birds(air, t):
    """a flock that rises from the trees and goes across the light: nobody flies in a row"""
    m = common.plain('bird', (.035, .030, .028), .9); air.veil([m]); r = np.random.default_rng(12)
    for i in range(int(E('BIRDS', 15))):
        o0 = V('FLOCK', '25,-94,35.5') + np.array([r.normal(0, 6.5), r.normal(0, 9), r.normal(0, 2.3)]); v = np.array([r.normal(2.2, .6), r.normal(-6.4, .7), r.normal(.9, .35)]); p = o0 + v * t + np.array([.4 * math.sin(1.7 * t + i), 0, .25 * math.sin(2.3 * t + 2 * i)]); P, F, a = bird(air, i, t); y = math.atan2(-v[0], v[1]); o = common.link(bpy.data.objects.new('bird', field.mesh('bird', P, F, [m], False))); o.matrix_world = Matrix.Translation(Vector(p)) @ Matrix.Rotation(y, 4, 'Z') @ Matrix.Rotation(.12 * math.sin(t * 1.3 + i), 4, 'Y') @ Matrix.Scale(r.uniform(.8, 1.05), 4)
def draw(t, w, spp, out, seed, strands=1.):
    common.reset(); air = field.Air(SUN, **AIR); air.t = t; air.world(); F = hill(); G = earth.Ground(bare, seed=5, path=road, stream=[(-60, -34), (-30, -52), (-6, -48), (20, -66), (48, -62), (95, -92)], lush=.70); END()
    F.build(air, t); F.ranges(air)
    a, b, ln = camera(t); open_ = lambda x, y: (np.abs(x - 3) < (14 - y) * .74 + 5) & (y < 2.) & (np.hypot(x - AT[0], y - AT[1]) > 322); G.mesh(air, (3., 9.), -.9, .9); G.grass(air, t, (3., 3.), open_, rings=((0, 25, 7, 0), (25, 90, 2.6, 0), (90, 210, .75, 1), (210, 620, .085, 2)), strands=strands); G.reeds(air, t); G.stones(air, (3., 3.), open_)
    ok = lambda x, y, g: float(lake(x, y)) < 1.16 or float(road(x, y)) > .02 or float(G.bed(x, y)) < 2.2 or np.hypot(x - AT[0], y - AT[1]) < 300 + 0 * g
    G.trees(air, [(-21, -27, 2, 1, dict(banyan=1), 1.05), (27, -36, 3, 1, dict(banyan=1), 1.0), (-52, -78, 14, 5, dict(neem=2, mango=1), 1.), (48, -92, 15, 6, dict(mango=2, neem=1, palmyra=1), 1.), (-12, -128, 10, 4, dict(palash=1, babul=2), 1.), (30, -165, 16, 7, dict(neem=1, mango=1, date=1), 1.), (-86, -150, 22, 10, dict(mango=2, banyan=1), 1.), (96, -190, 26, 12, dict(neem=2, mango=2, palmyra=1), 1.), (-150, -260, 34, 16, dict(mango=1, neem=1), 1.), (160, -320, 40, 18, dict(neem=1, mango=1), 1.)], avoid=ok)
    mirror(air, t); banks(air, t); field.wisps(air, [(-150, -420, -6, 420, 16, .45), (170, -430, -6, 420, 18, .45), (-60, -1000, -4, 1700, 50, .60)], t); earth.rays(air, SUN, [(10, -90, -6, 260, 46), (0, -200, -8, 460, 90)], t, E('RAYS', .11)); birds(air, t)
    common.light('SUN', E('SUNP', 7.6), (1, .66, .38), tuple(SUN * 50), (0, 0, 0), math.radians(.7)); d = b - a; field.finish(a, b, ln, 0, a + d, w, spp, out, seed, E('EXPO', .15), 'AgX - High Contrast', clamp=12.)
if __name__ == '__main__': field.film(draw)
