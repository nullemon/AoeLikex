"""A Mavala going up the rock at Sinhagad hand over hand on the rope (climbrope.py): shield on his back, both hands on the rope before his breast.

    python3 tools/blender/climber.py <outdir> ropeclimber:<dir>[:frames]    one direction
    python3 tools/blender/climber.py <outdir> sheet:ropeclimber             all eight into the game's sheet

One movement of eight pictures, `walk` (idle holds one of them). Dress as `mavala`, so that he does not change when he takes the rope. The rope itself is not in the picture.
"""
import sys, os
if __name__ == '__main__' and len(sys.argv) < 3: sys.exit(__doc__)
JOB = sys.argv[2].split(':'); WHO = 'ropeclimber'
sys.argv[2] = 'mavala:0'
import maratha as ma, pixel_art as X, people as pe, gunpowder as gu
from core import *
from people import P
pe.GEAR[WHO] = dict(pe.GEAR['mavala']); pe.KIN[WHO] = 'swordsman'; pe.OWN = (*pe.OWN, WHO); X.SIZE = ma.SIZES['mavala']; ma.JOB = JOB; pe.WHAT = WHO; gu.ARMS[WHO] = gu.ARMS['mavala']


def pull(i, n):
    """One hand grips far up while the other draws the rope down to the breast; the knee of the other side comes up."""
    t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); arm = lambda q: (.33 + .13 * q, 0, .84 + .20 * q); a, b = arm(c), arm(-c); up = max(0, s), max(0, -s)
    return P(sp=30, sy=9 * c, head=-26, hy=0, dz=.02, py=-6 * c, foot=0, pitch=0, hR=(34 - 24 * c + 20 * up[1], 9), kR=48 - 22 * c + 34 * up[1], hL=(34 + 24 * c + 20 * up[0], 9), kL=48 + 22 * c + 34 * up[0],
             armR=1, armL=1, oR=(a[0], -.035, a[2]), oL=(b[0], .035, b[2]), vR=(-.4, -1, -.7), vL=(-.4, 1, -.7))


pe.SETS[WHO] = [('idle', 1, '', lambda i, n: pull(1, 8)), ('walk', 8, '', pull)]; pe.TIMES[WHO] = {}; pe.TWIN[WHO] = {2: 0}
_dress = gu.dress
def dress(J, role, sp, pel, hd):
    _dress(J, role, sp, pel, hd)
    if role == WHO:
        for k in ('shield',): [bpy.data.objects.remove(o) for o in list(J[k].children)]
        s = joint(sp, (-.100, .010, .100)); s.rotation_euler = (0, R(-4), 0); ma.dhal(s, .150, True)
gu.dress = dress
_apply = pe.apply
def apply(J, p, d, *a, **k):
    _apply(J, p, d, *a, **k); [setattr(o, 'hide_render', True) for j in J.get('items', {}).values() for o in (j, *j.children_recursive)]
    bpy.context.view_layer.update(); low = min((J['an' + q].matrix_world.translation.z for q in 'LR')); J['root'].location.z -= low - .075      # the lower foot stands on the rock
    bpy.context.view_layer.update()
X.apply = apply

if __name__ == '__main__':
    if JOB[0] == 'sheet': X.assemble(WHO)
    else:
        if len(JOB) > 2: os.environ['FR'] = JOB[2]
        X.render_dir(WHO, int(JOB[1])); print('done', JOB)
    if os.path.exists(X.TMP): os.remove(X.TMP)
