"""The stone thrower: a towering frame of teak, a bound arm with a carved tip, a box of planks and iron full of stones, a wall of planks before it, five men. Ahead is +X."""
from siege import *
SETS = [('idle', 1), ('walk', 8), ('attack', 10), ('wind', 8)]; TIMES = {'attack': .8, 'wind': 5.2}
PIV, LONG, SHORT = 2.16, 2.16, .90; REST = 219
SHOT = [219, 207, 172, 128, 92, 64, 56, 66, 74, 70]; SWAY = [0, 6, 16, 14, -4, -18, -10, 8, 5, -2]      # the arm, and how the box swings
FLEX = [.07, .27, .36, .20, -.07, -.23, -.10, .10, -.05, .0]      # the arm bends: its tip hangs back while the box falls, and whips over after the stone has gone
ROCK = ((-.5, 0), (-1.3, -.03), (-.4, -.01), (1.8, .03), (2.8, .07), (.6, .06), (-2.4, .02), (-.9, -.02), (1.3, -.01), (.4, 0))      # the frame pitches with it
WIND = [70, 82, 95, 108, 121, 134, 147, 160, 173, 187, 203, 219]
WX, WZ, WR = -1.18, .74, .46      # the winch: its axle and the reach of its spokes


class Unit(Machine):
    G = 1.36
    MEN = dict(st_w1='bare', st_w2='tunic', st_load='bare', st_rope='bare', st_head='officer')

    def build(self):
        c = self.car; A = Parts(c); Y = .50
        for y in (1, -1):
            a, b = (-1.42, y * Y, .44), (1.42, y * Y, .44); A.bar(a, b, .085, .105)
            for t in (.10, .36, .64, .93): A.band(a, b, t, .085, .105)
            A.tusker((1.50, y * Y, .46), (1, 0, 0), 1.0); A.cap((-1.44, y * Y, .44), (-1, 0, 0), .10)
            for x, n in ((-.86, 1), (.86, 1)):      # the great legs lean to the axle
                a, b = (x, y * (Y + .02), .54), (x * .12, y * .44, PIV - .02); A.bar(a, b, .072, .085, OAK, (x, 0, .3)); A.band(a, b, .07, .072, .085, up=(x, 0, .3)); A.band(a, b, .55, .072, .085, up=(x, 0, .3))
            A.bar((0, y * (Y - .01), .54), (0, y * .44, PIV - .05), .066, .078, TEAK, (1, 0, 0)); a, b = (-.60, y * (Y + .07), 1.12), (.60, y * (Y + .07), 1.12); A.bar(a, b, .045, .066, TEAK * .9)
            for x in (-.46, .46): A.coil((x, y * (Y + .07) - .0, 1.03), (x, y * (Y + .07), 1.21), .085, 4)
            A.S.rows([[V((math.cos(q) * r, y * (.44 + e), PIV + math.sin(q) * r)) for q in (PI2 * k / 14 for k in range(14))] for r, e in ((.02, .13), (.17, .13), (.19, .10), (.19, -.09), (.02, -.09))], [[IRON * k] * 14 for k in (1.7, 1.7, 1.3, .8, .7)])      # the iron shoe in which the axle turns
            A.M.lathe((0, y * .55, PIV), (0, y, 0), [(0, .115, BRASS * .7), (.03, .115, BRASS), (.06, .070, BRASS), (.12, .060, BRASS), (.15, .001, BRASS)], 14)
            A.cloth([(-.46, y * (Y + .125), 1.20), (.46, y * (Y + .125), 1.20)], .66, .022)      # the strong cloth, on both sides
        for x, z in ((-1.26, .44), (-.30, .40), (1.20, .44)): A.bar((x, -.62, z), (x, .62, z), .070, .070, DARK * 1.3)
        for k in range(4): A.bar((-1.18, -.24 + .16 * k, .545), (-.18, -.24 + .16 * k, .545), .074, .024, (PALE, OAK, PALE * .9, OAK * 1.1)[k])      # the trough for the sling
        A.W.tube([(0, -.50, PIV), (0, .50, PIV)], .072, IRON * 1.5, 12)
        # the wall of planks that shelters the men
        for k in range(7): y = -.78 + .26 * k; h = 1.30 + (.10, .03, .07, .0, .08, .02, .09)[k]; A.bar((1.16, y, .30), (1.13 - .06, y, h), .124, .040, (OAK, PALE * .85, TEAK * 1.15)[k % 3], (1, 0, 0), .20)
        for z in (.52, 1.10): A.bar((1.225 - .05 * (z > 1), -.93, z), (1.225 - .05 * (z > 1), .93, z), .030, .055, IRON, (0, 0, 1), .2, A.S); [A.S.ball((1.268 - .05 * (z > 1), -.78 + .26 * k, z), .030, IRON * 2.3, 7) for k in range(7)]
        for y in (-.52, .52): A.bar((1.08, y, 1.12), (.62, y * .98, .52), .040, .050, TEAK)
        A.cloth([(1.20, -.50, 1.03), (1.20, .50, 1.03)], .46, .012, out=(.045, 0, 0))
        A.M.lathe((1.255, 0, .80), (1, 0, 0), [(0, .17, BRASS * .7), (.02, .17, BRASS), (.035, .13, BRASS * .8), (.04, .10, BRASS), (.09, .055, BRASS), (.11, .001, BRASS)], 16)
        for y in (1, -1): A.bar((WX, y * .50, .50), (WX, y * .50, WZ + .10), .070, .085, OAK, (1, 0, 0))
        A.done(); self.wheels = [wheel(c, (x, y * .72, .36), y) for x in (-.80, .80) for y in (1, -1)]
        u = self.winch = joint(c, (WX, 0, WZ)); G = Parts(u); G.W.tube([(0, -.66, 0), (0, .66, 0)], .062, OAK, 10); G.coil((0, -.20, 0), (0, .20, 0), .068, 7, .030)
        for y in (.68, -.68):      # its two star wheels
            for k in range(8): q = PI2 * k / 8; o = V((math.cos(q), 0, math.sin(q))); G.bar(V((0, y, 0)), V((0, y, 0)) + o * (WR + .07), .030, .030, PALE, (0, 1, 0))
            G.W.tube([(WR * .66 * math.cos(q), y, WR * .66 * math.sin(q)) for q in (PI2 * k / 24 for k in range(24))], .036, OAK, 6, closed=True); G.M.lathe((0, y - .05, 0), (0, 1, 0), [(0, .001, BRASS), (0, .10, BRASS), (.10, .10, BRASS), (.10, .001, BRASS)], 12)
        G.done()
        # the arm: squared, bound with iron and rope, thick at the box, a carved head of a sea beast at its tip
        a = self.arm = joint(c, (0, 0, PIV)); G = Parts(a); G.bar((-SHORT - .10, 0, 0), (.62, 0, 0), .098, .130, TEAK); G.bar((.50, 0, 0), (LONG * .74, 0, 0), .078, .098, OAK); G.bar((LONG * .66, 0, 0), (LONG, 0, 0), .058, .070, OAK * 1.15)
        for x, w, h in ((-.86, .098, .130), (-.42, .098, .130), (.26, .098, .130), (LONG * .70, .078, .098)): G.band((x, 0, 0), (x + .01, 0, 0), 0, w, h, .055)
        for x, r in ((.56, .150), (1.02, .118)): G.coil((x - .09, 0, 0), (x + .09, 0, 0), r, 5, .026)
        G.B.lathe((1.20, 0, 0), (1, 0, 0), [(0, .115, D['gold']), (.03, .124, D['gold']), (.03, .122, D['team']), (.20, .118, D['team']), (.20, .120, D['gold']), (.23, .110, D['gold'])], 12)
        G.M.lathe((LONG - .04, 0, 0), (1, 0, 0), [(0, .085, BRASS * .7), (.02, .095, BRASS), (.10, .090, BRASS), (.14, .070, BRASS)], 10); G.M.tube(fine([(LONG + .08, 0, 0), (LONG + .20, 0, .0), (LONG + .27, 0, .07), (LONG + .24, 0, .16), (LONG + .16, 0, .16)], 4), [.070 - .0030 * k for k in range(17)], BRASS, 8)
        for y in (1, -1): G.M.ball((LONG + .08, y * .06, .055), .030, BRASS * 1.2, 7)
        G.done()
        self.wood = [(o, np.array([v.co[:] for v in o.data.vertices])) for o in a.children_recursive if o.type == 'MESH']
        # the box
        h = self.box = joint(c); G = Parts(h); X, Yb, z0, z1 = .36, .31, -.98, -.36
        for k in range(3):
            z = z0 + .105 + .205 * k; col = (TEAK, OAK, TEAK * 1.2)[k]
            for y in (1, -1): G.bar((-X, y * Yb, z), (X, y * Yb, z), .035, .098, col)
            for x in (1, -1): G.bar((x * X, -Yb, z), (x * X, Yb, z), .035, .098, col * 1.05)
        G.bar((-X, 0, z0 + .02), (X, 0, z0 + .02), Yb, .035, DARK)
        for x in (1, -1):
            for y in (1, -1): G.bar((x * X, y * Yb, z0 - .02), (x * X, y * Yb, z1 + .04), .055, .055, IRON, (1, 0, 0), .2, G.S); G.S.ball((x * X, y * Yb, z1 + .06), .05, IRON * 2, 7)
        for y in (1, -1):
            G.bar((0, y * Yb, z1 - .02), (0, y * .15, .06), .040, .062, IRON * 1.1, (1, 0, 0), .2, G.S)
            G.M.lathe((0, y * (Yb + .035), -.68), (0, y, 0), [(0, .19, BRASS * .6), (.02, .19, BRASS), (.035, .145, BRASS * .75), (.04, .11, BRASS), (.09, .06, BRASS), (.12, .001, BRASS)], 16)
        for x in (1, -1): G.M.lathe((x * (X + .035), 0, -.68), (x, 0, 0), [(0, .17, BRASS * .6), (.02, .17, BRASS), (.035, .13, BRASS * .75), (.04, .10, BRASS), (.09, .055, BRASS), (.11, .001, BRASS)], 16)
        G.done()
        for k in range(9): boulder(h, (-.20 + .20 * (k % 3), -.17 + .17 * (k // 3), -.36 + .03 * (k % 2)), .125, k)
        self.shot_ = boulder(c, (0, 0, 0), .150, 1); self.next_ = boulder(self.root, (0, 0, 0), .185, 1)
        self.pile = joint(self.root)
        for x, y, z in ((.12, -1.86, .16), (.50, -1.82, .16), (.32, -2.14, .16), (.31, -1.93, .43)): boulder(self.pile, (x, y, z), .185, int(x * 50))

    def pose(self, anim, i, n, d):
        if anim == 'wind': i = (0, 2, 3, 5, 6, 8, 9, 11)[i]      # eight of the twelve steps, to spare the memory
        self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); at_, wd, wk = anim == 'attack', anim == 'wind', anim == 'walk'
        a = SHOT[i] if at_ else WIND[i] if wd else REST; sw = SWAY[i] if at_ else 0; r = V((math.cos(R(a)), 0, math.sin(R(a)))); flex = FLEX[i] if at_ else 0; nrm = V((-math.sin(R(a)), 0, math.cos(R(a))))
        for o, co in self.wood: c_ = co.copy(); c_[:, 2] += flex * (co[:, 0].clip(0) / LONG) ** 2; o.data.vertices.foreach_set('co', c_.astype(np.float32).ravel()); o.data.update()
        self.arm.rotation_euler = (0, -R(a), 0); pv = V((0, 0, PIV)); self.box.location = pv - r * SHORT; self.box.rotation_euler = (0, R(sw), 0)
        g = self.G; turn = -30 * i if wd else 0; self.winch.rotation_euler = (0, R(turn), 0)
        for w in self.wheels: w.rotation_euler = (0, R(270 * i / 8) if wk else 0, 0)
        self.rock(*(ROCK[i] if at_ else (0, 0))); gaze = at_ and i > 3 or wd and i == 0      # the crew looks after the stone, also in the first picture of the winding
        tip = pv + r * (LONG + .05) + nrm * flex; L = self.fresh(); load = not at_ and not wd or at_ and i < 2 or wd and i == 11; self.show(self.pile, not wk)
        # sling and stone
        if load: pouch = V((-.52, 0, .72))
        elif at_ and i == 2: pouch = tip + V((-.62, 0, -.34))
        elif at_ and i == 3: pouch = tip + V((-.52, 0, .52))
        else: pouch = None
        if pouch:
            for y in (-1, 1): L.rope([tip, tip.lerp(pouch, .5) + V((0, y * .07, -.10 if load else 0)), pouch + V((0, y * .15, .02))], .020)
            u = (tip - pouch).normalized() if not load else V((0, 0, 1)); L.B.lathe(pouch - u * .13, tuple(u), [(0, .001, hue('#a5834f')), (.01, .10, hue('#a5834f')), (.07, .165, hue('#c09a5e')), (.12, .175, hue('#8d6c3e')), (.12, .155, hue('#5c4526'))], 14); self.shot_.location = pouch + u * .04
        else:
            s = 1 if at_ and i == 4 else 0; low = tip + V((.66, 0, .22)) if s else tip + V(({5: .55, 6: .30, 7: -.10}.get(i, 0) if at_ else .0, 0, -.62)); low.z = max(low.z, .2)
            for e in (-1, 1): L.rope([tip, tip.lerp(low, .5) + V((.05 * e, .08 * e, .04)), low + V((-.03 * e, .06 * e, .10 * (e > 0)))], .020)
            L.B.lathe(low + V((0, 0, .04)), (0, 0, -1), [(0, .05, hue('#a5834f')), (.08, .10, hue('#c09a5e')), (.20, .03, hue('#8d6c3e'))], 8); self.shot_.location = V((0, 0, -9))      # from here on the game itself draws the flying stone
        if (not at_ or i == 0) and not gaze: q = pv + r * LONG * .60 + nrm * flex * .36; L.rope([q, V((WX, 0, WZ + .09))], .026)      # the hauling rope
        self.shot_.hide_render = self.shot_.location.z < -5; hook = V((-1.30, .30, .62)) * g; X0 = WX * g; Y0 = .68 * g      # from here on all is measured on the ground, not in the machine's own measure
        # ---- the men
        put = lambda k, *q, **w: self.put(k, *q[:3], d, anim, i, *q[3:], **w); star = lambda y, q: V((X0, y, WZ * g)) + V((math.cos(R(q)), 0, math.sin(R(q)))) * WR * g
        def turner(k, y, late):      # he takes hold of an upper spoke behind and pulls it down before him, hand over hand
            t = (turn - late) % 45; hi, lo = 188 - t, 233 - t; u = ((i * 2 + late // 15) % 3) / 2 if wd else .5; put(k, X0 - .98, y, 0, {**WORK, 'sp': 12 + 20 * u, 'dz': .05 + .09 * u, 'head': -10 + 6 * u, 'gL': (.20, .10, 0), 'gR': (-.24, -.10, 0)}, star(y, hi + 0), star(y, lo) + V((0, .03, 0)))
        bend = lambda s: {**WORK, 'sp': 26 + 26 * s, 'dz': .06 + .10 * s, 'head': -4, 'tL': 14, 'tR': 14, 'gL': (.10, .13, 0), 'gR': (-.02, -.13, 0), 'fR': 0}
        if wk:
            for k, (x, y, late) in dict(st_w1=(-2.34, .46, 0), st_w2=(-2.34, -.46, 3), st_load=(-.20, -1.40, 5), st_rope=(-.20, 1.40, 2)).items():
                if x < -1: put(k, x, y, 0, push(i, late), V((-1.98, y - .13, .86)), V((-1.98, y + .13, .86)))
                else: e = 1 if y > 0 else -1; put(k, x, y, 0, push(i, late, 20), V((.20, y - .06 * e - (.10 if e < 0 else .22), .98)), V((.20, y - .06 * e + (.22 if e < 0 else .10), .98)))
            put('st_head', 2.02, -1.50, 0, {**pe.walk(8)[i], **ELB, 'sp': 4, 'hy': 18}, V((2.50, -1.68, 1.36)))
            self.next_.location = (.42, 0, .72); self.next_.hide_render = True; return bpy.context.view_layer.update()
        rest_ = not wd and not at_
        for k, y, late in (('st_w1', Y0, 0), ('st_w2', -Y0, 15)):
            if gaze: p, a_, b_ = look(X0 - 1.12, y * 1.15, 'brow' if y > 0 else 'joy' if wd or i > 6 else 'brow'); put(k, X0 - 1.12, y * 1.15, 0, p, a_, b_)
            elif at_ and i > 0: put(k, X0 - 1.12, y * 1.15, -10 if y > 0 else 10, {**EASE, 'sp': -4 if i > 3 else 6, 'head': -12, 'dz': .02}, V((X0 - .94, y * 1.15 - .22, .62)), V((X0 - .94, y * 1.15 + .22, .62)))
            else: turner(k, y, late)
        # the loader: brings the next stone, and lays it into the sling at the end of the winding
        if gaze: p, a_, b_ = look(-.40, -1.72, 'point'); put('st_load', -.40, -1.72, 0, p, a_, b_); self.next_.location = (-.40, -1.36, .19)
        elif at_: put('st_load', -.40, -1.62, 90, bend(.75), V((-.20, -1.42, .36)), V((-.60, -1.42, .36))); self.next_.location = (-.40, -1.36, .28)
        else:
            s = max(0, (i - 7) / 4) if wd else 0; p = V((-.70, -1.24, .96)).lerp(V((-.70, -.64, 1.10)), s); y0 = -1.62 + .50 * s; put('st_load', -.70, y0, 90, {**bend(.05 + .55 * s), 'sp': (4 if not s else 6 + 34 * s)}, p + V((.19, -.06, -.05)), p + V((-.19, -.06, -.05))); self.next_.location = p
            if rest_: self.next_.location = p
        self.next_.hide_render = wd and i == 11
        # the man at the release rope: he throws himself back
        b = (.25, .7, 1, 1, .95, .85, .7, .55, .4, .3)[i] if at_ else .3 if gaze else 0; x0 = -.86 + .34 * b; hold = V((x0 - .42 + .06 * b, 1.46, .98 - .10 * b)); put('st_rope', x0, 1.50, 180, {**WORK, 'sp': 8 - 34 * b, 'pitch': -10 * b, 'dz': .05 + .12 * b, 'gL': (.22 + .10 * b, .09, 0), 'gR': (-.10, -.10, 0), 'fR': 0, 'fL': -14 * b, 'head': 6}, hold + V((.10, 0, .02)), hold + V((-.10, 0, .0)))
        L.rope([q / g for q in (hook, hold.lerp(hook, .5) + V((0, 0, -.12 * (1 - b))), hold + V((-.12, 0, 0)), hold + V((.12, 0, .02)), hold + V((.20, -.06, -.40)), V((x0 + .12, 1.66, .04)))], .018)
        if gaze: p, a_, b_ = look(1.44, -1.76, 'point'); put('st_head', 1.44, -1.76, 0, p, a_, V((1.48, -1.48, .82)))
        else: put('st_head', 1.44, -1.76, 8, {**EASE, 'sp': 2, 'hy': 6 if not wd else 60}, V((1.96, -1.84, 1.42 if not at_ or i < 2 else 1.18)), V((1.48, -1.48, .82)))
        L.done(); bpy.context.view_layer.update()
