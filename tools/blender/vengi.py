"""What the people of Emperor Rajaraja Chola's battles in the Telugu country and against the Western Chalukyas wear (about 999 to 1007); heroes.py and footheroes.py ask this file for it.

Known (Wikipedia: Saktivarman I, Jata Choda Bhima, Satyashraya, Rajaraja I): Prince Saktivarman of Vengi, of the Eastern Chalukyas, lived at the Chola court and was set on the throne of Vengi about 999;
Jata Choda Bhima, a Telugu Choda, had taken Vengi and was beaten and killed; King Satyashraya of the Western Chalukyas of Kalyani (ruled 997 to 1008) fought the Cholas. Nothing is told of how any of them looked.
Ours, after the wishes of the story (docs/writing/figures-needed.md): Saktivarman about 35, slim, white cotton with a shawl, hair bound up with a plain gold band, no crown; Jata Choda Bhima about 50, broad,
black beard, a coat of mail, a long spear, on an elephant with dark blue cloth like his flag; Satyashraya about 45, moustache, a padded coat of dark red with a gold-edged cloth over the shoulder and a high cap of
stiff gold-yellow cloth with dark red bands; the Chalukya spearman in a padded coat and hip cloth with a long spear and a large round shield of hide. Stirrups and saddles as on all riders of the game.
No drawing or carving was copied."""
from core import *
import people as pe
from people import edged, weave, C, CRM, GLD, MAD, TEAM

WHITE, WINE, NIGHT = '#f6efdf', '#7a1a22', '#1f3f73'
GEAR = dict(
    saktivarman=dict(skin='#a5683c', torso='bare', dhoti=edged(WHITE, (.014, GLD), (.020, '#2f7a6a'), (.008, GLD)), pleat=(WHITE, GLD), hem=.270, beard=None, tache='thin', hat=None, trim=GLD, torque=True, beads=True, shins='anklet', baldric=True),
    satyashraya=dict(skin='#96603a', torso='quilt', coat=(WINE, '#4a0f14', GLD), edge=GLD, sleeve=edged(WINE, (.012, GLD)), long=WINE, dhoti=edged('#e6d6ae', (.014, GLD), (.018, WINE), (.008, GLD)), pleat=('#e6d6ae', GLD), hem=.262, beard=None, tache='up',
                     hat=None, trim=GLD, torque=True, shins='greave', baldric=True, dagger=True),
    bhimaking=dict(skin='#8a5630', torso='mail', mail=pe.MAIL, dhoti=edged(NIGHT, (.014, GLD), (.020, '#e6d6ae'), (.008, GLD)), pleat=(NIGHT, GLD), hem=.262, beard='full', tache='up', belly=True, hat='turban', trim=GLD, torque=True, guards=True,
                            shins='greave'),
    bhimadriver=dict(skin='#7e4a2a', torso='bare', dhoti=edged(NIGHT, (.014, GLD)), pleat=(NIGHT, GLD), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, shins='anklet'))
# The battle of Maski (about 1021): King Jayasimha II of the Western Chalukyas, Prince Vijayaditya and Prince Rajaraja Narendra of Vengi. Only names and kinship are known; all looks are ours.
GEAR['jayasimha'] = dict(GEAR['satyashraya'], skin='#8f5a34', coat=('#1f5a3a', '#0f3320', GLD), sleeve=edged('#1f5a3a', (.012, GLD)), long='#1f5a3a', dhoti=edged('#e6d6ae', (.014, GLD), (.018, '#1f5a3a'), (.008, GLD)), beard='short')
PRINCES = dict(vijayaditya=dict(skin='#96603a', torso='bare', dhoti=edged('#7a3a8a' if False else '#2f5c2a', (.014, GLD), (.020, '#e6d6ae'), (.008, GLD)), pleat=('#2f5c2a', GLD), hem=.270, beard='short', tache='up', hat='turban', trim=GLD, torque=True, beads=True, shins='anklet', baldric=True),
               rajarajanarendra=dict(skin='#a5683c', torso='bare', dhoti=edged(WHITE, (.014, GLD), (.020, '#2f7a6a'), (.008, GLD)), pleat=(WHITE, GLD), hem=.270, beard=None, tache='none', hat=None, trim=GLD, torque=True, shins='anklet', baldric=True))
SPEARMAN = dict(skin='#8f5630', torso='quilt', coat=('#c9b68a', '#8f7a4c', MAD), edge=MAD, dhoti=edged(TEAM, (.014, '#e6d6ae'), (.012, MAD)), pleat=(TEAM, MAD), hem=.215, beard=None, tache='up', hat='wrap', trim=MAD, shins='anklet', barefoot=True)
FOOT_GEAR = dict(chalukyaspear=SPEARMAN, chalukyaspearbroken=SPEARMAN)
TEAMS = dict(bhima=(NIGHT, '#12233f', '#d8a02c')); HIDE = '#5a534d'


def hair_band(hd):
    """Saktivarman: the hair bound up in a knot on the crown, a plain gold band round the brow, a ring in each ear. No crown: that comes only at the end of the story."""
    hair, gold = mat('#15100e', .8), mat('#f0b030', .3, .6)
    ball(.074, hair, hd, (-.012, 0, .040), (1.02, .98, .80), seg=16); ball(.040, hair, hd, (-.024, 0, .112), (1., 1., .86), seg=12); tube(pe.ringpts(.030, .030, .086, n=16, cx=-.024), .0075, gold, hd, closed=True, seg=6)
    tube(pe.ringpts(.084, .074, .040, .008, n=28, cx=-.004), .0085, gold, hd, closed=True, seg=7)
    for y in (1, -1): ball(.0135, gold, hd, (.004, y * .066, -.036), (.8, .6, 1.1), seg=8)


def high_cap(hd, field='#d8981f', band=WINE):
    """Satyashraya: a high cap of stiff gold-yellow cloth, narrower above, with a round top and a gold knob, a broad dark red band at the brow and a narrow one above, one red stone in front."""
    cloth, gold, red = mat(field, .8), mat('#f0b030', .3, .6), mat(band, .85)
    loft([(.030, .084, .074, -.006), (.075, .080, .070, -.008), (.130, .068, .060, -.012), (.180, .054, .047, -.016), (.214, .036, .032, -.018), (.232, .012, .012, -.019)], cloth, hd, sub=4, seg=24); ball(.016, gold, hd, (-.019, 0, .240), seg=10)
    for z, w, q in ((.048, .0125, 1.03), (.150, .0075, .78)): tube(pe.ringpts(.084 * q, .074 * q, z, n=28, cx=-.006 - (z - .048) * .08), w, red, hd, closed=True, seg=7)
    ball(.0125, mat('#b0202a', .25), hd, (.088, 0, .052), (.6, 1, 1.2), seg=10)
    for y in (1, -1): ball(.0150, gold, hd, (.004, y * .066, -.036), (.8, .6, 1.1), seg=8); tube([(-.030, y * .062, .020), (-.050, y * .068, -.030), (-.054, y * .070, -.070)], [.015, .016, .009], mat('#15100e', .8), hd, seg=8)


def long_spear(ha):
    """The foot soldier's long spear: a plain shaft of bamboo half as long again as the man, an iron shoe, a narrow leaf blade bound on with red cord."""
    g = joint(ha, (0, 0, -.018)); st = mat('#dfe9ea', .35, .25); rod((-.74, 0, 0), (.96, 0, 0), .0140, mat('#b08a48', .7), g, seg=8); rod((-.80, 0, 0), (-.73, 0, 0), .006, mat('#6a7076', .4, .4), g, .016)
    for x in (-.40, -.02, .36, .70): rod((x, 0, 0), (x + .014, 0, 0), .0165, mat('#7a5a2a', .7), g, seg=8)
    rod((.90, 0, 0), (.99, 0, 0), .0185, mat(MAD, .8), g, seg=8); v = []
    for x, w, t in ((.98, .010, .009), (1.04, .034, .011), (1.10, .036, .010), (1.20, .020, .007), (1.30, .002, .001)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(4) for i in range(4)], st, g, smooth=False); return g


def big_shield(g, r=.215):
    """A large round shield of hide for the spearman: dark, a rim and a broad ring in the owner's colour, a brass boss. It faces +y."""
    n, m = 44, 10; v, c, f = [(0, .050, 0)], [C('#c9a24a')], []
    for q in range(1, m + 1):
        t = q / m; h = .050 * (1 - t * t)
        for k in range(n): a = 2 * math.pi * k / n; v.append((r * t * math.cos(a), h, r * t * math.sin(a))); c.append(C('#c9a24a') if t < .16 else C('#3a2418') if t > .93 else C(TEAM) if .52 < t < .80 else C('#e6d6ae') if .46 < t < .86 else C('#2a1a12'))
    f += [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + (q - 1) * n + k, 1 + q * n + k, 1 + q * n + (k + 1) % n, 1 + (q - 1) * n + (k + 1) % n) for q in range(1, m) for k in range(n)]
    mesh(v, f, mat('#ffffff', .85, vcol=True), g, cols=c)
    v2 = [(r * math.cos(2 * math.pi * k / n), -.004, r * math.sin(2 * math.pi * k / n)) for k in range(n)]; mesh(v2 + [(0, .0, 0)], [(k, (k + 1) % n, n) for k in range(n)], mat('#5a3a22', .9), g)


# the same turban, arm rings and shoulder cloth as the riders wear (heroes.py), for the men on foot
def turban(hd, cloth, stripe):
    """A big turban of the south: four slanting turns with a gold stripe, a knot at the side, a jewel over the brow."""
    cl, st, gold, red = mat(cloth, .85), mat(stripe, .8), mat('#f0b030', .3, .6), mat('#b0202a', .25); n = 32; ball(.076, cl, hd, (-.010, 0, .078), (1, .90, .72), seg=18)
    for z, r_, t, m in ((.046, .0215, .013, cl), (.068, .0235, -.016, cl), (.090, .0205, .015, cl)):
        p = lambda e=0, w=0: [(-.008 + (.096 + e - (z - .04) * .22) * math.cos(a), (.085 + e - (z - .04) * .22) * math.sin(a), z + w + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))]; tube(p(), r_, m, hd, closed=True, seg=8); tube(p(r_ * .92, .007), .0042, st, hd, closed=True, seg=5)
    ball(.044, cl, hd, (-.060, .072, .086), (1, .9, .9), seg=14); tube([(-.076, .080, .090), (-.104, .092, .050), (-.112, .098, -.010), (-.108, .102, -.070)], [.012, .020, .021, .007], cl, hd, seg=8); ball(.017, gold, hd, (.104, 0, .072), (.55, 1, 1.25), seg=10); ball(.010, red, hd, (.112, 0, .072), (.6, 1, 1.2), seg=8)
    for y in (1, -1): ball(.0150, gold, hd, (.004, y * .068, -.036), (.8, .6, 1.1), seg=8)


def armlets(J, up=True):
    """Two broad gold rings on each upper arm, three on each wrist."""
    gold = mat('#f0b030', .3, .6)
    for sd in 'LR': [tube(pe.ringpts(r_, r_ - .001, z, n=16), .0080, gold, J['el' + sd], closed=True, seg=6) for z, r_ in ((-.116, .0285), (-.138, .0270), (-.160, .0260))]


def shawl(sp, field, rim):
    """The second piece of cotton: over the left shoulder, one end before the breast, the other down the back."""
    pat = lambda x, d: C(rim) if x < .12 or x > .88 else C(field)
    pe.ribbon([pe.on(a, z, g) for a, z, g in ((50, -.020, .034), (48, .050, .028), (50, .120, .022), (58, .190, .018), (76, .246, .018), (98, .268, .018), (124, .244, .022), (142, .180, .026), (150, .100, .030), (154, .020, .036), (156, -.050, .044))], .092, pat, sp, .013, 3, nx=17)


def broken(p):
    """A man whose rank is broken: the shield hangs by his side, the back is bent, the head down, the spear no longer upright."""
    p = dict(p); p.update(armL=0, aL=(6, 9, -8), eL=10, sp=p.get('sp', 3) + 9, head=p.get('head', 0) + 10)
    if 'ax' in p: a = p['ax']; p['ax'] = (a[0] + .34, a[1] - .12, a[2])
    return p
