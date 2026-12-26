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
                    cloak=True, shins='boot', boot=('#2a1c16', '#8f979c', '#8f979c'), baldric=True))


def long_head(hd, band=None, ribbons=False):
    """A Huna: the skull bound long in childhood, dark hair cut at the neck, a band round the brow; for the leaders a gold band with two ribbons flying behind."""
    hd.scale = (1, 1, 1.11); hair = mat('#1c1512', .8); ball(.078, hair, hd, (-.016, 0, .052), (.98, .90, .98), seg=18); tube([(-.060, 0, .030), (-.084, 0, -.020), (-.080, 0, -.060)], [.040, .034, .012], hair, hd, seg=9)
    m = mat(band, .3, .6) if band else mat(TEAM, .8); tube(pe.ringpts(.084, .074, .050, .008, n=28, cx=-.006), .0085, m, hd, closed=True, seg=7)
    if ribbons:
        for y in (1, -1): tube([(-.086, y * .016, .050), (-.130, y * .030, .040), (-.170, y * .040, .000), (-.196, y * .046, -.050)], [.010, .013, .012, .004], mat('#f4ead0', .8), hd, seg=6)
    for y in (1, -1): ball(.0110, mat('#f0b030', .3, .6), hd, (.004, y * .066, -.036), seg=8)
