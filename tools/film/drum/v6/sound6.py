"""The sound of version 6, "Master Cut": music written note by note, effects that stand on the picture, the old narrator of version 4. Instruments and tools are those of tools/film/drum/v4/sound.py.
    python3 tools/film/drum/v6/sound6.py <folder with the spoken lines (say.py)> <folder for the stems>      -> music.wav effects.wav voice.wav mix.wav (48000 stereo)
f = picture of the film (24 a second); b = beat, 12 pictures, beat 0 on picture 42. The trumpet of the elephant is a real recording: elephant-cc0.ogg (Wikimedia Commons, "Elephant voice - trumpeting.ogg", CC0)."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfiltfilt
from scipy.ndimage import minimum_filter1d, uniform_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../../..'); sys.path[:0] = [HERE, ROOT + '/tools/music']
from cut6 import *
from compose import Song, SA, _, SR as MR
F0 = 42; beat = lambda f: (f - F0) / 12
SR = 48000; N = END * SR // 24; VOI, OUTD = sys.argv[1:3]; os.makedirs(OUTD, exist_ok=True)
# ------------------------------------------------------------------ music
Z = F0 / 12
s = Song('plain', .5, END // 12, 30, .40); s.drum = .85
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
# --- cold open: one low tone, two blows, black
bed(-3.5, .9, SA / 4, .42, .5, .2); stroke(fb(20), .95); stroke(0, 1.35, .35)
# --- the night citadel: almost nothing; one far drum; then the near one
bed(1.2, 15, SA / 4, .46, 2, 1.5); far(fb(58), 1.5); far(fb(90), .9); heart((5.5, 7), .22); stroke(9, 1.2, .3); heart((10.5, 12), .30); stroke(fb(197), .8); stroke(fb(198.6), 1.15, .35); roll(13, 14.5, .08, .5)
# --- empires of gold
stroke(14.5, 1.1, .8); bed(14.5, 25.5, SA / 2, .44, .6, .6); bed(15, 25, SA * .75, .20, 1.5, 1); s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 . 6 . 4 . 0+4 . 7 . 4 .', 14.5, .25, dur=2.6); s.sing([(0, 1), (2, .5), (4, 2.5, 'shake'), (3, .5), (2, .5), (3, 1)], 14.75, .40, .14); s.beats('D.tTN.tT D.D.NtTt', 14.5, 25, .42, .15); s.blow([(0, 2.7), (4, 2.7)], 14.6, .18)
stroke(20, 1.1, .95); s.sing([(4, 1.5, 'kan'), (6, .5), (7, 2.5, 'shake')], 20.25, .46, .2); s.blow([(0, 2.5), (4, 2)], 20, .26); s.voices(s.choir(SA, 2.6, 'men', 'o', 6, .5), 20, .18); [s.put(s.tala(), 20 + q, .22, .25 * (-1) ** q, 1.2, 0) for q in range(4)]; s.harp('7 4 7 11 7 4 7 11', 20, .24, dur=2.4)
# --- the call: a hard stroke, and the conch over the valley
stroke(25, 1.35, .5); bed(25, 42, SA / 4, .50, .3, 2); s.put(s.horn(SA, 2.9, .38, .35), fb(347), .74, -.1, 3.0, 0); s.put(s.horn(SA * 1.5, 2.0, .30, .6), fb(446), .17, .45, 3.4, 0); heart((28, 29.5), .26)
stroke(31.5, 1.2, .5); stroke(32.5, 1.2, .5); ost(33, 36.5, '0 0 0 1', .18, .5); roll(34.5, 36.5, .10, .7)
# --- riders in the storm, the other army
stroke(36.5, 1.15, .4); ost(36.5, 43, '0 0 0 1 0 0 2 1', .60, .95); s.pound(36.5, 42.9, ((0, .9, 1), (.75, .4, 0), (1.5, .6, 1), (2, .7, 1), (2.75, .4, 0), (3.5, .55, 0)), .56); stroke(39, 1.35, .9); s.blow([(0, 1.)], 39, .30)
stroke(40, 1.25, .2); bed(40, 43.2, SA / 2 * 16 / 15, .42, .1, .15); bed(40, 43.2, SA / 4, .5, .1, .2); s.put(s.horn(SA * .5 * 16 / 15, 1.5, .7, .25), 40, .55, .2, 2., 0); s.put(s.horn(SA * .75 * 16 / 15, 1.1, .7, .2), 41.5, .34, -.3, 2., 0)
# --- the same citadel in the sun
stroke(43, 1.0, .9); bed(43, 49, SA / 4, .55, .6, .4); bed(43, 49, SA / 2, .46, .8, .4); bed(43.5, 49, SA * .75, .26, 1., .4); s.blow([(0, 2), (4, 3)], 43, .24); s.sing([(4, 1.25, 'kan'), (3, .5), (2, .5), (4, 1.5, 'shake')], 43.5, .40, .1); s.voices(s.choir(SA, 2.8, 'men', 'o', 6, .6), 43, .20); roll(46.5, 48.5, .08, .55)
# --- the map: strings that do not rest, small drums
stroke(48.5, .95, .7); bed(48.5, 57, SA / 4, .55, .3, .3); ost(48.5, 57, '0 0 0 1 0 0 3 2 0 0 0 4 3 2 1 2', .42, .95); ost(52.5, 57, RIDE, .20, .5, 1); s.beats('D...N.t.D.D.N.t.', 48.5, 57, .46, .5); s.pound(52.5, 57, ((0, .9, 1), (1.5, .5, 0), (2, .7, 1), (3.5, .5, 0)), .55)
for f, v in ((678, .5), (695, .62), (708, .7), (721, .8)): stroke(fb(f), v, .3)
s.blow([(0, 2), (1, 2)], 53, .22); roll(55, 57, .15, .85)
# --- war: every cut denser
bed(57, 76, SA / 4, .66, .2, .3); bed(57, 76, SA * .75 / 2, .24, .5, .3); ost(57, 76, RIDE, 1.05, 1.2); ost(60.5, 76, RIDE, .5, .68, 1); s.pound(57, 64, ((0, 1.1, 1), (1, .55, 0), (2, .85, 1), (3, .6, 0), (3.5, .5, 0)), .92); s.pound(67.5, 76, ((0, 1.1, 1), (.5, .5, 0), (.75, .5, 0), (1, .9, 1), (1.5, .6, 0), (1.75, .6, 0)), .72, 2); s.beats('X...N.t. D...N.t.', 57, 62.5, .8, .2); s.beats('X.tTN.tT D.D.NtTt', 62.5, 76, .92, .1)
s.blow(BIG[:5], 57, .44); s.follow(BIG[:5], 57, .30, busy=False); s.blow([(4, 1), (3, 1), (1, 1)], 67.5, .40); s.blow([(0, 1), (1, 1), (2, .5)], 73.5, .44)
for f, v, c in ((726, 1.3, .8), (750, .8, 0), (768, 1.05, .4), (792, .8, 0), (810, 1.4, .6), (822, 1.45, .9), (852, 1., .3), (876, 1., .3), (900, .8, 0), (912, 1.4, .6), (924, 1.5, .9), (939, .7, 0)): stroke(fb(f), v, c)
# --- the breath before it
stroke(76, .9); bed(76, 80.45, SA / 4, .55, .2, .05); bed(76.5, 80.45, SA / 2 * 16 / 15, .22, 1.5, .05); heart((76.8, 77.3), .36); stroke(fb(976), 1.15, .2); roll(78, 80.45, .08, .62, .125); ost(78, 80.4, '0', .25, .75, .5, .5)
# --- the wall falls
W3 = fb(1020); stroke(W3, 1.8, 1.3); s.put(s.war(1.35), W3, 1.1, .1, 1.4, 0); s.put(nagara(.85, 1.25), W3, 1., 0, 1.4, 0); bed(W3, 87.5, SA / 4, .85, .05, .15); bed(W3, 87.5, SA / 2, .42, .1, .15)
for d, v in ((0, .46), (4, .36), (7, .30)): s.blow([(d, 5.2)], W3, v)
s.voices(s.choir(SA, 2.8, 'men', 'a', 7, .12), W3, .46); s.voices(s.choir(SA * 1.5, 2.8, 'men', 'a', 5, .12), W3, .30); stroke(83.5, 1.0, .3); stroke(85.5, 1.1, .3); ost(83.5, 87.5, RIDE, .6, 1.); roll(86, 87.5, .2, .9, .125)
# --- six strokes, each nearer to the next and heavier; the brass climbs
bed(87.5, fb(1236), SA / 4, .62, .2, .1); HB = [fb(h) for h in HIT] + [fb(1233)]
for k in range(6):
    a, b = HB[k], HB[k + 1]; stroke(a, 1.35 + .09 * k, .55 + .08 * k); s.put(s.war(1.3), a, .7 + .07 * k, .1, 1.3, 0); s.put(nagara(.45 + .06 * k, .66), a, 1., .2, 1.2, 0)
    q = np.linspace(a, b, (4, 4, 4, 4, 8, 8)[k], endpoint=False)[1:]
    for m, u in enumerate(q): s.put(s.war(1.0 if m % 2 else .9), u, (.26 + .07 * k) * (.6 + .5 * (m + 1) / len(q)), .15 * (-1) ** m, .9)
    for d, v in (((0, .30), (4, .20)), ((1, .32), (4, .22)), ((2, .34), (6, .24)), ((3, .36), (7, .27)), ((4, .38), (8, .30)), ((6, .42), (10, .34)))[k]: s.blow([(d, max(.9, (b - a) * .95))], a, v)
    bed(a, b, s.hz((0, 1, 2, 3, 4, 6)[k], SA / 2), .24 + .05 * k, .15, .1)
# --- the banner, the army, the name: the fullest sound of the film
V = 99.25; stroke(V, 1.6, 1.3); bed(V, 118, SA / 4, .70, .1, 3); bed(V, 113, SA / 2, .46, .3, 2); bed(V, 113, SA * .75, .30, .3, 2)
for d, v in ((0, .40), (4, .32), (7, .26)): s.blow([(d, 4.5)], V, v)
s.blow([(4, 1), (6, 1), (7, 2.5)], V + 1, .30); s.follow(BIG, V, .32, busy=False); s.voices(s.choir(SA, 4.2, 'men', 'a', 7, .2), V, .36); ost(V, 108.2, RIDE, .8, .9); s.pound(V, 108.2, ((0, 1.1, 1), (1, .8, 1), (1.5, .5, 0), (2, .9, 1), (3, .8, 1), (3.5, .5, 0)), .66); s.beats('X.tTN.tT D.D.NtTt', V, 104.5, .7, .1)
stroke(fb(1263), .9, .4); stroke(fb(1299), 1.4, .8); stroke(fb(1311), 1.4, .8); s.blow([(4, 1), (4, 1)], fb(1299), .34); roll(106.2, 108.2, .15, .9)
TT = fb(1341); stroke(TT, 1.75, 1.4); s.put(s.war(1.35), TT, 1.1, .1, 1.4, 0)
for d, v, l in ((0, .46, 7), (4, .36, 6.5), (7, .30, 6), (9, .16, 5)): s.blow([(d, l)], TT, v)
s.harp('0+4+7', TT, .55, dur=6); s.voices(s.choir(SA, 4.5, 'men', 'o', 7, .2), TT, .38); s.voices(s.choir(SA * 1.5, 4.5, 'men', 'o', 5, .2), TT, .26); s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 3, 'meend')], TT + 2.5, .30, .1)
# --- the last card, and one dry stroke
stroke(fb(1419), .85, .6); stroke(fb(1426), .5); s.harp('0 . 4 . 7 . 4 .', fb(1419), .24, dur=3.); stroke(fb(1467), 1.3, .15)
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
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', HERE + '/elephant-cc0.ogg', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float)[int(.155 * SR):]; x = sosfiltfilt(butter(3, [low, 7200], 'band', fs=SR, output='sos'), x); x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x); x[:600] *= np.linspace(0, 1, 600); x[-9000:] *= np.linspace(1, 0, 9000) ** 1.5; x = x / np.abs(x).max() * 10 ** (db / 20); add(x, int(f / 24 * SR), pan)
air('wind_1', 0, 42, -27, -.2, .05, .02, 1); blow(20.7, -7, 0); blow(42, -3, 0); lay('new/pick_2', 20.5, -12, .1, .55); lay('pickiron_1', 42, -16, -.1, .6)
air('crickets_1', 56, 216, -42, .4, .8, .6, 3); air('wind_2', 56, 216, -33, -.3, .8, .6, 8); air('fire_1', 104, 216, -33, -.4, .5, .5, 3); sand(150, -19, 1); sand(198.6, -13, 2, 1.1)
lay('gate_open_1', 226, -12, 0, .62); lay('new/gate_open_1', 226, -11, .05, .7); lay('creak_1', 234, -19, -.2, .7); rush(246, .7, .9, -19, -.3, .3, 160, 4200, 7); air('market_1', 250, 342, -34, .1, 1., .3, 4); lay('parakeet_1', 262, -30, .6)
for k, f in enumerate((286, 303, 321, 338)): lay(f'new/tread_{k + 1}', f, -14, .05, .7)
lay('elephant_rumble_1', 300, -21, .1); lay('new/clothfall_1', 290, -25, -.3)
air('night_forest_1', 342, 480, -42, -.3, .1, .3, 2); air('wind_2', 342, 430, -35, .3, .1, 1., 12); air('fire_1', 342, 420, -27, .35, .1, .1, 6)
for k, f in enumerate((396, 402, 407, 411, 414)): lay('new/volley_1' if 0 else 'fire_1', f, -30 + k, .5 - .2 * k, 1.3)
lay('thunder_1', 424, -17, .3, .8); air('fire_2', 420, 480, -34, 0, .05, .2, 3)
air('rain_gust_1', 480, 560, -24, -.35, .08, .25, 6); air('rain_patter_1', 480, 560, -26, .35, .08, .25, 6)
for f, db, p in ((480, -12, .2), (489, -14, -.3), (498, -13, -.4), (508, -14, .3)): lay(f'new/gallop_{int(f) % 5 + 1}', f, db, p, 1.05)
r2 = np.random.default_rng(32)
for f in np.arange(481, 521, 2.7): x = r2.normal(0, 1, int(.14 * SR)); t = np.arange(len(x)) / SR; x = sosfiltfilt(butter(2, [700, 6500], 'band', fs=SR, output='sos'), x) * np.exp(-t * 34) * (1 - np.exp(-t * 500)); add(x / np.abs(x).max() * 10 ** ((-22 - r2.uniform(0, 6)) / 20), int((f + r2.uniform(-.4, .4)) / 24 * SR), r2.uniform(-.6, .6))      # hooves in the water
lay('thunder_near_2', 510, -4, .2, 1., .24); lay('thunder_1', 511, -9, .0, 1., .42); lay('thunder_near_1', 529, -5, .25, .9, .1); lay('thunder_3', 548, -12, -.2, .9)
for k, u in enumerate(np.arange(522, 560, 6)): lay(f'new/march_{k % 4 + 1}', u, -15 - r2.uniform(0, 3), r2.uniform(-.6, .6), r2.uniform(.66, .78))
air('new/battle_1', 522, 560, -31, 0, .3, .2, 9); lay('horse_neigh_1', 538, -22, .5, .9)
air('wind_1', 558, 640, -34, .2, .4, .8, 3); [lay(f'new/march_{k % 4 + 1}', u, -21, r2.uniform(-.8, .8), r2.uniform(.75, .9)) for k, u in enumerate(np.arange(564, 620, 9))]
rush(618, .5, .5, -22, -.3, .3, 200, 5200, 8); lay('new/clothfall_3', 622, -20, -.2, .8); lay('new/place_1', 630, -18, .2, .7)
for k, f in enumerate((679, 695, 708, 721)): lay(f'new/place_{k + 1}', f, -13, (-.3, .2, .0, -.1)[k], .72)
for f in (660, 681, 696, 709): lay('hoe_1', f, -27, .1, .55)      # the scratch of the way on the paper
for k, f in enumerate((728, 740)): lay(f'new/tread_{k + 1}', f, -10, .1, .65)
lay('elephant_rumble_2', 748, -11, 0, .9)
for k, (f, db) in enumerate(((766, -9), (776, -9), (784, -11))): lay(f'new/gallop_{k + 1}', f, db, .3 * (-1) ** k, 1.)
lay('new/horse_neigh_2', 774, -19, -.3); lay('click_1', 797, -14, .2, .8); air('fire_2', 792, 810, -27, .2, .02, .02, 2)
sand(810, -14, 3); sand(912, -13, 4)
for k in range(26): lay(f'new/matchlock_{k % 5 + 1}', 855.6 + 8 * (k / 25) ** 1.3 + r.normal(0, .2), -11 - r.uniform(0, 7), r.uniform(-.2, 1), r.uniform(.95, 1.25))
for k in range(34): lay(f'new/matchlock_{k % 5 + 1}', 877.9 + abs(r.normal(0, 1.9)), -9 - r.uniform(0, 7), r.uniform(-.9, .9), r.uniform(.92, 1.25))
for k in range(4): lay(f'new/volley_{k + 1}', 878 + 1.5 * k, -13, (-.6, .6, 0, .3)[k], 1.1)
lay('new/cannon_1', 878, -10, 0, .8); air('new/battle_1', 738, 954, -27, 0, 1., .3, 5); lay('new/charge_1', 884, -14, .2, 1.); lay('new/charge_3', 892, -15, -.3, 1.); lay('new/charge_2', 770, -19, .4, 1.)
for k, f in enumerate((899, 903, 906, 909)): lay(f'new/sword_{k + 1}', f, -15 - k % 2, .3 * (-1) ** k, 1.)
lay('new/shield_1', 905, -14, -.2, .9)
air('wind_1', 954, 1006, -33, -.2, .1, .1, 6); blow(976, -5, 0); lay('new/charge_4', 982, -24, -.5, 1.)
# half a second without music: only the stone that grinds, and a thin tone of air that rises
n = int(.52 * SR); t = np.arange(n) / SR; g_ = np.random.default_rng(9).normal(0, 1, n); g_ = sosfiltfilt(butter(2, [90, 900], 'band', fs=SR, output='sos'), g_) * (.45 + .55 * np.abs(np.sin(2 * np.pi * (11 * t + 9 * t * t)))) * np.clip(t / .05, 0, 1); g_ = g_ / np.abs(g_).max() * 10 ** (-13 / 20); g_[-400:] *= np.linspace(1, 0, 400); add(g_, int(1008 / 24 * SR), 0); rush(1020, .46, .05, -13, 0, 0, 900, 9000, 11); lay('new/pick_3', 1009, -15, -.2, .5); lay('new/pick_5', 1014.5, -14, .2, .5)
blow(1020, 0, 1); lay('new/collapse_1', 1020.6, -2, -.3, .75, .08); lay('new/collapse_3', 1027, -4, .35, .8); lay('collapse_1', 1024, -7, 0, .8); lay('new/collapse_4', 1046, -9, -.2, .9); lay('elephant_rumble_3', 1034, -7, 0, .85); t = np.arange(int(1.6 * SR)) / SR; add(np.sin(2 * np.pi * np.cumsum(26 + 34 * np.exp(-t * 5)) / SR) * np.exp(-t * 2.6) * np.clip(t / .004, 0, 1) * .8, int(1020 / 24 * SR), 0)
trumpet(1037, -3.5, .05, .84); trumpet(1039, -15, -.6, .80)
for k, f in enumerate((1062, 1078)): lay(f'new/tread_{k + 2}', f, -9, 0, .6)
for k, h in enumerate(HIT): sand(h, -11 + .6 * k, 20 + k, 1.)
lay('new/place_3', 1233, -6, 0, .55); lay('treefall_2', 1233, -20, .1, 1.2); lay('new/clothfall_2', 1235, -8, .15, 1.25); lay('new/clothfall_1', 1247, -14, .1, 1.1); air('wind_2', 1233, 1299, -32, -.3, .2, .3, 1)
for k, u in enumerate(np.arange(1263, 1299, 9)): lay(f'new/march_{k % 4 + 1}', u, -16, r2.uniform(-.7, .7), r2.uniform(.75, .9))
sand(1467, -11, 40, 1.2)
n = N; FN = 1 << int(np.ceil(np.log2(2 * n))); t = np.arange(int(2.2 * SR)) / SR      # the open land answers
for c in range(2):
    ir = r.normal(0, 1, len(t)) * np.exp(-t * 3.); q = np.fft.rfftfreq(FN, 1 / SR); h = np.fft.rfft(ir, FN) / (1 + (q / 1800) ** 2) * (q / (q + 120)); h /= np.sqrt((np.fft.irfft(h, FN) ** 2).sum()); fx[c] += .45 * np.fft.irfft(np.fft.rfft(fx[c], FN) * h, FN)[:n]
# ------------------------------------------------------------------ the silences, and the end
T = np.arange(N) / SR * 24
m *= np.interp(T, [0, 42, 56, 104, 110, 216, 282, 340, 346, 418, 480, 522, 556, 562, 620, 626, 700, 724, 728, 940, 956, 1006, 1019, 1020, 1090, 1092, 1215, 1233, 1295, 1341, 1400, 1419, 1466, 1467], [1.0, .9, .50, .55, .80, .75, .85, .95, .78, .70, .80, .90, .90, .58, .66, .66, .78, .85, .90, .95, .75, .85, .9, 1.15, 1.05, .82, 1.06, 1.15, 1.22, 1.38, 1.3, 1.0, .9, 1.1])      # quiet lands stay quiet; the breach, the banner and the name are the peaks
fx *= np.interp(T, [0, 54, 60, 104, 216, 342, 480, 522, 552, 560, 622, 630, 726, 1019, 1020, 1092, 1240], [1, 1, .7, .9, .8, .8, .85, .9, .75, .22, .30, .9, .9, 1, 1.15, 1., .95])
gate = np.interp(T, [0, 42, 46, 50, 54, 56, 1505, 1511, 1512], [1, 1, .6, 0, 0, 1, .5, 0, 0]); quiet = np.interp(T, [0, 1006.6, 1008, 1019.9, 1020], [1, 1, 0, 0, 1]); ring = np.interp(T, [0, 1438, 1466, 1466.8, 1467], [1, 1, .18, .05, 1]); m = m * gate * quiet * ring; fx = fx * gate * np.interp(T, [0, 1007.4, 1008, 1008.4, 1512], [1, 1, .55, 1, 1])
# ------------------------------------------------------------------ the voice
B = json.load(open(VOI + '/lines.json')); vo = np.zeros(N); where = []
for k, f in SAY:
    y = wavfile.read(f'{VOI}/{k:02d}.wav')[1].astype(float); i = int((f / 24 - B[k]['start']) * SR); j = max(0, -i); y = y[j:]; i += j; y = y[:N - i]; vo[i:i + len(y)] += y * (1.35 if k == 9 else 1.); where.append((B[k]['text'], f, f + (B[k]['end'] - B[k]['start']) * 24)); print('%-44s %6.2f s to %6.2f s' % (B[k]['text'], f / 24, where[-1][2] / 24))
for a, b in zip(where, where[1:]): assert a[2] < b[1] - 3, ('two lines meet', a, b)
# ------------------------------------------------------------------ together
ref = np.percentile(np.abs(m), 99.9); m = m / ref * .60; fx = fx * .66; vo = np.stack([vo, vo]) * .66
env = np.zeros(N)
for w, a, b in where: env = np.maximum(env, np.interp(T, [a - 7, a - 1, b, b + 9], [0, 1, 1, 0]))
env = uniform_filter1d(env, int(.12 * SR)); dip = np.zeros(N)
bp = butter(2, [200, 4000], 'band', fs=SR, output='sos'); pw = lambda q, a, b: 10 * np.log10((sosfiltfilt(bp, q.mean(0))[int(a / 24 * SR):int(b / 24 * SR)] ** 2).mean() + 1e-12)
for w, a, b in where: need = float(np.clip(10.5 - (pw(vo, a, b) - pw(m + fx, a, b)), 4., 16.)); dip = np.maximum(dip, need * np.interp(T, [a - 7, a - 1, b, b + 9], [0, 1, 1, 0])); print('under "%s" the rest goes down by %.1f dB' % (w, need))
dip = uniform_filter1d(dip, int(.12 * SR)); m = m * 10 ** (-dip / 20); fx = fx * 10 ** (-dip / 20)
def limit(x, top=.80, w=.004):     # looks ahead and counts the peaks between the samples
    pk = np.abs(resample_poly(x, 4, 1, axis=1)).reshape(2, -1, 4).max((0, 2)); g = np.minimum(1, top / np.maximum(pk, 1e-9)); k = int(w * SR); g = minimum_filter1d(g, 2 * k + 1); return uniform_filter1d(g, k)
x = m + fx + vo; G = float(os.environ.get('GAIN', 1.25)); x, m, fx, vo = (q * G for q in (x, m, fx, vo)); g = limit(x); print('limiter: at most %.1f dB, over 3 dB for %.2f s' % (-20 * np.log10(g.min()), (g < .708).mean() * N / SR))
def save(n, y): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f'{OUTD}/{n}.wav'], input=y.T.astype('<f4').tobytes(), check=True)
for n_, y in (('music', m), ('effects', fx), ('voice', vo), ('mix', x)): save(n_, y * g)
# ------------------------------------------------------------------ what can be measured without ears
rms = lambda q, a, b: 10 * np.log10((sosfiltfilt(bp, q.mean(0))[int(a / 24 * SR):int(b / 24 * SR)] ** 2).mean() + 1e-12)
for w, a, b in where: print('voice over music and effects, 200 to 4000 Hz: %.1f dB  (%s)' % (rms(vo * g, a, b) - rms((m + fx) * g, a, b), w))
