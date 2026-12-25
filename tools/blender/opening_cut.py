"""Puts pictures, music and sounds of the opening film together. The music leads; the sounds come from what moves in the picture.

    python3 tools/blender/opening_cut.py <out> river|village|gate|fort|palace|horses|elephant|flag|title <film.mp4>        one shot; <out> is the folder of opening_film.py
    python3 tools/blender/opening_cut.py <out>[,<out2>...] horses,elephant,flag,title <film.mp4>        several, one after the other, hard cuts on the beat
        SOUNDS=<folder with *_1.mp3>  CRF=16  FROM=0 TO=71  START=<picture of the start screen: the title fades softly into it and its music begins>

At 120 beats a minute one stride of the elephant (four footfalls) lasts one bar of the music, 2.0 s.
"""
import sys, os, subprocess, math
import numpy as np
if __name__ == '__main__' and len(sys.argv) < 4: sys.exit(__doc__)
SR, FPS = 44100, 24
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SOUNDS = os.environ.get('SOUNDS', os.path.join(ROOT, 'assets', 'sound'))
MUSIC = os.path.join(ROOT, 'assets', 'music', 'intro.mp3')
AT = {'river': 0.0, 'village': 6.0, 'gate': 10.0, 'fort': 16.0, 'palace': 22.0, 'horses': 28.0, 'elephant': 32.0, 'flag': 36.0, 'title': 40.0}; LONG = {'river': 144, 'village': 96, 'gate': 144, 'fort': 144, 'palace': 144, 'horses': 96, 'elephant': 96, 'flag': 96, 'title': 120}              # where in the piece each shot begins


def read(f, a=0., n=None):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), *(['-t', str(n)] if n else []), '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); return x.reshape(-1, 2).copy()
def db(x): return 10 ** (x / 20)
def level(x, to): r = math.sqrt(float((x ** 2).mean()) + 1e-12); return x * db(to) / r
def band(x, lo, hi):
    f = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR)[:, None] if x.ndim > 1 else np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f * (1 / (1 + (lo / np.maximum(q, 1e-3)) ** 4)) * (1 / (1 + (q / hi) ** 4)), len(x), axis=0)
def add(mix, x, t, pan=0.):
    i = int(t * SR); a = max(-i, 0); x = x[a:]; i = max(i, 0); n = min(len(x), len(mix) - i)
    if n > 0: mix[i:i + n] += (x[:n] if x.ndim > 1 else x[:n, None]) * [min(1, 1 - pan), min(1, 1 + pan)]


def step(g, big=1.):
    """A heavy, soft foot on dry earth: a low push, then grit."""
    t = np.arange(int(.55 * SR)) / SR; f = 46 + 26 * np.exp(-t * 30); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 13) * np.minimum(t / .012, 1); n = g.normal(size=len(t)); return big * (.80 * x + .55 * band(n, 90, 420) * np.exp(-t * 20) + .16 * band(g.normal(size=len(t)) * (g.rand(len(t)) > .90), 900, 5200) * np.exp(-t * 11) * np.minimum(t / .03, 1))


def flaps(rec, seed=1):
    """The sound of cloth: air is torn where the loose end turns fast; loudness follows its change of speed."""
    P = np.array(rec, float); n = len(P); far = np.arange(P.shape[1]) >= P.shape[1] * .55; V = np.diff(P[:, far], axis=0) * FPS; A = np.diff(V, axis=0) * FPS; a = np.sort(np.linalg.norm(A, axis=2), 1)[:, -int(far.sum() * .06):].mean(1); a = np.r_[a[0], a, a[-1]]; a = a / np.percentile(a, 92); v = np.r_[np.linalg.norm(V, axis=2).mean(1), 0]; v[-1] = v[-2]; v = v / v.max(); t = np.arange(int(n / FPS * SR)) / SR; g = np.random.RandomState(seed); env = np.interp(t, np.arange(n) / FPS, np.clip(a, 0, 1.5) ** 2.2); soft = np.interp(t, np.arange(n) / FPS, v)
    x = band(g.normal(size=len(t)), 160, 1300) * (.25 * soft + env) + .5 * band(g.normal(size=len(t)), 1200, 5000) * env ** 1.6
    for k in range(1, n - 1):      # a crack where the change is sharpest
        if a[k] > .95 and a[k] >= a[k - 1] and a[k] > a[k + 1]: q = np.arange(int(.09 * SR)) / SR; i = int(k / FPS * SR); c = band(g.normal(size=len(q)), 260, 3000) * np.exp(-q * 55) * 3.2 * min(a[k], 1.6); m = min(len(c), len(x) - i); x[i:i + m] += c[:m]
    return x


def hoof(g, big=1.):
    """A hoof on dry ground: a short hard knock, a hollow push, a little gravel."""
    t = np.arange(int(.22 * SR)) / SR; f = g.uniform(78, 96) + 60 * np.exp(-t * 60); n = g.normal(size=len(t)); return big * (.75 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 34) + .55 * band(n, 280, 1500) * np.exp(-t * 60) + .12 * band(g.normal(size=len(t)), 1800, 6500) * np.exp(-t * 24)) * np.minimum(t / .003, 1)


def stone_hoof(g):
    """An iron shoe on wet paving: a bright short clack, a little body, a splash."""
    t = np.arange(int(.20 * SR)) / SR; f = g.uniform(620, 840); n = g.normal(size=len(t)); return (.50 * np.sin(2 * np.pi * f * t) * np.exp(-t * 95) + .26 * np.sin(2 * np.pi * f * 2.37 * t) * np.exp(-t * 140) + .8 * band(n, 700, 3800) * np.exp(-t * 120) + .30 * np.sin(2 * np.pi * 130 * t) * np.exp(-t * 45) + .16 * band(g.normal(size=len(t)), 2500, 8000) * np.exp(-t * 26) * np.minimum(t / .02, 1)) * np.minimum(t / .0015, 1)


def bell(g, f, long=1.2, clap=.3):
    """A cast bell on a neck: the tones of a small cup, not quite in tune, and the knock of the clapper."""
    t = np.arange(int(long * 1.6 * SR)) / SR; x = sum(a * np.sin(2 * np.pi * f * m * t + g.uniform(0, 6)) * np.exp(-t * q / long) for m, a, q in ((1, 1., 3.5), (1.006, .6, 3.8), (2.41, .55, 6.), (3.90, .28, 9.), (5.3, .14, 14.))); return (x + clap * band(g.normal(size=len(t)), 900, 5000) * np.exp(-t * 160)) * np.minimum(t / .0015, 1)


def effects(what, dur, t0, ref):
    """What is heard of one shot, without the music: every sound belongs to something seen."""
    s = np.zeros((int(dur * SR), 2)); g = np.random.RandomState(3); snd = lambda n: read(os.path.join(SOUNDS, n)); at = lambda x, t, pan=0.: add(s, x, t - t0, pan)
    try: wd = snd('wind_1.mp3')
    except subprocess.CalledProcessError: wd = band(g.normal(size=(len(s) + SR, 2)), 100, 700)
    add(s, level(np.tile(wd, (int(dur * SR / len(wd)) + 2, 1)), ref - (17 if what != 'title' else 27)), 0)
    if what == 'elephant':
        for k in range(int((dur + t0) / .5) + 1): at(level(step(g, g.uniform(.85, 1.1)), ref - (7 if k % 2 else 9)), k * .5 + .01, .25 * (-1) ** (k // 2))
        for t in np.arange(.2, dur + t0, 1.0): c = band(snd('creak_1.mp3'), 200, 2500)[:int(.7 * SR)]; at(level(c * np.hanning(len(c))[:, None], ref - 19), t, .15)
        at(level(snd('elephant_rumble_1.mp3'), ref - 10), 1.1, .2)
    if what == 'fort':
        from opening_fort import RIDERS, STRIKE; import opening_horse as HO
        game = lambda n: read(os.path.join(ROOT, 'assets', 'sound', n)); L = int((dur + 1) * SR)
        for n, q in (('rain_hush_1.mp3', 10), ('rain_patter_1.mp3', 14), ('rain_drops_1.mp3', 18), ('fire_1.mp3', 21)): x = game(n)[int(.4 * SR):]; at(level(np.tile(x, (L // len(x) + 1, 1))[:L], ref - q), t0)
        for i, (sd, x, y, t1, _) in enumerate(RIDERS):
            h = np.random.RandomState(900 + sd); T = .52 * (1 + .022 * ((i * 5) % 4)); gt = HO.Canter(T, 5.95 * T, -t1, x, y, h.choice(['L', 'R']), seed=sd)
            for leg, u in gt.land.items():
                for m in range(-1, int((dur + t0) / T) + 3): c = gt.t0 + (m + u) * T; far = max(1., math.hypot(x + gt.v * c, y + 1.5) / 4); at(level(stone_hoof(g), ref - 14 - 17 * math.log10(far) + g.uniform(-2, 2)), c, float(np.clip(y / 8, -.4, .4)))
        at(level(game('thunder_near_1.mp3'), ref - 4), STRIKE + .04, .1)
    if what in ('palace', 'river', 'village', 'gate'):
        game = lambda n: read(os.path.join(ROOT, 'assets', 'sound', n)); L = int((dur + 1) * SR); long = lambda x: np.tile(x, (L // len(x) + 1, 1))[:L]
    if what == 'palace':      # many thin jets falling back into the basin; parakeets when they cross; cloth close to the ear at first
        w = band(g.normal(size=(L, 2)), 900, 5200) * (1 + .25 * band(g.normal(size=(L, 1)), .1, 6)); at(level(w, ref - 23), t0); at(level(long(band(game('river_1.mp3'), 250, 4500)), ref - 14), t0)
        for k in range(int((dur + t0) * 26)): n = np.arange(int(.05 * SR)) / SR; f = g.uniform(700, 2100); at(level(np.sin(2 * np.pi * (f + 2600 * n) * n) * np.exp(-n * 90), ref - 25 + g.uniform(-5, 4)), g.uniform(0, dur + t0), g.uniform(-.5, .5))
        for n, q, pan in (('parakeet_1.mp3', 1.2, .5), ('parakeet_2.mp3', 2.5, .1), ('parakeet_1.mp3', 3.7, -.4)): at(level(game(n), ref - 15), q, pan)
        n = np.arange(int(2.6 * SR)) / SR; at(level(band(g.normal(size=len(n)), 140, 1500) * (.4 + .6 * np.sin(2 * np.pi * .8 * n) ** 2) * np.clip(1 - n / 2.6, 0, 1), ref - 17), 0., -.2)
    if what == 'river':      # water along the planks, the pole, single drops, then the heron's wings
        from opening_river import LIFT, Ferry; at(level(long(band(game('river_1.mp3'), 120, 2600)), ref - 9), t0); T = Ferry.T
        for m in range(-1, int((dur + t0) / T) + 2):
            a = (m - .72) * T; n = np.arange(int(.5 * SR)) / SR; splash = band(g.normal(size=len(n)), 300, 2600) * np.exp(-n * 11) * np.minimum(n / .02, 1); at(level(splash, ref - 9), a, .1); at(level(splash[::-1] * .7, ref - 12), a + .56 * T - .25, 0.)
            c = band(snd('creak_2.mp3'), 180, 1800)[:int(.9 * SR)]; at(level(c * np.hanning(len(c))[:, None], ref - 17), a + .30 * T, .1)
            for q in range(9): n = np.arange(int(.07 * SR)) / SR; f = g.uniform(600, 1500); at(level(np.sin(2 * np.pi * (f + 3000 * n) * n) * np.exp(-n * 70), ref - 17 + g.uniform(-5, 2)), a + (.60 + .32 * g.rand()) * T, g.uniform(-.2, .3))
        for m in range(9): n = np.arange(int(.20 * SR)) / SR; at(level(band(g.normal(size=len(n)), 90, 900) * np.sin(np.pi * n / .20) ** 2, ref - 10 - 1.6 * m), LIFT - .02 + m / 2.25, float(np.clip(-.5 + .1 * m, -.5, .3)))
    if what == 'village':      # doves and hens close by, a cock far off, the cooking fire, the bullock's bell swinging with its shoulders
        w = band(g.normal(size=(L, 2)), 700, 4800) * (1 + .5 * band(g.normal(size=(L, 1)), .15, 1.5)); at(level(w, ref - 27), t0); at(level(long(game('fire_1.mp3')[int(.4 * SR):]), ref - 22), t0, -.3)
        for n, q, l, pan in (('cock_1.mp3', .25, 15, .5), ('dove_1.mp3', 1.0, 15, -.4), ('hen_1.mp3', .7, 19, -.35), ('hen_1.mp3', 1.9, 17, -.2), ('dove_2.mp3', 2.8, 16, .4), ('hen_1.mp3', 3.3, 20, .3)): at(level(game(n), ref - l), q, pan)
        for k in range(int((dur + t0) / .75) + 1): at(level(bell(g, 880 * g.uniform(.995, 1.005), .7), ref - (17 if k % 2 else 20)), k * .75 + .2 + g.uniform(-.03, .03), .15)
    if what == 'gate':      # an empty square; the elephant's bell from inside the passage; the foot that comes down in the light on the drum at 12.0
        w = band(g.normal(size=(L, 2)), 160, 900) * (1 + .4 * band(g.normal(size=(L, 1)), .1, 1.2)); at(level(w, ref - 27), t0)      # nobody is there any more: warm air in the passage
        for k in range(int((dur + t0) / .5) + 1): u = k * .5; near = float(np.interp(u, [0, 2., 5.], [-10, -1, -2])); at(level(step(g, g.uniform(.9, 1.1)), ref - (5 if u == 2. else 8 if k % 2 else 10) + near), u + .005, .1)
        for k in range(int(dur + t0) + 1): near = float(np.interp(k, [0, 2., 5.], [-8, -1, -2])); at(level(bell(g, 392., 1.6, .2), ref - 14 + near), k + .27, -.1); at(level(bell(g, 370., 1.4, .2), ref - 18 + near), k + .77, .1)
        at(level(game('elephant_rumble_2.mp3'), ref - 13), 2.5, .1)
        for n, q, pan in (('dove_1.mp3', .4, .4), ('dove_2.mp3', 1.5, -.3), ('parakeet_1.mp3', 4.1, .5)): at(level(game(n), ref - 17), q, pan)
    if what == 'horses':
        from opening_film import HORSES, gait_of      # every hoof where and when it comes down in the picture
        for i, (_, x, y, _, _) in enumerate(HORSES):
            gt = gait_of(i); far = math.hypot(x, y + 8.6) / 8.6; m0 = math.floor((t0 - gt.t0) / gt.T) - 1
            for leg, u in gt.land.items():
                for m in range(m0, m0 + int(dur / gt.T) + 4): at(level(hoof(g, 1.), ref - 13 - 20 * math.log10(far) - (0 if leg[0] == 'F' else 2) + g.uniform(-1.5, 1.5)), gt.t0 + (m + u) * gt.T, float(np.clip(x / 12, -.6, .6)))
        for t in np.arange(.1, dur + t0, .5) + g.uniform(-.09, .09, len(np.arange(.1, dur + t0, .5))): n = np.arange(int(.10 * SR)) / SR; at(level(band(g.normal(size=len(n)), 2500, 7500) * np.exp(-n * 45), ref - 25), t, .1)      # bits and buckles
    if what == 'flag': from opening_film import unpack; at(level(flaps(unpack('flag')['cloth']), ref - 9), 0, .1)
    if what == 'title': n = np.arange(int(3.2 * SR)) / SR; at(level(band(g.normal(size=(len(n), 2)), 500, 4200) * (np.sin(np.pi * np.clip(n / 3.2, 0, 1)) ** 2)[:, None], ref - 19), 0.)      # sand in the wind
    f = int(.03 * SR); s[:f] *= np.linspace(0, 1, f)[:, None]; s[-f:] *= np.linspace(1, 0, f)[:, None]; return s


def track(shots):
    """shots: (name, seconds, first second within the shot), one after the other."""
    dur = sum(d for _, d, _ in shots); a = AT[shots[0][0]] + shots[0][2]; m = np.zeros((int(round(dur * SR)), 2)); music = read(MUSIC, a, dur + .1)[:len(m)]; m[:len(music)] += music * .92; t = 0.
    late = lambda w: AT[w] >= 28; span = {k: sum(d for w, d, _ in shots if late(w) == k) for k in (False, True)}      # the last 17 s were approved as they are: their sounds are measured against their own music, whatever comes before
    ref = {k: 20 * math.log10(math.sqrt(float((q ** 2).mean())) + 1e-9) for k, q in ((False, music[:int(round(span[False] * SR))]), (True, music[int(round(span[False] * SR)):])) if len(q)}
    for w, d, t0 in shots: add(m, effects(w, d, t0, ref[late(w)]), t); t += d
    f = int(.04 * SR); m[:f] *= np.linspace(0, 1, f)[:, None]; f = int(.35 * SR)
    if a + dur < 44.9: m[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    return m * min(1., .95 / np.abs(m).max())


if __name__ == '__main__':
    outs, names, film = [os.path.abspath(o) for o in sys.argv[1].split(',')], sys.argv[2].split(','), os.path.abspath(sys.argv[3]); shots, L, gone, wide, size = [], [], [], [], os.environ.get('SIZE', '1920:1080')
    for w in names:
        d = next((os.path.join(o, w) for o in outs if os.path.isdir(os.path.join(o, w))), None)
        if not d: sys.exit('no pictures of ' + w)
        from PIL import Image
        fs = sorted(f for f in os.listdir(d) if f.endswith('.png') and len(f) == 8); one = len(names) == 1; a = int(os.environ.get('FROM', fs[0][:4])) if one else 0; z = int(os.environ.get('TO', fs[-1][:4])) if one else LONG[w] - 1; gone += [w + '/%04d' % k for k in range(a, z + 1) if '%04d.png' % k not in fs]; wide.append(Image.open(os.path.join(d, fs[0])).width); shots.append((w, (z - a + 1) / FPS, a / FPS)); L += ['-framerate', str(FPS), '-start_number', str(a), '-t', '%.5f' % ((z - a + 1) / FPS), '-i', os.path.join(d, '%04d.png')]
    start = os.environ.get('START'); more = 2.4 if start else 0.
    if gone: sys.exit('pictures missing: %s' % ' '.join(gone))
    x = track(shots)
    if start:
        d = len(x) / SR; x = np.r_[x, np.zeros((int(more * SR), 2))]; y = read(os.path.join(ROOT, 'assets', 'music', 'banners.mp3'), 0, more + .7)[:int((more + .55) * SR)]; ref = math.sqrt(float((read(MUSIC, 30, 10) ** 2).mean())); y = level(y, 20 * math.log10(ref) - 2); k = int(.5 * SR); y[:k] *= np.sin(np.linspace(0, math.pi / 2, k))[:, None]; k = int(.4 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; add(x, y, d - .55); x *= min(1., .95 / np.abs(x).max())
    w = film + '.f32'; x.astype(np.float32).tofile(w); n = len(shots); flt = ''.join('[%d:v]format=gbrp,scale=%s:flags=lanczos+accurate_rnd+full_chroma_int,%ssetsar=1,format=yuv444p[v%d];' % (i, size, 'unsharp=5:5:%s:3:3:0,' % os.environ.get('SHARP', '.55') if wide[i] < int(size.split(':')[0]) else '', i) for i in range(n)) + ''.join('[v%d]' % i for i in range(n)) + 'concat=n=%d:v=1:a=0,%s' % (n, 'fps=%d,settb=1/%d,setsar=1,fade=t=out:st=%.3f:d=0.7[a];[%d:v]scale=%s:flags=lanczos,fps=%d,settb=1/%d,setsar=1,format=yuv444p,setrange=tv,fade=t=in:st=0:d=0.8[b];[a][b]concat=n=2:v=1:a=0,format=yuv420p[v]' % (FPS, FPS, len(x) / SR - more - .72, n, size, FPS, FPS) if start else 'format=yuv420p[v]')
    if start: L += ['-loop', '1', '-framerate', str(FPS), '-t', '%.4f' % more, '-i', start]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *L, '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', w, '-filter_complex', flt, '-map', '[v]', '-map', '%d:a' % (n + bool(start)), '-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '16'), '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', film], check=True); os.remove(w); print(film, round(len(x) / SR, 2), 's', os.path.getsize(film) // 1000, 'kB')
