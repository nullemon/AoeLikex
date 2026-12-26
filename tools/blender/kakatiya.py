"""What the people of Rani Rudrama Devi's first battle wear (Warangal, about 1262); heroes.py and footheroes.py ask this file for it.

Known (Wikipedia, "Rudrama Devi" and "Kakatiya dynasty"): she ruled under a king's name, Rudra-deva Maharaja, and wore a man's dress. A carved stone at Bollikunta shows her riding a horse, the
reins in her left hand, a sword in her right, the royal umbrella over her head; a second one shows her without it. Of her lords only names, families and titles are told.
Ours, after what warriors on the carved stones of that country wear (bare breast, a waist cloth tucked up, ornaments, hair bound up, straight sword, round shield), as a source for dress only:
the Rani in a close white coat worked with gold and a crimson waist cloth, her hair bound high with the plain gold band that marked a king, no crown, for none of hers is known; the white umbrella
carried by a man who runs at her side; every lord with a waist cloth, a shoulder cloth and a head cloth of his own colours; that they wore head cloths at all is ours. The emblem of the house is a
bird of the old stories: it is drawn nowhere."""
from core import *
import people as pe
from people import edged, weave, on, beads, dyed, ringpts, C, CRM, GLD, MAD, TEAM

IVORY, CRIMSON = '#f6efdc', '#9c1c24'
dots = lambda n, c, k=GLD: weave('dot', n, .042, c, k)
GEAR = dict(
    rudrama=dict(skin='#b57c4c', torso='tunic', coat=edged(dots(13, IVORY, '#d8a02c'), (.010, GLD)), skirt=edged(dots(13, IVORY, '#d8a02c'), (.014, GLD), (.012, CRIMSON)), sleeve=edged(IVORY, (.012, GLD)), long=IVORY,
                 dhoti=edged(CRIMSON, (.016, GLD), (.014, IVORY), (.008, GLD)), pleat=(CRIMSON, GLD), hem=.285, beard=None, tache='none', hat=None, trim=GLD, torque=True, beads=True, girdle=True, shins='anklet', dagger=True),
    chhatradhara=dict(skin='#7e4a2a', torso='bare', dhoti=edged('#f1e6cc', (.014, MAD)), pleat=('#f1e6cc', '#c9b27a'), hem=.200, beard=None, tache='up', hat='wrap', trim=GLD, shins=None, barefoot=True))
def lord(cloth, skin, **k): return {**dict(skin=skin, torso='bare', dhoti=edged(cloth, (.014, GLD), (.020, '#f4ead0'), (.008, GLD)), pleat=(cloth, GLD), hem=.262, beard=None, tache='up', hat='turban', trim=GLD, torque=True, beads=True, shins='anklet', dagger=True), **k}
# her lords: waist and shoulder cloth, head cloth and its stripe, the horse's coat, lance or sword. No two alike in cloth, head or horse
LORDS = dict(prasaditya=('#2f6b3a', '#e6b02a', '#7a2a14', '#5e5a56', False), gundayanayaka=('#24407a', '#f4ecd8', '#24407a', '#231c1a', True), jannigadeva=('#8a3a1c', '#1d2747', '#d8981f', '#4a2c1e', False),
             mallikarjuna=('#e07a1c', '#1f6a6a', '#f0c25c', '#9a5426', True), ambadeva=('#2f8a8a', '#b3341c', '#f0c25c', '#d9cdb6', True))
GEAR.update(prasaditya=lord('#2f6b3a', '#9a6238', beard='full', grey=True), gundayanayaka=lord('#24407a', '#80502c', belly=True), jannigadeva=lord('#8a3a1c', '#a86c42', beard='short', grey=True),
            mallikarjuna=lord('#e07a1c', '#8a5230', beard='short'), ambadeva=lord('#2f8a8a', '#ac7044', tache='none', hat='band'))
AT = (-.66, .60)      # where the umbrella bearer goes: at her horse's left flank, behind her, so that the pole never stands before her face
LEAN, AHEAD, FOOT, LONG = 13., 12., (.17, -.13, .50), 2.10      # how far the pole leans towards her and ahead, where its lower end is before him, how long it is


def bare(hd):
    """Takes off the common wrap that everybody without a hat of his own wears."""
    cloth = (mat(TEAM, .8), mat('#9c009c', .9), mat(GLD, .7), mat(CRM, .7))
    for o in list(hd.children):
        if o.type == 'MESH' and o.data.materials and len(o.data.vertices):
            m = sum((o.matrix_basis @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
            if (o.data.materials[0] in cloth and m.z > .02) or (o.data.color_attributes and m.x < -.066): bpy.data.objects.remove(o)


def kings_band(hd, hair='#15100e'):
    """Her hair drawn back and bound in a high knot; round the brow the plain gold band of a king with one red stone, a string of pearls round the knot, gold in the ears."""
    jet, gold, ruby, pearl = mat(hair, .8), mat('#f0b030', .3, .6), mat('#b0202a', .25), mat('#fdf8ea', .3)
    ball(.077, jet, hd, (-.012, 0, .044), (1.02, .92, .88), seg=22); ball(.050, jet, hd, (-.074, 0, .096), (1.0, 1.1, 1), seg=16)
    beads([(-.060 + .020 * math.cos(a), .052 * math.sin(a), .096 + .050 * math.cos(a)) for a in (2 * math.pi * k / 20 for k in range(21))], .0066, ('#fdf8ea',), hd, .013)
    for z, w in ((.052, .0125), (.068, .0060)): tube([(-.008 + .087 * math.cos(a), .077 * math.sin(a), z + .010 * math.cos(a)) for a in (2 * math.pi * k / 30 for k in range(30))], w, gold, hd, closed=True, seg=7)
    ball(.0165, gold, hd, (.082, 0, .068), (.55, 1, 1.3), seg=10); ball(.0100, ruby, hd, (.091, 0, .068), (.6, 1, 1.2), seg=8)
    for y in (1, -1): ball(.0150, gold, hd, (.004, y * .070, -.034), (.75, .6, 1.2), seg=9); ball(.0070, pearl, hd, (.004, y * .073, -.056), seg=7)
    for y in (1, -1): tube([(.036, y * .058, .034), (.030, y * .066, .004), (.014, y * .070, -.020)], [.007, .010, .005], jet, hd, seg=7)      # hair before the ears


def sash(pel, col, stripe=GLD):
    """A sash wound twice round the waist, its two ends hanging at the left."""
    s = lambda u, d: C(stripe) if d < .010 or (d / .036) % 1 > .84 else C(col)
    dyed([(.070, .092, .114), (.045, .100, .122), (-.010, .106, .130)], s, pel, n=5, amp=.014, dark=.25, seg=72)
    for k, (y, x) in enumerate(((.050, .102), (.082, .090))): dyed([(.030, .010, .020, x, y), (-.06, .011, .026, x + .016, y + .006), (-.17 - .03 * k, .009, .032, x + .024, y + .012)], edged(col, (.014, stripe), (.010, col), (.006, stripe)), pel, n=3, amp=.14, dark=.45, seg=26)


def rani(J, sp, pel, hd, hair='#15100e'):
    bare(hd); kings_band(hd, hair); sash(pel, TEAM); gold = mat('#f0b030', .3, .6)
    for dp, r_ in ((.050, .0085), (.090, .0080)): beads([on(a, .268 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .024) for a in range(-126, 127, 9)], r_, ('#fdf8ea',), sp, .010)
    ball(.0150, gold, sp, on(0, .172, .032), (.6, 1, 1.2), seg=10); ball(.0090, mat('#b0202a', .25), sp, on(0, .172, .041), (.6, 1, 1.2), seg=8)
    for q in 'LR': [tube(ringpts(r_, r_ - .001, z, n=16), .0075, gold, J['arm' + q], closed=True, seg=6) for z, r_ in ((-.050, .0400), (-.066, .0392))]


def chhatra():
    """The white umbrella of a king on a long gilded pole: white cloth between gold ribs, a band in the owner's colour, a gold fringe, a gold knob. Its lower end is at the origin."""
    from horse import DYE as D, Kit, CLOTH, METAL
    j = joint(); K, B = Kit(), Kit(); H, r, n = LONG, .47, 48; rows, cols = [], []
    for q in np.linspace(0, 1, 12):
        rows.append([Vector((r * q * math.cos(a), r * q * math.sin(a), H - .19 * q ** 1.9 + (.012 * math.cos(a * 12) if q > .9 else 0))) for a in (2 * math.pi * k / n for k in range(n))]); cols.append([D['gold'] if q > .93 or q < .12 or k % 8 == 0 else D['team'] if .66 < q < .88 else D['white'] * (.66 if (k // 4) % 2 else .56) for k in range(n)])
    rows.append([p + Vector((0, 0, -.080 if k % 4 < 3 else -.03)) for k, p in enumerate(rows[-1])]); cols.append([D['gold'] if k % 4 < 3 else D['team'] for k in range(n)])
    K.rows(rows, cols); B.tube([(0, 0, 0), (0, 0, H * .5), (0, 0, H + .05)], .019, D['gold'], 8); B.ball((0, 0, H + .085), .046, D['gold']); B.ball((0, 0, H + .145), .024, D['gold']); B.ball((0, 0, -.01), .028, D['gold'])
    for k in range(8): a = 2 * math.pi * k / 8; B.tube([(0, 0, H - .26), (r * .4 * math.cos(a), r * .4 * math.sin(a), H - .13), (r * .8 * math.cos(a), r * .8 * math.sin(a), H - .15)], .007, D['wood'], 5)
    K.make(CLOTH, j); B.make(METAL, j); return j


def runs(n, stride, st=.215):
    """A man running, one full stride in n pictures, covering `stride` of his own measure: so far the horse gallops in one of its strides. Both hands hold the pole; only body and legs work."""
    S = stride * st / 2; out = []
    def foot(q):      # from the moment it lands: ahead, lift, heel
        if q < st: u = q / st; return S - 2 * S * u, .055 * max(0, (u - .55) / .45) ** 1.3 + .020 * max(0, 1 - u / .2), -14 * max(0, 1 - u / .25) + 50 * max(0, (u - .40) / .60) ** 1.3
        u = (q - st) / (1 - st); e = u * u * (3 - 2 * u); x = -S + 2 * S * e - .10 * math.sin(math.pi * min(1, u / .35)) * (1 - e)
        return x, .055 + .215 * math.sin(math.pi * min(1, u / .62) ** .9) * (1 if u < .62 else 0) + (.035 * math.sin(math.pi * (u - .62) / .38) if u >= .62 else 0) - .035 * max(0, (u - .85) / .15), 50 + 34 * math.sin(math.pi * min(1, u / .5)) if u < .5 else 50 - 64 * (u - .5) / .5
    for i in range(n):
        q = i / n; (lx, lz, lf), (rx, rz, rf) = foot(q), foot((q + .5) % 1); s = math.cos(2 * math.pi * q); low = math.cos(4 * math.pi * (q - st / 2))
        out.append(pe.P(foot=1, sp=15, dz=.030 + .022 * low, x=.03, pr=2 * s, py=-10 * s, sy=10 * s, hy=-4 * s, head=-8, gL=(lx, .050, lz), fL=lf, gR=(rx, -.050, rz), fR=rf, tL=4, tR=4))
    return out


RIDES_AT, OVER = (-.86, .70), (-.10, -.02, 2.50)      # where the bearer's horse goes: half a length behind her, off her left flank; the top of the umbrella over her, both measured from her horse


def chhatra_apart():
    """The same umbrella in two pieces, so that it can be held from another horse: the canopy with its top at the origin, and a gilded pole one unit long that is stretched to the length needed."""
    from horse import DYE as D, Kit, CLOTH, METAL
    j, pole = joint(), joint(); K, B, Q = Kit(), Kit(), Kit(); r, n = .47, 48; rows, cols = [], []
    for q in np.linspace(0, 1, 12):
        rows.append([Vector((r * q * math.cos(a), r * q * math.sin(a), -.19 * q ** 1.9 + (.012 * math.cos(a * 12) if q > .9 else 0))) for a in (2 * math.pi * k / n for k in range(n))]); cols.append([D['gold'] if q > .93 or q < .12 or k % 8 == 0 else D['team'] if .66 < q < .88 else D['white'] * (.66 if (k // 4) % 2 else .56) for k in range(n)])
    rows.append([q + Vector((0, 0, -.080 if k % 4 < 3 else -.03)) for k, q in enumerate(rows[-1])]); cols.append([D['gold'] if k % 4 < 3 else D['team'] for k in range(n)])
    K.rows(rows, cols); B.ball((0, 0, .085), .046, D['gold']); B.ball((0, 0, .145), .024, D['gold']); B.tube([(0, 0, -.02), (0, 0, .05)], .019, D['gold'], 8)
    for k in range(8): a = 2 * math.pi * k / 8; B.tube([(0, 0, -.26), (r * .4 * math.cos(a), r * .4 * math.sin(a), -.13), (r * .8 * math.cos(a), r * .8 * math.sin(a), -.15)], .007, D['wood'], 5)
    K.make(CLOTH, j); B.make(METAL, j); Q.tube([(0, 0, 0), (0, 0, .5), (0, 0, 1)], .019, D['gold'], 8); Q.ball((0, 0, 0), .026, D['gold']); Q.make(METAL, pole); return j, pole


def attend(M, N):
    """Gives her the umbrella bearer N on his own plain, smaller horse: half a length behind her left flank in every picture. He never strikes: while she fights he sits still and draws the umbrella a little back and up, clear of her sword."""
    can, pole = chhatra_apart(); first = M.pose; b = N.beasts[0][0]; b.scale *= .90; J = N.riders[0][0]
    def pose(anim, i, n, d):
        first(anim, i, n, d); F = Matrix.Rotation(R(-45 * d), 4, 'Z'); q = F @ Vector((*RIDES_AT, 0))
        if anim == 'walk': N.pose('walk', (i + 3) % n, n, d)      # not in step with her horse
        else: N.pose('idle', 0, 28, d)
        for o in (b.root, J['root'], J['loose'], *N.lines): o.location.x += q.x; o.location.y += q.y
        for o in [N.pool, *N.pool.children]: o.hide_render = True
        bpy.context.view_layer.update(); k = math.sin(math.pi * i / n) if anim in ('attack', 'attack2') else 0
        hand = J['handR'].matrix_world.translation.copy(); top = F @ (Vector(OVER) + Vector((-.16 * k, .14 * k, .12 * k))); u = (top - hand).normalized(); low = hand - u * .46
        pole.matrix_world = Matrix.Translation(low) @ u.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale((top - low).length, 4, (0, 0, 1)); can.matrix_world = Matrix.Translation(top) @ F
        bpy.context.view_layer.update()
    M.pose = pose; M.bearer = N; return M


# ------------------------------------------------------------------ the old Rani in her chair (Chandupatla, 1289), her messenger, King Mahadeva
# Known: she was about eighty and died in that year; a stone at Chandupatla names her death. That she was carried in an open chair, the chair, its four bearers and the dress of all are ours.
GEAR['oldrani'] = dict(GEAR['rudrama'], skin='#a8744a', dagger=False); GEAR['chairbearer'] = dict(GEAR['chhatradhara'], hat='wrap')
GEAR['ranimessenger'] = dict(skin='#8a5230', torso='bare', dhoti=edged('#e9dcc0', (.014, MAD)), pleat=('#e9dcc0', '#c9b27a'), hem=.215, beard=None, tache='thin', hat='wrap', trim=GLD, shins=None, barefoot=True)
SEUNA = '#d8981f'      # King Mahadeva of Devagiri (Seuna, also called Yadava): nothing is told of his looks; yellow and dark red are ours
GEAR['mahadevaking'] = dict(skin='#9a6238', torso='lamellar', cols=('#a8752a', '#e0b85a'), dhoti=edged('#f4ead0', (.014, GLD), (.022, '#7a1a22'), (.008, GLD)), pleat=('#f4ead0', GLD), hem=.262, trim=GLD, torque=True, beads=True, cloak=True, shins='greave', beard='short', tache='up', hat='turban')
GEAR['mahadevadriver'] = dict(skin='#7e4a2a', torso='bare', dhoti=edged(SEUNA, (.014, GLD)), pleat=(SEUNA, GLD), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, shins='anklet')


def letter_tube(sp):
    """The messenger's letter: a tube of bamboo with brass caps and a red seal cord, slung across his back."""
    a, b = Vector((-.120, -.095, .020)), Vector((-.128, .095, .300)); rod(tuple(a), tuple(b), .021, mat('#c9a455', .6), sp, seg=9)
    for q in (a, b): u = (b - a).normalized() * (.012 if q is a else -.012); rod(tuple(q - u), tuple(q + u), .0245, mat('#d8a23a', .3, .6), sp, seg=9)
    m = a.lerp(b, .5); rod(tuple(m - (b - a) * .04), tuple(m + (b - a) * .04), .0235, mat('#b3241c', .8), sp, seg=9)
    tube([on(g, z, .012) for g, z in ((150, .30), (100, .285), (40, .20), (-20, .10), (-80, .03), (-140, .02))], .006, mat('#7a4a22', .8), sp, seg=5)


class Chair:
    """The old Rani carried in an open chair on two poles by four men, the white umbrella fixed behind her. She sits upright and never fights: standing and moving only."""
    POLE, MAN, HIGH = .30, .84, 1.075      # the poles' distance from the middle, how far before and behind it the men walk, the poles' height on their shoulders

    def __init__(self):
        from horse import DYE as D, Kit, CLOTH, METAL, TIMBER
        self.men = [pe.soldier('chairbearer', True) for _ in range(4)]; self.rani = pe.soldier('oldrani', True); self.root = joint(); self.riders = [(self.rani, '', None, None)]; g = self.box = joint(self.root); K, W, M = Kit(), Kit(), Kit(); y = self.POLE; wood, red = C('#6a3a1c'), np.array(C('#9c1c24'))
        for s in (1, -1):
            W.tube([(-1.22, s * y, 0), (0, s * y, 0), (1.22, s * y, 0)], .030, C('#8a5a30'), 9)
            for x in (-1.22, 1.22): M.ball((x, s * y, 0), .040, D['gold'], 9)
            for x in (-.26, .24): W.tube([(x, s * (y - .02), -.02), (x, s * (y - .02), .16)], .022, wood, 7)      # the seat stands on the poles
            W.tube([(-.28, s * (y - .02), .16), (-.28, s * (y - .02), .40), (.20, s * (y - .02), .40), (.26, s * (y - .02), .16)], .020, wood, 7); M.ball((.21, s * (y - .02), .41), .030, D['gold'], 8)      # arm rest
        K.rows([[Vector((x, -y, .17)), Vector((x, y, .17))] for x in (-.30, .28)], [wood] * 2, closed=False); K.rows([[Vector((x, -y + .04, .215)), Vector((x, y - .04, .215))] for x in (-.26, .25)], [red] * 2, closed=False)      # the seat and its cushion
        K.rows([[Vector((-.24, -y + .04, .17)), Vector((-.24, y - .04, .17))], [Vector((-.24, -y + .04, .215)), Vector((-.24, y - .04, .215))]], [red * .8] * 2, closed=False); K.rows([[Vector((.25, -y + .04, .17)), Vector((.25, y - .04, .17))], [Vector((.25, -y + .04, .215)), Vector((.25, y - .04, .215))]], [red * .8] * 2, closed=False)
        rows, cols = [], []      # the back: a board with a round top, covered in the owner's colour with a gold edge
        for j in range(9):
            t = j / 8; z = .17 + .62 * t; w = (y - .02) * (1 if t < .6 else math.sqrt(max(0, 1 - ((t - .6) / .42) ** 2))); rows.append([Vector((-.29 - .05 * t, w * q, z)) for q in np.linspace(-1, 1, 9)]); cols.append([D['gold'] if abs(q) > .8 or j == 8 else D['team'] for q in np.linspace(-1, 1, 9)])
        K.rows(rows, cols, closed=False); K.rows([[Vector((.30, -y, .02)), Vector((.30, y, .02))], [Vector((.46, -y, -.02)), Vector((.46, y, -.02))]], [wood] * 2, closed=False)      # a board for her feet
        for o in (K.make(CLOTH, g), W.make(TIMBER, g), M.make(METAL, g)): o['earth'] = 1; o.visible_shadow = o.name == g.children[0].name
        can, pole = chhatra_apart(); can.parent = pole.parent = g; pole.location = (-.40, 0, .0); pole.scale = (1, 1, 1.64); can.location = (-.40 + .30, 0, 1.64); pole.rotation_euler = (0, R(10.4), 0); self.walk = pe.walk(8)
        for o in (pole, *pole.children_recursive): o.visible_shadow = False      # thin shadows of shaft and carrying poles made a cross on the ground

    def pose(self, anim, i, n, d):
        from mounted import sit_astride
        F = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.root.matrix_basis = F; go = anim == 'walk'; t = i / n if go else 0; up = .010 * math.sin(4 * math.pi * t) if go else 0; Z = self.HIGH
        self.box.location = (0, 0, Z + up); self.box.rotation_euler = (R(1.4 * math.sin(2 * math.pi * t)) if go else 0, 0, 0)
        for k, (J, x, s, late) in enumerate(zip(self.men, (self.MAN, self.MAN, -self.MAN, -self.MAN), (1, -1, 1, -1), (0, 4, 4, 0))):      # s: on the left or the right pole; the men of one pole walk in step, the two poles out of step
            p = dict(self.walk[(i + late) % 8]) if go else pe.P(foot=1, gL=(.05, .055, 0), gR=(-.05, -.055, 0), tL=10, tR=12, dz=.004, sp=3, aL=(8, 14, -14), eL=26, aR=(8, 14, -14), eR=26)
            p.update(sy=p['sy'] * .3, hy=0, **(dict(armR=1, oR=(.17, -.105, .985), vR=(.1, -1, -.7)) if s > 0 else dict(armL=1, oL=(.17, .105, .985), vL=(.1, 1, -.7)))); 
            f = 'L' if s > 0 else 'R'; a = p['a' + f]; p['a' + f] = ((a[0] - 7) * 1.35 + 9, 15, -14) if go else (10, 15, -14); p['e' + f] = 46 + ((a[0] - 7) * .9 if go else 0)      # the free arm is bent and swings with the step
            pe.apply(J, p, d, 'idle', 0, ''); q = F @ Vector((x, s * (self.POLE + .125), 0))
            for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
        J = self.rani; look = 5 * math.sin(2 * math.pi * t) if go else 0
        S = F @ Matrix.Translation((-.10, 0, Z + up + .215 + .085 - .605 * pe.SCALE)); pe.apply(J, pe.P(foot=0, sp=1, head=2, hy=look, hL=(80, 8), hR=(80, 8), kL=84, kR=84, aL=(18, 16, -10), eL=62, aR=(18, 16, -10), eR=62), d, 'idle', 0, '', seat=S)
        sit_astride(J, ((.99, .10, -.10),) * 2, ((.10, .0, -1.),) * 2)
        for o in [J['pool'], *J['pool'].children]: o.hide_render = True
        bpy.context.view_layer.update()


# ------------------------------------------------------------------ the two old ministers on foot
elder = lambda white, edge, skin, **k: {**dict(skin=skin, torso='bare', dhoti=edged(white, (.012, GLD), (.014, edge)), pleat=(white, edge), hem=.288, beard=None, tache='droop', grey=True, hat=None, trim=GLD, shins=None, barefoot=True, torque=True), **k}
FOOT_GEAR = dict(kannaranayaka=elder('#f8f2e2', '#2f6b4a', '#a5693f', beard='full', hat='pagri', plain=True, cloth='#f4ecd8', beads=True), machayanayaka=elder('#d8a02c', '#8a3a1c', '#94592f', belly=True))


def staff(ha):
    """A minister's staff, as tall as his shoulder: dark wood, bound with brass, a round brass head. He leans on it and, if he must, strikes with it."""
    g = joint(ha, (0, 0, -.018)); wood, brass = mat('#5a3219', .6), mat('#d8a23a', .3, .6); rod((-.60, 0, 0), (.68, 0, 0), .0150, wood, g, seg=9); rod((-.63, 0, 0), (-.58, 0, 0), .0180, brass, g, seg=9)
    for x in (-.30, .14, .40, .62): rod((x, 0, 0), (x + .030, 0, 0), .0190, brass, g, seg=9)
    ball(.034, brass, g, (.71, 0, 0), (1.1, 1, 1), seg=12); return g


def minister(J, role, sp, pel, hd):
    """Kannara-nayaka: a full grey beard, a white head cloth, white cotton with a green edge round both shoulders. Machaya-nayaka: stout, shaven chin, grey hair tied behind, a brick-red cloth over the left shoulder."""
    gold = mat('#f0b030', .3, .6)
    if role == 'kannaranayaka':
        pat = lambda x, d: C('#2f6b4a') if x < .10 or x > .90 else C('#f8f2e2')
        pe.ribbon([on(a, z, g) for a, z, g in ((22, -.090, .040), (26, .010, .032), (32, .100, .026), (46, .185, .022), (74, .246, .022), (110, .272, .024), (180, .266, .026), (250, .272, .024), (286, .246, .022), (312, .190, .022), (328, .120, .026), (334, .050, .032))], .118, pat, sp, .014, 3, nx=17)
    else:
        bare(hd); grey = mat('#8d867c', .7); ball(.077, grey, hd, (-.014, 0, .040), (1.0, .92, .84), seg=20); ball(.040, grey, hd, (-.090, 0, .030), (.9, 1.15, 1), seg=14); tube(ringpts(.026, .040, .030, n=14, cx=-.074), .0075, mat('#8a3a1c', .8), hd, closed=True, seg=6)
        pat = lambda x, d: C(GLD) if x < .08 or x > .92 else C('#8a3a1c')
        pe.ribbon([on(a, z, g) for a, z, g in ((50, -.020, .034), (48, .050, .028), (50, .120, .022), (58, .190, .018), (76, .246, .018), (98, .268, .018), (124, .244, .022), (142, .180, .026), (150, .100, .030), (154, .020, .036), (156, -.050, .044))], .100, pat, sp, .013, 3, nx=17)
        for y in (1, -1): ball(.0130, gold, hd, (.004, y * .071, -.034), (.7, .7, 1.2), seg=8)
    beads([on(a, .262 - .095 * ((1 + math.cos(R(a))) / 2) ** 1.6, .028) for a in range(-120, 121, 9)], .0095, (GLD, GLD, '#fdf8ea'), sp, .012)
    g = J['items']['sword']; held = g.matrix_basis.copy(); up = Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0)))
    def after(J, p, d, anim, i, item):      # standing and walking the staff stands on the ground beside him; only in a fight is it swung
        g.matrix_basis = held
        if anim.startswith('idle') or anim == 'walk':
            bpy.context.view_layer.update(); m = g.matrix_world; at_ = m.translation.copy(); k = m.to_scale().x; at_.z = max(at_.z, .64 * k); g.matrix_world = Matrix.Translation(at_) @ (Matrix.Rotation(R(-45 * d), 3, 'Z') @ Matrix.Rotation(R(4), 3, 'Y') @ up).to_4x4() @ Matrix.Scale(k, 4)
    J['after'] = after
