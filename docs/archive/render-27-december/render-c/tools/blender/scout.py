"""The scout: a light Indian rider who goes ahead and sees far. No armour, a small turban, a short cloak in the player's colour, a slim light dun horse
without cloth armour, a small round shield on his back, one short javelin held low, a little signal horn at the belt.

    python3 tools/blender/scout.py <outdir> scout:<dir>                  one direction, every frame
    python3 tools/blender/scout.py <outdir> scout:<dir>:<frame,frame>    chosen frames only
    python3 tools/blender/scout.py <outdir> sheet:scout                  packs the eight directions into <outdir>: scout.png (scout_2.png) and scout.json, the manifest entry
The movements and the frame counts are the horseman's; only the arm that carries the javelin and the calmer seat are his own. All of his dress is ours."""
import sys, os, json, random, types
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
ASKED = sys.argv[2]; SHEET = ASKED.startswith('sheet:'); JOB = ASKED.split(':')
sys.argv[2] = 'scout:0'
import maratha as ma      # it readies the picture for a rider; from it: the round shield and the plain country horse
import pixel_art as X, people as pe, mounted as mo, gunpowder as gu, moves_horse as mh, horse, bury as bu
from core import *
from core import OUT
from people import edged, on, C, CRM, GLD, MAD

DUN = '#c9a263'      # the colour of no other rider's horse
pe.GEAR['scout'] = dict(skin='#9a6238', torso='tunic', coat=edged('#d9c49a', (.012, '#6b4a2a')), skirt=edged('#d9c49a', (.012, '#6b4a2a')), sleeve=edged('#d9c49a', (.012, '#6b4a2a')), long='#d9c49a',
                        dhoti=edged('#e8dcc0', (.012, '#5a3a22')), nopleat=True, hem=.200, beard=None, tache='up', hat='pagri', plain=True, cloth=CRM, trim=TEAM, shins='boot', boot=('#5a3018', '#8a5a30', '#e8dcc0'))
pe.KIN['scout'] = 'horseman'; pe.OWN = (*pe.OWN, 'scout'); pe.SETS['scout'] = list(pe.SETS['horseman'])
for table in (pe.TIMES, pe.TWIN):
    if 'horseman' in table: table['scout'] = table['horseman']
pe.WHAT = 'scout'
X.MOUNTED = (*X.MOUNTED, 'scout'); X.RIDERS.append('scout'); bu.SINK['scout'] = (.05, .085); X.SIZE = .75


# ------------------------------------------------------------------ how he sits: the javelin low along the horse's side, the body quiet
rest = mh.rider(dict(**mh.L_, armR=1, sp=5, oR=(.10, -.275, .665), vR=(-.7, -.6, -.6), ax=(1, -.14, -.22)))
mh.WHO = (*mh.WHO, 'scout'); mh.UNIT['scout'] = (rest, mh.hg, mh.lance_thrust, mh.lance_stab, dict(oR=(.09, -.275, .69), ax=(1, -.12, -.10)), {})
_ride = mh.ride


def ride(who, t):
    """The horseman's gallop, with less than half its rise and swing: he keeps watch while he rides."""
    r = _ride(who, t)
    if who != 'scout': return r
    a, b = _ride(who, 0.), _ride(who, .5)
    for k in ('sp', 'sz', 'sx', 'head'): m = (a[k] + b[k]) / 2; r[k] = m + (r[k] - m) * .4
    return r


mh.ride = ride


# ------------------------------------------------------------------ a slim horse, bare but for a small pad and a plain bridle
def slim(rings): return [(x, z + h * .14, w * .84, h * .86) for x, z, w, h in rings]      # the back stays where it was, the belly goes up


horse.TRUNK, horse.TRUNK0 = slim(horse.TRUNK), slim(horse.TRUNK0); horse.SHAPE.clear()
_lump = horse.lump
horse.lump = lambda x, y, z, a, b, c, *q, **k: _lump(x, y * .84, z, a * .97, b * .72, c * .90, *q, **k)      # the muscles lie flatter on a lean horse


_paint = horse.paint


class Plain(random.Random):
    def uniform(self, a, b): return .001      # no dapples: every spot of them shrinks to nothing


def paint(v, hollow, coat):
    keep, horse.random = horse.random, types.SimpleNamespace(Random=Plain)
    try: return _paint(v, hollow, coat)
    finally: horse.random = keep


horse.paint = paint


class Dun(ma.Nag):
    def cloth(self, x0, x1, reach, design, grow, *a, fringe=None, **k):
        if design is not horse.quilt: return
        pad, edge = C('#6a4226'), C('#3a2414')
        ma._Beast.cloth(self, -.17, .17, 5, lambda x, h, e, t: horse.pick((h > .010) & (h < .022), edge, pad), .016, .02)

    def collar(self, *a, **k): pass
    def crupper(self, *a, **k): pass


horse.Beast = lambda kind, coat, *a, **k: Dun(kind, DUN, *a, **k)


# ------------------------------------------------------------------ what he carries
def javelin(ha):
    """One short throwing spear: a dark cane shaft, a small leaf of steel, a tuft in the owner's colour below it."""
    g = joint(ha, (0, 0, -.018)); cane = mat('#8a5a2a', .6); steel = mat('#d2dfe2', .4, .2)
    rod((-.34, 0, 0), (.52, 0, 0), .0135, cane, g, seg=8); rod((-.38, 0, 0), (-.34, 0, 0), .004, mat('#8d9ba0', .4, .3), g, .014)
    rod((.50, 0, 0), (.54, 0, 0), .018, mat('#f0b030', .3, .6), g, seg=8); rod((.45, 0, 0), (.50, 0, 0), .030, mat(TEAM, .85), g, .016, seg=8)
    v = [(.54, 0, .010), (.54, .010, 0), (.54, 0, -.010), (.54, -.010, 0), (.59, 0, .030), (.59, .010, 0), (.59, 0, -.030), (.59, -.010, 0), (.72, 0, 0)]
    mesh(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)], steel, g, smooth=False); return g


gu.ARMS['scout'] = {'spear': javelin}
_dress = gu.dress


def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd)
    if role != 'scout': return
    # the short cloak: from the shoulders to the saddle, standing off the back a little as it goes down, in soft folds
    n, m = 24, 14; v, c = [], []
    for j in range(m + 1):
        t = j / m; z = .262 - .330 * t; half = .092 + .072 * min(1, t * 1.6); back = -.084 - .150 * t ** 1.4
        for i in range(n + 1):
            u = i / n * 2 - 1; fold = math.sin(u * 9) * .012 * t
            v.append((back + .075 * abs(u) ** 2.2 + fold, u * half, z - .018 * t * abs(u)))
            c.append(C(GLD) if j == m else np.array(C(TEAM)) * (1 - .22 * t * (.5 - .5 * math.sin(u * 9))))
    mesh(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mat('#ffffff', .9, vcol=True), sp, cols=c)
    tube([on(a, .258, .014) for a in range(0, 360, 20)], .012, mat(TEAM, .85), sp, closed=True, seg=6)      # where it is tied round the neck
    s = joint(sp, (-.150, 0, .135)); s.rotation_euler = (0, R(-14), 0); ma.dhal(s, .100, True)      # the small shield, over the cloak
    bone, bronze = mat('#efe3c0', .45), mat('#c4843a', .35, .5); pts = [(-.015, .128, .012), (.020, .142, -.022), (.062, .146, -.030), (.100, .142, -.006)]
    tube(pts, [.006, .012, .017, .023], bone, pel, seg=8); [ball(r, bronze, pel, p, seg=8) for p, r in ((pts[0], .009), (pts[-1], .016))]      # the signal horn
    tube([(-.015, .128, .012), (.010, .122, .050), (.075, .112, .045), (.085, .140, -.006)], .0045, mat('#4a2412', .8), pel, seg=5)


gu.dress = dress


if __name__ == '__main__':
    if SHEET:
        entry = {}; X.SPR = OUT; X.manifest = lambda edit: edit({'units': entry}); import sheets; sheets.SPR = OUT
        X.assemble('scout'); json.dump({'group': 'units', 'entry': entry['scout']}, open(os.path.join(OUT, 'scout.json'), 'w'))
    else:
        if len(JOB) > 2: os.environ['FR'] = JOB[2]
        X.render_dir('scout', int(JOB[1]))
    if os.path.exists(X.TMP): os.remove(X.TMP)
    print('done', ASKED)
