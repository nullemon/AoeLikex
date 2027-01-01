"""Joins the shots (out/s01.mp4 ...) with soft dissolves, the name over the last one, and the sound of score.py.
    python3 cut.py out.mp4 [--tall] [--crf 17]"""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); tall = '--tall' in sys.argv; out = [a for a in sys.argv[1:] if a.endswith('.mp4')][0]; crf = sys.argv[sys.argv.index('--crf') + 1] if '--crf' in sys.argv else '17'
C = json.load(open(os.path.join(H, 'cut_tall.json' if tall else 'cut.json'))); X, F = C['cross'], C['fps']; S = os.path.join(H, 'out', 'tall' if tall else ''); snd = os.path.join(H, 'out', 'sound_tall.wav' if tall else 'sound.wav')
no = [n for n, *_ in C['shots'] if not os.path.exists(os.path.join(S, n + '.mp4'))]
if no: sys.exit('missing: ' + ' '.join(no))
cmd = ['python3', os.path.join(H, 'score.py'), snd] + (['--tall'] if tall else []); subprocess.run(cmd, check=True)
W, HH = (1080, 1920) if tall else (1920, 1080); end = sum(d for _, d, *_ in C['shots']) - X * (len(C['shots']) - 1); inp, f = [], []
for k, (n, d, *a) in enumerate(C['shots']): inp += ['-i', os.path.join(S, n + '.mp4')]; a0 = a[0] if a else 0; f.append(f'[{k}:v]trim={a0}:{a0 + d},setpts=PTS-STARTPTS,fps={F},settb=AVTB,format=yuv420p[v{k}]')
t, last = 0, '[v0]'
for k in range(1, len(C['shots'])): t += C['shots'][k - 1][1] - X; f.append(f'{last}[v{k}]xfade=transition=fade:duration={X}:offset={t:.4f}[x{k}]'); last = f'[x{k}]'
n = len(C['shots']); lw = 700 if tall else 640; y = 330 if tall else 120; T = end - 5.0      # the name comes slowly and is whole when the last note falls
f.append(f'[{n}:v]format=rgba,scale={lw}:-1:flags=lanczos,colorchannelmixer=rr=1:gg=.96:bb=.92,split[a][b];[b]gblur=sigma=26,colorchannelmixer=aa=.55[g];[g][a]overlay=format=auto,fade=t=in:st={T:.2f}:d=1.5:alpha=1[l]')
f.append(f'{last}[l]overlay=(W-w)/2:{y}:format=auto,fade=t=in:st=0:d=0.8,fade=t=out:st={end - 1.1:.3f}:d=1.1,format=yuv420p[o]')
subprocess.run(['ffmpeg', '-v', 'error', '-stats', '-y', *inp, '-loop', '1', '-framerate', str(F), '-t', f'{end:.3f}', '-i', os.path.join(H, '..', '..', '..', 'docs/steam/pictures-old/library_logo_1280x608.png'), '-i', snd, '-filter_complex', ';'.join(f), '-map', '[o]', '-map', f'{n + 1}:a', '-t', f'{end:.3f}', '-r', str(F),
    '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', crf, '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
print(out, round(os.path.getsize(out) / 1e6, 1), 'MB', round(end, 2), 's')
