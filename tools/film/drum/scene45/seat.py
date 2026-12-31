"""The young rider on his galloping horse: where everything is at a moment of the film. Two measures are used:
  travel: the horse at its place of rest, facing +X, moving on with it (metres);   sim: the man of tools/film/men, who faces -Y. G0 leads from sim to travel.
One stride lasts half a second, so a hind hoof comes down on every stroke of the drum (17.0, 17.5 ... s)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'blender'))
S2 = next((p for p in (os.environ.get('SCENE2', ''), os.path.join(HERE, '..', 'scene2', 'scripts')) if p and os.path.isdir(p)), None)      # the scripts of scene 2 (rider, horse's head); they lie on the laptop's branch
BASE = os.path.join(ROOT, 'tools', 'film', 'men', 'base'); os.environ.setdefault('MH_DATA', os.path.join(BASE, 'mpfb_data')); os.environ.setdefault('MH_SKIN', os.path.join(BASE, 'textures'))
import numpy as np
import opening_horse as HO
from opening_elephant import V3, R, rot, move, about
T0, LEAN, TOP = 17., 11., 1.512      # start of the scene in the film; how far he leans from the seat; height of the saddle under him
GAIT = HO.Canter(.5, 4., 0., 0., 0., 'R', seed=3, own=dict(nod=.9, high=2.))
def ease(x, a, b): q = min(1, max(0, (x - a) / (b - a))); return q * q * q * (q * (6 * q - 15) + 10)
def horse(t):
    """bones of the horse, standing on the spot (t: seconds since the scene began)"""
    B = GAIT.pose(t); M = move((-GAIT.v * t, 0, 0)); return {k: M @ m for k, m in B.items()}
ZM = float(np.mean([horse(q / 24)['loin'][2, 3] - horse(q / 24)['loin'][0, 2] * 0 for q in range(12)]))
def seat(t, B=None):
    """how the man's seat moves: most of the horse's rise and fall, half of its rocking"""
    L = (B or horse(t))['loin']; A = L * .55 + np.eye(4) * .45; u, _, v = np.linalg.svd(A[:3, :3]); A = np.eye(4); A[:3, :3] = u @ v; c = V3(0, 0, TOP); to = (L @ np.append(c, 1))[:3]; mid = c + [0, 0, MEAN]; A[:3, 3] = mid + (to - mid) * [.8, .8, .86] + [0, 0, .006] - A[:3, :3] @ c
    p = lambda f: math.cos(2 * math.pi * (t / .5 - f)); return A @ about(c, rot('y', 2.2 * p(.45)), rot('x', 1.0 * p(.3)))
MEAN = float(np.mean([(horse(q / 24)['loin'] @ np.array((0, 0, TOP, 1)))[2] - TOP for q in range(12)]))
def g0(crotch): return move((-.02, 0, TOP)) @ rot('y', LEAN) @ rot('z', 90) @ move(-np.asarray(crotch, float))
def sword(t):
    """0: he carries the blade upright at his shoulder; 1: raised, pointing forward (on the stroke at 19.0 s)"""
    return ease(t, 1.24, 2.02) + .045 * math.exp(-max(0, t - 2.0) * 6) * math.sin(max(0, t - 2.0) * 17) * (t > 2.0)
def right(t):
    """place of the sword's grip and the way of its blade, before the seat moves"""
    q = sword(t); p = lambda f: math.cos(2 * math.pi * (t / .5 - f)); a, b = V3(.17, -.40, 1.76), V3(.27, -.40, 2.47); m = V3(.10, -.74, 2.02); g = a * (1 - q) ** 2 + 2 * m * q * (1 - q) + b * q * q if q <= 1 else b + (b - m) * 2 * (q - 1); d = V3(-.20, -.10, 1) * (1 - q) + V3(1.05, -.10, .42) * q
    return g + V3(.008 * p(.3), 0, .014 * p(.55)), d / np.linalg.norm(d) + V3(.035 * p(.6), 0, 0)


class Keys:
    """Bones keyed picture by picture, each quaternion on the same side as the one before: else Blender turns the bone the long way round between two pictures and the arm tears its sleeve."""
    def __init__(s): s.q = {}; s.big = {}
    def __call__(s, arm, f):
        for b in arm.pose.bones:
            q = b.rotation_quaternion.copy(); p = s.q.get(b.name)
            if p is not None:
                q.make_compatible(p); a = 2 * math.degrees(math.acos(min(1, abs(q.dot(p)))))
                if f > 25 and a > s.big.get(b.name, (0, 0))[0]: s.big[b.name] = (round(a, 1), f)
            s.q[b.name] = q; b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=f); b.keyframe_insert('location', frame=f)
    def most(s): return sorted(((v, k) for k, v in s.big.items()), reverse=True)[:6]
