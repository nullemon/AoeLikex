"""Shot 2 of the opening film: a village of mud walls and thatch in the first sun. Nobody is in sight: a well with its wheel, a bullock that comes up the lane by itself, hens, a goat, cloth on a line, smoke that drifts through the beams of light.

    W=1280 SAMPLES=14 python3 tools/blender/opening_village.py draw <out> 0-5        pictures <out>/village/0000.png ... (96 in all)
    python3 tools/blender/opening_village.py light .                                 works out once where the sun reaches (tools/film/village_light.npz); again after every change to houses or trees
    python3 tools/blender/opening_village.py move .                                  works out the head cloth once (tools/film/village.npz)
    W=480 SAMPLES=10 python3 tools/blender/opening_village.py try <out> 0,12 ox       one figure alone on bare ground (ox, woman, keeper, cook, hens, goat)

Metres; the eye looks along +X down the lane to the river, the sun stands low before it on the left. Smoke and beams are true light in true air: for every picture the
light that the drifting smoke sends to the eye is added up along each line of sight, with the shadows of roofs and tree in it (class Air).
"""
import sys, os, math
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARG = sys.argv[1:]; sys.argv = ['opening_film', 'draw', ARG[1] if len(ARG) > 1 else '.', 'village', ARG[2] if len(ARG) > 2 else '0']
from opening_film import *
import opening_army as OA, opening_land as LA, opening_women as OW
from opening_elephant import smin, cone, egg, speck, spline, Skin
k_ = list(sys.argv); import opening_palace as PA, opening_fort as FO; sys.argv = k_
SECONDS, SUN2 = 4., (36., 11.)
SUND = V3(math.cos(R(SUN2[0])) * math.cos(R(SUN2[1])), math.sin(R(SUN2[0])) * math.cos(R(SUN2[1])), math.sin(R(SUN2[1])))      # towards the sun


def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def noisy(x, y, s, seed=0, oct=4):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); p = np.stack([x.ravel() / s + 17.3 * seed, y.ravel() / s - 9.1 * seed, np.full(x.size, seed * 3.7)], 1); o = np.zeros(x.size); a = .5
    for _ in range(oct): o += a * (speck(p, 1.) * 2 - 1); p = p * 2.03 + 5.1; a *= .55
    return o.reshape(x.shape)
def quads(n, m): i = np.arange(n * m).reshape(n, m); return np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
def lit_through(n, c, much=.4, tint='#f0dc9a'):
    """Thin stuff that the sun shines through."""
    t = n.node('BsdfTranslucent', n.mix(1., c, tint, 'MULTIPLY')); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = much; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); return n.m


# ------------------------------------------------------------------ the animals: skeleton, skin and gait of beasts.py, hide and rope for the near eye
def beasts_():
    import tempfile; a = sys.argv; sys.argv = ['beasts', tempfile.mkdtemp(), 'x']; import beasts; sys.argv = a; return beasts


def hide(name='hide', gloss=.50):
    """Short hair that lies back along the body, thin skin with fine folds under it, dust on the legs."""
    n = Mat(name); r = n.attr('rest'); c = n.col('c'); w = n.v('ADD', r, n.v('SCALE', n.noise(r, 3., 2, out=1), .08)); hair = n.noise(n.v('MULTIPLY', w, (40., 170., 130.)), 1., 4, .6); mid = n.noise(r, 17., 4, .6); fold = n.noise(n.v('MULTIPLY', w, (26., 9., 7.)), 1., 3, .5); z = n.node('SeparateXYZ', r).node.outputs[2]
    k = n.f('MULTIPLY', n.map(hair, .3, .7, .82, 1.16), n.map(mid, .3, .7, .92, 1.06)); d = n.f('MULTIPLY', n.map(z, .04, .70, .95, 0.), n.map(n.noise(r, 8., 5, .7), .38, .66, .1, .8)); n.set(Base_Color=n.mix(d, n.v('SCALE', c, k), '#8f7352'), Roughness=n.f('SUBTRACT', gloss + .10, n.f('MULTIPLY', n.attr('wet', False), .54)), Specular_IOR_Level=n.f('ADD', .28, n.f('MULTIPLY', n.attr('wet', False), .4)), Sheen_Weight=.12, Sheen_Roughness=.4, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', hair, .0022), n.f('ADD', n.f('MULTIPLY', mid, .0012), n.f('MULTIPLY', fold, .003))), 1., .8)); return n.m


def coat_():
    """The bullock's coat: short grey-white hair with a grain that turns from place to place, slate grey over neck, hump and knees, dust that has settled on legs and belly."""
    n = Mat('oxcoat'); r = n.attr('rest'); c = n.col('c'); w = n.v('ADD', r, n.v('SCALE', n.noise(r, 2.6, 3, out=1), .16)); hair = n.noise(n.v('MULTIPLY', w, (46., 210., 150.)), 1., 4, .65); fine = n.noise(n.v('MULTIPLY', w, (120., 560., 420.)), 1., 3, .6); mid = n.noise(r, 15., 5, .65); big = n.noise(r, 4.2, 4, .6); fold = n.noise(n.v('MULTIPLY', w, (26., 9., 7.)), 1., 3, .5); q = n.node('SeparateXYZ', r).node.outputs; x, z = q[0], q[2]; H = OX_H
    k = n.f('MULTIPLY', n.f('MULTIPLY', n.map(hair, .32, .68, .70, 1.16), n.map(fine, .3, .7, .84, 1.08)), n.f('MULTIPLY', n.map(mid, .3, .7, .84, 1.08), n.map(big, .3, .7, .88, 1.06))); up = n.map(n.f('ADD', z, n.f('MULTIPLY', big, .20)), .74 * H, 1.08 * H, 0, 1., 'SMOOTHSTEP'); fore = n.map(x, .06 * H, .34 * H, 0, 1., 'SMOOTHSTEP'); back = n.map(x, .54 * H, .72 * H, 1., .15, 'SMOOTHSTEP'); g = n.f('MULTIPLY', n.f('MULTIPLY', up, fore), n.f('MULTIPLY', back, n.map(mid, .3, .7, .45, .80))); knee = n.f('MULTIPLY', n.map(n.f('ABSOLUTE', n.f('SUBTRACT', z, .30 * H)), .03, .12, .30, 0.), n.map(mid, .3, .7, .5, 1.)); col = n.mix(n.f('MAXIMUM', g, knee), n.v('SCALE', c, k), n.v('SCALE', '#5f5b57', k))
    d = n.f('MULTIPLY', n.map(n.f('ADD', z, n.f('MULTIPLY', big, .25)), .16, .86, 1., 0.), n.map(n.noise(r, 8., 5, .7), .34, .66, .22, .88)); wet = n.attr('wet', False); n.set(Base_Color=n.mix(d, col, '#8a6c4a'), Roughness=n.f('SUBTRACT', .74, n.f('MULTIPLY', wet, .62)), Specular_IOR_Level=n.f('ADD', .22, n.f('MULTIPLY', wet, .4)), Sheen_Weight=.22, Sheen_Roughness=.45, Normal=n.bump(n.f('ADD', n.f('ADD', n.f('MULTIPLY', hair, .0052), n.f('MULTIPLY', fine, .0022)), n.f('ADD', n.f('MULTIPLY', mid, .0030), n.f('MULTIPLY', fold, .0045))), 1., .95)); return n.m


class Beast:
    """An animal of beasts.py, high: metres at the withers; item(t) gives its posture, place(t) where it stands (x, y, degrees)."""
    def __init__(s, kind, high, item, place, mat, fine=1):
        B_ = s.B_ = beasts_(); s.H, s.item, s.place = high, item, place; S = B_.KINDS[kind]
        if kind == 'ox':
            S = B_.kind(B_.CATTLE, .105, tall=S['tall'], px=S['px'], antler=dict(B_.LYRE, size=.60, thick=tuple(q * .80 for q in B_.LYRE['thick'])), coat='white'); C = B_.CATTLE; S['fr'] = tuple(q * k for q, k in zip(C['fr'], (1.04, 1.12, 1.18, 1.24, 1.18))); S['hr'] = tuple(q * k for q, k in zip(C['hr'], (1.03, 1.14, 1.24, 1.20))); S['skull'] = [(p, u * .95, v * .95, w * .95) for p, u, v, w in C['skull']]
            for leg in ('foreleg', 'hindleg'):
                if leg in S: S[leg] = [(x, z, w * (1.20 if z < .55 else 1.08), d * (1.20 if z < .55 else 1.06)) for x, z, w, d in S[leg]]
            S['mush'] = 1; S['folds'] = [*S['folds'][:-1], [(x + (.055 if .0 < x < .40 else .03), y, w, h) for x, y, w, h in S['folds'][-1]]]
        s.S, s.B = S, B_.Body(S); b = s.B; import bpy; bpy.context.preferences.edit.use_global_undo = False
        F = [tuple(f) for f in b.f]; s.V0 = b.v * high; me = bpy.data.meshes.new(kind); me.from_pydata([tuple(p) for p in s.V0], [], F); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', s.V0.astype(np.float32).ravel()); wet = np.zeros(len(s.V0), np.float32); wet[np.unique(np.concatenate([np.array(q) for q in F[b.gloss:]]))] = 1; a = me.attributes.new('wet', 'FLOAT', 'POINT'); a.data.foreach_set('value', wet); a = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[b.c, np.ones(len(b.c))].astype(np.float32).ravel()); o = bpy.data.objects.new(kind, me); bpy.context.scene.collection.objects.link(o); s.m = Mover(o)
        if fine: d = o.modifiers.new('fine', 'SUBSURF'); d.levels = 0; d.render_levels = fine; d.use_limit_surface = False
        s.keep = {}
    def world(s, t): x, y, a = s.place(t); return move((x, y, 0)) @ rot('z', a)
    def at(s, k):
        """Points in the world for picture k."""
        if k not in s.keep:
            t = k / FPS; p = s.item(t); B, B_ = s.B, s.B_; T, M, _ = B_.moves_beasts.solve(B, p); v, _ = B.posed(T, M); v = B_.ground(B, B_.eased(B, v), p.get('limp')); s.keep = dict(list(s.keep.items())[-3:]); s.keep[k] = OA.put(s.world(t), v * s.H)
        return s.keep[k]
    def to(s, k): s.m.to(s.at(k), s.at(k + 1))


class Rope:
    """A ring of rope that lies on the skin: the points of the skin it rests on carry it along."""
    def __init__(s, b, at, axis, r, mat, col, near=None, thick=.02, n=36):
        B = b.B; V = B.v[:B.nskin]; at, axis = np.array(at, float), np.array(axis, float); axis /= np.linalg.norm(axis); e = np.array((0, 1., 0)); u = np.cross(e, axis); d = V - at; sl = np.flatnonzero((abs(d @ axis) < thick) & (np.linalg.norm(d, axis=1) < (near or 9))); q = np.arctan2(d[sl] @ e, d[sl] @ u); far = np.hypot(d[sl] @ e, d[sl] @ u); s.i = []
        for a in np.linspace(-math.pi, math.pi, n + 1)[:-1]: w = abs((q - a + math.pi) % (2 * math.pi) - math.pi) < .16; s.i.append(sl[w][np.argmax(far[w])] if w.any() else sl[np.argmin(abs(q - a))])
        s.i = np.array(s.i); s.b, s.r = b, r; P, F = s.shape(b.V0[s.i]); s.m = Mover(flat_mesh('ring', P, F, mat, dict(rest=P), dict(c=np.broadcast_to(lin(col), (len(P), 3)))))
    def line(s, P):
        c = P.mean(0)
        for _ in range(3): P = .5 * P + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))
        d = P - c; return P + d / np.linalg.norm(d, axis=1, keepdims=True) * s.r * .9
    def shape(s, P): P = s.line(P); P = np.r_[P, P[:2]]; g = np.arange(len(P)); return OA.tube(P, s.r * (1 + .10 * np.sin(g * 2.6)), 8)
    def now(s, k): return s.line(s.b.at(k)[s.i])
    def to(s, k): s.m.to(s.shape(s.b.at(k)[s.i])[0], s.shape(s.b.at(k + 1)[s.i])[0])


class Lead:
    """Rope from the halter to the keeper's hand; it hangs slack and swings a little."""
    def __init__(s, a, b, mat, long=1.5, r=.0075):
        s.a, s.b, s.long, s.r = a, b, long, r; P, F = s.shape(0); s.m = Mover(flat_mesh('lead', P, F, mat, dict(rest=P), dict(c=np.broadcast_to(lin('#a08a60'), (len(P), 3)))))
    def shape(s, k):
        a, b = s.a(k), s.b(k); u = np.linspace(0, 1, 40)[:, None]; d = np.linalg.norm(b - a); sag = math.sqrt(max(s.long ** 2 - d * d, .01)) * .60; P = a + (b - a) * u - V3(0, 0, 1) * sag * 4 * u * (1 - u) * .82; side = np.cross(b - a, (0, 0, 1)); P = P + side / (np.linalg.norm(side) + 1e-6) * .05 * math.sin(2 * math.pi * k / FPS / 1.4) * 4 * u * (1 - u); return OA.tube(P, s.r, 7)
    def to(s, k): s.m.to(s.shape(k)[0], s.shape(k + 1)[0])


OX_T, OX_H = 1.50, 1.36
class Ox:
    """The bullock: grey-white, the hump small and round over the shoulder, a cotton rope with one bell round its neck, a halter; it carries nothing."""
    def __init__(s, place, M, phase=.1):
        B_ = beasts_(); g = B_.moves_beasts.cattle_gait('walk'); s.v = g.stride * OX_H / OX_T
        def item(t): return g.frame(s.b.B, (t / OX_T + phase) % 1)[0]
        s.b = Beast('ox', OX_H, item, place, coat_()); S = s.b.S; B = s.b.B; H = np.array(B.HU); s.collar = Rope(s.b, (.395, 0, .80), (.62, 0, .30), .013, M['rope'], '#9c3b22', thick=.022); s.halter = Rope(s.b, B.onhead(S['headlen'] * .66, -.03), H, .0075, M['rope'], '#a08a60', near=.2, thick=.012); s.nape = Rope(s.b, B.onhead(.02, -.06), H * .55 - np.array(B.HN) * .75, .0075, M['rope'], '#a08a60', near=.24, thick=.014)
        P, F = OA.turned([(.0, .012), (.004, .020), (-.012, .034), (-.050, .040), (-.085, .046), (-.092, .050), (-.086, .040), (-.05, .030)], 24); s.bell = flat_mesh('bell', P, F, M['brass'], dict(rest=P), dict(c=np.broadcast_to(lin('#b08a3c'), (len(P), 3))))
        s.cheek = [Mover(flat_mesh('strap', *OA.tube(np.linspace((0, 0, 0), (1, 0, 0), 9), .0072, 7), M['rope'], cols=dict(c=np.broadcast_to(lin('#a08a60'), (63, 3))))) for _ in (0, 1)]
    def low(s, k): P = s.collar.now(k); return P[np.argmin(P[:, 2])]
    def ring(s, k): P = s.halter.now(k); return P[np.argmin(P[:, 2])]
    def straps(s, k):
        A, B = s.halter.now(k), s.nape.now(k); w = s.b.world(k / FPS); y = lambda P: (P - w[:3, 3]) @ w[:3, 1]; L = []
        for sd in (1, -1): a, b = A[np.argmax(sd * y(A))], B[np.argmax(sd * y(B) - 1.2 * abs(np.arange(len(B)) * 0))]; u = np.linspace(0, 1, 9)[:, None]; L.append(OA.tube(a + (b - a) * u + w[:3, 1] * sd * .012 * np.sin(np.pi * u), .0072, 7)[0])
        return L
    def to(s, k):
        s.b.to(k); [q.to(k) for q in (s.collar, s.halter, s.nape)]; [m.to(a, b) for m, a, b in zip(s.cheek, s.straps(k), s.straps(k + 1))]; K = []
        for j in (k, k + 1): a = 14 * math.sin(4 * math.pi * j / FPS / OX_T + .8); K.append(move(s.low(j) + V3(0, 0, .006)) @ rot('z', s.b.place(j / FPS)[2]) @ rot('x', a) @ rot('y', a * .5))
        rail(s.bell, K)


# ------------------------------------------------------------------ the people
class Folk:
    """One person: the pose f(t), something it carries (th, fixed to the places at(B)), and where it goes: place(t) = x, y, degrees."""
    def __init__(s, m, f, place, M, th=None, at=None): s.m, s.f, s.place, s.th, s.at_ = m, f, place, th, at; s.T_ = LA.Troupe(s, M, 'folk'); s.keep = {}
    def static(s): return [dict(name=n, F=F, mat=m, rest=V, col=c) for n, V, F, W, m, c in s.m.parts] + (s.th.static() if s.th else [])
    def pose(s, k):
        if k not in s.keep: s.keep = dict(list(s.keep.items())[-3:]); s.keep[k] = s.f(k / FPS)
        return s.keep[k]
    def world(s, k): x, y, a = s.place(k / FPS); return move((x, y, 0)) @ rot('z', a)
    def at(s, k): B = s.pose(k); w = s.world(k); return [OA.put(w, v) for v in s.m.mesh(B) + (s.th.at(s.at_(B)) if s.th else [])]
    def fist(s, k, sd): B = s.pose(k); return OA.put(s.world(k), s.m.grip(B, sd)[:3, 3][None])[0]
    def to(s, k): s.T_.to(k)


def pot(th, where, r=.155, col='#7d4327', seed=0, name='pot', mat='clay'):
    """A round water pot from the wheel: narrow neck, rolled lip, a painted band; it is hollow."""
    q = r / .155; P = [(.0, .002), (.045, .0), (.095, .018), (.137, .062), (.155, .118), (.146, .172), (.112, .216), (.074, .240), (.060, .254), (.062, .268), (.082, .284), (.088, .292), (.082, .297), (.068, .288), (.052, .268), (.050, .250), (.09, .21), (.12, .15), (.10, .06), (.0, .03)]; V, F = OA.turned([(z * q, x * q + 1e-4) for x, z in P], 40); th.add(name, V, F, mat, col, where, seed, dust=.10); return P
def stuffs():
    M = LA.stuffs(); n = Mat('clay'); r = n.attr('rest'); c = n.col('c'); z = n.node('SeparateXYZ', r).node.outputs[2]; f = n.noise(r, 9., 5, .65); ring = n.noise(n.v('MULTIPLY', r, (1., 1., 130.)), 1., 2); band_ = n.f('MULTIPLY', n.map(n.f('ABSOLUTE', n.f('SUBTRACT', z, .178)), .010, .012, 1., 0.), n.map(n.noise(r, 40., 3, .7), .35, .5, .3, 1.)); b = n.mix(n.f('MULTIPLY', band_, .8), n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .3, .7, .68, 1.25), n.map(ring, .3, .7, .92, 1.08))), '#2c1710'); n.set(Base_Color=b, Roughness=n.map(f, .3, .7, .50, .78), Specular_IOR_Level=.35, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', ring, .0012), n.f('MULTIPLY', n.noise(r, 60., 4), .0014)), 1., .8)); M['clay'] = n.m; return M


WALK_W = .92
def woman_at(t): x = 5.35 + WALK_W * t; return x, .95 - .10 * t * .5, -2.5
def ox_at(v): return lambda t: (11.7 - v * math.cos(R(6)) * t, -1.75 - v * math.sin(R(6)) * t, 186.)


# ------------------------------------------------------------------ the ground
WATER = -1.02
def fall(x, y): return 1.75 * sm(25., 43., x + .30 * y + 7. * noisy(x, y, 6.5, 5, 4))
TRACKS = []           # hoof and foot prints: x, y, half length, half width, direction
def ground_z(x, y, fine=True):
    x, y = np.asarray(x, float), np.asarray(y, float); lane = -.12 + .012 * (x - 4) ; d = np.abs(y - lane); side = sm(2.6, 4.2, d); z = -fall(x, y) + .10 * side * (.5 + noisy(x, y, 2.6, 3, 3)) + .010 * noisy(x, y, .9, 7, 3) * (.4 + side)
    if fine:
        near = sm(16., 8., x); z = z + .0045 * noisy(x, y, .16, 9, 3) * (.3 + near); w = .12 * noisy(x, 0 * y, 3., 21, 2)
        for o in (-.62, .62): z = z - .016 * np.exp(-((y - lane - .55 - o - w) / .055) ** 2) * (.6 + .4 * noisy(x, y, .7, 11, 2)) + .008 * np.exp(-((np.abs(y - lane - .55 - o - w) - .10) / .04) ** 2)
    return z


def earth(M):
    import bpy
    n = Mat('ground'); p = n.node('NewGeometry', out=0); c = n.col('c'); a, b, f = n.noise(p, 1.1, 6, .62), n.noise(p, 7., 6, .68), n.noise(p, 55., 4, .6); grit = n.map(n.node('TexVoronoi', Vector=p, Scale=70.), 0, .5, 1., 0.); k = n.f('MULTIPLY', n.map(a, .3, .7, .74, 1.18), n.f('MULTIPLY', n.map(b, .3, .7, .78, 1.18), n.map(f, .3, .7, .84, 1.14))); base = n.v('SCALE', c, k); base = n.mix(n.map(n.noise(n.v('MULTIPLY', p, (30., 30., 1.)), 1., 3, .7), .60, .72, 0, .5), base, '#4a3522')
    n.set(Base_Color=base, Roughness=n.map(b, .3, .7, .82, .97), Specular_IOR_Level=.22, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', b, .016), n.f('ADD', n.f('MULTIPLY', f, .0045), n.f('MULTIPLY', grit, .0035))), 1., 1.))
    r, a = np.geomspace(.75, 75, 760), np.linspace(-R(46), R(46), 760); Q, A = np.meshgrid(r, a, indexing='ij'); X, Y = Q * np.cos(A) - .4, Q * np.sin(A) * 1.0; Z = ground_z(X, Y); g = np.random.RandomState(12)
    for x, y, l, w, h, *dp in TRACKS:      # prints pressed into the dust
        m = (abs(X - x) < .22) & (abs(Y - y) < .22); dx, dy = X[m] - x, Y[m] - y; u, v = dx * math.cos(h) + dy * math.sin(h), -dx * math.sin(h) + dy * math.cos(h); q = np.sqrt((u / l) ** 2 + (v / w) ** 2); Z[m] += (dp[0] if dp else 1.) * (-.013 * sm(1.1, .75, q) + .006 * np.exp(-((q - 1.3) / .22) ** 2))
    d = np.abs(Y - .1); C = lin('#a07f59') + (lin('#8a6a47') - lin('#a07f59')) * sm(.4, .6, noisy(X, Y, 1.7, 4, 4) * .5 + .5)[..., None]; side = sm(1.9, 3.6, d + .8 * noisy(X, Y, 1.3, 6, 3))[..., None]; C = C * (1 - side) + (lin('#77603f') * (1 - .35 * sm(-.1, .5, noisy(X, Y, .8, 8, 3)))[..., None]) * side; far = sm(14., 26., X)[..., None]; C = C * (1 - far * side) + lin('#76713d') * far * side; wet = sm(-.45, -.95, Z)[..., None]; C = C * (1 - wet * .55); q = np.hypot(X - WX, Y - WY); C = C * (1 - .42 * (sm(2.5, 1.5, q + .5 * noisy(X, Y, .7, 51, 3)))[..., None])
    flat_mesh('ground', np.stack([X, Y, Z], -1), quads(*Q.shape), n.m, cols=dict(c=np.clip(C, 0, 1).reshape(-1, 3)))
    V = []; C = []      # straw, chaff and small stones that lie about, thickest where the people work
    N = 5200; x, y = g.uniform(.8, 1, N) * 0 + .8 + 17 * g.rand(N) ** 1.3, g.uniform(-4.6, 4.4, N); keep = g.rand(N) < .16 + .84 * sm(1.2, 3.2, abs(y)) + .4 * (noisy(x, y, .8, 31, 2) > .15); x, y = x[keep], y[keep]; N = len(x); h = g.uniform(0, 3.14, N); l = g.uniform(.02, .11, N); e = np.stack([np.cos(h), np.sin(h)], 1); w = np.stack([-e[:, 1], e[:, 0]], 1) * .0017; p0, p1 = np.c_[x, y] - e * l[:, None], np.c_[x, y] + e * l[:, None]; z0, z1 = ground_z(*p0.T) + g.uniform(.002, .010, N), ground_z(*p1.T) + g.uniform(.002, .018, N)
    V = np.stack([np.c_[p0 - w, z0], np.c_[p0 + w, z0 + .003], np.c_[p1 + w, z1 + .003], np.c_[p1 - w, z1]], 1).reshape(-1, 3); C = np.repeat(np.array([lin('#c9a662'), lin('#a88748'), lin('#8b6b3a')])[g.randint(3, size=N)], 4, 0); flat_mesh('chaff', V, np.arange(4 * N).reshape(-1, 4), M['straw'], cols=dict(c=C), smooth=False)
    m = plain('pebble', '#8b765a', .9, .004, 30); K = []
    for k in range(5): P, F = ball((0, 0, 0), 1., 14); P = P * (1 + .55 * (speck(P + 3 * k, 1.4) - .5) + .2 * (speck(P + 3 * k, 4.) - .5))[:, None] * [1, g.uniform(.6, .9), g.uniform(.45, .7)]; o = flat_mesh('stone', P, F, m); K.append(o.data); bpy.data.objects.remove(o)
    for _ in range(1500):
        x, y = .8 + 15 * g.rand() ** 1.4, g.uniform(-4.4, 4.2)
        if abs(y - .1) < 2.2 and g.rand() < .6: continue
        o = bpy.data.objects.new('s', K[g.randint(5)]); bpy.context.scene.collection.objects.link(o); q = min(.007 / g.uniform(.05, 1) ** .7, .05); o.location = (x, y, float(ground_z(x, y)) + q * .15); o.scale = (q,) * 3; o.rotation_euler = (0, 0, g.uniform(0, 6.28))


# ------------------------------------------------------------------ thatch, mud, wood
def more_stuffs(M):
    n = Mat('straw'); c = n.col('c'); r = n.node('ObjectInfo').node.outputs['Random']; p = n.node('NewGeometry', out=0); c = n.v('SCALE', c, n.f('MULTIPLY', n.map(r, 0, 1, .74, 1.18), n.map(n.noise(p, 1.3, 4, .6), .3, .7, .72, 1.16))); n.set(Base_Color=c, Roughness=.62, Specular_IOR_Level=.35); M['straw'] = lit_through(n, c, .30)
    n = Mat('under'); p = n.node('TexCoord', out=3); n.set(Base_Color=n.mix(n.map(n.noise(p, 9., 5, .7), .3, .7), '#3a2b1a', '#6b5231'), Roughness=.95); M['under'] = n.m
    n = Mat('mud'); c = n.col('c'); p = n.node('TexCoord', out=3); a, b, f = n.noise(p, 2.2, 6, .62), n.noise(p, 14., 5, .65), n.noise(p, 90., 3, .6); hand = n.noise(n.v('MULTIPLY', n.v('ADD', p, n.v('SCALE', n.noise(p, 1.7, 2, out=1), .5)), (5., 5., 17.)), 1., 3, .55); cr = n.map(n.cracks(n.v('ADD', p, n.v('SCALE', n.noise(p, 3., 3, out=1), .25)), 3.4), 0, .012, 1., 0.); cr = n.f('MULTIPLY', cr, n.map(n.noise(p, .9, 2), .50, .60)); k = n.f('MULTIPLY', n.map(a, .3, .7, .78, 1.16), n.f('MULTIPLY', n.map(b, .3, .7, .86, 1.12), n.map(cr, 0, 1, 1., .62)))
    n.set(Base_Color=n.v('SCALE', c, k), Roughness=.94, Specular_IOR_Level=.18, Normal=n.bump(n.f('SUBTRACT', n.f('ADD', n.f('MULTIPLY', hand, .016), n.f('ADD', n.f('MULTIPLY', b, .007), n.f('MULTIPLY', f, .0022))), n.f('MULTIPLY', cr, .008)), 1., .95)); M['mud'] = n.m
    n = Mat('oldwood'); r = n.attr('rest'); c = n.col('c'); f = n.noise(n.v('MULTIPLY', r, (40., 40., 3.)), 1., 5, .62, .6); g = n.noise(r, 5., 4); n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .3, .7, .55, 1.3), n.map(g, .3, .7, .8, 1.15))), Roughness=.8, Specular_IOR_Level=.25, Normal=n.bump(f, .006, 1.)); M['oldwood'] = n.m
    n = Mat('dark'); n.set(Base_Color='#0c0906', Roughness=1.); M['dark'] = n.m; return M


def pole(name, a, b, r, M, col='#6a5238', bend=.02, seed=0, seg=9, knots=False, mat='oldwood'):
    """A crooked stem or a bamboo, its grain running along it."""
    a, b = np.array(a, float), np.array(b, float); n = 22; u = np.linspace(0, 1, n); g = np.random.RandomState(seed); w = sum(np.outer(np.sin(np.pi * k * u + g.uniform(0, 6)) - 0, g.normal(size=3)) / k for k in (1, 2, 3)) * bend * np.sin(np.pi * u)[:, None]; P = a + (b - a) * u[:, None] + w; rr = r * (1.08 - .16 * u) * (1 + .05 * g.normal(size=n)); L = np.linalg.norm(b - a)
    if knots: rr = r * (1 + .16 * np.exp(-((((u * L / .28) % 1) - .5) / .06) ** 2))
    V, F = OA.tube(P, rr, seg); rest = np.c_[r * np.tile(np.c_[np.cos(np.arange(seg) * 2 * np.pi / seg), np.sin(np.arange(seg) * 2 * np.pi / seg)], (n, 1)) + g.uniform(0, 9), np.repeat(u * L, seg)]; return flat_mesh(name, V, F, M[mat], dict(rest=rest), dict(c=np.broadcast_to(lin(col) * g.uniform(.8, 1.15), (len(V), 3))))


class Thatch:
    """Bundles of real straws, laid in courses from the eave to the ridge."""
    def __init__(s, M, seed=6):
        import bpy
        s.g = g = np.random.RandomState(seed); s.k, s.e = [], []; s.mat = M['straw']; pal = np.array([lin(q) for q in ('#b8975a', '#9a7c48', '#c6a869', '#7f673f', '#8f7a58', '#6d5a3c')])
        for kind, cnt, N, L0, thick in ((s.k, 6, 300, .62, .050), (s.e, 5, 620, .46, .150)):
            for _ in range(cnt):
                x = g.uniform(-.26, .26, N); z = thick * g.rand(N); l = L0 * g.uniform(.55, 1.08, N); h = g.normal(size=N) * .10; u = np.array((0, .5, 1.)); top = np.where(kind is s.e, -.10, .0); y0 = g.uniform(0, .10, N) + top; r = g.uniform(.0021, .0036, N); lift = g.normal(size=N) * .020 + .012 * (g.rand(N) < .06) * 6; V = []; bend = g.normal(size=N) * .03
                C_ = np.stack([x[:, None] + np.sin(h)[:, None] * l[:, None] * u + bend[:, None] * u ** 2, y0[:, None] + np.cos(h)[:, None] * l[:, None] * u, z[:, None] + lift[:, None] * u ** 2 - .02 * u], -1); a = np.arange(3) * 2 * np.pi / 3; ring = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); V = (C_[:, :, None] + r[:, None, None, None] * ring[None, None]).reshape(-1, 3); i = np.arange(N)[:, None, None, None] * 9 + np.arange(2)[None, :, None, None] * 3; j = np.arange(3)[None, None, :, None]; F = (i + np.stack([j, (j + 1) % 3, (j + 1) % 3 + 3, j + 3], -1).reshape(1, 1, 3, 4)).reshape(-1, 4)
                c = pal[g.choice(6, size=N, p=(.24, .24, .16, .16, .12, .08))] * g.uniform(.75, 1.2, (N, 1)); o = flat_mesh('thatch', V, F, s.mat, cols=dict(c=np.repeat(c, 9, 0)), smooth=False); kind.append(o.data); bpy.data.objects.remove(o)
    def lay(s, at, down, up, eave=False, size=1.):
        """down: the way the water runs; up: away from the roof."""
        import bpy
        from mathutils import Matrix
        g = s.g; K = s.e if eave else s.k; down = np.asarray(down, float) + g.normal(size=3) * .03; down /= np.linalg.norm(down); x = np.cross(down, up); x /= np.linalg.norm(x); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x * size, down * size * g.uniform(.92, 1.1), np.cross(x, down) * size, at; o = bpy.data.objects.new('t', K[g.randint(len(K))]); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix(m.tolist()); return o


def roof(T, M, w, half, wide, low, high, step=.24, across=.40, sag=.05, seed=0, poles=True):
    """Hipped and rounded at both ends. w: 4x4 of the house; half: half length of the ridge; wide: from ridge to eave; low, high: height of eave and ridge."""
    g = np.random.RandomState(seed); L = 2 * half; per = 2 * L + 2 * math.pi
    def surf(q, r):      # q: 0..1 round the house, r: distance from the ridge
        r = np.asarray(r, float); a = 2 * L + 2 * math.pi * wide * .8; s_ = (np.asarray(q, float) % 1) * a; arc = math.pi * wide * .8; x = np.where(s_ < L, half - s_, np.where(s_ < L + arc, -half, np.where(s_ < 2 * L + arc, -half + (s_ - L - arc), half))); th = np.where(s_ < L, np.pi / 2, np.where(s_ < L + arc, np.pi / 2 + (s_ - L) / arc * np.pi, np.where(s_ < 2 * L + arc, -np.pi / 2, -np.pi / 2 + (s_ - 2 * L - arc) / arc * np.pi)))
        X, Y = x + r * np.cos(th), r * np.sin(th); u = r / wide; Z = high - (high - low) * (.94 * u + .06 * u * u) - sag * np.sin(np.pi * u) + .035 * noisy(X, Y, 1.1, 40 + seed, 2); return np.stack([X, Y, Z], -1), a
    Q, U = np.meshgrid(np.linspace(0, 1, 141), np.linspace(0, 1, 15), indexing='ij'); P, a = surf(Q, U * wide); P[..., 2] -= .02; P2 = P.copy(); P2[..., 2] -= .10; F = quads(141, 15); n = P[..., 0].size; flat_mesh('roof', OA.put(w, np.r_[P.reshape(-1, 3), P2.reshape(-1, 3)]), np.r_[F, F[:, ::-1] + n], M['under']); R3 = w[:3, :3]
    for k, r in enumerate(np.arange(wide + .02, .05, -step)):
        eave = k == 0; m = max(5, int(a * (.35 + .65 * r / wide) / across)); ph = g.rand()
        for q in (np.arange(m) + ph + g.normal(size=m) * .12) / m: p, _ = surf(q, max(r - .42, .03)); p2, _ = surf(q, r); p3, _ = surf(q + .004, r); d = p2 - p; d /= np.linalg.norm(d); up = np.cross(d, p3 - p2); up *= np.sign(up[2]); up /= np.linalg.norm(up); T.lay(OA.put(w, (p + up * .015)[None])[0], R3 @ d, R3 @ up, False, g.uniform(.95, 1.15)); eave and T.lay(OA.put(w, (p2 - d * .34 - up * .10)[None])[0], R3 @ (d - .10 * up), R3 @ up, True, g.uniform(.95, 1.1))
    for x in np.arange(-half - .1, half + .11, .26):      # the ridge: straw bent over it, held by split bamboo
        for sd in (1, -1): T.lay(OA.put(w, np.array([[x, -.04 * sd, high + .05]]))[0], R3 @ V3(g.normal() * .05, sd, -.55), R3 @ V3(0, sd * .5, 1), False, .95)
    if poles:
        for sd in (1, -1):
            for f in (.16, .58): p = [surf(q, f * wide)[0] + [0, 0, .06] for q in ((.02, .98 * L / a) if sd > 0 else ((L + math.pi * wide * .8) / a + .01, (2 * L + math.pi * wide * .8) / a - .01))]; A, B = OA.put(w, np.array(p)); pole('lath', A, B, .014, M, '#8d7748', .015, int(f * 100 + sd), 7, True)
    for q in np.arange(0, 1, .55 / a): A, B = surf(q, wide * .55)[0], surf(q, wide - .10)[0]; A, B = OA.put(w, np.array([A, B]) - [0, 0, .16]); pole('rafter', A, B, .022, M, '#5d472e', .01, int(q * 999), 7)
    return surf


MUD, BAND, LIME = lin('#b08e66'), lin('#7b4329'), lin('#d9ccb2')
def walls(M, w, a, b, h, doors, seed=0, band_=.62, cell=.024, cakes=None, base=0.):
    """A wall of mud round the house, corners rounded by hand. doors: (place along the wall, half width, foot, top); the wall is measured from the middle of the long side that looks to +Y, going to -X."""
    r = .28; g = np.random.RandomState(seed); S_ = [a - r, r * math.pi / 2, 2 * (b - r), r * math.pi / 2, 2 * (a - r), r * math.pi / 2, 2 * (b - r), r * math.pi / 2, a - r]; E = np.r_[0, np.cumsum(S_)]; tot = E[-1]
    def at(u):
        u = np.asarray(u, float) % tot; X, Y, N = np.zeros(u.shape), np.zeros(u.shape), np.zeros(u.shape)
        for k, (p, q, ang) in enumerate((((0, b), (-(a - r), b), 90), ((-(a - r), b - r), None, 90), ((-a, b - r), (-a, -(b - r)), 180), ((-(a - r), -(b - r)), None, 180), ((-(a - r), -b), (a - r, -b), 270), ((a - r, -(b - r)), None, 270), ((a, -(b - r)), (a, b - r), 360), ((a - r, b - r), None, 0), ((a - r, b), (0, b), 90))):
            m = (u >= E[k]) & (u <= E[k + 1] + 1e-9); f = (u[m] - E[k]) / S_[k]
            if q is None: th = np.radians(ang + 90 * f); X[m], Y[m], N[m] = p[0] + r * np.cos(th), p[1] + r * np.sin(th), th
            else: X[m], Y[m], N[m] = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, np.radians(ang)
        return X, Y, N
    u = np.linspace(0, tot, int(tot / cell)); v = np.arange(-.10, h + 1e-6, cell); U, V = np.meshgrid(u, v); d = np.full(U.shape, 9.); X, Y, N = at(U)
    for c, hw, z0, z1 in doors: wob = .012 * noisy(U, V, .35, 5 + seed, 2); q = np.maximum(np.abs(U - c) - hw, np.maximum(z0 - V, V - z1)); k = .10; q2 = np.hypot(np.maximum(np.abs(U - c) - hw + k, 0), np.maximum(V - z1 + k, 0)) - k; d = np.minimum(d, np.maximum(np.where(V > z1 - k, q2, q), z0 - V) + wob)
    lump_ = .020 * noisy(X * 1.0 + Y, V, .8, 50 + seed, 3) + .007 * noisy(X + Y, V, .17, 51 + seed, 3); out = lump_ + .055 * sm(.30, .0, V) + .02 * sm(h - .3, h, V); edge_ = band_ + .015 * noisy(U, V * 0, .5, 9, 3); q = sm(edge_ + .008, edge_ - .008, V)[..., None]; C = MUD * (1 + .20 * noisy(U, V, 1.4, 52 + seed, 3)[..., None]) * (1 - q) + BAND * (1 + .22 * noisy(U, V, .6, 53 + seed, 4)[..., None]) * q
    near = np.min([np.maximum(np.abs(U - c) - hw, V - z1) for c, hw, z0, z1 in doors], 0) if doors else np.full(U.shape, 9.); fr = sm(.155, .145, near) * (V > .05); C = C * (1 - fr[..., None]) + BAND * 1.05 * fr[..., None]
    hand = .010 * noisy(U, V, .22, 54, 2); per = .16; t = np.abs(((U + hand) / per) % 1 - .5) * 2; e = V - band_ - .035 + hand; tri = sm(.0, .012, .115 * (1 - t) - np.abs(e - .0575) * 0 - e) * (e > 0); dots = sm(.017, .012, np.hypot((((U + hand) / (per / 1.)) % 1 - .5) * per, e - .155)); line = sm(.010, .006, np.abs(e + .018)) + sm(.008, .005, np.abs(near - .165 + hand * .5)) * (V > .05); dd = sm(.016, .011, np.hypot(((V / .09) % 1 - .5) * .09, near - .195 + hand * .5)) * (V < 9) * (near > .15); wh = np.clip(tri * (near > .22) + dots * (near > .22) + line + dd, 0, 1) * sm(-.55, .15, noisy(U, V, .30, 55 + seed, 4) + .18) * .80; C = C * (1 - wh[..., None]) + LIME * wh[..., None]
    run = noisy(U, V * .10, .28, 56 + seed, 4); C = C * (1 - .30 * sm(.12, .5, run) * sm(.2, 1., V / h))[..., None]; C = C * (1 - .30 * sm(.22, 0., V + .08 * noisy(U, V, .3, 57, 3)))[..., None]; PA.pierced('wall', U, V, d, out, np.clip(C, 0, 1), lambda U, V, t: OA.put(w, np.stack([at(U)[0] + t * np.cos(at(U)[2]), at(U)[1] + t * np.sin(at(U)[2]), V + base], -1).reshape(-1, 3)).reshape(*U.shape, 3), .30, M['mud'])
    if cakes:      # fuel cakes slapped on the wall to dry, every one with the print of a hand
        for i in range(cakes[2]):
            for j in range(cakes[3]):
                if g.rand() < .14: continue
                c = cakes[0] + i * .29 + g.normal() * .02 + .14 * (j % 2); z = cakes[1] + j * .27 + g.normal() * .02; x, y, th = [float(q) for q in at(np.array(c))]; rr, aa = np.meshgrid(np.linspace(0, 1, 7), np.arange(22) * 2 * np.pi / 22, indexing='ij'); rad = .118 * (1 + .07 * np.sin(aa * 2 + i) + .05 * np.sin(aa * 5 + j)); uu, vv = rr * rad * np.cos(aa), rr * rad * np.sin(aa); hh = .030 * np.sqrt(np.clip(1 - rr ** 3, 0, 1)) - .010 * sum(np.exp(-((uu - f * .026) / .009) ** 2) * (vv > -.02) * (rr < .85) for f in (-1.5, -.5, .5, 1.5)) + .012; P = np.stack([x + hh * np.cos(th) - uu * np.sin(th), y + hh * np.sin(th) + uu * np.cos(th), z + vv + base], -1).reshape(-1, 3); k = np.arange(7 * 22).reshape(7, 22); k = np.c_[k, k[:, :1]]; F = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); flat_mesh('cake', OA.put(w, P), F, M['mud'], cols=dict(c=np.broadcast_to(lin('#5b4630') * g.uniform(.8, 1.3), (len(P), 3))))
    return at


def slab_(M, w, x0, x1, y0, y1, h, col=None, cell=.05, seed=0):
    """A bank of beaten mud with rounded edges."""
    u, v = np.arange(-1, 1.0001, 2 * cell / (x1 - x0)), np.arange(-1, 1.0001, 2 * cell / (y1 - y0)); U, V = np.meshgrid(u, v, indexing='ij'); X, Y = (x0 + x1) / 2 + U * (x1 - x0) / 2, (y0 + y1) / 2 + V * (y1 - y0) / 2; e = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); Z = h * np.clip(e / .09, 0, 1) ** .35 + .012 * noisy(X, Y, .5, 60 + seed, 3); Z[(e < 1e-6)] = -.15; C = np.broadcast_to((MUD * .92 if col is None else col), (X.size, 3)) * (1 + .15 * noisy(X, Y, .6, 61, 3).reshape(-1, 1)); flat_mesh('bank', OA.put(w, np.stack([X, Y, Z], -1).reshape(-1, 3)), quads(*X.shape), M['mud'], cols=dict(c=C))


def frame_(M, w, at, c, hw, z0, z1, base=0., open_=62, seed=0, leaf=True):
    """A door of two old boards in a wooden frame, half open, darkness behind it."""
    x, y, th = [float(q) for q in at(np.array(c))]; m = w @ move((x, y, base)) @ rot('z', math.degrees(th)); p = lambda *q: OA.put(m, np.array([q], float))[0]; r = .038
    for sd in (1, -1): pole('jamb', p(-.10, sd * (hw - .02), z0), p(-.10, sd * (hw - .02), z1), r, M, '#4a3524', .004, seed + sd, 6)
    pole('lintel', p(-.08, -hw - .12, z1 + .0), p(-.08, hw + .12, z1 + .0), r * 1.3, M, '#4a3524', .006, seed, 6)
    if not leaf:
        for q in np.linspace(-hw, hw, 6)[1:-1]: pole('bar', p(-.10, q, z0), p(-.10, q, z1), .014, M, '#5a4430', .004, seed + 5, 7)
        return
    g = np.random.RandomState(seed)
    for sd in (1, -1):
        d = m @ move((-.12, sd * (hw - .04), 0)) @ rot('z', sd * open_ * (1 if sd > 0 else .25)); V, F, C, R_ = [], [], [], []
        for i in range(3): y0, y1 = -sd * i * hw / 3.05, -sd * (i + .94) * hw / 3.05; q = np.array([(x_, y_, z_) for x_ in (-.018, .018) for y_ in (y0, y1) for z_ in (z0 + .02, z1 - .05)]); k = len(V) * 8; V.append(q); F.append(np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)]) + k); C.append(np.broadcast_to(lin('#5b4129') * g.uniform(.75, 1.25), (8, 3))); R_.append(q + g.uniform(0, 5))
        V = np.concatenate(V); flat_mesh('leaf_', OA.put(d, V), np.concatenate(F), M['oldwood'], dict(rest=np.concatenate(R_)), dict(c=np.concatenate(C)), smooth=False)
        for z in (z0 + .3, z1 - .35): pole('ledge', OA.put(d, np.array([[.03, 0, z]]))[0], OA.put(d, np.array([[.03, -sd * hw * .97, z]]))[0], .020, M, '#4a3524', .002, 3, 5)


# ------------------------------------------------------------------ the things of the yard
class Bits:
    """Things that stand still, each set down with a 4x4."""
    def __init__(s, M): s.M = M; s.n = 0
    def pot(s, x, y, z, r=.17, col='#7d4327', tilt=0, turn=0, seed=0): th = OA.Things(); pot(th, 'a', r, col, seed); s.put(th, move((x, y, z)) @ rot('z', turn) @ rot('y', tilt))
    def put(s, th, m):
        for d, V in zip(th.static(), th.at({'a': m})): flat_mesh(d['name'], V, d['F'], s.M[d['mat']], dict(rest=np.asarray(d['rest']) + 0.), dict(c=d['col']))
    def turned(s, prof, m, mat, col, seg=36, name='turned'): V, F = OA.turned([(z, x + 1e-4) for x, z in prof], seg); flat_mesh(name, OA.put(m, V), F, s.M[mat], dict(rest=V), dict(c=OA.paint(V, col, 3, dust=.12)))
    def basket(s, m, r=.30, deep=.10, col='#a5854c'):
        """Split bamboo woven over and under."""
        k = 40; V, F, C, n = [], [], [], 0
        for i in range(22):
            q = (i + .5) / 22; rad = r * (.25 + .75 * q ** .6) if deep > .02 else r * q; z = deep * q ** 2.6; a = np.linspace(0, 2 * np.pi, 121); w_ = .006 * np.sign(np.sin(a * k / 2 + np.pi * (i % 2))); P, f = OA.tube(np.stack([rad * np.cos(a), rad * np.sin(a), z + w_], 1), .0068, 5); V.append(P); F.append(f + n); n += len(P)
        P, f = OA.tube(np.stack([r * 1.0 * np.cos(a), r * 1.0 * np.sin(a), 0 * a + deep + .006], 1), .013, 7); V.append(P); F.append(f + n); V = np.concatenate(V); flat_mesh('basket', OA.put(m, V), np.concatenate(F), s.M['straw'], cols=dict(c=np.broadcast_to(lin(col), (len(V), 3))))
    def cot(s, m, l=1.8, w=.85, h=.42):
        """A string cot: four turned legs, four rails, a web of coir."""
        P = lambda *q: OA.put(m, np.array([q], float))[0]
        for x in (-l / 2, l / 2):
            for y in (-w / 2, w / 2): s.turned([(.0, 0), (.028, 0), (.034, .10), (.024, .14), (.036, .22), (.030, .30), (.044, .36), (.044, .46), (.030, .50), (.0, .51)], m @ move((x, y, 0)), 'oldwood', '#5f3f26', 14)
            pole('rail', P(x, -w / 2, h), P(x, w / 2, h), .026, s.M, '#6a4a2e', .004, 2)
        for y in (-w / 2, w / 2): pole('rail', P(-l / 2, y, h), P(l / 2, y, h), .026, s.M, '#6a4a2e', .006, 3)
        V, F, n = [], [], 0; sag = lambda x, y: h - .05 * (1 - (2 * x / l) ** 2) * (1 - (2 * y / w) ** 2)
        for sd in (1, -1):
            for c in np.arange(-(l + w) / 2, (l + w) / 2, .055):
                t = np.linspace(-w / 2, w / 2, 9); x = c + sd * t; ok = abs(x) < l / 2 - .02
                if ok.sum() > 2: p, f = OA.tube(np.stack([x[ok], t[ok], sag(x[ok], t[ok]) + .004 * sd], 1), .0052, 4); V.append(p); F.append(f + n); n += len(p)
        V = np.concatenate(V); flat_mesh('web', OA.put(m, V), np.concatenate(F), s.M['rope'], dict(rest=V), dict(c=np.broadcast_to(lin('#a88c5c'), (len(V), 3))))
    def wheel(s, m, r=.62):
        """A cart wheel of thick planks and twelve spokes, leaning at the wall."""
        a = np.linspace(0, 2 * np.pi, 73); rim = lambda q, t, c: flat_mesh('rim', *(lambda V, F: (OA.put(m, V), F))(*OA.tube(np.stack([q * np.cos(a), q * np.sin(a), 0 * a], 1), t, 8)), s.M['oldwood'], dict(rest=np.stack([np.repeat(a * r, 8), np.tile(np.arange(8) * .01, 73), 0 * np.repeat(a, 8)], 1)[:, [1, 2, 0]]), dict(c=np.broadcast_to(lin(c), (73 * 8, 3)))); rim(r, .045, '#5a412a'); rim(r - .055, .036, '#4f3823'); s.turned([(.0, -.13), (.05, -.13), (.07, -.09), (.10, -.05), (.10, .05), (.07, .09), (.05, .13), (.0, .13)], m, 'oldwood', '#4a3321', 20); P = lambda *q: OA.put(m, np.array([q], float))[0]
        for k in range(12): b = k * np.pi / 6; pole('spoke', P(.08 * math.cos(b), .08 * math.sin(b), 0), P((r - .04) * math.cos(b), (r - .04) * math.sin(b), 0), .024, s.M, '#6a4e33', .003, k, 7)
    def logs(s, m, n=34, long=.95, seed=1):
        g = np.random.RandomState(seed); row, i = 0, 0
        while n > 0:
            for k in range(9 - row): y = (k - (8 - row) / 2) * .085; a, b = OA.put(m, np.array([(-long / 2 * g.uniform(.8, 1.1), y, .045 + row * .072), (long / 2 * g.uniform(.8, 1.1), y + g.normal() * .02, .045 + row * .072 + g.normal() * .01)])); pole('log', a, b, g.uniform(.026, .046), s.M, ('#6a5440', '#5a4430', '#7a6750')[g.randint(3)], .03, i, 8); i += 1; n -= 1
            row += 1
            if row > 7: break
    def fence(s, a, b, h=1.05, seed=3):
        """Upright branches tied to two cross poles: a wall against goats."""
        g = np.random.RandomState(seed); a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = int(L / .085)
        for i in range(n): q = a + (b - a) * (i + g.uniform(-.3, .3)) / n; z = float(ground_z(q[0], q[1], False)); hh = h * g.uniform(.75, 1.25); pole('stick', (q[0], q[1], z - .1), (q[0] + g.normal() * .07, q[1] + g.normal() * .07, z + hh), g.uniform(.009, .019), s.M, ('#6f5b41', '#5c4934', '#86704f')[g.randint(3)], .05, i, 5)
        for z_ in (.32, .78): za, zb = (float(ground_z(q[0], q[1], False)) for q in (a, b)); pole('rail', (a[0], a[1], za + h * z_), (b[0], b[1], zb + h * z_), .020, s.M, '#6b5539', .04, 77, 7)


def rick(T, M, x, y, r=1.3, h=2.7):
    """A stack of straw under its own thatch."""
    w = move((x, y, float(ground_z(x, y, False)))); a = np.linspace(0, 1, 16); prof = [(r * (.82 + .28 * math.sin(q * 2.2)), q * h * .42) for q in a]; V, F = OA.turned([(z, q) for q, z in prof], 40); flat_mesh('rick', OA.put(w, V), F, M['under']); g = T.g
    for z in np.arange(.25, h * .46, .17):
        rr = float(np.interp(z, [p[1] for p in prof], [p[0] for p in prof]))
        for q in np.arange(0, 2 * np.pi, .36 / rr): d = V3(math.cos(q), math.sin(q), 0); T.lay(OA.put(w, (d * rr + [0, 0, z + .3])[None])[0], V3(-d[1] * g.normal() * .3, d[0] * g.normal() * .3, -1), d, False, g.uniform(.9, 1.1))
    roof(T, M, w, .02, r * 1.28, h * .40, h, .24, .38, .02, 9, False)


class Hut:
    """x, y: middle; turn: degrees; a, b: half length and half width; doors as in walls()."""
    def __init__(s, T, M, x, y, turn, a, b, h=1.95, rise=1.9, over=.75, doors=(), windows=(), seed=0, plinth=.30, posts=0, cakes=None, cell=.026):
        w = s.w = move((x, y, float(ground_z(x, y, False)) - .02)) @ rot('z', turn); s.at = walls(M, w, a, b, h + .25, [(c, hw, max(z0, -.2), z1) for c, hw, z0, z1 in (*doors, *windows)], seed, cakes=cakes, base=plinth, cell=cell); slab_(M, w, -a - over + .15, a + over - .15, -b - over + .15, b + over - .15, plinth, seed=seed); s.surf = roof(T, M, w, a - b * .55, b + over, h + plinth - .28, h + plinth + rise, seed=seed); pipe_ = lambda A, B, r, k: pole('post', *OA.put(w, np.array([A, B], float)), r, M, '#5f4930', .03, k, 10)
        for k, c in enumerate(doors): frame_(M, w, s.at, *c, base=plinth, seed=seed + k)
        for k, c in enumerate(windows): frame_(M, w, s.at, *c, base=plinth, seed=seed + 9 + k, leaf=False)
        for k in range(posts): X = -a + (2 * a) * k / max(posts - 1, 1); [pipe_((X, sd * (b + over - .22), 0), (X, sd * (b + over - .22), h + plinth - .22), .05, seed + k) for sd in (1, -1)]
        [pipe_((-a - .1, sd * (b + over - .22), h + plinth - .22), (a + .1, sd * (b + over - .22), h + plinth - .22), .045, seed + 40) for sd in (1, -1) if posts]
        flat_mesh('floor', OA.put(w, np.array([(-a, -b, h + plinth + .2), (a, -b, h + plinth + .2), (a, b, h + plinth + .2), (-a, b, h + plinth + .2)])), [(0, 1, 2, 3)], M['dark'])


# ------------------------------------------------------------------ the woman: arms that bend like arms, a head cloth that is cloth
ARMS = [('L', 1), ('R', -1)]
def woven(name, base, border, thread, wide, long, dots=None, through=.35, glow='#ffe0a0', edge=.050):
    """Hand-woven cotton: threads that show, a border with a line in it, printed dots if wanted. Attribute at: metres across and along; wide: half the width."""
    n = Mat(name); at = n.attr('at'); p = n.node('SeparateXYZ', at).node.outputs; e = n.f('SUBTRACT', wide, n.f('ABSOLUTE', p[0])); e = n.f('MINIMUM', e, n.f('MINIMUM', p[1], n.f('SUBTRACT', long, p[1]))); w = n.noise(n.v('MULTIPLY', at, (700., 60., 1.)), 1., 2); w2 = n.noise(n.v('MULTIPLY', at, (60., 700., 1.)), 1., 2); c = n.mix(n.map(n.noise(at, 2.3, 4), .3, .7), base, n.v('SCALE', tuple(lin(base)), .82))
    if dots: per = .075; fr = lambda x, o=0.: n.f('SUBTRACT', n.f('FRACT', n.f('ADD', n.f('DIVIDE', x, per), o)), .5); r1 = n.f('SQRT', n.f('ADD', n.f('POWER', fr(p[0]), 2.), n.f('POWER', fr(p[1]), 2.))); r2 = n.f('SQRT', n.f('ADD', n.f('POWER', fr(p[0], .5), 2.), n.f('POWER', fr(p[1], .5), 2.))); c = n.mix(n.f('MULTIPLY', n.map(n.f('MINIMUM', r1, r2), .10, .13, 1., 0.), .8), c, dots)
    c = n.mix(n.map(e, edge, edge + .003, 1., 0.), c, border); c = n.mix(n.f('MULTIPLY', n.map(e, edge * .72, edge * .76, 1., 0.), n.map(e, edge * .52, edge * .56)), c, thread); c = n.v('SCALE', c, n.f('MULTIPLY', n.map(w, .3, .7, .86, 1.12), n.map(w2, .3, .7, .88, 1.10))); n.set(Base_Color=c, Roughness=.85, Sheen_Weight=.18, Normal=n.bump(n.f('ADD', w, w2), .0008, 1.)); return lit_through(n, c, through, glow)
class Sheet:
    """A piece of cloth worked out beforehand (tools/film/village.npz), laid on its wearer again."""
    def __init__(s, key, nu, nv, wide, long, mat, wearer, v=0., ring=False):
        s.P = KEPT(key); s.nu, s.nv, s.ring, s.f, s.v = nu, nv, ring, wearer, v; A = s.fine(0); u, w = np.meshgrid(np.linspace(-wide, wide, A.shape[0]), np.linspace(0, long, A.shape[1]), indexing='ij'); s.m = Mover(flat_mesh(key, A.reshape(-1, 3), quads(*A.shape[:2]), mat, dict(at=np.stack([u.ravel(), w.ravel(), 0 * u.ravel()], 1))))
    def fine(s, k):
        P = s.P[k].reshape(s.nu, s.nv, 3); return OC.finer(np.concatenate([P, P[:1]]) if s.ring else P, s.nu + s.ring, s.nv, 2)
    def at(s, k): return OA.put(s.f.world(k) @ move((s.v * k / FPS, 0, 0)), s.fine(k).reshape(-1, 3))
    def to(s, k): s.m.to(s.at(k), s.at(k + 1))
class Under(Sheet):
    """A cloth worn below another one: where the two would run through each other, this one gives way."""
    over = None
    def fine(s, k):
        P = Sheet.fine(s, k)
        if s.over is None: return P
        return P - sum(w * s.way(min(max(k + j, 0), len(s.P) - 1)) for j, w in ((-2, .10), (-1, .23), (0, .34), (1, .23), (2, .10)))      # evenly over five pictures, so that nothing twitches
    def way(s, k):
        C = s.__dict__.setdefault('kept', {})
        if k in C: return C[k]
        P = Sheet.fine(s, k)
        from scipy.spatial import cKDTree
        from scipy.ndimage import gaussian_filter as soft, maximum_filter
        O = s.over.fine(k); n = np.cross(np.gradient(O, axis=0), np.gradient(O, axis=1)); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; O, n = O.reshape(-1, 3), n.reshape(-1, 3); r = O * [1, 1, 0]; n *= np.where((n * r).sum(1) < 0, -1, 1)[:, None]; q = P.reshape(-1, 3); d, i = cKDTree(O).query(q, k=6, distance_upper_bound=.075); ok = d[:, 0] < .075; i = np.where(d < .075, i, i[:, :1]); i[~ok] = 0; w = 1 / (np.where(np.isfinite(d), d, 9.) + .004); w /= w.sum(1, keepdims=True); m = (n[i] * w[..., None]).sum(1); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9; h = ((q - (O[i] * w[..., None]).sum(1)) * m).sum(1); side = np.sqrt(np.maximum(d[:, 0] ** 2 - h ** 2, 0)) * ok; deep = np.where(ok & (side < .022), np.clip(h + .018, 0, .055), 0).reshape(P.shape[:2]); g = lambda A, *z: np.stack([soft(A[..., c], 1.2, mode=('wrap', 'nearest')) for c in range(3)], -1); D = maximum_filter(deep, 3, mode=('wrap', 'nearest')); mv = g(m.reshape(P.shape) * D[..., None]); s.much = deep.max(); C[k] = mv; return mv
def KEPT(key, box={}):
    if not box: box.update(unpack('village'))
    return box[key].astype(float)


class Limbs:
    """A person whose arms are drawn anew for every picture as round limbs with fingers, so that a raised or bent arm keeps its shape."""
    sleeve = None; thick = 1.; under = None
    def bare(s, drop=()):
        P = []; arm = [i for i, q in enumerate(OW.J) if q[:-1] in ('up', 'low', 'hand') and q[-1] in 'LR']; s.skin = next(p for p in s.parts if p[0] == 'body')[5].mean(0) * .95
        for n, V, F, W, m, c in s.parts:
            if n.rstrip('0123456789') in ('bangle', *drop): continue
            if n in ('body', 'bodice'): F = F[~(W[:, arm].sum(1) > .45)[F].any(1)]
            if n == 'body' and s.under: F = F[~((V[:, 2] > s.under[0]) & (V[:, 2] < s.under[1]) & (W[:, arm].sum(1) < .2))[F].any(1)]      # under the skirt nothing is needed
            P.append((n, V, F, W, m, c))
        s.parts = P; s.skins = [Skin(V * s.size, W) for _, V, F, W, _, _ in P]; s.grips = getattr(s, 'grips', {1: .55, -1: .35}); s.aim, s.palm = getattr(s, 'aim', {}), getattr(s, 'palm', {}); s.more = [(n, F, m, c, V) for n, V, F, m, c in s.arms(None)]; return s
    def whole(s):
        """Body and arms as one member for Troupe."""
        class Whole:
            parts = s.parts + [(n, V, F, None, q, np.broadcast_to(np.asarray(c), (len(V), 3))) for n, F, q, c, V in s.more]; size = s.size
            def mesh(q, B): return s.mesh(B) + [a[1] for a in s.arms(B)]
            def grip(q, B, sd): M = np.eye(4); k = 'L' if sd > 0 else 'R'; w = (B['low' + k] @ np.append(V3(.015, .488 * sd, .955) * s.size, 1))[:3]; f = s.aim.get(sd, B['low' + k][:3, :3] @ V3(0, .3 * sd, -1)); M[:3, 3] = w + f / np.linalg.norm(f) * .085 + s.toward.get(sd, V3(0, 0, 0)); return M
        return Whole()
    toward = {}
    def arms(s, B):
        """Shoulder, elbow, wrist from the bones; a limb along a soft curve; palm, four fingers and a thumb; sleeve and bangles."""
        z = s.size; L = []; bod = lin(s.sleeve) if s.sleeve else None; tk = s.thick
        for k, sd in ARMS:
            m = lambda v: V3(v[0], v[1] * sd, v[2]) * z; g = lambda b, v: (B[b + k] @ np.append(m(v), 1))[:3] if B else m(v); S, E, W_ = g('up', OW.S0 if hasattr(OW, 'S0') else V3(-.01, .178, 1.405)), g('low', V3(-.015, .345, 1.165)), g('low', V3(.015, .488, .955)); d = W_ - E; d /= np.linalg.norm(d); u = E - S; u /= np.linalg.norm(u); C = spline(np.array([S - u * .02, S + (E - S) * .35, S + (E - S) * .72, E - u * .035, E - (u - d) * .006, E + d * .035, E + (W_ - E) * .35, E + (W_ - E) * .7, W_, W_ + d * .03]), 4); t = np.linspace(0, 1, len(C)); r = np.interp(t, (0, .10, .22, .36, .45, .55, .68, .85, .95, 1), (.046, .046, .043, .037, .034, .0365, .036, .025, .0205, .021)) * z * tk; V, F = OA.tube(C, r, 14); L.append(('arm' + k, V, F, 'skin', s.skin))
            hp_ = B['hand' + k][:3, :3] if B else np.eye(3); fr = np.array([1., 0, 0]) if B is None else B['chest'][:3, 0]; f = getattr(s, 'aim', {}).get(sd, d); f = f / np.linalg.norm(f); side = np.cross(f, getattr(s, 'palm', {}).get(sd, V3(0, -sd, 0))); side /= np.linalg.norm(side) + 1e-9; pn_ = np.cross(side, f)       # f: the way the fingers point, pn_: out of the palm
            c = np.array([W_ + d * .004, W_ * 1 + d * .022, W_ + f * .055, W_ + f * .085]); V, F = OA.tube(spline(c, 3), np.interp(np.linspace(0, 1, 10), (0, .3, .7, 1), (.021, .026, .031, .027)) * z, 12); q = V - W_; V = V - np.outer(q @ pn_, pn_) * .42 + np.outer(q @ side, side) * .22; L.append(('palm' + k, V, F, 'skin', s.skin)); cu = s.grips[sd]
            for i, (a, l) in enumerate(((-1.5, .068), (-.5, .078), (.5, .074), (1.5, .058))):
                p = W_ + f * .082 + side * a * .0165; e = [p - f * .014]; an = .15
                for w in (.42, .32, .26): e.append(p); p = p + (f * math.cos(an) + pn_ * math.sin(an)) * l * w; an += cu
                e.append(p); V, F = OA.tube(spline(np.array(e), 3), np.linspace(.0098, .0070, 13) * z, 8); L.append(('f%d' % i + k, V, F, 'skin', s.skin))
            b = W_ + f * .025 - side * .024 * sd; V, F = OA.tube(spline(np.array([b, b + f * .025 - side * .018 * sd + pn_ * .010, b + f * .055 - side * .022 * sd + pn_ * .024]), 4), np.linspace(.012, .0078, 9) * z, 8); L.append(('th' + k, V, F, 'skin', s.skin))
            if 1: V, F = OA.tube(np.array([S - u * a for a in (.052, .046, .034, .014, -.010, -.035, -.065, -.10)]), np.array([.004, .026, .044, .056, .0585, .056, .051, .047]) * z * (tk if bod is None else 1.01), 18); L.append(('delt' + k, V, F, *(('skin', s.skin) if bod is None else ('cloth', bod))))
            if not bod is None: n = 13; V, F = OA.tube(C[:n], np.linspace(.056, .050, n) * z * (1 + .025 * np.sin(np.arange(n) * 1.9)), 18); L.append(('sleeve' + k, V, F, 'cloth', bod))
            for i in range(4 if s.sleeve else 0): w0 = E + (W_ - E) * (.86 + .028 * i); x = np.cross(d, (0, .3, 1)); x /= np.linalg.norm(x); y = np.cross(d, x); a = np.linspace(0, 2 * np.pi, 25); V, F = OA.tube(w0 + np.outer(np.cos(a), x) * .0275 + np.outer(np.sin(a), y) * .0275, .0028, 6); L.append(('ring%d' % i + k, V, F, 'brass', lin('#c39a44')))
        return L


class Carrier(Limbs, OW.Woman):
    dress_ = ('#9c2f28', '#2c4b46', '#c98a2c'); sleeve = dress_[1]; under = (.40, 1.03)
    def __init__(s): OW.Woman.__init__(s, 4, .0125, s.dress_, veil=False); s.bare(('skirt',))
def eyes_(skin, h=V3(.022, 0, 1.6)):
    """Two living eyes: white, brown iris, pupil, an upper and a lower lid, brows; still, on the head bone."""
    L = []; a, b = np.meshgrid(np.linspace(0, np.pi, 25), np.arange(32) * 2 * np.pi / 32, indexing='ij'); a, b = a.ravel(), b.ravel(); D = np.stack([np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)], 1); F = np.array([(i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j) for i in range(24) for j in range(32)])
    for sd in (1, -1):
        c = h + V3(.0675, .031 * sd, .007); g = V3(1, .10 * sd, -.10); g /= np.linalg.norm(g); q = np.degrees(np.arccos(np.clip(D @ g, -1, 1))); col = np.where((q < 13)[:, None], lin('#0a0706'), np.where((q < 33)[:, None], lin('#3b2010'), lin('#c9bba6'))); L.append(('eyes', c + D * V3(.0135, .0150, .0125), F, 'eye', col)); up = (D[:, 2] > .30 - .12 * D[:, 1] * sd) & (D[:, 0] > -.1); lo = (D[:, 2] < -.42) & (D[:, 0] > -.1)
        for k, dark in ((up, .62), (lo, .85)): L.append(('lid', c + D * V3(.0148, .0166, .0139), F[k[F].all(1)], 'skin', np.broadcast_to(skin * dark, D.shape)))
        t = np.linspace(-1, 1, 11); v, f = OA.tube(np.stack([h[0] + .0880 - .010 * np.maximum(t, 0) ** 2 - .004 * t, sd * (.033 + .019 * t), h[2] + .0265 + .004 * (1 - t ** 2) - .003 * np.maximum(t, 0)], 1), .0030 * (1 - .55 * abs(t) ** 2), 7); L.append(('brow', v, f, 'hair', np.broadcast_to(lin('#130e0b'), v.shape)))
    return L
class Villager(Limbs, OW.Man):
    """A man of the village: turban, bare chest under a cotton wrap, a cloth round the hips or loose trousers."""
    thick = 1.12
    def see(s):
        P = []; J = OW.J; skin = next(p for p in s.parts if p[0] == 'body')[5].mean(0)
        for n, V, F, W, m, c in s.parts:
            if n == 'eyes': continue
            if n == 'turban': V = V.copy(); V[:, 2] += .026 * sm(-.02, .07, V[:, 0]) * sm(1.70, 1.61, V[:, 2])      # the edge lies on the brow, not on the eyes
            P.append((n, V, F, W, m, c))
        for n, V, F, m, c in eyes_(skin): P.append((n, V.astype(np.float32), F, np.eye(len(J), dtype=np.float32)[[J.index('head')] * len(V)], m, c))
        s.parts = P
    def __init__(s, seed, trousers=False): OW.Man.__init__(s, 'mahout', seed, .0125); s.under = None if trousers else (.52, .98); s.see(); s.bare(('tunic', 'lower', 'tail', 'sash') + (() if trousers else ('legs',)))


BODY = [('head', (-.000, 0, 1.622), (.124, .103, .112), None, 0), ('head', (-.093, 0, 1.580), (.052, .056, .052), None, 0), ('chest', (-.008, 0, 1.285), (.136, .178, .200), None, 0), ('waist', (.004, 0, 1.085), (.118, .150, .15), None, 0), ('neck', (-.02, 0, 1.43), (0, 0, 1.55), .064, .058), ('chest', (-.02, .0, 1.435), (-.01, .165, 1.405), .062, .066), ('chest', (-.02, .0, 1.435), (-.01, -.165, 1.405), .062, .066), ('pelvis', (-.012, 0, 1.03), (-.012, 0, .60), .150, .235)]
NU2, NV2 = 57, 45
NS, NW = 144, 27
def bodies(B, P, L, z, pad=.006):
    """Moves points of a cloth out of the body: egg shapes (r0 is None) and cones, each on its bone."""
    for bone, u, v, r0, r1 in L:
        M = B[bone]; u, v = np.array(u) * z, np.array(v)
        if r0 is None:
            r = (v + pad) * z; q = ((P - (M @ np.append(u, 1))[:3]) @ M[:3, :3]) / r; l = np.linalg.norm(q, axis=1); k = l < 1
            if k.any(): n = q[k] / r; n /= np.linalg.norm(n, axis=1, keepdims=True); P[k] += ((1 - l[k])[:, None] * n * r.min()) @ M[:3, :3].T
        else: a_, b_ = (M @ np.append(u, 1))[:3], (M @ np.append(v * z, 1))[:3]; ab = b_ - a_; t = np.clip((P - a_) @ ab / (ab @ ab), 0, 1); d = P - a_ - t[:, None] * ab; l = np.linalg.norm(d, axis=1) + 1e-9; r = ((r0 + (r1 - r0) * t) + pad) * z; k = l < r; P[k] += d[k] / l[k][:, None] * (r - l)[k][:, None]
    return P
UPPER = [('up' + k, (-.01, .178 * sd, 1.405), (-.015, .345 * sd, 1.165), .060, .050) for k, sd in ARMS] + [('low' + k, (-.015, .345 * sd, 1.165), (.015, .488 * sd, .955), .046, .034) for k, sd in ARMS]
LOWER = [('pelvis', (-.012, .05 * sd, .96), (-.012, .07 * sd, .90), .125, .120) for sd in (1, -1)] + [('thigh' + k_, (0, .092 * sd, .905), (.012, .098 * sd, .485), .105, .075) for k_, sd in ARMS] + [('shin' + k_, (.012, .098 * sd, .485), (-.012, .100 * sd, .080), .070, .048) for k_, sd in ARMS]
def skirt(m, pose, speed, long=.93, flare=1., folds=24, NS=144, NW=27, kg=.55, wind=(-.95, -.20, 0)):
    """A cloth round the hips, gathered in folds at the waist, wide at the hem; the legs push it from inside."""
    z = m.size; a, v = np.meshgrid(np.arange(NS) * 2 * np.pi / NS, np.linspace(0, 1, NW), indexing='ij'); k = v ** .75; r = .117 + .070 * sm(0, .16, v) + .135 * flare * v ** 1.1 + (.007 + .026 * k * flare ** .5) * np.sin(folds * a + .8 * np.sin(5 * a)); P = np.stack([r * np.cos(a) * .92 - .012, r * np.sin(a) * 1.05, 1.045 - long * v], -1).reshape(-1, 3) * z; c = OC.Cloth(P, kg / len(P)); I = c.sheet(NS, NW, 0., 3e-3, .8)
    for step, soft in ((1, 0.), (2, .8)):
        for q in range(step): c.link(I[NS - step + q], I[q], soft)
    q = np.stack([I[-1, :-1], I[0, :-1], I[0, 1:], I[-1, 1:]], 1); c.quads = np.concatenate([c.quads, q]); c.w = np.maximum(np.bincount(c.quads.ravel(), minlength=c.n), 1); top = I[:, :2].ravel(); c.pin(top); c.leash(np.arange(c.n), np.repeat(I[:, 0], NW), 1.004); c.drag = 1.0; return worn(c, pose, speed, {'pelvis': (top, P[top])}, lambda B, P: bodies(B, P, LOWER, z, 0.), OC.Wind(wind, .4, 8), 72)
class Flesh:
    """Keeps a cloth outside the true surface of its wearer (body, sleeves, arms), not only outside rough shapes."""
    def __init__(s, m, pad): s.m, s.pad, s.B = m, pad, None; s.w = m.whole(); s.use = [i for i, p in enumerate(s.w.parts) if p[0].startswith(('body', 'bodice', 'sleeve', 'arm', 'delt'))]
    def __call__(s, B, P):
        if s.B is not B:
            from scipy.spatial import cKDTree
            s.B = B; M = s.w.mesh(B); V, N = [], []
            for i in s.use:
                v, F = np.asarray(M[i]), np.asarray(s.w.parts[i][2]); k = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, -1]] - v[F[:, 1]]); n = np.zeros_like(v); [np.add.at(n, F[:, j], k) for j in range(F.shape[1])]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; n *= np.sign(((v - v.mean(0)) * n).sum()); V.append(v); N.append(n)
            s.V, s.N = np.concatenate(V), np.concatenate(N); s.T = cKDTree(s.V)
        d, i = s.T.query(P, distance_upper_bound=.07); k = np.flatnonzero(d < .07); i = i[k]; h = ((P[k] - s.V[i]) * s.N[i]).sum(1); q = h < s.pad; P[k[q]] += s.N[i[q]] * np.minimum(s.pad - h[q], .012)[:, None]; return P
def worn(c, pose, speed, pins, hit, wind, warm, late=None):
    """Lets a cloth fall on its wearer and walk along; speed: how fast the ground goes by. The points are kept in a frame that walks with the figure."""
    H = {}; out = []; pins = {b: (i, np.c_[p, np.ones(len(p))]) for b, (i, p) in pins.items()}
    def goal(B):
        G = c.P.copy()
        for b, (i, p) in pins.items(): G[i] = (p @ B[b].T)[:, :3]
        return G
    c.hits.append(lambda P, old: hit(H['B'], P.copy()))
    for k in range(-warm, int(SECONDS * FPS) + 2):
        t = k / FPS; B = {q: move((-speed * t, 0, 0)) @ v for q, v in pose(t).items()}; H['B'] = B; H['k'] = k
        if late and k == -warm // 3: late(c, B, pins)
        c.t = t + 5; c.step(1 / FPS, 20, (lambda P, t: wind(P, t) * (.25 if k < -warm // 2 else 1.)), goal(B))
        if k >= 0: out.append(c.P.astype(np.float32).copy())
    out = np.array(out); print('cloth moves', np.ptp(out, 0).max(0).round(2), flush=True); return out


def neck_band(B, P, z, r=.092, much=.042):
    """Cloth lies in the hollow of the neck instead of spanning from the head to the shoulders."""
    M = B['neck']; a = (M @ np.append(V3(-.020, 0, 1.445) * z, 1))[:3]; b = (M @ np.append(V3(-.004, 0, 1.545) * z, 1))[:3]; ab = b - a; t = (P - a) @ ab / (ab @ ab); w = np.clip(1 - abs(t - .85) / .45, 0, 1); d = P - a - t[:, None] * ab; l = np.linalg.norm(d, axis=1) + 1e-9; x = np.clip(l - r * z, 0, .10) * np.clip((.29 * z - l) / (.06 * z), 0, 1); return P - d / l[:, None] * (x * w * much)[:, None]
def drape():
    """Every cloth of the scene, once."""
    D = {}; m, pose = woman_figure(); z = m.size; a, b = np.meshgrid(np.linspace(-.80, .80, NU2), np.linspace(0, 1.12, NV2), indexing='ij'); hc = V3(.0, 0, 1.622) * z; x0 = hc[0] + .045; P = np.stack([x0 - b, a, 0 * a + hc[2] + .118 * z], -1).reshape(-1, 3); c = OC.Cloth(P, 1.6 * 1.12 * .13 / (NU2 * NV2)); c.sheet(NU2, NV2, 0., 4e-3, 2.2)
    dx, dy = P[:, 0] - hc[0], P[:, 1]; q = 1 - (dx / (.128 * z)) ** 2 - (dy / (.107 * z)) ** 2; pin = np.flatnonzero((q > .25) & (abs(dy) < .075) & (dx > -.06)); at0 = np.c_[P[pin, :2], hc[2] + .116 * z * np.sqrt(q[pin]) + .003]; c.pin(pin); mid = pin[np.argmin(abs(dy[pin]) + abs(dx[pin]))]; c.reach = (np.arange(c.n), np.full(c.n, mid), np.linalg.norm(P - P[mid], axis=1) * 1.01); c.drag = 1.2
    def late(c, B, pins):      # over the shoulders it stays where it was laid, like cotton on cotton; below that it hangs free
        I = np.arange(NU2 * NV2).reshape(NU2, NV2); u = a[:, 0]; v = b[0]; ids, at = [], []
        for i in np.flatnonzero(abs(u) < .33):
            y = u[i] * .62; w = abs(y) / .205
            for j in np.flatnonzero((v > .345) & (v < .43)): e = v[j] - .345; ids.append(I[i, j]); at.append((-.095 + .085 * w ** 2 - .03 * e, y, 1.488 - .050 * w ** 1.6 - e * (1.1 - .5 * w)))
        ids = np.array(ids); pins['chest'] = (ids, np.c_[np.array(at) * z, np.ones(len(ids))]); c.hold(ids, 220., 14.)
    fl = Flesh(m, .009); D['drape'] = worn(c, pose, WALK_W, {'head': (pin, at0)}, lambda B, P: fl(B, neck_band(B, bodies(B, P, BODY + UPPER, z), z)), OC.Wind((-.80, -.20, 0), .5, 7), 90, late); D['skirt'] = skirt(m, pose, WALK_W)
    m, pose = keeper_figure(ox_v()); D['wrap'] = wrap_(m, pose, ox_v()); D['loin'] = skirt(m, pose, ox_v(), .66, .42, 15, 120, 21, .34, (-.75, .2, 0)); m, pose = old_figure(); D['wrap2'] = wrap_(m, pose, 0.); return D
NU3, NV3 = 61, 31
def wrap_(m, pose, speed):
    """A cotton wrap round the shoulders: it hangs down the back and over both arms, the corners in front."""
    z = m.size; a, b = np.meshgrid(np.linspace(-.92, .92, NU3), np.linspace(0, .84, NV3), indexing='ij'); th = np.clip(a / .30, -1, 1); s_ = np.sign(a); e = np.maximum(abs(a) - .235, 0)
    P = np.stack([-.075 - 0 * a - b * .75 + np.minimum(e, .30) * .55, np.clip(a, -.235, .235) + s_ * e * .75, 1.50 - .10 * np.clip(abs(a) / .2, 0, 1) - .55 * b - .45 * e + .05], -1).reshape(-1, 3) * z; rest = np.stack([a, b, 0 * a], -1).reshape(-1, 3); c = OC.Cloth(rest, 1.84 * .84 * .17 / (NU3 * NV3)); c.sheet(NU3, NV3, 0., 4e-3, 1.6); c.P = P.copy(); c.goal = P.copy(); I = np.arange(NU3 * NV3).reshape(NU3, NV3); A = a[:, 0]; back = I[abs(A) < .24, 0]; y = A[abs(A) < .24]; edge = abs(A) < .47; ids = I[edge, 0]; y = abs(A[edge]); q = (0, .06, .12, .19, .27, .35, .47); at = np.c_[np.interp(y, q, (-.092, -.080, -.035, .030, .080, .112, .128)), np.sign(A[edge]) * np.interp(y, q, (0, .060, .098, .104, .098, .085, .066)), np.interp(y, q, (1.492, 1.488, 1.478, 1.462, 1.425, 1.370, 1.262))] * z; c.pin(ids); c.reach = (np.arange(c.n), np.full(c.n, I[NU3 // 2, 0]), np.linalg.norm(rest - rest[I[NU3 // 2, 0]], axis=1) * 1.02); c.drag = 1.2
    fl = Flesh(m, .011); return worn(c, pose, speed, {'chest': (ids, at)}, lambda B, P: fl(B, bodies(B, P, BODY + UPPER + LOWER, z)), OC.Wind((-.7, -.2 if speed == 0 else .25, 0), .5, 11 + int(speed == 0)), 96)


def keeper_figure(v):
    """He walks beside the bullock's shoulder, one hand on the slack rope."""
    m = Villager(8); T = 1.12; m.grips = {1: .40, -1: 1.05}
    def f(t):
        s_ = math.sin(4 * math.pi * t / T); B = m.march(t, 0, 0, v, T, carry={-1: ((.33, -.17, 1.06 + .010 * s_), (-.7, .55, -.6)), 1: ((.02 - .13 * math.sin(2 * math.pi * (t / T + m.ph[0]) - .4), .28, .885), (-1, .25, -.1))}, sway=.8); C = B['chest'][:3, :3]; m.aim = {-1: C @ V3(.95, .20, .05), 1: B['lowL'][:3, :3] @ V3(.10, .25, -1)}; m.palm = {-1: C @ V3(0, .5, -1), 1: -C[:, 1]}; return B
    return m, f
def old_figure():
    """He sits on the edge of the cot and twists a rope of coconut fibre between his palms."""
    m = Villager(21, True); m.parts = [(n, V, F, W, q, np.broadcast_to(lin('#b9b08e'), (len(V), 3)) if n == 'turban' else c) for n, V, F, W, q, c in m.parts]; z = m.size; m.grips = {1: .10, -1: .10}
    def f(t):
        a = math.sin(2 * math.pi * t / .9); r_ = move((0, 0, .535 - .955 * z)) @ about((0, 0, .955 * z), rot('y', 3)); B = m.spine(r_, 20 + 1.5 * a, 0, 16 + 2 * math.sin(.7 * t), 8 * math.sin(.8 * t + 1), 0); OW.legs(m, B, {sd: V3(.40 + .05 * sd, .13 * sd, .0) for sd in (1, -1)}, 12.); fw = B['chest'][:3, :3]
        for sd in (1, -1): m.hand(B, sd, V3(.36 + .040 * a * sd, .030 * sd, .765), (-.4, 1., -.35)); m.aim[sd] = V3(.85, -.12 * sd, .15); m.palm[sd] = V3(0, -sd, 0)
        return B
    return m, f


def woman_figure():
    """The figure and its pose at t: one hand steadies the pot, wherever the head goes; the other swings."""
    m = Carrier(); z = m.size
    def at(B): q = (B['head'] @ np.append(V3(.002, 0, 1.742) * z, 1))[:3]; P = np.eye(4); P[:3, :3] = .75 * np.eye(3) + .25 * B['head'][:3, :3]; P[:3, 3] = q; return P
    def g(t):
        B = m.march(t, 0, 0, WALK_W, 1.10, carry={1: ((.03, .165, 1.70), (-.2, 1, .1)), -1: ((.03 + .13 * math.sin(2 * math.pi * (t / 1.10 + m.ph[0]) - .4), -.29, .90), (-1, .25, -.1))}, sway=.8); P = at(B); w = (P @ np.array((-.03, .172, .035, 1)))[:3]; m.hand(B, 1, w, (-.25, 1, -.10)); m.aim = {1: P[:3, :3] @ V3(.20, -.25, 1.), -1: B['lowR'][:3, :3] @ V3(.05, .25, -1)}; m.palm = {1: V3(0, -1, 0), -1: B['chest'][:3, 1]}; return B
    m.pot_at = at; return m, g


class Woman_:
    """She, her pot and her head cloth."""
    def __init__(s, M):
        m, g = woman_figure(); s.m = m; th = OA.Things(); V, F = OA.turned([(-.014, .050), (-.018, .078), (.0, .092), (.018, .080), (.016, .050), (.0, .042), (-.014, .050)], 26); th.add('pad', V, F, 'cloth', '#8a6a3c', 'pot'); pot(th, 'pot', .165, '#8a4627'); 
        s.w = m.whole(); a = woman_at(0); s.f = Folk(s.w, g, lambda t: (a[0], a[1] - .05 * t, a[2]), M, th, lambda B: {'pot': m.pot_at(B)});
        n = Mat('skirt'); p = n.node('SeparateXYZ', n.attr('at')).node.outputs; e = n.f('SUBTRACT', .93, p[1]); w = n.f('ADD', n.noise(n.v('MULTIPLY', n.attr('at'), (700., 60., 1.)), 1., 2), n.noise(n.v('MULTIPLY', n.attr('at'), (60., 700., 1.)), 1., 2)); tri = n.f('SUBTRACT', n.f('MULTIPLY', n.f('ABSOLUTE', n.f('SUBTRACT', n.f('FRACT', n.f('DIVIDE', p[0], .047)), .5)), .055), n.f('SUBTRACT', e, .105)); line = n.f('MAXIMUM', n.map(n.f('ABSOLUTE', n.f('SUBTRACT', e, .098)), .004, .005, 1., 0.), n.map(n.f('ABSOLUTE', n.f('SUBTRACT', e, .018)), .008, .009, 1., 0.)); c = n.mix(n.map(e, .092, .094, 1., 0.), '#9c2f28', '#3c1a2e'); c = n.mix(n.f('MULTIPLY', n.f('MAXIMUM', line, n.f('MULTIPLY', n.map(tri, .0, .001), n.map(e, .102, .103))), .85), c, '#d3a94e'); c = n.v('SCALE', c, n.f('MULTIPLY', n.map(w, .7, 1.3, .84, 1.12), n.map(n.noise(n.attr('at'), 3., 4), .3, .7, .88, 1.08))); n.set(Base_Color=c, Roughness=.85, Sheen_Weight=.15, Normal=n.bump(w, .0008, 1.)); s.L = [Sheet('skirt', NS, NW, 1.175, .93, lit_through(n, c, .18, '#ffc090'), s.f, WALK_W, True), Sheet('drape', NU2, NV2, .80, 1.12, woven('veil', '#c4781e', '#7c1f1c', '#d8b25a', .80, 1.12, '#ead9a8', .38), s.f, WALK_W)]
    def to(s, k): s.f.to(k); [q.to(k) for q in s.L]


# ------------------------------------------------------------------ small life
class Hen:
    """A country hen at its food: walks a step, looks, pecks."""
    def __init__(s, x, y, a, ph, col, mat, size=1.):
        P = OA.solid(lambda P: smin(smin(smin(egg(P, (0, 0, .225), (.130, .088, .092), -12), cone(P, (.075, 0, .255), (.120, 0, .375), .050, .026), .05), smin(cone(P, (-.09, 0, .265), (-.185, 0, .375), .040, .030, .45), egg(P, (.126, 0, .392), (.028, .021, .023)), .02), .05), smin(egg(P, (-.012, .042, .160), (.040, .028, .052)), egg(P, (-.012, -.042, .160), (.040, .028, .052)), .004), .03), (-.27, -.13, .09), (.20, .12, .46), .0085); V, F = P[0] if isinstance(P[0], tuple) else P; V = np.asarray(V, float); c = np.repeat(lin(col)[None], len(V), 0) * (.55 + .9 * speck(V * [1, 1, 1.6], 42.))[:, None]; d = sm(-.10, -.17, V[:, 0])[:, None]; c = c * (1 - d) + lin('#17130f') * d; nk = sm(.27, .33, V[:, 2])[:, None] * (V[:, :1] > .04); c = c * (1 - nk) + lin(col) * 1.5 * nk; L = [(V, F, c)]
        for pts, r, cc, seg in (([(.146, 0, .392), (.165, 0, .388), (.182, 0, .378)], (.011, .008, .001), '#b58a3c', 6), ([(.100, 0, .412), (.118, 0, .428), (.140, 0, .424), (.150, 0, .408)], (.004, .011, .010, .003), '#a3201a', 6), ([(.142, 0, .378), (.142, 0, .350)], (.006, .009), '#a3201a', 6)): v, f = OA.tube(pts, r, seg); v[:, 1] *= .5; L.append((v, f, np.broadcast_to(lin(cc), (len(v), 3))))
        for q in range(7): b = -.5 + q / 6; v, f = OA.tube([(-.15, b * .03, .33), (-.21, b * .06, .39 + .03 * (1 - abs(b))), (-.255, b * .07, .375 + .02 * (1 - abs(b)))], (.012, .013, .002), 5); v[:, 1] = b * .06 + (v[:, 1] - b * .06) * .5; L.append((v, f, np.broadcast_to(lin('#1a1512'), (len(v), 3))))
        V0, F0, _ = L[0]; L.append(s.plumage(V0, np.asarray(F0), lin(col), np.random.RandomState(int(100 * abs(x) + 10 * abs(y))))); L += s.quills(np.random.RandomState(7)); L[0] = (V0, F0, L[0][2] * .55)
        s.n = sum(len(q[0]) for q in L); s.legs = []; off = 0; Fs = []
        for v, f, c in L: Fs.append(np.asarray(f) + off); off += len(v)
        s.V = np.concatenate([q[0] for q in L]); C = np.concatenate([q[2] for q in L]); s.x, s.y, s.a, s.ph, s.k = x, y, a, ph, size; lv, lf = s.leg(0); Fs.append(lf + off); C = np.r_[C, np.broadcast_to(lin('#a5823e'), (len(lv), 3))]; s.F = np.concatenate(Fs); s.m = Mover(flat_mesh('hen', s.at(0), s.F, mat, cols=dict(c=C)))
    def plumage(s, V, F, col, g):
        """Feathers laid like tiles from beak to tail: small and golden on the neck, broad and dark-edged on back and wing, soft below."""
        k = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, -1]] - V[F[:, 1]]); ar = np.linalg.norm(k, axis=1); i = g.choice(len(F), 2600, p=ar / ar.sum()); c = V[F[i]].mean(1) + g.normal(size=(2600, 3)) * .002; n = k[i] / ar[i][:, None]; n *= np.sign((n * (c - [0, 0, .24])).sum(1))[:, None]
        ok = (c[:, 0] < .118) & ~((c[:, 2] < .14)); c, n = c[ok], n[ok]; neck = sm(.27, .33, c[:, 2]) * (c[:, 0] > .02); tail = sm(-.09, -.16, c[:, 0]); d = np.where(neck[:, None] > .5, V3(-.45, 0, -1.), V3(-1., 0, -.35)); d = d * (1 - tail)[:, None] + V3(-.8, 0, .75) * tail[:, None] + g.normal(size=c.shape) * .12; d -= n * (d * n).sum(1)[:, None]; d /= np.linalg.norm(d, axis=1, keepdims=True); b = np.cross(n, d); ln = (.034 - .012 * neck + .012 * tail) * g.uniform(.8, 1.15, len(c)); w = ln * (.36 - .12 * neck); P = []
        for u, q, up in ((0, .45, .000), (.45, 1., .0035), (.80, .80, .0050), (1., .15, .0048)): m = c + d * (ln * u)[:, None] + n * (up + .001); P += [m - b * (w * q)[:, None], m + n * .0012 * (q > .5), m + b * (w * q)[:, None]]
        P = np.stack(P, 1); e = np.arange(len(c))[:, None, None] * 12; Q = (np.array([(j * 3 + h, j * 3 + h + 1, j * 3 + h + 4, j * 3 + h + 3) for j in range(3) for h in (0, 1)])[None] + e).reshape(-1, 4); base = col * (1 - .25 * speck(c, 30.))[:, None]; base = base * (1 - neck)[:, None] + col * V3(1.9, 1.75, 1.2) * neck[:, None]; belly = sm(.20, .16, c[:, 2]); breast = np.maximum(belly, sm(.03, .11, c[:, 0]) * sm(.30, .22, c[:, 2]))[:, None]; tone = speck(c * [1, 1, 1.5] + 3., 17.)[:, None]; base = base * (.62 + .80 * tone) * np.where(tone > .55, V3(1.12, 1.02, .85), V3(.92, .90, .95)); base = base * (1 - .75 * breast) + lin('#b08a5c') * .75 * breast; base = base * (1 - tail)[:, None] + lin('#15120f') * tail[:, None]; base = base * g.uniform(.75, 1.25, (len(c), 1)); shade = np.array([.45, .40, .45, .95, .70, .95, 1.15, .95, 1.15, .55, .75, .55])[None, :, None]; return P.reshape(-1, 3), Q, (base[:, None] * shade).reshape(-1, 3)
    def quills(s, g):
        """Tail: two rows of broad curved feathers, black with a green sheen."""
        L = []
        for q in range(14):
            b = -.5 + (q % 7) / 6; up = q // 7; u = np.linspace(0, 1, 9)[:, None]; root = V3(-.145, b * .022, .325 + .012 * up); d = V3(-.72, b * .55, .78 - .55 * abs(b) + .12 * up); d /= np.linalg.norm(d); ln = (.150 - .035 * abs(b) - .03 * up); m = root + d * ln * u + V3(-.05, 0, -.045) * u ** 2.2; sd = np.cross(d, V3(b * .6, 1., 0)); sd = np.cross(sd, d); sd /= np.linalg.norm(sd); w = .017 * np.sin(np.pi * np.clip(u * .86 + .12, 0, 1)) ** .6; lift = np.cross(d, sd) * .004; P = np.concatenate([np.stack([m[j] - sd * w[j], m[j] + lift, m[j] + sd * w[j]]) for j in range(9)]); F = np.array([(j * 3 + h, j * 3 + h + 1, j * 3 + h + 4, j * 3 + h + 3) for j in range(8) for h in (0, 1)]); c = np.tile(np.stack([lin('#1d2420'), lin('#0d0e0d'), lin('#1d2420')]), (9, 1)) * g.uniform(.8, 1.3); L.append((P, F, c))
        return L
    def leg(s, t):
        V, F, n = [], [], 0; g = s.gait(t)
        for sd in (1, -1):
            q = (g[1] + (.5 if sd < 0 else 0)) % 1; w = g[2]; x = w * .05 * math.cos(2 * math.pi * q); lift = w * .035 * max(0, math.sin(2 * math.pi * q)); a = V3(-.01, .040 * sd, .115); f = V3(x + .0, .038 * sd, .008 + lift)
            for pts, r in (([a, (a + f) / 2 + [-.025, 0, .01], f], (.022, .008, .006)), ([f, f + [.05, 0, -.004]], (.005, .003)), ([f, f + [.035, .028, -.004]], (.005, .003)), ([f, f + [.035, -.028, -.004]], (.005, .003)), ([f, f + [-.03, 0, -.004]], (.005, .003))): v, k = OA.tube(np.array(pts), r, 5); V.append(v); F.append(k + n); n += len(v)
        return np.concatenate(V), np.concatenate(F)
    def gait(s, t):
        """Way gone, phase of the step, how much it walks, how deep the head is."""
        u = (t / 3.1 + s.ph) % 1; n = math.floor(t / 3.1 + s.ph); go = float(sm(.02, .10, u) * (1 - sm(.26, .34, u))); way = .30 * (n + float(sm(.02, .34, u))); p = sum(float(sm(a, a + .045, u) * (1 - sm(a + .06, a + .12, u))) for a in (.42, .55, .66, .86)); return way, way / .16, go, p
    def at(s, t):
        way, st, go, p = s.gait(t); V = s.V.copy(); lean = R(16 + 26 * p); hip = V3(0, 0, .20); q = V - hip; a = R(24 * p); V = hip + np.stack([q[:, 0] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 1], -q[:, 0] * math.sin(a) + q[:, 2] * math.cos(a)], 1); nb = V3(.070 * math.cos(a) + .05 * math.sin(a), 0, .20 - .07 * math.sin(a) + .05 * math.cos(a)); w = sm(.05, .11, s.V[:, 0]) * sm(.22, .30, s.V[:, 2]); b = R(78 * p) * w; q = V - nb; stretch = 1 + .45 * p * w; V = nb + np.stack([q[:, 0] * np.cos(b) + q[:, 2] * np.sin(b), q[:, 1], -q[:, 0] * np.sin(b) + q[:, 2] * np.cos(b)], 1) * stretch[:, None]; V[:, 0] += .022 * go * w * math.sin(4 * math.pi * st); V[:, 2] -= .045; V[:, 2] = np.maximum(V[:, 2], .012)
        V = np.r_[V, s.leg(t)[0]] * s.k; a = R(s.a); x, y = s.x + way * math.cos(a), s.y + way * math.sin(a); return np.stack([x + V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a), y + V[:, 0] * math.sin(a) + V[:, 1] * math.cos(a), V[:, 2] + float(ground_z(x, y, False))], 1)
    def to(s, k): s.m.to(s.at(k / FPS), s.at((k + 1) / FPS))


def the_goat():
    """Tied to a post in the shade; it lifts its head and looks round when the bullock comes by."""
    B_ = beasts_(); mv, _ = B_.moves_beasts.small_moves('goat_b'); st, gr = mv['stand'], mv['graze']; K = [(-1., st[0]), (.5, st[7]), (.9, st[0]), (1.4, st[2]), (3.0, st[3]), (4.3, st[1])]
    def item(t):
        for (a, p), (b, q) in zip(K[:-1], K[1:]):
            if t <= b: return dict(B_.moves_beasts.blend(p, q, float(smooth((t - a) / (b - a)))), swish=22 * math.sin(9 * t) * max(0, math.sin(1.3 * t + 1)))
        return K[-1][1]
    b = Beast('goat_b', .66, item, lambda t: (12.35, -3.35, 118.), hide('goathide', .6)); q = np.array(b.S['neck'][1]); v = b.B.v[:b.B.nskin]; b.nk = np.argsort(abs(v[:, 0] - q[0]) + abs(v[:, 1]) + 2 * np.maximum(v[:, 2] - q[1] + .08, 0))[:12]; return b


def palm(G, seed):
    """A date palm in full crown: a trunk rough with old leaf bases, a hundred arching fronds, the oldest hanging dry."""
    import bpy
    g = np.random.RandomState(800 + seed); P, F, L, C, off = [], [], [], [], 0; h = g.uniform(6.2, 7.6); z = np.linspace(0, 1, 90); cv = np.stack([.5 * z * z * g.normal(), .5 * z * z * g.normal(), h * z - .2], 1); v, f = OA.tube(cv, .175 * (1 - .15 * z) * (1 + .13 * (np.arange(90) % 3 == 0)) + .10 * np.exp(-z * 14) + .10 * np.exp(-((z - 1) / .05) ** 2), 14); P.append(v); F.append(f); off = len(v); top = cv[-1]; T_ = [lin(q) for q in ('#5b6b38', '#6a7a40', '#4c5c30', '#74803f')]
    for i in range(104):
        a = i * 2.39996 + g.normal() * .1; e = np.radians(np.interp(i, [0, 20, 60, 92, 103], [86, 66, 30, -8, -55]) + g.normal() * 5); ln = g.uniform(2.1, 2.7) * (.8 if i < 8 else 1.); d = V3(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); n = 30; u = np.linspace(0, 1, n)[:, None]; q = top + d * .10 + d * ln * u - V3(0, 0, 1) * (.42 + .25 * g.rand()) * u ** 2.3 * ln * .50 * max(math.cos(e), .25); v, f = OA.tube(q[::3], np.linspace(.022, .004, len(q[::3])), 4); P.append(v); F.append(f + off); off += len(v); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S_ = np.cross(T, (0, 0, 1)); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-6; up = np.cross(S_, T); dry = i > 90; tw = g.normal() * .3
        for j in np.linspace(3, n - 1.01, 52):
            k = int(j); b = q[k] + (q[k + 1] - q[k]) * (j - k)
            for sd in (1, -1): w = .42 * math.sin(math.pi * min(j / n + .14, 1)) ** .55 * g.uniform(.8, 1.1); e_ = S_[k] * sd * .80 + T[k] * .55 + up[k] * (.30 + tw * sd) - V3(0, 0, .10 + .1 * dry); e_ /= np.linalg.norm(e_); o = T[k] * .017; mid = b + e_ * w * .5 + up[k] * .015; L += [b - o * .6, b + o * .6, mid + o, mid - o, mid - o, mid + o, b + e_ * w - V3(0, 0, .03) + o * .12, b + e_ * w - V3(0, 0, .03) - o * .12]; C += [(lin('#8a7146') if dry else T_[g.randint(4)]) * g.uniform(.7, 1.15)] * 8
    w = flat_mesh('wood', np.concatenate(P), np.concatenate(F), G.bark); l = flat_mesh('fronds', np.array(L), np.arange(len(L)).reshape(-1, 4), G.leaf, cols=dict(c=np.array(C)), smooth=False); d = (w.data, l.data); [bpy.data.objects.remove(o) for o in (w, l)]; return d


class Neem:
    """One tree whose every leaf moves: boughs sway together, leaves flutter each for itself."""
    def __init__(s, G):
        import bpy
        s.L = []; from scipy.spatial import cKDTree
        for kind in ('neem', 'bush', 'khejri'):      # crowns: leaves only where there are twigs, and three times as many
            for i, (w, l) in enumerate(G.k[kind]):
                g = np.random.RandomState(50 + i); V = np.empty(len(l.vertices) * 3, np.float32); l.vertices.foreach_get('co', V); V = V.reshape(-1, 4, 3); C = np.empty(len(l.vertices) * 4, np.float32); l.color_attributes['c'].data.foreach_get('color', C); C = C.reshape(-1, 4, 4)[:, 0, :3]; c = V.mean(1); W_ = np.empty(len(w.vertices) * 3, np.float32); w.vertices.foreach_get('co', W_); W_ = W_.reshape(-1, 3); near = cKDTree(W_).query(c)[0]; r = dict(neem=.34, bush=.14, khejri=.24)[kind]; ok = np.flatnonzero(near < r); m = {'neem': 2.6, 'bush': 1.6, 'khejri': 1}[kind] * len(V); m = int(m); j = ok[g.randint(len(ok), size=m)]; d = g.normal(size=(m, 1, 3)) * r * .30; d[:, :, 2] -= abs(d[:, :, 2]) * .4; a = g.uniform(0, 6.28, m); q = (V[j] - c[j][:, None]) * g.uniform(.85, 1.20, (m, 1, 1)); q = np.stack([q[..., 0] * np.cos(a)[:, None] - q[..., 1] * np.sin(a)[:, None], q[..., 0] * np.sin(a)[:, None] + q[..., 1] * np.cos(a)[:, None], q[..., 2]], -1); V2 = (c[j][:, None] + d + q).reshape(-1, 3); o = flat_mesh('leaves', V2, np.arange(len(V2)).reshape(-1, 4), G.leaf, cols=dict(c=np.repeat(C[j] * g.uniform(.8, 1.15, (m, 1)), 4, 0)), smooth=False); G.k[kind][i] = (w, o.data); bpy.data.objects.remove(o)
                if kind == 'neem' and i == 0:      # the big tree near by: leaves in sprays with sky between them, each leaf its own green
                    s.full = o_ = G.k[kind][i]; q = V2.reshape(-1, 4, 3).mean(1); k = speck(q, 2.6) + .45 * speck(q + 9.1, 6.5); ok = np.flatnonzero(k > np.quantile(k, .40)); g = np.random.RandomState(77); tint = np.array([(1.0, 1.0, .9), (1.5, 1.45, .8), (.62, .75, .62), (1.9, 1.7, .75)])[g.choice(4, len(ok), p=(.4, .28, .2, .12))]; o = flat_mesh('leaves', V2.reshape(-1, 4, 3)[ok].reshape(-1, 3), np.arange(4 * len(ok)).reshape(-1, 4), G.leaf, cols=dict(c=np.repeat(np.repeat(C[j] * g.uniform(.8, 1.15, (m, 1)), 4, 0).reshape(-1, 4, 3)[ok][:, 0] * tint, 4, 0)), smooth=False); G.k[kind][i] = (w, o.data); bpy.data.objects.remove(o)
        s.still = [s.full] + [(w, l.copy()) for w, l in G.k['neem'][1:]]      # far trees stand still and share one crown: moving ones cost memory for each tree
        for i in range(len(G.k['neem'])):
            w, l = G.k['neem'][i]; o = bpy.data.objects.new('live', l); bpy.context.scene.collection.objects.link(o); o.location = (0, 0, -400); o.hide_render = True; V = np.empty(len(l.vertices) * 3, np.float32); l.vertices.foreach_get('co', V); s.L.append((Mover(o), V.reshape(-1, 4, 3), np.random.RandomState(i).uniform(0, 6.28, (len(V) // 12, 3))))
    def at(s, V, p, t): c = V.mean(1); g = .7 + .5 * math.sin(.9 * t) + .3 * math.sin(2.1 * t + 1); h = np.clip(c[:, 2] - 2.4, 0, 6)[:, None]; sway = np.stack([.008 * np.sin(1.7 * t + .5 * c[:, 1]) - .006, .012 * np.sin(1.3 * t + .4 * c[:, 0] + 1), .003 * np.sin(2.2 * t + c[:, 0])], 1) * h * g; fl = np.sin(2 * math.pi * (1.1 + .6 * (p[:, :1] / 6.28)) * t + p) * .016 * g; out = V + sway[:, None] + fl[:, None] * np.array([.1, 1., 1.6, 1.])[None, :, None]; return out.reshape(-1, 3)
    def to(s, t): [m.to(s.at(V, p, t), s.at(V, p, t + 1 / FPS)) for m, V, p in s.L]


# ------------------------------------------------------------------ the well, the line, the birds
WX, WY, WZ, AX = 7.75, 1.02, 2.02, 52.      # middle of the well, height of the wheel, direction of its axle (degrees from the line of sight)
def well(M, B):
    """A round well of rough stone with a paved ring about it, two forked posts, a wooden wheel; the rope runs over it and a full pot hangs above the mouth."""
    n = Mat('wellstone'); c = n.col('c'); p = n.node('NewGeometry', out=0); a, b, f = n.noise(p, 5., 5, .6), n.noise(p, 26., 5, .68), n.noise(p, 120., 3, .6); wet = n.attr('wet', False); col = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .70, 1.20), n.f('MULTIPLY', n.map(b, .3, .7, .80, 1.16), n.map(f, .3, .7, .88, 1.10)))); col = n.mix(n.map(n.noise(p, 11., 5, .7), .60, .72, 0, .55), col, '#6d6a45'); hz = n.f('SUBTRACT', n.node('SeparateXYZ', p).node.outputs[2], float(ground_z(WX, WY, False))); damp = n.map(n.f('ADD', hz, n.f('MULTIPLY', a, .34)), .20, .52, 1., 0., 'SMOOTHSTEP'); moss = n.f('MULTIPLY', n.map(n.noise(p, 15., 6, .75), .46, .60), n.map(n.f('ADD', hz, n.f('MULTIPLY', b, .22)), .14, .46, .85, 0., 'SMOOTHSTEP')); col = n.mix(n.f('MULTIPLY', damp, .42), col, '#3a3026'); col = n.mix(moss, col, n.mix(n.map(f, .35, .65), '#3f4a20', '#6c7434')); n.set(Base_Color=n.mix(n.f('MULTIPLY', wet, .62), col, '#2a2119'), Roughness=n.f('SUBTRACT', .90, n.f('MULTIPLY', wet, .55)), Specular_IOR_Level=.3, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', a, .020), n.f('ADD', n.f('MULTIPLY', b, .010), n.f('MULTIPLY', f, .0025))), 1., .9)); m = n.m
    g = np.random.RandomState(41); z0 = float(ground_z(WX, WY, False)); V, F, C, W, k = [], [], [], [], 0; cs = [lin(q) for q in ('#8d7c66', '#9b8a72', '#75675a', '#a3906f', '#85705a', '#7d7468', '#94795a')]; d = V3(math.cos(R(AX)), math.sin(R(AX)), 0); s_ = np.cross(d, (0, 0, 1)); s_ = s_ if s_[1] > 0 else -s_
    def block(nu, nv, nw):      # a cube of six grids, finer along the ring
        P, Q, m = [], [], 0
        for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)):
            n_ = (nu, nv, nw); o1, o2 = [q for q in (0, 1, 2) if q != ax]; A, B_ = [q.ravel() for q in np.meshgrid(np.linspace(-1, 1, n_[o1]), np.linspace(-1, 1, n_[o2]), indexing='ij')]; v = np.zeros((len(A), 3)); v[:, ax] = sg; v[:, o1] = A; v[:, o2] = B_; q = quads(n_[o1], n_[o2]); flip = (sg > 0) == (ax == 1); P.append(v); Q.append((q[:, ::-1] if flip else q) + m); m += len(v)
        return np.concatenate(P), np.concatenate(Q)
    def stone(rad, ang, z, half, wet=0., rim=False):      # half: along the ring, through it, up
        """One hewn stone: flat faces and narrow, broken edges, here and there a corner struck off, no two alike."""
        nonlocal k
        half = np.array(half, float); b0, f0 = block(max(9, int(half[0] / .011)) if not rim else int(half[0] / .006), 13, 11); e = g.uniform(11., 24.); q = b0 / ((abs(b0) ** e).sum(1) ** (1 / e))[:, None]; far = np.sort(abs(q), 1)[:, 1]; q = q * half
        q = q * (1 + np.outer(q[:, 2] / half[2], (g.normal() * .025, 0, 0))) + np.outer(q[:, 0] / half[0], (0, g.normal() * .008, g.normal() * .0035)); n1, n2 = speck(q + g.uniform(0, 50), 9.) - .5, speck(q + g.uniform(0, 50), 34.) - .5; out = b0 / np.linalg.norm(b0, axis=1)[:, None]; q = q + out * (n1 * .016 + n2 * .007)[:, None] - out * (sm(.80, 1., far) * np.clip(n1 + .5 * n2 + .12, 0, 1) * .040)[:, None]
        for _ in range(g.randint(0, 3)):      # a corner or an edge that has broken away
            nn = g.choice((-1, 1), 3) * g.uniform((.4, .5, .5), (1., 1., 1.)); nn /= np.linalg.norm(nn); lim = (abs(nn) * half).sum() - g.uniform(.012, .034); over = q @ nn - lim; q = q - np.outer(np.maximum(over, 0), nn) * (.85 + .3 * n2[:, None])
        t = ang + q[:, 0] / rad; rr = rad + q[:, 1]; v = np.stack([WX + rr * np.cos(t), WY + rr * np.sin(t), z0 + z + q[:, 2] + g.normal() * .003], 1)
        if rim:      # what the rope has worn into it in a hundred years
            p = v - V3(WX, WY, z0); u_, w_ = p @ d, p @ s_
            for u0, wd, dp in ((.0, .020, .034), (.055, .014, .016), (-.05, .012, .010)): v[:, 2] -= dp * np.exp(-((u_ - u0) / wd) ** 2) * sm(.02, .035, q[:, 2]) * (w_ > 0)
        V.append(v); F.append(f0 + k); k += len(v); C.append(np.broadcast_to(cs[g.randint(len(cs))] * g.uniform(.74, 1.14), (len(v), 3))); W.append(np.full(len(v), wet) if np.ndim(wet) == 0 else wet)
    def parts(N, lo, hi): w = g.uniform(lo, hi, N) ** 1.25; return w / w.sum() * 2 * np.pi
    for row, h in enumerate((.128, .092, .106)):
        N = (13, 17, 14)[row]; w = parts(N, .5, 1.6); e = np.cumsum(w) + row * .3; zc = .10 + sum((.256, .184)[:row]) + h
        for i in range(N):
            half = w[i] * .74 / 2 - g.uniform(.004, .009); hh = h - g.uniform(.003, .007)
            if row == 0 and half > .15 and g.rand() < .45: stone(.74, e[i] - w[i] / 2, zc - hh * .52, (half, .155, hh * .46)); stone(.74, e[i] - w[i] / 2, zc + hh * .52, (half - .004, .150, hh * .46))      # two thin ones instead of a thick one
            else: stone(.74, e[i] - w[i] / 2, zc, (half, .155 * g.uniform(.93, 1.06), hh))
    N = 10; w = parts(N, .6, 1.4); e = np.cumsum(w)
    for i in range(N): stone(.745, e[i] - w[i] / 2, .795, (w[i] * .745 / 2 - .005, .195 * g.uniform(.94, 1.05), .050), float(abs((e[i] - w[i] / 2 - R(200) + np.pi) % (2 * np.pi) - np.pi) < .75), True)      # the broad stones on top, wet where the pots are filled
    for rad, N, hw in ((1.08, 15, .165), (1.42, 20, .16)):
        w = parts(N, .5, 1.6); e = np.cumsum(w)
        for i in range(N): an = e[i] - w[i] / 2; stone(rad + g.normal() * .016, an, .026 + g.normal() * .008 - .02 * (rad > 1.2), (w[i] * rad / 2 - .012, hw * g.uniform(.88, 1.04), .050), .9 * float(sm(.9, .3, abs((an - R(205) + np.pi) % (2 * np.pi) - np.pi))))
    V = np.concatenate(V); flat_mesh('wellstones', V, np.concatenate(F), m, dict(wet=np.concatenate(W)), dict(c=np.concatenate(C))); q = np.linspace(0, 2 * np.pi, 49); flat_mesh('shaft', np.concatenate([np.stack([WX + .60 * np.cos(q), WY + .60 * np.sin(q), 0 * q + z], 1) for z in (z0 + .80, z0 - 1.6)]), [(i, i + 1, i + 50, i + 49) for i in range(48)], M['dark'])
    # posts with a fork, the axle in them, the wheel
    d = V3(math.cos(R(AX)), math.sin(R(AX)), 0); o = V3(WX, WY, z0)
    for sd, se in ((1, 21), (-1, 22)):
        ft = o + d * sd * 1.10; tp = o + d * sd * .98 + [0, 0, WZ - .06]; pole('wellpost', ft - [0, 0, .15], tp, .062, M, '#5d4a35', .05, se, 14); s_ = np.cross(d, (0, 0, 1)); [pole('fork', tp - [0, 0, .05], tp + s_ * j * .085 + [0, 0, .21 + .03 * j], .036, M, '#5d4a35', .012, se + 5 + j, 10) for j in (1, -1)]
    ax = o + [0, 0, WZ]; pole('axle', ax - d * 1.13, ax + d * 1.13, .034, M, '#6b533a', .012, 31, 12); Mw = move(ax) @ rot('z', AX) @ rot('y', 90); [B.wheel(Mw @ move((0, 0, q)), .29) for q in (.0,)]
    # the rope: one side holds the pot, the other comes down to a peg between the stones and lies in a coil
    s_ = np.cross(d, (0, 0, 1)); s_ = s_ if s_[1] > 0 else -s_; rad = .325; u = np.linspace(0, np.pi, 26); over = ax + np.outer(np.cos(u), s_) * rad + np.outer(np.sin(u), (0, 0, 1)) * rad; tie = o + s_ * 1.40 + [0, 0, .10]; q = np.linspace(0, 1, 30)[:, None]; low = tie + (over[0] - tie) * q + s_ * .05 * np.sin(np.pi * q); P = np.concatenate([low[:-1], over]); V, F = OA.tube(P, .0125, 8); flat_mesh('wellrope', V, F, M['rope'], dict(rest=V), dict(c=np.broadcast_to(lin('#b39660'), (len(V), 3))))
    q = np.linspace(0, 11 * math.pi, 190); V, F = OA.tube(np.stack([(.06 + .0045 * q) * np.cos(q), (.06 + .0045 * q) * np.sin(q), .014 + .014 * np.sin(q * .31) + .012], 1), .0115, 6); V = V + tie + s_ * .22 - [0, 0, .035]; flat_mesh('coil', V, F, M['rope'], dict(rest=V), dict(c=np.broadcast_to(lin('#b39660'), (len(V), 3))))
    for an, r_, rr, z, col, sd in ((R(168), .745, .150, .845, '#7d4327', 21), (R(262), 1.12, .185, .078, '#8a4a2b', 22), (R(286), 1.40, .150, .070, '#5b3322', 23)): B.pot(WX + r_ * math.cos(an), WY + r_ * math.sin(an), z0 + z, rr, col, seed=sd, turn=sd * 40)
    return Bucket(M, ax - s_ * rad, s_, d)


class Bucket:
    """The pot on the rope: it turns a little and swings, and drops fall from it."""
    def __init__(s, M, top, side, d):
        s.top, s.side, s.d = top, side, d; L = .90; V, F = OA.tube(np.linspace((0, 0, 0), (0, 0, -L + .27), 24), .0125, 8); s.rope = flat_mesh('bucketrope', V, F, M['rope'], dict(rest=V[:, [2, 0, 1]]), dict(c=np.broadcast_to(lin('#b39660'), (len(V), 3)))); th = OA.Things(); pot(th, 'a', .155, '#8f4a2a', 24); Q = move((0, 0, -L - .03)); s.o = [s.rope]
        for q, v in zip(th.static(), th.at({'a': Q})): s.o.append(flat_mesh('bucket', v, q['F'], M[q['mat']], dict(rest=np.asarray(q['rest']) + 0.), dict(c=q['col'])))
        a = np.linspace(0, 2 * np.pi, 40); V, F = OA.tube(np.stack([.063 * np.cos(a), .063 * np.sin(a), 0 * a - L + .222], 1), .0125, 7); s.o.append(flat_mesh('noose', V, F, M['rope'], dict(rest=V), dict(c=np.broadcast_to(lin('#b39660'), (len(V), 3)))))
        n = Mat('drop'); n.set(Base_Color='#dfe6e6', Roughness=.05, Transmission_Weight=.6, IOR=1.33); P, F = ball((0, 0, 0), 1., 8); s.P, s.L = P, L; s.drops = Mover(flat_mesh('drops', s.at(0.), np.concatenate([np.asarray(F) + i * len(P) for i in range(7)]), n.m))
    def turn(s, t): return move(s.top) @ rot('z', 9 * math.sin(.9 * t + .4)) @ rot('x', 2.4 * math.sin(2 * math.pi * t / 2.0)) @ rot('y', 1.5 * math.sin(2 * math.pi * t / 2.0 + 1.1))
    def at(s, t):
        O = []
        for i in range(7): u = ((t + i * .37 + .11 * (i % 3)) / 1.3) % 1; fall_ = 1.3 * u; z = -s.L - .035 - 4.9 * fall_ ** 2; r_ = .0052 if z > -1.75 else .0001; e = s.turn(t)[:3, 3]; O.append(s.P * (r_, r_, r_ * 1.7) + e + [.01 * (i % 3 - 1), .01 * (i % 2), z])
        return np.concatenate(O)
    def to(s, k): t = k / FPS; [rail(o, [s.turn(t), s.turn(t + 1 / FPS)]) for o in s.o]; s.drops.to(s.at(t), s.at(t + 1 / FPS))


class Washing:
    """Cloth on a line between two posts behind the hearth, with the light behind it, moved by the wind."""
    def __init__(s, M):
        s.a, s.b = V3(12.4, 3.25, 1.90), V3(13.4, 5.85, 1.98); u = np.linspace(0, 1, 60)[:, None]; P = s.line(u[:, 0]); V, F = OA.tube(P, .0065, 6); flat_mesh('line', V, F, M['rope'], dict(rest=V), dict(c=np.broadcast_to(lin('#8d7550'), (len(V), 3)))); [pole('linepost', (p[0], p[1], -.1), (p[0] + .02, p[1], 2.05), .032, M, '#5f4930', .02, 61 + i, 9) for i, p in enumerate((s.a, s.b))]; s.c = []
        for i, (u0, wide, long, mt) in enumerate(((.06, .62, 1.12, woven('line1', '#c4781e', '#7c1f1c', '#d8b25a', .62, 1.12, '#ead9a8', .40)), (.56, .46, .80, woven('line2', '#d9cba6', '#7a2f20', '#c9a35a', .46, .80, None, .40)))):
            a_, b_ = np.meshgrid(np.linspace(-wide, wide, 61), np.linspace(0, long, 45), indexing='ij'); q = [a_, b_, u0, wide, long, i * 2.1]; s.c.append((Mover(flat_mesh('washing%d' % i, s.at(q, 0.), quads(61, 45), mt, dict(at=np.stack([a_.ravel(), b_.ravel(), 0 * a_.ravel()], 1)))), q))
    def line(s, u): return s.a + (s.b - s.a) * u[:, None] - np.outer(4 * u * (1 - u) * .16, (0, 0, 1))
    def at(s, q, t):
        x, y, u0, wide, long, ph = q; L = np.linalg.norm(s.b - s.a); P = s.line(np.clip(u0 + (x + wide).ravel() / L, 0, 1)).reshape(*x.shape, 3); d = (s.b - s.a) / L; n = np.cross(d, (0, 0, 1)); w = (y / long) ** 1.3; g = .75 + .35 * math.sin(.9 * t + ph) + .15 * math.sin(2.3 * t + 2 * ph); wave = .10 * np.sin(5.2 * x - 3.1 * t + ph) + .055 * np.sin(9.5 * x + 3.5 * y - 4.7 * t + 2 * ph) + .022 * np.sin(19. * x + 2. * y + ph); out = g * w * (.17 + wave) + .014 * np.sin(23. * x + ph) * (1 - w); gather = 1 - .05 * w * (1 + np.cos(np.pi * x / wide)); pinch = .020 * abs(np.sin(np.pi * (x + wide) / (2 * wide) * 3)) * (1 - y / long) ** 3
        return (P + n * out[..., None] - np.array([0, 0, 1.]) * (np.sqrt(np.maximum(y * y - .5 * out * out, 0)) + pinch)[..., None] + d * (x * (gather - 1))[..., None]).reshape(-1, 3)
    def to(s, k): t = k / FPS; [m.to(s.at(q, t), s.at(q, t + 1 / FPS)) for m, q in s.c]


class Flock:
    """Doves that cross the light in a loose company, each with its own beat."""
    def __init__(s, n=6):
        g = np.random.RandomState(15); s.b = [(V3(17.5 + g.uniform(-2., 2.), 5.2 + 1.15 * i + g.normal() * .35, 4.75 + g.uniform(-.55, .55)), V3(-.5 + g.normal() * .12, -3.7 + g.normal() * .16, .10 + g.normal() * .05), g.uniform(0, 6.28), g.uniform(5.2, 6.2)) for i in range(n)]; s.F = None; P = s.at(0.); s.o = Mover(flat_mesh('doves', P, s.F, plain('dove', '#a9a39a', .7)))
    def at(s, t):
        V, F, k = [], [], 0
        for p, v, ph, f in s.b:
            glide = float(sm(.55, .8, math.sin(1.35 * t + 2 * ph))); q = p + v * t + [0, 0, .10 * math.sin(1.1 * t + ph) + .018 * math.sin(2 * math.pi * f * t + ph + 2)]; d = v / np.linalg.norm(v); e = np.cross(d, (0, 0, 1)); e /= np.linalg.norm(e); u = np.cross(e, d); B, f_ = OA.tube([q + d * x + u * h for x, h in ((.165, .015), (.145, .02), (.12, .02), (.075, .008), (.02, 0), (-.05, 0), (-.10, .005), (-.18, .01))], [.004, .018, .020, .034, .048, .038, .022, .024], 8); V.append(B); F.append(np.asarray(f_) + k); k += len(B); w, w2 = (math.sin(2 * math.pi * f * t + ph + o) * (1 - glide) for o in (0., -.8)); tl = np.linspace(-1, 1, 7); a_ = q - d * .12; V.append(np.stack([a_ + e * x * .018 for x in tl] + [a_ - d * (.115 - .012 * abs(x)) + e * x * .075 - u * .01 for x in tl])); F.append(np.array([(i, i + 1, i + 8, i + 7) for i in range(6)]) + k); k += 14
            for sd in (1, -1): a1, a2 = .25 + .80 * w, .12 + 1.05 * w2; sp = np.linspace(0, 1, 13); r1, r2 = e * sd * math.cos(a1) + u * math.sin(a1), e * sd * math.cos(a2) + u * math.sin(a2); c0 = q + u * .022 + e * sd * .028 + np.outer(np.minimum(sp, .42) * .36, r1) + np.outer(np.maximum(sp - .42, 0) * .36, r2); lead = .055 + .03 * np.sin(np.minimum(sp / .42, 1) * math.pi * .5) - .176 * np.clip(sp - .42, 0, 1) ** 1.5; ch = .125 * (1 - .15 * sp) * np.where(sp > .9, .55, 1); V.append(np.stack([c0 + np.outer(lead, d), c0 + np.outer(lead - ch * .45, d) + u * .010, c0 + np.outer(lead - ch, d)], 1).reshape(-1, 3)); F.append(np.array([(3 * i + b_, 3 * i + b_ + 1, 3 * i + b_ + 4, 3 * i + b_ + 3) for i in range(12) for b_ in (0, 1)]) + k); k += 39
        s.F = np.concatenate(F); return np.concatenate(V)
    def to(s, k): s.o.to(s.at(k / FPS), s.at((k + 1) / FPS))


class Motes:
    """Dust that floats in the beams of light before us."""
    def __init__(s, n=150):
        g = np.random.RandomState(5); s.p = np.c_[g.uniform(2.6, 9., n), g.uniform(-1., 1., n), g.uniform(.5, 2.9, n)]; s.p[:, 1] *= .45 * s.p[:, 0]; s.w = g.uniform(0, 6.28, (n, 3)); s.r = g.uniform(.0018, .0042, n); m = Mat('mote'); m.L.new(m.node('Emission', (1., .80, .52), 1.15), m.o.inputs[0]); P, F = ball((0, 0, 0), 1., 6); s.P = P; s.m = Mover(flat_mesh('motes', s.at(0.), np.concatenate([np.asarray(F) + i * len(P) for i in range(n)]), m.m))
    def at(s, t): c = s.p + V3(-.05, -.14, .03) * t + .06 * np.sin(np.array([.9, .7, 1.1]) * t + s.w); return (c[:, None] + s.P[None] * s.r[:, None, None]).reshape(-1, 3)
    def to(s, k): s.m.to(s.at(k / FPS), s.at((k + 1) / FPS))


# ------------------------------------------------------------------ smoke and light
def passes(path):
    """The layers of a picture kept as numbers: Combined, Mist, Depth."""
    import bpy; bpy.utils.expose_bundled_modules(); import OpenImageIO as oiio; q = oiio.ImageInput.open(path); k, D = 0, {}
    while q.seek_subimage(k, 0): sp = q.spec(); D[sp.channelnames[0].split('.')[-2]] = np.asarray(q.read_image(k, 0, 0, sp.nchannels, 'float')).reshape(sp.height, sp.width, sp.nchannels); k += 1
    q.close(); return D
class Air:
    """Haze, mist and smoke. The light on it is taken from a map of shadows, seen from the sun; what it sends to the eye is added up along every line of sight and laid over the
    picture with its true depth. No grain, no flicker, and every beam moves with the smoke that shows it."""
    LO, HI, CELL = V3(-1, -14, -1.4), V3(52, 17, 9.), .16
    def __init__(s, plumes, sunlight=18., sky=(.44, .48, .55), sun=(1., .64, .33), once=False):
        import bpy
        from scipy.ndimage import gaussian_filter, map_coordinates
        keep = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'film', 'village_light.npz'); s.pl = plumes; s.E, s.sky, s.sun = sunlight, np.array(sky), np.array(sun); n = np.ceil((s.HI - s.LO) / s.CELL).astype(int); G = [s.LO[i] + (np.arange(n[i]) + .5) * s.CELL for i in range(3)]; g = np.random.RandomState(9); N = np.zeros((96, 96, 96), np.float32)
        for k, a in ((9., 1.), (4.5, .55), (2.2, .30), (1.1, .16)): q = gaussian_filter(g.normal(size=N.shape), k, mode='wrap'); N += a * q / q.std()
        s.N = (N / N.std()).astype(np.float32); s.mc = map_coordinates
        if os.path.exists(keep) and not once: s.L = np.load(keep)['L'].astype(np.float32) / 255.; return
        e1 = np.cross((0, 0, 1.), SUND); e1 /= np.linalg.norm(e1); e2 = np.cross(SUND, e1); C = np.array([[a, b, c] for a in (s.LO[0], s.HI[0]) for b in (s.LO[1], s.HI[1]) for c in (s.LO[2], s.HI[2])]); u, v = C @ e1, C @ e2; h = .055; nu, nv = int(np.ptp(u) / h) + 1, int(np.ptp(v) / h) + 1; top = 90.; D = s.seen(e1, e2, (u.min(), v.min()), h, nu, nv, top)
        X, Y, Z = np.meshgrid(*G, indexing='ij'); P = np.stack([X, Y, Z], -1).reshape(-1, 3); iu, iv = (P @ e1 - u.min()) / h, (P @ e2 - v.min()) / h; q = P @ SUND; L = np.zeros(len(P), np.float32)
        for a in (0, 1):
            for b in (0, 1): L += .25 * (q > D[np.clip(iu.astype(int) + a, 0, nu - 1), np.clip(iv.astype(int) + b, 0, nv - 1)] - .02)
        s.L = gaussian_filter(L.reshape(X.shape), .55); os.makedirs(os.path.dirname(keep), exist_ok=True); np.savez_compressed(keep, L=np.round(s.L * 255).astype(np.uint8)); print('light kept', os.path.getsize(keep) // 1000, 'kB', flush=True)
    def seen(s, e1, e2, low, h, nu, nv, top):
        """The village as the sun sees it: how far each ray gets, measured along SUND."""
        import bpy, tempfile
        sc = bpy.context.scene; cam = sc.camera; c = bpy.data.cameras.new('sunseye'); c.type = 'ORTHO'; c.clip_end = 400.; o = bpy.data.objects.new('sunseye', c); sc.collection.objects.link(o); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = e1, e2, SUND; M[:3, 3] = e1 * (low[0] + nu * h / 2) + e2 * (low[1] + nv * h / 2) + SUND * top; rail(o, (M, M)); c.ortho_scale = max(nu, nv) * h; r, y, im, vl = sc.render, sc.cycles, sc.render.image_settings, sc.view_layers[0]; keep = (r.resolution_x, r.resolution_y, r.use_motion_blur, r.filter_size, y.samples, y.use_denoising, y.max_bounces); r.resolution_x, r.resolution_y, r.use_motion_blur, r.filter_size, y.samples, y.use_denoising, y.max_bounces = nu, nv, False, .01, 1, False, 0; vl.use_pass_z = True; sc.camera = o
        im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; e = os.path.join(tempfile.mkdtemp(), 's.exr'); r.filepath = e; sc.frame_set(1); bpy.ops.render.render(write_still=True); A = passes(e)['Depth'][..., 0]; os.environ.get('KEEPEXR') and np.save(os.path.join(OUT, 'sunseye.npy'), A)
        sc.camera = cam; vl.use_pass_z = False; r.resolution_x, r.resolution_y, r.use_motion_blur, r.filter_size, y.samples, y.use_denoising, y.max_bounces = keep; bpy.data.objects.remove(o); D = A[::-1].T.astype(np.float32); return np.where(D > 390, -1e3, top - D)
    def noise(s, P, scale): return s.mc(s.N, ((P / scale) * 96 % 96).reshape(-1, 3).T, order=1, mode='grid-wrap').reshape(P.shape[:-1])
    def thick(s, P, t):
        """Extinction per metre at the points P."""
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; w = V3(-.10, -.22, .05); n = s.noise(P - w * t, V3(9., 7., 4.)); n2 = s.noise(P - w * 1.6 * t + 3.3, V3(3.6, 3.2, 1.7)); d = .0042 + .030 * np.exp(-((z - 2.3) / 1.9) ** 2) * np.clip(.62 + .55 * n + .22 * n2, .04, 3.) * sm(1.0, 5., x) * sm(40., 22., x); d = d * (1 - .72 * sm(2.7, 4.2, z) * sm(2.2, 3.6, y) * sm(17.5, 15.5, x)) + .050 * np.exp(-np.maximum(z - WATER, 0) / (.8 + .25 * np.clip(n, -1, 2))) * sm(24., 40., x + .3 * y) * np.clip(.7 + .4 * n, .1, 2)
        for px, py, pz, rise, r0, much, wx, wy, seed in s.pl:
            h = np.maximum(z - pz, 0); a = h / rise; cx = px + wx * a + .10 * h * np.sin(1.7 * h - 1.5 * t + seed) + .05 * h * np.sin(3.9 * h - 3.1 * t + 2 * seed); cy = py + wy * a + .10 * h * np.cos(1.4 * h - 1.3 * t + 1.7 * seed); r = r0 + .20 * h; q2 = ((x - cx) ** 2 + (y - cy) ** 2) / (r * r); k = (q2 < 7) & (z > pz) & (h < 7.5)
            if not k.any(): continue
            Q = P[k]; drift = V3(wx, wy, rise); n3 = s.noise(Q - drift * t + seed, V3(1.25, 1.25, 1.6)); n4 = s.noise(Q - drift * 1.15 * t + 2 * seed, V3(.55, .55, .75)); f = np.clip(.55 + .62 * n3 + .34 * n4, 0, None) ** 1.5; d[k] += much * (r0 / r[k]) ** 1.55 * np.exp(-q2[k] * (1.1 + .3 * n4)) * f * sm(0, .12, h[k]) * sm(7.5, 4., h[k])
        return d
    NEAR, FAR, K, SUB, SIZE = .8, 170., 40, 3, (320, 180)
    def slices(s, M, lens, t):
        """What the air does to a line of sight up to K distances, for every part of the picture: colour it gives, share of the light behind it that it takes."""
        w, h = s.SIZE; x, y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, (np.arange(h) + .5) / h * 2 - 1); a = 18. / lens; d = np.stack([x * a, y * a * 9 / 16, -np.ones_like(x)], -1) @ M[:3, :3].T; d /= np.linalg.norm(d, axis=-1, keepdims=True); D = np.r_[np.linspace(0, s.NEAR, 3)[:-1], np.geomspace(s.NEAR, s.FAR, (s.K - 1) * s.SUB + 1)]; T = np.ones((h, w)); I = np.zeros((h, w, 3)); cs = d @ SUND; hg = lambda g: (1 - g * g) / (4 * np.pi * (1 + g * g - 2 * g * cs) ** 1.5); ph = .72 * hg(.62) + .28 * hg(-.1); warm = np.clip((cs - .2) / .8, 0, 1)[..., None]; out = np.zeros((s.K, h, w, 4), np.float32)
        for k in range(1, len(D)):
            m, st = (D[k - 1] + D[k]) / 2, D[k] - D[k - 1]; P = M[:3, 3] + d * m; dn = s.thick(P, t); q = (P - s.LO) / s.CELL - .5; inside = ((P > s.LO) & (P < s.HI)).all(-1); li = np.ones((h, w)); li[inside] = s.mc(s.L, q[inside].T, order=1, mode='nearest'); li[P[..., 2] < -2.] = 0; tr = np.exp(-dn * st); src = (s.E * ph * li)[..., None] * s.sun + (s.sky * (1 - .35 * warm) + s.sun * .16 * warm); I = I + (T * (1 - tr))[..., None] * src * .96; T = T * tr
            if k >= 2 and (k - 2) % s.SUB == 0: out[(k - 2) // s.SUB] = np.concatenate([I / np.maximum(1 - T, 1e-5)[..., None], (1 - T)[..., None]], -1)
        return out
    def lay(s):
        """Puts the air into every material and the sky, so that it is mixed in for each sample of each pixel: soft edges stay soft."""
        import bpy
        t = bpy.data.node_groups.new('air', 'ShaderNodeTree'); t.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader'); t.interface.new_socket('Distance', in_out='INPUT', socket_type='NodeSocketFloat'); t.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader'); n = Mat.__new__(Mat); n.t, n.N, n.L = t, t.nodes, t.links; gi, go = n.N.new('NodeGroupInput'), n.N.new('NodeGroupOutput'); w, h = s.SIZE; c = 8; r = s.K // c; p = n.node('SeparateXYZ', n.node('TexCoord', out=5)).node.outputs; u = n.f('MINIMUM', n.f('MAXIMUM', p[0], .5 / w), 1 - .5 / w); v = n.f('MINIMUM', n.f('MAXIMUM', p[1], .5 / h), 1 - .5 / h); k = n.f('MULTIPLY', n.f('DIVIDE', n.f('LOGARITHM', n.f('DIVIDE', n.f('MAXIMUM', gi.outputs[1], s.NEAR), s.NEAR), math.e), math.log(s.FAR / s.NEAR)), s.K - 1.); k = n.f('MINIMUM', k, s.K - 1.001); k0 = n.f('FLOOR', k); fr = n.f('SUBTRACT', k, k0); s.tex = []; C = []
        for q in (k0, n.f('ADD', k0, 1.)): i = n.N.new('ShaderNodeTexImage'); i.interpolation = 'Linear'; i.extension = 'EXTEND'; n.L.new(n.node('CombineXYZ', n.f('DIVIDE', n.f('ADD', n.f('MODULO', q, float(c)), u), float(c)), n.f('DIVIDE', n.f('ADD', n.f('FLOOR', n.f('DIVIDE', q, float(c))), v), float(r))), i.inputs[0]); s.tex.append(i); C.append((i.outputs[0], i.outputs[1]))
        col = n.mix(fr, C[0][0], C[1][0]); al = n.f('ADD', n.f('MULTIPLY', C[0][1], n.f('SUBTRACT', 1., fr)), n.f('MULTIPLY', C[1][1], fr)); near = n.f('MINIMUM', n.f('DIVIDE', gi.outputs[1], s.NEAR), 1.); fac = n.f('MULTIPLY', n.f('MULTIPLY', al, near), n.node('LightPath')); x = n.N.new('ShaderNodeMixShader'); n.L.new(fac, x.inputs[0]); n.L.new(gi.outputs[0], x.inputs[1]); n.L.new(n.node('Emission', col, 1.), x.inputs[2]); n.L.new(x.outputs[0], go.inputs[0]); s.group = t
        for m in list(bpy.data.materials) + [bpy.context.scene.world]:
            if not m.node_tree or m.name.startswith('flame'): continue
            o = next((k for k in m.node_tree.nodes if k.type in ('OUTPUT_MATERIAL', 'OUTPUT_WORLD')), None)
            if not o or not o.inputs[0].links: continue
            g = m.node_tree.nodes.new('ShaderNodeGroup'); g.node_tree = t; src = o.inputs[0].links[0].from_socket; m.node_tree.links.new(src, g.inputs[0]); m.node_tree.links.new(g.outputs[0], o.inputs[0])
            if o.type == 'OUTPUT_WORLD': g.inputs[1].default_value = s.FAR
            else: m.node_tree.links.new(m.node_tree.nodes.new('ShaderNodeCameraData').outputs['View Distance'], g.inputs[1])
    def to(s, M, lens, t):
        import bpy
        A = s.slices(M, lens, t); w, h = s.SIZE; r = s.K // 8; A = A.reshape(r, 8, h, w, 4).transpose(0, 2, 1, 3, 4).reshape(r * h, 8 * w, 4); im = bpy.data.images.new('air', 8 * w, r * h, alpha=True, float_buffer=True, is_data=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(A.ravel()); im.update(); im.pack(); old = s.tex[0].image
        for q in s.tex: q.image = im
        if old: bpy.data.images.remove(old)


# ------------------------------------------------------------------ the picture
LENS = 34.
def eye_at(t): q = t / SECONDS; q = q + .06 * math.sin(math.pi * q); return look(V3(1.25 * q, .02 - .20 * q, 1.30 + .06 * q) + by_hand(t, 61, .012), V3(24., 1.2 + .5 * q, 1.95 - .10 * q) + by_hand(t, 62, .09))
def prints(ox, w):
    """Where hooves and feet come down while we look, and where they came down before."""
    g = np.random.RandomState(4)
    for f, a, l, b in ((ox, R(6), .062, .056),):
        for k in range(-3, 9):
            for s_, off in ((.115, 0.), (-.115, .5)):
                for dx in (.10, .16): x, y, _ = f((k + off + dx) * OX_T); TRACKS.append((x + .30 + g.normal() * .02, y + s_ * OX_H + g.normal() * .02, l, b, a))
    for _ in range(90): x, y = g.uniform(1.5, 15), g.normal() * 1.1 - .3; TRACKS.append((x, y, *((.062, .055) if g.rand() < .6 else (.11, .045)), g.normal() * .5 + (0 if g.rand() < .5 else 3.14), .5))


def the_keeper(M, v): m, f = keeper_figure(v); a = ox_at(v)(0); x, y = a[0] - .30, a[1] - .84; k = Folk(m.whole(), f, lambda t: (x, y, a[2]), M); w = Sheet('wrap', NU3, NV3, .92, .84, woven('wrapcloth', '#c9b894', '#6e2a1c', '#b98a3a', .92, .84, None, .22), k, v); l = Under('loin', 120, 21, 1.0, .66, woven('loincloth', '#d6cbb0', '#7a2f20', '#d6cbb0', 9., .66, None, .22, edge=.03), k, v, True); l.over = w; return k, [w, l]


def build():
    import bpy
    M = more_stuffs(stuffs()); n = Mat('cloth2'); r = n.attr('rest'); c = n.col('c'); th = n.f('ADD', n.noise(n.v('MULTIPLY', r, (420., 420., 40.)), 1., 2), n.noise(n.v('MULTIPLY', r, (40., 40., 420.)), 1., 2)); soft = n.noise(r, 7., 3, .5); n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(th, .7, 1.3, .88, 1.10), n.map(soft, .3, .7, .90, 1.08))), Roughness=.88, Sheen_Weight=.12, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', th, .0009), n.f('MULTIPLY', n.noise(n.v('MULTIPLY', r, (14., 14., 5.)), 1., 3), .010)), 1., .8)); M['cloth'] = n.m
    ox = Ox(lambda t: ox_at(ox_v())(t), M); prints(ox_at(ox.v), None); print('bullock', flush=True)
    earth(M); T = Thatch(M); B = Bits(M); print('ground', flush=True)
    # left: the long house in whose shade the picture begins; right: two houses with their fronts in the sun; more behind
    Hut(T, M, 6.0, 6.0, 0, 3.8, 1.75, 1.95, 1.9, .85, doors=(), windows=(), seed=1, posts=4)
    Hut(T, M, 12.6, -7.1, 4, 3.3, 1.85, 2.0, 2.0, .80, doors=((-1.05, .46, .0, 1.72),), windows=((1.35, .30, .95, 1.50),), seed=2, posts=4, cakes=(2.05, .80, 4, 3))
    Hut(T, M, 21.2, -6.9, -8, 3.2, 1.8, 1.95, 1.9, .75, doors=((.2, .46, .0, 1.70),), windows=((-1.7, .26, .95, 1.45),), seed=3, posts=3, cell=.045)
    Hut(T, M, 27.5, 13.0, 20, 2.5, 1.6, 1.85, 1.8, .7, doors=((-.4, .44, 0, 1.65), (5.6, .44, 0, 1.65)), seed=4, cell=.06, posts=0); Hut(T, M, 31., -5.8, 10, 2.4, 1.6, 1.85, 1.8, .7, doors=((.3, .44, 0, 1.65),), seed=5, cell=.06); rick(T, M, 17.3, -4.7, 1.05, 2.5); print('houses', flush=True)
    # the eave over our heads, and what stands on its bank
    w = move((-1.35, 2.72, .05)) @ rot('z', -90); roof(T, M, w, 1.2, 3.62, 1.95, 3.5, seed=8, poles=False); pole('post', (2.02, 1.72, 0), (2.02, 1.72, 2.1), .055, M, '#5f4930', .03, 9, 12); slab_(M, np.eye(4), .6, 3.1, 1.12, 3.4, .42, seed=9)
    for x, y, r, c, sd in ((2.62, 1.52, .19, '#7d4327', 1), (2.98, 1.92, .16, '#5b3322', 2), (2.45, 2.05, .21, '#85492b', 3)): B.pot(x, y, .42, r, c, seed=sd)
    z = lambda x, y: float(ground_z(x, y, False)); g = np.random.RandomState(3)
    # before the houses
    B.cot(move((10.75, -3.98, z(10.75, -3.98))) @ rot('z', 4)); [B.pot(x, y, .30, r, c, seed=k, turn=k * 50) for k, (x, y, r, c) in enumerate(((13.9, -4.55, .20, '#7d4327'), (14.3, -4.75, .18, '#6b3a24'), (14.05, -4.95, .15, '#8a4a2b'), (14.75, -4.50, .23, '#5a3424')))]; B.pot(14.02, -4.62, .30 + .335, .145, '#8a4e30', seed=8)
    B.basket(move((12.95, -4.93, .72)) @ rot('x', -72), .30, .06); B.basket(move((9.4, -4.85, .33)), .24, .14); B.wheel(move((16.2, -4.55, .66 + z(16.2, -4.5))) @ rot('z', 8) @ rot('x', 76)); B.logs(move((8.6, -3.55, z(8.6, -3.5))) @ rot('z', 78), 34); B.fence((15.6, -3.9, 0), (19.0, -3.55, 0)); B.fence((13.2, 7.6, 0), (22.5, 6.4, 0), .95, 5); B.fence((22.6, 6.3, 0), (30, 3.4, 0), .9, 6)
    # the hearth: three lumps of clay, a pot over the fire
    hx, hy = 11.3, 2.75; hz = z(hx, hy); [B.turned([(0, 0), (.10, 0), (.105, .10), (.075, .19), (.0, .21)], move((hx + .17 * math.cos(a), hy + .17 * math.sin(a), hz)), 'mud', '#6a5038', 14) for a in (.4, 2.5, 4.6)]; B.pot(hx, hy, hz + .17, .165, '#2a1a12', seed=11); [pole('fire', (hx - l_ * math.cos(a), hy - l_ * math.sin(a), hz + .035 + .02 * i), (hx + .05 * math.cos(a), hy + .05 * math.sin(a), hz + .05 + .02 * i), g.uniform(.011, .019), M, ('#4a3626', '#6a543a')[i % 2], .03, i * 7, 7) for i, (a, l_) in enumerate(((.05, .5), (.35, .62), (.7, .45), (1.0, .58), (1.35, .4), (2.6, .3), (3.4, .34)))]
    n = Mat('ember'); p = n.node('NewGeometry', out=0); e = n.node('Emission', (1., .20, .025), n.map(n.noise(p, 45., 3), .42, .66, .15, 9.)); n.L.new(e, n.o.inputs[0])
    for _ in range(26): r_, a = .085 * g.rand() ** .5, g.uniform(0, 6.28); P, F = ball((0, 0, 0), 1., 9); flat_mesh('ember', P * g.uniform(.008, .019, 3) + [hx + r_ * math.cos(a), hy + r_ * math.sin(a), hz + .015 + .02 * g.rand()], F, n.m)
    flames = [FO.Flame(lambda t, x=x, y=y: V3(hx + x + .012 * math.sin(5 * t + x * 90), hy + y, hz + .06), 30 + i, k) for i, (x, y, k) in enumerate(((.02, -.03, .50), (-.05, .03, .36)))]
    bucket, washing, doves, motes = well(M, B), Washing(M), Flock(), Motes(); print('well', flush=True)
    feather = Mat('feather'); c = feather.col('c'); feather.set(Base_Color=c, Roughness=.6, Specular_IOR_Level=.3); hens = [Hen(8.7, 2.45, -150, .1, '#6e3a18', feather.m), Hen(9.5, 2.05, 20, .45, '#a88a60', feather.m, .95), Hen(9.2, 2.85, 200, .8, '#4a2a18', feather.m, 1.05), Hen(7.35, -3.02, -74, .3, '#74401c', feather.m, .96), Hen(12.9, -2.9, -60, .65, '#b09a78', feather.m, .9)]; goat = the_goat(); pole('peg', (12.7, -3.75, -.1), (12.7, -3.75, .62), .035, M, '#5f4930', .01, 3); tether = Lead(lambda k: V3(12.7, -3.75, .42), lambda k: goat.at(k)[goat.nk].mean(0), M['rope'], .95, .006); print('yard', flush=True)
    # trees, grass, river, far bank
    G = LA.Grove(9); G.k['palm'] = [palm(G, q) for q in (1, 2)]; live = Neem(G); up = lambda x, y: z(x, y); [G.put(k, x, y, s_, a, i, up(x, y) if x < 60 else WATER) for k, x, y, s_, a, i in (('neem', 16.2, 5.3, 1.32, 1.2, 0), ('neem', 17.5, -11.8, 1.15, 3.1, 1), ('neem', 28.5, -10.5, 1.2, 5.0, 2), ('neem', 7.5, 11.5, 1.1, .7, 1), ('neem', 36, 15.5, 1.0, 2.2, 2), ('bush', 22.8, 5.0, .8, 0, 0), ('bush', 24.6, 5.9, 1., 2, 1), ('bush', 29., -2.6, .9, 4, 2), ('bush', 14.6, 6.9, .8, 1, 1), ('bush', 31, 2.9, .7, 5, 0))]
    [G.put('palm', x, y, s_, a, i, z(x, y)) for x, y, s_, a, i in ((33.5, 5.2, 1.0, .5, 0), (35.6, 6.9, 1.15, 2.5, 1), (36.5, -3.6, .95, 4.1, 1), (37.8, -2.7, 1.12, 1.7, 0), (39.2, 10.4, 1.2, 3.3, 0), (24.5, -10.2, 1.25, 1.1, 1))]
    G.k['neem'] = live.still
    for _ in range(95): x = g.uniform(150, 215); G.put(('neem', 'neem', 'neem', 'date')[g.randint(4)], x, g.uniform(-.75, .75) * x, g.uniform(1.0, 2.0), g.uniform(0, 6), g.randint(3), WATER + .8)
    spots = []
    while len(spots) < 1500:
        x, y = 3 + 34 * g.rand() ** 1.2, g.uniform(-5, 12); d = abs(y + .1)
        if d > 2.7 + 1.0 * float(noisy(x, y, 1.6, 8, 2)) and not (2.6 < x < 10.8 and 3.4 < y < 8.8) and not (x < 17 and y < -4.2) and g.rand() < float(sm(-.25, .3, noisy(x, y, 1.9, 14, 2))) * (.35 + .65 * float(sm(2.5, 5, d))): spots.append((x, y, .55 + .5 * g.rand()))
    grass = Grass(spots, OC.Wind((-1.6, -1.8, 0), .5, 4), tall=.26); grass.at[:, 2] = ground_z(grass.at[:, 0], grass.at[:, 1], False) - .01
    shore = []
    while len(shore) < 420:
        x, y = g.uniform(27, 52), g.uniform(-22, 34); q = float(ground_z(x, y, False))
        if WATER - .16 < q < WATER + .22 and noisy(x, y, 3.1, 44, 2) > -.12: shore.append((x, y, g.uniform(.55, 1.15)))
    reeds = Grass(shore, OC.Wind((-1.6, -1.8, 0), .5, 6), tall=1.35, seed=8, blades=40); reeds.at[:, 2] = np.minimum(ground_z(reeds.at[:, 0], reeds.at[:, 1], False), WATER) - .02
    n = Mat('river'); p = n.node('NewGeometry', out=0); tm = n.node('Value'); q = n.v('ADD', n.v('MULTIPLY', p, (2.2, 1.3, 1.)), n.node('CombineXYZ', n.f('MULTIPLY', tm, .5), n.f('MULTIPLY', tm, .3), n.f('MULTIPLY', tm, .7))); n.set(Base_Color='#1a2723', Roughness=.06, IOR=1.33, Normal=n.bump(n.f('ADD', n.noise(q, 1., 4, .55), n.f('MULTIPLY', n.noise(n.v('SCALE', q, 5.), 1., 3), .16)), .055, 1.)); flat_mesh('river', [(18, -260, WATER), (260, -260, WATER), (260, 260, WATER), (18, 260, WATER)], [(0, 1, 2, 3)], n.m); far = Mat('farbank'); far.set(Base_Color='#6f6a45', Roughness=1.); flat_mesh('farbank', [(148, -260, WATER - .1), (170, -260, WATER + 1.4), (170, 260, WATER + 1.4), (148, 260, WATER - .1), (900, -800, WATER + 1.5), (900, 800, WATER + 1.5)], [(0, 1, 2, 3), (1, 4, 5, 2)], far.m)
    n = Mat('dusthill'); n.L.new(n.node('Emission', (.95, .80, .62), .62), n.o.inputs[0]); y = np.linspace(-900, 900, 300); hh = 26 + 60 * (noisy(y, 0 * y, 330., 2, 5) + .28).clip(0, 2); flat_mesh('hills', np.stack([np.r_[y * 0 + 1200, y * 0 + 1200], np.r_[y, y], np.r_[y * 0 - 3, hh]], 1), quads(2, 300), n.m)
    print('all built', flush=True); return dict(M=M, folk=[ox, bucket, washing, doves, motes, goat, tether], hens=hens, live=live, grass=[grass, reeds], tm=tm.node, flames=flames)


def ox_v(): return beasts_().moves_beasts.cattle_gait('walk').stride * OX_H / OX_T
PLUMES = [(11.3, 2.75, .25, .62, .13, 1.15, -.10, -.16, 1.), (11.2, 4.05, .15, .78, .075, 3.4, -.05, -.07, 6.2), (7.6, 5.4, 3.0, .45, .55, .20, -.10, -.20, 2.4), (4.8, 6.2, 3.3, .45, .55, .16, -.10, -.20, 4.1), (12.2, -6.8, 3.6, .45, .60, .17, -.06, -.12, 5.5), (27.4, 12.8, 2.9, .45, .6, .22, -.05, -.14, 3.3)]
def draw_village(frames):
    """Each picture: light on solid things by Cycles, then the air over it."""
    import bpy, time, tempfile
    s, cam = scene(sun=SUN2, exposure=float(os.environ.get('EXPOSURE', -.15)), clouds=1.1, cloudseed=31., power=48.); c_ = s.cycles; c_.max_bounces, c_.diffuse_bounces, c_.glossy_bounces, c_.transmission_bounces, c_.transparent_max_bounces = 4, 3, 2, 2, 6; cam.data.lens = LENS; cam.data.clip_start = .1; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.
    K = build(); [o.to(0) for o in K['folk']]; bpy.context.view_layer.update(); hid = [m.o for m in ()]; t0 = time.time(); bpy.utils.expose_bundled_modules(); air = Air(PLUMES, once=ARG[0] == 'light'); print('shadows', round(time.time() - t0, 1), 's', flush=True)
    if ARG[0] == 'light': return
    air.lay(); d = os.path.join(OUT, 'village'); os.makedirs(d, exist_ok=True); tmp = tempfile.mkdtemp(); im = s.render.image_settings; im.media_type = 'IMAGE'; im.file_format = 'PNG'; im.color_mode = 'RGB'; im.color_depth = '8'
    for f in frames:
        p = os.path.join(d, '%04d.png' % f)
        if os.path.exists(p): continue
        t0 = time.time(); t = f / FPS; E = eye_at(t); rail(cam, (E, eye_at(t + 1 / FPS))); cam.data.dof.focus_distance = 7.4; [o.to(f) for o in K['folk']]; [h.to(f) for h in K['hens']]; K['live'].to(t); [q.to(t) for q in K['grass']]; K['tm'].outputs[0].default_value = t; [q.to(t, os.path.join(tmp, 'f%d_%d.vdb' % (i, f)), .10) for i, q in enumerate(K['flames'])]; s.frame_set(1); c_.seed = f
        air.to(E, LENS, t); t1 = time.time(); s.render.filepath = p + '.part.png'; shoot(p); print('picture', f, round(t1 - t0, 1), '+', round(time.time() - t1, 1), 's', flush=True)


# ------------------------------------------------------------------ one figure alone
def try_(frames, what):
    import bpy, time
    s, cam = scene(sun=(float(os.environ.get('AZ', 36)), 24.), exposure=-.3, power=26.); s.cycles.max_bounces = 3; cam.data.lens = float(os.environ.get('LENS', 60)); M = stuffs(); n = Mat('floor'); n.set(Base_Color='#8d7250', Roughness=.95); flat_mesh('floor', [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], n.m); L = []; V_ = .85
    if what == 'ox': o = Ox(lambda t: (-o.v * t if 0 else 0, 0, 0), M); L = [o]; V_ = o.v; d = V3(0, 0, .85)
    elif what == 'pair': o = Ox(lambda t: ox_at(o.v)(t), M); k, dr = the_keeper(M, o.v); L = [o, k, *dr, Lead(o.ring, lambda j: k.fist(j, -1), M['rope'], 1.05)]; d = V3(9.4, -1.9, .8)
    elif what == 'old': more_stuffs(M); m, fn = old_figure(); so = Folk(m.whole(), fn, lambda t: (0, 0, 0), M); L = [so, Sheet('wrap2', NU3, NV3, .92, .84, woven('w', '#8a4a2c', '#d0b98a', '#5a2418', .92, .84, None, .2), so)]; Bits(M).cot(move((-.36, 0, 0)) @ rot('z', 90)); d = V3(0, 0, .7)
    elif what == 'hen': n = Mat('feather'); n.set(Base_Color=n.col('c'), Roughness=.6); L = [Hen(.35 * i, 0, 60 + 50 * i, i * .27, c, n.m) for i, c in enumerate(('#7a3f1e', '#a88a60', '#4a2a18'))]; d = V3(.35, 0, .2)
    elif what == 'tree': G = LA.Grove(9); G.k['palm'] = [palm(G, 1)]; lv = Neem(G); G.put('neem', 0, 0, 1.3, 1.2, 0, 0.); G.put('palm', 5, -7, 1., 0, 0, 0.); G.put('bush', -4, 3, 1., 0, 0, 0.); d = V3(1, -2, 3.5)
    elif what == 'well': more_stuffs(M); B = Bits(M); L = [well(M, B)]; d = V3(WX, WY, 1.0)
    elif what == 'line': more_stuffs(M); L = [Washing(M)]; d = V3(12.9, 4.5, 1.3)
    elif what == 'doves': L = [Flock()]; d = V3(17.5, 4., 4.6)
    elif what == 'woman': L = [Woman_(M)]; d = V3(5.35 + WALK_W * frames[0] / FPS, .95, 1.05)
    if 'AT' in os.environ: d = V3(*[float(q) for q in os.environ['AT'].split(',')])
    e = [float(q) for q in os.environ.get('EYE', '-4,-7,1.6').split(',')]; d_ = os.path.join(OUT, 'try'); os.makedirs(d_, exist_ok=True); rail(cam, (look(d + V3(*e), d),) * 2)
    for f in frames: t0 = time.time(); [q.to(f) for q in L]; s.frame_set(1); s.render.filepath = os.path.join(d_, '%s_%02d.png' % (what, f)); bpy.ops.render.render(write_still=True); print(what, f, round(time.time() - t0, 1), 's', flush=True)


if __name__ == '__main__':
    L = []
    for q in (ARG[2].split(',') if len(ARG) > 2 else []): a, _, z = q.partition('-'); L += range(int(a), int(z or a) + 1)
    if ARG[0] == 'move': pack('village', drape())
    elif ARG[0] == 'try': try_(L, ARG[3])
    else: draw_village(L)
