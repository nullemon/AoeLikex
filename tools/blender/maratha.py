"""Shivaji's soldiers, tried out: the Mavala on foot and the light horseman. Not in the game yet; this file only makes test pictures.

    python3 tools/blender/maratha.py <outdir> mavala:<dir>[:<frame,frame>]      one direction, chosen frames (default: standing, walking, two of the blow)
    python3 tools/blender/maratha.py <outdir> bargir:<dir>[:<frame,frame>]
    python3 tools/blender/maratha.py <outdir> look                              everything rendered so far, enlarged and at true size

What is known (James Grant Duff, History of the Mahrattas, 1826, chapter 7). On foot: short drawers half way down the thigh, a long narrow band girt tightly
about the loins, a turban, sometimes a cotton frock; sword, shield and matchlock. On horseback: tight breeches over the knee, a turban often held by a fold
under the chin, a frock of quilted cotton, a cloth round the waist, sword and shield; the spear above all. He wrote 150 years later from Maratha papers.
Ours: colours, cut of the frock, how the shield is painted, the horse's cloth.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); WHO_ = JOB[0]
sys.argv[2] = {'mavala': 'matchlockman', 'bargir': 'savar'}.get(WHO_, 'savar') + ':0'      # pixel_art.py takes size and room of the picture from this name
import pixel_art as X, people as pe, mounted as mo, gunpowder as gu, moves_horse as mh, horse
from core import *
from core import OUT
from people import edged, on, C, CRM, GLD, MAD

RAW, INDIGO = '#e9dcbc', '#2b3f6b'      # unbleached cotton; the dark blue of the villages
GEAR = pe.GEAR
GEAR['mavala'] = dict(skin='#8f5630', torso='tunic', coat=edged(RAW, (.012, MAD)), skirt=edged(RAW, (.010, MAD)), sleeve=edged(RAW, (.012, MAD)), dhoti=edged('#f3ead2', (.012, INDIGO)), nopleat=True, hem=.175,
                      beard=None, tache='up', hat='pagri', cloth=TEAM, trim=CRM, shins=None, barefoot=False, baldric=True)
GEAR['bargir'] = dict(skin='#a06238', torso='quilt', coat=('#efe2c2', '#b98a4a', MAD), edge=TEAM, sleeve=edged('#efe2c2', (.012, MAD)), long=edged('#efe2c2', (.012, MAD)), dhoti=edged(RAW, (.012, MAD)), nopleat=True, hem=.275,
                      beard='short', tache='up', hat='pagri', cloth=TEAM, trim=CRM, shins='boot', boot=('#5a3018', GLD, RAW), baldric=True)
pe.KIN.update(mavala='swordsman', bargir='horseman'); pe.OWN = (*pe.OWN, 'mavala', 'bargir'); X.MOUNTED = (*X.MOUNTED, 'bargir'); mo.Mounted.STIRRUPS = (*mo.Mounted.STIRRUPS, 'bargir')
pe.SETS['mavala'], pe.SETS['bargir'] = pe.SETS['swordsman'], pe.SETS['savar']; mh.WHO = (*mh.WHO, 'bargir'); mh.UNIT['bargir'] = mh.UNIT['savar']
gu.ARMS['mavala'], gu.ARMS['bargir'] = {'sword': gu.sabre}, {'spear': gu.lance, 'sabre': gu.sabre}
if WHO_ in GEAR: pe.WHAT = WHO_      # soldier() asks there whose rider he is


def dhal(g, r, back=False):
    """Round shield of black hide with four bosses and a ring in the owner's colour. It faces +y, or -x on a man's back."""
    n, m = 40, 9; put = (lambda a, h, b: (-h, a, b)) if back else (lambda a, h, b: (a, h, b)); v, c, f = [put(0, .050, 0)], [C('#241812')], []
    for q in range(1, m + 1):
        for k in range(n): a, u = 2 * math.pi * k / n, q / m; v.append(put(r * u * math.cos(a), .050 * (1 - u * u), r * u * math.sin(a))); c.append(C(GLD) if u > .92 else C(TEAM) if u > .68 else C('#241812'))
    for k in range(n):
        f.append((0, 1 + k, 1 + (k + 1) % n))
        for q in range(m - 1): a, b = 1 + q * n + k, 1 + q * n + (k + 1) % n; f.append((a, a + n, b + n, b))
    mesh(v, f, mat('#ffffff', .45, vcol=True), g, cols=c); gold = mat('#f0b030', .3, .6)
    for k in range(4): a = R(45 + 90 * k); ball(.016, gold, g, put(r * .42 * math.cos(a), .042, r * .42 * math.sin(a)), seg=8)


_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd)
    if role == 'mavala':
        for o in list(J['shield'].children): bpy.data.objects.remove(o)
        dhal(J['shield'], .150)
    if role == 'bargir':
        gold = mat('#f0b030', .3, .6); s = joint(sp, (-.100, .010, .120)); s.rotation_euler = (0, R(-4), 0); dhal(s, .145, True)
        g = J['scabbard'] = joint(pel, (.050, .128, .010)); g.rotation_euler = (0, R(-32), R(6)); q = gu._curve(-.02, .43, -1)
        tube([tuple(p) for p in q], [.0165] * 12 + [.012], mat('#6a2416', .5), g, seg=7); [ball(.021, gold, g, q[t], (.7, .8, 1), seg=8) for t in (0, 11)]
        J['hilt'] = gu._hilt(joint(g, (.035, 0, 0)), True); J['after'] = gu.side_arms
        tube([(-.004, y * k, z) for y, k, z in ((1, .070, .046), (1, .068, .000), (1, .052, -.052), (1, .020, -.084), (-1, .020, -.084), (-1, .052, -.052), (-1, .068, .000), (-1, .070, .046))], .0095, mat(TEAM, .85), hd, seg=6)      # the fold of the turban under the chin
gu.dress = dress


def look():
    from core import palette_of, sprite, unpink
    from kit import colours
    rows = []
    for kind, size in (('mavala', .74), ('bargir', .76)):
        X.SIZE = size; ims = []; raw = []
        for d in range(8):
            p = os.path.join(OUT, '%s_%d.npz' % (kind, d))
            if os.path.exists(p): z = np.load(p); raw += [X.settle(unpink(z[k][..., :3]), z[k][..., 3] > .5, z[k][..., 4], False, .5 if kind == 'bargir' else 0) for k in z.files]
        if not raw: continue
        pal = palette_of([v[:2] for v in raw], 72)
        for v in raw: im = sprite(*v, pal); b = im.getchannel('A').getbbox(); ims.append(im.crop(b))
        h = max(i.height for i in ims) + 12; w = max(i.width for i in ims) + 12; line = Image.new('RGBA', (w * len(ims), h), (98, 128, 58, 255)); [line.alpha_composite(i, (w * k + 6, h - 6 - i.height)) for k, i in enumerate(ims)]; rows += [colours(line)]
    big = [r.resize((r.width * 3, r.height * 3), Image.NEAREST) for r in rows]; v = Image.new('RGB', (max(r.width for r in big), sum(r.height for r in big) + sum(r.height for r in rows))); y = 0
    for r in [*big, *rows]: v.paste(r.convert('RGB'), (0, y)); y += r.height
    v.save(os.path.join(OUT, 'look.png')); print(v.size)


if __name__ == '__main__':
    if WHO_ == 'look': look()
    else:
        fr = pe.frames_of(WHO_); at = {}; [at.setdefault(f[0], n) for n, f in enumerate(fr)]
        os.environ['FR'] = JOB[2] if len(JOB) > 2 else ','.join(str(n) for n in ((at['idle'], at['walk'] + 2, at['attack'] + 2, at['attack'] + 4) if WHO_ == 'mavala' else (at['guard'], at['walk'] + 2, at['attack'] + 4)))
        X.render_dir(WHO_, int(JOB[1])); os.path.exists(X.TMP) and os.remove(X.TMP); print('done', sys.argv[1], WHO_, JOB[1], os.environ['FR'])
