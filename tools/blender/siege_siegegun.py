"""The great bronze gun of a siege: a long barrel in bands of ornament, its muzzle a lion's open mouth, on a low carriage with four solid iron-bound wheels; six men, no oxen. Ahead is +X.
That great guns in India had such a muzzle is known from the Malik-e-Maidan of Bijapur (1549, https://en.wikipedia.org/wiki/Malik-e-Maidan). This gun is a design of our own."""
from siege import *
SETS = [('idle', 1), ('walk', 8), ('attack', 12), ('wind', 12)]; TIMES = {'attack': 1.92, 'wind': 6.0}
BZ, GOLD, OLD = hue('#b9782f'), hue('#eab550'), hue('#6d431d')
MUZ, AXIS = 1.62, .98      # the mouth of the gun, and how high its axis lies
BACK = [0, 0, -.10, -.26, -.36, -.40, -.40, -.34, -.25, -.15, -.06, 0]      # the gun rolls back, and is pushed forward again


def cloud(par, f):
    """The smoke in picture f after the shot: many puffs melted into one billowing body. It leaves the mouth as a jet, swells, rises and thins out."""
    import bmesh; rn = np.random.RandomState(20 + f); bm = bmesh.new(); L, W, up, n = ((1.9, .30, .10, 60), (2.1, .42, .34, 70), (2.0, .50, .66, 56), (1.7, .46, 1.0, 34))[f]
    for k in range(n):
        u = ((k + rn.uniform(0, 1)) / n) ** .8; w = W * (.35 + .9 * math.sin(min(1, u * 1.15) * math.pi * .62)); a, q = rn.uniform(0, PI2), rn.uniform(0, 1) ** .5; r = (.10 + .15 * math.sin(u * math.pi * .8)) * rn.uniform(.75, 1.2) * (1, 1, .9, .66)[f]
        p = V((.05 + (.10, .20, .45, .80)[f] + L * u, w * q * math.cos(a), w * .8 * q * math.sin(a) + up * (.35 + .75 * u))); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new('cloud'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('cloud', me); bpy.context.collection.objects.link(o); o.parent = par; o.data.materials.append(mat(('#d6cebd', '#cbc4b5', '#bfb9ac', '#b4afa4')[f], 1, noise=.10, scale=5)); o.visible_shadow = False
    m = o.modifiers.new('one', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .045; m.use_smooth_shade = True; m = o.modifiers.new('soft', 'SMOOTH'); m.factor, m.iterations = .5, 3
    bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; return o


class Unit(Machine):
    G = 1.22; MEN = dict(sg_fire='officer', sg_ram='bare', sg_ball='tunic', sg_l1='bare', sg_l2='bare', sg_head='tunic')

    def build(self):
        c = self.car; A = Parts(c); Y = .40
        for y in (1, -1):      # two mighty cheeks, stepped down behind
            for a, b, h in (((-1.50, y * Y, .46), (1.02, y * Y, .46), .125), ((-.92, y * Y, .70), (.86, y * Y, .70), .115), ((-.34, y * Y, .90), (.62, y * Y, .90), .085)): A.bar(a, b, .095, h, TEAK if h > .1 else OAK, ch=.18)
            for x, z, h in ((-1.34, .46, .125), (-.76, .58, .245), (-.20, .66, .32), (.50, .66, .32), (.90, .46, .125)): A.band((x, y * Y, z), (x + .01, y * Y, z), 0, .095, h, .050)
            A.cloth([(-.12, y * (Y + .115), .96), (.42, y * (Y + .115), .96)] if y > 0 else [(.42, y * (Y + .115), .96), (-.12, y * (Y + .115), .96)], .50, .012); A.tusker((1.08, y * Y, .48), (1, 0, 0), 1.0); A.cap((-1.52, y * Y, .46), (-1, 0, 0), .13)
            A.M.lathe((.15, y * .30, AXIS), (0, y, 0), [(0, .10, BZ), (.22, .10, GOLD), (.24, .075, GOLD), (.25, .001, GOLD)], 14)
        for x in (-1.30, -.70, .74): A.bar((x, -.46, .44), (x, .46, .44), .075, .085, DARK * 1.4)
        for y in (1, -1): A.S.tube([(-1.62 + .10 * math.cos(q), y * .22 + .10 * math.sin(q), .42) for q in (PI2 * k / 14 for k in range(14))], .028, IRON * 1.4, 6, closed=True)
        A.done(); self.wheels = [wheel(c, (x, y * .62, .34), y, .34, t=.075, solid=True) for x in (-.96, .62) for y in (1, -1)]
        # the barrel
        g = self.gun = joint(c, (0, 0, AXIS)); G = Parts(g); M = G.M
        prof = [(-1.52, .001, GOLD), (-1.51, .06, GOLD), (-1.46, .088, GOLD), (-1.40, .070, GOLD), (-1.37, .050, OLD), (-1.33, .11, BZ), (-1.28, .22, BZ), (-1.24, .285, GOLD), (-1.17, .300, GOLD), (-1.10, .285, GOLD), (-1.09, .262, OLD)]
        for x0, x1, r0, r1 in ((-1.07, -.56, .262, .252), (-.42, .02, .246, .236), (.16, .62, .230, .216), (.76, 1.14, .210, .200)): prof += [(x0, r0, BZ), (x1, r1, BZ), (x1 + .005, r1 - .012, OLD), (x1 + .010, r1 + .036, GOLD), (x1 + .050, r1 + .044, GOLD), (x1 + .070, r1 + .020, OLD), (x1 + .090, r1 + .044, GOLD), (x1 + .128, r1 + .036, GOLD), (x1 + .132, r1 - .012, OLD)]
        M.lathe((0, 0, 0), (1, 0, 0), prof + [(1.28, .20, BZ), (1.32, .24, BZ)], 28)
        for x, r, n in ((-.82, .262, 12), (-.20, .246, 12), (.40, .228, 10), (.95, .208, 10)):      # garlands: a flower in each field, leaves between
            for k in range(n):
                q = PI2 * k / n; o = V((0, math.cos(q), math.sin(q))); M.lathe(V((x, 0, 0)) + o * r, tuple(o), [(-.01, .050, GOLD), (.012, .044, GOLD), (.018, .022, OLD), (.034, .018, GOLD), (.040, .001, GOLD)], 6); q += PI2 / n / 2; o = V((0, math.cos(q), math.sin(q)))
                for e in (1, -1): M.tube([V((x - .13 * e, 0, 0)) + o * (r + .004), V((x - .02 * e, 0, 0)) + o * (r + .012)], [.030, .006], GOLD, 5)
        for x in (-.52, .10):      # two lifting rings
            for y in (1, -1): M.tube(fine([(x - .10, y * .10, .22), (x - .09, y * .12, .34), (x + .05, y * .12, .37), (x + .16, y * .10, .22)], 4), .030, GOLD, 7)
        # the lion: mane, brow, nose, two jaws with teeth. The shot comes out of his throat
        X = 1.30; ang = [PI2 * k / 40 for k in range(41)]; gap = lambda q: max(0, abs(math.cos(q)) - .55) / .45      # 1 at the corners of the mouth
        jaw = lambda q: .34 * (max(0, math.sin(q)) ** .5 * 1.05 + max(0, -math.sin(q)) ** .5 * .80) * (1 - gap(q) ** 2 * .9)
        rows = []; cols = []
        for t, r, k, col in ((0, .235, 0, BZ), (.10, .285, 0, BZ), (.10, .285, .35, BZ), (.10, .295, .75, BZ * 1.1), (.10, .285, 1., GOLD), (.09, .235, 1., GOLD), (.06, .200, .70, hue('#8a2a1a')), (.02, .170, .2, hue('#6a1c12')), (-.12, .15, 0, DARK * .10), (-.12, .001, 0, DARK * .04)): rows.append([V((X + t + jaw(q) * k, r * math.cos(q) * (1.06 if k else 1), r * math.sin(q) * 1.10)) for q in ang]); cols.append([col] * 41)
        M.rows(rows, cols)
        for k in range(14):      # the mane, two rings of thick rounded locks, close to the head
            for ring, (x, r, L) in enumerate(((X + .02, .235, .15), (X - .12, .225, .17))): q = PI2 * (k + ring * .5) / 14; o = V((0, math.cos(q), math.sin(q))); s = o.cross(V((1, 0, 0))); p = V((x, 0, 0)) + o * r; M.tube(fine([p, p + o * L * .6 - V((.02, 0, 0)), p + o * L * .9 + s * .03 - V((.09, 0, 0)), p + o * L * .8 + s * .05 - V((.17, 0, 0))], 3), [.070 - .0040 * m for m in range(10)], GOLD if (k + ring) % 2 else BZ * .9, 6)
        for y in (1, -1):
            M.ball((X + .20, y * .135, .300), .075, GOLD, 10); G.B.ball((X + .245, y * .150, .315), .048, hue('#f6efe0') * 1.2, 9); G.B.ball((X + .285, y * .155, .318), .026, DARK * .05, 7); M.tube(fine([(X + .10, y * .24, .36), (X + .20, y * .16, .40), (X + .27, y * .06, .36)], 4), .034, GOLD, 7)      # eyes under heavy brows
            M.lathe((X + .02, y * .22, .33), (-.2, y * .7, .75), [(-.02, .075, BZ), (.03, .085, GOLD), (.10, .055, GOLD), (.13, .001, GOLD)], 9); M.ball((X + .39, y * .055, .300), .070, BZ * 1.2, 9); G.B.ball((X + .452, y * .045, .305), .020, DARK * .05, 6)
            for q, L, r in ((62, .15, .034), (40, .08, .022), (-58, .13, .032), (-36, .07, .022)): a = R(q); s = 1 if q > 0 else -1; p = V((X + .10 + jaw(a) * .96, y * .265 * math.cos(a), .265 * math.sin(a) * 1.10)); G.B.tube([p, p - V((0, 0, s * L))], [r, .004], hue('#f4ead0') * 1.15, 7)
        for y in (-.07, .0, .07): G.B.tube([(X + .425, y, .275), (X + .425, y, .205)], [.022, .008], hue('#f4ead0') * 1.15, 6); G.B.tube([(X + .345, y, -.265), (X + .345, y, -.205)], [.022, .008], hue('#f4ead0') * 1.15, 6)
        G.S.lathe((-1.02, 0, .262), (0, 0, 1), [(0, .050, GOLD), (.025, .050, GOLD), (.025, .022, DARK * .1), (.026, .001, DARK * .1)], 10); G.done()
        self.fire = joint(g, (X + .30, 0, 0)); gu.flash(self.fire, (0, 0, 0), 1.75, .62, 5); rf = np.random.RandomState(8); [setattr(ball(1, gu.glow(h, w), self.fire, (u * 1.75, q * math.cos(a), q * math.sin(a)), (.26 - .08 * u, .11 - .04 * u, .11 - .04 * u), seg=10), 'rotation_euler', V((1, q * .5 * math.cos(a), q * .5 * math.sin(a))).to_track_quat('X', 'Z').to_euler()) for u, a, q, h, w in ((rf.uniform(.25, 1.1), k * 2.4, rf.uniform(.20, .36), ('#ff7a14', '#e8480c', '#ff9a24')[k % 3], .85) for k in range(26))]; self.jet = gu.flash(g, (-1.02, 0, .29), .40, .14, 2); self.jet.rotation_euler = (0, R(-90), 0)
        self.smoke = [joint(g, (X + .3, 0, 0)) for _ in range(4)]; rn = np.random.RandomState(2)
        for f, j in enumerate(self.smoke): cloud(j, f)
        for g_ in (self.fire, self.jet): [setattr(o, 'visible_shadow', False) for o in g_.children_recursive]
        self.heap = joint(self.root); K = Parts(self.heap)
        for k, (x, y, z) in enumerate(((0, 0, .15), (.32, .02, .15), (.16, .28, .15), (.16, .11, .40))): boulder(self.heap, (x, y, z), .165, k)
        for x, y in ((-1.9, .1), (-1.62, .36)): K.W.lathe((x, y, 0), (0, 0, 1), [(0, .001, TEAK), (0, .17, TEAK), (.10, .20, OAK), (.24, .21, OAK), (.38, .19, TEAK), (.46, .17, PALE), (.46, .001, PALE)], 14); [K.S.lathe((x, y, z), (0, 0, 1), [(0, .20, IRON), (.01, .215, IRON * 1.6), (.05, .215, IRON * 1.6), (.06, .20, IRON)], 14) for z in (.06, .33)]
        K.done(); self.ball_ = boulder(self.root, (0, 0, 0), .165, 1); self.rod = joint(self.root); K = Parts(self.rod); K.W.tube([(0, 0, 0), (1.95, 0, 0)], .028, PALE, 8); K.W.lathe((0, 0, 0), (1, 0, 0), [(-.02, .001, OAK), (-.02, .10, OAK), (.14, .10, OAK), (.16, .03, OAK)], 12); K.B.tube([(.62, 0, 0), (.72, 0, 0)], .036, D['team'], 8); K.done()

    def pose(self, anim, i, n, d):
        self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); at_, wd, wk = anim == 'attack', anim == 'wind', anim == 'walk'; g = self.G; bx = BACK[i] if at_ else 0; L = self.fresh(); hide = lambda o, h: setattr(o, 'hide_render', h)
        self.car.location = (bx * g, 0, 0); self.car.rotation_euler = (0, R(-1.6 if at_ and i == 2 else 0), 0); self.gun.rotation_euler = (0, R(-4), 0)
        for w in self.wheels: w.rotation_euler = (0, R(180 * i / 8 if wk else bx / .34 * 57.3), 0)
        self.show(self.fire, at_ and i in (2, 3)); self.fire.scale = (1,) * 3 if i == 2 else (.72, .8, .8); self.show(self.jet, at_ and i in (1, 2))
        for f, j in enumerate(self.smoke): self.show(j, at_ and i == 3 + f)
        self.show(self.heap, not wk); self.heap.location = (.30, -1.70, 0); hide(self.ball_, not wd); self.show(self.rod, not wk); put = lambda k, *q, **w: self.put(k, *q[:3], d, anim, i, *q[3:], **w); m = lambda x, y, z: V(((x + bx) * g, y * g, z * g))
        ears = lambda x, y, turn: ((lambda c, s: (V((x + .17 * c + .12 * s, y + .17 * s - .12 * c, 1.03)), V((x + .17 * c - .12 * s, y + .17 * s + .12 * c, 1.03))))(math.cos(R(turn)), math.sin(R(turn))))
        cower = {**WORK, 'sp': 22, 'head': 16, 'dz': .14, 'vR': (.2, -1, .1), 'vL': (.2, 1, .1)}
        if wk:      # two haul in front on long ropes, two at the sides, two behind with levers; nobody else draws it
            for k, x, y, late in (('sg_ram', 3.20, .42, 0), ('sg_ball', 3.20, -.42, 3), ('sg_l1', 2.45, .92, 5), ('sg_l2', 2.45, -.92, 1)):
                e = 1 if y > 0 else -1; h = V((x - .06, y - .20 * e, 1.02)); put(k, x, y, 0, push(i, late, 30), h + V((.18, -.02, .05)), h + V((-.12, .02, -.04))); L.rope([q / g for q in (m(1.10, .40 * e, .52), m(1.10, .40 * e, .52).lerp(h, .5) - V((0, 0, .05)), h, h + V((.34, 0, .10)), h + V((.42, -.10 * e, -.25)))], .024)
            for k, y, late in (('sg_fire', .52, 2), ('sg_head', -.52, 6)): put(k, -2.62, y, 0, push(i, late, 26), V((-2.20, y - .10, .82)), V((-2.36, y + .08, .92))); L.bar(V((-1.42 * g, y * .9, .34)) / g, V((-2.55, y, 1.02)) / g, .032, .032, PALE)
            L.done(); return bpy.context.view_layer.update()
        fx, fy = -1.02 * g, 1.18      # the gunner stands well to the side, with a long linstock
        if at_ and i > 5: put('sg_fire', fx - .2, fy + .1, -60, {**EASE, 'sp': 4, 'ax': (.25, -.1, 1)}, V((fx + .10, fy - .10, .96)), item='linstock')
        else: put('sg_fire', fx - .10, fy, -90, {**WORK, 'sp': 12 if at_ and i < 3 else 2, 'head': 0, 'dz': .05, 'ax': (.95, 0, .26 if not at_ or i > 2 else .02)}, V((fx - .02, fy - .42, 1.22 if at_ and i < 3 else 1.06)), item='linstock')
        push_ = at_ and i > 6; mx = MUZ * g
        # the rammer
        if wd and i < 9: s = (.0, .5, 1, .4, 1, .4, 1, .3, .0)[i]; tip = V((mx + .30 - 1.15 * s, 0, AXIS * g + .10 + .05 * (1 - s))); x = V((.985, -.17, -.02)).normalized(); self.rod.location = tip; self.rod.rotation_euler = x.to_track_quat('X', 'Z').to_euler(); a = tip + x * 1.45; put('sg_ram', a.x + .32, a.y - .10, 180, {**WORK, 'sp': 10 + 20 * s, 'dz': .06 + .05 * s}, a + x * .20, a - x * .22)
        elif push_ or at_ and i in (1, 2, 3, 4): e = ears(1.55, -1.75, 200); put('sg_ram', 1.55, -1.75, 200, cower if not push_ else {**EASE, 'sp': 8}, *(e if not push_ else (V((1.35, -1.60, .95)), V((1.30, -1.9, .90))))); self.rod.location = (.70, -2.05, .10); self.rod.rotation_euler = (0, 0, 0)
        else: h = V((2.16, -1.12, 0)); put('sg_ram', 2.10, -1.32, 150, {**EASE, 'sp': 4}, h + V((-.10, .06, 1.10)), h + V((-.10, .06, .82))); self.rod.location = h + V((-.10, .06, .12)); self.rod.rotation_euler = (0, R(-90), 0)
        # the man with the ball: he carries it to the mouth
        if at_ and i in (1, 2, 3, 4): put('sg_ball', .55, -2.05, 160, cower, *ears(.55, -2.05, 160)); hide(self.ball_, True)
        elif wd:
            s = min(1, i / 1.0) if i < 2 else 1; back = max(0, min(1, (i - 9) / 2)); p = V((mx + .10, .55, AXIS * g + .02)) if i < 1 else V((.62, -1.40, .60)).lerp(V((.62, -1.36, .95)), min(1, i / 6)); hide(self.ball_, i < 1 and False); self.ball_.location = p if i > 0 else V((mx + .16, .20, AXIS * g)); q = self.ball_.location.copy()
            if i == 0: put('sg_ball', mx + .20, .74, -90, {**WORK, 'sp': 16}, q + V((-.15, .06, -.05)), q + V((.15, .06, -.05)))
            else: put('sg_ball', .62, -1.86, 90, {**WORK, 'sp': 26 - 3 * min(i, 6)}, q + V((.16, -.05, -.05)), q + V((-.16, -.05, -.05)))
        else: q = V((.62, -1.44, .84)); hide(self.ball_, at_); self.ball_.location = q; put('sg_ball', .62, -1.86, 90, {**WORK, 'sp': 12}, q + V((.16, -.05, -.05)), q + V((-.16, -.05, -.05)))
        # two men with levers at the hind wheels: they hold the gun, spring aside at the shot, and heave it forward again
        for k, y in (('sg_l1', .74), ('sg_l2', -.74)):
            e = 1 if y > 0 else -1; x0 = -1.66 * g + bx * g
            if at_ and 0 < i < 5: put(k, -2.35, 1.35 * e, 90 * e, cower, *ears(-2.35, 1.35 * e, 90 * e)); L.bar(V((-2.7, .9 * e, .05)) / g, V((-1.8, 1.0 * e, .05)) / g, .032, .032, PALE)
            else: s = (i % 2) if push_ else .4; top = V((x0 - .22, y * g, 1.02 - .10 * s)); foot = V((x0 + .52, y * g * .92, .16)); L.bar(foot / g - V((bx, 0, 0)), (top + (top - foot) * .12) / g - V((bx, 0, 0)), .032, .032, PALE); put(k, x0 - .62, y * g, 0, {**WORK, 'sp': 20 + 10 * s, 'dz': .08 + .05 * s}, top + V((.02, -.05, 0)), top.lerp(foot, .22) + V((0, .05, 0)))
        # the master gunner gives the sign
        if at_ and i in (1, 2, 3, 4): put('sg_head', -.10, 1.95, 60, cower, *ears(-.10, 1.95, 60))
        else: put('sg_head', .35, 1.72, 0, {**EASE, 'sp': 2, 'hy': 0}, V((.62, 1.56, 1.72)) if at_ and i == 0 else V((.86, 1.60, 1.36)), V((.38, 1.98, .84)))
        L.done(); bpy.context.view_layer.update()
