# Puts "A Game by Kang Way" under the title at the end of the opening film. Everything before the last key picture and the whole sound are copied as they are; only the last seconds are written anew.
# python3 line.py <assets/film> <gameby.png of tools/blender/letters.py> <out folder> [<night of lamps with the name>]
import subprocess as sp, sys, json, numpy as np
from PIL import Image, ImageFilter
SRC, PNG, OUT = sys.argv[1:4]; END, FROM = (sys.argv + [''])[4], 690; SWAP = 844  # END: the night of lamps with another name in the sky (tools/film/openings/signature_sky.py); its first picture is picture 690 of the film; from picture 844 on, just before the name, it takes over
IN, FULL, FPS, N = 36.35, 36.9, 24, 937
run = lambda *a: sp.run([str(x) for x in a], check=True, capture_output=True).stdout
g = Image.open(PNG).convert('RGBA'); g = g.crop(g.getbbox())
def keys(f): return [float(l.split(',')[0]) for l in run('ffprobe', '-v', 'error', '-select_streams', 'v', '-skip_frame', 'nokey', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', f).decode().split()]
def strip(H, first, light):  # the line on clear ground, one picture for every frame of the tail
    k = H / 1080; w = round(400 * k); h = round(g.height * 400 / g.width * k); W, hh = w + round(40 * k), h + round(40 * k); W += W % 2; hh += hh % 2; t = g.resize((w, h), Image.LANCZOS); o = ((W - w) // 2, (hh - h) // 2)
    sh = Image.new('L', (W, hh)); sh.paste(t.getchannel('A'), (o[0] + round(2 * k), o[1] + round(3 * k))); sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(4 * k))).astype(float) / 255 * .85
    p = Image.new('RGBA', (W, hh)); p.paste(t, o); p = np.asarray(p).astype(float); a = p[..., 3] / 255; A = a + sh * (1 - a); rgb = p[..., :3] * (a / np.maximum(A, 1e-6))[..., None]; out = []
    for i in range(first, N):
        s = np.clip((i / FPS - IN) / (FULL - IN), 0, 1); s = s * s * (3 - 2 * s); out.append(np.dstack([rgb * light[i], A * 255 * s]).clip(0, 255).round().astype('uint8').tobytes())
    y = round(247 * k) - o[1]; return W, hh, ((H * 16 // 9) - W) // 2 // 2 * 2, y // 2 * 2, b''.join(out)
f0 = f'{SRC}/intro.mp4'; raw = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', f0, '-vf', 'scale=96:54,format=gray', '-f', 'rawvideo', '-'), 'uint8').reshape(-1, 54, 96).astype(float).mean((1, 2)); assert len(raw) == N, len(raw)
base = raw[N - 40:N - 24].mean(); low = 0.; light = np.ones(N); light[N - 24:] = np.clip((raw[N - 24:] - low) / (base - low), 0, 1); light = np.minimum.accumulate(light); light[N - 2:] = 0; print('light at the end', light[-20:].round(2))
COL = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
X = ['-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-pix_fmt', 'yuv420p']
for f, H, enc in (('intro.mp4', 1080, X), ('intro_small.mp4', 720, X), ('intro.webm', 1080, ['-c:v', 'libvpx-vp9', '-crf', '27' if END else '24', '-b:v', '0', '-row-mt', '1', '-cpu-used', '2', '-pix_fmt', 'yuv420p'])):
    src, ext = f'{SRC}/{f}', f.split('.')[1]; cut = [k for k in keys(src) if k <= (35.2 if END else IN)][-1]; first = round(cut * FPS); W, h, x, y, pic = strip(H, first, light); open('l.raw', 'wb').write(pic); opt = []
    if ext == 'mp4':
        import re; m = re.search(rb'options: ([^\x00\x80]+)', open(src, 'rb').read()); o = dict(q.split('=') for q in m.group(1).decode('latin1').split() if '=' in q)
        lev = json.loads(run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=level', '-of', 'json', src))['streams'][0]['level']; opt = ['-level', f'{lev / 10:.1f}', '-refs', o['ref'], '-bf', o['bframes'], '-g', o['keyint'], '-crf', '19' if END else '17']
    run('ffmpeg', '-v', 'error', '-y', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{h}', '-r', FPS, '-i', 'l.raw', *(['-i', END] if END else []), '-filter_complex', (f'[0:v]trim=start_frame={first}:end_frame={max(first, SWAP)},setpts=N/{FPS}/TB,settb=1/{FPS}[p];[2:v]trim=start_frame={max(first, SWAP) - FROM},scale=-2:{H}:flags=lanczos,format=yuv420p,setpts=N/{FPS}/TB,settb=1/{FPS}[q];[p][q]concat=n=2:v=1:a=0,setpts=N/{FPS}/TB[v];' if END else f'[0:v]trim=start_frame={first},setpts=N/{FPS}/TB[v];') + f'[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p[l];[v][l]overlay={x}:{y}:format=yuv420[o]', '-map', '[o]', '-an', *enc, *opt, '-r', FPS, '-frames:v', N - first, *COL, f'tail.{ext}')
    run('ffmpeg', '-v', 'error', '-y', '-i', src, '-map', '0:v', '-c', 'copy', '-frames:v', first, f'head.{ext}'); open('c.txt', 'w').write(f"file 'head.{ext}'\nfile 'tail.{ext}'\n")
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', 'c.txt', '-i', src, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-map_metadata', '-1', *(['-movflags', '+faststart'] if ext == 'mp4' else []), f'{OUT}/{f}'); print(f, 'cut at', cut, first)
