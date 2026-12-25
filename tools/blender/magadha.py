"""The two machines of Magadha, of which the old Jain books tell: King Ajatashatru had them made for his war against the Vajjis.
mahashila: Mahashilakantaka, which threw stones. A great bow of bamboo on a heavy frame pulls a bent throwing arm upright: no box of weights and no long beam as on the stone thrower of 1300.
rathamusala: a chariot with maces, which ran without horse and driver. Men push it from inside, under a roof of hides; a drum in front, turned by the wheels, swings the maces.
No picture and no remains of either are known: every form here is ours.

    python3 tools/blender/magadha.py <outdir> mahashila:<dir>       one direction (0-7); FR=0,5 renders only some pictures
    python3 tools/blender/magadha.py <outdir> sheet:mahashila       packs the eight directions
"""
import os
from kit import *
from core import OUT, WHAT
import core
R = math.radians; PI2 = 2 * math.pi; V = Vector; WHO = WHAT.split(':')[1 if WHAT.startswith('sheet:') else 0]
hue = lambda h: Vector(core.lin(h)[:3])
WOOD, PALE, DARK, IRON, COIR, BAMBOO, HIDE, BRONZE, STONE = [hue(q) for q in ('#7a4a2a', '#a5713f', '#4a2f1e', '#4c4f54', '#c8ab70', '#c9a64e', '#7a4c2e', '#d09a3c', '#a39a8a')]
THROW = [1., .55, .0, -.10, .05, .0]      # how far the arm is pulled back in each picture of the throw
WIND = [.08, .28, .48, .68, .86, 1.]      # men wind it down again
BASE = V((.10, 0, .42)); ARM = 1.50


def bent(q, n=14):
    """The throwing arm: upright and straight when it is free (0), drawn back and bent like a rod when it is loaded (1)."""
    P = [BASE.copy()]; d = ARM / n
    for i in range(n): u = (i + .5) / n; a = R(86 + q * (22 + 62 * u ** .8)); P.append(P[-1] + V((math.cos(a), 0, math.sin(a))) * d)
    return P


def crew_free(Base):
    class Machine(Base):
        def __init__(self): self.root = joint(); self.sets = {}; self.build()
        def show(self, key):
            for k, j in self.sets.items():
                for o in j.children_recursive: o.hide_render = k != key
    return Machine


def wheel_planks(car, p, y, r=.27):
    """A wheel sawn from three thick planks, with a bronze boss."""
    from horse import Kit, TIMBER
    w = joint(car, p); G = Kit(); G.lathe((0, -y * .045, 0), (0, y, 0), [(0, .001, WOOD), (0, r - .02, WOOD), (.006, r, DARK), (.084, r, DARK), (.09, r - .02, PALE), (.09, r * .42, PALE), (.096, r * .40, DARK), (.10, r * .30, BRONZE), (.15, r * .22, BRONZE), (.16, .001, BRONZE)], 22)
    for x in (-.32, .32): G.tube([(x * r, y * .048, -r * .90), (x * r, y * .048, r * .90)], .010, DARK, 4)
    G.make(TIMBER, w); return w


def mahashila(Base):
    from horse import DYE as D, Kit, TIMBER, METAL, CLOTH
    class Mahashila(crew_free(Base)):
        def build(self):
            c = self.car = joint(self.root); W, B, M = Kit(), Kit(), Kit(); beam = lambda a, b, r, col=WOOD, n=8: W.tube([V(a), V(b)], r, col, n)
            for y in (1, -1):
                beam((-1.10, y * .40, .34), (.88, y * .40, .34), .085, WOOD, 4); beam((.36, y * .40, .34), (.30, y * .40, 1.42), .090, PALE, 4)      # sill and post, square
                beam((.86, y * .40, .40), (.34, y * .40, 1.18), .052, WOOD); beam((-.42, y * .40, .40), (.27, y * .40, 1.12), .052, WOOD)
                M.lathe((.30, y * .40, 1.42), (0, 0, 1), [(0, .10, BRONZE), (.05, .115, BRONZE), (.09, .07, BRONZE), (.15, .085, BRONZE), (.22, .001, BRONZE)], 10)
                for x in (-.72, -.20, .62): B.tube([(x - .07, y * .40, .34), (x + .07, y * .40, .34)], .100, D['team'], 8)
                for z in (.66, 1.02): B.tube([(.33, y * .40, z - .05), (.325, y * .40, z + .05)], .104, COIR, 8)
            for x in (-1.0, -.45, .10, .80): beam((x, -.46, .33), (x, .46, .33), .060, DARK, 6)
            for k in range(6): W.rows([[V((-.98 + a * .055 + .11 * k, y, .405 + b * .012)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))] for y in (-.34, .34)], [[(PALE, WOOD, PALE * .85)[k % 3]] * 5] * 2)
            beam((.30, -.52, 1.28), (.30, .52, 1.28), .070, DARK); B.tube([(.27, -.26, 1.28), (.27, .26, 1.28)], .125, HIDE, 10)      # where the arm strikes: a cushion of hide
            for y in (-.20, 0, .20): B.tube([(.27, y - .025, 1.28), (.27, y + .025, 1.28)], .133, COIR, 10)
            # a railing as at the old stupas and gates, on the front board
            for z in (.50, .62, .74): beam((.90, -.40, z), (.90, .40, z), .026, PALE, 6)
            for y in (-.40, -.20, 0, .20, .40): beam((.90, y, .36), (.90, y, .84), .034, WOOD, 6)
            beam((.90, -.44, .86), (.90, .44, .86), .040, PALE, 6)
            for y in (-.20, 0, .20): M.disc((.935, y, .62), (1, 0, 0), .070, BRONZE, D['team'], 12)
            # the windlass behind
            for y in (1, -1): beam((-1.0, y * .36, .36), (-1.0, y * .36, .72), .050, WOOD, 6)
            u = self.winch = joint(c, (-1.0, 0, .70)); G, Q = Kit(), Kit(); G.tube([(0, -.47, 0), (0, .47, 0)], .050, DARK, 8); Q.tube([(0, -.12, 0), (0, .12, 0)], .078, COIR, 10)
            for y in (-.46, .46):      # at either end a wheel with eight pegs to pull it round
                G.tube([(.20 * math.cos(t), y, .20 * math.sin(t)) for t in (PI2 * i / 20 for i in range(20))], .030, WOOD, 6, closed=True)
                for i in range(8): t = PI2 * i / 8; q = V((math.cos(t), 0, math.sin(t))); G.tube([q * .20 + V((0, y, 0)), q * .285 + V((0, y, 0))], .017, PALE, 6); i % 2 or G.tube([V((0, y, 0)), q * .20 + V((0, y, 0))], .022, WOOD, 6)
            G.make(TIMBER, u); Q.make(CLOTH, u)
            W.make(TIMBER, c); B.make(CLOTH, c); M.make(METAL, c); self.wheels = [wheel_planks(c, (x, y * .53, .27), y) for x in (-.72, .56) for y in (1, -1)]
            for k, (x, y, z, r) in enumerate(((.62, -.17, .47, .10), (.62, .06, .47, .11), (.63, .26, .46, .09), (.44, -.05, .47, .10), (.60, -.05, .61, .095), (.45, .18, .46, .09))): ball(r, mat(('#8d8478', '#a39a8a', '#776f64')[k % 3], .95, noise=.2, scale=10), c, (x, y, z), (1, 1, .85), seg=10)
            for y in (1, -1):      # pennants on the posts
                P = Kit(); P.tube([(.30, y * .40, 1.55), (.30, y * .40, 2.05)], .016, DARK, 5); P.rows([[V((.30 - .42 * u, y * .40 + .035 * math.sin(7 * u), 2.02 - .10 * u + s * (.115 * (1 - u) + .004))) for s in (1, .33, -.33, -1)] for u in (0, .25, .5, .75, 1.)], [[D['turmeric'], D['team'], D['team'], D['turmeric']]] * 5, closed=False); P.make(CLOTH, c)
            for k in range(-1, len(THROW) + len(WIND)): j = joint(c); self.sets[k] = j; self.spring(j, k)
        def spring(self, j, k):
            """Arm, great bow, ropes and stones, as they are in this picture."""
            q = 1. if k < 0 else THROW[k] if k < len(THROW) else WIND[k - len(THROW)]; P = bent(q); W, B = Kit(), Kit()
            for i in range(7): a = PI2 * i / 6; o = V((0, 0, 0)) if i == 6 else V((0, math.cos(a), math.sin(a))) * .040; m = len(P) - (i % 3) * 2; W.tube([p + o for p in P[:m]], .026, lambda u, i=i: BAMBOO * (.80 + .07 * (i % 4)) if (u * 7 + i * .3) % 1 > .14 else BAMBOO * .45, 6)
            for i in (1, 4, 7, 10): B.tube([P[i], P[i] + (P[i + 1] - P[i]) * .55], .080, COIR if i % 2 else D['team'], 8)
            t = P[-1]; d = (P[-1] - P[-2]).normalized(); up = V((-d.z, 0, d.x)); up = up if up.z > 0 or q < .3 else -up; cup = t + d * .10 + up * .02
            for r_, s in ((.15, 0), (.17, .05), (.165, .09)): B.tube([cup + (d * math.cos(a) + V((0, 1, 0)) * math.sin(a)) * r_ + up * s for a in (PI2 * i / 14 for i in range(14))], .026, HIDE, 6, closed=True)
            B.lathe(cup - up * .02, tuple(up), [(0, .001, HIDE), (0, .15, HIDE), (.02, .16, HIDE * .8), (.03, .001, HIDE * .6)], 12)
            # the bow: two horns of bundled bamboo before the posts; their tips are tied to the arm
            tie = P[9]; tips = []
            for y in (1, -1):
                H = [V((.44, 0, 1.02))]; n = 10; L = 1.18 / n
                for i in range(n): u = (i + .5) / n; a = R(8 + q * (18 + 44 * u) - 14 * u * (1 - q)); H.append(H[-1] + V((-math.sin(a), y * math.cos(a), .03)) * L)
                for o in range(5): e = V((0, 0, .034 * (o - 2))) + V((.018 * (o % 2), 0, 0)); W.tube([p + e for p in H[:len(H) - (o % 2) * 2]], .024, lambda u, o=o: BAMBOO * (.82 + .06 * o) if (u * 5 + o * .4) % 1 > .15 else BAMBOO * .45, 6)
                for i in (2, 5, 8): B.tube([H[i], H[i] + (H[i + 1] - H[i]) * .6], .092 - .004 * i, D['team'] if i == 5 else COIR, 8)
                tips.append(H[-1]); B.tube([H[-1], (H[-1] + tie) / 2 + V((0, 0, -.02 - .10 * (q < .2))), tie], .017, COIR, 5)
            if k < 0 or k >= len(THROW) or q > .9: B.tube([P[-3], (P[-3] + V((-1.0, 0, .76))) / 2, V((-1.0, 0, .76))], .018, COIR, 5)
            W.make(TIMBER, j); B.make(CLOTH, j)
            def stones(o, spread, seed):
                for i in range(7): g = core.rnd; a = i * 2.4 + seed; r_ = .085 * (i % 3) * .8; ball(.058 + .012 * (i % 3), mat(('#8d8478', '#b3aa9a', '#776f64')[i % 3], .95, noise=.2, scale=12), j, o + V((spread[0] * (i - 3), r_ * math.sin(a) + spread[1] * (i % 3 - 1), r_ * math.cos(a) + spread[2] * (i % 4))), seg=8)
            if k <= 1 and k < len(THROW): stones(cup + up * .10, (.0, .05, .0), 0)
            elif k == 2: stones(cup + V((.22, 0, .30)), (.09, .07, .05), 1)
            elif k >= len(THROW) + 5: stones(cup + up * .10, (.0, .05, .0), 0)
        def pose(self, anim, i, n, d):
            k = -1 if anim in ('idle', 'walk') else i if anim == 'attack' else len(THROW) + i; self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.show(k); self.car.location = (0, 0, .015 if k == 2 else 0); self.car.rotation_euler = (0, R(2.5 if k == 2 else 0), 0); self.winch.rotation_euler = (0, R(-30 * i if anim == 'wind' else 0), 0)
            for w in self.wheels: w.rotation_euler = (0, R(180 * i / 4) if anim == 'walk' else 0, 0)
            bpy.context.view_layer.update()
    return Mahashila


def rathamusala(Base):
    from horse import DYE as D, Kit, TIMBER, METAL, CLOTH
    class Ratha(crew_free(Base)):
        def build(self):
            c = self.car = joint(self.root, (0, 0, .50)); W, B, M = Kit(), Kit(), Kit(); beam = lambda a, b, r, col=WOOD, n=8: W.tube([V(a), V(b)], r, col, n)
            Y = .36; side = [(-.92, -.20), (-.92, .30), (-.66, .62), (.20, .62), (.62, .26), (.62, -.20)]      # the body seen from the side: long, with a sloping brow
            for y in (1, -1):
                n = 11
                for k in range(n):      # upright planks up to the roof line
                    x0, x1 = -.90 + 1.50 * k / n, -.90 + 1.50 * (k + 1) / n - .012; top = lambda x: float(np.interp(x, [q[0] for q in side[1:5]], [q[1] for q in side[1:5]])); col = (WOOD, PALE * .9, WOOD * 1.15)[k % 3]; W.rows([[V((x, y * (Y + s * .018), z)) for x, z in ((x0, -.20), (x1, -.20), (x1, top(x1)), (x0, top(x0)))] for s in (-1, 1, 1)], [[col] * 4] * 3); m = [V((x, y * (Y + .018), z)) for x, z in ((x0, -.20), (x1, -.20), (x1, top(x1)), (x0, top(x0)))]; W.rows([m, [sum(m, V()) / 4 + V((0, y * .004, 0))] * 4], [[col] * 4] * 2)
                for z in (-.10, .20): B.tube([(-.92, y * (Y + .03), z), (.62, y * (Y + .03), z)], .032, D['team'], 6)
                for x in (-.70, -.34, .30): M.disc((x, y * (Y + .055), .05), (0, y, 0), .085, BRONZE, D['team'], 12)
                beam((-.92, y * Y, -.20), (.98, y * Y, -.20), .058, DARK, 6)      # the shafts that carry the drum
            # roof of overlapping hides, laid like tiles over front and back
            T = [V((x, 0, z)) for x, z in side[1:5]]; S_ = []
            for a, b in zip(T[:-1], T[1:]): m = max(1, round((b - a).length / .21)); S_ += [a + (b - a) * (i / m) for i in range(m)]
            S_.append(T[-1])
            W.rows([[p + V((0, y, .012)) for y in (-.43, .43)] for p in S_], [[HIDE * .38] * 2] * len(S_), closed=False)      # a dark hide beneath, so that no light falls between the tiles
            for i in range(len(S_) - 1):
                a, b = S_[i], S_[i + 1]; nrm = V((-(b - a).z, 0, (b - a).x)).normalized()
                g = np.random.RandomState(7 + i); cut = np.r_[-.45, np.sort(-.45 + .30 * np.arange(1, 3) + g.uniform(-.07, .07, 2)), .45]; p = lambda v, y, h: v + V((0, y, 0)) + nrm * h
                for k in range(3):      # whole hides, dark and uneven, the upper over the lower
                    ys = np.linspace(cut[k] - .02, cut[k + 1] + .02, 9); ys[0], ys[-1] = max(ys[0], -.45), min(ys[-1], .45); col = HIDE * g.uniform(.40, .66); e = 1.10 + .10 * np.sin(np.arange(9) * 1.3 + g.uniform(0, 6)) + g.uniform(-.05, .05, 9); h = .030 + .012 * (k % 2) + .006 * np.sin(np.arange(9) * 2.1 + k); blot = [col * (1.0 + .22 * math.sin(q * 1.7 + i + k)) for q in range(9)]
                    W.rows([[p(a, y, .018) for y in ys], [p(a.lerp(b, .5), y, u + .012) for y, u in zip(ys, h)], [p(a.lerp(b, q - .10), y, u + .024) for y, u, q in zip(ys, h, e)], [p(a.lerp(b, q), y, u + .010) for y, u, q in zip(ys, h, e)]], [blot, blot[::-1], [col * 1.15] * 9, [col * .35] * 9], closed=False)
            for y in (-.44, .44): B.tube([p + V((0, y, .03)) for p in S_], .030, D['team'], 6)
            for k in range(6): y0 = -.36 + .12 * k; W.rows([[V((.625, y, z)) for y, z in ((y0, -.2), (y0 + .11, -.2), (y0 + .11, .25), (y0, .25))], [V((.655, y, z)) for y, z in ((y0 + .008, -.19), (y0 + .102, -.19), (y0 + .102, .24), (y0 + .008, .24))], [V((.66, y0 + .055, .02))] * 4], [[(PALE, WOOD)[k % 2]] * 4] * 3)
            for x in (-.80, -.52, -.24, .04, .30):
                for y in (1, -1): B.rows([[V((x + a, y * .40, -.20)) for a in (-.13, .13)], [V((x + a, y * .415, -.36)) for a in (-.12, .12)]], [[HIDE * .8] * 2, [HIDE * .5] * 2], closed=False)      # a skirt of leather: nobody sees the feet inside
            W.make(TIMBER, c); B.make(CLOTH, c); M.make(METAL, c)
            for y in (1, -1):
                P = Kit(); P.tube([(-.62, y * .30, .60), (-.62, y * .30, 1.24)], .020, DARK, 6); P.ball(V((-.62, y * .30, 1.28)), .042, BRONZE); P.rows([[V((-.62 - .46 * u, y * .30 + .04 * math.sin(7 * u), 1.20 - .10 * u + s * (.125 * (1 - u) + .004))) for s in (1, .33, -.33, -1)] for u in (0, .25, .5, .75, 1.)], [[D['turmeric'], D['team'], D['team'], D['turmeric']]] * 5, closed=False); P.make(CLOTH, c)
            # two tall wheels with sixteen spokes and a bronze tyre
            self.wheels = []
            for y in (1, -1):
                w = joint(c, (-.12, y * .55, .0)); self.wheels.append(w); G, N = Kit(), Kit(); r = .50; ring = lambda q, t, col, K_, sg=26: K_.tube([(q * math.cos(a), 0, q * math.sin(a)) for a in (PI2 * i / sg for i in range(sg))], t, col, 6, closed=True); ring(r - .045, .040, PALE, G); ring(r - .010, .026, BRONZE, N)
                for k in range(16): a = PI2 * k / 16; G.tube([(.07 * math.cos(a), 0, .07 * math.sin(a)), ((r - .06) * math.cos(a), 0, (r - .06) * math.sin(a))], [.022, .014], D['team'] if k % 4 == 0 else WOOD, 6)
                N.lathe((0, -y * .08, 0), (0, y, 0), [(0, .001, BRONZE), (0, .09, BRONZE), (.05, .10, BRONZE), (.11, .10, BRONZE), (.16, .070, BRONZE), (.24, .045, BRONZE), (.27, .001, BRONZE)], 12); G.make(TIMBER, w); N.make(METAL, w)
            # the drum with its maces
            g = self.drum = joint(c, (1.04, 0, .09)); W, N, B = Kit(), Kit(), Kit(); W.tube([(0, -.50, 0), (0, .50, 0)], .085, WOOD, 12)
            for y in (-.46, -.155, .155, .46): N.tube([(0, y - .025, 0), (0, y + .025, 0)], .102, BRONZE, 12)
            for k in range(8):
                y = -.42 + .84 * k / 7; a = PI2 * (k * 3 % 8) / 8; o = V((math.cos(a), 0, math.sin(a))); e = V((0, y, 0)); W.tube([e + o * .07, e + o * .38], [.018, .023], DARK, 6); h = e + o * .38
                N.lathe(h, tuple(o), [(-.02, .024, BRONZE), (.0, .050, BRONZE), (.035, .078, IRON * 1.7), (.075, .086, IRON * 1.7), (.115, .070, IRON * 1.7), (.145, .034, BRONZE), (.185, .001, IRON * 1.6)], 9)
                for i in range(6): b = PI2 * i / 6; s = V((0, 1, 0)); t = o.cross(s); q = (s * math.cos(b) + t * math.sin(b)); N.tube([h + o * .07 + q * .07, h + o * .075 + q * .125], [.017, .002], IRON * 1.6, 4)
            W.make(TIMBER, g); N.make(METAL, g); K = Kit()
            for y in (1, -1): K.tube([(.98, y * .37, -.22), (1.04, y * .37, .10)], .055, DARK, 6); K.lathe((1.04, y * .36, .09), (0, y, 0), [(-.06, .11, DARK), (.09, .11, DARK), (.10, .001, DARK)], 10)
            K.make(TIMBER, c)
        def pose(self, anim, i, n, d):
            self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); t = 0 if anim == 'idle' else i / max(n, 1); self.drum.rotation_euler = (0, R(360 * t * (1 if anim == 'walk' else 1)), 0); self.car.location = (0, 0, .50 + (.012 * math.sin(4 * math.pi * t) if anim != 'idle' else 0))
            for w in self.wheels: w.rotation_euler = (0, R(90 * t) if anim == 'walk' else 0, 0)
            bpy.context.view_layer.update()
    return Ratha


SETS = dict(mahashila=[('idle', 1, '', None), ('walk', 4, '', None), ('attack', len(THROW), '', None), ('wind', len(WIND), '', None)], rathamusala=[('idle', 1, '', None), ('walk', 8, '', None), ('attack', 8, '', None)])
TIMES = dict(mahashila={'attack': .70, 'wind': 4.6}, rathamusala={'attack': .8}); ROOM = dict(mahashila=(400, 400, 200, 285), rathamusala=(400, 360, 200, 265)); SIZE = dict(mahashila=.86, rathamusala=.84)


def job():
    import pixel_art as px, gunpowder as gp
    K = WHO; px.SETS[K] = SETS[K]; px.TIMES[K] = TIMES[K]; px.TWIN[K] = {}; M = dict(mahashila=mahashila, rathamusala=rathamusala)[K](gp.Cannon)
    px.MOUNTED = (*px.MOUNTED, K); px.Mounted = lambda kind: M(); px.SIZE = SIZE[K]; px.SW, px.SH, px.SAX, px.SAY = core.fit(*ROOM[K])
    if WHAT.startswith('sheet:'):
        entry = {}; px.SPR = OUT; px.manifest = lambda edit: edit({'units': entry}); import sheets; sheets.SPR = OUT
        px.assemble(K); json.dump({'group': 'units', 'entry': entry[K]}, open(os.path.join(OUT, K + '.json'), 'w'))
    else: px.render_dir(K, int(WHAT.split(':')[1]))


if __name__ == '__main__': job(); print('done', WHAT)
