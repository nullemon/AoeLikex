"""Do the hits of the drum stand on the cuts? Measured in the finished film, as a player would play it.   python hits.py <film.mp4 or .wav> [drum=music track] name:picture ...
For each picture: the strongest sudden rise of the sound within 0.4 s before and after it; printed is how far it is from the cut (+ = the sound comes later). Also, for a film: is there really a cut at that picture?
Where the narrator speaks, a syllable can be stronger than the drum. With drum=... a second way is used as well: the hit is found in the music track alone, and then this piece of music is looked for in the finished film."""
import subprocess, sys, numpy as np
from scipy.signal import butter, sosfiltfilt, fftconvolve
SR = 48000
def sound(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-af', 'aresample=async=1:first_pts=0', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
def hit(x, p, far=.4):
    i = round(p / 24 * SR); m = int(far * SR); a = max(0, i - m - 4800); y = x[a:i + m + 4800]; d = 0
    for lo, hi, w in ((40, 160, .8), (160, 900, 1.), (900, 6000, 1.)):      # skin, body, stick
        b = sosfiltfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), y); c = np.cumsum(np.r_[0, b * b]); n = int(.012 * SR) if lo > 100 else int(.02 * SR); k = np.arange(n, len(y) - n); d_ = np.zeros(len(y))
        after = np.sqrt((c[k + n] - c[k]) / n); before = np.sqrt((c[k] - c[k - n]) / n); r = after - before; d_[k] = np.maximum(r, 0) * np.clip(after / (before + 1e-4) - 1, 0, 4); d = d + w * d_ / (b.std() + 1e-6)
    s = np.arange(len(y)) + a; d = np.where(abs(s - i) <= m, d, 0); j = np.argmax(d); e = lambda u, v: 10 * np.log10((x[max(0, u):v] ** 2).mean() + 1e-9); q = s[j]; near = abs(s - q) > int(.08 * SR); return (q - i) / SR * 1000, e(q, q + 2400) - e(q - 2640, q - 240), d[j] / max(d[near].max(), 1e-9)
def sought(x, m, p):      # the hit in the music track, then the place of this music in the film
    o, _, _ = hit(m, p); i = round((p / 24 + o / 1000) * SR); n = int(.25 * SR); far = int(.5 * SR); b = butter(2, [45, 3000], 'band', fs=SR, output='sos'); w = sosfiltfilt(b, m[i - 480:i + n]); y = sosfiltfilt(b, x[i - 480 - far:i + n + far]); c = fftconvolve(y, w[::-1], 'valid'); k = int(np.argmax(c)) - far; return o + k / SR * 1000
def cut(f, p):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(0, p - 2) / 24 - .005), '-i', f, '-frames:v', '4', '-vf', 'scale=96:54,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout; g = np.frombuffer(b, 'u1').reshape(-1, 54, 96).astype(float); return [abs(g[i + 1] - g[i]).mean() for i in range(len(g) - 1)]
if __name__ == '__main__':
    f = sys.argv[1]; x = sound(f); m = None
    for q in sys.argv[2:]:
        if q.startswith('drum='): m = sound(q[5:]); continue
        n, p = q.split(':'); p = int(p); o, db, c = hit(x, p); print(f'{n:22s} picture {p:5d}  {p / 24:7.3f} s   sound {o:+6.1f} ms   rise {db:5.1f} dB   {c:4.1f} times the next rise', f'  drum sought: {sought(x, m, p):+6.1f} ms' if m is not None else '', '' if f.endswith('wav') else '  change of the picture before/at/after: ' + ' '.join(f'{v:.0f}' for v in cut(f, p)))
