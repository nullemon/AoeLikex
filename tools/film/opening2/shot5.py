"""New cut of the opening film: the commander on his elephant lowers his arm on the stroke, then the trunk goes up. Scene 4 of The Drum from another side: from before the elephant, low.
    python shot5.py first last width samples folder [step]        pictures as in scene4.py (stroke 384). EYE=x,y,z:x,y,z  LENS"""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_h, '..', 'drum')); [os.environ.setdefault(k, v) for k, v in dict(LENS='56', SUNB='165', SUNH='12', FACE='270', FILL='230', EXPO='-1.4').items()]
sys.path.insert(0, os.path.join(_h, '..', 'drum', 'scene45')); import meadow      # this one, not the meadow of scene 2, which has the same name
import numpy as np, scene4 as S4
from scene4 import OF, V3, ease
def eye(t):
    if 'EYE' in os.environ: a, b = [V3(*map(float, q.split(','))) for q in os.environ['EYE'].split(':')]; return a, b
    q = min(1, max(0, (t - 14.5) / 3.5)); return V3(8.7 - .5 * q, -3.25 + .15 * q, 1.30 + .08 * q), V3(.85, .22, 3.66 + .05 * q)
class Scene(S4.Scene):
    def to(s, pic):
        super().to(pic); t = pic / 24; OF.rail(s.cam, [OF.look(*eye(t + i / 24)) for i in (0, 1)]); a, b = eye(t); f = (b - a) / np.linalg.norm(b - a); s.cam.data.dof.focus_distance = float((V3(.0, -.15, 4.6) - a) @ f)
if __name__ == '__main__':
    a, b, w, spp, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(d, exist_ok=True); L = [i for i in range(a, b + 1, st) if not os.path.exists(os.path.join(d, '%04d.png' % (i + 1000)))]
    if L:
        S = Scene(w, spp)
        for i in L: S.draw(i, os.path.join(d, '%04d.png' % (i + 1000)))
