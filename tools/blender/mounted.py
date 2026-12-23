"""Riders and vehicles: horseman, two-horse chariot, war elephant. Puts people.py on horse.py and elephant.py."""
from core import *
from people import *
import horse, elephant


ASTRIDE = dict(hL=(56, 38), hR=(56, 38), kL=78, kR=78)
WIDE = dict(hL=(70, 58), hR=(70, 58), kL=84, kR=84)


class Mounted:
    """Animals, their riders and, for the chariot, the car. pose() sets everything for one frame."""
    def __init__(self, kind):
        self.kind = kind; gold = mat('#e0a838', .3, .75); team = mat(TEAM, .85); self.car = None; self.beasts = []; self.riders = []
        if kind == 'horseman':
            b = horse.Beast('horse', '#a4561f'); self.beasts = [(b, (0, 0))];
            b.cloth(-.24, .16, 6, team, gold, .018)
            self.riders = [(soldier('spearman', True), 'spear', (-.04, 0, .30), (-.15, -.66))]
        elif kind == 'elephant':
            b = elephant.Beast('elephant', '#77736f'); self.beasts = [(b, (0, 0))]
            rows = b.cloth(-.52, .36, 4, team, gold, .022); b.cloth(-.44, .28, -12, mat('#dc9a22', .9), gold, .034)
            for r in rows[::2]:
                for v in (r[0], r[-1]): b.gear.append(loft([(-.075, .034, .034), (-.02, .024, .024), (0, .010, .010)], gold, b.tr, loc=v + Vector((0, 0, -.02)), sub=2, seg=10))
            q = [(.44 + .10 * math.sin(a), .40 * math.cos(a), 1.22 + .47 * math.sin(a)) for a in (2 * math.pi * k / 24 for k in range(24))]; b.gear.append(tube(q, .024, gold, b.tr, closed=True))
            self.riders = [(soldier('spearman', True), 'spear', (-.10, 0, 1.06), (-.45, -1.00)), (soldier('villager', True), '', (.60, 0, 1.00), (.75, -.92))]
        else:
            self.beasts = [(horse.Beast('horse', horse.WHITE), (.62, .25)), (horse.Beast('horse', horse.WHITE), (.62, -.25))]
            for b, _ in self.beasts: b.cloth(-.10, .02, 60, team, gold, .012)
            self.car = self.chariot(); self.riders = [(soldier('villager', True), '', (-.62, .15, .50), (-.10, -.86)), (soldier('archer', True), 'bow', (-.92, -.13, .50), (-1.05, -.85))]
        for b, _ in self.beasts:
            known = {o.name for o in b.meshes}
            for o in b.gear:
                if o.name not in known:
                    b.meshes.append(o); a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); b.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        self.pool = pool()

    def chariot(self):
        before = set(bpy.data.objects); wood = mat('#7a4a24', .8, noise=.25, scale=12); gold = mat('#c9953a', .35, .7); team = mat(TEAM, .85); rope = mat('#5b371d', .8)
        root = self.croot = joint(); c = self.cbody = joint(root, (-.80, 0, .44)); f = .06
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
        self.shaft = [tube([(.25, 0, .05), (.70, 0, .06), (1.20, 0, .28), (1.62, 0, .40)], .026, wood, c), rod((1.58, -.36, .42), (1.58, .36, .42), .024, wood, c)]
        for y in (.25, -.25): self.shaft.append(tube([(1.58 + .02 * math.cos(a), y + .115 * math.cos(a), .32 + .115 * math.sin(a)) for a in (2 * math.pi * k / 16 for k in range(16))], .016, rope, c, closed=True))
        self.reins = [tube([(.64, .15 + s * .10, .83), (1.3, (y + .15 + s * .10) / 2, .72), (2.12, y + s2 * .06, .72)], .012, rope, c) for s, y in ((1, .25), (-1, -.25)) for s2 in (1, -1)]
        self.wheels = []
        for y in (1, -1):
            w = joint(c, (-.08, y * .45, 0)); self.wheels.append(w); r = .40
            ring = lambda rr, t, m, dy=0: tube([(rr * math.cos(a), dy, rr * math.sin(a)) for a in (2 * math.pi * k / 32 for k in range(32))], t, m, w, closed=True)
            ring(r, .034, wood); ring(r + .026, .016, gold)
            for k in range(8): rod((0, 0, 0), (r * math.cos(k * math.pi / 4), 0, r * math.sin(k * math.pi / 4)), .019, wood, w)
            rod((0, -.06, 0), (0, .06, 0), .062, gold, w)
        return [o for o in bpy.data.objects if o not in before and o.type == 'MESH']

    def pose(self, anim, i, n, d):
        kind = self.kind; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); t = i / n; rot = i if anim == 'rot' else -1
        fall = 1. if anim == 'rot' else i / (n - 1) if anim == 'die' else None; hit = i / (n - 1) if anim == 'attack' else 0
        surge = math.sin(math.pi * max(0, min(1, (hit - .30) / .60))) if anim == 'attack' else 0       # peaks at the blow
        wind = math.sin(math.pi * min(1, hit / .55)) if anim == 'attack' else 0
        for k, (b, (x, y)) in enumerate(self.beasts):
            b.root.matrix_basis = F @ Matrix.Translation((x, y, 0)) @ Matrix.Scale(b.scale, 4)
            if fall is not None:
                p = (horse if b.kind == 'horse' else elephant).collapse(b.kind, min(1, fall * (1.0 if k == 0 else 1.15)))
                if kind == 'chariot': p['y'] = -.12 if k else .38 * min(1, fall * 1.3); p['roll'] *= 1 if k else .94
            elif kind == 'elephant':
                p = dict(legs=elephant.gait('elephant', t, 17, (.25, .75, 0, .5)) if anim == 'walk' else {}, tail=8 * math.sin(2 * math.pi * t), ear=12 * math.sin(4 * math.pi * t) if anim == 'walk' else 0, z=0)
                if anim == 'walk': p.update(nose=tuple(a + 5 * math.sin(2 * math.pi * t - q * .6) for q, a in enumerate(elephant.REST_NOSE)), neck=2 * math.sin(4 * math.pi * t))
                if anim == 'attack':
                    up = mixed(elephant.REST_NOSE, (54, 34, 26, 12, -20, -30), wind); p.update(nose=mixed(up, (22, 10, 4, -8, -18, -24), surge), head=16 * wind - 22 * surge, neck=8 * wind - 6 * surge, pitch=-6 * wind + 7 * surge, ear=30 * wind + 10 * surge,
                             legs={'FR': (34 * wind, -58 * wind)})
            else:
                trot = kind == 'chariot'
                if anim == 'walk':
                    p = dict(legs=horse.gait('horse', t + .08 * k, 30 if trot else 38, (0, .5, .5, 0) if trot else (.55, .68, 0, .12)), pitch=0 if trot else 5 * math.sin(2 * math.pi * t + 1), neck=(3 if trot else 8) * math.sin(2 * math.pi * t) - (4 if trot else 14), head=6, tail=26, z=.02 * abs(math.sin(2 * math.pi * t)))
                else: p = dict(legs={}, neck=10, head=-22, tail=0)
                if anim == 'attack' and kind == 'horseman': p = dict(legs={'FL': (26 * wind, -60 * wind, -20 * wind), 'FR': (10 * wind, -24 * wind, 0)}, pitch=-5 * wind + 4 * surge, neck=8 * wind - 8 * surge, tail=14 * wind)
            b.show(rot); b.pose(**p); bpy.context.view_layer.update()
            if fall is not None or anim == 'walk' or kind != 'chariot':
                lift = p.get('z', 0); b.root.location.z -= b.low() - lift; bpy.context.view_layer.update()
        if self.car:
            q = 0 if fall is None else min(1, fall / .7); q = q * q * (3 - 2 * q)
            self.croot.matrix_basis = F; self.cbody.rotation_euler = (R(-34 * q), R(16 * q), 0); self.cbody.location = (-.80 - .05 * q, .05 * q, .44 - .10 * q)
            for w, y in zip(self.wheels, (1, -1)):
                w.rotation_euler = (R(76 * q) if y > 0 else 0, R(45 * t) if anim == 'walk' else 0, 0); w.location = (-.08 - .30 * q * (y > 0), y * .45 + .10 * q * (y > 0), -.16 * q if y > 0 else 0)
            for o in self.car: o.hide_render = False
            for o in self.reins: o.hide_render = fall is not None
            for o in self.shaft[2:]: o.hide_render = fall is not None
            bpy.context.view_layer.update()
            if fall is not None:
                low = min(min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in self.car if not o.hide_render); self.croot.location.z -= low * q; bpy.context.view_layer.update()
        for k, (J, item, at, land) in enumerate(self.riders):
            base = self.cbody if self.car else self.beasts[0][0].tr; off = Vector(at) - (Vector((-.80, 0, .44)) if self.car else Vector())
            seat = base.matrix_world.copy() @ Matrix.Translation(off)
            sit = {} if self.car else WIDE if kind == 'elephant' and k == 0 else ASTRIDE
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
        # one pool under the animals
        big = {'horseman': 1.35, 'chariot': 1.7, 'elephant': 1.95}[kind]; r = POOL.get((anim, i), 0) * big; pl = self.pool
        c = F @ Vector((.05 if not self.car else .45, -.25 if kind != 'elephant' else -.38, 0)); pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r, .01),) * 3
        for o in [pl, *pl.children]: o.hide_render = not r


def at_die(u): return at(DIE, .16 + .84 * u)
def at_attack(keys, t): return at(keys, t)
