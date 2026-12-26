"""Four loads moved by men and by no beast: three of the Chola campaigns, about 1020 to 1025, and one of the siege of Vellore, 1677 to 1678.

    python3 tools/blender/carts2.py <outdir> <unit>:<dir>            one direction (0-7), every picture; <unit> is jarcart, wargate_rollers, jinjicart or graincart
    python3 tools/blender/carts2.py <outdir> <unit>:<dir>:0,3,9      a few pictures only
    python3 tools/blender/carts2.py <outdir> sheet:<unit>            all eight directions into the game's sheet and its list (assets/sprites)
    python3 tools/blender/carts2.py <outdir> look:<unit>[:<pictures>] what is rendered so far, enlarged and at the size of the game (<outdir>/look_<unit>.png)
    python3 tools/blender/carts2.py <outdir> proof:<unit>            docs/figures/<unit>.png from the installed sheet, beside units that are in the game

jarcart: the Cart with the Jar. One plain large jar of earthenware for the water of the Ganges, bedded in straw and roped on a two-wheeled cart. Two men pull, one outside each
  shaft, two push at the rail behind. Bare chests, short white waist cloths, white head cloths, no arms.
wargate_rollers: the War Gate on Rollers. The gate of the kings of Srivijaya taken down: its two posts and its beam laid side by side on a sledge, the board of gilded leaves on
  top of them, all lashed with slanting ropes; the sledge runs over logs. Four soldiers without arms haul on two ropes.
jinjicart: the Cart from Jinji, for the camp of Chhatrapati Shivaji Maharaj's men before Vellore. The same two-wheeled cart with rice in sacks, dressed stone and round wood (that is
  what the game says it brings), a rolled blanket in the owner's colour on top. Four men of the camp without arms, small turbans, waist cloths to the knee. All of it is our own guess.
graincart: the Grain Cart that follows the jar on the march to the Ganges. The same cart with a long woven basket heaped with unhusked rice, a small basket as a measure in the heap, a cloth in the
  owner's colour over the front end. Four men as with the jar, head cloths of ochre. All of it is ours.
Sets as powderload (guns2.py): idle, walk (8), and 'left' = 'die' = the load standing alone, whole, nobody hurt.

What is known and what is ours. We could not open any book or page while this was made.
Known: Rajendra Chola's army went north to the Ganges about 1023 and its water was brought home to his new capital; about 1025 his fleet raided Srivijaya, and his inscription
  names a jewelled war gate among what was taken there. Ours: everything about the looks of both loads, the cart, the sledge and the number and dress of the men.
"""
import sys, os, json, random, math
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); UNIT = JOB[1] if JOB[0] in ('sheet', 'look', 'proof') else JOB[0]
if JOB[0] == 'proof': sys.argv[2] = 'look:' + UNIT
import guns2 as g2      # sets the scene of the works for a unit of several men (it reads the command line itself and leaves 'cannon:0' there)
import pixel_art as px, core, people as pe, gunpowder as gu, moves_gun as mg
from core import *
from horse import DYE as D, Kit, METAL, TIMBER, CLOTH
from people import edged, walk, NW, GLD, CRM
from guns2 import K_, spoked, STRIDE, WHITE, PI2

UNITS = ('jarcart', 'wargate_rollers', 'jinjicart', 'graincart')
# ------------------------------------------------------------------ the men
_plain = lambda skin, **k: {**dict(skin=skin, torso='bare', hip=edged(WHITE, (.014, TEAM)), dhoti=edged(WHITE, (.010, '#c9b27a')), pleat=(WHITE, '#cdbf9e'), hem=.190, beard=None, tache='thin', hat='pagri', cloth='#efe6cf', plain=True,
                                   trim='#c9b27a', barefoot=True), **k}
_guard = lambda skin, **k: {**pe.GEAR['cholaguard'], 'skin': skin, **k}
_camp = lambda skin, cloth, **k: _plain(skin, **{**dict(hem=.170, tache='up', cloth=cloth, hip=edged(TEAM, (.014, WHITE))), **k})      # a man of a Maratha camp
WEAR = dict(jarcart=dict(p1=_plain('#7e4a2a'), p2=_plain('#8a5530', tache='up'), b1=_plain('#70411f', tache='none'), b2=_plain('#85502c')),
            jinjicart=dict(p1=_camp('#8a5530', '#c9482a'), p2=_camp('#7e4a2a', '#efe6cf', tache='thin'), b1=_camp('#935a34', '#efe6cf', beard='short'), b2=_camp('#85502c', '#d8952c')),
            graincart=dict(p1=_plain('#85502c', cloth='#c98a2c'), p2=_plain('#70411f', cloth='#c98a2c', tache='none'), b1=_plain('#8a5530', cloth='#c98a2c', tache='up'), b2=_plain('#7a4727', cloth='#c98a2c')),
            wargate_rollers=dict(h1=_guard('#8f5630'), h2=_guard('#7e4a2a', beads=False), h3=_guard('#85502c', tache='up'), h4=_guard('#935a34', beads=False, tache='none')))
for _u, _w in WEAR.items():
    for _k, _g in _w.items(): n_ = _u + '_' + _k; pe.GEAR[n_] = _g; pe.KIN[n_] = 'loader'; pe.OWN = (*pe.OWN, n_); gu.ARMS[n_] = gu.ARMS['loader']      # as the men of guns2: what a loader carries is never shown here


def beam(K, a, b, w, h, col, ends=None):
    """A squared timber from a to b (the middle of its ends), w wide and h high."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0, 0, 1))); s = (s if s.length > 1e-6 else Vector((0, 1, 0))).normalized(); u = s.cross(d)
    sec = lambda p: [p + s * (w / 2 * i) + u * (h / 2 * j) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; i0 = len(K.v); K.rows([sec(a), sec(b)], [col, col]); e = col * .8 if ends is None else ends
    for q, p in enumerate((a, b)): k = len(K.v); K.v += sec(p); K.c += [e] * 4; K.f.append((k, k + 1, k + 2, k + 3) if q else (k + 3, k + 2, k + 1, k))


class Load:
    """What the two have in common: a body that is drawn or hauled along +X, men who walk with a hand on it, and the picture of it standing alone."""
    pace = .75; men = ()      # (name, x, y, how late in the step, lean, {'L' or 'R': where the hand holds, in the body's own measure}, where he looks when he stands)

    def __init__(self, kind=None):
        self.J = {m[0]: pe.soldier(self.unit + '_' + m[0], True) for m in self.men}; self.root = joint(); self.build()

    def moving(self, go, i, alone): pass

    def pose(self, anim, i, n, d):
        F = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.root.matrix_basis = F; alone = anim in ('left', 'die'); go = anim == 'walk'; k = self.pace / STRIDE; face = F.to_3x3()
        self.moving(go, i, alone); bpy.context.view_layer.update(); M = self.car.matrix_world
        for who, x, y, late, lean, grip, hy in self.men:
            J = self.J[who]
            if go: p = dict(walk(NW)[(i + late) % NW]); p.update(gL=(p['gL'][0] * k, .060, p['gL'][2] * .8), gR=(p['gR'][0] * k, -.060, p['gR'][2] * .8), sy=p['sy'] * .4, py=p['py'] * .6, sp=lean, dz=.02, head=-6 - lean * .3)
            else: p = mg.C_(sp=lean * .35, hy=hy, head=-2)
            pe.apply(J, p, d, anim, i, ''); q = F @ Vector((x, y, 0))
            for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
            bpy.context.view_layer.update()
            for sd, g in grip.items(): pe.reach(J, sd, M @ Vector(g), face @ Vector((-.5, 1 if sd == 'L' else -1, -.5)))
            for o in (*J['meshes'], J['pool'], *J['pool'].children): o.hide_render = alone
            for g in (J['loose'], *J['items'].values()):      # nobody carries anything
                for o in (g, *g.children_recursive): o.hide_render = True
        bpy.context.view_layer.update()


# ------------------------------------------------------------------ the cart with the jar
class JarCart(Load):
    unit = 'jarcart'; RW, wy, turn = .40, .45, 108; pace = PI2 * RW * turn / 360; SH = (1.14, .275, .30)      # where a puller holds his shaft
    men = (('p1', 1.10, .50, 0, 17, {'R': (1.16, .275, .305)}, 16), ('p2', 1.10, -.50, 4, 17, {'L': (1.16, -.275, .305)}, -20),
           ('b1', -1.03, .21, 2, 24, {'L': (-.63, .30, .40), 'R': (-.63, .12, .40)}, 10), ('b2', -1.03, -.21, 6, 24, {'L': (-.63, -.12, .40), 'R': (-.63, -.30, .40)}, -14))

    def frame(self):
        """The bare cart: wheels, bed, rails, shafts, and the two props it stands on when it is left."""
        RW, wy = self.RW, self.wy; c = self.car = joint(self.root, (0, 0, RW)); W = Kit(); wood, pale, iron = K_('#6e4424'), K_('#94683a'), K_('#3d4247')
        self.wheels = [spoked(c, y, wy, RW, 10, lambda k: wood * (1.08 if (k // 9) % 2 else .92), K_('#4a4e52'), lambda k: pale, wood * .9, iron * 1.3) for y in (1, -1)]
        W.lathe((0, -(wy + .06), 0), (0, 1, 0), [(0, .036, wood), (2 * wy + .12, .036, wood)], 8)
        for k in range(6): y = -.30 + .12 * k; beam(W, (-.58, y, .075), (.58, y, .075), .112, .036, (pale, pale * .85, pale * 1.1)[k % 3])      # the bed
        for y in (1, -1):
            W.tube([(-.58, y * .30, .045), (.58, y * .30, .045), (.95, y * .285, .16), (1.42, y * .275, .30)], .028, wood, 7)      # frame and shaft in one pole
            for x in (-.50, -.17, .17, .50): W.tube([(x, y * .33, .06), (x, y * .365, .27)], .018, wood, 6)      # four stakes, one rail: a fence, no single post under a bar
            W.tube([(-.56, y * .365, .26), (.56, y * .365, .26)], .018, pale, 6); W.tube([(-.58, y * .27, .06), (-.63, y * .27, .42)], .021, wood, 6)
        W.tube([(1.41, .275, .30), (1.41, -.275, .30)], .023, pale, 7); W.tube([(-.63, .34, .40), (-.63, -.34, .40)], .022, pale, 7); W.make(TIMBER, c); self.prop = joint(c); Q = Kit()
        for y in (1, -1): Q.tube([(1.10, y * .28, .20), (1.17, y * .30, -RW)], .021, wood, 6)
        Q.make(TIMBER, self.prop); return c

    def build(self):
        c = self.frame(); Cc, S = Kit(), Kit(); rnd_ = random.Random(7)
        # straw under and round the foot of the jar
        straw = [K_(h) for h in ('#a8893c', '#96782f', '#b99a4a', '#8a6c2a')]; z0 = .095
        for k in range(150):
            a = rnd_.uniform(0, PI2); r = rnd_.uniform(.10, .40) * (1 if k % 3 else .8); z = z0 + .02 + rnd_.uniform(0, .20) * (1.3 - r / .40) * (r > .22); p = Vector((r * math.cos(a) * 1.15, r * math.sin(a) * .80, z)); t = a + PI2 / 4 + rnd_.uniform(-.7, .7); L = rnd_.uniform(.10, .20)
            q = p + Vector((math.cos(t) * L, math.sin(t) * L, rnd_.uniform(-.03, .05)));
            if abs(q.y) < .34 and abs(q.x) < .57: S.tube([p, (p + q) / 2 + Vector((0, 0, .01)), q], .0085, rnd_.choice(straw), 4)
        S.lathe((0, 0, z0), (0, 0, 1), [(0, .40, straw[1]), (.05, .42, straw[0]), (.11, .40, straw[2]), (.17, .355, straw[1]), (.20, .30, straw[3])], 18); S.make(CLOTH, c)
        # the jar: plain earthenware, two scored lines on the shoulder, a thick rolled lip; a cloth tied over the mouth
        clay, dark, lightc = K_('#8a4a2a'), K_('#6b3820'), K_('#9a5832'); j0 = z0 + .03; Jk = Kit()
        prof = [(0, .001, dark), (0, .13, dark), (.05, .20, clay), (.14, .275, clay), (.26, .325, clay), (.36, .34, lightc), (.44, .33, lightc), (.50, .305, clay), (.515, .30, dark), (.525, .297, clay), (.545, .28, clay), (.555, .273, dark), (.565, .268, clay),
                (.62, .215, clay), (.67, .16, clay), (.70, .135, dark), (.73, .135, clay), (.755, .165, clay), (.775, .178, lightc), (.79, .165, clay), (.79, .001, dark)]
        Jk.lathe((0, 0, j0), (0, 0, 1), prof, 22); Jk.make(('#ffffff', .75), c); top = j0 + .79
        Cc.lathe((0, 0, top - .075), (0, 0, 1), [(0, .150, D['team'] * .8), (.03, .186, D['team']), (.075, .176, D['team']), (.092, .11, D['team'] * 1.1), (.098, .001, D['team'] * 1.1)], 16)
        ring = lambda r, z, n=20, a0=0.: [(r * math.cos(a0 + PI2 * k / n), r * math.sin(a0 + PI2 * k / n), z) for k in range(n)]; rope = D['cream'] * .62
        Cc.tube(ring(.146, top - .075), .012, rope, 5, closed=True); Cc.tube(ring(.318, j0 + .49), .013, rope, 5, closed=True)
        for k in range(6):      # from the neck to the shoulder all slanting one way round, so that no two cross
            a = PI2 * k / 6; Cc.tube([(.150 * math.cos(a), .150 * math.sin(a), top - .08), (.24 * math.cos(a + .30), .24 * math.sin(a + .30), j0 + .615), (.322 * math.cos(a + .55), .322 * math.sin(a + .55), j0 + .49)], .010, rope, 5)
        for y in (1, -1):      # from the shoulder down to the rails, three a side, slanting the same way
            for x in (-.34, -.02, .30): a = math.atan2(y * .27, x - .10); Cc.tube([(.322 * math.cos(a), .322 * math.sin(a), j0 + .49), ((x + .10) * .5 + x * .5, y * .355, j0 + .30), (x + .14, y * .365, .27)], .010, rope, 5)
        Cc.make(CLOTH, c)

    def moving(self, go, i, alone):
        s = math.sin(4 * math.pi * i / 8) if go else 0; self.car.rotation_euler = (0, R(.7 * s), 0)
        for w in self.wheels: w.rotation_euler = (0, R(self.turn * i / 8) if go else R(12), 0)
        for o in self.prop.children_recursive: o.hide_render = not alone


class JinjiCart(JarCart):
    unit = 'jinjicart'

    def build(self):
        c = self.frame(); W, G, Cc = Kit(), Kit(), Kit(); z0 = .095; rnd_ = random.Random(3)
        bark = [K_(h) for h in ('#6b4a2e', '#7a5636', '#5e4028')]; cut = K_('#d0a468')      # round wood along the left side, the sawn ends pale
        for k, (y, z, e) in enumerate(((.255, .055, .00), (.150, .055, .05), (.050, .055, -.04), (.205, .148, .03), (.100, .148, -.03))):
            x0, x1, q = -.66 + e, .62 + e, bark[k % 3]; W.lathe((x0, y, z0 + z), (1, 0, 0), [(0, .001, cut), (0, .042, cut), (.003, .052, q), ((x1 - x0) / 2, .056, q * 1.1), (x1 - x0 - .003, .050, q), (x1 - x0, .040, cut), (x1 - x0, .001, cut)], 10)
        W.make(TIMBER, c); grey = [K_(h) for h in ('#a39d92', '#b3ac9e', '#938d84')]      # dressed stone in front on the right
        for k, (x, y, z) in enumerate(((.40, -.20, 0), (.16, -.20, 0), (.40, -.06, .0), (.38, -.18, .135), (.15, -.17, .135))): t = rnd_.uniform(-.01, .01); beam(G, (x - .11, y - t, z0 + z + .066), (x + .11, y + t, z0 + z + .066), .165, .128, grey[k % 3])
        G.make(('#ffffff', .9), c); jute = [K_(h) for h in ('#cdb27c', '#bfa26a', '#d8c08e')]; tie = K_('#7a5a30')      # rice in sacks, stacked behind, each tied at the end that looks back
        for k, (x, y, z, a, t) in enumerate(((-.30, -.17, .10, 0, .24), (-.32, .15, .30, 4, .24), (-.30, -.16, .29, -5, .24), (.16, .13, .30, 3, .24), (-.20, -.01, .46, 2, .25))):
            u = Vector((-math.cos(R(a)), math.sin(R(a)), 0)); q = jute[k % 3]
            W2 = Kit(); W2.lathe((0, 0, 0), (0, 0, 1), [(-t, .001, q), (-t, .06, q), (-t + .03, .125, q), (-t * .4, .150, q), (t * .3, .152, q), (t * .75, .120, q), (t * .95, .045, tie), (t * 1.04, .040, tie), (t * 1.22, .075, q * .9), (t * 1.22, .001, q * .7)], 14)
            j = joint(c, (x, y, z0 + z)); j.rotation_euler = u.to_track_quat('Z', 'Y').to_euler(); W2.make(CLOTH, j); j.scale = (1, 1, 1)
        rope = D['cream'] * .62; T = D['team']      # a blanket rolled up across the front of the sacks
        Cc.lathe((.18, -.30, z0 + .50), (0, 1, 0), [(0, .001, T * .7), (0, .070, T * .8), (.01, .082, T), (.59, .082, T), (.60, .070, T * .8), (.60, .001, T * .7)], 14)
        for y in (-.17, .17): Cc.tube([(.18 + .088 * math.cos(a), y, z0 + .50 + .088 * math.sin(a)) for a in (PI2 * k / 14 for k in range(14))], .010, rope, 5, closed=True)
        for x in (-.44, -.10): Cc.tube([(x, -.365, .27), (x + .03, -.33, z0 + .32), (x + .07, -.17, z0 + .60 if x > -.2 else z0 + .59), (x + .11, .15, z0 + .61 if x > -.2 else z0 + .60), (x + .15, .32, z0 + .36), (x + .18, .365, .27)], .011, rope, 5)      # two ropes over all, slanting the same way
        Cc.make(CLOTH, c)


class GrainCart(JarCart):
    unit = 'graincart'

    def build(self):
        c = self.frame(); B, G, Cc = Kit(), Kit(), Kit(); z0, h = .095, .40; cane = [K_(q) for q in ('#8a6430', '#b48c4c', '#775326')]; N = 56; M = 7
        def wall(a, t, out=0.):      # a long basket, a little wider above; its corners are round
            e = .46; ca, sa = math.cos(a), math.sin(a); return Vector(((.50 + .05 * t + out) * math.copysign(abs(ca) ** e, ca), (.265 + .055 * t + out) * math.copysign(abs(sa) ** e, sa), z0 + h * t))
        for j in range(M):      # woven: every other field stands out and is paler, one row against the next
            for k in range(N):
                o = (k + j) % 2; P = [wall(PI2 * (k + u) / N, (j + v) / M, .010 * o) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; i = len(B.v); B.v += P; B.c += [cane[1] * (1.05 if k % 4 == 1 else .95) if o else cane[(k // 2) % 2 * 2]] * 4; B.f.append((i, i + 1, i + 2, i + 3))
        for t, w in ((1.0, .024), (.97, .020), (.02, .020)): B.tube([wall(PI2 * k / 40, t, .012) for k in range(40)], w, cane[0], 6, closed=True)
        B.make(TIMBER, c); g = random.Random(4); rice = [K_(q) for q in ('#9c8354', '#91784a', '#a78e5f', '#8a7145')]; rows, cols = [], []
        for j in range(10):      # the heap of unhusked rice
            q = j / 9; ring = []
            for k in range(40): v = wall(PI2 * k / 40, 1, -.012); ring.append(Vector((v.x * (1 - q) + .06 * q * math.cos(k), v.y * (1 - q), z0 + h - .035 + .27 * math.sin(q * math.pi / 2) ** 1.15 + g.uniform(-.006, .006))))
            rows.append(ring); cols.append([rice[g.randrange(4)] for _ in ring])
        G.rows(rows, cols, closed=True)
        for k in range(420):      # single grains
            a, q = g.uniform(0, PI2), g.random() ** .5; v = wall(a, 1, -.02); z = z0 + h - .03 + .27 * math.sin((1 - q) * math.pi / 2) ** 1.15; G.ball((v.x * q, v.y * q, z + .004), .011, rice[g.randrange(4)] * g.uniform(.88, 1.12), 4)
        G.make(CLOTH, c); m = Vector((-.20, .02, z0 + h + .205)); D2 = Kit()      # the measure: a small basket half sunk in the heap; a cloth in the owner's colour over the front end
        D2.lathe(m, Vector((-.35, .25, 1)).normalized(), [(-.03, .075, cane[2]), (.03, .090, cane[1]), (.06, .097, cane[2]), (.09, .104, cane[1]), (.105, .108, cane[0]), (.100, .092, cane[2]), (.03, .070, cane[2]), (.03, .001, rice[0])], 16); D2.make(TIMBER, c)
        rs, cs = [], []
        for u in np.linspace(.25, .55, 7):      # the cloth lies on the heap and hangs over the rim
            line = []
            for q in np.linspace(-1, 1, 15):
                a = q * 1.0; v = wall(a, 1, .030); k = (u - .25) / .30; top = .66 + .34 * min(1, k * 1.5); z = z0 + h + .012 + .27 * math.sin(max(0, 1 - top) * math.pi / 2) ** 1.15 - max(0, k - .62) * .42; line.append(Vector((v.x * top, v.y * top, z + .008 * math.sin(q * 11))))
            rs.append(line); cs.append([D['gold'] if u > .53 else D['team']] * 15)
        Cc.rows(rs, cs, closed=False); rope = D['cream'] * .62
        for x in (-.40, .02): Cc.tube([(x, -.365, .27), (x + .02, -.345, z0 + h * .7), (x + .05, -.335, z0 + h + .02), (x + .10, -.16, z0 + h + .215), (x + .15, .16, z0 + h + .215), (x + .20, .335, z0 + h + .02), (x + .22, .345, z0 + h * .7), (x + .24, .365, .27)], .011, rope, 5)
        Cc.make(CLOTH, c)


# ------------------------------------------------------------------ the war gate on rollers
RED = [K_(h) for h in ('#6a2519', '#5c2015', '#76301f')]; GILT = K_('#d9a233'); GEMS = [K_(h) for h in ('#c8202e', '#18a060', '#2a56c8')]      # the timber, gold and stones of chola2.wargate


class WarGate(Load):
    unit = 'wargate_rollers'; pace = .80; GAP = pace / 2; X0 = -.52      # a roller under a sledge goes half as fast as the sledge; X0: the middle of the sledge
    men = (('h1', .98, .54, 0, 22, {'R': (.90, .40, .64)}, 12), ('h2', .98, -.54, 4, 22, {'L': (.90, -.40, .64)}, -12),
           ('h3', 1.50, .54, 6, 22, {'R': (1.42, .40, .65)}, 20), ('h4', 1.50, -.54, 2, 22, {'L': (1.42, -.40, .65)}, -24))

    def build(self):
        c = self.car = joint(self.root, (0, 0, 0)); W, G, Cc = Kit(), Kit(), Kit(); X0 = self.X0; wood, pale = K_('#6e4a2a'), K_('#8c6238'); bark = K_('#5a4530')
        self.rollers = []
        for k in range(6):      # the logs it runs on
            j = joint(c, (0, 0, .075)); Kr = Kit(); Kr.lathe((0, -.56, 0), (0, 1, 0), [(0, .001, pale * 1.2), (0, .070, pale * 1.2), (.004, .075, bark), (1.116, .075, bark * (1.1 if k % 2 else .9)), (1.12, .070, pale * 1.2), (1.12, .001, pale * 1.2)], 10); Kr.make(TIMBER, j); self.rollers.append(j)
        for y in (1, -1):      # two runners, turned up in front
            W.rows([[Vector((X0 + x, y * .36 + a * .055, z + b * .06)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, z in ((-1.12, .21), (.95, .21), (1.08, .25), (1.17, .33))], [[wood] * 4] * 4)
            beam(W, (X0 - 1.12, y * .36, .21), (X0 - 1.121, y * .36, .21), .11, .12, wood * .8); beam(W, (X0 + 1.17, y * .36, .33), (X0 + 1.171, y * .36, .33), .11, .12, wood * .8)
        for x in (-.90, -.45, 0, .45, .90): beam(W, (X0 + x, -.43, .30), (X0 + x, .43, .30), .10, .06, wood * .9)      # five bearers across them
        # the gate: post, beam, post, side by side; every one banded with gold and set with stones
        z1 = .33 + .095; L = 1.02
        for n_, y in enumerate((-.235, 0, .235)):
            beam(W, (X0 - L, y, z1), (X0 + L, y, z1), .19, .19, RED[n_], RED[n_] * .7)
            if y:
                for k, x in enumerate((-.80, -.27, .27, .80)):
                    beam(G, (X0 + x - .055, y, z1), (X0 + x + .055, y, z1), .206, .206, GILT)
                    for q, dy in enumerate((-.05, .05)): G.ball((X0 + x, y + dy, z1 + .105), .020, GEMS[(k + q + n_) % 3], 7)
                    G.ball((X0 + x, y - .105 * (1 if y < 0 else -1), z1), .022, GEMS[(k + n_ + 2) % 3], 7)
            else:
                beam(G, (X0 - L + .04, y, z1 + .097), (X0 + L - .04, y, z1 + .097), .10, .012, GILT)
        # the board of the gilded leaves lies on top, its leaves all pointing one way, a stone between each two
        z2 = z1 + .095 + .03; beam(W, (X0 - .98, 0, z2), (X0 + .98, 0, z2), .40, .06, RED[2], RED[2] * .7); zt = z2 + .034
        for e in (-1, 1): beam(G, (X0 - .98, e * .185, z2 + .002), (X0 + .98, e * .185, z2 + .002), .035, .066, GILT)
        leaf = [(0, 0), (.16, .38), (.40, .50), (.72, .34), (1, 0), (.72, -.34), (.40, -.50), (.16, -.38)]
        for k in range(7):
            x = X0 - .84 + .28 * k; P = [Vector((x + b * .17, -.14 + a * .25, zt + .012)) for a, b in leaf]; i0 = len(G.v); G.v += P + [p - Vector((0, 0, .014)) for p in P]; G.c += [GILT * (1.1 if k % 2 else .95)] * 16
            G.f += [tuple(range(i0, i0 + 8))] + [(i0 + q, i0 + 8 + q, i0 + 8 + (q + 1) % 8, i0 + (q + 1) % 8) for q in range(8)]; G.tube([(x, -.12, zt + .02), (x, .08, zt + .02)], .006, GILT * .6, 4)
            if k < 6: G.ball((x + .14, -.05, zt + .012), .026, GEMS[k % 3], 8); G.lathe((x + .14, -.05, zt - .004), (0, 0, 1), [(0, .040, GILT), (.012, .036, GILT), (.014, .026, GILT)], 10)
        W.make(TIMBER, c); G.make(('#ffffff', .30, .6), c)
        rope = D['cream'] * .62
        for x in (-.78, -.20, .38):      # lashed to the runners: three ropes, all slanting the same way over the load
            Cc.tube([(X0 + x, -.42, .25), (X0 + x + .04, -.345, z1 + .08), (X0 + x + .10, -.21, z2 + .045), (X0 + x + .30, .21, z2 + .045), (X0 + x + .36, .345, z1 + .08), (X0 + x + .40, .42, .25)], .013, rope, 5)
        rows, cols = [], []      # a cloth in the owner's colour bound over the ends that lead
        for q, x in enumerate(np.linspace(.76, 1.035, 6)):
            rows.append([Vector((X0 + x, yy, zz)) for yy, zz in ((-.345, z1 - .08), (-.345, z1 + .105), (-.215, z2 + .042), (.215, z2 + .042), (.345, z1 + .105), (.345, z1 - .08))]); cols.append([D['gold'] if q in (0, 1) else D['team']] * 6)
        Cc.rows(rows, cols, closed=False); k = len(Cc.v); Cc.v += rows[-1]; Cc.c += [D['team'] * .85] * 6; Cc.f.append(tuple(range(k, k + 6)))
        self.ropes = joint(c); Rp = Kit()
        for y in (1, -1):      # the two ropes they haul on, made fast round the turned-up end of each runner
            Rp.tube([(X0 + 1.13, y * .36, .30), (.76, y * .385, .50), (.90, y * .40, .625), (1.16, y * .40, .615), (1.42, y * .40, .635), (1.58, y * .40, .56), (1.66, y * .40, .40)], .013, rope, 5)
            Cc.tube([(X0 + 1.11 + .02 * q, y * .36 + a * .06, .285 + .03 * q + b * .065) for q in range(2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))][:4], .012, rope, 5, closed=True)
        Cc.make(CLOTH, c); Rp.make(CLOTH, self.ropes)
        self.slack = joint(c); Q = Kit()      # left alone: the ropes lie on the ground before it, side by side
        for y in (1, -1): Q.tube([(X0 + 1.13, y * .36, .30), (X0 + 1.22, y * .36, .06), (.80, y * .37, .016), (.95, y * .33, .016), (1.10, y * .37, .016), (1.24, y * .34, .016)], .015, rope, 5)
        Q.make(CLOTH, self.slack); self.taut_ = None

    def moving(self, go, i, alone):
        n = len(self.rollers)
        for k, j in enumerate(self.rollers): j.location.x = self.X0 - 1.16 + (k * self.GAP - (self.GAP * i / 8 if go else -.20)) % (n * self.GAP)      # none ever lies before or behind the sledge: as one comes out at the back the next goes in under the tips; j.rotation_euler = (0, R(40 * k + (360 * self.GAP / (PI2 * .075)) * i / 8 if go else 40 * k), 0)
        for o in self.slack.children_recursive: o.hide_render = not alone
        for o in self.ropes.children_recursive: o.hide_render = alone


CLASS = dict(jarcart=JarCart, graincart=GrainCart, wargate_rollers=WarGate, jinjicart=JinjiCart); ROOM = dict(jinjicart=(330, 290, 160, 198), jarcart=(330, 290, 160, 198), graincart=(330, 290, 160, 198), wargate_rollers=(400, 320, 196, 208))


def ready(unit):
    px.SETS[unit] = [('idle', 1, '', None), ('walk', 8, '', None), ('left', 1, '', None), ('die', 1, '', None)]; px.TIMES[unit] = {}; px.TWIN[unit] = {10: 9}; px.Mounted = CLASS[unit]
    px.MOUNTED = (*px.MOUNTED, unit); px.SIZE = .76; px.SW, px.SH, px.SAX, px.SAY = core.fit(*ROOM[unit])


def proof(unit):
    """docs/figures/<unit>.png: every direction standing, walking seen from two sides, left alone, and at the size of the game beside units that are in it."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import figure_sheet as fs
    man = json.load(open(os.path.join(fs.SPR, 'manifest.json'))); u = fs.Unit(man, unit); A = u.m['anims']; one = lambda a: A[a][0]; many = lambda a: range(A[a][0], A[a][0] + A[a][1])
    rows = [u.strip([(d, one('idle')) for d in range(4)]), u.strip([(d, one('idle')) for d in range(4, 8)]), u.strip([(3, f) for f in list(many('walk'))[::2]]), u.strip([(6, f) for f in list(many('walk'))[::2]]), u.strip([(d, one('left')) for d in (1, 3, 5, 7)])]
    small = [u.strip([(d, one('idle')) for d in (1, 3, 5, 7)], .5), u.strip([(3, one('left'))], .5)] + [fs.Unit(man, b).strip([(3, man['units'][b]['anims']['idle'][0])], .5) for b in ('swordsman', 'cart', 'supplycart', 'powderload') if b in man['units']]
    h = max(i.height for i in small); line = Image.new('RGBA', (sum(i.width for i in small), h), fs.GRASS); x = 0
    for i in small: line.alpha_composite(i, (x, h - i.height)); x += i.width
    rows.append(line); out = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), fs.GRASS[:3]); y = 0
    for r in rows: out.paste(r.convert('RGB'), (0, y)); y += r.height
    out.save(os.path.join(os.path.dirname(fs.SPR), '..', 'docs', 'figures', unit + '.png'), optimize=True); print('proof', unit, out.size)


if __name__ == '__main__':
    if UNIT not in UNITS: sys.exit(__doc__)
    if JOB[0] == 'proof': proof(UNIT)
    elif JOB[0] == 'look': g2.ready = ready; g2.look(UNIT, [int(k) for k in JOB[2].split(',')] if len(JOB) > 2 else None)
    elif JOB[0] == 'sheet': ready(UNIT); px.assemble(UNIT)
    else:
        if len(JOB) > 2: os.environ['FR'] = JOB[2]
        ready(UNIT); px.render_dir(UNIT, int(JOB[1]))
    print('done', ':'.join(JOB))
    if os.path.exists(px.TMP): os.remove(px.TMP)
