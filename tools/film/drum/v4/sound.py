"""The sound of "The Wall" (trailer version 4): music written note by note, effects that stand on the picture, the old narrator.
    python3 tools/film/drum/v4/sound.py <folder of the Kokoro model> <folder for the stems>      -> music.wav effects.wav voice.wav mix.wav (48000 stereo)     needs numpy, scipy, onnxruntime, ffmpeg
Time everywhere: f = picture of the film (24 a second); b = beat of cut.py, beat 0 is the second blow on the wall (picture 42). The instruments are those of tools/music/compose.py, the great drum that of score_long.py."""
import os, sys, subprocess, numpy as np
from scipy.signal import resample_poly, butter, sosfiltfilt
from scipy.ndimage import minimum_filter1d, uniform_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../../..'); sys.path[:0] = [HERE, ROOT + '/tools/music', ROOT + '/tools/voice']
from cut import *
from compose import Song, SA, _, SR as MR
SR = 48000; N = END * SR // 24; KOK, OUTD = sys.argv[1:3]; os.makedirs(OUTD, exist_ok=True)
# ------------------------------------------------------------------ music
Z = F0 / 12                                                # beat 0 in the time of the song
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
# --- the wall: one low tone in the wind, two blows
bed(-3.5, 1, SA / 4, .42, .5, .3); stroke(fb(20), .95); stroke(0, 1.35, .35)
# --- the night drummer: his strokes start the heart
bed(4, 31, SA / 4, .50, 2, 3); stroke(7, 1.15, .3); heart((9,), .26); stroke(fb(173.2), .75); stroke(fb(175.2), 1.05, .3); heart((13, 14.5), .34)
# --- the gate, the city
stroke(13, .7); roll(13.5, 18, .08, .46); ost(15, 18, '0 0 0 2 0 0 3 2', .2, .6); bed(17, 29, SA / 2, .32, 1, 2)
stroke(18, 1.2, .9); s.sing(T1[:8], 18, .50, .12); s.follow(T1[:8], 18, .46, busy=False); s.beats('D.tTN.tT D.D.NtTt', 18, 29, .46, .15); s.blow([(0, 3), (4, 4), (0, 2.5)], 18, .17); s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 . 6 . 4 .', 18, .24, dur=2.6)
stroke(21, .5, .4); stroke(26, .95, .8); [s.put(s.tala(), 26 + q, .22, .25 * (-1) ** q, 1.2, 0) for q in range(3)]
# --- night: the conch is heard, then seen
bed(28, 42, SA / 4, .46, 1.5, 2); s.put(s.horn(SA * .998, 2.2, .30, .7), 30, .17, .45, 3.2, 0); s.put(s.horn(SA, 2.9, .36, .5), fb(437), .58, -.1, 1.7, 0); s.put(s.horn(SA * 1.5, 2.3, .32, .6), fb(474), .36, .1, 2., 0)
heart((33, 35, 37, 38, 39, 40), .30); s.harp('0 . 4 . 7 . 4 7 0 7 4 7', 35, .24, dur=3.); roll(38, 41, .08, .55)
# --- riders, lightning
stroke(41, 1.05, .4); ost(41, 46.5, '0 0 0 1 0 0 2 1', .50, .90); s.pound(41, 46.4, ((0, .9, 1), (.75, .4, 0), (1.5, .6, 1), (2, .7, 1), (2.75, .4, 0), (3.5, .55, 0)), .54); stroke(44, 1.3, .9); s.blow([(0, 1.6), (1, 1.5)], 44, .28)
# --- the sun, the army
bed(45, 53, SA / 4, .55, 1.5, .6); bed(46.5, 53, SA / 2, .40, 2, .5); s.sing([(0, 1), (2, .5), (4, 3, 'shake'), (3, .75), (4, 1)], 46.75, .46, .12); s.blow([(0, 3.9)], 49, .20); stroke(47, .6, .5); stroke(49, .6, .4)
ost(49, 53, '0 0 0 0 2 0 3 2', .30, .85); s.beats('D...N...G...N.t.', 47, 51, .40, .4); roll(50, 53, .16, .75)
# --- war: every cut denser than the one before
bed(53, 64, SA / 4, .66, .2, .3); bed(53, 64, SA * .75 / 2, .24, .5, .3)
ost(53, 64, RIDE, 1.15, 1.2); ost(57, 64, RIDE, .55, .65, 1); s.pound(53, 60, ((0, 1.1, 1), (1, .55, 0), (2, .85, 1), (3, .6, 0), (3.5, .5, 0)), .98); s.beats('X...N.t. D...N.t.', 53, 57, .8, .2); s.beats('X.tTN.tT D.D.NtTt', 57, 64, .95, .1); s.pound(60, 64, ((0, 1.1, 1), (.5, .5, 0), (.75, .5, 0), (1, .9, 1), (1.5, .6, 0), (1.75, .6, 0)), .72, 2)
s.blow(BIG[:8], 53, .50); s.follow(BIG[:8], 53, .32, busy=False); s.blow([(4, 1), (3, 1), (1, .9)], 61, .36)
stroke(53, 1.3, .9); stroke(57, 1.1, .6); stroke(60, 1.0, .5); stroke(61, .8); stroke(62, 1.0, .4); stroke(63, .9); stroke(64, .5)
# --- everybody holds his breath: the heart, then the roll
bed(64, 69, SA / 4, .55, .3, .05); bed(65, 69, SA / 2 * 16 / 15, .20, 1.8, .05); heart((65, 66, 67), .42); ost(64.5, 69, '0', .22, .62, .5, .5); roll(66.5, 69, .07, .50, .125)
# --- his stroke is the blow; the third one; the wall falls
W3 = fb(892.6); stroke(69, 1.35, .4); s.put(s.war(1.3), 69, .8, .1, 1.3, 0); ost(69.5, W3 - .1, '0 0 2 1', .7, .95); stroke(W3, 1.75, 1.3); s.put(s.war(1.35), W3, 1.1, .1, 1.4, 0); s.put(nagara(.8, 1.25), W3, 1., 0, 1.4, 0)
bed(W3, 77, SA / 4, .85, .05, .1); bed(W3, 77, SA / 2, .45, .1, .1)
for d, v in ((0, .50), (4, .40), (7, .34)): s.blow([(d, 5.2)], W3, v)
s.blow([(None, 1.17), (4, 1), (6, 1), (7, 3)], W3, .34); ost(71, 75.5, RIDE, .9, 1.1); ost(71, 75.5, RIDE, .4, .55, 1); s.pound(71, 75.4, ((0, 1.1, 1), (.5, .5, 0), (1, .9, 1), (1.5, .6, 0), (1.75, .6, 0)), .74, 2); stroke(73, 1.1, .6); stroke(75, 1.1, .5)
s.voices(s.choir(SA, 3.2, 'men', 'a', 7, .12), W3, .50); s.voices(s.choir(SA * 1.5, 3.2, 'men', 'a', 5, .12), W3, .34)
# --- after the silence: a hit on every cut (flag 77, his last stroke 80, the land 83); one line of the flute goes over all three and comes home on the land
stroke(77, 1.15, .6); bed(77, 90, SA / 4, .42, 2, 2); s.sing([(4, 2, 'shake'), (3, .5), (2, .5), (3, 1), (4, 1.5, 'glide'), (7, 1.5)], 77.5, .46, .1); s.harp('0 . 4 . 7 . 4 . 0 . 4 . 7 .', 77, .28, dur=3.5)
stroke(80, 1.2, .3); roll(80.5, 82.9, .05, .42)
bed(82.5, 91, SA / 2, .36, 1.5, 2); s.blow([(0, 3.2), (4, 2.8)], 83, .20); stroke(83, 1.35, .9); heart((86, 87), .30); stroke(84, 1.35, .7); stroke(85, .95, .3); s.harp('0+4 . 7 . 4 . 7 .', 84, .26, dur=3.); roll(86, 89, .08, .62)
# --- the name
s.r.bit_generator.state = {'bit_generator': 'PCG64', 'state': {'state': 215317093168895964583121554123799074517, 'inc': 338060412055451027464821603791627147527}, 'has_uint32': 0, 'uinteger': 0}      # the chance numbers of the mix the lead approved: hall, conch and all before the silence stay as they were
stroke(89, 1.65, 1.3); s.put(s.war(1.35), 89, 1.1, .1, 1.4, 0); bed(89, 104, SA / 4, .62, .05, 4)
for d, v, l in ((0, .42, 9), (4, .31, 8), (7, .24, 7)): s.blow([(d, l)], 89, v)
s.harp('0+4+7', 89, .55, dur=6); s.voices(s.choir(SA, 4, 'men', 'o', 6, .3), 89, .26); stroke(91, .45); s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 4, 'meend')], 93, .36, .1); stroke(97, .55, .4)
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
air('wind_1', 0, 42, -27, -.2, .05, .02, 1); air('wind_2', 0, 42, -31, .5, .05, .02, 5)
blow(20.7, -8, 0); blow(42, -4, 0)
air('crickets_1', 78, 200, -44, .4, .8, 1, 3); air('wind_2', 78, 200, -36, -.3, .8, .8, 8); air('fire_1', 206, 250, -33, -.5, .4, .8, 3)
rush(196, .55, .9, -13, 0, 0, 180, 5200, 100); lay('gate_open_1', 229, -11, 0, .62); lay('new/gate_open_1', 229, -12, .05, .7); lay('creak_1', 231, -20, -.2, .7)
air('market_1', 246, 360, -31, .1, 1., 1.2, 4); lay('parakeet_1', 300, -30, .6); rush(350, .7, .8, -15, -.7, .7, 120, 3000, 101); lay('elephant_rumble_1', 372, -20, .1)
air('night_forest_1', 396, 530, -42, -.3, 1, .5, 2); air('fire_1', 424, 492, -31, .35, .15, 1.6, 6)
air('rain_gust_1', 530, 606, -25, -.35, .35, .6, 6); air('rain_patter_1', 530, 606, -28, .35, .35, .6, 6); rush(537, .45, .6, -12, -.9, .9, 110, 2200, 102)
for f, db, p in ((530, -15, .2), (552, -16, -.3), (564, -15, -.4)): lay('new/gallop_1', f, db, p, 1.05)
lay('thunder_near_2', 570, -5, .2, 1., .24); lay('thunder_1', 571, -9, .0, 1., .42); rush(606, .9, .8, -22, 0, 0, 80, 1200, 103)
r2 = np.random.default_rng(32)
for k, u in enumerate(np.arange(612, 672, 9)): lay(f'new/march_{k % 4 + 1}', u, -19 + 6 * k / 7 - r2.uniform(0, 2), r2.uniform(-.8, .8), r2.uniform(.75, .92))
for k, f in enumerate((680, 693, 706)): lay(f'new/tread_{k + 1}', f, -12, .1, .7)
lay('elephant_rumble_2', 684, -17, 0); rush(725, .3, .35, -14, .7, -.7, 140, 3200, 104)
for k, (f, db) in enumerate(((722, -11), (738, -11), (748, -12), (806, -13), (812, -12))): lay(f'new/gallop_{k % 5 + 1}', f, db, .3 * (-1) ** k, 1.)
lay('horse_neigh_1', 742, -19, -.3)
for k in range(28): lay(f'new/matchlock_{k % 5 + 1}', 773.4 + 9 * (k / 27) ** 1.3 + r.normal(0, .2), -14 - r.uniform(0, 7), r.uniform(-.2, 1), r.uniform(.84, 1.08))
for k in range(34): lay(f'new/matchlock_{k % 5 + 1}', 797.9 + abs(r.normal(0, 1.9)), -12 - r.uniform(0, 7), r.uniform(-.9, .9), r.uniform(.78, 1.05))
lay('new/cannon_1', 798, -11, 0, .8); air('new/battle_1', 822, 870, -26, 0, .3, .05, 5); air('wind_1', 846, 870, -33, -.2, .1, .02, 6)
blow(870, -4, 0); blow(892.4, 0, 1); lay('new/collapse_1', 893, -2, -.3, .75, .08); lay('new/collapse_3', 901, -5, .35, .8); lay('collapse_1', 896, -8, 0, .8); lay('elephant_rumble_3', 914, -5, 0, .85); lay('elephant_rumble_1', 924, -9, .1, .8)
for k, f in enumerate((913, 926, 940)): lay(f'new/tread_{k + 2}', f, -9, 0, .6)
air('wind_2', 966, 1206, -33, -.3, 1, 1.4, 1); air('wind_1', 966, 1206, -36, .4, 1, 1.4, 2)
for f, db in ((971, -20), (983, -22), (994, -21), (1046, -24)): lay('new/clothfall_2', f, db, .1, .9)
n = N; FN = 1 << int(np.ceil(np.log2(2 * n))); t = np.arange(int(2.2 * SR)) / SR      # the open land answers
for c in range(2):
    ir = r.normal(0, 1, len(t)) * np.exp(-t * 3.); q = np.fft.rfftfreq(FN, 1 / SR); h = np.fft.rfft(ir, FN) / (1 + (q / 1800) ** 2) * (q / (q + 120)); h /= np.sqrt((np.fft.irfft(h, FN) ** 2).sum()); fx[c] += .45 * np.fft.irfft(np.fft.rfft(fx[c], FN) * h, FN)[:n]
# ------------------------------------------------------------------ the two silences, and the end
T = np.arange(N) / SR * 24
m *= np.interp(T, [0, 60, 120, 396, 430, 505, 534, 676, 678, 760, 809, 824, 860, 869, 948, 965, 1030, 1036, 1100, 1109, 1130, 1185, 1248], [1, 1, .80, .80, 1.25, 1.2, .80, .80, .88, 1., 1., .80, .80, 1.05, 1.05, .95, .92, .76, .78, .85, .85, 1.2, 1.25]); fx *= np.interp(T, [0, 60, 120, 860, 869, 948], [1, 1, .85, .85, 1.05, 1.05])      # nothing is as loud as the wall that falls
gate = np.interp(T, [0, 42, 45, 50, 76, 79, 948, 950.5, 965.95, 966, 1248, 1266, 1278, 1283, 1284], [1, 1, .75, 0, 0, 1, 1, 0, 0, 1, 1, .6, .15, 0, 0]); m = m * gate; fx = fx * gate
# ------------------------------------------------------------------ the voice: the 'elder' narrator, deeper and older (a mix of four Kokoro voices, nobody's own)
from tell import Teller, level, SR as VR
NARR = dict(tone='am_onyx*2+bm_lewis*2+hm_psi', way='bm_lewis*2+hm_psi+am_onyx', speed=.86, throat=.87, accent=1, land='gb')
SAY = [('They said this wall would stand forever.', 60.5, 0), ('Build your city.', 294, 0), ('Raise your army.', 630, 0), ('When the drum calls, answer it.', 809, 0), ('Legends of India.', 1126, 1)]      # words, picture of the first sound, dB
tel = Teller(KOK, NARR); vo = np.zeros(N); where = []
for w, f, db in SAY:
    tel.v['speed'] = .93 if w[0] == 'T' else .86; y, _, _ = tel.tell(w); y = resample_poly(level(y, -18), SR // VR, 1); on = np.flatnonzero(np.abs(y) > .02); i = int(f / 24 * SR) - on[0]; vo[i:i + len(y)] += y * 10 ** (db / 20); where.append((w, f, f + (on[-1] - on[0]) / SR * 24)); print('%-44s picture %.1f to %.1f' % where[-1])
# ------------------------------------------------------------------ together
ref = np.percentile(np.abs(m[:, :1248 * SR // 24]), 99.9); m = m / ref * .60; fx = fx * .62; vo = np.stack([vo, vo]) * .80
env = np.zeros(N)
for w, a, b in where: env = np.maximum(env, np.interp(T, [a - 7, a - 1, b, b + 9], [0, 1, 1, 0]))
env = uniform_filter1d(env, int(.12 * SR)); m = m * 10 ** (-7.5 * env / 20); fx = fx * 10 ** (-7.5 * env / 20)
def limit(x, top=.80, w=.004):     # looks ahead and counts the peaks between the samples
    pk = np.abs(resample_poly(x, 4, 1, axis=1)).reshape(2, -1, 4).max((0, 2)); g = np.minimum(1, top / np.maximum(pk, 1e-9)); k = int(w * SR); g = minimum_filter1d(g, 2 * k + 1); return uniform_filter1d(g, k)
x = m + fx + vo; G = float(os.environ.get('GAIN', 1.25)); x, m, fx, vo = (q * G for q in (x, m, fx, vo)); g = limit(x); print('limiter: at most %.1f dB, over 3 dB for %.2f s' % (-20 * np.log10(g.min()), (g < .708).mean() * N / SR))
def save(n, y): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f'{OUTD}/{n}.wav'], input=y.T.astype('<f4').tobytes(), check=True)
for n_, y in (('music', m), ('effects', fx), ('voice', vo), ('mix', x)): save(n_, y * g)
# ------------------------------------------------------------------ what can be measured without ears
bp = butter(2, [200, 4000], 'band', fs=SR, output='sos'); rms = lambda q, a, b: 10 * np.log10((sosfiltfilt(bp, q.mean(0))[int(a / 24 * SR):int(b / 24 * SR)] ** 2).mean() + 1e-12)
for w, a, b in where: print('voice over music and effects, 200 to 4000 Hz: %.1f dB  (%s)' % (rms(vo * g, a, b) - rms((m + fx) * g, a, b), w))
