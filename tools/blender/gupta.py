"""What the people of the wars of Samrat Skandagupta (about 455) and of Yashodharman (about 528) wear; heroes.py asks this file for it.

Known: the gold coins of the Gupta kings show them in a close coat and trousers or in a waist cloth, with a close cap or bare-headed with curls, ear-rings and necklace; the horseman coins show the king riding without stirrups.
Skandagupta's own words on the pillar at Bhitari tell of the war with the Hunas, nothing of his looks. The Hunas of India (Alchon): their coins show heads bound long in childhood, no beard, a moustache, a band
round the brow with ribbons; the usual drawings give them a belted coat closed to one side, trousers, soft boots and the bow of horn and sinew (Wikipedia: Skandagupta, Gupta Empire, Alchon Huns, Toramana, Mihirakula).
Ours: every colour, every face, the horses and their cloths, the commander without a people, the parasol behind Skandagupta's saddle as the sign of rule (the same as Emperor Samudragupta's dress in this game
otherwise), stirrups as on every rider of the game though neither side had them. The Hunas are opponents, not monsters: plain men in felt and leather. No drawing or coin was copied."""
from core import *
import people as pe
from people import edged, weave, C, CRM, GLD, MAD, TEAM, FLAP

FELT, RUST, WINE = '#d2bf94', '#9a4a26', '#5a1d12'
def huna(c, edge=TEAM, **k): return {**dict(skin='#c99a6c', torso='tunic', coat=edged(c, (.012, edge)), skirt=FLAP(c, edge), sleeve=edged(c, (.014, edge), (.008, WINE)), long=edged(c, (.018, edge), (.008, WINE)), dhoti=FLAP(c, edge), nopleat=True, lapel=True, hem=.272,
                                             beard=None, tache='droop', hat=None, trim=edge, shins='boot', boot=('#5a3420', '#c08a4a', '#d8c8a0')), **k}
GEAR = dict(
    hunaarcher=huna(FELT, quiver=True, pouch=True), hunalancer=huna(RUST, baldric=True),
    hunaroyal=huna(WINE, GLD, torso='lamellar', cols=('#6a4a22', '#c9a24a'), cloak=True, baldric=True),
    hunachief=huna(weave('dot', 11, .040, '#e9dcc0', RUST), GLD, torque=True, baldric=True, dagger=True),
    skandaprince=dict(skin='#a4683f', torso='quilt', coat=('#e6d6ae', '#b9a878', MAD), edge=MAD, sleeve=edged('#e6d6ae', (.012, MAD)), long='#e6d6ae', dhoti=edged('#f4ead0', (.014, MAD), (.010, GLD)), pleat=('#f4ead0', MAD), hem=.262, beard=None, tache='none', hat=None, trim=GLD,
                      torque=True, shins='anklet', baldric=True),
    enemychief=dict(skin='#9a6a44', torso='mail', mail=pe.MAIL, sleeve=edged('#2a2a30', (.012, '#6a6a70')), long='#2a2a30', dhoti=edged('#2a2a30', (.014, '#6a6a70')), nopleat=True, hem=.275, beard='short', tache='droop', hat='helmet', metal='#8f979c', spire=False, trim='#8f979c',
                    cloak=True, cloakcloth=edged('#26262c', (.026, TEAM), (.008, '#8f979c')), cloakneck='#26262c', shins='boot', boot=('#2a1c16', '#8f979c', '#8f979c'), baldric=True),
    # Yashodharman's wars, about 515 and 528
    prakashadharma=dict(skin='#a4683f', torso='bare', dhoti=edged('#f4ead0', (.014, GLD), (.022, '#2f6b4a'), (.008, GLD)), pleat=('#f4ead0', '#2f6b4a'), hem=.268, beard='short', tache='up', grey=True, hat=None, trim=GLD, torque=True, beads=True, shins='anklet', baldric=True, dagger=True),
    yashodharman=dict(skin='#9c6038', torso='quilt', coat=('#f2e6c8', '#c98a2e', '#b3541c'), edge='#b3541c', sleeve=edged('#f2e6c8', (.012, '#b3541c')), long='#f2e6c8', dhoti=edged('#c8641e', (.014, GLD), (.012, '#f4ead0')), pleat=('#c8641e', GLD), hem=.268, beard=None, tache='up', hat=None, trim=GLD, torque=True, beads=True,
                      cloak=True, cloakcloth=edged('#c8641e', (.016, GLD), (.010, '#f4ead0')), cloakneck='#c8641e', shins='boot', boot=('#6a2a18', GLD, '#f4ead0'), baldric=True, dagger=True),
    alliedking=dict(skin='#8f5832', torso='tunic', coat=edged('#8a5a2a', (.012, CRM)), skirt=edged('#8a5a2a', (.012, CRM)), sleeve=edged('#8a5a2a', (.012, CRM)), long='#8a5a2a', dhoti=edged('#efe2c4', (.014, '#8a5a2a')), nopleat=True, hem=.268, beard='short', tache='up', hat=None, trim=GLD, torque=True, shawl=True, shins='boot', boot=('#4a2a18', GLD, '#efe2c4'), baldric=True),
    toramana=huna('#3c4f2c', GLD, torso='lamellar', cols=('#b8862e', '#f0c860'), grey=True, torque=True, cloak=True, cloakcloth=edged('#e6d8b4', (.016, GLD), (.012, '#7a2a18')), cloakneck='#e6d8b4', baldric=True, dagger=True),
    mihirakula=huna('#c8922e', '#5a1d12', torso='lamellar', cols=('#2e2a2c', '#6a6468'), torque=True, cloak=True, cloakcloth=edged('#5a1d12', (.016, GLD), (.010, '#c8922e')), cloakneck='#5a1d12', baldric=True, dagger=True),
    hunarider=huna('#66683a', quiver=True, pouch=True, skin='#c08f60'),
    hunaelephantking=dict(skin='#a4683f', torso='bare', dhoti='#f4ead0', hem=.25, beard=None, tache='none', hat=None, trim=GLD, shins=None),
    hunaelephantdriver=dict(skin='#7e4a2a', torso='bare', dhoti=edged('#f4ead0', (.014, TEAM)), pleat=('#f4ead0', '#c9b27a'), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, shins='anklet'))


def long_head(hd, band=None, ribbons=False):
    """A Huna: the skull bound long in childhood, dark hair cut at the neck, a band round the brow; for the leaders a gold band with two ribbons flying behind."""
    hd.scale = (1, 1, 1.11); hair = mat('#1c1512', .8); ball(.078, hair, hd, (-.016, 0, .052), (.98, .90, .98), seg=18); tube([(-.060, 0, .030), (-.084, 0, -.020), (-.080, 0, -.060)], [.040, .034, .012], hair, hd, seg=9)
    m = mat(band, .3, .6) if band else mat(TEAM, .8); tube(pe.ringpts(.084, .074, .050, .008, n=28, cx=-.006), .0085, m, hd, closed=True, seg=7)
    if ribbons:
        for y in (1, -1): tube([(-.086, y * .016, .050), (-.130, y * .030, .040), (-.170, y * .040, .000), (-.196, y * .046, -.050)], [.010, .013, .012, .004], mat('#f4ead0', .8), hd, seg=6)
    for y in (1, -1): ball(.0110, mat('#f0b030', .3, .6), hd, (.004, y * .066, -.036), seg=8)


def gold_crown(hd):
    """King Toramana: a plain gold hoop with seven upright points over the long bound head. No sign on it."""
    gold = mat('#f0b030', .3, .6)
    for k in range(-3, 4): g = R(k * 30); loft([(0, .006, .015), (.040, .006, .012), (.074, .002, .002)], gold, hd, loc=(.088 * math.cos(g) - .006, .078 * math.sin(g), .054), rot=(0, 0, k * 30), sub=3, seg=8)
