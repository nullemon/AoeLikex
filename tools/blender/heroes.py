"""Heroes on horses and elephants, each with a figure of his own.

    python3 tools/blender/heroes.py <outdir> <unit>:<dir>                 one direction, every frame
    python3 tools/blender/heroes.py <outdir> <unit>:<dir>:<frame,frame>   chosen frames only; "test" picks a few that show him well
    python3 tools/blender/heroes.py <outdir> sheet:<unit>                 all eight directions into the game's sheet
    python3 tools/blender/heroes.py <outdir> look:<unit,unit>             what is rendered so far, enlarged and at true size (look.png)
    python3 tools/blender/heroes.py <outdir> check:<unit>                 builds him and puts him into every pose; draws nothing
    units: pratap, samudragupta, pulakeshin, hammira, muizz, jhala, hakimkhan, udal, virama, muhammadshah, ulughkhan, nusratkhan, bajirao, netaji, malharrao, ranojishinde, dilerkhan, kartalabkhan, mujahidbeg, nagarjuna, skanda, amarsingh, bhamashah,
           mangalesha, nagasena, kirtipala, kelhana, raibagan, jagannath, ramshah, bazbahadur, birnarayan, asafkhan, medini and the others in KIN; for the campaign of Akbar: akbar, akbarboy, bairamkhan, duda, bhoj, aliquli and, on his elephant, samrathemu; on elephants: porus, mansingh, harsha, alha, govindrai, durgavati, nizam, khanofkara, ganapati, bhuvanaika
    for Umrani and Nesari: bahlolkhan, hambirrao, anandrao
    for the campaign of Samrat Chandragupta Maurya: chandragupta (young, on a horse), chandraguptaking (Samrat, on an elephant), bhaddasala in a chariot, seleucus
    whom Samudragupta met in the forest and before Kanchi: ugrasena; in a chariot nilaraja; on elephants hastivarman, vishnugopa, valleyking

Maharana Pratap follows the painting by Raja Ravi Varma (1848 to 1906): a spiked steel helmet with a saffron and gold turban wound round it, mail to the shoulders, a big swept moustache,
a long steel-grey coat with gold bars on the breast over a white pleated skirt, a broad sash striped red and gold, a red belt across the breast, a round dark shield on the back,
a tall spear with red tassels, a red and gold scabbard, red shoes. That painting is three hundred years younger than he is; no picture of his own time is known to us.
Ours: Chetak's trappings and the shade of his blue-grey coat. The player's colour is on the pennon, the ring of the shield and the saddle cloth.
King Porus: very tall, on the greatest elephant, in the strong corselet Arrian speaks of; a long spear. Ours: all the rest, the face, the gold crown, the red and gold double sunshade,
the gilt rings on trunk and tusks. The player's colour is on his cloak and the elephant's cloth.
Samrat Samudragupta: battle-axe, close coat, trousers and boots, long curls under a beaded cap, big earrings, as his gold coins show the king (we know them from descriptions); horse ours.
Pulakeshin II: a Deccan king with a tall pointed gold crown (docs/characters.md), bare arms with gold, broad blade; no portrait is known. Hammir Dev Chauhan (docs/writing/figures-needed.md): white cotton,
a red shawl, hair tied up, moustache, a gold ring in the ear, straight sword, round leather shield, no crown. Muhammad of Ghor: lamellar armour, gilt helmet, an armoured horse. Man Singh of Amber, 25 years old, in a fighting tower,
a bow, green court coat under a shirt of mail, a flat turban with a black heron's plume, his elephant in steel. Faces and colours of all: ours.
The others follow docs/writing/figures-needed.md where it says anything (the Mongol guest: long coat closed at the side, felt hat with fur; the brothers and ministers of Delhi: helmets with a wound cloth);
all else about them is ours.
Peshwa Bajirao: white cotton coat, sash, small saffron turban, moustache, no beard, a very long spear, as later prints show him. Rani Durgavati: mail, pointed steel helmet and bow, a white spotted cloth
on her elephant, as the Akbarnama has it; where it has a roof over her there is a red sunshade here, so that she can be seen; her face is ours.
For the later battles of Chhatrapati Shivaji Maharaj (1670 to 1674): Prataprao Gujar, general of the horse, Ikhlas Khan, young and quick to charge, and Daud Khan Qureshi, an old general who had marched all night.
Their rank is known, for Ikhlas Khan also that he was young (Bhimsen, as Sarkar tells it); no likeness of their time was found, so faces, clothes, horses and weapons are ours, after the dress of their armies.
Chandragupta Maurya: no picture of his time is known. Two pieces of white cotton, one to the shins, one over the shoulders and round the head, ivory in the ears of the rich, a broad sword: Nearchus, in Arrian's book on India (16).
The turban with a knot over the brow: men on the carvings of Bharhut and Sanchi, one or two hundred years later. Young he is plain: a white turban, no gold but a ring in the ear, no saddle, no stirrups. As Samrat he wears white cotton worked with
gold and purple, as Curtius (8.9) has an Indian king, and rides an elephant under a white sunshade; what goes on elephant and spear is ours. Bhaddasala, general of the Nandas: only his name is known (Milindapanha); a broad man of fifty, a dark
turban, a corselet of hide plates, a green car: all ours. King Seleucus, about 53: strong, clean shaven, the white band of a king in curly hair, after his coins and the bronze head from Herculaneum said to be his; muscled bronze, a wine-purple cloak, a long lance, a leopard skin on
his horse: how the riders of Alexander went, not told of him.
None of them is shown dying: in the game they fall back or are carried off.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); LOOK, SHEET, CHECK = (JOB[0] == q for q in ('look', 'sheet', 'check')); WHO_ = JOB[1].split(',')[0] if LOOK or SHEET or CHECK else JOB[0]
import maratha as ma      # it readies the picture for a rider; from it: look()
import pixel_art as X, people as pe, mounted as mo, gunpowder as gu, moves_horse as mh, moves_elephant as me, horse, elephant, bury as bu
from core import *
from people import edged, on, beads, dyed, ringpts, weave, C, CRM, GLD, MAD, SAF
import vijaya as vi      # what the people of Emperor Krishnadevaraya's campaign wear

SIZES = {'bahlolkhan': .78, 'hambirrao': .79, 'anandrao': .77, 'prataprao': .78, 'ikhlaskhan': .77, 'daudkhan': .78, 'pratap': .80, 'samudragupta': .82, 'pulakeshin': .82, 'hammira': .81, 'muizz': .80, 'jhala': .78, 'hakimkhan': .77, 'udal': .77, 'virama': .77, 'muhammadshah': .76, 'ulughkhan': .77, 'nusratkhan': .78, 'bajirao': .80, 'netaji': .78, 'malharrao': .78, 'ranojishinde': .78, 'dilerkhan': .78, 'kartalabkhan': .77, 'mujahidbeg': .77, 'nagarjuna': .77, 'skanda': .78, 'amarsingh': .78, 'bhamashah': .77, 'mangalesha': .78, 'nagasena': .78, 'kirtipala': .77, 'kelhana': .77, 'raibagan': .77, 'jagannath': .78, 'ramshah': .78, 'bazbahadur': .78, 'birnarayan': .76, 'asafkhan': .77, 'bangash': .77, 'qaimkhan': .77, 'mirhasankhan': .77, 'shivsingh': .77, 'makhan': .77, 'farmuli': .77, 'maruf': .77, 'husain': .77, 'medini': .77, 'abdulaziz': .77, 'humayun': .77, 'mahdi': .77, 'murad': .77, 'suhail': .77, 'rahim': .77, 'akbar': .79, 'akbarboy': .77, 'bairamkhan': .78, 'duda': .77, 'bhoj': .77, 'aliquli': .77, 'samrathemu': .87, 'ugrasena': .78, 'nilaraja': .79, 'hastivarman': .87, 'vishnugopa': .86, 'valleyking': .86, 'kalingaking': .86, 'prince': .78, 'achyuta': .80, 'nizam': .86, 'khanofkara': .85, 'ganapati': .86, 'bhuvanaika': .86, 'durgavati': .86, 'harsha': .86, 'alha': .86, 'govindrai': .85, 'porus': .90, 'mansingh': .86, 'chandragupta': .78, 'chandraguptaking': .88, 'bhaddasala': .80, 'seleucus': .79}; ROOM = {'chandraguptaking': (400, 424, 190, 320), 'bhaddasala': (400, 424, 196, 300), 'nilaraja': (400, 424, 196, 300), 'hastivarman': (390, 400, 186, 296), 'vishnugopa': (400, 424, 190, 320), 'valleyking': (390, 400, 186, 296), 'samrathemu': (400, 460, 190, 356), 'prince': (400, 424, 196, 300), 'achyuta': (400, 424, 196, 300), 'kalingaking': (400, 410, 190, 306), 'nizam': (400, 410, 190, 306), 'khanofkara': (390, 390, 186, 286), 'ganapati': (390, 400, 186, 296), 'bhuvanaika': (400, 410, 190, 306), 'durgavati': (390, 400, 186, 296), 'harsha': (400, 410, 190, 306), 'alha': (390, 390, 186, 286), 'govindrai': (390, 390, 186, 286), 'mansingh': (400, 410, 190, 306), 'porus': (400, 400, 190, 300)}      # width and height of the picture, and where in it he stands, if he needs more than a soldier
KIN = dict(chandragupta='rajput', chandraguptaking='elephant', bhaddasala='chariot', seleucus='companion', bahlolkhan='ghuridlancer', hambirrao='rajput', anandrao='savar', prataprao='savar', ikhlaskhan='ghuridlancer', daudkhan='rajput', pratap='savar', samudragupta='rajput', pulakeshin='rajput', hammira='rajput', muizz='ghuridlancer', porus='elephant', mansingh='warelephant', jhala='rajput', hakimkhan='ghuridlancer', udal='rajput', virama='rajput', muhammadshah='ghuridarcher', ulughkhan='ghuridlancer', nusratkhan='savar', harsha='warelephant', alha='elephant', govindrai='elephant', bajirao='savar', durgavati='warelephant', netaji='savar', malharrao='savar', ranojishinde='savar', dilerkhan='ghuridarcher', kartalabkhan='savar', mujahidbeg='ghuridlancer', nagarjuna='rajput', skanda='rajput',
           amarsingh='savar', bhamashah='rajput', mangalesha='rajput', nagasena='ghuridlancer', kirtipala='rajput', kelhana='rajput', raibagan='rajput', jagannath='savar', ramshah='rajput', bazbahadur='savar', birnarayan='rajput',
           nizam='warelephant', khanofkara='warelephant', ganapati='elephant', bhuvanaika='warelephant', kalingaking='warelephant', samrathemu='warelephant', akbar='rajput', akbarboy='rajput', bairamkhan='rajput', duda='rajput', bhoj='rajput', aliquli='ghuridlancer', prince='chariot', achyuta='chariot', ugrasena='rajput', nilaraja='chariot', hastivarman='elephant', vishnugopa='warelephant', valleyking='warelephant',
           asafkhan='savar', mirhasankhan='savar', suhail='savar', bangash='ghuridarcher', shivsingh='rajput', medini='rajput', **dict.fromkeys('qaimkhan makhan farmuli maruf husain abdulaziz humayun mahdi murad rahim'.split(), 'ghuridlancer'))      # whose movements they share
GREYS = dict(hambirrao='#a39d94', seleucus='#8d867e', daudkhan='#5e5a56', akbarboy='#c2bcb2', bhoj='#8a8680', asafkhan='#7d7974', mirhasankhan='#b4aea4', maruf='#8d8882', humayun='#aaa59c', rahim='#77736e', ranojishinde='#a09a90', ramshah='#8f8b86', bazbahadur='#b9b2a6', skanda='#7a7570', dilerkhan='#6b665f', pratap='#56657c', udal='#8c8984', nusratkhan='#69635c')      # a dappled horse of another grey
COATS = dict(bahlolkhan='#9a4f22', anandrao='#6a3a20', chandragupta='#9a5426', bhaddasala='#2c211e', prataprao='#231c1a', ikhlaskhan='#a8642e', ugrasena='#2b2224', nilaraja='#d9cdb6', akbar='#e2d8c4', bairamkhan='#1f1b1c', duda='#8a4a22', aliquli='#a5712f', bangash='#54331f', qaimkhan='#7e4522', shivsingh='#2f2422', makhan='#3a241a', farmuli='#a87444', husain='#241d1c', medini='#94501f', abdulaziz='#6b3a1e', mahdi='#5b3b28', murad='#1f1b1c', suhail='#2a2224', prince='#8a4724', achyuta='#2f2624', netaji='#6b3a1e', malharrao='#2c2320', kartalabkhan='#5b3b28', mujahidbeg='#7a4a24', nagarjuna='#8c4a1e', amarsingh='#3a241a', bhamashah='#a07444', mangalesha='#4a2c1e', nagasena='#28201e', kirtipala='#94521f', kelhana='#54331f', raibagan='#7e4522', jagannath='#2f2422', birnarayan='#a5672e', samudragupta='#b07a34', pulakeshin='#2a2224', hammira='#7a3418', muizz='#3a2a20', jhala='#8a3f1c', hakimkhan='#241d1c', virama='#5a3a24', muhammadshah='#b08a54', bajirao='#7d3a1a', ulughkhan='#94501f')
def steppe_cloth(field, rim):
    """Appliqued felt: large cream lozenges, one inside the other, on a plain field; a broad edge in the owner's colour. No crosses or hooks in it."""
    def cloth(x, h, e, t):
        D = horse.DYE; d = abs((x / .15) % 1 - .5) + abs((h / .13) % 1 - .5); return horse.weave(e, t, ((.012, D['cream']), (.052, D['team']), (.012, D[rim])), horse.pick(d < .13, D['gold'], horse.pick((d > .24) & (d < .37), D['cream'], D[field])))
    return cloth


CLOTHS = dict(chandragupta=lambda x, h, e, t: horse.weave(e, t, ((.030, horse.DYE['team']), (.010, horse.DYE['madder'])), horse.pick(abs((x / .085) % 1 - .5) + abs((h / .075) % 1 - .5) < .16, horse.DYE['madder'], np.repeat((horse.DYE['cream'] * .62)[None], len(x), 0))), bahlolkhan=steppe_cloth('leaf', 'cream'), hambirrao=horse.king_cloth, anandrao=horse.rajput_cloth, prataprao=horse.rajput_cloth, ikhlaskhan=steppe_cloth('madder', 'cream'), daudkhan=horse.king_cloth, ugrasena=horse.king_cloth, akbar=horse.king_cloth, akbarboy=horse.king_cloth, bairamkhan=steppe_cloth('leaf', 'gold'), aliquli=steppe_cloth('madder', 'cream'), duda=horse.rajput_cloth, bhoj=horse.rajput_cloth, bangash=steppe_cloth('madder', 'gold'), abdulaziz=steppe_cloth('indigo', 'cream'), mirhasankhan=horse.king_cloth, shivsingh=horse.rajput_cloth, medini=horse.rajput_cloth, farmuli=steppe_cloth('teal', 'cream'), maruf=steppe_cloth('leaf', 'gold'), humayun=horse.king_cloth, mahdi=steppe_cloth('madder', 'cream'), murad=horse.king_cloth, rahim=horse.king_cloth, ranojishinde=horse.king_cloth, dilerkhan=steppe_cloth('indigo', 'gold'), kartalabkhan=steppe_cloth('teal', 'gold'), skanda=horse.king_cloth, amarsingh=horse.rajput_cloth, mangalesha=horse.king_cloth, kirtipala=horse.rajput_cloth, kelhana=horse.rajput_cloth, ramshah=horse.king_cloth, jagannath=horse.rajput_cloth, bazbahadur=horse.king_cloth, pratap=horse.king_cloth, samudragupta=horse.king_cloth, hammira=horse.rajput_cloth, muizz=horse.felt_cloth, jhala=horse.rajput_cloth, udal=horse.king_cloth, muhammadshah=steppe_cloth('madder', 'cream'), nusratkhan=horse.king_cloth, bajirao=horse.king_cloth)

stars = lambda n, c, k=GLD: weave('dot', n, .042, c, k); GEAR = pe.GEAR; IRON, CREAM_, RED_, FIRE = '#767c82', '#f4ead2', '#b3241c', '#dc561b'      # the coat, the skirt under it, sash and shoes, the turban


def skirts(u, d):
    """The coat over one thigh: grey cloth, open in front over the white pleats, a thin gold line along the opening and the hem."""
    w = .045 + .085 * max(0, 1 - d / .24); a = min(u, 1 - u)
    if a < w: return C(CREAM_) * (1. if (u * 26) % 1 < .6 else .72)
    return C('#c9a24a') if a < w + .020 or d < .008 else C(IRON)


TALL = {'porusking': 1.20}      # how much taller than other men
GEAR['porusking'] = dict(skin='#8f5531', torso='scale', sleeve=edged(weave('dot', 8, .036, '#f3e4bc', GLD), (.014, GLD)), dhoti=edged(weave('dot', 12, .044, '#f6ead0', GLD), (.016, GLD), (.030, MAD), (.012, GLD)), pleat=('#f6ead0', GLD), hem=.262,
                         beard='full', tache='up', hat='pagri', plain=True, cloth='#f4ecd8', trim=GLD, guards=True, shins='greave', cloak=True, torque=True, beads=True, dagger=True)
GEAR['porusdriver'] = dict(skin='#7e4a2a', torso='bare', dhoti=edged('#c8551e', (.014, GLD), (.010, MAD)), pleat=('#c8551e', GLD), hem=.255, beard=None, tache='up', hat='turban', trim=GLD, torque=True, shins='anklet')
JAMA = '#2f6b4a'
GEAR['mansinghking'] = dict(skin='#b97f52', torso='mail', mail=pe.MAIL, sleeve=edged(JAMA, (.012, GLD)), long=JAMA, dhoti=edged(stars(12, JAMA), (.016, GLD), (.020, '#f1e6cc'), (.010, GLD)), nopleat=True, hem=.285, beard=None, tache='up',
                            hat='wrap', trim=GLD, beads=True, dagger=True, shins='boot', boot=('#7a2a18', GLD, '#f1e6cc'))
GEAR['mansinghguard'] = dict(skin='#94603c', torso='quilt', coat=('#e6d6ae', '#a5762e', MAD), edge=TEAM, sleeve=edged('#e6d6ae', (.012, MAD)), long='#e6d6ae', dhoti=edged('#e6d6ae', (.012, MAD)), nopleat=True, hem=.275, beard='full', tache='up', hat='pagri', plain=True, cloth='#f1e6cc', trim=GLD, shins='boot', boot=('#4a2a1a', GLD, '#e6d6ae'))
GEAR['mansinghdriver'] = dict(skin='#7e4a2a', torso='tunic', coat='#f1e6cc', skirt='#f1e6cc', sleeve='#f1e6cc', dhoti=edged('#f1e6cc', (.014, MAD)), pleat=('#f1e6cc', '#c9b27a'), hem=.255, beard=None, tache='up', hat='pagri', plain=True, cloth='#2f6b4a', trim=GLD, shins='anklet')
FLAGS = ('mansingh', 'alha')
CREW = dict(porus={'spearman': ['porusking'], 'villager': ['porusdriver']}, mansingh={'villager': ['mansinghdriver'], 'archer': ['mansinghking', 'mansinghguard']})
pe.KIN.update(porusking='spearman', porusdriver='villager', mansinghking='archer', mansinghguard='archer', mansinghdriver='villager'); pe.OWN = (*pe.OWN, *(k for q in CREW.values() for l in q.values() for k in l))
GEAR['pratap'] = dict(skin='#cf9a6c', torso='tunic', coat=IRON, skirt=IRON, sleeve=IRON, long=IRON, dhoti=skirts, nopleat=True, hem=.285, beard=None, tache='none',
                      hat='helmet', metal='#b9c3c9', spire=True, trim=GLD, shins='boot', boot=(RED_, GLD, IRON), baldric=True, dagger=True)

INK, PLUM = '#1d2f63', '#5b1a3a'
GEAR['samudragupta'] = dict(skin='#a4683f', torso='tunic', coat=edged(stars(13, INK), (.012, GLD)), skirt=edged(stars(13, INK), (.014, GLD), (.012, CRM)), sleeve=edged(stars(8, INK), (.012, GLD)), long=INK, dhoti=edged('#efe2c4', (.012, GLD), (.018, INK), (.008, GLD)), nopleat=True, lapel=True, hem=.275,
                            beard=None, tache='up', hat='band', trim=GLD, torque=True, beads=True, cloak=True, shins='boot', boot=('#8a3a1c', GLD, '#efe2c4'))
GEAR['pulakeshin'] = dict(skin='#7d4a2b', torso='scale', dhoti=edged(weave('stripe', 11, .1, '#f6ead0', PLUM, GLD), (.014, GLD), (.028, PLUM), (.012, GLD)), pleat=('#f6ead0', GLD), hem=.268,
                          beard=None, tache='up', hat='turban', trim=GLD, guards=True, torque=True, beads=True, cloak=True, shins='greave', dagger=True)
GEAR['hammira'] = dict(skin='#a86a40', torso='tunic', coat=edged('#f6efdf', (.012, MAD)), skirt=edged('#f6efdf', (.012, MAD), (.008, GLD)), sleeve=edged('#f6efdf', (.012, MAD)), dhoti=edged('#f6efdf', (.012, GLD), (.024, '#b3241c'), (.008, GLD)), pleat=('#f6efdf', '#cdbf9f'), hem=.268,
                       beard=None, tache='up', hat='band', trim=GLD, torque=True, baldric=True, dagger=True, shins='boot', boot=('#6a2a18', GLD, '#f6efdf'))
GEAR['muizz'] = dict(skin='#c08c62', torso='lamellar', cols=('#c99a3a', '#7a5a24'), sleeve=edged('#1c2630', (.012, GLD)), long='#1c2630', dhoti=edged('#1c2630', (.014, GLD), (.018, '#e9dfc6'), (.008, GLD)), nopleat=True, hem=.275,
                     beard='point', tache='up', hat='helmet', metal='#e2b34a', spire=True, trim=GLD, cloak=True, baldric=True, dagger=True, shins='boot', boot=('#2a1a14', GLD, '#e9dfc6'))
TEALB, OCHRE, SKYB, WINE, LEAFG = '#1f5c5e', '#d8981f', '#3d6da0', '#6e1f2c', '#2f5a3a'
GEAR['jhala'] = dict(skin='#a66b41', torso='quilt', coat=('#e8a02c', '#a3461a', MAD), edge=MAD, sleeve=edged('#e8a02c', (.012, GLD), (.010, MAD)), long='#e8a02c', dhoti=edged('#f6efdf', (.012, GLD), (.024, '#a3241c'), (.008, GLD)), nopleat=True, hem=.275,
                     beard='full', tache='up', grey=True, hat='pagri', cloth='#f6efdf', trim=GLD, torque=True, baldric=True, dagger=True, shins='boot', boot=('#6a2018', GLD, '#f6efdf'))
GEAR['hakimkhan'] = dict(skin='#b88155', torso='mail', mail=pe.MAIL, sleeve=edged(TEALB, (.012, GLD)), long=TEALB, dhoti=edged(TEALB, (.014, GLD), (.012, CRM)), nopleat=True, hem=.280,
                         beard='full', tache='up', hat='helmet', metal='#aeb9bf', spire=True, trim=GLD, baldric=True, shins='boot', boot=('#3a2018', GLD, CRM))
GEAR['udal'] = dict(skin='#b0703f', torso='mail', mail=pe.MAILG, sleeve=edged('#b3241c', (.012, GLD)), long='#b3241c', dhoti=edged('#b3241c', (.014, GLD), (.012, CRM), (.008, GLD)), nopleat=True, hem=.268, beard=None, tache='up', hat='pagri', cloth=OCHRE, trim='#b3241c', torque=True, beads=True, dagger=True, shins='boot', boot=('#5a1d12', GLD, CRM))
GEAR['virama'] = dict(skin='#a86a40', torso='mail', mail=pe.MAIL, sleeve=edged('#f6efdf', (.012, MAD)), dhoti=edged('#f6efdf', (.012, GLD), (.024, LEAFG), (.008, GLD)), pleat=('#f6efdf', '#cdbf9f'), hem=.268, beard=None, tache='up', hat='band', trim=GLD, torque=True, baldric=True, dagger=True, shins='boot', boot=('#5a3018', GLD, '#f6efdf'))
GEAR['muhammadshah'] = dict(skin='#cf9e6e', torso='tunic', coat=edged(stars(10, SKYB, '#e8c46a'), (.014, GLD), (.010, '#b3241c')), skirt=edged(stars(10, SKYB, '#e8c46a'), (.014, GLD), (.012, '#b3241c')), sleeve=edged(SKYB, (.012, GLD)), long=SKYB, dhoti=edged(SKYB, (.014, GLD), (.014, '#b3241c')), nopleat=True, lapel=True, hem=.290,
                            beard=None, tache='droop', hat='furcap', trim=GLD, quiver=True, baldric=True, shins='boot', boot=('#7a4a24', GLD, CRM))
GEAR['ulughkhan'] = dict(skin='#bd8a5c', torso='lamellar', cols=('#4c5a66', '#8d9aa3'), sleeve=edged('#7a1c1e', (.012, GLD)), long='#7a1c1e', dhoti=edged('#7a1c1e', (.014, GLD), (.010, CRM)), nopleat=True, hem=.280, beard='full', tache='up', hat='helmet', metal='#79868f', spire=True, trim=GLD, cloak=True, shins='boot', boot=('#2a1a14', GLD, CRM))
GEAR['nusratkhan'] = dict(skin='#bf8d60', torso='lamellar', cols=('#b98a3a', '#e0b85a'), sleeve=edged(stars(8, WINE), (.012, GLD)), long=WINE, dhoti=edged(stars(12, WINE), (.014, GLD), (.012, CRM)), nopleat=True, hem=.290, beard='short', tache='droop', grey=True, hat='helmet', metal='#c3cdd2', spire=True, trim=GLD, beads=True, baldric=True, shins='boot', boot=('#40261a', GLD, CRM))
GEAR['harshaking'] = dict(skin='#b57a4a', torso='tunic', coat=edged(stars(14, '#f4ead0', '#c9973a'), (.012, GLD)), skirt=edged(stars(14, '#f4ead0', '#c9973a'), (.014, GLD), (.012, '#7a2a6a')), dhoti=edged('#f4ead0', (.014, GLD), (.024, '#7a2a6a'), (.010, GLD)), pleat=('#f4ead0', GLD), hem=.268, beard=None, tache='thin', hat='band', trim=GLD, torque=True, beads=True, shins='anklet')
GEAR['harshaguard'] = dict(skin='#8f5630', torso='lamellar', cols=('#7a2a6a', '#b06a9a'), dhoti=edged('#f4ead0', (.012, '#7a2a6a')), pleat=('#f4ead0', '#c9b27a'), hem=.255, beard='short', tache='up', hat='turban', trim=GLD, torque=True, shins='wrap', wrap=(pe.LEA, '#a8743c'))
GEAR['harshadriver'] = dict(skin='#7a4628', torso='bare', dhoti=edged('#7a2a6a', (.014, GLD)), pleat=('#7a2a6a', GLD), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, torque=True, shins='anklet')
GEAR['alhaking'] = dict(skin='#9c6138', torso='mail', mail=pe.MAIL, sleeve=edged('#e07a1c', (.012, GLD)), long='#e07a1c', dhoti=edged('#e07a1c', (.014, GLD), (.012, CRM)), nopleat=True, hem=.275, beard='full', tache='up', hat='pagri', cloth='#e07a1c', trim=GLD, guards=True, torque=True, dagger=True, baldric=True, shins='greave')
GEAR['alhadriver'] = dict(skin='#7e4a2a', torso='bare', dhoti=edged('#f4ead0', (.014, '#e07a1c')), pleat=('#f4ead0', '#e07a1c'), hem=.255, beard=None, tache='up', hat='pagri', plain=True, cloth='#e07a1c', trim=GLD, shins='anklet')
GEAR['govindraiking'] = dict(skin='#a86a40', torso='quilt', coat=('#2b5a86', '#163654', GLD), edge=GLD, sleeve=edged('#2b5a86', (.012, GLD)), long='#2b5a86', dhoti=edged('#f4ead0', (.014, GLD), (.022, '#2b5a86'), (.008, GLD)), nopleat=True, hem=.275, beard='short', tache='up', grey=True, hat='helmet', metal='#c9d2d6', spire=True, trim=GLD, torque=True, dagger=True, cloak=True, shins='greave')
GEAR['govindraidriver'] = dict(skin='#7e4a2a', torso='bare', dhoti=edged('#2b5a86', (.014, GLD)), pleat=('#2b5a86', GLD), hem=.255, beard='short', tache='up', hat='turban', trim=GLD, shins='anklet')
GEAR['bajirao'] = dict(skin='#bb8052', torso='tunic', coat=edged('#f7f0e0', (.010, '#e8862a')), skirt=edged('#f7f0e0', (.014, '#e8862a'), (.010, GLD)), sleeve=edged('#f7f0e0', (.012, GLD)), long='#f7f0e0', dhoti=edged('#f7f0e0', (.014, '#e8862a')), nopleat=True, lapel=True, hem=.285, beard=None, tache='none',
                       hat='pagri', plain=True, cloth='#e8721a', trim=GLD, torque=True, baldric=True, dagger=True, shins='boot', boot=('#8e1f16', GLD, '#f7f0e0'))
GEAR['durgavatiking'] = dict(skin='#bd8354', torso='mail', mail=pe.MAIL, sleeve=edged('#9c1c24', (.014, GLD)), long='#9c1c24', dhoti=edged('#9c1c24', (.016, GLD), (.014, '#6e1018'), (.008, GLD)), pleat=('#9c1c24', GLD), hem=.285, beard=None, tache='none', hat='helmet', metal='#c9d2d6', spire=True, trim=GLD, torque=True, beads=True, cloak=True, girdle=True, shins='anklet')
GEAR['durgavatiguard'] = dict(skin='#7e4a2a', torso='bare', dhoti=edged('#ece2c8', (.014, '#7a4a24')), pleat=('#ece2c8', '#b39a6e'), hem=.250, beard='short', tache='up', hat='wrap', trim='#9c1c24', shins='anklet')
GEAR['durgavatidriver'] = dict(skin='#7a4628', torso='bare', dhoti=edged('#ece2c8', (.014, '#2f6b4a')), pleat=('#ece2c8', '#2f6b4a'), hem=.255, beard=None, tache='up', hat='pagri', plain=True, cloth='#2f6b4a', trim=GLD, shins='anklet')
# --- captains, princes and opponents of the later lists. Their colours are chosen so that no two who meet in a chapter look alike; faces and dress are ours unless said above
def court(c, hem='#f6efdf', **k): return {**dict(torso='tunic', coat=edged(c, (.010, GLD)), skirt=edged(c, (.014, GLD), (.012, hem)), sleeve=edged(c, (.012, GLD)), long=c, dhoti=edged(c, (.014, GLD), (.010, hem)), nopleat=True, lapel=True, hem=.285, trim=GLD, shins='boot', boot=('#5a2418', GLD, hem)), **k}
def mailed(c, hem='#f6efdf', **k): return {**court(c, hem), **dict(torso='mail', mail=pe.MAIL, lapel=False), **k}
def plated(c, cols, hem='#f6efdf', **k): return {**court(c, hem), **dict(torso='lamellar', cols=cols, lapel=False), **k}
def quilted(c, line, edge, **k): return {**court(c), **dict(torso='quilt', coat=(c, line, edge), edge=edge, lapel=False), **k}
def bare_king(c, **k): return {**dict(torso='lamellar', cols=('#a8752a', '#e0b85a'), dhoti=edged('#f4ead0', (.014, GLD), (.022, c), (.008, GLD)), pleat=('#f4ead0', GLD), hem=.262, trim=GLD, torque=True, beads=True, cloak=True, shins='greave'), **k}
GEAR.update(
    # Umrani and Nesari, 1673 and 1674: Bahlol Khan (an Afghan in the service of Bijapur), Hambirrao Mohite and Anandrao. No likeness of any of them was found; ages, faces, clothes and horses are ours
    bahlolkhan=mailed('#4a2a52', '#e8c98a', mail=pe.MAILG, skin='#bd8a5c', beard='full', tache='droop', hat='pagri', plain=True, cloth='#e2cfa0', baldric=True, dagger=True),
    hambirrao=mailed('#f1e6cc', '#a3241c', skin='#9a6036', beard=None, tache='up', hat='pagri', plain=True, cloth='#e07a1c', torque=True, beads=True, baldric=True, dagger=True),
    anandrao=quilted('#2f5078', '#a9c0d6', '#f3e6c8', skin='#a5683e', beard=None, tache='up', hat='pagri', plain=True, cloth='#d9a02c', baldric=True, dagger=True),
    prataprao=quilted('#d9731c', '#8a2f12', '#f3e6c8', skin='#94582f', beard=None, tache='up', hat='pagri', plain=True, cloth='#f6efdf', torque=True, baldric=True, dagger=True),
    ikhlaskhan=mailed('#8fb7ae', '#7e1c1e', skin='#c8956a', beard=None, tache='thin', hat='helmet', metal='#c9d2d6', spire=True, dagger=True),
    daudkhan=plated('#6a2a1c', ('#6d767c', '#aeb8bd'), '#e8c46a', skin='#b07c50', beard='full', tache='droop', grey=True, hat='pagri', cloth='#e6d6ae', baldric=True, dagger=True),
    netaji=quilted('#f1e6cc', '#a5762e', '#8e2418', skin='#a5683e', beard=None, tache='up', hat='pagri', plain=True, cloth='#b3241c', torque=True, dagger=True),
    malharrao=quilted('#2f5a3a', '#17352a', GLD, skin='#8f5832', beard='short', tache='up', hat='pagri', plain=True, cloth='#e6a01e', baldric=True, dagger=True),
    ranojishinde=quilted('#7a2432', '#4a1018', GLD, skin='#a86c42', beard=None, tache='up', hat='pagri', plain=True, cloth='#f6efdf', torque=True, baldric=True, dagger=True),
    dilerkhan=mailed('#2c4a3a', '#e8a02c', skin='#c08a5c', beard='full', tache='up', grey=True, hat='helmet', metal='#aeb9bf', spire=True, quiver=True, baldric=True),
    kartalabkhan=court(stars(12, '#5a4a8a', '#e8c46a'), skin='#b98556', beard='short', tache='droop', hat='pagri', cloth='#f1e6cc', baldric=True, dagger=True),
    mujahidbeg=plated('#8a5a1c', ('#5c4a34', '#9a7c50'), skin='#c4946a', beard='short', tache='droop', hat='helmet', metal='#8d979d', spire=True),
    nagarjuna=mailed('#d8981f', '#7e1c1e', mail=pe.MAILG, skin='#ac7044', beard=None, tache='up', hat='pagri', cloth='#1f5c5e', torque=True, beads=True, dagger=True),
    skanda=plated('#1f4a72', ('#6d7c88', '#b4c0c8'), skin='#8f5a34', beard='full', tache='up', hat='helmet', metal='#d8b050', spire=True, torque=True, cloak=True, shins='greave'),
    amarsingh=court('#f4f0e2', '#b3241c', skin='#c08a5c', beard=None, tache='thin', hat='pagri', cloth='#c2331f', torque=True, beads=True, baldric=True, dagger=True),
    bhamashah=court('#f6f1e4', '#d8981f', skin='#b07a4e', beard='full', tache='up', grey=True, hat='pagri', plain=True, cloth='#f0d9a0', torque=True, beads=True),
    mangalesha=bare_king('#2b5a86', skin='#80502c', beard='short', tache='up', hat='turban'),
    nagasena=bare_king('#2f6b4a', skin='#8f5a34', cols=('#5c4a34', '#a88a5a'), beard=None, tache='up', hat='turban'),
    kirtipala=mailed('#8e1f4a', skin='#ac7246', beard=None, tache='up', hat='pagri', cloth='#e8a02c', torque=True, baldric=True, dagger=True),
    kelhana=mailed('#e6d6ae', '#1f4a72', skin='#a06a40', beard='full', tache='up', hat='pagri', cloth='#1f4a72', torque=True, baldric=True, dagger=True),
    raibagan=court(stars(12, '#1f5c5e', '#e8c46a'), '#e8a02c', skin='#b8804f', beard=None, tache='none', hat='pagri', plain=True, cloth='#e8a02c', torque=True, beads=True, cloak=True, girdle=True, lapel=False),
    jagannath=mailed('#3a2a5c', '#e8a02c', skin='#b47c50', beard='short', tache='up', hat='pagri', cloth='#f1e6cc', baldric=True, dagger=True),
    ramshah=mailed('#e07a1c', '#7e1c1e', skin='#b07a4e', beard='full', tache='up', grey=True, hat='helmet', metal='#c3cdd2', spire=True, torque=True, dagger=True),
    bazbahadur=court(stars(12, '#1f6a3a', '#f0c25c'), skin='#c4925f', beard='short', tache='thin', hat='pagri', cloth='#f6efdf', torque=True, beads=True, baldric=True, dagger=True),
    birnarayan=mailed('#e6b02a', '#9c1c24', skin='#b57a4a', beard=None, tache='none', hat='helmet', metal='#c9d2d6', spire=True, torque=True, dagger=True),
    asafkhan=mailed('#24282f', '#d8b050', mail=pe.MAILG, skin='#b98556', beard='full', tache='up', hat='helmet', metal='#e2b34a', spire=True, dagger=True),
    bangash=court('#7a3b22', '#e8c46a', skin='#c4946a', beard='full', tache='up', grey=True, hat='pagri', cloth='#efe6cf', quiver=True, baldric=True),
    qaimkhan=plated('#7a3b22', ('#a8752a', '#e0b85a'), skin='#c4946a', beard='short', tache='up', hat='helmet', metal='#c3cdd2', spire=True),
    mirhasankhan=court(stars(12, '#a8325a', '#f0c25c'), skin='#cf9e6e', beard=None, tache='thin', hat='pagri', cloth='#f0c25c', torque=True, beads=True, baldric=True, dagger=True),
    shivsingh=mailed('#efe2c4', '#7e1c1e', skin='#ac7246', beard=None, tache='up', grey=True, hat='pagri', cloth='#7e1c2e', torque=True, baldric=True, dagger=True),
    makhan=plated('#1f5a4a', ('#4c5a66', '#9aa7af'), skin='#b98052', beard='short', tache='droop', hat='helmet', metal='#aeb9bf', spire=True),
    farmuli=court(stars(12, '#8a2438', '#e8c46a'), skin='#c08a5c', beard='full', tache='droop', hat='pagri', plain=True, cloth='#e6d6ae', beads=True, baldric=True),
    maruf=court('#6a7036', '#e6d6ae', skin='#bd8a5c', beard='full', tache='droop', grey=True, hat='pagri', plain=True, cloth='#f6efdf', baldric=True),
    husain=quilted('#3a3f7a', '#1c2048', GLD, skin='#b57c4c', beard='short', tache='droop', hat='pagri', cloth='#c8551e', baldric=True),
    medini=mailed('#1f5c5e', '#e8a02c', mail=pe.MAILG, skin='#a86a40', beard='short', tache='up', hat='pagri', cloth='#e8a02c', torque=True, beads=True, dagger=True),
    abdulaziz=plated('#2b4a7a', ('#5a656e', '#aab6bd'), skin='#cf9e6e', beard='short', tache='droop', hat='furcap', baldric=True),
    humayun=plated(stars(12, '#b3241c', '#f0c25c'), ('#b98a3a', '#f0c868'), skin='#cf9e6e', beard=None, tache='thin', hat='helmet', metal='#e2b34a', spire=True, cloak=True, dagger=True),
    mahdi=court('#5a3a7a', '#f0c25c', skin='#c4946a', beard='full', tache='droop', hat='pagri', plain=True, cloth='#f1ead8', baldric=True, dagger=True),
    murad=court(stars(13, '#d8781c', '#fff0c0'), '#7e1c1e', skin='#c4925f', beard=None, tache='droop', hat='pagri', cloth='#8e1f2c', torque=True, beads=True, dagger=True),
    suhail=mailed('#1c6a52', '#f0c25c', skin='#80502c', beard='short', tache='up', hat='helmet', metal='#c9d2d6', spire=True, baldric=True, dagger=True),
    rahim=court(stars(13, '#2f64a0', '#f0d99a'), '#f6efdf', skin='#c08a5c', beard='short', tache='thin', hat='pagri', cloth='#f6efdf', torque=True, beads=True, dagger=True),
    kalingakingking=bare_king('#1c5a78', skin='#85522f', cols=('#1f6a80', '#d8b050'), beard=None, tache='up', hat='turban'), kalingakingguard=bare_king('#1c5a78', skin='#7a4628', cols=('#6a5a3a', '#b09a60'), beard='short', tache='up', hat='wrap', cloak=False, beads=False),
    princeking={**GEAR['porusking'], 'beard': None, 'tache': 'thin', 'skin': '#9a5e38', 'guards': False, 'shins': 'anklet'}, princedriver=dict(GEAR['porusdriver']),
    achyutaking=bare_king('#4a3f8a', skin='#9a6238', cols=('#5a4f9a', '#d8b050'), beard='short', tache='up', hat='band'), achyutadriver=dict(skin='#7e4a2a', torso='tunic', coat='#f1e6cc', skirt='#f1e6cc', sleeve='#f1e6cc', dhoti=edged('#f1e6cc', (.014, '#4a3f8a')), pleat=('#f1e6cc', '#4a3f8a'), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, shins='anklet'),
    akbar=court('#f7f2e6', '#b3241c', skin='#c4925f', beard=None, tache='thin', hat='pagri', cloth='#fbf6ea', torque=True, beads=True, dagger=True),      # the plain white coat and the red dagger as in the pictures of his own book; the steel on his breast is ours
    akbarboy=quilted('#b3241c', '#6e1018', GLD, skin='#cf9e6e', beard=None, tache='none', hat='pagri', plain=True, cloth='#fbf6ea', torque=True, dagger=True),
    bairamkhan=mailed('#5a2434', '#e6d6ae', skin='#c9976a', beard='short', tache='droop', grey=True, hat='pagri', cloth='#f6efdf', baldric=True, dagger=True),
    duda=court('#f0d27a', '#b3241c', skin='#b57a4a', beard=None, tache='thin', hat='pagri', cloth='#b3241c', torque=True, beads=True, boot=('#6a2018', GLD, CRM)),
    bhoj=court('#a9c9b0', '#e07a1c', skin='#b9804e', beard=None, tache='none', hat='pagri', cloth='#e8862a', torque=True, beads=True, boot=('#6a2018', GLD, CRM)),
    aliquli=quilted('#2f5f56', '#17352f', '#e8c46a', skin='#cf9e6e', beard='short', tache='droop', hat='helmet', metal='#b9c3c9', spire=True, baldric=True, dagger=True, hem=.300),
    samrathemuking=mailed('#e0901c', '#8e1f2c', mail=pe.MAIL, skin='#a86c42', beard='short', tache='up', grey=True, hat='helmet', metal='#e2b34a', spire=True, torque=True, beads=True, cloak=True, dagger=True), samrathemuguard=mailed('#e6d6ae', '#8e1f2c', skin='#8f5832', beard='short', tache='up', hat='turban'),
    ugrasena=bare_king('#7e1c2e', skin='#9a6238', torso='bare', beard='short', tache='up', hat='turban', cloak=False, baldric=True, dagger=True),      # the kings of the south whom Samudragupta met: their names stand on the pillar at Allahabad, their looks are ours
    nilarajaking=bare_king('#1f3f8a', skin='#7d4a2b', torso='bare', beard=None, tache='up', hat=None, cloak=False, torque=False, beads=False, shins='anklet', dhoti=edged('#2f5cc4', (.014, GLD), (.022, '#f4ead0'), (.010, GLD)), pleat=('#2f5cc4', '#1f3f8a')), nilarajadriver=dict(skin='#7e4a2a', torso='bare', dhoti=edged('#f4ead0', (.014, '#1f3f8a')), pleat=('#f4ead0', '#1f3f8a'), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, shins='anklet'),
    chandragupta=dict(skin='#a5683c', torso='bare', dhoti=edged('#f6efdf', (.012, '#b3341c'), (.010, '#f6efdf'), (.006, '#b3341c')), pleat=('#fbf6ea', '#cfc3a6'), hem=.275, beard=None, tache='none', hat=None, trim='#b3341c', shins=None, barefoot=True, baldric=True),
    chandraguptakingking=bare_king('#6e1a2c', skin='#a5683c', torso='bare', beard=None, tache='up', hat=None, cloak=False, torque=False, beads=False, guards=True, shins='anklet', dhoti=edged(weave('dot', 13, .042, '#f8f2e2', GLD), (.014, GLD), (.026, '#6e1a2c'), (.010, GLD)), pleat=('#f8f2e2', GLD)),
    bhaddasalaking=dict(skin='#7c4a2b', torso='lamellar', cols=('#3f2a1c', '#6e4c30'), dhoti=edged('#4d6330', (.014, GLD), (.020, '#e6d6ae'), (.008, GLD)), pleat=('#4d6330', '#26331a'), hem=.245, beard=None, tache='up', hat=None, trim=GLD, guards=True, torque=True, dagger=True, shins='greave'),
    bhaddasaladriver=dict(skin='#7e4a2a', torso='bare', dhoti=edged('#e6d6ae', (.014, '#4d6330')), pleat=('#e6d6ae', '#4d6330'), hem=.255, beard=None, tache='droop', hat='wrap', trim=GLD, shins='anklet'),
    seleucus=dict(skin='#dba57a', torso='cuirass', rich=True, sleeve=edged('#f3ead4', (.014, GLD)), dhoti=edged('#f3ead4', (.016, '#7a1a34'), (.006, GLD)), hem=.185, beard=None, tache='none', hat=None, trim=GLD, shins='greave', dagger=True),
    hastivarmanking=bare_king('#8e1f16', skin='#80502c', torso='bare', belly=True, beard='full', tache='up', hat='turban', guards=True, dhoti=edged('#c4861c', (.014, GLD), (.024, '#8e1f16'), (.010, GLD)), pleat=('#c4861c', GLD)),
    vishnugopaking=bare_king('#1f3f73', skin='#8f5a34', cols=('#dcd3bd', '#e0b85a'), beard=None, tache='thin', hat='band', dhoti=edged(weave('stripe', 11, .1, '#f6ead0', '#2b5a9a', GLD), (.014, GLD), (.022, '#1f3f73'), (.008, GLD))), vishnugopaguard=bare_king('#2b5a9a', skin='#7a4628', torso='bare', beard='short', tache='up', hat='wrap', cloak=False, beads=False),
    valleykingking=dict(skin='#7a4a2a', torso='bare', dhoti=edged(weave('loz', 12, .046, '#4f6b2a', '#24381a', '#e0b45a'), (.014, GLD), (.022, '#8a4a1c'), (.008, GLD)), pleat=('#4f6b2a', '#d8b050'), hem=.262, beard=None, tache='none', grey=True, hat='band', trim='#b8862c', shawl=True, quiver=True, torque=True, beads=True, shins='anklet'),
    nizamking=court('#1f5a3a', '#b3241c', skin='#c09068', beard='full', tache='droop', grey=True, hat='pagri', cloth='#6e1620', torque=True, beads=True, dagger=True), nizamguard=mailed('#e6d6ae', skin='#a87048', beard='short', tache='droop', hat='helmet', metal='#aeb9bf', spire=True),
    khanofkaraking=mailed('#5a3a7a', '#f0c25c', skin='#c08a5c', beard='short', tache='droop', hat='helmet', metal='#d8b050', spire=True, dagger=True), khanofkaraguard=court('#b8a37a', skin='#a87048', beard='short', tache='droop', hat='pagri', plain=True, cloth='#e6d6ae'),
    ganapatiking=bare_king('#8e1f16', skin='#9a6238', beard='full', tache='up', hat='turban'),
    bhuvanaikaking=bare_king('#b0521c', skin='#7f4c2d', beard=None, tache='up', hat='turban'), bhuvanaikaguard=bare_king('#b0521c', skin='#7a4628', cols=('#7a4a24', '#b07c48'), beard='short', tache='up', hat='wrap', cloak=False, beads=False))
for _k, _c in dict(nizam='#f1e6cc', khanofkara='#e6d6ae', ganapati='#8e1f16', bhuvanaika='#b0521c', kalingaking='#1c5a78', samrathemu='#e6d6ae', hastivarman='#c4861c', vishnugopa='#2b5a9a', valleyking='#4f6b2a', chandraguptaking='#f4ead0').items(): GEAR[_k + 'driver'] = dict(skin='#7e4a2a', torso='bare', dhoti=edged(_c, (.014, GLD)), pleat=(_c, GLD), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, shins='anklet')
ARMSHIELD = ('hambirrao', 'shivsingh', 'medini', 'jhala', 'udal', 'virama', 'nagarjuna', 'skanda', 'mangalesha', 'kirtipala', 'kelhana', 'ramshah', 'birnarayan', 'ugrasena')      # a round shield on the left arm
WOUND = {'samrathemuking': ('#e8862a', '#fdf8ea'), 'asafkhan': ('#f1e6cc', None), 'qaimkhan': ('#f1e6cc', None), 'makhan': ('#e6a01e', '#16161c'), 'humayun': ('#fdf8ea', '#fdf8ea'), 'suhail': ('#e8a02c', '#16161c'), 'hakimkhan': ('#1f6a5a', None), 'ulughkhan': ('#7a1c1e', '#16161c'), 'nusratkhan': ('#f1e6cc', '#fdf8ea'), 'mujahidbeg': ('#d8b27a', None), 'dilerkhan': ('#e8a02c', None), 'ramshah': ('#e07a1c', None), 'birnarayan': ('#e6b02a', None), 'khanofkaraking': ('#f1e6cc', '#16161c')}      # a cloth round the helmet, a plume
SABRES = ('anandrao', 'prataprao', 'asafkhan', 'mirhasankhan', 'suhail', 'nusratkhan', 'bajirao', 'netaji', 'malharrao', 'ranojishinde', 'kartalabkhan', 'amarsingh', 'jagannath', 'bazbahadur')      # riders with a sabre at the belt
BACK = ('bahlolkhan', 'ikhlaskhan', 'qaimkhan', 'makhan', 'farmuli', 'maruf', 'husain', 'abdulaziz', 'humayun', 'mahdi', 'murad', 'rahim', 'aliquli')      # lancers with a dark shield on the back and a flag on the lance
PLUME = dict(hambirrao='#fdf8ea', prataprao='#fdf8ea', daudkhan='#16161c', akbarboy='#16161c', bairamkhan='#16161c', mirhasankhan='#fdf8ea', murad='#fdf8ea', rahim='#16161c', bangash='#16161c', amarsingh='#fdf8ea', bazbahadur='#16161c', mangalesha='#fdf8ea', nizamking='#16161c', jagannath='#16161c')
UNARMED = ('raibagan', 'akbarboy', 'duda', 'bhoj'); LOW = {'akbarboy': .86, 'bhoj': .96}      # who carries no weapon; who is not grown up yet
TEAMS = {'chandraguptaking': ('#efe4c8', '#6e1a2c', '#d8a02c'), 'hastivarman': ('#c4861c', '#5a1d12', '#8e1f16'), 'vishnugopa': ('#efe6d0', '#1f3f73', '#2b5a9a'), 'valleyking': ('#4f6b2a', '#4a2a16', '#b8862c'), 'samrathemu': ('#8e1f2c', '#4a1018', '#e8a02c'), 'kalingaking': ('#1c5a78', '#123a52', '#d8a02c'), 'nizam': ('#1f5a3a', '#6e1620', '#d8a02c'), 'khanofkara': ('#5a3a7a', '#2c1a44', '#b3241c'), 'ganapati': ('#8e1f16', '#3a1216', '#d8981f'), 'bhuvanaika': ('#b0521c', '#5a1d12', '#1f5c5e')}
# --- the campaign of Emperor Krishnadevaraya: sources and what is ours stand in vijaya.py
GOLDY, TURQ, NIGHTB, SEAG = '#e6b22e', '#1c8f8a', '#1d2747', '#1f6f7a'
GEAR.update(
    krishnadevaraya=vi.EMPEROR,
    mahmudbahmani=court(stars(12, GOLDY, '#fff3c4'), TURQ, skin='#c9976a', beard='short', tache='thin', hat=None, torque=True, beads=True, cloak=True, dagger=True),
    yusufadil=plated(NIGHTB, ('#59646d', '#a9b5bc'), GLD, skin='#c89468', beard='full', tache='droop', grey=True, hat=None, baldric=True, dagger=True),
    ismailadilking=mailed(stars(12, SEAG), '#f6efdf', mail=pe.MAILG, skin='#c58f62', beard='short', tache='thin', hat=None, torque=True, dagger=True),
    ismailadilguard=mailed('#e6d6ae', skin='#a87048', beard='short', tache='droop', hat='helmet', metal='#aeb9bf', spire=True),
    ismailadildriver=dict(skin='#7e4a2a', torso='bare', dhoti=edged(SEAG, (.014, GLD)), pleat=(SEAG, GLD), hem=.255, beard=None, tache='up', hat='wrap', trim=GLD, shins='anklet'))
KIN.update(krishnadevaraya='rajput', mahmudbahmani='savar', yusufadil='savar', ismailadil='warelephant'); SIZES.update(krishnadevaraya=.80, mahmudbahmani=.79, yusufadil=.78, ismailadil=.82)
COATS.update(krishnadevaraya='#ece4d4', mahmudbahmani='#c78d3c', yusufadil='#201c1e'); CLOTHS.update(krishnadevaraya=steppe_cloth('madder', 'gold'), mahmudbahmani=steppe_cloth('teal', 'gold'), yusufadil=steppe_cloth('indigo', 'gold'))
ROOM.update(ismailadil=(400, 420, 190, 316), krishnadevaraya=(330, 306, 158, 208), mahmudbahmani=(330, 312, 158, 214)); SABRES = (*SABRES, 'mahmudbahmani', 'yusufadil'); TEAMS['ismailadil'] = ('#1f6f7a', '#123a44', '#d8a02c')
# --- Rani Rudrama Devi's first battle (Warangal, about 1262): sources and what is ours stand in kakatiya.py
import kakatiya as ka
GEAR.update(ka.GEAR); KIN.update(rudrama='rajput', **{k: 'ghuridlancer' if v[4] else 'rajput' for k, v in ka.LORDS.items()}); SIZES.update(rudrama=.78, **dict.fromkeys(ka.LORDS, .77)); COATS.update(rudrama='#33211a', **{k: v[3] for k, v in ka.LORDS.items()}); CLOTHS.update(rudrama=horse.king_cloth, **dict.fromkeys(ka.LORDS, horse.rajput_cloth)); ROOM.update(rudrama=(400, 440, 196, 316)); KIN.update(chhatradhara='ghuridlancer', oldrani='rajput', ranimessenger='rajput', mahadeva='elephant'); SIZES.update(oldrani=.76, ranimessenger=.75, mahadeva=.87); COATS.update(oldrani='#33211a', ranimessenger='#b0703a'); CLOTHS.update(ranimessenger=horse.riding_cloth); UNARMED = (*UNARMED, 'ranimessenger', 'oldrani')
TEAMS['mahadeva'] = (ka.SEUNA, '#7a1a22', '#f4ead0'); ROOM.update(mahadeva=ROOM['hastivarman'], oldrani=(400, 400, 200, 300)); pe.KIN['chairbearer'] = 'villager'; pe.OWN = (*pe.OWN, 'chairbearer')
SIZES.update(chhatradhara=.74); COATS.update(chhatradhara='#a9824c'); CLOTHS.update(chhatradhara=horse.riding_cloth)
# --- Emperor Rajaraja Chola's battles in the Telugu country and against the Western Chalukyas (about 999 to 1007): sources and what is ours stand in vengi.py
import vengi as ve
GEAR['jannigadeva'] = {**GEAR['jannigadeva'], 'quiver': True}
GEAR.update(ve.GEAR); KIN.update(jayasimha='rajput'); SIZES.update(jayasimha=.78); COATS.update(jayasimha='#8a8480'); CLOTHS.update(jayasimha=horse.king_cloth); KIN.update(saktivarman='rajput', satyashraya='rajput', bhima='elephant'); SIZES.update(saktivarman=.77, satyashraya=.79, bhima=.87); COATS.update(saktivarman='#8a4a22', satyashraya='#1c1718'); CLOTHS.update(saktivarman=horse.rajput_cloth, satyashraya=horse.king_cloth)
TEAMS.update(ve.TEAMS); GEAR['bhimadriver'] = ve.GEAR['bhimadriver']; ROOM.update(bhima=ROOM['hastivarman'])
# --- Emperor Rajendra Chola's march to the Ganges and raid on Srivijaya (about 1022 and 1025): sources and what is ours stand in rajendra.py
import rajendra as rj
GEAR.update(rj.GEAR); KIN.update(mahipala='rajput', indraratha='warelephant'); SIZES.update(mahipala=.79, indraratha=.87); COATS.update(mahipala='#cfc6b4'); CLOTHS.update(mahipala=horse.king_cloth); TEAMS.update(rj.TEAMS); ROOM.update(indraratha=ROOM['hastivarman'])
# --- Samrat Skandagupta and Yashodharman against the Hunas (about 455 and 528): sources and what is ours stand in gupta.py
import gupta as gp
GEAR.update(gp.GEAR); GEAR['skandagupta'] = dict(GEAR['samudragupta'], cloak=True); MORTAL = ('hunaarcher', 'hunalancer', 'hunaroyal', 'hunarider', 'tiredrider')      # common riders: they can be struck down
KIN.update(skandaprince='rajput', skandagupta='rajput', enemychief='rajput', hunachief='rajput', hunaarcher='ghuridarcher', hunalancer='ghuridlancer', hunaroyal='ghuridlancer')
KIN.update(prakashadharma='rajput', yashodharman='rajput', alliedking='rajput', toramana='rajput', mihirakula='rajput', hunarider='ghuridarcher', hunaelephant='elephant'); COATS.update(prakashadharma='#8a4a24', yashodharman='#a49c90', alliedking='#6a3a20', toramana='#d8c8a8', mihirakula='#1f1a1b', hunarider='#b9b0a0')
SIZES.update(prakashadharma=.78, yashodharman=.80, alliedking=.77, toramana=.80, mihirakula=.80, hunarider=.75, hunaelephant=.85); CLOTHS.update(prakashadharma=horse.rajput_cloth, yashodharman=horse.king_cloth, alliedking=horse.riding_cloth, toramana=steppe_cloth('leaf', 'gold'), mihirakula=steppe_cloth('turmeric', 'gold'), hunarider=steppe_cloth('leaf', 'cream')); TEAMS['hunaelephant'] = ('#7a5a2a', '#3a2a16', '#d8a02c')
SIZES.update(skandaprince=.76, skandagupta=.81, enemychief=.78, hunachief=.79, hunaarcher=.75, hunalancer=.76, hunaroyal=.78); COATS.update(skandaprince='#7a4424', skandagupta='#e6dccb', enemychief='#211b1b', hunachief='#3a2a22', hunaarcher='#b08a56', hunalancer='#7a4a28', hunaroyal='#2a2220')
CLOTHS.update(skandaprince=horse.rajput_cloth, skandagupta=horse.king_cloth, enemychief=horse.riding_cloth, hunachief=steppe_cloth('madder', 'gold'), hunaarcher=steppe_cloth('turmeric', 'cream'), hunalancer=steppe_cloth('madder', 'cream'), hunaroyal=steppe_cloth('deep', 'gold'))
# --- Vellore and the last ride of Chhatrapati Shivaji Maharaj (1677 to 1679): sources and what is ours stand in vellore.py
import vellore as vl
GEAR.update(vl.GEAR); KIN.update(bahirji='rajput', sidhoji='rajput', ranmastkhan='savar', tiredrider='savar', jalnaload='rajput'); SIZES.update(bahirji=.75, sidhoji=.77, ranmastkhan=.78, tiredrider=.73, jalnaload=.74); SABRES = (*SABRES, 'ranmastkhan', 'tiredrider')
COATS.update(bahirji='#54331f', sidhoji='#8a8178', ranmastkhan='#3a241a', tiredrider='#7a5a3c', jalnaload='#6a4226'); CLOTHS.update(sidhoji=horse.rajput_cloth, ranmastkhan=steppe_cloth('leaf', 'gold')); ROOM.update(jalnaload=(400, 330, 200, 230))
# --- those who were played by an ordinary soldier's picture: sources and what is ours stand in standins.py
import standins as si
GEAR.update(si.riders(court, mailed, plated, quilted, stars)); KIN.update(si.KIN); SIZES.update(si.SIZES); COATS.update(si.COATS); CLOTHS.update(si.cloths(horse, steppe_cloth)); GREYS.update(si.GREYS); WOUND.update(si.WOUND); PLUME.update(si.PLUME); SABRES = (*SABRES, *si.SABRES)
for _k in ('harsha', 'alha', 'govindrai', 'durgavati', *TEAMS):
    _a = 'spearman' if _k in ('alha', 'govindrai', 'ganapati', 'hastivarman', 'chandraguptaking', 'bhima', 'mahadeva', 'hunaelephant') else 'archer'; CREW[_k] = {'villager': [_k + 'driver'], _a: [_k + 'king', _k + 'guard'][:2 if _a == 'archer' and _k != 'valleyking' else 1]}
    for _t, _l in CREW[_k].items():
        for _q in _l: pe.KIN[_q] = _t; pe.OWN = (*pe.OWN, _q)
ELE = tuple(k for k, v in KIN.items() if v in ('elephant', 'warelephant')); CAR = tuple(k for k, v in KIN.items() if v == 'chariot'); HORSE = tuple(k for k in KIN if k not in ELE and k not in CAR)
for _k in CAR:
    CREW[_k] = {'villager': [_k + 'driver'], 'archer': [_k + 'king']}
    for _t, _q in (('villager', _k + 'driver'), ('archer', _k + 'king')): pe.KIN[_q] = _t; pe.OWN = (*pe.OWN, _q)
for k, v in KIN.items():
    pe.KIN[k] = pe.KIN.get(v, v); pe.SETS[k] = [q for q in pe.SETS[v] if q[0] not in ('die', 'rot') or k in MORTAL]
    for table in (pe.TIMES, pe.TWIN):
        if v in table: table[k] = table[v]
    n = sum(q[1] for q in pe.SETS[k]); pe.TWIN[k] = {a: b for a, b in pe.TWIN.get(k, {}).items() if a < n and b < n and not (k in FLAGS and a < pe.SETS[k][0][1])}      # a flag never runs backwards: such a hero has every picture of standing for himself
    if k in ELE or k in CAR: me.SCORE[k] = {a: q for a, q in me.SCORE[v].items() if a not in ('die', 'rot')}; bu.SINK[k] = (.07, .12)
    else: pe.LIKE[k] = v; mh.UNIT[k] = mh.UNIT[v]; bu.SINK[k] = (.05, .085); X.RIDERS.append(k)
pe.OWN = (*pe.OWN, *HORSE); X.MOUNTED = (*X.MOUNTED, *KIN); mo.Mounted.STIRRUPS = (*mo.Mounted.STIRRUPS, *(k for k in HORSE if k not in ('chandragupta', 'seleucus'))); mh.WHO = (*mh.WHO, *HORSE)
pe.GREEKS = mo.GREEKS = (*pe.GREEKS, 'seleucus'); X.GREY = (*X.GREY, *GREYS); ma.SIZES.update(SIZES); X.SIZE = SIZES[WHO_]; pe.WHAT = WHO_
if WHO_ in ROOM: X.SW, X.SH, X.SAX, X.SAY = X.fit(*ROOM[WHO_])
if WHO_ in GREYS: horse.GREY = GREYS[WHO_]
_Beast, _Jumbo = horse.Beast, elephant.Beast; horse.Beast = lambda kind, coat, *a, **k: _Beast(kind, GREYS.get(WHO_) or COATS[WHO_], *a, **k); horse.riding_cloth = CLOTHS.get(WHO_, horse.riding_cloth)
if WHO_ in ('muizz', 'nusratkhan', 'asafkhan', 'suhail', 'daudkhan', 'yusufadil'):      # his horse wears steel: plates over quilting, the neck and face covered
    _first = mo.Mounted.__init__
    def armoured(M, kind):
        b = horse.Beast; horse.Beast = lambda *a, **k: (lambda q: (gu.bard(q), q)[1])(b(*a, **k)); _first(M, kind); horse.Beast = b
    mo.Mounted.__init__ = armoured
if WHO_ == 'porus': elephant.TEAL, elephant.INDIGO = '#7e1c1e', '#3a1216'      # his elephant's cloth is wine red
if WHO_ == 'mansingh': elephant.TEAL, elephant.INDIGO, elephant.MADDER = '#24513c', '#17352a', '#8d9aa3'      # green cloth with steel
if WHO_ in ('harsha', 'alha', 'govindrai', 'durgavati', *TEAMS): elephant.TEAL, elephant.INDIGO, elephant.MADDER = {**TEAMS, 'harsha': ('#6a2460', '#f0e2c0', '#a8327a'), 'alha': ('#d06a18', '#5a1d12', '#8e1f16'), 'govindrai': ('#1f4a72', '#16304c', '#b3241c'), 'durgavati': ('#efe6d0', '#9c1c24', '#2f6b4a')}[WHO_]
HIDES = dict(ismailadil='#6f665e', chandraguptaking='#77706a', porus='#5f5751', mansingh='#6d645c', harsha='#857c72', alha='#6a625a', govindrai='#716860', durgavati='#7b736b', nizam='#79716a', khanofkara='#6a635c', ganapati='#5c544e', bhuvanaika='#746b63', samrathemu='#5a524c', kalingaking='#6b645e', hastivarman='#544c47', vishnugopa='#827970', valleyking='#665c50', bhima=ve.HIDE, mahadeva='#6a625c', indraratha='#7b736b'); elephant.Beast = lambda kind, coat, *a, **k: _Jumbo(kind, HIDES.get(WHO_, coat), *a, **k)


def khanda(ha):
    """The straight Rajput sword: broad, wider towards a blunt point, a gilt spine at the root, a spike behind the disc."""
    g = joint(ha, (0, 0, -.018)); gold, st = mat('#f0b030', .3, .6), mat('#dfe9ea', .35, .25); v = []
    rod((-.050, 0, 0), (.040, 0, 0), .0125, mat('#7a1f18', .7), g, seg=8); rod((-.062, 0, 0), (-.050, 0, 0), .028, gold, g, seg=12); rod((-.062, 0, 0), (-.100, 0, 0), .0065, gold, g, .004, seg=6); box(.018, .024, .100, (.044, 0, 0), gold, g)
    tube([(.044, 0, -.046), (.018, 0, -.056), (-.020, 0, -.050), (-.050, 0, -.024)], .0075, gold, g, seg=6)
    for x, w, t in ((.05, .023, .0080), (.30, .025, .0070), (.52, .033, .006), (.60, .029, .005), (.645, .006, .003)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(len(v) // 4 - 1) for i in range(4)], st, g, smooth=False); box(.20, .0175, .012, (.155, 0, 0), gold, g); return g


def battle_axe(ha):
    """The king's battle-axe of the Gupta coins: a long shaft bound with gold, a broad crescent blade, a point above and a hammer behind."""
    g = joint(ha, (0, 0, -.018)); gold, st, wood = mat('#f0b030', .3, .6), mat('#dfe9ea', .35, .25), mat('#6a2e16', .6); rod((-.30, 0, 0), (.62, 0, 0), .0175, wood, g, seg=9); ball(.028, gold, g, (-.31, 0, 0), seg=10)
    for x in (-.22, -.09, .10, .24, .38): rod((x, 0, 0), (x + .030, 0, 0), .0215, gold, g, seg=9)
    rod((.44, 0, 0), (.60, 0, 0), .027, gold, g, seg=10); rod((.60, 0, 0), (.76, 0, 0), .020, st, g, .001, seg=6); rod((.52, 0, .020), (.52, 0, .095), .020, st, g, .026, seg=8)
    n = 14; v = []      # the blade: from the socket down to a wide curved edge (-z is the side that strikes)
    for k in range(n + 1):
        a = R(-68 + 136 * k / n); e = (.52 + .165 * math.sin(a), 0, -.075 - .115 * math.cos(a)); i = (.52 + .036 * math.sin(a) * 1.2, 0, -.018 - .008 * math.cos(a)); m = tuple(i[q] * .25 + e[q] * .75 for q in range(3)); v += [i, (m[0], .012, m[2]), e, (m[0], -.012, m[2])]
    f = [(4 * k + q, 4 * k + (q + 1) % 4, 4 * k + 4 + (q + 1) % 4, 4 * k + 4 + q) for k in range(n) for q in range(4)] + [(3, 2, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]; mesh(v, f, st, g, smooth=False)
    for y in (.011, -.011): ball(.017, gold, g, (.52, y, -.085), (1, .4, 1), seg=8)
    return g


def broad_blade(ha):
    """Pulakeshin's sword: broad, swelling towards the end, gilt at the root."""
    g = joint(ha, (0, 0, -.018)); gold, st = mat('#f0b030', .3, .6), mat('#dfe9ea', .35, .25); v = []; rod((-.055, 0, 0), (.040, 0, 0), .0135, mat('#5b1a3a', .7), g, seg=8); ball(.026, gold, g, (-.065, 0, 0), seg=10); box(.020, .030, .115, (.044, 0, 0), gold, g)
    for x, z, w, t in ((.05, 0, .022, .0085), (.22, 0, .024, .008), (.38, -.006, .036, .007), (.50, -.014, .046, .006), (.58, -.008, .034, .005), (.64, .010, .003, .002)): v += [(x, 0, z + w), (x, t, z), (x, 0, z - w), (x, -t, z)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(5) for i in range(4)], st, g, smooth=False); box(.16, .020, .014, (.135, 0, 0), gold, g); return g


def great_lance(ha):
    """His spear: longer than a soldier's, bound with gold all along, red velvet at the grip and two red tassels before it, a long slender steel head."""
    g = gu.lance(ha); st, gold, red = mat('#dfe9ea', .35, .25), mat('#f0b030', .3, .6), mat(RED_, .7)
    rod((-.70, 0, 0), (1.10, 0, 0), .0190, mat('#a8763a', .6), g, seg=9); rod((-.80, 0, 0), (-.68, 0, 0), .010, st, g, .021, seg=8)
    for x in (-.68, -.50, -.34, -.19, .20, .36, .54, .72, .88): rod((x, 0, 0), (x + .030, 0, 0), .0235, gold, g, seg=9)
    rod((-.16, 0, 0), (.17, 0, 0), .0225, red, g, seg=9); rod((1.06, 0, 0), (1.16, 0, 0), .026, gold, g, .017, seg=10); v = []
    for x, w, t in ((1.14, .012, .011), (1.21, .030, .012), (1.30, .027, .010), (1.44, .014, .007), (1.55, .002, .002)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(4) for i in range(4)], st, g, smooth=False)
    for x in (.215, .255): ball(.011, gold, g, (x, 0, -.026), seg=8); loft([(-.030, .008, .008), (-.046, .014, .014), (-.080, .017, .017), (-.094, .007, .007)], red, g, loc=(x, 0, 0), sub=3, seg=10)
    return g


REST = dict(samudragupta=((-.02, -.34, .84), (-.42, -.46, 1)), **{k: ((.12, -.37, .76), (.20, -.36, 1)) for k in (*si.SWORDS, 'bahirji', 'sidhoji', 'prakashadharma', 'yashodharman', 'alliedking', 'toramana', 'mihirakula', 'mahipala', 'skandaprince', 'skandagupta', 'enemychief', 'hunachief', 'rudrama', 'prasaditya', 'jannigadeva', 'saktivarman', 'satyashraya', 'jayasimha', 'akbar', 'akbarboy', 'bairamkhan', 'daudkhan', 'duda', 'bhoj', 'shivsingh', 'medini', 'pulakeshin', 'hammira', 'jhala', 'udal', 'virama', 'nagarjuna', 'skanda', 'chandragupta', 'bhamashah', 'mangalesha', 'kirtipala', 'kelhana', 'raibagan', 'ramshah', 'birnarayan', 'ugrasena', 'krishnadevaraya')})
if WHO_ in REST:      # at rest the axe leans on the shoulder and a sword points outwards, so that neither hides the face
    u_, _a = mh.UNIT[WHO_], dict(zip(('oR', 'ax'), REST[WHO_])); mh.UNIT[WHO_] = (lambda **k: u_[0](**{**_a, **k}), *u_[1:4], {**u_[4], **_a}, u_[5])


def mace(ha):
    """Bairam Khan's mace: a dark shaft bound with gold, a round gilt head with eight blades."""
    g = joint(ha, (0, 0, -.018)); gold, dark, st = mat('#f0b030', .3, .6), mat('#4a2412', .6), mat('#dfe9ea', .35, .25); rod((-.13, 0, 0), (.42, 0, 0), .0165, dark, g, seg=9); ball(.026, gold, g, (-.135, 0, 0), seg=10)
    for x in (-.06, .06, .16, .26, .35): rod((x, 0, 0), (x + .024, 0, 0), .0215, gold, g, seg=9)
    ball(.050, gold, g, (.455, 0, 0), (1.15, 1, 1), seg=14); ball(.018, st, g, (.525, 0, 0), (1.6, 1, 1), seg=8)
    for k in range(8): a = math.pi * k / 4; c, s_ = math.cos(a), math.sin(a); u = Vector((0, c, s_)); w = Vector((0, -s_, c)) * .006; q = [Vector((.395, 0, 0)) + u * .030, Vector((.435, 0, 0)) + u * .086, Vector((.485, 0, 0)) + u * .082, Vector((.515, 0, 0)) + u * .028]; mesh([tuple(p + e * w) for e in (1, -1) for p in q], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], st, g, smooth=False)
    return g


def larger(f, k):
    """The same weapon a little larger, so that it is read at the size of the game."""
    def g(ha): o = f(ha); o.scale = (k, k, k); return o
    return g


gu.ARMS.update(krishnadevaraya={'sword': larger(khanda, 1.12)}, rudrama={'sword': larger(khanda, 1.10)}, chhatradhara={'spear': lambda ha: joint(ha, (0, 0, 0))}, saktivarman={'sword': khanda}, mahipala={'sword': larger(khanda, 1.08)}, prakashadharma={'sword': khanda}, bahirji={'sword': ma.firangi()}, sidhoji={'sword': ma.firangi(True)}, yashodharman={'sword': larger(khanda, 1.12)}, alliedking={'sword': khanda}, toramana={'sword': larger(khanda, 1.08)}, mihirakula={'sword': larger(khanda, 1.12)}, hunarider=gu.ARMS.get('ghuridarcher', {}), skandaprince={'sword': khanda}, skandagupta={'sword': larger(khanda, 1.12)}, enemychief={'sword': khanda}, hunachief={'sword': larger(khanda, 1.06)}, hunaarcher=gu.ARMS.get('ghuridarcher', {}), hunalancer={'spear': gu.lance}, hunaroyal={'spear': gu.lance}, jayasimha={'sword': larger(khanda, 1.06)}, satyashraya={'sword': larger(khanda, 1.08)}, **{k: {'spear': gu.lance} if v[4] else {'sword': khanda} for k, v in ka.LORDS.items()}, chandragupta={'sword': larger(broad_blade, 1.10)}, seleucus={'spear': gu.lance}, pratap={'spear': great_lance, 'sabre': gu.sabre}, samudragupta={'sword': larger(battle_axe, 1.18)}, pulakeshin={'sword': larger(broad_blade, 1.18)}, hammira={'sword': larger(khanda, 1.14)}, muizz={'spear': gu.lance}, jhala={'sword': khanda}, udal={'sword': khanda}, virama={'sword': khanda}, hakimkhan={'spear': gu.lance}, ulughkhan={'spear': gu.lance}, nusratkhan={'spear': gu.lance, 'sabre': gu.sabre}, bajirao={'spear': great_lance, 'sabre': gu.sabre}, **{k: {'spear': gu.lance, 'sabre': gu.sabre} for k in SABRES if k not in ('nusratkhan', 'bajirao')}, **{k: {'spear': gu.lance} for k in BACK}, **{k: {'sword': khanda} for k in ('shivsingh', 'medini', 'nagarjuna', 'skanda', 'bhamashah', 'mangalesha', 'kirtipala', 'kelhana', 'ramshah', 'birnarayan', 'ugrasena')}, akbar={'sword': larger(gu.sabre, 1.12)}, bairamkhan={'sword': mace}, daudkhan={'sword': mace}, **{k: {'sword': lambda ha: joint(ha, (0, 0, 0))} for k in UNARMED}, mujahidbeg={'spear': gu.lance}, nagasena={'spear': gu.lance})
gu.ARMS.update(si.arms(gu, ma))


def breastplate(sp):
    """Akbar: a round-cornered plate of steel on the breast over the white coat, gold round the edge and a gold boss, held by straps."""
    st, gold, red = mat('#aeb9c1', .3, .55), mat('#f0b030', .3, .6), mat(RED_, .6); A, Z = np.linspace(-46, 46, 17), np.linspace(.098, .246, 9); v = [tuple(on(a * (1 - .16 * ((z - .172) / .074) ** 4), z, .021)) for z in Z for a in A]
    mesh(v, [(r_ * 17 + k, r_ * 17 + k + 1, r_ * 17 + k + 18, r_ * 17 + k + 17) for r_ in range(8) for k in range(16)], st, sp)
    edge = [(a, .098) for a in A] + [(46, z) for z in Z[1:]] + [(a, .246) for a in A[::-1][1:]] + [(-46, z) for z in Z[::-1][1:-1]]; tube([on(a * (1 - .16 * ((z - .172) / .074) ** 4), z, .023) for a, z in edge], .0072, gold, sp, closed=True, seg=6)
    tube([on(a, .172 + .030 * math.sin(R(b)), .025) for a, b in ((22 * math.cos(R(q)), q) for q in range(0, 360, 20))], .0045, gold, sp, closed=True, seg=5); ball(.017, gold, sp, on(0, .172, .026), (.6, 1, 1), seg=10); ball(.009, red, sp, on(0, .172, .037), (.6, 1, 1), seg=8)
    for y in (1, -1): tube([on(y * a, z, .018) for a, z in ((46, .172), (66, .172), (88, .170), (112, .168))], .0085, red, sp, seg=6)


def wound_helmet(hd, cloth, stripe):
    """A turban with gold stripes wound round the helmet: slanting turns that cross on the brow, a big knot behind, its short end standing out. The spike rises out of it."""
    cl, gd, gold = mat(cloth, .85), mat(stripe, .6, .2), mat('#f0b030', .3, .6); n = 36
    for z, rx, ry, r, t in ((.056, .080, .073, .0180, .010), (.070, .086, .079, .0190, -.014), (.086, .085, .078, .0190, .014), (.101, .076, .069, .0165, -.008)):
        path = lambda q, w=0: [(-.008 + (rx + q) * math.cos(a), (ry + q) * math.sin(a), z + w + t * math.sin(a) + .012 * math.cos(a)) for a in (2 * math.pi * k / n for k in range(n))]
        tube(path(0), r, cl, hd, closed=True, seg=9)
        for q, w in ((r * .95, .006),) if z > .08 else (): tube(path(q, w), .0030, gd, hd, closed=True, seg=5)
    loft([(.070, .077, .068, -.008), (.100, .075, .066, -.009), (.128, .062, .054, -.010), (.148, .040, .035, -.011), (.158, .016, .014, -.012), (.166, .006, .006, -.012)], mat('#8f9ba4', .42, .35), hd, sub=4, seg=26)      # the steel dome above the cloth
    ball(.036, cl, hd, (-.090, .020, .086), (.95, 1.15, .95), seg=16); ball(.024, cl, hd, (-.116, .034, .106), (1.1, .9, 1.0), seg=12)
    for k in (-1, 0, 1): tube([(-.090 + .036 * math.cos(a) + .010 * k, .020 + .0415 * math.sin(a), .086 + .035 * math.sin(a + 1.2) * .5 + .012 * k) for a in (2 * math.pi * j / 16 for j in range(16))], .0034, gd, hd, closed=True, seg=5)
    ball(.013, gold, hd, (.092, 0, .074), (.5, 1, 1.3), seg=10); ball(.014, gold, hd, (-.012, 0, .166), seg=10); rod((-.012, 0, .160), (-.014, 0, .250), .0095, gold, hd, .002, seg=8)      # jewel; the spike


def big_moustache(hd):
    jet = mat('#120c0a', .6)
    for y in (1, -1): tube([tuple(p) for p in spline([(.0715, y * .002, -.0245), (.0700, y * .020, -.0310), (.0610, y * .042, -.0300), (.0540, y * .060, -.0130), (.0560, y * .0665, .0060)], 4)], [.0085 + .0030 * math.sin(math.pi * k / 16) - .0075 * (k / 16) ** 2 for k in range(17)], jet, hd, seg=8); WHO_ == 'pratap' and tube([(.034, y * .058, .036), (.042, y * .0615, .006), (.040, y * .061, -.022), (.034, y * .058, -.040)], [.004, .0065, .0060, .003], jet, hd, seg=7); tube([(.0650, y * .010, .0245), (.0640, y * .024, .0285), (.0570, y * .037, .0215)], [.0035, .0050, .0025], jet, hd, seg=6)      # and strong brows


def dark_shield(g, r):
    """A big round shield of black hide on his back: gilt rim, a narrow ring in the owner's colour, four small bosses. It faces -x."""
    n, m = 48, 12; v, c, f = [(-.060, 0, 0)], [C('#24222a')], []
    for q in range(1, m + 1):
        for k in range(n): a, u = 2 * math.pi * k / n, q / m; v.append((-.060 * (1 - u * u), r * u * math.cos(a), r * u * math.sin(a))); c.append(C('#24222a') if u < .72 or .86 < u < .93 else C(TEAM) if u < .9 else C(GLD))
    for k in range(n):
        f.append((0, 1 + k, 1 + (k + 1) % n))
        for q in range(m - 1): a, b = 1 + q * n + k, 1 + q * n + (k + 1) % n; f.append((a, a + n, b + n, b))
    mesh(v, f, mat('#ffffff', .35, vcol=True), g, cols=c); gold = mat('#f0b030', .3, .6); tube([(0, r * math.cos(a), r * math.sin(a)) for a in (2 * math.pi * k / 40 for k in range(40))], .008, gold, g, closed=True, seg=6)
    for k in range(4): a = R(45 + 90 * k); ball(.016, gold, g, (-.052, r * .36 * math.cos(a), r * .36 * math.sin(a)), (.7, 1, 1), seg=8)


def beaded_cap(hd):
    """Samudragupta: a close cap set with pearls, long curls falling on the shoulders, big round earrings."""
    gold, jet, pearl = mat('#f0b030', .3, .6), mat('#15100e', .8), mat('#fdf8ea', .3); ball(.076, gold, hd, (-.006, 0, .050), (1.04, .90, .86), seg=22)
    for z, q in ((.046, 1.), (.072, .92), (.094, .70)): beads([(-.006 + .083 * q * math.cos(a), .072 * q * math.sin(a), z) for a in (2 * math.pi * k / 40 for k in range(41))], .0078, ('#fdf8ea',), hd, .015)
    loft([(0, .005, .013), (.030, .007, .020), (.062, .005, .012), (.090, .002, .002)], gold, hd, loc=(.078, 0, .050), sub=3, seg=10); ball(.0115, mat('#b0202a', .25), hd, (.087, 0, .076), (.6, 1, 1.2), seg=10)
    ball(.037, gold, hd, (-.042, 0, .112), (1.05, 1, .95), seg=14); tube(ringpts(.030, .030, .098, n=16, cx=-.040), .0060, pearl, hd, closed=True, seg=6); ball(.015, gold, hd, (-.044, 0, .152), seg=10)      # gold over the knot of hair
    for k in range(-5, 6):      # curls, three rows of them from ear to ear
        a = R(180 + k * 21)
        for j in range(4): x, y = (.074 + .010 * j) * math.cos(a), (.066 + .012 * j) * math.sin(a); ball(.0205 - .001 * j, jet, hd, (x - .006, y, .012 - .034 * j), (1, 1, 1.15), seg=9)
    for y in (1, -1): tube([(.004, y * (.072 + .001) + .0 * a, -.030 + 0 * a) if 0 else (.010 + .019 * math.cos(a), y * .072, -.034 + .019 * math.sin(a)) for a in (2 * math.pi * k / 14 for k in range(14))], .0062, gold, hd, closed=True, seg=6); ball(.009, pearl, hd, (.010, y * .073, -.056), seg=8)


def tall_crown(hd):
    """Pulakeshin II: a high gold crown in four tiers running to a point, set with stones."""
    gold, red, green, pearl = mat('#f0b030', .3, .6), mat('#b0202a', .25), mat('#1f8f5a', .2), mat('#fdf8ea', .3)
    loft([(.030, .078, .067, -.006), (.060, .082, .071, -.007), (.095, .068, .059, -.009), (.140, .050, .043, -.013), (.190, .034, .029, -.017), (.240, .020, .018, -.021), (.285, .008, .008, -.024)], gold, hd, sub=4, seg=26)
    for z, q in ((.044, 1.04), (.098, .86), (.143, .63), (.190, .43)): tube(ringpts(.082 * q, .071 * q, z, n=28, cx=-.008 - (z - .044) * .06), .0080, gold, hd, closed=True, seg=7); z < .10 and beads([(-.008 - (z - .044) * .06 + (.082 * q + .006) * math.cos(a), (.071 * q + .006) * math.sin(a), z + .013) for a in (2 * math.pi * k / 34 for k in range(35))], .0056, ('#fdf8ea',), hd, .014)
    for k in range(-3, 4): g = R(k * 30); [ball(.0095, (red, green)[(k + i) % 2], hd, (-.008 + (.082 * q + .004) * math.cos(g), (.071 * q + .004) * math.sin(g), z), (.8, .8, 1.2), seg=8) for i, (z, q) in enumerate(((.072, .97), (.120, .74), (.166, .53)))]
    loft([(0, .005, .016), (.034, .007, .024), (.072, .005, .014), (.105, .002, .002)], gold, hd, loc=(.080, 0, .046), rot=(0, -8, 0), sub=3, seg=12); ball(.0125, red, hd, (.088, 0, .080), (.6, 1, 1.3), seg=10); ball(.015, gold, hd, (-.024, 0, .288), seg=10)
    for y in (1, -1): ball(.0185, gold, hd, (.004, y * .068, -.036), (.7, .6, 1.2), seg=10); tube([(-.030, y * .064, .020), (-.050, y * .070, -.030), (-.056, y * .074, -.085)], [.016, .017, .010], mat('#15100e', .8), hd, seg=8)      # hair behind the ears


def topknot(hd, cloth='#b3241c'):
    """Hammir Dev: long hair bound up in a high knot, a red cloth and a gold thread round it, a ring in each ear."""
    jet, gold, red = mat('#15100e', .8), mat('#f0b030', .3, .6), mat(cloth, .8); ball(.041, jet, hd, (-.030, 0, .132), (1.0, 1.0, 1.1), seg=14); ball(.026, jet, hd, (-.040, 0, .172), (1, 1, .9), seg=12)
    for z, w, m in ((.104, .0125, red), (.118, .0060, gold)): tube(ringpts(.036, .036, z, n=16, cx=-.026), w, m, hd, closed=True, seg=7)
    for y in (1, -1): tube([(-.054, y * .010, .108), (-.090, y * .022, .090), (-.120, y * .034, .050), (-.128, y * .040, .010)], [.008, .013, .013, .004], red, hd, seg=7); tube([(.008 + .015 * math.cos(a), y * .064, -.036 + .015 * math.sin(a)) for a in (2 * math.pi * k / 14 for k in range(14))], .0052, gold, hd, closed=True, seg=6)


def knob_turban(hd):
    """The King of Kalinga: a wound turban with a great round knot over the brow, as men wear it on the carvings of Bharhut and Sanchi, a gold band and a jewel. That he wore it is ours."""
    gold, red, cream, teal = mat('#f0b030', .3, .6), mat('#b0202a', .25), mat('#f6ead0', .8), mat('#1c5a78', .8)
    for z, r_, t, m in ((.050, .0190, .012, cream), (.074, .0195, -.014, teal), (.096, .0175, .010, cream)): tube([(-.008 + (.090 - (z - .04) * .25) * math.cos(a), (.079 - (z - .04) * .25) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / 30 for k in range(30))], r_, m, hd, closed=True, seg=8)
    ball(.074, cream, hd, (-.012, 0, .078), (1, .88, .62), seg=18); ball(.052, cream, hd, (.064, 0, .142), (.95, 1.05, 1), seg=16)
    for a in (-32, 0, 32): tube([(.064 + .050 * math.cos(g) * math.cos(R(a)), .055 * math.cos(g) * math.sin(R(a)) + .0 , .142 + .052 * math.sin(g)) for g in (math.pi * (k / 10 - .5) for k in range(11))], .0085, teal, hd, seg=7)
    tube([(-.008 + .102 * math.cos(a), .090 * math.sin(a), .040) for a in (2 * math.pi * k / 30 for k in range(30))], .0085, gold, hd, closed=True, seg=7); ball(.016, gold, hd, (.098, 0, .058), (.6, 1, 1.2), seg=10); ball(.0095, red, hd, (.108, 0, .058), seg=8)
    for y in (1, -1): ball(.0150, gold, hd, (.004, y * .070, -.038), (.8, .6, 1.1), seg=8)


def gold_belt(sp):
    """King Ugrasena: a gold belt as broad as a hand, with rows of studs, a big clasp in front and chains of beads hanging from it."""
    gold, red = mat('#f0b030', .3, .6), mat('#b0202a', .25); A = range(0, 360, 10); Z = (.004, .016, .040, .064, .076); v = [tuple(on(a, z, q)) for z, q in zip(Z, (.016, .024, .025, .024, .016)) for a in A]; n = len(A)
    mesh(v, [(r_ * n + k, r_ * n + (k + 1) % n, r_ * n + n + (k + 1) % n, r_ * n + n + k) for r_ in range(4) for k in range(n)], mat('#d89a24', .35, .55), sp)
    for z in (.008, .072): tube([on(a, z, .026) for a in A], .0075, gold, sp, closed=True, seg=6)
    for a in range(20, 341, 20): ball(.0105, red if a % 40 else gold, sp, on(a, .040, .028), seg=7)
    ball(.034, gold, sp, on(0, .040, .028), (.45, 1.15, 1), seg=14); ball(.017, red, sp, on(0, .040, .042), (.5, 1, 1), seg=10)


def broad_collar(sp, cols, rows=3):
    """Broad strings of large beads on the breast, one below the other."""
    for k in range(rows): dp = .020 + .026 * k; beads([on(a, .272 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .022) for a in range(-126, 127, 11)], .0115 + .0012 * k, cols[k % len(cols):] + cols[:k % len(cols)], sp, .018)


def armlets(J, up=True):
    """Two broad gold rings on each upper arm, three on each wrist."""
    gold = mat('#f0b030', .3, .6)
    for sd in 'LR': [tube(ringpts(r_, r_ - .001, z, n=16), .0080, gold, J['el' + sd], closed=True, seg=6) for z, r_ in ((-.116, .0285), (-.138, .0270), (-.160, .0260))]


def wound_turban(hd, cloth, stripe, high=.0):
    """A big turban of the south: four slanting turns with a gold stripe, a knot at the side, a jewel over the brow."""
    cl, st, gold, red = mat(cloth, .85), mat(stripe, .8), mat('#f0b030', .3, .6), mat('#b0202a', .25); n = 32; ball(.076, cl, hd, (-.010, 0, .078), (1, .90, .72), seg=18)
    for z, r_, t, m in ((.046, .0215, .013, cl), (.068, .0235, -.016, cl), (.090, .0205, .015, cl)):
        p = lambda e=0, w=0: [(-.008 + (.096 + e - (z - .04) * .22) * math.cos(a), (.085 + e - (z - .04) * .22) * math.sin(a), z + w + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))]; tube(p(), r_, m, hd, closed=True, seg=8); tube(p(r_ * .92, .007), .0042, st, hd, closed=True, seg=5)
    ball(.044, cl, hd, (-.060, .072, .086), (1, .9, .9), seg=14); tube([(-.076, .080, .090), (-.104, .092, .050), (-.112, .098, -.010), (-.108, .102, -.070)], [.012, .020, .021, .007], cl, hd, seg=8); ball(.017, gold, hd, (.104, 0, .072), (.55, 1, 1.25), seg=10); ball(.010, red, hd, (.112, 0, .072), (.6, 1, 1.2), seg=8)
    for y in (1, -1): ball(.0150, gold, hd, (.004, y * .068, -.036), (.8, .6, 1.1), seg=8)


def knot_crown(hd):
    """King Nilaraja: the headdress of the carvings of Amaravati and Nagarjunakonda, shape only: the long hair drawn up into a great knot high at the left front, a cloth of white
    and blue wound round the head and once round the knot, a gold thread beside it, a jewel over the brow. Heavy earrings. No hair hangs down."""
    jet, jet2, gold, red, cream, blue, pearl = mat('#1d1512', .7), mat('#4a382e', .5), mat('#f0b030', .3, .6), mat('#b0202a', .25), mat('#f6ead0', .8), mat('#2f5cc4', .8), mat('#fdf8ea', .3)
    ball(.077, jet, hd, (-.010, 0, .046), (1, .92, .86), seg=22)
    for z, r_, t, m in ((.046, .0190, .016, cream), (.071, .0185, .022, blue), (.093, .0165, .026, cream)): tube([(-.008 + (.088 - (z - .04) * .30) * math.cos(a), (.078 - (z - .04) * .30) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / 30 for k in range(30))], r_, m, hd, closed=True, seg=8)
    n = Vector((.42, .50, .76)).normalized(); c = Vector((.030, .034, .112)); u = n.cross(Vector((0, 0, 1))).normalized(); w = n.cross(u); q = n.to_track_quat('Z', 'Y').to_euler()
    ball(.066, cream, hd, (-.014, -.004, .084), (1.02, .92, .62), seg=20); tube([(-.082, -.010, .070), (-.050, -.012, .114), (-.004, -.004, .128), (.030, .010, .124)], [.010, .014, .014, .010], blue, hd, seg=8)      # the cloth covers the head behind the knot
    g = joint(hd, tuple(c)); g.rotation_euler = q      # everything on the knot is built along its own axis
    ball(.060, jet, g, (0, 0, .046), (1.10, 1.10, .92), seg=20)
    for k in range(9): a = R(k * 40); tube([(.0655 * math.cos(b) * math.cos(a + b * .55), .0655 * math.cos(b) * math.sin(a + b * .55), .046 + .0545 * math.sin(b)) for b in (-.5 + 1.95 * i / 9 for i in range(10))], .0052, jet2, g, seg=5)      # strands wound up to the top
    tube(ringpts(.049, .049, .008, n=22), .0165, cream, g, closed=True, seg=8); tube(ringpts(.0665, .0665, .046, .020, n=26), .0095, blue, g, closed=True, seg=7); tube(ringpts(.0575, .0575, .070, .020, n=26), .0050, gold, g, closed=True, seg=6)
    ball(.0135, gold, g, (0, 0, .102), seg=10)
    beads([(-.006 + .106 * math.cos(a), .095 * math.sin(a), .034 + .014 * math.sin(a)) for a in (2 * math.pi * k / 40 for k in range(41))], .0075, ('#ffd977', '#fdf8ea'), hd, .017)
    loft([(0, .005, .016), (.024, .007, .023), (.052, .005, .013), (.074, .002, .002)], gold, hd, loc=(.100, 0, .030), rot=(0, -6, 0), sub=3, seg=12); ball(.0125, red, hd, (.108, 0, .056), (.6, 1, 1.25), seg=10)
    for y in (1, -1): ball(.0190, gold, hd, (.004, y * .072, -.040), (.75, .6, 1.2), seg=10); ball(.0085, pearl, hd, (.004, y * .076, -.066), seg=8)


def bead_strings(sp):
    """King Nilaraja: three separate strings of beads, the skin showing between them; the longest carries a gold drop."""
    for z0, z1, r, cols in ((.268, .236, .0095, ('#fdf8ea',)), (.264, .178, .0098, (GLD, GLD, '#b0202a')), (.258, .112, .0095, ('#fdf8ea', '#2456c0'))):
        beads([on(a, z0 - (z0 - z1) * ((1 + math.cos(R(a) * 1.0)) / 2) ** 2.2 if abs(a) < 180 else z0, .015) for a in range(-150, 151, 10)], r, cols, sp, .0175)
    gold = mat('#f0b030', .3, .6); ball(.0175, gold, sp, on(0, .092, .017), (.55, 1, 1.3), seg=10); ball(.0085, mat('#b0202a', .25), sp, on(0, .092, .028), (.6, 1, 1.2), seg=8)


def shoulder_cloth(sp, pel):
    """King Nilaraja: a light white cloth with a blue and gold edge over the left shoulder; one end hangs before the breast at the side, the other down the back."""
    pat = lambda x, d: C('#2f5cc4') if x < .12 or x > .88 else C(GLD) if x < .19 or x > .81 else C('#f6efdc')
    pe.ribbon([on(a, z, g) for a, z, g in ((52, -.020, .034), (50, .050, .028), (52, .120, .022), (60, .190, .018), (76, .246, .018), (98, .268, .018), (124, .244, .022), (142, .180, .026), (150, .100, .030), (154, .020, .036), (156, -.050, .044))], .088, pat, sp, .013, 3, nx=17)


def pallava_crown(hd):
    """Prince Vishnugopa: the tall narrow crown of the Pallava carvings: a high drum that hardly narrows, bands of stones, a rounded top."""
    gold, red, blue, pearl, jet = mat('#f0b030', .3, .6), mat('#b0202a', .25), mat('#2456c0', .2), mat('#fdf8ea', .3), mat('#15100e', .8)
    loft([(.028, .080, .069, -.006), (.060, .080, .070, -.007), (.075, .066, .058, -.008), (.200, .056, .050, -.014), (.262, .052, .046, -.017), (.290, .038, .034, -.018), (.304, .012, .011, -.019)], gold, hd, sub=3, seg=26)
    for z, q in ((.040, .087), (.066, .084), (.128, .067), (.192, .063), (.256, .060)): tube(ringpts(q, q * .88, z, n=28, cx=-.007 - (z - .04) * .045), .0075, gold, hd, closed=True, seg=7)
    for z, q in ((.053, .088), (.224, .061)): beads([(-.008 - (z - .04) * .045 + q * math.cos(a), q * .88 * math.sin(a), z) for a in (2 * math.pi * k / 30 for k in range(31))], .0068, ('#fdf8ea',), hd, .015)
    for i, (z, q) in enumerate(((.097, .068), (.160, .063))): [ball(.0115, (red, blue)[(k + i) % 2], hd, (-.010 + q * math.cos(R(k * 36)), q * .88 * math.sin(R(k * 36)), z), (.8, .8, 1.25), seg=8) for k in range(10)]
    loft([(0, .005, .018), (.036, .007, .026), (.078, .005, .015), (.112, .002, .002)], gold, hd, loc=(.080, 0, .046), rot=(0, -4, 0), sub=3, seg=12); ball(.0135, red, hd, (.089, 0, .082), (.6, 1, 1.3), seg=10); ball(.014, gold, hd, (-.019, 0, .312), seg=10)
    for y in (1, -1): ball(.0185, gold, hd, (.004, y * .070, -.036), (.7, .6, 1.2), seg=10); tube([(-.030, y * .064, .020), (-.050, y * .070, -.030), (-.056, y * .074, -.085)], [.016, .017, .010], jet, hd, seg=8)


def forest_hair(hd):
    """The old king of the Long Valley: white hair in a knot with a green band, a brown and white hawk's feather, yellow flowers, a big white moustache."""
    white, green, gold = mat('#e9e4d8', .8), mat('#4f6b2a', .8), mat('#f0b030', .3, .6); ball(.079, white, hd, (-.012, 0, .040), (1.02, .92, .80), seg=20); ball(.044, white, hd, (-.092, 0, .076), (1, 1.05, 1), seg=14)      # the knot sits at the back of the head: on top of it the white hair looked like a pointed hat
    for k in range(-4, 5): a = R(180 + k * 22); [ball(.0215 - .002 * j, white, hd, ((.074 + .008 * j) * math.cos(a) - .006, (.068 + .008 * j) * math.sin(a), .010 - .032 * j), (1, 1, 1.15), seg=9) for j in range(3)]
    tube([(-.066, .038 * math.cos(a), .072 + .036 * math.sin(a)) for a in (2 * math.pi * k / 16 for k in range(16))], .0115, green, hd, closed=True, seg=7); tube(ringpts(.090, .080, .050, .008, n=30, cx=-.006), .0125, green, hd, closed=True, seg=7)
    for k in range(-3, 4): a = R(k * 24); ball(.0165 if k % 2 else .0195, mat(('#f2b11e', '#e2701a')[k % 2], .8), hd, (-.006 + .100 * math.cos(a), .090 * math.sin(a), .054 + .008 * math.cos(a)), (.8, 1, 1), seg=9)
    q = [tuple(p) for p in spline([(-.030, .076, .060), (-.060, .098, .130), (-.108, .116, .190), (-.170, .128, .232)], 4)]; tube(q, [.004, .010, .015, .018, .020, .021, .021, .020, .018, .015, .011, .007, .003], mat('#fdf8ea', .8), hd, seg=8); tube(q[8:], [.0215, .0195, .0165, .0085, .0040][:len(q[8:])], mat('#4a2412', .8), hd, seg=8)
    for y in (1, -1): tube([tuple(p) for p in spline([(.0715, y * .002, -.0245), (.0710, y * .022, -.0320), (.0630, y * .044, -.0400), (.0540, y * .060, -.0560), (.0520, y * .062, -.0740)], 4)], [.0100 + .0030 * math.sin(math.pi * k / 16) - .0085 * (k / 16) ** 2 for k in range(17)], mat('#f6f2e8', .7), hd, seg=8); tube([(.0650, y * .010, .0245), (.0640, y * .024, .0285), (.0570, y * .037, .0215)], [.0040, .0055, .0030], white, hd, seg=6); tube([(.010 + .017 * math.cos(a), y * .072, -.036 + .017 * math.sin(a)) for a in (2 * math.pi * k / 14 for k in range(14))], .0058, gold, hd, closed=True, seg=6)


def flower_rope(b):
    """The old king's elephant wears no gold on trunk or tusks: thick ropes of marigolds and leaves lie round its neck."""
    m = [mat(c, .85) for c in ('#f2a71c', '#e2641a', '#4f7a2a')]; 
    for x, t, r_, n in ((.50, .30, .050, 58), (.40, .34, .040, 72)):
        for k, p in enumerate(b.around(x, t, 0, None, r_ + .004, n=n)): b.gear.append(ball(r_ if k % 3 < 2 else r_ * .85, m[(k // 2) % 2 if k % 3 < 2 else 2], b.tr, tuple(p), (1, 1, .9), seg=8))


def circlet(hd):
    """King Achyuta: a gold band with five upright leaves in front, below the knot of hair."""
    gold, red = mat('#f0b030', .3, .6), mat('#b0202a', .25); tube(ringpts(.088, .077, .050, .008, n=30, cx=-.004), .0115, gold, hd, closed=True, seg=7)
    for k in range(-2, 3): g = R(k * 26); h = .078 - .012 * abs(k); loft([(0, .006, .016), (h * .5, .006, .018), (h, .002, .002)], gold, hd, loc=(.089 * math.cos(g) - .004, .078 * math.sin(g), .054 + .008 * math.cos(g)), rot=(0, 0, k * 26), sub=3, seg=10); ball(.0085, red, hd, (.097 * math.cos(g) - .004, .086 * math.sin(g), .078), seg=7)


def bharhut_turban(hd, cloth, stripe, k=1., rich=False):
    """The turban of the oldest Indian carvings: a scarf wound low round the head, crossed over the crown, its ends rolled into a ball that stands over the brow. rich: gold, pearls and a jewel."""
    cl, st, gold, red = mat(cloth, .85), mat(stripe, .7), mat('#f0b030', .3, .6), mat('#b0202a', .25); n = 30; ball(.073, cl, hd, (-.012, 0, .062), (1.02, .90, .70), seg=18)
    for z, r_, t, m in ((.040, .0165, .012, cl), (.062, .0175, -.014, cl), (.083, .0150, .012, cl)):
        w = lambda e=0, d=0: [(-.008 + (.082 + e - (z - .04) * .30) * math.cos(a), (.073 + e - (z - .04) * .30) * math.sin(a), z + d + t * math.sin(a) + .008 * math.cos(a)) for a in (2 * math.pi * j / n for j in range(n))]; tube(w(), r_, m, hd, closed=True, seg=8); tube(w(r_ * .92, .006), .0034, st, hd, closed=True, seg=5)
    for y in (1, -1): tube([(-.082, y * .030, .060), (-.040, y * .034, .108), (.014, y * .020, .118), (.052, y * .006, .106)], [.010, .016, .016, .010], cl, hd, seg=8)
    c = (.050, .012, .092 + .024 * k); R_ = .042 * k; ball(R_, cl, hd, c, (.95, 1.15, .92), seg=16); tube([(c[0] - R_ * .3 + R_ * .95 * math.cos(q), c[1] + R_ * 1.12 * math.sin(q), c[2] - R_ * .62) for q in (2 * math.pi * j / 18 for j in range(18))], .0105 * k, cl, hd, closed=True, seg=7)      # the ball sits in a roll of the same cloth
    for a in (-40, 0, 40): tube([(c[0] + R_ * 1.02 * math.cos(g) * math.cos(R(a)), c[1] + R_ * 1.06 * math.cos(g) * math.sin(R(a)), c[2] + R_ * .95 * math.sin(g)) for g in (math.pi * (j / 10 - .5) for j in range(11))], .0050 * k, st, hd, seg=6)
    if rich:
        tube([(-.008 + .097 * math.cos(a), .087 * math.sin(a), .036 + .008 * math.cos(a)) for a in (2 * math.pi * j / n for j in range(n))], .0080, gold, hd, closed=True, seg=7); beads([(-.008 + .101 * math.cos(a), .091 * math.sin(a), .052 + .008 * math.cos(a)) for a in (2 * math.pi * j / 40 for j in range(41))], .0068, ('#fdf8ea',), hd, .016)
        tube(ringpts(R_ * .86, R_ * .92, c[2] - R_ * .62, n=20, cx=c[0], cy=c[1]), .0085, gold, hd, closed=True, seg=7); ball(.0165, gold, hd, (.098, 0, .058), (.6, 1, 1.2), seg=10); ball(.0098, red, hd, (.108, 0, .058), seg=8); ball(.0120, gold, hd, (c[0], c[1], c[2] + R_ + .006), seg=8)


def upper_cloth(sp, field, rim):
    """The second piece of cotton: over the left shoulder, one end before the breast, the other down the back."""
    pat = lambda x, d: C(rim) if x < .12 or x > .88 else C(field)
    pe.ribbon([on(a, z, g) for a, z, g in ((50, -.020, .034), (48, .050, .028), (50, .120, .022), (58, .190, .018), (76, .246, .018), (98, .268, .018), (124, .244, .022), (142, .180, .026), (150, .100, .030), (154, .020, .036), (156, -.050, .044))], .092, pat, sp, .013, 3, nx=17)


def bare_headed(hd):
    """Takes off the common wrap in the owner's colour that everybody without a hat of his own wears."""
    cloth = (mat(TEAM, .8), mat('#9c009c', .9), mat(GLD, .7))
    for o in list(hd.children):
        if o.type == 'MESH' and o.data.materials and len(o.data.vertices):
            m = sum((o.matrix_basis @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
            if (o.data.materials[0] in cloth and m.z > .02) or (o.data.color_attributes and m.x < -.066): bpy.data.objects.remove(o)


def king_band(hd):
    """King Seleucus: short curls, brown going grey, bound with the plain white band of a Greek king, its two ends hanging behind."""
    hair, grey, white = mat('#4a2e1a', .75), mat('#5e4838', .75), mat('#fdf8ea', .8); ball(.077, hair, hd, (-.012, 0, .052), (1.03, .92, .92), seg=20)
    for k in range(18):      # locks round the head, higher over the brow
        a = 2 * math.pi * k / 18; f = max(0, math.cos(a)); ball(.0195, grey if abs(math.sin(a)) > .85 or k % 7 == 3 else hair, hd, (-.008 + .070 * math.cos(a), .062 * math.sin(a), .040 + .026 * f - .034 * max(0, -math.cos(a))), (1, 1, 1.1), seg=9)
    for z, q, m in ((.094, .054, 13), (.110, .032, 8), (.119, .010, 3)):
        for k in range(m): a = 2 * math.pi * (k + .4) / m; ball(.0165, hair if k % 4 else grey, hd, (-.012 + q * math.cos(a), q * .9 * math.sin(a), z), (1.15, 1.15, .8), seg=9)
    for k in range(-3, 4): a = R(180 + 20 * k); ball(.0190, hair, hd, (.066 * math.cos(a), .058 * math.sin(a), -.030), (1, 1, 1.2), seg=8)
    tube([(-.008 + .084 * math.cos(a), .075 * math.sin(a), .066 + .012 * math.cos(a)) for a in (2 * math.pi * k / 30 for k in range(30))], .0092, white, hd, closed=True, seg=7)
    for y in (1, -1): tube([(-.092, y * .006, .054), (-.108, y * .018, .010), (-.112, y * .026, -.050), (-.122, y * .034, -.100)], [.008, .0085, .0095, .0100], white, hd, seg=6)


def greek_cloak(sp, cloth):
    """A wool cloak pinned on the right shoulder, falling down the back."""
    dyed([(.272, .020, .070, -.050), (.225, .022, .118, -.088), (.10, .024, .138, -.118), (-.06, .026, .160, -.150), (-.22, .028, .185, -.180)], edged(cloth, (.016, GLD), (.010, cloth), (.006, GLD)), sp, n=7, amp=.16, dark=.5, seg=60)
    tube([on(a, z, .026) for a, z in ((-120, .245), (-70, .262), (-30, .235), (20, .238), (70, .262), (120, .245))], .018, mat(cloth, .85), sp); ball(.018, mat('#f0b030', .3, .6), sp, on(-42, .238, .040), (.7, 1, 1), seg=10)


_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd); gold = mat('#f0b030', .3, .6)
    if role == 'porusking': high_crown(hd)
    if role == 'mansinghking': court_turban(hd)
    if role in ('harshaking', 'nagasena'): beaded_cap(hd)
    if role == 'bhuvanaikaking': tall_crown(hd)
    if role == 'ganapatiking': high_crown(hd, False)
    if role == 'kalingakingking': knob_turban(hd)
    if role == 'princeking': high_crown(hd, False)
    if role == 'achyutaking': topknot(hd, '#4a3f8a'); circlet(hd)
    if role == 'nagasena': J['after'] = gu.lance_flag
    if role == 'ugrasena': wound_turban(hd, '#e0a11c', '#7e1c2e'); gold_belt(sp); armlets(J); broad_collar(sp, (GLD, '#fdf8ea'), 2)
    if role == 'nilarajaking': knot_crown(hd); armlets(J); bead_strings(sp); shoulder_cloth(sp, pel); J['tall'] = 1.12
    if role == 'hastivarmanking': wound_turban(hd, '#8e1f16', '#f0b83c'); big_moustache(hd); armlets(J); broad_collar(sp, (GLD, '#b0202a'), 3); J['tall'] = 1.10
    if role == 'vishnugopaking': pallava_crown(hd); armlets(J); J['tall'] = 1.06
    if role == 'valleykingking': forest_hair(hd); armlets(J); broad_collar(sp, ('#b3341c', '#f0d99a', '#2f6b4a'), 3); J['tall'] = 1.06
    if role == 'chandraguptakingking':
        bare_headed(hd); bharhut_turban(hd, '#fbf6ea', '#d8a02c', 1.35, True); armlets(J); broad_collar(sp, (GLD, '#fdf8ea', '#b0202a'), 3); upper_cloth(sp, '#f8f2e2', '#6e1a2c'); J['tall'] = 1.10
        for y in (1, -1): ball(.0205, gold, hd, (.004, y * .072, -.038), (.7, .6, 1.2), seg=10)
    if role == 'bhaddasalaking': bare_headed(hd); bharhut_turban(hd, '#3f5a2a', '#e0b45a', 1.25); big_moustache(hd); gold_belt(sp); J['tall'] = 1.10
    if role in PLUME: tube([(.060, .006, .100), (.062, .006, .150), (.046, .006, .200), (.008, .006, .236), (-.040, .006, .240)], [.007, .017, .024, .021, .005], mat(PLUME[role], .7), hd, seg=9); ball(.018, gold, hd, (.070, .006, .098), seg=10)
    if role == 'ismailadilking': vi.bare(hd); vi.deccan_turban(hd, '#ead9b0', '#d39a2e', bold=.0072, plume='#f6efdf'); vi.sash(pel, '#b3241c'); J['tall'] = 1.08
    if role not in KIN and role != 'samrathemuking': return
    if role in ka.LORDS:      # a lord of the Kakatiya kingdom: his own colours on waist, shoulder and head
        c, head, stripe, _, lance = ka.LORDS[role]; armlets(J); broad_collar(sp, (GLD, '#fdf8ea'), 2); upper_cloth(sp, c, '#f0c25c'); big_moustache(hd) if GEAR[role]['tache'] == 'up' else None
        if role == 'ambadeva': topknot(hd, head)      # young: no head cloth yet, the hair bound up
        else: wound_turban(hd, head, stripe)
        if role == 'prasaditya': tube([(.060, .006, .110), (.068, .006, .190), (.052, .006, .270), (.006, .006, .322), (-.052, .006, .320), (-.098, .006, .270)], [.008, .021, .031, .031, .023, .005], mat('#fdf8ea', .7), hd, seg=9); ball(.018, mat('#f0b030', .3, .6), hd, (.070, .006, .106), seg=10)      # each lord has one thing of his own besides his colours: a tall white plume
        if role == 'mallikarjuna': ka.sash(pel, '#f4ecd8', stripe)      # a broad pale sash (and a shorter, stockier horse, below)
        if role == 'jannigadeva':      # a bow slung on his back beside the quiver
            q = [(-.122, -.105, -.070), (-.158, -.040, .090), (-.156, .040, .230), (-.118, .105, .360)]; tube(q, [.007, .012, .012, .007], mat('#7a4a22', .6), sp, seg=7); tube([q[0], q[-1]], .0035, mat('#e6d6ae', .8), sp, seg=5)
        if lance:
            if role == 'gundayanayaka': s = joint(sp, (-.118, .006, .140)); s.rotation_euler = (0, R(-6), 0); dark_shield(s, .172)      # the round shield on the back is his alone
            J['after'] = gu.lance_flag
        else: J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .156)
    if role in si.KIN: si.dress(role, J, sp, pel, hd, ma, vi.sash)
    if role == 'jayasimha': ka.bare(hd); armlets(J); J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .150); ve.high_cap(hd, '#f4ead0', '#1f5a3a'); big_moustache(hd); upper_cloth(sp, '#d8981f', '#f4ead0'); broad_collar(sp, (GLD, '#1f8f5a'), 2)
    if role in ('saktivarman', 'satyashraya'):
        ka.bare(hd); armlets(J); J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .150)
        if role == 'saktivarman': ve.hair_band(hd); upper_cloth(sp, '#f6efdf', '#2f7a6a')
        else: ve.high_cap(hd); big_moustache(hd); upper_cloth(sp, '#e6d6ae', '#f0c25c'); broad_collar(sp, (GLD, '#b0202a'), 2)
    if role == 'bhimaking': wound_turban(hd, ve.NIGHT, '#f0b83c'); big_moustache(hd); broad_collar(sp, (GLD, '#e6d6ae'), 2); J['tall'] = 1.08
    if role in ('hunaarcher', 'hunalancer', 'hunarider'): ka.bare(hd); gp.long_head(hd)
    if role in ('hunaroyal', 'hunachief'): ka.bare(hd); gp.long_head(hd, '#f0b030', True)
    if role == 'hunaroyal': s = joint(sp, (-.118, .006, .140)); s.rotation_euler = (0, R(-6), 0); dark_shield(s, .150); J['after'] = gu.lance_flag
    if role in ('toramana', 'mihirakula'):
        ka.bare(hd); gp.long_head(hd, '#f0b030', True); J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .152)
        if role == 'toramana': gp.gold_crown(hd)
    if role in ('prakashadharma', 'yashodharman', 'alliedking'):
        J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .152); big_moustache(hd)
        if role == 'prakashadharma': ka.bare(hd); wound_turban(hd, '#2f6b4a', '#f0b83c'); armlets(J); upper_cloth(sp, '#2f6b4a', '#f0c25c')
        elif role == 'yashodharman': ka.bare(hd); wound_turban(hd, '#fbf6ea', '#c8641e'); tube([(.060, .006, .110), (.068, .006, .180), (.050, .006, .250), (.006, .006, .296), (-.050, .006, .290)], [.008, .020, .029, .028, .006], mat('#c8641e', .7), hd, seg=9); ball(.018, mat('#f0b030', .3, .6), hd, (.070, .006, .106), seg=10)
        else: ka.bare(hd); wound_turban(hd, '#d8a02c', '#8a2a1c')
    if role == 'sidhoji': big_moustache(hd); J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .152); vi.sash(pel, '#b3241c')
    if role == 'skandaprince': ka.bare(hd); ve.hair_band(hd); J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .150)
    if role == 'skandagupta': beaded_cap(hd); J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .156)
    if role == 'enemychief': J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .150)
    if role == 'mahipala': ka.bare(hd); rj.leaf_crown(hd); big_moustache(hd); armlets(J); upper_cloth(sp, '#e8861c', '#f0c25c'); J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .152)
    if role == 'indrarathaking': wound_turban(hd, '#2f6b3a', '#f0b83c'); big_moustache(hd); broad_collar(sp, (GLD, '#1f8f5a'), 3); armlets(J)
    if role == 'oldrani': ka.rani(J, sp, pel, hd, '#e8e4dc')      # the same king's dress, the hair white
    if role == 'ranimessenger': ka.letter_tube(sp)
    if role == 'mahadevaking': wound_turban(hd, '#7a1a22', '#f0b83c'); big_moustache(hd); broad_collar(sp, (GLD, '#b0202a'), 3); armlets(J); J['tall'] = 1.06
    if role == 'rudrama': ka.rani(J, sp, pel, hd)      # no shield: the stone at Bollikunta shows none
    if role == 'krishnadevaraya': vi.emperor(J, sp, pel, hd, big_moustache)
    if role == 'mahmudbahmani': vi.bare(hd); vi.sultan_turban(hd); vi.sash(pel, TURQ)
    if role == 'yusufadil': vi.bare(hd); vi.deccan_turban(hd, '#e6d5ae', '#b79d6a'); vi.sash(pel, '#a3201c')
    if role in LOW: J['tall'] = LOW[role]
    if role == 'pratap':
        wound_helmet(hd, FIRE, '#ffd977'); big_moustache(hd); pearl = mat('#fdf8ea', .3)
        for y in (1, -1): ball(.0105, pearl, hd, (.012, y * .068, -.036), seg=8)
        stripes = lambda u, d: C('#f3c65c') if (d / .034) % 1 < .30 else C('#fff0c0') if (d / .034) % 1 < .36 else C(RED_)
        dyed([(.150, .094, .114), (.085, .099, .122), (.030, .106, .130), (.000, .108, .132)], stripes, pel, n=5, amp=.012, dark=.2, seg=72)      # the broad sash
        for k, z in enumerate((.118, .150, .182, .214, .240)): w = (30, 36, 40, 38, 30)[k]; tube([on(a, z, .013) for a in range(-w, w + 1, 6)], .0062, mat('#dcb765', .5, .3), sp, seg=6); [ball(.0085, mat('#dcb765', .5, .3), sp, on(a, z, .014), seg=6) for a in (-w, w)]      # gold bars across the breast
        for z in (.112, .134, .166, .198, .226): ball(.0095, pearl, sp, on(0, z, .021), (.7, 1, 1), seg=8)
        for dp, r, k in ((.018, .0085, (GLD,)), (.036, .0080, ('#fdf8ea', GLD))): beads([on(a, .272 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .020) for a in range(-130, 131, 16)], r, k, sp, .015)      # collar of gold, a string of pearls
        for sd in 'LR':
            dyed([(-.142, .0275, .0265), (-.170, .0290, .0275)], CREAM_, J['el' + sd], n=4, amp=.04, dark=.3, seg=24); tube(ringpts(.0275, .0265, -.140, n=14), .0045, gold, J['el' + sd], closed=True, seg=5)      # white cuffs
            kn = J['kn' + sd]; dyed([(.000, .0480, .0460), (-.080, .0440, .0420), (-.160, .0375, .0350), (-.222, .0350, .0325)], '#34323a', kn, n=5, amp=.05, dark=.45, seg=36)      # dark trousers
            dyed([(.040, .050, .050), (-.020, .060, .058), (-.075, .068, .064)], skirts, kn, n=7, amp=.09, dark=.45, seg=72)      # the coat falls over the knee
        s = joint(sp, (-.112, .006, .140)); s.rotation_euler = (0, R(-6), 0); dark_shield(s, .185)
        g = J['scabbard'] = joint(pel, (.050, .132, .010)); g.rotation_euler = (0, R(-32), R(6)); q = gu._curve(-.02, .50, -1); tube([tuple(p) for p in q], [.0195] * 11 + [.016, .010], mat(RED_, .5), g, seg=8)
        for t in (0, 3, 6, 11): ball(.0235, gold, g, q[t], (.6, .85, 1), seg=8)
        J['hilt'] = gu._hilt(joint(g, (.035, 0, 0)), True); J['after'] = gu.side_arms
    if role in ('samudragupta', 'pulakeshin', 'hammira'): J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .158)
    if role == 'samudragupta': beaded_cap(hd)
    if role == 'chandragupta': bare_headed(hd)
    if role == 'chandragupta':      # plain: two pieces of white cotton, rings of ivory in the ears, a string of clay beads
        bharhut_turban(hd, '#fbf6ea', '#b3341c'); upper_cloth(sp, '#f8f2e2', '#b3341c'); beads([on(a, .266 - .050 * ((1 + math.cos(R(a))) / 2) ** 1.8, .018) for a in range(-140, 141, 12)], .0085, ('#8a3a1c', '#e9dcc0'), sp, .017)
        for y in (1, -1): tube([(.004 + .020 * math.cos(a), y * .068, -.038 + .020 * math.sin(a)) for a in (2 * math.pi * k / 16 for k in range(16))], .0062, mat('#fdf8ea', .4), hd, closed=True, seg=6)
    if role == 'seleucus': bare_headed(hd); king_band(hd); greek_cloak(sp, '#52102a')
    if role == 'pulakeshin':
        tall_crown(hd)
        for sd in 'LR': [tube(ringpts(r_, r_ - .001, z, n=16), .0075, gold, J['el' + sd], closed=True, seg=6) for z, r_ in ((-.120, .0275), (-.142, .0262), (-.164, .0255))]
    if role == 'hammira':      # the red shawl over his left shoulder, its end flying behind
        topknot(hd); big_moustache(hd); path = [on(a, z, .018) for a, z in ((-58, .032), (-26, .080), (10, .135), (40, .195), (66, .240), (92, .262), (122, .235), (152, .175), (185, .110), (222, .055), (262, .020))]
        pe.ribbon(path, .086, lambda x, d: C(GLD) if x < .10 or x > .90 else C('#c42a1e'), sp, .013, 3, closed=True, nx=15); dyed([(.262, .014, .050, -.060, .060), (.180, .015, .066, -.112, .070), (.040, .014, .078, -.150, .080), (-.120, .013, .090, -.190, .090)], edged('#c42a1e', (.014, GLD), (.010, '#c42a1e'), (.006, GLD)), sp, n=4, amp=.16, dark=.5, seg=40)
    if role == 'akbar': breastplate(sp); J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .150)
    if role == 'akbar':      # a small crest: a jewel, a short upright white feather with pearls at its foot
        ball(.017, gold, hd, (.078, 0, .092), (.6, 1, 1.3), seg=10); ball(.010, mat('#b0202a', .25), hd, (.088, 0, .092), (.6, 1, 1.2), seg=8); tube([(.072, 0, .108), (.074, 0, .150), (.062, 0, .188), (.040, 0, .206)], [.006, .015, .016, .004], mat('#16161c', .7), hd, seg=8); [ball(.0085, mat('#fdf8ea', .3), hd, (.074, y * .017, .110), seg=7) for y in (1, -1)]
    if role in ('bairamkhan', 'daudkhan'): s = joint(sp, (-.118, .006, .140)); s.rotation_euler = (0, R(-6), 0); dark_shield(s, .150)
    if role in ('duda', 'bhoj'): [ball(.0115, mat('#fdf8ea', .3), hd, (.008, y * .070, -.038), seg=8) for y in (1, -1)]
    if role == 'aliquli':      # the case for his bow at the left hip, the end of the bow looking out
        g = joint(pel, (-.010, .138, -.010)); g.rotation_euler = (0, R(28), R(4)); loft([(.10, .040, .017), (.02, .046, .020), (-.10, .038, .018), (-.20, .026, .014), (-.25, .010, .008)], mat('#8e1f16', .6), g, sub=3, seg=14); tube(ringpts(.041, .018, .098, n=18), .0065, gold, g, closed=True, seg=6); tube([(.000, 0, .09), (.020, 0, .17), (.012, 0, .25), (-.026, 0, .30), (-.050, 0, .285)], [.011, .012, .010, .008, .005], mat('#c8842a', .5), g, seg=7)
    if role == 'hambirrao': big_moustache(hd)
    if role in ARMSHIELD: J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .156)
    if role == 'virama': topknot(hd, '#2f5a3a')
    if role == 'udal':      # young and first in every charge: a cock's tail of white feathers on the turban
        for k in range(-2, 3): q = spline([(.040, .010 * k, .120), (.026, .022 * k, .190), (-.020, .036 * k, .235), (-.070, .046 * k, .222)], 4); tube([tuple(p) for p in q], [.004 + .010 * math.sin(math.pi * (j / 12) ** .7) for j in range(13)], mat('#fdf8ea', .7), hd, seg=7)
    if role in WOUND:
        cloth_, plume = WOUND[role]; w = mat(cloth_, .85); g_ = mat(GLD, .5, .3); n = 30
        for z, r_, t in ((.046, .0165, .010), (.066, .0170, -.012), (.084, .0150, .010)): tube([(-.006 + (.086 - (z - .04) * .22) * math.cos(a), (.074 - (z - .04) * .22) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], r_, w, hd, closed=True, seg=8)
        tube([(-.006 + .099 * math.cos(a), .087 * math.sin(a), .058 - .010 * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], .0045, g_, hd, closed=True, seg=6)
        if plume:
            tube([(.058, 0, .096), (.056, 0, .150), (.036, 0, .205), (-.004, 0, .246), (-.052, 0, .256)], [.010, .021, .028, .026, .006], mat(plume, .7), hd, seg=9); ball(.019, gold, hd, (.066, 0, .094), seg=10)
        else: dyed([(.060, .010, .018, -.094, .014), (-.02, .009, .022, -.112, .018), (-.12, .008, .026, -.122, .020), (-.20, .007, .030, -.122, .020)], edged(cloth_, (.012, GLD), (.010, cloth_), (.006, GLD)), hd, n=3, amp=.12, dark=.45, seg=26)
        if role in ('hakimkhan', 'ulughkhan', 'mujahidbeg', 'nusratkhan'): s = joint(sp, (-.118, .006, .140)); s.rotation_euler = (0, R(-6), 0); dark_shield(s, .165); J['after'] = gu.side_arms if role == 'nusratkhan' else gu.lance_flag
        if role == 'nusratkhan':
            g = J['scabbard'] = joint(pel, (.050, .128, .010)); g.rotation_euler = (0, R(-32), R(6)); q = gu._curve(-.02, .43, -1); tube([tuple(p) for p in q], [.0165] * 12 + [.012], mat('#3a2018', .5), g, seg=7); [ball(.021, gold, g, q[t], (.7, .8, 1), seg=8) for t in (0, 11)]; J['hilt'] = gu._hilt(joint(g, (.035, 0, 0)), True)
    if role in BACK: s = joint(sp, (-.118, .006, .140)); s.rotation_euler = (0, R(-6), 0); dark_shield(s, .158); J['after'] = gu.lance_flag
    if role in SABRES and role != 'nusratkhan':      # a small dark shield on the back, a sabre at the belt
        role in ('bajirao', 'netaji', 'ranojishinde', 'prataprao') and big_moustache(hd); s = joint(sp, (-.118, .006, .140)); s.rotation_euler = (0, R(-6), 0); dark_shield(s, .150); J['after'] = gu.side_arms
        g = J['scabbard'] = joint(pel, (.050, .128, .010)); g.rotation_euler = (0, R(-32), R(6)); q = gu._curve(-.02, .43, -1); tube([tuple(p) for p in q], [.0165] * 12 + [.012], mat('#8e1f16', .5), g, seg=7); [ball(.021, gold, g, q[t], (.7, .8, 1), seg=8) for t in (0, 11)]; J['hilt'] = gu._hilt(joint(g, (.035, 0, 0)), True)
    if role == 'raibagan':      # a plait and earrings; she carries no weapon here
        jet = mat('#16110f', .6); q = spline([(-.070, 0, -.010), (-.112, .004, -.070), (-.128, .010, -.150), (-.132, .014, -.240)], 6); tube([tuple(p) for p in q], [.026 - .010 * (k / (len(q) - 1)) + .0045 * math.sin(k * 1.9) for k in range(len(q))], jet, hd, seg=8); [ball(.0125, gold, hd, (.004, y * .078, -.040), seg=8) for y in (1, -1)]
    if role == 'durgavatiking':      # a gold circlet with rubies round the helmet, a long plait down the back, large earrings
        jet, ruby = mat('#16110f', .6), mat('#b0202a', .25); tube([(-.008 + .087 * math.cos(a), .078 * math.sin(a), .060) for a in (2 * math.pi * k / 26 for k in range(26))], .0085, gold, hd, closed=True, seg=7); [ball(.0095, ruby, hd, (-.008 + .097 * math.cos(R(a)), .088 * math.sin(R(a)), .062), seg=8) for a in (-60, -30, 0, 30, 60)]
        q = spline([(-.070, 0, -.010), (-.112, .004, -.070), (-.128, .010, -.150), (-.132, .014, -.240)], 6); tube([tuple(p) for p in q], [.026 - .010 * (k / (len(q) - 1)) + .0045 * math.sin(k * 1.9) for k in range(len(q))], jet, hd, seg=8); ball(.020, gold, hd, (-.132, .014, -.250), seg=8)
        for y in (1, -1): ball(.0125, gold, hd, (.004, y * .078, -.040), seg=8); tube([(.040, y * .056, .034), (.030, y * .070, .000), (.006, y * .078, -.050)], [.010, .013, .007], jet, hd, seg=7)
    if role == 'muizz':
        w = mat('#ece2c8', .85); n = 28
        for z, r_, t in ((.044, .0145, .010), (.062, .0140, -.009)): tube([(-.006 + (.085 - (z - .04) * .3) * math.cos(a), (.072 - (z - .04) * .3) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], r_, w, hd, closed=True, seg=8)
        tube([(.058, 0, .096), (.056, 0, .150), (.036, 0, .205), (-.004, 0, .246), (-.052, 0, .256)], [.010, .021, .028, .026, .006], mat('#1a1a20', .7), hd, seg=9); ball(.019, gold, hd, (.066, 0, .094), seg=10)      # one black plume
        s = joint(sp, (-.118, .006, .140)); s.rotation_euler = (0, R(-6), 0); dark_shield(s, .165); J['after'] = gu.lance_flag
gu.dress = dress


# ------------------------------------------------------------------ elephants
def rings_of_gold(b, pointed=False):
    """Gilt bands on the trunk, a boss between them, long gilt sheaths on the tusks. pointed: blades at the ends of the sheaths."""
    gold, red = mat('#f0b030', .3, .6), mat('#b3241c', .6); out = b.gear.append
    for k in range(4):
        j = b.nose[k]; q = elephant.NR[k] * 1.03
        for z, r_, m in ((-.050, .013, gold), (-.080, .010, red), (-.110, .013, gold)): out(tube(ringpts(q, q * .98, z, n=24), r_, m, j, seg=6, closed=True))
        out(ball(.022, gold, j, (q + .004, 0, -.080), (.5, 1, 1), seg=10))
    for s in (1, -1):
        Y = lambda x: s * np.interp(x, [.18, .245, .345, .48, .62, .735], [.122, .142, .168, .180, .165, .130]); q = [Vector((x, Y(x), z)) for x, z in ((.40, -.452), (.52, -.482), (.62, -.465), (.70, -.420))]
        out(tube([tuple(p) for p in spline([tuple(p) for p in q], 4)], [.050 - .018 * k / 12 for k in range(13)], gold, b.skull, seg=12)); e = q[-1]
        if pointed: loft([(0, .026, .012), (.060, .030, .010), (.150, .020, .007), (.215, .002, .002)], mat('#dfe9ea', .3, .3), b.skull, loc=tuple(e), rot=(0, 52, s * -14), sub=3, seg=10)


def sunshade(h=1.45, r=.40, a='madder', b='madder', top=True):
    """A king's sunshade in two storeys, in panels between gold ribs, with a gold fringe."""
    from horse import DYE as D, Kit, CLOTH, METAL
    j = joint(); K, B = Kit(), Kit(); n = 48; D = {**D, **{k: np.r_[D[k][:3] * .55, D[k][3:]] for k in ('madder', 'teal', 'gold', 'leaf', 'turmeric')}}      # under the open sky the cloth would else look like plastic
    for z, r_ in ((h, r), (h + .17, r * .62)) if top else ((h, r),):
        rows, cols = [], []
        for q in np.linspace(0, 1, 11): rows.append([Vector((r_ * q * math.cos(g), r_ * q * math.sin(g), z - .17 * q ** 1.9)) for g in (2 * math.pi * k / n for k in range(n))]); cols.append([D['gold'] if q > .90 or q < .12 or k % 8 == 0 else D[a if (k // 8) % 2 else b] for k in range(n)])
        rows.append([p + Vector((0, 0, -.085 if k % 4 < 3 else -.035)) for k, p in enumerate(rows[-1])]); cols.append([D['gold'] if k % 4 < 3 else D[a] for k in range(n)]); K.rows(rows, cols)
    e = h + (.17 if top else 0); B.tube([(0, 0, 0), (0, 0, h * .5), (0, 0, e + .05)], .019, D['gold'], 8); B.ball((0, 0, e + .06), .045, D['gold']); B.ball((0, 0, e + .12), .025, D['gold'])
    K.make(CLOTH, j); B.make(METAL, j); return j


def high_crown(hd, plume=True):
    """King Porus: a white turban held by a broad gold crown of upright leaves, one full white plume falling back over it (two looked like the ears of a hare from the front)."""
    gold, red, green = mat('#f0b030', .3, .6), mat('#b0202a', .25), mat('#1f8f5a', .2)
    for z, w in ((.052, .012), (.078, .009)): tube(ringpts(.090, .079, z, .010, n=30, cx=-.004), w, gold, hd, closed=True, seg=7)
    for k in range(-4, 5):
        g = R(k * 22); x, y = .092 * math.cos(g) - .004, .081 * math.sin(g); h = .105 - .011 * abs(k); loft([(0, .006, .017), (h * .45, .006, .019), (h * .8, .005, .011), (h, .002, .002)], gold, hd, loc=(x, y, .056 + .010 * math.cos(g)), rot=(0, 0, k * 22), sub=3, seg=10)
        ball(.0085, red if k % 2 else green, hd, (x + .008 * math.cos(g), y + .008 * math.sin(g), .092 + .010 * math.cos(g)), seg=7)
    for y in (1, -1):
        ball(.0150, gold, hd, (.004, y * .066, -.036), (.8, .6, 1.1), seg=8)
    if plume: tube([(.070, 0, .120), (.072, 0, .168), (.050, 0, .214), (.006, 0, .240), (-.050, 0, .236), (-.092, 0, .200)], [.009, .019, .029, .032, .024, .006], mat('#fdf8ea', .7), hd, seg=10); ball(.016, gold, hd, (.082, 0, .112), seg=10)


def court_turban(hd):
    """Man Singh: the flat, tightly wound turban of the court at Agra, a gold band across it, a black heron's plume leaning back."""
    cl, gold = mat('#f1e6cc', .85), mat('#f0b030', .3, .6); ball(.070, mat('#c23a22', .85), hd, (-.018, 0, .080), (1.05, .95, .62), seg=18); n = 30
    for z, rx, ry, t in ((.046, .080, .070, .010), (.064, .086, .076, -.012), (.082, .084, .074, .012), (.098, .070, .062, -.006)): tube([(-.012 + rx * math.cos(a), ry * math.sin(a), z + t * math.sin(a) - .012 * math.cos(a) + .012) for a in (2 * math.pi * k / n for k in range(n))], .0160, cl, hd, closed=True, seg=9)
    tube([(-.012 + .101 * math.cos(a), .091 * math.sin(a), .090 + .014 * math.sin(a + .8)) for a in (2 * math.pi * k / n for k in range(n))], .0080, gold, hd, closed=True, seg=7)
    ball(.0150, gold, hd, (.092, 0, .094), (.5, 1, 1.3), seg=10); ball(.0085, mat('#1f8f5a', .2), hd, (.100, 0, .094), (.6, 1, 1.2), seg=8)
    for k in (-1, 0, 1): q = spline([(.082, .004 * k, .104), (.070, .014 * k, .180), (.030, .024 * k, .228), (-.030, .032 * k, .236), (-.066, .036 * k, .208)], 4); tube([tuple(p) for p in q], [.004 + .009 * math.sin(math.pi * (j / 16) ** .7) for j in range(17)], mat('#17161c', .8), hd, seg=7)


def steel_plates(b):
    """Plates of steel on the elephant: a face plate with a gold rim, scales down the brow, a gorget over the chest."""
    from horse import DYE as D, Kit, METAL
    st, gold, hs, S = mat('#b4bfc6', .32, .5), mat('#f0b030', .3, .6), b.skull, b.S; H_ = np.array(elephant.HEAD); out = b.gear.append
    for r_ in range(7):      # rows of plates on the brow, each laid over the next
        z = .33 - .070 * r_; w = .150 * (1 - .10 * r_ / 7) if r_ < 4 else .135 * (1 - (r_ - 3) * .20)
        for k in range(5 if r_ < 5 else 3):
            n = 5 if r_ < 5 else 3; y = w * (2 * (k + .5) / n - 1); p = H_ + np.array((-.02, y, z)) * elephant.HS; x = -.02 + elephant.cast(S['face'], S['lo'], p[None], np.array([[1., 0, 0]]), .46)[0] / elephant.HS + .024
            out(ball(.036, st, hs, (x, y, z), (.28, .95 * 5 / n * w / .15, 1.12), (0, -14, 0), seg=10)); out(ball(.0095, gold, hs, (x + .010, y, z - .016), seg=6))


def trunk_plates(b):
    """Overlapping half rings of steel down the front of the trunk, each with a gold rim, and small round bells on the throat."""
    st, gold, out = mat('#b4bfc6', .32, .5), mat('#f0b030', .3, .6), b.gear.append
    for k in range(4):
        for z in (-.030, -.095, -.160):
            q = np.interp(k + -z / elephant.NL, range(len(elephant.NR)), elephant.NR) * 1.05
            v = [((q + e) * math.cos(R(a)), (q + e) * math.sin(R(a)), z + dz) for dz, e in ((.030, .004), (-.034, .012)) for a in range(-80, 81, 16)]; n = 11
            out(mesh(v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], st, b.nose[k])); out(tube([((q + .012) * math.cos(R(a)), (q + .012) * math.sin(R(a)), z - .034) for a in range(-80, 81, 16)], .0062, gold, b.nose[k], seg=5))


def royal_spear(ha):
    """A long war spear: red shaft with gold bands, a broad leaf head, a white yak-hair tuft."""
    g = joint(ha, (0, 0, -.018)); gold, st = mat('#f0b030', .3, .6), mat('#dfe9ea', .35, .25); rod((-.70, 0, 0), (1.02, 0, 0), .0185, mat('#8a2a1a', .6), g, seg=9); ball(.030, gold, g, (-.71, 0, 0), seg=10)
    for x in (-.62, -.42, -.22, .14, .34, .54, .74, .92): rod((x, 0, 0), (x + .035, 0, 0), .0230, gold, g, seg=9)
    loft([(0, .016, .016), (.030, .040, .040), (.075, .036, .036), (.110, .012, .012)], mat('#fdf8ea', .9), g, loc=(.97, 0, 0), rot=(0, 90, 0), sub=3, seg=12); v = []
    for x, w, t in ((1.06, .014, .013), (1.13, .050, .015), (1.21, .046, .012), (1.34, .020, .008), (1.42, .002, .002)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(4) for i in range(4)], st, g, smooth=False); return g


gu.ARMS.update(porusking={'spear': royal_spear}, alhaking={'spear': royal_spear}, govindraiking={'spear': royal_spear}, ganapatiking={'spear': royal_spear}, chandraguptakingking={'spear': royal_spear}, hastivarmanking={'spear': royal_spear}, bhimaking={'spear': royal_spear}, mahadevaking={'spear': royal_spear})
if WHO_ in ELE:
    _soldier, _apply = mo.soldier, me.apply; _crew = {k: iter(l) for k, l in CREW[WHO_].items()}; mo.soldier = lambda kind, crew=False: _soldier(next(_crew[kind]), crew)
    def apply(J, *a, seat=None, **k): return _apply(J, *a, seat=seat @ Matrix.Scale(J.get('tall', 1), 4) if seat else seat, **k)      # a taller man than the others
    me.apply = apply; _Mounted = X.Mounted; FLAG = {}; _pose = _Mounted.pose
    def pose(M, anim, i, n, d):      # a big standard streams behind him, made anew for every picture
        _pose(M, anim, i, n, d)
        if FLAG: M.lines.append(M.pennant(i / n * (2 if anim == 'idle' else 1), 1, par=M.beasts[0][0].tr, **FLAG)); bpy.context.view_layer.update()
    _Mounted.pose = pose

    def elephant_rider(kind):
        if kind == 'valleyking':      # the king sits on the bare cloth with his bow: no platform
            _next = mo.soldier; mo.soldier = lambda k, crew=False: _next('archer' if k == 'spearman' else k, crew); M = _Mounted('elephant'); mo.soldier = _next; (kj, _, at_, land), dr = M.riders
            M.riders = [dr, (kj, 'bow', at_, land)]; M.who = 'warelephant'; me.FEET = me.WIDE; _arch = me.archer; me.archer = lambda anim, k, first, tilt, up=0: _arch('attack' if anim == 'attack2' else anim, k, True, tilt, up)
        else: M = _Mounted('warelephant' if KIN[kind] == 'warelephant' else kind)
        b = M.beasts[0][0]; known = {o.name for o in b.meshes}
        if kind == 'porus': M.riders[0][0]['tall'] = TALL['porusking']; rings_of_gold(b, True); M.extra = (sunshade(), Vector((-.60, 0, 1.55)), None, (0, 0, 0))
        if kind == 'harsha': rings_of_gold(b); M.tail = (sunshade(1.54, .37, 'white', 'cream'), Vector((-.62, 0, 1.70)))
        if kind == 'durgavati': rings_of_gold(b); M.tail = (sunshade(1.52, .36), Vector((-.66, 0, 1.70)))
        if kind in ('nizam', 'bhuvanaika', 'kalingaking', 'samrathemu'): rings_of_gold(b); M.tail = (sunshade(2.02 if kind == 'samrathemu' else 1.57, .41 if kind == 'samrathemu' else .36, *{'nizam': ('leaf', 'leaf'), 'bhuvanaika': ('turmeric', 'madder'), 'kalingaking': ('teal', 'white'), 'samrathemu': ('turmeric', 'white')}[kind]), Vector((-.40 if kind == 'samrathemu' else -.66, 0, 1.70)))
        if kind == 'ismailadil': rings_of_gold(b); steel_plates(b); M.tail = (sunshade(1.74, .37, 'teal', 'cream', False), Vector((-.66, 0, 1.70)))
        if kind == 'khanofkara': rings_of_gold(b); steel_plates(b)
        if kind == 'samrathemu': steel_plates(b); trunk_plates(b)
        if kind == 'chandraguptaking': rings_of_gold(b, True); M.extra = (sunshade(1.50, .42, 'white', 'cream'), Vector((-.60, 0, 1.55)), None, (0, 0, 0))
        if kind in ('ganapati', 'hastivarman', 'bhima'): rings_of_gold(b, True)
        if kind == 'indraratha': rings_of_gold(b); M.tail = (sunshade(1.57, .36, 'leaf', 'white'), Vector((-.66, 0, 1.70)))
        if kind == 'hunaelephant':      # only the driver on its neck: it is taken alive and led home
            rings_of_gold(b); K_ = M.riders[0][0]; M.riders = [r for r in M.riders if r[0] is not K_]; M.nobody = K_
            for o in [q for t in ('root', 'loose', 'pool') if hasattr(K_.get(t), 'children_recursive') for q in (K_[t], *K_[t].children_recursive)]: o.hide_render = True
        if kind == 'mahadeva': rings_of_gold(b); M.tail = (sunshade(1.57, .36, 'turmeric', 'white'), Vector((-.66, 0, 1.70)))
        if kind == 'vishnugopa': rings_of_gold(b)
        if kind == 'valleyking': flower_rope(b)
        if kind == 'govindrai': rings_of_gold(b, True)
        if kind == 'alha': rings_of_gold(b); M.staff = (-.66, 0, 2.86); FLAG.update(long=1.5, deep=1.3); g = b.tr; rod((-.66, 0, 1.40), (-.66, 0, 2.92), .020, mat('#8a2a1a', .6), g, seg=8); ball(.040, mat('#f0b030', .3, .6), g, (-.66, 0, 2.94), seg=10)
        if hasattr(M, 'tail'): M.tail[0].parent = b.tr; M.tail[0].matrix_parent_inverse = Matrix(); M.tail[0].location = M.tail[1]
        if kind == 'mansingh': rings_of_gold(b); steel_plates(b); M.staff = (-.66, 0, 3.02); FLAG.update(long=1.5, deep=1.35); g = b.tr; rod((-.66, 0, 1.66), (-.66, 0, 3.08), .020, mat('#8a2a1a', .6), g, seg=8); [ball(q, mat('#f0b030', .3, .6), g, (-.66, 0, z), seg=10) for q, z in ((.042, 3.10), (.026, 3.17))]
        for o in b.gear:
            if o.name not in known: b.meshes.append(o); a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); b.co[o.name] = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        return M
    X.Mounted = elephant_rider

if WHO_ in ('hunarider', 'tiredrider', 'bahirji'):      # plain leather on their horses: no beads, bells or plume
    class Plain(ma.Nag):
        cloth = ma._Beast.cloth
    horse.Beast = lambda kind, coat, *a, **k: (Plain if WHO_ == 'hunarider' else ma.Nag)(kind, COATS[WHO_], *a, **k)

if WHO_ == 'rudrama':      # the royal umbrella is carried by a man on a plain horse behind her
    _alone = X.Mounted
    def _pair(kind):
        global WHO_
        M = _alone(kind); WHO_, cloth = 'chhatradhara', horse.riding_cloth; horse.riding_cloth = CLOTHS[WHO_]; pe.WHAT = WHO_; N = _alone(WHO_); WHO_ = pe.WHAT = 'rudrama'; horse.riding_cloth = cloth; return ka.attend(M, N)
    X.Mounted = _pair

if WHO_ == 'oldrani':      # carried in her chair: she stands and moves only
    pe.KIN['oldrani'] = 'villager'; pe.SETS['oldrani'] = [('idle', 1, '', None), ('walk', 8, '', None)]; pe.TWIN['oldrani'] = {}; pe.TIMES.pop('oldrani', None); X.Mounted = lambda kind: ka.Chair()

if WHO_ == 'tiredrider':      # days in the saddle: the horse lets its head hang
    _fresh = horse.Beast
    def _worn(*a, **k):
        b = _fresh(*a, **k); pose = b.pose; b.pose = lambda **p: pose(**{**p, 'neck': p.get('neck', 0) * .6 - 13, 'head': p.get('head', 0) * .6 - 8, 'tail': p.get('tail', 0) * .5, 'ears': (34, 40)}); return b
    horse.Beast = _worn

if WHO_ == 'jalnaload':      # a pack horse led by a man
    pe.KIN['jalnaload'] = 'villager'; pe.SETS['jalnaload'] = [('idle', 1, '', None), ('walk', 8, '', None), ('left', 1, '', None)]; pe.TWIN['jalnaload'] = {}; pe.TIMES.pop('jalnaload', None); X.Mounted = lambda kind: vl.Pack()

if WHO_ == 'skandagupta':      # the sign of rule: a parasol set behind his saddle
    _lone = X.Mounted
    def _ruler(kind): M = _lone(kind); M.extra = (mo.parasol(), Vector((-.22, 0, .98)), Vector((-.55, .95, .30)), (74, 10, 20)); return M
    X.Mounted = _ruler

if WHO_ == 'mallikarjuna':      # his horse is shorter and stockier than the others'
    _tall = X.Mounted
    def _stocky(kind): M = _tall(kind); M.beasts[0][0].scale *= .91; return M
    X.Mounted = _stocky

if WHO_ in LOW:      # a boy on a full-grown horse
    _ride = mh.apply; mh.apply = lambda J, *a, seat=None, **k: _ride(J, *a, seat=seat @ Matrix.Scale(J.get('tall', 1), 4) if seat else seat, **k)

if WHO_ in ('nilaraja', 'bhaddasala'): _stand = me.apply; me.apply = lambda J, *a, seat=None, **k: _stand(J, *a, seat=seat @ Matrix.Scale(J.get('tall', 1), 4) if seat else seat, **k)      # he stands a little above his driver
def _hidden(o): o.hide_render = o.hide_viewport = True; return o


if WHO_ in CAR:      # a chariot: his own driver, a pair of his own horses, his colours on the car
    _soldier, _Mounted = mo.soldier, X.Mounted; _crew = {k: iter(l) for k, l in CREW[WHO_].items()}; mo.soldier = lambda kind, crew=False: _soldier(next(_crew[kind]), crew)
    import inspect, textwrap      # the hide panels of the ordinary car break up into hooks at the size of the game: here they are cream with one plain lozenge
    _src = textwrap.dedent(inspect.getsource(mo.Mounted.chariot)); _old = "hide = horse.pick(patch > .75, D['madder'], horse.pick(patch > .5, D['tan'], D['white']))"      # once mounted.py itself has the lozenge, nothing is replaced here
    if WHO_ == 'achyuta':      # no standard on his car: from behind it stood right before his head; the sunshade shows the king
        _i, _j = _src.index('W.tube(fine([(x0, y0, .04)'), _src.index('W.make(TIMBER, c)'); _src = _src[:_i] + '\n' + ' ' * (_j - _src.rindex('\n', 0, _j) - 1) + _src[_j:]
    else:      # the others keep theirs, on the far corner and so high that the flag flies over their heads
        for _a, _b in (('x0, y0 = -.33, -.345; self.staff = (x0, y0, 1.66)', 'x0, y0 = -.33, .345; self.staff = (x0, y0, 2.44)'), ('(x0, y0, 1.72)], 14)', '(x0, y0, 2.50)], 14)'), ('B.lathe((x0, y0, 1.70)', 'B.lathe((x0, y0, 2.48)'), ('y0 + s_ * .026, 1.70)', 'y0 + s_ * .026, 2.48)')):
            assert _a in _src, _a
            _src = _src.replace(_a, _b)
    exec(_src.replace(_old, "hide = horse.pick(abs(u) * .9 + abs(v) < .026, D['gold'], horse.pick(abs(u) * .9 + abs(v) < .074, D['madder'], D['cream']))"), mo.__dict__); mo.Mounted.chariot = mo.__dict__.pop('chariot')
    def car_cloth(x, h, e, t):      # the owner's colour, plain, with small gold lozenges far apart, inside a yellow and a dark border
        D = horse.DYE; d = abs((x / .115) % 1 - .5) + abs((h / .10) % 1 - .5); return horse.weave(e, t, ((.014, D['gold']), (.030, D['turmeric']), (.012, D['deep']), (.012, D['cream'])), horse.pick(d < .20, D['gold'], D['team']))
    horse.yoke_cloth = car_cloth; C_ = horse.C_; horse.DYE.update({'bhaddasala': dict(madder=C_('#3f5a2a'), teal=C_('#3f5a2a'), saffron=C_('#e0b45a'), deep=C_('#1c2a14')), 'prince': dict(teal=C_('#7e1c1e')), 'achyuta': dict(madder=C_('#3a3278'), teal=C_('#2a5a86'), saffron=C_('#e8c46a'), deep=C_('#1c1848')), 'nilaraja': dict(madder=C_('#1f3f8a'), teal=C_('#1f3f8a'), saffron=C_('#f0d99a'), deep=C_('#122452'))}[WHO_]); _flag = mo.Mounted.pennant
    mo.Mounted.pennant = lambda M, t, blow, **k: _flag(M, t, blow, long=1.6, deep=1.5)      # a king's standard is larger
    if WHO_ == 'achyuta': _lines = mo.Mounted.pennant; mo.Mounted.pennant = lambda M, t, blow, **k: _hidden(_lines(M, t, blow))
    def car_rider(kind):
        M = _Mounted(kind)
        if kind == 'achyuta': g = sunshade(2.02, .37, 'deep', 'cream'); g.parent = M.cbody; g.location = (-.30, .02, .07)      # so high that his head is seen below it from the left and from behind
        return M
    X.Mounted = car_rider


PLUM = ('bairamkhan', 'mahdi', 'kartalabkhan', 'jagannath', 'kirtipala', 'khanofkara', 'achyuta', 'husain')      # who wear plum or purple cloth


def keep_plum(unpink):
    """Plum and purple cloth is so near to the owner's colour that the packer would dye it red or blue in the game. The owner's colour has red and blue alike and little green; what has more green and unlike red and blue is cloth, and is moved just out of reach."""
    def f(rgb):
        r, g, b = (rgb[..., q].astype(np.float32) for q in range(3)); m = np.maximum(np.maximum(r, b), 1); d = (r - b) / m; cloth = (m > 20) & (g > .33 * m) & (g < .80 * m) & (X.team_of(rgb) | (np.minimum(r, b) > g + 4)) & ((d > .17) | (d < -.12)); out = unpink(rgb)
        c = np.stack([np.where(d > 0, r * 1.12, r), np.where(d < 0, np.maximum(g, .67 * b), g * .76), np.where(d > 0, np.minimum(b, .46 * r), b)], -1); out[cloth] = c[cloth]; return out
    return f


def check():
    """Every pose once, without a picture: finds mistakes in the building before a helper computer spends hours on it."""
    M = X.Mounted(WHO_); J = M.riders[0][0]; fr = pe.frames_of(WHO_); far = 0
    for d in (0,) if WHO_ in ELE + CAR else (0, 3):
        for a, i, n, *_ in fr[::5] if WHO_ in ELE + CAR else fr: M.pose(a, i, n, d); far = max(far, (J['handR'].matrix_world.translation - J['spine'].matrix_world.translation).length)
    print('ok', WHO_, len(fr), 'pictures in each direction;', len(J['meshes']), 'parts; sword hand at most %.2f from the back' % far)


if __name__ == '__main__':
    if LOOK: ma.look()
    elif CHECK: check()
    elif SHEET:
        if WHO_ in PLUM: X.unpink = keep_plum(X.unpink)
        X.assemble(WHO_); manifest(lambda m: m['units'][WHO_]['anims'].update(dict(attack=[0, 1], die=[0, 1]) if WHO_ == 'oldrani' else dict(attack=[0, 1], die=m['units'][WHO_]['anims']['left']) if WHO_ == 'jalnaload' else {} if WHO_ in MORTAL else dict(die=m['units'][WHO_]['anims']['hurt'])))      # should the game ever ask for it, they only reel
    else:
        if len(JOB) > 2:
            at = {}; [at.setdefault(f[0], n) for n, f in enumerate(pe.frames_of(WHO_))]
            os.environ['FR'] = JOB[2] if JOB[2] != 'test' else '0,3,5,7' if WHO_ == 'oldrani' else '0,3,6,9' if WHO_ == 'jalnaload' else ','.join(str(n) for n in (at['guard'], at['walk'] + 2, at['attack'] + 4, at['attack2'] + 4))
        X.render_dir(WHO_, int(JOB[1])); print('done', sys.argv[1], ':'.join(JOB))
    if os.path.exists(X.TMP): os.remove(X.TMP)
