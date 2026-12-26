"""What the people of Emperor Rajendra Chola's march to the Ganges (about 1022) and of his raid on Srivijaya (about 1025) wear; heroes.py and footheroes.py ask this file for it.

Known (Wikipedia: Rajendra I, Chola expedition to North India, Indraratha, Mahipala I, South-East Asia campaign of Rajendra I, Sangrama Vijayatunggavarman): the Tiruvalangadu plates and the Thanjavur
inscription name the kings who were beaten, among them Indraratha and Mahipala, and tell that King Sangrama Vijayottunggavarman of Kadaram was taken with his elephants and the jewelled war gate of his city;
General Araiyan Rajarajan led the northern march. Of nobody's looks is anything told; the name of the commander of the fleet is not recorded.
Ours: all dress and faces. The Chola officers as the Chola soldiers of this game (waist cloth, bare breast, hair in a knot) with a gold arm band and a shoulder cloth; King Mahipala in white with a low gold
crown of leaves; King Indraratha with bow on an elephant under a green sunshade; King Sangrama in a long patterned waist cloth to the ankle, bare breast, gold collar and a plain pointed crown in tiers, as the
dress of kings in the stone carvings of Sumatra and Java of his time is usually described (from memory, as a source for dress only; no carving was copied and no figure of the old stories is shown);
his soldier in a short patterned cloth with a head cloth, spear and long shield; the bowman of the forest in a hip cloth of leaf green with a long bow."""
from core import *
import people as pe
from people import edged, weave, C, CRM, GLD, MAD, TEAM

CHOLA = dict(skin='#8a5230', torso='bare', dhoti=edged('#f6efe0', (.016, GLD), (.014, '#a3201f'), (.008, GLD)), pleat=('#f6efe0', GLD), hem=.250, beard=None, tache='up', hat='knot', trim=GLD, shins='anklet', barefoot=True, torque=True, baldric=True)
BATIK = weave('dot', 9, .050, '#6a2f1a', '#e0b45a')
FOOT_GEAR = dict(
    araiyan=dict(CHOLA, beads=True, hip=edged('#a3201f', (.012, GLD), (.014, '#f6efe0'))),
    fleetcommander=dict(CHOLA, skin='#7d4a2a', dhoti=edged('#1f6a6a', (.016, GLD), (.014, '#f6efe0'), (.008, GLD)), pleat=('#1f6a6a', GLD), beard='short', hat=None),
    sangrama=dict(boot=('#6a2f1a', GLD, '#6a2f1a'), skin='#b07a4c', torso='bare', dhoti=edged(BATIK, (.016, GLD), (.012, '#f4ead0')), nopleat=True, hem=.250, beard=None, tache='thin', hat=None, trim=GLD, shins='anklet', barefoot=True, torque=True, beads=True, belly=True),
    srivijayasoldier=dict(skin='#a8744a', torso='bare', dhoti=edged(weave('stripe', 9, .1, TEAM, '#f4ead0', '#3a2418'), (.014, '#f4ead0'), (.010, '#3a2418')), pleat=(TEAM, '#3a2418'), hem=.205, beard=None, tache='none', hat='wrap', trim='#e0b45a', shins=None, barefoot=True),
    forestbowman=dict(skin='#8a5230', torso='bare', hip=edged('#4f6b2a', (.012, TEAM), (.014, '#3a2a18')), dhoti=edged('#4f6b2a', (.014, TEAM), (.012, '#3a2a18')), nopleat=True, hem=.185, beard=None, tache='up', hat='knot', trim='#d9a640', shins=None, barefoot=True, torque=False, quiver=True))
SKIRT = dict(sangrama=('#6a2f1a', 1.16, '#e0b45a'))      # his waist cloth reaches the ankle


def batik(u, q):
    """The cloth of King Sangrama: slanting rows of pale gold lozenges on red-brown; u goes round him, q down."""
    a, b = u * 14 + q * 5, u * 14 - q * 5; x, y = abs(a % 1 - .5), abs(b % 1 - .5)
    return C('#e0b45a') if x + y < .30 else C('#6a2f1a')


GEAR = dict(
    mahipala=dict(skin='#a5683c', torso='bare', dhoti=edged('#f6efdf', (.014, GLD), (.022, '#b3241c'), (.008, GLD)), pleat=('#f6efdf', GLD), hem=.268, beard=None, tache='up', hat=None, trim=GLD, torque=True, beads=True, shins='anklet', baldric=True, dagger=True),
    indrarathaking=dict(skin='#8f5a34', torso='lamellar', cols=('#3f6a3a', '#d8b050'), dhoti=edged('#f4ead0', (.014, GLD), (.022, '#2f6b3a'), (.008, GLD)), pleat=('#f4ead0', GLD), hem=.262, trim=GLD, torque=True, beads=True, cloak=True, shins='greave', beard='short', tache='up', hat='turban'),
    indrarathaguard=dict(skin='#7a4628', torso='bare', dhoti=edged('#2f6b3a', (.014, GLD)), pleat=('#2f6b3a', GLD), hem=.262, trim=GLD, shins='anklet', beard='short', tache='up', hat='wrap'),
    indrarathadriver=dict(skin='#7e4a2a', torso='bare', dhoti=edged('#2f6b3a', (.014, GLD)), pleat=('#2f6b3a', GLD), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, shins='anklet'))
TEAMS = dict(indraratha=('#2f6b3a', '#173a20', '#d8a02c'))


def tiered_crown(hd):
    """King Sangrama: a plain pointed crown of gold in three tiers with a knob, a broad band at the brow, long ear ornaments. No figure on it."""
    gold, red = mat('#f0b030', .3, .6), mat('#b0202a', .25)
    loft([(.034, .080, .070, -.006), (.070, .078, .068, -.007), (.090, .062, .054, -.009), (.124, .058, .050, -.011), (.142, .042, .036, -.013), (.176, .036, .031, -.015), (.196, .018, .016, -.017), (.226, .006, .006, -.018)], gold, hd, sub=3, seg=22); ball(.014, gold, hd, (-.018, 0, .236), seg=10)
    for z, q in ((.046, 1.04), (.094, .80), (.146, .56)): tube(pe.ringpts(.082 * q, .072 * q, z, n=26, cx=-.007 - (z - .046) * .06), .0085, gold, hd, closed=True, seg=7)
    ball(.012, red, hd, (.086, 0, .050), (.6, 1, 1.2), seg=10)
    for y in (1, -1): tube([(.004, y * .068, -.020), (.004, y * .072, -.060), (.004, y * .070, -.094)], [.010, .014, .006], gold, hd, seg=7); tube([(-.030, y * .062, .020), (-.050, y * .068, -.030), (-.054, y * .070, -.070)], [.015, .016, .009], mat('#15100e', .8), hd, seg=8)


def leaf_crown(hd):
    """King Mahipala: a low crown of gold leaves over the bound hair, a jewel in front."""
    gold, jet = mat('#f0b030', .3, .6), mat('#15100e', .8); ball(.076, jet, hd, (-.012, 0, .044), (1.02, .92, .86), seg=18); ball(.040, jet, hd, (-.060, 0, .100), seg=12)
    for z, w in ((.050, .011), (.070, .007)): tube(pe.ringpts(.088, .078, z, .010, n=30, cx=-.004), w, gold, hd, closed=True, seg=7)
    for k in range(-3, 4): g = R(k * 26); h = .078 - .010 * abs(k); loft([(0, .006, .016), (h * .5, .006, .018), (h * .85, .004, .010), (h, .002, .002)], gold, hd, loc=(.090 * math.cos(g) - .004, .080 * math.sin(g), .060 + .008 * math.cos(g)), rot=(0, 0, k * 26), sub=3, seg=9)
    ball(.011, mat('#1f8f5a', .2), hd, (.094, 0, .086), seg=8)
    for y in (1, -1): ball(.0150, gold, hd, (.004, y * .066, -.036), (.8, .6, 1.1), seg=8)
