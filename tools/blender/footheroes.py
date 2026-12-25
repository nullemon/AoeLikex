"""Heroes who fight on foot: each with a figure of his or her own.

    python3 tools/blender/footheroes.py <outdir> <unit>:<dir>                 one direction, every frame
    python3 tools/blender/footheroes.py <outdir> <unit>:<dir>:<frame,frame>   chosen frames only; "test" picks a few
    python3 tools/blender/footheroes.py <outdir> sheet:<unit>                 all eight directions into the game's sheet
    python3 tools/blender/footheroes.py <outdir> look:<unit,unit>             what is rendered so far, enlarged and at true size (look.png)
    python3 tools/blender/footheroes.py <outdir> check:<unit>                 builds the figure and puts it into every pose; draws nothing
    units: chandbibi, tanaji, jaimal, patta, jaja

Sultana Chand Bibi, about 45. Known: Ferishta, who lived in the Deccan then, writes that she came to the gap in the wall in armour, with a veil and a drawn sword.
Ours: a coat of mail over a long dark green robe, the white veil below the eyes and the shawl over her hair, the straight sword with a basket, her face. The picture
in New York (about 1700) shows her hawking a hundred years later and is no portrait. She wears no crown: she was regent, not queen.
Tanaji Malusare, companion of Shivaji Maharaj, who climbed into Kondhana by night in February 1670. Known: the climb with a rope ladder and the fight. No portrait is known.
Ours: a strong man of about forty, big moustache, ochre coat tucked up for climbing, sleeveless mail, wine-red turban, the coil of rope over his shoulder, straight sword of the Deccan, round shield.
Jaimal Rathore of Merta, about sixty, who held Chittor in 1567 and 1568. Known: fine armour (the court of Akbar noticed it from afar). Ours: gilded mail, full grey beard, saffron turban, white coat.
Patta Chundawat of Kelwa, very young. Ours: the saffron dress in which Rajputs went into a last fight, no beard, mail over it, a steel cap with a white plume, the broad khanda.
Jaja, who held the last gate of Ranthambore in 1301. Ours: an older officer, grey, a dark blue padded coat, straight sword, the keys of the gate at his belt.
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

GEAR = pe.GEAR; ROBE, PALE = '#1f4a38', '#f4eddc'
GEAR['chandbibi'] = dict(skin='#c08a5e', torso='mail', mail=pe.MAIL, sleeve=edged(ROBE, (.012, GLD)), long=ROBE, dhoti=ROBE, nopleat=True, hem=.285, beard=None, tache='none', hat='veil', trim=GLD, shins='boot', boot=('#5a2a1c', GLD, ROBE), girdle=True)
OCHRE, WHITE, KESAR, DUSK = '#c07c28', '#f3ead4', '#e8861c', '#34496b'
GEAR['tanaji'] = dict(skin='#94582f', torso='mail', mail=pe.MAIL, sleeve=OCHRE, long=OCHRE, dhoti=edged('#f3ead2', (.012, MAD)), nopleat=True, hem=.200, beard=None, tache='up', hat='pagri', cloth='#7a1a1e', trim=GLD, shins=None, barefoot=False, baldric=True, dagger=True, torque=True)
GEAR['jaimal'] = dict(skin='#b57c4c', torso='mail', mail=pe.MAILG, sleeve=WHITE, long=WHITE, dhoti=edged(WHITE, (.012, GLD), (.016, MAD)), nopleat=True, hem=.275, beard='full', tache='up', grey=True, hat='pagri', cloth='#f0a020', trim=GLD, shins='boot', boot=('#7a2a18', GLD, WHITE), beads=True, torque=True, baldric=True, dagger=True)
GEAR['patta'] = dict(skin='#bd8152', torso='mail', mail=pe.MAIL, sleeve=KESAR, long=KESAR, dhoti=edged(KESAR, (.012, GLD), (.016, MAD)), nopleat=True, hem=.275, beard=None, tache='none', hat='helmet', metal='#c3ccd0', spire=True, trim=GLD, shins='boot', boot=('#7a1f18', GLD, KESAR), torque=True, beads=True, baldric=True)
GEAR['jaja'] = dict(skin='#a86c40', torso='quilt', coat=(DUSK, '#93a7c4', CRM), edge=GLD, sleeve=DUSK, long=DUSK, dhoti=edged('#e9dfc6', (.012, MAD), (.010, GLD)), nopleat=True, hem=.250, beard='short', tache='droop', grey=True, hat='pagri', plain=True, cloth='#efe6cf', trim='#8a4a2a', shins='greave', baldric=True, dagger=True)
SIZES = {'chandbibi': .76, 'tanaji': .76, 'jaimal': .77, 'patta': .75, 'jaja': .75}
KIN = dict(chandbibi='swordsman', tanaji='swordsman', jaimal='swordsman', patta='swordsman', jaja='swordsman')      # whose movements they share
SPARED = tuple(KIN)      # nobody sees them dying: struck, they only reel

for k, v in KIN.items():
    pe.KIN[k] = pe.KIN.get(v, v); pe.SETS[k] = [q for q in pe.SETS[v] if not (k in SPARED and q[0] in ('die', 'rot'))]
    for table in (pe.TIMES, pe.TWIN):
        if v in table: table[k] = table[v]
pe.OWN = (*pe.OWN, *KIN); ma.SIZES.update(SIZES); ma.JOB = JOB; X.SIZE = SIZES[WHO_]; pe.WHAT = WHO_
gu.ARMS.update(chandbibi={'sword': ma.firangi(True)}, tanaji={'sword': ma.firangi()}, jaimal={'sword': ma.khanda()}, patta={'sword': ma.khanda()}, jaja={'sword': ma.khanda(True)})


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


_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd); gold = mat('#f0b030', .3, .6)
    if role not in KIN: return
    if role != 'chandbibi': men(J, role, sp, pel, hd, gold)
    else:
        for o in list(J['shield'].children): bpy.data.objects.remove(o)      # sword only
        mo.veil(J); face_veil(hd); J['after'] = robed(ROBE, mail_rows(), band='#2f6a50')
        loft([(.032, .080, .067, -.004), (.050, .082, .068, -.005), (.078, .074, .062, -.006), (.102, .050, .044, -.010), (.116, .012, .012, -.012)], mat('#e9ddc2', .9), hd, sub=4, seg=24)      # a plain cloth over hair and brow: no red line in the hair, no jewel on the forehead
        for q in 'LR':
            for z, r in ((-.150, .0225), (-.136, .0240)): tube(ringpts(r, r - .001, z, n=14), .0046, gold, J['el' + q], closed=True, seg=5)
gu.dress = dress


def men(J, role, sp, pel, hd, gold):
    """What each of the men has of his own."""
    for o in list(J['shield'].children): bpy.data.objects.remove(o)
    ma.dhal(J['shield'], .152)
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
        if WHO_ in SPARED: manifest(lambda m: m['units'][WHO_]['anims'].update(die=m['units'][WHO_]['anims']['hurt']))
    else:
        if len(JOB) > 2:
            at = {}; [at.setdefault(f[0], n) for n, f in enumerate(pe.frames_of(WHO_))]
            os.environ['FR'] = JOB[2] if JOB[2] != 'test' else ','.join(str(n) for n in (at['idle'], at['walk'] + 2, at['attack'] + 2, at['attack'] + 4))
        X.render_dir(WHO_, int(JOB[1])); print('done', sys.argv[1], ':'.join(JOB))
    if os.path.exists(X.TMP): os.remove(X.TMP)
