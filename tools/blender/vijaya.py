"""What the people of the campaign of Emperor Krishnadevaraya wear (1509 to 1520); heroes.py and footheroes.py ask this file for it.

Emperor Krishnadevaraya: Domingo Paes, who saw him about 1520, tells of a man of middle height, rather stout, in white cloth worked with roses of gold and a cap of brocade
(as others quote him: we could not open the book). The tall round-topped cap (kullayi): the bronze at Tirumala that bears his name, from memory. In battle a quilted coat over it: ours, as is his face.
Timmarasu, his minister: old, white cotton, the same cap low and plain, a purse in his hand; all ours. Sultan Mahmud Shah Bahmani, about 39 in 1509, king in name only: gold-yellow and turquoise, a big white turban
with a crown and plumes, a golden horse: ours. Yusuf Adil Khan of Bijapur, about 59: grey beard, night blue, plates, a turban round a red cap, a black horse: ours. Ismail Adil Shah, about 22 at Raichur: he fled from the field on an
elephant (Sewell after Nuniz, in Wikipedia, Battle of Raichur); a coat of turquoise and gold: ours. Cristovao de Figueiredo: steel hat, doublet, paned skirt, hose and boots of about 1520; no picture of him is known.
Tirumala Rautaraya, uncle of the king of Odisha, who held Udayagiri (Wikipedia, Prataparudra Deva), and Prince Virabhadra: only the names; looks ours. The stonecutters: Nuniz tells of the boulders that were broken; looks ours.
No drawing of anybody else was copied. The same dress as in the drawings of the story (story_krishnadevaraya.py)."""
from core import *
import people as pe
from people import edged, weave, on, beads, dyed, ringpts, C, CRM, GLD, MAD, TEAM

WHITE, SAFFRON, ROSE = '#f8f2e2', '#e8861c', '#d8a02c'
roses = lambda n, c=WHITE, k=ROSE: weave('dot', n, .042, c, k)
EMPEROR = dict(skin='#b5794a', torso='quilt', coat=(WHITE, '#d9b766', ROSE), edge=SAFFRON, sleeve=edged(WHITE, (.012, GLD)), long=edged(roses(7), (.016, GLD)), dhoti=edged(roses(13), (.014, GLD), (.018, SAFFRON), (.008, GLD)), nopleat=True, hem=.285,
               beard=None, tache='up', hat=None, trim=GLD, shins='boot', boot=('#7a2a18', GLD, WHITE), torque=True, beads=True, baldric=True, dagger=True)


def bare(hd):
    """Takes off the common wrap that everybody without a hat of his own wears."""
    cloth = (mat(TEAM, .8), mat('#9c009c', .9), mat(GLD, .7), mat(CRM, .7))
    for o in list(hd.children):
        if o.type == 'MESH' and o.data.materials and len(o.data.vertices):
            m = sum((o.matrix_basis @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
            if (o.data.materials[0] in cloth and m.z > .02) or (o.data.color_attributes and m.x < -.066): bpy.data.objects.remove(o)


def kullayi(hd, high=1., cloth=SAFFRON, rich=True):
    """The tall cap of the court of Vijayanagara: a cone of stiff cloth with a round top. rich: brocade with rows of gold roses, a jewelled band and pearls."""
    cl, gold, jet, pearl = mat(cloth, .75), mat('#f0b030', .3, .6), mat('#15100e' if rich else '#8d867c', .8), mat('#fdf8ea', .3); H = lambda z: .040 + (z - .040) * high
    P = [(.030, .080, .070, -.006), (.060, .079, .069, -.007), (.110, .073, .064, -.011), (.160, .065, .057, -.017), (.200, .056, .050, -.022), (.232, .044, .039, -.027), (.252, .026, .023, -.031), (.259, .004, .004, -.032)]
    loft([(H(z) if z > .04 else z, a, b, x) for z, a, b, x in P], cl, hd, sub=4, seg=28); at = lambda z, g, e=0.: [float(np.interp(z, [p[0] for p in P], [p[k] for p in P])) + (e if k < 3 else 0) for k in (1, 2, 3)]
    def spot(z, a, e=.002): rx, ry, x = at(z, a); return (x + (rx + e) * math.cos(a), (ry + e) * math.sin(a), H(z))
    ball(.040, jet, hd, (-.066, 0, -.004), (.8, 1.25, 1), seg=14)      # the hair, tied low at the nape
    if rich:
        for z, r_ in ((.040, .0105), (.074, .0075)): tube([spot(z, 2 * math.pi * k / 30, .003) for k in range(30)], r_, gold, hd, closed=True, seg=7)
        beads([spot(.057, 2 * math.pi * k / 36, .004) for k in range(37)], .0066, ('#fdf8ea',), hd, .015)
        for k, z in enumerate((.108, .143, .178, .210)):      # roses of gold thread, set apart
            n = (9, 8, 7, 6)[k]
            for j in range(n): o = ball(.0098, gold, hd, spot(z, 2 * math.pi * (j + .5 * (k % 2)) / n, -.002), seg=8)
        ball(.0125, gold, hd, (-.032, 0, H(.259) + .006), seg=10); ball(.0185, gold, hd, spot(.060, 0, .004), (.55, 1, 1.35), seg=12); ball(.0110, mat('#b0202a', .25), hd, spot(.060, 0, .013), (.6, 1, 1.3), seg=10)
    else: [tube([spot(.052 + .05 * k, 2 * math.pi * j / 26, .001) for j in range(26)], .0048, mat('#cfc3a6', .9), hd, closed=True, seg=5) for k in range(1)]
    for y in (1, -1): ball(.0135 if rich else .0090, gold, hd, (.004, y * .070, -.036), (.75, .6, 1.2), seg=9)


def deccan_turban(hd, cloth, thread, cap='#7e1c22', bold=.0034, plume=None):
    """The court of Bijapur: a large turban wound high round a slim ribbed cap, of which only the end stands out above the cloth, a jewel over the brow. bold: how thick the thread in the cloth is; plume: colour of an aigrette."""
    cl, dk, st, cp, gold = mat(cloth, .85), mat('#a88f62', .9), mat(thread, .6, .2), mat(cap, .85), mat('#f0b030', .3, .6); n = 34
    ball(.090, dk, hd, (-.014, 0, .108), (.98, .92, .88), seg=20); loft([(.150, .0215, .0205, -.020), (.215, .0185, .0175, -.025), (.262, .0130, .0125, -.029), (.276, .0030, .0030, -.030)], cp, hd, sub=4, seg=16)
    for k in range(6): a = math.pi * k / 3; tube([(-.020 + .0215 * math.cos(a), .0205 * math.sin(a), .150), (-.025 + .0190 * math.cos(a), .0180 * math.sin(a), .215), (-.0295, 0, .274)], .0042, cp, hd, seg=5)
    for z, r, w, t in ((.046, .086, .0205, .012), (.070, .097, .0215, -.018), (.096, .099, .0215, .018), (.122, .090, .0205, -.017), (.146, .072, .0190, .014), (.165, .047, .0170, -.008)):      # broad at the brow, broader above it, drawn in towards the cap
        p = lambda e=0, d=0: [(-.012 - .06 * (z - .05) + (r + e) * math.cos(a), (r + e) * .91 * math.sin(a), z + d + t * math.sin(a) + .004 * math.cos(a)) for a in (2 * math.pi * k / n for k in range(n))]; tube(p(), w, cl, hd, closed=True, seg=9); tube(p(w * .93, .006), bold, st, hd, closed=True, seg=5)
    ball(.0190, gold, hd, (.103, 0, .088), (.55, 1, 1.35), seg=12); ball(.0110, mat('#1f8f5a', .2), hd, (.113, 0, .088), (.6, 1, 1.25), seg=8)
    dyed([(.060, .010, .018, -.100, -.020), (-.02, .009, .022, -.116, -.022), (-.11, .008, .026, -.122, -.024)], edged(cloth, (.012, thread), (.010, cloth)), hd, n=3, amp=.12, dark=.45, seg=26)
    if plume: tube([(.108, .004, .108), (.112, .006, .160), (.100, .008, .212), (.066, .010, .246), (.024, .012, .252)], [.005, .012, .017, .015, .004], mat(plume, .7), hd, seg=9)


def sultan_turban(hd):
    """Sultan Mahmud: a very big white turban, a gold crown with leaves round its foot, a fan of three white plumes with turquoise ends."""
    cl, gold, tq, pearl = mat('#fbf6ea', .85), mat('#f0b030', .3, .6), mat('#1fa39a', .25), mat('#fdf8ea', .5); n = 34; ball(.090, cl, hd, (-.014, 0, .098), (1.02, .95, .74), seg=20)
    for z, r_, t in ((.056, .0225, .012), (.082, .0250, -.016), (.108, .0240, .015), (.131, .0200, -.010)): tube([(-.012 + (.100 - max(0, z - .08) * .55) * math.cos(a), (.090 - max(0, z - .08) * .55) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], r_, cl, hd, closed=True, seg=9)
    tube([(-.006 + .100 * math.cos(a), .090 * math.sin(a), .036 + .008 * math.cos(a)) for a in (2 * math.pi * k / n for k in range(n))], .0110, gold, hd, closed=True, seg=7)
    for k in range(-4, 5): a = R(k * 24); h = .074 - .007 * abs(k); x, y = -.006 + .112 * math.cos(a), .102 * math.sin(a); loft([(0, .006, .016), (h * .5, .006, .018), (h, .002, .002)], gold, hd, loc=(x, y, .040), rot=(0, 0, k * 24), sub=3, seg=10); ball(.0085, tq, hd, (x + .008 * math.cos(a), y + .008 * math.sin(a), .066), seg=7)
    for k in (-1, 0, 1): q = spline([(.074, .012 * k, .140), (.070, .030 * k, .205), (.044, .052 * k, .262), (-.006, .068 * k, .276)], 4); tube([tuple(p) for p in q], [.006 + .013 * math.sin(math.pi * (j / 12) ** .7) for j in range(13)], pearl, hd, seg=8); ball(.0150, tq, hd, tuple(q[-1]), (1.1, 1, .8), seg=8)
    ball(.021, gold, hd, (.092, 0, .140), (.6, 1, 1.2), seg=12); ball(.012, tq, hd, (.103, 0, .140), (.6, 1, 1.2), seg=10)
    for y in (1, -1): ball(.0125, pearl, hd, (.004, y * .070, -.036), seg=8)


def sash(pel, col, stripe=GLD, wide=1.):
    """A broad sash wound twice, its two ends hanging at the left."""
    s = lambda u, d: C(stripe) if d < .010 or (d / .036) % 1 > .84 else C(col)
    dyed([(.070, .092, .114), (.045, .100, .122), (.045 - .060 * wide, .106, .130)], s, pel, n=5, amp=.014, dark=.25, seg=72)
    for k, (y, x) in enumerate(((.050, .102), (.082, .090))): dyed([(.030, .010, .020, x, y), (-.06, .011, .026, x + .016, y + .006), (-.17 - .03 * k, .009, .032, x + .024, y + .012)], edged(col, (.014, stripe), (.010, col), (.006, stripe)), pel, n=3, amp=.14, dark=.45, seg=26)


def emperor(J, sp, pel, hd, big_moustache):
    """Emperor Krishnadevaraya, on horse or on foot one and the same man."""
    bare(hd); kullayi(hd); big_moustache(hd); sash(pel, SAFFRON)
    for dp, r_ in ((.040, .0085), (.070, .0085), (.100, .0080)): beads([on(a, .268 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .024) for a in range(-126, 127, 9)], r_, ('#fdf8ea',), sp, .010)
    p = on(0, .162, .034); ball(.0165, mat('#f0b030', .3, .6), sp, p, (.6, 1, 1.2), seg=10); ball(.0100, mat('#b0202a', .25), sp, on(0, .162, .043), (.6, 1, 1.2), seg=8)


def rose_skirt(u, d):
    """White cloth with roses of gold, set apart; a gold line now and then would look like bars."""
    k = int(d / .036); x, y = (u * 17 + .5 * (k % 2)) % 1 - .5, (d / .036) % 1 - .5; return C(ROSE) if x * x + y * y < .050 else C(WHITE)


def steel_hat(hd):
    """The plain steel hat of a soldier of about 1520: a round crown with a comb and a narrow, down-turned brim; brown hair to the jaw, a full short beard."""
    st, dk, hair = mat('#8e999f', .34, .5), mat('#4d565c', .45, .4), mat('#4a2f1c', .8); loft([(.046, .087, .077, -.006), (.075, .085, .075, -.008), (.110, .070, .061, -.010), (.138, .042, .036, -.012), (.148, .004, .004, -.012)], st, hd, sub=4, seg=28)
    n = 34; v = [(-.004 + (a + e * (1.25 if abs(math.cos(g)) > .5 else 1)) * math.cos(g), (b + e) * math.sin(g), z + .012 * math.cos(g) ** 2) for a, b, e, z in ((.084, .074, .0, .054), (.088, .078, .014, .034), (.088, .078, .015, .028), (.082, .072, .0, .044)) for g in (2 * math.pi * k / n for k in range(n))]
    mesh(v, [(r_ * n + k, r_ * n + (k + 1) % n, r_ * n + n + (k + 1) % n, r_ * n + n + k) for r_ in range(3) for k in range(n)], st, hd); tube([(-.004 + .1045 * math.cos(g), .0945 * math.sin(g), .031 + .012 * math.cos(g) ** 2) for g in (2 * math.pi * k / n for k in range(n))], .0048, dk, hd, closed=True, seg=5)
    tube([(.076 * math.cos(g) - .010, 0, .062 + .106 * math.sin(g)) for g in (math.pi * k / 14 for k in range(1, 14))], .0110, st, hd, seg=7)
    for k in range(9): g = R(180 + (k - 4) * 26); tube([(-.004 + .070 * math.cos(g), .066 * math.sin(g), .036), (-.006 + .080 * math.cos(g), .075 * math.sin(g), -.010), (-.006 + .078 * math.cos(g), .072 * math.sin(g), -.052)], [.018, .019, .010], hair, hd, seg=7)


def captain(J, sp, pel, hd):
    """Cristovao de Figueiredo: shirt collar, paned sleeves, a skirt in panes as men wore it over the hose, a straight sword at his side."""
    bare(hd); steel_hat(hd); tube(ringpts(.056, .072, .284, .010, n=26, cx=-.002), .0125, mat('#fbf6ea', .9), sp, closed=True, seg=7); buff, gold = mat('#d8a24a', .7), mat('#f0b030', .3, .6)
    for z in (.060, .095, .130, .165, .200, .232): ball(.0082, gold, sp, on(0, z, .022), seg=7)
    for sd in 'LR':      # puffed at the shoulder, slashed: buff bands over dark red
        a = J['arm' + sd]; dyed([(.038, .030, .030), (.010, .060, .058), (-.040, .066, .063), (-.088, .044, .042)], lambda u, d: C('#e3b45c') if (u * 8) % 1 < .38 else C('#6a1f22'), a, n=8, amp=.05, dark=.4, seg=48); dyed([(-.140, .0290, .0280), (-.168, .0310, .0300)], '#fbf6ea', J['el' + sd], n=5, amp=.08, dark=.3, seg=24)
    g = joint(pel, (-.010, .128, .012)); g.rotation_euler = (0, R(-38), R(6)); rod((-.46, 0, 0), (.0, 0, 0), .0125, mat('#2a1c16', .5), g, .0165, seg=8); rod((.0, 0, 0), (.090, 0, 0), .0115, mat('#d2dfe2', .4, .3), g, seg=8); ball(.019, mat('#d2dfe2', .4, .3), g, (.098, 0, 0), seg=10); rod((.006, 0, -.070), (.006, 0, .070), .0080, mat('#d2dfe2', .4, .3), g, seg=7)


def minister(J, sp, pel, hd):
    """Timmarasu: the low white cap, a white shawl with a green edge over the left shoulder, a purse in the left hand; no weapon."""
    bare(hd); kullayi(hd, .62, '#f8f2e2', False); pat = lambda x, d: C(GLD) if x < .05 or x > .95 else C('#4a9468') if x < .15 or x > .85 else C(WHITE)
    pe.ribbon([on(a, z, g) for a, z, g in ((-64, .020, .026), (-34, .070, .024), (6, .130, .022), (40, .195, .018), (70, .246, .018), (98, .268, .018), (124, .244, .017), (146, .180, .014), (160, .100, .016), (166, .010, .028), (168, -.090, .030))], .104, pat, sp, .014, 3, nx=19)
    g = joint(J['elL'], (.034, -.004, -.186)); red, gold = mat('#8e1f16', .7), mat('#f0b030', .3, .6); loft([(.014, .013, .013), (.0, .008, .008), (-.016, .022, .021), (-.044, .036, .033), (-.070, .030, .028), (-.084, .006, .006)], red, g, sub=4, seg=16); tube(ringpts(.0110, .0110, -.002, n=12), .0052, gold, g, closed=True, seg=6)


def sledge(par):
    """The stonecutter's hammer: a long ash shaft, a heavy square head of iron. Built like the pick of people.py: +X along the shaft."""
    g = joint(par, (0, 0, -.018)); iron = mat('#7d868c', .45, .4); rod((-.16, 0, 0), (.40, 0, 0), .0140, mat('#a9743a', .7), g, seg=8); box(.066, .062, .150, (.40, 0, 0), iron, g)
    for z in (-.079, .079): box(.054, .050, .012, (.40, 0, z), mat('#b9c2c6', .35, .5), g)
    return g


def stonecutter(J, sp, pel, hd):
    """Bare breast, a plain hip cloth, a strip of grey cloth round the head, two iron chisels and a wedge in the belt, stone dust on the arms."""
    bare(hd); cl = mat('#b9b0a0', .9); n = 24
    for z, t in ((.044, .010), (.058, -.009)): tube([(-.006 + .083 * math.cos(a), .072 * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], .0125, cl, hd, closed=True, seg=7)
    loft([(.050, .084, .074, -.006), (.088, .076, .067, -.008), (.114, .050, .044, -.010), (.127, .004, .004, -.010)], mat('#a89f8e', .95), hd, sub=3, seg=22); ball(.020, cl, hd, (-.092, .012, .052), (.9, 1.2, .9), seg=10); iron = mat('#8d979d', .4, .45); tube([(.110 * math.cos(a), .128 * math.sin(a), .038) for a in (2 * math.pi * k / 30 for k in range(30))], .0105, mat('#5a3820', .8), pel, closed=True, seg=6)
    for y, a in ((-.092, 12), (-.066, -4)): g = joint(pel, (.092, y, .030)); g.rotation_euler = (R(-6), R(a), 0); rod((0, 0, -.095), (0, 0, .050), .0085, iron, g, .0105, seg=8)
