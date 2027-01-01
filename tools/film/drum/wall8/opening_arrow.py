"""Opening 4, "the arrow": a long bamboo bow is drawn, very near; release; we fly beside the arrow over the army, against the evening sun, until it strikes a shield that fills the picture.

    BL=<tools/blender> CAST=<folder of figures> python opening_arrow.py draw <out> arrow 0-125        W=1280 SAMPLES=64 BLUR=1
Pictures 0-13 the string hand, 14-23 the bow hand, 24-31 the release, 32-122 the flight, 123-125 the shield; after that the picture is black (made by the script that joins picture and sound).
The army goes towards +y, the sun stands before us. Whatever is there many times is one moving figure in a collection, set down at many places.
"""
import sys, os, math, time, tempfile
import numpy as np
if __name__ == '__main__' and len(sys.argv) < 5: sys.exit(__doc__)
sys.path.insert(0, os.environ.get('BL', '.')); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
from opening_stone import Puffs, gpu, sm
import opening_film as FI
from opening_film import *
import opening_army as OA, opening_hands as OH, opening_land as LA, opening_dress as OD
from opening_people import Man

SUN = (82., 8.5); LINE = 90.; LET, FLY, HIT = 28, 32, 122      # release, first picture of the flight, the picture in which it strikes
P0 = V3(0, -6., 1.50)


# ------------------------------------------------------------------ the way of the arrow
def way():
    n = 150; v = np.interp(np.arange(n), [0, FLY, 96, 112, HIT, n], [27, 27, 27, 9, 7, 7]) / FPS; y = np.r_[0, np.cumsum(v)]; y = y - y[HIT] + LINE; q = np.clip((y - y[FLY]) / (LINE - y[FLY]), 0, 1); z = 2.6 + 3.1 * np.sin(math.pi * q ** .80) ** .9 * (1 - .25 * q) ; z = z * (1 - q ** 5) + 1.36 * q ** 5; return y, z
WY, WZ = way()
def arrow_at(f):
    """Tip of the arrow and its direction, at the picture f (may be a part of one)."""
    f = min(f, HIT + .0); a = lambda W, q: float(np.interp(q, np.arange(len(W)), W)); p = V3(0, a(WY, f), a(WZ, f)); d = V3(0, a(WY, f + .5) - a(WY, f - .5), a(WZ, f + .5) - a(WZ, f - .5)); return p, d / np.linalg.norm(d)


# ------------------------------------------------------------------ bow, arrow, hands
def bamboo():
    n = Mat('bamboo'); r = n.attr('rest'); x = n.node('SeparateXYZ', r).node.outputs; fib = n.noise(n.v('MULTIPLY', r, (260., 260., 5.)), 1., 4, .6); big = n.noise(r, 9., 5, .65); c = n.mix(n.map(fib, .35, .65), '#7d5426', '#b98a48'); c = n.mix(n.map(big, .45, .7, 0, .6), c, '#4c2f16'); return n.set(Base_Color=c, Roughness=n.map(big, .3, .7, .32, .55), Coat_Weight=.25, Coat_Roughness=.25, Normal=n.bump(n.f('MULTIPLY', fib, .0006), 1., 1.))
def thread(name, col, turns=900.): n = Mat(name); x = n.node('SeparateXYZ', n.attr('rest')).node.outputs; w = n.f('SINE', n.f('ADD', n.f('MULTIPLY', x[2], turns), n.f('MULTIPLY', x[0], 400.))); return n.set(Base_Color=n.mix(n.map(w, -1, 1), tuple(lin(col) * .45), col), Roughness=.8, Normal=n.bump(n.f('MULTIPLY', w, .0004), 1., 1.), Sheen_Weight=.2)
def skin_mat():
    n = Mat('flesh'); r = n.attr('rest'); a = n.noise(r, 60., 5, .65); b = n.noise(r, 420., 3, .6); k = n.cracks(n.v('ADD', r, n.v('SCALE', n.noise(r, 90., 2, out=1), .004)), 330.); c = n.mix(n.map(a, .35, .68), '#5b3320', '#7c4b30'); c = n.mix(n.map(n.noise(r, 26., 5, .7), .50, .78, 0, .22), c, '#a07a58'); h = n.f('ADD', n.f('MULTIPLY', n.map(k, 0, .12), .00007), n.f('ADD', n.f('MULTIPLY', b, .00007), n.f('MULTIPLY', a, .0009))); return n.set(Base_Color=c, Roughness=.64, Subsurface_Weight=.05, Subsurface_Radius=(.012, .005, .003), Subsurface_Scale=1., Specular_IOR_Level=.4, Normal=n.bump(h, 1., 1.))


def hand(pose, sd, arm=.30, cell=.0021):
    """One hand and forearm with one skin: every bone a soft cone, sinews and knuckles, all grown together. Wrist at the origin, z along the fingers, x out of the palm, y to the thumb."""
    H = OH.places('h', np.eye(4), pose); at = lambda k, q: (H[k] @ np.append(q, 1))[:3]; B = []
    for i, (y, z, L, r) in enumerate(OH.FING):
        for j in range(3): a, b = at('h.%d.%d' % (i, j), (0, 0, 0)), at('h.%d.%d' % (i, j), (0, 0, L[j])); B.append((a, b, r * (1.06, .98, .90)[j], r * (.97, .90, .74)[j]))
        B.append((V3(-.004, y * .62, .012), V3(-.003, y, z), .0135, .0118))      # the bones of the hand
    for j in range(3): r = OH.THUMB[2]; B.append((at('h.4.%d' % j, (0, 0, 0)), at('h.4.%d' % j, (0, 0, OH.THUMB[1][j])), r * (1.45, 1.05, .98)[j], r * (1.05, .98, .80)[j]))
    pts = np.array([q for b in B for q in b[:2]]); lo, hi = np.minimum(pts.min(0) - .022, (-.05, -.055, -arm)), np.maximum(pts.max(0) + .022, (.05, .055, 0))
    def f(P):
        out = None
        for k, (a, b, r1, r2) in enumerate(B): d = cone(P, a, b, r1, r2); out = d if out is None else smin(out, d, .0045 if k % 4 != 3 else .011)
        out = smin(out, egg(P, (.006, -.002, .046), (.017, .036, .046)), .012); out = smin(out, egg(P, (.012, .026, .030), (.016, .018, .030)), .010); w = cone([P[0] * 1.32, P[1], P[2]], (0, 0, .012), (0, .0, -.05), .0275, .0265); w = smin(w, cone([P[0] * 1.15, P[1], P[2]], (0, 0, -.05), (0, 0, -arm), .0270, .0440), .03); return smin(out, w, .016)
    V, F = OA.solid(f, lo, hi, cell); return V * [1, 1, 1], F, H
HOOK = dict(f=((26, 78, 40), (30, 80, 42), (30, 80, 42), (70, 86, 50)), spread=(2, 0, 0, -3), thumb=(22, 50, 60, 22, 30))
LOOSE = dict(f=((16, 34, 18), (18, 36, 20), (20, 38, 22), (40, 56, 30)), spread=(6, 2, -2, -7), thumb=(34, 30, 40, 12, 18))


class Bow:
    """Of male bamboo, as long as a man is high, with the knots of the cane, bound at the grip and near the ends; string of twisted fibre. x: where it shoots, z: up along the bow."""
    HALF, BRACE = .92, .17
    def __init__(s):
        s.u = np.linspace(-1, 1, 260); s.S = None; s.S = s.curve(.0)[1]; P, F = s.wood(0.); r = np.stack([P[:, 0], P[:, 1], np.repeat(s.u * s.HALF, 16)], 1); s.w = Mover(flat_mesh('bow', P, F, bamboo(), dict(rest=r))); P, F = s.cord(0., 0., 0.); z = np.repeat(np.linspace(0, 1.8, len(P) // 7), 7); a = np.tile(np.arange(7) / 7, len(P) // 7); s.c = Mover(flat_mesh('cord', P, F, thread('string', '#c9b48a', 1500.), dict(rest=np.stack([a * .004, a, z], 1)))); s.b = []
        for a, b, col in ((-.085, .075, '#5d1c14'), (.80, .845, '#7a1f18'), (-.845, -.80, '#7a1f18'), (.43, .455, '#8a6a2a'), (-.455, -.43, '#8a6a2a')): P, F = s.wrap(0., a, b); s.b.append((Mover(flat_mesh('wrap', P, F, thread('silk', col), dict(rest=np.stack([P[:, 0], P[:, 1], np.repeat(np.linspace(a, b, 30), 16)], 1)))), a, b))
    def curve(s, d):
        """Middle line of the wood when the string is drawn d metres beyond its rest; half the length of the string."""
        th0 = .40
        def ends(th): R_ = s.HALF / th; return R_ * math.sin(th), R_ * (1 - math.cos(th))
        if s.S is None: z, x = ends(th0); return None, z
        lo, hi = th0, 1.75; X0 = ends(th0)[1]; goal = X0 + d
        for _ in range(40):
            m = (lo + hi) / 2; z, x = ends(m); n = x + math.sqrt(max(s.S ** 2 - z * z, 0)); lo, hi = (m, hi) if n < goal else (lo, m)
        th = (lo + hi) / 2 if d > 1e-4 else th0; a = s.u * th; R_ = s.HALF / th; return np.stack([-R_ * (1 - np.cos(a)), 0 * a, R_ * np.sin(a)], 1), goal
    def r(s, u): u = np.abs(u); knots = sum(np.exp(-((u * s.HALF - k) / .006) ** 2) for k in (.14, .33, .53, .72, .87)); return (.0165 - .0075 * u ** 1.5) * (1 + .13 * knots)
    def wood(s, d): c, _ = s.curve(d); P, F = OA.tube(c, s.r(s.u), 16); return P, F
    def wrap(s, d, a, b): c, _ = s.curve(d); q = np.linspace(a, b, 30); u = q / s.HALF; m = np.stack([np.interp(u, s.u, c[:, k]) for k in range(3)], 1); P, F = OA.tube(m, s.r(u) + .0014 * np.sqrt(np.clip(1 - np.linspace(-1, 1, 30) ** 8, 0, 1)), 16); return P, F
    def nock(s, d): return V3(-(s.curve(d)[1]), 0, 0)
    def cord(s, d, amp, ph):
        c, n = s.curve(d); q = np.linspace(0, 1, 60)[:, None]; m = V3(-n, 0, 0); L = np.concatenate([c[0] + (m - c[0]) * q, (m + (c[-1] - m) * q)[1:]]); e = np.linspace(0, 1, len(L)); L[:, 0] += amp * np.sin(math.pi * e) * math.sin(ph) + .4 * amp * np.sin(3 * math.pi * e) * math.sin(2.7 * ph); L[:, 1] += .3 * amp * np.sin(2 * math.pi * e) * math.cos(1.6 * ph); return OA.tube(L, np.interp(np.abs(e - .5), (0, .03, .035, .5), (.0024, .0024, .0017, .0017)), 7)


def arrow_parts():
    """Reed shaft, iron leaf head with its socket, three grey feathers bound with thread. The tip is at the origin, z points where it flies."""
    L = .90; z = np.linspace(-L, -.055, 60); kn = sum(np.exp(-((z + k) / .004) ** 2) for k in (.22, .47, .71)); P, F = OA.tube(np.stack([0 * z, 0 * z, z], 1), .0044 * (1 + .22 * kn), 12); out = [('shaft', P, F, bamboo(), {})]; iron = Mat('head'); r = iron.attr('rest'); g = iron.noise(r, 90., 5, .7); iron.set(Base_Color=iron.mix(iron.map(g, .42, .66), '#8e8a84', '#3f342b'), Metallic=.92, Roughness=iron.map(g, .35, .7, .24, .55), Normal=iron.bump(g, .0006, 1.))
    q = np.array([(-.085, .0052, 1), (-.055, .0058, 1), (-.050, .0050, .8), (-.043, .0085, .42), (-.030, .0110, .30), (-.018, .0088, .28), (-.008, .0045, .30), (0, .0003, .5)]); t = np.linspace(q[0, 0], 0, 40); P, F = OA.tube(np.stack([0 * t, 0 * t, t], 1), np.interp(t, q[:, 0], q[:, 1]), 16); P[:, 1] *= np.interp(P[:, 2], q[:, 0], q[:, 2]); out.append(('iron', P, F, iron.m, {}))
    n = Mat('feather'); r = n.attr('at'); x = n.node('SeparateXYZ', r).node.outputs; barb = n.noise(n.node('CombineXYZ', n.f('ADD', n.f('MULTIPLY', x[0], 150.), n.f('MULTIPLY', x[1], 26.)), n.f('MULTIPLY', x[1], 1.2), 0.), 1., 3, .6); bar = n.f('SINE', n.f('ADD', n.f('MULTIPLY', x[0], 26.), n.f('MULTIPLY', x[1], 4.))); c = n.mix(n.map(barb, .3, .7), '#6f6558', '#b9ab95'); c = n.mix(n.map(bar, .2, .6, 0, .75), c, '#3a3029'); n.set(Base_Color=c, Roughness=.75, Normal=n.bump(n.f('MULTIPLY', barb, .0008), 1., 1.)); tr = n.node('BsdfTranslucent', c); m = n.N.new('ShaderNodeMixShader'); m.inputs[0].default_value = .45; n.L.new(n.b.outputs[0], m.inputs[1]); n.L.new(tr, m.inputs[2]); n.L.new(m.outputs[0], n.o.inputs[0]); g = np.random.RandomState(4)
    for k in range(3):
        a = k * 2 * math.pi / 3 + .4; u, v = np.meshgrid(np.linspace(0, 1, 46), np.linspace(0, 1, 7), indexing='ij'); h = .0165 * np.interp(u, (0, .10, .55, .93, 1), (.15, .98, .85, .42, .04)) * (1 - .10 * (g.rand(46)[:, None] > .86) * v); z = -L + .035 + .165 * u - .010 * v; o = .0040 + h * v; tw = a + .10 * v + .22 * u; P = np.stack([o * np.cos(tw), o * np.sin(tw), z], -1); out.append(('feather', P, OC.grid_faces(46, 7), n.m, dict(at=np.stack([u, v, 0 * u], -1).reshape(-1, 3))))
    for a, b in ((-L + .015, -L + .036), (-L + .198, -L + .215), (-.095, -.070)): z = np.linspace(a, b, 14); P, F = OA.tube(np.stack([0 * z, 0 * z, z], 1), .0052 + .0009 * np.sqrt(np.clip(1 - np.linspace(-1, 1, 14) ** 6, 0, 1)), 12); out.append(('bind', P, F, thread('red', '#7a1f18', 2600.), {}))
    return out
class Arrow:
    def __init__(s): s.p = [(np.asarray(P, float).reshape(-1, 3), Mover(flat_mesh('arrow_' + n, P, F, m, {**dict(rest=np.asarray(P).reshape(-1, 3)), **a}))) for n, P, F, m, a in arrow_parts()]
    def at(s, V, tip, d, roll, bend, ph):
        d = d / np.linalg.norm(d); x = np.cross((0, 0, 1.), d) if abs(d[2]) < .95 else V3(1, 0, 0); x /= np.linalg.norm(x); y = np.cross(d, x); c, q = math.cos(roll), math.sin(roll); a, b = V[:, 0] * c - V[:, 1] * q, V[:, 0] * q + V[:, 1] * c; a = a + bend * np.sin(math.pi * V[:, 2] / -.90 * 1.35 - .5) * math.sin(ph); return tip + a[:, None] * x + b[:, None] * y + V[:, 2:] * d
    def to(s, A, B): [m.to(s.at(V, *A), s.at(V, *B)) for V, m in s.p]
    def show(s, on): [setattr(m.o, 'hide_render', not on) for _, m in s.p]


# ------------------------------------------------------------------ figures that are set down many times
class Kit:
    """Everything that make() puts into the scene goes into a collection of its own and is shown at places: 4x4 as a function of the picture, or fixed."""
    def __init__(s, name, make):
        import bpy
        old = set(bpy.context.scene.collection.objects); s.m = make(); c = s.c = bpy.data.collections.new(name)
        for o in [o for o in bpy.context.scene.collection.objects if o not in old]: bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
        s.run = []
    def put(s, where):
        import bpy
        o = bpy.data.objects.new('stand', None); o.instance_type = 'COLLECTION'; o.instance_collection = s.c; bpy.context.scene.collection.objects.link(o)
        if callable(where): s.run.append((o, where))
        else: from mathutils import Matrix; o.matrix_world = Matrix(where.tolist())
    def go(s, f): [rail(o, (w(f), w(f + 1))) for o, w in s.run]
def set_at(x, y, turn=90., z=None, k=1.): return move((x, y, land_at(x, y) * .5 if z is None else z)) @ rot('z', turn) @ np.diag((k, k, k, 1.))


class Car:
    """A light war chariot as on the old reliefs: rounded breast of wood and hide with bronze flowers, two wheels of sixteen spokes, one pole, two horses; a driver with the reins, a man with a banner behind him."""
    def __init__(s, pair, M, cloth, flag, seed):
        T = s.T = OA.Things(); g = np.random.RandomState(seed); s.pair = pair; s.off = ((.0, .47), (.10, -.47)); a = np.linspace(-1.95, 1.95, 44); u = np.linspace(0, 1, 9); A, U = np.meshgrid(a, u, indexing='ij'); rx, ry = .62, .56; h = .72 + .16 * np.cos(A / 1.95 * 1.2); P = np.stack([rx * np.cos(A) * (1 + .10 * np.sin(math.pi * U)) - .05, ry * np.sin(A) * (1 + .10 * np.sin(math.pi * U)), .62 + h * U], -1).reshape(-1, 3); T.add('breast', P, OC.grid_faces(44, 9), 'leather', ('#6d2016', '#27364a', '#7a4a1c')[seed % 3], 'car', dust=.2)
        for k in (0, 4, 8): T.add('rail', *OA.tube(P.reshape(44, 9, 3)[:, k], .022 if k else .03, 8), 'wood', '#6b4524', 'car', dust=.15)
        for i in range(3, 44, 6): c = P.reshape(44, 9, 3)[i, 4]; o = c - [-.05, 0, c[2]]; o /= np.linalg.norm(o); V, F = OA.turned([(0, .075), (.010, .070), (.018, .045), (.034, .030), (.038, .001)], 16); z = o; x = np.cross((0, 0, 1), z); Q = np.stack([x, np.cross(z, x), z], 1); T.add('flower', V @ Q.T + c, F, 'brass', '#b98a3a', 'car', dust=.05)
        V, F = OA.solid(lambda P_: np.maximum(np.maximum(abs(P_[0] + .05) - .60, abs(P_[1]) - .54), abs(P_[2] - .60) - .03), (-.72, -.6, .52), (.62, .6, .68), .03); T.add('floor', V, F, 'wood', '#5a3a20', 'car'); T.add('axle', *OA.tube([(-.10, -.92, .56), (-.10, .92, .56)], .035, 10), 'wood', '#4c3019', 'car'); q = np.linspace(0, 1, 16)[:, None]; pole = V3(.3, 0, .58) + (V3(3.05, 0, 1.40) - V3(.3, 0, .58)) * q; pole[:, 2] += .12 * np.sin(math.pi * q[:, 0]); T.add('pole', *OA.tube(pole, .034, 10), 'wood', '#6b4524', 'car'); T.add('yoke', *OA.tube([(3.05, y, 1.44 + .10 * math.cos(y * 5)) for y in np.linspace(-.72, .72, 15)], .030, 9), 'wood', '#6b4524', 'car')
        for sd in (1, -1):
            w = 'w%d' % sd; b = np.linspace(0, 2 * math.pi, 49); T.add('rim', *OA.tube(np.stack([.52 * np.cos(b), 0 * b, .52 * np.sin(b)], 1), .032, 9), 'wood', '#5a3a20', w, dust=.35); T.add('tyre', *OA.tube(np.stack([.55 * np.cos(b), 0 * b, .55 * np.sin(b)], 1), .012, 6), 'iron', '#5d5650', w, dust=.35); T.add('hub', *OA.tube([(0, y, 0) for y in (-.10, -.08, 0, .08, .10)], (.05, .075, .085, .075, .04), 14), 'wood', '#6d2016', w); [T.add('spoke', *OA.tube([(.07 * math.cos(q_), 0, .07 * math.sin(q_)), (.50 * math.cos(q_), 0, .50 * math.sin(q_))], (.020, .015), 7), 'wood', '#8a5c2e', w, dust=.25) for q_ in np.arange(16) * math.pi / 8]
        s.men = [Man('bearer', 311 + seed, .018), Man('archer', 331 + seed, .018)]; z = np.linspace(-1.2, 2.3, 24); T.add('staff', *OA.tube(np.stack([0 * z, 0 * z, z], 1), .018, 8), 'wood', '#5a2a1c', 'staff'); s.cloth = cloth
        s.keep = []; s.stat = []
        for r in pair:
            st = r.static(); own = len(r.p); s.keep.append(own); s.stat += st[:own]
        s.stat += [dict(name=n, F=F, mat=m, rest=V, col=c) for q in s.men for n, V, F, W_, m, c in q.parts] + T.static(); f0 = OA.tube(np.arange(20)[:, None] * [.01, 0, 0], .008, 6)[1]; s.stat += [dict(name='rein', F=f0, mat='leather', rest=np.zeros((120, 3), np.float32), col=np.repeat(OA.lin3('#2e1a10')[None], 120, 0)) for _ in range(4)]
        s.tr = LA.Troupe(s, M, 'car'); s.fl = Mover(flat_mesh('carflag', cloth[0], OC.grid_faces(33, 21), LA.flag_plain('carflag%d' % seed, LA.FLAGS[flag][3], '#b98a3a'), dict(at=np.c_[rider_uv(), 0 * rider_uv()[:, :1]])))
    def static(s): return s.stat
    def body(s, k):
        t = k / FPS; b = .018 * math.sin(23 * t) + .012 * math.sin(37 * t + 1); return move((-2.75, 0, 0)) @ about((0, 0, .56), rot('y', 1.6 * math.sin(17 * t)), rot('x', 1.2 * math.sin(13 * t + 1))) @ move((0, 0, b))
    def at(s, k):
        t = k / FPS; out = []; bits = []
        for r, own, (dx, dy) in zip(s.pair, s.keep, s.off): o = V3(dx - r.gait.x0 - r.gait.v * (t - r.gait.t0), dy - r.gait.y0, 0); P = r.at(k); out += [q + o for q in P[:own]]; B = r.places(k); bits += [B[3](sd) + o for sd in (1, -1)]
        C = s.body(k); pl = {'car': C}
        for sd in (1, -1): pl['w%d' % sd] = move((-2.85, sd * .74, .56)) @ rot('y', math.degrees(8. * t / .55))
        hands = [OA.put(C, V3(.42, sd * .13, 1.55)) for sd in (1, -1)]; m, n = s.men; f = lambda q, x, y, carry: q.march(.35, C[0, 3] + x, y, 0., 1.1, carry=carry)
        Bm = m.march(.35, 0., 0., 0., 1.1, carry={1: ((.34, .12, 1.08), (-.4, .8, -.5)), -1: ((.34, -.12, 1.08), (-.4, .8, -.5))}); Bn = n.march(.60, 0., 0., 0., 1.1, carry={-1: ((.20, -.16, 1.30), (-.4, .8, -.5)), 1: ((.24, -.02, 1.05), (-.4, .8, -.5))}); D, E = C @ move((.16, .05, .62)), C @ move((-.36, -.05, .62)) @ rot('x', 2 * math.sin(3 * t)); out += [OA.put(D, V) for V in m.mesh(Bm)] + [OA.put(E, V) for V in n.mesh(Bn)]; pl['staff'] = E @ n.grip(Bn, -1, V3(-.10, 0, 1)); s.tip = (pl['staff'] @ np.array((0, 0, 2.3, 1.)))[:3]; out += s.T.at(pl); hd = [OA.put(D, m.grip(Bm, sd)[:3, 3]) for sd in (1, -1)]; q = np.linspace(0, 1, 20)[:, None]
        for i, b in enumerate(bits): e = hd[0 if i < 2 else 1]; c = b + (e - b) * q; c[:, 2] -= .10 * np.sin(math.pi * q[:, 0]) * (1 + .25 * math.sin(9 * t + i)); out.append(OA.tube(c, .008, 6)[0])
        return out
    def to(s, f): s.tr.to(f); a = s.cloth; T0, T1 = (s.at(k) and s.tip for k in (f, f + 1)); s.fl.to(a[f] + T0 - s.top, a[f + 1] + T1 - s.top)


def shield_near(where):
    """The shield that is struck: hide laid over a dome, lacquered dark red, worn, with a rolled rim, four bronze bosses, a painted ring of leaves, old cuts."""
    r0 = .46; n = 150; q = np.linspace(0, 1, n); a = np.linspace(0, 2 * math.pi, 240, endpoint=False); Q, A = np.meshgrid(q, a, indexing='ij'); x, y = r0 * Q * np.cos(A), r0 * Q * np.sin(A); p = np.stack([x, y, 0 * x], -1); z = .125 * (1 - Q ** 2.1) + .004 * (speck(p, 14.) - .5) + .0025 * (speck(p, 45.) - .5) + .012 * np.exp(-((Q - .975) / .020) ** 2); g = np.random.RandomState(5)
    for _ in range(16): c, b, l = g.uniform(-.34, .34, 2), g.uniform(0, 3.14), g.uniform(.05, .16); u, v = (x - c[0]) * math.cos(b) + (y - c[1]) * math.sin(b), -(x - c[0]) * math.sin(b) + (y - c[1]) * math.cos(b); z -= .0035 * np.exp(-(v / .0022) ** 2) * (np.abs(u) < l / 2)
    P = np.stack([x, y, z], -1).reshape(-1, 3); i = np.arange(n * 240).reshape(n, 240); F = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
    m = Mat('lacquer'); r = m.attr('rest'); pol = m.node('SeparateXYZ', m.attr('pol')).node.outputs; w1, w2 = m.noise(r, 7., 6, .7), m.noise(r, 60., 4, .65); c = m.mix(m.map(w1, .35, .7), '#4a120d', '#6e1d13'); petal = m.f('ABSOLUTE', m.f('SINE', m.f('MULTIPLY', pol[1], 10.))); band = m.f('MULTIPLY', m.map(pol[0], .60, .615), m.map(pol[0], .80, .785)); leaf = m.f('MULTIPLY', band, m.map(m.f('SUBTRACT', petal, m.f('MULTIPLY', m.f('ABSOLUTE', m.f('SUBTRACT', pol[0], .70)), 7.)), .18, .24)); line = m.f('ADD', m.map(m.f('ABSOLUTE', m.f('SUBTRACT', pol[0], .575)), .006, .009, 1., 0.), m.map(m.f('ABSOLUTE', m.f('SUBTRACT', pol[0], .835)), .006, .009, 1., 0.)); worn = m.map(m.noise(r, 22., 6, .72), .40, .58, 1., 0.); c = m.mix(m.f('MULTIPLY', m.f('MAXIMUM', leaf, line), m.f('ADD', .25, m.f('MULTIPLY', worn, .7))), c, '#c29a4e'); c = m.mix(m.map(w2, .55, .75, 0, .6), c, '#1d0c08'); c = m.mix(m.map(w1, .55, .75, 0, .45), c, '#9a7a58'); m.set(Base_Color=c, Roughness=m.map(w1, .35, .7, .34, .75), Coat_Weight=.3, Coat_Roughness=.3, Normal=m.bump(m.f('ADD', m.f('MULTIPLY', w2, .0012), m.f('MULTIPLY', m.noise(r, 300., 3), .0004)), 1., 1.)); o = [flat_mesh('hero', P, F, m.m, dict(rest=P, pol=np.stack([Q, A, 0 * A], -1).reshape(-1, 3)))]
    br = Mat('bronze'); r = br.attr('rest'); g_ = br.noise(r, 60., 5, .65); br.set(Base_Color=br.mix(br.map(g_, .42, .66), '#c08a42', '#5b3c1c'), Metallic=.95, Roughness=br.map(g_, .35, .7, .24, .5), Normal=br.bump(g_, .0012, 1.)); V, F = OA.turned([(-.004, .050), (.003, .049), (.006, .042), (.018, .036), (.030, .022), (.036, .008), (.037, .0005)], 40)
    for k in range(4): b = k * math.pi / 2 + .78; X = V + [.20 * math.cos(b), .20 * math.sin(b), .100]; o.append(flat_mesh('boss', X, F, br.m, dict(rest=X)))
    from mathutils import Matrix
    for q in o: q.matrix_world = Matrix(where.tolist())
    return o


# ------------------------------------------------------------------ all of it
def make(frames):
    import bpy
    tmp = tempfile.mkdtemp(); near = min(frames) < FLY; far = max(frames) >= FLY; s, cam = scene(sun=SUN, exposure=float(os.environ.get('EXPOSURE', -.75)), clouds=.7, cloudseed=8., power=30.); gpu(s); s.render.motion_blur_shutter = float(os.environ.get('SHUTTER', .45)); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.transparent_max_bounces, c_.volume_biased, c_.volume_step_rate = 4, 2, 10, True, 1.6; cam.data.dof.use_dof = True; cam.data.clip_start = .02; g = np.random.RandomState(14); tick = []
    M = LA.stuffs(); OD.stuffs(M); A = unpack('army'); cloth = [A['flag%d' % i].astype(float) for i in range(8)]; before = set(bpy.data.collections); objs = set(bpy.context.scene.collection.objects); col = LA.Column([], cloth, M, men=9); men = sorted((c for c in bpy.data.collections if c not in before), key=lambda c: int((c.name + '.000').split('.')[1])); kf = lambda f: min(max(f - FLY + 2, 0), 94) if far else min(f, 94); tick.append(lambda f: col.to(kf(f)))
    def stand(q, x, y, turn=90., k=1.):
        o = bpy.data.objects.new('stand', None); o.instance_type = 'COLLECTION'; o.instance_collection = men[q]; o.location = (x, y, land_at(x, y) * .5); o.rotation_euler = (0, 0, R(turn)); o.scale = (k,) * 3; bpy.context.scene.collection.objects.link(o)
    BULLS = [(3.5, 15., 0), (-4.3, 24., 1), (3.9, 33., 1), (-4.6, 46., 0), (4.2, 56., 0), (11., 30., 0), (-12., 40., 0), (14., 52., 1), (-15., 62., 1), (20., 40., 0)]; CARS = [(6.6, 25., 0), (-7.2, 36., 1), (7.4, 56., 1)]
    clear_ = lambda x, y: all(abs(x - a) > 2.3 or abs(y - b) > 4.6 for a, b, _ in BULLS) and all(abs(x - a) > 1.9 or not -6 < y - b < 36 for a, b, _ in CARS)
    for y in np.arange(-1.5 if near else 3., 74., 1.55):
        for x in np.arange(-34, 34.1, 1.15):
            if abs(x) > 5 + .75 * (y + 14): continue
            X, Y = x + g.normal() * .13, y + g.normal() * .16
            if g.rand() < .93 and clear_(X, Y): q = g.randint(9) if g.rand() > (.045 if abs(X) > 2.2 else 0) else 9 + g.randint(8); stand(q, X, Y)
    for x, y, q in ((2.5, 12, 9), (-2.6, 20, 11), (2.3, 30, 14), (-2.5, 36, 12), (2.7, 48, 10), (-2.4, 45, 16), (2.4, 57, 13), (-2.7, 66, 9), (3.0, 71, 15)): stand(q, x, y)
    for y in (LINE + .55, LINE + 1.9, LINE + 3.2):      # those who wait on the other side
        for x in np.arange(-24, 24.1, .92):
            if abs(x) > .3 or y > LINE + 1: q = g.randint(9) if g.rand() > .06 else 9 + g.randint(8); stand(q, x + g.normal() * .05, y + g.normal() * .08 + LA.Column.OWN[q] * (HIT - FLY + 2) / FPS, -90 + g.normal() * 2)
    stand(3, .06, LINE + .80 + LA.Column.OWN[3] * (HIT - FLY + 2) / FPS, -90)
    if far or not os.environ.get('LEAN'):
        rec = unpack_bull('elephant'); rug, art = os.path.join(CAST, 'rug.png'), os.path.join(CAST, 'brow.png')
        def bull(k0):
            b = bull_for('elephant'); b.rec = rec; b.dress.c = None; b.dress.state = lambda: rec[0]['dress']; u, w = np.meshgrid(np.linspace(0, 1, b.dress.nu), np.linspace(0, 1, b.dress.nv), indexing='ij'); b.dress.uv = np.stack([u.ravel(), w.ravel()], 1); T = Tusker(b, rug, art); crew = LA.Troupe(OA.Howdah([r['B'] for r in rec], b.J, seed=k0 % 3, dress=.011), M, 'crew'); return lambda f: (T.to(rec[min(kf(f) // 1 + k0, 95)], rec[min(kf(f) + k0 + 1, 96)]), crew.to(min(kf(f) + k0, 95)))
        kits = [Kit('bull%d' % k, lambda k=k: bull(k)) for k in (0, 4)]; [kits[i].put(set_at(x, y, 90 + g.normal() * 3)) for x, y, i in BULLS]; [tick.append(k.m) for k in kits]
    if far:
        K = unpack('horses'); rd = riders(K, dressed=False); fl = [K['flag%d' % i].astype(float) for i, h in enumerate(HORSES) if h[4] is not None]
        for i, (x, y, j) in enumerate(CARS):
            if i < 2: kit = Kit('car%d' % i, lambda: Car((rd[2 * i], rd[2 * i + 1]), M, fl[i], i, i)); kit.m.top = V3(0, 0, 0); tick.append(lambda f, kit=kit: kit.m.to(kf(f))); kits.append(kit)
            kits[2 + (i if i < 2 else 0)].put(lambda f, x=x, y=y: set_at(x, y + 8. * (f - FLY) / FPS, 90, z=.02)); 
    turn_ = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]) @ rot('x', 7); held = lambda f: move((0, LINE + .125 + LA.Column.OWN[3] * max(HIT - f, 0) / FPS, 1.36 + .012 * math.sin(f * .52))) @ turn_; hero = shield_near(held(HIT)); tick.append(lambda f: [rail(o_, (held(f), held(f + 1))) for o_ in hero])      # it comes forward with the man who carries it
    # the land
    ground(-42, 42, -14, 108, .16); G_ = LA.Grove()
    for kind, n, a, b in (('khejri', 60, .8, 1.2), ('neem', 26, .85, 1.2), ('date', 18, .9, 1.2), ('bush', 90, .8, 1.7)):
        for _ in range(n): y = 118 + 420 * g.rand() ** 1.6; x = g.uniform(-1, 1) * (30 + .75 * y); G_.put(kind, x, y, g.uniform(a, b), g.uniform(0, 6.28), g.randint(9), -.3)
    X, Y, Z = LA.ridge(900., 270., 150., -900, 900, 3); LA.fort(X, Y, Z, -420., -120.); LA.ridge(2100., 620., 380., -2200, 2200, 8, n=(420, 80)); LA.haze(SUN, clear=13., low=150.)
    n = 1100; q = np.stack([g.uniform(-30, 30, n), g.uniform(-2, 80, n), g.uniform(.0, .6, n)], 1); t0 = g.uniform(-5, 5, n); v = np.stack([g.normal(size=n) * .5, g.uniform(-.5, .8, n), g.uniform(.2, 1.1, n)], 1)
    for a_ in CARS: k = 160; tt = g.uniform(-2, 4, k); q = np.r_[q, np.stack([a_[0] + g.normal(size=k) * .8, a_[1] - 3.2 + 8 * tt, 0 * tt + .1], 1)]; t0 = np.r_[t0, tt + FLY / FPS]; v = np.r_[v, np.stack([g.normal(size=k) * .8, g.uniform(1, 4, k), g.uniform(.5, 2.2, k)], 1)]
    r = 14; J = g.normal(size=(len(q) * r, 3)); cl = Puffs(np.repeat(t0, r), np.repeat(q, r, 0) + J * [.5, .5, .25], np.repeat(v, r, 0) + J * .3, np.full(len(q) * r, 3.4), ((-36, -8, -.3), (36, 100, 7.)), cell=.36, fall=.02, brake=1.6, wind=(.5, -.3, .02), dens=.55, grow=3., tint='#e2c49c')
    arrow = Arrow()
    # bow and hands
    Q = move(P0) @ rot('z', 90) @ rot('y', -9); W_ = lambda p: OA.put(Q, np.asarray(p, float)); full = .56; pull = lambda f: full * (.62 + .38 * float(sm(f, -4, 15))) if f < 24 else full + .004 * math.sin(f * 2.1); trem = lambda f, k: .0011 * math.sin(f * 1.9 + k) + .0007 * math.sin(f * 3.1 + 2 * k)
    if near:
        bow = Bow(); sk = skin_mat(); cot, n_ = plain('sleeve', '#b9a583', .95, .002, 300), None; H1 = np.array([[0, 0, 1, -.092], [-1, 0, 0, .030], [0, 1, 0, -.012], [0, 0, 0, 1.]]); H1[:3, :3] = np.stack([V3(0, -1, 0), V3(0, 0, 1), V3(1, 0, 0)], 1); H1[2, 3] = -.056; H1 = rot('z', -16) @ H1; H2 = np.eye(4); H2[:3, :3] = np.stack([V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)], 1); H2[:3, 3] = (-.128, -.020, -.006); hs = []
        for nm, pose, sd, H in (('bowhand', 'grip', 1, H1), ('hook', HOOK, -1, H2), ('loose', LOOSE, -1, H2)):
            V, F, _ = hand(pose, sd, arm=.62 if nm == 'bowhand' else .42); V, F, H = (V * [-1, 1, 1], F[:, ::-1], H @ np.diag((-1., 1., 1., 1.))) if np.linalg.det(H[:3, :3]) < 0 else (V, F, H); o = flat_mesh(nm, V, F, sk, dict(rest=V)); o.modifiers.new('s', 'SMOOTH').iterations = 3; N_ = 190; z = np.linspace(-1.0 if nm == 'bowhand' else -.60, -.115 if nm != 'bowhand' else -.17, N_); a = np.linspace(0, 2 * math.pi, 64, endpoint=False); Zq, Aq = np.meshgrid(z, a, indexing='ij'); rr = np.interp(Zq, (-1., -.45, -.10), (.082, .070, .043)) + .0055 * np.sin(Zq * 95 + 2.6 * np.sin(Aq) + 1.4 * np.sin(2 * Aq + 1) + 14 * speck(np.stack([np.cos(Aq), np.sin(Aq), Zq * 8], -1), 1.2)) * (.5 + .5 * np.cos(Aq + 1)); Ps = np.stack([rr * np.cos(Aq) / 1.1, rr * np.sin(Aq), Zq], -1).reshape(-1, 3); i = np.arange(N_ * 64).reshape(N_, 64); Fs = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); sl = flat_mesh('sleeve', Ps, Fs, cot, dict(rest=Ps)); sl.modifiers.new('t', 'SOLIDIFY').thickness = .0022; hs.append((nm, H, [o, sl]))
        def hands(f):
            d = pull(min(f, LET - .01)); on = 'hook' if f < LET else 'loose'
            for nm, H, L in hs:
                if nm != 'bowhand':
                    for o in L: o.hide_render = nm != on
                def M_(q): d_ = pull(min(q, LET - .01)); base = V3(0, 0, 0) if nm == 'bowhand' else bow.nock(d_) - ([.09 * float(sm(q, LET, LET + 3)), .03 * float(sm(q, LET, LET + 4)), 0] if q >= LET else [0, 0, 0]); return Q @ move(base + [trem(q, 1), trem(q, 2), trem(q, 3)]) @ H
                [rail(o, (M_(f), M_(f + 1))) for o in L]
            def st(q):
                if q < LET: return pull(q), 0., 0.
                a = (q - LET) / FPS; return (full * max(0., 1 - (q - LET) / .8), 0., 0.) if q - LET < .8 else (0., .020 * math.exp(-a * 9), a * 260)
            A_, B_ = st(f), st(f + 1); bow.w.to(OA.put(Q, bow.wood(A_[0])[0]), OA.put(Q, bow.wood(B_[0])[0])); bow.c.to(OA.put(Q, bow.cord(*A_)[0]), OA.put(Q, bow.cord(*B_)[0])); [m.to(OA.put(Q, bow.wrap(A_[0], a, b)[0]), OA.put(Q, bow.wrap(B_[0], a, b)[0])) for m, a, b in bow.b]
            tip = lambda q: W_(bow.nock(pull(q)) + V3(.90, -.017, .012)) if q < LET else W_(bow.nock(pull(LET - .01)) + V3(.90 + 1.6 * (q - LET), -.017, .012)); d_ = Q[:3, 0]; arrow.to((tip(f), d_, .3, 0., 0.), (tip(f + 1), d_, .3, 0., 0.))
    def fly(f): roll = 2 * math.pi * 2.3 * f / FPS; be = lambda q: .010 * math.exp(-(q - FLY) / 40.); p, d = arrow_at(f); p2, d2 = arrow_at(f + 1); hit = f >= HIT; arrow.to((p + d * .03 * hit, d, roll if not hit else 0, be(f), f * 1.7), (p2 + d2 * .03 * hit, d2, roll + (2 * math.pi * 2.3 / FPS if not hit else 0), be(f + 1), (f + 1) * 1.7))
    def eye(f):
        t = f / FPS
        if f < 14: a = (f / 14); return look(W_((-1.00 + .05 * a, -.30 + .03 * a, .15)) + by_hand(t, 3, .004), W_((-.50, .0, .010)) + by_hand(t, 4, .003)), 42, W_(bow.nock(pull(f)))
        if f < 24: a = (f - 14) / 10; return look(W_((-.42 + .03 * a, .40 - .02 * a, -.10)) + by_hand(t, 3, .004), W_((.045 - .02 * a, 0, .062)) + by_hand(t, 4, .002)), 72, W_((.03, 0, .01))
        if f < FLY: return look(W_((-1.10, -.34, .17)) + by_hand(t, 3, .004), W_((-.52, .0, .010)) + by_hand(t, 4, .003)), 44, W_(bow.nock(full) - V3(.05, 0, 0))
        p, d = arrow_at(f); mid = p - d * .45; a = float(sm(f, 92, 116)); b = float(sm(f, FLY, FLY + 18)); q = float(sm(f, HIT - 4, HIT + 2)); off = V3(-.40, -.86, .17) * (1 - a) + V3(-.13, -.92, .10) * a; off = off + V3(-.10, .25, .05) * (1 - b) * (1 - a); off[1] += .55 * q; z = float(sm(f, HIT - 5, HIT + 1)); off[1] += .20 * z; aim = V3(1.15, 5., -1.15) * (1 - a) + V3(.0, 5., -.10 - .12 * (1 - q)) * a; at = mid + off + by_hand(t * 2, 13, .025); to = mid + aim + by_hand(t * 2, 14, .12) * (1 - z); c = held(f)[:3, 3]; to = at + (to - at) / np.linalg.norm(to - at) * (1 - z) + (c - at) / np.linalg.norm(c - at) * z; return look(at, to), 24 + 6 * a + 14 * z, p - d * (.35 - .3 * a)
    folder = os.path.join(OUT, 'arrow'); os.makedirs(folder, exist_ok=True); print('arrow built', flush=True)
    for f in frames:
        png = os.path.join(folder, '%04d.png' % f)
        if os.path.exists(png): continue
        began = time.time(); [m_(f) for m_ in tick]; (hands if f < FLY else fly)(f)
        if near and f >= FLY: [setattr(o_, 'hide_render', True) for _, _, L in hs for o_ in L]; [setattr(m_.o, 'hide_render', True) for m_ in [bow.w, bow.c] + [w_[0] for w_ in bow.b]]
        if far: [k_.go(f) for k_ in kits]
        vd = os.path.join(tmp, 'd%d.vdb' % f); cl.to(f / FPS, vd); (a, lens, fo), (b, _, _) = eye(f), eye(f + (1 if f + 1 not in (14, 24, FLY) else .001)); rail(cam, (a, b)); cam.data.lens = lens; cam.data.dof.aperture_fstop = 10. if f < 14 else 4. if f < FLY else 7.; s.render.motion_blur_shutter = float(os.environ.get('SHUTTER', .45)) * (.45 if f < 14 else 1 if f < FLY else .6); cam.data.dof.focus_distance = float(np.linalg.norm(a[:3, 3] - fo)); s.frame_set(1); c_.seed = f; s.render.filepath = png + '.part.png'; shoot(png); os.remove(vd); print('picture', f, round(time.time() - began, 1), 's', flush=True)


if __name__ == '__main__':
    L = []
    for q in sys.argv[4].split(','): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1, int(os.environ.get('STEP', 1)))
    L = [f for f in L if not os.path.exists(os.path.join(OUT, 'arrow', '%04d.png' % f))]
    for part in ([f for f in L if f < FLY], [f for f in L if f >= FLY]):
        if part: make(part)
