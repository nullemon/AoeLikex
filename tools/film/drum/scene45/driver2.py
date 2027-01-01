"""The driver behind the elephant's ears for scene4b.py: opening2/act.py mah4, with a hand that closes round the goad.     python driver2.py ; python driver2.py finish"""
import sys, os, inspect; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_h, os.path.join(_h, '..', '..', 'opening2')]; A = sys.argv[1:]; sys.argv = ['act.py', 'mah4']
import act; cmd1, hero = act.men_(); import truefist
if A == ['finish']: hero.finish('mah4')
else:
    q = inspect.getsource(cmd1.sit); i = q.index('import importlib.util'); j = q.index('X, Y, Z = '); cmd1.truefist = truefist; q = q[:i] + 'grip = truefist; ' + q[j:]; exec(q, cmd1.__dict__); cmd1.WHO = 'mah4'; sys.argv = ['cmd1.py', 'mah4']; cmd1.main()
