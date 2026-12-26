"""The teaser film, 46.5 seconds, 1920x1080 at 60 pictures a second, cut to the bars of assets/music/banners.mp3 (a bar is 1.92 s).

    python3 tools/film/teaser.py <work folder> [out.mp4] [rough]     (tools/film/teaser.sh records the play first)

Everything shown is the game's own: its intro film (picture only), its ink drawings on the paper of its story page, drawn stroke by stroke as
the story page draws them, play recorded from the real page by teaser_rec.cjs (in <work>/rec), the story voice (two whole sentences of
haldighati_story, cut at the sentence times), the conch alarm unchanged, and one piece of music. The words are set in the game's own
letters (assets/fonts/bharat-title.woff2, drawn by tools/blender/glyphs_title.py). Every shot is made once into <work>/seg/<name>.mp4 and
kept; delete one to make it again. 'rough' uses the older films in <work>/old where a recording is missing.
"""
import sys, os, subprocess, json, numpy as np
from PIL import Image, ImageFont, ImageDraw, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); ROOT = os.environ.get('AOI_ROOT', ROOT)
WORK = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else WORK + '/teaser.mp4'; ROUGH = 'rough' in sys.argv[3:]
LAP = os.environ.get('LAP', WORK + '/lap'); SEG, REC, OLD = WORK + '/seg', WORK + '/rec', WORK + '/old'; os.makedirs(SEG, exist_ok=True)
FPS, W, H, BAR, K = 60, 1920, 1080, 1.92, 1.2
INTRO = os.environ.get('INTRO', ROOT + '/assets/film/intro.mp4'); STORY = ROOT + '/assets/story/'
fr = lambda s: int(round(s * FPS))

# ---- the cut: (name, start in bars, kind, ...)
CUT = [
 ('river',    0,    'film', 0, 144, {}),     # no fade: the first picture is what a phone or a chat shows of the film; pictures of the intro film, each shown for two of ours: see film()
 ('village',  2.5,  'film', 144, 87, {}),
 ('ink1',     4,    'ink', 'haldighati_story_1', dict(name='Maharana Pratap', side=1, draw=1.5)),
 ('ink2',     6.5,  'ink', 'haldighati_story_4', dict(draw=1.0, k0=0.3)),
 # play: 'rec' = recorded here, 'lap' = filmed on the owner's laptop (<work>/lap/t); clip, second in it; snd = whose recorded sound lies under a clip that has none
 ('age1',     8,    'lap', '1_ages_b', 0.50, dict(word='Gram Age', snd='ages', at=0.0)), ('age2', 8.5, 'lap', '1_ages_b', 1.50, dict(word='Nagar Age', snd='ages', at=0.96)),
 ('age3',     9,    'lap', '1_ages_b', 3.00, dict(word='Kila Age', snd='ages', at=1.92)), ('age4', 9.5, 'lap', '1_ages_b', 4.50, dict(word='Shahi Age', snd='ages', at=2.88)),
 ('march',    10,   'rec', 'march', 0, {}),
 ('lines',    12,   'rec', 'lines', 0, {}),
 ('battle',   13,   'lap', '4_battle_b', 1.30, dict(snd='clashs')),
 ('clashn',   14,   'rec', 'clashn', 0, {}),
 ('elephants',15,   'lap', '5_elephants_b2', 1.30, dict(snd='tuskers')),
 ('fire',     16,   'lap', '6_siege_a3', 1.50, dict(snd='fire')),
 ('rain',     17.5, 'lap', '7_rain_a2', 1.00, dict(snd='rain')),
 ('leg1',     19,   'ink', 'kalinga_story_1',     dict(name='Samrat Ashoka', draw=0.36, k0=0.8, under=1)),
 ('leg2',     19.75,'ink', 'narrai_story_1',      dict(name='Rani Durgavati', draw=0.36, k0=0.8, under=1)),
 ('leg3',     20.5, 'ink', 'shivaji_nr18_story_1', dict(name='Chhatrapati Shivaji Maharaj', draw=0.36, k0=0.8, under=1)),
 ('leg4',     21.25,'ink', 'diwani_truth_2',      dict(name='Emperor Krishnadevaraya', draw=0.36, k0=0.8, under=1)),
 ('title',    22,   'film', 960, 120, dict(fadeout=0.6)),
]
END = 46.5
# stand-ins for the rough cut: recording -> (older film in <work>/old, second)
STAND = {'ages': ('battle_new2.mp4', 0.5), 'march': ('solid-after.mp4', 10.0), 'lines': ('orders.mp4', 12.0), 'clashn': ('battle_new2.mp4', 11.0), 'clashs': ('battle_new2.mp4', 13.0),
         'tuskers': ('battle_new2.mp4', 24.5), 'fire': ('battle_new2.mp4', 17.0), 'rain': ('battle_new2.mp4', 29.0)}
times = [fr(c[1] * BAR) for c in CUT] + [fr(END)]

def ff(*a, **k): return subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True, **k)
def enc(path):  # the pictures of one shot go in as raw RGB
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8',
                             '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', path], stdin=subprocess.PIPE)

def clip(path, src, ss, n, fadein=0, fadeout=0, word=None):
    vf = f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},tpad=stop_mode=clone:stop=2'   # a recording may be one picture short of the bar: then its last one stands
    if fadein: vf += f',fade=t=in:st=0:d={fadein}'
    if fadeout: vf += f',fade=t=out:st={n / FPS - fadeout}:d={fadeout}'
    if word:  # a name in the game's own letters over the open land at the top left, with a soft shade under it
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((70, 78), word, font=font(104), fill=255); a = np.asarray(m, np.float32) / 255; q = np.asarray(m.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255; s = np.clip(q * 1.7, 0, 1) * 0.8
        A = a + s * (1 - a); c = np.array([0xff, 0xdc, 0x8c], np.float32) * (a / np.maximum(A, 1e-4))[..., None] + np.array([20, 8, 4], np.float32) * (1 - a / np.maximum(A, 1e-4))[..., None]
        Image.fromarray(np.dstack([c, A * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(path + '.png')
        ff('-ss', ss, '-i', src, '-i', path + '.png', '-an', '-filter_complex', f'[0:v]{vf},format=gbrp[v];[v][1:v]overlay=format=gbrp,format=yuv420p', '-frames:v', n, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', path); os.remove(path + '.png'); return
    ff('-ss', ss, '-i', src, '-an', '-vf', vf, '-frames:v', n, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', path)

def film(path, first, count, n, fadein=0, fadeout=0):
    """The intro film has 24 pictures a second, which do not go evenly into 60 (2, 3, 2, 3: a small limp in every slow glide). Here each of its pictures is shown for
    exactly two of ours, so it runs a quarter faster and quite evenly, and no picture is mixed from two. The last one stands if the shot is longer."""
    vf = f'trim=start_frame={first}:end_frame={first + count},settb=1/{FPS},setpts=N*2,fps={FPS},tpad=stop_mode=clone:stop={n},scale={W}:{H}:flags=lanczos'
    if fadein: vf += f',fade=t=in:st=0:d={fadein}'
    if fadeout: vf += f',fade=t=out:st={n / FPS - fadeout}:d={fadeout}'
    ff('-r', 24, '-i', INTRO, '-an', '-vf', vf, '-frames:v', n, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', path)

_font = {}
def font(size):
    t = WORK + '/bharat-title.ttf'
    if not os.path.exists(t):
        from fontTools.ttLib import TTFont
        f = TTFont(ROOT + '/assets/fonts/bharat-title.woff2'); f.flavor = None; f.save(t)
    if size not in _font: _font[size] = ImageFont.truetype(t, size)
    return _font[size]
_paper = []
def paper():  # the sheet of the story page, without the table round it
    if not _paper:
        a = json.load(open(STORY + 'page.json'))['free']; p = Image.open(STORY + 'page.webp').convert('RGB'); pw, ph = p.size
        x0, x1 = a[0] * pw + 30, a[2] * pw - 30; h = (x1 - x0) * 9 / 16; y0 = (a[1] + a[3]) / 2 * ph - h / 2
        _paper.append(np.asarray(p.resize((int(W * K), int(H * K)), Image.BICUBIC, box=(x0, y0, x1, y0 + h)), np.float32) / 255)
    return _paper[0]

def ink(path, pic, n, name=None, side=0, draw=1.0, under=0, k0=0):
    """A drawing on the paper: it draws itself in the order of its strokes (as js/story.js does), the sheet comes a little nearer all the time."""
    cw, ch = int(W * K), int(H * K); P = paper(); im = Image.open(STORY + pic + '.webp').convert('RGB'); od = Image.open(STORY + pic + '_o.webp').convert('L')
    dh = int(ch * (0.80 if under else 0.86 if name else 0.93)); dw = int(dh * im.width / im.height); x = (cw - dw) // 2 if not (name and not under) else int(cw * 0.06); y = int(ch * (0.035 if under else 0.07))
    if under:  # the drawn part itself, not its picture with the empty margins, fills the sheet above the name
        ys, xs = np.where(np.asarray(im).min(2) < 150); q = lambda v, a: float(np.percentile(v, a)); xa, xb, ya, yb = q(xs, .3), q(xs, 99.7), q(ys, .3), q(ys, 99.7)
        sc = min(ch * 0.775 / (yb - ya), cw * 0.8 / (xb - xa)); dw, dh = int(im.width * sc), int(im.height * sc); x, y = int(cw / 2 - (xa + xb) / 2 * sc), int(ch * 0.845 - yb * sc)
        t = max(0, -y); b = max(0, y + dh - ch); im = im.crop((0, round(t / sc), im.width, round((dh - b) / sc))); o = od.width / (dw / sc); od = od.crop((0, round(t / sc * o), od.width, round((dh - b) / sc * o))); dh -= t + b; y = max(0, y)
    I = np.asarray(im.resize((dw, dh), Image.LANCZOS), np.float32) / 255; O = np.asarray(od.resize((dw, dh), Image.BILINEAR), np.float32) / 255
    words = np.zeros((ch, cw), np.float32)
    if name:
        size = int((62 if under else 92) * K); f = font(size); lines = [name] if under else name.split(' '); m = Image.new('L', (cw, ch), 0); d = ImageDraw.Draw(m)
        if under: d.text((cw / 2, ch * 0.905), name, font=f, fill=255, anchor='mm')
        else:
            cx = (x + dw + cw) / 2 - cw * 0.01
            for i, l in enumerate(lines): d.text((cx, ch * 0.5 + (i - (len(lines) - 1) / 2) * size * 1.25), l, font=f, fill=255, anchor='mm')
        words = np.asarray(m, np.float32) / 255
    col = np.array([0x6d, 0x24, 0x10], np.float32) / 255; e = enc(path); sm = lambda q: q * q * (3 - 2 * q)
    t1 = (-1, -0.5) if under else (0.5, 1.1); full = None  # when the words come
    for i in range(n):
        t = i / FPS
        if full is None:
            k = k0 + t / draw * (1.12 - k0); a = sm(np.clip((k - O) / 0.12, 0, 1))[..., None]; c = P.copy(); c[y:y + dh, x:x + dw] *= 1 - a * (1 - I)
            if name: wa = (words * sm(min(1, max(0, (t - t1[0]) / (t1[1] - t1[0])))))[..., None]; c = c * (1 - wa) + col * wa
            c = Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8))
            if t > draw + 0.05 and t > t1[1]: full = c  # all is drawn: the sheet only comes nearer from here on
        else: c = full
        z = 1 + (0.035 if under else 0.045) * (i / max(1, n - 1)); s = K / z; ox, oy = (cw - W * s) / 2, (ch - H * s) / 2  # nearer by 4 hundredths, evenly, as the story page does
        out = c.transform((W, H), Image.AFFINE, (s, 0, ox, 0, s, oy), Image.BICUBIC)
        e.stdin.write(out.tobytes())
    e.stdin.close(); assert e.wait() == 0

def build():
    for (c, a, b) in zip(CUT, times, times[1:]):
        name, _, kind = c[:3]; n = b - a; path = f'{SEG}/{name}.mp4'
        if os.path.exists(path) and int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip() or 0) == n: continue
        print('shot', name, n, flush=True)
        if kind == 'film': film(path, c[3], c[4], n, **c[5])
        elif kind == 'lap': clip(path, f'{LAP}/{c[3]}.mp4', c[4], n, word=c[5].get('word'))
        elif kind == 'ink': ink(path, c[3], n, **c[4])
        else:
            src = f'{REC}/{c[3]}.mp4'
            if os.path.exists(src): clip(path, src, c[4], n)
            elif ROUGH: s = STAND[c[3]]; clip(path, f'{OLD}/{s[0]}', s[1] + c[4], n)
            else: sys.exit('no recording ' + src)

# ---- sound, 48000 stereo
SR = 48000
def load(path, ss=0, t=None):
    a = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def db(x): return 10 ** (x / 20)
def edge(x, a=0.01, b=0.01):
    na, nb = int(a * SR), int(b * SR); x[:na] *= np.linspace(0, 1, na)[:, None]; x[-nb:] *= np.linspace(1, 0, nb)[:, None]; return x
def sound(path):
    N = int(END * SR); mix = np.zeros((N, 2), np.float32); tt = np.arange(N) / SR
    def lay(x, at, gain=0): i = int(at * SR); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * db(gain)
    # the music: the first ten bars, then straight on to the last statement of the tune (bar 26 of the piece answers bar 10) and its own close
    m = load(ROOT + '/assets/music/banners.mp3'); J, B = 10 * BAR, 26 * BAR; x = int(0.03 * SR); a = m[:int(J * SR) + x].copy(); b = m[int(B * SR):].copy()
    a[-x:] *= np.cos(np.linspace(0, np.pi / 2, x))[:, None]; b[:x] *= np.sin(np.linspace(0, np.pi / 2, x))[:, None]
    mus = np.zeros((N + SR * 60, 2), np.float32); mus[:len(a)] += a; mus[int(J * SR):int(J * SR) + len(b)] += b; mus = mus[:N]
    # it steps back under the voice and under the conch: [second, dB]
    V1, V2, CO = 4 * BAR + 0.25, 6.5 * BAR + 0.15, 8.35 * BAR
    env = np.interp(tt, [0, V1 - 0.5, V1, V2 + 2.75, V2 + 3.3, CO - 0.2, CO + 0.2, CO + 2.6, J, END - 0.5, END], [0, 0, -9, -9, -3, -3, -10, -10, 0, 0, -60]); lay(mus * db(env)[:, None], 0, -1.5)
    s = json.load(open(STORY + 'voice/haldighati_story.json'))['s'] + [None]; v = ROOT + '/assets/voice/stories/haldighati_story.mp3'
    lay(edge(load(v, s[0], s[1] - s[0] - 0.05)), V1, 1.5); lay(edge(load(v, s[7] - 0.03, 2.75)), V2, 1.5)
    lay(load(ROOT + '/assets/sound/alarm_1.mp3'), CO, 4)   # the conch, as it is
    lay(edge(load(ROOT + '/assets/sound/river_1.mp3', 0, 2.5 * BAR), 1.0, 0.6), 0, -16); lay(edge(load(ROOT + '/assets/sound/village_1.mp3', 0, 1.5 * BAR), 0.3, 0.3), 2.5 * BAR, -16)
    # the sound of the play itself, low under the music: <work>/rec/<name>.f32 (44100 stereo, written by teaser_rec.cjs)
    for (c, a, b) in zip(CUT, times, times[1:]):
        if c[2] not in ('rec', 'lap'): continue
        o = c[5]; p = f"{REC}/{o.get('snd', c[3])}.f32"; at = o.get('at', 0) if 'snd' in o else c[4]; d = (b - a) / FPS
        if os.path.exists(p): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', '44100', '-ac', '2', '-ss', str(at), '-t', str(d), '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
        else: continue
        if len(x) > SR // 5: lay(edge(x, 0.04, 0.04), a / FPS, PLAY.get(c[0], -11))
    peak = np.abs(mix).max(); print('peak', round(float(peak), 3))
    mix = np.tanh(mix * 1.0) if peak > 0.98 else mix
    mix.astype(np.float32).tofile(path)
PLAY = {'age1': -13, 'age2': -13, 'age3': -13, 'age4': -13}

def join():
    lst = WORK + '/cut.txt'; open(lst, 'w').write(''.join(f"file '{SEG}/{c[0]}.mp4'\n" for c in CUT)); raw = WORK + '/sound.f32'; sound(raw)
    # as loud as films on the net are (about -15 LUFS) by one even step for the whole film, so that the quiet opening stays quiet; only single peaks are held back
    m = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    loud = float(m.rsplit('I:', 1)[1].split('LUFS')[0]); print('loudness of the mix', loud)
    # two passes, so that the rate goes where the grass moves; about 56 MB. The small copy (720p, 30 pictures) is made from the shots too, not from the finished film
    src = ['-f', 'concat', '-safe', '0', '-i', lst]; snd = ['-f', 'f32le', '-ar', SR, '-ac', 2, '-i', raw]; lev = ['-af', f'volume={-15.5 - loud:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false']
    def film2(out, size, rate, vb, ab, preset, level):
        vf = ['-vf', f'fps={rate},scale={size}:flags=lanczos'] if rate != FPS else []; log = WORK + '/pass'
        v = ['-c:v', 'libx264', '-profile:v', 'high', '-level', level, '-preset', preset, '-threads', os.environ.get('THREADS', '0'), '-b:v', f'{vb}k', '-maxrate', f'{vb * 1.6:.0f}k', '-bufsize', f'{vb * 2}k', '-pix_fmt', 'yuv420p',
             '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', rate * 2, '-passlogfile', log]
        ff(*src, '-an', *vf, *v, '-pass', 1, '-t', END, '-f', 'null', '-')
        ff(*src, *snd, *lev, *vf, *v, '-pass', 2, '-c:a', 'aac', '-b:a', ab, '-t', END, '-movflags', '+faststart', out); print(out, os.path.getsize(out), flush=True)
    film2(OUT, '1920:1080', FPS, 9500, '192k', 'medium', '4.2')
    if os.environ.get('SMALL'): film2(os.environ['SMALL'], '1280:720', 30, 2500, '128k', 'slow', '3.1')

def sheet(path):  # one picture of the middle of every shot with its name and its time in the film, and the pictures on both sides of every cut
    lab = ImageFont.load_default(18)
    def tile(sel, words, cols, w, out):
        h = w * 9 // 16; d = subprocess.run(['ffmpeg', '-v', 'error', '-i', OUT, '-vf', 'select=' + "'" + '+'.join(f'eq(n,{m})' for m in sel) + "'" + f',scale={w}:{h}:flags=lanczos', '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        a = np.frombuffer(d, np.uint8).reshape(-1, h, w, 3); assert len(a) == len(sel); s = Image.new('RGB', (cols * (w + 8) + 8, -(-len(a) // cols) * (h + 36) + 8), (24, 20, 18)); q = ImageDraw.Draw(s)
        for i, f in enumerate(a): X, Y = 8 + i % cols * (w + 8), 8 + i // cols * (h + 36); s.paste(Image.fromarray(f), (X, Y)); q.text((X + 2, Y + h + 4), words[i], font=lab, fill=(235, 220, 190))
        s.save(out)
    p = [(c[0], a, b) for c, a, b in zip(CUT, times, times[1:])]
    tile([(a + b) // 2 for _, a, b in p], [f'{n}   {a / FPS:.2f} - {b / FPS:.2f} s' for n, a, b in p], 4, 640, path)
    tile(sum(([b - 1, b] for _, _, b in p[:-1]), []), sum(([f'{n} ends {b / FPS:.2f}', f'{m[0]} begins'] for (n, _, b), m in zip(p, p[1:])), []), 6, 480, path.replace('.png', '-cuts.png'))

if __name__ == '__main__':
    build(); join()
    if os.environ.get('SHEET'): sheet(os.environ['SHEET'])
