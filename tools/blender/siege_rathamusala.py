"""The Rathamusala: a closed chariot under overlapping scales of dark wood and bronze, like the back of a pangolin, on high spiked wheels, a turning beam with heavy clubs before it. Men push it from inside: only their eyes are seen. Ahead is +X."""
from siege import *
SETS = [('idle', 1), ('walk', 8), ('attack', 8), ('wind', 4)]; TIMES = {'attack': .8, 'wind': .75}; TWIN = {20: 0}
TURN = (-14, -24, 38, 118, 194, 262, 316, 350); REST = (372, 379, 365, 360)      # the beam is drawn back, flies round, and swings to rest; it strikes at the fourth picture
ROCK = ((-1.4, -.07), (-2.4, -.13), (.4, .02), (2.8, .15), (1.6, .13), (-1.7, .07), (-.8, .03), (.7, .0)); CALM = ((.5, 0), (-.4, 0), (.15, 0), (0, 0))
KEY = [(-1.42, .30, .34), (-1.20, .78, .52), (-.80, 1.34, .62), (-.30, 1.66, .66), (.20, 1.62, .66), (.66, 1.36, .62), (1.02, .98, .54), (1.22, .66, .46)]      # along the back: place, height of the ridge, half width at the skirt
RW, HUB = .74, .72


def ridge(x): return tuple(float(np.interp(x, [k[0] for k in KEY], [k[j] for k in KEY])) for j in (1, 2))
def shell(x, q, lift=0.):
    """A point of the back: q in degrees from the ridge, 90 at the skirt."""
    z, w = ridge(x); low = .34; h = z - low; s, c = math.sin(R(q)), max(0, math.cos(R(q))); p = lambda s, c: V((x, w * math.copysign(abs(s) ** .72, s), low + h * c ** .72)); n = V((-(ridge(x + .05)[0] - ridge(x - .05)[0]) * 8 * c, s / w, c / max(.2, h))).normalized(); return p(s, c) + n * lift


class Unit(Machine):
    G = 1.32

    def build(self):
        c = self.car; A = Parts(c); xs = np.linspace(-1.42, 1.22, 34); qs = np.linspace(-90, 90, 31)
        A.B.rows([[shell(x, q) for q in qs] for x in xs], [[DARK * .45] * 31] * 34, closed=False)
        # the scales: from the brow back, each row over the next one behind, so that blows slide off
        rn = np.random.RandomState(4); rows_ = 11
        for i in range(rows_):
            x0 = -1.34 + 2.46 * i / (rows_ - 1); n = 9 if i % 2 else 8
            for k in range(n):
                q0 = -90 + 180 * (k + (.5 if n == 8 else 0)) / 8.; hw = 13.6; L = .40; bz = (i * 2 + k * 3) % 7 == 0 or k in (n // 2,) and i % 2; col = (BRASS * .55 if bz else hue('#472b1d') * rn.uniform(.75, 1.25)); K = A.M if bz else A.W; r_, c_ = [], []
                for a in range(7):      # from the root (ahead, tucked under) to the point (behind, standing off)
                    f = a / 6; wide = hw * (1 - max(0, f - .45) ** 1.7 * 2.1); u = [shell(x0 + .14 - L * f, max(-97, min(97, q0 + wide * g)), .016 + .070 * f + .030 * (1 - g * g)) for g in (-1, -.55, 0, .55, 1)]; r_.append(u); e = 1.45 if a == 6 else 1.0 + .10 * f; c_.append([col * (1.35 if a > 4 else .82), col * e, col * 1.38, col * e, col * (1.35 if a > 4 else .82)])
                r_.append([p.lerp(V((p.x, 0, .7)), .035) for p in r_[-1]]); c_.append([col * .35] * 5); K.rows(r_, c_, closed=False)
        # a crest along the ridge
        for i in range(8): x = -1.0 + .26 * i; p = shell(x, 0, .10); A.S.lathe(p, (-.55, 0, 1), [(-.05, .055, IRON), (.02, .050, IRON * 1.6), (.20, .002, IRON * 2.4)], 6)
        # the owner's cloth: one broad band over the back, held by bronze
        for x0, x1, col, lift in ((-.62, -.02, None, .118), (-.69, -.60, BRASS, .108), (-.04, .05, BRASS, .108)):
            X = np.linspace(x0, x1, 9); Q = np.linspace(-82, 82, 41); K = A.M if col is not None else A.B
            K.rows([[shell(x, q, lift) for q in Q] for x in X], [[(col * (1.2 if j % 5 else .7) if col is not None else D['gold'] if m in (0, 8) or j in (1, 39) else D['team'] * (1 if (j // 2) % 2 else .9)) for j in range(41)] for m in range(9)], closed=False)
        # the frame below, the face before
        for y in (1, -1):
            a, b = (-1.40, y * .50, .34), (1.62, y * .50, .46); A.bar(a, b, .070, .095, TEAK)
            for t in (.08, .36, .62, .92): A.band(a, b, t, .070, .095)
        for x in (-1.2, 1.05): A.bar((x, -.58, .33), (x, .58, .33), .06, .07, DARK * 1.3)
        zf = 1.02; face = lambda y, z, x=1.16: V((x + .16 * (1 - (y / .62) ** 2) - .22 * (z - .40), y, z)); ys, zs = np.linspace(-.58, .58, 13), np.linspace(.38, 1.20, 11)
        A.W.rows([[face(y, z) for y in ys] for z in zs], [[(OAK if int((y + .6) / .2) % 2 else TEAK) * (1 if abs(((y + .6) / .2) % 1 - .5) < .42 else .5) for y in ys] for z in zs], closed=False)
        A.bar(face(-.56, 1.20, 1.20), face(.56, 1.20, 1.20), .06, .075, BRASS * .62, K=A.B); A.bar(face(-.56, .66, 1.24), face(.56, .66, 1.24), .035, .055, IRON, K=A.S)
        for k in range(9): A.S.ball(face(-.52 + .13 * k, .66, 1.285), .028, IRON * 2.3, 7)
        A.B.rows([[face(y, z, 1.185) for y in np.linspace(-.47, .47, 9)] for z in (.86, 1.05)], [[DARK * .03] * 9] * 2, closed=False)      # the slit, and eyes in it
        for y in (-.24, .20):      # a glint only, deep in the dark
            for e in (-.045, .045): A.B.lathe(face(y + e, .955, 1.190), (1, 0, 0), [(0, .024, hue('#d8b070')), (.004, .001, hue('#d8b070'))], 7)
        for z in (.84, 1.07): A.bar(face(-.52, z, 1.215), face(.52, z, 1.215), .030, .030, BRASS * .72, K=A.B)
        for y in (1, -1):      # slits in the sides, before the wheels
            for x in (.70,):
                for m, (z0, z1) in enumerate(((.92, 1.06),)):
                    w = ridge(x)[1] + .115; A.B.rows([[V((x + a, y * w, z)) for a in (-.16, .16)] for z in (z0, z1)], [[DARK * .03] * 2] * 2, closed=False); [A.bar((x - .19, y * (w + .01), z), (x + .19, y * (w - .03), z), .022, .026, BRASS * .72, K=A.B) for z in (z0 - .02, z1 + .02)]; [A.B.lathe((x + e, y * (w + .004), .99), (0, y, 0), [(0, .022, hue('#d8b070')), (.004, .001, hue('#d8b070'))], 7) for e in (-.045, .045)]
            A.cap((-1.42, y * .50, .34), (-1, 0, 0), .10)
        for k in range(9):      # a skirt of planks, so that nobody sees the feet inside
            for y in (1, -1): A.bar((-1.18 + .26 * k, y * .56, .40), (-1.18 + .26 * k, y * .60, .10), .122, .022, (TEAK, DARK * 1.6)[k % 2], (0, y, 0))
        A.done(); self.wheels = [wheel(c, (-.18, y * .92, HUB), y, RW, 12, .060, True, False, 12) for y in (1, -1)]
        for w, y in zip(self.wheels, (1, -1)): N = Parts(w); N.S.lathe((0, y * .10, 0), (0, y, 0), [(0, .10, IRON), (.06, .085, IRON * 1.7), (.34, .002, IRON * 2.4)], 8); N.done()
        # the beam and its clubs
        g = self.drum = joint(c, (1.70, 0, .74)); N = Parts(g); N.W.tube([(0, -.70, 0), (0, .70, 0)], .125, OAK, 14)
        for y in (-.62, -.21, .21, .62): N.S.lathe((0, y - .05, 0), (0, 1, 0), [(0, .128, IRON), (0, .160, IRON), (.10, .160, IRON * 1.6), (.10, .128, IRON)], 14)
        for y in (1, -1): N.M.lathe((0, y * .70, 0), (0, y, 0), [(0, .15, BRASS * .7), (.04, .15, BRASS), (.08, .09, BRASS), (.16, .06, BRASS), (.20, .001, BRASS)], 12)
        N.done(); self.clubs = []
        for k in range(6):
            j = joint(g, (0, -.52 + 1.04 * k / 5, 0)); j['turn'] = PI2 * (k * 2 % 6 + (k > 2) * 1.) / 6; self.clubs.append(j); N = Parts(j); N.W.tube([(.08, 0, 0), (.44, 0, 0)], [.045, .060], PALE, 8); N.coil((.16, 0, 0), (.30, 0, 0), .050, 3); N.M.lathe((.40, 0, 0), (1, 0, 0), [(0, .07, BRASS), (.05, .10, BRASS)], 10)
            N.S.lathe((.44, 0, 0), (1, 0, 0), [(0, .08, IRON), (.05, .135, IRON * 1.1), (.14, .160, IRON * 1.5), (.24, .145, IRON * 1.4), (.32, .08, IRON * 1.2), (.34, .001, IRON)], 12)
            for m in range(8): b = PI2 * m / 8; o = V((.10 if m % 2 else -.05, math.cos(b), math.sin(b))); N.S.lathe(V((.58 + (.07 if m % 2 else -.04), .14 * math.cos(b), .14 * math.sin(b))), tuple(o), [(0, .034, IRON * 1.4), (.13, .001, IRON * 2.6)], 6)
            N.S.lathe((.76, 0, 0), (1, 0, 0), [(0, .036, IRON * 1.4), (.14, .001, IRON * 2.6)], 6); N.done()
        for y in (1, -1): Q = Parts(c); Q.bar((1.30, y * .50, .44), (1.76, y * .50, .74), .06, .07, TEAK); Q.done()

    def pose(self, anim, i, n, d):
        self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z'); at_, wk, wd = anim == 'attack', anim == 'walk', anim == 'wind'; self.drum.rotation_euler = (0, R(TURN[i] if at_ else REST[i] if wd else 45 * i if wk else 0), 0)
        for j in self.clubs: j.rotation_euler = (0, j['turn'], 0); j.scale = (1.10 if at_ and 1 < i < 6 else 1.05 if at_ else 1.,) * 3
        for w in self.wheels: w.rotation_euler = (0, R(90 * i / 8) if wk else 0, 0)
        b = (0, 1, 0, -1)[i % 4]; self.rock(*(ROCK[i] if at_ else CALM[i] if wd else (0, 0)))
        if wk: self.car.location = (0, 0, .012 * abs(b)); self.car.rotation_euler = (R(.5 * b), 0, 0)
        bpy.context.view_layer.update()
