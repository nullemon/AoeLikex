"""Two new people on foot: the javelin thrower and the Vaidya, a physician who walks with the army (docs/next-work-8.md, A3 and B1).

    python3 tools/blender/newfolk.py <outdir> <unit>:<dir>                 one direction, every frame
    python3 tools/blender/newfolk.py <outdir> <unit>:<dir>:<frame,frame>   chosen frames only; "test" picks a few
    python3 tools/blender/newfolk.py <outdir> sheet:<unit>                 all eight directions into the game's sheet (only after the yes to look.jpg)
    python3 tools/blender/newfolk.py <outdir> check:<unit>                 builds him and puts him into every pose; draws nothing
    units: javelin, vaidya

javelin. Known (Arrian, Indica 16, after Nearchus): some of the Indian foot soldiers carried javelins in place of bows. Arrian gives them a long narrow shield of raw hide; our spearman has that one.
Ours: the small round shield of coiled cane, the basket with four more javelins on his back, the headband with its feather, short dhoti, bare feet. He shall look light and quick.
vaidya. Known: Ashoka's second rock edict tells of medical care for people and animals and of healing herbs planted where there were none. Ours: all he wears and carries: a white cotton coat
to the knee with a leaf green border, white dhoti and turban, short grey beard, a big cloth bag full of herbs, a bronze bowl for the medicine. He is a doctor, not a monk or a priest: no staff, no beads, no robe, no sign. He carries no weapon.
The player's colour: headband, sash and ring of the shield; shawl, sash and band of the turban.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); SHEET, CHECK = (JOB[0] == q for q in ('sheet', 'check')); WHO_ = JOB[1] if SHEET or CHECK else JOB[0]
sys.argv[2] = 'longbowman:0'
import soldiers as so, maratha as ma, pixel_art as X, people as pe, gunpowder as gu, moves_foot as mf
from core import *
from people import edged, on, C, CRM, GLD, MAD, P, NW, ND, STAND, SHIELD, ringpts, ribbon, dyed
from soldiers import walked, show
GEAR = pe.GEAR; COTTON, INDIGO, COAT, LEAF = '#f4eedf', '#2b4a86', '#efe8d6', '#3f7a2c'
GEAR['javelin'] = dict(skin='#80492a', torso='bare', dhoti=edged('#efe3c6', (.012, '#8a2f1c'), (.010, '#efe3c6'), (.008, '#8a2f1c')), pleat=('#f6ecd2', '#cdb98e'), hem=.150, beard=None, tache='thin', hat=None, trim='#f0dfae', shins=None, barefoot=True)
GEAR['vaidya'] = dict(skin='#a5693f', torso='tunic', coat=edged(COAT, (.014, LEAF)), skirt=COAT, sleeve=edged(COAT, (.016, LEAF)), long=edged(COAT, (.014, LEAF)), dhoti=edged(COTTON, (.014, INDIGO)), nopleat=True, lapel=False, hem=.275, beard='short', tache='droop', grey=True, hat='pagri', plain=True, cloth='#efe6d0', trim=TEAM, shins=None, barefoot=False, shawl=True)
SIZES = {'javelin': .73, 'vaidya': .74}; KIN = dict(javelin='spearman', vaidya='villager')
for k, v in KIN.items():
    pe.KIN[k] = v; pe.SETS[k] = list(pe.SETS[v])
    for table in (pe.TIMES, pe.TWIN):
        if v in table: table[k] = dict(table[v])
pe.OWN = (*pe.OWN, *KIN); ma.SIZES.update(SIZES); X.SIZE = SIZES[WHO_]; pe.WHAT = WHO_

# ------------------------------------------------------------------ javelin thrower: the arm is always up and back, the shield small and before him
J_ = mf.stance(dict(foot=1, armR=1, armL=1, gL=(.17, .080, 0), gR=(-.17, -.085, 0), tL=6, tR=52, fR=12, dz=.060, sp=0, sy=-36, hy=32, head=-2, oR=(-.17, -.29, 1.14), vR=(-.6, -1, -.5), ax=(.95, .10, .24), oL=(.30, .06, .94), vL=(-.1, .8, -1), sf=(1, .35, .06)))
ja_guard = mf.loop((0, J_()), (.25, J_(dz=.075, sy=-40, hy=36, oR=(-.19, -.29, 1.12))), (.5, J_(dz=.084, x=.012, oR=(-.15, -.29, 1.11), ax=(.96, .10, .16))), (.75, J_(dz=.074, sy=-32, hy=28, oR=(-.15, -.285, 1.14))))
def ja_throw(up):
    a = lambda k: (.95, .08, k + up)
    return mf.keyed((0, J_(sy=-46, hy=40, sp=-5, x=-.04, dz=.07, oR=(-.24, -.27, 1.12), ax=a(.26), gL=(.18, .080, .020), fL=-10)),
                    (1, J_(sy=-58, hy=50, sp=-13, x=-.07, dz=.075, head=-6, oR=(-.33, -.25, 1.13), ax=a(.34), gL=(.25, .080, .060), fL=-16, oL=(.38, .06, 1.04))),
                    (2, J_(sy=-14, hy=10, sp=2, x=.04, dz=.085, oR=(-.04, -.24, 1.33), vR=(-.1, -1, .2), ax=a(.22), gL=(.36, .080, 0), fL=-6, fR=26, oL=(.24, .16, .90), sf=(.9, .8, 0))),
                    (3, J_(sy=30, hy=-20, sp=18, x=.13, dz=.12, head=-8, oR=(.38, -.10, 1.23), vR=(-.2, -1, .2), gL=(.36, .080, 0), fR=40, oL=(.04, .28, .82), sf=(.4, 1, 0))),
                    (4, J_(sy=46, hy=-32, sp=30, x=.16, dz=.145, head=-14, oR=(.40, .10, .80), vR=(-.2, -1, .3), gL=(.36, .080, 0), gR=(-.12, -.085, .05), fR=46, oL=(-.04, .32, .80), sf=(.2, 1, 0))),
                    (5, J_(sy=8, hy=-4, sp=10, x=.07, dz=.09, oR=(-.02, -.10, 1.30), vR=(.4, -1, .3), gL=(.30, .080, 0), gR=(-.10, -.085, 0), fR=20, oL=(.20, .16, .84), sf=(.8, .8, 0))),      # a hand over the shoulder into the basket
                    (6, J_(sy=-18, hy=16, sp=3, x=.02, dz=.07, oR=(-.04, -.24, 1.27), vR=(-.1, -1, .1), ax=(.55, .10, .80), gL=(.22, .080, .018), fL=-6)), (7, J_(sy=-32, hy=28)))
JI = mf.stance({**STAND, **SHIELD, 'armR': 1, 'oR': (.14, -.240, .72), 'vR': (-.5, -.6, -1), 'ax': (.06, -.04, 1)})
ja_idle = mf.loop((0, JI()), (.25, JI(sp=0, dz=-.005, hy=24, aL=(22, 15, -30))), (.5, JI(sp=1, hy=40, sy=-3, y=-.010, ax=(.16, -.08, 1))), (.75, JI(sp=5, hy=-14, y=-.026, ax=(.0, .0, 1))))
ja_hurt = mf.keyed((0, J_(sp=-10, sy=-30, sr=-5, hy=28, head=12, x=-.08, dz=.11, oR=(-.14, -.32, .98), ax=(.6, -.2, .7), oL=(.18, .02, 1.00), sf=(1, .1, .3), fL=-10)), (1, J_(sp=-3, x=-.035, dz=.085)))
mf.own('javelin', 'spear', dict(idle=(4, ja_idle), walk=(NW, walked(f=lambda s: dict(armR=1, sp=9, oR=(.02 + .05 * s, -.27, .98), vR=(-.8, -1, -.5), ax=(.95, .06, .26)))), attack=(8, ja_throw(0)), attack2=(8, ja_throw(.22)), guard=(4, ja_guard), hurt=(2, ja_hurt), die=(ND, mf.fall(J_))), attack=1.0, attack2=1.0)

# ------------------------------------------------------------------ the physician: he walks upright, stops, looks round; to heal he goes down on one knee and gives from the bowl
V_ = mf.stance({**STAND, 'armR': 1, 'oR': (.235, -.105, .86), 'vR': (-.4, -1, -.7), 'armL': 1, 'oL': (.09, .245, .72), 'vL': (-.8, .7, -.3)})
va_idle = mf.loop((0, V_()), (.25, V_(sp=1, dz=-.004, hy=22, head=4)), (.5, V_(sp=5, hy=6, head=14, y=-.012, armL=1, oL=(.225, -.010, .90), vL=(-.3, 1, -.7))), (.75, V_(sp=4, hy=-18, y=-.026)))      # once in the round he stirs what is in the bowl
KN = dict(foot=1, armR=1, armL=1, gL=(.20, .10, 0), gR=(-.20, -.08, 0), fR=52, tR=12, tL=6, dz=.28)
va_heal = mf.keyed((0, P(**{**KN, 'dz': .12, 'fR': 26}, sp=12, oR=(.28, -.10, .74), oL=(.24, .12, .72))), (1, P(**KN, sp=16, head=10, oR=(.36, -.08, .52), oL=(.30, .08, .54))), (2, P(**KN, sp=24, head=12, oR=(.44, -.05, .44), oL=(.42, .08, .40))), (3, P(**KN, sp=27, head=14, oR=(.46, -.04, .42), oL=(.45, .06, .36))),
                   (4, P(**KN, sp=25, head=12, oR=(.44, -.05, .44), oL=(.46, .10, .38))), (5, P(**KN, sp=18, head=10, oR=(.36, -.08, .50), oL=(.12, .22, .52))), (6, P(**KN, sp=20, head=12, oR=(.40, -.06, .47), oL=(.36, .06, .48))), (7, P(**{**KN, 'dz': .14, 'fR': 28}, sp=12, oR=(.28, -.10, .72), oL=(.20, .16, .70))))
va_hurt = mf.keyed((0, V_(sp=-10, sy=-14, hy=16, head=10, x=-.05, oR=(.20, -.14, .92), oL=(.22, .10, 1.02))), (1, V_(sp=0, x=-.02)))
mf.own('vaidya', 'bowl', dict(idle=(4, va_idle), walk=(NW, walked(f=lambda s: dict(armR=1, sp=5, oR=(.235, -.105, .87), vR=(-.4, -1, -.7), armL=1, oL=(.08 - .05 * s, .250, .70), vL=(-.8, .7, -.3)))), attack=(8, va_heal), hurt=(2, va_hurt)), attack=1.6)
pe.SETS['vaidya'] = [q for q in pe.SETS['vaidya'] if q[0] in ('idle', 'walk', 'attack', 'hurt', 'die', 'rot')]


# ------------------------------------------------------------------ what they hold
def blade(g, x, w=.026, L=.155):
    v = []
    for a, b, t in ((0, .008, .008), (.040, w, .009), (L, .0005, .0005)): v += [(x + a, 0, b), (x + a, t, 0), (x + a, 0, -b), (x + a, -t, 0)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(2) for i in range(4)], mat('#e3ecee', .3, .3), g, smooth=False)


def shaft(g, a, b):
    """A light javelin of cane: dark joints, a socket, a leaf of steel."""
    cane, knot = mat('#d9a548', .65), mat('#83551c', .8); rod((a, 0, 0), (b, 0, 0), .0105, cane, g, seg=8)
    for k in range(1, 6): x = a + (b - a) * k / 6; rod((x - .005, 0, 0), (x + .005, 0, 0), .0138, knot, g, seg=8)
    rod((b - .055, 0, 0), (b + .010, 0, 0), .0145, mat('#5a3420', .7), g, .010, seg=8); blade(g, b)


def javelin(par):
    g = joint(par, (0, 0, -.018)); shaft(g, -.44, .36); [rod((x, 0, 0), (x + .013, 0, 0), .0150, mat(c, .8), g, seg=8) for x, c in zip(np.arange(-.045, .045, .0130), ('#7a2a18', '#e8dcc0') * 4)]; return g


def bowl(par):
    g = joint(par); br = mat('#d49a3c', .3, .55); loft([(-.026, .018, .018), (-.018, .038, .038), (.006, .056, .056), (.026, .062, .062), (.031, .064, .064), (.026, .056, .056), (.012, .050, .050)], br, g, sub=2, seg=20); ball(.052, mat('#6f8f3c', .9), g, (0, 0, .012), (1, 1, .22), seg=12)
    rod((.012, 0, .015), (.058, .020, .092), .0078, mat('#8a5a30', .8), g, seg=7); ball(.0115, mat('#8a5a30', .8), g, (.058, .020, .092), seg=8); return g


gu.ARMS.update(javelin={'spear': javelin}, vaidya={'bowl': bowl})


def cane_shield(g, r=.132):
    """Coils of cane laid round and round, so that every coil is seen as a ridge; a ring and a boss in the owner's colour, four tufts."""
    n, m, t = 44, 40, 9; v, c, f = [], [], []
    for q in range(m + 1):
        u = q / m; h = .046 * (1 - u * u) + .0050 * math.sin(math.pi * ((u * t) % 1))
        for k in range(n): a = 2 * math.pi * k / n; v.append((r * u * math.cos(a), h, r * u * math.sin(a))); w = (u * t) % 1; c.append(C('#5a3018') if u > .955 else C(TEAM) * (.55 + .45 * math.sin(math.pi * w)) if .62 < u < .84 or u < .16 else C('#e0b562' if (k // 2) % 2 else '#c99a48') * (.50 + .55 * math.sin(math.pi * w)))
    for q in range(m):
        for k in range(n): a, b = q * n + k, q * n + (k + 1) % n; f.append((a, a + n, b + n, b))
    mesh(v, f, mat('#ffffff', .8, vcol=True), g, cols=c); tube([(r * math.cos(a), 0, r * math.sin(a)) for a in (2 * math.pi * k / 28 for k in range(28))], .0085, mat('#6b3a1e', .8), g, closed=True, seg=6)


def sprig(g, at_, to, col, n=5, flower=None):
    """A stalk with leaves in pairs."""
    a, b = Vector(at_), Vector(to); d = (b - a).normalized(); side = d.cross(Vector((.3, .2, 1))).normalized(); rod(a, b, .0045, mat('#6d7a34', .9), g, .003, seg=5)
    for k in range(n):
        p = a.lerp(b, .30 + .70 * k / (n - 1))
        for s in (1, -1): q = side * s + d * .8; o = ball(.0215 * (1 - .06 * k), mat(col, .85), g, p + q.normalized() * .016, (1.45, .75, .32), seg=8); o.rotation_euler = q.to_track_quat('X', 'Z').to_euler()
    if flower: ball(.0135, mat(flower, .8), g, b + d * .008, seg=8)


def level(J, p, d, anim, i, item):
    """The bowl stays level whatever the hand does; when he falls it lies beside him."""
    g = J['items']['bowl']; bpy.context.view_layer.update(); h = J['handR'].matrix_world; q = Matrix.Rotation(R(-45 * d), 3, 'Z'); at_ = h.translation + q @ Vector((.030, .022, .022)) * pe.SCALE
    g.matrix_basis = (g.parent.matrix_world @ g.matrix_parent_inverse).inverted() @ Matrix.Translation(at_) @ q.to_4x4() @ Matrix.Scale(pe.SCALE, 4)
    if anim in ('die', 'rot') and (anim == 'rot' or i > 1): show(g, False)
    ma.skirt(J, p, d, anim, i, item, look=lambda u, k: C(COAT), cut=.47, hem=LEAF, band=LEAF)
    for n, o in J['items'].items():      # the villager's tools and loads, which came with his bones
        if n != 'bowl': show(o, False)


def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd)
    if role == 'javelin':
        [bpy.data.objects.remove(o) for o in list(J['shield'].children_recursive)]; cane_shield(J['shield']); team, trim = mat(TEAM, .8), mat('#f0dfae', .8); jet = mat('#140d0a', .9)
        ball(.064, jet, hd, (-.008, 0, .046), (1.07, .94, .95)); tube(ringpts(.074, .061, .046, .010, n=24, cx=-.005), .0135, team, hd, closed=True, seg=8); ball(.020, team, hd, (-.082, 0, .036), (.8, 1.2, 1), seg=8)      # headband, its knot and two loose ends
        for y, l in ((.014, .13), (-.016, .10)): J['rag'] = dyed([(.036, .006, .010, -.086, y), (-.01, .006, .016, -.104, y * 1.6), (.03 - l, .005, .020, -.122, y * 2.4)], edged(TEAM, (.010, '#f0dfae')), hd, n=3, amp=.1, dark=.4, seg=20)
        g = joint(hd, (-.050, .034, .060)); g.rotation_euler = (R(-10), R(-22), 0)      # one feather, a moulted one
        rod((0, 0, 0), (0, 0, .15), .0035, mat('#e9dcc0', .8), g, seg=5); loft([(.030, .004, .004), (.065, .005, .018), (.115, .005, .021), (.150, .004, .014), (.170, .002, .002)], mat('#f4ead4', .8), g, sub=3, seg=10); loft([(.128, .0062, .0195), (.150, .0052, .0155), (.172, .002, .002)], mat('#6a2417', .8), g, sub=2, seg=10)
        a, b = Vector((-.105, -.030, -.10)), Vector((-.150, .095, .20)); g = joint(sp, a); g.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler(); L = (b - a).length; wv = lambda u, h: C('#c89a4c') if (int(u * 14) + int(h / .022)) % 2 else C('#8f6428')
        dyed([(L, .050, .050), (L * .5, .044, .044), (0, .036, .036)], lambda u, h: C(TEAM) if .16 < h < .22 else wv(u, h), g, n=1, amp=0, dark=0, seg=56); [tube(ringpts(r, r, z, n=16), .0075, mat('#6b3a1e', .8), g, closed=True, seg=6) for z, r in ((L, .052), (.004, .038))]
        for k, (x, y) in enumerate(((.020, .016), (-.020, .020), (.014, -.022), (-.018, -.018))):      # four more javelins, spread like the fingers of a hand
            q = joint(g, (x, y, .02)); q.rotation_euler = Vector((x * 1.6, y * 4.2 + .02 * (k - 1.5), 1)).to_track_quat('X', 'Z').to_euler(); shaft(q, 0, .60 + .035 * (k % 3))
        ribbon([on(a_, z, .014) for a_, z in ((-70, .020), (-34, .080), (6, .140), (38, .200), (66, .245), (92, .264), (122, .240))], .022, lambda x, h: C('#4a2412') if .14 < x < .86 else C('#a5693a'), sp, .004, 0, nx=7)
        def after(J, p, d, anim, i, item):      # it has flown: the hand is empty until it has taken the next one
            if anim.startswith('attack') and p['loose'] < .5 and i in (3, 4, 5): show(J['items']['spear'], False)
        J['after'] = after
    if role == 'vaidya':
        band = mat(TEAM, .8); tube(ringpts(.082, .072, .062, .012, n=24, cx=-.004), .0135, band, hd, closed=True, seg=7)
        cl = lambda u, h: C('#a8743c') if (h / .030) % 1 < .16 else C('#dcb77a'); g = joint(pel, (.010, .182, -.045)); g.rotation_euler = (R(-5), 0, R(6)); g.scale = (1.18, 1.18, 1.12)      # the bag: big, soft, sagging
        dyed([(.090, .088, .040), (.050, .108, .056), (-.020, .122, .074), (-.080, .118, .070), (-.122, .080, .044), (-.130, .020, .012)], cl, g, n=5, amp=.05, dark=.4, seg=48); ball(.070, mat('#4a3018', .95), g, (0, 0, .082), (1.12, .50, .22), seg=12)
        tube([(.088 * math.cos(q), .040 * math.sin(q), .092) for q in (2 * math.pi * k / 22 for k in range(22))], .0095, mat(INDIGO, .85), g, closed=True, seg=6); G1, G2, G3 = '#a6d455', '#7fbf4c', '#d3dc6a'
        for k, (x, y, dx, dy, h, c, fl) in enumerate(((.055, .0, .055, .030, .120, G1, None), (.022, .012, .020, .050, .150, G2, '#f0c83a'), (-.010, .0, -.012, .024, .165, G1, None), (-.040, .012, -.045, .046, .135, G3, '#e8e2f4'), (-.066, .0, -.080, .020, .105, G2, None), (.036, -.012, .046, -.006, .140, G3, None))): sprig(g, (x, y, .075), (x + dx, y + dy, .085 + h), c, 5, fl)
        for y, z, c in ((.030, -.030, '#b5622c'), (-.040, -.020, '#8a4a24')):      # two small gourds of oil, tied outside
            q = joint(g, (y * 1.6, .080, z)); loft([(-.040, .012, .012), (-.026, .026, .026), (-.004, .020, .020), (.008, .010, .010), (.020, .013, .013), (.030, .006, .006)], mat(c, .6), q, sub=3, seg=12)
        ribbon([on(-a_, z, .028) for a_, z in ((-92, -.010), (-62, .060), (-26, .120), (10, .175), (44, .225), (74, .258), (98, .270), (128, .236), (158, .170), (200, .095), (248, .010))], .030, lambda x, h: C(INDIGO) if x < .2 or x > .8 else C('#e6c78c'), sp, .005, 0, nx=9)
        J['after'] = level


_dress = gu.dress; gu.dress = dress


def check():
    X.scene(X.SW, X.SH, X.SAX, X.SAY); J = pe.soldier(WHO_); fr = pe.frames_of(WHO_)
    for d in (0, 3):
        for a, i, n, item, keys in fr: pe.apply(J, X.frame_pose(WHO_, a, i, n, keys), d, a, i, item)
    print('ok', WHO_, len(fr), 'pictures in each direction;', len(J['meshes']), 'parts')


if __name__ == '__main__':
    if CHECK: check()
    elif SHEET:
        import json, sheets; from core import OUT; entry = {}; X.SPR = sheets.SPR = OUT; X.manifest = lambda edit: edit({'units': entry}); X.assemble(WHO_)
        json.dump({'group': 'units', 'entry': entry[WHO_]}, open(os.path.join(OUT, WHO_ + '.json'), 'w'))
    else:
        if len(JOB) > 2:
            at = {}; [at.setdefault(f[0], n) for n, f in enumerate(pe.frames_of(WHO_))]
            os.environ['FR'] = JOB[2] if JOB[2] != 'test' else ','.join(str(n) for n in (at['idle'], at['walk'] + 2, at['attack'] + 1, at['attack'] + 3))
        X.render_dir(WHO_, int(JOB[1])); print('done', sys.argv[1], ':'.join(JOB))
    if os.path.exists(X.TMP): os.remove(X.TMP)
