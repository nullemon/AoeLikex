"""The young rider of scene5b.py: ride1.py with a sword hand that closes and a wrist that is straight. He carries the blade upright before his shoulder; on the stroke at 19.0 s the arm goes up and forward with it.
    python ride2.py ; python ride2.py finish          -> ride5.npz, ride5.blend in HERO_TMP (about 15 minutes, 10 s)          import ride2 puts the new way of the sword into seat.py for the scene"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seat as ST; from seat import *
TH = lambda t: 72. - 10. * min(1, max(0, ST.sword(t)))      # between the line of the hand and the blade
def right(t):
    """place of the sword's grip and the way of its blade, before the seat moves"""
    q = ST.sword(t); p = lambda f: math.cos(2 * math.pi * (t / .5 - f)); a, m, b = V3(.37, -.35, 1.80), V3(.10, -.62, 2.22), V3(.62, -.33, 2.47); g = a * (1 - q) ** 2 + 2 * m * q * (1 - q) + b * q * q if q <= 1 else b + (b - m) * 2 * (q - 1); w = 4 * max(0, min(1, q)) * (1 - max(0, min(1, q))); d = V3(-.06, -.16, 1) * (1 - q) + V3(.12, -.10, 1) * q + V3(-.35, -.10, 0) * w
    return g + V3(.008 * p(.3), 0, .014 * p(.55)), d / np.linalg.norm(d) + V3(.035 * p(.6), 0, 0)
ST.right = right
def ride():
    import ride1, truefist; ride1.right = right
    NOW = [0.]
    class Grip:
        @staticmethod
        def fist(P, S, g, s, n, el):
            if S == 'L': return truefist.fist(P, S, g, s, n, el)
            return truefist.fist(P, S, g, s, n, el, th=TH(NOW[0]))
    import inspect; q = inspect.getsource(ride1.main); ride1.grip = Grip
    ride1.NOW = NOW
    for a, b in (("B = horse(t); I = np.eye(4)", "NOW[0] = t; B = horse(t); I = np.eye(4)"), ("el = V3(-.35, -.75, 1.45) * (1 - q) + V3(-.05, -1.10, 1.95) * q", "el = V3(-.35, -.55, 1.30) * (1 - q) + V3(.15, -1.00, 1.70) * q"), ("dr(palm(q, d, probe))", "dr(V3(-.10, 1, .05) * (1 - q) + V3(-.25, 1, -.10) * q)")): assert q.count(a) == 1, a; q = q.replace(a, b)
    global SRC; SRC = q; exec(q, ride1.__dict__); return ride1
if __name__ == '__main__':
    if sys.argv[1:] == ['finish']: import hero; hero.finish('ride5')
    else: sys.argv = ['ride1.py']; ride().main()
