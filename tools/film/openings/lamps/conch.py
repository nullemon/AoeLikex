"""The signal that our people are attacked: a conch, blown once. It begins low, leaps up to its octave, climbs and swells. The owner chose this very call
on 25 December 2026 out of six ("tats perfect"), and this version without any recording on 27 December ("its good"): nothing in here may be changed, only how loud the game plays it (alarm in js/audio.js).

Calculated from nothing since 27 December 2026, no recording in it: the lips, the winding of the shell, breath, a little roughness and the echo of open land.
Called by tools/sound/install.py.
"""
import os, subprocess
import numpy as np
from scipy.signal import bilinear, butter, fftconvolve, lfilter, sosfilt, sosfiltfilt

R = 44100; OUT = os.environ.get('OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sound')
LOW, HIGH = (3.12, 3.52, 288.), (1.35, 2.12, 588.)  # where the two notes lie in the recording (s), and how high they are (Hz)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'bandpass', fs=R, output='sos'), x)
sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))


def blown(f0, secs, parts, g):  # a shell blown with the lips, from nothing: the lips open and shut f0 times a second, the winding answers with a few soft overtones, and breath goes with it
    n = int(secs * R); t = np.arange(n) / R; f = f0 * (1 + .0030 * wob(g, n, 9) + .0012 * wob(g, n, 31)); ph = 2 * np.pi * np.cumsum(f) / R; y = np.zeros(n)
    for k, a in enumerate(parts, 1): y += a * (1 + .10 * wob(g, n, 5 + 2 * k)) * np.sin(k * ph)  # every overtone breathes a little by itself
    z = g.standard_normal(n); return y / np.abs(y).max() + .020 * bp(z, f0 * .8, f0 * 6) + .006 * bp(z, 1500, 5000)


def shell():  # the two notes of the shell, one after the other, at the places LOW and HIGH
    g = np.random.default_rng(77); x = np.zeros(int(4.2 * R))
    for (a, b, f), parts in ((HIGH, (1, .105, .010, .012, .006, .002)), (LOW, (1, .42, .025, .04, .035, .010, .004))): y = blown(f, b - a + .2, parts, g); i = int((a - .1) * R); x[i:i + len(y)] += y
    return x / np.abs(x).max()


def read(src, pos):  # the wave between its samples
    i = np.clip(pos.astype(int), 1, len(src) - 3); u = pos - i; a, b, c, d = src[i - 1], src[i], src[i + 1], src[i + 2]; return b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))


def hold(src, seg, f, g):  # the recorded note, kept as long as f (Hz wanted, per sample) says: it runs on, and jumps back inside itself to a place where the wave fits
    a, b, f0 = int(seg[0] * R), int(seg[1] * R), seg[2]; n = len(f); step = f / f0; o = np.zeros(n); X = int(.045 * R); i = 0; pos = float(a + g.integers(0, 2000))
    while i < n:
        run = np.concatenate([[0], np.cumsum(step[i:])])[:-1]; m = min(int(np.searchsorted(run, b - pos)), n - i); y = read(src, pos + run[:m]); w = np.ones(m)
        if i: k = min(X, m); w[:k] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
        if i + m < n: k = min(X, m); w[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
        o[i:i + m] += y * w
        if i + m >= n: break
        ref = read(src, pos + run[m - X] + np.arange(1500.)); c0 = int(g.integers(a, int(a + (b - a) * .45)))
        pos = float(max((float(np.dot(ref, src[c:c + 1500]) / np.sqrt((src[c:c + 1500] ** 2).sum() + 1e-9)), c) for c in range(c0, c0 + int(R / f0) + 2))[1]); i += m - X
    lv = np.sqrt(np.convolve(o * o, np.ones(2205) / 2205, 'same')) + .05; return o / lv * np.mean(lv) * .5 + o * .5  # half of the player's own unevenness stays


def wob(g, n, hz): return np.interp(np.arange(n) / R * hz, np.arange(int(n / R * hz) + 3), g.standard_normal(int(n / R * hz) + 3))


def tone(src, seg, f1, secs, g, bright, air, creep, rise, sag, up, swell, att, rel):
    n = int(secs * R); t = np.arange(n) / R
    f = f1 * (1 - (1 - creep) * np.exp(-t / (rise / 2))) * (1 + (up - 1) * sm(t / secs)) * (1 - (1 - sag) * sm((t - secs + rel) / rel) ** 1.5) * (1 + .0025 * wob(g, n, 7))  # creeps up to its note, sags at the end
    x = hold(src, seg, f, g); a = sm(t / att) * (1 - sm((t - secs + rel) / rel)) ** 1.2 * ((1 - swell) + swell * sm(t / (secs * .75))); rough = 1 + (.10 * np.exp(-t / .12) + .035) * wob(g, n, 38)
    y = x / np.sqrt((x * x).mean()) * .3 * a * rough
    # blown harder than in the recording: its own overtones and breath are lifted, and the tone presses a little against itself
    high = lambda k: sosfilt(butter(2, k * f1, 'highpass', fs=R, output='sos'), y); z = y + bright * .9 * high(1.7) * 4.2 * (.35 + .65 * a) + bright * 2.5 * high(2.6) * (.35 + .65 * a)
    d = 1.5 + 1.5 * bright; w = (np.tanh(d * z + .5 * bright) - np.tanh(.5 * bright)) / d; w = sosfilt(butter(2, min(150, f1 * .5), 'highpass', fs=R, output='sos'), w)
    z = g.standard_normal(n); breath = air * (bp(z, f1 * 1.6, f1 * 5) * .6 + bp(z, 1800, 4200) * .25) * (.35 * a + .9 * np.exp(-np.arange(n) / R / .05)) * np.minimum(1, np.arange(n) / 600) * (1 - sm((np.arange(n) - n + 3000) / 3000))
    return w / np.abs(w).max() + breath


def land(x, seed, total):  # open land: a wall or a hill gives it back, dull and late, and a little hangs in the air
    g = np.random.default_rng(seed); n = int(total * R); o = np.zeros(n + R); m = min(len(x), n); o[:m] = x[:m]; d = sosfilt(butter(2, 1500, 'lowpass', fs=R, output='sos'), o); q = o.copy()
    for at, v in ((.043, .20), (.071, .14), (.19, .15), (.33, .10), (.47, .055)): k = int(at * R); q[k:] += v * d[:-k]
    k = int(1.1 * R); t = np.arange(k) / R; h = bp(g.standard_normal(k), 250, 1900) * np.exp(-t / .26) * np.minimum(1, t / .03); h /= np.sqrt((h * h).sum()); q += .16 * fftconvolve(o, h)[:len(o)]
    q = q[:n]; k = int(.35 * R); q[-k:] *= np.cos(np.arange(k) / k * np.pi / 2) ** 2; return q


def heard(x):  # the loudest 0.4 s, as the ear hears (A)
    f1, f2, f3, f4 = (2 * np.pi * f for f in (20.598997, 107.65265, 737.86223, 12194.217)); den = np.polymul(np.polymul([1, 2 * f4, f4 ** 2], [1, 2 * f1, f1 ** 2]), np.polymul([1, f3], [1, f2]))
    y = lfilter(*bilinear([f4 ** 2 * 10 ** (1.9997 / 20), 0, 0, 0, 0], den, R), x); n = int(.4 * R); return 10 * np.log10(np.convolve(y * y, np.ones(n) / n)[::220].max() + 1e-12)


def call():
    src = shell(); g = np.random.default_rng(901); o = np.zeros(int(4.2 * R))
    lo = tone(src, LOW, 268, .62, g, .8, .06, creep=.86, rise=.13, sag=1.06, up=1., swell=0., att=.09, rel=.07)
    hi = tone(src, HIGH, 540, 1.95, g, .9, .05, creep=.90, rise=.10, sag=.90, up=1.10, swell=.45, att=.05, rel=.32)
    o[:len(lo)] += .62 * lo; i = int(.56 * R); o[i:i + len(hi)] += hi
    x = sosfiltfilt(butter(1, 7000, 'lowpass', fs=R, output='sos'), land(o, 1, 3.2)); x = x * 10 ** ((-20 - heard(x)) / 20)
    return np.r_[np.zeros(int(.02 * R)), x * 10 ** (1.5 / 20)]


def make():
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', '-map_metadata', '-1', f'{OUT}/alarm_1.mp3'], input=call().astype('<f4').tobytes(), check=True)


if __name__ == '__main__': make()
