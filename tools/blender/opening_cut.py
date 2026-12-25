"""Puts pictures, music and sounds of the opening film together. The music leads; the sounds come from what moves in the picture.

    python3 tools/blender/opening_cut.py <out> elephant|flag|shot1 <film.mp4>        <out> is the folder of opening_film.py
        SOUNDS=<folder with *_1.mp3>  CRF=16  FROM=0 TO=71

At 120 beats a minute one stride of the elephant (four footfalls) lasts one bar of the music, 2.0 s.
"""
import sys, os, subprocess, math
import numpy as np
if __name__ == '__main__' and len(sys.argv) < 4: sys.exit(__doc__)
SR, FPS = 44100, 24
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SOUNDS = os.environ.get('SOUNDS', os.path.join(ROOT, 'assets', 'sound'))
MUSIC = os.path.join(ROOT, 'assets', 'music', 'intro.mp3')
AT = {'horses': 28.0, 'elephant': 32.0, 'flag': 36.0, 'title': 40.0}              # where in the piece each shot begins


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


def track(out, what, dur, t0):
    m = np.zeros((int(dur * SR), 2)); g = np.random.RandomState(3); music = read(MUSIC, AT[what] + t0, dur + .1)[:len(m)]; m[:len(music)] += music * .92; ref = 20 * math.log10(math.sqrt(float((music ** 2).mean())) + 1e-9); s = np.zeros_like(m); wd = os.path.join(SOUNDS, 'wind_1.mp3'); wd = read(wd)[:, :] if os.path.exists(wd) else band(g.normal(size=(len(m) + SR, 2)), 100, 700)
    add(s, level(np.tile(wd, (int(dur * SR / len(wd)) + 2, 1)), ref - 17), 0)
    if what in ('elephant', 'shot1'):
        k = 0
        while k * .5 < dur + t0: add(s, level(step(g, g.uniform(.85, 1.1)), ref - (5 if k % 2 else 7)), k * .5 - t0 + .01, .25 * (-1) ** (k // 2)); k += 1
        for t in np.arange(.2, dur + t0, 1.0): c = band(read(os.path.join(SOUNDS, 'creak_1.mp3')), 200, 2500); add(s, level(c[:int(.7 * SR)] * np.hanning(int(.7 * SR) if len(c) > .7 * SR else len(c))[:, None], ref - 19), t - t0, .15)
    if what == 'elephant': r = read(os.path.join(SOUNDS, 'elephant_rumble_1.mp3')); add(s, level(r, ref - 10), 1.1 - t0, .2)
    if what in ('flag', 'shot1'): from opening_film import unpack; r = unpack('flag')['cloth']; x = flaps(r)[int(t0 * SR):]; add(s, level(x, ref - 6), 0, .1)
    m += s; n = len(m); f = int(.04 * SR); m[:f] *= np.linspace(0, 1, f)[:, None]; f = int(.35 * SR); m[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; return m * min(1., .95 / np.abs(m).max())


if __name__ == '__main__':
    out, what, film = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3]); d = os.path.join(out, what); fs = sorted(f for f in os.listdir(d) if f.endswith('.png') and len(f) == 8); a = int(os.environ.get('FROM', fs[0][:4])); z = int(os.environ.get('TO', fs[-1][:4])); gone = [k for k in range(a, z + 1) if '%04d.png' % k not in fs]
    if gone: sys.exit('pictures missing: %s' % gone)
    dur = (z - a + 1) / FPS; x = track(out, what, dur, a / FPS); w = os.path.join(out, what + '.f32'); x.astype(np.float32).tofile(w)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-start_number', str(a), '-i', os.path.join(d, '%04d.png'), '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', w, '-frames:v', str(z - a + 1), '-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '16'), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', film], check=True); os.remove(w); print(film, dur, 's', os.path.getsize(film) // 1000, 'kB')
