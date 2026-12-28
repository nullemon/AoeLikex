# the ink drawings: exactly the drawing hand of tools/film/teaser.py.   python3 inkshot.py <work> <name> <picture> <pictures> <seconds to draw> <k0> "<words>"
import sys, os, importlib.util
w, name, pic, n, draw, k0, words = sys.argv[1:8]; A = os.environ.get('AOI', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'next76')); os.environ['AOI_ROOT'] = A
sys.argv = ['teaser.py', w]; sp = importlib.util.spec_from_file_location('teaser', A + '/tools/film/teaser.py'); t = importlib.util.module_from_spec(sp); sp.loader.exec_module(t)
t.ink(f'{w}/{name}.raw.mp4', pic, int(n), name=words or None, draw=float(draw), k0=float(k0), under=1)
