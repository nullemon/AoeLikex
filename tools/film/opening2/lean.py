"""How the young rider of shot 6 and his horse go: one place for act6.py (his body and clothes) and shot6.py (horse, reins, blade). Import it before ride1 and scene5."""
import os, numpy as np, seat as ST, opening_horse as HO
E = lambda k, d: float(os.environ.get(k, d)); rot, about = ST.rot, ST.about
class Gallop(HO.Canter):
    """at full stretch: neck long and low, muzzle pushed forward, a longer stride, the back works more"""
    def pose(s, t):
        B = super().pose(t); N = B['neck2']; B['head'] = N @ about(HO.PO, rot('y', -E('MUZZLE', 20))) @ np.linalg.inv(N) @ B['head']; return B
ST.GAIT = Gallop(.5, E('STRIDE', 4.5), 0., 0., 0., 'R', seed=3, own=dict(nod=1.25, high=-E('LOWNECK', 15), rock=1.35, rise=1.25))
ST.MEAN = float(np.mean([(ST.horse(q / 24)['loin'] @ np.array((0, 0, ST.TOP, 1)))[2] - ST.TOP for q in range(12)]))
ST.LEAN = E('LEAN', 30); _r = ST.right
def right(t):
    """the arm is bent at the elbow, the blade points forward over the horse's head"""
    g, d = _r(t); q = ST.sword(t); d = d / np.linalg.norm(d) + ST.V3(.42, 0, .30) * q; return g + ST.V3(.30 + .20 * q, .05 * q, -.14 - .16 * q), d / np.linalg.norm(d)
ST.right = right
REIN = tuple(float(x) for x in os.environ.get('REIN', '.60,.02,1.60').split(','))      # where his left fist holds the reins, beside the saddle bones: low over the withers
