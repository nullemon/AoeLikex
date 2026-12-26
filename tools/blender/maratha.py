"""Shivaji and his soldiers: the Mavala on foot, the light horseman, and Shivaji himself on foot and on horseback.

    python3 tools/blender/maratha.py <outdir> <unit>:<dir>                      one direction, every frame
    python3 tools/blender/maratha.py <outdir> <unit>:<dir>:<frame,frame>        chosen frames only; "test" picks a few that show him well
    python3 tools/blender/maratha.py <outdir> sheet:<unit>                      all eight directions into the game's sheet
    python3 tools/blender/maratha.py <outdir> look:<unit,unit>                  what is rendered so far, enlarged and at true size (look.png)
    units: mavala, marathahorse, shivaji, shivajirides, bajiprabhu, rustamzaman, fazlkhan, litter, murarbaji, shivajiraja (after the coronation of June 1674)

What is known (James Grant Duff, History of the Mahrattas, 1826, chapter 7). On foot: short drawers half way down the thigh, a long narrow band girt tightly
about the loins, a turban, sometimes a cotton frock; sword, shield and matchlock. On horseback: tight breeches over the knee, a turban often held by a fold
under the chin, a frock of quilted cotton, a cloth round the waist, sword and shield; the spear above all. He wrote 150 years later from Maratha papers.
Shivaji: the portrait in the British Museum, painted about 1680 (picture on Wikipedia, "Shivaji"): pointed beard, long side locks, a gold-brown turban with a
black plume, a jewel and strings of pearls, a white coat with thin yellow lines and small red flowers, crossed over the breast, a dark shawl over the shoulder,
a sash, a straight sword with a gilt basket hilt. As crowned king (shivajiraja) the same man and the same face, a little older, no foreign crown and no sacred sign: the turban of the portrait with a
plate of gold and jewels in front and more pearls, cloth of gold with a wine-red border, a wine-red shawl; that dress is ours. Ours: the shawl and sash in the player's colour, a younger face, the round shield, the grey horse;
for Baji Prabhu, Rustam Zaman and Fazl Khan everything but age and rank (no portrait of the time was found; that Baji Prabhu held a sword in each hand is tradition);
for the soldiers the colours, the cut of the frock, how the shield is painted, the horse's blanket and bags.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); LOOK, SHEET = JOB[0] == 'look', JOB[0] == 'sheet'; WHO_ = JOB[1] if SHEET else JOB[0]
FOOT, HORSE = ('mavala', 'shivaji', 'shivajiraja', 'bajiprabhu', 'murarbaji'), ('marathahorse', 'shivajirides', 'rustamzaman', 'fazlkhan', 'litter'); SIZES = {'murarbaji': .75, 'litter': .74, 'bajiprabhu': .77, 'rustamzaman': .76, 'fazlkhan': .75, 'mavala': .74, 'shivaji': .75, 'shivajiraja': .77, 'marathahorse': .73, 'shivajirides': .76}
sys.argv[2] = 'matchlockman:0' if WHO_ in FOOT else 'savar:0'      # pixel_art.py takes the room of the picture from this name
import pixel_art as X, people as pe, mounted as mo, gunpowder as gu, moves_horse as mh, horse, bury as bu
from core import *
from core import OUT
from people import edged, on, beads, C, CRM, GLD, MAD

RAW, INDIGO = '#e9dcbc', '#2b3f6b'      # unbleached cotton; the dark blue of the villages


def chintz(n, line=.115):
    """White cotton with thin yellow lines and small red flowers on green stalks, far apart."""
    def f(u, d):
        x = (u * n) % 1; k = int(u * n); y = ((d + .5 * line * (k % 2)) / line) % 1; a, b = abs(x - .55) * 2, y - .45
        if x < .10: return C('#e6cd8c')
        if a < .30 and -.13 < b < .09: return C('#c4585a')
        if a < .14 and .09 <= b < .24: return C('#7f9a6c')
        return C('#fbf6ea')
    return f


GEAR = pe.GEAR; coat = lambda n: edged(chintz(n), (.012, '#8a3a24'), (.010, GLD))
GEAR['mavala'] = dict(skin='#8f5630', torso='tunic', coat=edged(RAW, (.012, MAD)), skirt=edged(RAW, (.010, MAD)), sleeve=edged(RAW, (.012, MAD)), dhoti=edged('#f3ead2', (.012, INDIGO)), nopleat=True, hem=.175,
                      beard=None, tache='up', hat='pagri', plain=True, cloth=TEAM, trim=CRM, shins=None, barefoot=False, baldric=True)
GEAR['marathahorse'] = dict(skin='#a06238', torso='quilt', coat=('#efe2c2', '#b98a4a', MAD), edge=TEAM, sleeve=edged('#efe2c2', (.012, MAD)), long=edged('#efe2c2', (.012, MAD)), dhoti=edged(RAW, (.012, MAD)), nopleat=True, hem=.275,
                      beard='short', tache='up', hat='pagri', plain=True, cloth=TEAM, trim=CRM, shins='boot', boot=('#5a3018', GLD, RAW), baldric=True)
GEAR['shivaji'] = dict(skin='#b57c4c', torso='tunic', coat=chintz(9), skirt=chintz(9), sleeve=chintz(4), long='#fbf6ea', dhoti='#efe6d2', nopleat=True, lapel=True, shawl=True, hem=.275,
                      beard='point', tache='up', hat='pagri', plain=True, cloth='#b98a34', trim='#e8c46a', shins='boot', boot=('#8a2a1c', GLD, '#efe6d2'), dagger=True)
GEAR['shivajirides'] = dict(GEAR['shivaji'], dhoti=coat(5))
BROCADE = pe.weave('dot', 13, .040, '#f3dfa6', '#c98a24')
GEAR['shivajiraja'] = dict(GEAR['shivaji'], coat=edged(BROCADE, (.012, '#7a1a24'), (.010, GLD)), skirt=BROCADE, sleeve=edged(BROCADE, (.012, '#7a1a24'), (.010, GLD)), long='#f3dfa6', dhoti='#f3dfa6', torque=True, boot=('#7a1a24', GLD, '#f3dfa6'), hem=.285)
GEAR['bajiprabhu'] = dict(skin='#94582f', torso='quilt', coat=('#c98a2e', '#7a3a16', CRM), edge=TEAM, sleeve=edged('#c98a2e', (.012, MAD), (.010, CRM)), dhoti=edged('#f3ead2', (.014, MAD), (.010, GLD)), nopleat=True, hem=.250,
                      beard=None, tache='droop', grey=True, hat='pagri', plain=True, cloth=TEAM, trim=GLD, shins='greave', torque=True, baldric=True, dagger=True)      # about forty-five, a broad man, grey in the moustache
GEAR['rustamzaman'] = dict(skin='#b57c4c', torso='mail', mail=pe.MAIL, sleeve=edged('#1f5a4a', (.012, GLD)), long=edged('#1f5a4a', (.016, GLD)), dhoti=edged('#1f5a4a', (.014, GLD), (.018, CRM), (.008, GLD)), nopleat=True, hem=.275,
                      beard='full', tache='up', hat='helmet', metal='#b4bdc0', spire=True, trim=GLD, shins='boot', boot=('#5a2a18', GLD, CRM), baldric=True, dagger=True)
GEAR['fazlkhan'] = dict(skin='#b98052', torso='mail', mail=pe.MAILG, sleeve=edged('#1f3a70', (.012, GLD)), long=edged('#1f3a70', (.016, GLD)), dhoti=edged('#1f3a70', (.014, GLD), (.010, CRM)), nopleat=True, hem=.275,
                      beard='short', tache='up', hat='pagri', cloth=TEAM, trim=GLD, shins='boot', boot=('#33201a', GLD, CRM), baldric=True, dagger=True)
SPARED = ('shivaji', 'shivajiraja', 'shivajirides', 'bajiprabhu', 'rustamzaman', 'fazlkhan')      # struck down, Shivaji is carried off, and the others flee or fall back: nobody sees them dying, so there are no such pictures
GEAR['murarbaji'] = dict(skin='#9a6238', torso='tunic', coat='#f4ecd8', skirt=edged('#f4ecd8', (.010, INDIGO)), sleeve='#f4ecd8', long='#f4ecd8', dhoti='#b59a6c', nopleat=True, lapel=True, hem=.275,
                      beard=None, tache='up', hat='pagri', plain=True, cloth='#7a1a1e', trim='#a8483c', shins=None, barefoot=False, dagger=True)      # about forty, lean and quick; no portrait of his time is known
KIN = dict(murarbaji='swordsman', bajiprabhu='swordsman', rustamzaman='savar', fazlkhan='savar', mavala='swordsman', shivaji='swordsman', shivajiraja='swordsman', marathahorse='savar', shivajirides='rajput')      # whose movements they share
for k, v in KIN.items():
    pe.KIN[k] = pe.KIN.get(v, v); pe.SETS[k] = [q for q in pe.SETS[v] if not (k in SPARED and q[0] in ('die', 'rot'))]
    for table in (pe.TIMES, pe.TWIN):
        if v in table: table[k] = table[v]


def sink():
    """Murar Baji's fall: struck, down on one knee with the sword for a prop, his head sinks, he goes over on his face and lies still."""
    from moves_foot import keyed, SW; P = pe.P; K = lambda **k: SW(**{**dict(gL=(.20, .09, 0), gR=(-.30, -.09, 0), tL=4, tR=10, fR=72, sy=0, hy=0, vR=(-.6, -1, .1), sf=(.7, 1, -.2)), **k})
    lie = lambda **k: P(**{**dict(loose=1, sp=2, hL=(4, 9), kL=14, hR=(8, 16), kR=34, aR=(16, 128, 0), eR=30, aL=(10, 104, 0), eL=40, tw=(-80, 80, -20, -30), head=-4, hy=52), **k}); lw = lambda a, t: (.12 * a, .10 * a, .10 * a, 60 * a)
    return keyed((0, SW(sp=-12, sy=20, sr=-6, hy=-8, head=-20, x=-.04, dz=.07, oR=(.10, -.34, .86), ax=(.7, -.5, .4), oL=(.14, .30, .80), sf=(.6, 1, .1), fL=-8, fR=8)),
                 (1, K(sp=20, x=-.02, dz=.17, head=16, gR=(-.24, -.09, 0), fR=52, oR=(.28, -.24, .62), ax=(.62, -.05, -.78), oL=(.22, .18, .66))),
                 (2, K(sp=22, x=-.05, dz=.305, head=20, oR=(.30, -.20, .60), ax=(.28, .02, -.96), oL=(.24, .20, .50))),
                 (3, K(sp=34, x=-.03, dz=.315, head=34, oR=(.33, -.18, .56), ax=(.18, .02, -.98), oL=(.26, .20, .36))),
                 (4, lie(pitch=30, x=-.12, sp=30, head=26, hy=10, hL=(34, 10), kL=112, hR=(24, 12), kR=116, aR=(60, 30, 0), eR=40, aL=(50, 34, 0), eL=44, tw=(-20, 20, 0, 0), lw=lw(1, 0))),
                 (5, lie(pitch=64, x=-.24, sp=14, head=0, hy=26, hL=(16, 10), kL=70, hR=(14, 14), kR=84, aR=(56, 78, 0), eR=36, aL=(46, 70, 0), eL=42, tw=(-50, 50, -10, -15), lw=lw(.4, 0))),
                 (6, lie(pitch=86, x=-.34, kL=26, kR=48)), (7, lie(pitch=90, x=-.36)))


pe.SETS['murarbaji'] = [(a, c, w, sink() if a == 'die' else (lambda i, n: sink()(7, 8)) if a == 'rot' else q) for a, c, w, q in pe.SETS['murarbaji']]
pe.OWN = (*pe.OWN, *KIN); X.MOUNTED = (*X.MOUNTED, *HORSE); mo.Mounted.STIRRUPS = (*mo.Mounted.STIRRUPS, *HORSE[:-1]); mh.WHO = (*mh.WHO, *HORSE[:-1]); X.SIZE = SIZES.get(WHO_, .74)
for k in HORSE[:-1]: mh.UNIT[k] = mh.UNIT[KIN[k]]; bu.SINK[k] = (.05, .085); X.RIDERS.append(k)
X.BAY = (*X.BAY, 'marathahorse'); X.GREY = (*X.GREY, 'shivajirides')
if WHO_ in GEAR: pe.WHAT = WHO_      # soldier() asks there whose rider he is


# ------------------------------------------------------------------ the litter: a closed box on a pole, two bearers, one lantern
GEAR['bearer'] = dict(skin='#8f5630', torso='tunic', coat=edged('#b59a6c', (.012, INDIGO)), skirt=edged('#b59a6c', (.012, INDIGO)), sleeve=edged('#b59a6c', (.012, INDIGO)), long='#b59a6c', dhoti=edged(RAW, (.012, INDIGO)), nopleat=True, hem=.19,
                      beard=None, tache='droop', hat='wrap', trim=CRM, shins=None, barefoot=True)
pe.KIN['bearer'] = 'villager'; pe.OWN = (*pe.OWN, 'bearer'); pe.SETS['litter'] = [('idle', 1, '', None), ('walk', 8, '', None)]


class Litter:
    def __init__(self):
        self.men = [pe.soldier('bearer', True) for _ in (0, 1)]; self.root = joint(); g = self.box = joint(self.root); K, W, M = horse.Kit(), horse.Kit(), horse.Kit(); D = horse.DYE; red = C('#7a2a1c')
        W.tube([(-1.12, 0, .02), (-.55, 0, .02), (-.30, 0, .075), (0, 0, .095), (.30, 0, .075), (.55, 0, .02), (1.30, 0, .02)], .032, C('#8a5a30'), 9)      # the pole, bent up over the box
        for x in (-1.12, 1.30): M.ball((x, 0, .02), .042, D['gold'], 9)
        for x in (-.60, .60): M.lathe((x - .02, 0, .02), (1, 0, 0), [(0, .040, D['gold']), (.04, .040, D['gold'])], 10)
        L, B, z0, z1 = .43, .25, -.72, -.14
        def wall(p, q, n):      # hanging cloth in folds from the roof to the floor, a border below
            rows, cols = [], []; p, q = Vector(p), Vector(q); o = Vector((q - p).cross(Vector((0, 0, 1)))).normalized(); m = n * 8
            for j in range(13):
                t = j / 12; z = z1 + (z0 - z1) * t; rows.append([p.lerp(q, i / m) + o * (.010 * math.sin(2 * math.pi * i / 8) * (.4 + .6 * t)) + Vector((0, 0, z)) for i in range(m + 1)])
                cols.append([(D['gold'] if j in (9, 12) else CR if j in (10, 11) else np.array(C(TEAM))) * (.80 + .20 * math.sin(2 * math.pi * i / 8)) for i in range(m + 1)])
            K.rows(rows, cols, closed=False)
        CR = C(CRM); c = [(-L, -B, 0), (L, -B, 0), (L, B, 0), (-L, B, 0)]
        for i in range(4): wall(c[i], c[(i + 1) % 4], 11 if i % 2 == 0 else 6)
        for x, y, _ in c: W.tube([(x, y, z0 - .09), (x, y, z1 + .02)], .020, red, 7)
        for z in (z0, z1):
            for i in range(4): W.tube([(c[i][0], c[i][1], z), (c[(i + 1) % 4][0], c[(i + 1) % 4][1], z)], .024, red, 7)
        rows, cols = [], []      # the roof: a low vault of waxed cloth
        for j in range(9):
            a = math.pi * j / 8; rows.append([Vector((x, -(B + .05) * math.cos(a), z1 + .015 + .125 * math.sin(a) ** .8 * (1 - .35 * abs(x / L) ** 4))) for x in np.linspace(-L - .05, L + .05, 15)]); cols.append([(C('#6e4322') if i in (0, 14) or j in (0, 8) else C('#a08352') * (1 if i % 2 else .86)) for i in range(15)])
        K.rows(rows, cols, closed=False)
        for i in (0, 14): e = [q[i] for q in rows]; K.rows([e, [Vector((q.x, q.y, z1)) for q in e]], [C('#8a6a3c')] * 2, closed=False)      # gable ends
        K.rows([[Vector((-L, -B, z0)), Vector((-L, B, z0))], [Vector((L, -B, z0)), Vector((L, B, z0))]], [red] * 2, closed=False)      # floor
        for x in (-.32, .32): W.tube([(x, 0, .07), (x, 0, z1 + .10)], .014, red, 6)
        for s in (1, -1): W.tube([(s * .40, 0, .055), (s * L, -B, z1)], .009, C('#c9b48c'), 5); W.tube([(s * .40, 0, .055), (s * L, B, z1)], .009, C('#c9b48c'), 5)
        for o in (K.make(horse.CLOTH, g), W.make(horse.TIMBER, g), M.make(horse.METAL, g)): o['earth'] = 1      # it hangs clear of the ground: no dark marks of contact below it
        l = self.lamp = joint(g, (1.22, 0, 0)); N = horse.Kit(); N.tube([(0, 0, 0), (0, 0, -.12)], .006, C('#3a2a1c'), 5); N.lathe((0, 0, -.12), (0, 0, -1), [(0, .012, D['gold']), (.03, .048, D['gold']), (.035, .040, D['gold'])], 10); N.lathe((0, 0, -.255), (0, 0, -1), [(0, .042, D['gold']), (.02, .048, D['gold']), (.021, .001, D['gold'])], 10); N.make(horse.METAL, l)
        ball(.044, gu.glow('#ffb040', 2.2), l, (0, 0, -.20), (1, 1, 1.25), seg=10); self.walk = pe.walk(8)

    def pose(self, anim, i, n, d):
        F = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.root.matrix_basis = F; t = i / n if anim == 'walk' else 0; go = anim == 'walk'; up = .012 * math.sin(4 * math.pi * t) if go else 0; Z = 1.075
        self.box.location = (0, 0, Z + up); self.box.rotation_euler = (R(2.2 * math.sin(2 * math.pi * t)) if go else 0, 0, 0); self.lamp.rotation_euler = (0, R(9 * math.sin(4 * math.pi * t + 1)) if go else 0, 0)
        for J, x, late in zip(self.men, (.80, -.80), (0, 3)):
            p = dict(self.walk[(i + late) % 8]) if go else pe.P(foot=1, gL=(.05, .055, 0), gR=(-.05, -.055, 0), tL=10, tR=12, dz=.004, sp=3, aL=(8, 14, -14), eL=26)
            p.update(sy=p['sy'] * .3, hy=0, armR=1, oR=(.17, -.105, .985), vR=(.1, -1, -.7)); pe.apply(J, p, d, 'idle', 0, ''); q = F @ Vector((x, .125, 0))
            for o in (J['root'], J['loose'], J['pool']): o.location.x += q.x; o.location.y += q.y
        bpy.context.view_layer.update()


if WHO_ == 'litter': X.Mounted = lambda kind: Litter()


def calm(path):
    """So low and wide a box shuts out much of the sky: that faint grey round its shadow comes out ragged. Keep the shadow, drop the grey."""
    from PIL import ImageFilter
    z = dict(np.load(path))
    for v in z.values(): h = v[..., 4]; q = np.array(Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255; v[..., 4] = np.where(h > 1.2, h, np.clip((q - .28) / .30, 0, 1))
    np.savez_compressed(path, **z)


def firangi(rich=False):
    """The long straight sword of the Deccan: a slim blade with a dark groove, a basket over the knuckles, a disc and a spike behind it."""
    def make(ha):
        g = joint(ha, (0, 0, -.018)); m = mat('#f0b030', .3, .6) if rich else mat('#aeb8bc', .32, .45); st = mat('#dfe9ea', .35, .25); v = []
        rod((-.050, 0, 0), (.040, 0, 0), .0125, mat('#7a1f18', .7), g, seg=8); rod((-.062, 0, 0), (-.050, 0, 0), .028, m, g, seg=12); rod((-.062, 0, 0), (-.105, 0, 0), .0065, m, g, .004, seg=6)
        loft([(.0, .046, .030), (.008, .044, .028), (.016, .016, .012)], m, g, loc=(.036, 0, 0), rot=(0, 90, 0), sub=2, seg=14)      # guard plate
        tube([(.040, 0, -.040), (.018, 0, -.052), (-.015, 0, -.052), (-.046, 0, -.034), (-.056, 0, -.010)], .0095, m, g, seg=6)      # the bow over the knuckles
        for x, w, t in ((.05, .019, .0075), (.35, .0175, .0065), (.60, .0155, .005), (.665, .002, .002)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
        mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(3) for i in range(4)], st, g, smooth=False); box(.40, .0155, .009, (.27, 0, 0), mat('#66757c', .4, .3), g); return g
    return make


gu.ARMS.update(mavala={'sword': firangi()}, marathahorse={'spear': gu.lance, 'sabre': gu.sabre}, shivaji={'sword': firangi(True)}, shivajiraja={'sword': firangi(True)}, bajiprabhu={'sword': firangi()}, murarbaji={'sword': firangi()}, rustamzaman={'spear': gu.lance, 'sabre': gu.sabre}, fazlkhan={'spear': gu.lance, 'sabre': gu.sabre}, shivajirides={'sword': firangi(True)})


# ------------------------------------------------------------------ a country horse: plain leather, no beads, no plume
HIDE, WOOL = C('#5a3219'), C('#7d6044')


class Leather(horse.Kit):
    """Turns the rich bridle into a plain one: every strap brown, nothing hanging, one small ring at the bit."""
    ring = False
    def make(self, *a): return super().make(*a) if self.v else None
    def tassel(self, *a, **k): pass
    def bell(self, *a, **k): pass
    def lathe(self, *a, **k):
        if self.ring: super().lathe(*a, **k)
    def disc(self, p, out, r, rim=None, face=None, seg=10):
        if r < .0175 * horse.H: self.ring = True; super().disc(p, out, r, C('#8d9298'), C('#5d6268'), seg); self.ring = False
    def tube(self, pts, r, col, seg=6, closed=False):
        if not isinstance(r, list): super().tube(pts, r * .9, HIDE, seg, closed)      # the plume is what has a list of widths


class Nothing(horse.Kit):
    def make(self, *a): return None


class Nag(horse.Beast):
    def hair(self, white):
        keep, tie = horse.Kit, self.attach; horse.Kit = Nothing; self.attach = lambda o, *a: o and tie(o, *a); super().hair(white); horse.Kit = keep; del self.attach; self.gear = [o for o in self.gear if o]

    def tack(self): keep = horse.Kit; horse.Kit = Leather; super().tack(); horse.Kit = keep

    def cloth(self, x0, x1, reach, design, grow, *a, fringe=None, **k):
        if design is not horse.quilt: return
        gold = horse.DYE['gold']; horse.DYE['gold'] = WOOL * .55; dark, pale = WOOL * .50, C('#c9b48c')
        def wool(x, h, e, t): c = horse.pick((h > .030) & (h < .050), pale, WOOL[None] * (1 + .10 * np.sin(x * 210))[:, None]); return horse.pick((h > .062) & (h < .076), dark, c)
        super().cloth(-.27, .25, 9, wool, .020, .12); horse.DYE['gold'] = gold; H = horse.H; K = horse.Kit(); T = self.touch
        roll = [T((-.315, 0, .78 * H), (0, math.cos(R(q)), math.sin(R(q)))) + Vector((0, 0, .046)) for q in range(28, 153, 8)]; n = len(roll) - 1      # the rolled blanket behind the saddle
        K.tube(roll, [.030] + [.052] * (n - 1) + [.030], lambda t: C('#3b4a63') if abs(t - .06) < .035 or abs(t - .94) < .035 else C('#a39272'), 12)
        for i in (4, n - 4):
            c = roll[i]; K.tube([c + Vector((.056 * math.cos(a), 0, .056 * math.sin(a))) for a in (2 * math.pi * s / 14 for s in range(14))], .0075, HIDE, 5, closed=True)
        for s in (1, -1):      # a canvas bag on each flank, leather lid, one strap
            p = T((-.245, 0, .72 * H), (0, s, .15)) + Vector((0, s * .030, -.02)); W, D = .085, .045; rows, cols = [], []; q_ = lambda x: math.copysign(abs(x) ** .6, x)
            for z, k_ in ((.105, .05), (.10, .55), (.095, .85), (.04, 1), (-.06, 1.08), (-.125, .95), (-.140, .55), (-.143, .05)): rows.append([p + Vector((W * k_ * q_(math.cos(b)), s * D * k_ * q_(math.sin(b)), z)) for b in (2 * math.pi * q / 20 for q in range(20))]); cols.append(HIDE * 1.15 if z > .03 else C('#b08b57'))
            K.rows(rows, cols); K.tube([p + Vector((0, s * .052, .09)), p + Vector((0, s * .056, .02)), p + Vector((0, s * .056, -.02))], .008, C('#2e1a10'), 5)
        self.gear.append(K.make(horse.CLOTH, self.tr))

    def collar(self, x, z, turn, wide, *a, **k): self.strap(x, z, turn, .030, lambda d, w: np.tile(HIDE, (len(d), 1)))
    def crupper(self, *a, **k):
        keep, tie = horse.Kit, self.attach; horse.Kit = Leather; self.attach = lambda o, *q: o and tie(o, *q); super().crupper(*a, **k); horse.Kit = keep; del self.attach; self.gear = [o for o in self.gear if o]


_Beast = horse.Beast
if WHO_ == 'marathahorse': horse.Beast = lambda kind, coat, *a, **k: Nag(kind, '#6a3a1e', *a, **k)
if WHO_ in ('rustamzaman', 'fazlkhan'): horse.Beast = lambda kind, coat, *a, **k: _Beast(kind, {'rustamzaman': '#2b2422', 'fazlkhan': '#8a5a34'}[WHO_], *a, **k)
if WHO_ == 'shivajirides': horse.Beast = lambda kind, coat, *a, **k: _Beast(kind, horse.GREY, *a, **k)


def khanda(slim=False):
    """The straight Rajput sword: broad, wider towards a blunt point, a gilt spine at the root, a spike behind the disc. slim: a plain straight sword with a cross guard."""
    def make(ha):
        g = joint(ha, (0, 0, -.018)); gold, st = mat('#f0b030', .3, .6), mat('#dfe9ea', .35, .25); v = []
        rod((-.050, 0, 0), (.040, 0, 0), .0125, mat('#7a1f18', .7), g, seg=8); rod((-.062, 0, 0), (-.050, 0, 0), .028, gold, g, seg=12); rod((-.062, 0, 0), (-.100, 0, 0), .0065, gold, g, .004, seg=6); box(.018, .024, .100, (.044, 0, 0), gold, g)
        if not slim: tube([(.044, 0, -.046), (.018, 0, -.056), (-.020, 0, -.050), (-.050, 0, -.024)], .0075, gold, g, seg=6)
        for x, w, t in ((.05, .020, .0075), (.34, .018, .006), (.54, .013, .005), (.61, .002, .002)) if slim else ((.05, .021, .0080), (.30, .023, .0070), (.50, .030, .006), (.575, .026, .005), (.615, .006, .003)): v += [(x, 0, w), (x, t, 0), (x, 0, -w), (x, -t, 0)]
        mesh(v, [(i + 4 * r, (i + 1) % 4 + 4 * r, 4 + (i + 1) % 4 + 4 * r, 4 + i + 4 * r) for r in range(len(v) // 4 - 1) for i in range(4)], st, g, smooth=False)
        if not slim: box(.20, .0175, .012, (.155, 0, 0), gold, g)
        return g
    return make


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


def skirt(J, p, d, anim, i, item, look=chintz(10), cut=1, hem='#8a3a24', band=GLD):
    """The long skirt of his coat, from the sash to the middle of the calf: one cloth round both legs, laid anew in every picture."""
    old = J.pop('skirt', None)
    if old: bpy.data.objects.remove(old)
    if anim == 'rot' and i >= 3: return
    bpy.context.view_layer.update(); W = lambda o, q=(0, 0, 0): J[o].matrix_world @ Vector(q); n, m = 96, 30; v, c = [], []; before = None; length = 0
    legs = [[W('pel', (0, s * .050, .045)), W('hip' + q), W('kn' + q), W('kn' + q, (0, 0, -pe.SHIN * .62))] for s, q in ((1, 'L'), (-1, 'R'))]; path = [[Vector(a) for a in spline([tuple(b) for b in l], 10)] for l in legs]; k = len(path[0]) - 1
    left, ahead = (J['pel'].matrix_world.to_3x3() @ Vector(a) for a in ((0, 1, 0), (1, 0, 0)))
    for j in range(m + 1):
        t = j / m * k * cut; q = min(int(t), k - 1); a, b = (l[q].lerp(l[q + 1], t - q) for l in path); mid = (a + b) / 2; down = ((path[0][q + 1] - path[0][q]) + (path[1][q + 1] - path[1][q])).normalized(); u = a - b; half = u.length / 2
        u = (left * .12 + u); u = (u - down * u.dot(down)).normalized(); w = down.cross(u).normalized(); w = w if w.dot(ahead) > 0 else -w; f = j / m; length += (mid - before).length if before else 0; before = mid; rad = (.072 + .042 * f) * pe.SCALE
        for s in range(n):
            g = 2 * math.pi * s / n; fold = math.sin(9 * g + 2.2 * f); e = 1 + .10 * f * fold; v.append(mid + u * (half + rad * .95) * math.cos(g) * e + w * rad * (1.10 + .15 * f) * math.sin(g) * e); c.append((np.array(look(s / n, length)) if j < m - 2 else C(band) if j < m else C(hem)) * (1 - .30 * f * (.5 - .5 * fold)))
    inv = J['root'].matrix_world.inverted(); J['skirt'] = mesh([inv @ a for a in v], [(j * n + s, j * n + (s + 1) % n, (j + 1) * n + (s + 1) % n, (j + 1) * n + s) for j in range(m) for s in range(n)], mat('#ffffff', .9, vcol=True), J['root'], cols=c)


_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd); gold = mat('#f0b030', .3, .6)
    if role in ('mavala', 'shivaji', 'shivajiraja', 'shivajirides', 'murarbaji'):
        for o in list(J['shield'].children): bpy.data.objects.remove(o)
        dhal(J['shield'], .150)
    if role == 'bajiprabhu':      # no shield: a second sword
        for o in list(J['shield'].children): bpy.data.objects.remove(o)
        g = firangi()(J['handL']); g.rotation_euler = (0, R(42), R(20))
    if role in ('marathahorse', 'rustamzaman', 'fazlkhan'):
        s = joint(sp, (-.100, .010, .120)); s.rotation_euler = (0, R(-4), 0); dhal(s, .145, True)
        g = J['scabbard'] = joint(pel, (.050, .128, .010)); g.rotation_euler = (0, R(-32), R(6)); q = gu._curve(-.02, .43, -1)
        tube([tuple(p) for p in q], [.0165] * 12 + [.012], mat('#6a2416', .5), g, seg=7); [ball(.021, gold, g, q[t], (.7, .8, 1), seg=8) for t in (0, 11)]
        J['hilt'] = gu._hilt(joint(g, (.035, 0, 0)), True); J['after'] = gu.side_arms
        if role == 'marathahorse': tube([(-.004, y * k, z) for y, k, z in ((1, .070, .046), (1, .068, .000), (1, .052, -.052), (1, .020, -.084), (-1, .020, -.084), (-1, .052, -.052), (-1, .068, .000), (-1, .070, .046))], .0095, mat(TEAM, .85), hd, seg=6)      # the fold of the turban under the chin
    if role == 'shivaji': J['after'] = skirt
    if role == 'shivajiraja':      # standing and walking he is calm: the sword in its red sheath at his side, no shield. Only in a fight does he draw it
        g = joint(pel, (.030, .128, .020)); g.rotation_euler = (0, R(-48), R(4)); rod((-.02, 0, 0), (-.50, 0, 0), .0165, mat('#7a1a24', .5), g, .012, seg=8); [ball(.020, gold, g, (x, 0, 0), (.8, .8, 1), seg=8) for x in (-.02, -.26, -.50)]
        rod((.03, 0, 0), (.10, 0, 0), .0125, mat('#7a1f18', .7), g, seg=8); rod((.10, 0, 0), (.112, 0, 0), .028, gold, g, seg=12); box(.018, .024, .100, (.020, 0, 0), gold, g); hilt = [o for o in g.children_recursive if o.type == 'MESH'][4:]
        def calm_(J, p, d, anim, i, item):
            skirt(J, p, d, anim, i, item, look=BROCADE, cut=1.08, hem=GLD, band='#7a1a24'); rest = anim.startswith('idle') or anim == 'walk'
            for o in J['shield'].children_recursive: o.hide_render = rest
            for o in J['items']['sword'].children_recursive: o.hide_render = rest
            for o in hilt: o.hide_render = not rest
        J['after'] = calm_
    if role == 'murarbaji':      # his coat is tucked up for climbing: it ends above the knee, the gathered cloth lies over the sash
        def after(J, p, *a):
            if p['pitch'] > 25:      # face down: the feet lie stretched, not on their toes
                for q in 'LR': J['an' + q].rotation_euler = (0, R(min(72, p['pitch'])), 0)
            skirt(J, p, *a, look=lambda u, q: C('#f4ecd8'), cut=.57, hem=INDIGO, band='#f4ecd8')
        J['after'] = after; w = mat('#e9dfc6', .9)
        for y in (1, -1): tube([(.060, y * .100, .020), (.098, y * .062, .050), (.112, y * .022, .028), (.104, y * .012, -.030)], [.012, .020, .022, .010], w, pel, seg=8)
    if role == 'shivajiraja':      # the plate of gold on the turban, set with stones, pearls hanging from it; long pearls on the breast, armlets
        for y, h_, w_ in ((0, .058, 1.), (.026, .042, .8), (-.026, .042, .8), (.048, .026, .6), (-.048, .026, .6)): ball(.017, gold, hd, (.088 - abs(y) * .34, y, .070 + h_ * .42), (.38, w_, h_ / .022), seg=10); ball(.0075, mat('#b0202a' if y == 0 else '#1f8f5a', .22), hd, (.098 - abs(y) * .34, y, .076), (.6, 1, 1.2), seg=8); ball(.0070, mat('#fdf8ea', .3), hd, (.090 - abs(y) * .34, y, .078 + h_ * 1.35), seg=7)
        tube([(-.006 + .096 * math.cos(a), .085 * math.sin(a), .054) for a in (2 * math.pi * k / 28 for k in range(28))], .0075, gold, hd, closed=True, seg=6)
        for dp in (.135, .165): beads([on(a, .262 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .024) for a in range(-120, 121, 12)], .0080, ('#fdf8ea',), sp, .015)
        ball(.018, gold, sp, on(0, .090, .032), (.5, 1, 1.2), seg=10); ball(.0105, mat('#b0202a', .22), sp, on(0, .090, .042), (.5, 1, 1.2), seg=8)
        for q in 'LR':
            for z in (-.050, -.066): tube(pe.ringpts(.0425, .0415, z, n=16), .0075, gold, J['arm' + q], closed=True, seg=6)
    if role in ('shivaji', 'shivajiraja', 'shivajirides'):
        black, ruby = mat('#15110f', .75), mat('#b0202a', .25)
        for k in range(-2, 3): tube([(-.050, -.020 + .008 * k, .118), (-.084, -.034 + .012 * k, .138), (-.126, -.050 + .015 * k, .126), (-.158, -.062 + .016 * k, .078 + .005 * abs(k))], [.006, .011, .012, .003], black, hd, seg=6)      # the black plume, bending back
        ball(.020, gold, hd, (-.036, -.012, .122), (1.1, 1, .9), seg=10); ball(.011, ruby, hd, (-.030, -.012, .138), seg=8); ball(.014, gold, hd, (.082, 0, .078), (.5, 1, 1.3), seg=10); ball(.008, ruby, hd, (.090, 0, .078), (.6, 1, 1.2), seg=8)
        for y in (-.030, -.012, .006): beads([(-.060, y, .108), (-.090, y * 1.1, .070), (-.098, y * 1.2, .020)], .0065, ('#fdf8ea',), hd, .014)      # strings of pearls behind
        for y in (1, -1): tube([(.034, y * .058, .036), (.040, y * .062, .004), (.032, y * .062, -.026), (.018, y * .060, -.040)], [.006, .009, .009, .004], mat('#17100d', .6), hd, seg=7)      # side locks
        for dp in (.075, .105): beads([on(a, .262 - dp * ((1 + math.cos(R(a))) / 2) ** 1.6, .022) for a in range(-120, 121, 20)], .0075, ('#fdf8ea',), sp, .015)      # pearls round the neck
gu.dress = dress


def look():
    from core import palette_of, sprite, unpink
    from kit import colours
    rows = []
    for kind in JOB[1].split(','):
        X.SIZE = SIZES[kind]; ims = []; raw = []
        for d in range(8):
            p = os.path.join(OUT, '%s_%d.npz' % (kind, d))
            if os.path.exists(p): z = np.load(p); raw += [X.settle(unpink(z[k][..., :3]), z[k][..., 3] > .5, z[k][..., 4], False, .5 if kind in X.BAY else 0) for k in z.files]
        if not raw: continue
        pal = palette_of([v[:2] for v in raw], 72)
        for v in raw: im = sprite(*v, pal); b = im.getchannel('A').getbbox(); ims.append(im.crop(b))
        h = max(i.height for i in ims) + 12; w = max(i.width for i in ims) + 12; line = Image.new('RGBA', (w * len(ims), h), (98, 128, 58, 255)); [line.alpha_composite(i, (w * k + 6, h - 6 - i.height)) for k, i in enumerate(ims)]; rows += [colours(line)]
    big = [r.resize((r.width * 3, r.height * 3), Image.NEAREST) for r in rows]; v = Image.new('RGB', (max(r.width for r in big), sum(r.height for r in big) + sum(r.height for r in rows))); y = 0
    for r in [*big, *rows]: v.paste(r.convert('RGB'), (0, y)); y += r.height
    v.save(os.path.join(OUT, 'look.png')); print(v.size)


if __name__ == '__main__':
    if LOOK: look()
    elif SHEET:
        X.assemble(WHO_)
        if WHO_ in SPARED: manifest(lambda m: m['units'][WHO_]['anims'].update(die=m['units'][WHO_]['anims']['hurt']))      # should the game ever ask for it, they only reel
        if WHO_ == 'litter': manifest(lambda m: m['units']['litter']['anims'].update(attack=[0, 1], die=[0, 1]))      # it never fights and is never struck: should the game ask, it stands
    else:
        if len(JOB) > 2:
            at = {}; [at.setdefault(f[0], n) for n, f in enumerate(pe.frames_of(WHO_))]
            os.environ['FR'] = JOB[2] if JOB[2] != 'test' else ','.join(str(n) for n in ((at['idle'], at['walk'] + 2, at['attack'] + 2, at['attack'] + 4) if WHO_ in FOOT else (0, 3, 6) if WHO_ == 'litter' else (at['guard'], at['walk'] + 2, at['attack'] + 4)))
        X.render_dir(WHO_, int(JOB[1])); WHO_ == 'litter' and calm(os.path.join(OUT, 'litter_%s.npz' % JOB[1])); print('done', sys.argv[1], ':'.join(JOB))
    if os.path.exists(X.TMP): os.remove(X.TMP)
