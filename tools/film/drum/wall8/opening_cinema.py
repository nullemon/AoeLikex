"""Two cinema scenes for the trailer (order 25, part B), both four seconds long.
    BL=<tools/blender> CAST=<folder of figures> python opening_cinema.py draw <out> volley|wall 10,40,90        W=1920 SAMPLES=96
volley: a row of matchlock men of about 1590 in the evening, seen along the row. The first rank fires (picture 8), the second steps through it and fires (picture 54), the smoke opens: of the row that came on nobody stands.
wall:   a great rampart from inside. First blow (picture 8): dust from the joints. Second (picture 30): cracks of light. Third (picture 50): the stones come down, and the war elephant steps out of the light.
Everything that flies is worked out from its moment of birth, so that every picture can be made alone."""
import sys, os, math, time, tempfile
import numpy as np
if __name__ == '__main__' and len(sys.argv) < 5: sys.exit(__doc__)
sys.path.insert(0, os.environ.get('BL', '.')); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
from opening_stone import Puffs, gpu, sm
from opening_arrow import Kit, set_at
import opening_film as FI
from opening_film import *
import opening_army as OA, opening_land as LA, opening_dress as OD
from opening_people import Man, H0, K0, A0, J
from opening_elephant import about

N = 96
def back(s, v): next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[1].default_value = v
def flat(x, y, z=0.): return np.array([x, y, z], float)


# ================================================================== the volley
FIRE1, STEP, FIRE2 = 8, 24, 54
OD.MEN += [dict(coat=c, ink=i, edge=e, edge2='#e6cf98', print=p, over=None, head='turban', legs=c, sash=s1, sash2='#d8b765', turban=t, turban2=t2, beard=b, hair='#1a130e', grey=0., skin=k, hem=.10, wide=1., calm=True, hang=-.10, short=.7) for c, i, e, p, l, s1, t, t2, b, k in (
    ('#d9cba8', '#8a3a2a', '#7e2a20', 'buti', '#8f7f5c', '#8a2a1e', '#a8321f', '#d8a24a', 'full', '#7a4a2e'), ('#a9432a', '#e6cf98', '#c08a34', 'dots', '#cbbd9b', '#2c4a5e', '#d9ccac', '#9a3020', 'moustache', '#8a5636'),
    ('#c9a24c', '#7a2a1c', '#6d2018', 'stripe', '#d2c6a8', '#a03a22', '#8a2319', '#dfc07a', 'full', '#845233'), ('#5a6b4c', '#dcc894', '#b98a3a', 'buti', '#c5b793', '#96301f', '#cf8a1e', '#7a2018', 'short', '#7d4d30'),
    ('#cfc0a0', '#3c5468', '#33485c', 'vine', '#a3946e', '#c08a34', '#e0d4b6', '#b98a3a', 'full', '#6f4329'), ('#8f3a2a', '#e6cf98', '#c08a34', 'buti', '#cbbd9b', '#33485c', '#c4822c', '#f0c768', 'full', '#8c5a39'))]
FIRST = len(OD.MEN) - 6


def matchlock(T):
    """Toradar: a long barrel with a ringed muzzle, bound to a slender stock by brass bands; the match in its serpentine; a short straight butt. Origin: the breech, x to the muzzle."""
    L = 1.34; x = np.linspace(-.04, L, 60); r = np.interp(x, (-.04, .10, .9, L - .07, L - .05, L - .015, L), (.0195, .0190, .0140, .0130, .0185, .0190, .0150)); T.add('barrel', *OA.tube(np.stack([x, 0 * x, 0 * x], 1), r, 14), 'iron', '#5a5552', 'gun', dust=.05); T.add('bore', *OA.tube([(L - .004, 0, 0), (L + .001, 0, 0)], (.0095, .0095), 10), 'leather', '#050403', 'gun')
    x = np.linspace(-.50, L - .16, 50); w = np.interp(x, (-.50, -.48, -.20, -.02, .10, L - .16), (.030, .036, .026, .024, .021, .013)); z = np.interp(x, (-.50, -.20, .0, L), (-.085, -.045, -.022, -.017)); h = np.interp(x, (-.50, -.20, 0, L), (1.9, 1.25, 1.1, 1.)); V, F = OA.tube(np.stack([x, 0 * x, z], 1), w, 14); V[:, 2] = (V[:, 2] - np.repeat(z, 14)) * np.repeat(h, 14) + np.repeat(z, 14); T.add('stock', V, F, 'wood', '#4a2412', 'gun', dust=.05)
    for q in (.16, .42, .70, .98): V, F = OA.tube([(q + e, 0, -.008) for e in (-.012, -.010, .010, .012)], (.022, .0255, .0255, .022), 14); T.add('band', V, F, 'brass', '#b98a3a', 'gun', dust=.03)
    T.add('pan', *OA.solid(lambda P: egg(P, (.02, -.026, .006), (.022, .014, .010)), (-.02, -.06, -.02), (.06, .0, .03), .004), 'brass', '#a07a35', 'gun'); s = np.linspace(0, 1, 16); T.add('serpentine', *OA.tube(np.stack([-.055 + .06 * s - .05 * np.sin(s * 3.1), -.028 + 0 * s, -.03 + .085 * s], 1), .0045, 8), 'iron', '#4a4643', 'gun')
    s = np.linspace(0, 1, 40); T.add('match', *OA.tube(np.stack([.005 - .20 * s, -.034 - .03 * np.sin(3 * s), .055 - .20 * s ** 2 - .12 * np.sin(3.1 * s)], 1), .0042, 8), 'rope', '#8d7a58', 'gun')
def rest_(T):
    """The forked gun rest: an ash pole with an iron spike and fork. Origin: the fork, z up."""
    z = np.linspace(-1.36, -.034, 24); T.add('pole', *OA.tube(np.stack([0 * z, 0 * z, z], 1), .0125, 10), 'wood', '#6b4524', 'rest'); T.add('spike', *OA.tube([(0, 0, -1.46), (0, 0, -1.33)], (.002, .010), 8), 'iron', '#5a5552', 'rest'); a = np.linspace(-math.pi, 0, 18); T.add('fork', *OA.tube(np.stack([0 * a, .034 * np.cos(a), .034 * np.sin(a)], 1), .0055, 8), 'iron', '#4a4643', 'rest'); [T.add('horn', *OA.tube([(0, y, 0), (0, y * 1.15, .045)], (.0055, .003), 8), 'iron', '#4a4643', 'rest') for y in (-.034, .034)]
def horn_(T):
    """The powder flask at the right hip."""
    s = np.linspace(0, 1, 20); T.add('flask', *OA.tube(np.stack([.10 * np.sin(2.2 * s) - .05, -.215 - .02 * s, .93 - .19 * s], 1), np.interp(s, (0, .1, .6, 1), (.008, .014, .032, .036)), 12), 'leather', '#3a2014', 'hip'); T.add('cap', *OA.tube([(-.05, -.215, .93), (-.055, -.215, .955)], (.010, .006), 10), 'brass', '#b98a3a', 'hip')


class Gunner:
    """One matchlock man at home at (0, 0), firing to +x. how: 'aim' | 'step' | 'low' (the gun taken down after the shot)."""
    class gait: T = 2.4
    under = staticmethod(lambda x, y, z: 0 * x + 0 * y + 0 * z + 9.)
    def __init__(s, i, how, cell=.0085, kneel=False):
        s.i, s.how = i, how; s.man = Man('archer', 700 + i, .03); s.T = OA.Things(); matchlock(s.T); horn_(s.T); s.g = np.random.RandomState(40 + i); s.w = s.g.normal(size=8)
        if how != 'step': rest_(s.T)
        OD.clothe(s, FIRST + i % 6, cell); s.keep = {}
    def static(s): return [dict(name=n, F=F, mat=m, rest=s.man.rest[k], col=c) for k, (n, V, F, W_, m, c) in enumerate(s.man.parts)] + s.T.static()
    def stand(s, k):
        m = s.man; z = m.size; w = s.w; t = k / FPS; br = .004 * math.sin(1.7 * t + 6 * w[0]); G = np.eye(4); kick = getattr(s, 'kick', 0.)
        if s.how == 'step': return s.walk(k)
        yaw = -38 + 3 * w[1]; lean = 7 + 1.5 * w[2]; root = move((-.02 - .02 * kick, 0, -.035 * z + br)) @ about((0, 0, .95 * z), rot('z', yaw), rot('y', 3)); B = m.spine(root, lean - 6 * kick, -8, 7 if s.how == 'aim' else 16, -yaw * .92, -7)
        for q, sd, fx, fy, tw in (('L', 1, .27, .06, -12), ('R', -1, -.24, -.13, -62)):
            f = move((fx + .02 * w[3], fy, 0)) @ rot('z', tw); a = V3(A0[0], 0, A0[2]) * z; an = OA.put(f, a); M_ = lambda v: V3(v[0], v[1] * sd, v[2]); lw = m.limb(B, B['pelvis'], M_(H0), M_(K0), M_(A0), an, f[:3, :3] @ V3(1, .10 * sd, 0), ('thigh' + q, 'shin' + q)); F0 = f @ move(-V3(0, A0[1] * sd * z, 0)); F0[:3, 3] += lw - an; B['foot' + q] = F0
        if s.how == 'aim': g = V3(.15, -.115, 1.435 * z); up = V3(1, .0, .012 + .010 * w[4] + .10 * kick)
        else: g = V3(.24, -.13, 1.06 * z); up = V3(1, .10, .30 + .04 * w[4])
        up = up / np.linalg.norm(up); g = g - up * .05 * kick; y = np.cross((0, 0, 1), up); y /= np.linalg.norm(y); Q = np.eye(4); Q[:3, 0], Q[:3, 1], Q[:3, 2], Q[:3, 3] = up, y, np.cross(up, y), g; at = lambda *p: OA.put(Q, V3(*p)); m.hand(B, -1, at(-.155, -.055, -.055), (-.5, .55, -.75)); m.hand(B, 1, at(.36, .055, -.075), (-.2, .15, -1.)); pl = dict(gun=Q, fist={1: up, -1: up}, lay={}); fk = at(.62, 0, -.035); R_ = np.eye(4); d = fk - V3(fk[0] + .10, fk[1] + .03 * w[5], .03); d /= np.linalg.norm(d); x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); R_[:3, 0], R_[:3, 1], R_[:3, 2], R_[:3, 3] = x, np.cross(d, x), d, fk; pl['rest'] = R_ if s.how == 'aim' else move((.70, -.05, 1.38)) @ rot('y', 5); return B, pl
    def walk(s, k):
        m = s.man; z = m.size; t = k / FPS; c = {-1: ((.10, -.23, 1.03), (-.8, .5, -.4)), 1: ((.36, .10, 1.13), (-.3, .5, -.8))}; B = m.march(t, 0., 0., 1.1, 1.0, carry=c, sway=.7); a, b = m.grip(B, -1)[:3, 3], m.grip(B, 1)[:3, 3]; up = b - a; up /= np.linalg.norm(up); y = np.cross((0, 0, 1), up); y /= np.linalg.norm(y); Q = np.eye(4); Q[:3, 0], Q[:3, 1], Q[:3, 2] = up, y, np.cross(up, y); Q[:3, 3] = a + up * .13 + Q[:3, 2] * .035; return B, dict(gun=Q, fist={1: up, -1: up}, lay={})
    def places(s, k): B, pl = s.stand(k); B['horse'] = B['pelvis']; pl['hip'] = B['pelvis'] @ np.diag((s.man.size,) * 3 + (1.,)); return None, B, pl, None, None
    def at(s, k): _, B, pl, _, _ = s.places(k); OA.fists(s.man, B, pl['fist']); s.man.suit.k = k; return s.man.mesh(B) + s.T.at(pl)
    def muzzle(s, k): return OA.put(s.places(k)[2]['gun'], V3(1.35, 0, 0))


class Fallen:
    """A man who lies on his face or side, far from the lens; the arms anyhow."""
    def __init__(s, i): s.m = Man('spear', 900 + i, .024); s.g = np.random.RandomState(i); s.T = OA.Things(); OA.shield(s.T, 'sh', .29, ('#2a1a12', '#3a1813', '#40301c')[i % 3])
    def static(s): return [dict(name=n, F=F, mat=m, rest=V, col=c) for n, V, F, W_, m, c in s.m.parts] + s.T.static()
    def at(s, k):
        g = np.random.RandomState(77 + s.m.seed); m = s.m; B = m.march(g.uniform(0, 1), 0, 0, .55, 1.1, carry={1: ((.05, .42, g.uniform(1.3, 1.7)), (-.3, 1, .1)), -1: ((.12, -.40, g.uniform(.9, 1.6)), (-.3, 1, .1))}); L = move((-.8, 0, .15)) @ rot('x', 0) @ rot('y', 88) @ rot('z', g.uniform(-28, 28)); B = {j: L @ M_ for j, M_ in B.items()}; return m.mesh(B) + s.T.at({'sh': move((g.uniform(-.8, .8), g.uniform(.5, .9), .10)) @ rot('x', g.uniform(-14, 14))})


def smoke(shots, seed, box, cell, n=260, dens=1., grow=1., drift=(.55, .25, .05), own=.55):
    """The white smoke of black powder: a jet from the muzzle that rolls into a wall, a small one from the pan."""
    g = np.random.RandomState(seed); T0, P, V, M_ = [], [], [], []
    for t, m, pan in shots:
        a = g.gamma(2., 1.6, n); q = g.normal(size=(n, 3)); T0.append(t + g.exponential(.05, n)); P.append(m + q * .02); V.append(np.stack([1.2 + a * 1.35, q[:, 1] * (.8 + .28 * a), q[:, 2] * (.55 + .20 * a) + .35], 1)); M_.append(np.full(n, 9.5 * 260 / n)); k = n // 5; q = g.normal(size=(k, 3)); T0.append(t - .03 + g.exponential(.04, k)); P.append(pan + q * .012); V.append(q * [.35, .35, .3] + [0, -.25, .8]); M_.append(np.full(k, .22 * 260 / n))
    c = Puffs(np.concatenate(T0), np.concatenate(P), np.concatenate(V), np.concatenate(M_), box, cell=cell, fall=-.055, brake=2.1, wind=drift, dens=dens, grow=grow, tint='#ffffff', seed=seed); nt = c.mat.node_tree; v = next(q for q in nt.nodes if q.type == 'PRINCIPLED_VOLUME'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'density'; m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = own; nt.links.new(at.outputs[2], m.inputs[0]); nt.links.new(m.outputs[0], v.inputs['Emission Strength']); v.inputs['Emission Color'].default_value = (1., .86, .70, 1.); v.inputs['Anisotropy'].default_value = .25; return c


def volley(frames, tmp):
    import bpy
    sun = (63., 9.); s, cam = scene(sun=sun, exposure=float(os.environ.get('EXPOSURE', -.55)), clouds=.8, cloudseed=5., power=26.); gpu(s); back(s, .22); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces, c_.volume_bounces, c_.volume_biased, c_.volume_step_rate = 8, 2, 10, 6, True, 1.4; M = LA.stuffs(); OD.stuffs(M); FI.shoe_ = None
    n = Mat('face'); r = n.attr('rest'); h = n.noise(r, 70., 4, .6); n.set(Base_Color=n.v('SCALE', n.col('c'), n.map(h, .3, .7, .8, 1.12)), Roughness=.55, Subsurface_Weight=.08, Subsurface_Radius=(.02, .008, .004), Normal=n.bump(h, .0015, 1.)); M.setdefault('face', n.m)
    n = Mat('shoe'); n.set(Base_Color=n.col('c'), Roughness=.6); M.setdefault('shoe', n.m)
    g = np.random.RandomState(3); kinds, muz = {}, {}
    def kind(i, how):
        if (i, how) not in kinds: kinds[i, how] = Kit('g%d%s' % (i, how), lambda: LA.Troupe(Gunner(i, how), M, 'g%d%s' % (i, how)))
        return kinds[i, how]
    f = frames[0]; ys = np.arange(0, 15) * .98; j = g.normal(size=(15, 4)); shots1, shots2 = [], []; late = f >= FIRE2 - 12
    FI.GR = lambda x, y: land_at(x, y) * .5
    for q, y in enumerate(ys):      # the first rank; after its shot it takes the guns down and stands between the others
        i = (q * 5 + 2) % 6; x = .05 * j[q, 0]; Y = y + .06 * j[q, 1]; how = 'aim' if f < FIRE1 + 12 else 'low'; X = x - (.0 if f < FIRE2 - 16 else .35); K_ = kind(i, how); K_.put(set_at(X, Y, 1.5 * j[q, 2], FI.GR(X, Y))); a = kind(i, 'aim').m.e if how == 'aim' else None; shots1.append((FIRE1 / FPS + .035 * abs(j[q, 3]), flat(x + 1.48, Y - .115, FI.GR(x, Y) + 1.45), flat(x + .17, Y - .15, FI.GR(x, Y) + 1.47)))
    for q, y in enumerate(ys[:-1]):      # the second rank steps through the gaps
        i = (q * 5 + 4) % 6; Y = y + .49 + .05 * j[q, 2]; u = float(np.clip((f - STEP) / (FIRE2 - 14 - STEP), 0, 1)); X = -1.75 + 2.45 * u + .10 * j[q, 1]; how = 'step' if not late else 'aim' if f < FIRE2 + 14 else 'low'
        if f < STEP: how = 'step'
        kind(i, how).put(set_at(X - (1.1 * f / FPS if how == 'step' else 0), Y, 0 if how == 'step' else 1.5 * j[q, 0], FI.GR(X, Y))); shots2.append((FIRE2 / FPS + .035 * abs(j[q, 1]), flat(.70 + .10 * j[q, 1] + 1.48, Y - .115, FI.GR(X, Y) + 1.45), flat(.87 + .10 * j[q, 1], Y - .15, FI.GR(X, Y) + 1.47)))
    near = 1.0
    if f >= FIRE2 + 20:      # the field: whoever came on lies there
        F_ = [Kit('fallen%d' % i, lambda: LA.Troupe(Fallen(i), M, 'fallen%d' % i)) for i in range(7)]; [k.m.to(0) for k in F_]; T = OA.Things(); OA.spear(T, 'sp', 2.5, np.random.RandomState(2)); 
        for q in range(74): x, y = 8.5 + 17 * g.rand() ** 1.1, g.uniform(-6, 26); F_[g.randint(7)].put(set_at(x, y, 180 + g.normal() * 38, land_at(x, y) - .02, g.uniform(.95, 1.05)))
        class Sp:
            def static(s): return T.static()
            def at(s, k): return T.at({'sp': np.eye(4)})
        sp = Kit('spear', lambda: LA.Troupe(Sp(), M, 'spear')); sp.m.to(0)
        for q in range(46): x, y = 8. + 17 * g.rand(), g.uniform(-6, 26); sp.put(move((x, y, land_at(x, y) + .06)) @ rot('z', g.uniform(0, 360)) @ rot('y', 89))
        for q in range(9): x, y = 8.5 + 11 * g.rand(), g.uniform(0, 18); sp.put(move((x, y, land_at(x, y) + .75)) @ rot('z', g.uniform(0, 360)) @ rot('y', g.uniform(18, 40)))
    else:      # those who come on, seen only as shapes in the evening haze
        A = unpack('army'); cloth = [A['flag%d' % i].astype(float) for i in range(8)]; old = set(bpy.data.collections); col = LA.Column([], cloth, M, men=9); men = sorted((c for c in bpy.data.collections if c not in old), key=lambda c: int((c.name + '.000').split('.')[1])); col.to(min(f, 90)); FL = [9, 11, 14]
        for x in (0, 1.5, 3.0):
            for y in np.arange(-12, 34, .95): o = bpy.data.objects.new('stand', None); q = g.randint(9) if g.rand() > .05 else 9 + g.randint(8); o.instance_type = 'COLLECTION'; o.instance_collection = men[q]; X = 26 - 1.6 * f / FPS + x + g.normal() * .2; o.location = (X, y + g.normal() * .15, land_at(X, y) * .5); o.rotation_euler = (0, 0, R(180 + g.normal() * 3)); bpy.context.scene.collection.objects.link(o)
    for k in kinds.values(): k.m.to(f)
    ground(-8, 40, -12, 36, .07); G_ = LA.Grove()
    for kd, n_, a, b in (('khejri', 34, .9, 1.4), ('neem', 16, .9, 1.3), ('bush', 40, .8, 1.6)):
        for _ in range(n_): r_ = 55 + 260 * g.rand() ** 1.5; th = g.uniform(R(5), R(110)); G_.put(kd, r_ * math.cos(th), r_ * math.sin(th), g.uniform(a, b), g.uniform(0, 6.28), g.randint(9), -.3)
    spots = [(x, y, g.uniform(.5, 1.)) for x, y in zip(g.uniform(1.8, 36, 2600), g.uniform(-9, 32, 2600)) if speck(np.array([[x, y, 3.]]), .55)[0] > .52]; gr = Grass(spots, OC.Wind((.5, .4, 0), .4, 8), tall=.22, blades=34); gr.to(f / FPS); LA.haze(sun, clear=6., low=60., far=420.)
    cl = []; t = f / FPS; box = ((-3.5, -4.5, -.2), (17., 21., 6.5))
    if f > FIRE1 - 2: cl.append(smoke(shots1, 11, box, .085 if f < FIRE1 + 16 else .12, 320, dens=(1.25 if f < 30 else .8) * (1 - .55 * float(sm(f, 40, 56))) * (1 - .88 * float(sm(f, FIRE2 + 8, 90))), grow=1.25))
    if f > FIRE2 - 2: cl.append(smoke(shots2, 12, box, .12, 320, dens=.75 * (1 - .84 * float(sm(f, FIRE2 + 8, 90))), grow=1.35))
    if FIRE1 <= f < FIRE1 + 5 or FIRE2 <= f < FIRE2 + 5:      # the fire at the muzzles
        n = Mat('dustfire'); r = n.attr('rest'); x = n.node('SeparateXYZ', r).node.outputs; e = n.node('Emission', n.mix(n.map(x[0], .02, .52), '#ffe9b0', '#ff6a14'), 30.); tr = n.node('BsdfTransparent'); mx = n.N.new('ShaderNodeMixShader'); n.L.new(n.f('MULTIPLY', n.map(n.noise(r, 11., 5, .75), .44, .60), n.map(x[0], .16, .66, 1., 0.)), mx.inputs[0]); n.L.new(tr, mx.inputs[1]); n.L.new(e, mx.inputs[2]); n.L.new(mx.outputs[0], n.o.inputs[0]); a = f - (FIRE1 if f < FIRE2 else FIRE2)
        for q, (t0, m_, pan) in enumerate(shots1 if f < FIRE2 else shots2):
            on = t0 <= (f + .6) / FPS and t > t0 - .05 and a < 4; x_ = np.linspace(0, 1, 22); V, F = OA.tube(np.stack([.70 * x_, 0 * x_, .02 * x_], 1), .012 + .072 * np.sin(math.pi * np.clip(x_, 0, 1) ** .62) * (1 - .55 * x_), 14); V = V + (speck(V * [1, 2.2, 2.2] + q, 7.)[:, None] - .5) * [.16, .10, .10] * np.repeat(x_, 14)[:, None]
            if on: flat_mesh('fire', V + m_, F, n.m, dict(rest=V + [0, q, 0])); l = bpy.data.lights.new('fl', 'POINT'); l.energy = 34; l.color = (1, .62, .28); l.shadow_soft_size = .10; o = bpy.data.objects.new('fl', l); o.location = m_ + V3(.12, 0, 0); s.collection.objects.link(o)
    T_ = lambda a, b: float(sm(f, a, b)); q = f / N; lift = T_(FIRE2 + 6, N); at = V3(-.75 + .1 * lift, -2.95 + .5 * q, 1.60 + .75 * lift); to = V3(2.35 + 2.7 * lift, 4.6, 1.40 - .55 * lift); cam.data.lens = 31; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6; cam.data.dof.focus_distance = 3.6 + 6 * lift; return s, cam, look(at, to), cl


# ================================================================== the wall
BLOW = (8, 30, 50)
def granite():
    """Old rampart stone: warm grey-brown granite, every stone of its own shade, dressed with a point, lichen, soot of rain, dust on what looks up."""
    n = Mat('rampart'); r = n.attr('rest'); c = n.col('c'); a, b, k = n.noise(r, 1.6, 5, .62), n.noise(r, 9., 6, .68), n.noise(r, 140., 3, .7); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .68, 1.22), n.map(k, .3, .7, .78, 1.22))); base = n.mix(n.map(b, .54, .74, 0, .55), base, '#3b2f27'); base = n.mix(n.map(n.noise(r, 5., 6, .72), .60, .72, 0, .5), base, '#8c8a68'); z = n.node('SeparateXYZ', n.node('NewGeometry', out=1)).node.outputs[2]; base = n.mix(n.map(z, .35, .9, 0, .55), base, '#b49a78'); pit = n.node('TexVoronoi', Vector=n.v('ADD', r, n.v('SCALE', n.noise(r, 8., 2, out=1), .05)), Scale=30.); h = n.f('ADD', n.f('MULTIPLY', b, .012), n.f('ADD', n.f('MULTIPLY', k, .0018), n.f('MULTIPLY', n.map(pit, 0, .3), .004))); return n.set(Base_Color=base, Roughness=.9, Specular_IOR_Level=.25, Normal=n.bump(h, 1., 1.))
def block(m=9):
    """A dressed stone of measure 1: a cube with soft, chipped edges. Points on six faces, joined."""
    u = np.linspace(-1, 1, m); U, V = np.meshgrid(u, u, indexing='ij'); P, F = [], []; k = 0; e = lambda q: np.sign(q) * (1 - (1 - np.abs(q)) ** 1.6)
    for ax in range(3):
        for sd in (1, -1): Q = np.zeros((m, m, 3)); Q[..., ax] = sd; Q[..., (ax + 1) % 3] = e(U); Q[..., (ax + 2) % 3] = e(V); f = OC.grid_faces(m, m); P.append(Q.reshape(-1, 3)); F.append((f if sd > 0 else f[:, ::-1]) + k); k += m * m
    return np.concatenate(P), np.concatenate(F)
class Rampart:
    """Two skins of great stones, each stone its own body. Those in the breach move: loosened by the first two blows, thrown in by the third."""
    H, D = .66, .95
    def __init__(s, xw, seed=6):
        g = np.random.RandomState(seed); C, S, hit = [], [], []; s.xw = xw
        for lay in (0, 1):
            for c in range(14):
                y = -10.5 + (.55 if (c + lay) % 2 else 0) + g.uniform(-.1, .1)
                while y < 10.5:
                    w = g.uniform(.85, 1.5); C.append((xw - s.D * (lay + .5), y + w / 2, s.H * (c + .5))); S.append((s.D, w, s.H)); y += w
        for y in np.arange(-10.3, 10.5, 1.62): C.append((xw - 1.45, y, s.H * 14 + .55)); S.append((.62, .98, 1.10))      # merlons
        s.C, s.S = np.array(C), np.array(S); n = len(C); y, z = s.C[:, 1] - .15, s.C[:, 2]; edge = 1.62 + .10 * z + .42 * (speck(np.c_[0 * y, y * .9, z * .9], 1.1) - .5) * 2; s.free = np.abs(y) < edge; s.d = np.hypot(y, z - 2.1); s.g = g; P, F = block(15); s.P = P; m = len(P); V = P[None] * (s.S[:, None] / 2 - .006); W_ = V + s.C[:, None]; j = W_.reshape(-1, 3); nr = speck(j, 2.3) - .5; nq = speck(j + 9, 9.) - .5; V = V * (1 + .09 * nr.reshape(n, m)[..., None] + .055 * nq.reshape(n, m)[..., None] + .03 * (speck(j + 3, 22.) - .5).reshape(n, m)[..., None]); s.V = V
        s.ax = g.normal(size=(n, 3)); s.ax /= np.linalg.norm(s.ax, axis=1)[:, None]; s.r = g.normal(size=(n, 6)); col = np.array([lin(c) for c in ('#a58763', '#9b7d5b', '#ab8f6a', '#94765a', '#b0936c')])[g.randint(5, size=n)] * g.uniform(.86, 1.12, n)[:, None]; rest = (W_ + s.r[:, None, :3] * 3).reshape(-1, 3); s.o = Mover(flat_mesh('rampart', W_, np.concatenate([F + m * i for i in range(n)]), granite(), dict(rest=rest), dict(c=np.repeat(col, m, 0)), smooth=True))
        s.lag = (BLOW[2] / FPS + .02 + .055 * np.maximum(s.d - .9, 0) + .05 * np.abs(s.r[:, 3]) + .05 * np.clip(s.C[:, 2] - 3.2, 0, 9)); v = np.stack([np.clip(6.2 - 1.15 * s.d, .7, 9) * (1 + .22 * s.r[:, 4]) * np.where(s.C[:, 0] > xw - s.D, 1., .72), 1.0 * s.C[:, 1] * .8 + .6 * s.r[:, 5], np.clip(2.6 - .75 * s.d, -.4, 3)], 1); s.v = v; crack = s.free & (np.abs(y - .55 * np.sin(2.1 * z + .6)) < .62 + .10 * s.r[:, 0]) & (z > .7) & (z < 6.2); s.lag = np.where(crack & (np.abs(z - 3.0) < 2.3), BLOW[1] / FPS + .02 + .03 * np.abs(s.r[:, 3]), s.lag); side = np.where(y >= 0, 1, -1); s.v[:, 1] = side * np.maximum(np.abs(s.v[:, 1]), 1.0 + 1.5 * np.clip(1.5 - np.abs(y), 0, 2)); s.v[:, 0] *= .62
    def places(s, t):
        n = len(s.C); C = s.C.copy(); a = np.zeros(n); f1 = 1 - math.exp(-max(0, t - BLOW[0] / FPS) * 18); f2 = 1 - math.exp(-max(0, t - BLOW[1] / FPS) * 14); w = np.exp(-(s.d / 2.6) ** 2) * s.free
        C[:, 0] += w * (.035 * f1 + .34 * f2) * (.75 + .5 * np.abs(s.r[:, 0])); C[:, 1] += w * f2 * (.11 * s.C[:, 1] + .045 * s.r[:, 1]); C[:, 2] += w * f2 * (.05 * (s.C[:, 2] - 2.) - .02); a += w * (1.2 * f1 + 7. * f2) * s.r[:, 2]
        u = np.maximum(t - s.lag, 0) * s.free; fly = u > 0; z0 = C[:, 2].copy(); lowest = s.S.min(1) * .5; T = (s.v[:, 2] + np.sqrt(np.maximum(s.v[:, 2] ** 2 + 19.6 * np.maximum(z0 - lowest, 0), 0))) / 9.8; ua = np.minimum(u, T); aft = np.maximum(u - T, 0); slide = (1 - np.exp(-aft * 5)) / 5 * .45; C[:, :2] += s.v[:, :2] * (ua + slide)[:, None]; C[:, 2] += s.v[:, 2] * ua - 4.9 * ua ** 2; C[:, 2] = np.where(fly, np.maximum(C[:, 2], lowest), C[:, 2]); a += np.degrees((ua + .3 * slide) * 2.6 * s.r[:, 2] * (1 + .15 * s.d)); return C, a
    def at(s, t):
        C, a = s.places(t); th = np.radians(a); K = s.ax; c, n_ = np.cos(th), np.sin(th); X = np.zeros((len(a), 3, 3)); X[:, 0, 1], X[:, 0, 2], X[:, 1, 0], X[:, 1, 2], X[:, 2, 0], X[:, 2, 1] = -K[:, 2], K[:, 1], K[:, 2], -K[:, 0], -K[:, 1], K[:, 0]; M = np.eye(3) + n_[:, None, None] * X + (1 - c)[:, None, None] * (X @ X); return (np.einsum('nij,nmj->nmi', M, s.V) + C[:, None]).reshape(-1, 3)
    def to(s, t): s.o.to(s.at(t), s.at(t + 1 / FPS))


def wall(frames, tmp):
    import bpy
    f = frames[0]; t = f / FPS; sun = (172., 15.); s, cam = scene(sun=sun, exposure=float(os.environ.get('EXPOSURE', .15)), clouds=.6, cloudseed=4., power=30.); gpu(s); back(s, .11); s.view_settings.white_balance_temperature = 9000; c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces, c_.volume_bounces, c_.volume_biased, c_.volume_step_rate = 6, 3, 10, 4, True, 1.4; g = np.random.RandomState(8); M = LA.stuffs(); OD.stuffs(M); rec = unpack_bull('elephant'); b = bull_for('elephant'); pel = lambda k: float((rec[k]['B'][b.J.index('pelvis')][:3] @ np.append(HIND[0], 1))[0]); K0_ = 95 - (N - 1); k = min(max(f + K0_ - 4, 0), 95); xw = pel(90) + 1.35; W_ = Rampart(xw); W_.to(t); cl = []
    n = Mat('dustcourt'); p = n.node('NewGeometry'); a_, b_ = n.noise(p, .8, 5, .62), n.noise(p, 24., 4, .6); n.set(Base_Color=n.mix(n.map(b_, .4, .7, 0, .5), n.mix(n.map(a_, .35, .65), '#9a7448', '#7d5a36'), '#b9966a'), Roughness=.95, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', a_, .05), n.f('MULTIPLY', b_, .008)), 1., 1.)); x, y = np.arange(-60, 40, .12), np.arange(-26, 26, .12); X, Y = np.meshgrid(x, y, indexing='ij'); p_ = np.stack([X, Y, 0 * X], -1); flat_mesh('court', np.stack([X, Y, .03 * (speck(p_, .7) - .5) + .014 * (speck(p_, 5.) - .5)], -1), OC.grid_faces(len(x), len(y)), n.m)
    k_ = 2200; c = np.stack([xw + .25 + g.gamma(1.5, 1.3, k_), g.normal(size=k_) * 2.2, 0 * g.rand(k_)], 1); z = np.minimum(.02 * g.gamma(1.2, 1.3, k_) + .006, .17); from opening_stone import rocks, turns; R_ = rocks(); B_ = np.stack([R_[i][0] for i in g.randint(12, size=k_)]); Mq = turns(g.normal(size=(k_, 3)), g.uniform(0, 6, k_)); V = (np.einsum('nij,nkj->nki', Mq, B_) * z[:, None, None] + c[:, None] + [0, 0, 1] * (z * .4)[:, None, None]).reshape(-1, 3)
    if t > BLOW[2] / FPS + .5: flat_mesh('rubble', V, np.concatenate([R_[0][1] + 8 * i for i in range(k_)]), plain('rub', '#a58763', .92, .01, 30), {}, smooth=False)
    # dust: from the joints at each blow, then the great cloud of the fall
    def joints(tb, n_, m_, sp):
        i = g.randint(len(W_.C), size=n_); w = np.exp(-(W_.d[i] / 3.1) ** 2); q = W_.C[i] + np.stack([0 * w + W_.D * .5 + .02, g.uniform(-.5, .5, n_) * W_.S[i, 1], np.where(g.rand(n_) < .5, .5, -.5) * W_.S[i, 2]], 1); q[:, 0] = xw + .03; ok = (g.rand(n_) < w) & (W_.C[i, 0] > xw - W_.D); q = q[ok]; nn = len(q); return np.full(nn, tb) + .04 * W_.d[i][ok] + g.exponential(.03, nn), q, np.stack([g.gamma(2., sp, nn), g.normal(size=nn) * .25, g.normal(size=nn) * .22 - .05], 1), np.full(nn, m_)
    L = [joints(BLOW[0] / FPS, 9000, .42, .8), joints(BLOW[1] / FPS, 9000, .55, 1.1)]
    if f >= BLOW[2]:
        i = g.choice(np.flatnonzero(W_.free), 9000); q = W_.C[i] + g.normal(size=(9000, 3)) * [.4, .45, .3]; q[:, 2] = np.abs(q[:, 2]); L.append((W_.lag[i] + g.exponential(.22, 9000), q, np.stack([g.gamma(2., 1.15, 9000), q[:, 1] * .55 + g.normal(size=9000) * .8, g.normal(size=9000) * .6 + .1], 1), np.full(9000, 3.1)))
    q = [np.concatenate([e[i] for e in L]) for i in range(4)]; cl.append(Puffs(*q, ((xw - 5., -7.5, -.15), (xw + 9.5, 7.5, 9.8)), cell=.085, fall=.30, brake=2.4, wind=(.5, -.15, 0), dens=float(os.environ.get('DUST', 1.0)) * (9. if f < BLOW[2] else 2.6 - 1.5 * float(sm(f, 66, 90))), grow=1.6 if f >= BLOW[2] else 1.0, tint='#f6e8d2', seed=9)); nt = cl[-1].mat.node_tree; v_ = next(q_ for q_ in nt.nodes if q_.type == 'PRINCIPLED_VOLUME'); at_ = nt.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'density'; m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = .075 if f < BLOW[2] else .012; nt.links.new(at_.outputs[2], m2.inputs[0]); nt.links.new(m2.outputs[0], v_.inputs['Emission Strength']); v_.inputs['Emission Color'].default_value = (1., .80, .56, 1.)
    l = bpy.data.lights.new('rake', 'AREA'); l.size = 5.; l.energy = 5200; l.color = (1., .74, .46); o = bpy.data.objects.new('rake', l); s.collection.objects.link(o); o.matrix_world = __import__('mathutils').Matrix(look(V3(xw + 2.6, -15., 9.5), V3(xw, 1., 2.2)).tolist())
    # chips
    m_ = 1500; i = g.choice(np.flatnonzero(W_.free), m_); hitb = g.choice(3, m_, p=(.12, .28, .60)); t0 = np.array(BLOW)[hitb] / FPS + .02; age = t - t0; on = age > 0; q = W_.C[i] + [W_.D * .5, 0, 0]; q[:, 0] = xw + .05; v = np.stack([g.gamma(2., 1.7, m_), g.normal(size=m_) * 1.4, g.normal(size=m_) * 1.4 + .8], 1); cpos = lambda tt: np.stack([q[:, 0] + v[:, 0] * np.maximum(tt - t0, 0), q[:, 1] + v[:, 1] * np.maximum(tt - t0, 0), np.maximum(q[:, 2] + v[:, 2] * np.maximum(tt - t0, 0) - 4.9 * np.maximum(tt - t0, 0) ** 2, .02)], 1); zc = np.minimum(.010 * g.gamma(1.4, 1.2, m_) + .004, .06)[on]; Bc = np.stack([R_[k2][0] for k2 in g.randint(12, size=int(on.sum()))])
    if on.any(): mk = lambda tt: (Bc * zc[:, None, None] + cpos(tt)[on][:, None]).reshape(-1, 3); ch = Mover(flat_mesh('chips', mk(t), np.concatenate([R_[0][1] + 8 * i2 for i2 in range(int(on.sum()))]), plain('chip', '#8d7c66', .9), {}, smooth=False)); ch.to(mk(t), mk(t + 1 / FPS))
    if f < BLOW[2] + 6:      # the watch inside, seen from behind: they give the wall its size
        A = unpack('army'); cloth = [A['flag%d' % i].astype(float) for i in range(8)]; old = set(bpy.data.collections); col = LA.Column([], cloth, M, men=9); men = sorted((c for c in bpy.data.collections if c not in old), key=lambda c: int((c.name + '.000').split('.')[1])); col.to(4 + f // 8)
        for q, (x, y, a) in enumerate(((2.4, -4.3, 172), (2.9, -5.5, 186), (1.9, -3.5, 178), (2.9, 3.6, 188), (3.9, 4.7, 176), (4.9, 3.5, 183), (3.3, 5.9, 190), (6.4, 4.6, 180))): q_ = (q * 4 + 1) % 9 or 2; t_ = (4 + f // 8) / FPS; o = bpy.data.objects.new('stand', None); o.instance_type = 'COLLECTION'; o.instance_collection = men[q_]; o.location = (xw + x + LA.Column.OWN[q_] * t_ + .25 * float(sm(f, 0, 50)), y, 0); o.rotation_euler = (0, 0, R(a)); bpy.context.scene.collection.objects.link(o)
    if f > BLOW[2] + 5:      # who comes through
        rug, art = os.path.join(CAST, 'rug.png'), os.path.join(CAST, 'brow.png'); b.rec = rec; b.dress.c = None; b.dress.state = lambda: rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); T = Tusker(b, rug, art); crew = LA.Troupe(OA.Howdah([r['B'] for r in rec], b.J, dress=.0085), M, 'crew'); T.to(rec[k], rec[k + 1]); crew.to(min(k, 95))
        A = unpack('army'); cloth = [A['flag%d' % i].astype(float) for i in range(8)]; old = set(bpy.data.collections); col = LA.Column([], cloth, M, men=9); men = sorted((c for c in bpy.data.collections if c not in old), key=lambda c: int((c.name + '.000').split('.')[1])); col.to(min(f, 90)); xe = pel(k)
        for x in np.arange(xw - 24, xe - 1.2, 1.25):
            for y in np.arange(-5.6, 5.7, 1.0):
                if abs(y) < 1.0 and x > xe - 5.5 or abs(y) > 1.75 and x > xw - 3.2 or -2.7 < y < 5.8 and x > xw - 12.5 or g.rand() < .08: continue
                q = g.randint(9) if g.rand() > .07 else 9 + g.randint(8); o = bpy.data.objects.new('stand', None); o.instance_type = 'COLLECTION'; o.instance_collection = men[q]; o.location = (x + g.normal() * .15 - LA.Column.OWN[q] * f / FPS, y + g.normal() * .12, 0); bpy.context.scene.collection.objects.link(o)
        for q, (x, y) in enumerate(((-.7, -1.62), (-.4, 1.60), (-1.9, -1.55), (-1.7, 1.62))): q_ = (q * 2 + 1) % 9; o = bpy.data.objects.new('stand', None); o.instance_type = 'COLLECTION'; o.instance_collection = men[q_]; o.location = (xw + x - 1.25 * (N - f) / FPS * .6 + LA.Column.OWN[q_] * 0, y, .05); bpy.context.scene.collection.objects.link(o)
        Kq = unpack('horses'); rd = riders(Kq, dressed=False)
        for i, (x, y) in enumerate(((-4.7, 2.72), (-7.6, 3.75), (-10.4, 4.5), (-7.2, 2.2))): r = rd[i + 1]; e = min(f, 90); tr = LA.Troupe(r, M, 'rd%d' % i); tr.to(e); hx = r.gait.x0 + r.gait.v * (e / FPS - r.gait.t0); [o.__setattr__('location', (xw + x - hx, y - r.gait.y0, 0)) for o in tr.ob]
    G_ = LA.Grove(); [G_.put(('khejri', 'neem')[i % 2], -g.uniform(50, 260), g.uniform(-90, 90), g.uniform(.9, 1.3), g.uniform(0, 6.28), i % 9, 0) for i in range(40)]; LA.haze(sun, clear=24., low=70., far=500.)
    q = f / N; sh = float(sm(f, BLOW[1], N)); at = V3(xw + 11.2 - 1.2 * sh, -2.3 + .6 * sh, 1.15 - .15 * sh); to = V3(xw - .2, .10, 3.0 - .25 * sh); cam.data.lens = 28; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 5.6; cam.data.dof.focus_distance = 11. - 2.8 * sh; return s, cam, look(at, to), cl


def draw(what, frames):
    d = os.path.join(OUT, what); os.makedirs(d, exist_ok=True)
    for f in frames:
        png = os.path.join(d, '%04d.png' % f)
        if os.path.exists(png): continue
        import bpy
        t0 = time.time(); tmp = tempfile.mkdtemp(); s, cam, eye, cl = dict(volley=volley, wall=wall)[what]([f], tmp); files = []; t1 = time.time()
        for i, c in enumerate(cl): vd = os.path.join(tmp, 'c%d.vdb' % i); c.to(f / FPS, vd); files.append(vd)
        rail(cam, (eye, eye)); s.frame_set(1); s.cycles.seed = f; s.render.motion_blur_shutter = .5; s.render.filepath = png + '.part.png'; shoot(png); [os.remove(v) for v in files]; print('picture', f, 'built', round(t1 - t0), 's, all', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    L = []
    for q in sys.argv[4].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
    draw(sys.argv[3], L)
