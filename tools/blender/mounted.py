"""Riders and vehicles: horseman, two-horse chariot, war elephant. Puts people.py on horse.py and elephant.py."""
from core import *
from people import *
import horse, elephant


ASTRIDE = dict(hL=(56, 38), hR=(56, 38), kL=78, kR=78)
WIDE = dict(hL=(74, 50), hR=(74, 50), kL=86, kR=86)
NECK = dict(hL=(52, 22), hR=(52, 22), kL=84, kR=84)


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
        self.kind = kind; gold = mat('#e0a838', .3, .75); team = mat(TEAM, .85); self.car = None; self.beasts = []; self.riders = []
        if kind == 'horseman':
            b = horse.Beast('horse', '#713418'); self.beasts = [(b, (0, 0))]; strapm = mat('#6a3f20', .7)
            b.cloth(-.24, .24, 6, team, gold, .016, .12); b.strap(.10, .74, 0, .013, strapm, .020); b.strap(.385, .80, -48, .012, strapm)
            self.riders = [(soldier('spearman', True), 'spear', (.02, 0, 1.262 - (HIPZ - .03) * SCALE), (-.15, -.80))]
        elif kind == 'elephant':
            b = elephant.Beast('elephant', '#7a7168'); self.beasts = [(b, (0, 0))]
            b.trappings()
            self.riders = [(soldier('spearman', True), 'spear', (-.14, 0, 1.38), (-.50, -1.22)), (soldier('villager', True), '', (.47, 0, 1.22), (.85, -1.12))]
        else:
            self.beasts = [(horse.Beast('horse', horse.WHITE), (.66, .275)), (horse.Beast('horse', horse.WHITE), (.66, -.275))]; strapm = mat('#6a3f20', .7)
            for b, _ in self.beasts: b.cloth(-.14, .20, 8, team, gold, .014, .08); b.strap(.20, .74, 0, .016, strapm, .018); b.strap(.385, .80, -48, .018, strapm)
            self.car = self.chariot(); self.riders = [(soldier('villager', True), '', (-.64, .15, .53), (-.62, -1.12)), (soldier('archer', True), 'bow', (-.92, -.13, .53), (-1.38, -.74))]
        for b, _ in self.beasts:
            known = {o.name for o in b.meshes}
            for o in b.gear:
                if o.name not in known:
                    b.meshes.append(o); a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); b.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        self.pool = pool(); self.lines = []

    def chariot(self):
        before = set(bpy.data.objects); wood = mat('#7a4a24', .8, noise=.25, scale=12); gold = mat('#c9953a', .35, .7); team = mat(TEAM, .85); rope = mat('#5b371d', .8)
        root = self.croot = joint(); c = self.cbody = joint(root, (-.80, 0, .47)); f = .06
        path = [(-.34, -.33), (-.10, -.345), (.12, -.33), (.26, -.24), (.32, -.10), (.33, 0), (.32, .10), (.26, .24), (.12, .33), (-.10, .345), (-.34, .33)]
        q = spline(path, 4); v, fc, col = [], [], []; nv = 6
        for i in range(len(q) - 1):      # wicker, woven in two tones, with a team-coloured band
            for k in range(nv):
                z0, z1 = f + .40 * k / nv, f + .40 * (k + 1) / nv; i0 = len(v); v += [(*q[i], z0), (*q[i + 1], z0), (*q[i + 1], z1), (*q[i], z1)]; fc.append((i0, i0 + 1, i0 + 2, i0 + 3))
                col += [lin('#d8aa5a' if (i + k) % 2 else '#a87832')] * 4
        mesh(v, fc, mat('#ffffff', .9, vcol=True), c, cols=col, smooth=False)
        o = 1.035; band = [(x * o, y * o) for x, y in q]
        mesh([(x, y, z) for x, y in band for z in (f + .13, f + .30)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(q) - 1)], team, c)
        for z, r in ((f + .41, .024), (f + .30, .010), (f + .13, .010), (f, .024)): tube([(x * 1.03, y * 1.03, z) for x, y in q], r, wood if r > .02 else gold, c)
        for i in (0, 12, 28, 40): rod((q[i][0] * 1.03, q[i][1] * 1.03, f - .02), (q[i][0] * 1.03, q[i][1] * 1.03, f + .44), .022, wood, c); ball(.030, gold, c, (q[i][0] * 1.03, q[i][1] * 1.03, f + .45), seg=8)
        box(.70, .66, .05, (-.02, 0, f - .01), wood, c); rod((-.08, -.46, 0), (-.08, .46, 0), .030, wood, c)
        # the pole rises between the horses to a yoke lying on their necks, just ahead of the withers
        yx, yz = 1.80, .845
        self.shaft = [tube([tuple(p) for p in spline([(-.30, 0, .03), (.30, 0, .03), (.75, 0, .10), (1.20, 0, .42), (1.58, 0, .74), (yx + .06, 0, yz + .01)], 4)], .027, wood, c),
                      tube([tuple(p) for p in spline([(yx - .02, -.46, yz - .02), (yx, -.36, yz + .045), (yx, -.20, yz + .035), (yx, 0, yz - .01), (yx, .20, yz + .035), (yx, .36, yz + .045), (yx - .02, .46, yz - .02)], 4)], .025, wood, c)]
        for y in (-.46, .46): self.shaft.append(ball(.036, gold, c, (yx - .02, y, yz - .02), seg=10))
        for a in (.02, -.02): self.shaft.append(tube([(yx + .035 * math.cos(g), a, yz + .036 * math.sin(g)) for g in (2 * math.pi * k / 10 for k in range(10))], .010, rope, c, closed=True))
        for y in (.275, -.275):          # yoke pegs either side of each neck
            for s in (1, -1): self.shaft.append(rod((yx, y + s * .115, yz + .055), (yx + .03, y + s * .125, yz - .19), .014, wood, c))
        self.wheels = []
        for y in (1, -1):
            w = joint(c, (-.08, y * .45, 0)); self.wheels.append(w); r = .43
            ring = lambda rr, t, m, dy=0: tube([(rr * math.cos(a), dy, rr * math.sin(a)) for a in (2 * math.pi * k / 32 for k in range(32))], t, m, w, closed=True)
            ring(r, .034, wood); ring(r + .026, .016, gold)
            for k in range(8): rod((0, 0, 0), (r * math.cos(k * math.pi / 4), 0, r * math.sin(k * math.pi / 4)), .019, wood, w)
            rod((0, -.06, 0), (0, .06, 0), .062, gold, w)
        return [o for o in bpy.data.objects if o not in before and o.type == 'MESH']

    def pose(self, anim, i, n, d):
        for o in self.lines: bpy.data.objects.remove(o)
        self.lines = []; kind = self.kind; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); t = i / n; rot = i if anim == 'rot' else -1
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
                if anim == 'attack' and kind == 'horseman':      # half rears, then drops on to its forehand as the lance goes in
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
            bpy.context.view_layer.update()
            if fall is not None:
                low = min(min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in self.car if not o.hide_render); self.croot.location.z -= low * q; bpy.context.view_layer.update()
        for k, (J, item, at, land) in enumerate(self.riders):
            base = self.cbody if self.car else self.beasts[0][0].tr; off = Vector(at) - (Vector((-.80, 0, .47)) if self.car else Vector())
            seat = base.matrix_world.copy() @ Matrix.Translation(off)
            sit = {} if self.car else (WIDE, NECK)[k] if kind == 'elephant' else ASTRIDE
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
            elif item == 'bow':
                p = frame_pose('archer', anim if anim == 'attack' else 'idle', i, n, ARCHER_ATTACK); p['x'] = 0
                p.update(hL=(8, 6), hR=(-8, 6), kL=4, kR=4)
            elif self.car: p = P(sp=8 + bob, aL=(58, 4, -14), eL=16, aR=(58, 4, -14), eR=16)
            else: p = P(sp=10 + bob, aL=(48, 8, -14), eL=20, aR=(48 + 50 * wind, 8, -14), eR=20)
            p.update(sit); apply(J, p, d, anim, i, item, seat=seat)
            if kind == 'horseman': sit_astride(J)
            if kind != 'elephant' and k == 0: self.rein(J)
        # one pool under the animals
        big = {'horseman': 1.35, 'chariot': 1.7, 'elephant': 1.95}[kind]; r = POOL.get((anim, i), 0) * big; pl = self.pool
        c = F @ Vector((.05 if not self.car else .45, -.25 if kind != 'elephant' else -.38, 0)); pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r, .01),) * 3
        for o in [pl, *pl.children]: o.hide_render = not r


    def rein(self, J):
        """Reins from every bit to the hands that hold them, slack in the middle."""
        leather = mat('#5b371d', .8); T = lambda o, v=(0, 0, 0): o.matrix_world @ Vector(v)
        for k, (b, _) in enumerate(self.beasts):
            for y, at in b.bit.items():
                a, e = T(b.head, at), T(J['handL' if not self.car or k == 0 else 'handR']); q = [a.lerp(e, u) - Vector((0, 0, .10 * 4 * u * (1 - u))) for u in (x / 8 for x in range(9))]
                side = b.tr.matrix_world.to_3x3() @ Vector((0, y, 0)); q = [p + side * (.10 if not self.car else .03) * math.sin(math.pi * x / 8) for x, p in enumerate(q)]; self.lines.append(tube(q, .007, leather, seg=5))


def at_die(u): return at(DIE, .16 + .84 * u)
def at_attack(keys, t): return at(keys, t)
