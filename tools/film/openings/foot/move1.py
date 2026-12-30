"""Opening 1, step 1: the movement. The bull walks, his left fore foot comes down at exactly 2.0 s in the puddle at (0, .385), lifted high before.   python3 move1.py"""
import sys, os
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'blender'); D = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, B); os.environ.setdefault('CAST', os.path.join(D, '..', 'opening', 'cast')); N = 146
sys.argv = ['x', 'move', D, 'elephant']
import numpy as np, math, opening_film as FM, opening_cloth as OC, opening_elephant as EL
from opening_elephant import Walk, Bull, Dress, shape, V3, smooth, LAND
BED = -.030


class March(Walk):
    """The same true walk, but one step is lifted high and set down hard."""
    HERO = {('FL', 1): .27, ('FR', 1): .05}
    def foot(s, leg, t):
        c, pitch, load, sw = super().foot(leg, t); p = (t - s.t0) / s.T - LAND[leg]; n = math.floor(p)
        if sw >= 0 and (leg, n + 1) in s.HERO: h = s.HERO[leg, n + 1]; c = c + V3(0, 0, h * (smooth(sw / .5) if sw < .5 else 1 - ((sw - .5) / .5) ** 2.3))
        return c, pitch, load, sw


def ground(x, y): return BED if y > .1 and math.hypot(x - 0, y - .40) < .45 else 0.
def walk():
    w = March(2., 1.64, t0=-.5, x0=0., heavy=1.25); x = w.foot('FL', 2.3)[0]; w = March(2., 1.64, t0=-.5, x0=-x[0], ground=ground, heavy=1.25); return w


if __name__ == '__main__':
    w = walk(); print('foot at', w.foot('FL', 2.3)[0], flush=True); [print('%.2f' % t, w.foot('FL', t)[0].round(3), round(w.foot('FL', t)[1])) for t in np.arange(1.4, 2.25, 1 / 12)]
    b = Bull(w, .02, FM.CAST, Dress(), OC.Wind((-1.3, .25, 0), .35, 2)); r = b.run(0, N + 1, 24, warm=3.); print('walked', {k: round(max(v), 3) for k, v in w.reach.items()}, flush=True); r = FM.ears_clear(b, r)
    np.savez_compressed(os.path.join(D, 'bull.npz'), t=[q['t'] for q in r], B=np.array([q['B'] for q in r], np.float32), load=np.array([[q['load'][k] for k in LAND] for q in r], np.float32), ears=np.array([q['ears'] for q in r], np.float32), tail=np.array([q['tail'] for q in r], np.float32), dress=np.array([q['dress'] for q in r], np.float32))
    import opening_land as LA
    F = LA.army_flags(); [f.run(N + 1, 3., sub=18) for f in F]; np.savez_compressed(os.path.join(D, 'flags.npz'), **{'f%d' % i: np.array(f.rec, np.float32) for i, f in enumerate(F)}); print('flags', flush=True)
    s = shape(.01, D); print('skin', len(s['V']), flush=True)
