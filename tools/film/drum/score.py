"""The sound of the trailer "The Drum" (docs/next-work-30-the-drum.md): one piece from the first to the last second, no voices, no words.
    python3 score.py out.wav        48000 stereo. A beat is 0.5 s = 12 pictures. Music by calculation (tools/music/compose.py); sounds from assets/sound, each rings to its own end."""
import os, sys, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..'); sys.path.insert(0, ROOT + '/tools/music')
import compose as C
from compose import Song, SA, _
SR = C.SR; END = 50.0
s = Song('plain', .5, 100, 30, .40); s.drum = .85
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
bed(0, 34, SA / 4, .55, 2.5, 3); bed(16, 46, SA / 2, .38, 5, 3); bed(26, 56, SA / 4, .55, 2, 3); bed(48, 74, SA / 4, .62, 1.5, 3); bed(52, 66, SA * .75 / 2 * 1.0, .22, 2, 2); bed(66, 90, SA / 4, .55, 2, 3); bed(78, 92, SA / 2, .42, 1.5, 3); bed(84, 100, SA / 4, .55, 1, 4)
# --- 1, 2: the drum alone, and what wakes
stroke(4, .85); stroke(8, .95); stroke(12, .80); stroke(16, .95, .3)
for b in (13.5, 15, 17, 18, 18.5, 19, 19.5): s.put(s.war(1.2), b, .16 + .02 * (b - 13), .1, 1.2)
s.harp('0 . . . 4 . . .', 10, .24, dur=4); s.harp('0 . 2 . 3 . 2 .', 16, .26, dur=3)
# --- 3: the sun. The tune, first on one flute and the strings of the harp
stroke(20, .8, .5); s.sing(T1[:7], 20, .50, .12); s.follow(T1[:7], 20, .34, busy=False); s.blow([(0, 4), (0, 4)], 20, .10); s.beats('D...N...G...N.t.', 20, 28, .40, .5)
# --- 4: he lowers his arm
ost(26, 32, '0 0 0 0 2 0 3 2', .30, .8); [s.put(s.war(1.1 if k % 4 else .9), 28 + k * .25, .22 + .035 * k, .12 * (-1) ** k, .9) for k in range(15)]
s.blow([(0, 2), (4, 1.9)], 28, .22); stroke(32, 1.25, .9)
# --- 5: the charge
RIDE = '0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
ost(32, 46, RIDE, .75, .95); ost(34, 46, RIDE, .30, .45, 1); s.beats('X.tTN.tT D.D.NtTt', 32, 45.5, .74, .2); s.pound(32, 45.5, ((0, 1.1, 1), (.75, .5, 0), (1.5, .75, 1), (2, .8, 1), (2.75, .5, 0), (3.5, .7, 0)), .66)
s.blow(BIG, 34, .36); s.follow(BIG, 34, .34, busy=False); stroke(34, 1.05, .8); stroke(38, .8, .4); stroke(42, .9, .5)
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
s.sing([(4, 2, 'shake'), (3, .5), (2, .5), (3, 1), (4, 1.5), (6, 1), (4, 1.5, 'glide')], 80.6, .46, .1); s.harp('0 . 4 . 7 . 4 . 0 . 4 .', 81, .28, dur=3.5); stroke(82, .75); [s.put(s.war(1.1 if k % 4 else .9), 86 + k * .25, .12 + .05 * k, .1 * (-1) ** k, .9) for k in range(8)]
# --- 11: the name
stroke(88, 1.5, 1.2); s.put(s.war(1.3), 88, 1., .1, 1.4, 0)
for d, v, l in ((0, .36, 9.5), (4, .26, 8.5), (7, .20, 7.5)): s.blow([(d, l)], 88, v)      # they leave one after the other
s.harp('0+4+7', 88, .55, dur=6); s.sing([(4, 1.5, 'kan'), (3, .5), (2, 1), (0, 4, 'meend')], 91.5, .34, .1); stroke(94, .5)
m = s.finish()[:, :int(END * SR)]; m = np.pad(m, ((0, 0), (0, max(0, int(END * SR) - m.shape[1])))); m = m / np.abs(m).max() * 1.25
# ---- a few chosen sounds under the music, never cut
def rd(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/assets/sound/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
fx = np.zeros_like(m); r = np.random.default_rng(4)
def lay(n, t, db, pan=0., rate=1.):
    x = rd(n); x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x); x = x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20); k = min(300, len(x) // 4); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); i = int(t * SR); q = min(len(x), fx.shape[1] - i); a = (pan + 1) * np.pi / 4; fx[0, i:i + q] += x[:q] * np.cos(a); fx[1, i:i + q] += x[:q] * np.sin(a)
lay('wind_1', 0, -25, -.3); lay('wind_2', 4.5, -27, .3); lay('horse_snort_1', 9.1, -19, .4); lay('elephant_trumpet_1', 16.15, -10, .1)
for k in range(26): lay(f'matchlock_{k % 3 + 1}', 23 + .5 * (k / 25) + r.normal(0, .008), -15 - r.uniform(0, 7), k / 13 - 1, r.uniform(.86, 1.12))
for k in range(30): lay(f'matchlock_{k % 3 + 1}', 26.5 + abs(r.normal(0, .07)), -13 - r.uniform(0, 7), r.uniform(-.9, .9), r.uniform(.8, 1.05))
for t, db, rate in ((W[0] / 2, -11, .8), (W[1] / 2, -9, .75), (W[2] / 2, -5, .7)): lay('ballstone_1', t, db, -.1, rate); lay('ballstone_2', t + .03, db - 3, .2, rate)
lay('collapse_1', W[2] / 2 + .05, -6, -.2, .8); lay('collapse_2', W[2] / 2 + .4, -8, .3, .75); lay('elephant_trumpet_2', W[2] / 2 + 1.05, -8, .05, .94)
n = fx.shape[1]; N = 1 << int(np.ceil(np.log2(2 * n))); t = np.arange(int(2.2 * SR)) / SR      # the open land answers
for c in range(2):
    ir = r.normal(0, 1, len(t)) * np.exp(-t * 3.); q = np.fft.rfftfreq(N, 1 / SR); h = np.fft.rfft(ir, N) / (1 + (q / 1800) ** 2) * (q / (q + 120)); h /= np.sqrt((np.fft.irfft(h, N) ** 2).sum()); fx[c] += .5 * np.fft.irfft(np.fft.rfft(fx[c], N) * h, N)[:n]
x = m + fx * 1.0; T = np.arange(n) / SR
x *= np.interp(T, [0, .3, 46.5, 49.0, 49.85, 50], [0, 1, 1, .35, 0, 0]); x /= np.percentile(np.abs(x), 99.97); x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .36 * np.tanh((np.abs(x) - .5) / .36)), x)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-ar', '48000', '-c:a', 'pcm_s24le', sys.argv[1]], input=x.T.astype('<f4').tobytes(), check=True)
