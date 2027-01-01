"""The festive elephant in the gate, a second making: living skin, painting by hand, cloth with folds, bells, clean masonry, slabs with grass. Called by opening_better.py.

Everything here takes the place of a part of opening_gate.py or opening_film.py with the same name. The walk (tools/film/gate25.npz), the eye of the camera and the petals are the old ones.
"""
import os, math
import numpy as np
import opening_gate as OG, opening_film as OF, opening_land as LA, opening_elephant as OE, opening_army as OA, opening_cloth as OC, opening_palace as PA
from opening_film import Mat, lin, flat_mesh, Mover, pipe, ball, rail, V3, R, Skin, spline, speck, trilinear, FPS
from opening_fort import sm
from opening_better import shutter
from opening_head import again, forehead
CELL = float(os.environ.get('CELL', .011))      # width of the net of the hide in metres; the old one had .02


# ------------------------------------------------------------------ the animal
old_crown = OG.crown
def crown(b):
    """The old brow, and then: a slimmer trunk that grows out of the face, hollow temples, full cheeks, the lower lip."""
    old_crown(b); S = b.S; U = np.array(S['V'], float); x, y, z = U.T; tr = np.clip(np.asarray(S['trunk'], float), 0, 1); hd = np.asarray(S['head'], float); J = list(b.J); g = lambda q, c, w: np.exp(-((q - c) / w) ** 2)
    front = np.clip(tr + hd * sm(1.86, 2.10, x), 0, 1); slim = front * (.10 * sm(2.42, 2.12, z) + .13 * sm(2.10, 1.60, z) - .10 * sm(1.1, .5, z)); U[:, 1] = y * (1 - slim)
    a = np.abs(y); U[:, 1] -= np.sign(y) * hd * .020 * g(z, 2.60, .085) * g(x, 1.90, .13) * sm(.12, .22, a)          # the hollow over the eye
    U[:, 1] += np.sign(y) * hd * .030 * g(z, 2.14, .13) * g(x, 1.86, .15) * sm(.12, .22, a)          # the cheek
    U[:, 0] -= hd * .022 * g(z, 2.50, .07) * g(a, .13, .07) * sm(1.95, 2.10, x)          # the brow sinks beside the root of the trunk
    again(b, U, (front > 0) | (hd > 0)); x, y, z = U.T
    forehead(b); U = np.asarray(S['V'], float)
    d = OE.TIP - OE.TB; L = np.linalg.norm(d); b.along = np.clip((U - OE.TB) @ d / L, -.35, 2.)


def put(o, k, v, kind='FLOAT'):
    a = o.data.attributes.get(k) or o.data.attributes.new(k, kind, 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32).ravel())


TURN = 40.      # degrees by which the eyes look forward
FACE_PNG = [None]; EAR_PNG = [None]
def hide(paint=None):
    """Elephant skin: thick plates between deep creases, finer and finer, rings round the trunk; creases are true hollows in the surface. Bare pink with dark freckles where the skin is thin."""
    import bpy
    n = Mat('hide'); r = n.attr('rest'); at = {k: n.attr(k, False) for k in ('fold', 'dust', 'pale', 'mud', 'tr', 'ring', 'front', 'head', 'limb', 'calm')}; X = n.node('SeparateXYZ', r).node.outputs; val = lambda d, w: n.map(d, 0., w, 1., 0., 'SMOOTHSTEP'); M = lambda a, b: n.f('MULTIPLY', a, b); add = lambda *q: q[0] if len(q) == 1 else n.f('ADD', q[0], add(*q[1:])); off = lambda s, a: n.v('ADD', r, n.v('SCALE', n.v('SUBTRACT', n.noise(r, s, 3, out=1), (.5, .5, .5)), a))
    w1, w2, w3 = off(4.2, .16), off(11., .05), off(30., .016)
    A = val(n.cracks(n.v('MULTIPLY', w1, (1., 1., 1.75)), 10.5), .11); A2 = val(n.cracks(n.v('MULTIPLY', w1, (1.15, 1.15, 2.3)), 19.), .12); B = val(n.cracks(n.v('MULTIPLY', w2, (1., 1., 1.35)), 41.), .17); C = val(n.cracks(w3, 98.), .24)
    some = n.map(n.noise(r, 2.6, 3), .36, .62, .25, 1.); some2 = n.map(n.noise(r, 5.3, 3), .38, .64, .15, 1.); legs = n.map(at['limb'], 0., 1., 1., .55)
    # long folds that lie across the leg and wander over the flanks
    line = lambda k, e: val(n.f('ABSOLUTE', n.f('SUBTRACT', n.noise(n.v('MULTIPLY', w2, k), 1., 3, .5), .5)), e); Wr = M(M(add(M(line((3.2, 3.2, 17.), .045), .75), M(line((7., 7., 34.), .05), .45)), n.map(at['limb'], 0., 1., .45, 1.)), some2); A = M(A, n.map(at['limb'], 0., 1., .60, .22)); A2 = M(A2, .75)
    # rings of the trunk: each breaks off somewhere and runs into the next
    wob = n.f('ADD', at['ring'], M(n.f('SUBTRACT', n.noise(n.v('MULTIPLY', r, (1.6, 1.6, 1.)), 5.5, 3, .55), .5), 2.3)); saw = lambda k, e: n.map(n.f('ABSOLUTE', n.f('SUBTRACT', n.f('FRACT', M(wob, k)), .5)), 0., e, 1., 0., 'SMOOTHSTEP'); here = M(at['tr'], n.map(at['front'], 0., .7, .35, 1.)); ring = M(M(saw(1., .17), here), n.map(n.noise(n.v('MULTIPLY', r, (3., 3., 9.)), 2., 2), .34, .56, .25, 1.)); ring2 = M(M(saw(2.35, .2), here), some2)
    g = n.noise(r, 70., 4, .6); big = n.noise(r, 3.4, 4, .55); plain_ = n.map(at['tr'], 0., 1., 1., .35)
    h = add(M(M(A, some), -.0062), M(M(M(A2, some2), legs), -.0042), M(M(B, plain_), -.0026), M(C, -.0009), M(Wr, -.0060), M(ring, -.0095), M(ring2, -.0035), M(g, .0016), M(n.f('SUBTRACT', big, .5), .014)); h = M(h, n.f('SUBTRACT', 1., at['calm'])); dn = n.node('Displacement', h, 0., 1.); n.L.new(dn, n.o.inputs['Displacement']); n.m.displacement_method = 'BOTH'
    deep = n.f('MINIMUM', add(M(M(A, some), .62), M(M(A2, some2), .42), M(B, .30), M(C, .12), M(Wr, .46), M(ring, .62), M(ring2, .30), M(at['fold'], .30)), 1.)
    base = n.mix(n.map(n.noise(r, 1.9, 4, .6), .32, .68), '#75685c', '#8d7e6f'); base = n.mix(n.map(n.noise(r, 13., 5, .7), .42, .70, 0, .45), base, '#5d5148'); base = n.mix(n.map(n.noise(r, 150., 2), .52, .66, 0, .30), base, '#a29282')
    # bare pink: patches that fray into freckles
    fr = n.noise(r, 52., 3, .62); pa = n.noise(r, 9., 4, .62); bare = n.map(add(M(at['pale'], 1.15), M(n.f('SUBTRACT', pa, .5), 1.1), M(n.f('SUBTRACT', fr, .5), 1.3)), .50, .74, kind='SMOOTHSTEP'); bare = M(bare, n.map(at['pale'], .02, .2)); base = n.mix(M(bare, .78), base, n.mix(n.map(n.noise(r, 30., 3), .35, .65), '#bd9482', '#a67867'))
    dust = M(at['dust'], n.map(n.noise(r, 6., 5, .68), .34, .66)); base = n.mix(M(dust, .55), base, '#b29a7c'); base = n.mix(M(at['mud'], n.map(n.noise(r, 9., 5, .65), .35, .6, .2, .8)), base, '#8a7155')
    wet = M(n.attr('wet', False), n.map(n.noise(n.v('MULTIPLY', r, (30., 30., 5.)), 1., 4), .30, .55)); base = n.mix(M(wet, .7), base, '#2a211c')
    if FACE_PNG[0]:      # earth colours, rubbed on with the hand: they lie on the plates and leave the creases
        q = n.N.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(FACE_PNG[0], check_existing=True); q.image.alpha_mode = 'CHANNEL_PACKED'; q.extension = 'CLIP'; q.interpolation = 'Cubic'; n.L.new(n.node('CombineXYZ', n.map(X[1], OG.FACE[0], OG.FACE[1]), n.map(X[2], OG.FACE[2], OG.FACE[3])), q.inputs[0])
        worn = M(M(q.outputs[1], n.map(at['front'], .10, .45)), M(at['head'], n.map(n.noise(r, 31., 5, .72), .26, .42, .55, 1.))); worn = M(worn, n.map(deep, .35, 1., 1., .55)); base = n.mix(worn, base, n.v('SCALE', q.outputs[0], n.map(g, .3, .7, .86, 1.10)))
    base = n.v('SCALE', base, n.map(deep, 0., 1., 1.06, .30))
    return n.set(Base_Color=base, Roughness=n.f('SUBTRACT', n.map(g, .3, .7, .60, .78), M(wet, .4)), Specular_IOR_Level=.38, Sheen_Weight=.06, Sheen_Roughness=.5, Subsurface_Weight=.04, Subsurface_Radius=(.02, .008, .004))


def ear_mat():
    """Ears: thin skin with veins and small creases, wide freckled pink rims, a painted band that follows the edge."""
    import bpy
    n = Mat('ear'); r = n.attr('rest'); sh = n.attr('sheet'); e = n.attr('edge', False); M = lambda a, b: n.f('MULTIPLY', a, b); add = lambda a, b: n.f('ADD', a, b); w = n.v('ADD', r, n.v('SCALE', n.noise(r, 9., 2, out=1), .05)); cr = n.map(n.cracks(n.v('MULTIPLY', w, (1.5, 1., .9)), 30.), 0, .15, 1., 0., 'SMOOTHSTEP'); cf = n.map(n.cracks(w, 85.), 0, .2, 1., 0., 'SMOOTHSTEP'); fine = n.noise(r, 14., 5, .62)
    vn = n.v('MULTIPLY', n.v('ADD', sh, n.v('SCALE', n.noise(r, 7., 3, out=1), .16)), (9., 2.2, 1.)); ve = n.map(n.f('ABSOLUTE', n.f('SUBTRACT', n.noise(vn, 1.5, 2, .5), .5)), 0, .055, 1, 0, 'SMOOTHSTEP'); ve = M(ve, n.map(e, .05, .9, 1., .25))
    base = n.mix(n.map(fine, .35, .7), '#74665b', '#8f8072'); fr = add(add(n.map(e, .46, .98, 0., 1.25), M(n.f('SUBTRACT', n.noise(r, 8., 4, .6), .5), 1.5)), M(n.f('SUBTRACT', n.noise(r, 44., 3, .6), .5), 1.5)); bare = M(n.map(fr, .52, .80, kind='SMOOTHSTEP'), n.map(e, .35, .6)); base = n.mix(M(bare, .82), base, n.mix(n.noise(r, 20., 3), '#cf9f8c', '#b98370'))
    if EAR_PNG[0]: q = n.N.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(EAR_PNG[0], check_existing=True); q.image.alpha_mode = 'CHANNEL_PACKED'; q.extension = 'CLIP'; q.interpolation = 'Cubic'; n.L.new(sh, q.inputs[0]); base = n.mix(M(q.outputs[1], n.map(n.noise(r, 31., 5, .72), .28, .44, .5, 1.)), base, q.outputs[0])
    base = n.v('SCALE', base, M(n.map(cr, 0, 1, 1.03, .80), n.map(cf, 0, 1, 1., .84))); b = n.bump(add(add(M(ve, .007), M(cr, -.0022)), add(M(cf, -.0012), M(fine, .012))), 1., 1.)
    p = n.set(Base_Color=base, Roughness=.68, Normal=b, Specular_IOR_Level=.3); t = n.node('BsdfTranslucent', n.v('SCALE', n.mix(ve, '#b5563a', '#5c2014'), .8), b); m = n.N.new('ShaderNodeMixShader'); n.put(n.map(e, 0, 1, .12, .42), m.inputs[0]); n.L.new(n.b.outputs[0], m.inputs[1]); n.L.new(t, m.inputs[2]); n.L.new(m.outputs[0], n.o.inputs[0]); return p


def ivory():
    """Grown in fine lengthwise lines, stained at the root, rubbed smooth at the point."""
    n = Mat('ivory'); r = n.attr('rest'); t = n.attr('along', False); g = n.noise(n.v('MULTIPLY', r, (5., 40., 5.)), 3., 5, .6); s = n.noise(r, 9., 4, .6); c = n.mix(n.map(g, .32, .70), '#e6d6b4', '#c9ad7d'); c = n.mix(n.map(s, .5, .72, 0, .4), c, '#a98d60'); c = n.mix(n.map(t, 0, .30, .80, 0), c, '#80613c'); return n.set(Base_Color=c, Roughness=n.map(g, .3, .7, .24, .42), Specular_IOR_Level=.5, Subsurface_Weight=.15, Subsurface_Radius=(.03, .02, .01), Normal=n.bump(n.f('ADD', g, n.f('MULTIPLY', s, .6)), .0022, .7))
def tusk(sd):
    c = spline([OE.hp(1.98, .150 * sd, 2.02), OE.hp(2.11, .205 * sd, 1.80), OE.hp(2.28, .262 * sd, 1.57), OE.hp(2.50, .296 * sd, 1.41), OE.hp(2.76, .290 * sd, 1.36), OE.hp(3.00, .235 * sd, 1.43), OE.hp(3.16, .175 * sd, 1.56)], 12); q = np.arange(len(c)) / (len(c) - 1); return c, .050 * (1 - .90 * q ** 2.1) * (1 - .10 * np.exp(-q / .12))
def eye():
    """Dark amber, a round black pupil, a wet skin over it."""
    n = Mat('eye'); a = n.attr('ir', False); r = n.attr('rest'); g = n.noise(n.v('MULTIPLY', r, (300., 300., 300.)), 1., 3); iris = n.mix(n.map(g, .35, .65), '#5e3210', '#9c6220'); iris = n.mix(n.map(a, .58, .80), iris, '#1d0f07'); c = n.mix(n.map(a, .30, .36), '#020202', iris); c = n.mix(n.map(a, .84, .98), c, '#3a2d24'); return n.set(Base_Color=c, Roughness=.16, Coat_Weight=.12, Coat_Roughness=.02, Specular_IOR_Level=.16)      # wet, but no mirror of the blue sky


# ------------------------------------------------------------------ painting by hand
class Brush:
    """Paint on a clear ground: soft uneven strokes, leaves and petals as one sets them with a finger or a frayed twig."""
    def __init__(s, x0, x1, z0, z1, d, seed=3, ss=2):
        from PIL import Image, ImageDraw
        s.x0, s.z1, s.k, s.ss = x0, z1, d * ss, ss; s.im = Image.new('RGBA', (int((x1 - x0) * d) * ss, int((z1 - z0) * d) * ss), (0, 0, 0, 0)); s.D = ImageDraw.Draw(s.im); s.g = np.random.RandomState(seed)
    def q(s, P): return [((p[0] - s.x0) * s.k, (s.z1 - p[1]) * s.k) for p in P]
    def tint(s, c): v = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) * s.g.uniform(.90, 1.08); return tuple(int(min(x, 255)) for x in v) + (255,)
    def dot(s, x, z, r, c): r *= s.g.uniform(.86, 1.12); a = np.linspace(0, 6.283, 15)[:-1]; e = 1 + s.g.normal(size=14) * .05; s.D.polygon(s.q(np.c_[x + r * e * np.cos(a), z + r * e * np.sin(a)]), fill=s.tint(c))
    def leaf(s, x, z, a, l, w, c, vein=None, bend=0.):
        u = np.linspace(0, 1, 18); e = w * np.sin(np.pi * u ** .75) ** .9; b = bend * l * u * u; X, Y = np.r_[u * l, (u * l)[::-1]], np.r_[b + e, (b - e)[::-1]]; ca, sa = math.cos(a), math.sin(a); s.D.polygon(s.q(np.c_[x + X * ca - Y * sa, z + X * sa + Y * ca]), fill=s.tint(c))
        if vein: s.line([(x + p * ca - bend * l * (p / l) ** 2 * sa, z + p * sa + bend * l * (p / l) ** 2 * ca) for p in np.linspace(.12, .82, 5) * l], w * .16, vein, .6)
    def line(s, P, w, c, end=.35):
        P = np.asarray(P, float); P = spline(np.c_[P, 0 * P[:, 0]], 14)[:, :2] if len(P) > 2 else np.linspace(P[0], P[1], 16); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; n = np.c_[-t[:, 1], t[:, 0]]; u = np.linspace(0, 1, len(P)); h = w / 2 * (end + (1 - end) * np.sin(np.pi * u) ** .6) * (1 + .10 * np.sin(u * 37 + s.g.uniform(0, 6))); s.D.polygon(s.q(np.r_[P + n * h[:, None], (P - n * h[:, None])[::-1]]), fill=s.tint(c)); return P
    def flower(s, x, z, r, n, c, c2, heart, a0=None, tip=None):
        a0 = s.g.uniform(0, 6) if a0 is None else a0
        for k in range(n): a = a0 + 2 * math.pi * k / n + s.g.normal() * .03; l = r * s.g.uniform(.94, 1.06); s.petal(x, z, a, l, r * 2.1 / n * 1.15, c); s.petal(x, z, a, l * .62, r * 1.15 / n * 1.1, c2); tip and s.dot(x + l * 1.16 * math.cos(a), z + l * 1.16 * math.sin(a), r * .055, tip)
        s.dot(x, z, r * .24, heart); [s.dot(x + r * .15 * math.cos(b), z + r * .15 * math.sin(b), r * .035, '#7b2113') for b in np.linspace(0, 6.283, 8)[:-1]]
    def petal(s, x, z, a, l, w, c): u = np.linspace(0, 1, 16); e = w * np.minimum(1, (u / .62)) ** .8 * np.sqrt(np.clip(1 - ((u - .62) / .38).clip(0) ** 2, 0, 1)); X, Y = np.r_[u * l, (u * l)[::-1]], np.r_[e, -e[::-1]]; ca, sa = math.cos(a), math.sin(a); s.D.polygon(s.q(np.c_[x + X * ca - Y * sa, z + X * sa + Y * ca]), fill=s.tint(c))
    def done(s, path, soft=1.3):
        from PIL import Image, ImageFilter
        im = s.im.resize((s.im.width // s.ss, s.im.height // s.ss), 3); a = np.asarray(im.filter(ImageFilter.GaussianBlur(soft))).astype(np.float32); wide = np.asarray(im.filter(ImageFilter.GaussianBlur(5))).astype(np.float32); al = a[..., 3:]; rgb = np.where(al > 30, a[..., :3], wide[..., :3]); Image.fromarray(np.dstack([rgb, al]).clip(0, 255).astype(np.uint8), 'RGBA').save(path); return path
WHITE, RED, PINK, OCHRE, BLUE, GREEN, LEAF = '#e9dfc8', '#a5331c', '#c4686a', '#d2952c', '#35607a', '#4a6b3c', '#6d8748'


def face_art(path):
    """A great flower on the brow, sprays over both domes, a flowering vine down the trunk between scalloped lines, sprigs on the cheeks. Flowers and lines only, large enough to be read from the street."""
    b = Brush(*OG.FACE, 1300, 5); f = b.flower; tw = lambda z: np.interp(z, [.6, 1.0, 1.5, 1.95, 2.2, 2.35], [.052, .070, .096, .135, .160, .172])
    for a in np.linspace(0, 2 * math.pi, 17)[:-1]: b.petal(.150 * math.cos(a), 2.64 + .150 * math.sin(a), a, .062, .034, OCHRE); b.petal(.150 * math.cos(a), 2.64 + .150 * math.sin(a), a, .040, .018, RED)
    for r, c, w in ((.160, WHITE, .013),): a = np.linspace(0, 2 * math.pi, 60); b.line(np.c_[r * np.cos(a), 2.64 + r * np.sin(a)], w, c, 1.)
    f(0, 2.64, .142, 10, RED, PINK, OCHRE, 0.); f(0, 2.64, .074, 8, WHITE, OCHRE, OCHRE, .2)
    for sd in (1, -1):
        S = lambda P: [(sd * p[0], p[1]) for p in P]; v = b.line(S([(.225, 2.50), (.265, 2.60), (.270, 2.71), (.225, 2.81), (.150, 2.87), (.085, 2.86)]), .013, GREEN)
        for i, k in enumerate(range(7, len(v) - 6, 11)): t = v[k + 1] - v[k]; a = math.atan2(t[1], t[0]); [b.leaf(*v[k], a + e * .85, .056, .0165, (GREEN, LEAF)[i % 2], WHITE, e * .15) for e in (1, -1)]
        f(sd * .245, 2.83, .052, 6, PINK, WHITE, OCHRE); f(sd * .085, 2.86, .040, 6, WHITE, OCHRE, RED); f(sd * .320, 2.68, .046, 6, WHITE, PINK, OCHRE)
        top = [(.330, 2.455), (.270, 2.492), (.210, 2.465), (.180, 2.395)]
        for o, c, w in ((0., WHITE, .0165), (.026, RED, .0130), (.047, OCHRE, .0110)): b.line(S([(x + o * (.3 if i < 2 else 1), z - o * .6 * (i < 2)) for i, (x, z) in enumerate(top)] + [(tw(z) + o, z) for z in np.arange(2.30, .84, -.12)]), w, c, .7)
        for z in np.arange(2.30, .86, -.062): e = tw(z); b.petal(sd * (e - .008), z, math.pi if sd > 0 else 0, .030, .023, WHITE); b.dot(sd * (e - .019), z, .0075, RED)
        v = b.line(S([(.245, 1.96), (.275, 2.05), (.275, 2.15), (.315, 2.24)]), .012, GREEN); f(sd * .318, 2.255, .050, 6, PINK, WHITE, OCHRE); f(sd * .245, 1.95, .034, 6, WHITE, OCHRE, RED)
        for k in range(7, len(v) - 4, 10): t = v[k + 1] - v[k]; a = math.atan2(t[1], t[0]); [b.leaf(*v[k], a + e * .8, .048, .0145, LEAF if e > 0 else GREEN, None, e * .2) for e in (1, -1)]
        for i, a in enumerate(np.linspace(-.15, math.pi * .95, 10)): b.dot(sd * (.315 + .088 * math.cos(a)), 2.42 + .080 * math.sin(a), .0095, WHITE if i % 2 else RED)      # a row of dots round the eye
    z = np.linspace(2.38, .86, 60); q = (2.38 - z) / 1.52; way = lambda u: .30 * tw(2.38 - 1.52 * u) * np.sin(u * 2 * math.pi * 3.5); b.line(np.c_[way(q), z], .0135, GREEN, .8)
    for i, u in enumerate((np.arange(7) + .5) / 7):
        x, zz, k = way(u), 2.38 - 1.52 * u, 1 - .42 * i / 7; sd = np.sign(x) or 1
        for e in (1, -1): b.leaf(x * .5 - sd * .060 * k, zz + e * .025, (math.pi if sd > 0 else 0) + e * .75 * sd, .062 * k, .0195 * k, (GREEN, LEAF)[i % 2], WHITE, .15 * e); b.leaf(x * .5 + sd * .030 * k, zz + e * .078 * k, math.pi / 2 * e - .5 * sd * e, .054 * k, .0160 * k, LEAF)
        f(x * .5, zz, .078 * k, (8, 6, 7)[i % 3], (RED, WHITE, PINK, OCHRE)[i % 4], (PINK, PINK, WHITE, WHITE)[i % 4], (OCHRE, RED, OCHRE, RED)[i % 4])
    return b.done(path)


def ear_art(path):
    """A band along the rim of the ear, seen flat: u runs round the edge (0 to 1), v from the root to the edge."""
    b = Brush(0, 1, 0, .3, 3000, 8, 1); b.ss = 1; k = .3; V = lambda v: v * k      # one metre of picture is the whole rim, the height is squeezed the same way
    n = 15; u = np.linspace(.04, .96, 160); wave = lambda u: V(.52 + .060 * np.sin(u * 2 * math.pi * n / 2))
    for v, c, w in ((.385, WHITE, .0038), (.655, WHITE, .0038), (.365, RED, .0026), (.675, RED, .0026)): b.line(np.c_[u, 0 * u + V(v)], w, c, 1.)
    b.line(np.c_[u, wave(u)], .0036, GREEN, 1.)
    for i in range(n):
        x = .04 + .92 * (i + .5) / n; z = V(.52 + (.045 if i % 2 else -.045)); b.flower(x, z, .0165, 7, (RED, PINK, OCHRE, BLUE)[i % 4], WHITE, OCHRE)
        for e in (1, -1): b.leaf(x + e * .018, V(.52), (0 if e > 0 else math.pi) + .5 * e * (1 if i % 2 else -1), .016, .0048, (GREEN, LEAF)[i % 2])
    for i in range(46): x = .04 + .92 * i / 45; b.petal(x, V(.69), math.pi / 2, .0085, .0075, WHITE); b.dot(x + .01, V(.345), .0018, OCHRE)
    im = b.im; b.im = im.resize((im.width, 900)); return b.done(path, .8)


# ------------------------------------------------------------------ cloth and bells on the animal
class Worn:
    """Things made once on the resting animal that go with its bones: each point keeps its own weights. hang: how freely it swings (metres from where it is held)."""
    def __init__(s, b): s.b, s.g = b, {}
    def add(s, mat, V, F, C, W, hang=0., at=None):
        V = np.asarray(V, float).reshape(-1, 3); g = s.g.setdefault(mat, dict(V=[], F=[], C=[], W=[], h=[], at=[], n=0)); m = len(V); g['V'].append(V); F = np.asarray(F); g['F'].append((F if F.shape[1] == 4 else np.c_[F, F[:, 2]]) + g['n']); g['n'] += m; C = np.asarray(C if not isinstance(C, str) else lin(C), float); g['C'].append(np.broadcast_to(C, (m, 3))); g['W'].append(np.broadcast_to(W, (m, W.shape[-1]))); g['h'].append(np.broadcast_to(hang, m)); g['at'].append(np.zeros((m, 3)) if at is None else at)
    def done(s, M):
        s.L = []
        for k, g in s.g.items(): V, W = np.concatenate(g['V']), np.concatenate(g['W']).astype(np.float32); s.L.append((Mover(flat_mesh('worn' + k, V, np.concatenate(g['F']), M[k], dict(rest=V, at=np.concatenate(g['at'])), dict(c=np.concatenate(g['C'])))), Skin(V.astype(np.float32), W), np.concatenate(g['h']), V[:, 0]))
    def at(s, r, sk, h, x): t = r['t']; w = 2 * math.pi / s.b.walk.T; P = np.array(sk(r['B']), float); P[:, 1] += h * (.050 * np.sin(w * t - 1.1 + .5 * x) + .012 * np.sin(2.7 * w * t + 2 * x)); P[:, 0] += h * (.045 * np.sin(2 * w * t - .6 + .4 * x)); return P
    def to(s, a, b): [m.to(s.at(a, sk, h, x), s.at(b, sk, h, x)) for m, sk, h, x in s.L]


def bell_shape(k=1.):
    """A cast bell with ring and clapper, hanging from the point (0, 0, 0)."""
    N_ = [(0., .020), (.02, .028), (.035, .044), (.055, .055), (.085, .060), (.115, .066), (.135, .080), (.142, .083), (.140, .074), (.11, .058), (.05, .046)]; P, F, _ = pipe(np.array([(0, 0, -z - .03) for z, _ in N_]) * k, np.array([q for _, q in N_]) * k, 26); a, f = ball((0, 0, -.158 * k), .021 * k, 12); w, h, _ = pipe(np.array([(0, 0, .012), (0, 0, -.01), (0, 0, -.035)]) * k, [.012 * k] * 3, 8); return np.concatenate([P, a, w]), np.concatenate([F, f + len(P), h + len(P) + len(a)])


def cloth_art(path, w, h, d=850, seed=11):
    """Cotton velvet, madder red, worked in yellow silk: flowering sprigs in rows, a broad dark blue border with a running vine, gold braid. h runs over the back from hem to hem."""
    b = Brush(0, w, 0, h, d, seed, 1); D = b.D; from PIL import Image, ImageFilter
    W_, H_ = b.im.size; D.rectangle([0, 0, W_, H_], fill='#861f1a'); g = b.g; rect = lambda a, e, c: D.rectangle([a * d, a * d, W_ - a * d, H_ - a * d], fill=c)
    for a, c in ((0, '#c08a2e'), (.022, '#5a1512'), (.032, '#c9953a'), (.042, '#1f3350'), (.235, '#c9953a'), (.247, '#5a1512'), (.257, '#c08a2e'), (.275, '#861f1a')): rect(a, 0, c)
    def along(L, at):
        n = max(2, round(L / .19)); u = np.linspace(.05, L - .05, 20 * n); b.line([at(x, .139 + .036 * math.sin(x / L * n * math.pi)) for x in u[::4]], .007, '#7f8f4e', 1.)
        for i in range(n):
            x = (i + .5) * L / n; e = 1 if i % 2 else -1; p = at(x, .139 - .014 * e); b.flower(*p, .050, 8, ('#d8a03a', '#c65a3a', '#e2c894')[i % 3], ('#f0d9a0', '#e8b24c', '#c65a3a')[i % 3], '#7a1d14'); [b.leaf(*at(x + s * .052, .139 + .012 * e), g.uniform(0, 6.28), .036, .010, '#7f9a58') for s in (1, -1)]
        for i in range(int(L / .03)): b.dot(*at((i + .5) * .03, .060), .0042, '#e0b456'); b.dot(*at((i + .5) * .03, .218), .0042, '#e0b456')
    along(w, lambda s, a: (s, a)); along(w, lambda s, a: (s, h - a)); along(h, lambda s, a: (a, s)); along(h, lambda s, a: (w - a, s)); y = .38; i = 0
    while y < h - .36:
        up = 1 if y > h / 2 else -1
        for x in np.arange(.37 + .075 * (i % 2), w - .33, .15):      # a sprig: stem, two leaves, a flower; it stands upright when the cloth hangs
            b.line([(x, y - .034 * up), (x + .004, y), (x, y + .012 * up)], .0052, '#c79a45', 1.); [b.leaf(x, y - .016 * up, (math.pi / 2 + s * .95) * up, .030, .0075, '#c79a45') for s in (1, -1)]; b.flower(x, y + .026 * up, .021, 6, '#e0b456', '#c65a3a', '#f0dcae')
        y += .125; i += 1
    b.im.convert('RGB').filter(ImageFilter.GaussianBlur(.8)).save(path); return path


def silk(path):
    """The great cloth: pile that takes the light from the side; the needlework stands up and shines."""
    import bpy
    n = Mat('silk'); u = n.attr('at'); r = n.attr('rest'); t = n.N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'EXTEND'; t.interpolation = 'Cubic'; n.L.new(u, t.inputs[0]); c = t.outputs[0]; x = n.node('SeparateColor', c).node.outputs; gold = n.map(n.f('SUBTRACT', x[1], n.f('MULTIPLY', x[2], 1.2)), .06, .26); th = n.node('TexWave', Vector=n.v('MULTIPLY', r, (1., 1., 1.)), Scale=130., Distortion=3., Detail=2.); dye = n.noise(r, 5., 5, .65); wv = n.noise(n.v('MULTIPLY', r, (420., 420., 420.)), 1., 2)
    n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(dye, .3, .7, .82, 1.10), n.map(wv, .3, .7, .84, 1.12))), Roughness=n.map(gold, 0, 1, .88, .42), Metallic=n.f('MULTIPLY', gold, .35), Sheen_Weight=n.map(gold, 0, 1, .35, 0.), Sheen_Roughness=.35, Specular_IOR_Level=.3, Normal=n.bump(n.f('ADD', n.f('MULTIPLY', gold, n.f('ADD', .0016, n.f('MULTIPLY', n.f('MULTIPLY', th, 1.), .0006))), n.f('ADD', n.f('MULTIPLY', wv, .0005), n.f('MULTIPLY', dye, .004))), 1., 1.)); return n.m
def thread():
    n = Mat('thread'); r = n.attr('rest'); g = n.noise(n.v('MULTIPLY', r, (420., 420., 60.)), 1., 3, .6); n.set(Base_Color=n.v('SCALE', n.col('c'), n.map(g, .3, .7, .55, 1.25)), Roughness=.75, Sheen_Weight=.25, Normal=n.bump(g, .002, 1.)); return n.m
def blossoms():
    n = Mat('blossoms'); r = n.attr('rest'); g = n.noise(r, 90., 3, .6); k = n.map(n.cracks(r, 130.), 0, .25, .45, 1.1); c = n.v('SCALE', n.col('c'), k); n.set(Base_Color=c, Roughness=.8, Sheen_Weight=.2, Subsurface_Weight=.15, Subsurface_Radius=(.01, .006, .002), Normal=n.bump(n.f('ADD', g, k), .005, 1.)); return n.m


class Tusker(OF.Tusker):
    """The old way of putting the bull into Blender, with a great cloth, a breast cloth, garland and bells instead of the small rug."""
    def __init__(s, bull, rug=None, paint=None):
        Tusker.last = s; super().__init__(bull, None, None); import bpy; [bpy.data.objects.remove(o) for o, _, _ in s.bells]; s.bells = []; s.nails(); s.worn = Worn(bull); s.outfit(bull)
    def look_out(s, sd, art):
        """Eye, lids and lashes, turned a good way forward: the skin is seen as a landscape from the side the eye looks to, the lids rise out of it and lie on the wet ball."""
        from scipy.interpolate import LinearNDInterpolator
        S = s.bull.S; an = -sd * R(TURN); T = np.array(((math.cos(an), -math.sin(an), 0), (math.sin(an), math.cos(an), 0), (0, 0, 1))); V = S['V'] @ T; N = S['N'] @ T; e0 = OE.hp(1.900, .246 * sd, 2.405) @ T; i = (np.hypot(V[:, 0] - e0[0], V[:, 2] - e0[2]) < .30) & (N[:, 1] * sd > .05) & (S['head'] > .5) & (V[:, 1] * sd > 0); q_ = np.array(S['V'])[i]; i[np.flatnonzero(i)[q_[:, 1] * sd < .08]] = False; f = LinearNDInterpolator(V[i][:, [0, 2]], V[i][:, 1] * sd); y0 = float(f(e0[0], e0[2])); R0 = .057; c = V3(e0[0], sd * (y0 - .020), e0[2]); P, F = ball((0, 0, 0), R0, 48); gaze = V3(.10, sd * .98, -.10); s.rigid(flat_mesh('eye', (P + c) @ T.T, F, eye(), dict(ir=np.arccos(np.clip((P @ gaze) / np.linalg.norm(gaze) / R0, -1, 1)), rest=P)), 'head')
        n, m = 30, 84; P = np.zeros((n, m, 3)); fo = np.zeros((n, m)); edge = np.zeros((m, 3))
        for j in range(m):
            a = 2 * math.pi * j / m; ca, sa = math.cos(a), math.sin(a); ri = np.array((.0520 * ca, (.0375 if sa > 0 else .0255) * np.sign(sa) * abs(sa) ** 1.15 - .005 * ca)); ro = np.array((.162 * ca, .144 * sa))
            for k in range(n):
                u = k / (n - 1); p = ri + (ro - ri) * u ** 1.3; d = np.hypot(*p); ys = f(e0[0] + p[0], e0[2] + p[1]); ys = y0 if np.isnan(ys) else float(ys); on = (y0 - .020) + math.sqrt(max((R0 + .004) ** 2 - min(d, R0) ** 2, 0)); w = float(OE.smooth((u - .06) / .46)); rim = .0060 * math.sin(math.pi * min(u / .12, 1)); wr = math.cos(2 * math.pi * (u * 6. + .30 * math.sin(3 * a))); am = .0036 * math.sin(math.pi * min(max(u - .08, 0) / .92, 1)); P[k, j] = (e0[0] + p[0], sd * (on * (1 - w) + (max(ys, 0) + .004 - .012 * float(OE.smooth((u - .80) / .20))) * w + rim + am * wr + (.009 if sa > 0 else .005) * math.exp(-((u - .26) / .12) ** 2)), e0[2] + p[1]); fo[k, j] = max(0, -wr) * am / .0036
            edge[j] = P[1, j]
        q = np.arange(n * m).reshape(n, m); F = np.stack([q[:-1], q[1:], np.roll(q, -1, 1)[1:], np.roll(q, -1, 1)[:-1]], -1).reshape(-1, 4); F = F if sd < 0 else F[:, ::-1]; u = np.repeat(np.linspace(0, 1, n), m); P = P.reshape(-1, 3) @ T.T; z = 0 * u; o = flat_mesh('lids', P, F, art, dict(rest=P, fold=fo.ravel() * .9 + .9 * np.exp(-u / .03), dust=.10 + .1 * u, pale=.35 * (1 - u), mud=z, head=z + 1, wet=.95 * np.exp(-(u / .16) ** 2), calm=.55 + .45 * np.exp(-u / .15), front=.5 * u)); s.sub(o, 1, 1); s.rigid(o, 'head'); g = np.random.RandomState(5 + (sd > 0)); L = []
        for k in range(46): a = g.uniform(.20, 2.95); b = edge[int(a / 2 / math.pi * m) % m]; d = V3(.55 * math.cos(a), sd * .85, .32 * math.sin(a)); l = g.uniform(.026, .050); h = np.linspace(0, 1, 6)[:, None]; v, k_, _ = pipe(b + d * l * h + V3(0, 0, -l * .75) * h ** 2, .0009 * (1 - .8 * h[:, 0]), 4); L.append((v @ T.T, k_))
        s.rigid(flat_mesh('lashes', np.concatenate([v for v, _ in L]), np.concatenate([k + 24 * i for i, (_, k) in enumerate(L)]), OF.plain('lash', '#17110d', .5)), 'head'); s.at_eye = getattr(s, 'at_eye', []) + [c @ T.T]
    def nails(s):
        """The old nails were sunk in the foot: they come forward, broad and worn, on the edge of the sole."""
        import bpy
        m = Mat('hoofnail'); r_ = m.attr('rest'); g = m.noise(m.v('MULTIPLY', r_, (70., 70., 9.)), 1., 4, .6); f = m.noise(r_, 22., 5, .68); z = m.node('SeparateXYZ', r_).node.outputs[2]; c = m.mix(m.map(g, .3, .7), '#b09a7c', '#84705a'); c = m.mix(m.map(f, .42, .66, 0, .6), c, '#6d5c4b'); c = m.mix(m.map(z, .035, .0, 0, .55), c, '#7a6248'); m.set(Base_Color=c, Roughness=m.map(g, .3, .7, .45, .7), Normal=m.bump(m.f('ADD', g, m.f('MULTIPLY', f, .8)), .003, .9)); G = np.random.RandomState(9)
        for o in [q for q in bpy.data.objects if q.name.split('.')[0] == 'nail']:      # broad low plates with a worn edge, no two alike
            P = np.array([v.co[:] for v in o.data.vertices]); c = P.mean(0); foot = (OE.FORE if c[0] > 0 else OE.HIND)[3] * [1, np.sign(c[1]), 1]; d = c - foot; d[2] = 0; d /= np.linalg.norm(d); e = np.cross((0, 0, 1), d); Q = P - c; q = np.stack([Q @ d, Q @ e, Q[:, 2]], 1); q /= np.abs(q).max(0); q = np.sign(q) * np.abs(q) ** [1., .62, .66]; wd, hg = .039 * G.uniform(.88, 1.10), .036 * G.uniform(.90, 1.08); top = np.clip(q[:, 2], 0, 1); P = foot + d * (.189 - .016 * (q[:, 2] + 1) + .010 * q[:, 0] - .010 * q[:, 1] ** 2)[:, None] + e * ((c - foot) @ e + q[:, 1] * wd * (1 - .16 * top))[:, None]; P[:, 2] = .004 + hg * (q[:, 2] + 1) + .003 * np.sin(9 * q[:, 1] + G.uniform(0, 6)) * top; o.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); a = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', P.astype(np.float32).ravel()); o.data.materials[0] = m.m; o.data.update()
    def outfit(s, b):
        S = b.S; J = list(b.J); W0 = np.asarray(S['W']); F_, lo, cell = S['torso'], S['tlo'], float(S['tcell']); field = lambda P: trilinear(F_, lo, cell, P); w = s.worn; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf, maximum_filter1d as mx
        ez = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
        def back(P): x = P[:, 0]; a, e = ez((x + .95) / .75), ez((x + .15) / .85); W = np.zeros((len(P), len(J)), np.float32); W[:, J.index('pelvis')] = 1 - a; W[:, J.index('loin')] = a * (1 - e); W[:, J.index('ribs')] = a * e; return W
        # ---- the great cloth: laid over back and sides, from the widest place on it hangs free and throws folds
        x0, x1, HEM, nx, nv = -1.26, .80, 1.02, 260, 300; X = np.linspace(x0, x1, nx); prof = []
        for x in X:
            an = np.linspace(math.pi / 2, -.5, 90); q = np.linspace(.15, 1.4, 180); d = np.stack([0 * an, np.cos(an), np.sin(an)], 1); P = np.array([x, 0, 1.95]) + q[None, :, None] * d[:, None]; f = field(P); k = np.argmax(f > .02, 1); rr = q[k]; y, z = rr * np.cos(an), 1.95 + rr * np.sin(an); j = int(np.argmax(y)); prof.append((np.r_[y[:j + 1], y[j] + .01], np.r_[z[:j + 1], HEM]))
        V, UV, H_ = np.zeros((nx, nv, 3)), np.zeros((nx, nv, 2)), np.zeros((nx, nv)); v = np.linspace(0, 1, nv); G = np.random.RandomState(4); free = np.zeros(nx); ln = np.zeros(nx)
        for i, (y, z) in enumerate(prof): l = np.r_[0, np.cumsum(np.hypot(np.diff(y), np.diff(z)))]; V[i, :, 1], V[i, :, 2] = np.interp(v * l[-1], l, y), np.interp(v * l[-1], l, z); free[i] = l[-2]; ln[i] = l[-1]
        V[..., 0] = X[:, None]; V[..., 1:] = gf(V[..., 1:], (7, 2, 0), mode='nearest'); V[..., 1] = np.maximum(V[..., 1], 0); ph = 2 * math.pi * (X[:, None] / .235 + .22 * np.sin(5.1 * X)[:, None] + .10 * np.sin(13. * X)[:, None]); L = ln.mean()
        for sd in (1, -1):
            P = V.copy(); deep = np.clip((v[None] * ln[:, None] - free[:, None] + .25) / 1.0, 0, 1) ** 1.15; p = ph + sd * .9 + .35 * np.sin(4 * v[None] + 2 * X[:, None]); own = .65 + .35 * np.sin(2.3 * X + sd)[:, None]; fo = np.sin(p) + .42 * np.sin(2 * p + .7) + .16 * np.sin(3 * p + 2); n2 = .010 * np.sin(9 * X[:, None] + 7 * v[None]) * deep; P[..., 1] += .018 + (.062 * own * (fo + .9)) * deep + n2; P[..., 0] += .045 * own * np.cos(p) * deep; P[..., 2] += .012 * np.sin(p + 1.) * deep + .02 * np.sin(3. * X[:, None]) * deep
            e = P.reshape(-1, 3); 
            for _ in range(4): f = field(e); push = np.clip(.016 - f, 0, .05); e[:, 1] += push * .7; e[:, 2] += push * np.clip(1.2 - np.abs(e[:, 1]) / .5, 0, 1)
            P = gf(e.reshape(nx, nv, 3), (1, 1, 0), mode='nearest'); P[..., 1] *= sd; u = (X - x0) / (x1 - x0); at = np.stack([np.repeat(u[:, None], nv, 1), np.repeat((.5 + .5 * sd * v)[None], nx, 0), 0 * P[..., 0]], -1).reshape(-1, 3); Fq = OC.grid_faces(nx, nv); hang = (np.clip(v[None] * ln[:, None] - free[:, None] + .1, 0, 2) * 1.).reshape(-1); Q = P.reshape(-1, 3); w.add('silk', Q, Fq, '#861f1a', back(Q * [1, 0, 1]), hang, at); N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; N *= sd * np.sign(N[:, -1, 1].mean()); w.add('lining', (P - N * .010).reshape(-1, 3), Fq[:, ::-1], '#9a6a35', back(Q * [1, 0, 1]), hang)
            edge = [P[:, -1], P[0], P[-1]]      # braid along hem and sides
            for m, E in enumerate(edge): a, f, _ = pipe(E, np.full(len(E), .010), 8); w.add('thread', a, f, '#c2913a', back(a * [1, 0, 1]), np.repeat(hang.reshape(nx, nv)[(slice(None), -1) if m == 0 else (0 if m == 1 else -1, slice(None))], 8))
            l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, -1], axis=0), axis=1))]
            for i, q in enumerate(np.arange(.02, l[-1], .034)): k = min(np.searchsorted(l, q), nx - 1); s.tassel(w, P[k, -1], .105 * G.uniform(.92, 1.08), ('#c2913a', '#8c231a', '#c2913a', '#27405e')[i % 4], back(P[k:k + 1, -1] * [1, 0, 1])[0], .8, G)
            for q in np.arange(.15, l[-1], .31): k = min(np.searchsorted(l, q), nx - 1); a, f = bell_shape(.52); w.add('bells', a + P[k, -1] + [0, sd * .02, 0], f, '#c79a45', back(P[k:k + 1, -1] * [1, 0, 1])[0], .8)
        # ---- round the neck: an embroidered breast cloth with scallops, tassels and bells; over it a garland of marigolds
        tree = cKDTree(S['V']); wt = lambda p: (lambda q: q / q.sum())(W0[tree.query(p, k=60)[1]].mean(0) * np.array([1 if j in ('ribs', 'neck', 'loin') else .0 for j in J]) + 1e-6 * np.array([j == 'ribs' for j in J]))
        def girdle(c, tip, off, n):
            a = np.linspace(-math.pi, math.pi, n + 1)[:-1]; ax = np.array((math.sin(R(tip)), 0, math.cos(R(tip)))); q = np.linspace(.12, 1.2, 260); P = []
            for t in a: d = math.sin(t) * np.array((0, 1, 0)) - math.cos(t) * ax; f = field(np.array(c) + q[:, None] * d); k = np.flatnonzero(f > off); P.append(np.array(c) + d * q[k[0] if len(k) else -1])
            return g1(np.array(P), 2, axis=0, mode='wrap')
        K = girdle((1.18, 0, 2.08), -24, .016, 360); m = len(K); low = np.abs(np.linspace(-1, 1, m + 1)[:-1]) < .62; i0 = np.flatnonzero(low); E = K[i0]; ne, nh = len(E), 46; u = np.linspace(-1, 1, ne); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; sc = np.abs(np.sin(l / .17 * math.pi)) ** .7; long = (.20 + .15 * (1 - u ** 2)) * (1 - u ** 8) + .055 * sc; h = np.linspace(0, 1, nh); pl = 2 * math.pi * l / .105; wid = 1.2
        P = E[:, None] + np.stack([0 * long[:, None] * h, 0 * long[:, None] * h, -long[:, None] * h], -1); out = np.cross(np.gradient(E, axis=0), (0, 0, 1.)); out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-9; out *= np.sign((out * (E - [1.1, 0, 2.])).sum()); P = P + out[:, None] * ((.014 * np.sin(pl) + .006 * np.sin(2 * pl + 1))[:, None] * h ** .8 + .02 * h)[..., None]; e = P.reshape(-1, 3)
        for _ in range(8):
            f = field(e); gr = np.stack([field(e + d) - f for d in np.eye(3) * .02], 1); gr /= np.linalg.norm(gr, axis=1, keepdims=True) + 1e-9; e = e + gr * np.clip(.022 - f, 0, .05)[:, None]
        P = gf(e.reshape(ne, nh, 3), (1, 1.5, 0), mode='nearest'); Wn = np.array([wt(p) for p in E]); WW = np.repeat(Wn, nh, 0); at = np.stack([np.repeat((l / l[-1])[:, None], nh, 1) * .8 + .1, np.repeat(h[None], ne, 0) * 0, 0 * P[..., 0]], -1); at[..., 1] = (1 - h)[None] * long[:, None] / 4.9 + .0; at = at.reshape(-1, 3); w.add('silk', P.reshape(-1, 3), OC.grid_faces(ne, nh), '#861f1a', WW, np.tile(h * .5, ne), at); a, f, _ = pipe(P[:, -1], np.full(ne, .008), 8); w.add('thread', a, f, '#c2913a', np.repeat(Wn, 8, 0), .5)
        for i, q in enumerate(np.arange(.03, l[-1], .040)): k = min(np.searchsorted(l, q), ne - 1); s.tassel(w, P[k, -1], .08, ('#c2913a', '#8c231a')[i % 2], Wn[k], .5, G)
        for i, q in enumerate(np.arange(.085, l[-1], .17)): k = min(np.searchsorted(l, q), ne - 1); a, f = bell_shape(.72); w.add('bells', a + P[k, -1] + out[k] * .03 + [0, 0, .02], f, '#c79a45', Wn[k], .5)
        Kw = np.array([wt(p) for p in K]); a, f, _ = pipe(np.r_[K, K[:1]], np.full(m + 1, .024), 10); w.add('thread', a, f, '#c2913a', np.repeat(np.r_[Kw, Kw[:1]], 10, 0))
        u0, f0 = ball((0, 0, 0), 1., 14); bu = (1 + .13 * np.sin(u0[:, 0] * 11) * np.sin(u0[:, 1] * 11 + 1) * np.sin(u0[:, 2] * 11 + 2))[:, None]; Q = girdle((1.26, 0, 2.08), -15, .050, 360); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        for i, q in enumerate(np.arange(0, l[-1], .052)): k = min(np.searchsorted(l, q), len(Q) - 1); p = Q[k] - [0, 0, .05 * (1 - abs(2 * q / l[-1] - 1))]; rr = G.uniform(.030, .037); w.add('blossoms', u0 * bu * rr @ OF.rot('xyz'[i % 3], G.uniform(0, 360))[:3, :3].T + p, f0, lin(('#d97a08', '#e39a10', '#d97a08', '#c4540a')[i % 4]) * G.uniform(.9, 1.08), wt(p), .1)
        art = os.path.join(OF.CAST, 'greatcloth.png'); os.path.exists(art) or cloth_art(art, x1 - x0, 2 * L); m_ = Mat('lining'); m_.set(Base_Color=m_.col('c'), Roughness=.9); w.done(dict(silk=silk(art), lining=m_.m, thread=thread(), bells=s.brass(), blossoms=blossoms())); print('dressed', flush=True)
    def tassel(s, w, p, l, c, W, hang, g):
        """A knot and a skirt of threads."""
        a = g.uniform(0, 6.28); P, F, _ = pipe([(0, 0, .004), (0, 0, -.008), (0, 0, -.016), (0, 0, -.022), (0, 0, -.028), (0, 0, -l * .6), (0, 0, -l)], [.003, .010, .010, .006, .010, .0135, .0155], 9); P[:, :2] *= (1 + .18 * np.sin(5 * np.arctan2(P[:, 1], P[:, 0]) + a))[:, None]; P = P + np.asarray(p) + np.array([g.normal() * .05, g.normal() * .05, 0]) * P[:, 2:]; w.add('thread', P, F, lin(c) * g.uniform(.85, 1.12), W, hang)
    def to(s, a, b): super().to(a, b); s.worn.to(a, b)


def paint_face(b, art):
    """After the animal is built: which skin is trunk, front, leg or bare; the eyes turned a little forward, wet, with a point of light."""
    import bpy
    o = next(q for q in bpy.data.objects if q.name.startswith('hide')); S = b.S; V, N = np.asarray(S['V'], float), np.asarray(S['N'], float); x, y, z = V.T; tr = np.clip(np.asarray(S['trunk'], float), 0, 1); hd = np.asarray(S['head'], float); al = b.along; front = np.clip(N[:, 0] * 1.6 - .10, 0, 1); leg = sm(1.45, 1.05, z) * (1 - np.clip(tr + hd, 0, 1))
    put(o, 'tr', np.clip(tr + hd * sm(1.98, 2.14, x) * sm(2.50, 2.25, z), 0, 1)); put(o, 'front', front); put(o, 'ring', np.interp(al, [-.35, 0, .5, 1.1, 1.7, 2.], [-9, 0, 14, 36, 62, 78])); put(o, 'limb', leg)
    put(o, 'pale', np.clip(tr * (.10 + .90 * sm(1.75, .55, z)) * np.clip(.35 + N[:, 0], 0, 1) + .55 * hd * np.exp(-((z - 2.22) / .12) ** 2) * sm(.18, .30, np.abs(y)) + .35 * hd * sm(1.95, 1.75, z), 0, .56)); dust = np.clip(N[:, 2] * 1.2, 0, 1) * .45 + .10; put(o, 'dust', dust); put(o, 'mud', .55 * sm(.45, .0, z) * (1 - tr)); put(o, 'fold', np.asarray(S['fold']) * (1 - .6 * tr))
    put(o, 'calm', np.clip(sum(np.exp(-(np.linalg.norm(V - e, axis=1) / .115) ** 2) for e in Tusker.last.at_eye) * 1.05, 0, 1))
    own = lambda k: [q for q in bpy.data.objects if q.name.split('.')[0] == k]
    c = bpy.data.collections.new('eyes'); l = bpy.data.lights.new('wet', 'POINT'); l.energy, l.shadow_soft_size, l.color = 190., .12, (1., .93, .82); h = bpy.data.objects.new('wet', l); bpy.context.scene.collection.objects.link(h); h.location = (9.5, -3.4, 3.7); h.light_linking.receiver_collection = c; h.visible_volume_scatter = False
    for q in own('eye'): c.objects.link(q)


# ------------------------------------------------------------------ masonry
def ashlar(name='ashlar'):
    """Squared sandstone that has stood for some hundred years: no two stones of one tone, chipped edges, rain stains, lichen, moss low down. To the right of the gate old plaster lies over brick and has come off in places. at: place counted in stones, along and up; b: 1 where nothing is jointed (carving)."""
    n = Mat(name); p = n.node('NewGeometry', out=0); M = lambda a, b: n.f('MULTIPLY', a, b); add = lambda a, b: n.f('ADD', a, b); x = n.node('SeparateXYZ', n.attr('at')).node.outputs; one = n.attr('b', False); row = n.f('FLOOR', x[1]); rnd = lambda v: n.node('TexWhiteNoise', v, noise_dimensions='3D', out=0); X = n.node('SeparateXYZ', p).node.outputs; S = lambda q, lo, hi, c=0., d=1.: n.map(q, lo, hi, c, d, 'SMOOTHSTEP')
    u = add(x[0], add(M(rnd(n.node('CombineXYZ', row, 7.3, 0.)), 3.), M(n.f('SINE', add(M(x[0], 1.9), M(row, 2.4))), .22))); col = n.f('FLOOR', u); fu, fv = n.f('FRACT', u), n.f('FRACT', x[1]); half = lambda q, w: M(n.f('SUBTRACT', .5, n.f('ABSOLUTE', n.f('SUBTRACT', q, .5))), w); g = n.noise(p, 30., 6, .64); f = n.noise(p, 3.2, 7, .62); big = n.noise(p, .62, 5, .6); sp = n.noise(p, 210., 2, .5); mid = n.noise(p, 9.5, 5, .68)
    d = add(n.f('MINIMUM', half(fu, .72), half(fv, .40)), M(n.f('SUBTRACT', n.noise(p, 17., 4, .65), .5), .013)); d = n.f('MAXIMUM', d, M(one, 1.)); joint = S(d, .0025, .0065, 1., 0.); id_ = n.node('CombineXYZ', col, row, 3.7); k1, k2, k3 = rnd(id_), rnd(n.node('CombineXYZ', col, row, 9.1)), rnd(n.node('CombineXYZ', col, row, 5.5))
    chip = M(S(n.f('SUBTRACT', M(n.f('SUBTRACT', mid, .47), .20), d), -.006, .004), n.map(k3, .25, .6)); chip = M(chip, n.f('SUBTRACT', 1., one))          # broken edges, some stones more than others
    ramp = n.mix(k1, '#ab8a64', '#d6b88e'); ramp = n.mix(S(k2, .60, 1., 0, .55), ramp, '#b08260'); ramp = n.mix(S(k3, .70, 1., 0, .5), ramp, '#8c8069'); ramp = n.mix(one, ramp, '#c8a273'); base = n.v('SCALE', ramp, M(n.map(f, .28, .72, .70, 1.16), M(n.map(g, .3, .7, .86, 1.10), n.map(sp, .3, .7, .92, 1.06)))); veins = n.noise(n.v('ADD', n.v('MULTIPLY', p, (1.2, 1.2, 9.)), n.v('SCALE', id_, 3.1)), 1.3, 5, .6); base = n.mix(n.map(veins, .5, .72, 0, .35), base, '#8f6442'); base = n.mix(M(chip, .8), base, n.v('SCALE', ramp, n.map(g, .3, .7, .45, .95))); base = n.mix(M(joint, .9), base, '#54402c')
    # plaster over brick, right of the frame of the gate and on the tower
    right = M(S(X[1], 3.30, 3.40), S(X[2], 1.72, 1.80)); right = M(M(right, S(X[2], 9.30, 9.22)), n.f('SUBTRACT', 1., one)); flat = n.v('MULTIPLY', n.attr('at'), (.72, .40, 1.)); bk = n.node('TexBrick', n.v('ADD', flat, n.v('SCALE', n.noise(p, 1.4, 3, out=1), .022))); q = bk.node; [n.put(v, q.inputs[k]) for k, v in dict(Color1=(.0, .0, .0), Color2=(1., 1., 1.), Mortar=(.5, .5, .5), Scale=1.).items()]; q.inputs['Brick Width'].default_value = .235; q.inputs['Row Height'].default_value = .068; q.inputs['Mortar Size'].default_value = .0075; q.inputs['Mortar Smooth'].default_value = .4
    br = n.v('SCALE', n.mix(n.node('RGBToBW', bk), '#743f2c', '#a8684a'), n.map(g, .3, .7, .62, 1.2)); br = n.mix(q.outputs[1], br, '#9c886a'); wash = n.v('SCALE', n.mix(n.map(big, .35, .65), '#cdb48c', '#b99a72'), M(n.map(f, .28, .72, .78, 1.12), n.map(g, .3, .7, .92, 1.06))); cr = S(n.cracks(n.v('ADD', p, n.v('SCALE', n.noise(p, 2.4, 4, out=1), .5)), 1.5), 0., .010, 1., 0.); wash = n.mix(M(cr, n.map(f, .42, .6, 0, .7)), wash, '#5a4835'); bare = S(add(add(big, M(n.f('SUBTRACT', f, .5), .55)), M(n.f('SUBTRACT', g, .5), .10)), .525, .545); lip = M(S(add(add(big, M(n.f('SUBTRACT', f, .5), .55)), M(n.f('SUBTRACT', g, .5), .10)), .500, .525), n.f('SUBTRACT', 1., bare)); wall = n.mix(bare, n.mix(M(lip, .5), wash, '#dcc7a2'), br); base = n.mix(right, base, wall)
    # water, soot, lichen, moss, over all of it
    run = n.noise(n.v('MULTIPLY', p, (5., 5., .20)), 1., 6, .66); under = n.f('MAXIMUM', S(X[2], 7.4, 9.3), S(X[2], .4, 1.6, .25, .6)); base = n.mix(M(S(run, .50, .70), n.map(under, 0, 1, .34, .72)), base, '#4e3d2c'); base = n.mix(S(n.noise(p, 1.15, 6, .7), .56, .74, 0, .36), base, '#5f4c38'); base = n.mix(M(S(n.noise(p, 13., 4, .6), .64, .70), S(n.noise(p, .9, 3), .48, .62, 0, .55)), base, '#b9b292')
    low = add(S(X[2], 1.35, .10), M(n.f('SUBTRACT', f, .5), 1.1)); moss = M(S(add(low, add(M(joint, .25), M(chip, .2))), .55, .98), n.map(mid, .36, .58)); base = n.v('SCALE', base, n.map(X[2], 0., .9, .70, 1.)); base = n.mix(M(moss, .80), base, n.mix(n.map(g, .35, .65), '#46542a', '#6d7a3c'))
    tool = n.noise(n.v('ADD', n.v('MULTIPLY', n.attr('at'), (34., 150., 1.)), n.v('SCALE', id_, 5.)), 1., 3, .6); st = add(M(tool, .0026), add(M(S(d, .003, .026), .0095), add(M(chip, -.011), M(k2, .004)))); pl = add(M(bare, -.020), M(M(q.outputs[1], bare), -.008)); st = add(M(st, n.f('SUBTRACT', 1., right)), M(pl, right)); h = add(add(M(f, .014), M(g, .0050)), add(st, M(moss, .006))); return n.set(Base_Color=base, Roughness=n.map(g, .3, .7, .74, .94), Specular_IOR_Level=.3, Normal=n.bump(h, 1., 1.))


real = {k: getattr(OG, k) for k in ('blocks', 'plate', 'extra', 'front', 'body', 'townwall', 'street', 'noisy', 'LIME', 'shade')}
def smooth_stones(fn):
    """Runs an old wall builder without its stones, lime and bricks: the joints come from ashlar()."""
    def go(m, ms):
        bx = PA.boxes; PA.boxes = lambda name, L, mat: bx(name, [q for q in L if name != 'mass' or abs(q[0] + OG.DEEP_ + .5) > .01], mat)      # the passage is open at the far end: one sees the street of the town
        flat = lambda u, v, *a, **k: (np.ones(np.broadcast(u, v).shape), np.full(np.broadcast(u, v).shape + (3,), .5)); pl = lambda name, P, U, V, C, bare, m, flip=False: real['plate'](name, P, U / .72, V / .40, C, 0 * np.broadcast_arrays(U, P[..., 0])[0], m, flip); OG.blocks = flat; OG.plate = pl; OG.noisy = lambda *a, **k: .35 * real['noisy'](*a, **k); OG.extra = lambda o, f: real['extra'](o, lambda P: (lambda at, b: (at / [.72, .40, 1.], 0 * b))(*f(P)))
        try: fn(m, ms)
        finally: PA.boxes = bx; [setattr(OG, k, real[k]) for k in ('blocks', 'plate', 'extra', 'noisy')]
    return go
def front(m, ms):
    import inspect, textwrap
    q = textwrap.dedent(inspect.getsource(real['front']))
    for a, b in (('cell = .022', 'cell = .0135'), ('1 - np.exp(-joint / .014)) + .02 * own', '1 - np.exp(-joint / .006)) + .012 * own'), ('vou * (.055', '(sm(.095, .130, a) * sm(.440, .400, a)) * (.055'), ('extra(o, lambda P: (np.stack([P[:, 1] + 30, P[:, 2], 0 * P[:, 0]], 1), pick2(P, U, V, bare)))', 'extra(o, lambda P: (np.stack([np.where(pick2(P, U, V, vou), pick2(P, U, V, s_ / .33 + 300 * (U > 0)), (P[:, 1] + 30) / .72), np.where(pick2(P, U, V, vou), .5, P[:, 2] / .40), 0 * P[:, 0]], 1), pick2(P, U, V, np.where((np.abs(a - .11) < .030) | (np.abs(a - .42) < .030) | (vou & (np.abs(U) < .022)), 1., np.where(vou, 0., np.clip(carve[..., 0] * 1.5, 0, 1))))))')): assert q.count(a) == 1, a; q = q.replace(a, b)
    d = dict(vars(OG)); d['blocks'] = lambda u, v, *a, **k: (np.ones(u.shape), np.full(u.shape + (3,), .5)); d['noisy'] = lambda *a, **k: .35 * real['noisy'](*a, **k); exec(q, d); d['front'](m, ms)


def street(ms):
    """Old slabs with worn round edges, hardly any sand, and a little grass in the joints where nobody treads."""
    import inspect, textwrap, bpy
    q = textwrap.dedent(inspect.getsource(real['street']))
    for a, b in (('blocks(Y + 50, X + 40 + .05 * np.sin(Y * .9), .66, .44, 5, .010)', 'SLAB(X, Y)'), ('sand = -.024 +', 'sand = -.035 +'), ('range(3200)', 'range(420)'), ("'#8f7a60', '#9c8668', '#82705a', '#a48e70'", "'#9c8263', '#ad9270', '#8b735a', '#b79b78'")): assert q.count(a) == 1, a; q = q.replace(a, b)
    SLAB = lambda X, Y: real['blocks'](Y + 50, X + 40 + .05 * np.sin(Y * .9), .92, .62, 5, .012); d = dict(vars(OG)); d['SLAB'] = SLAB; exec(q, d); d['street'](ms)
    g = np.random.RandomState(3); n = 150000; x, y = g.uniform(-3, 9.5, n), g.uniform(-6.5, 4.6, n); k = SLAB(x, y)[0]; far = speck(np.stack([x, y, 0 * x], 1), .8); ok = (k < .003) & (far + .25 * np.clip(np.abs(y) - 1., 0, 3) / 3 > .62); x, y = x[ok], y[ok]; print('grass in the joints:', len(x)); V, F, C, c = [], [], [], 0; pal = [lin(q) for q in ('#5d7232', '#748a3e', '#8f8f4a', '#4c6230')]
    for a, b in zip(x, y):
        for _ in range(g.randint(5, 13)):
            t = g.uniform(0, 6.28); l = g.uniform(.03, .105); e = V3(-math.sin(t), math.cos(t), 0) * g.uniform(.0012, .0026); o = V3(math.cos(t), math.sin(t), 0); p = V3(a, b, -.035) + o * g.uniform(0, .015); le = g.uniform(.1, .9); q = [p, p + V3(0, 0, l * .55) + o * l * .2 * le, p + V3(0, 0, l) * (1 - .3 * le) + o * l * .7 * le]; V += [q[0] - e, q[0] + e, q[1] + e * .8, q[1] - e * .8, q[2], q[2]]; F += [(c, c + 1, c + 2, c + 3), (c + 3, c + 2, c + 4, c + 5)]; C += [pal[g.randint(4)] * g.uniform(.7, 1.2)] * 6; c += 6
    m = Mat('jointgrass'); q = m.col('c'); m.set(Base_Color=q, Roughness=.6); t = m.node('BsdfTranslucent', q); xx = m.N.new('ShaderNodeMixShader'); xx.inputs[0].default_value = .4; m.L.new(m.b.outputs[0], xx.inputs[1]); m.L.new(t, xx.inputs[2]); m.L.new(xx.outputs[0], m.o.inputs[0]); V and flat_mesh('jointgrass', V, F, m.m, cols=dict(c=np.array(C)), smooth=False)


def creeper():
    """Jasmine that has climbed up the corner between gate and tower: woody stems, thousands of leaves, small white flowers."""
    import bpy
    g = np.random.RandomState(17); V, F, C, k = [], [], [], 0; P_, Q_, o = [], [], 0; pal = [lin(c) for c in ('#4d6a2c', '#5f7d36', '#3f5826', '#7d8f45', '#8a8a48')]
    def stem(y, z, a, l, r, deep):
        nonlocal o, k
        n = max(int(l / .09), 4); pts = [(y, z)]
        for _ in range(n): a += g.normal() * .20 + (math.pi / 2 - a) * .05; y += .09 * math.cos(a); z += .09 * math.sin(a); y = min(max(y, 3.62), 5.02); pts.append((y, z))
        pts = np.array(pts); p = np.c_[np.full(len(pts), .17) + .02 * np.sin(np.arange(len(pts)) * .7 + y), pts]; v, f, _ = pipe(p, np.linspace(r, r * .4, len(p)), 6); P_.append(v); Q_.append(f + o); o += len(v)
        for i in range(1, len(p)):
            dense = 9 if deep else 4
            for _ in range(g.randint(dense // 2, dense + 5)):
                c = p[i] + [g.uniform(.01, .11), g.normal() * .085, g.normal() * .085]; d = V3(g.normal() * .3 + .25, g.normal() * .8, -.9); d /= np.linalg.norm(d); w = np.cross(d, V3(1, g.normal() * .5, g.normal() * .4)); w /= np.linalg.norm(w); l_ = g.uniform(.035, .075); u = np.cross(w, d) * .12; V.extend([c, c + (d * .45 + w * .40 + u) * l_, c + d * l_, c + (d * .45 - w * .40 + u) * l_]); F.append((k, k + 1, k + 2, k + 3)); C.extend([pal[g.randint(5)] * g.uniform(.65, 1.2)] * 4); k += 4
                if g.rand() < .009:
                    for b in range(5): e = V3(.2, math.cos(b * 1.257), math.sin(b * 1.257)) * .018; q = V3(0, -e[2], e[1]) * .5; c2 = c + [.05, 0, 0]; V.extend([c2, c2 + e * .6 + q, c2 + e * 1.15, c2 + e * .6 - q]); F.append((k, k + 1, k + 2, k + 3)); C.extend([lin('#efe8d2')] * 4); k += 4
        if deep < 3:
            for i in range(4, len(pts), 5):
                if g.rand() < .58: stem(*pts[i], a + g.choice((-1, 1)) * g.uniform(.5, 1.2), l * g.uniform(.25, .5), r * .5, deep + 1)
    for y, l in ((4.78, 7.4), (4.92, 4.3)): stem(y, -.05, math.pi / 2 + g.normal() * .1, l, .020, 0)
    m = Mat('jasmine'); c = m.col('c'); m.set(Base_Color=c, Roughness=.5, Specular_IOR_Level=.35); t = m.node('BsdfTranslucent', c); x = m.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .35; m.L.new(m.b.outputs[0], x.inputs[1]); m.L.new(t, x.inputs[2]); m.L.new(x.outputs[0], m.o.inputs[0]); flat_mesh('jasmine', V, F, m.m, cols=dict(c=np.array(C)), smooth=False); flat_mesh('jasminewood', np.concatenate(P_), np.concatenate(Q_), OF.plain('jasminewood', '#5c4936', .9, .01, 30))


def lived_in(M):
    """The house seen through the passage is lived in: cloths over the rail of the balcony, an awning over the door, pots with green, a tree beside it. No people: the owner wants the gate empty of them."""
    import bpy, opening_better_field as BF
    S_ = []; mine = set(bpy.data.objects); wave = lambda U, V, k: .030 * np.sin(U * 17 + k) * V + .018 * np.sin(U * 31 + 2 * k) * V
    for i, (y, w, l, a, b, st) in enumerate(((.62, .78, 1.55, '#b3382a', '#e0b04a', .16), (1.62, .62, 1.15, '#d9a33c', '#8a2f22', .14))): f = lambda U, V, y=y, w=w, l=l, i=i: np.stack([-12.36 + .05 * (1 - np.clip(V * 8, 0, 1)) * -3 + wave(U, V, i), y + w * (U - .5), 4.10 - l * V], -1); S_.append(OG.Sail('railcloth', f, lambda U, V: V ** 1.3, OG.cotton('railcloth%d' % i, a, b, st), (w, l), 44, 40, 60 + i, .035, (1, .1, 0), 3.5))
    f = lambda U, V: np.stack([-13.45 + 1.15 * V, -1.55 + 1.75 * U, 2.85 - .55 * V - .10 * np.sin(math.pi * U) * V], -1); S_.append(OG.Sail('doorawning', f, lambda U, V: V * np.sin(math.pi * U), OG.cotton('doorawning', '#cfae74', '#a8402c', .28), (1.75, 1.15), 40, 30, 77, .025)); OG.PA.boxes('awningpoles', [(-12.34, -12.29, y, y + .05, 0, 2.3, lin('#6a4a2e')) for y in (-1.57, .17)], OG.timber('awningpole', 'z'))
    g = np.random.RandomState(4); G = BF.Grove.__new__(BF.Grove); G.bark = OF.plain('courtbark', '#57432f', .95, .03, 9); n = Mat('courtleaf'); c = n.col('c'); n.set(Base_Color=c, Roughness=.55); t = n.node('BsdfTranslucent', n.mix(1., c, '#eef09a', 'MULTIPLY')); x = n.N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .45; n.L.new(n.b.outputs[0], x.inputs[1]); n.L.new(t, x.inputs[2]); n.L.new(x.outputs[0], n.o.inputs[0]); G.leaf = n.m; G.k = {k: [G.plant(k, np.random.RandomState(31))] for k in ('tamarind', 'shrub')}; G.put('tamarind', -11.9, -3.15, .62, 1., 0, 0.)
    prof = [(0, .10), (0, .15), (.10, .20), (.22, .22), (.30, .20), (.33, .23), (.345, .21), (.30, .17)]
    for x_, y, z, k in ((-12.5, .55, 0, 1.15), (-12.45, 1.15, 0, .95), (-12.6, 1.75, 0, 1.2), (-12.35, -1.9, 0, 1.1), (-12.62, .22, 3.30, .5), (-13.2, -1.3, 3.55, .7), (-13.2, -.4, 3.55, .6)): P, F = OG.lathe([(h * k, r_ * k) for h, r_ in prof], 26); flat_mesh('flowerpot', P + [x_, y, z], F, OF.plain('flowerpot', '#a5573a', .85, .004, 20)); G.put('shrub', x_, y, .42 * k, g.uniform(0, 6), 0, z + .30 * k)
    return S_, [o for o in bpy.data.objects if o not in mine]


def breath():
    """A little golden morning haze in the passage: light without any edge, strongest in the middle of the passage and high up, nothing at the feet."""
    n = Mat('beambreath'); X = n.node('SeparateXYZ', n.node('NewGeometry', out=0)).node.outputs; M = lambda a, b: n.f('MULTIPLY', a, b); bell = lambda q, m, w: n.f('EXPONENT', M(n.f('POWER', n.f('DIVIDE', n.f('SUBTRACT', q, m), w), 2.), -1.)); d = M(M(bell(X[0], -5.2, 2.1), bell(X[1], .1, 1.35)), M(bell(X[2], 3.0, 1.55), n.map(X[2], .5, 1.7, kind='SMOOTHSTEP'))); e = n.node('Emission', (1., .66, .34), M(d, float(os.environ.get('BREATH', .060)))); n.L.new(e, n.o.inputs['Volume']); [n.L.remove(q) for q in list(n.o.inputs[0].links)]
    lo, hi = (-11.5, -3.9, .3), (.6, 4.1, 7.4); o = flat_mesh('breath', [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)), n.m, smooth=False); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


def shade(M):
    """Curtains and roof of the seat: the gold on them is thread that stands up and shines."""
    real['shade'](M); m = Mat('drawn'); c, rs = m.col('c'), m.attr('rest'); x = m.node('SeparateColor', c).node.outputs; gold = m.map(m.f('SUBTRACT', x[1], m.f('MULTIPLY', x[2], 1.5)), .05, .16); wv = m.noise(m.v('MULTIPLY', rs, (260., 260., 420.)), 1., 3, .6); cr = m.noise(m.v('MULTIPLY', rs, (11., 11., 2.2)), 1., 4, .55); m.set(Base_Color=m.v('SCALE', c, m.f('MULTIPLY', m.map(wv, .35, .65, .50, .78), m.map(cr, .3, .7, .82, 1.1))), Roughness=m.map(gold, 0, 1, .85, .40), Metallic=m.f('MULTIPLY', gold, .5), Sheen_Weight=.25, Sheen_Roughness=.35, Specular_IOR_Level=.25, Normal=m.bump(m.f('ADD', m.f('MULTIPLY', wv, .0009), m.f('ADD', m.f('MULTIPLY', gold, .0022), m.f('MULTIPLY', cr, .012))), 1., 1.)); M['drawn'] = m.m


def draw(what, frames):
    """The old scene with the parts of this file in it."""
    E = os.environ
    if not E.get('OLD'):
        for k, v in dict(AIR='.0011', GLOW='170', DUST='.0', EXPOSURE='-.55', WARM='6400').items(): E.setdefault(k, v)
        OF.hide_mat, OF.ear_mat, OF.ivory_mat, OF.eye_mat, OF.tusk = hide, ear_mat, ivory, eye, tusk; OG.Tusker, OG.tusk, OG.crown, OG.paint_face, OG.shade = Tusker, tusk, crown, paint_face, shade
        os.makedirs(OF.CAST, exist_ok=True); FACE_PNG[0], EAR_PNG[0] = os.path.join(OF.CAST, 'face_new.png'), os.path.join(OF.CAST, 'ear_new.png'); face_art(FACE_PNG[0]); ear_art(EAR_PNG[0]); OG.face_art = lambda p: p
        OG.bull3 = lambda: OG.Calm(OG.WALK4, CELL, OF.CAST, OE.Dress(), OC.Wind((-.9, -.5, 0), .35, 2))
        OG.wallstuff = ashlar; OG.front, OG.street = front, street; OG.body, OG.townwall = smooth_stones(real['body']), smooth_stones(real['townwall'])
        old_shops = OG.shops; court = []
        def shops(M, ms): S_ = old_shops(M, ms); L, own = lived_in(M); court.extend(own); creeper(); return S_ + L
        OG.shops = shops; h = OG.hairs; OG.hairs = lambda b, tk: h(b, tk, 260)
    if E.get('VIEW') == 'feet': OG.eye_at = lambda t: OF.look(V3(9.3, -2.9, .75), V3(1.6, -.15, 1.35))
    if E.get('VIEW') == 'head': OG.eye_at = lambda t: OF.look(V3(7.05, -1.95, 1.4), V3(2.9, .0, 2.25))
    def light(s):
        import bpy
        if E.get('OLD') or s.get('lit'): return
        s['lit'] = 1          # called before every picture: sun and lamps are set only once, or each picture of a run is brighter than the last
        s.view_settings.look = E.get('LOOKS', 'AgX - Medium High Contrast'); next(q for q in s.world.node_tree.nodes if q.type == 'BACKGROUND').inputs[1].default_value = float(E.get('SKY', .31)); bpy.data.objects['sun'].data.energy *= float(E.get('SUN', 1.4)); bpy.context.scene.camera.data.dof.aperture_fstop = 5.
        from mathutils import Matrix
        for name, size, e, at, to in (('deep', 4., 60., (-6.9, .6, 4.9), (-3.2, -.4, 1.4)), ):      # a soft light in the vault
            l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = e; l.color = (1., .78, .55); o = bpy.data.objects.new(name, l); s.collection.objects.link(o); o.matrix_world = Matrix(OF.look(at, to).tolist()); o.visible_camera = False
        c = bpy.data.collections.new('court')          # the morning sun on the house in the street behind: the gate does not stand in its way
        for o in set(court) | {o for o in bpy.data.objects if o.name.startswith('gatetown')}: c.objects.link(o)
        l = bpy.data.lights.new('courtsun', 'SUN'); l.angle = R(.9); l.energy = float(E.get('LANE', 9.)); l.color = (1., .80, .56); o = bpy.data.objects.new('courtsun', l); s.collection.objects.link(o); o.matrix_world = Matrix(OF.look((math.cos(R(38)), math.sin(R(38)), .62), (0, 0, 0)).tolist()); o.light_linking.receiver_collection = c; o.light_linking.blocker_collection = c
        breath(); s.render.motion_blur_shutter = .22
        if E.get('VIEW'): bpy.context.scene.camera.data.lens = 40
    OG.shoot = shutter(OF, light=light); OG.draw_gate(frames)
