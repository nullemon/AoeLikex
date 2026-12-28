"""The things of the street for the city gate (CITY.md, HOUSES.md Part D): goods, tools, carts, oxen, pigeons, boats, trees, tracks. No people, nothing sacred, no letters.

    import things6 as T
    mats = T.materials()                                   # once for each scene
    o = T.thing('stall_grain', 3).mesh('stall', mats)      # one mesh object; far=True: the light version
    T.KINDS                                                # every kind there is
    T.Flock(18, (30, 0), mats).to(k)                       # pigeons that fly up once
    T.tracks(x, y, seed)                                   # height and darkness of ruts and prints, for a ground of your own

Metres. What stands at a house has its back at y = 0 and looks to -y, its middle at x = 0, like the houses. Boats: z = 0 is the water. Carts and oxen look to +x.

    python things6.py show <out> all|kind,kind             pictures: W, SAMPLES, GPU=0, THREADS=8, FAR=1
    python things6.py square <picture.png>                 all things on one market place
    python things6.py count                                faces of every kind, near and far

What is known, and from where (looked up 28 December 2026):
- Wells of burnt clay rings stand beside black polished ware in a trench of the Archaeological Survey at Patna (asiexbrpatna.bih.nic.in, no year given); at Delhi ring wells and drains of baked brick lie in the level of the third century BCE (Penn Museum, "The buried past of Dehli").
- Northern Black Polished Ware is the fine ware of the Ganges plain of that age; here the bowls, dishes and small jars that shine like metal.
- Ox carts with their oxen are on the Jetavana medallion of Bharhut (Cunningham, The Stupa of Bharhut), some 150 to 200 years younger than our city; the dates are disputed.
- Marigolds (Tagetes) are American and came with the Portuguese, so there are none here: the garlands are jasmine, champak, ashoka, oleander and lotus, all long at home in India.
- For the same reason no chillies, tomatoes, maize, potatoes, pumpkins, papaya, cashew, pineapple, guava, groundnuts, sunflowers, tobacco.
Ours, not proved: the shapes of stalls, loom, stands, scales and lamps (simple forms that need no later invention); the patterns on the cloth; the number of spokes; both boats altogether, their peacock and lotus bows, the pavilion. No boat like these is claimed for the reliefs.
Left out on purpose: tulsi (sacred), pipal and banyan, standing temple lamps.
The bullock is that of the village film (opening_village.py, beasts.py) in the posture of rest of moves_beasts.py.
"""
import os, sys, math
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'blender')) if p not in sys.path]
ARGS = list(sys.argv)
if __name__ == '__main__': sys.argv = ['opening_film', 'draw', ARGS[2] if len(ARGS) > 2 else '.', 'things', '0']
import numpy as np
from opening_film import Mat, lin, look, scene, R
from opening_elephant import smin, cone, egg, speck, spline
import opening_army as OA, opening_cloth as OC
V3 = lambda x, y, z: np.array((x, y, z), float)
MATS = ('wood', 'clay', 'straw', 'black', 'brass', 'iron', 'cloth', 'grain', 'leaf', 'fruit', 'bark', 'rope', 'coat', 'feather', 'water', 'earth', 'stone', 'gold', 'petal', 'dark', 'smoke', 'seed')
WOOD = ('#6b4e34', '#7a5a3c', '#5a4230', '#84664a', '#8f7455')
DYES = ('#9c3324', '#c98a2e', '#2f4668', '#d9c9a4', '#7d2c3c', '#6f7a45', '#b9572b', '#e2d6ba')      # madder, turmeric, indigo, raw cotton, lac, indigo over turmeric, madder with turmeric, bleached cotton


# ------------------------------------------------------------------ small helpers
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def sm(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def at(x=0, y=0, z=0, turn=0, k=1., tip=0, roll=0):
    """Place: turned about z, then tipped (about y) and rolled (about x) before that; degrees."""
    a, b, c = R(turn), R(tip), R(roll); Z = np.array([(math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1.)]); Y = np.array([(math.cos(b), 0, math.sin(b)), (0, 1, 0), (-math.sin(b), 0, math.cos(b))]); X = np.array([(1., 0, 0), (0, math.cos(c), -math.sin(c)), (0, math.sin(c), math.cos(c))]); M = np.eye(4); M[:3, :3] = Z @ Y @ X * k; M[:3, 3] = x, y, z; return M
def frame(z, x=None):
    """Three axes, the last along z."""
    z = unit(z); h = V3(1, 0, 0) if x is None else np.asarray(x, float); h = h - z * (h @ z)
    if np.linalg.norm(h) < 1e-3: h = np.cross(z, (0, 1, 0))
    x = unit(h); return np.stack([x, np.cross(z, x), z], 1)
def quads(n, m, ring=False):
    i = np.arange(n * m).reshape(n, m); j = np.c_[i, i[:, :1]] if ring else i; return np.stack([j[:-1, :-1], j[1:, :-1], j[1:, 1:], j[:-1, 1:]], -1).reshape(-1, 4)


class Heap:
    """Everything one thing is made of, gathered into one mesh. Attributes: c colour, d second colour, g place in the stuff (z along the grain; for cloth metres and the distance to the hem), p pattern."""
    def __init__(s, seed=0, far=False): s.g, s.far, s.L = np.random.RandomState(seed), far, []
    def add(s, V, F, mat, col, d=None, g=None, p=0., smooth=True, vary=.08):
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F, int); F = F.reshape(-1, F.shape[-1]); f = lambda c: np.broadcast_to(np.asarray(lin(c) if isinstance(c, str) else c, float), (len(V), 3)); c = f(col) * (1 + s.g.uniform(-vary, vary))
        s.L.append([V, F, MATS.index(mat), c, c if d is None else f(d), (V + s.g.uniform(0, 30, 3)) if g is None else np.asarray(g, float), np.broadcast_to(np.asarray(p, float), len(V)), smooth])
    def join(s, o, M=None, tint=0.):
        k = 1 + s.g.uniform(-tint, tint) if tint else 1.
        for V, F, m, c, d, g, p, q in o.L: s.L.append([V if M is None else V @ M[:3, :3].T + M[:3, 3], F, m, c * k, d * k, g, p, q])
        return s
    def faces(s): return sum(len(q[1]) for q in s.L)
    def seg(s, n): return max(5, int(n * .4)) if s.far else n
    # ---- shapes
    def tube(s, P, r, mat='wood', col='#6b4e34', seg=10, cap=True, wob=0., d=None, p=0., smooth=True, cols=None):
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)).copy()
        if s.far and len(P) > 8 and cols is None: i = np.unique(np.linspace(0, len(P) - 1, max(4, len(P) // 4)).astype(int)); P, r = P[i], r[i]
        if cap: P = np.r_[P[:1] - (P[1] - P[0]) * 1e-4, P, P[-1:] + (P[-1] - P[-2]) * 1e-4]; r = np.r_[r[0] * .02, r, r[-1] * .02]; cols = None if cols is None else np.r_[cols[:1], cols, cols[-1:]]
        n = s.seg(seg); V, F = OA.tube(P, r, n); a = np.tile(np.arange(n) * 2 * math.pi / n, len(P)); L = np.repeat(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))], n); q = np.repeat(r, n)
        if wob: V = V + (speck(V + s.g.uniform(0, 9), 1 / max(6 * r.max(), .02))[:, None] - .5) * wob * unit(V - np.repeat(P, n, 0))
        s.add(V, F, mat, col if cols is None else np.repeat(cols, n, 0), d, np.stack([np.cos(a) * q, np.sin(a) * q, L], 1) + s.g.uniform(0, 30, 3), p, smooth)
    def beam(s, a, b, w, h, col=None, mat='wood', up=(0, 0, 1), bev=.10, wob=.004, taper=1.):
        """A hewn timber: edges a little broken, never quite straight."""
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); Q = frame(b - a, np.cross(up, b - a)); e = min(w, h) * bev; n = 2 if s.far else max(2, min(7, int(L / .45) + 2)); c = np.array([(w / 2 - e, -h / 2), (w / 2, -h / 2 + e), (w / 2, h / 2 - e), (w / 2 - e, h / 2), (-w / 2 + e, h / 2), (-w / 2, h / 2 - e), (-w / 2, -h / 2 + e), (-w / 2 + e, -h / 2)])
        if s.far: c = np.array([(w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)])
        t = np.linspace(0, 1, n); rings = [(0, 1 - 2 * e / max(w, h))] + [(q * (1 - 2 * e / L) + e / L, 1.) for q in t] + [(1, 1 - 2 * e / max(w, h))] if not s.far else [(0, 1.), (1, 1.)]; k = len(c); V = np.concatenate([np.c_[c * m * (1 + (taper - 1) * q), np.full(k, q * L)] for q, m in rings]); off = s.g.normal(size=(len(rings), 2)) * wob * (not s.far); off[:1] = off[1:2]; off[-1:] = off[-2:-1]; V[:, :2] += np.repeat(off, k, 0)
        F = quads(len(rings), k, True); m = (len(rings) - 1) * k; caps = [(0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)] if k == 8 else [(0, 1, 2, 3)]; F = np.r_[F, np.array(caps), np.array(caps)[:, ::-1] + m]
        s.add(a + V @ Q.T, F, mat, col or WOOD[s.g.randint(5)], g=V + s.g.uniform(0, 30, 3), smooth=False, vary=.14)
    def box(s, x0, x1, y0, y1, z0, z1, col=None, mat='wood', **k):
        """Grain along the longest side."""
        d = np.array([x1 - x0, y1 - y0, z1 - z0]); c = np.array([x0 + x1, y0 + y1, z0 + z1]) / 2; i = int(np.argmax(d)); u = np.eye(3)[i]; j = 2 if i != 2 else 1; o = 3 - i - j; s.beam(c - u * d[i] / 2, c + u * d[i] / 2, d[o], d[j], col, mat, up=np.eye(3)[j], **k)
    def lathe(s, prof, M=None, mat='clay', col='#9a5638', seg=36, wob=.006, bands=(), d=None, sub=4):
        """Turned on the wheel: prof is (radius, height); bands: (z0, z1, colour) painted on it."""
        P = np.asarray(prof, float); P = P[:np.argmax(P[:, 1]) + 1][::1] if s.far and len(P) > 8 else P; P = P if s.far or not sub else spline(np.c_[P, 0 * P[:, 0]], sub)[:, :2]; P = np.maximum(P, [1e-4, -9]); n = max(7, int(seg * .24)) if s.far else seg; a = np.arange(n) * 2 * math.pi / n; r = P[:, :1] * (1 + wob * np.cos(2 * a + s.g.uniform(0, 6)) + wob * .6 * np.cos(3 * a + 1)); V = np.stack([r * np.cos(a), r * np.sin(a), np.broadcast_to(P[:, 1:], r.shape)], -1).reshape(-1, 3); C = np.repeat(np.asarray(lin(col) if isinstance(col, str) else col)[None], len(V), 0)
        for z0, z1, q in bands: k = (sm(z0 - .003, z0 + .003, V[:, 2]) * sm(z1 + .003, z1 - .003, V[:, 2]) * (.7 + .3 * speck(V, 30.)))[:, None]; C = C * (1 - k) + lin(q) * k
        g = V + s.g.uniform(0, 30, 3); s.add(V if M is None else V @ M[:3, :3].T + M[:3, 3], quads(len(P), n, True), mat, C, d, g)
    def blob(s, M, r, mat, col, n=(12, 9), shape=None, d=None, cols=None):
        """An egg; shape(unit points) may change it."""
        a, b = (6, 5) if s.far else n; u = np.arange(a) * 2 * math.pi / a; w = np.linspace(0, math.pi, b); V = np.stack([np.outer(np.sin(w), np.cos(u)), np.outer(np.sin(w), np.sin(u)), np.outer(np.cos(w), np.ones(a))], -1).reshape(-1, 3); W = V if shape is None else shape(V); g = W * r + s.g.uniform(0, 30, 3); s.add((W * r) @ M[:3, :3].T + M[:3, 3], quads(b, a, True), mat, col if cols is None else cols(V), d, g)
    def cards(s, V, F1, mat, C, **k):
        """Many equal small shapes: V (n, m, 3), F1 the faces of one, C a colour for each or each point."""
        n, m = V.shape[:2]; F1 = np.asarray(F1); F = (F1[None] + np.arange(n)[:, None, None] * m).reshape(-1, F1.shape[1]); C = np.asarray(C); C = np.repeat(C, m, 0) if C.ndim == 2 else C.reshape(-1, 3); s.add(V.reshape(-1, 3), F, mat, C, vary=0., **k)
    def sheet(s, P, col, d=None, p=0., mat='cloth', size=None, both=0.):
        """Cloth: P (n, m, 3), its size in metres."""
        n, m = P.shape[:2]; w, l = size or (np.linalg.norm(np.diff(P[:, m // 2], axis=0), axis=1).sum(), np.linalg.norm(np.diff(P[n // 2], axis=0), axis=1).sum()); U, W_ = np.meshgrid(np.linspace(0, w, n), np.linspace(0, l, m), indexing='ij'); g = np.stack([U, W_, np.minimum(np.minimum(U, w - U), np.minimum(W_, l - W_))], -1).reshape(-1, 3); s.add(P, quads(n, m), mat, col, d, g, p)
    def mesh(s, name, mats):
        import bpy
        V = np.concatenate([q[0] for q in s.L]).astype(np.float32); me = bpy.data.meshes.new(name); off, loops, sizes, mi, sh = 0, [], [], [], []
        for q in s.L: f = q[1]; loops.append((f + off).ravel()); sizes.append(np.full(len(f), f.shape[1])); mi.append(np.full(len(f), q[2])); sh.append(np.full(len(f), q[7])); off += len(q[0])
        loops, sizes = np.concatenate(loops).astype(np.int32), np.concatenate(sizes).astype(np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops); me.polygons.add(len(sizes)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(sizes)[:-1]].astype(np.int32))
        used = np.unique(np.concatenate(mi)); [me.materials.append(mats[i]) for i in used]; me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.concatenate(sh)); me.polygons.foreach_set('material_index', np.searchsorted(used, np.concatenate(mi)).astype(np.int32))
        for n, i in (('c', 3), ('d', 4)): me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[np.concatenate([q[i] for q in s.L]), np.ones(len(V))].astype(np.float32).ravel())
        me.attributes.new('g', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate([q[5] for q in s.L]).astype(np.float32).ravel()); me.attributes.new('p', 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate([q[6] for q in s.L]).astype(np.float32)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


# ------------------------------------------------------------------ stuffs
def through(n, c, much):
    """Light that comes through a leaf or a cloth."""
    t = n.node('BsdfTranslucent', c); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = much; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0])


def materials():
    M = {}
    def start(name): n = Mat(name + '7'); M[name] = n.m; return n, n.col('c'), n.col('d'), n.attr('g')
    def dusty(n, base, much=.55, top=.35):
        """Street dust on whatever lies near the ground."""
        z = n.node('SeparateXYZ', n.node('TexCoord', out=3)).node.outputs[2]; return n.mix(n.f('MULTIPLY', n.map(z, 0., top, much, 0.), n.map(n.noise(n.node('TexCoord', out=3), 7., 4, .65), .35, .65, .2, 1.)), base, '#a58560')
    n, c, d, g = start('wood'); a, b, f = n.noise(n.v('MULTIPLY', g, (26., 26., 1.6)), 1., 5, .65, .4), n.noise(g, 2.4, 4, .6), n.noise(n.v('MULTIPLY', g, (130., 130., 4.)), 1., 3); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .50, 1.35), n.map(f, .3, .7, .82, 1.14))); base = n.mix(n.map(b, .48, .72, 0., .55), base, '#93826d'); cr = n.map(n.noise(n.v('MULTIPLY', g, (44., 44., .9)), 1., 2, .5), .30, .36, 1., 0.); base = n.mix(n.f('MULTIPLY', cr, .75), base, '#1d140c'); n.set(Base_Color=dusty(n, base), Roughness=n.map(a, .3, .7, .62, .86), Specular_IOR_Level=.3, Normal=n.bump(n.f('SUBTRACT', n.f('ADD', a, n.f('MULTIPLY', f, .35)), cr), .006))
    n, c, d, g = start('clay'); a, b = n.noise(g, 5., 5, .62), n.noise(g, 60., 4, .6); ring = n.noise(n.v('MULTIPLY', g, (2., 2., 90.)), 1., 3, .6); fire = n.map(n.noise(g, 1.9, 3, .55), .56, .74, 0., .7); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .72, 1.20), n.map(b, .3, .7, .88, 1.08))); base = n.mix(fire, base, '#4a3127'); n.set(Base_Color=dusty(n, base), Roughness=n.map(a, .3, .7, .62, .84), Specular_IOR_Level=.32, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', ring, .55), n.f('MULTIPLY', b, .45)), .0022))
    n, c, d, g = start('straw'); a = n.noise(n.v('MULTIPLY', g, (160., 160., 9.)), 1., 4, .6); b = n.noise(g, 6., 4, .6); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .60, 1.25), n.map(b, .3, .7, .70, 1.18))); n.set(Base_Color=dusty(n, base, .45, .2), Roughness=.62, Specular_IOR_Level=.4, Normal=n.bump(a, .0018))
    n, c, d, g = start('black'); a = n.noise(g, 9., 5, .6); b = n.noise(n.v('MULTIPLY', g, (3., 3., 120.)), 1., 3); n.set(Base_Color=n.mix(n.map(a, .3, .72), c, n.v('SCALE', c, 2.4)), Roughness=n.map(a, .3, .7, .10, .26), Specular_IOR_Level=.7, Coat_Weight=.6, Coat_Roughness=.08, Normal=n.bump(b, .0006))
    n, c, d, g = start('brass'); a, b = n.noise(g, 7., 5, .65), n.noise(g, 45., 4, .6); ham = n.node('TexVoronoi', Vector=g, Scale=48., feature='SMOOTH_F1'); base = n.v('SCALE', c, n.map(b, .3, .7, .8, 1.1)); base = n.mix(n.map(a, .50, .70, 0., .75), base, '#5d4526'); n.set(Base_Color=base, Metallic=n.map(a, .5, .75, 1., .75), Roughness=n.map(a, .35, .7, .18, .50), Normal=n.bump(n.f('ADD', n.f('MULTIPLY', ham, .8), n.f('MULTIPLY', b, .2)), .0016))
    n, c, d, g = start('iron'); a, b = n.noise(g, 11., 5, .65), n.noise(g, 70., 4, .6); n.set(Base_Color=n.mix(n.map(a, .50, .74, 0., .7), '#2b2826', '#4f3424'), Roughness=n.map(a, .35, .65, .34, .75), Metallic=n.map(a, .5, .75, .95, .4), Normal=n.bump(n.f('ADD', a, n.f('MULTIPLY', b, .4)), .004))
    n, c, d, g = start('cloth'); p = n.attr('p', False); q = n.node('SeparateXYZ', g).node.outputs; hand = n.f('ADD', q[0], n.f('MULTIPLY', n.f('SUBTRACT', n.noise(g, 3., 3), .5), .02)); fr = lambda x, w: n.f('ABSOLUTE', n.f('SUBTRACT', n.f('FRACT', n.f('DIVIDE', x, w)), .5)); one = lambda k: n.f('COMPARE', p, float(k), .2); s1 = fr(hand, .34); stripe = n.f('ADD', n.map(s1, .30, .306), n.f('MULTIPLY', n.map(s1, .20, .204), n.map(s1, .232, .228)))       # patterns: 1 stripes, 2 border and small sprigs, 3 checks, 4 border only
    hem = q[2]; border = n.f('MAXIMUM', n.f('MULTIPLY', n.map(hem, .030, .033), n.map(hem, .120, .117)), n.f('MULTIPLY', n.map(hem, .138, .140), n.map(hem, .150, .148))); row = n.f('FLOOR', n.f('DIVIDE', q[1], .085)); ux, uy = fr(n.f('ADD', q[0], n.f('MULTIPLY', row, .0425)), .085), fr(q[1], .085); rr = n.f('SQRT', n.f('ADD', n.f('POWER', n.f('SUBTRACT', .5, ux), 2.), n.f('POWER', n.f('SUBTRACT', .5, uy), 2.))); sprig = n.f('MULTIPLY', n.map(uy, .30, .31), n.f('MULTIPLY', n.map(ux, .20, .17), n.map(hem, .17, .175))); check = n.f('MAXIMUM', n.map(fr(q[0], .16), .40, .41), n.map(fr(q[1], .16), .40, .41))
    t = n.f('ADD', n.f('ADD', n.f('MULTIPLY', one(1), stripe), n.f('MULTIPLY', one(2), n.f('MAXIMUM', border, sprig))), n.f('ADD', n.f('MULTIPLY', one(3), check), n.f('MULTIPLY', one(4), border))); t = n.f('MULTIPLY', t, n.map(n.noise(g, 30., 4, .7), .30, .46, .35, 1.)); base = n.mix(t, c, d); wear = n.noise(g, 1.6, 5, .62); fine = n.noise(g, 24., 4, .6); weave = n.f('MULTIPLY', n.f('SINE', n.f('MULTIPLY', q[0], 2600.)), n.f('SINE', n.f('MULTIPLY', q[1], 2600.))); slub = n.noise(n.v('MULTIPLY', g, (260., 9., 0.)), 1., 3, .6); base = n.v('SCALE', base, n.f('MULTIPLY', n.map(wear, .3, .7, .78, 1.14), n.map(slub, .3, .7, .84, 1.12))); base = n.mix(n.map(wear, .55, .78, 0., .35), base, '#b79f7c'); n.set(Base_Color=base, Roughness=.9, Sheen_Weight=.15, Specular_IOR_Level=.2, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', fine, .8), n.f('ADD', n.f('MULTIPLY', slub, .25), n.f('MULTIPLY', weave, .08))), .0035)); through(n, n.v('SCALE', base, 1.15), .34)
    n, c, d, g = start('grain'); a, b = n.node('TexVoronoi', Vector=g, Scale=190.), n.noise(g, 9., 4); w = n.node('TexWhiteNoise', n.v('SCALE', g, 1.)); n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(a, 0., .7, 1.15, .45), n.map(b, .3, .7, .84, 1.1))), Roughness=.6, Specular_IOR_Level=.35, Normal=n.bump(n.f('SUBTRACT', 1., a), .004))
    n, c, d, g = start('leaf'); q = n.node('SeparateXYZ', g).node.outputs; a = n.noise(g, 9., 4, .6); base = n.v('SCALE', c, n.map(a, .3, .7, .78, 1.18)); n.set(Base_Color=base, Roughness=.42, Specular_IOR_Level=.45, Normal=n.bump(a, .003)); through(n, n.mix(1., base, '#f2f08a', 'MULTIPLY'), .38)
    n, c, d, g = start('fruit'); a, b = n.noise(g, 9., 4, .6), n.noise(g, 130., 3); base = n.mix(n.map(a, .38, .66, 0., .8), c, d); spot = n.map(n.node('TexVoronoi', Vector=g, Scale=95.), .10, .16, .35, 0.); base = n.mix(spot, base, '#5b4a22'); n.set(Base_Color=base, Roughness=n.map(a, .3, .7, .30, .46), Specular_IOR_Level=.4, Subsurface_Weight=.12, Subsurface_Radius=(.012, .006, .003), Normal=n.bump(b, .0006))
    n, c, d, g = start('bark'); w = n.v('ADD', g, n.v('SCALE', n.noise(g, 3., 3, out=1), .12)); k = n.cracks(n.v('MULTIPLY', w, (11., 11., 3.2)), 1.); a, b = n.noise(g, 3., 5, .62), n.noise(g, 40., 4); gap = n.map(k, 0., .22, 1., 0., 'SMOOTHSTEP'); base = n.mix(n.f('MULTIPLY', gap, .7), n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .66, 1.25), n.map(b, .3, .7, .82, 1.12))), '#1f1812'); base = n.mix(n.map(n.noise(g, 1.7, 4, .6), .56, .72, 0., .45), base, '#8b8a70'); n.set(Base_Color=base, Roughness=.93, Specular_IOR_Level=.2, Normal=n.bump(n.f('SUBTRACT', n.f('MULTIPLY', b, .35), gap), .022))
    n, c, d, g = start('rope'); q = n.node('SeparateXYZ', g).node.outputs; ang = n.f('ARCTAN2', q[1], q[0]); tw = n.f('ABSOLUTE', n.f('SINE', n.f('ADD', n.f('MULTIPLY', q[2], 130.), n.f('MULTIPLY', ang, 1.5)))); b = n.noise(g, 160., 3); n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(tw, 0., .6, .42, 1.1), n.map(b, .3, .7, .8, 1.15))), Roughness=.92, Specular_IOR_Level=.2, Normal=n.bump(tw, .003))
    n, c, d, g = start('feather'); a = n.noise(g, 70., 3, .6); n.set(Base_Color=n.v('SCALE', c, n.map(a, .3, .7, .84, 1.12)), Roughness=.55, Sheen_Weight=.25, Specular_IOR_Level=.35); through(n, c, .12)
    n, c, d, g = start('water'); q = n.node('NewGeometry', out=0); n.set(Base_Color='#241d14', Roughness=.03, Specular_IOR_Level=.6, Coat_Weight=.5, Normal=n.bump(n.noise(q, 6., 3), .0012))
    n, c, d, g = start('earth'); q = n.node('NewGeometry', out=0); a, b, e = n.noise(q, .5, 5, .6), n.noise(q, 7., 5, .65), n.noise(q, 60., 4, .65); base = n.mix(n.map(a, .3, .7), '#8f6d48', '#b18d62'); k = n.attr('p', False); base = n.v('SCALE', base, n.f('MULTIPLY', n.map(b, .3, .7, .84, 1.1), n.map(e, .3, .7, .86, 1.12))); base = n.mix(n.map(k, 0., 1., 0., .72), base, '#4a3320'); n.set(Base_Color=base, Roughness=n.map(k, .55, 1., .95, .45), Specular_IOR_Level=.25, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', b, .6), n.f('MULTIPLY', e, .4)), .012)); al = n.node('SeparateColor', d).node.outputs[0]; n.set(Alpha=al)
    n, c, d, g = start('stone'); a, b = n.noise(g, 4., 6, .65), n.noise(g, 55., 4, .65); n.set(Base_Color=dusty(n, n.v('SCALE', c, n.f('MULTIPLY', n.map(a, .3, .7, .70, 1.2), n.map(b, .3, .7, .82, 1.12)))), Roughness=.88, Specular_IOR_Level=.25, Normal=n.bump(n.f('ADD', a, n.f('MULTIPLY', b, .3)), .007))
    n, c, d, g = start('gold'); a, b = n.noise(g, 6., 5, .65), n.noise(g, 40., 4); worn = n.map(a, .58, .72, 0., .8); n.set(Base_Color=n.mix(worn, n.v('SCALE', c, n.map(b, .3, .7, .85, 1.1)), '#5a3a20'), Metallic=n.f('SUBTRACT', 1., worn), Roughness=n.map(a, .3, .7, .22, .50), Normal=n.bump(b, .0015))
    n, c, d, g = start('petal'); a = n.noise(g, 50., 3); n.set(Base_Color=n.v('SCALE', c, n.map(a, .3, .7, .88, 1.1)), Roughness=.6, Subsurface_Weight=.1, Subsurface_Radius=(.01, .006, .004)); through(n, c, .35)
    n, c, d, g = start('dark'); n.set(Base_Color=c, Roughness=.95, Normal=n.bump(n.noise(g, 40., 5, .7), .006))
    n, c, d, g = start('smoke'); fc = n.node('LayerWeight', .35, out=1); z = n.attr('p', False); n.set(Base_Color='#d8cfc4', Roughness=1., Specular_IOR_Level=0., Alpha=n.f('MULTIPLY', n.f('MULTIPLY', n.map(fc, .1, .8, 1., 0.), z), n.map(n.noise(g, 14., 3), .35, .65, .03, .20)))
    n, c, d, g = start('seed'); n.set(Base_Color=c, Roughness=.55, Specular_IOR_Level=.35)
    M['coat'] = None; return Stuffs(M)


class Stuffs(list):
    """The list of materials; the bullock's coat is only made when a bullock comes."""
    def __init__(s, M): super().__init__(M[k] for k in MATS)
    def __getitem__(s, i):
        q = list.__getitem__(s, i)
        if q is None: list.__setitem__(s, i, coat()); q = list.__getitem__(s, i)
        return q


# ------------------------------------------------------------------ poles, ropes, cloth
def bamboo(h, a, b, r=.032, col='#a88f58'):
    """A cane: a knot every two spans, a little bent."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); n = max(5, int(L / .07)); t = np.linspace(0, 1, n); Q = frame(b - a); k = h.g.normal(size=2) * .012 * L; P = a + (b - a) * t[:, None] + np.outer(np.sin(math.pi * t), Q[:, 0] * k[0] + Q[:, 1] * k[1]); u = (t * L / .29 + h.g.rand()) % 1; rr = r * (1 - .22 * t) * (1 + .13 * np.exp(-(np.minimum(u, 1 - u) / .10) ** 2)); C = np.repeat(lin(col)[None], n, 0) * (.75 + .35 * np.minimum(u, 1 - u)[:, None] * 2); h.tube(P, rr, 'straw', seg=9, cols=C)
def lash(h, p, axis, r=.045, col='#9c8456', turns=5, thick=.007):
    """Rope wound round a joint."""
    if h.far: return
    Q = frame(axis); a = np.linspace(0, turns * 2 * math.pi, turns * 12); w = np.linspace(-1, 1, len(a)) * turns * thick * 1.0; h.tube(np.asarray(p, float) + np.outer(np.cos(a) * r, Q[:, 0]) + np.outer(np.sin(a) * r, Q[:, 1]) + np.outer(w, Q[:, 2]), thick, 'rope', col, 6)
def cord(h, a, b, sag=.05, r=.006, col='#a08a60', n=14):
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n); P = a + (b - a) * t[:, None]; P[:, 2] -= 4 * t * (1 - t) * sag; h.tube(P, r, 'rope', col, 6)
KEPT = {}
def hung(key, P, pins, kg=.35, wind=None, secs=1.6, fine=2, bend=.10):
    """Cloth that has come to rest: P (n, m, 3) as it is cut, pins: numbers of the points that are tied."""
    if key in KEPT: return KEPT[key]
    n, m = P.shape[:2]; c = OC.Cloth(P.reshape(-1, 3), kg * np.prod([np.linalg.norm(P[-1, 0] - P[0, 0]), np.linalg.norm(P[0, -1] - P[0, 0])]) / (n * m)); c.sheet(n, m, bend=bend); c.drag = 1.6; pins = np.asarray(pins); goal = c.P.copy(); c.pin(pins[:, 0].astype(int)); goal[pins[:, 0].astype(int)] = pins[:, 1:]; c.goal = c.P.copy(); w = wind and OC.Wind(wind, .3, 3)
    for k in range(int(secs * 24)): c.step(1 / 24, 10, w, P.reshape(-1, 3) + (goal - P.reshape(-1, 3)) * min(1, (k + 1) / 6))
    from scipy.ndimage import zoom
    Q = c.P.reshape(n, m, 3); Q = np.stack([zoom(Q[..., i], ((n * fine - fine + 1) / n, (m * fine - fine + 1) / m), order=3, mode='nearest', grid_mode=False) for i in range(3)], -1) if fine > 1 else Q; KEPT[key] = Q; return Q
def peg(h, a, b):
    """A rope from a pole to a peg in the ground."""
    b = np.asarray(b, float); cord(h, a, b + [0, 0, .10], .05, .0085, '#a08a60', 10); d = unit(b - np.asarray(a, float)); d[2] = 0; h.tube([b + d * .05 - [0, 0, .12], b - d * .03 + [0, 0, .17]], [.013, .021], 'wood', WOOD[2], 7); lash(h, b + [0, 0, .10], (0, 0, 1), .026, '#a08a60', 3)
def awning(h, w=3.2, deep=2.2, high=2.5, col=None, d=None, p=None, form=None):
    """A roof on poles, tied and pegged. form 0: a cloth that leans to the street; 1: a cloth over a ridge pole; 2: mats of palm leaf, one lapped over the other; 3: a cloth that hangs deep between four poles of unequal height."""
    g = h.g; form = g.choice(4, p=(.40, .22, .18, .20)) if form is None else form; high = high * g.uniform(.95, 1.08); hb, hf = high + g.uniform(.28, .50), high - g.uniform(.05, .20)
    if form == 1: hb = hf = high
    X = (-w / 2, w / 2); un = g.normal(size=4) * (.13 if form == 3 else .02); tops = []
    for i, ((x, y), z) in enumerate(zip([(x, y) for y in (-.08, -deep) for x in X], (hb, hb, hf, hf))):
        x += g.normal() * .04; y += g.normal() * .03; r = g.uniform(.046, .060); t = V3(x + g.normal() * .05, y + g.normal() * .04, z + un[i])
        if g.rand() < .55: h.tube(spline([(x, y, -.15), (x + g.normal() * .04, y + g.normal() * .04, z * .5), t, t + [0, 0, .20]], 5), np.linspace(r * 1.15, r * .8, 16), 'wood', ('#7a6548', '#6b563f', '#8a7658')[g.randint(3)], 10, wob=.02)
        else: bamboo(h, (x, y, -.15), t + [0, 0, .20], r * .95)
        tops.append(t); h.far or h.blob(at(x, y, -.035, g.uniform(0, 360)), (.19 * g.uniform(.8, 1.2), .16, .085), 'earth', '#8f6d48', (12, 8), lambda V: V * (1 + .3 * (speck(V + g.uniform(0, 9), 1.8) - .5))[:, None], d='#ffffff')
    for i, j in ((0, 1), (2, 3), (0, 2), (1, 3)):
        if form == 3 and i + j != 1: continue
        a, b = tops[i], tops[j]; e = unit(b - a) * g.uniform(.12, .30); bamboo(h, a - e - [0, .05, .02], b + e - [0, .05, .02], g.uniform(.026, .034)); [lash(h, q - [0, .02, .02], (0, 0, 1.), .058, turns=g.randint(5, 8), thick=.0085) for q in (a, b)]
    for i in (2, 3): e = V3((1 if i == 3 else -1) * g.uniform(.25, .6), -g.uniform(.45, .8), 0); form != 2 and peg(h, tops[i] + [0, 0, .03], (tops[i] + e) * [1, 1, 0])
    if form == 1: ra, rb = [V3(x * 1.02, -deep / 2, high + .62 + g.normal() * .03) for x in X]; [h.tube([(q[0], q[1], -.15), q + [0, 0, .12]], [.058, .046], 'wood', '#75614a', 10, wob=.02) for q in (ra, rb)]; bamboo(h, ra + [-.25, 0, .02], rb + [.25, 0, .02], .034)
    A, B, C, D = tops          # back left, back right, front left, front right
    if form == 2:
        n = 3 + g.randint(2)
        for k in range(n):
            for m in range(2):
                f0, f1 = k / n - .03, (k + 1) / n + .06; u0, u1 = m / 2 - .03 * m, (m + 1) / 2 + .02; N = 3 if h.far else 26; U, S = np.meshgrid(np.linspace(u0 * 1.12 - .06, u1 * 1.12 - .06, N), np.linspace(f0, f1 + (.10 if k == n - 1 else 0), N), indexing='ij'); P = (A * (1 - S)[..., None] + C * S[..., None]) * (1 - U)[..., None] + (B * (1 - S)[..., None] + D * S[..., None]) * U[..., None]; P[..., 2] += .055 + .016 * (n - k) + .012 * m - .05 * np.sin(math.pi * np.clip(S, 0, 1)) + .025 * (speck(P, 2.2) - .5) + .01 * (speck(P, 14.) - .5); c = lin(('#9c8350', '#8a7446', '#a99160', '#7d6c48')[g.randint(4)]); G = np.stack([S * 1.4, U * .02, U * 3.2], -1).reshape(-1, 3) + g.uniform(0, 9, 3); h.add(P, quads(N, N), 'straw', c, g=G)
                if not h.far:
                    for i in range(34): u = g.uniform(u0, u1); q = P[int(np.clip((u - u0) / (u1 - u0) * (N - 1), 0, N - 1)), -1]; h.tube([q + [0, .04, .005], q + [g.normal() * .02, -g.uniform(.04, .16), -g.uniform(.03, .10)]], [.006, .0015], 'straw', c, 4, False)
        return h
    k = g.randint(len(DYES)); col = col or DYES[k]; d = d or DYES[(k + g.randint(1, 7)) % len(DYES)]; p = g.randint(5) if p is None else p; n, m = (13, 13) if h.far else (33, 33); drop = g.uniform(.12, .34) if form != 3 else 0.; U, S = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'); L = float(np.linalg.norm((C - A)[1:])) * (1.12 if form == 1 else 1.) + drop; j = int(round((1 - drop / L) * (m - 1))); f = np.clip(S * (m - 1) / j, 0, 1); fall = np.maximum(S * L - (L - drop), 0); u = U * 1.06 - .03; P = (A * (1 - f)[..., None] + C * f[..., None]) * (1 - u)[..., None] + (B * (1 - f)[..., None] + D * f[..., None]) * u[..., None]; P[..., 2] += .05 - fall + (.62 * (1 - np.abs(2 * f - 1)) if form == 1 else 0); P[..., 1] -= np.minimum(fall * 2, .07); P[..., 2] += .012 * g.normal(size=U.shape); pins = []
    def tie(a, b, k=.965): q = P[a, b].copy(); c = P[n // 2, b]; q = c + (q - c) * k; pins.append((a * m + b, *q))
    bays = 2 if h.far else g.randint(4, 6)
    if form == 3: [tie(a, b, .95) for a in (0, n - 1) for b in (0, j)]; [tie(a, 0, .95) for a in np.linspace(0, n - 1, 5).astype(int)[1:-1]]
    else: [tie(a, b) for a in np.linspace(0, n - 1, bays + 1).astype(int) for b in (0, j)]; [tie(a, j // 2) for a in ((0, n - 1) if form == 0 else np.linspace(0, n - 1, 9).astype(int))]
    Q = hung(('awning', form, round(w, 3), round(high, 4), h.far), P, sorted(set(pins)), .34, (.4, .7, .1), 1.3, 1 if h.far else 3, .03); h.sheet(Q, col, d, p, size=(w * 1.06, L)); f_ = 3 if not h.far else 1
    for q in pins:
        if h.far: break
        a, b = divmod(int(q[0]), m); V = Q[a * f_, b * f_]; b in (0, j) and lash(h, V - [0, 0, .012], (1, 0, 0), .030, '#cbb88f', 2, .005)
    return h


# ------------------------------------------------------------------ baskets, heaps, fruit
def basket(h, M, r=.30, deep=.16, col='#b0905a', flare=.78):
    """Woven of split cane: upright stakes, the strands go over and under them, a wound rim."""
    if h.far: h.lathe([(r * flare * .98, 0), (r, deep), (r * .96, deep), (r * flare * .9, .02), (.001, .02)], M, 'straw', col, 20, sub=0); return
    g = h.g; b = Heap(g.randint(1 << 30)); ns = int(2 * math.pi * r / .052) // 2 * 2 + 1; rows = max(4, int(deep / .017)); rad = lambda z: r * (flare + (1 - flare) * np.sin(np.clip(z / deep, 0, 1) * math.pi / 2)); a = np.arange(ns * 6 + 1) * 2 * math.pi / (ns * 6)
    for k in range(rows): z = (k + .5) * deep / rows; q = rad(z) + .0045 * np.cos(ns * a / 1. + (k % 2) * math.pi); b.tube(np.stack([q * np.cos(a), q * np.sin(a), z + .002 * np.sin(3 * a + k)], 1), .0095 + g.uniform(-.001, .001), 'straw', lin(col) * g.uniform(.75, 1.15), 6, False)
    for k in range(ns): t = 2 * math.pi * k / ns; z = np.linspace(.0, deep, 5); b.tube(np.stack([rad(z) * math.cos(t), rad(z) * math.sin(t), z], 1), .0065, 'straw', lin(col) * .8, 5, False)
    for q, t in ((0, 1), (1, -1)): u = np.linspace(0, 2 * math.pi, 160); e = .011; b.tube(np.stack([(r + e * np.cos(t * 26 * u + q)) * np.cos(u), (r + e * np.cos(t * 26 * u + q)) * np.sin(u), deep + .004 + e * np.sin(t * 26 * u + q)], 1), .0075, 'straw', lin(col) * 1.1, 6, False)
    b.lathe([(rad(0.) * 1.0, .004), (.001, .008)], None, 'straw', lin(col) * .7, 24, sub=0); h.join(b, M)
GRAINS = dict(rice=('#ddd0ae', .0048, 3.4), paddy=('#bf9a50', .0050, 3.2), barley=('#b98d4c', .0055, 2.6), wheat=('#b27a3c', .0050, 2.1), mung=('#5d6b2e', .0042, 1.25), urad=('#241f1c', .0042, 1.3), masur=('#7c4a30', .0046, 1.05), sesame=('#e0d2ac', .0034, 1.8), mustard=('#5a3018', .0032, 1.), pepper=('#2a201a', .0046, 1.05), turmeric=('#cf8d1c', 0, 0), madder=('#8e2f1e', 0, 0), sandal=('#c49a6a', 0, 0), salt=('#d9d3c8', 0, 0))
def heap(h, M, r, high, kind, peak=.55, spill=0):
    """Poured out: a soft cone at the slope at which grain comes to rest, single grains on it and round it."""
    g = h.g; col, s_, long = GRAINS[kind]; b = Heap(g.randint(1 << 30), h.far); na, nr = (14, 6) if h.far else (64, 26); a = np.arange(na) * 2 * math.pi / na; t = np.linspace(0, 1, nr); ph = g.uniform(0, 9)
    def z(q, x, y): return high * (np.sqrt((1 - np.clip(q, 0, 1)) ** 2 + (.5 - peak * .5) ** 2) - (.5 - peak * .5)) / (math.sqrt(1 + (.5 - peak * .5) ** 2) - (.5 - peak * .5)) + (speck(np.stack([x + ph, y, 0 * x], -1), 4.5 / r) - .5) * high * .11 * np.sin(math.pi * np.clip(q, 0, 1) ** .7)
    T, A = np.meshgrid(t, a, indexing='ij'); rr = T * r * (1 + .03 * np.cos(3 * A + ph)); X, Y = rr * np.cos(A), rr * np.sin(A); V = np.stack([X, Y, z(T, X, Y)], -1).reshape(-1, 3); b.add(V, quads(nr, na, True), 'grain', col, vary=.05)
    if s_ and not h.far:
        n = int(min(9000, 7000 * (r / .3) ** 2)); q = np.sqrt(g.rand(n)) * (1 + (.25 * (g.rand(n) < .06 * spill))); w = g.uniform(0, 6.283, n); x, y = q * r * np.cos(w), q * r * np.sin(w); e = .01 * r; c = np.stack([x, y, z(q, x, y) + s_ * .45], -1); nx = -(z(np.hypot(x + e, y) / r, x + e, y) - z(np.hypot(x - e, y) / r, x - e, y)) / (2 * e); ny = -(z(np.hypot(x, y + e) / r, x, y + e) - z(np.hypot(x, y - e) / r, x, y - e)) / (2 * e); N = unit(np.stack([nx, ny, 1 + 0 * nx], -1)); d = g.normal(size=(n, 3)); d = unit(d - N * (d * N).sum(1)[:, None] * .75); f = unit(np.cross(d, N)); u = np.cross(f, d); k = s_ * g.uniform(.8, 1.2, (n, 1)); P = np.stack([c - d * k * long, c + f * k, c + d * k * long, c - f * k, c + u * k, c - u * k], 1); C = lin(col) * g.uniform(.72, 1.22, (n, 1)); b.cards(P, [(0, 1, 2, 4), (0, 4, 2, 3), (0, 3, 2, 5), (0, 5, 2, 1)], 'seed', C)
    h.join(b, M); return z
def rest_on(g, r, n, size, floor, tries=26, top=None):
    """Round things dropped one after another: each rolls to the lowest free place it can find."""
    P = np.zeros((0, 3)); S = size * g.uniform(.86, 1.12, n); m = 0
    for i_ in range(n):
        i = len(P)
        q = np.sqrt(g.rand(tries)) * (r - S[i] * .8); w = g.uniform(0, 6.283, tries); x, y = q * np.cos(w), q * np.sin(w); z = floor(x, y) + S[i]
        if len(P): d2 = (x[:, None] - P[None, :, 0]) ** 2 + (y[:, None] - P[None, :, 1]) ** 2; R2 = (S[i] + S[:len(P)]) ** 2 * .93; z = np.maximum(z, np.where(d2 < R2, P[:, 2] + np.sqrt(np.maximum(R2 - d2, 0)), -9).max(1))
        j = np.argmin(z + .55 * q)
        if top is not None and z[j] > top(q[j]): continue
        P = np.r_[P, [(x[j], y[j], z[j])]]
    return P, S[:len(P)]
FRUIT = dict(mango=('#b8862a', '#6f8430', .046, 1.36), greenmango=('#5f7a34', '#7f8a3c', .044, 1.30), citron=('#c4a024', '#6f8a30', .044, 1.30), lime=('#8f9c3c', '#c0ae3e', .026, 1.08), bel=('#6f7544', '#8f7c40', .058, 1.0), pomegranate=('#6e1a1c', '#a5562c', .046, .94), jujube=('#a85a2a', '#8f9a44', .016, 1.15), amla=('#a9b060', '#c4bd72', .019, .95), fig=('#6b3a3c', '#7a6a3c', .023, 1.05), brinjal=('#2f1b30', '#46263f', .040, 1.55), areca=('#a34a14', '#6f6a28', .021, 1.30), onion=('#5f2036', '#8a4a50', .028, .90), gourd=('#93a55c', '#7d9450', .070, 2.3), cucumber=('#5d7a3a', '#9aa85c', .026, 3.4))
def fruit(h, M, kind, size=1.):
    c, d, r, long = FRUIT[kind]; g = h.g
    def form(V):
        x, y, z = V.T; w = 1 + 0 * z
        if kind in ('mango', 'greenmango'): x = x + .24 * (1 - z * z) + .16 * np.exp(-((z + .85) / .22) ** 2); y = y * .80; w = 1 + .10 * z
        elif kind == 'gourd': w = 1 - .42 * sm(-.2, .75, z) + .0 * z
        elif kind == 'brinjal': w = 1 - .28 * sm(-.3, 1, z)
        elif kind == 'pomegranate': w = 1 + .05 * np.cos(5 * np.arctan2(y, x))
        elif kind == 'cucumber': x = x + .9 * z * z
        elif kind == 'citron': w = 1 + .05 * np.cos(9 * np.arctan2(y, x)) + .0 * z; z = z + .16 * np.exp(-((z - 1) / .10) ** 2)
        return np.stack([x * w, y * w, z * long], -1)
    h.blob(M, r * size, 'fruit', lin(c) * g.uniform(.85, 1.15), (14, 10) if r > .03 else (9, 7), form, lin(d) * g.uniform(.85, 1.1))
    if h.far or r < .025: return
    if kind == 'pomegranate':
        A = np.arange(6) * 1.0472; p = lambda q, z: M[:3, :3] @ V3(q[0], q[1], z) * r * 1. + M[:3, 3]; h.tube([p((0, 0), .80), p((0, 0), 1.12)], [.40 * r * size, .30 * r * size], 'fruit', '#7a2a1c', 9, False); [h.add(np.array([p((.30 * math.cos(a - .42), .30 * math.sin(a - .42)), 1.10), p((.30 * math.cos(a + .42), .30 * math.sin(a + .42)), 1.10), p((.52 * math.cos(a + .1), .52 * math.sin(a + .1)), 1.52), p((.52 * math.cos(a - .1), .52 * math.sin(a - .1)), 1.52)]), [(0, 1, 2, 3)], 'fruit', '#8f4a28') for a in A]
    elif kind in ('brinjal',): h.blob(M @ at(0, 0, r * long * .93), (r * .62, r * .62, r * .22), 'leaf', '#4a5a2c', (10, 6)); h.tube([M[:3, 3] + M[:3, :3] @ V3(0, 0, r * long), M[:3, 3] + M[:3, :3] @ V3(.01, 0, r * long + .035)], .006, 'leaf', '#4a5a2c', 6)
    else: h.tube([M[:3, 3] + M[:3, :3] @ V3(0, 0, r * long * .97), M[:3, 3] + M[:3, :3] @ V3(.006, .002, r * long + .018)], [.0045, .003], 'bark', '#5a4a30', 5)
def filled(h, M, kind, r=.30, deep=.16, n=None, high=.10):
    """A basket of fruit, heaped."""
    basket(h, M, r, deep); size = FRUIT[kind][2] * FRUIT[kind][3] ** .33; g = h.g; n = n or int(min(260, 1.25 * (r / size) ** 2 * (1.5 + high / size * .5))); n = n // 5 if h.far else n; b = Heap(g.randint(1 << 30), h.far); size = size * (1.9 if h.far else 1.); P, S = rest_on(g, r * .97, n, size, lambda x, y: deep * .55 + high * (1 - np.hypot(x, y) / r), 26, lambda q: deep + size + high * 1.15 * (1 - (q / r) ** 1.6))
    for p, s_ in zip(P, S): fruit(b, at(*p, g.uniform(0, 360), s_ / size * (1.9 if h.far else 1.), g.uniform(0, 360) if FRUIT[kind][3] < 1.2 else g.uniform(60, 120), g.uniform(-25, 25)), kind)
    b.lathe([(r * .93, deep * .72), (r * .5, deep * .6 + high * .4), (.001, deep * .5 + high)], None, 'dark', lin(FRUIT[kind][0]) * (.55 if h.far else .16), 18, sub=0); h.join(b, M)
def blades(root, d, up, long, wide, sag=.35, fold=.30, n=5, shape=.8):
    """Many leaves at once: root, d, up (k, 3), long and wide (k,): a midrib that sags, two halves folded up. Returns points and the faces of one."""
    root, d, up = np.asarray(root, float), unit(d), np.asarray(up, float); side = unit(np.cross(d, up)); up = np.cross(side, d); t = np.linspace(0, 1, n); long, wide = np.broadcast_to(long, len(root)), np.broadcast_to(wide, len(root)); L = []
    for u in t:
        w = wide * .5 * (np.sin(math.pi * np.clip(u, .0, 1) ** shape) * .97 + .03 * (u < 1)); m = root + d * (long * u)[:, None] - V3(0, 0, 1) * (sag * long * u * u)[:, None]; L += [m - side * w[:, None] + up * (w * fold)[:, None], m, m + side * w[:, None] + up * (w * fold)[:, None]]
    return np.stack(L, 1), np.array([(j * 3 + e, j * 3 + e + 1, j * 3 + e + 4, j * 3 + e + 3) for j in range(n - 1) for e in (0, 1)])
def bunch(h, M, hands=5, green=.3):
    """Bananas: hands of curved fruits round a thick stalk."""
    g = h.g; b = Heap(g.randint(1 << 30), h.far); L = .115 * hands + .12; b.tube([(0, 0, 0), (.01, 0, L * .5), (0, .01, L)], [.018, .021, .016], 'leaf', '#6f7a3c', 8)
    for k in range(hands):
        z = .08 + k * .105; m = 11 - k; ripe = lin('#d0a02c') * (1 - green) + lin('#7f9440') * green
        for i in range(m):
            for row in (0, 1):
                if h.far and (row or i % 2): continue
                a = (i + .5 * row) / m * 2 * math.pi * .86 + k * 1.1; q = np.linspace(0, 1, 7); ln = g.uniform(.13, .16) * (1 - .06 * k); o = .022 + .055 * np.sin(q * 1.9) ** .8 + .016 * row; b.tube(np.stack([o * np.cos(a) * 1.25, o * np.sin(a) * 1.25, z + .020 * row + ln * q * .95], 1), np.array([.006, .013, .017, .0175, .016, .010, .004]) * 1.05, 'fruit', ripe * g.uniform(.8, 1.15), 6, d='#6b7f34')
    h.join(b, M)


def pack(h, x0, x1, y0, y1, lo, hi, gap=.96, n=None):
    """Places for round things of all sizes, close together as in a real market: x, y, radius."""
    g = h.g; L = []
    for r in np.linspace(hi, lo, 5):
        for _ in range(90):
            q = r * g.uniform(.92, 1.06); x, y = g.uniform(x0 + q * .8, max(x1 - q * .8, x0 + q * .81)), g.uniform(y0 + q * .8, max(y1 - q * .8, y0 + q * .81))
            if all(math.hypot(x - a, y - b) > (q + c) * gap for a, b, c in L): L.append((x, y, q))
    return L[:n]


# ------------------------------------------------------------------ pots
RED, DARKRED = '#93482c', '#5f2a1a'
SHAPES = dict(
    jar=[(.001, .0), (.10, .004), (.17, .05), (.215, .14), (.205, .225), (.150, .285), (.088, .318), (.078, .340), (.108, .372), (.118, .378), (.112, .384), (.076, .350), (.070, .32), (.12, .27)],
    store=[(.001, 0), (.12, .0), (.17, .05), (.27, .24), (.325, .46), (.30, .64), (.215, .76), (.175, .80), (.215, .845), (.228, .855), (.218, .865), (.165, .81), (.16, .77), (.25, .62)],
    cook=[(.001, 0), (.08, .008), (.145, .055), (.158, .10), (.128, .145), (.105, .160), (.138, .190), (.142, .196), (.134, .198), (.096, .164), (.12, .12)],
    bowl=[(.001, .012), (.035, .010), (.040, .0), (.046, .0), (.050, .014), (.090, .036), (.108, .072), (.110, .076), (.105, .074), (.084, .042), (.03, .022), (.001, .020)],
    dish=[(.001, .010), (.10, .006), (.138, .020), (.152, .046), (.155, .049), (.149, .047), (.133, .026), (.09, .014), (.001, .015)],
    lota=[(.001, 0), (.040, .002), (.046, .008), (.074, .040), (.082, .075), (.066, .112), (.044, .130), (.043, .142), (.066, .158), (.068, .161), (.062, .162), (.038, .142), (.04, .128), (.06, .10)],
    vase=[(.001, 0), (.055, .0), (.050, .018), (.075, .05), (.105, .115), (.098, .180), (.055, .240), (.036, .275), (.034, .330), (.058, .365), (.061, .369), (.055, .371), (.029, .335), (.03, .28)],
    lid=[(.118, 0), (.120, .006), (.085, .040), (.030, .056), (.018, .062), (.024, .080), (.016, .092), (.001, .095)],
    lamp=[(.001, .0), (.022, .001), (.040, .012), (.052, .028), (.054, .031), (.049, .030), (.036, .017), (.001, .010)])
def pot(h, M, kind='jar', size=1., mat='clay', col=None, bands=None, water=None):
    g = h.g; p = np.array(SHAPES[kind]) * size; top = p[:, 1].max(); mid = p[np.argmax(p[:, 0]), 1]; col = col or dict(clay=(RED, '#a35a34', '#7c3f28', '#9a6040')[g.randint(4)], black='#0d0c0e', brass='#b8863c')[mat]
    if bands is None: bands = [(mid + .1 * (top - mid), mid + .1 * (top - mid) + .014 * size, DARKRED), (mid + .3 * (top - mid), mid + .3 * (top - mid) + .006 * size, '#e0c8a0')] if mat == 'clay' and g.rand() < .55 else ()
    h.lathe(p, M, mat, col, 40 if size > .5 else 24, .004 if mat != 'clay' else .010, bands)
    if water is not None: e = np.argmax(p[:, 1]) + 1; r = np.interp(water * top, p[:e, 1], p[:e, 0]); h.lathe([(r - .008, water * top), (.001, water * top)], M, 'water', '#241d14', 24, 0, sub=0)
def stacked(h, M, kind, n, size=1., mat='black', lean=1.):
    g = h.g; step = dict(bowl=.026, dish=.017, cook=.16)[kind] * size
    for i in range(n): pot(h, M @ at(g.normal() * .003 * lean, g.normal() * .003 * lean, i * step, g.uniform(0, 360), tip=g.normal() * 1.2 * lean), kind, size, mat, bands=())


# ------------------------------------------------------------------ cloth as goods
def folded(h, M, w=.42, l=.32, n=4, thick=.014, col='#9c3324', d='#c98a2e', p=0.):
    """A length of cloth laid in folds: seen from the front one round fold above the other."""
    g = h.g; P = []; z = 0; hw = l / 2
    for k in range(n):
        s_ = 1 if k % 2 == 0 else -1; e = hw * g.uniform(.95, 1.03); P += [(-s_ * hw * .96, z), (0, z + g.uniform(-.001, .002)), (s_ * e, z)]
        if k < n - 1: a = np.linspace(-math.pi / 2, math.pi / 2, 4 if h.far else 6)[1:-1]; P += [(s_ * (e + thick * .5 * math.cos(q)), z + thick * .5 + thick * .5 * math.sin(q)) for q in a]
        z += thick
    P = np.array(P); T = unit(np.gradient(P, axis=0)); N = np.stack([-T[:, 1], T[:, 0]], 1) * thick * .40; loop = np.r_[P + N, (P - N)[::-1]]; m = len(loop); X = np.linspace(-w / 2, w / 2, 3 if h.far else 9); V = np.stack([np.c_[np.full(m, x), loop[:, 0] * (1 + .012 * g.normal()), loop[:, 1] * (1 + .05 * math.sin(5 * x + 1))] for x in X]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))]; G = np.stack([np.stack([np.full(m, x + w / 2), L, np.full(m, min(x + w / 2, w / 2 - x))], -1) for x in X]); F = quads(len(X), m, True); i = np.arange(len(P) - 1); cap = np.stack([i, i + 1, 2 * len(P) - 2 - i, 2 * len(P) - 1 - i], 1); F = np.r_[F, cap, cap[:, ::-1] + (len(X) - 1) * m]
    h.add(V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], F, 'cloth', col, d, G.reshape(-1, 3), p); return z
def roll(h, a, b, r=.07, col='#2f4668', d='#d9c9a4', p=0.):
    """A bolt: cloth rolled on itself, its end shows the turns, the last length hangs loose."""
    a, b = np.asarray(a, float), np.asarray(b, float); Q = frame(b - a, (0, 0, 1)); n = 36 if h.far else 110; t = np.linspace(0, 1, n); q = t * (3 if h.far else 6) * 2 * math.pi; rr = r * (.12 + .88 * t); X = np.linspace(0, 1, 3 if h.far else 8); V = np.stack([a + (b - a) * x + np.outer(rr * np.cos(q), Q[:, 0]) + np.outer(rr * np.sin(q), Q[:, 1]) + (b - a) * .012 * h.g.normal() * (x in (0, 1)) for x in X]); L = np.linalg.norm(b - a); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[0], axis=0), axis=1))]; G = np.stack([np.stack([np.full(n, x * L), s_, np.full(n, min(x, 1 - x) * L)], -1) for x in X]); h.add(V, quads(len(X), n), 'cloth', col, d, G.reshape(-1, 3), p)
def over_bar(h, a, b, long=.9, back=.6, col='#9c3324', d='#d9c9a4', p=2.):
    """A cloth laid over a bar: folds that open towards the hem."""
    a, b = np.asarray(a, float), np.asarray(b, float); g = h.g; w = np.linalg.norm(b - a); e = (b - a) / w; f = np.cross(e, (0, 0, 1)); n, m = (16, 9) if h.far else (90, 44); u = np.linspace(0, 1, n); s_ = np.linspace(-back, long, m); ph = g.uniform(0, 6, 4); P = np.zeros((n, m, 3))
    for j, q in enumerate(s_): o = abs(q); fall = max(o - .03, 0); amp = .010 + .030 * sm(0, .8, fall); fold = np.sin(u * w * 26 + ph[0] + .9 * np.sin(u * 5 + ph[1])) * amp + .4 * amp * np.sin(u * w * 57 + ph[2]); sd = 1 if q > 0 else -1; k = 1 - .10 * sm(0, .9, fall); P[:, j] = a + e * ((u - .5) * k + .5)[:, None] * w + f * (sd * (.024 * min(o / .03, 1) + .012 * sm(0, .6, fall)) + fold)[:, None] + V3(0, 0, 1) * (.018 * (1 - min(o / .03, 1)) - fall + .012 * np.sin(u * 9 + ph[3]) * sm(0, .5, fall))[:, None]
    h.sheet(P, col, d, p, size=(w * 1.15, long + back))
def bale(h, M, size=(.62, .42, .40), col='#cdb98f', ropes=(3, 2), open_=False):
    """Pressed and roped: the stuff swells between the ropes."""
    g = h.g; a, b, c = np.array(size) / 2; n = 9 if h.far else 34; L = []; f = np.linspace(-1, 1, n); U, W_ = np.meshgrid(f, f, indexing='ij'); q = Heap(g.randint(1 << 30), h.far); rx = np.linspace(-.62, .62, ropes[0]); ry = np.linspace(-.45, .45, ropes[1])
    def form(P):
        P = np.asarray(P, float); k = (np.abs(P) ** 7).sum(-1, keepdims=True) ** (-1 / 7); P = P * k; cut = np.min([1 - np.exp(-((P[..., 0] - x) / .085) ** 2) for x in rx] + [1 - np.exp(-((P[..., 1] - y) / .11) ** 2) * (np.abs(P[..., 1]) < .9) for y in ry], 0); return P * (np.array([a, b, c]) + (.035 * cut - .014)[..., None] + .022 * (speck(P + 3, 2.4) - .5)[..., None])
    for ax in range(3):
        for sd in (1, -1): P = np.zeros((n, n, 3)); P[..., ax] = sd; P[..., (ax + 1) % 3] = U; P[..., (ax + 2) % 3] = W_; Q = form(P); g_ = np.stack([U * .3, W_ * .3, np.full_like(U, .5)], -1).reshape(-1, 3) + g.uniform(0, 9); q.add(Q, quads(n, n), 'cloth', col, col, g_)
    t = np.linspace(0, 2 * math.pi, 40); sq = lambda c_, s_: np.stack([c_, s_], -1) / (np.abs(c_) ** 7 + np.abs(s_) ** 7)[:, None] ** (1 / 7); o = sq(np.cos(t), np.sin(t))
    if not h.far:
        for x in rx: q.tube(form(np.c_[np.full(40, x), o]) * 1.012, .0085, 'rope', '#8d7448', 7, False)
        for y in ry: q.tube(form(np.c_[o[:, 0], np.full(40, y), o[:, 1]]) * 1.02, .0085, 'rope', '#8d7448', 7, False)
        if open_:
            for i in range(130): e = g.normal(size=2) * [.12, .09]; q.blob(at(a * .25 + e[0], e[1], c + .012 + .055 * math.exp(-(e @ e) / .02) * g.rand(), g.uniform(0, 360)), g.uniform(.018, .034, 3), 'petal', '#f0ebe0', (8, 6), lambda V: V * (1 + .35 * (speck(V + g.uniform(0, 9), 2.2) - .5)[:, None]))
    h.join(q, M @ at(0, 0, c))


# ------------------------------------------------------------------ garlands
FLOWERS = dict(jasmine=('#efe6cf', '#d8d29a', 5, .013, .5), champa=('#e0c27a', '#d29a3a', 8, .019, .75), ashoka=('#b8481c', '#d99a3c', 4, .012, .9), lotus=('#d98a9a', '#f0d2cc', 9, .038, .7), lily=('#ece2d2', '#d9b84a', 9, .024, .6), oleander=('#b03a4a', '#d98a8a', 5, .016, .4))
def blossoms(h, P, D, kind, size=1.):
    """Many flowers at once: at P, opening towards D."""
    P, D = np.asarray(P, float), unit(D); c, c2, k, r, up = FLOWERS[kind]; g = h.g; n = len(P); k = min(k, 4) if h.far else k
    if k == 0:
        for p in P: h.blob(at(*p, k=1), r * size * g.uniform(.85, 1.1), 'petal', lin(c) * g.uniform(.8, 1.15), (8, 6), lambda V: V * (1 + .14 * np.sign(np.sin(V[:, :1] * 23) * np.sin(V[:, 1:2] * 23)))); 
        return
    x = unit(np.cross(D, g.normal(size=(n, 3)))); y = np.cross(D, x)
    for ring in range(2 if k > 7 else 1):
        for i in range(k): a = 2 * math.pi * (i + .5 * ring) / k + .2; o = x * math.cos(a) + y * math.sin(a); e = up + .5 * ring; d = unit(o + D * e); V, F = blades(P, d, D * 1. - o * .3, r * size * g.uniform(.85, 1.1, n), r * size * (1.9 if k < 7 else 1.15) * .6, sag=0., fold=.35, n=2 if h.far else 4, shape=1.2) if not h.far else flat(P, d, np.full(n, r * size), np.full(n, r * size * .8)); C = np.repeat((lin(c) * g.uniform(.85, 1.12, (n, 1)))[:, None], V.shape[1], 1); C[:, :(1 if h.far else 3)] = C[:, :(1 if h.far else 3)] * .4 + lin(c2) * .6; h.cards(V, F, 'petal', C)
def garland(h, a, b, sag=.3, kind='jasmine', step=.017, tail=0.):
    a, b = np.asarray(a, float), np.asarray(b, float); g = h.g; L = math.hypot(np.linalg.norm(b - a), 1.7 * sag) + tail; n = max(7, int(L / step / (5. if h.far else .62))); n = int(n * (1.7 if FLOWERS[kind][3] > .03 else 1)); t = np.linspace(0, 1, n); P = a + (b - a) * t[:, None]; P[:, 2] -= 4 * t * (1 - t) * sag; T = unit(np.gradient(P, axis=0)) if n > 1 else None; m = 1 if FLOWERS[kind][3] > .03 else 2 if h.far else 4
    for k in range(m): w = np.arange(n) * 2.4 + k * 2.1; X = unit(np.cross(T, (0, 1, .1))); Y = np.cross(T, X); D = X * np.cos(w)[:, None] + Y * np.sin(w)[:, None]; r = FLOWERS[kind][3] * .55; blossoms(h, P + D * r, D + T * .3, kind, (2.6 if h.far else 1.25) * (.62 if m == 1 else 1))
    h.tube(P[::3], .0025, 'rope', '#8a7a50', 5)


# ------------------------------------------------------------------ the stalls
def bench(h, x0, x1, y0, y1, z):
    """A low table of hewn planks on short legs."""
    g = h.g; n = max(2, int((y1 - y0) / .19)); e = (y1 - y0) / n
    for i in range(n): h.box(x0 + g.normal() * .02, x1 + g.normal() * .02, y0 + i * e + .004, y0 + (i + 1) * e - .004, z - .035 + g.normal() * .002, z + g.normal() * .002)
    for x in (x0 + .12, x1 - .12):
        h.box(x - .03, x + .03, y0 + .02, y1 - .02, z - .095, z - .037)
        for y in (y0 + .07, y1 - .07): h.beam((x, y, -.02), (x, y, z - .09), .065, .065, up=(0, 1, 0))
def mat_(h, x0, x1, y0, y1, z=.008, col='#a98f5c'):
    n, m = (3, 3) if h.far else (30, 24); U, W_ = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, m), indexing='ij'); g_ = np.stack([U * .15, W_ * .15, U * 0], -1).reshape(-1, 3); h.add(np.stack([U, W_, z + .008 * speck(np.stack([U, W_, 0 * U], -1), 5.)], -1), quads(n, m), 'straw', col, g=g_)
def spots(h, x0, x1, y0, y1, step, jit=.03):
    n = max(1, int((x1 - x0) / step)); m = max(1, int((y1 - y0) / step)); return [((x0 + (i + .5) * (x1 - x0) / n) + h.g.normal() * jit, (y0 + (j + .5) * (y1 - y0) / m) + h.g.normal() * jit) for j in range(m) for i in range(n)]
def tiers(h, a, deep=1.0):
    """The tables of a stall, another order each time: x0, x1, y0, y1, height of each place for goods, the mats on the ground last."""
    g = h.g; k = g.randint(4); L = []
    if k == 0: z = g.uniform(.38, .50); L = [(-a, a, -.86, -.12, z)]
    elif k == 1: z = g.uniform(.52, .66); L = [(-a, a, -.62, -.12, z), (-a, a, -1.16, -.66, z * .52)]
    elif k == 2: m = g.uniform(-.25, .25) * a; L = [(-a, m - .05, -.95, -.12, g.uniform(.34, .44)), (m + .05, a, -.70, -.12, g.uniform(.48, .60))]
    else: sd = g.choice((-1, 1)); L = [(-a, a, -.68, -.12, .46), *([(a - .62, a, -1.75, -.72, .40)] if sd > 0 else [(-a, -a + .62, -1.75, -.72, .40)])]
    [bench(h, *q) for q in L]; y = min(q[2] for q in L if q[1] - q[0] > a) if k != 2 else -.98; x0, x1 = (-a, a) if k != 3 else ((-a, a - .68) if sd > 0 else (-a + .68, a)); mat_(h, x0, x1, -1.95 + g.uniform(-.1, .1), y - .04, col=('#a98f5c', '#94804f', '#b59d6c')[g.randint(3)]); return L, (x0, x1, -1.95, y - .06, .012)
def extras(h, a, n=3):
    """What stands about: a sack, empty baskets, a water jar, a stool, a broom, a rolled mat."""
    g = h.g; P = [(-a - .12, -g.uniform(1.2, 1.7)), (a + .10, -g.uniform(.5, 1.0)), (a + .02, -2.28), (-a + .05, -2.30), (-a - .16, -.45)]; g.shuffle(P); K = ['sack', 'nest', 'jar', 'stool', 'broom', 'mat', 'lota', 'sack']; g.shuffle(K)
    for (x, y), k in zip(P[:n], K):
        if k == 'sack': sack(h, at(x, y, 0, g.uniform(0, 360)), ('#b79f74', '#a58c62', '#c4b088')[g.randint(3)])
        if k == 'nest': [basket(h, at(x + g.normal() * .02, y + g.normal() * .02, .055 * i, g.uniform(0, 360), tip=g.normal() * 4), .27 - .012 * i, .14, ('#b0905a', '#9c7c48')[i % 2]) for i in range(g.randint(2, 5))]
        if k == 'jar': pot(h, at(x, y, 0), 'jar', g.uniform(.85, 1.15), water=.80 if g.rand() < .5 else None)
        if k == 'stool': z = .24; bench(h, x - .20, x + .20, y - .15, y + .15, z)
        if k == 'broom': d = V3(g.normal(), g.normal(), 0); d = unit(d); [h.tube([V3(x, y, .02 + .02 * g.rand()), V3(x, y, .02) + d * .32 + g.normal(size=3) * .006, V3(x, y, .012 + .03 * g.rand()) + d * .85 + [*(g.normal(size=2) * .06), 0]], [.003, .003, .001], 'straw', '#a88f58', 4, False) for _ in range(12 if h.far else 60)]
        if k == 'mat': q = np.radians(g.uniform(-30, 30)); e = V3(math.cos(q), math.sin(q), 0) * .5; roll(h, V3(x, y, .075) - e, V3(x, y, .075) + e, .07, '#a98f5c', '#a98f5c')
        if k == 'lota': pot(h, at(x, y, 0), 'lota', 1.4, 'brass', bands=()); pot(h, at(x + .16, y - .05, 0), 'bowl', 1., 'black', bands=())
def stall_grain(h):
    g = h.g; w = g.uniform(2.8, 3.7); awning(h, w, g.uniform(2.0, 2.4)); K = ['paddy', 'mung', 'rice', 'barley', 'masur', 'sesame', 'urad', 'wheat']; g.shuffle(K); a = w / 2 - .25; L, low = tiers(h, a); n = 0
    for x0, x1, y0, y1, z in L:
        for x, y, r in pack(h, x0, x1, y0, y1, .13, .27): k = K[n % 8]; n += 1; basket(h, at(x, y, z, g.uniform(0, 360)), r, r * .5, ('#b0905a', '#9c7c48', '#bf9f68')[g.randint(3)]); heap(h, at(x, y, z + r * .38), r * .95, r * g.uniform(.30, .60), k, g.uniform(.4, .8))
    x0, x1, y0, y1, z = low
    for i, (x, y, r) in enumerate(pack(h, x0, x1, y0, y1, .16, .40)):
        k = K[n % 8]; n += 1; q = g.rand()
        if q < .5: basket(h, at(x, y, z, g.uniform(0, 360)), r, r * .55); heap(h, at(x, y, z + r * .42), r * .95, r * g.uniform(.35, .62), k, g.uniform(.4, .8), 1)
        elif q < .75: heap(h, at(x, y, z), r * .98, r * g.uniform(.55, .75), k, spill=2)
        else: open_sack(h, at(x, y, z), r * .92, k)
    extras(h, a, 4); return h
def open_sack(h, M, r, kind):
    """A sack that stands with its mouth rolled down, full of grain."""
    g = h.g; b = Heap(g.randint(1 << 30), h.far); H = r * g.uniform(1.15, 1.6); n, m = (12, 8) if h.far else (48, 26); a = np.arange(n) * 2 * math.pi / n; t = np.linspace(0, 1, m); R_ = np.interp(t, [0, .05, .3, .7, .82, .88, .94, 1.], [.80, .93, 1.02, .95, .92, 1.00, 1.05, .99]) * r; Z = np.interp(t, [0, .05, .3, .7, .82, .88, .94, 1.], [0, .03, .38, .85, 1., 1.02, .93, .80]) * H; A, T = np.meshgrid(a, t); rr = R_[:, None] * (1 + .07 * (speck(np.stack([np.cos(A), np.sin(A), 3 * T + g.rand() * 9], -1), 1.8) - .5) + .012 * np.sin(17 * A + 6 * T)); V = np.stack([rr * np.cos(A), rr * np.sin(A), Z[:, None] + .02 * np.sin(2 * A + 1) * T], -1); b.add(V, quads(m, n, True), 'cloth', ('#b79f74', '#a58c62', '#c4b088')[g.randint(3)], g=np.stack([A * r, T * H, 0 * A + .4], -1).reshape(-1, 3)); heap(b, at(0, 0, H * .90), r * .90, r * .32, kind); h.join(b, M)
def stall_spice(h):
    g = h.g; w = g.uniform(2.5, 3.1); awning(h, w, 1.9); K = ['turmeric', 'pepper', 'madder', 'mustard', 'sandal', 'salt', 'sesame', 'urad']; g.shuffle(K); a = w / 2 - .25; L, low = tiers(h, a); n = 0
    for x0, x1, y0, y1, z in L:
        for x, y, r in pack(h, x0, x1, y0, y1, .08, .17):
            k = K[n % 8]; n += 1; q = g.rand()
            if q < .45: pot(h, at(x, y, z), 'dish', r / .155, 'clay', bands=()); heap(h, at(x, y, z + .03 * r / .15), r * .90, r * g.uniform(.5, .8), k, .8)
            elif q < .8: basket(h, at(x, y, z), r, r * .5); heap(h, at(x, y, z + r * .36), r * .95, r * g.uniform(.4, .6), k, .7)
            else: pot(h, at(x, y, z), ('vase', 'cook', 'lota')[n % 3], r / .13, 'clay')
    x0, x1, y0, y1, z = low
    for i, (x, y, r) in enumerate(pack(h, x0, x1, y0, y1, .14, .27)): filled_root(h, at(x, y, z), i, r) if i % 3 else open_sack(h, at(x, y, z), r * .9, K[(n + i) % 8])
    extras(h, a, 3); return h
def filled_root(h, M, i, r=.19):
    """A basket of turmeric root, ginger or long pepper."""
    g = h.g; M = M @ at(k=r / .19); basket(h, M, .19, .12); b = Heap(g.randint(1 << 30), h.far); P, S = rest_on(g, .18, 16 if h.far else 70, .024, lambda x, y: .06 + .06 * (1 - np.hypot(x, y) / .19)); col = ('#b9822e', '#b79a68', '#3b3026')[i % 3]
    for p, s_ in zip(P, S): b.blob(at(*p, g.uniform(0, 360), 1, g.uniform(70, 110)), (.016, .015, .036) if i % 3 < 2 else (.007, .007, .034), 'fruit', lin(col) * g.uniform(.7, 1.2), (8, 7), lambda V: V * (1 + .30 * np.sin(6 * V[:, 2:] + 1)), d=lin(col) * .7)
    b.lathe([(.175, .08), (.001, .12)], None, 'dark', col, 14, sub=0); h.join(b, M)
def stall_fruit(h):
    g = h.g; w = g.uniform(2.9, 3.7); awning(h, w, g.uniform(2.0, 2.4)); K = ['mango', 'pomegranate', 'greenmango', 'citron', 'bel', 'jujube', 'lime', 'fig', 'amla', 'areca']; g.shuffle(K); n = 0; a = w / 2 - .28; L, low = tiers(h, a)
    for x0, x1, y0, y1, z in L:
        for x, y, r in pack(h, x0, x1, y0, y1, .15, .27): filled(h, at(x, y, z, g.uniform(0, 360)), K[n % 10], r, r * g.uniform(.40, .58), high=r * g.uniform(.25, .6)); n += 1
    x0, x1, y0, y1, z = low
    for x, y, r in pack(h, x0, x1, y0, y1, .17, .38):
        if g.rand() < .8: filled(h, at(x, y, z, g.uniform(0, 360)), K[n % 10], r, r * g.uniform(.42, .6), high=r * g.uniform(.3, .7))
        else: bunch(h, at(x + .3 * r, y, z + .10, g.uniform(0, 360), tip=88), 4, g.uniform(.1, .7))
        n += 1
    for i in range(g.randint(2, 6)): x = -a + .2 + g.uniform(0, 2 * a - .4); hb = g.uniform(1.62, 1.95); cord(h, (x, -1.95 + g.normal() * .05, 2.42), (x, -1.95, hb), 0, .006); bunch(h, at(x, -1.95, hb, g.uniform(0, 360), roll=180), g.randint(3, 7), g.uniform(.0, .9))
    extras(h, a, 3); return h
def stall_veg(h):
    g = h.g; w = g.uniform(2.7, 3.4); awning(h, w, 2.0); K = ['brinjal', 'gourd', 'onion', 'cucumber', 'lime', 'greenmango', 'gourd']; g.shuffle(K); a = w / 2 - .25; L, low = tiers(h, a); n = 0
    for x0, x1, y0, y1, z in [*L, low]:
        for x, y, r in pack(h, x0, x1, y0, y1, .17, .33):
            k = K[n % 7]; n += 1
            if k == 'gourd': [fruit(h, at(x + g.uniform(-.5, .5) * r, y + (j % 3 - 1) * .15 * r / .2 * .8, z + .072 + .125 * (j // 3), g.uniform(-20, 20), g.uniform(.7, 1.05), 90), 'gourd') for j in range(4)]
            else: filled(h, at(x, y, z, g.uniform(0, 360)), k, r, r * .5, high=r * .35)
    for i in range(g.randint(2, 5)): lotus_stems(h, at(-a + g.uniform(.1, 2 * a - .9), -2.06 - .12 * i, .03, g.uniform(-14, 14)))
    extras(h, a, 3); return h
def lotus_stems(h, M):
    """A tied bundle of lotus stalks with buds."""
    g = h.g; b = Heap(g.randint(1 << 30), h.far)
    for i in range(8 if h.far else 22):
        q = g.normal(size=2) * .028; e = g.normal(size=2) * .05; P = np.array([(0, q[0], abs(q[1])), (.35, q[0] * .5, abs(q[1]) * .6 + .015), (.8 + g.uniform(-.08, .08), q[0] + e[0], abs(q[1]) + .02 + abs(e[1]) * .4)]); b.tube(spline(P, 4), .0065, 'leaf', lin('#7c7a45') * g.uniform(.7, 1.2), 6)
        if i % 3 == 0: p = P[-1]; b.blob(at(*(p + [.03, 0, 0]), tip=90), (.019, .019, .042), 'petal', lin('#c8788c') * g.uniform(.8, 1.2), (9, 8), lambda V: V * (1 - .45 * sm(.1, 1., V[:, 2:]) + .0) , lin('#93a06a'))
    b.tube([(.33, .05 * math.cos(q), .032 + .042 * math.sin(q)) for q in np.linspace(0, 6.28, 14)], .006, 'rope', '#a08a60', 5); h.join(b, M)
def stall_cloth(h):
    g = h.g; w = g.uniform(3.0, 3.8); awning(h, w, 2.2); a = w / 2 - .25; extras(h, a, 2); bench(h, -a, a, -1.05, -.12, .48); x = -a + .30
    while x < a - .2:
        z = .48; n = g.randint(3, 7); ww = g.uniform(.38, .46)
        for i in range(n): k = g.randint(len(DYES)); z += folded(h, at(x + g.normal() * .008, -.62 + g.normal() * .012, z, g.normal() * 2.5), ww, .36, g.randint(3, 6), g.uniform(.011, .016), DYES[k], DYES[(k + g.randint(1, 7)) % 8], (0, 0, 4, 1, 2)[g.randint(5)])
        x += ww + g.uniform(.04, .10)
    bamboo(h, (-a - .1, -.30, 1.62), (a + .1, -.30, 1.64), .024); x = -a + .1
    for sx in (-1, 1): bamboo(h, (sx * (a + .02), -.30, -.05), (sx * (a + .02), -.30, 1.72), .028); lash(h, (sx * (a + .02), -.30, 1.63), (0, 0, 1.), .036)
    while x < a - .5: ww = g.uniform(.5, .8); k = g.randint(8); over_bar(h, (x, -.30, 1.655), (min(x + ww, a - .05), -.30, 1.66), g.uniform(.75, .98), g.uniform(.5, .8), DYES[k], DYES[(k + g.randint(1, 7)) % 8], g.randint(5)); x += ww + .08
    bale(h, at(-a + .35, -1.75, 0, g.uniform(-15, 15)), (.70, .48, g.uniform(.34, .46)), ropes=(g.randint(2, 5), 2)); z = max(q[0][:, 2].max() for q in h.L[-3:]) - .03; g.rand() < .7 and bale(h, at(-a + .42, -1.72, z, g.uniform(-25, 25)), (.60, .42, g.uniform(.26, .36)), '#b9a274', (2, 1)); y = -1.52
    for i in range(5): k = g.randint(8); roll(h, (a - .95, y - .17 * (i % 3) - .085 * (i > 2), .075 + .135 * (i > 2)), (a - .05, y - .17 * (i % 3) - .085 * (i > 2) + g.normal() * .02, .075 + .135 * (i > 2)), .075, DYES[k], DYES[(k + 3) % 8], g.randint(3))
    return h
def stall_pots(h):
    g = h.g; w = g.uniform(2.9, 3.6); awning(h, w, 2.0); a = w / 2 - .2; L, low = tiers(h, a); wide = dict(jar=.215, cook=.158, vase=.105, lota=.082, bowl=.11, dish=.155, store=.325)
    def one_(x, y, z, r):
        k = ('jar', 'jar', 'cook', 'vase', 'lota', 'cook', 'bowl')[g.randint(7)]; s_ = r / wide[k]; s_ = min(s_, dict(vase=1.7, lota=1.9, bowl=1.5).get(k, 1.35)); q = g.rand(); M = at(x, y, z, g.uniform(0, 360))
        if k == 'cook' and q < .5: [pot(h, M @ at(0, 0, .13 * s_ * i, tip=g.normal() * 2), 'cook', s_ * (1 - .04 * i)) for i in range(g.randint(2, 4))]
        elif k == 'bowl': stacked(h, M, 'bowl', g.randint(3, 9), s_, 'clay')
        elif k == 'jar' and q < .22: pot(h, at(x, y, z + .20 * s_, g.uniform(0, 360), tip=g.uniform(74, 92)), 'jar', s_)
        else: pot(h, M, k, s_); k == 'jar' and q > .7 and pot(h, at(x, y, z + .374 * s_, g.uniform(0, 360)), ('cook', 'lid')[g.randint(2)], s_ * .72, bands=())
    for x0, x1, y0, y1, z in L: [one_(x, y, z, r) for x, y, r in pack(h, x0, x1, y0, y1, .075, .17)]
    [one_(x, y, 0, r) for x, y, r in pack(h, low[0], low[1], low[2], low[3], .11, .27)]; pot(h, at(-a - .16, -2.1, 0), 'store', g.uniform(.8, 1.0)); g.rand() < .6 and pot(h, at(a + .15, -1.7, 0), 'store', g.uniform(.7, .95)); extras(h, a, 2); return h
def stall_black(h):
    """The fine black ware of the Ganges plain, shining like metal, and brass."""
    g = h.g; w = g.uniform(2.5, 3.1); awning(h, w, 1.9); a = w / 2 - .22; L, low = tiers(h, a)
    for x0, x1, y0, y1, z in L:
        for x, y, r in pack(h, x0, x1, y0, y1, .065, .15):
            m = 'brass' if g.rand() < .35 else 'black'
            if r > .12: stacked(h, at(x, y, z), 'dish', g.randint(2, 9), r / .155, m)
            elif r > .095 and g.rand() < .7: stacked(h, at(x, y, z), 'bowl', g.randint(2, 8), r / .11, m)
            else: k = ('vase', 'lota')[g.randint(2)]; pot(h, at(x, y, z, g.uniform(0, 360)), k, min(r / dict(vase=.105, lota=.082)[k], 1.35), m, bands=())
    for i in range(g.randint(3, 7)): x = g.uniform(-a + .1, a - .1); z = g.uniform(1.75, 2.0); cord(h, (x, -1.75, 2.36), (x, -1.75, z), 0, .004); pot(h, at(x, -1.75, z - .163, g.uniform(0, 360)), 'lota', g.uniform(.75, 1.1), 'brass', bands=())
    for x, y, r in pack(h, *low[:4], .12, .22): pot(h, at(x, y, .01, g.uniform(0, 360)), 'jar' if g.rand() < .7 else 'cook', r / .215, 'brass' if g.rand() < .75 else 'black', bands=())
    extras(h, a, 2); return h
def stall_garlands(h):
    g = h.g; w = g.uniform(2.3, 3.0); awning(h, w, 1.7); a = w / 2 - .15; K = ['jasmine', 'champa', 'ashoka', 'jasmine', 'oleander', 'lotus']; bamboo(h, (-a - .1, -1.50, 2.08), (a + .1, -1.50, 2.10), .024); [bamboo(h, (e * (a + .03), -1.5, -.1), (e * (a + .03), -1.5, 2.2), .032) for e in (1, -1)]; bench(h, -a, a, -.95, -.15, .50); x = -a + .06
    while x < a - .08: k = K[g.randint(6)]; e = g.uniform(.035, .075); garland(h, (x - e * 0, -1.53, 2.07), (x + 2 * e, -1.53, 2.07), g.uniform(.42, .88), k, FLOWERS[k][3] * 1.35); x += 2 * e + g.uniform(.05, .11)
    for i, (x, y, r) in enumerate(pack(h, -a, a, -.92, -.18, .11, .21)):
        k = ('lotus', 'champa', 'jasmine', 'ashoka', 'lily', 'oleander')[i % 6]; basket(h, at(x, y, .50), r, r * .5); s_ = FLOWERS[k][3]; big = k in ('lotus', 'lily'); m = int((.4 if h.far else 1) * min(170, (.8 if big else 2.2) * (r / s_) ** 2)); P, S = rest_on(g, r * .95, m, s_ * (.75 if big else 1.), lambda x_, y_: r * .3 + .25 * r * (1 - np.hypot(x_, y_) / r)); blossoms(h, P + [x, y, .50], g.normal(size=P.shape) * .5 + [0, 0, 1.], k); h.lathe([(r * .92, r * .3), (.001, r * .55)], at(x, y, .50), 'leaf', '#3d4c24', 14, sub=0)
    for x, y, r in pack(h, -a, a - .1, -1.42, -1.02, .13, .19): s_ = r / .215; pot(h, at(x, y, 0), 'jar', s_, water=.82); lily_in(h, (x, y, .30 * s_), s_ * g.uniform(.8, 1.2))
    extras(h, a, 2); return h
def lily_in(h, p, k=1.):
    """Lotus and lily standing in a jar."""
    g = h.g; P = []
    for i in range(7): a = g.uniform(0, 6.28); e = V3(math.cos(a), math.sin(a), 0) * g.uniform(.06, .20) * k; q = np.asarray(p) + e + [0, 0, g.uniform(.22, .42) * k]; h.tube(spline([p, np.asarray(p) + e * .35 + [0, 0, .16 * k], q], 4), .005, 'leaf', '#6c7440', 5); P.append(q)
    P = np.array(P); blossoms(h, P, (P - np.asarray(p)) * [1, 1, 2.], 'lotus', 1.15)


# ------------------------------------------------------------------ tools and work
def loom(h):
    """A ground loom under a light frame: warp, heddles, reed, the finished cloth on its beam."""
    g = h.g; W_ = 1.1
    for y in (-.70, .70): h.beam((-1.35, y, -.1), (-1.35, y, .52), .10, .10, up=(0, 1, 0)); h.beam((1.25, y, -.1), (1.25, y, .52), .10, .10, up=(0, 1, 0)); h.beam((.42, y, -.1), (.42, y, 1.55), .075, .075, up=(0, 1, 0))
    h.tube([(-1.33, -.82, .44), (-1.33, .82, .44)], .042, 'wood', WOOD[1], 12, wob=.004); h.tube([(1.22, -.82, .44), (1.22, .82, .44)], .060, 'wood', WOOD[0], 12, wob=.004); h.beam((.42, -.85, 1.55), (.42, .85, 1.55), .07, .07); y0 = .10; x1 = .10; hw = W_ / 2
    U, S = np.meshgrid(np.linspace(-hw, hw, 12), np.linspace(x1, 1.22, 14), indexing='ij'); h.sheet(np.stack([S, U, .505 - .010 * np.sin((S - x1) * 2.8)], -1), '#c9b48a', '#9c3324', 1, size=(W_, 1.1)); q = np.linspace(-.3, 3.6, 16); P = np.stack([np.stack([1.22 + .063 * np.cos(math.pi / 2 - q), np.full(16, y), .44 + .063 * np.sin(math.pi / 2 - q)], -1) for y in np.linspace(-hw, hw, 8)]); h.sheet(P, '#c9b48a', '#9c3324', 1, size=(W_, .25))
    n = 24 if h.far else 150
    for i in range(n):
        y = -hw + W_ * (i + .5) / n; e = .035 if i % 2 else -.03; h.tube([(x1, y, .50), (-.28, y, .487 + e), (-1.33, y, .482)], .0012 if not h.far else .004, 'rope', '#d8c8a2' if (i // 8) % 4 else '#9c3324', 3, False)
        for x, up in ((-.24, i % 2), (-.33, 1 - i % 2)):
            if up and not h.far: h.tube([(x, y, .72), (x, y, .487 + (.035 if x > -.3 else -.03)), (x, y, .33)], .0011, 'rope', '#b8a57c', 3, False)
    for x in (-.24, -.33): h.tube([(x, -.62, .72), (x, .62, .72)], .011, 'straw', '#a88f58', 7); h.tube([(x, -.62, .33), (x, .62, .33)], .011, 'straw', '#a88f58', 7); [cord(h, (x, y, .72), (.40, y * .9, 1.54), .0, .005) for y in (-.45, .45)]
    h.box(-.03, .0, -.66, .66, .44, .465, WOOD[2]); h.box(-.03, .0, -.66, .66, .56, .60, WOOD[2]); h.far or [h.tube([(-.015, y, .46), (-.015, y, .57)], .0014, 'straw', '#c0a468', 3, False) for y in np.linspace(-.6, .6, 110)]
    h.blob(at(.35, -.1, .525, 70), (.14, .026, .018), 'wood', WOOD[3], (12, 8)); basket(h, at(.15, -1.05, 0), .20, .12); [h.blob(at(.15 + g.normal() * .08, -1.05 + g.normal() * .08, .11 + .04 * (i > 5), g.uniform(0, 360)), (.055, .045, .045), 'rope', DYES[g.randint(8)], (12, 9)) for i in range(10)]; return h
def wheel(h):
    """The potter's place: a heavy wheel, low on its pivot, a jar half made, a bowl of slip, a row that dries."""
    g = h.g; T = .19; wet = '#6e4d35'; h.lathe([(.10, 0), (.12, .02), (.07, .10), (.055, T - .03)], None, 'wood', WOOD[2], 16); h.lathe([(.001, T - .05), (.50, T - .05), (.535, T - .035), (.54, T - .005), (.525, T + .012), (.44, T + .016), (.43, T + .006), (.001, T + .008)], None, 'clay', '#8b6a4a', 60, .002, sub=2)
    q = R(40); h.blob(at(.48 * math.cos(q), .48 * math.sin(q), T + .012), (.022, .022, .006), 'dark', '#1a120c', (10, 5)); h.lathe([(.001, T), (.15, T + .004), (.145, T + .03), (.10, T + .055), (.112, T + .10), (.150, T + .17), (.158, T + .23), (.135, T + .285), (.108, T + .315), (.112, T + .335), (.120, T + .340), (.110, T + .338), (.10, T + .31), (.12, T + .26)], None, 'black', wet, 48, .010)
    [h.lathe([(.156 - abs(z - .21) * .28, T + z - .004), (.160 - abs(z - .21) * .28, T + z), (.156 - abs(z - .21) * .28, T + z + .004)], None, 'black', wet, 48, .01, sub=0) for z in np.arange(.12, .29, .022)]; h.tube([(.62, -.45, .018), (-.15, -.92, .022)], .013, 'straw', '#a88f58', 7); pot(h, at(-.66, -.22, 0), 'bowl', 2.0, 'clay', bands=(), water=.7)
    h.blob(at(-.70, .32, .10), (.24, .20, .17), 'black', wet, (20, 14), lambda V: V * (1 + .22 * (speck(V + 4, 2.) - .5)[:, None]))
    h.beam((-1.0, .78, .03), (1.1, .78, .03), .30, .045)
    for i in range(7): pot(h, at(-.88 + i * .31, .78 + g.normal() * .01, .055), ('cook', 'vase', 'lota')[i % 3], (.85, .8, 1.3)[i % 3], 'clay', '#94755a', ())
    for i in range(5): pot(h, at(.85 + .0 * i, .15, .075 * i * .0 + .05 * i), 'bowl', 1.5, 'clay', '#94755a', ())
    return h
def anvil(h):
    """The smith's place: a block of iron in a stump, hearth, bellows, tongs, hammers, blades of ploughs and sickles."""
    g = h.g; h.lathe([(.001, 0), (.235, 0), (.22, .06), (.205, .22), (.215, .40), (.205, .43), (.001, .435)], None, 'bark', '#5d4a37', 26, .03); h.lathe([(.206, .432), (.001, .437)], None, 'wood', WOOD[1], 26, .03, sub=0); h.beam((-.13, 0, .47), (.15, 0, .47), .11, .13, '#333333', 'iron', bev=.14); h.beam((.15, 0, .50), (.27, 0, .515), .085, .06, '#333333', 'iron', taper=.35)
    h.lathe([(.36, 0), (.38, .10), (.33, .24), (.27, .25), (.25, .16), (.001, .14)], at(-.95, .15, 0), 'clay', '#7a5a44', 30, .03)
    for i in range(30 if h.far else 150): a, q = g.uniform(0, 6.28), .24 * math.sqrt(g.rand()); h.blob(at(-.95 + q * math.cos(a), .15 + q * math.sin(a), .165 + .05 * (1 - q / .24) * g.rand(), g.uniform(0, 360), 1, g.uniform(0, 90)), g.uniform(.014, .030, 3), 'dark', '#17130f' if g.rand() < .7 else '#8a8178', (6, 5))
    h.tube([(-1.28, .24, .10), (-1.55, .35, .11)], .022, 'clay', '#7a5a44', 9); [h.blob(at(-1.80, .43 + e, .13, 20), (.27, .13, .12), 'wood', '#3b2517', (26, 30), lambda V: V[:, [2, 1, 0]] * np.c_[1 + 0 * V[:, 2], (1 - .72 * sm(.35, 1., V[:, 2])) * (1 + .13 * np.sin(24 * V[:, 2])), (1 - .6 * sm(.35, 1., V[:, 2])) * (1 + .13 * np.sin(24 * V[:, 2]))]) for e in (0, .28)]
    def hammer(M, k=1.): b = Heap(1, h.far); b.tube([(0, 0, 0), (.34 * k, 0, 0)], .013, 'wood', WOOD[3], 8); b.beam((.33 * k, 0, -.07 * k), (.33 * k, 0, .07 * k), .05 * k, .05 * k, '#333333', 'iron', up=(1, 0, 0)); h.join(b, M)
    hammer(at(-.10, -.02, .555, 25, roll=90)); hammer(at(.45, -.35, .03, 130, roll=90), 1.3); pot(h, at(.62, .30, 0), 'cook', 1.5, 'clay', bands=(), water=.7)
    for s_ in (1, -1): h.tube([(-.45, -.45, .015), (-.10, -.45 + s_ * .035, .02), (.04, -.45, .02), (.12, -.45 - s_ * .03, .02), (.18, -.45, .02)], .008, 'iron', '#333333', 6)
    for i in range(6): h.beam((.55 + g.normal() * .02, -.05 + i * .03, .012 + .02 * (i % 2)), (1.35 + g.normal() * .04, .0 + i * .035, .014 + .02 * (i % 2)), .022, .018, '#333333', 'iron', bev=.2)
    for i in range(4): a = np.linspace(.3, 3.6, 16); c = V3(-.35 + .30 * i, .62, .02); h.tube(np.stack([c[0] + .12 * np.cos(a), c[1] + .12 * np.sin(a), np.full(16, .02)], 1), np.interp(a, [.3, 1.8, 3.6], [.002, .009, .007]), 'iron', '#333333', 6); h.tube([(c[0] - .108, c[1] - .053, .02), (c[0] - .06, c[1] - .20, .02)], .013, 'wood', WOOD[3], 7)
    for i in range(3): h.blob(at(.98 + .02 * i, .50 + .16 * i, .035, 15), (.17, .055, .025), 'iron', '#333333', (14, 8), lambda V: V * np.c_[1 + 0 * V[:, 0], 1 - .6 * sm(-.2, 1, V[:, 0]), 1 + 0 * V[:, 0]])
    return h
def scales(h):
    """A balance of wood and brass on three canes; cubes of banded stone as weights."""
    g = h.g; top = V3(0, 0, 1.62); [bamboo(h, (math.cos(a) * .55, math.sin(a) * .55, -.05), top * 1. + V3(math.cos(a), math.sin(a), 0) * -.03 + V3(0, 0, .12), .021) for a in (.4, 2.5, 4.6)]; lash(h, top, (0, 0, 1), .045); cord(h, top - [0, 0, .02], (0, 0, 1.33), 0, .006); a, b = V3(-.42, 0, 1.285), V3(.42, 0, 1.335); h.tube([a, a * .5 + b * .5 + [0, 0, .008], b], [.010, .017, .010], 'wood', WOOD[2], 10); h.tube([(0, 0, 1.29), (0, 0, 1.34)], .021, 'brass', '#b8863c', 10); q = '#b8863c'
    for e, load in ((a, 0), (b, 1)):
        c = e - [0, 0, .62]; h.lathe([(.001, .0), (.08, .004), (.140, .028), (.158, .050), (.161, .053), (.155, .052), (.135, .032), (.001, .006)], at(*c), 'brass', q, 40, .003); h.tube([e + [0, 0, .015], e - [0, 0, .03]], .013, 'brass', q, 8)
        for k in range(3): w = k * 2.094 + .5; cord(h, e - [0, 0, .02], c + [.155 * math.cos(w), .155 * math.sin(w), .05], 0, .0035)
        if load: heap(h, at(*(c + [0, 0, .022])), .115, .055, 'rice')
        else: [h.box(c[0] + x - s_, c[0] + x + s_, c[1] + y - s_, c[1] + y + s_, c[2] + .006, c[2] + .006 + 2 * s_, '#8a7d70', 'stone', bev=.06) for x, y, s_ in ((-.03, .02, .034), (.045, -.02, .024), (.03, .05, .017))]
    h.beam((.45, -.5, .035), (.85, -.38, .035), .20, .05); [h.box(.50 + .085 * i, .50 + .085 * i + s_ * 2, -.49 + .025 * i, -.49 + .025 * i + s_ * 2, .06, .06 + 2 * s_, ('#8a7d70', '#a08a70', '#6f6a66')[i % 3], 'stone', bev=.06) for i, s_ in enumerate((.036, .028, .021, .014))]; return h
def jars(h):
    """Drinking water in the shade: three great jars in a stand, dark where the water seeps through, a ladle."""
    g = h.g
    for x in (-.95, -.32, .32, .95): [h.beam((x, y, -.05), (x, y, .52), .07, .07, up=(0, 1, 0)) for y in (-.25, .25)]
    for y in (-.25, .25): h.beam((-1.05, y, .48), (1.05, y, .48), .06, .08); h.beam((-1.0, y, .16), (1.0, y, .16), .045, .06)
    for x in (-.95, -.32, .32, .95): h.beam((x, -.30, .50), (x, .30, .50), .06, .06)
    for i, x in enumerate((-.635, 0, .635)): c = ('#8a4a32', '#99573a', '#7f4630')[i]; pot(h, at(x, 0, .36, g.uniform(0, 360)), 'jar', 1.38, 'clay', c, ((.10, .30, '#5b3324'),)); pot(h, at(x, 0, .36 + .518, g.uniform(0, 360), tip=g.normal() * 3), 'lid', 1.25, 'clay', RED, ())
    h.tube([(.62, -.27, .555), (.30, -.27, .56), (.20, -.27, .57)], .008, 'wood', WOOD[3], 7); h.lathe([(.001, 0), (.035, .004), (.052, .03), (.055, .05), (.050, .048), (.03, .01), (.001, .006)], at(.155, -.27, .545), 'brass', '#b8863c', 20); pot(h, at(1.25, -.25, 0), 'lota', 1.3, 'brass', bands=()); pot(h, at(-1.25, -.15, 0), 'jar', 1.)
    h.lathe([(.55, .004), (.30, .006), (.001, .006)], at(.1, -.05, 0), 'earth', '#5b4028', 30, .10, d='#d0d0d0', sub=0); h.L[-1][6] = np.interp(np.hypot(h.L[-1][0][:, 0] - .1, h.L[-1][0][:, 1] + .05), [.2, .55], [.95, .1]); q = h.L[-1]; q[4] = np.repeat(np.interp(np.hypot(q[0][:, 0] - .1, q[0][:, 1] + .05), [.3, .53], [1, 0])[:, None], 3, 1); return h
def well(h):
    """Rings of burnt clay set one on the other, as they are found in the old towns of the plain; a floor of burnt bricks; a roller in two forked posts."""
    g = h.g; r = .56
    for k in range(-4, 3): z = k * .27 + .04; h.lathe([(r - .035, z), (r + .035, z + .004), (r + .045, z + .02), (r + .032, z + .045), (r + .026, z + .215), (r + .044, z + .24), (r + .040, z + .262), (r - .035, z + .266), (r - .038, z + .2), (r - .035, z)], at(g.normal() * .008, g.normal() * .008, 0), 'clay', ('#a2603f', '#96573a', '#ab6a48')[k % 3], 64, .006, sub=2)
    h.lathe([(r - .03, -.75), (.001, -.75)], None, 'water', '#241d14', 40, 0, sub=0); L, q = .30, 0
    for ring in range(5):          # bricks laid round
        ra = r + .10 + ring * .162; n = int(2 * math.pi * ra / .315)
        for i in range(n):
            if h.far and i % 2: continue
            a = (i + .5 * (ring % 2)) * 2 * math.pi / n + g.normal() * .008; c = V3(math.cos(a), math.sin(a), 0); t = V3(-c[1], c[0], 0); z = .035 + g.normal() * .004 - .004 * ring; h.beam(c * (ra + .075) - t * .148 * (1 + h.far) + [0, 0, z], c * (ra + .075) + t * .148 * (1 + h.far) + [0, 0, z + g.normal() * .004], .150, .07, ('#9a5638', '#a8643f', '#8a4c34', '#b07450')[g.randint(4)], 'stone', bev=.07)
    h.lathe([(r + .95, -.02), (r + .06, .045)], None, 'earth', '#7c5c3c', 40, .02, d='#ffffff', sub=0)
    for y in (-.92, .92): h.tube([(0, y, -.1), (.01, y, .7), (0, y * .985, 1.42)], [.062, .055, .050], 'bark', '#5d4a37', 11, wob=.02); [h.tube([(0, y * .985, 1.38), (e * .07, y * .985, 1.50), (e * .095, y * .985, 1.60)], [.045, .034, .028], 'bark', '#5d4a37', 9) for e in (1, -1)]
    h.tube([(0, -1.06, 1.475), (0, 1.06, 1.475)], .042, 'wood', WOOD[1], 12, wob=.006); a = np.linspace(0, 9 * 2 * math.pi, 9 * 14); h.far or h.tube(np.stack([.051 * np.cos(a), np.linspace(-.08, .08, len(a)), 1.475 + .051 * np.sin(a)], 1), .009, 'rope', '#a08a60', 6); h.tube([(.052, .08, 1.47), (.056, .06, 1.0), (.054, .05, .78)], .009, 'rope', '#a08a60', 7)
    pot(h, at(.05, .05, .78 - .345, 10), 'jar', .92, 'clay', '#8a4a32', ()); h.tube([(.05 + .080 * math.cos(q), .05 + .080 * math.sin(q), .755) for q in np.linspace(0, 6.4, 18)], .009, 'rope', '#a08a60', 6); pot(h, at(1.15, -.55, .06), 'jar', 1.); pot(h, at(1.02, -.98, .05, tip=0), 'jar', .85); pot(h, at(-.95, -1.0, .05), 'lota', 1.4, 'brass', bands=()); return h
def cart_wheel(h, M, r=.64):
    b = Heap(h.g.randint(1 << 30), h.far); g = b.g; b.tube([(0, 0, -.17), (0, 0, -.13), (0, 0, -.06), (0, 0, .06), (0, 0, .13), (0, 0, .17)], [.055, .075, .105, .105, .075, .055], 'wood', WOOD[0], 16); n = 12; [b.tube([(0, 0, z), (0, 0, z + .018)], .098, 'iron', '#333333', 16) for z in (-.085, .068)]
    for k in range(n): a = 2 * math.pi * k / n; d = V3(math.cos(a), math.sin(a), 0); b.beam(d * .07, d * (r - .07), .042, .055, WOOD[k % 3], taper=.85)
    m = 6; q = 5 if h.far else 9
    for k in range(m):          # six felloes, joined end to end
        a = np.linspace(2 * math.pi * k / m + .008, 2 * math.pi * (k + 1) / m - .008, q); c = [(r - .10, -.037), (r - .004, -.037), (r - .004, .037), (r - .10, .037)]; V = np.stack([np.stack([x * np.cos(a), x * np.sin(a), np.full(q, z)], -1) for x, z in c], 1); b.add(V, np.r_[quads(q, 4, True), [[0, 1, 2, 3], [4 * q - 1, 4 * q - 2, 4 * q - 3, 4 * q - 4]]], 'wood', WOOD[g.randint(5)], g=np.stack([V[..., 2], np.hypot(V[..., 0], V[..., 1]), np.repeat((a * r)[:, None], 4, 1)], -1).reshape(-1, 3), smooth=False)
    a = np.linspace(0, 2 * math.pi, 20 if h.far else 72); V = np.stack([np.stack([x * np.cos(a), x * np.sin(a), np.full(len(a), z)], -1) for x, z in ((r - .004, -.034), (r + .008, -.031), (r + .008, .031), (r - .004, .034))], 1); b.add(V, quads(len(a), 4), 'iron', '#333333', smooth=False); h.join(b, M)
def cart(h):
    """A country cart of two wheels, unyoked: its pole rests on a forked prop; straw, sacks and a jar on it. The Sanchi reliefs show such wheels with many spokes."""
    g = h.g; r = .64; Y = .74; za = r; [cart_wheel(h, at(0, s_ * (Y + .06), za, roll=90, turn=0), r) for s_ in (1, -1)]; h.beam((0, -Y - .26, za), (0, Y + .26, za), .085, .10, WOOD[2]); h.beam((0, -.55, za + .09), (0, .55, za + .09), .14, .10, WOOD[0]); [h.tube([(0, s_ * (Y + .245), za - .10), (0, s_ * (Y + .245), za + .11)], .012, 'iron', '#333333', 7) for s_ in (1, -1)]; z = za + .18
    end = V3(3.05, 0, .98)
    for s_ in (1, -1): h.beam((-1.25, s_ * .52, z), (.95, s_ * .42, z), .075, .09, WOOD[1]); h.beam((.90, s_ * .42, z), end + [0, s_ * .035, 0], .07, .08, WOOD[1], taper=.8)
    for x in np.linspace(-1.2, 1.0, 5): h.beam((x, -.66, z + .065), (x, .66, z + .065), .06, .05)
    for i in range(8): y = -.60 + i * .171; h.beam((-1.28 + g.normal() * .02, y, z + .105), (1.08 + g.normal() * .02, y, z + .105), .162, .03)
    for s_ in (1, -1):
        for x in np.linspace(-1.15, .95, 7): h.tube([(x, s_ * .64, z + .03), (x + .01, s_ * .70, z + .62)], .017, 'straw', '#8f7a50', 8)
        for q in (.24, .42, .58): h.tube([(-1.32, s_ * (.645 + .055 * q / .6), z + q), (-.1, s_ * (.652 + .055 * q / .6), z + q + .01), (1.12, s_ * (.645 + .055 * q / .6), z + q)], .016, 'straw', '#a08a58', 8)
    h.beam((3.0, -.72, 1.06), (3.0, .72, 1.06), .085, .085, WOOD[3]); lash(h, (3.0, 0, 1.03), (1, 0, .0), .075, turns=6); [h.tube([(3.0 + .0, y, 1.10), (3.0, y, .78)], .013, 'straw', '#8f7a50', 7) for y in (-.62, -.26, .26, .62)]; [cord(h, (3.0, s_ * .62, .80), (3.0, s_ * .26, .80), .10, .008) for s_ in (1, -1)]
    h.tube([(2.62, .02, -.05), (2.66, 0, .86)], .032, 'bark', '#5d4a37', 9, wob=.01); [h.tube([(2.655, 0, .80), (2.66, s_ * .055, .90), (2.66, s_ * .085, 1.0)], .022, 'bark', '#5d4a37', 7) for s_ in (1, -1)]
    C = []
    for i in range(300 if h.far else 2600): p = V3(g.uniform(-1.15, .25), g.normal() * .28, 0); top = .40 * (1 - (p[1] / .62) ** 2) * sm(.35, -.1, p[0]) * sm(-1.4, -1.0, p[0]); p[2] = z + .13 + max(top, 0) * g.rand() ** .35; d = unit(g.normal(size=3) * [1.5, 1., .28]); q = g.uniform(.14, .30) * (1.4 if h.far else 1); w = np.cross(d, unit(g.normal(size=3))) * (.0035 if not h.far else .012); C.append((p - d * q / 2 - w, p - d * q / 2 + w, p + d * q / 2 + w + [0, 0, -.03], p + d * q / 2 - w + [0, 0, -.03]))
    k = len(C); h.cards(np.array(C), [(0, 1, 2, 3)], 'straw', lin('#bd9c55') * g.uniform(.6, 1.25, (k, 1))); h.blob(at(-.45, 0, z + .20), (.68, .50, .30), 'dark', '#6b5228', (16, 10)); sack(h, at(.62, .22, z + .12, 80)); sack(h, at(.66, -.28, z + .12, 95)); sack(h, at(.64, -.02, z + .36, 88)); return h
def sack(h, M, col='#b79f74'):
    """A full sack, tied at the neck."""
    g = h.g; n, m = (10, 8) if h.far else (30, 26); a = np.arange(n) * 2 * math.pi / n; t = np.linspace(0, 1, m); r = np.interp(t, [0, .04, .12, .45, .75, .88, .93, 1.], [.002, .12, .165, .18, .135, .045, .038, .075]); x = np.interp(t, [0, 1], [-.36, .40]); A, T = np.meshgrid(a, t); rr = r[:, None] * (1 + .10 * np.cos(9 * A + 2) * sm(.6, .9, T) + .16 * (speck(np.stack([np.cos(A), np.sin(A), 4 * T + g.rand() * 9], -1), 1.7) - .5)); V = np.stack([np.broadcast_to(x[:, None], A.shape), rr * np.cos(A) * 1.15, rr * np.sin(A) * .80], -1); V[..., 2] = np.maximum(V[..., 2], -.105) + .108; h.add(V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3], quads(m, n, True), 'cloth', col, col, np.stack([A * .17, T * .8, 0 * A + .4], -1).reshape(-1, 3)); h.far or h.tube(np.stack([np.full(14, .315), .05 * np.cos(np.linspace(0, 6.3, 14)), .108 + .036 * np.sin(np.linspace(0, 6.3, 14))], 1) @ M[:3, :3].T + M[:3, 3], .007, 'rope', '#8d7448', 6)
def lamp_post(h):
    """A post with an arm, a bowl of bronze on three chains with four small spouts: burnt out a moment ago."""
    g = h.g; h.beam((0, 0, -.2), (0, 0, 2.55), .13, .13, WOOD[0], up=(0, 1, 0)); h.lathe([(.10, 0), (.13, .03), (.145, .09), (.10, .15), (.09, .17), (.13, .19), (.13, .23), (.001, .24)], at(0, 0, 2.52), 'wood', WOOD[1], 24); h.beam((0, .1, 2.30), (0, -.68, 2.42), .07, .08, WOOD[1]); h.beam((0, -.04, 1.92), (0, -.42, 2.36), .05, .06, WOOD[2]); c = V3(0, -.62, 1.86); [h.tube([V3(0, -.62, 2.38), c + V3(.115 * math.cos(a), .115 * math.sin(a), .05)], .0045, 'brass', '#8a6a34', 5) for a in (.3, 2.4, 4.5)]; h.lathe([(.001, -.03), (.03, -.025), (.05, .0), (.11, .02), (.135, .055), (.138, .060), (.130, .058), (.10, .03), (.001, .022)], at(*c), 'brass', '#8f6a34', 36); h.lathe([(.112, .040), (.001, .040)], at(*c), 'water', '#1a130a', 24, 0, sub=0)
    for k in range(4): a = k * 1.5708 + .5; d = V3(math.cos(a), math.sin(a), 0); h.tube([c + d * .115 + [0, 0, .038], c + d * .165 + [0, 0, .052], c + d * .185 + [0, 0, .060]], [.022, .018, .010], 'brass', '#6b5028', 8); wick(h, c + d * .172 + [0, 0, .062], k == 1)
    return h
def wick(h, p, smoke=False):
    p = np.asarray(p); h.tube([p, p + [.004, 0, .010], p + [.010, .002, .015]], [.004, .0045, .002], 'dark', '#0c0a08', 5)
    if smoke and not h.far: t = np.linspace(0, 1, 70); f = h.g.uniform(0, 6, 3); hi = h.g.uniform(.35, .85); P = p + np.stack([.09 * t ** 1.5 * np.sin(9 * t + f[0]) + .16 * t * t, .07 * t ** 1.5 * np.sin(12 * t + f[1]), hi * t + .012], 1); h.tube(P, .0022 + .015 * t ** 1.6 * (1 + .4 * np.sin(17 * t + f[2])), 'smoke', '#d8cfc4', 10, False); h.L[-1][6] = np.repeat(1 - t, 10)
def lamps(h):
    """Small lamps of clay on a plank by the door, black at the lip."""
    g = h.g; h.beam((-.55, 0, .30), (.55, 0, .30), .20, .05); [h.beam((x, 0, -.02), (x, 0, .28), .12, .08, up=(0, 1, 0)) for x in (-.42, .42)]
    for i in range(6): x = -.45 + i * .18; pot(h, at(x, g.normal() * .02, .326), 'lamp', 1.25, 'clay', bands=()); q = V3(x + .0, h.L[-1][0][:, 1].min() - .010, .326 + .040); V = h.L[-1][0]; k = np.exp(-((V[:, 0] - x) / .016) ** 2) * sm(q[1] + .055, q[1] + .015, V[:, 1]); V[:, 1] -= .020 * k; V[:, 2] += .006 * k; c = h.L[-1][3]; h.L[-1][3] = c * (1 - .85 * k[:, None]); wick(h, q + [0, .012, .0], i in (1, 4))
    return h
def washing(h):
    """Three long cloths on a line between two posts, wrung out and still heavy."""
    g = h.g; L = 4.6; [bamboo(h, (s_ * L / 2, 0, -.15), (s_ * L / 2 + s_ * .06, 0, 2.25), .034) for s_ in (1, -1)]; line = lambda x: 2.10 - .16 * (1 - (2 * x / L) ** 2); t = np.linspace(-L / 2, L / 2, 40); h.tube(np.stack([t, 0 * t, line(t)], 1), .006, 'rope', '#a08a60', 6); x = -L / 2 + .25
    for i in range(3):
        w, long = g.uniform(1.0, 1.35), g.uniform(1.15, 1.5); n, m = (14, 10) if h.far else (34, 34); U, S = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'); P = np.stack([x + U * w, .02 * np.sin(U * 40) * S, line(x + U * w) - S * long], -1); pins = [(a * m, x + (U[a, 0] - .5) * w * .90 + .5 * w, 0., line(x + U[a, 0] * w) + .004) for a in range(0, n, 1)]; k = g.randint(8); Q = hung(('wash', i, h.far, round(w, 3), round(long, 3)), P, pins, .22, (.2, 1.5, .0), 2.0, 1 if h.far else 2, .02); h.sheet(Q, DYES[k], DYES[(k + 4) % 8], g.randint(1, 5), size=(w, long)); x += w + .14
        if x > L / 2 - .9: break
    return h


# ------------------------------------------------------------------ animals
def village():
    """The bullock of the village film; its module reads the command line, so that is lent to it for a moment."""
    k = list(sys.argv); sys.argv = ['x', 'draw', '.', '0']; import opening_village as VI; sys.argv = k; return VI
def coat():
    import inspect
    VI = village(); q = inspect.getsource(VI.coat_).replace("attr('rest')", "attr('g')").replace("attr('wet', False)", "attr('p', False)"); sp = dict(VI.__dict__); exec(q, sp); return sp['coat_']()
LIE = {}
def horn_of(G, F, poll):
    """The horns are pieces of their own: those that reach farthest from the poll, upwards."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    E = np.concatenate([np.stack([f[:, i], f[:, (i + 1) % f.shape[1]]], 1) for f in F for i in range(f.shape[1])]); n = len(G); _, c = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), False); m = np.zeros(n, bool); size = np.bincount(c)
    for k in np.flatnonzero(size < size.max()): q = c == k; m |= q & (G[q, 2].max() > poll[2] + .18)
    return m
def rest(v):
    """The weight lies on the ground: the body sinks and is pressed flat where it touches."""
    v = np.array(v, float); z = v[:, 2] - .080; k = .016; v[:, 2] = k * np.logaddexp(0, z / k) - k * .02; low = np.exp(-np.maximum(v[:, 2], 0) / .05); v[:, 1] *= 1 + .05 * low; return v
def lying(pose, far, jaw=None):
    """The bullock at rest on its breast, legs folded, as moves_beasts.py knows it: points, faces, colour, wet places."""
    import bpy
    if (pose, far, jaw) in LIE: return LIE[pose, far, jaw]
    VI = village(); B_ = VI.beasts_(); L_ = B_.moves_beasts.L_; out = [30, -58, 66, 80, 88]; hind = dict(RL=[42, -68, 70, 74, ][:4], RR=[56, -74, 72, 78]); L0 = L_; L_ = lambda **k: L0(**{**hind, 'spread': (3, 5, 26, -20), 'roll': 7, **k}); item = (L_(FR=out, jaw=(9, 5)), L_(FL=[26, -60, 66, 78, 86], side=-58, neck=10, jaw=(-8, 9)), L_(side=34, neck=20, ears=(40, 0)), L_(FL=out, side=-24, neck=2, head=-12, ears=(20, 20)))[pose]; item = item if jaw is None else {**item, 'jaw': jaw}; stuff = Mat('none').m; b = VI.Beast('ox', VI.OX_H, lambda t: item, lambda t: (0, 0, 0), stuff); v = b.at(0); H = np.array(b.B.HU); S, B = b.S, b.B; ropes = []
    for a, ax, r, near, th, col in (((.395, 0, .80), (.62, 0, .30), .013, None, .022, '#9c3b22'), (B.onhead(S['headlen'] * .66, -.03), H, .0075, .2, .012, '#a08a60'), (B.onhead(.02, -.06), H * .55 - np.array(B.HN) * .75, .0075, .24, .014, '#a08a60')):
        q = VI.Rope(b, a, ax, r, stuff, col, near=near, thick=th); ropes.append((q.line(rest(v)[q.i]), r, col)); bpy.data.objects.remove(q.m.o)
    me = b.m.o.data; o = b.m.o; o.shape_key_clear(); me.vertices.foreach_set('co', np.asarray(rest(v), np.float32).ravel()); me.update()
    if far: o.modifiers.clear(); d = o.modifiers.new('less', 'DECIMATE'); d.ratio = min(1., 2600 / len(me.polygons))
    else: o.modifiers[0].levels = 1
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh(); n = len(m.vertices); get = lambda a, k, f: (lambda x: (a.foreach_get(f, x), x.reshape(-1, k) if k > 1 else x)[1])(np.empty(len(a) * k, np.float32)); V = get(m.vertices, 3, 'co'); G = get(m.attributes['rest'].data, 3, 'vector'); C = get(m.attributes['c'].data, 4, 'color')[:, :3]; Wt = get(m.attributes['wet'].data, 1, 'value'); by = {}; [by.setdefault(len(p.vertices), []).append(tuple(p.vertices)) for p in m.polygons]; F = [np.array(f) for k, f in by.items() if k in (3, 4)]; ev.to_mesh_clear(); bpy.data.objects.remove(o); poll = np.array((S['poll'][0], 0, S['poll'][1])) * VI.OX_H; LIE[pose, far, jaw] = V, F, C, G, Wt, ropes, poll, horn_of(G, F, poll); return LIE[pose, far, jaw]
HORNS = (('#9c2f22', '#d9a23a'), ('#2f4668', '#c98a2e'), ('#b9572b', '#e2d6ba'), ('#4a5a34', '#c98a2e'))
def ox(h, seed=0, jaw=None):
    """Calm, well fed, at rest and tied to nothing; horns painted, with tips of brass; a cotton cord with a bell. Every seed another beast: posture, side, tone, colours."""
    V, F, C, G, Wt, ropes, poll, horn = lying(seed % 4, h.far, jaw); tone = ((.84, .82, .78), (.62, .57, .52), (.90, .84, .74), (.70, .60, .50))[seed % 4]; mir = np.array([1, -1 if seed % 2 else 1, 1.]); r = np.linalg.norm(G - poll, axis=1); u = r / max(r[horn].max(), 1e-6); c1, c2 = (lin(q) for q in HORNS[seed % 4]); band = np.exp(-((u - .42) / .035) ** 4) + np.exp(-((u - .56) / .02) ** 4) + np.exp(-((u - .30) / .02) ** 4); q = np.clip(band, 0, 1)[:, None]; C = np.where(horn[:, None], (c1 * (1 - q) + c2 * q), C * tone); tips = []
    for e in (1, -1):
        i = np.flatnonzero(horn & (np.sign(G[:, 1]) == e)); j = i[np.argmax(r[i])]; n = i[(r[i] > r[j] - .09) & (r[i] < r[j] - .05)]; tips.append((V[j], V[n].mean(0)))
    V = V * mir
    for f in F: h.add(V, f[:, ::-1] if seed % 2 else f, 'coat', C, g=G, p=Wt, vary=0.)
    for a, b in tips: a, b = a * mir, b * mir; d = unit(a - b); h.tube([b + d * .01, b + d * .03, a + d * .004, a + d * .018], [.0185, .0175, .0085, .002], 'brass', '#b8863c', 10); h.blob(at(*(a + d * .022)), (.0095,) * 3, 'brass', '#b8863c', (9, 7))
    for P, r_, col in ropes: P = P * mir; h.tube(np.r_[P, P[:2]], r_ * (1.8 if h.far else 1.) , 'rope', HORNS[seed % 4][0] if r_ > .01 else col, 8, False)
    P = ropes[0][0] * mir; p = P[np.argmin(P[:, 2])]; h.far or h.lathe([(.012, .0), (.020, .004), (.034, -.012), (.040, -.050), (.046, -.085), (.050, -.092), (.040, -.086), (.030, -.05)], at(*(p + [.045, 0, .045]), tip=-28), 'brass', '#b08a3c', 24, sub=0); return h


class Chewer:
    """An ox at rest that chews the cud: the jaw goes down, to one side and up, a little more than once a second, with a pause now and then. to(k) for every picture; .o is the object to place. Near version only."""
    def __init__(s, seed, mats, fps=24.):
        from opening_film import Mover
        s.fps, g = fps, np.random.RandomState(seed + 40); s.beat, s.ph, s.side = g.uniform(1.05, 1.3), g.rand(), (1, -1)[seed % 2]; H = [ox(Heap(seed), seed, j) for j in ((0, 0), (9, 0), (0, 9 * s.side))]; W = [np.concatenate([e[0] for e in h.L]) for h in H]
        if len({w.shape for w in W}) > 1: raise ValueError('the three jaws have not the same points')
        s.A, s.B, s.C = W[0], W[1] - W[0], W[2] - W[0]; s.o = H[0].mesh('chewer', mats); s.m = Mover(s.o)
    def at(s, k): t = k / s.fps * s.beat + s.ph; u = 6.2832 * (t % 1); on = 1 - sm(8.2, 8.7, t % 10) * sm(10., 9.5, t % 10); return s.A + on * (.5 - .5 * math.cos(u)) * s.B + on * max(math.sin(u - .9), 0.) * s.C
    def to(s, k): s.m.to(s.at(k), s.at(k + 1))


GREY, PALE, DARK = lin('#6d7480'), lin('#a3a9b0'), lin('#23262c')
class Pigeon:
    """A rock pigeon: slate grey, two dark bars on the wing, green and violet on the neck, red feet. stand(bow): on the ground; fly(phase): on the wing. x is forward."""
    kept = {}
    def __init__(s, seed=0, far=False): s.g, s.far, s.seed = np.random.RandomState(seed), far, seed; s.tone = (1., .72, 1.35, 1.)[seed % 4]
    def colour(s, P, wing=False):
        x, y, z = P.T; c = np.repeat(GREY[None], len(P), 0); nk = sm(.035, .062, x + .55 * (z - .12))[:, None]; ir = speck(P, 60.)[:, None]; c = c * (1 - nk) + (lin('#2c4a44') * ir + lin('#54405a') * (1 - ir)) * nk; hd = sm(.178, .186, z)[:, None]; c = c * (1 - hd) + GREY * .72 * hd
        if wing: w = sm(.030, .040, np.abs(y))[:, None] * (x < .05)[:, None]; c = c * (1 - w) + PALE * w; [c.__setitem__(slice(None), c * (1 - (k := (np.exp(-((x + .7 * (z - .1) - q) / .0065) ** 4) * w[:, 0])[:, None])) + DARK * k) for q in (-.040, -.068)]
        t = sm(-.135, -.150, x)[:, None]; return (c * (1 - t) + DARK * t) * s.tone
    def body(s, flying):
        key = (flying, s.far)
        if key not in s.kept:
            z0 = .115; cell = .0095 if s.far else .0036
            def f(P):
                b = smin(egg(P, (0, 0, z0), (.088, .046, .048), 0 if flying else -22), egg(P, (.045, 0, z0 + (.0 if flying else .012)), (.050, .042, .044)), .03)
                if flying: b = smin(b, cone(P, (.075, 0, z0 + .006), (.118, 0, z0 + .018), .032, .019), .03); b = smin(b, egg(P, (.130, 0, z0 + .022), (.023, .0165, .0175)), .012)
                else: b = smin(b, cone(P, (.058, 0, z0 + .030), (.078, 0, z0 + .068), .033, .0185), .03); b = smin(b, egg(P, (.087, 0, z0 + .080), (.022, .0165, .0175)), .012); b = smin(b, smin(egg(P, (-.030, .040, z0 + .000), (.088, .012, .034), -14), egg(P, (-.030, -.040, z0 + .000), (.088, .012, .034), -14), .001), .010)
                return b
            V, F = OA.solid(f, V3(-.14, -.075, .035), V3(.165, .075, .235), cell); s.kept[key] = np.asarray(V, float), np.asarray(F)
        return s.kept[key]
    def coatf(s, V, F, C, n=1500):
        """Feathers like tiles, from the beak to the tail."""
        g = np.random.RandomState(5); k = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); ar = np.linalg.norm(k, axis=1); i = g.choice(len(F), n, p=ar / ar.sum()); c = V[F[i]].mean(1); N = k[i] / ar[i][:, None]; N *= np.sign((N * (c - [.0, 0, .115])).sum(1))[:, None]; hd = sm(.07, .10, c[:, 0]); ok = c[:, 0] < .115; c, N, hd, i = c[ok], N[ok], hd[ok], i[ok]; d = V3(-1, 0, -.12) + g.normal(size=c.shape) * .10; d = unit(d - N * (d * N).sum(1)[:, None]); ln = (.021 - .012 * hd) * g.uniform(.8, 1.15, len(c)); P, f = blades(c + N * .0004, unit(d + N * .05), N, ln, ln * .62, sag=0., fold=-.22, n=3, shape=.5); col = C[F[i, 0]] * g.uniform(.84, 1.16, (len(c), 1)); return P, f, np.repeat(col[:, None], P.shape[1], 1) * np.repeat([.88, 1., 1.08], 3)[None, :, None]
    def tail(s, spread, z0, up=0.):
        n = 5 if s.far else 11; a = np.linspace(-1, 1, n); d = np.stack([-np.cos(a * spread), np.sin(a * spread), np.full(n, up)], 1); P, f = blades(np.stack([np.full(n, -.075), a * .012, z0 - .004 * abs(a)], 1), d, np.tile(V3(0, 0, 1.), (n, 1)), .115 - .008 * abs(a), .022, sag=.0, fold=-.1, n=5, shape=.45); C = np.repeat((GREY * 1.1)[None], P[0].size // 3, 0) * np.interp(np.repeat(np.linspace(0, 1, 5), 3), [.6, .72, .92, 1.], [1, .25, .25, .8])[:, None] * s.tone; return P, f, np.repeat(C[None], n, 0)
    def head_bits(s, h, c):
        c = np.asarray(c, float); h.tube([c + [.018, 0, -.001], c + [.029, 0, -.0045], c + [.036, 0, -.009]], [.0052, .0032, .0008], 'dark', '#2b2723', 7); h.blob(at(*(c + [.0215, 0, .0025])), (.0050, .0042, .0028), 'petal', '#cfc8c0', (7, 5)); [(h.blob(at(*(c + [.006, e * .0142, .003])), (.0052, .0028, .0052), 'fruit', '#c8641e', (8, 6)), h.blob(at(*(c + [.0068, e * .0162, .003])), (.0027, .0015, .0027), 'black', '#060606', (7, 5))) for e in (1, -1)]
    def stand(s, bow=0.):
        """bow 0 upright, 1 at a grain on the ground."""
        h = Heap(s.seed, s.far); V, F = s.body(False); C = s.colour(V, True); h.add(V, F, 'feather', C, vary=0.); s.far or h.cards(*(lambda q: (q[0], q[1], 'feather', q[2]))(s.coatf(V, F, C, 3000))); h.cards(*(lambda q: (q[0], q[1], 'feather', q[2]))(s.tail(.10, .100, -.24)))
        for e in (1, -1):          # the long feathers of the folded wing cross over the tail
            n = 3 if s.far else 6; k = np.arange(n); P, f = blades(np.stack([-.045 - .008 * k, np.full(n, e * .046) - e * .003 * k, .122 - .005 * k], 1), np.tile(V3(-1, -e * .28, -.24), (n, 1)), np.tile(V3(0, e * .8, .6), (n, 1)), .098, .020, sag=0., fold=-.1, n=4, shape=.6); h.cards(P, f, 'feather', np.repeat((GREY * .45 * s.tone)[None], n, 0))
        s.head_bits(h, (.087, 0, .195)); a = R(44 * bow); hip = V3(-.01, 0, .10); nb = V3(.055, 0, .14)
        def tip(V, bow):          # the whole bird tips over its legs, the neck reaches down
            a = R(44 * bow); w = (sm(.045, .085, V[:, 0]) * sm(.13, .165, V[:, 2]))[:, None]; b = R(58 * bow) * w[:, 0]; d = V - nb; W = nb + np.stack([d[:, 0] * np.cos(b) + d[:, 2] * np.sin(b), d[:, 1], -d[:, 0] * np.sin(b) + d[:, 2] * np.cos(b)], 1) * (1 + .22 * bow * w); d = W - hip; return hip + np.stack([d[:, 0] * math.cos(a) + d[:, 2] * math.sin(a), d[:, 1], -d[:, 0] * math.sin(a) + d[:, 2] * math.cos(a)], 1)
        while bow > .05 and tip(np.array([(.123, 0, .186), (.100, 0, .182), (.087, 0, .178)]), bow)[:, 2].min() < .006: bow -= .02
        for q in h.L: q[0] = tip(q[0], bow)
        for e in (1, -1):
            foot = V3(.012 + .018 * e * (s.seed % 2), e * .024, .004); h.tube([(-.012, e * .022, .082), (-.018, e * .023, .045), foot], [.011, .0042, .0036], 'fruit', '#a8483c', 7); [h.tube([foot, foot + [x * .5, y * .5, .002], foot + [x, y, -.002]], [.0032, .0028, .001], 'fruit', '#a8483c', 5) for x, y in ((.034, 0), (.028, .017), (.028, -.017), (-.018, 0))]
        return h
    def fly(s, ph, fold=0.):
        """ph 0..1: one beat; the wing comes down spread and goes up a little folded."""
        h = Heap(s.seed, s.far); V, F = s.body(True); C = s.colour(V); h.add(V, F, 'feather', C, vary=0., g=V); s.far or h.cards(*(lambda q: (q[0], q[1], 'feather', q[2]))(s.coatf(V, F, C, 1500)), g=None); h.cards(*(lambda q: (q[0], q[1], 'feather', q[2]))(s.tail(.42, .112, .05))); s.head_bits(h, (.130, 0, .137)); w = 2 * math.pi * ph; a = R(6 + 52 * math.cos(w)); b = a - R(26 * math.sin(w) + 8); half = .5 - .5 * math.sin(w); up = .28 * max(0., -math.sin(w))
        for e in (1, -1):
            ax = lambda q: V3(0, e * math.cos(q), math.sin(q)); S = V3(.030, e * .030, .135); E = S + ax(a) * .080 + [-.018, 0, 0]; H = E + ax(a * .6 + b * .4) * .085 * (1 - up * .3) + [.022, 0, 0]; T = H + ax(b) * .060 * (1 - up * .3) + [-.006 - .04 * up, 0, 0]; h.tube([S, E, H, T], [.015, .011, .007, .003], 'feather', PALE * .95 * s.tone, 8); n1, n2 = (5, 5) if s.far else (10, 11); t = np.linspace(0, 1, n1)[:, None]; root = H + (T - H) * t; fan = np.linspace(R(12), R(76), n1); out = ax(b); d = -V3(1, 0, 0) * np.cos(fan)[:, None] + out * (np.sin(fan) * (1 - .35 * up))[:, None]; N = np.cross(out, (1., 0, 0)) * (-e); P, f = blades(root, d, np.tile(N, (n1, 1)), np.linspace(.115, .175, n1), .026 * (2 if s.far else 1), sag=-.05 * math.sin(w), fold=-.12, n=5, shape=.5); tip = np.interp(np.repeat(np.linspace(0, 1, 5), 3), [0, .6, 1.], [1., .8, .35]); h.cards(P, f, 'feather', PALE * s.tone * tip[None, :, None] * np.ones((n1, 1, 3)))
            t = np.linspace(.12, 1, n2)[:, None]; root = np.where(t < .5, S + (E - S) * t * 2, E + (H - E) * (t * 2 - 1)); d = np.tile(V3(-1, e * .10, -.02), (n2, 1)); N = np.cross(ax(a), (1., 0, 0)) * (-e); P, f = blades(root, d, np.tile(N, (n2, 1)), .112, .030 * (2 if s.far else 1), sag=.02, fold=-.1, n=6, shape=.42); bar = np.interp(np.repeat(np.linspace(0, 1, 6), 3), [.5, .6, .75, .8, .95, 1.], [1, .22, .22, .9, .9, .5]); h.cards(P, f, 'feather', PALE * s.tone * bar[None, :, None] * np.ones((n2, 1, 3)))
            for row, (l, z) in enumerate(((.070, .003), (.042, .005))): P, f = blades(root + N * z, d, np.tile(N, (n2, 1)), l, .030 * (2 if s.far else 1), sag=.0, fold=-.1, n=3, shape=.5); h.cards(P, f, 'feather', np.repeat((PALE * s.tone * (.95, 1.08)[row])[None], n2, 0))
        return h
class Flock:
    """Pigeons that pick grain in the street and fly up once, at picture k0; they leave to the side `way` (degrees). to(k) for every picture; far=True: light birds."""
    def __init__(s, n, where, mats, k0=30, way=60., seed=1, wide=1.6, far=False, ground=lambda x, y: 0.):
        import bpy
        from opening_film import Mover
        g = np.random.RandomState(seed); s.n, s.k0 = n, k0; r = np.sqrt(g.rand(n)) * wide; a = g.uniform(0, 6.283, n); s.P = np.stack([where[0] + r * np.cos(a), where[1] + r * np.sin(a), 0 * a], 1); s.P[:, 2] = [ground(x, y) for x, y, _ in s.P]; s.a = g.uniform(0, 360, n); s.late = r / wide * 5 + g.uniform(0, 5, n); s.beat = g.uniform(6.5, 8., n); s.ph = g.rand(n); s.way = np.radians(way + g.normal(size=n) * 16); s.v = g.uniform(.85, 1.15, n); s.el = g.uniform(.75, 1.1, n); B = [Pigeon(i, far) for i in range(n)]; q = [B[i].stand((0, .55, 1.)[i % 3]).mesh('pigeon', mats) for i in range(min(n, 6))]; s.down = []
        for i in range(n): o = q[i] if i < 6 else bpy.data.objects.new('pigeon', q[i % 6].data); i < 6 or bpy.context.scene.collection.objects.link(o); o.location = s.P[i]; o.rotation_euler = (0, 0, np.radians(s.a[i])); s.down.append(o)
        m = 12; h = [np.concatenate([e[0] for e in Pigeon(0, far).fly(j / m).L]) for j in range(m)]; s.W = np.array(h); all_ = Heap(0); [all_.join(B[i].fly(0.)) for i in range(n)]; s.o = all_.mesh('pigeons', mats); s.m = Mover(s.o)
    def at(s, k):
        out = []
        for i in range(s.n):
            t = (k - s.k0 - s.late[i]) / 24
            if t < 0: out.append(s.W[0] * 0 + [0, 0, -50.]); continue
            u = (t * s.beat[i] + s.ph[i]) % 1 * 12; j = int(u); W = s.W[j % 12] * (1 - u + j) + s.W[(j + 1) % 12] * (u - j); q = sm(0, .8, t); h = np.radians(s.a[i]) + ((s.way[i] - np.radians(s.a[i]) + math.pi) % (2 * math.pi) - math.pi) * q; d = V3(math.cos(s.way[i]), math.sin(s.way[i]), 0); go = s.v[i] * (1.2 * t + 2.9 * max(t - .25, 0) ** 1.35); p = s.P[i] + d * go + [0, 0, s.el[i] * (2.4 * t - .5 * t * t * (t < 2.4) if t < 2.4 else 2.88)] + V3(-d[1], d[0], 0) * .35 * math.sin(1.7 * t + i); p[2] += .02 * math.cos(2 * math.pi * (u / 12)); M = at(*p, math.degrees(h), tip=-48 * (1 - sm(.1, 1.1, t)) - 8); out.append((W - [0, 0, .115]) @ M[:3, :3].T + M[:3, 3] + [0, 0, .115])
        return np.concatenate(out)
    def to(s, k):
        s.m.to(s.at(k), s.at(k + 1))
        for i, o in enumerate(s.down): o.hide_render = o.hide_viewport = bool(k - s.k0 - s.late[i] >= 0)


# ------------------------------------------------------------------ the royal boats
def boat(h, kind=0):
    """A long pleasure boat of teak, tied up: lapped strakes, gilded rail, a light pavilion of wood and cloth. kind 0: the bow a peacock's neck; kind 1: a lotus bud. Boats with the head of an animal are on the gateway of Sanchi; the peacock is ours."""
    g = h.g; L, B = 7.2, 1.18; ns = 15 if h.far else 72; X = np.linspace(-L, L, ns); u = X / L; half = B * np.maximum(1 - np.abs(u) ** 2.6, .0) ** .8 + .045; keel = -.42 + 1.25 * np.abs(u) ** 5; sheer = .62 + .95 * np.abs(u) ** 3.2; K = 5 if h.far else 8
    def skin(t, off=0.):      # t 0 keel .. 1 gunwale
        w = np.sin(t * math.pi / 2) ** .62; return np.stack([X, (half + off) * w, keel + (sheer - keel) * (1 - np.cos(t * math.pi / 2)) ** .85 - off * .3], 1)
    for e in (1, -1):
        for k in range(K):
            a, b = skin(k / K, .0), skin((k + 1.06) / K if k < K - 1 else 1., .020); q = np.stack([a + [0, .022, 0], b], 1); q = np.concatenate([a[:, None] + [0, .0, 0], q], 1); q[..., 1] *= e; q[:, 0] += [0, -e * .02, 0]; col = lin(WOOD[k % 3]) * .85 if k != K - 1 else lin('#8a2f22'); G = np.stack([q[..., 2], q[..., 1], np.repeat(X[:, None], 3, 1)], -1).reshape(-1, 3) + g.uniform(0, 20, 3); h.add(q, quads(ns, 3), 'wood', col, g=G, smooth=False)
        i = skin(.985, -.045); i[:, 1] = np.maximum(i[:, 1], .01) * e; lo = skin(.45, -.05); lo[:, 1] = np.maximum(lo[:, 1], .01) * e; h.add(np.stack([i, lo], 1), quads(ns, 2), 'wood', WOOD[3]); top = skin(1.); top[:, 1] *= e; h.tube(top + [0, 0, .02], .040, 'gold', '#c08a34', 8, False); q = skin((K - 1) / K, .03); q[:, 1] *= e; h.tube(q, .016, 'gold', '#c08a34', 6, False)
        if not h.far:
            for x in np.linspace(-L * .80, L * .80, 34): z = np.interp(x, X, sheer) - .115; y = e * (np.interp(x, X, half) + .018); h.blob(at(x, y, z), (.052, .008, .052), 'gold', '#b07c2c', (14, 7)); [h.blob(at(x + .040 * math.cos(q), y + e * .004, z + .040 * math.sin(q)), (.017, .010, .017), 'gold', '#d09a40', (7, 5)) for q in np.arange(8) * math.pi / 4]; h.blob(at(x, y + e * .006, z), (.017, .010, .017), 'gold', '#e0b050', (8, 5))          # round lotus rosettes, never a cross
    for x in np.linspace(-5.4, 5.4, 12 if h.far else 46): w = np.interp(x, X, half) - .05; h.box(x - .115, x + .115, -w, w, .22, .25, WOOD[h.g.randint(5)])
    for x in (-4.6, -3.7, -2.8, 2.8, 3.7, 4.6): w = np.interp(x, X, half) - .03; h.box(x - .14, x + .14, -w, w, .50, .55, WOOD[0])
    for x in (-4.15, -3.25, 3.25, 4.15):          # the oars lie shipped, blades out over the water
        for e in (1, -1): w = np.interp(x, X, half); z = np.interp(x, X, sheer); h.tube([(x - .1, e * .2, z + .02), (x, e * w, z + .08), (x + .45, e * (w + 1.75), z - .02)], [.020, .024, .018], 'wood', WOOD[4], 8); d = unit(V3(.45, e * 1.75, -.10)); p = V3(x + .45, e * (w + 1.75), z - .02); h.blob(at(*(p + d * .28), math.degrees(math.atan2(d[1], d[0])), tip=4), (.34, .085, .013), 'wood', '#8a2f22', (14, 8))
    h.tube([(-L * .80, .55, 1.75), (-L * .93, .72, .8), (-L * 1.04, .92, -.35)], .034, 'wood', WOOD[4], 9); h.blob(at(-L * 1.06, .95, -.52, 0, tip=66), (.50, .02, .15), 'wood', '#8a2f22', (14, 8))
    px = np.linspace(-1.75, 1.75, 4); hz = 2.35          # the pavilion
    h.box(-2.05, 2.05, -.98, .98, .60, .68, WOOD[1])
    for x in px:
        for e in (1, -1): h.lathe([(.070, 0), (.078, .03), (.055, .06), (.050, .75), (.046, 1.32), (.060, 1.34), (.098, 1.40), (.090, 1.47), (.050, 1.50), (.075, 1.52), (.075, 1.56), (.001, 1.565)], at(x, e * .90, .68), 'gold' if kind == 0 else 'wood', '#c08a34' if kind == 0 else '#8a2f22', 20)
    for e in (1, -1): h.beam((-2.1, e * .90, hz - .08), (2.1, e * .90, hz - .08), .10, .10, WOOD[0]); [h.beam((px[i], e * .93, .68 + q), (px[i + 1], e * .93, .68 + q), .035, .05, WOOD[2]) for i in (0, 2) for q in (.18, .34)]; [h.beam((px[i], e * .93, 1.15), (px[i + 1], e * .93, 1.15), .07, .06, '#8a2f22') for i in (0, 2)]
    n, m = (7, 11) if h.far else (40, 41); U, A = np.meshgrid(np.linspace(-2.45, 2.45, n), np.linspace(-1, 1, m), indexing='ij'); q = np.abs(A); y = 1.10 * np.sign(A) * np.sin(q * math.pi / 2) ** .85; z = hz + .74 * np.cos(q * math.pi / 2) ** .8 + .05 * np.exp(-(A / .06) ** 2) - .03 * np.abs(np.sin((U + 2.45) / 4.9 * 5 * math.pi)) ** .5 * 0 + .025 * np.cos((U / 1.1667 + .5) * 2 * math.pi); c, d = (('#8a2a22', '#d8a040'), ('#2f4668', '#e0cfa4'))[kind]; h.sheet(np.stack([U, y, z], -1), c, d, 2, size=(4.9, 3.1))
    for e in (1, -1): n2 = 12 if h.far else 90; U2, S2 = np.meshgrid(np.linspace(-2.45, 2.45, n2), np.linspace(0, 1, 5), indexing='ij'); h.sheet(np.stack([U2, e * (1.10 + .012 * np.sin(U2 * 31) * S2), hz + .025 * np.cos((U2 / 1.1667 + .5) * 2 * math.pi) * (1 - S2) - S2 * (.13 + .07 * np.abs(np.sin(U2 * 2.565 * 2)))], -1), d, c, 1, size=(4.9, .2)); h.tube([(-2.5, e * 1.10, hz + .0), (2.5, e * 1.10, hz + .0)], .018, 'gold', '#c08a34', 7)
    for x in (-1.75, .0, 1.75): h.lathe([(.05, 0), (.085, .04), (.09, .08), (.05, .12), (.03, .15), (.05, .18), (.02, .22), (.001, .27)], at(x, 0, hz + .76), 'gold', '#c99a3c', 18)
    h.blob(at(-.75, 0, .76), (.62, .52, .10), 'cloth', '#d9c9a4', (24, 12), lambda V: V / (np.abs(V) ** 5).sum(1, keepdims=True) ** .2 * [1, 1, 1.]); [h.blob(at(-1.30, y_, .97, 90, roll=90), (.30, .13, .13), 'cloth', q_, (18, 12)) for y_, q_ in ((-.0, '#7d2c3c'),)]; h.sheet(np.stack([*np.meshgrid(np.linspace(-.1, 1.5, 6), np.linspace(-.75, .75, 6), indexing='ij'), np.full((6, 6), .695)], -1), '#7d2c3c', '#d8a040', 2)
    p0 = V3(L - .15, 0, 1.42)
    if kind == 0:
        t = np.linspace(0, 1, 34); C = spline([p0 + [-.5, 0, -.45], p0, p0 + [.42, 0, .55], p0 + [.42, 0, 1.15], p0 + [.22, 0, 1.62], p0 + [.34, 0, 1.98], p0 + [.58, 0, 2.02]], 6); r = np.interp(np.linspace(0, 1, len(C)), [0, .2, .5, .72, .84, .94, 1.], [.20, .20, .15, .105, .10, .125, .085]); T = unit(np.gradient(C, axis=0)); h.tube(C, r, 'gold', '#c08a34', 20); e = C[-1]
        h.tube([e, e + [.14, 0, -.03], e + [.24, 0, -.10]], [.060, .034, .004], 'gold', '#8a5a24', 10); [h.blob(at(*(e + [-.05, s_ * .092, .045])), (.032, .016, .024), 'black', '#0c0c0c', (10, 7)) for s_ in (1, -1)]
        for i in range(5): a = R(70 + 14 * i); d = V3(math.cos(a), 0, math.sin(a)); b_ = e + [-.13, 0, .07]; h.tube([b_, b_ + d * .26], .007, 'gold', '#c08a34', 6); h.blob(at(*(b_ + d * .30)), (.026, .014, .036), 'gold', '#d8a848', (8, 6))
        if not h.far:      # scales of the neck: rows of small gilded and blue leaves
            for j in range(4, len(C) - 5): Q = frame(T[j], (0, 1, 0)); k = 13; a = (np.arange(k) + .5 * (j % 2)) * 2 * math.pi / k; N = np.outer(np.cos(a), Q[:, 0]) + np.outer(np.sin(a), Q[:, 1]); P, F = blades(C[j] + N * r[j], -T[j] + N * .16, N, .105, r[j] * .62, sag=0, fold=-.2, n=4, shape=.6); h.cards(P, F, 'gold' if j % 3 else 'black', np.repeat(lin('#c99a3c' if j % 3 else '#143a52')[None], k, 0))
        q0 = V3(-L + .35, 0, 1.30)          # the stern: the tail, closed feathers sweeping up and back
        for i in range(9 if h.far else 27): s_ = (i % 9 - 4) / 4; row = i // 9; ln = 2.0 - .42 * row - .25 * abs(s_); tt = np.linspace(0, 1, 9)[:, None]; end = q0 + V3(-.62 * ln, s_ * .52, .86 * ln); Pt = q0 + (end - q0) * tt + V3(-.30, 0, -.16) * np.sin(math.pi * tt) + V3(.10 * row, 0, 0); h.tube(Pt, np.linspace(.034, .016, 9), 'gold', '#a8772c', 6); a = np.degrees(math.atan2(.86, -.62)); M = at(*Pt[-1], 0, 1, tip=-a, roll=0); h.blob(M, (.150, .095, .018), 'gold', '#c99a3c', (16, 8)); h.blob(M @ at(.02, 0, .004), (.090, .060, .021), 'black', '#143a52', (12, 7)); h.blob(M @ at(.03, 0, .008), (.045, .034, .023), 'gold', '#d8a848', (10, 6))
    else:
        for q0, s_ in ((p0, 1), (V3(-L + .15, 0, 1.42), -1)): C = spline([q0 + [-.5 * s_, 0, -.45], q0, q0 + [.36 * s_, 0, .50], q0 + [.38 * s_, 0, .98]], 6); h.tube(C, np.linspace(.17, .075, len(C)), 'wood', '#8a2f22', 16); e = C[-1]; [h.tube([C[j], C[j] + (C[j + 1] - C[j]) * .5], np.interp(j, [0, len(C)], [.19, .085]), 'gold', '#c08a34', 16) for j in (5, 9, 13, 17)]; h.blob(at(*(e + [0, 0, .16])), (.115, .115, .23), 'gold', '#c08a34', (18, 14), lambda V: V * np.c_[(1 - .55 * sm(.1, 1, V[:, 2]))[:, None].repeat(2, 1), 1 + 0 * V[:, 0]]); a = np.arange(9) * 2 * math.pi / 9; N = np.stack([np.cos(a), np.sin(a), 0 * a], 1); P, F = blades(np.tile(e + [0, 0, .02], (9, 1)) + N * .05, N * .62 + [0, 0, 1.], -N, .30, .12, sag=0, fold=.25, n=6, shape=.8); h.cards(P, F, 'gold', np.repeat(lin('#d8a848')[None], 9, 0))
    cord(h, (L - .4, .3, 1.30), (L + 1.3, 2.3, .95), .22, .016); return h


# ------------------------------------------------------------------ plants
def colony(g, points, foot, high, step=.22, reach=1.5, kill=.42, lean=0., rounds=150):
    """A tree grown towards the light: boughs reach for free places in the crown until none is left. Returns nodes and parents."""
    from scipy.spatial import cKDTree
    P = [np.asarray(foot, float)]; par = [-1]; d = V3(lean, 0, 1.)
    while P[-1][2] < high: d = unit(d * .5 + V3(lean, 0, 1.) * .5 + g.normal(size=3) * [.09, .09, 0]); P.append(P[-1] + d * step); par.append(len(P) - 2)
    A = points.copy()
    for _ in range(rounds):
        T = cKDTree(np.array(P)); r, i = T.query(A); ok = r < (reach if len(P) > 60 else 9.); 
        if not ok.any(): break
        n0 = len(P); pull = {}
        for a, j in zip(A[ok], i[ok]): pull.setdefault(j, []).append(unit(a - P[j]))
        for j, v in pull.items(): q = unit(np.sum(v, 0) + g.normal(size=3) * .25 + [0, 0, .12]); P.append(P[j] + q * step); par.append(j)
        r, _ = cKDTree(np.array(P[n0:])).query(A); A = A[r > kill]
        if len(A) < 3: break
    return np.array(P), np.array(par)
def limbs(h, P, par, tip=.007, power=2.35, col='#6a5a48', seg=12, root=1.35, least=0.):
    """Boughs as thick as all they carry; returns the ends of the twigs with their direction."""
    n = len(P); w = np.zeros(n); kids = [[] for _ in range(n)]; [kids[p].append(i) for i, p in enumerate(par) if p >= 0]
    for i in range(n - 1, -1, -1): w[i] = max(w[i], tip ** power); par[i] >= 0 and w.__setitem__(par[i], w[par[i]] + w[i])
    r = w ** (1 / power); S = P.copy()
    for _ in range(2): S[1:] = np.where((np.array([len(k) for k in kids])[1:] > 0)[:, None], .5 * S[1:] + .25 * S[par[1:]] + .25 * np.array([S[max(k, key=lambda q: w[q])] if k else S[i] for i, k in enumerate(kids)])[1:], S[1:])
    todo = [0]; done = []
    while todo:
        i = todo.pop(); c = [par[i]] if par[i] >= 0 else []; c.append(i)
        while kids[c[-1]]: k = sorted(kids[c[-1]], key=lambda q: -w[q]); todo += k[1:]; c.append(k[0])
        rr = r[c].copy()
        if par[i] >= 0: rr[0] = min(rr[0], rr[1] * 1.25)
        else: z = S[c][:, 2]; rr = rr * (1 + (root - 1) * np.exp(-np.maximum(z, 0) / .35))
        if rr.max() > least and len(c) > 1: h.tube(S[c], rr, 'bark', col, seg if rr.max() > .06 else 7 if rr.max() > .02 else 4, cap=False, wob=.10 * rr.max() if rr.max() > .05 else 0)
    e = np.array([i for i in range(1, n) if r[i] < tip * 2.6]); return S[e], unit(S[e] - S[par[e]])
def crown(g, n, c, r, inner=.35, low=-.45):
    """Free places in an egg, more of them near its skin."""
    v = unit(g.normal(size=(n * 3, 3))); v = v[v[:, 2] > low][:n]; return np.asarray(c) + v * (inner + (1 - inner) * g.rand(len(v)) ** .45)[:, None] * r * (1 + .28 * (speck(v * 1.0 + g.uniform(0, 9), 1.6) - .5))[:, None]
def mango(h, k=1.):
    """A low dense dome of long dark leaves in whorls, young ones copper-coloured, fruit on long stalks."""
    g = h.g; pts = np.concatenate([crown(g, 1500, (0, 0, 4.6), V3(3.4, 3.4, 2.5), .2), *[crown(g, 260, (2. * math.cos(a), 2. * math.sin(a), g.uniform(3.4, 5.4)), V3(1.9, 1.9, 1.4)) for a in g.uniform(0, 6.28, 3)]]); P, par = colony(g, pts, (0, 0, -.2), 1.5, .22, 1.7, .34 if not h.far else .62, g.normal() * .12); E, D = limbs(h, P, par, .0085, 1.98, '#6a5d4e', least=.045 if h.far else 0.); m = 5 if h.far else 11; E = E if h.far else np.concatenate([E] + [E + g.normal(size=E.shape) * .19 for _ in range(2)]); D = np.resize(D, E.shape); n = len(E); young = g.rand(n) < .13; a = np.tile(np.arange(m) * 2.4, n) + np.repeat(g.uniform(0, 6, n), m); i = np.repeat(np.arange(n), m); X = unit(np.cross(D, g.normal(size=(n, 3)))); Y = np.cross(D, X); d = X[i] * np.cos(a)[:, None] + Y[i] * np.sin(a)[:, None] + D[i] * g.uniform(-.1, .7, (len(i), 1)) + [0, 0, -.15]; s_ = g.uniform(.13, .21, len(i)) * (1 - .25 * young[i]) * (2.2 if h.far else 1.); V, F = blades(E[i] - D[i] * g.uniform(0, .06, (len(i), 1)), d, np.tile(V3(0, 0, 1.), (len(i), 1)) + g.normal(size=(len(i), 3)) * .3, s_, s_ * .27, sag=.45, n=2 + (not h.far) * 2, shape=.85) if not h.far else flat(E[i], d, s_, s_ * .42); pal = np.array([lin(q) for q in ('#33491f', '#3f5626', '#2b3f1c', '#4d6330')]); C = np.where(young[i][:, None], lin('#8a4a2c') * .6 + lin('#8a8a3c') * .4, pal[g.randint(4, size=len(i))]) * g.uniform(.75, 1.25, (len(i), 1)); h.cards(V, F, 'leaf', C)
    if not h.far:
        for q in E[g.choice(n, 46, replace=False)]:
            if q[2] < 5.2: b = q - [0, 0, g.uniform(.25, .45)]; h.tube([q, (q + b) / 2 + g.normal(size=3) * .02, b], .0032, 'bark', '#6f6a3c', 4); [fruit(h, at(*(b + [.045 * e, g.normal() * .02, -.05]), g.uniform(0, 360), 1.15, 180), ('mango', 'greenmango')[g.randint(2)]) for e in ((0,), (-1, 1))[g.randint(2)]]
    return h
def flat(root, d, long, wide, up=None):
    """One plain lozenge for a leaf that is far away."""
    d = unit(d); s_ = unit(np.cross(d, (0.1, .2, 1.))) if up is None else unit(np.cross(d, up)); l, w = np.asarray(long)[:, None], np.asarray(wide)[:, None]; return np.stack([root, root + d * l * .45 + s_ * w * .5, root + d * l, root + d * l * .45 - s_ * w * .5], 1), np.array([(0, 1, 2, 3)])
def neem(h):
    """Tall and airy: feathered leaves of small curved leaflets that hang in tassels."""
    g = h.g; c = (g.normal() * .3, g.normal() * .3, 6.4); pts = np.concatenate([crown(g, 1300, c, V3(3.2, 3.2, 3.0), .2)] + [crown(g, 260, (2.1 * math.cos(a), 2.1 * math.sin(a), 5.2 + g.normal() * .5), V3(1.5, 1.5, 1.2)) for a in np.arange(3) * 2.1 + g.uniform(0, 6)]); P, par = colony(g, pts, (0, 0, -.2), 2.4, .24, 1.9, .36 if not h.far else .66, g.normal() * .12); E, D = limbs(h, P, par, .008, 2.0, '#574b3e', least=.045 if h.far else 0.); n = len(E); pal = np.array([lin(q) for q in ('#4a622a', '#5a7234', '#3e5524', '#728244')])
    if h.far: m = 6; i = np.repeat(np.arange(n), m)[::(2 if n < 700 else 3)]; d = g.normal(size=(len(i), 3)) + [0, 0, -.5] + D[i] * .5; s_ = g.uniform(.28, .46, len(i)); V, F = flat(E[i] + g.normal(size=(len(i), 3)) * .10, d, s_, s_ * .42); h.cards(V, F, 'leaf', pal[g.randint(4, size=len(i))] * g.uniform(.7, 1.2, (len(i), 1))); return h
    m = 9; i = np.repeat(np.arange(n), m); E = E + 0.; d = unit(g.normal(size=(len(i), 3)) + D[i] * .6 + [0, 0, .1]); ln = g.uniform(.26, .42, len(i)); k = 12; t = np.linspace(.16, 1, k // 2); root, dr, long, col = [], [], [], []; tone = pal[g.randint(4, size=len(i))] * g.uniform(.75, 1.2, (len(i), 1)); side = unit(np.cross(d, (.1, .1, 1.)))
    for q in t:
        m_ = E[i] + d * (ln * q)[:, None] - [0, 0, 1.] * (.42 * ln * q * q)[:, None]; T = unit(d - V3(0, 0, 1.) * .84 * q)
        for e in (1, -1): root.append(m_); dr.append(side * e + T * .75 - [0, 0, .25] + g.normal(size=d.shape) * .12); long.append(ln * .26 * (1.05 - .35 * q)); col.append(tone * g.uniform(.88, 1.12, (len(i), 1)))
    root, dr, long, col = np.concatenate(root), np.concatenate(dr), np.concatenate(long), np.concatenate(col); V, F = flat(root, dr, long * 1.15, long * .42); h.cards(V, F, 'leaf', col); return h
def banana(h, k=1., young=False):
    """A clump: smooth stems of leaf sheaths, broad leaves torn by the wind into strips, one bunch of fruit."""
    g = h.g; stems = 1 if young else 3
    for j in range(stems):
        a = j * 2.1 + g.uniform(0, 1); x, y = (0, 0) if j == 0 else (.55 * math.cos(a), .55 * math.sin(a)); hi = (g.uniform(2.3, 2.8) if j == 0 else g.uniform(1.1, 2.0)) * (.28 if young else 1) * k; q = g.normal(size=2) * .06; t = np.linspace(0, 1, 12); th = .115 * (hi / 2.5) ** .6; h.tube(np.stack([x + q[0] * t, y + q[1] * t, -.05 + (hi + .05) * t], 1), th * (1.15 - .55 * t) + .035 * np.exp(-t * 14), 'leaf', '#8a8a4c', 16, wob=.01)
        if not h.far: [h.sheet(np.stack([np.stack([x + q[0] * t_ + (th * (1.17 - .55 * t_) + .004) * np.cos(b + w), y + q[1] * t_ + (th * (1.17 - .55 * t_) + .004) * np.sin(b + w), 0 * w + hi * t_ + .10 * np.cos(w * 1.5)], -1) for t_ in np.linspace(.06 + .11 * i, .30 + .11 * i, 5)]), lin(('#8f7a4a', '#7a6238', '#87894a')[i % 3]), mat='leaf') for i in range(6) for b, w in ((i * 2.4, np.linspace(-1.1, 1.1, 8)),)]
        top = V3(x + q[0], y + q[1], hi); n = 8 if j == 0 else 6
        for i in range(n):
            az = i * 2.4 + a; el = R(np.interp(i, [0, n - 1], [80, 12]) + g.normal() * 5); ln = g.uniform(1.6, 2.1) * (hi / 2.5) ** .55; wd = ln * .27; out = V3(math.cos(az), math.sin(az), 0); m = 9 if h.far else 30; u = np.linspace(0, 1, m); d = out * math.cos(el) + [0, 0, math.sin(el)]; C = top + np.outer(u * ln, d) - np.outer(u ** 2.2 * ln * .62 * (.45 + math.cos(el)), (0, 0, 1)); T = unit(np.gradient(C, axis=0)); S = unit(np.cross(T, (0, 0, 1.))); N = np.cross(S, T); h.tube(C, np.linspace(.024, .005, m) * (hi / 2.5) ** .5, 'leaf', '#9aa058', 7); tone = lin(('#5c7a34', '#6d8a3e', '#4d6a2c', '#7f8f45')[g.randint(4)]) * g.uniform(.85, 1.15); w = wd * np.sin(math.pi * np.clip((u - .14) / .86, 0, 1) ** .72) ** .75; dry = i == n - 1 and not young; w = w * (.40 if dry else 1)
            for e in (1, -1):
                b = 0
                for s0 in range(int(.14 * m), m - 1):          # strips between the tears hang each for itself
                    if g.rand() < (.75 if dry else .28) or s0 == int(.14 * m): b = R(18 + g.normal() * 14) if not dry else R(-50 + g.normal() * 30)
                    q0 = np.linspace(0, 1, 3 if h.far else 6)[:, None]; P = [];
                    for c in (s0, s0 + 1 - .04): c0 = int(c); f = c - c0; o = C[c0] * (1 - f) + C[min(c0 + 1, m - 1)] * f; ww = w[c0] * (1 - f) + w[min(c0 + 1, m - 1)] * f; dr = S[c0] * e * math.cos(b) + N[c0] * math.sin(b) + T[c0] * .16; P.append(o + dr * ww * q0 - V3(0, 0, 1.) * ww * .55 * q0 ** 2)
                    h.add(np.array(P), quads(2, len(q0)), 'leaf', lin('#7a6238') * g.uniform(.6, 1.2) if dry else tone * (1.12 - .1 * (s0 % 2)), vary=.05)
        if j == 0 and not young: p = top + V3(math.cos(a + 1), math.sin(a + 1), 0) * .10; e = p + V3(math.cos(a + 1), math.sin(a + 1), -.55) * .42; h.tube(spline([p, p + V3(math.cos(a + 1), math.sin(a + 1), .5) * .22, e], 6), .022, 'leaf', '#7a7f42', 8); bunch(h, at(*e, g.uniform(0, 360), roll=180), 6, .85); f = e - [0, 0, .86]; h.tube([e - [0, 0, .7], f], .012, 'leaf', '#7a7f42', 7); h.blob(at(*(f - [0, 0, .08])), (.055, .055, .115), 'petal', '#5a2230', (14, 10), lambda V: V * (1 - .4 * sm(0, 1, -V[:, 2:])))
    return h
def palm(h):
    """The palmyra of the plain: a dark ringed column, a round head of stiff fans, dry ones below."""
    g = h.g; hi = g.uniform(7.5, 9.5); m = 14 if h.far else 110; t = np.linspace(0, 1, m); q = g.normal(size=2) * .35; C = np.stack([q[0] * t ** 2, q[1] * t ** 2, -.2 + (hi + .2) * t], 1); h.tube(C, .19 * (1 - .15 * t) + .10 * np.exp(-t * 16) + .010 * np.cos(np.arange(m) * 2.1), 'bark', '#4b433a', 18, cap=False); top = C[-1]; n = 16 if h.far else 38
    for i in range(n):
        az = i * 2.39996; el = R(np.interp(i, [0, n * .3, n * .7, n - 1], [82, 48, 5, -48]) + g.normal() * 5); d = V3(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)); ln = g.uniform(.95, 1.2); e = top + d * ln - [0, 0, .10 * math.cos(el)]; h.tube([top, top + d * ln * .5 + [0, 0, .02], e], [.036, .022, .018], 'leaf', '#8a8a4c' if i < n * .8 else '#8f7a4a', 6); s_ = unit(np.cross(d, (0, 0, 1.))); N = np.cross(s_, d); k = 13 if h.far else 40; a = np.linspace(-2.25, 2.25, k); dr = np.outer(np.cos(a), d) + np.outer(np.sin(a), s_) + N * (.16 * np.abs(np.sin(a)) + .05)[:, None]; L = g.uniform(.86, 1.04) * (.80 + .20 * np.cos(a * .8)) * np.ones(k); dry = i > n * .82; V, F = blades(np.tile(e, (k, 1)), dr, np.tile(N, (k, 1)), L, .105 * (2.4 if h.far else 1.), sag=.16 + .5 * dry, fold=.45, n=3 if h.far else 6, shape=.9); h.cards(V, F, 'leaf', (lin('#8f7a4c') if dry else lin(('#5a6c38', '#6a7a42', '#4d5f30')[i % 3])) * g.uniform(.85, 1.15, (k, 1)))
    for i in range(0 if h.far else 14): a = g.uniform(0, 6.28); h.blob(at(*(top + [.30 * math.cos(a), .30 * math.sin(a), -.18 - .16 * g.rand()])), (.075, .075, .070), 'fruit', '#2c2022', (12, 9), d='#5a4a2c')
    return h
def shrub(h, M, high, wide, n, leaf, tone, flower=None):
    """Soft stems with leaves in pairs."""
    g = h.g; F_, D_ = [], []
    for i in range(n // 3 if h.far else n):
        a = g.uniform(0, 6.28); o = math.sqrt(g.rand()) * wide; hz = high * g.uniform(.65, 1.05); C = spline([(0.02 * math.cos(a), .02 * math.sin(a), 0), (o * .35 * math.cos(a), o * .35 * math.sin(a), hz * .55), (o * math.cos(a), o * math.sin(a), hz)], 5) @ M[:3, :3].T + M[:3, 3]; h.tube(C, np.linspace(.006, .002, len(C)), 'bark', '#5f5a38', 5); m = 7 if h.far else 22; q = np.linspace(.2, 1, m); P = np.stack([np.interp(q * (len(C) - 1), np.arange(len(C)), C[:, k]) for k in range(3)], 1); T = unit(np.gradient(P, axis=0)); w = np.arange(m) * 2.4; X = unit(np.cross(T, (.3, 1, .1))); Y = np.cross(T, X); d = X * np.cos(w)[:, None] + Y * np.sin(w)[:, None] + T * .6; s_ = leaf * g.uniform(.7, 1.15, m) * (1.8 if h.far else 1); V, F = blades(P, d, np.tile(V3(0, 0, 1.), (m, 1)), s_, s_ * .45, n=3 if h.far else 4); h.cards(V, F, 'leaf', lin(tone) * g.uniform(.75, 1.25, (m, 1))); F_.append(C[-1]); D_.append(T[-1] + [0, 0, .4])
    if flower: F_ = np.array(F_); D_ = np.array(D_); blossoms(h, np.concatenate([F_ + g.normal(size=F_.shape) * .025 for _ in range(4)]), np.concatenate([D_ + g.normal(size=D_.shape) * .5 for _ in range(4)]), flower)
def plants(h):
    """Pots by a door: jasmine, a young banana, a croton-like leaf plant of the forest, a lily jar. (No tulsi: it is sacred.)"""
    g = h.g
    def tub(x, y, s_, kind='cook'): M = at(x, y, 0, g.uniform(0, 360)); pot(h, M, kind, s_); z = SHAPES[kind][5][1] * s_; h.lathe([(.105 * s_, z), (.001, z + .02)], M, 'dark', '#3d2c1c', 18, sub=0); return z
    z = tub(-.75, 0, 1.55); shrub(h, at(-.75, 0, z), .75, .34, 26, .055, '#4a6030', 'jasmine'); z = tub(-.10, -.12, 1.9); b = Heap(g.randint(999), h.far); banana(b, 1., True); h.join(b, at(-.10, -.12, z)); z = tub(.55, .02, 1.45); shrub(h, at(.55, .02, z), .55, .30, 16, .13, '#5a6a34'); pot(h, at(1.02, -.10, 0), 'jar', .9, water=.84); lily_in(h, (1.02, -.10, .28), .85); z = tub(-1.2, -.16, 1.05); shrub(h, at(-1.2, -.16, z), .36, .20, 14, .045, '#5f7238', 'champa'); return h


# ------------------------------------------------------------------ tracks in the ground
def print_ox(x, y):      # two halves of a cloven hoof, x forward; 0..1 inside
    a = np.hypot((x + .004) / .058, (np.abs(y) - .029) / .025); return sm(1.12, .80, a)
def print_elephant(x, y): return sm(1.06, .93, np.hypot(x / .22, y / .19))
def tracks(x, y, seed=0):
    """Two wheel ruts of a cart, the prints of its oxen between them, an elephant that came by. x along the street, metres, x 0..; returns height (metres, added to the ground) and darkness 0..1."""
    x, y = np.asarray(x, float), np.asarray(y, float); g = np.random.RandomState(900 + seed); z = np.zeros_like(x + y); k = z.copy(); way = lambda q, s_: .22 * np.sin(q * .33 + s_) + .08 * np.sin(q * .9 + 2 * s_); P = np.stack([x, y, 0 * x], -1); soft = speck(P, 1.3); fine = speck(P, 9.) - .5
    for s_, y0 in ((1., -.35), (3.7, .55)):
        for e in (-.80, .80): d = y - y0 - e - way(x, s_); deep = (.012 + .020 * soft) * (.25 + .85 * speck(P + 5, .8)); w = np.exp(-(d / .046) ** 6) * (.75 + .5 * speck(P + 13, 11.)); d2 = d + .02 * (speck(P + 7, 5.) - .5); z += -deep * w + .24 * deep * (np.exp(-((np.abs(d2) - .088) / .034) ** 2)) * np.clip(2.6 * speck(P + 11, 7.) - .7, 0, 1.4); k = np.maximum(k, .85 * np.clip(w, 0, 1))
    for lane, (y0, st, form, L, wd, deep) in enumerate(((-.35 - .33, 1., print_ox, .62, .13, .017), (-.35 + .33, 1., print_ox, .62, .13, .017), (.55, 3.7, print_ox, .66, .30, .015), (1.55, 5., print_elephant, 1.9, .42, .010))):
        n0, n1 = int(np.floor(x.min() / (L / 2))) - 1, int(np.ceil(x.max() / (L / 2))) + 1
        for i in range(n0, n1 + 1):
            r = np.random.RandomState((i * 7919 + lane * 104729 + seed * 31) % (1 << 31)); e = 1 if i % 2 else -1; cx = i * L / 2 + r.normal() * .04; cy = y0 + float(way(cx, st)) + e * wd * .5 + r.normal() * .02; m = (np.abs(x - cx) < .3) & (np.abs(y - cy) < .3)
            if m.any() and r.rand() > .10: a = r.normal() * .12; dx, dy = x[m] - cx, y[m] - cy; u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a); f = form(u, v); rim = form(u / 1.22, v / 1.22) - f; q = deep * r.uniform(.6, 1.1); z[m] = z[m] * (1 - .8 * f) - q * f + q * (.30 if form is print_ox else .10) * np.maximum(rim, 0) * (.3 + 1.4 * speck(P[m] + 3, 6.)); k[m] = np.maximum(k[m], .42 * f)
    return z + .006 * fine + .010 * (soft - .5), k * (.75 + .5 * (fine + .5))
def ruts(h, seed=0, L=7., W_=4.6, puddle=True):
    """A piece of trodden street, 7 m by 4.6 m, that fades out at its edges: ruts, prints, straw, the wet place of a spilled jar. Lay it 2 mm over your ground, or use tracks() in the ground itself."""
    c = .09 if h.far else .0125; n, m = int(L / c), int(W_ / c); X, Y = np.meshgrid(np.linspace(-L / 2, L / 2, n), np.linspace(-W_ / 2, W_ / 2, m), indexing='ij'); z, k = tracks(X + 20 * (seed + 1), Y, seed); edge = np.minimum(L / 2 - np.abs(X), W_ / 2 - np.abs(Y)); al = sm(.05, .75, edge + .35 * (speck(np.stack([X, Y, 0 * X], -1), 2.) - .5)); wet = np.zeros_like(X)
    if puddle: q = np.hypot((X - 1.6) / .55, (Y + 1.35) / .34) + .55 * (speck(np.stack([X, Y, 0 * X + 3], -1), 2.4) - .5); wet = sm(1.25, .85, q); z = z * (1 - .7 * wet) - .016 * sm(1.0, .5, q); k = np.maximum(k, wet)
    Z = .024 * al + z * al + .002; h.add(np.stack([X, Y, Z], -1), quads(n, m), 'earth', '#8f6d48', d=np.repeat(al.reshape(-1, 1), 3, 1), p=k.ravel(), vary=0.)
    if puddle: h.lathe([(.52, .0125), (.001, .0125)], at(1.6, -1.35, 0), 'water', '#241d14', 40, .1, sub=0); h.L[-1][0][:, 1] = -1.35 + (h.L[-1][0][:, 1] + 1.35) * .6
    litter(h, 60 if h.far else 700, L * .46, W_ * .46, .022); return h
def litter(h, n, a, b, z=.004):
    """Straws, blown together in places."""
    g = h.g; c = g.uniform(-1, 1, (n * 3, 2)) * [a, b]; c = c[speck(np.c_[c, 0 * c[:, 0] + g.rand() * 9], 1.1) + .25 * g.rand(len(c)) > .62][:n]; n = len(c); w = g.uniform(0, 6.283, n); d = np.stack([np.cos(w), np.sin(w), 0 * w], 1); s_ = np.stack([-d[:, 1], d[:, 0], 0 * w], 1) * .0022; l = g.uniform(.03, .13, (n, 1)); p = np.c_[c, np.full(n, z)] + np.c_[0 * c, g.uniform(0, .006, n)]; m = p + [0, 0, .006]; V = np.stack([p - d * l - s_, p - d * l + s_, m + s_, m - s_, p + d * l + s_, p + d * l - s_], 1); h.cards(V, [(0, 1, 2, 3), (3, 2, 4, 5)], 'straw', lin('#c0a05c') * g.uniform(.6, 1.2, (n, 1)))


# ------------------------------------------------------------------ all kinds
def one(f, *a, **k):
    def make(h, seed): f(h, *a, **k)
    return make
def baskets(h):
    for i, k in enumerate(('mango', 'jujube', 'pomegranate')): filled(h, at(-.85 + i * .85, h.g.normal() * .06, .004), k, .33, .19, high=.15)
def heaps(h):
    g = h.g; x = -1.7
    for i, (k, r) in enumerate((('paddy', .52), ('turmeric', .27), ('mung', .38), ('rice', .44))):
        w = r * g.uniform(1.9, 2.2); b = Heap(g.randint(1 << 30), h.far); q = i % 3; y = g.uniform(-.14, .14)
        if q == 0: mat_(b, -w / 2, w / 2, -w * .55, w * .5, .004, ('#a98f5c', '#8a7446')[i // 3])
        elif q == 1: n = 4 if h.far else 40; U, S = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n), indexing='ij'); b.sheet(np.stack([U * w * 1.3, S * w * 1.15, .010 + .022 * speck(np.stack([U, S, 0 * U], -1), 7.) * sm(.25, .5, np.hypot(U, S))], -1), '#d9c9a4', '#7d2c3c', 4)
        else: b.lathe([(r * 1.12, .055), (r * 1.10, .012), (.001, .010)], None, 'straw', '#b59d6c', 40, .02, sub=0)
        heap(b, at(0, 0, .014), r * .8, r * g.uniform(.36, .52), k, g.uniform(.35, .8), spill=3); h.join(b, at(x + w / 2, y, 0, g.uniform(-14, 14))); x += w + g.uniform(.10, .22)
def bales(h): bale(h, at(-.80, 0, 0, 5), (.70, .46, .36), ropes=(2, 2)); bale(h, at(.02, .07, 0, -9), (.56, .44, .46), '#b89d6a', (3, 1)); bale(h, at(-.46, .02, .37, 17), (.62, .36, .30), '#d6c6a0', (2, 1), open_=True); bale(h, at(.80, -.12, 0, 24), (.60, .50, .34), '#c2ab80', (4, 2), open_=True); sack(h, at(1.35, .16, 0, 70)); sack(h, at(1.22, -.42, 0, 150), '#a58c62')
def silks(h):
    g = h.g; bench(h, -1.1, 1.1, -.38, .38, .40); C = ('#7d2c3c', '#c98a2e', '#2f4668', '#b9572b', '#6f7a45')
    for i in range(4):
        z = .40
        for j in range(3 + (i * 7) % 3): k = (i * 2 + j) % 5; z += folded(h, at(-.78 + i * .5, 0, z, g.normal() * 3), .42, .42, 4, .014, C[k], '#e0b860', (2, 4, 1)[j % 3])
    [roll(h, (.72, -.20 + .16 * i, .475 + .0 * i), (1.08, -.20 + .16 * i, .475), .072, C[i], '#e0b860', 4) for i in range(3)]
def pots(h):
    pot(h, at(-1.3, 0, 0), 'store'); pot(h, at(-.70, -.05, 0, 40), 'jar', 1.05); pot(h, at(-.26, .08, 0), 'jar', .85); pot(h, at(.16, -.08, 0), 'cook', 1.1); pot(h, at(.16, -.08, .175), 'cook', .8); pot(h, at(.52, .05, 0), 'vase', 1.2); pot(h, at(.80, -.1, 0), 'vase', .9, 'brass', bands=()); pot(h, at(1.02, .08, 0), 'lota', 1.4, 'brass', bands=()); stacked(h, at(1.32, -.06, .0), 'dish', 6, 1.1); stacked(h, at(1.66, .02, .0), 'bowl', 7, 1.15); pot(h, at(1.98, 0, 0), 'lota', 1.5, 'black', bands=())
def garlands(h): bamboo(h, (-1.1, 0, -.1), (-1.1, 0, 1.75), .03); bamboo(h, (1.1, 0, -.1), (1.1, 0, 1.75), .03); bamboo(h, (-1.25, 0, 1.62), (1.25, 0, 1.62), .024); [garland(h, (-.95 + i * .40 - .05, -.04, 1.62), (-.95 + i * .40 + .05, -.04, 1.62), .55 + .10 * (i % 2), k, FLOWERS[k][3] * 1.35) for i, k in enumerate(('jasmine', 'champa', 'ashoka', 'oleander', 'jasmine'))]; garland(h, (.75, -.05, 1.62), (1.08, -.05, 1.60), .30, 'lotus', .055)
def awning_(h): awning(h, 3.3, 2.2)
def pigeon(h, seed): h.join(Pigeon(seed, h.far).stand((0., 1., .5, .15)[seed % 4]))
def pigeon_fly(h, seed): h.join(Pigeon(seed, h.far).fly((seed * .29) % 1))
def oxen(h, seed): a, b = Heap(seed, h.far), Heap(seed + 1, h.far); ox(a, seed); ox(b, seed + 1); h.join(a, at(0, .75, 0, 6)); h.join(b, at(-.35, -.85, 0, -14)); heap_of_hay(h)
def heap_of_hay(h):
    g = h.g; n = 160 if h.far else 1500; p = g.normal(size=(n, 3)) * [.26, .34, 0] + [1.75, 0, 0]; r = np.hypot((p[:, 0] - 1.75) / .5, p[:, 1] / .6); p[:, 2] = .20 * np.maximum(1 - r, 0) * g.rand(n) ** .4 + .008; d = unit(g.normal(size=(n, 3)) * [1, 1, .25]); w = unit(np.cross(d, g.normal(size=(n, 3)))) * (.010 if h.far else .0032); l = g.uniform(.08, .17, (n, 1)); m = p + [0, 0, .02]; q = np.stack([p - d * l - w, p - d * l + w, m + w, m - w, p + d * l + w, p + d * l - w], 1); q[..., 2] = np.maximum(q[..., 2], .004); h.cards(q, [(0, 1, 2, 3), (3, 2, 4, 5)], 'straw', lin('#a89a52') * g.uniform(.6, 1.25, (n, 1)))
KINDS = dict(stall_grain=one(stall_grain), stall_spice=one(stall_spice), stall_fruit=one(stall_fruit), stall_veg=one(stall_veg), stall_cloth=one(stall_cloth), stall_pots=one(stall_pots), stall_black=one(stall_black), stall_garlands=one(stall_garlands),
             awning=one(awning_), baskets=one(baskets), heaps=one(heaps), pots=one(pots), bales=one(bales), silks=one(silks), garlands=one(garlands), loom=one(loom), wheel=one(wheel), anvil=one(anvil), scales=one(scales), jars=one(jars), well=one(well), cart=one(cart), ox=ox, oxen=oxen, pigeon=pigeon, pigeon_fly=pigeon_fly,
             boat_peacock=one(boat, 0), boat_lotus=one(boat, 1), lamp_post=one(lamp_post), lamps=one(lamps), plants=one(plants), washing=one(washing), mango=one(mango), neem=one(neem), banana=one(banana), palm=one(palm), ruts=lambda h, seed: ruts(h, seed))
def thing(kind, seed=0, far=False):
    h = Heap(seed * 131 + sum(map(ord, kind)), far); KINDS[kind](h, seed); return h


# ------------------------------------------------------------------ pictures
EYES = dict(stall=((1.9, -5.9, 1.65), (0, -.9, 1.18), 34), ox=((3.0, -3.4, 1.25), (.05, 0, .42), 50), oxen=((4.2, -4.2, 1.6), (.3, 0, .4), 45), cart=((4.2, -4.6, 1.9), (.7, 0, .75), 40), boat=((8.5, -14.5, 3.0), (.6, 0, 1.1), 31), mango=((4., -15., 1.8), (0, 0, 3.6), 38), neem=((4., -17., 1.8), (0, 0, 4.6), 38), palm=((4., -18., 1.8), (0, 0, 5.4), 38), banana=((2.5, -8., 1.6), (0, 0, 1.8), 40), pigeon=((.55, -.75, .28), (0, 0, .11), 60), ruts=((-5.6, -1.2, 1.5), (0, 0, 0), 32), pots=((1.2, -4.4, 1.2), (.35, 0, .35), 50), well=((2.2, -4.0, 1.8), (0, 0, .7), 45), wheel=((1.6, -2.9, 1.35), (0, .1, .2), 42), lamps=((.4, -1.5, .75), (0, 0, .40), 50), plants=((.8, -3.6, 1.2), (-.05, 0, .5), 45), loom=((2.6, -3.2, 1.7), (0, 0, .6), 42), garlands=((.6, -3.4, 1.3), (0, 0, 1.15), 45), silks=((.9, -2.8, 1.15), (0, 0, .45), 45), scales=((.9, -2.9, 1.3), (0, 0, .85), 40), jars=((1.0, -3.6, 1.3), (0, 0, .6), 45), washing=((1.5, -6.0, 1.5), (0, 0, 1.3), 42), awning=((1.9, -5.8, 1.6), (0, -.9, 1.4), 38), lamp_post=((1.6, -3.6, 1.7), (0, -.3, 1.9), 45), anvil=((1.3, -3.2, 1.4), (-.2, .05, .25), 42))
EYES['resting'] = ((5.6, -5.4, 1.75), (.2, -.2, .55), 36)
def eye_for(k): return next((EYES[q] for q in (k, k.split('_')[0]) if q in EYES), ((1.2, -4.2, 1.5), (0, 0, .4), 45))
def set_up(s):
    if os.environ.get('GPU', '0') == '0': s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', 8))
    else: import opening_mist as MI; MI.card(s)
    s.view_settings.look = 'AgX - High Contrast'; s.view_settings.white_balance_temperature = 7000; s.view_settings.exposure = float(os.environ.get('EXPOSURE', -.75)); s.render.use_motion_blur = False; s.cycles.diffuse_bounces = 3; s.cycles.transparent_max_bounces = 10
def ground(mats, size=60., water=False):
    c = size / 60; X, Y = np.meshgrid(np.linspace(-size, size, 160), np.linspace(-size, size, 160), indexing='ij'); h = Heap(2); h.add(np.stack([X, Y, -.012 + .010 * speck(np.stack([X, Y, 0 * X], -1), .8)], -1) + ([0, 0, 0] if not water else [0, 0, .02]), quads(160, 160), 'water' if water else 'earth', '#8f6d48', d='#ffffff'); return h.mesh('ground', mats)
def place(o, M): from mathutils import Matrix; o.matrix_world = Matrix(np.asarray(M).tolist()); return o
def aim(cam, e, t, lens, stop=11.): from mathutils import Matrix; cam.matrix_world = Matrix(look(e, t).tolist()); cam.data.lens = lens; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = float(np.linalg.norm(np.subtract(e, t))); cam.data.dof.aperture_fstop = stop
def picture(s, path): s.render.filepath = path + '.part.png'; import bpy; bpy.ops.render.render(write_still=True); os.replace(path + '.part.png', path)
def square(out):
    """All things in one picture, in the light of the morning: a market on the bank of the canal."""
    s, cam = scene(sun=(float(os.environ.get('SUNAT', -38.)), 17.), clouds=.7, cloudseed=5., power=21.); set_up(s); mats = materials(); g = np.random.RandomState(4); put_ = lambda k, x, y, a=0., seed=1, far=False, z=0., size=1.: place(thing(k, seed, far).mesh(k, mats), at(x, y, z, a, size))
    bank = 13.6; X, Y = np.meshgrid(np.linspace(-46, 46, 700), np.r_[np.linspace(-26, 12.6, 280), np.linspace(12.7, 15.0, 30)], indexing='ij'); Z = -.012 + .02 * (speck(np.stack([X, Y, 0 * X], -1), .7) - .5) + .005 * (speck(np.stack([X, Y, 0 * X], -1), 5.) - .5) - 1.6 * sm(bank - .5, bank + .9, Y + .5 * speck(np.stack([X, 0 * X, 0 * X], -1), .5)); k = 0 * X; m = (np.abs(X) < 14) & (Y > -7.2) & (Y < -1.6); z, q = tracks((X + 30)[m], (Y + 4.2)[m], 3); e = sm(-7.2, -6.4, Y[m]) * sm(-1.6, -2.4, Y[m]) * sm(14, 11, np.abs(X[m])); Z[m] += z * e; k[m] = q * e; h = Heap(1); h.add(np.stack([X, Y, Z], -1), quads(*X.shape), 'earth', '#8f6d48', d='#ffffff', p=k.ravel()); litter(h, 3000, 15, 8, .004); h.mesh('ground', mats)
    h = Heap(2); xs = np.linspace(-400, 400, 3); h.add(np.stack(np.meshgrid(xs, np.linspace(bank - 1, 47, 3), [-.62], indexing='ij'), -1)[:, :, 0], quads(3, 3), 'water', '#241d14'); X, Y = np.meshgrid(np.linspace(-400, 400, 200), np.r_[np.linspace(43.5, 52, 30), np.linspace(54, 900, 50)], indexing='ij'); h.add(np.stack([X, Y, -.9 + 1.5 * sm(44, 47, Y)], -1), quads(200, 80), 'earth', '#8f6d48', d='#ffffff'); h.mesh('canal', mats)
    put_('boat_peacock', -6.5, 18.2, 4, z=-.62); put_('boat_lotus', 10.5, 19.6, 176, 2, z=-.62)
    for i, (x, k) in enumerate(((-11.9, 'stall_pots'), (-7.9, 'stall_grain'), (-3.9, 'stall_garlands'), (.0, 'stall_cloth'), (4.1, 'stall_fruit'), (8.0, 'stall_spice'), (11.8, 'stall_black'))): put_(k, x, 5.6 - .030 * x * x + g.normal() * .15, -x * 1.9 + g.normal() * 2, 3 + i)
    put_('stall_veg', -14.6, .6, 62, 12)
    for k, x, y, a, sd in (('cart', 8.3, -1.0, 200, 1), ('ox', 5.0, -2.9, 205, 0), ('ox', 6.9, -3.6, 165, 1), ('well', -8.6, -1.2, 25, 1), ('wheel', -5.2, -5.2, 10, 1), ('anvil', 11.6, -2.6, -10, 1), ('loom', 1.6, .2, 14, 1), ('scales', -3.3, .8, 20, 1), ('jars', -4.9, -1.4, 6, 1), ('baskets', -.9, -6.5, -4, 2), ('heaps', 2.7, -6.7, 6, 1), ('bales', 4.3, .9, -12, 3), ('silks', -1.7, -2.6, -8, 1), ('pots', -8.6, -5.6, 12, 1), ('garlands', 13.9, 1.3, -24, 1), ('lamps', 6.1, -6.6, -10, 1), ('lamp_post', -11.9, 1.4, 30, 1), ('lamp_post', 10.1, 1.7, -20, 2), ('plants', -12.2, -2.5, 30, 1), ('washing', 16.8, 5.6, -35, 1)): put_(k, x, y, a, sd)
    for k, x, y, sd, z in (('mango', -17.5, 7.5, 1, 1.), ('neem', 18.5, 9.8, 1, 1.05), ('palm', -12.5, 11.6, 1, 1.), ('palm', 14.2, 12.2, 5, .86), ('banana', -20.6, 2.0, 1, 1.05), ('banana', -9.6, 10.5, 4, .9), ('banana', 17.8, 1.0, 7, 1.), ('mango', 7.6, 11.6, 5, .72)): put_(k, x, y, g.uniform(0, 360), sd, size=z)
    for i in range(70): k = ('mango', 'neem', 'mango', 'palm', 'neem')[i % 5]; x = g.uniform(-95, 95); y = g.uniform(52, 100); put_(k, x, y, g.uniform(0, 360), 20 + i, True, .5, g.uniform(.8, 1.35))
    F = Flock(20, (1.6, -4.3), mats, k0=0, way=150., seed=6, wide=1.7); F.late[:11] = 99; F.late[11:] = g.uniform(-2, 9, 9); F.to(15)
    aim(cam, (.9, -16.6, 4.5), (.45, 3.2, 1.25), float(os.environ.get('LENS', 26)), 8.); s.view_settings.exposure = float(os.environ.get('EXPOSURE', -.6)); picture(s, out)
def show(out, kinds):
    import time
    os.makedirs(out, exist_ok=True); far = os.environ.get('FAR') == '1'; seed = int(os.environ.get('SEED', 1))
    for k in kinds:
        t0 = time.time(); s, cam = scene(sun=(-60., 24.), clouds=.6, power=17.); set_up(s); mats = materials(); h = thing(k, seed, far); o = h.mesh(k, mats); ground(mats, water=k.startswith('boat')); e, t, l = eye_for(k); aim(cam, e, t, l); t1 = time.time(); picture(s, os.path.join(out, k + ('_far' if far else '') + ('_%d' % seed if seed != 1 else '') + '.png')); print(k, h.faces(), 'faces, built', round(t1 - t0, 1), 'drawn', round(time.time() - t1, 1), 's', flush=True)
if __name__ == '__main__':
    if len(ARGS) < 2: sys.exit(__doc__)
    if ARGS[1] == 'show': show(os.path.abspath(ARGS[2]), list(KINDS) if ARGS[3] == 'all' else ARGS[3].split(','))
    if ARGS[1] == 'square': square(os.path.abspath(ARGS[2]))
    if ARGS[1] == 'count':
        import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
        for k in KINDS: print('%-16s near %7d   far %6d' % (k, thing(k, 1).faces(), thing(k, 1, True).faces()), flush=True)
