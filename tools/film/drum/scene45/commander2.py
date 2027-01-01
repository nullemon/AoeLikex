"""The commander of scene4b.py: gesture, firm hand and grim face of opening2/act.py, but before the throw he holds the hand bent beside his head, so that a near camera has it in the picture from the beginning.
    python commander2.py ; python commander2.py finish        python commander2.py look out.png pictures ...  (clay)"""
import sys, os, inspect; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_h, os.path.join(_h, '..', '..', 'opening2')]; A = sys.argv[1:]; sys.argv = ['act.py', 'cmd4']
import act; q = inspect.getsource(act.men_)
for a, b in (("a = 96 - 99 * q", "a = 49 - 52 * q"), ("r = .520 + .020 * (1 - up)", "r = .400 + .140 * (1 - up)"), ("P.hand('R', d + Vector((.02, 0, .10 * (1 - up))), pn)", "P.hand('R', d * (1 - .6 * up) + Vector((.02, 0, .10 * (1 - up) + .75 * up)), pn)")): assert q.count(a) == 1, a; q = q.replace(a, b)
exec(q, act.__dict__); cmd1, hero = act.men_(); cmd1.WHO = 'cmd4'
if A == ['finish']: hero.finish('cmd4')
elif A[:1] == ['look']:
    f = open(act.__file__).read(); i = f.index("import bpy; from PIL import Image; c, h = men_()"); j = f.index("    else:\n        c, h = men_()"); sys.argv = ['act.py', 'look'] + A[1:]; act.__dict__['os'] = os; exec('if 1:\n        ' + f[i:j], act.__dict__)
else:
    m = inspect.getsource(cmd1.main).replace("wd.field.strength = 1.3", "wd.field.strength = 9.").replace("math.radians(-25)", "math.radians(-62)"); exec(m, cmd1.__dict__); cmd1.main()
