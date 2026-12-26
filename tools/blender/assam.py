"""What the people of Lachit Borphukan's campaign wear (Assam, 1667 to 1671); heroes.py and footheroes.py ask this file for it.

Known. The Ahoms: a Persian writer who came with the army of 1662 tells of a cloth round the hips, one over the shoulder and one round the head, and bare feet (as story_lachit.py has it; the book
itself was not opened). The king gave Lachit Borphukan a sword with a golden hilt, the hengdang: a sword with one edge and a long handle, like the dha of Burma; handle and scabbard were of gold, silver or wood by the rank of the man, and only high officers carried it (Wikipedia, "Hengdang"). Bagh Hazarika: tradition only, a Muslim
of Assam; his looks are told nowhere. Firuz Khan was the emperor's faujdar of Guwahati, Mir Nawab an officer of the first line at Alaboi, Madanavati a rider in full armour of whom only the Assamese
chronicles tell. Raja Ram Singh of Amber: a Kachhwaha Rajput prince of the Mughal court (docs/campaigns.md); the beldars were the pioneers of that army, with hoes, axes and baskets.
Ours: every face; Lachit Borphukan's short quilted war coat of dark red with gold, the round quilted cap with a gilt stud and a flap over the nape, the white cloth with red ends over his shoulder,
the scabbard in his left hand; Bagh Hazarika's green jacket, white head cloth, short beard and the water skin on his back; the pot, the basket and the wicker shield and how they are carried;
the colours of all the Mughal officers, their horses and horse cloths; Raja Ram Singh's white coat with gold, his red turban with an aigrette and the pearls; the mail over Madanavati's face.
No likeness of any of them from their own time was before us."""
from core import *
import people as pe
from people import edged, weave, on, beads, dyed, ringpts, C, CRM, GLD, MAD, TEAM
import vijaya as vi

WHITE, LAC, PINE, MUGA = '#f4ecd8', '#7a1c20', '#2f5a3c', '#c9963a'      # lac red and the gold-brown of muga silk
ahom = lambda skin, **k: {**dict(skin=skin, torso='bare', dhoti=edged(WHITE, (.012, LAC)), pleat=(WHITE, '#cdbf9e'), hem=.215, beard=None, tache='thin', hat=None, trim=GLD, shins=None, barefoot=True), **k}
FOOT_GEAR = dict(
    lachit=dict(skin='#b98556', torso='quilt', coat=(LAC, '#a8482c', GLD), edge=GLD, sleeve=edged(LAC, (.012, GLD)), dhoti=edged(WHITE, (.012, GLD), (.016, LAC)), pleat=(WHITE, '#cdbf9e'), hem=.250, beard=None, tache='thin', hat=None, trim=GLD, shins=None, barefoot=True, torque=True),
    baghhazarika=dict(skin='#a9744a', torso='tunic', coat=edged(PINE, (.010, MUGA)), skirt=edged(PINE, (.012, MUGA)), sleeve=edged(PINE, (.012, MUGA)), dhoti=edged(WHITE, (.012, PINE)), pleat=(WHITE, '#cdbf9e'), hem=.225, beard='short', tache='up', hat=None, trim=MUGA, shins=None, barefoot=True),
    potbearer=ahom('#a26a40'), basketman=ahom('#9a6238', hem=.190, tache='none'),
    beldar=dict(skin='#a5683e', torso='tunic', coat='#8a7a5c', skirt=edged('#8a7a5c', (.012, '#5a4a30')), sleeve='#8a7a5c', dhoti=edged('#d8ccb0', (.012, '#5a4a30')), pleat=('#d8ccb0', '#a59674'), hem=.200, beard='short', tache='droop', hat=None, trim='#5a4a30', shins='wrap', wrap=('#c9b68c', '#5a4a30')))
FOOT_KIN = dict(lachit='swordsman', baghhazarika='swordsman', potbearer='villager', basketman='villager', beldar='swordsman')
FOOT_SIZES = dict(lachit=.77, baghhazarika=.75, potbearer=.72, basketman=.72, beldar=.74)
COMMON = ('potbearer', 'basketman', 'beldar')      # they can fall: pictures of it are made
NO_SHIELD = ('lachit',)


# ------------------------------------------------------------------ things held
def hengdang(ha):
    """The sword of an Ahom noble: a long, slightly curved blade with one edge, and a long golden grip with a round end. +X along the blade."""
    g = joint(ha, (0, 0, -.018)); gold, st = mat('#f0b030', .3, .6), mat('#dfe9ea', .35, .25); rod((-.150, 0, 0), (.050, 0, 0), .0150, gold, g, seg=10); ball(.026, gold, g, (-.160, 0, 0), (1.2, 1, 1), seg=12)
    for x in (-.10, -.04, .02): rod((x, 0, 0), (x + .012, 0, 0), .0185, mat('#b0202a', .4), g, seg=10)
    rod((.050, 0, 0), (.066, 0, 0), .030, gold, g, seg=14); v = []
    for x, w, t, up in ((.066, .017, .0075, 0), (.25, .019, .0070, .006), (.45, .021, .0060, .022), (.60, .022, .0050, .046), (.68, .016, .004, .064), (.73, .003, .002, .080)): v += [(x, 0, up + w), (x, t, up), (x, 0, up - w), (x, -t, up)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(len(v) // 4 - 1) for i in range(4)], st, g, smooth=False); return g


def dao(ha):
    """The broad blade of the hills and the valley: narrow at the grip, broad and square at the end, a plain wooden grip bound with cane."""
    g = joint(ha, (0, 0, -.018)); st = mat('#cfd8d8', .35, .3); rod((-.085, 0, 0), (.045, 0, 0), .0130, mat('#5a3820', .8), g, seg=8); v = []
    for x in (-.06, -.02, .02): rod((x, 0, 0), (x + .010, 0, 0), .0150, mat('#c9ab70', .9), g, seg=8)
    for x, w, t in ((.045, .014, .0070), (.20, .020, .0065), (.38, .030, .0055), (.50, .038, .0045), (.515, .036, .002)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(len(v) // 4 - 1) for i in range(4)], st, g, smooth=False); return g


def hoe(ha):
    """The digging hoe of a beldar: a short ash shaft, a broad iron blade set across it. Built like a sword: +X along the shaft."""
    g = joint(ha, (0, 0, -.018)); iron = mat('#7d868c', .45, .4); rod((-.12, 0, 0), (.50, 0, 0), .0145, mat('#a9743a', .7), g, seg=8); rod((.47, 0, 0), (.53, 0, 0), .0210, iron, g, seg=8)
    mesh([(.50 + x, y, z) for x, y, z in ((-.006, -.070, -.020), (.006, -.070, -.020), (.006, .070, -.020), (-.006, .070, -.020), (-.050, -.082, -.200), (-.044, -.082, -.200), (-.044, .082, -.200), (-.050, .082, -.200))], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], iron, g, smooth=False); return g


def cane_shield(g, r=.118):
    """A small round shield of cane, wound in rings, a brass boss; it faces +y."""
    n = 36; v, c, f = [(0, .040, 0)], [C('#d8a23a')], []
    for q in range(1, 9):
        for k in range(n): a, u = 2 * math.pi * k / n, q / 8; v.append((r * u * math.cos(a), .040 * (1 - u * u), r * u * math.sin(a))); c.append(C('#d8a23a') if u < .2 else C(TEAM) if u > .86 else C('#b98a4a' if q % 2 else '#8a5f2a'))
    for k in range(n):
        f.append((0, 1 + k, 1 + (k + 1) % n))
        for q in range(7): a, b = 1 + q * n + k, 1 + q * n + (k + 1) % n; f.append((a, a + n, b + n, b))
    mesh(v, f, mat('#ffffff', .7, vcol=True), g, cols=c)


def wicker_shield(g):
    """The big shield of a pioneer: wicker woven over three upright staves, as tall as a man's trunk, curved round him; an arrow or two stuck in it. It faces +y."""
    n, m = 22, 26; W, H = .30, .66; v, c = [], []
    for j in range(m + 1):
        for i in range(n + 1):
            a = R(-52 + 104 * i / n); z = -H * .56 + H * j / m; e = .010 * (1 if (i // 2 + j) % 2 else -1) if 0 < j < m else 0; v.append((W * math.sin(a), .060 + (.13 + e) * math.cos(a) - .13, z)); c.append(C('#5a3f1c') if j in (0, m) or i in (0, n) else C('#c9a45c' if (i // 2 + j) % 2 else '#9a742f'))
    w = n + 1; mesh(v, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)], mat('#ffffff', .9, vcol=True), g, cols=c)
    for a in (-34, 0, 34): rod((W * math.sin(R(a)), .074 + .13 * math.cos(R(a)) - .13, -H * .60), (W * math.sin(R(a)), .074 + .13 * math.cos(R(a)) - .13, H * .48), .011, mat('#5a3820', .8), g, seg=6)
    for z in (-.20, .14): tube([(W * math.sin(R(a)), .072 + .13 * math.cos(R(a)) - .13, z) for a in range(-52, 53, 8)], .0085, mat(TEAM, .8), g, seg=6)
    for x, z, t in ((.10, .16, 20), (-.07, -.06, -14)): q = joint(g, (x, .060, z)); q.rotation_euler = (R(t), 0, R(t)); rod((0, 0, 0), (0, .20, 0), .0045, mat('#c9ab70', .8), q, seg=5); box(.004, .050, .034, (0, .185, 0), mat('#e9e2d0', .9), q)


def war_cap(hd, cloth=LAC, stud=True):
    """A round cap of quilted cloth: ribs from the crown, a gilt stud on top, a band round the brow, a flap over the nape."""
    cl, dk, gold = mat(cloth, .85), mat(cloth + '*.6', .9), mat('#f0b030', .3, .6); P = [(.034, .084, .074, -.006), (.062, .085, .074, -.007), (.096, .074, .064, -.009), (.122, .050, .043, -.011), (.136, .016, .014, -.012)]
    loft(P, cl, hd, sub=4, seg=28)
    for k in range(10): a = 2 * math.pi * k / 10; tube([(x + (rx + .002) * math.cos(a), (ry + .002) * math.sin(a), z) for z, rx, ry, x in P], .0038, dk, hd, seg=4)
    tube(ringpts(.086, .076, .040, .006, n=28, cx=-.006), .0090, gold if stud else dk, hd, closed=True, seg=7)
    if stud: ball(.0150, gold, hd, (-.012, 0, .142), seg=10)
    dyed([(.050, .050, .070, -.062, 0), (.0, .046, .078, -.080, 0), (-.055, .040, .082, -.088, 0)], edged(cloth, (.010, GLD if stud else cloth + '*.6')), hd, n=3, amp=.05, dark=.4, seg=26)      # over the nape
    ball(.070, mat('#15100e', .8), hd, (-.020, 0, .020), (1.0, 1.0, .8), seg=16)


def head_cloth(hd, cloth=WHITE, edge=LAC):
    """A cloth wound twice round the head, its end standing out at the left."""
    cl, ed = mat(cloth, .9), mat(edge, .85); n = 26; ball(.079, cl, hd, (-.012, 0, .070), (1.0, .92, .62), seg=18)
    for z, t, r in ((.044, .010, .0165), (.066, -.012, .0170), (.088, .008, .0140)): tube([(-.008 + (.088 - (z - .044) * .35) * math.cos(a), (.077 - (z - .044) * .35) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], r, cl, hd, closed=True, seg=8)
    tube([(-.008 + .0905 * math.cos(a), .0795 * math.sin(a), .034 + .010 * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], .0052, ed, hd, closed=True, seg=5)
    loft([(0, .010, .020), (.035, .008, .026), (.062, .004, .022)], cl, hd, loc=(-.030, .074, .082), rot=(-30, 0, 0), sub=3, seg=10); ball(.066, mat('#15100e', .8), hd, (-.026, 0, .010), (1.0, 1.0, .8), seg=16)


def shoulder_cloth(sp, cloth=WHITE, edge=LAC):
    """The cloth over the left shoulder, its two ends, each with a broad red band, hanging before and behind."""
    pat = lambda x, d: C(edge) if d < .050 or x < .07 or x > .93 else C(cloth)
    pe.ribbon([on(a, z, g) for a, z, g in ((34, -.060, .034), (36, .030, .030), (40, .120, .026), (52, .200, .022), (76, .252, .020), (100, .272, .020), (126, .250, .022), (144, .190, .026), (152, .100, .030), (156, .010, .034), (158, -.070, .040))], .092, pat, sp, .013, 3, nx=17)


def water_skin(sp):
    """A full water skin on his back, on a cord over the right shoulder."""
    hide = mat('#6a4a2c', .6); g = joint(sp, (-.128, .010, .110)); g.rotation_euler = (R(8), R(-8), 0); loft([(-.130, .030, .034), (-.090, .060, .070), (-.010, .072, .086), (.070, .058, .070), (.120, .026, .030), (.150, .018, .018)], hide, g, sub=4, seg=18)
    rod((0, 0, .150), (0, 0, .172), .0150, mat('#c9ab70', .9), g, seg=8); tube([on(a, z, .028) for a, z in ((170, .236), (215, .268), (262, .280), (308, .240), (340, .160), (352, .080), (330, .030), (270, .020), (200, .050))], .0070, mat('#c9ab70', .9), sp, seg=6)


def pot(par, at, r=.118):
    """A round pot of red clay with a narrow neck and a turned rim, wet and dark below."""
    g = joint(par, at); clay, wet = mat('#b5562c', .6), mat('#7a3418', .45); loft([(-r * .92, r * .30, r * .30), (-r * .70, r * .78, r * .78), (-r * .10, r, r), (r * .50, r * .80, r * .80), (r * .86, r * .42, r * .42), (r * 1.02, r * .40, r * .40), (r * 1.12, r * .56, r * .56)], clay, g, sub=4, seg=22)
    loft([(-r * .93, r * .28, r * .28), (-r * .72, r * .775, r * .775), (-r * .36, r * .96, r * .96)], wet, g, sub=3, seg=22); tube(ringpts(r * .57, r * .57, r * 1.12, n=18), .0080, clay, g, closed=True, seg=6); ball(r * .40, mat('#2a3a44', .15), g, (0, 0, r * 1.04), (1, 1, .12), seg=12); return g


def basket(par, at, r=.185):
    """A shallow basket of split bamboo, heaped with brown earth."""
    g = joint(par, at); dyed([(.120, r, r), (.085, r * .96, r * .96), (.030, r * .76, r * .76), (-.004, r * .44, r * .44)], pe.weave('check', 18, .026, '#e8cf8a', '#c9a352', '#a8842f'), g, n=1, amp=0, dark=0, seg=72); tube(ringpts(r, r, .120, n=28), .0105, mat('#b98a3a', .8), g, closed=True, seg=6)
    earth = mat('#4a2e1a', .95, noise=.25, scale=30); ball(r * .90, earth, g, (0, 0, .112), (1, 1, .46), seg=18)
    for x, y, q in ((.05, .03, .050), (-.06, .05, .040), (-.02, -.07, .044), (.07, -.05, .034)): ball(q, earth, g, (x, y, .178), (1, 1, .7), seg=8)
    ball(.060, mat(TEAM, .85), g, (0, 0, -.012), (1.25, 1.25, .30), seg=12); return g      # the pad of cloth between head and basket


def scabbard(g):
    """The scabbard of the hengdang in the left hand: dark wood, three gold bands, a red cord."""
    q = joint(g, (-.010, -.060, -.040)); q.rotation_euler = (0, R(22), R(8)); rod((-.34, 0, 0), (.30, 0, 0), .0190, mat('#2a1c16', .5), q, .0150, seg=8); gold = mat('#f0b030', .3, .6)
    for x in (-.33, -.05, .27): rod((x, 0, 0), (x + .035, 0, 0), .0215, gold, q, seg=8)
    tube([(.20, .012, 0), (.10, .034, -.02), (.0, .012, 0)], .0055, mat('#b0202a', .7), q, seg=5)


# ------------------------------------------------------------------ how the carriers move
_POT = dict(armL=1, oL=(.050, .262, 1.085), vL=(-.1, 1, -.4))      # the left hand steadies the pot on the shoulder
_BSK = dict(armL=1, armR=1, oL=(.030, .178, 1.246), oR=(.030, -.178, 1.246), vL=(.3, 1, -.3), vR=(.3, -1, -.3))      # both hands at the rim of the basket


def _with(keys, **o):
    return (lambda i, n: {**pe.frame_pose('villager', '', i, n, keys), **o}) if callable(keys) else (lambda i, n: {**dict(pe.at(keys, i / max(1, n - 1))), **o})


def tip(i, n):
    """He bends and tips the basket forward off his head: the earth goes where it is needed."""
    k = math.sin(math.pi * i / (n - 1)) ** .8; return pe.P(foot=1, gL=(.10, .08, 0), gR=(-.08, -.08, 0), tL=8, tR=24, dz=.04 + .07 * k, sp=6 + 34 * k, head=10 * k, **{**_BSK, 'oL': (.030 + .30 * k, .178, 1.246 - .22 * k), 'oR': (.030 + .30 * k, -.178, 1.246 - .22 * k)})


def shove(i, n):
    """A man with a pot is no soldier: he strikes out with a short stick in his right hand and keeps the pot where it is."""
    t = i / (n - 1); k = math.sin(math.pi * min(1, t / .55)) if t < .55 else 0; back = max(0, 1 - abs(t - .2) / .2); f = max(0, 1 - abs(t - .55) / .25)
    return pe.P(foot=1, gL=(.12 + .05 * f, .08, 0), gR=(-.10, -.08, 0), tL=6, tR=30, dz=.03 + .03 * f, sp=4 + 10 * f - 6 * back, sy=-14 * back + 16 * f, hy=6, armR=1, oR=(.10 - .16 * back + .34 * f, -.22, .86 + .18 * back - .10 * f), vR=(-.4, -.8, -.5), ax=(.5 + .5 * f - .6 * back, -.1, .6 * back + .5 - .5 * f), **_POT)


def foot_sets(pe_, mv):
    """The carriers have movements of their own: they stand, walk, do their one piece of work, reel and fall."""
    V = {q[0]: q for q in pe_.SETS['villager']}; walk = lambda o: (lambda i, n: {**pe_.walk(8)[i], **o}); fall = lambda i, n: dict(pe_.at(pe_.DIE, i / (n - 1)))
    stand = lambda o: (lambda i, n: pe_.P(**{**pe_.STAND, 'sp': 3 + 1.2 * math.sin(2 * math.pi * i / n), 'hy': 4 + 10 * math.sin(2 * math.pi * i / n), **o}))
    reel = lambda o: (lambda i, n: pe_.P(**{**pe_.STAND, 'sp': -8 - 6 * i, 'x': -.03 - .03 * i, 'head': -8, **o}))
    pe_.SETS['potbearer'] = [('idle', 8, '', stand(_POT)), ('walk', 8, '', walk(_POT)), ('attack', 8, 'lathi', shove), ('hurt', 2, '', reel(_POT)), ('die', 8, '', fall), ('rot', 5, '', None)]
    pe_.SETS['basketman'] = [('idle', 8, '', stand(_BSK)), ('walk', 8, '', walk(_BSK)), ('tip', 8, '', tip), ('hurt', 2, '', reel(_BSK)), ('die', 8, '', fall), ('rot', 5, '', None)]
    for k in ('potbearer', 'basketman'): pe_.TIMES[k] = {'idle': 3.2}; pe_.TWIN[k] = {}


def foot_arms(ma, gu):
    return dict(lachit={'sword': hengdang}, baghhazarika={'sword': dao}, beldar={'sword': hoe})


def foot(J, role, sp, pel, hd):
    """What each of the people on foot has of his own."""
    import maratha as ma
    vi.bare(hd); gold = mat('#f0b030', .3, .6); sh = J.get('shield')
    if role == 'lachit':
        war_cap(hd); shoulder_cloth(sp); vi.sash(pel, TEAM); J['after'] = lambda J, p, *a: ma.skirt(J, p, *a, look=lambda u, q: C(LAC) if (u * 24) % 1 > .12 else C('#a8482c'), cut=.52, hem=GLD, band=GLD)
        if sh: scabbard(sh)
        for y in (1, -1): ball(.0120, gold, hd, (.004, y * .071, -.034), (.7, .7, 1.1), seg=8)
    if role == 'baghhazarika':
        head_cloth(hd, WHITE, PINE); water_skin(sp); vi.sash(pel, TEAM, MUGA)
        if sh: cane_shield(sh)
    if role == 'beldar':
        head_cloth(hd, '#c9b68c', '#5a4a30'); st = mat('#aab4b8', .35, .4)
        if sh: q = joint(sh, (-.06, 0, 0)); q.rotation_euler = (0, R(-90), 0); q.scale = (.86, .86, .86); wicker_shield(q)
        g = joint(pel, (-.060, -.122, .050)); g.rotation_euler = (R(-20), R(8), 0); rod((0, 0, -.20), (0, 0, .10), .0115, mat('#8a5a30', .8), g, seg=8); box(.026, .040, .046, (0, 0, .075), st, g)      # his axe in the belt
        mesh([(x, -y, z) for y, w, h in ((.018, .011, .022), (.100, .003, .052)) for x in (-w, w) for z in (.075 - h, .075 + h)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)], st, g, smooth=False)
        tube([on(a, .040, .020) for a in range(0, 360, 15)], .0100, mat(TEAM, .8), sp, closed=True, seg=6)
    if role == 'potbearer': head_cloth(hd, WHITE, LAC); pot(sp, (.0, .150, .392)); tube([on(a, .030, .018) for a in range(0, 360, 15)], .0100, mat(TEAM, .8), sp, closed=True, seg=6)
    if role == 'basketman': head_cloth(hd, '#e6d8b4', '#8a5a24'); basket(hd, (-.010, 0, .128)); tube([on(a, .030, .018) for a in range(0, 360, 15)], .0100, mat(TEAM, .8), sp, closed=True, seg=6)


# ------------------------------------------------------------------ the riders
# who: whose movements, size, the horse's coat, the horse's cloth (a name in horse.py), what he fights with
RIDERS = dict(firuzkhan=('savar', .78, '#8a4a22', 'riding_cloth', 'sabre'), ramsingh=('rajput', .79, '#d9d0bd', 'king_cloth', 'sword'), madanavati=('ghuridlancer', .78, '#231c1a', 'riding_cloth', 'lance'),
              mirnawab=('savar', .77, '#54331f', 'riding_cloth', 'sabre'), amberhorse=('rajput', .75, '#7a4522', 'rajput_cloth', 'sword'))
RIDERS_FALL = ('amberhorse',)      # a common horseman: he can fall
BARDED = ('madanavati',)      # whose horse wears steel
JADE, WINE, NIGHT, KESAR = '#2f6b4a', '#7e1c1e', '#2c2a4a', '#e07a1c'


def riders(court, mailed, plated, quilted):
    dots = weave('dot', 13, .042, '#f6efdc', '#d8a02c')
    return dict(
        firuzkhan=court(JADE, '#f6efdf', skin='#c39064', beard='full', tache='droop', grey=True, hat=None, baldric=True, dagger=True),
        ramsingh=court(dots, '#b3241c', skin='#b57c4c', beard=None, tache='up', hat=None, torque=True, beads=True, dagger=True),
        madanavati=mailed(NIGHT, '#e8c98a', skin='#b8855a', beard=None, tache='none', hat='helmet', metal='#c9d2d6', spire=True),
        mirnawab=plated(WINE, ('#59646d', '#a9b5bc'), GLD, skin='#bd8a5c', beard='short', tache='up', hat='helmet', metal='#c9d2d6', spire=True, dagger=True),
        amberhorse=mailed(KESAR, '#f6efdf', skin='#a86538', beard='full', tache='up', hat='pagri', plain=True, cloth='#b3241c', baldric=True, dagger=True))


def face_mail(hd):
    """Mail hanging from the rim of the helmet over cheeks, chin and neck: only the eyes are seen."""
    n, m = 40, 12; v, c = [], []; ring = pe.rings('#b4bec3', '#3d4650', 34, .016)
    for j in range(m + 1):
        t = j / m
        for i in range(n + 1):
            a = R(-176 + 352 * i / n); eye = max(0, math.cos(a)) ** 5; z = .036 - .020 * eye * (1 - t) - (.165 + .012 * math.cos(a)) * t; r = 1 + .16 * t ** 1.4
            v.append((-.006 + .086 * r * math.cos(a), .076 * r * math.sin(a), z)); c.append(C(GLD) if j == m else ring(i / n, .165 * t))
    w = n + 1; mesh(v, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)], mat('#ffffff', .4, .3, vcol=True), hd, cols=c)


def ride(J, role, sp, pel, hd, H):
    """What each rider has of his own. H: the tools of heroes.py."""
    gold, pearl = mat('#f0b030', .3, .6), mat('#fdf8ea', .3)
    if role == 'firuzkhan': vi.bare(hd); H['court_turban'](hd); vi.sash(pel, TEAM)
    if role == 'mirnawab': vi.sash(pel, TEAM)
    if role == 'madanavati': face_mail(hd); vi.sash(pel, TEAM)
    if role == 'ramsingh':      # the red turban of his house with a jewel and a black aigrette, pearls in three rows, a broad sash, armlets
        vi.bare(hd); H['wound_turban'](hd, '#b3241c', '#f0c25c', .012); H['big_moustache'](hd); vi.sash(pel, TEAM); H['armlets'](J, False)
        ball(.0180, gold, hd, (.090, 0, .082), (.55, 1, 1.35), seg=12); ball(.0100, mat('#1f8f5a', .2), hd, (.099, 0, .082), (.6, 1, 1.25), seg=8)
        tube([(.086, 0, .100), (.090, 0, .150), (.070, 0, .200), (.030, 0, .232), (-.020, 0, .236)], [.005, .012, .016, .013, .004], mat('#17161c', .8), hd, seg=8)
        for dp, r_ in ((.040, .0085), (.070, .0085), (.100, .0080)): beads([on(a, .268 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .024) for a in range(-126, 127, 9)], r_, ('#fdf8ea',), sp, .010)
        for y in (1, -1): ball(.0115, pearl, hd, (.006, y * .070, -.036), seg=8)
    if role == 'amberhorse': H['big_moustache'](hd); vi.sash(pel, TEAM)
    if role in ('ramsingh', 'amberhorse'): J['shield'] = joint(J['elL'], (.0, .038, -.105)); H['ma'].dhal(J['shield'], .154)
