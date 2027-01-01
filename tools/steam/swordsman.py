"""The commander for the key art: as in scene 4 of The Drum, but his right fist points a sword forward, and he leans after it.   python swordsman.py   (about four minutes) -> HERO_TMP/key1.blend, key1.npz"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); DRUM = os.path.join(HERE, '..', 'film', 'drum'); S2 = os.environ.get('SCENE2') or os.path.join(DRUM, 'scene2', 'scripts'); sys.path[:0] = [os.path.join(DRUM, 'scene45'), S2]
GRIP = ((-.34, -.62, 1.40), (-.42, -.84, .40))      # where the fist is and the way the blade points, seen from him: x to his left, -y before him
def register():
    import men, cmd1, hero
    men.MEN['key1'] = men.like('cmd4', stance='stand'); hero.BLINK['key1'] = (-999,); hero.LOOK['key1'] = {**hero.LOOK['cmd4']}
def take(P, L, t):
    import cmd1, importlib.util, pose; from mathutils import Vector
    sp = importlib.util.spec_from_file_location('grip', os.path.join(DRUM, 'figure', 'grip.py')); grip = importlib.util.module_from_spec(sp); sp.loader.exec_module(grip); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    for o in P.p: o.matrix_basis.identity()
    for n, f in (('spine05', .1), ('spine04', .2), ('spine03', .25), ('spine02', .25), ('spine01', .2)): P.axis(n, X, 24 * f); P.axis(n, Z, 12 * f); P.axis(n, Y, 3 * f)
    for n, f in (('neck01', .25), ('neck02', .25), ('head', .5)): P.axis(n, X, -9 * f); P.axis(n, Z, -9 * f)
    P.axis('clavicle.R', Y, 8); P.axis('clavicle.R', Z, 10); P.axis('shoulder01.R', Y, 5); pose.up(); miss = grip.fist(P, 'R', GRIP[0], GRIP[1], (.95, -.30, .1), (-.70, .0, .95))[3]; print('grip missed by', miss)
    P.limb('upperarm01.L', 'lowerarm01.L', 'wrist.L', Vector((.245, -.235, 1.03)), (.75, .45, 1.15)); P.hand('L', (-.55, -.45, -.60), (-.35, .85, -.2)); [P.curl('L', f, (34, 40, 22)) for f in (2, 3, 4, 5)]; pose.up(); return miss
if __name__ == '__main__':
    if 'finish' in sys.argv: sys.argv = sys.argv[:1]; register(); import hero; hero.finish('key1')
    else:
        sys.argv = sys.argv[:1]; register(); import cmd1, subprocess; cmd1.WHO = 'key1'; cmd1.LAST = cmd1.FIRST + 1; cmd1.take = take; cmd1.main(); subprocess.check_call([sys.executable, os.path.abspath(__file__), 'finish'])
