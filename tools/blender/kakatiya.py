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


def kings_band(hd):
    """Her hair drawn back and bound in a high knot; round the brow the plain gold band of a king with one red stone, a string of pearls round the knot, gold in the ears."""
    jet, gold, ruby, pearl = mat('#15100e', .8), mat('#f0b030', .3, .6), mat('#b0202a', .25), mat('#fdf8ea', .3)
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


def rani(J, sp, pel, hd):
    bare(hd); kings_band(hd); sash(pel, TEAM); gold = mat('#f0b030', .3, .6)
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


def attend(M, stride):
    """Gives her the man with the umbrella: he stands at her horse's left shoulder and runs with it."""
    J = pe.soldier('chhatradhara', True); par = chhatra(); par.parent = J['root']; par.matrix_parent_inverse = Matrix(); par.location = FOOT; par.rotation_euler = (R(LEAN), R(AHEAD), 0); bpy.context.view_layer.update(); u = (par.matrix_basis.to_3x3() @ Vector((0, 0, 1))).normalized()
    hold = lambda s: tuple(Vector(FOOT) + u * s); grip = dict(armR=1, armL=1, oR=hold(.66), oL=hold(.34), vR=(-.3, -1, -.3), vL=(-.4, .8, -.6)); run = runs(8, stride / pe.SCALE); first = M.pose
    stand = pe.P(**{**pe.STAND, 'sp': 2, 'hy': -10, 'head': -4}, **grip)
    def pose(anim, i, n, d):
        first(anim, i, n, d); F = Matrix.Rotation(R(-45 * d), 4, 'Z'); p = dict(run[i % 8], **grip) if anim == 'walk' else dict(stand)
        if anim in ('attack', 'attack2'): k = math.sin(math.pi * i / n); p.update(sp=2 - 5 * k, x=-.03 * k, hy=-10 - 8 * k)      # he draws back a little from the blow
        pe.apply(J, p, d, 'idle', 0, ''); q = F @ Vector((*AT, 0))
        for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
        for o in [J['pool'], *J['pool'].children]: o.hide_render = True
        bpy.context.view_layer.update()
    M.pose = pose; M.bearer = J; return M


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
