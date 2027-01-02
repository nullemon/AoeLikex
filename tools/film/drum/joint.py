"""join the film: clean scene pieces and the drawn transitions (trans.py), then the sound. from the top folder: python tools/film/drum/joint.py out.mp4 sound.m4a [preset crf]"""
import subprocess, sys
sys.argv, A = ['x', 'none'], sys.argv
from trans import SRC, TR
tr = sorted(((a, b, n) for n, (f, a, b, s) in TR.items())); own = 'DCENSAWGUVRLFQT'
cut = dict(D=0, C=262, E=442, N=522, S=646, A=742, W=838, G=886, U=958, V=1054, R=1126, L=1170, F=1294, Q=1330, T=1366); END = 1534
segs = []; t = 0
while t < END:
    x = next((q for q in tr if q[0] == t), None)
    if x: segs.append((f'docs/trailers/drum/kit/between/{x[2]}.mp4', 0, x[1] - x[0], '')); t = x[1]; continue
    n = max((c, k) for k, c in cut.items() if c <= t)[1]; e = min([q[0] for q in tr if q[0] > t] + [c for c in cut.values() if c > t] + [END]); f, s, c, at, fl = SRC[n]
    segs.append((f, s + t - at, e - t, fl)); t = e
i = []; fc = ''
for k, (f, a, n, fl) in enumerate(segs): i += ['-i', f]; fc += f'[{k}:v]trim=start_frame={a}:end_frame={a + n},setpts=PTS-STARTPTS,{fl}fps=24,format=yuv420p,settb=1/24,setsar=1[v{k}];'; print(f, a, n)
fc += ''.join(f'[v{k}]' for k in range(len(segs))) + f'concat=n={len(segs)}:v=1[v]'
C = '-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -pix_fmt yuv420p'.split()
subprocess.run(['ffmpeg', '-v', 'error', '-y', *i, '-i', A[2], '-filter_complex', fc, '-map', '[v]', '-map', f'{len(segs)}:a', '-c:v', 'libx264', '-preset', A[3] if len(A) > 3 else 'veryfast', '-crf', A[4] if len(A) > 4 else '18', *C, '-c:a', 'copy', '-movflags', '+faststart', A[1]], check=True)
