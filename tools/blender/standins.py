"""Named people who were played by an ordinary soldier's picture until now (tools/jobs/mends/standins.md); heroes.py and footheroes.py ask this file for their dress.

Known: Shahbaz Khan besieged Kumbhalgarh in 1577 and 1578; it is told that he kept his full beard when others at court shaved theirs. Jalaluddin Khalji was about seventy when he came before Ranthambore.
Maharaja Chhatrasal was almost eighty at Jaitpur; a later picture gives him a flat orange turban, a white coat, a white beard and a small black shield (docs/writing/figures-needed.md).
Muhammad Husain Mirza was a prince of the house of Timur, Aziz Koka the foster brother of Padshah Akbar, Ikhtiyar-ul-Mulk a noble of the old sultans of Gujarat. Who led the post at Dewair is not certain, so he has no name.
Ours: every face, all colours, horses and weapons, after the dress of their armies as the other figures of this game wear it. No picture made in their lifetime was seen for this work.
The player's colour is on the pennon, the ring of the shield and the saddle cloth. None of them is shown dying: struck, they reel, and in the game they are led away."""
from core import *
import people as pe
from people import edged, weave, C, CRM, GLD, MAD, TEAM

def riders(court, mailed, plated, quilted, stars):
    return dict(
        shahbazkhan=court('#2f6a4c', '#efe4c8', skin='#bd8558', beard='full', tache='droop', hat='pagri', cloth='#f1e8d2', torque=True, beads=True, baldric=True, dagger=True),
        jalaluddin=court('#2a4664', '#e8c98a', skin='#c4946a', beard='full', tache='droop', grey='#dcd6ca', hat='pagri', plain=True, cloth='#fbf6ea', cloak=True, cloakcloth=edged('#8a5a2c', (.016, GLD)), cloakneck='#8a5a2c', baldric=True, boot=('#2a1a14', GLD, CRM)),
        dewaircommander=mailed('#3f5f86', '#e6d6ae', mail=pe.MAIL, skin='#b98052', beard='short', tache='up', hat='helmet', metal='#c3cdd2', spire=True, baldric=True, dagger=True),
        husainmirza=plated('#1f5c66', ('#8d6a34', '#d8b050'), '#e6d6ae', skin='#cf9e6e', beard='short', tache='droop', hat='helmet', metal='#d8b050', spire=True, torque=True, baldric=True, dagger=True),
        ikhtiyar=quilted('#c08a24', '#7a5210', '#f6efdf', skin='#a8703f', beard='full', tache='up', grey=True, hat='pagri', plain=True, cloth='#f1e6cc', baldric=True, dagger=True),
        azizkoka=court('#7fb4a8', '#f6efdf', skin='#c9976a', beard=None, tache='droop', hat='pagri', cloth='#fbf6ea', torque=True, beads=True, dagger=True),
        ramya=mailed('#d8861c', '#7e1c1e', skin='#9a6238', beard=None, tache='up', hat='pagri', cloth='#d8861c', torque=True, baldric=True, dagger=True),
        shadikhan=plated('#2f5f3a', ('#4c5a50', '#9aa79c'), skin='#b98052', beard='full', tache='droop', hat='pagri', plain=True, cloth='#d8c498', baldric=True, dagger=True))

KIN = dict(shahbazkhan='rajput', jalaluddin='rajput', dewaircommander='savar', husainmirza='rajput', ikhtiyar='rajput', azizkoka='savar', ramya='rajput', shadikhan='savar')      # whose movements they share
SIZES = dict(shahbazkhan=.78, jalaluddin=.77, dewaircommander=.77, husainmirza=.77, ikhtiyar=.78, azizkoka=.78, ramya=.77, shadikhan=.76)
COATS = dict(shahbazkhan='#8a4f2a', jalaluddin='#b8b0a4', dewaircommander='#2b2422', husainmirza='#a8803f', ikhtiyar='#4a2a1a', azizkoka='#8d8780', ramya='#7e3416', shadikhan='#5d3a22')
def cloths(horse, steppe): return dict(shahbazkhan=horse.king_cloth, jalaluddin=horse.king_cloth, dewaircommander=steppe('indigo', 'cream'), husainmirza=steppe('madder', 'gold'), ikhtiyar=horse.rajput_cloth, azizkoka=horse.king_cloth, ramya=horse.rajput_cloth, shadikhan=steppe('leaf', 'cream'))
GREYS = dict(jalaluddin='#b8b0a4', azizkoka='#8d8780')
WOUND = dict(husainmirza=('#f1e6cc', '#fdf8ea'), dewaircommander=('#e8a02c', None))      # a cloth round the helmet, a plume
PLUME = dict(azizkoka='#16161c', shahbazkhan='#16161c')
SWORDS = tuple(k for k, v in KIN.items() if v == 'rajput'); SABRES = tuple(k for k, v in KIN.items() if v == 'savar')
def arms(gu, ma): return dict(shahbazkhan={'sword': gu.sabre}, jalaluddin={'sword': gu.sabre}, husainmirza={'sword': gu.sabre}, ikhtiyar={'sword': gu.sabre}, ramya={'sword': ma.khanda()}, chhatrasal={'sword': ma.khanda(True)})


def dress(role, J, sp, pel, hd, ma, sash):
    if role in SWORDS: J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .152)
    waist = dict(shahbazkhan='#b3541c', jalaluddin='#8a5a2c', husainmirza='#e6d6ae', ikhtiyar='#2f5a4a', azizkoka='#c8781c', ramya='#7e1c1e').get(role)
    if waist: sash(pel, waist)
    if role == 'jalaluddin':      # a pointed cap stands out of the wound cloth, as the riders from the north wore it
        loft([(.090, .044, .038, -.004), (.130, .034, .030, -.006), (.172, .019, .017, -.009), (.204, .004, .004, -.012)], mat('#7a2a2a', .85), hd, sub=4, seg=18); tube(pe.ringpts(.040, .036, .108, n=18), .0065, mat('#f0b030', .3, .6), hd, closed=True, seg=6)


FOOT_GEAR = dict(chhatrasal=dict(skin='#b0784a', torso='tunic', coat=edged('#f4f0e2', (.012, GLD)), skirt=edged('#f4f0e2', (.014, GLD), (.012, '#dc7a1c')), sleeve=edged('#f4f0e2', (.012, GLD)), long='#f4f0e2', dhoti=edged('#f4f0e2', (.014, GLD), (.010, '#dc7a1c')), nopleat=True, lapel=True, hem=.250,
                                 beard='full', tache='up', grey='#e6e0d4', hat=None, trim=GLD, shins='boot', boot=('#6a2a18', GLD, CRM), torque=True, beads=True, dagger=True))


def flat_turban(hd, cloth='#e07a1c', band='#f0c25c'):
    """The flat turban of Bundelkhand: wide and low, wound aslant, a gold band across it and a jewel over the brow."""
    cl, gold = mat(cloth, .85), mat('#f0b030', .3, .6); n = 32; ball(.080, cl, hd, (-.012, 0, .070), (1.05, .98, .50), seg=20)
    for z, rx, ry, r, t in ((.044, .082, .074, .0165, .008), (.062, .094, .084, .0175, -.010), (.080, .088, .078, .0165, .010), (.094, .066, .058, .0150, -.006)): tube([(-.010 + rx * math.cos(a), ry * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], r, cl, hd, closed=True, seg=8)
    tube([(-.010 + .104 * math.cos(a), .094 * math.sin(a), .070 + .016 * math.sin(a + .7)) for a in (2 * math.pi * k / n for k in range(n))], .0075, mat(band, .5, .3), hd, closed=True, seg=6); ball(.016, gold, hd, (.098, .004, .078), (.6, 1, 1.2), seg=10)


def studs(shield):
    """Four brass knobs on the small black shield."""
    for a in (45, 135, 225, 315): ball(.012, mat('#d8a23a', .35, .6), shield, (.075 * math.cos(R(a)), .030, .075 * math.sin(R(a))), seg=8)
