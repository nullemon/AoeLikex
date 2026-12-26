"""What the people of Tipu Sultan's campaign wear (Mysore, 1780 to 1792); heroes.py and footheroes.py ask this file for it.

Known, from the design notes docs/writing/tipu/figures.md (text of Wikipedia; no picture was opened, there or here). Tipu Sultan, as two men who saw him in 1799 wrote:
a short neck, square shoulders, rather stout, small hands and feet, a small moustache and no beard; in the field a padded coat; a green turban in his later years; he rode a horse.
The tiger stripe (babri) was his sign, on arms and on the dress of his soldiers. The rocket: an iron tube about a hand and a half long tied to a bamboo of about 1.2 m, carried with a
pennon on the shaft; Robert Home drew a Mysore soldier lighting one. The foot: a short jacket of purple or dark blue cotton with lighter stripes, short drawers, bare legs, sandals, a turban.
Ours: every face and every colour as it stands here. The rocket man's forked stick and how he kneels; that he turns his face away. Tipu Sultan young in a dark red turban and a white coat,
later in a green turban and a dull green padded coat; the babri only as a narrow gold-and-brown border, never a whole striped coat. No writing and no sign of any faith on any cloth or blade.
"""
from core import *
import people as pe
from people import edged, weave, on, beads, ringpts, C, GLD, TEAM
import vijaya as vi

WHITE, PURPLE, BABRI, RED, GREEN = '#f4eede', '#5b3a63', '#c99a3c', '#a3241c', '#2f6b3a'
babri = lambda base, line='#9a78a6': weave('zig', 9, .050, base, line)      # the tiger stripe, as a cloth
kushun = lambda skin, coat, **k: {**dict(skin=skin, torso='tunic', coat=edged(babri(coat), (.010, BABRI)), skirt=edged(babri(coat), (.010, BABRI)), sleeve=edged(coat, (.014, BABRI)), dhoti=WHITE, nopleat=True, hem=.150, beard=None, tache='up', hat=None, trim=BABRI, shins=None), **k}
CO_RED, FR_WHITE, FR_BLUE = '#b3241c', '#e9e6dc', '#27325a'


def euro(coat, cuff, lace, skin='#e0b08a', **k):
    """A European of the 1780s: coat to the knee with cuffs of another colour, white breeches, black gaiters."""
    import kerala as ke
    return {**ke.dutch(skin, cuff, lace), 'coat': coat, 'skirt': coat, 'long': coat, 'sleeve': edged(coat, (.024, cuff)), **k}


FOOT_GEAR = dict(rocketman=kushun('#8a5230', PURPLE, tache='thin'), kushunfoot=kushun('#8a5230', PURPLE),
                 sepoy=dict(skin='#8a5230', torso='tunic', coat=edged(CO_RED, (.010, '#f1ead8')), skirt=edged(CO_RED, (.010, '#f1ead8')), sleeve=edged(CO_RED, (.020, '#e0c040')), dhoti=WHITE, nopleat=True, hem=.135, beard=None, tache='up', hat=None, trim='#f1ead8', shins=None),
                 redcoat=euro(CO_RED, '#e0c040', '#d9d4c4', pouch=True), lallyman=euro(FR_WHITE, FR_BLUE, '#b9b0a0', skin='#c99468', pouch=True), lally=euro(FR_WHITE, FR_BLUE, '#d8a02c'),
                 frenchgunner=euro(FR_BLUE, CO_RED, '#b9b0a0'), baillie=euro(CO_RED, '#27325a', '#d8a02c'), campbell=euro(CO_RED, '#e9e6dc', '#d8a02c'))
FOOT_KIN = dict(rocketman='villager', kushunfoot='matchlockman', sepoy='matchlockman', redcoat='matchlockman', lallyman='matchlockman', lally='swordsman', frenchgunner='villager', baillie='swordsman', campbell='swordsman')
FOOT_SIZES = dict(rocketman=.73, kushunfoot=.73, sepoy=.73, redcoat=.75, lallyman=.74, lally=.76, frenchgunner=.74, baillie=.76, campbell=.76)
_GUN = (232, 168, 112, 108)
FOOT_ROOM = dict(rocketman=(300, 200, 130, 128), kushunfoot=_GUN, sepoy=_GUN, redcoat=_GUN, lallyman=_GUN)
COMMON = ('rocketman', 'kushunfoot', 'sepoy', 'redcoat', 'lallyman', 'frenchgunner'); NO_SHIELD = ('lally', 'baillie', 'campbell')
EURO = ('redcoat', 'lallyman', 'lally', 'frenchgunner', 'baillie', 'campbell'); GUNS = ('kushunfoot', 'sepoy', 'redcoat', 'lallyman')


# ------------------------------------------------------------------ heads
def turban(hd, cloth, band=None, wide=1.0, tail=True):
    """A turban wound flat and wide, as they wore it in Mysore: three turns, a flat top, a short end at the nape."""
    cl = mat(cloth, .88); n = 28; ball(.074, mat('#15100e', .7), hd, (-.016, 0, .026), (1.0, .93, .84), seg=18)
    for z, t, r in ((.044, .010, .0175), (.066, -.012, .0185), (.086, .008, .0150)):
        tube([(-.008 + (.090 * wide - (z - .044) * .30) * math.cos(a), (.080 * wide - (z - .044) * .30) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], r, cl, hd, closed=True, seg=8)
    ball(.072 * wide, cl, hd, (-.012, 0, .078), (1.0, .92, .46), seg=16)
    if band: tube([(-.008 + (.094 * wide) * math.cos(a), (.084 * wide) * math.sin(a), .052 + .010 * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], .0052, mat(band, .7), hd, closed=True, seg=5)
    if tail: tube([(-.086, .020, .050), (-.104, .026, .010), (-.106, .028, -.040)], [.014, .016, .006], cl, hd, seg=7)


# ------------------------------------------------------------------ the rocket
def rocket(par=None, pennon=True, L=1.20):
    """A Mysore rocket: an iron tube tied with hide strips to the head of a bamboo; the tail of the bamboo at the origin, the head at +x. A small pennon in the owner's colour below the tube."""
    import gunpowder as gu
    g = joint(par); rod((0, 0, 0), (L, 0, 0), .0105, mat('#b79a52', .7), g, seg=7); iron = mat('#2e3136', .45, .5); rod((L - .23, 0, .026), (L - .01, 0, .026), .0300, iron, g, seg=10); ball(.030, iron, g, (L - .01, 0, .026), (.7, 1, 1), seg=10)
    for x in (L - .20, L - .12, L - .04): tube(ringpts(.036, .036, 0, n=10), .0052, mat('#c9ab70', .9), joint(g, (x, 0, .014)), closed=True, seg=4).rotation_euler = (0, R(90), 0)
    if pennon: mesh([(L - .27, 0, -.012), (L - .27, 0, -.130), (L - .56, 0, -.070)], [(0, 1, 2)], mat(TEAM, .9), g)
    return g


def bundle(sp):
    """Four rockets carried on the back, shafts up, each with its pennon; a strap in the owner's colour; a forked stick beside them."""
    b = joint(sp, (-.110, 0, .060)); b.rotation_euler = (0, R(-84), 0)
    for k, (y, lean) in enumerate(((-.070, -7), (-.024, -3), (.024, 3), (.070, 7))): q = joint(b, (-.10 + .03 * (k % 2), y, 0)); q.rotation_euler = (R(90), 0, R(lean)); q.scale = (.60,) * 3; rocket(q)
    tube([on(a, z, .022) for a, z in ((70, .262), (40, .215), (10, .150), (-25, .085), (-62, .040), (-110, .035), (-160, .070), (160, .150), (120, .225), (92, .268))], .0120, mat(TEAM, .9), sp, closed=True, seg=6)


def _fork(par):
    """A forked stick stuck in the ground: its foot at the origin."""
    g = joint(par); w = mat('#6a4a2c', .8); rod((0, 0, 0), (0, 0, .40), .0120, w, g, seg=6); rod((0, 0, .40), (0, .045, .50), .0095, w, g, seg=5); rod((0, 0, .40), (0, -.045, .50), .0095, w, g, seg=5); return g


TAIL, HEAD = Vector((-.34, -.15, .035)), Vector((.60, -.15, .745))      # where the rocket lies when it is planted, before the man who looks along +x
_AT = lambda s: tuple(TAIL + (HEAD - TAIL) * s)
_K = dict(foot=1, x=-.02, dz=.335, gL=(.24, .10, 0), gR=(-.25, -.08, 0), tL=12, tR=8, fR=62, armR=1, armL=1, vL=(.2, 1, -.2), vR=(-.4, -.9, -.5))
_S0 = pe.P(**pe.STAND, armR=1, armL=1, oR=(.16, -.23, .84), oL=(.20, .13, .86), vR=(-.4, -.9, -.5), vL=(.2, 1, -.2))
_K1 = pe.P(**_K, sp=12, head=-4, oL=_AT(.50), oR=_AT(.34))                                  # sets the shaft in the fork
_K2 = pe.P(**_K, sp=18, head=-10, hy=-10, oL=_AT(.50), oR=_AT(.30))                         # looks along it, shifts the slant
_K3 = pe.P(**_K, sp=24, head=-12, hy=-14, oL=_AT(.46), oR=(.44, -.17, .66))                 # the match to the fuse
_K4 = pe.P(**_K, sp=2, sy=18, head=8, hy=64, oL=(.10, .06, .80), oR=(.06, -.26, .62))       # it goes: he has turned his face away and thrown up his left arm
_FIRE = [(0, _S0), (.14, _K1), (.30, _K2), (.44, _K3), (.50, _K3), (.58, _K4), (.80, _K4), (1, _S0)]
LIT, GONE = 8, 9      # of 16 pictures: the fuse burns in picture 8, from picture 9 the rocket is away


def fire(i, n): return dict(pe.at(_FIRE, i / (n - 1)))


def planted(J):
    """The rocket on its forked stick, the spark at the fuse and the smoke it leaves: made when the first picture of the attack is drawn, shown only in that movement."""
    A = {}; prev = J.get('after')
    def show(o, on_):
        for q in (o, *o.children_recursive): q.hide_render = not on_
    def after(J_, p, d, anim, i, item):
        import gunpowder as gu
        if prev: prev(J_, p, d, anim, i, item)      # the villager's own loads are put away
        if not A:
            A['g'] = g = joint(); u = (HEAD - TAIL).normalized(); A['r'] = r = rocket(g, False, (HEAD - TAIL).length); r.location = TAIL; r.rotation_euler = (0, -math.asin(u.z), 0)
            A['f'] = f = _fork(g); f.location = (TAIL + (HEAD - TAIL) * .56) - Vector((0, 0, .46)); A['s'] = s = joint(g, _AT(.80)); ball(.030, gu.glow('#ffd060', 3.0), s, seg=8); ball(.052, gu.glow('#ff8a2a', 1.6), s, (-.04, 0, -.03), seg=8)
            A['m'] = m = joint(g); smoke = mat('#f2efe8', 1.0)
            for k in range(7): t = k / 6; ball(.050 + .040 * t, smoke, m, tuple(TAIL + (HEAD - TAIL) * (.80 - .55 * t) + Vector((0, .02 * math.sin(5 * k), .03 + .05 * math.sin(3 * k)))), seg=8)
        att = anim == 'attack'; A['g'].rotation_euler = (0, 0, R(-45 * d)); show(A['f'], att and 1 <= i <= 13); show(A['r'], att and 2 <= i < GONE); show(A['s'], att and i in (LIT, GONE)); show(A['m'], att and i in (GONE, GONE + 1))
        bpy.context.view_layer.update()
    return after


def foot_sets(pe_, mv):
    """The rocket man stands, walks, fires his rocket kneeling, reels and falls."""
    fall = lambda i, n: dict(pe_.at(pe_.DIE, i / (n - 1))); reel = lambda i, n: pe_.P(**{**pe_.STAND, 'sp': -8 - 6 * i, 'x': -.03 - .03 * i, 'head': -8})
    stand = lambda i, n: pe_.P(**{**pe_.STAND, 'sp': 3 + 1.2 * math.sin(2 * math.pi * i / n), 'hy': 4 + 12 * math.sin(2 * math.pi * i / n), 'aR': (2, 9, -12), 'eR': 16, 'aL': (6, 11, -14), 'eL': 24})
    pe_.SETS['rocketman'] = [('idle', 8, '', stand), ('walk', 8, '', lambda i, n: pe_.walk(8)[i]), ('attack', 16, '', fire), ('hurt', 2, '', reel), ('die', 8, '', fall), ('rot', 5, '', None)]
    pe_.TIMES['rocketman'] = {'idle': 3.2}; pe_.TWIN['rocketman'] = {}
    hold = dict(armR=1, oR=(.16, -.24, .66), vR=(-.3, -1, -.5))      # the gunner keeps his linstock upright in the right hand
    pe_.SETS['frenchgunner'] = [('idle', 8, '', lambda i, n: {**stand(i, n), **hold}), ('walk', 8, '', lambda i, n: {**pe_.walk(8)[i], **hold}), ('hurt', 2, '', lambda i, n: {**reel(i, n), **hold}), ('die', 8, '', fall), ('rot', 5, '', None)]
    pe_.TIMES['frenchgunner'] = {'idle': 3.2}; pe_.TWIN['frenchgunner'] = {}


def foot_arms(ma, gu):
    import kerala as ke
    gun = ke.foot_arms(ma, gu)['dutchmusket']      # a flintlock with its bayonet fixed, no forked rest
    return {**{k: gun for k in GUNS}, 'lally': {'sword': ma.firangi()}, 'baillie': {'sword': ma.firangi()}, 'campbell': {'sword': ma.firangi()}}


def sepoy_cap(hd):
    """The cap-turban of the Madras sepoy: a low dark blue drum, a little wider above, a rolled band at the brow in the owner's colour, a small knob."""
    blue = mat('#1f2c4f', .85); ball(.074, mat('#15100e', .7), hd, (-.016, 0, .026), (1.0, .93, .84), seg=18)
    loft([(.040, .086, .078, -.006), (.075, .092, .084, -.008), (.118, .098, .090, -.010), (.128, .060, .054, -.010), (.132, .008, .008, -.010)], blue, hd, sub=4, seg=24)
    tube(ringpts(.090, .080, .046, .004, n=24, cx=-.006), .0125, mat(TEAM, .85), hd, closed=True, seg=7); ball(.014, mat('#e0c040', .4, .5), hd, (-.010, 0, .138), seg=8)


def round_hat(hd, band='#e0c040'):
    """The black hat of the Company's European foot in India: a round crown, the brim turned up on the left side."""
    felt = mat('#17151a', .8); loft([(.040, .082, .072, -.006), (.075, .080, .070, -.007), (.112, .070, .062, -.008), (.122, .010, .010, -.008)], felt, hd, sub=4, seg=24); n = 28; v = []
    for q in (0., 1.):
        for k in range(n): a = 2 * math.pi * k / n; up = max(0, math.sin(a)) ** 2; r = .084 + q * (.062 - .030 * up); v.append((-.006 + r * math.cos(a) * 1.04, r * math.sin(a), .046 + q * .060 * up))
    mesh(v, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], felt, hd); tube(ringpts(.083, .073, .050, .0, n=24, cx=-.006), .0075, mat(band, .5, .4), hd, closed=True, seg=5)
    h = mat('#5a3a22', .8); ball(.072, h, hd, (-.022, 0, .010), (1.0, 1.0, .8), seg=16); tube([(-.086, 0, -.010), (-.110, 0, -.050), (-.112, 0, -.110)], [.020, .016, .008], h, hd, seg=7)


def one_belt(sp, c='#efe6cf'):
    """ONE broad belt from the left shoulder to the right hip: two would read as a cross."""
    tube([on(a, z, .022) for a, z in ((70, .262), (40, .215), (10, .150), (-25, .085), (-62, .040), (-110, .035), (-160, .070), (160, .150), (120, .225), (92, .268))], .0130, mat(c, .9), sp, closed=True, seg=6)


def stick(J, hand, make, never=(), tilt=0):
    """A thing that stays upright (or at one slant, towards where he looks) in a hand, however the hand turns."""
    A = {}; prev = J.get('after')
    def after(J_, p, d, anim, i, item):
        if prev: prev(J_, p, d, anim, i, item)
        if not A: A['g'] = g = joint(); g.scale = J['root'].scale; make(g)
        bpy.context.view_layer.update(); g = A['g']; g.location = J[hand].matrix_world.translation; g.rotation_euler = (0, R(tilt), R(-45 * d))
        for q in g.children_recursive: q.hide_render = anim in never
        bpy.context.view_layer.update()
    J['after'] = after


def foot(J, role, sp, pel, hd):
    """What each of the people on foot has of his own."""
    import maratha as ma, gunpowder as gu, kerala as ke
    vi.bare(hd); band = lambda c=TEAM, z=.034: tube([on(a, z, .020) for a in range(0, 360, 15)], .0105, mat(c, .8), sp, closed=True, seg=6); gold = mat('#f0b030', .3, .6)
    if role in GUNS: gu.dress(J, 'matchlockman', sp, pel, hd)
    if FOOT_KIN[role] == 'villager' and J.get('after'):      # the villager's own hook only puts his loads away here: these movements are not his
        own = J['after']; J['after'] = lambda J_, p, d, anim, i, item: own(J_, p, d, '.' + anim, i, item)
    if role == 'rocketman': turban(hd, RED, BABRI); bundle(sp); vi.sash(pel, WHITE); J['after'] = planted(J)
    if role == 'kushunfoot': turban(hd, GREEN, BABRI); one_belt(sp); vi.sash(pel, TEAM)
    if role == 'sepoy': sepoy_cap(hd); one_belt(sp); band()
    if role in EURO:
        cloth_ = {'redcoat': CO_RED, 'baillie': CO_RED, 'campbell': CO_RED, 'frenchgunner': FR_BLUE}.get(role, FR_WHITE); cut = dict(look=lambda u, q: C(cloth_) if abs(u - .5) > .03 else C(cloth_) * .6, cut=.60, hem=cloth_, band=cloth_); prev = J.get('after')
        def after(J_, p, *a):
            if prev: prev(J_, p, *a)
            ma.skirt(J_, p, *a, **cut)
        J['after'] = after
    if role == 'redcoat': round_hat(hd); ke.coat_front(sp, '#d9d4c4'); band(TEAM, .030)
    if role == 'lallyman': ke.cocked_hat(hd); ke.coat_front(sp, '#b9b0a0'); band(TEAM, .030)
    if role == 'lally':      # a short brass telescope in the left hand
        ke.cocked_hat(hd, '#d8a02c', '#6a4a2c'); ke.coat_front(sp, '#d8a02c', False); vi.sash(pel, TEAM, GLD); stick(J, 'handL', lambda g: (rod((0, 0, -.03), (0, 0, .10), .0130, gold, g, seg=8), rod((0, 0, .10), (0, 0, .17), .0170, gold, g, seg=8)), tilt=70)
    if role == 'frenchgunner':      # no musket: a linstock with its slow match, held upright
        ke.cocked_hat(hd); ke.coat_front(sp, '#b9b0a0', False); band(TEAM, .030)
        stick(J, 'handR', lambda g: (rod((0, 0, -.62), (0, 0, .50), .0100, mat('#6a4a2c', .8), g, seg=6), rod((0, 0, .50), (.05, 0, .58), .0060, mat('#c9ab70', .9), g, seg=5), ball(.013, gu.glow('#ff8a2a', 2.0), g, (.05, 0, .59), seg=6)), ('die', 'rot'))
    if role == 'baillie':      # a wounded man: the left forearm bound in white
        ke.cocked_hat(hd, '#d8a02c', '#8d867c'); ke.coat_front(sp, '#d8a02c', False); vi.sash(pel, TEAM, GLD); [tube(ringpts(.034, .032, z, n=12), .013, mat('#f4f0e6', .95), J['elL'], closed=True, seg=6) for z in (-.07, -.10, -.13)]
    if role == 'campbell': ke.cocked_hat(hd, '#d8a02c', '#5a3a22'); ke.coat_front(sp, '#d8a02c', False); vi.sash(pel, TEAM, GLD)


# ------------------------------------------------------------------ the riders
# who: whose movements, size, the horse's coat, the horse's cloth (a name in horse.py), what he fights with
GREY = '#b9b6ae'
BAY, BROWN, BLACK, CHESTNUT = '#7a4526', '#5a3a22', '#2a2420', '#8e4f24'
RIDERS = dict(tipuyoung=('rajput', .76, GREY, 'king_cloth', 'sabre1'), tipu=('rajput', .77, GREY, 'king_cloth', 'sabre1'),
              mysorehorse=('savar', .75, CHESTNUT, 'riding_cloth', 'lance'), burhanuddin=('savar', .77, BLACK, 'rajput_cloth', 'lance'), haripant=('rajput', .77, '#d8d2c4', 'rajput_cloth', 'sabre1'),
              cornwallis=('rajput', .78, BAY, 'yoke_cloth', 'sabre1'), medows=('rajput', .77, CHESTNUT, 'yoke_cloth', 'sabre1'), braithwaite=('rajput', .77, BROWN, 'yoke_cloth', 'sabre1'), floyd=('rajput', .77, BLACK, 'yoke_cloth', 'sabre1'),
              dragoon=('rajput', .76, BAY, 'riding_cloth', 'sabre1'), harkara=('horseman', .74, '#a5712f', 'riding_cloth', 'spear'))
PLAIN = dict(cornwallis='#27325a', medows='#27325a', braithwaite='#e9e6dc', floyd='#e9e6dc', dragoon='#e9e6dc', harkara='#8a5a34')      # plain leather tack and a small cloth of this colour, no Indian trappings
RIDERS_FALL = ('mysorehorse', 'dragoon', 'harkara'); BARDED = ()
REDS = ('cornwallis', 'medows', 'braithwaite'); BLUES = ('floyd', 'dragoon')


def riders(court, mailed, plated, quilted):
    b = lambda w: ((w * .30, '#6a3a1c'), (w * .40, '#e0b040'), (w * .30, '#6a3a1c'))      # the babri as a narrow border: gold between two dark lines
    white = dict(torso='tunic', coat=edged(WHITE, *b(.018)), skirt=edged(WHITE, *b(.022)), sleeve=edged(WHITE, *b(.020)), long=WHITE, dhoti=edged('#e9dfc6', *b(.018)))
    lt = '#2b3a6a'      # the dark blue of the light dragoons
    return dict(tipuyoung={**court(WHITE, '#f6efdf', skin='#b98a5e', beard=None, tache='thin', hat=None, baldric=True, dagger=True), **white},
                tipu={**quilted('#5f7448', '#8e9f6c', '#e0b040', skin='#b98a5e', beard=None, tache='thin', hat=None, baldric=True, dagger=True, belly=True), 'skirt': edged(WHITE, *b(.022)), 'dhoti': edged('#e9dfc6', *b(.018))},
                mysorehorse=quilted('#9a4a3c', '#c98a6a', '#e9dcc0', skin='#8a5230', beard=None, tache='up', hat=None, baldric=True),
                burhanuddin=quilted('#27325a', '#5a6a9a', '#e0b040', skin='#a5683e', beard='short', tache='up', hat=None, baldric=True, dagger=True),
                haripant=court(WHITE, '#f6efdf', skin='#a5683e', beard=None, tache='up', hat=None, baldric=True, dagger=True),
                cornwallis=euro(CO_RED, '#27325a', '#d8a02c', belly=True), medows=euro(CO_RED, '#27325a', '#d8a02c'), braithwaite=euro(CO_RED, '#e9e6dc', '#d8a02c'),
                floyd=euro(lt, '#e9e6dc', '#d9d4c4'), dragoon=euro(lt, '#e9e6dc', '#d9d4c4'),
                harkara=dict(skin='#8a5230', torso='tunic', coat=WHITE, skirt=WHITE, sleeve=WHITE, long=WHITE, dhoti='#e9dfc6', nopleat=True, hem=.200, beard=None, tache='up', hat=None, trim=BABRI, shins=None))


def crested(hd, turban_='#e9e6dc'):
    """The light dragoon's helmet: a black leather skull with a peak, a turban of cloth wound round it, a thick dark fur crest from front to back."""
    lea = mat('#1b1a1e', .5); ball(.086, lea, hd, (-.008, 0, .060), (1.0, .92, .86), seg=18); box(.070, .120, .010, (.088, 0, .050), lea, hd)
    tube(ringpts(.088, .079, .052, .004, n=24, cx=-.006), .0120, mat(turban_, .9), hd, closed=True, seg=6)
    tube([(.070, 0, .112), (.030, 0, .150), (-.030, 0, .158), (-.080, 0, .130), (-.104, 0, .080)], [.020, .030, .032, .028, .018], mat('#2a1c14', 1.0), hd, seg=8)
    h = mat('#5a3a22', .8); tube([(-.086, 0, .000), (-.108, 0, -.050), (-.110, 0, -.100)], [.018, .015, .008], h, hd, seg=7)


def ride(J, role, sp, pel, hd, H):
    """What each rider has of his own. H: the tools of heroes.py."""
    gold = mat('#f0b030', .3, .6)
    if role in ('tipuyoung', 'tipu'):      # the turban flat and wide with one jewelled pin, a crimson sash, a red belt with a pouch; the owner's colour in a band over the sash
        vi.bare(hd); turban(hd, '#7e1c1e' if role == 'tipuyoung' else GREEN, '#e0b040', 1.06 if role == 'tipuyoung' else 1.12); ball(.0150, gold, hd, (.092, 0, .070), (.55, 1, 1.5), seg=10); ball(.0085, mat('#b0202a', .25), hd, (.100, 0, .070), (.6, 1, 1.3), seg=8)
        vi.sash(pel, '#a3201f', GLD); tube([on(a, .046, .022) for a in range(0, 360, 15)], .0100, mat(TEAM, .8), sp, closed=True, seg=6); g = joint(pel, (.040, -.126, .020)); box(.064, .040, .070, (0, 0, 0), mat('#a3241c', .6), g); ball(.012, gold, g, (0, -.022, .010), seg=7)
    import kerala as ke
    band = lambda c=TEAM, z=.034: tube([on(a, z, .020) for a in range(0, 360, 15)], .0105, mat(c, .8), sp, closed=True, seg=6)
    if role == 'mysorehorse': vi.bare(hd); turban(hd, '#d8c8a0', BABRI); vi.sash(pel, TEAM)
    if role == 'burhanuddin': vi.bare(hd); turban(hd, '#e6b02a', '#7a2a14', 1.06); vi.sash(pel, TEAM, GLD)
    if role == 'haripant':      # the flat red turban of the Peshwa's court, wide and low with a raised roll at the front
        vi.bare(hd); turban(hd, '#b3241c', '#e0b040', 1.14, False); ball(.030, mat('#b3241c', .88), hd, (.070, 0, .100), (.7, 1.5, .6), seg=10); vi.sash(pel, TEAM, GLD)
    if role in REDS: vi.bare(hd); ke.cocked_hat(hd, '#d8a02c', {'cornwallis': '#d9d4c8', 'medows': '#8d867c', 'braithwaite': '#5a3a22'}[role]); ke.coat_front(sp, '#d8a02c', False); vi.sash(pel, TEAM, GLD)
    if role == 'cornwallis': tube([on(a, z, .024) for a, z in ((70, .262), (40, .215), (10, .150), (-25, .085), (-62, .040), (-110, .035), (-160, .070), (160, .150), (120, .225), (92, .268))], .0150, mat('#2c4a8a', .7), sp, closed=True, seg=6)      # the blue sash over the shoulder
    if role in BLUES: vi.bare(hd); crested(hd, '#e9e6dc' if role == 'dragoon' else '#d8a02c'); ke.coat_front(sp, '#d9d4c4', False); band(TEAM, .030)
    if role == 'harkara':      # a runner's small turban, a bamboo tube for letters slung on the back
        import gunpowder as gu; J['after'] = gu.lance_flag; vi.bare(hd); turban(hd, TEAM, None, .92); vi.sash(pel, '#b3241c'); g = joint(sp, (-.115, 0, .150)); g.rotation_euler = (R(62), 0, 0); rod((0, 0, -.17), (0, 0, .17), .026, mat('#b79a52', .7), g, seg=8); [rod((0, 0, z), (0, 0, z + .012), .029, mat('#5a3a22', .8), g, seg=8) for z in (-.17, .158)]
