"""The giant of scene 8 (2 January 2027): a war elephant of 4.0 m at the shoulder in the steel of the Steam key art (armour.py), who breaks the wall with his brow.
    python giant8.py move      his movement, once: giant.npz (f = -12..109, picture of the scene)
Three thrusts at f = 8, 30, 50 with the feet set firm, and out of the third one he walks on without a pause. Men and seat keep man's size."""
import sys, os, math, inspect, textwrap
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
import opening_film as FM, opening_elephant as EL
from opening_elephant import V3, R, rot, move, about
BIG = 4.0 / 2.70; F0, F1 = -12, 109; T_, L_ = 1.9, 1.85; FPS = 24
def line(f, K):
    """even, soft way through knots"""
    from scipy.interpolate import PchipInterpolator
    a = np.array(sorted(K.items()), float); return float(PchipInterpolator(a[:, 0], a[:, 1])(np.clip(f, a[0, 0], a[-1, 0])))
# metres in his own small measure: how far the body leans over the feet; degrees: brow down; how wide the ears; the trunk
LEAN = {-12: -.30, 2: -.42, 8: -.02, 11: .0, 17: -.22, 24: -.42, 30: .0, 33: .04, 37: -.12, 44: -.46, 50: .10, 57: .22, 72: .06, 86: 0, 109: 0}
NOD = {-12: 6, 2: 2, 8: 15, 12: 13, 24: 3, 30: 15, 34: 12, 43: 4, 50: 15, 56: 12, 68: 3, 82: 0, 96: 1, 109: 1}
YAW = {-12: 0, 50: 0, 62: -3, 76: 0, 92: 5, 109: 7}
DOWN = {-12: 0, 62: 0, 78: 4, 92: 9, 109: 10}      # the neck carried lower at the end, the brow towards us, so that driver and seat rise behind it
EARS = {-12: 8, 50: 10, 56: 22, 68: 58, 78: 50, 90: 70, 109: 74}
TRUNK = {-12: (6, 0, -18, -60, -110), 50: (6, 0, -18, -60, -110), 60: (20, 22, 24, 34, 50), 76: (41, 47, 68, 99, 130), 90: (60, 63, 93, 137, 190), 104: (62, 69, 110, 177, 255), 109: (62, 70, 112, 181, 262)}      # lifted first, so that it swings over the tusks and not through them (trunk8.py measures the gap)
OUT = {-12: 0, 92: 0, 109: -30}
def rate(f): return float(EL.smooth((f - 38.) / 7.))
_f = np.arange(F0 - 200, F1 + 30, .125); _c = np.cumsum([rate(x) for x in _f]) * .125 / FPS
START = .19 * T_      # where in the stride he stands while he pushes
def clock(f): return START + float(np.interp(f, _f, _c))


class Ram(EL.Walk):
    def foot(s, leg, t):      # the forefoot is lifted high and well bent
        c, pitch, load, sw = super().foot(leg, t)
        if sw >= 0 and leg[0] == 'F': h = math.sin(math.pi * sw); c = c + [.06 * h, 0, .17 * h]; pitch += 16 * h
        return c, pitch, load, sw
    def pose(s, t):
        f = t * FPS; s.lean = line(f, LEAN); B = s.old_pose(clock(f)); n, y, d_ = line(f, NOD), line(f, YAW), line(f, DOWN)
        B['neck'] = B['neck'] @ about(EL.NECK, rot('z', y * .45), rot('y', n * .35 + d_)); B['head'] = B['neck'] @ s.hd @ about(EL.HEAD, rot('z', y * .55), rot('y', n * .65 - .75 * d_)); return B
_q = textwrap.dedent(inspect.getsource(EL.Walk.pose)); _a = 'X = s.x0 + s.v * (t - s.t0)'; assert _a in _q; _q = _q.replace(_a, _a + ' + s.lean').replace('def pose(', 'def old_pose('); _b = "B['head'] = B['neck'] @ "; assert _b in _q; _q = _q.replace(_b, "s.hd = "); _l = _q.split('s.hd = ')[1].split('\n')[0]; _q = _q.replace('s.hd = ' + _l, 's.hd = ' + _l + "; B['head'] = B['neck'] @ s.hd"); exec(_q, EL.__dict__); Ram.old_pose = EL.__dict__.pop('old_pose')


class Giant(EL.Bull):
    """ears and trunk go by the lists above"""
    def __init__(s, *a): super().__init__(*a); q = np.linspace(0, 1, EL.NT + 1); s.trunk.hold(np.arange(EL.NT + 1), 170 * (1 - q) ** 2 + 110, 0); s.trunk.lag = 0 * q + 14; s.trunk.pin([0])
    def trunk_goal(s, H, t):
        f = t * FPS; n = EL.NT; L = .92 * np.linalg.norm(EL.TIP - EL.TB) / n; u = (np.arange(n) + .5) / n; K = [line(f, {k: v[i] for k, v in TRUNK.items()}) for i in range(5)]; ph = np.radians(np.interp(u, [0, .2, .45, .7, 1], K) + 4 * math.sin(2.1 * t) * u); w = np.radians(line(f, OUT)); out = V3(math.cos(w), -math.sin(w), 0)
        d = (np.outer(np.sin(ph), out) - np.outer(np.cos(ph), V3(0, 0, 1))) * L; P = np.r_[[EL.TB], EL.TB + np.cumsum(d, 0)]; A = H[:3, :3]; return (P - EL.TB) @ A.T + (H @ np.append(EL.TB, 1))[:3]
    def bones(s, t, dt, n):
        B = s.walk.pose(t); H = B['head']; tr = s.trunk; P = tr.step(dt, n, None, s.trunk_goal(H, t)); side = H[:3, 1]; f = t * FPS
        for k in range(EL.NT):
            a, b = P[k], P[k + 1]; M1 = EL.frame(a, b, side); M0 = EL.frame(s.nodes[k], s.nodes[k + 1]); side = M1[:3, 1]; M1[:3, 3] = (a + b) / 2; M0[:3, 3] = (s.nodes[k] + s.nodes[k + 1]) / 2; B['t%d' % k] = M1 @ np.linalg.inv(M0)
        for c, rest, sd in s.ears:
            hp = EL.hp; r = R(sd * -(line(f - (1.5 if sd > 0 else 0), EARS) + 3 * math.sin(3.1 * t + sd))); A, Z = hp(1.55, .33 * sd, 2.70), hp(1.55, .30 * sd, 2.26); ax = (A - Z) / np.linalg.norm(A - Z); v = rest - Z; v = v * math.cos(r) + np.cross(ax, v) * math.sin(r) + np.outer(v @ ax, ax) * (1 - math.cos(r)) + Z; c.step(dt, n, s.wind, v @ H[:3, :3].T + H[:3, 3], 2)
        pv = B['pelvis']; s.tail.step(dt, n, None, EL.TAIL @ pv[:3, :3].T + pv[:3, 3]); return B


def make(): import opening_cloth as OC; return Giant(Ram(period=T_, stride=L_, t0=0., heavy=1.), .02, FM.CAST, EL.Dress(), OC.Wind((-1.3, .25, 0), .35, 2))
FILE = os.path.join(HERE, 'giant.npz')
def run():
    b = make(); rec = FM.ears_clear(b, b.run(F0 / FPS, F1 - F0 + 1, FPS, warm=1.5))
    np.savez_compressed(FILE + '.part.npz', t=[clock(r['t'] * FPS) for r in rec], B=np.array([r['B'] for r in rec]), load=np.array([[r['load'][k] for k in EL.LAND] for r in rec]), ears=np.array([r['ears'] for r in rec], np.float32), tail=np.array([r['tail'] for r in rec]), dress=np.array([r['dress'] for r in rec], np.float32)); os.replace(FILE + '.part.npz', FILE)
def load():
    import opening_head; b = make(); opening_head.forehead(b); D = np.load(FILE); D = {k: D[k] for k in D.files}; b.rec = [dict(t=float(D['t'][k]), B=D['B'][k].astype(float), load=dict(zip(EL.LAND, D['load'][k])), ears=list(D['ears'][k].astype(float)), tail=D['tail'][k].astype(float), dress=D['dress'][k].astype(float)) for k in range(len(D['t']))]; return b
BROW = EL.hp(2.03, 0, 2.60)
def brow(b): return np.array([(r['B'][b.J.index('head')] @ np.append(BROW, 1))[:3] for r in b.rec])
def shift(b): return .25 - BIG * brow(b)[50 - F0][0]      # at the third blow the brow stands a hand before the face of the wall
def way(b):
    """places of brow and breast in the frame of the wall, metres, picture by picture from f = F0"""
    P = brow(b) * BIG; P[:, 0] += shift(b); return P


def _cracks(s, p, scale, old=FM.Mat.cracks):
    """hide seen near: the creases run crooked and die out in places, instead of closing to tiles like dry mud (from tools/steam/keyart.py)"""
    q = s.v('ADD', p, s.v('SCALE', s.noise(p, scale * .45, 4, .6, out=1), 1.1 / scale)); return s.f('ADD', old(s, s.v('MULTIPLY', q, (1., 1., 1.7)), scale), s.map(s.noise(p, scale * .28, 4, .65), .33, .54, 0., .16, 'SMOOTHSTEP'))
def bright_eye(OS):
    """the eye of the key art: a little larger, the iris catches the light"""
    q = textwrap.dedent(inspect.getsource(FM.Tusker.look_out))
    for a, b in (('R0 = .043', 'R0 = .053'), ('.029', '.0365'), ('.0385 * ca', '.0475 * ca'), ('.0225 if sa', '.0250 if sa'), ('else .0135', 'else .0190'), ('- .004 * ca', '- .0125 * ca'), ('.036 * math.cos(a)', '.046 * math.cos(a)')): assert a in q, a; q = q.replace(a, b)
    a = "wet=.55 * np.exp(-(u / .05))"; assert a in q; q = q.replace(a, "wet=1.0 * np.exp(-(u / .16) ** 2)").replace('pale=.25 * (1 - u)', 'pale=0 * u')      # dark wet lids round it
    exec(q, FM.__dict__); FM.Tusker.look_out = FM.__dict__.pop('look_out'); q = inspect.getsource(FM.eye_mat); q = q.replace("'#8a4a14', '#c07a28'", "'#8a3f0c', '#d07a1c'").replace("'#2a1408'", "'#2a1206'"); exec(q, FM.__dict__)
    q = inspect.getsource(FM.ear_mat)      # skin, not red cloth: less light through it, deeper veins
    for a, b in (("'#c0603c', '#6a2416'", "'#8c6650', '#4a281c'"), ('1, .26, .62)', '1, .09, .25)'), ("n.f('MULTIPLY', ve, .006)", "n.f('MULTIPLY', ve, .013)"), ("'#a98577'", "'#8f7a6a'"), ("'#c0958a'", "'#9c8677'")): assert a in q, a; q = q.replace(a, b)
    exec(q, FM.__dict__)
    q = textwrap.dedent(inspect.getsource(OS.Beast.look_out))
    for a, b in (('R0 = .043', 'R0 = .053'), ('-.0135 *', '-.0190 *'), ('- .0225 *', '- .0250 *')): assert a in q, a; q = q.replace(a, b)
    q = q.replace('super()', 'super(Beast, s)'); exec(q, OS.__dict__); OS.Beast.look_out = OS.__dict__.pop('look_out')


def darker(o, tone, name=None):
    """the colour of a thing times a tone; name: an attribute of its points, 0..1, that says where"""
    m = o.data.materials[0].copy(); o.data.materials[0] = m; N, L = m.node_tree.nodes, m.node_tree.links
    for b in [n for n in N if n.type == 'BSDF_PRINCIPLED']:
        q = b.inputs['Base Color']; x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[7].default_value = (*tone, 1); x.inputs[0].default_value = 1.
        if q.links: L.new(q.links[0].from_socket, x.inputs[6])
        else: x.inputs[6].default_value = q.default_value
        if name: a = N.new('ShaderNodeAttribute'); a.attribute_name = name; L.new(a.outputs['Fac'], x.inputs[0])
        L.new(x.outputs[2], q)
def tusk_size(f): return .30 + .70 * float(EL.smooth((f - 31.) / 16.))      # the points stay behind the stones until the hole is open
class Shown:
    """him in the scene: at(f) sets the picture"""
    def __init__(s, OS, M, xw, fine=.0085):
        import bpy, armour, opening_army as OA, opening_land as LA
        src = inspect.getsource(armour.Armour.ankles); src = textwrap.dedent(src).replace('((0, .017), (.034, .010), (-.034, .010))', '((0, .028), (.050, .018), (-.050, .018))').replace('.020, 10)', '.027, 10)').replace('-.058]', '-.085]'); exec(src, armour.__dict__); armour.Armour.ankles = armour.ankles
        bright_eye(OS); FM.Mat.cracks = _cracks; FM.Tusker.jewels = lambda q: setattr(q, 'bells', []); b = s.b = load(); rec = b.rec; rug, art = os.path.join(FM.CAST, 'rug.png'), os.path.join(FM.CAST, 'brow.png'); b.dress.c = None; b.dress.state = lambda: rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); old = set(bpy.data.objects)
        s.T = OS.Beast(b, rug, None); s.A = armour.Armour(b).build(); s.pl = [(FM.Mover(o), sk) for o, sk in s.A.done]; e = s.e = bpy.data.objects.new('giant', None); bpy.context.scene.collection.objects.link(e); new = [o for o in bpy.data.objects if o not in old and o is not e]
        for o in new: o.parent = e
        for o in new:
            if o.type != 'MESH': continue
            n_ = o.name.split('.')[0]
            if n_ in ('hide', 'tail', 'lids'): darker(o, (.70, .68, .67))      # heavier in the strong light of this evening
            if n_ == 'ear': darker(o, (.80, .78, .77))
            if n_ == 'lids': u = np.repeat(np.linspace(0, 1, 26), 72); a = o.data.attributes.new('kohl', 'FLOAT', 'POINT'); a.data.foreach_set('value', (.95 * np.exp(-(u / .30) ** 2)).astype(np.float32)); darker(o, (.10, .075, .06), 'kohl')
        e.scale = (BIG,) * 3; s.x = xw + shift(b); e.location = (s.x, 0, 0); old = set(bpy.data.objects); J = b.J.index
        def men(B):      # the same places on the giant, but men and seat in their own size
            B = B.copy(); B[:, :3, 3] *= BIG
            for j, p, up in (('loin', (-.17, 0, 2.93), .30), ('neck', (1.10, 0, 2.69), .36)): B[J(j)] = B[J(j)] @ move((p[0] * (BIG - 1), 0, p[2] * (BIG - 1) + up))      # up: a thick pad under them, so that one sees them from below
            return B
        s.crew = LA.Troupe(OA.Howdah([men(r['B']) for r in rec], b.J, dress=fine), M, 'crew'); c = bpy.data.objects.new('crewplace', None); bpy.context.scene.collection.objects.link(c)
        for o in bpy.data.objects:
            if o not in old and o is not c: o.parent = c
        c.location = (s.x, 0, 0)
    def to(s, f):
        k = int(f) - F0; a, b = s.b.rec[k], s.b.rec[k + 1]; blink = lambda q: 1.02 - .97 * math.exp(-((q - 72.5) / 1.9) ** 2); s.T.open = (blink(f), blink(f + 1)); s.T.to(a, b); h = s.b.J.index('head'); ks = tusk_size(f), tusk_size(f + 1)
        for (o, j), sd in zip([(o, j) for o, j in s.T.stiff if o.name.split('.')[0] == 'tusk'], (1, -1)):
            r0 = EL.tusk(sd)[0][0]; M = []
            for r, q in zip((a, b), ks): m_ = np.array(r['B'][j], float); m_[:3, 3] = (m_ @ np.append((1 - q) * r0, 1))[:3]; M.append(m_)
            FM.rail(o, M); o.scale = (ks[0],) * 3
        for m, sk in s.pl:
            X = [sk(a['B']), sk(b['B'])]
            if m.o.name.split('.')[0] == 'gilt' and ks[0] < 1:
                n0, n1 = s.A.tusk_part; n2 = (n0 + n1) // 2
                for i_, r, q in ((0, a, ks[0]), (1, b, ks[1])):
                    X[i_] = np.array(X[i_])
                    for sd, u, w in ((1, n0, n2), (-1, n2, n1)): c = (r['B'][h] @ np.append(EL.tusk(sd)[0][0], 1))[:3]; X[i_][u:w] = c + q * (X[i_][u:w] - c)
            m.to(*X)
        s.crew.to(k)
    def eye(s, f, sd=-1): r = s.b.rec[int(f) - F0]; return (r['B'][s.b.J.index('head')] @ np.append(EL.hp(EL.EYE[0], (EL.EYE[1] + .03) * sd, EL.EYE[2]), 1))[:3] * BIG + [s.x, 0, 0]
def keep_way(b):
    n = EL.NT; N = b.nodes if hasattr(b, 'nodes') else np.linspace(EL.TB, EL.TIP, n + 1); jt = b.J.index; X = lambda P: P * BIG + [shift(b), 0, 0]; H = [r['B'][jt('head')] for r in b.rec]; h_ = lambda M, p: (M @ np.append(p, 1))[:3]
    tr = X(np.array([[h_(r['B'][jt('t%d' % min(k, n - 1))], N[k]) for k in range(n + 1)] for r in b.rec])); tk = []
    for i, M in enumerate(H):
        L = []
        for sd in (1, -1): c = EL.tusk(sd)[0]; q = tusk_size(i + F0); L += [h_(M, c[0] + q * (c[int(u * (len(c) - 1))] - c[0])) for u in (.35, .6, .8, 1.)]
        tk.append(L)
    ea = X(np.array([[np.asarray(r['ears'][k]).mean(0) for k in (0, 1)] for r in b.rec])); es = np.array([[np.ptp(np.asarray(r['ears'][k]), axis=0) for k in (0, 1)] for r in b.rec]) * BIG / 2
    J = b.J.index('ribs'); br = np.array([(r['B'][J] @ np.array((1.15, 0, 0, 1.)))[:3] for r in b.rec]) * BIG; br[:, 0] += shift(b); br[:, 2] = 0; np.savez(os.path.join(HERE, 'giant_way.npz'), brow=way(b), breast=br, trunk=tr, tusk=X(np.array(tk)), ear=ea, earsize=es)
if __name__ == '__main__':
    'move' in sys.argv and run(); b = load(); keep_way(b); P = way(b); print('brow', [(f, P[f - F0].round(2).tolist()) for f in (-12, 0, 8, 20, 30, 40, 50, 56, 62, 70, 80, 95, 107)]); J = b.J.index; print('fore foot', [(f, round(float(b.rec[f - F0]['B'][J('handL')][0, 3] * BIG + .93 * BIG + shift(b)), 2)) for f in (30, 50, 70, 90, 107)])
    for leg in ('handL', 'handR', 'pesL', 'pesR'):
        q = np.array([r['B'][J(leg)] @ np.append((EL.FORE if leg[0] == 'h' else EL.HIND)[3], 1) for r in b.rec]); print(leg, 'over reach', {k: round(max(v), 3) for k, v in b.walk.reach.items()} if b.walk.reach else ''); break
