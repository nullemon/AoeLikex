"""Joins the eight long shots (rain.cjs with SCENE=quiet_scene.js) and the sound (tools/sound/rain_film.py) into the two rain films of docs/next-work-23-rain.md.

    python3 tools/film/rain_long.py <folder with the shots> <sound.wav> long OUT.mp4 [megabytes=91]      ten minutes, a loop
    python3 tools/film/rain_long.py <folder with the shots> <sound.wav> short OUT.mp4 [megabytes=88]     75 seconds; PLAIN=1 before it: the joined picture of the last run is taken again

The loop: a shot begins every 75 seconds and lasts 78, so three seconds of each lie under the next, and the last goes over into the first in the same way. The file begins CUT seconds into the first shot, where nothing dissolves and the picture stands still, and its last picture is the one before its first;
the sound is turned with it. The short one takes the first minute with its thunder and the flute, then the thunder at 3:34; a third is laid between them. Its shots are taken where it rained as hard as it is heard to rain.
The short one is louder on the whole than the -23 LUFS of the order (three thunders in 75 seconds), for at -23 its rain is nearly silent: the rain is as loud in both films.
Lightning: laid over the finished shots, two soft flickers and an afterglow, never more than three in a second; the thunder follows it."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
D, WAV, WHICH, OUT = sys.argv[1:5]; MB = float(sys.argv[5]) if len(sys.argv) > 5 else {'long': 91, 'short': 88}[WHICH]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); SR, FPS, CUT = 48000, 30, 6.
LONG = ['dusk', 'river', 'spring', 'lane', 'door', 'porch', 'pen', 'late']; TAB = json.load(open(WAV + '.sky.json')); COL = ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']
def ff(*a, **k): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True, **k)
def name(width, y, by):
    """The carved letters of the game with a soft shadow; by: the line below them too."""
    im = Image.new('RGBA', (1920, 1080)); T = Image.open(f'{R}/assets/ui/title.png').convert('RGBA'); T = T.crop(T.getbbox()); T = T.resize((width, round(T.height * width / T.width)), Image.LANCZOS); im.alpha_composite(T, ((1920 - width) // 2, y))
    if by: G = Image.open(f'{R}/docs/continue/pictures/gameby.png').convert('RGBA'); G = G.crop(G.getbbox()); w = width // 3; G = G.resize((w, round(G.height * w / G.width)), Image.LANCZOS); im.alpha_composite(G, ((1920 - w) // 2, y + T.height + width // 36))
    a = im.getchannel('A'); q = lambda r, k: np.clip(np.asarray(a.filter(ImageFilter.GaussianBlur(r)), float) / 255 * k, 0, 1); d = 1 - (1 - .55 * q(width / 16, 2.2)) * (1 - .8 * q(3, 1.6)); s = Image.fromarray((np.dstack([np.full_like(d, v / 255) for v in (22, 14, 8)] + [d]) * 255).astype(np.uint8), 'RGBA'); s.alpha_composite(im); p = f'{D}/name_{WHICH}.png'; s.save(p); return p
def soft(y, l, h): l, h = 10 ** (l / 20), 10 ** (h / 20); return np.where(np.abs(y) > l, np.sign(y) * (l + (h - l) * np.tanh((np.abs(y) - l) / (h - l))), y).astype('f4')      # nothing louder than h
def sound():
    x = np.frombuffer(ff('-i', WAV, '-f', 'f32le', '-', stdout=subprocess.PIPE).stdout, '<f4').reshape(-1, 2); k = lambda t: int(t * SR)
    if WHICH == 'long': return soft(np.roll(x, -k(CUT - 1.5), axis=0), -10, -6)
    a, b, c, e, o = 9., 69., 209., 224., 2.; w = np.linspace(0, np.pi / 2, k(o))[:, None]; p, q = x[k(a):k(b + o)].copy(), x[k(c):k(e)].copy(); p[-len(w):] *= np.cos(w); q[:len(w)] *= np.sin(w); y = np.zeros((len(p) + len(q) - len(w), 2), 'f4'); y[:len(p)] += p; y[len(p) - len(w):] += q      # only rain at the join
    T = np.frombuffer(ff('-ss', 475, '-t', 25, '-i', WAV + '.thunder.wav', '-f', 'f32le', '-', stdout=subprocess.PIPE).stdout, '<f4').reshape(-1, 2); y[k(30):k(30) + len(T)] += T; y = soft(y, -9, -4.5)
    n = k(.25); y[:n] *= np.linspace(0, 1, n)[:, None]; n = k(3.2); y[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None]; return y
y = sound(); S = len(y) / SR; y.astype('<f4').tofile(f'{D}/{WHICH}.f32')
if WHICH == 'long': parts, X, png, t0, t1 = [(s, 0., 78.) for s in LONG] + [('dusk', 0., CUT)], 3., name(330, 930, False), .7, 5.
else:
    X = 1.5; n = (S + 5 * X) / 6; rain = np.array(TAB['rain']); heard = lambda t: rain[int(9 + t if t < 60 else 149 + t)]; parts = []; start = 0.
    for s in ['river', 'spring', 'door', 'porch', 'pen', 'late']:
        base = 75 * LONG.index(s) - 1.5; u = min(np.arange(0, 78 - n, .5), key=lambda u: sum(abs(rain[int(base + u + j) % 600] - heard(min(start + j, S - 1))) for j in range(int(n)))); parts.append((s, float(u), n)); start += n - X
    png, t0, t1 = name(760, 420, True), S - 6., S
print(round(S, 2), 'seconds;', *[f'{s} from {u:.1f}' for s, u, n in parts], flush=True)
net = ';'.join(f'[{k}:v]fps={FPS},setpts=PTS-STARTPTS,settb=1/{FPS},format=yuv420p[v{k}]' for k in range(len(parts))); last, t = 'v0', parts[0][2]
for k in range(1, len(parts)): net += f';[{last}][v{k}]xfade=transition=fade:duration={X}:offset={t - X:.4f}[x{k}]'; last = f'x{k}'; t += parts[k][2] - X
N = len(parts); FL = [((t - CUT + 1.5) % 600, v) for t, v in TAB['flash']] if WHICH == 'long' else [(1.6, .9), (29.6, .9), (63.6, 1.)]
pulse = lambda a, up, down: f'(gte(t,{a:.3f})*min(1,(t-{a:.3f})/{up})*exp(-max(0,t-{a + up:.3f})/{down}))'; F = '+'.join(f'{v:.2f}*between(t,{a:.2f},{a + 4:.2f})*(.55*{pulse(a, .06, .10)}+{pulse(a + .42, .08, .22)}+.35*{pulse(a + 1.0, .25, .6)})' for a, v in FL); G = .75
cut = CUT if WHICH == 'long' else 0.; end = '' if WHICH == 'long' else f',fade=t=in:d=0.6,fade=t=out:st={S - 1.3:.2f}:d=1.3'
net += f";[{last}]trim=start={cut}:duration={S},setpts=PTS-STARTPTS,eq=eval=frame:gamma='1+{G}*({F})':gamma_b='1+.22*({F})':gamma_r='1-.08*({F})':contrast='1+.28*({F})'[b];[{N}:v]format=rgba,fade=t=in:st={t0:.2f}:d=1.2:alpha=1" + (f",fade=t=out:st={t1 - 1.3:.2f}:d=1.3:alpha=1" if WHICH == 'long' else '') + f"[w];[b][w]overlay=0:0:format=auto:eof_action=pass:enable='between(t,{t0:.2f},{t1:.2f})'{end},format=yuv420p[o]"
src = [a for s, u, n in parts for a in ('-ss', f'{u:.3f}', '-t', f'{n:.3f}', '-i', f'{D}/{s}.mkv')] + ['-loop', 1, '-framerate', FPS, '-t', f'{t1 + .1:.2f}', '-i', png]; mid = f'{D}/{WHICH}_plain.mkv'
if not os.environ.get('PLAIN'): ff(*src, '-filter_complex', net, '-map', '[o]', '-frames:v', round(S * FPS), '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', 10, *COL, mid)
# The long one has few bits. A key picture is sharper than the one before it, and one sees that as a pulse: so they stand only where a dissolve ends or lightning strikes, and the ends of the dissolves get more bits, for else their ghosts stay.
ends = [75 * k + 3 - CUT for k in range(1, 9)]; Z = [(e - 3, e + 1.5, 2.5) for e in ends[:-1]] + [(ends[-1] - 3, S - 1 / FPS, 2.5)]      # the last dissolve and all that is left of the first shot: the end must be as clean as the beginning
keys, fine = ([0] + [e - .2 for e in ends] + [a + .5 for a, v in FL if v > .1], ':zones=' + '/'.join(f'{round(a * FPS)},{round(b * FPS)},b={q}' for a, b, q in Z)) if WHICH == 'long' else ([], '')
rate = min(9000, int(MB * 8000 / S) - 200); V = ['-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow' if WHICH == 'long' else 'medium', '-tune', 'film', '-b:v', f'{rate}k', '-maxrate', f'{rate * (8 if fine else 2)}k', '-bufsize', f'{rate * (16 if fine else 4)}k', '-g', 99999 if fine else 8 * FPS, *(['-sc_threshold', 0, '-force_key_frames', ','.join(f'{t:.3f}' for t in sorted(keys))] if fine else []), '-x264-params', 'ipratio=1.05:pbratio=1.05:open-gop=0:rc-lookahead=60' + fine,      # a key picture sharper than its neighbours is a pulse that one sees
      *COL, '-passlogfile', f'{D}/pass_{WHICH}']
ff('-i', mid, '-an', *V, '-pass', 1, '-f', 'null', '-'); ff('-i', mid, '-f', 'f32le', '-ar', SR, '-ac', 2, '-i', f'{D}/{WHICH}.f32', '-map', '0:v', '-map', '1:a', *V, '-pass', 2, '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '192k', '-map_metadata', -1, '-movflags', '+faststart', OUT); print(OUT, '%.1f MB' % (os.path.getsize(OUT) / 1e6), rate, 'kbit')
