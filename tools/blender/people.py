"""The human figure, its clothes, tools and weapons, its skeleton, and every pose. Faces +X, stands about 1.2 tall before SCALE."""
from core import *


# ------------------------------------------------------------------ the figure (faces +X)
# Real adult proportions: about seven heads tall, legs half the height, fingertips at mid thigh.
SCALE = 1.10
HIPZ, THIGH, SHIN, SOLE = .632, .285, .262, .055      # pelvis height, bone lengths, ankle above the ground
UARM, FARM = .212, .200                                # shoulder to elbow, elbow to the middle of the fist
SHY, SHZ = .121, .243                                  # shoulder joints, in the chest's own frame
NOCK = .42                                             # how far the bow string comes back at full draw
LHOLD = -.125                                          # where the left hand holds a two-handed tool


def dyed(rings, col, parent, n=9, amp=.06, dark=.55, sub=5, seg=54, twist=.5, border=None, start=0.):
    """Draped cloth: a loft whose pleats deepen towards the hem and are darker in the hollows, so folds survive at sprite size."""
    q = spline([list(r) + [0] * (5 - len(r)) for r in rings], sub); v, f, c = [], [], []; base = np.array(lin(col)); m = len(q)
    for i, (z, rx, ry, cx, cy) in enumerate(q):
        t = i / (m - 1); g = start + (1 - start) * t
        for s in range(seg):
            a = 2 * math.pi * s / seg; w = math.sin(a * n + t * twist * 6 + .8 * math.sin(a * 2 + 1)); k = 1 + amp * w * g
            v.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), z))
            sh = 1 - dark * g * max(0, -w) ** 1.2 + .06 * g * max(0, w)
            c.append((np.array(lin(border)) if border and i >= m - 2 else base) * sh)
    for i in range(m - 1):
        for s in range(seg): f.append((i * seg + s, i * seg + (s + 1) % seg, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s))
    f += [tuple(range(seg)), tuple(range((m - 1) * seg, m * seg))[::-1]]
    return mesh(v, [q[::-1] for q in f], mat('#ffffff', .95, vcol=True), parent, cols=c)


def scales(par, prof, z0, rows, dz, nn, col, w, h, wild=True, metal=True):
    """Overlapping plates in rows round a body. prof: rings (z, rx, ry) from low to high."""
    v, f, c = [], [], []; zs, xs, ys, cs = (np.array(k) for k in zip(*[(*r, 0)[:4] for r in prof]))
    for row in range(rows):
        z = z0 - row * dz
        for k in range(nn):
            a = 2 * math.pi * (k + .5 * (row % 2)) / nn; rx, ry = np.interp(z, zs, xs), np.interp(z, zs, ys)
            p = Vector((np.interp(z, zs, cs) + rx * math.cos(a), ry * math.sin(a), z)); nrm = Vector((math.cos(a) / rx, math.sin(a) / ry, 0)).normalized()
            t = Vector((-nrm.y, nrm.x, 0)); i0 = len(v); shade = rnd.uniform(.72, 1.2) if wild else (1.06 if (row + k) % 2 else .84); cc = [x * shade for x in lin(col)]
            z2 = z - h; out = Vector(((np.interp(z2, zs, xs) - rx) * math.cos(a), (np.interp(z2, zs, ys) - ry) * math.sin(a), 0))
            for u, q, o in ((-.5, 0, 0), (.5, 0, 0), (.55, -.6, .005), (.28, -1, .009), (-.28, -1, .009), (-.55, -.6, .005)):
                v.append(p + t * u * w + Vector((0, 0, q * h)) + nrm * o - out * q); c.append(cc)
            f.append(tuple(range(i0, i0 + 6)))
    return mesh(v, f, mat('#ffffff', .4, .45, vcol=True) if metal else mat('#ffffff', .95, vcol=True), par, cols=c, smooth=False)


def soldier(kind='swordsman', crew=False):
    """crew: a rider or driver in plain cream cotton, without shield or pouch."""
    before = set(bpy.data.objects)
    armoured = kind == 'swordsman'; worker = kind == 'villager'; bare = kind == 'archer'
    skin = mat('#c5824e', .6, noise=.05, scale=9)
    face = mat('#d8905a', .6)     # a touch lighter, and faintly glowing, so the turban's shade does not swallow it
    fb = next(n for n in face.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    fb.inputs['Emission Color'].default_value = (*lin('#d08550'), 1); fb.inputs['Emission Strength'].default_value = .13
    shade = mat('#8a5230', .8)
    cream, ochre, green = '#ead9b0', '#d6942a', '#3d7a3c'
    team = mat(TEAM, .8); teamd = mat('#9c009c', .9); gold = mat('#e0a838', .3, .75); steel = mat('#dfe8dc', .35, .3)
    leather = mat('#5b371d', .8); tan = mat('#7a4d2a', .8); hair = mat('#1d1410', .7)
    J = {}; rags = []
    root = J['root'] = joint(); body = J['body'] = joint(root)
    pel = J['pel'] = joint(body, (0, 0, HIPZ)); sp = J['spine'] = joint(pel, (0, 0, .05))
    # trunk: waist, ribs, chest, sloping shoulders
    trunk = [(-.05, .070, .094), (.02, .066, .090), (.09, .074, .103), (.165, .084, .121, .003), (.215, .078, .124, .001), (.250, .062, .104, -.004), (.275, .046, .068, -.008), (.300, .036, .043, -.008)]
    grow = lambda rings, g: [(z, x + g, y + g, *r) for z, x, y, *r in rings]
    loft(trunk, skin, sp, seg=28)
    if bare:      # chest muscles, breastbone, navel line, shoulder blades
        for y in (1, -1):
            ball(.052, skin, sp, (.046, y * .053, .172), (.74, 1.02, .72), (0, 12, y * 14)); ball(.045, skin, sp, (-.050, y * .058, .165), (.60, .9, 1.2))
            tube([(.077, y * .016, .136), (.079, y * .050, .133), (.066, y * .088, .146)], .0045, shade, sp, seg=6)
        tube([(.0835, 0, .185), (.078, 0, .13), (.0735, 0, .08), (.068, 0, .02)], .0035, shade, sp, seg=6)
        for z in (.055, .095): tube([(.070 + (z - .05) * .1, y * .030, z) for y in (-1, 0, 1)], .003, shade, sp, seg=5)
    coat = [(-.125, .112, .130), (-.08, .104, .124), (-.04, .092, .114), (0, .076, .100), (.05, .073, .098)]      # what hangs below the belt, in the pelvis frame
    if armoured:
        scales(sp, sorted(grow(trunk[:-1], .007)), .262, 8, .040, 17, '#cf9444', .050, .054)
        loft(grow(trunk[2:7], .004), leather, sp, sub=3)
        scales(pel, grow(coat, .006), .02, 3, .036, 20, '#cf9444', .048, .054); loft([(.05, .070, .094), (-.06, .092, .112), (-.115, .104, .122)], tan, pel)
    elif kind == 'spearman':     # quilted cotton coat
        scales(sp, sorted(grow(trunk[:-1], .007)), .262, 11, .029, 16, '#d8b678', .050, .036, False, False)
        dyed(grow([coat[4], coat[2], coat[1], coat[0]], .004), '#cfa666', pel, n=10, amp=.05, dark=.4)
        tube(ringpts(.050, .058, .280, .010, cx=-.004), .009, tan, sp, closed=True)
    elif worker:                 # short sleeveless cotton shirt
        col = '#efe3c4'; dyed(grow(trunk[:-1], .009)[::-1], col, sp, n=7, amp=.035, dark=.42, twist=.8)
        dyed([(.05, .080, .104), (-.03, .098, .120), (-.09, .112, .132)], col, pel, n=8, amp=.07, dark=.5, start=.4)
    if crew and bare: dyed(grow(trunk[:-1], .009)[::-1], '#efe3c4', sp, n=7, amp=.035, dark=.42)
    if bare:   # a green shawl over the left shoulder, wrapped once round the hips
        if not crew:
            path = [(.074, -.062, .035), (.088, -.020, .085), (.094, .030, .140), (.084, .078, .195), (.050, .100, .243), (-.005, .102, .262), (-.060, .086, .225), (-.092, .040, .150), (-.086, -.030, .070), (-.050, -.082, .030)]
            for k, r in ((-1, .013), (0, .017), (1, .014)): tube([(x + k * .002, y + k * .016, z - k * .010) for x, y, z in spline(path, 3)], r, mat(green if k else '#2c5e2e', .95), sp)
        dyed([(.05, .078, .102), (-.03, .092, .116), (-.12, .104, .128)], green if not crew else '#efe3c4', pel, n=9, amp=.07, dark=.5, start=.4)
        a, b = Vector((-.105, .055, .00)), Vector((-.128, -.085, .27))      # quiver on the back, strap across the chest
        rod(a, b, .032, leather, sp, .040); rod(b - (b - a) * .10, b, .043, gold, sp); rod(a, a + (b - a) * .08, .035, gold, sp)
        for k in range(6):
            o = Vector((.020 * math.cos(k * 1.05), .020 * math.sin(k * 1.05), 0)); q = b + (b - a) * .26 + o * 1.5
            rod(b + o, q, .005, leather, sp); rod(b + (q - b) * .40, q, .012, mat('#fff4dc', .9), sp, .009, seg=6)
        tube([(.072, .080, .02), (.093, .040, .09), (.098, -.015, .155), (.080, -.075, .215), (.02, -.098, .262), (-.075, -.090, .245)], .009, leather, sp)
    if kind in ('spearman', 'villager') and not crew:   # belt pouch
        box(.040, .050, .056, (.070, -.098, -.040), leather, pel, (0, 0, -40)); box(.045, .055, .018, (.072, -.100, -.018), tan, pel, (0, 0, -40))
    # team sash; its ends and the dhoti's front pleat hang from a hinge that the thighs push forward
    sr = .012 if bare or worker else .018
    for dz, rr in ((.022, .013), (.038, .014), (.053, .012)): tube(ringpts(.076 + sr * .8, .098 + sr, dz, .005), rr, team, pel, closed=True)
    ball(.022, team, pel, (.088, .048, .036), (.8, 1.2, 1))
    fl = J['flap'] = joint(pel, (.0, 0, -.01)); fx = .100 if bare or worker else .108
    for y, w, l in ((.046, .017, .165), (.066, .014, .125)):
        loft([(.045, .010, w * .6, fx - .012, y), (-.04, .009, w, fx + .002, y), (-l, .008, w * 1.35, fx + .004, y + .004)], team, fl, sq=3, seg=14, sub=3)
    dh, hem = {'swordsman': (cream, .262), 'spearman': (cream, .240), 'archer': (cream, .262), 'villager': (ochre, .215)}[kind if not crew else 'spearman']
    edge = {'swordsman': '#a8632c', 'archer': '#3d7a3c'}.get(kind if not crew else '')
    p = np.array([-1, -.6, -.2, .2, .6, 1.]); v, f, c = [], [], []; hh = min(hem + .02, .275)      # the fan of pleats between the knees
    for i in range(5):
        t = i / 4
        for j, u in enumerate(np.linspace(-1, 1, 15)):
            z = math.cos(j * math.pi); v.append((fx - .020 + .004 * t + .008 * z * t, u * (.020 + .026 * t) - .012, .01 - hh * t - .012 * abs(u) * t)); c.append(np.array(lin(dh)) * (1.02 if j % 2 == 0 else .50))
            if i: k = len(v) - 1; f += [(k - 16, k - 15, k, k - 1)] if j else []
    rags.append(mesh(v, f, mat('#ffffff', .95, vcol=True), fl, cols=c, smooth=False))
    if armoured: tube(ringpts(.050, .062, .272, .010, cx=-.004), .009, gold, sp, closed=True)
    # neck and head: brow, nose, cheekbones, jaw, ears
    nk = J['neck'] = joint(sp, (-.006, 0, .292))
    loft([(-.040, .044, .050), (-.012, .036, .037), (.030, .033, .034, .004), (.070, .034, .034, .006)], skin, nk)
    hd = J['head'] = joint(nk, (.012, 0, .088))
    loft([(-.066, .014, .016, .042), (-.056, .032, .031, .030), (-.032, .050, .043, .016), (.004, .064, .052, .005), (.040, .070, .056, -.002), (.072, .060, .050, -.005), (.094, .034, .030, -.006), (.100, .010, .010, -.006)], face, hd, sub=4, seg=24)
    loft([(-.016, .010, .013, .070), (-.008, .015, .012, .068), (.012, .010, .008, .066), (.026, .006, .007, .064)], face, hd, sub=3, seg=10)       # nose
    tube([(.069, 0, -.025), (.067, .020, -.028), (.056, .034, -.032)], .0065, hair, hd); tube([(.069, 0, -.025), (.067, -.020, -.028), (.056, -.034, -.032)], .0065, hair, hd)
    if armoured or kind == 'spearman' and crew:   # short beard along the jaw, leaving the cheeks clear
        loft([(-.080, .014, .015, .046), (-.066, .034, .032, .034), (-.046, .034, .044, .022), (-.026, .012, .046, .004)], hair, hd, sub=4)
    for y in (1, -1):
        ball(.0085, hair, hd, (.0615, y * .021, .006), (.55, 1.15, .75), seg=8)
        tube([(.0665, y * .010, .021), (.065, y * .024, .0235), (.053, y * .040, .018)], .0050, hair, hd, seg=6)
        ball(.015, face, hd, (.050, y * .029, -.012), (.7, .8, .7), seg=8)
        ball(.015, face, hd, (-.002, y * .054, -.002), (.75, .45, 1.2), seg=8)
        if not worker: ball(.0065, gold, hd, (.002, y * .058, -.022), seg=6)
        tube([(.030, y * .052, .034), (.026, y * .053, .008), (.022, y * .051, -.014)], .006, hair, hd, seg=6)      # sideburn
    ball(.058, hair, hd, (-.022, 0, .010), (.95, .98, 1.0))
    # headgear, all in team cloth: low wraps close to the skull, each unit with its own shape
    n = 28; wrap = lambda z, rx, ry, r, tl, sd, m=team: tube([(-.004 + rx * math.cos(a), ry * math.sin(a), z + tl * math.cos(a) + sd * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))], r, m, hd, closed=True)
    tail = lambda y, l, w: loft([(.055, .008, w * .7, -.072, y), (.0, .008, w, -.088, y), (-l, .007, w * 1.25, -.094, y * 1.3)], team, hd, sq=3, seg=12, sub=3)
    if bare and not crew:     # headband and hair knot
        wrap(.044, .069, .057, .0115, .012, 0); wrap(.056, .068, .055, .010, .002, .006); ball(.060, hair, hd, (-.008, 0, .050), (1.10, .95, .95))
        ball(.030, hair, hd, (-.042, 0, .108), (1.05, 1, .95)); tube(ringpts(.020, .020, .092, .010, n=12, cx=-.036), .008, team, hd, closed=True); tail(.016, .075, .012); tail(-.012, .05, .010)
    else:
        ball(.056, teamd, hd, (-.008, 0, .060), (1.08, .93, .84))
        for q in ((.047, .066, .055, .0125, .016, .007), (.057, .067, .056, .0095, .008, -.004, teamd), (.067, .062, .052, .0125, -.002, -.012), (.082, .045, .038, .0130, .004, .008), (.092, .024, .021, .009, 0, -.003)): wrap(*q)
        if armoured or crew: ball(.024, team, hd, (.022, .046, .078), (1.05, .90, 1.0)); tube(ringpts(.018, .012, .066, .008, n=12, cx=.020, cy=.042), .006, teamd, hd, closed=True); tail(.012, .07, .015); ball(.010, gold, hd, (.066, 0, .074)); rod((.064, 0, .074), (.058, 0, .108), .0045, gold, hd, .001)
        elif worker: ball(.017, team, hd, (-.066, .020, .070)); tail(.018, .085, .013)
        else: ball(.025, team, hd, (.006, .054, .070), (1.15, .85, 1)); tail(.030, .05, .013)
    # arms
    for s, sd in ((1, 'L'), (-1, 'R')):
        sh = J['arm' + sd] = joint(sp, (-.004, s * SHY, SHZ))
        loft([(.036, .016, .016, 0, -s * .008), (.024, .034, .032, 0, -s * .002), (-.008, .041, .037), (-.045, .040, .036, .001), (-.095, .034, .031, .004), (-.135, .033, .029, .004), (-.180, .027, .026, .001), (-.225, .025, .025)], skin, sh, sub=4)
        if armoured:   # shoulder guards
            for k in range(3):
                loft([(.046 - k * .026, .022 + k * .013, .021 + k * .012, 0, 0), (.014 - k * .026, .046 + k * .0015, .043 + k * .0015, 0, s * .002)], mat('#b98a3e', .4, .5), sh, sub=2)
        if worker or crew: dyed([(.044, .022, .022), (.022, .037, .035), (-.02, .0435, .040), (-.065, .044, .040)], '#efe3c4' if kind != 'spearman' else '#cfa666', sh, n=6, amp=.05, dark=.4)
        elif not armoured: tube(ringpts(.037, .034, -.085, n=14, cx=.003), .006, gold, sh, closed=True)
        el = J['el' + sd] = joint(sh, (0, 0, -UARM))
        loft([(.022, .020, .020), (.006, .0265, .0265), (-.030, .0315, .030, .003), (-.065, .0295, .0275, .003), (-.115, .021, .020), (-.150, .0165, .016), (-.175, .016, .016)], skin, el, sub=4)
        if not worker: loft([(-.080, .0305, .0285, .002), (-.115, .0265, .0250, .001), (-.148, .0225, .0215)], leather, el, sub=3)
        ha = J['hand' + sd] = joint(el, (0, 0, -FARM))
        grip = not (worker and not crew and False)
        loft([(.040, .016, .014), (.020, .023, .017), (-.004, .029, .020), (-.026, .028, .021), (-.042, .018, .016)], skin, ha, sub=3, seg=14)
        tube([(.014, -s * .012, .024), (.028, -s * .018, .006), (.026, -s * .014, -.014)], [.009, .010, .008], skin, ha, seg=6)
        for k in range(4): tube([(.020 - k * .013, s * .013, -.018), (.020 - k * .013, s * .004, -.043), (.020 - k * .013, -s * .012, -.040)], .0075, skin, ha, seg=6)
    # shield on the left forearm, facing outwards: round for the swordsman, long and narrow for the spearman
    if kind in ('swordsman', 'spearman') and not crew:
        sh = joint(J['elL'], (.0, .038, -.105)); W, H = (.150, .150) if armoured else (.205, .105)       # x runs up the body when the arm is bent
        v, f = [(0, .045, 0)], []; ns, nr = 28, 5
        for r in range(1, nr + 1):
            for k in range(ns):
                a, q = 2 * math.pi * k / ns, r / nr; v.append((W * q * math.cos(a), .045 * (1 - q * q), H * q * math.sin(a)))
        for k in range(ns):
            f.append((0, 1 + (k + 1) % ns, 1 + k))
            for r in range(nr - 1):
                a, b = 1 + r * ns + k, 1 + r * ns + (k + 1) % ns; f.append((a, b, b + ns, a + ns))
        mesh(v, f, team, sh); mesh([(x, y - .012, z) for x, y, z in v], [q[::-1] for q in f], leather, sh)
        tube([(W * math.cos(a), 0, H * math.sin(a)) for a in (2 * math.pi * i / 32 for i in range(32))], .012, gold if armoured else tan, sh, closed=True)
        if armoured:
            ball(.032, gold, sh, (0, .042, 0), (1, .6, 1))
            for a in (45, 135, 225, 315): ball(.012, gold, sh, (.092 * math.cos(R(a)), .030, .092 * math.sin(R(a))), seg=8)
        else:
            tube([(x * W, .050 - .045 * x * x, 0) for x in np.linspace(-.96, .96, 9)], .010, tan, sh); ball(.022, gold, sh, (0, .046, 0), (1.3, .6, 1))
    def sword(par):   # straight broad blade, points forward from the fist
        g = joint(par, (0, 0, -.018))
        rod((-.055, 0, 0), (.045, 0, 0), .010, leather, g); ball(.017, gold, g, (-.062, 0, 0)); box(.016, .020, .086, (.044, 0, 0), gold, g)
        w, t = .029, .008; L_ = .47
        v = [(.05, 0, w), (.05, t, 0), (.05, 0, -w), (.05, -t, 0), (L_ - .08, 0, w * 1.05), (L_ - .08, t, 0), (L_ - .08, 0, -w * 1.05), (L_ - .08, -t, 0), (L_, 0, 0)]
        mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False)
        return g
    bamboo = mat('#d99a2e', .6)
    def pole(g, a, b, r):   # bamboo with darker joints
        rod((a, 0, 0), (b, 0, 0), r, bamboo, g)
        for k in range(1, 8):
            x = a + (b - a) * k / 8; rod((x - .006, 0, 0), (x + .006, 0, 0), r * 1.35, mat('#8f5c18', .7), g)
    def spear(par):
        g = joint(par, (0, 0, -.018)); pole(g, -.60, .58, .0115)
        rod((.55, 0, 0), (.61, 0, 0), .018, leather, g)
        v = [(.60, 0, .012), (.60, .010, 0), (.60, 0, -.012), (.60, -.010, 0), (.645, 0, .032), (.645, .012, 0), (.645, 0, -.032), (.645, -.012, 0), (.77, 0, 0)]
        mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False)
        return g
    def haft(par, a=-.16, b=.36):
        g = joint(par, (0, 0, -.018)); rod((a, 0, 0), (b, 0, 0), .0125, mat('#8a5a30', .8), g); return g
    def axe(par):
        g = haft(par); v = [(x, y, z) for y in (-.010, .010) for x, z in ((.290, .03), (.345, .03), (.345, -.03), (.375, -.100), (.262, -.100), (.290, -.03))]
        mesh(v, [tuple(range(6)), tuple(range(6, 12))[::-1]] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)], steel, g, smooth=False); return g
    def pick(par):
        g = haft(par); tube([(.29, 0, -.15), (.33, 0, -.075), (.345, 0, 0), (.33, 0, .075), (.29, 0, .15)], [.006, .016, .021, .016, .006], steel, g); return g
    def hammer(par):
        g = haft(par, -.06, .26); box(.070, .065, .135, (.235, 0, 0), mat('#a8794a', .8), g); return g
    J['strings'] = []
    def bow(par, held=True):
        g = joint(par, (0, 0, -.018)); xs = [k / 10 for k in range(-10, 11)]
        tube([(x * .54, 0, .13 * abs(x) ** 1.8 - .004) for x in xs], [.016 - .008 * abs(x) for x in xs], bamboo, g)
        rod((-.05, 0, 0), (.05, 0, 0), .020, leather, g)
        for x in (-.8, -.5, .5, .8): ball(.016, mat('#8f5c18', .7), g, (x * .54, 0, .13 * abs(x) ** 1.8 - .004), (.5, 1, 1), seg=8)
        cord = mat('#f3ead2', .9)
        for q, z in enumerate((.126, .24, NOCK) if held else (.126,)):
            o = [rod((e * .54, 0, .126), (0, 0, z), .0065, cord, g, seg=5) for e in (-1, 1)]
            if q:
                o += [rod((0, 0, z), (0, 0, z - .46), .0065, leather, g, seg=6), rod((0, 0, z - .46), (0, 0, z - .51), .013, steel, g, .001, seg=6),
                      rod((0, 0, z - .01), (0, 0, z - .08), .012, mat('#fff4dc', .9), g, seg=5)]
            if held: J['strings'].append(o)
        return g
    make = {'swordsman': {'sword': sword}, 'spearman': {'spear': spear}, 'archer': {'bow': bow}, 'villager': {'axe': axe, 'pick': pick, 'hammer': hammer}}[kind]
    J['items'] = {n: fn(J['handL' if n == 'bow' else 'handR']) for n, fn in make.items()}
    J['loose'] = joint() if kind == 'villager' else bow(None, False) if kind == 'archer' else list(make.values())[0](None)
    # legs: draped thigh, knee, calf, a foot of real length
    for s, sd in ((1, 'L'), (-1, 'R')):
        hp = J['hip' + sd] = joint(pel, (0, s * .054, -.03))
        rags.append(dyed([(.055, .050, .050), (.01, .060, .056), (-.06, .068, .061, .001), (-.14, .065, .059, .001), (-hem + .02, .056, .054, .002), (-hem, .057, .055, .002)], dh, hp, n=8, amp=.07, dark=.5, start=.25, border=edge))
        loft([(-.12, .056, .052), (-.18, .050, .046, .001), (-.24, .040, .038, .002), (-.27, .037, .035, .003), (-.300, .034, .033, .001)], skin, hp, sub=3)
        ball(.021, skin, J.setdefault('kn' + sd, joint(hp, (0, 0, -THIGH))), (.020, 0, .002), (.8, 1, 1.1), seg=10); kn = J['kn' + sd]
        loft([(.026, .030, .030), (.006, .0355, .034, .001), (-.025, .034, .032, .000), (-.070, .042, .037, -.009), (-.110, .038, .034, -.009), (-.165, .026, .025, -.004), (-.215, .0195, .019, -.001), (-.245, .0195, .019), (-.268, .022, .021)], skin, kn, sub=4)
        an = J['an' + sd] = joint(kn, (0, 0, -SHIN)); tq = joint(an); tq.rotation_euler = (0, 0, R(s * 5)); tq.scale = (.93, .95, 1)
        sweep([(-.046, -.030, .012, .011), (-.036, -.026, .022, .020), (-.008, -.014, .023, .029), (.030, -.020, .026, .022), (.072, -.031, .032, .014), (.104, -.036, .032, .0095), (.128, -.038, .024, .007), (.136, -.039, .012, .004)], skin, tq, sub=3, seg=14)
        sweep([(-.050, -.047, .014, .006), (-.036, -.047, .025, .008), (.030, -.047, .029, .008), (.090, -.047, .037, .008), (.130, -.047, .028, .008), (.144, -.047, .014, .006)], leather, tq, sub=2, seg=10)
        tube([(.070, y * .034, -.044 + .032 * (1 - y * y)) for y in (-1, -.5, 0, .5, 1)], .0065, leather, tq, seg=6); tube([(.070, 0, -.014), (.104, 0, -.030)], .0055, leather, tq, seg=6)
        if not worker: tube(ringpts(.024, .023, .004, n=12), .006, gold if armoured else leather, tq, closed=True)
    bones(J)
    root.scale = (SCALE,) * 3
    J['loose'].scale = (SCALE,) * 3
    J['meshes'] = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    J['co'] = {}
    for o in J['meshes']:
        a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a)
        J['co'][o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
    def under(o, anc):
        while o:
            if o == anc: return True
            o = o.parent
    J['skipz'] = {o.name for o in J['meshes'] if under(o, J['loose']) or any(under(o, g) for g in J['items'].values())}
    J['rags'] = {o.name for o in rags} | {o.name for o in J['meshes'] if o.data.materials[0] == team and under(o, pel) and not under(o, sp)}
    J['pool'] = pool(); J['kind'] = kind
    return J


def bones(J):
    """The skeleton that a fallen body decays to, hung on the same joints as the flesh. Thick, so it reads at this size."""
    before = set(bpy.data.objects)
    bone = mat('#f1e6c8', .8); dark = mat('#2a1d12', 1)
    pel, sp, hd = J['pel'], J['spine'], J['head']
    for y in (1, -1):
        ball(.046, bone, pel, (-.01, y * .046, .0), (.55, 1, 1.0), (y * 25, 0, 0), seg=12)
    tube([(-.040, 0, -.05), (-.040, 0, .10), (-.045, 0, .20), (-.022, 0, .36)], .018, bone, sp)
    for k in range(6):   # ribs, open at the front
        z = .238 - k * .034; rx, ry = .064 + .005 * k - .0022 * k * k, .084 + .009 * k - .0030 * k * k
        for y in (1, -1):
            tube([(-.040 + rx * (1 - math.cos(a)), y * ry * math.sin(a), z - .010 * a) for a in (R(q) for q in (0, 30, 60, 90, 120, 148))], .0095, bone, sp)
    loft([(.03, .044, .066), (.14, .054, .078), (.23, .038, .058)], dark, sp, sub=2)     # the hollow behind the ribs
    rod((.075, 0, .230), (.082, 0, .085), .012, bone, sp)
    for y in (1, -1): rod((.05, y * .018, .245), (-.005, y * SHY, .240), .011, bone, sp)
    ball(.057, bone, hd, (-.004, 0, .040), (1.15, .95, 1.0)); box(.052, .054, .046, (.032, 0, -.018), bone, hd); box(.044, .048, .018, (.032, 0, -.054), bone, hd)
    box(.012, .042, .007, (.056, 0, -.042), dark, hd)
    for y in (1, -1): ball(.017, dark, hd, (.052, y * .023, .018), (.7, 1, 1), seg=10)
    ball(.008, dark, hd, (.060, 0, -.006), seg=8)
    def long(par, z, r):
        rod((0, 0, 0), (0, 0, z), r, bone, par); ball(r * 1.7, bone, par, (0, 0, 0), seg=10); ball(r * 1.6, bone, par, (0, 0, z), seg=10)
    for sd in 'LR':
        long(J['arm' + sd], -UARM + .012, .0125); long(J['el' + sd], -FARM + .045, .0110)
        for k in (-1, 0, 1): rod((0, 0, .035), (.012, k * .018, -.045), .0065, bone, J['hand' + sd])
        long(J['hip' + sd], -THIGH + .012, .0155); long(J['kn' + sd], -SHIN + .012, .0135)
        for k in (-1, 0, 1): rod((-.02, k * .006, -.020), (.115, k * .022, -.042), .0080, bone, J['an' + sd])
    J['bones'] = {o.name for o in bpy.data.objects if o not in before}


def pool():
    n = 40; v = [(0, 0, 0)]
    for k in range(n):
        a = 2 * math.pi * k / n; r = 1 + .16 * math.sin(a * 3 + 1) + .10 * math.sin(a * 5 + 2) + .08 * math.sin(a * 8)
        v.append((r * math.cos(a), r * math.sin(a), 0))
    o = mesh(v, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], mat('#a50d0a', .35), smooth=False)
    for x, y, r in ((1.35, .3, .13), (-1.2, .75, .10), (.4, -1.35, .12), (1.15, -.8, .08), (-.9, -1.05, .07)):   # drops round the edge
        ball(r, mat('#a50d0a', .35), o, (x, y, 0), (1, 1, .01), seg=10)
    return o


# A pose: body lean/turn plus joint angles in degrees. Arms: (swing forward, away from body, turn across body).
# foot=1 plants the feet instead: gL/gR are ankle positions (ahead, left, lift), tL/tR toes-out, fL/fR heel raised (+) or toes raised (-).
# armR/armL=1 put the fist on a point oR/oL (ahead, left, height) with the elbow towards vR/vL. pr/py tip and turn the pelvis.
BASE = dict(pitch=0, roll=0, yaw=0, x=0, y=0, dz=0, sp=4, sy=0, sr=0, pr=0, py=0, head=0, hy=0, hr=0, aR=(14, 20, -30), eR=62, wR=-14, aL=(18, 14, -34), eL=74, wL=0, draw=0, ikR=0, ikL=0, ax=(0, 0, 0),
            hL=(4, 5), hR=(-4, 5), kL=4, kR=6, loose=0, foot=0, gL=(.02, .07, 0), gR=(-.02, -.07, 0), tL=6, tR=6, fL=0, fR=0,
            armR=0, armL=0, oR=(.2, -.2, .8), oL=(.2, .1, .8), vR=(-.5, -.5, -1), vL=(-.2, .5, -1))


def P(**k):
    d = dict(BASE); d.update(k); return d


STAND = dict(foot=1, y=-.022, pr=-4, sr=5, py=6, sy=-8, sp=3, dz=.001, gR=(-.030, -.066, 0), gL=(.060, .078, 0), tR=10, tL=22, head=0, hy=4, hr=2)     # weight on the right leg, left knee eased


def step(q):
    """One foot through a stride, q 0..1 from heel strike: (ahead, lift, heel angle)."""
    S, st = .185, .60
    if q < st:
        x = S - 2 * S * q / st; f = -16 * max(0, 1 - q / .10) + 30 * max(0, (q - .40) / (st - .40)) ** 1.4; return x, 0, f
    u = (q - st) / (1 - st); e = u * u * (3 - 2 * u)
    return -S + 2 * S * e, .060 * math.sin(math.pi * u) ** 1.2 * (1 - .3 * u), 30 + (52 * u if u < .3 else 15.6 - (u - .3) / .7 * 61.6)


def walk(n):
    out = []
    for i in range(n):
        q = i / n; s, c = math.cos(2 * math.pi * q), math.sin(2 * math.pi * q)     # s: +1 as the left heel strikes
        (lx, lz, lf), (rx, rz, rf) = step(q), step((q + .5) % 1)
        w = math.sin(2 * math.pi * (q - .05))                                      # weight: over the left foot first
        out.append(P(foot=1, sp=6, dz=.003, y=.016 * w, pr=3 * w, sr=-3 * w, py=-7 * s, sy=14 * s, hy=-6 * s, head=-3, gL=(lx, .048, lz), fL=lf, gR=(rx, -.048, rz), fR=rf, tL=5, tR=5,
                     aR=(8 + 22 * s, 12, -14), eR=30 + 10 * s, aL=(6 - 22 * s, 12, -14), eL=30 - 10 * s))
    return out


_G = dict(foot=1, armR=1, armL=1)
_U = dict(vL=(-.1, .5, -1), vR=(-.4, -.7, -.7))
ATTACK = [(0, P(**_G, **_U, sp=6, sy=-10, hy=8, dz=.03, gL=(.13, .07, 0), gR=(-.13, -.08, 0), tL=4, tR=34, oR=(.17, -.22, .78), ax=(.60, -.10, .85), oL=(.17, -.03, .80))),
          (.28, P(**_G, **_U, sp=-5, sy=-36, hy=28, head=4, x=-.05, dz=.05, gL=(.16, .07, 0), gR=(-.13, -.08, 0), tL=4, tR=40, fL=-4, oR=(-.08, -.25, 1.14), ax=(-.45, -.20, .88), oL=(.21, .00, .86))),
          (.42, P(**_G, **_U, sp=-9, sy=-42, hy=32, head=6, x=-.06, dz=.05, gL=(.20, .07, .03), gR=(-.13, -.08, 0), tL=4, tR=40, fL=-10, oR=(-.09, -.23, 1.22), ax=(-.72, -.18, .66), oL=(.23, .02, .88))),
          (.60, P(**_G, **_U, sp=17, sy=26, hy=-18, head=-8, x=.09, dz=.09, gL=(.30, .07, 0), gR=(-.13, -.08, 0), tL=2, tR=36, fR=22, oR=(.44, -.07, .88), ax=(.96, .05, .22), oL=(.06, .20, .74))),
          (.74, P(**_G, **_U, sp=24, sy=36, hy=-24, head=-12, x=.11, dz=.11, gL=(.30, .07, 0), gR=(-.13, -.08, 0), tL=2, tR=36, fR=30, oR=(.40, .03, .66), ax=(.84, .22, -.46), oL=(.02, .24, .72))),
          (1, P(**_G, **_U, sp=9, sy=4, hy=-2, x=.03, dz=.05, gL=(.18, .07, 0), gR=(-.13, -.08, 0), tL=4, tR=34, fR=6, oR=(.26, -.17, .74), ax=(.80, -.05, .55), oL=(.15, .04, .78)))]

DIE = [(0, P(sp=6)),
       (.16, P(sp=-22, pitch=-6, sy=14, head=-22, aR=(50, 60, 0), eR=40, aL=(30, 58, 0), eL=40, hL=(16, 8), kL=20, hR=(-12, 8), kR=30)),
       (.36, P(sp=-14, pitch=-16, sy=18, roll=6, head=-26, aR=(70, 72, 0), eR=36, wR=30, aL=(44, 66, 0), eL=34, hL=(52, 12), kL=82, hR=(34, 14), kR=94)),
       (.58, P(sp=-4, pitch=-58, sy=10, roll=8, x=.22, head=-10, aR=(96, 74, 0), eR=28, aL=(70, 70, 0), eL=30, hL=(56, 16), kL=78, hR=(26, 18), kR=64, loose=1)),
       (.78, P(sp=4, pitch=-90, sy=0, roll=4, x=.42, head=-6, aR=(20, 84, 0), eR=16, aL=(14, 62, 0), eL=26, hL=(40, 18), kL=70, hR=(6, 20), kR=16, loose=1)),
       (1, P(sp=2, pitch=-90, sy=4, roll=0, x=.46, head=4, hy=34, aR=(-4, 100, 0), eR=30, aL=(-4, 44, 0), eL=34, hL=(26, 22), kL=58, hR=(0, 12), kR=8, loose=1))]


def at(keys, t):
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); mix = lambda p, q: p + (q - p) * u
            return {k: tuple(map(mix, a[k], b[k])) if isinstance(a[k], tuple) else mix(a[k], b[k]) for k in a}
    return keys[-1][1]


SPEAR_UP, BOW_UP = (.06, -.05, 1), (.03, .05, 1)     # which way a carried spear or bow points (ahead, left, up)
SHIELD = dict(aL=(20, 12, -30), eL=72)


def spear_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.cos(2 * math.pi * i / NW); p.update(armR=1, oR=(.19 + .05 * s, -.20, .76), vR=(-.6, -.5, -1), sy=p['sy'] * .5, **SHIELD); p['ax'] = (.16, -.06, 1); out.append(p)
    return out


def sword_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.cos(2 * math.pi * i / NW); p.update(armR=1, oR=(.13 + .10 * s, -.235, .68 + .03 * s), vR=(-.8, -.4, -.8), ax=(.62, -.22, .75 + .1 * s), **SHIELD); out.append(p)
    return out


def bow_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.cos(2 * math.pi * i / NW); p.update(armL=1, oL=(.12 - .07 * s, .215, .66), vL=(-.8, .5, -.8)); p['ax'] = (.30, .06, .95); out.append(p)
    return out


def thrust(t, up, o, **k):
    return t, P(foot=1, armR=1, ax=up, oR=o, gR=(-.15, -.08, 0), tL=4, tR=38, **k)


_S = dict(aL=(30, 14, -26), eL=78)
SPEAR_ATTACK = [thrust(0, (.75, -.06, .60), (.14, -.21, .76), sp=6, sy=-14, hy=10, dz=.03, gL=(.14, .07, 0), vR=(-1, -.5, -.6), **_S),
                thrust(.30, (1, .06, .02), (-.16, -.25, .74), sp=2, sy=-44, hy=36, x=-.05, dz=.06, gL=(.18, .07, 0), fL=-5, vR=(-.7, -1, -.6), **_S),
                thrust(.42, (1, .06, -.01), (-.20, -.26, .75), sp=0, sy=-50, hy=42, x=-.07, dz=.06, gL=(.22, .07, .03), fL=-10, vR=(-.7, -1, -.6), **_S),
                thrust(.62, (1, .03, -.06), (.50, -.09, .81), sp=18, sy=34, hy=-24, head=-8, x=.10, dz=.10, gL=(.34, .07, 0), fR=24, vR=(-.3, -.8, -.6), **_S),
                thrust(.76, (1, .03, -.08), (.49, -.09, .79), sp=19, sy=34, hy=-24, head=-8, x=.11, dz=.105, gL=(.34, .07, 0), fR=26, vR=(-.3, -.8, -.6), **_S),
                thrust(1, (.85, -.02, .42), (.20, -.20, .78), sp=8, sy=-4, hy=2, x=.02, dz=.05, gL=(.20, .07, 0), vR=(-1, -.5, -.6), **_S)]

_B = dict(foot=1, armL=1, armR=1, gL=(.14, .05, 0), gR=(-.14, -.05, 0), tL=14, tR=72, py=-30, vL=(-.1, .5, -1), vR=(-1, -.8, .35), dz=.018)
ARCHER_ATTACK = [(0, P(**_B, sp=3, sy=-14, hy=30, ax=(.12, .06, 1), oL=(.26, .10, .74), oR=(.12, -.14, .72))),
                 (.20, P(**_B, sp=2, sy=-38, hy=58, ax=(.06, .10, 1), oL=(.42, .03, .90), oR=(.10, -.08, .86), draw=.5, ikR=1)),
                 (.52, P(**_B, sp=-3, sy=-48, hy=70, ax=(0, .10, 1), oL=(.52, -.02, .965), oR=(.05, -.05, .96), draw=1, ikR=1)),
                 (.60, P(**_B, sp=-3, sy=-48, hy=70, ax=(0, .10, 1), oL=(.52, -.02, .965), oR=(.05, -.05, .96), draw=1, ikR=1)),
                 (.64, P(**_B, sp=-3, sy=-50, hy=72, ax=(.10, .10, 1), oL=(.52, -.02, .955), oR=(-.05, -.13, .97))),
                 (.80, P(**_B, sp=0, sy=-40, hy=60, ax=(.14, .10, 1), oL=(.46, .02, .90), oR=(-.02, -.17, .90))),
                 (1, P(**_B, sp=3, sy=-16, hy=32, ax=(.12, .06, 1), oL=(.28, .10, .76), oR=(.12, -.14, .74)))]

_L = dict(foot=1, armR=1, ikL=1, gR=(-.12, -.09, 0), tL=8, tR=32, vR=(-.4, -.8, -.6), vL=(.5, .6, -1))
CHOP = [(0, P(**_L, sp=12, sy=-4, dz=.05, gL=(.15, .08, 0), oR=(.27, -.08, .76), ax=(.80, .02, .55))),
        (.36, P(**_L, sp=-5, sy=-32, hy=24, x=-.04, dz=.04, gL=(.15, .08, 0), oR=(.06, -.19, 1.09), ax=(-.36, -.30, .90))),
        (.50, P(**_L, sp=-8, sy=-36, hy=28, x=-.05, dz=.04, gL=(.15, .08, 0), fL=-4, oR=(.05, -.18, 1.15), ax=(-.55, -.34, .78))),
        (.66, P(**_L, sp=30, sy=14, hy=-8, head=-10, x=.03, dz=.13, gL=(.15, .08, 0), fR=14, oR=(.40, -.03, .54), ax=(.90, .06, -.30))),
        (.80, P(**_L, sp=31, sy=14, hy=-8, head=-10, x=.03, dz=.13, gL=(.15, .08, 0), fR=14, oR=(.39, -.03, .51), ax=(.90, .06, -.32))),
        (1, P(**_L, sp=14, sy=-2, dz=.06, gL=(.15, .08, 0), oR=(.28, -.08, .74), ax=(.84, .02, .48)))]
_F = dict(foot=1, armR=1, armL=1, x=-.10, dz=.36, gL=(.09, .10, 0), gR=(-.10, -.09, 0), tL=16, tR=22, fR=38, head=-14, vR=(-.3, -1, .1), vL=(-.3, 1, .1))
FORAGE = [(0, P(**_F, sp=46, sy=12, oR=(.44, -.03, .10), oL=(.24, .10, .34))),
          (.5, P(**_F, sp=38, sy=-12, oR=(.20, -.08, .38), oL=(.44, .06, .10))),
          (1, P(**_F, sp=46, sy=12, oR=(.44, -.03, .10), oL=(.24, .10, .34)))]
_H = dict(foot=1, armR=1, armL=1, gL=(.20, .09, 0), gR=(-.16, -.08, 0), tL=10, tR=24, fR=26, vR=(-.7, -.8, -.4), vL=(-.3, .8, -.6))      # left hand steadies the work
BUILD = [(0, P(**_H, sp=20, dz=.16, sy=-4, oR=(.26, -.16, .72), ax=(.75, .10, .60), oL=(.38, .10, .50))),
         (.45, P(**_H, sp=10, dz=.13, sy=-24, hy=16, oR=(.08, -.24, .98), ax=(-.40, -.10, .90), oL=(.36, .11, .52))),
         (.62, P(**_H, sp=27, dz=.17, sy=12, hy=-6, oR=(.40, -.06, .60), ax=(.93, .12, -.24), oL=(.38, .12, .47))),
         (1, P(**_H, sp=20, dz=.16, sy=-4, oR=(.26, -.16, .72), ax=(.75, .10, .60), oL=(.38, .10, .50)))]


NW, NA, ND, NR = 8, 8, 8, 5
# unit: animations in sheet order as (name, frames, item in hand, key poses)
SETS = {
    'swordsman': [('idle', 1, 'sword', None), ('walk', NW, 'sword', None), ('attack', NA, 'sword', ATTACK)],
    'spearman': [('idle', 1, 'spear', None), ('walk', NW, 'spear', None), ('attack', NA, 'spear', SPEAR_ATTACK)],
    'archer': [('idle', 1, 'bow', None), ('walk', NW, 'bow', None), ('attack', NA, 'bow', ARCHER_ATTACK)],
    'villager': [('idle', 1, '', None), ('walk', NW, '', None), ('attack', NA, 'axe', CHOP), ('mine', NA, 'pick', CHOP), ('forage', 6, '', FORAGE), ('build', 6, 'hammer', BUILD)],
}
for _k, _n in (('horseman', NW), ('chariot', NW), ('elephant', NW)): SETS[_k] = [('idle', 1, '', None), ('walk', _n, '', None), ('attack', NA, '', None)]
for _k in SETS: SETS[_k] += [('die', ND, None, DIE), ('rot', NR, None, None)]
for _k in SETS: SETS[_k] = [(n, c, it if it is not None else SETS[_k][0][2], q) for n, c, it, q in SETS[_k]]


def frames_of(kind): return [(n, i, c, it, q) for n, c, it, q in SETS[kind] for i in range(c)]


def frame_pose(kind, anim, i, n, keys):
    if anim == 'idle':
        if kind == 'spearman': return P(**STAND, armR=1, oR=(.13, -.235, .655), vR=(-.5, -.5, -1), ax=SPEAR_UP, **SHIELD)
        if kind == 'archer': return P(**STAND, armL=1, oL=(.10, .225, .575), vL=(-.7, .5, -.6), aR=(4, 10, -12), eR=22, ax=BOW_UP)
        if kind == 'villager': return P(**STAND, aR=(2, 9, -12), eR=16, aL=(6, 11, -14), eL=24)
        return P(**STAND, armR=1, oR=(.15, -.235, .635), vR=(-.7, -.5, -.8), ax=(.60, -.26, .78), **SHIELD)
    if anim == 'walk':
        return {'spearman': spear_walk, 'archer': bow_walk, 'swordsman': sword_walk}.get(kind, lambda: walk(NW))()[i]
    if anim == 'rot': return DIE[-1][1]
    if anim in ('forage', 'build'): return at(keys, i / n)      # loops, so the last frame leads back to the first
    p = dict(at(keys, i / (n - 1)))
    if anim == 'attack' and kind == 'archer':       # string and drawing hand snap between states
        p['ikR'] = 1. if p['ikR'] > .9 else 0.; p['draw'] = p['draw'] if p['ikR'] else 0
    return p


def reach(J, sd, target, pole):
    """Two-bone reach: put hand `sd` on a world point, elbow towards `pole`."""
    bpy.context.view_layer.update()
    up, el = J['arm' + sd], J['el' + sd]
    M = up.parent.matrix_world.inverted(); T = M @ target - up.location; pd = (M.to_3x3() @ pole).normalized()
    a, b = UARM, FARM + .012; d = min(max(T.length, .08), a + b - .004)
    e = math.pi - math.acos(max(-1, min(1, (a * a + b * b - d * d) / (2 * a * b))))
    h = Vector((b * math.sin(e), 0, -a - b * math.cos(e))).normalized(); x0 = Vector((0, 1, 0)); z0 = h.cross(x0)   # hand direction, bend axis; z0 points along the elbow side
    if Vector((0, 0, -a)).dot(z0) < 0: z0, x0 = -z0, -x0
    t = T.normalized(); z1 = (pd - t * pd.dot(t)).normalized(); x1 = z1.cross(t) if z0.cross(h).dot(x0) > 0 else -z1.cross(t)
    A = Matrix((h, x0, z0)).transposed(); B = Matrix((t, x1, z1)).transposed()
    up.rotation_euler = (B @ A.inverted()).to_euler(); el.rotation_euler = (0, -e, 0)
    bpy.context.view_layer.update()


def plant(J, p):
    """Two-bone legs onto planted feet, all in the figure's own frame. The pelvis sinks when a stride is too long for the legs."""
    I = J['root'].matrix_world.inverted(); feet = {}; sink = 0; L = THIGH + SHIN - .003
    for s, sd in ((1, 'L'), (-1, 'R')):
        x, y, z = p['g' + sd]; f = R(p['f' + sd]); q = Matrix.Rotation(R(s * p['t' + sd]), 3, 'Z'); r = q @ Matrix.Rotation(f, 3, 'Y')
        piv = Vector((.095 if f > 0 else -.045, 0, -SOLE)); A = Vector((x, y, SOLE + z)) + q @ piv - r @ piv     # roll over the ball of the foot, or the heel
        H = (I @ J['hip' + sd].matrix_world).translation; flat = (A - H).xy.length
        feet[sd] = (A, r, q @ Vector((1, 0, 0))); sink = max(sink, H.z - A.z - math.sqrt(max(L * L - flat * flat, .01)))
    J['pel'].location.z -= sink; bpy.context.view_layer.update()
    ahead = 0
    for sd, (A, r, pole) in feet.items():
        M = (I @ J['hip' + sd].matrix_world); H = M.translation; D = A - H; d = min(D.length, L); t = D.normalized()
        ca = (THIGH ** 2 + d * d - SHIN ** 2) / (2 * THIGH * d); n = (pole - t * pole.dot(t)).normalized()
        u = t * ca + n * math.sqrt(max(0, 1 - ca * ca)); z = -u; x = (n - z * n.dot(z)).normalized(); y = z.cross(x)
        B = Matrix((x, y, z)).transposed(); par = (I @ J['pel'].matrix_world).to_3x3().normalized(); J['hip' + sd].rotation_euler = (par.inverted() @ B).to_euler()
        k = math.pi - math.acos(max(-1, min(1, (THIGH ** 2 + SHIN ** 2 - d * d) / (2 * THIGH * SHIN)))); J['kn' + sd].rotation_euler = (0, k, 0)
        J['an' + sd].rotation_euler = ((B @ Matrix.Rotation(k, 3, 'Y')).inverted() @ r).to_euler(); ahead = max(ahead, math.degrees(math.atan2(u.x, -u.z)))
    return ahead


POOL = {('die', 5): .16, ('die', 6): .26, ('die', 7): .34, ('rot', 0): .42, ('rot', 1): .46, ('rot', 2): .46, ('rot', 3): .44, ('rot', 4): .34}


def apply(J, p, d, anim='idle', i=0, item='', seat=None, at=None):
    """Pose a figure. seat: world matrix to ride on. at: (ahead, left, lift) when lying or falling away from the origin."""
    e = lambda o, x=0, y=0, z=0: setattr(o, 'rotation_euler', (R(x), R(y), R(z)))
    J['root'].rotation_euler = (0, 0, R(-45 * d)); J['root'].location = (0, 0, 0); J['root'].scale = (SCALE,) * 3
    if seat: J['root'].matrix_basis = seat @ Matrix.Diagonal((SCALE, SCALE, SCALE, 1))
    stand = p['foot'] > .5 and not seat and not at
    J['body'].location = (p['x'], p['y'] if stand else 0, .605 - HIPZ if seat and p['hL'][0] > 40 else 0); e(J['body'], p['roll'], p['pitch'], p['yaw'])     # riders keep the saddle height mounted.py expects
    J['pel'].location.z = HIPZ - (p['dz'] if stand else 0); e(J['pel'], p['pr'] if stand else 0, 0, p['py'] if stand else 0)
    e(J['spine'], p['sr'], p['sp'], p['sy'] + (0 if stand else p['py'])); e(J['neck'], 0, p['head'] * .5 - p['sp'] * .25, p['hy'] * .5); e(J['head'], p['hr'], p['head'] * .5 - 7, p['hy'] * .5)
    for s, sd in ((1, 'L'), (-1, 'R')):
        a = p['a' + sd]; e(J['arm' + sd], s * a[1], -a[0], s * a[2] if stand else a[2]); e(J['el' + sd], 0, -p['e' + sd], 0)
        h = p['h' + sd]; e(J['hip' + sd], s * h[1], -h[0], 0); e(J['kn' + sd], 0, p['k' + sd], 0)
        e(J['an' + sd], 0, max(-35, min(35, h[0] - p['k' + sd])) * (1 if p['pitch'] > -40 else .2), 0)
    e(J['handR'], 0, p['wR'], 0); e(J['handL'], 0, p['wL'], 0)
    bpy.context.view_layer.update()
    ahead = plant(J, p) if stand else max(p['hL'][0], p['hR'][0]) if p['pitch'] > -40 else 4
    e(J['flap'], 0, -max(0, ahead - 4) * .85)
    face = (seat.to_3x3().normalized() if seat else Matrix.Rotation(R(-45 * d), 3, 'Z'))
    for sd in 'RL':
        if p['arm' + sd] > .5: bpy.context.view_layer.update(); reach(J, sd, J['body'].matrix_world @ Vector(p['o' + sd]), face @ Vector(p['v' + sd]))
    if p['ax'] != (0, 0, 0) and p['loose'] < .5:      # point the weapon or tool exactly, whatever the arm does
        bpy.context.view_layer.update()
        ha = J['handL' if J['kind'] == 'archer' else 'handR']; x = Vector(p['ax']).normalized()
        if J['kind'] == 'archer': z = Vector((-1, 0, 0))
        else: z = face.inverted() @ (ha.parent.matrix_world.to_3x3().normalized() @ Vector((0, 0, 1)))       # the fist stays in line with the forearm
        if abs(z.dot(x)) > .9: z = Vector((-x.z, 0, x.x)) if x.x > 0 else Vector((x.z, 0, -x.x))
        if J['kind'] == 'villager': z = Vector((-x.z, 0, x.x))                   # the cutting edge leads the swing
        y = z.cross(x).normalized(); z = x.cross(y)
        ha.rotation_euler = (ha.parent.matrix_world.to_3x3().normalized().inverted() @ face @ Matrix((x, y, z)).transposed()).to_euler()
    if p['ikR'] > .5:
        bpy.context.view_layer.update()
        z = NOCK if p['draw'] > .75 else .24
        reach(J, 'R', J['items']['bow'].matrix_world @ Vector((0, 0, z)), face @ Vector((-1, -.8, .35)))
    if p['ikL'] > .5 and item:
        bpy.context.view_layer.update()
        reach(J, 'L', J['items'][item].matrix_world @ Vector((LHOLD, 0, 0)), face @ Vector(p['vL']))
    # what shows: flesh or bones, item in the hand or on the ground
    rot = i if anim == 'rot' else -1; loose = p['loose'] > .5
    for o in J['meshes']: o.hide_render = (o.name in J['bones']) != (rot >= 3) and not (rot == 3 and o.name in J['rags'])
    for n, g in J['items'].items():
        for o in g.children: o.hide_render = loose or n != item or rot >= 3
    if J['strings'] and not loose:
        q = 0 if p['draw'] < .25 else 1 if p['draw'] < .75 else 2
        for k, st in enumerate(J['strings']):
            for o in st: o.hide_render = k != q
    for o in J['loose'].children: o.hide_render = not loose or rot == 4
    q = Matrix.Rotation(R(-45 * d), 4, 'Z')
    off = q @ Vector((*at[:2], 0)) if at else Vector()
    if at: J['root'].location = off
    J['loose'].location = off + q @ Vector((.20, -.58, .03)); J['loose'].rotation_euler = (R(88), 0, R(-45 * d + 28))
    bpy.context.view_layer.update()
    low = min((J['co'][o.name] @ np.array(o.matrix_world)[2]).min() for o in J['meshes'] if o.name not in J['skipz'] and not o.hide_render)
    if not seat: J['root'].location.z += -low + (at[2] if at else 0)
    r = 0 if seat or at else POOL.get((anim, i), 0); pl = J['pool']
    bpy.context.view_layer.update()
    c = J['spine'].matrix_world @ Vector((0, 0, .10))
    pl.location = (c.x, c.y, .004); pl.rotation_euler = (0, 0, R(-45 * d)); pl.scale = (max(r, .01),) * 3
    for o in [pl, *pl.children]: o.hide_render = not r
