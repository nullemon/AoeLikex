"""What scene 5 needs of movement, each once and side by side: hair of the eight riders and of the hero's horse, the walk of the three elephants.   python prep5.py [names]"""
import sys, os, subprocess, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); JOBS = ['hair'] + ['r%d' % i for i in range(8)] + ['b0', 'b1', 'b2']
def one(j):
    import scene5 as S; from scene5 import C, OF, V3
    if j == 'hair': S.hero_rider()
    elif j[0] == 'r': S.crowd_rider(int(j[1]), dressed=False)
    else: S.crowd_bull(int(j[1]))
if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '-one': one(sys.argv[2]); sys.exit()
    todo = sys.argv[1:] or JOBS; run = []; n = max(1, int(os.environ.get('JOBS', os.cpu_count() or 4))); env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1'); t0 = time.time()
    while todo or run:
        while todo and len(run) < n: j = todo.pop(0); run.append((j, subprocess.Popen([sys.executable, os.path.abspath(__file__), '-one', j], env=env)))
        for q in run[:]:
            if q[1].poll() is not None: run.remove(q); print(q[0], 'ok' if q[1].returncode == 0 else 'FAILED', round(time.time() - t0), 's', flush=True)
        time.sleep(.5)
