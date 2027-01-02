"""The hunter, and the trader with his pack ox: made again after their pictures in the game, because the recipe that drew those is lost. Used for their steps only (gaits.py, gaits_carts.py); their standing pictures stay.

    python3 tools/blender/wayfolk.py <outdir> hunter:<dir>[:pictures]      some pictures as gait_wheels.py match: wants them, to lay beside those in the game
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); WHO_ = JOB[1] if JOB[0] in ('sheet', 'prove', 'join') else JOB[0]; sys.argv[2] = 'mavala:0'      # maratha.py then readies the picture for a man on foot
import maratha as ma
import pixel_art as X, people as pe, gunpowder as gu, moves_villager as mv
from core import *
from people import edged, on, beads, ringpts, weave, C, CRM, GLD, MAD

GEAR = pe.GEAR; OLIVE = '#7d6c30'
GEAR['hunter'] = dict(skin='#8a5230', torso='bare', hip='#6c5c28', dhoti=OLIVE, nopleat=True, hem=.185, beard='short', tache='droop', hat='knot', trim='#a5522c', shins='anklet', barefoot=True, beads=True, quiver=True)
GEAR['trader'] = dict(skin='#b57448', torso='tunic', coat='#ece0c0', skirt=edged('#f1ead8', (.012, MAD)), sleeve='#f1ead8', long=edged('#f1ead8', (.010, MAD)), dhoti=edged('#f6f0e2', (.012, GLD)), nopleat=True, hem=.235, beard='short', tache='droop', grey=True, hat='pagri', plain=True, cloth='#d9602a', trim='#e8a04a', shins='boot', boot=('#6e2f1c', GLD, '#f6f0e2'), pouch=True)
SIZES = dict(hunter=.77, trader=.72)
for k in ('hunter', 'trader'):
    pe.KIN[k] = 'villager'; pe.SETS[k], pe.TWIN[k], n_ = [], {}, 0
    for q in (next(s for s in pe.SETS['villager'] if s[0] == a) for a in ('idle', 'idle2', 'walk', 'hurt', 'die', 'rot')):
        pe.SETS[k].append(q); o = mv.V[q[0]][2] if q[0] in mv.V else range(q[1]); pe.TWIN[k].update({n_ + i: n_ + list(o).index(x) for i, x in enumerate(o) if list(o).index(x) != i}); n_ += q[1]
    pe.TIMES[k] = {a: x for a, x in pe.TIMES['villager'].items() if a in ('idle', 'idle2')}
pe.OWN = (*pe.OWN, 'hunter', 'trader'); ma.SIZES.update(SIZES); ma.JOB = JOB; X.SIZE = SIZES.get(WHO_, .72); pe.WHAT = WHO_


def dress(J, role):
    sp, pel = J['spine'], J['pel']
    far = .008 if role == 'trader' else .006; J['flap'].scale = (1, 1.4, 1.06); J['flap'].location.y -= .012
    for z, r, m in ((.041, .008, '#e6c8b0'), (.030, .009, TEAM), (.018, .008, '#e6c8b0'), (.006, .009, TEAM), (-.006, .008, '#e6c8a8'), (-.017, .009, TEAM), (-.029, .0105, '#e8b840')): tube(ringpts(.095 + far - max(0, .01 - z) * .2, .118 + far - max(0, .01 - z) * .2, z, .004), r, mat(m, .8), pel, closed=True)      # his sash is wound broad, with pale stripes, and its end is wide
    if role == 'trader': box(.016, .050, .060, (.136, .052, .034), mat('#f1ead8', .8), pel)      # folded papers tucked into the sash
    if role == 'trader':
        for sd in 'LR': ball(.0425, mat(GEAR['trader']['boot'][2], .85), J['kn' + sd], (.002, 0, .006), (1, .98, .95))      # the cloth of his trousers is round over the knee: at a trot one would look into its open end
    if role == 'hunter':
        bam, cord = mat('#c9a24a', .6), mat('#c9a24a', .9)
        a, b = Vector((-.118, .225, -.110)), Vector((-.129, -.249, .360)); n = (b - a).cross(Vector((1, 0, 0))).normalized(); q = [a.lerp(b, k / 14) for k in range(15)]; tube([tuple(p) for p in q], [.006 + .004 * math.sin(math.pi * k / 14) for k in range(15)], bam, sp, seg=7)      # the unstrung bow beside the quiver
        for w in (.0, .010): tube([(.010 + .052 * math.cos(t), -.140 - w, -.036 + .050 * math.sin(t)) for t in (2 * math.pi * k / 18 for k in range(18))], .0085, cord, pel, closed=True, seg=6)      # a coil of cord at his right hip



old_ = pe.soldier
def soldier(kind='swordsman', crew=False):
    J = old_(kind, crew)
    if kind in SIZES: dress(J, kind)
    return J
pe.soldier = X.soldier = soldier

if WHO_ == 'trader':      # the ox is that of packox.py, point for point; he walks at its left shoulder
    keep = sys.argv[2]; sys.argv[2] = 'packload:0'; import packox; sys.argv[2] = keep
    class Trader(packox.Pack):
        OX, MAN = Vector((-.064, -.235, 0)), Vector((.11, .295, 0))
        def __init__(self, kind='trader'): super().__init__(); self.J = pe.soldier('trader')
        def pose(self, anim, i, n, d):
            super().pose(anim, i, n, d); F = Matrix.Rotation(R(-45 * d), 4, 'Z'); self.root.matrix_basis = Matrix.Translation(F @ self.OX) @ F; self.man(pe.frame_pose('trader', anim, i, n, next(q[3] for q in pe.SETS['trader'] if q[0] == anim)), anim, i, d)
        def man(self, p, anim, i, d):
            J = self.J; pe.apply(J, p, d, anim, i, ''); q = Matrix.Rotation(R(-45 * d), 4, 'Z') @ self.MAN
            for o in (J['root'], J['pool']): o.location.x += q.x; o.location.y += q.y
            bpy.context.view_layer.update()
    X.MOUNTED = (*X.MOUNTED, 'trader'); X.Mounted = Trader; X.SIZE = .78; X.SW, X.SH, X.SAX, X.SAY = fit(290, 270, 140, 175)

if WHO_ == 'jalnaload':      # the load from Jalna: a pack horse led by a man. The model is that of vellore.py; these are its lines from the heroes.py of the branch claude/figures-1
    import vellore as vl
    pe.GEAR['jalnaload'] = vl.GEAR['jalnaload']; pe.KIN['jalnaload'] = 'villager'; pe.SETS['jalnaload'] = [('idle', 1, '', None), ('walk', 8, '', None), ('left', 1, '', None)]; pe.TWIN['jalnaload'] = {}; pe.TIMES.pop('jalnaload', None)
    pe.OWN = (*pe.OWN, 'jalnaload'); ma.SIZES['jalnaload'] = X.SIZE = .74; X.MOUNTED = (*X.MOUNTED, 'jalnaload'); X.Mounted = lambda kind: vl.Pack(); X.SW, X.SH, X.SAX, X.SAY = fit(400, 330, 200, 230)

if __name__ == '__main__':
    if len(JOB) > 2: os.environ['FR'] = JOB[2]
    X.render_dir(WHO_, int(JOB[1])); print('done', ':'.join(JOB))
    if os.path.exists(X.TMP): os.remove(X.TMP)
