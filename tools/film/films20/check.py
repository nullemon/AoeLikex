"""python3 check.py film.mp4 sheet.jpg [step]: what order 20 asks of every film: size, picture, sound, black or frozen stretches, jumps of light between two pictures, and a sheet with a picture every `step` seconds."""
import json, os, re, subprocess, sys, numpy as np
f, to = sys.argv[1:3]; step = float((sys.argv + ['5'])[3]); run = lambda *a: subprocess.run([*map(str, a)], capture_output=True)
for s in json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-of', 'json', f).stdout)['streams']: print({k: s.get(k) for k in ('codec_name', 'width', 'height', 'r_frame_rate', 'pix_fmt', 'sample_rate', 'channels', 'duration', 'nb_frames') if s.get(k)})
print('MB', os.path.getsize(f) / 1e6)
e = run('ffmpeg', '-nostats', '-i', f, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); print(re.sub(r'\s+', ' ', e.rsplit('Summary:', 1)[1]))
v = run('ffmpeg', '-nostats', '-i', f, '-an', '-vf', 'scale=320:180,blackdetect=d=0.05:pix_th=0.06:pic_th=0.98,freezedetect=n=0.0005:d=0.4', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'); print('black/frozen:', re.findall(r'(black_start\S+ \S+|freeze_\w+: \S+)', v.stderr.decode()))
p = np.frombuffer(v.stdout, np.uint8).reshape(-1, 180, 320).astype(np.float32); m = p.mean((1, 2)); d = np.abs(np.diff(p, axis=0)).mean((1, 2)); print('pictures', len(p)); print('hard cuts at s:', [round((i + 1) / 60, 2) for i in np.where(d > 12)[0]])
fl = [round(i / 60, 2) for i in range(2, len(m) - 2) if abs(m[i] - (m[i - 1] + m[i + 1]) / 2) > 3 and abs(m[i - 1] - m[i + 1]) < 1.5]; print('single pictures lighter or darker than both neighbours:', fl)
n = int(len(p) / 60 // step) + 1; run('ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'fps=1/{step},scale=480:-1,tile=5x{-(-n // 5)}', '-frames:v', 1, '-q:v', 3, to)
