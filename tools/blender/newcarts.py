"""The battering ram and the caravan cart (docs/next-work-8.md, A4 and B2).

    python3 tools/blender/newcarts.py <outdir> <unit>:<dir>     one direction (0-7); FR=0,5 or a third part <unit>:<dir>:0,5 renders only some pictures
    python3 tools/blender/newcarts.py <outdir> sheet:<unit>     packs the eight directions into <outdir> (only after the yes to look.jpg)
    units: ram, caravan

ram. Known: rams were used at sieges in India as elsewhere; how one looked under its roof no picture of the time that we know shows. Ours: all of its form. A trunk with an iron head swings on ropes under a bowed roof of
hides on bamboo ribs, the roof line of the old Indian houses. Four men push it, and swing the trunk. No animals.
caravan. Known: the Periplus (first century) tells of goods brought by wagon from Paithan and Ter down to the port of Bharuch. Ours: the cart's form: a hood of cane matting, bales of cloth, jars set in straw. The two oxen are
those of our other carts. They are never harmed: when the cart is taken they are unhitched and run off ('run'), and the cart stays behind on its prop ('left').
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); SHEET = JOB[0] == 'sheet'; WHO_ = JOB[1] if SHEET else JOB[0]; sys.argv[2] = 'supplycart:0'
if len(JOB) > 2: os.environ['FR'] = JOB[2]
from kit import *
from core import OUT
import core, json, pratap, people as pe, pixel_art as px, gunpowder as gu, moves_foot as mf
from people import edged, P, STAND, MAD, ringpts
from horse import DYE as D, Kit, TIMBER, METAL, CLOTH
R = math.radians; PI2 = 2 * math.pi; hue = lambda h: np.array(core.lin(h)[:3])
WOOD, PALE, DARK, IRON, ROPE = hue('#7d5b3c'), hue('#a07a52'), hue('#523a28'), hue('#565c62'), hue('#c8ab70')


def wheel(par, at_, r, y, spokes=6, t=.05):
    """A wheel of planks: rim, broad spokes in pairs, a nave. Two spokes in the owner's colour, so that it is seen to turn; a third of a turn looks the same again."""
    w = joint(par, at_); G = Kit(); N = 36; ang = [PI2 * k / N for k in range(N + 1)]; sec = ((-.045, -t), (-.045, t), (0, t), (0, -t), (-.045, -t))
    G.rows([[((r + a) * math.cos(q), b, (r + a) * math.sin(q)) for a, b in sec] for q in ang], [[WOOD * (1.1 if k % 6 else .55)] * 5 for k in range(N + 1)])
    for k in range(spokes): q = PI2 * k / spokes; G.lathe((0, 0, 0), (math.cos(q), 0, math.sin(q)), [(.03, .030, D['team'] if k % (spokes // 3) == 0 else PALE), (r - .03, .026, D['team'] if k % (spokes // 3) == 0 else PALE)], 6)
    G.lathe((0, -y * t * 1.3, 0), (0, y, 0), [(0, .001, WOOD), (0, .065, WOOD), (t * 2.4, .058, WOOD), (t * 2.8, .034, IRON), (t * 2.8, .001, IRON)], 12); G.make(TIMBER, w); return w


# ------------------------------------------------------------------ the men at the ram
def crew():
    dh = lambda c, b: edged(c, (.012, b), (.008, c), (.006, b))
    kinds = {'ram1': dict(skin='#8f5630', torso='bare', dhoti=dh('#efe3c6', '#8a2f1c'), hat='pagri', plain=True, cloth=TEAM, trim='#f0dfae', beard=None, tache='up'), 'ram2': dict(skin='#7a4527', torso='bare', dhoti=dh('#d9b777', '#5a2a18'), hat='pagri', plain=True, cloth='#efe6d0', trim=TEAM, beard=None, tache='droop'),
             'ram3': dict(skin='#a06238', torso='tunic', coat=edged('#e9dcbc', (.012, MAD)), skirt=edged('#e9dcbc', (.010, MAD)), sleeve=edged('#e9dcbc', (.012, MAD)), dhoti=dh('#f3ead2', '#2b3f6b'), hat='pagri', plain=True, cloth=TEAM, trim='#f0dfae', beard='short', tache='up'),
             'ram4': dict(skin='#80492a', torso='bare', dhoti=dh('#f3ead2', '#8a2f1c'), hat='pagri', plain=True, cloth='#e0a540', trim='#7a2a18', beard=None, tache='thin')}
    for k, g in kinds.items(): pe.GEAR[k] = dict(nopleat=True, hem=.165, shins=None, barefoot=True, **g); pe.KIN[k] = 'swordsman'; pe.SETS[k] = pe.SETS['swordsman']; gu.ARMS[k] = {'none': gu.none_}
    pe.OWN = (*pe.OWN, *kinds); out = {}
    for k in kinds:
        J = out[k] = pe.soldier(k, True)
        for o in J['pool'].children: o.parent = J['pool']
    return out


AXLE, HANG, EAVE, TOP = .25, .80, 1.02, 1.62
SWING = (-.12, -.30, -.16, .24, .32, .20, .06, -.03)      # the trunk: hauled back, let go, the blow in picture 3 and 4, back again
MEN = dict(ram1=(-1.40, .24), ram2=(-1.40, -.24), ram3=(-.62, .77), ram4=(-.62, -.77))      # two behind at the push bar, one at each side at the end of the cross beam


class Ram:
    def __init__(self, kind=None): self.root = joint(); self.men = crew(); self.build()

    def build(self):
        c = self.car = joint(self.root); W, B = Kit(), Kit(); beam = lambda a, b, r, col=WOOD, n=8: W.tube([Vector(a), Vector(b)], r, col, n)
        bind = lambda p, ax, r: B.tube([Vector(p) - Vector(ax) * .035, Vector(p) + Vector(ax) * .035], r, ROPE, 8)
        for y in (1, -1):
            beam((-1.12, y * .44, .30), (1.02, y * .44, .30), .060); beam((-1.04, y * .47, EAVE - .02), (1.04, y * .47, EAVE - .02), .042, PALE)
            for x in (-.92, 0, .92): beam((x, y * .44, .30), (x, y * .47, EAVE), .044, PALE); bind((x, y * .47, EAVE - .03), (0, 0, 1), .058); bind((x, y * .44, .33), (0, 0, 1), .060)
            for x in (-.92, .0): beam((x + .05, y * .45, .36), (x + .86, y * .47, EAVE - .10), .026, DARK, 6)
        for x in (-.75, .75): beam((x, -.56, AXLE), (x, .56, AXLE), .045, DARK)
        for x in (-1.04, 1.0): beam((x, -.46, .33), (x, .46, .33), .045, DARK)
        beam((-.24, -.98, .92), (-.24, .98, .92), .044, PALE); [(beam((-.24, y * e, .74), (-.24, y * e, 1.10), .032, PALE), bind((-.24, y * e, .92), (0, 0, 1), .046)) for y in (1, -1) for e in (.64, .90)]; beam((-1.12, -.44, .88), (-1.12, .44, .88), .040, PALE); [beam((-1.12, y * .40, .30), (-1.12, y * .40, .92), .036) for y in (1, -1)]      # the bar behind and the cross beam: here the men push
        half = lambda q: (.60 * math.copysign(abs(math.sin(q)) ** .80, math.sin(q)), EAVE - .08 + (TOP - EAVE + .08) * max(0, math.cos(q)) ** .74)      # half a turn from eave to eave: a bow, a little pointed on top
        arch = lambda x, g=0, n=30: [Vector((x, (1 + g) * y, z + g * .5)) for y, z in (half(R(-90 + 180 * k / n)) for k in range(n + 1))]
        beam((-1.06, 0, TOP - .06), (1.06, 0, TOP - .06), .044, PALE)
        for x in (-1.13, -.92, 0, .92, 1.13): B.tube([p + Vector((0, 0, -.022)) for p in arch(x)], .030, hue('#c39a52'), 7)
        for y, z in (half(R(a)) for a in (-62, -34, 34, 62)): B.tube([(-1.10, y, z - .02), (1.10, y, z - .02)], .020, hue('#b48a45'), 6)
        # the cover: a lining of dark skins, whole hides with their leg flaps thrown over it, one upon the other, tied down by a band of cloth in the middle and at both ends
        import random; rn = random.Random(5); tone = [hue(h) for h in ('#6a4631', '#85593c', '#4e3426', '#9a7350', '#3f2c22', '#75503a')]
        def on_roof(x, s, lift):      # s: from the ridge down, 1 at the eaves; beyond that it hangs
            q = max(-1, min(1, s)); y, z = half(R(90 * q)); n = Vector((0, y / .60, max(.10, math.cos(R(90 * q))))).normalized(); sag = .022 * abs(math.sin(math.pi * x / .92)) * (1 - .6 * abs(q)); p = Vector((x, y, z)) + n * (lift - sag); p.z -= .75 * max(0, abs(s) - 1); return p
        K = Kit(); xs = np.linspace(-1.15, 1.15, 47); K.rows([[on_roof(x, s, .010) for s in np.linspace(-1.02, 1.02, 41)] for x in xs], [[hue('#4a3326')] * 41] * 47, closed=False)
        place = [(x, e * .78, 0) for e in (1, -1) for x in (-.86, -.30, .30, .86)] + [(x, e * .34, 1) for e in (1, -1) for x in (-.62, .0, .62)] + [(x, 0, 2) for x in (-.88, .42, .92, -.36)]
        for j, (x0, s0, lay) in enumerate(place):
            col = tone[(j * 5 + lay) % 6]; e = 1 if s0 > 0 else -1 if s0 < 0 else rn.choice((1, -1)); turn = rn.uniform(-.25, .25); x0 += rn.uniform(-.05, .05); a_, b_ = .43 + rn.uniform(-.03, .04), .285 + rn.uniform(-.02, .03); m = 56; rows, cols = [], []
            for i in range(11):
                f = i / 10; r_, c_ = [], []
                for k in range(m):
                    g = PI2 * k / m; bump = sum(h * math.exp(-(((g - q + math.pi) % PI2 - math.pi) / w) ** 2) for q, h, w in ((.62, .42, .17), (-.62, .42, .17), (math.pi - .60, .38, .17), (math.pi + .60, .38, .17), (0, .20, .22))); w = f * (1 + bump * f ** 3 + .03 * math.sin(7 * g + j))
                    u, v = a_ * w * math.cos(g), b_ * w * math.sin(g); s = s0 + e * (u * math.cos(turn) - v * math.sin(turn)) * 1.02; x = max(-1.16, min(1.16, x0 + u * math.sin(turn) + v * math.cos(turn))); lift = .020 + .014 * lay + .005 * (j % 3) + .016 * (1 - f ** 4) + .006 * math.sin(9 * g + j) * f
                    r_.append(on_roof(x, s, lift)); back = math.exp(-(v / .055) ** 2); fur = .90 + .20 * ((k * 7 + i * 3 + j) % 5) / 4; c_.append(hue('#b99670') if i == 10 else col * fur * (1 - .42 * back) * (1.0 if f < .8 else 1.12))
                rows.append(r_); cols.append(c_)
            K.rows(rows, cols)
        def band(x0, x1, lift):
            xs = np.linspace(x0, x1, 9); K.rows([[on_roof(x, s, lift) for s in np.linspace(-1.10, 1.10, 45)] for x in xs], [[D['gold'] if i in (0, 8) else D['team']] * 45 for i in range(9)], closed=False)
        band(-.150, .150, .088); band(-1.175, -1.075, .070); band(1.075, 1.175, .070); K.make(CLOTH, c)
        for y in (1, -1):      # thongs that hold the hides to the rail
            for x in (-.80, -.55, -.28, .30, .55, .82): B.tube([on_roof(x, y * .97, .06), Vector((x + .02, y * .50, EAVE - .05))], .010, ROPE, 5)
        for s in (1, -1):      # a short curtain of hide strips in the gable, before and behind
            for k in range(9): y = -.40 + .10 * k; z = half(math.asin(min(1, abs(y) / .60) ** 1.25))[1] - .05; L = .20 + .05 * (k % 3); B.rows([[Vector((s * (1.12 + .02 * j), y + a * .046, z - L * j / 2)) for a in (-1, 1)] for j in range(3)], [[tone[(k * 2 + j) % 6]] * 2 for j in range(3)], closed=False)
        W.make(TIMBER, c); B.make(CLOTH, c); self.wheels = [wheel(c, (x, y * .575, AXLE), AXLE, y) for x in (-.75, .75) for y in (1, -1)]
        t = self.trunk = joint(self.root); W, B, M = Kit(), Kit(), Kit(); W.tube([(-1.05, 0, 0), (-.2, .008, .006), (.6, -.006, .0), (1.36, 0, 0)], [.092, .104, .108, .104], hue('#8a5f3a'), 14); W.lathe((-1.05, 0, 0), (-1, 0, 0), [(0, .092, PALE), (.006, .060, WOOD), (.008, .001, PALE)], 14)
        for x in (-.86, -.50, .50, .86, 1.12): B.tube([(x - .045, 0, 0), (x + .045, 0, 0)], .118, D['team'] if x in (1.12, -.86) else ROPE, 12)
        M.lathe((1.24, 0, 0), (1, 0, 0), [(0, .116, IRON), (.02, .132, IRON * 1.2), (.05, .132, IRON), (.055, .118, IRON * .7), (.20, .122, IRON * 1.1), (.21, .145, D['gold']), (.25, .145, D['gold']), (.26, .126, IRON * .7), (.30, .150, IRON * 1.15), (.36, .158, IRON * .9), (.41, .140, IRON * 1.1), (.425, .125, IRON * .5), (.44, .125, IRON * 1.2), (.47, .105, IRON), (.475, .001, IRON)], 8)      # the head: a cap of iron with a blunt, swollen end
        for k in range(6): a = PI2 * k / 6; M.ball((1.36, .124 * math.cos(a), .124 * math.sin(a)), .018, D['bronze'], 7)
        W.make(TIMBER, t); B.make(CLOTH, t); M.make(('#ffffff', .42, .35), t); self.rope = None

    def ropes(self, s, lift):
        if self.rope: bpy.data.objects.remove(self.rope)
        K = Kit()
        for x in (-.50, .50):
            for y in (1, -1): K.tube([(x, y * .05, TOP - .10), (x + s, y * .108, HANG + lift)], .016, ROPE, 6)
        self.rope = K.make(CLOTH, self.root)

    def pose(self, anim, i, n, d):
        F = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.root.matrix_basis = F; s = SWING[i] if anim == 'attack' else 0; lift = .35 * s * s; self.trunk.location = (s, 0, HANG + lift); self.trunk.rotation_euler = (0, 0, 0); self.ropes(s, lift)
        for w in self.wheels: w.rotation_euler = (0, R(240 * i / 8) if anim == 'walk' else 0, 0)
        self.car.location.x = .012 * (i in (3, 4)) if anim == 'attack' else 0; steps = pe.walk(8); feet = dict(foot=1, tL=6, tR=20)
        for j, (k, J) in enumerate(self.men.items()):
            x, y = MEN[k]; side = j > 1; inn = 1 if y < 0 else -1; hold = dict(armR=1, armL=1, vR=(-.4, -1, -.7), vL=(-.4, 1, -.7), oR=(.33, -.115, .82), oL=(.33, .115, .82))
            if anim == 'walk': p = {**steps[(i + 3 * j) % 8], **hold, 'sp': 27, 'head': -16}
            elif anim == 'attack':      # they swing the trunk with the hauling ropes: back with bent knees, then the whole body goes with it
                q = s / .32; p = P(**feet, **{**hold, 'oR': (.30 + .10 * q, -.10, .84 + .04 * q), 'oL': (.30 + .10 * q, .12, .86 + .04 * q)}, sp=14 + 18 * q, dz=.10 - .03 * q, head=-8, gL=(.20, .09, 0), gR=(-.22, -.09, 0), fR=16 + 12 * q)
            else: p = P(**{**STAND, 'sp': 9 if side else 14, 'head': -6, 'hy': (10, -14, 16, -8)[j]}, **hold)
            pe.apply(J, p, d, 'walk' if anim == 'walk' else 'idle', i, 'none'); q = F @ Vector((x, y, 0))
            for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
        bpy.context.view_layer.update()


# ------------------------------------------------------------------ the caravan cart
def caravan():
    base = pratap.cartmaker()
    class Caravan(base):
        def build(self):
            c = self.car = joint(self.root, (-.52, 0, .49)); W, K = Kit(), Kit(); wood = np.array(D['wood']); self.wheels = [wheel(c, (0, y * .43, 0), .49, y, 9, .034) for y in (1, -1)]; W.lathe((0, -.40, 0), (0, 1, 0), [(0, .036, wood), (.80, .036, wood)], 8)
            for k in range(6): self.slab(W, (-.78, .60), -.29 + .116 * k, .108, .07, .035, (hue('#a87242'), hue('#95613a'), hue('#b37d4a'))[k % 3])
            for y in (1, -1):
                W.tube([(-.76, y * .20, .05), (.45, y * .17, .05), (.90, 0, -.01)], .032, wood, 7)
                for x in (-.74, -.36, .02, .56): W.tube([(x, y * .34, .06), (x, y * .38, .34)], .022, wood, 6)
                for z in (.20, .32): W.tube([(-.78, y * (.34 + .04 * z / .3), z), (.60, y * (.34 + .04 * z / .3), z)], .019, hue('#b37d4a'), 6)
            self.prop = joint(self.root); Q = Kit()
            for y in (1, -1): Q.tube([(.32, y * .16, 0), (.30, y * .01, .40), (.30, -y * .06, .52)], .018, wood, 6)
            Q.make(TIMBER, self.prop)
            # the hood: cane matting bent over hoops, open before and behind, a band of cloth over it
            bow = lambda a, g=0: ((.40 + g) * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)), .30 + (.66 + g) * math.sin(a) ** .80 if math.sin(a) > 1e-6 else .30); nx, na = 40, 44; rows, cols = [], []
            for i in range(nx + 1):
                x = -.84 + .86 * i / nx; f = i / nx; r_, c_ = [], []
                for k in range(na + 1):
                    y, z = bow(math.pi * k / na, .010 * ((i // 2 + k // 2) % 2)); r_.append(Vector((x - .05 * math.sin(math.pi * k / na) * (1 - 2 * f), y, z + .02 * (2 * f - 1) ** 2)))
                    c_.append(D['gold'] if i in (0, 1, nx - 1, nx) or i in (14, 26) else D['team'] * (1 if k % 5 else .8) if 14 < i < 26 else hue('#b8945a') if (i // 2 + k // 2) % 2 else hue('#8a6534'))
                rows.append(r_); cols.append(c_)
            K.rows(rows, cols, closed=False)
            for x in (-.86, -.42, .03): W.tube([(x, *bow(math.pi * k / 24, -.012)) for k in range(25)], .017, hue('#8a5c2c'), 6)
            self.bale = lambda at_, size, col, turn=0: self._bale(c, at_, size, col, turn)
            for at_, size, col, turn in (((-.42, 0, .30), (.30, .31, .21), '#c9a878', 0), ((-.44, 0, .66), (.26, .24, .13), '#9c3b26', 0), ((.20, .165, .205), (.17, .155, .120), '#31508a', 3), ((.20, -.165, .205), (.17, .155, .120), '#c98a2e', -4), ((.17, .0, .430), (.150, .24, .105), '#a5382a', 2)): self.bale(at_, size, col, turn)
            for k, (y, col) in enumerate(((-.10, '#3f8a86'), (.02, '#e8dcc0'), (.12, '#d9912e'))):      # rolls of cloth laid across the top
                K.lathe((.17 - .085 + .085 * k, -.25 + .02 * k, .575), (0, 1, 0), [(0, .001, hue(col) * .6), (0, .046, hue(col)), (.06, .046, hue(col)), (.065, .048, hue('#f2e2b8')), (.09, .048, hue('#f2e2b8')), (.095, .046, hue(col)), (.40, .046, hue(col)), (.42, .046, hue('#f2e2b8')), (.46, .046, hue(col)), (.46, .001, hue(col) * .6)], 10)
            import random; rn = random.Random(3)
            for k in range(60): x, y = rn.uniform(.38, .60), rn.uniform(-.30, .30); K.tube([(x, y, .11), (x + rn.uniform(-.07, .07), y + rn.uniform(-.06, .06), rn.uniform(.14, .24))], .006, hue(rn.choice(('#e0bd62', '#c9a044', '#f0d58a'))), 4)
            W.make(TIMBER, c); K.make(CLOTH, c)
            for x, y, s, col in ((.48, -.20, 1.0, '#b5592f'), (.49, .03, 1.10, '#c46a3a'), (.48, .235, .92, '#8f4426'), (-.89, -.14, .82, '#b5592f'), (-.89, .13, .86, '#4a3a34')): self.jar(c, (x, y, .10 if x > 0 else .11), s, col)
            S = Kit(); self.slab(S, (-1.02, -.78), 0, .62, .075, .035, hue('#95613a')); [S.tube([(-1.01, -.29, z), (-1.01, .29, z)], .014, wood, 6) for z in (.20, .30)]; [S.tube([(-1.01, y, .08), (-1.01, y, .32)], .016, wood, 6) for y in (-.29, 0, .29)]; S.make(TIMBER, c)      # a small rack behind, where two jars stand

        def _bale(self, c, at_, size, col, turn):
            """Cloth sewn into a wrapping and corded crosswise."""
            j = joint(c, at_); j.rotation_euler = (0, 0, R(turn)); a, b, h = size; m = mat(col, .95, noise=.14, scale=12); rope = mat('#ead7a4', .95)
            loft([(-h, a * .84, b * .84), (-h * .78, a * .98, b * .98), (0, a * 1.02, b * 1.02), (h * .78, a * .98, b * .98), (h, a * .82, b * .82)], m, j, sq=4.2, seg=32, sub=4)
            ring = lambda u, w: [(u * math.copysign(abs(math.cos(q)) ** .5, math.cos(q)), w * math.copysign(abs(math.sin(q)) ** .5, math.sin(q))) for q in (PI2 * k / 28 for k in range(28))]
            for e in (-.45, .45): tube([(a * e, y, z) for y, z in ring(b * 1.04, h * 1.04)], .0125, rope, j, closed=True, seg=6); tube([(x, b * e, z) for x, z in ring(a * 1.04, h * 1.04)], .0125, rope, j, closed=True, seg=6)

        def jar(self, c, at_, s, col):
            m = mat(col, .6, noise=.14, scale=9); loft([(0, .045 * s, .045 * s), (.05 * s, .098 * s, .098 * s), (.13 * s, .118 * s, .118 * s), (.21 * s, .088 * s, .088 * s), (.25 * s, .046 * s, .046 * s), (.275 * s, .050 * s, .050 * s), (.292 * s, .066 * s, .066 * s)], m, c, loc=at_, seg=20, sub=3)
            ball(.056 * s, mat('#ead9b4', .9), c, (at_[0], at_[1], at_[2] + .292 * s), (1, 1, .55), seg=12); tube([(at_[0] + .056 * s * math.cos(q), at_[1] + .056 * s * math.sin(q), at_[2] + .272 * s) for q in (PI2 * k / 14 for k in range(14))], .009, mat(TEAM, .8), c, closed=True, seg=6)

        def pose(self, anim, i, n, d):
            if anim != 'run':
                for o in self.car.children_recursive: o.hide_render = False
                return super().pose(anim, i, n, d)
            import beasts; from moves_gun import OX      # unhitched: the pair trots off side by side, no yoke, their cloths still on
            self.root.matrix_basis = Matrix.Rotation(R(-45 * d), 4, 'Z')
            for g in (self.car, self.prop): [setattr(o, 'hide_render', True) for o in g.children_recursive]
            for o in self.oxen.children_recursive: o.hide_render = False
            for o in self.yoke.children_recursive: o.hide_render = True
            if not hasattr(self, 'trot'): self.trot = beasts.moves_beasts.cattle_gait('trot')
            for b, x, y, late in zip(self.team, (.30, -.22), (.42, -.42), (0, .37)): b.pose(beasts.pose_of(b.B, (self.trot, (i / n + late) % 1), 0), 0, OX['size']); b.root.location = (x, y, 0)
            bpy.context.view_layer.update()
    return Caravan


SETUP = dict(ram=([('idle', 1), ('walk', 8), ('attack', 8)], {'attack': 1.6}, .76, (400, 360, 190, 235), lambda kind: Ram()), caravan=([('idle', 1), ('walk', 8), ('left', 1), ('run', 8)], {}, .78, (360, 320, 175, 200), lambda kind: caravan()()))
sets, times, size_, room, make_ = SETUP[WHO_]
px.SETS[WHO_] = [(n, c, '', None) for n, c in sets]; px.TIMES[WHO_] = times; px.TWIN[WHO_] = {}; px.MOUNTED = (*px.MOUNTED, WHO_); px.Mounted = make_; px.SIZE = size_; px.SW, px.SH, px.SAX, px.SAY = core.fit(*room)

if __name__ == '__main__':
    if SHEET:
        entry = {}; px.SPR = OUT; px.manifest = lambda edit: edit({'units': entry}); import sheets; sheets.SPR = OUT
        px.assemble(WHO_); json.dump({'group': 'units', 'entry': entry[WHO_]}, open(os.path.join(OUT, WHO_ + '.json'), 'w'))
    else: px.render_dir(WHO_, int(JOB[1]))
    if os.path.exists(px.TMP): os.remove(px.TMP)
    print('done', ':'.join(JOB))
