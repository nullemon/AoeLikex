"""New cut of the opening film: the charge, beside and a little before the young rider. Scene 5 of The Drum from another place.
    python shot6.py first last width samples folder [step]        pictures as in scene5.py (408..527). EYE=x,y,z:x,y,z  LENS"""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_h, '..', 'drum')); os.environ.setdefault('LENS', '36')
sys.path.insert(0, os.path.join(_h, '..', 'drum', 'scene45')); import meadow      # this one, not the meadow of scene 2, which has the same name
import scene5 as S5
from scene5 import V3
def eye(t): q = min(1, max(0, (t + .5) / 6)); return V3(4.3 - .9 * q, -1.75 - .35 * q, 1.05 + .25 * q), V3(.25, .15, 1.72 + .05 * q)
S5.eye = eye
if __name__ == '__main__':
    a, b, w, spp, d = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; st = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(d, exist_ok=True); L = [i for i in range(a, b + 1, st) if not os.path.exists(os.path.join(d, '%04d.png' % (i + 1000)))]
    if L:
        S = S5.Scene(w, spp)
        for i in L: S.draw(i, os.path.join(d, '%04d.png' % (i + 1000)))
