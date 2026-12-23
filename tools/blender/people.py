"""The human figure, its clothes, tools and weapons, its skeleton, and every pose. Faces +X, stands 1.0 tall before SCALE."""
from core import *


# ------------------------------------------------------------------ the soldier (faces +X, stands 1.0 tall before scaling)
SCALE = 1.10       # figure scale; a man stands about 53 pixels tall


def soldier(kind='swordsman', crew=False):
    """crew: a rider or driver in plain cream cotton, without shield or pouch."""
    before = set(bpy.data.objects)
    armoured = kind == 'swordsman'
    skin = mat('#c98550', .6, noise=.06, scale=9)
    face = mat('#e29a62', .6)     # lighter, and faintly glowing, so the turban's shade does not swallow it
    fb = next(n for n in face.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    fb.inputs['Emission Color'].default_value = (*lin('#d98a52'), 1); fb.inputs['Emission Strength'].default_value = .16
    cloth, clothd = (mat('#dc9a22', .95), mat('#b87a16', .95)) if kind == 'villager' and not crew else (mat('#ead9b0', .95), mat('#c9b283', .95))
    team = mat(TEAM, .8); gold = mat('#e0a838', .3, .75); steel = mat('#e6ebf0', .35, .3)
    leather = mat('#5b371d', .8); hair = mat('#1d1410', .7)
    J = {}
    root = J['root'] = joint(); body = J['body'] = joint(root)
    pel = J['pel'] = joint(body, (0, 0, .50))
    # hips and dhoti
    loft([(-.10, .085, .125), (-.03, .098, .138), (.04, .088, .118), (.09, .078, .105)], cloth, pel)
    sp = J['spine'] = joint(pel, (0, 0, .06))
    loft([(-.03, .078, .104), (.05, .080, .108), (.14, .094, .138, .004), (.21, .092, .150, .002), (.26, .070, .120, -.004), (.295, .040, .058, -.004)],
         mat('#5a4426', .7), sp)
    # scale armour: overlapping bronze plates laid in rows round the trunk
    if armoured or kind == 'spearman':
     plate = '#cf9440' if armoured else '#d8b274'
     v, f, c = [], [], []
     prof = lambda z: np.interp(z, [-.03, .05, .14, .21, .26], [.081, .083, .098, .096, .074]), \
                     lambda z: np.interp(z, [-.03, .05, .14, .21, .26], [.107, .111, .142, .154, .124])
     for row in range(9):
         z = .245 - row * .034; nn = 20
         for k in range(nn):
             a = 2 * math.pi * (k + .5 * (row % 2)) / nn
             rx, ry = prof[0](z) + .004, prof[1](z) + .004
             p = Vector((rx * math.cos(a), ry * math.sin(a), z)); nrm = Vector((math.cos(a) / rx, math.sin(a) / ry, 0)).normalized()
             t = Vector((-nrm.y, nrm.x, 0)); i0 = len(v)
             shade = rnd.uniform(.75, 1.2) if armoured else (1.08 if (row + k) % 2 else .80); col = [x * shade for x in lin(plate)]
             for u, w, o in ((-.5, 0, 0), (.5, 0, 0), (.55, -.6, .008), (.28, -1, .013), (-.28, -1, .013), (-.55, -.6, .008)):
                 v.append(p + t * u * .040 + Vector((0, 0, w * .048)) + nrm * o); c.append(col)
             f.append(tuple(range(i0, i0 + 6)))
     mesh(v, f, mat('#ffffff', .4, .45, vcol=True) if armoured else mat('#ffffff', .95, vcol=True), sp, cols=c, smooth=False)
    if armoured:
        # skirt of leather straps below the belt
        for k in range(18):
            a = 2 * math.pi * k / 18
            box(.012, .034, .10, (.100 * math.cos(a), .132 * math.sin(a), -.075), leather if k % 2 else mat('#7a4d2a', .8), pel, (0, -8 * math.cos(a), math.degrees(a)))
    else:   # cloth tunic, flaring out below the belt
        tun = mat({'spearman': '#cfa666', 'archer': '#2f6b34', 'villager': '#efe3c4'}[kind if not crew or kind == 'spearman' else 'villager'], .95, noise=.10, scale=14)
        if kind != 'spearman':
            loft([(-.03, .084, .110), (.05, .086, .114), (.14, .101, .145, .004), (.21, .099, .160, .002), (.255, .078, .135, -.004), (.285, .050, .070, -.004)], tun, sp)
        loft([(.05, .092, .122), (-.03, .110, .146), (-.12, .122, .158)], tun, pel, fold=.05, nfold=8, seg=40)
    if kind in ('spearman', 'villager') and not crew:   # belt pouch
        box(.050, .060, .070, (.075, -.105, -.045), leather, pel, (0, 0, -40)); box(.056, .066, .024, (.078, -.108, -.018), mat('#7a4d2a', .8), pel, (0, 0, -40))
    if kind == 'archer':   # quiver on the back, strap across the chest
        a, b = Vector((-.115, .045, .02)), Vector((-.135, -.085, .30))
        rod(a, b, .038, leather, sp, .046); rod(b - (b - a) * .10, b, .050, gold, sp)
        for k in range(6):
            o = Vector((.020 * math.cos(k * 1.05), .020 * math.sin(k * 1.05), 0)); q = b + (b - a) * .30 + o * 1.8
            rod(b + o, q, .006, leather, sp); rod(b + (q - b) * .35, q, .014, mat('#fff4dc', .9), sp, .010, seg=6)
        tube([(.090, .085, .02), (.108, .045, .09), (.110, -.01, .15), (.088, -.075, .22), (.02, -.105, .275), (-.075, -.10, .25)], .013, leather, sp)
    # team sash with a hanging end
    for dz, rr in ((.028, .016), (.048, .017), (.066, .015)):
        tube(ringpts(.090, .118, dz, .006), rr, team, pel, closed=True)
    ball(.026, team, pel, (.088, .055, .045))
    loft([(.05, .012, .022, .098, .06), (-.05, .012, .032, .112, .066), (-.16, .010, .040, .110, .07)], team, pel, sq=3)
    if armoured: tube(ringpts(.052, .070, .276, .008, cx=-.002), .010, gold, sp, closed=True)
    # head
    nk = J['neck'] = joint(sp, (0, 0, .285))
    loft([(-.03, .042, .046), (.05, .038, .040)], skin, nk)
    hd = J['head'] = joint(nk, (.008, 0, .10))
    loft([(-.078, .022, .020, .030), (-.062, .050, .040, .016), (-.02, .066, .056, .006), (.03, .070, .060, 0), (.07, .058, .052, -.004)], face, hd, sub=4)
    loft([(-.012, .008, .012, .078), (-.002, .012, .011, .072), (.022, .005, .006, .066)], face, hd, sub=3, seg=10)       # nose
    if armoured:   # short beard along the jaw, leaving the cheeks clear
        loft([(-.105, .018, .018, .046), (-.080, .044, .040, .030), (-.052, .040, .056, .016), (-.030, .016, .060, -.006)], hair, hd, sub=4)
    for y in (1, -1):
        tube([(.075, 0, -.026), (.072, y * .022, -.028), (.058, y * .044, -.020), (.048, y * .056, -.006)], [.011, .012, .009, .003], hair, hd)
        ball(.012, mat('#fff6e6', .4), hd, (.062, y * .026, .006), (.6, 1, .9), seg=8)
        ball(.007, hair, hd, (.069, y * .024, .006), seg=8)
        box(.010, .030, .009, (.068, y * .027, .023), hair, hd, (y * -14, 0, y * 12))
        ball(.015, face, hd, (-.004, y * .062, -.004), (.8, .5, 1.2), seg=8)
        ball(.007, gold, hd, (0, y * .068, -.024), seg=6)
    ball(.060, hair, hd, (-.026, 0, -.010), (.95, 1.0, .95))
    # turban: a wrapped coil, every turn at its own tilt
    ball(.070, team, hd, (-.016, 0, .080), (1.05, 1.0, .85))
    for z, rx, ry, r, tl, sd in ((.048, .068, .064, .021, .012, .010), (.062, .072, .067, .022, -.014, -.012), (.085, .062, .058, .023, .012, .012), (.106, .040, .038, .021, -.008, -.006)):
        n = 28
        tube([(-.006 + rx * math.cos(a), ry * math.sin(a), z + .012 + (tl + .020) * math.cos(a) + sd * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))], r, team, hd, closed=True)
    ball(.014, gold, hd, (.080, 0, .096)); rod((.080, 0, .10), (.074, 0, .150), .005, gold, hd, .001)
    # arms
    for s, sd in ((1, 'L'), (-1, 'R')):
        sh = J['arm' + sd] = joint(sp, (-.002, s * .150, .225))
        ball(.052, skin, sh, (0, 0, -.004), (1, .95, 1.05))
        loft([(.02, .040, .036), (-.03, .050, .046), (-.09, .044, .040, .004), (-.155, .033, .032)], skin, sh)
        for k in range(3 if armoured else 0):   # shoulder guard plates
            loft([(.050 - k * .026, .030 + k * .012, .028 + k * .012, 0, s * .004), (.018 - k * .026, .054 + k * .001, .052 + k * .001, 0, s * .004)],
                 mat('#b98a3e', .4, .5), sh, sub=2)
        if armoured: tube(ringpts(.041, .038, -.105), .008, gold, sh, closed=True)
        el = J['el' + sd] = joint(sh, (0, 0, -.160))
        ball(.034, skin, el)
        loft([(.01, .032, .031), (-.04, .037, .034), (-.10, .029, .026), (-.145, .022, .020)], skin, el)
        if kind != 'villager': loft([(-.065, .037, .034), (-.10, .034, .031), (-.135, .029, .027)], leather, el, sub=3)
        ha = J['hand' + sd] = joint(el, (0, 0, -.165))
        ball(.030, skin, ha, (0, 0, -.004), (1.05, .85, 1.1))
        ball(.013, skin, ha, (.018, -s * .018, .006))
    # shield on the left forearm, facing outwards
    if kind in ('swordsman', 'spearman') and not crew:
        sh = joint(J['elL'], (.0, .046, -.095)); sh.scale = (1 if armoured else .84,) * 3
        v, f = [(0, .045, 0)], []
        ns, nr = 28, 5
        for r in range(1, nr + 1):
            for k in range(ns):
                a, q = 2 * math.pi * k / ns, r / nr
                v.append((.150 * q * math.cos(a), .045 * (1 - q * q), .150 * q * math.sin(a)))
        for k in range(ns):
            f.append((0, 1 + (k + 1) % ns, 1 + k))
            for r in range(nr - 1):
                a, b = 1 + r * ns + k, 1 + r * ns + (k + 1) % ns
                f.append((a, b, b + ns, a + ns))
        mesh(v, f, team, sh); mesh([(x, y - .012, z) for x, y, z in v], [q[::-1] for q in f], leather, sh)
        tube([(.150 * math.cos(a), 0, .150 * math.sin(a)) for a in (2 * math.pi * i / 32 for i in range(32))], .014, gold, sh, closed=True)
        ball(.032, gold, sh, (0, .042, 0), (1, .6, 1))
        for a in (45, 135, 225, 315):
            ball(.013, gold, sh, (.092 * math.cos(R(a)), .030, .092 * math.sin(R(a))), seg=8)
    # sword: straight broad blade, points forward from the fist
    def sword(par):
        g = joint(par, (0, 0, -.008))
        rod((-.055, 0, 0), (.045, 0, 0), .011, leather, g); ball(.018, gold, g, (-.062, 0, 0)); box(.018, .022, .100, (.046, 0, 0), gold, g)
        w, t = .027, .007; L_ = .40
        v = [(.05, 0, w), (.05, t, 0), (.05, 0, -w), (.05, -t, 0), (L_ - .07, 0, w * .95), (L_ - .07, t, 0), (L_ - .07, 0, -w * .95), (L_ - .07, -t, 0), (L_, 0, 0)]
        f = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)]
        mesh(v, f, steel, g, smooth=False)
        return g
    bamboo = mat('#d99a2e', .6)
    def pole(g, a, b, r):   # bamboo with darker joints
        rod((a, 0, 0), (b, 0, 0), r, bamboo, g)
        for k in range(1, 8):
            x = a + (b - a) * k / 8; rod((x - .006, 0, 0), (x + .006, 0, 0), r * 1.35, mat('#8f5c18', .7), g)
    def spear(par):
        g = joint(par, (0, 0, -.008)); pole(g, -.50, .56, .0125)
        rod((.54, 0, 0), (.60, 0, 0), .020, leather, g)
        v = [(.59, 0, .012), (.59, .010, 0), (.59, 0, -.012), (.59, -.010, 0), (.635, 0, .034), (.635, .012, 0), (.635, 0, -.034), (.635, -.012, 0), (.76, 0, 0)]
        mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False)
        return g
    def haft(par, n):
        g = joint(par, (0, 0, -.008)); rod((-.09, 0, 0), (.34, 0, 0), .013, mat('#8a5a30', .8), g); return g
    def axe(par):
        g = haft(par, 0); v = [(x, y, z) for y in (-.010, .010) for x, z in ((.275, .03), (.335, .03), (.335, -.03), (.365, -.105), (.245, -.105), (.275, -.03))]
        mesh(v, [tuple(range(6)), tuple(range(6, 12))[::-1]] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)], steel, g, smooth=False); return g
    def pick(par):
        g = haft(par, 0); tube([(.27, 0, -.15), (.31, 0, -.075), (.325, 0, 0), (.31, 0, .075), (.27, 0, .15)], [.006, .016, .021, .016, .006], steel, g); return g
    def hammer(par):
        g = haft(par, 0); box(.075, .07, .15, (.31, 0, 0), mat('#a8794a', .8), g); return g
    J['strings'] = []
    def bow(par, held=True):
        g = joint(par, (0, 0, -.008)); xs = [k / 10 for k in range(-10, 11)]
        tube([(x * .53, 0, .13 * abs(x) ** 1.8 - .004) for x in xs], [.017 - .008 * abs(x) for x in xs], bamboo, g)
        rod((-.05, 0, 0), (.05, 0, 0), .021, leather, g)
        for x in (-.8, -.5, .5, .8): ball(.017, mat('#8f5c18', .7), g, (x * .53, 0, .13 * abs(x) ** 1.8 - .004), (.5, 1, 1), seg=8)
        cord = mat('#f3ead2', .9)
        for q, z in enumerate((.126, .22, NOCK) if held else (.126,)):
            o = [rod((e * .53, 0, .126), (0, 0, z), .008, cord, g, seg=5) for e in (-1, 1)]
            if q:
                o += [rod((0, 0, z), (0, 0, z - .42), .007, leather, g, seg=6), rod((0, 0, z - .42), (0, 0, z - .47), .013, steel, g, .001, seg=6),
                      rod((0, 0, z - .01), (0, 0, z - .08), .013, mat('#fff4dc', .9), g, seg=5)]
            if held: J['strings'].append(o)
        return g
    make = {'swordsman': {'sword': sword}, 'spearman': {'spear': spear}, 'archer': {'bow': bow}, 'villager': {'axe': axe, 'pick': pick, 'hammer': hammer}}[kind]
    J['items'] = {n: fn(J['handL' if n == 'bow' else 'handR']) for n, fn in make.items()}
    J['loose'] = joint() if kind == 'villager' else bow(None, False) if kind == 'archer' else list(make.values())[0](None)
    # legs
    for s, sd in ((1, 'L'), (-1, 'R')):
        hp = J['hip' + sd] = joint(pel, (0, s * .066, -.03))
        loft([(.03, .070, .062), (-.05, .080, .070), (-.13, .076, .066, -.004), (-.195, .058, .052, -.004), (-.215, .046, .044, -.004)], cloth, hp, fold=.07, seg=36)
        loft([(.02, .012, .020, .068), (-.09, .012, .022, .080), (-.19, .010, .018, .056)], clothd, hp, sq=3, sub=3)
        kn = J['kn' + sd] = joint(hp, (0, 0, -.225))
        ball(.040, skin, kn, (.004, 0, .004))
        loft([(.03, .040, .038), (-.05, .044, .040, -.008), (-.12, .034, .031, -.006), (-.19, .025, .024, -.002), (-.215, .026, .025)], skin, kn)
        loft([(-.035, .046, .043, -.005), (-.09, .043, .040, -.006), (-.165, .032, .030, -.003)], mat('#b98a3e', .4, .5), kn, sub=3) if armoured else None   # greave
        an = J['an' + sd] = joint(kn, (0, 0, -.215))
        loft([(.012, .030, .026, 0), (-.012, .052, .030, .020), (-.030, .062, .032, .026)], skin, an, sub=3)
        loft([(-.028, .070, .036, .026), (-.040, .070, .036, .026)], leather, an, sub=1)
        for x in (.0, .035, .058):
            tube([(x, y * .034, -.030 + .036 * (1 - abs(y)) * (1.2 - x * 9)) for y in (-1, -.5, 0, .5, 1)], .007, leather, an, seg=6)
    bones(J)
    slim(J)
    root.scale = (SCALE,) * 3
    J['loose'].scale = (SCALE,) * 3
    J['head'].scale = (1.10,) * 3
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
    rags = [cloth, clothd, team]
    J['rags'] = {o.name for o in J['meshes'] if o.data.materials[0] in rags and (under(o, pel) and not under(o, sp))}
    J['pool'] = pool(); J['kind'] = kind
    return J


NOCK = .30     # how far the bow string comes back at full draw


def slim(J):
    """Taller, leaner build: narrower trunk and limbs, longer arms and legs."""
    how = {'pel': (.86, .84, 1), 'spine': (.86, .84, 1), 'hand': (.92, .92, .95), 'an': (.92, .90, .95), 'arm': (.84, .84, 1.12), 'el': (.84, .84, 1.12),
           'hip': (.90, .90, 1.22), 'kn': (.96, .96, 1.21)}
    by = {J[k + sd]: v for k, v in how.items() for sd in ('', 'L', 'R') if k + sd in J}
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.parent in by:
            o.data.transform(Matrix.Diagonal((*by[o.parent], 1)) @ o.matrix_basis); o.matrix_basis = Matrix()
    J['pel'].location.z = .605
    for s, sd in ((1, 'L'), (-1, 'R')):
        J['arm' + sd].location.y = s * .127; J['el' + sd].location.z = -UARM; J['hand' + sd].location.z = -FARM
        J['hip' + sd].location.y = s * .057; J['kn' + sd].location.z = -.275; J['an' + sd].location.z = -.260


UARM, FARM = .180, .185


def bones(J):
    """The skeleton that a fallen body decays to, hung on the same joints as the flesh. Thick, so it reads at this size."""
    before = set(bpy.data.objects)
    bone = mat('#f1e6c8', .8); dark = mat('#2a1d12', 1)
    pel, sp, hd = J['pel'], J['spine'], J['head']
    for y in (1, -1):
        ball(.050, bone, pel, (-.01, y * .055, .0), (.55, 1, 1.0), (y * 25, 0, 0), seg=12)
    tube([(-.045, 0, -.05), (-.045, 0, .10), (-.05, 0, .22), (-.03, 0, .36)], .021, bone, sp)
    for k in range(5):   # ribs, open at the front
        z = .235 - k * .042; rx, ry = .072 + .006 * k - .003 * k * k, .098 + .010 * k - .0045 * k * k
        for y in (1, -1):
            tube([(-.045 + rx * (1 - math.cos(a)), y * ry * math.sin(a), z - .010 * a) for a in (R(q) for q in (0, 30, 60, 90, 120, 148))], .0115, bone, sp)
    loft([(.03, .052, .080), (.14, .062, .092), (.24, .045, .070)], dark, sp, sub=2)     # the hollow behind the ribs
    rod((.085, 0, .235), (.095, 0, .075), .014, bone, sp)
    for y in (1, -1): rod((.06, y * .02, .255), (-.005, y * .150, .245), .013, bone, sp)
    ball(.064, bone, hd, (-.004, 0, .026), (1.12, .95, 1.0)); box(.062, .062, .052, (.034, 0, -.040), bone, hd); box(.052, .056, .020, (.034, 0, -.080), bone, hd)
    box(.012, .050, .008, (.063, 0, -.066), dark, hd)
    for y in (1, -1): ball(.020, dark, hd, (.056, y * .027, .008), (.7, 1, 1), seg=10)
    ball(.009, dark, hd, (.068, 0, -.022), seg=8)
    def long(par, z, r):
        rod((0, 0, 0), (0, 0, z), r, bone, par); ball(r * 1.7, bone, par, (0, 0, 0), seg=10); ball(r * 1.6, bone, par, (0, 0, z), seg=10)
    for sd in 'LR':
        long(J['arm' + sd], -.155, .0145); long(J['el' + sd], -.150, .0125)
        for k in (-1, 0, 1): rod((0, 0, 0), (.012, k * .018, -.060), .007, bone, J['hand' + sd])
        long(J['hip' + sd], -.215, .0175); long(J['kn' + sd], -.205, .0150)
        for k in (-1, 0, 1): rod((0, k * .008, -.015), (.075, k * .020, -.028), .0085, bone, J['an' + sd])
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
BASE = dict(pitch=0, roll=0, yaw=0, x=0, sp=4, sy=0, sr=0, head=0, hy=0, aR=(14, 20, -30), eR=62, wR=-14, aL=(18, 14, -34), eL=74, wL=0, draw=0, ikR=0, ikL=0, ax=(0, 0, 0),
            hL=(4, 5), hR=(-4, 5), kL=4, kR=6, loose=0)


def P(**k):
    d = dict(BASE); d.update(k); return d


def walk(n):
    out = []
    for i in range(n):
        p = 2 * math.pi * i / n; s, c = math.sin(p), math.cos(p)
        leg = lambda q: (34 * math.sin(q) + 4, 58 * max(0, math.cos(q)) ** 1.4 + 6)   # hip angle, knee bend while swinging through
        l, r = leg(p), leg(p + math.pi)
        out.append(P(sp=9, sy=9 * s, sr=2 * c, hL=(l[0], 3), kL=l[1], hR=(r[0], 3), kR=r[1],
                     aR=(8 + 24 * s, 18, -26), eR=52 + 10 * s, aL=(18 - 9 * s, 14, -36), eL=74, head=-4))
    return out


ATTACK = [(0, P(sp=6, hL=(16, 5), hR=(-14, 6), kL=16, kR=12)),
          (.28, P(sp=-8, sy=-32, hL=(20, 5), hR=(-16, 6), kL=14, kR=22, aR=(150, 34, 0), eR=78, wR=-20, aL=(34, 18, -20), eL=66, head=4, hy=24)),
          (.42, P(sp=-10, sy=-36, hL=(24, 5), hR=(-16, 6), kL=12, kR=24, aR=(168, 30, 0), eR=70, wR=-24, aL=(38, 18, -18), eL=62, head=6, hy=28)),
          (.60, P(sp=20, sy=22, x=.07, hL=(36, 5), hR=(-28, 6), kL=36, kR=8, aR=(82, 8, 16), eR=14, wR=58, aL=(2, 30, -10), eL=60, head=-8, hy=-12)),
          (.74, P(sp=28, sy=34, x=.09, hL=(40, 5), hR=(-32, 6), kL=42, kR=8, aR=(44, 4, 34), eR=10, wR=62, aL=(-12, 34, 0), eL=58, head=-12, hy=-18)),
          (1, P(sp=10, sy=6, x=.03, hL=(20, 5), hR=(-16, 6), kL=18, kR=12, aR=(26, 12, 14), eR=44, wR=8))]

DIE = [(0, P(sp=6)),
       (.16, P(sp=-22, pitch=-6, sy=14, head=-22, aR=(50, 60, 0), eR=40, aL=(30, 58, 0), eL=40, hL=(16, 8), kL=20, hR=(-12, 8), kR=30)),
       (.36, P(sp=-14, pitch=-16, sy=18, roll=6, head=-26, aR=(70, 72, 0), eR=36, wR=30, aL=(44, 66, 0), eL=34, hL=(52, 12), kL=82, hR=(34, 14), kR=94)),
       (.58, P(sp=-4, pitch=-58, sy=10, roll=8, x=.22, head=-10, aR=(96, 74, 0), eR=28, aL=(70, 70, 0), eL=30, hL=(56, 16), kL=78, hR=(26, 18), kR=64, loose=1)),
       (.78, P(sp=4, pitch=-90, sy=0, roll=4, x=.42, head=-6, aR=(20, 84, 0), eR=16, aL=(14, 62, 0), eL=26, hL=(40, 18), kL=70, hR=(6, 20), kR=16, loose=1)),
       (1, P(sp=2, pitch=-90, sy=4, roll=0, x=.46, head=4, hy=34, aR=(-4, 100, 0), eR=3, aL=(-4, 54, 0), eL=20, hL=(26, 26), kL=58, hR=(0, 20), kR=8, loose=1))]


def at(keys, t):
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); mix = lambda p, q: p + (q - p) * u
            return {k: tuple(map(mix, a[k], b[k])) if isinstance(a[k], tuple) else mix(a[k], b[k]) for k in a}
    return keys[-1][1]


def aim(p, up, arm='R'):
    """Turn the wrist so that whatever the hand holds points `up` degrees above level."""
    p['w' + arm] = p['a' + arm][0] + p['e' + arm] - p['sp'] - up; return p


SPEAR_UP, BOW_UP = (.10, -.10, 1), (.10, .12, 1)     # which way a carried spear or bow points (ahead, left, up)


def spear_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.sin(2 * math.pi * i / NW); p.update(aR=(20 + 7 * s, 20, -20 - p['sy']), eR=66); p['ax'] = SPEAR_UP; out.append(p)
    return out


def bow_walk():
    out = []
    for i, p in enumerate(walk(NW)):
        s = math.sin(2 * math.pi * i / NW); p.update(aL=(16 - 6 * s, 18, -24), eL=70); p['ax'] = BOW_UP; out.append(p)
    return out


def spear_pose(t, sp, sy, x, a, e, up, hL, hR, kL, kR, hy):
    return t, aim(P(sp=sp, sy=sy, x=x, aR=(a, 10, -sy), eR=e, hL=hL, hR=hR, kL=kL, kR=kR, hy=hy, aL=(24, 20, -20), eL=72), up)


SPEAR_ATTACK = [(0, aim(P(sp=6, aR=(20, 20, -24), eR=66, hL=(16, 5), hR=(-14, 6), kL=16, kR=12), 60)),
                spear_pose(.30, 2, -38, -.03, -34, 98, 2, (24, 5), (-18, 6), 14, 26, 30),
                spear_pose(.42, 0, -42, -.04, -42, 104, 0, (26, 5), (-18, 6), 14, 28, 34),
                spear_pose(.62, 20, 26, .10, 62, 10, -6, (40, 5), (-32, 6), 40, 8, -16),
                spear_pose(.76, 20, 26, .10, 58, 14, -6, (40, 5), (-32, 6), 40, 8, -16),
                (1, aim(P(sp=8, sy=0, aR=(22, 20, -20), eR=60, hL=(20, 5), hR=(-16, 6), kL=18, kR=12), 50))]

_B = dict(sy=-62, hy=56, hL=(18, 8), hR=(-16, 8), kL=12, kR=10)
ARCHER_ATTACK = [(0, aim(P(sp=3, aL=(30, 14, 0), eL=50, sy=-20, hy=18), 84, 'L')),
                 (.20, aim(P(**_B, sp=1, aL=(72, 0, 58), eL=16, aR=(60, 10, 40), eR=80, draw=.5, ikR=1), 86, 'L')),
                 (.52, aim(P(**_B, sp=-3, aL=(92, 0, 60), eL=2, aR=(80, 60, 0), eR=120, draw=1, ikR=1), 92, 'L')),
                 (.60, aim(P(**_B, sp=-3, aL=(92, 0, 60), eL=2, aR=(80, 60, 0), eR=120, draw=1, ikR=1), 92, 'L')),
                 (.64, aim(P(**_B, sp=-2, aL=(90, 0, 60), eL=2, aR=(60, 78, -20), eR=112), 90, 'L')),
                 (.80, aim(P(**_B, sp=0, aL=(80, 4, 56), eL=10, aR=(50, 60, -20), eR=90), 86, 'L')),
                 (1, aim(P(sp=3, aL=(34, 14, 0), eL=46, sy=-24, hy=20), 84, 'L'))]

_L = dict(hL=(28, 6), hR=(-16, 8), kL=26, kR=12, ikL=1)
CHOP = [(0, aim(P(sp=14, sy=6, aR=(50, 6, 10), eR=40, **_L), 10)),
        (.36, aim(P(sp=-8, sy=-26, aR=(140, 20, 10), eR=76, hy=20, **_L), 140)),
        (.50, aim(P(sp=-10, sy=-28, aR=(150, 18, 10), eR=72, hy=22, **_L), 146)),
        (.66, aim(P(sp=30, sy=16, x=.02, aR=(66, 0, 10), eR=14, head=-10, **_L), -24)),
        (.80, aim(P(sp=30, sy=16, x=.02, aR=(62, 0, 10), eR=16, head=-10, **_L), -22)),
        (1, aim(P(sp=16, sy=6, aR=(52, 6, 10), eR=38, **_L), 8))]
_F = dict(hL=(74, 12), kL=92, hR=(40, 12), kR=74)
FORAGE = [(0, P(sp=44, head=-8, aR=(66, 6, 10), eR=10, wR=0, aL=(44, 8, -10), eL=52, **_F)),
          (.5, P(sp=36, sy=8, head=-8, aR=(40, 8, 0), eR=70, wR=0, aL=(72, 6, -10), eL=8, **_F)),
          (1, P(sp=44, head=-8, aR=(66, 6, 10), eR=10, wR=0, aL=(44, 8, -10), eL=52, **_F))]
_H = dict(hL=(46, 8), kL=58, hR=(10, 10), kR=50, aL=(52, 6, -10), eL=30)
BUILD = [(0, aim(P(sp=20, aR=(50, 6, 6), eR=40, **_H), 10)), (.45, aim(P(sp=8, sy=-14, aR=(110, 14, 6), eR=80, **_H), 125)),
         (.62, aim(P(sp=26, sy=8, aR=(56, 2, 6), eR=22, **_H), -18)), (1, aim(P(sp=20, aR=(50, 6, 6), eR=40, **_H), 10))]

for _t, _p in SPEAR_ATTACK: _p['ax'] = (1, -.10, .9) if _t in (0, 1) else (1, 0, -.02 if _t < .5 else -.12)
for _t, _p in ARCHER_ATTACK: _p['ax'] = (.05, .10, 1) if _t in (0, 1) else (0, .06, 1)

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
        p = P()
        if kind == 'spearman': p = P(aR=(20, 20, -24), eR=66, ax=SPEAR_UP)
        if kind == 'archer': p = P(aL=(16, 18, -24), eL=70, aR=(6, 12, -10), eR=18, ax=BOW_UP)
        if kind == 'villager': p = P(aR=(4, 12, -10), eR=20, aL=(4, 12, -10), eL=20)
        return p
    if anim == 'walk':
        if kind == 'spearman': return spear_walk()[i]
        if kind == 'archer': return bow_walk()[i]
        p = walk(NW)[i]
        if kind == 'villager':
            s = math.sin(2 * math.pi * i / NW); p.update(aR=(4 + 30 * s, 10, -10), eR=28 + 10 * s, aL=(4 - 30 * s, 10, -10), eL=28 - 10 * s)
        return p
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
    a, b = UARM, FARM + .005; d = min(max(T.length, .08), a + b - .004)
    e = math.pi - math.acos(max(-1, min(1, (a * a + b * b - d * d) / (2 * a * b))))
    h = Vector((b * math.sin(e), 0, -a - b * math.cos(e))).normalized(); x0 = Vector((0, 1, 0)); z0 = h.cross(x0)   # hand direction, bend axis; z0 points along the elbow side
    if Vector((0, 0, -a)).dot(z0) < 0: z0, x0 = -z0, -x0
    t = T.normalized(); z1 = (pd - t * pd.dot(t)).normalized(); x1 = z1.cross(t) if z0.cross(h).dot(x0) > 0 else -z1.cross(t)
    A = Matrix((h, x0, z0)).transposed(); B = Matrix((t, x1, z1)).transposed()
    up.rotation_euler = (B @ A.inverted()).to_euler(); el.rotation_euler = (0, -e, 0)
    bpy.context.view_layer.update()


POOL = {('die', 5): .16, ('die', 6): .26, ('die', 7): .34, ('rot', 0): .42, ('rot', 1): .46, ('rot', 2): .46, ('rot', 3): .44, ('rot', 4): .34}


def apply(J, p, d, anim='idle', i=0, item='', seat=None, at=None):
    """Pose a figure. seat: world matrix to ride on. at: (ahead, left, lift) when lying or falling away from the origin."""
    e = lambda o, x=0, y=0, z=0: setattr(o, 'rotation_euler', (R(x), R(y), R(z)))
    J['root'].rotation_euler = (0, 0, R(-45 * d)); J['root'].location = (0, 0, 0); J['root'].scale = (SCALE,) * 3
    if seat: J['root'].matrix_basis = seat @ Matrix.Diagonal((SCALE, SCALE, SCALE, 1))
    J['body'].location = (p['x'], 0, 0); e(J['body'], p['roll'], p['pitch'], p['yaw'])
    e(J['spine'], p['sr'], p['sp'], p['sy']); e(J['neck'], 0, p['head'] * .5, p['hy'] * .5); e(J['head'], 0, p['head'] * .5 - 12, p['hy'] * .5)
    for s, sd in ((1, 'L'), (-1, 'R')):
        a = p['a' + sd]; e(J['arm' + sd], s * a[1], -a[0], a[2]); e(J['el' + sd], 0, -p['e' + sd], 0)
        h = p['h' + sd]; e(J['hip' + sd], s * h[1], -h[0], 0); e(J['kn' + sd], 0, p['k' + sd], 0)
        e(J['an' + sd], 0, max(-35, min(35, h[0] - p['k' + sd])) * (1 if p['pitch'] > -40 else .2), 0)
    e(J['handR'], 0, p['wR'], 0); e(J['handL'], 0, p['wL'], 0)
    face = Matrix.Rotation(R(-45 * d), 3, 'Z')
    if p['ax'] != (0, 0, 0) and p['loose'] < .5:      # point the spear or bow exactly, whatever the arm does
        bpy.context.view_layer.update()
        ha = J['handL' if J['kind'] == 'archer' else 'handR']; x = Vector(p['ax']).normalized()
        z = Vector((-1, 0, 0) if J['kind'] == 'archer' else (-.3, 0, 1)); y = z.cross(x).normalized(); z = x.cross(y)
        ha.rotation_euler = (ha.parent.matrix_world.to_3x3().normalized().inverted() @ face @ Matrix((x, y, z)).transposed()).to_euler()
    if p['ikR'] > .5:
        bpy.context.view_layer.update()
        z = NOCK if p['draw'] > .75 else .22
        reach(J, 'R', J['items']['bow'].matrix_world @ Vector((0, 0, z)), face @ Vector((-1, -.6, .5)))
    if p['ikL'] > .5 and item:
        bpy.context.view_layer.update()
        reach(J, 'L', J['items'][item].matrix_world @ Vector((.10, 0, 0)), face @ Vector((-.3, 1, -.6)))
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
