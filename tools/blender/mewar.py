"""Maharana Sanga of Mewar and the four rulers who meet him in his chapters, all on horseback.

    python3 tools/blender/mewar.py <outdir> <unit>:<dir>                 one direction, every frame
    python3 tools/blender/mewar.py <outdir> <unit>:<dir>:<frame,frame>   chosen frames only; "test" picks a few that show him well
    python3 tools/blender/mewar.py <outdir> sheet:<unit>                 all eight directions into the game's sheet
    python3 tools/blender/mewar.py <outdir> look:<unit,unit>             what is rendered so far, enlarged and at true size (look.png)
    python3 tools/blender/mewar.py <outdir> check:<unit>                 builds him and puts him into every pose; draws nothing
    python3 tools/blender/mewar.py <outdir> dye:<unit,unit>              the finished Afghan rider once more with a coat of another colour
    units: sanga, sangascars, ajja, babur, mahmudkhalji, ibrahimlodi, hasankhan, lodihorse (dyed: malwahorse, gujarathorse, mewatihorse)

What is known (docs/writing/figures-needed.md). Maharana Sanga: Sarda 1918 and Tod: very strong, fair, large eyes, one eye lost in youth; in the battle at Khatoli
in 1517 an arm lost and one leg lamed for good. "sanga" is he before that, "sangascars" after it: the empty left sleeve is pinned up, the right leg stays stretched,
the reins lie knotted on the horse's neck. Babur: 44 at Khanwa; long coat, a turban wound round a pointed cap, bow and sabre, after paintings for the Baburnama, about 1590.
Mahmud Khalji: gold-embroidered coat over mail and a white turban, after the Nimatnama of Mandu, about 1500.
Ours: every face; which eye and which leg; the Maharana's dress (saffron turban, padded coat), colours and horse; all of Ibrahim Lodi and Hasan Khan but age and rank.
The player's colour is on the sash, the ring of the shield and the saddle cloth. None of the named is shown dying: in the game they fall back, flee or are taken.
Ajja of the Jhalas, about 50, took the Maharana's place at Khanwa (told by tradition): mail with a red sash and a grey moustache are ours; the umbrella is drawn by the game.
"lodihorse", the Afghan rider: a long padded coat, a wound turban with its end hanging, lance and round shield; dress of the time, the rest is ours. The blue of his coat is
found nowhere else on him, so that "dye" can turn it into the colours of other armies.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); LOOK, SHEET, CHECK = (JOB[0] == q for q in ('look', 'sheet', 'check')); DYE = JOB[0] == 'dye'; WHO_ = JOB[1].split(',')[0] if LOOK or SHEET or CHECK else 'lodihorse' if DYE else JOB[0]
import maratha as ma      # it readies the picture for a rider; from it: the round shield, the straight sword of the Deccan, look()
import pixel_art as X, people as pe, mounted as mo, gunpowder as gu, moves_horse as mh, horse, bury as bu
from core import *
from people import edged, on, beads, dyed, ringpts, weave, C, CRM, GLD, MAD, SAF

SIZES = {'sanga': .78, 'sangascars': .78, 'babur': .75, 'mahmudkhalji': .76, 'ibrahimlodi': .76, 'hasankhan': .77, 'ajja': .77, 'lodihorse': .75}
KIN = dict(sanga='rajput', sangascars='rajput', ibrahimlodi='rajput', hasankhan='rajput', babur='ghuridarcher', mahmudkhalji='savar', ajja='rajput', lodihorse='ghuridlancer')      # whose movements they share
COATS = dict(sanga=horse.WHITE, sangascars=horse.WHITE, babur='#7c4a2a', mahmudkhalji='#2b2422', ibrahimlodi='#6b4022', hasankhan='#4a2a1a', ajja='#7e3416', lodihorse='#5d3a22')
DYES = dict(malwahorse=(285, .42, .72), gujarathorse=(38, .85, 1.15), mewatihorse=(105, .42, .80))      # hue, strength, light of the coat; none of them red: that is the player's colour


def steppe_cloth(field, rim):
    """Appliqued felt: large cream lozenges on a plain field, a broad edge in the owner's colour. No crosses or hooks in it (as in heroes.py)."""
    def cloth(x, h, e, t):
        D = horse.DYE; d = abs((x / .15) % 1 - .5) + abs((h / .13) % 1 - .5); return horse.weave(e, t, ((.012, D['cream']), (.052, D['team']), (.012, D[rim])), horse.pick(d < .13, D['gold'], horse.pick((d > .24) & (d < .37), D['cream'], D[field])))
    return cloth


CLOTHS = dict(sanga=horse.rajput_cloth, sangascars=horse.rajput_cloth, babur=steppe_cloth('madder', 'cream'), mahmudkhalji=horse.king_cloth, ajja=horse.rajput_cloth, lodihorse=steppe_cloth('madder', 'cream'))

GEAR = pe.GEAR; PAD, GREEN, WINE, NIGHT = '#f0e3c2', '#2c5a4c', '#6e1f2c', '#2d2b38'; gilt = lambda n, c: weave('dot', n, .040, c, GLD)
GEAR['sanga'] = dict(skin='#bd8152', torso='quilt', coat=(PAD, '#b5762e', MAD), edge=SAF, sleeve=edged(PAD, (.012, GLD), (.010, MAD)), long=PAD, dhoti=edged(PAD, (.012, GLD), (.022, SAF), (.008, GLD)), nopleat=True, hem=.275,
                     beard='short', tache='up', hat='pagri', cloth=SAF, trim=GLD, shins='boot', boot=('#7a2a18', GLD, PAD), torque=True, beads=True, baldric=True, dagger=True)
GEAR['sangascars'] = dict(GEAR['sanga'])
GEAR['babur'] = dict(skin='#c08a5e', torso='tunic', coat=edged(GREEN, (.012, GLD)), skirt=edged(GREEN, (.012, GLD)), sleeve=edged(GREEN, (.010, GLD)), long=GREEN, dhoti=edged(GREEN, (.014, GLD), (.010, CRM)), nopleat=True, lapel=True, hem=.285,
                     beard='short', tache='droop', hat='pagri', plain=True, cloth='#f1ead8', trim='#c9b98e', quiver=True, shins='boot', boot=('#4a2a1a', GLD, CRM))
GEAR['mahmudkhalji'] = dict(skin='#b57c4c', torso='tunic', coat=edged(gilt(13, WINE), (.012, GLD)), skirt=edged(gilt(13, WINE), (.012, GLD), (.010, CRM)), sleeve=edged(gilt(8, WINE), (.012, GLD)), long=WINE, dhoti=edged(pe.MAIL, (.014, GLD)), nopleat=True, lapel=True, hem=.275,
                     beard='short', tache='droop', hat='pagri', cloth='#f4efe2', trim=GLD, beads=True, baldric=True, dagger=True, shins='boot', boot=('#33201a', GLD, CRM))
GEAR['ibrahimlodi'] = dict(skin='#b98052', torso='mail', mail=pe.MAIL, sleeve=edged('#31517a', (.012, GLD)), long='#31517a', dhoti=edged('#31517a', (.014, GLD), (.010, CRM)), nopleat=True, hem=.275,
                     beard='short', tache='droop', hat='helmet', metal='#b4bdc0', spire=True, trim=GLD, baldric=True, shins='boot', boot=('#5a2a18', GLD, CRM))
GEAR['hasankhan'] = dict(skin='#a8703f', torso='tunic', coat=edged(NIGHT, (.012, '#c98a3a')), skirt=edged(NIGHT, (.012, '#c98a3a')), sleeve=edged(NIGHT, (.012, '#c98a3a')), long=NIGHT, dhoti=edged(NIGHT, (.014, '#c98a3a'), (.008, MAD)), nopleat=True, lapel=True, hem=.280,
                     beard='full', tache='up', hat='pagri', plain=True, cloth='#d8c498', trim='#8a4a2a', baldric=True, dagger=True, shins='boot', boot=('#40261a', GLD, CRM))
GEAR['ajja'] = dict(skin='#b07646', torso='mail', mail=pe.MAIL, sleeve=edged('#efe6cf', (.012, GLD), (.010, MAD)), long='#efe6cf', dhoti=edged('#efe6cf', (.012, GLD), (.022, '#a5281a'), (.008, GLD)), nopleat=True, hem=.275,
                     beard=None, tache='up', grey=True, hat='pagri', cloth='#a5281a', trim=GLD, shins='boot', boot=('#7a2a18', GLD, CRM), torque=True, beads=True, baldric=True, dagger=True)
BLUE = '#2f5fae'
GEAR['lodihorse'] = dict(skin='#b57a4c', torso='tunic', coat=BLUE, skirt=BLUE, sleeve=BLUE, long=BLUE, dhoti='#e6dcc2', nopleat=True, lapel=True, hem=.280, beard='full', tache='droop', hat='pagri', plain=True, cloth='#e4d6b4', trim='#9a5a2c', baldric=True, shins='boot', boot=('#40261a', '#9a5a2c', CRM))

for k, v in KIN.items():
    pe.KIN[k] = pe.KIN.get(v, v); pe.LIKE[k] = v; pe.SETS[k] = [q for q in pe.SETS[v] if k == 'lodihorse' or q[0] not in ('die', 'rot')]
    for table in (pe.TIMES, pe.TWIN):
        if v in table: table[k] = table[v]
    mh.UNIT[k] = mh.UNIT[v]; bu.SINK[k] = (.05, .085); X.RIDERS.append(k)
    n = sum(q[1] for q in pe.SETS[k]); assert all(a < n and b < n for a, b in pe.TWIN.get(k, {}).items())
pe.OWN = (*pe.OWN, *KIN); X.MOUNTED = (*X.MOUNTED, *KIN); mo.Mounted.STIRRUPS = (*mo.Mounted.STIRRUPS, *KIN); mh.WHO = (*mh.WHO, *KIN)
X.GREY = (*X.GREY, 'sanga', 'sangascars'); X.BAY = (*X.BAY, 'ajja', 'lodihorse', 'babur', 'ibrahimlodi', 'hasankhan'); ma.SIZES.update(SIZES); X.SIZE = SIZES[WHO_]; pe.WHAT = WHO_
_Beast = horse.Beast; horse.Beast = lambda kind, coat, *a, **k: _Beast(kind, COATS[WHO_], *a, **k); horse.riding_cloth = CLOTHS.get(WHO_, horse.riding_cloth)


gu.ARMS.update(sanga={'sword': ma.khanda()}, sangascars={'sword': ma.khanda()}, ajja={'sword': ma.khanda()}, ibrahimlodi={'sword': ma.khanda(True)}, hasankhan={'sword': gu.sabre}, mahmudkhalji={'spear': gu.lance, 'sabre': gu.sabre})


def one_eye(hd, skin, y=1):
    """The lost eye: the lid closed over it for ever, a dark line of lashes, one old scar from the brow to the cheek."""
    lid = mat(skin, .6); ball(.0140, lid, hd, (.0592, y * .0225, .0065), (.78, 1.22, .84), seg=12); scar = mat('#e0b08c', .6)
    tube([(.0700, y * .011, .0040), (.0705, y * .0225, .0010), (.0625, y * .037, .0045)], .0028, mat('#3a1c10', .8), hd, seg=5); tube([(.0690, y * .016, .040), (.0715, y * .021, .018), (.0700, y * .026, -.004), (.0600, y * .034, -.026)], .0030, scar, hd, seg=5)


def pinned(J):
    """The left arm ends above the elbow. The sleeve is folded up over it and pinned."""
    for o in [*J['armL'].children, *J['elL'].children_recursive]:
        if o.type == 'MESH': bpy.data.objects.remove(o)
    a = J['armL']; dyed([(.044, .022, .022), (.022, .039, .037), (-.02, .0455, .042), (-.080, .046, .041), (-.128, .043, .034), (-.146, .034, .018), (-.150, .004, .003)], PAD, a, n=5, amp=.05, dark=.45, seg=48)
    dyed([(-.052, .050, .046), (-.090, .0515, .046), (-.130, .049, .040), (-.150, .040, .024)], edged(PAD, (.014, GLD), (.010, MAD)), a, n=4, amp=.05, dark=.40, seg=48); ball(.0125, mat('#f0b030', .3, .6), a, (.012, .050, -.074), (1, .6, 1), seg=8)


def hangs(J, *a): J['armL'].rotation_euler = (R(10), R(-3), 0); bpy.context.view_layer.update()      # what is left of the arm does not move with the reins


if WHO_ == 'sangascars':
    _sit, _rein = mo.sit_astride, mo.Mounted.rein
    def stiff(J, thighs=((.150, .190, -.195),) * 2, shins=((-.075, -.030, -.28),) * 2): _sit(J, (thighs[0], (.250, .205, -.215)), (shins[0], (.120, .030, -.265)))      # the right leg stays nearly straight, stretched forward
    mo.sit_astride = stiff; mo.Mounted.rein = lambda self, J, to=None: _rein(self, J, 'rest')      # he rides with his knees and his voice


_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd); gold = mat('#f0b030', .3, .6)
    if role not in KIN: return
    for q in ('L', 'R') if role != 'sangascars' else ('R',):      # gold at the wrists; a plain sleeve, because a patterned one turns into the owner's colour above the elbow (people.py)
        for z, r in ((-.150, .0245), (-.134, .0262)): tube(ringpts(r, r - .001, z, n=14), .0048, gold, J['el' + q], closed=True, seg=5)
    if role in ('sanga', 'ajja', 'ibrahimlodi', 'hasankhan'): J['shield'] = joint(J['elL'], (.0, .038, -.105)); ma.dhal(J['shield'], .152)
    if role in ('sanga', 'sangascars'):
        one_eye(hd, '#cb8d5b'); scar = mat('#e0b08c', .6)
        for q in (((.058, -.030, -.004), (.056, -.038, -.022)), ((.066, -.012, .046), (.062, -.030, .038))): tube([Vector(p) + Vector((.004, 0, 0)) for p in q], .0026, scar, hd, seg=5)      # older wounds
        for dp in (.085, .115): beads([on(a, .262 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .026) for a in range(-120, 121, 20)], .0072, ('#fdf8ea',), sp, .015)      # pearls round the neck
    if role == 'sangascars': pinned(J); J['after'] = hangs
    if role in ('babur', 'mahmudkhalji'):      # the sabre in its sheath at the left hip
        g = J['scabbard'] = joint(pel, (.050, .128, .010)); g.rotation_euler = (0, R(-32), R(6)); q = gu._curve(-.02, .43, -1); tube([tuple(p) for p in q], [.0165] * 12 + [.012], mat('#3a2018' if role == 'babur' else '#6a2416', .5), g, seg=7)
        for t in (0, 11): ball(.021, gold, g, q[t], (.7, .8, 1), seg=8)
        J['hilt'] = gu._hilt(joint(g, (.035, 0, 0)), True)
    if role == 'mahmudkhalji': s = joint(sp, (-.100, .010, .120)); s.rotation_euler = (0, R(-4), 0); ma.dhal(s, .145, True); J['after'] = gu.side_arms
    if role == 'lodihorse': s = joint(sp, (-.100, .010, .120)); s.rotation_euler = (0, R(-4), 0); ma.dhal(s, .140, True)
    if role == 'babur':      # the pointed cap stands out of the turban; a dark heron's feather
        loft([(.090, .040, .034, -.004), (.125, .030, .026, -.005), (.160, .017, .015, -.007), (.186, .004, .004, -.010)], mat('#8c2b2a', .85), hd, sub=4, seg=18); ball(.012, gold, hd, (.080, 0, .078), (.5, 1, 1.2), seg=8)
        loft([(0, .004, .004, .060), (.035, .006, .010, .056, .004), (.070, .007, .012, .044, .008), (.092, .003, .003, .026, .010)], mat('#23202a', .7), hd, loc=(0, 0, .090), sub=3, seg=8)
    if role == 'ibrahimlodi':      # a pale turban wound round the rim of the helmet, its end hanging behind
        w = mat('#eadfc4', .85); n = 26
        for z, r, t in ((.040, .0135, .010), (.058, .0135, -.008), (.050, .0070, .016)): tube([(-.006 + (.083 - (z - .04) * .3) * math.cos(a), (.070 - (z - .04) * .3) * math.sin(a), z + t * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))], r, w if r > .01 else gold, hd, closed=True, seg=7)
        dyed([(.050, .008, .014, -.086, .010), (-.02, .008, .017, -.100, .012), (-.10, .007, .021, -.106, .014)], edged('#eadfc4', (.010, GLD)), hd, n=3, amp=.12, dark=.45, seg=24)
gu.dress = dress


def check():
    """Every pose once, without a picture: finds mistakes in the building before a helper computer spends hours on it."""
    M = X.Mounted(WHO_); J = M.riders[0][0]; fr = pe.frames_of(WHO_); far = 0
    for d in (0, 3):
        for a, i, n, *_ in fr: M.pose(a, i, n, d); far = max(far, (J['handR'].matrix_world.translation - J['spine'].matrix_world.translation).length)
    print('ok', WHO_, len(fr), 'pictures in each direction;', len(J['meshes']), 'parts; sword hand at most %.2f from the back' % far)


def dye(units):
    """The sheet of the Afghan rider with the blue of his coat turned into another colour."""
    import colorsys, copy, json; from PIL import Image
    home = os.path.join(ROOT, 'assets/sprites'); was = json.load(open(os.path.join(home, 'manifest.json')))['units']['lodihorse']
    for u in units:
        hue, sat, light = DYES[u]; new = copy.deepcopy(was); name = lambda f: f.replace('lodihorse', u); new['file'] = name(was['file'])
        if 'files' in was: new['files'] = [name(f) for f in was['files']]
        for f in was.get('files', [was['file']]):
            im = Image.open(os.path.join(home, f)); pal = im.mode == 'P'; a = np.array(im.getpalette(), int).reshape(-1, 3) if pal else np.array(im.convert('RGBA')).reshape(-1, 4); done = {}
            for c in {tuple(q[:3]) for q in a.tolist()}:
                h, s_, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
                if 195 < h * 360 < 240 and s_ > .38: done[c] = [round(min(1, x) * 255) for x in colorsys.hsv_to_rgb(hue / 360, min(1, s_ * sat / .73), min(1, v * light))]
            for c, q in done.items(): a[(a[:, :3] == c).all(1), :3] = q
            if pal: im.putpalette(a.astype(np.uint8).flatten().tolist()); im.save(os.path.join(home, name(f)), optimize=True, **({'transparency': im.info['transparency']} if 'transparency' in im.info else {}))
            else: Image.fromarray(a.reshape(im.height, im.width, 4).astype(np.uint8)).save(os.path.join(home, name(f)), optimize=True)
        manifest(lambda m: m['units'].__setitem__(u, new)); print(u, new['file'], len(done), 'colours turned')


if __name__ == '__main__':
    if DYE: dye(JOB[1].split(','))
    elif LOOK: ma.look()
    elif CHECK: check()
    elif SHEET:
        X.assemble(WHO_); WHO_ == 'lodihorse' or manifest(lambda m: m['units'][WHO_]['anims'].update(die=m['units'][WHO_]['anims']['hurt']))      # should the game ever ask for it, they only reel
    else:
        if len(JOB) > 2:
            at = {}; [at.setdefault(f[0], n) for n, f in enumerate(pe.frames_of(WHO_))]
            os.environ['FR'] = JOB[2] if JOB[2] != 'test' else ','.join(str(n) for n in (at['guard'], at['walk'] + 2, at['attack'] + 4))
        X.render_dir(WHO_, int(JOB[1])); print('done', sys.argv[1], ':'.join(JOB))
    if os.path.exists(X.TMP): os.remove(X.TMP)
