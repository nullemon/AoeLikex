"""Joins the eight long shots (rain.cjs with SCENE=quiet_scene.js) and the sound (tools/sound/rain_film.py) into the two rain films of docs/next-work-23-rain.md.

    python3 tools/film/rain_long.py <folder with the shots> <sound.wav> long OUT.mp4 [megabytes=91]      ten minutes, a loop
    python3 tools/film/rain_long.py <folder with the shots> <sound.wav> short OUT.mp4 [megabytes=88]     75 seconds

The loop: a shot begins every 75 seconds and lasts 78, so three seconds of each lie under the next, and the last goes over into the first in the same way. The file begins just after such a dissolve, and its last picture is the one before its first;
the sound is turned by the same 1.5 seconds. The short one takes the thunder at 1:50 and the phrase of the plucked string after it; its shots are taken where it rained as hard as it is heard to rain."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
D, WAV, WHICH, OUT = sys.argv[1:5]; MB = float(sys.argv[5]) if len(sys.argv) > 5 else {'long': 91, 'short': 88}[WHICH]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); SR, FPS = 48000, 30
LONG = ['dusk', 'river', 'spring', 'lane', 'door', 'porch', 'pen', 'late']; TAB = json.load(open(WAV + '.sky.json')); COL = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']
def ff(*a, **k): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True, **k)
def name(width, y, by):
    """The carved letters of the game with a soft shadow; by: the line below them too."""
    im = Image.new('RGBA', (1920, 1080)); T = Image.open(f'{R}/assets/ui/title.png').convert('RGBA'); T = T.crop(T.getbbox()); T = T.resize((width, round(T.height * width / T.width)), Image.LANCZOS); im.alpha_composite(T, ((1920 - width) // 2, y))
    if by: G = Image.open(f'{R}/docs/continue/pictures/gameby.png').convert('RGBA'); G = G.crop(G.getbbox()); w = width // 3; G = G.resize((w, round(G.height * w / G.width)), Image.LANCZOS); im.alpha_composite(G, ((1920 - w) // 2, y + T.height + width // 36))
    a = im.getchannel('A'); q = lambda r, k: np.clip(np.asarray(a.filter(ImageFilter.GaussianBlur(r)), float) / 255 * k, 0, 1); d = 1 - (1 - .55 * q(width / 16, 2.2)) * (1 - .8 * q(3, 1.6)); s = Image.fromarray((np.dstack([np.full_like(d, v / 255) for v in (22, 14, 8)] + [d]) * 255).astype(np.uint8), 'RGBA'); s.alpha_composite(im); p = f'{D}/name_{WHICH}.png'; s.save(p); return p
def sound():
    x = np.frombuffer(ff('-i', WAV, '-f', 'f32le', '-', stdout=subprocess.PIPE).stdout, '<f4').reshape(-1, 2); k = lambda t: int(t * SR)
    if WHICH == 'long': return np.roll(x, -k(1.5), axis=0)
    a, b, c, e, o = 107.4, 145., 152.5, 189.9, 2.; w = np.linspace(0, np.pi / 2, k(o))[:, None]; p, q = x[k(a):k(b + o)].copy(), x[k(c):k(e)].copy(); p[-len(w):] *= np.cos(w); q[:len(w)] *= np.sin(w); y = np.zeros((len(p) + len(q) - len(w), 2), 'f4'); y[:len(p)] += p; y[len(p) - len(w):] += q      # only rain at the join
    n = k(.25); y[:n] *= np.linspace(0, 1, n)[:, None]; n = k(3.2); y[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None]; return y
y = sound(); S = len(y) / SR; y.astype('<f4').tofile(f'{D}/{WHICH}.f32')
if WHICH == 'long': parts, X, png, t0, t1 = [(s, 0., 78.) for s in LONG] + [('dusk', 0., 3.)], 3., name(330, 930, False), .7, 5.
else:
    X = 1.5; n = (S + 5 * X) / 6; rain = np.array(TAB['rain']); heard = lambda t: rain[int(107.4 + t if t < 39 else 113.5 + t)]; parts = []; start = 0.
    for s in ['river', 'spring', 'door', 'porch', 'pen', 'late']:
        base = 75 * LONG.index(s) - 1.5; ok = [u for u in np.arange(0, 78 - n, .5) if not any(base + u - 2.5 < f[0] < base + u + n for f in TAB['flash'])]; u = 107.4 - base if s == 'river' else min(ok, key=lambda u: sum(abs(rain[int(base + u + j) % 600] - heard(min(start + j, S - 1))) for j in range(int(n)))); parts.append((s, float(u), n)); start += n - X
    png, t0, t1 = name(760, 420, True), S - 6., S
print(round(S, 2), 'seconds;', *[f'{s} from {u:.1f}' for s, u, n in parts], flush=True)
net = ';'.join(f'[{k}:v]fps={FPS},setpts=PTS-STARTPTS,settb=1/{FPS},format=yuv420p[v{k}]' for k in range(len(parts))); last, t = 'v0', parts[0][2]
for k in range(1, len(parts)): net += f';[{last}][v{k}]xfade=transition=fade:duration={X}:offset={t - X:.4f}[x{k}]'; last = f'x{k}'; t += parts[k][2] - X
N = len(parts); cut = 3. if WHICH == 'long' else 0.; end = '' if WHICH == 'long' else f',fade=t=in:d=0.6,fade=t=out:st={S - 1.3:.2f}:d=1.3'
net += f";[{last}]trim=start={cut}:duration={S},setpts=PTS-STARTPTS[b];[{N}:v]format=rgba,fade=t=in:st={t0:.2f}:d=1.2:alpha=1" + (f",fade=t=out:st={t1 - 1.3:.2f}:d=1.3:alpha=1" if WHICH == 'long' else '') + f"[w];[b][w]overlay=0:0:format=auto:eof_action=pass:enable='between(t,{t0:.2f},{t1:.2f})'{end},format=yuv420p[o]"
src = [a for s, u, n in parts for a in ('-ss', f'{u:.3f}', '-t', f'{n:.3f}', '-i', f'{D}/{s}.mkv')] + ['-loop', 1, '-framerate', FPS, '-t', f'{t1 + .1:.2f}', '-i', png]; mid = f'{D}/{WHICH}_plain.mkv'
ff(*src, '-filter_complex', net, '-map', '[o]', '-frames:v', round(S * FPS), '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', 10, *COL, mid)
rate = min(9000, int(MB * 8000 / S) - 200); V = ['-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow' if WHICH == 'long' else 'medium', '-tune', 'film', '-b:v', f'{rate}k', '-maxrate', f'{rate * 2}k', '-bufsize', f'{rate * 4}k', '-g', 8 * FPS if WHICH == 'long' else 60, *COL, '-passlogfile', f'{D}/pass_{WHICH}']
ff('-i', mid, '-an', *V, '-pass', 1, '-f', 'null', '-'); ff('-i', mid, '-f', 'f32le', '-ar', SR, '-ac', 2, '-i', f'{D}/{WHICH}.f32', '-map', '0:v', '-map', '1:a', *V, '-pass', 2, '-c:a', 'aac', '-b:a', '192k', '-map_metadata', -1, '-movflags', '+faststart', OUT); print(OUT, '%.1f MB' % (os.path.getsize(OUT) / 1e6), rate, 'kbit')
