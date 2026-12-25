"""The signal that our people are attacked: a narsinga, the long S-shaped copper horn of Indian armies, blown alone. "taa-RAA, taa-RAA": twice from
one natural tone of the tube up to the next (a fifth), sliding like a siren and still climbing while it is held. Wholly calculated, no recording in it.

A brass horn grows brighter as it is blown harder, starts a little under its note, and never holds it quite still; the bell carries best around 1000 and
2000 Hz, which is also where the ear is keenest and where swords, rain and drums leave the most room. All takes are the same call by the same man.
Called by tools/sound/install.py.
"""
import os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt

SR = 44100; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sound')
LOW = 470.0; HIGH = LOW * 1.5  # Hz
smooth = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))


def slow(rng, n, hz):  # a slow wandering, about -1 to 1
    x = np.interp(np.arange(n) / SR * hz, np.arange(int(n / SR * hz) + 3), rng.standard_normal(int(n / SR * hz) + 3)); return x / 1.5


def call(rng, hold):  # one "taa-RAA"; hold: how long the high tone is kept
    taa, slide, end = 0.15, 0.13, 0.09; secs = taa + slide + hold + end; n = int(secs * SR); t = np.arange(n) / SR
    up = smooth((t - taa) / slide); climb = 1 + 0.045 * up * np.clip((t - taa - slide * 0.6) / hold, 0, 1)  # the siren: it goes on rising
    f = LOW * (HIGH / LOW) ** up * climb * (1 - 0.05 * np.exp(-t / 0.022)) * (1 + 0.0022 * slow(rng, n, 14) + 0.0012 * slow(rng, n, 60)); f *= 1 - 0.04 * smooth((t - secs + end) / end)
    # breath: a soft start, the tongue between the tones hardly closes, the second tone is blown harder
    blow = smooth(t / 0.03) * (0.72 - 0.16 * np.exp(-((t - taa - 0.02) / 0.028) ** 2) + 0.28 * up) * (1 - smooth((t - secs + end) / end)) * (1 + 0.035 * slow(rng, n, 22))
    p = 2 * np.pi * np.cumsum(f) / SR; x = np.zeros(n); top = 1300 + 1500 * blow ** 1.5
    for k in range(1, 13):
        h = k * f; bell = 0.45 + 1.0 * np.exp(-(np.log2(h / 1050) / 0.5) ** 2) + 0.75 * np.exp(-(np.log2(h / 2000) / 0.38) ** 2)
        x += (bell if k > 1 else 1.0) / (1 + (h / top) ** 3.2) * np.sin(k * p + 0.35 * k * k % 6.28) * (1 + 0.05 * slow(rng, n, 30))
    air = sosfilt(butter(2, [900, 3200], 'bandpass', fs=SR, output='sos'), rng.standard_normal(n)); return (x + 0.10 * air * (0.4 + np.exp(-t / 0.05))) * blow


def horn(k):
    rng = np.random.default_rng(700 + k); a, b = call(rng, 0.33 * rng.uniform(0.98, 1.02)), call(rng, 0.45 * rng.uniform(0.98, 1.02)); gap = int(rng.uniform(0.035, 0.045) * SR)
    x = np.concatenate([a, np.zeros(gap), b, np.zeros(int(0.16 * SR))]); x = np.tanh(0.45 * x) / 0.45
    dull = sosfilt(butter(2, 1800, 'lowpass', fs=SR, output='sos'), x)  # the open ground gives a little of it back
    for at, g in ((0.031, 0.16), (0.053, 0.12), (0.083, 0.09), (0.121, 0.06)): m = int(at * SR); x[m:] += g * dull[:-m]
    x = sosfiltfilt(butter(3, 5200, 'lowpass', fs=SR, output='sos'), x); x = sosfilt(butter(2, 260, 'highpass', fs=SR, output='sos'), x)
    m = int(0.05 * SR); x[-m:] *= np.cos(np.arange(m) / m * np.pi / 2) ** 2; return x / np.abs(x).max() * 0.5


def make():
    for k in (1, 2, 3):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', '-map_metadata', '-1', f'{OUT}/alarm_{k}.mp3'], input=horn(k).astype('<f4').tobytes(), check=True)


if __name__ == '__main__': make()
