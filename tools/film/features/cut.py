"""The feature film, 76 seconds, 1920x1080, 60 pictures a second, cut to score.py (a beat is 0.5 s = 30 pictures). After tools/film/teaser2/cut.py.
    python3 cut.py [shot ...]   makes the shots that are missing (or those named) into seg/      python3 cut.py join   sound, both films, sheet.jpg, look/cuts.jpg
rec/<part>.mp4 come from record.sh; the title from the intro film (INTRO); the music from score.py. All sounds are laid by hand: the game's own files, and for the doubtful ones the clean new ones in NEW."""
import os, sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = os.path.dirname(os.path.abspath(__file__)); W0 = os.path.dirname(T); AOI = os.environ.get('AOI', '/home/user/AoeLikex'); INTRO = os.environ.get('INTRO', W0 + '/../opening/live-now.mp4'); NEW = os.environ.get('NEW', W0 + '/../steamsound/new')
SEG, REC = W0 + '/seg', W0 + '/rec'; os.makedirs(SEG, exist_ok=True); FPS, W, H, B = 60, 1920, 1080, 30
# name, first beat, kind, source, second (or first picture) in it, grade, words [(text, from, to)] in seconds of the shot
CUT = [
 ('moss',      0, 'rec', 'moss',    .1, 'day',  [('Moss grows with the years', .5, 5.9), ('Rain comes over the town', 7.0, 9.6), ('Lamps are lit, puddles rise', 9.9, 12.3), ('And the earth dries again', 12.7, 14.7)]),
 ('rice',     30, 'rec', 'rice',   .72, 'day',  [('Rice, from sowing to harvest', .3, 4.2)]),
 ('grass',    39, 'rec', 'grass',  .2, 'day',  [('Tall grass bends and lies flat', .3, 3.7)]),
 ('peacock',  47, 'rec', 'peacock', .8, 'shade', [('Peacocks dance under clouds', .2, 2.8)]),
 ('cow',      53, 'rec', 'cow',    .5, 'shade', [('Cows at the water', .15, 1.85)]),
 ('buffalo',  57, 'rec', 'buffalo', .5, 'shade', [('Buffalo in the river', .15, 1.85)]),
 ('rise',     61, 'rec', 'rise',    0, 'day',  [('Built stage by stage', .3, 3.3), ('Nagar Age', 4.1, 5.85), ('Kila Age', 6.1, 7.85), ('Shahi Age', 8.1, 9.7)]),
 ('form',     81, 'rec', 'form',   .3, 'day',  [('A line becomes a ring', .3, 4.2)]),
 ('gate',     90, 'rec', 'gate',   .2, 'war',  [('Elephants break a fort gate', .3, 4.2)]),
 ('porus',    99, 'rec', 'porus',  .2, 'storm', [('King Porus on the field', .3, 3.7)]),
 ('truth1',  107, 'rec', 'truth1',  0, 'plain', []),
 ('truth2',  111, 'rec', 'truth2',  0, 'plain', [('Then the true story is told', .4, 5.1)]),
 ('ruin',    122, 'rec', 'ruin',   .7, 'day',  [('Fire leaves a ruin', .3, 3.3), ('And the house is built again', 5.0, 7.3)]),
 ('maker',   137, 'rec', 'maker',   0, 'plain', [('Build your own maps', .3, 3.7)]),
 ('title',   145, 'film', 0,      960, 'film',  []),
]
END = 152; at = [c[1] * B for c in CUT] + [END * B]
def ff(*a, **k): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True, **k)
X = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
RGB, YUV = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrp', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
# curves, saturation, soft light, edge. Light hands only: the picture of the game stays what it is
LOOK = {
 'day':   ("curves=r='0/0 0.25/0.26 0.5/0.55 1/1':g='0/0 0.25/0.25 0.5/0.53 1/0.99':b='0/0.01 0.25/0.24 0.5/0.49 1/0.95'", 1.08, .10, .30),
 'shade': ("curves=r='0/0 0.25/0.30 0.5/0.60 1/1':g='0/0 0.25/0.30 0.5/0.59 1/1':b='0/0.01 0.25/0.28 0.5/0.55 1/0.97'", 1.08, .10, .30),
 'war':   ("curves=r='0/0 0.25/0.25 0.5/0.56 1/1':g='0/0 0.25/0.24 0.5/0.52 1/0.98':b='0/0.02 0.25/0.23 0.5/0.47 1/0.92'", 1.02, .12, .34),
 'storm': ("curves=r='0/0 0.25/0.31 0.5/0.62 1/1':g='0/0 0.25/0.31 0.5/0.61 1/1':b='0/0.01 0.25/0.31 0.5/0.60 1/0.98'", 1.04, .12, .34),
 'plain': ("null", 1.0, 0, 0)}
def vig(k):
    p = f'{SEG}/vig{int(k * 100)}.png'
    if not os.path.exists(p):
        y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2) * .85); v = 1 - k * np.clip((r - .45) / .95, 0, 1) ** 1.8; v = v + np.random.default_rng(1).uniform(-.5, .5, v.shape) / 255
        Image.fromarray((np.clip(v, 0, 1) * 255).round().astype(np.uint8)).convert('RGB').save(p)
    return p
def word(name, tag, size=88, y=H - 92):  # the game's own title letters, a dark breath behind them
    from fontTools.ttLib import TTFont
    t, p = SEG + '/title.ttf', f'{SEG}/word_{tag}.png'
    if not os.path.exists(t): f = TTFont(AOI + '/assets/fonts/bharat-title.woff2'); f.flavor = None; f.save(t)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); f = ImageFont.truetype(t, size); d.text((W / 2, y), name, font=f, fill=255, anchor='ms'); a = np.asarray(m, float) / 255
    s = np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(26)), float) / 255 * 2.3, 0, 1) * .60; e = np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(4)), float) / 255 * 1.9, 0, 1) * .80; s = 1 - (1 - s) * (1 - e)
    A = a + s * (1 - a); c = np.array([0xff, 0xec, 0xc2]) * (a / np.maximum(A, 1e-4))[..., None] + np.array([16, 9, 5]) * (1 - a / np.maximum(A, 1e-4))[..., None]; Image.fromarray(np.dstack([c, A * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(p); return p
def make(c, n):
    name, _, kind, src, ss, look, words = c; out = f'{SEG}/{name}.mp4'
    if kind == 'film':  # 24 pictures a second, each shown for two of ours
        return ff('-r', 24, '-i', INTRO, '-an', '-vf', f"trim=start_frame={ss}:end_frame={ss + -(-n // 2)},settb=1/{FPS},setpts=N*2,fps={FPS},tpad=stop_mode=clone:stop={n},fade=t=out:st={n / FPS - .5}:d=0.5", '-frames:v', n, *X, out)
    cur, sat, bloom, edge = LOOK[look]; ins = ['-ss', ss, '-i', f'{REC}/{src}.mp4']; k = 1; g = f'[0:v]fps={FPS},tpad=stop_mode=clone:stop=60,{RGB}'
    g += f',{cur},eq=saturation={sat}' if cur != 'null' else ''; g += ',format=gbrp'
    if name == 'moss': g += ',fade=t=in:st=0:d=0.25'
    if bloom: g += f",split[a][b];[b]lutrgb=r='clip((val-150)*1.8,0,255)':g='clip((val-150)*1.8,0,255)':b='clip((val-150)*1.8,0,255)',scale=480:270,gblur=sigma=9,scale={W}:{H}:flags=bicubic,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity={bloom}"
    if edge: ins += ['-loop', 1, '-r', FPS, '-i', vig(edge)]; g += f'[v{k}];[{k}:v]format=gbrp[e];[v{k}][e]blend=all_mode=multiply:shortest=1'; k += 1
    for i, (w, a, b) in enumerate(words):
        y = 1010 if name == 'truth2' else 806 if name == 'maker' else H - 92
        ins += ['-loop', 1, '-r', FPS, '-i', word(w, f'{name}{i}', 72 if name == 'truth2' else 88, y)]; g += f'[v{k}];[{k}:v]format=rgba,fade=t=in:st={a}:d=0.3:alpha=1,fade=t=out:st={b - .25}:d=0.25:alpha=1[w{i}];[v{k}][w{i}]overlay=format=gbrp:shortest=1'; k += 1
    ff(*ins, '-an', '-filter_complex', g + f',{YUV}[o]', '-map', '[o]', '-frames:v', n, *X, out)
def count(p): return int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip() or 0) if os.path.exists(p) else 0
def build(names):
    for c, a, b in zip(CUT, at, at[1:]):
        if names and c[0] not in names: continue
        if not names and count(f'{SEG}/{c[0]}.mp4') == b - a: continue
        if c[2] == 'rec' and not os.path.exists(f'{REC}/{c[3]}.mp4'): print('no recording yet', c[0]); continue
        if names or count(f'{SEG}/{c[0]}.mp4') != b - a: make(c, b - a); print(c[0], b - a, count(f'{SEG}/{c[0]}.mp4'), flush=True)
# ---- sound, 48000 stereo
SR = 48000; db = lambda x: 10 ** (x / 20); DOUBT = {'arrowhit', 'arrowshield', 'arrowground', 'ram', 'gate_open', 'gate_close', 'elephantfall', 'coins', 'market', 'ballearth', 'pick', 'pickiron', 'hoe', 'sheep', 'charge', 'horsefall'}
def load(p, ss=0, t=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), *(['-t', str(t)] if t else []), '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def edge(x, a, b): na, nb = max(1, int(a * SR)), max(1, int(b * SR)); x[:na] *= np.linspace(0, 1, na)[:len(x), None]; x[-nb:] *= np.linspace(1, 0, nb)[-len(x):, None]; return x
USED = {}
def sound(path):
    N = END * SR // 2; mix = np.zeros((N, 2), np.float32); tt = np.arange(N) / SR; S = {c[0]: c[1] / 2 for c in CUT}; rnd = np.random.default_rng(5)
    def lay(x, t, g=0, pan=0): i = int(t * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * db(g) * np.array([1 - max(0, pan), 1 + min(0, pan)], np.float32)
    def file(n):
        k = n.rsplit('_', 1)[0]; p = f'{NEW}/{n}.mp3' if k in DOUBT else f'{AOI}/assets/sound/{n}.mp3'; USED[n] = 'new' if k in DOUBT else 'game'; return p
    def bed(n, t, d, g, fi=.4, fo=.5, ss=0): lay(edge(load(file(n), ss, d), fi, fo), t, g)
    def one(n, t, g, pan=0):
        try: lay(load(file(n)), t, g, pan)
        except subprocess.CalledProcessError: print('left out', n)
    def many(n, t0, t1, step, g, wide=.5, kinds=3):
        t = t0
        while t < t1: one(f'{n}_{1 + rnd.integers(kinds)}', t, g + rnd.uniform(-3, 1), rnd.uniform(-wide, wide)); t += step * rnd.uniform(.7, 1.35)
    m = np.fromfile(W0 + '/score.f32', np.float32).reshape(-1, 2)[:N]
    duck = np.interp(tt, [0, 7, 8, 12.5, 14, 55.2, 55.5, 60.6, 61.2, 99], [0, 0, -3, -3, 0, 0, -6, -6, 0, 0]); mix[:len(m)] += m * db(duck)[:len(m), None].astype(np.float32)
    # moss and rain
    bed('village_1', 0, 7.6, -17, .5, 1.2); one('koel_1', 1.2, -14, .4); one('hen_1', 3.4, -20, -.3); one('koel_2', 4.3, -17, -.4); bed('wind_1', 5.6, 3.4, -15, .8, 1.); one('thunder_2', 6.9, -9)
    bed('rain_drops_1', 7.1, 2.2, -10, .4, .8); bed('rain_patter_1', 7.8, 5.4, -9, .9, 1.1); bed('rain_hush_1', 8.2, 4.9, -14, .9, 1.); one('frog_1', 12.9, -16, .3); one('frog_2', 13.7, -18, -.4); one('bulbul_1', 13.9, -15, .2)
    # rice, grass, animals
    bed('village_2', 15, 4.6, -18, .3, .4); many('hoe', 15.2, 17.2, .42, -13); many('cut', 17.3, 19.3, .36, -15); bed('wind_2', 19.5, 4.1, -13, .2, .4)
    one('horse_snort_1', 20.2, -14, .3); one('elephant_rumble_1', 21.2, -9, -.3); many('stab', 21.0, 23.4, .7, -26); one('elephant_trumpet_2', 22.4, -13, .1)
    one('peacock_1', 23.7, -8, -.2); one('peacock_2', 25.3, -11, .3); one('cow_2', 26.8, -9, -.2); bed('river_2', 26.5, 2., -16, .2, .2); bed('river_1', 28.5, 2.1, -12, .2, .3); one('buffalo_1', 28.8, -9, .2)
    # the hall and the ages
    many('hammer', 30.7, 33.9, .27, -13); many('chop', 30.9, 33.5, .8, -17); one('built_1', 33.95, -9); bed('village_1', 34.2, 6.3, -18, .5, .5, 8)
    for t, k in ((34.5, 2), (36.5, 3), (38.5, 1)): one(f'built_{k}', t, -9)
    # the army, the gate, the king
    bed('charge_1', 40.6, 2., -13, .1, .5); one('horse_neigh_1', 41.2, -13, .4); one('elephant_rumble_2', 42.6, -11, -.3); many('stab', 40.8, 44.4, .3, -27)
    many('ram', 45.5, 48.2, .85, -5, .2); many('tusk', 45.8, 48.2, .8, -9, .2); bed('fire_1', 46.6, 3.0, -15, .5, .4); one('elephant_trumpet_1', 45.9, -9, -.2); one('collapse_1', 48.1, -3); one('elephant_trumpet_3', 48.9, -10, .3)
    bed('rain_patter_1', 49.5, 4., -17, .1, .2, 9); many('sword', 49.6, 53.3, .28, -14); many('spear', 49.6, 53.3, .3, -14); many('shield', 49.7, 53.2, .45, -13); one('elephant_trumpet_2', 50.3, -8, -.2); one('horse_neigh_2', 51.6, -14, .5)
    # the page: the narrator of the game, two whole sentences, at the time at which they write themselves
    A = AOI + '/assets/'; s = json.load(open(A + 'story/voice/hydaspes_truth.json')); a = VOICE[0]; x = load(A + 'voice/stories/hydaspes_truth.mp3', max(0, a - .03), VOICE[1] - a + .1); lay(edge(x, .02, .06), S['truth2'] + .13, 4.5)
    # fire, ruin, a new house
    bed('fire_1', 61.0, 2.3, -8, .1, .5); bed('fire_2', 61.1, 2.0, -10, .3, .4); one('creak_1', 61.6, -12); one('collapse_2', 62.7, -3); bed('wind_1', 63.2, 3., -15, .6, .8, 6); one('crow_1', 64.9, -15, .4); one('koel_1', 65.3, -15, -.3)
    many('hammer', 65.95, 67.9, .25, -12); one('built_2', 67.98, -8)
    for t in (68.75, 70.0, 70.9, 71.7, 71.9, 72.1, 72.3): one('click_1', t, -12)
    bed('river_1', 68.8, 1.5, -18, .3, .6, 4); one('cow_1', 72.35, -15, .1)
    k = int(.7 * SR); mix[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; mix.astype(np.float32).tofile(path); json.dump(USED, open(W0 + '/sounds-used.json', 'w'), indent=0)
VOICE = (10.45, 15.92)
def join(only=None):
    raw, lst = W0 + '/sound.f32', W0 + '/cut.txt'; sound(raw); open(lst, 'w').write(''.join(f"file '{SEG}/{c[0]}.mp4'\n" for c in CUT)); s = ['-f', 'concat', '-safe', 0, '-i', lst]; a = ['-f', 'f32le', '-ar', SR, '-ac', 2, '-i', raw]
    lim = 'aresample=192000,alimiter=limit=0.80:attack=3:release=80:level=false,aresample=48000'; g = 0
    for _ in range(3): g += -16 - float(subprocess.run(['ffmpeg', '-nostats', *map(str, a), '-af', f'volume={g:.2f}dB,{lim},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split('LUFS')[0])
    print('gain', round(g, 2)); au = ['-af', f'volume={g:.2f}dB,{lim}']
    for out, rate, size, kb, ab, lev in ((W0 + '/feature-film.mp4', FPS, None, 6900, '192k', '4.2'), (W0 + '/feature-film-small.mp4', 30, '1280:720', 1850, '128k', '3.1')):
        if only and only not in out: continue
        vf = ['-vf', f'fps={rate},scale={size}:flags=lanczos'] if size else []; v = ['-c:v', 'libx264', '-profile:v', 'high', '-level', lev, '-preset', 'medium', '-b:v', f'{kb}k', '-maxrate', f'{int(kb * 1.8)}k', '-bufsize', f'{kb * 2}k', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', rate * 2, '-passlogfile', W0 + '/pass']
        ff(*s, '-an', *vf, *v, '-pass', 1, '-t', END / 2, '-f', 'null', '-'); ff(*s, *a, *au, *vf, *v, '-pass', 2, '-c:a', 'aac', '-b:a', ab, '-t', END / 2, '-movflags', '+faststart', out); print(out, os.path.getsize(out), flush=True)
def sheet(src=None):
    lab = ImageFont.load_default(17); out = src or W0 + '/feature-film.mp4'
    def tile(sel, words, cols, w, to):
        h = w * 9 // 16; o = sorted(set(sel)); d = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-vf', 'select=' + "'" + '+'.join(f'eq(n,{m})' for m in o) + "'" + f',scale={w}:{h}:flags=lanczos', '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        f = np.frombuffer(d, np.uint8).reshape(-1, h, w, 3); s = Image.new('RGB', (cols * (w + 8) + 8, -(-len(f) // cols) * (h + 32) + 8), (24, 20, 18)); q = ImageDraw.Draw(s)
        for i, p in enumerate(f): x, y = 8 + i % cols * (w + 8), 8 + i // cols * (h + 32); s.paste(Image.fromarray(p), (x, y)); q.text((x + 2, y + h + 4), words[i], font=lab, fill=(235, 220, 190))
        s.save(to, quality=88)
    P = [(c[0], a, b, c[6]) for c, a, b in zip(CUT, at, at[1:])]; sel, lb = [], []
    for n, a, b, w in P:  # one picture for each line of words, and the end of shots that change
        t = [int(a + (q[1] + (q[2] - q[1]) * .75) * FPS) for q in w] or [(a + b) // 2]
        if n in ('ruin',): t.insert(1, int(a + 4.2 * FPS))
        if n == 'rice': t.insert(0, a + 90)
        if n == 'moss': t.insert(0, a + 25)
        for q in sorted(t): sel.append(q); lb.append(f'{n}  {q / FPS:.1f} s')
    tile(sel, lb, 5, 512, W0 + '/sheet.jpg')
    p = [(n, a, b) for n, a, b, _ in P]; tile(sum(([b - 1, b] for _, _, b in p[:-1]), []), sum(([f'{n} ends {b / FPS:.2f}', f'{m[0]} begins'] for (n, _, b), m in zip(p, p[1:])), []), 6, 420, W0 + '/look/cuts.jpg')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['join']: join(); sheet()
    elif a == ['small']: join('-small')
    elif a == ['sheet']: sheet()
    elif a == ['sound']: sound(W0 + '/sound.f32')
    else: build(a)
