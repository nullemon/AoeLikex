"""Riders and vehicles: horseman, two-horse chariot, war elephant. Puts people.py on horse.py and elephant.py."""
from core import *
from people import *
import horse, elephant, moves_elephant, moves_horse
from horse import Kit, DYE, CLOTH, METAL, TIMBER, fine


ASTRIDE = dict(hL=(56, 38), hR=(56, 38), kL=78, kR=78)
WIDE = dict(hL=(74, 50), hR=(74, 50), kL=86, kR=86)
NECK = dict(hL=(30, 20), hR=(30, 20), kL=72, kR=72)


def sit_astride(J, thighs=((.150, .190, -.195),) * 2, shins=((-.075, -.030, -.28),) * 2):
    """Legs hanging along the animal's sides, no stirrups: directions of thigh and shin (ahead, outward, up) for left and right."""
    for s, sd, u, w in zip((1, -1), 'LR', thighs, shins):
        u, w = Vector((u[0], s * u[1], u[2])).normalized(), Vector((w[0], s * w[1], w[2])).normalized(); z = -u; x = (-w - z * -w.dot(z)).normalized()
        B = Matrix((x, z.cross(x), z)).transposed(); k = u.angle(w); J['hip' + sd].rotation_euler = B.to_euler(); J['kn' + sd].rotation_euler = (0, k, 0)
        J['an' + sd].rotation_euler = ((B @ Matrix.Rotation(k, 3, 'Y')).inverted() @ Matrix.Rotation(R(14), 3, 'Y')).to_euler()
    bpy.context.view_layer.update()


class Mounted:
    """Animals, their riders and, for the chariot, the car. pose() sets everything for one frame."""
    def __init__(self, kind):
        who = kind; kind = KIN.get(kind, kind); self.kind = kind; gold = mat('#e0a838', .3, .75); team = mat(TEAM, .85); self.car = self.extra = None; self.beasts = []; self.riders = []
        if kind == 'horseman':
            b = horse.Beast('horse', {'companion': '#8a5a34', 'alexander': '#2b2422', 'ashoka': horse.WHITE, 'rajput': horse.GREY, 'ghuridarcher': '#7c4a2a', 'ghuridlancer': '#43331f', 'prithviraj': '#2b2422', 'savar': '#4a2a1a'}.get(who, '#7e3416')); self.beasts = [(b, (0, 0))]
            if who == 'savar': gunpowder.bard(b)
            elif who in RIDERS3:
                D = DYE; under, over, reach, fr, strap, h1, h2 = {'rajput': (horse.quilt, horse.rajput_cloth, 20, ('saffron', 'white'), horse.strap_saffron, 'saffron', 'deep'), 'ghuridarcher': (horse.quilt, horse.felt_cloth, 6, None, horse.strap_teal, 'teal', 'madder'),
                                                         'ghuridlancer': (None, horse.barding, 34, ('madder', 'cream'), horse.strap_red, 'madder', 'cream'), 'prithviraj': (horse.quilt, horse.king_cloth, 24, ('gold', 'white'), horse.strap_saffron, 'saffron', 'white')}[who]
                if under: b.cloth(-.31, .30, reach + 3, under, .010, .12)
                b.cloth(*((-.40, .31) if who == 'ghuridlancer' else (-.28, .26)), reach, over, .026, .12, fringe=fr and tuple(D[k] for k in fr)); b.collar(.385, .80, -48, .055, strap, D[h1], D[h2]); b.saddle(D['madder'] if who != 'prithviraj' else D['white'])
                if who == 'ghuridlancer': b.chamfron()
                else: b.crupper(-.24, D[h1], D[h2])
            else:
                b.cloth(-.31, .30, 11, horse.quilt, .010, .12); b.cloth(-.26, .25, 8, horse.leopard if who in GREEKS else horse.riding_cloth, .026, .12, fringe=(DYE['turmeric'], DYE['madder']))
                b.collar(.385, .80, -48, .050, horse.strap_red, DYE['madder'], DYE['teal']); b.crupper(-.22, DYE['madder'], DYE['teal'])
            arms = {'rajput': ('swordsman', 'sword'), 'shivajirides': ('swordsman', 'sword'), 'ghuridarcher': ('archer', 'bow'), 'prithviraj': ('archer', 'bow')}.get(LIKE.get(who, who), ('spearman', 'spear'))
            self.riders = [(soldier(arms[0], True), arms[1], (.02, 0, 1.262 - (HIPZ - .03) * SCALE), (-.15, -.80))]
        elif kind == 'elephant':
            b = elephant.Beast('elephant', '#7a7168'); self.beasts = [(b, (0, 0))]
            b.trappings(); self.sits = (WIDE, NECK)
            if who == 'naiki':      # driver, the queen behind her son, one archer at the back
                self.riders = [(soldier('villager', True), '', (.47, 0, 1.22), (.85, -1.12)), (soldier('archer', True), 'bow', (-.50, .13, FLOOR + .05), (-.85, -1.12)), (soldier('queen', True), 'queen', (-.10, -.05, FLOOR + .04), None), (soldier('boyking', True), 'boy', (.09, .06, FLOOR + .12), None)]
                veil(self.riders[2][0]); self.sits = (NECK, {}, {}, {}); self.extra = (tower(), Vector((-.20, 0, FLOOR)), None, (0, 0, 0)); K = Kit()      # a gilded hand-rail in front, at the height of the boy's hands
                K.tube([(.47, -.31, .46), (.47, -.31, .60), (.47, 0, .61), (.47, .31, .60), (.47, .31, .46)], .017, DYE['gold'], 7); K.make(TIMBER, self.extra[0])
            elif who != 'warelephant': self.riders = [(soldier('spearman', True), 'spear', (-.14, 0, 1.38), (-.50, -1.22)), (soldier('villager', True), '', (.47, 0, 1.22), (.85, -1.12))]
            else:      # driver and two archers behind a parapet
                self.riders = [(soldier('villager', True), '', (.47, 0, 1.22), (.85, -1.12)), (soldier('archer', True), 'bow', (.02, .02, FLOOR), (-.10, -1.40)), (soldier('archer', True), 'bow', (-.44, -.02, FLOOR), (-.85, -1.12))]
                self.sits = (NECK, {}, {}); self.extra = (tower(), Vector((-.20, 0, FLOOR)), Vector((-1.45, .10, .12)), (8, -24, 30))
        else:
            self.beasts = [(horse.Beast('horse', horse.GREY), (.66, .275)), (horse.Beast('horse', horse.WHITE), (.66, -.275))]
            for b, _ in self.beasts:
                b.cloth(-.17, .23, 9, horse.yoke_cloth, .014, .08, fringe=(DYE['saffron'], DYE['cream'])); b.collar(.385, .80, -48, .055, horse.strap_teal, DYE['saffron'], DYE['madder']); b.crupper(-.12, DYE['teal'], DYE['saffron'])
            self.car = self.chariot(); self.riders = [(soldier('villager', True), '', (-.64, .15, .53), (-.62, -1.12)), (soldier('archer', True), 'bow', (-.92, -.13, .53), (-1.38, -.74))]
        for b, _ in self.beasts:
            known = {o.name for o in b.meshes}
            for o in b.gear:
                if o.name not in known:
                    b.meshes.append(o); a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); b.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        if who == 'ashoka': self.extra = (parasol(), Vector((-.22, 0, .98)), Vector((-.55, .95, .30)), (74, 10, 20))
        if who == 'prithviraj': self.extra = (banner(), Vector((-.30, .10, .98)), Vector((-1.02, .72, .05)), (89, 0, 14)); self.staff = (0, 0, 1.38)
        self.who = who; self.pool = pool(); self.lines = []

    def chariot(self):
        """The car: painted and carved wooden body with hide panels, spoked wheels, wrapped pole, yoke, standard, quivers and javelins."""
        before = set(bpy.data.objects); D = DYE; W, B, T = Kit(), Kit(), Kit(); f = .06; inlaid = lambda a, b, k: lambda t: a if int(t * k) % 2 else b
        root = self.croot = joint(); c = self.cbody = joint(root, (-.80, 0, .47))
        path = [(-.34, -.33), (-.10, -.345), (.12, -.33), (.26, -.24), (.32, -.10), (.33, 0), (.32, .10), (.26, .24), (.12, .33), (-.10, .345), (-.34, .33)]
        q = np.array(spline(path, 40)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(L[-1] / .0125); at = lambda s: (np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1])); S = np.linspace(0, L[-1], n + 1); hs = np.linspace(0, .40, 33)
        def out(s): (x0, y0), (x1, y1) = at(s - .01), at(s + .01); return Vector((y1 - y0, x0 - x1, 0)).normalized()
        posts = np.linspace(0, L[-1], 8); wide = posts[1]
        # outside wall: carved plinth, painted panels between the posts, lattice under the rail
        SS_, HH = np.meshgrid(S, hs, indexing='ij'); s, h = SS_.ravel(), HH.ravel(); k = np.minimum((s / wide).astype(int), 6); a = s - k * wide; e = np.minimum(np.minimum(a, wide - a), np.minimum(h - .075, .285 - h)); u, v = a - wide / 2, h - .18; r = np.hypot(u, v)
        team = horse.pick(r < .036, D['gold'], horse.pick(r < .050, D['deep'], horse.pick((r < .092) & (np.cos(np.arctan2(v, u) * 8) > .1), D['gold'], D['team'])))
        hide = horse.pick(abs(u) * .9 + abs(v) < .026, D['gold'], horse.pick(abs(u) * .9 + abs(v) < .074, D['madder'], D['cream']))      # a cream hide with one painted lozenge; spots ran together into hooks
        col = np.where((k % 2 == 0)[:, None], team, hide); col = horse.pick(e < .016, D['turmeric'], col); col = horse.pick(e < .004, D['madder'], col)
        col = horse.pick(h < .068, horse.zig(D['turmeric'], D['madder'], .050)(s, h / .068), col); net = (abs(((s + h) / .042) % 1 - .5) > .33) | (abs(((s - h) / .042) % 1 - .5) > .33); col = horse.pick(h > .292, horse.pick(net, D['turmeric'], D['madder'] * .7), col) * 1.25
        P = [[Vector((*at(x), f + z)) for z in hs] for x in S]; T.rows(P, col.reshape(n + 1, 33, 3), closed=False)
        inner = horse.pick((abs((s / .05) % 1 - .5) > .42) | (abs((h / .05) % 1 - .5) > .42), D['turmeric'] * .5, D['madder'] * .62); T.rows([[Vector((p.x * .955, p.y * .955, p.z)) for p in r_] for r_ in P], inner.reshape(n + 1, 33, 3), closed=False)
        for z, r_, how in ((.41, .026, inlaid(D['madder'], D['tan'] * 1.3, 30)), (.288, .010, D['gold']), (.070, .010, D['gold']), (0, .026, inlaid(D['wood'], D['pale'], 40))): (B if r_ < .02 else W).tube([Vector((*at(x), f + z)) + out(x) * .010 for x in S[::2]], r_, how, 7)
        for x in posts:
            o = out(x); p = Vector((*at(x), f - .02)) + o * .012; W.lathe(p, (0, 0, 1), [(0, .026, D['wood']), (.09, .021, D['wood']), (.10, .028, D['turmeric']), (.13, .028, D['turmeric']), (.14, .020, D['madder']), (.22, .023, D['madder']), (.30, .020, D['madder']), (.31, .027, D['turmeric']), (.33, .027, D['turmeric']), (.34, .020, D['wood']), (.45, .022, D['wood'])], 8)
            B.lathe(p + Vector((0, 0, .45)), (0, 0, 1), [(-.02, .028, D['gold']), (.01, .030, D['gold']), (.02, .016, D['bronze']), (.045, .028, D['gold']), (.07, .018, D['gold']), (.095, .001, D['gold'])], 9)
        for k_ in range(7):
            x = (k_ + .5) * wide; o = out(x)
            if k_ % 2 == 0: B.disc(Vector((*at(x), f + .18)) + o * .010, o, .042, face=D['madder'])
            else:
                for du in (-.32, .32):
                    for z in (.115, .245): B.ball(Vector((*at(x + du * wide), f + z)) + out(x + du * wide) * .006, .012, D['gold'], 6)
        for x in np.linspace(.03, L[-1] - .03, 30): B.ball(Vector((*at(x), f)) + out(x) * .034, .0115, D['gold'], 6)       # nails
        for k_ in range(9): x = -.33 + .074 * k_; W.rows([[(x, y, f + .012 + g), (x + .070, y, f + .012 + g)] for y, g in ((-.32, -.03), (-.32, 0), (0, 0), (.32, 0), (.32, -.03))], [D['wood'] * (1.2 if k_ % 2 else .75)] * 5, closed=False)       # floor planks
        T.rows([[(-.36, y, f - .005 - z) for y in np.linspace(-.32, .32, 52)] for z in np.linspace(0, .07, 6)], horse.pick(horse.zig(1, 0, .055)(np.tile(np.linspace(0, .64, 52), 6), np.repeat(np.linspace(0, 1, 6), 52))[:, :1].ravel() > .5, D['turmeric'], D['teal']).reshape(6, 52, 3), closed=False)      # step at the back
        W.lathe((-.08, -.44, 0), (0, 1, 0), [(z, .032, D['madder'] if int(z * 16) % 2 else D['wood']) for z in np.linspace(0, .88, 15)], 8)
        # weapons: two quivers outside the front corners, javelins in a holder behind
        for y in (1, -1):
            p = Vector((.19, y * .335, .10)); ax = Vector((-.22, y * .05, 1)).normalized(); T.lathe(p, ax, [(0, .002, D['gold']), (0, .040, D['gold']), (.03, .042, D['gold']), (.03, .042, D['madder']), (.12, .046, D['madder']), (.12, .049, D['turmeric']), (.15, .049, D['turmeric']), (.15, .046, D['teal']), (.24, .050, D['teal']), (.24, .054, D['gold']), (.28, .055, D['gold']), (.28, .044, D['dark'] * .4), (.27, .001, D['dark'] * .4)], 10)
            for g in range(7): o = Vector((.026 * math.cos(g * 2.4), .026 * math.sin(g * 2.4), 0)); T.tube([p + ax * .2 + o, p + ax * (.40 + .02 * (g % 3)) + o * 1.5], .006, D['pale'], 4); T.lathe(p + ax * (.325 + .02 * (g % 3)) + o * 1.4, ax, [(0, .003, D['white']), (.015, .016, (D['white'], D['saffron'], D['cream'])[g % 3]), (.07, .015, (D['white'], D['saffron'], D['cream'])[g % 3]), (.085, .003, D['dark'])], 4)
        for g in range(3):
            p = Vector((-.27 + .055 * g, .375, .10)); ax = Vector((-.05 + .03 * g, .04, 1)).normalized(); hue = (D['madder'], D['teal'], D['turmeric'])[g]; W.tube(fine([p, p + ax * .45, p + ax * .95], 9), .0125, lambda t, hue=hue: hue if t < .48 or .56 < t < .70 else D['cream'] if t < .74 else D['pale'], 6)
            B.lathe(p + ax * .94, ax, [(0, .014, D['bronze']), (.03, .014, D['gold']), (.04, .008, D['white']), (.07, .026, D['white']), (.16, .001, D['white'])], 5); T.tassel(p + ax * .93 + Vector((0, .012, 0)), .09, .018, D['saffron'], D['cream'])
        for z in (.14, .34): W.tube([(-.31, .35, z), (-.31, .392, z), (-.12, .392, z), (-.12, .35, z)], .012, D['leather'], 6)
        # standard with a gilded head
        x0, y0 = -.33, -.345; self.staff = (x0, y0, 1.66); W.tube(fine([(x0, y0, .04), (x0, y0, .85), (x0, y0, 1.72)], 14), .0165, lambda t: (D['madder'], D['wood'], D['turmeric'], D['wood'])[int(t * 15) % 4], 7)
        B.lathe((x0, y0, 1.70), (0, 0, 1), [(0, .020, D['gold']), (.02, .034, D['gold']), (.035, .016, D['bronze']), (.06, .040, D['gold']), (.09, .040, D['gold']), (.115, .016, D['gold']), (.14, .022, D['gold']), (.20, .001, D['gold'])], 10)
        for s_ in (1, -1): T.tassel((x0, y0 + s_ * .026, 1.70), .13, .019, D['saffron'], D['madder'])
        W.make(TIMBER, c); B.make(METAL, c); T.make(CLOTH, c)
        # the pole rises between the horses to a yoke lying on their necks, just ahead of the withers
        yx, yz = 1.80, .845; V, Y, YB = Kit(), Kit(), Kit(); pole_ = fine([(-.30, 0, .03), (.30, 0, .03), (.75, 0, .10), (1.20, 0, .42), (1.58, 0, .74), (yx + .06, 0, yz + .01)], 14)
        V.tube(pole_, [.032 - .008 * k_ / len(pole_) for k_ in range(len(pole_))], lambda t: D['gold'] if t > .95 else D['wood'] if t < .30 else (D['leather'], D['madder'], D['leather'], D['turmeric'], D['teal'], D['turmeric'])[int(t * 40) % 6], 8); self.shaft = [V.make(TIMBER, c)]
        bar = fine([(yx - .02, -.46, yz - .02), (yx, -.36, yz + .045), (yx, -.20, yz + .035), (yx, 0, yz - .01), (yx, .20, yz + .035), (yx, .36, yz + .045), (yx - .02, .46, yz - .02)], 9)
        Y.tube(bar, .029, lambda t: (D['wood'], D['wood'], D['turmeric'], D['teal'], D['turmeric'])[int(t * 27) % 5], 8); Y.lathe((yx, -.05, yz), (0, 1, 0), [(z, .046, D['leather'] if int(z * 70) % 2 else D['tan']) for z in np.linspace(0, .10, 9)], 9)
        for y in (-.46, .46): YB.lathe((yx - .02, y, yz - .02), (-.15, y, -.5), [(-.03, .030, D['gold']), (0, .040, D['gold']), (.02, .024, D['bronze']), (.05, .042, D['gold']), (.08, .020, D['gold']), (.10, .001, D['gold'])], 9); Y.tassel((yx - .02, y * 1.04, yz - .06), .15, .024, D['team'], D['cream'])
        for y in (.275, -.275):          # padded yoke saddles with pegs either side of each neck
            Y.tube([(yx, y + .125 * math.sin(g), yz - .085 + .115 * math.cos(g)) for g in np.linspace(-1.5, 1.5, 19)], .040, lambda t: (D['team'], D['team'], D['gold'], D['cream'], D['gold'])[int(t * 20) % 5], 8)
            for s_ in (1, -1): Y.tube(fine([(yx, y + s_ * .125, yz + .065), (yx + .015, y + s_ * .135, yz - .06), (yx + .03, y + s_ * .130, yz - .19)], 4), .017, lambda t: D['wood'] if t < .8 else D['turmeric'], 7); YB.ball((yx, y + s_ * .125, yz + .075), .026, D['gold'])
        self.shaft += [Y.make(TIMBER, c), YB.make(METAL, c)]; self.wheels = []
        for y in (1, -1):
            w = joint(c, (-.08, y * .45, 0)); self.wheels.append(w); r = .43; W, B = Kit(), Kit(); n = 80; ang = [2 * math.pi * k_ / n for k_ in range(n + 1)]
            # felloe: a squared rim, painted in panels, under a bronze tyre
            sec = ((-.050, -.024), (-.050, .024), (-.020, .030), (.022, .030), (.022, -.030), (-.020, -.030)); paint = lambda k_: D['turmeric'] if k_ % 8 in (0, 7) else D['madder'] if (k_ // 8) % 2 else D['cream']      # five times round, like the spokes, so that a turning wheel comes back to its first picture and is seen to roll forward
            W.rows([[((r + a) * math.cos(g), b, (r + a) * math.sin(g)) for a, b in sec] for g in ang], [[paint(k_ % n)] * 6 for k_ in range(n + 1)]); B.rows([[((r + a) * math.cos(g), b, (r + a) * math.sin(g)) for a, b in ((.018, -.034), (.040, -.030), (.040, .030), (.018, .034))] for g in ang[::2]], [D['bronze'] * .8] * len(ang[::2]))
            for k_ in range(20): g = 2 * math.pi * (k_ + .5) / 20; [B.ball((r * .985 * math.cos(g), s_ * .031, r * .985 * math.sin(g)), .0125, D['gold'], 6) for s_ in (1, -1)]
            for k_ in range(10):
                g = 2 * math.pi * k_ / 10; a, b_ = (D['madder'], D['madder']) if k_ % 2 else (D['cream'], D['pale']); W.lathe((0, 0, 0), (math.cos(g), 0, math.sin(g)), [(.05, .024, b_), (.12, .018, b_), (.15, .020, D['wood']), (.16, .027, D['turmeric']), (.185, .027, D['turmeric']), (.195, .026, a), (.225, .026, a), (.235, .019, b_), (.32, .017, b_), (.385, .021, D['wood'])], 7)
            hub = [(-.075, .001, D['dark']), (-.075, .050, D['bronze']), (-.05, .066, D['gold']), (-.03, .078, D['gold']), (.03, .078, D['gold']), (.035, .060, D['madder']), (.055, .060, D['madder']), (.06, .070, D['gold']), (.075, .066, D['gold']), (.08, .040, D['bronze']), (.115, .036, D['gold']), (.13, .024, D['gold']), (.135, .001, D['gold'])]
            B.lathe((0, 0, 0), (0, y, 0), hub, 14); W.make(TIMBER, w); B.make(METAL, w)
        car = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']; self.carco = {}
        for o in car: a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); self.carco[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        return car

    STIRRUPS = RIDERS3

    def pose(self, anim, i, n, d):
        if self.kind != 'horseman': return moves_elephant.pose(self, anim, i, n, d)      # elephants and chariot
        for o in self.lines: bpy.data.objects.remove(o)
        self.lines = []
        if self.who in moves_horse.WHO and anim != 'rot' and (anim, i) != ('die', n - 1): return moves_horse.pose(self, anim, i, n, d)      # the dead lie as below
        kind = self.kind; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); t = i / n; rot = i if anim == 'rot' else -1
        fall = 1. if anim == 'rot' else i / (n - 1) if anim == 'die' else None; hit = i / (n - 1) if anim == 'attack' else 0
        surge = math.sin(math.pi * max(0, min(1, (hit - .30) / .60))) if anim == 'attack' else 0       # peaks at the blow
        wind = math.sin(math.pi * min(1, hit / .55)) if anim == 'attack' else 0
        for k, (b, (x, y)) in enumerate(self.beasts):
            b.root.matrix_basis = F @ Matrix.Translation((x, y, 0)) @ Matrix.Scale(b.scale, 4)
            if self.car and fall is not None: b.root.matrix_basis = b.root.matrix_basis @ Matrix.Translation(((-.10, .16)[k] * fall, 0, 0)) @ Matrix.Rotation(R((13, 5)[k] * min(1, fall * 1.2)), 4, 'Z')     # not mirror images of each other
            if fall is not None:
                p = horse.collapse('horse', min(1, fall * (1.0 if k == 0 else 1.15)), k == 0) if b.kind == 'horse' else elephant.collapse(b.kind, min(1, fall))
                if kind == 'chariot': p['y'] = (-.18 if k else .20) * min(1, fall * 1.3)       # the pair fall apart, back to back
            elif kind == 'elephant':
                p = dict(legs=elephant.gait('elephant', t, .33, (.25, .75, 0, .5)) if anim == 'walk' else {'RL': (-7, 4), 'FR': (5, 0)}, tail=8 * math.sin(2 * math.pi * t), ear=10 * math.sin(4 * math.pi * t) if anim == 'walk' else 0, z=0)
                if anim == 'walk': s = math.sin(2 * math.pi * (t + .10)); p.update(nose=tuple(a + 4 * math.sin(4 * math.pi * t - q * .6) for q, a in enumerate(elephant.REST_NOSE)), neck=2.5 * math.sin(4 * math.pi * t), head=-1.5 * math.sin(4 * math.pi * t), roll=2.2 * s, y=.047 * s, pitch=math.sin(4 * math.pi * t + 1), turn_=3 * s, swing=20 * math.sin(2 * math.pi * t - .5))
                if anim == 'attack':
                    up = mixed(elephant.REST_NOSE, (54, 34, 26, 12, -20, -30), wind); p.update(nose=mixed(up, (22, 10, 4, -8, -18, -24), surge), head=16 * wind - 24 * surge, neck=10 * wind - 8 * surge, pitch=-5 * wind + 5 * surge, ear=26 * wind + 10 * surge, turn_=-12 * wind + 20 * surge, swing=-20 * wind + 30 * surge,
                             legs={'FR': (36 * wind, -62 * wind, -6 * wind), 'RL': (-7, 4)})
            else:
                trot = kind == 'chariot'
                if anim == 'walk':
                    q = t + .10 * k
                    if trot: p = dict(legs=horse.gait('horse', q, .66, (0, .5, .5, 0)), neck=-3 + 2 * math.sin(4 * math.pi * q), head=2, tail=22, z=.02 * (1 + math.sin(4 * math.pi * q)))
                    else: p = dict(legs=horse.gait('horse', q, 1, (.30, .42, 0, .10)), pitch=3.5 * math.sin(2 * math.pi * (q - .22)), neck=-15 + 6 * math.sin(2 * math.pi * (q - .15)), head=8, tail=34 + 6 * math.sin(2 * math.pi * q), z=.05 * max(0, math.sin(2 * math.pi * (q - .60))))
                else: p = dict(legs={'RR' if k else 'RL': (12, -20, 12, -18)}, neck=-2 if k else 3, head=-5, tail=0)
                if self.riders[0][1] == 'bow' and kind == 'horseman' and anim == 'attack': p.update(neck=-12 * math.sin(math.pi * hit), tail=14 * math.sin(math.pi * hit))      # an archer's horse stands still and lowers its head
                elif anim == 'attack' and kind == 'horseman':      # half rears, then drops on to its forehand as the lance goes in
                    up = max(0, wind - surge); p = dict(legs={'FL': (30 * up, 34 * up, -104 * up, -40 * up), 'FR': (16 * up + 10 * surge, 22 * up, -76 * up, -34 * up), 'RL': (12 * up - 6 * surge, -14 * up, 14 * up, -12 * up), 'RR': (2 * up - 10 * surge, -8 * up, 14 * up, -10 * up)},
                                                        pitch=-15 * up + .5 * surge, neck=6 * up - 16 * surge, head=-14 * up + 8 * surge, tail=20 * wind)
            b.show(rot); b.pose(**p); bpy.context.view_layer.update()
            if fall is not None or anim == 'walk' or kind != 'chariot':
                lift = p.get('z', 0); b.root.location.z -= b.low() - lift; bpy.context.view_layer.update()
        if self.car:
            q = 0 if fall is None else min(1, fall / .7); q = q * q * (3 - 2 * q)
            self.croot.matrix_basis = F; self.cbody.rotation_euler = (R(-34 * q), R(16 * q), 0); self.cbody.location = (-.80 - .05 * q, .05 * q, .47 - .10 * q)
            for w, y in zip(self.wheels, (1, -1)):
                w.rotation_euler = (R(76 * q) if y > 0 else 0, R(45 * t) if anim == 'walk' else 0, 0); w.location = (-.08 - .30 * q * (y > 0), y * .45 + .10 * q * (y > 0), -.16 * q if y > 0 else 0)
            for o in self.car: o.hide_render = False
            for o in self.shaft[1:]: o.hide_render = fall is not None
            if rot < 3: self.lines.append(self.pennant(t if anim in ('walk', 'idle') else hit * 2 if anim == 'attack' else .3, 1 if fall is None else .25))
            bpy.context.view_layer.update()
            if fall is not None:
                low = min((self.carco[o.name] @ np.array(o.matrix_world)[2]).min() for o in self.car if not o.hide_render); self.croot.location.z -= low * q; bpy.context.view_layer.update()
        for k, (J, item, at, land) in enumerate(self.riders):
            base = self.cbody if self.car else self.beasts[0][0].tr; off = Vector(at) - (Vector((-.80, 0, .47)) if self.car else Vector())
            seat = base.matrix_world.copy() @ Matrix.Translation(off)
            sit = {} if self.car else self.sits[k] if kind == 'elephant' else ASTRIDE
            if fall is not None:
                u = max(0, min(1, (fall - .22) / .60)); e = at_die(u)
                if u <= 0: apply(J, dict(P(sp=-14, head=-14), **sit), d, 'die', 0, item, seat=seat)
                else:
                    v = min(1, u / .7); high = (at[2] + .1) * (1 - v * v)
                    apply(J, e, d, anim if rot >= 0 else 'die', i, item, at=(at[0] + (land[0] - at[0]) * v, at[1] + (land[1] - at[1]) * v, high))
                continue
            bob = 3 * math.sin(4 * math.pi * t) if anim == 'walk' else 0
            if item == 'spear':
                p = P(aR=(26, 24, -20), eR=66, ax=(.12, -.10, 1), aL=(34, 10, -30), eL=48, sp=4 + bob)
                if anim == 'attack':
                    p = dict(at_attack(SPEAR_ATTACK, hit)); p['x'] = 0; ax = p['ax']; p['ax'] = (ax[0], ax[1], ax[2] - (.45 if kind == 'elephant' else .22) * ax[0] * min(1, surge * 2)); p['sp'] += 8 * surge
            elif item == 'sword':      # carried upright; the blow falls on the right of the horse
                p = P(armR=1, oR=(.20, -.27, .76 + .004 * bob), vR=(-.7, -.6, -.8), ax=(.30, -.16, .94), sp=4 + bob, aL=(30, 16, -30), eL=66)
                if anim == 'attack': p = dict(at_attack(ATTACK, hit)); q = p['oR']; p.update(x=0, armL=0, aL=(30, 16, -30), eL=66, sy=p['sy'] * .8, oR=(q[0], q[1] - .16, q[2] + .06)); p['sp'] += 6 * surge
            elif item == 'bow' and kind == 'horseman':      # held low at the left; shoots past the left of the horse's neck
                p = P(armL=1, oL=(.27, .27, .80 + .004 * bob), vL=(-.6, .8, -.8), ax=(.42, -.20, .88), sp=4 + bob, armR=1, oR=(.27, -.07, .74), vR=(-.4, -.8, -.7))
                if anim == 'attack': p = frame_pose('archer', anim, i, n, ARCHER_ATTACK); u = min(1, hit / .2) * min(1, (1 - hit) / .2); q, r = p['oL'], p['oR']; p.update(x=0, py=-14, sp=p['sp'] + 2, oL=(q[0], q[1] + .19, q[2] + .02), oR=(r[0], r[1] + .10, r[2]), ax=(p['ax'][0], -.05, 1))
            elif item == 'bow':
                p = frame_pose('archer', anim if anim == 'attack' else 'idle', i, n, ARCHER_ATTACK); p['x'] = 0
                p.update(hL=(8, 6), hR=(-8, 6), kL=4, kR=4)
            elif self.car: p = P(sp=8 + bob, aL=(58, 4, -14), eL=16, aR=(58, 4, -14), eR=16)
            else: p = P(sp=10 + bob, aL=(48, 8, -14), eL=20, aR=(48 + 50 * wind, 8, -14), eR=20)
            p.update(sit); apply(J, p, d, anim, i, item, seat=seat)
            if kind == 'horseman': sit_astride(J)
            if kind == 'horseman' and self.who in RIDERS3: self.stirrups(J)
            if kind != 'elephant' and k == 0: self.rein(J, None if item != 'bow' or kind == 'chariot' else 'rest' if anim == 'attack' else 'handR')
        if self.extra:      # parapet or parasol: rides along, then drops beside the fallen animal and rots away with the cloth
            j, up, down, tilt = self.extra; m = self.beasts[0][0].tr.matrix_world @ Matrix.Translation(up)
            if fall is not None:
                v = min(1, fall / .8); a, b_ = m.translation, F @ down; m = Matrix.Translation(a.lerp(b_, v) if v < 1 else b_) @ (F.to_3x3() @ Matrix.Rotation(R(tilt[2] * v), 3, 'Z') @ Matrix.Rotation(R(tilt[0] * v), 3, 'X') @ Matrix.Rotation(R(tilt[1] * v), 3, 'Y')).to_4x4()
                if v < 1: m.translation.z = max(b_.z, a.z * (1 - v * v))
            j.matrix_world = m
            for o in j.children_recursive: o.hide_render = rot >= 3
            if self.who == 'prithviraj' and rot < 3: self.lines.append(self.pennant(t if anim in ('walk', 'idle') else hit * 2 if anim == 'attack' else .3, 1 if fall is None else 1 - .9 * min(1, fall / .8), j, 1.35, 1.6, .55 if fall is None else 0))
            bpy.context.view_layer.update()
        # one pool under the animals
        big = {'horseman': 1.35, 'chariot': 1.7, 'elephant': 1.95}[kind]; r = POOL.get((anim, i), 0) * big; pl = self.pool
        c = F @ Vector((.05 if not self.car else .45, -.25 if kind != 'elephant' else -.38, 0)); pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r, .01),) * 3
        for o in [pl, *pl.children]: o.hide_render = not r


    def pennant(self, t, blow, par=None, long=1., deep=1., veer=0.):
        """Swallow-tailed flag streaming back from the standard, in a rolling wave; it droops when the car is still or wrecked."""
        K = Kit(); x0, y0, z1 = self.staff; rows, cols = [], []; n, m = 34, 17; D = DYE
        for i in range(n + 1):
            u = i / n; r, c = [], []
            for j in range(m + 1):
                w = j / m; L = .50 * long * (1 - .34 * (1 - abs(2 * w - 1))); s = u * L; ph = 2 * math.pi * (t - s * 2.4); r.append(Vector((x0 - .012 - s * (.90 if blow > .5 else .55), y0 + s * veer + .055 * math.sin(ph) * u ** .7 * blow, z1 - w * .21 * deep * (1 - .15 * u) - s * (.22 + (1 - blow) * (.8 if par is None else -.1)) + .018 * math.cos(ph) * u)))
                e = min(w, 1 - w, (1 - u) * L / .21 * 1.0); d = abs((s / .11) % 1 - .5) + abs(w - .5) * 1.6; c.append(D['gold'] if e < .07 else D['cream'] if e < .14 else D['gold'] if d < .17 else D['deep'] if d < .27 else D['team'])
            rows.append(r); cols.append(c)
        K.rows(rows, cols, closed=False); return K.make(CLOTH, par or self.cbody)

    def stirrups(self, J):
        """Iron stirrups on leather straps from the saddle."""
        iron, leather = mat('#b9c2c4', .4, .5), mat('#4a2412', .8); tr = self.beasts[0][0].tr
        for y, sd in ((1, 'L'), (-1, 'R')):
            m = J['an' + sd].matrix_world; f = lambda *p: m @ Vector(p); self.lines.append(tube([f(.050, .046 * math.cos(a), -.012 + (.046 if math.sin(a) > 0 else .042) * math.sin(a)) for a in (2 * math.pi * k / 14 for k in range(14))], .0075, iron, closed=True, seg=5)); top = f(.050, 0, .036); a = tr.matrix_world @ Vector((.10, y * .205, 1.02)); self.lines.append(tube([a, a.lerp(top, .5) + tr.matrix_world.to_3x3() @ Vector((0, y * .035, 0)), top], .009, leather, seg=5))

    def rein(self, J, to=None):
        """Reins from every bit to the hands that hold them, slack in the middle."""
        leather = mat('#5b371d', .8); T = lambda o, v=(0, 0, 0): o.matrix_world @ Vector(v)
        for k, (b, _) in enumerate(self.beasts):
            for y, at in b.bit.items():
                a, e = T(b.head, at), T(b.tr, (.33, y * .03, 1.30)) if to == 'rest' else T(J[to or ('handL' if not self.car or k == 0 else 'handR')]); q = [a.lerp(e, u) - Vector((0, 0, .10 * 4 * u * (1 - u))) for u in (x / 8 for x in range(9))]
                side = b.tr.matrix_world.to_3x3() @ Vector((0, y, 0)); q = [p + side * (.10 if not self.car else .03) * math.sin(math.pi * x / 8) for x, p in enumerate(q)]; self.lines.append(tube(q, .007, leather, seg=5))


FLOOR = 1.67


def tower():
    """Fighting platform on the elephant's back: a planked floor with a painted, hide-covered parapet on four posts."""
    D = DYE; j = joint(); K, B = Kit(), Kit(); X, Y, h = .47, .31, .42; n = 40
    pts = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(x1 - x0, y1 - y0); m = int(L / .018); rows, cols = [], []
        for i in range(m + 1):
            t = i / m; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; r, c = [], []
            for k in range(21):
                z = h * k / 20; u = (t * L / .23) % 1 - .5; w = (z - h * .5) / .23; q = abs(u) + abs(w); r.append(Vector((x, y, z)))
                c.append(D['gold'] if z < .03 or z > h - .035 else D['cream'] if z < .05 or z > h - .055 else D['gold'] if q < .16 else D['deep'] if q < .24 else D['team'] if q < .48 else D['madder'])
            rows.append(r); cols.append(c)
        K.rows(rows, cols, closed=False); K.rows([[Vector((p.x * .95, p.y * .93, p.z)) for p in r] for r in rows], [[D['wood'] * .7] * 21 for _ in rows], closed=False)
        for z in (0, h): B.tube([(x0, y0, z), ((x0 + x1) / 2, (y0 + y1) / 2, z), (x1, y1, z)], .022, D['pale'], 7)
    for x, y in pts: B.tube([(x, y, -.05), (x, y, h * .6), (x, y, h + .05)], .030, D['wood'], 8); B.ball((x, y, h + .08), .036, D['gold'])
    K.rows([[Vector((x, y, .01)) for y in (-Y, 0, Y)] for x in np.linspace(-X, X, 12)], [[D['wood'] * (1.2 if i % 2 else .8)] * 3 for i in range(12)], closed=False)
    for y in (-Y - .02, Y + .02): B.tube(fine([(0, y, .02), (0, y * 1.35, -.20), (0, y * 1.45, -.46)], 6), .020, D['leather'], 6)
    K.make(CLOTH, j); B.make(TIMBER, j)
    return j


def veil(J):
    """A long pale cloth over the queen's hair and shoulders, bordered with gold; one end lies across the breast."""
    ivory, edge_ = '#e2d3b0', edged(weave('dot', 16, .050, '#e2d3b0', GLD), (.014, GLD), (.012, TEAM), (.008, GLD)); hd, sp = J['head'], J['spine']
    q = spline([(.128, .004, .004, 4), (.123, .044, .038, 16), (.106, .078, .062, 30), (.074, .096, .074, 46), (.034, .110, .080, 58), (0, .117, .082, 62), (-.040, .110, .086, 60), (-.080, .106, .096, 54), (-.118, .112, .118, 48)], 4); na = 56; v, c = [], []
    for i, (z, rx, ry, a0) in enumerate(q):
        for k in range(na + 1):
            u = k / na; a = R(a0 + (360 - 2 * a0) * u); w = math.sin(a * 9 + z * 20) * min(1, max(0, .09 - z) * 6); g = 1 + .035 * w; e = min(u, 1 - u) * (360 - 2 * a0) / 57.3 * rx
            v.append((-.036 + rx * g * math.cos(a) + .010 * (e < .006), ry * g * math.sin(a), z)); c.append(C(GLD) * 1.05 if e < .011 and i > 2 else C(TEAM) if e < .019 and i > 2 else C(ivory) * (.84 if z > .02 else .92) * (1 - .30 * max(0, -w)))
    f = [(i * (na + 1) + k, i * (na + 1) + k + 1, (i + 1) * (na + 1) + k + 1, (i + 1) * (na + 1) + k) for i in range(len(q) - 1) for k in range(na)]; mesh(v, f, mat('#ffffff', .9, vcol=True), hd, cols=c)
    dyed([(.285, .034, .078, -.040), (.235, .034, .126, -.070), (.12, .034, .142, -.100), (-.04, .034, .150, -.120), (-.16, .034, .160, -.135)], edge_, sp, n=7, amp=.12, dark=.45, seg=60)
    ribbon([on(a, z, .022) for a, z in ((112, .262), (72, .262), (42, .225), (12, .165), (-22, .105), (-58, .045), (-96, .010))], .080, lambda x, d: C(GLD) if x < .12 or x > .88 else C(TEAM) if x < .20 or x > .80 else C(ivory), sp, .010, 3, nx=15)


def parasol():
    """The white umbrella that marks a king, on a gilded pole behind his saddle."""
    j = joint(); D = DYE; K, B = Kit(), Kit(); H, r = 1.18, .40; n = 48; rows, cols = [], []
    for q in np.linspace(0, 1, 12):
        rows.append([Vector((r * q * math.cos(a), r * q * math.sin(a), H - .20 * q ** 1.9 + (.012 * math.cos(a * 12) if q > .9 else 0))) for a in (2 * math.pi * k / n for k in range(n))]); cols.append([D['gold'] if q > .93 or q < .12 else D['team'] if .74 < q < .86 else D['white'] * (.62 if (k // 4) % 2 else .50) for k in range(n)])
    rows.append([p + Vector((0, 0, -.075 if k % 4 < 3 else -.03)) for k, p in enumerate(rows[-1])]); cols.append([D['team'] if k % 4 < 3 else D['gold'] for k in range(n)])
    K.rows(rows, cols); B.tube([(0, 0, 0), (0, 0, H * .5), (0, 0, H + .05)], .017, D['gold'], 8); B.ball((0, 0, H + .08), .040, D['gold'])
    for k in range(8): a = 2 * math.pi * k / 8; B.tube([(0, 0, H - .24), (r * .4 * math.cos(a), r * .4 * math.sin(a), H - .13), (r * .8 * math.cos(a), r * .8 * math.sin(a), H - .16)], .007, D['wood'], 5)
    K.make(CLOTH, j); B.make(METAL, j)
    return j


def banner():
    """Staff of the king's standard, set behind his saddle. The flag itself is made anew for every frame."""
    j = joint(); D = DYE; W, B, T = Kit(), Kit(), Kit()
    W.tube(fine([(0, 0, 0), (0, 0, .7), (0, 0, 1.42)], 12), .0165, lambda t: (D['madder'], D['turmeric'], D['wood'], D['wood'])[int(t * 16) % 4], 7)
    B.lathe((0, 0, 1.40), (0, 0, 1), [(0, .020, D['gold']), (.02, .034, D['gold']), (.035, .016, D['bronze']), (.06, .036, D['gold']), (.085, .036, D['gold']), (.105, .014, D['gold']), (.20, .001, D['gold'])], 10)
    for s in (1, -1): T.tassel((0, s * .026, 1.40), .13, .019, D['saffron'], D['white'])
    W.make(TIMBER, j); B.make(METAL, j); T.make(CLOTH, j); return j


def at_die(u): return at(DIE, .16 + .84 * u)
def at_attack(keys, t): return at(keys, t)
