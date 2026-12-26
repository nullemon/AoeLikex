"""What the people of Maharaja Marthanda Varma's campaign wear (Travancore, 1739 to 1741); heroes.py and footheroes.py ask this file for it.

Known. The cloth of a Nair man (mundu) is wrapped round the waist and hangs low, not tucked up between the legs (Wikipedia, "Nair"). The Nairs, after a Dutch chaplain who lived on that coast from about 1717 to 1723 (as story_marthanda.py has it; his book was not opened again): bare to the waist, a white cloth round the hips,
the hair of the crown drawn forward and tied in a knot over the brow; sword and round shield, and bows. The Dutch Company's men in the dress of about 1740: a three-cornered hat, a coat to the knee
with a row of buttons, breeches; grenadiers wore a tall cap without a brim, so that the arm could throw. Captain Hackert led the Company's soldiers and kept a diary. Ramayyan, born in 1713 (Wikipedia, "Ramayyan Dalawa"), so a young man of about 26 at Varkala, was the Maharaja's
minister (Dalawa) and general. Kerala had few horses: the Maharaja hired horsemen from the Tamil country (Maravar); Chanda Sahib's riders came from the Carnatic.
Ours: every face; the Maharaja's long white cloth with a broad gold border, the cloth over his shoulder, the gold on neck and arms, the red shield (no crown: we invent none); Ramayyan's white head
cloth, his shawl with a green edge and the bundle of palm leaves at his waist; that the men of Kollam wear ochre cloth (so that they are told from the Maharaja's Nairs); the dark blue of the Dutch
coats, the red cuffs, the orange sash of the captain; the Maravar's red cloth and yellow turban, the green quilted coat of the Carnatic rider, and all horses.
No likeness of any of them from their own time was before us."""
from core import *
import people as pe
from people import edged, weave, on, beads, dyed, ringpts, C, CRM, GLD, MAD, TEAM
import vijaya as vi

WHITE, NAVY, CUFF, OCHRE, PALM = '#f6f0e0', '#1f2c4f', '#a3241c', '#d9a02c', '#2f6b4a'
nair_ = lambda skin, cloth, edge, **k: {**dict(skin=skin, torso='bare', dhoti=edged(cloth, (.012, edge)), pleat=(cloth, edge), hem=.262, beard=None, tache='up', hat=None, trim=GLD, shins=None, barefoot=True), **k}
dutch = lambda skin, cuff, lace, **k: {**dict(skin=skin, torso='tunic', coat=NAVY, skirt=NAVY, sleeve=edged(NAVY, (.022, cuff)), long=NAVY, dhoti='#f1ead8', nopleat=True, hem=.150, beard=None, tache='none', hat=None, trim=lace, shins='boot', boot=('#1c1a1a', lace, '#f1ead8')), **k}
FOOT_GEAR = dict(
    marthanda=nair_('#9a6238', WHITE, GLD, dhoti=edged(WHITE, (.020, GLD), (.008, '#a3201f')), pleat=(WHITE, GLD), hem=.285, torque=True, beads=True),
    ramayyan=nair_('#a26a40', WHITE, PALM, hem=.285, tache='thin'),
    nair=nair_('#8a5230', WHITE, '#cdbf9e'), nairarcher=nair_('#8f5630', WHITE, '#cdbf9e', quiver=True, tache='thin'), kollamnair=nair_('#8a5230', OCHRE, '#7a2a14'),
    hackert=dutch('#e0b08a', '#d8a02c', '#d8a02c'), dutchmusket=dutch('#d9a77c', CUFF, '#b9b0a0', pouch=True), dutchgrenadier=dutch('#c99468', CUFF, '#b9b0a0'))
FOOT_KIN = dict(marthanda='swordsman', ramayyan='swordsman', nair='swordsman', nairarcher='archer', kollamnair='swordsman', hackert='swordsman', dutchmusket='matchlockman', dutchgrenadier='swordsman')
FOOT_SIZES = dict(marthanda=.77, ramayyan=.75, nair=.73, nairarcher=.73, kollamnair=.73, hackert=.76, dutchmusket=.74, dutchgrenadier=.75)
COMMON = ('nair', 'nairarcher', 'kollamnair', 'dutchmusket', 'dutchgrenadier'); NO_SHIELD = ('hackert', 'dutchgrenadier')


# ------------------------------------------------------------------ heads
def front_knot(hd, grey=False):
    """The hair of a Nair: short at the sides, the long hair of the crown drawn forward and tied in a knot over the brow, a little to the left."""
    jet = mat('#8d867c' if grey else '#15100e', .7); ball(.080, jet, hd, (-.014, 0, .040), (1.0, .93, .84), seg=20); ball(.034, jet, hd, (.058, .022, .104), (1.1, 1, .95), seg=14); tube(ringpts(.022, .022, 0, n=12), .0060, mat(TEAM, .8), hd, closed=True, seg=5).location = (.046, .020, .090)


def cocked_hat(hd, lace=None, hair='#5a3a22'):
    """The three-cornered hat of about 1740: a low round crown, the brim turned up on three sides, one corner to the front; the hair tied in the nape."""
    felt = mat('#17151a', .8); loft([(.040, .082, .072, -.006), (.070, .080, .070, -.007), (.098, .066, .058, -.008), (.110, .010, .010, -.008)], felt, hd, sub=4, seg=24)
    cor = [(.150, 0), (-.095, .125), (-.095, -.125)]; n = 10; pts = []
    for k in range(3):
        a, b = cor[k], cor[(k + 1) % 3]
        for j in range(n): t = j / n; s = math.sin(math.pi * t); pts.append((a[0] + (b[0] - a[0]) * t - .006, a[1] + (b[1] - a[1]) * t, .050 + .034 * s))
    mid = [(x * .62 - .004, y * .62, .040) for x, y, z in pts]; v = pts + mid; m = len(pts); mesh(v, [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)], felt, hd); tube(pts, .0070, mat(lace, .4, .4) if lace else felt, hd, closed=True, seg=5)
    h = mat(hair, .8); ball(.072, h, hd, (-.022, 0, .010), (1.0, 1.0, .8), seg=16); tube([(-.086, 0, -.010), (-.110, 0, -.050), (-.112, 0, -.110)], [.020, .016, .008], h, hd, seg=7); ball(.014, mat('#17151a', .8), hd, (-.100, 0, -.030), seg=8)
    if lace: ball(.016, mat(TEAM, .7), hd, (-.030, .092, .082), (1, .5, 1), seg=8)      # a cockade


def grenadier_cap(hd):
    """A grenadier's cap: tall, of cloth, without a brim; a stiff front in the owner's colour edged with brass, the bag falling back with a tassel."""
    red, brass = mat(CUFF, .85), mat('#d8a23a', .3, .6); loft([(.036, .084, .074, -.006), (.080, .078, .068, -.010), (.140, .060, .050, -.022), (.200, .034, .028, -.040), (.236, .006, .006, -.052)], red, hd, sub=4, seg=24)
    n = 12; v = [(.070 + .012 * math.cos(R(a)) - .10 * (z - .04), .070 * math.sin(R(a)) * (1 - 2.6 * max(0, z - .06) ** 1.2), z) for z in (.036, .090, .150, .200, .226) for a in np.linspace(-62, 62, n + 1)]; w = n + 1
    mesh(v, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(4) for i in range(n)], mat(TEAM, .8), hd); tube([v[i] for i in range(w)] + [v[j * w + n] for j in range(1, 5)] + [v[4 * w + i] for i in range(n - 1, -1, -1)] + [v[j * w] for j in range(3, 0, -1)], .0060, brass, hd, closed=True, seg=5)
    ball(.016, brass, hd, (-.056, 0, .240), seg=8); h = mat('#3a2a1c', .8); ball(.072, h, hd, (-.022, 0, .010), (1.0, 1.0, .8), seg=16); tube([(-.086, 0, -.010), (-.110, 0, -.050), (-.112, 0, -.100)], [.020, .016, .008], h, hd, seg=7)


# ------------------------------------------------------------------ things held and worn
def paricha(g, r=.130, field='#a3201f'):
    """The small round shield of the Malabar coast: lacquered hide, a brass rim and four brass bosses round a ring in the owner's colour; it faces +y."""
    n = 36; v, c, f = [(0, .046, 0)], [C(field)], []
    for q in range(1, 9):
        for k in range(n): a, u = 2 * math.pi * k / n, q / 8; v.append((r * u * math.cos(a), .046 * (1 - u * u), r * u * math.sin(a))); c.append(C('#d8a23a') if u > .90 else C(TEAM) if .30 < u < .46 else C(field))
    for k in range(n):
        f.append((0, 1 + k, 1 + (k + 1) % n))
        for q in range(7): a, b = 1 + q * n + k, 1 + q * n + (k + 1) % n; f.append((a, a + n, b + n, b))
    mesh(v, f, mat('#ffffff', .4, vcol=True), g, cols=c)
    for k in range(4): a = R(45 + 90 * k); ball(.014, mat('#f0b030', .3, .6), g, (r * .70 * math.cos(a), .028, r * .70 * math.sin(a)), seg=8)


def nair_sword(rich=False):
    """The sword of the coast: straight, rather short, broadening a little towards the point, a small round guard and a knob."""
    def make(ha):
        g = joint(ha, (0, 0, -.018)); m = mat('#f0b030', .3, .6) if rich else mat('#b98a3a', .4, .5); st = mat('#dfe9ea', .35, .25); rod((-.050, 0, 0), (.040, 0, 0), .0125, mat('#3a2018', .7), g, seg=8); ball(.020, m, g, (-.058, 0, 0), seg=10); rod((.036, 0, 0), (.048, 0, 0), .034, m, g, seg=14); v = []
        for x, w, t in ((.048, .016, .0070), (.28, .019, .0065), (.44, .025, .0055), (.50, .022, .0045), (.545, .004, .002)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
        mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(len(v) // 4 - 1) for i in range(4)], st, g, smooth=False); return g
    return make


def grenade(ha):
    """An iron grenade as big as a fist, its fuse alight."""
    import gunpowder as gu
    g = joint(ha, (.020, 0, -.030)); ball(.050, mat('#3a3f44', .5, .3), g, seg=12); rod((0, 0, .044), (0, 0, .066), .0090, mat('#c9ab70', .9), g, seg=6); ball(.016, gu.glow('#ff8a2a', 2.6), g, (0, 0, .074), seg=8); return g


def upper_cloth(sp, cloth=WHITE, edge=GLD, both=False):
    """A cloth laid over the left shoulder, or round both, with a border."""
    pat = lambda x, d: C(edge) if x < .10 or x > .90 else C(cloth)
    if both: path = ((22, -.090, .040), (26, .010, .032), (32, .100, .026), (46, .185, .022), (74, .246, .022), (110, .272, .024), (180, .266, .026), (250, .272, .024), (286, .246, .022), (312, .190, .022), (328, .120, .026), (334, .050, .032))
    else: path = ((40, -.070, .034), (40, .030, .030), (44, .120, .026), (54, .200, .022), (76, .252, .020), (100, .272, .020), (126, .250, .022), (144, .190, .026), (152, .100, .030), (156, .010, .034), (158, -.080, .040))
    pe.ribbon([on(a, z, g) for a, z, g in path], .112 if both else .096, pat, sp, .013, 3, nx=17)


def coat_front(sp, lace, belt=True):
    """The front of a coat of 1740: a white neckcloth, a row of buttons, one broad belt from the left shoulder to the right hip."""
    tube(ringpts(.054, .068, .280, .010, n=24, cx=-.002), .0120, mat('#fbf6ea', .9), sp, closed=True, seg=7); b = mat(lace, .35, .5)
    for z in (.050, .090, .130, .170, .210, .245): ball(.0085, b, sp, on(8, z, .022), seg=7)
    if belt: tube([on(a, z, .024) for a, z in ((70, .262), (40, .215), (10, .150), (-25, .085), (-62, .040), (-110, .035), (-160, .070), (160, .150), (120, .225), (92, .268))], .0120, mat('#efe6cf', .9), sp, closed=True, seg=6)


def foot_sets(pe_, mv): pass


def foot_arms(ma, gu):
    def musket(ha):      # the Company's musket with its bayonet fixed
        g = gu.matchlock(gu._root(ha) if ha else None, bool(ha)); st = mat('#dfe9ea', .35, .25); rod((gu.MUZZLE - .02, .014, .026), (gu.MUZZLE + .19, .014, .030), .0060, st, g, .0020, seg=5); return g
    return dict(marthanda={'sword': nair_sword(True)}, ramayyan={'sword': nair_sword()}, nair={'sword': nair_sword()}, kollamnair={'sword': nair_sword()}, hackert={'sword': ma.firangi()}, dutchmusket={**gu.ARMS['matchlockman'], 'gun': musket, 'rest': lambda ha: joint(gu._root(ha))}, dutchgrenadier={'sword': grenade})


def foot(J, role, sp, pel, hd):
    """What each of the people on foot has of his own."""
    import maratha as ma, gunpowder as gu
    vi.bare(hd); gold = mat('#f0b030', .3, .6); sh = J.get('shield'); band = lambda c=TEAM, z=.034: tube([on(a, z, .020) for a in range(0, 360, 15)], .0105, mat(c, .8), sp, closed=True, seg=6)
    if role == 'marthanda':
        front_knot(hd); upper_cloth(sp); vi.sash(pel, TEAM)
        for dp, r_ in ((.050, .0090), (.095, .0085)): beads([on(a, .268 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .024) for a in range(-126, 127, 9)], r_, (GLD,), sp, .010)
        for q in 'LR':
            [tube(ringpts(r_, r_ - .001, z, n=16), .0080, gold, J['arm' + q], closed=True, seg=6) for z, r_ in ((-.050, .0400), (-.068, .0392))]; tube(ringpts(.0262, .0252, -.150, n=14), .0065, gold, J['el' + q], closed=True, seg=5)
        for y in (1, -1): ball(.0150, gold, hd, (.004, y * .071, -.034), (.7, .7, 1.1), seg=9)
        if sh: paricha(sh, .138)
    if role == 'ramayyan':
        ball(.076, mat('#15100e', .7), hd, (-.016, 0, .030), (1.0, .93, .84), seg=18); n = 26; cl = mat(WHITE, .9)
        for z, t, r in ((.046, .010, .0160), (.068, -.012, .0165), (.090, .008, .0135)): tube([(-.008 + (.087 - (z - .044) * .35) * math.cos(a), (.076 - (z - .044) * .35) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], r, cl, hd, closed=True, seg=8)
        ball(.070, cl, hd, (-.012, 0, .078), (1.0, .92, .55), seg=16); upper_cloth(sp, WHITE, PALM, True); band()
        g = joint(pel, (.086, .066, .052)); g.rotation_euler = (R(-14), R(12), R(20)); box(.028, .150, .036, (0, 0, .020), mat('#e3cf9a', .9), g)      # palm leaves between two boards: the accounts
        for z in (.040, .000): box(.032, .158, .008, (0, 0, z), mat('#7a4522', .6), g)
        if sh: paricha(sh, .124, '#2a2422')
    if role in ('nair', 'kollamnair', 'nairarcher'): front_knot(hd); band()
    if role == 'nair' and sh: paricha(sh, .130, '#6a3a1c')
    if role == 'kollamnair' and sh: paricha(sh, .130, '#2a2422')
    if role in ('hackert', 'dutchmusket', 'dutchgrenadier'):
        cut = dict(look=lambda u, q: C(NAVY) if abs(u - .5) > .03 else C('#101828'), cut=.60, hem=NAVY, band=NAVY); prev = J.get('after')
        def after(J, p, *a):
            if prev: prev(J, p, *a)
            ma.skirt(J, p, *a, **cut)
        J['after'] = after
    if role == 'hackert':
        cocked_hat(hd, '#d8a02c', '#e9e2d0'); coat_front(sp, '#d8a02c', False); vi.sash(pel, '#e07a1c', GLD); tube([on(a, .040, .020) for a in range(0, 360, 15)], .0090, mat(TEAM, .8), sp, closed=True, seg=6)
    if role == 'dutchmusket': gu.dress(J, 'matchlockman', sp, pel, hd); prev = J.get('after'); cocked_hat(hd); coat_front(sp, '#b9b0a0'); band(TEAM, .030)
    if role == 'dutchmusket':
        def after2(J, p, *a):
            if prev: prev(J, p, *a)
            ma.skirt(J, p, *a, **cut)
        J['after'] = after2
    if role == 'dutchgrenadier':
        grenadier_cap(hd); coat_front(sp, '#b9b0a0'); band(TEAM, .030); g = joint(pel, (.030, -.128, .000)); box(.080, .050, .090, (0, 0, 0), mat('#2a2422', .6), g); ball(.020, mat('#d8a23a', .3, .6), g, (0, -.026, .010), (1, .4, 1), seg=8)      # the pouch with the grenades
        s = joint(sp, (-.112, .030, .120)); s.rotation_euler = (0, R(-74), R(14)); s.scale = (.92,) * 3; gu.matchlock(s, False)      # his musket slung behind
        def after3(J, p, d, anim, i, item):
            ma.skirt(J, p, d, anim, i, item, **cut)
            for o in J['items']['sword'].children_recursive: o.hide_render = anim == 'attack' and i >= 5      # thrown
        J['after'] = after3


# ------------------------------------------------------------------ the riders
RIDERS = dict(maravar=('horseman', .75, '#6a3a20', 'riding_cloth', 'spear'), carnatichorse=('savar', .76, '#a5712f', 'riding_cloth', 'sabre'))
RIDERS_FALL = ('maravar', 'carnatichorse'); BARDED = ()


def riders(court, mailed, plated, quilted):
    return dict(maravar=dict(skin='#7e4a2a', torso='bare', dhoti=edged('#b3341c', (.014, GLD)), pleat=('#b3341c', GLD), hem=.240, beard=None, tache='up', hat=None, trim=GLD, shins='anklet', torque=True),
                carnatichorse=quilted('#3f6b4a', '#8fb79a', '#f3e6c8', skin='#a5683e', beard='short', tache='up', hat='pagri', plain=True, cloth='#f6efdf', baldric=True, dagger=True))


def ride(J, role, sp, pel, hd, H):
    if role == 'maravar': vi.bare(hd); H['wound_turban'](hd, '#e6b02a', '#7a2a14'); H['big_moustache'](hd); vi.sash(pel, TEAM); s = joint(sp, (-.118, .006, .140)); s.rotation_euler = (0, R(-6), 0); H['dark_shield'](s, .140)
    if role == 'carnatichorse': vi.sash(pel, TEAM)
