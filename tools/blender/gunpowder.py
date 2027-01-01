"""The soldiers of the Shahi Age: the matchlock man, the armoured horseman (savar) and the bronze field gun with its crew.

Their clothes, arms and armour are built here; how they move is in moves_gun.py. people.py loads this file while it is being read itself
and asks it for three things: OUTFITS (added to GEAR), ARMS (what a unit can hold) and dress() (plates, horns and shields worn on the body).
Everything faces +X. Sizes of things held or worn are in the frame of a man 1.2 units tall; the gun carriage is in tiles.
What is known and what is ours: docs/eras.md.
"""
from core import *
from people import edged, weave, dyed, rings, ribbon, beads, on, C, MAIL, IND, MAD, SAF, TUR, CRM, GLD, BRZ, LEA

FOLK = ('matchlockman', 'gunner', 'rammer', 'loader')      # people with an outfit from this file; the savar is a horseman like those of Age 3
WHITE, STEEL, DARK = '#f3ecd8', '#c3cdd2', '#3a4650'
FLAP = lambda c, edge=GLD: edged(c, (.014, edge), (.010, '#5a1d12'))
_coat = lambda cloth, edge=GLD: dict(torso='tunic', coat=cloth, skirt=FLAP(cloth, edge), sleeve=edged(cloth, (.012, edge)), long=edged(cloth, (.018, edge), (.008, '#5a1d12')), dhoti=FLAP(cloth, edge), nopleat=True, lapel=True)
_crew = lambda skin, coat, **k: {**dict(skin=skin, **_coat(coat), hem=.262, beard=None, tache='droop', hat='turban', trim=CRM, shins='wrap', wrap=(CRM, '#c9a063')), **k}
OUTFITS = {
    # a long coat in the owner's colour, white turban and trousers, bandolier and powder flask
    'matchlockman': dict(skin='#a9693c', **_coat(TEAM), hem=.285, beard='short', tache='up', hat='pagri', cloth=WHITE, trim=GLD, shins='boot', boot=('#40261a', GLD, WHITE), pouch=True, baldric=True),
    # mail to the knee over a quilted coat, four polished plates round the trunk, a spired helmet
    'savar': dict(skin='#b5764a', torso='mail', mail=MAIL, sleeve=edged(rings('#a9b3b8', '#3d4650', 12), (.012, GLD)), long=rings('#a9b3b8', '#3d4650', 12), dhoti=edged(TEAM, (.014, GLD), (.012, '#5a1d12'), (.008, GLD)), nopleat=True, hem=.280, beard='full', tache='up',
                  hat='helmet', metal=STEEL, spire=True, trim=GLD, shins='boot', boot=(DARK, GLD, WHITE)),
    'gunner': _crew('#a9693c', TEAM, beard='short', tache='up', hat='pagri', cloth=WHITE, trim=GLD, baldric=True, shins='boot', boot=('#40261a', GLD, WHITE)),
    'rammer': dict(skin='#8f5630', torso='bare', hip=edged(TEAM, (.012, GLD), (.014, MAD)), dhoti=edged(WHITE, (.012, GLD), (.020, MAD)), pleat=(WHITE, '#cdbf9e'), hem=.250, beard=None, tache='up', hat='wrap', trim=CRM, torque=True, shins='anklet'),
    'loader': dict(skin='#a5663a', torso='tunic', coat=edged(WHITE, (.012, TEAM)), skirt=edged(WHITE, (.014, TEAM)), sleeve=edged(WHITE, (.016, TEAM)), dhoti=edged(WHITE, (.012, GLD), (.026, TEAM)), pleat=(WHITE, '#cdbf9e'), hem=.250, beard=None, tache='droop', hat='wrap', trim=GLD, shins='anklet', pouch=True),
}


def glow(col, power):
    """A thing that gives light: a burning match, a flash."""
    key = ('glow', col, power)
    if key not in MATS:
        m = MATS[key] = bpy.data.materials.new('glow'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(col), 1); e.inputs[1].default_value = power; L.new(e.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
    return MATS[key]


def flash(par, at, L, w, seed=1):
    """A burst of flame from a muzzle or a pan along +X: a white heart, yellow tongues, orange points."""
    g = joint(par, at); r = random.Random(seed)
    loft([(0, w * .20, w * .20), (L * .22, w * .52, w * .52), (L * .50, w * .40, w * .40), (L * .80, w * .16, w * .16), (L, .002, .002)], glow('#fff3b0', 2.2), g, rot=(0, 90, 0), sub=3, seg=10)
    def puff(p, a, b, col, power, d): o = ball(1, glow(col, power), g, p, (a, b, b), seg=10); o.rotation_euler = Vector(d).to_track_quat('X', 'Z').to_euler()
    for k in range(11):      # tongues of flame, each a string of drops that grows thinner and redder
        a = k * 2.4; q = r.uniform(.10, .46); l = L * r.uniform(.60, 1.15) * (1.15 - q); d = Vector((1, q * math.cos(a), q * math.sin(a))).normalized()
        puff(d * l * .34, l * .30, w * .24, '#ffd23f', 1.7, d); puff(d * l * .66, l * .22, w * .17, '#ffb02e', 1.5, d); puff(d * l * .94, l * .13, w * .09, '#ff8a1e', 1.35, d)
    return g


# ------------------------------------------------------------------ the matchlock. +X the muzzle, +Z up, the origin where the right hand holds the small of the stock
BUTT, MUZZLE, FORK = -.30, .82, .47


def matchlock(par, live=True):
    """A toradar: slim straight stock, long barrel bound with bands, swelling at the muzzle; the match is held in a curved arm that dips to the pan."""
    g = joint(par); wood_, brass, iron = mat('#7a3318', .5), mat('#f0b84a', .3, .5), mat('#6d7a82', .35, .4)
    v = []; prof = ((BUTT, .024, .034, -.034), (BUTT + .02, .026, .036, -.032), (-.16, .020, .026, -.012), (-.05, .017, .018, .000), (.05, .021, .022, .004), (.20, .018, .018, .006), (.55, .014, .014, .006), (MUZZLE - .10, .012, .010, .008))
    for x, w, h, z in prof: v += [(x, w * math.cos(R(a)), z + h * math.sin(R(a))) for a in range(30, 390, 60)]
    n = len(prof); mesh(v, [(6 * i + k, 6 * i + (k + 1) % 6, 6 * i + 6 + (k + 1) % 6, 6 * i + 6 + k) for i in range(n - 1) for k in range(6)] + [tuple(range(6))[::-1], tuple(range(6 * n - 6, 6 * n))], wood_, g, smooth=False)
    box(.016, .058, .076, (BUTT, 0, -.034), mat('#f3e6c4', .5), g)      # ivory butt plate
    rod((.02, 0, .026), (MUZZLE - .05, 0, .026), .0165, iron, g, .0135); rod((MUZZLE - .05, 0, .026), (MUZZLE, 0, .026), .0135, iron, g, .021); rod((MUZZLE - .004, 0, .026), (MUZZLE + .002, 0, .026), .012, mat('#120d0a', 1), g)
    for x in (.03, .16, .30, .44, .58, .70): rod((x - .007, 0, .016), (x + .007, 0, .016), .0255 - .008 * x, brass, g, seg=10)
    box(.050, .012, .020, (.050, -.024, .026), brass, g); tube([(-.02, 0, -.018), (.00, 0, -.045), (.03, 0, -.040), (.04, 0, -.014)], .0045, brass, g, seg=5)      # pan and trigger
    if live:
        rod((.12, 0, -.016), (MUZZLE - .03, 0, -.006), .0050, mat('#c99a52', .7), g, seg=6).name = 'stowed'
        s = joint(g, (-.030, -.022, .018)); s.name = 'serpent'; tube([(0, 0, 0), (-.018, 0, .030), (-.010, 0, .058), (.016, 0, .070)], .0060, iron, s, seg=6); rod((.010, 0, .069), (.036, 0, .074), .0075, mat('#d9c9a0', .9), s, seg=6); ember = ball(.0135, glow('#ff6a1a', 2.6), s, (.042, 0, .075), seg=8); ember.name = 'ember'
        tube([(.006, -.022, .080), (-.06, -.030, .030), (-.10, -.030, -.03), (-.05, -.026, -.085), (.02, -.022, -.075), (.05, -.020, -.030)], .0065, mat('#d9c9a0', .9), g, seg=6)      # the rest of the cord
    return g


def rest(par):
    """The forked stick. The origin is its foot, +X its head."""
    g = joint(par); L = REST; rod((0, 0, 0), (.05, 0, 0), .004, mat('#8d9ba0', .4, .3), g, .015)
    for a, b, c in ((.05, .30, '#8a4a22'), (.30, .36, GLD), (.36, .52, '#a5281a'), (.52, .58, GLD), (.58, L - .07, '#8a4a22')): rod((a, 0, 0), (b, 0, 0), .0145, mat(c, .6), g, seg=8)
    iron = mat('#8f9aa0', .35, .4); rod((L - .08, 0, 0), (L - .035, 0, 0), .019, iron, g, seg=8)
    for s in (1, -1): tube([(L - .045, 0, 0), (L - .030, s * .030, 0), (L + .005, s * .040, 0), (L + .050, s * .036, 0)], .0085, iron, g, seg=6)
    return g


REST = .80


def horn_(par, big=1.):
    """A powder flask of buffalo horn with brass ends. +X its mouth."""
    g = joint(par); q = [(-.075, 0, .028), (-.035, 0, .004), (.010, 0, -.004), (.050, 0, .006), (.082, 0, .026)]
    tube([tuple(big * c for c in p) for p in spline(q, 3)], [big * (.030 - .0018 * k) for k in range(13)], mat('#2b2320', .35), g, seg=10); ball(.031 * big, mat('#f0b84a', .3, .5), g, tuple(big * c for c in q[0]), (.45, 1, 1), seg=10)
    tube(ringpts(.026 * big, .026 * big, 0, n=12), .006, mat(TEAM, .8), g, closed=True, seg=5); rod(tuple(big * c for c in q[-1]), (.108 * big, 0, .048 * big), .010 * big, mat('#f0b84a', .3, .5), g, .006 * big, seg=7)
    return g


def _root(ha):
    while ha.parent: ha = ha.parent
    return ha


ARMS = {'matchlockman': {'gun': lambda ha: matchlock(_root(ha) if ha else None, bool(ha)), 'rest': lambda ha: rest(_root(ha)), 'rod': lambda ha: ramrod(_root(ha)), 'horn': lambda ha: horn_(_root(ha)), 'fire': lambda ha: flash(_root(ha), (0, 0, 0), .34, .10), 'pan': lambda ha: flash(_root(ha), (0, 0, 0), .10, .05, 3)}}


def ramrod(par):
    """The scouring stick. The origin is its lower end, +X the upper."""
    g = joint(par); rod((0, 0, 0), (.70, 0, 0), .0090, mat('#d8a75c', .7), g, seg=6); rod((-.01, 0, 0), (.035, 0, 0), .011, mat('#f0b84a', .3, .5), g, seg=7); rod((.665, 0, 0), (.70, 0, 0), .011, mat('#f0b84a', .3, .5), g, seg=7); return g


def aim_at(o, at, x, up):
    """Place an object in the figure's frame: its +X along x, its +Z as near to up as can be."""
    x = Vector(x).normalized(); u = Vector(up); z = (u - x * u.dot(x)).normalized(); o.matrix_basis = Matrix.Translation(at) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()


# ------------------------------------------------------------------ what is worn over the clothes
def dress(J, role, sp, pel, hd):
    from people import reach
    if role == 'matchlockman':
        J['belthorn'] = horn_(pel); J['belthorn'].location = (.030, -.122, -.060); J['belthorn'].rotation_euler = (R(20), R(-52), R(-78))
        for k, a in enumerate((-52, -30, -8, 14, 36)):      # wooden flasks with one charge each, hung from the bandolier
            z = (.050, .085, .130, .168, .205)[k]; p = on(-a, z, .034); g = joint(sp, p); loft([(-.036, .010, .010), (-.028, .0125, .0125), (.008, .0125, .0125), (.016, .008, .008)], mat('#c98a3a', .7), g, sub=1, seg=8); ball(.0085, mat(TEAM, .7), g, (0, 0, .018), seg=6)
        J['after'] = shoulder_arms
    if role == 'savar': char_aina(sp, pel, hd, J); J['after'] = side_arms
    if role == 'ghuridlancer': J['after'] = lance_flag


def shoulder_arms(J, p, d, anim, i, item):
    """Sets the matchlock man's gun, rest, rod and horn, then brings his hands to them. The places are in his own frame, on the ground between his feet:
    gp, gd, gu: where the gun is held, where it points, where its top faces; rb, rd: foot of the rest and which way it leans, or ron=1: the gun lies in its fork, the foot at rb;
    gr, gl: (1, x, y, z) puts that hand on the gun, there along it; rl: 1: the left hand holds the rest, that far up; rod: how far the ramrod stands out of the muzzle, -1 when stowed;
    horn 1: in the right hand; lk: how far the match has dipped; fl 1: the shot, 2: only the pan."""
    from people import reach
    I, face = J['items'], J['root'].matrix_world.to_3x3().normalized(); show = lambda g, on_: [setattr(o, 'hide_render', not on_) for o in g.children_recursive]
    down = p['loose'] > .5 or anim == 'rot'; rot = i if anim == 'rot' else -1; live = not down and 'gp' in p
    show(J['belthorn'], rot < 3 and not (live and p['horn'] > .5)); show(I['horn'], live and p['horn'] > .5); show(I['gun'], live); show(I['rod'], live and p['rod'] >= 0); show(I['fire'], live and .5 < p['fl'] < 1.5); show(I['pan'], live and p['fl'] > .5)
    if not live:
        show(I['rest'], rot < 4); bpy.context.view_layer.update(); low = min((J['co'][o.name] @ np.array(o.matrix_world)[2]).min() for o in J['meshes'] if o.name not in J['skipz'] and not o.hide_render)      # apply() is about to lift him by this much
        if p['pitch'] < -75: low = max(low, J['spine'].matrix_world.translation.z - .105)
        aim_at(I['rest'], (.62, .30, .018 + low / J['root'].matrix_world.to_scale().z), (-.60, .80, .0), (0, 0, 1)); return
    show(I['rest'], True); x, u = Vector(p['gd']).normalized(), Vector(p['gu']); aim_at(I['gun'], p['gp'], x, u); G = I['gun'].matrix_basis; at = lambda a, b=0., c=0.: G @ Vector((a, b, c))
    for o in I['gun'].children_recursive:
        if o.name.startswith('stowed'): o.hide_render = p['rod'] >= 0
        if o.name.startswith('serpent'): o.rotation_euler = (0, R(46 * p['lk']), 0)
        if o.name.startswith('ember'): o.scale = (p.get('em', 1),) * 3      # it glows brighter while he blows on it and aims
    if p['ron'] > .5:
        t = at(FORK, 0, -.022); b = Vector(p['rb']); f = Vector((b.x - t.x, b.y - t.y, 0)); f = f.normalized() if f.length > 1e-4 else Vector((1, 0, 0)); h = min(t.z, REST - .002); foot = t + f * math.sqrt(REST ** 2 - h * h) - Vector((0, 0, t.z)); aim_at(I['rest'], foot, t - foot, (0, 1, 0) if abs(x.y) < .7 else (1, 0, 0)); I['rest'].matrix_basis = I['rest'].matrix_basis @ Matrix.Rotation(R(90) if abs(x.y) < .7 else 0, 4, 'X')
    else: aim_at(I['rest'], p['rb'], p['rd'], (1, 0, 0))
    if p['rod'] >= 0: aim_at(I['rod'], at(MUZZLE + p['rod'] - .70, 0, .026), x, u)
    aim_at(I['fire'], at(MUZZLE + .01, 0, .026), x, u); aim_at(I['pan'], at(.05, -.02, .035), (-.15, -.35, 1), (1, 0, 0))
    bpy.context.view_layer.update(); W = J['root'].matrix_world
    for sd, k in (('R', 'gr'), ('L', 'gl')):
        if p[k][0] > .5: reach(J, sd, W @ at(*p[k][1:]), face @ Vector(p['v' + sd]))
    if p['gr'][0] < .5 and p['rod'] >= 0: reach(J, 'R', W @ at(MUZZLE + min(p['rod'], .12), 0, .026), face @ Vector(p['vR']))
    if p['rl'] > 0: reach(J, 'L', W @ (I['rest'].matrix_basis @ Vector((p['rl'], 0, 0))), face @ Vector(p['vL']))
    if p['horn'] > .5: bpy.context.view_layer.update(); aim_at(I['horn'], W.inverted() @ J['handR'].matrix_world @ Vector((.0, 0, -.022)), p['hd'], (0, 0, 1) if abs(p['hd'][2]) < .9 else (1, 0, 0))


# ------------------------------------------------------------------ the savar: man
def char_aina(sp, pel, hd, J):
    """The 'four mirrors': plates before, behind and under the arms, gilt at the rim, a round boss in the owner's colour; steel arm guards, plumes, a shield slung behind."""
    st, gold, team = mat(STEEL, .32, .45), mat('#f0b030', .3, .6), mat(TEAM, .75)
    def plate(a0, a1, z0, z1, lift):
        n, m = 14, 6; v = [on(a0 + (a1 - a0) * i / n, z0 + (z1 - z0) * j / m, lift) for j in range(m + 1) for i in range(n + 1)]; w = n + 1
        mesh(v, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)], st, sp); e = [v[i] for i in range(w)] + [v[j * w + n] for j in range(1, m + 1)] + [v[m * w + i] for i in range(n - 1, -1, -1)] + [v[j * w] for j in range(m - 1, 0, -1)]
        tube(e, .0075, gold, sp, closed=True, seg=5); return v
    plate(-40, 40, .040, .215, .032); plate(140, 220, .050, .225, .030); plate(58, 122, .030, .135, .032); plate(238, 302, .030, .135, .032)
    p = on(0, .128, .036); tube([p + Vector((0, .044 * math.cos(q), .044 * math.sin(q))) for q in (2 * math.pi * k / 18 for k in range(18))], .006, gold, sp, closed=True, seg=5); ball(.034, team, sp, p, (.35, 1, 1), seg=14); ball(.012, gold, sp, p + Vector((.012, 0, 0)), (.6, 1, 1), seg=8)
    for a in (-28, 28): q = on(a, .128, .038); ball(.011, gold, sp, q, (.5, 1, 1), seg=8)
    for s, sd in ((1, 'L'), (-1, 'R')):      # bazuband: a plate over the forearm, up to the point of the elbow
        el = J['el' + sd]; loft([(.030, .020, .018, -.012), (.0, .037, .036, -.004), (-.050, .039, .037, .001), (-.110, .032, .031, .002), (-.160, .0265, .0255)], st, el, sub=3, seg=16)
        for z, r in ((.0, .0375), (-.080, .0360), (-.160, .0268)): tube(ringpts(r, r - .001, z, n=14), .0048, gold, el, closed=True, seg=5)
        sh = J['arm' + sd]; loft([(.050, .020, .020, 0, -s * .004), (.030, .046, .044, 0, 0), (-.010, .055, .051), (-.030, .056, .052)], st, sh, sub=3, seg=16); tube(ringpts(.056, .052, -.030, n=16), .005, gold, sh, closed=True, seg=5)      # shoulder cap
        kn = J.get('kn' + sd)
    for y in (1, -1): tube([(.030, y * .030, .100), (.026, y * .050, .165), (.002, y * .072, .215), (-.034, y * .086, .232)], [.007, .015, .017, .005], mat('#fdf8ea', .7), hd, seg=8)      # two plumes
    tube([(.066, 0, .100), (.080, 0, .060), (.082, 0, .012), (.076, 0, -.018)], .006, gold, hd, seg=6); ball(.012, team, hd, (.074, 0, .088), (.6, 1, 1.2), seg=8)      # sliding nose guard
    # dhal: hide shield with four bosses, on his back
    g = joint(sp, (-.108, .010, .120)); g.rotation_euler = (0, R(-4), 0); n, m = 36, 8; v, f, c = [(-.050, 0, 0)], [], [C(TEAM)]
    for r in range(1, m + 1):
        for k in range(n): a, q = 2 * math.pi * k / n, r / m; v.append((-.050 * (1 - q * q), .150 * q * math.cos(a), .150 * q * math.sin(a))); c.append(C(GLD) if q > .92 else C(TEAM) if q > .66 else C('#241812'))      # the owner's ring outside, dark hide within: a coloured field between four bosses would read as a cross
    for k in range(n):
        f.append((0, 1 + k, 1 + (k + 1) % n))
        for r in range(m - 1): a, b = 1 + r * n + k, 1 + r * n + (k + 1) % n; f.append((a, a + n, b + n, b))
    mesh(v, f, mat('#ffffff', .45, vcol=True), g, cols=c)
    for k in range(4): a = R(45 + 90 * k); ball(.017, gold, g, (-.036, .066 * math.cos(a), .066 * math.sin(a)), (.7, 1, 1), seg=8)
    # sabre in its scabbard at the left hip
    g = J['scabbard'] = joint(pel, (.050, .128, .010)); g.rotation_euler = (0, R(-32), R(6)); sheath = mat('#7a1c14', .5)
    tube([tuple(p) for p in _curve(-.02, .43, -1)], [.0165] * 12 + [.012], sheath, g, seg=7)
    for t in (0, 4, 11): p = _curve(-.02, .43, -1); q = p[t]; ball(.022, gold, g, q, (.7, .8, 1), seg=8)
    J['hilt'] = _hilt(joint(g, (.035, 0, 0)), True)


def _curve(a, b, way=1, bend=.085, n=12): return [Vector((-(a + (b - a) * k / n), 0, way * -bend * (k / n) ** 1.8)) for k in range(n + 1)]


def _hilt(g, back=False):
    """Grip, disc pommel and short cross guard of a talwar. The blade leaves along +X, or -X in the scabbard."""
    s = -1 if back else 1; gold = mat('#f0b030', .3, .6); rod((-.045 * s, 0, 0), (.038 * s, 0, 0), .0125, mat('#d8dde0', .35, .4), g, seg=8); rod((-.058 * s, 0, 0), (-.046 * s, 0, 0), .028, gold, g, seg=12); ball(.009, gold, g, (-.066 * s, 0, 0), seg=6); box(.018, .022, .098, (.044 * s, 0, 0), gold, g)
    for z in (-.05, .05): ball(.012, gold, g, (.044 * s, 0, z), seg=7)
    tube([(.044 * s, 0, .048), (.020 * s, 0, .062), (-.030 * s, 0, .052), (-.050 * s, 0, .024)], .0055, gold, g, seg=5); return g


def sabre(ha):
    """The curved talwar, edge down, longer than life so that it is seen."""
    g = joint(ha, (0, 0, -.018)); _hilt(g); v = []; st = mat('#dfe9ea', .35, .25)
    for k in range(13):
        t = k / 12; x = .05 + .50 * t; z = .100 * t ** 2.0; w = .024 * (1 - .15 * t) if k < 11 else (.014 if k == 11 else .001); y = .0065 * (1 - .5 * t); v += [(x, y, z), (x, 0, z - w), (x, -y, z), (x, 0, z + w * .75)]
    mesh(v, [(4 * r + i, 4 * r + (i + 1) % 4, 4 * r + 4 + (i + 1) % 4, 4 * r + 4 + i) for r in range(12) for i in range(4)], st, g, smooth=False); return g


PLAIN = set()      # the two first who were to carry their lance without the pennon (heroes.py); since Version 123 nobody has it


def lance(ha):
    """A bamboo lance with a square steel head and a pennon in the owner's colour."""
    g = joint(ha, (0, 0, -.018)); bam = mat('#c98a3a', .6); rod((-.62, 0, 0), (1.04, 0, 0), .0150, bam, g, seg=8); rod((-.70, 0, 0), (-.60, 0, 0), .006, mat('#8d9ba0', .4, .3), g, .018)
    for k in range(9): x = -.55 + .19 * k; rod((x, 0, 0), (x + .014, 0, 0), .0195, mat('#7a3a16', .7), g, seg=8)
    for x in (-.08, -.03, .02, .07): rod((x, 0, 0), (x + .03, 0, 0), .0180, mat(MAD if x in (-.08, .02) else GLD, .7), g, seg=8)
    rod((1.00, 0, 0), (1.07, 0, 0), .021, mat('#f0b030', .3, .6), g, .014, seg=8); v = [(1.06, 0, .012), (1.06, .012, 0), (1.06, 0, -.012), (1.06, -.012, 0), (1.12, 0, .028), (1.12, .018, 0), (1.12, 0, -.028), (1.12, -.018, 0), (1.31, 0, 0)]
    mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], mat('#d2dfe2', .4, .2), g, smooth=False); v, c = [], []
    if PLAIN or not os.environ.get('PENNON'): return g      # the owner's order: nobody carries a flag
    for i in range(17):
        u = i / 16
        for j in range(9): w = j / 8 - .5; L = .34 * (1 - 2 * abs(w) * .02); v.append((.93 + w * .20 * (1 - .80 * u) - .06 * u, .030 * math.sin(u * 7) * u, -.010 - L * u)); c.append(C(GLD) if abs(w) > .38 or u > .92 else C(CRM) if abs(w) < .10 else C(TEAM))
    mesh(v, [(i * 9 + j, i * 9 + j + 1, i * 9 + 10 + j, i * 9 + 9 + j) for i in range(16) for j in range(8)], mat('#ffffff', .9, vcol=True), g, cols=c); return g


ARMS['savar'] = {'spear': lance, 'sabre': sabre}


def fly(g, d, anim):
    """Turn a lance about its own length so that its flag streams behind a galloping horse, blows with the wind when the horse stands, and hangs from a lowered lance."""
    bpy.context.view_layer.update(); m = g.matrix_world.to_3x3().normalized(); x = m.col[0].normalized(); to = lambda k: Matrix.Rotation(math.radians(-45 * k), 3, 'Z') @ Vector((1, 0, 0))
    want = (to(7) if anim in ('idle', 'guard', 'hurt') else -to(d)) + Vector((0, 0, -.8)); want -= x * want.dot(x); now = -m.col[2]
    if want.length > .05: g.matrix_basis = g.matrix_basis @ Matrix.Rotation(math.atan2(x.dot(now.cross(want)), now.dot(want)), 4, 'X')


def lance_flag(J, p, d, anim, i, item):
    g = J['items']['spear']; g.location, g.rotation_euler = (0, 0, -.018), (0, 0, 0)
    if p['loose'] < .5 and anim != 'rot': fly(g, d, J.get('gait', anim))


def side_arms(J, p, d, anim, i, item):
    """blade 1: the sabre is in his hand and the lance hangs upright from its loop behind the right arm, its foot in the stirrup shoe."""
    b = p.get('blade', 0) > .5 and p['loose'] < .5 and anim != 'rot'; g = J['items']['spear']; hd = J['handR']
    for o in J['items']['sabre'].children: o.hide_render = not b
    if anim != 'rot' or i < 3:
        for o in J['hilt'].children: o.hide_render = b
    g.location, g.rotation_euler = (0, 0, -.018), (0, 0, 0)
    if b:
        bpy.context.view_layer.update(); m = J['body'].matrix_world @ Matrix.Translation((-.10, -.235, .52)); x = Vector((-.20, -.05, 1)).normalized(); y = Vector((0, 1, 0)); z = x.cross(y).normalized(); y = z.cross(x); m = m @ Matrix((x, y, z)).transposed().to_4x4()
        bpy.context.view_layer.update(); g.matrix_basis = hd.matrix_world.inverted() @ m
        for o in g.children: o.hide_render = False
    if p['loose'] < .5 and anim != 'rot': fly(g, d, J.get('gait', anim))


# ------------------------------------------------------------------ the savar: horse
def bard(b):
    """Horse armour of steel plates on quilted cloth: over the body, up the neck, before the face."""
    import horse; from horse import DYE as D, Kit, CLOTH, METAL, H, NECK, POLL, pick, zig, bars, fine
    st, dk = np.array(lin('#8d9aa3')), np.array(lin('#20282d'))
    def quilted(x, h, e, t):
        k = (abs((x + h) / .070 % 1 - .5) > .40) | (abs((x - h) / .070 % 1 - .5) > .40); return horse.weave(e, t, ((.014, D['gold']), (.030, zig(D['cream'], D['madder'], .040)), (.010, D['gold'])), pick(k, D['team'] * .45, D['team']))
    def plates(x, h, e, t):      # rows of upright plates, each row over the next, studs of brass
        r = h / .078; v = r % 1; u = (x / .052 + .5 * (np.floor(r) % 2)) % 1; c = st[None] * (.70 + .55 * v)[:, None] * (1.10 - .45 * abs(u - .5))[:, None]; c = pick((abs(u - .5) > .43) | (v < .10), dk, c); return horse.weave(e, t, ((.014, D['gold']), (.010, D['madder'])), pick(((u - .5) ** 2 * .45 + (v - .72) ** 2) < .008, D['gold'], c))
    b.cloth(-.42, .34, 44, quilted, .012, .13, fringe=(D['gold'], D['team'])); b.cloth(-.40, .32, 14, plates, .032, .12)
    b.collar(.385, .80, -48, .070, horse.strap_red, D['team'], D['gold']); b.saddle(D['madder']); b.chamfron()
    K = Kit(); a, z = Vector((NECK[0] - .02, 0, NECK[1] + .06)) * H, Vector((POLL[0] - .06, 0, POLL[1] - .10)) * H; ax = (z - a).normalized(); up = Vector((-ax.z, 0, ax.x)); up = up if up.x < 0 else -up; rows, cols = [], []      # crinet: lames over the crest of the neck
    for i in range(43):
        t = i / 42; c = a.lerp(z, t); v = (t * 7) % 1; r_, k_ = [], []
        for j in range(33):
            g = R(-112 + 224 * j / 32); q = up * math.cos(g) + Vector((0, math.sin(g), 0)); s = b.touch(c, q); r_.append(s + q * (.012 + .012 * (1 - v))); edge = min(j, 32 - j); k_.append(D['gold'] if edge < 1 or i in (0, 42) or v < .12 else D['team'] if edge < 5 else st * (.75 + .5 * v) * (1.0 if j % 6 else .55))
        rows.append(r_); cols.append(k_)
    K.rows(rows, cols, closed=False); b.gear.append(b.attach(K.make(CLOTH, b.tr), ['neck', 'trunk', 'head'], [.11 * H, .12 * H, .09 * H], 8))


# ------------------------------------------------------------------ the field gun. Lengths here are those of the ground, where a man is 1.3 high
WHEEL, BORE, VENT, ROD_ = .50, .82, -.37, 1.20      # wheel radius; from the trunnions to the muzzle and to the touch hole; length of the rammer


def linstock(ha):
    """The gunner's pole with a burning match in its fork."""
    g = joint(ha, (0, 0, -.018)); rod((-.42, 0, 0), (.50, 0, 0), .0125, mat('#8a4a22', .7), g, seg=7); rod((-.47, 0, 0), (-.41, 0, 0), .004, mat('#8d9ba0', .4, .3), g, .014); rod((.47, 0, 0), (.52, 0, 0), .018, mat('#f0b84a', .3, .5), g, seg=8)
    for s in (1, -1): tube([(.51, 0, 0), (.535, 0, s * .026), (.565, 0, s * .030), (.590, 0, s * .016)], .006, mat('#8d9ba0', .4, .3), g, seg=5)
    tube([(.53, 0, .018), (.500, .018, 0), (.46, .020, 0), (.42, -.018, 0), (.38, .018, 0), (.34, -.014, 0)], .0075, mat('#e6dab6', .9), g, seg=5); rod((.555, 0, .012), (.600, 0, .0), .008, mat('#e6dab6', .9), g, seg=5); ball(.016, glow('#ff6a1a', 2.6), g, (.605, 0, 0), seg=8); return g


def rammer_(ha):
    """Rammer: a wooden head, a sponge of fleece on the other half. The origin is the head, +X the tail. The gun places it."""
    g = joint(_root(ha) if ha else None); k = 1 / 1.10; w = mat('#d8a75c', .7); rod((0, 0, 0), (ROD_ * k, 0, 0), .0145, w, g, seg=8); rod((-.01, 0, 0), (.05, 0, 0), .050, mat('#8a4a22', .7), g, seg=12); rod((.05, 0, 0), (.075, 0, 0), .040, mat('#f0b84a', .3, .5), g, seg=12); rod((.095, 0, 0), (.20, 0, 0), .043, mat('#ece2cc', 1), g, .036, seg=12)
    for x in (.60, .66): rod((x, 0, 0), (x + .03, 0, 0), .018, mat(TEAM, .8), g, seg=8)
    return g


def shot(ha): g = joint(ha, (.030, .010, -.045)); ball(.062, mat('#3a3f44', .5, .3), g, seg=14); return g
def none_(ha): return joint(ha)


ARMS['gunner'], ARMS['rammer'], ARMS['loader'] = {'linstock': linstock}, {'rammer': rammer_}, {'shot': shot}


class Cannon:
    """A bronze gun on a two-wheeled carriage, its three men and, on the road, the pair of oxen that draw it. moves_gun.GUN says where everything is in each picture."""
    def __init__(self):
        from people import soldier
        self.men = {k: soldier(k, True) for k in ('gunner', 'rammer', 'loader')}
        for J in self.men.values():
            for o in J['pool'].children: o.parent = J['pool']
        self.root = joint(); self.build(); self.oxen = None

    def build(self):
        import horse; from horse import DYE as D, Kit, METAL, TIMBER, fine; self.car = c = joint(self.root, (0, 0, WHEEL)); W, B = Kit(), Kit(); wood = D['wood']
        # two cheeks of heavy plank from the breast to the trail, in the owner's colour between brass straps
        side = fine([(.40, 0, .115), (.18, 0, .165), (-.06, 0, .150), (-.45, 0, -.010), (-.90, 0, -.270), (-1.16, 0, -.400)], 6); n = len(side) - 1
        for y in (1, -1):
            rows, cols = [], []
            for i, p in enumerate(side):
                t = i / n; h = .125 - .045 * t; yy = y * (.135 - .070 * t); th = .030; col = D['gold'] if i in (0, 1, n - 1, n) or i % 7 in (3,) else D['team']; edge = D['gold'] if col is D['gold'] else D['team'] * .55
                rows.append([p + Vector((0, yy + a * th, b * h)) for a, b in ((-1, -1), (1, -1), (1, -.72), (1, .72), (1, 1), (-1, 1), (-1, .72), (-1, -.72))]); cols.append([edge, edge, col, col, edge, edge, col, col])
            W.rows(rows, cols); W.lathe(side[0] + Vector((.0, y * .135, 0)), (1, 0, 0), [(-.01, .10, D['gold']), (.012, .09, D['gold']), (.012, .0004, D['gold'])], 4)
            for k in range(1, 13): p = side[int(k * n / 13)]; B.ball(p + Vector((0, y * (.135 - .070 * k / 13) + y * .032, 0)), .017, D['gold'], 7)
            B.lathe((0, y * .10, .275), (0, y, 0), [(0, .052, D['bronze']), (.085, .052, D['gold']), (.085, .0004, D['gold'])], 12)      # trunnion under its cap square
            B.tube([(-.085, y * .137, .235), (-.055, y * .137, .325), (0, y * .137, .345), (.055, y * .137, .325), (.085, y * .137, .235)], .017, D['gold'], 6)
        for x, z in ((.30, .10), (-.42, .03), (-.80, -.20)): W.lathe((x, -.13, z), (0, 1, 0), [(0, .036, wood), (.26, .036, wood)], 8)
        W.lathe((0, -.42, 0), (0, 1, 0), [(0, .050, wood), (.84, .050, wood)], 10); W.tube([(-1.12, 0, -.385), (-1.24, 0, -.42)], .035, D['bronze'] * .6, 8); ring = [(-1.27 + .055 * math.cos(a), .055 * math.sin(a), -.42) for a in np.linspace(0, 6.283, 13)[:-1]]; B.tube(ring, .015, D['bronze'], 6, closed=True)
        W.tube([(-.30, 0, .10), (-.30, 0, .185)], .045, D['madder'], 6); W.make(TIMBER, c); B.make(METAL, c)      # the wedge under the breech
        # the barrel: rings, two lifting handles, a knob behind; the origin lies between the trunnions
        g = self.gun = joint(c, (0, 0, .275)); B = Kit(); b, o, d = D['bronze'] * 1.25, D['gold'], D['bronze'] * .7
        B.lathe((0, 0, 0), (1, 0, 0), [(-.66, .001, o), (-.655, .032, o), (-.62, .045, o), (-.585, .032, o), (-.565, .024, b), (-.54, .055, b), (-.51, .125, o), (-.49, .148, o), (-.455, .148, o), (-.45, .132, d), (-.44, .130, b), (-.33, .128, b), (-.325, .140, o), (-.295, .140, o), (-.29, .124, d), (-.10, .116, b), (-.095, .128, o), (-.065, .128, o), (-.06, .112, d),
                 (.14, .104, b), (.145, .117, o), (.175, .117, o), (.18, .100, d), (.42, .090, b), (.425, .101, o), (.445, .101, o), (.45, .088, d), (.66, .082, b), (.665, .094, o), (.685, .094, o), (.69, .086, d), (.76, .100, b), (.785, .116, o), (BORE, .112, o), (BORE + .004, .066, d), (BORE, .062, D['dark'] * .3), (BORE - .06, .058, D['dark'] * .1), (BORE - .06, .0004, D['dark'] * .1)], 22)
        for y in (1, -1): B.tube(fine([(-.06, y * .050, .100), (-.03, y * .056, .160), (.05, y * .056, .172), (.12, y * .050, .150), (.14, y * .046, .096)], 4), .0165, o, 6)
        for k in range(12):      # a garland cast on the breech and the chase
            a = 2 * math.pi * k / 12
            for x, r in ((-.21, .122), (.30, .096)): B.ball((x, r * math.cos(a), r * math.sin(a)), .014, o, 5)
        B.lathe((VENT, 0, .115), (0, 0, 1), [(0, .030, o), (.022, .030, o), (.022, .010, D['dark'] * .1), (.022, .0004, D['dark'] * .1)], 10); B.make(METAL, g); self.wheels = []
        for y in (1, -1):
            w = joint(c, (0, y * .34, 0)); self.wheels.append(w); W, B = Kit(), Kit(); r = WHEEL - .042; N = 72; ang = [2 * math.pi * k / N for k in range(N + 1)]; sec = ((-.055, -.030), (-.055, .030), (-.020, .036), (.020, .036), (.020, -.036), (-.020, -.036)); paint = lambda k: D['gold'] if k % 6 == 0 else D['team'] if (k // 6) % 4 == 0 else wood * 1.1      # three times round: a third of a turn brings it back to its first picture
            W.rows([[((r + a) * math.cos(q), b_, (r + a) * math.sin(q)) for a, b_ in sec] for q in ang], [[paint(k % N)] * 6 for k in range(N + 1)]); B.rows([[((r + a) * math.cos(q), b_, (r + a) * math.sin(q)) for a, b_ in ((.016, -.040), (.042, -.036), (.042, .036), (.016, .040))] for q in ang], [np.array(lin('#5a5f63'))] * (N + 1))
            for k in range(24): q = 2 * math.pi * k / 24; [B.ball((r * math.cos(q), s * .036, r * math.sin(q)), .0125, D['gold'], 6) for s in (1, -1)]
            for k in range(12):
                q = 2 * math.pi * (k + .5) / 12; h = D['team'] if k % 4 == 0 else wood * 1.15; W.lathe((0, 0, 0), (math.cos(q), 0, math.sin(q)), [(.06, .030, h), (.15, .022, h), (.17, .028, D['gold']), (.19, .022, h), (.40, .021, h), (.44, .026, wood)], 7)
            W.lathe((0, -y * .075, 0), (0, y, 0), [(0, .001, wood), (0, .075, wood), (.05, .092, wood), (.13, .080, wood), (.17, .064, wood)], 14); B.lathe((0, 0, 0), (0, y, 0), [(-.045, .092, D['gold']), (-.025, .096, D['gold']), (.040, .092, D['gold']), (.060, .086, D['gold']), (.095, .066, D['gold']), (.120, .058, D['gold']), (.135, .034, D['bronze']), (.150, .001, D['gold'])], 14); W.make(TIMBER, w); B.make(METAL, w)
        self.fire, self.jet = flash(g, (BORE + .01, 0, 0), .95, .26, 5), flash(g, (VENT, 0, .13), .26, .09, 2); self.jet.rotation_euler = (0, R(-90), 0)
        self.heap = joint(self.root); iron = mat('#3a3f44', .5, .3)      # shot and a powder keg, set down beside the gun
        for p in ((0, 0), (.13, .02), (.06, .115), (-.07, .11)): ball(.066, iron, self.heap, (p[0], p[1], .064), seg=12)
        ball(.066, iron, self.heap, (.045, .070, .165), seg=12); K = Kit(); K.lathe((-.32, .10, 0), (0, 0, 1), [(0, .001, wood), (0, .105, wood), (.05, .118, wood), (.055, .123, D['gold']), (.085, .125, D['gold']), (.09, .124, wood), (.15, .127, wood), (.21, .124, wood), (.215, .125, D['gold']), (.245, .123, D['gold']), (.25, .118, wood), (.30, .105, wood), (.30, .100, D['pale']), (.285, .092, wood), (.285, .001, wood)], 14); K.make(TIMBER, self.heap)
        self.carmesh = [o for o in self.car.children_recursive if o.type == 'MESH' and o.parent not in (self.fire, self.jet)]

    def herd(self):
        """The pair of oxen under their yoke, from beasts.py; pull() sets their steps. Built only when they are first needed."""
        import core, beasts; core.INK = .62; from horse import DYE as D, Kit, CLOTH; from moves_gun import OX; k = OX['size']; self.oxen = joint(self.root); self.team = [beasts.Beast('ox'), beasts.Beast('ox')]
        self.gait = beasts.moves_beasts.cattle_gait('pull'); self.gait.stride = OX['stride'] / k; self.yoke = joint(self.oxen); beasts.yoke(self.yoke, OX['y'] / k, back=(OX['hitch'][0] - OX['x']) / k - beasts.NAPE, low=.99 - OX['hitch'][2] / k)
        for b in self.team: b.root.parent = self.oxen
        self.pull(0); skins = []
        for i in range(8): b = self.team[0]; b.pose(beasts.pose_of(b.B, (self.gait, i / 8), 0), 0, k); skins.append(b.shape)
        v = np.vstack(skins); v = v[(v[:, 2] > .5) & (abs(v[:, 1]) < .34)]; turn = np.arctan2(v[:, 1], v[:, 2] - .72); far = np.hypot(v[:, 1], v[:, 2] - .72); rows, cols = [], []      # a cloth laid over the back behind the hump, with a border: as wide as the ox is at each place, whatever his step
        for a in range(17):
            x = -.40 + .44 * a / 16; r_ = []; near = abs(v[:, 0] - x) < .035
            for b in range(23): q = R(-100 + 200 * b / 22); m = far[near & (abs(turn - q) < .10)]; m = (m.max() if len(m) else .24) + .020; r_.append((x, m * math.sin(q), .72 + m * math.cos(q)))
            r_ = np.array(r_); r_[1:-1] = (r_[:-2] + 2 * r_[1:-1] + r_[2:]) / 4; rows.append(r_)
        rows = np.array(rows); rows[1:-1] = (rows[:-2] + 2 * rows[1:-1] + rows[2:]) / 4
        for a in range(17): cols.append([(lambda e: D['gold'] if e == 0 or e == 3 else D['cream'] if e == 1 and (a + b) % 2 else D['madder'] if e < 3 else D['team'])(min(a, 16 - a, b, 22 - b)) for b in range(23)])
        for b in self.team: K = Kit(); K.rows([[Vector(p) for p in r] for r in rows], cols, closed=False); K.make(CLOTH, b.root)

    def pull(self, i):
        """Picture i of 8 of their walk: the two do not keep step. i None: they stand."""
        import beasts; from moves_gun import OX; k = OX['size']; z = []
        for b, y, late in zip(self.team, (1, -1), (0, .40)): b.pose(beasts.pose_of(b.B, beasts.moves_beasts.COW_STAND[0 if y > 0 else 1] if i is None else (self.gait, (i / 8 + late) % 1), 0), 0, k); b.root.location = (OX['x'], y * OX['y'], 0); v = b.shape; z.append(v[(abs(v[:, 0] - beasts.NAPE) < .035) & (abs(v[:, 1]) < .05), 2].max())
        self.yoke.scale = (k,) * 3; self.yoke.location = (OX['x'] + beasts.NAPE * k, 0, (sum(z) / 2 + .022) * k)

    def pose(self, anim, i, n, d):
        from people import apply, reach, P
        import moves_gun as mg; f = mg.GUN[anim][i]; F = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.root.matrix_basis = F; rot = i if anim == 'rot' else -1; show = lambda g, on_: [setattr(o, 'hide_render', not on_) for o in g.children_recursive]
        march = anim == 'walk'; self.car.location = (f['x'], 0, WHEEL + f['lift']); self.car.rotation_euler = (R(f['roll']), R(f['tip']), R(180 if march else f['turn'])); self.gun.rotation_euler = (R(f['spin']), -R(f['el']), 0); self.gun.location = Vector((0, 0, .275)) + Vector(f['off'])
        for w, y, q in zip(self.wheels, (1, -1), f['wheels']): w.location, w.rotation_euler = ((0, y * .34, 0), (0, R(f['spun']), 0)) if q is None else (q[:3], [R(a) for a in q[3:]])
        show(self.fire, f['fl'] == 1); show(self.jet, f['fl'] in (1, 2)); self.jet.scale = (1,) * 3 if f['fl'] == 1 else (.55,) * 3; show(self.heap, not march); self.heap.matrix_basis = Matrix.Translation(mg.HEAP)
        if march and not self.oxen: self.herd()
        if self.oxen:
            show(self.oxen, march)
            if march: self.pull(i)
        bpy.context.view_layer.update()
        if anim in ('die', 'rot'):      # whatever is lowest rests on the ground
            low = min((np.c_[self._co(o), np.ones(len(o.data.vertices))] @ np.array(o.matrix_world)[2]).min() for o in self.carmesh); self.car.location.z -= low; bpy.context.view_layer.update()
        for who, J in self.men.items():
            x, y, turn, p, item = f[who]; q = F @ Vector((x, y, 0)); apply(J, p, d - turn / 45, anim, i, item)
            for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
            bpy.context.view_layer.update()
            if who == 'rammer' and p['loose'] < .5: self.serve(J, f['rod'], p)
            if who == 'rammer': [setattr(o, 'hide_render', not (p['loose'] < .5)) for o in J['items']['rammer'].children]

    def _co(self, o):
        if 'co' not in self.__dict__: self.co = {}
        if o.name not in self.co: a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); self.co[o.name] = a.reshape(-1, 3)
        return self.co[o.name]

    def serve(self, J, r, p):
        """The rammer goes where it is wanted and the man's hands follow. ('bore', how deep, right hand, left hand) or ('held', foot, direction, right hand, left hand or None)."""
        from people import reach
        inv = J['root'].matrix_world.inverted(); g = J['items']['rammer']; face = J['root'].matrix_world.to_3x3().normalized(); u = 1 / 1.10
        if r[0] == 'bore': m = self.gun.matrix_world; a = inv @ (m @ Vector((BORE - r[1], 0, 0))); x = inv.to_3x3() @ (m.to_3x3() @ Vector((1, 0, 0))); hr, hl = r[2], r[3]
        else: a, x, hr, hl = Vector(r[1]), Vector(r[2]), r[3], r[4]
        aim_at(g, a, x, (0, 0, 1) if abs(x.normalized().z) < .9 else (1, 0, 0)); bpy.context.view_layer.update(); W = J['root'].matrix_world
        for sd, h in (('R', hr), ('L', hl)):
            if h is not None: reach(J, sd, W @ (g.matrix_basis @ Vector((h * u, 0, 0))), face @ Vector(p['v' + sd]))
