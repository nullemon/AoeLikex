"""The intro of Age of India, one film of 40 seconds, from the scenes the owner chose on 28 December 2026:
the city gate (no words) | the elephant in the gate | riders before the fort in the rain | horses | war elephant | flag | the conch and the night of lamps 
and on the last great note the title: END=gold in the sky over the lit fort, END=red carved in the red wall.
python3 cut.py out.mp4 [W H crf]      The horns sound twice: at the gate a little softer, at the end in full."""
import subprocess, sys, os
import numpy as np
S = '/tmp/claude-0/s/147468862314/scratchpad/'; SR = 44100; F = 24; out = sys.argv[1]; W, H, CRF = (sys.argv[2:5] + ['1920', '1080', '17'][len(sys.argv) - 2:])[:3]
OLD = os.environ.get('OLD', '/home/user/AoeLikex/assets/film/intro.mp4'); LAMPS = S + 'show/night-of-lamps-HD.mp4'
MELT = 1.25; T0 = 7.25                                  # the gate melts into the first old scene
GOLD = os.environ.get('END', 'gold') == 'gold'; A, B = (12., 22.), (28., 39.5)                          # what is kept of the old film; every cut lies on the first beat of a bar
T1 = T0 + A[1] - A[0]; T2 = T1 + B[1] - B[0]; NOTE = 6.5; T3 = T2 + NOTE; ALL = T3 + (247 / 24 - NOTE if GOLD else 4.4)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
y = np.zeros((int(ALL * SR) + 1, 2)); db = lambda v: 10 ** (v / 20)
def lay(x, t, g=0.):
    i = int(t * SR); n = min(len(x), len(y) - i); y[i:i + n] += x[:n] * db(g)
def env(x, pts): t = np.arange(len(x)) / SR; return x * np.interp(t, *zip(*pts))[:, None]
def part(x, pts, a, t): lay(env(x, [(0, 0)] + pts + [(99, 0)])[int(a * SR):], t)
lay(env(rd(S + 'sig/signature_1.wav'), [(0, 1), (7.0, 1), (9.6, 0), (99, 0)]), 0, -6); lay(env(rd(S + 'sig/gate_bed.wav'), [(0, 1), (6.8, 1), (8.6, 0), (99, 0)]), 0, -2.5)
o = rd(OLD); part(o, [(A[0], 0), (A[0] + 1.6, 1), (A[1] - .06, 1), (A[1] + .5, 0)], A[0], T0)                  # half a second of the old bar rings into the new one
part(o, [(B[0] - .05, 0), (B[0] - .01, 1), (40., 1), (40.25, .8), (41.5, 0)], B[0] - .1, T1 - .1); lay(rd(LAMPS), T2)
print('peak', round(float(np.abs(y).max()), 2), 'length', ALL); y = np.where(np.abs(y) > .8, np.sign(y) * (.8 + .17 * np.tanh((np.abs(y) - .8) / .17)), y); w = out + '.f32'; y.astype(np.float32).tofile(w)
fit = f'scale={W}:{H}:flags=lanczos,setsar=1,fps={F},format=yuv420p,settb=1/{F}'; f = lambda v: int(round(v * F))
cut = lambda i, a, b, n, more='': f'[{i}:v]trim=start_frame={f(a)}:end_frame={f(b)},setpts=PTS-STARTPTS,{fit}{more}[{n}];'
g = (cut(0, 0, T0 + MELT, 'a', ',fade=t=in:st=0:d=0.5') + cut(1, *A, 'b1') + cut(2, *B, 'b2') + '[b1][b2]concat=n=2:v=1:a=0,settb=1/%d,fade=t=out:st=%.3f:d=0.7[b];' % (F, T2 - T0 - .7) + (cut(3, 0, NOTE, 'c') + cut(5, NOTE, 247 / F, 'e') if GOLD else cut(3, 0, NOTE, 'c') + cut(4, 40, 44.4, 'e'))
     + f'[a][b]xfade=transition=fade:duration={MELT}:offset={T0},settb=1/{F}[d];[d][c][e]concat=n=3:v=1:a=0[v]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S + 'openings/6_full.mp4', '-i', OLD, '-i', OLD, '-i', LAMPS, '-i', OLD, '-i', LAMPS, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', w, '-filter_complex', g, '-map', '[v]', '-map', '6:a', '-c:v', 'libx264', '-profile:v', 'high', '-preset', os.environ.get('PRE', 'medium'), '-crf', CRF, '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-g', '48', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-map_metadata', '-1', '-t', f'{ALL:.3f}', out], check=True); os.remove(w)
