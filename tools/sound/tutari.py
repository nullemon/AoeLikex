"""The four trumpets of Sixty Men (Panhala, the night of 6 March 1673): four calls of a tutari, the long curved brass horn of the Marathas, heard from far away in the dark.

Calculated from nothing but sums of overtones: no recording is in it, nobody has to be named. What makes it brass: the harder it is blown the more overtones come, and at the start of
a note the high ones come later than the low ones. It is not to be taken for the conch of the attack alarm (conch.py: one soft note, a leap of an octave, one long swell): these calls are
narrow and bright, of several short tongued notes, step from one natural note of the horn to the next (3 : 4 : 5 : 6, never an octave) and end with a fall.
Dry: the open hill gives back almost nothing, one faint late answer from the other side of the valley. The air of the way takes the highest overtones.

    python3 tools/sound/tutari.py            writes assets/sound/tutari_1..4.mp3 and prints their line for js/takes.js
Called by tools/sound/install.py too.
"""
import os, subprocess
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt

R = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', 'assets', 'sound')
sm = lambda u: (lambda v: v * v * (3 - 2 * v))(np.clip(u, 0, 1))
filt = lambda x, kind, f, k=2: sosfilt(butter(k, f, kind, fs=R, output='sos'), x)
# base: the lowest note of the horn (Hz), each horn a little different; notes: (number of the natural note, seconds, how hard, how it goes on: '' tongued anew, 's' slurred from the one before)
CALLS = [
    dict(base=113.0, notes=[(4, .16, .8, ''), (4, .16, .8, ''), (5, .17, .9, 's'), (6, 1.05, 1., 's'), (5, .20, .7, 's')], shake=5.6, gap=.045),
    dict(base=118.5, notes=[(6, .42, 1., ''), (5, .15, .8, 's'), (6, .15, .9, 's'), (5, .15, .8, 's'), (4, .95, .9, 's')], shake=5.0, gap=.05),
    dict(base=109.0, notes=[(5, .13, .8, ''), (5, .13, .85, ''), (5, .13, .9, ''), (5, .30, .95, ''), (6, .85, 1., 's'), (5, .16, .7, 's')], shake=6.2, gap=.04),
    dict(base=115.5, notes=[(3, .30, .7, ''), (4, .22, .85, 's'), (5, .22, .95, 's'), (6, .55, 1., 's'), (7, .14, .9, 's'), (6, .60, .9, 's')], shake=5.4, gap=.05),
]


def slow(g, n, hz): k = int(n / R * hz) + 3; return np.interp(np.arange(n) / R * hz, np.arange(k), g.standard_normal(k))


def blow(call, seed):
    g = np.random.default_rng(seed); parts = call['notes']; total = sum(p[1] for p in parts) + call['gap'] * len(parts) + .25; n = int(total * R); t = np.arange(n) / R
    f = np.zeros(n); a = np.zeros(n); at = .01; last = None
    for k, (num, secs, hard, how) in enumerate(parts):
        i, j = int(at * R), int((at + secs) * R); u = (np.arange(i, n) - i) / R; want = call['base'] * num * 2 ** (g.normal(0, 7) / 1200)
        if how == 's' and last: f[i:] = last + (want - last) * sm(u / .055)           # the lips slide over to the next natural note
        else: f[i:] = want * (1 - .055 * np.exp(-u / .028))                            # tongued: from a little below
        end = k == len(parts) - 1; more = parts[k + 1][3] if not end else ''
        up = 1 if how == 's' else sm(u / .022) * (1 + .35 * np.exp(-u / .05)); down = 1 if more == 's' else 1 - sm((u - secs + (.16 if end else .02)) / (.20 if end else .04))
        a[i:] = np.where(np.arange(i, n) < n, hard * up * down, 0); last = want; at += secs + (0 if more == 's' else call['gap'])
        if end: f[i:] *= 1 - .10 * sm((u - secs + .20) / .26)                             # and falls at the end, as the breath goes
    long = sm((np.convolve(a, np.ones(9000) / 9000, 'same') - .55) / .3); f *= 1 + .0045 * long * np.sin(2 * np.pi * call['shake'] * t + g.uniform(0, 6)) + .0022 * slow(g, n, 9)
    a = np.maximum(0, sosfiltfilt(butter(1, 45, fs=R, output='sos'), a)) * (1 + .06 * slow(g, n, 22) + .05 * long * np.sin(2 * np.pi * call['shake'] * t))
    late = np.maximum(0, sosfilt(butter(1, 14, fs=R, output='sos'), a)); ph = 2 * np.pi * np.cumsum(f) / R; x = np.zeros(n)
    for h in range(1, 15):  # how strong each overtone is: the air column likes some regions more than others; the higher, the more breath it needs
        fh = f * h; body = .55 + 1.0 * np.exp(-((fh - 900) / 420) ** 2) + .8 * np.exp(-((fh - 1900) / 600) ** 2) + .35 * np.exp(-((fh - 3000) / 600) ** 2)
        x += np.sin(h * ph + g.uniform(0, 6)) * body * np.exp(-(h - 1) * .62 * (1.55 - np.minimum(late, 1.1))) * a * np.where(fh < 9000, 1, 0) * (.75 if h == 1 else 1)
    air = filt(filt(g.standard_normal(n), 'highpass', 900), 'lowpass', 3600) * (.035 * a + .02 * np.abs(np.gradient(a)) * R / 60)
    x = np.tanh(1.5 * x / np.abs(x).max()) + air; return x / np.abs(x).max()


def far(x):  # dry and far: the air swallows the highest, the ground the lowest; one faint answer
    o = np.r_[x, np.zeros(int(.9 * R))]; o = filt(filt(o, 'lowpass', 2700, 1), 'highpass', 230, 1); d = filt(filt(o, 'lowpass', 1100), 'highpass', 320); k = int(.46 * R); q = o.copy(); q[k:] += .10 * d[:-k]; q[int(.021 * R):] += .10 * d[:-int(.021 * R)]
    q[-int(.3 * R):] *= np.linspace(1, 0, int(.3 * R)) ** 2; return q


def make(wav=None):
    for k, c in enumerate(CALLS):
        x = far(blow(c, 1673 + k)); x = x / np.abs(x).max() * .6; raw = x.astype('<f4').tobytes(); src = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-']
        subprocess.run(src + ['-c:a', 'libmp3lame', '-b:a', '96k', '-map_metadata', '-1', f'{OUT}/tutari_{k + 1}.mp3'], input=raw, check=True)
        if wav: subprocess.run(src + [f'{wav}/tutari_{k + 1}.wav'], input=raw, check=True)


if __name__ == '__main__':
    import sys
    from install import measure
    make(sys.argv[1] if len(sys.argv) > 1 else None); print('  tutari:', [measure(f'{OUT}/tutari_{k}.mp3') for k in (1, 2, 3, 4)], ',')
