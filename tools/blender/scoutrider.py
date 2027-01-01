"""The scout of the stables: a light rider on a dun horse without armour or saddle cloth. Built again after his finished sheet (scout.png), whose model was not kept;
used for his trot and gallop: python3 tools/blender/gaits_mounted.py <outdir> scout:<dir>. Loading it readies pixel_art.py for him, as maratha.py does for its riders.
"""
import sys
sys.argv[2] = 'marathahorse:0'
import maratha as ma
from maratha import X, pe, mo, gu, mh, horse, bu, GEAR, edged, C, CRM, GLD, TEAM, RAW, joint, rod, mat, mesh, tube, math
KIN = dict(scout='horseman')
WHITE, SHIRT = '#f3ead4', '#dfcfa6'
GEAR['scout'] = dict(skin='#a06a3c', torso='tunic', coat=edged(SHIRT, (.012, TEAM)), skirt=SHIRT, sleeve=edged(SHIRT, (.012, TEAM)), long=SHIRT, dhoti=RAW, nopleat=True, lapel=False, hem=.275, beard=None, tache='thin', hat='pagri', plain=True, cloth=WHITE, trim=CRM, shins='boot', boot=('#6a3c20', '#8a5a30', RAW))
pe.KIN['scout'] = 'horseman'; pe.SETS['scout'] = pe.SETS['horseman']; pe.LIKE['scout'] = 'horseman'
for table in (pe.TIMES, pe.TWIN):
    if 'horseman' in table: table['scout'] = table['horseman']
pe.OWN = (*pe.OWN, 'scout'); X.MOUNTED = (*X.MOUNTED, 'scout'); mo.Mounted.STIRRUPS = (*mo.Mounted.STIRRUPS, 'scout'); mh.WHO = (*mh.WHO, 'scout'); X.SIZE = .75; X.BAY = (*X.BAY, 'scout'); X.RIDERS.append('scout'); bu.SINK['scout'] = (.05, .085); pe.WHAT = 'scout'
LOW = dict(oR=(.02, -.26, .70), ax=(1, -.04, -.13)); _u = mh.UNIT['horseman']      # the spear hangs level beside him, its point a little down
mh.UNIT['scout'] = (lambda **k: _u[0](**{**LOW, **k}), *_u[1:4], {**_u[4], **LOW}, _u[5])


class Dun(ma.Nag):
    def cloth(self, x0, x1, reach, design, grow, *a, fringe=None, **k):
        if design is not horse.quilt: return
        brown, edge = C('#6a3f22'), C('#c9962e')
        ma._Beast.cloth(self, -.20, .16, 9, lambda x, h, e, t: horse.pick(e < .012, edge, brown), .018, .10)

    def collar(self, *a, **k): pass
    def crupper(self, *a, **k): pass


_step = horse.step
horse.step = lambda x, a, b: 0 * x if isinstance(a, float) and isinstance(b, float) and (a, b) in ((.021, .009), (.017, .027)) else _step(x, a, b)      # his dun has no dapples
horse.Beast = lambda kind, coat, *a, **k: Dun(kind, '#d2a25a', *a, **k)


def short_spear(ha):
    g = joint(ha, (0, 0, -.018)); rod((-.44, 0, 0), (.62, 0, 0), .0135, mat('#9a6a34', .7), g, seg=8); rod((.52, 0, 0), (.58, 0, 0), .021, mat(TEAM, .8), g, seg=8)
    v = [(.60, 0, .011), (.60, .011, 0), (.60, 0, -.011), (.60, -.011, 0), (.65, 0, .026), (.65, .015, 0), (.65, 0, -.026), (.65, -.015, 0), (.80, 0, 0)]
    mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], mat('#d2dfe2', .4, .2), g, smooth=False); return g


gu.ARMS['scout'] = {'spear': short_spear}
_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd)
    if role == 'scout':
        edge = edged(TEAM, (.010, TEAM)); pe.dyed([(.272, .020, .070, -.050), (.225, .022, .118, -.088), (.10, .024, .138, -.118), (-.01, .026, .160, -.150)], edge, sp, n=7, amp=.16, dark=.55, seg=60)      # a short cloth over the shoulders
        s = joint(sp, (-.135, .010, .135)); s.rotation_euler = (0, 0, 0); ma.dhal(s, .088, True)
gu.dress = dress
