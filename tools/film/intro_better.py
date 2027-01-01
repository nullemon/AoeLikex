"""One command draws a whole better scene of the opening film on a machine with a graphics card (Windows, Linux or Mac), and packs it as a clip without sound:

    python tools/film/intro_better.py gate            the festive elephant, 96 pictures (48-143; 7.25 to 11.25 s of the film)
    python tools/film/intro_better.py horses          the gallop, 96 pictures (17.25 to 21.25 s)
    python tools/film/intro_better.py elephant        the war elephant, 96 pictures (21.25 to 25.25 s)

    python tools/film/intro_better.py gate 48 71      only a part: first and last picture. Parts may be drawn on different machines, each picture depends only on its number
    python tools/film/intro_better.py gate join       puts all pictures together, also those of other machines that were laid into the folder

Can be stopped and started again: pictures that exist are kept. Work lies in ../intro-better beside the clone. SAMPLES=64 W=1920 GPU=1 can be changed from outside.
It never touches assets/film/intro.mp4.
"""
import os, sys, subprocess as sp, shutil, venv
SPAN = {'gate': (48, 143), 'horses': (0, 95), 'elephant': (0, 95)}; HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if len(sys.argv) < 2 or sys.argv[1] not in SPAN: sys.exit(__doc__)
what = sys.argv[1]; join = sys.argv[2:3] == ['join']; a, b = map(int, sys.argv[2:4]) if len(sys.argv) > 3 else SPAN[what]; out = os.path.join(os.path.dirname(HERE), 'intro-better'); env = dict(os.environ); env.setdefault('GPU', '1'); env.setdefault('W', '1920'); env.setdefault('SAMPLES', '64'); env['CAST'] = os.path.join(out, 'cast'); os.makedirs(env['CAST'], exist_ok=True)
py = os.path.join(out, 'venv', 'Scripts' if os.name == 'nt' else 'bin', 'python' + ('.exe' if os.name == 'nt' else ''))
if not os.path.exists(py): venv.create(os.path.join(out, 'venv'), with_pip=True)
if sp.run([py, '-c', 'import bpy, scipy, numpy, PIL'], capture_output=True).returncode: sp.run([py, '-m', 'pip', 'install', '-q', 'bpy==5.3.1', 'numpy', 'scipy', 'pillow'], check=True)
pic = lambda k: os.path.join(out, what, '%04d.png' % k)
for i in ([] if join else range(a, b + 1, 12)):      # twelve pictures at a time: a stop costs little, memory is given back
    j = min(i + 11, b)
    if all(os.path.exists(pic(k)) for k in range(i, j + 1)): continue
    sp.run([py, '-W', 'ignore', os.path.join(HERE, 'tools', 'blender', 'opening_better.py'), out, what, '%d-%d' % (i, j)], env=env, check=True)
gone = [k for k in range(a, b + 1) if not os.path.exists(pic(k))]
if gone: sys.exit('missing: %s' % gone)
if shutil.which('ffmpeg'): sp.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-start_number', str(a), '-i', os.path.join(out, what, '%04d.png'), '-frames:v', str(b - a + 1), '-c:v', 'libx264', '-crf', os.environ.get('CRF', '12'), '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', os.path.join(out, what + ('' if (a, b) == SPAN[what] else '_%04d-%04d' % (a, b)) + '.mp4')], check=True)
print('ready:', out)
