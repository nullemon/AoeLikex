"""The battering ram: under a bowed roof of thick planks and rows of clayed bamboo mats swings a trunk bound with iron; its head is an elephant's brow cast in iron and bronze. Four men push it and swing it; no animals, no skins. Ahead is +X."""
from siege import *
SETS = [('idle', 1), ('walk', 8), ('attack', 8), ('wind', 4)]; TIMES = {'attack': 1.28, 'wind': .9}; TWIN = {20: 0}
OUT = .30; SWING = (-.42, -.68, .46, .62, .34, -.02, -.28, -.32); AFTER = (-.14, .12, .05, .0)
ROCK = ((-.6, -.02), (-1.6, -.05), (1.0, .03), (2.6, .09), (-2.2, .06), (-1.0, .03), (1.3, .01), (.6, 0)); CALM = ((-.7, 0), (.3, 0), (-.1, 0), (0, 0))      # how the frame pitches and rolls with it
# hauled back, let go; the blow falls at the third picture (0.32 s), as the game counts it
AX, EAVE, TOP, HANG, WIDE = .40, 1.10, 1.92, .92, .74
CLAY, CANE = hue('#6e5542'), hue('#a98a55')


def half(q): return WIDE * math.copysign(abs(math.sin(q)) ** .80, math.sin(q)), EAVE - .06 + (TOP - EAVE + .06) * max(0, math.cos(q)) ** .72
def roof(x, s, lift):
    """A point of the roof: s from the ridge down, 1 at the eaves; beyond that it hangs."""
    q = max(-1, min(1, s)); y, z = half(R(90 * q)); n = V((0, y / WIDE, max(.10, math.cos(R(90 * q))))).normalized(); p = V((x, y, z)) + n * lift; p.z -= .75 * max(0, abs(s) - 1); return p


class Unit(Machine):
    G = 1.12; MEN = dict(rm_1='bare', rm_2='bare', rm_3='tunic', rm_4='bare')

    def build(self):
        c = self.car; A = Parts(c); Y = .56; rn = np.random.RandomState(5)
        for y in (1, -1):
            a, b = (-1.42, y * Y, .46), (1.34, y * Y, .46); A.bar(a, b, .085, .110)
            for t in (.08, .36, .64, .92): A.band(a, b, t, .085, .110)
            A.tusker((1.42, y * Y, .48), (1, 0, 0), .95); A.cap((-1.44, y * Y, .46), (-1, 0, 0), .11)
            for x in (-1.06, .0, 1.06): a, b = (x, y * Y, .56), (x, y * (Y + .02), EAVE - .02); A.bar(a, b, .075, .075, OAK, (1, 0, 0)); A.band(a, b, .80, .075, .075, up=(1, 0, 0))
            for x in (-1.0, .06): A.bar((x, y * Y, .56), (x + .94, y * Y, EAVE - .08), .045, .055, TEAK * .9)
            A.bar((-1.36, y * (Y + .03), EAVE), (1.36, y * (Y + .03), EAVE), .075, .085, TEAK)
        for x in (-1.26, 1.22): A.bar((x, -.62, .44), (x, .62, .44), .070, .075, DARK * 1.4)
        A.bar((-1.36, 0, TOP - .10), (1.36, 0, TOP - .10), .075, .090, TEAK)
        for x in (-.50, .80): A.bar((x, -.60, EAVE + .30), (x, .60, EAVE + .30), .065, .075, OAK)      # from these the trunk hangs
        for x in (-1.28, 0, 1.28): A.W.tube([V((x, *half(R(-90 + 6 * k)))) - V((0, 0, .03)) for k in range(31)], .050, OAK * 1.1, 8)
        A.bar((-1.38, -.52, .72), (-1.38, .52, .72), .050, .055, PALE); [A.bar((-1.38, y * .50, .46), (-1.38, y * .50, .80), .050, .050, TEAK, (1, 0, 0)) for y in (1, -1)]      # the bar behind
        A.bar((-.36, -1.12, .70), (-.36, 1.12, .70), .050, .055, PALE)      # the cross beam with its upright handles
        for y in (1, -1): A.bar((-.36, y * 1.08, .56), (-.36, y * 1.08, 1.02), .040, .040, PALE, (1, 0, 0)); A.coil((-.36, y * 1.00, .70), (-.36, y * 1.16, .70), .055, 4, .020)
        # the roof: planks from end to end, the mats in even rows over them
        for k in range(14):
            s0, s1 = -1.10 + 2.20 * k / 14, -1.10 + 2.20 * (k + 1) / 14; e = .012; w = PALE * rn.uniform(.62, .85); end = .03 * rn.uniform(-1, 1); ring = lambda x: [roof(x, s0 + e, .0), roof(x, s0 + e, .060), roof(x, (s0 + s1) / 2, .066), roof(x, s1 - e, .060), roof(x, s1 - e, .0), roof(x, s0 + e, .0)]
            xs = np.linspace(-1.46 + end, 1.46 + end, 9); mid = lambda x: [sum(ring(x)[:5], V()) / 5] * 6; A.W.rows([mid(xs[0])] + [ring(x) for x in xs] + [mid(xs[-1])], [[w * 1.3] * 6] + [[w] * 6] * 9 + [[w * 1.3] * 6])
        for e in (1, -1):
            for s0, s1 in ((.56, .92), (.27, .64), (-.02, .35)):
                for h in (1, -1):
                    for m in range(2):
                        x0 = h * (.20 + .56 * m); x1 = h * (.20 + .56 * (m + 1) - .015); col = CLAY * rn.uniform(.93, 1.07); nx, ns = 26, 20; ph = rn.uniform(0, 6); rows, cols = [], []
                        for i in range(nx + 1):
                            r_, c_ = [], []
                            for k in range(ns + 1):
                                u, v = i / nx, k / ns; s = s0 + (s1 - s0) * v; x = x0 + (x1 - x0) * u; wv = (i // 2 + k // 2) % 2; rim = i in (0, nx) or k in (0, ns); worn = max(0, math.sin(x * 8 + ph) * math.sin(s * 12 + ph * 2) - .60) * 1.4
                                r_.append(roof(x, e * s, .070 + .034 * v + .006 * wv)); c_.append(CANE * .60 if rim else (col * (1 - worn) + CANE * worn) * (.86 + .24 * wv) * rn.uniform(.97, 1.03))
                            rows.append(r_); cols.append(c_)
                        A.B.rows(rows, cols, closed=False); A.B.rows([[roof(x0 + (x1 - x0) * i / 12, e * s1, g) for g in (.104, .066)] for i in range(13)], [[CANE * .5] * 2] * 13, closed=False)
        def over(x0, x1, lift, K, col, top=1.06):      # a band laid over the whole roof
            X = np.linspace(x0, x1, 9); S_ = np.linspace(-top, top, 45); K.rows([[roof(x, s, lift) for s in S_] for x in X], [[(D['gold'] if m in (0, 8) or j in (0, 1, 43, 44) else D['team'] * (1 if (j // 2) % 2 else .92)) if col is None else col * (1.5 if m in (1, 7) else 1.1) for j in range(45)] for m in range(9)], closed=False)
        over(-.25, .25, .125, A.B, None, 1.36)      # the strong cloth in the middle, hanging down on both sides
        for x in (-1.36, 1.36):
            over(x - .06, x + .06, .085, A.S, IRON)
            for k in range(9): p = roof(x, -1 + .25 * k, .10); A.S.ball(p, .034, IRON * 2.3, 7)
        for x in (-.95, -.52, .52, .95): p = roof(x, 0, .10); A.M.lathe(p, (0, 0, 1), [(-.02, .095, BRASS * .6), (.015, .095, BRASS), (.03, .070, BRASS * .8), (.04, .045, BRASS), (.045, .001, BRASS)], 12)
        for s in (1, -1):      # the gable: short boards, and a brass boss
            for k in range(9): y = -.52 + .13 * k; z = half(math.asin(min(1, abs(y) / WIDE) ** 1.25))[1] - .02; A.bar((s * 1.33, y, z), (s * 1.33, y, z - .30 - .03 * (k % 2)), .058, .022, (OAK, TEAK * 1.2, PALE * .8)[k % 3], (1, 0, 0))
            A.M.lathe((s * 1.355, 0, TOP - .18), (s, 0, 0), [(0, .13, BRASS * .6), (.02, .13, BRASS), (.035, .095, BRASS * .8), (.04, .07, BRASS), (.09, .035, BRASS), (.10, .001, BRASS)], 14)
        A.done(); self.wheels = [wheel(c, (x, y * .80, AX), y, AX) for x in (-.88, .88) for y in (1, -1)]
        # the trunk
        t = self.trunk = joint(c); G = Parts(t); G.W.tube([(-1.40, 0, 0), (-.4, .01, .006), (.6, -.006, 0), (1.56, 0, 0)], [.125, .138, .142, .138], hue('#74492b'), 14); G.W.lathe((-1.40, 0, 0), (-1, 0, 0), [(0, .125, PALE), (.01, .085, PALE * .7), (.012, .05, PALE), (.014, .001, PALE)], 14)
        for x in (-1.12, -.25, .25, 1.00): G.S.lathe((x - .05, 0, 0), (1, 0, 0), [(0, .135, IRON), (0, .162, IRON * 1.2), (.10, .162, IRON * 1.6), (.10, .135, IRON)], 14)
        for x in (-.62, .62): G.coil((x - .10, 0, 0), (x + .10, 0, 0), .142, 5, .026)
        G.B.lathe((1.16, 0, 0), (1, 0, 0), [(0, .15, D['gold']), (.03, .158, D['gold']), (.03, .156, D['team']), (.17, .156, D['team']), (.17, .158, D['gold']), (.20, .15, D['gold'])], 14)
        # its head: an elephant's brow of iron, bands and tusks of bronze, the trunk rolled in under it
        M, S = G.M, G.S; S.lathe((1.38, 0, .02), (1, 0, 0), [(0, .15, IRON), (.02, .215, IRON * 1.1), (.12, .255, IRON * 1.3), (.24, .265, IRON * 1.4), (.36, .235, IRON * 1.5), (.45, .165, IRON * 1.5), (.50, .08, IRON * 1.4), (.51, .001, IRON * 1.4)], 18)
        for x, r in ((1.42, .232), (1.60, .272)): M.lathe((x - .025, 0, .02), (1, 0, 0), [(0, r - .02, BRASS * .7), (0, r + .010, BRASS), (.05, r + .010, BRASS), (.05, r - .02, BRASS * .7)], 18)
        for y in (1, -1): S.lathe((1.74, y * .10, .15), (1, y * .25, .45), [(-.06, .12, IRON * 1.2), (.03, .105, IRON * 1.5), (.075, .06, IRON * 1.6), (.09, .001, IRON * 1.6)], 12); M.lathe((1.50, y * .235, .03), (-.35, y, 0), [(-.02, .001, BRASS * .6), (0, .19, BRASS * .7), (.02, .20, BRASS), (.035, .14, BRASS * .8), (.04, .001, BRASS * .8)], 14); G.B.ball((1.72, y * .205, .06), .028, DARK * .05, 7); M.tube(fine([(1.70, y * .12, -.13), (1.86, y * .17, -.17), (1.98, y * .15, -.06)], 4), [.045 - .0045 * k for k in range(9)], hue('#f0e2c0'), 8)
        S.tube(fine([(1.80, 0, -.06), (1.90, 0, -.18), (1.86, 0, -.31), (1.74, 0, -.33), (1.68, 0, -.25)], 4), [.105 - .0042 * k for k in range(17)], lambda u: IRON * (1.5 if int(u * 16) % 2 else .9), 10); M.lathe((1.86, 0, .10), (1, 0, .3), [(0, .075, BRASS * .7), (.03, .075, BRASS), (.045, .045, BRASS), (.08, .001, BRASS)], 12); G.done()

    def pose(self, anim, i, n, d):
        self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); at_, wk, wd = anim == 'attack', anim == 'walk', anim == 'wind'; g = self.G; s = SWING[i] if at_ else AFTER[i] if wd else 0; lift = .22 * s * s; self.trunk.location = (OUT + s, 0, HANG + lift); L = self.fresh()
        for x in (-.62, .62):
            for y in (1, -1): L.rope([V((x + .15, y * .10, EAVE + .26)), V((x + OUT + s, y * .158, HANG + lift))], .026)
        L.rope([V((-1.30 + OUT + s, 0, HANG + lift + .13)), V((-1.62 + s, .02, HANG - .06)), V((-1.70 + s * .8, -.06, .55))], .024)      # the hauling rope behind
        for w in self.wheels: w.rotation_euler = (0, R(180 * i / 8) if wk else 0, 0)
        self.rock(*(ROCK[i] if at_ else CALM[i] if wd else (0, 0))); q = s / .62
        for k, x, y, late in (('rm_1', -2.06, .34, 0), ('rm_2', -2.06, -.34, 3), ('rm_3', -.86, 1.21, 5), ('rm_4', -.86, -1.21, 1)):
            back = x < -1.5
            if wd and i < 3 and k in ('rm_1', 'rm_3'):      # one hand lets go: they look what the blow has done
                e = 1 if y > 0 else -1; p, R_, L_ = look(x, y, 'brow'); L_ = V((-1.43 * g, y + .10, .84)) if back else V((-.40 * g, y + .02 * e, .96)); p['sp'] = 8 if i < 2 else 14
            elif back and at_: h = V((-1.58 * g + s * .5, y * .55, .92 + .04 * q)); p = {**WORK, 'sp': 12 + 20 * q, 'dz': .10 - .04 * q, 'gL': (.24, .09, 0), 'gR': (-.24, -.09, 0), 'fR': 14 + 14 * max(0, q)}; x += .16 * q; R_, L_ = h + V((.02, -.08, 0)), h + V((-.02, .08, .0))      # they haul the trunk back and let the whole body go with it
            elif back: R_, L_ = V((-1.43 * g, y - .13, .84)), V((-1.43 * g, y + .13, .84)); p = push(i, late) if wk else {**WORK, 'sp': 20}
            else: e = 1 if y > 0 else -1; R_, L_ = V((-.40 * g, y - .02 * e, 1.06)), V((-.40 * g, y + .02 * e, .90)); p = push(i, late, 20) if wk else {**WORK, 'sp': 16 + 14 * max(0, q) if at_ else 14}
            self.put(k, x, y, 0, d, anim, i, p, R_, L_)
        L.done(); bpy.context.view_layer.update()
