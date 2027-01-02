"""The sound of the LONG cut of "The Drum" (the owner, 2 January 2027: "a lot" of the opening film in it). Drum 0 to 5 s, the great gate and the city 5 to 12, the festive elephant 12 to 16, the conch at night 16 to 21, night riders 21 to 25, then everything from the sunrise on as in score_short.py, 17 s later. One piece from the first to the last second, no voices, no words.
    python3 score_long.py out.wav        48000 stereo. A beat is 0.5 s = 12 pictures. Score time = film time - 5.917 s."""
import os, sys, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..'); sys.path.insert(0, ROOT + '/tools/music')
import compose as C
from compose import Song, SA, _
SR = C.SR; END = 62.0
s = Song('plain', .5, 132, 30, .40); s.drum = .85
def nagara(v=1., deep=1.):      # the great kettle drum of the film: skin, copper bowl, the room under it
    n = int(3.6 * SR); t = np.arange(n) / SR; f = 50 / deep
    x = sum(g * np.sin(2 * np.pi * np.cumsum(f * r * (1 + .32 * np.exp(-t * 16))) / SR + i) * np.exp(-t * d) for i, (r, g, d) in enumerate(((1, 1, 1.7), (1.51, .62, 2.6), (1.99, .42, 3.4), (2.44, .28, 4.5), (2.9, .2, 6), (4.1, .10, 9))))
    z = s.r.normal(0, 1, n); z = np.convolve(z, np.ones(9) / 9, 'same') * np.exp(-t * 55) * 1.5; x = x * (1 - np.exp(-t * 900)) + z; x[-4000:] *= np.linspace(1, 0, 4000); return x * v * .8
def stroke(b, v=1., bell=0.):
    s.put(nagara(v), b, 1., -.04, 1.5, 0); s.put(nagara(.35 * v, .66), b, 1., .2, 1.2, 0)
    if bell: s.put(s.tala(), b, bell, .3, 1.3, 0)
def bed(a, b, f, v, up=2., down=2.5):   # bowed low strings: a tone that never stops, only swells
    n = int((b - a) * .5 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for det in (-.0021, 0, .0024):
        ph = 2 * np.pi * np.cumsum(f * (1 + det) * (1 + .0016 * np.sin(2 * np.pi * (4.3 + det * 200) * t))) / SR; x += sum(np.sin(k * ph + k * k + det * 900) / k ** 1.25 * np.exp(-((k * f) / 1500) ** 2) for k in range(1, 22))
    e = np.clip(t / up, 0, 1) ** 1.3 * np.clip((t[-1] - t) / down, 0, 1) ** 1.3; s.put(x * e * .12, a, v, .0, 1.3, 0)
def ost(a, b, text, v0, v1, oct_=.5):   # short bow strokes that drive
    N = text.split(); k = 0; q = a
    while q < b - 1e-6:
        w = N[k % len(N)]
        if w != '.':
            f = s.hz(int(w), SA * oct_); n = int(.21 * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * h * f * t + h) / h ** 1.1 * np.exp(-((h * f) / 2300) ** 2) for h in range(1, 20)); x *= (1 - np.exp(-t * 180)) * np.exp(-t * 9) * np.clip((n - np.arange(n)) / 700, 0, 1)
            s.put(x * .22, q, (v0 + (v1 - v0) * (q - a) / (b - a)) * (1.3 if k % 4 == 0 else .9), -.25 if k % 2 else .2, .8, .003)
        k += 1; q += .25
T1 = [(0, 1.5), (2, .5), (4, 3, 'shake'), (3, 1), (2, 1), (3, 1), (4, 2), (6, 1.5), (4, .5), (3, 1), (2, 1), (0, 3, 'glide')]              # 17 beats: the tune of the drum
BIG = [(0, 1), (2, .5), (3, .5), (4, 3), (6, 1), (4, 1), (3, .5), (2, .5), (3, 1), (4, 2)]                                                        # 11
# --- one tone under everything
bed(0, 30, SA / 4, .55, 2.5, 3); bed(12, 33, SA / 2, .34, 2, 2); bed(16, 31, SA * .75, .12, 2, 3); bed(28, 52, SA / 4, .60, 2, 3); bed(42, 52, SA / 2, .34, 1, 3)
# --- 1: the drum alone
RIDE = '0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
stroke(4, .85); stroke(8, .95, .3)
for b in (6, 7, 9, 9.5): s.put(s.war(1.2), b, .14 + .02 * (b - 5), .1, 1.2)
# --- the great gate (out of the opening film): it waits, it opens, the city lies in the light; the tune of the drum for the first time, whole
stroke(10, .55); s.harp('0 . 4 . 7 . 4 7', 12.5, .26, dur=3.); [s.put(s.war(1.1 if k % 4 else .9), 13.5 + k * .25, .08 + .04 * k, .1 * (-1) ** k, .9) for k in range(10)]
stroke(16, 1.15, .9); s.sing(T1[:10], 16, .46, .12); s.follow(T1[:10], 16, .46, busy=False); s.blow([(0, 4), (4, 4), (0, 4)], 16, .15); s.beats('D...N...G...N.t.', 16, 24, .42, .4); s.harp('0+4 . 7 . 4 . 7 . 0+4 . 7 . 6 . 4 .', 16, .24, dur=2.6)
# --- the festive elephant: bells and a light step
stroke(24, .6, .8); s.beats('D.tTN.tT D.D.NtTt', 24, 31, .46, .1); [s.put(s.tala(), 24 + q, .20 + .06 * (q % 2 == 0), .25 * (-1) ** q, 1.2, 0) for q in range(7)]; s.blow([(4, 2), (3, 1), (2, 1), (0, 2.5)], 26, .15)
# --- night: the conch calls, lamp after lamp answers
stroke(32, .7); s.put(s.horn(SA, 2.5, .34, .55), 33, .50, -.1, 1.7, 0); s.put(s.horn(SA * .9985, 2.3, .30, .8), 33.1, .20, .3, 2., 0)
s.harp('0 . 4 . 7 4 0 7 . 4', 35, .22, dur=3.); stroke(39.5, .7, .7); s.blow([(0, 2.6)], 39.5, .24); s.blow([(4, 2.4)], 39.6, .15); [s.put(s.war(1.1 if k % 4 else .9), 39 + k * .25, .08 + .055 * k, .12 * (-1) ** k, .9) for k in range(12)]
# --- the night riders: the call is carried through the storm; the lightning stands on beat 46
ost(41, 50, '0 0 0 1 0 0 2 1', .30, .85); s.pound(42, 49.8, ((0, .9, 1), (.75, .4, 0), (1.5, .6, 1), (2, .7, 1), (2.75, .4, 0), (3.5, .55, 0)), .54); stroke(42, .95, .3); stroke(46, 1.15, .8); s.blow([(0, 1.9), (1, 1.7)], 46, .24)
# --- from here on all as in the cut of 2 January, 34 beats (17 s) later
_put = s.put; _sh = [-34]
s.put = lambda x, b, *a, **k: _put(x, b - _sh[0], *a, **k)
bed(16, 46, SA / 4, .55, 2, 3); bed(18, 34, SA / 2, .36, 2, 3); bed(38, 64, SA / 4, .62, 1.5, 3); bed(42, 56, SA * .75 / 2, .22, 2, 2); bed(56, 80, SA / 4, .55, 2, 3); bed(68, 82, SA / 2, .42, 1.5, 3); bed(74, 90, SA / 4, .55, 1, 4)
# --- 3: the sun. The tune on the flute; towards its end the roll grows
stroke(16, .9, .6); s.sing(T1[:7], 16, .50, .12); s.follow(T1[:7], 16, .34, busy=False); s.blow([(0, 4), (0, 4)], 16, .10); s.beats('D...N...G...N.t.', 16, 24, .40, .5)
ost(20, 24, '0 0 0 0 2 0 3 2', .25, .75); [s.put(s.war(1.1 if k % 4 else .9), 21 + k * .25, .16 + .045 * k, .12 * (-1) ** k, .9) for k in range(12)]; s.blow([(0, 1.9)], 22, .20)
# --- the war elephant and the gallop (out of the opening film): all drums, all horns
ost(24, 35.8, RIDE, .75, .95); ost(25, 35.8, RIDE, .30, .45, 1); s.beats('X.tTN.tT D.D.NtTt', 24, 35.5, .74, .2); s.pound(24, 35.5, ((0, 1.1, 1), (.75, .5, 0), (1.5, .75, 1), (2, .8, 1), (2.75, .5, 0), (3.5, .7, 0)), .66)
stroke(24, 1.25, .9); stroke(28, 1.0, .6); stroke(32, .85, .5); s.blow(BIG, 24, .36); s.follow(BIG, 24, .34, busy=False)
# --- all that follows was written for the long cut: 10 beats (5 s) earlier
_sh[0] = -24
# --- 6: two volleys, then only the tone
stroke(46, 1.0, .3); ost(46.5, 53, '0 . 0 2 0 . 3 2', .95, 1.05); s.pound(47.5, 52.8, ((0, .9, 1), (1, .6, 0), (2, .9, 1), (3, .7, 0)), .72); s.blow([(0, 3), (1, 2.4)], 47.5, .26); stroke(53, 1.15, .4); s.put(s.pluck(SA / 2, 6, .7), 55, .34, -.1); s.sing([(4, 2.5), (3, 1), (2, 1.8, 'glide')], 54.5, .22, .2)
# --- 7, 8: he strikes again; three blows on the wall
stroke(60, 1.2, .6); ost(60, 66.8, '0 0 1 0 0 0 2 1', .38, .80)
W = [2 * (30 + 20 / 24 + q / 24) for q in (20, 42, 64)]      # the blows on the wall as they are in the finished film: scene 8 starts at picture 740 (30.833 s), blows at its pictures 20, 42, 64
stroke(W[0], 1.1, .3); stroke(W[1], 1.2, .4); stroke(W[2], 1.45, 1.1); s.put(s.war(1.3), W[2], .9, .1, 1.4, 0); s.blow([(0, 2.2), (1, 2.6)], 62.2, .20); s.blow([(0, 3.8)], W[2], .36); ost(67.5, 71, '0 0 0 2 0 0 3 2', .5, .85)
# --- 9: through the gap
ost(70, 80, RIDE, .85, 1.); ost(71, 80, RIDE, .35, .5, 1); s.beats('X.tTN.tT D.D.NtTt', 71, 79.5, .80, .2); s.pound(71, 79.5, ((0, 1.1, 1), (.75, .55, 0), (1.5, .75, 1), (2, .85, 1), (2.75, .5, 0), (3.5, .7, 0)), .70)
stroke(71, 1.1, .9); s.blow(BIG[:-1], 71, .42); s.follow(BIG[:-1], 71, .36, busy=False); stroke(75, .85, .5); stroke(80, 1.1, .8)
# --- 10: quiet. One stroke. The tune once more, near
s.sing([(4, 2, 'shake'), (3, .5), (2, .5), (3, 1), (4, 1.5), (6, 1), (4, 1.5, 'glide')], 80.6, .46, .1); s.harp('0 . 4 . 7 . 4 . 0 . 4 .', 81, .28, dur=3.5); stroke(83, 1.1, .5); [s.put(s.war(1.1 if k % 4 else .9), 84.5 + k * .25, .10 + .07 * k, .1 * (-1) ** k, .9) for k in range(6)]; stroke(86, 1.3, .9);   # on the cuts: last stroke of the drum (1330), the land (1366)
[s.put(s.war(1.1 if k % 4 else .9), 86 + k * .25, .12 + .05 * k, .1 * (-1) ** k, .9) for k in range(8)]
# --- 11: the name
stroke(88, 1.5, 1.2); s.put(s.war(1.3), 88, 1., .1, 1.4, 0)
for d, v, l in ((0, .36, 9.5), (4, .26, 8.5), (7, .20, 7.5)): s.blow([(d, l)], 88, v)      # they leave one after the other
s.harp('0+4+7', 88, .55, dur=6); s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 4, 'meend')], 91.5, .34, .1); stroke(94, .5)
_sh[0] = 0
m = s.finish()[:, :int(END * SR)]; m = np.pad(m, ((0, 0), (0, max(0, int(END * SR) - m.shape[1])))); m = m / np.abs(m).max() * 1.25
# ---- a few chosen sounds under the music, never cut
def rd(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/assets/sound/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
fx = np.zeros_like(m); r = np.random.default_rng(4)
def lay(n, t, db, pan=0., rate=1.):
    x = rd(n); x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x); x = x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20); k = min(300, len(x) // 4); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); i = int(t * SR); q = min(len(x), fx.shape[1] - i); a = (pan + 1) * np.pi / 4; fx[0, i:i + q] += x[:q] * np.cos(a); fx[1, i:i + q] += x[:q] * np.sin(a)
lay('wind_1', 0, -25, -.3); lay('thunder_near_1', 23.0, -7, .25); lay('horse_neigh_1', 31.3, -20, -.3)
lay('gate_open_1', 6.2, -12, 0., .72); lay('gate_open_2', 6.5, -16, .1, .6); lay('elephant_rumble_1', 12.9, -22, .1); lay('wind_2', 15.9, -24, .3)
x = rd('market_1')[SR:SR + int(8.2 * SR)]; x = x / np.abs(x).max() * 10 ** (-25 / 20) * np.interp(np.arange(len(x)) / SR, [0, 1.6, 6.6, 8.2], [0, 1, 1, 0]); i = int(7.6 * SR); fx[0, i:i + len(x)] += x * .7; fx[1, i:i + len(x)] += x * .7
for nm, db, pan in (('rain_gust_1', -15, -.35), ('rain_patter_1', -19, .35)):      # rain only as long as the night riders are seen
    x = rd(nm)[3 * SR:int(7.6 * SR)]; x = x / np.abs(x).max() * 10 ** (db / 20) * np.interp(np.arange(len(x)) / SR, [0, .12, 3.8, 4.55], [0, 1, 1, 0]); i = int(20.95 * SR); a = (pan + 1) * np.pi / 4; fx[0, i:i + len(x)] += x * np.cos(a); fx[1, i:i + len(x)] += x * np.sin(a)
r2 = np.random.default_rng(32)      # the army is heard marching where it is seen marching: several companies, never one step together
def tread(a, b, db0, db1, every=.42):
    for k, u in enumerate(np.arange(a, b, every)): lay(f'new/march_{k % 4 + 1}', u + r2.uniform(0, .2), db0 + (db1 - db0) * (u - a) / max(b - a, .1) - r2.uniform(0, 3), r2.uniform(-.8, .8), r2.uniform(.72, .92))
tread(24.9, 28.0, -19, -12); tread(40.6, 41.4, -19, -17, .3); tread(52.1, 53.2, -22, -25, .5)
# the sound of the changes between the scenes: air that swells and passes, low under the music. f = picture of the change in the film, place from left to right
def rush(f, up, down, db, p0, p1, lo, hi, seed):
    n = int((up + down) * SR); t = np.arange(n) / SR; v = np.where(t < up, (t / up) ** 2.6, np.exp(-(t - up) / (down * .3))) * np.minimum(1, (up + down - t) / .12); w = np.random.default_rng(seed).normal(0, 1, n); W_ = np.fft.rfft(w); q = np.fft.rfftfreq(n, 1 / SR)
    band = lambda a, b: np.fft.irfft(W_ * (q / (q + a)) ** 2 / (1 + (q / b) ** 2) / np.sqrt(1 + q / 300), n); d, h = band(lo, lo * 5), band(hi * .4, hi); x = d / d.std() * (1 - .6 * v) + h / h.std() * .6 * v; x = x * v; x = x / np.abs(x).max() * 10 ** (db / 20)
    i = int((f / 24 - 5.917 - up) * SR); pan = (p0 + (p1 - p0) * t / t[-1] + 1) * np.pi / 4; fx[0, i:i + n] += x * np.cos(pan); fx[1, i:i + n] += x * np.sin(pan)
for k, z in enumerate(((258, .45, .9, -12, 0, 0, 180, 5200), (442, .8, .8, -13, -.7, .7, 120, 3000), (644, .5, .6, -12, -.9, .9, 110, 2200), (838, 1.0, .9, -18, -.4, .2, 80, 1500), (886, .3, .35, -14, .7, -.7, 140, 3200), (958, .32, .4, -13, .7, -.7, 140, 3200), (1052, .7, .8, -17, .7, -.5, 90, 1200))): rush(*z, 100 + k)
_lay = lay; lay = lambda n, t, *a: _lay(n, t + 12., *a)
for k in range(26): lay(f'matchlock_{k % 3 + 1}', 23 + .5 * (k / 25) + r.normal(0, .008), -15 - r.uniform(0, 7), k / 13 - 1, r.uniform(.86, 1.12))
for k in range(30): lay(f'matchlock_{k % 3 + 1}', 26.5 + abs(r.normal(0, .07)), -13 - r.uniform(0, 7), r.uniform(-.9, .9), r.uniform(.8, 1.05))
for t, db, rate in ((W[0] / 2, -11, .8), (W[1] / 2, -9, .75), (W[2] / 2, -5, .7)): lay('ballstone_1', t, db, -.1, rate); lay('ballstone_2', t + .03, db - 3, .2, rate)
lay('collapse_1', W[2] / 2 + .05, -6, -.2, .8); lay('collapse_2', W[2] / 2 + .4, -8, .3, .75)      # no trumpet: it is calculated and whistles like a siren (the owner)
n = fx.shape[1]; N = 1 << int(np.ceil(np.log2(2 * n))); t = np.arange(int(2.2 * SR)) / SR      # the open land answers
for c in range(2):
    ir = r.normal(0, 1, len(t)) * np.exp(-t * 3.); q = np.fft.rfftfreq(N, 1 / SR); h = np.fft.rfft(ir, N) / (1 + (q / 1800) ** 2) * (q / (q + 120)); h /= np.sqrt((np.fft.irfft(h, N) ** 2).sum()); fx[c] += .5 * np.fft.irfft(np.fft.rfft(fx[c], N) * h, N)[:n]
x = m + fx * 1.0; T = np.arange(n) / SR
x *= np.interp(T, [0, .3, 58.5, 61.0, 61.85, 62], [0, 1, 1, .35, 0, 0]); x /= np.percentile(np.abs(x), 99.97); x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .36 * np.tanh((np.abs(x) - .5) / .36)), x)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-ar', '48000', '-c:a', 'pcm_s24le', sys.argv[1]], input=x.T.astype('<f4').tobytes(), check=True)
