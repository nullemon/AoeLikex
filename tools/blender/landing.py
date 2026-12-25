"""The few people at the river steps in the credits: bodies of the opening film (opening_people.py) in quiet poses that can be held, breathing and turning a little in one round of time without a seam.

    people(at, an, spots)      at(x, y, z) -> place in the world; an: direction of the landing; spots: see credits.steps()
Every figure stands in its own frame, facing +X, feet on z = 0. Nobody is anybody: people who fetch water, rest, or moor a boat.
"""
import math, random
import numpy as np, bpy
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from scenery import Nodes, lin
from opening_people import Man, H0, K0, A0, closed
from opening_elephant import V3, move, rot, about, nets, speck

S = lambda n, u, p=0.: math.sin(2 * math.pi * (n * u + p))          # n whole turns in one round


def stuff(name, rough, bump, scale, sheen=0., sub=0.):
    m = bpy.data.materials.get('folk_' + name)
    if m: return m
    m = bpy.data.materials.new('folk_' + name); m.use_nodes = True; n = Nodes(m.node_tree); b = next(q for q in n.N if q.type == 'BSDF_PRINCIPLED'); at = n.node('TexCoord', 'Object'); f, g = n.noise(at, scale, 4, .6), n.noise(at, 7., 4, .6); c = n.node('Attribute', 0, dict(attribute_name='col')); n.put(b.inputs['Base Color'], n.vec('SCALE', c, k=n.math('ADD', .62, n.math('ADD', n.math('MULTIPLY', f, .28), n.math('MULTIPLY', g, .48))))); b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Scale'].default_value = .01
    bp = n.N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .004; n.put(bp.inputs['Height'], n.math('ADD', f, n.math('MULTIPLY', g, .6))); n.L.new(bp.outputs[0], b.inputs['Normal']); return m


MATS = dict(skin=(.52, .25, 120, 0., .08), cloth=(.90, .7, 260, .2), hair=(.6, .8, 300), eye=(.12, 0., 10), clay=(.82, .5, 60), rope=(.95, .9, 240))


def solid(V, F, mat, col, M):
    """A mesh of quads in the frame M (4x4); returns it, so that its points can be moved."""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me = bpy.data.meshes.new('folk'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    c = np.broadcast_to(np.asarray(col, np.float32), (len(V), 3)); me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([c, np.ones((len(V), 1))], 1).astype(np.float32).ravel()); me.materials.append(stuff(mat if mat in MATS else 'cloth', *MATS.get(mat, MATS['cloth']))); o = bpy.data.objects.new('folk', me); o.matrix_world = __import__('mathutils').Matrix([list(map(float, r)) for r in M]); bpy.context.scene.collection.objects.link(o); return me


def turned(prof, seg=40):
    """Points and quads of a turned pot: prof (z, r) from the foot up and down again inside."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False); V = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1) for z, r in prof]); i = np.arange(len(prof) * seg).reshape(len(prof), seg); j = np.roll(i, -1, 1); return V, np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)


POT = [(0, .005), (.004, .055), (.03, .10), (.08, .145), (.14, .162), (.19, .150), (.225, .110), (.245, .070), (.262, .062), (.285, .082), (.292, .084), (.290, .076), (.262, .054), (.20, .10), (.08, .12), (.03, .004)]


def pose(m, hip=(0, 0), feet=None, hands=None, lean=0., tilt=0., **k):
    """hip: forward and down from standing; feet: {side: (x, y, z, turn)} on the ground; hands: {side: (point, hint)}."""
    z = m.size; root = move((hip[0], 0, -hip[1])) @ about((0, 0, .93 * z), rot('y', tilt)); B = m.spine(root, lean, **k)
    for s, sd in (('L', 1), ('R', -1)):
        q = lambda v: V3(v[0], v[1] * sd, v[2]); x, y, h, t = feet[sd]; R_ = rot('z', t); an = V3(x, y, h) + (R_[:3, :3] @ V3(A0[0], 0, A0[2])) * z; low = m.limb(B, B['pelvis'], q(H0), q(K0), q(A0), an, R_[:3, :3] @ V3(1, .10 * sd, .1), ('thigh' + s, 'shin' + s)); B['foot' + s] = move(low) @ R_ @ move(-q(A0) * z)
        m.hand(B, sd, hands[sd][0], *hands[sd][1:])
    return B


def veil(P, colour, seed):
    """A long head cloth that falls over head, shoulders and back: a skin drawn over the body, hollows bridged as cloth bridges them, open in front."""
    c = .014; lo, hi = P.min(0) - .12, P.max(0) + .12; ax = [np.arange(a, b, c) for a, b in zip(lo, hi)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1); d = cKDTree(P).query(G.reshape(-1, 3), workers=2)[0].reshape(G.shape[:3]); f = nd.gaussian_filter(np.minimum(d, .15), (2.4, 2.4, 3.0)) - .040; X, Y, Z = G[..., 0], G[..., 1], G[..., 2]; top = P[:, 2].max(); hd = P[P[:, 2] > top - .20].mean(0); turn = np.arctan2(Y - hd[1], X - hd[0]); f = f + .010 * np.sin(turn * 11 + 3 * Z) * np.clip((top - .22 - Z) * 4, 0, 1)
    shut = X - hd[0] - .045 - .25 * np.clip(top - .25 - Z, 0, .3); hem = lo[2] + .30 + .04 * np.sin(turn * 3) - Z; V, F = nets(closed(np.maximum(np.maximum(f, shut), hem)), lo, c); C = np.repeat(np.array(lin(colour))[None], len(V), 0) * (.8 + .4 * speck(V + seed, 7.))[:, None]; low = np.clip((lo[2] + .325 + .04 * np.sin(np.arctan2(V[:, 1] - hd[1], V[:, 0] - hd[0]) * 3) - V[:, 2]) / .008, 0, 1)[:, None]; return V, F, C * (1 - .75 * low) + np.array(lin('#b98a35')) * .75 * low


def skirt(z, colour, seed):
    """A gathered skirt to the ankles with a border."""
    n, r = 220, 46; a = np.linspace(0, 2 * np.pi, n, endpoint=False); t = np.linspace(0, 1, r)[:, None]; fold = np.sin(a * 17 + 2.2 * np.sin(a * 3 + seed)) + .5 * np.sin(a * 29 + seed); q = .158 + .105 * t ** .55 + .018 * t ** .7 * fold; V = np.stack([q * 1.0 * np.cos(a) - .01, q * 1.12 * np.sin(a), (1.04 - .97 * t) * z + 0 * a], -1); i = np.arange(r * n).reshape(r, n); j = np.roll(i, -1, 1); C = np.array(lin(colour)) * (.85 + .15 * fold)[None, :, None] * np.ones((r, 1, 1)); e = ((t > .90) & (t < .97))[..., None]; C = np.where(e, np.array(lin('#b98a35')) * .9, C); return V.reshape(-1, 3), np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4), C.reshape(-1, 3)


def figure(M, m, moving, pots=(), woman=None, tucked=False):
    """tucked: the shirt or lower cloth ends at the hips (for those who sit). moving(u) -> bones for the share u of the round. pots: (function of the bones -> 4x4, scale). woman: (skirt colour, veil colour). Returns what sets the figure to a moment."""
    P = m.mesh(moving(0.)); hide = ('turban', 'tail', 'beard', 'moustache', 'tunic', 'legs') if woman else (); cutoff = lambda n, V, F: F[(V[F][:, :, 2] > .90).all(1)] if tucked and n in ('tunic', 'lower') else F; todo = [(solid(v, cutoff(n, V, F), mat, c, M), i) for i, ((n, V, F, W, mat, c), v) in enumerate(zip(m.parts, P)) if n not in hide]; soft = []
    if woman:
        keep = np.concatenate([v[v[:, 2] > (.80 if n != 'body' else .95) * m.size] for (n, *_), v in zip(m.parts, P) if n in ('body', 'head')]); f0 = P[[n for n, *_ in m.parts].index('body')]; keep = keep[(keep[:, 0] < .16) & (abs(keep[:, 1]) < .25) & ((keep[:, 2] < 1.45 * m.size) | (abs(keep[:, 1]) < .11))]
        for V, F, C in (skirt(m.size, woman[0], m.seed), veil(keep, woman[1], m.seed)): d, i = cKDTree(f0).query(V, k=16); soft.append((solid(V, F, 'cloth', C, M), V, i))
    V, F = turned(POT); jars = [(solid(V, F, 'clay', np.array(lin('#8a4a2c')) * (.8 + .5 * speck(V + 3 * i, 9.))[:, None], M), f, k) for i, (f, k) in enumerate(pots)]
    def put(u):
        B = moving(u); Q = m.mesh(B); [(me.vertices.foreach_set('co', Q[i].astype(np.float32).ravel()), me.update()) for me, i in todo]
        if soft: b = [n for n, *_ in m.parts].index('body'); D = Q[b] - f0; [(me.vertices.foreach_set('co', (V_ + D[i].mean(1)).astype(np.float32).ravel()), me.update()) for me, V_, i in soft]
        for me, f, k in jars: T = f(B); me.vertices.foreach_set('co', ((V * k) @ T[:3, :3].T + T[:3, 3]).astype(np.float32).ravel()); me.update()
    put(0.); return put


def rope(points, r=.014):
    from opening_elephant import spline
    P = spline(points, 12); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(T, (0, .1, 1.)); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A); a = np.linspace(0, 2 * np.pi, 9)[:-1]; V = (P[:, None] + r * (A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None])).reshape(-1, 3); i = np.arange(len(V)).reshape(len(P), 8); j = np.roll(i, -1, 1); solid(V, np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4), 'rope', lin('#8a7452'), np.eye(4))


# ------------------------------------------------------------------ what they do
def resting(m, step, reach, look=0., lean=16, p=0.):
    """Sitting on a step, forearms on the knees. step: height of the seat over the feet; reach: how far forward the feet are."""
    z = m.size; down = .845 * z - step; k = lambda sd: (reach * .74 + .03, sd * .17, step + .13 * z)
    return lambda u: pose(m, (0, down), {1: (reach, .13, 0, 8), -1: (reach - .09, -.14, 0, -10)}, {1: (k(1), (-.5, .7, -.3)), -1: (k(-1), (-.5, .7, -.3))}, lean + .8 * S(2, u, p), -4, look=look + 7 * S(1, u, p), nod=6 + 2 * S(1, u, p + .3))


def carrying(m, p=0.):
    """Standing with the full jar on the right shoulder, one hand up to hold it, weight on one leg."""
    z = m.size; f = {1: (.05, .12, 0, 12), -1: (-.06, -.11, 0, -14)}
    def go(u): s = .008 * S(1, u, p); return pose(m, (0, .012), f, {-1: ((.10 + s, -.36, 1.66 * z), (-.2, 1., -.5)), 1: ((.10, .29, .84 * z), (-1, .4, -.1))}, 1 + .5 * S(2, u, p), side=-3 + .8 * S(1, u, p), look=16 + 8 * S(1, u, p + .2), twist=3)
    def jar(B): C = B['chest']; q = (C @ np.append(V3(-.015, -.205, 1.462) * z, 1))[:3]; return move(q) @ rot('x', 14) @ rot('y', -6)
    return go, [(jar, 1.0)]


def bearing(m, p=0.):
    """Standing, seen from behind, a jar on the head with a ring of cloth below it, one hand raised to its side."""
    z = m.size; f = {1: (.03, .09, 0, 6), -1: (-.04, -.09, 0, -8)}; go = lambda u: pose(m, (0, .008), f, {1: ((.03, .20, 1.83 * z), (-.1, 1., 0)), -1: ((.04, -.27, .82 * z), (-1, .4, -.1))}, .6 * S(2, u, p), side=.7 * S(1, u, p), look=-10 + 4 * S(1, u, p))
    return go, [(lambda B: B['head'] @ move(V3(.012, 0, 1.715) * z), .92)]


def hauling(m, p=0.):
    """Bracing on the step, the rope in both hands."""
    z = m.size; return lambda u: pose(m, (-.10 - .012 * S(1, u, p), .11), {1: (.26, .12, 0, 10), -1: (-.26, -.13, 0, -24)}, {1: ((.50 - .012 * S(1, u, p), .06, 1.03 * z), (-.5, .7, -.6)), -1: ((.33 - .012 * S(1, u, p), -.10, .98 * z), (-.7, .6, -.4))}, -5 + 1.0 * S(1, u, p), -5, look=5 * S(1, u, p + .1), nod=8)


def poling(m, p=0.):
    """In the boat, both hands on an upright pole."""
    z = m.size; return lambda u: pose(m, (0, .03), {1: (.12, .15, 0, 14), -1: (-.13, -.14, 0, -16)}, {1: ((.33, .06, 1.30 * z), (-.5, .7, -.5)), -1: ((.33, -.03, 1.02 * z), (-.6, .7, -.4))}, 5 + .7 * S(2, u, p), look=10 + 6 * S(1, u, p), nod=4)


def frame_at(at, an, x, y, z, turn): M = rot('z', math.degrees(an) + turn); M[:3, 3] = at(x, y, z); return M


def cotton_dress(m, *cols):
    """Gives a figure undyed or faded cotton: colours for tunic or lower cloth, trousers, turban."""
    from opening_people import lin3
    want = dict(zip(('tunic', 'legs', 'turban'), cols)); want['lower'] = want.get('tunic'); want['tail'] = want.get('turban'); m.parts = [(n, V, F, W, q, c * lin3(want[n]) / (c.mean(0) + 1e-6) if want.get(n) else c) for n, V, F, W, q, c in m.parts]; return m
