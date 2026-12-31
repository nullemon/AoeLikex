"""One stroke of the great drum: heard when the lamp goes out and a match begins (js/alive.js). The drum of the trailer The Drum (nagara in tools/film/drum/score.py), by calculation, nothing recorded.
    python3 tools/sound/beginning.py        writes assets/sound/greatdrum_1.mp3 (needs numpy, scipy and ffmpeg)"""
import os, subprocess, numpy as np
from scipy.signal import butter, sosfilt
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); SR = 48000; r = np.random.default_rng(7)
def nagara(v=1., deep=1.):
    n = int(3.6 * SR); t = np.arange(n) / SR; f = 50 / deep
    x = sum(g * np.sin(2 * np.pi * np.cumsum(f * q * (1 + .32 * np.exp(-t * 16))) / SR + i) * np.exp(-t * d) for i, (q, g, d) in enumerate(((1, 1, 1.7), (1.51, .62, 2.6), (1.99, .42, 3.4), (2.44, .28, 4.5), (2.9, .2, 6), (4.1, .10, 9))))
    z = np.convolve(r.normal(0, 1, n), np.ones(9) / 9, 'same') * np.exp(-t * 55) * 1.5; x = x * (1 - np.exp(-t * 900)) + z; x[-4000:] *= np.linspace(1, 0, 4000); return x * v * .8
a, b = nagara(1.), nagara(.35, .66); n = int(4.2 * SR); y = np.zeros((n, 2)); y[:len(a)] += a[:, None] * [1.03, .97]; k = int(.006 * SR); y[k:k + len(b)] += b[:, None] * [.8, 1.15]
for s, side in ((.031, 0), (.043, 1), (.067, 1), (.089, 0), (.127, 0), (.151, 1), (.211, 0), (.263, 1)):   # the yard round it answers, darker each time
    k = int(s * SR); w = sosfilt(butter(1, 900 * np.exp(-s * 3), fs=SR, output='sos'), a) * .22 * np.exp(-s * 5); m = min(len(w), n - k); y[k:k + m, side] += w[:m]
y *= np.minimum(1, np.linspace(6, 0, n))[:, None]; y *= 10 ** (-14 / 20) / np.sqrt((y[:SR // 2] ** 2).mean()); y = np.tanh(y / .89) * .89
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-b:a', '112k', os.path.join(ROOT, 'assets', 'sound', 'greatdrum_1.mp3')], input=y.astype(np.float32).tobytes(), check=True)
