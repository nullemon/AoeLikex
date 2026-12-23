"""The elephant: flesh, trappings, skeleton and gaits. Faces +X."""
from core import *


class Beast:
    """A four-legged animal: flesh, bones, joints. Angles are degrees, forward positive."""
    def __init__(self, kind, coat, root=None, scale=1.):
        before = set(bpy.data.objects); self.kind = kind; horse = kind == 'horse'
        self.zc = .74 if horse else 1.15
        self.root = joint(root); self.body = joint(self.root, (0, 0, self.zc)); tr = self.tr = joint(self.body, (0, 0, -self.zc)); self.scale = scale
        self.gear, self.keep, bonesT = [], [], []
        dark = mat('#17120e', .8); bone = mat('#f1e6c8', .8); hollow = mat('#2a1d12', 1); leather = mat('#5b371d', .8); gold = mat('#e0a838', .3, .75)
        team = mat(TEAM, .85); ivory = mat('#fff3d6', .4)
        skin = mat(coat, .65, noise=.10, scale=5) if horse else mat(coat, .9, noise=.18, scale=9, bump=.5)
        G = lambda o: (self.gear.append(o), o)[1]
        self.legs = {}
        if horse:
            trunk = [(-.52, .80, .05, .07), (-.46, .78, .13, .15), (-.33, .77, .165, .185), (-.08, .735, .165, .185), (.18, .73, .160, .20), (.36, .77, .135, .19), (.46, .80, .08, .12)]
            mane, tail = (dark, dark) if coat != WHITE else (mat('#d8cdb4', .9), mat('#d8cdb4', .9))
        else:
            trunk = [(-.74, 1.16, .10, .16), (-.66, 1.16, .28, .38), (-.42, 1.19, .39, .48), (0, 1.17, .43, .52), (.36, 1.21, .39, .48), (.60, 1.28, .28, .38), (.74, 1.32, .18, .26)]
        self.trunk = trunk
        sweep(trunk, skin, tr, seg=28)
        # neck and head
        nk = self.neck = joint(tr, (.36, 0, .82) if horse else (.66, 0, 1.34))
        if horse:
            sweep([(-.10, -.06, .11, .17), (.06, .10, .085, .150), (.17, .26, .058, .105), (.24, .39, .048, .075)], skin, nk)
            hd = self.head = joint(nk, (.22, 0, .39))
            sweep([(-.07, .03, .045, .06), (.03, .01, .062, .085), (.14, -.055, .048, .062), (.25, -.125, .036, .043), (.31, -.165, .036, .040), (.335, -.18, .022, .026)], skin, hd, seg=16)
            for y in (1, -1):
                rod((-.03, y * .035, .07), (-.02, y * .045, .155), .022, skin, hd, .004); ball(.014, dark, hd, (.075, y * .056, .015), seg=8)
                ball(.010, dark, hd, (.315, y * .026, -.150), seg=8)
                G(rod((.03, y * .064, .06), (.215, y * .040, -.125), .009, leather, hd)); G(rod((.05, y * .066, .05), (.03, y * .055, -.08), .009, leather, hd)); G(ball(.015, gold, hd, (.05, y * .068, .045), seg=8))
            G(tube(ringpts(.050, .050, 0), .009, leather, joint(hd, (.215, 0, -.10)), closed=True))
            for k in range(9):    # mane
                t = k / 8; x, z = -.13 + .29 * t, .12 + .36 * t
                ball(.052, mane, nk, (x, .012 * (-1) ** k, z), (.8, .5, 1.1), seg=8)
            ball(.035, mane, hd, (.02, 0, .085), (1.5, .8, .7), seg=8)
        else:
            hd = self.head = joint(nk, (.14, 0, .06))
            ball(.27, skin, hd, (.02, 0, .0), (.92, .86, 1.12), seg=20)
            for y in (1, -1): ball(.135, skin, hd, (.03, y * .09, .22), seg=14); ball(.10, skin, hd, (.17, y * .11, -.12), (1.2, .8, 1.3), seg=12)
            self.ears = []
            for y in (1, -1):
                ej = joint(hd, (-.05, y * .21, .13)); self.ears.append((ej, y)); pts = [(0, .10), (-.13, .15), (-.27, .10), (-.31, -.05), (-.26, -.22), (-.15, -.34), (-.05, -.26), (0, -.10)]
                v = [(-.12, y * .035, -.05)] + [(x, y * .02 * math.sin(k), z) for k, (x, z) in enumerate(pts)]; n = len(pts)
                mesh(v + [(x - .004, yy - y * .022, z) for x, yy, z in v], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(n + 1, n + 2 + (k + 1) % n, n + 2 + k) for k in range(n)] +
                     [(1 + k, n + 2 + k, n + 2 + (k + 1) % n, 1 + (k + 1) % n) for k in range(n)], mat('#a8978d', .9), ej)
                ball(.024, mat('#fff3d6', .3), hd, (.195, y * .165, .03), seg=8); ball(.017, dark, hd, (.212, y * .172, .03), seg=8)
                self.keep.append(tube([(.17, y * .11, -.18), (.27, y * .145, -.30), (.40, y * .15, -.36), (.54, y * .13, -.33), (.63, y * .11, -.26)], [.042, .040, .034, .024, .006], ivory, hd))
                for a, r in ((.24, .047), (.40, .040)): G(tube([(a, y * .145 + r * math.cos(q), -.28 - (a - .24) * .5 + r * math.sin(q)) for q in (2 * math.pi * k / 12 for k in range(12))], .011, gold, hd, closed=True))
            # trunk: a chain so it can curl
            self.nose = []; par, at = hd, (.20, 0, -.06); L, rr = .165, [.112, .098, .084, .070, .058, .047, .038]
            for k in range(6):
                j = joint(par, at); self.nose.append(j); loft([(.03, rr[k] * .97, rr[k]), (-L * .5, (rr[k] + rr[k + 1]) / 2, (rr[k] + rr[k + 1]) / 2), (-L - .02, rr[k + 1], rr[k + 1])], skin, j, seg=14, sub=3)
                for q in (.3, .7): tube(ringpts((rr[k] * (1 - q) + rr[k + 1] * q) * 1.0, (rr[k] * (1 - q) + rr[k + 1] * q) * 1.0, -L * q, n=14), .006, mat('#5d5957', .9), j, closed=True)
                par, at = j, (0, 0, -L)
            # forehead cloth
            v = []; nn = 9
            for z, w in ((.33, .12), (.26, .15), (.16, .145), (.06, .11), (-.03, .055)):
                for k in range(nn):
                    y = w * (2 * k / (nn - 1) - 1); x = .03 + .262 * math.sqrt(max(.02, 1 - (y / .25) ** 2 - ((z - .04) / .34) ** 2)) if z < .30 else .10
                    v.append((x + .02, y, z))
            G(mesh(v, [(r * nn + k, r * nn + k + 1, r * nn + nn + k + 1, r * nn + nn + k) for r in range(4) for k in range(nn - 1)], team, hd))
            G(tube([v[k] for k in (0, 9, 18, 27, 36, 40, 44, 35, 26, 17, 8)], .014, gold, hd)); G(ball(.032, gold, hd, (.30, 0, .14), seg=10))
        # legs: (length, radius at top, at bottom), resting angles
        if horse:
            F = ((.27, .075, .044), (.24, .046, .035), (.075, .036, .040)); B_ = ((.23, .115, .070), (.25, .072, .042), (.23, .040, .035), (.07, .036, .040))
            place = (('FL', .30, .095, .635, F, (4, -4, 12)), ('FR', .30, -.095, .635, F, (4, -4, 12)), ('RL', -.33, .100, .775, B_, (20, -44, 26, 12)), ('RR', -.33, -.100, .775, B_, (20, -44, 26, 12)))
        else:
            F = ((.46, .170, .128), (.42, .125, .120)); B_ = ((.46, .200, .135), (.42, .130, .125))
            place = (('FL', .46, .22, .95, F, (2, -2)), ('FR', .46, -.22, .95, F, (2, -2)), ('RL', -.46, .22, .95, B_, (4, -8)), ('RR', -.46, -.22, .95, B_, (4, -8)))
        for name, x, y, z, segs, rest in place:
            par, at, js = tr, (x, y, z), []
            for k, (L, r0, r1) in enumerate(segs):
                j = joint(par, at); js.append(j)
                loft([(r0 * .8 if k == 0 else .01, r0 * .75, r0 * .55), (0, r0, r0 * .78), (-L * .45, (r0 * .55 + r1 * .55), (r0 * .45 + r1 * .5)), (-L, r1, r1 * .92)], skin, j, seg=16, sub=3)
                if k: ball(r0 * 1.12, skin, j, seg=10)
                bonesT.append(rod((0, 0, 0), (0, 0, -L), .020 if horse else .042, bone, j)); bonesT.append(ball(.034 if horse else .070, bone, j, seg=10))
                par, at = j, (0, 0, -L)
            if horse: loft([(.012, .036, .034, .004), (-.050, .052, .044, .014)], mat('#3a2c22', .6), joint(par, at), sub=1)
            else:
                f = joint(par, at); loft([(.03, .124, .122), (-.05, .145, .140, .012), (-.062, .140, .136, .012)], skin, f, sub=2)
                for a in (-50, -18, 18, 50): ball(.030, mat('#e8dcc4', .6), f, (.012 + .135 * math.cos(R(a)), .135 * math.sin(R(a)), -.040), (.7, 1, 1), seg=8)
            self.legs[name] = (js, rest)
        # tail
        tl = self.tail = joint(tr, (-.51, 0, .87) if horse else (-.72, 0, 1.34))
        if horse: sweep([(.02, 0, .03, .03), (-.08, -.04, .045, .045), (-.14, -.22, .058, .055), (-.14, -.42, .045, .040), (-.12, -.54, .010, .010)], tail, tl, seg=12)
        else:
            tube([(0, 0, 0), (-.09, 0, -.12), (-.11, 0, -.40), (-.10, 0, -.62)], [.040, .030, .020, .014], skin, tl); ball(.034, dark, tl, (-.10, 0, -.66), (.8, .8, 2), seg=8)
        # skeleton: backbone, ribs, hips, neck, skull
        A = np.array(trunk); at_x = lambda x: [np.interp(x, A[:, 0], A[:, c]) for c in (1, 2, 3)]
        rb = .017 if horse else .032; L0, L1 = A[0, 0], A[-1, 0]
        bonesT.append(tube([(x, 0, at_x(x)[0] + at_x(x)[2] * .80) for x in np.linspace(L0 + .06, L1 - .02, 9)], rb * 1.6, bone, tr))
        sweep_in = [(x, z, w * .72, h * .72) for x, z, w, h in trunk[2:6]]; bonesT.append(sweep(sweep_in, hollow, tr)[0])
        for x in np.linspace(L0 * .22, L1 * .72, 7):
            z, w, h = at_x(x)
            for y in (1, -1): bonesT.append(tube([(x - .05 * (1 - math.sin(R(a))), y * w * .86 * math.cos(R(a)), z + h * .86 * math.sin(R(a))) for a in (90, 60, 30, 0, -30, -58)], rb, bone, tr))
        z, w, h = at_x(L0 * .68)
        for y in (1, -1): bonesT.append(ball(w * .55, bone, tr, (L0 * .68, y * w * .42, z + h * .30), (1.3, .45, .8), (y * 30, 0, 0), seg=12))
        if horse:
            bonesT.append(tube([(-.06, 0, .06), (.07, 0, .16), (.17, 0, .29), (.22, 0, .39)], .034, bone, nk))
            bonesT.append(sweep([(-.06, .03, .036, .045), (.04, .02, .056, .058), (.15, -.04, .036, .036), (.31, -.14, .026, .024)], bone, hd, seg=12)[0]); bonesT.append(sweep([(-.01, -.05, .044, .034), (.14, -.12, .024, .018), (.29, -.19, .020, .014)], bone, hd, seg=10)[0])
            for y in (1, -1): bonesT.append(ball(.020, hollow, hd, (.075, y * .048, .025), seg=8))
        else:
            bonesT.append(tube([(-.08, 0, .06), (.12, 0, .06)], .070, bone, nk)); bonesT.append(ball(.23, bone, hd, (.02, 0, .04), (.90, .86, 1.15), seg=16)); bonesT.append(ball(.13, bone, hd, (.15, 0, -.16), (1.2, 1.0, .9), seg=12))
            for y in (1, -1): bonesT.append(ball(.055, hollow, hd, (.17, y * .13, .02), seg=10))
            bonesT.append(ball(.065, hollow, hd, (.225, 0, .10), (.6, 1.3, 1), seg=10))
        self.bones = {o.name for o in bonesT}
        self.new(before)

    def new(self, before):
        self.meshes = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']; self.co = {}
        for o in self.meshes:
            a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); self.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]

    def cloth(self, x0, x1, reach, m, trim, grow):
        """A cloth over the back between two stations, hanging down to `reach` degrees below level, with a trimmed edge."""
        A = np.array(self.trunk); xs = np.linspace(x0, x1, 7); rings = [(x, *[np.interp(x, A[:, 0], A[:, c]) for c in (1, 2, 3)]) for x in xs]
        o, rows = sweep(rings, m, self.tr, sub=2, seg=24, arc=(-reach, 180 + reach), grow=grow); t = .016 if self.kind == 'horse' else .024
        edge = rows[0] + [r[-1] for r in rows[1:-1]] + rows[-1][::-1] + [r[0] for r in rows[1:-1]][::-1]
        self.gear += [o, tube(edge, t, trim, self.tr, seg=6, closed=True)]; return rows

    def pose(self, legs, pitch=0, roll=0, neck=0, head=0, tail=0, nose=None, ear=0, y=0, z=0):
        turn = lambda o, a: setattr(o, 'rotation_euler', (0, R(-a), 0))
        for n, (js, rest) in self.legs.items():
            for j, a, r in zip(js, legs.get(n, (0,) * len(js)), rest): turn(j, a + r)
        self.body.rotation_euler = (R(roll), R(pitch), 0); self.body.location = (0, y, self.zc + z)
        turn(self.neck, neck); turn(self.head, head); turn(self.tail, -tail)
        if self.kind != 'horse':
            for j, a in zip(self.nose, nose or REST_NOSE): turn(j, a)
            for j, y_ in self.ears: j.rotation_euler = (0, 0, R(-y_ * (40 + ear)))

    def show(self, rot):
        gear = {o.name for o in self.gear}; keep = {o.name for o in self.keep}
        for o in self.meshes: o.hide_render = False if o.name in keep else rot == 4 if o.name in gear else (o.name in self.bones) != (rot >= 3)

    def low(self): return min((self.co[o.name] @ np.array(o.matrix_world)[2]).min() for o in self.meshes if not o.hide_render)


WHITE = '#efe6d2'
REST_NOSE = (-14, 4, 6, 10, 26, 40)


def stride(kind, q, amp):
    """Leg angles at phase q: swinging forward while lifted, pushing back while planted."""
    s, up = math.sin(q), max(0, math.cos(q)) ** 1.3
    if kind == 'horse': return (amp * s + 12 * up, -78 * up, -30 * up), (amp * .9 * s + 14 * up, -44 * up, 26 * up, -20 * up)
    return (amp * s + 8 * up, -34 * up), (amp * s + 12 * up, -36 * up)


def gait(kind, t, amp, offs):
    out = {}
    for n, o in zip(('FL', 'FR', 'RL', 'RR'), offs): out[n] = stride(kind, 2 * math.pi * (t + o), amp)[n[0] == 'R']
    return out


def collapse(kind, t):
    """Knees give way, then the animal rolls on to its side. t runs 0..1."""
    a, b = min(1, t / .42), max(0, min(1, (t - .30) / .55)); b = b * b * (3 - 2 * b); k = 1 - .55 * b
    if kind == 'horse':
        legs = {'FL': mixed((0,) * 3, (62 * k, -120 * k, -20), a), 'FR': mixed((0,) * 3, (40 * k, -96 * k, -20), a), 'RL': mixed((0,) * 4, (34 * k, -38 * k, 20, 0), a), 'RR': mixed((0,) * 4, (14 * k, -24 * k, 10, 0), a)}
        return dict(legs=legs, pitch=16 * a * (1 - b), roll=88 * b, neck=-38 * a, head=16 * a - 20 * b, y=.06 * b)
    legs = {'FL': mixed((0, 0), (58 * k, -96 * k), a), 'FR': mixed((0, 0), (40 * k, -74 * k), a), 'RL': mixed((0, 0), (40 * k, -60 * k), a), 'RR': mixed((0, 0), (20 * k, -40 * k), a)}
    return dict(legs=legs, pitch=10 * a * (1 - b), roll=80 * b, neck=-14 * a, head=8 * a - 10 * b, y=.10 * b, nose=mixed(REST_NOSE, (20, 14, 8, 4, 10, 14), a), ear=20 * a)
