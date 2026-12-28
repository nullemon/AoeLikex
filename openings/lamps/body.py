"""Puts the watchman of man.npz into Blender: skin, shell, cloth, hair; and lets him lift the conch, breathe and blow."""
import sys, math, os
sys.argv = [sys.argv[0], 'draw', '.'] + sys.argv[1:]
import numpy as np
from opening_film import Mat, flat_mesh, lin, look, rail, Mover, R, V3, rot, move
from opening_people import HEADC, S0
def ap(M, V): return V @ M[:3, :3].T + M[:3, 3]
def about(c, *Ms):
    M = np.eye(4)
    for q in Ms: M = M @ q
    return move(c) @ M @ move(-np.asarray(c, float))
def mats():
    M = {}
    def start(name): n = Mat(name); return n, n.attr('rest'), n.col('c')
    n, p, c = start('skin3'); f, g = n.noise(p, 38., 6, .62), n.noise(p, 420., 3, .6); n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(f, .3, .7, .82, 1.14), n.map(g, .3, .7, .92, 1.06))), Roughness=n.map(f, .3, .7, .40, .60), Specular_IOR_Level=.42, Subsurface_Weight=.16, Subsurface_Radius=(.010, .004, .002), Subsurface_Scale=1., Normal=n.bump(n.f('ADD', n.f('MULTIPLY', g, .0004), n.f('MULTIPLY', f, .0010)), 1., .9)); M['skin'] = n.m
    n, p, c = start('nail'); n.set(Base_Color=c, Roughness=.32, Subsurface_Weight=.1, Subsurface_Radius=(.004, .002, .001), Subsurface_Scale=1.); M['nail'] = n.m
    n, p, c = start('shell'); f, g = n.noise(p, 46., 7, .66), n.noise(p, 260., 4, .6); w = n.map(n.noise(p, 21., 6, .7), .52, .68); n.set(Base_Color=n.mix(n.f('MULTIPLY', w, .45), n.v('SCALE', c, n.map(f, .3, .7, .82, 1.10)), '#8a6a48'), Roughness=n.f('ADD', n.map(f, .3, .7, .20, .38), n.f('MULTIPLY', w, .22)), Specular_IOR_Level=.55, Subsurface_Weight=.22, Subsurface_Radius=(.012, .008, .005), Subsurface_Scale=1., Coat_Weight=.25, Coat_Roughness=.12, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', g, .0003), n.f('MULTIPLY', f, .0006)), 1., 1.)); M['shell'] = n.m
    for nm, sc, amt, she in (('cloth', 900., .0006, .25), ('wool', 340., .0022, .5)):
        n, p, c = start(nm); a, b = n.noise(n.v('MULTIPLY', p, (sc, sc, sc * .08)), 1., 2), n.noise(n.v('MULTIPLY', p, (sc * .08, sc * .08, sc)), 1., 2); w = n.f('ADD', n.f('MULTIPLY', a, .5), n.f('MULTIPLY', b, .5)); f, g = n.noise(p, 9., 6, .65), n.noise(p, 60., 4, .6); n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(w, .35, .65, .72, 1.22), n.map(f, .3, .7, .76, 1.18))), Roughness=.92, Specular_IOR_Level=.2, Sheen_Weight=she, Sheen_Roughness=.45, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', w, amt), n.f('MULTIPLY', g, .0016)), 1., 1.)); M[nm] = n.m
    import bpy
    m = bpy.data.materials.new('hair'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); h = t.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tone'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (.012, .006, .003, 1); x.inputs[7].default_value = (.42, .19, .085, 1); t.links.new(a.outputs[2], x.inputs[0]); t.links.new(x.outputs[2], h.inputs['Color']); h.inputs['Roughness'].default_value = .32; h.inputs['Radial Roughness'].default_value = .45; t.links.new(h.outputs[0], o.inputs[0]); M['hair'] = m; return M
PARTS = dict(conch='shell', right='skin', right_nails='nail', left='skin', left_nails='nail', head='skin', turban='cloth', tail='cloth', sleeveR='cloth', sleeveL='cloth', sleeveR_cuff='cloth', sleeveL_cuff='cloth', coat='cloth', sash='cloth', legs='cloth', blanket='wool')
class Watchman:
    def __init__(s, place, npz='man.npz', part=1.):
        """place: 4x4 of the man in the world (he faces its +X)."""
        import bpy
        Z = s.Z = dict(np.load(npz)); M = mats(); s.place = place; s.L = []
        for k, m in PARTS.items():
            V = Z[k + '_V'].astype(float); o = flat_mesh(k, V, Z[k + '_F'], M[m], dict(rest=Z[k + '_r']), dict(c=Z[k + '_c'].astype(np.float32))); s.L.append((Mover(o), V, Z[k + '_l'].astype(float)[:, None], Z[k + '_h'].astype(float)[:, None]))
        H = Z['hair']; pick = np.random.RandomState(1).rand(len(H)) < part; H = H[pick]; n, K = H.shape[:2]; hc = bpy.data.hair_curves.new('beard'); hc.add_curves([K] * n); s.H = H.astype(float); r = np.repeat(Z['hair_r'][pick][:, None] / part ** .5, K, 1) * np.linspace(1, .35, K)[None]; hc.attributes.new('radius', 'FLOAT', 'POINT').data.foreach_set('value', r.astype(np.float32).ravel()) if 'radius' not in hc.attributes else hc.attributes['radius'].data.foreach_set('value', r.astype(np.float32).ravel()); hc.attributes.new('tone', 'FLOAT', 'CURVE').data.foreach_set('value', Z['hair_g'][pick]); hc.materials.append(M['hair']); s.hc = hc; s.ho = bpy.data.objects.new('beard', hc); bpy.context.scene.collection.objects.link(s.ho)
    def forms(s, t):
        """The two movements at time t: the hands with the conch, and the head."""
        e = lambda a, b: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (t - a) / (b - a)))); up = e(LIFT[0], LIFT[1]); blow = e(BLOW, BLOW + .35); low = 1 - up; tr = .0012 * math.sin(47 * t) * blow
        rise = move((-.004 * low + .004 * blow, 0, .012 * blow + .004 * math.sin(2.1 * t))); Hd = rise @ about(HEADC + V3(-.03, 0, -.10), rot('y', 7 * low - 5 * blow), rot('z', 13 * low - 5)); at = s.Z['MOUTH']; Lf = Hd @ move((.030 * low + tr, 0, -.115 * low + tr)) @ about(at, rot('y', 24 * low)); return Lf, Hd, rise
    def points(s, t):
        Lf, Hd, rise = s.forms(t); P = s.place; out = []
        for _, V, l, h in s.L:
            q = V if not (l.any() or h.any()) else V; up = np.clip((V[:, 2:] - .9) / .4, 0, 1); base = V + (ap(rise, V) - V) * up; out.append(ap(P, base + (ap(Lf, V) - base) * l + (ap(Hd, V) - base) * h))
        return out
    def to(s, f, fps=24):
        a, b = s.points(f / fps), s.points((f + 1) / fps)
        for (m, *_), p, q in zip(s.L, a, b): m.to(p, q)
        Lf, Hd, _ = s.forms(f / fps); s.hc.attributes['position'].data.foreach_set('vector', ap(s.place @ Hd, s.H.reshape(-1, 3)).astype(np.float32).ravel()); s.hc.update_tag()
    def world(s, p, t, which=0): return ap(s.place @ s.forms(t)[which], np.asarray(p, float)[None])[0]
LIFT, BLOW = (.25, .85), .92
