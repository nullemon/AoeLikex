"""Heroes who fight on foot: each with a figure of his or her own.

    python3 tools/blender/footheroes.py <outdir> <unit>:<dir>                 one direction, every frame
    python3 tools/blender/footheroes.py <outdir> <unit>:<dir>:<frame,frame>   chosen frames only; "test" picks a few
    python3 tools/blender/footheroes.py <outdir> sheet:<unit>                 all eight directions into the game's sheet
    python3 tools/blender/footheroes.py <outdir> look:<unit,unit>             what is rendered so far, enlarged and at true size (look.png)
    python3 tools/blender/footheroes.py <outdir> check:<unit>                 builds the figure and puts it into every pose; draws nothing
    units: rajaraja, rajendra, cholasailor, chandbibi, tanaji, jaimal, patta, jaja, suryaji, udaybhan, kanhoji, moropant, firangoji, shaistakhan, ranapunja, dharavarsha, kadambavasa, devabhata, paranjothi, ratipala, ranamalla, alauddin, surjanhada, forestking, puriking, suryajikakde, kondaji, annajidatto, killedar, chanakya, muhammadkhan; axeman and miner (workers at Ponda)

Sultana Chand Bibi, about 45. Known: Ferishta, who lived in the Deccan then, writes that she came to the gap in the wall in armour, with a veil and a drawn sword.
Ours: a coat of mail over a long dark green robe, the white veil below the eyes and the shawl over her hair, the straight sword with a basket, her face. The picture
in New York (about 1700) shows her hawking a hundred years later and is no portrait. She wears no crown: she was regent, not queen.
Tanaji Malusare, companion of Shivaji Maharaj, who climbed into Kondhana by night in February 1670. Known: the climb with a rope ladder and the fight. No portrait is known.
Ours: a strong man of about forty, big moustache, ochre coat tucked up for climbing, sleeveless mail, wine-red turban, the coil of rope over his shoulder, straight sword of the Deccan, round shield.
Jaimal Rathore of Merta, about sixty, who held Chittor in 1567 and 1568. Known: fine armour (the court of Akbar noticed it from afar). Ours: gilded mail, full grey beard, saffron turban, white coat.
Patta Chundawat of Kelwa, very young. Ours: the saffron dress in which Rajputs went into a last fight, no beard, mail over it, a steel cap with a white plume, the broad khanda.
Jaja, who held the last gate of Ranthambore in 1301. Ours: an older officer, grey, a dark blue padded coat, straight sword, the keys of the gate at his belt.
Of the others (Suryaji Malusare, Uday Bhan, Kanhoji Jedhe, Moropant Pingle, Firangoji Narsala, Shaista Khan, Rana Punja, Dharavarsha of Abu, Kadambavasa, Devabhata, Paranjothi,
Ratipala, Ranamalla, Alauddin Khalji) no likeness of their own time was used: age, rank and people are known, all clothes and faces are ours, after the dress of their land and century.
Uday Bhan wears the four plates of a Mughal officer over a Rajput coat; Shaista Khan has just been woken in the night of April 1663: a loose white robe, no turban; Rana Punja leads
the Bhil bowmen: bare breast, beads, a feather that a peacock has shed; Paranjothi is dressed as the warriors of the Pallava reliefs: hair knot, gold on arms and neck.
Rao Surjan Hada of Bundi, about forty, who held Ranthambore against Akbar in 1569. No described picture of him was found. Ours: a deep teal coat whose skirt ends in points (the chakdar jama
of that time), maroon turban, broad sash, moustache, a pearl in the ear, straight sword, the round shield on his back.
The kings of the forest (four of them, one figure) and the lord of Puri: the pillar of Samrat Samudragupta and the inscription of Pulakeshin II name neither them nor their looks. All of it is ours.
A forest king is about forty and proud, a king and no wild man: bare breast, a broad collar of beads, a long bow, a leather belt with bronze, his hair tied up with one yellow flower and a hawk's feather.
The lord of Puri is about fifty, brown from sun and sea: a sea-green hip cloth, a white cloth over the shoulder, strings of pearls, a grey beard, straight sword and round shield.
Suryaji Kakde (fell at Salher, 1672), Kondaji Farzand (Panhala, March 1673) and Annaji Datto, minister, who waited below Panhala: no likeness was found. Ours: Suryaji Kakde, a broad man of about forty-five in a
padded coat with a spear; Kondaji Farzand, lean, dressed for the climb by night, a brass trumpet on his back, for he blew trumpets on every side of the fort; Annaji Datto in a long mustard coat and a shawl, account books at his sash.
Chanakya, teacher of Chandragupta Maurya: the books that tell of him are centuries younger and call him ugly, with a tuft of hair that he left untied until his vow was kept. Ours: an old, thin man, shaved but for that one long lock, two pieces of plain
white cotton, palm leaves tied between two boards at his side. No weapon, no mark of any faith; he never fights and has no pictures of it.
The commander of Panhala in March 1673, for Bijapur (killedar). Known: he was killed in the fight; his name is not told (docs/campaigns.md). Ours: everything we see of him: a coat of mail over a long ivory coat
with a red border, a gilded helmet with a spike, steel on the forearms, a full dark beard, sabre and round shield.
Muhammad Khan, commander of Ponda for Bijapur, 1675. Known: he held the fort for about a month and was spared (docs/campaigns.md). Ours: everything we see of him: about fifty-five, a padded coat of dark green, the large pale turban of the
Deccan, a grey beard, steel on the forearms, the keys of the fort at his belt.
The men with axes and the miners at Ponda: that they were there is told; their clothes are ours, after Grant Duff's words on the foot soldiers. The axeman has a coil of rope, the miner a basket on his back.
Emperor Rajaraja Chola, about forty at Kandalur (about 988). Known: the painting in the great hall he built at Thanjavur, taken to show him with his teacher: bare breast, beard and moustache, the hair bound up high;
the bronzes of his reign for the jewellery and the waist cloth. Ours: his face, the red and white cloth with gold borders, the straight sword and round shield. No crown: none of his is known, and we invent none.
The sailor of the Chola fleet: nothing is told of his dress. Ours: a short waist cloth, a head cloth in the player's colour, a short broad blade and a small shield.
The campaign of Emperor Krishnadevaraya (he on foot, Timmarasu, Figueiredo, Prince Virabhadra, Tirumala Rautaraya, the stonecutters): sources and what is ours stand in vijaya.py.
The player's colour is on the sash, the ring of the shield and the border of her shawl.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); LOOK, SHEET, CHECK = (JOB[0] == q for q in ('look', 'sheet', 'check')); WHO_ = JOB[1].split(',')[0] if LOOK or SHEET or CHECK else JOB[0]
sys.argv[2] = 'mavala:0'      # maratha.py then readies the picture for a man on foot
import maratha as ma
import pixel_art as X, people as pe, mounted as mo, gunpowder as gu
from core import *
from people import edged, on, beads, dyed, ringpts, C, CRM, GLD, MAD
import vijaya as vi, moves_villager as mv
import assam as am, kerala as ke, mysore as my      # the campaigns of Lachit Borphukan and of Maharaja Marthanda Varma: each file says what is known and what is ours
LANDS = (am, ke, my)

GEAR = pe.GEAR; ROBE, PALE = '#1f4a38', '#f4eddc'
GEAR['chandbibi'] = dict(skin='#c08a5e', torso='mail', mail=pe.MAIL, sleeve=edged(ROBE, (.012, GLD)), long=ROBE, dhoti=ROBE, nopleat=True, hem=.285, beard=None, tache='none', hat='veil', trim=GLD, shins='boot', boot=('#5a2a1c', GLD, ROBE), girdle=True)
OCHRE, WHITE, KESAR, DUSK = '#c07c28', '#f3ead4', '#e8861c', '#34496b'
GEAR['tanaji'] = dict(skin='#94582f', torso='mail', mail=pe.MAIL, sleeve=OCHRE, long=OCHRE, dhoti=edged('#f3ead2', (.012, MAD)), nopleat=True, hem=.200, beard=None, tache='up', hat='pagri', cloth='#7a1a1e', trim=GLD, shins=None, barefoot=False, baldric=True, dagger=True, torque=True)
GEAR['jaimal'] = dict(skin='#b57c4c', torso='mail', mail=pe.MAILG, sleeve=WHITE, long=WHITE, dhoti=edged(WHITE, (.012, GLD), (.016, MAD)), nopleat=True, hem=.275, beard='full', tache='up', grey=True, hat='pagri', cloth='#f0a020', trim=GLD, shins='boot', boot=('#7a2a18', GLD, WHITE), beads=True, torque=True, baldric=True, dagger=True)
GEAR['patta'] = dict(skin='#bd8152', torso='mail', mail=pe.MAIL, sleeve=KESAR, long=KESAR, dhoti=edged(KESAR, (.012, GLD), (.016, MAD)), nopleat=True, hem=.275, beard=None, tache='none', hat='helmet', metal='#c3ccd0', spire=True, trim=GLD, shins='boot', boot=('#7a1f18', GLD, KESAR), torque=True, beads=True, baldric=True)
GEAR['jaja'] = dict(skin='#a86c40', torso='quilt', coat=(DUSK, '#93a7c4', CRM), edge=GLD, sleeve=DUSK, long=DUSK, dhoti=edged('#e9dfc6', (.012, MAD), (.010, GLD)), nopleat=True, hem=.250, beard='short', tache='droop', grey=True, hat='pagri', plain=True, cloth='#efe6cf', trim='#8a4a2a', shins='greave', baldric=True, dagger=True)
MOSS, YELLOW, WINE, INDIGO, SAND, FOREST = '#4c6b34', '#d9a520', '#6e1f2c', '#2b3f6b', '#cdb48a', '#1f5a4a'
def man(skin, torso, cloth, wound, **k):      # a common base: a coat of one cloth, a turban, boots
    d = dict(skin=skin, torso=torso, coat=cloth, sleeve=cloth, long=cloth, dhoti=edged('#efe6cf', (.012, GLD)), nopleat=True, hem=.250, beard=None, tache='up', hat='pagri', cloth=wound, trim=GLD, shins='boot', boot=('#6a2a1a', GLD, '#efe6cf'), baldric=True)
    if torso == 'tunic': d['skirt'] = cloth
    d.update(k); return d


SHORT = dict(hem=.190, shins=None, barefoot=False)
GEAR['suryaji'] = man('#94582f', 'tunic', edged(MOSS, (.010, GLD)), '#e9dcbc', plain=True, tache='droop', **SHORT)
GEAR['udaybhan'] = man('#b57c4c', 'quilt', (YELLOW, '#8a4a1a', CRM), YELLOW, edge=MAD, sleeve=YELLOW, long=YELLOW, beard='full', hat='helmet', metal='#b9c2c6', spire=True, hem=.270)
GEAR['kanhoji'] = man('#94582f', 'tunic', edged('#f3ead4', (.012, MAD)), '#8a1f22', grey=True, torque=True, beads=True, shawl=True, dagger=True)
GEAR['moropant'] = man('#a86c40', 'tunic', edged('#86a9c6', (.010, '#f3ead4')), '#c8301f', plain=True, tache='thin', lapel=True, shawl=True, hem=.275)
GEAR['firangoji'] = man('#8a5230', 'quilt', ('#9a5f30', '#e0b878', MAD), INDIGO, edge=GLD, sleeve=INDIGO, long=INDIGO, beard='short', grey=True, tache='up', shins='greave', dagger=True, hem=.220)
GEAR['shaistakhan'] = man('#c08a5e', 'tunic', edged('#a7c79a', (.012, GLD), (.012, FOREST)), '#f7f2e6', beard='full', grey=True, tache='droop', hat='cap', baldric=False, beads=True, hem=.285)
GEAR['ranapunja'] = dict(skin='#7a4526', torso='bare', hip=edged('#a5281a', (.012, GLD), (.014, CRM)), dhoti=edged('#e9d5a6', (.014, '#a5281a')), nopleat=True, hem=.190, beard=None, tache='up', hat='band', trim='#a5281a', shins='anklet', barefoot=True, beads=True, torque=True, quiver=True)
GEAR['dharavarsha'] = man('#b57c4c', 'mail', '#7a1a1e', '#d8641a', mail=pe.MAILG, beard='short', torque=True, beads=True, quiver=True, hem=.270)
GEAR['kadambavasa'] = man('#a86538', 'quilt', ('#6b2a5a', '#d8a84a', CRM), '#f3ead4', edge=GLD, sleeve='#6b2a5a', long='#6b2a5a', beard='full', grey=True, torque=True, beads=True)
GEAR['devabhata'] = man('#a06238', 'mail', '#5a4630', '#7d8a90', mail=pe.MAIL, plain=True, beard='short', tache='droop')
GEAR['paranjothi'] = dict(skin='#7d4a2a', torso='bare', hip=edged('#a3201f', (.012, GLD), (.014, '#5a1410')), dhoti=edged('#c8452a', (.016, GLD), (.012, CRM)), nopleat=True, hem=.230, beard=None, tache='up', hat='knot', trim=GLD, shins='anklet', barefoot=True, beads=True, torque=True, guards=True)
GEAR['ratipala'] = man('#b57c4c', 'quilt', (FOREST, '#d8c48a', CRM), '#d9a520', edge=GLD, sleeve=FOREST, long=FOREST, beard='point', shawl=True, torque=True)
GEAR['ranamalla'] = man('#a06238', 'quilt', ('#7a4a26', '#d8b27a', CRM), '#8a1f22', edge=GLD, sleeve='#7a4a26', long='#7a4a26', tache='droop', grey=True, beard='short', shins='greave')
GEAR['alauddin'] = man('#c08a5e', 'quilt', ('#3a2230', '#d8ae48', '#e8c46a'), '#f4efe2', edge=GLD, sleeve='#3a2230', long='#3a2230', plain=True, beard='full', tache='droop', torque=True, dagger=True, hem=.280)
TEAL, MAROON, OLDGOLD = '#1c6470', '#8a1f3a', '#d9a640'
GEAR['surjanhada'] = man('#b07a4c', 'tunic', edged(TEAL, (.012, OLDGOLD), (.012, MAROON)), MAROON, torque=True, beads=True, dagger=True, hem=.262)
GEAR['killedar'] = man('#b07a4c', 'mail', '#efe4c6', '#c99a3e', mail=pe.MAIL, sleeve='#efe4c6', long='#efe4c6', beard='full', tache='up', hat='helmet', metal='#d0a24a', spire=True, torque=True, dagger=True, hem=.275)
PINE = '#35543c'
GEAR['muhammadkhan'] = man('#b98256', 'quilt', (PINE, '#c9b26a', '#8a2430'), '#efe4ca', edge=GLD, sleeve=PINE, long=PINE, beard='full', grey=True, tache='droop', torque=True, dagger=True, hem=.275)
GEAR['axeman'] = dict(skin='#8a5230', torso='tunic', coat=edged('#7c7440', (.010, '#e6d6ae')), skirt=edged('#7c7440', (.012, '#e6d6ae')), sleeve='#7c7440', dhoti=edged('#e9dcbc', (.012, '#5a3820')), nopleat=True, hem=.180, beard=None, tache='up', hat='pagri', plain=True, cloth=TEAM, trim=CRM, shins=None, barefoot=False)
GEAR['miner'] = dict(skin='#7a4727', torso='bare', dhoti=edged('#b99a72', (.012, '#6e4a2c')), pleat=('#c4a67e', '#8e7048'), hem=.165, beard='short', tache='droop', hat='pagri', plain=True, cloth=TEAM, trim=CRM, shins=None, barefoot=True)
BRICK, NIGHT, MUSTARD = '#9a3f22', '#263a52', '#b07f28'
GEAR['suryajikakde'] = man('#8f5630', 'quilt', (BRICK, '#e0b878', CRM), '#efe2c2', plain=True, edge=GLD, sleeve=BRICK, long=BRICK, beard='short', tache='up', torque=True, shins='greave', hem=.235)
GEAR['kondaji'] = man('#8a5230', 'tunic', edged(NIGHT, (.010, '#c98a3a')), '#6a2a1a', plain=True, tache='up', dagger=True, **SHORT)
GEAR['annajidatto'] = man('#b07a4c', 'tunic', edged(MUSTARD, (.012, MAD)), '#f3ead4', plain=True, tache='thin', grey=True, lapel=True, shawl=True, beads=True, hem=.280)
LEAF, BARK, SEA = '#55702c', '#5a3820', '#1f7a78'
GEAR['forestking'] = dict(skin='#94592f', torso='bare', hip=edged(LEAF, (.012, '#d9a640'), (.014, BARK)), dhoti=edged(LEAF, (.014, '#d9a640'), (.012, BARK)), nopleat=True, hem=.185, beard=None, tache='up', hat='knot', trim='#d9a640', shins='anklet', barefoot=True, torque=False, quiver=True)
GEAR['puriking'] = dict(skin='#7d4a2a', torso='bare', hip=edged(SEA, (.012, GLD), (.014, CRM)), dhoti=edged(SEA, (.016, GLD), (.012, '#f3ead4')), nopleat=True, hem=.255, beard='short', tache='up', grey=True, hat='pagri', plain=True, cloth='#f3ead4', trim='#e0702c', shins='anklet', barefoot=True, beads=True, torque=True, shawl=True, belly=True)
GEAR['chanakya'] = dict(skin='#a5693f', torso='bare', dhoti=edged('#f8f2e2', (.008, '#b9a27a')), pleat=('#fbf6ea', '#cfc3a6'), hem=.285, beard=None, tache='none', grey=True, hat=None, trim='#efe6cf', shins=None, barefoot=True)
BLUEG, HIDE, OCHRE2 = '#1f6a72', '#5a4632', '#c98a24'
GEAR['krishnadevarayafoot'] = dict(vi.EMPEROR)
GEAR['timmarasu'] = dict(skin='#a5693f', torso='bare', dhoti=edged('#f8f2e2', (.010, GLD), (.012, '#2f6b4a')), pleat=('#fbf6ea', '#cfc3a6'), hem=.290, beard=None, tache='droop', grey=True, hat=None, trim='#efe6cf', shins=None, barefoot=True)
GEAR['figueiredo'] = man('#d9a27a', 'tunic', '#6a1f22', '#6a1f22', sleeve='#6a1f22', long='#6a1f22', dhoti='#d8c39a', beard='full', tache='up', hat=None, boot=('#3a2416', '#8a6a3a', '#d8c39a'), pouch=True, hem=.150)
GEAR['virabhadra'] = man('#a86c42', 'quilt', (BLUEG, '#7fb7b4', GLD), '#e0a52c', edge=GLD, sleeve=BLUEG, long=None, tache='thin', hat='knot', hip=edged('#e6b02a', (.012, GLD), (.014, MAD)), dhoti=edged('#e6b02a', (.014, GLD), (.012, MAD)), hem=.215, shins='anklet', barefoot=True, torque=True, beads=True)
GEAR['rautaraya'] = man('#8a5230', 'lamellar', OCHRE2, '#7a2a1c', cols=(HIDE, '#a5835a'), long=None, dhoti=edged(OCHRE2, (.014, GLD), (.014, '#5e1f14')), hem=.250, beard='full', tache='droop', grey=True, shins='greave', guards=True, shawl=True, torque=True)
GEAR['stonecutter'] = dict(skin='#7a4727', torso='bare', dhoti='#cbbd9c', pleat=('#d8ccb0', '#a59674'), hem=.160, beard=None, tache='up', hat='wrap', trim='#b9b0a0', shins=None, barefoot=True)
GEAR['rajaraja'] = dict(skin='#8a5230', torso='bare', hip=edged('#a3201f', (.012, GLD), (.014, '#f6efe0')), dhoti=edged('#f6efe0', (.018, GLD), (.014, '#a3201f'), (.008, GLD)), nopleat=True, hem=.250, beard='short', tache='up', hat=None, trim=GLD, shins='anklet', barefoot=True, torque=True, belly=True, shawl=True, boot=('#8a5230', GLD, '#f6efe0'))
GEAR['rajendra'] = dict(skin='#95592f', torso='bare', boot=('#95592f', GLD, '#8a1a24'), dhoti='#8a1a24', nopleat=True, hem=.250, beard=None, tache='up', hat=None, trim=GLD, shins='anklet', barefoot=True, torque=True, beads=True, belly=True)
GEAR['cholasailor'] = dict(skin='#7a4727', torso='bare', hip=edged('#2f5a6a', (.012, '#e9dcbc')), dhoti=edged('#d8ccb0', (.012, '#2f5a6a')), nopleat=True, hem=.150, beard=None, tache='thin', hat='wrap', trim=TEAM, shins=None, barefoot=True)
SKIRTS = dict(rajendra=('#8a1a24', 1.12, GLD), rajaraja=('#f6efe0', .96, GLD), muhammadkhan=(PINE, 1.02, '#8a2430'), krishnadevarayafoot=('#f8f2e2', 1.06, GLD), figueiredo=('#6a1f22', .46, '#e3b45c'), killedar=('#efe4c6', 1.02, '#9a2a1c'), suryajikakde=(BRICK, .70, '#5e2313'), kondaji=(NIGHT, .50, '#c98a3a'), annajidatto=(MUSTARD, 1.10, MAD), surjanhada=(TEAL, .84, OLDGOLD), suryaji=(MOSS, .52, GLD), udaybhan=(YELLOW, .88, MAD), kanhoji=('#f3ead4', .92, MAD), moropant=('#86a9c6', 1.08, '#f3ead4'), firangoji=(INDIGO, .66, GLD), shaistakhan=('#a7c79a', 1.22, FOREST), dharavarsha=('#7a1a1e', .88, GLD), kadambavasa=('#6b2a5a', .86, GLD),
              devabhata=('#5a4630', .74, '#c98a3a'), ratipala=(FOREST, .92, GLD), ranamalla=('#7a4a26', .78, GLD), alauddin=('#3a2230', 1.10, GLD))      # cloth, length, hem
for k, (c, cut, _) in SKIRTS.items():
    if cut > .8: GEAR[k]['dhoti'] = c; GEAR[k]['boot'] = (*GEAR[k]['boot'][:2], c)      # what shows below or beside the coat is of the same cloth
SIZES = {'rajaraja': .77, 'rajendra': .77, 'cholasailor': .73, 'krishnadevarayafoot': .76, 'stonecutter': .72, 'axeman': .73, 'miner': .72, 'muhammadkhan': .75, **{k: .75 for k in ('timmarasu', 'figueiredo', 'virabhadra', 'rautaraya', 'killedar', 'suryajikakde', 'kondaji', 'annajidatto', 'suryaji', 'udaybhan', 'kanhoji', 'moropant', 'firangoji', 'shaistakhan', 'ranapunja', 'dharavarsha', 'kadambavasa', 'devabhata', 'paranjothi', 'ratipala', 'ranamalla', 'alauddin', 'surjanhada', 'forestking', 'puriking', 'chanakya')}, 'chandbibi': .76, 'tanaji': .76, 'jaimal': .77, 'patta': .75, 'jaja': .75}
for _c in LANDS: GEAR.update(_c.FOOT_GEAR); SIZES.update(_c.FOOT_SIZES)
WORKERS = {'stonecutter': 'mine', 'axeman': 'attack', 'miner': 'mine'}      # what each does all day
KIN = dict(rajaraja='swordsman', rajendra='swordsman', cholasailor='swordsman', muhammadkhan='swordsman', axeman='villager', miner='villager', krishnadevarayafoot='swordsman', timmarasu='villager', figueiredo='matchlockman', virabhadra='swordsman', rautaraya='swordsman', stonecutter='villager', chanakya='villager', chandbibi='swordsman', tanaji='swordsman', jaimal='swordsman', patta='swordsman', jaja='swordsman', ranapunja='archer', forestking='archer', dharavarsha='archer', kadambavasa='cholaguard', suryajikakde='cholaguard',
           **{k: 'swordsman' for k in ('killedar', 'kondaji', 'annajidatto', 'suryaji', 'udaybhan', 'kanhoji', 'moropant', 'firangoji', 'shaistakhan', 'devabhata', 'paranjothi', 'ratipala', 'ranamalla', 'alauddin', 'surjanhada', 'puriking')})      # whose movements they share
for _c in LANDS: KIN.update(_c.FOOT_KIN)
FALL = tuple(k for _c in LANDS for k in _c.COMMON)      # common people of the two campaigns: they can fall
SPARED = tuple(k for k in KIN if k not in WORKERS and k != 'cholasailor' and k not in FALL)      # nobody sees them dying: struck, they only reel

for k, v in KIN.items():
    pe.KIN[k] = pe.KIN.get(v, v); pe.SETS[k] = [q for q in pe.SETS[v] if not (k in SPARED and q[0] in ('die', 'rot'))]
    for table in (pe.TIMES, pe.TWIN):
        if v in table: table[k] = table[v]
for _c in LANDS: _c.foot_sets(pe, mv)
pe.SETS['chanakya'] = [('idle', 12, '', lambda i, n: teacher(i, n)), ('walk', pe.NW, '', None), ('hurt', 2, '', lambda i, n: teacher(0, 12, 14 - 6 * i))]; pe.TIMES['chanakya'] = {'idle': 6.4}; pe.TWIN['chanakya'] = {}      # he never lifts a hand against anybody
pe.SETS['timmarasu'], pe.TIMES['timmarasu'], pe.TWIN['timmarasu'] = pe.SETS['chanakya'], pe.TIMES['chanakya'], {}      # the minister speaks and does not fight
for who, work in WORKERS.items():      # a worker stands, walks and works: a stonecutter breaks stone with his long hammer
    pe.SETS[who], pe.TWIN[who], _n = [], {}, 0
    for q in (next(s for s in pe.SETS['villager'] if s[0] == a) for a in ('idle', 'idle2', 'walk', work, 'hurt', 'die', 'rot')):
        pe.SETS[who].append(q); o = mv.V[q[0]][2] if q[0] in mv.V else range(q[1]); pe.TWIN[who].update({_n + i: _n + list(o).index(x) for i, x in enumerate(o) if list(o).index(x) != i}); _n += q[1]
pe.TIMES['axeman'] = pe.TIMES['miner'] = pe.TIMES['stonecutter'] = {a: x for a, x in pe.TIMES['villager'].items() if a in ('idle', 'idle2')}
def shortblade(ha):
    """A sailor's blade: short, broad towards the point, a plain wooden grip."""
    g = joint(ha, (0, 0, -.018)); st = mat('#cfd8d8', .35, .3); rod((-.050, 0, 0), (.040, 0, 0), .0125, mat('#5a3820', .8), g, seg=8); box(.014, .020, .070, (.044, 0, 0), mat('#8a6a34', .5, .4), g); v = []
    for x, w, t_ in ((.05, .019, .0070), (.20, .022, .0065), (.31, .028, .0055), (.365, .020, .004), (.395, .004, .002)): v += [(x, 0, w), (x, t_, 0), (x, 0, -w), (x, -t_, 0)]
    mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(len(v) // 4 - 1) for i in range(4)], st, g, smooth=False); return g


pe.OWN = (*pe.OWN, *KIN); ma.SIZES.update(SIZES); ma.JOB = JOB; X.SIZE = SIZES[WHO_]; pe.WHAT = WHO_
for _c in LANDS:
    if WHO_ in getattr(_c, 'FOOT_ROOM', {}): X.SW, X.SH, X.SAX, X.SAY = X.fit(*_c.FOOT_ROOM[WHO_])
gu.ARMS.update(rajaraja={'sword': ma.khanda()}, rajendra={'sword': ma.khanda()}, cholasailor={'sword': shortblade}, muhammadkhan={'sword': gu.sabre}, krishnadevarayafoot={'sword': ma.khanda()}, figueiredo=gu.ARMS['matchlockman'], virabhadra={'sword': ma.khanda()}, rautaraya={'sword': ma.khanda(True)}, stonecutter={'pick': vi.sledge}, killedar={'sword': gu.sabre}, kondaji={'sword': ma.firangi()}, annajidatto={'sword': gu.sabre}, chandbibi={'sword': ma.firangi(True)}, tanaji={'sword': ma.firangi()}, jaimal={'sword': ma.khanda()}, patta={'sword': ma.khanda()}, jaja={'sword': ma.khanda(True)}, suryaji={'sword': ma.firangi()}, udaybhan={'sword': ma.khanda()}, kanhoji={'sword': ma.firangi(True)}, moropant={'sword': ma.firangi(True)}, firangoji={'sword': ma.firangi()}, shaistakhan={'sword': gu.sabre},
               devabhata={'sword': ma.khanda(True)}, paranjothi={'sword': ma.khanda(True)}, ratipala={'sword': ma.khanda()}, ranamalla={'sword': ma.khanda(True)}, alauddin={'sword': gu.sabre}, surjanhada={'sword': ma.khanda(True)}, puriking={'sword': ma.khanda(True)})

for _c in LANDS: gu.ARMS.update(_c.foot_arms(ma, gu))

def teacher(i, n, back=0):
    """Chanakya at rest: he looks about, lifts a hand and makes his point, and lets it sink again."""
    v = lambda c, w: max(0., 1 - abs(i - c) / w); k = v(5, 3.2); k = k * k * (3 - 2 * k); beat = 10 * k * math.sin(i * 1.9); look = 16 * math.sin(2 * math.pi * i / n)
    return pe.P(**{**pe.STAND, 'sp': 9 - 3 * k - back, 'hy': 4 + look * (1 - k), 'head': 3 - 5 * k - back * .4}, aR=(4 + 44 * k, 9 + 6 * k, -12), eR=18 + 74 * k + beat, aL=(16, 10, -14), eL=62)


def face_veil(hd):
    """White cloth from below the eyes over nose and mouth down to the breast."""
    n, m, v, c = 36, 16, [], []
    for j in range(m + 1):
        t = j / m
        for i in range(n + 1):
            a = R(-98 + 196 * i / n); s = math.cos(a); z = -.0035 + .006 * max(0, s) ** 6 - .165 * t; f = math.sin(a * 11 + 3 * t) * t; r = 1 + .035 * f
            v.append((-.004 + (.080 + .017 * max(0, s) ** 8 * max(0, 1 - 2.5 * t) - .004 * t) * r * s, (.064 + .012 * t) * r * math.sin(a), z)); c.append(C(GLD) if j >= m - 1 else C(PALE) * (1 - .22 * max(0, -f)))
    w = n + 1; mesh(v, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)], mat('#ffffff', .9, vcol=True), hd, cols=c)


def mail_rows(dark='#4a545e', light='#aab4b9'):
    """Rows of rings for a skirt of mail, as fine as its cloth has points (96 round)."""
    def f(u, d):
        s, k = round(u * 96), int(d / .0085); return C(dark) if (s + 2 * (k // 2 % 2)) % 4 == 0 else C(light) * (1.12 if k % 2 else .86)
    return f


def robed(cloth, over, cut=1.28, short=.62, hem=GLD, band=None):
    """A long robe or coat and, over it, the skirt of the armour, both laid anew in every picture."""
    def after(J, p, *a):
        old = J.pop('robe', None)
        if old: bpy.data.objects.remove(old)
        ma.skirt(J, p, *a, look=lambda u, q: C(cloth), cut=cut, hem=hem, band=band or cloth)
        if 'skirt' not in J: return
        J['robe'] = J.pop('skirt'); ma.skirt(J, p, *a, look=over, cut=short, hem=GLD, band=GLD); me = J['skirt'].data; n = [v.normal.copy() for v in me.vertices]; mid = sum((v.co for v in me.vertices), Vector()) / len(n)
        k = 1 if sum((v.co - mid).dot(q) for v, q in zip(me.vertices, n)) > 0 else -1
        for v, q in zip(me.vertices, n): v.co += q * (.016 * k)
    return after


SAFFRON_ = vi.SAFFRON
_dress = gu_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd); gold = mat('#f0b030', .3, .6)
    if role not in KIN: return
    if role in ('krishnadevarayafoot', 'timmarasu', 'figueiredo', 'virabhadra', 'rautaraya', 'stonecutter'): vijayanagara(J, role, sp, pel, hd, gold)
    elif role != 'chandbibi': men(J, role, sp, pel, hd, gold)
    else:
        for o in list(J['shield'].children): bpy.data.objects.remove(o)      # sword only
        mo.veil(J); face_veil(hd); J['after'] = robed(ROBE, mail_rows(), band='#2f6a50')
        loft([(.032, .080, .067, -.004), (.050, .082, .068, -.005), (.078, .074, .062, -.006), (.102, .050, .044, -.010), (.116, .012, .012, -.012)], mat('#e9ddc2', .9), hd, sub=4, seg=24)      # a plain cloth over hair and brow: no red line in the hair, no jewel on the forehead
        for q in 'LR':
            for z, r in ((-.150, .0225), (-.136, .0240)): tube(ringpts(r, r - .001, z, n=14), .0046, gold, J['el' + q], closed=True, seg=5)
gu.dress = dress


def moustache(hd):
    """A full moustache, its ends turned up."""
    for y in (1, -1): tube([(.079, y * .003, -.030), (.077, y * .022, -.033), (.066, y * .042, -.024), (.058, y * .054, -.008)], [.0085, .0100, .0075, .0025], mat('#1d120e', .8), hd, seg=7)


def vijayanagara(J, role, sp, pel, hd, gold):
    """The people of Emperor Krishnadevaraya's campaign; the parts are in vijaya.py."""
    if J.get('shield') and KIN[role] == 'swordsman':
        for o in list(J['shield'].children_recursive): bpy.data.objects.remove(o)
        ma.dhal(J['shield'], .152)
    skirt = lambda look, cut, hem, band: (lambda J, p, *a: ma.skirt(J, p, *a, look=look, cut=cut, hem=hem, band=band))
    if role == 'krishnadevarayafoot': vi.emperor(J, sp, pel, hd, moustache); J['after'] = skirt(vi.rose_skirt, 1.06, GLD, SAFFRON_)
    if role == 'timmarasu': vi.minister(J, sp, pel, hd)
    if role == 'stonecutter': vi.stonecutter(J, sp, pel, hd)
    if role == 'figueiredo':      # paned skirt of the doublet; belt horn and flasks as a matchlock man has them
        gu_dress(J, 'matchlockman', sp, pel, hd); vi.captain(J, sp, pel, hd); arms, look = J['after'], lambda u, q: C('#e3b45c') if (u * 14) % 1 < .36 else C('#6a1f22')
        def after(J, p, *a): arms(J, p, *a); ma.skirt(J, p, *a, look=look, cut=.46, hem='#e3b45c', band='#3a2416')
        J['after'] = after
    if role == 'virabhadra':      # a circlet of gold with a green stone, large rings, a broad saffron sash
        tube(ringpts(.080, .070, .046, .008, n=28, cx=-.004), .0085, gold, hd, closed=True, seg=7); ball(.0170, gold, hd, (.082, 0, .054), (.5, 1, 1.4), seg=10); ball(.0100, mat('#1f8f5a', .2), hd, (.090, 0, .054), (.5, 1, 1.3), seg=8); vi.sash(pel, '#d8641a')
        for y in (1, -1): ball(.0150, gold, hd, (.004, y * .071, -.034), (.7, .7, 1.1), seg=9)
        for q in 'LR': tube(ringpts(.0425, .0415, -.052, n=16), .0085, gold, J['arm' + q], closed=True, seg=6)
    if role == 'rautaraya':      # an old wound over the brow, a chain of office, a wine-red sash
        vi.sash(pel, '#7a2a1c'); beads([on(a, .262 - .085 * ((1 + math.cos(R(a))) / 2) ** 1.6, .030) for a in range(-120, 121, 9)], .0105, (GLD, GLD, '#b0202a'), sp, .012); ball(.021, gold, sp, on(0, .172, .036), (.5, 1, 1.1), seg=10)


def pointed(cloth, cut, hem, deep=.085, n=6):
    """The coat whose skirt hangs down in n points."""
    def after(J, p, *a):
        ma.skirt(J, p, *a, look=lambda u, q: C(cloth), cut=cut * .72, hem=hem, band=hem)
        if 'skirt' not in J: return
        for i, v in enumerate(J['skirt'].data.vertices): f, w = (i // 96) / 30, (i % 96) / 96 * n % 1; v.co.z -= deep * pe.SCALE * f ** 1.6 * (1 - abs(2 * w - 1))
    return after


def men(J, role, sp, pel, hd, gold):
    """What each of the men has of his own."""
    if J.get('shield') and KIN[role] == 'swordsman':
        for o in list(J['shield'].children_recursive): bpy.data.objects.remove(o)
        if role not in ('annajidatto', 'moropant', 'shaistakhan', 'alauddin', 'surjanhada', *(k for _c in LANDS for k in _c.FOOT_GEAR)): ma.dhal(J['shield'], .152)
    for _c in LANDS:
        if role in _c.FOOT_GEAR: _c.foot(J, role, sp, pel, hd); return
    if role == 'chanakya':
        for q in [o for o in J['root'].children_recursive if o.type == 'MESH' and o.data.materials and o.data.materials[0] == gold]: bpy.data.objects.remove(q)      # no gold on him
        for o in list(hd.children):      # shaved: the common hair and the wrap go
            if o.type == 'MESH' and o.data.materials and len(o.data.vertices):
                m = sum((o.matrix_basis @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
                if (o.data.materials[0] == mat('#8d867c', .6) and m.x < .040) or (o.data.materials[0] in (mat(TEAM, .8), mat('#9c009c', .9), mat('#efe6cf', .7), mat(GLD, .7)) and m.z > .02) or (o.data.color_attributes and m.x < -.066): bpy.data.objects.remove(o)
        jet = mat('#5e5750', .7); q = spline([(-.050, .0, .088), (-.074, .004, .092), (-.096, .012, .060), (-.104, .020, .010), (-.108, .026, -.050)], 5); tube([tuple(p) for p in q], [.010 + .006 * math.sin(math.pi * k / (len(q) - 1)) - .006 * k / (len(q) - 1) for k in range(len(q))], jet, hd, seg=8)
        for y in (1, -1): tube([(.056, y * .030, -.020), (.050, y * .034, -.040), (.044, y * .030, -.052)], .0034, mat('#7c4526', .8), hd, seg=5)      # deep lines beside the mouth
        pat = lambda x, d: C('#d8c8a0') if x < .08 or x > .92 else C('#f8f2e2')
        pe.ribbon([on(a, z, g) for a, z, g in ((22, -.090, .040), (26, .010, .032), (32, .100, .026), (46, .185, .022), (74, .246, .022), (110, .272, .024), (180, .266, .026), (250, .272, .024), (286, .246, .022), (312, .190, .022), (328, .120, .026), (334, .050, .032))], .118, pat, sp, .014, 3, nx=17)      # round both shoulders, one end longer
        g = joint(J['elL'], (.030, -.006, -.150)); g.rotation_euler = (0, R(8), R(6)); box(.030, .150, .034, (0, 0, 0), mat('#e3cf9a', .9), g)      # palm leaves between two boards, tied twice
        for z in (.021, -.021): box(.034, .158, .008, (0, 0, z), mat('#7a4522', .6), g)
        for y in (-.040, .040): box(.038, .008, .052, (0, y, 0), mat('#b3341c', .8), g)
        return
    if role in SKIRTS: c, cut, h = SKIRTS[role]; J['after'] = lambda J, p, *a: ma.skirt(J, p, *a, look=chola_silk(role == 'rajendra') if role in ('rajaraja', 'rajendra') else lambda u, q: C(c), cut=cut, hem=h, band=h if role not in ('devabhata',) else c)
    if role in ('dharavarsha', 'devabhata'): c, cut, h = SKIRTS[role]; J['after'] = robed(c, mail_rows('#4a3c22', '#cfae58') if role == 'dharavarsha' else mail_rows(), cut, .36, h)
    if role == 'killedar':      # mail to the hip over the long coat, steel on the forearms
        c, cut, h = SKIRTS[role]; J['after'] = robed(c, mail_rows(), cut, .34, h); st = mat('#c3ccd0', .32, .45)
        for q in 'LR': loft([(.030, .020, .018, -.012), (.0, .037, .036, -.004), (-.050, .039, .037, .001), (-.110, .032, .031, .002), (-.160, .0265, .0255)], st, J['el' + q], sub=3, seg=16)
    if role == 'muhammadkhan':      # steel on the forearms, a broad wine-red sash, the keys of the fort
        st, iron = mat('#c3ccd0', .32, .45), mat('#8f979c', .35, .6); vi.sash(pel, '#8a2430')
        for q in 'LR': loft([(.030, .020, .018, -.012), (.0, .037, .036, -.004), (-.050, .039, .037, .001), (-.110, .032, .031, .002), (-.160, .0265, .0255)], st, J['el' + q], sub=3, seg=16)
        g = joint(pel, (.092, -.118, .010)); tube(ringpts(.026, .026, 0, n=16), .0050, iron, g, closed=True, seg=5); g.rotation_euler = (R(80), 0, R(35))
        for k in range(3): q = joint(g, (.020 * math.sin(k - 1), -.024, .004 * k)); q.rotation_euler = (0, 0, R(-20 + 20 * k)); rod((0, 0, 0), (0, -.080, 0), .0052, iron if k % 2 else gold, q, seg=6); box(.020, .018, .007, (.011, -.070, 0), iron if k % 2 else gold, q)
    if role == 'axeman':      # a coil of rope from the shoulder to the hip
        hemp = mat('#c9ab70', .95)
        for k in range(3): tube([on(a, z + .0085 * k, .026 + .004 * (k % 2)) for a, z in ((-28, .262), (0, .205), (30, .140), (62, .070), (92, .035), (125, .050), (155, .105), (180, .165), (205, .220), (235, .262), (270, .285), (305, .285))], .0070, hemp, sp, closed=True, seg=6)
        g = joint(sp, (-.125, -.020, .120)); g.rotation_euler = (R(30), R(4), 0); rod((0, 0, -.22), (0, 0, .30), .0130, mat('#8a5a30', .8), g, seg=8); st = mat('#aab4b8', .35, .4); box(.030, .044, .050, (0, 0, .265), st, g); mesh([(x, -y, z) for y, w, h in ((.02, .012, .024), (.115, .003, .060)) for x in (-w, w) for z in (.265 - h, .265 + h)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)], st, g, smooth=False)      # his axe on his back, while it is not in his hands
        belt, last = list(g.children_recursive), J['after']
        def after(J, p, d, anim, i, item):
            last(J, p, d, anim, i, item)
            for o in belt: o.hide_render = item == 'axe'
        J['after'] = after
    if role == 'miner':      # an empty basket for earth on his back, on two cords
        g = joint(sp, (-.150, 0, .130)); g.rotation_euler = (0, R(-96), 0); dyed([(.060, .118, .118), (.040, .120, .120), (.005, .100, .100), (-.030, .052, .052)], pe.weave('check', 16, .030, '#c8954a', '#8a5a24', '#6d4014'), g, n=1, amp=0, dark=0, seg=64); tube(ringpts(.119, .119, .060, n=24), .0095, mat('#7a4a1c', .8), g, closed=True, seg=6)
        for y in (1, -1): tube([(-.105, y * .062, .205), (-.02, y * .082, .285), (.075, y * .078, .235), (.095, y * .085, .150), (.030, y * .125, .085), (-.085, y * .085, .070)], .0062, mat('#c9ab70', .9), sp, seg=6)
    if role in WORKERS: return
    if role == 'udaybhan':      # four plates and steel sleeves
        st = mat('#c3ccd0', .32, .45)
        for q in 'LR': loft([(.030, .020, .018, -.012), (.0, .037, .036, -.004), (-.050, .039, .037, .001), (-.110, .032, .031, .002), (-.160, .0265, .0255)], st, J['el' + q], sub=3, seg=16)
        for a0 in (-34, 34, 146, 214):
            n, m = 8, 5; w = n + 1; v = [on(a0 - 27 + 54 * i / n, .055 + .145 * j / m, .034) for j in range(m + 1) for i in range(w)]; mesh(v, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)], st, sp)
            e = [v[i] for i in range(w)] + [v[j * w + n] for j in range(1, m + 1)] + [v[m * w + i] for i in range(n - 1, -1, -1)] + [v[j * w] for j in range(m - 1, 0, -1)]; tube(e, .0068, gold, sp, closed=True, seg=5); ball(.014, gold, sp, on(a0, .128, .038), seg=8)
    if role == 'surjanhada':
        J['after'] = pointed(TEAL, .84, OLDGOLD); s = joint(sp, (-.100, .010, .120)); s.rotation_euler = (0, R(-4), 0); ma.dhal(s, .145, True)
        for q in (1, -1): ball(.0095, mat('#fdf8ea', .25), hd, (.004, q * .071, -.026), seg=8); ball(.0055, gold, hd, (.004, q * .071, -.013), seg=6)
    if role == 'kondaji':      # a straight brass trumpet across his back, on a red cord
        s = joint(sp, (-.105, .0, .130)); s.rotation_euler = (R(-38), R(-4), 0); br = mat('#d8a23a', .3, .6); rod((0, 0, -.27), (0, 0, .20), .0105, br, s, .014, seg=10); loft([(.20, .014, .014), (.25, .024, .024), (.29, .044, .044), (.305, .058, .058)], br, s, sub=3, seg=18)
        for z in (-.10, .06): ball(.020, br, s, (0, 0, z), (1, 1, .7), seg=10)
        tube([on(a, z, .030) for a, z in ((150, .235), (110, .262), (70, .235), (30, .170), (0, .110), (-40, .055), (-90, .040), (-150, .060))], .0070, mat('#a5281a', .8), sp, seg=6)
    if role == 'annajidatto':      # two account books bound in red cloth and a reed pen in his sash
        g = joint(pel, (.082, .062, .058)); g.rotation_euler = (R(-14), R(12), R(20)); box(.030, .085, .120, (0, 0, .020), mat('#9a2a1c', .8), g); box(.024, .078, .110, (.028, .004, .034), mat('#f1e6c8', .9), g); rod((.0, -.050, -.02), (.0, -.050, .13), .0065, mat('#5a3820', .7), g, seg=6)
    if role == 'moropant':      # the pen case and a rolled letter in his sash
        g = joint(pel, (.088, .060, .060)); g.rotation_euler = (R(-20), R(14), 0); rod((0, 0, -.05), (0, 0, .11), .012, mat('#5a2418', .5), g, seg=8); ball(.014, gold, g, (0, 0, .11), seg=8); rod((-.004, .030, -.04), (-.004, .030, .13), .015, mat('#f3ead2', .9), g, seg=10)
    if role == 'shaistakhan':      # a small embroidered cap, grey hair below it
        for o in list(hd.children):      # the common head cloth of people.py goes
            if o.type == 'MESH' and o.data.materials and o.data.materials[0] in (mat('#9c009c', .9), mat(TEAM, .8), mat(GLD, .7)) or o.type == 'MESH' and len(o.data.vertices) and sum(v.co.x for v in o.data.vertices) / len(o.data.vertices) < -.068: bpy.data.objects.remove(o)
        loft([(.030, .080, .069, -.006), (.056, .080, .068, -.006), (.088, .070, .060, -.008), (.110, .044, .038, -.010), (.120, .004, .004, -.010)], mat('#f7f2e6', .9), hd, sub=4, seg=24); tube(ringpts(.0810, .0700, .034, n=26, cx=-.006), .0050, gold, hd, closed=True, seg=5); tube(ringpts(.0808, .0690, .054, n=26, cx=-.006), .0040, mat(FOREST, .8), hd, closed=True, seg=5)
    if role == 'ranapunja':      # a feather that a peacock has shed
        loft([(0, .003, .003, 0), (.07, .004, .006, -.010), (.12, .006, .018, -.026), (.155, .006, .022, -.040), (.185, .003, .010, -.056)], mat('#2f7d4a', .6), hd, loc=(-.02, .040, .080), sub=3, seg=10); ball(.013, mat('#1f4fa0', .4), hd, (-.050, .040, .232), (.6, 1, 1.1), seg=10); ball(.007, mat('#c98a2a', .4), hd, (-.044, .040, .232), (.6, 1, 1.1), seg=8)
    if role == 'forestking':      # rows of beads on the breast, belt and armlets of leather and bronze, a flower and a hawk's feather
        bark, bronze = mat(BARK, .7), mat('#c98a3a', .35, .5)
        for dp, col, z in ((.030, ('#f3ead4', '#f3ead4', '#c8301f'), .0125), (.078, ('#e0a52c',), .0105)): beads([on(a, .276 - dp * ((1 + math.cos(R(a))) / 2) ** 1.5, .024) for a in range(-126, 127, 11)], z, col, sp, .012)
        for z in (.012, .030, .048): tube([on(a, z, .025) for a in range(0, 360, 12)], .0115, bark, sp, closed=True, seg=6)
        for a in range(0, 360, 24): ball(.0085, bronze, sp, on(a, .030, .037), seg=7)
        ball(.026, bronze, sp, on(0, .030, .036), (.5, 1.2, 1), seg=12)
        for q in 'LR':
            for z, r in ((-.050, .0400), (-.066, .0392)): tube(ringpts(r, r - .001, z, n=16), .0072, bronze if z < -.06 else bark, J['arm' + q], closed=True, seg=6)
        for k in range(6): a = 2 * math.pi * k / 6; ball(.0165, mat('#f2c21c', .6), hd, (.030 + .021 * math.cos(a), .070, .066 + .021 * math.sin(a)), (1, .5, 1), seg=8)
        ball(.0115, mat('#a5521a', .6), hd, (.030, .080, .066), seg=8)
        loft([(0, .003, .003, 0), (.05, .004, .012, -.010), (.10, .005, .018, -.024), (.15, .004, .015, -.044), (.18, .002, .004, -.058)], mat('#e9dcc0', .7), hd, loc=(-.030, -.036, .080), sub=3, seg=10)
        for z, x in ((.075, -.017), (.110, -.028), (.145, -.042)): tube([(-.030 + x, -.036 - .017, .080 + z), (-.030 + x + .006, -.036, .086 + z), (-.030 + x, -.036 + .017, .080 + z)], .0050, mat('#5a3820', .7), hd, seg=5)
    if role == 'puriking':      # pearls in long strings, a jewel in the turban, rings in the ears
        for dp in (.040, .070, .105): beads([on(a, .266 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .025) for a in range(-120, 121, 9)], .0088, ('#fdf8ea',), sp, .010)
        ball(.0125, mat('#1f8a88', .2), sp, on(0, .152, .030), (.6, 1, 1.2), seg=10); ball(.0165, gold, hd, (.084, 0, .066), (.5, 1, 1.3), seg=10); ball(.0100, mat('#1f8a88', .2), hd, (.092, 0, .066), (.5, 1, 1.3), seg=8)
        for q in (1, -1): ball(.0125, gold, hd, (.004, q * .071, -.032), (.7, .7, 1.1), seg=8)
        for q in 'LR': tube(ringpts(.0405, .0395, -.052, n=16), .0085, gold, J['arm' + q], closed=True, seg=6)
    if role in ('rajaraja', 'rajendra'): chola_crown(hd, role == 'rajendra')
    if role == 'rajendra':      # the son: wine-red cloth to the ankle, a broad collar of gold with green stones, a pale cloth across the breast, no beard
        for z, w in ((.250, .012), (.236, .010), (.222, .009)): tube([on(a, z - .055 * ((1 + math.cos(R(a))) / 2) ** 1.5, .024) for a in range(0, 360, 12)], w, gold, sp, closed=True, seg=6)
        beads([on(a, .196 - .060 * ((1 + math.cos(R(a))) / 2) ** 1.5, .028) for a in range(-110, 111, 14)], .0105, ('#1f8f5a', '#fdf8ea'), sp, .012)
        for z in (.014, .032): tube([on(a, z, .025) for a in range(0, 360, 12)], .0085, gold, sp, closed=True, seg=6)
        ball(.030, gold, sp, on(0, .034, .040), (.5, 1.3, 1.1), seg=12); ball(.013, mat('#1f8f5a', .2), sp, on(0, .034, .056), seg=8)
        for q in 'LR':
            for z, r in ((-.046, .0415), (-.061, .0410), (-.076, .0400)): tube(ringpts(r, r - .001, z, n=16), .0082, gold, J['arm' + q], closed=True, seg=6)
    if role == 'rajaraja':      # gold at neck, arms and waist, pearls, as the kings and nobles of the Chola paintings and bronzes; the crown is ours
        for dp in (.060, .115): beads([on(a, .266 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .025) for a in range(-120, 121, 9)], .0090, ('#fdf8ea',), sp, .010)
        ball(.0135, mat('#a3201f', .2), sp, on(0, .150, .030), (.6, 1, 1.2), seg=10)
        for z in (.016, .032): tube([on(a, z, .025) for a in range(0, 360, 12)], .0085, gold, sp, closed=True, seg=6)
        ball(.024, gold, sp, on(0, .025, .038), (.5, 1.2, 1.1), seg=12); ball(.011, mat('#a3201f', .2), sp, on(0, .025, .052), seg=8)
        for q in (1, -1): ball(.0130, gold, hd, (.004, q * .071, -.032), (.7, .7, 1.3), seg=8)
        for q in 'LR':
            for z, r in ((-.046, .0410), (-.060, .0400)): tube(ringpts(r, r - .001, z, n=16), .0085, gold, J['arm' + q], closed=True, seg=6)
    if role == 'cholasailor':      # a coil of coir rope over one shoulder; no gold but the ring in his ear
        hemp = mat('#c4a468', .95)
        for k in range(3):
            e = .011 * k; tube([on(a, z + e, .028 + .004 * (k % 2)) for a, z in ((-28, .262), (0, .205), (30, .140), (62, .070), (92, .035), (125, .050), (155, .105), (180, .165), (205, .220), (235, .262), (270, .285), (305, .285))], .0088, hemp, sp, closed=True, seg=6)
    if role == 'devabhata': tube(ringpts(.050, .047, -.045, n=16), .012, mat('#e9dfc6', .95), J['armL'], closed=True, seg=6); tube(ringpts(.050, .047, -.062, n=16), .010, mat('#e9dfc6', .95), J['armL'], closed=True, seg=6)      # an old wound, bound up
    for q in 'LR':
        for z, r in ((-.150, .0245), (-.134, .0262)): tube(ringpts(r, r - .001, z, n=14), .0048, gold, J['el' + q], closed=True, seg=5)
    if role == 'tanaji':      # a coil of rope from the right shoulder to the left hip
        J['after'] = robed(OCHRE, mail_rows(), .56, .34, MAD); hemp = mat('#c9ab70', .95)
        for k in range(4):
            e = .0085 * k; tube([on(a, z + e, .030 + .004 * (k % 2)) for a, z in ((-28, .262), (0, .205), (30, .140), (62, .070), (92, .035), (125, .050), (155, .105), (180, .165), (205, .220), (235, .262), (270, .285), (305, .285))], .0070, hemp, sp, closed=True, seg=6)
    if role == 'jaimal':
        J['after'] = robed(WHITE, mail_rows('#4a3c22', '#cfae58'), .95, .40, GLD, '#c8452a')
        for dp in (.085, .115): beads([on(a, .262 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .026) for a in range(-120, 121, 20)], .0072, ('#fdf8ea',), sp, .015)
    if role == 'patta':
        J['after'] = robed(KESAR, mail_rows(), .95, .40, GLD, '#a5281a')
        loft([(0, .004, .004, .0), (.030, .008, .012, -.004), (.070, .010, .015, -.020), (.105, .006, .009, -.044), (.120, .002, .003, -.060)], mat('#fdf8ea', .7), hd, loc=(.030, .0, .120), sub=3, seg=10)
    if role == 'jaja':
        J['after'] = robed(DUSK, lambda u, q: C('#93a7c4') if (round(u * 96) // 2 + int(q / .017)) % 4 == 0 else C(DUSK) * 1.15, .74, .36); iron = mat('#8f979c', .35, .6); g = joint(pel, (.092, -.118, .010)); tube(ringpts(.026, .026, 0, n=16), .0045, iron, g, closed=True, seg=5); g.rotation_euler = (R(80), 0, R(35))
        for k in range(4):
            q = joint(g, (.020 * math.sin(k - 1.5), -.024, .004 * k)); q.rotation_euler = (0, 0, R(-24 + 16 * k)); rod((0, 0, 0), (0, -.070, 0), .0046, iron if k % 2 else gold, q, seg=6); box(.018, .016, .006, (.010, -.062, 0), iron if k % 2 else gold, q); ball(.0095, iron if k % 2 else gold, q, (0, -.002, 0), (1, 1, .5), seg=8)


def chola_crown(hd, son):
    """Plain gold crowns without any figure or sign. The father: high, in four tiers that grow narrower, a rounded top. The son: a broad brow band with upright leaves, and the hair bound high above it in gold rings."""
    gold, jet, red, green = mat('#f0b030', .3, .6), mat('#15100e', .8), mat('#b0202a', .25), mat('#1f8f5a', .2)
    ball(.074, jet, hd, (-.012, 0, .036), (1.02, .93, .82), seg=18)
    for y in (1, -1): tube([(-.030, y * .062, .010), (-.052, y * .070, -.034), (-.058, y * .078, -.082)], [.017, .018, .008], jet, hd, seg=8); tube(ringpts(.016, .006, 0, n=14, cx=.004, cy=y * .073)[:0] or [(.004 + .015 * math.cos(a), y * .073, -.040 + .018 * math.sin(a)) for a in np.linspace(0, 6.28, 15)], .0062, gold, hd, seg=6)
    for z, w in ((.046, .0115), (.068, .0085)): tube(ringpts(.087, .077, z, .010, n=30, cx=-.004), w, gold, hd, closed=True, seg=7)
    for k in range(-4, 5): g = R(k * 21); ball(.0085, (green if son else red) if k % 2 == 0 else mat('#fdf8ea', .4), hd, (.093 * math.cos(g) - .004, .083 * math.sin(g), .058 + .008 * math.cos(g)), seg=7)
    if son:
        for k in range(-5, 6): g = R(k * 32.7); h = .062 - .003 * abs(k); loft([(0, .005, .015), (h * .5, .005, .019), (h * .85, .004, .010), (h, .002, .002)], gold, hd, loc=(.086 * math.cos(g) - .004, .076 * math.sin(g), .066 + .008 * math.cos(g)), rot=(0, 0, k * 32.7), sub=3, seg=9)
        loft([(.070, .050, .046, -.014), (.105, .036, .034, -.020), (.140, .040, .038, -.024), (.176, .034, .032, -.028), (.200, .012, .011, -.030)], jet, hd, sub=4, seg=18)
        for z, r_ in ((.100, .038), (.114, .036), (.168, .037)): tube(ringpts(r_, r_ - .002, z, n=20, cx=-.022), .0085, gold, hd, closed=True, seg=6)
        ball(.013, gold, hd, (-.030, 0, .208), seg=9)
    else:
        loft([(.060, .077, .068, -.006), (.084, .076, .067, -.007), (.118, .068, .060, -.010), (.152, .056, .050, -.013), (.182, .042, .037, -.016), (.202, .028, .025, -.018), (.212, .010, .009, -.019)], gold, hd, sub=4, seg=26, fold=.045, nfold=13); ball(.016, gold, hd, (-.019, 0, .222), (1, 1, 1.2), seg=10); ball(.007, red, hd, (-.019, 0, .240), seg=8)
        tube(ringpts(.062, .055, .150, n=26, cx=-.013), .0090, gold, hd, closed=True, seg=7)
        for k in range(-3, 4): g = R(k * 30); ball(.0075, red if k % 2 else mat('#fdf8ea', .4), hd, (.068 * math.cos(g) - .013, .060 * math.sin(g), .151), seg=7)
        ball(.017, red, hd, (.076, 0, .086), (.5, 1, 1.3), seg=10)


def chola_silk(son):
    """What the two emperors wear from the waist down; u goes round, q down. The father: white, a red cloth over the hips with a gold border. The son: wine-red with thin woven lines of gold."""
    def father(u, q):
        k = q + .018 * math.cos(2 * math.pi * u * 2)
        return C('#a3201f') if k < .095 else C(GLD) if k < .110 else C('#a3201f') if .235 < q < .247 else C('#f6efe0')
    def lines(u, q): k = q % .078; return C('#d8a640') if q > .05 and k < .0105 else C('#5e0f18') if q > .05 and k < .021 else C('#8a1a24')
    return lines if son else father


def check():
    """Every pose once, without a picture."""
    X.scene(X.SW, X.SH, X.SAX, X.SAY); J = pe.soldier(WHO_); fr = pe.frames_of(WHO_)
    for d in (0, 3):
        for a, i, n, item, keys in fr: pe.apply(J, X.frame_pose(WHO_, a, i, n, keys), d, a, i, item)
    print('ok', WHO_, len(fr), 'pictures in each direction;', len(J['meshes']), 'parts')


if __name__ == '__main__':
    if LOOK: ma.look()
    elif CHECK: check()
    elif SHEET:
        X.assemble(WHO_)
        if WHO_ in WORKERS: manifest(lambda m: m['units'][WHO_]['anims'].update(dict.fromkeys(('attack', 'build'), m['units'][WHO_]['anims'][WORKERS[WHO_]])))
        if 'attack' not in dict((q[0], 1) for q in pe.SETS[WHO_]) and 'tip' in dict((q[0], 1) for q in pe.SETS[WHO_]): manifest(lambda m: m['units'][WHO_]['anims'].update(dict.fromkeys(('attack', 'build'), m['units'][WHO_]['anims']['tip'])))      # a carrier who never strikes: should the game ask, he does his work
        if WHO_ in SPARED: manifest(lambda m: m['units'][WHO_]['anims'].update(die=m['units'][WHO_]['anims']['hurt']))
    else:
        if len(JOB) > 2:
            at = {}; [at.setdefault(f[0], n) for n, f in enumerate(pe.frames_of(WHO_))]
            os.environ['FR'] = JOB[2] if JOB[2] != 'test' else ','.join(str(n) for n in ((at['idle'], at['walk'] + 2, at[WORKERS[WHO_]] + 3, at[WORKERS[WHO_]] + 7) if WHO_ in WORKERS else (at['idle'], at['walk'] + 2, at.get('attack', at.get('tip', at['idle'])) + 2, at.get('attack', at.get('tip', at['idle'])) + 4)))
        X.render_dir(WHO_, int(JOB[1])); print('done', sys.argv[1], ':'.join(JOB))
    if os.path.exists(X.TMP): os.remove(X.TMP)
