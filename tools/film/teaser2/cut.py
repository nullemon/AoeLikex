"""The second teaser, 70.5 seconds, 1920x1080, 60 pictures a second, cut to score.py (a beat is 0.5 s = 30 pictures).
    python3 cut.py [shot ...]     makes the shots that are missing (or those named) into seg/, then sound, join, small copy and sheet:   python3 cut.py join   (only the small copy again: small)
rec/<part>.mp4 and .f32 come from record.sh (the game itself, home.js); the intro film from INTRO; the drawings from inkshot.py; the music from score.py."""
import os, sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = os.path.dirname(os.path.abspath(__file__)); W0 = os.path.dirname(T); AOI = os.environ.get('AOI', W0 + '/../next76'); INTRO = os.environ.get('INTRO', W0 + '/../opening/live-now.mp4')
SEG, REC = W0 + '/seg', W0 + '/rec'; os.makedirs(SEG, exist_ok=True); FPS, W, H, B = 60, 1920, 1080, 30
# name, first beat, kind, source, second (or first picture) in it, grade, more
CUT = [
 ('river',      0, 'film', 0,      0, 'film',  {}),
 ('dawn',       8, 'rec', 'dawn',  0, 'dawn',  dict(mist=1)),
 ('ages',      14, 'rec', 'ages',  0, 'morning', dict(words=[('Gram Age', .5, 2.8), ('Nagar Age', 3.1, 4.8), ('Kila Age', 5.1, 6.8), ('Shahi Age', 7.1, 9.6)])),
 ('market',    34, 'rec', 'market', 0, 'day',  {}),
 ('fields',    38, 'rec', 'fields', 0, 'day',  {}),
 ('tusker',    42, 'film', 0,    292, 'film',  {}),
 ('city',      46, 'rec', 'city',  0, 'gold',  {}),
 ('beacon',    52, 'rec', 'beacon', 0, 'dusk', {}),
 ('host',      56, 'rec', 'host',  0, 'grey',  {}),
 ('ranks',     64, 'rec', 'ranks', 0, 'grey',  {}),
 ('riders',    66, 'film', 0,    682, 'film',  {}),
 ('form',      70, 'rec', 'form',  0, 'plain', {}),
 ('stand',     74, 'rec', 'stand', 0, 'grey',  {}),
 ('charge',    78, 'rec', 'charge', 0, 'war',  {}),
 ('horse',     82, 'rec', 'horse', 0, 'war',   {}),
 ('clash',     84, 'rec', 'clash', 0, 'war',   {}),
 ('tusks',     86, 'rec', 'tusks', 0, 'war',   {}),
 ('siege',     88, 'rec', 'siege', 0, 'war',   {}),
 ('gate',      94, 'film', 0,    434, 'film',  {}),
 ('night',     98, 'rec', 'night', 0, 'night', dict(rain=1)),
 ('nightnear',106, 'rec', 'nightnear', 0, 'night', dict(rain=1)),
 ('prithviraj',110, 'ink', 'tarain_story_2', 0, 'paper', dict(name='Prithviraj Chauhan', draw=.36, k0=.8)),
 ('pratap',   113, 'ink', 'dewair_story_1', 0, 'paper', dict(name='Maharana Pratap', draw=.36, k0=.8)),
 ('shivaji',  116, 'ink', 'shivaji_nr15_story_1', 0, 'paper', dict(name='Chhatrapati Shivaji Maharaj', draw=.36, k0=.8)),
 ('durgavati',119, 'ink', 'narrai_story_2', 0, 'paper', dict(name='Rani Durgavati', draw=1.6, k0=.35)),
 ('title',    132, 'film', 0,    960, 'film',  dict(fadeout=.6)),
]
END = 141; at = [c[1] * B for c in CUT] + [END * B]
def ff(*a, **k): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True, **k)
X = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
RGB, YUV = 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gbrp', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
# curves, colour balance (shadows, middle, lights), saturation, bloom, edge
LOOK = {
 'dawn':    ("curves=r='0/0.03 0.5/0.56 1/1':g='0/0.02 0.5/0.49 1/0.95':b='0/0.05 0.5/0.42 1/0.80'", 1.02, .30, .55),
 'morning': ("curves=r='0/0 0.25/0.235 0.5/0.52 1/1':g='0/0 0.25/0.23 0.5/0.505 1/0.985':b='0/0.01 0.25/0.23 0.5/0.47 1/0.94'", 1.08, .16, .42),
 'day':     ("curves=r='0/0 0.25/0.235 0.5/0.525 1/1':g='0/0 0.25/0.23 0.5/0.505 1/0.985':b='0/0.01 0.25/0.23 0.5/0.465 1/0.93'", 1.08, .16, .42),
 'gold':    ("curves=r='0/0 0.25/0.25 0.5/0.57 1/1':g='0/0 0.25/0.215 0.5/0.49 1/0.95':b='0/0.03 0.25/0.21 0.5/0.40 1/0.80'", 1.06, .24, .55),
 'dusk':    ("curves=r='0/0 0.25/0.19 0.5/0.45 1/1':g='0/0 0.25/0.18 0.5/0.405 1/0.90':b='0/0.05 0.25/0.21 0.5/0.38 1/0.82'", 1.0, .26, .70),
 'grey':    ("curves=r='0/0 0.25/0.22 0.5/0.53 1/1':g='0/0 0.25/0.23 0.5/0.52 1/0.98':b='0/0.03 0.25/0.24 0.5/0.48 1/0.95'", .90, .16, .46),
 'war':     ("curves=r='0/0 0.25/0.235 0.5/0.55 1/1':g='0/0 0.25/0.225 0.5/0.515 1/0.98':b='0/0.03 0.25/0.23 0.5/0.47 1/0.92'", .98, .20, .44),
 'night':   ("curves=r='0/0 0.12/0.10 0.3/0.32 0.6/0.68 1/0.98':g='0/0 0.12/0.11 0.3/0.335 0.6/0.71 1/0.97':b='0/0.01 0.12/0.14 0.3/0.39 0.6/0.74 1/0.96'", .84, .15, .50),
 'plain':   ("null", 1.0, 0, 0)}
def vig(k):  # a light falling off towards the corners, once made, multiplied in
    p = f'{SEG}/vig{int(k * 100)}.png'
    if not os.path.exists(p):
        y, x = np.mgrid[0:H, 0:W]; r = np.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2) * .85); v = 1 - k * np.clip((r - .45) / .95, 0, 1) ** 1.8; v = v + np.random.default_rng(1).uniform(-.5, .5, v.shape) / 255
        Image.fromarray((np.clip(v, 0, 1) * 255).round().astype(np.uint8)).convert('RGB').save(p)
    return p
def noise(w, h, cells, seed):  # soft clouds that meet at the left and right edge
    r = np.random.default_rng(seed); out = np.zeros((h, w))
    for k, a in ((1, 1.), (2, .5), (4, .26), (8, .13)):
        cx, cy = cells * k, max(2, int(cells * k * h / w * 2.2)); g = r.uniform(0, 1, (cy, cx)); g = np.concatenate([g, g[:, :3]], 1)
        im = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((int(w * (cx + 3) / cx), h), Image.BICUBIC), float)[:, int(w * 1.5 / cx):][:, :w] / 255; out += a * im
    return (out - out.min()) / (out.max() - out.min())
def mist():
    p = SEG + '/mist.png'
    if not os.path.exists(p):
        a = np.clip(noise(3840, H, 5, 3) * 1.7 - .55, 0, 1); y = np.linspace(0, 1, H)[:, None]; a = a * (.34 + .66 * np.exp(-((y - .72) / .30) ** 2)) * 200
        Image.fromarray(np.dstack([np.full_like(a, 255), np.full_like(a, 232), np.full_like(a, 200), a]).astype(np.uint8), 'RGBA').save(p)
    return p
def rainpic(n, count, length, width, light, seed):  # streaks on a sheet that joins itself at the top and bottom
    p = f'{SEG}/rain{n}.png'
    if not os.path.exists(p):
        r = np.random.default_rng(seed); s = Image.new('L', (W, H * 3), 0); d = ImageDraw.Draw(s)
        for _ in range(count):
            x, y, l = r.uniform(-60, W + 60), r.uniform(0, H), length * r.uniform(.6, 1.3); c = int(light * r.uniform(.35, 1))
            for o in (0, H, 2 * H): d.line((x, y + o, x - l * .16, y + o + l), fill=c, width=width)
        s.crop((0, H, W, 2 * H)).filter(ImageFilter.GaussianBlur(.7 if n == 1 else 1.3)).convert('RGB').save(p + '.t.png'); a = Image.open(p + '.t.png'); q = Image.new('RGB', (W, H * 2)); q.paste(a, (0, 0)); q.paste(a, (0, H)); q.save(p); os.remove(p + '.t.png')
    return p
def word(name, i):
    from fontTools.ttLib import TTFont
    t, p = SEG + '/title.ttf', f'{SEG}/word{i}.png'
    if not os.path.exists(t): f = TTFont(AOI + '/assets/fonts/bharat-title.woff2'); f.flavor = None; f.save(t)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((104, H - 104), name, font=ImageFont.truetype(t, 92), fill=255, anchor='ls'); a = np.asarray(m, float) / 255; s = np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(16)), float) / 255 * 2.0, 0, 1) * .62
    A = a + s * (1 - a); c = np.array([0xff, 0xe6, 0xb0]) * (a / np.maximum(A, 1e-4))[..., None] + np.array([16, 8, 4]) * (1 - a / np.maximum(A, 1e-4))[..., None]; Image.fromarray(np.dstack([c, A * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(p); return p
def make(c, n):
    name, _, kind, src, ss, look, o = c; out = f'{SEG}/{name}.mp4'
    if kind == 'film':  # 24 pictures a second, each shown for two of ours: even, a quarter faster
        vf = f'trim=start_frame={ss}:end_frame={ss + -(-n // 2)},settb=1/{FPS},setpts=N*2,fps={FPS},tpad=stop_mode=clone:stop={n}' + (f",fade=t=out:st={n / FPS - o['fadeout']}:d={o['fadeout']}" if 'fadeout' in o else '')
        return ff('-r', 24, '-i', INTRO, '-an', '-vf', vf, '-frames:v', n, *X, out)
    if kind == 'ink':
        subprocess.run([sys.executable, T + '/inkshot.py', SEG, name, src, str(n), str(o['draw']), str(o['k0']), o['name']], check=True); os.replace(f'{SEG}/{name}.raw.mp4', out); return
    cur, sat, bloom, edge = LOOK[look]; ins = ['-ss', ss, '-i', f'{REC}/{src}.mp4']; k = 1
    g = f'[0:v]fps={FPS},tpad=stop_mode=clone:stop=6,{RGB}'
    if o.get('rain'):  # the game's own rain, and a little more of it nearer to the eye
        for i, (cnt, l, w, li, v) in enumerate(((520, 46, 1, 120, 3180), (130, 120, 2, 95, 5040)), 1):
            ins += ['-loop', 1, '-r', FPS, '-i', rainpic(i, cnt, l, w, li, i)]; g += f"[v{k}];[{k}:v]crop={W}:{H}:0:'{H}-mod(t*{v}\\,{H})',format=gbrp[r{k}];[v{k}][r{k}]blend=all_mode=screen:all_opacity=.42:shortest=1"; k += 1
    g += f',{cur},eq=saturation={sat}' if cur != 'null' else ''; g += ',format=gbrp'
    if o.get('mist'): ins += ['-loop', 1, '-r', FPS, '-i', mist()]; g += f"[v{k}];[{k}:v]format=gbrap[m];[v{k}][m]overlay=x='-900+t*34':y=0:format=gbrp:shortest=1"; k += 1
    if bloom: g += f",split[a][b];[b]lutrgb=r='clip((val-118)*1.75,0,255)':g='clip((val-118)*1.75,0,255)':b='clip((val-118)*1.75,0,255)',scale=480:270,gblur=sigma=9,scale={W}:{H}:flags=bicubic,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity={bloom}"
    if edge: ins += ['-loop', 1, '-r', FPS, '-i', vig(edge)]; g += f'[v{k}];[{k}:v]format=gbrp[e];[v{k}][e]blend=all_mode=multiply:shortest=1'; k += 1
    for i, (w, a, b) in enumerate(o.get('words', [])): ins += ['-loop', 1, '-r', FPS, '-i', word(w, i)]; g += f'[v{k}];[{k}:v]format=rgba,fade=t=in:st={a}:d=0.3:alpha=1,fade=t=out:st={b - .25}:d=0.25:alpha=1[w{i}];[v{k}][w{i}]overlay=format=gbrp:shortest=1'; k += 1
    ff(*ins, '-an', '-filter_complex', g + f',{YUV}[o]', '-map', '[o]', '-frames:v', n, *X, out)
def count(p): return int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip() or 0) if os.path.exists(p) else 0
def build(names):
    for c, a, b in zip(CUT, at, at[1:]):
        if names and c[0] not in names: continue
        if c[2] == 'rec' and not os.path.exists(f'{REC}/{c[3]}.mp4'): print('no recording yet', c[0]); continue
        if names or count(f'{SEG}/{c[0]}.mp4') != b - a: make(c, b - a); print(c[0], b - a, count(f'{SEG}/{c[0]}.mp4'), flush=True)
# ---- sound, 48000 stereo
SR = 48000; db = lambda x: 10 ** (x / 20)
def load(p, ss=0, t=None, raw=False): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *(['-f', 'f32le', '-ar', '44100', '-ac', '2'] if raw else []), '-ss', str(ss), *(['-t', str(t)] if t else []), '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def edge(x, a=.03, b=.05): na, nb = int(a * SR), int(b * SR); x[:na] *= np.linspace(0, 1, na)[:, None]; x[-nb:] *= np.linspace(1, 0, nb)[:, None]; return x
PLAY = dict(dawn=-12, ages=-10, market=-9, fields=-10, city=-12, beacon=-7, host=-9, ranks=-11, form=-12, stand=-12, charge=-8, horse=-7, clash=-6, tusks=-6, siege=-7, night=-8, nightnear=-7)
def sound(path):
    N = END * SR // 2; mix = np.zeros((N, 2), np.float32); tt = np.arange(N) / SR; A = AOI + '/assets/'
    def lay(x, t, g=0): i = int(t * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * db(g)
    m = np.fromfile(W0 + '/score.f32', np.float32).reshape(-1, 2)[:N]; duck = np.interp(tt, [0, 28.3, 28.6, 32.4, 32.9, 99], [0, 0, -5, -5, 0, 0]); lay(m * db(duck)[:, None].astype(np.float32), 0, 0)
    def say(story, k, t, g, more=0.):  # one whole sentence
        s = json.load(open(A + f'story/voice/{story}.json')); e = (s['s'] + [s['d']])[k + 1]; x = load(A + f'voice/stories/{story}.mp3', max(0, s['s'][k] - .04), e - s['s'][k] - .04 + more); lay(edge(x, .02, .06), t, g)
    say('pavankhind_story', 7, 28.4, 3.5); say('pavankhind_story', 8, 37.25, 4.5); say('narrai_story', 4, 60.0, 4.5)
    snd = lambda f, a, d, t, g, fi=.4, fo=.5: lay(edge(load(A + f'sound/{f}.mp3', a, d), fi, fo), t, g)
    snd('river_1', 0, 7.2, 0, -10, .8, 1.); snd('village_1', 0, 5, 4, -14, .6, 1.); snd('market_1', 0, 3, 16.8, -14); snd('alarm_1', 0, 4, 26., 1, .005, .4); snd('wind_1', 0, 12, 27.6, -13, .8, .4); snd('wind_2', 0, 2.1, 36.95, -6, .1, .05)
    snd('horse_neigh_1', 0, 2, 33.1, -13, .01); snd('charge_1', 0, 3, 38.9, -7, .01); snd('elephant_trumpet_2', 0, 2.5, 42.9, -9, .01)
    snd('rain_hush_1', 0, 8.1, 47., -14, .05, .1); snd('thunder_near_1', 0, 5, 48.1, -7, .02, 1.); snd('thunder_2', 0, 4, 50.6, -9, .02, 1.)
    for (c, a, b) in zip(CUT, at, at[1:]):
        p = f'{REC}/{c[3]}.f32'
        if c[2] == 'rec' and os.path.exists(p): x = load(p, c[4], (b - a) / FPS, True); (len(x) > SR // 5) and lay(edge(x), a / FPS, PLAY[c[0]])
    i0, i1, i2 = int(65.2 * SR), int(65.6 * SR), int(66 * SR); mix[i0:i1] *= np.linspace(1, 0, i1 - i0)[:, None]; mix[i1:i2 - 40] = 0  # nothing at all before the title
    k = int(.8 * SR); mix[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None]; mix.astype(np.float32).tofile(path)
def join(only=None):
    raw, lst = W0 + '/sound.f32', W0 + '/cut.txt'; sound(raw); open(lst, 'w').write(''.join(f"file '{SEG}/{c[0]}.mp4'\n" for c in CUT)); s = ['-f', 'concat', '-safe', 0, '-i', lst]; a = ['-f', 'f32le', '-ar', SR, '-ac', 2, '-i', raw]
    lim = 'alimiter=limit=0.80:attack=3:release=80:level=false'; g = 0
    for _ in range(3): g += -16 - float(subprocess.run(['ffmpeg', '-nostats', *map(str, a), '-af', f'volume={g:.2f}dB,{lim},ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.rsplit('I:', 1)[1].split('LUFS')[0])
    print('gain', round(g, 2)); au = ['-af', f'volume={g:.2f}dB,{lim}']
    for out, rate, size, kb, ab, pre, lev in ((W0 + '/teaser2.mp4', FPS, None, 6300, '192k', 'medium', '4.2'), (W0 + '/teaser2-small.mp4', 30, '1280:720', 1950, '128k', 'medium', '3.1')):
        if only and only not in out: continue
        vf = ['-vf', f'fps={rate},scale={size}:flags=lanczos'] if size else []; v = ['-c:v', 'libx264', '-profile:v', 'high', '-level', lev, '-preset', pre, '-b:v', f'{kb}k', '-maxrate', f'{int(kb * 1.8)}k', '-bufsize', f'{kb * 2}k', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', rate * 2, '-passlogfile', W0 + '/pass']
        ff(*s, '-an', *vf, *v, '-pass', 1, '-t', END / 2, '-f', 'null', '-'); ff(*s, *a, *au, *vf, *v, '-pass', 2, '-c:a', 'aac', '-b:a', ab, '-t', END / 2, '-movflags', '+faststart', out); print(out, os.path.getsize(out), flush=True)
def sheet(src=None):
    lab = ImageFont.load_default(17); out = src or W0 + '/teaser2.mp4'
    def tile(sel, words, cols, w, to):
        h = w * 9 // 16; d = subprocess.run(['ffmpeg', '-v', 'error', '-i', out, '-vf', 'select=' + "'" + '+'.join(f'eq(n,{m})' for m in sel) + "'" + f',scale={w}:{h}:flags=lanczos', '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        f = np.frombuffer(d, np.uint8).reshape(-1, h, w, 3); s = Image.new('RGB', (cols * (w + 8) + 8, -(-len(f) // cols) * (h + 32) + 8), (24, 20, 18)); q = ImageDraw.Draw(s)
        for i, p in enumerate(f): x, y = 8 + i % cols * (w + 8), 8 + i // cols * (h + 32); s.paste(Image.fromarray(p), (x, y)); q.text((x + 2, y + h + 4), words[i], font=lab, fill=(235, 220, 190))
        s.save(to, quality=88)
    p = [(c[0], a, b) for c, a, b in zip(CUT, at, at[1:])]
    tile([(a * 2 + b * 3) // 5 for _, a, b in p], [f'{n}  {a / FPS:.1f} - {b / FPS:.1f} s' for n, a, b in p], 5, 512, W0 + '/sheet.jpg')
    tile(sum(([b - 1, b] for _, _, b in p[:-1]), []), sum(([f'{n} ends {b / FPS:.2f}', f'{m[0]} begins'] for (n, _, b), m in zip(p, p[1:])), []), 6, 420, W0 + '/look/cuts.jpg')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['join']: join(); sheet()
    elif a == ['small']: join('-small'); sheet()
    elif a == ['sheet']: sheet()
    elif a == ['sound']: sound(W0 + '/sound.f32')
    else: build(a)
