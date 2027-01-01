"""The young rider of scene5b.py in the charge. Gallop at full stretch, body over the neck and the shout come from opening2/lean.py and act6.py; the sword arm is this scene's own: a hand that closes, blade upright
before the shoulder, and on the stroke at 19.0 s he thrusts it forward over the horse's head, the elbow bent.
    python ride2.py                                    -> ride5.npz, ride5_1.blend in HERO_TMP (about 17 minutes); then ../../opening2/act6.py finish, thin.py ride5
    python ride2.py look out.png seconds ...           his pose in clay          import ride2 puts gallop and sword into seat.py for the scene (before scene5)"""
import sys, os; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_h, os.path.join(_h, '..'), os.path.join(_h, '..', '..', 'opening2')]
import seat as ST, lean; from seat import *
TH = lambda q: 74. - 32. * min(1, max(0, q))      # between the line of the hand and the blade
A, M_, B = V3(.50, -.36, 1.74), V3(.16, -.66, 2.14), V3(.74, -.50, 2.21)      # grip: carried, drawn back, thrust
def right(t):
    """place of the sword's grip and the way of its blade, before the seat moves"""
    q = ST.sword(t); p = lambda f: math.cos(2 * math.pi * (t / .5 - f)); u = max(0, min(1, q)); g = A * (1 - q) ** 2 + 2 * M_ * q * (1 - q) + B * q * q if q <= 1 else B + (B - M_) * 2 * (q - 1); w = 4 * u * (1 - u); d = V3(-.10, -.14, 1) * (1 - q) + V3(.90, .02, .44) * q + V3(-.45, -.10, .2) * w
    return g + V3(.010 * p(.3), 0, .016 * p(.55)), d / np.linalg.norm(d) + V3(.035 * p(.6), 0, 0)
ST.right = right
def ride():
    """ride1.py with the body of act6.py and this arm"""
    import act6, truefist; ride1 = act6.ride1; ride1.right = right; NOW = [0.]
    class Grip:
        @staticmethod
        def fist(P, S, g, s, n, el): return truefist.fist(P, S, g, s, n, el, th=TH(ST.sword(NOW[0])) if S == 'R' else None)
    q = act6.src; ride1.grip = Grip; ride1.NOW = NOW
    for a, b in (("B = horse(t); I = np.eye(4)", "NOW[0] = t; B = horse(t); I = np.eye(4)"), ("el = V3(-.35, -.75, 1.45) * (1 - q) + V3(-.05, -1.10, 1.95) * q", "el = V3(-.25, -.70, 1.20) * (1 - q) + V3(-.10, -1.30, 1.75) * q"), ("dr(palm(q, d, probe))", "dr(V3(-.10, 1, .05) * (1 - q) + V3(-.20, 1, -.10) * q)")): assert q.count(a) == 1, a; q = q.replace(a, b)
    return ride1, q
def look(ride1, q, out, T):
    import common, bpy; from PIL import Image
    def LOOKER(take, arm, b, P, Gi):
        from mathutils import Vector; common.testlight(); W = Image.new('RGB', (520 * len(T), 1040)); m = common.plain('wood', (.5, .4, .1)); st = None
        for i, t in enumerate(T):
            I = take(t, 1); print(t, 'miss mm', (np.array(I['miss']) * 1000).round(1), flush=True); g, d = right(t); g = (I['D'] @ np.append(g, 1))[:3]; d = I['D'][:3, :3] @ d; a, e = [Vector((Gi @ np.append(p, 1))[:3]) for p in (g - d * .07, g + d * .80)]
            if st: bpy.data.objects.remove(st)
            st = common.stick(a, e, .0135, m); c = np.array(P.head('spine01')); w = np.array(P.head('wrist.R'))
            for j, (at, to, ln) in enumerate(((c + (-3.3, -.9, -1.2), c + (0, -.2, .1), 52), (w + (-.75, -.3, .05), w + (0, -.05, .03), 50))): n = 'look%d%d.png' % (i, j); common.shot(n, tuple(at), tuple(to), ln, (520, 520), spp=8); W.paste(Image.open(common.TMP + n).convert('RGB'), (i * 520, j * 520)); os.remove(common.TMP + n)
        W.save(out)
    ride1.LOOKER = LOOKER; exec(q[:q.index("    F0, F1, F2 = 1, 24,")].replace("if os.environ.get('PROBE'):", "if 0:") + "    LOOKER(take, arm, b, P, Gi)\n", ride1.__dict__); ride1.main()
if __name__ == '__main__':
    a = sys.argv[1:]; sys.argv = ['ride1.py']; ride1, q = ride()
    if a[:1] == ['look']: look(ride1, q, a[1], [float(x) for x in a[2:]])
    else: exec(q, ride1.__dict__); ride1.main()
