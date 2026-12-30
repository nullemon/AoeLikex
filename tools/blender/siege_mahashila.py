"""The Mahashilakantaka: a frame of whole trunks, a huge bow of bundled bamboo and horn-coloured wood lying flat before it, a thick arm with a bowl; three men draw it with a great lever wheel. Ahead is +X."""
from siege import *
SETS = [('idle', 1), ('walk', 8), ('attack', 8), ('wind', 8)]; TIMES = {'attack': 1.28, 'wind': 4.6}; TWIN = {15: 17, 16: 17}
THROW = [1.10, .54, -.08, .12, -.05, .05, .0, .0]; ROCK = ((-1.0, -.02), (-1.8, -.04), (2.8, .06), (1.2, .05), (-2.2, .0), (.7, -.01), (0, 0), (0, 0)); WIND = [.0, .06, .16, .26, .36, .46, .56, .66, .76, .86, .94, 1.]      # ROCK: how the frame pitches with it
LOG, BARK, HORN, CANE = hue('#74492b'), hue('#4e3422'), hue('#8a4a24'), hue('#cfa24c')
FOOT, ARM = V((.02, 0, .62)), 2.22; WX, WZ, WR = -1.36, .94, .66


def arm_at(q, n=14):
    """Upright against the cross trunk when it is free (0), drawn back and bent when it is loaded (1)."""
    P_ = [FOOT.copy()]
    for i in range(n): u = (i + .5) / n; a = R(88 + q * (34 + 40 * u)); P_.append(P_[-1] + V((math.cos(a), 0, math.sin(a))) * (ARM / n))
    return P_


class Unit(Machine):
    G = 1.30; MEN = dict(ma_1='bare', ma_2='bare', ma_3='tunic')

    def trunk(self, A, a, b, r, col=LOG, seg=12):
        """A whole trunk: not quite straight, dark furrows, sawn pale ends."""
        a, b = V(a), V(b); d = (b - a).normalized(); q = d.to_track_quat('Z', 'Y').to_matrix(); L = (b - a).length; rows, cols = [], []
        for i in range(13):
            f = i / 12; p = a.lerp(b, f); rows.append([p + q @ V((math.cos(g), math.sin(g), 0)) * r * (1 + .05 * math.sin(7 * f + s) + .04 * (s % 2)) for s, g in ((s, PI2 * s / seg) for s in range(seg))]); cols.append([col * (1.15 if (s + i // 4) % 3 else .60) for s in range(seg)])
        A.W.rows(rows, cols)
        for p, o in ((a, -d), (b, d)): A.W.lathe(p, tuple(o), [(-.01, r, BARK), (.012, r * .96, PALE * 1.2), (.013, r * .62, PALE * 1.2), (.014, r * .55, PALE * .7), (.015, r * .30, PALE * 1.2), (.016, .001, PALE * .8)], seg)

    def build(self):
        c = self.car; A = Parts(c); Y = .52
        for y in (1, -1):
            self.trunk(A, (-1.62, y * Y, .46), (1.22, y * Y, .46), .125); self.trunk(A, (.30, y * Y, .50), (.24, y * Y, 2.12), .125)
            self.trunk(A, (1.05, y * Y, .54), (.32, y * Y, 1.62), .080, LOG * .85); self.trunk(A, (-.62, y * Y, .54), (.20, y * Y, 1.40), .080, LOG * .85)
            A.M.lathe((.24, y * Y, 2.12), (0, 0, 1), [(-.10, .135, BRASS * .7), (-.08, .150, BRASS), (.05, .150, BRASS), (.075, .165, BRASS * 1.1), (.11, .165, BRASS), (.13, .13, BRASS * .8), (.135, .001, BRASS * .8)], 14)
            A.coil((.255, y * Y, 1.50), (.25, y * Y, 1.80), .135, 5, .030); A.coil((.94, y * Y, .46), (1.14, y * Y, .46), .13, 4, .030); A.coil((-.76, y * Y, .46), (-.52, y * Y, .46), .13, 5, .030); A.tusker((1.28, y * Y, .48), (1, 0, 0), 1.05)
            self.trunk(A, (WX, y * .52, .52), (WX, y * .52, WZ + .16), .090)
        for x, z in ((-1.52, .46), (-.44, .44), (.62, .44), (1.10, .62)): self.trunk(A, (x, -.70, z), (x, .70, z), .095, LOG * .8)
        self.trunk(A, (.24, -.78, 1.66), (.24, .78, 1.66), .120); A.coil((.24, -.24, 1.66), (.24, .24, 1.66), .130, 9, .030)      # the cross trunk, wound with rope where the arm strikes
        A.cloth([(.375, -.40, 1.60), (.375, .40, 1.60)], .62, .02, out=(.10, 0, 0))      # the strong cloth, before ...
        for y in (1, -1): A.cloth([(-.66, y * (Y + .14), .62), (.14, y * (Y + .14), .62)] if y > 0 else [(.14, y * (Y + .14), .62), (-.66, y * (Y + .14), .62)], .36, .012)      # ... and on the sides
        for k in range(5): self.trunk(A, (-1.30, -.32 + .16 * k, .60), (-.50, -.32 + .16 * k, .60), .062, PALE * .8, 8)
        A.done(); self.wheels = [wheel(c, (x, y * .80, .38), y, .38) for x in (-.92, .72) for y in (1, -1)]
        u = self.great = joint(c, (WX, 0, WZ)); G = Parts(u); self.trunk(G, (0, -.98, 0), (0, .66, 0), .075, OAK, 10); G.coil((0, -.22, 0), (0, .22, 0), .085, 8, .030)      # the great lever wheel, outside on the right
        y = -.86; G.W.rows([[V(((WR * .80 + a) * math.cos(q), y + b, (WR * .80 + a) * math.sin(q))) for a, b in ((-.05, -.05), (-.05, .05), (.05, .05), (.05, -.05))] for q in (PI2 * k / 36 for k in range(37))], [[OAK * .7, OAK, OAK * 1.3, OAK * 1.1]] * 37)
        for k in range(8): q = PI2 * k / 8; o = V((math.cos(q), 0, math.sin(q))); G.bar(V((0, y, 0)), V((0, y, 0)) + o * (WR + .14), .040, .040, D['team'] if k % 2 == 0 else PALE, (0, 1, 0))
        G.M.lathe((0, y - .09, 0), (0, 1, 0), [(0, .001, BRASS), (0, .08, BRASS), (.02, .13, BRASS), (.16, .13, BRASS), (.18, .001, BRASS)], 14); G.done()
        self.heap = joint(self.root)
        for k, (x, y, z) in enumerate(((.10, 1.42, .13), (.42, 1.46, .13), (.24, 1.70, .13), (.56, 1.74, .13), (.32, 1.55, .35))): boulder(self.heap, (x, y, z), .155, k)

    def spring(self, L, q):
        """Arm, bow, strings and bowl."""
        P_ = arm_at(q); n = len(P_); L.W.tube(P_, [.115 - .040 * k / n for k in range(n)], lambda u: HORN * (1.15 if int(u * 14) % 2 else .92), 10)
        for i in range(5):      # canes bound along the arm
            a = PI2 * i / 5; o = V((0, math.cos(a), math.sin(a))) * .095; L.W.tube([p + o * (1 - .3 * k / n) for k, p in enumerate(P_[:-1])], .034, lambda u, i=i: CANE * (1.0 if (u * 6 + i * .3) % 1 > .12 else .4), 6)
        for i in (1, 4, 10): L.coil(P_[i], P_[i + 1], .135 - .003 * i, 4, .026)
        L.B.lathe(P_[6], tuple(P_[8] - P_[6]), [(0, .13, D['gold']), (.03, .145, D['gold']), (.03, .143, D['team']), (.21, .138, D['team']), (.21, .140, D['gold']), (.24, .125, D['gold'])], 12)
        t = P_[-1]; d = (t - P_[-2]).normalized(); up = V((d.z, 0, -d.x)); up = up if q < .3 else (up if up.z > 0 else -up); bowl = t + d * .20
        L.W.lathe(bowl - up * .10, tuple(up), [(0, .001, OAK), (0, .12, OAK * .8), (.07, .24, OAK), (.17, .30, OAK * 1.2), (.19, .30, OAK * 1.4), (.19, .25, OAK * .8), (.10, .18, DARK), (.06, .001, DARK)], 18); L.S.lathe(bowl + up * .035, tuple(up), [(0, .285, IRON), (0, .312, IRON * 1.6), (.045, .318, IRON * 1.8), (.045, .29, IRON)], 18)
        tie = P_[8]; b0 = V((1.02, 0, 1.02))
        for y in (1, -1):      # the bow, lying flat: thick in the middle, its tips drawn back
            H = [b0]; m = 14
            for i in range(m): u = (i + .5) / m; a = R(4 + 16 * u + q * (10 + 40 * u)); H.append(H[-1] + V((-math.sin(a), y * math.cos(a), .004)) * (1.42 / m))
            for o in range(7): g = PI2 * o / 6; e = V((0, 0, 0)) if o == 6 else V((math.cos(g), 0, math.sin(g))); L.W.tube([p + e * (.080 - .045 * k / m) for k, p in enumerate(H[:len(H) - (o % 3)])], [.052 - .020 * k / m for k in range(len(H) - (o % 3))], lambda u, o=o: (CANE if o % 2 else HORN * 1.25) * (1.0 if (u * 5 + o * .37) % 1 > .12 else .45), 7)
            for i in (0, 3, 7, 11): L.coil(H[i], H[i].lerp(H[i + 1], .95), .130 - .0045 * i, 4, .024)
            L.M.tube(fine([H[-1], H[-1] + V((.04, y * .10, .05)), H[-1] + V((.14, y * .13, .09))], 4), [.050 - .004 * k for k in range(9)], BRASS, 8); L.rope([H[-1], tie], .030)
        return bowl, up, P_

    def pose(self, anim, i, n, d):
        if anim == 'wind': i = (0, 2, 3, 5, 6, 8, 9, 11)[i]      # eight of the twelve steps, to spare the memory
        self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); at_, wd, wk = anim == 'attack', anim == 'wind', anim == 'walk'; q = THROW[i] if at_ else WIND[i] if wd else 1.; L = self.fresh(); bowl, up, P_ = self.spring(L, q); g = self.G
        turn = -30 * i if wd else 0; self.great.rotation_euler = (0, R(turn), 0); self.show(self.heap, not wk)
        for w in self.wheels: w.rotation_euler = (0, R(270 * i / 8) if wk else 0, 0)
        self.rock(*(ROCK[i] if at_ else (0, 0))); gaze = at_ and i > 0 or wd and i == 0      # the crew looks after the stones, also in the first picture of the winding
        if not gaze: L.rope([P_[9], V((WX, 0, WZ + .10))], .030)
        spots = [(-.12, -.08), (.12, -.10), (.0, .12), (-.02, -.0), (.10, .06)]; side = V((0, 1, 0)); ahead = up.cross(side)
        if (at_ and i < 2) or not at_ and (not wd or i > 9): [boulder(L.par, bowl + up * (.06 + .10 * (k > 2)) + ahead * a + side * b, .115, k) for k, (a, b) in enumerate(spots)]
        elif at_ and i == 2 and os.environ.get('STONES'): [boulder(L.par, bowl + V((.55 + .24 * k + .9 * (i - 2), (-.22, .20, -.05, .26, -.16)[k], (.52, .30, .72, .60, .40)[k] + .25 * (i - 2))), .115, k) for k in range(5)]
        L.done(); put = lambda k, *q_, **w: self.put(k, *q_[:3], d, anim, i, *q_[3:], **w); X0, Z0, Yw = WX * g, WZ * g, -.86 * g; W_ = WR * g; star = lambda a, y=0: V((X0 + W_ * math.cos(R(a)), Yw + y, Z0 + W_ * math.sin(R(a))))
        if wk:
            put('ma_1', -2.62, .40, 0, push(i, 0), V((-2.26, .24, .74)), V((-2.26, .56, .74))); put('ma_2', -2.62, -.40, 0, push(i, 3), V((-2.26, -.56, .74)), V((-2.26, -.24, .74))); put('ma_3', -.30, 1.52, 0, push(i, 5, 20), V((.10, 1.28, .92)), V((.10, 1.56, .92)))
        elif gaze:      # they spring back from the wheel and look after the stones
            s = min(1, i / 2) if at_ else 1
            if s == 1:
                p, a, b_ = look(X0 - 1.10, Yw, 'brow' if at_ and i < 5 else 'joy'); put('ma_1', X0 - 1.10, Yw, 0, p, a, b_); p, a, b_ = look(X0 + .20, Yw - .72, 'point'); put('ma_2', X0 + .20, Yw - .72, 0, p, a, b_); p, a, b_ = look(-.90, 1.40, 'brow'); put('ma_3', -.90, 1.40, 0, p, a, b_); return bpy.context.view_layer.update()
            put('ma_1', X0 - 1.10 - .1 * s, Yw, 0, {**WORK, 'sp': 2 - 8 * s, 'head': -16, 'dz': .05}, V((X0 - .80, Yw - .24, 1.0 + .25 * s)), V((X0 - .80, Yw + .24, 1.0 + .25 * s)))
            put('ma_2', X0 + .20, Yw - .72, 20, {**WORK, 'sp': 0, 'head': -16, 'dz': .06}, V((X0 + .66, Yw - .80, 1.36 + .10 * s))); put('ma_3', -.90, 1.40, 0, {**WORK, 'sp': 4, 'head': -18, 'dz': .04}, V((-.55, 1.22, 1.40)), V((-.72, 1.62, .80)))
        else:      # one pulls the high spokes down behind, one stands before the wheel and pushes the low ones up, the third keeps the arm's rope and lays the stones
            t = (-turn) % 45; u = (i % 3) / 2 if wd else .4; put('ma_1', X0 - W_ - .34, Yw, 0, {**WORK, 'sp': 10 + 20 * u, 'dz': .04 + .10 * u, 'head': -10}, star(170 + t, -.10), star(215 + t, .12))
            put('ma_2', X0 + W_ * .20, Yw - .52, 90, {**WORK, 'sp': 12 + 12 * u, 'dz': .05 + .06 * (1 - u), 'head': -8}, star(-12 + (22.5 - t) * .6, -.06), star(248 - (22.5 - t) * .4, -.06))
            s = max(0, (i - 8) / 3) if wd else 1.; b = bowl * g; put('ma_3', b.x + .10, 1.30 - .14 * s, -90, {**WORK, 'sp': 8 + 16 * s, 'head': -10, 'dz': .02}, V((b.x - .14, .84 - .22 * s, max(.8, min(1.42, b.z + .10)))), V((b.x + .18, .84 - .22 * s, max(.8, min(1.42, b.z + .10)))))
        bpy.context.view_layer.update()
