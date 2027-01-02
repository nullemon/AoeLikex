"""The band and the sound table of version 3: everything that plays is calculated (tools/music/compose.py) or comes from the game's own sounds (assets/sound).
Film(seconds): .s the song (times in beats of half a second), .lay() a sound, .say() a line of the narrator, .mix() the three tracks and the whole."""
import os, sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../../..'); sys.path[:0] = [ROOT + '/tools/music', ROOT + '/tools/voice']
import compose as C
from compose import Song, SA, _
MR, SR = C.SR, 48000
TUNE = [(0, 1.5), (2, .5), (4, 3, 'shake'), (3, 1), (2, 1), (3, 1), (4, 2), (6, 1.5), (4, .5), (3, 1), (2, 1), (0, 3, 'glide')]      # 17 beats: the tune of the drum, as in version 1
BIG = [(0, 1), (2, .5), (3, .5), (4, 3), (6, 1), (4, 1), (3, .5), (2, .5), (3, 1), (4, 2)]      # 11
def lufs(x):
    from scipy.signal import lfilter
    z = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], np.atleast_2d(x)); z = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], z)
    p = np.array([(z[:, i:i + 19200] ** 2).mean(1).sum() for i in range(0, z.shape[1] - 19200, 4800)]) + 1e-12; L = -.691 + 10 * np.log10(p); p = p[L > -70]; L = L[L > -70]
    return -.691 + 10 * np.log10(p[L > -.691 + 10 * np.log10(p.mean()) - 10].mean())
def limit(x, peak):      # looks 5 ms ahead, lets go slowly; peaks between the samples count too
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    over = np.max([np.abs(resample_poly(c, 4, 1))[:4 * x.shape[1]].reshape(-1, 4).max(1) for c in x], 0); g = np.minimum(1, peak / np.maximum(over, 1e-9)); g = minimum_filter1d(g, 481)
    o = np.empty_like(g); q = 1.; k = np.exp(-1 / (.12 * SR)); b = g[:len(g) // 48 * 48].reshape(-1, 48).min(1); r = []
    for v in b: q = min(v, 1 - (1 - q) * k ** 48); r.append(q)
    o[:] = np.interp(np.arange(len(g)), np.arange(len(r)) * 48 + 24, r); return x * np.minimum(uniform_filter1d(o, 241), 1)
class Film:
    def __init__(z, seconds, seed=30):
        z.T = seconds; z.n = int(round(seconds * SR)); z.s = Song('plain', .5, int(seconds * 2) + 8, seed, .40); z.s.drum = .85; z.fx = np.zeros((2, z.n)); z.vo = np.zeros((2, z.n)); z.r = np.random.default_rng(4); z.r2 = np.random.default_rng(32); z.lines = []; z.cache = {}
    # ---- instruments that compose.py has not
    def nagara(z, v=1., deep=1.):      # the great kettle drum: skin, copper bowl, the room under it
        n = int(3.6 * MR); t = np.arange(n) / MR; f = 50 / deep
        x = sum(g * np.sin(2 * np.pi * np.cumsum(f * r * (1 + .32 * np.exp(-t * 16))) / MR + i) * np.exp(-t * d) for i, (r, g, d) in enumerate(((1, 1, 1.7), (1.51, .62, 2.6), (1.99, .42, 3.4), (2.44, .28, 4.5), (2.9, .2, 6), (4.1, .10, 9))))
        q = z.s.r.normal(0, 1, n); q = np.convolve(q, np.ones(9) / 9, 'same') * np.exp(-t * 55) * 1.5 + np.diff(z.s.r.normal(0, 1, n + 1)) * np.exp(-t * 260) * .32 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 38) * .5; x = x * (1 - np.exp(-t * 900)) + q; x[-4000:] *= np.linspace(1, 0, 4000); return x * v * .8
    def stroke(z, b, v=1., bell=0., wet=1.5):
        z.s.put(z.nagara(v), b, 1., -.04, wet, 0); z.s.put(z.nagara(.35 * v, .66), b, 1., .2, wet * .8, 0)
        if bell: z.s.put(z.s.tala(), b, bell, .3, 1.3, 0)
    def far(z, b, v): x = z.nagara(v, 1.15); F = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / MR); z.s.put(np.fft.irfft(F / (1 + (q / 170) ** 2), len(x)), b, .6, .05, 3.2, 0)      # the same drum, a valley away
    def bed(z, a, b, f, v, up=2., down=2.5, v1=None):      # bowed low strings: a tone that never stops, only swells
        n = int((b - a) * .5 * MR); t = np.arange(n) / MR; x = np.zeros(n)
        for det in (-.0021, 0, .0024):
            ph = 2 * np.pi * np.cumsum(f * (1 + det) * (1 + .0016 * np.sin(2 * np.pi * (4.3 + det * 200) * t))) / MR; x += sum(np.sin(k * ph + k * k + det * 900) / k ** 1.25 * np.exp(-((k * f) / 1500) ** 2) for k in range(1, 22))
        e = np.clip(t / up, 0, 1) ** 1.3 * np.clip((t[-1] - t) / down, 0, 1) ** 1.3 * (1 if v1 is None else 1 + (v1 / v - 1) * t / t[-1]); z.s.put(x * e * .12, a, v, .0, 1.3, 0)
    def ost(z, a, b, text, v0, v1, oct_=.5):      # short bow strokes that drive
        N = text.split(); k = 0; q = a
        while q < b - 1e-6:
            w = N[k % len(N)]
            if w != '.':
                f = z.s.hz(int(w), SA * oct_); n = int(.21 * MR); t = np.arange(n) / MR; x = sum(np.sin(2 * np.pi * h * f * t + h) / h ** 1.1 * np.exp(-((h * f) / 2300) ** 2) for h in range(1, 20)); x *= (1 - np.exp(-t * 180)) * np.exp(-t * 9) * np.clip((n - np.arange(n)) / 700, 0, 1)
                z.s.put(x * .22, q, (v0 + (v1 - v0) * (q - a) / (b - a)) * (1.3 if k % 4 == 0 else .9), -.25 if k % 2 else .2, .8, .003)
            k += 1; q += .25
    def roll(z, a, b, v0, v1):
        for k in range(int(round((b - a) * 4))): z.s.put(z.s.war(1.1 if k % 4 else .9), a + k * .25, v0 + (v1 - v0) * k / max(1, (b - a) * 4 - 1), .12 * (-1) ** k, .9)
    # ---- sounds of the world
    def rd(z, n):
        if n not in z.cache:
            assert 'trumpet' not in n; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/assets/sound/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float); z.cache[n] = sosfilt(butter(2, 32, 'high', fs=SR, output='sos'), x)
        return z.cache[n]
    def add(z, x, t, pan, buf=None):
        i = int(round(t * SR)); x = x[max(0, -i):]; i = max(i, 0); q = min(len(x), z.n - i); a = (np.asarray(pan) + 1) * np.pi / 4; a = a if a.ndim == 0 else a[:q]; buf = z.fx if buf is None else buf
        if q > 0: buf[0, i:i + q] += x[:q] * np.cos(a); buf[1, i:i + q] += x[:q] * np.sin(a)
    def lay(z, n, t, db, pan=0., rate=1., hit=False, low=0):      # hit: the loudest place of the sound falls on t
        x = z.rd(n); x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x); x = x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
        if low: x = sosfilt(butter(1, low, 'low', fs=SR, output='sos'), x)
        k = min(300, len(x) // 4); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
        if hit: e = np.convolve(x * x, np.ones(240) / 240, 'same'); t -= np.argmax(e > e.max() * .25) / SR
        z.add(x, t, pan)
    def air(z, n, a, b, db, pan=0., up=.6, down=.8, skip=1., low=0):      # a piece of a long sound, swelling in and out
        x = z.rd(n); k = int((b - a) * SR); s = int(skip * SR); x = np.tile(x, 1 + (s + k) // len(x))[s:s + k]; t = np.arange(k) / SR; x = x / np.sqrt((x ** 2).mean()) * 10 ** (db / 20) * np.clip(t / up, 0, 1) * np.clip((b - a - t) / down, 0, 1)
        if low: x = sosfilt(butter(1, low, 'low', fs=SR, output='sos'), x)
        z.add(x, a, pan)
    def rush(z, pic, up, down, db, p0, p1, lo, hi, seed):      # the air of a change between two scenes
        n = int((up + down) * SR); t = np.arange(n) / SR; v = np.where(t < up, (t / up) ** 2.6, np.exp(-(t - up) / (down * .3))) * np.minimum(1, (up + down - t) / .12); W_ = np.fft.rfft(np.random.default_rng(seed).normal(0, 1, n)); q = np.fft.rfftfreq(n, 1 / SR)
        band = lambda a, b: np.fft.irfft(W_ * (q / (q + a)) ** 2 / (1 + (q / b) ** 2) / np.sqrt(1 + q / 300), n); d, h = band(lo, lo * 5), band(hi * .4, hi); x = d / d.std() * (1 - .6 * v) + h / h.std() * .6 * v; x = x * v; z.add(x / np.abs(x).max() * 10 ** (db / 20), pic / 24 - up, p0 + (p1 - p0) * t / t[-1])
    def tread(z, a, b, db0, db1, every=.42, width=.8):      # several companies, never one step together
        for k, u in enumerate(np.arange(a, b, every)): z.lay(f'new/march_{k % 4 + 1}', u + z.r2.uniform(0, .2), db0 + (db1 - db0) * (u - a) / max(b - a, .1) - z.r2.uniform(0, 3), z.r2.uniform(-width, width), z.r2.uniform(.72, .92))
    def step(z, t, db, pan=0.):      # the foot of an elephant: a thud that is felt
        n = int(.6 * SR); u = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(44 * (1 + .5 * np.exp(-u * 30))) / SR) * np.exp(-u * 9) * (1 - np.exp(-u * 300)); z.add(x * 10 ** (db / 20), t, pan); z.lay(f'new/tread_{1 + int(t * 7) % 3}', t, db - 4, pan, .8)
    def bells(z, t, db, pan=0., n=9):      # small brass bells on a harness, struck by the walk; soft and short
        for _ in range(n):
            f = z.r2.choice([1180., 1310., 1490., 1720., 1960.]) * z.r2.uniform(.985, 1.015); m = int(.5 * SR); u = np.arange(m) / SR; x = (np.sin(2 * np.pi * f * u) + .5 * np.sin(2 * np.pi * f * 2.41 * u) * np.exp(-u * 12)) * np.exp(-u * z.r2.uniform(9, 16)) * (1 - np.exp(-u * 1500)); z.add(x * 10 ** ((db - z.r2.uniform(0, 8)) / 20), t + abs(z.r2.normal(0, .07)), pan + z.r2.uniform(-.25, .25))
    def volley(z, t, n, spread, db, pan=(-.9, .9)):
        for k in range(n): z.lay(f'matchlock_{k % 3 + 1}', t + (0 if k < 3 else abs(z.r.normal(0, spread))), db - z.r.uniform(0, 7), z.r.uniform(*pan), z.r.uniform(.8, 1.08))
        z.lay('new/volley_1', t, db - 2, -.3, .8); z.lay('new/volley_2', t + .02, db - 3, .35, .75); z.lay('new/cannon_1', t, db - 5, 0, 1.)
    # ---- the narrator
    def say(z, wav, t, gain=0.):
        sr, x = wavfile.read(wav); assert sr == SR; x = x.astype(float) * 10 ** (gain / 20); e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); on = np.flatnonzero(e > e.max() * .02); assert t + on[-1] / SR < z.T; z.lines.append((t + on[0] / SR, t + on[-1] / SR)); z.add(x, t, 0., z.vo)
    # ---- the three tracks
    def hall(z, x, seconds, wet, top=1800, low=120, seed=7):
        r = np.random.default_rng(seed); t = np.arange(int(seconds * SR)) / SR; N = 1 << int(np.ceil(np.log2(x.shape[1] + len(t)))); o = x.copy()
        for c in range(2):
            h = np.fft.rfft(r.normal(0, 1, len(t)) * np.exp(-t * 6.6 / seconds), N); q = np.fft.rfftfreq(N, 1 / SR); h = h / (1 + (q / top) ** 2) * (q / (q + low)); h /= np.sqrt((np.fft.irfft(h, N) ** 2).sum()); o[c] += wet * np.fft.irfft(np.fft.rfft(x[c], N) * h, N)[:x.shape[1]]
        return o
    def mix(z, music_env, fx_env, out, target=-15., music_db=0., fx_db=0., voice_over=9., voice_lufs=-14.5, fade=None):
        """music_env, fx_env: [(second, decibel)]. The voice stands at least voice_over dB above what plays under it: the music goes down as far as it must, softly."""
        T = np.arange(z.n) / SR; env = lambda e: 10 ** (np.interp(T, *zip(*e)) / 20)
        m = z.s.finish(); m = np.stack([resample_poly(c, 3, 2) for c in m]); m = np.pad(m, ((0, 0), (0, max(0, z.n - m.shape[1]))))[:, :z.n]; m = m / np.percentile(np.abs(m), 99.99) * 10 ** (music_db / 20) * env(music_env)
        f = z.hall(z.fx, 2.2, .5) * 10 ** (fx_db / 20) * env(fx_env); v = z.hall(z.vo, 1.6, .16, 3000, 250, 9)
        bedL = lufs(m + f)
        if z.lines: v *= 10 ** ((bedL + (voice_lufs - target) - lufs(z.vo)) / 20)
        sos = butter(2, [120, 6000], 'band', fs=SR, output='sos'); rms = lambda x: 10 * np.log10((sosfilt(sos, x.mean(0)) ** 2).mean() + 1e-12); g = np.zeros(z.n); rep = []
        for a, b in z.lines:
            i, j = int(a * SR), int(b * SR); d = 3.; V_ = rms(v[:, i:j])
            while d < 24 and V_ - rms(m[:, i:j] * 10 ** (-d / 20) + f[:, i:j] * (.35 + .65 * 10 ** (-d / 20))) < voice_over: d += .25
            u = np.interp(T, [a - .45, a - .02, b - .05, b + .7], [0, 1, 1, 0]); u = u * u * (3 - 2 * u); g = np.maximum(g, d * u); rep.append((round(a, 2), round(b, 2), round(d, 1)))
        k = 10 ** (-g / 20); m = m * k; f = f * (.35 + .65 * k); tr = dict(music=m, effects=f, voice=v)
        if fade is not None:
            w = np.interp(T, *zip(*fade)); tr = {q: x * w for q, x in tr.items()}
        # one gain and one limiter for the sum; the tracks get the same movement, so that together they are the mix again
        gain = 10 ** ((target - lufs(sum(tr.values()))) / 20)
        for _ in range(4):
            s = sum(tr.values()) * gain; y = limit(s, .84); gain *= 10 ** ((target - lufs(y)) / 20 * .9)
        s = sum(tr.values()) * gain; y = limit(s, .84); lim = (np.abs(y).sum(0) + 1e-9) / (np.abs(s).sum(0) + 1e-9)
        for q, x in tr.items(): wavfile.write(f'{out}_{q}.wav', SR, (x * gain * lim).T.astype('f4'))
        wavfile.write(f'{out}_mix.wav', SR, y.T.astype('f4'))
        for (a, b, d) in rep: i, j = int(a * SR), int(b * SR); print(f'voice {a:6.2f} to {b:6.2f}: music goes down {d:4.1f} dB, voice stands {rms(v[:, i:j]) - rms((m + f)[:, i:j]):.1f} dB above')
        print('loudness %.1f LUFS, strongest limiting %.1f dB' % (lufs(y), 20 * np.log10(lim.min()))); return y
