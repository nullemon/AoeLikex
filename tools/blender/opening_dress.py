"""The riders of the gallop, properly dressed. No two alike.

    clothe(rider, i)      gives the man of a Rider (opening_army.py) new skin, face, beard, coat, trousers, shoes, belt, sash and turban or helmet
    stuffs(M)             the cloths themselves: woven borders, small prints, quilting, mail

The clothes are cut on the seated man, not on a standing one: the bones of the middle of his ride are laid down first, body, horse and cloth are distance fields around them.
So the coat falls over the thigh, lies on the horse behind the saddle, and hardly has to stretch when he moves. What is loose (hem, ends of sash and turban) flies by itself with the stride.
Every cloth carries its own measure: rest = (along the weave, across the weave, distance from the border), in metres.
"""
import math
import numpy as np
from opening_elephant import smin, cone, egg, nets, trilinear, speck, spline, rot, move, Skin, V3, R
from opening_people import J, S0, E0, W0, H0, K0, A0, HEADC, closed, face, smooth_w, lin3, grid

FPS = 24
JJ = J + ['horse']
# coat: cloth, print, border; kind of print; over: what is worn over the coat; head; legs; sash; turban; beard and its colour; skin; length of the hem below the knee
MEN = [
    dict(coat='#8f2a20', ink='#e6cf98', edge='#c08a34', edge2='#5a1512', print='buti', over=None, head='turban', legs='#cbbd9b', sash='#2c4a5e', sash2='#d8b765', turban='#cf7a1e', turban2='#f0c768', beard='full', hair='#2a211b', grey=.30, skin='#8a5636', hem=.15, wide=1.05),
    dict(coat='#d3c5a4', ink='#8a3a2a', edge='#7e2a20', edge2='#d8b765', print='vine', over='mail', head='helmet', legs='#7d6a4a', sash='#8a2a1e', sash2='#dfc07a', turban='#8a2a1e', turban2='#dfc07a', beard='full', hair='#17110d', grey=0., skin='#7a4a2e', hem=.12, wide=1.),
    dict(coat='#c9a24c', ink='#7a2a1c', edge='#6d2018', edge2='#e6cf98', print='stripe', over='quilt', quilt='#33485c', head='turban', legs='#d2c6a8', sash='#a03a22', sash2='#e3c883', turban='#d9ccac', turban2='#9a3020', beard='short', hair='#1a130e', grey=0., skin='#94603c', hem=.10, wide=.98),
    dict(coat='#b7823a', ink='#5e2418', edge='#7a2a1e', edge2='#ecd9a6', print='dots', over='mail', head='helmet', legs='#b9ab88', sash='#3d5a48', sash2='#d8b765', turban='#7a2030', turban2='#dfc07a', beard='full', hair='#1b140f', grey=.1, skin='#845233', hem=.13, wide=1.),
    dict(coat='#4e6350', ink='#dcc894', edge='#b98a3a', edge2='#2d3a2e', print='buti', over=None, head='turban', legs='#c5b793', sash='#96301f', sash2='#e3c883', turban='#8e2a1f', turban2='#dcb45e', beard='moustache', hair='#19120d', grey=0., skin='#8c5a39', hem=.16, wide=1.06),
    dict(coat='#cfc0a0', ink='#3c5468', edge='#33485c', edge2='#cfa64e', print='buti', over='quilt', quilt='#7e2f22', head='turban', legs='#8f7f5c', sash='#c08a34', sash2='#6d2018', turban='#d08a2a', turban2='#7a2018', beard='full', hair='#6b6054', grey=.6, skin='#7d4d30', hem=.12, wide=1.),
    dict(coat='#7c3f52', ink='#e2cd9c', edge='#c79a44', edge2='#4a1f2e', print='dots', over=None, head='turban', legs='#cbbd9b', sash='#cfa64e', sash2='#7a2018', turban='#e0d4b6', turban2='#b98a3a', beard='short', hair='#1a130e', grey=0., skin='#90603f', hem=.14, wide=1.02),
    dict(coat='#a8512c', ink='#ecd9a6', edge='#6d2018', edge2='#dcb45e', print='stripe', over='mail', head='turban', legs='#a3946e', sash='#33485c', sash2='#d8b765', turban='#4f6a5a', turban2='#e0c27a', beard='full', hair='#19120d', grey=0., skin='#7f4f31', hem=.12, wide=.98),
    # the three on the elephant: the drummer, the guard with the long spear, the mahout in plain cotton. calm: the cloth hangs, nothing gallops
    dict(coat='#96321f', ink='#e6cf98', edge='#c08a34', edge2='#5a1512', print='dots', over=None, head='turban', legs='#cbbd9b', sash='#33485c', sash2='#d8b765', turban='#8a2319', turban2='#dfc07a', beard='short', hair='#1a130e', grey=0., skin='#8a5636', hem=.12, wide=1., calm=True, hang=-.14, short=.62),
    dict(coat='#d6cbb0', ink='#8a3a2a', edge='#7e2a20', edge2='#d8b765', print='vine', over='mail', head='turban', legs='#8f7f5c', sash='#c79a34', sash2='#6d2018', turban='#cf8a1e', turban2='#7a2018', beard='full', hair='#1b140f', grey=.1, skin='#7a4a2e', hem=.10, wide=1., calm=True),
    dict(coat='#c3b494', ink='#c3b494', edge='#b3a27e', edge2='#8c7650', print='plain', over=None, head='turban', legs='#b9ab88', sash='#7e2f22', sash2='#c0a468', turban='#ddd3ba', turban2='#c9bb98', beard='moustache', hair='#2a211b', grey=.35, skin='#6f4329', hem=.04, wide=1., calm=True)]


# ------------------------------------------------------------------ the cloths
def stuffs(M):
    from opening_film import Mat
    def start(name): n = Mat(name); r = n.attr('rest'); return n, r, n.node('SeparateXYZ', r).node.outputs, n.col('c')
    AB = lambda n, x: n.f('ABSOLUTE', x); cell = lambda n, x, w: n.f('SUBTRACT', n.f('FRACT', n.f('DIVIDE', x, w)), .5)
    def weave(n, r): return n.f('ADD', n.f('MULTIPLY', n.noise(n.v('MULTIPLY', r, (900., 60., 0.)), 1., 2, .5), .5), n.f('MULTIPLY', n.noise(n.v('MULTIPLY', r, (60., 900., 0.)), 1., 2, .5), .5))
    def cloth(name, kind, ink, edge, edge2, wide=.034, sheen=.18):
        """A dyed cotton: small block print in rows, a border woven in with a row of teeth and two fine lines, rubbed and faded unevenly."""
        n, r, x, c = start(name); s, t, e = x[0], x[1], x[2]; w = weave(n, r); q = n.v('ADD', r, n.v('SCALE', n.noise(r, 14., 2, out=1), .004)); y = n.node('SeparateXYZ', q).node.outputs
        if kind in ('buti', 'dots'):
            W = .046 if kind == 'buti' else .026; row = n.f('FLOOR', n.f('DIVIDE', y[1], W)); u, v = cell(n, n.f('ADD', y[0], n.f('MULTIPLY', n.f('FLOORED_MODULO', row, 2.), W / 2)), W), cell(n, y[1], W); d = n.f('SQRT', n.f('ADD', n.f('MULTIPLY', u, u), n.f('MULTIPLY', v, v)))
            if kind == 'buti': a = n.f('ARCTAN2', v, u); rim = n.f('ADD', .20, n.f('MULTIPLY', .055, n.f('COSINE', n.f('MULTIPLY', a, 5.)))); p = n.f('MULTIPLY', n.map(n.f('SUBTRACT', rim, d), -.02, .02), n.map(d, .055, .085)); stalk = n.f('MULTIPLY', n.map(AB(n, u), .02, .045, 1., 0.), n.f('MULTIPLY', n.map(v, -.42, -.38), n.map(v, -.24, -.20, 1., 0.))); p = n.f('MAXIMUM', p, stalk)
            else: p = n.map(d, .15, .20, 1., 0.)
        elif kind == 'stripe': u = cell(n, y[0], .030); p = n.f('MAXIMUM', n.map(AB(n, u), .07, .10, 1., 0.), n.f('MULTIPLY', n.map(AB(n, n.f('SUBTRACT', AB(n, u), .22)), .02, .04, 1., 0.), .7))
        elif kind == 'vine': u = cell(n, y[0], .055); wv = n.f('MULTIPLY', .16, n.f('SINE', n.f('MULTIPLY', y[1], 2 * math.pi / .06))); p = n.map(AB(n, n.f('SUBTRACT', u, wv)), .025, .05, 1., 0.); v = cell(n, y[1], .030); d = n.f('SQRT', n.f('ADD', n.f('MULTIPLY', n.f('ADD', u, wv), n.f('ADD', u, wv)), n.f('MULTIPLY', n.f('MULTIPLY', v, v), .3))); p = n.f('MAXIMUM', p, n.map(d, .07, .10, 1., 0.))
        rub = n.map(n.noise(r, 16., 5, .7), .36, .60, .35, .95); base = n.v('SCALE', c, n.f('MULTIPLY', n.map(n.noise(r, 6., 5, .65), .3, .7, .74, 1.16), n.map(w, .35, .65, .82, 1.14)))
        if kind != 'plain': base = n.mix(n.f('MULTIPLY', n.f('MULTIPLY', p, n.map(e, wide + .015, wide + .018) if wide else 1.), n.f('MULTIPLY', rub, .8)), base, ink)
        h = n.f('MULTIPLY', w, .0011)
        if wide:
            tooth = n.f('SUBTRACT', AB(n, cell(n, s, .016)), n.f('MULTIPLY', n.f('DIVIDE', e, wide), .62)); band = n.map(e, wide - .001, wide + .0005, 1., 0.); b = n.mix(n.map(tooth, -.05, .05), edge, edge2); ln = n.f('MAXIMUM', n.map(AB(n, n.f('SUBTRACT', e, wide * .93)), .0012, .0024, 1., 0.), n.map(e, .0035, .0050, 1., 0.)); b = n.mix(ln, b, edge2)
            b = n.v('SCALE', b, n.f('MULTIPLY', n.map(w, .35, .65, .74, 1.22), n.map(n.noise(r, 20., 4, .7), .3, .7, .7, 1.15))); base = n.mix(band, base, b); h = n.f('ADD', h, n.f('MULTIPLY', band, .0012))
        h = n.f('ADD', h, n.f('MULTIPLY', n.noise(r, 30., 4, .6), .0035)); M[name] = n.set(Base_Color=base, Roughness=.86, Specular_IOR_Level=.3, Sheen_Weight=sheen, Sheen_Roughness=.4, Normal=n.bump(h, 1., 1.))
    for i, m in enumerate(MEN):
        cloth('coat%d' % i, m['print'], m['ink'], m['edge'], m['edge2']); cloth('sash%d' % i, 'stripe', m['sash2'], m['sash2'], m['sash'], .022, .3); cloth('turban%d' % i, 'plain', m['turban2'], m['turban2'], m['turban2'], .0045, .3); cloth('legs%d' % i, 'plain', '#000000', '#000000', '#000000', 0)
        if m['over'] == 'quilt':      # stitched in lozenges, filled with cotton, a small nail with a brass head where the seams cross
            n, r, x, c = start('quilt%d' % i); u, v = cell(n, n.f('ADD', x[0], x[1]), .050), cell(n, n.f('SUBTRACT', x[0], x[1]), .050); gu, gv = n.f('SUBTRACT', .5, AB(n, u)), n.f('SUBTRACT', .5, AB(n, v)); g = n.f('MINIMUM', gu, gv); puff = n.f('POWER', n.map(g, 0., .5), .45); st = n.map(g, .015, .05, 1., 0.); d = n.f('SQRT', n.f('ADD', n.f('MULTIPLY', gu, gu), n.f('MULTIPLY', gv, gv))); stud = n.map(d, .085, .11, 1., 0.); w = weave(n, r)
            base = n.v('SCALE', c, n.f('MULTIPLY', n.map(n.noise(r, 8., 5, .7), .3, .7, .72, 1.2), n.map(w, .35, .65, .85, 1.12))); base = n.v('SCALE', base, n.map(st, 0, 1, 1., .55)); base = n.mix(n.map(x[2], .019, .021, 1., 0.), base, m['edge2']); base = n.mix(stud, base, '#c0903c')
            M['quilt%d' % i] = n.set(Base_Color=base, Metallic=n.f('MULTIPLY', stud, .9), Roughness=n.map(stud, 0, 1, .88, .32), Sheen_Weight=.15, Normal=n.bump(n.f('ADD', n.f('ADD', n.f('MULTIPLY', puff, .0075), n.f('MULTIPLY', w, .0009)), n.f('MULTIPLY', stud, .003)), 1., 1.))
    # riveted rings, rows turned against each other, dark in the depths, polished where the arm rubs
    n, r, x, c = start('rings'); W = .0105; row = n.f('FLOOR', n.f('DIVIDE', x[1], W * .72)); u, v = cell(n, n.f('ADD', x[0], n.f('MULTIPLY', n.f('FLOORED_MODULO', row, 2.), W / 2)), W), cell(n, x[1], W * .72); d = n.f('SQRT', n.f('ADD', n.f('MULTIPLY', u, u), n.f('MULTIPLY', v, v))); ring = n.map(AB(n, n.f('SUBTRACT', d, .36)), .06, .15, 1., 0.); f = n.noise(r, 9., 5, .7); base = n.mix(n.map(x[2], .021, .022, 1., 0.), n.mix(n.map(f, .4, .65), '#8d8a86', '#5f5348'), '#b98a3a'); base = n.v('SCALE', base, n.map(ring, 0, 1, .09, .95))
    M['rings'] = n.set(Base_Color=base, Metallic=n.map(ring, 0, 1, .2, .95), Roughness=n.map(f, .3, .7, .30, .52), Normal=n.bump(n.f('MULTIPLY', ring, .0028), 1., 1.))
    # skin seen near: pores, a little shine of sweat
    n, r, x, c = start('face'); p = n.noise(r, 260., 3, .6); f = n.noise(r, 34., 5, .6); M['face'] = n.set(Base_Color=n.v('SCALE', c, n.f('MULTIPLY', n.map(p, .3, .7, .86, 1.10), n.map(f, .3, .7, .86, 1.12))), Roughness=n.map(f, .3, .7, .40, .56), Specular_IOR_Level=.45, Subsurface_Weight=.12, Subsurface_Radius=(.012, .005, .003), Subsurface_Scale=1., Normal=n.bump(n.f('ADD', n.f('MULTIPLY', p, .0006), n.f('MULTIPLY', f, .0012)), 1., .8))
    n, r, x, c = start('shoe'); f = n.noise(r, 40., 5, .65); M['shoe'] = n.set(Base_Color=n.v('SCALE', c, n.map(f, .3, .7, .62, 1.25)), Roughness=n.map(f, .3, .7, .38, .66), Normal=n.bump(f, .0015, 1.)); return M


# ------------------------------------------------------------------ tools
def ap(M, V): return np.asarray(V) @ M[:3, :3].T + M[:3, 3]
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def ridge(p, s): """Folds: sharp crests, wide valleys, 0..1."""; n = speck(p, s); return (1 - np.abs(2 * n - 1)) ** 2
def ease(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def roll(c, up, r1, r2, crease, tw, seg=14):
    """A roll of cloth along the closed line c: r1 thick outward, r2 high; up: the direction of its height. Returns points, faces, measure along and across."""
    n = len(c); T = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); O = unit(np.cross(T, up)); m = c.mean(0); O *= np.sign(((c - m) * O).sum(1))[:, None]; B = np.cross(O, T); f = np.linspace(0, 2 * math.pi, seg, endpoint=False); th = np.linspace(0, 2 * math.pi, n, endpoint=False)[:, None]; k = 1 + crease * np.cos(4 * f + tw * th + .8 * np.sin(3 * th)) + .5 * crease * np.cos(7 * f - tw * th); r1, r2 = np.broadcast_to(r1, n)[:, None], np.broadcast_to(r2, n)[:, None]
    V = c[:, None] + (np.cos(f) * r1 * k)[..., None] * O[:, None] + (np.sin(f) * r2 * k)[..., None] * B[:, None]; L = np.cumsum(np.linalg.norm(np.diff(np.r_[c, c[:1]], axis=0), axis=1)); i = np.arange(n * seg).reshape(n, seg); F = np.stack([i, np.roll(i, -1, 1), np.roll(np.roll(i, -1, 0), -1, 1), np.roll(i, -1, 0)], -1).reshape(-1, 4); s = np.repeat(L[:, None], seg, 1); t = np.broadcast_to(f * .015, (n, seg)); e = np.abs((f - 5.2 + math.pi) % (2 * math.pi) - math.pi)[None] * r2; return V.reshape(-1, 3), F, np.stack([s, t, np.broadcast_to(e, (n, seg))], -1).reshape(-1, 3)


class Suit:
    """The seated man of one rider: his bones in the middle of the ride, everything he wears around them, and how it moves."""
    def __init__(s, rider, i, cell):
        s.r, s.m, s.i, s.cell = rider, rider.man, i, cell; s.o = MEN[i]; s.z = z = s.m.size; s.g = np.random.RandomState(4000 + i); s.many = 1. if cell < .008 else .45;      # far riders need fewer hairs
        s.parts, s.rest, s.skins, s.sway, s.loose = [], [], [], [], []
        # the pose nearest to the middle of the ride
        L = [rider.places(k) for k in range(0, 48)]; Q = np.array([[np.linalg.inv(q[1]['pelvis']) @ q[1][j] for j in JJ] for q in L]); k0 = int(np.argmin(((Q - Q.mean(0)) ** 2).sum((1, 2, 3)))); _, M, pl, _, _ = L[k0]; c = ap(M['pelvis'], [(0, 0, .95 * z)])[0]; T = move(-(c - V3(0, 0, .95 * z))); s.calm = s.o.get('calm', False)
        if s.calm: v = M['pelvis'][:3, 0]; T = rot('z', -math.degrees(math.atan2(v[1], v[0]))) @ move((-c[0], -c[1], -c[2] + .95 * z))      # he may look aside: his clothes are cut along his own way
        s.B0 = {j: T @ M[j] for j in JJ}; s.U = {}      # U: the same bones for a man of measure 1
        for j in JJ: q = s.B0[j].copy(); q[:3, 3] /= z; s.U[j] = q
        s.back = {j: np.linalg.inv(s.B0[j]) for j in JJ}; s.fist = {sd: unit(T[:3, :3] @ v) for sd, v in pl['fist'].items()}; s.lay = {sd: [T[:3, :3] @ v for v in q] for sd, q in pl['lay'].items()}; s.hold = {sd: s.B0['hand' + ('L' if sd > 0 else 'R')][:3, :3].T @ v for sd, v in s.fist.items()}; at = lambda j, v: ap(s.U[j], [v])[0]; m = lambda v, sd: V3(v[0], v[1] * sd, v[2]); s.at = at
        s.hip, s.knee, s.ank = [{sd: at(j + k, m(p, sd)) for k, sd in (('L', 1), ('R', -1))} for j, p in (('thigh', H0), ('thigh', K0), ('shin', A0))]; s.wrist = {sd: at('low' + k, m(W0, sd)) for k, sd in (('L', 1), ('R', -1))}; s.elbow = {sd: at('up' + k, m(E0, sd)) for k, sd in (('L', 1), ('R', -1))}
        P = np.array([*s.knee.values(), *s.ank.values(), *s.wrist.values(), *s.elbow.values(), at('neck', (0, 0, 1.5)), at('pelvis', (-.36, 0, .8))]); s.lo, hi = P.min(0) - [.12, .13, .08], P.max(0) + [.14, .13, .07]; s.ax = [np.arange(a, b, cell, np.float32) for a, b in zip(s.lo, hi)]; s.lo = np.array([a[0] for a in s.ax]); s.n = tuple(len(a) for a in s.ax)
        s.flesh(); s.horse(T, k0); s.wear(); del s.D; s.head(); s.hands(); s.shoes(); s.flying()

    # -------------------------------------------------------------- fields
    def part(s, j, sd, ends, pad, f):
        """The field f of one limb, written for the standing man's left side, only near its ends; farther off it counts as far."""
        E = np.array([s.at(j, V3(e[0], e[1] * (sd or 1), e[2])) for e in ends]); a = np.maximum(((E.min(0) - pad - s.lo) / s.cell).astype(int), 0); b = np.minimum(((E.max(0) + pad - s.lo) / s.cell).astype(int) + 1, s.n); out = np.full(s.n, .25, np.float32)
        P = np.meshgrid(*[s.ax[k][a[k]:b[k]] for k in range(3)], indexing='ij', sparse=True); M = np.linalg.inv(s.U[j]); q = [M[k, 0] * P[0] + M[k, 1] * P[1] + M[k, 2] * P[2] + M[k, 3] for k in range(3)]
        if sd: q[1] = q[1] * sd
        out[a[0]:b[0], a[1]:b[1], a[2]:b[2]] = np.minimum(f([v.astype(np.float32) for v in q]), .25); return out

    def flesh(s):
        ab = lambda P: [P[0], abs(P[1]), P[2]]; D = s.D = {}; p = s.part
        D['pelvis'] = p('pelvis', 0, [(0, 0, .95)], .24, lambda P: smin(egg(P, (-.012, 0, .955), (.112, .158, .120)), egg(ab(P), (-.060, .075, .905), (.088, .086, .10)), .05)); D['waist'] = p('waist', 0, [(0, 0, 1.08)], .24, lambda P: egg(P, (.004, 0, 1.085), (.102, .139, .135)))
        def chest(P): M = ab(P); c = smin(egg(P, (-.008, 0, 1.285), (.122, .163, .185)), egg(M, (.055, .072, 1.325), (.062, .085, .068)), .05); c = smin(c, egg(M, (-.070, .085, 1.345), (.055, .085, .11)), .05); return smin(c, cone(M, (-.02, .02, 1.455), (-.015, .150, 1.425), .052, .050), .06)
        D['chest'] = p('chest', 0, [(0, 0, 1.30)], .30, chest); D['neck'] = p('neck', 0, [(0, 0, 1.49)], .17, lambda P: cone(P, (-.022, 0, 1.43), (.006, 0, 1.545), .058, .053))
        for k, sd in (('L', 1), ('R', -1)):
            D['up' + k] = p('up' + k, sd, [S0, E0], .16, lambda P: smin(smin(egg(P, (-.008, .192, 1.375), (.064, .060, .082)), cone(P, S0, E0, .051, .041), .04), egg(P, (.012, .262, 1.288), (.047, .044, .078)), .03)); D['low' + k] = p('low' + k, sd, [E0, W0], .15, lambda P: smin(cone(P, E0, W0, .042, .027), egg(P, (-.004, .385, 1.105), (.044, .043, .075)), .03))
            D['thigh' + k] = p('thigh' + k, sd, [H0, K0], .20, lambda P: smin(cone(P, H0 + V3(-.004, .006, -.01), K0 + V3(0, 0, .03), .088, .056), egg(P, (.026, .104, .70), (.070, .068, .16)), .05)); D['shin' + k] = p('shin' + k, sd, [K0, A0], .16, lambda P: smin(smin(cone(P, K0, A0, .054, .036), egg(P, (-.030, .103, .360), (.050, .049, .110)), .035), egg(P, K0 + V3(.030, 0, 0), (.036, .042, .050)), .025))

    def horse(s, T, k0):
        """How far every place is from the horse and its saddle, so that the cloth can lie on them."""
        if hasattr(s.r, 'under'): X, Y, Z = np.meshgrid(*s.ax, indexing='ij', sparse=True); M = np.linalg.inv(s.U['horse']); s.D['horse'] = np.broadcast_to(s.r.under(*[(M[k, 0] * X + M[k, 1] * Y + M[k, 2] * Z + M[k, 3]) * s.z for k in range(3)]) / s.z, s.n).astype(np.float32); return
        from scipy.spatial import cKDTree
        from scipy.ndimage import map_coordinates
        r = s.r; B = r.places(k0)[0]; Ms = [B[j] for j in r.HO.J]; V = r.skin(Ms); N = unit(r.S['N'] @ B['loin'][:3, :3].T); q = r.sk[2](Ms) + r.skin.d[r.ix[1]]; V = ap(T, V) / s.z; q = ap(T, q) / s.z; keep = (V[:, 0] > s.lo[0] - .3) & (V[:, 0] < s.ax[0][-1] + .3) & (V[:, 2] > s.lo[2] - .2); V, N = V[keep], N[keep]      # q: the saddle
        c = .03; A = [np.arange(a[0], a[-1] + 2 * c, c) for a in s.ax]; G = np.stack(np.meshgrid(*A, indexing='ij'), -1).reshape(-1, 3); d, i = cKDTree(V).query(G, k=6); w = 1 / (d + .01); w /= w.sum(1, keepdims=True); f = (((G[:, None] - V[i]) * N[i]).sum(2) * w).sum(1); f = np.minimum(f, cKDTree(q).query(G)[0] - .012).reshape([len(a) for a in A]); P = np.meshgrid(*[(a - a[0]) / c for a in s.ax], indexing='ij', sparse=True); s.D['horse'] = map_coordinates(f.astype(np.float32), np.broadcast_arrays(*P), order=1, mode='nearest').astype(np.float32)

    def look(s, name, V): return trilinear(s.D[name], s.lo, s.cell, V)
    def join(s, names, r=.03):
        f = s.D[names[0]]
        for q in names[1:]: f = smin(f, s.D[q], r)
        return f
    def mesh_of(s, f): V, F = nets(closed(f), s.lo, s.cell); G = np.gradient(f, s.cell); N = unit(np.stack([trilinear(g, s.lo, s.cell, V) for g in G], -1)); return V, F, N
    def weigh(s, V, F, only, n=6, soft=.022):
        d = np.full((len(V), len(JJ)), 9.)
        for j in only: d[:, JJ.index(j)] = s.look(j, V)
        w = np.exp(-(d - d.min(1, keepdims=True)) / soft); w[w < .02] = 0; return smooth_w(F, w / w.sum(1, keepdims=True), n)
    def add(s, name, V, F, W, mat, col, rest, sway=None):
        """V in the measure 1, around the seated bones."""
        V = np.asarray(V, float); col = np.asarray(col); col = np.repeat(col[None], len(V), 0) if col.ndim == 1 else col; s.parts.append((name, (V * s.z).astype(np.float32), np.asarray(F, np.int32), None, mat, col.astype(np.float32))); s.rest.append(np.asarray(rest, np.float32)); k = Skin(V * s.z, W); k.i = k.i.astype(np.int8); s.skins.append(k); s.sway.append(sway)
    def one(s, j, n): return np.eye(len(JJ))[[JJ.index(j)] * n]
    def dusty(s, V, col, amt=.5, top=.75, vary=.07): c = np.repeat(lin3(col)[None], len(V), 0) * (1 + vary * 2 * (speck(V + s.i, 9.) - .5))[:, None]; q = (np.clip((top - V[:, 2]) / (top - .2), 0, 1) * amt * (.4 + 1.1 * speck(V + s.i, 7.)))[:, None]; q = np.clip(q + .05, 0, .8); return c * (1 - q) + lin3('#a58862') * q

    # -------------------------------------------------------------- coat, trousers, belt
    def wear(s):
        import opening_army as OA
        o, D = s.o, s.D; hip, knee = [(q[1] + q[-1]) / 2 for q in (s.hip, s.knee)]; X, Y, Z = np.meshgrid(*s.ax, indexing='ij', sparse=True); K = ('L', 'R'); arms = ['upL', 'lowL', 'upR', 'lowR']; torso = s.join(('chest', 'waist', 'pelvis'), .04); mail = o['over'] == 'mail'; rad = .205 if mail else .185
        # side view of the skirt: from the belt over the knee, the hem blown back over the saddle cloth
        a, b, h = hip, knee, o['hem']; S_ = np.array([(a[0] + .13, a[2] + .20), (b[0] + .05, b[2] + .13), (b[0] + .115, b[2] + .01), (b[0] + .05, b[2] - h), (b[0] - .10, b[2] - h - .035), (b[0] - .26, b[2] - h + .015), (a[0] - .20, a[2] - .24), (a[0] - .37 * o['wide'], a[2] - .20), (a[0] - .40 * o['wide'], a[2] - .07), (a[0] - .22, a[2] + .08), (a[0] - .15, a[2] + .20)]); hem = (3, 8)      # the corners between which it is the free edge
        if s.calm: hem = (3, 5); S_ = np.array([(a[0] + .14, a[2] + .20), (b[0] + .06, b[2] + .13), (b[0] + .115, b[2] + .01), (b[0] + .06, b[2] - h), (b[0] - .10, b[2] - h - .02), (min(a[0] - .20, b[0] - .16), b[2] - h), (a[0] - .23, a[2] - .14), (a[0] - .20, a[2] + .04), (a[0] - .15, a[2] + .20)])
        def side(x, z):
            """Distance from the outline of the skirt (inside negative), from its free edge, and the way along that edge."""
            x, z = np.asarray(x, np.float32), np.asarray(z, np.float32); d = np.full(np.broadcast(x, z).shape, 9., np.float32); e = d.copy(); al = 0 * d; sg = np.zeros(d.shape, bool); L = 0
            for k in range(len(S_)):
                p, q = S_[k], S_[(k + 1) % len(S_)]; v = q - p; t = np.clip(((x - p[0]) * v[0] + (z - p[1]) * v[1]) / (v @ v), 0, 1); r = np.hypot(x - p[0] - t * v[0], z - p[1] - t * v[1]); d = np.minimum(d, r)
                if hem[0] <= k < hem[1]: al = np.where(r < e, L + t * np.linalg.norm(v), al); e = np.minimum(e, r); L += np.linalg.norm(v)
                sg ^= ((p[1] > z) != (q[1] > z)) & (x < (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1] + 1e-9) + p[0])
            return np.where(sg, -d, d), e, al
        sx, sz = np.meshgrid(s.ax[0], s.ax[2], indexing='ij'); sd_, ed, al = [q[:, None] for q in side(sx, sz)]
        legs = np.minimum(smin(D['thighL'], D['shinL'], .05), smin(D['thighR'], D['shinR'], .05)); drop = None
        for sd in (1, -1):      # the cloth falls from the thigh, it does not cling to the shin
            for q in (.30, .52, .74, .96): p = s.hip[sd] * (1 - q) + s.knee[sd] * q + [0, .012 * sd, .010]; g_ = cone((X, Y, Z), p, p + V3(-.42 if not s.calm else -.06, .06 * sd, -1.) * (.10 + .20 * q), .078 - .012 * q, .066, 1.); drop = g_ if drop is None else smin(drop, g_, .035)
        legs = smin(legs, drop + .004, .04); lay = smin(legs - .019, D['horse'] - .050 + .020 * np.clip(1 - ed / .12, 0, 1), .07); pleat = .010 * np.clip(1.15 - ed / .22, .10, 1) * np.sin(al * 62 + 2.5 * np.sin(al * 17 + s.i) + ed * 9); pleat = pleat * (1 if not o['over'] else ease(np.hypot(X - hip[0] + .01, Z - hip[2]), rad - .02, rad + .05)); skirt = np.maximum(lay + pleat, np.maximum(sd_, .055 - abs(Y)))
        nk_ = lambda z0: s.part('neck', 0, [(0, 0, 1.49)], .17, lambda P: np.minimum(z0 - P[2] - .35 * np.clip(P[0] - .02, 0, .1), .2)); body = np.maximum(smin(torso - .013, D['neck'] + .004, .02), -nk_(1.462)); sl = []
        for k, sd in (('L', 1), ('R', -1)): cut = s.part('low' + k, sd, [E0, W0], .15, lambda P: W0[2] + .012 - P[2]); sl.append(np.where(D['low' + k] < .2, np.maximum(smin(D['up' + k] - .013, D['low' + k] - .012, .03), np.where(cut > .24, -1, cut)), D['up' + k] - .013))
        V, F, N = s.mesh_of(smin(smin(body, np.minimum(*sl), .03), skirt, .03)); f4 = np.stack([trilinear(q, s.lo, s.cell, V) for q in (body, sl[0], sl[1], skirt)], 1); lab = f4.argmin(1); q = np.sort(f4, 1); seam = q[:, 1] - q[:, 0] + (np.argsort(f4, 1)[:, :2] == 3).any(1)
        # measure of the cloth on each piece, folds along it
        rest = np.zeros((len(V), 3)); up = ap(np.linalg.inv(s.U['chest']), V); wa = ap(np.linalg.inv(s.U['waist']), V); a_ = np.arctan2(up[:, 1], up[:, 0] + .02); cross = np.abs(up[:, 1] * .80 + (up[:, 2] - 1.40) * .55 - .035) + 9 * (up[:, 0] < 0) + 9 * (up[:, 2] < 1.02); nk = np.abs(np.hypot(up[:, 0] + .01, up[:, 1]) - .066) + 3 * np.clip(1.43 - up[:, 2], 0, 1); rest[:] = np.c_[a_ * .155, up[:, 2], np.minimum(cross, nk)]
        fold = np.zeros(len(V)); T_ = lab == 0; blouse = np.exp(-((wa[:, 2] - 1.085) / .055) ** 2); fold += T_ * (.010 * blouse * (.35 + np.sin(a_ * 21 + 3 * speck(V, 6.))) + .011 * (ridge(np.c_[up[:, 1] * .5 + up[:, 2] * .55, .28 * (up[:, 1] - up[:, 2]), .5 * up[:, 0]] + s.i, 17.) - .35))
        for n_, (k, sd) in enumerate((('L', 1), ('R', -1))):
            m = lab == n_ + 1; pu, pl = ap(np.linalg.inv(s.U['up' + k]), V), ap(np.linalg.inv(s.U['low' + k]), V); lowr = s.look('low' + k, V) < s.look('up' + k, V); du, dl = unit(E0 - S0), unit(W0 - E0); f = lambda v: v * [1, sd, 1]; tu, tl = (f(pu) - S0) @ du, (f(pl) - E0) @ dl; lu, ll = np.linalg.norm(E0 - S0), np.linalg.norm(W0 - E0); t = np.where(lowr, lu + tl, tu); ce = np.where(lowr[:, None], E0 + tl[:, None] * dl, S0 + tu[:, None] * du); rd = np.where(lowr[:, None], f(pl), f(pu)) - ce; an = np.arctan2(rd[:, 1], rd[:, 0]); rest[m] = np.c_[an * .05, t, lu + ll - .008 - t][m]
            el = np.exp(-((t - lu) / .075) ** 2); wr = ease(t, lu + ll - .13, lu + ll - .04); fo = .008 * el * np.sin(t * 175 + 1.6 * np.sin(an + 1.) + 2 * speck(V, 8.)) + .0048 * wr * np.sin(t * 330 + 1.2 * np.sin(an * 2)) + .012 * (1 - wr) * (ridge(np.c_[t * 1.5, an * .06 + t * .5, an * .03] + s.i, 15.) - .3); fold += m * fo
        m = lab == 3; d, e, l = side(V[:, 0], V[:, 2]); rest[m] = np.c_[np.where(e < .042, l, V[:, 0] + .25 * V[:, 2]), V[:, 2] - .25 * V[:, 0], e][m]; tight = np.exp(-(np.hypot(V[:, 0] - knee[0], V[:, 2] - knee[2]) / .10) ** 2); r0 = np.hypot(V[:, 0] - hip[0], V[:, 2] - hip[2] - .02); th = np.arctan2(V[:, 2] - hip[2] - .02, V[:, 0] - hip[0]); fold += m * (1 - .6 * tight) * .017 * (ridge(np.c_[th * .9, r0 * .22 + .1 * th, 0 * th] + 3 + s.i, 9.) - .3) * ease(r0, .05, .16); fold = np.where(m, np.maximum(fold, -.006), fold) * (1 if not o['over'] else ease(np.hypot(V[:, 0] - hip[0] + .01, V[:, 2] - hip[2]), rad + .012, rad + .06) + (V[:, 2] > hip[2] + .30)); V = V + N * fold[:, None]
        V -= N * (.0035 * np.exp(-(seam / .006) ** 2))[:, None]; col = s.dusty(V, o['coat'], .32); col *= (1 - .38 * np.exp(-(seam / .005) ** 2))[:, None] * (1 - .30 * np.clip(-fold * 90, 0, 1))[:, None]; W = s.weigh(V, F, ['pelvis', 'waist', 'chest', 'horse', 'thighL', 'thighR', 'shinL', 'shinR'] + arms, 8); free = m * np.clip(1.1 - e / .26, 0, 1) ** 1.3 * (1 - .75 * tight) * (1 if not o['over'] else ease(np.hypot(V[:, 0] - hip[0] + .01, V[:, 2] - hip[2]), rad, rad + .08)); coat = ['coat', V, F, W, 'coat%d' % s.i, col, rest, (free, l, unit(N * [.4, 1, .5]))]; coat_n = N
        # trousers of soft cotton, gathered above the ankle
        for k, sd in (('L', 1), ('R', -1)):
            cut = s.part('shin' + k, sd, [K0, A0], .16, lambda P: .085 - P[2]); P1, F1, N1 = s.mesh_of(np.maximum(smin(D['thigh' + k], D['shin' + k], .03) - .004 - .007 * (D['shin' + k] < D['thigh' + k]), np.where(cut > .24, -1, cut))); q = ap(np.linalg.inv(s.U['shin' + k]), P1); z_ = q[:, 2]; an = np.arctan2(q[:, 1] - sd * .1, q[:, 0]); g = ease(-z_, -.27, -.13); fo = .0062 * g * np.sin(z_ * 265 + 2.2 * np.sin(an * 2 + sd) + 9 * speck(P1, 11.)) * (.35 + .9 * speck(P1 + 7, 14.)) + .013 * (1 - g) * (ridge(np.c_[z_ * .9 + .03 * an, an * .035, z_ * .2] + 5 + s.i, 17.) - .35); c = s.dusty(P1, o['legs'], .55) * (1 - .3 * np.clip(-fo * 110, 0, 1))[:, None]; fo = np.where(np.linalg.norm(P1 - s.knee[sd], axis=1) < .16, np.minimum(fo, 0) - .010 * ease(-np.linalg.norm(P1 - s.knee[sd], axis=1), -.16, -.10), fo); s.add('legs', P1 + N1 * fo[:, None], F1, s.weigh(P1, F1, ['thigh' + k, 'shin' + k], 5), 'legs%d' % s.i, c, np.c_[an * .055, z_, 0 * z_ + 1])
        # over the coat: a shirt of mail or a quilted coat without sleeves
        out = body
        if o['over']:
            t_, rd, cz = (.012, rad, S0[2] - .135) if mail else (.020, rad, S0[2] - .045); tail = np.maximum(smin(torso - .026, lay + pleat - .014, .03), np.hypot(X - hip[0] + .01, Z - hip[2]) - rd); short = []
            for k, sd in (('L', 1), ('R', -1)): cut = s.part('up' + k, sd, [S0, E0], .16, lambda P: cz - P[2]); short.append(np.where(D['up' + k] > .2, .25, np.maximum(D['up' + k] - .030, cut)))
            shell = torso - .013 - t_; out = np.maximum(smin(smin(shell, tail, .03), np.minimum(*short), .025), -nk_(1.452)); V, F, N = s.mesh_of(out); up = ap(np.linalg.inv(s.U['chest']), V); a_ = np.arctan2(up[:, 1], up[:, 0] + .02); e = np.abs(np.hypot(V[:, 0] - hip[0] + .01, V[:, 2] - hip[2]) - rd) + 5 * (V[:, 2] > hip[2] + .06)
            for k, sd in (('L', 1), ('R', -1)): pu = ap(np.linalg.inv(s.U['up' + k]), V); e = np.where(s.look('up' + k, V) < .06, np.minimum(e, np.abs(pu[:, 2] - cz) + 9 * (pu[:, 1] * sd < .15)), e)
            fo = .007 * (ridge(np.c_[up[:, 2] * .8, up[:, 1] * .3 + up[:, 2] * .3, up[:, 0] * .3] + s.i, 15.) - .35) + .007 * np.exp(-((up[:, 2] - 1.10) / .045) ** 2) * np.sin(a_ * 16 + 2 * speck(V, 7.)); s.add('over', V + N * fo[:, None], F, s.weigh(V, F, ['pelvis', 'waist', 'chest', 'upL', 'upR', 'thighL', 'thighR', 'horse'], 7), 'rings' if mail else 'quilt%d' % s.i, s.dusty(V, '#77736d' if mail else o['quilt'], .25), np.c_[a_ * .165, up[:, 2], e])
        if o['over']: V, d = coat[1], trilinear(out, s.lo, s.cell, coat[1]); coat[1] = V - coat_n * np.clip(d + .012, 0, .016)[:, None] * (d < .006)[:, None]      # what lies under the shirt stays under it
        s.add(*coat)
        # sash and belt, laid round whatever is outermost
        base = smin(torso - .014, out, .02); wz = 1.035
        def band(name, z0, z1, off, mat, col, tilt=0., crease=0.):
            c = s.part('waist', 0, [(0, 0, wz)], .27, lambda P: np.maximum(P[2] - tilt * P[0] - z1, z0 - P[2] + tilt * P[0])); V, F, N = s.mesh_of(np.maximum(base - off, c)); q = ap(np.linalg.inv(s.U['waist']), V); a_ = np.arctan2(q[:, 1], q[:, 0]); h_ = q[:, 2] - tilt * q[:, 0]
            if crease: V = V + N * (crease * np.sin(h_ * 330 + 3 * np.sin(a_ * 2 + s.i) + a_))[:, None]
            s.add(name, V, F, s.weigh(V, F, ['waist', 'pelvis'], 3), mat, s.dusty(V, col, .1), np.c_[a_ * .17, h_, np.minimum(h_ - z0, z1 - h_)]); return V
        band('sash', wz - .040, wz + .038, .012, 'sash%d' % s.i, o['sash'], .10, .0032); q = ap(np.linalg.inv(s.U['waist']), band('belt', wz - .017, wz + .015, .021, 'leather', '#3a2014'))
        def on(a, z, off=.004): d = V3(math.cos(a), math.sin(a), 0); k = np.argmin(np.linalg.norm(q[:, :2] - (q[:, :2] @ d[:2])[:, None] * d[:2], axis=1) + 2 * np.abs(q[:, 2] - z) + 5 * (q[:, :2] @ d[:2] < 0)); return d * (np.hypot(*q[k, :2]) + off) + V3(0, 0, z)
        def hard(name, V, F, mat, col): V = ap(s.U['waist'], V); s.add(name, V, F, s.one('waist', len(V)), mat, lin3(col), V)
        for a0 in (-.95, -1.75, -2.25, .5):      # the buckle in front of the right hip, small plates along the belt
            c = on(a0, wz - .001)
            if a0 == -.95: t = V3(-math.sin(a0), math.cos(a0), 0); n_ = V3(math.cos(a0), math.sin(a0), 0); w = np.linspace(0, 2 * math.pi, 29)[:-1]; sq = lambda v: np.sign(v) * np.abs(v) ** .55; hard('buckle', *roll(c + np.outer(sq(np.cos(w)), t) * .025 + np.outer(sq(np.sin(w)), (0, 0, 1)) * .023 + n_ * .004, n_, .0042, .0042, 0, 0, 8)[:2], 'brass', '#c79a44'); hard('tongue', *OA.tube(np.array([c - t * .024 + n_ * .006, c + n_ * .009, c + t * .026 + n_ * .007]), [.0032] * 3, 8), 'brass', '#c79a44')
            else: hard('plate', *OA.solid(lambda P: egg(P, c, (.013, .013, .013)), c - .02, c + .02, .0035), 'brass', '#b98a3a')
        if s.calm: return
        # the strap of the shield, from the right shoulder across the chest
        top = smin(torso, np.minimum(D['upL'], D['upR']), .03) - .013 if not o['over'] else out; c = s.part('chest', 0, [(0, 0, 1.28)], .30, lambda P: np.maximum(abs((P[1] + .085) * .80 + (P[2] - 1.43) * .50) - .015, 1.10 - P[2])); V, F, N = s.mesh_of(np.maximum(top - .006, c)); s.add('strap', V, F, s.weigh(V, F, ['chest', 'waist'], 3), 'leather', s.dusty(V, '#4a2817', .1), V)

    # -------------------------------------------------------------- head
    def head(s):
        o, g = s.o, s.g; k = g.normal(size=4) * .6; h = HEADC; ch = .0042; ax, P = grid(h - .165, h + V3(.16, .15, .15), ch); lo = np.array([a[0] for a in ax]); X, Y, Z = P; M = [X, abs(Y), Z]; H = s.U['head']; c = lambda x, y, z: h + V3(x, y, z); full_ = lambda f: np.broadcast_to(f, [len(a) for a in ax])
        def put(name, V, F, mat, col, rest=None, neck=False):
            W = s.one('head', len(V))
            if neck: q = np.clip((1.555 - V[:, 2]) / .05, 0, 1); W *= (1 - q)[:, None]; W[:, JJ.index('neck')] = q
            s.add(name, ap(H, V), F, W, mat, col, V if rest is None else rest)
        f = face(P, k, 0); f = smin(f, egg(M, c(.050, .050, -.018), (.026, .017, .017)), .02); f = smin(f, cone(M, c(.092, .010, .028), c(.070, .047, .030), .0085, .0065), .012); f = smin(f, cone(P, c(.093, 0, .012), c(.113, 0, -.014), .0075, .0095), .010); f = smin(f, cone(P, c(.070, 0, -.078), c(.078, 0, -.086), .020, .016), .02)
        f = smin(f, egg(M, c(.0725, .031, .007), (.0128, .0140, .0110)), .004); f = np.maximum(f, -egg(M, c(.0905, .032, .0052), (.0115, .0115, .0036))); f = smin(f, cone(P, (-.022, 0, 1.43), (.006, 0, 1.545), .058, .053), .03); F_ = full_(f); V, F = nets(closed(F_), lo, ch); q = V - h; y = np.abs(q[:, 1]); sk = lin3(o['skin']) * 1.25
        C = np.repeat(sk[None], len(V), 0); bl = lambda x_, y_, z_, r: np.exp(-(((q[:, 0] - x_) ** 2 + (y - y_) ** 2 + (q[:, 2] - z_) ** 2) / r ** 2)); burn = np.clip(bl(.115, 0, -.012, .020) + .9 * bl(.072, .050, -.018, .024) + .4 * bl(.07, 0, .055, .04), 0, 1)[:, None]; C = C * (1 - .26 * burn) + C * V3(1.12, .84, .74) * .26 * burn      # sunburnt nose, cheek bones, brow
        lip = np.clip(bl(.100, .008, -.052, .012), 0, 1)[:, None]; C = C * (1 - .6 * lip) + lin3('#7a3c30') * .6 * lip; C *= 1 - .2 * np.clip(bl(.078, .032, .000, .015), 0, 1)[:, None]; line = .22 * np.exp(-((q[:, 2] - .042 - .002 * np.sin(q[:, 1] * 90)) / .0022) ** 2) * (q[:, 0] > .05); C *= (1 - line)[:, None]; jaw = np.clip(bl(.05, .03, -.075, .045), 0, 1)[:, None] * .3; C = C * (1 - jaw) + C * V3(.62, .66, .74) * jaw; put('head', V, F, 'face', C, V, True)
        ax2, P2 = grid(h + V3(.055, -.05, -.012), h + V3(.095, .05, .026), .0021); M2 = [P2[0], abs(P2[1]), P2[2]]; V, F = nets(closed(np.broadcast_to(egg(M2, c(.0735, .0315, .0062), (.0108, .0112, .0096)), [len(a) for a in ax2])), np.array([a[0] for a in ax2]), .0021); d = np.hypot(np.abs(V[:, 1]) - .0325, V[:, 2] - h[2] - .0060); put('eyes', V, F, 'eye', np.where((d < .0049)[:, None], lin3('#1c0f08'), lin3('#c9b8a2') * .8))
        # hair: the beard as a dark mass and over it single hairs, brows, moustache, the hair behind the ear
        hair = lin3(o['hair']); full = o['beard'] == 'full'; H_, HF, HC, off = [], [], [], 0
        def hairs(P0, D0, ln, wd=.0011, bend=(0, 0, -1), curl=.35):
            nonlocal off; n = len(P0); u = np.linspace(0, 1, 5); D0 = unit(D0 + g.normal(size=(n, 3)) * .22); S = unit(np.cross(D0, g.normal(size=(n, 3)))); L = (ln * g.uniform(.6, 1.25, n))[:, None, None]; c = P0[:, None] + D0[:, None] * L * u[None, :, None] + (np.asarray(bend) * curl) * L * (u ** 2)[None, :, None] + S[:, None] * L * .12 * np.sin(u * 5 + g.uniform(0, 6, (n, 1)))[..., None]; w = S[:, None] * (wd * (1 - .85 * u))[None, :, None]; i = off + np.arange(n * 10).reshape(n, 5, 2); H_.append(np.stack([c - w, c + w], 2).reshape(-1, 3)); HF.append(np.stack([i[:, :-1, 0], i[:, :-1, 1], i[:, 1:, 1], i[:, 1:, 0]], -1).reshape(-1, 4)); off += n * 10
            a = g.rand(n) < o['grey']; HC.append(np.repeat(np.where(a[:, None], lin3('#a89c8c'), hair) * g.uniform(.65, 1.5, (n, 1)), 10, 0).astype(np.float32))
        def mass(name, f): f = full_(f); V, F = nets(closed(f), lo, ch); N = unit(np.stack([trilinear(d, lo, ch, V) for d in np.gradient(f, ch)], -1)); put(name, V, F, 'hair', hair * .8 * (1 - o['grey']) + lin3('#8f8474') * o['grey'] * .6); return V, N
        V, N = mass('moustache', cone(M, c(.106, .004, -.0345), c(.082, .038, -.046), .0085, .0045)); i = g.randint(len(V), size=900); sgn = np.sign(V[i, 1] + 1e-6); hairs(V[i], np.c_[.15 + 0 * sgn, sgn, -.35 + 0 * sgn] + N[i] * .3, .016, .0009)
        if o['beard'] == 'moustache': [hairs(c(.080, .040 * q, -.045) + g.normal(size=(120, 3)) * .003, np.tile([-.1, q, .5], (120, 1)), .024, .0009, (0, 0, 1), .5) for q in (1, -1)]
        if o['beard'] in ('full', 'short'):
            t = .011 if full else .005; q = smin(f - t, egg(P, h + V3(.066, 0, -.100 if full else -.088), (.034, .036, .040 if full else .018)), .03); line = h[2] - .040 - .020 * np.clip((abs(Y) - .012) / .02, 0, 1) + np.clip(abs(Y) - .040, 0, 1) * .75 + np.clip(.030 - X + h[0], 0, 1) * 1.0; q = np.maximum(np.maximum(q, Z - np.minimum(line, h[2] + .010)), np.maximum(h[0] - .004 - X, h[2] - .165 - Z)); q = np.maximum(q, -egg(P, c(.104, 0, -.052), (.020, .022, .0085)))
            V, N = mass('beard', q); keep = trilinear(F_, lo, ch, V) > t * .4; V, N = V[keep], N[keep]; i = g.randint(len(V), size=int((9000 if full else 6000) * s.many)); low = np.clip((h[2] - .04 - V[i, 2]) / .08, 0, 1); hairs(V[i] - N[i] * .002, N[i] * (.55 if full else .8) + V3(-.45, 0, -.75), (.007 + .022 * low) if full else .007 + .004 * low, .0010, (-.6, 0, -.6), .5)
        for sg in (1, -1): u = g.rand(420); b = np.outer(1 - u, c(.0955, .011 * sg, .0305)) + np.outer(u, c(.066, .050 * sg, .0345)) + V3(0, 0, .006) * np.sin(math.pi * u ** .8)[:, None] + g.normal(size=(420, 3)) * [.001, .001, .0022]; hairs(b + V3(.002, 0, 0), np.c_[.25 - .6 * u, sg * (.6 + 0 * u), .55 - .8 * u], .011, .0010, (0, 0, 0), 0)      # strong brows
        if o['head'] == 'turban':
            for sg in (1, -1): hairs(c(-.030, .076 * sg, -.030) + g.normal(size=(900, 3)) * [.018, .003, .020], np.tile([-.5, sg * .25, -.8], (900, 1)), .022, .0010, (-.4, 0, 0), .5)
        put('hairs', np.concatenate(H_), np.concatenate(HF), 'hair', np.concatenate(HC)); (s.turban if o['head'] == 'turban' else s.helmet)(put)

    def turban(s, put):
        """One long cloth, laid round the head again and again: every turn crosses the last at a slant, so that the turns meet over the brow."""
        import opening_army as OA
        o, g, h = s.o, s.g, HEADC; tall = g.uniform(.94, 1.12); big = g.uniform(1., 1.09); q = lambda P: egg(P, h + V3(-.014, 0, .055), (.103 * big, .088 * big, .076 * tall)); V, F = OA.solid(lambda P: np.maximum(q(P), h[2] + .020 - P[2] - .25 * np.clip(h[0] - P[0], 0, .1)), h + V3(-.15, -.13, -.03), h + V3(.13, .13, .16), .005); col = lin3(o['turban']); put('cap', V, F, 'turban%d' % s.i, col * .7, np.c_[V[:, 0], V[:, 1], 0 * V[:, 0] + 1]); VV, FF, RR, CC, off = [], [], [], [], 0; n = 15; th = np.linspace(0, 2 * math.pi, 132, endpoint=False)
        for j in range(n):
            u = j / (n - 1); sg = 1 if j % 2 else -1; zc = .051 + .066 * tall * u ** 1.05; r = np.interp(u, [0, .25, .5, .75, 1], [.095, .103, .099, .080, .046]) * big; fat = np.interp(u, [0, .5, 1], [.0125, .0150, .0130]) * g.uniform(.9, 1.12); c = np.stack([r * 1.12 * np.cos(th), r * .97 * np.sin(th), .0030 * np.sin(3 * th + j) + .0022 * np.sin(5 * th + 2 * j)], 1) * (1 + .012 * np.sin(4 * th + j * 1.7))[:, None]
            M = move(h + V3(-.014, 0, zc)) @ rot('y', -12 + 7 * u + g.uniform(-2, 2)) @ rot('x', sg * (17 - 7 * u + g.uniform(-3, 3))) @ rot('z', g.uniform(-25, 25)); wob = 1 + .16 * np.sin(2 * th + j) + .08 * np.sin(7 * th + 3 * j); V, F, R3 = roll(ap(M, c), M[:3, 2], fat * wob, fat * 1.12 * (1.9 - .9 * wob), .075, 3 + j % 3, 20); VV.append(V); FF.append(F + off); off += len(V)
            if j % 3: R3[:, 2] = 1
            R3[:, 0] += j * 1.7; RR.append(R3); f = np.tile(np.linspace(0, 2 * math.pi, 20, endpoint=False), 132); CC.append(col * (g.uniform(.86, 1.12) * (1 - .35 * np.clip(-np.cos(f), 0, 1) - .10 * np.cos(4 * f + 1)))[:, None])
        put('turban', np.concatenate(VV), np.concatenate(FF), 'turban%d' % s.i, np.concatenate(CC), np.concatenate(RR))

    def helmet(s, put):
        import opening_army as OA, opening_cloth as OC
        h = HEADC; a = np.linspace(0, 2 * math.pi, 96, endpoint=False); pr = [(.034, .104), (.036, .1065), (.046, .1065), (.048, .104), (.066, .1030), (.090, .0945), (.112, .0790), (.130, .0560), (.143, .0310), (.150, .0160), (.158, .0105), (.166, .0125), (.172, .0085), (.196, .0035), (.206, .0010)]; q = spline(np.array([(z, r, 0) for z, r in pr]), 4)[:, :2]; rib = 1 + .012 * np.cos(a * 12)[None] * ((q[:, :1] > .050) & (q[:, :1] < .14)); V = np.stack([1.07 * q[:, 1:] * rib * np.cos(a) - .012, .90 * q[:, 1:] * rib * np.sin(a), np.repeat(q[:, :1], 96, 1)], -1).reshape(-1, 3) + h; i = np.arange(len(q) * 96).reshape(-1, 96); F = np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4); z = np.repeat(q[:, 0], 96); put('helmet', V, F, 'iron', np.where(((z < .049) | (z > .150))[:, None], lin3('#b98a3a'), lin3('#8a867f')))
        V, F = OA.solid(lambda P: ((abs(P[0]) / .0035) ** 4 + (abs(P[1]) / (.0055 + .10 * np.clip(-P[2] - .025, 0, .1))) ** 4 + (abs(P[2]) / .043) ** 4) ** .25 * .0035 - .0035, (-.008, -.016, -.05), (.008, .016, .05), .0028); put('nasal', V + h + V3(.1235, 0, .030), F, 'brass', lin3('#b98a3a'))
        # mail hanging from the rim over neck and shoulders, open for the face
        u = np.linspace(R(58), R(302), 110); w = np.linspace(0, 1, 34)[:, None]; low = -.105 - .035 * np.clip(-np.cos(u), 0, 1) + .006 * np.sign(np.sin(u * 22)); zz = .036 * (1 - w) + low * w; r = .102 + .030 * w ** 1.4 + .006 * np.sin(u * 13 + 1) * w; V = np.stack([1.07 * r * np.cos(u) - .012 - .020 * w, .92 * r * np.sin(u), zz], -1) + h; put('aventail', V.reshape(-1, 3), OC.grid_faces(34, 110), 'rings', lin3('#77736d'), np.stack([np.broadcast_to(u * .115, zz.shape), zz, zz - low + .012], -1).reshape(-1, 3))

    # -------------------------------------------------------------- hands and feet
    def hands(s):
        for k, sd in (('L', 1), ('R', -1)):
            if sd in s.lay: s.open_hand(k, sd); continue
            w = s.wrist[sd]; g_ = s.at('hand' + k, (W0 + V3(.030, .030, -.060)) * [1, sd, 1]); a = s.fist[sd]; fw = g_ - w; fw = unit(fw - a * (fw @ a)); n = np.cross(a, fw); n *= np.sign(n[1] * sd) or 1; ch = .0040; ax, P = grid(np.minimum(w, g_) - .07, np.maximum(w, g_) + .07, ch); f = back = None; at = lambda x, y, z: g_ + fw * x + n * y + a * z
            for zz, r in ((-.031, .0082), (-.0105, .0093), (.0105, .0096), (.031, .0090)): L = [at(.012, .029, zz), at(.034, .014, zz * .98), at(.031, -.016, zz * .95), at(.004, -.026, zz * .93)]; q = np.minimum(np.minimum(cone(P, L[0], L[1], r * 1.08, r), cone(P, L[1], L[2], r, r * .95)), cone(P, L[2], L[3], r * .95, r * .85)); f = q if f is None else smin(f, q, .0035)
            for zz in (-.030, -.010, .010, .030): q = cone(P, w + a * zz * .55 + n * .004, at(.010, .026, zz), .017, .0115); back = q if back is None else smin(back, q, .012)
            f = smin(f, back, .006); f = smin(f, smin(cone(P, w + a * .012, at(-.022, .004, .040), .016, .0125), cone(P, at(-.022, .004, .040), at(.004, -.020, .046), .0115, .0092), .006), .008); f = smin(f, cone(P, w - unit(w - s.elbow[sd]) * .05, w, .029, .025, 1.), .02); V, F = nets(closed(np.broadcast_to(f, [len(q) for q in ax])), np.array([q[0] for q in ax]), ch); q = ease((V - w) @ unit(g_ - w), -.02, .03); W = s.one('hand' + k, len(V)) * q[:, None]; W[:, JJ.index('low' + k)] = 1 - q; s.add('hand', V, F, W, 'face', lin3(s.o['skin']) * 1.15 * (.85 + .3 * speck(V, 40.))[:, None], V)

    def open_hand(s, k, sd):
        """A hand at rest, the palm down, the fingers bent a little over what lies under them."""
        w = s.wrist[sd]; fw, n = s.lay[sd]; sid = np.cross(fw, n); sid = sid * (np.sign(sid[1] * -sd) or 1); at = lambda x, y, z: w + fw * x + n * y + sid * z; ch = .0040; c = at(.075, 0, 0); ax, P = grid(c - .125, c + .125, ch); f = back = None      # sid: towards the thumb
        for zz, r, l in ((-.031, .0080, .82), (-.0105, .0091, .96), (.0105, .0095, 1.03), (.031, .0090, .95)): L = [at(.086, .004, zz), at(.086 + .034 * l, .003, zz * 1.10), at(.086 + .060 * l, -.008, zz * 1.13), at(.086 + .074 * l, -.024, zz * 1.10)]; q = np.minimum(np.minimum(cone(P, L[0], L[1], r * 1.08, r), cone(P, L[1], L[2], r, r * .95)), cone(P, L[2], L[3], r * .95, r * .82)); f = q if f is None else smin(f, q, .003)
        for zz in (-.030, -.010, .010, .030): q = cone(P, w + sid * zz * .55, at(.084, .003, zz), .0165, .0118); back = q if back is None else smin(back, q, .012)
        f = smin(f, back, .006); f = smin(f, smin(cone(P, at(.018, -.004, .018), at(.062, -.010, .049), .0140, .0108), cone(P, at(.062, -.010, .049), at(.094, -.015, .054), .0105, .0085), .006), .010); f = smin(f, cone(P, w - unit(w - s.elbow[sd]) * .05, w, .029, .025, 1.), .02); V, F = nets(closed(np.broadcast_to(f, [len(q) for q in ax])), np.array([q[0] for q in ax]), ch); q = ease((V - w) @ fw, -.02, .03); W = s.one('hand' + k, len(V)) * q[:, None]; W[:, JJ.index('low' + k)] = 1 - q; s.add('hand', V, F, W, 'face', lin3(s.o['skin']) * 1.15 * (.85 + .3 * speck(V, 40.))[:, None], V)

    def shoes(s):
        for k, sd in (('L', 1), ('R', -1)):
            ch = .0045; ax, P = grid((-.11, .03, -.02), (.22, .19, .14), ch); lo = np.array([q[0] for q in ax]); X, Y, Z = P; net = lambda f: nets(closed(np.broadcast_to(f, [len(q) for q in ax])), lo, ch); f = lambda V: ap(s.U['foot' + k], V * [1, sd, 1]); foot = smin(cone(P, (-.036, .100, .046), (.112, .110, .030), .043, .028), egg(P, (.062, .108, .032), (.088, .046, .032)), .025); toe = smin(cone(P, (.140, .111, .026), (.178, .111, .040), .020, .008), cone(P, (.178, .111, .040), (.182, .111, .062), .008, .004), .008); up = smin(foot - .004, toe, .02); xm, zm = [-.06, -.01, .035, .075, .085, .105], [.088, .066, .066, .042, .06, .10]
            V, F = net(np.maximum(up, np.maximum(Z - np.interp(X, xm, zm), .004 - Z))); tr = np.abs(V[:, 2] - np.interp(V[:, 0], xm, zm)) < .007; vamp = (np.abs(np.abs(V[:, 1] - .110) - .010 - .16 * np.clip(.15 - V[:, 0], 0, .06)) < .0024) & (V[:, 0] > .080); C = np.where((tr | vamp)[:, None], lin3('#d0a552'), lin3(('#7a4a26', '#5a2f1a', '#8a5a2e', '#6a2a1c')[s.i % 4]) * (.8 + .4 * speck(V, 30.))[:, None]); s.add('shoe', f(V), F, s.one('foot' + k, len(V)), 'shoe', C, V)
            V, F = net(np.maximum(up - .004, np.maximum(Z - .009, -.003 - Z))); s.add('sole', f(V), F, s.one('foot' + k, len(V)), 'shoe', lin3('#2e1a10'), V); V, F = net(np.maximum(smin(foot + .002, cone(P, A0, A0 + V3(0, 0, .06), .036, .036), .03), Z - .13)); q = np.clip((V[:, 2] - .07) / .05, 0, 1); W = s.one('foot' + k, len(V)) * (1 - q)[:, None]; W[:, JJ.index('shin' + k)] = q; s.add('foot', f(V), F, W, 'face', lin3(s.o['skin']) * .95, V)

    # -------------------------------------------------------------- what flies
    def flying(s):
        """Ends of the sash and of the turban: strips that stream back, each with its own beat; worked out anew for every picture."""
        import opening_cloth as OC
        o, g = s.o, s.g
        def strip(j, at, d, L, w0, w1, mat, col, beat, amp, face_, nv=9, nu=44):
            if s.calm: d, beat, amp, L = V3(o.get('hang', -.42), d[1], -.9), beat * .45, amp * .42, L * o.get('short', 1)      # a light wind from the front
            u = np.linspace(0, 1, nu); v = np.linspace(-1, 1, nv); U, VV = np.meshgrid(u, v, indexing='ij'); wd = w0 + (w1 - w0) * u ** .6; e = np.minimum((1 - U) * L, (1 - np.abs(VV)) * wd[:, None]); C = np.repeat(lin3(col)[None], nu * nv, 0) * (.85 + .3 * speck(np.c_[U.ravel() * L, VV.ravel() * .05, 0 * U.ravel()] + s.i, 22.))[:, None]; s.loose.append(dict(j=j, at=V3(*at), d=unit(d), L=L, wd=wd, beat=beat, amp=amp, face=unit(face_), nu=nu, v=v, ph=g.uniform(0, 6.28, 5))); s.parts.append(('strip', np.zeros((nu * nv, 3), np.float32), OC.grid_faces(nu, nv), None, mat, C)); s.rest.append(np.stack([VV * wd[:, None], U * L, e], -1).reshape(-1, 3).astype(np.float32))
        if o['head'] == 'turban': strip('head', HEADC + V3(-.105, -.02, .035), (-1, -.10, -.32), g.uniform(.26, .42), .022, .040, 'turban%d' % s.i, o['turban'], 3.1, .055, (.1, 1, .35))
        for q, l in ((-.045, g.uniform(.36, .46)), (-.10, g.uniform(.28, .38))): strip('waist', (q - .05, -.175 - .01 * (q < -.05), 1.035), (-1, -.16, -.75 - 2 * q), l, .026, .062, 'sash%d' % s.i, o['sash'], 2.4 - 3 * q, .05, (.0, 1, .25))

    def mesh(s, B):
        t = s.k / FPS; z = s.z; Ms = [B[j] @ s.back[j] for j in JJ]; out = []; p = 2 * math.pi * t / s.r.gait.T
        for q, sw in zip(s.skins, s.sway):
            V = q(Ms)
            if sw is not None: a, l, n = sw; a = a * (.30 if s.calm else 1); w = .55 + .55 * np.sin(p - l * 5.5 + s.i) + .35 * np.sin(1.46 * p - l * 13 + 2) + .22 * np.sin(2.01 * p + l * 21); V = V + (a * z * .034 * w)[:, None] * n + (a * z * (np.sin(p - l * 4 + 1.3 + s.i) + .4))[:, None] * V3(-.014, 0, .020)
            out.append(V)
        for q in s.loose:
            a = ap(B[q['j']], [q['at'] * z])[0]; u = np.linspace(0, 1, q['nu']); ph = q['ph']; w = 2 * math.pi * q['beat']; d = q['d'] + V3(0, 0, .16 * math.sin(p + ph[0]) + .06 * math.sin(1.7 * p + ph[1])); n = unit(q['face'] - d * (q['face'] @ d) / (d @ d)); b = np.cross(unit(d), n); A = q['amp'] * z * u ** .8; c = a + np.outer(u * q['L'] * z, d) + np.outer(A * (np.sin(w * t - 7.5 * u + ph[2]) + .28 * np.sin(1.63 * w * t - 14 * u + ph[3])), n) + np.outer(A * .55 * np.sin(.8 * w * t - 6 * u + ph[4]), b)
            r = u[:, None] * 1.1 * np.sin(.9 * w * t - 5 * u + ph[1])[:, None]; W = np.cos(r) * b + np.sin(r) * n; cr = .16 * np.sin(q['v'] * 5 + 6 * u[:, None] + ph[0]); out.append((c[:, None] + (q['v'][None, :, None] * W[:, None] + cr[..., None] * n) * (q['wd'] * z)[:, None, None]).reshape(-1, 3))
        return out


def clothe(rider, i, cell=.0075):
    """Takes the plain man off and puts the dressed one on."""
    s = Suit(rider, i, cell); m = rider.man; m.parts = s.parts; m.rest = s.rest; m.suit = s; m.mesh = s.mesh; return s


class Sitter:
    """One of the three on the elephant, in the form in which Suit knows a rider. under: how far a point is from what he sits on."""
    class gait: T = 2.4
    def __init__(s, h, n, under): s.h, s.n, s.man, s.under = h, n, (h.men + [h.mah])[n], under
    def places(s, k):
        k = min(k, len(s.h.M) - 1); L, pl = s.h.pose(k); g = {0: {1: 'st1', -1: 'st-1'}, 1: {1: 'spear', -1: 'spear'}, 2: {-1: 'ankus'}}[s.n]; return None, L[s.n][1], dict(fist={sd: pl[n][:3, 2] for sd, n in g.items()}, lay={1: s.h.lay} if s.n == 2 else {}), None, None
def crew(h, cell=.0075):
    """Dresses drummer, guard and mahout of a Howdah (opening_army.py)."""
    for n, f in enumerate((lambda x, y, z: z - .150, lambda x, y, z: z - .150, lambda x, y, z: np.hypot(y, z + .52) - .42)): clothe(Sitter(h, n, f), len(MEN) - 3 + n, cell)
