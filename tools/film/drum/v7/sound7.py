"""The sound of version 7, the long trailer: the drums drive from the first second, every cut has its stroke, silence only before the wall.   Instruments and tools are those of version 6.
    python3 tools/film/drum/v7/sound7.py <folder with the voices (voices.py)> <folder for the stems> commander fighter ...      -> music.wav effects.wav voice.wav mix.wav (48000 stereo)
f = picture of the film (24 a second); b = beat, 12 pictures, beat 0 on picture 42. The trumpet of the elephant: ../v6/elephant-cc0.ogg (Wikimedia Commons, CC0)."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfiltfilt
from scipy.ndimage import minimum_filter1d, uniform_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../../..'); sys.path[:0] = [HERE, ROOT + '/tools/music']
from cut7 import *
from compose import Song, SA, _, SR as MR
F0 = 42; beat = lambda f: (f - F0) / 12
SR = 48000; N = END * SR // 24; VO, OUT = sys.argv[1:3]; VOICES = sys.argv[3:]
# ------------------------------------------------------------------ music
Z = F0 / 12
s = Song('plain', .5, END // 12 + 1, 30, .34); s.drum = .85
_p = s.put; s.put = lambda x, b, *a, **k: _p(x, b + Z, *a, **k); _v = s.voices; s.voices = lambda x, b, *a, **k: _v(x, b + Z, *a, **k)
def nagara(v=1., deep=1.):      # the great kettle drum of the film
    n = int(3.6 * MR); t = np.arange(n) / MR; f = 50 / deep
    x = sum(g * np.sin(2 * np.pi * np.cumsum(f * r * (1 + .32 * np.exp(-t * 16))) / MR + i) * np.exp(-t * d) for i, (r, g, d) in enumerate(((1, 1, 1.7), (1.51, .62, 2.6), (1.99, .42, 3.4), (2.44, .28, 4.5), (2.9, .2, 6), (4.1, .10, 9))))
    z = s.r.normal(0, 1, n); z = np.convolve(z, np.ones(9) / 9, 'same') * np.exp(-t * 55) * 1.5; x = x * (1 - np.exp(-t * 900)) + z; x[-4000:] *= np.linspace(1, 0, 4000); return x * v * .8
def stroke(b, v=1., bell=0.):
    s.put(nagara(v), b, 1., -.04, 1.5, 0); s.put(nagara(.35 * v, .66), b, 1., .2, 1.2, 0)
    if bell: s.put(s.tala(), b, bell, .3, 1.3, 0)
def bed(a, b, f, v, up=2., down=2.5):   # bowed low strings
    n = int((b - a) * .5 * MR); t = np.arange(n) / MR; x = np.zeros(n)
    for det in (-.0021, 0, .0024):
        ph = 2 * np.pi * np.cumsum(f * (1 + det) * (1 + .0016 * np.sin(2 * np.pi * (4.3 + det * 200) * t))) / MR; x += sum(np.sin(k * ph + k * k + det * 900) / k ** 1.25 * np.exp(-((k * f) / 1500) ** 2) for k in range(1, 22))
    s.put(x * np.clip(t / up, 0, 1) ** 1.3 * np.clip((t[-1] - t) / down, 0, 1) ** 1.3 * .12, a, v, 0., 1.3, 0)
def ost(a, b, text, v0, v1, oct_=.5, step=.25):   # short bow strokes that drive
    P = text.split(); k = 0; q = a
    while q < b - 1e-6:
        w = P[k % len(P)]
        if w != '.':
            f = s.hz(int(w), SA * oct_); n = int(.21 * MR); t = np.arange(n) / MR; x = sum(np.sin(2 * np.pi * h * f * t + h) / h ** 1.1 * np.exp(-((h * f) / 2300) ** 2) for h in range(1, 20)); x *= (1 - np.exp(-t * 180)) * np.exp(-t * 9) * np.clip((n - np.arange(n)) / 700, 0, 1)
            s.put(x * .22, q, (v0 + (v1 - v0) * (q - a) / (b - a)) * (1.3 if k % 4 == 0 else .9), -.25 if k % 2 else .2, .8, .003)
        k += 1; q += step
def roll(a, b, v0, v1, step=.25):
    K_ = np.arange(a, b - 1e-6, step)
    for k, q in enumerate(K_): s.put(s.war(1.1 if k % 4 else .9), q, v0 + (v1 - v0) * (k / max(1, len(K_) - 1)) ** 1.5, .12 * (-1) ** k, .9)
def heart(bs, v):                       # the heart: two soft strokes, near together
    for b in bs: s.put(s.war(1.25), b, v, -.05, 1.1, .002); s.put(s.war(1.1), b + .5, v * .55, .05, 1.1, .002)
fb = beat                               # picture -> beat
T1 = [(0, 1.5), (2, .5), (4, 3, 'shake'), (3, 1), (2, 1), (3, 1), (4, 2), (6, 1.5), (4, .5), (3, 1), (2, 1), (0, 3, 'glide')]      # the tune of the drum
BIG = [(0, 1), (2, .5), (3, .5), (4, 3), (6, 1), (4, 1), (3, .5), (2, .5), (3, 1), (4, 2)]
RIDE = '0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'

def far(b, v): x = nagara(v, 1.15); F = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / MR); s.put(np.fft.irfft(F / (1 + (q / 170) ** 2), len(x)), b, .6, .05, 3.2, 0)      # the same drum, a valley away

def boom(b, v=1., f0=30.):      # the floor falls: a deep sine that sinks
    n = int(2.2 * MR); t = np.arange(n) / MR; x = np.sin(2 * np.pi * np.cumsum(f0 + 46 * np.exp(-t * 7)) / MR) * np.exp(-t * 2.1) * np.clip(t / .003, 0, 1); x = np.tanh(1.8 * x); x[-3000:] *= np.linspace(1, 0, 3000); s.put(x * v * .9, b, 1., 0, .25, 0)
def growl(b, L, deg=0, v=.5):      # the low brass of a battle, torn at the edge; it opens and closes
    n = int(L * .5 * MR); t = np.arange(n) / MR; f = s.hz(deg, SA / 4); x = np.zeros(n); o = np.clip(t / .05, 0, 1) * np.exp(-t * 1.1)
    for det in (-.004, 0, .005):
        for h in range(1, 26): x += np.sin(2 * np.pi * f * (1 + det) * h * t + h * h + det * 700) / h ** .75 * np.exp(-(h * f / (260 + 1900 * o)) ** 2)
    x = np.tanh(x * 1.3) * np.clip(t / .02, 0, 1) * np.clip((t[-1] - t) / .18, 0, 1) * np.exp(-t * .55); s.put(x * .42 * v, b, 1., -.12, 1., 0); s.put(x * .42 * v, b + .02, .8, .2, 1.1, 0)
def rise(a, b, v):      # air and a tone that climb to a cut and stop there
    n = int((b - a) * .5 * MR); t = np.arange(n) / MR; u = t / t[-1]; z = s.r.normal(0, 1, n); z = np.diff(z, prepend=0); y = np.sin(2 * np.pi * np.cumsum(SA / 2 * 2 ** (2 * u ** 1.6)) / MR) * .35 + np.sin(2 * np.pi * np.cumsum(SA * .75 * 2 ** (2 * u ** 1.6)) / MR) * .25; x = (z * .22 + y) * u ** 2.4 * np.clip((1 - u) * n / 400, 0, 1); s.put(x * v, a, 1., 0, .4, 0)
def drive(a, b, v0, v1, kind=0):      # the war drums that do not let go: sixteenths, the heavy ones in front
    P = ([1, .28, .42, .30, .85, .28, .62, .34], [1, .34, .55, .9, .4, .55, .95, .5], [1, .5, .8, .5, .95, .55, .85, .7])[kind]; k = 0; q = a
    while q < b - 1e-6:
        v = (v0 + (v1 - v0) * (q - a) / (b - a)) * P[k % 8]; s.put(s.war(1.28 if P[k % 8] > .8 else 1.0 if k % 2 else .88), q + s.r.normal(0, .004), v, .28 * (-1) ** k, .6, .002); k += 1; q += .25
def shout(b, v=1.):      # many throats, short: HA
    for f, n in ((SA, 9), (SA * .75, 6), (SA * 1.5, 5)): s.voices(s.choir(f, .42, 'men', 'a', n, .03), b, v * (.5 if f == SA else .34))
# --- a blow on the wall in the first second; a second one; nothing
boom(fb(0), .55); rise(fb(2), fb(42), .30); stroke(fb(20), 1.35, .2); boom(fb(20), .8); stroke(0, 1.75, .5); boom(0, 1.1); growl(0, 1., 0, .5)
# --- the drummer in the night: one drum and a heart
bed(1.2, 9, SA / 4, .40, 1., .3); far(fb(54), 1.2); heart((2, 3.5), .40); rise(3, 5.1, .22); stroke(fb(102), 1.75, .5); boom(fb(102), 1.0); heart((6.5, 7.25), .5); roll(7, 9, .15, .9, .125); rise(6.5, 9, .35)
# --- the gate, the city: the tune comes in on a beat that already runs
B_ = fb(150); stroke(B_, 1.5, .9); boom(B_, .8); bed(B_, 18.4, SA / 4, .5, .1, .3); bed(B_, 18.4, SA / 2, .40, .2, .3); drive(B_, 18.5, .26, .46, 0); s.beats('D.tTN.tT D.D.NtTt', B_, 18.5, .62, .3); ost(B_, 18.5, '0 . 0 2 0 . 3 2', .50, .80); s.sing([(0, 1), (2, .5), (4, 2.3, 'shake'), (3, .5), (2, .5), (3, .6)], B_ + .25, .42, .14); s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 .', B_, .24, dur=2.)
stroke(fb(216), 1.3, .9); s.blow([(0, 2), (4, 2)], fb(216), .32); s.sing([(4, 1.3, 'kan'), (6, .5), (7, 1.9, 'shake')], fb(216) + .2, .44, .2); shout(fb(216), .5); roll(17, 18.5, .2, .9)
# --- the call from the wall, riders, the other army
B_ = fb(264); stroke(B_, 1.5, .5); boom(B_, .8); bed(B_, 33.4, SA / 4, .55, .2, .3); s.put(s.horn(SA, 2.3, .22, .35), B_ + .1, .80, -.1, 2.6, 0); heart((20, 21), .5); drive(21.5, 23.5, .15, .5, 0); rise(20.5, 23.5, .40)
B_ = fb(324); stroke(B_, 1.45, .4); boom(B_, .7); drive(B_, 33.5, .50, .66, 1); ost(B_, 30, '0 0 0 1 0 0 2 1', .8, 1.1); stroke(fb(354), 1.6, .9); boom(fb(354), .9); growl(fb(354), 1.6, 1, .45)
stroke(fb(366), 1.4, .2); growl(fb(366), 3., 1, .85); s.put(s.horn(SA * .5 * 16 / 15, 1.4, .3, .25), fb(366), .5, .2, 2., 0)
for f in (402, 414): stroke(fb(f), 1.55, .5); boom(fb(f), .8); shout(fb(f), .8)
growl(fb(414), 2., 0, .6); roll(32, 33.5, .3, 1., .125)
# --- morning: breath, then the map; everything under it keeps running
B_ = fb(444); stroke(B_, 1.3, .9); bed(B_, 38.5, SA / 4, .5, .3, .3); bed(B_, 38.5, SA / 2, .46, .4, .3); bed(B_, 38.5, SA * .75, .26, .6, .3); s.blow([(0, 1.5), (4, 3)], B_, .36); s.sing([(4, 1.2, 'kan'), (3, .5), (2, .5), (4, 1.5, 'shake')], B_ + .4, .40, .1); drive(B_ + 2, 38.5, .18, .5, 0); rise(36, 38.5, .35)
B_ = fb(504); stroke(B_, 1.5, .8); boom(B_, .8); bed(B_, 45.4, SA / 4, .6, .1, .2); drive(B_, 45.5, .46, .72, 1); ost(B_, 45.5, '0 0 0 1 0 0 3 2 0 0 0 4 3 2 1 2', .75, 1.15); ost(42, 45.5, RIDE, .3, .6, 1); s.beats('D...N.t.D.D.N.t.', B_, 45.5, .5, .6)
for f in (516, 552): stroke(fb(f), 1.25, .5)
s.blow([(0, 1.5), (1, 1.5), (2, .5)], 42, .38); roll(43.5, 45.5, .2, 1.1, .125); rise(42.5, 45.5, .55)
# --- war
B_ = fb(588); stroke(B_, 1.85, 1.1); boom(B_, 1.1); growl(B_, 2.5, 0, .9); bed(B_, 65.4, SA / 4, .7, .05, .2); drive(B_, 62.5, .72, .86, 1); ost(B_, 62.5, RIDE, 1.15, 1.3); ost(B_, 62.5, RIDE, .55, .75, 1); s.beats('X.tTN.tT D.D.NtTt', B_, 62.5, .85, .2); s.blow(BIG[:5], B_, .50); s.follow(BIG[:5], B_, .32, busy=False)
for f, v in ((612, 1.1), (630, 1.5), (654, 1.6), (666, 1.7), (690, 1.2), (712, 1.5), (732, 1.5), (750, 1.1), (768, 1.3), (774, 1.2), (780, 1.35), (786, 1.3), (792, 1.7), (804, 1.8)): stroke(fb(f), v, .4)
for f in (630, 666, 712, 734, 804): boom(fb(f), .85)
for f in (654, 666, 792, 804): shout(fb(f), .9)
growl(fb(666), 2., 1, .8); growl(fb(732), 3., 0, .8); growl(fb(804), 2., 1, .9); s.blow([(4, 1), (3, 1), (1, 1)], fb(630), .44); s.blow([(0, 1), (1, 1), (2, 1), (4, 1)], fb(732), .48); drive(62.5, 65.5, .7, 1.0, 2); roll(64.5, 65.5, .5, 1.2, .125)
# --- six strokes, always nearer; the brass climbs; then the run up to the wall
E6 = HIT + [984]
for k in range(6):
    a, b = fb(E6[k]), fb(E6[k + 1]); stroke(a, 1.7 + .07 * k, .7); boom(a, .95 + .04 * k); shout(a, .8 + .09 * k); growl(a, b - a, (0, 1, 2, 3, 4, 6)[k], .62 + .07 * k); drive(a + .5, b, .30 + .09 * k, .46 + .11 * k, (0, 0, 1, 1, 2, 2)[k]); bed(a, b, s.hz((0, 1, 2, 3, 4, 6)[k], SA / 2), .30 + .05 * k, .1, .05)
    for d, v in (((0, .34), (4, .24)), ((1, .36), (4, .26)), ((2, .38), (6, .28)), ((3, .40), (7, .31)), ((4, .42), (8, .34)), ((6, .46), (10, .38)))[k]: s.blow([(d, max(.9, (b - a) * .95))], a, v)
bed(fb(828), 78.5, SA / 4, .6, .1, .1); ost(fb(900), 78.5, '0', .4, 1.2, .5)
B_ = fb(984); stroke(B_, 1.5, .3); boom(B_, .7); roll(B_, 80.45, .35, 1.25, .125); rise(74, 80.45, .85); bed(B_, 80.45, SA / 2 * 16 / 15, .5, .5, .03)
# --- the wall
W3 = fb(1026); stroke(W3, 2.1, 1.4); s.put(s.war(1.35), W3, 1.3, .1, 1.4, 0); s.put(nagara(.95, 1.25), W3, 1., 0, 1.4, 0); boom(W3, 1.4, 27.); growl(W3, 6., 0, 1.); bed(W3, 89.9, SA / 4, .85, .05, .3); bed(W3, 89.9, SA / 2, .45, .1, .3)
for d, v in ((0, .50), (4, .40), (7, .34)): s.blow([(d, 5.)], W3, v)
s.voices(s.choir(SA, 2.9, 'men', 'a', 8, .1), W3, .55); s.voices(s.choir(SA * 1.5, 2.9, 'men', 'a', 6, .1), W3, .36); stroke(fb(1050), 1.5, .5); drive(fb(1050), 90, .70, .85, 1); ost(fb(1050), 90, RIDE, 1., 1.2)
# --- flag, drum, land, name: the whole band, the tune as large as it can be
V = fb(1082); s.blow([(4, 1), (6, 1), (7, 1.6)], V, .46); stroke(V, 1.3, 1.); stroke(90, 1.8, 1.1); boom(90, 1.); shout(90, 1.1); roll(92, 93, .5, 1.2, .125)
V = 93; stroke(V, 2., 1.4); boom(V, 1.2); bed(V, 106, SA / 4, .72, .05, 1.5); bed(V, 104, SA / 2, .5, .1, 1.); bed(V, 104, SA * .75, .32, .2, 1.)
s.blow(BIG, V, .50); s.follow(BIG, V, .40, busy=False); s.sing(BIG, V, .34, .15); s.blow([(4, 3), (4, 3), (4, 3)], V + .05, .22); s.voices(s.choir(SA, 4.6, 'men', 'a', 8, .12), V, .44); s.voices(s.choir(SA * 1.5, 4.6, 'men', 'a', 6, .12), V, .28); drive(V, 103.5, .74, .9, 1); ost(V, 103.5, RIDE, 1., 1.2); s.beats('X.tTN.tT D.D.NtTt', V, 103.5, .8, .1); stroke(fb(1194), 1.8, 1.2); boom(fb(1194), 1.); shout(fb(1194), 1.); stroke(fb(1242), 1.5, .8); roll(102, 104, .3, 1.1, .125); rise(101, 104, .5)
# --- the last card; one dry stroke
for f, v in ((1290, 1.8), (1302, 1.5)): stroke(fb(f), v, .8); boom(fb(f), .9)
growl(fb(1290), 4., 0, .8); s.blow([(0, 3.5), ], fb(1290), .4); s.blow([(4, 3.5)], fb(1290), .3); drive(fb(1302), fb(1344), .5, .2, 0); stroke(fb(1350), 1.9, .3); boom(fb(1350), 1.1)
m = s.finish()[:, :END * MR // 24]; m = np.stack([resample_poly(c, 3, 2) for c in m]); m = np.pad(m, ((0, 0), (0, max(0, N - m.shape[1]))))[:, :N]
# ------------------------------------------------------------------ effects, each at its picture
def rd(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/assets/sound/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
fx = np.zeros((2, N)); r = np.random.default_rng(4)
def add(x, i, pan):
    j = max(0, -i); i = max(0, i); q = min(len(x) - j, N - i); a = (pan + 1) * np.pi / 4; fx[0, i:i + q] += x[j:j + q] * np.cos(a); fx[1, i:i + q] += x[j:j + q] * np.sin(a)
def lay(n, f, db, pan=0., rate=1., early=0.):     # early: seconds in the recording before its blow
    x = rd(n); x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x); x = x / np.abs(x).max() * 10 ** (db / 20); k = min(60, len(x) // 4); x[:k] *= np.linspace(0, 1, k); x[-900:] *= np.linspace(1, 0, 900); add(x, int((f / 24 - early / rate) * SR), pan)
def air(n, f0, f1, db, pan=0., up=.6, down=.6, skip=1., level=None):   # a place that is heard as long as it is seen; db: its mean loudness
    L = int((f1 - f0) / 24 * SR); x = rd(n)[int(skip * SR):][:L]; x = x / x.std() * 10 ** (db / 20); t = np.arange(len(x)) / SR; x = x * np.clip(t / up, 0, 1) * np.clip((t[-1] - t) / down, 0, 1)
    if level: x = x * np.interp(t * 24 + f0, *zip(*level))
    add(x, int(f0 / 24 * SR), pan)
def rush(f, up, down, db, p0, p1, lo, hi, seed):  # the air of a change
    n = int((up + down) * SR); t = np.arange(n) / SR; v = np.where(t < up, (t / up) ** 2.6, np.exp(-(t - up) / (down * .3))) * np.minimum(1, (up + down - t) / .12); W_ = np.fft.rfft(np.random.default_rng(seed).normal(0, 1, n)); q = np.fft.rfftfreq(n, 1 / SR)
    band = lambda a, b: np.fft.irfft(W_ * (q / (q + a)) ** 2 / (1 + (q / b) ** 2) / np.sqrt(1 + q / 300), n); d, h = band(lo, lo * 5), band(hi * .4, hi); x = (d / d.std() * (1 - .6 * v) + h / h.std() * .6 * v) * v; x = x / np.abs(x).max() * 10 ** (db / 20)
    i = int((f / 24 - up) * SR); pan = (p0 + (p1 - p0) * t / t[-1] + 1) * np.pi / 4; q = min(n, N - i); fx[0, i:i + q] += (x * np.cos(pan))[:q]; fx[1, i:i + q] += (x * np.sin(pan))[:q]
def blow(f, db, big):      # a war elephant against stone
    lay('new/ballstone_1', f, db, -.1, .72); lay('new/ballstone_2', f + .5, db - 3, .2, .62); lay('new/ram_1', f, db - 1, 0, .6)
    lay('new/collapse_2', f + 1, db - (4 if big else 13), .15, .85 if big else 1.)
def sand(f, db, seed, L=.9):      # grains that fly up and fall back on the skin
    n = int(L * SR); q = np.random.default_rng(seed); t = np.arange(n) / SR; x = q.normal(0, 1, n) * (np.exp(-t * 26) + .30 * np.exp(-((t - .22) / .13) ** 2)) ; k = (q.random(n) < .010) * q.normal(0, 1, n) * 9 * np.exp(-((t - .35) / .22) ** 2); x = sosfiltfilt(butter(2, [1900, 11000], 'band', fs=SR, output='sos'), x + k); x = x / np.abs(x).max() * 10 ** (db / 20); add(x, int(f / 24 * SR), q.uniform(-.25, .25))
def trumpet(f, db, pan, rate, low=150):      # a real elephant
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', HERE + '/../v6/elephant-cc0.ogg', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float)[int(.155 * SR):]; x = sosfiltfilt(butter(3, [low, 7200], 'band', fs=SR, output='sos'), x); x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x); x[:600] *= np.linspace(0, 1, 600); x[-9000:] *= np.linspace(1, 0, 9000) ** 1.5; x = x / np.abs(x).max() * 10 ** (db / 20); add(x, int(f / 24 * SR), pan)

air('wind_1', 0, 42, -27, -.2, .05, .02, 1); blow(20.7, -5, 0); blow(42, -1, 0); lay('new/pick_2', 20.5, -12, .1, .55); lay('pickiron_1', 42, -14, -.1, .6)
air('crickets_1', 56, 150, -42, .4, .6, .3, 3); air('wind_2', 56, 150, -33, -.3, .6, .3, 8); sand(102, -11, 2, 1.1)
lay('gate_open_1', 160, -11, 0, .62); lay('new/gate_open_1', 160, -10, .05, .7); lay('creak_1', 168, -18, -.2, .7); rush(180, .7, .9, -17, -.3, .3, 160, 4200, 7); air('market_1', 184, 264, -32, .1, .8, .3, 4); lay('parakeet_1', 196, -30, .6)
for k, f in enumerate((220, 237, 255)): lay(f'new/tread_{k + 1}', f, -12, .05, .7)
trumpet(238, -14, .3, 1.); lay('new/clothfall_1', 222, -25, -.3)
air('night_forest_1', 264, 324, -42, -.3, .1, .2, 2); air('fire_1', 264, 324, -28, .35, .1, .1, 6)
air('rain_gust_1', 324, 402, -24, -.35, .05, .1, 6); air('rain_patter_1', 324, 402, -26, .35, .05, .1, 6); r2 = np.random.default_rng(32)
for k, f in enumerate((324, 332, 340, 348, 356)): lay(f'new/gallop_{k % 5 + 1}', f, -10, .3 * (-1) ** k, 1.05)
lay('thunder_near_2', 354, -2, .2, 1., .24); lay('thunder_1', 355, -9, .0, 1., .42); lay('thunder_near_1', 373, -4, .25, .9, .1); lay('thunder_3', 390, -12, -.2, .9); lay('new/horse_neigh_2', 334, -19, -.3)
for k, u in enumerate(np.arange(366, 402, 6)): lay(f'new/march_{k % 4 + 1}', u, -13 - r2.uniform(0, 3), r2.uniform(-.6, .6), r2.uniform(.66, .78))
lay('new/charge_2', 380, -15, .2, .9); air('wind_1', 444, 510, -34, .2, .3, .5, 3)
for k, u in enumerate(np.arange(450, 504, 12)): lay(f'new/march_{k % 4 + 1}', u, -17, r2.uniform(-.8, .8), r2.uniform(.75, .9))
rush(504, .5, .5, -20, -.3, .3, 200, 5200, 8); lay('new/clothfall_3', 506, -19, -.2, .8)
for k, f in enumerate((516, 552, 560, 574)): lay(f'new/place_{k + 1}', f, -12, (-.3, .2, .0, -.1)[k], .72)
trumpet(590, -5, -.2, .88); trumpet(592, -17, .6, .82)
for k, f in enumerate((590, 604)): lay(f'new/tread_{k + 1}', f, -8, .1, .65)
for k, f in enumerate((630, 637, 644, 651, 768, 772)): lay(f'new/gallop_{k % 4 + 1}', f, -7, .3 * (-1) ** k, 1.05)
lay('new/charge_1', 630, -9, .2, 1.); lay('new/horse_neigh_1', 634, -18, -.3); lay('click_1', 696, -12, .2, .8); lay('new/matchlock_1', 704, -24, .2, 1.6); sand(654, -12, 3); sand(792, -12, 4)
for k in range(30): lay(f'new/matchlock_{k % 5 + 1}', 711.6 + 7 * (k / 29) ** 1.4 + r.normal(0, .2), -9 - r.uniform(0, 7), r.uniform(-.4, 1), r.uniform(.95, 1.25))
for k in range(36): lay(f'new/matchlock_{k % 5 + 1}', 733.9 + abs(r.normal(0, 1.9)), -8 - r.uniform(0, 7), r.uniform(-.9, .9), r.uniform(.92, 1.25))
for k in range(4): lay(f'new/volley_{k + 1}', 734 + 1.5 * k, -11, (-.6, .6, 0, .3)[k], 1.1)
lay('new/cannon_1', 712, -7, .3, .9); lay('new/cannon_1', 734, -7, 0, .8); lay('new/cannon_1', 786, -6, 0, .9); air('new/battle_1', 600, 828, -24, 0, .6, .2, 5); lay('new/charge_1', 738, -9, .2, 1.); lay('new/charge_3', 744, -10, -.3, 1.)
for k, f in enumerate((752, 756, 760, 764, 775, 778)): lay(f'new/sword_{k % 4 + 1}', f, -12 - k % 2, .3 * (-1) ** k, 1.)
trumpet(780, -11, .2, .95); lay('new/shield_1', 758, -12, -.2, .9)
for k, h in enumerate(HIT): sand(h, -10 + .5 * k, 20 + k, .8); lay(f'new/shield_{k % 2 + 1}', h, -13, .2 * (-1) ** k, .6)
lay('new/charge_4', 990, -18, -.5, 1.)
n = int(.74 * SR); t = np.arange(n) / SR; g_ = np.random.default_rng(9).normal(0, 1, n); g_ = sosfiltfilt(butter(2, [90, 900], 'band', fs=SR, output='sos'), g_) * (.45 + .55 * np.abs(np.sin(2 * np.pi * (9 * t + 8 * t * t)))) * np.clip(t / .05, 0, 1); g_ = g_ / np.abs(g_).max() * 10 ** (-13 / 20); g_[-400:] *= np.linspace(1, 0, 400); add(g_, int(1008 / 24 * SR), 0); rush(1026, .7, .05, -11, 0, 0, 900, 9000, 11)      # only the stone that grinds
blow(1026, 1, 1); lay('new/collapse_1', 1026.6, 0, -.3, .75, .08); lay('new/collapse_3', 1033, -3, .35, .8); lay('collapse_1', 1030, -6, 0, .8); lay('new/collapse_4', 1050, -8, -.2, .9); lay('elephant_rumble_3', 1040, -7, 0, .85); trumpet(1044, -2, .05, .84); trumpet(1046, -13, -.6, .80)
lay('new/charge_1', 1056, -10, .3, .95); lay('new/charge_3', 1068, -11, -.3, .95); lay('new/clothfall_2', 1083, -10, .15, 1.25); lay('new/clothfall_1', 1095, -14, .1, 1.1); sand(1122, -10, 30); air('wind_2', 1076, 1290, -31, -.3, .3, .5, 1)
for k, u in enumerate(np.arange(1158, 1284, 12)): lay(f'new/march_{k % 4 + 1}', u, -15, r2.uniform(-.7, .7), r2.uniform(.75, .9))
lay('new/charge_2', 1160, -12, .3, 1.); lay('new/charge_1', 1176, -14, -.4, .9); sand(1351, -10, 40, 1.1)
n = N; FN = 1 << int(np.ceil(np.log2(2 * n))); t = np.arange(int(2.2 * SR)) / SR      # the open land answers
for c in range(2):
    ir = r.normal(0, 1, len(t)) * np.exp(-t * 3.); q = np.fft.rfftfreq(FN, 1 / SR); h = np.fft.rfft(ir, FN) / (1 + (q / 1800) ** 2) * (q / (q + 120)); h /= np.sqrt((np.fft.irfft(h, FN) ** 2).sum()); fx[c] += .45 * np.fft.irfft(np.fft.rfft(fx[c], FN) * h, FN)[:n]
# ------------------------------------------------------------------ the silences, and the end
T = np.arange(N) / SR * 24
m *= np.interp(T, [0, 42, 56, 100, 102, 150, 264, 324, 402, 444, 504, 588, 828, 984, 1007, 1026, 1158, 1290, 1350], [1.0, 1.0, .5, .5, .95, .74, .74, .88, 1.0, .58, .80, 1.12, 1.05, 1.1, 1.15, 1.25, 1.2, 1.05, 1.15])
fx *= np.interp(T, [0, 54, 264, 324, 444, 588, 828, 984, 1026, 1090, 1290], [1, .8, .85, .9, .7, .95, .8, 1, 1.15, .8, .8])
bq = lambda x, lo, hi, g: x + g * sosfiltfilt(butter(1, [lo, hi], 'band', fs=SR, output='sos'), x)
m = bq(m, 24, 60, -.42); m = bq(m, 250, 5200, 1.15); m = bq(m, 2200, 9000, .8); m = np.tanh(m / 2.2) * 2.2      # a small loudspeaker must hear the drums too
gate = np.interp(T, [0, 42, 47, 51, 54, 55, 1390, 1397, 1398], [1, 1, .7, 0, 0, 1, .6, 0, 0]); quiet = np.interp(T, [0, 1006.8, 1008, 1025.9, 1026], [1, 1, 0, 0, 1]); ring = np.interp(T, [0, 1330, 1349, 1349.6, 1350], [1, 1, .25, .05, 1]); m = m * gate * quiet * ring; fx = fx * gate * np.interp(T, [0, 1007.4, 1008, 1008.4, END], [1, 1, .5, 1, 1])
# before the words of the night the drum leaves room
print('highest: music %.2f at %.2f s, effects %.2f at %.2f s' % (np.abs(m).max(), np.abs(m).max(0).argmax() / SR, np.abs(fx).max(), np.abs(fx).max(0).argmax() / SR)); print('99.9 %%: %.3f %.3f' % (np.percentile(np.abs(m), 99.9), np.percentile(np.abs(fx), 99.9)))
# ------------------------------------------------------------------ the voice: the same music for every narrator
M0, FX0 = m, fx
for NAME in VOICES:
    m, fx, VOI, OUTD = M0 + 0, FX0 + 0, VO + '/' + NAME, OUT + '/' + NAME; os.makedirs(OUTD, exist_ok=True); print('=====', NAME)
    B = json.load(open(VOI + '/lines.json')); vo = np.zeros(N); where = []
    for k, f in SAY:
        y = wavfile.read(f'{VOI}/{k:02d}.wav')[1] / 32768.; i = int((f / 24 - 0) * SR); j = max(0, -i); y = y[j:]; i += j; y = y[:N - i]; vo[i:i + len(y)] += y ; where.append((B[k]['text'], f, f + (B[k]['sec']) * 24)); print('%-44s %6.2f s to %6.2f s' % (B[k]['text'], f / 24, where[-1][2] / 24))
    for a, b in zip(where, where[1:]): assert a[2] < b[1] - .5, ('two lines meet', a, b)
    # ------------------------------------------------------------------ together
    ec = np.zeros(N)      # a short answer of the field behind the voice
    for dl, g in ((.083, .22), (.171, .13), (.29, .07)): q = int(dl * SR); ec[q:] += sosfiltfilt(butter(1, [300, 3000], 'band', fs=SR, output='sos'), vo)[:-q] * g
    ref = np.percentile(np.abs(m), 99.9); m = m / ref * .60; fx = fx * .66; vo = np.stack([vo + ec, vo + np.roll(ec, int(.011 * SR))]) * .78
    env = np.zeros(N)
    for w, a, b in where: env = np.maximum(env, np.interp(T, [a - 7, a - 1, b, b + 9], [0, 1, 1, 0]))
    env = uniform_filter1d(env, int(.12 * SR)); dip = np.zeros(N)
    bp = butter(2, [200, 4000], 'band', fs=SR, output='sos'); pw = lambda q, a, b: 10 * np.log10((sosfiltfilt(bp, q.mean(0))[int(a / 24 * SR):int(b / 24 * SR)] ** 2).mean() + 1e-12)
    lv = np.ones(N)
    for w, a, b in where: lv[int((a - 1) / 24 * SR):int((b + 9) / 24 * SR)] = 10 ** (float(np.clip(7.5 - (pw(vo, a, b) - pw(m + fx, a, b)), -11, 1)) / 20)
    vo = vo * uniform_filter1d(lv, 400)
    for w, a, b in where: need = float(np.clip(10.5 - (pw(vo, a, b) - pw(m + fx, a, b)), 3., 12.)); dip = np.maximum(dip, need * np.interp(T, [a - 7, a - 1, b, b + 9], [0, 1, 1, 0])); print('under "%s" the rest goes down by %.1f dB' % (w, need))
    dip = uniform_filter1d(dip, int(.12 * SR)); m = m * 10 ** (-dip / 20); fx = fx * 10 ** (-dip / 20)
    def limit(x, top=.80, w=.004):     # looks ahead and counts the peaks between the samples
        pk = np.abs(resample_poly(x, 4, 1, axis=1)).reshape(2, -1, 4).max((0, 2)); g = np.minimum(1, top / np.maximum(pk, 1e-9)); k = int(w * SR); g = minimum_filter1d(g, 2 * k + 1); return uniform_filter1d(g, k)
    x = m + fx + vo; G = float(os.environ.get('GAIN', 1.0)); x, m, fx, vo = (q * G for q in (x, m, fx, vo)); g = limit(x); print('limiter: at most %.1f dB, over 3 dB for %.2f s' % (-20 * np.log10(g.min()), (g < .708).mean() * N / SR))
    def save(n, y): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f'{OUTD}/{n}.wav'], input=y.T.astype('<f4').tobytes(), check=True)
    for n_, y in (('music', m), ('effects', fx), ('voice', vo), ('mix', x)): save(n_, y * g)
    # ------------------------------------------------------------------ what can be measured without ears
    rms = lambda q, a, b: 10 * np.log10((sosfiltfilt(bp, q.mean(0))[int(a / 24 * SR):int(b / 24 * SR)] ** 2).mean() + 1e-12)
    for w, a, b in where: print('voice over music and effects, 200 to 4000 Hz: %.1f dB  (%s)' % (rms(vo * g, a, b) - rms((m + fx) * g, a, b), w))

