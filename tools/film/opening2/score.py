"""The sound of the new cut of the opening film: seconds 0 to 23.7 anew, from there the sound of the present film untouched (from its second 28.7).
    python3 score.py out.wav        A beat is 0.5 s. Instruments: tools/film/drum/score.py. Three strokes hold it together: 1.5 s, the lightning, 16.0 s."""
import os, sys, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..'); P = ROOT + '/tools/film/drum/score.py'
exec(compile(open(P).read().split('# --- one tone under everything')[0].replace('__file__', repr(P)), P, 'exec'))      # only the instruments and the tunes
import cut; T = cut.TIMES; END = T['old'] + 12.; FLASH = T['flash'] * 2
RIDE = '0 0 0 2 0 0 3 2 0 0 0 4 3 2 1 2'
# one tone from the first to the last second
bed(0, 36, SA / 4, .62, 1.6, 3); bed(6, 34, SA / 2, .40, 3, 3); bed(26, 46.5, SA / 4, .58, 2, 1.2); bed(30, 47, SA / 2, .40, 2, 1.4)
# the first stroke, and what wakes; the gate
stroke(3, 1.25, .5); [s.put(s.war(1.2), b, .20 + .03 * k, .1, 1.2) for k, b in enumerate((5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10))]; s.harp('0 . 2 . 3 . 4 .', 6, .34, dur=3)
# the great fort: the tune
stroke(11, .85, .6); s.sing(T1[:6], 11, .62, .12); s.follow(T1[:6], 11, .42, busy=False); s.blow([(0, 3.5), (0, 3)], 11, .16)
# storm
ost(18, 28, '0 . 0 0 2 . 0 0', .55, .85); s.beats('D...N.t.D.D.N.tT', 18, 27.5, .55, .3); s.pound(18, 27.8, ((0, .9, 1), (1.5, .55, 0), (2, .7, 1), (3.5, .5, 0)), .55)
stroke(FLASH, 1.30, .7); s.put(s.war(1.3), FLASH, .6, .1, 1.4, 0); s.blow([(0, 2.6)], FLASH, .28)
# he lowers his arm
ost(28, 32, '0 0 0 0 2 0 3 2', .50, .95); [s.put(s.war(1.1 if k % 4 else .9), 28.25 + k * .25, .26 + .045 * k, .12 * (-1) ** k, .9) for k in range(14)]; s.blow([(0, 2), (4, 1.6)], 28.2, .28); stroke(32, 1.45, 1.)
# the charge
ost(32.5, 44, RIDE, .85, 1.05); ost(34, 44, RIDE, .35, .55, 1); s.beats('X.tTN.tT D.D.NtTt', 32.5, 43.5, .80, .2); s.pound(33, 43.8, ((0, 1.1, 1), (.75, .5, 0), (1.5, .75, 1), (2, .8, 1), (2.75, .5, 0), (3.5, .7, 0)), .72)
s.blow(BIG[:-1], 34, .42); s.follow(BIG[:-1], 34, .38, busy=False); stroke(34, .95, .6); stroke(38, .8, .4)
# the torn flag: only the tone and one string
stroke(44, 1.0, .4); s.put(s.pluck(SA / 2, 6, .7), 45, .34, -.1)
m = s.finish()[:, :int(END * SR)]; m = np.pad(m, ((0, 0), (0, max(0, int(END * SR) - m.shape[1])))); m = m / np.abs(m).max() * 1.25; fx = np.zeros_like(m); r = np.random.default_rng(4)
def rd(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/assets/sound/{n}.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
def lay(n, t, db, pan=0., rate=1., a=0, d=None, up=.01, down=.3):
    x = rd(n); x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x); x = x / (np.abs(x).max() + 1e-9) * 10 ** (db / 20)
    if d: x = np.tile(x, int(np.ceil((a + d) * SR / len(x))))[int(a * SR):int((a + d) * SR)]
    k, e = min(len(x) // 3, int(up * SR)), min(len(x) // 3, int(down * SR)); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-e:] *= np.linspace(1, 0, e); i = int(t * SR); q = min(len(x), fx.shape[1] - i); p = (pan + 1) * np.pi / 4; fx[0, i:i + q] += x[:q] * np.cos(p); fx[1, i:i + q] += x[:q] * np.sin(p)
for l in cut.SOUNDS: lay(*l[0], **l[1])
n = fx.shape[1]; N = 1 << int(np.ceil(np.log2(2 * n))); t = np.arange(int(2.2 * SR)) / SR
for c in range(2):
    ir = r.normal(0, 1, len(t)) * np.exp(-t * 3.2); q = np.fft.rfftfreq(N, 1 / SR); h = np.fft.rfft(ir, N) / (1 + (q / 1800) ** 2) * (q / (q + 120)); h /= np.sqrt((np.fft.irfft(h, N) ** 2).sum()); fx[c] += .35 * np.fft.irfft(np.fft.rfft(fx[c], N) * h, N)[:n]
x = m + fx; K = np.arange(n) / SR; o = T['old']; x *= np.interp(K, [0, .15, o - 1.2, o + .9], [0, 1, .8, 0]); x /= np.percentile(np.abs(x), 99.97); x = np.where(np.abs(x) > .5, np.sign(x) * (.5 + .38 * np.tanh((np.abs(x) - .5) / .38)), x)
# the approved ending, sample by sample as it is; what rings out before it fades under its silence
y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', ROOT + '/assets/film/intro.mp4', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, 2).T.astype(float)[:, int(cut.OLD / 24 * SR):]
L = int(o * SR) + y.shape[1]; z = np.zeros((2, L)); q = min(L, n); z[:, :q] = x[:, :q]; e = np.ones(y.shape[1]); k = int(.05 * SR); e[:k] = np.linspace(0, 1, k); z[:, int(o * SR):] += y * e
rms = lambda a, b: round(20 * np.log10(np.sqrt((z[:, int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9), 1); print('loudness by second', [rms(i, i + 1) for i in range(int(L / SR))], 'peak', round(np.abs(z).max(), 3))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-ar', '48000', '-c:a', 'pcm_s24le', sys.argv[1]], input=z.T.astype('<f4').tobytes(), check=True)
